r"""Falsa alarma y erupciones perdidas de la altura propia según área mínima y contacto (criterio: CRITERIO.md).

Uso, desde la raíz del repo:
    python docs/own_volcat/s43c_minimo_altura/medir.py bajar CARPETA     un npz por scan con la máscara (reanudable)
    python docs/own_volcat/s43c_minimo_altura/medir.py medir CARPETA     tabla y resultados.json
De cada archivo L1b se lee sólo el bloque de Chile, no el disco.
"""
import csv
import glob
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
S39 = os.path.join(AQUI, "..", "s39_control_positivo")
sys.path[:0] = [REPO, os.path.join(S39, "scripts")]
import cp_comun as C  # noqa: E402

RECUADROS = os.environ.get("CP_DIR", r"D:\goes_notas\s39\control_positivo")
BLOQUE = dict(y0=3280, y1=4900, x0=2560, x1=3260)     # Chile continental en la grilla de 2 km
RADIOS_KM = (None, 10, 15, 20, 30)
AREAS_KM2 = (0, 12, 20, 40, 80)
ENCUADRES = (0.35, 1.0)
GVP = {"Corcovado": (-43.189, -72.794), "Tatara-San Pedro": (-35.989, -70.849)}
SIN = ("Nevados de Chillan",)
VISTAS_S39 = ("G03", "G04", "G06", "P02")


def scans():
    meses = [(2025, 12)] + [(2026, m) for m in range(1, 12)]
    return [datetime(a, m, d, h) for a, m in meses for d in (5, 20) for h in (5, 11, 16, 20)]


def bajar_uno(args):
    dt, dst = args
    if os.path.exists(dst):
        return "ya"
    por_banda = {}
    for b in (14, 15):
        ks = C.listar(dt, b)
        if not ks:
            return f"{dt} sin C{b}"
        por_banda[b] = min(ks, key=lambda tk: abs((tk[0] - dt).total_seconds()))
    if por_banda[14][0] != por_banda[15][0]:
        return f"{dt} scans distintos"
    bt = {b: C.leer_bt(k, BLOQUE) for b, (_, k) in por_banda.items()}
    btd = bt[14] - bt[15]
    np.savez_compressed(dst, t=str(por_banda[14][0]), btd=btd.astype("float16"), bt14=bt[14].astype("float16"))
    return "ok"


def bajar(carpeta):
    os.makedirs(carpeta, exist_ok=True)
    g = os.path.join(carpeta, "grilla.npz")
    if not os.path.exists(g):
        import h5py
        k = C.listar(scans()[0], 14)[0][1]
        with C.fs().open(k, "rb") as fo, h5py.File(fo, "r") as f:
            pr = {n: float(np.ravel(v)[0]) for n, v in f["goes_imager_projection"].attrs.items()
                  if n in ("semi_major_axis", "semi_minor_axis", "perspective_point_height",
                           "longitude_of_projection_origin")}
            eje = {n: f[n][()].astype("float64") * f[n].attrs["scale_factor"][0] + f[n].attrs["add_offset"][0]
                   for n in "xy"}
        la, lo = C.xy_a_latlon(eje["x"][BLOQUE["x0"]:BLOQUE["x1"]], eje["y"][BLOQUE["y0"]:BLOQUE["y1"]], pr)
        np.savez_compressed(g, lat=la, lon=lo)
    tareas = [(d, os.path.join(carpeta, f"scan_{d:%Y%m%d%H}.npz")) for d in scans()]
    with ProcessPoolExecutor(6) as ex:
        for (d, _), r in zip(tareas, ex.map(bajar_uno, tareas)):
            print(d, r, flush=True)


def area_px(lat, lon):
    """Área de cada píxel en el terreno (km²), del paso entre vecinos."""
    ky, kx = 111.2, 111.2 * np.cos(np.radians(lat))
    ax, ay = np.gradient(lon, axis=1) * kx, np.gradient(lat, axis=1) * ky
    bx, by = np.gradient(lon, axis=0) * kx, np.gradient(lat, axis=0) * ky
    return np.abs(ax * by - ay * bx)


def recorte(lat, lon, la0, lo0, r_deg):
    """(ventana, dentro del encuadre, km² por píxel, km a la cumbre): no depende del cuadro."""
    q = (np.abs(lat - la0) <= r_deg) & (np.abs(lon - lo0) <= r_deg)
    f, c = np.where(q)
    s = np.s_[f.min():f.max() + 1, c.min():c.max() + 1]
    return s, q[s], area_px(lat[s], lon[s]), C.dist_km(lat[s], lon[s], la0, lo0)


def areas_por_radio(mask, rec):
    """{R: km² de los grupos que tocan el disco de radio R} dentro del encuadre."""
    from scipy import ndimage
    s, q, A, d = rec
    m = mask[s] & q
    if not m.any():
        return {R: 0.0 for R in RADIOS_KM}
    lab, _ = ndimage.label(m, structure=np.ones((3, 3), int))
    out = {None: float(A[m].sum())}
    for R in RADIOS_KM[1:]:
        ids = np.unique(lab[m & (d <= R)])
        out[R] = float(A[np.isin(lab, ids) & m].sum()) if len(ids) else 0.0
    return out


def mascara(btd, bt14):
    """La máscara de producción (`detect_ash_basic`): BTD 11 menos 12 µm < -1 K."""
    import xarray as xr
    from src.process.ash_detection import detect_ash_basic
    b14, d = np.asarray(bt14, "float64"), np.asarray(btd, "float64")
    return detect_ash_basic(xr.DataArray(b14), xr.DataArray(b14 - d)).values


def medir(carpeta):
    from src.volcanos import CATALOG
    vs = [(v.name, *GVP.get(v.name, (v.lat, v.lon))) for v in CATALOG if v.zone != "test" and v.name not in SIN]
    g = np.load(os.path.join(carpeta, "grilla.npz"))
    falsas = []
    recs = {(n, r): recorte(g["lat"], g["lon"], la, lo, r) for n, la, lo in vs for r in ENCUADRES}
    archivos = sorted(glob.glob(os.path.join(carpeta, "scan_*.npz")))
    for f in archivos:
        z = np.load(f)
        m = mascara(z["btd"], z["bt14"])
        for n, la, lo in vs:
            for r in ENCUADRES:
                falsas.append((str(z["t"]), n, r, areas_por_radio(m, recs[n, r])))
    er = {}
    with open(os.path.join(S39, "eventos.csv"), encoding="utf-8") as fh:
        for e in csv.DictReader(fh, delimiter=";"):
            if e["incluido"] != "si" or e["id"] == "P08":
                continue
            d = os.path.join(RECUADROS, e["id"])
            gr = np.load(os.path.join(d, "grilla.npz"))
            rg = {r: recorte(gr["lat"], gr["lon"], float(e["lat"]), float(e["lon"]), r) for r in ENCUADRES}
            for f in sorted(glob.glob(os.path.join(d, "evento_*.npz"))):
                z = np.load(f)
                b14 = z["bt14"] if "bt14" in z.files else z["b14"]
                b15 = z["bt15"] if "bt15" in z.files else z["b15"]
                m = mascara(b14.astype("float64") - b15, b14)
                for r in ENCUADRES:
                    er.setdefault((e["id"], r), []).append(areas_por_radio(m, rg[r]))
    salida = {"scans": len(archivos), "volcanes": len(vs), "erupciones": len({k[0] for k in er}), "reglas": []}
    for r in ENCUADRES:
        F = [x for x in falsas if x[2] == r]
        for R in RADIOS_KM:
            for A in AREAS_KM2:
                pasa = lambda a: a[R] > 0 and a[R] >= A  # noqa: E731
                fa = [x for x in F if pasa(x[3])]
                cuadros = {i: sum(pasa(a) for a in L) for (i, rr), L in er.items() if rr == r}
                salida["reglas"].append(dict(
                    encuadre=r, radio_km=R, area_km2=A, falsas=len(fa), n=len(F),
                    falsa_pct=round(100 * len(fa) / len(F), 2), fechas=len({x[0][:10] for x in fa}),
                    volcanes=len({x[1] for x in fa}),
                    erupciones=sorted(i for i, n in cuadros.items() if n), cuadros=sum(cuadros.values()),
                    cuadros_vistas={i: cuadros[i] for i in VISTAS_S39}))
    salida["detalle_falsas"] = [dict(t=x[0], volcan=x[1], encuadre=x[2],
                                     areas={str(k): round(v, 1) for k, v in x[3].items()})
                                for x in falsas if x[3][None] > 0]
    with open(os.path.join(AQUI, "resultados.json"), "w", encoding="utf-8") as fh:
        json.dump(salida, fh, ensure_ascii=False, indent=1)
    print(salida["scans"], "scans", salida["volcanes"], "volcanes", salida["erupciones"], "erupciones")
    for x in salida["reglas"]:
        print(x["encuadre"], x["radio_km"], x["area_km2"], "| falsa", x["falsas"], "/", x["n"], x["falsa_pct"], "%",
              "fechas", x["fechas"], "volc", x["volcanes"], "| erup", len(x["erupciones"]), "cuadros", x["cuadros"],
              x["cuadros_vistas"])


if __name__ == "__main__":
    {"bajar": bajar, "medir": medir}[sys.argv[1]](sys.argv[2])
