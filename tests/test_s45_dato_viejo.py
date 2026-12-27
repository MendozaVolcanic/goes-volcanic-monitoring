"""Auditoría del 27-12-2026: lo que la pantalla afirmaba con un dato viejo o que no llegó.

Cada prueba simula la falla y mira el texto o el color que queda a la vista.
"""
from __future__ import annotations

import contextlib
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pytest

UTC = timezone.utc
AHORA = datetime(2026, 12, 27, 12, 0, tzinfo=UTC)
VERDE = "#44dd88"


class _Focos(list):
    bounds = None
    crateres = {"Lascar": "visto", "Villarrica": "visto"}


# ── FDCF atrasado: el estado del cráter y los mapas ──────────────────────────

def test_con_fdcf_vencido_no_se_sabe_como_esta_el_crater(monkeypatch):
    """VOLCAT sale en verde sólo si NOAA vio el cráter; un scan de hace 100 min no lo dice."""
    from dashboard import volcat_senal as vs
    from dashboard.views import modo_guardia
    for min_atras, espera in ((10, _Focos.crateres), (100, {})):
        monkeypatch.setattr(modo_guardia, "_hotspots_chile", lambda m=min_atras: (
            _Focos(), datetime.now(UTC) - timedelta(minutes=m)))
        assert vs.crateres_nacionales() == espera


def test_la_cabecera_del_volcan_usa_el_mismo_corte():
    from dashboard.map_helpers import crater_vigente
    from src.volcanos import get_volcano
    v = get_volcano("Lascar")
    focos = _Focos()
    focos.bounds = {"lat_min": v.lat - 1, "lat_max": v.lat + 1,
                    "lon_min": v.lon - 1, "lon_max": v.lon + 1}
    assert crater_vigente(focos, AHORA - timedelta(minutes=10), AHORA) == "visto"
    assert crater_vigente(focos, AHORA - timedelta(minutes=100), AHORA) is None
    assert crater_vigente(focos, None, AHORA) is None


def test_aviso_de_mapa_sin_diamantes():
    from dashboard.map_helpers import aviso_fdcf_html, texto_fdcf
    assert texto_fdcf(AHORA - timedelta(minutes=12), AHORA) == ""
    assert aviso_fdcf_html(AHORA - timedelta(minutes=12), AHORA) == ""
    assert "no consultable" in texto_fdcf(None, AHORA)
    viejo = texto_fdcf(AHORA - timedelta(minutes=100), AHORA)
    assert "10:20 UTC" in viejo and "vencido" in viejo
    assert "NO descarta" in aviso_fdcf_html(AHORA - timedelta(minutes=100), AHORA)


# ── Modo Sala de un volcán ───────────────────────────────────────────────────

@pytest.fixture()
def sala(monkeypatch):
    from dashboard.views import modo_guardia_volcan as MV
    dicho: list[str] = []
    monkeypatch.setattr(MV.st, "markdown", lambda b, *a, **k: dicho.append(str(b)))
    monkeypatch.setattr(MV.st, "caption", lambda b, *a, **k: dicho.append(str(b)))
    monkeypatch.setattr(MV.st, "plotly_chart", lambda *a, **k: None)
    monkeypatch.setattr(MV.st, "columns",
                        lambda n, **k: [contextlib.nullcontext()] * n)
    monkeypatch.setattr(MV, "fetch_volcan_product", lambda prod, *a: (
        np.zeros((40, 40, 3), np.uint8),
        {"jma_so2": "07:00 UTC · 04:00 Chile (UTC-3) (hace 300 min) ⚠ atrasada"}.get(
            prod, "11:40 UTC · 08:40 Chile (UTC-3) (hace 20 min)")))
    return MV, dicho


@pytest.mark.parametrize("hs_dt", [None, "viejo"])
def test_la_pared_de_un_volcan_avisa_sin_hot_spots(sala, monkeypatch, hs_dt):
    MV, dicho = sala
    dt = None if hs_dt is None else datetime.now(UTC) - timedelta(minutes=100)
    monkeypatch.setattr(MV, "_hotspots_volcan_seguro", lambda *a: ([], dt))
    MV._panel_rammb.__wrapped__("eumetsat_ash", "Ash RGB", "", "Lascar", False, True,
                                400, show_legend=False)
    assert any("NO descarta" in t for t in dicho)


def test_la_insignia_de_la_pared_mide_la_imagen_mas_vieja(sala):
    MV, dicho = sala
    MV._leyenda_sala_volcan.__wrapped__("Lascar", 60, ahora=AHORA)
    pie = " ".join(dicho)
    assert "SO2" in pie and "hace 300 min" in pie and "hace 20 min" not in pie


def test_la_insignia_se_refresca_sola():
    """Calculada una vez al abrir, decía "hace 16 min" en verde para siempre."""
    fuente = (Path(__file__).parents[1] / "dashboard/views/modo_guardia.py").read_text("utf-8")
    slot = fuente.split('elif tv_mode == "volcan":')[1].split("else:  # default = zonas")[0]
    assert "_leyenda_sala_volcan(" in slot and "render_scan_status_badge" not in slot
    vol = (Path(__file__).parents[1]
           / "dashboard/views/modo_guardia_volcan.py").read_text("utf-8")
    antes = vol.split("def _leyenda_sala_volcan(")[0].rstrip().splitlines()[-1]
    assert antes.startswith("@st.fragment(run_every=")


def test_el_semaforo_no_rejuvenece_una_imagen_de_ayer():
    """El rótulo trae sólo HH:MM: sin la edad, 24 h 20 min se leía como 20 min."""
    from dashboard.views.zonas_fullscreen import _hora_de_rotulo
    for minutos in (5, 20, 300, 1439, 1460, 3000):
        real = AHORA - timedelta(minutes=minutos)
        assert _hora_de_rotulo(f"{real:%H:%M} UTC · x", AHORA, minutos) == real


def test_el_zoom_de_la_sala_pasa_la_edad_al_semaforo(monkeypatch):
    from dashboard.views import modo_guardia_volcan as MV, zonas_fullscreen as ZF
    real = datetime.now(UTC).replace(second=0, microsecond=0) - timedelta(minutes=1460)
    monkeypatch.setattr(MV, "fetch_volcan_product", lambda *a: (
        np.zeros((40, 40, 3), np.uint8), f"{real:%H:%M} UTC · x (hace 1460 min) ⚠ atrasada"))
    monkeypatch.setattr(MV, "_hotspots_volcan", lambda *a: ([], datetime.now(UTC)))
    f = ZF._volcan_zoom_png
    _, horas = getattr(f, "__wrapped__", f)("Lascar", "b", True)
    assert {abs((h - real).total_seconds()) < 90 for h in horas.values()} == {True}


# ── Mosaico, Heatmap, Series, Evento, leyenda BTD ────────────────────────────

def test_cada_celda_del_mosaico_dice_su_hora():
    from dashboard.views.mosaico_chile import hora_celda
    viejo = hora_celda("20261227070020", AHORA)
    assert "07:00 UTC" in viejo and "hace 29" in viejo and "atrasada" in viejo
    assert "atrasada" not in hora_celda("20261227114020", AHORA)
    assert hora_celda(None, AHORA) == ""


def _scan(t, frp, n):
    return {"t": t, "frp": {"Copahue": frp}, "n": {"Copahue": n}}


def test_un_foco_sin_potencia_no_es_sin_senal(monkeypatch):
    """NOAA marca fuego en varias categorías sin publicar potencia."""
    from dashboard.views import heatmap_actividad as H
    ahora = datetime.now(UTC)
    ts = [(ahora - timedelta(minutes=10 * i)).strftime("%Y-%m-%dT%H:%M:%SZ")
          for i in range(3, 0, -1)]
    scans = [_scan(ts[0], 0.0, 1), _scan(ts[1], 0.0, 0), _scan(ts[2], 0.0, 1)]
    assert H._build_frp_timeline_fig(scans)[1]["sin_frp"] == {"Copahue": 2}
    dicho = []
    for f in ("info", "success", "caption", "warning", "markdown"):
        monkeypatch.setattr(H.st, f, lambda b, *a, **k: dicho.append(str(b)))
    monkeypatch.setattr(H, "header", lambda *a, **k: None)
    monkeypatch.setattr(H, "_load_frp_timeline", lambda: {
        "scans": scans, "last_updated_utc": ts[2], "radius_km": 50})
    H._render_frp_timeline_section()
    todo = " ".join(dicho)
    assert "Copahue (2 scans)" in todo and "sin informar potencia" in todo
    assert "**Sin señal FDCF**" not in todo


def test_series_sin_ningun_cuadro_no_muestra_cero():
    from dashboard.views.timeseries_viewer import _kpis_from_points, _textos_kpi
    malos = [{"available": False, "metric": 0.0, "dt": None}] * 4
    t = _textos_kpi(_kpis_from_points(malos))
    assert set(t.values()) == {"s/d"}
    buenos = [{"available": True, "metric": 2.0, "dt": AHORA}] * 4
    assert _textos_kpi(_kpis_from_points(buenos))["ultimo"] == "2.00%"


def test_modo_evento_dice_que_rammb_no_respondio():
    fuente = (Path(__file__).parents[1] / "dashboard/views/modo_evento.py").read_text("utf-8")
    rama = fuente.split("if not timestamps:")[1].split("bounds = {")[0]
    assert "RAMMB no respondió" in rama


def test_la_leyenda_del_btd_de_rammb_es_la_de_su_paleta():
    """Colores medidos contra BT propia de C13 y C15 del 10-11-2026 15:00 UTC, en el norte:
    bajo -1 K RAMMB pinta magenta y sobre 5 K pinta rojo. La leyenda decía lo contrario."""
    from dashboard.map_helpers import _LEGEND_ITEMS
    items = _LEGEND_ITEMS["split_window_difference_10_3-12_3"]

    def rotulo(hexa):
        rgb = np.array([int(hexa[i:i + 2], 16) for i in (1, 3, 5)])
        return min(items, key=lambda it: np.linalg.norm(
            rgb - [int(it[0][i:i + 2], 16) for i in (1, 3, 5)]))[1]
    for medido, espera in (("#ff00ff", "< −1 K"), ("#d100ff", "−1 a 0 K"),
                           ("#4700ff", "−1 a 0 K"), ("#0016e9", "0 a 1 K"),
                           ("#0058a7", "0 a 1 K"), ("#00c639", "1 a 4 K"),
                           ("#37ff00", "1 a 4 K"), ("#ff5800", "> 4 K"),
                           ("#ff1700", "> 4 K")):
        assert rotulo(medido).startswith(espera), medido
    con_ceniza = [t for _, t in items if "ceniza" in t]
    assert con_ceniza and all(t.startswith("< −1 K") for t in con_ceniza)
