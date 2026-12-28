"""Cliente para el tile server de RAMMB/CIRA Slider.

Accede a imágenes GOES-19 pre-procesadas en tiempo real desde
slider.cira.colostate.edu (Colorado State University / CIRA).

Productos disponibles para GOES-19 Full Disk:
  geocolor        → GeoColor (color real mejorado)
  eumetsat_ash    → Ash RGB (EUMETSAT)
  jma_so2         → SO2 indicator (JMA)
  split_window_difference_10_3-12_3 → BTD 10.3-12.3 um

Tile URL format:
  https://slider.cira.colostate.edu/data/imagery/
    YYYY/MM/DD/goes-19---full_disk/{product}/{timestamp}/{ZZ}/{RRR}_{CCC}.png

Cadencia Full Disk: cada 10 minutos.
"""

import io
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
from PIL import Image

from src.fetch.cache_inmutable import CacheInmutable

logger = logging.getLogger(__name__)

BASE_URL = "https://slider.cira.colostate.edu"
SATELLITE = "goes-19"
SECTOR = "full_disk"
TILE_SIZE = 678        # Todos los tiles son 678×678 px
TIMEOUT = 20

# RAMMB cambia de tile size en zoom>=3
TILE_SIZE_Z3 = 512  # zoom 3 y 4 usan 512px por tile

def get_tile_size(zoom: int) -> int:
    """678px para zoom<=2, 512px para zoom>=3."""
    return TILE_SIZE_Z3 if zoom >= 3 else TILE_SIZE

# Niveles de zoom por tipo de vista
ZOOM_CHILE  = 2   # Chile completo  (~5.1 km/px)
ZOOM_ZONE   = 3   # Por zona        (~3.4 km/px, 4×4 tiles)
ZOOM_VOLCAN = 4   # Volcán zoom     (~1.7 km/px, ~9-12 tiles)

# Radio estándar para vista volcán. Re-export desde src.config.
# El valor canónico vive en src/config.py para que mosaico, hires y otros
# pipelines refieran al mismo numero (cambio una vez, aplica a todos).
from src.config import VOLCANO_RADIUS_DEG_FULL as VOLCANO_RADIUS_DEG  # noqa: E402,F401

# Constantes fisicas canonical desde src/config (con try/except fallback
# por si Streamlit Cloud falla el import cross-package durante hot-reload —
# mismo patron que usamos para MOSAICO_RADIUS_DEG en dashboard/views/).
try:
    from src.config import GOES19_SAT_LON as _SAT_LON_DEFAULT
    from src.config import GOES19_PERSPECTIVE_POINT_HEIGHT as _H_DEFAULT
    from src.config import ABI_MAX_SCAN_ANGLE as _ABI_MAX_DEFAULT
except Exception:
    _SAT_LON_DEFAULT = -75.0
    _H_DEFAULT = 35786023.0
    _ABI_MAX_DEFAULT = 0.151872

# Tiles Chile completo a zoom=3 (calculados desde scan angles del zoom=2)
# zoom=2 Chile: cols[1,2] rows[2,3] → scan angles x∈[-0.0759,+0.0758] y∈[0,-0.1518]
# zoom=3 cfac=13484 center=2048: cols [2..5] rows [4..7]
CHILE_TILES_Z3 = {"rows": [4, 5, 6, 7], "cols": [2, 3, 4, 5]}

# Zoom MÁXIMO que RAMMB publica por producto (goes-19, full_disk).
#
# QUÉ: el tope de zoom de cada producto. POR QUÉ: Ash RGB y SO2 se arman con
# bandas IR de 2 km, y el Slider no los publica más finos que zoom 3. No es una
# falla intermitente (así lo describía el código hasta nov-2026): la
# configuración del propio Slider (`/js/define-products.js`, sector full_disk)
# declara `max_zoom_level` 5 y, para `eumetsat_ash` y `jma_so2`,
# `zoom_level_adjust` 2 y `resolution` "2 km", o sea 5 menos 2 = 3. GeoColor se
# apoya en la banda 2 (0,5 km) y llega a 5. Medido en vivo el 15-nov-2026 en 12
# timestamps repartidos en 16 h: Ash y SO2 dieron 404 en zoom 4 las 12 veces y
# 200 en zoom 3 las 12; GeoColor, 200 en ambos. Pedir zoom 4 costaba una
# cadena de 404 por panel en cada tick (560 de 739 pedidos de tiles en Modo
# Guardia) y demoraba el panel sin ganar un solo píxel de información.
# Producto que no esté acá: sin tope propio (no se inventa).
PRODUCT_MAX_ZOOM = {
    "geocolor": 5,
    "eumetsat_ash": 3,
    "jma_so2": 3,
    "split_window_difference_10_3-12_3": 3,
}


def zoom_efectivo(product: str, zoom: int) -> int:
    """Zoom que de verdad se puede pedir: el solicitado, topado al del producto."""
    return min(int(zoom), PRODUCT_MAX_ZOOM.get(product, int(zoom)))


def zoom_reducido(product: str, zoom_usado: int, zoom_pedido: int) -> bool:
    """¿El frame vino más grueso de lo que el producto permite?

    Se compara contra `zoom_efectivo`, no contra lo pedido: Ash a zoom 3 es su
    resolución máxima y avisarlo como "reducido" dejaba el aviso encendido
    siempre, que es lo mismo que no tener aviso. GeoColor a zoom 3 sí es una
    degradación real (cayó al fallback porque zoom 4 no cargó).
    """
    return int(zoom_usado) < zoom_efectivo(product, zoom_pedido)


# Productos volcánicos disponibles y sus nombres para mostrar
PRODUCTS = {
    "geocolor":    "GeoColor (color real)",
    "eumetsat_ash": "Ash RGB (EUMETSAT/CIRA)",
    "jma_so2":     "SO2 (JMA)",
    "split_window_difference_10_3-12_3": "BTD 10.3-12.3 um",
}

# Tiles que cubren Chile y Sudamérica meridional en zoom nivel 2
# Full disk 10848×10848 nativa → zoom 2 = 4×4 tiles de 2712 px c/u
# Chile (lat -56 a -17.5, lon -76 a -66):
#   rows nativas ~6600-9200 → tiles fila 2 y 3
#   cols nativas ~4600-6100 → tiles col 1 y 2
CHILE_TILES_Z2 = {"rows": [2, 3], "cols": [1, 2]}

# Zoom 1 (2×2 tiles) cubre toda Sudamérica — más contexto, menor resolución
SOUTH_AMERICA_TILES_Z1 = {"rows": [1], "cols": [0, 1]}


def get_tiles_for_bounds(
    bounds: dict,
    zoom: int,
    sat_lon: float = _SAT_LON_DEFAULT,
) -> tuple[list[int], list[int]]:
    """Calcular qué tiles RAMMB cubren los bounds lat/lon dados.

    Usa la proyección GEOS para encontrar los píxeles del full-disk
    correspondientes a las 4 esquinas del área y devuelve los tiles necesarios.
    """
    try:
        from pyproj import Proj
    except ImportError:
        logger.warning("pyproj no disponible, usando tiles default")
        return CHILE_TILES_Z2["rows"], CHILE_TILES_Z2["cols"]

    tile_sz   = get_tile_size(zoom)
    n_tiles   = 2 ** zoom
    full_disk = n_tiles * tile_sz
    center    = full_disk / 2.0
    ABI_MAX   = _ABI_MAX_DEFAULT
    cfac      = center / ABI_MAX
    h_m       = _H_DEFAULT

    p = Proj(proj="geos", lon_0=sat_lon, h=h_m, ellps="GRS80", sweep="x")

    corners = [
        (bounds["lon_min"], bounds["lat_min"]),
        (bounds["lon_min"], bounds["lat_max"]),
        (bounds["lon_max"], bounds["lat_min"]),
        (bounds["lon_max"], bounds["lat_max"]),
    ]

    tile_cols_found, tile_rows_found = [], []
    for lon, lat in corners:
        try:
            x_m, y_m = p(lon, lat)
        except Exception:
            continue
        if not (np.isfinite(x_m) and np.isfinite(y_m)
                and abs(x_m) < 1e10 and abs(y_m) < 1e10):
            continue
        pix_col = center + (x_m / h_m) * cfac
        pix_row = center - (y_m / h_m) * cfac
        tc = int(max(0, min(pix_col / tile_sz, n_tiles - 1)))
        tr = int(max(0, min(pix_row / tile_sz, n_tiles - 1)))
        tile_cols_found.append(tc)
        tile_rows_found.append(tr)

    if not tile_cols_found:
        return CHILE_TILES_Z2["rows"], CHILE_TILES_Z2["cols"]

    return (
        list(range(min(tile_rows_found), max(tile_rows_found) + 1)),
        list(range(min(tile_cols_found), max(tile_cols_found) + 1)),
    )


# Session HTTP compartida — definicion en src/fetch/_http_session
from src.fetch._http_session import get_session as _get_session



def get_latest_timestamps(product: str, n: int = 24) -> list[str]:
    """Obtener los N timestamps más recientes para un producto.

    Args:
        product: ID del producto (e.g., 'geocolor', 'eumetsat_ash').
        n: Cantidad de timestamps a retornar (max 100).

    Returns:
        Lista de timestamps como strings (14 dígitos: YYYYMMDDHHmmss),
        ordenados de más reciente a más antiguo.

    Notas:
      - Agregamos un cache-buster ?_=<epoch> para evitar que un CDN/proxy
        intermedio (o el cache del cliente requests) nos sirva una version
        antigua de latest_times.json. El JSON en si es pequeño (~1 KB) pero
        si queda cacheado arriba, no veriamos el scan nuevo aunque exista.
      - Ademas mandamos headers Cache-Control/Pragma por si algun proxy
        respeta header en lugar de query-string.
    """
    import time as _t
    url = (f"{BASE_URL}/data/json/{SATELLITE}/{SECTOR}/{product}"
           f"/latest_times.json?_={int(_t.time())}")
    headers = {"Cache-Control": "no-cache", "Pragma": "no-cache"}
    try:
        resp = _get_session().get(url, timeout=TIMEOUT, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        times = [str(t) for t in data.get("timestamps_int", [])]
        return times[:n]
    except Exception as e:
        logger.error("Error obteniendo timestamps para %s: %s", product, e)
        return []


def ts_to_parts(ts: str) -> tuple[str, str, str]:
    """Convertir timestamp 14-dígitos a (YYYY, MM, DD)."""
    return ts[:4], ts[4:6], ts[6:8]


# Tiles ya bajados, por (producto, ts, zoom, fila, columna). Un tile RAMMB es
# inmutable: la URL lleva el timestamp del scan. Se guardan los PNG crudos
# (~100-400 kB) y no el array decodificado (~0,8 MB): entra 3-4 veces más en el
# mismo techo y decodificar cuesta milisegundos. 128 MB cubren de sobra los
# tiles únicos de un ciclo (Guardia + Sala + Operacional, con los 3 ts de
# fallback). Las fallas NO se guardan: ver src/fetch/cache_inmutable.py.
_TILES = CacheInmutable("tiles_rammb", max_bytes=128 * 1024 * 1024)


def _tile_url(product: str, ts: str, zoom: int, row: int, col: int) -> str:
    yyyy, mm, dd = ts_to_parts(ts)
    return (
        f"{BASE_URL}/data/imagery/{yyyy}/{mm}/{dd}"
        f"/{SATELLITE}---{SECTOR}/{product}/{ts}"
        f"/{zoom:02d}/{row:03d}_{col:03d}.png"
    )


def _bajar_tile(url: str) -> bytes | None:
    """PNG crudo del tile, o None si no existe (404) o la red falló."""
    try:
        resp = _get_session().get(url, timeout=TIMEOUT)
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
        return resp.content or None
    except Exception as e:
        logger.warning("Tile %s: %s", "/".join(url.rsplit("/", 4)[-4:]), e)
        return None


def fetch_tile(product: str, ts: str, zoom: int, row: int, col: int) -> np.ndarray | None:
    """Descargar un tile individual (o leerlo del caché si ya se bajó).

    Returns:
        Array numpy (TILE_SIZE, TILE_SIZE, 3) uint8, o None si falla.
    """
    url = _tile_url(product, ts, zoom, row, col)
    crudo = _TILES.obtener((product, ts, zoom, row, col),
                           lambda: _bajar_tile(url))
    if crudo is None:
        return None
    try:
        return np.array(Image.open(io.BytesIO(crudo)).convert("RGB"))
    except Exception as e:
        logger.warning("Tile %d_%d zoom%d ts=%s ilegible: %s", row, col, zoom, ts, e)
        return None


def tile_cache_stats() -> dict:
    """Aciertos, descargas y bytes del caché de tiles (diagnóstico)."""
    return _TILES.stats()


def reproject_to_latlon(
    img: np.ndarray,
    col_start: int,
    row_start: int,
    out_bounds: dict | None = None,
    out_size: tuple[int, int] | None = None,
    sat_lon: float = _SAT_LON_DEFAULT,
    zoom: int = 2,
    tile_sz: int | None = None,
) -> np.ndarray:
    """Reprojectar imagen de tiles RAMMB (proyección ABI geoestacionaria)
    a una grilla lat/lon regular usando pyproj + scipy.

    El mapa geoestacionario tiene distorsión no-lineal fuerte en el eje y
    (el error en latitud llega a 23° con bounds afines). Esta función
    corrige eso remapeando cada pixel de salida a su pixel fuente correcto.

    Args:
        img:       Imagen de tiles (H, W, 3) uint8 en proyección GOES ABI.
        col_start: Columna inicial de los tiles en la imagen full-disk zoom-2.
        row_start: Fila inicial de los tiles en la imagen full-disk zoom-2.
        out_bounds: Bounds geográficos de salida {lat_min, lat_max, lon_min, lon_max}.
                    Default: CHILE_REPROJECTED_BOUNDS.
        out_size:  (height, width) de la imagen de salida.
                    Default: REPROJECT_SIZE.
        sat_lon:   Longitud del satélite en grados. GOES-19 (GOES-East
                   operacional desde Apr 2025) está en -75.0°. El valor
                   viejo -75.2 era de GOES-16 y producía offset de ~17 km
                   al sur de Chile. Validado contra L1b oficial NOAA y
                   tests/test_geo.py.
        zoom:      Nivel de zoom RAMMB (2 para Chile).

    Returns:
        Array (out_h, out_w, 3) uint8 correctamente georeferenciado.
    """
    try:
        from pyproj import Proj
        from scipy.ndimage import map_coordinates
    except ImportError as e:
        logger.warning("reproject_to_latlon requiere pyproj y scipy: %s", e)
        return img

    if out_bounds is None:
        out_bounds = CHILE_REPROJECTED_BOUNDS
    if out_size is None:
        # Auto-calcular proporcional a los bounds y al zoom
        # zoom=2: 40 px/°, zoom=3: 60 px/°, zoom=4: 110 px/°
        # Valores elegidos para saturar la resolucion nativa del tile sin
        # interpolacion gratuita. Zoom 2 (~5.1 km/px en ecuador, ~3.7 en
        # Chile austral) permite hasta ~30 px/° fisico; 40 da margen para
        # que el plot a 820px de alto se vea nitido.
        ppd = {2: 40, 3: 60, 4: 110}.get(zoom, 40)
        lat_span = out_bounds["lat_max"] - out_bounds["lat_min"]
        lon_span = out_bounds["lon_max"] - out_bounds["lon_min"]
        out_size = (max(120, int(lat_span * ppd)), max(80, int(lon_span * ppd)))

    # Parámetros ABI para el nivel de zoom
    # tile_sz puede pasarse explicito (detectado del tile real) o inferirse del zoom.
    # cfac = (full_disk_pixels / 2) / ABI_max_scan_angle
    n_tiles          = 2 ** zoom
    if tile_sz is None:
        tile_sz      = get_tile_size(zoom)
    ABI_MAX_SCAN_ANGLE = _ABI_MAX_DEFAULT
    full_disk_px     = n_tiles * tile_sz
    center           = full_disk_px / 2.0
    cfac_z           = center / ABI_MAX_SCAN_ANGLE
    lfac_z           = cfac_z
    h_m              = _H_DEFAULT

    out_h, out_w = out_size
    lat_max = out_bounds["lat_max"]
    lat_min = out_bounds["lat_min"]
    lon_min = out_bounds["lon_min"]
    lon_max = out_bounds["lon_max"]

    # ── Grilla de salida en lat/lon ──────────────────────────────────────
    # lat decreciente (N→S), lon creciente (W→E)
    lats_out = np.linspace(lat_max, lat_min, out_h)
    lons_out = np.linspace(lon_min, lon_max, out_w)
    LON, LAT = np.meshgrid(lons_out, lats_out)

    # ── lat/lon → metros en proyección GEOS ─────────────────────────────
    p = Proj(proj="geos", lon_0=sat_lon, h=h_m, ellps="GRS80", sweep="x")
    x_m_flat, y_m_flat = p(LON.ravel(), LAT.ravel())
    x_m = np.asarray(x_m_flat, dtype=np.float64)
    y_m = np.asarray(y_m_flat, dtype=np.float64)

    # ── metros → scan angles → pixel en imagen full-disk ────────────────
    x_rad = x_m / h_m
    y_rad = y_m / h_m
    pix_col_full = center + x_rad * cfac_z
    pix_row_full = center - y_rad * lfac_z   # y positivo = Norte = filas pequeñas

    # ── pixel full-disk → pixel en imagen de tiles (coords locales) ──────
    src_col = pix_col_full - col_start
    src_row = pix_row_full - row_start

    img_h, img_w = img.shape[:2]

    # Puntos fuera del disco terrestre (pyproj devuelve ~1e30) o del tile
    valid = (
        np.isfinite(x_m) & np.isfinite(y_m) &
        (np.abs(x_m) < 1e10) &          # dentro del disco terrestre
        (src_col >= 0) & (src_col < img_w) &
        (src_row >= 0) & (src_row < img_h)
    )
    invalid = ~valid

    # ── Interpolar cada canal ────────────────────────────────────────────
    # El 0 de src_row y src_col es el BORDE del primer píxel; el índice 0 de
    # map_coordinates es su CENTRO. Sin restar 0,5 la imagen cae medio píxel al
    # noroeste (1 a 2 km en Ash y SO2, 2 a 4 km en el mapa nacional) y no calza con
    # los hot spots ni con el triángulo. `nearest`: el medio píxel del borde del
    # mosaico repite el borde en vez de mezclarse con negro; lo que queda fuera
    # lo borra `invalid`. tests/test_rammb_medio_pixel.py
    coords = np.array([src_row, src_col]) - 0.5   # shape (2, N)
    out_img = np.zeros((out_h, out_w, 3), dtype=np.uint8)

    for c in range(3):
        vals = map_coordinates(
            img[:, :, c].astype(np.float32),
            coords,
            order=1,
            mode="nearest",
            prefilter=False,
        )
        ch = vals.reshape(out_h, out_w)
        ch[invalid.reshape(out_h, out_w)] = 0
        out_img[:, :, c] = np.clip(ch, 0, 255).astype(np.uint8)

    return out_img


# ── Tile que no baja: trama, nunca negro ─────────────────────────────────
#
# QUÉ: el hueco de un tile que falta se pinta con una trama diagonal de dos
# grises. POR QUÉ: antes quedaba en negro y la imagen pasaba por buena; en Ash
# RGB el negro se lee como nube alta y fría, o sea que una descarga fallida se
# veía como un estado de la atmósfera. Ninguna receta RGB dibuja franjas
# diagonales, así que la trama no se confunde con un dato.
_TRAMA_CLARO = (112, 112, 118)
_TRAMA_OSCURO = (52, 52, 58)
_TRAMA_PASO_PX = 8


def _trama_sin_dato(alto: int, ancho: int) -> np.ndarray:
    """Bloque (alto, ancho, 3) con la trama diagonal de "sin dato"."""
    f, c = np.indices((alto, ancho))
    clara = ((f + c) // _TRAMA_PASO_PX) % 2 == 0
    return np.where(clara[..., None], np.uint8(_TRAMA_CLARO),
                    np.uint8(_TRAMA_OSCURO)).astype(np.uint8)


def fetch_stitched_frame(
    product: str,
    ts: str,
    zoom: int = 2,
    tile_rows: list[int] | None = None,
    tile_cols: list[int] | None = None,
    reproject: bool = False,
) -> np.ndarray | None:
    """Tiles unidos en una imagen; None si no bajó ninguno.

    El hueco de un tile que falta va con la trama de "sin dato". Quien necesite
    saber si faltó alguno usa `_coser_tiles` o `fetch_frame_detallado`.
    """
    return _coser_tiles(product, ts, zoom, tile_rows, tile_cols, reproject)[0]


def _coser_tiles(
    product: str,
    ts: str,
    zoom: int = 2,
    tile_rows: list[int] | None = None,
    tile_cols: list[int] | None = None,
    reproject: bool = False,
) -> tuple[np.ndarray | None, set[tuple[int, int]]]:
    """Descargar y unir tiles en una imagen compuesta.

    Args:
        product: ID del producto.
        ts: Timestamp (14 dígitos).
        zoom: Nivel de zoom (0-4).
        tile_rows: Lista de filas de tiles a incluir.
        tile_cols: Lista de columnas de tiles a incluir.
        reproject: Si True, reprojectar de geoestacionaria a lat/lon regular.

    Returns:
        (imagen, faltantes): array (H, W, 3) uint8, o None si fallan todos los
        tiles, y el conjunto de (fila, columna) que no bajaron.
    """
    if tile_rows is None:
        tile_rows = CHILE_TILES_Z2["rows"]
    if tile_cols is None:
        tile_cols = CHILE_TILES_Z2["cols"]

    n_rows = len(tile_rows)
    n_cols = len(tile_cols)

    # Descargar tiles en paralelo PRIMERO (asi detectamos tile_sz real)
    coords = [(r, c) for r in tile_rows for c in tile_cols]
    tiles: dict[tuple, np.ndarray] = {}

    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = {
            ex.submit(fetch_tile, product, ts, zoom, r, c): (r, c)
            for r, c in coords
        }
        for fut in as_completed(futures):
            r, c = futures[fut]
            arr = fut.result()
            if arr is not None:
                tiles[(r, c)] = arr

    faltantes = set(coords) - set(tiles)
    if not tiles:
        return None, faltantes

    # Detectar tile_sz real del primer tile descargado (RAMMB puede devolver
    # 512 o 678 dependiendo del producto/zoom — no hardcodear).
    sample = next(iter(tiles.values()))
    tile_sz = int(sample.shape[0])

    h = n_rows * tile_sz
    w = n_cols * tile_sz
    canvas = np.zeros((h, w, 3), dtype=np.uint8)

    # Ubicar tiles en el canvas (con safety si algun tile tiene tamano distinto)
    for i, r in enumerate(tile_rows):
        for j, c in enumerate(tile_cols):
            if (r, c) in tiles:
                arr = tiles[(r, c)]
                th, tw = arr.shape[:2]
                y0 = i * tile_sz
                x0 = j * tile_sz
                ch = min(th, tile_sz)
                cw = min(tw, tile_sz)
                canvas[y0:y0 + ch, x0:x0 + cw] = arr[:ch, :cw]
            else:
                y0, x0 = i * tile_sz, j * tile_sz
                canvas[y0:y0 + tile_sz, x0:x0 + tile_sz] = _trama_sin_dato(
                    tile_sz, tile_sz)

    if reproject:
        col_start = min(tile_cols) * tile_sz
        row_start = min(tile_rows) * tile_sz
        canvas = reproject_to_latlon(
            canvas, col_start=col_start, row_start=row_start,
            zoom=zoom, tile_sz=tile_sz,
        )

    return canvas, faltantes


def fetch_frame_for_bounds(
    product: str,
    ts: str,
    bounds: dict,
    zoom: int = ZOOM_ZONE,
    sat_lon: float = _SAT_LON_DEFAULT,
) -> np.ndarray | None:
    """Descargar y reprojectar el frame para un área geográfica específica.

    Calcula automáticamente qué tiles cubren los bounds, los descarga,
    los cose y reprojecta a lat/lon regular.

    Args:
        product: ID del producto RAMMB.
        ts:      Timestamp 14-dígitos.
        bounds:  {lat_min, lat_max, lon_min, lon_max}.
        zoom:    Nivel de zoom (2=Chile, 3=zona, 4=volcán). Se topa al
                 máximo que RAMMB publica para el producto (`zoom_efectivo`):
                 pedir Ash a zoom 4 devolvía None (404) y dejaba vacíos los
                 loops y series que no tienen fallback propio.

    Returns:
        Array (H, W, 3) uint8 georeferenciado en los bounds dados, o None. Si
        faltó algún tile, su hueco lleva la trama de "sin dato".
    """
    return fetch_frame_detallado(product, ts, bounds, zoom, sat_lon)[0]


def fetch_frame_detallado(
    product: str,
    ts: str,
    bounds: dict,
    zoom: int = ZOOM_ZONE,
    sat_lon: float = _SAT_LON_DEFAULT,
) -> tuple[np.ndarray | None, float]:
    """Como `fetch_frame_for_bounds`, más la fracción del encuadre sin dato.

    Devuelve (img, sin_dato), con `sin_dato` entre 0 y 1: la parte de la imagen
    de salida que cae en tiles que no bajaron. Un tile que falta pero queda
    fuera del encuadre no cuenta.
    """
    zoom = zoom_efectivo(product, zoom)
    tile_rows, tile_cols = get_tiles_for_bounds(bounds, zoom, sat_lon)
    img, faltantes = _coser_tiles(product, ts, zoom=zoom,
                                  tile_rows=tile_rows, tile_cols=tile_cols)
    if img is None:
        return None, 1.0
    # Inferir tile_sz real a partir del canvas devuelto (tiles pudieron ser
    # 512 o 678 segun producto, no asumirlo por zoom).
    tile_sz   = int(img.shape[0] // len(tile_rows))
    col_start = min(tile_cols) * tile_sz
    row_start = min(tile_rows) * tile_sz
    geo = dict(col_start=col_start, row_start=row_start, out_bounds=bounds,
               sat_lon=sat_lon, zoom=zoom, tile_sz=tile_sz)
    sin_dato = 0.0
    if faltantes:
        # La máscara pasa por la MISMA reproyección que la imagen: contar tiles
        # no sirve, porque el encuadre puede tocar sólo el borde de uno.
        mascara = np.zeros_like(img)
        for r, c in faltantes:
            y0 = tile_rows.index(r) * tile_sz
            x0 = tile_cols.index(c) * tile_sz
            mascara[y0:y0 + tile_sz, x0:x0 + tile_sz] = 255
        sin_dato = float((reproject_to_latlon(mascara, **geo)[..., 0] > 127).mean())
    return reproject_to_latlon(img, **geo), sin_dato


def fetch_frame_robust(
    product: str,
    timestamps: list[str],
    bounds: dict,
    zoom_preferred: int = ZOOM_VOLCAN,
    zoom_fallback: int = ZOOM_ZONE,
    sat_lon: float = _SAT_LON_DEFAULT,
) -> tuple[np.ndarray | None, str | None, int]:
    """(img, ts_usado, zoom_usado) de `fetch_frame_robust_detallado`."""
    return fetch_frame_robust_detallado(product, timestamps, bounds,
                                        zoom_preferred, zoom_fallback,
                                        sat_lon)[:3]


def fetch_frame_robust_detallado(
    product: str,
    timestamps: list[str],
    bounds: dict,
    zoom_preferred: int = ZOOM_VOLCAN,
    zoom_fallback: int = ZOOM_ZONE,
    sat_lon: float = _SAT_LON_DEFAULT,
) -> tuple[np.ndarray | None, str | None, int, float]:
    """Fetch con fallback de timestamps Y de zoom.

    Esta funcion:
      1. Topa ambos zooms al máximo que RAMMB publica para el producto
         (`zoom_efectivo`). Ash y SO2 no existen a zoom 4: pedirlo era una
         cadena de 404 garantizada por panel y por tick, no un fallback.
      2. Prueba cada ts en `timestamps` con el zoom preferido y se queda con
         el primero COMPLETO: un scan al que le falta un tile cede el lugar al
         anterior entero, que el llamador ya rotula "scan previo".
      3. Si ninguno está completo, lo mismo con el zoom de fallback.
      4. Si no hay ninguno completo, devuelve el que tenga menos hueco, con la
         trama de "sin dato" donde falta.
      5. Si no hay nada, devuelve (None, None, 0, 1.0).

    Devuelve (img, ts_usado, zoom_usado, sin_dato). zoom_usado es el zoom REAL
    del frame (ya topado) y 0 si fallo todo; para saber si vino degradado usar
    `zoom_reducido(product, zoom_usado, zoom_pedido)`. sin_dato es la fracción
    del encuadre que no bajó (0 = completa).

    Cualquier llamador debe usar esta funcion (o `fetch_frame_robust`) en vez
    de fetch_frame_for_bounds cuando quiera robustez frente a fallas RAMMB. Los
    tiles quedan memorizados (ver `fetch_tile`), así que repetir la llamada en
    el tick siguiente con el mismo scan no sale a la red.
    """
    zooms = [zoom_efectivo(product, zoom_preferred)]
    if zoom_efectivo(product, zoom_fallback) not in zooms:
        zooms.append(zoom_efectivo(product, zoom_fallback))
    mejor: tuple = (None, None, 0, 1.0)
    for zoom in zooms:
        for ts in timestamps:
            try:
                img, sin_dato = fetch_frame_detallado(
                    product, ts, bounds, zoom=zoom, sat_lon=sat_lon)
            except Exception:
                logger.exception("frame %s %s z%d", product, ts, zoom)
                continue
            if img is None:
                continue
            if sin_dato == 0.0:
                return img, ts, zoom, 0.0
            if sin_dato < mejor[3]:
                mejor = (img, ts, zoom, sin_dato)
    return mejor


def fetch_animation_frames(
    product: str,
    n_frames: int = 12,
    zoom: int = 2,
    tile_rows: list[int] | None = None,
    tile_cols: list[int] | None = None,
    reproject: bool = False,
) -> list[dict]:
    """Descargar N frames para animación.

    Args:
        product: ID del producto.
        n_frames: Número de frames (12 = 2 horas).
        zoom: Nivel de zoom.
        tile_rows / tile_cols: Tiles a incluir.
        reproject: Si True, reprojectar cada frame a lat/lon regular.

    Returns:
        Lista de dicts con 'ts', 'label', 'image' (numpy array), 'bounds' y
        'tiles_faltantes' (0 = imagen completa).
        Ordenados de más antiguo a más reciente (orden correcto para animación).
    """
    if tile_rows is None:
        tile_rows = CHILE_TILES_Z2["rows"]
    if tile_cols is None:
        tile_cols = CHILE_TILES_Z2["cols"]

    timestamps = get_latest_timestamps(product, n=n_frames)
    if not timestamps:
        return []

    bounds = CHILE_REPROJECTED_BOUNDS if reproject else CHILE_TILE_BOUNDS

    # Descargar frames más recientes (timestamps[0] es el más nuevo)
    frames = []
    for ts in timestamps:
        img, faltantes = _coser_tiles(product, ts, zoom, tile_rows, tile_cols,
                                      reproject=reproject)
        if img is not None:
            yyyy, mm, dd = ts_to_parts(ts)
            hh, mi = ts[8:10], ts[10:12]
            label_suffix = " [georef]" if reproject else ""
            frames.append({
                "ts": ts,
                "label": f"{yyyy}-{mm}-{dd} {hh}:{mi} UTC{label_suffix}",
                "image": img,
                "bounds": bounds,
                "tiles_faltantes": len(faltantes),
            })

    # Invertir: del más antiguo al más reciente para animación correcta
    return list(reversed(frames))


# ── Bounds geográficas aproximadas del área cubierta ─────────────────────
# GOES-19 full disk zoom 2, tiles (2,1)+(2,2)+(3,1)+(3,2)
# Estos valores aproximan el área cubierta por los tiles de Chile
CHILE_TILE_BOUNDS = {
    "lat_min": -60.0,
    "lat_max": -10.0,
    "lon_min": -85.0,
    "lon_max": -50.0,
}

# Bounds geográficos reales para la vista Chile reprojectada
# Tiles col=[1,2] zoom=2 cubren aprox. -79.5°W a -70.9°W (con cfac correcto)
# Se usa un margen pequeño para evitar bordes negros
CHILE_REPROJECTED_BOUNDS = {
    "lat_min": -57.0,
    "lat_max": -14.0,
    "lon_min": -79.0,
    "lon_max": -64.0,
}

# Tamaño de salida de la imagen reprojectada (height, width)
# Proporcional a bounds: lat 43° × lon 15° ≈ ratio 2.87:1
REPROJECT_SIZE = (860, 300)
