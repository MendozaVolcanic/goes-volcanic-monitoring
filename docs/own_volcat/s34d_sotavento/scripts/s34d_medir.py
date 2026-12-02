r"""S34d: el píxel de sotavento, despejado. Implementa criterio_2026-12-02.md (commit 6b0d6d4, empujado antes de abrir el
viento GFS de las mañanas con verdad fina y antes de calcular).

Por qué así: en S34c la cantidad A_p (BTD del píxel contra su costumbre de 2025, menos la corrección regional por cota)
dejaba la verdad fina por debajo de todo 2026 sin VOLCAT, pero 42 píxeles por 49 cuadros diurnos daban demasiadas
oportunidades y la falsa alarma de 2025 no bajaba de 0,255. Aquí se miran sólo los píxeles a sotavento del viento GFS en
la capa de la pluma (650 a 550 hPa, ±45°) y sólo si la ACMF no los llama nublados: la pluma no puede estar a barlovento,
y una nube sobre el píxel también baja la BTD. Todo lo demás (A_p, umbral, persistencia, alcanzado) es lo de S34c, que
se importa sin cambiarlo.

Uso: python -I -B s34d_medir.py   (escribe resultados/s34d_resultado.json; registro en D:\goes_notas\s34\s34d_medir.log)
"""
import json
import math
import os
import sys
import time
import warnings
from datetime import datetime, timedelta

import numpy as np
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore", RuntimeWarning)
AQUI = os.path.dirname(os.path.abspath(__file__))
OV = os.path.abspath(os.path.join(AQUI, "..", ".."))
RES = os.path.join(os.path.dirname(AQUI), "resultados")
sys.path.insert(0, os.path.join(OV, "s34c_pixel_crudo", "scripts"))
import s34c_medir as S  # noqa: E402
Z, B, M, H24, C29 = S.Z, S.B, S.M, S.H24, S.C29
COR, NC, VEC, PIX = S.COR, S.NC, S.VEC, S.PIX

# ---------- parámetros del criterio ----------
SECTOR, V_MIN, NIVELES = 45.0, 3.0, (650.0, 600.0, 550.0)
HORAS_GFS = (12, 15, 18, 21)
GFS25, GFS26, GFS24 = r"D:\goes_notas\s31\s31d\gfs", r"D:\goes_notas\s27\s27a\gfs", r"D:\goes_notas\s34\s34d_gfs24"
T0_24 = datetime(2024, 9, 21)
QS, FRANJA, FA_MAX = S.QS, S.FRANJA, S.FA_MAX
POCOS_DIAS = 25
S34C_JSON = os.path.join(OV, "s34c_pixel_crudo", "resultados", "s34c_resultado.json")
LAT_CR, LON_CR = C29.CRATER


def _acimut():
    la, lo = C29.LAT.ravel()[COR], C29.LON.ravel()[COR]
    dy = (la - LAT_CR) * 111.0
    dx = (lo - LON_CR) * 111.0 * math.cos(math.radians(LAT_CR))
    return np.degrees(np.arctan2(dx, dy)) % 360


AZ = _acimut()


def rumbo(u, v):
    """Hacia dónde sopla (u > 0 sopla hacia el E: 90°) y la rapidez."""
    return np.degrees(np.arctan2(u, v)) % 360, np.hypot(u, v)


def bilineal(lat, lon, campo, la0=LAT_CR, lo0=LON_CR):
    """Interpolación bilineal de campo[lat, lon] (lat descendente o ascendente) al punto (la0, lo0)."""
    lat, lon = np.asarray(lat), np.asarray(lon)
    i = int(np.clip(np.searchsorted(np.sort(lat), la0) - 1, 0, len(lat) - 2))
    js = np.argsort(lat)
    i0, i1 = js[i], js[i + 1]
    fy = (la0 - lat[i0]) / (lat[i1] - lat[i0])
    j = int(np.clip(np.searchsorted(lon, lo0) - 1, 0, len(lon) - 2))
    fx = (lo0 - lon[j]) / (lon[j + 1] - lon[j])
    c = campo
    return ((1 - fy) * ((1 - fx) * c[i0, j] + fx * c[i0, j + 1]) + fy * ((1 - fx) * c[i1, j] + fx * c[i1, j + 1]))


def leer_gfs(carpeta, h, la0=LAT_CR, lo0=LON_CR):
    """(u, v) medios de 650, 600 y 550 hPa en el punto, o None si falta la hora."""
    f = os.path.join(carpeta, f"gfst1_{h:%Y%m%d%H}.npz")
    if not os.path.exists(f):
        return None
    z = np.load(f)
    k = np.isin(z["p"], NIVELES)
    assert k.sum() == 3, z["p"]
    u = z["u"][k].mean(0)
    v = z["v"][k].mean(0)
    return float(bilineal(z["lat"], z["lon"], u, la0, lo0)), float(bilineal(z["lat"], z["lon"], v, la0, lo0))


def viento_cubo(carpeta, t0, nd):
    """TH, SP (nd, 144): rumbo de sotavento y rapidez, lineal en el tiempo entre horas GFS; NaN fuera de 12:00 a 21:00."""
    TH = np.full((nd, 144), np.nan)
    SP = np.full((nd, 144), np.nan)
    faltan = 0
    for d in range(nd):
        g = {}
        for hh in HORAS_GFS:
            g[hh] = leer_gfs(carpeta, t0 + timedelta(days=d, hours=hh))
            faltan += g[hh] is None
        for s in range(72, 127):
            h = s / 6.0
            h0 = min(18, 3 * int(h // 3))
            w = (h - h0) / 3.0
            a, b = g[h0], g[h0 + 3]
            if w == 0 and a is not None:
                u, v = a
            elif w == 1 and b is not None:
                u, v = b
            elif a is not None and b is not None:
                u, v = (1 - w) * a[0] + w * b[0], (1 - w) * a[1] + w * b[1]
            else:
                continue
            TH[d, s], SP[d, s] = rumbo(u, v)
    return TH, SP, faltan


def en_sector(TH):
    dif = np.abs((AZ[None, None, :] - TH[:, :, None] + 180.0) % 360.0 - 180.0)
    return np.isfinite(TH)[:, :, None] & (dif <= SECTOR)


def construir(A, G, acm, TH, SP, modo):
    """USE (nd,144,NC), EV (nd,144), MASK_U (nd,144,NC). modo 's34c' reproduce S34c (línea base roja)."""
    fin = np.isfinite(A[:, :, :NC])
    if modo == "s34c":
        EV = G & (fin.sum(2) >= S.MIN_PIX)
        return fin, EV, np.broadcast_to(EV[:, :, None], fin.shape)
    claro = acm[:, :, COR] <= 1
    sec = en_sector(TH)
    USE = sec & fin & claro
    nsec = sec.sum(2)
    with np.errstate(invalid="ignore"):
        EV = G & (SP >= V_MIN) & (nsec > 0) & (USE.sum(2) >= np.ceil(nsec / 2.0))
    return USE, EV, G[:, :, None] & claro & fin


def umbrales_mask(A, MASK, qs):
    """Como S.umbrales_todos, pero con máscara por píxel (el umbral de cada píxel sale de sus cuadros despejados)."""
    nd_ = A.shape[0]
    Aev = np.where(MASK, A[:, :, :NC], np.nan)
    U = np.full((nd_ + 1, 144, NC, len(qs)), np.nan)
    for s in range(144):
        hecho = np.zeros((nd_ + 1, NC), bool)
        for w in S.W_U:
            ys = S.slots_ventana(s, w)
            sub = Aev[:, ys, :]
            n_dia = np.isfinite(sub).sum(1)
            for e in range(nd_ + 1):
                nde = n_dia.copy()
                rows = np.ones(nd_, bool)
                if e < nd_:
                    nde[e] = 0
                    rows[e] = False
                n = nde.sum(0)
                ok = (~hecho[e]) & (n >= S.MIN_POZO) & ((nde > 0).sum(0) >= S.MIN_DIAS) & \
                    (nde.max(0) / np.maximum(n, 1) <= S.MAX_FRAC)
                for j in np.flatnonzero(ok):
                    v = sub[rows, :, j]
                    U[e, s, j] = np.percentile(v[np.isfinite(v)], qs)
                hecho[e] |= ok
            if hecho.all():
                break
    return U


def bajo2(A_d, USE_d, EV_d, U_k):
    return EV_d[:, None] & USE_d & np.isfinite(U_k) & (A_d[:, :NC] <= U_k)


def disparos(A, USE, EV, d, U_d, U_prev, shift=0.0):
    b = bajo2(A[d] + shift, USE[d], EV[d], U_d)
    bp = bajo2(A[d - 1] + shift, USE[d - 1], EV[d - 1], U_prev)[143] if d else None
    return S.disparos_dia(b, bp)


def fa(A, USE, EV, Ufun, k, dias, shift=0.0):
    ev_d = on_d = 0
    for d in dias:
        F, _ = disparos(A, USE, EV, d, Ufun(d)[:, :, k], Ufun(d - 1)[:, :, k] if d else None, shift)
        ok, on = S.dia_on(F, EV[d])
        ev_d += ok
        on_d += ok and on
    return (on_d / ev_d if ev_d else None), on_d, ev_d


def wilson(k, n, z=1.96):
    if not n:
        return None
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(c - m, 3), round(c + m, 3)]


_r = S._r


def main():
    t0 = time.time()
    out = {"criterio": "criterio_2026-12-02.md (6b0d6d4)", "sector_grados": SECTOR, "v_min": V_MIN,
           "niveles_hPa": list(NIVELES)}
    # ---------- línea base roja (b): viento ----------
    th, sp = rumbo(5.0, 0.0)
    th2, _ = rumbo(0.0, 5.0)
    assert abs(th - 90) < 1e-9 and abs(th2) < 1e-9 and abs(sp - 5) < 1e-9
    h = datetime(2025, 10, 1, 15)
    z = np.load(os.path.join(GFS25, f"gfst1_{h:%Y%m%d%H}.npz"))
    k = np.isin(z["p"], NIVELES)
    ia, ib = int(np.flatnonzero(z["lat"] == -37.0)[0]), int(np.flatnonzero(z["lon"] == -71.0)[0])
    u_g, v_g = leer_gfs(GFS25, h, -37.0, -71.0)
    assert abs(u_g - z["u"][k].mean(0)[ia, ib]) < 1e-5 and abs(v_g - z["v"][k].mean(0)[ia, ib]) < 1e-5
    roja = {"viento_convencion_y_grilla": True}

    # ---------- 2025 (lo mismo que S34c) ----------
    btd25 = np.load(Z._npy("r25_btd"), mmap_mode="r")
    acm25 = np.load(Z._npy("r25_acm"))
    hay25 = np.isfinite(btd25[:, :, Z.ZONA[0]])
    est25 = Z.costumbre(acm25, hay25)
    FD25, DIN25 = Z.nubes(acm25, est25)
    G25 = FD25 <= B.G_MAX
    USA25 = G25 & H24.despejada("chillan", acm25) & hay25
    btd25 = np.asarray(btd25)
    bctrl = Z.base(btd25, USA25, Z.CTRL)
    C25 = S.regional_px(btd25, DIN25, bctrl, PIX)
    X25 = np.ascontiguousarray(btd25[:, :, PIX])
    IP = np.arange(len(PIX))
    BX = np.array([Z.base(X25, USA25, IP, excl=d) for d in range(Z.NR)])
    bx = Z.base(X25, USA25, IP)
    A25 = X25 - BX - C25
    del btd25, X25, BX
    TH25, SP25, f25 = viento_cubo(GFS25, Z.T0R, Z.NR)
    print(f"2025 listo en {time.time() - t0:.0f} s; horas GFS faltantes {f25}", flush=True)

    # ---------- 2026 ----------
    est26 = np.load(Z.ESTAT26)
    btd26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_btd.npy")), np.load(Z._npy("n26_btd"))])
    acm26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_acm.npy")), np.load(os.path.join(B.TRAB, "nuevo_acm.npy"))])
    A26, _, G26, _, _ = S.preparar(btd26, acm26, est26, bx, bctrl)
    del btd26
    ND26 = A26.shape[0]
    TH26, SP26, f26 = viento_cubo(GFS26, M.T0, ND26)
    print(f"2026 listo; días {ND26}, horas GFS faltantes {f26} (sólo hay GFS hasta el 24-11)", flush=True)

    # ---------- línea base roja (a): modo S34c ----------
    s34c = json.load(open(S34C_JSON, encoding="utf-8"))
    USEc, EVc, MKc = construir(A25, G25, acm25, TH25, SP25, "s34c")
    Uc = umbrales_mask(A25, MKc, [0.1])
    fc = fa(A25, USEc, EVc, lambda d: Uc[d], 0, range(Z.NR))
    roja["FA25_modo_s34c"] = {"FA25": fc[0], "dias_on": fc[1], "dias_ev": fc[2]}
    assert (fc[1], fc[2]) == (12, 47), roja
    for (f, hh), fila in zip(S.VERDAD, s34c["verdad"]):
        d, s = B.dia_idx(f), M.slot(hh)
        pv = (43, 44) if f == "2026-10-25" else (44, 46)
        jv = int(np.flatnonzero(COR == pv[0] * M.NX + pv[1])[0])
        assert abs(A26[d, s, jv] - fila["A_pixel_verdad"]) < 1e-3 and abs(Uc[Z.NR][s, jv, 0] - fila["U_pixel_verdad"]) < 1e-3
    roja["verdad_A_U_s34c"] = True
    out["linea_base_roja"] = roja
    print("línea base roja OK", json.dumps(roja, ensure_ascii=False), f"{time.time() - t0:.0f} s", flush=True)

    # ---------- la regla ----------
    USE25, EV25, MK25 = construir(A25, G25, acm25, TH25, SP25, "regla")
    USE26, EV26, _ = construir(A26, G26, acm26, TH26, SP26, "regla")
    franja = np.zeros(144, bool)
    franja[FRANJA] = True
    out["evaluables"] = {
        "2025_cuadros_franja_compuerta": int((G25[:, franja]).sum()),
        "2025_cuadros_franja_evaluados": int(EV25[:, franja].sum()),
        "2025_viento_debil_frac": float(np.nanmean(SP25[:, franja][G25[:, franja]] < V_MIN)),
        "2025_pix_sector_mediana": float(np.median(en_sector(TH25)[:, franja].sum(2)[G25[:, franja]])),
        "2026_cuadros_franja_evaluados": int(EV26[:, franja].sum())}
    print("evaluables:", out["evaluables"], flush=True)
    UT = umbrales_mask(A25, MK25, QS)
    U_all = UT[Z.NR]
    print(f"umbrales listos en {time.time() - t0:.0f} s", flush=True)

    barrido = []
    for k, q in enumerate(QS):
        f, on, ev = fa(A25, USE25, EV25, lambda d: UT[d], k, range(Z.NR))
        barrido.append({"q": q, "FA25": f, "dias_on": on, "dias_ev": ev, "wilson95": wilson(on, ev)})
        print(f"q {q:5.2f}: FA25 {f} ({on}/{ev})", flush=True)
    out["barrido"] = barrido
    ok_q = [r for r in barrido if r["FA25"] is not None and r["FA25"] <= FA_MAX]
    pocos = barrido[0]["dias_ev"] < POCOS_DIAS
    if not ok_q:
        out["rotulo"] = "NO SIRVE"
        kq = 0
    else:
        out["q_estrella"] = max(r["q"] for r in ok_q)
        kq = QS.index(out["q_estrella"])
    FA = barrido[kq]["FA25"]

    def dias_blanco(A, USE, EV, dias, k, shift=0.0):
        Fs, Ps = {}, {}
        for d in dias:
            Fs[d], Ps[d] = disparos(A, USE, EV, d, U_all[:, :, k], U_all[:, :, k], shift)
        return Fs, Ps

    # ---------- V: verdad fina ----------
    sinv = [B.dia_idx(x) for x in S.SIN_V]
    ver = [(B.dia_idx(f), M.slot(hh)) for f, hh in S.VERDAD]
    Fv, Pv = dias_blanco(A26, USE26, EV26, sorted({d for d, _ in ver}), kq)
    V = []
    for (f, hh), (d, s) in zip(S.VERDAD, ver):
        pv = (43, 44) if f == "2026-10-25" else (44, 46)
        g = pv[0] * M.NX + pv[1]
        jv = int(np.flatnonzero(COR == g)[0])
        sec = en_sector(TH26[d:d + 1, s:s + 1])[0, 0]
        nsec = int(sec.sum())
        nuse = int(USE26[d, s].sum())
        razon = []
        if not G26[d, s]:
            razon.append("compuerta")
        if not (SP26[d, s] >= V_MIN):
            razon.append("viento débil o sin GFS")
        if nsec == 0 or nuse < math.ceil(nsec / 2):
            razon.append("pocos píxeles usables")
        F = Fv[d]
        alc = bool(EV26[d, s] and F[max(0, s - 1):s + 2].any())
        fila = {"cuadro": f"{f} {hh}", "rumbo_sotavento": _r(TH26[d, s], 1), "rapidez_ms": _r(SP26[d, s], 2),
                "pixel_verdad": list(pv), "acimut_pixel_verdad": round(float(AZ[jv]), 1),
                "pixel_verdad_en_sector": bool(sec[jv]), "acm_pixel_verdad": int(acm26[d, s, g]),
                "pixel_verdad_usable": bool(USE26[d, s, jv]), "pix_sector": nsec, "pix_usables": nuse,
                "evaluado": bool(EV26[d, s]), "por_que_no": razon, "alcanzado": alc,
                "A_pixel_verdad": _r(A26[d, s, jv]), "U_pixel_verdad": _r(U_all[s, jv, kq])}
        if alc:
            cand = [(float(A26[d, x, j] - U_all[x, j, kq]), x, j)
                    for x in (s - 1, s, s + 1) if 0 <= x < 144 and F[x] for j in Pv[d][x]]
            m, x, j = min(cand)
            ref = np.array([A26[y, zz, j] for y in sinv for zz in range(144)
                            if M.dslot(zz, x) <= S.W_RANGO and EV26[y, zz] and USE26[y, zz, j]])
            fila.update({"pixel_dispara": list(divmod(int(COR[j]), M.NX)), "cuadro_disparo": M.hhmm(x),
                         "A": _r(A26[d, x, j]), "U": _r(U_all[x, j, kq]),
                         "rango_2026_sin_VOLCAT": float((ref <= A26[d, x, j]).mean()) if ref.size else None,
                         "n_ref_2026": int(ref.size)})
        V.append(fila)
        print("V:", json.dumps(fila, ensure_ascii=False), flush=True)
    out["verdad"] = V

    # ---------- C2 y C2c ----------
    def c2(shift):
        Fs, _ = dias_blanco(A26, USE26, EV26, sinv, kq, shift)
        ev_d = on_d = 0
        por = {}
        for d in sinv:
            ok, on = S.dia_on(Fs[d], EV26[d])
            por[B.fecha(d)] = [int(EV26[d][FRANJA].sum()), int(Fs[d][FRANJA].sum())]
            ev_d += ok
            on_d += ok and on
        return (on_d / ev_d if ev_d else None), on_d, ev_d, por
    C2, C2c = c2(0.0), c2(S.CORRIMIENTO)
    out["C2"] = {"C2": C2[0], "dias_on": C2[1], "dias_ev": C2[2], "por_dia": C2[3]}
    out["C2c_corrimiento_quitado"] = {"C2": C2c[0], "dias_on": C2c[1], "dias_ev": C2c[2]}

    # ---------- rótulos ----------
    if "rotulo" not in out:
        estado = {}
        for dia in ("2026-10-25", "2026-11-08"):
            fs = [x for x in V if x["cuadro"].startswith(dia)]
            alc = [x for x in fs if x["alcanzado"]]
            if not any(x["evaluado"] for x in fs):
                estado[dia] = "SIN DATO"
            elif alc and all(x.get("rango_2026_sin_VOLCAT") is not None and x["rango_2026_sin_VOLCAT"] <= 0.10
                             for x in alc):
                estado[dia] = "cumple"
            elif not alc and all(not x["pixel_verdad_en_sector"] for x in fs if x["evaluado"]):
                estado[dia] = "fuera del sotavento"
            else:
                estado[dia] = "no cumple"
        out["estado_por_dia"] = estado
        n_ok = sum(v == "cumple" for v in estado.values())
        if n_ok == 2:
            rot = "VE LA VERDAD FINA"
        elif n_ok == 1:
            rot = "VE UN DÍA"
        elif all(v == "SIN DATO" for v in estado.values()):
            rot = "SIN DATO"
        else:
            rot = "NO VE"
            resto = [v for v in estado.values() if v != "SIN DATO"]
            if resto and all(v == "fuera del sotavento" for v in resto):
                rot += " (pluma fuera del sotavento del GFS)"
        out["rotulo"] = rot + (" (pocos días)" if pocos else "")
    c2v = C2[0]
    out["rotulo_2026"] = (None if (FA is None or c2v is None) else
                          ("ENCIENDE 2026" if (c2v >= 2 * FA and c2v >= FA + 0.20) else "2026 COMO 2025"))
    print("ROTULOS:", out["rotulo"], out["rotulo_2026"], "q", QS[kq], "FA25", FA, "C2", C2[:3], "C2c", C2c[:3], flush=True)

    # ---------- VOLCAT (descriptivo) ----------
    CL = B.clases()
    nd_v = min(CL.shape[0], ND26)
    Fa, _ = dias_blanco(A26, USE26, EV26, range(nd_v), kq)
    P, N = [], []
    for d in range(nd_v):
        for s in np.flatnonzero(EV26[d]):
            a = bool(Fa[d][max(0, s - 1):s + 2].any())
            if CL[d, s] == "P":
                P.append((s, a))
            elif CL[d, s] == "N":
                N.append((s, a))
    psl = {s for s, _ in P}
    cerca = [a for s, a in N if any(M.dslot(s, x) <= 6 for x in psl)]
    hp, hn = sum(a for _, a in P), sum(cerca)
    out["volcat_descriptivo"] = {"P_evaluados": len(P), "P_alcanzados": int(hp), "N_cerca": len(cerca),
                                 "N_alcanzados": int(hn),
                                 "fisher_p": float(stats.fisher_exact([[hp, len(P) - hp], [hn, len(cerca) - hn]],
                                                                      alternative="greater")[1]) if P and cerca else None}
    print("VOLCAT:", out["volcat_descriptivo"], flush=True)

    # ---------- poder ----------
    rng = np.random.default_rng(S.SEMILLA)
    pares = [(d, s) for d in range(Z.NR) for s in FRANJA[1:]
             if EV25[d, s] and EV25[d, s - 1] and (USE25[d, s] & USE25[d, s - 1]).any()]
    elig = rng.choice(len(pares), size=min(S.N_POD, len(pares)), replace=False)
    pod = {}
    for firma in (0.0,) + S.FIRMAS:
        hits = 0
        rng2 = np.random.default_rng(S.SEMILLA + 1)
        for i in elig:
            d, s = pares[i]
            cand = np.flatnonzero(USE25[d, s] & USE25[d, s - 1])
            j = int(rng2.choice(cand))
            A_d = A25[d].copy()
            if firma:
                A_d[s - 1, j] -= firma
                A_d[s, j] -= firma
            b = bajo2(A_d, USE25[d], EV25[d], UT[d][:, :, kq])
            prev = b[s - 1]
            hits += bool(b[s].any() and any(prev[VEC[jj]].any() for jj in np.flatnonzero(b[s])))
        pod[str(firma)] = hits / len(elig)
    out["poder"] = {"pares": len(elig), "pares_posibles": len(pares), **pod}
    print("poder:", out["poder"], flush=True)

    # ---------- 2024 (informativo) ----------
    btd24 = np.load(os.path.join(S.CUBO24, "r24_btd.npy"))
    acm24 = np.load(os.path.join(S.CUBO24, "r24_acm.npy"))
    est24 = Z.costumbre(acm24, np.isfinite(btd24[:, :, Z.ZONA[0]]))
    A24, _, G24, _, _ = S.preparar(btd24, acm24, est24, bx, bctrl)
    del btd24
    TH24, SP24, f24 = viento_cubo(GFS24, T0_24, A24.shape[0])
    USE24, EV24, _ = construir(A24, G24, acm24, TH24, SP24, "regla")
    f = fa(A24, USE24, EV24, lambda d: U_all, kq, range(A24.shape[0]))
    out["FA24"] = {"FA24": f[0], "dias_on": f[1], "dias_ev": f[2], "wilson95": wilson(f[1], f[2]),
                   "horas_GFS_faltantes": f24}
    print("FA24:", out["FA24"], flush=True)

    out["segundos"] = round(time.time() - t0)
    os.makedirs(RES, exist_ok=True)
    json.dump(out, open(os.path.join(RES, "s34d_resultado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("listo", out["segundos"], "s", flush=True)


if __name__ == "__main__":
    main()
