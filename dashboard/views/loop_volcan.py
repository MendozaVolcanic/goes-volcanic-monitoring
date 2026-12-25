"""Loop de un volcan: los 12 scans de las ultimas 2 h.

A diferencia de rammb_viewer (Animacion) que requiere boton 'Cargar' y permite
varias duraciones/scopes, esta vista esta hardcoded para uso operacional rapido:
  - 12 frames (2h ventana)
  - Zoom volcan (~38km radio)
  - Parte en el cuadro MAS NUEVO; "Reproducir" recorre la ventana en ciclo
  - Se actualiza solo: cada minuto mira si hay scan nuevo y, si lo hay, vuelve
    a dibujar parado en ese cuadro

Plotly no reproduce solo dentro de Streamlit y su `animate` no tiene opcion de
ciclo: por eso el boton recibe la secuencia repetida (LOOP_VUELTAS).
"""

import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import numpy as np
import plotly.graph_objects as go
import streamlit as st

try:
    from dashboard.style import volcano_marker
    from dashboard.utils import fmt_both, fmt_both_long, parse_rammb_ts
    from src.fetch.rammb_slider import (
        fetch_frame_detallado, get_latest_timestamps,
        ZOOM_VOLCAN, ZOOM_ZONE,
    )
    from src.volcanos import PRIORITY_VOLCANOES, get_volcano
except Exception:
    # Streamlit Cloud hot-reload race condition: retry import dentro de funciones.
    # Si esto se ejecuta, hay un bug — log y reraise para que Streamlit muestre el error.
    import logging as _logging
    _logging.exception("Cross-package import fallo top-level — gotcha Streamlit Cloud")
    raise

logger = logging.getLogger(__name__)

LOOP_FRAMES = 12  # 12 * 10 min = 2h
LOOP_MS = 600     # por cuadro
# Vueltas por cada "Reproducir": ~12 min, algo mas de lo que tarda el scan
# siguiente en llegar y redibujar el loop.
LOOP_VUELTAS = 100
REFRESH_SECONDS = 60
LOOP_RADIUS_DEG = 0.35
PRODUCT_OPTIONS = {
    "eumetsat_ash": "Ash RGB",
    "geocolor": "GeoColor",
    "jma_so2": "SO2 RGB",
}


def _frame_label(ts: str) -> str:
    """20260425221000 -> '2026-04-25 22:10 UTC · 18:10 Chile (UTC-4)'."""
    try:
        return fmt_both_long(parse_rammb_ts(ts))
    except Exception:
        return ts


class _LoopIncompleto(Exception):
    """Lleva los cuadros que si bajaron, sin dejarlos en cache.

    `st.cache_data` no guarda una llamada que lanza: una falla de RAMMB quedaba
    10 minutos como "no hay cuadros" aunque el servicio ya respondiera.
    """


def _loop_frames(product: str, lat: float, lon: float,
                 timestamps: tuple, zoom: int = ZOOM_VOLCAN) -> list[dict]:
    """Cuadros del loop, de viejo a nuevo. Las fallas se reintentan."""
    try:
        return _fetch_loop_frames(product, lat, lon, timestamps, zoom)
    except _LoopIncompleto as e:
        return e.args[0]


@st.cache_data(ttl=1200, show_spinner=False)
def _fetch_loop_frames(product: str, lat: float, lon: float,
                       timestamps: tuple, zoom: int) -> list[dict]:
    """Baja los `timestamps` para el bbox del volcan (en paralelo).

    Los timestamps van en la clave: con un scan nuevo la entrada es otra, y los
    tiles repetidos salen de la memoria de rammb_slider.
    """
    bounds = {
        "lat_min": lat - LOOP_RADIUS_DEG, "lat_max": lat + LOOP_RADIUS_DEG,
        "lon_min": lon - LOOP_RADIUS_DEG, "lon_max": lon + LOOP_RADIUS_DEG,
    }

    def _one(ts):
        try:
            return ts, *fetch_frame_detallado(product, ts, bounds, zoom=zoom)
        except Exception:
            logger.exception("loop %s %s", product, ts)
            return ts, None, 1.0

    out, completo = [], bool(timestamps)
    with ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(_one, timestamps))
    for ts, img, sin_dato in results:
        completo = completo and img is not None and not sin_dato
        if img is None:
            continue
        label = _frame_label(ts)
        if sin_dato:
            from dashboard.views.zonas_fullscreen import aviso_sin_dato
            label += " · " + aviso_sin_dato(sin_dato)
        out.append({"ts": ts, "label": label, "image": img, "bounds": bounds})
    out.sort(key=lambda f: f["ts"])
    if not completo:
        raise _LoopIncompleto(out)
    return out


def _img_to_b64(arr: np.ndarray) -> str:
    import base64
    import io
    from PIL import Image
    img = Image.fromarray(arr.astype(np.uint8))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


def _build_loop_figure(frames: list[dict], v, height: int = 720) -> go.Figure:
    if not frames:
        return None
    bounds = frames[0]["bounds"]
    lon_min, lon_max = bounds["lon_min"], bounds["lon_max"]
    lat_min, lat_max = bounds["lat_min"], bounds["lat_max"]
    cos_lat = max(0.1, float(np.cos(np.radians(v.lat))))

    base_traces = [
        go.Scatter(x=[lon_min, lon_max], y=[lat_min, lat_max],
                   mode="markers", marker=dict(opacity=0),
                   showlegend=False, hoverinfo="skip"),
        go.Scatter(x=[v.lon], y=[v.lat], mode="markers",
                   marker=volcano_marker("focus"),
                   showlegend=False, hovertemplate=f"<b>{v.name}</b><extra></extra>"),
    ]

    plotly_frames = []
    for i, f in enumerate(frames):
        b64 = _img_to_b64(f["image"])
        plotly_frames.append(go.Frame(
            data=base_traces,
            layout=go.Layout(
                images=[dict(
                    source=f"data:image/png;base64,{b64}",
                    xref="x", yref="y",
                    x=lon_min, y=lat_max,
                    xanchor="left", yanchor="top",
                    sizex=lon_max - lon_min, sizey=lat_max - lat_min,
                    sizing="stretch", layer="below",
                )],
                title_text=f["label"],
            ),
            name=str(i),
        ))

    # Se abre en el cuadro mas NUEVO: parado en el mas viejo, la pestana
    # mostraba una escena de hace casi 2 h como si fuera la actual.
    b64_ultimo = _img_to_b64(frames[-1]["image"])
    orden = [str(i) for i in range(len(frames))]
    fig = go.Figure(
        data=base_traces,
        layout=go.Layout(
            images=[dict(
                source=f"data:image/png;base64,{b64_ultimo}",
                xref="x", yref="y",
                x=lon_min, y=lat_max,
                xanchor="left", yanchor="top",
                sizex=lon_max - lon_min, sizey=lat_max - lat_min,
                sizing="stretch", layer="below",
            )],
            title=dict(text=frames[-1]["label"], x=0.01, xanchor="left",
                       font=dict(size=15, color="#e6edf3")),
            # constrain="domain": sin esto Plotly ensancha el RANGO para cumplir
            # el aspecto de scaleanchor, en vez de encoger el area de dibujo.
            xaxis=dict(range=[lon_min, lon_max], showgrid=False, visible=False,
                       constrain="domain"),
            yaxis=dict(range=[lat_min, lat_max], showgrid=False, visible=False,
                       scaleanchor="x", scaleratio=1.0 / cos_lat,
                       constrain="domain"),
            height=height,
            margin=dict(t=40, b=10, l=10, r=10),
            paper_bgcolor="#0a0e14", plot_bgcolor="#0a0e14",
            updatemenus=[dict(
                # A la derecha y en una fila: a la izquierda tapaban la hora.
                type="buttons", showactive=False, direction="left",
                y=1.0, x=1.0, xanchor="right", yanchor="bottom",
                pad=dict(t=0, l=0),
                buttons=[
                    dict(label="▶ Reproducir", method="animate",
                         args=[orden * LOOP_VUELTAS, dict(
                             frame=dict(duration=LOOP_MS, redraw=True),
                             transition=dict(duration=0), mode="immediate",
                         )]),
                    dict(label="⏸ Pausa", method="animate",
                         args=[[None], dict(
                             frame=dict(duration=0, redraw=False),
                             mode="immediate", transition=dict(duration=0),
                         )]),
                ],
            )],
        ),
        frames=plotly_frames,
    )
    return fig


def render_subtab():
    """Sub-tab Loop 2h: selector volcan + producto + loop que se actualiza."""
    cols = st.columns([2, 1, 1])
    with cols[0]:
        volcan_name = st.selectbox(
            "Volcán", options=PRIORITY_VOLCANOES,
            index=0, key="loop_volcan",
        )
    with cols[1]:
        product = st.selectbox(
            "Producto",
            options=list(PRODUCT_OPTIONS.keys()),
            format_func=lambda k: PRODUCT_OPTIONS[k],
            index=0, key="loop_product",
        )
    with cols[2]:
        st.markdown(
            "<div style='font-size:0.75rem; color:#7a8a9a; padding-top:0.5rem;'>"
            f"{LOOP_FRAMES} cuadros · últimas 2 h · busca scan nuevo cada "
            f"{REFRESH_SECONDS} s</div>",
            unsafe_allow_html=True,
        )

    _loop_vivo(volcan_name, product)


@st.fragment(run_every=f"{REFRESH_SECONDS}s")
def _loop_vivo(volcan_name: str, product: str) -> None:
    """Dibuja el loop y lo rehace sólo cuando llega un scan nuevo.

    Con los mismos timestamps la figura es idéntica y Streamlit no la vuelve a
    montar, así que la reproducción en curso no se corta cada minuto.
    """
    v = get_volcano(volcan_name)
    if v is None:
        st.error("Volcán no encontrado.")
        return

    timestamps = tuple(get_latest_timestamps(product, n=LOOP_FRAMES))
    if not timestamps:
        st.error(f"RAMMB no respondió. Se reintenta en {REFRESH_SECONDS} s.")
        return
    with st.spinner(f"Bajando {LOOP_FRAMES} cuadros de {v.name}…"):
        frames = _loop_frames(product, v.lat, v.lon, timestamps)
        # Fallback zoom 3 si nada cargó
        if not frames:
            frames = _loop_frames(product, v.lat, v.lon, timestamps, ZOOM_ZONE)
            if frames:
                st.caption(f"⚠ Cuadros en zoom 3 (RAMMB no sirvió zoom 4 "
                           f"para {PRODUCT_OPTIONS[product]}).")

    if not frames:
        st.error(f"No bajó ningún cuadro. Se reintenta en {REFRESH_SECONDS} s; "
                 "si sigue, prueba otro producto o volcán.")
        return

    fig = _build_loop_figure(frames, v, height=720)
    from dashboard.map_helpers import alerta_edad, render_compact_legend
    render_compact_legend(product, symbols=("volcano",))
    st.plotly_chart(fig, width='stretch', config={"displayModeBar": False},
                    key=f"loop2h_{volcan_name}_{product}")

    ultimo = parse_rammb_ts(frames[-1]["ts"])
    edad = int((datetime.now(timezone.utc) - ultimo).total_seconds() / 60)
    faltan = len(timestamps) - len(frames)
    st.caption(
        f"📌 {v.name} · {PRODUCT_OPTIONS[product]} · {len(frames)} cuadros, "
        f"de {parse_rammb_ts(frames[0]['ts']):%H:%M} UTC a {fmt_both(ultimo)}, "
        f"hace {edad} min{alerta_edad(edad)}"
        + (f" · {faltan} cuadros no bajaron" if faltan else "")
        + ". Parte en el más nuevo; con ▶ Reproducir recorre las 2 h en ciclo."
    )


def render():
    """Entry point standalone (cuando se llama desde Modo Guardia → Loop 2h)."""
    render_subtab()
