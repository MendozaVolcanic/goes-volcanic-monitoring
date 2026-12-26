"""Hi-res: todas las bandas del mismo scan, y la hora sellada es la de ese scan."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from test_hires_nesting import CLAT, CLON, _build_nested_bands

import src.fetch.goes_s3 as goes_s3
import src.process.hires_pipeline as HP

BANDAS = (1, 2, 3, 13)
T0 = datetime(2026, 12, 15, 16, 30, 20, tzinfo=timezone.utc)  # día en Villarrica
MIN10 = timedelta(minutes=10)
SCOPES = {"villarrica": {"lat": CLAT, "lon": CLON, "name": "Villarrica"}}


def _nombre(b, t):
    return (f"noaa-goes19/ABI-L1b-RadF/x/OR_ABI-L1b-RadF-M6C{b:02d}_G19_"
            f"s{t:%Y%j%H%M%S}7_e{t:%Y%j%H%M%S}7_c{t:%Y%j%H%M%S}7.nc")


@pytest.fixture
def bucket(monkeypatch):
    """``bucket(scans, sin)``: S3 de mentira con bandas sintéticas; devuelve lo bajado."""
    pytest.importorskip("pyproj")
    ds = _build_nested_bands()
    monkeypatch.setattr(HP, "open_band", lambda p: ds[int(str(p).split("M6C")[1][:2])])

    def armar(scans, sin=()):
        bajados = []
        monkeypatch.setattr(goes_s3, "list_files", lambda product, dt: sorted(
            _nombre(b, t) for t in scans for b in BANDAS
            if (t.date(), t.hour) == (dt.date(), dt.hour) and (b, t) not in sin))
        monkeypatch.setattr(goes_s3, "_download_cached", lambda key, *a, **k: (
            bajados.append(key) or Path(Path(key).name)))
        return bajados
    return armar


def test_se_baja_el_scan_pedido_y_no_el_ultimo_de_la_hora(bucket):
    bajados = bucket([T0, T0 + MIN10, T0 + 2 * MIN10])
    _, meta = HP.build_hires_for_scopes(T0.replace(second=0), SCOPES)
    assert {goes_s3._scan_start(k) for k in bajados} == {T0}
    assert meta["villarrica"]["scan_dt"] == T0
    assert meta["villarrica"]["render"] == "visible_color"


def test_no_se_mezclan_bandas_de_dos_scans(bucket):
    """B1 del scan pedido no llegó: la más cercana es de 10 min antes y no se usa."""
    bucket([T0 - MIN10, T0], sin={(1, T0)})
    _, meta = HP.build_hires_for_scopes(T0, SCOPES)
    assert meta["villarrica"]["render"] != "visible_color"


def test_falla_de_s3_se_propaga_al_robot(bucket, monkeypatch):
    """Tragada, el robot publicaría un release sin imágenes sobre el que estaba bueno."""
    bucket([T0])

    def cae(product, dt):
        raise OSError("503 SlowDown")
    monkeypatch.setattr(goes_s3, "list_files", cae)
    with pytest.raises(OSError):
        HP.build_hires_for_scopes(T0, SCOPES)


@pytest.fixture
def robot(monkeypatch, tmp_path):
    from scripts import build_hires_cache as R
    monkeypatch.setattr(R, "OUT_DIR", tmp_path)
    monkeypatch.setattr(R, "get_priority", lambda: [type("V", (), {
        "name": "Villarrica", "lat": CLAT, "lon": CLON})()])
    monkeypatch.setattr(sys, "argv", ["x"])
    return R, tmp_path


def test_el_robot_espera_a_que_el_scan_este_completo(bucket, robot, monkeypatch):
    R, salida = robot
    completo, a_medias = T0, T0 + MIN10
    bajados = bucket([completo, a_medias], sin={(3, a_medias)})
    monkeypatch.setattr(goes_s3, "datetime", type("D", (datetime,), {
        "now": classmethod(lambda c, tz=None: a_medias + timedelta(minutes=8))}))
    assert R.main() == 0
    assert {goes_s3._scan_start(k) for k in bajados} == {completo}
    m = json.loads((salida / "manifest.json").read_text())
    assert m["scan_ts"] == "20261215163000"
    assert (salida / "villarrica__hires__20261215163000.png").exists()
    assert m["scopes"]["villarrica"]["render"] == "visible_color"


def test_el_loop_rotula_con_la_hora_del_scan_usado(bucket):
    """Hueco de NOAA: se pide 16:30 y lo más cercano es 16:50."""
    from scripts import build_hires_loop_cache as L
    bucket([T0 + 2 * MIN10])
    ts, frames = L._generate_scan(T0, SCOPES)
    assert ts == "20261215165000" and "villarrica" in frames


def test_el_backfill_tampoco_mezcla_scans(bucket):
    """Regenerar una fecha vieja usa la misma regla: scan único y a menos de 30 min."""
    from src.process.historic_l1b_rgb import _bajar_mismo_scan
    bucket([T0 - MIN10, T0], sin={(1, T0)})
    assert _bajar_mismo_scan(T0, [1, 2, 3]) is None
    bucket([T0 - MIN10, T0])
    assert {goes_s3._scan_start(p.name) for p in _bajar_mismo_scan(T0, [1, 2, 3]).values()} == {T0}
    bucket([T0 - 5 * MIN10])
    assert _bajar_mismo_scan(T0, [2]) is None
