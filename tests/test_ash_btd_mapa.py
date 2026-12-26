"""Vista Ash + BTD: cada píxel se dibuja en su lugar (dic-2026).

El recorte viene en la grilla geoestacionaria del satélite, que es curva en lat/lon.
La vista lo estiraba como si fuera un rectángulo: en "Chile completo" el píxel de cada
volcán salía a entre 370 y 620 km de su triángulo. Aquí se marca el píxel de cada
volcán y se busca dónde quedó en la figura de verdad.
"""
import base64
import io

import numpy as np
import pytest
import xarray as xr
from PIL import Image

from src.process.geo import crop_to_bounds, get_lat_lon
from src.volcanos import CATALOG

PASO = 5.6e-5  # rad, píxel IR de 2 km
VOLCANES = [v for v in CATALOG if v.zone != "test"]


def _dist_km(lat1, lon1, lat2, lon2):
    dy = (np.asarray(lat1) - lat2) * 111.2
    dx = (np.asarray(lon1) - lon2) * 111.2 * np.cos(np.radians(lat2))
    return np.hypot(dx, dy)


@pytest.fixture(scope="module")
def disco():
    """Sector sudamericano de la grilla fija ABI, con su lat/lon por píxel."""
    x = (np.arange(-60, 700) + 0.5) * PASO
    y = -(np.arange(880, 2720) + 0.5) * PASO
    ds = xr.Dataset(coords={"x": x, "y": y})
    ds["goes_imager_projection"] = ((), 0, {
        "longitude_of_projection_origin": -75.0,
        "perspective_point_height": 35786023.0,
        "semi_major_axis": 6378137.0, "semi_minor_axis": 6356752.31414})
    return get_lat_lon(ds)


def _recorte(disco, zona):
    from dashboard.views.ash_viewer import ZONE_OPTIONS
    lat, lon = disco
    cero = xr.DataArray(np.zeros(lat.shape, "float32"), dims=("y", "x"))
    return crop_to_bounds(cero, lat, lon, ZONE_OPTIONS[zona])


def _volcanes_en(zona):
    from dashboard.views.ash_viewer import ZONE_OPTIONS
    b = ZONE_OPTIONS[zona]
    return [v for v in VOLCANES if b["lat_min"] < v.lat < b["lat_max"]
            and b["lon_min"] < v.lon < b["lon_max"]]


def _marcar(lat, lon, volcanes):
    """Marca 1 en el píxel que contiene a cada volcán."""
    a = np.zeros(lat.shape, "float32")
    for v in volcanes:
        d = np.abs(lat - v.lat) + np.abs(lon - v.lon) * np.cos(np.radians(v.lat))
        a[np.unravel_index(np.nanargmin(d), lat.shape)] = 1
    return a


def _centros_heatmap(fig):
    t = next(t for t in fig.data if t.type == "heatmap")
    z = np.asarray(t.z, dtype="float64")
    return z, np.asarray(t.y), np.asarray(t.x)


def _centros_imagen(fig):
    im = fig.layout.images[0]
    px = np.asarray(Image.open(io.BytesIO(base64.b64decode(im.source.split(",")[1]))))
    ny, nx = px.shape[:2]
    lat = im.y - (np.arange(ny) + 0.5) * im.sizey / ny
    lon = im.x + (np.arange(nx) + 0.5) * im.sizex / nx
    return px[..., 0].astype("float64") / 255, lat, lon


@pytest.mark.parametrize("zona", ["Chile completo", "Zona Norte", "Zona Austral"])
@pytest.mark.parametrize("panel", ["btd", "so2", "senal", "rgb"])
def test_el_pixel_de_cada_volcan_queda_bajo_su_triangulo(disco, zona, panel):
    from dashboard.views import ash_viewer as av
    _, lat, lon = _recorte(disco, zona)
    volcanes = _volcanes_en(zona)
    assert len(volcanes) >= 9
    a = _marcar(lat, lon, volcanes)
    if panel == "btd":
        z, y, x = _centros_heatmap(av._fig_btd(a, lat, lon, "", CATALOG))
    elif panel == "so2":
        z, y, x = _centros_heatmap(av._fig_so2(-a, lat, lon, "", CATALOG))
    elif panel == "senal":
        z, y, x = _centros_heatmap(av._fig_confidence(a, lat, lon, "", CATALOG))
    else:
        z, y, x = _centros_imagen(
            av._fig_ash_rgb(np.dstack([a, a, a]), lat, lon, "", CATALOG))
    filas, cols = np.where(z > 0.5)
    assert filas.size, "no se dibujó ningún píxel marcado"
    d = np.array([_dist_km(y[filas], x[cols], v.lat, v.lon) for v in volcanes])
    por_volcan = dict(zip([v.name for v in volcanes], d.min(axis=1).round()))
    assert d.min(axis=1).max() < 5, f"volcanes lejos de su píxel (km): {por_volcan}"
    assert d.min(axis=0).max() < 5, "hay píxeles marcados lejos de todo volcán"


def test_la_malla_no_inventa_valores_y_casi_no_pierde_pixeles(disco):
    from dashboard.views import ash_viewer as av
    _, lat, lon = _recorte(disco, "Zona Norte")
    a = np.arange(lat.size, dtype="float64").reshape(lat.shape)
    z, _, _ = _centros_heatmap(av._fig_btd(a, lat, lon, "", CATALOG))
    dibujados = np.unique(z[np.isfinite(z)])
    assert np.all(dibujados == np.round(dibujados)), "hay valores que no son de ningún píxel"
    b = av.ZONE_OPTIONS["Zona Norte"]
    dentro = ((lat > b["lat_min"]) & (lat < b["lat_max"])
              & (lon > b["lon_min"]) & (lon < b["lon_max"]))
    assert np.isin(a[dentro], dibujados).mean() > 0.99


def test_un_hueco_queda_vacio_y_no_se_rellena_con_el_vecino(disco):
    from dashboard.views import ash_viewer as av
    _, lat, lon = _recorte(disco, "Zona Norte")
    lat, lon = lat.copy(), lon.copy()
    hueco = (np.abs(lat + 23) < 1) & (np.abs(lon + 69) < 1)
    lat[hueco] = np.nan
    lon[hueco] = np.nan
    z, y, x = _centros_heatmap(av._fig_btd(np.ones(lat.shape), lat, lon, "", CATALOG))
    centro = z[np.ix_(np.abs(y + 23) < 0.9, np.abs(x + 69) < 0.9)]
    assert centro.size and not np.isfinite(centro).any()
    assert np.isfinite(z).mean() > 0.8
