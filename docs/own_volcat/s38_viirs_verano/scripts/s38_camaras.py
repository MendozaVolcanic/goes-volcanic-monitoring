r"""S38b: VIIRS pasada por pasada para comparar con las cámaras del OVDAS. Implementa criterio_camaras_2026-12-08.md.

Por qué así: con la cámara como verdad no hace falta un nulo estadístico. Cada pasada se resume en una sola cifra: la
cuña de ±15° (de 24 rumbos, 3 a 20 km) que queda más fría que el resto de la corona en A′. Si es más fría que el 95 % de
las pasadas del verano sin pluma (umbral U, fijado sólo con A), la pasada MARCA ese rumbo. Nicolás dice si a esa hora la
cámara mostraba pluma y hacia dónde.

Modos (orden del criterio):
  umbral    sólo A: U y falsa alarma de los controles -> resultados/s38_umbral.json   (commit antes de "b")
  b         arma el cubo de B (decisión de Nicolás) y evalúa cada pasada -> camaras/ (tabla, mapas, página)
"""
import html
import json
import math
import os
import sys
import time
from collections import defaultdict
from datetime import datetime, timedelta

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s38_medir as S  # noqa: E402  (fija la carpeta de trabajo y la costumbre de A)

M, C = S.M, S.C
RES = S.RES
DOCS = os.path.dirname(AQUI)
# Dos etapas con la misma regla: verano (S38b, base A, prueba B) y primavera (S38c §5, base 2025, prueba 2026).
ETAPAS = {
    "verano": dict(modo="verano", base="A", prueba="B", salida="camaras", umbral="s38_umbral.json",
                   tabla="s38_camaras_B.json", periodo="Del 25-11 al 07-12-2026", base_txt="del verano 2025-26",
                   criterio="criterio_camaras_2026-12-08.md", destacar=()),
    "primavera": dict(modo="primavera", base="2025", prueba="2026", salida="camaras_primavera",
                      umbral="s38_umbral_primavera.json", tabla="s38_camaras_primavera.json",
                      periodo="Del 21-09 al 24-11-2026", base_txt="de la primavera de 2025",
                      criterio="criterio_rumbo_primavera_2026-12-08.md §5", destacar=("2026-10-25", "2026-11-08")),
}

# ---------- criterio_camaras §1 ----------
COR = (3.0, 20.0)
RUMBOS = np.arange(0, 360, 15.0)
MEDIA_CUNA = 15.0
MIN_CELDAS = 40
PCTL = 5.0
CHILE_UTC = -3          # hora de verano de Chile continental (dic-ene)


def evaluar(volcan, w, modo="verano"):
    """Una fila por pasada de la ventana w: estado, S, rumbo marcado, viento GFS, y lo necesario para el mapa."""
    S.usar(modo)
    meta, c = S.cargar(volcan)
    u, info = M.utiles(meta, c)
    A, reg_ok = S.anomalia(meta, c, u)
    filas = []
    for i, (plat, t) in enumerate(meta):
        if not S.en_ventana(t, w):
            continue
        hd = t.hour + t.minute / 60.0
        th, V = M.viento(w, datetime(t.year, t.month, t.day), hd, volcan)
        f = {"i": i, "plat": plat, "t": t, "vza": float(info["vza"][i]), "fnube": float(info["fnube"][i]),
             "viento_rumbo": float(th), "viento_V": float(V)}
        if not info["vza"][i] <= M.VZA_MAX:
            f["estado"], f["motivo"] = "NO EVALUABLE", "geometría (cumbre a más de 50°)"
        elif not (info["cob_cor"][i] >= 0.9 and info["cob_ani"][i] >= 0.7):
            f["estado"], f["motivo"] = "NO EVALUABLE", "cobertura incompleta"
        elif not info["fnube"][i] <= M.FRAC_NUBE:
            f["estado"], f["motivo"] = "NO EVALUABLE", f"nubes en el anillo de 20 a 40 km ({info['fnube'][i]:.0%})"
        elif not reg_ok[i]:
            f["estado"], f["motivo"] = "NO EVALUABLE", "sin ajuste regional (pocas celdas despejadas)"
        else:
            f["estado"], f["motivo"] = "EVALUABLE", ""
        r, az = M.geometria_pasada(c, i)
        cor = (r >= COR[0]) & (r <= COR[1]) & np.isfinite(A[i])
        cs = np.full(len(RUMBOS), np.nan)
        if cor.sum() >= MIN_CELDAS:
            m0 = A[i][cor].mean()
            for k, th_k in enumerate(RUMBOS):
                cu = cor & (M.angdif(az, th_k) <= MEDIA_CUNA)
                if cu.sum() >= MIN_CELDAS:
                    cs[k] = A[i][cu].mean() - m0
        f["c"] = cs
        f["S"] = float(np.nanmin(cs)) if np.isfinite(cs).any() else float("nan")
        f["rumbo_min"] = float(RUMBOS[np.nanargmin(cs)]) if np.isfinite(cs).any() else float("nan")
        filas.append(f)
    return filas, (meta, c, A)


def umbral(etapa="verano"):
    E = ETAPAS[etapa]
    out = {}
    ev = {v: [f for f in evaluar(v, E["base"], E["modo"])[0] if f["estado"] == "EVALUABLE" and np.isfinite(f["S"])] for v in C.VOLCANES}
    U = float(np.percentile([f["S"] for f in ev["chillan"]], PCTL))
    out["U"] = U
    for v, fs in ev.items():
        dias = defaultdict(list)
        for f in fs:
            dias[f["t"].date()].append(f["S"] <= U)
        out[v] = {"pasadas_evaluables": len(fs), "frac_pasadas_marca": float(np.mean([f["S"] <= U for f in fs])),
                  "dias_evaluables": len(dias), "frac_dias_marca": float(np.mean([any(x) for x in dias.values()])),
                  "S_mediana": float(np.median([f["S"] for f in fs]))}
    out["calculado"] = f"{datetime.utcnow():%Y-%m-%dT%H:%MZ}"
    print(json.dumps(out, ensure_ascii=False, indent=1), flush=True)
    with open(os.path.join(RES, E["umbral"]), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


def hora_chile(t):
    return t + timedelta(hours=CHILE_UTC)


def mapa(f, datos, U, ruta):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    meta, c, A = datos
    i = f["i"]
    x, y = M.corregidas(c, i)
    sin = ~(np.isfinite(x) & np.isfinite(y))          # celdas sin cota o sin ángulo: sin corrección, y sin dato en A′
    x, y = np.where(sin, M.GX, x), np.where(sin, M.GY, y)
    Ai = np.where(sin, np.nan, A[i])
    fig, ax = plt.subplots(1, 2, figsize=(10.4, 5.0), constrained_layout=True)
    lim = 25
    bt = c["bt15"][i]
    p0 = ax[0].pcolormesh(M.GX, M.GY, bt, cmap="Greys", vmin=245, vmax=300, shading="nearest")
    fig.colorbar(p0, ax=ax[0], shrink=0.8, label="BT 11 µm (K); oscuro = frío (nube alta)")
    ax[0].set_title("Infrarrojo 11 µm (nubes)", fontsize=10)
    p1 = ax[1].pcolormesh(x, y, Ai, cmap="RdBu_r", vmin=-2, vmax=2, shading="nearest")
    fig.colorbar(p1, ax=ax[1], shrink=0.8, label="A′ (K): BTD 11−12 µm menos su costumbre; azul = más frío")
    ax[1].set_title("Diferencia 11 menos 12 µm contra el verano sin pluma", fontsize=10)
    for a in ax:
        a.set_xlim(-lim, lim)
        a.set_ylim(-lim, lim)
        a.set_aspect("equal")
        a.set_xlabel("km al E del cráter")
        for rr in COR:
            a.add_patch(plt.Circle((0, 0), rr, fill=False, ls=":", lw=0.8, color="k"))
        a.plot(0, 0, marker="^", ms=11, mfc="none", mec="k", mew=1.6)      # cráter: triángulo hueco
        if np.isfinite(f["viento_rumbo"]) and f["viento_V"] >= M.V_MIN:
            ux, uy = math.sin(math.radians(f["viento_rumbo"])), math.cos(math.radians(f["viento_rumbo"]))
            a.annotate("", xy=(-lim + 4 + 6 * ux, lim - 4 + 6 * uy), xytext=(-lim + 4, lim - 4),
                       arrowprops=dict(arrowstyle="->", color="darkgreen", lw=2))
            a.text(-lim + 1, lim - 12.5, f"viento GFS\n{f['viento_V']:.0f} m/s", color="darkgreen", fontsize=8)
    ax[0].set_ylabel("km al N del cráter")
    if np.isfinite(f["rumbo_min"]):
        th = f["rumbo_min"]
        marca = f["estado"] == "EVALUABLE" and f["S"] <= U
        for s in (-MEDIA_CUNA, MEDIA_CUNA):
            ang = math.radians(th + s)
            ax[1].plot([COR[0] * math.sin(ang), COR[1] * math.sin(ang)], [COR[0] * math.cos(ang), COR[1] * math.cos(ang)],
                       color="k" if marca else "0.4", lw=2 if marca else 1, ls="-" if marca else "--")
    tc = hora_chile(f["t"])
    if f["estado"] != "EVALUABLE":
        veredicto = f"NO EVALUABLE: {f['motivo']}"
    elif f["S"] <= U:
        veredicto = f"MARCA rumbo {f['rumbo_min']:.0f}° (cuña {f['S']:+.2f} K, umbral {U:+.2f} K)"
    else:
        veredicto = f"NO MARCA (cuña más fría {f['rumbo_min']:.0f}°: {f['S']:+.2f} K, umbral {U:+.2f} K)"
    fig.suptitle(f"Nevados de Chillán, {f['plat']} {f['t']:%d-%m-%Y %H:%M} UTC = {tc:%H:%M} Chile (UTC-3), "
                 f"cumbre a {f['vza']:.0f}°\n{veredicto}", fontsize=11)
    fig.savefig(ruta, dpi=72)
    plt.close(fig)


def pagina(filas, U, ctrl, E):
    def fila_html(f, con_mapa):
        tc = hora_chile(f["t"])
        if f["estado"] != "EVALUABLE":
            ver = f"<span class=nd>no evaluable: {html.escape(f['motivo'])}</span>"
        elif f["S"] <= U:
            ver = f"<b class=si>MARCA hacia {f['rumbo_min']:.0f}° ({rumbo_txt(f['rumbo_min'])})</b>"
        else:
            ver = "no marca"
        vto = (f"hacia {f['viento_rumbo']:.0f}° ({rumbo_txt(f['viento_rumbo'])}), {f['viento_V']:.0f} m/s"
               if np.isfinite(f["viento_rumbo"]) else "sin dato")
        dest = " <b>(verdad fina)</b>" if f"{f['t']:%Y-%m-%d}" in E["destacar"] else ""
        base = (f"<td>{f['t']:%d-%m}{dest}</td><td>{tc:%H:%M}</td><td>{f['t']:%H:%M}</td><td>{f['plat']}</td>")
        if not con_mapa:
            return f"<tr>{base}<td></td><td></td><td></td></tr>"
        return (f"<tr>{base}<td>{ver}</td><td>{vto}</td><td>{ctrl.get((f['t'], 'antuco'), '')}</td></tr>")

    filas = sorted(filas, key=lambda f: f["t"])
    cab = ("<tr><th>Día</th><th>Hora Chile</th><th>Hora UTC</th><th>Satélite</th>{}</tr>")
    out = ["<!DOCTYPE html><html lang=es><meta charset=utf-8><title>VIIRS contra cámaras, Nevados de Chillán</title>",
           "<style>body{font-family:system-ui,sans-serif;max-width:1100px;margin:auto;padding:1rem;line-height:1.45}"
           "table{border-collapse:collapse;font-size:14px}td,th{border:1px solid #ccc;padding:3px 7px}"
           ".si{color:#a40000}.nd{color:#777}img{max-width:100%;border:1px solid #ddd;margin:.3rem 0 1.2rem}"
           "h2{margin-top:2rem}</style>",
           "<h1>VIIRS pasada por pasada contra las cámaras del OVDAS, Nevados de Chillán</h1>",
           f"<p>{E['periodo']}. Regla fijada antes de mirar estas pasadas ({E['criterio']}): en "
           f"cada pasada se busca, entre 24 rumbos, la cuña de 3 a 20 km del cráter donde la diferencia 11 menos 12 µm "
           f"queda más fría que el resto de la corona. Si es más fría que el 95 % de las pasadas {E['base_txt']} "
           f"(sin pluma), la pasada <b>MARCA</b> ese rumbo. Umbral: {U:+.2f} K. Sin pluma, la regla marca "
           f"{ctrl['fa_ch']:.0%} de las pasadas y {ctrl['fa_ch_dia']:.0%} de los días en Chillán, y "
           f"{ctrl['fa_an']:.0%} de las pasadas en Antuco.</p>",
           "<h2>1. Primero, sólo las horas (para anotar la cámara sin ver el mapa)</h2>",
           "<p>Para cada hora: ¿pluma sí o no?, ¿hacia dónde?, ¿altura?, ¿nubes sobre el volcán?</p>",
           "<table>" + cab.format("<th>Cámara: pluma</th><th>Rumbo</th><th>Notas</th>")]
    out += [fila_html(f, False) for f in filas]
    out += ["</table>", "<h2>2. Lo que marcó VIIRS</h2>",
            "<p>Rumbo = hacia dónde iría la pluma (0° N, 90° E, 180° S, 270° O). Antuco: la misma regla en el control "
            "sin pluma, a la misma hora.</p>",
            "<table>" + cab.format("<th>VIIRS</th><th>Viento GFS</th><th>Antuco</th>")]
    out += [fila_html(f, True) for f in filas]
    out += ["</table>", "<h2>3. Mapas</h2>",
            "<p>Izquierda: infrarrojo de 11 µm (gris oscuro = nube fría). Derecha: la diferencia 11 menos 12 µm contra su "
            f"costumbre {E['base_txt']}, sin pluma (azul = más frío, lo que haría una pluma con ceniza), en posición corregida "
            "por paralaje a 4,5 km. Círculos a 3 y 20 km; triángulo hueco = cráter; flecha verde = viento GFS a 650-550 "
            "hPa; líneas negras = cuña marcada (gris punteado = la más fría, sin llegar al umbral).</p>"]
    for f in filas:
        out.append(f"<img src='mapas/{f['plat']}_{f['t']:%Y%m%d_%H%M}.png' alt='{f['plat']} {f['t']:%d-%m %H:%M} UTC'>")
    out.append("</html>")
    with open(os.path.join(DOCS, E["salida"], "index.html"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))


def rumbo_txt(th):
    return ["N", "NE", "E", "SE", "S", "SO", "O", "NO"][int(((th + 22.5) % 360) // 45)]


def b(etapa="verano"):
    E = ETAPAS[etapa]
    SALIDA = os.path.join(DOCS, E["salida"])
    U = json.load(open(os.path.join(RES, E["umbral"]), encoding="utf-8"))
    if etapa == "verano":
        S.armar("B", camaras=True)
    os.makedirs(os.path.join(SALIDA, "mapas"), exist_ok=True)
    filas, datos = evaluar("chillan", E["prueba"], E["modo"])
    an, _ = evaluar("antuco", E["prueba"], E["modo"])
    ctrl = {"fa_ch": U["chillan"]["frac_pasadas_marca"], "fa_ch_dia": U["chillan"]["frac_dias_marca"],
            "fa_an": U["antuco"]["frac_pasadas_marca"]}
    for f in an:
        ctrl[(f["t"], "antuco")] = ("no evaluable" if f["estado"] != "EVALUABLE" else
                                    f"MARCA {f['rumbo_min']:.0f}°" if f["S"] <= U["U"] else "no marca")
    for f in filas:
        mapa(f, datos, U["U"], os.path.join(SALIDA, "mapas", f"{f['plat']}_{f['t']:%Y%m%d_%H%M}.png"))
    pagina(filas, U["U"], ctrl, E)
    tabla = [{"plat": f["plat"], "t_utc": f"{f['t']:%Y-%m-%dT%H:%M}", "t_chile": f"{hora_chile(f['t']):%Y-%m-%dT%H:%M}",
              "vza": round(f["vza"], 1), "estado": f["estado"], "motivo": f["motivo"],
              "marca": bool(f["estado"] == "EVALUABLE" and f["S"] <= U["U"]),
              "S": None if not np.isfinite(f["S"]) else round(f["S"], 3),
              "rumbo_min": None if not np.isfinite(f["rumbo_min"]) else f["rumbo_min"],
              "viento_rumbo": None if not np.isfinite(f["viento_rumbo"]) else round(f["viento_rumbo"]),
              "viento_V": None if not np.isfinite(f["viento_V"]) else round(f["viento_V"], 1),
              "antuco": ctrl.get((f["t"], "antuco"), "sin pasada")} for f in sorted(filas, key=lambda f: f["t"])]
    with open(os.path.join(RES, E["tabla"]), "w", encoding="utf-8") as fh:
        json.dump({"U": U["U"], "pasadas": tabla}, fh, ensure_ascii=False, indent=1)
    ev = [x for x in tabla if x["estado"] == "EVALUABLE"]
    print(f"{len(tabla)} pasadas, {len(ev)} evaluables, {sum(x['marca'] for x in ev)} marcan; días que marcan: "
          f"{sorted({x['t_chile'][:10] for x in ev if x['marca']})}", flush=True)


if __name__ == "__main__":
    t0 = time.time()
    {"umbral": umbral, "b": b, "umbral_primavera": lambda: umbral("primavera"),
     "b_primavera": lambda: b("primavera")}[sys.argv[1]]()
    print(f"{time.time() - t0:.0f} s")
