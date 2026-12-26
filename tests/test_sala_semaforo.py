"""El semáforo de la sala mide la imagen que se ve, no lo último publicado.

Por qué importa: la pared se proyecta 24/7 y muestra PNG armados por un hilo de
fondo. Si ese hilo se detiene, la imagen queda fija; antes el semáforo
preguntaba la hora a RAMMB y seguía en verde sobre una escena de hace horas.
"""
from __future__ import annotations

import contextlib
import threading
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest

from dashboard.views import zonas_fullscreen as ZF

UTC = timezone.utc
VIEJA = datetime(2026, 12, 25, 12, 0, tzinfo=UTC)
NUEVA = datetime(2026, 12, 25, 17, 0, tzinfo=UTC)


@pytest.fixture()
def pantalla(monkeypatch):
    dicho: list[str] = []
    monkeypatch.setattr(ZF.st, "markdown", lambda b, *a, **k: dicho.append(b))
    monkeypatch.setattr(ZF.st, "container",
                        lambda *a, **k: contextlib.nullcontext())
    return dicho


@pytest.mark.parametrize("kind,val", [("rgb", "geocolor"), ("volcan", "Llaima")])
def test_la_hora_sale_de_la_imagen_dibujada_y_del_peor_panel(monkeypatch, kind, val):
    monkeypatch.setattr(ZF, "_recent_ts", lambda *a, **k: ["20261225200021"])
    monkeypatch.setitem(ZF._TV_PRODUCED, f"{kind}:{val}",
                        (b"png", {"Ash RGB": NUEVA, "GeoColor": VIEJA}))
    nombre, dt, _ = ZF._hora_del_slot(kind, val, [])
    assert (nombre, dt) == ("GeoColor", VIEJA)


def test_un_panel_sin_hora_no_queda_tapado_por_los_otros():
    assert ZF._mas_vieja({"Zona Norte": NUEVA, "Zona Sur": None}) == (
        "Zona Sur", None)
    assert ZF._mas_vieja({}) == ("imagen", None)


def test_volcat_mide_el_sector_mas_atrasado(monkeypatch):
    from dashboard.views import volcat_viewer as V
    horas = {"A": NUEVA, "B": VIEJA}
    monkeypatch.setattr(V, "_volcat_latest_cached",
                        lambda s, i, p: {"datetime": s})
    monkeypatch.setattr(V, "_volcat_dt_obj", lambda s: horas[s])
    specs = [("Norte", "A", "x", None), ("Sur", "B", "x", None)]
    assert ZF._hora_del_slot("volcat_zonas", None, specs)[1] == VIEJA


def test_sin_hora_se_dice_y_no_va_en_verde(pantalla):
    ZF._render_tv_status(None, "GeoColor")
    assert "sin hora" in pantalla[0] and "#3fb950" not in pantalla[0]
    ZF._render_tv_status(datetime.now(UTC) - timedelta(minutes=95), "GeoColor")
    assert "GeoColor hace 95 min" in pantalla[1] and "#ff4444" in pantalla[1]


@pytest.mark.parametrize("rotulo,espera", [
    ("16:50 UTC · 13:50 Chile (UTC-3)", datetime(2026, 12, 25, 16, 50, tzinfo=UTC)),
    ("23:50 UTC · 20:50 Chile (UTC-3)", datetime(2026, 12, 24, 23, 50, tzinfo=UTC)),
    ("\u2014", None),
])
def test_hora_del_rotulo_cruza_el_dia(rotulo, espera):
    assert ZF._hora_de_rotulo(rotulo, NUEVA) == espera


def test_el_zoom_no_congela_la_edad_dentro_del_png(monkeypatch):
    """El PNG queda fijo y "(hace 27 min)" adentro envejece mintiendo."""
    from dashboard.views import modo_guardia_volcan as MV
    vistos = {}
    monkeypatch.setattr(
        MV, "fetch_volcan_product",
        lambda *a: (np.zeros((40, 40, 3), np.uint8),
                    "16:50 UTC · 13:50 Chile (UTC-3) (hace 27 min) · ~3.4 km/px"))
    real = ZF._compose_volcan_panels
    monkeypatch.setattr(ZF, "_compose_volcan_panels",
                        lambda v, r, p: vistos.update(p=p) or real(v, r, p))
    png, horas = ZF._volcan_zoom_png.__wrapped__("Llaima", "x", False)
    assert png[:4] == b"\x89PNG"
    assert all("hace" not in p[2] and "16:50 UTC" in p[2] for p in vistos["p"])
    assert set(horas) == {"Ash RGB", "GeoColor", "SO2 RGB"} and all(horas.values())


def test_el_productor_muerto_se_rearranca_y_el_vivo_no_se_duplica(monkeypatch):
    creados = []

    class Hilo:
        def __init__(self, target=None, name=None, daemon=None):
            self.vivo = False
            creados.append(self)

        def start(self):
            self.vivo = True

        def is_alive(self):
            return self.vivo

    monkeypatch.setattr(threading, "Thread", Hilo)
    monkeypatch.setattr(ZF, "_TV_PRODUCER", None)
    ZF.prewarm_tv_caches()
    ZF.prewarm_tv_caches()
    assert len(creados) == 1
    creados[0].vivo = False
    ZF.prewarm_tv_caches()
    assert len(creados) == 2


def test_zona_con_hueco_se_rotula_y_no_queda_en_cache(monkeypatch):
    """Un tile caído quedaba 15 min congelado como imagen de la zona."""
    sin_dato = {"v": 0.25}
    pedidos = []

    def frame(product, tss, bounds, **k):
        pedidos.append(1)
        return (np.full((60, 30, 3), 90, np.uint8), tss[0], 3, sin_dato["v"])

    rotulos = []
    monkeypatch.setattr(ZF, "fetch_frame_robust_detallado", frame)
    monkeypatch.setattr(ZF, "aviso_sin_dato",
                        lambda f: rotulos.append(f) or "falta")
    args = ("geocolor", ("20261225170021",), False, False)
    png, horas = ZF._compose_4_zonas_png(*args)
    assert png and rotulos == [0.25] * 4 and set(horas.values()) == {
        datetime(2026, 12, 25, 17, 0, 21, tzinfo=UTC)}
    sin_dato["v"] = 0.0
    rotulos.clear()
    ZF._compose_4_zonas_png(*args)
    assert len(pedidos) == 8 and not rotulos, "la falla quedó en caché"
    ZF._compose_4_zonas_png(*args)
    assert len(pedidos) == 8, "la imagen entera sí se memoriza"


def test_el_rotulo_del_hueco_nunca_dice_cero():
    assert "1 %" in ZF.aviso_sin_dato(0.002) and "25 %" in ZF.aviso_sin_dato(0.25)
