r"""S39 control positivo: lectura de un recuadro ABI alrededor de cualquier volcán, en GOES-16 o GOES-19.

Por qué: el detector del dashboard (BTD 11 menos 12 µm < -1 K más la prueba tri-espectral con 8,4 µm) nunca se probó
contra erupciones grandes con verdad independiente. Para fechas anteriores a abril de 2025 GOES-East era GOES-16, con
el mismo instrumento ABI y la misma posición (75,2° O), así que el mismo código sirve para los dos buckets.

Se lee sólo el recuadro de píxeles del volcán (h5py sobre s3fs, como h23_bajar.py), nunca el disco completo.
La proyección se toma de cada archivo (x, y y goes_imager_projection), no de constantes del repo.
"""
import os
import time

import numpy as np

TRABAJO = os.environ.get("CP_DIR", r"D:\goes_notas\s39\control_positivo")
BANDAS = (11, 14, 15)          # 8,4 / 11,2 / 12,3 µm: las tres que usa detect_ash_enhanced
RADIO_KM = 110.0               # recuadro alrededor de la cumbre: la medida usa 100 km (ahorro de disco, D: compartido)
PISO_GB = 6.5
TOPE_MB = 1024                 # tope de la carpeta de trabajo: varias sesiones comparten D:
_fs = None


def fs():
    global _fs
    if _fs is None:
        import s3fs
        _fs = s3fs.S3FileSystem(anon=True)
    return _fs


def satelite(dt):
    """GOES-19 es GOES-East desde el 07-04-2025 (CLAUDE.md); antes, GOES-16."""
    from datetime import datetime
    return 19 if dt >= datetime(2025, 4, 7) else 16


def listar(dt, banda):
    """Archivos RadF de la hora de dt para una banda: [(inicio_scan, key)]."""
    from datetime import datetime
    sat = satelite(dt)
    p = f"noaa-goes{sat}/ABI-L1b-RadF/{dt:%Y}/{dt.timetuple().tm_yday:03d}/{dt:%H}/"
    for i in range(4):
        try:
            ks = fs().ls(p)
            break
        except FileNotFoundError:
            return []
        except Exception:  # noqa: BLE001
            time.sleep(2 * (i + 1))
    else:
        return []
    out = []
    for k in ks:
        n = os.path.basename(k)
        if f"C{banda:02d}_" not in n:
            continue
        s = n.split("_s")[1][:13]                      # AAAADDDHHMMSS
        t = datetime.strptime(s[:11], "%Y%j%H%M") .replace(second=int(s[11:13]))
        out.append((t, k))
    return sorted(out)


def latlon_a_xy(lat, lon, pr):
    """Inversa de la proyección fija del ABI (GOES-R PUG vol. 3, §4.2.8.1). pr = atributos de goes_imager_projection."""
    req, rpol = pr["semi_major_axis"], pr["semi_minor_axis"]
    H = pr["perspective_point_height"] + req
    lon0 = np.radians(pr["longitude_of_projection_origin"])
    la, lo = np.radians(lat), np.radians(lon)
    e2 = (req ** 2 - rpol ** 2) / req ** 2
    phic = np.arctan((rpol ** 2 / req ** 2) * np.tan(la))
    rc = rpol / np.sqrt(1 - e2 * np.cos(phic) ** 2)
    sx = H - rc * np.cos(phic) * np.cos(lo - lon0)
    sy = -rc * np.cos(phic) * np.sin(lo - lon0)
    sz = rc * np.sin(phic)
    y = np.arctan(sz / sx)
    x = np.arcsin(-sy / np.sqrt(sx ** 2 + sy ** 2 + sz ** 2))
    return x, y


def xy_a_latlon(x, y, pr):
    """Directa de la proyección fija del ABI (GOES-R PUG vol. 3, §4.2.8.1). Fuera del disco da NaN."""
    req, rpol = pr["semi_major_axis"], pr["semi_minor_axis"]
    H = pr["perspective_point_height"] + req
    lon0 = np.radians(pr["longitude_of_projection_origin"])
    X, Y = np.meshgrid(x, y)
    a = np.sin(X) ** 2 + np.cos(X) ** 2 * (np.cos(Y) ** 2 + (req ** 2 / rpol ** 2) * np.sin(Y) ** 2)
    b = -2 * H * np.cos(X) * np.cos(Y)
    c = H ** 2 - req ** 2
    with np.errstate(invalid="ignore"):
        rs = (-b - np.sqrt(b ** 2 - 4 * a * c)) / (2 * a)
        sx = rs * np.cos(X) * np.cos(Y)
        sy = -rs * np.sin(X)
        sz = rs * np.cos(X) * np.sin(Y)
        lat = np.degrees(np.arctan((req ** 2 / rpol ** 2) * sz / np.sqrt((H - sx) ** 2 + sy ** 2)))
        lon = np.degrees(lon0 - np.arctan(sy / (H - sx)))
    return lat, lon


def ventana(key, lat, lon, radio_km=RADIO_KM):
    """Índices del recuadro que cubre radio_km alrededor de (lat, lon), y su lat/lon por píxel."""
    import h5py
    with fs().open(key, "rb", block_size=2**18, cache_type="readahead") as fo, h5py.File(fo, "r") as f:
        pr = {k: float(np.ravel(v)[0]) for k, v in f["goes_imager_projection"].attrs.items()
              if k in ("semi_major_axis", "semi_minor_axis", "perspective_point_height", "longitude_of_projection_origin")}
        def eje(n):
            v = f[n]
            return v[()].astype("float64") * v.attrs["scale_factor"][0] + v.attrs["add_offset"][0]
        xs, ys = eje("x"), eje("y")
    dlat = radio_km / 111.0
    dlon = radio_km / (111.0 * np.cos(np.radians(lat)))
    las = np.array([lat - dlat, lat - dlat, lat + dlat, lat + dlat, lat])
    los = np.array([lon - dlon, lon + dlon, lon - dlon, lon + dlon, lon])
    x, y = latlon_a_xy(las, los, pr)
    ix = np.searchsorted(xs, x)                       # x crece
    iy = np.searchsorted(-ys, -y)                     # y decrece con la fila
    x0, x1 = int(max(ix.min() - 2, 0)), int(min(ix.max() + 3, len(xs)))
    y0, y1 = int(max(iy.min() - 2, 0)), int(min(iy.max() + 3, len(ys)))
    la, lo = xy_a_latlon(xs[x0:x1], ys[y0:y1], pr)
    return dict(y0=y0, y1=y1, x0=x0, x1=x1, proy=pr), la.astype("float32"), lo.astype("float32")


def leer_bt(key, W):
    """Temperatura de brillo del recuadro (K), con los coeficientes de Planck del propio archivo (CLAUDE.md)."""
    import h5py
    err = None
    for i in range(4):
        try:
            with fs().open(key, "rb", block_size=2**18, cache_type="readahead") as fo, h5py.File(fo, "r") as f:
                r = f["Rad"]
                raw = r[W["y0"]:W["y1"], W["x0"]:W["x1"]].astype("float64")
                rad = raw * r.attrs["scale_factor"][0] + r.attrs["add_offset"][0]
                rad[raw == r.attrs["_FillValue"][0]] = np.nan
                fk1, fk2, bc1, bc2 = (float(np.ravel(f[n][()])[0])
                                      for n in ("planck_fk1", "planck_fk2", "planck_bc1", "planck_bc2"))
            with np.errstate(invalid="ignore", divide="ignore"):
                bt = (fk2 / np.log(fk1 / rad + 1) - bc1) / bc2
            return bt.astype("float32")
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"no se pudo leer {key}: {err}")


def dist_km(la, lo, la0, lo0):
    p1, p2 = np.radians(la0), np.radians(la)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lo - lo0) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))


def uso_mb():
    """Tamaño de la carpeta de trabajo en MB."""
    tot = 0
    for b, _, fs_ in os.walk(TRABAJO):
        for f in fs_:
            try:
                tot += os.path.getsize(os.path.join(b, f))
            except OSError:
                pass
    return tot / 2**20
