r"""S36b (POST HOC, descriptivo): la señal de S35e en coordenadas del viento. Implementa ../criterio.md (a971ec4).

Por qué: S35e resume cada cuadro en una cifra (cuarto a sotavento menos barlovento), que no distingue una pluma angosta
que sale del cráter de un sector meteorológico ancho a sotavento. Aquí cada píxel de la corona se pasa al sistema del
viento de su cuadro (x a sotavento, y transversal), se promedia por celda y se le resta el mismo GOES con el viento de
otros días (el nulo de S35e), por día y luego entre días. La forma se lee con las reglas del criterio, escritas antes.

Uso: python -I -B s36b_compuesto.py   (lee D:\goes_notas\s35\s35e, escribe ../resultados/s36b_compuesto.json y
     ../figuras/*.png). No baja nada.
"""
import json
import math
import os
import sys
import time

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(AQUI)
OV = os.path.dirname(BASE)
sys.path.insert(0, os.path.join(OV, "s35e_rotacion_viento", "scripts"))
import s35e_medir as E  # noqa: E402
from src.process.parallax import parallax_shift  # noqa: E402

RES = os.path.join(BASE, "resultados")
FIG = os.path.join(BASE, "figuras")
NSEC, DSEC = 12, 30.0                          # sectores de 30° centrados en 0°, ±30°, ..., 180°
RINGS = np.array([4.0, 8.0, 12.0, 16.0, 20.0])
NPOL = NSEC * (len(RINGS) - 1)
CART, LIM = 2.5, 20.0
NC = int(2 * LIM / CART)
NCART = NC * NC
NCELL = NPOL + NCART + 2                       # polares, cartesianas, cuarto S, cuarto B
OFF_C, OFF_Q = NPOL, NPOL + NCART
N_AZAR, SEMILLA, MIN_DIAS, SIGMA_RUMBO = 200, 0, 4, 30.0
SECT_PHI = (np.arange(NSEC) * DSEC + 180.0) % 360.0 - 180.0   # 0, 30, ..., 150, -180(=180), -150, ..., -30
SECT_PHI[SECT_PHI == -180.0] = 180.0
ZDEM = E.C29.ZDEM.ravel()


def plano(sitio, pix):
    """Posición corregida por paralaje (la misma de S35e) en km al E y al N de la cumbre."""
    la0, lo0 = E.SITIOS[sitio]
    la, lo = parallax_shift(E.LATF[pix], E.LONF[pix], E.H_PAR, sat_lon=E.SAT_LON)
    return (lo - lo0) * 111.32 * math.cos(math.radians(la0)), (la - la0) * 110.57


def celdas(az, r, th):
    """Índices de celda polar, cartesiana y de cuarto para el viento th (n_t,) y los píxeles (az, r). -1 si fuera."""
    phi = (az[None, :] - th[:, None] + 180.0) % 360.0 - 180.0          # >0: a la derecha mirando a sotavento
    s = np.round(phi / DSEC).astype(int) % NSEC
    ring = np.searchsorted(RINGS, r, side="right") - 1
    ring = np.where((r >= RINGS[0]) & (r < RINGS[-1]), ring, -1)
    pol = np.where(ring[None, :] >= 0, ring[None, :] * NSEC + s, -1)
    x, y = r[None, :] * np.cos(np.radians(phi)), r[None, :] * np.sin(np.radians(phi))
    ix, iy = np.floor((x + LIM) / CART).astype(int), np.floor((y + LIM) / CART).astype(int)
    car = np.where((ix >= 0) & (ix < NC) & (iy >= 0) & (iy < NC), iy * NC + ix, -1)
    q = np.where(np.abs(phi) <= E.CUARTO, 0, np.where(np.abs(phi) >= 180.0 - E.CUARTO, 1, -1))
    return pol, car, q


def compuesto(A, G, TH, SP, az, r, V=None):
    """K[d, e, celda]: para el GOES del día d y el viento del día e, media sobre los cuadros que S35e cuenta de la media
    por celda de V (por defecto A). Devuelve K y Mq (cuarto S menos B, que tiene que ser la matriz de S35e)."""
    nd, nt, npx = A.shape
    fin = np.isfinite(A)
    V = A if V is None else V
    V0 = np.where(fin, V, 0.0)
    K = np.full((nd, nd, NCELL), np.nan)
    Mq = np.full((nd, nd), np.nan)
    base = (np.arange(nd)[:, None, None] * nt + np.arange(nt)[None, :, None]) * NCELL
    for e in range(nd):
        okw = np.isfinite(TH[e]) & (SP[e] >= E.V_MIN)
        pol, car, q = celdas(az, r, np.where(okw, TH[e], 0.0))
        S_, B_ = (q == 0), (q == 1)
        nS, nB = (fin & S_[None]).sum(2), (fin & B_[None]).sum(2)
        ok = G & okw[None] & (nS >= E.MIN_LADO) & (nB >= E.MIN_LADO)
        cnt = ok.sum(1)
        val = (cnt >= E.MIN_CUADROS)
        sw = np.zeros(nd * nt * NCELL)
        sc = np.zeros(nd * nt * NCELL)
        for idx, off in ((pol, 0), (car, OFF_C), (np.where(q >= 0, q, -1), OFF_Q)):
            m = (idx >= 0)[None] & fin
            k = (base + off + np.where(idx >= 0, idx, 0)[None])[m]
            sw += np.bincount(k, V0[m], nd * nt * NCELL)
            sc += np.bincount(k, None, nd * nt * NCELL)
        with np.errstate(invalid="ignore", divide="ignore"):
            fr = (sw / sc).reshape(nd, nt, NCELL)
        fr[~ok] = np.nan
        with np.errstate(invalid="ignore"):
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                k_e = np.nanmean(fr, axis=1)
        k_e[~val] = np.nan
        K[:, e] = k_e
        # la cifra de S35e: por cuadro, media del cuarto S menos la del B, y media sobre los cuadros (no por celda)
        d_fr = fr[:, :, OFF_Q] - fr[:, :, OFF_Q + 1]
        Mq[:, e] = np.where(val, np.where(ok, d_fr, 0.0).sum(1) / np.maximum(cnt, 1), np.nan)
    return K, Mq


def nulo(K):
    """Media de K[d, e] sobre los otros días e (e ≠ d) con el día evaluable."""
    nd = K.shape[0]
    Ko = K.copy()
    Ko[np.arange(nd), np.arange(nd)] = np.nan
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmean(Ko, axis=1)


def media_dias(C):
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        n = np.isfinite(C).sum(0)
        mu = np.nanmean(C, 0)
        se = np.nanstd(C, 0, ddof=1) / np.sqrt(np.maximum(n, 1))
    return mu, np.where(n >= 2, se, np.nan), n


def polar(v):
    return v[:NPOL].reshape(len(RINGS) - 1, NSEC)


def forma(v):
    """Cifras de forma del criterio §4 sobre el vector de celdas v (media entre días)."""
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        p = polar(v)
        P = np.nanmean(p[0:2], 0)
        out = {"P": P}
        if not np.isfinite(P).any():
            return out
        smin = int(np.nanargmin(P))
        m = float(P[smin])
        W = None
        if m < 0:
            n = 1
            for paso in (1, -1):
                k = smin
                for _ in range(NSEC - 1):
                    k = (k + paso) % NSEC
                    if k == smin or not (np.isfinite(P[k]) and P[k] <= m / 2) or n >= NSEC:
                        break
                    n += 1
            W = 30.0 * n
        R_in = float(np.nanmean(p[0:2, smin]))
        R_out = float(p[3, smin]) if np.isfinite(p[3, smin]) else None
        out.update({"m": m, "phi_min": float(SECT_PHI[smin]), "W": W, "R_in": R_in, "R_out": R_out,
                    "decae": None if R_out is None else bool(R_out > R_in / 2),
                    "E_eje": float(np.nanmean(p[0:2, 0])),
                    "barlovento": float(np.nanmean(p[:, np.abs(SECT_PHI) >= 120])),
                    "R_por_anillo_en_phi_min": [None if not np.isfinite(x) else round(float(x), 4) for x in p[:, smin]],
                    "R_por_anillo_en_eje": [None if not np.isfinite(x) else round(float(x), 4) for x in p[:, 0]]})
    return out


def regla_forma(f):
    """Reglas de forma del criterio §5 (sin la de legibilidad): 'pluma', 'sector' o 'intermedia'."""
    if "m" not in f or f["m"] >= 0:
        return "sin lobulo frio"
    pl = (abs(f["phi_min"]) <= 30 and f["W"] is not None and f["W"] <= 90 and f["decae"] is True
          and f["barlovento"] >= f["m"] / 2)
    if pl:
        return "pluma"
    sec = (f["W"] is not None and f["W"] >= 150) or abs(f["phi_min"]) >= 60 or \
        (f["R_out"] is not None and f["R_out"] <= f["R_in"])
    return "sector" if sec else "intermedia"


def cargar(sitio, anio):
    z = np.load(os.path.join(E.CACHE, f"{sitio}_{anio}.npz"))
    keep = E.dias_validos(anio, z["A"].shape[0])
    A, G, TH, SP = z["A"][keep], z["G"][keep], z["TH"][keep], z["SP"][keep]
    dx, dy = plano(sitio, z["pix"])
    az = np.degrees(np.arctan2(dx, dy)) % 360.0
    assert np.allclose(az, z["az"]), "el acimut no coincide con el de S35e"
    return {"A": A, "G": G, "TH": TH, "SP": SP, "az": az, "r": np.hypot(dx, dy), "dist": z["dist"],
            "pix": z["pix"], "keep": keep}


def preparar(sitio, anio, res, lb):
    t0 = time.time()
    c = cargar(sitio, anio)
    K, Mq = compuesto(c["A"], c["G"], c["TH"], c["SP"], c["az"], c["r"])
    Mx = E.matriz(c["A"], c["G"], c["TH"], c["SP"], c["az"])
    both = np.isfinite(Mx) & np.isfinite(Mq)
    lb.setdefault("1_reproduce_S35e", {})[f"{sitio} {anio}"] = {
        "max_dif_K": float(np.abs(Mx - Mq)[both].max()), "mismos_NaN": bool(np.array_equal(np.isnan(Mx), np.isnan(Mq)))}
    Z = np.where(np.isfinite(c["A"]), ZDEM[c["pix"]][None, None, :] / 1000.0, np.nan)
    Kz, _ = compuesto(c["A"], c["G"], c["TH"], c["SP"], c["az"], c["r"], V=Z)
    nd = K.shape[0]
    ar = np.arange(nd)
    Cd = K[ar, ar] - nulo(K)
    Cz = Kz[ar, ar] - nulo(Kz)
    dias = res["pruebas"][f"{sitio} {anio}"]["dias"]
    assert len(dias) == nd
    rumbo = np.array([np.nan if d["rumbo"] is None else d["rumbo"] for d in dias])
    fecha = np.array([d["dia"] for d in dias])
    ev = np.isfinite(np.diag(Mx))
    print(f"{sitio} {anio}: {nd} días, {ev.sum()} evaluables, {time.time() - t0:.0f} s", flush=True)
    return {"c": c, "K": K, "Kz": Kz, "Mx": Mx, "Cd": Cd, "Cz": Cz, "rumbo": rumbo, "fecha": fecha, "ev": ev}


def azar(D, sel, rng, n=N_AZAR):
    """Mapas medios del grupo sel con el viento de otro día evaluable al azar (menos el mismo nulo)."""
    K, Mx = D["K"], D["Mx"]
    nul = nulo(K)
    out = []
    for _ in range(n):
        filas = []
        for d in sel:
            cand = [e for e in np.flatnonzero(np.isfinite(Mx[d])) if e != d]
            e = rng.choice(cand)
            filas.append(K[d, e] - nul[d])
        out.append(media_dias(np.array(filas))[0])
    return np.array(out)


def plantilla(D, sigma, rng):
    """Pluma sintética de 0,5 K del modo --poder de S35e (±15° del rumbo, a menos de 12 km sin corregir), con un error
    fijo de rumbo por día normal de sigma grados. Devuelve c por día del compuesto de la inyección sola (lineal)."""
    c = D["c"]
    A, TH, SP = c["A"], c["TH"], c["SP"]
    err = rng.normal(0.0, sigma, A.shape[0]) if sigma > 0 else np.zeros(A.shape[0])
    th_iny = TH + err[:, None]
    okw = np.isfinite(TH) & (SP >= E.V_MIN)
    mask = (E.angdif(c["az"][None, None, :], np.where(okw, th_iny, -999.0)[:, :, None]) <= E.ANCHO_INY) \
        & (c["dist"][None, None, :] <= E.R_INY) & okw[:, :, None]
    V = np.where(np.isfinite(A), -0.5 * mask, np.nan)
    Kp, _ = compuesto(A, c["G"], TH, SP, c["az"], c["r"], V=V)
    ar = np.arange(A.shape[0])
    return Kp[ar, ar] - nulo(Kp)


def corr(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    return float(np.corrcoef(a[m], b[m])[0, 1]) if m.sum() > 5 else None


def leer(D, sel, rng, nombre):
    """Cifras de forma, banda al azar y clasificación del criterio §5 para el grupo sel (índices de día)."""
    sel = [int(d) for d in sel if D["ev"][d]]
    mu, se, n = media_dias(D["Cd"][sel]) if sel else (np.full(NCELL, np.nan),) * 3
    muz = media_dias(D["Cz"][sel])[0] if sel else np.full(NCELL, np.nan)
    g = {"grupo": nombre, "n_dias": len(sel), "fechas": [str(D["fecha"][d]) for d in sel],
         "c_cuarto_medio_K": None if not sel else
         round(float(np.mean([D["Mx"][d, d] - np.nanmean(D["Mx"][d]) for d in sel])), 4)}
    f = forma(mu)
    g["forma"] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items() if k != "P"}
    g["P"] = [None if not np.isfinite(x) else round(float(x), 4) for x in f["P"]]
    fz = forma(muz)
    g["relieve"] = {"r_mapa_c_vs_cota": None, "P_cota_km": [None if not np.isfinite(x) else round(float(x), 4)
                                                             for x in fz["P"]]}
    extra = {"mu": mu, "se": se, "muz": muz}
    if len(sel) < 2:
        g["lectura"] = "no se lee (menos de 4 días)"
        return g, extra
    rnd = azar(D, sel, rng)
    fr = [forma(x) for x in rnd]
    mr = np.array([x.get("m", np.nan) for x in fr])
    reglas_azar = [regla_forma(x) for x in fr]
    Pr = np.array([x["P"] for x in fr])
    extra.update({"P_azar_5": np.nanpercentile(Pr, 5, 0), "P_azar_95": np.nanpercentile(Pr, 95, 0)})
    r_c = corr(mu[OFF_C:OFF_Q], muz[OFF_C:OFF_Q])
    g["relieve"]["r_mapa_c_vs_cota"] = None if r_c is None else round(r_c, 3)
    g["azar"] = {"reasignaciones": N_AZAR, "m_percentil_5": round(float(np.nanpercentile(mr, 5)), 4),
                 "m_mediana": round(float(np.nanmedian(mr)), 4),
                 "frac_m_le_observado": round(float(np.mean(mr <= f.get("m", np.inf))), 4),
                 "frac_forma_pluma_sin_legibilidad": round(reglas_azar.count("pluma") / N_AZAR, 3),
                 "frac_forma_sector_sin_legibilidad": round(reglas_azar.count("sector") / N_AZAR, 3)}
    rf = regla_forma(f)
    g["regla_forma"] = rf
    if len(sel) < MIN_DIAS:
        g["lectura"] = "no se lee (menos de 4 días)"
        return g, extra
    if not ("m" in f and f["m"] < g["azar"]["m_percentil_5"]):
        lect = "SIN FORMA LEGIBLE"
    else:
        lect = {"pluma": "FORMA DE PLUMA", "sector": "FORMA DE SECTOR (meteorología)",
                "intermedia": "INTERMEDIA"}.get(rf, "SIN FORMA LEGIBLE")
        if r_c is not None and abs(r_c) >= 0.5:
            lect += ", ligada al relieve"
        if rf == "pluma":
            Pz = np.array([np.nan if x is None else x for x in g["relieve"]["P_cota_km"]])
            if np.isfinite(Pz).any() and (np.nanargmin(Pz) == 0 or np.nanargmax(Pz) == 0):
                lect = "PLUMA O VALLE: la imagen no separa"
    if g["azar"]["frac_forma_pluma_sin_legibilidad"] > 0.10:
        lect += " (aviso: más del 10 % de los mapas al azar tienen forma de pluma; la clasificación no discrimina)"
    g["lectura"] = lect
    return g, extra


def figuras(MAPAS, PERF, VMAX):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Wedge
    os.makedirs(FIG, exist_ok=True)
    ext = [-LIM, LIM, -LIM, LIM]

    def panel(ax, v, tit, vmax, cmap="RdBu_r", unidad="K"):
        img = np.flipud(v[OFF_C:OFF_Q].reshape(NC, NC))   # izquierda del viento arriba, como en un mapa
        im = ax.imshow(img, origin="lower", extent=ext, cmap=cmap, vmin=-vmax, vmax=vmax, interpolation="nearest")
        for rr in (4, 12, 20):
            ax.add_patch(Circle((0, 0), rr, fill=False, lw=0.6, ls=":", color="0.3"))
        for a in (45, -45, 135, -135):
            ax.plot([0, 22 * math.cos(math.radians(a))], [0, 22 * math.sin(math.radians(a))], lw=0.5, color="0.5")
        ax.add_patch(Wedge((0, 0), 12, -15, 15, width=8, fill=False, lw=0.9, color="k"))
        ax.plot(0, 0, marker="^", mfc="none", mec="k", ms=7)
        ax.annotate("", xy=(19, -18), xytext=(9, -18), arrowprops=dict(arrowstyle="->", lw=1.2))
        ax.text(14, -16.5, "viento", ha="center", fontsize=7)
        ax.set_title(tit, fontsize=8)
        ax.set_xlim(-LIM, LIM)
        ax.set_ylim(-LIM, LIM)
        ax.set_xticks([-20, -10, 0, 10, 20])
        ax.set_yticks([-20, -10, 0, 10, 20])
        ax.tick_params(labelsize=6)
        return im

    rutas = []
    # figura 1: los grupos leídos
    filas = [("chillan 2026", "Chillán 2026"), ("chillan 2025", "Chillán 2025"), ("antuco 2026", "Antuco 2026"),
             ("longavi 2026", "Longaví 2026")]
    fig, axs = plt.subplots(4, 2, figsize=(7.2, 13.5))
    for i, (k, nm) in enumerate(filas):
        for j, gr in enumerate(("O", "SE")):
            g, ex = MAPAS[f"{k} {gr}"]
            im = panel(axs[i, j], ex["mu"], f"{nm}, días hacia el {gr} (n {g['n_dias']})\n{corto(g)}", VMAX)
            axs[i, j].set_ylabel("transversal, km (+ a la izquierda del viento)", fontsize=6)
            axs[i, j].set_xlabel("a sotavento, km", fontsize=6)
    fig.colorbar(im, ax=axs, shrink=0.35, label="c: frío (−) o tibio (+) respecto del viento de otro día, K")
    fig.suptitle("S36b (post hoc): señal de S35e en coordenadas del viento\nBTD 11,2−12,3 µm, observado menos nulo, "
                 "media de días", fontsize=9)
    p = os.path.join(FIG, "s36b_fig1_mapas_grupos.png")
    fig.savefig(p, dpi=130, bbox_inches="tight")
    plt.close(fig)
    rutas.append(p)
    # figura 2: plantillas e informativos
    claves = [("plantilla exacta", "Pluma sintética 0,5 K, rumbo exacto\n(Chillán 2025, todos los días)"),
              ("plantilla 30", "Pluma sintética 0,5 K, error de rumbo 30°\n(ilustrativo)"),
              ("chillan 2025 todos", None), ("chillan 2025 todos + pluma 0,5 K", None),
              ("chillan 2026 todos", None), ("antuco 2025 O", None),
              ("antuco 2026 fechas O de Chillán", None), ("longavi 2026 fechas O de Chillán", None)]
    fig, axs = plt.subplots(4, 2, figsize=(7.2, 13.5))
    for ax, (k, tit) in zip(axs.ravel(), claves):
        g, ex = MAPAS[k]
        im = panel(ax, ex["mu"], tit or f"{k} (n {g['n_dias']})\n{corto(g)}", VMAX)
    fig.colorbar(im, ax=axs, shrink=0.35, label="c, K")
    fig.suptitle("S36b: plantillas de pluma y grupos informativos (misma escala que la figura 1)", fontsize=9)
    p = os.path.join(FIG, "s36b_fig2_plantillas_informativos.png")
    fig.savefig(p, dpi=130, bbox_inches="tight")
    plt.close(fig)
    rutas.append(p)
    # figura 3: perfiles angulares con banda al azar
    orden = np.argsort(SECT_PHI)
    phi = SECT_PHI[orden]
    fig, axs = plt.subplots(2, 4, figsize=(13, 6), sharey=True)
    tpl = np.array(PERF["plantilla exacta"])[orden]
    tpl30 = np.array(PERF["plantilla 30"])[orden]
    for j, (k, nm) in enumerate(filas):
        for i, gr in enumerate(("O", "SE")):
            ax = axs[i, j]
            g, ex = MAPAS[f"{k} {gr}"]
            if "P_azar_5" in ex:
                ax.fill_between(phi, ex["P_azar_5"][orden], ex["P_azar_95"][orden], color="0.85",
                                label="viento de otro día al azar, 5-95 %")
            ax.plot(phi, np.array(ex_P(g))[orden], "o-", color="C3", label="observado")
            ax.plot(phi, tpl, "--", color="k", lw=1, label="pluma sintética 0,5 K exacta")
            ax.plot(phi, tpl30, ":", color="k", lw=1, label="ídem, error de rumbo 30°")
            ax.axhline(0, color="0.5", lw=0.5)
            ax.set_title(f"{nm}, hacia el {gr} (n {g['n_dias']})", fontsize=8)
            ax.set_xticks([-150, -90, -30, 0, 30, 90, 150])
            ax.tick_params(labelsize=7)
            if i == 1:
                ax.set_xlabel("ángulo respecto de sotavento (°, + a la derecha)", fontsize=7)
    axs[0, 0].set_ylabel("c en 4 a 12 km, K", fontsize=7)
    axs[1, 0].set_ylabel("c en 4 a 12 km, K", fontsize=7)
    axs[0, 0].legend(fontsize=6, loc="lower left")
    fig.suptitle("S36b: perfil angular (anillos de 4 a 12 km). 0° = hacia donde sopla el viento", fontsize=9)
    p = os.path.join(FIG, "s36b_fig3_perfil_angular.png")
    fig.savefig(p, dpi=130, bbox_inches="tight")
    plt.close(fig)
    rutas.append(p)
    # figura 4: relieve rotado
    fig, axs = plt.subplots(2, 3, figsize=(10.5, 7.2))
    for ax, k in zip(axs.ravel(), ["chillan 2026 O", "antuco 2026 O", "longavi 2026 O", "chillan 2026 SE",
                                   "antuco 2026 SE", "longavi 2026 SE"]):
        g, ex = MAPAS[k]
        im = panel(ax, ex["muz"] * 1000.0, f"cota, {k} (n {g['n_dias']})\nr con el mapa de c: "
                   f"{g['relieve']['r_mapa_c_vs_cota']}", 250, cmap="BrBG_r")
    fig.colorbar(im, ax=axs, shrink=0.5, label="cota con el viento del día menos con el de otro día, m")
    fig.suptitle("S36b: el relieve visto en las mismas coordenadas del viento", fontsize=9)
    p = os.path.join(FIG, "s36b_fig4_relieve.png")
    fig.savefig(p, dpi=130, bbox_inches="tight")
    plt.close(fig)
    rutas.append(p)
    return rutas


def corto(g):
    t = g.get("lectura") or g.get("regla_forma", "")
    return t.split(" (aviso")[0].split(":")[0][:48]


def ex_P(g):
    return [np.nan if x is None else x for x in g["P"]]


def main():
    t0 = time.time()
    res = json.load(open(os.path.join(OV, "s35e_rotacion_viento", "resultados", "s35e_resultado.json"),
                         encoding="utf-8"))
    lb = {}
    DATA = {}
    for k in ("chillan 2026", "chillan 2025", "antuco 2026", "longavi 2026", "antuco 2025"):
        DATA[k] = preparar(*k.split(), res, lb)
    rng = np.random.default_rng(SEMILLA)
    # línea base 2: viento constante hacia el SE, c tiene que ser cero en todas las celdas
    c = DATA["chillan 2025"]["c"]
    Kc, _ = compuesto(c["A"], c["G"], np.full_like(c["TH"], 135.0), np.full_like(c["SP"], 10.0), c["az"], c["r"])
    ar = np.arange(Kc.shape[0])
    lb["2_viento_constante_c_max_abs_K"] = float(np.nanmax(np.abs(Kc[ar, ar] - nulo(Kc))))
    MAPAS, PERF = {}, {}
    # plantillas (Chillán 2025, todos los días evaluables)
    D25 = DATA["chillan 2025"]
    sel25 = np.flatnonzero(D25["ev"])
    for nm, sg in (("plantilla exacta", 0.0), ("plantilla 30", SIGMA_RUMBO)):
        Cp = plantilla(D25, sg, np.random.default_rng(SEMILLA))
        mu = media_dias(Cp[sel25])[0]
        f = forma(mu)
        g = {"grupo": nm, "n_dias": int(len(sel25)),
             "forma": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items() if k != "P"},
             "P": [None if not np.isfinite(x) else round(float(x), 4) for x in f["P"]],
             "regla_forma": regla_forma(f)}
        g["lectura"] = {"pluma": "FORMA DE PLUMA", "sector": "FORMA DE SECTOR", "intermedia": "INTERMEDIA"}.get(
            g["regla_forma"], g["regla_forma"])
        p = polar(mu)
        if nm == "plantilla exacta":
            lb["3_plantilla_en_eje"] = {"c_eje_4_12": round(float(np.nanmean(p[0:2, 0])), 4),
                                         "c_min_fuera_del_eje_4_12": round(float(np.nanmin(np.nanmean(p[0:2, 1:], 0))), 4),
                                         "pasa": bool(np.nanargmin(np.nanmean(p[0:2], 0)) == 0)}
        MAPAS[nm] = (g, {"mu": mu})
        PERF[nm] = ex_P(g)
        print(nm, g["lectura"], g["forma"], flush=True)
    # grupos
    for k, D in DATA.items():
        R = D["rumbo"]
        grupos = {"O": np.flatnonzero((R >= 180) & (R < 360)), "SE": np.flatnonzero((R >= 90) & (R < 180)),
                  "todos": np.arange(len(R))}
        for gr, sel in grupos.items():
            if k == "antuco 2025" and gr != "O":
                continue
            g, ex = leer(D, sel, rng, f"{k} {gr}")
            MAPAS[f"{k} {gr}"] = (g, ex)
            print(f"{k} {gr}: n {g['n_dias']}, {g['lectura']}, {g.get('forma')}", flush=True)
    # vecinas en las fechas hacia el O de Chillán 2026
    f_o = set(MAPAS["chillan 2026 O"][0]["fechas"])
    for k in ("antuco 2026", "longavi 2026"):
        D = DATA[k]
        sel = [i for i, f in enumerate(D["fecha"]) if f in f_o]
        g, ex = leer(D, sel, rng, f"{k} fechas O de Chillán")
        MAPAS[f"{k} fechas O de Chillán"] = (g, ex)
        print(f"{k} fechas O de Chillán: n {g['n_dias']}, {g['lectura']}, {g.get('forma')}", flush=True)
    # Chillán 2025 con pluma (informativo): forma sobre el ruido real
    mu25 = MAPAS["chillan 2025 todos"][1]["mu"]
    mu_tpl = MAPAS["plantilla exacta"][1]["mu"]
    f = forma(mu25 + mu_tpl)
    MAPAS["chillan 2025 todos + pluma 0,5 K"] = ({"grupo": "chillan 2025 todos + pluma 0,5 K",
                                                  "n_dias": int(len(sel25)), "regla_forma": regla_forma(f),
                                                  "forma": {k: (round(v, 4) if isinstance(v, float) else v)
                                                            for k, v in f.items() if k != "P"}},
                                                 {"mu": mu25 + mu_tpl})
    vals = np.concatenate([np.abs(MAPAS[f"{k} {g}"][1]["mu"][OFF_C:OFF_Q]) for k in
                           ("chillan 2026", "chillan 2025", "antuco 2026", "longavi 2026") for g in ("O", "SE")])
    VMAX = float(np.round(np.nanpercentile(vals, 98), 1)) or 0.5
    rutas = figuras(MAPAS, PERF, VMAX)
    out = {"aviso": "POST HOC descriptivo: no decide nada ni cambia el rótulo de S35e",
           "criterio": "../criterio.md (a971ec4)", "linea_base_roja": lb, "escala_figuras_K": VMAX,
           "sectores_phi": SECT_PHI.tolist(), "anillos_km": RINGS.tolist(),
           "grupos": {k: g for k, (g, _) in MAPAS.items()}, "figuras": rutas, "segundos": round(time.time() - t0)}
    os.makedirs(RES, exist_ok=True)
    with open(os.path.join(RES, "s36b_compuesto.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("línea base", lb, flush=True)
    print("listo", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    main()
