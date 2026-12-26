"""Comparador unificado: 3 modos en una sola vista.

Modos:
  1. Antes / Despues — mismo volcan, 2 timestamps. Detecta cambios temporales.
  2. 2 Volcanes — 2 volcanes, mismo timestamp. Compara estados simultaneos.
  3. Diff Temporal — mismo volcan, sustraccion |img(t2) - img(t1)|. Resalta
     cambios pixel a pixel (zonas brillantes = cambio fuerte).

Filosofia operacional: el experto compara dos imagenes mentalmente todo el
tiempo. Esta vista lo hace explicito y reproducible. Sin metricas
automaticas — el ojo del volcanologo decide.

Uso:
  - Antes/Despues: detectar plumas que aparecieron en las ultimas N horas.
  - 2 Volcanes: cross-check entre volcanes vecinos (¿hay nube comun? ¿algo
    afecta a ambos? ¿solo a uno?).
  - Diff Temporal: alertar visualmente sobre que pixeles cambiaron — util
    cuando los dos frames se ven similares pero hay cambio sutil.
"""

import logging
from datetime import datetime, timedelta, timezone

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from dashboard.style import volcano_marker
from dashboard.utils import fmt_chile, parse_rammb_ts
from src.fetch.rammb_slider import (
    fetch_frame_for_bounds, fetch_frame_robust,
    get_latest_timestamps, zoom_reducido, ZOOM_VOLCAN, ZOOM_ZONE,
)
from src.volcanos import CATALOG, PRIORITY_VOLCANOES, get_volcano

logger = logging.getLogger(__name__)

RADIUS_DEG = 0.35  # ~38 km, mismo que Modo Guardia Volcan
N_TIMESTAMPS = 36  # ultimas 6h (cadencia 10 min)

PRODUCT_OPTIONS = {
    "eumetsat_ash": "Ash RGB",
    "geocolor": "GeoColor",
    "jma_so2": "SO2 RGB",
}


# ── Cache helpers ────────────────────────────────────────────────────

try:
    from src.cache_ttl import TTL_TIMESTAMPS_LIST
except Exception:
    TTL_TIMESTAMPS_LIST = 30  # ver src/cache_ttl.py


@st.cache_data(ttl=TTL_TIMESTAMPS_LIST, show_spinner=False)
def _list_timestamps(product: str, n: int = N_TIMESTAMPS) -> list[str]:
    """Lista los ultimos N timestamps. Cache TTL_TIMESTAMPS_LIST (30s)."""
    return get_latest_timestamps(product, n=n)


def _frame_robust(product: str, ts_target: str, all_timestamps: list[str],
                  lat: float, lon: float
                  ) -> tuple[np.ndarray | None, str | None, int]:
    """Busca el frame para `ts_target`. Si falla, prueba ts adyacentes y zoom=3.

    El comparador requiere un timestamp especifico (no el mas reciente),
    pero queremos robustez: si el ts pedido no tiene tile, probamos
    ±2 timestamps cerca del pedido. Y zoom=3 si zoom=4 no carga.
    """
    # Construir lista priorizando el ts pedido, luego sus vecinos cronologicos
    if ts_target not in all_timestamps:
        ordered_ts = [ts_target] + all_timestamps
    else:
        idx = all_timestamps.index(ts_target)
        # ts pedido + vecinos: -1, +1, -2, +2
        nearby = [ts_target]
        for delta in (-1, 1, -2, 2):
            j = idx + delta
            if 0 <= j < len(all_timestamps):
                nearby.append(all_timestamps[j])
        ordered_ts = nearby

    bounds = {
        "lat_min": lat - RADIUS_DEG, "lat_max": lat + RADIUS_DEG,
        "lon_min": lon - RADIUS_DEG, "lon_max": lon + RADIUS_DEG,
    }
    return fetch_frame_robust(
        product, ordered_ts, bounds,
        zoom_preferred=ZOOM_VOLCAN, zoom_fallback=ZOOM_ZONE,
    )


# ── Helpers viz ──────────────────────────────────────────────────────

def _array_to_data_url(arr):
    # Lazy import (gotcha Streamlit Cloud — ver CLAUDE.md).
    from dashboard.map_helpers import array_to_data_url
    return array_to_data_url(arr)



def _plot_frame(img: np.ndarray | None, lat: float, lon: float,
                volcan_name: str, title: str, height: int = 580):
    fig = go.Figure()
    bounds_box = {
        "lat_min": lat - RADIUS_DEG, "lat_max": lat + RADIUS_DEG,
        "lon_min": lon - RADIUS_DEG, "lon_max": lon + RADIUS_DEG,
    }
    if img is not None:
        fig.add_layout_image(
            source=_array_to_data_url(img),
            xref="x", yref="y",
            x=bounds_box["lon_min"], y=bounds_box["lat_max"],
            sizex=2 * RADIUS_DEG, sizey=2 * RADIUS_DEG,
            sizing="stretch", layer="below",
        )
    fig.add_trace(go.Scatter(
        x=[lon], y=[lat], mode="markers",
        marker=volcano_marker("focus"),
        hovertemplate=f"<b>{volcan_name}</b><extra></extra>",
        showlegend=False,
    ))
    cos_lat = max(0.1, float(np.cos(np.radians(lat))))
    # constrain="domain" en AMBOS ejes: con scaleanchor y sin esto, el default
    # de Plotly es constrain="range" y ENSANCHA el rango para cumplir el aspecto,
    # ignorando el range que se pide aca. Con el contenedor angosto del primer
    # render la escena se dispara y no vuelve. (audit 2026-08-30)
    fig.update_xaxes(range=[bounds_box["lon_min"], bounds_box["lon_max"]],
                     showgrid=False, visible=False, constrain="domain")
    fig.update_yaxes(range=[bounds_box["lat_min"], bounds_box["lat_max"]],
                     showgrid=False, visible=False,
                     scaleanchor="x", scaleratio=1.0 / cos_lat,
                     constrain="domain")
    fig.update_layout(
        title=dict(text=title, font=dict(size=12, color="#e0e0e0"), x=0.02),
        height=height, margin=dict(l=0, r=0, t=28, b=0),
        paper_bgcolor="#0a0e14", plot_bgcolor="#0a0e14",
    )
    if img is None:
        fig.add_annotation(
            text="Sin imagen disponible",
            xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False,
            font=dict(color="#7a8a9a", size=14),
        )
    return fig


def _compute_diff(img1: np.ndarray, img2: np.ndarray) -> np.ndarray:
    """|img2 - img1| en cada canal, normalizado a uint8.

    Resalta zonas que cambiaron entre los dos frames. Pixeles que se
    mantuvieron iguales aparecen oscuros (cerca de cero); pixeles que
    cambiaron mucho aparecen brillantes (cerca de 255).

    Las imagenes deben tener mismo tamaño. Si difieren se redimensiona
    img1 a la forma de img2.
    """
    if img1.shape != img2.shape:
        from PIL import Image as PILImage
        h, w = img2.shape[:2]
        img1 = np.array(PILImage.fromarray(img1).resize((w, h)))
    a = img1.astype(np.int16)
    b = img2.astype(np.int16)
    diff = np.abs(b - a).astype(np.uint8)
    return diff


def _plot_diff(diff: np.ndarray, lat: float, lon: float, volcan_name: str,
               title: str, height: int = 700):
    """Plot del diff con realce — fondo oscuro, cambios brillantes."""
    # Realzar contraste: gamma + amplificacion
    enhanced = np.clip(diff.astype(np.float32) * 2.2, 0, 255).astype(np.uint8)
    return _plot_frame(enhanced, lat, lon, volcan_name, title, height=height)


# ── UI Helpers ───────────────────────────────────────────────────────

def _ts_format(ts: str) -> str:
    """20260425221000 -> '22:10 UTC (25-Apr)'."""
    try:
        dt = parse_rammb_ts(ts)
        return dt.strftime("%H:%M UTC (%d-%b)")
    except Exception:
        return ts


def _ts_age_label(ts: str, now: datetime) -> str:
    try:
        dt = parse_rammb_ts(ts)
        age_min = int((now - dt).total_seconds() / 60)
        if age_min < 60:
            return f"hace {age_min} min"
        h = age_min // 60
        m = age_min % 60
        return f"hace {h}h {m}min"
    except Exception:
        return "sin hora"


def _rotulo_scan(ts_pedido: str, ts_usado: str | None, product: str,
                 zoom: int) -> str:
    """Hora del scan que SE VE, y la pedida si no fue la misma.

    RAMMB a veces no tiene el scan pedido y se muestra el vecino: rotularlo con
    la hora pedida afirma una imagen que no está en pantalla.
    """
    if not ts_usado:
        return f"{_ts_format(ts_pedido)} · sin imagen"
    avisos = []
    if ts_usado != ts_pedido:
        avisos.append(f"pedido {_ts_format(ts_pedido)[:5]}")
    # Aviso de zoom: sólo si el frame vino más grueso de lo que el producto
    # publica (`zoom_reducido`). Ash y SO2 topan en zoom 3 (bandas IR de
    # 2 km): marcarlos siempre dejaba el aviso encendido y nadie lo leía.
    if zoom_reducido(product, zoom, ZOOM_VOLCAN):
        avisos.append("zoom 3")
    return _ts_format(ts_usado) + (" ⚠ " + ", ".join(avisos) if avisos else "")


def _selector_scan(rotulo: str, opciones: list[str], defecto: int, key: str) -> str:
    """Selector de hora que recuerda la HORA, no su posición en la lista.

    Con el índice como valor, cada scan nuevo corría la lista un lugar y la
    imagen cambiaba sola. Mientras nadie toque el selector sigue al valor por
    defecto (así "AHORA" avanza con los scans); una hora elegida queda fija
    hasta que sale de la lista, y ahí se avisa.
    """
    memoria = f"_scan_elegido_{key}"

    def _guardar():
        st.session_state[memoria] = st.session_state[key]

    elegido = st.session_state.get(memoria)
    perdido = elegido is not None and elegido not in opciones
    if perdido:
        del st.session_state[memoria]
    st.session_state[key] = (elegido if elegido in opciones
                             else opciones[defecto])
    ts = st.selectbox(rotulo, options=opciones, format_func=_ts_format,
                      key=key, on_change=_guardar)
    if perdido:
        st.caption(f"⚠ {_ts_format(elegido)} ya no está en la lista.")
    return ts


# ── Volcanes ofrecidos ───────────────────────────────────────────────
# Todo el catalogo, con los prioritarios primero (marcados con ★), igual que
# Replay y la grilla de volcan. Antes solo estaban los 8 prioritarios, y para
# comparar contra una anomalia de otro volcan (Lastarria, nov-2026) no habia
# donde. Las opciones son los nombres pelados: la ★ va solo en el rotulo.

def opciones_volcan() -> list[str]:
    prioritarios = [v.name for v in CATALOG if v.name in PRIORITY_VOLCANOES]
    return prioritarios + [v.name for v in CATALOG
                           if v.name not in prioritarios]


def _rotulo_volcan(nombre: str) -> str:
    return f"★ {nombre}" if nombre in PRIORITY_VOLCANOES else nombre


# ── Modos ────────────────────────────────────────────────────────────

def _mode_antes_despues(now: datetime):
    """Mismo volcan, 2 timestamps lado a lado."""
    cols = st.columns([1.5, 1, 1, 1])
    with cols[0]:
        volcan_name = st.selectbox(
            "Volcán",
            options=opciones_volcan(), format_func=_rotulo_volcan,
            index=0, key="comp_ad_volcan",
        )
    with cols[1]:
        product = st.selectbox(
            "Producto",
            options=list(PRODUCT_OPTIONS.keys()),
            format_func=lambda k: PRODUCT_OPTIONS[k],
            index=0, key="comp_ad_prod",
        )
    timestamps = _list_timestamps(product)
    if len(timestamps) < 2:
        st.error("No hay suficientes timestamps disponibles.")
        return
    timestamps_chrono = list(reversed(timestamps))  # mas viejo primero
    with cols[2]:
        ts_a = _selector_scan("ANTES", timestamps_chrono, 0,
                              "comp_ad_ts_a")
    with cols[3]:
        ts_b = _selector_scan("DESPUÉS", timestamps_chrono, -1,
                              "comp_ad_ts_b")

    v = get_volcano(volcan_name)
    if v is None:
        st.error("Volcán no encontrado.")
        return

    all_ts = timestamps  # original API order (most-recent first)
    img_a, used_ts_a, zoom_a = _frame_robust(product, ts_a, all_ts, v.lat, v.lon)
    img_b, used_ts_b, zoom_b = _frame_robust(product, ts_b, all_ts, v.lat, v.lon)

    from dashboard.map_helpers import render_compact_legend
    render_compact_legend(product, symbols=("volcano",))
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            _plot_frame(img_a, v.lat, v.lon, v.name,
                        f"⏪ ANTES · {_rotulo_scan(ts_a, used_ts_a, product, zoom_a)}"
                        f" · {_ts_age_label(used_ts_a or ts_a, now)}",
                        height=620),
            width='stretch',
            config={"displayModeBar": False},
        )
    with c2:
        st.plotly_chart(
            _plot_frame(img_b, v.lat, v.lon, v.name,
                        f"⏩ DESPUÉS · {_rotulo_scan(ts_b, used_ts_b, product, zoom_b)}"
                        f" · {_ts_age_label(used_ts_b or ts_b, now)}",
                        height=620),
            width='stretch',
            config={"displayModeBar": False},
        )

    delta_min = 0
    try:
        delta_min = int((parse_rammb_ts(used_ts_b or ts_b)
                         - parse_rammb_ts(used_ts_a or ts_a)).total_seconds() / 60)
    except Exception:
        pass
    st.caption(
        f"📌 {v.name} · {PRODUCT_OPTIONS[product]} · "
        f"intervalo {delta_min} min ({delta_min // 60}h {delta_min % 60}min) · "
        f"zoom volcán ~38 km radio."
    )


def _mode_dos_volcanes(now: datetime):
    """2 volcanes lado a lado, mismo timestamp."""
    cols = st.columns([1, 1, 1, 1])
    with cols[0]:
        v1 = st.selectbox(
            "Volcán 1", options=opciones_volcan(),
            format_func=_rotulo_volcan, index=0, key="comp_2v_v1",
        )
    with cols[1]:
        v2_options = [v for v in opciones_volcan() if v != v1]
        # Si el valor persistido de Volcán 2 quedó fuera de las opciones (porque
        # el usuario eligió ese mismo en Volcán 1), limpiarlo ANTES de crear el
        # selectbox -> evita StreamlitAPIException. (fix audit jun 2026)
        if st.session_state.get("comp_2v_v2") not in v2_options:
            st.session_state.pop("comp_2v_v2", None)
        v2 = st.selectbox(
            "Volcán 2", options=v2_options, format_func=_rotulo_volcan,
            index=0, key="comp_2v_v2",
        )
    with cols[2]:
        product = st.selectbox(
            "Producto",
            options=list(PRODUCT_OPTIONS.keys()),
            format_func=lambda k: PRODUCT_OPTIONS[k],
            index=0, key="comp_2v_prod",
        )
    timestamps = _list_timestamps(product, n=24)
    if not timestamps:
        st.error("No hay timestamps disponibles.")
        return
    timestamps_chrono = list(reversed(timestamps))
    with cols[3]:
        ts = _selector_scan("Timestamp", timestamps_chrono, -1,
                            "comp_2v_ts")

    vo1 = get_volcano(v1)
    vo2 = get_volcano(v2)
    if vo1 is None or vo2 is None:
        st.error("Volcán no encontrado.")
        return

    all_ts = timestamps
    img1, used_1, zoom_1 = _frame_robust(product, ts, all_ts, vo1.lat, vo1.lon)
    img2, used_2, zoom_2 = _frame_robust(product, ts, all_ts, vo2.lat, vo2.lon)

    from dashboard.map_helpers import render_compact_legend
    render_compact_legend(product, symbols=("volcano",))
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            _plot_frame(img1, vo1.lat, vo1.lon, vo1.name,
                        f"🌋 {vo1.name} · {_rotulo_scan(ts, used_1, product, zoom_1)}",
                        height=620),
            width='stretch',
            config={"displayModeBar": False},
        )
    with c2:
        st.plotly_chart(
            _plot_frame(img2, vo2.lat, vo2.lon, vo2.name,
                        f"🌋 {vo2.name} · {_rotulo_scan(ts, used_2, product, zoom_2)}",
                        height=620),
            width='stretch',
            config={"displayModeBar": False},
        )

    dist_km = 111.0 * float(np.hypot(
        (vo1.lat - vo2.lat),
        (vo1.lon - vo2.lon) * float(np.cos(np.radians((vo1.lat + vo2.lat) / 2))),
    ))
    st.caption(
        ("📌 Comparación simultánea" if used_1 == used_2 else
         "⚠ Los dos paneles son de scans distintos, mira la hora de cada uno")
        + f" · {PRODUCT_OPTIONS[product]} · separación {dist_km:.0f} km · "
        f"scan pedido {_ts_format(ts)} ({_ts_age_label(ts, now)})."
    )


@st.cache_data(ttl=300, show_spinner=False)
def _dia_publicado(product: str, utc_day) -> tuple[list[str], str]:
    """Scans que RAMMB lista para un día UTC, con su estado (cache 5 min)."""
    from src.fetch.historic_rammb import fetch_day_timestamps
    return fetch_day_timestamps(product, utc_day)


def _ventana_publicada(product: str, objetivo: datetime,
                       horas: int = 2) -> tuple[list[str], str]:
    """Scans PUBLICADOS a ±horas del objetivo, del más cercano al más lejano.

    Las horas salen de la lista del día y no se arman a mano: RAMMB nombra cada
    scan con sus segundos reales (20 o 21, cambia con el día) y una hora
    terminada en 00 no existe. La ventana puede cruzar la medianoche UTC, por
    eso se consultan los dos días de sus bordes. Devuelve (scans, estado); el
    estado distingue "RAMMB no conserva ese día" de "RAMMB no respondió".
    """
    margen = timedelta(hours=horas)
    dias = sorted({(objetivo - margen).date(), (objetivo + margen).date()})
    scans, estados = [], []
    for d in dias:
        ts_dia, estado = _dia_publicado(product, d)
        scans.extend(ts_dia)
        estados.append(estado)
    # Distancia en segundos reales: restar los enteros YYYYMMDDHHMMSS salta
    # órdenes de magnitud al cruzar hora, día o mes.
    def _dist_s(ts: str) -> float:
        return abs((parse_rammb_ts(ts) - objetivo).total_seconds())

    cerca = sorted((t for t in scans if _dist_s(t) <= margen.total_seconds()),
                   key=_dist_s)
    if cerca:
        return cerca, "ok"
    return [], ("sin_respuesta" if "sin_respuesta" in estados else
                "no_conservado" if "no_conservado" in estados else "ok")


_MOTIVO_SIN_BASELINE = {
    "sin_respuesta": "RAMMB no respondió al pedir la lista de ese día",
    "no_conservado": "RAMMB no conserva imágenes de ese día",
    "ok": "RAMMB no publicó scans cerca de esa hora",
}


def _mode_baseline(now: datetime):
    """Imagen actual vs imagen de hace N dias (default 7) — mismo volcan,
    mismo producto, misma hora del dia.

    Asume que 'hace N dias' es relativamente 'limpio' (sin actividad nueva).
    El experto compara estado actual vs lo normal del volcan a esa hora.
    """
    cols = st.columns([1.5, 1, 1])
    with cols[0]:
        volcan_name = st.selectbox(
            "Volcán",
            options=opciones_volcan(), format_func=_rotulo_volcan,
            index=0, key="comp_base_volcan",
        )
    with cols[1]:
        product = st.selectbox(
            "Producto",
            options=list(PRODUCT_OPTIONS.keys()),
            format_func=lambda k: PRODUCT_OPTIONS[k],
            index=0, key="comp_base_prod",
        )
    with cols[2]:
        days_ago = st.selectbox(
            "Baseline",
            options=[1, 3, 7, 14, 21],
            format_func=lambda d: f"hace {d} día{'s' if d != 1 else ''}",
            index=2, key="comp_base_days",
        )

    v = get_volcano(volcan_name)
    if v is None:
        st.error("Volcán no encontrado.")
        return

    # Frame actual (latest disponible)
    timestamps_now = _list_timestamps(product, n=5)
    if not timestamps_now:
        st.error("No hay timestamps recientes disponibles.")
        return
    img_now, used_ts_now, zoom_now = _frame_robust(
        product, timestamps_now[0], timestamps_now, v.lat, v.lon,
    )

    # Baseline: la hora del scan que se muestra, N días antes (ventana ±2 h). No
    # la del reloj: RAMMB publica con 17 a 27 min de demora y la luz cambia.
    target_dt = (parse_rammb_ts(used_ts_now or timestamps_now[0])
                 - timedelta(days=days_ago))
    baseline_window, estado_dia = _ventana_publicada(product, target_dt)
    img_base = used_ts_base = None
    if baseline_window:
        img_base, used_ts_base, _ = _frame_robust(
            product, baseline_window[0], baseline_window, v.lat, v.lon,
        )

    if img_now is None and img_base is None:
        st.error(
            "No se pudieron bajar ni el frame actual ni el de baseline. "
            "Prueba otro plazo u otro producto."
        )
        return

    # Labels
    def _label(ts: str | None) -> str:
        if ts is None:
            return "sin imagen"
        try:
            dt = parse_rammb_ts(ts)
            return dt.strftime("%d-%b %H:%M UTC")
        except Exception:
            return ts

    delta_label = ""
    if used_ts_base:
        try:
            actual_base_dt = parse_rammb_ts(used_ts_base)
            delta_min = abs(int((actual_base_dt - target_dt).total_seconds() / 60))
            if delta_min > 10:
                delta_label = f" (a {delta_min} min de la hora pedida)"
        except Exception:
            pass

    if img_base is None:
        motivo = ("la lista existe, pero las imágenes de esa hora no bajaron"
                  if baseline_window else _MOTIVO_SIN_BASELINE[estado_dia])
        st.warning(f"Sin imagen de hace {days_ago} día(s): {motivo}.")

    from dashboard.map_helpers import render_compact_legend
    render_compact_legend(product, symbols=("volcano",))
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            _plot_frame(img_base, v.lat, v.lon, v.name,
                        f"📅 BASELINE · hace {days_ago}d · {_label(used_ts_base)}{delta_label}",
                        height=620),
            width='stretch',
            config={"displayModeBar": False},
        )
    with c2:
        st.plotly_chart(
            _plot_frame(img_now, v.lat, v.lon, v.name,
                        f"⏩ AHORA · {_label(used_ts_now)}",
                        height=620),
            width='stretch',
            config={"displayModeBar": False},
        )

    st.info(
        "ℹ La 'baseline' es la imagen del mismo volcán a la **misma hora del día** "
        f"hace {days_ago} día(s). Asumimos que ese día NO había actividad anómala; "
        "si la había, esta vista no sirve. Útil para detectar **cambios respecto a "
        "lo típico** (cobertura nubosa habitual, sombra de Andes, etc.). "
        "RAMMB conserva un tramo continuo reciente y días sueltos más atrás; "
        "si el día pedido no está, la vista lo dice."
    )


def _mode_diff_temporal(now: datetime):
    """Mismo volcan, sustraccion |img(t2) - img(t1)|."""
    cols = st.columns([1.4, 1, 1, 1])
    with cols[0]:
        volcan_name = st.selectbox(
            "Volcán", options=opciones_volcan(), format_func=_rotulo_volcan,
            index=0, key="comp_diff_volcan",
        )
    with cols[1]:
        product = st.selectbox(
            "Producto",
            options=list(PRODUCT_OPTIONS.keys()),
            format_func=lambda k: PRODUCT_OPTIONS[k],
            index=0, key="comp_diff_prod",
        )
    timestamps = _list_timestamps(product)
    if len(timestamps) < 2:
        st.error("No hay suficientes timestamps disponibles.")
        return
    timestamps_chrono = list(reversed(timestamps))
    with cols[2]:
        # Defaults: hace 6h vs ahora, comunes en operacion
        default_a = max(0, len(timestamps_chrono) - 36)
        ts_a = _selector_scan("ANTES", timestamps_chrono, default_a,
                              "comp_diff_ts_a")
    with cols[3]:
        ts_b = _selector_scan("AHORA", timestamps_chrono, -1,
                              "comp_diff_ts_b")

    v = get_volcano(volcan_name)
    if v is None:
        st.error("Volcán no encontrado.")
        return

    all_ts = timestamps
    img_a, used_ts_a, zoom_a = _frame_robust(product, ts_a, all_ts, v.lat, v.lon)
    img_b, used_ts_b, zoom_b = _frame_robust(product, ts_b, all_ts, v.lat, v.lon)

    if img_a is None or img_b is None:
        st.error("No se pudo bajar uno de los frames (ni en zoom 3 con ts vecinos). "
                 "Prueba otro producto o timestamp.")
        return

    diff = _compute_diff(img_a, img_b)

    # 3 paneles: antes / despues / diff (diff ocupando mas espacio)
    from dashboard.map_helpers import render_compact_legend
    render_compact_legend(product, symbols=("volcano",))
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            _plot_frame(img_a, v.lat, v.lon, v.name,
                        f"⏪ ANTES · {_rotulo_scan(ts_a, used_ts_a, product, zoom_a)}",
                        height=380),
            width='stretch',
            config={"displayModeBar": False},
        )
    with c2:
        st.plotly_chart(
            _plot_frame(img_b, v.lat, v.lon, v.name,
                        f"⏩ AHORA · {_rotulo_scan(ts_b, used_ts_b, product, zoom_b)}",
                        height=380),
            width='stretch',
            config={"displayModeBar": False},
        )

    st.markdown(
        "<div style='background:#0f1418; border-left:4px solid #ff6644; "
        "padding:0.6rem 1rem; border-radius:4px; margin:0.5rem 0;'>"
        "<b style='color:#ff6644;'>🔥 DIFF TEMPORAL</b>"
        "<span style='color:#9aaabb; font-size:0.85rem; margin-left:0.6rem;'>"
        "|AHORA − ANTES| amplificado · zonas brillantes = cambio fuerte · "
        "zonas oscuras = sin cambio</span></div>",
        unsafe_allow_html=True,
    )

    delta_min = 0
    try:
        delta_min = int((parse_rammb_ts(used_ts_b or ts_b)
                         - parse_rammb_ts(used_ts_a or ts_a)).total_seconds() / 60)
    except Exception:
        pass

    st.plotly_chart(
        _plot_diff(diff, v.lat, v.lon, v.name,
                   f"DIFF · {v.name} · Δt = {delta_min // 60}h {delta_min % 60}min "
                   f"({_ts_format(used_ts_a or ts_a)} → {_ts_format(used_ts_b or ts_b)})",
                   height=700),
        width='stretch',
        config={"displayModeBar": False},
    )

    st.caption(
        "ℹ La sustracción se hace en el espacio RGB del producto (no en BT raw). "
        "Cambios espectrales sutiles pueden no aparecer si el RGB ya estaba saturado. "
        "Para análisis cuantitativo usar BTD raw en Ash RGB Viewer."
    )


# ── Render principal ─────────────────────────────────────────────────

def render():
    from dashboard.manuals import render_manual
    render_manual("comparador")
    st.markdown(
        """
        <style>
          [data-testid="stHeader"] { background: rgba(0,0,0,0); height: 0; }
          .block-container { padding-top: 0.6rem !important; padding-bottom: 1rem !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div style='display:flex; align-items:center; justify-content:space-between; "
        "padding-bottom:0.4rem; border-bottom:2px solid #223; margin-bottom:0.6rem;'>"
        "<div style='font-size:1.5rem; font-weight:800; color:#ff6644;'>"
        "🔀 COMPARADOR</div>"
        "<div style='font-size:0.85rem; color:#7a8a9a;'>"
        "Antes/Después · 2 Volcanes · Diff Temporal</div></div>",
        unsafe_allow_html=True,
    )

    now = datetime.now(timezone.utc)
    mode_tabs = st.tabs([
        "⏱ Antes / Después",
        "🌋 2 Volcanes",
        "🔥 Diff Temporal",
        "📅 vs Baseline",
    ])
    with mode_tabs[0]:
        _mode_antes_despues(now)
    with mode_tabs[1]:
        _mode_dos_volcanes(now)
    with mode_tabs[2]:
        _mode_diff_temporal(now)
    with mode_tabs[3]:
        _mode_baseline(now)
