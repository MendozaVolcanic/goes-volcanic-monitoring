r"""S42a: baja de NOAA S3 (noaa-goes19, sin credenciales) sólo la ventana de C05 (Longaví a Antuco) para los cuadros del criterio §4.
Por qué así: h5py sobre s3fs trae sólo los trozos que tocan la ventana. Reusa la lectura de s21b_bajar.py sin cambiarla.
Candado: sin la palabra `2026` y sin un s42a_poder.json que diga LISTA PARA MEDIR, no pide ningún cuadro de 2026.
Reanudable; 4 procesos; corta si D: baja de 7 GB libres.
Uso: python -I -B s42a_bajar.py 2025 [n de prueba]   |   python -I -B s42a_bajar.py 2026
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

OUT = r"D:\goes_notas\s42\a\l1b_c05"


def plan(modo):
    if modo == "2025":
        d0 = datetime(2025, 9, 1)
        return [d0 + timedelta(days=d, hours=14, minutes=10 * m) for d in range(101) for m in range(9)]
    r = json.load(open(os.path.join(AQUI, "..", "resultados", "s42a_poder.json"), encoding="utf-8"))
    assert r["compuerta"] == "LISTA PARA MEDIR", "no pasó la compuerta: 2026 no se lee"
    dias = "09-21 10-14 10-16 10-17 10-18 10-24 10-25 10-29 10-31 11-02 11-05 11-08 11-10 11-13".split()
    return [datetime.strptime(f"2026-{d} 13:50", "%Y-%m-%d %H:%M") + timedelta(minutes=10 * m) for d in dias for m in range(10)]


def cuadro(dt):
    out = os.path.join(OUT, f"{dt:%Y%m%d_%H%M}.npz")
    if os.path.exists(out):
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
    os.makedirs(OUT, exist_ok=True)
    dts = plan(sys.argv[1])
    if len(sys.argv) > 2:
        dts = dts[: int(sys.argv[2])]
    t0, cta = time.time(), {}
    with ProcessPoolExecutor(4) as ex:
        futs = [ex.submit(cuadro, d) for d in dts]
        for n, fu in enumerate(as_completed(futs), 1):
            dt, st = fu.result()
            cta[st] = cta.get(st, 0) + 1
            if st not in ("ok", "cache"):
                print(f"{dt:%Y-%m-%d %H:%M} {st}", flush=True)
            if n % 40 == 0:
                print(n, len(dts), cta, f"{time.time() - t0:.0f} s", flush=True)
                if shutil.disk_usage("D:\\").free / 1e9 < 7:
                    print("CORTE por disco", flush=True)
                    ex.shutdown(cancel_futures=True)
                    return
    print("listo", cta, f"{time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
