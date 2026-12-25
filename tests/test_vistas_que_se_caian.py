"""Vistas que se caían o quedaban vacías, corridas con AppTest y sin red.

Cada prueba reproduce lo que hace el turno en la pantalla (prender el viento y
abrir Por Zona, comparar contra hace una semana, elegir una hora y esperar un
scan nuevo) con datos sintéticos. Se vieron en rojo sobre el código anterior.
"""
import json

import pytest

testing = pytest.importorskip("streamlit.testing.v1")
AppTest = testing.AppTest


def _textos(at):
    return " ".join(m.value for tipo in ("markdown", "caption", "warning", "info",
                                         "success", "error")
                    for m in getattr(at, tipo))


def _titulos(at):
    return [json.loads(g.proto.spec)["layout"].get("title", {}).get("text", "")
            for g in at.get("plotly_chart")]


# ── Vista Operacional ────────────────────────────────────────────────────────

def _app_operacional():
    import time
    from datetime import datetime, timezone

    import numpy as np

    import dashboard.views.live_viewer as lv
    ts = datetime.now(timezone.utc).strftime("%Y%m%d%H%M") + "20"
    info = {"ts": ts, "utc": "x", "local": "x"}
    lv._fetch_latest_ts_all = lambda: {
        **{p: info for p, _l, _c in lv.LIVE_PRODUCTS}, "_polled_at": time.time()}
    lv._get_latest_ts = lambda p: ts
    im = np.zeros((40, 40, 3), "uint8")
    lv._fetch_zone_frame = lambda *a, **k: im
    b = dict(lat_min=-56, lat_max=-17, lon_min=-80, lon_max=-65)
    lv._fetch_frame_for_ts = lambda *a, **k: {"image": im, "bounds": b, "label": "x"}
    lv._fetch_wind_cached = lambda lvl: [
        dict(lat=-39.4, lon=-71.9, u=10., v=5., speed=11., direction=240.)]
    lv._live_content()


@pytest.mark.parametrize("viento", [False, True])
@pytest.mark.parametrize("pestana,graficos", [("🌎 Nacional", 1),
                                              ("🗺️ Por Zona Volcánica", 4)])
def test_operacional_dibuja_con_y_sin_viento(pestana, graficos, viento):
    at = AppTest.from_function(_app_operacional, default_timeout=60)
    at.session_state["_pestana_elegida_op_tab"] = pestana
    at.session_state["live_wind"] = viento
    at.run()
    assert [e.message for e in at.exception] == []
    assert len(at.get("plotly_chart")) == graficos


# ── Modo Evento ──────────────────────────────────────────────────────────────

def _app_evento():
    import os

    import dashboard.views.modo_evento as ev
    from dashboard.map_helpers import FDCFNoVerificable

    def _caido(*a, **k):
        raise FDCFNoVerificable()

    ev._hotspots_volcan = _caido
    ev._recent_ts = lambda *a, **k: []
    ev._wind_volcan = lambda *a, **k: {}
    ev._live_panel("Villarrica", show_wind=os.environ["VIENTO_PRUEBA"] == "1")


def test_evento_con_viento_apagado_no_culpa_a_gfs(monkeypatch):
    monkeypatch.setenv("VIENTO_PRUEBA", "0")
    at = AppTest.from_function(_app_evento, default_timeout=60).run()
    texto = _textos(at)
    assert not at.exception
    assert "GFS no respondió" not in texto
    assert "viento apagado" in texto


def test_evento_con_gfs_caido_si_lo_dice(monkeypatch):
    monkeypatch.setenv("VIENTO_PRUEBA", "1")
    at = AppTest.from_function(_app_evento, default_timeout=60).run()
    assert "GFS no respondió" in _textos(at)


def test_evento_con_fdcf_caido_no_dice_sin_hot_spot(monkeypatch):
    monkeypatch.setenv("VIENTO_PRUEBA", "0")
    at = AppTest.from_function(_app_evento, default_timeout=60).run()
    texto = _textos(at)
    assert "sin hot spot" not in texto
    assert texto.count("FDCF no consultable") >= 2
