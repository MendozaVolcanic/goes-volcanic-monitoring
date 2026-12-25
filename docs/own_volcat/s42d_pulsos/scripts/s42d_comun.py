r"""S42d §3: índice y del cráter a 1,6 µm, estadístico T por días y emisiones para pintar.
Por qué así: y compara el cráter con las cumbres de alrededor en el mismo cuadro, y cada día se compara consigo mismo; así nieve,
sol y estación no entran. Límite: una nube meteorológica chica justo sobre el cráter no se distingue de una emisión.
Geometría y sol: s21b_comun, sin cambios. Contornos: S41 (PR 178). Contrastes: S42a (PR 181).
"""
import os
import sys
from datetime import datetime, timedelta

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "s21b_reflejadas", "scripts"))
import s21b_comun as C  # noqa: E402

RES = os.path.join(AQUI, "..", "resultados")
DIRS = [r"D:\goes_notas\s42\d\l1b_c05", r"D:\goes_notas\s42\a\l1b_c05"]
SEL = r"D:\goes_notas\s42\d\seleccion.npy"
LATLON = r"D:\goes_notas\local_f3a7d295\cache_rescatada\reproducir_volcat\latlon.npz"
DEMV = r"D:\goes_cache\etapa3_chillan\dem_ventana.npz"
FUENTE = np.array([-0.25, -0.50])                       # puntos calientes, km E y N del punto de referencia (S41)
R_DISCO, H0, H1, VMAX = 1.5, 3500.0, 4800.0, 12.0       # km; m sobre el elipsoide; m/s
ANILLO, COTA = (5.0, 10.0), 1500.0                      # km, m
RHO_NUBE, FRAC_NUBE, R_NUBE = 0.30, 0.10, 12.0
NARM, GL_MIN, INFO_MIN, DIAS_MIN = 7, 5, 0.05, 10
XK, YK = (C._GX - C._CX) / 1000, (C._GY - C._CY) / 1000

# [E km, N km, semiejes km, giro], contraste a 1,6 µm. Sólo contornos que aclaran (los siete días que decidían en S42a)
EMISIONES = {
    "10-14": [([-0.25, -0.65, 0.22, 0.14, 90], 0.163 - 0.109)],
    "10-16": [([-0.70, -1.60, 0.45, 0.40, 0], 0.445 - 0.034), ([-0.35, -0.90, 0.40, 0.10, 65], 0.120 - 0.081)],
    "10-18": [([-0.23, -0.63, 0.15, 0.07, 75], 0.326 - 0.063)],
    "10-24": [([-0.47, -0.75, 0.50, 0.17, 39], 0.473 - 0.130)],
    "10-29": [([0.80, -0.35, 0.40, 0.25, 20], 0.188 - 0.032), ([1.25, 0.25, 0.25, 0.15, 0], 0.106 - 0.018)],
    "10-31": [([1.25, -3.05, 1.73, 0.15, -57], 0.057 - 0.028)],
    "11-10": [([0.80, 1.75, 0.55, 0.25, 50], 0.083 - 0.013)],
}


def abrir(dt):
    for d in DIRS:
        p = os.path.join(d, f"{dt:%Y%m%d_%H%M}.npz")
        if os.path.exists(p):
            return np.load(p)
    return None


def geo():
    z = abrir(datetime(2025, 10, 1, 14, 0))
    return C.Banda("C05", z["x"], z["y"])


def rho(dt, g):
    z = abrir(dt)
    if z is None:
        return np.full(g.shape, np.nan)
    tf = C.hora_fila(z["tb"], g)
    d0 = tf[0].replace(hour=0, minute=0, second=0, microsecond=0)
    h = np.array([(t - d0).total_seconds() / 3600 for t in tf])[:, None]
    return z["kappa0"] * z["rad"].astype(float) / np.cos(np.radians(C.sol(tf[0], g.lat, g.lon, h)[0]))


class Sitio:
    """Pesos del disco en la cumbre vista por GOES (con paralaje), anillo de comparación y entorno para la regla de nubes."""

    def __init__(self, g):
        self.g = g
        m = (XK - FUENTE[0]) ** 2 + (YK - FUENTE[1]) ** 2 <= R_DISCO ** 2
        self.w = np.mean([g.fraccion(m, h) for h in np.linspace(H0, H1, 14)], 0)
        self.w /= self.w.sum()
        e, n = g.km_desde(*C.CRATER)
        r = np.hypot(e, n)
        z, dem = np.load(LATLON), np.load(DEMV)["zdem"].ravel()
        la, lo = z["lat"].ravel(), z["lon"].ravel()
        cota = np.zeros(g.shape)
        for p in np.argwhere(r <= R_NUBE):
            p = tuple(p)
            cota[p] = dem[np.argmin((la - g.lat[p]) ** 2 + ((lo - g.lon[p]) * 0.8) ** 2)]
        t = self.w > 0
        for ax in (0, 1):
            t = t | np.roll(t, 1, ax) | np.roll(t, -1, ax)
        self.anillo = (r >= ANILLO[0]) & (r <= ANILLO[1]) & (cota >= COTA) & ~t
        self.entorno = (r <= R_NUBE) & ~t

    def y(self, R):
        """Índice del cráter, o NaN si el cuadro falta o está nublado alrededor."""
        x = R[self.entorno]
        if np.isfinite(x).mean() < 0.9 or np.nanmean(x > RHO_NUBE) > FRAC_NUBE or not np.isfinite(R[self.w > 0]).all():
            return np.nan
        return float((self.w * np.where(self.w > 0, R, 0)).sum() - np.nanmedian(R[self.anillo]))


def serie(sitio, g, d0, n):
    return np.array([[sitio.y(rho(d0 + timedelta(days=i, minutes=780 + 10 * j), g)) for j in range(36)] for i in range(n)])


def biblioteca(g, sitio, n=1000, sem=42):
    """n emisiones de S41 al azar, ya resumidas en lo que suman a y: contorno, rapidez, altura y hasta 5 min de desfase."""
    rng, out = np.random.default_rng(sem), []
    tr = C.Transformer.from_crs("EPSG:32719", 4326, always_xy=True).transform
    for _ in range(n):
        els = EMISIONES[list(EMISIONES)[rng.integers(len(EMISIONES))]]
        v, h, dt, s = rng.uniform(0, VMAX), rng.uniform(H0, H1), rng.uniform(-5, 5), 0.0
        for (cx, cy, a, b, gi), con in els:
            t = np.radians(gi)
            u = (XK - cx) * np.cos(t) + (YK - cy) * np.sin(t)
            q = -(XK - cx) * np.sin(t) + (YK - cy) * np.cos(t)
            m = (u / a) ** 2 + (q / b) ** 2 <= 1
            c = np.array([cx, cy]) - FUENTE
            r = np.hypot(*c)
            km = max(v * dt * 0.06, -r)
            lon, lat = tr(C._GX[m] + 1000 * c[0] / r * km, C._GY[m] + 1000 * c[1] / r * km)
            f, co, ok = g.indices(lat, lon, h)
            s += con * (sitio.w[f[ok], co[ok]] * C.CELDA_KM2 / g.area[f[ok], co[ok]]).sum()
        out.append(s)
    return np.array(out)


BASE = np.stack([np.cos(np.pi * k * (np.arange(36) + 0.5) / 36) for k in range(NARM)], 1)


class Pares:
    """Todos los pares horario k con día j: la dosis sin su parte lenta (px) y el operador que quita lo lento a y (Q)."""

    def __init__(self, X, limpio):
        K, J = len(X), len(limpio)
        self.px, self.Q = np.zeros((K, J, 36)), np.zeros((K, J, 36, 36))
        self.gl = np.ones((K, J))
        for k in range(K):
            for j in range(J):
                m = np.isfinite(X[k]) & limpio[j]
                if m.sum() < NARM + 1 + GL_MIN:
                    continue
                U, s, _ = np.linalg.svd(BASE[m], full_matrices=False)
                U = U[:, s > 1e-6 * s[0]]
                q = np.eye(m.sum()) - U @ U.T
                p = q @ X[k][m]
                if p @ p < INFO_MIN:
                    continue
                self.px[k, j, m] = p
                self.Q[k, j][np.ix_(m, m)] = q
                self.gl[k, j] = m.sum() - U.shape[1] - 1
        self.I = (self.px ** 2).sum(2)

    def z(self, Y, js, ks=None):
        """A[k, j] = |px|·z y B = |px|² para los días js con las series Y[día, cuadro] (sin NaN: 0 donde no hay)."""
        ks = np.arange(len(self.px)) if ks is None else ks
        ix = np.ix_(ks, js)
        r = np.einsum("kjab,jb->kja", self.Q[ix], Y)
        gl = self.gl[ix][:, :, None]
        for _ in range(2):                          # un solo cuadro raro no manda: residuos recortados a 2,5 desviaciones
            s = np.sqrt((r ** 2).sum(2, keepdims=True) / gl)
            r = np.clip(r, -2.5 * s, 2.5 * s)
        s = np.sqrt((r ** 2).sum(2) / gl[:, :, 0])
        B = self.I[ix]
        with np.errstate(invalid="ignore", divide="ignore"):
            z = np.where(B > 0, (self.px[ix] * r).sum(2) / (s * np.sqrt(B)), 0.0)
        return np.sqrt(B) * np.clip(np.nan_to_num(z), -3, 3), B


def prueba(A, B, rng, n=499):
    """T propio (diagonal), p contra horarios de otros días, y el peor p al quitar un día. None si hay menos de 10 días útiles."""
    K = len(A)
    i = np.arange(K)
    a, b = np.diag(A), np.diag(B)
    if (b > 0).sum() < DIAS_MIN:
        return None
    P = np.argsort(rng.random((n, K)), 1)          # P[s, j]: horario que recibe el día j
    a, b = np.vstack([a, A[P, i]]), np.vstack([b, B[P, i]])
    sa, sb = a.sum(1), b.sum(1)
    T = sa / np.sqrt(np.maximum(sb, 1e-9))
    L = (sa[:, None] - a) / np.sqrt(np.maximum(sb[:, None] - b, 1e-9))
    return float(T[0]), float((T >= T[0]).mean()), float((L >= L[0]).mean(0).max())


def detecta(r):
    return r is not None and r[1] <= 0.05 and r[2] <= 0.10
