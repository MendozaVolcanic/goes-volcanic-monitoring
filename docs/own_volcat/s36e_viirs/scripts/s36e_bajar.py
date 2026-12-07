r"""S36e: baja los recortes VIIRS (criterio.md §2). Sólo lee por rango los barridos que cubren los tres volcanes.

- Pasadas de día de las tres plataformas en las ventanas de S35e (2025: 21-09 a 21-11; 2026: 21-09 a 24-11):
  M05, M10, M15, M16 y la geolocalización. Una pasada con el cráter a más de 55° de ángulo cenital del sensor guarda
  sólo un marcador (no se usa: criterio §3).
- Pasadas de noche 2026 del 24-10 al 24-11 (línea base roja (a), el cráter caliente): M13 y geolocalización.
- Nada después del 24-11-2026.

Uso: python -I -B s36e_bajar.py [--prueba N]    registro en D:\goes_notas\s36\s36e\bajar.log
"""
import json
import os
import shutil
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s36e_comun as C  # noqa: E402

LOG = os.path.join(C.TRABAJO, "bajar.log")
VZA_MAX_GUARDAR = 55.0
PISO_GB = 6.5 if os.path.splitdrive(C.TRABAJO)[0].upper() == "D:" else 2.5
DIA = {"2025": (datetime(2025, 9, 21), datetime(2025, 11, 22)),
       "2026": (datetime(2026, 9, 21), datetime(2026, 11, 25))}
NOCHE = (datetime(2026, 10, 24), datetime(2026, 11, 25))


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{datetime.utcnow():%Y-%m-%d %H:%M:%S} {s}\n")


def lista():
    tareas = []
    for anio, (t0, t1) in DIA.items():
        for plat in C.PLATAFORMAS:
            tareas += [dict(p, modo="dia") for p in C.pasadas(plat, t0, t1) if p["dn"] == "DAY"]
    for plat in C.PLATAFORMAS:
        tareas += [dict(p, modo="noche") for p in C.pasadas(plat, *NOCHE) if p["dn"] == "NIGHT"]
    return [p for p in tareas if p["t"] < "2026-11-25"]


CRUDOS_DIA = ("20261017", "20261025", "20261102")   # fechas con Landsat: recorte crudo para la línea base (b, e)
RADIO_NOCHE_KM = 12.0


def una(p):
    dest = C.nombre_crop(p).replace(".npz", f"_{p['modo']}.npz")
    if os.path.exists(dest):
        return "ya"
    libre = shutil.disk_usage(os.path.splitdrive(C.TRABAJO)[0] + "\\").free / 1e9
    if libre < PISO_GB:
        return f"PARADO: {libre:.1f} GB libres"
    err = ""
    for intento in range(3):
        try:
            o = C.leer_pasada(p, bandas=C.L1B_DIA if p["modo"] == "dia" else ["M13"], vza_max=VZA_MAX_GUARDAR)
            if o is None:
                np.savez_compressed(dest, fuera=True)
                return "fuera"
            if o.get("lejos"):
                np.savez_compressed(dest, vza=o["vza_crater"], lejos=True)
                return f"vza {o['vza_crater']:.0f}"
            meta = dict(plat=p["plat"], t=p["t"], l1b=os.path.basename(p["l1b"]), geo=os.path.basename(p["geo"]),
                        vza_crater=o["vza_crater"], toca_borde=o["toca_borde"])
            if p["modo"] == "dia":
                guardar = dict(meta)
                for v in C.VOLCANES:
                    g = C.grillar(o, v)
                    if g is not None:
                        guardar.update({f"{v}_{k}": C.codificar(k, a) for k, a in g.items()})
                np.savez_compressed(dest, **guardar)
                if any(d in os.path.basename(dest) for d in CRUDOS_DIA):
                    np.savez_compressed(dest.replace("_dia.npz", "_dia_crudo.npz"), **{**o, **meta})
            else:
                x, y = C.aeqd("chillan").transform(o["lon"], o["lat"])
                m = np.hypot(x, y) <= RADIO_NOCHE_KM
                fi, co = np.where(m)
                if len(fi) == 0:
                    np.savez_compressed(dest, fuera=True)
                    return "fuera"
                sl = (slice(fi.min(), fi.max() + 1), slice(co.min(), co.max() + 1))
                np.savez_compressed(dest, lat=o["lat"][sl], lon=o["lon"][sl], BT13=o["BT13"][sl],
                                    sensor_zenith=o["sensor_zenith"][sl], **meta)
            return f"ok vza {o['vza_crater']:.0f} {os.path.getsize(dest) / 1e6:.2f} MB"
        except Exception:  # noqa: BLE001
            err = traceback.format_exc(limit=2)
            time.sleep(5 * (intento + 1))
    return "ERROR " + err.replace("\n", " | ")[:300]


def main():
    os.makedirs(C.CROP, exist_ok=True)
    tareas = lista()
    if "--prueba" in sys.argv:
        tareas = tareas[:int(sys.argv[sys.argv.index("--prueba") + 1])]
    log(f"inicio: {len(tareas)} pasadas ({sum(p['modo'] == 'dia' for p in tareas)} de día)")
    with open(os.path.join(C.TRABAJO, "pasadas.json"), "w", encoding="utf-8") as f:
        json.dump(tareas, f, indent=0)
    t0 = time.time()
    with ProcessPoolExecutor(8) as ex:
        fut = {ex.submit(una, p): p for p in tareas}
        for k, fu in enumerate(as_completed(fut), 1):
            p = fut[fu]
            log(f"{k}/{len(tareas)} {p['plat']} {p['t'][:16]} {p['modo']}: {fu.result()}  ({time.time() - t0:.0f} s)")
    log("fin")


if __name__ == "__main__":
    main()
