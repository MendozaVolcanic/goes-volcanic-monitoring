"""La serie de SO2 cuenta píxeles verdes, y en esa receta el verde es sobre todo nube baja.

La métrica no cambia: lo que se vigila es que ningún rótulo la presente como gas.
"""
import datetime as dt
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]


def _rgb(hexa):
    return np.array([[[int(hexa[i:i + 2], 16) for i in (1, 3, 5)]]], dtype="uint8")


def test_lo_que_cuenta_es_nube_y_no_el_so2_en_altura():
    """Con los colores de la guía: la razón de que el rótulo no pueda decir "SO2"."""
    from dashboard.colores_rgb import TABLA_RGB
    from src.fetch.timeseries import _so2_green_fraction
    color = {f.corto: f.color for f in TABLA_RGB["jma_so2"]}
    assert _so2_green_fraction(_rgb(color["Nube baja o media"])) == 100.0
    assert _so2_green_fraction(_rgb(color["SO2 alto, fondo frío"])) == 0.0
    assert _so2_green_fraction(_rgb(color["SO2 alto, fondo tibio"])) == 0.0


def test_el_grafico_dice_verde_y_que_no_indica_gas():
    from dashboard.views.timeseries_viewer import _plot_series
    punto = {"dt": dt.datetime(2026, 11, 4, 15), "metric": 30.0, "available": True}
    fig = _plot_series([punto], "jma_so2", "Villarrica")
    for texto in (fig.layout.title.text, fig.layout.yaxis.title.text):
        assert "verdes" in texto and "no indica gas" in texto
        assert "firma" not in texto


def test_la_pagina_avisa_antes_de_calcular():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_string(
        "from dashboard.views.timeseries_viewer import render\nrender()",
        default_timeout=60).run()
    assert not at.exception
    assert not any("no indica gas" in w.value for w in at.warning)
    at.selectbox(key="ts_prod").set_value("jma_so2").run()
    assert not at.exception
    assert any("no indica gas" in w.value and "nube baja" in w.value for w in at.warning)


def test_el_subtitulo_y_la_ayuda_no_prometen_lo_que_no_hay():
    vista = (RAIZ / "dashboard/views/timeseries_viewer.py").read_text(encoding="utf-8")
    assert "Hot spots NOAA FDCF + FRP" not in vista
    estilo = (RAIZ / "dashboard/style.py").read_text(encoding="utf-8")
    assert "color de ceniza o de SO2" not in estilo
