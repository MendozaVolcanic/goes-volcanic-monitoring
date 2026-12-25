"""El cartel de la sala tiene franja propia y el mosaico llena la pantalla.

Por qué importa: el cartel flotaba sobre la imagen y tapaba nombres de zona,
títulos de producto y la hora de los paneles centrales.
"""
from __future__ import annotations

import contextlib
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest

from dashboard.views import mosaico_chile as MC
from dashboard.views import zonas_fullscreen as ZF

HORA = datetime(2026, 12, 25, 17, 0, tzinfo=timezone.utc)


@pytest.fixture()
def pared(monkeypatch):
    """Registra en qué contenedor cae cada cosa que se escribe."""
    pila, escrito = [], []

    @contextlib.contextmanager
    def container(key=None, **k):
        pila.append(key)
        yield
        pila.pop()

    monkeypatch.setattr(ZF.st, "container", container)
    for que in ("markdown", "image", "plotly_chart", "empty"):
        monkeypatch.setattr(
            ZF.st, que, lambda *a, _q=que, **k: escrito.append(
                (tuple(pila), _q, str(a[0])[:4000] if a else "")))
    monkeypatch.setattr(ZF.st, "session_state", {})
    monkeypatch.setattr(ZF, "prewarm_tv_caches", lambda **k: None)
    monkeypatch.setattr(ZF, "_render_volcat_zonas_tv",
                        lambda h: ZF.st.image("volcat"))
    monkeypatch.setattr(ZF, "_render_volcat_zoom_row_tv",
                        lambda v, h: ZF.st.image("volcat"))
    monkeypatch.setattr(ZF, "_hora_del_slot", lambda *a: ("imagen", HORA, {}))
    monkeypatch.setattr(ZF, "_TV_PRODUCED", {
        **{f"rgb:{p}": (b"png", {}) for p in ZF.PRODUCT_LIST},
        **{f"volcan:{v}": (b"png", {}) for v in ZF.TV_VOLCAN_ZOOMS}})
    return escrito


def _laminas(pared, monkeypatch):
    n = len(ZF.PRODUCT_LIST) + 1 + len(ZF.TV_VOLCAN_ZOOMS) + 1
    for i in range(n):
        # el índice avanza de a uno por vuelta: se fija el previo
        ZF.st.session_state["k"] = i - 1
        pared.clear()
        with monkeypatch.context() as m:
            m.setattr(ZF, "TV_SLOT_SECONDS", 10 ** 12)   # reloj quieto en 0
            if i == 0:
                ZF.st.session_state["k"] = 0
            ZF._rotating_tv_zonas.__wrapped__(True, True, 900, "k")
        yield i, list(pared)


def test_en_todas_las_laminas_el_cartel_va_fuera_de_la_imagen(pared, monkeypatch):
    vistas = 0
    for i, escrito in _laminas(pared, monkeypatch):
        cartel = [p for p, _q, t in escrito if "tv-legend" in t and "<style>" not in t]
        imagen = [p for p, q, _t in escrito if q == "image"]
        assert cartel and all(p == ("tv_franja",) for p in cartel), (i, cartel)
        assert imagen and all(p[0] == "tv_cuerpo" for p in imagen), (i, imagen)
        # cantidad fija de tiras: si no, quedan encimadas las de la anterior
        en_franja = [1 for p, _q, _t in escrito if p == ("tv_franja",)]
        assert len(en_franja) == 1 + ZF.TV_FRANJA_TIRAS, i
        vistas += 1
    assert vistas == 10


def test_la_imagen_descuenta_la_franja(pared):
    ZF._emit_tv_png(b"png")
    css = next(t for _p, _q, t in pared if "<style>" in t)
    assert f"calc(100vh - {ZF.TV_FRANJA_ALTO})" in css
    assert "object-fit:contain" in css, "los anillos dejarían de ser círculos"


def test_el_zoom_de_volcan_lleva_leyenda_y_no_promete_resolucion(pared):
    ZF._franja_del_slot("volcan", "Calbuco", True, True)
    texto = " ".join(t for _p, _q, t in pared)
    from dashboard.map_helpers import _LEGEND_ITEMS
    for prod in ("eumetsat_ash", "jma_so2"):
        for _color, rotulo in _LEGEND_ITEMS[prod]:
            assert rotulo in texto, rotulo
    assert "hi-res" not in texto and "km/px" not in texto


# ── Mosaico ──────────────────────────────────────────────────────────────

def test_la_edad_del_mosaico_es_la_de_la_escena_mas_vieja(pared, monkeypatch):
    tss = ["20261225200021", "20261225195021"]
    monkeypatch.setattr(MC, "_recent_timestamps", lambda *a, **k: tss)
    monkeypatch.setattr(
        MC, "_volcano_frame_with_fallback",
        lambda p, t, la, lo: (np.zeros((9, 9, 3), np.uint8),
                              tss[1] if la < -40 else tss[0], 3, 0.0))
    from dashboard import map_helpers as MH
    vistas = []
    monkeypatch.setattr(MH, "render_scan_status_badge",
                        lambda dt, s: vistas.append(dt) or "")
    MC._grid_fragment_tv.__wrapped__("m")
    assert vistas == [HORA.replace(hour=19, minute=50, second=21)]
    graficos = [p for p, q, _t in pared if q == "plotly_chart"]
    assert graficos == [("tv_mosaico",)] * 5


@pytest.mark.parametrize("ancho,alto", [(1920, 1080), (1536, 640), (1280, 720),
                                        (3440, 1440), (1366, 768)])
def test_la_media_query_del_mosaico_elige_la_escena_mas_grande(ancho, alto):
    """El corte está donde una fila de 5 pasa a dar cuadros más grandes."""
    import re
    m = re.search(r"min-aspect-ratio: (\d+)/(\d+)", MC._TV_MOSAICO_CSS)
    corte = int(m[1]) / int(m[2])
    util = alto - MC.TV_MOSAICO_CABECERA_PX
    una, dos = min(ancho / 5, util), min(ancho / 3, util / 2)
    elegida = una if ancho / alto >= corte else dos
    assert elegida >= 0.97 * max(una, dos)


def test_el_texto_no_cuenta_los_productos_de_la_otra_pestana():
    """El rótulo de la pestaña se calcula (`len(GRID_PANELS)`); una cifra
    copiada a mano mandaba a "Volcán (3 productos)", que ya no existía."""
    import re
    from pathlib import Path
    fuente = Path(MC.__file__).read_text("utf-8")
    assert "Modo Guardia → Volcán" in fuente
    assert not re.findall(r"Volc[aá]n \(\d+ productos\)", fuente)


# ── Cadencias que se prometen ────────────────────────────────────────────

def test_el_texto_de_los_loops_dice_la_edad_medida(monkeypatch):
    from dashboard.views import rammb_viewer as RV
    from src.fetch import animation_cache as AC
    hace5h = datetime.now(timezone.utc) - timedelta(hours=5, minutes=2)
    monkeypatch.setattr(AC, "fetch_manifest", lambda: {
        "updated_utc": hace5h.strftime("%Y%m%dT%H%M%SZ")})
    assert "hace 5 h" in RV._edad_cache_txt.__wrapped__()
    monkeypatch.setattr(AC, "fetch_manifest", lambda: None)
    assert "sin dato" in RV._edad_cache_txt.__wrapped__()


# ── Aviso de VOLCAT en la pared ──────────────────────────────────────────

def _senales(**estados):
    return {n: {"volcan": n, "estado": e, "edad_min": 40, "area_km2": 50,
                "etiqueta_sector": "x"} for n, e in estados.items()}


def test_la_pared_dice_que_volcat_es_experimental_y_que_toca_un_crater():
    from dashboard.map_helpers import AVISO_VOLCAT_FUENTE, COLOR_CALMA
    s = _senales(Lascar="sin_deteccion", Lastarria="sin_deteccion")
    h = ZF._resumen_volcat_html((s, HORA), HORA)
    assert AVISO_VOLCAT_FUENTE in h and "no toca un cráter" in h
    assert "anclado a un cráter: 0" in h and COLOR_CALMA in h
    s = _senales(Lascar="sin_deteccion", Copahue="detecta")
    h = ZF._resumen_volcat_html((s, HORA), HORA)
    assert "1 (Copahue)" in h and COLOR_CALMA not in h


@pytest.mark.parametrize("estado", ["extenso", "atrasado", "no_disponible"])
def test_un_volcan_fuera_de_lo_normal_quita_el_verde(estado):
    from dashboard.map_helpers import COLOR_CALMA
    s = _senales(Lascar="sin_deteccion", Copahue=estado)
    assert COLOR_CALMA not in ZF._resumen_volcat_html((s, HORA), HORA)


def test_resumen_viejo_o_ausente_no_es_calma():
    from dashboard.map_helpers import AVISO_VOLCAT_FUENTE, COLOR_CALMA
    viejo = (_senales(Lascar="sin_deteccion"), HORA)
    for g, t in ((None, HORA), (viejo, HORA + timedelta(minutes=30))):
        h = ZF._resumen_volcat_html(g, t)
        assert "sin dato reciente" in h and COLOR_CALMA not in h
        assert AVISO_VOLCAT_FUENTE in h


@pytest.mark.parametrize("kind,val", [("volcat_zonas", None),
                                      ("volcat_row", ["Llaima"])])
def test_las_dos_laminas_volcat_llevan_el_aviso(pared, kind, val):
    from dashboard.map_helpers import AVISO_VOLCAT_FUENTE
    ZF._franja_del_slot(kind, val, True, True)
    assert any(AVISO_VOLCAT_FUENTE in t for _p, _q, t in pared)
