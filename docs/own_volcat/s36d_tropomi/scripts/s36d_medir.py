r"""S36d: ¿ve TROPOMI la pluma diaria de Chillán y con qué rumbo? Medida del criterio.md (sección Medida), sin GOES.

Por qué: S35e probó que una señal débil de GOES gira con el viento GFS de 650 a 550 hPa, pero el GFS de 1 grado no
es el rumbo real de la pluma. Si TROPOMI viera el SO2 de la pluma casi todos los días, su rumbo serviría de verdad
independiente. Aquí sólo se cuenta cuántos días lo ve sobre el ruido, con qué rumbo y cuánto difiere del GFS.

Qué hace (todo fijado en criterio.md antes de calcular):
- fondo regional por paso: mediana y sigma robusta de la columna (caja 7 km) a 100-300 km del punto, sin emisores;
- objeto de pluma: componente conexo de píxeles con z >= 2 que toca los 10 km del punto; S = suma de z a < 50 km;
- umbral S95 de controles cordilleranos, por grupo de procesador; día con pluma si S > S95;
- rumbo = acimut del centroide (pesado por z) del objeto entre 5 y 50 km; acuerdo con GFS 650-550 hPa.
Línea base roja: Planchón-Peteroa contra los días que MOUNTS detecta.

Uso: python -I s36d_medir.py   (lee D:\goes_notas\s36\s36d\l2, escribe resultados/s36d_resultado.json)
"""
import glob
import json
import math
import os
import sys
from datetime import datetime, timedelta

import numpy as np
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(os.path.dirname(AQUI), "resultados")
BASE = r"D:\goes_notas\s36\s36d"
L2 = os.environ.get("S36D_L2", os.path.join(BASE, "l2"))     # ver s36d_bajar.py
GFS_DIRS = [r"D:\goes_notas\s27\s27a\gfs", r"D:\goes_notas\s36\s36d\gfs"]
DU = 4.4615e-4                     # mol/m2 por unidad Dobson (1 DU = 2,69e16 moléculas/cm2, Readme p. 6)

CHILLAN = (-36.863, -71.377)
PLANCHON = (-35.24, -70.57)
EMISORES = {"Copahue": (-37.856, -71.183), "Planchón-Peteroa": PLANCHON, "Callaqui": (-37.92, -71.45),
            "Lonquimay": (-38.379, -71.586), "Llaima": (-38.692, -71.729), "Villarrica": (-39.42, -71.93),
            "Concepción-Coronel": (-36.9, -73.1), "Chillán": CHILLAN}
R_FONDO = (100.0, 300.0)
R_EXCL = 60.0
R_ZONA, R_CRATER, R_RUMBO_MIN = 50.0, 10.0, 5.0
Z_OBJ = 2.0
MIN_VALIDOS = 0.5
PCTL = 95.0
V_MIN = 3.0
NIVELES = (650.0, 600.0, 550.0)
VENTANA_S35E = ("2026-09-21", "2026-11-24")
OCHO = np.ones((3, 3), bool)
QA_MIN = 50                        # qa_value guardado como 0-100: > 50 es > 0,5 (Readme p. 5); el post hoc lo cambia


def km(lat, lon, p):
    dy = (lat - p[0]) * 111.2
    dx = (lon - p[1]) * 111.2 * math.cos(math.radians(p[0]))
    return np.hypot(dx, dy), dx, dy


def angdif(a, b):
    return np.abs((np.asarray(a) - np.asarray(b) + 180.0) % 360.0 - 180.0)


def controles():
    out = []
    for la in np.arange(-39.5, -34.0 + 1e-6, 0.5):
        for lo in np.arange(-72.5, -69.5 + 1e-6, 0.5):
            p = (float(la), float(lo))
            if km(np.array(la), np.array(lo), CHILLAN)[0] <= 100.0:
                continue
            if any(km(np.array(la), np.array(lo), e)[0] <= R_EXCL for e in EMISORES.values()):
                continue
            out.append(p)
    return out


def grupo(nombre, proc):
    anio = nombre.split("____")[1][:4]
    if anio == "2025":
        return "2025"
    return "2026 v3.0" if proc.startswith("03") else "2026 v2.8"


def cargar_uno(f):
    z = np.load(f)
    if "vacio" in z.files:
        return []
    col = z["vcd7"].astype("float64")
    col[(np.abs(col) > 1e10)] = np.nan
    ok = (z["qa"] > QA_MIN) & np.isfinite(col)
    return [{"nombre": os.path.basename(f), "lat": z["lat"].astype("float64"), "lon": z["lon"].astype("float64"),
             "col": col, "ok": ok, "vza": z["vza"].astype("float64"), "cf": z["cf"].astype("float64"),
             "tutc": z["time_utc"], "grupo": grupo(os.path.basename(f), str(z["procesador"]))}]


def cargar():
    return [g for f in sorted(glob.glob(os.path.join(L2, "*.npz"))) for g in cargar_uno(f)]


def evaluar(g, p):
    """Un paso, un punto: dict con S, rumbo, etc., o None si el paso no cubre el punto o no es evaluable."""
    d, dx, dy = km(g["lat"], g["lon"], p)
    zona = d <= R_ZONA
    if zona.sum() < 20 or d.min() > 5.0:
        return None
    validos = zona & g["ok"]
    if validos.sum() < MIN_VALIDOS * zona.sum():
        return {"evaluable": False}
    fondo = (d >= R_FONDO[0]) & (d <= R_FONDO[1]) & g["ok"]
    for e in EMISORES.values():
        if e == p:
            continue
        fondo &= km(g["lat"], g["lon"], e)[0] > R_EXCL
    if fondo.sum() < 200:
        return {"evaluable": False}
    v = g["col"][fondo]
    med = float(np.median(v))
    sig = float(1.4826 * np.median(np.abs(v - med)))
    z = np.where(g["ok"], (g["col"] - med) / sig, np.nan)
    lab, n = ndimage.label(np.nan_to_num(z) >= Z_OBJ, structure=OCHO)
    mejor = None
    for k in np.unique(lab[(d <= R_CRATER) & (lab > 0)]):
        obj = (lab == k) & zona
        S = float(np.nansum(z[obj]))
        if mejor is None or S > mejor[0]:
            mejor = (S, obj)
    i = np.unravel_index(np.argmin(d), d.shape)
    r = {"evaluable": True, "S": 0.0, "n_obj": 0, "rumbo": None, "sigma_DU": sig / DU, "fondo_DU": med / DU,
         "vza": float(g["vza"][i]), "hora": str(g["tutc"][i[0]]), "cf_zona": float(np.nanmean(g["cf"][validos])),
         "zmax_zona": float(np.nanmax(z[validos])), "n_zona": int(validos.sum())}
    if mejor is not None:
        S, obj = mejor
        r["S"], r["n_obj"] = S, int(obj.sum())
        r["col_max_DU"] = float(np.nanmax(g["col"][obj]) / DU)
        an = obj & (d >= R_RUMBO_MIN)
        if an.any():
            w = z[an]
            cx, cy = float(np.sum(w * dx[an]) / w.sum()), float(np.sum(w * dy[an]) / w.sum())
            r["rumbo"] = float(np.degrees(np.arctan2(cx, cy)) % 360.0)
            r["dist_centroide_km"] = float(math.hypot(cx, cy))
    return r


def por_dia(gr, p):
    """Para cada día: el paso evaluable de menor ángulo cenital de observación en el punto (criterio, punto 4)."""
    dias = {}
    for g in gr:
        r = evaluar(g, p)
        if r is None:
            continue
        r["grupo"] = g["grupo"]
        r["orbita"] = g["nombre"][20:51]
        dia = g["nombre"][20:28]
        dias.setdefault(dia, []).append(r)
    out = {}
    for dia, rs in dias.items():
        ev = [r for r in rs if r["evaluable"]]
        out[dia] = min(ev, key=lambda r: r["vza"]) if ev else {"evaluable": False, "grupo": rs[0]["grupo"]}
    return out


# ---------- viento GFS (copia literal de s34d_medir.leer_gfs, bilineal y rumbo) ----------
def bilineal(lat, lon, campo, la0, lo0):
    lat, lon = np.asarray(lat), np.asarray(lon)
    i = int(np.clip(np.searchsorted(np.sort(lat), la0) - 1, 0, len(lat) - 2))
    js = np.argsort(lat)
    i0, i1 = js[i], js[i + 1]
    fy = (la0 - lat[i0]) / (lat[i1] - lat[i0])
    j = int(np.clip(np.searchsorted(lon, lo0) - 1, 0, len(lon) - 2))
    fx = (lo0 - lon[j]) / (lon[j + 1] - lon[j])
    c = campo
    return ((1 - fy) * ((1 - fx) * c[i0, j] + fx * c[i0, j + 1]) + fy * ((1 - fx) * c[i1, j] + fx * c[i1, j + 1]))


def leer_gfs(h, la0, lo0):
    for carpeta in GFS_DIRS:
        f = os.path.join(carpeta, f"gfst1_{h:%Y%m%d%H}.npz")
        if os.path.exists(f):
            z = np.load(f)
            k = np.isin(z["p"], NIVELES)
            assert k.sum() == 3, z["p"]
            u, v = z["u"][k].mean(0), z["v"][k].mean(0)
            lon0 = lo0 + 360.0 if z["lon"].max() > 180 else lo0
            return float(bilineal(z["lat"], z["lon"], u, la0, lon0)), float(bilineal(z["lat"], z["lon"], v, la0, lon0))
    return None


def viento(hora_iso, p):
    t = datetime.strptime(hora_iso[:19], "%Y-%m-%dT%H:%M:%S")
    h0 = t.replace(minute=0, second=0, microsecond=0, hour=3 * (t.hour // 3))
    h1 = h0 + timedelta(hours=3)
    a, b = leer_gfs(h0, *p), leer_gfs(h1, *p)
    if a is None or b is None:
        return None
    w = (t - h0).total_seconds() / 10800.0
    u, v = (1 - w) * a[0] + w * b[0], (1 - w) * a[1] + w * b[1]
    return float(np.degrees(np.arctan2(u, v)) % 360.0), float(math.hypot(u, v))


def poisson_binomial_cola(k, ps):
    """P(X >= k) para X = suma de Bernoulli independientes con probabilidades ps."""
    dist = np.array([1.0])
    for p in ps:
        dist = np.convolve(dist, [1 - p, p])
    return float(dist[k:].sum())


def main(salida="s36d_resultado.json"):
    gr = cargar()
    print(len(gr), "pasos con la caja")
    ctr = controles()
    print(len(ctr), "controles")
    C = [por_dia(gr, p) for p in ctr]
    grupos = sorted({g["grupo"] for g in gr})
    S95, FA = {}, {}
    for gname in grupos:
        s = np.array([r["S"] for c in C for r in c.values() if r["evaluable"] and r["grupo"] == gname])
        S95[gname] = float(np.percentile(s, PCTL))
        FA[gname] = {"S95": S95[gname], "dias_control": int(s.size), "fa_real": float(np.mean(s > S95[gname])),
                     "frac_S_cero": float(np.mean(s == 0))}
    print(json.dumps(FA, indent=1))

    # ---- línea base roja: Planchón-Peteroa contra MOUNTS ----
    import pandas as pd
    m = pd.read_csv(os.path.join(BASE, "mounts", "planchon-peteroa.csv"), parse_dates=["date"])
    m = m[m.detection & (((m.date >= "2025-09-01") & (m.date < "2025-12-02")) |
                         ((m.date >= "2026-09-01") & (m.date < "2026-12-02")))]
    dias_mounts = sorted(set(m.date.dt.strftime("%Y%m%d")))
    PL = por_dia(gr, PLANCHON)
    lb = []
    for d in dias_mounts:
        r = PL.get(d, {"evaluable": False})
        det = bool(r.get("evaluable") and r["S"] > S95[r["grupo"]])
        x = dict(r)
        x.update({"dia": d, "evaluable": bool(r.get("evaluable")), "detecta": det,
                  "masa_mounts_t": float(m[m.date.dt.strftime("%Y%m%d") == d].value.max())})
        if x["evaluable"]:
            x["S95"] = S95[r["grupo"]]
            w = viento(r["hora"], PLANCHON)
            x["gfs_rumbo"] = w[0] if w else None
        lb.append(x)
    ev_lb = [x for x in lb if x["evaluable"]]
    vistos = sum(x["detecta"] for x in ev_lb)
    lb_pasa = len(ev_lb) > 0 and vistos >= 0.5 * len(ev_lb)
    pl_total = {gname: {"evaluables": sum(1 for r in PL.values() if r["evaluable"] and r["grupo"] == gname),
                        "detectados": sum(1 for r in PL.values() if r["evaluable"] and r["grupo"] == gname
                                          and r["S"] > S95[gname])} for gname in grupos}
    print("línea base:", vistos, "de", len(ev_lb), "evaluables;", "PASA" if lb_pasa else "NO PASA")

    # ---- Chillán ----
    CH = por_dia(gr, CHILLAN)
    filas = []
    for d in sorted(CH):
        r = dict(CH[d])
        r["dia"] = d
        if r["evaluable"]:
            r["S95"] = S95[r["grupo"]]
            r["pluma"] = bool(r["S"] > S95[r["grupo"]])
            w = viento(r["hora"], CHILLAN)
            r["gfs_rumbo"], r["gfs_rapidez"] = (w if w else (None, None))
            if r["pluma"] and r["rumbo"] is not None and w:
                r["dif_gfs"] = float(angdif(r["rumbo"], w[0]))
        filas.append(r)

    def resumen(sel, etiqueta):
        ev = [r for r in sel if r["evaluable"]]
        det = [r for r in ev if r["pluma"]]
        con_r = [r for r in det if r.get("rumbo") is not None]
        dif = np.array([r["dif_gfs"] for r in con_r if r.get("dif_gfs") is not None])
        difv = np.array([r["dif_gfs"] for r in con_r if r.get("dif_gfs") is not None and r["gfs_rapidez"] >= V_MIN])
        p = poisson_binomial_cola(len(det), [FA[r["grupo"]]["fa_real"] for r in ev]) if ev else None
        return {"ventana": etiqueta, "dias": len(sel), "evaluables": len(ev), "con_pluma": len(det),
                "esperados_por_azar": round(sum(FA[r["grupo"]]["fa_real"] for r in ev), 2), "p_binomial": p,
                "con_rumbo": len(con_r), "con_rumbo_y_gfs": int(dif.size),
                "dif_mediana": float(np.median(dif)) if dif.size else None,
                "frac_dif_le_45": float(np.mean(dif <= 45)) if dif.size else None,
                "frac_dif_gt_90": float(np.mean(dif > 90)) if dif.size else None,
                "con_gfs_ge_3ms": int(difv.size), "dif_mediana_gfs_ge_3ms": float(np.median(difv)) if difv.size else None,
                "frac_dif_le_45_gfs_ge_3ms": float(np.mean(difv <= 45)) if difv.size else None,
                "sigma_mediana_DU": float(np.median([r["sigma_DU"] for r in ev])) if ev else None,
                "cf_zona_mediana": float(np.median([r["cf_zona"] for r in ev])) if ev else None}

    f26 = [r for r in filas if r["dia"].startswith("2026")]
    f25 = [r for r in filas if r["dia"].startswith("2025")]
    a, b = (x.replace("-", "") for x in VENTANA_S35E)
    fs35 = [r for r in f26 if a <= r["dia"] <= b]
    res = {"2026 (01-09 a 01-12)": resumen(f26, "2026"), "ventana S35e (21-09 a 24-11-2026)": resumen(fs35, "S35e"),
           "2025 (01-09 a 01-12), referencia": resumen(f25, "2025")}
    nr = res["ventana S35e (21-09 a 24-11-2026)"]
    if nr["con_rumbo"] >= 20 and nr["p_binomial"] is not None and nr["p_binomial"] < 0.01:
        lectura = "ALCANZA"
    elif nr["con_rumbo"] >= 10:
        lectura = "PARCIAL"
    else:
        lectura = "NO ALCANZA"
    if not lb_pasa:
        lectura += " (línea base roja NO PASA: no decidible si es 'no la ve')"
    out = {"criterio": "criterio.md", "umbrales": FA, "controles": len(ctr), "pasos": len(gr),
           "linea_base_roja": {"dias_planchon_detalle": lb, "evaluables": len(ev_lb), "vistos": vistos,
                               "pasa": lb_pasa, "planchon_por_grupo": pl_total},
           "resumen": res, "lectura": lectura, "dias_chillan": filas}
    os.makedirs(RES, exist_ok=True)
    out["qa_min"] = QA_MIN / 100.0
    json.dump(out, open(os.path.join(RES, salida), "w", encoding="utf-8"), ensure_ascii=False,
              indent=1, default=lambda o: None if o is None else float(o))
    print(json.dumps(res, ensure_ascii=False, indent=1))
    print("LECTURA:", lectura)


if __name__ == "__main__":
    main()
