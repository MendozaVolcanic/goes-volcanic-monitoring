"""Las vistas de consulta enseñan los mismos colores que el resto de la app.

Por qué importa: Loops y Backfill decían que en SO2 RGB el verde brillante es SO2.
En esa receta el verde es sobre todo nube baja y media; quien aprende el color
en esas vistas lee gas donde hay nube.
"""
import re
from pathlib import Path

from dashboard import colores_rgb as C

VISTAS = Path(__file__).resolve().parents[1] / "dashboard" / "views"


def test_backfill_describe_los_rgb_con_la_tabla_unica():
    from dashboard.views.backfill_viewer import PRODUCT_INFO
    for p in ("eumetsat_ash", "jma_so2", "geocolor"):
        assert PRODUCT_INFO[p] == C.nota(p) and PRODUCT_INFO[p] in C.NOTAS[p]
    assert "nube baja" in PRODUCT_INFO["jma_so2"]


def test_loops_describe_los_rgb_con_la_tabla_unica():
    fuente = (VISTAS / "rammb_viewer.py").read_text(encoding="utf-8")
    for p in ("eumetsat_ash", "jma_so2", "geocolor"):
        assert f"{{nota('{p}')}}" in fuente, p


def test_ninguna_vista_llama_so2_al_verde():
    malas = []
    for ruta in VISTAS.glob("*.py"):
        t = ruta.read_text(encoding="utf-8").lower()
        malas += [(ruta.name, m) for m in re.findall(
            r"(?:so2|azufre)\W{1,3}(?:rgb\W+)?verde brillante|verde brillante\W+(?:es )?so2", t)]
    assert not malas, malas


def test_la_tira_avisa_que_de_noche_el_suelo_cambia_de_color():
    """De noche el suelo seco sale gris o rosado y se leía como nube baja."""
    superficie = [t for _c, t in C.tira("eumetsat_ash") if t.startswith("Superficie")]
    assert len(superficie) == 1
    assert "noche" in superficie[0] and "gris o rosado" in superficie[0]


def test_geocolor_dice_que_las_luces_no_son_de_ahora():
    n = C.nota("geocolor")
    assert "capa fija" in n and "celeste es nube baja" in n
