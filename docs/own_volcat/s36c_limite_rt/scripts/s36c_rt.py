r"""S36c: transferencia radiativa de un píxel con pluma tenue sobre la cumbre (criterio.md §2).

Física, en el orden en que la recorre la radiación:
1. La superficie (nieve o roca) emite según su temperatura y emisividad, y refleja la radiación que baja del cielo.
2. El aire entre la superficie y la pluma absorbe y emite (vapor, CO2, ozono): modelo línea por línea de H3,
   validado en C2 (PR 71), extendido aquí a C13.
3. La pluma es una capa delgada e isoterma a la temperatura del aire donde está. Deja pasar parte de lo que viene de
   abajo (directo más lo que dispersa hacia arriba), refleja un poco de lo que baja del cielo, y emite el resto
   (Kirchhoff: emisión = 1 − transmisión − reflexión, para una capa isoterma). R y T se calculan por duplicación y suma
   (Hansen y Travis 1974) con 16 ángulos de Gauss más el ángulo del satélite (peso cero), función de fase de Mie
   promediada en azimut. El SO2 es gas: sólo absorbe y emite, sin dispersión.
4. El aire sobre la pluma vuelve a absorber y emitir hasta el satélite.
5. En el píxel, la radiancia es f·(con pluma) + (1 − f)·(despejado).

Supuestos declarados: la pluma no cambia la radiación que baja hasta la superficie (efecto de segundo orden por la
reflectividad 1 − ε de la superficie); la capa de partículas se pone en la presión de su centro, sin gas propio
(el gas de esos 0,5 km queda en la columna); el aire que baja al nivel de la superficie usa el ángulo de difusividad
1,66 como `rt.py`.

Insumos: tabla de H3 (variable H3_RT_LBL, por defecto la copia rescatada) más la extensión a C13 que arma
`construir_lut_c13` en D:\goes_notas\s36\s36c\rt_insumos\lut_c13.npz.
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
INS = r"D:\goes_notas\s36\s36c\rt_insumos"
os.environ.setdefault("H3_RT_DL", r"D:\goes_cache\rt")
os.environ.setdefault("H3_RT_LBL", r"D:\goes_notas\local_f3a7d295\h12_datos\extra\h3_meta\lbl")
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "h3_h7", "scripts_h3")))
import lbl  # noqa: E402
import rt  # noqa: E402

BANDAS = (11, 13, 14, 15)
SRF_ARCH = {11: os.path.join(lbl.DL, "srf", "ABI_FM4_10Mar2016_CH11.SRF"),
            13: os.path.join(INS, "ABI_FM4_10Mar2016_CH13.SRF"),
            14: os.path.join(lbl.DL, "srf", "ABI_FM4_10Mar2016_CH14.SRF"),
            15: os.path.join(lbl.DL, "srf", "ABI_FM4_10Mar2016_CH15.SRF")}
NU4 = (958.01, 1020.0)          # tramo nuevo: sigue al primer tramo de H3 (753 a 958 cm-1, paso 0,01)
NGAUSS = 16
RD, G0 = 287.05, 9.80665        # J/(kg K) aire seco; gravedad estándar (la misma de rt.py)
DU = 2.6867e16                  # molec/cm2 por unidad Dobson (definición)
NA = 6.02214076e23
M_SO2 = 64.066                  # g/mol


def srf(b, nu):
    a = np.loadtxt(SRF_ARCH[b])
    a = a[np.argsort(a[:, 0])]
    return np.interp(nu, a[:, 0], a[:, 1], left=0.0, right=0.0)


# ---------------------------------------------------------------- gases
def construir_lut_c13(out=os.path.join(INS, "lut_c13.npz")):
    """k de H2O, O3 y gases fijos en el tramo 958,01 a 1020 cm-1, con la MISMA rejilla de T por capa de H3."""
    import hapi
    z = np.load(os.path.join(rt.LBL, "lut.npz"))
    TG = z["TG"]
    nT = TG.shape[1]
    L0 = dict(np.load(os.path.join(rt.LBL, "lineas.npz")))
    L1 = dict(np.load(os.path.join(INS, "lineas_ext.npz")))
    sel0 = L0["nu"] >= NU4[0] - lbl.WING
    L = {k: np.concatenate([L0[k][sel0], L1[k]]) for k in L1}
    nu = np.arange(NU4[0], NU4[1] + lbl.DNU / 2, lbl.DNU)
    keep = np.zeros(len(L["nu"]), bool)
    for M, N in rt.NCOL.items():
        keep |= (L["M"] == M) & (L["sw"] * N >= 1e-5)
    ps = np.repeat(rt.PMID, nT)
    Ts = TG.ravel()
    kh = lbl.kabs(nu, ps, Ts, L, keep & (L["M"] == 1), True, hapi.partitionSum).astype("float32")
    ko = lbl.kabs(nu, ps, Ts, L, keep & (L["M"] == 3), False, hapi.partitionSum).astype("float32")
    kf = np.zeros_like(kh)
    for M, v in rt.VMR_FIJO.items():
        kf += v * lbl.kabs(nu, ps, Ts, L, keep & (L["M"] == M), False, hapi.partitionSum).astype("float32")
    np.savez(out, nu=nu, TG=TG, kh=kh.reshape(rt.NL, nT, -1), ko=ko.reshape(rt.NL, nT, -1),
             kf=kf.reshape(rt.NL, nT, -1),
             nlin=np.array([(keep & (L["M"] == M)).sum() for M in (1, 2, 3, 4, 6)]))
    return out


class Gases(rt.Modelo):
    """rt.Modelo de H3 con la rejilla extendida a C13 y sólo los números de onda que usan C11, C13, C14 y C15."""

    def __init__(self):
        z = np.load(os.path.join(rt.LBL, "lut.npz"))
        z4 = np.load(os.path.join(INS, "lut_c13.npz"))
        assert np.allclose(z["TG"], z4["TG"])
        nu = np.concatenate([z["nu"], z4["nu"]])
        s = {b: srf(b, nu) for b in BANDAS}
        usa = np.zeros(len(nu), bool)
        for b in BANDAS:
            usa |= s[b] > 0
        self.nu = nu[usa]
        self.TG = z["TG"]
        for k in ("kh", "ko", "kf"):
            setattr(self, k, np.concatenate([z[k], z4[k]], axis=2)[:, :, usa])
        import netCDF4
        d = netCDF4.Dataset(os.path.join(lbl.DL, "mtckd", "absco-ref_wv-mt-ckd.nc"))
        w = d["wavenumbers"][:].data
        self.c_s = np.interp(self.nu, w, d["self_absco_ref"][:].data)
        self.c_f = np.interp(self.nu, w, d["for_absco_ref"][:].data)
        self.c_x = np.interp(self.nu, w, d["self_texp"][:].data)
        self.P0 = float(d["ref_press"][...])
        self.T0 = float(d["ref_temp"][...])
        d.close()
        self.srf = {b: s[b][usa] for b in BANDAS}
        self.sl = {b: np.flatnonzero(self.srf[b] > 0) for b in BANDAS}

    def capas_tau(self, plev, T, q, o3, psfc):
        """Capas de abajo hacia arriba: (tau vertical por nu, T, p base, p tope)."""
        cs = self.capas(plev, T, q, o3, psfc)
        tc = self.tau_capas(cs)
        out = []
        for (l, *_), (tau, tt) in zip(cs, tc):
            out.append((tau, tt, min(rt.PBOT[l], psfc), rt.PTOP[l]))
        return out


def p_de_z(plev, T, q, zsfc, psfc, z):
    """Presión (hPa) a la altura z (m s.n.m.) integrando la hipsométrica desde la superficie del GFS (T virtual)."""
    lp = np.log(plev)
    pts = np.concatenate([[psfc], plev[plev < psfc]])
    tv = lambda p: np.interp(np.log(p), lp[::-1], (T * (1 + 0.608 * q))[::-1])   # noqa: E731
    zs = [zsfc]
    for a, b in zip(pts[:-1], pts[1:]):
        zs.append(zs[-1] + RD * 0.5 * (tv(a) + tv(b)) / G0 * np.log(a / b))
    zs = np.array(zs)
    if np.ndim(z) == 0:
        return float(np.exp(np.interp(z, zs, np.log(pts))))
    return np.exp(np.interp(z, zs, np.log(pts)))


def t_de_p(plev, T, p):
    return float(np.interp(np.log(p), np.log(plev)[::-1], T[::-1]))


# ---------------------------------------------------------------- capa de partículas
def angulos(mu_s):
    x, w = np.polynomial.legendre.leggauss(NGAUSS)
    mu = 0.5 * (x + 1)
    wq = 0.5 * w
    return np.concatenate([mu, [mu_s]]), np.concatenate([wq, [0.0]])


def fase_azimut(costh, P, mu, nphi=128):
    """P+ (misma semiesfera) y P− (opuesta) promediadas en azimut, filas normalizadas a (1/2)Σ w (P+ + P−) = 1."""
    th = np.arccos(np.clip(costh, -1, 1))       # costh decreciente -> th creciente
    phi = np.linspace(0, np.pi, nphi)
    s = np.sqrt(1 - mu ** 2)
    out = []
    for sgn in (1.0, -1.0):
        c = sgn * mu[:, None, None] * mu[None, :, None] + s[:, None, None] * s[None, :, None] * np.cos(phi)[None, None, :]
        v = np.interp(np.arccos(np.clip(c, -1, 1)), th, P)
        out.append(np.trapezoid(v, phi, axis=2) / np.pi)
    return out


def capa(tau, w, Pp, Pm, mu, wq, dt0=1e-6):
    """R y T (matrices sobre ángulos, con el peso de cuadratura en la columna) de una capa homogénea."""
    n = len(mu)
    if tau <= 0:
        return np.zeros((n, n)), np.eye(n)
    N = max(0, int(np.ceil(np.log2(tau / dt0))))
    dt = tau / 2 ** N
    a = (w * dt / (2 * mu))[:, None]
    R = a * (wq[None, :] * Pm)
    # Atenuación y dispersión, ambas a primer orden en dt. Con exp(-dt/mu) en la diagonal y la dispersión lineal, la
    # capa inicial no conserva energía en los ángulos rasantes (mu = 0,005) y la duplicación acumula el error (1e-4
    # con w = 1, R3 versión 1); a primer orden las dos, el error queda en 1e-10.
    T = np.diag(1.0 - dt / mu) + a * (wq[None, :] * Pp)
    eye = np.eye(n)
    for _ in range(N):
        TA = T @ np.linalg.inv(eye - R @ R)
        R, T = R + TA @ R @ T, TA @ T
    return R, T


class Pluma:
    """Óptica de una pluma de partículas tabulada en los números de onda de la óptica, por banda."""

    def __init__(self, op, mu_s):
        self.op = op
        self.mu, self.wq = angulos(mu_s)
        import s36c_optica as O
        self.Pp, self.Pm = [], []
        for P in op["P"]:
            pp, pm = fase_azimut(O.COSTH, P, self.mu)
            rs = 0.5 * ((pp + pm) * self.wq[None, :]).sum(1)
            rs[-1] = 0.5 * ((pp[-1, :-1] + pm[-1, :-1]) * self.wq[None, :-1]).sum()
            self.Pp.append(pp / rs[:, None])
            self.Pm.append(pm / rs[:, None])

    def filas(self, masa):
        """Filas del ángulo del satélite: T_s (n), R_s (n) y emisión E_s, por número de onda de la óptica."""
        nn = len(self.op["nus"])
        Ts, Rs, Es = np.zeros((nn, len(self.mu))), np.zeros((nn, len(self.mu))), np.zeros(nn)
        for i in range(nn):
            tau = masa * self.op["kext"][i]
            R, T = capa(tau, self.op["w"][i], self.Pp[i], self.Pm[i], self.mu, self.wq)
            Ts[i], Rs[i] = T[-1], R[-1]
            Es[i] = 1.0 - T[-1].sum() - R[-1].sum()
        return Ts, Rs, Es


# ---------------------------------------------------------------- escena
class Escena:
    """Piezas de gas de un perfil, cortado en la superficie del píxel y en la presión del centro de la pluma."""

    def __init__(self, G, prof, z_pix, z_pluma, mu_s):
        p, T, q, o3 = prof["p"], prof["T"], prof["q"], prof["o3"]
        self.G, self.mu_s = G, mu_s
        self.mu, self.wq = angulos(mu_s)
        self.psfc = p_de_z(p, T, q, prof["zsfc"], prof["psfc"], z_pix)
        self.pc = p_de_z(p, T, q, prof["zsfc"], prof["psfc"], z_pluma)
        self.Tc = t_de_p(p, T, self.pc)
        self.Tair_sfc = t_de_p(p, T, self.psfc)
        caps = G.capas_tau(p, T, q, o3, self.psfc)
        bajo, sobre = [], []
        for tau, tt, pb, pt in caps:
            if pt >= self.pc:
                bajo.append((tau, tt))
            elif pb <= self.pc:
                sobre.append((tau, tt))
            else:
                fr = (pb - self.pc) / (pb - pt)
                bajo.append((tau * fr, tt))
                sobre.append((tau * (1 - fr), tt))
        nu = G.nu
        mu = self.mu[:, None]
        # bajada difusa a la superficie (como rt.py: sec 1,66, todas las capas)
        todas = bajo + sobre
        Bl = [lbl.planck(nu, np.array(tt)) for _, tt in todas]
        acc = np.zeros(len(nu))
        self.Ldn_sfc = np.zeros(len(nu))
        for (tau, _), B in zip(todas, Bl):
            self.Ldn_sfc += B * (np.exp(-acc * 1.66) - np.exp(-(acc + tau) * 1.66))
            acc = acc + tau
        # subida hasta la base de la pluma, por ángulo: emisión del aire de abajo y transmisión de la superficie
        Bb = Bl[:len(bajo)]
        self.Lb_aire = np.zeros((len(self.mu), len(nu)))
        acc = np.zeros(len(nu))
        for (tau, _), B in zip(bajo[::-1], Bb[::-1]):            # desde la pluma hacia abajo
            self.Lb_aire += B[None, :] * (np.exp(-acc[None, :] / mu) - np.exp(-(acc + tau)[None, :] / mu))
            acc = acc + tau
        self.tb = np.exp(-acc[None, :] / mu)                       # de la superficie a la pluma
        # bajada al tope de la pluma, por ángulo
        Bs = Bl[len(bajo):]
        self.La = np.zeros((len(self.mu), len(nu)))
        acc = np.zeros(len(nu))
        for (tau, _), B in zip(sobre, Bs):
            self.La += B[None, :] * (np.exp(-acc[None, :] / mu) - np.exp(-(acc + tau)[None, :] / mu))
            acc = acc + tau
        # subida desde la pluma al satélite
        self.Lup_sobre = np.zeros(len(nu))
        acc = np.zeros(len(nu))
        for (tau, _), B in zip(sobre[::-1], Bs[::-1]):
            self.Lup_sobre += B * (np.exp(-acc / self.mu_s) - np.exp(-(acc + tau) / self.mu_s))
            acc = acc + tau
        self.t_sobre = np.exp(-acc / self.mu_s)
        self.Bc = lbl.planck(nu, np.array(self.Tc))

    def _Lb(self, eps, Ts, solo_sat=False):
        Lsfc = eps * lbl.planck(self.G.nu, np.array(Ts)) + (1 - eps) * self.Ldn_sfc
        if solo_sat:                                   # sólo el ángulo del satélite (cielo despejado, gas)
            return self.Lb_aire[-1] + self.tb[-1] * Lsfc
        return self.Lb_aire + self.tb * Lsfc[None, :]

    def banda(self, b, L):
        s = self.G.srf[b]
        return float((s * L).sum() / s.sum())

    def despejado(self, eps, Ts):
        """Radiancias de banda de cielo despejado. eps: dict banda -> emisividad."""
        out = {}
        for b in BANDAS:
            Lb = self._Lb(eps[b], Ts, solo_sat=True)
            out[b] = self.banda(b, self.t_sobre * Lb + self.Lup_sobre)
        return out

    def con_capa(self, eps, Ts, filas_por_banda, nus_por_banda):
        """Radiancias de banda con la capa de partículas cubriendo todo el píxel.
        filas_por_banda[b] = (Ts, Rs, Es) en los números de onda nus_por_banda[b]."""
        out = {}
        for b in BANDAS:
            j = self.G.sl[b]
            nu = self.G.nu[j]
            Tsr, Rsr, Esr = filas_por_banda[b]
            x = nus_por_banda[b]
            ip = lambda A: np.stack([np.interp(nu, x, A[:, k]) for k in range(A.shape[1])])   # noqa: E731
            Tk, Rk, Ek = ip(Tsr), ip(Rsr), np.interp(nu, x, Esr)
            Lb = self._Lb(eps[b], Ts)[:, j]
            Ltop = (Tk * Lb).sum(0) + (Rk * self.La[:, j]).sum(0) + Ek * self.Bc[j]
            L = np.zeros(len(self.G.nu))
            L[j] = self.t_sobre[j] * Ltop + self.Lup_sobre[j]
            out[b] = self.banda(b, L)
        return out

    def con_gas(self, eps, Ts, tau_gas):
        """Capa de gas absorbente sin dispersión (SO2) en la presión de la pluma. tau_gas: vertical, por nu."""
        tdir = np.exp(-tau_gas[None, :] / self.mu[-1])
        out = {}
        for b in BANDAS:
            Lb = self._Lb(eps[b], Ts, solo_sat=True)
            Ltop = tdir[0] * Lb + (1 - tdir[0]) * self.Bc
            out[b] = self.banda(b, self.t_sobre * Ltop + self.Lup_sobre)
        return out


def k_so2(nu, p_hpa, T):
    """Sección eficaz del SO2 (cm2/molec) a (p, T) con las líneas HITRAN bajadas por s36c_lineas.py."""
    import hapi
    L = dict(np.load(os.path.join(INS, "lineas_so2.npz")))
    N = 35 * DU
    sel = L["sw"] * N >= 1e-6
    return lbl.kabs(nu, np.array([p_hpa]), np.array([T]), L, sel, False, hapi.partitionSum)[0]


def so2_dobson(masa_gm2):
    """g/m2 de SO2 a unidades Dobson."""
    return masa_gm2 / M_SO2 * NA / 1e4 / DU


def bt(R, co):
    return float(rt.bt_de_rad(R, co))
