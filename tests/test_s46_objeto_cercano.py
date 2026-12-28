"""S46: VOLCAT marca algo entre 10 y 30 km del cráter. No es detección (medido:
docs/own_volcat/s46_radio_volcat/), pero tampoco puede quedar en verde."""
from datetime import timedelta

import numpy as np
import pytest

from tests.test_volcat_deteccion import (AHORA, CE_CENTRAL, CHILLAN, NARANJA, _estado,
                                         _png, _png_bytes, ssec)  # noqa: F401

FILA, COL = 286, 480          # Chillán en Chile_Central_2_km (2,25 x 1,80 km por píxel)


def _bloque(df, dc, n=2):
    def pintar(img):
        img[FILA + df:FILA + df + n, COL + dc:COL + dc + n] = NARANJA
    return pintar


def _cercano(pintar):
    from src.process.volcat_colorbar import clasificar_mapa
    from src.process.volcat_deteccion import objeto_cercano
    return objeto_cercano(clasificar_mapa(_png(pintar)), CE_CENTRAL, *CHILLAN)


def test_objeto_a_20_km_da_distancia_rumbo_area_y_altura():
    o = _cercano(_bloque(7, 7))
    assert o["dist_km"] == pytest.approx(np.hypot(7 * 2.248, 7 * 1.80), abs=0.3)
    assert o["rumbo"] == "SE" and o["area_km2"] == pytest.approx(16.2, abs=0.3)
    assert (o["top_lo_km"], o["top_hi_km"]) == (3, 4)


@pytest.mark.parametrize("df,dc,rumbo", [(-9, 0, "N"), (0, -10, "O"), (9, 0, "S"), (0, 10, "E")])
def test_los_cuatro_rumbos(df, dc, rumbo):
    assert _cercano(_bloque(df, dc))["rumbo"] == rumbo


def test_no_avisa_lejos_ni_chico_ni_enorme():
    assert _cercano(_bloque(16, 0)) is None            # 36 km
    assert _cercano(_bloque(7, 7, n=1)) is None        # 4 km², bajo el mínimo
    assert _cercano(_bloque(7, 7, n=30)) is None       # sobre 2.000 km²: un sistema


def test_elige_el_mas_cercano():
    def dos(img):
        _bloque(-12, 0)(img)
        _bloque(6, 0)(img)
    assert _cercano(dos)["rumbo"] == "S"


def test_sin_barra_o_sin_georef_no_inventa():
    from src.process.volcat_colorbar import clasificar_mapa
    from src.process.volcat_deteccion import objeto_cercano
    assert objeto_cercano(None, CE_CENTRAL, *CHILLAN) is None
    assert objeto_cercano(clasificar_mapa(_png(_bloque(7, 7))), {}, *CHILLAN) is None


def test_no_cambia_el_estado_y_solo_acompana_al_sin_deteccion():
    from src.process.volcat_deteccion import evaluar_senal
    c = {"dist_km": 20.0, "rumbo": "SE", "area_km2": 16.0}
    t = AHORA - timedelta(minutes=40)
    s = evaluar_senal({"motivo": "sin_objeto", "cercano": c}, t, ahora=AHORA)
    assert s["estado"] == "sin_deteccion" and s["cercano"] == c
    s = evaluar_senal({"motivo": "tope", "area_km2": 50.0, "cercano": c}, t, ahora=AHORA)
    assert s["estado"] == "detecta" and s["cercano"] is None
    s = evaluar_senal({"motivo": "sin_objeto", "cercano": c}, AHORA - timedelta(hours=5), ahora=AHORA)
    assert s["estado"] == "atrasado" and s["cercano"] is None


def test_el_texto_va_en_gris_y_no_afirma_pluma():
    from dashboard.map_helpers import COLOR_SIN_DATO
    c = {"dist_km": 21.4, "rumbo": "SE", "area_km2": 16.2, "top_lo_km": 2, "top_hi_km": 3}
    for extra in ({}, {"crater": "visto"}):
        e = _estado("sin_deteccion", cercano=c, **extra)
        assert e["color"] == COLOR_SIN_DATO
        assert "a 21 km al SE" in e["detalle"] and "16 km²" in e["detalle"]
        assert "puede ser nube" in e["detalle"] and "40 min" in e["detalle"]
        assert "estado normal" not in e["detalle"]
    e = _estado("sin_deteccion", cercano=c, crater="nube")
    assert "a 21 km al SE" in e["detalle"] and "no descarta ceniza" in e["detalle"]


def test_de_punta_a_punta_en_la_app(ssec):  # noqa: F811
    from dashboard.volcat_senal import resumen_nacional, senales_volcat
    ssec["png"] = _png_bytes(_bloque(7, 7))
    s = senales_volcat(ahora=AHORA, crateres=None)
    assert s["Nevados de Chillan"]["estado"] == "sin_deteccion"
    assert s["Nevados de Chillan"]["cercano"]["rumbo"] == "SE"
    r = resumen_nacional(s)
    assert "Nevados de Chillan" in [x["volcan"] for x in r["cercanos"]]
    assert "Nevados de Chillan" not in [x["volcan"] for x in r["lista"]]


def test_la_pared_no_es_verde_con_un_objeto_cercano():
    from dashboard.views.zonas_fullscreen import _resumen_volcat_html
    base = {"estado": "sin_deteccion", "edad_min": 30, "etiqueta_sector": "x", "crater": "visto"}
    c = {"dist_km": 21.0, "rumbo": "SE", "area_km2": 16.0}
    con = {"A": {**base, "volcan": "A"}, "B": {**base, "volcan": "B", "cercano": c}}
    html = _resumen_volcat_html((con, AHORA), ahora=AHORA)
    assert "#44dd88" not in html and "entre 10 y 30 km: 1 (B)" in html
    sin = {"A": {**base, "volcan": "A"}}
    assert "#44dd88" in _resumen_volcat_html((sin, AHORA), ahora=AHORA)


def test_la_pestana_de_zonas_lista_los_cercanos():
    from tests.test_volcat_deteccion import _cuerpo
    _, cuerpo = _cuerpo("dashboard/views/modo_guardia.py", "_senal_volcat_nacional")
    assert "r['cercanos']" in cuerpo.split("for s in", 1)[1].split(":")[0]
