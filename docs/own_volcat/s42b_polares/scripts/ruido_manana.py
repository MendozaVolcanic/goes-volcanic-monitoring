"""Baja recortes HLS L30 (Landsat 8/9, B10 y B11 en temperatura de brillo, 14:30 UTC) sobre Chillán en primaveras sin actividad, para medir el ruido
entre días a la hora de METimage. Sin cuenta: Planetary Computer. Uso: python ruido_manana.py SALIDA AÑO [AÑO ...]"""
import sys, os, json, time, urllib.request, numpy as np, rasterio
from concurrent.futures import ThreadPoolExecutor
from rasterio.windows import from_bounds
from pyproj import Transformer
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); U = "https://planetarycomputer.microsoft.com/api/"
def pide(u, b=None):
    for k in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(b).encode() if b else None, headers={"Content-Type": "application/json"}), timeout=25))
        except Exception as e: err = e; time.sleep(1)
    raise err
def items(a):
    r = pide(U+"stac/v1/search", {"collections": ["hls2-l30"], "intersects": {"type": "Point", "coordinates": [-71.377, -36.863]}, "datetime": f"{a}-10-01T00:00:00Z/{a}-12-05T00:00:00Z", "limit": 100})["features"]
    return [f for f in r if "T19HBV" in f["id"] and {"B10", "B11", "Fmask"} <= set(f["assets"])]
tok = pide(U+"sas/v1/token/hls2-l30")["token"]
def una(f):
    p = f"{OUT}/{f['id']}.npz"
    if os.path.exists(p): return f["id"], "en disco"
    try:
        o = {}
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_TIMEOUT="20", GDAL_HTTP_MAX_RETRY="2"):
            for b in ("B10", "B11", "Fmask"):
                with rasterio.open(f["assets"][b]["href"]+"?"+tok) as s:
                    X, Y = Transformer.from_crs("EPSG:4326", s.crs, always_xy=True).transform(-71.377, -36.863); o[b] = s.read(1, window=from_bounds(X-9000, Y-9000, X+9000, Y+9000, s.transform))
        if (o["B10"] == -9999).mean() > .2: return f["id"], "vacía"
        np.savez_compressed(p, **o); return f["id"], "ok"
    except Exception as e: return f["id"], "FALLA "+type(e).__name__
F = [f for a in sys.argv[2:] for f in items(a)]; print(len(F), "escenas")
with ThreadPoolExecutor(4) as ex: R = list(ex.map(una, F))
print({k: sum(r[1].split()[0] == k for r in R) for k in {r[1].split()[0] for r in R}})
