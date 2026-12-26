"""Los manuales describen lo que la app hace hoy.

Por qué: el manual es lo que lee el turno cuando duda de lo que ve. En dic-2026 decía
que la ceniza era azul en el mapa BTD (es roja), que el Comparador restaba dos
productos y que Series traía hot spots. Nada comparaba el texto con el código.

Cada prueba saca el valor del código y lo busca en el manual, para que un cambio de
pestañas, ventanas, parámetros o colores obligue a corregir el texto.
"""

import ast
import re
from pathlib import Path

import pytest

from dashboard.manuals import _MANUALS

RAIZ = Path(__file__).parent.parent
VISTAS = RAIZ / "dashboard" / "views"


def _fuente(nombre: str) -> str:
    return (VISTAS / nombre).read_text(encoding="utf-8")


def _constante(nombre_archivo: str, constante: str):
    """Valor literal de una constante de módulo, sin importar la vista."""
    for nodo in ast.parse(_fuente(nombre_archivo)).body:
        if isinstance(nodo, ast.Assign) and any(
                getattr(t, "id", "") == constante for t in nodo.targets):
            return ast.literal_eval(nodo.value)
    raise AssertionError(f"{constante} ya no está en {nombre_archivo}")


def _pestanas(nombre_archivo: str, funcion: str) -> list[list[str]]:
    """Rótulos de cada llamada a `funcion([...])` o `funcion(variable)`.

    La lista puede venir en una variable de la vista y un rótulo puede ser un f-string
    con el número de paneles: se resuelven los dos. Un rótulo que no se pueda resolver
    hace fallar la prueba; saltárselo sería dejar de vigilar esa pestaña.
    """
    from dashboard.views.modo_guardia_volcan import GRID_PANELS

    arbol = ast.parse(_fuente(nombre_archivo))
    out = []
    for nodo in ast.walk(arbol):
        if not (isinstance(nodo, ast.Call) and nodo.args
                and funcion in (getattr(nodo.func, "attr", ""),
                                getattr(nodo.func, "id", ""))):
            continue
        lista = nodo.args[0]
        if isinstance(lista, ast.Name):
            lista, = [a.value for a in ast.walk(arbol) if isinstance(a, ast.Assign)
                      and any(getattr(t, "id", "") == nodo.args[0].id
                              for t in a.targets)]
        out.append([eval(compile(ast.Expression(e), nombre_archivo, "eval"),
                         {"GRID_PANELS": GRID_PANELS}) for e in lista.elts])
    return out


def _texto(clave: str) -> str:
    """Manual en una sola línea, para que un salto no parta una frase."""
    return re.sub(r"\s+", " ", _MANUALS[clave][1])


def test_sin_guiones_largos_ni_medios():
    fuente = (RAIZ / "dashboard" / "manuals.py").read_text(encoding="utf-8")
    assert fuente.count("\u2014") == 0
    assert fuente.count("\u2013") == 0


def test_cada_vista_que_pide_un_manual_lo_encuentra():
    """`render_manual` calla si la clave no existe: el turno no vería nada."""
    pedidas = set()
    for ruta in VISTAS.glob("*.py"):
        pedidas |= set(re.findall(r'render_manual\("(\w+)"\)',
                                  ruta.read_text(encoding="utf-8")))
    assert pedidas == set(_MANUALS)


@pytest.mark.parametrize("clave, archivo, funcion", [
    ("comparador", "comparador.py", "tabs"),
    ("guardia", "modo_guardia.py", "pestanas_perezosas"),
    ("ash", "ash_viewer.py", "tabs"),
])
def test_el_manual_nombra_todas_las_pestanas(clave, archivo, funcion):
    listas = _pestanas(archivo, funcion)
    assert len(listas) == 1 and len(listas[0]) >= 4, listas
    faltan = [r for r in listas[0] if r not in _texto(clave)]
    assert not faltan, f"el manual '{clave}' no nombra {faltan}"


def test_la_ceniza_es_del_color_del_mapa_btd():
    from dashboard.style import BTD_COLORSCALE

    def _rgb(hexa):
        return [int(hexa[i:i + 2], 16) for i in (1, 3, 5)]

    negativo, positivo = _rgb(BTD_COLORSCALE[0][1]), _rgb(BTD_COLORSCALE[-1][1])
    assert negativo[0] > negativo[2], "lo negativo ya no es rojo: corrige el manual"
    assert positivo[2] > positivo[0], "lo positivo ya no es azul: corrige el manual"
    texto = _texto("ash")
    assert "rojo y naranja son negativos, posible ceniza" in texto
    assert "Celeste y azul son positivos: nube" in texto


def test_las_duraciones_de_loops_son_las_del_selector():
    horas = [f // 6 for f in _constante("rammb_viewer.py", "FRAME_OPTIONS").values()]
    esperado = ", ".join(map(str, horas[:-1])) + f" o {horas[-1]} horas"
    assert esperado in _texto("loops")


def test_las_ventanas_de_series_son_las_del_selector():
    horas = [n // 6 for n, _ in
             _constante("timeseries_viewer.py", "WINDOW_OPTIONS").values()]
    esperado = ", ".join(map(str, horas[:-1])) + f" o {horas[-1]} h"
    assert esperado in _texto("series")


def test_los_eventos_de_backfill_son_los_disponibles():
    eventos = _constante("backfill_viewer.py", "AVAILABLE_BACKFILLS")
    texto = _texto("backfill").replace("Láscar", "Lascar")
    for rotulo in eventos:
        assert rotulo.split(" (")[0] in texto, rotulo


def test_los_parametros_de_backfill_existen_en_el_script():
    script = (RAIZ / "scripts" / "build_backfill.py").read_text(encoding="utf-8")
    reales = set(re.findall(r'add_argument\("(--[\w-]+)"', script))
    nombrados = set(re.findall(r"(?<![\w-])--[a-z][\w-]*", _MANUALS["backfill"][1]))
    assert nombrados and nombrados <= reales, nombrados - reales


def test_los_nombres_de_vista_son_los_de_la_app():
    app = (RAIZ / "dashboard" / "app.py").read_text(encoding="utf-8")
    bloque = app[app.index("PAGE_SLUGS = {"):]
    slugs = set(re.findall(r'"([a-z]+)":', bloque[:bloque.index("}")]))
    texto = _texto("guardia")
    lista = texto[texto.index("`?vista=` acepta"):texto.index("Con `&fullscreen=1`")]
    assert set(re.findall(r"`([a-z]+)`", lista)) == slugs


def test_los_modos_de_sala_del_manual_existen():
    texto = _texto("guardia")
    modos = set(re.findall(r"fullscreen=1&tv=(\w+)", texto))
    assert modos == {"1", "chile", "mosaico", "volcan"}
    fuente = _fuente("modo_guardia.py")
    for modo in modos - {"1"}:
        assert f'tv_mode == "{modo}"' in fuente
    # Los segundos por lámina también salen del código.
    assert f'{_constante("zonas_fullscreen.py", "TV_SLOT_SECONDS")} s cada lámina' in texto
    for archivo in ("modo_guardia.py", "mosaico_chile.py"):
        s = _constante(archivo, "ROTATION_SECONDS")
        assert f"cambia de producto cada {s} s" in texto


def test_los_umbrales_de_los_indicadores_son_los_del_codigo():
    from src.process import volcat_deteccion as vd
    from src.process import vrp_nocturno as vn

    texto = _texto("operacional")
    assert f"más de {vd.AREA_EXTENSO_KM2:,.0f} km²".replace(",", ".") in texto
    assert f"{vd.VOLCAT_ATRASO_MIN} min o más" in texto
    assert f"{vn.UMBRAL_MW:.0f} MW" in texto
    assert f"al menos {vn.CUADROS_ENC_MIN} cuadros" in texto
    assert vn.FRACCION_MIN == 0.25 and "cuarta parte" in texto


def test_ningun_estado_verde_o_vacio_se_presenta_como_calma():
    """La ausencia de señal no descarta actividad y el manual lo dice."""
    assert "No descarta una pluma chica" in _texto("operacional").replace("**", "")
    assert "No es un volcán frío" in _texto("operacional").replace("**", "")
    assert "no es calma" in _texto("heatmap")
    assert "no descarta una pluma" in _texto("ash")
    assert "no dice nada del estado del volcán" in _texto("volcat")


def test_no_vuelven_los_enlaces_muertos():
    """Comprobados el 25-12-2026: 404, o un DOI que no existe."""
    fuente = (RAIZ / "dashboard" / "manuals.py").read_text(encoding="utf-8")
    for muerto in ("10.1029/2017JD027858", "product_fire_fhs",
                   "ATBD_GOES-R_FDC_v2.5", "VolAsh_v3.0_Jul2012",
                   "pdf_rgb_quick_guide_ash", "streamlit.app"):
        assert muerto not in fuente, muerto


def test_tampoco_en_las_leyendas():
    """Comprobados el 26-12-2026: 404, o un dominio que ya no existe."""
    fuente = (RAIZ / "dashboard" / "colores_rgb.py").read_text(encoding="utf-8")
    for muerto in ("QuickGuide_GOESR_AshRGB_final", "VolcanicAshRGB.pdf",
                   "sentinel.esa.int", "340691a0"):
        assert muerto not in fuente, muerto


def test_la_marca_del_evento_viaja_en_la_url_y_el_manual_lo_dice():
    from dashboard.navegacion import publicar_inicio_en_url
    import datetime as dt
    url = {}
    publicar_inicio_en_url({"event_start_Lascar": dt.datetime(2026, 11, 4, 15)}, url,
                           "Lascar")
    assert url["inicio"]
    assert "queda en la dirección de la página" in _texto("evento").replace("**", "")


def test_la_regla_de_contacto_del_manual_es_la_del_codigo():
    from src.process.scene import CONTACTO_KM
    for clave in ("operacional", "volcat"):
        assert f"{CONTACTO_KM:.0f} km o menos de la cumbre" in _texto(clave)


def test_las_laminas_de_la_sala_son_las_que_dice_el_manual():
    from dashboard.views import zonas_fullscreen as zf
    laminas = len(zf.PRODUCT_LIST) + 1 + len(zf.TV_VOLCAN_ZOOMS) + 1
    assert f"{laminas} láminas, {zf.TV_SLOT_SECONDS} s cada lámina" in _texto("guardia")
