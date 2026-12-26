"""Elevación solar contra una referencia que no comparte fórmula con el código.

Referencia: "Low precision formulas for the Sun" del Astronomical Almanac (sección C),
precisión declarada 0,01° en posición entre 1950 y 2050: longitud eclíptica y tiempo
sidéreo, sin series de Fourier del día del año.
"""
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest

from src.process.geocolor_lite import solar_elevation

UTC = timezone.utc


def _elevacion_almanaque(lat, lon, dt):
    n = (dt - datetime(2000, 1, 1, 12, tzinfo=UTC)).total_seconds() / 86400
    L = 280.460 + 0.9856474 * n
    g = np.radians(357.528 + 0.9856003 * n)
    lam = np.radians(L + 1.915 * np.sin(g) + 0.020 * np.sin(2 * g))
    eps = np.radians(23.439 - 4e-7 * n)
    ra = np.arctan2(np.cos(eps) * np.sin(lam), np.cos(lam))
    dec = np.arcsin(np.sin(eps) * np.sin(lam))
    gmst = np.radians((18.697374558 + 24.06570982441908 * n) % 24 * 15)
    ha = gmst + np.radians(lon) - ra
    la = np.radians(lat)
    return np.degrees(np.arcsin(np.sin(la) * np.sin(dec)
                                + np.cos(la) * np.cos(dec) * np.cos(ha)))


def test_la_referencia_cumple_un_hecho_conocido():
    """Solsticio de verano a mediodía solar en el trópico: el sol va por el cenit."""
    alturas = [_elevacion_almanaque(-23.437, -70, datetime(2026, 12, 21, 16, tzinfo=UTC)
                                    + timedelta(minutes=m)) for m in range(120)]
    assert max(alturas) == pytest.approx(90, abs=0.15)


@pytest.mark.parametrize("lat,lon", [(-18.17, -69.15), (-39.42, -71.93), (-54.95, -69.25)])
def test_el_error_queda_bajo_medio_grado_todo_el_ano(lat, lon):
    t0 = datetime(2026, 1, 1, 0, 10, tzinfo=UTC)
    err = [abs(solar_elevation(lat, lon, t) - _elevacion_almanaque(lat, lon, t))
           for t in (t0 + timedelta(minutes=170 * i) for i in range(3090))]
    assert max(err) < 0.5, max(err)


def test_una_hora_con_otro_huso_es_el_mismo_instante():
    t = datetime(2026, 11, 3, 10, 0, tzinfo=UTC)
    chile = t.astimezone(timezone(timedelta(hours=-3)))
    assert solar_elevation(-39.4, -71.9, chile) == solar_elevation(-39.4, -71.9, t)
