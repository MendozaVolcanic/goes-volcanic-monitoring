r"""S36e: figuras del informe y ruido por celda de 2025 (descriptivo, sin pluma).

Uso: python -I -B s36e_figuras.py   -> figuras/*.png, resultados/s36e_ruido.json
"""
import json
import math
import os
import sys
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s36e_comun as C  # noqa: E402
import s36e_medir as M  # noqa: E402

RES = os.path.join(os.path.dirname(AQUI), "resultados")
FIG = os.path.join(os.path.dirname(AQUI), "figuras")
EXT = [M.GX.min() - 0.375, M.GX.max() + 0.375, M.GY.min() - 0.375, M.GY.max() + 0.375]


def ruido():
    """Desviación estándar por celda de A′ en las pasadas usables de 2025 (corona de Chillán)."""
    out = {}
    for volcan in C.VOLCANES:
        meta, c = M.cargar_cubo(volcan)
        u, _ = M.utiles(meta, c)
        A, reg = M.anomalia(meta, c, u)
        anio = np.array([t.year for _, t in meta])
        m = u & reg & (anio == 2025)
        sd = np.nanstd(A[m], axis=0)
        n = np.isfinite(A[m]).sum(0)
        sd[n < 10] = np.nan
        cor = (M.GR >= M.COR_IN) & (M.GR <= M.COR_OUT)
        out[volcan] = {"pasadas_2025": int(m.sum()), "sd_celda_mediana_K": float(np.nanmedian(sd[cor])),
                       "sd_celda_p90_K": float(np.nanpercentile(sd[cor], 90))}
        if volcan == "chillan":
            cst = np.nanmedian(np.where(m[:, None, None], c["bt15"] - c["bt16"], np.nan), axis=0)
            fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
            for a, img, tit, cm in ((ax[0], cst, "Costumbre 2025: BTD M15 − M16 (K)", "RdBu_r"),
                                     (ax[1], sd, "Desviación de A′ por celda, 2025 (K)", "viridis")):
                im = a.imshow(img, origin="lower", extent=EXT, cmap=cm)
                plt.colorbar(im, ax=a, shrink=0.8)
                for r in (3, 20, 40):
                    a.add_patch(plt.Circle((0, 0), r, fill=False, ls="--", lw=0.7, color="k"))
                a.plot(0, 0, "^", mfc="none", mec="k", ms=9)
                a.set_title(tit, fontsize=10)
                a.set_xlabel("km al E")
                a.set_ylabel("km al N")
            fig.suptitle(f"Chillán, VIIRS M15 − M16 a 750 m, {int(m.sum())} pasadas usables de 2025")
            fig.tight_layout()
            fig.savefig(os.path.join(FIG, "s36e_costumbre_ruido.png"), dpi=110)
            plt.close(fig)
    with open(os.path.join(RES, "s36e_ruido.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(out)


def nulos():
    res = json.load(open(os.path.join(RES, "s36e_resultado.json"), encoding="utf-8"))
    claves = ["chillan_2026", "chillan_2025", "antuco_2026", "longavi_2026", "antuco_2025", "longavi_2025"]
    fig, ax = plt.subplots(2, 3, figsize=(12, 6.5))
    for a, k in zip(ax.ravel(), claves):
        z = np.load(os.path.join(C.TRABAJO, f"nulo_{k}.npz"))
        a.hist(z["Ts"], 60, color="0.7")
        a.axvline(float(z["T"]), color="crimson", lw=2)
        r = res[k]
        a.set_title(f"{k.replace('_', ' ')}: {r['dias_evaluables']} días, p {r['p']:.3f}", fontsize=10)
        a.set_xlabel("T (K): sotavento menos barlovento")
    fig.suptitle(f"S36e, nulo con el viento de otro día (gris) y lo observado (rojo). Rótulo: {res['rotulo']}")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "s36e_nulos.png"), dpi=110)
    plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for a, k in zip(ax, ["chillan_2026", "chillan_2025"]):
        anio = k[-4:]
        t0, nd = M.VENT[anio]
        xs, ys = [], []
        for dia, D in res[k]["D_dia"].items():
            d = datetime.strptime(dia, "%Y-%m-%d")
            us, vs = [], []
            for h in (17.5, 18.5, 19.5):
                th, V = M.viento(anio, d, h, "chillan")
                if np.isfinite(th):
                    us.append(V * math.sin(math.radians(th)))
                    vs.append(V * math.cos(math.radians(th)))
            if us:
                xs.append(math.degrees(math.atan2(np.mean(us), np.mean(vs))) % 360)
                ys.append(D)
        a.scatter(xs, ys, s=18)
        a.axhline(0, color="k", lw=0.6)
        a.axvspan(90, 180, color="0.92")
        a.set_xlim(0, 360)
        a.set_xticks(range(0, 361, 45))
        a.set_xlabel("viento hacia (°), media de la tarde")
        a.set_title(f"Chillán {anio}: D_día por día (franja gris = SE)", fontsize=10)
    ax[0].set_ylabel("D_día (K)")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "s36e_D_dia_rumbo.png"), dpi=110)
    plt.close(fig)


def fino_mapas():
    fn = os.path.join(RES, "s36e_fino.json")
    if not os.path.exists(fn):
        return
    fino = json.load(open(fn, encoding="utf-8"))
    pas = [(fe, f) for fe, lst in fino.items() for f in lst]
    if not pas:
        return
    fig, ax = plt.subplots(1, len(pas), figsize=(4.4 * len(pas), 4.4), squeeze=False)
    for a, (fe, f) in zip(ax[0], pas):
        A = np.load(os.path.join(C.TRABAJO, f"fino_A_{fe}_{f['plat']}_{f['hora'].replace(':', '')}.npy"))
        im = a.imshow(A, origin="lower", extent=EXT, cmap="RdBu_r", vmin=-1.5, vmax=1.5)
        for ang in (180, 225):
            a.plot([3 * math.sin(math.radians(ang)), 15 * math.sin(math.radians(ang))],
                   [3 * math.cos(math.radians(ang)), 15 * math.cos(math.radians(ang))], "k--", lw=0.8)
        if np.isfinite(f["viento_hacia"]):
            a.arrow(0, 0, 12 * math.sin(math.radians(f["viento_hacia"])), 12 * math.cos(math.radians(f["viento_hacia"])),
                    width=0.3, color="green")
        a.plot(0, 0, "^", mfc="none", mec="k", ms=9)
        a.set_xlim(-25, 25)
        a.set_ylim(-25, 25)
        a.set_title(f"{fe} {f['plat']} {f['hora']} UTC, VZA {f['vza']:.0f}°\nusable {f['usable']}, "
                    f"rango {f['rango_de_12']} de 12", fontsize=9)
    plt.colorbar(im, ax=ax[0].tolist(), shrink=0.8, label="A′ (K)")
    fig.savefig(os.path.join(FIG, "s36e_verdad_fina_mapas.png"), dpi=110)
    plt.close(fig)


def lineabase():
    fn = os.path.join(RES, "s36e_lineabase.json")
    if not os.path.exists(fn):
        return
    lb = json.load(open(fn, encoding="utf-8"))
    fechas = [k for k, v in lb["b_landsat"].items() if v.get("pasada")]
    fig, ax = plt.subplots(1, len(fechas) + 1, figsize=(4.2 * (len(fechas) + 1), 4))
    for a, fe in zip(ax, fechas):
        mp = np.load(os.path.join(C.TRABAJO, f"lineabase_corr_{fe}.npy"))
        im = a.imshow(mp, origin="lower", extent=[-3.075, 3.075, -3.075, 3.075], cmap="magma")
        v = lb["b_landsat"][fe]
        a.plot(*v["corrimiento_km"], "c+", ms=12)
        a.add_patch(plt.Circle((0, 0), 0.375, fill=False, color="w", ls="--"))
        a.set_title(f"{fe}: r máx {v['corr_max']}, corr. {v['modulo_km']} km", fontsize=9)
        a.set_xlabel("corrimiento E (km)")
        plt.colorbar(im, ax=a, shrink=0.8)
    a = ax[-1]
    det = [d for d in lb["a_crater"]["detalle"] if d["exceso_K"] >= 3]
    a.scatter([d["dx_km"] for d in det], [d["dy_km"] for d in det], c=[d["exceso_K"] for d in det], cmap="inferno")
    a.add_patch(plt.Circle((0, 0), 0.75, fill=False, ls="--"))
    a.plot(0, 0, "^", mfc="none", mec="k", ms=10)
    a.set_xlim(-3, 3)
    a.set_ylim(-3, 3)
    a.set_aspect("equal")
    a.set_title(f"M13 de noche: píxel más caliente ({len(det)} noches)", fontsize=9)
    a.set_xlabel("km al E del cráter")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "s36e_lineabase.png"), dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(FIG, exist_ok=True)
    if "--ruido" in sys.argv:
        ruido()
    if "--lineabase" in sys.argv:
        lineabase()
    if "--nulos" in sys.argv:
        nulos()
    if "--fino" in sys.argv:
        fino_mapas()
