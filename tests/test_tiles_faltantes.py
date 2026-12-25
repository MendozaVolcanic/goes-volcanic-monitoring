"""Un tile de RAMMB que no baja no puede pasar por imagen buena.

Por qué importa: el hueco quedaba en negro y la vista no decía nada. En Ash RGB
el negro se lee como nube alta y fría, así que una descarga fallida se veía
como un estado de la atmósfera (hasta 73 % del encuadre de un volcán).
"""
from __future__ import annotations

import numpy as np
import pytest

from src.fetch import rammb_slider as RS

NUEVO, PREVIO = "20261225180021", "20261225175021"
ZONA = {"lat_min": -28.0, "lat_max": -17.5, "lon_min": -82.0, "lon_max": -60.0}
COLOR = (120, 40, 200)


@pytest.fixture()
def red(monkeypatch):
    """`red(ts, fila, col)` marca un tile como imposible de bajar."""
    caidos: set = set()

    def tile(product, ts, zoom, row, col):
        if (ts, row, col) in caidos:
            return None
        return np.full((512, 512, 3), COLOR, np.uint8)

    monkeypatch.setattr(RS, "fetch_tile", tile)
    return lambda *a: caidos.add(a)


def _tiles():
    filas, cols = RS.get_tiles_for_bounds(ZONA, 3)
    assert len(filas) * len(cols) > 1, "el encuadre tiene que tocar varios tiles"
    return filas, cols


def _hueco_oscuro(img):
    return float((img.sum(axis=2) == 0).mean())


def test_el_hueco_no_se_pinta_negro_y_se_cuenta(red):
    filas, cols = _tiles()
    red(NUEVO, filas[0], cols[0])
    img, sin_dato = RS.fetch_frame_detallado("eumetsat_ash", NUEVO, ZONA)
    assert _hueco_oscuro(img) == 0.0
    distinto = float((np.abs(img.astype(int) - COLOR).sum(axis=2) > 6).mean())
    assert 0.02 < sin_dato < 1.0
    assert distinto == pytest.approx(sin_dato, abs=0.02)
    # La trama tiene los dos tonos: un gris parejo se leería como nube.
    g = img[..., 0][np.abs(img.astype(int) - COLOR).sum(axis=2) > 6]
    assert (g > 100).mean() > 0.2 and (g < 65).mean() > 0.2


def test_imagen_entera_no_tiene_hueco(red):
    img, sin_dato = RS.fetch_frame_detallado("eumetsat_ash", NUEVO, ZONA)
    assert sin_dato == 0.0 and (img == COLOR).all()


def test_scan_con_hueco_cede_ante_el_previo_entero(red):
    filas, cols = _tiles()
    red(NUEVO, filas[0], cols[0])
    img, ts, zoom, sin_dato = RS.fetch_frame_robust_detallado(
        "eumetsat_ash", [NUEVO, PREVIO], ZONA, zoom_preferred=3)
    assert (ts, sin_dato) == (PREVIO, 0.0)
    assert (img == COLOR).all()
    assert RS.fetch_frame_robust("eumetsat_ash", [NUEVO, PREVIO], ZONA,
                                 zoom_preferred=3)[1] == PREVIO


def test_si_ninguno_esta_entero_gana_el_de_menos_hueco(red):
    filas, cols = _tiles()
    for c in cols:
        red(NUEVO, filas[0], c)
    red(PREVIO, filas[0], cols[0])
    _, ts, _, sin_dato = RS.fetch_frame_robust_detallado(
        "eumetsat_ash", [NUEVO, PREVIO], ZONA, zoom_preferred=3)
    assert ts == PREVIO and sin_dato > 0


def test_la_reproyeccion_usa_la_longitud_de_goes19(monkeypatch):
    """Con la longitud de GOES-16 (-75,2) todo Chile queda corrido unos 17 km.

    La posición esperada se calcula aquí con -75,0 escrito a mano, sin usar la
    constante del módulo: si alguien la cambia, la marca aparece corrida.
    """
    from pyproj import Proj
    h, lado, zoom = 35786023.0, 512, 4
    lat, lon = -39.42, -71.93                       # Villarrica
    p = Proj(proj="geos", lon_0=-75.0, h=h, ellps="GRS80", sweep="x")
    x, y = p(lon, lat)
    centro = 2 ** zoom * lado / 2
    col = centro + (x / h) * centro / 0.151872
    fila = centro - (y / h) * centro / 0.151872
    marca = np.zeros((2 ** zoom * lado,) * 2, np.uint8)
    marca[int(round(fila)) - 1:int(round(fila)) + 2,
          int(round(col)) - 1:int(round(col)) + 2] = 255

    def tile(product, ts, z, r, c):
        t = marca[r * lado:(r + 1) * lado, c * lado:(c + 1) * lado]
        return np.repeat(t[..., None], 3, axis=2)

    monkeypatch.setattr(RS, "fetch_tile", tile)
    b = {"lat_min": lat - 0.5, "lat_max": lat + 0.5,
         "lon_min": lon - 0.5, "lon_max": lon + 0.5}
    img = RS.fetch_frame_for_bounds("geocolor", NUEVO, b, zoom=4)[..., 0]
    f, c = np.nonzero(img > 127)
    lat_vista = b["lat_max"] - f.mean() / (img.shape[0] - 1)
    lon_vista = b["lon_min"] + c.mean() / (img.shape[1] - 1)
    assert abs(lat_vista - lat) * 111 < 3, "corrimiento norte-sur"
    assert abs(lon_vista - lon) * 86 < 3, "corrimiento este-oeste"
