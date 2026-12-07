r"""S36d: figuras del informe (no deciden nada; leen resultados/s36d_resultado.json y los recortes de D:).

1. s36d_dias_pluma.png: mapa de z (columna de SO2 sobre el fondo, en sigmas) a 60 km del cráter para los días de
   Chillán sobre el umbral, con la flecha del rumbo de TROPOMI (negra) y la del viento GFS 650-550 hPa (azul).
2. s36d_planchon.png: lo mismo para los días de la línea base roja (Planchón-Peteroa, días que MOUNTS detecta).
3. s36d_serie.png: S por día en Chillán 2026 y 2025 contra el umbral S95 de cada grupo.

Uso: python -I s36d_figuras.py
"""
import json
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s36d_medir as M  # noqa: E402

RES = os.path.join(os.path.dirname(AQUI), "resultados")
FIG = os.path.join(os.path.dirname(AQUI), "figuras")
ENTRADA = sys.argv[1] if len(sys.argv) > 1 else "s36d_resultado.json"
R = json.load(open(os.path.join(RES, ENTRADA), encoding="utf-8"))
M.QA_MIN = int(round(R.get("qa_min", 0.5) * 100))
SUF = "" if ENTRADA == "s36d_resultado.json" else "_" + ENTRADA.replace("s36d_", "").replace(".json", "")
ETQ = f" (qa_value > {R.get('qa_min', 0.5):.1f}" + (", post hoc)" if SUF else ", criterio)")


def mapa_z(ax, nombre_orbita, p, titulo, rumbo=None, gfs=None):
    f = [x for x in os.listdir(M.L2) if ("____" + nombre_orbita[:15]) in x][0]
    g = M.cargar_uno(os.path.join(M.L2, f))[0]
    d, dx, dy = M.km(g["lat"], g["lon"], p)
    fondo = (d >= M.R_FONDO[0]) & (d <= M.R_FONDO[1]) & g["ok"]
    for e in M.EMISORES.values():
        if e != p:
            fondo &= M.km(g["lat"], g["lon"], e)[0] > M.R_EXCL
    v = g["col"][fondo]
    med = np.median(v)
    sig = 1.4826 * np.median(np.abs(v - med))
    z = np.where(g["ok"], (g["col"] - med) / sig, np.nan)
    sel = d <= 70
    sc = ax.scatter(dx[sel], dy[sel], c=z[sel], s=28, marker="s", cmap="RdBu_r", vmin=-4, vmax=4)
    ax.add_patch(plt.Circle((0, 0), M.R_ZONA, fill=False, lw=0.6, ls="--", color="k"))
    ax.plot(0, 0, marker="^", mfc="none", mec="k", ms=8)
    for az, col in ((rumbo, "k"), (gfs, "tab:blue")):
        if az is not None:
            ax.annotate("", xy=(40 * math.sin(math.radians(az)), 40 * math.cos(math.radians(az))), xytext=(0, 0),
                        arrowprops=dict(arrowstyle="->", color=col, lw=1.8))
    ax.set_xlim(-60, 60)
    ax.set_ylim(-60, 60)
    ax.set_aspect("equal")
    ax.set_title(titulo, fontsize=8)
    ax.tick_params(labelsize=6)
    return sc


def panel(dias, p, archivo, sup):
    n = len(dias)
    if n == 0:
        return
    nc = min(5, n)
    nf = math.ceil(n / nc)
    fig, axs = plt.subplots(nf, nc, figsize=(2.6 * nc + 1.0, 2.8 * nf + 0.6), squeeze=False,
                            layout="constrained")
    sc = None
    for ax, r in zip(axs.ravel(), dias):
        t = f"{r['dia'][6:8]}-{r['dia'][4:6]}-{r['dia'][:4]}\nS {r['S']:.0f}, umbral {r['S95']:.0f}"
        sc = mapa_z(ax, r["orbita"], p, t, r.get("rumbo"), r.get("gfs_rumbo"))
    for ax in axs.ravel()[n:]:
        ax.axis("off")
    fig.suptitle(sup, fontsize=9)
    fig.colorbar(sc, ax=axs, shrink=0.6, label="z (sigmas sobre el fondo)")
    fig.savefig(os.path.join(FIG, archivo), dpi=130)
    plt.close(fig)


def main():
    os.makedirs(FIG, exist_ok=True)
    ch = [r for r in R["dias_chillan"] if r.get("pluma")]
    panel(ch[:20], M.CHILLAN, f"s36d_dias_pluma{SUF}.png",
          "Chillán: días con S sobre el umbral" + ETQ + ". Negra: rumbo TROPOMI; azul: GFS 650-550 hPa; km")
    pl = [r for r in R["linea_base_roja"]["dias_planchon_detalle"] if r.get("evaluable")]
    panel(pl[:20], M.PLANCHON, f"s36d_planchon{SUF}.png",
          "Planchón-Peteroa, días que MOUNTS detecta" + ETQ + "; km desde el cráter")
    fig, ax = plt.subplots(figsize=(9, 3))
    for anio, col in (("2025", "tab:gray"), ("2026", "tab:red")):
        rs = [r for r in R["dias_chillan"] if r["dia"].startswith(anio) and r["evaluable"]]
        x = [int(r["dia"][4:6]) * 31 + int(r["dia"][6:8]) for r in rs]
        ax.scatter(x, [r["S"] for r in rs], s=10, color=col, label=f"Chillán {anio}")
    for gname, u in R["umbrales"].items():
        ax.axhline(u["S95"], lw=0.7, ls=":", color="k")
        ax.text(9 * 31, u["S95"], f" S95 {gname}", fontsize=6, va="bottom")
    ax.set_xticks([9 * 31 + 1, 10 * 31 + 1, 11 * 31 + 1, 12 * 31 + 1], ["1-sep", "1-oct", "1-nov", "1-dic"])
    ax.set_ylabel("S (suma de z del objeto)")
    ax.legend(fontsize=7)
    fig.tight_layout()
    ax.set_title("S por día en Chillán" + ETQ, fontsize=8)
    fig.savefig(os.path.join(FIG, f"s36d_serie{SUF}.png"), dpi=130)
    plt.close(fig)
    print("figuras en", FIG)


if __name__ == "__main__":
    main()
