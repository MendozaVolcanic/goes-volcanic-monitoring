r"""S34a (vía 3b de S33): qué percentil de 2025 alcanza los 4 cuadros con verdad fina (Landsat 8 del 25-10 y Sentinel-2
del 08-11-2026) y cuánto cuesta por día en 2025 y en los días de 2026 sin VOLCAT.
Implementa criterio_2026-12-02.md (commit ec2094e, empujado antes de calcular un solo valor con otro percentil).

Por qué así: el detector congelado S26a da 0 de 4 en esos cuadros (hallazgo 952). Con cuatro cuadros siempre se puede
forzar un percentil que los alcance; lo que decide es lo que cuesta en el año tranquilo y si los días de 2026 en que
VOLCAT no dibujó nada se encienden igual (la cumbre 2026 está corrida 0,2 K, hallazgo 901). Importa s25a_medir y
s23_medir sin cambiarlos; el percentil se cambia con el atributo PCT_U de s22b_medir, que es el que leen sus umbrales.

Uso: python -I -B s34a_medir.py   (unos 8 a 10 min; escribe resultados/s34a_resultado.json)
"""
import csv
import hashlib
import json
import os
import sys
import time
import warnings

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore", RuntimeWarning)
AQUI = os.path.dirname(os.path.abspath(__file__))
OV = os.path.abspath(os.path.join(AQUI, "..", ".."))
RES = os.path.join(os.path.dirname(AQUI), "resultados")
sys.path.insert(0, os.path.join(OV, "s25a_crater", "scripts"))
import s25a_medir as Z  # noqa: E402
S23, B, M, H24 = Z.S, Z.B, Z.M, Z.H24

# ---------- parámetros del criterio ----------
QS = [4.75, 5.0, 7.5, 10.0, 12.5, 15.0, 17.5, 20.0, 25.0, 30.0, 35.0, 40.0, 50.0]
FRANJA = range(78, 101)                       # 13:00 a 16:40 UTC
MIN_EV_DIA = 6
VERDAD = [("2026-10-25", "14:20", (43, 44)), ("2026-10-25", "14:30", (43, 44)),
          ("2026-11-08", "14:40", (44, 46)), ("2026-11-08", "14:50", (44, 46))]
SIN_V = ["2026-10-20", "2026-10-21", "2026-10-23", "2026-10-26", "2026-10-30", "2026-10-31", "2026-11-01",
         "2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-06", "2026-11-09", "2026-11-17",
         "2026-11-19", "2026-11-23"]
CORRIMIENTO = 0.20
W_RANGO = 6                                   # ±60 min
FIRMAS, N_POD, SEMILLA, N_INY = (0.33, 0.97), 200, 0, 2
BARATO, CARO = 0.10, 0.30
TABLA26 = r"D:\goes_notas\s26\s26a\tabla_2026.csv"
SECO_S25A = 0.032005819239861795


def con_pct(q, f, *a, **k):
    viejo = B.PCT_U
    B.PCT_U = q
    try:
        return f(*a, **k)
    finally:
        B.PCT_U = viejo


def por_dia(F, ev, franja=FRANJA):
    fr = list(franja)
    e = int(ev[fr].sum())
    return (e >= MIN_EV_DIA), bool(F[fr].any()), e, int((F & ev)[fr].sum())


def rotulo_costo(c1):
    if c1 is None:
        return None
    return "BARATO" if c1 <= BARATO else ("CARO" if c1 <= CARO else "INÚTIL")


def rotulo_2026(c1, c2):
    if c1 is None or c2 is None:
        return None
    return "ENCIENDE 2026" if (c2 >= 2 * c1 and c2 >= c1 + 0.20) else "2026 COMO 2025"


def rotulo_esp(rangos):
    r = [x for x in rangos if x is not None]
    if not r:
        return None
    if len(r) == len(rangos) and max(r) <= 0.10:
        return "SE DISTINGUE DE 2026"
    if float(np.median(r)) > 0.25:
        return "NO SE DISTINGUE DE 2026"
    return "INTERMEDIO"


def _r(x, n=5):
    return None if (x is None or not np.isfinite(x)) else round(float(x), n)


def main():
    t0 = time.time()
    out = {"criterio": "criterio_2026-12-02.md (ec2094e)"}
    # ================= Parte A: la zona, como S25a =================
    btd25 = np.load(Z._npy("r25_btd"), mmap_mode="r")
    acm25 = np.load(Z._npy("r25_acm"))
    hay25 = np.isfinite(btd25[:, :, Z.ZONA[0]])
    est25 = Z.costumbre(acm25, hay25)
    FD25, DIN25 = Z.nubes(acm25, est25)
    G25 = FD25 <= B.G_MAX
    USA25 = G25 & H24.despejada("chillan", acm25) & hay25
    btd25 = np.asarray(btd25)
    bctrl = Z.base(btd25, USA25, Z.CTRL)
    C25 = Z.regional(btd25, DIN25, bctrl)
    IZ = np.arange(len(Z.ZONA))
    Z25 = np.ascontiguousarray(btd25[:, :, Z.ZONA])
    del btd25
    BZ = np.array([Z.base(Z25, USA25, IZ, excl=d) for d in range(Z.NR)])
    SR, _ = Z.tabla_S(Z25, C25, BZ, G25)
    print(f"2025 zona lista en {time.time() - t0:.0f} s", flush=True)
    est26 = np.load(Z.ESTAT26)
    assert hashlib.sha256(est26.tobytes()).hexdigest()[:16] == Z.SHA_ESTAT26
    btd26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_btd.npy")), np.load(Z._npy("n26_btd"))])
    acm26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_acm.npy")), np.load(os.path.join(B.TRAB, "nuevo_acm.npy"))])
    FD26, DIN26 = Z.nubes(acm26, est26)
    G26 = FD26 <= B.G_MAX
    C26 = Z.regional(btd26, DIN26, bctrl)
    bz = Z.base(Z25, USA25, IZ)
    ST, _ = Z.tabla_S(btd26[:, :, Z.ZONA], C26, bz, G26)
    del btd26
    CL = B.clases()
    sinv = [B.dia_idx(x) for x in SIN_V]
    assert all(not (CL[d] == "P").any() and not (CL[d] == "otro").any() and (CL[d] == "N").any() for d in sinv)
    ver = [(B.dia_idx(f), M.slot(h), px) for f, h, px in VERDAD]
    print(f"2026 zona lista en {time.time() - t0:.0f} s", flush=True)

    # ---------- línea base roja (§6.1) ----------
    tab = {(r["dia"], r["hora"]): r for r in csv.DictReader(open(TABLA26, encoding="utf-8"))}
    U475 = con_pct(4.75, Z.umbral, SR)
    roja = {"zona": []}
    for (f, h, _), (d, s, _) in zip(VERDAD, ver):
        r = tab[(f, h)]
        roja["zona"].append({"cuadro": f"{f} {h}", "S": _r(ST[d, s]), "S_tabla": float(r["S_z"]),
                             "U": _r(U475[s]), "U_tabla": float(r["U_z"])})
        assert abs(ST[d, s] - float(r["S_z"])) < 1e-3 and abs(U475[s] - float(r["U_z"])) < 1e-3, roja
    nF = nE = 0
    for d in range(Z.NR):
        UL = con_pct(5.0, Z.umbral, SR, excl=d)
        ULp = con_pct(5.0, Z.umbral, SR, excl=d - 1) if d else None
        F, ev = Z.disparos(SR, d, UL, ULp)
        nF += int(F.sum())
        nE += int(ev.sum())
    roja["zona_seco_q5"] = nF / nE
    assert abs(nF / nE - SECO_S25A) < 1e-9, roja
    print("línea base roja de la zona OK", flush=True)

    # ---------- barrido ----------
    def medir_q(q, corr=0.0):
        ULs = [con_pct(q, Z.umbral, SR, excl=d) for d in range(Z.NR)]
        U = con_pct(q, Z.umbral, SR)
        c1 = {"dias_ev": 0, "dias_on": 0, "cuadros_ev": 0, "cuadros_F": 0, "dia_ent_ev": 0, "dia_ent_on": 0}
        for d in range(Z.NR):
            F, ev = Z.disparos(SR, d, ULs[d], ULs[d - 1] if d else None)
            okd, on, e, nf = por_dia(F, ev)
            c1["cuadros_ev"] += e
            c1["cuadros_F"] += nf
            if okd:
                c1["dias_ev"] += 1
                c1["dias_on"] += on
            okt, ont, _, _ = por_dia(F, ev, range(144))
            if okt:
                c1["dia_ent_ev"] += 1
                c1["dia_ent_on"] += ont
        STc = ST + corr
        c2 = {"dias_ev": 0, "dias_on": 0, "por_dia": {}}
        for d in sinv:
            F, ev = Z.disparos(STc, d, U)
            okd, on, e, nf = por_dia(F, ev)
            c2["por_dia"][B.fecha(d)] = [e, nf]
            if okd:
                c2["dias_ev"] += 1
                c2["dias_on"] += on
        alc = []
        for d, s, _ in ver:
            F, ev = Z.disparos(STc, d, U)
            alc.append(B.alcanzado(F, ev, s)[1])
        C1 = c1["dias_on"] / c1["dias_ev"] if c1["dias_ev"] else None
        C2 = c2["dias_on"] / c2["dias_ev"] if c2["dias_ev"] else None
        return {"q": q, "U_verdad": [_r(U[s]) if U[s] is not None else None for _, s, _ in ver],
                "alcanzados": [bool(a) for a in alc], "n_alcanzados": int(sum(alc)),
                "dias_alcanzados": int(any(alc[:2])) + int(any(alc[2:])),
                "C1": C1, "C1_detalle": c1, "C2": C2, "C2_detalle": c2,
                "C1_por_cuadro": c1["cuadros_F"] / c1["cuadros_ev"] if c1["cuadros_ev"] else None,
                "C1_dia_entero": c1["dia_ent_on"] / c1["dia_ent_ev"] if c1["dia_ent_ev"] else None}, ULs

    barrido, ULq = [], {}
    for q in QS:
        r, ULq[q] = medir_q(q)
        barrido.append(r)
        print(f"q {q:5.2f}: alcanzados {r['alcanzados']}  C1 {r['C1']:.3f} ({r['C1_detalle']['dias_on']}/"
              f"{r['C1_detalle']['dias_ev']})  C2 {r['C2']}  ({r['C2_detalle']['dias_on']}/{r['C2_detalle']['dias_ev']})",
              flush=True)
    qstar, modo = None, None
    for r in barrido:
        if r["n_alcanzados"] == 4:
            qstar, modo = r["q"], "4 de 4"
            break
    if qstar is None:
        for r in barrido:
            if r["dias_alcanzados"] == 2:
                qstar, modo = r["q"], "(2 días)"
                break
    # especificidad: rango de S de cada cuadro con verdad entre los días de 2026 sin VOLCAT a ±60 min
    esp = []
    for d, s, _ in ver:
        v = np.array([ST[x, y] for x in sinv for y in range(144) if M.dslot(y, s) <= W_RANGO and np.isfinite(ST[x, y])])
        esp.append(None if not np.isfinite(ST[d, s]) or v.size == 0 else float((v <= ST[d, s]).mean()))
    rng25 = []
    for d, s, _ in ver:
        v = np.array([SR[x, y] for x in range(Z.NR) for y in range(144) if M.dslot(y, s) <= W_RANGO and np.isfinite(SR[x, y])])
        rng25.append(float((v <= ST[d, s]).mean()))
    A = {"barrido": barrido, "q_estrella": qstar, "modo": modo,
         "S_verdad": [_r(ST[d, s]) for d, s, _ in ver],
         "rango_en_2025": rng25, "rango_en_2026_sin_VOLCAT": esp}
    if qstar is None:
        A["rotulo"] = "NO ALCANZABLE"
    else:
        rq = next(r for r in barrido if r["q"] == qstar)
        A["rotulo"] = rotulo_costo(rq["C1"]) + ("" if modo == "4 de 4" else " (2 días)")
        A["rotulo_2026"] = rotulo_2026(rq["C1"], rq["C2"])
        rc, _ = medir_q(qstar, CORRIMIENTO)
        A["C2c_corrimiento_quitado"] = {"C2": rc["C2"], "detalle": rc["C2_detalle"], "alcanzados": rc["alcanzados"]}
    A["rotulo_especificidad"] = rotulo_esp(esp)
    # poder (informativo), en la franja de mañana de 2025
    poder = {}
    for q in sorted({4.75, qstar if qstar is not None else 50.0}):
        rng = np.random.default_rng(SEMILLA)
        ULs = ULq[q]
        pares = [(d, s) for d in range(Z.NR) for s in FRANJA if s - 1 in FRANJA and np.isfinite(SR[d, s])
                 and np.isfinite(SR[d, s - 1]) and ULs[d][s] is not None and ULs[d][s - 1] is not None]
        elig = rng.choice(len(pares), size=min(N_POD, len(pares)), replace=False)
        poder[str(q)] = {}
        for firma in FIRMAS:
            hits = 0
            for i in elig:
                d, s = pares[i]
                px = rng.choice(len(Z.ZONA), size=N_INY, replace=False)
                ok = True
                for x in (s - 1, s):
                    a = (Z25[d, x] - BZ[d, x] - C25[d, x]).copy()
                    a[px] -= firma
                    v, _ = Z.estadistico(a)
                    ok &= bool(np.isfinite(v) and v <= ULs[d][x])
                hits += ok
            poder[str(q)][str(firma)] = hits / len(elig)
        poder[str(q)]["pares"] = len(elig)
    A["poder_franja"] = poder
    out["A_zona"] = A
    out["linea_base_roja"] = roja
    print("Parte A:", json.dumps({k: v for k, v in A.items() if k != "barrido"}, ensure_ascii=False), flush=True)

    # ================= Parte B: el anillo en los píxeles de la verdad =================
    D = S23.Detector(ref="2025", con_blanco=True, estat_blanco=est26)
    AP = np.asarray(M.AP)
    D._U = {}
    U475a = con_pct(4.75, D.umbral, None)[0]
    for f, h, rr in (("2026-11-08", "14:40", None), ("2026-11-08", "14:50", None)):
        d, s = B.dia_idx(f), M.slot(h)
        r = tab[(f, h)]
        roja.setdefault("anillo", []).append({"cuadro": f"{f} {h}", "S": _r(D.ST[d, s]), "S_tabla": float(r["S_a"]),
                                              "U": _r(U475a[s]), "U_tabla": float(r["U_a"])})
        assert abs(D.ST[d, s] - float(r["S_a"])) < 1e-3 and abs(U475a[s] - float(r["U_a"])) < 1e-3, roja
    print("línea base roja del anillo OK", flush=True)
    B0 = D.base(None)
    A25 = np.full(D.mmR.shape, np.nan, np.float32)            # (62, 144, NA) con la base sin el día
    for d in range(Z.NR):
        A25[d] = D.mmR[d] - D.base(d)
    A26 = D.mmT - B0[None]
    G25a, G26a = D.GATER, D.GATET
    dist = np.array([float(Z.C29.DIST.ravel()[i]) for i in AP])

    def ref_slot(j, s, A_, G_, dias):
        dd = np.asarray(list(dias))
        ys = np.array([y for y in range(144) if M.dslot(y, s) <= W_RANGO])
        v = A_[dd[:, None], ys[None, :], j]
        return v[G_[dd[:, None], ys[None, :]] & np.isfinite(v)]

    def umbral_px(j, q):
        """T(h) de un píxel: cuantil q de sus a de 2025 a ±60 min (todos los días; para 2026)."""
        T = np.full(144, np.nan)
        for s in FRANJA:
            v = ref_slot(j, s, A25, G25a, range(Z.NR))
            if v.size >= 8:
                T[s] = np.quantile(v, q)
        return T

    def costo_px(js_qs, A_, G_, dias, T_por_dia=None):
        """Fracción de días evaluables con disparo (a <= T en dos cuadros seguidos) en algún píxel de js."""
        ev_d = on_d = 0
        for d in dias:
            ev = np.zeros(144, bool)
            F = np.zeros(144, bool)
            for j, T in js_qs:
                Tj = T if T_por_dia is None else T_por_dia[(j, d)]
                for s in FRANJA:
                    ok = G_[d, s] and np.isfinite(A_[d, s, j]) and np.isfinite(Tj[s])
                    ev[s] |= ok
                    if ok and s - 1 in FRANJA and G_[d, s - 1] and np.isfinite(A_[d, s - 1, j]) and np.isfinite(Tj[s - 1]):
                        F[s] |= bool(A_[d, s, j] <= Tj[s] and A_[d, s - 1, j] <= Tj[s - 1])
            okd, on, _, _ = por_dia(F, ev)
            ev_d += okd
            on_d += okd and on
        return (on_d / ev_d if ev_d else None), on_d, ev_d

    Bres = []
    for dia in ("2026-10-25", "2026-11-08"):
        cu = [(B.dia_idx(f), M.slot(h), px) for f, h, px in VERDAD if f == dia]
        px = cu[0][2]
        j = int(np.flatnonzero(AP == px[0] * M.NX + px[1])[0])
        filas, qs_dia = [], []
        for d, s, _ in cu:
            a = float(A26[d, s, j])
            ref = ref_slot(j, s, A25, G25a, range(Z.NR))
            ref26 = ref_slot(j, s, A26, G26a, sinv)
            qb = float((ref <= a).mean()) if np.isfinite(a) and ref.size else None
            e26 = float((ref26 <= a).mean()) if np.isfinite(a) and ref26.size else None
            filas.append({"cuadro": f"{B.fecha(d)} {M.hhmm(s)}", "pixel": px, "a": _r(a), "compuerta_anillo": bool(G26a[d, s]),
                          "q_B": qb, "n_ref_2025": int(ref.size), "rango_2026_sin_VOLCAT": e26, "n_ref_2026": int(ref26.size),
                          "S_anillo": _r(D.ST[d, s]), "U_anillo_475": _r(U475a[s]) if U475a[s] is not None else None})
            if qb is not None:
                qs_dia.append(qb)
        res = {"dia": dia, "pixel": px, "cuadros": filas}
        if not qs_dia:
            res["rotulo"] = "SIN DATO"
        else:
            qd = max(qs_dia)
            T = umbral_px(j, qd)
            # 2025: base sin el día para a; el umbral con los 62 días (cuantil de cientos de valores; criterio §3)
            c1 = costo_px([(j, T)], A25, G25a, range(Z.NR))
            c2 = costo_px([(j, T)], A26, G26a, sinv)
            dispara = []
            for d, s, _ in cu:
                okp = all(np.isfinite(A26[d, x, j]) and np.isfinite(T[x]) for x in (s - 1, s))
                dispara.append(bool(okp and A26[d, s, j] <= T[s] and A26[d, s - 1, j] <= T[s - 1]))
            js10 = [int(k) for k in np.flatnonzero(dist <= 10.0)]
            c10 = costo_px([(k, umbral_px(k, qd)) for k in js10], A25, G25a, range(Z.NR))
            res.update({"q_B_dia": qd, "C1_B": c1[0], "C1_B_dias": c1[1:], "C2_B": c2[0], "C2_B_dias": c2[1:],
                        "dispara_en_verdad": dispara, "C1_B10": c10[0], "C1_B10_dias": c10[1:], "n_pix_10km": len(js10),
                        "rotulo": rotulo_costo(c1[0]), "rotulo_2026": rotulo_2026(c1[0], c2[0]),
                        "rotulo_especificidad": rotulo_esp([f["rango_2026_sin_VOLCAT"] for f in filas
                                                            if f["q_B"] is not None])})
        Bres.append(res)
        print("Parte B:", json.dumps(res, ensure_ascii=False), flush=True)
    out["B_anillo_pixel"] = Bres
    out["linea_base_roja"] = roja
    out["segundos"] = round(time.time() - t0)
    os.makedirs(RES, exist_ok=True)
    json.dump(out, open(os.path.join(RES, "s34a_resultado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("listo", out["segundos"], "s")


if __name__ == "__main__":
    main()
