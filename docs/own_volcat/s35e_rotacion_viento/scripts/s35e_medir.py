r"""S35e (vía V2): ¿la señal de la cumbre gira con el viento? Implementa criterio_2026-12-06.md (a95a853).

Por qué así: una pluma diaria enfría la BTD 11-12 µm del lado hacia donde sopla el viento, y ese lado cambia con el
viento; la nieve, el depósito o el ruido fijo de los píxeles altos no. La cantidad es sotavento menos barlovento por día
en la corona de 4 a 20 km (A_p de S34c, cada píxel contra su propia costumbre de 2025 menos la corrección regional), y
el nulo es el mismo día con el viento de otro día (permutación de etiquetas de viento): todo lo que no gira con el
viento del día queda igual en lo observado y en el nulo. Controles con la misma meteorología y sin pluma: Chillán 2025,
Antuco y Longaví 2026.

Dos modos, para que el poder quede commiteado antes de calcular 2026 (criterio §6):
  python -I -B s35e_medir.py --poder   arma A, G y el viento de los tres volcanes y los dos años (caché en D:), pasa la
                                       línea base roja (§8) y calcula el poder con la pluma sintética en Chillán 2025.
                                       Escribe resultados/s35e_poder.json. No calcula T ni p de ningún año.
  python -I -B s35e_medir.py --medir   lee la caché y el poder, y calcula T, p y el rótulo (§7).
                                       Escribe resultados/s35e_resultado.json.
"""
import json
import math
import os
import sys
import time
import warnings
from datetime import timedelta

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore", RuntimeWarning)
AQUI = os.path.dirname(os.path.abspath(__file__))
OV = os.path.abspath(os.path.join(AQUI, "..", ".."))
REPO = os.path.abspath(os.path.join(OV, "..", ".."))
RES = os.path.join(os.path.dirname(AQUI), "resultados")
sys.path.insert(0, REPO)
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(OV, "s34c_pixel_crudo", "scripts"))
import s34c_medir as S  # noqa: E402
import s35e_paso0 as P0  # noqa: E402   (viento_sitio: s34d_medir.viento_cubo en la cumbre de cada volcán)
from src.process.parallax import parallax_shift  # noqa: E402
Z, B, M, H24, C29 = S.Z, S.B, S.M, S.H24, S.C29

# ---------- parámetros del criterio ----------
FRANJA = np.arange(78, 127)                     # 13:00 a 21:00 UTC
R_IN, R_OUT, H_PAR, SAT_LON = 4.0, 20.0, 4500.0, -75.2
CUARTO, V_MIN, MIN_LADO, MIN_CUADROS = 45.0, 3.0, 5, 6
NPERM, SEMILLA = 10000, 0
DELTAS, ANCHO_INY, R_INY = (0.25, 0.5, 1.0), 15.0, 12.0
N_BOOT, NPERM_BOOT = 500, 2000
N_UNIF = 200
EXCLUIR26 = {"2026-10-25", "2026-11-08"}
SITIOS = {"chillan": C29.CRATER, "antuco": (-37.41, -71.35), "longavi": (-36.19, -71.16)}
T0 = {"2025": Z.T0R, "2026": M.T0}
CACHE = r"D:\goes_notas\s35\s35e"
LATF, LONF = C29.LAT.ravel(), C29.LON.ravel()


def angdif(a, b):
    return np.abs((np.asarray(a) - b + 180.0) % 360.0 - 180.0)


def geometria(sitio):
    la0, lo0 = SITIOS[sitio]
    dist = C29.hav(C29.LAT, C29.LON, la0, lo0)
    i, j = np.unravel_index(np.argmin(dist), dist.shape)
    bl = np.zeros_like(dist, bool)
    bl[i - 1:i + 2, j - 1:j + 2] = True
    if sitio == "chillan":          # el bloque del cráter de S34c, centrado en el píxel del cráter (42, 46) de S20b
        bl = M.BLOQUE.copy()
    dist, bl = dist.ravel(), bl.ravel()
    pix = np.flatnonzero((dist > R_IN) & (dist <= R_OUT) & ~bl)
    if sitio == "chillan":
        anillo, ctrl, cumbre = M.AP, Z.CTRL, int(Z.ZONA[0])
    else:
        anillo = np.flatnonzero((dist >= M.R_IN) & (dist <= M.R_OUT) & ~bl)
        ctrl = np.flatnonzero((C29.DIST.ravel() > Z.R_CTRL) & (dist > 45.0))
        cumbre = int(i * M.NX + j)
    la, lo = parallax_shift(LATF[pix], LONF[pix], H_PAR, sat_lon=SAT_LON)
    dx = (lo - lo0) * 111.32 * math.cos(math.radians(la0))
    dy = (la - la0) * 110.57
    az = np.degrees(np.arctan2(dx, dy)) % 360.0
    return {"pix": pix, "anillo": anillo, "ctrl": ctrl, "cumbre": cumbre, "az": az, "dist": dist[pix]}


def nubes(acm, est, anillo, ctrl):
    nd_ = acm.shape[0]
    FD = np.full((nd_, 144), np.nan)
    DIN = np.zeros((nd_, 144, len(ctrl)), bool)
    for d in range(nd_):
        for s in range(144):
            if not (acm[d, s] != 255).any():
                continue
            nd = B.dinamica(acm[d, s], est[s])
            FD[d, s] = nd[anillo].mean()
            DIN[d, s] = nd[ctrl]
    return FD, DIN


def regional(btd, DIN, bctrl, ctrl, pix):
    """La corrección regional de S34c (regional_px) con los controles propios del volcán: mediana de la anomalía de
    los controles de la misma cota (±300 m) sin nube dinámica, mínimo 20."""
    zd = C29.ZDEM.ravel()
    grupos = {}
    for j, p in enumerate(pix):
        grupos.setdefault(tuple(np.flatnonzero(np.abs(zd[ctrl] - zd[p]) <= Z.COTA_M)), []).append(j)
    C = np.full((btd.shape[0], 144, len(pix)), np.nan, np.float32)
    for d in range(btd.shape[0]):
        a = btd[d][:, ctrl] - bctrl
        a[DIN[d]] = np.nan
        for idx, js in grupos.items():
            sub = a[:, list(idx)]
            n = np.isfinite(sub).sum(1)
            C[d][:, js] = np.where(n >= Z.MIN_CTRL, np.nanmedian(sub, 1), np.nan)[:, None]
    return C


def armar(sitio, btd25, acm25, est25, btd26, acm26, est26):
    g = geometria(sitio)
    pix, IP = g["pix"], np.arange(len(g["pix"]))
    FD25, DIN25 = nubes(acm25, est25, g["anillo"], g["ctrl"])
    G25 = FD25 <= B.G_MAX
    USA25 = G25 & H24.despejada(sitio, acm25) & np.isfinite(btd25[:, :, g["cumbre"]])
    g["USA25"] = USA25
    bctrl = Z.base(btd25, USA25, g["ctrl"])
    X25 = np.ascontiguousarray(btd25[:, :, pix])
    bx = Z.base(X25, USA25, IP)
    A25 = X25 - np.array([Z.base(X25, USA25, IP, excl=d) for d in range(X25.shape[0])]) \
        - regional(btd25, DIN25, bctrl, g["ctrl"], pix)
    FD26, DIN26 = nubes(acm26, est26, g["anillo"], g["ctrl"])
    G26 = FD26 <= B.G_MAX
    A26 = btd26[:, :, pix] - bx - regional(btd26, DIN26, bctrl, g["ctrl"], pix)
    return g, {"2025": (A25[:, FRANJA], G25[:, FRANJA]), "2026": (A26[:, FRANJA], G26[:, FRANJA])}


def matriz(A, G, TH, SP, az):
    """M[d, e] = D_día del día d de GOES con el viento del día e (criterio §3 y §4). NaN si el día no es evaluable."""
    nd_ = A.shape[0]
    fin = np.isfinite(A)
    A0 = np.where(fin, A, 0.0)
    Mx = np.full((nd_, nd_), np.nan)
    for e in range(nd_):
        th, sp = TH[e], SP[e]
        okw = np.isfinite(th) & (sp >= V_MIN)
        Sm = angdif(az[None, :], np.where(okw, th, 0.0)[:, None]) <= CUARTO
        Bm = angdif(az[None, :], (np.where(okw, th, 0.0)[:, None] + 180.0) % 360.0) <= CUARTO
        nS = (fin & Sm[None]).sum(2)
        nB = (fin & Bm[None]).sum(2)
        D = (A0 * Sm[None]).sum(2) / np.maximum(nS, 1) - (A0 * Bm[None]).sum(2) / np.maximum(nB, 1)
        ok = G & okw[None] & (nS >= MIN_LADO) & (nB >= MIN_LADO)
        cnt = ok.sum(1)
        Mx[:, e] = np.where(cnt >= MIN_CUADROS, np.where(ok, D, 0.0).sum(1) / np.maximum(cnt, 1), np.nan)
    return Mx


def prueba(Mx, nperm, rng, obs=None):
    """T observado (o el de la asignación obs) y p de una cola por permutación de las etiquetas de viento."""
    n = Mx.shape[0]
    ar = np.arange(n)
    obs = ar if obs is None else obs
    T = np.nanmean(Mx[ar, obs])
    perms = np.argsort(rng.random((nperm, n)), axis=1)
    Ts = np.nanmean(Mx[ar[None, :], perms], axis=1)
    return float(T), float((1 + np.sum(Ts <= T)) / (nperm + 1)), int(np.isfinite(Mx[ar, obs]).sum())


def viento(sitio, anio, nd_):
    carpeta = P0.D.GFS25 if anio == "2025" else P0.D.GFS26
    la, lo = SITIOS[sitio]
    TH, SP, falt = P0.viento_sitio(carpeta, T0[anio], nd_, la, lo)
    return TH[:, FRANJA], SP[:, FRANJA]


def dias_validos(anio, nd_):
    if anio == "2025":
        return np.arange(nd_)
    return np.array([d for d in range(nd_) if f"{T0[anio] + timedelta(days=d):%Y-%m-%d}" not in EXCLUIR26])


def poder():
    t0 = time.time()
    os.makedirs(CACHE, exist_ok=True)
    btd25 = np.load(Z._npy("r25_btd"))
    acm25 = np.load(Z._npy("r25_acm"))
    est25 = Z.costumbre(acm25, np.isfinite(btd25[:, :, Z.ZONA[0]]))
    btd26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_btd.npy")), np.load(Z._npy("n26_btd"))])
    acm26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_acm.npy")), np.load(os.path.join(B.TRAB, "nuevo_acm.npy"))])
    est26 = np.load(Z.ESTAT26)
    out = {"criterio": "criterio_2026-12-06.md (a95a853)", "geometria": {}, "linea_base_roja": {}}
    for sitio in SITIOS:
        g, AG = armar(sitio, btd25, acm25, est25, btd26, acm26, est26)
        out["geometria"][sitio] = {"pixeles_corona_4_20": int(len(g["pix"])), "anillo": int(len(g["anillo"])),
                                   "controles": int(len(g["ctrl"]))}
        for anio, (A, G) in AG.items():
            TH, SP = viento(sitio, anio, A.shape[0])
            np.savez_compressed(os.path.join(CACHE, f"{sitio}_{anio}.npz"), A=A.astype("float32"), G=G, TH=TH, SP=SP,
                                az=g["az"], dist=g["dist"], pix=g["pix"])
        print(sitio, "armado", out["geometria"][sitio], f"{time.time() - t0:.0f} s", flush=True)
        if sitio == "chillan":      # línea base roja (a): A_p de 4 a 10 km igual al de S34c (su propio código)
            FDz, _ = Z.nubes(acm25, est25)
            USAz = (FDz <= B.G_MAX) & H24.despejada("chillan", acm25) & np.isfinite(btd25[:, :, Z.ZONA[0]])
            out["linea_base_roja"]["usa25_igual"] = bool(np.array_equal(USAz, g["USA25"]))
            A26s, _, _, _, _ = S.preparar(btd26, acm26, est26,
                                          Z.base(np.ascontiguousarray(btd25[:, :, S.PIX]), USAz, np.arange(len(S.PIX))),
                                          Z.base(btd25, USAz, Z.CTRL))
            pos = {int(p): k for k, p in enumerate(g["pix"])}
            comun = [(k, pos[int(p)]) for k, p in enumerate(S.COR) if int(p) in pos]
            a_s34c = A26s[:, FRANJA][:, :, [k for k, _ in comun]]          # COR va primero en S.PIX
            a_aqui = AG["2026"][0][:, :, [j for _, j in comun]]
            both = np.isfinite(a_s34c) & np.isfinite(a_aqui)
            dif = float(np.nanmax(np.abs(a_s34c - a_aqui))) if both.any() else None
            out["linea_base_roja"]["a_A_igual_S34c"] = {"pixeles_comunes": len(comun), "de_S34c": len(S.COR),
                                                         "max_dif_K": dif,
                                                         "mismos_NaN": bool(np.array_equal(np.isnan(a_s34c),
                                                                                           np.isnan(a_aqui))),
                                                         "pasa": dif is not None and dif <= 1e-3
                                                         and len(comun) == len(S.COR)}
            print("línea base (a)", out["linea_base_roja"]["a_A_igual_S34c"], flush=True)
    del btd25, btd26, acm25, acm26
    # ---------- Chillán 2025: líneas base (b) y (c), poder ----------
    rng = np.random.default_rng(SEMILLA)
    z = np.load(os.path.join(CACHE, "chillan_2025.npz"))
    A, G, TH, SP, az, dist = z["A"], z["G"], z["TH"], z["SP"], z["az"], z["dist"]
    M25 = matriz(A, G, TH, SP, az)
    ps = []
    for _ in range(N_UNIF):
        sig = rng.permutation(M25.shape[0])
        ps.append(prueba(M25, NPERM_BOOT, rng, obs=sig)[1])
    out["linea_base_roja"]["b_viento_de_otro_dia"] = {"reasignaciones": N_UNIF, "frac_p_le_005": float(np.mean(np.array(ps) <= 0.05)),
                                                      "frac_p_le_050": float(np.mean(np.array(ps) <= 0.50))}
    Mc = matriz(A, G, np.full_like(TH, 135.0), np.full_like(SP, 10.0), az)
    out["linea_base_roja"]["c_viento_constante_SE"] = {"p": prueba(Mc, 2000, rng)[1]}
    print("línea base (b) y (c)", out["linea_base_roja"], flush=True)
    out["poder_chillan_2025"] = {}
    for delta in DELTAS:
        mask = (angdif(az[None, None, :], np.where(np.isfinite(TH), TH, -999.0)[:, :, None]) <= ANCHO_INY) \
            & (dist[None, None, :] <= R_INY) & (np.isfinite(TH) & (SP >= V_MIN))[:, :, None]
        Mi = matriz(A - delta * mask, G, TH, SP, az)
        T_i, p_i, n_i = prueba(Mi, NPERM, rng)
        n = Mi.shape[0]
        exitos = 0
        for _ in range(N_BOOT):
            idx = rng.integers(0, n, n)
            exitos += prueba(Mi[np.ix_(idx, idx)], NPERM_BOOT, rng)[1] <= 0.05
        out["poder_chillan_2025"][str(delta)] = {"T_inyectado": T_i, "p_muestra_completa": p_i, "dias": n_i,
                                                 "poder": exitos / N_BOOT}
        print("poder δ", delta, out["poder_chillan_2025"][str(delta)], f"{time.time() - t0:.0f} s", flush=True)
    p05 = out["poder_chillan_2025"]["0.5"]["poder"]
    p10 = out["poder_chillan_2025"]["1.0"]["poder"]
    out["decision_previa"] = {"poder_05K": p05, "instrumento_vivo_1K": p10 >= 0.8,
                              "se_mide_2026": p10 >= 0.8,
                              "si_2026_no_rechaza": "SIN PODER" if p05 < 0.5 else ("NO SIGUE si p26 > 0,20" if p05 >= 0.8
                                                                                    else "NO DECIDIBLE")}
    out["segundos"] = round(time.time() - t0)
    with open(os.path.join(RES, "s35e_poder.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("listo", out["decision_previa"], flush=True)


def medir():
    pod = json.load(open(os.path.join(RES, "s35e_poder.json"), encoding="utf-8"))
    lb = pod["linea_base_roja"]
    if not (lb["a_A_igual_S34c"]["pasa"] and lb["c_viento_constante_SE"]["p"] == 1.0):
        sys.exit("línea base roja no pasa: no se mide")
    if not pod["decision_previa"]["se_mide_2026"]:
        sys.exit("el poder a 1 K no llega a 0,8: el instrumento no ve ni una pluma fuerte; no se mide 2026")
    rng = np.random.default_rng(SEMILLA + 1)
    out = {"criterio": "criterio_2026-12-06.md (a95a853)", "poder": pod["decision_previa"], "pruebas": {}}
    for sitio in SITIOS:
        for anio in ("2026", "2025"):
            z = np.load(os.path.join(CACHE, f"{sitio}_{anio}.npz"))
            keep = dias_validos(anio, z["A"].shape[0])
            Mx = matriz(z["A"][keep], z["G"][keep], z["TH"][keep], z["SP"][keep], z["az"])
            T, p, n = prueba(Mx, NPERM, rng)
            diag = np.diag(Mx)
            rumbo = []
            for t, v in zip(z["TH"][keep], z["SP"][keep]):
                ok = np.isfinite(t) & (v >= V_MIN)
                rumbo.append(float(np.degrees(np.arctan2((v[ok] * np.sin(np.radians(t[ok]))).mean(),
                                                         (v[ok] * np.cos(np.radians(t[ok]))).mean())) % 360)
                             if ok.any() else None)
            out["pruebas"][f"{sitio} {anio}"] = {
                "T": T, "p": p, "dias_evaluables": n,
                "dias": [{"dia": f"{T0[anio] + timedelta(days=int(d)):%Y-%m-%d}", "D_dia": None if not np.isfinite(v) else
                          round(float(v), 4), "rumbo": None if r is None else round(r, 1)}
                         for d, v, r in zip(keep, diag, rumbo)]}
            print(sitio, anio, "T", round(T, 4), "p", round(p, 4), "días", n, flush=True)
    P = out["pruebas"]
    p26, p25, pA, pL = (P["chillan 2026"]["p"], P["chillan 2025"]["p"], P["antuco 2026"]["p"], P["longavi 2026"]["p"])
    p05 = pod["decision_previa"]["poder_05K"]
    if p26 <= 0.05 and min(p25, pA, pL) > 0.10:
        rot = "SIGUE AL VIENTO"
    elif p26 <= 0.05 and min(p25, pA, pL) <= 0.05:
        rot = "NO SEPARA (meteorología)"
    elif p26 > 0.20 and p05 >= 0.8:
        rot = "NO SIGUE"
    elif p26 > 0.05 and p05 < 0.5:
        rot = "SIN PODER"
    else:
        rot = "NO DECIDIBLE"
    out["rotulo"] = rot
    print("RÓTULO:", rot, flush=True)
    with open(os.path.join(RES, "s35e_resultado.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if "--poder" in sys.argv:
        poder()
    elif "--medir" in sys.argv:
        medir()
    else:
        sys.exit(__doc__)
