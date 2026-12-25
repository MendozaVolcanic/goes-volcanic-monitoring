r"""S42c: ¿con qué frecuencia Chillán SIN ceniza (21-09 a 21-11-2025) cumple ya la condición principal de
ABI-Popocatépetl (ΔT1 < 0 K, ceniza confirmada; ΔT1 < 1 K, alta probabilidad)?

Es una cuenta descriptiva, no una prueba. Usa sólo 2025. Dos diferencias con el artículo, a propósito declaradas:
el cubo tiene 11,2 menos 12,3 µm (el artículo usa 10,3 menos 12,3) y no están 8,4, 3,9 ni 1,37 µm, así que la cifra
es la frecuencia de UNA de sus condiciones, no la falsa alarma de la regla completa.
Entrada: D:\goes_notas\s25\s25a\r25_btd.npy y r25_acm.npy (S25a). Uso: python -B s42c_techo_2025.py
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
OV = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, os.path.join(OV, "s25a_crater", "scripts"))
import s25a_medir as Z  # noqa: E402

btd = np.load(Z._npy("r25_btd"), mmap_mode="r")[:, :, Z.ZONA].astype("float64")   # día, cuadro, píxel
acm = np.load(Z._npy("r25_acm"), mmap_mode="r")[:, :, Z.ZONA]
nd, ns, npx = btd.shape
# Despejado según la máscara de nubes de NOAA (0 = despejado, 1 = probablemente despejado). En nieve esa máscara
# marca nube de más, así que se informa también sin filtrar.
h = np.arange(ns) / 6.0
# Bloques aproximados por hora UTC en primavera: día del artículo (sol a menos de 70° del cenit) y noche.
bloques = {"todo": np.ones(ns, bool), "dia_13_20UTC": (h >= 13) & (h < 20), "noche_01_09UTC": (h >= 1) & (h < 9)}


def racha3(v):
    """True por día si hay 3 cuadros seguidos en True (su criterio de evento pide 3 imágenes seguidas)."""
    return (v[:, 2:] & v[:, 1:-1] & v[:, :-2]).any(1)


out = {"pixeles": int(npx), "dias": int(nd), "nota": "ΔT1 aquí es 11,2 menos 12,3 µm; una sola condición de la regla"}
for filtro in ("despejado_acm", "sin_filtro"):
    ok = np.isfinite(btd) & ((acm <= 1) if filtro == "despejado_acm" else True)
    for nb, b in bloques.items():
        o = ok & b[None, :, None]
        cua = o.sum(2) >= 6                    # cuadro evaluable: 6 de los 11 píxeles, como en S25a
        x = btd[o & cua[:, :, None]]
        d = {"cuadros": int(cua.sum()), "dias_con_cuadro": int(cua.any(1).sum()),
             "btd_p01_p50_p99": [round(float(q), 2) for q in np.percentile(x, [1, 50, 99])]}
        for u in (0.0, 1.0, -1.0):
            hit = (o & (btd < u)).any(2) & cua
            r3 = racha3(hit)
            d[f"menor_{u:g}K"] = {"pixeles": round(float((x < u).mean()), 4),
                                  "cuadros_con_1_pixel": round(float(hit.sum() / cua.sum()), 4),
                                  "dias_con_3_seguidos": int(r3.sum())}
        out[f"{filtro}|{nb}"] = d
os.makedirs(os.path.join(AQUI, "..", "resultados"), exist_ok=True)
with open(os.path.join(AQUI, "..", "resultados", "techo_2025.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
