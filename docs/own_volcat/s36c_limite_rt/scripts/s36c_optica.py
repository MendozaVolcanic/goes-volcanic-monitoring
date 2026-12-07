r"""S36c: propiedades ópticas de las partículas de la pluma (criterio.md §2).

Por qué: cuánto apaga una pluma de ceniza o de gotas la radiación de cada banda depende de qué tan fuerte absorbe y
dispersa cada partícula. Eso lo da la teoría de Mie (esferas) con el índice de refracción complejo del material,
promediada sobre una distribución de tamaños. La "absorción inversa" de la ceniza (más absorción a 10-11 µm que a
12 µm) sale del índice de Pollack et al. 1973, no se impone.

Insumos (criterio §2): índices ARIA de Oxford en D:\goes_notas\s36\s36c\rt_insumos\ri (huellas en SHA256SUMS):
andesita Pollack 1973 (interpolado), agua líquida Downing y Williams 1975 (300 K), hielo Warren y Brandt 2008 (266 K).
Distribución lognormal en número con desviación geométrica sg; radio efectivo = momento 3 / momento 2 (Hansen y Travis
1974): r_eff = r_g exp(2,5 ln² sg).

Salidas por número de onda: coeficiente másico de extinción k_ext (m2/g), albedo de dispersión simple w, asimetría g y
función de fase p(cos Θ) normalizada a (1/2)∫p dμ = 1.
"""
import os

import miepython
import numpy as np

RI = r"D:\goes_notas\s36\s36c\rt_insumos\ri"
DENS = {"ceniza": 2.3, "agua": 1.0, "hielo": 0.917}   # g/cm3: ceniza Saint 2024 (criterio §2); agua 1,0 y hielo 0,917
                                                     # son densidades estándar del agua y del hielo Ih
NANG = 721
COSTH = np.cos(np.linspace(0.0, np.pi, NANG))         # Θ cada 0,25°


def _leer_ri(nombre):
    filas = [ln.split() for ln in open(os.path.join(RI, nombre), encoding="utf-8") if ln.strip() and not ln.startswith("#")]
    a = np.array([[float(x) for x in f[:3]] for f in filas])
    fmt = [ln for ln in open(os.path.join(RI, nombre), encoding="utf-8") if ln.startswith("#FORMAT")][0]
    if "WAVN" in fmt:
        nu = a[:, 0]
    else:
        nu = 1e4 / a[:, 0]
    o = np.argsort(nu)
    return nu[o], a[o, 1], a[o, 2]


ARCH = {"ceniza": "andesite_Pollack_1973.ri", "agua": "H2O_300K_Downing_1975.ri", "hielo": "ice_266K_Warren_2008.ri"}


def indice(especie, nu):
    """Índice complejo n - i k (convención de miepython) interpolado linealmente en número de onda."""
    nn, n, k = _leer_ri(ARCH[especie])
    ok = np.isfinite(n) & np.isfinite(k)
    return np.interp(nu, nn[ok], n[ok]) - 1j * np.interp(nu, nn[ok], k[ok])


def radios(r_eff, sg, n=160):
    """Rejilla log de radios (µm) y peso en número de la lognormal con ese radio efectivo."""
    ls = np.log(sg)
    rg = r_eff / np.exp(2.5 * ls ** 2)
    lr = np.linspace(np.log(rg) - 5 * ls, np.log(rg) + 5 * ls + np.log(4.0), n)   # cola grande más larga: pesa en r³
    r = np.exp(lr)
    w = np.exp(-0.5 * ((lr - np.log(rg)) / ls) ** 2)   # dN/dlnr
    w = w * np.gradient(lr)
    return r, w / w.sum()


def optica(especie, r_eff, sg, nus, fase=True):
    """Propiedades de la distribución en cada número de onda de `nus` (cm-1)."""
    r, w = radios(r_eff, sg)
    m = indice(especie, np.asarray(nus, float))
    area, vol = np.pi * r ** 2, 4.0 / 3.0 * np.pi * r ** 3
    out = {k: np.zeros(len(nus)) for k in ("kext", "w", "g", "qext_media")}
    P = np.zeros((len(nus), NANG)) if fase else None
    for i, nu in enumerate(nus):
        lam = 1e4 / nu                                       # µm
        x = 2 * np.pi * r / lam
        qe, qs, _, gg = miepython.efficiencies_mx(m[i], x)
        qe, qs, gg = np.asarray(qe), np.asarray(qs), np.asarray(gg)
        se = (w * area * qe).sum()
        ss = (w * area * qs).sum()
        out["kext"][i] = se / ((w * vol).sum() * DENS[especie])      # m2/g (ver docstring de s36c_rt.k_masa)
        out["w"][i] = ss / se
        out["g"][i] = (w * area * qs * gg).sum() / ss
        out["qext_media"][i] = se / (w * area).sum()
        if fase:
            acc = np.zeros(NANG)
            for rj, wj, xj, qsj in zip(r, w, x, qs):
                if wj * rj ** 2 * qsj < 1e-12 * ss / np.pi:
                    continue
                s1, s2 = miepython.S1_S2(m[i], xj, COSTH, norm="qsca")
                acc += wj * np.pi * rj ** 2 * 0.5 * (np.abs(s1) ** 2 + np.abs(s2) ** 2)
            acc /= 0.5 * np.trapezoid(acc[::-1], COSTH[::-1])            # (1/2)∫ p dμ = 1
            P[i] = acc
    if fase:
        out["P"] = P
    out["nus"] = np.asarray(nus, float)
    return out


def beta_teo(op_a, op_b):
    """β de Pavolonis 2010 ec. 4: [(1 - w g) σext]_a / [(1 - w g) σext]_b (las densidades se cancelan)."""
    fa = (1 - op_a["w"] * op_a["g"]) * op_a["kext"]
    fb = (1 - op_b["w"] * op_b["g"]) * op_b["kext"]
    return fa / fb
