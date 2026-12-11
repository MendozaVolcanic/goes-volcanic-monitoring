r"""S38d: ¿cuánta agua hay en la corona de cada volcán? Criterio geográfico para elegir controles ANTES de medir.

Por qué: en S38c Antuco, sin pluma, siguió al viento igual que Chillán con pluma. La sospecha es la Laguna del Laja,
dentro de su corona: el agua y la tierra responden distinto al viento. Para elegir controles por geografía y no por
resultado, se mide el agua con los datos de VIIRS de la primavera de 2025 (ya usados, sin pluma): una celda es agua si,
en la mayoría de las pasadas, es oscura a la vez en el rojo (M05 < 0,10) y en 1,6 µm (M10 < 0,05). La nieve es clara
en el rojo; la roca y la vegetación, claras en 1,6 µm; la nube, clara en los dos.

Uso: python -I -B s38_agua.py   -> resultados/s38_agua.json
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s38_medir as S  # noqa: E402

M, C = S.M, S.C
COR = (3.0, 20.0)
R5_AGUA, R10_AGUA, FRAC = 0.10, 0.05, 0.5

if __name__ == "__main__":
    S.usar("primavera")
    out = {"regla": f"celda agua si M05 < {R5_AGUA} y M10 < {R10_AGUA} en al menos {FRAC:.0%} de las pasadas con dato; "
                    f"corona {COR[0]} a {COR[1]} km sin corregir"}
    cor = (M.GR >= COR[0]) & (M.GR <= COR[1])
    for v in C.VOLCANES:
        meta, c = S.cargar(v)
        anio = np.array([t.year for _, t in meta])
        r5, r10 = c["r5"][anio == 2025], c["r10"][anio == 2025]
        hay = np.isfinite(r5) & np.isfinite(r10)
        oscuro = (r5 < R5_AGUA) & (r10 < R10_AGUA) & hay
        frac = oscuro.sum(0) / np.maximum(hay.sum(0), 1)
        agua = (frac >= FRAC) & (hay.sum(0) >= 10)
        km2 = float(agua[cor].sum() * C.CELDA ** 2)
        yy, xx = np.nonzero(agua & cor)
        az = (np.degrees(np.arctan2(M.GX[agua & cor], M.GY[agua & cor])) % 360) if len(yy) else np.array([])
        out[v] = {"celdas_agua_corona": int(agua[cor].sum()), "km2_agua_corona": km2,
                  "frac_corona": float(agua[cor].mean()),
                  "rumbo_medio_agua": None if not len(az) else
                  float(np.degrees(np.arctan2(np.sin(np.radians(az)).mean(), np.cos(np.radians(az)).mean())) % 360)}
        print(v, out[v], flush=True)
    with open(os.path.join(S.RES, "s38_agua.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
