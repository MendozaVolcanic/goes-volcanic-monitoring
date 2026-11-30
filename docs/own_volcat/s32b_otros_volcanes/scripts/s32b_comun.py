r"""S32b: constantes y utilidades compartidas.

Volcanes: coordenadas y cota de la ficha del Global Volcanism Program (volcano.si.edu,
leídas el 29-11-2026). Sectores VOLCAT: los que tenían cuadros GOES-19 en la API de SSEC
el 29-11-2026 (s32b_cosechar_volcat.py). Para Santa María, GVP y el VAAC dan la cumbre;
el domo activo (Santiaguito) está en su flanco y cae dentro del disco de anclaje de 10 km.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

NOTAS = Path(r"D:\goes_notas\s32\s32b")
VOLCAT = NOTAS / "volcat"
L1B = NOTAS / "l1b"

# clave: (nombre, número GVP, lat, lon, cota m, sector VOLCAT)
VOLCANES = {
    "sabancaya": ("Sabancaya", 354006, -15.787, -71.857, 5960, "Sabancaya_250_m"),
    "reventador": ("Reventador", 352010, -0.077, -77.656, 3562, "Reventador_250_m"),
    "sangay": ("Sangay", 352090, -2.005, -78.341, 5286, "Ecuador_750_m"),
    "purace": ("Puracé", 351060, 2.3095, -76.3948, 4650, "Purace_500_m"),
    "fuego": ("Fuego", 342090, 14.4748, -90.8806, 3799, "Fuego_250_m"),
    "santamaria": ("Santa María (Santiaguito)", 342030, 14.757, -91.552, 3745, "Santa_Maria_250_m"),
    "popocatepetl": ("Popocatépetl", 341090, 19.023, -98.622, 5393, "Popocatepetl_250_m"),
}

# --- Grilla fija de ABI, disco completo 2 km (GOES-R PUG vol. 3, §4.2.8) ---------------
# Valores leídos del NetCDF L1b de GOES-19 (C14, 16-11-2026 15:00, goes_imager_projection):
# longitude_of_projection_origin = -75,0 (no la posición nominal -75,2), altura 35.786.023 m,
# paso 56 µrad, x0 = -0,151844 rad, y0 = +0,151844 rad (centros de píxel, 5424 x 5424).
H_SAT = 35786023.0 + 6378137.0
R_EQ = 6378137.0
R_POL = 6356752.31414
LON0 = -75.0
PASO = 56e-6
X0 = -0.151844
Y0 = 0.151844


def latlon_a_xy(lat, lon):
    """Ángulos de barrido (x, y) en radianes del punto (lat, lon). Fórmula del PUG."""
    lat = np.radians(np.asarray(lat, float))
    lon = np.radians(np.asarray(lon, float))
    e2 = 1 - (R_POL / R_EQ) ** 2
    phic = np.arctan((R_POL / R_EQ) ** 2 * np.tan(lat))
    rc = R_POL / np.sqrt(1 - e2 * np.cos(phic) ** 2)
    sx = H_SAT - rc * np.cos(phic) * np.cos(lon - math.radians(LON0))
    sy = -rc * np.cos(phic) * np.sin(lon - math.radians(LON0))
    sz = rc * np.sin(phic)
    y = np.arctan(sz / sx)
    x = np.arcsin(-sy / np.sqrt(sx ** 2 + sy ** 2 + sz ** 2))
    return x, y


def latlon_a_pix(lat, lon):
    """(fila, columna) flotantes en el disco completo de 2 km."""
    x, y = latlon_a_xy(lat, lon)
    return (Y0 - y) / PASO, (x - X0) / PASO


def xy_a_latlon(x, y):
    """Inversa del PUG: (lat, lon) en grados de los ángulos de barrido. NaN fuera del disco."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    a = np.sin(x) ** 2 + np.cos(x) ** 2 * (np.cos(y) ** 2 + (R_EQ / R_POL) ** 2 * np.sin(y) ** 2)
    b = -2 * H_SAT * np.cos(x) * np.cos(y)
    c = H_SAT ** 2 - R_EQ ** 2
    disc = b ** 2 - 4 * a * c
    with np.errstate(invalid="ignore"):
        rs = (-b - np.sqrt(disc)) / (2 * a)
    sx = rs * np.cos(x) * np.cos(y)
    sy = -rs * np.sin(x)
    sz = rs * np.cos(x) * np.sin(y)
    lat = np.degrees(np.arctan((R_EQ / R_POL) ** 2 * sz / np.sqrt((H_SAT - sx) ** 2 + sy ** 2)))
    lon = LON0 - np.degrees(np.arctan(sy / (H_SAT - sx)))
    lat[disc < 0] = np.nan
    lon[disc < 0] = np.nan
    return lat, lon


def ventana(lat, lon, medio=40):
    """Ventana de (2·medio) píxeles centrada en el volcán: dict y0, y1, x0, x1."""
    f, c = latlon_a_pix(lat, lon)
    f, c = int(round(float(f))), int(round(float(c)))
    return dict(y0=f - medio, y1=f + medio, x0=c - medio, x1=c + medio)


def hav_km(lat, lon, la0, lo0):
    p1, p2 = np.radians(la0), np.radians(lat)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon - lo0) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))


def bt_de_rad(rad, co):
    fk1, fk2, bc1, bc2 = co
    with np.errstate(invalid="ignore", divide="ignore"):
        return (fk2 / np.log(fk1 / rad + 1) - bc1) / bc2
