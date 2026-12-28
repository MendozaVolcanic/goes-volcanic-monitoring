"""Vista 4 Zonas Full Screen — máxima densidad visual.

Las 4 zonas volcánicas (Norte, Centro, Sur, Austral) en grilla 2×2,
ocupando toda la pantalla. Selector de producto único para las 4.

Diseño:
- Header mínimo: titulo + selector producto + status banner
- CSS oculta el padding default de Streamlit
- Cada zona es un mapa de ~700 px de altura
- 2x2 grid → uso pantalla casi total

Caso de uso: barrer las 4 zonas en paralelo, comparar evolución entre
norte y sur, ver dispersión de plumas a escala continental.

Filosofía: como Modo Guardia pero con MAS densidad visual y solo Chile,
sin distractores.
"""

import logging
import re
from datetime import datetime, timedelta, timezone

import numpy as np
import plotly.graph_objects as go
import streamlit as st

try:
    from dashboard.map_helpers import add_chile_border, draw_volcano_marker_pil
    from dashboard.style import volcano_marker
    from dashboard.utils import fmt_chile, parse_rammb_ts
    from src.config import VOLCANIC_ZONES
    from src.fetch.goes_fdcf import HotSpot, fetch_latest_hotspots
    from src.fetch.rammb_slider import (
        fetch_frame_robust_detallado, get_latest_timestamps, ZOOM_ZONE,
    )
    from src.volcanos import CATALOG, PRIORITY_VOLCANOES
except Exception:
    # Streamlit Cloud hot-reload race condition: retry import dentro de funciones.
    # Si esto se ejecuta, hay un bug — log y reraise para que Streamlit muestre el error.
    import logging as _logging
    _logging.exception("Cross-package import fallo top-level — gotcha Streamlit Cloud")
    raise

logger = logging.getLogger(__name__)

REFRESH_SECONDS = 60
ROTATION_SECONDS = 15

PRODUCT_OPTIONS = {
    "eumetsat_ash": "Ash RGB",
    "geocolor": "GeoColor",
    "jma_so2": "SO2 RGB",
}
PRODUCT_LIST = list(PRODUCT_OPTIONS.keys())

ZONE_LABELS = {
    "norte":   "Zona Norte",
    "centro":  "Zona Centro",
    "sur":     "Zona Sur",
    "austral": "Zona Austral",
}

ZONE_COLORS = {
    "norte":   "#CC3311",
    "centro":  "#EE7733",
    "sur":     "#009988",
    "austral": "#0077BB",
}


@st.cache_data(ttl=30, show_spinner=False)
def _recent_ts(product: str, n: int = 3) -> list[str]:
    return get_latest_timestamps(product, n=n)


@st.cache_data(ttl=300, show_spinner=False)
def _hotspots_zone(zone_key: str) -> tuple[list[HotSpot], datetime | None]:
    bounds = VOLCANIC_ZONES[zone_key]
    # Sin `except Exception: return [], None`. Eso hacia dos cosas malas a la
    # vez: presentaba un fallo de S3 como "sin hot spots" en la pared que se
    # proyecta 24/7, y como esta funcion esta cacheada 5 min, el fallo quedaba
    # congelado y se salteaba el scan siguiente. `hotspots_verificados` lanza,
    # y una funcion cacheada que lanza no memoriza nada. (audit 2026-08-30)
    from dashboard.map_helpers import (filter_hotspots_near_volcanoes,
                                       hotspots_verificados)
    hs, dt = hotspots_verificados(
        *fetch_latest_hotspots(bounds=bounds, hours_back=1))
    return filter_hotspots_near_volcanoes(hs), dt


class _NoMemorizar(Exception):
    """Lleva un resultado que sirve ahora pero no debe quedar en caché.

    `st.cache_data` no guarda una llamada que lanza. Sin esto, un tile que no
    bajó quedaba 15 minutos congelado como imagen de la zona, aunque RAMMB
    respondiera al tick siguiente.
    """


def _sin_memorizar_fallas(cacheada, *args):
    """Llama a una función cacheada y rescata el resultado de `_NoMemorizar`."""
    try:
        return cacheada(*args)
    except _NoMemorizar as e:
        return e.args[0]


def _zone_frame(product: str, timestamps: tuple, zone_key: str, uniform: bool):
    """(img, ts_usado, zoom_usado, sin_dato) de una zona."""
    return _sin_memorizar_fallas(_zone_frame_cached, product, timestamps,
                                 zone_key, uniform)


@st.cache_data(ttl=900, show_spinner=False)
def _zone_frame_cached(product: str, timestamps: tuple, zone_key: str,
                       uniform: bool):
    """Frame RGB de una zona, CACHEADO (imagen ya reproyectada).

    fetch_frame_robust NO está cacheado: cada aparición del slot re-descargaba
    (~12s frío) y re-reproyectaba (~2s) las 4 zonas. Acá cacheamos el resultado
    keyed por (product, timestamps, zona, uniform). Como `timestamps` incluye
    el último scan (via _recent_ts, ttl 30s), la cache se invalida sola cuando
    llega un scan nuevo -> sin staleness. Repetidas apariciones = instantáneas.
    """
    bounds = (_uniform_aspect_bounds()[zone_key] if uniform
              else VOLCANIC_ZONES[zone_key])
    out = fetch_frame_robust_detallado(
        product, list(timestamps), bounds,
        zoom_preferred=ZOOM_ZONE, zoom_fallback=ZOOM_ZONE - 1)
    if out[0] is None or out[3]:
        raise _NoMemorizar(out)
    return out


def _array_to_data_url(arr):
    # Lazy import (gotcha Streamlit Cloud — ver CLAUDE.md).
    from dashboard.map_helpers import array_to_data_url
    return array_to_data_url(arr)



def _zone_fig(img: np.ndarray | None, zone_key: str, label: str,
              hotspots: list[HotSpot], height: int = 720,
              show_volcanoes: bool = True, time_label: str = "",
              bounds_override: dict | None = None):
    # bounds_override: bounds custom (ej. los de aspect UNIFORME del TV, para
    # que las 4 zonas se vean del mismo tamano). Si None, usa la zona estandar.
    bounds = bounds_override or VOLCANIC_ZONES[zone_key]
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

    # Volcanes en la zona como triangulos + labels
    if show_volcanoes:
        zone_volcs = [v for v in CATALOG
                      if bounds["lat_min"] <= v.lat <= bounds["lat_max"]
                      and bounds["lon_min"] <= v.lon <= bounds["lon_max"]
                      and v.zone != "test"]
        if zone_volcs:
            fig.add_trace(go.Scatter(
                x=[v.lon for v in zone_volcs],
                y=[v.lat for v in zone_volcs],
                mode="markers+text",
                marker=volcano_marker("zone"),
                text=[v.name for v in zone_volcs],
                textposition="middle right",
                textfont=dict(size=9, color="rgba(255,255,255,0.85)"),
                hovertext=[f"<b>{v.name}</b><br>{v.elevation:,} m" for v in zone_volcs],
                hoverinfo="text", showlegend=False,
            ))

    # Hot spots NOAA FDCF
    if hotspots:
        from dashboard.map_helpers import texto_frp, texto_temp
        labels_hs = [f"{texto_temp(h)} · {texto_frp(h)} ({h.confidence})"
                     for h in hotspots]
        fig.add_trace(go.Scatter(
            x=[h.lon for h in hotspots],
            y=[h.lat for h in hotspots],
            mode="markers",
            marker=dict(symbol="diamond", size=12, color="#ff3300",
                        line=dict(color="white", width=1)),
            text=labels_hs, hoverinfo="text", showlegend=False,
        ))

    # Frontera de Chile (overlay)
    add_chile_border(fig)

    # Aspect ratio correcto en km (mismo fix que modo_guardia_volcan)
    cos_lat = max(0.1, float(np.cos(np.radians(
        (bounds["lat_min"] + bounds["lat_max"]) / 2
    ))))
    # constrain="domain": CLAVE para llenar el espacio. Con scaleanchor (aspecto
    # bloqueado) + un contenedor de otra proporcion, el solver de Plotly por
    # default ENCOGE el area de datos y la centra (quedaba 215x489 en una caja
    # de 380x689 = 56% ancho / 70% alto desperdiciado). Con constrain="domain"
    # Plotly llena el 100% de la dimension mayor (altura) y centra en la otra.
    # Combinado con bounds de aspecto UNIFORME (todas las zonas 0.439), las 4
    # quedan ~302x689: identicas entre si Y +40% mas grandes. (2026-06-08)
    fig.update_xaxes(range=[bounds["lon_min"], bounds["lon_max"]],
                     showgrid=False, visible=False, constrain="domain")
    fig.update_yaxes(range=[bounds["lat_min"], bounds["lat_max"]],
                     showgrid=False, visible=False,
                     scaleanchor="x", scaleratio=1.0 / cos_lat,
                     constrain="domain")
    # Title como annotation EN COORDS DE DATOS para no perder pixeles
    # arriba del plot. Igual estrategia que mosaico — scaleanchor empuja
    # paper-anchored al espacio negro afuera.
    # Label de zona + hora (UTC/local) debajo, en una sola annotation con
    # fondo para que se lea sobre la imagen.
    # time_label ya trae su propio estilo (horas grandes/blancas + resolucion);
    # no lo envolvemos en un span chico para que DESTAQUE. (jun 2026)
    _txt = f"<b>{label}</b>"
    if time_label:
        _txt += f"<br>{time_label}"
    fig.add_annotation(
        x=bounds["lon_min"], y=bounds["lat_max"],
        xref="x", yref="y",
        text=_txt, showarrow=False, align="left",
        font=dict(size=15, color=ZONE_COLORS[zone_key]),
        bgcolor="rgba(0,0,0,0.72)", borderpad=5,
        xanchor="left", yanchor="top",
        xshift=4, yshift=-4,
    )
    fig.update_layout(
        height=height, margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="#0a0e14", plot_bgcolor="#0a0e14",
        # autosize=True: en conjunto con config={"responsive": True}
        # hace que plotly se auto-ajuste cuando el iframe es resizeado
        # via CSS (caso TV mode con `height: calc(100vh - 56px)`).
        autosize=True,
    )
    if img is None:
        fig.add_annotation(text="Sin imagen", xref="paper", yref="paper",
                           x=0.5, y=0.5, showarrow=False,
                           font=dict(color="#7a8a9a", size=14))
    return fig


# ── FEATURE FLAG: modo de render de VOLCAT por zona ──────────────────
# "ssec_overlay"   = imagen SSEC tal cual (con su titulo, grilla y TODOS
#                    los volcanes del overlay de SSEC). Es el despliegue
#                    "clasico" (muchos volcanes). ACTIVO por defecto.
# "plotly_volcanes"= render propio con plotly: mapa recortado (sin titulo
#                    ni colorbar) + SOLO nuestros volcanes (los mismos que
#                    las RGB) + frontera de Chile. Mas limpio y consistente.
#
# Para cambiar de modo basta editar esta constante y redeployar — ambos
# renders conviven en el codigo. (mayo 2026)
VOLCAT_TV_RENDER = "ssec_overlay"

# Encuadre (rango de ejes) por zona VOLCAT — ajustado a la franja chilena
# para no mostrar tanto oceano. La imagen SSEC cubre mas area; plotly hace
# zoom a estos bounds. 'Sur' extiende hasta austral (Chile_South lo cubre).
VOLCAT_VIEW = {
    "Norte":  {"lat_min": -28.0, "lat_max": -15.5, "lon_min": -71.5, "lon_max": -66.5},
    "Centro": {"lat_min": -39.0, "lat_max": -28.0, "lon_min": -73.0, "lon_max": -68.0},
    "Sur":    {"lat_min": -56.0, "lat_max": -36.0, "lon_min": -77.0, "lon_max": -70.0},
}

# ── VOLCAT en 4 zonas (igualar el grid RGB Norte/Centro/Sur/Austral) ──
# VOLCAT_ZONAS_4=True  -> 4 columnas. 'Sur' se ACOTA a -46..-36 y 'Austral'
#   toma la franja -56..-46 (ambos del sector Chile_South, recorte distinto via
#   view-bounds). Render por RECORTE georef (plotly), para que Austral != Sur.
# VOLCAT_ZONAS_4=False -> comportamiento previo: 3 zonas con el render que diga
#   VOLCAT_TV_RENDER (ssec_overlay clasico por defecto). Flag de revert. (jun 2026)
#
# REACTIVADO con corrección geográfica (jun 2026): el primer intento cortaba mal
# porque Sur y Austral usaban el MISMO sector Chile_South — que NO cubre los
# volcanes sur (Villarrica -39, Llaima -38 están en Chile_CENTRAL, que llega a
# -46). Ahora cada zona usa el sector que de verdad la cubre (ZONE_TO_SECTOR_4)
# y el encuadre (VOLCAT_VIEW_4) cae DENTRO de los datos del sector -> sin cortes
# feos ni vacíos, y Sur≠Austral. Extents reales medidos:
#   Chile_North   lat[-30.3,-16.3]  Chile_Central lat[-46.3,-32.3]
#   Chile_South   lat[-54.2,-40.3]
VOLCAT_ZONAS_4 = True

VOLCAT_VIEW_4 = {
    # Norte: sector Chile_North.
    "Norte":   {"lat_min": -29.5, "lat_max": -16.8, "lon_min": -71.5, "lon_max": -66.8},
    # Centro: sector Chile_Central, franja central (Tupungatito..Chillán).
    "Centro":  {"lat_min": -37.3, "lat_max": -32.5, "lon_min": -72.5, "lon_max": -68.5},
    # Sur: sector Chile_Central (¡ahí caen Villarrica/Llaima/Osorno/Calbuco!).
    "Sur":     {"lat_min": -42.5, "lat_max": -37.0, "lon_min": -74.0, "lon_max": -70.5},
    # Austral: sector Chile_South, de Chaitén hacia el sur.
    "Austral": {"lat_min": -49.0, "lat_max": -41.5, "lon_min": -76.0, "lon_max": -71.0},
}


_VOLCAT_UNIFORM_CACHE: dict | None = None


def _volcat_uniform_views() -> dict:
    """VOLCAT_VIEW_4 con aspecto UNIFORME -> las 4 zonas llenan la pantalla
    IGUAL (hoy la Norte queda angosta porque es mucho mas alta N-S). Ensancha
    el lon de las angostas hacia el aspecto de la mas ancha, manteniendo centro
    y latitud, DENTRO de los datos del sector. Mismo patron que
    _uniform_aspect_bounds (RGB). Cacheado a nivel modulo."""
    global _VOLCAT_UNIFORM_CACHE
    if _VOLCAT_UNIFORM_CACHE is not None:
        return _VOLCAT_UNIFORM_CACHE

    def _asp(v):
        cl = float(np.cos(np.radians((v["lat_min"] + v["lat_max"]) / 2)))
        return (v["lon_max"] - v["lon_min"]) * cl / (v["lat_max"] - v["lat_min"])

    target = max(_asp(v) for v in VOLCAT_VIEW_4.values())
    out = {}
    for z, v in VOLCAT_VIEW_4.items():
        cl = float(np.cos(np.radians((v["lat_min"] + v["lat_max"]) / 2)))
        lat_span = v["lat_max"] - v["lat_min"]
        lon_span_new = target * lat_span / cl
        lon_c = (v["lon_min"] + v["lon_max"]) / 2
        out[z] = {"lat_min": v["lat_min"], "lat_max": v["lat_max"],
                  "lon_min": lon_c - lon_span_new / 2,
                  "lon_max": lon_c + lon_span_new / 2}
    _VOLCAT_UNIFORM_CACHE = out
    return out


def _volcat_zone_specs():
    """Specs de zonas VOLCAT: lista de (zona, sector, instr, view_bounds).

    Si VOLCAT_ZONAS_4 -> 4 zonas con recorte (view_bounds por zona, Austral =
    recorte austral de Chile_South). Si no -> 3 zonas con view_bounds None
    (cae al render ssec_overlay clasico). Fuente unica para todos los grids
    VOLCAT por zona (TV rotacion, sub-tab Modo Guardia).
    """
    from src.fetch.volcat_api import ZONE_TO_SECTOR, ZONE_TO_SECTOR_4
    if VOLCAT_ZONAS_4:
        uv = _volcat_uniform_views()  # aspecto homogeneo -> llenan igual
        return [(z, s, i, uv[z]) for z, (s, i) in ZONE_TO_SECTOR_4.items()]
    return [(z, s, i, None) for z, (s, i) in ZONE_TO_SECTOR.items()]


def _render_volcat_zone_cell(zona, sector, instr, view_bounds, product,
                             height):
    """Render de UNA celda VOLCAT (dentro de su columna ya abierta).

    view_bounds dado  -> recorte georef con plotly (_volcat_map_only +
        _volcat_zone_fig), encuadrado a `view_bounds`. Asi Austral (recorte
        sur de Chile_South) se ve distinto de Sur. Modo de 4 zonas.
    view_bounds None  -> render ssec_overlay clasico (st.image de la imagen
        SSEC completa). Modo de 3 zonas (revert).
    """
    from dashboard.views.volcat_viewer import (
        _volcat_colorbar_split_vertical, _volcat_colorbar_strip, _volcat_dt_obj,
        _volcat_image_with_overlays, _volcat_latest_cached, _volcat_map_only,
    )
    from dashboard.utils import fmt_both

    try:
        meta = _volcat_latest_cached(sector, instr, product)
    except Exception:
        meta = None
    if not meta:
        st.markdown(
            f"<div style='color:#ff6644; font-weight:800;'>Zona {zona}</div>"
            f"<div style='color:#7a8a9a; padding:2rem 0; text-align:center;'>"
            f"VOLCAT sin frame</div>", unsafe_allow_html=True)
        return
    dt = _volcat_dt_obj(meta.get("datetime"))
    time_label = fmt_both(dt) if dt else ""

    if view_bounds is not None:
        data = _volcat_map_only(meta["image_url"], meta.get("latlon_url"),
                                meta.get("coords") or {})
        if not data:
            st.markdown(
                f"<div style='color:#ff6644; font-weight:800;'>Zona {zona}"
                f"</div><div style='color:#7a8a9a; padding:2rem 0; "
                f"text-align:center;'>VOLCAT sin frame</div>",
                unsafe_allow_html=True)
            return
        # Dos colorbars VERTICALES incrustados (BT izquierda, altura derecha):
        # NO van debajo del mapa (evita el scroll del Modo Sala) ni tapan la
        # cordillera. (jun 2026)
        vleg = _volcat_colorbar_split_vertical(meta["image_url"])
        st.plotly_chart(
            _volcat_zone_fig(data["png"], data["bounds"], view_bounds,
                             f"Zona {zona}", time_label, height,
                             legend_pair=vleg),
            width='stretch',
            config={"displayModeBar": False, "responsive": True},
            key=f"volcat4_{zona}_{product}",
        )
        return  # leyenda ya incrustada (vertical) -> sin tira separada abajo

    # ssec_overlay clasico (3 zonas): la imagen SSEC ya trae el colorbar quemado
    # al pie; agregamos uno compacto horizontal como <img> markdown (escapa el
    # CSS del Modo Sala que estira [data-testid=stImage] img a 100vh).
    st.markdown(
        f"<div style='font-weight:800; color:#ff6644; font-size:0.95rem; "
        f"margin-bottom:0.2rem;'>Zona {zona} <span style='color:#aabbc8; "
        f"font-weight:400; font-size:0.78rem;'>· {time_label}</span></div>",
        unsafe_allow_html=True)
    img = _volcat_image_with_overlays(
        meta["image_url"], meta.get("volcanoes_url"),
        meta.get("latlon_url"))
    if img:
        st.image(img, width='stretch')
    leg = _volcat_colorbar_strip(meta["image_url"])
    if leg:
        import base64
        b64 = base64.b64encode(leg).decode()
        st.markdown(
            f"<img src='data:image/png;base64,{b64}' "
            f"alt='Colorbar VOLCAT (km AMSL / K)' style='display:block; "
            f"max-height:30px; max-width:96%; width:auto; height:auto; "
            f"margin:3px auto 0;'/>",
            unsafe_allow_html=True,
        )


def _volcat_zone_fig(img_bytes, sector_bounds, view_bounds, zona_label,
                     time_label, height, legend_pair=None):
    """Renderiza una imagen VOLCAT con plotly, georeferenciada al sector
    SSEC, con NUESTROS volcanes (CATALOG) y la frontera de Chile encima —
    mismos volcanes que las vistas RGB, sin el overlay sobrecargado de SSEC
    ni las grids. Eje recortado a `view_bounds` (franja chilena).

    legend_pair: tupla (bt_png, height_png) de las DOS escalas VERTICALES
    (10.3 µm BT [K] y Ash/Dust Height [km]). Se incrustan como imagenes FIJAS
    una a cada lado del mapa (BT izquierda, altura derecha) sobre los margenes
    / oceano -> ambas escalas siempre visibles sin tapar la cordillera."""
    import base64
    fig = go.Figure()
    if img_bytes:
        b64 = base64.b64encode(img_bytes).decode()
        fig.add_layout_image(
            source=f"data:image/png;base64,{b64}",
            xref="x", yref="y",
            x=sector_bounds["lon_min"], y=sector_bounds["lat_max"],
            sizex=sector_bounds["lon_max"] - sector_bounds["lon_min"],
            sizey=sector_bounds["lat_max"] - sector_bounds["lat_min"],
            sizing="stretch", layer="below",
        )
    # Colorbars VERTICALES incrustados, UNO A CADA LADO: BT [K] a la IZQUIERDA,
    # Ash/Dust Height [km] a la DERECHA. Van DENTRO de la figura sobre los
    # margenes/oceano -> ambas escalas siempre visibles, sin tapar la cordillera
    # ni ir debajo del mapa (que obligaba a scrollear). (jun 2026, pedido OVDAS)
    if legend_pair:
        bt_b, ht_b = legend_pair
        if bt_b:  # 10.3 µm BT [K] -> borde izquierdo
            fig.add_layout_image(
                source=f"data:image/png;base64,{base64.b64encode(bt_b).decode()}",
                xref="paper", yref="paper",
                x=0.0, y=0.5, xanchor="left", yanchor="middle",
                sizex=0.10, sizey=0.94, sizing="contain", layer="above",
                opacity=0.96)
        if ht_b:  # Ash/Dust Height [km] -> borde derecho
            fig.add_layout_image(
                source=f"data:image/png;base64,{base64.b64encode(ht_b).decode()}",
                xref="paper", yref="paper",
                x=1.0, y=0.5, xanchor="right", yanchor="middle",
                sizex=0.10, sizey=0.94, sizing="contain", layer="above",
                opacity=0.96)
    # Nuestros volcanes dentro del encuadre (los MISMOS que las RGB).
    vis = [v for v in CATALOG
           if view_bounds["lat_min"] <= v.lat <= view_bounds["lat_max"]
           and view_bounds["lon_min"] <= v.lon <= view_bounds["lon_max"]
           and v.zone != "test"]
    if vis:
        # Marcadores de TODOS (triangulo cyan, contorno OSCURO -> visible sobre
        # nubes blancas). Etiqueta SOLO de prioritarios, como ANNOTATION con
        # caja oscura (halo) -> legible sobre cualquier fondo (plotly no soporta
        # stroke en el texto del scatter) y tamano ~parejo con el RGB. (jun 2026)
        fig.add_trace(go.Scatter(
            x=[v.lon for v in vis], y=[v.lat for v in vis],
            mode="markers",
            marker=volcano_marker("zone"),
            hovertext=[f"{v.name} ({v.elevation:,} m)" for v in vis],
            hoverinfo="text", showlegend=False,
        ))
        # Nombres a la IZQUIERDA del volcan (xanchor=right): si hay erupcion la
        # pluma se va al ESTE (derecha), asi la etiqueta no la tapa. Anti-encime
        # greedy (salta si hay otro nombre muy cerca; prioritarios primero). El
        # umbral lon es CHICO (los volcanes se apilan en latitud sobre la
        # cordillera), asi entran mas nombres. Caja oscura SEMITRANSPARENTE
        # (mas difusa) para no tapar tanto. (jun 2026)
        _ls = view_bounds["lat_max"] - view_bounds["lat_min"]
        _mdlat, _mdlon = _ls * 0.04, 0.45
        _placed = []
        for v in sorted(vis, key=lambda v: (v.name not in PRIORITY_VOLCANOES, v.lat)):
            if any(abs(v.lat - pl) < _mdlat and abs(v.lon - pn) < _mdlon
                   for pl, pn in _placed):
                continue
            fig.add_annotation(
                x=v.lon, y=v.lat, text=v.name, showarrow=False,
                font=dict(size=12, color="#ffffff"),
                xanchor="right", yanchor="middle", xshift=-8,
                bgcolor="rgba(8,11,16,0.42)", borderpad=2,
            )
            _placed.append((v.lat, v.lon))
    # Frontera con HALO (oscuro ancho + claro fino) -> visible sobre nubes.
    add_chile_border(fig, color="rgba(20,24,32,0.9)", width=3.2)
    add_chile_border(fig, color="rgba(235,240,250,0.9)", width=1.2)
    cos_lat = max(0.1, float(np.cos(np.radians(
        (view_bounds["lat_min"] + view_bounds["lat_max"]) / 2))))
    # constrain="domain": llena el lado mayor del contenedor y centra el otro
    # -> con vistas de aspecto UNIFORME (_volcat_uniform_views) las 4 zonas
    # llenan la pantalla IGUAL (antes la Norte quedaba angosta). (jun 2026)
    fig.update_xaxes(range=[view_bounds["lon_min"], view_bounds["lon_max"]],
                     showgrid=False, visible=False, constrain="domain")
    fig.update_yaxes(range=[view_bounds["lat_min"], view_bounds["lat_max"]],
                     showgrid=False, visible=False,
                     scaleanchor="x", scaleratio=1.0 / cos_lat,
                     constrain="domain")
    _txt = f"<b>{zona_label}</b>"
    if time_label:
        # Hora UTC + local destacada (blanca/grande). (jun 2026)
        _txt += (f"<br><b style='font-size:17px; color:#ffffff;'>"
                 f"{time_label}</b>")
    fig.add_annotation(
        x=view_bounds["lon_min"], y=view_bounds["lat_max"], xref="x", yref="y",
        text=_txt, showarrow=False, align="left",
        font=dict(size=15, color="#ff6644"),
        bgcolor="rgba(0,0,0,0.72)", borderpad=5,
        xanchor="left", yanchor="top", xshift=4, yshift=-4,
    )
    fig.update_layout(
        height=height, margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="#0a0e14", plot_bgcolor="#0a0e14", autosize=True,
    )
    return fig


def _prewarm_volcat_specs(specs, product: str = "Ash_Height") -> None:
    """Calentar en PARALELO las caches VOLCAT de una lista de specs de zona.

    Cada celda VOLCAT encadena `_volcat_latest_cached` (API SSEC) + `_volcat_map_only`
    (2 descargas) + el colorbar; hechas en serie, N zonas con cache fría suman
    N×(20s+30s+30s) en el peor caso. Acá se disparan todas a la vez sobre las MISMAS
    `@st.cache_data`, así el render posterior solo lee.

    En el Modo Sala TV el hilo productor ya mantiene calientes estos sectores, así que
    esto es casi un no-op; donde de verdad paga es en el sub-tab INTERACTIVO de Modo
    Guardia, que renderiza las mismas 4 celdas en serie y NO tiene productor detrás
    (además puede pedir un producto distinto de Ash_Height). (audit ago-2026)

    Best-effort: cualquier fallo se ignora (la celda mostrará su placeholder).
    """
    from concurrent.futures import ThreadPoolExecutor

    def _warm(spec):
        try:
            from dashboard.views.volcat_viewer import (
                _volcat_colorbar_strip, _volcat_latest_cached, _volcat_map_only)
            _zona, sector, instr, view_bounds = spec
            meta = _volcat_latest_cached(sector, instr, product)
            if not meta:
                return
            if view_bounds is not None:
                _volcat_map_only(meta["image_url"], meta.get("latlon_url"),
                                 meta.get("coords") or {})
            _volcat_colorbar_strip(meta["image_url"])
        except Exception:
            pass

    specs = list(specs)
    if not specs:
        return
    try:
        with ThreadPoolExecutor(max_workers=min(4, len(specs))) as ex:
            list(ex.map(_warm, specs))
    except Exception:
        pass


def _render_volcat_zonas_tv(height: int):
    """Render de las zonas VOLCAT (altura de pluma) en fila, para el Modo
    Sala TV. 4 zonas con VOLCAT_ZONAS_4 (Austral=recorte sur), 3 si no.

    El modo lo decide la constante VOLCAT_TV_RENDER (feature flag):
    - "ssec_overlay": imagen SSEC clasica (titulo, grilla, todos los
      volcanes de SSEC) via st.image. Despliegue por defecto actual.
    - "plotly_volcanes": render propio con plotly, mapa recortado +
      nuestros volcanes + frontera. Mas limpio (activable mas adelante).
    """
    specs = _volcat_zone_specs()
    # Prefetch PARALELO antes de abrir las columnas (audit ago-2026). El render por
    # celda es serial y cada una encadena API SSEC (timeout 20s) + 2 descargas (30s
    # c/u): con cache frio tras un restart, 4 zonas en serie podian congelar la sala
    # varios minutos. Calentando las mismas @st.cache_data en paralelo, el loop de
    # abajo pega contra cache caliente. Mismo patron que _compose_4_zonas_png.
    _prewarm_volcat_specs(specs)
    cols = st.columns(len(specs))
    for col, (zona, sector, instr, view_bounds) in zip(cols, specs):
        with col:
            _render_volcat_zone_cell(zona, sector, instr, view_bounds,
                                     "Ash_Height", height)


def _render_volcat_one_zona_tv(zona: str, sector: str, instr: str, height: int,
                               view_bounds: dict | None = None):
    """Render de UNA sola zona VOLCAT, en grande y centrada, para la
    rotacion del Modo Sala TV (una zona a la vez).

    view_bounds dado (modo 4 zonas) -> recorte georef plotly a ese encuadre
    (Austral = recorte sur de Chile_South). view_bounds None -> usa el modo
    VOLCAT_TV_RENDER clasico (ssec_overlay por defecto)."""
    from dashboard.views.volcat_viewer import (
        _volcat_latest_cached, _volcat_map_only, _volcat_image_with_overlays,
        _volcat_dt_obj,
    )
    from dashboard.utils import fmt_both

    def _placeholder(reason):
        # Antes, cuando data/img venian vacios (fallo transitorio de SSEC) la
        # celda quedaba EN BLANCO los 12s del slot -> parecia que el Modo Sala
        # "se salta la zona". Ahora siempre mostramos un cartel, asi se
        # distingue "frame no disponible" de un bug de rotacion. (fix jun 2026,
        # audit Modo Guardia)
        st.markdown(
            f"<div style='color:#7a8a9a; text-align:center; padding:3rem;'>"
            f"VOLCAT Zona {zona}: {reason}</div>", unsafe_allow_html=True)

    try:
        meta = _volcat_latest_cached(sector, instr, "Ash_Height")
    except Exception:
        meta = None
    if not meta:
        _placeholder("sin frame disponible")
        return
    dt = _volcat_dt_obj(meta.get("datetime"))
    time_label = fmt_both(dt) if dt else ""
    # SIN columnas laterales: antes la imagen iba en una columna central del
    # ~46% del ancho -> se limitaba por ancho y NO llenaba el alto. Ahora usa
    # todo el ancho disponible; el CSS del TV la escala por max-height
    # (calc(100vh)) centrada -> aprovecha todo el alto de la pantalla. (jun 2026)
    if view_bounds is not None or VOLCAT_TV_RENDER == "plotly_volcanes":
        data = _volcat_map_only(meta["image_url"], meta.get("latlon_url"),
                                meta.get("coords") or {})
        if data:
            sb = data["bounds"]
            # view_bounds (4 zonas) recorta a la franja de la zona; si no, el
            # encuadre clasico acotado a la franja chilena.
            vb = view_bounds or {
                "lat_min": sb["lat_min"], "lat_max": sb["lat_max"],
                "lon_min": max(sb["lon_min"], -76.0),
                "lon_max": min(sb["lon_max"], -66.0)}
            # Dos colorbars VERTICALES incrustados (BT izquierda, altura
            # derecha): no tapan la cordillera ni van debajo del mapa. El
            # legend_url de SSEC era un MAPA de costa, no la escala. (jun 2026)
            from dashboard.views.volcat_viewer import (
                _volcat_colorbar_split_vertical)
            leg = _volcat_colorbar_split_vertical(meta["image_url"])
            st.plotly_chart(
                _volcat_zone_fig(data["png"], sb, vb, f"Zona {zona}",
                                 time_label, height, legend_pair=leg),
                width='stretch',
                config={"displayModeBar": False, "responsive": True},
                # key fijo por zona -> update in-place, sin parpadeo.
                key=f"tvvolcat_{zona}")
        else:
            _placeholder("frame no disponible (descarga SSEC)")
    else:  # ssec_overlay
        img = _volcat_image_with_overlays(
            meta["image_url"], meta.get("volcanoes_url"),
            meta.get("latlon_url"))
        if img:
            # st.image (NO base64 inline): sirve la imagen por URL /media/,
            # que el navegador CACHEA por hash -> al rotar a la misma zona en
            # el proximo ciclo NO re-descarga ni re-parsea ~730KB. Mucho mas
            # fluido que inyectar el data URL en el HTML cada render. El
            # centrado + tamano lo da el CSS del TV (margin auto sobre el
            # contenedor stImage, que toma el ancho de la imagen). (jun 2026)
            st.image(img)
        else:
            _placeholder("frame no disponible (descarga SSEC)")


def _render_volcat_zoom_tv(volcano_name: str, height: int, pad: float = 0.5,
                           en_km: bool = False, regla: bool = False):
    """Slot TV: VOLCAT (altura de pluma) con ZOOM ±pad° a un volcan EN ALERTA
    (Villarrica/Chillan). Cuantifica la pluma del volcan activo en la rotacion
    de sala, junto al zoom RGB (GOES/GeoColor). Sirve plotly desde el cache que
    mantiene caliente el productor (ambos resuelven a Chile_Central -> un solo
    frame). Placeholder si el frame falla (NO blanco). (jun 2026, pedido OVDAS)
    """
    from dashboard.views.volcat_viewer import (
        _volcat_colorbar_split_vertical, _volcat_dt_obj, _volcat_latest_cached,
        _volcat_map_only,
    )
    from dashboard.utils import fmt_both
    from src.fetch.volcat_api import resolve_volcat_sector
    from src.volcanos import get_volcano

    def _ph(reason):
        st.markdown(
            f"<div style='color:#7a8a9a; text-align:center; padding:3rem;'>"
            f"VOLCAT {volcano_name}: {reason}</div>", unsafe_allow_html=True)

    v = get_volcano(volcano_name)
    if v is None:
        _ph("volcán no encontrado")
        return
    sector, instr = resolve_volcat_sector(v)
    try:
        meta = _volcat_latest_cached(sector, instr, "Ash_Height")
    except Exception:
        meta = None
    if not meta:
        _ph("sin frame disponible")
        return
    data = _volcat_map_only(meta["image_url"], meta.get("latlon_url"),
                            meta.get("coords") or {})
    if not (data and data.get("png")):
        _ph("frame no disponible (descarga SSEC)")
        return
    vb = {"lat_min": v.lat - pad, "lat_max": v.lat + pad,
          "lon_min": v.lon - pad, "lon_max": v.lon + pad}
    dt = _volcat_dt_obj(meta.get("datetime"))
    leg = _volcat_colorbar_split_vertical(meta["image_url"])
    fig = _volcat_zone_fig(data["png"], data["bounds"], vb, volcano_name,
                           fmt_both(dt) if dt else "", height, legend_pair=leg)
    if en_km:
        # Misma conversion que los paneles RAMMB de la grilla (ver
        # dashboard/regla.py): asi la pluma de VOLCAT se mide igual que la
        # del Ash RGB de al lado.
        from dashboard.regla import (activar_regla, agregar_barra_escala,
                                     figura_en_km)
        figura_en_km(fig, v.lat, v.lon)
        # La barra de color BT ocupa el 10 % izquierdo: la de escala va
        # a su derecha para no quedar debajo.
        agregar_barra_escala(fig, fig.layout.xaxis.range,
                             fig.layout.yaxis.range, x_frac=0.14)
        if regla:
            activar_regla(fig, decimales=1 if pad < 1.0 else 0)
    from dashboard.views.modo_guardia_volcan import _config_plotly
    st.plotly_chart(
        fig,
        width='stretch',
        config=_config_plotly(regla),
        # El pad va en la key igual que en _panel_rammb: dos renders del
        # mismo volcan a radios distintos son figuras distintas, y con la
        # key compartida Plotly reusa el zoom/pan de la anterior. Desde
        # que la grilla tiene radio ajustable, ese caso pasa de verdad.
        key=f"tvvolcatzoom_{volcano_name}_{pad:.2f}")


def _render_volcat_zoom_row_tv(volcano_names: list, height: int, pad: float = 0.45):
    """Slot TV: los N volcanes en alerta con VOLCAT (altura de pluma) en UNA FILA.

    Un `st.columns(N)` con el zoom VOLCAT de cada volcan lado a lado (reusa el
    render por-volcan `_render_volcat_zoom_tv`, que ya elige el mejor sector via
    `resolve_volcat_sector`: dedicado 1 km si existe —Calbuco—, si no regional
    2 km). Pensado para ver los 5 en una vista sin rotar. La altura por celda se
    baja (fila angosta) para que entren los N. (jul-2026, pedido OVDAS)
    """
    if not volcano_names:
        return
    cols = st.columns(len(volcano_names))
    # OJO (audit ago-2026): NO agregar aqui un <div> con el nombre del volcan. El CSS
    # del Modo Sala fuerza height:calc(100vh - 6px)!important a todo stPlotlyChart, asi
    # que cualquier elemento EN FLUJO sobre el chart empuja la columna por encima del
    # viewport -> scrollbar en una pantalla 24/7. El nombre ya viaja DENTRO de la figura
    # como annotation (_volcat_zone_fig lo recibe como zona_label desde
    # _render_volcat_zoom_tv), de modo que no hace falta y ademas se duplicaba.
    cell_h = max(320, int(height * 0.62))
    for col, name in zip(cols, volcano_names):
        with col:
            _render_volcat_zoom_tv(name, cell_h, pad=pad)


def _compose_volcan_panels(v, radius_deg: float, panels: list, ph: int = 720):
    """Compone los N productos centrados en el volcán en UNA imagen (PIL).

    Por qué imagen y no 3 charts Plotly: en el Modo Sala TV el fragment
    re-renderiza cada 12s y Plotly (con responsive) se 'achicaba' un instante
    en la transición. st.image es estático (sin ResizeObserver) -> sin glitch,
    igual que el slot VOLCAT. Además, 3 paneles lado a lado dan aspecto ~2.2:1
    que llena el TV mejor que 3 cuadrados.

    Dibuja anillos de distancia CIRCULARES (panel km-proporcional: pw=ph·cosφ)
    + triángulo del cráter + hotspots.
    """
    import numpy as np
    from PIL import Image, ImageDraw

    from dashboard.views.modo_guardia_volcan import RING_RADII_KM, _load_font

    cos_lat = max(0.1, float(np.cos(np.radians(v.lat))))
    pw = int(round(ph * cos_lat))            # km-proporcional -> anillos = círculos
    km_per_px = (2 * radius_deg * 111.0) / ph
    label_h = 60  # banda mas alta: nombre grande + hora/resolucion destacada
    gap = 8
    b = {"lat_min": v.lat - radius_deg, "lat_max": v.lat + radius_deg,
         "lon_min": v.lon - radius_deg, "lon_max": v.lon + radius_deg}
    lon_span = b["lon_max"] - b["lon_min"]
    lat_span = b["lat_max"] - b["lat_min"]
    f_label = _load_font(27)
    f_ts = _load_font(19)
    f_small = _load_font(14)
    f_ring = _load_font(12)

    def _xy(lat, lon):
        return ((lon - b["lon_min"]) / lon_span * pw,
                label_h + (b["lat_max"] - lat) / lat_span * ph)

    tiles = []
    for label, img, ts_label, hs in panels:
        tile = Image.new("RGB", (pw, ph + label_h), (10, 14, 20))
        if img is not None:
            pim = Image.fromarray(np.asarray(img, dtype="uint8")).convert("RGB")
            tile.paste(pim.resize((pw, ph)), (0, label_h))
        d = ImageDraw.Draw(tile)
        if img is None:
            d.text((pw // 2 - 36, label_h + ph // 2), "sin imagen",
                   fill=(120, 130, 145), font=f_small)
        cx, cy = pw / 2.0, label_h + ph / 2.0
        for r_km in RING_RADII_KM:
            rpx = r_km / km_per_px
            d.ellipse([cx - rpx, cy - rpx, cx + rpx, cy + rpx],
                      outline=(210, 215, 225), width=1)
            if cy - rpx > label_h + 4:
                d.text((cx + 3, cy - rpx - 2), f"{r_km} km",
                       fill=(210, 215, 225), font=f_ring)
        if hs:
            for h in hs:
                hx, hy = _xy(h.lat, h.lon)
                d.polygon([(hx, hy - 6), (hx + 6, hy), (hx, hy + 6),
                           (hx - 6, hy)], fill=(255, 51, 0),
                          outline=(255, 255, 255))
        draw_volcano_marker_pil(d, cx, cy, size=8)
        d.rectangle([0, 0, pw, label_h], fill=(15, 20, 28))
        d.text((8, 2), label, fill=(255, 110, 70), font=f_label)
        # Hora (UTC + local) + resolucion: mas grande y en blanco para que
        # DESTAQUE; shrink-to-fit para no cortarla en paneles angostos.
        ts_font = f_ts
        while ts_font.size > 12 and d.textlength(ts_label, font=ts_font) > pw - 14:
            ts_font = _load_font(ts_font.size - 1)
        d.text((8, 34), ts_label, fill=(233, 239, 249), font=ts_font)
        tiles.append(tile)

    total_w = len(tiles) * pw + (len(tiles) - 1) * gap
    out = Image.new("RGB", (total_w, ph + label_h), (10, 14, 20))
    for i, t in enumerate(tiles):
        out.paste(t, (i * (pw + gap), 0))
    return out


@st.cache_data(ttl=600, show_spinner=False)
def _volcan_zoom_png(volcano_name: str, bucket: str, show_hotspots: bool):
    """Zoom compuesto (CACHEADO por bucket de tiempo) -> (PNG, horas).

    `horas` es {producto: datetime UTC de la imagen dibujada}: con eso el
    semáforo de la sala mide lo que se ve y no lo último que publicó RAMMB.

    Antes el slot bajaba los 3 productos EN SERIE (~9s) + el manifiesto hi-res
    DENTRO de su ventana de 12s -> la imagen aparecía recién a los ~9s y se veía
    solo ~3s. Ahora:
    - Fetch de los 3 productos EN PARALELO (ThreadPool) -> ~5s en frío.
    - Resultado cacheado por `bucket` (5 min): tras la 1a aparición de cada
      bucket, las siguientes son INSTANTÁNEAS y el slot llena sus 12s.
    """
    import io
    from concurrent.futures import ThreadPoolExecutor
    from datetime import datetime, timezone

    from dashboard.views.modo_guardia_volcan import (
        GRID_PANELS_TV, RADIUS_DEG as V_RADIUS, _hotspots_volcan,
        fetch_volcan_product,
    )
    from dashboard.map_helpers import separar_edad
    from src.volcanos import get_volcano

    v = get_volcano(volcano_name)
    if v is None:
        return None
    bounds = {
        "lat_min": v.lat - V_RADIUS, "lat_max": v.lat + V_RADIUS,
        "lon_min": v.lon - V_RADIUS, "lon_max": v.lon + V_RADIUS,
    }
    now = datetime.now(timezone.utc)

    hotspots, hs_dt = [], None
    if show_hotspots:
        try:
            hotspots, hs_dt = _hotspots_volcan(
                bounds["lat_min"], bounds["lat_max"],
                bounds["lon_min"], bounds["lon_max"])
        except Exception:
            hotspots, hs_dt = [], None

    def _one(panel):
        img, ts_label = fetch_volcan_product(
            panel["id"], v.name, v.lat, v.lon, bounds, now)
        # La edad no va dentro del PNG: envejece mientras la imagen queda fija
        # en la pared. La hora sí, y la edad la lleva el semáforo.
        ts_label, edad = separar_edad(ts_label)
        return panel["id"], panel["label"], img, ts_label, edad

    # GRID_PANELS_TV es la MISMA lista que recorre el slot `tv=volcan` en vivo,
    # y existe justamente para conservar el orden que la sala tiene
    # interiorizado (Ash primero). Los rotulos van DENTRO de este PNG, asi que
    # reordenarla pone "Ash RGB" sobre el panel GeoColor en la pared.
    with ThreadPoolExecutor(max_workers=3) as ex:
        results = list(ex.map(_one, GRID_PANELS_TV))  # preserva el orden

    panels, horas = [], {}
    for prod_id, label, img, ts_label, edad in results:
        horas[label] = (_hora_de_rotulo(ts_label, now, edad)
                        if img is not None else None)
        hs = hotspots if prod_id == "eumetsat_ash" else None
        panels.append((label, img, ts_label, hs))

    composed = _compose_volcan_panels(v, V_RADIUS, panels)
    from dashboard.map_helpers import texto_fdcf
    if show_hotspots and texto_fdcf(hs_dt, now):
        # Va dentro del PNG porque el slot de sala solo muestra esta imagen.
        from PIL import ImageDraw
        from dashboard.views.modo_guardia_volcan import _load_font
        ImageDraw.Draw(composed).text(
            (10, composed.height - 28),
            f"{texto_fdcf(hs_dt, now)}: sin diamantes NO descarta anomalía",
            fill=(255, 170, 68), font=_load_font(16),
            stroke_width=2, stroke_fill=(0, 0, 0))
    composed = _con_aviso_corrimiento(composed, v)
    buf = io.BytesIO()
    composed.save(buf, format="PNG")
    return buf.getvalue(), horas


def _hora_de_rotulo(rotulo: str, ahora: datetime,
                    edad_min: int | None = None) -> datetime | None:
    """Hora UTC de la imagen a partir de su rótulo ("20:10 UTC · ...").

    `fetch_volcan_product` entrega la hora sólo como texto, sin el día. `edad_min` (el
    "hace N min" del mismo rótulo) dice qué día es: sin ella, una imagen de hace 24 h
    20 min se leía como de hace 20 min y el semáforo quedaba verde. Si no viene, el
    día es el último en que esa hora ya pasó. None si el rótulo no trae hora.
    """
    m = re.match(r"\s*(\d{2}):(\d{2}) UTC", rotulo or "")
    if not m:
        return None
    dt = ahora.replace(hour=int(m[1]), minute=int(m[2]), second=0, microsecond=0)
    if edad_min is not None:
        dias = round((dt - (ahora - timedelta(minutes=edad_min))) / timedelta(days=1))
        return dt - timedelta(days=dias)
    # Margen de 5 min: el reloj del servidor puede ir algo atrasado.
    return dt - timedelta(days=1) if dt > ahora + timedelta(minutes=5) else dt


def _mas_vieja(horas: dict) -> tuple[str, datetime | None]:
    """(nombre, hora) de la imagen más vieja; una sin hora gana siempre.

    Qué: el semáforo muestra el PEOR panel. Por qué: con el promedio o el más
    nuevo, un GeoColor de hace una hora quedaba bajo un aviso de "27 min".
    """
    if not horas:
        return "imagen", None
    for nombre, dt in horas.items():
        if dt is None:
            return nombre, None
    nombre = min(horas, key=horas.get)
    return nombre, horas[nombre]


def _render_volcan_zoom_tv(volcano_name: str, show_hotspots: bool, height: int):
    """Slot TV: zoom a UN volcán, sus 3 productos centrados lado a lado.

    Ash · GeoColor · SO2 centrados en el volcán (radio ~38 km, con anillos de
    distancia). El panel GeoColor hace el SWITCH automático a hi-res L1b
    visible diurno vía fetch_volcan_product (mismo motor que la página
    completa tv=volcan). Ash/SO2 son IR (RAMMB, 2 km nativo).
    """
    # SOLO LEE el PNG ya producido en background (nunca compone en foreground,
    # que con cache frio tardaba ~6s y bloqueaba el fragment). El estilo INLINE
    # del <img> mantiene aspecto (anillos circulares) y mismo ciclo de vida que
    # la imagen -> sin pestaneo. Ver prewarm_tv_caches / _emit_tv_png.
    hecho = _TV_PRODUCED.get(f"volcan:{volcano_name}")
    if hecho:
        _emit_tv_png(hecho[0])
    else:
        _tv_placeholder(f"Preparando el zoom a {volcano_name}: "
                        f"se arma en segundo plano…")


# ── Rotacion del Modo Sala TV con CADENCIA UNIFORME ──────────────────
# Todos los slots (GeoColor/Ash/SO2 y cada zona VOLCAT) duran lo mismo. El
# fragment corre cada TV_SLOT_SECONDS y re-renderiza UNA vez por slot, al
# cambiar -> sin parpadeo. Tiempos mixtos (15/10) requerian un tick de 5s
# que causaba el parpadeo, asi que se uniformo. (jun 2026)
# Para cambiar la velocidad de la rotacion, editar SOLO esta constante.
TV_SLOT_SECONDS = 12

# Volcanes con slot de zoom dedicado en la rotacion TV (3 productos centrados,
# con switch hi-res en GeoColor). Orden = orden de aparicion en la rotacion.
# Nombres EXACTOS del CATALOG (sin tilde: "Nevados de Chillan"). Agregar mas
# sumando nombres aca. (jul-2026, pedido OVDAS: sumar Puyehue/Calbuco/Llaima).
# La MISMA lista alimenta el zoom RGB de 3 productos (un volcan por slot, rotando)
# Y la fila VOLCAT de 5 volcanes (todos en un slot, ver _render_volcat_zoom_row_tv).
TV_VOLCAN_ZOOMS = ["Villarrica", "Nevados de Chillan",
                   "Puyehue-Cordon Caulle", "Calbuco", "Llaima"]


def _render_tv_status(scan_dt=None, scan_label="scan", cortes=None):
    """Panel de estado OVERLAY (esquina superior derecha) del Modo Sala TV:
    reloj actual (UTC + local) y la edad de la imagen MÁS VIEJA en pantalla,
    con color de alerta. Sin hora conocida lo dice en gris: no saber no es
    estar al día.

    Los cortes de RAMMB son los de toda la app (`map_helpers.nivel_latencia`,
    medidos): con cortes propios de 15 y 30 min la pared salía en ámbar con una
    imagen de 18 min que las demás vistas llaman normal. `cortes=(normal,
    atrasado)` es sólo para VOLCAT, que demora 30 a 50 min en SSEC.
    Util para que el operador 24/7 vea de un vistazo el estado real. (jun 2026)"""
    from datetime import datetime, timezone
    from dashboard.utils import fmt_chile
    now = datetime.now(timezone.utc)
    parts = [
        f"<div style='font-weight:800; color:#e6edf3; font-size:0.92rem; "
        f"line-height:1.1;'>{now.strftime('%H:%M')} UTC</div>",
        f"<div style='color:#8899aa; font-size:0.72rem;'>{fmt_chile(now)}</div>",
    ]
    if scan_dt is None:
        # Callar la falta de hora se leía como que no había nada que avisar.
        parts.append(
            f"<div style='color:#8b98a5; font-weight:700; font-size:0.74rem; "
            f"margin-top:2px;'>● {scan_label}: sin hora ⚠</div>")
    else:
        age = int((now - scan_dt).total_seconds() / 60)
        from dashboard.map_helpers import COLOR_LATENCIA, nivel_latencia
        if cortes is None:
            nivel = nivel_latencia(age)
        else:
            nivel = ("normal" if age < cortes[0] else
                     "elevada" if age < cortes[1] else "atrasado")
        color = COLOR_LATENCIA[nivel]
        alert = " ⚠" if nivel == "atrasado" else ""
        parts.append(
            f"<div style='color:{color}; font-weight:700; font-size:0.74rem; "
            f"margin-top:2px;'>● {scan_label} hace {age} min{alert}</div>")
    st.markdown(
        f"<div class='tv-status' style='text-align:right;'>{''.join(parts)}</div>",
        unsafe_allow_html=True,
    )


# ── Franja superior de la sala ───────────────────────────────────────
# QUÉ: una banda propia para el cartel, y la imagen empieza debajo. POR QUÉ: el
# cartel flotaba sobre la imagen y tapaba los nombres de zona, los títulos de
# producto y la hora de los paneles centrales. Los dos contenedores van fijos a
# la ventana para que nada en flujo empuje el mapa fuera de la pantalla (la
# pared no tiene quien la desplace). El alto crece con la pantalla, y la letra
# también: 70 px en 640 de alto, 81 px en 1080.
TV_FRANJA_ALTO = "max(70px, 7.5vh)"
TV_FRANJA_TIRAS = 3

_TV_FRANJA_CSS = f"""<style>
  .st-key-tv_franja {{
    position: fixed !important; top: 0; left: 0; right: 0; z-index: 900;
    height: {TV_FRANJA_ALTO}; overflow: hidden;
    display: flex; flex-direction: column; flex-wrap: nowrap;
    justify-content: center; align-items: stretch; gap: 0 !important;
    /* izquierda: botón Salir; derecha: reloj y semáforo */
    padding: 0 170px 0 100px !important; background: #0a0e14;
  }}
  .st-key-tv_cuerpo {{
    position: fixed !important; top: {TV_FRANJA_ALTO}; left: 0; right: 0;
    bottom: 0; overflow: hidden; gap: 0 !important;
  }}
  .st-key-tv_franja [data-testid="stElementContainer"]:has(.tv-legend) {{
    position: static !important; transform: none !important;
    width: 100% !important; max-width: none !important;
  }}
  /* Streamlit le pone -1rem abajo a cada bloque: encimaba las tiras */
  .st-key-tv_franja [data-testid="stMarkdownContainer"] {{
    margin-bottom: 0 !important;
  }}
  .st-key-tv_franja .tv-legend {{
    min-height: 0 !important; margin: 0 !important; padding: 1px 0 !important;
    background: none !important; box-shadow: none !important;
    opacity: 1 !important; column-gap: 0.7em !important; row-gap: 0 !important;
    font-size: clamp(11px, 0.8vw, 20px) !important; line-height: 1.35;
  }}
  /* los dos primeros traen el alto de Python (900 px) y en 1080 recortaban
     los últimos 100 px del mapa */
  .st-key-tv_cuerpo [data-testid="stElementContainer"]:has([data-testid="stPlotlyChart"]),
  .st-key-tv_cuerpo [data-testid="stFullScreenFrame"]:has([data-testid="stPlotlyChart"]),
  .st-key-tv_cuerpo [data-testid="stPlotlyChart"],
  .st-key-tv_cuerpo [data-testid="stPlotlyChart"] > div,
  .st-key-tv_cuerpo [data-testid="stPlotlyChart"] iframe {{
    height: calc(100vh - {TV_FRANJA_ALTO}) !important;
  }}
  /* Zoom de un volcán: nombre a la izquierda, leyendas a la derecha */
  .st-key-tv_franja:has(.tv-nombre) {{
    display: grid; grid-template-columns: max-content 1fr;
    column-gap: 1.4rem !important; align-content: center;
  }}
  .st-key-tv_franja [data-testid="stElementContainer"]:has(.tv-nombre) {{
    grid-row: 1 / span 2; align-self: center;
  }}
</style>"""


def _hora_del_slot(kind: str, val, vspecs) -> tuple[str, datetime | None, dict]:
    """(qué imagen, su hora UTC, umbrales) de lo que el slot está mostrando.

    Qué: la hora viaja junto al PNG (o sale del cuadro VOLCAT que se dibuja).
    Por qué: antes salía de lo último publicado por RAMMB, así que con el
    productor detenido la pared seguía en verde sobre una imagen vieja.
    """
    if kind in ("rgb", "volcan"):
        hecho = _TV_PRODUCED.get(f"{kind}:{val}")
        return (*_mas_vieja(hecho[1] if hecho else {}), {})
    horas = {}
    try:
        from dashboard.views.volcat_viewer import (
            _volcat_dt_obj, _volcat_latest_cached)
        from src.fetch.volcat_api import resolve_volcat_sector
        from src.volcanos import get_volcano
        sectores = ([(s, i) for _z, s, i, _v in vspecs]
                    if kind == "volcat_zonas"
                    else [resolve_volcat_sector(get_volcano(n)) for n in val])
        for sector, instr in dict.fromkeys(sectores):
            m = _volcat_latest_cached(sector, instr, "Ash_Height")
            horas[sector] = _volcat_dt_obj(m.get("datetime")) if m else None
    except Exception:
        logger.exception("hora VOLCAT de la sala")
        horas = {}
    # Umbrales propios: SSEC tarda 30 a 50 min por diseño, no es una caída.
    return "VOLCAT", _mas_vieja(horas)[1], dict(cortes=(60, 120))


def aviso_corrimiento_sala(corto: bool = False) -> str:
    """La pluma alta sale corrida hacia el sur: de cuánto, en tres volcanes.

    Qué: km de corrimiento con el tope a 10 km sobre el mar, calculados con la
    misma geometría de `src/process/parallax.py`. Por qué: en la pared nadie
    puede abrir una ayuda, y 10 km bastan para asignar la pluma a otro volcán.
    """
    from src.process.parallax import corrimiento_km
    from src.volcanos import get_volcano

    def km(nombre):
        v = get_volcano(nombre)
        return f"{corrimiento_km(v.lat, v.lon, 10000.0):.0f} km"

    if corto:
        return (f"↓ La pluma alta sale corrida al sur: {km('Villarrica')} en "
                "Villarrica con el tope a 10 km")
    return (f"↓ Una pluma alta aparece corrida hacia el sur de donde está: con el "
            f"tope a 10 km sobre el mar, {km('Lascar')} en Láscar, "
            f"{km('Villarrica')} en Villarrica y {km('Hudson')} en Hudson. Las "
            "imágenes no lo corrigen.")


def _con_aviso_corrimiento(img, v):
    """El PNG del volcán con una banda abajo que dice cuánto se corre la pluma.

    Va fuera de la imagen para no tapar nada; la lámina es más ancha que la
    pantalla, así que la banda no le quita tamaño.
    """
    from PIL import Image, ImageDraw
    from dashboard.views.modo_guardia_volcan import _load_font
    from src.process.parallax import texto_corrimiento
    texto = "↓ " + texto_corrimiento(v)
    medida = ImageDraw.Draw(img)
    fuente = _load_font(20)
    while fuente.size > 11 and medida.textlength(texto, font=fuente) > img.width - 20:
        fuente = _load_font(fuente.size - 1)
    out = Image.new("RGB", (img.width, img.height + 30), (10, 14, 20))
    out.paste(img, (0, 0))
    ImageDraw.Draw(out).text((10, img.height + 4), texto, fill=(200, 210, 222),
                             font=fuente)
    return out


def _aviso_luz_fija(volcan: str, ahora=None) -> str:
    """Aviso de la luz junto al cráter de Villarrica, sólo de noche."""
    from dashboard.map_helpers import AVISO_LUZ_VILLARRICA
    from src.process.vrp_nocturno import es_nocturno
    from src.volcanos import get_volcano
    v = get_volcano("Villarrica")
    if volcan != v.name or not es_nocturno(
            ahora or datetime.now(timezone.utc), v.lat, v.lon):
        return ""
    return f"<div style='color:#ffb020;'>GeoColor: {AVISO_LUZ_VILLARRICA}</div>"


def _franja_del_slot(kind: str, val, show_volcanoes: bool,
                     show_hotspots: bool) -> int:
    """Texto de la franja: qué se está viendo y cómo leer sus colores.

    Devuelve cuántas tiras dibujó (a lo más TV_FRANJA_TIRAS)."""
    from dashboard.map_helpers import render_compact_legend
    if kind == "rgb":
        render_compact_legend(
            val, tv=True,
            # sólo los glifos que este render dibuja de verdad (los toggles
            # de la sala pueden apagar volcanes u hot spots)
            symbols=(("volcano",) if show_volcanoes else ())
                    + (("hotspot",) if show_hotspots else ()),
            extra_left="<span style='color:#ff6644; font-weight:700; "
                       "margin-right:0.2rem;'>🔄</span>",
        )
        st.markdown(f"<div class='tv-legend' style='color:#c0ccd8;'>"
                    f"{aviso_corrimiento_sala()}</div>", unsafe_allow_html=True)
        return 2
    elif kind == "volcan":
        st.markdown(
            f"<div class='tv-legend tv-nombre'>"
            f"<div style='color:#ffffff; font-weight:800; font-size:1.8em; "
            f"line-height:1.15; white-space:nowrap;'>🌋 {val.upper()}</div>"
            f"<div style='color:#aab4c0;'>Zoom · anillos 5/10/25 km · la "
            f"resolución va en cada panel</div>{_aviso_luz_fija(val)}</div>",
            unsafe_allow_html=True,
        )
        # Los colores de Ash y SO2 sólo se entienden con su leyenda. GeoColor
        # no lleva: su panel dice si es visible en alta resolución o RAMMB.
        # Los hot spots se dibujan sólo en el panel Ash. La luz fija de Villarrica se
        # avisa junto al nombre: en la pared parece incandescencia.
        render_compact_legend(
            "eumetsat_ash", tv=True,
            symbols=("hotspot",) if show_hotspots else ())
        render_compact_legend("jma_so2", tv=True, symbols=("volcano",))
        return 3
    else:
        que = ("4 zonas (Norte, Centro, Sur, Austral)" if kind == "volcat_zonas"
               else f"zoom a {len(val)} volcanes")
        st.markdown(
            f"<div class='tv-legend' style='display:flex; "
            f"justify-content:space-between;'>"
            f"<span style='color:#ff6644; font-weight:700;'>🔄 VOLCAT · "
            f"Altura de pluma (km AMSL) · {que}</span>"
            f"<span style='color:#c0ccd8;'>{aviso_corrimiento_sala(corto=True)}"
            f"</span><span style='color:#8899aa;'>SSEC/CIMSS · GOES-19</span></div>",
            unsafe_allow_html=True,
        )
        st.markdown(_resumen_volcat_html(_TV_SENALES), unsafe_allow_html=True)
        return 2


def _resumen_volcat_html(guardado: tuple | None, ahora=None) -> str:
    """Resumen de la señal VOLCAT y su aviso, para la pared.

    Qué: cuántos volcanes tienen un objeto anclado al cráter, cuáles, y el aviso
    de que el producto es experimental. Por qué: la pared mostraba manchas de
    cientos de km bajo el título "Altura de pluma" sin decir que ninguna tocaba
    un volcán. Los estados y sus textos salen de `volcat_senal` y
    `map_helpers`, los mismos de la pestaña "VOLCAT por zona".
    """
    from dashboard.map_helpers import (AVISO_VOLCAT_FUENTE, COLOR_SIN_DATO,
                                       estado_volcat)
    from dashboard.volcat_senal import resumen_nacional, tapado
    ahora = ahora or datetime.now(timezone.utc)
    vigente = (guardado is not None
               and ahora - guardado[1] <= timedelta(minutes=TV_SENALES_MAX_MIN))
    if not vigente:
        # Un resumen viejo o ausente no puede leerse como "sin detección".
        color, texto = COLOR_SIN_DATO, "Resumen por volcán: sin dato reciente"
    else:
        r = resumen_nacional(guardado[0])
        # Manda el peor estado presente. El verde sólo sale si los demás están
        # en cero: con un volcán sin dato no se puede hablar por todos.
        peor = next(e for e in ("detecta", "extenso", "no_disponible",
                                "atrasado", "sin_deteccion") if r["cuenta"][e])
        # Entre los "sin detección" manda el tapado o el que tiene algo cerca: con un
        # cráter bajo nube el verde hablaría por un volcán que nadie vio.
        color = estado_volcat(max((s for s in guardado[0].values()
                                   if s["estado"] == peor),
                                  key=lambda s: tapado(s) or bool(s.get("cercano"))
                                  ))["color"]

        def con_nombres(estado=None):
            n = [s["volcan"] for s in (r["cercanos"] if estado is None else r["lista"])
                 if estado is None or s["estado"] == estado]
            if not n:
                return "0"
            return (f"{len(n)} ({', '.join(n[:4])}"
                    + (f" y {len(n) - 4} más" if len(n) > 4 else "") + ")")

        c = r["cuenta"]
        texto = (f"Objeto anclado a un cráter: {con_nombres('detecta')} · "
                 f"extenso sobre un cráter: {con_nombres('extenso')} · "
                 f"sin detección: {c['sin_deteccion']}, con el cráter tapado o "
                 f"sin ver {r['tapados']}, con un objeto entre 10 y 30 km: "
                 f"{con_nombres()} · "
                 f"sin cuadro reciente: {c['atrasado']} · "
                 f"no disponible: {c['no_disponible']}")
    return (f"<div class='tv-legend'><span style='color:{color}; "
            f"font-weight:700;'>● {texto}</span><br>"
            f"<span style='color:#c0ccd8;'>{AVISO_VOLCAT_FUENTE} Una mancha que "
            f"no toca un cráter no cuenta como detección: puede ser nube o una "
            f"pluma ya desprendida.</span></div>")


@st.fragment(run_every=f"{TV_SLOT_SECONDS}s")
def _rotating_tv_zonas(show_volcanoes: bool, show_hotspots: bool,
                       height: int = 900, session_key: str = "tv_rot_idx"):
    """Rotacion del Modo Sala TV con CADENCIA UNIFORME (TV_SLOT_SECONDS).

    NO-PARPADEO (jun 2026): el fragment corre cada TV_SLOT_SECONDS (= la
    duracion de un slot), asi RE-RENDERIZA EXACTAMENTE UNA VEZ por slot,
    justo al cambiar. Antes corria cada 5s (tiempos mixtos) y redibujaba el
    grid RGB 3 veces durante sus 15s -> parpadeo. El patron de placeholders
    selectivos NO funciono (Streamlit no renderiza contenido pesado escrito
    en un st.empty desde un fragment run_every). La cadencia uniforme es la
    solucion robusta.
    """
    import time as _time

    # Marcar la sala como ACTIVA -> el hilo productor compone; al navegar a otro
    # modo esto deja de actualizarse y el productor pasa a ocioso (libera CPU
    # para que la navegacion sea fluida). (fix HF, jun 2026)
    global _TV_LAST_SEEN
    _TV_LAST_SEEN = _time.time()
    prewarm_tv_caches(show_hotspots=show_hotspots)  # lo rearranca si murió

    # Rotacion (12s c/u): 3 RGB (4 zonas grid) + N zonas VOLCAT (1 en grande)
    # + zoom a Villarrica (sus 3 productos centrados, con switch hi-res).
    # VOLCAT: 4 zonas con VOLCAT_ZONAS_4 (Austral=recorte sur), 3 si no.
    _vspecs = _volcat_zone_specs()
    slots: list[tuple] = [("rgb", p, None) for p in PRODUCT_LIST]
    # VOLCAT: las 4 zonas (Norte/Centro/Sur/Austral) LADO A LADO en UN solo slot,
    # igual que el grid RGB — antes rotaba una zona por slot. (jul-2026, OVDAS)
    slots += [("volcat_zonas", None, None)]
    slots += [("volcan", v, None) for v in TV_VOLCAN_ZOOMS]
    # VOLCAT con ZOOM a los volcanes en alerta, los 5 en UNA FILA (un solo slot):
    # cuantifica la pluma de cada volcan activo lado a lado, mejor resolucion
    # disponible por volcan (sector dedicado si existe, si no regional 2 km).
    # (jul-2026, pedido OVDAS: los 5 en una vista en vez de rotar de a uno)
    slots += [("volcat_row", TV_VOLCAN_ZOOMS, None)]

    # INDICE: anclado al RELOJ pero con AVANCE CLAMPEADO a +1 por ventana.
    #  - El reloj puro (epoch//SLOT % N) SALTABA slots cuando un render bloqueaba
    #    > TV_SLOT_SECONDS (ej. VOLCAT con SSEC lento en cache-miss): el reloj
    #    avanzaba durante el bloqueo y el proximo tick caia en un idx posterior
    #    -> esa zona NO se mostraba = "se salta algunas zonas cuando toca VOLCAT".
    #    (fix jun 2026, audit Modo Guardia)
    #  - Ahora: si el reloj sigue en el MISMO slot que mostramos (reruns extra
    #    dentro de la ventana), idempotente (no avanza -> sin parpadeo). Si el
    #    reloj avanzo, avanzamos SOLO +1 aunque haya saltado varios -> cubre
    #    TODOS los slots (a lo sumo la rotacion se atrasa, nunca saltea).
    #  - Si no hay idx previo (primer load o reconnect que borra session_state),
    #    arrancamos donde toca por RELOJ -> la rotacion sigue continua tras una
    #    recarga (lo que el indice por reloj resolvia originalmente).
    from datetime import datetime, timezone
    n = len(slots)
    clock_idx = int(datetime.now(timezone.utc).timestamp()
                    // TV_SLOT_SECONDS) % n
    prev_idx = st.session_state.get(session_key)
    if not isinstance(prev_idx, int):
        idx = clock_idx
    elif (clock_idx - prev_idx) % n == 0:
        idx = prev_idx % n
    else:
        idx = (prev_idx + 1) % n
    st.session_state[session_key] = idx
    kind, val, _ = slots[idx]

    nombre_img, scan_dt, status_kwargs = _hora_del_slot(kind, val, _vspecs)
    st.markdown(_TV_FRANJA_CSS, unsafe_allow_html=True)
    with st.container(key="tv_franja"):
        _render_tv_status(scan_dt, nombre_img, **status_kwargs)
        tiras = _franja_del_slot(kind, val, show_volcanoes, show_hotspots)
        # Siempre la misma cantidad de tiras: Streamlit deja las sobrantes de
        # la lámina anterior hasta terminar de dibujar, encimadas en la franja.
        for _ in range(TV_FRANJA_TIRAS - tiras):
            st.empty()
    with st.container(key="tv_cuerpo"):
        if kind == "rgb":
            if TV_ZONAS_RENDER == "image":
                # Imagen compuesta estatica (robusta, sin el bug del 4to panel).
                _render_4_zonas_image_tv(val, show_volcanoes, show_hotspots)
            else:  # "plotly": path previo (4 charts responsive, stable_keys)
                _render_4_zonas_inner(val, show_volcanoes, show_hotspots,
                                      "1x4", height, minimal=True,
                                      stable_keys=True, uniform_size=True)
        elif kind == "volcan":  # zoom a un volcán: sus 3 productos centrados
            _render_volcan_zoom_tv(val, show_hotspots, height)
        elif kind == "volcat_row":  # VOLCAT altura, los N volcanes en fila
            _render_volcat_zoom_row_tv(val, height)
        else:  # volcat_zonas: las 4 zonas VOLCAT lado a lado (como RGB)
            _render_volcat_zonas_tv(height)

    # NOTA: antes habia un PRE-FETCH SINCRONO del proximo slot aca. Se quito
    # (jun 2026): bloqueaba el thread del fragment DESPUES del render. El
    # pre-calentamiento ahora vive en prewarm_tv_caches() (hilo daemon, NO
    # bloquea) -> ver abajo.


# ── Productor-consumidor del Modo Sala TV (jun 2026) ─────────────────
# PROBLEMA: el fragment foreground componia el PNG del slot en linea. Con cache
# frio (tras un REINICIO del servidor — el cache de st.cache_data es del proceso,
# un reload no lo enfria pero un restart si), componer eumetsat_ash tardaba ~54s
# (RAMMB falla intermitente en ash -> reintentos). Durante esos 54s el fragment
# no producia salida nueva y, con el override de stale, el frame PREVIO (p.ej.
# SO2) quedaba congelado nitido = "queda mucho tiempo en la misma escena".
#
# SOLUCION: desacoplar computo de display. Un hilo daemon PRODUCTOR computa los
# PNG de cada slot en background y los deja en _TV_PRODUCED; el fragment SOLO LEE
# de ahi (instantaneo, nunca bloquea). Si un slot aun no esta listo (primeros
# ~60s tras un restart), muestra un placeholder y sigue rotando. VOLCAT se sirve
# con plotly desde cache (el productor lo mantiene caliente).
import threading as _threading
# clave -> (PNG, {nombre de la imagen: hora UTC de lo dibujado, o None})
_TV_PRODUCED: dict[str, tuple[bytes, dict]] = {}
_TV_PRODUCER: _threading.Thread | None = None
_TV_PRODUCER_LOCK = _threading.Lock()  # arranque exactamente-una-vez del hilo
_TV_LAST_SEEN = 0.0  # epoch de la ultima vez que se RENDERIZO la sala TV
# ({volcán: señal VOLCAT}, hora en que se calculó) o None si aún no hay.
_TV_SENALES: tuple | None = None
TV_SENALES_MAX_MIN = 10    # más viejo que esto, el resumen se declara sin dato
TV_PRODUCER_PERIOD_S = 20  # cada cuanto el productor refresca todos los slots
TV_PRODUCER_IDLE_S = 60    # si nadie mira la sala hace mas de esto, el productor
                          # se queda OCIOSO (no compone) -> libera CPU para que
                          # navegar a otros modos sea fluido (fix HF). (jun 2026)


def _emit_tv_png(png: bytes) -> None:
    """Muestra un PNG LLENANDO el viewport, centrado, sin distorsion.

    CLAVE (fix jun 2026): antes el <img> usaba width/height:auto + max-* -> el
    navegador lo mostraba a su tamano NATIVO (~1246px) sin agrandarlo, asi que
    en una pantalla de sala grande se veia CHICO. Ahora el <img> ocupa el
    viewport completo (100vw, y el alto que deja la franja) y object-fit:contain ESCALA la imagen
    para llenar la dimension mayor preservando el aspecto (sin recorte ni
    deformacion).

    POR URL, NO EN BASE64 (nov-2026): el PNG iba inline en el HTML, asi que
    cada aparicion del slot reenviaba ~1 MB por el websocket aunque fuera el
    mismo PNG de la vuelta anterior (medido: 99,6 MB por ciclo de 10 min en
    tv=1, mas de la mitad repetidos). `st.image` manda solo una URL
    /media/<hash>: el mismo PNG da la misma URL y el navegador lo reutiliza.
    El estilo va acotado al contenedor `tv_png` y con mas especificidad que la
    regla global del Modo Sala para `stImage` (72vw + object-fit:fill, pensada
    para VOLCAT): sin eso el grid de 4 zonas y el zoom de volcan se
    deformarian y los anillos de distancia dejarian de ser circulos."""
    with st.container(key="tv_png"):
        st.markdown(
            "<style>"
            ".st-key-tv_png [data-testid='stImage'],"
            ".st-key-tv_png [data-testid='stImageContainer']"
            "{width:100vw !important;}"
            ".st-key-tv_png [data-testid='stImage'] img"
            "{display:block; width:100vw !important;"
            f" height:calc(100vh - {TV_FRANJA_ALTO}) !important;"
            " object-fit:contain !important;}"
            "</style>",
            unsafe_allow_html=True,
        )
        st.image(png)


def _tv_placeholder(msg: str) -> None:
    st.markdown(
        f"<div style='color:#d29922; text-align:center; padding:4rem; "
        f"font-size:1.05rem;'>⏳ {msg}</div>",
        unsafe_allow_html=True,
    )


def prewarm_tv_caches(show_hotspots: bool = True, volcan_zooms=None):
    """Arranca el hilo PRODUCTOR del Modo Sala TV, uno por proceso; si murió,
    arranca otro (se llama en cada vuelta de la rotación).

    El productor corre en loop cada TV_PRODUCER_PERIOD_S y deja en _TV_PRODUCED
    el PNG de cada slot RGB y de cada zoom de volcan, y mantiene caliente el
    cache de VOLCAT. El fragment foreground solo lee -> nunca bloquea (ver el
    bloque de comentario arriba). Defensivo: cualquier fallo se traga.
    """
    import threading

    global _TV_PRODUCER
    if _TV_PRODUCER is not None and _TV_PRODUCER.is_alive():
        return
    zooms = volcan_zooms if volcan_zooms is not None else TV_VOLCAN_ZOOMS

    def _rgb_png(product):
        try:
            ts = tuple(_recent_ts(product, n=3))
            if ts:
                hecho = _compose_4_zonas_png(product, ts, True, show_hotspots)
                if hecho:
                    _TV_PRODUCED[f"rgb:{product}"] = hecho
        except Exception:
            pass

    def _produce_once():
        from datetime import datetime, timezone

        # ORDEN: lo RAPIDO primero para que la sala muestre algo en ~10s tras un
        # restart; eumetsat_ash (compose ~54s con cache frio por los reintentos
        # de RAMMB) va AL FINAL para no demorar el resto. Una vez cacheado todo,
        # cada ciclo es instantaneo.
        for product in [p for p in PRODUCT_LIST if p != "eumetsat_ash"]:
            _rgb_png(product)
        # VOLCAT: calentar el render que use el foreground segun el modo.
        # 4 zonas -> recorte georef (_volcat_map_only). 3 zonas (ssec_overlay)
        # -> imagen SSEC completa con overlays (_volcat_image_with_overlays).
        try:
            from dashboard.views.volcat_viewer import (
                _volcat_colorbar_split_vertical, _volcat_colorbar_strip,
                _volcat_image_with_overlays, _volcat_latest_cached,
                _volcat_map_only)
            for _zona, sector, instr, _vb in _volcat_zone_specs():
                meta = _volcat_latest_cached(sector, instr, "Ash_Height")
                if not meta:
                    continue
                if VOLCAT_ZONAS_4:
                    _volcat_map_only(meta["image_url"], meta.get("latlon_url"),
                                     meta.get("coords") or {})
                    _volcat_colorbar_strip(meta["image_url"])  # tira colorbar
                else:
                    _volcat_image_with_overlays(
                        meta["image_url"], meta.get("volcanoes_url"),
                        meta.get("latlon_url"))
            # Sectores del slot volcat_row (zoom VOLCAT a los N volcanes en fila):
            # resolve_volcat_sector puede devolver un sector DEDICADO que no está en
            # _volcat_zone_specs (hoy Calbuco -> Calbuco_1_km). Sin calentarlo, esa
            # celda hacía la API + 2 descargas SSEC en el foreground del fragment cada
            # vez que expiraba el TTL — bloqueo visible en la sala 24/7. (audit ago-2026)
            from src.fetch.volcat_api import resolve_volcat_sector
            from src.volcanos import get_volcano
            _zone_sectors = {s for _z, s, _i, _v in _volcat_zone_specs()}
            _zoom_sectors = set()
            for name in zooms:
                v = get_volcano(name)
                if v is None:
                    continue
                try:
                    _zoom_sectors.add(resolve_volcat_sector(v))
                except Exception:
                    continue
            for sector, instr in _zoom_sectors:
                if sector in _zone_sectors:
                    continue          # ya calentado arriba
                meta = _volcat_latest_cached(sector, instr, "Ash_Height")
                if not meta:
                    continue
                _volcat_map_only(meta["image_url"], meta.get("latlon_url"),
                                 meta.get("coords") or {})
                _volcat_colorbar_split_vertical(meta["image_url"])
        except Exception:
            pass
        # Resumen por volcán de la franja VOLCAT. Reutiliza los PNG recién
        # calentados; se calcula aquí para no trabar la rotación.
        global _TV_SENALES
        try:
            from dashboard.volcat_senal import crateres_nacionales, senales_volcat
            _TV_SENALES = (senales_volcat(crateres=crateres_nacionales()),
                           datetime.now(timezone.utc))
        except Exception:
            logger.exception("resumen VOLCAT de la sala")
        # Volcan zoom: PNG compuesto.
        for name in zooms:
            try:
                now = datetime.now(timezone.utc)
                bucket = f"{now:%Y%m%d%H}{(now.minute // 5) * 5:02d}"
                hecho = _volcan_zoom_png(name, bucket, show_hotspots)
                if hecho:
                    _TV_PRODUCED[f"volcan:{name}"] = hecho
            except Exception:
                pass
        # eumetsat_ash al final (el lento).
        if "eumetsat_ash" in PRODUCT_LIST:
            _rgb_png("eumetsat_ash")

    def _producer():
        import time as _time
        while True:
            # Solo componer si la sala TV se vio hace poco. Si nadie la mira, el
            # hilo NO consume CPU (las composiciones PIL retienen el GIL y
            # trababan la navegacion a otros modos en HF). (jun 2026)
            if _time.time() - _TV_LAST_SEEN < TV_PRODUCER_IDLE_S:
                try:
                    _produce_once()
                except Exception:
                    pass
            _time.sleep(TV_PRODUCER_PERIOD_S)

    # Revisar, crear y arrancar bajo el mismo candado: sin él, dos sesiones que
    # entran a la vez dejan dos productores. (fix audit)
    with _TV_PRODUCER_LOCK:
        if _TV_PRODUCER is not None and _TV_PRODUCER.is_alive():
            return
        t = threading.Thread(target=_producer, name="tv-producer", daemon=True)
        try:
            from streamlit.runtime.scriptrunner import add_script_run_ctx
            add_script_run_ctx(t)
        except Exception:
            pass
        t.start()
        _TV_PRODUCER = t


@st.fragment(run_every=f"{ROTATION_SECONDS}s")
def _rotating_grid_4_zonas(show_volcanoes: bool, show_hotspots: bool,
                            layout: str = "1x4", height: int = 820,
                            session_key: str = "zonas_rot_idx",
                            chrome: bool = True,
                            include_volcat: bool = False):
    """Auto-rotate productos en loop: GeoColor -> Ash -> SO2 [-> VOLCAT].

    El intervalo lo fija ROTATION_SECONDS de este modulo (no lo escribas a mano
    aca: el docstring decia 10s cuando la constante ya valia 15).

    chrome=True: muestra banner "ROTANDO PRODUCTOS" arriba.
    chrome=False: solo las imágenes, sin banner — modo TV puro.
    include_volcat=True: agrega VOLCAT (altura de pluma, 3 zonas) como 4to
        item de la rotacion. Util para la pantalla de sala 24/7 que no se
        toca manualmente.

    El indice del producto vive en st.session_state.
    """
    # Rotacion: 3 RGB de RAMMB + opcionalmente VOLCAT (altura) como 4to.
    rotation = list(PRODUCT_LIST) + (["volcat"] if include_volcat else [])
    _label = {**PRODUCT_OPTIONS, "volcat": "VOLCAT · Altura de pluma"}

    if session_key not in st.session_state:
        st.session_state[session_key] = 0
    idx = st.session_state[session_key] % len(rotation)
    current = rotation[idx]
    next_idx = (idx + 1) % len(rotation)
    next_product = rotation[next_idx]

    if chrome:
        # Banner de rotacion arriba (modo normal con toolbar)
        st.markdown(
            f"<div style='background:linear-gradient(90deg, rgba(204,51,17,0.2), "
            f"rgba(238,119,51,0.2)); border-left:4px solid #ff6644; "
            f"padding:0.5rem 0.9rem; border-radius:4px; margin-bottom:0.4rem; "
            f"display:flex; justify-content:space-between; align-items:center; "
            f"font-size:0.9rem;'>"
            f"<span style='color:#ff6644; font-weight:700;'>"
            f"🔄 ROTANDO PRODUCTOS · cada {ROTATION_SECONDS}s</span>"
            f"<span style='color:#e0e0e0;'>Mostrando: <b>{_label[current]}</b> "
            f"→ próximo: {_label[next_product]}</span></div>",
            unsafe_allow_html=True,
        )
    elif current == "volcat":
        # Leyenda compacta VOLCAT (no aplica render_compact_legend de RGB).
        st.markdown(
            f"<div style='display:flex; justify-content:space-between; "
            f"align-items:center; background:rgba(17,24,34,0.85); "
            f"padding:0.3rem 0.8rem; border-radius:4px; font-size:0.82rem;'>"
            f"<span style='color:#ff6644; font-weight:700;'>🔄 VOLCAT · "
            f"Altura de pluma (km AMSL)</span>"
            f"<span style='color:#8899aa;'>SSEC/CIMSS · Pavolonis 2013 · "
            f"GOES-19 · {len(_volcat_zone_specs())} zonas</span></div>",
            unsafe_allow_html=True,
        )
    else:
        # Modo TV puro RGB: leyenda compacta interpretativa que cambia con
        # el producto. Status badge a la derecha con scan + refresh.
        from dashboard.map_helpers import render_compact_legend, render_scan_status_badge
        ts_for_status = _recent_ts(current, n=1)
        scan_dt_status = parse_rammb_ts(ts_for_status[0]) if ts_for_status else None
        render_compact_legend(
            current, tv=True, symbols=("volcano", "hotspot"),
            extra_left=(f"<span style='color:#ff6644; font-weight:700; "
                        f"margin-right:0.2rem;'>🔄</span>"),
            extra_right=render_scan_status_badge(scan_dt_status, ROTATION_SECONDS),
        )

    st.session_state[session_key] = next_idx
    if current == "volcat":
        _render_volcat_zonas_tv(height)
    else:
        _render_4_zonas_inner(current, show_volcanoes, show_hotspots, layout, height,
                              minimal=not chrome)


@st.fragment(run_every=f"{REFRESH_SECONDS}s")
def _grid_4_zonas(product: str, show_volcanoes: bool, show_hotspots: bool,
                  layout: str = "2x2", height: int = 720):
    """Renderiza las 4 zonas en grilla.

    layout:
        '2x2'  — 2 filas de 2 columnas (default, balanceado)
        '1x4'  — 1 fila de 4 columnas (monitor 24/7 horizontal)
    height: altura en px de cada plot.
    """
    _render_4_zonas_inner(product, show_volcanoes, show_hotspots, layout, height)


def _uniform_aspect_bounds() -> dict:
    """Bounds de las 4 zonas ajustados a un MISMO aspect ratio visual.

    Cada zona tiene aspect distinto (lon*cos_lat/lat) por la correccion
    1/cos_lat, asi que en el TV se veian de tamanos muy dispares (Norte
    grande, Austral chica). Aca igualamos el aspect al de la zona mas
    'ancha' (Norte) ENSANCHANDO el lon de las australes (manteniendo el
    centro y la latitud). NO deforma (mantiene scaleanchor) y NO recorta
    volcanes (solo agrega oceano/Argentina a los lados). Con columnas
    iguales, las 4 quedan del MISMO tamano y robustas al redimensionar.
    Cacheado a nivel modulo (los bounds no cambian). (jun 2026)
    """
    global _UNIFORM_BOUNDS_CACHE
    if _UNIFORM_BOUNDS_CACHE is not None:
        return _UNIFORM_BOUNDS_CACHE
    zones = ["norte", "centro", "sur", "austral"]

    def _asp(zb):
        cl = float(np.cos(np.radians((zb["lat_min"] + zb["lat_max"]) / 2)))
        return (zb["lon_max"] - zb["lon_min"]) * cl / (zb["lat_max"] - zb["lat_min"])

    target = max(_asp(VOLCANIC_ZONES[z]) for z in zones)
    out = {}
    for z in zones:
        zb = VOLCANIC_ZONES[z]
        cl = float(np.cos(np.radians((zb["lat_min"] + zb["lat_max"]) / 2)))
        lat_span = zb["lat_max"] - zb["lat_min"]
        lon_span_new = target * lat_span / cl
        lon_c = (zb["lon_min"] + zb["lon_max"]) / 2
        out[z] = {
            "lat_min": zb["lat_min"], "lat_max": zb["lat_max"],
            "lon_min": lon_c - lon_span_new / 2,
            "lon_max": lon_c + lon_span_new / 2,
        }
    _UNIFORM_BOUNDS_CACHE = out
    return out


_UNIFORM_BOUNDS_CACHE: dict | None = None


# ── FEATURE FLAG: render del grid de 4 zonas en el Modo Sala TV ──────
# "image"  = grid de 4 zonas compuesto en UNA imagen PIL estatica (default,
#            jun 2026). Mismo patron robusto que el slot de zoom-volcan: sin
#            ResizeObserver ni Plotly.react, no hay glitch al rotar NI el bug
#            del 4to panel que no montaba con los charts Plotly + stable_keys.
# "plotly" = los 4 charts Plotly responsive con stable_keys (comportamiento
#            previo). Se preserva para revert facil — editar esta constante.
TV_ZONAS_RENDER = "image"


def _draw_geo_lines(d, pts, xy, color=(225, 230, 240), width=1):
    """Dibuja una polilinea lat/lon sobre un ImageDraw (PIL).

    `pts` es lista de (lat, lon); (None, None) corta la linea (segmentos
    separados, como la costa). `xy(lat, lon)->(px, py)` es la proyeccion del
    tile. PIL recorta lo que cae fuera del tile, asi que dibujamos todo.
    """
    prev = None
    for p in pts:
        if not p or p[0] is None:
            prev = None
            continue
        cur = xy(p[0], p[1])
        if prev is not None:
            d.line([prev, cur], fill=color, width=width)
        prev = cur


def _compose_4_zonas_png(product: str, timestamps: tuple,
                         show_volcanoes: bool, show_hotspots: bool):
    """(PNG, {zona: hora UTC}) de las 4 zonas; None sin timestamps."""
    return _sin_memorizar_fallas(_compose_4_zonas_cacheado, product, timestamps,
                                 show_volcanoes, show_hotspots)


@st.cache_data(ttl=900, show_spinner=False)
def _compose_4_zonas_cacheado(product: str, timestamps: tuple,
                              show_volcanoes: bool, show_hotspots: bool,
                              ph: int = 700):
    """Compone las 4 zonas RGB (Norte/Centro/Sur/Austral) en UNA imagen PNG.

    Por que imagen y no 4 charts Plotly: en el Modo Sala TV el fragment
    re-renderiza cada slot y Plotly (con responsive=True + stable_keys) era
    fragil — el 4to panel (austral) a veces no montaba y habia lag/parpadeo en
    la transicion. st.image es estatico (sin ResizeObserver) -> robusto. Mismo
    patron que _compose_volcan_panels (el slot de zoom-volcan ya lo usa).

    Usa bounds de aspect UNIFORME (las 4 zonas del mismo tamano visual) y
    dibuja en PIL: imagen RGB + triangulos de volcanes + diamantes de hotspots
    + header de zona. Cacheado por (product, timestamps, flags) -> apariciones
    repetidas del slot = instantaneas (misma ventaja que _zone_frame_cached).
    """
    import io
    from concurrent.futures import ThreadPoolExecutor

    from PIL import Image, ImageDraw

    from dashboard.map_helpers import _load_geo
    from dashboard.utils import fmt_chile, parse_rammb_ts
    from dashboard.views.modo_guardia_volcan import _load_font, _zoom_res_label

    if not timestamps:
        return None
    geo = _load_geo()  # {"coast": [...], "border": [...]} en (lat, lon)
    ub = _uniform_aspect_bounds()
    zones = ["norte", "centro", "sur", "austral"]
    label_h = 50  # banda mas alta: nombre + hora (UTC+local) + resolucion
    gap = 6
    # OJO: el PNG compuesto (ph=700) se AGRANDA ~1.46x al llenar pantalla, asi
    # que las fuentes hay que pedirlas chicas aca para que en pantalla queden
    # ~parejas con las de VOLCAT (plotly, que renderiza a tamano real). (jun 2026)
    f_zone = _load_font(16)
    f_time = _load_font(15)   # hora UTC+local DESTACADA (blanca)
    f_res = _load_font(12)    # resolucion (mas chica, gris)
    f_volc = _load_font(9)

    def _fetch(zk):
        used_ts = used_zoom = None
        sin_dato = 1.0
        try:
            img, used_ts, used_zoom, sin_dato = _zone_frame(
                product, timestamps, zk, True)
        except Exception:
            logger.exception("zona %s %s", zk, product)
            img = None
        hs, hs_dt = [], None
        if show_hotspots:
            try:
                hs, hs_dt = _hotspots_zone(zk)
            except Exception:
                # Incluye FDCFNoVerificable. El fallo NO queda cacheado 5 min,
                # y el aviso se dibuja en la banda de la zona.
                hs, hs_dt = [], None
        return zk, img, hs, used_ts, used_zoom, hs_dt, sin_dato

    with ThreadPoolExecutor(max_workers=4) as ex:
        fetched = {r[0]: r[1:] for r in ex.map(_fetch, zones)}

    tiles = []
    horas: dict = {}
    for zk in zones:
        img, hs, used_ts, used_zoom, hs_dt, sin_dato = fetched[zk]
        horas[ZONE_LABELS[zk]] = parse_rammb_ts(used_ts) if used_ts else None
        b = ub[zk]
        lon_span = b["lon_max"] - b["lon_min"]
        lat_span = b["lat_max"] - b["lat_min"]
        cos_lat = max(0.1, float(np.cos(np.radians(
            (b["lat_min"] + b["lat_max"]) / 2))))
        pw = max(120, int(round(ph * lon_span * cos_lat / lat_span)))

        def _xy(lat, lon):
            return ((lon - b["lon_min"]) / lon_span * pw,
                    label_h + (b["lat_max"] - lat) / lat_span * ph)

        tile = Image.new("RGB", (pw, ph + label_h), (10, 14, 20))
        if img is not None:
            pim = Image.fromarray(np.asarray(img, dtype="uint8")).convert("RGB")
            tile.paste(pim.resize((pw, ph)), (0, label_h))
        d = ImageDraw.Draw(tile)
        if img is None:
            d.text((pw // 2 - 30, label_h + ph // 2), "sin imagen",
                   fill=(120, 130, 145), font=f_volc)

        # Frontera de Chile (costa + limite andino), con HALO oscuro para que
        # se vea sobre nubes blancas: linea oscura ancha primero, clara fina
        # encima -> contorno visible sobre cualquier fondo. (fix jun 2026)
        if img is not None:
            for pts in (geo.get("coast", []), geo.get("border", [])):
                _draw_geo_lines(d, pts, _xy, color=(25, 28, 36), width=3)
                _draw_geo_lines(d, pts, _xy, color=(235, 240, 250), width=1)

        # Volcanes: triangulo cyan con contorno OSCURO (visible sobre blanco)
        # para TODOS. Los NOMBRES se colocan greedy anti-encimado: se intentan
        # TODOS, pero se salta el label si su caja choca con uno ya puesto.
        # Prioritarios primero (ganan el lugar). Halo negro (stroke) -> legible
        # sobre nubes. Asi se ven todos los que entran, sin pisarse. (jun 2026)
        if show_volcanoes and img is not None:
            in_zone = [v for v in CATALOG if v.zone != "test"
                       and b["lat_min"] <= v.lat <= b["lat_max"]
                       and b["lon_min"] <= v.lon <= b["lon_max"]]
            for v in in_zone:
                vx, vy = _xy(v.lat, v.lon)
                draw_volcano_marker_pil(d, vx, vy, size=6)
            placed = []

            def _hit(a):
                return any(not (a[2] < p[0] or a[0] > p[2]
                                or a[3] < p[1] or a[1] > p[3]) for p in placed)

            order = sorted(in_zone,
                           key=lambda v: (v.name not in PRIORITY_VOLCANOES, v.lat))
            for v in order:
                vx, vy = _xy(v.lat, v.lon)
                try:
                    tw = d.textlength(v.name, font=f_volc)
                except Exception:
                    tw = len(v.name) * 6
                # Texto a la IZQUIERDA del volcan (la pluma se va al este): el
                # nombre termina antes del triangulo y no tapa la pluma.
                tx, ty = vx - 7 - tw, vy - 6
                try:
                    bb = d.textbbox((tx, ty), v.name, font=f_volc, stroke_width=2)
                except Exception:
                    bb = (tx, ty, tx + tw, ty + 12)
                if _hit(bb):
                    continue
                d.text((tx, ty), v.name, fill=(255, 255, 255), font=f_volc,
                       stroke_width=2, stroke_fill=(0, 0, 0))
                placed.append(bb)
        # Hot spots (diamantes rojos, contorno oscuro para verse sobre blanco)
        if hs:
            for h in hs:
                hx, hy = _xy(h.lat, h.lon)
                d.polygon([(hx, hy - 6), (hx + 6, hy), (hx, hy + 6),
                           (hx - 6, hy)], fill=(255, 51, 0),
                          outline=(15, 18, 24))
        if img is not None and sin_dato:
            d.text((8, label_h + 6), aviso_sin_dato(sin_dato),
                   fill=(255, 170, 68), font=f_res,
                   stroke_width=2, stroke_fill=(0, 0, 0))
        # Header de zona: nombre + hora (UTC + local) + resolucion DESTACADOS.
        d.rectangle([0, 0, pw, label_h], fill=(15, 20, 28))
        zc = ZONE_COLORS[zk]
        rgb_c = tuple(int(zc[i:i + 2], 16) for i in (1, 3, 5))
        d.text((6, 2), ZONE_LABELS[zk], fill=rgb_c, font=f_zone)
        from dashboard.map_helpers import texto_fdcf
        _aviso = texto_fdcf(hs_dt) if show_hotspots else ""
        if _aviso:
            d.text((pw - 6 - d.textlength(_aviso, font=f_res), 6), _aviso,
                   fill=(255, 170, 68), font=f_res)
        if used_ts:
            zdt = parse_rammb_ts(used_ts)
            t1 = f"{zdt.strftime('%H:%M')} UTC · {fmt_chile(zdt)}"
            d.text((6, 26), t1, fill=(236, 241, 250), font=f_time)  # horas blancas
            det = _zoom_res_label(used_zoom)
            if used_ts != timestamps[0]:
                det += " · scan previo"
            if det:
                d.text((10 + d.textlength(t1, font=f_time), 29), det,
                       fill=(170, 184, 198), font=f_res)
        tiles.append(tile)

    total_w = sum(t.width for t in tiles) + gap * (len(tiles) - 1)
    out = Image.new("RGB", (total_w, ph + label_h), (10, 14, 20))
    x = 0
    for t in tiles:
        out.paste(t, (x, 0))
        x += t.width + gap
    buf = io.BytesIO()
    out.save(buf, format="PNG")
    hecho = (buf.getvalue(), horas)
    if any(z[0] is None or z[5] for z in fetched.values()):
        raise _NoMemorizar(hecho)
    return hecho


def aviso_sin_dato(fraccion: float) -> str:
    """Rótulo de una imagen con tiles que no bajaron (la parte con trama)."""
    return f"⚠ sin imagen en el {max(1, round(100 * fraccion))} % (rayado)"


def _render_4_zonas_image_tv(product: str, show_volcanoes: bool,
                             show_hotspots: bool) -> None:
    """Muestra el grid TV de 4 zonas LEYENDO el PNG ya producido en background.

    NUNCA computa en el foreground (eso bloqueaba el fragment ~54s con cache
    frio). Si el productor aun no dejo el PNG (primeros ~60s tras un restart),
    muestra un placeholder y la rotacion sigue. Ver prewarm_tv_caches.
    """
    hecho = _TV_PRODUCED.get(f"rgb:{product}")
    if hecho:
        _emit_tv_png(hecho[0])
    else:
        _tv_placeholder(f"Preparando {PRODUCT_OPTIONS.get(product, product)}: "
                        f"las 4 zonas se cargan en segundo plano…")


def _render_4_zonas_inner(product: str, show_volcanoes: bool, show_hotspots: bool,
                           layout: str, height: int, minimal: bool = False,
                           stable_keys: bool = False,
                           uniform_size: bool = False):
    """Logica compartida entre _grid_4_zonas y _rotating_grid_4_zonas.

    minimal=True: oculta banner status arriba (modo TV puro).
    stable_keys=True: da un `key` fijo por zona a cada st.plotly_chart -> sin
        parpadeo (update in-place).
    uniform_size=True: usa bounds de aspect UNIFORME (todas las zonas del
        mismo tamano visual) + columnas iguales. Para el Modo Sala TV. (jun 2026)
    """
    zbounds = _uniform_aspect_bounds() if uniform_size else None
    timestamps = _recent_ts(product, n=3)
    if not timestamps:
        if minimal:  # TV: mensaje prolijo, no una caja roja de error
            st.markdown(
                "<div style='color:#d29922; text-align:center; padding:4rem; "
                "font-size:1rem;'>⏳ Esperando a RAMMB/CIRA: "
                "reintentando en el próximo ciclo…</div>",
                unsafe_allow_html=True)
        else:
            st.error("RAMMB no respondió.")
        return

    ts = timestamps[0]
    now = datetime.now(timezone.utc)
    try:
        scan_dt = parse_rammb_ts(ts)
        age_min = int((now - scan_dt).total_seconds() / 60)
    except (ValueError, TypeError):
        # Solo un timestamp mal formado. Capturar `Exception` a secas hacia que
        # un error de programacion se presentara al operador como un estado del
        # dato ("Sin scan disponible"), que es la peor forma de fallar en un SDA.
        scan_dt = None
        age_min = None

    # Banner status: los cortes son los medidos, comunes a toda la app.
    from dashboard.map_helpers import COLOR_LATENCIA, nivel_latencia
    nivel = nivel_latencia(age_min)
    bnr_color = COLOR_LATENCIA[nivel]
    bnr_msg = "Sin scan disponible" if age_min is None else (
        f"Scan hace {age_min} min · " + {
            "normal": "al día", "elevada": "RAMMB lento",
            "atrasado": "datos atrasados"}[nivel])

    if not minimal:
        st.markdown(
            f"<div style='background:#0f1418; border-left:4px solid {bnr_color}; "
            f"padding:0.4rem 0.8rem; border-radius:4px; margin-bottom:0.4rem; "
            f"display:flex; justify-content:space-between;'>"
            f"<span style='color:#e0e0e0;'>{PRODUCT_OPTIONS[product]} · "
            f"4 zonas en paralelo</span>"
            f"<span style='color:{bnr_color}; font-weight:600;'>{bnr_msg}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )
        # Leyenda compacta bajo el banner. En modo TV (minimal=True) NO va acá:
        # la pone el rotador como overlay, para no restarle alto al grid.
        from dashboard.map_helpers import render_compact_legend
        render_compact_legend(
            product,
            symbols=(("volcano",) if show_volcanoes else ())
                    + (("hotspot",) if show_hotspots else ()),
        )

    # Layout configurable
    if layout == "1x4":
        rows_zones = [["norte", "centro", "sur", "austral"]]
        n_cols = 4
    else:  # default 2x2
        rows_zones = [["norte", "centro"], ["sur", "austral"]]
        n_cols = 2

    # ── Fetch PARALELO de las 4 zonas ────────────────────────────
    # ThreadPoolExecutor con 4 workers -> todas en paralelo, el tiempo total
    # ~= zona mas lenta. fetch_frame_robust es thread-safe.
    from concurrent.futures import ThreadPoolExecutor
    all_zones = [z for row in rows_zones for z in row]

    ts_key = tuple(timestamps)  # hashable para la cache

    def _fetch_one(zone_key: str):
        # Frame CACHEADO (ya reproyectado) -> 2a+ aparición instantánea.
        img_z, used_ts_z, used_zoom_z, sin_dato_z = _zone_frame(
            product, ts_key, zone_key, bool(zbounds))
        hotspots_z, hs_dt_z = [], None
        if show_hotspots:
            try:
                hotspots_z, hs_dt_z = _hotspots_zone(zone_key)
            except Exception:
                # Idem: incluye FDCFNoVerificable (ver _hotspots_zone).
                hotspots_z, hs_dt_z = [], None
        return (zone_key, img_z, used_ts_z, used_zoom_z, hotspots_z, hs_dt_z,
                sin_dato_z)

    results: dict = {}
    from dashboard.map_helpers import aviso_fdcf_html
    aviso_fdcf = ""
    with ThreadPoolExecutor(max_workers=4) as ex:
        for (zk, img_z, used_ts_z, used_zoom_z, hs_z, hs_dt_z,
             sin_dato_z) in ex.map(_fetch_one, all_zones):
            results[zk] = (img_z, used_ts_z, used_zoom_z, hs_z, sin_dato_z)
            if show_hotspots:
                aviso_fdcf = aviso_fdcf or aviso_fdcf_html(hs_dt_z)
    if aviso_fdcf:
        st.markdown(aviso_fdcf, unsafe_allow_html=True)

    # Hora (UTC + local Chile) + resolucion POR ZONA, destacada en cada panel.
    #
    # OJO: `fmt_chile` y `parse_rammb_ts` NO se re-importan aca. Estan en el
    # import top-level (linea 29) y volver a importarlos LOCALMENTE los convertia
    # en variables locales de toda la funcion — Python decide el ambito al
    # compilar, no al ejecutar. El uso de `parse_rammb_ts` de mas arriba (el del
    # banner de estado) tiraba UnboundLocalError, el `except Exception` lo tragaba
    # y el banner mostraba "Sin scan disponible" para siempre: el semaforo de
    # frescura de la sala no podia ponerse rojo nunca. (audit 2026-08-30)
    from dashboard.views.modo_guardia_volcan import _zoom_res_label

    def _zone_time_html(uts: str, uzoom: int, sin_dato: float) -> str:
        if not uts:
            return ""
        zdt = parse_rammb_ts(uts)
        html = (f"<b style='font-size:18px; color:#ffffff'>"
                f"{zdt.strftime('%H:%M')} UTC · {fmt_chile(zdt)}</b>")
        det = _zoom_res_label(uzoom)
        if uts != ts:
            det += " · ⚠ scan previo"
        if sin_dato:
            det += " · " + aviso_sin_dato(sin_dato)
        if det.strip(" ·"):
            html += (f"<br><span style='font-size:13px; color:#a8b6c4'>"
                     f"{det}</span>")
        return html

    # ── Render serial (debe correr en thread principal Streamlit) ─
    fallback_count = 0
    for row_zones in rows_zones:
        # uniform_size: columnas IGUALES (los bounds ya son de aspect uniforme,
        # asi las 4 imagenes salen del mismo tamano). Si no, proporcionales al
        # aspect para que llenen mejor.
        if uniform_size:
            cols = st.columns(len(row_zones))
        else:
            cols = st.columns([
                (VOLCANIC_ZONES[z]["lon_max"] - VOLCANIC_ZONES[z]["lon_min"])
                * max(0.1, float(np.cos(np.radians(
                    (VOLCANIC_ZONES[z]["lat_min"]
                     + VOLCANIC_ZONES[z]["lat_max"]) / 2))))
                / (VOLCANIC_ZONES[z]["lat_max"] - VOLCANIC_ZONES[z]["lat_min"])
                for z in row_zones])
        for i, zone_key in enumerate(row_zones):
            img, used_ts, used_zoom, hotspots, sin_dato = results[zone_key]
            if used_ts and used_ts != ts:
                fallback_count += 1
            if used_zoom < ZOOM_ZONE:
                fallback_count += 1

            label = ZONE_LABELS[zone_key]

            with cols[i]:
                st.plotly_chart(
                    _zone_fig(img, zone_key, label, hotspots,
                              height=height, show_volcanoes=show_volcanoes,
                              time_label=_zone_time_html(used_ts, used_zoom,
                                                         sin_dato),
                              bounds_override=zbounds[zone_key] if zbounds else None),
                    width='stretch',
                    # responsive=True: plotly escucha resize del iframe
                    # y refit el chart. CRITICO para TV mode donde CSS
                    # fuerza `height: calc(100vh - 56px)` — sin esto el
                    # plot quedaria renderizado al `height` python fijo
                    # (820/900) sin importar el viewport real.
                    config={"displayModeBar": False, "responsive": True},
                    key=f"tvgrid_{zone_key}" if stable_keys else None,
                )


def render():
    # CSS agresivo: oculta header Streamlit, padding mínimo, casi full screen
    st.markdown(
        """
        <style>
          [data-testid="stHeader"] { background: rgba(0,0,0,0); height: 0; }
          .block-container {
            padding-top: 0.4rem !important;
            padding-bottom: 0.4rem !important;
            padding-left: 0.6rem !important;
            padding-right: 0.6rem !important;
            max-width: 100% !important;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Header compacto + selectores en 1 linea
    cols = st.columns([1.6, 1.2, 1.0, 1.2, 1.0, 1.0])
    with cols[0]:
        st.markdown(
            "<div style='font-size:1.2rem; font-weight:800; color:#ff6644; "
            "padding-top:0.3rem;'>🗺 4 ZONAS</div>",
            unsafe_allow_html=True,
        )
    with cols[1]:
        rotate = st.toggle(
            f"🔄 Rotar productos ({ROTATION_SECONDS} s)", value=False, key="zonas_rotate",
            help=f"Cicla productos GeoColor → Ash → SO2 → ... cada "
                 f"{ROTATION_SECONDS}s. Ideal para 1 monitor en sala.",
        )
    with cols[2]:
        if not rotate:
            product = st.selectbox(
                "Producto",
                options=list(PRODUCT_OPTIONS.keys()),
                format_func=lambda k: PRODUCT_OPTIONS[k],
                index=0, key="zonas_product",
                label_visibility="collapsed",
            )
        else:
            product = "eumetsat_ash"  # ignorado en modo rotate
            st.markdown(
                "<div style='color:#888; padding-top:0.5rem; font-size:0.8rem;'>"
                "(rotando)</div>",
                unsafe_allow_html=True,
            )
    with cols[3]:
        layout_label = st.radio(
            "Layout",
            ["1×4 (TV)", "2×2"],
            index=0, key="zonas_layout",
            horizontal=True,
            label_visibility="collapsed",
        )
    with cols[4]:
        show_volcanoes = st.toggle(
            "🔺 Volcanes", value=True, key="zonas_volc",
        )
    with cols[5]:
        show_hotspots = st.toggle(
            "🔥 Hot spots", value=True, key="zonas_hs",
        )

    layout_key = "1x4" if layout_label.startswith("1×4") else "2x2"
    height = 820 if layout_key == "1x4" else 720
    if rotate:
        _rotating_grid_4_zonas(show_volcanoes, show_hotspots,
                                layout=layout_key, height=height,
                                session_key="zonas_rot_idx_main")
    else:
        _grid_4_zonas(product, show_volcanoes, show_hotspots,
                      layout=layout_key, height=height)
