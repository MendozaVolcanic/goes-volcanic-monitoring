r"""S36e: ¿la diferencia M15 menos M16 de VIIRS (750 m) gira con el viento en Chillán 2026? Implementa criterio.md.

Es la prueba de S35e (rotación con el viento, nulo = el viento de otro día) con el píxel de VIIRS en vez del de
GOES-19. Por qué VIIRS: S36c mostró que a 2 km la pluma cubre a lo más un tercio del píxel y el ruido propio del píxel
de cordillera manda; a 750 m (unos 1,0 km a 50° de ángulo de vista) una franja de 1,5 a 2 km de ancho llena píxeles
enteros. Lo que se pierde: VIIRS pasa de dos a cinco veces por la tarde, no cada 10 minutos.

Modos (en este orden, criterio §10):
  --cubo     arma la grilla por volcán y pasada (D:\goes_notas\s36\s36e\cubo_<volcan>.npz)
  --paso0    días con viento y pasada útil, por rumbo (resultados/s36e_paso0.json)
  --poder    pluma sintética en Chillán 2025 y calibración del nulo (resultados/s36e_poder.json)
  --medir    Chillán 2026 y los tres controles (resultados/s36e_resultado.json)
"""
import glob
import json
import math
import os
import sys
import time
import warnings
from collections import defaultdict
from datetime import datetime, timedelta

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore", RuntimeWarning)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s36e_comun as C  # noqa: E402

RES = os.path.join(os.path.dirname(AQUI), "resultados")

# ---------- parámetros del criterio (§3 a §6) ----------
VZA_MAX = 50.0                       # grados, en la cumbre
Z_PLUMA = 4500.0                     # m, paralaje (la de S35e)
COR_IN, COR_OUT = 3.0, 20.0          # corona, km (posiciones corregidas)
ANI_IN, ANI_OUT = 20.0, 40.0         # anillo de compuerta y de corrección regional (sin corregir)
SECTOR = 45.0
MIN_CELDAS_CUARTO = 100
BT_NUBE_ALTA = 250.0
R5_NUBE, NDSI_NUBE, FRAC_NUBE = 0.30, 0.30, 0.30
MIN_ANILLO_REG = 200
MIN_COSTUMBRE = 10
V_MIN = 3.0
NIVELES = (650.0, 600.0, 550.0)
HORAS_GFS = (12, 15, 18, 21)
GFS = {"2025": r"D:\goes_notas\s31\s31d\gfs", "2026": r"D:\goes_notas\s27\s27a\gfs"}
VENT = {"2025": (datetime(2025, 9, 21), 62), "2026": (datetime(2026, 9, 21), 65)}
FUERA_2026 = {"2026-10-25", "2026-11-08"}    # mañanas con verdad fina: fuera de T (decisión del 03-12)
NPERM, SEMILLA = 10000, 0
DELTAS = (0.25, 0.5, 1.0)
NBOOT, NPERM_BOOT = 500, 2000
PLUMA_SEC, PLUMA_R = 15.0, (3.0, 12.0)

N, GX, GY = C.N, C.GX, C.GY               # grilla de s36e_comun: 0,75 km hasta 40 km, x al E, y al N
GR = np.hypot(GX, GY)


# ---------- viento: s34d_medir.leer_gfs / viento_cubo, mismas capas y misma interpolación ----------
def rumbo(u, v):
    return np.degrees(np.arctan2(u, v)) % 360, np.hypot(u, v)


def bilineal(lat, lon, campo, la0, lo0):
    lat, lon = np.asarray(lat), np.asarray(lon)
    js = np.argsort(lat)
    i = int(np.clip(np.searchsorted(np.sort(lat), la0) - 1, 0, len(lat) - 2))
    i0, i1 = js[i], js[i + 1]
    fy = (la0 - lat[i0]) / (lat[i1] - lat[i0])
    j = int(np.clip(np.searchsorted(lon, lo0) - 1, 0, len(lon) - 2))
    fx = (lo0 - lon[j]) / (lon[j + 1] - lon[j])
    c = campo
    return (1 - fy) * ((1 - fx) * c[i0, j] + fx * c[i0, j + 1]) + fy * ((1 - fx) * c[i1, j] + fx * c[i1, j + 1])


_GFS = {}


def leer_gfs(anio, h, la0, lo0):
    k = (anio, h, la0, lo0)
    if k in _GFS:
        return _GFS[k]
    f = os.path.join(GFS[anio], f"gfst1_{h:%Y%m%d%H}.npz")
    r = None
    if os.path.exists(f):
        z = np.load(f)
        m = np.isin(z["p"], NIVELES)
        assert m.sum() == 3, z["p"]
        u, v = z["u"][m].mean(0), z["v"][m].mean(0)
        lo = z["lon"]
        lo0_ = lo0 % 360 if lo.max() > 180 else lo0
        r = (float(bilineal(z["lat"], lo, u, la0, lo0_)), float(bilineal(z["lat"], lo, v, la0, lo0_)))
    _GFS[k] = r
    return r


def viento(anio, dia, hora_dec, volcan):
    """θ (hacia dónde sopla) y V en la cumbre, lineal entre las horas GFS que encierran la hora; NaN si falta."""
    la0, lo0 = C.VOLCANES[volcan]
    if not 12.0 <= hora_dec <= 21.0:
        return np.nan, np.nan
    h0 = min(18, 3 * int(hora_dec // 3))
    w = (hora_dec - h0) / 3.0
    a = leer_gfs(anio, dia + timedelta(hours=h0), la0, lo0)
    b = leer_gfs(anio, dia + timedelta(hours=h0 + 3), la0, lo0)
    if w == 0 and a is not None:
        u, v = a
    elif a is not None and b is not None:
        u, v = (1 - w) * a[0] + w * b[0], (1 - w) * a[1] + w * b[1]
    else:
        return np.nan, np.nan
    return rumbo(u, v)


# ---------- §3: grilla por volcán y pasada ----------
def armar_cubo():
    """Junta las grillas por pasada (las arma s36e_bajar.py con s36e_comun.grillar) en un cubo por volcán."""
    archivos = sorted(glob.glob(os.path.join(C.CROP, "*_dia.npz")))
    print(f"{len(archivos)} archivos de día", flush=True)
    for volcan in C.VOLCANES:
        meta, campos = [], defaultdict(list)
        for f in archivos:
            z = np.load(f)
            if f"{volcan}_bt15" not in z.files:
                continue
            t = datetime.strptime(str(z["t"])[:19], "%Y-%m-%dT%H:%M:%S")
            meta.append((str(z["plat"]), t.isoformat()))
            for k, _ in C.CAMPOS_GRILLA:
                campos[k].append(C.decodificar(k, z[f"{volcan}_{k}"]))
        arr = {k: np.stack(v) for k, v in campos.items()}
        np.savez_compressed(os.path.join(C.TRABAJO, f"cubo_{volcan}.npz"), meta=np.array(meta), **arr)
        print(volcan, len(meta), "pasadas grilladas", flush=True)


# ---------- §3: compuerta, costumbre, anomalía ----------
def cargar_cubo(volcan):
    z = np.load(os.path.join(C.TRABAJO, f"cubo_{volcan}.npz"))
    meta = [(p, datetime.fromisoformat(t)) for p, t in z["meta"]]
    return meta, {k: z[k] for k in z.files if k != "meta"}


def utiles(meta, c):
    """Pasadas usables (§3): cumbre a VZA ≤ 50°, cobertura, compuerta de nubes del anillo."""
    c0 = (N - 1) // 2
    ani = (GR >= ANI_IN) & (GR <= ANI_OUT)
    cor = GR <= COR_OUT
    nube = (c["bt15"] < BT_NUBE_ALTA) | ((c["r5"] > R5_NUBE) & ((c["r5"] - c["r10"]) / (c["r5"] + c["r10"]) < NDSI_NUBE))
    hay = np.isfinite(c["bt15"])
    cob_cor = hay[:, cor].mean(1)
    cob_ani = hay[:, ani].mean(1)
    fnube = (nube & hay)[:, ani].sum(1) / np.maximum(hay[:, ani].sum(1), 1)
    vza = c["vza"][:, c0, c0]
    u = (vza <= VZA_MAX) & (cob_cor >= 0.9) & (cob_ani >= 0.7) & (fnube <= FRAC_NUBE)
    return u, {"vza": vza, "cob_cor": cob_cor, "cob_ani": cob_ani, "fnube": fnube, "nube": nube}


def anomalia(meta, c, u):
    """A' (§3): BTD menos la mediana de la celda en las pasadas usables de 2025 (sin el propio día si es de 2025),
    menos el ajuste lineal por cota en el anillo 20-40 km (celdas sin nube)."""
    btd = (c["bt15"] - c["bt16"]).astype(np.float64)
    btd[c["bt15"] < BT_NUBE_ALTA] = np.nan
    dia = np.array([t.date() for _, t in meta])
    anio = np.array([t.year for _, t in meta])
    base = u & (anio == 2025)
    A = np.full(btd.shape, np.nan)
    cost_all = np.nanmedian(np.where(base[:, None, None], btd, np.nan), axis=0)
    n_all = np.isfinite(btd[base]).sum(0)
    cost_all[n_all < MIN_COSTUMBRE] = np.nan
    for i in range(len(meta)):
        if anio[i] == 2025:
            m = base & (dia != dia[i])
            cst = np.nanmedian(btd[m], axis=0)
            cst[np.isfinite(btd[m]).sum(0) < MIN_COSTUMBRE] = np.nan
        else:
            cst = cost_all
        A[i] = btd[i] - cst
    _, info = utiles(meta, c)
    ani = (GR >= ANI_IN) & (GR <= ANI_OUT)
    reg_ok = np.zeros(len(meta), bool)
    for i in range(len(meta)):
        m = ani & np.isfinite(A[i]) & np.isfinite(c["h"][i]) & ~info["nube"][i]
        if m.sum() < MIN_ANILLO_REG:
            continue
        X = np.c_[np.ones(m.sum()), c["h"][i][m] / 1000.0]
        coef, *_ = np.linalg.lstsq(X, A[i][m], rcond=None)
        A[i] = A[i] - (coef[0] + coef[1] * c["h"][i] / 1000.0)
        reg_ok[i] = True
    return A, reg_ok


def corregidas(c, i):
    """Posición corregida por paralaje a Z_PLUMA: lo que está a esa altura se ve corrido lejos del satélite; se
    devuelve hacia el satélite (sensor_azimuth = acimut del sensor visto desde el píxel, verificado en la línea base
    (e))."""
    s = np.maximum(Z_PLUMA - c["h"][i], 0.0) / 1000.0 * np.tan(np.radians(c["vza"][i]))
    az = np.radians(c["vaz"][i])
    return GX + s * np.sin(az), GY + s * np.cos(az)


def geometria_pasada(c, i):
    x, y = corregidas(c, i)
    r = np.hypot(x, y)
    az = np.degrees(np.arctan2(x, y)) % 360
    return r, az


def angdif(a, b):
    return np.abs((a - b + 180.0) % 360.0 - 180.0)


# ---------- §4: la matriz M[d, e] ----------
def preparar(volcan, anio):
    meta, c = cargar_cubo(volcan)
    u, info = utiles(meta, c)
    A, reg_ok = anomalia(meta, c, u)
    t0, nd = VENT[anio]
    dias = [t0 + timedelta(days=k) for k in range(nd)]
    idx = defaultdict(list)
    for i, (_, t) in enumerate(meta):
        if t.year == int(anio) and u[i] and reg_ok[i]:
            d = (datetime(t.year, t.month, t.day) - t0).days
            if 0 <= d < nd:
                idx[d].append(i)
    geo = {i: geometria_pasada(c, i) for v in idx.values() for i in v}
    return meta, c, A, dias, idx, geo, info


def matriz(volcan, anio, deltas=()):
    """M[d, e] (y, para la pluma sintética, F[d, e]): D_día del día d con el viento del día e."""
    meta, c, A, dias, idx, geo, info = preparar(volcan, anio)
    nd = len(dias)
    M = np.full((nd, nd), np.nan)
    F = np.full((nd, nd), np.nan)
    th_e = {}
    for d in range(nd):
        for i in idx.get(d, []):
            t = meta[i][1]
            hd = t.hour + t.minute / 60.0
            for e in range(nd):
                th_e[(i, e)] = viento(anio, dias[e], hd, volcan)
    for d in range(nd):
        if not idx.get(d):
            continue
        for e in range(nd):
            Ds, Fs = [], []
            for i in idx[d]:
                th, V = th_e[(i, e)]
                if not (np.isfinite(th) and V >= V_MIN):
                    continue
                r, az = geo[i]
                cor = (r >= COR_IN) & (r <= COR_OUT) & np.isfinite(A[i])
                S = cor & (angdif(az, th) <= SECTOR)
                B = cor & (angdif(az, th + 180.0) <= SECTOR)
                if S.sum() < MIN_CELDAS_CUARTO or B.sum() < MIN_CELDAS_CUARTO:
                    continue
                Ds.append(A[i][S].mean() - A[i][B].mean())
                # pluma sintética del día d (viento propio del día d en esta pasada)
                thd, _ = th_e[(i, d)]
                if np.isfinite(thd):
                    P = (r >= PLUMA_R[0]) & (r <= PLUMA_R[1]) & (angdif(az, thd) <= PLUMA_SEC)
                    Fs.append(P[S].mean() - P[B].mean())
                else:
                    Fs.append(np.nan)
            if Ds:
                M[d, e] = np.mean(Ds)
                F[d, e] = np.nanmean(Fs) if np.isfinite(Fs).any() else np.nan
    return M, F, dias, idx


def prueba(M, nperm, rng, filas=None):
    """p de una cola (§4): T = media de la diagonal; T* = media de M[d, π(d)] sobre los d con dato."""
    nd = M.shape[0]
    filas = np.arange(nd) if filas is None else filas
    T = np.nanmean(M[filas, filas])
    tot = 0
    Ts = np.empty(nperm)
    for k in range(nperm):
        pi = rng.permutation(len(filas))
        Ts[k] = np.nanmean(M[filas, filas[pi]])
    tot = np.sum(Ts <= T)
    return T, float((1 + tot) / (nperm + 1)), Ts


def resumen(M, dias, excluir=()):
    ev = np.array([np.isfinite(M[d, d]) and f"{dias[d]:%Y-%m-%d}" not in excluir for d in range(len(dias))])
    con_viento = np.array([np.isfinite(M[d]).any() for d in range(len(dias))])
    return ev, con_viento


def correr(volcan, anio, rng, excluir=()):
    M, F, dias, idx = matriz(volcan, anio)
    for d in range(len(dias)):
        if f"{dias[d]:%Y-%m-%d}" in excluir:
            M[d, :] = np.nan
    ev, _ = resumen(M, dias, excluir)
    filas = np.flatnonzero(np.isfinite(M).any(1))
    T, p, Ts = prueba(M, NPERM, rng, filas)
    np.savez_compressed(os.path.join(C.TRABAJO, f"nulo_{volcan}_{anio}.npz"), T=T, Ts=Ts, M=M)
    return {"volcan": volcan, "anio": anio, "dias_evaluables": int(ev.sum()), "pasadas": int(sum(len(v) for v in
            idx.values())), "T": float(T), "nulo_media": float(np.nanmean(Ts)), "nulo_sd": float(np.nanstd(Ts)),
            "efecto": float(T - np.nanmean(Ts)), "z": float((T - np.nanmean(Ts)) / np.nanstd(Ts)), "p": p,
            "D_dia": {f"{dias[d]:%Y-%m-%d}": float(M[d, d]) for d in range(len(dias)) if np.isfinite(M[d, d])}}, M


# ---------- modos ----------
def paso0():
    out = {}
    for volcan in C.VOLCANES:
        for anio in VENT:
            meta, c, A, dias, idx, geo, info = preparar(volcan, anio)
            n_ok, fuera_se, cuad = 0, 0, defaultdict(int)
            for d, lst in idx.items():
                if anio == "2026" and f"{dias[d]:%Y-%m-%d}" in FUERA_2026:
                    continue
                us, vs = [], []
                for i in lst:
                    t = meta[i][1]
                    th, V = viento(anio, dias[d], t.hour + t.minute / 60.0, volcan)
                    if np.isfinite(th) and V >= V_MIN:
                        us.append(V * math.sin(math.radians(th)))
                        vs.append(V * math.cos(math.radians(th)))
                if not us:
                    continue
                n_ok += 1
                th_m = math.degrees(math.atan2(np.mean(us), np.mean(vs))) % 360
                fuera_se += not (90.0 <= th_m <= 180.0)
                cuad[["N", "E", "S", "O"][int(((th_m + 45) % 360) // 90)]] += 1
            out[f"{volcan}_{anio}"] = {"dias_con_pasada_util": len(idx), "dias_con_viento": n_ok,
                                       "fuera_del_SE": fuera_se, "por_cuadrante": dict(cuad),
                                       "pasadas_utiles": int(sum(len(v) for v in idx.values()))}
            print(volcan, anio, out[f"{volcan}_{anio}"], flush=True)
    ch26, ch25 = out["chillan_2026"], out["chillan_2025"]
    out["decision"] = ("PASA" if ch26["dias_con_viento"] >= 25 and ch26["fuera_del_SE"] >= 8 and
                       ch25["dias_con_viento"] >= 25 and ch25["fuera_del_SE"] >= 8 else
                       "NO DECIDIBLE (pocos rumbos o pocos días)")
    with open(os.path.join(RES, "s36e_paso0.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(out["decision"])


def poder():
    rng = np.random.default_rng(SEMILLA)
    M, F, dias, idx = matriz("chillan", "2025")
    filas = np.flatnonzero(np.isfinite(M).any(1))
    out = {"dias": int(len(filas)), "poder": {}}
    for dl in DELTAS:
        Md = M - dl * np.nan_to_num(F)
        Md[~np.isfinite(M)] = np.nan
        T0, p0, Ts0 = prueba(Md, 2000, rng, filas)
        hits = 0
        for b in range(NBOOT):
            fb = rng.choice(filas, size=len(filas), replace=True)
            Mb = Md[np.ix_(fb, fb)]
            _, pb, _ = prueba(Mb, NPERM_BOOT, rng, np.arange(len(fb)))
            hits += pb <= 0.05
        out["poder"][str(dl)] = {"poder": hits / NBOOT, "T": float(T0), "corrimiento_T": float(T0 - np.nanmean(
            np.diag(M)[filas])), "p_muestra": p0}
        print("delta", dl, out["poder"][str(dl)], flush=True)
    # línea base roja (c): viento de otro día al azar, 200 veces
    ps = []
    for k in range(200):
        pi = rng.permutation(len(filas))
        while np.any(pi == np.arange(len(filas))):
            pi = rng.permutation(len(filas))
        Mr = M[np.ix_(filas, filas[pi])]
        _, pr, _ = prueba(Mr, NPERM_BOOT, rng, np.arange(len(filas)))
        ps.append(pr)
    out["nulo_calibrado_frac_p05"] = float(np.mean(np.array(ps) <= 0.05))
    out["instrumento_vivo"] = out["poder"]["1.0"]["poder"] >= 0.8
    out["nulo_ok"] = out["nulo_calibrado_frac_p05"] <= 0.09
    with open(os.path.join(RES, "s36e_poder.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "poder"}))


def medir():
    rng = np.random.default_rng(SEMILLA)
    pod = json.load(open(os.path.join(RES, "s36e_poder.json"), encoding="utf-8"))
    lb = json.load(open(os.path.join(RES, "s36e_lineabase.json"), encoding="utf-8"))
    if not lb["pasa_todo"]:
        raise SystemExit("línea base roja (a, b o e) no pasa: criterio §9, no se mide sin enmienda")
    if not pod["instrumento_vivo"]:
        raise SystemExit("poder con δ = 1,0 K bajo 0,8: criterio §6, no se mide 2026 sin enmienda")
    res = {}
    for volcan, anio in (("chillan", "2026"), ("chillan", "2025"), ("antuco", "2026"), ("longavi", "2026"),
                         ("antuco", "2025"), ("longavi", "2025")):
        r, _ = correr(volcan, anio, rng, FUERA_2026 if anio == "2026" else ())
        res[f"{volcan}_{anio}"] = r
        print(volcan, anio, {k: v for k, v in r.items() if k != "D_dia"}, flush=True)
    p26, p25 = res["chillan_2026"]["p"], res["chillan_2025"]["p"]
    pA, pL = res["antuco_2026"]["p"], res["longavi_2026"]["p"]
    pw = pod["poder"]["0.5"]["poder"]
    if p26 <= 0.05 and min(p25, pA, pL) > 0.10:
        rot = "SIGUE AL VIENTO"
    elif p26 <= 0.05 and min(p25, pA, pL) <= 0.05:
        rot = "NO SEPARA (meteorología)"
    elif p26 > 0.20 and pw >= 0.8:
        rot = "NO SIGUE"
    elif p26 > 0.05 and pw < 0.5:
        rot = "SIN PODER"
    else:
        rot = "NO DECIDIBLE"
    res["rotulo"] = rot
    res["poder_05"] = pw
    with open(os.path.join(RES, "s36e_resultado.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print("RÓTULO:", rot)


def fino():
    """§7, informativo: las pasadas usables del 25-10 y del 08-11-2026; A′ medio en el sector 180-225°, 3-15 km,
    contra las 12 rotaciones de 30° del mismo sector en la misma pasada (rango 1 = la más fría)."""
    meta, c = cargar_cubo("chillan")
    u, info = utiles(meta, c)
    A, reg_ok = anomalia(meta, c, u)
    out = {}
    for fecha in ("2026-10-25", "2026-11-08"):
        filas = []
        for i, (plat, t) in enumerate(meta):
            if f"{t:%Y-%m-%d}" != fecha:
                continue
            r, az = geometria_pasada(c, i)
            vals = []
            for k in range(12):
                a0 = (180.0 + 30.0 * k) % 360
                m = (r >= 3) & (r <= 15) & np.isfinite(A[i]) & (angdif(az, a0 + 22.5) <= 22.5)
                vals.append(float(A[i][m].mean()) if m.sum() >= 30 else np.nan)
            rango = int(1 + np.sum(np.array(vals[1:]) < vals[0])) if np.isfinite(vals[0]) else None
            th, V = viento("2026", datetime(t.year, t.month, t.day), t.hour + t.minute / 60.0, "chillan")
            filas.append({"plat": plat, "hora": f"{t:%H:%M}", "usable": bool(u[i] and reg_ok[i]),
                          "vza": float(info["vza"][i]), "fraccion_nube_anillo": float(info["fnube"][i]),
                          "viento_hacia": float(th), "V": float(V), "sector_180_225": vals[0], "rango_de_12": rango,
                          "rotaciones": vals})
            np.save(os.path.join(C.TRABAJO, f"fino_A_{fecha}_{plat}_{t:%H%M}.npy"), A[i])
        out[fecha] = filas
        print(fecha, [{k: v for k, v in f.items() if k != "rotaciones"} for f in filas], flush=True)
    with open(os.path.join(RES, "s36e_fino.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    os.makedirs(RES, exist_ok=True)
    if "--fino" in sys.argv:
        fino()
    t0 = time.time()
    if "--cubo" in sys.argv:
        armar_cubo()
    if "--paso0" in sys.argv:
        paso0()
    if "--poder" in sys.argv:
        poder()
    if "--medir" in sys.argv:
        medir()
    print(f"{time.time() - t0:.0f} s")
