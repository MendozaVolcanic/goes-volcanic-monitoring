"""La pared del Modo Sala: mismos cortes que la app, y dice que la pluma se corre."""
from __future__ import annotations

import contextlib
import io
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from dashboard import map_helpers as MH
from dashboard.views import zonas_fullscreen as ZF

RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture()
def pantalla(monkeypatch):
    dicho: list[str] = []
    monkeypatch.setattr(ZF.st, "markdown", lambda b, *a, **k: dicho.append(b))
    monkeypatch.setattr(ZF.st, "container", lambda *a, **k: contextlib.nullcontext())
    return dicho


@pytest.mark.parametrize("edad", [5, 18, MH.LATENCIA_NORMAL_MAX_MIN,
                                  MH.LATENCIA_NORMAL_MAX_MIN + 1,
                                  MH.LATENCIA_ATRASO_MIN + 1])
def test_el_semaforo_usa_los_cortes_de_toda_la_app(pantalla, edad):
    ZF._render_tv_status(
        datetime.now(timezone.utc) - timedelta(minutes=edad, seconds=5), "Ash RGB")
    esperado = MH.COLOR_LATENCIA[MH.nivel_latencia(edad)]
    assert f"color:{esperado}" in pantalla[0]


def test_volcat_conserva_sus_cortes(pantalla, monkeypatch):
    """SSEC publica 30 a 50 min después: con los de RAMMB estaría siempre en ámbar."""
    *_, kw = ZF._hora_del_slot("volcat_zonas", None, [])
    ZF._render_tv_status(datetime.now(timezone.utc) - timedelta(minutes=50), "VOLCAT", **kw)
    assert MH.COLOR_LATENCIA["normal"] in pantalla[0]


@pytest.mark.parametrize("kind,val", [("rgb", "eumetsat_ash"), ("volcat_zonas", None),
                                      ("volcat_row", ["Villarrica"])])
def test_la_franja_dice_que_la_pluma_alta_sale_corrida(pantalla, kind, val):
    from src.process.parallax import corrimiento_km
    from src.volcanos import get_volcano
    ZF._franja_del_slot(kind, val, True, True)
    texto = " ".join(pantalla)
    v = get_volcano("Villarrica")
    km = f"{corrimiento_km(v.lat, v.lon, 10000):.0f} km"
    assert "corrida" in texto and "sur" in texto and f"{km} en Villarrica" in texto


def test_la_lamina_del_volcan_lleva_el_aviso_fuera_de_la_imagen(monkeypatch):
    from dashboard.views import modo_guardia_volcan as MV
    monkeypatch.setattr(MV, "fetch_volcan_product", lambda *a: (
        np.full((40, 40, 3), 255, np.uint8), "16:50 UTC · 13:50 Chile (UTC-3)"))
    tamanos = []
    real = ZF._compose_volcan_panels
    monkeypatch.setattr(ZF, "_compose_volcan_panels", lambda *a: (
        lambda im: tamanos.append(im.size) or im)(real(*a)))
    png, _ = ZF._volcan_zoom_png.__wrapped__("Llaima", "x", False)
    img = np.asarray(Image.open(io.BytesIO(png)).convert("L"))
    ancho, alto = tamanos[0]
    assert img.shape[1] == ancho and img.shape[0] > alto, "tapa la imagen"
    banda = img[alto:]
    assert (banda > 120).sum() > 300, "la banda va vacía"
    assert (banda[:, -8:] > 120).sum() == 0, "el texto se corta a la derecha"


def test_el_manual_dice_los_cortes_del_semaforo():
    from dashboard.manuals import _MANUALS
    t = re.sub(r"\s+", " ", _MANUALS["guardia"][1])
    assert (f"verde hasta {MH.LATENCIA_NORMAL_MAX_MIN} min" in t
            and f"rojo desde {MH.LATENCIA_ATRASO_MIN}" in t)


def test_el_menu_de_streamlit_no_tapa_el_reloj():
    fuente = (RAIZ / "dashboard/views/modo_guardia.py").read_text(encoding="utf-8")
    tv = fuente[fuente.index("if tv_mode:"):fuente.index('if tv_mode == "chile"')]
    regla = re.search(r"([^{}]*)\{ display: none !important; \}\s*/\* El <a> de Salir", tv)
    assert regla and "stMainMenu" in regla[1]


def test_el_boton_de_sala_promete_la_cadencia_real():
    """Decía 15 s y la rotación dura TV_SLOT_SECONDS."""
    fuente = (RAIZ / "dashboard/views/modo_guardia.py").read_text(encoding="utf-8")
    boton = fuente[fuente.index("🖥 Modo Sala (rota"):][:120]
    assert "{TV_SLOT_SECONDS} s" in boton


@pytest.mark.parametrize("url,propio", [
    ({"vista": "guardia", "tv": "chile"}, True), ({"vista": "guardia", "tv": "1"}, True),
    ({"vista": "evento", "tv": "1"}, False), ({"vista": "guardia"}, False)])
def test_la_sala_trae_un_solo_boton_de_salir(url, propio):
    """`tv=chile` faltaba en la lista y mostraba dos. Fuera de Guardia, un `tv` que
    quedó en la dirección no puede dejar la pantalla completa sin salida."""
    import ast
    from types import SimpleNamespace
    arbol = ast.parse((RAIZ / "dashboard/app.py").read_text(encoding="utf-8"))
    expr, = [n.value for n in ast.walk(arbol) if isinstance(n, ast.Assign)
             and getattr(n.targets[0], "id", "") == "_tv_active"]
    activo = eval(compile(ast.Expression(expr), "app.py", "eval"),
                  {"st": SimpleNamespace(query_params=url), "bool": bool})
    assert activo is propio
