r"""S36d post hoc (no decide): ¿cuánto difiere el rumbo de una pluma que TROPOMI sí ve del viento GFS 650-550 hPa?

Por qué: Chillán no dio días con pluma sobre el azar, así que no deja medir el desacuerdo TROPOMI-GFS que pedía la
pregunta. Planchón-Peteroa en 2025 sí tuvo pluma de SO2 visible muchos días (línea base roja del post hoc de calidad).
Con su rumbo por centroide (misma regla del criterio) y el GFS de la caché de S31d (2025-09-21 a 2025-11-21, misma
capa de 650 a 550 hPa, mismo lector) se mide cada cuánto el rumbo real de una pluma se aparta del GFS de 1 grado.
Planchón está a 190 km de Chillán y a otra altura de emisión; es una analogía, no el rumbo de Chillán.

Uso: python -I s36d_posthoc_rumbo_planchon.py   (con S36D_L2 si los recortes no están en D:)
"""
import json
import os
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s36d_medir as M  # noqa: E402

M.GFS_DIRS = M.GFS_DIRS + [r"D:\goes_notas\s31\s31d\gfs"]


def main():
    out = {}
    for qa in (20, 0):
        M.QA_MIN = qa
        gr = M.cargar()
        umbr = json.load(open(os.path.join(M.RES, f"s36d_posthoc_qa{qa:02d}.json"), encoding="utf-8"))["umbrales"]
        PL = M.por_dia(gr, M.PLANCHON)
        filas = []
        for d in sorted(PL):
            r = PL[d]
            if not (r["evaluable"] and r["S"] > umbr[r["grupo"]]["S95"] and r.get("rumbo") is not None):
                continue
            w = M.viento(r["hora"], M.PLANCHON)
            if w is None:
                continue
            filas.append({"dia": d, "S": round(r["S"], 1), "rumbo_tropomi": round(r["rumbo"], 1),
                          "dist_centroide_km": round(r["dist_centroide_km"], 1), "gfs_rumbo": round(w[0], 1),
                          "gfs_rapidez": round(w[1], 1), "dif": round(float(M.angdif(r["rumbo"], w[0])), 1)})
        dif = np.array([f["dif"] for f in filas])
        difv = np.array([f["dif"] for f in filas if f["gfs_rapidez"] >= M.V_MIN])
        out[f"qa > {qa / 100:.1f}"] = {
            "dias_con_rumbo_y_gfs": len(filas), "dif_mediana": float(np.median(dif)) if dif.size else None,
            "frac_le_30": float(np.mean(dif <= 30)) if dif.size else None,
            "frac_le_45": float(np.mean(dif <= 45)) if dif.size else None,
            "frac_gt_90": float(np.mean(dif > 90)) if dif.size else None,
            "con_gfs_ge_3ms": int(difv.size), "dif_mediana_gfs_ge_3ms": float(np.median(difv)) if difv.size else None,
            "frac_le_45_gfs_ge_3ms": float(np.mean(difv <= 45)) if difv.size else None, "dias": filas}
        print(f"qa > {qa / 100:.1f}:", {k: v for k, v in out[f'qa > {qa / 100:.1f}'].items() if k != "dias"})
    json.dump(out, open(os.path.join(M.RES, "s36d_posthoc_rumbo_planchon.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
