"""El Loop 2h abre en lo más nuevo, se actualiza y no congela una falla.

Por qué importa: abría parado en el cuadro de hace casi 2 h, con el botón
encima de la hora, y una falla de RAMMB quedaba 10 minutos como "no hay
cuadros".
"""
from __future__ import annotations

import numpy as np
import pytest

from dashboard.views import loop_volcan as L
from src.volcanos import get_volcano

TSS = tuple(f"2026122517{m:02d}21" for m in (50, 40, 30))   # nuevo -> viejo


@pytest.fixture()
def rammb(monkeypatch):
    estado = {"falla": set(), "hueco": set(), "pedidos": 0}

    def frame(product, ts, bounds, zoom):
        estado["pedidos"] += 1
        if ts in estado["falla"]:
            return None, 1.0
        return (np.full((20, 20, 3), int(ts[10:12]), np.uint8),
                0.3 if ts in estado["hueco"] else 0.0)

    monkeypatch.setattr(L, "fetch_frame_detallado", frame)
    L._fetch_loop_frames.clear()
    return estado


def _fig():
    v = get_volcano("Villarrica")
    return L._build_loop_figure(L._loop_frames("geocolor", v.lat, v.lon, TSS), v)


def test_abre_en_el_cuadro_mas_nuevo_con_su_hora(rammb):
    fig = _fig()
    assert "17:50 UTC" in fig.layout.title.text and "Chile" in fig.layout.title.text
    assert fig.layout.images[0].source == fig.frames[-1].layout.images[0].source


def test_reproducir_da_vueltas_y_no_tapa_la_hora(rammb):
    menu = _fig().layout.updatemenus[0]
    orden, opciones = menu.buttons[0].args
    assert list(orden[:4]) == ["0", "1", "2", "0"], "no vuelve a empezar"
    # Plotly.animate no tiene opción `loop`: prometía un ciclo que no existía.
    assert "loop" not in opciones
    assert (menu.x, menu.xanchor) == (1.0, "right")


def test_la_falla_no_queda_en_cache(rammb):
    v = get_volcano("Villarrica")
    rammb["falla"].update(TSS)
    assert L._loop_frames("geocolor", v.lat, v.lon, TSS) == []
    rammb["falla"].clear()
    assert len(L._loop_frames("geocolor", v.lat, v.lon, TSS)) == 3
    n = rammb["pedidos"]
    L._loop_frames("geocolor", v.lat, v.lon, TSS)
    assert rammb["pedidos"] == n, "completo sí se memoriza"


def test_cuadro_con_hueco_lo_dice(rammb):
    rammb["hueco"].add(TSS[0])
    assert "sin imagen en el 30 %" in _fig().layout.title.text


def test_el_loop_se_refresca_solo():
    """Sin `run_every` la pestaña abierta quedaba en los cuadros de la carga."""
    import ast
    import inspect
    fn = next(n for n in ast.parse(inspect.getsource(L)).body
              if isinstance(n, ast.FunctionDef) and n.name == "_loop_vivo")
    deco = [ast.unparse(d) for d in fn.decorator_list]
    assert any("fragment" in d and "run_every" in d for d in deco), deco
    llamadas = {ast.unparse(n.func) for n in ast.walk(fn)
                if isinstance(n, ast.Call)}
    assert "get_latest_timestamps" in llamadas, (
        "los timestamps se piden DENTRO del fragment: por argumento quedan fijos")
