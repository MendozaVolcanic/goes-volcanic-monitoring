r"""S42a §2 y §3: contornos, contraste a 1,6 µm, plantillas y estadístico T. No lee GOES por sí solo: recibe reflectancias.
Por qué así: cada día es su propio fondo (recta entre los cuadros de antes y de después), con lo que nieve, relieve y
estación se restan solos; y cada día aporta un puntaje con tope, para que ninguno decida.
Geometría y modelo solar: s21b_comun sin cambios. Límite: la paralaje propia de Sentinel-2 y Landsat no se corrige.
"""
import json
import os
import sys
from datetime import datetime, timedelta

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(AQUI, "..", "resultados")
OV = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, os.path.join(OV, "s21b_reflejadas", "scripts"))
import s21b_comun as C  # noqa: E402

L1B = r"D:\goes_notas\s42\a\l1b_c05"
LATLON = r"D:\goes_notas\local_f3a7d295\cache_rescatada\reproducir_volcat\latlon.npz"
DEMV = r"D:\goes_cache\etapa3_chillan\dem_ventana.npz"
FINO = [r"D:\goes_notas\s20b", r"D:\goes_notas\s21\a1", r"D:\goes_notas\s21\a2"]
DECIDEN = ["2026-10-14", "2026-10-16", "2026-10-18", "2026-10-24", "2026-10-29", "2026-10-31", "2026-11-10"]
FUENTE = np.array([-0.25, -0.50])          # puntos calientes, km E y N del punto de referencia (S41)
VMAX, H0, H1 = 12.0, 3500.0, 4800.0        # m/s; m sobre el elipsoide
RHO_NUBE, FRAC_NUBE, R_NUBE = 0.30, 0.10, 12.0
D_MIN, D_MAX, COTA_MIN, TOPE = 4.0, 15.0, 1500.0, 3.0
LADO = 6.0                                 # km: medio lado del recorte de la grilla de 30 m donde se dibuja la elipse
PASADAS = json.load(open(os.path.join(OV, "s41_dosis_pasadas", "resultados", "contornos_2026-12-24.json"), encoding="utf-8"))["pasadas"]
INF = json.load(open(os.path.join(OV, "s41_dosis_pasadas", "resultados", "contornos_2026-12-24.json"), encoding="utf-8"))["informativas"]
XK, YK = (C._GX - C._CX) / 1000, (C._GY - C._CY) / 1000


def geo():
    """Banda C05 en la ventana, desde los ángulos guardados en cualquier cuadro bajado (la grilla del ABI es fija)."""
    p = sorted(f for f in os.listdir(L1B) if f.endswith("0.npz") and "tmp" not in f)[0]
    z = np.load(os.path.join(L1B, p))
    return C.Banda("C05", z["x"], z["y"])


def rho(dt, g):
    p = os.path.join(L1B, f"{dt:%Y%m%d_%H%M}.npz")
    if not os.path.exists(p):
        return np.full(g.shape, np.nan)
    z = np.load(p)
    tf = C.hora_fila(z["tb"], g)
    d0 = tf[0].replace(hour=0, minute=0, second=0, microsecond=0)
    h = np.array([(t - d0).total_seconds() / 3600 for t in tf])[:, None]
    return z["kappa0"] * z["rad"].astype(float) / np.cos(np.radians(C.sol(tf[0], g.lat, g.lon, h)[0]))


def elipse(e, crece=0.0):
    cx, cy, a, b, gi = e
    t = np.radians(gi)
    u, v = (XK - cx) * np.cos(t) + (YK - cy) * np.sin(t), -(XK - cx) * np.sin(t) + (YK - cy) * np.cos(t)
    return (u / (a + crece)) ** 2 + (v / (b + crece)) ** 2 <= 1


def contraste(d):
    """a por elipse (§3.3): mediana de ρ a 1,6 µm dentro menos mediana en el anillo de 0,15 a 0,45 km, en la imagen fina."""
    p = PASADAS[d] if d in PASADAS else INF[d]
    f = next(os.path.join(c, p["id"] + ".npz") for c in FINO if os.path.exists(os.path.join(c, p["id"] + ".npz")))
    s = np.load(f)["swir16"].astype(float)
    todas = np.any([elipse(e, 0.15) for e in p["elipses"]], 0)
    out = []
    for e in p["elipses"]:
        m, an = elipse(e), elipse(e, 0.45) & ~todas
        out.append((float(np.nanmedian(s[m])), float(np.nanmedian(s[an]))))
    return out


def minutos(d, cuadro):
    """Minutos entre la imagen fina (+30 s, el minuto viene truncado) y el barrido de GOES sobre Chillán."""
    h = datetime.strptime(PASADAS[d]["hora"], "%H:%M") + timedelta(seconds=30)
    return ((datetime.strptime(cuadro, "%H:%M") + timedelta(seconds=519)) - h).total_seconds() / 60


def slots(d):
    """Los dos cuadros de la prueba y los cuatro de fondo, en minutos desde las 00:00 UTC."""
    h, m = map(int, PASADAS[d]["hora"].split(":"))
    t1 = (h * 60 + m) // 10 * 10 - 10
    return [t1, t1 + 10], [t1 - 30, t1 - 20, t1 + 30, t1 + 40]


class Emision:
    """Contornos de un día en coordenadas geográficas, para ponerlos a cualquier altura y corrimiento en la grilla de C05."""

    def __init__(self, d, a, g):
        self.g, self.els = g, []
        for e, ai in zip(PASADAS[d]["elipses"], a):
            if ai <= 0:
                continue
            m = elipse(e)
            c = np.array(e[:2]) - FUENTE
            self.els.append((XK[m], YK[m], ai, c, float(np.hypot(*c))))

    def pinta(self, dtmin, v, h, existe=False):
        """Σ a·f en C05 tras dtmin minutos con rapidez radial v (m/s) y altura h (m). existe: aplica la regla de §4."""
        out, fr = np.zeros(self.g.shape), np.zeros(self.g.shape)
        for x, y, a, c, r in self.els:
            km = v * dtmin * 0.06
            if existe and r > 0.5 and km < -r:
                continue
            km = max(km, -r)
            dx, dy = (c / r * km) if r > 0 else (0.0, 0.0)
            lat, lon = LATE + (y + dy) * NLAT + (x + dx) * ELAT, LONE + (x + dx) * ELON + (y + dy) * NLON
            fi, co, ok = self.g.indices(lat, lon, h)
            z = np.zeros(self.g.shape)
            np.add.at(z, (fi[ok], co[ok]), C.CELDA_KM2)
            out += a * z / self.g.area
            fr += z / self.g.area
        return out, fr


# paso lineal de km UTM a grados alrededor del cráter (error bajo 5 m a 10 km, contra 1.000 m del píxel)
_i = C.Transformer.from_crs("EPSG:32719", 4326, always_xy=True).transform
LONE, LATE = _i(C._CX, C._CY)
_e, _n = _i(C._CX + 5000, C._CY), _i(C._CX, C._CY + 5000)
ELON, ELAT, NLON, NLAT = (_e[0] - LONE) / 5, (_e[1] - LATE) / 5, (_n[0] - LONE) / 5, (_n[1] - LATE) / 5


def plantilla(em, d, n=200, sem=42):
    """w = Σ a·f̄ y f̄ para los dos cuadros de la prueba: arreglos [2, fila, columna]."""
    rng = np.random.default_rng(sem)
    s1, _ = slots(d)
    W, F = np.zeros((2,) + em.g.shape), np.zeros((2,) + em.g.shape)
    for _ in range(n):
        v, h = rng.uniform(0, VMAX), rng.uniform(H0, H1)
        for j, s in enumerate(s1):
            w, f = em.pinta(minutos(d, f"{s // 60:02d}:{s % 60:02d}"), v, h)
            W[j] += w / n
            F[j] += f / n
    return W, F


def corrimientos(W, g):
    """Lugares de comparación (§3.4): corrimientos enteros a 4 a 15 km, centro sobre 1.500 m, con la plantilla dentro de la ventana."""
    e, n = g.km_desde(*C.CRATER)
    q = W.sum(0)
    r, c = np.nonzero(q > 1e-6)
    r0, c0 = int(round((r * q[r, c]).sum() / q[r, c].sum())), int(round((c * q[r, c]).sum() / q[r, c].sum()))
    z = np.load(LATLON)
    dem = np.load(DEMV)["zdem"]
    la, lo = z["lat"].ravel(), z["lon"].ravel()
    out = []
    for dr in range(-r.min(), g.shape[0] - r.max()):
        for dc in range(-c.min(), g.shape[1] - c.max()):
            p = (r0 + dr, c0 + dc)
            km = np.hypot(e[p] - e[r0, c0], n[p] - n[r0, c0])
            if D_MIN <= km <= D_MAX:
                k = np.argmin((la - g.lat[p]) ** 2 + ((lo - g.lon[p]) * 0.8) ** 2)
                if dem.ravel()[k] >= COTA_MIN:
                    out.append((dr, dc))
    return np.array(out)


class Plantilla:
    def __init__(self, d, W, F, g):
        self.d, self.W, self.F = d, W, F
        j, r, c = np.nonzero(W > 1e-6 * W.max())
        self.j, self.r, self.c, self.w = j, r, c, W[j, r, c]
        self.corr = corrimientos(W, g)
        e, n = g.km_desde(*C.CRATER)
        m = (F.max(0) >= 0.02)
        g8 = m.copy()
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                g8 |= np.roll(np.roll(m, a, 0), b, 1)
        self.entorno = (np.hypot(e, n) <= R_NUBE) & ~g8

    def M(self, D):
        """M en su lugar y en cada lugar de comparación. D[2, fila, columna]."""
        def uno(dr, dc):
            x = D[self.j, self.r + dr, self.c + dc]
            ok = np.isfinite(x)
            s = (self.w[ok] ** 2).sum()
            return (self.w[ok] * x[ok]).sum() / s if s > 0 else np.nan
        return uno(0, 0), np.array([uno(*q) for q in self.corr])

    def Z(self, D):
        m, o = self.M(D)
        me = np.nanmedian(o)
        return float(np.clip((m - me) / (1.4826 * np.nanmedian(np.abs(o - me))), -TOPE, TOPE)), float(m)


def limpio(R, pl):
    x = R[pl.entorno]
    return np.isfinite(x).mean() >= 0.5 and np.nanmean(x[np.isfinite(x)] > RHO_NUBE) <= FRAC_NUBE


def usa_fondo(R1, R0, pl):
    """§3 regla de nubes: qué cuadros de fondo sirven, o None si el día no es evaluable."""
    if not all(limpio(r, pl) for r in R1):
        return None
    u = np.array([limpio(r, pl) for r in R0])
    return u if u[:2].any() and u[2:].any() else None


def residuo(R1, R0, u):
    """D: los dos cuadros de la prueba menos la recta por píxel ajustada a los cuadros de fondo útiles."""
    t0 = np.array([-30.0, -20.0, 30.0, 40.0])[u]
    y = np.asarray(R0)[u]
    tm = t0.mean()
    b = ((t0 - tm)[:, None, None] * (y - y.mean(0))).sum(0) / ((t0 - tm) ** 2).sum()
    return np.array([R1[j] - (y.mean(0) + b * (t - tm)) for j, t in enumerate((0.0, 10.0))])
