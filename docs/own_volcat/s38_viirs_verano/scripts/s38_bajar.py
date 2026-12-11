r"""S38: baja los recortes VIIRS de las ventanas de verano (criterio_2026-12-08.md §3 y §4). Investigación, no dashboard.

Es `s36e_bajar.py` sólo de día (M05, M10, M15, M16 y geolocalización, mismas colecciones y mismo lector), con las
fechas de la repetición:
  A = 25-11-2025 al 31-01-2026 (sin pluma: costumbre, poder, control)
  B = 25-11-2026 al 31-01-2027 (la prueba; se baja a ciegas a medida que LAADS publica)
Con --hasta AAAA-MM-DD se alargan las dos ventanas al 28-02 (sólo si el paso 0 lo pide, criterio §4.6).

Ceguera (§4.4): el bajador guarda la grilla de cada pasada sin calcular nada sobre ella; `contar` sólo lee el VZA del
cráter que el bajador anota, nunca radiancias. Nadie arma el cubo de B antes de la medida única.

Uso (desde cualquier carpeta):
  python -I -B s38_bajar.py bajar A|B [--prueba N] [--hasta 2026-02-28]
  python -I -B s38_bajar.py contar A|B
Registro en D:\goes_notas\s38\viirs_verano\bajar_<ventana>.log
"""
import json
import os
import shutil
import sys
import time
import traceback
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timedelta

os.environ.setdefault("S36E_TRABAJO", r"D:\goes_notas\s38\viirs_verano")
import numpy as np  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "s36e_viirs", "scripts"))
import s36e_comun as C  # noqa: E402

VZA_MAX_GUARDAR = 55.0
PISO_GB = 6.5 if os.path.splitdrive(C.TRABAJO)[0].upper() == "D:" else 2.5
VENTANAS = {"A": datetime(2025, 11, 25), "B": datetime(2026, 11, 25),
            "I25": datetime(2025, 7, 1), "I26": datetime(2026, 7, 1)}          # invierno: criterio_invierno (S38d)
FIN = {"A": datetime(2026, 2, 1), "B": datetime(2027, 2, 1),
       "I25": datetime(2025, 9, 21), "I26": datetime(2026, 9, 21)}      # exclusivo
FIN_LARGO = {"A": datetime(2026, 3, 1), "B": datetime(2027, 3, 1),     # §4.6, una sola vez
             "I25": datetime(2025, 9, 21), "I26": datetime(2026, 9, 21)}


def log(ventana, *a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    with open(os.path.join(C.TRABAJO, f"bajar_{ventana}.log"), "a", encoding="utf-8") as f:
        f.write(f"{datetime.utcnow():%Y-%m-%d %H:%M:%S} {s}\n")


def fin_ventana(ventana):
    fin = FIN_LARGO[ventana] if "--hasta" in sys.argv else FIN[ventana]
    if ventana == "B":
        fin = min(fin, datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0))   # sólo lo ya ocurrido
    return fin


def lista(ventana):
    t0, t1 = VENTANAS[ventana], fin_ventana(ventana)
    tareas = []
    for plat in C.PLATAFORMAS:
        tareas += [p for p in C.pasadas(plat, t0, t1) if p["dn"] == "DAY"]
    return sorted(tareas, key=lambda p: p["t"])


def una(p):
    dest = C.nombre_crop(p).replace(".npz", "_dia.npz")
    if os.path.exists(dest):
        return "ya"
    libre = shutil.disk_usage(os.path.splitdrive(C.TRABAJO)[0] + "\\").free / 1e9
    if libre < PISO_GB:
        return f"PARADO: {libre:.1f} GB libres"
    err = ""
    for intento in range(3):
        try:
            o = C.leer_pasada(p, bandas=C.L1B_DIA, vza_max=VZA_MAX_GUARDAR)
            if o is None:
                np.savez_compressed(dest, fuera=True)
                return "fuera"
            if o.get("lejos"):
                np.savez_compressed(dest, vza=o["vza_crater"], lejos=True)
                return f"vza {o['vza_crater']:.0f}"
            guardar = dict(plat=p["plat"], t=p["t"], l1b=os.path.basename(p["l1b"]), geo=os.path.basename(p["geo"]),
                           vza_crater=o["vza_crater"], toca_borde=o["toca_borde"])
            for v in C.VOLCANES:
                g = C.grillar(o, v)
                if g is not None:
                    guardar.update({f"{v}_{k}": C.codificar(k, a) for k, a in g.items()})
            np.savez_compressed(dest, **guardar)
            return f"ok vza {o['vza_crater']:.0f} {os.path.getsize(dest) / 1e6:.2f} MB"
        except Exception:  # noqa: BLE001
            err = traceback.format_exc(limit=2)
            time.sleep(5 * (intento + 1))
    return "ERROR " + err.replace("\n", " | ")[:300]


def bajar(ventana):
    os.makedirs(C.CROP, exist_ok=True)
    tareas = lista(ventana)
    if "--prueba" in sys.argv:
        tareas = tareas[:int(sys.argv[sys.argv.index("--prueba") + 1])]
    log(ventana, f"inicio {ventana}: {len(tareas)} pasadas de día hasta {fin_ventana(ventana):%Y-%m-%d} (excl.)")
    with open(os.path.join(C.TRABAJO, f"pasadas_{ventana}.json"), "w", encoding="utf-8") as f:
        json.dump(tareas, f, indent=0)
    t0 = time.time()
    res = Counter()
    with ProcessPoolExecutor(8) as ex:
        fut = {ex.submit(una, p): p for p in tareas}
        for k, fu in enumerate(as_completed(fut), 1):
            p, r = fut[fu], fu.result()
            res[r.split()[0]] += 1
            log(ventana, f"{k}/{len(tareas)} {p['plat']} {p['t'][:16]}: {r}  ({time.time() - t0:.0f} s)")
    log(ventana, f"fin {ventana}: {dict(res)}")


def contar(ventana):
    """Sólo archivos y el VZA del cráter anotado por el bajador (sin radiancias): pasadas por día y plataforma."""
    t0, t1 = VENTANAS[ventana], FIN_LARGO[ventana]
    por_dia, geom = Counter(), Counter()
    tipos = Counter()
    for f in sorted(os.listdir(C.CROP)):
        if not f.endswith("_dia.npz"):
            continue
        plat, d, hm, _ = f.split("_")
        t = datetime.strptime(d + hm, "%Y%m%d%H%M")
        if not t0 <= t < t1:
            continue
        z = np.load(os.path.join(C.CROP, f))
        if "fuera" in z.files:
            tipos["fuera"] += 1
            continue
        if "lejos" in z.files:
            tipos["vza>55"] += 1
            continue
        tipos["recorte"] += 1
        por_dia[t.date()] += 1
        if float(z["vza_crater"]) <= 50.0:
            geom[t.date()] += 1
    ult = max(por_dia) if por_dia else None
    dias = (ult - t0.date()).days + 1 if ult else 0
    out = {"ventana": ventana, "tipos": dict(tipos), "dias_con_recorte": len(por_dia),
           "dias_con_vza_le_50": len(geom), "ultimo_dia": str(ult), "dias_corridos_hasta_ultimo": dias,
           "dias_sin_recorte": [str(t0.date() + timedelta(days=k)) for k in range(dias)
                                if t0.date() + timedelta(days=k) not in por_dia]}
    log(ventana, "contar", json.dumps(out, ensure_ascii=False))
    return out


if __name__ == "__main__":
    modo, ventana = sys.argv[1], sys.argv[2]
    assert ventana in VENTANAS, ventana
    os.makedirs(C.TRABAJO, exist_ok=True)
    {"bajar": bajar, "contar": contar}[modo](ventana)
