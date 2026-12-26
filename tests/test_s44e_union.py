"""Costuras de la tanda S44: el "sin detección" de VOLCAT bajo nube no es calma en
ninguna vista, y la luz fija de Villarrica se avisa también en la pared."""
from datetime import datetime, timezone

AHORA = datetime(2026, 12, 26, 5, 0, tzinfo=timezone.utc)
VERDE = "#44dd88"


def _senales(*crateres):
    return {f"V{i}": {"volcan": f"V{i}", "estado": "sin_deteccion", "edad_min": 30,
                      "etiqueta_sector": "x", "crater": c}
            for i, c in enumerate(crateres)}


def test_el_resumen_cuenta_los_tapados():
    from dashboard.volcat_senal import resumen_nacional
    s = _senales("visto", "nube", "no_procesado", None, "fuego")
    assert resumen_nacional(s)["tapados"] == 3


def test_la_pared_no_es_verde_con_un_solo_crater_tapado():
    from dashboard.views.zonas_fullscreen import _resumen_volcat_html
    html = _resumen_volcat_html((_senales("visto", "nube", "visto"), AHORA), ahora=AHORA)
    assert VERDE not in html and "sin ver 1" in html
    html = _resumen_volcat_html((_senales("visto", "visto"), AHORA), ahora=AHORA)
    assert VERDE in html


def test_un_volcan_que_noaa_no_nombra_queda_como_no_se_sabe(monkeypatch):
    from dashboard import volcat_senal as vs
    monkeypatch.setattr(vs, "_senales_de_grupo", lambda s, i, vols, a: {
        v.name: {"volcan": v.name, "estado": "sin_deteccion"} for v in vols})
    out = vs.senales_volcat(ahora=AHORA, crateres={"Lascar": "visto"})
    assert out["Lascar"]["crater"] == "visto" and not vs.tapado(out["Lascar"])
    assert out["Villarrica"]["crater"] is None and vs.tapado(out["Villarrica"])


def test_si_noaa_no_contesta_ningun_crater_se_da_por_visto(monkeypatch):
    from dashboard import volcat_senal as vs
    from dashboard.map_helpers import FDCFNoVerificable
    from dashboard.views import modo_guardia

    def cae():
        raise FDCFNoVerificable()
    monkeypatch.setattr(modo_guardia, "_hotspots_chile", cae)
    assert vs.crateres_nacionales() == {}


def test_la_pared_avisa_la_luz_de_villarrica_solo_de_noche():
    from dashboard.views.zonas_fullscreen import _aviso_luz_fija
    dia = datetime(2026, 12, 26, 16, 0, tzinfo=timezone.utc)
    assert "mapa fijo" in _aviso_luz_fija("Villarrica", AHORA)
    assert _aviso_luz_fija("Villarrica", dia) == "" == _aviso_luz_fija("Llaima", AHORA)
