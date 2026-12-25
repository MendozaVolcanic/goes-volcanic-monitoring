r"""S42d: baja de NOAA S3 (noaa-goes19) sólo la ventana de C05 entre Longaví y Antuco, 13:00 a 18:50 UTC.
Por qué así: h5py sobre s3fs trae sólo los trozos que tocan la ventana; se reusa la lectura de s21b_bajar.py sin cambiarla.
Candado: 2026 sólo si resultados/s42d_poder.json dice LISTA PARA MEDIR. Reanudable, 4 procesos, corta con D: bajo 7 GB.
Uso: python -I -B s42d_bajar.py 2025 | 2026
"""
import json
import os
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timedelta

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "s21b_reflejadas", "scripts"))
import s21b_bajar as B  # noqa: E402

OUT = r"D:\goes_notas\s42\d\l1b_c05"
YA = r"D:\goes_notas\s42\a\l1b_c05"          # 14:00 a 15:20 de 2025, bajado por S42a


def plan(modo):
    if modo == "2025":
        d0, n = datetime(2025, 10, 1), 61
    else:
        r = json.load(open(os.path.join(AQUI, "..", "resultados", "s42d_poder.json"), encoding="utf-8"))
        assert r["compuerta"] == "LISTA PARA MEDIR", "no pasó la compuerta: 2026 no se lee"
        d0, n = datetime(2026, 10, 10), 46    # hasta el 24-11-2026
    return [d0 + timedelta(days=d, hours=13, minutes=10 * m) for d in range(n) for m in range(36)]


def cuadro(dt):
    nom = f"{dt:%Y%m%d_%H%M}.npz"
    out = os.path.join(OUT, nom)
    if os.path.exists(out) or os.path.exists(os.path.join(YA, nom)):
        return dt, "cache"
    k = B.clave(dt, 5)
    if k is None:
        return dt, "sin_clave"
    r = B.leer(k, 2)
    if r is None:
        return dt, "falla"
    np.savez_compressed(out + ".tmp.npz", clave=np.array(k.split("/")[-1]), **r)
    os.replace(out + ".tmp.npz", out)
    return dt, "ok"


def main():
    dts, t0, cta = plan(sys.argv[1]), time.time(), {}
    with ProcessPoolExecutor(4) as ex:
        futs = [ex.submit(cuadro, d) for d in dts]
        for n, fu in enumerate(as_completed(futs), 1):
            dt, st = fu.result()
            cta[st] = cta.get(st, 0) + 1
            if st not in ("ok", "cache"):
                print(f"{dt:%Y-%m-%d %H:%M} {st}", flush=True)
            if n % 100 == 0:
                print(n, len(dts), cta, f"{time.time() - t0:.0f} s", flush=True)
                if shutil.disk_usage("D:\\").free / 1e9 < 7:
                    print("CORTE por disco", flush=True)
                    ex.shutdown(cancel_futures=True)
                    return
    print("listo", cta, f"{time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
