"""Mosaico Modo Guardia: 5 volcanes prioritarios x 3 productos.

FILOSOFIA: barrer de un golpe de vista los volcanes que el turno mira todos
los dias, y hacerlo con los TRES RGB a la vez — Ash detecta ceniza, SO2
detecta el gas y GeoColor da el contexto visible. Una fila por volcan, una
columna por producto. Sin numeros, sin alertas: el experto ve los 15 cuadros
y decide si algo merece zoom.

Por que 5 y no 8 (pedido OVDAS, ago-2026): con 3 productos, 8 filas no entran
en pantalla y cada panel queda demasiado chico para distinguir una pluma. Los
5 estan en config.MOSAICO_VOLCANOES; para cualquier otro volcan del catalogo
esta el sub-tab "Volcan".

Auto-refresh 60s. Cada celda usa el ultimo scan de SU producto.
"""

import logging
from datetime import datetime, timezone

import numpy as np
import plotly.graph_objects as go
import streamlit as st

try:
    from dashboard.style import volcano_marker
    from dashboard.utils import fmt_chile, parse_rammb_ts
    from src.fetch.rammb_slider import (
        fetch_frame_robust_detallado, get_latest_timestamps, zoom_reducido,
        ZOOM_VOLCAN, ZOOM_ZONE,
    )
    from dashboard.map_helpers import RGB_PRODUCTS
    from src.volcanos import get_volcano
except Exception:
    # Streamlit Cloud hot-reload race condition: retry import dentro de funciones.
    # Si esto se ejecuta, hay un bug — log y reraise para que Streamlit muestre el error.
    import logging as _logging
    _logging.exception("Cross-package import fallo top-level — gotcha Streamlit Cloud")
    raise

logger = logging.getLogger(__name__)

REFRESH_SECONDS = 60
ROTATION_SECONDS = 10
# Radio del bbox por volcan en el mosaico. Canonical en src/config
# (MOSAICO_RADIUS_DEG). Fallback hardcoded por si Streamlit Cloud
# falla el import cross-package durante hot-reload (gotcha CLAUDE.md).
try:
    from src.config import MOSAICO_RADIUS_DEG as RADIUS_DEG
except Exception:
    RADIUS_DEG = 0.5  # ver src/config.py para canonical
# Los 5 volcanes del mosaico. Canonical en src/config (MOSAICO_VOLCANOES).
try:
    from src.config import MOSAICO_VOLCANOES
except Exception:
    MOSAICO_VOLCANOES = ["Nevados de Chillan", "Villarrica", "Calbuco",
                         "Llaima", "Puyehue-Cordon Caulle"]
# Orden de rotación del Modo Sala (arranca en GeoColor, el más legible de un
# vistazo). Los labels y recetas salen de map_helpers.RGB_PRODUCTS.
PRODUCT_LIST_TV = ["geocolor", "eumetsat_ash", "jma_so2"]

# Tamaño de celda del mosaico. De este valor sale el ALTO del plot
# (× MEDIAN_COS_LAT_PRIORITY); el ANCHO lo pone el contenedor de la columna,
# que depende del viewport. Medido en vivo:
#   alto  <  ancho de columna  ->  banda negra a los lados (desperdicia)
#   alto  >  ancho de columna  ->  Plotly RECORTA el frame a los lados
# El óptimo es alto ≈ ancho, y con 3 columnas ese ancho es ~267 px a 1280,
# ~373 a 1600 y ~470 a 1920 (con la barra lateral abierta). Como Streamlit no
# expone el viewport, la elección queda en manos del operador — cada sala
# tiene su pantalla. (pedido OVDAS: paneles más grandes, el scroll no molesta)
CELL_SIZES = {
    "Mediano": 380,    # pantalla ~1280
    "Grande": 490,     # pantalla ~1600  (default)
    "Máximo": 620,     # pantalla ~1920 o modo pantalla completa
}
DEFAULT_CELL_SIZE = "Grande"


@st.cache_data(ttl=30, show_spinner=False)
def _recent_timestamps(product: str, n: int = 5) -> list[str]:
    """Ultimos N timestamps. Cache 30s."""
    return get_latest_timestamps(product, n=n)


def _volcano_frame_with_fallback(product: str, timestamps: list[str],
                                  lat: float, lon: float
                                  ) -> tuple[np.ndarray | None, str | None, int, float]:
    """Fallback de ts + zoom: zoom=4 -> zoom=3 si zoom=4 falla.

    RAMMB intermitentemente no sirve algunos productos en zoom=4.
    Devuelve (img, ts_usado, zoom_usado, sin_dato). zoom=0 si todo fallo;
    sin_dato es la fraccion del cuadro cuyos tiles no bajaron (va rayada).

    Bbox asimetrico (lon expandido por 1/cos_lat) para que la imagen
    descargada cubra una region cuadrada en km — coincide con el plot.
    """
    cos_lat = max(0.1, float(np.cos(np.radians(lat))))
    half_lon = RADIUS_DEG / cos_lat
    bounds = {
        "lat_min": lat - RADIUS_DEG, "lat_max": lat + RADIUS_DEG,
        "lon_min": lon - half_lon, "lon_max": lon + half_lon,
    }
    return fetch_frame_robust_detallado(
        product, timestamps, bounds,
        zoom_preferred=ZOOM_VOLCAN, zoom_fallback=ZOOM_ZONE,
    )


def _array_to_data_url(arr):
    # Lazy import (gotcha Streamlit Cloud — ver CLAUDE.md).
    from dashboard.map_helpers import array_to_data_url
    return array_to_data_url(arr)



RING_RADII_KM = [5, 10, 25, 50]


def _circle_points(lat0: float, lon0: float, radius_km: float, n: int = 48):
    theta = np.linspace(0, 2 * np.pi, n)
    dlat = (radius_km / 111.0) * np.cos(theta)
    dlon = (radius_km / (111.0 * float(np.cos(np.radians(lat0))))) * np.sin(theta)
    return (lat0 + dlat).tolist(), (lon0 + dlon).tolist()


# Colores del infrarrojo propio (`src/process/geocolor_lite.bt_to_pseudo_color_ir`:
# blanco bajo 240 K; sobre eso, café que se oscurece hasta 300 K).
EXPLICACION_IR = ("Infrarrojo propio (10,3 µm), no color real: blanco es nube alta y "
                  "fría (bajo 240 K); café, más oscuro mientras más tibio.")


def rotulo_hires(img, info: dict, ref_dt: datetime | None = None) -> tuple[str, str]:
    """(texto, color) del rótulo de una celda hi-res: qué es, resolución y hora.

    Por qué: de noche la misma opción entrega un infrarrojo de 2 km y se rotulaba
    "1 km/px", más fino que RAMMB cuando es más grueso. La resolución se mide en la
    imagen (`radius_deg` a cada lado), no se escribe a mano. La hora va siempre: el
    hi-res puede ser hasta HIRES_MAX_AGE_MIN más viejo que las celdas vecinas.
    """
    from dashboard.views.modo_guardia_volcan import HIRES_AVISO_ATRASO_MIN
    info = info or {}
    que, color = {
        "ir_pseudo": ("INFRARROJO PROPIO", "#ffaa55"),
        "visible_mono": ("HI-RES MONO", "#00ddff"),
        "visible_color": ("HI-RES COLOR", "#33aaff"),
    }.get(info.get("render"), ("HI-RES", "#33aaff"))
    km_px = 2 * float(info.get("radius_deg") or 0.5) * 111.0 / img.shape[0]
    texto = f"{que} · ~{km_px:.1f} km/px".replace(".", ",")
    try:
        dt = datetime.fromisoformat(info["scan_dt_iso"])
        dt = dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except (KeyError, TypeError, ValueError):
        return texto + " · sin hora ⚠", "#ffaa55"
    texto += f" · {dt:%H:%M} UTC"
    atraso = int((ref_dt - dt).total_seconds() / 60) if ref_dt else 0
    if atraso >= HIRES_AVISO_ATRASO_MIN:
        return texto + f" ⚠ {atraso} min más viejo", "#ffaa55"
    return texto, color


def es_zoom_reducido(product: str, zoom_usado: int) -> bool:
    """True si RAMMB entregó menos detalle del que publica. Los códigos negativos
    son hi-res propio: no es RAMMB, así que no hay nada reducido."""
    return bool(zoom_usado and zoom_usado > 0
                and zoom_reducido(product, zoom_usado, ZOOM_VOLCAN))


def aviso_sin_hires(modo: str) -> str:
    """Por qué ninguna celda GeoColor salió en hi-res, sin culpar a nadie a ciegas."""
    from dashboard.views.modo_guardia_volcan import HIRES_MAX_AGE_MIN
    if modo == "mono_05km":
        return ("**Hi-res mono: no hay imagen vigente.** Se arma sólo de día, porque usa "
                f"luz visible, y aquí vale {HIRES_MAX_AGE_MIN} min. Lo que ves es "
                "GeoColor de RAMMB.")
    return (f"**Hi-res color: no hay imagen de menos de {HIRES_MAX_AGE_MIN} min.** El "
            "proceso que la arma puede estar atrasado. Lo que ves es GeoColor de RAMMB.")


def _render_mini(img: np.ndarray | None, lat: float, lon: float, name: str,
                 height: int = 420, show_rings: bool = False,
                 target_width_px: int | None = None,
                 zoom_used: int | None = None,
                 rotulo: tuple[str, str] | None = None,
                 product: str | None = None,
                 sin_dato: float = 0.0):
    """Mini-plot cuadrado con bbox compensado por latitud.

    `height` se usa solo si `target_width_px=None`. Si se pasa width,
    el height se calcula como `width * cos_lat` para que el plot llene
    el container sin barras negras arriba/abajo (porque scaleanchor
    requiere proporcion exacta entre x e y en pantalla).
    """
    fig = go.Figure()
    cos_lat = max(0.1, float(np.cos(np.radians(lat))))
    # Si nos pasaron target_width_px, derivamos height para que el plot
    # llene el container sin espacio negro. Usamos un cos_lat MEDIANO
    # (no el del volcan especifico) porque sino las miniaturas de
    # diferente latitud quedan con altura distinta y desalinean el grid.
    # 0.78 = mediana de los 8 priority volcanos (~lat -38°).
    # Lascar (lat -23, cos=0.92) tendra pequena banda lateral pero el
    # grid queda alineado fila a fila.
    if target_width_px is not None:
        MEDIAN_COS_LAT_PRIORITY = 0.78
        height = max(200, int(target_width_px * MEDIAN_COS_LAT_PRIORITY))
    # span en km equivalente: RADIUS_DEG * 111 km. Lon en grados se expande
    # por 1/cos_lat para preservar el mismo span en km horizontal.
    half_lat = RADIUS_DEG
    half_lon = RADIUS_DEG / cos_lat
    bounds = {
        "lat_min": lat - half_lat, "lat_max": lat + half_lat,
        "lon_min": lon - half_lon, "lon_max": lon + half_lon,
    }
    if img is not None:
        fig.add_layout_image(
            source=_array_to_data_url(img),
            xref="x", yref="y",
            x=bounds["lon_min"], y=bounds["lat_max"],
            sizex=2 * half_lon, sizey=2 * half_lat,
            sizing="stretch", layer="below",
        )
    # Anillos de distancia (debajo del marcador) + label de km
    if show_rings:
        for r_km in RING_RADII_KM:
            lats, lons = _circle_points(lat, lon, r_km)
            fig.add_trace(go.Scatter(
                x=lons, y=lats, mode="lines",
                line=dict(color="rgba(255,255,255,0.35)", width=0.8, dash="dot"),
                hoverinfo="skip", showlegend=False,
            ))
            # Label "{r_km} km" justo arriba del cruce norte de cada anillo
            fig.add_annotation(
                x=lon, y=lat + (r_km / 111.0),
                text=f"{r_km}", showarrow=False,
                font=dict(size=8, color="rgba(255,255,255,0.75)"),
                bgcolor="rgba(0,0,0,0.55)", borderpad=1,
            )
    fig.add_trace(go.Scatter(
        x=[lon], y=[lat], mode="markers",
        marker=volcano_marker("zone"),
        hovertemplate=f"<b>{name}</b><extra></extra>",
        showlegend=False,
    ))
    # constrain="domain" en AMBOS ejes: con scaleanchor y sin esto, el default
    # de Plotly es constrain="range" y ENSANCHA el rango para cumplir el aspecto,
    # ignorando el range que se pide aca. Con el contenedor angosto del primer
    # render la escena se dispara y no vuelve. (audit 2026-08-30)
    fig.update_xaxes(range=[bounds["lon_min"], bounds["lon_max"]],
                     showgrid=False, visible=False, constrain="domain")
    fig.update_yaxes(range=[bounds["lat_min"], bounds["lat_max"]],
                     showgrid=False, visible=False,
                     scaleanchor="x", scaleratio=1.0 / cos_lat,
                     constrain="domain")
    # Nombre del volcan: annotation EN COORDENADAS DE DATOS (no paper).
    # Si fuera paper, scaleanchor empuja el text al espacio negro afuera
    # de la imagen. En coords de datos, queda siempre adentro del bbox
    # visible — esquina sup-izq de la imagen real.
    fig.add_annotation(
        x=bounds["lon_min"], y=bounds["lat_max"],
        xref="x", yref="y",
        text=f"<b>{name}</b>", showarrow=False,
        font=dict(size=12, color="#ffffff"),
        bgcolor="rgba(0,0,0,0.65)", borderpad=3,
        xanchor="left", yanchor="top",
        xshift=4, yshift=-4,
    )
    # Rótulo abajo a la derecha: el del hi-res propio viene armado
    # (`rotulo_hires`); el de RAMMB dice zoom y resolución.
    if rotulo or zoom_used:
        if rotulo:
            badge_text, badge_color = rotulo
        else:
            kmpx = {4: "1.7", 3: "3.4", 2: "6.8"}.get(zoom_used, "?")
            badge_text = f"z={zoom_used} · {kmpx}km/px"
            # Naranja = fallback REAL: el frame vino más grueso de lo que el
            # producto publica. Ash/SO2 a z=3 es su máximo (bandas IR de 2 km)
            # y va en verde; sin producto se conserva el criterio viejo.
            degradado = (zoom_reducido(product, zoom_used, ZOOM_VOLCAN)
                         if product else zoom_used < ZOOM_VOLCAN)
            badge_color = "#ff9933" if degradado else "#3fb950"
        fig.add_annotation(
            x=bounds["lon_max"], y=bounds["lat_min"],
            xref="x", yref="y",
            text=badge_text,
            showarrow=False,
            font=dict(size=9, color=badge_color),
            bgcolor="rgba(0,0,0,0.7)", borderpad=2,
            xanchor="right", yanchor="bottom",
            xshift=-3, yshift=3,
        )
    if img is not None and sin_dato:
        from dashboard.views.zonas_fullscreen import aviso_sin_dato
        fig.add_annotation(
            x=bounds["lon_min"], y=bounds["lat_min"], xref="x", yref="y",
            text=aviso_sin_dato(sin_dato), showarrow=False,
            font=dict(size=11, color="#ffaa44"),
            bgcolor="rgba(0,0,0,0.7)", borderpad=2,
            xanchor="left", yanchor="bottom", xshift=3, yshift=3,
        )
    fig.update_layout(
        height=height, margin=dict(l=0, r=0, t=0, b=0), autosize=True,
        paper_bgcolor="#0a0e14", plot_bgcolor="#0a0e14",
    )
    if img is None:
        fig.add_annotation(
            text="sin datos",
            xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False,
            font=dict(color="#556", size=11),
        )
    return fig


def hora_celda(ts: str | None, ahora: datetime) -> str:
    """Hora y edad de la imagen de UNA celda. La cabecera sólo lleva la del Ash, y un
    SO2 detenido hace horas se leía con esa hora."""
    try:
        dt = parse_rammb_ts(ts)
        edad = int((ahora - dt).total_seconds() / 60)
    except Exception:
        return ""
    from dashboard.map_helpers import alerta_edad
    return f"{dt:%H:%M} UTC (hace {edad} min){alerta_edad(edad)}"


@st.cache_data(ttl=120, show_spinner=False)
def _hires_for_volcano_cached(volcano_name: str, mode: str = "color"):
    """Wrapper cacheado del fetch hi-res. Cache 2 min para no spamear."""
    from src.fetch.hires_cache import fetch_hires_for_volcano
    return fetch_hires_for_volcano(volcano_name, mode=mode)


@st.fragment(run_every=f"{REFRESH_SECONDS}s")
def _grid_fragment(cell_px: int = None, use_hires: bool = False,
                   hires_mode: str = "color"):
    """Grid 5 volcanes × 3 productos, auto-refresh cada 60s.

    Una FILA por volcán y una COLUMNA por producto (Ash / GeoColor / SO2),
    igual que el sub-tab "Volcán" pero para los 5 volcanes que
    el turno mira a diario. Antes eran 8 volcanes × 1 producto seleccionable:
    con 3 productos, 8 filas no entran en pantalla y cada panel queda
    demasiado chico para distinguir una pluma. (pedido OVDAS, ago-2026)
    """
    cell_px = cell_px or CELL_SIZES[DEFAULT_CELL_SIZE]
    now = datetime.now(timezone.utc)
    # Timestamps por producto: cada RGB de RAMMB publica a su propio ritmo, así
    # que pedir uno solo y reusarlo forzaría fallbacks innecesarios.
    ts_by_prod = {pid: _recent_timestamps(pid, n=5) for pid, _l, _r in RGB_PRODUCTS}
    if not any(ts_by_prod.values()):
        st.error("RAMMB no respondió. Se reintenta solo en unos segundos.")
        return

    ref_ts = ts_by_prod.get("eumetsat_ash") or next(
        (t for t in ts_by_prod.values() if t), [])
    scan_dt = None
    try:
        scan_dt = parse_rammb_ts(ref_ts[0])
        age_min = int((now - scan_dt).total_seconds() / 60)
        scan_label = f"{scan_dt.strftime('%H:%M UTC')} (hace {age_min} min)"
    except Exception:
        scan_label = ref_ts[0] if ref_ts else "sin hora"

    rings_str = " / ".join(str(r) for r in RING_RADII_KM)
    st.markdown(
        f"<div style='background:#0f1418; border-left:4px solid #ff6644; "
        f"padding:0.6rem 1rem; border-radius:4px; margin-bottom:0.8rem; "
        f"display:flex; justify-content:space-between; align-items:center;'>"
        f"<div style='color:#e0e0e0;'>{len(MOSAICO_VOLCANOES)} prioritarios "
        f"× 3 productos &middot; "
        f"<span style='color:#9aaabb; font-size:0.85rem;'>"
        f"⊙ anillos {rings_str} km desde el crater</span></div>"
        f"<div style='color:#9aaabb; font-size:0.85rem;'>Scan Ash RGB {scan_label} · "
        f"render {now.strftime('%H:%M:%S')} UTC</div></div>",
        unsafe_allow_html=True,
    )

    # Una leyenda por columna, alineada con el grid (mismo patrón que el
    # sub-tab "Volcán"). Los anillos van siempre en el mosaico;
    # hot spots no se dibujan acá.
    from dashboard.map_helpers import render_compact_legend
    _leg_cols = st.columns(3)
    for _c, (_pid, _lbl, _rec) in zip(_leg_cols, RGB_PRODUCTS):
        with _c:
            if use_hires and _pid == "geocolor":
                # La tira de GeoColor nombra a CIRA; aquí la imagen es propia o de
                # RAMMB según la celda, y cada una lo dice.
                st.caption("GeoColor: cada celda dice abajo si es hi-res propio "
                           "(NOAA L1b), con su hora, o RAMMB.")
                continue
            render_compact_legend(_pid, height_px=32,
                                  symbols=("volcano", "rings"))

    # ── Descarga PARALELA de las 15 celdas ───────────────────────────
    # En serie son 15 requests RAMMB encadenados (~20 s con cache fría); el
    # pool las resuelve en ~el tiempo de la más lenta. fetch_frame_robust es
    # thread-safe (mismo patrón que el grid de 4 zonas).
    from concurrent.futures import ThreadPoolExecutor

    fallback_ts = 0
    fallback_zoom = 0
    hires_used = 0
    hires_fallback = 0

    volcs = [(n, get_volcano(n)) for n in MOSAICO_VOLCANOES]
    volcs = [(n, v) for n, v in volcs if v is not None]
    jobs = [(n, v, pid) for n, v in volcs for pid, _l, _r in RGB_PRODUCTS]

    def _one(job):
        name, v, pid = job
        # Hi-res sólo aplica al panel GeoColor: el cache NOAA es color real /
        # IR, no tiene equivalente de las recetas Ash ni SO2.
        if use_hires and pid == "geocolor":
            arr, info = _hires_for_volcano_cached(name, mode=hires_mode)
            # Mismo tope de edad que la grilla de volcán: pasado eso, RAMMB.
            from datetime import datetime, timezone
            from dashboard.views.modo_guardia_volcan import (
                HIRES_MAX_AGE_MIN, _hires_age_min)
            _edad_hires = (_hires_age_min(info, datetime.now(timezone.utc))
                           if info else None)
            if (arr is not None and _edad_hires is not None
                    and _edad_hires <= HIRES_MAX_AGE_MIN):
                return (job, arr, None, (-2 if hires_mode == "mono_05km" else -1),
                        info, 0.0)
        tss = ts_by_prod.get(pid) or []
        if not tss:
            return job, None, None, 0, None, 0.0
        img, used_ts, used_zoom, sin_dato = _volcano_frame_with_fallback(
            pid, tss, v.lat, v.lon)
        return job, img, used_ts, used_zoom, None, sin_dato

    with ThreadPoolExecutor(max_workers=6) as ex:
        results = {(job[0], job[2]): resto
                   for job, *resto in ex.map(_one, jobs)}

    for name, v in volcs:
        cols = st.columns(3)
        for i, (pid, label, recipe) in enumerate(RGB_PRODUCTS):
            img, used_ts, used_zoom, hires_info, sin_dato = results.get(
                (name, pid), (None, None, 0, None, 0.0))
            rotulo = (rotulo_hires(img, hires_info, scan_dt)
                      if hires_info is not None else None)
            if hires_info is not None:
                recipe = (EXPLICACION_IR if hires_info.get("render") == "ir_pseudo"
                          else "Visible, armado por nosotros con NOAA L1b")
            if hires_info is not None or used_zoom in (-1, -2):
                hires_used += 1
            elif use_hires and pid == "geocolor":
                hires_fallback += 1
            tss = ts_by_prod.get(pid) or []
            if used_ts and tss and used_ts != tss[0]:
                fallback_ts += 1
            if es_zoom_reducido(pid, used_zoom):
                fallback_zoom += 1
            with cols[i]:
                st.plotly_chart(
                    # La fila ya identifica al volcán: sólo la primera celda
                    # repite el nombre, las otras dos llevan el producto. Así
                    # un panel suelto nunca queda sin decir QUÉ es.
                    _render_mini(img, v.lat, v.lon,
                                 f"{name} · {label}" if i == 0 else label,
                                 target_width_px=cell_px, show_rings=True,
                                 zoom_used=used_zoom, product=pid,
                                 sin_dato=sin_dato, rotulo=rotulo),
                    width='stretch',
                    config={"displayModeBar": False},
                    key=f"mosaico_{name}_{pid}",
                )
                hora = hora_celda(used_ts, now) if hires_info is None else ""
                st.markdown(
                    f"<div style='font-size:0.68rem; color:#9aaabb; "
                    f"margin-top:-0.6rem;'>{recipe}{' · ' if hora else ''}{hora}</div>",
                    unsafe_allow_html=True,
                )

    if use_hires:
        # Distinguir 3 casos al user: todo OK / parcial fallback / TODO fallback
        if hires_used == 0:
            st.warning(aviso_sin_hires(hires_mode))
        else:
            st.caption(
                f"🔬 Hi-res NOAA activo (sólo GeoColor) · {hires_used}/"
                f"{len(MOSAICO_VOLCANOES)} paneles con hi-res, "
                f"{hires_fallback} con RAMMB")

    notes = []
    if fallback_ts:
        notes.append(f"{fallback_ts} con scan previo")
    if fallback_zoom:
        notes.append(f"{fallback_zoom} con zoom reducido (RAMMB no sirvió "
                     "el zoom del producto)")
    if notes:
        st.caption("ℹ " + " · ".join(notes))


# ── Mosaico de la sala: que las 5 escenas ocupen la pantalla ─────────
# QUÉ: una fila de 5 o dos filas (3 + 2), según la forma de la ventana. POR
# QUÉ: cada escena es cuadrada (±radio en lat y lon). En una fila el lado es
# ancho/5 y en 16:9 deja más de la mitad de la pared vacía; en dos filas es la
# mitad del alto. Conviene una fila sólo si ancho/5 > alto/2, o sea con la
# ventana más ancha que 2,5 veces el alto útil. Lo decide el navegador con una
# media query, porque el servidor no sabe qué pantalla hay enfrente.
TV_MOSAICO_CABECERA_PX = 44
_TV_MOSAICO_CSS = f"""<style>
  .st-key-tv_mosaico_leyenda {{
    position: fixed !important; top: 0; left: 0; right: 0; z-index: 900;
    height: {TV_MOSAICO_CABECERA_PX}px; overflow: hidden;
    padding-left: 100px !important; justify-content: center;
  }}
  .st-key-tv_mosaico_leyenda .tv-legend {{
    background: none !important; min-height: 0 !important;
    padding: 0 12px 0 0 !important; column-gap: 0.6em !important;
    row-gap: 0 !important; line-height: 1.3;
    font-size: clamp(11px, 0.72vw, 18px) !important;
  }}
  .st-key-tv_mosaico {{
    --alto: calc(100vh - {TV_MOSAICO_CABECERA_PX}px);
    position: fixed !important; top: {TV_MOSAICO_CABECERA_PX}px;
    left: 0; right: 0; bottom: 0; overflow: hidden;
    display: grid !important; gap: 4px !important; padding: 0 4px;
    grid-template-columns: repeat(6, 1fr);
    grid-template-rows: repeat(2, calc((var(--alto) - 8px) / 2));
  }}
  .st-key-tv_mosaico > * {{
    grid-column: span 2; width: 100% !important; margin: 0 !important;
    height: 100% !important; overflow: hidden !important;
  }}
  /* este marco trae el alto de Python y recortaba la parte de abajo */
  .st-key-tv_mosaico [data-testid="stFullScreenFrame"] {{
    height: 100% !important;
  }}
  /* la segunda fila, de dos, va centrada */
  .st-key-tv_mosaico > *:nth-child(4) {{ grid-column: 2 / span 2; }}
  .st-key-tv_mosaico [data-testid="stPlotlyChart"],
  .st-key-tv_mosaico [data-testid="stPlotlyChart"] > div,
  .st-key-tv_mosaico iframe {{
    height: calc((var(--alto) - 8px) / 2) !important; min-height: 0 !important;
  }}
  @media (min-aspect-ratio: 7/3) {{
    .st-key-tv_mosaico {{
      grid-template-columns: repeat(5, 1fr);
      grid-template-rows: calc(var(--alto) - 4px);
    }}
    .st-key-tv_mosaico > *,
    .st-key-tv_mosaico > *:nth-child(4) {{ grid-column: auto; }}
    .st-key-tv_mosaico [data-testid="stPlotlyChart"],
    .st-key-tv_mosaico [data-testid="stPlotlyChart"] > div,
    .st-key-tv_mosaico iframe {{
      height: calc(var(--alto) - 4px) !important;
    }}
  }}
</style>"""


@st.fragment(run_every=f"{ROTATION_SECONDS}s")
def _grid_fragment_tv(session_key: str = "tv_mosaico_rot_idx"):
    """Modo TV puro: los 5 prioritarios llenando la pantalla, rotando
    productos GeoColor -> Ash -> SO2 cada ROTATION_SECONDS, con anillos.

    En la sala se proyecta un producto a la vez y rota, así que cada volcán
    puede ocupar más pantalla que en el panel interactivo.
    """
    if session_key not in st.session_state:
        st.session_state[session_key] = 0
    idx = st.session_state[session_key] % len(PRODUCT_LIST_TV)
    current = PRODUCT_LIST_TV[idx]
    st.session_state[session_key] = (idx + 1) % len(PRODUCT_LIST_TV)

    timestamps = _recent_timestamps(current, n=5)
    volcs = [v for v in map(get_volcano, MOSAICO_VOLCANOES) if v is not None]

    def _one(v):
        return _volcano_frame_with_fallback(current, timestamps, v.lat, v.lon)

    cuadros = []
    if timestamps:
        # En paralelo: en serie, con caché fría, la descarga duraba más que el
        # turno del producto. fetch_frame_robust_detallado es thread-safe.
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=5) as ex:
            cuadros = list(ex.map(_one, volcs))

    # La edad es la de la escena MÁS VIEJA en pantalla, no la del último scan
    # publicado: un volcán puede haber caído al scan previo.
    usados = [ts for _img, ts, _z, _s in cuadros]
    scan_dt = (parse_rammb_ts(min(usados)) if usados and all(usados) else None)

    from dashboard.map_helpers import render_compact_legend, render_scan_status_badge
    st.markdown(_TV_MOSAICO_CSS, unsafe_allow_html=True)
    with st.container(key="tv_mosaico_leyenda"):
        render_compact_legend(
            current, tv=True, symbols=("volcano", "rings"),
            extra_left=(f"<span style='color:#ff6644; font-weight:700; "
                        f"margin-right:0.2rem;'>🔄 Mosaico "
                        f"{len(MOSAICO_VOLCANOES)} ·</span>"),
            extra_right=render_scan_status_badge(scan_dt, ROTATION_SECONDS),
        )

    if not timestamps:
        st.error("RAMMB no respondió.")
        return

    with st.container(key="tv_mosaico"):
        for v, (img, _ts, used_zoom, sin_dato) in zip(volcs, cuadros):
            st.plotly_chart(
                _render_mini(img, v.lat, v.lon, v.name,
                             target_width_px=460, show_rings=True,
                             zoom_used=used_zoom, product=current,
                             sin_dato=sin_dato),
                width='stretch',
                # responsive: el alto lo pone el CSS, no `height`.
                config={"displayModeBar": False, "responsive": True},
                key=f"tvmosaico_{v.name}",
            )


def _live_panel():
    """Toolbar + grid con auto-refresh.

    Ya no hay selector de producto: el grid muestra los TRES a la vez (una
    columna cada uno), que es el punto de la vista.
    """
    cols_top = st.columns([3, 1.5, 2.6])
    with cols_top[0]:
        hires_mode = st.radio(
            "Resolucion",
            ["RAMMB normal", "Hi-res color", "Hi-res mono (sólo de día)"],
            index=0, key="mosaico_hires_mode", horizontal=True,
            help="RAMMB normal: GeoColor de CIRA, a unos 1,7 km por píxel.\n\n"
                 "Hi-res color: armado por nosotros con datos NOAA L1b. De día, "
                 "visible a 0,5 km; de noche, infrarrojo de 2 km, más grueso que "
                 "RAMMB.\n\n"
                 "Hi-res mono: sólo la banda visible más fina, 0,5 km, de día.",
        )
    with cols_top[1]:
        # El tamaño óptimo depende del ANCHO de la pantalla (ver CELL_SIZES):
        # Streamlit no expone el viewport, así que lo elige el operador.
        size_label = st.radio(
            "Tamaño",
            list(CELL_SIZES.keys()),
            index=list(CELL_SIZES).index(DEFAULT_CELL_SIZE),
            key="mosaico_cell_size", horizontal=True,
            help="Alto de cada celda. Si ves los bordes del recuadro "
                 "RECORTADOS, baja un paso; si ves franjas negras a los "
                 "lados, sube uno. Depende del ancho de tu pantalla: "
                 "Mediano ~1280 px · Grande ~1600 · Máximo ~1920 o "
                 "modo pantalla completa.",
        )
    with cols_top[2]:
        if "mono" in hires_mode:
            st.caption("ℹ Sólo la columna GeoColor, y sólo de día: usa luz visible. "
                       "Sin imagen vigente, la celda vuelve a RAMMB.")
        elif hires_mode == "Hi-res color":
            st.caption("ℹ Sólo la columna GeoColor. De día, visible a 0,5 km; de "
                       "noche, un infrarrojo de 2 km: para la noche conviene RAMMB.")

    use_hires = hires_mode != "RAMMB normal"
    hires_mode_arg = "mono_05km" if "mono" in hires_mode else "color"
    _grid_fragment(cell_px=CELL_SIZES[size_label], use_hires=use_hires,
                   hires_mode=hires_mode_arg)
    st.markdown(
        "<div style='text-align:center; color:#445566; font-size:0.75rem; "
        "margin-top:0.8rem; padding-top:0.5rem; border-top:1px solid #223;'>"
        "<i>Sin métricas automáticas. Si algo llama la atención en una "
        "celda, ir a 'Modo Guardia → Volcán' para ver ese "
        "volcán con anillos, viento y captura.</i></div>",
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
        "padding-bottom:0.6rem; border-bottom:2px solid #223; margin-bottom:0.6rem;'>"
        "<div style='font-size:1.5rem; font-weight:800; color:#ff6644;'>"
        "🗺 MOSAICO CHILE</div>"
        "<div style='font-size:0.85rem; color:#7a8a9a;'>"
        "5 prioritarios × 3 productos</div></div>",
        unsafe_allow_html=True,
    )
    _live_panel()
