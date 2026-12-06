r"""S35a, comprobación de las cifras publicadas (04-12-2026): el rango R de los dos casos retro, contado por DÍA.

Por qué: R = 0,00 con n = 57 y 54 cuenta cuadros de 10 minutos, que vienen en rachas; la unidad es el día (S28b). Con
pocos días de referencia, estar bajo todos no puede dar un p chico: el piso es 1 / (días + 1). Aquí se cuentan los días
que aportan a ±60 min, y cuántos tienen algún cuadro tan bajo como el del evento, en 2026 sin VOLCAT y en 2025.
Uso: python -I -B s35a_dias_ref.py
"""
import json
import os
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "s34c_pixel_crudo", "scripts"))
import s34c_medir as S  # noqa: E402
Z, B, M, H24 = S.Z, S.B, S.M, S.H24


def por_dia(A, EV, dias, s, j, a):
    zs = [z for z in range(144) if M.dslot(z, s) <= 6]
    mins = []
    for d in dias:
        v = np.array([A[d, z, j] for z in zs if EV[d, z] and np.isfinite(A[d, z, j])])
        if v.size:
            mins.append((float(v.min()), int(v.size)))
    n = len(mins)
    k = sum(m <= a for m, _ in mins)
    return {"dias": n, "cuadros": sum(c for _, c in mins), "dias_con_algun_cuadro_tan_bajo": k,
            "p_por_dia": round((k + 1) / (n + 1), 3), "piso_p": round(1 / (n + 1), 3)}


btd25 = np.asarray(np.load(Z._npy("r25_btd")))
acm25 = np.load(Z._npy("r25_acm"))
hay = np.isfinite(btd25[:, :, Z.ZONA[0]])
FD, DIN = Z.nubes(acm25, Z.costumbre(acm25, hay))
G25 = FD <= B.G_MAX
USA = G25 & H24.despejada("chillan", acm25) & hay
bctrl = Z.base(btd25, USA, Z.CTRL)
X25 = np.ascontiguousarray(btd25[:, :, S.PIX])
IP = np.arange(len(S.PIX))
bx = Z.base(X25, USA, IP)
A25 = X25 - np.array([Z.base(X25, USA, IP, excl=d) for d in range(Z.NR)]) - S.regional_px(btd25, DIN, bctrl, S.PIX)
EV25 = G25 & (np.isfinite(A25[:, :, :S.NC]).sum(2) >= S.MIN_PIX)
del btd25, X25
btd = np.concatenate([np.load(os.path.join(B.TRAB, "dev_btd.npy")), np.load(Z._npy("n26_btd"))])
acm = np.concatenate([np.load(os.path.join(B.TRAB, "dev_acm.npy")), np.load(os.path.join(B.TRAB, "nuevo_acm.npy"))])
A26, EV26, _, _, _ = S.preparar(btd, acm, np.load(Z.ESTAT26), bx, bctrl)
sinv = [B.dia_idx(x) for x in S.SIN_V]
out = {}
for f, h, pv in (("2026-10-25", "14:30", (43, 44)), ("2026-11-08", "14:40", (44, 46))):
    d, s = B.dia_idx(f), M.slot(h)
    j = int(np.flatnonzero(S.COR == pv[0] * M.NX + pv[1])[0])
    a = float(A26[d, s, j])
    out[f"{f} {h} {pv}"] = {"A": round(a, 3), "2026_sin_VOLCAT": por_dia(A26, EV26, sinv, s, j, a),
                            "2025": por_dia(A25, EV25, range(Z.NR), s, j, a)}
json.dump(out, open(os.path.join(AQUI, "..", "resultados", "s35a_dias_ref.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
