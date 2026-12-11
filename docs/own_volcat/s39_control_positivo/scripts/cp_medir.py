r"""S39 control positivo: baja los recuadros GOES de cada erupción y de sus días de control, y mide el detector.

Criterio: ../criterio_2026-12-10.md (empujado antes de bajar). Eventos: ../eventos.csv.
Uso (desde esta carpeta):
    python -I -B cp_medir.py bajar [nproc]     baja C11, C14 y C15 de eventos y controles (reanudable)
    python -I -B cp_medir.py medir             umbral con los controles, después los eventos; escribe ../resultados/
El detector es el del dashboard, importado del repo sin cambios (src.process.ash_detection).
"""
import csv
import json
import math
import os
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timedelta

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
sys.path.insert(0, REPO)
import cp_comun as C  # noqa: E402

EVENTOS = os.path.join(AQUI, "..", "eventos.csv")
RES = os.path.join(AQUI, "..", "resultados")
R_KM = 100.0
DUR_H = 3.0
DIAS_CTRL = range(15, 22)          # T0 - 21 a T0 - 15 días
K_MIN = 5
MIN_CUADROS = 2


def eventos():
    with open(EVENTOS, encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh, delimiter=";"))
    out = []
    for f in filas:
        if f["incluido"] != "si":
            continue
        t0 = datetime.strptime(f"{f['fecha_utc']} {f['hora_utc']}", "%Y-%m-%d %H:%M")
        desde = -2.0 if f["precision_hora"].strip().lower() not in ("<1h", "exacta") else 0.0
        out.append(dict(f, t0=t0, desde=desde, lat=float(f["lat"]), lon=float(f["lon"])))
    return out


def ventanas(e):
    """[(tag, inicio, fin)]: el evento y sus 7 días de control, misma hora UTC."""
    a, b = e["t0"] + timedelta(hours=e["desde"]), e["t0"] + timedelta(hours=DUR_H)
    v = [("evento", a, b)]
    for d in DIAS_CTRL:
        v.append((f"ctrl{d:02d}", a - timedelta(days=d), b - timedelta(days=d)))
    return v


def carpeta(e):
    return os.path.join(C.TRABAJO, e["id"])


def scans(a, b):
    """Cuadros [(inicio, {banda: key})] entre a y b, emparejando bandas por hora de inicio (±60 s)."""
    horas, h = [], a.replace(minute=0, second=0)
    while h <= b:
        horas.append(h)
        h += timedelta(hours=1)
    por = {}
    for h in horas:
        for bnd in C.BANDAS:
            for t, k in C.listar(h, bnd):
                if a <= t <= b:
                    clave = t.replace(second=0) - timedelta(minutes=t.minute % 5)
                    por.setdefault(clave, {})[bnd] = (t, k)
    out = []
    for clave in sorted(por):
        d = por[clave]
        if len(d) == len(C.BANDAS):
            ts = [d[x][0] for x in C.BANDAS]
            if (max(ts) - min(ts)).total_seconds() <= 60:
                out.append((clave, {x: d[x][1] for x in C.BANDAS}))
    return out


def _bajar_uno(e_id, tag, clave, keys, W):
    dest = os.path.join(C.TRABAJO, e_id, f"{tag}_{clave:%Y%m%d%H%M}.npz")
    if os.path.exists(dest):
        return dest, "ya"
    bt = {f"bt{b}": C.leer_bt(keys[b], W) for b in C.BANDAS}
    tmp = dest + ".tmp.npz"
    np.savez_compressed(tmp, **bt)
    os.replace(tmp, dest)
    return dest, "nuevo"


def bajar(nproc):
    os.makedirs(C.TRABAJO, exist_ok=True)
    trabajos, resumen = [], {}
    for e in eventos():
        os.makedirs(carpeta(e), exist_ok=True)
        grid = os.path.join(carpeta(e), "grilla.npz")
        lista = []
        for tag, a, b in ventanas(e):
            for clave, keys in scans(a, b):
                lista.append((tag, clave, keys))
        resumen[e["id"]] = {"cuadros": len(lista), "evento": sum(1 for x in lista if x[0] == "evento")}
        if not lista:
            continue
        W, la, lo = C.ventana(lista[0][2][14], e["lat"], e["lon"])
        if not os.path.exists(grid):
            np.savez_compressed(grid, lat=la, lon=lo, **{k: W[k] for k in ("y0", "y1", "x0", "x1")},
                                origen=W["proy"]["longitude_of_projection_origin"])
        for tag, clave, keys in lista:
            trabajos.append((e["id"], tag, clave, keys, W))
        print(e["id"], resumen[e["id"]], flush=True)
    hechos = 0
    with ProcessPoolExecutor(nproc) as ex:
        fut = [ex.submit(_bajar_uno, *t) for t in trabajos]
        for f in as_completed(fut):
            try:
                f.result()
            except Exception as err:  # noqa: BLE001
                print("ERROR", err, flush=True)
            hechos += 1
            if hechos % 50 == 0:
                libre = shutil.disk_usage("D:\\").free / 2**30
                uso = C.uso_mb()
                print(f"{hechos}/{len(trabajos)}  D: {libre:.1f} GB  carpeta {uso:.0f} MB", flush=True)
                if libre < C.PISO_GB or uso > C.TOPE_MB:
                    print("piso de D: o tope de la carpeta alcanzado, se corta", flush=True)
                    ex.shutdown(cancel_futures=True)
                    break
    with open(os.path.join(RES, "cp_bajada.json"), "w", encoding="utf-8") as fh:
        json.dump(resumen, fh, ensure_ascii=False, indent=1)


# Copia fija del detector tal como estaba en main el 10-12-2026 (src/process/ash_detection.py y src/config.py, mismos
# umbrales), cuando se hizo la medida. El PR 173 quita detect_ash_enhanced del repo; con esta copia la medida de S39
# se puede repetir igual después de fusionarlo. Comprobado el 11-12: 0 píxeles distintos de la función del repo en 18 cuadros reales.
BTD_ASH_THRESHOLD, BTD_MIN_TEMP, BTD_TRI_THRESHOLD = -1.0, 200.0, 0.0


def detectar(z, variante):
    b11, b14, b15 = (z[f"bt{b}"] for b in (11, 14, 15))
    m = (b14 > BTD_MIN_TEMP) & ((b14 - b15) < BTD_ASH_THRESHOLD)
    if variante == "enhanced":
        m &= ((b11 - b14) + (b15 - b14)) < BTD_TRI_THRESHOLD
    return np.asarray(m, dtype=bool)


def medir():
    out = {"criterio": "criterio_2026-12-10.md", "R_km": R_KM, "dur_h": DUR_H, "eventos": {}}
    for e in eventos():
        cp = carpeta(e)
        g = np.load(os.path.join(cp, "grilla.npz")) if os.path.exists(os.path.join(cp, "grilla.npz")) else None
        fila = {k: e[k] for k in ("volcan", "fecha_utc", "hora_utc", "altura_informada", "altura_ref",
                                  "altura_sobre_crater_km", "tramo", "altura_solo_satelite", "fuente_verdad")}
        if g is None:
            fila["estado"] = "SIN DATO"
            out["eventos"][e["id"]] = fila
            continue
        cerca = C.dist_km(g["lat"], g["lon"], e["lat"], e["lon"]) <= R_KM
        archivos = sorted(f for f in os.listdir(cp) if f.endswith(".npz") and f != "grilla.npz")
        for variante in ("enhanced", "basic"):
            n_ctrl, por_dia = [], {}
            for f in archivos:                         # 1) controles: el umbral sale sólo de aquí
                if f.startswith("ctrl"):
                    n = int((detectar(np.load(os.path.join(cp, f)), variante) & cerca).sum())
                    n_ctrl.append(n)
                    por_dia.setdefault(f[:6], []).append(n)
            K = max(K_MIN, int(math.ceil(np.percentile(n_ctrl, 99)))) if n_ctrl else None
            fa = [sum(x >= K for x in v) >= MIN_CUADROS for v in por_dia.values()] if K else []
            n_ev, horas = [], []
            for f in archivos:                         # 2) recién ahora el evento
                if f.startswith("evento"):
                    n_ev.append(int((detectar(np.load(os.path.join(cp, f)), variante) & cerca).sum()))
                    horas.append(datetime.strptime(f[7:19], "%Y%m%d%H%M"))
            por_hora = 4 if e["t0"] < datetime(2019, 4, 2) else 6     # GOES-16 pasó de modo 3 (15 min) a 6 (10 min)
            esperados = int(round((DUR_H - e["desde"]) * por_hora)) + 1
            if K is None or len(n_ev) < esperados / 2:
                est = "SIN DATO"
            else:
                est = "DETECTA" if sum(x >= K for x in n_ev) >= MIN_CUADROS else "NO DETECTA"
            primero = next((h for h, x in zip(horas, n_ev) if K and x >= K), None)
            fila[variante] = {
                "estado": est, "K": K, "cuadros_ctrl": len(n_ctrl), "dias_ctrl": len(por_dia),
                "fa_dias": int(sum(fa)), "fa_frac": round(sum(fa) / len(fa), 3) if fa else None,
                "cuadros_evento": len(n_ev), "cuadros_sobre_K": int(sum(x >= K for x in n_ev)) if K else None,
                "N_max_evento": max(n_ev) if n_ev else None, "N_max_ctrl": max(n_ctrl) if n_ctrl else None,
                "min_desde_T0": round((primero - e["t0"]).total_seconds() / 60) if primero else None,
            }
        fila["estado"] = fila["enhanced"]["estado"]
        out["eventos"][e["id"]] = fila
        print(e["id"], e["volcan"], fila["estado"], json.dumps(fila["enhanced"]), flush=True)
    out["tramos"] = resumen(out["eventos"])
    print(json.dumps(out["tramos"], ensure_ascii=False, indent=1), flush=True)
    with open(os.path.join(RES, "cp_medida.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


def resumen(ev):
    """Lectura del criterio §5 y §8: por tramo, todos y sin las alturas sólo satelitales."""
    res = {}
    for variante in ("enhanced", "basic"):
        for nombre, filtro in (("todos", lambda f: True), ("sin_altura_satelital", lambda f: f["altura_solo_satelite"] != "si")):
            for tramo in ("chico", "medio", "grande"):
                fs_ = [f for f in ev.values() if f.get("tramo") == tramo and filtro(f) and variante in f
                       and f[variante]["estado"] in ("DETECTA", "NO DETECTA")]
                k = sum(f[variante]["estado"] == "DETECTA" for f in fs_)
                fa = [f[variante]["fa_frac"] for f in fs_ if f[variante]["fa_frac"] is not None]
                res[f"{variante} {nombre} {tramo}"] = {"detecta": k, "evaluables": len(fs_),
                                                        "fraccion": round(k / len(fs_), 3) if fs_ else None,
                                                        "fa_dia_media": round(float(np.mean(fa)), 3) if fa else None}
    g = res["enhanced todos grande"]
    if g["evaluables"]:
        fr, fa = g["fraccion"], g["fa_dia_media"]
        res["rotulo"] = ("FUNCIONA CON PLUMAS GRANDES" if fr >= 0.8 and fa is not None and fa <= 0.2
                         else "NO FUNCIONA NI CON PLUMAS GRANDES" if fr <= 0.4 else "INTERMEDIO")
    return res


if __name__ == "__main__":
    os.makedirs(RES, exist_ok=True)
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "bajar":
        bajar(int(sys.argv[2]) if len(sys.argv) > 2 else 6)
    elif modo == "medir":
        medir()
    else:
        sys.exit(__doc__)
