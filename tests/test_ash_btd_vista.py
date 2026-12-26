"""Vista Ash + BTD de punta a punta: qué escena abre y qué dice el banner.

El banner decía "Sin actividad significativa" en verde con hasta 100 píxeles bajo -1 K.
En el control positivo S39 ninguna erupción pasó de 91: todas cabían en ese verde.
"""
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

import dashboard.views.ash_viewer as av

LASCAR = (-23.37, -67.73)


def _app():
    from dashboard.views.ash_viewer import render
    render()


def _escena(edad_min=14, puntos=()):
    """Escena de todo Chile con BTD +1 K y -2 K en cada (lat, lon) de ``puntos``."""
    lat, lon = np.meshgrid(np.arange(-17.6, -55.9, -0.25), np.arange(-75.9, -66, 0.25),
                           indexing="ij")
    btd = np.ones(lat.shape, "float32")
    for la, lo in puntos:
        btd[np.unravel_index(np.argmin(np.hypot(lat - la, lon - lo)), lat.shape)] = -2
    rgb = np.full(lat.shape + (3,), 0.5, "float32")
    t = datetime.now(timezone.utc) - timedelta(minutes=edad_min)
    return {"ash_rgb": rgb, "ash_so2_rgb": rgb, "btd": btd, "so2": btd * 0,
            "ash_confidence": np.where(btd < -1, 2, 0).astype("int8"),
            "lat": lat, "lon": lon, "timestamp": t.isoformat(), "paths": {}}


@pytest.fixture()
def cache(monkeypatch):
    """Lo que hay guardado en disco; ``None`` = nada."""
    caja = {"escena": None}
    monkeypatch.setattr(av, "get_latest_processed", lambda: caja["escena"] and {"x": 1})
    monkeypatch.setattr(av, "load_processed", lambda info: caja["escena"])
    return caja


def _correr(at=None):
    at = (at or AppTest.from_function(_app, default_timeout=60)).run()
    assert not at.exception, at.exception
    return at


def _banner(at):
    b = [m.value for m in at.markdown if 'class="status-banner' in m.value]
    return b[0] if b else ""


# ── El botón baja el último scan y deja leer el resultado ────────────────────

def test_descargar_no_vuelve_a_pedir_que_descargues(monkeypatch, cache):
    """Pedía el scan de hace 30 a 40 min, y a los 30 la escena ya se daba por vencida."""
    ultimo = datetime.now(timezone.utc) - timedelta(minutes=14)
    monkeypatch.setattr(av, "latest_complete_scan", lambda bandas: ultimo, raising=False)

    def procesar(dt, **k):
        return _escena((datetime.now(timezone.utc) - dt).total_seconds() / 60)
    monkeypatch.setattr(av, "process_ash_rgb", procesar)
    at = _correr()
    at = _correr(at.button[0].click())
    assert "Presiona" not in _banner(at)
    assert "BTD &lt; -1 K" in _banner(at)


def test_si_noaa_no_entrega_el_scan_la_vista_lo_dice_y_sigue(monkeypatch, cache):
    def cae(*a, **k):
        raise ConnectionError("503")
    monkeypatch.setattr(av, "latest_complete_scan", cae, raising=False)
    monkeypatch.setattr(av, "process_ash_rgb", cae)
    at = _correr()
    at = _correr(at.button[0].click())
    assert at.error and not _banner(at)


# ── El banner no afirma calma ────────────────────────────────────────────────

@pytest.mark.parametrize("puntos", [
    [], [LASCAR], [(-30 - i / 4, -71.4 + j / 4) for i in range(9) for j in range(9)]])
def test_el_banner_nunca_es_verde_ni_dice_calma(cache, puntos):
    cache["escena"] = _escena(puntos=puntos)
    b = _banner(_correr())
    assert b and "status-banner ok" not in b
    for frase in ("Sin actividad", "Sin deteccion", "Sin detección", "&#10003;"):
        assert frase not in b


def test_el_banner_cuenta_los_pixeles_y_los_que_estan_cerca_de_un_volcan(cache):
    cache["escena"] = _escena(puntos=[LASCAR, (-30.1, -75.4)])
    b = _banner(_correr())
    assert "2 píxeles" in b and "1 a menos de" in b and "Lascar" in b
    assert "No confirma ceniza" in b


def test_los_paneles_con_color_de_so2_avisan_que_el_suelo_seco_da_lo_mismo(cache):
    """En la escena del 04-11-2026 el desierto de Atacama sale casi del color del SO2."""
    cache["escena"] = _escena()
    at = _correr()
    for i in (0, 1, 3):  # Ash RGB, Ash/SO2 RGB, SO2
        assert any("suelo seco" in c.value for c in at.tabs[i].caption), at.tabs[i].label


def test_cero_pixeles_no_descarta_ceniza():
    texto = av.resumen_btd(0, 0, None, 1000)
    assert "no descarta ceniza" in texto.lower()
    assert "sin dato" in av.resumen_btd(0, 0, None, 0).lower()


# ── La región y la edad con una escena guardada ──────────────────────────────

def test_cambiar_de_region_recorta_la_escena_guardada(cache):
    cache["escena"] = _escena(puntos=[LASCAR])
    at = _correr()
    assert "1 píxel " in _banner(at)
    at.selectbox[0].set_value("Zona Austral")
    at = _correr(at)
    assert "0 píxeles" in _banner(at)
    at.selectbox[0].set_value("Zona Norte")
    assert "1 píxel " in _banner(_correr(at))


def test_el_recorte_no_cuenta_pixeles_fuera_de_la_region():
    b = av.ZONE_OPTIONS["Zona Norte"]
    r = av.recortar_region(_escena(puntos=[(-23.1, -74.4)]), b)
    assert np.nansum(r["btd"] < -1) == 0
    assert np.nanmin(r["lon"]) >= b["lon_min"] and np.nanmax(r["lat"]) <= b["lat_max"]


def test_una_escena_vencida_no_se_abre_sola(cache):
    cache["escena"] = _escena(edad_min=60 * 24 * 200, puntos=[LASCAR])
    at = _correr()
    assert not at.tabs
    at.checkbox[0].check()
    at = _correr(at)
    assert at.tabs and "no representa el estado actual" in _banner(at)
