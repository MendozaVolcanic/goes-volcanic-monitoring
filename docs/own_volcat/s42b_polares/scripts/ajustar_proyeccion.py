"""Ajusta la proyección del mosaico a la capa de costas que publica SLIDER para el mismo sector (zoom 1, 2000 px).

La configuración de SLIDER no declara la proyección de este sector. Se prueban familias polares y se ajusta, por vecino
más cercano, escala, giro y centro contra Natural Earth 10m. Gana la familia con menor mediana de distancia.
"""
import sys, glob, json
import numpy as np, geopandas as gpd
from PIL import Image
from pyproj import Transformer
from scipy.spatial import cKDTree
from scipy.optimize import least_squares

D = sys.argv[1]
N = 2000
M = np.zeros((N, N), bool)
for r in range(2):
    for c in range(2):
        im = Image.open(glob.glob(f"{D}/slider/*maps*coastlines*__01__{r:03d}_{c:03d}.png")[0]).convert("RGBA")
        M[r*1000:(r+1)*1000, c*1000:(c+1)*1000] = np.array(im)[..., 3] > 0
yy, xx = np.nonzero(M)
P = np.c_[xx + .5, yy + .5] - N/2
rad = np.hypot(*P.T)
P = P[rad < 0.9*rad.max()]

g = gpd.read_file(f"zip://{D}/ne/ne_10m_coastline.zip")
ll = []
for geom in g.geometry:
    for q in getattr(geom, "geoms", [geom]):
        ll.append(np.array(q.segmentize(0.1).coords)[:, :2])
ll = np.vstack(ll); ll = ll[ll[:, 1] < -5]
ll = ll[np.random.default_rng(0).permutation(len(ll))[:20000]]

FAM = {"laea": "+proj=laea +lat_0=-90", "ortho": "+proj=ortho +lat_0=-90", "stere": "+proj=stere +lat_0=-90",
       "aeqd": "+proj=aeqd +lat_0=-90", "nsper_geo": "+proj=nsper +h=35786000 +lat_0=-90"}
T = cKDTree(P); res = {}
for k in sys.argv[2:]:
    s = FAM[k]
    x, y = Transformer.from_crs("EPSG:4326", s + " +lon_0=0 +ellps=WGS84", always_xy=True).transform(*ll.T)
    ok = np.isfinite(x) & np.isfinite(y); Q = np.c_[x, -y][ok] / 1e6
    best = None
    def tr(p, Q=Q):
        c, s_ = np.cos(p[1]), np.sin(p[1])
        return p[0]*(Q @ np.array([[c, s_], [-s_, c]])) + p[2:4]
    def resid(p, Q=Q):
        q = tr(p, Q); d = T.query(q)[0]
        return np.minimum(d[np.hypot(*q.T) < 0.88*1000], 40)
    for esc in np.linspace(60, 170, 23):
        for gi in np.radians(np.arange(0, 360, 10)):
            p = [esc, gi, 0, 0]; r = resid(p, Q[:1500])
            if len(r) > 200:
                m = np.mean(r)
                if best is None or m < best[0]: best = (m, p)
    p = np.array(best[1], float)
    from scipy.optimize import minimize
    for d0 in (5, 1, .2):
        f = minimize(lambda q: np.mean(np.minimum(resid(q), 10*max(d0, .3))), p, method="Nelder-Mead",
                     options=dict(initial_simplex=np.array([p]+[p+np.eye(4)[i]*[d0, d0/100, d0, d0][i] for i in range(4)]), maxiter=250))
        p = f.x
    r = resid(p)
    res[k] = dict(px_por_1000km_z1=p[0], giro_grados=float(np.degrees(p[1])), dx=p[2], dy=p[3], mediana_px=float(np.median(r)), p90_px=float(np.percentile(r, 90)))
    print(k, res[k], flush=True)
json.dump(res, open(f"{D}/ajuste_{k}.json", "w"), indent=1)
