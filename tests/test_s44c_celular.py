"""En el celular, estado y mapa van antes que los controles.

Con las columnas apiladas había que bajar entre una pantalla y media y dos pantallas
para ver el primer mapa. El orden lo pone el CSS; aquí se cuida que cada vista siga
metiendo sus controles en un contenedor que esa regla alcance.
"""
import ast
import re
from pathlib import Path

import pytest

VISTAS = Path(__file__).resolve().parents[1] / "dashboard" / "views"


def _dentro(vista, clave):
    """Fuente de lo que va dentro de `with st.container(key=clave)`."""
    t = (VISTAS / vista).read_text(encoding="utf-8")
    for n in ast.walk(ast.parse(t)):
        if isinstance(n, ast.With) and any(
                isinstance(k.value, ast.Constant) and k.value.value == clave
                for i in n.items if isinstance(i.context_expr, ast.Call)
                for k in i.context_expr.keywords if k.arg == "key"):
            return ast.get_source_segment(t, n)
    raise AssertionError(f"{vista} ya no tiene el contenedor {clave}")


@pytest.mark.parametrize("vista,clave,control", [
    ("live_viewer.py", "ctl_operacional", '"live_volc_layer"'),
    ("modo_guardia.py", "ctl_zonas", '"mg_zonas_product"'),
    ("modo_guardia.py", "ctl_chile", '"mg_chile_selector"'),
    ("modo_evento.py", "ctl_evento", '"evento_volcan"'),
])
def test_los_controles_van_en_el_contenedor_que_baja(vista, clave, control):
    dentro = _dentro(vista, clave)
    assert control in dentro
    for mapa in ("plotly_chart", "_live_panel(", "_grid_4_zonas(", "pestanas_perezosas("):
        assert mapa not in dentro, f"{mapa} bajaría junto con los controles"


def test_la_regla_alcanza_a_esas_claves_solo_en_pantalla_angosta():
    from dashboard.style import CUSTOM_CSS
    bloque = CUSTOM_CSS[CUSTOM_CSS.index("@media (max-width: 640px)"):]
    assert re.search(r'st-key-ctl_"\]\) \{ order: 10; \}', bloque)
    assert 'st-key-kpi_"' in bloque
    assert "st-key-ctl_" not in CUSTOM_CSS[:CUSTOM_CSS.index("@media (max-width: 640px)")]
