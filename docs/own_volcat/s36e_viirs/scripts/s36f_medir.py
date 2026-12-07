r"""S36f: sector fijo SSE de Chillán (T1) y cuña angosta a lo largo del viento (T2). Implementa criterio_s36f.md.

Por qué: en S36e el cuarto de ±45° alrededor del viento GFS diluía la pluma. La pluma de Chillán va casi siempre al E y
SE, así que un sector fijo donde suele ir no depende del rumbo del GFS. T2 prueba la cuña angosta con un error de rumbo
realista en la pluma sintética.

Modos (orden del criterio §3 y §7):
  --poder   2025: poder de T1 y T2 y línea base roja -> resultados/s36f_poder.json   (commit antes de --medir)
  --medir   2026: T1 (y T2 si tiene poder)             -> resultados/s36f_resultado.json
"""
import json
import math
import os
import sys
import time
from collections import defaultdict
from datetime import datetime

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s36e_comun as C  # noqa: E402
import s36e_medir as M  # noqa: E402

RES = os.path.join(os.path.dirname(AQUI), "resultados")

# ---------- criterio_s36f.md ----------
R_SEC = (5.0, 25.0)
SECTOR_FIJO = 3                  # índice del sector [135°, 180°) en bordes múltiplos de 45° desde el N
MIN_CELDAS_SECTOR = 30
ANCHO_FRANJA = 3.0               # km
FRANJA_T1 = (3.0, 25.0)
DELTAS = (0.5, 1.0)
NDIV, NPERM_POD, NPERM = 500, 2000, 10000
SEMILLA = 0
# T2
CUNA, R_T2 = 15.0, (3.0, 20.0)
MIN_CELDAS_CUNA = 40
ERROR_RUMBO = 30.0
DIAS_T2 = 33
NBOOT_T2 = 500
CENTRO_SECTOR = 157.5


def cargar(volcan):
    meta, c = M.cargar_cubo(volcan)
    u, info = M.utiles(meta, c)
    A, reg = M.anomalia(meta, c, u)
    pas = [i for i in range(len(meta)) if u[i] and reg[i]]
    return meta, c, A, pas


def sectores(A, r, az):
    """Medias de A′ en los 8 sectores (bordes en múltiplos de 45°) entre 5 y 25 km, y la máscara de cada uno."""
    k = (az // 45.0).astype(int) % 8
    dentro = (r >= R_SEC[0]) & (r <= R_SEC[1]) & np.isfinite(A)
    masks = [dentro & (k == s) for s in range(8)]
    if min(m.sum() for m in masks) < MIN_CELDAS_SECTOR:
        return None, None
    return np.array([A[m].mean() for m in masks]), masks


def franja(x, y, th, ancho=ANCHO_FRANJA, rr=FRANJA_T1):
    ux, uy = math.sin(math.radians(th)), math.cos(math.radians(th))
    a = x * ux + y * uy
    p = np.abs(-x * uy + y * ux)
    return (a >= rr[0]) & (a <= rr[1]) & (p <= ancho / 2)


def por_pasada(volcan, con_sintetica=False, solo=None):
    """Por pasada usable: año, día, E, R y (si se pide) G = cuánto baja E por kelvin de pluma sintética."""
    meta, c, A, pas = cargar(volcan)
    out = []
    for i in pas:
        t = meta[i][1]
        if solo is not None and t.year != solo:
            continue
        r, az = M.geometria_pasada(c, i)
        sm, masks = sectores(A[i], r, az)
        if sm is None:
            continue
        otros = np.delete(sm, SECTOR_FIJO)
        E = float(sm[SECTOR_FIJO] - otros.mean())
        orden = np.argsort(sm)
        R = int(SECTOR_FIJO in orden[:2])
        G = 0.0
        th, V = M.viento(str(t.year), datetime(t.year, t.month, t.day), t.hour + t.minute / 60.0, volcan)
        if con_sintetica and np.isfinite(th) and V >= M.V_MIN:
            x, y = M.corregidas(c, i)
            P = franja(x, y, th)
            f = np.array([P[m].mean() for m in masks])
            G = float(f[SECTOR_FIJO] - np.delete(f, SECTOR_FIJO).mean())
        out.append({"anio": t.year, "dia": f"{t:%Y-%m-%d}", "E": E, "R": R, "G": G, "th": float(th), "V": float(V)})
    return out


def por_dia(pasadas, anio, delta=0.0, excluir=()):
    d = defaultdict(list)
    for p in pasadas:
        if p["anio"] == anio and p["dia"] not in excluir:
            d[p["dia"]].append(p)
    return {k: {"E": float(np.mean([p["E"] - delta * p["G"] for p in v])), "R": float(np.mean([p["R"] for p in v])),
                "n": len(v)} for k, v in d.items()}


def p_labels(a, b, nperm, rng):
    """p de una cola de mean(a) − mean(b) ≤ observado, permutando etiquetas entre días."""
    a, b = np.asarray(a), np.asarray(b)
    obs = a.mean() - b.mean()
    todo = np.r_[a, b]
    na = len(a)
    idx = np.argsort(rng.random((nperm, len(todo))), axis=1)
    pa = todo[idx[:, :na]].mean(1)
    pb = todo[idx[:, na:]].mean(1)
    return float(obs), float((1 + np.sum(pa - pb <= obs)) / (nperm + 1))


def p_signo(d, nperm, rng):
    d = np.asarray(d)
    obs = d.mean()
    s = rng.choice([-1.0, 1.0], size=(nperm, len(d)))
    return float(obs), float((1 + np.sum((s * d).mean(1) <= obs)) / (nperm + 1))


# ---------- T2: cuña angosta ----------
def matriz_t2(volcan, anio, rng_err):
    meta, c, A, dias, idx, geo, info = M.preparar(volcan, anio)
    nd = len(dias)
    Mx = np.full((nd, nd), np.nan)
    F = np.full((nd, nd), np.nan)
    for d in range(nd):
        lst = idx.get(d, [])
        if not lst:
            continue
        pre = []
        for i in lst:
            t = meta[i][1]
            hd = t.hour + t.minute / 60.0
            r, az = geo[i]
            x, y = M.corregidas(c, i)
            thd, Vd = M.viento(anio, dias[d], hd, volcan)
            P = franja(x, y, thd + rng_err.normal(0, ERROR_RUMBO), rr=R_T2) if np.isfinite(thd) and Vd >= M.V_MIN \
                else np.zeros(r.shape, bool)
            pre.append((i, hd, r, az, P))
        for e in range(nd):
            Ds, Fs = [], []
            for i, hd, r, az, P in pre:
                th, V = M.viento(anio, dias[e], hd, volcan)
                if not (np.isfinite(th) and V >= M.V_MIN):
                    continue
                cor = (r >= R_T2[0]) & (r <= R_T2[1]) & np.isfinite(A[i])
                S = cor & (M.angdif(az, th) <= CUNA)
                B = cor & (M.angdif(az, th + 180.0) <= CUNA)
                if S.sum() < MIN_CELDAS_CUNA or B.sum() < MIN_CELDAS_CUNA:
                    continue
                Ds.append(A[i][S].mean() - A[i][B].mean())
                Fs.append(P[S].mean() - P[B].mean())
            if Ds:
                Mx[d, e] = np.mean(Ds)
                F[d, e] = np.mean(Fs)
    return Mx, F, dias


def poder():
    rng = np.random.default_rng(SEMILLA)
    ch = por_pasada("chillan", con_sintetica=True, solo=2025)    # 2026 no se toca antes del commit del poder
    an = por_pasada("antuco", solo=2025)
    ch25 = {dl: por_dia(ch, 2025, dl) for dl in (0.0,) + DELTAS}
    an25 = por_dia(an, 2025)
    dias = sorted(ch25[0.0])
    out = {"t1": {"dias_2025": len(dias), "G_medio_por_pasada": float(np.mean([p["G"] for p in ch if p["anio"] == 2025]))}}
    res = {dl: [] for dl in (0.0,) + DELTAS}
    for k in range(NDIV):
        perm = rng.permutation(dias)
        a, b = perm[:len(dias) // 2], perm[len(dias) // 2:]
        for dl in (0.0,) + DELTAS:
            ea = [ch25[dl][x]["E"] for x in a]
            eb = [ch25[0.0][x]["E"] for x in b]
            _, pa = p_labels(ea, eb, NPERM_POD, rng)
            par = [ch25[dl][x]["E"] - an25[x]["E"] for x in a if x in an25]
            _, pp = p_signo(par, NPERM_POD, rng)
            res[dl].append((pa, pp))
    for dl in DELTAS:
        r = np.array(res[dl])
        out["t1"][f"poder_{dl}"] = float(np.mean((r[:, 0] <= 0.05) & (r[:, 1] <= 0.05)))
        out["t1"][f"poder_{dl}_solo_anio"] = float(np.mean(r[:, 0] <= 0.05))
        out["t1"][f"poder_{dl}_solo_par"] = float(np.mean(r[:, 1] <= 0.05))
        out["t1"][f"corrimiento_E_dia_{dl}"] = float(np.mean([ch25[dl][x]["E"] - ch25[0.0][x]["E"] for x in dias]))
    r0 = np.array(res[0.0])
    out["t1"]["lb_i_nulo_frac_p05"] = float(np.mean(r0[:, 0] <= 0.05))
    par25 = [ch25[0.0][x]["E"] - an25[x]["E"] for x in dias if x in an25]
    obs, p_par25 = p_signo(par25, NPERM, rng)
    out["t1"]["lb_ii_par_2025"] = {"dias": len(par25), "T": obs, "p": p_par25}
    out["t1"]["sd_E_dia_2025"] = float(np.std([ch25[0.0][x]["E"] for x in dias]))
    out["t1"]["linea_base_ok"] = bool(out["t1"]["lb_i_nulo_frac_p05"] <= 0.09 and p_par25 > 0.05)
    out["t1"]["instrumento_vivo"] = bool(out["t1"]["poder_1.0"] >= 0.8)
    print("T1", out["t1"], flush=True)

    # T2
    Mx, F, dias2 = matriz_t2("chillan", "2025", np.random.default_rng(SEMILLA + 1))
    filas = np.flatnonzero(np.isfinite(Mx).any(1))
    out["t2"] = {"dias_2025": int(len(filas)), "F_diag_medio": float(np.nanmean(np.diag(F)))}
    for dl in DELTAS:
        Md = Mx - dl * np.nan_to_num(F)
        Md[~np.isfinite(Mx)] = np.nan
        hits = 0
        for b in range(NBOOT_T2):
            fb = rng.choice(filas, size=DIAS_T2, replace=True)
            _, pb, _ = M.prueba(Md[np.ix_(fb, fb)], NPERM_POD, rng, np.arange(DIAS_T2))
            hits += pb <= 0.05
        out["t2"][f"poder_{dl}"] = hits / NBOOT_T2
    ps = []
    for k in range(200):
        fb = rng.choice(filas, size=DIAS_T2, replace=True)
        pi = rng.permutation(DIAS_T2)
        _, pr, _ = M.prueba(Mx[np.ix_(fb, fb[pi])], NPERM_POD, rng, np.arange(DIAS_T2))
        ps.append(pr)
    out["t2"]["nulo_frac_p05"] = float(np.mean(np.array(ps) <= 0.05))
    out["t2"]["instrumento_vivo"] = bool(out["t2"]["poder_1.0"] >= 0.8)
    print("T2", out["t2"], flush=True)
    with open(os.path.join(RES, "s36f_poder.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


def medir():
    rng = np.random.default_rng(SEMILLA)
    pod = json.load(open(os.path.join(RES, "s36f_poder.json"), encoding="utf-8"))
    out = {}
    if not (pod["t1"]["linea_base_ok"] and pod["t1"]["instrumento_vivo"]):
        out["t1"] = {"rotulo": "NO SE ABRE 2026 (línea base o instrumento, criterio_s36f §3)"}
    else:
        porv = {v: por_pasada(v) for v in C.VOLCANES}
        d = {(v, a): por_dia(porv[v], a, excluir=M.FUERA_2026) for v in C.VOLCANES for a in (2025, 2026)}
        e26 = [x["E"] for x in d[("chillan", 2026)].values()]
        e25 = [x["E"] for x in d[("chillan", 2025)].values()]
        T_anio, p_anio = p_labels(e26, e25, NPERM, rng)
        par = [d[("chillan", 2026)][k]["E"] - d[("antuco", 2026)][k]["E"] for k in d[("chillan", 2026)]
               if k in d[("antuco", 2026)]]
        T_par, p_par = p_signo(par, NPERM, rng)
        t1 = {"dias_2026": len(e26), "dias_2025": len(e25), "dias_par": len(par), "T_anio": T_anio, "p_anio": p_anio,
              "T_par": T_par, "p_par": p_par,
              "E_medio": {f"{v}_{a}": float(np.mean([x["E"] for x in d[(v, a)].values()])) for v, a in d},
              "R_frac": {f"{v}_{a}": float(np.mean([x["R"] for x in d[(v, a)].values()])) for v, a in d}}
        for v in ("antuco", "longavi"):
            ta, pa = p_labels([x["E"] for x in d[(v, 2026)].values()], [x["E"] for x in d[(v, 2025)].values()], NPERM, rng)
            t1[f"{v}_2026_vs_2025"] = {"T": ta, "p": pa}
        pw = pod["t1"]["poder_0.5"]
        if p_anio <= 0.05 and p_par <= 0.05:
            rot = "VE EL SECTOR"
        elif p_anio > 0.20 and pw >= 0.8:
            rot = "NO SE DISTINGUE"
        elif p_anio > 0.05 and pw < 0.5:
            rot = "SIN PODER"
        else:
            rot = "NO DECIDIBLE"
        t1["rotulo"] = rot
        # §5: lectura con el viento (informativa)
        hacia, lejos = [], []
        porch = defaultdict(list)
        for p in porv["chillan"]:
            if p["anio"] == 2026 and p["dia"] not in M.FUERA_2026 and np.isfinite(p["th"]) and p["V"] >= M.V_MIN:
                porch[p["dia"]].append(p)
        for k, v in porch.items():
            us = np.mean([q["V"] * math.sin(math.radians(q["th"])) for q in v])
            vs = np.mean([q["V"] * math.cos(math.radians(q["th"])) for q in v])
            thm = math.degrees(math.atan2(us, vs)) % 360
            dd = abs((thm - CENTRO_SECTOR + 180) % 360 - 180)
            e = float(np.mean([q["E"] for q in v]))
            if dd <= 45:
                hacia.append(e)
            elif dd > 90:
                lejos.append(e)
        if len(hacia) >= 3 and len(lejos) >= 3:
            dif, pv = p_labels(hacia, lejos, NPERM, rng)
        else:
            dif, pv = float("nan"), float("nan")
        t1["viento"] = {"dias_hacia": len(hacia), "dias_lejos": len(lejos), "E_hacia": float(np.mean(hacia)) if hacia
                        else None, "E_lejos": float(np.mean(lejos)) if lejos else None, "dif": dif, "p": pv}
        t1["E_dia_chillan_2026"] = d[("chillan", 2026)]
        t1["E_dia_chillan_2025"] = d[("chillan", 2025)]
        out["t1"] = t1
        print("T1", {k: v for k, v in t1.items() if not k.startswith("E_dia")}, flush=True)
    if not pod["t2"]["instrumento_vivo"]:
        out["t2"] = {"rotulo": "SIN PODER (no se abre 2026, criterio_s36f §6)", "poder_1.0": pod["t2"]["poder_1.0"]}
    else:
        r2 = {}
        for v, a in (("chillan", "2026"), ("chillan", "2025"), ("antuco", "2026"), ("longavi", "2026")):
            Mx, _, dias = matriz_t2(v, a, np.random.default_rng(SEMILLA + 1))
            for dd in range(len(dias)):
                if f"{dias[dd]:%Y-%m-%d}" in M.FUERA_2026:
                    Mx[dd, :] = np.nan
            filas = np.flatnonzero(np.isfinite(Mx).any(1))
            T, p, Ts = M.prueba(Mx, NPERM, rng, filas)
            r2[f"{v}_{a}"] = {"dias": int(np.isfinite(np.diag(Mx)).sum()), "T": float(T), "p": p,
                              "efecto": float(T - np.nanmean(Ts))}
        p26, p25 = r2["chillan_2026"]["p"], r2["chillan_2025"]["p"]
        pA, pL = r2["antuco_2026"]["p"], r2["longavi_2026"]["p"]
        pw = pod["t2"]["poder_0.5"]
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
        r2["rotulo"] = rot
        out["t2"] = r2
    print("T2", out["t2"], flush=True)
    with open(os.path.join(RES, "s36f_resultado.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    os.makedirs(RES, exist_ok=True)
    t0 = time.time()
    if "--poder" in sys.argv:
        poder()
    if "--medir" in sys.argv:
        medir()
    print(f"{time.time() - t0:.0f} s")
