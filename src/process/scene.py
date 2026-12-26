# ════════════════════════════════════════════════════════════════════
# FICHA SDA · scene.py  ·  SDA: Monitoreo Volcánico GOES-19 · ID: SDA-GOES-01
# Objetivo      : adquirir UNA escena de ceniza (bandas + máscara + contexto) para los 3 retrievals de altura
# Lógica        : baja las bandas IR del MISMO scan, recorta al entorno del volcán y marca dónde hay firma de ceniza
# Modelo/método : reglas determinísticas: ventana geos + guard de mismo-scan + máscara BTD split-window
# Datos entrada : ABI-L1b C11/C14/C15 (GOES-19) + perfil GFS (Open-Meteo) — SIN datos personales
# Variables     : bandas requeridas, radio del encuadre, umbral SO₂ de contexto
# Limitaciones  : si S3 tiene un hueco y las bandas caen en scans distintos NO se reporta (mejor nada que misregistro);
#                 tampoco si el perfil T(z) está a más de MAX_PROFILE_AGE_H del scan (sería el de otro momento)
# Refs/datos    : guard de mismo-scan (review jun-2026); unificación de los 3 preámbulos (audit ago-2026, ola 2);
#                 guard de edad del perfil + perfil inyectable para eventos viejos (nov-2026)
# Ficha completa: docs/FICHA_SDA_GOES.md
# ════════════════════════════════════════════════════════════════════
"""Adquisición común de la **escena de ceniza** para los retrievals de altura.

Por qué existe (el "por qué" antes que el "cómo"): los tres métodos propios de
altura de tope —BT-matching (Fase 3a), Wen-Rose (Fase 3b) y el cruce con ACHA
(Fase 0)— parten **exactamente del mismo dato**: las bandas IR del mismo scan,
recortadas al entorno del volcán, con la máscara de ceniza (BTD split-window,
``detect_ash_basic``) y el contexto de SO₂. Lo que cambia entre ellos es la *física posterior*, no la
adquisición.

Hasta el audit ago-2026 ese preámbulo estaba escrito **tres veces**. Eso no es
solo repetición: los **guards de honestidad** viven ahí (mismo-scan, bbox fuera
del disco, banda faltante). Un fix a un guard había que aplicarlo tres veces o
quedaba inconsistente — ya pasó con el guard de mismo-scan en jun-2026, que
nació en ACHA y hubo que replicar a mano en los otros dos. Con la escena
unificada el guard vive en UN lugar y se testea una sola vez.

Uso::

    scene = acquire_ash_scene(dt, "Lascar", radius_deg=0.75, source=SOURCE)
    if isinstance(scene, dict):      # error → dict listo para devolver
        return scene
    bt14 = scene.bts[14]             # numpy 2D, ya recortado

El caso de ACHA es distinto: la ventana la fija el gránulo L2 (grilla idéntica),
así que se pasa ``window=``/``ref_dt=``/``latlon=`` y la escena no baja la banda
ancla para derivarla.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional, Sequence, Union

import numpy as np

logger = logging.getLogger(__name__)

# Bandas IR de la escena: C14 (11.2 µm, ventana) y C15 (12.3 µm) arman la máscara
# de ceniza; C11 (8.4 µm) da el contexto SO₂ y los β de Wen-Rose (ya no entra en
# la máscara, dic-2026). Las tres son 2 km nativas → misma grilla que ACHA2KMF.
ASH_BANDS = (11, 14, 15)
ANCHOR_BAND = 14           # de su grilla salen la ventana geos y la georef

# Umbral del indicador SO₂ (BT 8.4 − BT 11.2). Fallback si src.config no carga.
_SO2_THR_FALLBACK = -3.0

# QUÉ: distancia máxima entre la hora del perfil T(z) y el scan para usarlo.
# POR QUÉ: la altura sale de buscar la BT del tope en el T(z); con el perfil de
# otro momento la MISMA BT cae a otra altitud. Open-Meteo guarda sólo ~2 días
# hacia atrás y, para un scan más viejo, igual devuelve "la hora más cercana",
# que puede ser de otro día: la escena la usaba sin mirar. No es una tolerancia
# física medida sobre el T(z): es la misma regla que el árbitro de viento
# (wind_shear_height.MAX_WIND_AGE_H = 3 h) y el semiancho del ciclo de 6 h del
# GFS archivado (gfs_archive), así que el ciclo nominal siempre entra y el
# ciclo anterior de respaldo (hasta 9 h) no. En NRT Open-Meteo es horario: el
# gap real queda bajo 30 min y este guard no se activa.
MAX_PROFILE_AGE_H = 3.0


def bounds_for(volcano, radius_deg: float) -> dict:
    """Bbox cuadrado (en grados) centrado en el volcán. PURA."""
    return {"lat_min": volcano.lat - radius_deg,
            "lat_max": volcano.lat + radius_deg,
            "lon_min": volcano.lon - radius_deg,
            "lon_max": volcano.lon + radius_deg}


def en_encuadre(lat, lon, bounds: dict) -> np.ndarray:
    """True donde el centro del píxel cae dentro del encuadre lat/lon. PURA."""
    lat, lon = np.asarray(lat), np.asarray(lon)
    return ((lat >= bounds["lat_min"]) & (lat <= bounds["lat_max"])
            & (lon >= bounds["lon_min"]) & (lon <= bounds["lon_max"]))


def area_pixel_km2(lat, lon) -> np.ndarray:
    """Área en el terreno (km²) de cada píxel, del paso entre vecinos. PURA.

    El píxel nominal de 2 km sólo mide 4 km² bajo el satélite: en Chile va de
    unos 4,8 km² en Láscar a 7,5 en Hudson.
    """
    lat, lon = np.asarray(lat, "float64"), np.asarray(lon, "float64")
    ky, kx = 111.2, 111.2 * np.cos(np.radians(lat))
    por_col = np.gradient(lon, axis=1) * kx, np.gradient(lat, axis=1) * ky
    por_fila = np.gradient(lon, axis=0) * kx, np.gradient(lat, axis=0) * ky
    return np.abs(por_col[0] * por_fila[1] - por_col[1] * por_fila[0])


# Regla para atribuir la firma de ceniza al volcán (dic-2026). Medida en
# docs/own_volcat/s43c_minimo_altura/ con criterio escrito antes: 96 scans por 43
# volcanes (toda altura cuenta como falsa) y 24 erupciones reales, encuadre de ±1°. Sin regla, 13,2 % de
# falsas alturas; con contacto a 30 km, 2,9 %, sin perder ninguna de las cuatro
# erupciones que la BTD ve. El área mínima queda en cero porque 12 km² (2 a 3
# píxeles) baja a 0,6 % pero pierde La Soufrière del 12-04-2021.
CONTACTO_KM = 30.0
AREA_MIN_KM2 = 0.0


def objeto_del_volcan(mask, lat, lon, lat0: float, lon0: float,
                      contacto_km: float = CONTACTO_KM,
                      area_min_km2: float = AREA_MIN_KM2) -> tuple:
    """(máscara atribuible al volcán, lo descartado o None). PURA.

    Conserva los grupos de píxeles (vecinos por lado o esquina) que llegan a
    ``contacto_km`` o menos de la cumbre, si entre todos suman ``area_min_km2``.
    Lo descartado va como ``{px, km2, dist_km}`` para decirlo en pantalla: una
    pluma que ya se separó del cráter también cae ahí.
    """
    from scipy import ndimage

    mask = np.asarray(mask, bool)
    if not mask.any():
        return mask, None
    d = np.hypot((np.asarray(lat) - lat0) * 111.2,
                 (np.asarray(lon) - lon0) * 111.2 * np.cos(np.radians(lat0)))
    area = area_pixel_km2(lat, lon)
    lab, _ = ndimage.label(mask, structure=np.ones((3, 3), int))
    queda = np.isin(lab, np.unique(lab[mask & (d <= contacto_km)])) & mask
    if area[queda].sum() < area_min_km2:
        queda = np.zeros_like(mask)
    fuera = mask & ~queda
    if not fuera.any():
        return queda, None
    return queda, {"px": int(fuera.sum()), "km2": float(area[fuera].sum()),
                   "dist_km": float(d[fuera].min())}


def planck_coefs(ds) -> tuple:
    """Coeficientes Planck (fk1, fk2, bc1, bc2) del NetCDF L1b — **nunca**
    hardcodeados: son por banda y por satélite. PURA."""
    return (float(ds["planck_fk1"].values), float(ds["planck_fk2"].values),
            float(ds["planck_bc1"].values), float(ds["planck_bc2"].values))


def resolve_volcano(volcano: Union[str, object]):
    """Nombre → objeto Volcano del catálogo; un objeto pasa derecho. None si no
    existe (short-circuit ANTES de tocar la red)."""
    if isinstance(volcano, str):
        from src.volcanos import get_volcano
        return get_volcano(volcano)
    return volcano


def so2_context(bt85: np.ndarray, bt11: np.ndarray) -> tuple[int, Optional[float]]:
    """Contexto SO₂ = BT(8.4 µm) − BT(11.2 µm); muy negativo ⇒ SO₂.

    No es una altura: sirve para que el dashboard **explique** un ``no_plume``
    (pluma de gas sin ceniza silicatada, caso típico en Chile — Chillán 27-jun)
    en vez de quedarse mudo. Devuelve (píxeles bajo el umbral, mínimo). PURA.
    """
    try:
        from src.config import SO2_INDICATOR_THRESHOLD as thr
    except Exception:
        thr = _SO2_THR_FALLBACK
    so2 = np.asarray(bt85) - np.asarray(bt11)
    finite = np.isfinite(so2)
    n = int(np.sum(finite & (so2 < thr)))
    lo = float(np.nanmin(so2)) if finite.any() else None
    return n, lo


@dataclass
class AshScene:
    """Escena de ceniza lista para el retrieval: bandas recortadas al mismo
    scan, máscara, georef y (opcional) perfil GFS."""

    volcano: object
    bounds: dict
    window: tuple                       # (y0, y1, x0, x1) en índices geos
    bts: dict                           # banda → BT (numpy 2D, K)
    mask: np.ndarray                    # True donde hay firma de ceniza
    lat: np.ndarray
    lon: np.ndarray
    scan_dt: Optional[datetime]
    latency_min: Optional[float]
    so2_px: int
    so2_min: Optional[float]
    coefs: dict = field(default_factory=dict)     # banda → (fk1, fk2, bc1, bc2)
    profile: Optional[dict] = None                # perfil GFS T(z)
    sat_lon: Optional[float] = None
    perspective_h: Optional[float] = None
    ref_dt: Optional[datetime] = None             # scan de referencia usado
    descartado: Optional[dict] = None             # firma que no toca el volcán

    @property
    def name(self) -> str:
        return self.volcano.name

    @property
    def area_km2(self) -> np.ndarray:
        return area_pixel_km2(self.lat, self.lon)

    def base_out(self, percentile: float, source: str) -> dict:
        """Campos comunes del dict de salida de los tres retrievals."""
        trop = (self.profile or {}).get("tropopause")
        out = {
            "volcano": self.name, "bounds": self.bounds,
            "lat": self.lat, "lon": self.lon,
            "scan_dt": self.scan_dt, "latency_min": self.latency_min,
            "percentile": percentile, "source": source,
            "so2_px": self.so2_px, "so2_min": self.so2_min,
            "descartado": self.descartado,
        }
        if self.profile is not None:
            out["tropopause_km"] = trop["z_m"] / 1000.0 if trop else None
            out["profile_time"] = self.profile.get("valid_time")
            # QUÉ: minutos entre la hora del perfil GFS y el scan GOES.
            # POR QUÉ: el mapeo BT→altitud SÓLO vale si el T(z) es el de ese
            # momento. Open-Meteo da el perfil horario más cercano y puede quedar
            # a horas de distancia (dt fuera de la ventana past_days/forecast_days,
            # o un hueco del modelo): con un perfil viejo la MISMA BT se traduce a
            # otra altitud. El fetcher ya lo mide (gfs_profile.py, gap_min) y sólo
            # lo logueaba; acá lo hacemos viajar hasta la pantalla para que el
            # turno sepa si el número descansa en un perfil de hace 20 min o de
            # hace 5 h. Informativo: NO degrada la confianza ni mueve el tope.
            # None si el proveedor no lo reporta (contrato aún desparejo entre
            # fetch_gfs_profile y fetch_gfs_wind_profile).
            out["profile_gap_min"] = self.profile.get("time_gap_min")
        return out


def profile_age_h(profile: dict, ref: Optional[datetime]) -> Optional[float]:
    """Horas entre la hora válida del perfil y el scan; None si no se puede
    saber (sin ``valid_time`` legible o sin hora del scan). PURA.

    Se mide acá y no se confía en el ``time_gap_min`` que reporta el fetcher:
    así vale igual para Open-Meteo, el GFS archivado o el LVTPF.
    """
    if ref is None:
        return None
    try:
        vt = datetime.strptime(str(profile.get("valid_time")), "%Y-%m-%dT%H:%M")
    except (TypeError, ValueError):
        return None
    vt = vt.replace(tzinfo=timezone.utc)
    if ref.tzinfo is None:
        ref = ref.replace(tzinfo=timezone.utc)
    return abs((ref - vt).total_seconds()) / 3600.0


def _err(reason: str, *, source: str, volcano=None, bounds=None,
         scan_dt=None, **extra) -> dict:
    out = {"status": "no_data", "reason": reason, "source": source}
    if volcano is not None:
        out["volcano"] = volcano
    if bounds is not None:
        out["bounds"] = bounds
    if scan_dt is not None:
        out["scan_dt"] = scan_dt
    out.update(extra)
    return out


def acquire_ash_scene(
    dt: datetime,
    volcano: Union[str, object],
    radius_deg: float = 0.75,
    *,
    bands: Sequence[int] = ASH_BANDS,
    with_coefs: bool = False,
    with_profile: bool = True,
    source: str = "",
    label: str = "escena",
    window: Optional[tuple] = None,
    ref_dt: Optional[datetime] = None,
    latlon: Optional[tuple] = None,
    bounds: Optional[dict] = None,
    profile_fn=None,
) -> Union[AshScene, dict]:
    """Bajar y preparar la escena de ceniza para un volcán en un instante.

    Pipeline: resolver volcán → ventana geos desde la banda ancla (o la que
    imponga el caller) → bajar el resto de las bandas del **mismo scan** →
    guard de mismo-scan → máscara BTD split-window → contexto SO₂ → perfil GFS.

    Args:
        dt:           instante objetivo (UTC; naive se asume UTC).
        volcano:      nombre del catálogo u objeto Volcano.
        radius_deg:   medio-lado del bbox (default ±0.75° ≈ ±83 km).
        bands:        bandas a bajar (default C11/C14/C15).
        with_coefs:   además de la BT, guardar los coeficientes Planck de cada
                      banda (los necesita Wen-Rose para mezclar radiancias).
        with_profile: bajar el perfil GFS T(z) en el volcán.
        source:       string de procedencia, se copia en los dicts de error.
        label:        prefijo de los logs (nombre del retrieval que llama).
        window:       (y0, y1, x0, x1) impuesta por el caller (ACHA). Si se pasa,
                      NO se baja la banda ancla para derivarla y hay que pasar
                      también ``ref_dt`` y ``latlon``.
        ref_dt:       scan de referencia al que alinear las bandas.
        latlon:       (lat2d, lon2d) de la ventana, si el caller ya los tiene.
        bounds:       bbox explícito (default: el del volcán con ``radius_deg``).
        profile_fn:   ``fn(lat, lon, dt) -> perfil`` que reemplaza al GFS NRT de
                      Open-Meteo. Para un evento viejo se inyecta
                      ``gfs_archive.fetch_gfs_profile_archive``; sin él, un scan
                      de más de ~2 días queda sin perfil válido y no se reporta.

    Returns:
        ``AshScene`` si todo salió bien, o un ``dict`` con ``status="no_data"``
        y ``reason`` listo para devolver al dashboard.
    """
    # Imports perezosos: evitan cadenas frágiles en el hot-reload de Streamlit y
    # dejan este módulo importable sin red (tests puros). También son el punto
    # que monkeypatchean los tests de orquestación.
    from src.config import (GOES19_PERSPECTIVE_POINT_HEIGHT as _H,
                            GOES19_SAT_LON as _SLON)
    from src.fetch.goes_acha import _geos_index_bbox, _window_latlon
    from src.fetch.goes_s3 import _scan_start, download_band_at, open_band
    from src.process.ash_detection import detect_ash_basic
    from src.process.brightness_temp import rad_to_bt

    v = resolve_volcano(volcano)
    if v is None:
        return _err("volcán no encontrado", source=source, volcano=str(volcano))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    if bounds is None:
        bounds = bounds_for(v, radius_deg)

    bts: dict = {}
    coefs: dict = {}
    band_scans: dict = {}
    sat_lon = perspective_h = None
    xw = yw = None

    def _bajar(cuando, b):
        """(archivo, None) o (None, motivo). Un error de red es "sin dato".

        POR QUÉ: `download_band_at` devuelve None si no hay archivo, pero ante un
        503 o un corte LANZA, y la excepción llegaba a la pantalla del turno.
        """
        try:
            p = download_band_at(cuando, b)
        except Exception as e:
            logger.exception("%s C%02d: %s", label, b, e)
            return None, (f"S3 de NOAA no entregó la banda C{b:02d} "
                          f"({type(e).__name__})")
        return p, (None if p is not None else f"sin banda C{b:02d}")

    # ── Ventana geos ─────────────────────────────────────────────────────
    # Sale de la grilla de la banda ancla, salvo que el caller la imponga
    # (ACHA: el gránulo L2 comparte la MISMA grilla, no hay que remuestrear).
    if window is None:
        anchor = bands[0] if ANCHOR_BAND not in bands else ANCHOR_BAND
        p_anchor, motivo = _bajar(dt, anchor)
        if p_anchor is None:
            return _err(motivo, source=source,
                        volcano=v.name, bounds=bounds)
        try:
            with open_band(p_anchor) as ds:
                x = ds["x"].values
                y = ds["y"].values
                proj = ds["goes_imager_projection"].attrs
                sat_lon = float(proj.get("longitude_of_projection_origin", _SLON))
                perspective_h = float(proj.get("perspective_point_height", _H))
                win = _geos_index_bbox(x, y, bounds, sat_lon=sat_lon,
                                       H=perspective_h)
                if win is None:
                    return _err("bbox fuera del disco", source=source,
                                volcano=v.name, bounds=bounds)
                y0, y1, x0, x1 = win
                if with_coefs:
                    coefs[anchor] = planck_coefs(ds)
                bts[anchor] = rad_to_bt(
                    ds.isel(y=slice(y0, y1), x=slice(x0, x1))).load().values
                xw, yw = x[x0:x1], y[y0:y1]
        except Exception as e:
            logger.exception("%s C%02d: %s", label, anchor, e)
            return _err(f"error leyendo C{anchor:02d}", source=source,
                        volcano=v.name, bounds=bounds)
        scan_dt = _scan_start(p_anchor.name)
        band_scans[anchor] = scan_dt
        ref = ref_dt or scan_dt or dt
    else:
        y0, y1, x0, x1 = window
        scan_dt = ref_dt
        ref = ref_dt or dt

    # ── Resto de las bandas, alineadas al MISMO scan ──────────────────────
    for b in bands:
        if b in bts:
            continue
        pb, motivo = _bajar(ref, b)
        if pb is None:
            return _err(motivo, source=source, volcano=v.name,
                        bounds=bounds, scan_dt=scan_dt)
        band_scans[b] = _scan_start(pb.name)
        try:
            with open_band(pb) as dsb:
                if with_coefs:
                    coefs[b] = planck_coefs(dsb)
                bts[b] = rad_to_bt(
                    dsb.isel(y=slice(y0, y1), x=slice(x0, x1))).load().values
        except Exception as e:
            logger.exception("%s C%02d: %s", label, b, e)
            return _err(f"error leyendo C{b:02d}", source=source, volcano=v.name,
                        bounds=bounds, scan_dt=scan_dt)

    # GUARD DE HONESTIDAD (review jun-2026, unificado ago-2026): las bandas
    # deben venir del MISMO scan. Si S3 tenía un hueco y alguna cayó en un scan
    # vecino (±10 min), la máscara mezclaría tiempos → un misregistro silencioso
    # que se vería como una pluma desplazada. Preferimos no reportar.
    scans = {s for s in band_scans.values() if s is not None}
    if len(scans) > 1:
        logger.warning("%s: bandas de scans distintos: %s", label, band_scans)
        return _err("bandas C11/C14/C15 de scans distintos (S3 incompleto)",
                    source=source, volcano=v.name, bounds=bounds,
                    scan_dt=scan_dt)

    # ── Georreferencia de la ventana ─────────────────────────────────────
    if latlon is not None:
        lat, lon = latlon
    else:
        lat, lon = _window_latlon(xw, yw, sat_lon=sat_lon, H=perspective_h)

    # ── Máscara de ceniza (BTD 11-12 µm) + contexto SO₂ ───────────────────
    # QUÉ: la máscara es la BTD split-window sola (Prata 1989).
    # POR QUÉ: la prueba con 8,4 µm que tenía antes la dejaba vacía en las
    # erupciones grandes (S39, ficha §A.1), y sin máscara no hay altura.
    import xarray as xr

    def _da(a):
        return xr.DataArray(np.asarray(a), dims=("y", "x"))

    # QUÉ: sólo cuentan los píxeles dentro del encuadre pedido.
    # POR QUÉ: la ventana es el rectángulo de la grilla del satélite que CONTIENE
    # el encuadre, y sobra hasta un 28 % alrededor. Un píxel de esa orilla daba un
    # tope que la pantalla atribuía a un encuadre donde no había nada.
    dentro = en_encuadre(lat, lon, bounds)
    mask = detect_ash_basic(_da(bts[14]), _da(bts[15])).values & dentro
    mask, descartado = objeto_del_volcan(mask, lat, lon, v.lat, v.lon)
    so2_px, so2_min = so2_context(np.where(dentro, bts[11], np.nan), bts[14])

    now = datetime.now(timezone.utc)
    latency_min = (now - scan_dt).total_seconds() / 60.0 if scan_dt else None

    scene = AshScene(
        volcano=v, bounds=bounds, window=(y0, y1, x0, x1), bts=bts, mask=mask,
        lat=lat, lon=lon, scan_dt=scan_dt, latency_min=latency_min,
        so2_px=so2_px, so2_min=so2_min, coefs=coefs, sat_lon=sat_lon,
        perspective_h=perspective_h, ref_dt=ref, descartado=descartado,
    )

    # ── Perfil GFS T(z) (insumo del mapeo BT→altitud) ────────────────────
    if with_profile:
        if profile_fn is None:
            from src.fetch.gfs_profile import fetch_gfs_profile as profile_fn
        profile = profile_fn(v.lat, v.lon, ref)
        if profile is None:
            # El SO₂ ya se midió: va en el error para que el dashboard pueda
            # explicar la escena aunque no haya perfil.
            return _err("sin perfil GFS (Open-Meteo)", source=source,
                        volcano=v.name, bounds=bounds, scan_dt=scan_dt,
                        so2_px=so2_px, so2_min=so2_min)
        age_h = profile_age_h(profile, scan_dt or ref)
        if age_h is None or age_h > MAX_PROFILE_AGE_H:
            # Guard de "no reportar": un perfil de otro momento no da error,
            # da una altura equivocada que se ve igual de válida.
            motivo = (f"hora del perfil no legible ({profile.get('valid_time')!r}): "
                      "no se puede verificar que sea el de este scan"
                      if age_h is None else
                      f"perfil T(z) a {age_h:.0f} h del scan (máx. "
                      f"{MAX_PROFILE_AGE_H:g} h): convertiría la temperatura del "
                      "tope con la atmósfera de otro momento. Para un evento "
                      "viejo hay que inyectar el GFS archivado")
            logger.warning("%s %s: %s", label, v.name, motivo)
            return _err(motivo, source=source, volcano=v.name, bounds=bounds,
                        scan_dt=scan_dt, so2_px=so2_px, so2_min=so2_min)
        if not profile.get("tropopause"):
            # QUÉ: un perfil sin tropopausa no se usa.
            # POR QUÉ: la tropopausa es el techo del mapeo BT→altitud y el
            # umbral del guard de runaway de Wen-Rose; sin ella ese umbral pasa
            # a +inf y el guard se apaga (FICHA_SDA §B.8.1). Open-Meteo siempre
            # la trae (0 nulls medidos), pero un perfil inyectado, p. ej. un
            # GRIB archivado al que le faltan los niveles altos, puede no traerla.
            motivo = ("perfil T(z) sin tropopausa (faltan niveles entre 6 y "
                      "20 km): no acota la altura")
            logger.warning("%s %s: %s", label, v.name, motivo)
            return _err(motivo, source=source, volcano=v.name, bounds=bounds,
                        scan_dt=scan_dt, so2_px=so2_px, so2_min=so2_min)
        scene.profile = profile

    return scene
