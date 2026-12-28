"""Un disco sintético pasado por la reproyección de RAMMB tiene que caer donde dice la coordenada, no medio píxel al NO.

Por qué: el índice 0 de `map_coordinates` es el CENTRO del primer píxel y la posición 0 de la proyección es su BORDE. Sin restar
0,5 toda imagen de RAMMB se dibujaba 1 a 2 km al noroeste en Ash RGB y SO2, y 2 a 4 km en el mapa nacional, mientras que el
triángulo, los hot spots y los anillos iban en su lugar (hallazgo 1101, 27-12-2026).
"""
import numpy as np
import pytest
from pyproj import Proj

from src.config import ABI_MAX_SCAN_ANGLE, GOES19_PERSPECTIVE_POINT_HEIGHT, GOES19_SAT_LON
from src.fetch.rammb_slider import get_tile_size, reproject_to_latlon

VOLCANES = {"Láscar": (-23.37, -67.73), "Villarrica": (-39.42, -71.93), "Hudson": (-45.90, -72.97)}


def _pixel(lat, lon, zoom):
    """Columna y fila continuas en el disco completo: el píxel k va del borde k al borde k + 1."""
    p = Proj(proj="geos", lon_0=GOES19_SAT_LON, h=GOES19_PERSPECTIVE_POINT_HEIGHT, ellps="GRS80", sweep="x")
    x, y = (np.asarray(v) / GOES19_PERSPECTIVE_POINT_HEIGHT for v in p(lon, lat))
    centro = 2 ** zoom * get_tile_size(zoom) / 2
    return centro + x * centro / ABI_MAX_SCAN_ANGLE, centro - y * centro / ABI_MAX_SCAN_ANGLE


def _disco(lat, lon, zoom, sigma=1.5):
    """Recorte de 200 px del disco completo con una mancha gaussiana angosta centrada en (lat, lon).

    El píxel k va del borde k al borde k+1: su centro está en k + 0,5. Esa es la definición que vigila la prueba.
    Angosta a propósito: a 46° S el píxel se estira con la latitud y el centroide de una mancha ancha se corre solo.
    """
    col, fila = _pixel(lat, lon, zoom)
    c0, f0 = int(col) - 100, int(fila) - 100
    f, c = np.mgrid[0:200, 0:200] + 0.5
    g = 250 * np.exp(-((c + c0 - col) ** 2 + (f + f0 - fila) ** 2) / (2 * sigma ** 2))
    return np.repeat(np.rint(g)[..., None], 3, -1).astype(np.uint8), c0, f0


@pytest.mark.parametrize("zoom", [2, 3, 4])
@pytest.mark.parametrize("volcan", VOLCANES)
def test_la_imagen_cae_en_su_coordenada(volcan, zoom):
    lat, lon = VOLCANES[volcan]
    img, c0, f0 = _disco(lat, lon, zoom)
    r = 1.0
    b = dict(lat_min=lat - r, lat_max=lat + r, lon_min=lon - r, lon_max=lon + r)
    n = 401
    a = reproject_to_latlon(img, c0, f0, out_bounds=b, out_size=(n, n), zoom=zoom)[..., 0].astype(float)
    assert a.max() > 200, "la mancha no está en el encuadre: la prueba no mide nada"
    la, lo = np.linspace(b["lat_max"], b["lat_min"], n), np.linspace(b["lon_min"], b["lon_max"], n)
    norte = ((a.sum(1) * la).sum() / a.sum() - lat) * 111.0
    este = ((a.sum(0) * lo).sum() / a.sum() - lon) * 111.3 * np.cos(np.radians(lat))
    assert abs(norte) < 0.25 and abs(este) < 0.25, f"corrida {norte:+.2f} km al N y {este:+.2f} km al E"


def test_el_borde_del_mosaico_conserva_su_dato():
    """El medio píxel del borde está fuera de los centros, pero tiene dato: repite el borde, no queda en negro."""
    lat, lon = VOLCANES["Villarrica"]
    _, c0, f0 = _disco(lat, lon, 3)
    n = 1500
    b = dict(lat_min=lat - 5, lat_max=lat + 5, lon_min=lon - 5, lon_max=lon + 5)
    a = reproject_to_latlon(np.full((200, 200, 3), 200, np.uint8), c0, f0, out_bounds=b, out_size=(n, n), zoom=3)[..., 0]
    LON, LAT = np.meshgrid(np.linspace(b["lon_min"], b["lon_max"], n), np.linspace(b["lat_max"], b["lat_min"], n))
    col, fila = _pixel(LAT, LON, 3)
    dentro = (col - c0 > 0) & (col - c0 < 200) & (fila - f0 > 0) & (fila - f0 < 200)
    assert 0.05 < dentro.mean() < 0.95, "el encuadre no cruza el borde: la prueba no mide nada"
    assert (a[dentro] >= 199).all() and (a[~dentro] == 0).all()
