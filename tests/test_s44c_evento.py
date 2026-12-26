"""Modo Evento: lo que se anuncia es lo que se ve.

Los anillos de 50 y 100 km se dibujaban fuera del cuadro (unos 44 km) y la ayuda
los ofrecía para medir la pluma.
"""
import numpy as np
import pytest

from dashboard.views import modo_evento as ME
from src.volcanos import PRIORITY_VOLCANOES, get_volcano


@pytest.mark.parametrize("nombre", [n for n in PRIORITY_VOLCANOES if "Chillan" not in n])
def test_todo_anillo_dibujado_cabe_en_el_cuadro(nombre):
    v = get_volcano(nombre)
    fig = ME._ash_fig(np.zeros((9, 9, 3), np.uint8), v.lat, v.lon, "x", show_rings=True)
    x0, x1 = fig.layout.xaxis.range
    y0, y1 = fig.layout.yaxis.range
    assert (x0, x1) == (v.lon - ME.RADIUS_DEG, v.lon + ME.RADIUS_DEG), "cambió el encuadre"
    anillos = [t for t in fig.data if t.mode == "lines"]
    assert len(anillos) >= 3
    for t in anillos:
        assert x0 <= min(t.x) and max(t.x) <= x1 and y0 <= min(t.y) and max(t.y) <= y1
    rotulos = {a.text for a in fig.layout.annotations}
    assert rotulos == {f"{r} km" for r in ME.anillos_en_cuadro(v.lat)}


def test_el_manual_nombra_los_anillos_que_se_ven():
    from dashboard.manuals import _MANUALS
    r = ME.anillos_en_cuadro(get_volcano("Villarrica").lat)
    assert f"{', '.join(map(str, r[:-1]))} y {r[-1]} km" in _MANUALS["evento"][1]
