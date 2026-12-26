"""Loops descargables: kilómetros iguales en los dos ejes y edad del loop cargado.

El loop de un volcán salía en grados: en Villarrica 0,78 km por píxel de ancho y 1,01
de alto, con una barra de escala que sólo valía a lo ancho. Y el cartel verde medía el
último scan de RAMMB, no el del loop.
"""
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest

from dashboard import map_helpers as MH
from dashboard.views import rammb_viewer as RV
from src.volcanos import get_volcano

AHORA = datetime(2026, 12, 26, 4, 0, tzinfo=timezone.utc)


def _cuadro(nombre, radio, forma=(200, 200)):
    v = get_volcano(nombre)
    return {"ts": "20261226033000", "label": "x",
            "image": np.zeros((*forma, 3), np.uint8),
            "bounds": {"lat_min": v.lat - radio, "lat_max": v.lat + radio,
                       "lon_min": v.lon - radio, "lon_max": v.lon + radio}}


@pytest.mark.parametrize("nombre", ["Lascar", "Villarrica", "Hudson"])
@pytest.mark.parametrize("radio", [0.5, 3.0])
@pytest.mark.parametrize("forma", [(200, 200), (300, 1500)])   # agranda y achica
def test_el_archivo_mide_lo_mismo_a_lo_ancho_y_a_lo_alto(nombre, radio, forma):
    from dashboard.regla import distancia_km
    f = _cuadro(nombre, radio, forma)
    v = get_volcano(nombre)
    ancho, alto = RV._compose_loop_frame(f, {"focus": nombre}).size
    este = distancia_km(v.lat, v.lon, v.lat, v.lon + radio) / (ancho / 2)
    norte = distancia_km(v.lat, v.lon, v.lat + radio, v.lon) / (alto / 2)
    assert este == pytest.approx(norte, rel=0.01)


def test_en_pantalla_tambien():
    f = _cuadro("Villarrica", 1.5)
    fig = RV._build_animation([f], f["bounds"], km_iguales=True)
    lat = np.radians(get_volcano("Villarrica").lat)
    assert fig.layout.yaxis.scaleratio == pytest.approx(1 / np.cos(lat), rel=0.01)


def _loop(*minutos):
    return [{"ts": (AHORA - timedelta(minutes=m)).strftime("%Y%m%d%H%M%S")}
            for m in minutos]


def test_un_loop_viejo_no_queda_en_verde():
    r = RV._resumen_loop(_loop(460, 240), AHORA)
    assert r["clase"] == "warn" and "atrasada" in r["alerta"]
    assert RV._resumen_loop(_loop(50, 20), AHORA)["clase"] == "ok"
    assert MH.LATENCIA_NORMAL_MAX_MIN < 240


def test_un_tramo_pasado_pedido_por_el_operador_no_es_atraso():
    assert RV._resumen_loop(_loop(460, 240), AHORA, historico=True)["clase"] == "ok"


def test_la_duracion_es_la_del_tramo_y_no_la_cuenta_de_cuadros():
    """Dos cuadros separados por 3 h 40 min decían "20 min"."""
    assert RV._resumen_loop(_loop(460, 240), AHORA)["tramo"] == "3 h 40 min"
