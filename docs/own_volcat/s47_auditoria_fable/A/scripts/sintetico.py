"""Objetos sintéticos para probar el seguidor y para calcular su poder (frente A, S47).

Dibuja, en la grilla del sector Chile_Central_2_km de VOLCAT, objetos con trayectoria conocida:
una bocanada que sale del cráter y viaja con un viento dado, o un objeto fijo que puede crecer o
parpadear. Los entrega en el mismo formato que la lectura real, para que pasen por el MISMO seguidor.
La posición aparente incluye el paralaje de GOES-19 (un objeto alto se ve corrido al sur).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

import numpy as np

import seguidor as S

# Georreferencia del sector, tal como la entrega la API de SSEC (leída el 28-12-2026).
COORDS_CHILE_CENTRAL = {"PROJECTION": "CE", "REF_LON": 289, "ORIGIN_LAT": -31.8007698059082,
                        "ORIGIN_LON": 278.9210815429688, "EQ_RADIUS": 206264.796875,
                        "SCALE_FACTOR": 72.80000305175781, "OFFSET_X": 0, "OFFSET_Y": 36}
MS_A_KM_MIN = 0.06


def uv(rumbo: float, rapidez: float):
    """(u, v) en m/s de un movimiento HACIA ``rumbo`` (0 = norte, 90 = este)."""
    r = math.radians(rumbo)
    return rapidez * math.sin(r), rapidez * math.cos(r)


@dataclass
class Bocanada:
    """Pasa por el cráter en ``salida_min`` y viaja con (u, v) m/s. Si ``desde_min`` es anterior a la
    salida, ya existía viento arriba (una nube que cruza, no una pluma)."""
    salida_min: float
    u: float
    v: float
    h_km: float
    radio_km: float = 3.0
    desde_min: Optional[float] = None
    hasta_min: Optional[float] = None
    corrido_norte_km: float = 0.0
    parpadeo: float = 0.0

    def estado(self, m):
        if m < (self.salida_min if self.desde_min is None else self.desde_min):
            return None
        if self.hasta_min is not None and m > self.hasta_min:
            return None
        dt = m - self.salida_min
        return (self.v * MS_A_KM_MIN * dt + self.corrido_norte_km, self.u * MS_A_KM_MIN * dt, self.radio_km)


@dataclass
class Fijo:
    norte_km: float
    este_km: float
    h_km: float
    radio_km: float = 3.0
    crece_km_min: float = 0.0
    parpadeo: float = 0.0
    desde_min: Optional[float] = None
    hasta_min: Optional[float] = None

    def estado(self, m):
        if self.desde_min is not None and m < self.desde_min:
            return None
        if self.hasta_min is not None and m > self.hasta_min:
            return None
        return (self.norte_km, self.este_km, self.radio_km + self.crece_km_min * m)


@dataclass
class Camino:
    """Objeto que está en posiciones dadas: ``puntos`` = {minuto: (norte_km, este_km)}."""
    puntos: dict
    h_km: float
    radio_km: float = 3.0
    parpadeo: float = 0.0

    def estado(self, m):
        p = self.puntos.get(m)
        return None if p is None else (p[0], p[1], self.radio_km)


@dataclass
class Anclada:
    """Pluma que sigue pegada al cráter y se alarga: la cabeza viaja con (u, v) m/s desde ``salida_min`` y
    la cola no se suelta. Con ``parpadeo``, VOLCAT pinta sólo un trozo, distinto en cada cuadro."""
    salida_min: float
    u: float
    v: float
    h_km: float
    radio_km: float = 2.5
    parpadeo: float = 0.0

    def discos(self, m, rng):
        if m < self.salida_min:
            return None
        dt = m - self.salida_min
        n, e = self.v * MS_A_KM_MIN * dt, self.u * MS_A_KM_MIN * dt
        a, b = 0.0, 1.0
        if self.parpadeo > 0:
            a, b = rng.uniform(0, self.parpadeo), rng.uniform(1 - self.parpadeo, 1)
        pasos = max(2, int(math.hypot(n, e) * (b - a)) + 1)
        return [(n * f, e * f, self.radio_km) for f in np.linspace(a, b, pasos)]


def pixeles(geo, volcan, norte_km, este_km, radio_km, h_km):
    """Filas y columnas de los píxeles cuyo centro cae en el disco, visto con paralaje."""
    dn, de = S.paralaje_km(volcan["lat"], volcan["lon"], h_km)
    lat = volcan["lat"] + (norte_km + dn) / S.KM_GRADO
    lon = volcan["lon"] + (este_km + de) / (S.KM_GRADO * math.cos(math.radians(volcan["lat"])))
    f0, c0 = geo.pixel(lat, lon)
    kx = geo.px_km * math.cos(math.radians(lat))
    ry, rx = int(radio_km / geo.px_km) + 2, int(radio_km / kx) + 2
    ff, cc = np.mgrid[round(f0) - ry:round(f0) + ry + 1, round(c0) - rx:round(c0) + rx + 1]
    dentro = np.hypot((ff - f0) * geo.px_km, (cc - c0) * kx) <= radio_km
    if not dentro.any():   # un objeto más chico que un píxel pinta el píxel donde cae
        return np.array([round(f0)]), np.array([round(c0)])
    return ff[dentro], cc[dentro]


def escena(geo, volcan, cosas, minutos, rng=None, gap_px=None):
    """Lista de (minuto, [Objeto...]) lista para `seguidor.enlazar`."""
    rng = rng or np.random.default_rng(0)
    cuadros = []
    for m in minutos:
        F, C, LO, HI = [], [], [], []
        for cosa in cosas:
            if hasattr(cosa, "discos"):       # forma hecha de varios discos (pluma anclada)
                ds = cosa.discos(m, rng)
                if ds is None:
                    continue
                fc = {(int(f), int(c)) for n, es, r in ds for f, c in zip(*pixeles(geo, volcan, n, es, r, cosa.h_km))}
                f, c = np.array(sorted(fc)).T
                lo = int(math.floor(cosa.h_km))
                F.append(f); C.append(c); LO.append(np.full(len(f), lo)); HI.append(np.full(len(f), lo + 1))
                continue
            e = cosa.estado(m)
            if e is None:
                continue
            n, es, r = e
            if cosa.parpadeo > 0:      # VOLCAT pinta sólo una parte, distinta en cada cuadro
                r2 = r * rng.uniform(1 - cosa.parpadeo, 1.0)
                ang, d = rng.uniform(0, 2 * math.pi), (r - r2) * math.sqrt(rng.uniform())
                n, es, r = n + d * math.cos(ang), es + d * math.sin(ang), r2
            f, c = pixeles(geo, volcan, n, es, r, cosa.h_km)
            lo = int(math.floor(cosa.h_km))
            F.append(f); C.append(c); LO.append(np.full(len(f), lo)); HI.append(np.full(len(f), lo + 1))
        if F:
            kw = {} if gap_px is None else {"gap_px": gap_px}
            objs = S.objetos_de_pixeles(np.concatenate(F), np.concatenate(C), np.concatenate(LO),
                                        np.concatenate(HI), geo, **kw)
        else:
            objs = []
        cuadros.append((float(m), objs))
    return cuadros
