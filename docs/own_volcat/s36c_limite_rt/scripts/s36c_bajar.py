r"""S36c: baja las muestras para el ruido de C13 - C15, C11 - C14 y TRI (criterio.md §3).

Por qué: los cubos de S25a y S35e sólo tienen C14 y C15. Para comparar pares de bandas contra el mismo ruido hace
falta C11 y C13 en los mismos cuadros, y para el verano (roca, sin nieve) hace falta todo, porque no hay caché.

Reutiliza sin cambios `h23_bajar.hora` y `h23_bajar_acm.hora` (mismo bloque de 83 x 94 píxeles, mismo lector de
S3 NOAA, sin credenciales). Sólo cambia la carpeta (H23_DIR) y las bandas.

  primavera: C11 y C13, 21-09-2025 a 20-11-2025 cada 3 días, 13 a 20 UTC (C14, C15 y ACMF ya están en S22d)
  verano:    C11, C13, C14, C15 y ACMF, 05-01-2026 a 26-02-2026 cada 3 días, 13 a 20 UTC (antes de la erupción de jul-2026)

Uso: python -I s36c_bajar.py primavera|verano [nproc]
"""
import os
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timedelta

MODO = sys.argv[1] if len(sys.argv) > 1 else "primavera"
RAIZ = r"D:\goes_notas\s36\s36c"
os.environ["H23_DIR"] = os.path.join(RAIZ, {"primavera": "p2025", "verano": "v2026"}[MODO])
os.makedirs(os.environ["H23_DIR"], exist_ok=True)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "h23_inyeccion", "scripts")))
import h23_comun as K  # noqa: E402
import h23_bajar as B  # noqa: E402
import h23_bajar_acm as BA  # noqa: E402

B.BANDAS = (11, 13) if MODO == "primavera" else (11, 13, 14, 15)
PISO = 6.5 * 2**30
DIAS = {"primavera": (datetime(2025, 9, 21), datetime(2025, 11, 20)),
        "verano": (datetime(2026, 1, 5), datetime(2026, 2, 26))}[MODO]


def dias():
    d, out = DIAS[0], []
    while d <= DIAS[1]:
        out.append(d)
        d += timedelta(days=3)
    return out


def tarea(h):
    if shutil.disk_usage(RAIZ).free < PISO:
        return h, 0, [("DISCO", [])]
    r = B.hora(h)
    if MODO == "verano":
        BA.hora(h)
    return r


if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    os.makedirs(K.L1B, exist_ok=True)
    os.makedirs(BA.ACM, exist_ok=True)
    horas = [d + timedelta(hours=hh) for d in dias() for hh in range(13, 21)]
    print(MODO, "bandas", B.BANDAS, "dias", len(dias()), "horas", len(horas), "->", K.H23, flush=True)
    t0, tot, sin = time.time(), 0, []
    with ProcessPoolExecutor(n) as ex:
        fut = [ex.submit(tarea, h) for h in horas]
        for i, f in enumerate(as_completed(fut), 1):
            try:
                _, hechos, faltas = f.result()
            except Exception as e:  # noqa: BLE001
                print("EXCEPCION", repr(e)[:150], flush=True)
                continue
            tot += hechos
            sin += faltas
            if i % 16 == 0:
                print(f"{i}/{len(horas)} horas, {tot} cuadros, {len(sin)} sin dato, {time.time() - t0:.0f}s", flush=True)
    print("FIN", tot, "cuadros;", len(sin), "sin dato;", f"{time.time() - t0:.0f}s", flush=True)
    for c, b in sorted(sin)[:100]:
        print("sin_dato", c, b)
