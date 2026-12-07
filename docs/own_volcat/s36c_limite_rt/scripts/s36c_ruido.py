r"""S36c: ruido contra el que se compara la señal simulada (criterio.md §3), y blancos de temperatura de superficie.

Por qué: una pluma se "ve" sólo si cambia la diferencia de bandas más de lo que esa diferencia varía sola en un píxel
sin pluma (nieve que cambia, humedad, cielo). Ese ruido no se modela: se mide.

1. C14 − C15 primavera: anomalía por píxel de S35e en Chillán 2025 (`A`, compuerta `G`): σ por cuadro (σ1), de la media
   diaria (σd) y de la media de N días seguidos (σN, ventanas corridas de días consecutivos, para no suponer días
   independientes), y además N días al azar como comparación.
2. Muestras (s36c_bajar.py): anomalía simple igual para todos los pares (píxel menos su mediana por cuadro del día en la
   muestra, menos la mediana regional de los controles a más de 45 km en ese cuadro, sólo píxeles despejados ACMF = 0,
   sólo cuadros con al menos 30 % de la corona despejada). Razón σ(par)/σ(C14 − C15) en la misma muestra.
3. Blancos de superficie: mediana y percentiles 10 y 90 de BT14 despejado de 17 a 19 UTC en la corona (4 a 12 km de
   S35e) y en la cumbre (píxeles a menos de 4 km), primavera 2025 y verano 2026; cota DEM de cada grupo.

Uso: python -I s36c_ruido.py   -> resultados/s36c_ruido.json
"""
import glob
import json
import os
import sys
from datetime import datetime, timedelta

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(os.path.dirname(AQUI), "resultados")
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "h3_h7", "scripts_h3")))
os.environ.setdefault("H3_RT_DL", r"D:\goes_cache\rt")
import rt  # noqa: E402

S35E = r"D:\goes_notas\s35\s35e\chillan_2025.npz"
S22D = r"D:\goes_notas\s22\s22d_2025"
P25 = r"D:\goes_notas\s36\s36c\p2025"
V26 = r"D:\goes_notas\s36\s36c\v2026"
DEM = r"D:\goes_cache\etapa3_chillan\dem_ventana.npz"
LATLON = r"D:\goes_notas\local_f3a7d295\cache_rescatada\reproducir_volcat\latlon.npz"
CRATER = (-36.863, -71.377)
NS = (1, 5, 10, 20, 28, 60)
SEM = 0


def hav(la1, lo1, la2, lo2):
    p1, p2 = np.radians(la1), np.radians(la2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lo2 - lo1) / 2) ** 2
    return 6371.0 * 2 * np.arcsin(np.sqrt(a))


def ruido_s35e():
    z = np.load(S35E)
    A, Gt = z["A"].astype("float64"), z["G"]
    A[~Gt] = np.nan
    s1 = float(np.nanstd(A))
    D = np.nanmean(A, axis=1)                          # (día, píxel)
    out = {"sigma1_K": s1, "n_validos": int(np.isfinite(A).sum()), "dias": int(A.shape[0]), "pixeles": int(A.shape[2])}
    rng = np.random.default_rng(SEM)
    sN, sNa = {}, {}
    for N in NS:
        if N > D.shape[0]:
            continue
        v = []
        for d0 in range(0, D.shape[0] - N + 1):
            v.append(np.nanmean(D[d0:d0 + N], axis=0))
        sN[N] = float(np.nanstd(np.array(v)))
        va = [np.nanmean(D[rng.choice(D.shape[0], N, replace=False)], axis=0) for _ in range(300)]
        sNa[N] = float(np.nanstd(np.array(va)))
    out["sigmaN_ventanas_K"] = sN
    out["sigmaN_azar_K"] = sNa
    out["sigma1_sobre_raizN_K"] = {N: float(np.nanstd(D) / np.sqrt(N)) for N in NS}
    out["sigma_dia_K"] = float(np.nanstd(D))
    return out, z["pix"], z["dist"]


def leer_muestra(raiz_bandas, raiz_1415, raiz_acm, dias, horas=range(13, 21)):
    """BT por banda (cuadro, píxel) para los cuadros que tienen todas las bandas y ACMF."""
    bt, acm, hh = {b: [] for b in (11, 13, 14, 15)}, [], []
    co = None
    for d in dias:
        for h in horas:
            for m in range(0, 60, 10):
                dt = d + timedelta(hours=h, minutes=m)
                k = f"{dt:%Y%m%d_%H%M}.npz"
                fa, fb, fc = os.path.join(raiz_bandas, "l1b", k), os.path.join(raiz_1415, "l1b", k), os.path.join(raiz_acm, "acm", k)
                if not (os.path.exists(fa) and os.path.exists(fb) and os.path.exists(fc)):
                    continue
                za, zb, zc = np.load(fa), np.load(fb), np.load(fc)
                if not all(f"rad{b}" in za.files or f"rad{b}" in zb.files for b in (11, 13, 14, 15)):
                    continue
                for b in (11, 13, 14, 15):
                    zz = za if f"rad{b}" in za.files else zb
                    bt[b].append(rt.bt_de_rad(zz[f"rad{b}"].astype("float64").ravel(), zz[f"co{b}"]))
                acm.append(zc["acm"].ravel())
                hh.append((d, h * 6 + m // 10))
    return {b: np.array(v) for b, v in bt.items()}, np.array(acm), hh


def anomalias(bt, acm, hh, corona, ctrl):
    pares = {"C14-C15": bt[14] - bt[15], "C13-C15": bt[13] - bt[15], "C11-C14": bt[11] - bt[14],
             "TRI": (bt[11] - bt[14]) + (bt[15] - bt[14])}
    claro = acm == 0
    ok_cuadro = claro[:, corona].mean(1) >= 0.3
    slot = np.array([s for _, s in hh])
    res = {}
    for nom, X in pares.items():
        X = np.where(claro, X, np.nan)
        X[~ok_cuadro] = np.nan
        Aa = np.full_like(X, np.nan)
        for s in np.unique(slot):
            i = slot == s
            Aa[i] = X[i] - np.nanmedian(X[i], axis=0)
        Aa = Aa - np.nanmedian(Aa[:, ctrl], axis=1)[:, None]
        v = Aa[:, corona]
        res[nom] = {"sigma1_K": float(np.nanstd(v)), "n": int(np.isfinite(v).sum())}
    base = res["C14-C15"]["sigma1_K"]
    for nom in res:
        res[nom]["razon_a_C14-C15"] = res[nom]["sigma1_K"] / base
    res["cuadros"] = int(len(hh))
    res["cuadros_con_corona_despejada"] = int(ok_cuadro.sum())
    return res


def blancos(bt, acm, hh, grupos):
    slot = np.array([s for _, s in hh])
    sel = (slot >= 17 * 6) & (slot < 19 * 6)
    out = {}
    for nom, px in grupos.items():
        v = np.where(acm[sel][:, px] == 0, bt[14][sel][:, px], np.nan)
        w = np.where(acm[sel][:, px] == 0, (bt[13] - bt[14])[sel][:, px], np.nan)
        out[nom] = {"BT14_p10": float(np.nanpercentile(v, 10)), "BT14_mediana": float(np.nanmedian(v)),
                    "BT14_p90": float(np.nanpercentile(v, 90)), "n": int(np.isfinite(v).sum()),
                    "BT13_menos_BT14_mediana_obs": float(np.nanmedian(w))}
    return out


def main():
    out = {}
    r, pix, dist = ruido_s35e()
    out["s35e_C14-C15_primavera_2025"] = r
    print("S35e", json.dumps(r)[:300], flush=True)
    ll = np.load(LATLON)
    DIST = hav(ll["lat"], ll["lon"], *CRATER).ravel()
    zdem = np.load(DEM)["zdem"].ravel()
    corona = pix[(dist >= 4) & (dist <= 12)]
    cumbre = np.flatnonzero(DIST < 4.0)
    ctrl = np.flatnonzero(DIST > 45.0)
    out["geometria"] = {"corona_4_12km_px": int(len(corona)), "cota_corona_mediana_m": float(np.median(zdem[corona])),
                        "cota_corona_p10_p90_m": [float(np.percentile(zdem[corona], 10)), float(np.percentile(zdem[corona], 90))],
                        "cumbre_px": int(len(cumbre)), "cota_cumbre_mediana_m": float(np.median(zdem[cumbre])),
                        "control_px": int(len(ctrl))}
    d25 = [datetime(2025, 9, 21) + timedelta(days=3 * i) for i in range(21)]
    d26 = [datetime(2026, 1, 5) + timedelta(days=3 * i) for i in range(18)]
    for nom, args, dias in (("primavera_2025", (P25, S22D, S22D), d25), ("verano_2026", (V26, V26, V26), d26)):
        bt, acm, hh = leer_muestra(*args, dias)
        if len(hh) == 0:
            out[nom] = {"cuadros": 0}
            continue
        out[nom] = {"anomalia": anomalias(bt, acm, hh, corona, ctrl),
                    "blancos_superficie": blancos(bt, acm, hh, {"corona": corona, "cumbre": cumbre})}
        print(nom, json.dumps(out[nom])[:600], flush=True)
    json.dump(out, open(os.path.join(RES, "s36c_ruido.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
