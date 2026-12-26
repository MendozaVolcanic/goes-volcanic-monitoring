"""Avisos del tope propio: "opaco" y "sin contraste" no son lo mismo, y un β de hielo
en una pluma opaca no descarta ceniza. Ningún número cambia."""
import contextlib

import numpy as np
from conftest import COEFS, N, PLUME, SCAN_DT, band_ds, scene_bts

import src.fetch.goes_s3 as goes_s3
from src.process.wen_rose_height import wen_rose_top_height


def _con_escena(monkeypatch, bt14=None, bt15=None):
    bts, _ = scene_bts()
    if bt14 is not None:
        bts[14][PLUME], bts[15][PLUME], bts[11][PLUME] = bt14, bt15, bt14

    @contextlib.contextmanager
    def abrir(path):
        b = int(str(path.name)[9:11])
        yield band_ds(bts[b], COEFS[b])
    monkeypatch.setattr(goes_s3, "open_band", abrir)
    return wen_rose_top_height(SCAN_DT, "Lascar", radius_deg=0.4)


def test_una_firma_tan_tibia_como_el_fondo_se_dice(synthetic_s3, monkeypatch):
    r = _con_escena(monkeypatch, bt14=292.0, bt15=294.0)
    assert r["status"] == "ok" and r["n_corrected"] == 0
    assert r["n_sin_contraste"] == r["mask_px"] > 0
    assert any("tan tibios como el fondo" in f for f in r["flags"])


def test_una_pluma_fria_no_lleva_ese_aviso(synthetic_s3, monkeypatch):
    r = _con_escena(monkeypatch)
    assert r["n_sin_contraste"] == 0 and r["n_corrected"] > 0
    assert not any("tan tibios" in f for f in r["flags"])


def test_el_aviso_de_hielo_no_descarta_ceniza_opaca(synthetic_s3, monkeypatch):
    r = _con_escena(monkeypatch, bt14=228.0, bt15=229.5)  # opaca y fría
    aviso = [f for f in r["flags"] if "no silicato" in f]
    assert aviso and "no la descarta" in aviso[0], r["flags"]
    assert np.isfinite(r["top_km"]) and N
