"""Generación de productos volcánicos desde L1b GOES-19 para fechas históricas.

Motivo (el "por qué"): RAMMB/CIRA SLIDER borra lo viejo: medido el 15-11-2026
guardaba un tramo continuo de 76 días y días sueltos más atrás.
El bucket S3 `noaa-goes19` guarda las bandas L1b crudas de forma indefinida
(desde abril 2025, cuando GOES-19 pasó a GOES-East). Por eso, cuando RAMMB no
tiene un frame para una fecha, podemos REGENERAR el producto desde las bandas
L1b con el mismo motor de procesamiento que usa el NRT (Planck → BT → recetas).

Una sola función `fetch_l1b_rgb(product, dt, bounds)` cubre los 4 productos del
backfill, devolviendo un RGB uint8 (H, W, 3) ya recortado al bbox:

  - "geocolor"                               → TrueColor aprox. diurno (bandas
        1/2/3, geocolor_lite) + IR pseudo-color nocturno (banda 13). NO es el
        GeoColor de CIRA (sin Rayleigh, sin night-lights) — es una aproximación
        de color real suficiente para ver pluma visible y contexto.
  - "eumetsat_ash"                           → Ash RGB RAMMB/CIRA (bandas
        11/13/14/15). Mismo motor que la detección de ceniza propia.
  - "jma_so2"                                → Ash/SO2 RGB (bandas 11/14/15),
        SO2 resaltado en verde.
  - "split_window_difference_10_3-12_3"      → BTD split-window (bandas 14/15)
        mapeado a un colormap divergente (negativo = ceniza, Prata 1989).

Es el mismo pipeline que `src/process/pipeline.py` y `hires_pipeline.py`, pero
empaquetado por-producto para usarse como FALLBACK frame-a-frame en el backfill.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import xarray as xr

from src.fetch.goes_s3 import _get_fs  # noqa: F401  (test_granule_select: instancia única)
from src.fetch.goes_s3 import _scan_start, download_band_near, open_band
from src.process.ash_detection import compute_btd_split_window
from src.process.ash_rgb import generate_ash_rgb, generate_ash_so2_rgb
from src.process.brightness_temp import rad_to_bt
from src.process.geo import crop_to_bounds, get_lat_lon
from src.process.geocolor_lite import (
    bt_to_pseudo_color_ir, rad_to_reflectance, solar_elevation, true_color_rgb,
)

logger = logging.getLogger(__name__)

# Bandas L1b necesarias por producto (sin contar el fallback nocturno de geocolor)
PRODUCT_BANDS: dict[str, list[int]] = {
    "geocolor": [1, 2, 3],                          # + 13 de noche
    "eumetsat_ash": [11, 13, 14, 15],               # Ash RGB CIRA
    "jma_so2": [11, 14, 15],                         # Ash/SO2 RGB
    "split_window_difference_10_3-12_3": [14, 15],  # BTD
}

DAY_NIGHT_THRESHOLD_DEG = 5.0


def _bajar_mismo_scan(dt: datetime, bands: list[int]) -> dict[int, Path] | None:
    """Las bandas del scan más cercano a `dt`, o None si falta alguna.

    Todas tienen que ser del MISMO scan: con un hueco de NOAA la más cercana de cada
    una puede ser distinta, y mezclarlas pinta colores que no existen (mismo guard que
    ``scene.py`` y ``hires_pipeline.py``). La descarga es atómica y con lock por
    archivo: el backfill pide productos con bandas en común desde varios hilos.
    """
    paths = {}
    for b in bands:
        p = download_band_near(dt, b)
        if p is None:
            logger.warning("L1b: falta la banda %d cerca de %s", b, dt.isoformat())
            return None
        paths[b] = p
    inicios = {b: _scan_start(Path(p).name) for b, p in paths.items()}
    if len(set(inicios.values())) > 1:
        logger.warning("L1b: bandas de scans distintos cerca de %s: %s", dt.isoformat(), inicios)
        return None
    return paths


def _downsample_2x(arr: np.ndarray) -> np.ndarray:
    """Downsample 2x (block-mean) — banda 2 (0.5km) → 1km para alinear con 1/3."""
    h, w = arr.shape[:2]
    h2, w2 = h // 2, w // 2
    return arr[:h2 * 2, :w2 * 2].reshape(h2, 2, w2, 2).mean(axis=(1, 3))


def _btd_to_rgb(btd: np.ndarray, vmin: float = -4.0, vmax: float = 4.0
                ) -> np.ndarray:
    """Mapear BTD split-window (K) a un colormap divergente azul↔rojo.

    Negativo (ceniza de silicatos, Prata 1989) → rojo. Cero → gris neutro.
    Positivo (nubes meteo de hielo/agua) → azul. NaN → negro (espacio/borde).
    """
    norm = np.clip((btd - vmin) / (vmax - vmin), 0, 1)  # 0=ash, 1=meteo
    nan = np.isnan(btd)
    # Interpolación lineal entre rojo (0), gris (0.5) y azul (1).
    r = np.where(norm < 0.5, 1.0, 1.0 - (norm - 0.5) * 2.0)
    b = np.where(norm < 0.5, norm * 2.0, 1.0)
    g = 1.0 - np.abs(norm - 0.5) * 2.0  # pico gris-claro en el centro
    g = 0.3 + g * 0.5
    rgb = np.clip(np.dstack([r, g, b]), 0, 1)
    rgb[nan] = 0.0
    return (rgb * 255).astype(np.uint8)


def _ir_product(product: str, dt: datetime, bounds: dict) -> np.ndarray | None:
    """Productos IR (ash/so2/btd): bandas 2km, mismo grid, crop directo."""
    bands = PRODUCT_BANDS[product]
    paths = _bajar_mismo_scan(dt, bands)
    if paths is None:
        return None
    datasets = {b: open_band(p) for b, p in paths.items()}
    try:
        bts = {b: rad_to_bt(ds) for b, ds in datasets.items()}
        # lat/lon desde la primera banda (todas comparten grid 2km)
        ref = bands[0]
        lat, lon = get_lat_lon(datasets[ref])
        crops = {}
        for b in bands:
            c, _, _ = crop_to_bounds(bts[b], lat, lon, bounds)
            crops[b] = c
        if any(crops[b].size == 0 for b in bands):
            logger.warning("L1b %s: bbox sin datos tras crop", product)
            return None
        das = {b: xr.DataArray(crops[b], dims=["y", "x"]) for b in bands}

        if product == "eumetsat_ash":
            rgb = generate_ash_rgb(das[11], das[13], das[14], das[15])
        elif product == "jma_so2":
            rgb = generate_ash_so2_rgb(das[11], das[14], das[15])
        elif product == "split_window_difference_10_3-12_3":
            btd = compute_btd_split_window(das[14], das[15])
            return _btd_to_rgb(btd.values)
        else:
            return None
        return (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
    finally:
        for ds in datasets.values():
            ds.close()


def _geocolor_product(dt: datetime, bounds: dict) -> np.ndarray | None:
    """GeoColor aprox.: TrueColor diurno (1/2/3) o IR pseudo-color nocturno (13)."""
    lat_c = (bounds["lat_min"] + bounds["lat_max"]) / 2
    lon_c = (bounds["lon_min"] + bounds["lon_max"]) / 2
    sun_alt = solar_elevation(lat_c, lon_c, dt)
    is_day = sun_alt >= DAY_NIGHT_THRESHOLD_DEG

    if is_day:
        paths = _bajar_mismo_scan(dt, [1, 2, 3])
        if paths is not None:
            datasets = {b: open_band(p) for b, p in paths.items()}
            try:
                refl = {b: rad_to_reflectance(datasets[b]["Rad"], datasets[b])
                        for b in (1, 2, 3)}
                refl[2] = _downsample_2x(refl[2])  # 0.5km → 1km
                lat, lon = get_lat_lon(datasets[1])
                b1, _, _ = crop_to_bounds(xr.DataArray(refl[1], dims=["y", "x"]),
                                          lat, lon, bounds)
                b2, _, _ = crop_to_bounds(xr.DataArray(refl[2], dims=["y", "x"]),
                                          lat, lon, bounds)
                b3, _, _ = crop_to_bounds(xr.DataArray(refl[3], dims=["y", "x"]),
                                          lat, lon, bounds)
                if b2.size == 0:
                    logger.warning("L1b geocolor: bbox sin datos visibles")
                    return None
                return true_color_rgb(b1, b2, b3)
            finally:
                for ds in datasets.values():
                    ds.close()

    # Noche (o sin visibles): IR pseudo-color desde banda 13.
    p13 = download_band_near(dt, 13)
    if p13 is None:
        logger.warning("L1b geocolor: sin banda 13 para fallback nocturno")
        return None
    ds13 = open_band(p13)
    try:
        bt = rad_to_bt(ds13)
        lat, lon = get_lat_lon(ds13)
        crop, _, _ = crop_to_bounds(bt, lat, lon, bounds)
        if crop.size == 0:
            return None
        return bt_to_pseudo_color_ir(crop)
    finally:
        ds13.close()


def fetch_l1b_rgb(product: str, dt: datetime, bounds: dict) -> np.ndarray | None:
    """RGB uint8 (H, W, 3) de un producto, regenerado desde L1b GOES-19.

    Args:
        product: clave RAMMB del producto ('geocolor', 'eumetsat_ash',
                 'jma_so2', 'split_window_difference_10_3-12_3').
        dt:      datetime UTC objetivo (se elige el scan L1b más cercano).
        bounds:  dict lat_min/lat_max/lon_min/lon_max del bbox a recortar.

    Returns:
        Array RGB uint8, o None si no hay datos / producto desconocido / error.
    """
    if product not in PRODUCT_BANDS:
        logger.warning("fetch_l1b_rgb: producto desconocido '%s'", product)
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    try:
        if product == "geocolor":
            return _geocolor_product(dt, bounds)
        return _ir_product(product, dt, bounds)
    except Exception as e:
        logger.exception("fetch_l1b_rgb %s @ %s: %s", product, dt.isoformat(), e)
        return None
