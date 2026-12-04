r"""S34c: el píxel crudo cerca del cráter (4 a 10 km), sin máscara de borde y sin pareo por BT11.
Implementa criterio_2026-12-02.md (commit 8efee25, empujado antes de calcular un solo valor en estos píxeles).

Por qué así: el anillo congelado borró el píxel de la pluma en los cuatro cuadros con verdad fina (S34a): por estar junto
a "nube dinámica" el 25-10 y por quedarse sin controles de su misma BT11 el 08-11. Aquí cada píxel se compara consigo
mismo en 2025 (la cantidad A_p de la zona S25a: BTD propia menos su base de 2025, menos lo que cambió en la región a su
cota), sin borrar nada por la máscara de nubes en el píxel. El percentil se fija sólo con la falsa alarma diurna de 2025
por día, y se juzga contra la verdad fina y contra los días de 2026 sin VOLCAT, no contra VOLCAT.
Importa s25a_medir (base, nubes, costumbre, umbral, disparos, estadístico) sin cambiarlo.

Uso: python -I -B s34c_medir.py   (escribe resultados/s34c_resultado.json; registro en D:\goes_notas\s34\s34c_medir.log)
"""
import csv
import hashlib
import json
import os
import sys
import time
import warnings

import numpy as np
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore", RuntimeWarning)
AQUI = os.path.dirname(os.path.abspath(__file__))
OV = os.path.abspath(os.path.join(AQUI, "..", ".."))
RES = os.path.join(os.path.dirname(AQUI), "resultados")
sys.path.insert(0, os.path.join(OV, "s25a_crater", "scripts"))
import s25a_medir as Z  # noqa: E402
B, M, H24, C29 = Z.B, Z.M, Z.H24, Z.C29

# ---------- parámetros del criterio ----------
D_MIN, D_MAX = 4.0, 10.0
QS = [0.1, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0]
FRANJA = list(range(78, 127))                  # 13:00 a 21:00 UTC
MIN_EV_DIA, MIN_PIX = 6, 21
FA_MAX = 0.10
W_U = (6, 12, 18)                              # ±60, ±120, ±180 min (S22b)
MIN_POZO, MIN_DIAS, MAX_FRAC = 40, 5, 0.35
W_RANGO = 6
VERDAD = [("2026-10-25", "14:20"), ("2026-10-25", "14:30"), ("2026-11-08", "14:40"), ("2026-11-08", "14:50")]
SIN_V = ["2026-10-20", "2026-10-21", "2026-10-23", "2026-10-26", "2026-10-30", "2026-10-31", "2026-11-01",
         "2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-06", "2026-11-09", "2026-11-17",
         "2026-11-19", "2026-11-23"]
CORRIMIENTO = 0.20
FIRMAS, N_POD, SEMILLA = (0.5, 1.0), 200, 0
TABLA26 = r"D:\goes_notas\s26\s26a\tabla_2026.csv"
SECO_S25A = 0.032005819239861795
CUBO24 = r"D:\goes_notas\s29\s29b"             # cubo de S29b, armado con Z._leer desde la bajada de S25b

DIST = C29.DIST.ravel()
ZDEM = C29.ZDEM.ravel()
ZSET = set(int(i) for i in Z.ZONA)
COR = np.array([int(i) for i in np.flatnonzero((DIST > D_MIN) & (DIST <= D_MAX)) if int(i) not in ZSET])
PIX = np.concatenate([COR, Z.ZONA])            # corona primero, zona al final (sólo para la línea base roja)
NC = len(COR)
IZ_EN_PIX = np.arange(NC, len(PIX))


def vecinos():
    """Para cada píxel de la corona, sus índices (en COR) a distancia de grilla <= 1, incluido él mismo."""
    rc = np.array([divmod(int(i), M.NX) for i in COR])
    return [np.flatnonzero(np.abs(rc - rc[j]).max(1) <= 1) for j in range(NC)]


VEC = vecinos()


def regional_px(btd, DIN, bctrl, pix):
    """c_p(t) de Z.regional para cualquier lista de píxeles (Z.regional lo hace sólo para la zona)."""
    ctrl_p = [np.flatnonzero(np.abs(ZDEM[Z.CTRL] - ZDEM[p]) <= Z.COTA_M) for p in pix]
    nd_ = btd.shape[0]
    C = np.full((nd_, 144, len(pix)), np.nan, np.float32)
    for d in range(nd_):
        a = btd[d][:, Z.CTRL] - bctrl
        a[DIN[d]] = np.nan
        for j, idx in enumerate(ctrl_p):
            sub = a[:, idx]
            n = np.isfinite(sub).sum(1)
            C[d, :, j] = np.where(n >= Z.MIN_CTRL, np.nanmedian(sub, 1), np.nan)
    return C


def slots_ventana(s, w):
    x = np.abs(np.arange(144) - s) % 144
    return np.flatnonzero(np.minimum(x, 144 - x) <= w)


def umbrales_todos(A, EV, qs):
    """U[e, s, j, k]: percentil qs[k] del A del píxel j en los cuadros evaluados a ±60/120/180 min (la primera ventana
    con 40 valores, 5 días y ningún día con más del 35 %), sin el día e; e = nd es con todos los días."""
    nd_ = A.shape[0]
    Aev = np.where(EV[:, :, None], A[:, :, :NC], np.nan)
    U = np.full((nd_ + 1, 144, NC, len(qs)), np.nan)
    for s in range(144):
        hecho = np.zeros((nd_ + 1, NC), bool)
        for w in W_U:
            ys = slots_ventana(s, w)
            sub = Aev[:, ys, :]
            fin = np.isfinite(sub)
            n_dia = fin.sum(1)                                   # (nd, NC)
            for e in range(nd_ + 1):
                nde = n_dia.copy()
                rows = np.ones(nd_, bool)
                if e < nd_:
                    nde[e] = 0
                    rows[e] = False
                n = nde.sum(0)
                ok = (~hecho[e]) & (n >= MIN_POZO) & ((nde > 0).sum(0) >= MIN_DIAS) &                      (nde.max(0) / np.maximum(n, 1) <= MAX_FRAC)
                for j in np.flatnonzero(ok):
                    v = sub[rows, :, j]
                    U[e, s, j] = np.percentile(v[np.isfinite(v)], qs)
                hecho[e] |= ok
            if hecho.all():
                break
    return U


def bajo(A_d, EV_d, U_k):
    """b[s, j]: cuadro evaluado y A <= U."""
    return EV_d[:, None] & np.isfinite(A_d[:, :NC]) & np.isfinite(U_k) & (A_d[:, :NC] <= U_k)


def disparos_dia(b, b_prev_ult):
    """F[s] y el píxel que más baja: b[s, j] y b[s-1, vecino de j]. b_prev_ult = fila b del último cuadro del día previo."""
    F = np.zeros(144, bool)
    px = [None] * 144
    for s in range(144):
        prev = b[s - 1] if s else b_prev_ult
        if prev is None or not b[s].any() or not prev.any():
            continue
        js = [j for j in np.flatnonzero(b[s]) if prev[VEC[j]].any()]
        if js:
            F[s] = True
            px[s] = js
    return F, px


def dia_on(F, EV_d, franja=FRANJA):
    e = int(EV_d[franja].sum())
    return e >= MIN_EV_DIA, bool(F[franja].any())


def preparar(btd, acm, est, bz, bctrl):
    FD, DIN = Z.nubes(acm, est)
    G = FD <= B.G_MAX
    C = regional_px(btd, DIN, bctrl, PIX)
    X = btd[:, :, PIX]
    A = X - bz - C
    EV = G & (np.isfinite(A[:, :, :NC]).sum(2) >= MIN_PIX)
    return A, EV, G, C, DIN


def _r(x, n=5):
    return None if (x is None or not np.isfinite(x)) else round(float(x), n)


def main():
    t0 = time.time()
    out = {"criterio": "criterio_2026-12-02.md (8efee25)", "n_corona": NC,
           "corona": [list(divmod(int(i), M.NX)) for i in COR]}
    # ================= 2025 =================
    btd25 = np.load(Z._npy("r25_btd"), mmap_mode="r")
    acm25 = np.load(Z._npy("r25_acm"))
    hay25 = np.isfinite(btd25[:, :, Z.ZONA[0]])
    est25 = Z.costumbre(acm25, hay25)
    FD25, DIN25 = Z.nubes(acm25, est25)
    G25 = FD25 <= B.G_MAX
    USA25 = G25 & H24.despejada("chillan", acm25) & hay25
    btd25 = np.asarray(btd25)
    bctrl = Z.base(btd25, USA25, Z.CTRL)
    C25 = regional_px(btd25, DIN25, bctrl, PIX)
    # línea base roja (a): la corrección regional propia reproduce la de S25a en la zona
    Cz = Z.regional(btd25, DIN25, bctrl)
    assert np.array_equal(np.isnan(Cz), np.isnan(C25[:, :, IZ_EN_PIX])) and \
        np.allclose(np.nan_to_num(Cz), np.nan_to_num(C25[:, :, IZ_EN_PIX]), atol=1e-6), "regional_px != Z.regional"
    X25 = np.ascontiguousarray(btd25[:, :, PIX])
    IP = np.arange(len(PIX))
    BX = np.array([Z.base(X25, USA25, IP, excl=d) for d in range(Z.NR)])   # (62, 144, npix) sin el día
    bx = Z.base(X25, USA25, IP)
    A25 = X25 - BX - C25
    EV25 = G25 & (np.isfinite(A25[:, :, :NC]).sum(2) >= MIN_PIX)
    print(f"2025 listo en {time.time() - t0:.0f} s; evaluados {int(EV25.sum())} de {int(G25.sum())} con compuerta",
          flush=True)
    # línea base roja (b): S de la zona con estas A reproduce el ensayo en seco de S25a a q = 5
    SRz = np.full((Z.NR, 144), np.nan)
    for d in range(Z.NR):
        for s in range(144):
            if G25[d, s]:
                SRz[d, s] = Z.estadistico(A25[d, s, IZ_EN_PIX])[0]
    viejo = B.PCT_U
    B.PCT_U = 5.0
    nF = nE = 0
    ULz = [Z.umbral(SRz, excl=d) for d in range(Z.NR)]
    for d in range(Z.NR):
        F, ev = Z.disparos(SRz, d, ULz[d], ULz[d - 1] if d else None)
        nF += int(F.sum())
        nE += int(ev.sum())
    B.PCT_U = viejo
    roja = {"regional_px_igual_a_Z_regional": True, "seco_zona_q5": nF / nE}
    assert abs(nF / nE - SECO_S25A) < 1e-9, roja

    # ================= 2026 =================
    est26 = np.load(Z.ESTAT26)
    assert hashlib.sha256(est26.tobytes()).hexdigest()[:16] == Z.SHA_ESTAT26
    btd26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_btd.npy")), np.load(Z._npy("n26_btd"))])
    acm26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_acm.npy")), np.load(os.path.join(B.TRAB, "nuevo_acm.npy"))])
    A26, EV26, G26, _, _ = preparar(btd26, acm26, est26, bx, bctrl)
    del btd26
    CL = B.clases()
    sinv = [B.dia_idx(x) for x in SIN_V]
    ver = [(B.dia_idx(f), M.slot(h)) for f, h in VERDAD]
    tab = {(r["dia"], r["hora"]): r for r in csv.DictReader(open(TABLA26, encoding="utf-8"))}
    roja["zona_S_verdad"] = []
    for (f, h), (d, s) in zip(VERDAD, ver):
        Sz = Z.estadistico(A26[d, s, IZ_EN_PIX])[0] if G26[d, s] else np.nan
        roja["zona_S_verdad"].append({"cuadro": f"{f} {h}", "S": _r(Sz), "S_tabla": float(tab[(f, h)]["S_z"])})
        assert abs(Sz - float(tab[(f, h)]["S_z"])) < 1e-3, roja
    out["linea_base_roja"] = roja
    print("línea base roja OK", json.dumps(roja, ensure_ascii=False), flush=True)

    # ================= umbrales (todas las q a la vez) =================
    UT = umbrales_todos(A25, EV25, QS)
    U_all = UT[Z.NR]
    U_ex = [UT[d] for d in range(Z.NR)]
    print(f"umbrales listos en {time.time() - t0:.0f} s", flush=True)

    def fa25(k, shift=0.0):
        ev_d = on_d = 0
        bprev = None
        for d in range(Z.NR):
            b = bajo(A25[d] + shift, EV25[d], U_ex[d][:, :, k])
            bp = bajo(A25[d - 1] + shift, EV25[d - 1], U_ex[d - 1][:, :, k])[143] if d else None
            F, _ = disparos_dia(b, bp)
            ok, on = dia_on(F, EV25[d])
            ev_d += ok
            on_d += ok and on
        return on_d / ev_d if ev_d else None, on_d, ev_d

    def dias_blanco(A, EV, dias, k, shift=0.0):
        """F de cada día del año blanco con U de los 62 días de 2025."""
        Fs, Ps = {}, {}
        for d in dias:
            b = bajo(A[d] + shift, EV[d], U_all[:, :, k])
            bp = bajo(A[d - 1] + shift, EV[d - 1], U_all[:, :, k])[143] if d else None
            Fs[d], Ps[d] = disparos_dia(b, bp)
        return Fs, Ps

    barrido = []
    for k, q in enumerate(QS):
        f, on, ev = fa25(k)
        barrido.append({"q": q, "FA25": f, "dias_on": on, "dias_ev": ev})
        print(f"q {q:5.2f}: FA25 {f:.3f} ({on}/{ev})", flush=True)
    ok_q = [r for r in barrido if r["FA25"] is not None and r["FA25"] <= FA_MAX]
    out["barrido"] = barrido
    if not ok_q:
        out["rotulo"] = "NO SIRVE"
        kq = 0
    else:
        qstar = max(r["q"] for r in ok_q)
        kq = QS.index(qstar)
        out["q_estrella"] = qstar
    q_info = QS[kq]
    FA = barrido[kq]["FA25"]

    # ---------- V: verdad fina ----------
    Fv, Pv = dias_blanco(A26, EV26, sorted({d for d, _ in ver} | {d - 1 for d, _ in ver}), kq)
    V = []
    for (f, h), (d, s) in zip(VERDAD, ver):
        F = Fv[d]
        evd = EV26[d]
        alc = bool(evd[s] and F[max(0, s - 1):s + 2].any())
        fila = {"cuadro": f"{f} {h}", "evaluado": bool(evd[s]), "compuerta": bool(G26[d, s]),
                "pix_con_A": int(np.isfinite(A26[d, s, :NC]).sum()), "alcanzado": alc}
        # A y rango del píxel de la verdad (aunque no dispare): diagnóstico, se informa siempre
        pv = (43, 44) if f == "2026-10-25" else (44, 46)
        jv = int(np.flatnonzero(COR == pv[0] * M.NX + pv[1])[0])
        fila["pixel_verdad"] = list(pv)
        fila["A_pixel_verdad"] = _r(A26[d, s, jv])
        fila["U_pixel_verdad"] = _r(U_all[s, jv, kq])
        if alc:
            sf = [x for x in (s - 1, s, s + 1) if 0 <= x < 144 and F[x]]
            cand = []
            for x in sf:
                for j in Pv[d][x]:
                    cand.append((float(A26[d, x, j] - U_all[x, j, kq]), x, j))
            m, x, j = min(cand)
            ref = np.array([A26[y, z, j] for y in sinv for z in range(144)
                            if M.dslot(z, x) <= W_RANGO and EV26[y, z] and np.isfinite(A26[y, z, j])])
            fila.update({"pixel_dispara": list(divmod(int(COR[j]), M.NX)), "cuadro_disparo": M.hhmm(x),
                         "A": _r(A26[d, x, j]), "U": _r(U_all[x, j, kq]),
                         "otros_pixeles": [list(divmod(int(COR[jj]), M.NX)) for _, xx, jj in cand if (xx, jj) != (x, j)],
                         "rango_2026_sin_VOLCAT": float((ref <= A26[d, x, j]).mean()) if ref.size else None,
                         "n_ref_2026": int(ref.size)})
        V.append(fila)
        print("V:", json.dumps(fila, ensure_ascii=False), flush=True)
    out["verdad"] = V

    # ---------- C2 y C2c ----------
    def c2(shift):
        Fs, _ = dias_blanco(A26, EV26, sinv, kq, shift)
        ev_d = on_d = 0
        por = {}
        for d in sinv:
            ok, on = dia_on(Fs[d], EV26[d])
            por[B.fecha(d)] = [int(EV26[d][FRANJA].sum()), int(Fs[d][FRANJA].sum())]
            ev_d += ok
            on_d += ok and on
        return (on_d / ev_d if ev_d else None), on_d, ev_d, por
    C2 = c2(0.0)
    C2c = c2(CORRIMIENTO)
    out["C2"] = {"C2": C2[0], "dias_on": C2[1], "dias_ev": C2[2], "por_dia": C2[3]}
    out["C2c_corrimiento_quitado"] = {"C2": C2c[0], "dias_on": C2c[1], "dias_ev": C2c[2]}

    # ---------- rótulos ----------
    if "rotulo" not in out:
        dias_ok = []
        for dia in ("2026-10-25", "2026-11-08"):
            fs = [fila for fila in V if fila["cuadro"].startswith(dia) and fila["alcanzado"]]
            if fs and all(fila.get("rango_2026_sin_VOLCAT") is not None and fila["rango_2026_sin_VOLCAT"] <= 0.10
                          for fila in fs):
                dias_ok.append(dia)
        out["dias_que_cumplen"] = dias_ok
        out["rotulo"] = {2: "VE LA VERDAD FINA", 1: "VE UN DÍA", 0: "NO VE"}[len(dias_ok)]
    c2v = C2[0]
    out["rotulo_2026"] = (None if (FA is None or c2v is None) else
                          ("ENCIENDE 2026" if (c2v >= 2 * FA and c2v >= FA + 0.20) else "2026 COMO 2025"))
    print("ROTULOS:", out["rotulo"], out["rotulo_2026"], "q", q_info, "FA25", FA, "C2", C2[:3], "C2c", C2c[:3], flush=True)

    # ---------- VOLCAT (descriptivo) ----------
    Fa, _ = dias_blanco(A26, EV26, range(CL.shape[0]), kq)
    P, N = [], []
    for d in range(CL.shape[0]):
        for s in np.flatnonzero(EV26[d]):
            a = bool(Fa[d][max(0, s - 1):s + 2].any())
            if CL[d, s] == "P":
                P.append((s, a))
            elif CL[d, s] == "N":
                N.append((s, a))
    psl = {s for s, _ in P}
    cerca = [a for s, a in N if any(M.dslot(s, x) <= 6 for x in psl)]
    hp, hn = sum(a for _, a in P), sum(cerca)
    out["volcat_descriptivo"] = {"P_evaluados": len(P), "P_alcanzados": int(hp), "N_cerca": len(cerca), "N_alcanzados": int(hn),
                                 "fisher_p": float(stats.fisher_exact([[hp, len(P) - hp], [hn, len(cerca) - hn]],
                                                                      alternative="greater")[1]) if P and cerca else None}
    print("VOLCAT:", out["volcat_descriptivo"], flush=True)

    # ---------- poder ----------
    rng = np.random.default_rng(SEMILLA)
    pares = [(d, s) for d in range(Z.NR) for s in FRANJA[1:] if EV25[d, s] and EV25[d, s - 1]]
    elig = rng.choice(len(pares), size=min(N_POD, len(pares)), replace=False)
    pod = {}
    for firma in (0.0,) + FIRMAS:
        hits = 0
        rng2 = np.random.default_rng(SEMILLA + 1)
        for i in elig:
            d, s = pares[i]
            j = int(rng2.choice(NC))
            A_d = A25[d].copy()
            if firma:
                A_d[s - 1, j] -= firma
                A_d[s, j] -= firma
            b = bajo(A_d, EV25[d], U_ex[d][:, :, kq])
            prev = b[s - 1]
            hits += bool(b[s].any() and any(prev[VEC[jj]].any() for jj in np.flatnonzero(b[s])))
        pod[str(firma)] = hits / len(elig)
    out["poder"] = {"pares": len(elig), **pod}
    print("poder:", out["poder"], flush=True)

    # ---------- 2024 (informativo) ----------
    btd24 = np.load(os.path.join(CUBO24, "r24_btd.npy"))
    acm24 = np.load(os.path.join(CUBO24, "r24_acm.npy"))
    est24 = Z.costumbre(acm24, np.isfinite(btd24[:, :, Z.ZONA[0]]))
    A24, EV24, _, _, _ = preparar(btd24, acm24, est24, bx, bctrl)
    del btd24
    ev_d = on_d = 0
    for d in range(A24.shape[0]):
        b = bajo(A24[d], EV24[d], U_all[:, :, kq])
        bp = bajo(A24[d - 1], EV24[d - 1], U_all[:, :, kq])[143] if d else None
        F, _ = disparos_dia(b, bp)
        ok, on = dia_on(F, EV24[d])
        ev_d += ok
        on_d += ok and on
    out["FA24"] = {"FA24": on_d / ev_d if ev_d else None, "dias_on": on_d, "dias_ev": ev_d}
    print("FA24:", out["FA24"], flush=True)

    out["segundos"] = round(time.time() - t0)
    os.makedirs(RES, exist_ok=True)
    json.dump(out, open(os.path.join(RES, "s34c_resultado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("listo", out["segundos"], "s", flush=True)


if __name__ == "__main__":
    main()
