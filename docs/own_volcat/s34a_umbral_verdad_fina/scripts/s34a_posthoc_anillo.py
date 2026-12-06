r"""S34a POST HOC (escrito después de ver SIN DATO en la Parte B; no cambia ningún rótulo).

Por qué: en los cuatro cuadros con verdad fina el anillo deja el píxel de la pluma en NaN. Aquí se mira por qué y dónde
quedaría el M1 crudo (antes de la máscara de borde de nube) del píxel de la pluma: rango contra el mismo píxel en 2025 y
en los 16 días de 2026 sin VOLCAT, a ±60 min, sin compuerta ni máscara (M1 crudo de S23a y S22b). Para el 08-11 el M1 no
existe: se informa cuántos controles de su cota tienen BT11 a ±PAR_K del píxel.
Uso: python -I -B s34a_posthoc_anillo.py
"""
import json
import os
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
OV = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, os.path.join(OV, "s25a_crater", "scripts"))
import s25a_medir as Z  # noqa: E402
B, M = Z.B, Z.M
SIN_V = ["2026-10-20", "2026-10-21", "2026-10-23", "2026-10-26", "2026-10-30", "2026-10-31", "2026-11-01",
         "2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-06", "2026-11-09", "2026-11-17",
         "2026-11-19", "2026-11-23"]


def main():
    AP = np.asarray(M.AP)
    m126 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_m1.npy")), np.load(os.path.join(B.TRAB, "nuevo_m1.npy"))])
    m125 = np.load(r"D:\goes_notas\s23\s23a\r25_m1.npy", mmap_mode="r")
    acm26 = np.load(os.path.join(B.TRAB, "dev_acm.npy"), mmap_mode="r")
    est26 = np.load(Z.ESTAT26)
    bt26 = np.load(os.path.join(B.TRAB, "dev_bt11.npy"), mmap_mode="r")      # sólo se usa en días de desarrollo
    sinv = [B.dia_idx(x) for x in SIN_V]
    out = []
    for f, hs, px in (("2026-10-25", ("14:20", "14:30"), (43, 44)), ("2026-11-08", ("14:40", "14:50"), (44, 46))):
        j = int(np.flatnonzero(AP == px[0] * M.NX + px[1])[0])
        d = B.dia_idx(f)
        for h in hs:
            s = M.slot(h)
            ys = [y for y in range(144) if M.dslot(y, s) <= 6]
            v = float(m126[d, s, j])
            r25 = np.asarray(m125[:, ys, j]).ravel()
            r25 = r25[np.isfinite(r25)]
            r26 = np.asarray(m126[np.array(sinv)][:, ys, j]).ravel()
            r26 = r26[np.isfinite(r26)]
            nd = B.dinamica(acm26[d, s], est26[s])
            fila = {"cuadro": f"{f} {h}", "pixel": px, "m1_crudo": None if not np.isfinite(v) else round(v, 3),
                    "borde_nube_dinamica": bool(B.borde(nd).ravel()[AP[j]]),
                    "nube_dinamica_a_1_px": int(sum(nd.reshape(M.NY, M.NX)[px[0] + a, px[1] + b]
                                                    for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)),
                    "rango_2025": float((r25 <= v).mean()) if np.isfinite(v) else None, "n_2025": int(r25.size),
                    "min_2025": round(float(r25.min()), 3),
                    "rango_2026_sin_VOLCAT": float((r26 <= v).mean()) if np.isfinite(v) else None,
                    "n_2026": int(r26.size)}
            if bt26 is not None and not np.isfinite(v):
                bt = np.asarray(bt26[d, s]).ravel()
                i = int(np.flatnonzero(AP == px[0] * M.NX + px[1])[0])
                c = M.CTRL_COTA[i]
                c = c[np.isfinite(bt[c])]
                fila["bt11_pixel"] = round(float(bt[AP[i]]), 2)
                fila["controles_cota"] = int(c.size)
                fila["controles_a_PAR_K"] = int((np.abs(bt[c] - bt[AP[i]]) <= M.PAR_K).sum())
                fila["MIN_PAR"] = int(M.MIN_PAR)
                fila["bt11_controles_p5_p50"] = [round(float(np.percentile(bt[c], q)), 2) for q in (5, 50)]
            out.append(fila)
            print(json.dumps(fila, ensure_ascii=False), flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(AQUI), "resultados", "s34a_posthoc_anillo.json"), "w",
                        encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
