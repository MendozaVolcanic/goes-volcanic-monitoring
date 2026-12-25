r"""S42a, INFORMATIVO y posterior al rótulo: poder con k = 1 según la probabilidad de que un cuadro de fondo traiga emisión.
Sólo 2025. Repite el orden de sorteos de s42a_poder.py (semilla 42) hasta los umbrales y se detiene si no salen iguales; no toca
s42a_poder.json. El poder usa 3.000 sorteos por mitad y la misma semilla en todas las probabilidades, para que la curva sea pareja.
Uso: python -I -B s42a_curva_fondo.py   (escribe resultados/s42a_curva_fondo.json)
"""
import json
import os
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore", RuntimeWarning)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s42a_comun as S  # noqa: E402
import s42a_poder as P  # noqa: E402

QS = [0.0, 0.15, 0.30, 0.45, 0.60, 0.75, 0.90]
N = 3000


def prepara():
    g, rng, NL = S.geo(), np.random.default_rng(42), P.N_LIB
    em = {d: S.Emision(d, [p[0] - p[1] for p in S.contraste(d)], g) for d in S.DECIDEN}
    PL = {}
    for d in S.DECIDEN:
        W, F = S.plantilla(em[d], d)
        if F.max() >= 0.05 and W.max() > 0:
            PL[d] = S.Plantilla(d, W, F, g)
    ds, sen, fon = list(PL), {}, {}
    for d in ds:
        mm = [S.minutos(d, f"{s // 60:02d}:{s % 60:02d}") for s in S.slots(d)[0]]
        sen[d] = []
        for _ in range(NL):
            v, h = rng.uniform(0, S.VMAX), rng.uniform(S.H0, S.H1)
            sen[d].append(sum(P.proyecta(PL[d], em[d].pinta(mm[j], v, h, existe=True)[0], j) for j in (0, 1)))
    ims = [em[S.DECIDEN[rng.integers(len(S.DECIDEN))]].pinta(0.0, 0.0, rng.uniform(S.H0, S.H1))[0] for _ in range(NL)]
    for d in ds:
        fon[d] = [[P.proyecta(PL[d], im, j) for j in (0, 1)] for im in ims]
    V, U, ev = {}, {}, []
    for k in range(101):
        dia = datetime(2025, 9, 1) + timedelta(days=k)
        R = {s: S.rho(dia + timedelta(minutes=s), g) for s in range(840, 930, 10)}
        for d in ds:
            s1, s0 = S.slots(d)
            R1, R0 = [R[s] for s in s1], [R[s] for s in s0]
            u = S.usa_fondo(R1, R0, PL[d])
            if u is None:
                break
            D = S.residuo(R1, R0, u)
            V[k, d], U[k, d] = sum(P.proyecta(PL[d], D[j], j) for j in (0, 1)), P.coef(u)
        else:
            ev.append(k)
    Z0 = {(k, d): P.z_de(V[k, d]) for k in ev for d in ds}
    mit = [np.array(ev[0::2]), np.array(ev[1::2])]

    def t(dias, m):
        pl = rng.permutation(len(ds))[:m]
        return np.mean([Z0[q, ds[i]] for q, i in zip(rng.choice(dias, m, replace=False), pl)])
    c = [(np.quantile([t(x, len(ds)) for _ in range(P.N_REF)], 0.95), np.quantile([t(x, len(ds) - 1) for _ in range(P.N_REF)], 0.90)) for x in mit]
    return ds, sen, fon, V, U, mit, c


def poder(a):
    q0, h, (ds, sen, fon, V, U, mit, c) = a
    r, n = np.random.default_rng(420 + h), 0
    for _ in range(N):
        pl, z = r.permutation(len(ds)), []
        for q, i in zip(r.choice(mit[1 - h], len(ds), replace=False), pl):
            d = ds[i]
            x = V[q, d] + sen[d][r.integers(P.N_LIB)]
            hay, cual = r.random(4) < q0, r.integers(P.N_LIB, size=4)
            for b in np.flatnonzero(hay):
                f = fon[d][cual[b]]
                x = x - (U[q, d][0, b] * f[0] + U[q, d][1, b] * f[1])
            z.append(P.z_de(x))
        z = np.array(z)
        n += z.mean() > c[h][0] and ((z.sum() - z) / (len(z) - 1)).min() > c[h][1]
    return n / N


def main():
    t0 = time.time()
    dat = prepara()
    ref = json.load(open(os.path.join(S.RES, "s42a_poder.json"), encoding="utf-8"))
    um = np.round(dat[-1], 3).tolist()
    print("umbrales", um, ref["umbrales_por_mitad"], f"{time.time() - t0:.0f} s", flush=True)
    assert um == ref["umbrales_por_mitad"], "los umbrales no se reproducen"
    with ProcessPoolExecutor(4) as ex:
        p = np.array(list(ex.map(poder, [(q, h, dat) for q in QS for h in (0, 1)]))).reshape(-1, 2)
    m = p.mean(1)
    ee = np.sqrt((p * (1 - p) / N).sum(1)) / 2
    out = {"nota": "INFORMATIVO, posterior al rótulo SIN PODER, que no cambia. Sólo 2025.", "sorteos_por_mitad": N,
           "curva": [{"prob_fondo": q, "poder": round(float(a), 3), "error_sorteo": round(float(e), 4), "mitades": np.round(x, 3).tolist()}
                     for q, a, e, x in zip(QS, m, ee, p)]}
    r = ref["fraccion_que_detecta [promedio, mitad A, mitad B]"]
    out["reproduccion"] = {}
    for q, k in ((0.0, "k=1 sin fondo"), (0.75, "k=1 con fondo (DECIDE)")):
        i, a = QS.index(q), np.array(r[k][1:])
        s = float(np.hypot(ee[i], np.sqrt((a * (1 - a) / P.N_ENS).sum()) / 2))
        out["reproduccion"][str(q)] = {"antes": r[k][0], "ahora": round(float(m[i]), 3), "diferencia_en_errores": round((m[i] - r[k][0]) / s, 2)}

    def cruce(y):
        i = np.flatnonzero((y[:-1] >= 0.8) & (y[1:] < 0.8))
        return float(QS[i[0]] + 0.15 * (y[i[0]] - 0.8) / (y[i[0]] - y[i[0] + 1])) if len(i) else np.nan
    g = np.random.default_rng(1)
    b = [cruce(m + g.normal(0, ee)) for _ in range(2000)]
    out["cruce_080"] = {"interpolado": round(cruce(m), 3), "intervalo_95_sorteo": np.round(np.nanquantile(b, [0.025, 0.975]), 3).tolist(),
                        "por_mitad": [None if np.isnan(c) else round(c, 3) for c in (cruce(p[:, 0]), cruce(p[:, 1]))]}
    json.dump(out, open(os.path.join(S.RES, "s42a_curva_fondo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False), f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
