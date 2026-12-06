r"""S35e, POST HOC de S36 (no decide; escrito después del rótulo SIGUE AL VIENTO): ¿de qué días sale la señal?

Por qué: un control informativo sin pluma (Antuco 2025) dio p 0,021, al nivel de Chillán 2026. Antes de leer la señal
como pluma hay que saber qué días la llevan y si, esos mismos días, las cumbres vecinas (misma meteorología, sin pluma)
muestran lo mismo.

Contribución del día d: c_d = M[d, d] menos la media de M[d, e] sobre los vientos e del mismo año y volcán (cuánto más
frío queda el lado a sotavento con el viento de su propio día que con el de un día cualquiera). Se informa por cuadrante
del rumbo medio de sotavento del día, p sin los días con rumbo de 180° a 360° (viento hacia el O), y la comparación
por fecha contra Antuco y Longaví en los días hacia el O de cualquiera de los tres.
Uso: python -I -B s36_posthoc_dias_oeste.py   (escribe resultados/s36_posthoc_dias_oeste.json)
"""
import json
import os
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s35e_medir as E  # noqa: E402

RES = os.path.join(os.path.dirname(AQUI), "resultados")
CUAD = [(0, 90, "NE"), (90, 180, "SE"), (180, 270, "SO"), (270, 360, "NO")]
rng = np.random.default_rng(11)
res = json.load(open(os.path.join(RES, "s35e_resultado.json"), encoding="utf-8"))
out = {"aviso": "POST HOC: no cambia el rótulo de S35e", "pruebas": {}, "por_fecha": {}}
C = {}
for k in ("chillan 2026", "antuco 2026", "longavi 2026", "chillan 2025", "antuco 2025", "longavi 2025"):
    s, a = k.split()
    z = np.load(os.path.join(E.CACHE, f"{s}_{a}.npz"))
    keep = E.dias_validos(a, z["A"].shape[0])
    Mx = E.matriz(z["A"][keep], z["G"][keep], z["TH"][keep], z["SP"][keep], z["az"])
    dias = res["pruebas"][k]["dias"]
    R = np.array([np.nan if d["rumbo"] is None else d["rumbo"] for d in dias])
    c = np.diag(Mx) - np.nanmean(Mx, axis=1)
    ev = np.isfinite(c)
    cu = {}
    for lo, hi, nm in CUAD:
        m = ev & (R >= lo) & (R < hi)
        cu[nm] = {"n": int(m.sum()), "c_medio_K": None if not m.any() else round(float(c[m].mean()), 4),
                  "error_tipico_K": None if m.sum() < 2 else round(float(c[m].std(ddof=1) / np.sqrt(m.sum())), 4)}
    sub = np.flatnonzero(~((R >= 180) & (R < 360)))
    p_sub = E.prueba(Mx[np.ix_(sub, sub)], 10000, rng)[1]
    out["pruebas"][k] = {"p_criterio": res["pruebas"][k]["p"], "por_cuadrante": cu,
                         "p_sin_dias_hacia_el_O": round(float(p_sub), 4)}
    C[k] = {d["dia"]: (float(cc), d["rumbo"]) for d, cc in zip(dias, c) if np.isfinite(cc)}
    print(k, out["pruebas"][k], flush=True)


def al_o(r):
    return r is not None and 180 <= r < 360


for a in ("2026", "2025"):
    filas = []
    for dia, (cc, ru) in sorted(C["chillan " + a].items()):
        if not (al_o(ru) or any(dia in C[f"{o} {a}"] and al_o(C[f"{o} {a}"][dia][1]) for o in ("antuco", "longavi"))):
            continue
        f = {"dia": dia, "chillan": [round(cc, 3), ru]}
        for o in ("antuco", "longavi"):
            f[o] = [round(C[f"{o} {a}"][dia][0], 3), C[f"{o} {a}"][dia][1]] if dia in C[f"{o} {a}"] else None
        filas.append(f)
    out["por_fecha"][a] = filas
    for f in filas:
        print(a, f, flush=True)
with open(os.path.join(RES, "s36_posthoc_dias_oeste.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
