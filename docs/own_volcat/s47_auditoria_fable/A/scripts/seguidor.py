# ════════════════════════════════════════════════════════════════════
# FICHA SDA · seguidor.py · INVESTIGACIÓN (S47, frente A). NO está desplegado ni lo usa el panel
# Objetivo      : decir si un objeto que VOLCAT dibuja cerca de un volcán salió del cráter y viaja con el viento
# Lógica        : objetos por cuadro → pistas entre cuadros → tramos de 30 min → movimiento, origen y viento
# Modelo/método : determinístico (componentes conexas, vecino más cercano, mínimos cuadrados), sin ML
# Datos entrada : PNG Ash_Height de VOLCAT (SSEC/CIMSS, público) y viento GFS (NOAA, público); SIN datos personales
# Variables     : las constantes de abajo, todas nuestras y congeladas en A/REGLA.md antes de abrir la prueba
# Limitaciones  : la detección es de VOLCAT, no nuestra; píxel de 2 km; un objeto quieto no se puede juzgar
# Ficha completa: docs/own_volcat/s47_auditoria_fable/A/REGLA.md
# ════════════════════════════════════════════════════════════════════
"""Seguidor de objetos VOLCAT y regla "salió del cráter y viaja con el viento". Todo PURO, sin red ni disco.

El fenómeno. Una bocanada de ceniza sale del cráter y el viento de su altura se la lleva: en cuadros
sucesivos se la ve cada vez más lejos, siempre en la misma dirección y con la rapidez del aire. Una
nube que nace sobre la cordillera crece en su sitio; una que viene de otra parte cruza, pero su
recorrido hacia atrás no termina en el cráter. Este módulo mide eso y nada más.

Pasos:
1. `objetos_de_pixeles`: los píxeles con color de un cuadro se agrupan en objetos.
2. `enlazar`: cada objeto se une con el más cercano del cuadro anterior → pistas.
3. `tramos_de_pistas`: cada pista se mira en ventanas de 30 min; una recta por mínimos cuadrados da
   rumbo y rapidez. Si no avanza al menos 6 km de manera pareja, el tramo queda SIN MOVIMIENTO.
4. `evaluar_tramo`: el tramo que se mueve se compara con el cráter (hacia atrás) y con el viento.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

R_TIERRA_KM = 6371.0                       # radio medio (IUGG), igual que volcat_deteccion
KM_GRADO = math.pi / 180.0 * R_TIERRA_KM
LON_SATELITE = -75.2                       # GOES-19 (GOES-East)
ALTURA_SATELITE_KM = 35786.0

# ── Constantes de la regla (nuestras; el porqué de cada una está en A/REGLA.md) ──────────────
GAP_PX = 1                 # píxeles de hueco que se unen dentro de un objeto (radio de dilatación)
AREA_EXTENSO_KM2 = 2000.0  # más grande que esto es un sistema, no una pluma (igual que producción)
V_PUERTA_KM_MIN = 1.5      # enlace: el centroide no puede correr más de 25 m/s entre cuadros
SALTO_MAX_MIN = 20.0       # enlace: se tolera un cuadro perdido
VENTANA_MIN = 30.0         # largo del tramo
CUADROS_MIN = 4            # cuadros del tramo: los cuatro seguidos, sin hueco (con tres no se distingue un salto)
AVANCE_MIN_KM = 6.0        # avance mínimo en el tramo para decir que se mueve (unos 3 píxeles)
PAREJO_MAX = 0.25          # dispersión respecto de la recta, como fracción del avance
PASO_MAX_VECES = 2.0       # ningún paso de 10 min puede ir a más del doble de la rapidez media del tramo
ZONA_KM = 40.0             # sólo tramos cuyo centro queda a esta distancia o menos del cráter
R_CRATER_KM = 10.0         # el recorrido hacia atrás tiene que pasar a esta distancia o menos del cráter
TOL_RUMBO_GRADOS = 45.0    # diferencia máxima entre el rumbo del objeto y el del viento
RAZON_RAPIDEZ = (0.4, 2.0)  # rapidez del objeto dividida por la del viento (0,5 es una pluma anclada que se alarga)
SOBRE_CRATER_KM = 0.5      # la altura de trabajo no baja de la cota del cráter más esto
CAPA_VIENTO_KM = 1.0       # espesor de la capa de viento, centrada en la altura de trabajo


# ── Geometría ────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Georef:
    """Grilla CE (lineal en grados) de un sector VOLCAT."""
    olat: float
    olon: float
    dp: float      # grados por píxel
    ox: float
    oy: float

    @classmethod
    def de_coords(cls, c: dict) -> "Georef":
        if str(c.get("PROJECTION", "")).upper() != "CE":
            raise ValueError("este seguidor sólo conoce la grilla CE")
        olon = float(c["ORIGIN_LON"])
        return cls(float(c["ORIGIN_LAT"]), olon - 360.0 if olon > 180 else olon,
                   math.degrees(float(c["SCALE_FACTOR"]) / float(c["EQ_RADIUS"])),
                   float(c.get("OFFSET_X", 0)), float(c.get("OFFSET_Y", 0)))

    def pixel(self, lat, lon):
        return self.oy + (self.olat - lat) / self.dp, self.ox + (lon - self.olon) / self.dp

    def latlon(self, fila, col):
        return self.olat - (fila - self.oy) * self.dp, self.olon + (col - self.ox) * self.dp

    @property
    def px_km(self) -> float:
        return self.dp * KM_GRADO


def _xyz(lat, lon, r):
    la, lo = math.radians(lat), math.radians(lon)
    return np.array([r * math.cos(la) * math.cos(lo), r * math.cos(la) * math.sin(lo), r * math.sin(la)])


def paralaje_km(lat: float, lon: float, h_km: float):
    """(norte, este) en km: cuánto se ve corrido un objeto a ``h_km`` de altura respecto de su vertical.

    El satélite mira en diagonal: la visual que pasa por el objeto toca el suelo más lejos del satélite.
    Tierra esférica; el error frente al elipsoide es de decenas de metros, nada contra un píxel de 2 km.
    """
    if h_km <= 0:
        return (0.0, 0.0)
    sat = _xyz(0.0, LON_SATELITE, R_TIERRA_KM + ALTURA_SATELITE_KM)
    p = _xyz(lat, lon, R_TIERRA_KM + h_km)
    d = p - sat
    a, b, c = d @ d, 2 * sat @ d, sat @ sat - R_TIERRA_KM ** 2
    s = (-b - math.sqrt(b * b - 4 * a * c)) / (2 * a)     # primer cruce con la esfera, más allá del objeto
    q = sat + s * d
    qlat = math.degrees(math.asin(q[2] / R_TIERRA_KM))
    qlon = math.degrees(math.atan2(q[1], q[0]))
    return ((qlat - lat) * KM_GRADO, (qlon - lon) * KM_GRADO * math.cos(math.radians(lat)))


# ── Objetos de un cuadro ─────────────────────────────────────────────────────

@dataclass
class Objeto:
    n: int               # píxeles
    lat: float           # centroide APARENTE (sin corregir paralaje)
    lon: float
    area_km2: float
    h_km: float          # mediana del centro del bloque de altura de sus píxeles
    lats: np.ndarray = field(repr=False, default=None)   # sus píxeles, para medir la distancia al cráter
    lons: np.ndarray = field(repr=False, default=None)

    @property
    def extenso(self) -> bool:
        return self.area_km2 > AREA_EXTENSO_KM2


def objetos_de_pixeles(fila, col, lo, hi, geo: Georef, gap_px: int = GAP_PX) -> list:
    """Objetos de un cuadro: componentes conexas (8 vecinos) de los píxeles con color, uniendo antes
    los pedazos separados por huecos de hasta ``gap_px`` píxeles de radio (la máscara de VOLCAT sale rota)."""
    from scipy import ndimage
    fila, col = np.asarray(fila, int), np.asarray(col, int)
    if len(fila) == 0:
        return []
    m = gap_px + 1
    f0, c0 = fila.min() - m, col.min() - m
    masc = np.zeros((fila.max() - f0 + m + 1, col.max() - c0 + m + 1), bool)
    masc[fila - f0, col - c0] = True
    dil = masc
    if gap_px > 0:
        yy, xx = np.mgrid[-gap_px:gap_px + 1, -gap_px:gap_px + 1]
        dil = ndimage.binary_dilation(masc, structure=(yy ** 2 + xx ** 2 <= gap_px ** 2))
    lab, _ = ndimage.label(dil, structure=np.ones((3, 3), int))
    ids = lab[fila - f0, col - c0]
    medio = (np.asarray(lo, float) + np.asarray(hi, float)) / 2.0
    out = []
    for k in np.unique(ids):
        s = ids == k
        lats, lons = geo.latlon(fila[s].astype(float), col[s].astype(float))
        lat = float(lats.mean())
        out.append(Objeto(n=int(s.sum()), lat=lat, lon=float(lons.mean()),
                          area_km2=float(s.sum()) * geo.px_km ** 2 * math.cos(math.radians(lat)),
                          h_km=float(np.median(medio[s])), lats=lats, lons=lons))
    return out


def _km(lat, lon, lat0, lon0):
    """(norte, este) en km de (lat, lon) respecto de (lat0, lon0), en el plano local."""
    return ((np.asarray(lat) - lat0) * KM_GRADO,
            (np.asarray(lon) - lon0) * KM_GRADO * math.cos(math.radians(lat0)))


# ── Enlace entre cuadros ─────────────────────────────────────────────────────

def enlazar(cuadros, v_puerta: float = V_PUERTA_KM_MIN, salto_max: float = SALTO_MAX_MIN) -> list:
    """Pistas: listas de (minuto, Objeto) del mismo objeto en cuadros sucesivos.

    ``cuadros``: lista de (minuto, [Objeto...]) en orden. Cada objeto nuevo se une a la pista viva cuyo
    último centroide esté más cerca, si la distancia no supera ``v_puerta`` por los minutos pasados.
    Se asigna de menor a mayor distancia y uno a uno: un objeto no continúa dos pistas. Una pista muere
    si pasa más de ``salto_max`` sin objeto.
    """
    pistas, vivas = [], []
    for minuto, objs in cuadros:
        vivas = [p for p in vivas if minuto - p[-1][0] <= salto_max + 1e-6]
        pares = []
        for i, p in enumerate(vivas):
            t0, a = p[-1]
            for j, b in enumerate(objs):
                dn, de = _km(b.lat, b.lon, a.lat, a.lon)
                d = float(math.hypot(dn, de))
                if d <= v_puerta * (minuto - t0) + 1e-6:
                    pares.append((d, i, j))
        usados_p, usados_o = set(), set()
        for d, i, j in sorted(pares):
            if i in usados_p or j in usados_o:
                continue
            vivas[i].append((minuto, objs[j]))
            usados_p.add(i); usados_o.add(j)
        for j, b in enumerate(objs):
            if j not in usados_o:
                p = [(minuto, b)]
                pistas.append(p); vivas.append(p)
    return pistas


# ── Tramos y regla ───────────────────────────────────────────────────────────

def tramos_de_pistas(pistas, lat_v: float, lon_v: float, elev_km: float) -> list:
    """Tramos de 30 min de cada pista, medidos respecto del cráter (lat_v, lon_v, cota ``elev_km``).

    Cada tramo es un dict con lo que la regla necesita y que NO depende del viento: si se mueve, hacia
    dónde, cuán rápido, a qué hora habría estado en el cráter y a qué distancia pasó. Sólo se devuelven
    los tramos cuyo centro queda a ``ZONA_KM`` o menos del cráter.
    """
    out = []
    for ip, pista in enumerate(pistas):
        t = np.array([m for m, _ in pista])
        # Altura de trabajo: la que da VOLCAT, pero nunca bajo el cráter (en el sector de 2 km VOLCAT
        # confunde los bloques bajos, y una pluma no viaja por debajo de su boca).
        h_obj = np.array([o.h_km for _, o in pista])
        cen, dmin = [], []      # centroide APARENTE de cada cuadro, y distancia corregida del píxel más cercano
        for (_, o), h in zip(pista, h_obj):
            pn, pe = paralaje_km(lat_v, lon_v, max(h, elev_km + SOBRE_CRATER_KM))
            n, e = _km(o.lat, o.lon, lat_v, lon_v)
            cen.append((float(n), float(e)))
            pn_, pe_ = _km(o.lats, o.lons, lat_v, lon_v)
            dmin.append(float(np.hypot(pn_ - pn, pe_ - pe).min()))
        cen, dmin = np.array(cen), np.array(dmin)
        for a in range(len(pista)):
            b = int(np.searchsorted(t, t[a] + VENTANA_MIN + 1e-6)) - 1
            if abs(t[b] - t[a] - VENTANA_MIN) > 1e-6 or b - a + 1 < CUADROS_MIN:
                continue
            # Los cuatro cuadros se corrigen con UNA altura, la del tramo: si VOLCAT cambia de bloque de
            # altura entre cuadros, corregir cada uno con la suya movería el objeto sin que se haya movido.
            hw = max(float(np.median(h_obj[a:b + 1])), elev_km + SOBRE_CRATER_KM)
            tt, pp = t[a:b + 1], cen[a:b + 1] - np.array(paralaje_km(lat_v, lon_v, hw))
            tm, pm = tt.mean(), pp.mean(0)
            if math.hypot(*pm) > ZONA_KM:
                continue
            vel = ((tt - tm)[:, None] * (pp - pm)).sum(0) / ((tt - tm) ** 2).sum()   # km/min (norte, este)
            rap = float(math.hypot(*vel))
            avance = rap * VENTANA_MIN
            res = pp - (pm + (tt - tm)[:, None] * vel)
            rms = float(np.sqrt((res ** 2).sum(1).mean()))
            # Avance de cada paso a lo largo del rumbo, en km. Un salto único (la máscara de VOLCAT pierde
            # un pedazo y el centroide brinca) da un paso enorme y los demás nulos: no es viajar.
            pasos = (np.diff(pp, axis=0) @ vel) / rap if rap > 0 else np.zeros(len(tt) - 1)
            paso_vel = pasos / np.diff(tt)
            tr = {"pista": ip, "t_ini": float(tt[0]), "t_fin": float(tt[-1]), "t_med": float(tm),
                  "n_cuadros": int(b - a + 1), "norte_km": float(pm[0]), "este_km": float(pm[1]),
                  "vel_norte": float(vel[0]), "vel_este": float(vel[1]), "avance_km": avance,
                  "rms_km": rms, "h_trabajo_km": hw, "h_volcat_km": float(np.median(h_obj[a:b + 1])),
                  "n_px": int(np.median([o.n for _, o in pista[a:b + 1]])),
                  "rumbo": math.degrees(math.atan2(vel[1], vel[0])) % 360.0,
                  "rapidez_ms": rap * 1000.0 / 60.0}
            if any(o.extenso for _, o in pista[a:b + 1]):
                tr.update(evaluable=False, motivo="extenso")
            elif (avance < AVANCE_MIN_KM or rms > PAREJO_MAX * avance
                  or paso_vel.max() > PASO_MAX_VECES * rap + 1e-9):
                tr.update(evaluable=False, motivo="sin_movimiento")
            else:
                # Hacia atrás por la recta: hora y distancia del paso más cercano al cráter.
                t0 = tm - float(pm @ vel) / rap ** 2
                paso = float(math.hypot(*(pm - vel * (pm @ vel) / rap ** 2)))
                antes = t < t0 - 10.0 - 1e-6
                tr.update(evaluable=True, motivo=None, salida_min=float(t0), paso_crater_km=paso,
                          # se aleja: en su primer cuadro ya pasó, o le faltan a lo más R_CRATER_KM
                          se_aleja=bool(rap * (tt[0] - t0) >= -R_CRATER_KM),
                          # antes de la hora de salida, o no existía, o estaba pegado al cráter
                          anclado_antes=bool((dmin[antes] <= R_CRATER_KM).all()))
                tr["sale_del_crater"] = bool(paso <= R_CRATER_KM and tr["se_aleja"] and tr["anclado_antes"])
            out.append(tr)
    return out


def va_con_el_viento(tramo: dict, viento_uv) -> bool:
    """¿El rumbo y la rapidez del tramo calzan con el viento (u, v) en m/s? None como viento: no."""
    if viento_uv is None:
        return False
    u, v = viento_uv
    w = math.hypot(u, v)
    if w <= 0:
        return False
    rumbo_w = math.degrees(math.atan2(u, v)) % 360.0
    dif = abs((tramo["rumbo"] - rumbo_w + 180.0) % 360.0 - 180.0)
    razon = tramo["rapidez_ms"] / w
    return dif <= TOL_RUMBO_GRADOS and RAZON_RAPIDEZ[0] <= razon <= RAZON_RAPIDEZ[1]


def evaluar_tramo(tramo: dict, viento_uv) -> dict:
    """Resultado de la regla en un tramo, con el viento (u, v) m/s de su altura. Copia el tramo y agrega
    ``cumple`` y ``motivo``: ``sin_movimiento`` o ``extenso`` (no evaluable), ``no_sale_del_crater``,
    ``no_va_con_el_viento`` o ``cumple``."""
    r = dict(tramo)
    if not tramo["evaluable"]:
        r["cumple"] = False
        return r
    if not tramo["sale_del_crater"]:
        r.update(cumple=False, motivo="no_sale_del_crater")
    elif not va_con_el_viento(tramo, viento_uv):
        r.update(cumple=False, motivo="no_va_con_el_viento")
    else:
        r.update(cumple=True, motivo="cumple")
    return r


def resumen_del_dia(evaluados: list) -> dict:
    """Estadístico del día para un volcán: es evaluable si tiene algún tramo que se mueve, y cumple si
    alguno de esos tramos sale del cráter y va con el viento."""
    ne = sum(1 for r in evaluados if r["evaluable"])
    nc = sum(1 for r in evaluados if r["evaluable"] and r["cumple"])
    return {"evaluable": ne > 0, "cumple": nc > 0, "n_evaluables": ne, "n_cumplen": nc}
