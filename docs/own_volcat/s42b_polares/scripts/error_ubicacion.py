"""Error de ubicación del mosaico: corre tramos de costa (OpenStreetMap) y lagos (Natural Earth 10m) sobre la imagen diurna de
METimage 10,7 um hasta calzar mejor, y da el corrimiento en km.

De día y en verano el agua es más fría que la tierra (índice de paleta más alto) y la nube más fría que ambas. Se deja fuera la nube:
se usan sólo píxeles "agua" (a 4 índices o menos de la moda del agua) y "tierra" (al menos 6 más tibios), en una franja de 8 px
a cada lado de la orilla.
Se acepta un calce sólo si: 60 % de los píxeles válidos; acierto agua/tierra de 0,85 o más; máximo fuera del borde de la búsqueda; y
el acierto cae 0,05 o más a 4 px del máximo en las cuatro direcciones. Un tramo de costa recta no fija el corrimiento a lo largo.
Uso: python -W ignore error_ubicacion.py CARPETA"""
import sys, glob, re, json, pickle
sys.path.insert(0, __file__.replace("\\", "/").rsplit("/", 1)[0])
import numpy as np
from PIL import Image, ImageDraw
from geo import a_pixel, local
D = sys.argv[1]; F = 4; B = 9
c = json.load(open(f"{D}/osm/costa.json", encoding="utf8"))["elements"]
from shapely.geometry import LineString
from shapely.ops import linemerge
m = linemerge([LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in c if len(e["geometry"]) > 1])
G = sorted(m.geoms, key=lambda q: -q.length); xy = np.array(G[0].coords)
if xy[0, 1] > xy[-1, 1]: xy = xy[::-1]
MAR = [np.r_[xy, [(-75.5, xy[-1, 1]), (-75.5, xy[0, 1])]]]; ISLAS = [np.array(q.coords) for q in G[1:] if q.is_ring and q.length > .1]
R0 = pickle.load(open(f"{D}/rasgos.pkl", "rb"))
LAGOS = {k: np.array(max(getattr(v, "geoms", [v]), key=lambda q: q.area).exterior.coords) for k, v in R0.items() if k.startswith("Lago")}
V = {f"Costa {a:.1f}": (xy[(xy[:, 1] > a-.25) & (xy[:, 1] < a+.25)], MAR, ISLAS) for a in np.arange(-38.2, -34.6, .3)}
V |= {k: (v, [v], []) for k, v in LAGOS.items()}
def raster(ag, tie, x0, y0, w, h):
    im = Image.new("L", (w*F, h*F)); d = ImageDraw.Draw(im)
    for L_, col in ((ag, 255), (tie, 0)):
        for q in L_:
            x, y = a_pixel(*q.T); d.polygon([((i-x0)*F, (j-y0)*F) for i, j in zip(x, y)], fill=col)
    return np.array(im).reshape(h, F, w, F).mean((1, 3))/255
from scipy.ndimage import binary_dilation
def cerca(R, k=8):      # franja de 8 px a cada lado de la orilla: lejos de ella el agua y la tierra cambian de temperatura por otras causas
    b = R > .5; return binary_dilation(b, iterations=k) & binary_dilation(~b, iterations=k)
Rs = {}
for n, (q, ag, tie) in V.items():
    x, y = a_pixel(*q.T); mg = B+5
    x0, x1, y0, y1 = int(max(x.min()-mg, 12000)), int(min(x.max()+mg+1, 14000)), int(max(y.min()-mg, 11000)), int(min(y.max()+mg+1, 12000))
    if min(x1-x0, y1-y0) > 2*B+12: Rs[n] = (raster(ag, tie, x0, y0, x1-x0, y1-y0), x0, x1, y0, y1, q[:, 1].mean(), q[:, 0].mean())
res = []
for t in sorted({re.search(r"vii37__(\d{14})__04__011", f).group(1) for f in glob.glob(f"{D}/slider/*vii37__*__04__011_01[23].png")}):
    if not 140000 < int(t[8:]) < 155900 or t == "20261213155459": continue       # ese sello repite la pasada del anterior
    I = np.hstack([np.array(Image.open(glob.glob(f"{D}/slider/*vii37__{t}__04__011_{c:03d}.png")[0])) for c in (12, 13)]).astype(int)
    for n, (R, x0, x1, y0, y1, la, lo) in Rs.items():
        W = I[y0-11000:y1-11000, x0-12000:x1-12000]; w_ = W[R > .95]
        if not len(w_): continue
        moda = np.bincount(w_).argmax(); agua = abs(W-moda) <= 4; tierra = W <= moda-6
        nuc = (slice(B, -B),)*2; h, w = W[nuc].shape
        franja = cerca(R)[nuc]
        P = np.lib.stride_tricks.sliding_window_view(R, (h, w))[::-1, ::-1]
        a, ti = agua[nuc] & franja, tierra[nuc] & franja; val = a | ti
        if val.sum() < .6*franja.sum() or min(a.sum(), ti.sum()) < 60: continue
        s = np.where(a, P, np.where(ti, 1-P, 0)).sum((2, 3))/val.sum()
        i, j = np.unravel_index(s.argmax(), s.shape)
        if s[i, j] < .85 or min(i, j) < 4 or max(i, j) > 2*B-4: continue
        cae = s[i, j]-max(s[i-4, j], s[i+4, j], s[i, j-4], s[i, j+4])
        sub = lambda u, v_, z: .5*(u-z)/(u-2*v_+z)
        dx = j-B+sub(s[i, j-1], s[i, j], s[i, j+1]); dy = i-B+sub(s[i-1, j], s[i, j], s[i+1, j])
        e, no = local(la, lo) @ [dx, dy]; ok = cae >= .05
        res.append([n, t[:8], round(float(s[i, j]), 3), round(float(cae), 3), round(e, 2), round(no, 2), round(float(np.hypot(e, no)), 2), bool(ok)]); print(*res[-1], sep=" | ")
ok = [r for r in res if r[-1]]
print("aceptados", len(ok), "rasgos", len({r[0] for r in ok}), "fechas", len({r[1] for r in ok}))
if ok:
    A = np.array([[r[4], r[5], r[6]] for r in ok]); print("mediana E, N, distancia km", np.median(A, 0).round(2), "p90", np.percentile(A[:, 2], 90).round(2), "max", A[:, 2].max())
json.dump(res, open(f"{D}/error_ubicacion.json", "w", encoding="utf8"), ensure_ascii=False)
