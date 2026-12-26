"""Unidades, confianza y conteo de los hot spots FDCF, como se leen en pantalla."""
from types import SimpleNamespace

import pytest

from tests.test_crater_visto import _caja
from tests.test_fdcf_contract import _fdcf_ds

CAJA_V = {"lat_min": -40.0, "lat_max": -38.8, "lon_min": -72.6, "lon_max": -71.3}


def test_el_area_viene_en_m2_y_se_entrega_en_km2():
    from src.fetch.goes_fdcf import extract_hotspots
    ds = _fdcf_ds()
    ds["Area"] = ds["Area"] / 1.5 * 66443.5      # valor real del 25-12-2026
    for unidad in ("m2", None):
        ds["Area"].attrs = {"units": unidad} if unidad else {}
        h, = extract_hotspots(ds, bounds=CAJA_V)
        assert h.area_km2 == pytest.approx(0.0664, abs=1e-4)


# Significado según `flag_meanings` del NetCDF y el PUG vol. 5.
@pytest.mark.parametrize("mask,texto", [
    (10, "buena"), (11, "saturada"), (12, "nublada"),
    (13, "alta"), (14, "media"), (15, "baja")])
def test_confianza_segun_flag_meanings(mask, texto):
    from src.fetch.goes_fdcf import _confidence_from_mask
    assert _confidence_from_mask(mask) == texto


def _hs(lat, lon):
    return SimpleNamespace(lat=lat, lon=lon, frp_mw=9.0, temp_k=330.0,
                           confidence="buena")


def test_el_conteo_nacional_separa_volcanes_de_incendios_vecinos():
    """Los cuatro focos del scan 25-12 17:40 UTC: Bolivia, Bolivia, Bolivia y
    Argentina. Ninguno está cerca de un volcán chileno."""
    from dashboard.map_helpers import estado_hotspots, filter_hotspots_near_volcanoes
    from src.fetch.goes_fdcf import ListaHotspots
    from tests.test_crater_visto import AHORA, SCAN
    focos = ListaHotspots([_hs(-17.3, -63.1), _hs(-14.9, -67.1),
                           _hs(-17.2, -64.2), _hs(-25.3, -62.0)],
                          crateres={"Lascar": "visto"})
    est = estado_hotspots(filter_hotspots_near_volcanoes(focos), SCAN, ahora=AHORA)
    assert est["valor"] == "0"
    assert "4 más en el mapa, lejos de los volcanes" in est["detalle"]
    focos.append(_hs(-23.37, -67.73))
    est = estado_hotspots(filter_hotspots_near_volcanoes(focos), SCAN, ahora=AHORA)
    assert est["valor"] == "1" and "≤30 km de un volcán" in est["detalle"]


def test_la_frase_nacional_no_le_pone_chile_a_lo_que_esta_en_el_mapa():
    from dashboard.map_helpers import frase_hotspots_chile
    from src.fetch.goes_fdcf import ListaHotspots
    focos = ListaHotspots([_hs(-17.3, -63.1).__dict__, _hs(-23.37, -67.73).__dict__])
    frase = frase_hotspots_chile(2, "2026-12-25T17:40:00", focos)
    assert "2 hot spot(s)" in frase and "en el mapa" in frase
    assert "1 a ≤30 km de un volcán" in frase
    assert "en Chile" not in frase


def test_el_mapa_dibuja_el_simbolo_de_la_leyenda():
    import plotly.graph_objects as go

    from dashboard.map_helpers import HOTSPOT_COLOR
    from dashboard.views.live_viewer import _add_hotspots
    from src.fetch.goes_fdcf import extract_hotspots
    fig = go.Figure()
    _add_hotspots(fig, [h.to_dict() for h in extract_hotspots(_fdcf_ds(), CAJA_V)])
    m = fig.data[0].marker
    assert m.symbol == "diamond"
    assert m.color == HOTSPOT_COLOR
    assert "km²" in fig.data[0].hovertext[0]


def test_la_grilla_del_volcan_dice_el_radio_del_conteo():
    from dashboard.map_helpers import estado_hotspots, filter_hotspots_near_volcanoes
    from src.fetch.goes_fdcf import extract_hotspots
    from tests.test_crater_visto import AHORA, SCAN
    hs = extract_hotspots(_fdcf_ds(), bounds=_caja("Villarrica"))
    det = estado_hotspots(filter_hotspots_near_volcanoes(hs), SCAN, ahora=AHORA)["detalle"]
    assert "≤30 km de un volcán" in det
