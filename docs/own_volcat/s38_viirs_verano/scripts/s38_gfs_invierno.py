r"""S38d: baja el viento GFS de los dos inviernos (criterio_invierno_2026-12-09.md §3).

Por qué: la cifra compara el rumbo frío del día con el viento del día, y el viento de julio a septiembre no estaba bajado.
Se usa sin tocar `s27a_viento.bajar` (el de S35e y S36a: GFS 1,0° f000 de noaa-gfs-bdp-pds por rango de bytes, 750 a
450 hPa), a las 12, 15, 18 y 21 UTC, sólo cambiando la carpeta y el piso de D:.

Uso: python -I -B s38_gfs_invierno.py   (reanudable: salta lo ya bajado)
"""
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "s27a_noche_causa", "scripts"))
import s27a_viento as V  # noqa: E402

V.OUT = r"D:\goes_notas\s38\gfs_invierno"
V.MIN_LIBRE_GB = 6.5
HORAS = (12, 15, 18, 21)
VENT = [(datetime(2025, 7, 1), datetime(2025, 9, 21)), (datetime(2026, 7, 1), datetime(2026, 9, 21))]


def una(h):
    for i in range(3):
        try:
            return h, V.bajar(h)
        except Exception as e:  # noqa: BLE001
            err = repr(e)[:100]
            time.sleep(3 * (i + 1))
    return h, "FALLA " + err


if __name__ == "__main__":
    os.makedirs(V.OUT, exist_ok=True)
    hs = []
    for a, b in VENT:
        d = a
        while d < b:
            hs += [d.replace(hour=x) for x in HORAS]
            d += timedelta(days=1)
    print("horas GFS", len(hs), flush=True)
    res = {}
    t0 = time.time()
    with ThreadPoolExecutor(6) as ex:
        for h, r in ex.map(una, hs):
            k = r.split(" ")[0]
            res[k] = res.get(k, 0) + 1
            if not r.startswith(("ok", "cache")):
                print("gfs", f"{h:%Y%m%d%H}", r, flush=True)
    print("FIN gfs", res, f"{time.time() - t0:.0f} s", flush=True)
