r"""S41 §3 a §5: mapas f de los contornos, comprobaciones del instrumento y poder con días de 2025. No lee GOES de 2026.
Por qué así: la prueba compara cada píxel consigo mismo entre días, así que el ruido que importa es cuánto cambia A de un
día a otro; 2025 lo da sin gastar los datos de 2026. Reusa sin cambiarlos s34c_medir (A de 2025) y s20b_comun (paralaje).
Límite declarado: no se corrige la paralaje propia de Sentinel-2 y Landsat (casi cenital, bajo 0,3 km).
Uso: python -I -B s41_poder.py <cache.npz>   (escribe resultados/s41_poder.json; el caché guarda A de 2025)
"""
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
RES = os.path.join(AQUI, "..", "resultados")
sys.path.insert(0, os.path.join(OV, "s34c_pixel_crudo", "scripts"))
sys.path.insert(0, os.path.join(OV, "s20b_verdad_alta_res", "scripts"))
import s34c_medir as S  # noqa: E402
import s20b_comun as F  # noqa: E402
Z, B, M, H24 = S.Z, S.B, S.M, S.H24

H_M, F_MIN, F_EV = 4000.0, 0.02, 0.05
N_ENS, N_PERM, SEM = 500, 499, 41
SLOT = {"14:53": "14:40", "14:43": "14:30", "14:34": "14:30"}   # cuadro que barre Chillán más cerca (inicio + 7,9 min)
AREA = F.area_pixel_km2()


def mapa(elipses, h=H_M):
    x, y = np.meshgrid((F.XX - F.CX) / 1000, (F.YY - F.CY) / 1000)
    m = np.zeros((F.N, F.N), bool)
    for cx, cy, a, b, g in elipses:
        t = np.radians(g)
        u = (x - cx) * np.cos(t) + (y - cy) * np.sin(t)
        v = -(x - cx) * np.sin(t) + (y - cy) * np.cos(t)
        m |= (u / a) ** 2 + (v / b) ** 2 <= 1
    return F.acumular(m, h) / AREA


def a_2025(cache):
    if os.path.exists(cache):
        z = np.load(cache)
        return z["A"], z["G"]
    btd = np.asarray(np.load(Z._npy("r25_btd")))
    acm = np.load(Z._npy("r25_acm"))
    hay = np.isfinite(btd[:, :, Z.ZONA[0]])
    FD, DIN = Z.nubes(acm, Z.costumbre(acm, hay))
    G = FD <= B.G_MAX
    USA = G & H24.despejada("chillan", acm) & hay
    X = np.ascontiguousarray(btd[:, :, S.PIX])
    IP = np.arange(len(S.PIX))
    A = X - np.array([Z.base(X, USA, IP, excl=d) for d in range(Z.NR)]) - S.regional_px(btd, DIN, Z.base(btd, USA, Z.CTRL), S.PIX)
    np.savez_compressed(cache, A=A, G=G)
    return A, G


def estad(A, f, libres, perms):
    """T observado y T de cada permutación. A[e, p] y f[e, p]; A que falta se omite de las dos sumas."""
    A = A - np.nanmedian(A[:, libres], 1)[:, None]
    ok = np.isfinite(A)
    n = np.maximum(ok.sum(0), 1)
    Ac = np.where(ok, A - np.nansum(A, 0) / n, 0.0)

    def t(fp):
        fc = np.where(ok, fp - (np.where(ok, fp, 0).sum(0) / n), 0.0)
        d = (fc ** 2).sum()
        return (fc * Ac).sum() / d if d > 0 else 0.0
    return t(f), np.array([t(f[q]) for q in perms])


def main():
    t0 = time.time()
    P = json.load(open(os.path.join(RES, "contornos_2026-12-24.json"), encoding="utf-8"))
    dias = sorted(d for d, v in P["pasadas"].items() if v["rotulo"] != "NO DECIDIBLE")
    f = np.array([mapa(P["pasadas"][d]["elipses"]).ravel()[S.PIX] for d in dias])
    sl = np.array([M.slot(SLOT[P["pasadas"][d]["hora"]]) for d in dias])
    libres = np.flatnonzero((f < F_MIN).all(0))
    out = {"dias": dias, "n_pixeles": len(S.PIX), "pixeles_libres": int(len(libres)), "f_max": {d: round(float(x.max()), 3) for d, x in zip(dias, f)},
           "f_suma": {d: round(float(x.sum()), 3) for d, x in zip(dias, f)}, "suma_f2_centrada": None,
           "pasadas_con_f_ge_005": int((f.max(1) >= F_EV).sum())}
    fc2 = ((f - f.mean(0)) ** 2).sum(1)
    out["peso_de_cada_dia"] = {d: round(float(x), 3) for d, x in zip(dias, fc2 / fc2.sum())}
    out["suma_f2_centrada"] = round(float(fc2.sum()), 4)
    r = mapa(P["informativas"]["2026-11-08"]["elipses"])
    out["comparacion_0811_pixel_44_46"] = [round(float(r[44, 46]), 3), 0.43]
    rng = np.random.default_rng(SEM)
    # instrumento: relación exacta conocida
    sint = -3 * f + rng.normal(size=len(S.PIX)) + rng.normal(size=(len(dias), 1))
    sint[:, libres] = rng.normal(size=(len(dias), 1))        # los libres sólo llevan el término del día
    base = rng.normal(size=len(S.PIX))
    dia = rng.normal(size=(len(dias), 1))
    fl = f.copy()
    fl[:, libres] = 0
    sint = -3 * fl + base + dia
    T, _ = estad(sint, fl, libres, [])
    Tm, _ = estad(sint, np.roll(fl, 1, 0), libres, [])
    out["instrumento"] = {"T_exacto": round(float(T), 4), "T_dias_corridos": round(float(Tm), 3)}
    assert abs(T + 3) < 0.01 and abs(Tm + 3) > 0.5, out["instrumento"]
    print(json.dumps(out, ensure_ascii=False), flush=True)
    A25, G = a_2025(sys.argv[1])
    ev = [d for d in range(Z.NR) if all(G[d, s] and np.isfinite(A25[d, s]).mean() >= 0.5 for s in set(sl.tolist()))]
    out["dias_2025_evaluables"] = len(ev)
    x = np.concatenate([A25[ev, s] - np.nanmedian(A25[ev, s][:, libres], 1)[:, None] for s in set(sl.tolist())])
    out["ruido_dia_a_dia_K_mediana_pixel"] = round(float(np.nanmedian(np.nanstd(x, 0))), 3)
    cub = np.flatnonzero(f.max(0) >= F_EV)
    out["ruido_K_pixeles_cubiertos"] = round(float(np.nanmedian(np.nanstd(x[:, cub], 0))), 3)
    print(f"2025 listo en {time.time() - t0:.0f} s", len(ev), "días;", out["ruido_dia_a_dia_K_mediana_pixel"], out["ruido_K_pixeles_cubiertos"], flush=True)
    out["poder"] = {}
    for frac in (1.0, 0.7):
        for g in (0.0, 2.0, 5.0):
            rng = np.random.default_rng(SEM + 1)
            hit, Ts = 0, []
            for _ in range(N_ENS):
                k = np.sort(rng.choice(len(dias), int(round(frac * len(dias))), replace=False))
                d = np.sort(rng.choice(ev, len(k), replace=False))
                A = A25[d, sl[k]] - g * f[k]
                T, Tp = estad(A, f[k], libres, [rng.permutation(len(k)) for _ in range(N_PERM)])
                hit += (1 + (Tp <= T).sum()) / (N_PERM + 1) <= 0.05
                Ts.append(T)
            out["poder"][f"{int(frac * 100)}% pasadas, g={g:g} K"] = {"fraccion_que_rechaza": hit / N_ENS, "T_mediana": round(float(np.median(Ts)), 2), "T_sd": round(float(np.std(Ts)), 2)}
            print(frac, g, out["poder"][f"{int(frac * 100)}% pasadas, g={g:g} K"], f"{time.time() - t0:.0f} s", flush=True)
    p0, p2 = (out["poder"][f"100% pasadas, g={g} K"]["fraccion_que_rechaza"] for g in (0, 2))
    listo = p0 <= 0.08 and p2 >= 0.80 and len(dias) >= 8 and out["pasadas_con_f_ge_005"] >= 5
    out["compuerta"] = "LISTA PARA MEDIR" if listo else "SIN PODER"
    json.dump(out, open(os.path.join(RES, "s41_poder.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("COMPUERTA:", out["compuerta"], f"{time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
