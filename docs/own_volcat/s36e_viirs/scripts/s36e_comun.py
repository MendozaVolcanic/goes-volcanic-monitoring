r"""S36e: lector común de VIIRS (banda M, 750 m) recortado sobre Nevados de Chillán, Antuco y Longaví.

Investigación (docs/own_volcat), no producción: nada de esto entra al dashboard ni a src/.

Por qué así:
- Fuente: L1B de NASA (LAADS) en las tres plataformas, la misma colección para 2025 y 2026, para que la costumbre de
  2025 y el año 2026 salgan del mismo procesamiento. SNPP = VNP02MOD/VNP03MOD v2; NOAA-20 = VJ102MOD/VJ103MOD v2.1;
  NOAA-21 = VJ202MOD/VJ203MOD v2.1 (nombres y versiones verificados contra CMR el 06-12-2026). El archivo de NOAA en
  S3 (SDR por banda, sin credencial) sólo guarda desde el 04-09-2026, así que no sirve para 2025.
- Lectura parcial: los NetCDF de LAADS van en trozos de 16 filas (un barrido) por 3.200 columnas, comprimidos. Con
  pedidos HTTP por rango se leen sólo los barridos que cubren los tres volcanes (unos 25 de 202), no los 240 MB del
  gránulo. El token de Earthdata (~/.earthdata_token) se usa sólo para obtener la URL firmada; nunca se imprime.
- Temperatura de brillo de M15 y M16 con la tabla `M15_brightness_temperature_lut` / `M16_...` que trae el propio
  archivo (índice = cuenta entera), sin constantes de Planck propias.
- Reflectancia de M05 y M10 tal como viene en el archivo (scale_factor del archivo, sin corregir por coseno solar),
  sólo para la compuerta de nubes del anillo lejano.

Datos pesados: D:\goes_notas\s36\s36e (recortes .npz por pasada).
"""
import math
import os
from datetime import datetime

import fsspec
import h5py
import numpy as np
import requests

TRABAJO = os.environ.get("S36E_TRABAJO", r"D:\goes_notas\s36\s36e")   # criterio §1.3; otro disco sólo si D: está bajo el piso
CROP = os.path.join(TRABAJO, "crop")
CMR = "https://cmr.earthdata.nasa.gov/search/granules.json"

# cráter: el de S20b/H29 (s20b_comun.CRATER); cumbres de control: las de S27a/S35e
VOLCANES = {
    "chillan": (-36.863, -71.377),
    "antuco": (-37.41, -71.35),
    "longavi": (-36.19, -71.16),
}
LAT_MIN, LAT_MAX = -37.85, -35.75   # tres volcanes más 40 km de radio, con margen
LON_MIN, LON_MAX = -72.05, -70.45

PLATAFORMAS = {
    "SNPP": ("VNP02MOD", "VNP03MOD", ["2"]),
    "N20": ("VJ102MOD", "VJ103MOD", ["2.1"]),
    "N21": ("VJ202MOD", "VJ203MOD", ["2.1"]),
}
GEO = ["latitude", "longitude", "height", "sensor_zenith", "sensor_azimuth", "solar_zenith"]
L1B_DIA = ["M05", "M10", "M15", "M16"]

_S = None


def sesion():
    global _S
    if _S is None:
        tok = open(os.path.expanduser("~/.earthdata_token")).read().strip()
        _S = requests.Session()
        _S.headers["Authorization"] = "Bearer " + tok
    return _S


def firmar(url):
    """URL firmada (CloudFront) para leer por rango sin volver a autenticar."""
    s = sesion()
    for _ in range(6):
        r = s.get(url, headers={"Range": "bytes=0-0"}, allow_redirects=False, timeout=90)
        if r.status_code in (301, 302, 303, 307, 308):
            url = r.headers["Location"]
            continue
        if r.status_code in (200, 206):
            return url
        raise RuntimeError(f"HTTP {r.status_code} al firmar")
    return url


def _cmr(short, ver, t0, t1, bbox):
    out, page = [], 1
    while True:
        p = {"short_name": short, "version": ver, "temporal": f"{t0:%Y-%m-%dT%H:%M:%SZ},{t1:%Y-%m-%dT%H:%M:%SZ}",
             "bounding_box": bbox, "page_size": 2000, "page_num": page}
        e = requests.get(CMR, params=p, timeout=120).json()["feed"]["entry"]
        out += e
        if len(e) < 2000:
            return out
        page += 1


def pasadas(plat, t0, t1, punto=VOLCANES["chillan"]):
    """Gránulos de 6 min de una plataforma que contienen el punto, con sus URL de L1B y geolocalización pareadas."""
    l1, geo, vers = PLATAFORMAS[plat]
    bbox = f"{punto[1]},{punto[0]},{punto[1]},{punto[0]}"
    res = []
    for ver in vers:
        a = {x["time_start"]: x for x in _cmr(l1, ver, t0, t1, bbox)}
        b = {x["time_start"]: x for x in _cmr(geo, ver, t0, t1, bbox)}
        for ts in sorted(set(a) & set(b)):
            def url(x):
                return [l["href"] for l in x["links"] if l["href"].startswith("https") and l["href"].endswith(".nc")][0]
            res.append({"plat": plat, "t": ts, "dn": a[ts].get("day_night_flag"), "l1b": url(a[ts]), "geo": url(b[ts])})
        if res:
            break
    return res


def _abrir(url):
    fs = fsspec.filesystem("http")
    f = fs.open(firmar(url), "rb", block_size=2 ** 18, cache_type="blockcache")
    return f, h5py.File(f, "r")


def _escalar(d, raw):
    a = d.attrs
    x = raw.astype(np.float64)
    bad = np.zeros(raw.shape, bool)
    if "_FillValue" in a:
        bad |= raw == a["_FillValue"][0]
    if "flag_values" in a:
        bad |= np.isin(raw, a["flag_values"])
    if "valid_max" in a:
        bad |= raw > a["valid_max"][0]
    x = x * float(a.get("scale_factor", [1.0])[0]) + float(a.get("add_offset", [0.0])[0])
    x[bad] = np.nan
    return x


def _dist_km(lat, lon, la0, lo0):
    dy = (lat - la0) * 111.2
    dx = (lon - lo0) * 111.2 * math.cos(math.radians(la0))
    return np.hypot(dx, dy)


def fila_del_punto(h, la0, lo0):
    """Fila (barrido) y columna del píxel más cercano al punto, por regula falsi sobre la latitud a lo largo del
    paso (la latitud en la columna más cercana es monótona en la fila dentro de un gránulo)."""
    lat, lon = h["geolocation_data/latitude"], h["geolocation_data/longitude"]
    nfil = lat.shape[0]

    def g(k):
        r0 = 16 * k
        la, lo = lat[r0:r0 + 16, :], lon[r0:r0 + 16, :]
        la = np.where(la < -900, np.nan, la)
        d = _dist_km(la, lo, la0, lo0)
        if not np.isfinite(d).any():
            return np.nan, None
        i, j = np.unravel_index(np.nanargmin(d), d.shape)
        return float(la[8, j] - la0) if np.isfinite(la[8, j]) else float(la[i, j] - la0), (r0 + i, j, float(d[i, j]))

    nk = nfil // 16
    ka, kb = 0, nk - 1
    ga, ia = g(ka)
    gb, ib = g(kb)
    mejor = min([x for x in (ia, ib) if x], key=lambda x: x[2])
    for _ in range(12):
        if not (np.isfinite(ga) and np.isfinite(gb)) or ga * gb > 0:
            break
        km = int(round(ka - ga * (kb - ka) / (gb - ga)))
        km = min(max(km, ka + 1), kb - 1) if kb - ka > 1 else ka
        gm, im = g(km)
        if im and im[2] < mejor[2]:
            mejor = im
        if mejor[2] < 1.0 or kb - ka <= 1:
            break
        if gm * ga < 0:
            kb, gb = km, gm
        else:
            ka, ga = km, gm
    return mejor


def leer_pasada(p, bandas=L1B_DIA, margen_filas=None, solo_geo=False, vza_max=None):
    """Recorte de una pasada: filas que cubren LAT_MIN..LAT_MAX alrededor de Chillán, columnas con lon en
    LON_MIN..LON_MAX. Devuelve dict de arrays (2D) o None si el punto no cae en el gránulo."""
    la0, lo0 = VOLCANES["chillan"]
    f, h = _abrir(p["geo"])
    try:
        r, c, dmin = fila_del_punto(h, la0, lo0)
        if dmin > 2.0:
            return None
        lat = h["geolocation_data/latitude"]
        nfil, ncol = lat.shape
        mf = margen_filas or 200
        r0 = max(0, (r - mf) // 16 * 16)
        r1 = min(nfil, ((r + mf) // 16 + 1) * 16)
        la = _escalar(lat, lat[r0:r1, :])
        lo = _escalar(h["geolocation_data/longitude"], h["geolocation_data/longitude"][r0:r1, :])
        dentro = (la >= LAT_MIN) & (la <= LAT_MAX) & (lo >= LON_MIN) & (lo <= LON_MAX)
        filas = np.where(dentro.any(1))[0]
        cols = np.where(dentro.any(0))[0]
        if len(filas) == 0:
            return None
        a, b = filas[0], filas[-1] + 1
        j0, j1 = cols[0], cols[-1] + 1
        out = {"lat": la[a:b, j0:j1].astype(np.float32), "lon": lo[a:b, j0:j1].astype(np.float32)}
        for n in GEO[2:]:
            d = h["geolocation_data/" + n]
            out[n] = _escalar(d, d[r0 + a:r0 + b, j0:j1]).astype(np.float32)
        out["fila0"], out["col0"], out["fila_crater"], out["col_crater"] = r0 + a, j0, r, c
        out["toca_borde"] = bool(a == 0 and r0 == 0 or r0 + b >= nfil)
    finally:
        h.close()
        f.close()
    out["vza_crater"] = float(out["sensor_zenith"][r - out["fila0"], c - j0])
    if solo_geo or (vza_max is not None and not out["vza_crater"] <= vza_max):
        out["lejos"] = bool(vza_max is not None and not out["vza_crater"] <= vza_max)
        return out
    f, h = _abrir(p["l1b"])
    try:
        for n in bandas:
            d = h["observation_data/" + n]
            raw = d[out["fila0"]:out["fila0"] + out["lat"].shape[0], j0:j1]
            if n in ("M12", "M13", "M14", "M15", "M16"):
                lut = h[f"observation_data/{n}_brightness_temperature_lut"][:]
                bad = (raw == d.attrs["_FillValue"][0]) | np.isin(raw, d.attrs["flag_values"]) | \
                    (raw > d.attrs["valid_max"][0])
                bt = lut[np.clip(raw, 0, len(lut) - 1).astype(np.int64)].astype(np.float64)
                bt[bad | (bt < 0)] = np.nan
                out["BT" + n[1:]] = bt.astype(np.float32)
            else:
                out["R" + n[1:]] = _escalar(d, raw).astype(np.float32)
    finally:
        h.close()
        f.close()
    return out


def nombre_crop(p):
    t = datetime.strptime(p["t"][:19], "%Y-%m-%dT%H:%M:%S")
    return os.path.join(CROP, f"{p['plat']}_{t:%Y%m%d_%H%M}.npz")


def pixel_km(o):
    """Separación entre centros de píxel en el cráter (km): a lo largo del barrido (columnas) y del paso (filas,
    entre barridos vecinos, 16 filas = 16 detectores)."""
    i = o["fila_crater"] - o["fila0"]
    j = o["col_crater"] - o["col0"]
    la, lo = o["lat"], o["lon"]
    i = min(max(i, 1), la.shape[0] - 2)
    j = min(max(j, 1), la.shape[1] - 2)
    sc = _dist_km(la[i, j + 1], lo[i, j + 1], la[i, j - 1], lo[i, j - 1]) / 2
    tr = _dist_km(la[i + 1, j], lo[i + 1, j], la[i - 1, j], lo[i - 1, j]) / 2
    return float(sc), float(tr)


# ---------- grilla por volcán (criterio §3) ----------
CELDA, RADIO, NMAX_DIST = 0.75, 40.0, 1.0      # km
N = int(round(2 * RADIO / CELDA))
EJE = (np.arange(N) - (N - 1) / 2) * CELDA
GX, GY = np.meshgrid(EJE, EJE)                 # x al E, y al N (km), centro = cumbre
CAMPOS_GRILLA = (("bt15", "BT15"), ("bt16", "BT16"), ("r5", "R05"), ("r10", "R10"), ("h", "height"),
                 ("vza", "sensor_zenith"), ("vaz", "sensor_azimuth"))
_TR = {}


def aeqd(volcan):
    from pyproj import Transformer
    if volcan not in _TR:
        la0, lo0 = VOLCANES[volcan]
        _TR[volcan] = Transformer.from_crs("EPSG:4326", f"+proj=aeqd +lat_0={la0} +lon_0={lo0} +ellps=WGS84 "
                                           f"+units=km", always_xy=True)
    return _TR[volcan]


def grillar(o, volcan):
    """Cada celda de 0,75 km toma el píxel válido (BT15 y BT16 finitas) más cercano a menos de 1,0 km."""
    from scipy.spatial import cKDTree
    lat, lon = o["lat"], o["lon"]
    ok = np.isfinite(o["BT15"]) & np.isfinite(o["BT16"]) & np.isfinite(lat) & np.isfinite(lon)
    if ok.sum() < 100:
        return None
    x, y = aeqd(volcan).transform(lon[ok], lat[ok])
    cerca = np.hypot(x, y) < RADIO + 3
    if cerca.sum() < 100:
        return None
    idx = np.flatnonzero(ok.ravel())[cerca]
    d, k = cKDTree(np.c_[x[cerca], y[cerca]]).query(np.c_[GX.ravel(), GY.ravel()], distance_upper_bound=NMAX_DIST)
    val = np.isfinite(d)
    src = idx[k[val]]
    g = {}
    for nombre, campo in CAMPOS_GRILLA:
        a = np.full(d.shape, np.nan, np.float32)
        a[val] = o[campo].ravel()[src]
        g[nombre] = a.reshape(N, N)
    return g


# Guardado compacto de la grilla (enteros de 16 bits, escala fija): el valor = entero * escala + base; -32768 = vacío.
# 0,01 K de paso en BT agrega unos 0,003 K de ruido de cuantización, muy por debajo del NEdT (0,07 K).
ESCALA = {"bt15": (0.01, 200.0), "bt16": (0.01, 200.0), "r5": (1e-4, 0.0), "r10": (1e-4, 0.0), "h": (1.0, 0.0),
          "vza": (0.01, 0.0), "vaz": (0.01, 0.0)}


def codificar(k, a):
    e, b = ESCALA[k]
    out = np.full(a.shape, -32768, np.int16)
    m = np.isfinite(a)
    out[m] = np.clip(np.round((a[m] - b) / e), -32767, 32767).astype(np.int16)
    return out


def decodificar(k, a):
    if a.dtype != np.int16:
        return a.astype(np.float32)
    e, b = ESCALA[k]
    out = a.astype(np.float32) * e + b
    out[a == -32768] = np.nan
    return out
