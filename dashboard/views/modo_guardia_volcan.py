"""Modo Guardia VOLCAN: zoom a un volcan, sus 4 productos a la vez.

FILOSOFIA: igual que Modo Guardia (Chile) — solo imagen, sin metricas
automaticas. Aca el zoom es del volcan (~30 km radio) y mostramos los 4
productos de imagen A LA VEZ, en el orden en que se lee una emergencia
(pedido de operaciones, ago-2026: no se puede ir producto por producto):

  1. GeoColor — visible/IR: hay columna?
  2. Ash RGB (EUMETSAT receta) — es ceniza?
  3. SO2 (JMA receta) — es gas fresco?
  4. VOLCAT (SSEC/CIMSS) — que altura tiene la pluma?

`volcan_grid` es la FUENTE UNICA de esta vista: la comparten el sub-tab
Volcan del Modo Guardia y el slot `tv=volcan` del Modo Sala (que pide los 3
de RAMMB en una fila, con su propio orden y su propia leyenda).

Hot spots NOAA FDCF dentro del bbox se overlayean solo sobre el Ash RGB.

Overlays opt-in (toggles en barra superior):
- Viento GFS direccional (300/500/850 hPa) sobre el crater
- Anillos de distancia 5/10/25/50 km

Captura PNG del momento actual: boton de descarga construye una imagen
compuesta con los 3 productos RAMMB + header de timestamp/coords/viento
(VOLCAT queda fuera: su PNG se baja aparte, con su barra de color).

Cada panel tiene su propio poll (RAMMB 60 s, VOLCAT 120 s). Sin %, sin alertas.
"""

import io
import logging
from datetime import datetime, timezone

import numpy as np
import plotly.graph_objects as go
import streamlit as st

try:
    # WIND_LEVELS_VIZ: CANONICO en map_helpers, compartido con la leyenda
    # compacta (con una copia por vista, la leyenda podria mentir).
    from dashboard.exports import download_buttons
    from dashboard.colores_rgb import RECETAS
    from dashboard.map_helpers import WIND_LEVELS_VIZ
    from dashboard.style import volcano_marker
    from dashboard.utils import fmt_chile, parse_rammb_ts
    from src.fetch.goes_fdcf import HotSpot, fetch_latest_hotspots
    from src.fetch.rammb_slider import (
        fetch_frame_for_bounds, fetch_frame_robust,
        get_latest_timestamps, zoom_reducido, ZOOM_VOLCAN, ZOOM_ZONE,
    )
    from src.fetch.wind_data import fetch_wind_point
    from src.volcanos import PRIORITY_VOLCANOES, get_volcano
except Exception:
    # Streamlit Cloud hot-reload race condition: retry import dentro de funciones.
    # Si esto se ejecuta, hay un bug — log y reraise para que Streamlit muestre el error.
    import logging as _logging
    _logging.exception("Cross-package import fallo top-level — gotcha Streamlit Cloud")
    raise

logger = logging.getLogger(__name__)

DEFAULT_VOLCANO = "Villarrica"
RADIUS_DEG = 0.35  # ~38 km — un volcan + sus alrededores

# Hi-res L1b para el panel GeoColor: usamos el cache 0.5 km/px SOLO cuando el
# render es visible diurno (de noche el modo color cae a IR pseudo 2 km, peor
# que el GeoColor nocturno de RAMMB con luces de ciudad). Y solo si está fresco.
HIRES_MAX_AGE_MIN = 90
# Desde esta diferencia con el scan mas nuevo de RAMMB el hi-res lo avisa: son
# dos scans de 10 min, mas de lo que explica la publicacion escalonada.
HIRES_AVISO_ATRASO_MIN = 20

# ── Grilla 2x2 de la vista de volcan ─────────────────────────────────
#
# Los 4 productos de IMAGEN que tenemos, juntos en pantalla. En una emergencia
# el operador no puede ir tab por tab: la secuencia de lectura es GeoColor
# (hay columna?) -> Ash RGB (es ceniza?) -> SO2 (es gas fresco?) -> VOLCAT
# (que altura?), y por eso ese es el orden de la grilla.
#
# La CADENCIA de cada panel vive en RAMMB_REFRESH_S / VOLCAT_REFRESH_S, no en
# este dict: el decorador @st.fragment necesita el numero en un nombre legible
# en su propia linea, no agarrado por indice de una lista de abajo. Un campo
# `refresh_s` aca sería decorativo — el poll de verdad lo gobierna el
# decorador — asi que no lo declaramos, para no dar a entender que cambiarlo
# cambia algo.
#
# `kind` decide el renderer: "rammb" pasa por fetch_volcan_product (que ya trae
# el switch hi-res de GeoColor); "volcat" reusa el panel del Modo Sala.
RAMMB_REFRESH_S = 60
VOLCAT_REFRESH_S = 120

GRID_PANELS = [
    {"id": "geocolor",     "label": "GeoColor",
     "recipe": "CIRA: visible de día, infrarrojo de noche",
     "kind": "rammb"},
    {"id": "eumetsat_ash", "label": "Ash RGB",
     "recipe": RECETAS["eumetsat_ash"],
     "kind": "rammb"},
    {"id": "jma_so2",      "label": "SO2 RGB",
     "recipe": RECETAS["jma_so2"],
     "kind": "rammb"},
    {"id": "volcat",       "label": "VOLCAT · altura de pluma",
     "recipe": "SSEC/CIMSS (Pavolonis 2013) · dibuja ceniza o polvo, a veces nubes",
     "kind": "volcat"},
]

# El MODO SALA (slot `tv=volcan`) se queda con los 3 de RAMMB en UNA fila.
#
# OJO con el ORDEN: es distinto al de GRID_PANELS a proposito. La grilla 2x2
# ordena por secuencia de lectura de emergencia (GeoColor primero: hay columna?).
# La sala de turno conserva su orden historico —Ash RGB primero— porque su
# leyenda de 3 columnas se arma en modo_guardia.py y la gente de turno ya tiene
# esa pared interiorizada. Cambiarselo sin que nadie lo pida rotularia
# "Ash RGB" sobre el panel GeoColor.
#
# Esta lista es tambien la que compone el PNG del rotador TV
# (`zonas_fullscreen._volcan_zoom_png`), que antes iteraba una segunda lista
# `PRODUCTS` con los mismos campos. Eran dos fuentes de verdad de lo que se
# rotula encima de un mapa de ceniza, y los textos YA habian divergido.
#
# Son los MISMOS objetos que GRID_PANELS (no copias): si cambia una receta,
# cambia en los dos lados a la vez.
_PANEL_POR_ID = {p["id"]: p for p in GRID_PANELS}
GRID_PANELS_TV = [_PANEL_POR_ID[pid]
                  for pid in ("eumetsat_ash", "geocolor", "jma_so2")]

# Alto por panel. En modo normal (2x2) el panel va bajo para que entren las
# dos filas sin scroll en un portatil.
#
# OJO: en fullscreen estos numeros son solo el alto INICIAL de la figura
# Plotly. El alto que se ve lo manda el CSS de `_inject_fullscreen_css`
# (`calc(100vh …)`), porque un alto fijo en px no puede "ocupar la ventana":
# el servidor no sabe cuanto mide la pantalla del operador.
PANEL_HEIGHT_NORMAL = 380
PANEL_HEIGHT_FULLSCREEN = 460
# Una sola fila (los 4 productos en fullscreen, o los 3 del slot `tv=volcan`)
# no reparte la ventana con nadie: conserva el alto historico que tenia el
# default de `_render_product`. Pasarle el de 2 filas le sacaba 39% del alto
# a la pared que se proyecta 24/7 en la sala de turno.
PANEL_HEIGHT_TV_ROW = 620

# Cromo (px) que NO es imagen cuando la grilla va en fullscreen, medido en el
# DOM a 1920x1080 (ago-2026). Son dos situaciones distintas:
#   - PAGINA (Vista Operacional, sub-tab del Modo Guardia): arriba del primer
#     panel van el boton Salir, el badge de latencia, la barra de auto-refresh,
#     los toggles, la barra de tabs, la toolbar del volcan y la cabecera. El
#     primer plot arranca en y=505..549 segun el alto de cada leyenda.
#   - SALA (`tv=volcan`): no hay nada de eso, el primer plot arranca en y=165.
#     Con el cromo de pagina la pared perderia ~350 px de imagen por nada.
# Y por cada fila se suman la leyenda compacta, la linea de receta y el gap.
# Son una ESTIMACION. Si sobra o falta, el panel queda un poco mas alto o mas
# bajo, nunca una fila bajo el fold: `min-height` frena la division.
# 490 desde nov-2026 (antes 470): la cabecera suma la línea de la señal VOLCAT
# y su aviso de fuente. Medido a 1920x1080 el 19-11-2026: el primer plot pasó a
# y=520..570 y el borde inferior del Ash RGB quedaba en 1075 de 1080.
# 515 desde el 26-12-2026 (antes 490): la cabecera suma el calor nocturno. Medido a
# 1920x1080: el primer plot parte en y=618 y terminaba en 1103 de 1080. Descuenta
# sólo lo que le falta al MAPA; el pie puede quedar bajo el borde, la imagen manda.
GRID_CHROME_PAGE_PX = 515
GRID_CHROME_TV_PX = 100
GRID_CHROME_ROW_PX = 105
# De esos 105, la leyenda compacta se lleva 64 (medido en el DOM a 1920x1080).
# El slot de sala la apaga (`show_legend=False`, pone la suya como overlay
# arriba del grid), y si el reparto no se entera sigue reservando esos 64 px.
#
# OJO con lo que esto gana y lo que NO: a 3 columnas la IMAGEN no crece, porque
# el que manda es el ancho (medido: Lascar 540x588 px, Hudson —el mas austral,
# donde el scaleratio 1/cos(lat) mas estira— 412x592, los dos muy por debajo
# del alto disponible). Lo que se corrige es el encuadre: sin esto el grid
# queda empujado contra el borde de arriba y la pared proyectada termina con
# una franja muerta de ~100 px abajo, en vez de la escena centrada.
GRID_CHROME_LEGEND_PX = 64


def _row_chrome_px(con_leyenda: bool) -> int:
    """Cromo vertical por fila de la grilla, en px."""
    return GRID_CHROME_ROW_PX - (0 if con_leyenda else GRID_CHROME_LEGEND_PX)

# Anillos de distancia (km)
RING_RADII_KM = [5, 10, 25, 50]


# ── Cache helpers ────────────────────────────────────────────────────

@st.cache_data(ttl=30, show_spinner=False)
def _recent_timestamps(product: str, n: int = 3) -> list[str]:
    """Ultimos N timestamps para fallback si el mas reciente no tiene tile."""
    return get_latest_timestamps(product, n=n)


@st.cache_data(ttl=7200, show_spinner=False)
def _frame(product: str, ts: str, lat_min: float, lat_max: float,
           lon_min: float, lon_max: float) -> np.ndarray | None:
    bounds = {"lat_min": lat_min, "lat_max": lat_max,
              "lon_min": lon_min, "lon_max": lon_max}
    try:
        return fetch_frame_for_bounds(product, ts, bounds, zoom=ZOOM_VOLCAN)
    except Exception as e:
        logger.warning("frame %s %s fallo: %s", product, ts, e)
        return None


def _frame_with_fallback(product: str, timestamps: list[str],
                          lat_min: float, lat_max: float,
                          lon_min: float, lon_max: float
                          ) -> tuple[np.ndarray | None, str | None, int]:
    """Fallback de ts + fallback de zoom (zoom=4 -> zoom=3).

    Ash y SO2 no existen a zoom 4 en RAMMB (bandas IR de 2 km):
    fetch_frame_robust los pide directo a zoom 3 y cubre los 2 fallbacks.
    Devuelve (img, ts_usado, zoom_usado). zoom=0 si todo fallo.
    """
    bounds = {"lat_min": lat_min, "lat_max": lat_max,
              "lon_min": lon_min, "lon_max": lon_max}
    return fetch_frame_robust(
        product, timestamps, bounds,
        zoom_preferred=ZOOM_VOLCAN, zoom_fallback=ZOOM_ZONE,
    )


@st.cache_data(ttl=300, show_spinner=False)
def _hotspots_volcan(lat_min: float, lat_max: float,
                     lon_min: float, lon_max: float
                     ) -> tuple[list[HotSpot], datetime | None]:
    bounds = {"lat_min": lat_min, "lat_max": lat_max,
              "lon_min": lon_min, "lon_max": lon_max}
    # `hotspots_verificados` lanza si el scan no se pudo leer. Importa doble
    # aca: esta funcion ademas gobierna el DISPARO AUTOMATICO de la tira de
    # altura (`auto = bool(hotspots)`), asi que un fallo tragado como "cero hot
    # spots" no solo pintaba calma — tambien apagaba el retrieval en silencio.
    from dashboard.map_helpers import (filter_hotspots_near_volcanoes,
                                       hotspots_verificados)
    hs, dt = hotspots_verificados(
        *fetch_latest_hotspots(bounds=bounds, hours_back=1))
    return filter_hotspots_near_volcanoes(hs), dt


def _hotspots_volcan_seguro(lat_min, lat_max, lon_min, lon_max):
    """`_hotspots_volcan` sin propagar el fallo, PERO devolviendo `dt=None`.

    Los paneles de mapa no tienen donde poner un aviso, asi que degradan a "sin
    diamantes". Lo que NO se pierde es el testigo: `dt is None` sigue diciendo
    "no verificado", y quien tenga donde mostrarlo (el KPI, la tira de altura)
    lo usa en vez de inventar un cero.
    """
    from dashboard.map_helpers import FDCFNoVerificable
    try:
        return _hotspots_volcan(lat_min, lat_max, lon_min, lon_max)
    except FDCFNoVerificable:
        return [], None


@st.cache_data(ttl=3600, show_spinner=False)
def _wind_at_volcano(lat: float, lon: float, cota_m: float) -> dict[str, dict]:
    """Viento sobre el cráter, por nivel. Cache 1h (GFS publica c/6h).

    Sólo los niveles que pasan sobre la cumbre (`niveles_sobre_cumbre`): los de
    más abajo ni se piden.
    """
    from dashboard.map_helpers import niveles_sobre_cumbre
    out = {}
    for level_id in niveles_sobre_cumbre(cota_m):
        w = fetch_wind_point(lat, lon, level=level_id)
        if w is not None:
            out[level_id] = w
    return out


# ── Helpers geometricos ──────────────────────────────────────────────

def _circle_points(lat0: float, lon0: float, radius_km: float,
                   n: int = 64) -> tuple[list[float], list[float]]:
    """Devuelve (lats, lons) de un circulo geodesico aproximado."""
    theta = np.linspace(0, 2 * np.pi, n)
    dlat = (radius_km / 111.0) * np.cos(theta)
    dlon = (radius_km / (111.0 * float(np.cos(np.radians(lat0))))) * np.sin(theta)
    lats = (lat0 + dlat).tolist()
    lons = (lon0 + dlon).tolist()
    return lats, lons


def _wind_arrow_endpoints(lat0: float, lon0: float, u_kmh: float, v_kmh: float,
                          arrow_len_deg: float = 0.18
                          ) -> tuple[list[float], list[float]]:
    """Punto inicial y final de la flecha en (lat,lon).

    La longitud visual es proporcional a la velocidad: ~arrow_len_deg para
    50 km/h. La direccion sigue la convencion meteorologica (u positivo =
    hacia el Este, v positivo = hacia el Norte).
    """
    speed = float(np.hypot(u_kmh, v_kmh))
    if speed < 1e-3:
        return [lon0, lon0], [lat0, lat0]
    # Normalizar direccion
    ux = u_kmh / speed
    vy = v_kmh / speed
    # Escalar longitud por velocidad (saturada en 100 km/h)
    scale = arrow_len_deg * min(speed / 50.0, 2.0)
    lon_end = lon0 + ux * scale / float(np.cos(np.radians(lat0)))
    lat_end = lat0 + vy * scale
    return [lon0, lon_end], [lat0, lat_end]


# ── Hi-res GeoColor (switch día/noche, mejor vista cuando aplica) ─────

def _crop_centered(arr: np.ndarray, frac: float) -> np.ndarray:
    """Recorta el centro de una imagen a una fracción lineal (0<frac<=1).

    El cache hi-res cubre radio 0.5°; esta vista zooma a 0.35°. Como ambos
    están centrados en el volcán y usan el mismo factor cos(lat) en lon, el
    recorte central por frac=0.35/0.5 alinea exacto con los bounds de la vista
    → drop-in del frame RAMMB, sin tocar la geometría del render ni la captura.
    """
    frac = max(0.05, min(1.0, frac))
    h, w = arr.shape[:2]
    rh, rw = int(round(h * frac)), int(round(w * frac))
    r0, c0 = (h - rh) // 2, (w - rw) // 2
    return arr[r0:r0 + rh, c0:c0 + rw]


def _hires_age_min(info: dict, now: datetime) -> int | None:
    """Edad en minutos del scan hi-res respecto a `now` (None si no parsea)."""
    iso = (info or {}).get("scan_dt_iso")
    if not iso:
        return None
    try:
        dt = datetime.fromisoformat(iso)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return int((now - dt).total_seconds() / 60)
    except Exception:
        return None


# ── Conversion array a data URL ──────────────────────────────────────

def _array_to_data_url(arr):
    # Lazy import (gotcha Streamlit Cloud — ver CLAUDE.md).
    from dashboard.map_helpers import array_to_data_url
    return array_to_data_url(arr)


def _zoom_res_label(zoom: int) -> str:
    """Resolucion aproximada (km/px) por nivel de zoom RAMMB.

    Sirve para que TODOS los productos muestren su resolucion (no solo cuando
    hubo fallback). ~ es nominal en ecuador; en Chile austral es algo peor por
    la geometria GOES. ZOOM_VOLCAN=4 ~1.7, ZOOM_ZONE=3 ~3.4, ZOOM_CHILE=2 ~5.1.
    """
    return {ZOOM_VOLCAN: "~1.7 km/px", ZOOM_ZONE: "~3.4 km/px",
            2: "~5.1 km/px"}.get(zoom, "")


def _atraso_vs_rammb_min(dt: datetime) -> int | None:
    """Minutos entre `dt` y el scan mas nuevo que muestran los paneles RAMMB."""
    ts = _recent_timestamps("eumetsat_ash", n=3)
    try:
        return int((parse_rammb_ts(ts[0]) - dt).total_seconds() / 60)
    except Exception:
        return None


def fetch_volcan_product(prod_id: str, volcano_name: str,
                         lat: float, lon: float, bounds: dict,
                         now: datetime) -> tuple[np.ndarray | None, str]:
    """Imagen + etiqueta de un producto centrado en el volcán.

    Encapsula el SWITCH de "mejor vista posible" para reusar desde la página
    completa Y desde la rotación del Modo Sala TV:
    - GeoColor: hi-res L1b visible (≈0.5 km/px true color pan-sharpened)
      cuando hay render diurno fresco; si no, RAMMB GeoColor (mejor de noche).
    - Ash / SO2: siempre RAMMB (son IR 2 km, no hay ganancia de resolución).

    Devuelve (img, ts_label). img=None si no hay nada disponible.
    """
    # 1) GeoColor → intentar hi-res primero (solo visible diurno y fresco)
    aviso_hires = ""
    if prod_id == "geocolor":
        from src.process.vrp_nocturno import es_nocturno
        try:
            from src.fetch.hires_cache import fetch_hires_for_volcano
            h_arr, h_info = fetch_hires_for_volcano(volcano_name, mode="color")
        except Exception:
            h_arr, h_info = None, None
        age = _hires_age_min(h_info, now) if h_info else None
        # El radio EFECTIVO sale de los bounds, no de la constante: con radio
        # ajustable los dos pueden diferir, y recortar por la constante dejaria
        # el panel GeoColor mas cerrado que los otros tres.
        r_view = (bounds["lat_max"] - bounds["lat_min"]) / 2.0
        r = float((h_info or {}).get("radius_deg") or 0.5)
        # El cache hi-res cubre un radio fijo (~0.5°). Si la vista pide MAS que
        # eso no hay que estirarlo: la imagen se pintaria sobre un bbox que no
        # cubre y mentiria la georreferencia. En ese caso cae a RAMMB, que baja
        # los tiles que hagan falta.
        if (h_arr is not None and h_info
                and h_info.get("render") == "visible_color"
                and age is not None and age <= HIRES_MAX_AGE_MIN
                and r > 0 and r_view <= r):
            img = _crop_centered(h_arr, r_view / r)
            hhmm = h_info.get("scan_ts", "")[8:12]
            t_utc = f"{hhmm[:2]}:{hhmm[2:]}" if len(hhmm) == 4 else "?"
            _sdt = None
            try:
                _sdt = datetime.fromisoformat(h_info.get("scan_dt_iso", ""))
                t_str = f"{t_utc} UTC · {fmt_chile(_sdt)}"
            except Exception:
                t_str = f"{t_utc} UTC"
            # Puede ser bastante mas viejo que los paneles vecinos y se lee como
            # la misma escena. La diferencia entre dos scans no cambia cada
            # minuto, asi que puede ir en el titulo sin borrar la regla.
            dif = _atraso_vs_rammb_min(_sdt) if _sdt else None
            aviso = (f" ⚠ {dif} min más viejo que los otros paneles"
                     if dif is not None and dif >= HIRES_AVISO_ATRASO_MIN else "")
            return img, (f"{t_str} (hace {age} min) · hi-res L1b ~0.5 km/px"
                         f"{aviso}")
        # De noche el hi-res no aplica; de dia, que falte se dice.
        if ((h_info or {}).get("render", "visible_color") == "visible_color"
                and not es_nocturno(now, lat, lon)):
            aviso_hires = "sin hi-res"

    # 2) RAMMB (Ash, SO2, y GeoColor nocturno / sin hi-res)
    img = None
    ts_label = "s/d"
    timestamps = _recent_timestamps(prod_id, n=3)
    if timestamps:
        img, used_ts, used_zoom = _frame_with_fallback(
            prod_id, timestamps,
            bounds["lat_min"], bounds["lat_max"],
            bounds["lon_min"], bounds["lon_max"],
        )
        if used_ts:
            try:
                ts_dt = parse_rammb_ts(used_ts)
                age = int((now - ts_dt).total_seconds() / 60)
                from dashboard.map_helpers import alerta_edad
                ts_label = (f"{ts_dt.strftime('%H:%M')} UTC · "
                            f"{fmt_chile(ts_dt)} (hace {age} min)"
                            f"{alerta_edad(age)}")
                # Mostrar SIEMPRE la resolucion del zoom usado (antes solo
                # aparecia en fallback -> GeoColor, que suele usar el zoom
                # preferido, no la mostraba; Ash/SO2 si). (jun 2026)
                res = _zoom_res_label(used_zoom)
                if res:
                    ts_label += f" · {res}"
                flags = []
                if aviso_hires:
                    flags.append(aviso_hires)
                if used_ts != timestamps[0]:
                    flags.append("scan previo")
                # Aviso de zoom: sólo si el frame vino más grueso de lo que el producto
                # publica (`zoom_reducido`). Ash y SO2 topan en zoom 3 (bandas IR de
                # 2 km): marcarlos siempre dejaba el aviso encendido y nadie lo leía.
                if zoom_reducido(prod_id, used_zoom, ZOOM_VOLCAN):
                    flags.append("zoom reducido")
                if flags:
                    ts_label += " ⚠ " + ", ".join(flags)
            except Exception:
                ts_label = used_ts
    return img, ts_label



# ── Render por producto ──────────────────────────────────────────────

def _render_product(img: np.ndarray | None, bounds: dict, product_label: str,
                    volcan_lat: float, volcan_lon: float, volcan_name: str,
                    hotspots: list[HotSpot] | None = None,
                    show_wind: bool = False, wind_data: dict | None = None,
                    show_rings: bool = False,
                    height: int = 620, regla: bool = False):
    """Panel de un producto del volcan, dibujado en km alrededor del crater.

    Se arma en lon/lat (asi vienen imagen, hot spots y viento) y al final
    `dashboard.regla.figura_en_km` lo pasa entero al plano del crater: la
    barra de escala y la regla miden km sin convertir grados a mano.
    """
    from dashboard.regla import (activar_regla, agregar_barra_escala,
                                 figura_en_km, km_por_grado_lat,
                                 radios_anillos_km)

    radio_km = ((bounds["lat_max"] - bounds["lat_min"]) / 2
                * km_por_grado_lat(volcan_lat))
    fig = go.Figure()
    if img is not None:
        fig.add_layout_image(
            source=_array_to_data_url(img),
            xref="x", yref="y",
            x=bounds["lon_min"], y=bounds["lat_max"],
            sizex=bounds["lon_max"] - bounds["lon_min"],
            sizey=bounds["lat_max"] - bounds["lat_min"],
            sizing="stretch", layer="below",
        )

    # Anillos de distancia (debajo de marcadores y vientos)
    # Los radios siguen al encuadre: con 5-50 km fijos, a 3 grados de radio
    # quedaban apinados en el centro.
    if show_rings:
        for r_km in radios_anillos_km(radio_km):
            lats, lons = _circle_points(volcan_lat, volcan_lon, r_km)
            fig.add_trace(go.Scatter(
                x=lons, y=lats, mode="lines",
                line=dict(color="rgba(255,255,255,0.4)", width=1, dash="dot"),
                hoverinfo="skip", showlegend=False,
            ))
            # Etiqueta del radio en el lado este
            fig.add_annotation(
                x=lons[16], y=lats[16],   # ~ 90 grados (este)
                text=f"{r_km} km", showarrow=False,
                font=dict(color="rgba(255,255,255,0.7)", size=9),
                bgcolor="rgba(10,14,20,0.6)", borderpad=2,
            )

    # Triangulo crater
    fig.add_trace(go.Scatter(
        x=[volcan_lon], y=[volcan_lat], mode="markers",
        marker=volcano_marker("focus"),
        hovertemplate=f"<b>{volcan_name}</b><br>%{{x:.3f}}, %{{y:.3f}}<extra></extra>",
        showlegend=False,
    ))

    # Hotspots (solo si vinieron — en general solo sobre Ash)
    if hotspots:
        lats = [h.lat for h in hotspots]
        lons = [h.lon for h in hotspots]
        from dashboard.map_helpers import texto_frp, texto_temp
        labels = [f"{texto_temp(h)} · {texto_frp(h)}" for h in hotspots]
        fig.add_trace(go.Scatter(
            x=lons, y=lats, mode="markers",
            marker=dict(symbol="diamond", size=10, color="#ff3300",
                        line=dict(color="white", width=1)),
            text=labels, hoverinfo="text", showlegend=False,
        ))

    # Vectores de viento (solo en la primera columna por defecto)
    if show_wind and wind_data:
        from dashboard.map_helpers import texto_viento
        for level_id, level_label, color in WIND_LEVELS_VIZ:
            w = wind_data.get(level_id)
            if w is None:
                continue
            xs, ys = _wind_arrow_endpoints(volcan_lat, volcan_lon, w["u"], w["v"])
            fig.add_trace(go.Scatter(
                x=xs, y=ys, mode="lines",
                line=dict(color=color, width=3),
                hovertemplate=(
                    f"<b>{level_label}</b><br>"
                    f"{texto_viento(w)}<extra></extra>"
                ),
                showlegend=False,
            ))
            # Punta de flecha
            fig.add_trace(go.Scatter(
                x=[xs[1]], y=[ys[1]], mode="markers",
                marker=dict(symbol="arrow", size=14, color=color,
                            angle=float(np.degrees(np.arctan2(w["u"], w["v"]))),
                            line=dict(color="white", width=1)),
                hoverinfo="skip", showlegend=False,
            ))

    # constrain="domain" en AMBOS ejes: con scaleanchor y sin esto, el default
    # de Plotly es constrain="range" y ENSANCHA el rango para cumplir el aspecto,
    # ignorando el range que se pide aca. Con el contenedor angosto del primer
    # render la escena se dispara y no vuelve. (audit 2026-08-30)
    # El aspecto (1 km en x = 1 km en y) lo pone figura_en_km mas abajo; en
    # grados era scaleratio = 1/cos(lat).
    fig.update_xaxes(range=[bounds["lon_min"], bounds["lon_max"]],
                     showgrid=False, visible=False, constrain="domain")
    fig.update_yaxes(range=[bounds["lat_min"], bounds["lat_max"]],
                     showgrid=False, visible=False,
                     constrain="domain")
    fig.update_layout(
        title=dict(text=product_label, font=dict(size=13, color="#e0e0e0"), x=0.02),
        height=height, margin=dict(l=0, r=0, t=28, b=0),
        paper_bgcolor="#0a0e14", plot_bgcolor="#0a0e14",
    )
    if img is None:
        fig.add_annotation(
            text="Sin imagen disponible",
            xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False,
            font=dict(color="#7a8a9a", size=14),
        )
    figura_en_km(fig, volcan_lat, volcan_lon)
    agregar_barra_escala(fig, fig.layout.xaxis.range, fig.layout.yaxis.range)
    if regla:
        # Bajo 1 grado de radio un pixel vale menos de 1 km: un decimal.
        activar_regla(fig, decimales=1 if radio_km < 111 else 0)
    return fig


# ── Captura PNG ──────────────────────────────────────────────────────

def _load_font(size: int):
    """Carga una fuente con cobertura Unicode (acentos, ñ).

    Prueba varios paths comunes en Linux (Streamlit Cloud) y Windows.
    DejaVuSans tiene cobertura Unicode amplia y viene en casi cualquier
    sistema; arial.ttf solo en Windows. Fallback a default si todo falla.
    """
    from PIL import ImageFont
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",   # Streamlit Cloud
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "DejaVuSans.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "arial.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def _build_capture_png(volcan_name: str, volcan_lat: float, volcan_lon: float,
                       elevation: int, region: str,
                       product_imgs: list[tuple[str, np.ndarray | None, str]],
                       wind_data: dict, hotspots_txt: str,
                       generated_utc: datetime,
                       radius_deg: float = RADIUS_DEG, hotspots=None) -> bytes:
    """Compone una imagen A4-landscape con los 3 productos + header.

    Cada escena va en km iguales en los dos ejes, con triangulo y barra de
    escala, y los `hotspots` sobre Ash RGB: lo mismo que se ve en la grilla.

    No usa kaleido (evitamos dep ~80MB). Hace composite directo con PIL.
    Las imagenes de cada producto llenan el panel (no thumbnail tiny).
    """
    from PIL import Image, ImageDraw

    from dashboard.exports import (URL_APP, escena_en_km, partir_en_lineas,
                                   texto_png)
    bounds = {"lat_min": volcan_lat - radius_deg, "lat_max": volcan_lat + radius_deg,
              "lon_min": volcan_lon - radius_deg, "lon_max": volcan_lon + radius_deg}

    # Lienzo: 1800x1200 px (~A4 landscape 150 DPI)
    W, H = 1800, 1200
    canvas = Image.new("RGB", (W, H), color=(10, 14, 20))
    draw = ImageDraw.Draw(canvas)

    f_title = _load_font(38)
    f_sub = _load_font(22)
    f_small = _load_font(18)
    f_label = _load_font(24)

    # Header
    draw.text((40, 30), volcan_name, fill=(255, 102, 68), font=f_title)
    draw.text((40, 80),
              f"{region} · {volcan_lat:.3f}°, {volcan_lon:.3f}° · "
              f"elev {elevation} m",
              fill=(180, 180, 200), font=f_sub)
    # El ENCUADRE va impreso: el radio es ajustable, y sin el nadie puede decir
    # despues a que escena corresponde este PNG cuando aparece en un informe.
    wind_x = W - 620
    linea = (f"Captura UTC: {generated_utc.strftime('%Y-%m-%d %H:%M:%S')} · "
             f"Encuadre {etiqueta_encuadre(radius_deg)} · "
             f"Hot spots NOAA en el encuadre: {hotspots_txt}")
    for i, ln in enumerate(partir_en_lineas(draw, linea, f_small, wind_x - 80)):
        draw.text((40, 115 + 25 * i), ln, fill=(150, 160, 180), font=f_small)

    # Viento (esquina derecha)
    draw.text((wind_x, 30), "Viento GFS sobre el cráter",
              fill=(220, 220, 220), font=f_sub)
    y = 65
    if wind_data:
        from dashboard.map_helpers import niveles_sobre_cumbre, texto_viento
        for level_id, label, color_hex in WIND_LEVELS_VIZ:
            w = wind_data.get(level_id)
            color = tuple(int(color_hex[i:i+2], 16) for i in (1, 3, 5))
            if w:
                txt = f"{label}: {texto_viento(w)}"
            elif level_id not in niveles_sobre_cumbre(elevation):
                txt = f"{label}: bajo la cumbre, no se muestra"
            else:
                txt = f"{label}: sin dato"
            draw.text((wind_x, y), txt, fill=color, font=f_small)
            y += 28
    else:
        draw.text((wind_x, y), "(viento no solicitado: activa el toggle 💨)",
                  fill=(120, 120, 140), font=f_small)

    # 3 productos — calcular anchos para que llenen 95% del lienzo
    margin_x = 40
    gap = 25
    panel_w = (W - 2 * margin_x - 2 * gap) // 3   # ~573 px
    panel_h = 880
    x0 = margin_x
    y0 = 200

    # Area util para la imagen dentro del panel (despues del header del panel)
    inner_pad = 10
    label_h = 122  # header del panel (label + hora + resolucion y avisos)
    img_box_w = panel_w - 2 * inner_pad
    img_box_h = panel_h - label_h - inner_pad

    for i, (label, img_arr, ts_label) in enumerate(product_imgs):
        x = x0 + i * (panel_w + gap)
        # Fondo del panel
        draw.rectangle([x, y0, x + panel_w, y0 + panel_h],
                       fill=(15, 20, 28), outline=(50, 60, 80), width=2)
        # Header del panel
        draw.text((x + inner_pad, y0 + 8), label,
                  fill=(255, 102, 68), font=f_label)
        hora, detalle = partir_rotulo(ts_label)
        renglones = [ln for t in (hora, texto_png(detalle))
                     for ln in partir_en_lineas(draw, t, f_small, img_box_w)]
        for k, ln in enumerate(renglones):
            draw.text((x + inner_pad, y0 + 42 + 25 * k), ln,
                      fill=(140, 150, 170), font=f_small)
        # Imagen llenando area util preservando aspect ratio
        if img_arr is not None:
            img = escena_en_km(img_arr, bounds, (volcan_lat, volcan_lon),
                               caja=(img_box_w, img_box_h),
                               hotspots=hotspots if label == "Ash RGB" else None)
            new_w, new_h = img.size
            ix = x + inner_pad + (img_box_w - new_w) // 2
            iy = y0 + label_h + (img_box_h - new_h) // 2
            canvas.paste(img, (ix, iy))
        else:
            txt = "sin imagen disponible"
            tw = draw.textlength(txt, font=f_label)
            draw.text((x + (panel_w - tw) // 2, y0 + panel_h // 2),
                      txt, fill=(120, 120, 140), font=f_label)

    # Footer
    from src.process.vrp_nocturno import es_nocturno
    if es_nocturno(generated_utc, volcan_lat, volcan_lon):
        from dashboard.map_helpers import nota_geocolor_noche
        f_nota = _load_font(16)
        nota = "GeoColor: " + texto_png(nota_geocolor_noche(volcan_name))
        for i, ln in enumerate(partir_en_lineas(draw, nota, f_nota, W - 80)):
            draw.text((40, H - 112 + 22 * i), ln, fill=(200, 190, 150), font=f_nota)
    draw.text((40, H - 50),
              "GOES-19 · RAMMB/CIRA · NOAA FDCF · Open-Meteo GFS · "
              f"SERNAGEOMIN · {URL_APP}",
              fill=(100, 110, 130), font=f_small)
    draw.text((40, H - 25),
              "Imagen sin métricas automáticas. La interpretación queda al experto.",
              fill=(100, 110, 130), font=f_small)

    out = io.BytesIO()
    canvas.save(out, format="PNG", optimize=True)
    return out.getvalue()


# ── Render principal ─────────────────────────────────────────────────

def _config_plotly(regla: bool) -> dict:
    """Sin barra de herramientas, salvo con la regla: ahi deja SOLO el boton
    de borrar linea (se toca la linea y luego el boton). Sin el, las
    mediciones se acumulan hasta el proximo scan."""
    if regla:
        return {"displayModeBar": True, "modeBarButtons": [["eraseshape"]],
                "displaylogo": False, "responsive": True}
    return {"displayModeBar": False, "responsive": True}


def partir_rotulo(rotulo: str) -> tuple[str, str]:
    """(hora, resolución y avisos) del rótulo de `fetch_volcan_product`.

    El título del mapa se corta en el 2x2: la hora cabe, el resto va bajo el mapa.
    """
    cuerpo, _, aviso = rotulo.partition(" ⚠ ")
    partes = cuerpo.split(" · ")
    res = [p for p in partes if "km/px" in p]
    if aviso:
        res.append(f"⚠ {aviso}")
    return " · ".join(p for p in partes if "km/px" not in p), " · ".join(res)


@st.fragment(run_every=f"{RAMMB_REFRESH_S}s")
def _leyenda_sala_volcan(volcan_name: str, refresh_s: int, ahora=None,
                         radius_deg: float = RADIUS_DEG):
    """Fila de 3 leyendas de la pared `tv=volcan`, con la hora de la imagen más vieja.

    Fragment y no texto suelto: calculada una vez al abrir, la insignia decía "hace
    16 min" en verde para siempre mientras los mapas de abajo seguían cambiando. Mide
    lo dibujado (`fetch_volcan_product`, en caché) y no lo último publicado del Ash.
    """
    from dashboard.map_helpers import (AVISO_LUZ_VILLARRICA, render_compact_legend,
                                       render_scan_status_badge, separar_edad)
    from dashboard.views.zonas_fullscreen import _hora_de_rotulo, _mas_vieja
    from src.process.vrp_nocturno import es_nocturno
    v = get_volcano(volcan_name)
    if v is None:
        return
    ahora = ahora or datetime.now(timezone.utc)
    bounds = {"lat_min": v.lat - radius_deg, "lat_max": v.lat + radius_deg,
              "lon_min": v.lon - radius_deg, "lon_max": v.lon + radius_deg}
    horas = {}
    for p in GRID_PANELS_TV:
        img, rotulo = fetch_volcan_product(p["id"], v.name, v.lat, v.lon, bounds, ahora)
        rotulo, edad = separar_edad(rotulo)
        horas[p["label"]] = _hora_de_rotulo(rotulo, ahora, edad) if img is not None else None
    nombre, scan_dt = _mas_vieja(horas)
    insignia = (f"<span style='color:#aabbcc; font-size:0.78rem;'>La más vieja, {nombre}: "
                f"</span>" + render_scan_status_badge(scan_dt, refresh_s, now=ahora))
    luz_fija = v.name == "Villarrica" and es_nocturno(ahora, v.lat, v.lon)
    # Sale de GRID_PANELS_TV, la MISMA que recorre la grilla de abajo: dos literales
    # separados rotulaban un producto encima de otro ante cualquier reordenamiento.
    for i, (col, p) in enumerate(zip(st.columns(3), GRID_PANELS_TV)):
        with col:
            render_compact_legend(
                p["id"], height_px=34, tv=True,
                symbols=(("volcano", "hotspot", "rings")
                         if p["id"] == "eumetsat_ash" else ("volcano",)),
                extra_right=insignia if i == 2 else "",
                aviso=(AVISO_LUZ_VILLARRICA
                       if p["id"] == "geocolor" and luz_fija else ""),
            )


@st.fragment(run_every=f"{RAMMB_REFRESH_S}s")
def _panel_rammb(prod_id: str, label: str, recipe: str, volcan_name: str,
                 show_wind: bool, show_rings: bool, height: int,
                 radius_deg: float = RADIUS_DEG, show_legend: bool = True,
                 regla: bool = False):
    """Un panel RAMMB con su propio poll.

    NO recibe timestamp ni imagen por argumento: los args de un fragment con
    `run_every` quedan congelados en el ultimo full-rerun (ver
    live_viewer.py:564-575), asi que un `ts` pasado desde afuera nunca
    detectaria un scan nuevo. `fetch_volcan_product` consulta adentro, y su
    cache (TTL 7200 s por ts) evita la re-descarga.

    `show_legend=False` es para el slot `tv=volcan` del Modo Sala, que ya
    dibuja SU fila de 3 leyendas (una por columna, overlay `tv=True`) antes de
    llamar a la grilla. Prendida en los dos lados, la pared proyectada gastaba
    dos tiras identicas —~60 px de alto— en decir lo mismo, y ahi cada pixel
    es imagen de satelite que el operador no ve. Por defecto va PRENDIDA: los
    otros dos llamadores (Vista Operacional y sub-tab de Modo Guardia) no
    ponen ninguna leyenda propia.
    """
    v = get_volcano(volcan_name)
    if v is None:
        st.error(f"Volcan {volcan_name} no esta en el catalogo.")
        return

    bounds = {
        "lat_min": v.lat - radius_deg, "lat_max": v.lat + radius_deg,
        "lon_min": v.lon - radius_deg, "lon_max": v.lon + radius_deg,
    }
    now = datetime.now(timezone.utc)

    # Hot spots SOLO sobre Ash RGB: son el dato termico, y ponerlos en los tres
    # paneles triplica el ruido sin agregar informacion.
    hs = None
    if prod_id == "eumetsat_ash":
        hs, hs_dt = _hotspots_volcan_seguro(bounds["lat_min"], bounds["lat_max"],
                                            bounds["lon_min"], bounds["lon_max"])
        if not show_legend:
            # La pared va sin cabecera, que es la que avisa en las otras dos vistas.
            from dashboard.map_helpers import aviso_fdcf_html
            aviso = aviso_fdcf_html(hs_dt, now)
            if aviso:
                st.markdown(aviso, unsafe_allow_html=True)
    wind = _wind_at_volcano(v.lat, v.lon, v.elevation) if show_wind else {}

    from src.process.vrp_nocturno import es_nocturno
    geocolor_noche = prod_id == "geocolor" and es_nocturno(now, v.lat, v.lon)
    if show_legend:
        from dashboard.map_helpers import (AVISO_LUZ_VILLARRICA,
                                           render_compact_legend)
        render_compact_legend(
            prod_id, height_px=30,
            symbols=(("volcano",)
                     + (("hotspot",) if prod_id == "eumetsat_ash" else ())
                     + (("rings",) if show_rings else ())
                     + (("wind",) if (show_wind and wind) else ())),
            niveles_viento=tuple(wind),
            aviso=(AVISO_LUZ_VILLARRICA
                   if geocolor_noche and v.name == "Villarrica" else ""),
        )

    img, ts_label = fetch_volcan_product(
        prod_id, v.name, v.lat, v.lon, bounds, now)
    # La edad va bajo el mapa y no en su titulo: el panel se refresca cada
    # minuto, y una figura distinta borra las lineas trazadas con la regla.
    from dashboard.map_helpers import separar_edad
    titulo, edad = separar_edad(ts_label)
    titulo, detalle = partir_rotulo(titulo)
    st.plotly_chart(
        _render_product(img, bounds, f"{label} · {titulo}",
                        v.lat, v.lon, v.name,
                        hotspots=hs, show_wind=show_wind, wind_data=wind,
                        show_rings=show_rings, height=height, regla=regla),
        width='stretch',
        config=_config_plotly(regla),
        # El radio va en la key: dos renders del mismo volcan a radios
        # distintos son figuras distintas, y con la key compartida Plotly
        # reusaria el estado (zoom/pan) de la anterior.
        key=f"vgrid_{prod_id}_{volcan_name}_{radius_deg:.2f}",
    )
    if geocolor_noche:
        from dashboard.map_helpers import NOTA_GEOCOLOR_NOCHE, nota_geocolor_noche
        nota = nota_geocolor_noche(v.name)
        if show_legend:
            # La tira de arriba ya explica el celeste y las luces.
            nota = nota.removeprefix(NOTA_GEOCOLOR_NOCHE).strip()
        # En el gris del pie el aviso no se lee.
        recipe = (f"CIRA, infrarrojo de noche. "
                  f"<span style='color:#d8b45a;'>{nota}</span>")
    detalle_txt = f"<b style='color:#9aa8b6;'>{detalle}</b> · " if detalle else ""
    _edad_txt = (f"<b style='color:#9aa8b6;'>Scan hace {edad} min</b> · "
                 if edad is not None else "")
    st.markdown(
        f"<div style='font-size:0.7rem; color:#556; margin-top:-0.5rem;'>"
        f"{_edad_txt}{detalle_txt}{recipe}</div>",
        unsafe_allow_html=True,
    )


def etiqueta_sector_volcat(sector: str) -> str:
    """Rotulo del sector VOLCAT: cual es y con que resolucion de grilla.

    El operador tiene que saber si esta mirando un sector DEDICADO (250-500 m,
    solo Copahue, Calbuco y Planchon-Peteroa) o el REGIONAL que le toca por
    latitud, donde la pluma se ve mucho mas gruesa y la altura es mas incierta.
    Sin ese rotulo, una altura de sector regional se lee con la confianza de
    una de sector dedicado.

    La resolucion sale del nombre del sector, no de un literal: asi un sector
    nuevo (o el de 5 km de Argentina) no queda rotulado con un numero que no
    le corresponde.
    """
    from src.fetch.volcat_api import _REGIONAL_SECTORS

    nombre = sector.replace("_", " ")
    if sector not in _REGIONAL_SECTORS:
        return f"{nombre} (dedicado)"
    res = sector.rsplit("_", 2)[-2:]          # ("2", "km") / ("5", "km")
    return f"{nombre} (regional {' '.join(res)})"


@st.fragment(run_every=f"{VOLCAT_REFRESH_S}s")
def _panel_volcat(volcan_name: str, height: int,
                  radius_deg: float = RADIUS_DEG, regla: bool = False):
    """Panel VOLCAT: altura de pluma cuantitativa de SSEC/CIMSS.

    Reusa `zonas_fullscreen._render_volcat_zoom_tv` (import perezoso entre
    vistas, mismo patron que modo_guardia._mosaico_subtab): ese helper ya
    resuelve el sector, baja el frame y arma el plotly con las dos barras de
    color. Duplicarlo aca seria una tercera copia de la misma logica.

    Dos honestidades que el panel TIENE que mostrar:
    - Que sector esta usando (via `etiqueta_sector_volcat`). Solo Copahue,
      Calbuco y Planchon-Peteroa tienen sector dedicado; los otros 40 caen en
      un regional, donde la pluma se ve mucho mas gruesa y la altura es mas
      incierta.
    - Que el panel vacio es lo NORMAL, pero solo si hay cuadro: con SSEC
      caido la falta de dibujo no dice nada. Y que VOLCAT tambien pinta nubes.
    """
    from dashboard.map_helpers import render_compact_legend
    from src.fetch.volcat_api import resolve_volcat_sector

    v = get_volcano(volcan_name)
    if v is None:
        st.error(f"Volcan {volcan_name} no esta en el catalogo.")
        return

    sector, _instr = resolve_volcat_sector(v)
    render_compact_legend("volcat", height_px=30, symbols=("volcano",))
    # Las mismas dos llamadas (cacheadas) que hace _render_volcat_zoom_tv: el
    # pie tiene que saber si el cuadro esta antes de explicar que no haya dibujo.
    from dashboard.views.volcat_viewer import _volcat_latest_cached, _volcat_map_only
    try:
        meta = _volcat_latest_cached(sector, _instr, "Ash_Height")
        hay_cuadro = bool(meta and _volcat_map_only(
            meta["image_url"], meta.get("latlon_url"), meta.get("coords") or {}))
    except Exception:
        logger.exception("cuadro VOLCAT %s", sector)
        hay_cuadro = False
    pie = ("sin dibujo = VOLCAT no marcó nada en este cuadro: no es una falla y "
           "no descarta una pluma chica. También pinta nubes y polvo"
           if hay_cuadro else "no hay cuadro que mirar. No descarta ceniza")
    st.markdown(
        f"<div style='font-size:0.7rem; color:#7a8a9a; margin-bottom:0.2rem;'>"
        f"Sector <b>{etiqueta_sector_volcat(sector)}</b> · {pie}</div>",
        unsafe_allow_html=True,
    )

    from dashboard.views.zonas_fullscreen import _render_volcat_zoom_tv
    # en_km: la grilla lleva barra de escala y regla en los cuatro paneles.
    # El slot de sala que usa la misma funcion sin la grilla queda en grados.
    _render_volcat_zoom_tv(volcan_name, height=height, pad=radius_deg,
                           en_km=True, regla=regla)


# ── Tira de altura de tope (calculo propio) ──────────────────────────
#
# FICHA SDA (Nivel 1) — magnitud fisica calculada que se muestra al operador
#   Que decide: NADA por si sola. Muestra la altura de tope de la pluma de
#     ceniza estimada por tres retrievals propios (Wen-Rose corregido por
#     emisividad 11/12 um, BT-matching contra perfil GFS, y ACHA NOAA
#     interseccion mascara de ceniza BTD 11-12 um). La interpretacion y la
#     decision de alerta quedan en el geologo de turno.
#   Entradas: bandas L1b ABI C11/C14/C15 del scan (S3 noaa-goes19), perfil
#     vertical GFS (Open-Meteo), granulo ABI-L2-ACHA2KMF, hot spots FDCF.
#   Limite conocido y declarado en pantalla: solo mide pixeles con firma de ceniza
#     (BTD 11-12 um < -1 K). Una pluma tenue, opaca o de gas no la da, y eso no se
#     presenta como calma.
#   Trazabilidad: src/process/wen_rose_height.py, src/process/acha_plume_height.py,
#     src/process/scene.py (guards de "no reportar"), docs/FICHA_SDA_GOES.md.
#
# Costo REAL de una escena, medido contra S3 con cache frio (ago-2026):
# C11 25.8 MB / 35.4 s + C14 25.9 MB / 25.8 s + C15 25.6 MB / 28.7 s, mas el
# perfil GFS y el granulo ACHA. Va en pantalla ANTES de gastarlo.
ALTURA_COSTO_TXT = "~78 MB y ~90 s"

# El retrieval acota la ventana de descarga: la grilla puede pedir hasta 3 de
# radio y bajar esa ventana en tres bandas L1b multiplicaria el costo medido.
# Mismo tope que usa la pagina VOLCAT (volcat_viewer.py:867).
ALTURA_MAX_RADIUS_DEG = 1.5


@st.fragment
def _tira_altura_propia(volcan_name: str, radius_deg: float = RADIUS_DEG):
    """Altura de tope calculada por nosotros, debajo de la grilla.

    Es una TIRA y no un 5o panel: los otros cuatro son mapas y esto es un
    numero con su incertidumbre. Ademas la grilla se afino midiendo (4 en una
    fila que entran justo en 1080p); un quinto elemento devuelve el scroll que
    acabamos de sacar.

    Fragment SIN `run_every`: el fragment existe para que apretar el boton no
    re-renderice los cuatro mapas, no para auto-refrescar. El retrieval cuesta
    ALTURA_COSTO_TXT por escena, o sea ~11 GB/dia por usuario si se poleara a
    la cadencia de los otros paneles, casi siempre para concluir que no hay
    ceniza.

    DISPARO: automatico si hay hot spot NOAA FDCF en el encuadre (ya esta en
    memoria, cache 300 s, lo valida NOAA); boton explicito el resto del tiempo.
    Se descarto el gatillo por color (la fraccion de rojo del Ash RGB, en
    src/fetch/timeseries.py): medido sobre los 8 prioritarios SIN actividad da
    9.9-95.5% (mediana 76%) en este encuadre, asi que cualquier umbral absoluto
    dispara siempre o nunca.

    El hot spot detecta calor en el ENCUADRE, no pluma: una erupcion
    freatica (Villarrica, Chillan) puede dar columna de ceniza sin ninguno, y
    ese caso lo dispara el ojo del operador con el boton.
    """
    v = get_volcano(volcan_name)
    if v is None:
        return

    bounds = {
        "lat_min": v.lat - radius_deg, "lat_max": v.lat + radius_deg,
        "lon_min": v.lon - radius_deg, "lon_max": v.lon + radius_deg,
    }
    hotspots, hs_dt = _hotspots_volcan_seguro(bounds["lat_min"], bounds["lat_max"],
                                   bounds["lon_min"], bounds["lon_max"])

    st.markdown(
        "<div style='margin-top:0.6rem; padding-top:0.5rem; "
        "border-top:1px solid #223; font-size:0.85rem; color:#9aaabb;'>"
        "<b style='color:#e6edf3;'>Altura de tope · cálculo propio "
        "(INDICATIVO)</b> <span style='font-size:0.75rem;'>Wen-Rose + "
        "BT-matching + ACHA. La referencia sigue siendo VOLCAT.</span></div>",
        unsafe_allow_html=True,
    )

    key = f"altura_{volcan_name}_{radius_deg:.2f}"
    auto = bool(hotspots)
    if auto:
        from dashboard.map_helpers import aviso_altura_disparada
        st.caption(aviso_altura_disparada(hotspots, v.lat, v.lon))
    correr = auto or st.button(
        "Calcular altura de tope",
        key=f"btn_{key}",
        help=f"Baja las bandas L1b del scan, el gránulo ACHA y el perfil GFS, "
             f"y resuelve el tope por los tres métodos. Cuesta "
             f"{ALTURA_COSTO_TXT}. Sin hot spot no se dispara solo: una "
             f"erupción freática puede dar columna sin anomalía térmica.")

    if not correr:
        from dashboard.map_helpers import (aviso_altura_sin_disparo,
                                           crater_del_encuadre)
        st.caption(aviso_altura_sin_disparo(
            hs_dt, ALTURA_COSTO_TXT, crater=crater_del_encuadre(hotspots)))
        return

    # Import perezoso entre vistas (gotcha Streamlit Cloud, ver CLAUDE.md) y
    # ademas reuso deliberado: estos dos wrappers ya tienen el cache por cuño
    # de 10 min de la pagina VOLCAT, asi que abrir las dos vistas en el mismo
    # scan no baja las bandas dos veces.
    from dashboard.views.volcat_viewer import _acha_plume_cached, _wenrose_cached

    ahora = datetime.now(timezone.utc)
    # Cuño de 10 min: es la cadencia del Full Disk, asi que invalida el cache
    # justo cuando puede haber un scan nuevo y no antes.
    bucket = ahora.strftime("%Y%m%d%H") + str(ahora.minute // 10)
    r_ret = min(float(radius_deg), ALTURA_MAX_RADIUS_DEG)
    with st.spinner(f"Bajando bandas L1b + ACHA + perfil GFS "
                    f"({ALTURA_COSTO_TXT})..."):
        wr = _wenrose_cached(v.name, r_ret, bucket)
        acha = _acha_plume_cached(v.name, r_ret, bucket)

    _render_altura(v, wr, acha, r_ret)


def _render_altura(v, wr: dict | None, acha: dict | None,
                   radius_deg: float = RADIUS_DEG):
    """Presenta el resultado de los 3 metodos, igual que la pagina VOLCAT.

    Tres casos: no se pudo medir (nunca se lee como calma), no hay firma de
    ceniza (`mensaje_sin_ceniza`: que no haya firma no quiere decir que no haya
    pluma) o hay tope (`render_topes`: con pixeles, area, banda, confianza,
    avisos y la palabra INDICATIVO).
    """
    from dashboard.utils import fmt_both_long
    from dashboard.views.volcat_viewer import mensaje_sin_ceniza, render_topes

    if any(r and r.get("status") == "ok" for r in (wr, acha)):
        render_topes(v, wr, acha)
        return

    motivo = next((r.get("reason") or "fuente no disponible"
                   for r in (wr or {"status": "no_data"}, acha or {"status": "no_data"})
                   if r.get("status") == "no_data"), None)
    if motivo:
        st.warning(
            f"**No se pudo medir el tope** (no es lo mismo que no haya "
            f"pluma): {motivo}. Las fuentes del cálculo (S3 de NOAA y el perfil "
            "GFS) fallan de forma intermitente: reintenta en un momento. "
            "**Este panel NO descarta una columna eruptiva.**")
        return
    scan_dt = wr.get("scan_dt") or acha.get("scan_dt")
    st.info(mensaje_sin_ceniza(
        fmt_both_long(scan_dt) if scan_dt else "sin hora", radius_deg,
        int(wr.get("so2_px") or acha.get("so2_px") or 0),
        wr.get("so2_min") if wr.get("so2_min") is not None else acha.get("so2_min"),
        wr.get("descartado") or acha.get("descartado")))


@st.fragment(run_every=f"{RAMMB_REFRESH_S}s")
def _grid_header(volcan_name: str, show_wind: bool,
                 radius_deg: float = RADIUS_DEG, calor_nocturno: bool = False):
    """Cabecera: nombre, coords, viento, conteo de hot spots, hora de render,
    la señal VOLCAT del volcán (`dashboard/volcat_senal.py`) y, con
    `calor_nocturno=True`, el indicador nocturno de calor en el cráter debajo
    (`dashboard/calor_nocturno.py`, ficha SDA §A.8).

    Fragment aparte y liviano: se refresca al ritmo de RAMMB sin arrastrar el
    redibujo de los cuatro mapas.
    """
    v = get_volcano(volcan_name)
    if v is None:
        return
    bounds = {
        "lat_min": v.lat - radius_deg, "lat_max": v.lat + radius_deg,
        "lon_min": v.lon - radius_deg, "lon_max": v.lon + radius_deg,
    }
    now = datetime.now(timezone.utc)
    hotspots, hs_dt = _hotspots_volcan_seguro(bounds["lat_min"], bounds["lat_max"],
                                   bounds["lon_min"], bounds["lon_max"])
    from dashboard.map_helpers import estado_hotspots
    est_hs = estado_hotspots(hotspots, hs_dt, ahora=now)
    wind = _wind_at_volcano(v.lat, v.lon, v.elevation) if show_wind else {}
    wind_summary = ""
    if wind:
        from dashboard.map_helpers import niveles_sobre_cumbre, texto_viento
        bits = []
        for level_id, _label, _c in WIND_LEVELS_VIZ:
            w = wind.get(level_id)
            if w:
                bits.append(f"{level_id} {texto_viento(w)}")
            elif level_id not in niveles_sobre_cumbre(v.elevation):
                bits.append(f"{level_id} bajo la cumbre, no se muestra")
        if bits:
            wind_summary = " · " + " · ".join(bits)
    # Señal VOLCAT del volcán (nov-2026): va en la cabecera y no en el panel
    # VOLCAT porque es un estado del VOLCÁN, como el conteo de hot spots, y
    # porque una línea más en una sola columna desalinearía la fila de mapas.
    # Cuesta cero descargas: lee el mismo PNG que baja el panel VOLCAT.
    from dashboard.volcat_senal import html_senal, senal_volcat
    try:
        senal = senal_volcat(volcan_name, ahora=now)
    except Exception:
        logger.exception("senal VOLCAT %s", volcan_name)
        senal = {"estado": "no_disponible",
                 "motivo": "error interno al leer la señal"}
    if senal:
        # Mismo estado del cráter que ya usa el conteo de hot spots de arriba:
        # cero descargas. Con el cráter tapado, "sin detección" no va en verde.
        from dashboard.map_helpers import crater_vigente
        senal["crater"] = crater_vigente(hotspots, hs_dt, now)
    senal_html = html_senal(senal, compacto=True) if senal else ""
    # Calor nocturno en el cráter (ficha §A.8): debajo de VOLCAT y con su formato,
    # porque también es un estado del VOLCÁN y no del mapa. Apagado por defecto:
    # lo encienden el sub-tab Volcán del Modo Guardia y Vista Operacional, NO la
    # pared del Modo Sala (decisión de Nicolás, 23-11-2026). Cero descargas: lee
    # data/calor_nocturno.json, que pre-cocina el workflow calor_nocturno.yml.
    calor_html = ""
    if calor_nocturno:
        from dashboard.calor_nocturno import html_calor, senal_calor
        try:
            calor = senal_calor(volcan_name, ahora=now)
        except Exception:
            logger.exception("calor nocturno %s", volcan_name)
            calor = {"estado": "sin_dato",
                     "motivo": "error interno al leer el indicador"}
        calor_html = html_calor(calor, compacto=True)
    st.markdown(
        f"<div style='background:#0f1418; border-left:4px solid #ff6644; "
        f"padding:0.7rem 1rem; border-radius:4px; margin-bottom:0.8rem;'>"
        f"<div style='display:flex; justify-content:space-between; "
        f"align-items:center;'>"
        f"<div><span style='font-size:1.4rem; font-weight:800; color:#ff6644;'>"
        f"{v.name}</span> &nbsp;"
        f"<span style='color:#7a8a9a; font-size:0.85rem;'>"
        f"{v.region} · elev {v.elevation} m · {v.lat}°, {v.lon}°{wind_summary}"
        f"</span></div>"
        f"<div style='font-size:0.85rem; color:#9aaabb;'>"
        f"<span style='color:{est_hs['color']}; font-weight:700;'>"
        f"Hot spots {est_hs['valor']}</span> ({est_hs['detalle']}) · "
        f"Render {now.strftime('%H:%M:%S')} UTC / "
        f"{fmt_chile(now)}</div></div>"
        f"<div style='margin-top:0.35rem;'>{senal_html}</div>"
        + (f"<div style='margin-top:0.3rem;'>{calor_html}</div>"
           if calor_html else "")
        + "</div>",
        unsafe_allow_html=True,
    )


# ── Trazabilidad del encuadre ────────────────────────────────────────
#
# Con el radio ajustable (0.35-3 grados) dos capturas del MISMO minuto a radios
# distintos son indistinguibles por nombre y por contenido. Estas imagenes
# terminan en informes de un SDA: quien las mire despues tiene que poder decir
# a que encuadre corresponden sin volver al dashboard. Por eso el radio va en
# el nombre del archivo Y sobre-impreso en la imagen.
#
# Todo en ASCII a proposito: el label se dibuja con PIL sobre el PNG y tambien
# viaja como tag del GeoTIFF, y ahi los grados / mas-menos tipograficos
# dependen de que fuente encontro el sistema.

def etiqueta_encuadre(radius_deg: float) -> str:
    """Encuadre legible: medio-lado en grados y su equivalente en km.

    Los km importan mas que los grados para leer una pluma: 1 grado de latitud
    son ~111 km, y esa es la escala mental del turno.
    """
    return f"+/-{radius_deg:.2f} deg (~{radius_deg * 111:.0f} km)"


def sufijo_encuadre(radius_deg: float) -> str:
    """Fragmento del encuadre apto para nombre de archivo (r0p35)."""
    return "r" + f"{radius_deg:.2f}".replace(".", "p")


def _slug(texto: str) -> str:
    """Nombre de volcan -> token de archivo sin acentos ni espacios."""
    acentos = str.maketrans("áéíóúñÁÉÍÓÚÑ", "aeiounAEIOUN")
    limpio = texto.translate(acentos).lower().replace(" ", "-")
    return "".join(c for c in limpio if c.isalnum() or c in "-_")


@st.fragment(run_every=f"{RAMMB_REFRESH_S}s")
def _download_expander(v, radius_deg: float = RADIUS_DEG):
    """PNG + GeoTIFF por producto, en un expander CERRADO.

    Por que existe: antes de migrar a la grilla, el tab Volcan ofrecia este par
    de botones por producto, y es la unica via para llevar el encuadre de un
    volcan a QGIS. Al migrar se perdio.

    Por que cerrado: la grilla se mira en una emergencia. Seis botones sueltos
    abajo le comen alto a los mapas, que es lo que importa. Quien necesita el
    archivo lo abre.

    Por que solo los 3 de RAMMB: VOLCAT NO va. Su panel es un PNG que compone
    SSEC/CIMSS, no tenemos el array georreferenciado detras, y fabricarle un
    GeoTIFF seria inventar una georreferencia que no controlamos — un archivo
    que abre en QGIS y ubica la pluma donde nosotros supusimos, no donde SSEC
    la puso. Su PNG se baja de su propio panel, con su barra de color.

    Las imagenes salen de `fetch_volcan_product`, que las sirve de su cache
    (igual que `_capture_button`): abrir el expander no dispara descargas.

    Es un fragment con la cadencia de los paneles: sin eso, los archivos eran de
    la escena de cuando se abrio la pagina y no de la que esta en pantalla.
    """
    from dashboard.map_helpers import nota_geocolor_noche, separar_edad
    from src.process.vrp_nocturno import es_nocturno
    now = datetime.now(timezone.utc)
    bounds = {
        "lat_min": v.lat - radius_deg, "lat_max": v.lat + radius_deg,
        "lon_min": v.lon - radius_deg, "lon_max": v.lon + radius_deg,
    }
    encuadre = etiqueta_encuadre(radius_deg)
    with st.expander("⬇ Descargar por producto (PNG / GeoTIFF para QGIS)",
                     expanded=False):
        st.caption(
            f"Encuadre {encuadre} centrado en {v.name}. El PNG lleva el "
            "timestamp y el encuadre impresos; el GeoTIFF va limpio, "
            "georreferenciado en EPSG:4326."
        )
        for panel in GRID_PANELS_TV:
            img, ts_label = fetch_volcan_product(
                panel["id"], v.name, v.lat, v.lon, bounds, now)
            if img is None:
                st.caption(f"{panel['label']}: sin imagen disponible")
                continue
            # "(hace 4 min)" impreso en un archivo deja de ser cierto al rato.
            ts_label, _ = separar_edad(ts_label)
            if panel["id"] == "geocolor" and es_nocturno(now, v.lat, v.lon):
                ts_label += f" - {nota_geocolor_noche(v.name)}"
            download_buttons(
                img,
                bounds=bounds,
                centro=(v.lat, v.lon),
                base_filename=(
                    f"goes19_{panel['id']}_{_slug(v.name)}_"
                    f"{now.strftime('%Y%m%d_%H%M')}Z_"
                    f"{sufijo_encuadre(radius_deg)}"
                ),
                label_overlay=(f"GOES-19 {panel['label']} - {v.name} "
                               f"({encuadre}) - {ts_label}"),
                prod_label=panel["label"],
                # El radio entra en la key: dos radios son dos widgets. Si no,
                # Streamlit reusa el primero y el boton baja el encuadre viejo.
                key_prefix=(f"dlvg_{panel['id']}_{_slug(v.name)}_"
                            f"{sufijo_encuadre(radius_deg)}"),
            )


def _captura_png(v, show_wind: bool, radius_deg: float = RADIUS_DEG) -> bytes:
    """PNG con los 3 productos RAMMB + header, de la escena de ESTE instante.

    Re-pide las imagenes a `fetch_volcan_product`, que las sirve de su cache
    (TTL 7200 s por ts) — no hace falta compartir estado entre los fragments.
    VOLCAT queda fuera de la captura: su PNG se descarga aparte desde su propio
    panel, con su barra de color.
    """
    now = datetime.now(timezone.utc)
    bounds = {
        "lat_min": v.lat - radius_deg, "lat_max": v.lat + radius_deg,
        "lon_min": v.lon - radius_deg, "lon_max": v.lon + radius_deg,
    }
    hotspots, hs_dt = _hotspots_volcan_seguro(bounds["lat_min"], bounds["lat_max"],
                                   bounds["lon_min"], bounds["lon_max"])
    from dashboard.map_helpers import estado_hotspots
    est_hs = estado_hotspots(hotspots, hs_dt, ahora=now)
    wind = _wind_at_volcano(v.lat, v.lon, v.elevation) if show_wind else {}
    captured = []
    for panel in GRID_PANELS_TV:
        img, ts_label = fetch_volcan_product(
            panel["id"], v.name, v.lat, v.lon, bounds, now)
        captured.append((panel["label"], img, ts_label))
    return _build_capture_png(
        v.name, v.lat, v.lon, v.elevation, v.region,
        captured, wind, f"{est_hs['valor']} ({est_hs['detalle']})",
        now, radius_deg, hotspots=hotspots,
    )


@st.fragment(run_every=f"{RAMMB_REFRESH_S}s")
def _capture_button(v, show_wind: bool, radius_deg: float = RADIUS_DEG):
    """Boton de captura PNG. La imagen se arma AL APRETAR (`_captura_png`).

    Antes se armaba al dibujar la pagina y "este momento" traia un scan mas viejo
    que el de los paneles, que se refrescan solos. El fragment solo mantiene al dia
    la hora del nombre del archivo.
    """
    now = datetime.now(timezone.utc)
    st.download_button(
        label="📸 Descargar captura PNG (este momento)",
        data=lambda: _captura_png(v, show_wind, radius_deg),
        # El encuadre va en el nombre: dos capturas del mismo minuto a
        # radios distintos no pueden pisarse en la carpeta de descargas.
        file_name=(f"{_slug(v.name)}_{now.strftime('%Y%m%d_%H%M')}_UTC_"
                   f"{sufijo_encuadre(radius_deg)}.png"),
        mime="image/png",
        width='stretch',
        # Sin rerun: el de fabrica borraba de la pantalla la altura calculada.
        on_click="ignore",
        key=f"captura_{_slug(v.name)}_{sufijo_encuadre(radius_deg)}",
    )


def _resolve_per_row(per_row: int | None, fullscreen: bool) -> int:
    """Cuantas columnas usa la grilla cuando el llamador no lo dice.

    EL LAYOUT DEPENDE DEL ENCUADRE DISPONIBLE, NO DEL GUSTO. La escena es
    CUADRADA (±radio en lat y lon), asi que en una pantalla 16:9 la dimension
    que escasea es el ALTO. Dos filas lo parten en dos: medido a 1920x1080, la
    imagen quedaba en ~245 px de lado con ~700 px de ancho VACIO al costado de
    cada panel. Cuatro columnas gastan el ancho, que es lo que sobra, y la
    imagen sube a ~462 px de lado — 2.1x mas grande, que es justo el objetivo
    (ver mejor la anomalia).

    En modo normal hay sidebar y el ancho baja a ~1400 px: ahi las cuatro
    columnas quedan mas chicas que el 2x2 (~350 contra 380 px de lado) y el
    2x2 vuelve a ganar.

    Un `per_row` explicito se respeta tal cual: el slot de sala pide 3 porque
    su leyenda de 3 columnas la arma el llamador.
    """
    if per_row is not None:
        return per_row
    return 4 if fullscreen else 2


def _panel_height(fullscreen: bool, filas: int) -> int:
    """Alto inicial en px de cada figura Plotly de la grilla.

    En fullscreen el alto final lo pone el CSS, pero Plotly necesita arrancar
    con uno: si arranca muy bajo, el primer paint se ve achatado hasta que
    `responsive` lo refita.

    UNA fila es el slot de sala: no reparte la ventana con nadie y conserva el
    alto historico. DOS o mas filas se reparten el alto, asi que cada panel
    arranca mas bajo.
    """
    if not fullscreen:
        return PANEL_HEIGHT_NORMAL
    return PANEL_HEIGHT_TV_ROW if filas <= 1 else PANEL_HEIGHT_FULLSCREEN


def _inject_fullscreen_css(filas: int, con_cabecera: bool = True,
                           con_leyenda: bool = True) -> None:
    """CSS que hace que la grilla ocupe la ventana del operador.

    POR QUE: el pedido de operaciones fue "que ocupen todo el espacio que
    puedan". Un alto fijo en px no puede cumplirlo — el servidor no sabe si
    enfrente hay un portatil o la pared de la sala. Medido a 1920x1080, la
    segunda fila arrancaba en y=1258: el operador veia 2 de 4 productos sin
    scrollear. Mismo patron que el grid de 4 zonas del Modo Sala.

    Dos cosas separadas:
    1. El alto por panel = (ventana - cromo) / filas. Va acotado a los
       contenedores CON KEY de la grilla (`st-key-vgrid_*`,
       `st-key-tvvolcatzoom_*`) y NO a todo `stPlotlyChart`: en Vista
       Operacional los tabs Nacional y Zona estan en el DOM aunque esten
       ocultos, y un selector global les cambiaria el alto de sus mapas.
    2. Achicar el cromo, que era la mayor parte del problema (~697 px antes
       de la primera imagen). Se esconde SOLO lo que no se lee proyectado —
       la guia de interpretacion y el titulo decorativo — y se comprimen los
       gaps de 16 px entre bloques. Nada de esto saca funcionalidad: fuera de
       fullscreen la vista queda igual.
    """
    base = GRID_CHROME_PAGE_PX if con_cabecera else GRID_CHROME_TV_PX
    alto = (f"calc((100vh - {base + _row_chrome_px(con_leyenda) * filas}px)"
            f" / {filas})")
    st.markdown(
        f"""
        <style>
          /* 1) cromo que no se lee en una pared proyectada */
          [data-testid="stExpander"], .main-header {{ display: none !important; }}
          /* los gaps de Streamlit suman >100 px antes del primer panel */
          [data-testid="stVerticalBlock"] {{ gap: 0.4rem !important; }}
          /* 2) la ventana repartida entre las filas que haya */
          /* La cadena ENTERA: el contenedor con key, el frame de pantalla
             completa y el chart. Streamlit le clava al contenedor el alto que
             pidio la figura, asi que achicar solo el chart deja un hueco del
             alto viejo y la segunda fila igual arranca bajo el fold. */
          [class*="st-key-vgrid_"],
          [class*="st-key-vgrid_"] [data-testid="stFullScreenFrame"],
          [class*="st-key-vgrid_"] [data-testid="stPlotlyChart"],
          [class*="st-key-vgrid_"] [data-testid="stPlotlyChart"] > div,
          [class*="st-key-tvvolcatzoom_"],
          [class*="st-key-tvvolcatzoom_"] [data-testid="stFullScreenFrame"],
          [class*="st-key-tvvolcatzoom_"] [data-testid="stPlotlyChart"],
          [class*="st-key-tvvolcatzoom_"] [data-testid="stPlotlyChart"] > div {{
            height: {alto} !important;
            min-height: 180px !important;
          }}
          /* Streamlit le pone `flex: 0 0 460px` al contenedor con key, y en
             una columna flex el flex-basis GANA sobre height: sin esto el
             hueco del alto viejo queda igual y la 2a fila sigue bajo el
             fold, aunque el chart de adentro ya mida bien. */
          [class*="st-key-vgrid_"],
          [class*="st-key-tvvolcatzoom_"] {{
            flex: 0 0 {alto} !important;
          }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def volcan_grid(volcan_name: str, show_wind: bool = False,
                show_rings: bool = False, enable_capture: bool = False,
                fullscreen: bool = False, panels: list | None = None,
                per_row: int | None = None, show_header: bool = True,
                radius_deg: float = RADIUS_DEG, show_legend: bool = True,
                mostrar_altura: bool = False, regla: bool = False,
                mostrar_calor_nocturno: bool = False):
    """Grilla de productos del volcan, todos a la vez.

    FUENTE UNICA de esta vista — la usan el sub-tab Volcan del Modo Guardia,
    el tab Volcan de Vista Operacional y el slot `tv=volcan` del Modo Sala.
    No duplicarla.

    NO lleva @st.fragment: Streamlit no permite fragments anidados y los
    paneles de adentro ya son fragments, cada uno con su cadencia. Este nivel
    solo compone, y se re-ejecuta en el full-rerun (cambio de volcan o toggle).

    El layout sale de `_resolve_per_row`: 4 en una fila en fullscreen, 2x2 en
    modo normal. Depende del encuadre disponible, no del gusto — la escena es
    cuadrada, asi que en 16:9 lo que escasea es el alto y apilar filas parte
    justo la dimension que falta.

    `panels` y `per_row` existen para el MODO SALA, que se proyecta en la sala
    de turno con su propia leyenda de 3 columnas armada por el llamador. Ese
    slot sigue con los 3 RAMMB en una fila y en SU orden (Ash primero):
    cambiarle el layout por debajo le desalinearia la leyenda.
    `show_header=False` ahi mismo, porque el rotador TV ya pone su cabecera, y
    `show_legend=False` por lo mismo: la sala arma su fila de 3 leyendas antes
    de llamar aca, y prendidas en los dos lados la pared gastaba dos tiras
    identicas en decir lo mismo. Solo llega a `_panel_rammb`: `_panel_volcat`
    no lo recibe porque el unico llamador que apaga leyendas es el slot de
    sala, y ese usa `GRID_PANELS_TV`, que NO incluye VOLCAT — darle el flag
    seria un parametro que nadie puede poner en False.

    `radius_deg` lo ajusta la Vista Operacional: una pluma de ceniza en
    emergencia viaja cientos de km y a RADIUS_DEG (~38 km) se sale del cuadro
    a los pocos minutos. Va a los CUATRO paneles y a la cabecera desde aca —
    si un solo lugar se quedara con la constante, ese panel encuadraria
    distinto y la grilla dejaria de leerse como una sola escena.

    `mostrar_altura` agrega la TIRA de altura de tope propia debajo de los
    mapas. Default False A PROPOSITO: la enciende quien la puede atender. La
    prenden Vista Operacional y el sub-tab Volcan del Modo Guardia, que tienen
    un operador delante; el slot `tv=volcan` del Modo Sala NO, porque se
    proyecta 24/7 sin nadie mirando y ahi una descarga de ALTURA_COSTO_TXT
    disparada sola por un hot spot no la ve venir nadie.

    `mostrar_calor_nocturno` agrega a la cabecera el indicador nocturno de
    calor en el cráter (ficha SDA §A.8). Default False por la misma razón que
    la altura: lo encienden el sub-tab Volcán del Modo Guardia y Vista
    Operacional; el slot `tv=volcan` del Modo Sala no (y además va sin
    cabecera).
    """
    v = get_volcano(volcan_name)
    if v is None:
        st.error(f"Volcan {volcan_name} no esta en el catalogo.")
        return

    panels = GRID_PANELS if panels is None else panels
    per_row = _resolve_per_row(per_row, fullscreen)
    filas = [panels[i:i + per_row] for i in range(0, len(panels), per_row)]
    height = _panel_height(fullscreen, len(filas))
    # En fullscreen el alto lo reparte el CSS entre las filas que haya: es la
    # unica forma de "ocupar la ventana" sin saber cuanto mide (mismo patron
    # que el grid de 4 zonas del Modo Sala, modo_guardia.py). `show_header`
    # distingue la pagina (que arrastra tabs y toolbars) de la sala (que no
    # tiene nada arriba).
    if fullscreen:
        _inject_fullscreen_css(len(filas), con_cabecera=show_header,
                               con_leyenda=show_legend)
    if show_header:
        _grid_header(volcan_name, show_wind, radius_deg=radius_deg,
                     calor_nocturno=mostrar_calor_nocturno)

    for fila in filas:
        cols = st.columns(per_row)
        for col, panel in zip(cols, fila):
            with col:
                if panel["kind"] == "volcat":
                    _panel_volcat(volcan_name, height=height,
                                  radius_deg=radius_deg, regla=regla)
                else:
                    _panel_rammb(panel["id"], panel["label"], panel["recipe"],
                                 volcan_name, show_wind, show_rings, height,
                                 radius_deg=radius_deg,
                                 show_legend=show_legend, regla=regla)

    # Fijo y para todos los llamadores, también la pared de la sala: antes sólo
    # estaba en la ayuda de la regla.
    from src.process.parallax import texto_corrimiento
    st.markdown(
        f"<div style='font-size:0.75rem; color:#9aaabb; margin-top:0.2rem;'>"
        f"↓ {texto_corrimiento(v)}</div>",
        unsafe_allow_html=True,
    )

    # Debajo de los mapas, no como quinto panel: la grilla se afino midiendo
    # (4 en una fila que entran justo en 1080p) y un quinto elemento devuelve
    # el scroll. Ademas no es del mismo tipo — los cuatro son mapas y esto es
    # un numero con su incertidumbre.
    if mostrar_altura:
        _tira_altura_propia(volcan_name, radius_deg=radius_deg)

    if enable_capture:
        _capture_button(v, show_wind, radius_deg=radius_deg)
        # Debajo de la captura compuesta: el archivo por producto, incluido el
        # GeoTIFF que se usa para analizar el evento en QGIS.
        _download_expander(v, radius_deg=radius_deg)

    st.markdown(
        "<div style='text-align:center; color:#445566; font-size:0.75rem; "
        "margin-top:1rem; padding-top:0.5rem; border-top:1px solid #223;'>"
        "<i>Sin métricas automáticas: el dashboard muestra el dato. "
        "La interpretacion queda al experto.</i></div>",
        unsafe_allow_html=True,
    )


def render():
    st.markdown(
        """
        <style>
          [data-testid="stHeader"] { background: rgba(0,0,0,0); height: 0; }
          .block-container { padding-top: 1rem !important; padding-bottom: 1rem !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div style='display:flex; align-items:center; justify-content:space-between; "
        "padding-bottom:0.6rem; border-bottom:2px solid #223; margin-bottom:0.8rem;'>"
        "<div style='font-size:1.5rem; font-weight:800; color:#ff6644;'>"
        "🛡 MODO GUARDIA: VOLCÁN</div>"
        "<div style='font-size:0.85rem; color:#7a8a9a;'>"
        "Zoom volcan · 4 productos a la vez · GOES-19</div></div>",
        unsafe_allow_html=True,
    )

    # Toolbar: selector + 3 toggles + boton de captura
    cols = st.columns([2, 1, 1, 1, 1])
    with cols[0]:
        volcan = st.selectbox(
            "Volcan",
            options=PRIORITY_VOLCANOES,
            index=PRIORITY_VOLCANOES.index(DEFAULT_VOLCANO)
            if DEFAULT_VOLCANO in PRIORITY_VOLCANOES else 0,
            label_visibility="collapsed",
            key="modoguardiavolcan_selector",
        )
    with cols[1]:
        show_wind = st.toggle(
            "💨 Viento",
            value=False,
            help="Vectores GFS en 300/500/850 hPa sobre el crater. "
                 "Cache 1h.",
            key="mgv_wind",
        )
    with cols[2]:
        show_rings = st.toggle(
            "⊙ Anillos",
            value=False,
            help="Anillos de distancia 5/10/25/50 km desde el crater. "
                 "Calibra el ojo para estimar tamaños.",
            key="mgv_rings",
        )
    with cols[3]:
        enable_capture = st.toggle(
            "📸 Captura",
            value=False,
            help="Mostrar boton de descarga PNG con header de timestamp + "
                 "coords + viento. Util para mandar a colega o adjuntar a informe.",
            key="mgv_capture",
        )
    with cols[4]:
        st.markdown(
            "<div style='font-size:0.7rem; color:#556; padding-top:0.5rem;'>"
            f"RAMMB {RAMMB_REFRESH_S}s · VOLCAT {VOLCAT_REFRESH_S}s</div>",
            unsafe_allow_html=True,
        )

    volcan_grid(volcan, show_wind, show_rings, enable_capture,
                fullscreen=st.query_params.get("fullscreen") == "1")
