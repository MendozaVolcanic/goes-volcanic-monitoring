r"""S38b, POST HOC (escrito después de ver la tabla de B; no decide nada): ¿la cuña más fría apunta hacia el viento GFS?

Por qué: en B la cuña más fría de cada pasada quedó casi siempre a menos de 15 a 20° del rumbo del viento, también el
02-12, con viento al E. Antes de leerlo como pluma hay que ver si pasa igual sin pluma (Chillán en el verano 2025-26) y
en los controles. Si pasa igual, es meteorología o terreno que el viento ordena, no la pluma.

Uso: python -I -B s38_posthoc_viento.py   -> resultados/s38_posthoc_viento.json
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s38_camaras as K  # noqa: E402

NPERM, SEMILLA = 10000, 0


def resumen(filas):
    ok = [f for f in filas if f["estado"] == "EVALUABLE" and np.isfinite(f["rumbo_min"])
          and np.isfinite(f["viento_rumbo"]) and f["viento_V"] >= K.M.V_MIN]
    if len(ok) < 5:
        return {"pasadas": len(ok)}
    rm = np.array([f["rumbo_min"] for f in ok])
    rv = np.array([f["viento_rumbo"] for f in ok])
    d = K.M.angdif(rm, rv)
    # nulo: el viento de otra pasada de la misma ventana y volcán (lo que el terreno o la costumbre dan solos)
    rng = np.random.default_rng(SEMILLA)
    nul = np.array([np.median(K.M.angdif(rm, rng.permutation(rv))) for _ in range(NPERM)])
    obs = float(np.median(d))
    return {"pasadas": len(ok), "mediana_dif_grados": obs, "frac_a_30": float(np.mean(d <= 30)),
            "nulo_mediana": float(np.median(nul)), "p": float((1 + np.sum(nul <= obs)) / (NPERM + 1)),
            "desv_rumbo_viento": float(np.std(rv))}


if __name__ == "__main__":
    out = {}
    for v in K.C.VOLCANES:
        for w in ("A", "B"):
            out[f"{v}_{w}"] = resumen(K.evaluar(v, w)[0])
            print(v, w, out[f"{v}_{w}"], flush=True)
    with open(os.path.join(K.RES, "s38_posthoc_viento.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
