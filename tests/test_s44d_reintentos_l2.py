"""Lectores L2 (FDCF, ACHA, LVTPF): un corte breve no deja "s/d" y una falla de
verdad sigue siendo ausencia de dato. Y los robots no publican un vacío."""
import contextlib
import io
import zipfile
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest
import xarray as xr

from src.fetch import _backoff, goes_acha, goes_fdcf, goes_lvtp, granule_select

T0 = datetime(2026, 12, 20, 12, 0, 20, tzinfo=timezone.utc)
CAJA = {"lat_min": -24.0, "lat_max": -23.0, "lon_min": -68.2, "lon_max": -67.2}


@pytest.fixture(autouse=True)
def _sin_dormir(monkeypatch):
    monkeypatch.setattr(_backoff, "_sleep", lambda s: None)


class S3:
    """S3 de mentira: ``ls`` y ``open`` fallan las primeras veces que se le pida."""

    def __init__(self, producto, fallas_ls=0, fallas_open=0):
        self.producto, self.fallas_ls, self.fallas_open = producto, fallas_ls, fallas_open
        self.n_ls = self.n_open = 0

    def ls(self, prefijo):
        self.n_ls += 1
        if self.n_ls <= self.fallas_ls:
            raise OSError("503 SlowDown")
        if prefijo.split("/")[-2] != f"{T0:%H}":
            raise FileNotFoundError(prefijo)
        return [f"{prefijo}OR_{self.producto}-M6_G19_s{T0:%Y%j%H%M%S}0_e0_c0.nc"]

    @contextlib.contextmanager
    def open(self, key, modo):
        self.n_open += 1
        if self.n_open <= self.fallas_open:
            raise OSError("corte a mitad de la lectura")
        yield io.BytesIO(b"netcdf")


def _leer_fdcf(monkeypatch, s3):
    monkeypatch.setattr(goes_fdcf, "_get_s3", lambda: s3)
    monkeypatch.setattr(xr, "open_dataset", lambda *a, **k: "ds")
    monkeypatch.setattr(goes_fdcf, "extract_hotspots", lambda ds, **k: goes_fdcf.ListaHotspots())
    return goes_fdcf.fetch_hotspots_at_time(T0, CAJA)[1]


def _leer_acha(monkeypatch, s3):
    n = 40
    # Ángulos de barrido alrededor de Láscar, de norte a sur.
    x0, y0 = 0.0194, -0.0635
    ds = xr.Dataset({
        "HT": (("y", "x"), np.full((n, n), 9000.0)),
        "DQF": (("y", "x"), np.zeros((n, n))),
        "goes_imager_projection": ((), 0, {}),
    }, coords={"x": x0 + (np.arange(n) - n / 2) * 2e-4, "y": y0 - (np.arange(n) - n / 2) * 2e-4})
    monkeypatch.setattr(goes_acha, "_get_s3", lambda: s3)
    monkeypatch.setattr(xr, "open_dataset", lambda *a, **k: ds)
    monkeypatch.setattr(goes_acha, "_geos_index_bbox", lambda *a, **k: (0, n, 0, n))
    r = goes_acha.fetch_acha_height_at(T0, CAJA)
    return r and r["scan_dt"]


def _leer_lvtp(monkeypatch, s3):
    n, p = 6, np.array([1000.0, 850.0, 500.0, 200.0])
    ds = xr.Dataset({
        "LVT": (("y", "x", "p"), np.tile([290.0, 280.0, 250.0, 220.0], (n, n, 1))),
        "DQF_Overall": (("y", "x"), np.zeros((n, n))),
        "DQF_Retrieval": (("y", "x"), np.zeros((n, n))),
        "pressure": (("p",), p), "goes_imager_projection": ((), 0, {}),
    }, coords={"x": np.arange(n) * 1.0, "y": np.arange(n) * 1.0})
    monkeypatch.setattr(goes_lvtp, "_get_s3", lambda: s3)
    monkeypatch.setattr(xr, "open_dataset", lambda *a, **k: ds)
    monkeypatch.setattr(goes_lvtp, "_geos_index_bbox", lambda *a, **k: (0, n, 0, n))
    r = goes_lvtp.fetch_lvtp_profile(-23.4, -67.7, T0)
    return r and r["scan_dt"]


LECTORES = pytest.mark.parametrize("leer,producto", [
    (_leer_fdcf, "ABI-L2-FDCF"), (_leer_acha, "ABI-L2-ACHA2KMF"), (_leer_lvtp, "ABI-L2-LVTPF")])


@LECTORES
@pytest.mark.parametrize("corte", [{"fallas_ls": 2}, {"fallas_open": 2}])
def test_un_corte_breve_se_reintenta(monkeypatch, leer, producto, corte):
    if "fallas_ls" in corte:  # las tres carpetas: la de T0 es la segunda
        corte = {"fallas_ls": 3 + 2}
    assert leer(monkeypatch, S3(producto, **corte)) == T0


@LECTORES
@pytest.mark.parametrize("caida", [{"fallas_ls": 999}, {"fallas_open": 999}])
def test_s3_caido_sigue_siendo_sin_dato(monkeypatch, leer, producto, caida):
    s3 = S3(producto, **caida)
    assert leer(monkeypatch, s3) is None
    assert s3.n_ls + s3.n_open <= 3 * 3 + 3, "los intentos tienen techo: la vista espera"


@LECTORES
def test_sin_cliente_s3_no_bota_la_vista(monkeypatch, leer, producto):
    modulo = {_leer_fdcf: goes_fdcf, _leer_acha: goes_acha, _leer_lvtp: goes_lvtp}[leer]

    def roto():
        raise RuntimeError("botocore roto")
    original = monkeypatch.setattr
    monkeypatch.setattr = lambda o, n, v, **k: original(o, n, roto if n == "_get_s3" else v, **k)
    assert leer(monkeypatch, None) is None
    assert modulo


def test_una_falla_agotada_no_se_memoriza(monkeypatch):
    caido = S3("ABI-L2-FDCF", fallas_open=granule_select.S3_RETRIES_L2)
    assert _leer_fdcf(monkeypatch, caido) is None
    assert _leer_fdcf(monkeypatch, caido) == T0, "el pedido siguiente vuelve a intentar"
    assert goes_fdcf.fdcf_cache_stats()["entradas"] == 1


def test_nrt_cuenta_las_carpetas_que_fallaron():
    keys, fallos = goes_fdcf._list_recent_files(S3("ABI-L2-FDCF", fallas_ls=999), hours_back=1)
    assert keys == [] and fallos == 2


# ── Los robots no publican un vacío sobre algo bueno ─────────────────────────

class _Resp:
    def __init__(self, status, content=b""):
        self.status_code, self.content = status, content

    def raise_for_status(self):
        if self.status_code >= 400:
            raise OSError(self.status_code)


def _zip(**archivos):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for k, v in archivos.items():
            z.writestr(f"{k}.png", v)
    return b.getvalue()


@pytest.mark.parametrize("resp,espera", [
    (_Resp(200, _zip(a=b"1")), {"a": b"1"}), (_Resp(404), {}),
    (_Resp(200, b"roto"), {}), (_Resp(503), OSError)])
def test_el_loop_no_pierde_la_ventana_por_un_corte(monkeypatch, resp, espera):
    from scripts import build_hires_loop_cache as L
    monkeypatch.setattr(L, "get_session", lambda: type("S", (), {
        "get": staticmethod(lambda *a, **k: resp)})())
    if espera is OSError:
        with pytest.raises(OSError):
            L._download_existing("x")
    else:
        assert L._download_existing("x") == espera


@pytest.mark.parametrize("hay", [False, True])
def test_el_cache_de_animaciones_no_publica_sin_cuadros(monkeypatch, tmp_path, hay):
    from scripts import build_animation_cache as A
    monkeypatch.setattr(A, "OUT_DIR", tmp_path)
    monkeypatch.setattr(A, "fetch_animation_frames", lambda **k: [])
    monkeypatch.setattr(A, "get_latest_timestamps", lambda *a, **k: ["20261220120020"])
    img = np.zeros((4, 4, 3), "uint8")
    monkeypatch.setattr(A, "fetch_frame_detallado", lambda product, *a, **k: (
        (img, 0) if hay and product == "geocolor" else (None, 0)))
    assert A.main() == (0 if hay else 1)
    assert (tmp_path / "manifest.json").exists() == hay
    for z in tmp_path.glob("*.zip"):
        assert zipfile.ZipFile(z).namelist(), f"{z.name} vacío"


def test_el_paso_de_diez_minutos_no_cambia_el_scan_elegido():
    """La función que fecha gránulos es una sola para los tres productos."""
    assert goes_acha._parse_scan_time is goes_fdcf._parse_scan_time is goes_lvtp._parse_scan_time
    key = f"x/OR_ABI-L2-FDCF-M6_G19_s{T0 + timedelta(minutes=10):%Y%j%H%M%S}0_e0_c0.nc"
    assert granule_select.parse_scan_time(key) == T0 + timedelta(minutes=10)
    assert granule_select.parse_scan_time("x/sin_hora.nc") is None
