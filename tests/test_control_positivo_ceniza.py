"""Control positivo del detector de ceniza con plumas REALES (S39, dic-2026).

Por qué existe: ninguna prueba del repo le había mostrado al detector una
erupción de verdad. Todas usaban escenas sintéticas, y la de `conftest.py`
ponía la banda de 8,4 µm 10 K más fría que la de 11,2 µm justo para pasar la
prueba tri-espectral. En S39 (`docs/own_volcat/s39_control_positivo/`) el
detector del dashboard se midió contra 25 erupciones con altura conocida y no
marcó ni un píxel en ninguna, ni en las de más de 6 km. La causa era esa
prueba: exigía 8,4 µm al menos 1 K más frío que 11,2 µm, y en las plumas reales
8,4 µm sale igual o más tibio (mediana +4,4 K en La Soufrière 12-04-2021,
+0,7 K en Popocatépetl 17-06-2019).

El fixture `fixtures/control_positivo_s39.npz` (10 kB) son recortes de los
recuadros GOES-16 de esa medición, en K, tal como salen de la L1b:
  - g04: La Soufrière de San Vicente, 12-04-2021 09:50 UTC, pluma de 11,6 km
    sobre el cráter (13 × 23 px alrededor de los píxeles con BTD < -1 K).
  - g06: Popocatépetl, 17-06-2019 19:10 UTC, explosión de ~8 km sobre el
    cráter (10 × 9 px).
  - *_control: el MISMO recorte 15 días antes a la misma hora (cielo sin
    erupción), para que la prueba no se pueda pasar aflojando el umbral.

Lo que se prueba va por el camino de producción: `acquire_ash_scene` es la
escena de los tres cálculos de altura propia, y su máscara vacía significa
"no hay altura".
"""
import contextlib
import sys
from pathlib import Path

import numpy as np
import pytest
import xarray as xr

sys.path.insert(0, str(Path(__file__).parent.parent))

from conftest import COEFS, SCAN_DT

FIXTURE = Path(__file__).parent / "fixtures" / "control_positivo_s39.npz"

# Píxeles con BTD 11-12 < -1 K en cada recorte, contados en S39 sobre el
# recuadro entero (`resultados/cp_medida.json`): el recorte los contiene todos.
PIXELES_PLUMA = {"g04": 24, "g06": 6}


def _bts(evento: str, tipo: str) -> dict:
    z = np.load(FIXTURE)
    return {b: z[f"{evento}_{tipo}_bt{b}"].astype("float64") for b in (11, 14, 15)}


def _band_ds(bt2d, coef):
    """Dataset L1b mínimo con la radiancia que da esa BT (Planck inverso)."""
    from src.process.brightness_temp import planck_rad_from_bt
    fk1, fk2, bc1, bc2 = coef
    ny, nx = bt2d.shape
    return xr.Dataset({
        "Rad": (("y", "x"), planck_rad_from_bt(bt2d, *coef)),
        "planck_fk1": ((), fk1), "planck_fk2": ((), fk2),
        "planck_bc1": ((), bc1), "planck_bc2": ((), bc2),
        "goes_imager_projection": ((), 0, {
            "longitude_of_projection_origin": -75.0,
            "perspective_point_height": 35786023.0}),
    }, coords={"x": np.arange(nx, dtype="float64"),
               "y": np.arange(ny, dtype="float64")})


def _escena(monkeypatch, bts: dict):
    """`acquire_ash_scene` con S3 reemplazado por el recorte real."""
    import src.fetch.goes_acha as goes_acha
    import src.fetch.goes_s3 as goes_s3
    from src.process.scene import acquire_ash_scene

    ny, nx = bts[14].shape
    datasets = {b: _band_ds(bts[b], COEFS[b]) for b in (11, 14, 15)}

    @contextlib.contextmanager
    def fake_open(path):
        yield datasets[int(str(path.name)[9:11])]

    lat, lon = np.meshgrid(np.linspace(-23.3, -23.4, ny),
                           np.linspace(-67.8, -67.7, nx), indexing="ij")
    monkeypatch.setattr(goes_s3, "download_band_at",
                        lambda dt, band, **kw: Path(f"OR_fake_C{band:02d}.nc"))
    monkeypatch.setattr(goes_s3, "open_band", fake_open)
    monkeypatch.setattr(goes_s3, "_scan_start", lambda name: SCAN_DT)
    monkeypatch.setattr(goes_acha, "_geos_index_bbox",
                        lambda x, y, bounds, **kw: (0, ny, 0, nx))
    monkeypatch.setattr(goes_acha, "_window_latlon",
                        lambda xw, yw, **kw: (lat, lon))
    return acquire_ash_scene(SCAN_DT, "Lascar", radius_deg=0.6,
                             with_profile=False, source="test")


@pytest.mark.parametrize("evento", ["g04", "g06"])
def test_la_escena_de_altura_ve_la_pluma_real(monkeypatch, evento):
    """La máscara de la escena común marca la pluma de una erupción grande.

    Antes del arreglo marcaba 0 píxeles en los dos eventos: sin máscara, ninguno
    de los tres métodos de altura propia podía dar una altura."""
    scene = _escena(monkeypatch, _bts(evento, "evento"))
    assert not isinstance(scene, dict), scene
    assert int(scene.mask.sum()) == PIXELES_PLUMA[evento], (
        f"{evento}: la máscara marcó {int(scene.mask.sum())} píxeles de "
        f"{PIXELES_PLUMA[evento]} con BTD < -1 K")


@pytest.mark.parametrize("evento", ["g04", "g06"])
def test_el_control_sin_erupcion_no_marca(monkeypatch, evento):
    """El mismo recorte sin erupción queda vacío: la prueba de arriba no se
    puede pasar aflojando el umbral de la BTD."""
    scene = _escena(monkeypatch, _bts(evento, "control"))
    assert not isinstance(scene, dict), scene
    assert int(scene.mask.sum()) == 0


@pytest.mark.parametrize("evento", ["g04", "g06"])
def test_la_confianza_del_pipeline_pone_la_pluma_en_el_nivel_mas_alto(evento):
    """`compute_ash_confidence` (productos del pipeline) no depende de 8,4 µm:
    los píxeles de la pluma con BTD < -1 K quedan en el nivel más alto que la
    función entrega, y ese nivel es 2."""
    from src.process.ash_detection import compute_ash_confidence

    b = _bts(evento, "evento")
    conf = compute_ash_confidence(xr.DataArray(b[14], dims=("y", "x")),
                                  xr.DataArray(b[15], dims=("y", "x"))).values
    pluma = (b[14] - b[15] < -1.0) & (b[14] > 200.0)
    assert int(pluma.sum()) == PIXELES_PLUMA[evento]
    assert conf.max() == 2
    assert (conf[pluma] == 2).all()


def test_la_firma_real_de_84_um_es_la_que_borraba_la_prueba_vieja():
    """Deja escrito el dato físico que motivó el cambio, para que nadie vuelva
    a poner la prueba sin mirarlo: en la pluma de La Soufrière 8,4 µm sale MÁS
    TIBIO que 11,2 µm, y la prueba tri-espectral vieja
    (BT8,4 − BT11,2) + (BT12,3 − BT11,2) < 0 no la dejaba pasar en ningún
    píxel."""
    b = _bts("g04", "evento")
    pluma = (b[14] - b[15] < -1.0) & (b[14] > 200.0)
    d84 = (b[11] - b[14])[pluma]
    assert np.median(d84) > 3.0
    tri_vieja = (b[11] - b[14]) + (b[15] - b[14])
    assert int((pluma & (tri_vieja < 0)).sum()) == 0
