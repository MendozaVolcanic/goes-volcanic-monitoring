"""Mosaico en hi-res: cada celda dice qué es, con qué detalle y a qué hora.

De noche rotulaba "HI-RES IR · 1km/px" un infrarrojo de más de 2 km, no decía la
hora (puede tener hasta 90 min), sumaba esas celdas al aviso de "zoom reducido" y
daba por inexistente el modo mono, que se publica cada día.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from dashboard.views import mosaico_chile as MC

FUENTE = Path(MC.__file__).read_text(encoding="utf-8")
RAMMB = datetime(2026, 12, 26, 3, 40, tzinfo=timezone.utc)


def _info(render, hhmm):
    return {"render": render, "scan_dt_iso": f"2026-12-26T{hhmm}:00+00:00",
            "radius_deg": 0.5}


def test_de_noche_dice_infrarrojo_con_su_resolucion_real():
    img = np.zeros((48, 53, 3), np.uint8)      # tamaño real publicado el 26-12
    texto, _ = MC.rotulo_hires(img, _info("ir_pseudo", "03:30"), RAMMB)
    assert "INFRARROJO" in texto and "~2,3 km/px" in texto and "03:30 UTC" in texto
    assert "⚠" not in texto


def test_si_es_mas_viejo_que_las_vecinas_lo_avisa():
    img = np.zeros((222, 222, 3), np.uint8)
    texto, color = MC.rotulo_hires(img, _info("visible_color", "02:50"), RAMMB)
    assert "~0,5 km/px" in texto and "50 min más viejo" in texto
    assert color == "#ffaa55"
    assert "sin hora" in MC.rotulo_hires(img, {"render": "visible_color"}, RAMMB)[0]


def test_el_rotulo_llega_a_la_figura():
    fig = MC._render_mini(np.zeros((9, 9, 3), np.uint8), -39.4, -71.9, "x",
                          zoom_used=-1, product="geocolor",
                          rotulo=("INFRARROJO PROPIO · 03:30 UTC", "#ffaa55"))
    assert "INFRARROJO PROPIO · 03:30 UTC" in [a.text for a in fig.layout.annotations]


def test_el_hires_propio_no_es_zoom_reducido_de_rammb():
    assert not MC.es_zoom_reducido("geocolor", -1)
    assert not MC.es_zoom_reducido("geocolor", -2)
    assert MC.es_zoom_reducido("geocolor", 3) and not MC.es_zoom_reducido("eumetsat_ash", 3)


def test_la_explicacion_del_color_es_la_de_la_funcion_que_pinta():
    from src.process.geocolor_lite import bt_to_pseudo_color_ir
    frio, templado, tibio = bt_to_pseudo_color_ir(np.array([[239.0, 250.0, 295.0]]))[0]
    assert tuple(frio) == (255, 255, 255)
    assert templado[0] > templado[1] > templado[2] and templado.sum() > tibio.sum()
    assert "240 K" in MC.EXPLICACION_IR


def test_el_modo_mono_no_se_declara_inexistente():
    aviso = MC.aviso_sin_hires("mono_05km")
    assert "sólo de día" in aviso and "90 min" in aviso
    for falso in ("por OOM", "NO disponible", "NO DISPONIBLE", "1 km/px)", "1km/px"):
        assert falso not in FUENTE, falso
