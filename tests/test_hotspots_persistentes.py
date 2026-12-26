"""Categorías 30 a 35 del FDCF: el mismo fuego, visto antes en el mismo lugar.

`flag_meanings` las llama "temporally_filtered_*": son las 10 a 15 que además
pasaron el filtro temporal. Es la firma de un volcán con lava sostenida, y el
dashboard las botaba creyendo que eran nube. Villarrica, 24-10-2023 03:20 UTC:
50 MW publicados por NOAA y "0" en verde en pantalla.
"""
import numpy as np
import pytest

from tests.test_fdcf_contract import _fdcf_ds

CAJA = {"lat_min": -40.0, "lat_max": -38.8, "lon_min": -72.6, "lon_max": -71.3}


def _con(mask, con_frp=True):
    ds = _fdcf_ds()
    m = ds["Mask"].values.copy()
    m[m == 10] = mask
    ds["Mask"] = (("y", "x"), m)
    if not con_frp:
        for var in ("Power", "Temp", "Area"):
            ds[var] = (("y", "x"), np.full(m.shape, np.nan))
    return ds


@pytest.mark.parametrize("mask", range(30, 36))
def test_los_persistentes_se_muestran_y_se_marcan(mask):
    from src.fetch.goes_fdcf import CONFIANZA, extract_hotspots
    h, = extract_hotspots(_con(mask), CAJA)
    assert h.persistente is True and h.frp_mw == 120.0
    assert h.confidence == f"{CONFIANZA[mask - 20]}, persistente"
    assert h.to_dict()["persistente"] is True


def test_los_simples_no_se_marcan_persistentes():
    from src.fetch.goes_fdcf import extract_hotspots
    h, = extract_hotspots(_con(10), CAJA)
    assert h.persistente is False and h.confidence == "buena"


@pytest.mark.parametrize("mask", [11, 12, 15, 32, 35])
def test_una_deteccion_sin_potencia_no_se_bota(mask):
    from dashboard.map_helpers import texto_frp
    from src.fetch.goes_fdcf import extract_hotspots
    h, = extract_hotspots(_con(mask, con_frp=False), CAJA)
    assert h.frp_informada is False
    assert texto_frp(h) == "FRP no informada" == texto_frp(h.to_dict())
    assert np.isfinite(h.frp_mw), "un NaN envenenaría la suma de la serie FRP"


def test_con_potencia_se_dice_el_numero():
    from dashboard.map_helpers import texto_frp
    from src.fetch.goes_fdcf import extract_hotspots
    assert texto_frp(extract_hotspots(_con(30), CAJA)[0]) == "FRP 120.0 MW"


@pytest.mark.parametrize("mask", [0, 40, 50, 60, 100, 126, 150, 170, 200, 245])
def test_lo_que_no_es_fuego_sigue_fuera(mask):
    from src.fetch.goes_fdcf import extract_hotspots
    assert extract_hotspots(_con(mask), CAJA) == []


def test_la_serie_frp_suma_igual_aunque_falte_la_potencia():
    from src.fetch.frp_timeline import sum_frp_per_volcano
    from src.fetch.goes_fdcf import extract_hotspots
    from src.volcanos import get_volcano
    hs = extract_hotspots(_con(35, con_frp=False), CAJA)
    frp, n = sum_frp_per_volcano(hs, [get_volcano("Villarrica")])
    assert frp == {"Villarrica": 0.0} and n == {"Villarrica": 1}


def test_kpi_y_mapa_no_inventan_cero_megawatts():
    import plotly.graph_objects as go

    from dashboard.map_helpers import kpi_hotspot_cercano
    from dashboard.views.live_viewer import _add_hotspots
    from src.fetch.goes_fdcf import extract_hotspots
    from tests.test_crater_visto import AHORA, SCAN
    hs = extract_hotspots(_con(35, con_frp=False), CAJA)
    detalle = kpi_hotspot_cercano(hs[0], 5.0, SCAN, ahora=AHORA)[2]
    assert "FRP no informada" in detalle and "0.0" not in detalle and "0K" not in detalle
    fig = go.Figure()
    _add_hotspots(fig, [h.to_dict() for h in hs])
    texto = fig.data[0].hovertext[0]
    assert "FRP no informada" in texto and "0.0" not in texto.split("Coord")[0]


def _textos_de(vista, focos):
    """Rótulos de los focos en el mapa o la tabla que arma cada vista."""
    import plotly.graph_objects as go
    if vista == "volcan":
        from dashboard.views.modo_guardia_volcan import _render_product
        fig = _render_product(None, CAJA, "Ash RGB", -39.42, -71.93, "Villarrica",
                              hotspots=focos)
    elif vista == "zonas":
        from dashboard.views.zonas_fullscreen import _zone_fig
        fig = _zone_fig(None, "sur", "Sur", focos, show_volcanoes=False)
    elif vista == "backfill":
        from dashboard.views.backfill_viewer import _add_hotspots_overlay
        fig = go.Figure()
        _add_hotspots_overlay(fig, [h.to_dict() for h in focos])
    else:
        from scripts.generate_lascar_report import fila_hotspot
        return [" | ".join(fila_hotspot(h)) for h in focos]
    return [t for tr in fig.data if tr.marker.symbol == "diamond" for t in tr.text]


@pytest.mark.parametrize("vista", ["volcan", "zonas", "backfill", "informe"])
def test_ninguna_vista_escribe_cero_donde_noaa_no_informo(vista):
    """Estas cuatro armaban el rótulo a mano: "0K · FRP 0.0MW" para un foco sin potencia
    publicada se lee como un foco frío y apagado."""
    from src.fetch.goes_fdcf import extract_hotspots
    texto, = _textos_de(vista, extract_hotspots(_con(35, con_frp=False), CAJA))
    assert texto.count("no informada") == 2, texto
    assert "0.0" not in texto.rsplit(" | ", 1)[0] and "0K" not in texto, texto
    texto, = _textos_de(vista, extract_hotspots(_con(30), CAJA))
    assert "120.0" in texto and "no informada" not in texto, texto
