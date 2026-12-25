r"""S38c: ¿el rumbo más frío de la corona sigue al viento? Implementa criterio_rumbo_primavera_2026-12-08.md.

Por qué así: si hay pluma, el frío de la diferencia 11 menos 12 µm se va hacia donde el viento lleva la ceniza; si lo
frío es el depósito, la nieve o el relieve, apunta siempre al mismo lado, haga el viento lo que haga. Por eso la cifra
es el ángulo entre el rumbo más frío del día y el viento del día, y el nulo es el viento de otro día.

Modos (orden del criterio §3):
  poder   sólo Chillán 2025: poder con pluma sintética y nulo calibrado -> resultados/s38c_poder.json (commit antes)
  medir   primavera 2026 y controles, más lo informativo -> resultados/s38c_resultado.json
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
import s38_camaras as K  # noqa: E402

S, M, F, C = K.S, K.M, K.S.F, K.C
RES = K.RES
NPERM, NPERM_POD, NBOOT, NNULO, SEMILLA = 10000, 2000, 500, 200, 0
N_DIAS = 33
DELTAS = (0.5, 1.0)
ERROR_RUMBO = 30.0


def perfiles(volcan, w, modo, delta=0.0, rng_err=None):
    """Por día: (θ_frío, θ_viento). θ_frío = mínimo de la media de c(θ) de las pasadas usables del día."""
    S.usar(modo)
    meta, c = S.cargar(volcan)
    u, info = M.utiles(meta, c)
    A, reg = S.anomalia(meta, c, u)
    porday = defaultdict(list)
    for i, (_, t) in enumerate(meta):
        if not (S.en_ventana(t, w) and u[i] and reg[i]):
            continue
        dia = datetime(t.year, t.month, t.day)
        th, V = M.viento(w, dia, t.hour + t.minute / 60.0, volcan)
        Ai = A[i]
        if delta and np.isfinite(th) and V >= M.V_MIN:
            x, y = M.corregidas(c, i)
            Ai = Ai - delta * F.franja(x, y, th + rng_err.normal(0, ERROR_RUMBO), rr=K.COR)
        r, az = M.geometria_pasada(c, i)
        cor = (r >= K.COR[0]) & (r <= K.COR[1]) & np.isfinite(Ai)
        cs = np.full(len(K.RUMBOS), np.nan)
        if cor.sum() >= K.MIN_CELDAS:
            m0 = Ai[cor].mean()
            for k, thk in enumerate(K.RUMBOS):
                cu = cor & (M.angdif(az, thk) <= K.MEDIA_CUNA)
                if cu.sum() >= K.MIN_CELDAS:
                    cs[k] = Ai[cu].mean() - m0
        porday[f"{dia:%Y-%m-%d}"].append((cs, th, V))
    out = {}
    for d, lst in porday.items():
        perf = np.nanmean(np.stack([x[0] for x in lst]), axis=0)
        vs = [(V * math.sin(math.radians(th)), V * math.cos(math.radians(th))) for _, th, V in lst
              if np.isfinite(th) and V >= M.V_MIN]
        if not np.isfinite(perf).any() or not vs:
            continue
        tv = math.degrees(math.atan2(np.mean([a for a, _ in vs]), np.mean([b for _, b in vs]))) % 360
        out[d] = (float(K.RUMBOS[np.nanargmin(perf)]), tv)
    return out


def q_p(tf, tv, nperm, rng):
    tf, tv = np.asarray(tf), np.asarray(tv)
    Q = float(np.median(M.angdif(tf, tv)))
    idx = np.argsort(rng.random((nperm, len(tv))), axis=1)
    Qs = np.median(M.angdif(tf[None, :], tv[idx]), axis=1)
    return Q, float((1 + np.sum(Qs <= Q)) / (nperm + 1)), float(np.median(Qs))


def poder():
    rng = np.random.default_rng(SEMILLA)
    out = {"n_dias": N_DIAS}
    base = perfiles("chillan", "2025", "primavera")
    dias = sorted(base)
    out["dias_2025"] = len(dias)
    for dl in DELTAS:
        pf = perfiles("chillan", "2025", "primavera", dl, np.random.default_rng(SEMILLA + 1))
        dd = sorted(pf)
        hits = 0
        for b in range(NBOOT):
            sel = rng.choice(len(dd), size=N_DIAS, replace=True)
            _, p, _ = q_p([pf[dd[k]][0] for k in sel], [pf[dd[k]][1] for k in sel], NPERM_POD, rng)
            hits += p <= 0.05
        out[f"poder_{dl}"] = hits / NBOOT
        print("delta", dl, out[f"poder_{dl}"], flush=True)
    ps = []
    for b in range(NNULO):
        sel = rng.choice(len(dias), size=N_DIAS, replace=True)
        ps.append(q_p([base[dias[k]][0] for k in sel], [base[dias[k]][1] for k in sel], NPERM_POD, rng)[1])
    out["nulo_frac_p05"] = float(np.mean(np.array(ps) <= 0.05))
    out["instrumento_vivo"] = bool(out["poder_1.0"] >= 0.8)
    out["nulo_ok"] = bool(out["nulo_frac_p05"] <= 0.09)
    out["calculado"] = f"{datetime.utcnow():%Y-%m-%dT%H:%MZ}"
    print(out, flush=True)
    with open(os.path.join(RES, "s38c_poder.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


def grupo(volcan, w, modo, excluir=()):
    pf = perfiles(volcan, w, modo)
    dd = [d for d in sorted(pf) if d not in excluir]
    if len(dd) < 5:
        return {"dias": len(dd)}, pf
    Q, p, qn = q_p([pf[d][0] for d in dd], [pf[d][1] for d in dd], NPERM, np.random.default_rng(SEMILLA))
    dif = M.angdif(np.array([pf[d][0] for d in dd]), np.array([pf[d][1] for d in dd]))
    return {"dias": len(dd), "Q_grados": Q, "Q_nulo": qn, "p": p, "frac_a_30": float(np.mean(dif <= 30))}, pf


def medir():
    pod = json.load(open(os.path.join(RES, "s38c_poder.json"), encoding="utf-8"))
    out = {}
    if not (pod["instrumento_vivo"] and pod["nulo_ok"]):
        out["rotulo"] = "NO SE MIDE 2026 (instrumento no vivo o nulo descalibrado, criterio §3)"
    else:
        r = {}
        r["chillan_2026"], pf26 = grupo("chillan", "2026", "primavera", excluir=M.FUERA_2026)
        for v, a in (("chillan", "2025"), ("antuco", "2026"), ("longavi", "2026"), ("antuco", "2025"),
                     ("longavi", "2025")):
            r[f"{v}_{a}"], _ = grupo(v, a, "primavera")
        p26 = r["chillan_2026"]["p"]
        ctrl = [r["chillan_2025"]["p"], r["antuco_2026"]["p"], r["longavi_2026"]["p"]]
        pw = pod["poder_0.5"]
        if p26 <= 0.05 and min(ctrl) > 0.10:
            rot = "SIGUE AL VIENTO"
        elif p26 <= 0.05 and min(ctrl) <= 0.05:
            rot = "NO SEPARA"
        elif p26 > 0.20 and pw >= 0.8:
            rot = "NO SIGUE"
        elif p26 > 0.05 and pw < 0.5:
            rot = "SIN PODER"
        else:
            rot = "NO DECIDIBLE"
        out["rotulo"] = rot
        out["grupos"] = r
        out["dias_excluidos"] = {d: {"rumbo_frio": pf26[d][0], "viento": pf26[d][1]} for d in M.FUERA_2026 if d in pf26}
        out["dias_chillan_2026"] = {d: {"rumbo_frio": v[0], "viento": round(v[1], 1)} for d, v in sorted(pf26.items())}
        for w in ("A", "B"):
            out[f"verano_chillan_{w}"], _ = grupo("chillan", w, "verano")
    out["calculado"] = f"{datetime.utcnow():%Y-%m-%dT%H:%MZ}"
    print(json.dumps({k: v for k, v in out.items() if k != "dias_chillan_2026"}, ensure_ascii=False, indent=1),
          flush=True)
    with open(os.path.join(RES, "s38c_resultado.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


# ---------- S38d: invierno (criterio_invierno_2026-12-09.md) ----------
NS_INV = (20, 25, 30, 35, 40, 45, 50)


def poder_invierno():
    """Sólo Chillán I25 (sin pluma): poder por n y nulo calibrado. Se commitea antes de armar el cubo de I26."""
    for w in ("I25",):
        S.armar(w)
    rng = np.random.default_rng(SEMILLA)
    base = perfiles("chillan", "I25", "invierno")
    dias = sorted(base)
    out = {"dias_I25": len(dias), "poder": {}}
    pfs = {dl: perfiles("chillan", "I25", "invierno", dl, np.random.default_rng(SEMILLA + 1)) for dl in DELTAS}
    for n in NS_INV:
        for dl in DELTAS:
            dd = sorted(pfs[dl])
            hits = 0
            for b in range(NBOOT):
                sel = rng.choice(len(dd), size=n, replace=True)
                _, p, _ = q_p([pfs[dl][dd[k]][0] for k in sel], [pfs[dl][dd[k]][1] for k in sel], NPERM_POD, rng)
                hits += p <= 0.05
            out["poder"][f"n{n}_d{dl}"] = hits / NBOOT
        print(n, {k: v for k, v in out["poder"].items() if k.startswith(f"n{n}_")}, flush=True)
    ps = []
    for b in range(NNULO):
        sel = rng.choice(len(dias), size=len(dias), replace=True)
        ps.append(q_p([base[dias[k]][0] for k in sel], [base[dias[k]][1] for k in sel], NPERM_POD, rng)[1])
    out["nulo_n"] = len(dias)
    out["nulo_frac_p05"] = float(np.mean(np.array(ps) <= 0.05))
    out["nulo_ok"] = bool(out["nulo_frac_p05"] <= 0.09)
    out["calculado"] = f"{datetime.utcnow():%Y-%m-%dT%H:%MZ}"
    print(out, flush=True)
    with open(os.path.join(RES, "s38d_poder.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


def medir_invierno():
    pod = json.load(open(os.path.join(RES, "s38d_poder.json"), encoding="utf-8"))
    S.armar("I26")                       # exige s38d_poder.json commiteado
    out = {}
    r = {}
    r["chillan_I26"], pf26 = grupo("chillan", "I26", "invierno")
    n26 = r["chillan_I26"]["dias"]
    usables = [n for n in NS_INV if n <= n26]
    if not usables:
        out["rotulo"] = f"NO DECIDIBLE (pocos días: {n26} < 20)"
    else:
        pw5, pw1 = pod["poder"][f"n{usables[-1]}_d0.5"], pod["poder"][f"n{usables[-1]}_d1.0"]
        out["poder_que_decide"] = {"n": usables[-1], "poder_0.5": pw5, "poder_1.0": pw1}
        for v, w in (("chillan", "I25"), ("longavi", "I26"), ("antuco", "I25"), ("antuco", "I26"), ("longavi", "I25")):
            r[f"{v}_{w}"], _ = grupo(v, w, "invierno")
        p26 = r["chillan_I26"]["p"]
        ctrl = [r["chillan_I25"]["p"], r["longavi_I26"]["p"]]
        vivo = pw1 >= 0.8 and pod["nulo_ok"]
        if not vivo and p26 > 0.05:
            rot = "SIN PODER"
        elif not vivo:
            rot = "SIN PODER (instrumento no vivo, aunque p26 salga chico)"
        elif p26 <= 0.05 and min(ctrl) > 0.10:
            rot = "SIGUE AL VIENTO"
        elif p26 <= 0.05 and min(ctrl) <= 0.05:
            rot = "NO SEPARA"
        elif p26 > 0.20 and pw5 >= 0.8:
            rot = "NO SIGUE"
        elif p26 > 0.05 and pw5 < 0.5:
            rot = "SIN PODER"
        else:
            rot = "NO DECIDIBLE"
        out["rotulo"] = rot
        p38c = json.load(open(os.path.join(RES, "s38c_resultado.json"), encoding="utf-8"))["grupos"]["chillan_2026"]["p"]
        chi = -2 * (math.log(p38c) + math.log(p26))
        out["fisher_S38c_I26"] = {"p_S38c": p38c, "p": math.exp(-chi / 2) * (1 + chi / 2)}
    out["grupos"] = r
    out["dias_chillan_I26"] = {d: {"rumbo_frio": v[0], "viento": round(v[1], 1)} for d, v in sorted(pf26.items())}
    out["calculado"] = f"{datetime.utcnow():%Y-%m-%dT%H:%MZ}"
    print(json.dumps({k: v for k, v in out.items() if k != "dias_chillan_I26"}, ensure_ascii=False, indent=1),
          flush=True)
    with open(os.path.join(RES, "s38d_resultado.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    t0 = time.time()
    {"poder": poder, "medir": medir, "poder_invierno": poder_invierno,
     "medir_invierno": medir_invierno}[sys.argv[1]]()
    print(f"{time.time() - t0:.0f} s")
