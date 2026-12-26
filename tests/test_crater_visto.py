"""El cero verde sólo vale si NOAA vio el cráter.

El FDCF no detecta fuego bajo la nube, ni donde no procesa el píxel (agua,
desierto brillante). Con esos dos casos la lista de hot spots sale vacía igual
que en un cráter despejado y frío, y la vista pintaba el mismo cero verde: el
25-12-2026 a las 17:40 UTC, 40 de 43 cráteres estaban en uno de los dos. El
campo Mask del mismo gránulo los distingue.
"""
import pickle
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest

from tests.test_fdcf_contract import _fdcf_ds

pytest.importorskip("pyproj")

AHORA = datetime(2026, 12, 25, 18, 0, tzinfo=timezone.utc)
SCAN = AHORA - timedelta(minutes=12)
VERDE = "#44dd88"
R = 0.35


def _volcan(nombre):
    from src.volcanos import get_volcano
    return get_volcano(nombre)


def _caja(nombre, r=R):
    v = _volcan(nombre)
    return {"lat_min": v.lat - r, "lat_max": v.lat + r,
            "lon_min": v.lon - r, "lon_max": v.lon + r}


def _pixel(ds, nombre, h=None):
    """Fila y columna donde el satélite ve la cumbre (h=0: la coordenada)."""
    from src.process.vrp_nocturno import latlon_a_xy
    v = _volcan(nombre)
    x, y = latlon_a_xy(v.lat, v.lon, v.elevation if h is None else h)
    return (int(np.abs(ds["y"].values - y).argmin()),
            int(np.abs(ds["x"].values - x).argmin()))


def _escena(nombre, valor, fondo=100):
    """Gránulo sin fuegos: todo `fondo`, con `valor` en el cráter pedido."""
    ds = _fdcf_ds()
    m = np.full(ds["Mask"].shape, fondo, dtype="float32")
    m[_pixel(ds, nombre)] = valor
    ds["Mask"] = (("y", "x"), m)
    ds["Power"] = (("y", "x"), np.full(m.shape, np.nan))
    return ds


CASOS = [(100, "visto"), (200, "nube"), (215, "nube"), (245, "nube"),
         (150, "no_procesado"), (153, "no_procesado"), (0, "sin_lectura"),
         (60, "sin_lectura"), (170, "sin_lectura"), (np.nan, "sin_lectura"),
         (15, "fuego"), (30, "fuego")]


@pytest.mark.parametrize("valor,estado", CASOS)
def test_el_mask_del_crater_dice_si_noaa_lo_vio(valor, estado):
    from src.fetch.goes_fdcf import extract_hotspots
    hs = extract_hotspots(_escena("Lascar", valor), bounds=_caja("Lascar"))
    assert hs.crateres["Lascar"] == estado


@pytest.mark.parametrize("valor,estado", CASOS)
def test_verde_solo_si_se_proceso_sin_fuego(valor, estado):
    """Con la caja centrada en el volcán basta la lista: así lo reciben las
    vistas que no pasan el nombre."""
    from dashboard.map_helpers import estado_hotspots
    from src.fetch.goes_fdcf import extract_hotspots
    hs = extract_hotspots(_escena("Lascar", valor), bounds=_caja("Lascar"))
    est = estado_hotspots(hs, SCAN, ahora=AHORA)
    assert (est["color"] == VERDE) == (estado == "visto"), est
    if estado == "nube":
        assert "cráter con nube" in est["detalle"] and est["valor"] == "s/d"
    if estado == "no_procesado":
        assert "NOAA no procesa este cráter" in est["detalle"]


def test_se_mira_el_pixel_donde_se_ve_la_cumbre_no_el_de_la_coordenada():
    """Láscar (5.592 m) se ve corrido al sur por la vista oblicua. En la grilla
    real de 2 km es otro píxel."""
    from src.fetch.goes_fdcf import extract_hotspots
    import xarray as xr
    base = _fdcf_ds()
    paso = 5.6e-05
    from src.process.vrp_nocturno import latlon_a_xy
    v = _volcan("Lascar")
    x0, y0 = latlon_a_xy(v.lat, v.lon, 0.0)
    xs, ys = x0 + paso * np.arange(-200, 201), y0 - paso * np.arange(-200, 201)
    m = np.full((401, 401), 100.0)
    nan = np.full((401, 401), np.nan)
    ds = xr.Dataset({"Mask": (("y", "x"), m), "Power": (("y", "x"), nan),
                     "goes_imager_projection": base["goes_imager_projection"]},
                    coords={"x": xs, "y": ys})
    coord, cumbre = _pixel(ds, "Lascar", h=0.0), _pixel(ds, "Lascar")
    assert coord != cumbre
    ds["Mask"].values[cumbre] = 200.0
    hs = extract_hotspots(ds, bounds=_caja("Lascar"))
    assert hs.crateres["Lascar"] == "nube"


def test_un_volcan_no_hereda_la_nube_del_vecino():
    from dashboard.map_helpers import estado_hotspots
    from src.fetch.goes_fdcf import extract_hotspots
    ds = _escena("Villarrica", 200)
    for nombre, verde in (("Villarrica", False), ("Lascar", True)):
        hs = extract_hotspots(ds, bounds=_caja(nombre, r=2.0))
        assert (estado_hotspots(hs, SCAN, ahora=AHORA)["color"] == VERDE) is verde


def test_el_conteo_nacional_dice_cuantos_crateres_se_vieron():
    from dashboard.map_helpers import estado_hotspots, frase_hotspots_chile
    from src.fetch.goes_fdcf import extract_hotspots
    chile = {"lat_min": -56, "lat_max": -17, "lon_min": -76, "lon_max": -66}
    hs = extract_hotspots(_escena("Lascar", 200), bounds=chile)
    total = len(hs.crateres)
    assert total >= 43
    est = estado_hotspots(hs, SCAN, ahora=AHORA)
    assert est["color"] != VERDE
    # En la grilla gruesa de la prueba dos cráteres pueden compartir píxel.
    vistos = sum(e == "visto" for e in hs.crateres.values())
    assert f"{vistos} de {total} cráteres" in est["detalle"]
    frase = frase_hotspots_chile(0, "2026-12-25T17:50:00", hs)
    assert f"{vistos} de {total} cráteres" in frase
    assert "normal" not in frase


def test_sin_saber_del_crater_no_hay_verde():
    from dashboard.map_helpers import estado_hotspots, kpi_hotspot_cercano
    assert estado_hotspots([], SCAN, ahora=AHORA)["color"] != VERDE
    assert kpi_hotspot_cercano(None, float("inf"), SCAN, ahora=AHORA)[0] != VERDE


@pytest.mark.parametrize("crater,verde", [("visto", True), ("nube", False),
                                          ("no_procesado", False), (None, False)])
def test_kpi_cercano_depende_del_crater(crater, verde):
    from types import SimpleNamespace

    from dashboard.map_helpers import kpi_hotspot_cercano
    lejano = SimpleNamespace(temp_k=330.0, frp_mw=5.0)
    for hs, d in ((None, float("inf")), (lejano, 60.0)):
        color, _, detalle = kpi_hotspot_cercano(hs, d, SCAN, ahora=AHORA, crater=crater)
        # Un foco a 60 km nunca va en verde, ni con el cráter a la vista (S44b).
        assert (color == VERDE) is (verde and hs is None), (crater, d)
        if crater == "nube":
            assert "cráter con nube" in detalle


def test_el_estado_sobrevive_al_filtro_y_al_cache_de_streamlit():
    from dashboard.map_helpers import estado_hotspots, filter_hotspots_near_volcanoes
    from src.fetch.goes_fdcf import extract_hotspots
    hs = extract_hotspots(_escena("Lascar", 200), bounds=_caja("Lascar"))
    vuelta = pickle.loads(pickle.dumps(filter_hotspots_near_volcanoes(hs)))
    assert vuelta.crateres == hs.crateres
    assert "cráter con nube" in estado_hotspots(vuelta, SCAN, ahora=AHORA)["detalle"]
