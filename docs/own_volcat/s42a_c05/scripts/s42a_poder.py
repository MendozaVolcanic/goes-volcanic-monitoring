r"""S42a §4 y §5: contraste, plantillas, instrumento, falsa alarma y poder. Sólo lee GOES de 2025.
M es lineal en la imagen, así que lo pintado se suma a M sin rehacer la recta: cada cuadro entra con su coeficiente.
Uso: python -I -B s42a_poder.py [plantillas]   (con `plantillas` se detiene antes de leer reflectancias de GOES)
"""
import json
import os
import sys
import time
import warnings
from datetime import datetime, timedelta

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore", RuntimeWarning)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s42a_comun as S  # noqa: E402

N_REF, N_ENS, N_LIB, Q_FONDO = 2000, 1000, 300, 0.75
T0 = time.time()


def coef(u):
    """Coeficientes c[j, i]: D_j = R1_j - Σ c[j, i]·R0_i, los de la recta de s42a_comun.residuo."""
    t = np.array([-30.0, -20.0, 30.0, 40.0])
    A = np.c_[np.ones(u.sum()), t[u]]
    c = np.zeros((2, 4))
    c[:, u] = np.array([[1, 0.0], [1, 10.0]]) @ np.linalg.pinv(A)
    return c


def proyecta(pl, im, j):
    """Aporte a M (su lugar y los de comparación) de una imagen im en el cuadro de prueba j."""
    k = pl.j == j
    dr, dc = np.r_[0, pl.corr[:, 0]][:, None], np.r_[0, pl.corr[:, 1]][:, None]
    return (im[pl.r[k] + dr, pl.c[k] + dc] * pl.w[k]).sum(1) / (pl.w ** 2).sum()


def z_de(v):
    me = np.nanmedian(v[1:])
    return float(np.clip((v[0] - me) / (1.4826 * np.nanmedian(np.abs(v[1:] - me))), -S.TOPE, S.TOPE))


def main():
    out = {}
    g = S.geo()
    cont = {d: S.contraste(d) for d in S.DECIDEN}
    out["contraste_16um_dentro_y_anillo"] = {d: [[round(x, 3) for x in p] for p in v] for d, v in cont.items()}
    em = {d: S.Emision(d, [p[0] - p[1] for p in cont[d]], g) for d in S.DECIDEN}
    PL = {}
    out["plantillas"] = {}
    for d in S.DECIDEN:
        W, F = S.plantilla(em[d], d)
        util = F.max() >= 0.05 and W.max() > 0
        out["plantillas"][d] = {"f_media_max": round(float(F.max()), 3), "delta_rho_esperado_max": round(float(W.max()), 4), "util": bool(util)}
        if util:
            PL[d] = S.Plantilla(d, W, F, g)
            out["plantillas"][d] |= {"lugares_de_comparacion": len(PL[d].corr), "pixeles_entorno": int(PL[d].entorno.sum())}
    out["plantillas_utiles"] = len(PL)
    print(json.dumps(out, ensure_ascii=False, indent=0), f"{time.time() - T0:.0f} s", flush=True)
    ds = list(PL)
    # instrumento (§5)
    p = PL[ds[0]]
    v = sum(proyecta(p, p.W[j], j) for j in (0, 1))
    n0 = np.roll(p.W, 5, 2)
    rec = np.array([np.full(g.shape, 0.1 + 0.001 * t) for t in (-30, -20, 0, 10, 30, 40)])
    Dr = S.residuo(rec[2:4], rec[[0, 1, 4, 5]], np.ones(4, bool))
    out["instrumento"] = {"M_plantilla": round(float(v[0]), 4), "M_recta": round(float(p.M(Dr)[0]), 6),
                          "M_corrida_5_pixeles": round(float(p.M(n0)[0]), 4), "M_comun_igual": round(float(p.M(p.W)[0]), 4)}
    print(out["instrumento"], flush=True)
    assert abs(v[0] - 1) < 1e-3 and abs(out["instrumento"]["M_recta"]) < 1e-6 and abs(out["instrumento"]["M_corrida_5_pixeles"]) < 0.2
    if len(sys.argv) > 1:
        return
    rng = np.random.default_rng(42)
    # biblioteca de lo pintado, ya proyectado sobre cada plantilla
    sen, fon = {}, {}
    for d in ds:
        s1, _ = S.slots(d)
        mm = [S.minutos(d, f"{s // 60:02d}:{s % 60:02d}") for s in s1]
        sen[d] = []
        for _ in range(N_LIB):
            vv, hh = rng.uniform(0, S.VMAX), rng.uniform(S.H0, S.H1)
            sen[d].append(sum(proyecta(PL[d], em[d].pinta(mm[j], vv, hh, existe=True)[0], j) for j in (0, 1)))
    # criterio §4: el fondo se sortea entre los siete días, también los de plantilla no útil (la corrida 1 usó sólo cinco)
    ims = [em[S.DECIDEN[rng.integers(len(S.DECIDEN))]].pinta(0.0, 0.0, rng.uniform(S.H0, S.H1))[0] for _ in range(N_LIB)]
    for d in ds:
        fon[d] = [[proyecta(PL[d], im, j) for j in (0, 1)] for im in ims]
    print("biblioteca", f"{time.time() - T0:.0f} s", flush=True)
    # 2025
    V, U, nieve, ev, motivo = {}, {}, {}, [], {"sin_dato": 0, "nube": 0}
    e, n = g.km_desde(*S.C.CRATER)
    cono = np.hypot(e, n) <= 5
    for k in range(101):
        dia = datetime(2025, 9, 1) + timedelta(days=k)
        R = {s: S.rho(dia + timedelta(minutes=s), g) for s in range(840, 930, 10)}
        ok = True
        for d in ds:
            s1, s0 = S.slots(d)
            R1, R0 = [R[s] for s in s1], [R[s] for s in s0]
            u = S.usa_fondo(R1, R0, PL[d])
            if u is None:
                ok = False
                motivo["sin_dato" if not all(np.isfinite(r).any() for r in R1) else "nube"] += 1
                break
            D = S.residuo(R1, R0, u)
            V[k, d] = sum(proyecta(PL[d], D[j], j) for j in (0, 1))
            U[k, d] = coef(u)
        if ok:
            ev.append(k)
            nieve[k] = float(np.nanmedian(np.nanmedian([R[s] for s in range(840, 930, 10)], 0)[cono]))
    out["dias_2025_evaluables"], out["dias_2025_descartados"] = len(ev), motivo
    out["dias_2025"] = [f"{datetime(2025, 9, 1) + timedelta(days=k):%m-%d}" for k in ev]
    Z0 = {(k, d): z_de(V[k, d]) for k in ev for d in ds}
    out["Z_2025"] = {d: {"mediana": round(float(np.median([Z0[k, d] for k in ev])), 2), "sd": round(float(np.std([Z0[k, d] for k in ev])), 2),
                         "ruido_M_sd": round(float(np.std([V[k, d][0] - np.nanmedian(V[k, d][1:]) for k in ev])), 2)} for d in ds} if ev else {}
    print("2025", len(ev), motivo, out["Z_2025"], f"{time.time() - T0:.0f} s", flush=True)

    def sortea(dias, m, r, k=0.0, fondo=False):
        pl = r.permutation(len(ds))[:m]
        z = []
        for q, i in zip(r.choice(dias, m, replace=False), pl):
            d = ds[i]
            if k == 0 and not fondo:
                z.append(Z0[q, d])
                continue
            x = V[q, d] + k * sen[d][r.integers(N_LIB)]
            if fondo:
                for b in range(4):
                    if r.random() < Q_FONDO:
                        a = fon[d][r.integers(N_LIB)]
                        x = x - k * (U[q, d][0, b] * a[0] + U[q, d][1, b] * a[1])
            z.append(z_de(x))
        return np.array(z)

    def umbral(dias, m, r):
        a = np.quantile([sortea(dias, m, r).mean() for _ in range(N_REF)], 0.95)
        return a, np.quantile([sortea(dias, m - 1, r).mean() for _ in range(N_REF)], 0.90)

    def detecta(z, c):
        return z.mean() > c[0] and ((z.sum() - z) / (len(z) - 1)).min() > c[1]

    if len(ev) >= 20 and len(ds) >= 5:
        mit = [np.array(ev[0::2]), np.array(ev[1::2])]
        osc = set(sorted(ev, key=lambda k: nieve[k])[: len(ev) // 2])
        m = len(ds)
        c7 = [umbral(x, m, rng) for x in mit]
        out["umbrales_por_mitad"] = np.round(c7, 3).tolist()

        def frac(k, fondo, m=m, c=c7, filtro=None):
            t = []
            for h in (0, 1):
                dd = mit[1 - h] if filtro is None else np.array([x for x in mit[1 - h] if x in filtro])
                if len(dd) < m:
                    return None
                t.append(np.mean([detecta(sortea(dd, m, rng, k, fondo), c[h]) for _ in range(N_ENS)]))
            return [round(float(np.mean(t)), 3)] + [round(float(x), 3) for x in t]
        P = {"falsa_alarma": frac(0, False), "k=1 con fondo (DECIDE)": frac(1, True), "k=1 sin fondo": frac(1, False)}
        print(P, f"{time.time() - T0:.0f} s", flush=True)
        for k in (0.5, 0.8, 2):
            P[f"k={k} con fondo"] = frac(k, True)
        P["k=1 con fondo, mitad nevada"] = frac(1, True, filtro=osc)
        P["falsa_alarma, mitad nevada"] = frac(0, False, filtro=osc)
        out["fraccion_que_detecta [promedio, mitad A, mitad B]"] = P
        # tamaño de la señal: Z medio por día con y sin emisiones de fondo
        out["Z_medio_pintado"] = {d: {str(fo): round(float(np.mean([z_de(V[q, d] + sen[d][rng.integers(N_LIB)] - (sum(
            (rng.random() < Q_FONDO) * (U[q, d][0, b] * fon[d][i][0] + U[q, d][1, b] * fon[d][i][1]) for b, i in enumerate(rng.integers(N_LIB, size=4))) if fo else 0))
            for q in ev for _ in range(5)])), 2) for fo in (False, True)} for d in ds}
        listo = P["falsa_alarma"][0] <= 0.08 and P["k=1 con fondo (DECIDE)"][0] >= 0.80
    else:
        listo = False
    out["compuerta"] = "LISTA PARA MEDIR" if listo else "SIN PODER"
    json.dump(out, open(os.path.join(S.RES, "s42a_poder.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ("dias_2025",)}, ensure_ascii=False, indent=1))
    print("COMPUERTA:", out["compuerta"], f"{time.time() - T0:.0f} s")


if __name__ == "__main__":
    main()
