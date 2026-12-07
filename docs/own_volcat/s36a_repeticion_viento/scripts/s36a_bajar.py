r"""S36a: baja los datos de la repetición de S35e (criterio_2026-12-06.md de esta carpeta, §2 y §3).

Por qué: la repetición necesita, para las dos ventanas (A = 25-11-2025 al 31-01-2026, sin pluma; B = 25-11-2026 al
31-01-2027, con pluma), lo mismo que usó S35e: C14 y C15 de GOES-19 L1b, la máscara ACMF y el viento GFS 1,0°. No se
cambia ninguna lectura: se llaman sin tocar `h23_bajar.hora`, `h23_bajar_acm.hora` (ventana fija h23_comun.WIN,
coeficientes de Planck de cada NetCDF) y `s27a_viento.bajar` (GFS de noaa-gfs-bdp-pds por rango de bytes, 750 a 450
hPa). Sólo cambian las fechas y las carpetas.

Ceguera (criterio §4.4): este script baja y cuenta archivos; no abre ni calcula nada de B.
Piso de D: 6,5 GB (criterio §8): no se pide una hora nueva por debajo de eso.

Uso: python -I s36a_bajar.py l1b|acm|gfs A|B [nproc]
     python -I s36a_bajar.py contar A|B
"""
import os
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
OV = os.path.abspath(os.path.join(AQUI, "..", ".."))
RAIZ = r"D:\goes_notas\s36\s36a"
VENT = {"A": (datetime(2025, 11, 25), datetime(2026, 1, 31)),
        "B": (datetime(2026, 11, 25), datetime(2027, 1, 31))}
PISO_GB = 6.5

# La ventana se elige antes de importar h23_comun, que fija sus carpetas con H23_DIR al importarse. Con spawn (Windows)
# los procesos hijos reciben el mismo sys.argv y llegan aquí con la misma ventana.
_V = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] in VENT else "A"
os.environ["H23_DIR"] = os.path.join(RAIZ, _V)
sys.path.insert(0, os.path.join(OV, "h23_inyeccion", "scripts"))
sys.path.insert(0, os.path.join(OV, "s27a_noche_causa", "scripts"))
import h23_bajar as BL  # noqa: E402
import h23_bajar_acm as BA  # noqa: E402
import h23_comun as K  # noqa: E402

GFS_DIR = os.path.join(RAIZ, "gfs")
HORAS_GFS = (12, 15, 18, 21)     # las de S35e (s27a_viento.HORAS_TARDE)


def libre_gb():
    return shutil.disk_usage("D:\\").free / 2**30


def horas(v):
    """Horas de la ventana ya publicadas (con 1 h de margen para la latencia de NOAA)."""
    a, b = VENT[v]
    fin = min(b + timedelta(hours=23), datetime.utcnow() - timedelta(hours=1))
    out, h = [], a
    while h <= fin:
        out.append(h)
        h += timedelta(hours=1)
    return out


def l1b_hora(h):
    if libre_gb() < PISO_GB:
        return h, 0, [("DISCO", [])]
    return BL.hora(h)


def acm_hora(h):
    if libre_gb() < PISO_GB:
        return h, 0, [("DISCO", "")]
    return BA.hora(h)


def correr(fn, hs, n):
    t0, tot, sin = time.time(), 0, []
    with ProcessPoolExecutor(n) as ex:
        fut = [ex.submit(fn, h) for h in hs]
        for i, f in enumerate(as_completed(fut), 1):
            try:
                _, hechos, faltas = f.result()
            except Exception as e:  # noqa: BLE001   (se reintenta en la próxima corrida: es reanudable)
                print("EXCEPCION", repr(e)[:120], flush=True)
                continue
            tot += hechos
            sin += faltas
            if i % 100 == 0:
                print(f"{i}/{len(hs)} horas, {tot} cuadros, {len(sin)} sin dato, {time.time() - t0:.0f} s, "
                      f"D: {libre_gb():.1f} GB", flush=True)
    print("FIN", tot, "cuadros;", len(sin), "sin dato;", f"{time.time() - t0:.0f} s", flush=True)
    for c, b in sorted(sin, key=str):
        print("sin_dato", c, b)


def gfs(v, n):
    import s27a_viento as V
    V.OUT = GFS_DIR
    a, b = VENT[v]
    fin = min(b, datetime.utcnow() - timedelta(hours=8))   # el ciclo GFS sale unas 4 a 5 h después
    hs, d = [], a
    while d <= fin:
        hs += [d.replace(hour=x) for x in HORAS_GFS if d.replace(hour=x) <= fin + timedelta(hours=23)]
        d += timedelta(days=1)
    hs = [h for h in hs if h <= datetime.utcnow() - timedelta(hours=8)]
    print("horas GFS", len(hs), flush=True)

    def una(h):
        if libre_gb() < PISO_GB:
            return h, "DISCO"
        for i in range(3):
            try:
                return h, V.bajar(h)
            except Exception as e:  # noqa: BLE001
                err = repr(e)[:100]
                time.sleep(3 * (i + 1))
        return h, "FALLA " + err
    res = {}
    with ThreadPoolExecutor(n) as ex:
        for h, r in ex.map(una, hs):
            res[r.split(" ")[0]] = res.get(r.split(" ")[0], 0) + 1
            if not r.startswith(("ok", "cache")):
                print("gfs", f"{h:%Y%m%d%H}", r, flush=True)
    print("FIN gfs", res, flush=True)


def contar(v):
    """Sólo cuenta archivos (no abre ninguno): cuadros L1b, ACMF y horas GFS por día."""
    a, b = VENT[v]
    d = a
    tl = ta = tg = 0
    while d <= b:
        k = f"{d:%Y%m%d}"
        nl = sum(1 for f in os.listdir(K.L1B) if f.startswith(k)) if os.path.isdir(K.L1B) else 0
        na = sum(1 for f in os.listdir(BA.ACM) if f.startswith(k)) if os.path.isdir(BA.ACM) else 0
        ng = sum(1 for x in HORAS_GFS if os.path.exists(os.path.join(GFS_DIR, f"gfst1_{k}{x:02d}.npz")))
        tl, ta, tg = tl + nl, ta + na, tg + ng
        if nl or na or ng:
            print(k, "l1b", nl, "acm", na, "gfs", ng)
        d += timedelta(days=1)
    print("TOTAL", v, "l1b", tl, "acm", ta, "gfs", tg, f"D: {libre_gb():.1f} GB")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[2] not in VENT:
        sys.exit(__doc__)
    modo, v = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    if modo == "contar":
        contar(v)
    elif modo == "gfs":
        gfs(v, n)
    else:
        os.makedirs(K.L1B if modo == "l1b" else BA.ACM, exist_ok=True)
        hs = horas(v)
        print("ventana", v, "horas", len(hs), "carpeta", K.H23, flush=True)
        correr(l1b_hora if modo == "l1b" else acm_hora, hs, n)
