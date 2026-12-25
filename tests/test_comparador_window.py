"""Ventana de la imagen de comparación: horas PUBLICADAS, por cercanía real.

Dos defectos que esto vigila:
- Orden (jul-2026): se ordenaba restando enteros ``YYYYMMDDHHMMSS``, que no es
  proporcional al tiempo al cruzar una medianoche o un fin de mes.
- Horas inventadas (dic-2026): la ventana se armaba con segundos 00 y RAMMB
  publica en 20 o 21, así que 'vs Baseline' pedía 25 horas inexistentes y nunca
  encontraba la imagen, aunque las de 1 a 21 días atrás estaban.
"""
from datetime import date, datetime, timedelta, timezone

import pytest

from dashboard.views import comparador as C


def _dia(d: date, segundos: int = 20) -> list[str]:
    base = datetime(d.year, d.month, d.day, 0, 0, segundos)
    return [(base + timedelta(minutes=10 * i)).strftime("%Y%m%d%H%M%S")
            for i in range(144)]


@pytest.fixture()
def rammb(monkeypatch):
    """RAMMB falso: publica todos los días con segundos 20 o 21."""
    estado = {}

    def fetch(product, utc_day):
        return estado.get(utc_day, (_dia(utc_day, 20 + utc_day.day % 2), "ok"))

    monkeypatch.setattr(C, "_dia_publicado", fetch)
    return estado


@pytest.mark.parametrize("dias", [1, 3, 7, 14, 21])
def test_la_ventana_solo_trae_horas_que_rammb_publica(rammb, dias):
    objetivo = datetime(2026, 12, 25, 18, 13, tzinfo=timezone.utc) - timedelta(days=dias)
    ventana, _ = C._ventana_publicada("eumetsat_ash", objetivo)
    assert ventana
    assert all(ts in _dia(objetivo.date(), 20 + objetivo.day % 2) for ts in ventana)
    assert ventana[0][8:12] == "1810"


def test_orden_por_tiempo_real_cruzando_fin_de_mes(rammb):
    objetivo = datetime(2026, 7, 1, 0, 0, 20, tzinfo=timezone.utc)
    ventana, _ = C._ventana_publicada("geocolor", objetivo)
    assert {ts[:12] for ts in ventana[1:3]} == {"202606302350", "202607010010"}
    dist = [abs((datetime.strptime(t, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
                 - objetivo).total_seconds()) for t in ventana]
    assert dist == sorted(dist)
    assert max(dist) <= 2 * 3600


def test_dia_no_conservado_y_rammb_caido_se_distinguen(rammb):
    objetivo = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)
    rammb[objetivo.date()] = ([], "no_conservado")
    assert C._ventana_publicada("geocolor", objetivo) == ([], "no_conservado")
    rammb[objetivo.date()] = ([], "sin_respuesta")
    assert C._ventana_publicada("geocolor", objetivo) == ([], "sin_respuesta")
