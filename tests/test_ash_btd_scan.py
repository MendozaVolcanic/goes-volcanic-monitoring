"""Vista Ash + BTD: qué scan se baja, con qué hora se rotula y qué pasa si S3 falla."""
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pytest
import xarray as xr
from conftest import COEFS

import src.fetch.goes_s3 as goes_s3
import src.process.pipeline as pipeline
from src.process.brightness_temp import planck_rad_from_bt

UTC = timezone.utc
BANDAS = (11, 13, 14, 15)
T0 = datetime(2026, 10, 6, 15, 0, 20, tzinfo=UTC)


def _nombre(banda, t):
    return (f"noaa-goes19/ABI-L1b-RadF/x/OR_ABI-L1b-RadF-M6C{banda:02d}_G19_"
            f"s{t:%Y%j%H%M%S}7_e{t:%Y%j%H%M%S}7_c{t:%Y%j%H%M%S}7.nc")


def _bucket(monkeypatch, scans, sin=()):
    """S3 de mentira: ``scans`` publicados, menos los pares (banda, hora) de ``sin``."""
    def lista(product, dt):
        return sorted(_nombre(b, t) for t in scans for b in BANDAS
                      if (t.date(), t.hour) == (dt.date(), dt.hour) and (b, t) not in sin)
    monkeypatch.setattr(goes_s3, "list_files", lista)
    monkeypatch.setattr(goes_s3, "_download_cached", lambda key, *a, **k: Path(key).name)


@pytest.fixture()
def bandas_falsas(monkeypatch):
    """Banda mínima de 8x8 píxeles sobre el norte de Chile."""
    def abrir(path):
        b = int(str(path).split("M6C")[1][:2])
        coef = COEFS.get(b, COEFS[14])
        ds = xr.Dataset({
            "Rad": (("y", "x"), planck_rad_from_bt(np.full((8, 8), 280.0), *coef)),
            "planck_fk1": ((), coef[0]), "planck_fk2": ((), coef[1]),
            "planck_bc1": ((), coef[2]), "planck_bc2": ((), coef[3]),
            "goes_imager_projection": ((), 0, {
                "longitude_of_projection_origin": -75.0,
                "perspective_point_height": 35786023.0,
                "semi_major_axis": 6378137.0, "semi_minor_axis": 6356752.31414}),
        }, coords={"x": 0.018 + np.arange(8) * 5.6e-5, "y": -0.065 - np.arange(8) * 5.6e-5})
        return ds
    monkeypatch.setattr(pipeline, "open_band", abrir)


# ── La hora es la del scan ───────────────────────────────────────────────────

def test_la_escena_lleva_la_hora_del_scan_bajado(monkeypatch, bandas_falsas):
    """Pedir las 15:30 bajaba el último de la hora (15:50) y lo rotulaba 15:30."""
    scans = [T0 + timedelta(minutes=10 * i) for i in range(6)]
    _bucket(monkeypatch, scans)
    bajados = []
    monkeypatch.setattr(goes_s3, "_download_cached",
                        lambda key, *a, **k: bajados.append(key) or Path(Path(key).name))
    r = pipeline.process_ash_rgb(T0 + timedelta(minutes=30), save=False)
    reales = {goes_s3._scan_start(k) for k in bajados}
    assert reales == {datetime.fromisoformat(r["timestamp"])}
    assert datetime.fromisoformat(r["timestamp"]) == T0 + timedelta(minutes=30)


def test_bandas_de_scans_distintos_no_se_mezclan(monkeypatch, bandas_falsas):
    """Con una banda sin publicar, la escena mezclaría dos horas: no se arma."""
    scans = [T0 + timedelta(minutes=10 * i) for i in range(4)]
    _bucket(monkeypatch, scans, sin={(15, scans[3])})
    with pytest.raises(FileNotFoundError):
        pipeline.process_ash_rgb(scans[3], save=False)


# ── Cuál es el último scan ───────────────────────────────────────────────────

def test_el_ultimo_scan_completo_ignora_el_que_esta_a_medio_publicar(monkeypatch):
    ahora = T0 + timedelta(minutes=42)
    scans = [T0 + timedelta(minutes=10 * i) for i in range(4)]
    _bucket(monkeypatch, scans, sin={(15, scans[3])})
    assert goes_s3.latest_complete_scan(BANDAS, ahora=ahora) == scans[2]


def test_el_ultimo_scan_completo_cruza_el_borde_de_hora(monkeypatch):
    scans = [T0 - timedelta(minutes=20), T0 - timedelta(minutes=10)]
    _bucket(monkeypatch, scans)
    assert goes_s3.latest_complete_scan(BANDAS, ahora=T0 + timedelta(minutes=5)) == scans[1]


def test_sin_ningun_scan_completo_no_inventa_uno(monkeypatch):
    _bucket(monkeypatch, [T0], sin={(11, T0)})
    assert goes_s3.latest_complete_scan(BANDAS, ahora=T0) is None


# ── Lo guardado en disco ─────────────────────────────────────────────────────

def test_una_escena_guardada_con_la_hora_pedida_no_se_abre(monkeypatch, bandas_falsas, tmp_path):
    """Las guardadas antes de dic-2026 llevan una hora que no es la de su scan."""
    monkeypatch.setattr(pipeline, "PROCESSED_DIR", tmp_path)
    _bucket(monkeypatch, [T0])
    (tmp_path / "meta_20991231_0000.json").write_text(
        '{"timestamp": "2099-12-31T00:00:00+00:00"}')
    assert pipeline.get_latest_processed() is None
    pipeline.process_ash_rgb(T0)
    info = pipeline.get_latest_processed()
    assert info["timestamp"] == T0.isoformat()
    assert pipeline.load_processed(info)["btd"].size
