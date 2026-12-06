r"""S34c POST HOC (escrito después de ver NO SIRVE; no cambia ningún rótulo).

Por qué: a q = 0,1 la regla del píxel crudo alcanza los cuatro cuadros con verdad fina en el píxel de la pluma, pero se
enciende 12 de 47 días diurnos de 2025. Aquí se describe qué hay en esos disparos de 2025: hora, píxel, distancia, cuánto
baja A, la fracción del anillo con nube dinámica (FD) y la máscara ACMF en el píxel que dispara (0 despejado, 1
probablemente despejado, 2 probablemente nublado, 3 nublado). Si los disparos de 2025 caen en píxeles nublados según la
ACMF y los cuatro de la verdad no, una regla nueva (con su propio criterio) podría excluir la nube EN el píxel, que no
es lo mismo que la máscara de borde que borró la pluma en S34a.
Uso: python -I -B s34c_posthoc.py
"""
import json
import os
import sys
from datetime import timedelta

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s34c_medir as S  # noqa: E402
Z, B, M, H24 = S.Z, S.B, S.M, S.H24


def main():
    btd25 = np.load(Z._npy("r25_btd"), mmap_mode="r")
    acm25 = np.load(Z._npy("r25_acm"))
    hay25 = np.isfinite(btd25[:, :, Z.ZONA[0]])
    est25 = Z.costumbre(acm25, hay25)
    FD25, DIN25 = Z.nubes(acm25, est25)
    G25 = FD25 <= B.G_MAX
    USA25 = G25 & H24.despejada("chillan", acm25) & hay25
    btd25 = np.asarray(btd25)
    bctrl = Z.base(btd25, USA25, Z.CTRL)
    C25 = S.regional_px(btd25, DIN25, bctrl, S.PIX)
    X25 = np.ascontiguousarray(btd25[:, :, S.PIX])
    IP = np.arange(len(S.PIX))
    BX = np.array([Z.base(X25, USA25, IP, excl=d) for d in range(Z.NR)])
    A25 = X25 - BX - C25
    EV25 = G25 & (np.isfinite(A25[:, :, :S.NC]).sum(2) >= S.MIN_PIX)
    UT = S.umbrales_todos(A25, EV25, [0.1])
    filas, dias = [], {}
    for d in range(Z.NR):
        b = S.bajo(A25[d], EV25[d], UT[d][:, :, 0])
        bp = S.bajo(A25[d - 1], EV25[d - 1], UT[d - 1][:, :, 0])[143] if d else None
        F, px = S.disparos_dia(b, bp)
        ok, on = S.dia_on(F, EV25[d])
        if not (ok and on):
            continue
        fecha = (Z.T0R + timedelta(days=d)).strftime("%Y-%m-%d")
        for s in S.FRANJA:
            if F[s]:
                for j in px[s]:
                    g = int(S.COR[j])
                    filas.append({"dia": fecha, "hora": M.hhmm(s), "pixel": list(divmod(g, M.NX)),
                                  "dist_km": round(float(S.DIST[g]), 1), "A": round(float(A25[d, s, j]), 2),
                                  "U": round(float(UT[d][s, j, 0]), 2), "FD": round(float(FD25[d, s]), 2),
                                  "acm_pixel": int(acm25[d, s].ravel()[g]),
                                  "acm_vecinos_nublados": int(sum(acm25[d, s].reshape(M.NY, M.NX)[g // M.NX + a, g % M.NX + c] >= 2
                                                                  for a in (-1, 0, 1) for c in (-1, 0, 1) if a or c))})
                dias.setdefault(fecha, 0)
                dias[fecha] += 1
    acm = np.array([f["acm_pixel"] for f in filas])
    res = {"dias_encendidos": dias, "disparos": len(filas),
           "acm_pixel_cuenta": {str(k): int((acm == k).sum()) for k in range(4)},
           "frac_acm_nublado_2_3": float((acm >= 2).mean()) if acm.size else None,
           "FD_mediana": float(np.median([f["FD"] for f in filas])) if filas else None,
           "dist_mediana_km": float(np.median([f["dist_km"] for f in filas])) if filas else None,
           "filas": filas}
    # lo mismo en los cuatro cuadros con verdad (2026): ACMF en el píxel de la pluma
    acm26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_acm.npy")), np.load(os.path.join(B.TRAB, "nuevo_acm.npy"))])
    res["verdad_acm"] = []
    for f, h in S.VERDAD + [("2026-10-25", "14:10")]:
        d, s = B.dia_idx(f), M.slot(h)
        for pv in ((43, 44), (44, 44), (44, 46)):
            res["verdad_acm"].append({"cuadro": f"{f} {h}", "pixel": list(pv),
                                      "acm": int(acm26[d, s].ravel()[pv[0] * M.NX + pv[1]])})
    json.dump(res, open(os.path.join(os.path.dirname(AQUI), "resultados", "s34c_posthoc.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "filas"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
