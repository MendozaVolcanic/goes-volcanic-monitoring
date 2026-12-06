r"""S35e, POST HOC (no decide; escrito después de ver el rótulo SIGUE AL VIENTO): qué tan grande y qué tan frágil.

Por qué: el rótulo salió con p26 = 0,032 y 28 días, y un control informativo (Antuco 2025) dio p = 0,021. Antes de leer
el rótulo como evidencia hay que saber (1) el tamaño del efecto contra el nulo de cada prueba (T menos la media de T*,
en K y en desviaciones del nulo, en las seis pruebas) y (2) cuánto se mueve p26 al sacar un día a la vez.
Uso: python -I -B s35e_posthoc.py   (escribe resultados/s35e_posthoc.json)
"""
import json
import os
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s35e_medir as E  # noqa: E402

rng = np.random.default_rng(7)
out = {"aviso": "POST HOC: no cambia el rótulo del criterio", "pruebas": {}}
mats = {}
for sitio in E.SITIOS:
    for anio in ("2026", "2025"):
        z = np.load(os.path.join(E.CACHE, f"{sitio}_{anio}.npz"))
        keep = E.dias_validos(anio, z["A"].shape[0])
        Mx = E.matriz(z["A"][keep], z["G"][keep], z["TH"][keep], z["SP"][keep], z["az"])
        mats[f"{sitio} {anio}"] = Mx
        n = Mx.shape[0]
        ar = np.arange(n)
        T = np.nanmean(Mx[ar, ar])
        perms = np.argsort(rng.random((10000, n)), axis=1)
        Ts = np.nanmean(Mx[ar[None, :], perms], axis=1)
        out["pruebas"][f"{sitio} {anio}"] = {"T": round(float(T), 4), "media_nulo": round(float(Ts.mean()), 4),
                                             "sd_nulo": round(float(Ts.std()), 4),
                                             "efecto_K": round(float(T - Ts.mean()), 4),
                                             "efecto_en_sd": round(float((T - Ts.mean()) / Ts.std()), 2)}
        print(sitio, anio, out["pruebas"][f"{sitio} {anio}"], flush=True)
Mx = mats["chillan 2026"]
ev = np.flatnonzero(np.isfinite(np.diag(Mx)))
pj = []
for d in ev:
    k = np.array([i for i in range(Mx.shape[0]) if i != d])
    pj.append(E.prueba(Mx[np.ix_(k, k)], 4000, rng)[1])
out["chillan_2026_sacando_un_dia"] = {"p_min": round(min(pj), 4), "p_mediana": round(float(np.median(pj)), 4),
                                      "p_max": round(max(pj), 4), "dias_que_lo_llevan_sobre_005": int(sum(p > 0.05 for p in pj)),
                                      "de": len(pj)}
print("jackknife", out["chillan_2026_sacando_un_dia"], flush=True)
with open(os.path.join(os.path.dirname(AQUI), "resultados", "s35e_posthoc.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
