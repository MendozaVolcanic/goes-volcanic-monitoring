r"""S47 frente C: temperatura de la corona de Chillán en las pasadas de VIIRS de invierno y de primavera de 2025.

Por qué: S38d dio NO SIGUE con poder 0,98 para una pluma sintética de 0,5 K en invierno. S36c mostró que la señal de
una capa depende del contraste entre el suelo y el aire de la pluma. Aquí se mide, sólo con 2025 (sin pluma), cuánto
más fría está la corona de 3 a 20 km en invierno que en primavera a la hora de VIIRS.
Sólo lectura de cubos ya en D:, sólo pasadas de 2025. No se abre ningún cubo B ni dato de 2026.
Regla de pasada usable, simplificada de S36e: cumbre a 50 grados o menos y nube en el anillo de 20 a 40 km de 0,30 o
menos (nube: BT15 < 250 K, o M05 > 0,30 con NDSI < 0,30). Es una aproximación de la regla de S36e, no su código.
Uso: python -I -B c_contraste_invierno.py
"""
import json
import sys
from pathlib import Path

import numpy as np

CUBOS = {"invierno_2025 (01-07 a 20-09)": r"D:\goes_notas\s38\viirs_verano\cubo_chillan_I25.npz",
         "primavera_2025 (21-09 a 21-11)": r"D:\goes_notas\s36\s36e\cubo_chillan.npz"}
SALIDA = Path(__file__).resolve().parents[1] / "resultados" / "c_contraste_invierno.json"
PASO = 0.75


def main():
    out = {}
    for nombre, ruta in CUBOS.items():
        z = np.load(ruta, allow_pickle=True)
        meta = z["meta"]
        n = z["bt15"].shape[1]
        c = (n - 1) / 2
        yy, xx = np.mgrid[0:n, 0:n]
        d = np.hypot(xx - c, yy - c) * PASO
        corona = (d >= 3) & (d <= 20)
        anillo = (d >= 20) & (d <= 40)
        med, nieve, usadas = [], [], 0
        for i in range(meta.shape[0]):
            if not str(meta[i, 1]).startswith("2025"):
                continue
            bt = z["bt15"][i].astype(float)
            r5 = z["r5"][i].astype(float)
            r10 = z["r10"][i].astype(float)
            vza = z["vza"][i].astype(float)
            ic = int(round(c))
            if not np.isfinite(vza[ic, ic]) or vza[ic, ic] > 50:
                continue
            ndsi = (r5 - r10) / (r5 + r10)
            nube = (bt < 250) | ((r5 > 0.30) & (ndsi < 0.30))
            val = np.isfinite(bt)
            if val[anillo].mean() < 0.7 or val[corona].mean() < 0.9:
                continue
            if nube[anillo & val].mean() > 0.30:
                continue
            m = corona & val & ~nube
            if m.sum() < 500:
                continue
            usadas += 1
            med.append(float(np.median(bt[m])))
            nieve.append(float(((r5 > 0.30) & (ndsi >= 0.30))[m].mean()))
        med = np.array(med)
        out[nombre] = {"pasadas_usables_2025": usadas,
                       "BT15_corona_mediana_de_medianas_K": round(float(np.median(med)), 1),
                       "BT15_corona_p10_p90_K": [round(float(np.percentile(med, 10)), 1), round(float(np.percentile(med, 90)), 1)],
                       "fraccion_nieve_corona_mediana": round(float(np.median(nieve)), 2)}
    SALIDA.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
