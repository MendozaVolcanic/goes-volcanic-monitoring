r"""S41, enmienda 1: filtro de cumbre visible y vistas para leer contornos, desde las bandas ya guardadas en D:.
No usa red ni lee GOES. Uso: python -I -B s41_cache.py <carpeta_figuras>
"""
import glob
import json
import os
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "s20b_verdad_alta_res", "scripts"))
import s20b_comun as C  # noqa: E402
from matplotlib.backends.backend_agg import FigureCanvasAgg  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

CARPETAS = [r"D:\goes_notas\s20b", r"D:\goes_notas\s21\a1", r"D:\goes_notas\s21\a2", r"D:\goes_notas\s31\s31g",
            r"D:\goes_notas\s35\s35a\fino"]
D = C.hav(C.GLAT, C.GLON, *C.CRATER)
n = C.N // 2


def fecha(i):
    x = i.split("_")[3] if i.startswith("LC") else i.split("_")[2]
    return f"{x[:4]}-{x[4:6]}-{x[6:]}"


def main():
    arch = {}
    for c in CARPETAS:
        for f in glob.glob(os.path.join(c, "S2?_19HBV_*_L2A.npz")) + glob.glob(os.path.join(c, "LC0?_L2SP_*_T1.npz")):
            i = os.path.basename(f)[:-4]
            if "2026-09-21" <= fecha(i) <= "2026-11-24":
                arch.setdefault(i, f)
    mejor = {}
    for i, f in sorted(arch.items()):
        z = np.load(f)
        v = (D <= 5) & z["valido"] & np.isfinite(z["red"])
        fila = {"id": i, "dia": fecha(i), "sat": i[:4], "cobertura_0_5km": round(float(v.sum() / (D <= 5).sum()), 3),
                "nube_0_5km": round(float(z["nube"][v].mean()), 3) if v.any() else 1.0, "crater_con_dato": bool(v[n, n]), "archivo": f}
        k = (fila["dia"], i[:4].strip("_"))
        if k not in mejor or fila["cobertura_0_5km"] > mejor[k]["cobertura_0_5km"]:
            mejor[k] = fila
    filas = [mejor[k] for k in sorted(mejor)]
    for r in filas:
        r["pasa"] = r["nube_0_5km"] <= 0.5 and r["crater_con_dato"]
        print(r["id"], r["cobertura_0_5km"], r["nube_0_5km"], r["pasa"])
        if not r["pasa"]:
            continue
        b = np.load(r["archivo"])
        q = {k: np.clip(np.nan_to_num(b[k]), 0, 1.2) for k in ("red", "green", "swir16")}
        vis = np.dstack([q["red"], q["green"], q["green"]]) ** 0.7
        sw = np.dstack([q["swir16"] / 0.5, q["swir16"] / 0.5, q["red"]])
        fig = Figure(figsize=(24, 8.3), layout="constrained")
        FigureCanvasAgg(fig)
        ax = fig.subplots(1, 3)
        for a, im, m, t in ((ax[0], vis, 10, "visible"), (ax[1], vis, 4, "visible"), (ax[2], sw, 4, "1,6 µm, 1,6 µm, rojo")):
            w = int(m * 1000 / C.RES_M)
            a.imshow(np.clip(im[n - w:n + w, n - w:n + w], 0, 1), extent=[-m, m, -m, m])
            a.plot(0, 0, "^", mfc="none", mec="yellow", ms=11)
            tk = range(-m, m + 1, 2 if m == 10 else 1)
            a.set_xticks(tk)
            a.set_yticks(tk)
            a.grid(alpha=0.25, color="cyan", lw=0.5)
            a.set_title(f"{r['dia']} {r['sat']} {t}")
        fig.savefig(os.path.join(sys.argv[1], f"s41_{r['dia']}_{r['sat'].strip('_')}.jpg"), dpi=50, pil_kwargs={"quality": 82})
    json.dump(filas, open(os.path.join(AQUI, "..", "resultados", "s41_pasadas_cache.json"), "w", encoding="utf-8"), indent=1)


main()
