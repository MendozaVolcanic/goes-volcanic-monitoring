r"""S36d: recorte del L2 SO2 OFFL de TROPOMI alrededor de Nevados de Chillán (criterio.md, sección Datos).

Por qué: cada órbita pesa ~1,1 GB y hay ~280 en las dos ventanas; con D: bajo 15 GB no se pueden bajar enteras. El
espejo público de AWS (s3://meeo-s5p, sin cuenta) se lee por rango de bytes con h5py: las variables vienen en bloques
de media órbita por media franja, así que leer la caja cuesta unos pocos bloques por variable y no la órbita entera.
Qué órbitas: las que el CMR de NASA lista sobre Chillán y Planchón-Peteroa (mismos nombres de archivo que AWS).
Sólo se guarda la caja (lat -40,5 a -32,0, lon -75,5 a -67,5) en npz, en D:\goes_notas\s36\s36d\l2.

Uso: python -I s36d_bajar.py listar      (pide al CMR la lista de órbitas de las dos ventanas)
     python -I s36d_bajar.py bajar [n]   (recorta todas las de la lista, n hilos; las hechas se saltan)
"""
import json
import os
import re
import shutil
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
BASE = r"D:\goes_notas\s36\s36d"
# D: quedó bajo su piso de 6,5 GB por otro proyecto (06-12-2026, 19:50); los recortes (~0,3 MB por órbita) pueden ir a
# otra carpeta con S36D_L2, con piso de 2 GB en ese disco.
L2 = os.environ.get("S36D_L2", os.path.join(BASE, "l2"))
LISTA = os.path.join(BASE, "orbitas.json")
CAJA = (-40.5, -32.0, -75.5, -67.5)          # lat min, lat max, lon min, lon max
BBOX_CMR = "-71.6,-37.1,-70.3,-35.0"         # cubre Chillán y Planchón-Peteroa
VENTANAS = [("2025-09-01T00:00:00Z", "2025-12-01T23:59:59Z"), ("2026-09-01T00:00:00Z", "2026-12-01T23:59:59Z")]
COLECCIONES = ["C1918210292-GES_DISC", "C4392196254-GES_DISC"]   # S5P_L2__SO2____HiR v2 y v3
MIN_LIBRE_GB = 6.5
OPCIONALES = {"vcd3"}                    # la caja de 3 km no existe en el procesador 2.7 (2025)
P = "PRODUCT/"
DR = "PRODUCT/SUPPORT_DATA/DETAILED_RESULTS/"
GL = "PRODUCT/SUPPORT_DATA/GEOLOCATIONS/"
IN = "PRODUCT/SUPPORT_DATA/INPUT_DATA/"
# Sólo lo que usa s36d_medir. Bloques de 256 KB: con readahead de 2 MB se bajaba 3 veces más (medido en una órbita).
VARS = {
    "qa": P + "qa_value",
    "vcd7": DR + "sulfurdioxide_total_vertical_column_7km",
    "vcd3": DR + "sulfurdioxide_total_vertical_column_3km",
    "vza": GL + "viewing_zenith_angle",
    "cf": IN + "cloud_fraction_crb",
}


def listar():
    out = []
    for c in COLECCIONES:
        for a, b in VENTANAS:
            url = (f"https://cmr.earthdata.nasa.gov/search/granules.json?collection_concept_id={c}"
                   f"&bounding_box={BBOX_CMR}&temporal={a},{b}&page_size=2000")
            e = json.load(urllib.request.urlopen(url, timeout=120))["feed"]["entry"]
            for g in e:
                nombre = g["title"].split(":")[-1]
                out.append({"nombre": nombre, "inicio": g["time_start"], "coleccion": c})
    out = sorted({o["nombre"]: o for o in out}.values(), key=lambda o: o["nombre"])
    json.dump(out, open(LISTA, "w"), indent=1)
    print(len(out), "órbitas")


def ruta_s3(nombre, fs):
    t, _, orb = re.search(r"(\d{8}T\d{6})_(\d{8}T\d{6})_(\d{5})_", nombre).groups()
    d = f"meeo-s5p/OFFL/L2__SO2___/{t[:4]}/{t[4:6]}/{t[6:8]}"
    p = f"{d}/{nombre}"
    if fs.exists(p):
        return p
    for x in fs.ls(d):
        if f"_{orb}_" in x:
            return x
    return None


def recortar(o, fs):
    import h5py
    salida = os.path.join(L2, o["nombre"].replace(".nc", ".npz"))
    if os.path.exists(salida):
        return "cache"
    disco = os.path.splitdrive(L2)[0] + "\\"
    piso = MIN_LIBRE_GB if disco.upper().startswith("D") else 2.0
    libre = shutil.disk_usage(disco).free / 1e9
    if libre < piso:
        raise RuntimeError(f"{disco} con {libre:.1f} GB libres, bajo {piso}")
    p = ruta_s3(o["nombre"], fs)
    if p is None:
        return "no_en_aws"
    with fs.open(p, "rb", block_size=2 ** 18, cache_type="blockcache") as fh, h5py.File(fh, "r") as f:
        slat = f[GL + "satellite_latitude"][0]
        filas = np.where((slat > CAJA[0] - 6) & (slat < CAJA[1] + 6))[0]
        if filas.size == 0:
            return "fuera"
        r0, r1 = int(filas.min()), int(filas.max()) + 1
        lat = f[P + "latitude"][0, r0:r1, :]
        lon = f[P + "longitude"][0, r0:r1, :]
        m = (lat >= CAJA[0]) & (lat <= CAJA[1]) & (lon >= CAJA[2]) & (lon <= CAJA[3])
        if not m.any():
            np.savez_compressed(salida, vacio=True)
            return "vacio"
        ii, jj = np.where(m)
        a0, a1, b0, b1 = r0 + ii.min(), r0 + ii.max() + 1, jj.min(), jj.max() + 1
        d = {"lat": lat[a0 - r0:a1 - r0, b0:b1], "lon": lon[a0 - r0:a1 - r0, b0:b1]}
        for k, v in VARS.items():
            if k in OPCIONALES and v not in f:
                continue
            d[k] = f[v][0, a0:a1, b0:b1]
        tu = f[P + "time_utc"][0, a0:a1]
        d["time_utc"] = np.array([x.decode() if isinstance(x, bytes) else str(x) for x in tu])
        d["procesador"] = np.array(str(f.attrs.get("processor_version", b"").decode()))
        d["filas"] = np.array([a0, a1, b0, b1])
    tmp = salida + ".tmp.npz"
    np.savez_compressed(tmp, **d)
    os.replace(tmp, salida)
    return "ok"


def bajar(nhilos):
    import s3fs
    os.makedirs(L2, exist_ok=True)
    fs = s3fs.S3FileSystem(anon=True)
    lista = json.load(open(LISTA))
    t0 = time.time()
    estados = {}
    with ThreadPoolExecutor(nhilos) as ex:
        fut = {ex.submit(recortar, o, fs): o["nombre"] for o in lista}
        for i, ft in enumerate(as_completed(fut), 1):
            try:
                r = ft.result()
            except Exception as e:      # se anota y se sigue; una segunda pasada reintenta
                r = f"error {type(e).__name__}: {str(e)[:120]}"
            estados[fut[ft]] = r
            print(f"{i}/{len(lista)} {time.time() - t0:.0f}s {fut[ft][20:36]} {r}", flush=True)
    json.dump(estados, open(os.path.join(BASE, "bajar_estados.json"), "w"), indent=1)
    from collections import Counter
    print(Counter(v.split(":")[0] for v in estados.values()))


if __name__ == "__main__":
    if sys.argv[1] == "listar":
        listar()
    else:
        bajar(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
