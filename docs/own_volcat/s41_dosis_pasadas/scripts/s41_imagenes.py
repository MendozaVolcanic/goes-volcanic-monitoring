r"""S41 §1: catálogo de pasadas finas del 21-09 al 24-11-2026, filtro de cumbre visible e imágenes para leer contornos.
Sólo reflectancia y clasificación de escena: no lee GOES. Por qué: el rótulo y el contorno se fijan antes que el dato
que se quiere juzgar. No guarda bandas en D:, sólo las figuras (carpeta que se pasa por argumento) y el catálogo.
Uso: python -I -B s41_imagenes.py <carpeta_figuras> <desde> <hasta>  (AAAA-MM-DD; por tramos, para correr en paralelo)
"""
import json
import os
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "s20b_verdad_alta_res", "scripts"))
import rasterio  # noqa: E402
from rasterio.enums import Resampling  # noqa: E402
from rasterio.transform import from_origin  # noqa: E402
from rasterio.vrt import WarpedVRT  # noqa: E402
import s20b_comun as C  # noqa: E402
import s20b_preparar as P  # noqa: E402

RES = os.path.join(AQUI, "..", "resultados")
SALIDA, DESDE, HASTA = sys.argv[1:4]
assert "2026-09-21" <= DESDE <= HASTA <= "2026-11-24"      # criterio §1
RNG = f"{DESDE}T00:00:00Z/{HASTA}T23:59:59Z"
D = C.hav(C.GLAT, C.GLON, *C.CRATER)


def catalogo():
    pt = {"type": "Point", "coordinates": [C.CRATER[1], C.CRATER[0]]}
    a = C.stac_post(P.E84, {"collections": ["sentinel-2-l2a"], "intersects": pt, "datetime": RNG, "limit": 200})["features"]
    a += C.stac_post(P.PC, {"collections": ["landsat-c2-l2"], "intersects": pt, "datetime": RNG, "limit": 200,
                            "query": {"platform": {"in": ["landsat-8", "landsat-9"]}}})["features"]
    por = {}
    for it in a:
        p = it["properties"]
        if not 13 <= int(p["datetime"][11:13]) < 16:
            continue
        por.setdefault((p["platform"].lower(), p["datetime"][:10]), []).append(it)
    # una por satélite y día: Landsat trae dos filas y Sentinel-2 dos procesamientos; se prefiere la de mayor nombre
    return sorted((v for v in por.values()), key=lambda v: v[0]["properties"]["datetime"])


def rgb(hrefs, medio, res):
    n = int(2 * medio / res)
    tr = from_origin(C.CX - medio, C.CY + medio, res, res)
    capas = []
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="4", GDAL_HTTP_TIMEOUT="60"):
        for h, idx in hrefs:
            with rasterio.open(h) as ds, WarpedVRT(ds, crs=C.CRS, transform=tr, width=n, height=n,
                                                   resampling=Resampling.bilinear) as v:
                capas.append(v.read(idx))
    return np.concatenate(capas) if capas[0].ndim == 3 else np.stack(capas)


def una(items, tok):
    mejor = None
    for it in items:
        s2 = it["collection"] == "sentinel-2-l2a"
        if s2:
            q = C.leer(it["assets"]["scl"]["href"], rs=C.Resampling.nearest, nodata=0)
            v = (D <= 5) & np.isfinite(q) & (q > 0)
            nube = np.isin(q, [3, 8, 9, 10])
        else:
            q = C.leer(it["assets"]["qa_pixel"]["href"] + "?" + tok, rs=C.Resampling.nearest, nodata=1)
            q = np.nan_to_num(q, nan=1).astype(np.uint32)
            v = (D <= 5) & ((q & 1) == 0)
            nube = ((q >> 1 | q >> 3 | q >> 4) & 1) == 1
        cub = float(v.sum() / (D <= 5).sum())
        fr = float(nube[v].mean()) if v.any() else 1.0
        fila = {"id": it["id"], "fuente": "e84" if s2 else "pc", "hora": it["properties"]["datetime"][:19],
                "nube_catalogo": it["properties"].get("eo:cloud_cover"), "cobertura_0_5km": round(cub, 3), "nube_0_5km": round(fr, 3)}
        if mejor is None or (cub, it["id"]) > (mejor[0]["cobertura_0_5km"], mejor[0]["id"]):
            mejor = (fila, it)
    fila, it = mejor
    fila["pasa"] = fila["nube_0_5km"] <= 0.50 and fila["cobertura_0_5km"] >= 0.9
    ims = None
    if fila["pasa"]:
        if fila["fuente"] == "e84":
            h = [(it["assets"]["visual"]["href"], [1, 2, 3])]
            ims = [np.moveaxis(rgb(h, m, r), 0, -1) for m, r in ((10000, 20), (4000, 10))]
        else:
            h = [(it["assets"][k]["href"] + "?" + tok, 1) for k in ("red", "green", "blue")]
            ims = [np.moveaxis(np.clip((rgb(h, m, r) * 2.75e-5 - 0.2) / 0.35, 0, 1), 0, -1) for m, r in ((10000, 30), (4000, 15))]
    return fila, ims


def dibujar(f, ims):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    fig = Figure(figsize=(17, 8.6), layout="constrained")
    FigureCanvasAgg(fig)
    ax = fig.subplots(1, 2)
    for a, im, m in zip(ax, ims, (10, 4)):
        a.imshow(im, extent=[-m, m, -m, m])
        a.plot(0, 0, "^", mfc="none", mec="yellow", ms=11)
        a.set_xticks(range(-m, m + 1, 2 if m == 10 else 1))
        a.set_yticks(range(-m, m + 1, 2 if m == 10 else 1))
        a.grid(alpha=0.25, color="cyan", lw=0.5)
    ax[0].set_title(f"{f['hora']} {f['id'][:4]}, km desde el cráter")
    fig.savefig(os.path.join(SALIDA, f"s41_{f['hora'][:10]}_{f['id'][:4]}.jpg"), dpi=62, pil_kwargs={"quality": 82})


def main():
    os.makedirs(SALIDA, exist_ok=True)
    grupos = catalogo()
    tok = P.C.pc_token()
    filas = []
    for g in grupos:
        f, ims = una(g, tok)
        filas.append(f)
        print(f["id"], f["hora"], f["nube_catalogo"], f["cobertura_0_5km"], f["nube_0_5km"], f["pasa"], flush=True)
        if ims is not None:
            dibujar(f, ims)
        with open(os.path.join(RES, f"s41_catalogo_{DESDE}.json"), "w", encoding="utf-8") as fh:
            json.dump(filas, fh, indent=1)
    print("listo", DESDE, HASTA, flush=True)


main()
