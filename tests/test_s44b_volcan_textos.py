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

def _pie_geocolor(monkeypatch, volcan, noche):
    import dashboard.views.modo_guardia_volcan as mgv
    import src.process.vrp_nocturno as vn
    salida = []

    class St:
        def markdown(self, t, **k):
            salida.append(t)

        def plotly_chart(self, *a, **k):
            pass
    monkeypatch.setattr(mgv, "st", St())
    monkeypatch.setattr(mgv, "fetch_volcan_product", lambda *a: (None, "03:20 UTC"))
    monkeypatch.setattr(vn, "es_nocturno", lambda *a: noche)
    receta = next(p for p in mgv.GRID_PANELS if p["id"] == "geocolor")["recipe"]
    mgv._panel_rammb.__wrapped__("geocolor", "GeoColor", receta, volcan, False,
                                 False, 300, show_legend=False)
    return salida[-1]


def test_geocolor_de_noche_explica_nube_baja_y_luces_fijas(monkeypatch):
    pie = _pie_geocolor(monkeypatch, "Lascar", True)
    assert "infrarrojo" in pie.lower() and "celeste = nube baja" in pie
    assert "mapa fijo" in pie and "Villarrica" not in pie
    assert "mapa fijo" not in _pie_geocolor(monkeypatch, "Lascar", False)


def test_villarrica_avisa_de_su_luz_fija(monkeypatch):
    pie = _pie_geocolor(monkeypatch, "Villarrica", True)
    assert "no prueba incandescencia" in pie


def test_la_leyenda_de_geocolor_dice_infrarrojo_y_nube_baja():
    from dashboard.map_helpers import _PRODUCT_NOTES
    nota = _PRODUCT_NOTES["geocolor"]
    for t in ("infrarrojo", "celeste = nube baja", "luces fijas"):
        assert t in nota
