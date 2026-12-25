"""Comprueba la hora de la pasada con el movimiento de las nubes: compara el mosaico METimage 10,7 um con cuadros de GOES-19 C13
(10,3 um) de horas sucesivas, SOLO sobre el mar frente a Chile (lat -40 a -34, lon -82 a -75), lejos de Chillán.
Uso: python hora_con_goes.py CARPETA SELLO HORA_TLE(YYYYmmddHHMMSS)"""
import sys, glob, re
sys.path.insert(0, __file__.replace("\\", "/").rsplit("/", 1)[0])
import numpy as np, s3fs, h5py
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import map_coordinates, gaussian_filter, shift
from geo import a_pixel
D, sello, tle = sys.argv[1], sys.argv[2], datetime.strptime(sys.argv[3], "%Y%m%d%H%M%S")
lat = np.arange(-34, -40, -.02); lon = np.arange(-82, -75, .025); LO, LA = np.meshgrid(lon, lat)
px, py = a_pixel(LO, LA)
M = np.full(LO.shape, np.nan)
for c in range(12, 15):
    f = glob.glob(f"{D}/slider/*vii37__{sello}__04__011_{c:03d}.png")
    if f:
        a = np.array(Image.open(f[0])).astype(float); m = (px//1000 == c) & (py//1000 == 11)
        M[m] = map_coordinates(a, [py[m]-11000-.5, px[m]-c*1000-.5], order=1, mode="nearest")
print("cobertura del recuadro: %.0f%%" % (100*np.isfinite(M).mean()))
fs3 = s3fs.S3FileSystem(anon=True, config_kwargs=dict(connect_timeout=8, read_timeout=25, retries=dict(max_attempts=4)))
H = "+proj=geos +h=35786023 +lon_0=-75 +sweep=x +a=6378137 +b=6356752.31414"
gx, gy = Transformer.from_crs("EPSG:4326", H, always_xy=True).transform(LO, LA); gx = gx/35786023; gy = gy/35786023
def lee(t):
    k = [x for x in fs3.ls(f"noaa-goes19/ABI-L1b-RadF/{t:%Y/%j/%H}") if f"C13_G19_s{t:%Y%j%H%M}" in x]
    if not k: return t, None
    with fs3.open(k[0], block_size=2**18) as fh, h5py.File(fh) as h:
        x, y = h["x"], h["y"]
        ix = (gx-x.attrs["add_offset"][0])/x.attrs["scale_factor"][0]; iy = (gy-y.attrs["add_offset"][0])/y.attrs["scale_factor"][0]
        i0, i1, j0, j1 = int(iy.min())-3, int(iy.max())+4, int(ix.min())-3, int(ix.max())+4
        r = h["Rad"][i0:i1, j0:j1]*h["Rad"].attrs["scale_factor"][0]+h["Rad"].attrs["add_offset"][0]
        fk1, fk2, b1, b2 = [float(h[q][()]) for q in ("planck_fk1", "planck_fk2", "planck_bc1", "planck_bc2")]
    bt = (fk2/np.log(fk1/r+1)-b1)/b2
    return t, map_coordinates(bt, [iy-i0, ix-j0], order=1)
b = tle.replace(minute=tle.minute//10*10, second=0)
T = [b+timedelta(minutes=10*i) for i in range(-3, 5)]
with ThreadPoolExecutor(8) as ex: R = list(ex.map(lee, T))
def pasaalto(a): return gaussian_filter(a, 1.5)-gaussian_filter(a, 12)
ok = np.isfinite(M); A = -pasaalto(np.where(ok, M, np.nanmedian(M)))
from scipy.ndimage import binary_erosion
ok = binary_erosion(ok, iterations=20)
xs, ys, base = [], [], []
for t, G in R:
    if G is None: print(t, "sin archivo"); continue
    B = pasaalto(G); best = max((np.corrcoef(A[ok], shift(B, (i, j), order=0)[ok])[0, 1], i, j) for i in range(-4, 5) for j in range(-4, 5))
    c0 = np.corrcoef(A[ok], B[ok])[0, 1]; xs.append((t-b).total_seconds()/60+8); ys.append(c0); base.append(best[0])  # GOES barre de norte a sur: la latitud -37 se ve unos 8 min despues del inicio (fraccion 0,81 del disco)
    print(f"{t:%H:%M} r={c0:.3f}  r con mejor corrimiento={best[0]:.3f} en ({-best[1]*2.2:+.0f} km N, {best[2]*2.2:+.0f} km E)")
i = int(np.argmax(ys)); 
if 0 < i < len(ys)-1:
    y0, y1, y2 = ys[i-1:i+2]; d = .5*(y0-y2)/(y0-2*y1+y2)
    print("maximo:", (b+timedelta(minutes=xs[i]+10*d)).strftime("%H:%M"), " TLE:", tle.strftime("%H:%M:%S"))
