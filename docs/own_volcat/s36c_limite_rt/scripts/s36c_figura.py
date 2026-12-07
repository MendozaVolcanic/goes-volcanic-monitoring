r"""S36c: figura de lectura. Cambio de C14 − C15 contra carga de ceniza en la corona de primavera, por fracción de píxel,
con las líneas de ruido (2 σ por cuadro y 2 σ con 28 días) y el −0,5 K de S35e. Un panel por ancho de distribución.
Uso: python -I s36c_figura.py   -> figuras/s36c_senal_ceniza_corona_primavera.png
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(AQUI)
z = np.load(r"D:\goes_notas\s36\s36c\sim.npz", allow_pickle=True)
R = json.load(open(os.path.join(BASE, "resultados", "s36c_respuestas.json"), encoding="utf-8"))
s1 = R["ruido_usado"]["primavera"]["C14-C15"]
s28 = R["ruido_usado"]["N"]["primavera"]["C14-C15"]["28"]
MASAS = (0.05, 0.1, 0.2, 0.5, 1.0)
fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
for ax, (jn, tit) in zip(axs, (("ceniza_re3_sg1.500", "σg 1,5 (Kylling, Piontek)"),
                               ("ceniza_re3_sg2.096", "σg 2,096 (ATBD VolAsh 2012)"))):
    for f, c in zip((0.1, 0.2, 0.3, 0.5, 1.0), ("#c6dbef", "#9ecae1", "#6baed6", "#3182bd", "#08519c")):
        y = []
        for m in MASAS:
            s = ((z["est"] == "primavera") & (z["sitio"] == "corona") & (z["h"] == 1000.0) & (z["juego"] == jn) &
                 (z["masa"] == m) & (z["f"] == f) & (z["ts_var"] == "mediana") & (z["emis_var"] == "base"))
            y.append(np.median(z["d_C14-C15"][s].astype(float)))
        ax.plot(MASAS, y, "o-", color=c, label="f = " + f"{f:g}".replace(".", ","))
    ax.axhline(-2 * s1, color="#b2182b", lw=1.2, ls="--", label="2 σ por cuadro (" + f"{2 * s1:.2f}".replace(".", ",") + " K)")
    ax.axhline(-2 * s28, color="#ef8a62", lw=1.2, ls="--", label="2 σ con 28 días (" + f"{2 * s28:.2f}".replace(".", ",") + " K)")
    ax.axhline(-0.5, color="k", lw=1.0, ls=":", label="−0,5 K de S35e")
    ax.set_xscale("log")
    ax.set_xlabel("carga de ceniza en la pluma (g/m²)")
    ax.set_title(f"Ceniza r_eff 3 µm, {tit}", fontsize=10)
    ax.grid(alpha=0.3)
axs[0].set_ylabel("cambio de C14 − C15 (K)")
axs[1].legend(fontsize=8, loc="lower left")
fig.suptitle("Chillán, corona a sotavento (1,8 km), tarde de primavera, pluma a 1 km sobre el cráter (mediana de 20 perfiles GFS)",
             fontsize=10)
fig.tight_layout()
os.makedirs(os.path.join(BASE, "figuras"), exist_ok=True)
out = os.path.join(BASE, "figuras", "s36c_senal_ceniza_corona_primavera.png")
fig.savefig(out, dpi=130)
print(out)
