"""S44b: lo que afirma la vista de un volcán, sólo si se miró."""
from datetime import datetime, timedelta, timezone

import pytest

AHORA = datetime(2026, 12, 26, 3, 30, tzinfo=timezone.utc)


# ── Calor nocturno: la vara no ve la nube baja ──────────────────────────────

@pytest.mark.parametrize("estado", ["encendido", "bajo_limite"])
def test_el_calor_nocturno_no_dice_que_el_crater_estaba_a_la_vista(estado):
    from dashboard.map_helpers import estado_calor_nocturno
    e = estado_calor_nocturno({"estado": estado, "n_visibles": 12,
                               "n_sobre_umbral": 0, "vrp_max_mw": 0.0})
    texto = f"{e['titulo']} {e['detalle']}"
    assert "visible" not in texto and "a la vista" not in texto
    assert "sin nube fría" in texto and "12 cuadros" in texto


def test_bajo_el_limite_avisa_de_la_nube_baja():
    from dashboard.map_helpers import estado_calor_nocturno
    e = estado_calor_nocturno({"estado": "bajo_limite", "n_visibles": 12})
    assert "nube baja" in e["detalle"]
    assert not e["titulo"].startswith("Sin calor")


# ── Señal VOLCAT: "sin detección" con el cráter tapado ──────────────────────

def _volcat(**kw):
    from dashboard.map_helpers import estado_volcat
    return estado_volcat({"estado": "sin_deteccion", "edad_min": 40,
                          "etiqueta_sector": "X (regional 2 km)", **kw})


@pytest.mark.parametrize("crater, motivo", [
    ("nube", "nube"), ("no_procesado", "no procesa"),
    ("sin_lectura", "no procesó"), (None, "no se sabe")])
def test_volcat_sin_deteccion_con_crater_tapado_es_gris(crater, motivo):
    from dashboard.map_helpers import COLOR_SIN_DATO
    e = _volcat(crater=crater)
    assert e["color"] == COLOR_SIN_DATO
    assert motivo in e["detalle"] and "no descarta ceniza" in e["detalle"]
    assert "estado normal" not in e["detalle"]


def test_volcat_sin_deteccion_con_crater_visto_es_verde():
    from dashboard.map_helpers import COLOR_CALMA
    assert _volcat(crater="visto")["color"] == COLOR_CALMA


def test_volcat_dice_si_nadie_reviso_la_nube():
    assert "sin revisar si había nube" in _volcat()["detalle"]


def _cabecera(monkeypatch, crater, viento=None, volcan="Villarrica"):
    """HTML de la cabecera de la grilla, sin red."""
    import dashboard.volcat_senal as vs
    import dashboard.views.modo_guardia_volcan as mgv
    from src.fetch.goes_fdcf import ListaHotspots
    from src.volcanos import get_volcano
    v = get_volcano(volcan)
    hs = ListaHotspots([], crateres={v.name: crater}, bounds={
        "lat_min": v.lat - .35, "lat_max": v.lat + .35,
        "lon_min": v.lon - .35, "lon_max": v.lon + .35})
    salida = []

    class St:
        def markdown(self, t, **k):
            salida.append(t)
    monkeypatch.setattr(mgv, "st", St())
    monkeypatch.setattr(mgv, "_hotspots_volcan_seguro",
                        lambda *a: (hs, datetime.now(timezone.utc)))
    monkeypatch.setattr(mgv, "_wind_at_volcano", lambda *a: viento or {})
    monkeypatch.setattr(vs, "senal_volcat", lambda *a, **k: {
        "estado": "sin_deteccion", "edad_min": 40, "etiqueta_sector": "X"})
    mgv._grid_header.__wrapped__(volcan, bool(viento))
    return "\n".join(salida)


def test_la_cabecera_le_pasa_a_volcat_el_estado_del_crater(monkeypatch):
    from dashboard.map_helpers import COLOR_CALMA
    assert COLOR_CALMA not in _cabecera(monkeypatch, "nube")
    assert COLOR_CALMA in _cabecera(monkeypatch, "visto")


# ── GeoColor de noche ───────────────────────────────────────────────────────

def _pie_geocolor(monkeypatch, volcan, noche, leyenda=False):
    import dashboard.map_helpers as mh
    import dashboard.views.modo_guardia_volcan as mgv
    import src.process.vrp_nocturno as vn
    salida = []

    class St:
        def markdown(self, t, **k):
            salida.append(t)

        def plotly_chart(self, *a, **k):
            pass
    monkeypatch.setattr(mgv, "st", St())
    monkeypatch.setattr(mh, "render_compact_legend",
                        leyenda if callable(leyenda) else lambda *a, **k: None)
    monkeypatch.setattr(mgv, "fetch_volcan_product", lambda *a: (None, "03:20 UTC"))
    monkeypatch.setattr(vn, "es_nocturno", lambda *a: noche)
    receta = next(p for p in mgv.GRID_PANELS if p["id"] == "geocolor")["recipe"]
    mgv._panel_rammb.__wrapped__("geocolor", "GeoColor", receta, volcan, False,
                                 False, 300, show_legend=bool(leyenda))
    return salida[-1]


def test_geocolor_de_noche_explica_nube_baja_y_luces_fijas(monkeypatch):
    pie = _pie_geocolor(monkeypatch, "Lascar", True)
    assert "infrarrojo" in pie.lower() and "celeste = nube baja" in pie
    assert "mapa fijo" in pie and "Villarrica" not in pie
    assert "mapa fijo" not in _pie_geocolor(monkeypatch, "Lascar", False)


def test_villarrica_avisa_de_su_luz_fija(monkeypatch):
    """Con o sin la tira de leyenda. Es una deducción de nueve noches, no un hecho."""
    for leyenda in (True, False):
        pie = _pie_geocolor(monkeypatch, "Villarrica", True, leyenda)
        assert "probablemente" in pie and "noches revisadas" in pie
        assert "No afirma ni descarta incandescencia" in pie


def test_la_leyenda_de_geocolor_dice_infrarrojo_y_nube_baja():
    from dashboard.map_helpers import _PRODUCT_NOTES
    nota = _PRODUCT_NOTES["geocolor"]
    for t in ("infrarrojo", "celeste = nube baja", "luces fijas"):
        assert t in nota


# ── Viento: sólo el que pasa sobre el cráter, y desde dónde viene ───────────

VIENTO = {"speed": 20.0, "direction": 250.0, "u": 18.8, "v": 6.8}


def test_los_niveles_bajo_la_cumbre_no_se_muestran():
    from dashboard.map_helpers import niveles_sobre_cumbre
    from src.volcanos import get_volcano
    assert niveles_sobre_cumbre(get_volcano("Lascar").elevation) == ("300hPa", "500hPa")
    assert niveles_sobre_cumbre(get_volcano("Parinacota").elevation) == ("300hPa",)
    assert "850hPa" in niveles_sobre_cumbre(get_volcano("Chaiten").elevation)


def test_no_se_pide_el_viento_bajo_la_cumbre(monkeypatch):
    import dashboard.views.modo_guardia_volcan as mgv
    pedidos = []
    monkeypatch.setattr(mgv, "fetch_wind_point",
                        lambda *a, level: pedidos.append(level) or dict(VIENTO))
    assert set(mgv._wind_at_volcano.__wrapped__(-23.37, -67.73, 5592)) == {
        "300hPa", "500hPa"}
    assert "850hPa" not in pedidos


def test_la_cabecera_dice_desde_donde_viene_y_que_nivel_falta(monkeypatch):
    html = _cabecera(monkeypatch, "visto", {"300hPa": VIENTO, "500hPa": VIENTO}, "Lascar")
    assert "500hPa 20 km/h desde 250° (O)" in html and "@" not in html
    assert "850hPa bajo la cumbre" in html


def test_la_leyenda_nombra_solo_los_niveles_dibujados():
    from dashboard.map_helpers import WIND_LEVELS_VIZ, _symbol_html
    s = _symbol_html("wind", ("300hPa", "500hPa"))
    assert "300/500 hPa" in s and "850" not in s and WIND_LEVELS_VIZ[2][2] not in s
    assert "300/500/850 hPa" in _symbol_html("wind")


# ── Tira de altura ──────────────────────────────────────────────────────────

def test_el_disparo_dice_a_que_distancia_esta_el_foco():
    from types import SimpleNamespace

    from dashboard.map_helpers import aviso_altura_disparada
    focos = [SimpleNamespace(lat=-39.42 + 0.5, lon=-71.93),
             SimpleNamespace(lat=-39.42 + 0.25, lon=-71.93)]
    t = aviso_altura_disparada(focos, -39.42, -71.93)
    assert "2 hot spot" in t and "a 28 km del cráter" in t
    assert "en el cráter" not in t


def test_sin_disparo_con_nube_dice_que_no_se_sabe():
    from dashboard.map_helpers import aviso_altura_sin_disparo
    ahora = datetime.now(timezone.utc)
    t = aviso_altura_sin_disparo(ahora, "78 MB", crater="nube")
    assert "no se sabe si lo hay en el cráter" in t and "nube" in t
    assert "no se sabe" not in aviso_altura_sin_disparo(ahora, "78 MB", crater="visto")


# ── Rótulos ─────────────────────────────────────────────────────────────────

def test_un_foco_a_60_km_no_es_verde_ni_gris():
    from types import SimpleNamespace

    from dashboard.map_helpers import (COLOR_CALMA, COLOR_NEUTRO, COLOR_SIN_DATO,
                                       kpi_hotspot_cercano)
    foco = SimpleNamespace(temp_k=330.0, frp_mw=5.0)
    color = kpi_hotspot_cercano(foco, 60.0, AHORA - timedelta(minutes=8), ahora=AHORA,
                                crater="visto")[0]
    assert color == COLOR_NEUTRO and color not in (COLOR_CALMA, COLOR_SIN_DATO)


def test_la_btd_de_rammb_dice_sus_bandas():
    """El producto es split_window_difference_10_3-12_3."""
    from dashboard.map_helpers import _PRODUCT_LABELS_TV
    r = _PRODUCT_LABELS_TV["split_window_difference_10_3-12_3"]
    assert "10,3" in r and "11" not in r


def test_el_loop_vacio_no_descarta_ceniza():
    from dashboard.volcat_loop import NOTA_VACIO
    assert "ni descarta ceniza" in NOTA_VACIO and "no detecta" not in NOTA_VACIO


def test_sin_guiones_largos_en_el_texto_de_la_vista_de_volcan():
    import ast
    from pathlib import Path
    raiz = Path(__file__).resolve().parents[1] / "dashboard"
    malos = []
    for f in ("views/modo_guardia_volcan.py", "views/volcat_viewer.py",
              "volcat_loop.py", "map_helpers.py", "exports.py"):
        arbol = ast.parse((raiz / f).read_text("utf-8"))
        docs = {id(n.body[0].value) for n in ast.walk(arbol)
                if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef))
                and n.body and isinstance(n.body[0], ast.Expr)}
        malos += [f"{f}:{n.lineno}" for n in ast.walk(arbol)
                  if isinstance(n, ast.Constant) and isinstance(n.value, str)
                  and id(n) not in docs and "gotcha" not in n.value
                  and any(c in n.value for c in "\u2014\u2013")]
    assert not malos, malos


@pytest.mark.parametrize("volcan, noche, sale", [
    ("Villarrica", True, True), ("Villarrica", False, False), ("Lascar", True, False)])
def test_la_tira_avisa_de_la_luz_solo_en_villarrica_y_de_noche(monkeypatch, volcan,
                                                              noche, sale):
    """El pie puede quedar bajo el borde: el aviso corto va arriba del mapa."""
    import streamlit

    import dashboard.map_helpers as mh
    tira, dibujar = [], mh.render_compact_legend
    monkeypatch.setattr(streamlit, "markdown", lambda t, **k: tira.append(t))

    def _leyenda(*a, **k):
        dibujar(*a, **k)
    with monkeypatch.context() as m:
        _pie_geocolor(m, volcan, noche, leyenda=_leyenda)
    assert ("probable mapa fijo de luces" in "".join(tira)) is sale
