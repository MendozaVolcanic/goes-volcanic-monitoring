r"""S42d §4: instrumento, falsa alarma y poder con GOES de 2025 y los horarios congelados de 2026. No lee GOES de 2026.
Uso: python -I -B s42d_poder.py
"""
import json
import os
import sys
import time
import warnings
from datetime import datetime

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore", RuntimeWarning)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s42d_comun as S  # noqa: E402

NEXP, CERCA = 1000, 9                               # experimentos; días de calendario de holgura
Y25 = r"D:\goes_notas\s42\d\y2025.npy"


def horarios():
    X = np.load(S.SEL)
    dia = np.arange(len(X)) + 9                      # 0 = 1 de octubre
    ok = np.isfinite(X).sum(1) >= S.NARM + 1 + S.GL_MIN
    return X[ok], dia[ok]


def reparte(dia, J, rng):
    """Un día distinto de 2025 para cada horario, a CERCA días de calendario o menos."""
    while True:
        libre, out = np.ones(J, bool), np.zeros(len(dia), int)
        for k in rng.permutation(len(dia)):
            c = [j for j in range(max(0, dia[k] - CERCA), min(J, dia[k] + CERCA + 1)) if libre[j]]
            if not c:
                break
            out[k] = c[rng.integers(len(c))]
            libre[out[k]] = False
        else:
            return out


def pinta(Y, X, js, lib, k, p0, rng):
    """Emisiones en cada cuadro con probabilidad p0 sin pulso, que sube hasta 1 con 5 min de pulso en los 10 previos."""
    x = np.nan_to_num(X)
    p = p0 + (1 - p0) * np.minimum(1, x / 0.5)
    return Y[js] + k * (rng.random(x.shape) < p) * lib[rng.integers(len(lib), size=x.shape)]


def fraccion(PR, Y, X, dia, lib, k, p0, sem, n=NEXP):
    rng, r, u = np.random.default_rng(sem), [], []
    for _ in range(n):
        js = reparte(dia, len(Y), rng)
        t = S.prueba(*PR.z(pinta(Y, X, js, lib, k, p0, rng) if k else Y[js], js), rng)
        r.append(S.detecta(t))
        u.append(t is not None)
    return [round(float(np.mean(r)), 3), round(float(np.mean(u)), 3)]


def main():
    t0, out = time.time(), {}
    g = S.geo()
    st = S.Sitio(g)
    out["pixeles_disco_anillo_entorno"] = [int((st.w > 0).sum()), int(st.anillo.sum()), int(st.entorno.sum())]
    if os.path.exists(Y25):
        Y = np.load(Y25)
    else:
        Y = S.serie(st, g, datetime(2025, 10, 1), 61)
        np.save(Y25, Y)
    limpio = np.isfinite(Y)
    out["cuadros_2025_limpios"] = [int(limpio.sum()), int(limpio.size)]
    lib = S.biblioteca(g, st)
    out["emision_en_y"] = {"media": round(float(lib.mean()), 4), "p10_p50_p90": np.round(np.quantile(lib, [.1, .5, .9]), 4).tolist()}
    X, dia = horarios()
    PR, Y0 = S.Pares(X, limpio), np.nan_to_num(Y)
    # ruido entre cuadros, sin la parte lenta del día
    res = [y[m] - S.BASE[m] @ np.linalg.lstsq(S.BASE[m], y[m], rcond=None)[0] for y, m in zip(Y, limpio) if m.sum() >= 13]
    sd = [r.std() * np.sqrt(len(r) / (len(r) - S.NARM)) for r in res]
    out["ruido_y_p25_p50_p75_por_dia"] = np.round(np.quantile(sd, [.25, .5, .75]), 4).tolist()
    # instrumento
    js = reparte(dia, 61, np.random.default_rng(1))
    d = np.arange(len(js))
    A, B = PR.z(np.nan_to_num(X), js)
    out["instrumento"] = {"p_si_y_es_la_dosis": S.prueba(A, B, np.random.default_rng(2))[1],
                          "numerador_max_si_y_es_lento": float(np.abs((PR.px[d, js] * S.BASE[:, 1]).sum(1)).max())}
    assert out["instrumento"]["p_si_y_es_la_dosis"] <= 0.002 and out["instrumento"]["numerador_max_si_y_es_lento"] < 1e-5
    print(json.dumps(out, ensure_ascii=False), f"{time.time() - t0:.0f} s", flush=True)
    F = {}
    for nom, k, p0 in [("falsa_alarma (DECIDE)", 0, 0), ("poder k=1 p0=0,50 (DECIDE)", 1, .5), ("k=1 p0=0,75", 1, .75), ("k=1 p0=0,25", 1, .25),
                       ("k=1 p0=0", 1, 0), ("k=0,5 p0=0,50", .5, .5), ("k=2 p0=0,50", 2, .5)]:
        F[nom] = fraccion(PR, Y0, X, dia, lib, k, p0, 42)
        print(nom, F[nom], f"{time.time() - t0:.0f} s", flush=True)
    out["fraccion [detecta, evaluable]"] = F
    listo = F["falsa_alarma (DECIDE)"][0] <= 0.08 and F["poder k=1 p0=0,50 (DECIDE)"][0] >= 0.80
    out["compuerta"] = "LISTA PARA MEDIR" if listo else "SIN PODER"
    json.dump(out, open(os.path.join(S.RES, "s42d_poder.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("COMPUERTA:", out["compuerta"])


if __name__ == "__main__":
    main()
