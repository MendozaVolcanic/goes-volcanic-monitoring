"""Una sola tabla de colores para Ash RGB y SO2 RGB, la de las guías oficiales.

La app tenía tres leyendas de Ash RGB distintas y ninguna calzaba con la receta:
verde lima = cirros (es SO2), cian = nube de hielo (es la superficie), negro =
suelo cálido (es cirro). En SO2 RGB enseñaba que el verde es SO2, cuando casi
siempre es nube baja y el SO2 alto sale naranja o amarillo.
"""
import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
GUIAS = {"eumetsat_ash": "GOES_Ash_RGB.pdf", "jma_so2": "Quick_Guide_SO2_RGB.pdf"}


def _filas(prod):
    from dashboard.colores_rgb import TABLA_RGB
    return TABLA_RGB[prod]


@pytest.mark.parametrize("prod", GUIAS)
def test_los_colores_son_los_recuadros_de_la_guia(prod):
    """Lee los rellenos del propio PDF: si alguien ajusta un color a ojo, falla."""
    fitz = pytest.importorskip("fitz")
    pag = fitz.open(RAIZ / "docs" / GUIAS[prod])[1]
    recuadros = set()
    for d in pag.get_drawings():
        r = d["rect"]
        if d.get("fill") and 15 < r.width < 25 and r.x0 < 25:
            recuadros.add("#" + "".join(f"{round(255 * c):02x}" for c in d["fill"]))
    tabla = {f.color for f in _filas(prod) if f.de_recuadro}
    assert tabla <= recuadros, tabla - recuadros
    assert len(tabla) >= 7


def test_lo_que_estaba_al_reves():
    ash = {f.corto: f for f in _filas("eumetsat_ash")}
    so2 = {f.corto: f for f in _filas("jma_so2")}
    assert "verde brillante" in ash["SO2"].nombre_color
    assert "negro" in ash["Nube alta delgada"].nombre_color
    assert "café" in ash["Nube alta espesa"].nombre_color
    superficie, = [f for f in _filas("eumetsat_ash") if f.corto.startswith("Superficie")]
    assert "celeste" in superficie.nombre_color
    assert "naranja" in so2["SO2 alto, fondo frío"].nombre_color
    assert "amarillo" in so2["SO2 alto, fondo tibio"].nombre_color
    assert "verde" in so2["Nube baja o media"].nombre_color


def test_la_tira_y_el_desplegable_salen_de_la_misma_tabla():
    from dashboard.colores_rgb import leyenda_html
    from dashboard.map_helpers import _LEGEND_ITEMS
    for prod in GUIAS:
        filas = _filas(prod)
        assert _LEGEND_ITEMS[prod] == [(f.color, f.corto) for f in filas if f.en_tira]
        html = leyenda_html(prod)
        for f in filas:
            assert f.color in html and f.nombre_color in html, f


def test_la_receta_escrita_es_la_de_la_guia():
    from dashboard.map_helpers import _PRODUCT_LABELS_TV, RGB_PRODUCTS
    from dashboard.colores_rgb import RECETAS
    from dashboard.views.modo_guardia_volcan import GRID_PANELS
    receta = {p: r for p, _l, r in RGB_PRODUCTS}
    grilla = {p["id"]: p["recipe"] for p in GRID_PANELS}
    for texto in (receta["jma_so2"], _PRODUCT_LABELS_TV["jma_so2"], grilla["jma_so2"]):
        assert "B09-B10 / B13-B11 / B13" in texto
    assert {p: grilla[p] for p in RECETAS} == RECETAS


def test_la_leyenda_lateral_sale_de_la_misma_tabla(monkeypatch):
    """`style.ash_legend` (Ash + BTD y VOLCAT) tenía su propia lista: "Superficie" gris
    azulado y "Nubes" café, sin separar nube alta de nube baja."""
    import dashboard.style as estilo
    salida = []
    monkeypatch.setattr(estilo.st, "markdown", lambda html, **k: salida.append(html))
    estilo.ash_legend()
    pares = dict(re.findall(r'background:(#[0-9a-f]{6})"></div><span>(.*?)</span>',
                            "".join(salida)))
    por_rotulo = {t: c for c, t in pares.items()}
    for f in _filas("eumetsat_ash"):
        if f.en_tira:
            assert f.corto in por_rotulo, f.corto
            if f.corto != "SO2":      # el suyo es medido: ver ash_legend
                assert por_rotulo[f.corto] == f.color


def test_no_quedan_las_frases_falsas():
    fuente = (RAIZ / "dashboard" / "views" / "live_viewer.py").read_text(encoding="utf-8")
    fuente += (RAIZ / "dashboard" / "map_helpers.py").read_text(encoding="utf-8")
    for frase in ("absorcion fuerte a 8.6 um baja G", "Cirros / nubes altas",
                  "dioxido de azufre = verde brillante", "nubes = cyan/blanco",
                  "Superficie caliente sin nubes", "B07-B09", "BT(7.3) - BT(8.6)"):
        assert frase not in fuente, frase
    # Una sola fuente: la vista no vuelve a escribir su propia tabla de colores.
    assert not re.search(r"<th[^>]*>Interpretacion", fuente)
