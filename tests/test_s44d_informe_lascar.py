"""Informe de Láscar: porcentaje, hora de Chile, ventana de 24 h y honestidad del vacío."""
from datetime import datetime, timedelta, timezone

import matplotlib
matplotlib.use("Agg")
import numpy as np
import pytest

from scripts import generate_lascar_report as inf
from src.fetch.goes_fdcf import HotSpot, ListaHotspots
from src.fetch.timeseries import TimeSeriesPoint

AHORA = datetime(2026, 7, 15, 12, 7, tzinfo=timezone.utc)  # invierno: UTC-4


def _foco(lat=None):
    return HotSpot(lat if lat is not None else inf.LASCAR.lat, inf.LASCAR.lon,
                   12.0, 350.0, 0.01, 10, "buena")


def _lector(estado="visto", focos=(), falla=lambda t: False):
    def leer(t, bounds, max_gap_s=None):
        if falla(t):
            return [], None
        return ListaHotspots(focos, crateres={"Lascar": estado}), t
    return leer


def _textos(monkeypatch, tmp_path, leer, serie=()):
    """Todo el texto que queda escrito en la página."""
    monkeypatch.setattr(inf, "fetch_hotspots_at_time", leer)
    monkeypatch.setattr(inf, "fetch_latest_ash_frame", lambda: (None, None))
    monkeypatch.setattr(inf, "fetch_24h_timeseries", lambda: list(serie))
    figs = []
    monkeypatch.setattr(inf.plt, "close", figs.append)
    inf.render_pdf(tmp_path / "x.pdf", AHORA)
    import matplotlib.text
    return figs[0], "\n".join(t.get_text() for t in figs[0].findobj(matplotlib.text.Text))


def test_la_serie_no_se_multiplica_por_cien(monkeypatch, tmp_path):
    serie = [TimeSeriesPoint("x", AHORA - timedelta(hours=h), v, True)
             for h, v in ((2, 10.0), (1, 28.9), (0, 20.0))]
    _, texto = _textos(monkeypatch, tmp_path, _lector(), serie)
    assert "pico 28.9%" in texto
    assert "Últimas 2 h" in texto


def test_la_hora_de_chile_sigue_el_horario_de_invierno(monkeypatch, tmp_path):
    _, texto = _textos(monkeypatch, tmp_path, _lector())
    assert "08:07 Chile (UTC-4)" in texto
    assert "streamlit.app" not in texto


def test_pide_las_24_horas_scan_por_scan():
    pedidos = []

    def leer(t, bounds, max_gap_s=None):
        pedidos.append(t)
        return ListaHotspots(crateres={"Lascar": "visto"}), t
    inf_orig, inf.fetch_hotspots_at_time = inf.fetch_hotspots_at_time, leer
    try:
        d = inf.fetch_hotspots_24h(AHORA)
    finally:
        inf.fetch_hotspots_at_time = inf_orig
    assert len(set(pedidos)) == 144 == d.leidos
    assert max(pedidos) - min(pedidos) == timedelta(hours=23, minutes=50)
    assert max(pedidos) <= AHORA - timedelta(minutes=inf.LATENCIA_FDCF_MIN)


def test_un_scan_ilegible_no_cuenta_como_leido(monkeypatch):
    monkeypatch.setattr(inf, "fetch_hotspots_at_time",
                        _lector(falla=lambda t: t.hour < 6))
    d = inf.fetch_hotspots_24h(AHORA)
    assert d.leidos == 144 - 36 and d.esperados == 144


def test_un_scan_repetido_se_cuenta_una_vez(monkeypatch):
    fijo = AHORA.replace(minute=0)
    monkeypatch.setattr(inf, "fetch_hotspots_at_time", lambda t, b, max_gap_s=None: (
        ListaHotspots([_foco()], crateres={"Lascar": "fuego"}), fijo))
    d = inf.fetch_hotspots_24h(AHORA)
    assert d.leidos == 1 and len(d.focos) == 1


@pytest.mark.parametrize("estado,debe,no_debe", [
    ("visto", "Sin hot spots en los scans", "No se puede afirmar"),
    ("nube", "No se puede afirmar calma", "Sin hot spots"),
    ("no_procesado", "No se puede afirmar calma", "Sin hot spots"),
])
def test_el_vacio_dice_si_noaa_vio_el_crater(monkeypatch, tmp_path, estado, debe, no_debe):
    _, texto = _textos(monkeypatch, tmp_path, _lector(estado))
    assert debe in texto and no_debe not in texto


def test_s3_caido_no_es_calma(monkeypatch, tmp_path):
    _, texto = _textos(monkeypatch, tmp_path, _lector(falla=lambda t: True))
    assert "FDCF no consultable" in texto and "Sin hot spots" not in texto


def test_solo_cuenta_lo_que_esta_a_menos_de_50_km(monkeypatch, tmp_path):
    lejos = _foco(inf.LASCAR.lat + 55 / 111.0)
    monkeypatch.setattr(inf, "fetch_hotspots_at_time", _lector("fuego", [_foco(), lejos]))
    d = inf.fetch_hotspots_24h(AHORA)
    assert len(d.focos) == 144
    _, texto = _textos(monkeypatch, tmp_path, _lector("fuego", [_foco()]))
    assert "últimas 10 de 144" in texto and "Cráter a la vista: 144" in texto
    assert np.isclose(inf._distancia_km(lejos), 55)
