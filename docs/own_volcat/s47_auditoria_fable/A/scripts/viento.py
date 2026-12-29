"""Viento GFS para el frente A (S47): interpolación en hora, lugar y altura. Sin red.

Lee el archivo que arma `viento_gfs.py` (u, v y altura geopotencial cada 3 h en la grilla de 0,5 grados).
Convención: u hacia el este y v hacia el norte, en m/s. "Rumbo" es HACIA dónde va el aire (0 = norte,
90 = este), que es como se mueve una pluma; no es la dirección meteorológica "desde".
"""
from __future__ import annotations

import math
from datetime import datetime

import numpy as np

HUECO_MAX_H = 3.0   # entre dos horas bajadas se interpola sólo si distan 3 h o menos: un hueco no se inventa


def rumbo_rapidez(u: float, v: float):
    """(rumbo hacia donde va, en grados; rapidez en m/s) de un vector (u, v)."""
    return math.degrees(math.atan2(u, v)) % 360.0, math.hypot(u, v)


class Viento:
    def __init__(self, horas, niveles, lats, lons, u, v, z):
        self.t = np.array([datetime.strptime(str(h), "%Y-%m-%dT%H:%M").timestamp() for h in horas])
        self.niveles = np.asarray(niveles)
        self.lats, self.lons = np.asarray(lats, float), np.asarray(lons, float)
        self.u, self.v, self.z = np.asarray(u, float), np.asarray(v, float), np.asarray(z, float)

    @classmethod
    def cargar(cls, ruta="D:/goes_notas/s47/A/viento.npz"):
        d = np.load(ruta)
        return cls(d["horas"], d["niveles"], d["lats"], d["lons"], d["u"], d["v"], d["z"])

    def _pesos(self, eje, x):
        """Índices y peso para interpolar lineal en un eje monótono (creciente o decreciente)."""
        e = eje if eje[0] < eje[-1] else eje[::-1]
        x = min(max(x, e[0]), e[-1])
        i = int(np.clip(np.searchsorted(e, x) - 1, 0, len(e) - 2))
        w = (x - e[i]) / (e[i + 1] - e[i])
        if eje[0] < eje[-1]:
            return i, i + 1, w
        n = len(eje) - 1
        return n - i, n - i - 1, w

    def _perfil(self, k, lat, lon):
        """Perfil (z en km, u, v) en un punto, en la hora k, interpolado bilineal en la grilla."""
        j0, j1, wj = self._pesos(self.lats, lat)
        i0, i1, wi = self._pesos(self.lons, lon)
        def punto(c):
            return ((1 - wj) * (1 - wi) * c[k, :, j0, i0] + (1 - wj) * wi * c[k, :, j0, i1]
                    + wj * (1 - wi) * c[k, :, j1, i0] + wj * wi * c[k, :, j1, i1])
        z = punto(self.z) / 1000.0
        o = np.argsort(z)
        return z[o], punto(self.u)[o], punto(self.v)[o]

    def en(self, lat, lon, z_km, t: datetime, capa_km: float = 1.0):
        """(u, v) en m/s a la altura ``z_km`` (s.n.m.), promedio de una capa de ``capa_km`` centrada ahí.

        None si la hora cae fuera de lo bajado o en un hueco de más de 3 h. Bajo el nivel más bajo o
        sobre el más alto se usa el del borde (no se extrapola).
        """
        ts = t.replace(tzinfo=None).timestamp() if t.tzinfo else t.timestamp()
        if ts < self.t[0] or ts > self.t[-1]:
            return None
        k1 = int(np.searchsorted(self.t, ts))
        k0 = k1 if self.t[k1] == ts else k1 - 1
        if (self.t[k1] - self.t[k0]) / 3600.0 > HUECO_MAX_H:
            return None
        w = 0.0 if k1 == k0 else (ts - self.t[k0]) / (self.t[k1] - self.t[k0])
        alturas = [z_km] if capa_km <= 0 else np.linspace(z_km - capa_km / 2, z_km + capa_km / 2, 11)
        out = []
        for k in (k0, k1):
            z, u, v = self._perfil(k, lat, lon)
            out.append((float(np.mean(np.interp(alturas, z, u))), float(np.mean(np.interp(alturas, z, v)))))
        return ((1 - w) * out[0][0] + w * out[1][0], (1 - w) * out[0][1] + w * out[1][1])
