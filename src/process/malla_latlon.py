"""Pasa un recorte de la grilla fija de GOES a una malla regular en lat/lon.

Por qué existe: el satélite entrega filas y columnas de ángulo de barrido, y esas
filas son curvas sobre la Tierra. Dibujar el recorte como un rectángulo lat/lon
corre cada píxel: en el encuadre de todo Chile el corrimiento era de 370 a 620 km.

Se toma el píxel más cercano al centro de cada celda, sin interpolar: una BTD
promediada entre la pluma y su borde sería un valor que nadie midió.
"""

from __future__ import annotations

import numpy as np

# Paso de la malla. El píxel IR de 2 km se separa como mínimo 0,0194° en latitud y
# 0,0190° en longitud dentro de Chile (medido en la grilla real): con este paso se
# dibuja más del 99 % de los píxeles. Con 0,025° se perdía el 18 %, y una pluma
# chica puede ser un solo píxel.
PASO_DEG = 0.019

# Distancia máxima entre el centro de la celda y el píxel que la pinta. En el sur el
# píxel mide hasta 5,3 km de norte a sur y la distancia normal llega a 3,9 km. Más
# lejos que esto no hay dato, y la celda queda vacía en vez de copiar el borde.
TOPE_KM = 4.5

_RADIO_KM = 6371.0


def _xyz(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return _RADIO_KM * np.stack(
        [np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], axis=-1)


def malla_regular(lat: np.ndarray, lon: np.ndarray, paso: float = PASO_DEG):
    """Malla regular que cubre los píxeles con lat/lon finitas.

    Returns:
        ``(indice, lat_eje, lon_eje)``. ``indice`` (H, W) es la posición aplanada del
        píxel que pinta cada celda, o -1 si no hay ninguno cerca. ``lat_eje`` va de
        norte a sur (fila 0 arriba, como una imagen) y ``lon_eje`` de oeste a este;
        ambos son CENTROS de celda.
    """
    from scipy.spatial import cKDTree

    finitos = np.flatnonzero(np.isfinite(lat) & np.isfinite(lon))
    if finitos.size == 0:
        return np.zeros((0, 0), "int32"), np.zeros(0), np.zeros(0)
    la, lo = lat.ravel()[finitos], lon.ravel()[finitos]

    def eje(a, b):
        n = max(1, int(np.ceil((b - a) / paso)))
        return a + (np.arange(n) + 0.5) * (b - a) / n

    lat_eje = eje(float(la.min()), float(la.max()))[::-1]
    lon_eje = eje(float(lo.min()), float(lo.max()))
    celdas = _xyz(*np.meshgrid(lat_eje, lon_eje, indexing="ij")).reshape(-1, 3)
    _, k = cKDTree(_xyz(la, lo)).query(celdas, distance_upper_bound=TOPE_KM, workers=-1)
    # Sin vecino dentro del tope, cKDTree devuelve k == n.
    indice = np.append(finitos, -1)[k].astype("int32")
    return indice.reshape(lat_eje.size, lon_eje.size), lat_eje, lon_eje


def en_malla(a: np.ndarray, indice: np.ndarray) -> np.ndarray:
    """Valores de ``a`` (H, W) o (H, W, 3) en la malla; NaN donde no hay píxel."""
    plano = a.reshape(-1, *a.shape[2:]).astype("float32")
    salida = plano[np.maximum(indice, 0)]
    salida[indice < 0] = np.nan
    return salida
