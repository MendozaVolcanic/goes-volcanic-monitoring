"""Vistas que se caían o quedaban vacías, corridas con AppTest y sin red.

Cada prueba reproduce lo que hace el turno en la pantalla (prender el viento y
abrir Por Zona, comparar contra hace una semana, elegir una hora y esperar un
scan nuevo) con datos sintéticos. Se vieron en rojo sobre el código anterior.
"""
import json

import pytest

testing = pytest.importorskip("streamlit.testing.v1")
AppTest = testing.AppTest


@pytest.fixture(autouse=True)
def _vistas_sin_parches():
    """Las apps de prueba reemplazan funciones de las vistas en el módulo real:
    se restauran al terminar, o la prueba siguiente corre con las falsas."""
    import importlib
    mods = [importlib.import_module(f"dashboard.views.{m}") for m in
            ("live_viewer", "modo_evento", "modo_guardia", "modo_guardia_volcan",
             "comparador")]
    antes = [dict(vars(m)) for m in mods]
    yield
    for m, v in zip(mods, antes):
        vars(m).update(v)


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


# ── Comparador ───────────────────────────────────────────────────────────────

def _app_comparador():
    import os
    from datetime import datetime, timedelta, timezone

    import numpy as np

    import dashboard.views.comparador as c
    fin = datetime(2026, 12, 25, 17, 40, 20) + timedelta(
        minutes=10 * int(os.environ["SCANS_NUEVOS"]))
    ts = [(fin - timedelta(minutes=10 * i)).strftime("%Y%m%d%H%M%S")
          for i in range(48)]
    c._list_timestamps = lambda p, n=36: ts[:n]
    # RAMMB sin el scan pedido: entrega el vecino siguiente de la lista.
    vecino = os.environ["VECINO"] == "1"
    c.fetch_frame_robust = lambda prod, orden, b, **k: (
        np.full((20, 20, 3), 90, "uint8"),
        orden[1] if vecino and len(orden) > 1 else orden[0], 3)
    getattr(c, os.environ["MODO"])(datetime(2026, 12, 25, 18, 0, tzinfo=timezone.utc))


@pytest.fixture()
def comparador(monkeypatch):
    def poner(modo, scans=0, vecino=False):
        monkeypatch.setenv("MODO", modo)
        monkeypatch.setenv("SCANS_NUEVOS", str(scans))
        monkeypatch.setenv("VECINO", "1" if vecino else "0")
    return poner


def test_la_hora_elegida_no_cambia_con_un_scan_nuevo(comparador):
    comparador("_mode_antes_despues")
    at = AppTest.from_function(_app_comparador, default_timeout=60).run()
    at.selectbox(key="comp_ad_ts_a").set_value("20261225133020").run()
    assert "13:30" in _titulos(at)[0]
    comparador("_mode_antes_despues", scans=1)
    at.run()
    assert not at.exception
    assert "13:30" in _titulos(at)[0]
    # DESPUÉS no se tocó: sigue al scan más nuevo.
    assert "17:50" in _titulos(at)[1]


def test_si_la_hora_elegida_sale_de_la_lista_se_avisa(comparador):
    comparador("_mode_antes_despues")
    at = AppTest.from_function(_app_comparador, default_timeout=60).run()
    at.selectbox(key="comp_ad_ts_a").set_value("20261225120020").run()
    comparador("_mode_antes_despues", scans=3)
    at.run()
    assert not at.exception
    assert "ya no está en la lista" in _textos(at)


@pytest.mark.parametrize("modo", ["_mode_antes_despues", "_mode_dos_volcanes",
                                  "_mode_diff_temporal"])
def test_el_rotulo_dice_el_scan_que_se_muestra(comparador, modo):
    comparador(modo, vecino=True)
    at = AppTest.from_function(_app_comparador, default_timeout=60).run()
    assert not at.exception
    ultimo = _titulos(at)[1]
    assert "17:30" in ultimo.split("(")[0], ultimo
    assert "pedido 17:40" in ultimo, ultimo


# ── Enlaces: volcán, marca de inicio y pantalla completa ─────────────────────

def _app_enlace():
    """La app completa, con el cuerpo de las vistas pesadas sin red."""
    import runpy
    from pathlib import Path

    import streamlit as st

    import dashboard.views.modo_evento as ev
    import dashboard.views.modo_guardia as mg
    import dashboard.views.modo_guardia_volcan as mgv
    ev._live_panel = lambda v, **k: st.markdown(
        f"EVENTO {v} {st.session_state.get('event_start_' + v)}")
    mgv.volcan_grid = lambda v, *a, **k: st.markdown(f"GRILLA {v}")
    mg._zonas_subtab = lambda: st.markdown("ZONAS")
    runpy.run_path(str(Path(ev.__file__).parents[1] / "app.py"), run_name="app")


def _enlace_fullscreen(at):
    import re
    html = " ".join(m.value for m in list(at.sidebar.markdown) + list(at.markdown))
    # El del Modo Sala (tv=) es otro enlace.
    return [e for e in re.findall(r'href="\?([^"]*fullscreen=1[^"]*)"', html)
            if "tv=" not in e]


def _abrir(**params):
    at = AppTest.from_function(_app_enlace, default_timeout=60)
    for k, v in params.items():
        at.query_params[k] = v
    at.run()
    assert [e.message for e in at.exception] == []
    return at


def test_enlace_de_guardia_abre_el_volcan_pedido():
    assert "GRILLA Lascar" in _textos(_abrir(vista="guardia", volcan="Lascar"))


def test_pantalla_completa_lleva_volcan_y_marca_de_inicio():
    at = _abrir(vista="evento", volcan="Lascar", inicio="20260101T1200Z")
    assert "EVENTO Lascar 2026-01-01 12:00" in _textos(at)
    enlaces = _enlace_fullscreen(at)
    assert enlaces and all("volcan=Lascar" in e and "inicio=20260101T1200Z" in e
                           for e in enlaces), enlaces
    # Al cambiar de volcán en el selector, el enlace sigue al nuevo.
    at.selectbox(key="evento_volcan").set_value("Copahue").run()
    enlaces = _enlace_fullscreen(at)
    assert enlaces and all("volcan=Copahue" in e and "inicio" not in e
                           for e in enlaces), enlaces


def test_pantalla_completa_conserva_la_pestana():
    at = _abrir(vista="guardia", volcan="Lascar")
    assert all("pestana=volcan" in e for e in _enlace_fullscreen(at))
    dentro = _abrir(vista="guardia", volcan="Lascar", pestana="volcan", fullscreen="1")
    assert "GRILLA Lascar" in _textos(dentro)


def test_el_menu_lateral_se_pliega_en_el_celular_y_no_trae_pendientes():
    from pathlib import Path

    import dashboard
    raiz = Path(list(dashboard.__path__)[0])
    fuente = (raiz / "app.py").read_text(encoding="utf-8")
    assert 'initial_sidebar_state="auto"' in fuente
    at = _abrir(vista="evento", volcan="Lascar")
    assert "Por hacer" not in [e.label for e in at.sidebar.expander]
    assert "HuggingFace" not in " ".join(m.value for m in at.sidebar.markdown)


def _app_evento_entero():
    import dashboard.views.modo_evento as ev
    ev._hotspots_volcan = lambda *a, **k: ([], None)
    ev._recent_ts = lambda *a, **k: []
    ev.render()


def test_cerrar_el_evento_no_lo_resucita_desde_la_url():
    at = AppTest.from_function(_app_evento_entero, default_timeout=60)
    at.query_params["volcan"] = "Lascar"
    at.query_params["inicio"] = "20260101T1200Z"
    at.run()
    assert "Evento marcado hace" in _textos(at)
    at.button(key="close_evt_Lascar").click().run()
    at.run()
    assert not at.exception
    assert "Evento marcado hace" not in _textos(at)


def _app_chile():
    from datetime import datetime, timedelta, timezone

    import numpy as np

    import dashboard.views.modo_guardia as mg
    from src.fetch.goes_fdcf import HotSpot, ListaHotspots
    ahora = datetime.now(timezone.utc)
    mg._latest_ts = lambda p="": ahora.strftime("%Y%m%d%H%M") + "20"
    mg._chile_frame = lambda *a: {
        "image": np.zeros((40, 40, 3), "uint8"), "dt": ahora - timedelta(minutes=20),
        "bounds": mg.CHILE_REPROJECTED_BOUNDS}
    bolivia = HotSpot(-17.3, -63.1, 12.0, 330.0, 0.06, 10, "buena")
    mg._hotspots_chile = lambda: (
        ListaHotspots([bolivia], crateres={"Villarrica": "nube", "Lascar": "visto"}),
        ahora - timedelta(minutes=12))
    mg._live_panel("Villarrica")


def test_guardia_chile_no_cuenta_bolivia_ni_pinta_verde_con_nube():
    at = AppTest.from_function(_app_chile, default_timeout=60).run()
    texto = _textos(at)
    assert not at.exception
    assert "1 más en el mapa, lejos de los volcanes" in texto
    assert "NOAA vio 1 de 2 cráteres (1 con nube)" in texto
    assert "cráter con nube según NOAA" in texto
    assert "#44dd88" not in texto


def test_baseline_compara_a_la_hora_del_scan_que_muestra(comparador, monkeypatch):
    """RAMMB publica con 17 a 27 min de demora: contra la hora del reloj, la
    imagen de hace una semana salía media hora corrida respecto de la de ahora."""
    from tests.test_comparador_window import _dia

    import dashboard.views.comparador as c
    monkeypatch.setattr(c, "_dia_publicado", lambda p, d: (_dia(d, 21), "ok"))
    comparador("_mode_baseline")
    at = AppTest.from_function(_app_comparador, default_timeout=60).run()
    assert not at.exception
    base, ahora = _titulos(at)
    assert "18-Dec 17:40 UTC" in base and "25-Dec 17:40 UTC" in ahora, (base, ahora)
