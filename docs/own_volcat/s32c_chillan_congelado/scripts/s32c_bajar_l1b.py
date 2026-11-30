r"""S32c: copia de s32b_bajar_l1b.py con una sola ventana: Nevados de Chillán (ficha GVP 357070,
lat -36,868, lon -71,378). Baja de NOAA S3 (noaa-goes19, ABI-L1b-RadF, sin credenciales) las bandas
C14 (11,2 µm) y C15 (12,3 µm) de cada cuadro de disco completo, sólo la ventana de 64 x 64 píxeles
(±32) alrededor del volcán. Mismo formato de salida que S32b (clave "chillan_c14", "chillan_c15").

Un archivo por banda y cuadro (h5py sobre s3fs con bloques de 64 KB: cada bloque comprimido del NetCDF pesa unos 32 KB; sólo
los bloques de la ventana; el NetCDF va en bloques de 24 filas). Guarda la cuenta cruda
(uint16) más escala, desplazamiento, valor de relleno y coeficientes de Planck del propio
archivo, en D:\goes_notas\s32\s32c\l1b\<AAAAMMDD>\<cuadro>.npz. No mira ni decide nada.
Reanudable; un cuadro con una banda faltante no se guarda (se reintenta). Para si D: baja
de 6 GB libres.

Ventana temporal: 2026-10-29 23:00 a 2026-11-28 23:50 UTC (la de S32b).
Uso: python -I -B s32c_bajar_l1b.py [nproc] [rev]
"""
from __future__ import annotations

import os
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s32c_comun as C  # noqa: E402
K = C.K

BANDAS = (14, 15)
MEDIO = 32
INICIO = datetime(2026, 10, 29, 23, 0, tzinfo=timezone.utc)
FIN = datetime(2026, 11, 28, 23, 59, tzinfo=timezone.utc)
VENT = {C.CLAVE: K.ventana(C.LAT, C.LON, MEDIO)}
_fs = None


def fs():
    global _fs
    if _fs is None:
        import s3fs
        _fs = s3fs.S3FileSystem(anon=True)
    return _fs


def listar(h):
    p = f"noaa-goes19/ABI-L1b-RadF/{h:%Y}/{h.timetuple().tm_yday:03d}/{h:%H}/"
    for i in range(4):
        try:
            return fs().ls(p)
        except FileNotFoundError:
            return []
        except Exception:  # noqa: BLE001
            time.sleep(2 * (i + 1))
    return []


def leer(key):
    import h5py
    err = None
    for i in range(4):
        try:
            with fs().open(key, "rb", block_size=2**16, cache_type="blockcache") as fo, h5py.File(fo, "r") as f:
                r = f["Rad"]
                out = {k: r[w["y0"]:w["y1"], w["x0"]:w["x1"]].astype("uint16") for k, w in VENT.items()}
                meta = np.array([r.attrs["scale_factor"][0], r.attrs["add_offset"][0], r.attrs["_FillValue"][0]]
                                + [float(np.ravel(f[n][()])[0]) for n in
                                   ("planck_fk1", "planck_fk2", "planck_bc1", "planck_bc2")], dtype="float64")
                return out, meta
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 * (i + 1))
    print("FALLA", key, repr(err), flush=True)
    return None, None


def hora(h):
    if shutil.disk_usage(str(C.NOTAS)).free < 6e9:
        return h, 0, [("DISCO", [])]
    lst = None
    hechos, faltas = 0, []
    for m in range(0, 60, 10):
        dt = h + timedelta(minutes=m)
        if not (INICIO <= dt <= FIN):
            continue
        d_out = C.L1B / f"{dt:%Y%m%d}"
        out = d_out / f"{dt:%Y-%m-%d_%H-%M}.npz"
        if out.exists():
            hechos += 1
            continue
        if lst is None:
            lst = listar(h)
        tag = f"_s{dt:%Y}{dt.timetuple().tm_yday:03d}{dt:%H%M}"
        d, falta = {}, []
        for b in BANDAS:
            kk = [x for x in lst if f"C{b:02d}_" in x and tag in x]
            if not kk:
                falta.append(b)
                continue
            vent, meta = leer(kk[0])
            if vent is None:
                falta.append(b)
                continue
            for v, a in vent.items():
                d[f"{v}_c{b}"] = a
            d[f"meta_c{b}"] = meta
            d[f"key_c{b}"] = np.array(kk[0].split("/")[-1])
        if falta:
            faltas.append((f"{dt:%Y-%m-%d_%H-%M}", falta))
            continue
        d_out.mkdir(parents=True, exist_ok=True)
        tmp = str(out) + f".{os.getpid()}.tmp.npz"
        np.savez_compressed(tmp, **d)
        os.replace(tmp, out)
        hechos += 1
    return h, hechos, faltas


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    C.L1B.mkdir(parents=True, exist_ok=True)
    horas = []
    h = INICIO
    while h <= FIN:
        horas.append(h)
        h += timedelta(hours=1)
    if len(sys.argv) > 2 and sys.argv[2] == "rev":
        horas = horas[::-1]
    print("ventanas", {k: v for k, v in VENT.items()}, flush=True)
    print("horas", len(horas), flush=True)
    t0 = time.time()
    tot, sin = 0, []
    with ProcessPoolExecutor(n) as ex:
        fut = [ex.submit(hora, x) for x in horas]
        for i, f in enumerate(as_completed(fut), 1):
            hh, hechos, faltas = f.result()
            tot += hechos
            sin += faltas
            if i % 24 == 0:
                print(f"{i}/{len(horas)} horas, {tot} cuadros, {len(sin)} sin dato, {time.time() - t0:.0f}s", flush=True)
    print("FIN", tot, "cuadros;", len(sin), "sin dato;", f"{time.time() - t0:.0f}s", flush=True)
    for c, b in sorted(sin):
        print("sin_dato", c, b)
