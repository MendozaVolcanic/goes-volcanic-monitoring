"""Falla de S3 que no es un 404: qué función la convierte en "sin dato" y cuál no."""
from datetime import datetime, timezone

import pytest

import src.fetch.goes_s3 as goes_s3

T0 = datetime(2026, 10, 6, 15, 0, 20, tzinfo=timezone.utc)


def _nombre(banda, t):
    return (f"noaa-goes19/ABI-L1b-RadF/x/OR_ABI-L1b-RadF-M6C{banda:02d}_G19_"
            f"s{t:%Y%j%H%M%S}7_e{t:%Y%j%H%M%S}7_c{t:%Y%j%H%M%S}7.nc")


@pytest.fixture()
def s3_en_503(monkeypatch):
    class Caido:
        def ls(self, *a, **k):
            raise ConnectionError("503 SlowDown")
        get = ls
    monkeypatch.setattr(goes_s3, "_get_fs", lambda: Caido())
    monkeypatch.setattr(goes_s3._backoff, "pause_before_retry", lambda n: None)


def test_s3_caido_es_sin_dato_y_no_una_excepcion(s3_en_503):
    assert goes_s3.download_band_at(T0, 14) is None


def test_la_descarga_cortada_tambien_es_sin_dato(monkeypatch):
    monkeypatch.setattr(goes_s3, "list_files", lambda p, dt: [_nombre(14, T0)])

    def corta(*a, **k):
        raise TimeoutError("read timeout")
    monkeypatch.setattr(goes_s3, "_download_cached", corta)
    assert goes_s3.download_band_at(T0, 14) is None


def test_download_band_no_calla_la_falla(s3_en_503):
    """La usa `build_hires_cache`: con None terminaría en verde y publicaría un
    snapshot sin imágenes encima del bueno. Ahí conviene que el workflow falle."""
    with pytest.raises(ConnectionError):
        goes_s3.download_band(T0, 14)


def test_el_listado_sigue_avisando_que_s3_fallo(s3_en_503):
    """`calor_nocturno` lista por su cuenta: una lista vacía le diría 'no hubo scan'."""
    with pytest.raises(ConnectionError):
        goes_s3.list_band_files(T0, 14)
