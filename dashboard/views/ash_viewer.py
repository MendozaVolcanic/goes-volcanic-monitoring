"""Pagina Ash RGB Viewer: visualizacion de ceniza volcanica y SO2."""

import logging
from datetime import datetime, timezone

import numpy as np
import plotly.graph_objects as go
import streamlit as st

try:
    from dashboard.style import (
        BTD_COLORSCALE, CONF_COLORSCALE, SO2_COLORSCALE,
        C_ACCENT, volcano_marker,
        ash_legend, ash_so2_legend, btd_legend, so2_legend,
        header, info_panel, kpi_card, refresh_info_badge,
    )
    from dashboard.utils import fmt_both_long
    from src.config import CHILE_BOUNDS, VOLCANIC_ZONES
    from src.fetch.goes_s3 import latest_complete_scan
    from src.process.pipeline import (
        BANDAS_ASH, get_latest_processed, load_processed, process_ash_rgb,
    )
    from src.volcanos import CATALOG
except Exception:
    # Streamlit Cloud hot-reload race condition: retry import dentro de funciones.
    # Si esto se ejecuta, hay un bug — log y reraise para que Streamlit muestre el error.
    import logging as _logging
    _logging.exception("Cross-package import fallo top-level — gotcha Streamlit Cloud")
    raise

logger = logging.getLogger(__name__)

ZONE_OPTIONS = {
    "Chile completo": CHILE_BOUNDS,
    "Zona Norte": VOLCANIC_ZONES["norte"],
    "Zona Centro": VOLCANIC_ZONES["centro"],
    "Zona Sur": VOLCANIC_ZONES["sur"],
    "Zona Austral": VOLCANIC_ZONES["austral"],
}


@st.cache_data(max_entries=6, show_spinner=False)
def _malla(lat, lon):
    """Malla lat/lon regular del recorte. Cacheada: los cinco paneles usan la misma."""
    from src.process.malla_latlon import malla_regular
    return malla_regular(lat, lon)


def _volcano_markers(fig, lat, lon, volcanoes):
    """Agregar marcadores de volcanes al grafico."""
    la0, la1 = np.nanmin(lat), np.nanmax(lat)
    lo0, lo1 = np.nanmin(lon), np.nanmax(lon)
    vis = [v for v in volcanoes if la0 <= v.lat <= la1 and lo0 <= v.lon <= lo1]
    if not vis:
        return
    fig.add_trace(go.Scatter(
        x=[v.lon for v in vis], y=[v.lat for v in vis],
        mode="markers+text",
        marker=volcano_marker("wide", color=C_ACCENT),
        text=[v.name for v in vis],
        textposition="top center",
        textfont=dict(size=8, color="rgba(255,255,255,0.7)"),
        name="Volcanes",
        hovertext=[f"{v.name} ({v.elevation:,} m)" for v in vis],
        hoverinfo="text",
    ))


def _base_layout(title, height=680):
    return dict(
        title=dict(text=title, font=dict(size=14, color="#ccc")),
        xaxis_title="Longitud", yaxis_title="Latitud",
        height=height, template="plotly_dark",
        # constrain="domain": sin esto Plotly ensancha el RANGO para cumplir el
        # aspecto de scaleanchor, en vez de encoger el area de dibujo.
        xaxis=dict(constrain="domain"),
        yaxis=dict(scaleanchor="x", scaleratio=1, constrain="domain"),
        margin=dict(t=45, b=40, l=50, r=20),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    )


def _fig_ash_rgb(rgb, lat, lon, insight_title, volcanoes):
    import base64, io
    from PIL import Image as PILImage

    from src.process.malla_latlon import en_malla

    lat_min, lat_max = float(np.nanmin(lat)), float(np.nanmax(lat))
    lon_min, lon_max = float(np.nanmin(lon)), float(np.nanmax(lon))

    # La celda sin píxel va transparente: negro es un color de la receta.
    indice, _, _ = _malla(lat, lon)
    malla = en_malla(rgb, indice)
    alfa = np.isfinite(malla).all(axis=-1, keepdims=True)
    rgba = np.concatenate([np.clip(np.nan_to_num(malla), 0, 1), alfa], axis=-1)
    buf = io.BytesIO()
    PILImage.fromarray((rgba * 255).astype(np.uint8)).save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()

    fig = go.Figure()

    # Scatter invisible para establecer el dominio del eje
    fig.add_trace(go.Scatter(
        x=[lon_min, lon_max], y=[lat_min, lat_max],
        mode="markers", marker=dict(opacity=0), showlegend=False,
        hoverinfo="skip",
    ))

    # Imagen georeferenciada: x=lon_min, y=lat_max (esquina NW), anchor top-left
    fig.add_layout_image(
        source=f"data:image/png;base64,{b64}",
        xref="x", yref="y",
        x=lon_min, y=lat_max,
        xanchor="left", yanchor="top",
        sizex=lon_max - lon_min,
        sizey=lat_max - lat_min,
        sizing="stretch",
        layer="below",
    )

    _volcano_markers(fig, lat, lon, volcanoes)
    fig.update_layout(**_base_layout(insight_title))
    return fig


def _ejes_y_valores(a, lat, lon):
    """``x``, ``y`` y ``z`` de un Heatmap con cada píxel en su lat/lon.

    ``y`` va creciente para que Plotly no invierta el eje.
    """
    from src.process.malla_latlon import en_malla
    indice, lat_eje, lon_eje = _malla(lat, lon)
    return dict(z=en_malla(a, indice)[::-1], x=lon_eje, y=lat_eje[::-1])


def _fig_btd(btd, lat, lon, insight_title, volcanoes):
    fig = go.Figure()
    fig.add_trace(go.Heatmap(
        **_ejes_y_valores(btd, lat, lon),
        colorscale=BTD_COLORSCALE,
        zmin=-5, zmax=5,
        colorbar=dict(title="K", thickness=12, len=0.6,
                      tickvals=[-4, -2, -1, 0, 2, 4],
                      ticktext=["-4", "-2", "-1", "0", "2", "4"]),
        hovertemplate="(%{x:.2f}, %{y:.2f})<br>BTD: %{z:.2f} K<extra></extra>",
    ))
    _volcano_markers(fig, lat, lon, volcanoes)
    fig.update_layout(**_base_layout(insight_title))
    return fig


def _fig_confidence(conf, lat, lon, insight_title, volcanoes):
    fig = go.Figure()
    fig.add_trace(go.Heatmap(
        **_ejes_y_valores(conf, lat, lon),
        colorscale=CONF_COLORSCALE,
        zmin=0, zmax=2,
        colorbar=dict(
            title="Señal", thickness=12, len=0.6,
            tickvals=[0, 1, 2],
            ticktext=["Sin", "Débil", "Candidato"],
        ),
    ))
    _volcano_markers(fig, lat, lon, volcanoes)
    fig.update_layout(**_base_layout(insight_title))
    return fig


def _fig_so2(so2, lat, lon, insight_title, volcanoes):
    fig = go.Figure()
    # Invertir SO2 para colorscale: más negativo = más SO2 = color más intenso
    so2_display = -so2  # flip sign so higher = more SO2
    fig.add_trace(go.Heatmap(
        **_ejes_y_valores(so2_display, lat, lon),
        colorscale=SO2_COLORSCALE,
        zmin=-1, zmax=8,
        colorbar=dict(
            title="K", thickness=12, len=0.6,
            tickvals=[0, 3, 5, 8],
            ticktext=["0", "-3", "-5", "-8"],
        ),
        hovertemplate="(%{x:.2f}, %{y:.2f})<br>SO2 index: -%{z:.1f} K<extra></extra>",
    ))
    _volcano_markers(fig, lat, lon, volcanoes)
    fig.update_layout(**_base_layout(insight_title))
    return fig


def titulo_senal_so2(px: int) -> str:
    """Título de los dos paneles de SO2 según los píxeles con BT 8,4-11,2 µm < -3 K. PURA.

    QUÉ: informa la señal, sin afirmar que haya gas ni que no lo haya.
    POR QUÉ: el suelo seco y la nube también cumplen ese umbral (ficha SDA §A.2: el
    25-12-2026 se cumplió en 5 de 6 lugares sin volcán), y una pluma de gas tenue puede no
    alcanzarlo.
    """
    if px > 0:
        return f"{px:,} píxeles bajo -3 K en 8,4 µm: no confirma SO2"
    return "Ningún píxel bajo -3 K en 8,4 µm"


NOTA_SENAL_SO2 = (
    "La señal en 8,4 µm no confirma gas: el SO2 la produce, pero también el suelo "
    "seco y la nube. Es más creíble si nace en un cráter y sigue al viento. Que no "
    "haya señal tampoco descarta gas tenue."
)


# El mismo radio con que el control positivo S39 contó los píxeles de cada erupción
# (a 10 m/s una pluma recorre 100 km en menos de 3 h). Es un dato para mirar el mapa,
# no un criterio de detección.
RADIO_CERCA_KM = 100


def recortar_region(data: dict, bounds: dict) -> dict:
    """La escena guardada (siempre todo Chile) limitada a ``bounds``.

    El rectángulo de filas y columnas que contiene la región trae también píxeles de
    afuera, porque la grilla es curva: esos quedan sin lat/lon ni valor, así no se
    dibujan ni se cuentan.
    """
    from src.process.geo import bbox_indices
    lat, lon = data["lat"], data["lon"]
    idx = bbox_indices(lat, lon, bounds)
    if idx is None:
        return {**data, "btd": np.array([])}
    corte = (slice(idx[0], idx[1]), slice(idx[2], idx[3]))
    la, lo = lat[corte], lon[corte]
    fuera = ~((la >= bounds["lat_min"]) & (la <= bounds["lat_max"])
              & (lo >= bounds["lon_min"]) & (lo <= bounds["lon_max"]))
    salida = dict(data)
    for k in ("lat", "lon", "btd", "so2", "ash_confidence", "ash_rgb", "ash_so2_rgb"):
        if k in data:
            a = data[k][corte].astype("float32")
            a[fuera] = np.nan
            salida[k] = a
    return salida


def pixeles_cerca(marca, lat, lon, volcanes):
    """(cuántos píxeles de ``marca`` están a RADIO_CERCA_KM o menos de un volcán,
    (nombre, km) del volcán más cercano a alguno de ellos o None). PURA."""
    la, lo = lat[marca], lon[marca]
    if la.size == 0 or not volcanes:
        return 0, None
    p2 = np.radians(la)
    cerca, mejor = np.zeros(la.size, bool), None
    for v in volcanes:  # de a uno: con miles de píxeles la matriz entera pesa mucho
        p1 = np.radians(v.lat)
        h = (np.sin((p2 - p1) / 2) ** 2
             + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lo - v.lon) / 2) ** 2)
        d = 2 * 6371 * np.arcsin(np.sqrt(h))
        cerca |= d <= RADIO_CERCA_KM
        if mejor is None or d.min() < mejor[1]:
            mejor = (v.name, float(d.min()))
    return int(cerca.sum()), mejor


def _n_pixeles(n: int) -> str:
    return "1 píxel" if n == 1 else f"{n:,} píxeles"


def resumen_btd(ash_px: int, cerca: int, mas_cercano, total_px: int) -> str:
    """Texto del banner. PURA. Informa el conteo, sin decir que haya ceniza ni que no.

    POR QUÉ: el número de píxeles de una región no separa erupción de calma. En el
    control positivo S39 la erupción con más píxeles tuvo 91, y el desierto frío del
    11-11-2026 sumó 709 sin ninguna (ficha SDA §A.1).
    """
    if total_px == 0:
        return "Sin dato en la región: la escena no trae píxeles válidos aquí"
    if ash_px == 0:
        return ("0 píxeles con BTD &lt; -1 K en la región. No descarta ceniza: una pluma "
                "chica, opaca o con mucho hielo no da esa señal")
    lugar = f"{cerca:,} a menos de {RADIO_CERCA_KM} km de un volcán"
    if cerca and mas_cercano:
        lugar += f" (el más próximo, a {mas_cercano[1]:.0f} km de {mas_cercano[0]})"
    return (f"{_n_pixeles(ash_px)} con BTD &lt; -1 K, {lugar}. No confirma ceniza: "
            "nieve, cirros y desierto frío dan la misma señal")


def _edad_min(ts_iso) -> float | None:
    try:
        t = datetime.fromisoformat(str(ts_iso).replace("Z", "+00:00"))
        return (datetime.now(timezone.utc) - t).total_seconds() / 60
    except (TypeError, ValueError):
        return None


def render():
    from dashboard.manuals import render_manual
    render_manual("ash")
    header(
        "Ash RGB Viewer",
        "Deteccion de ceniza volcanica y SO2 desde GOES-19 (bandas 11, 13, 14, 15)",
    )

    refresh_info_badge(context="ash")

    # ── Controles ──
    c1, c2, c3 = st.columns([1.5, 1, 1])
    with c1:
        zone_key = st.selectbox("Region", list(ZONE_OPTIONS.keys()), index=0)
    with c2:
        ver_antigua = st.checkbox(
            "Mostrar la última guardada aunque sea antigua", value=False,
            help="Una escena de menos de 30 min se muestra sola. Una más antigua no "
                 "representa el estado actual y hay que pedirla.")
    with c3:
        st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)
        fetch_new = st.button("Descargar imagen fresca", type="primary",
                              width='stretch')

    bounds = ZONE_OPTIONS[zone_key]

    # ── Obtener datos ──
    # Se procesa y se guarda siempre todo Chile (las cuatro bandas bajan enteras igual)
    # y la región se recorta al mostrar: así cambiarla no obliga a descargar de nuevo.
    from dashboard.map_helpers import ESCENA_ASH_VIGENTE_MIN, resumen_escena_ash
    data = None
    aviso_vencida = ""
    if fetch_new:
        with st.spinner("Descargando 4 bandas IR desde AWS S3 (~100 MB)..."):
            try:
                scan = latest_complete_scan(BANDAS_ASH)
                if scan is None:
                    raise FileNotFoundError(
                        "NOAA S3 no tiene un scan con las cuatro bandas en la última hora")
                data = process_ash_rgb(scan, save=True)
                st.toast(f"Procesado: {data['timestamp']}", icon="✅")
            except Exception as e:
                logger.exception("Ash + BTD: descarga fallida")
                st.error(f"Sin dato nuevo: {e}")
    if data is None:
        info = get_latest_processed()
        if info:
            try:
                data = load_processed(info)
            except Exception as e:
                st.warning(f"Error cargando cache: {e}")
        if data is not None and not ver_antigua:
            edad = _edad_min(data.get("timestamp"))
            if edad is None or edad > ESCENA_ASH_VIGENTE_MIN:
                aviso_vencida, _ = resumen_escena_ash("", "warn", data.get("timestamp"))
                data = None

    # ── Sin datos ──
    if data is None:
        col_l, col_r = st.columns([2, 1])
        with col_l:
            info_panel(
                f"<b>{aviso_vencida or 'No hay ninguna escena guardada'}.</b><br><br>"
                "<b>Descargar imagen fresca</b> baja las 4 bandas IR (~100 MB) del último "
                "scan completo de GOES-19 y arma los cinco paneles: Ash RGB, Ash/SO2 RGB, "
                "BTD split-window, SO2 y señal BTD."
            )
        with col_r:
            ash_legend()
        return

    data = recortar_region(data, bounds)

    # ── Analizar datos → titulo insight ──
    btd_arr = data.get("btd", np.array([]))
    conf_arr = data.get("ash_confidence", np.array([]))
    if conf_arr.size:
        # Una escena del caché anterior a dic-2026 puede traer el nivel 3 viejo
        # (BTD < -1 K más la prueba con 8,4 µm): sigue siendo BTD < -1 K.
        conf_arr = np.minimum(conf_arr, 2)
    ash_px = int(np.sum(btd_arr < -1.0))
    total_px = int(np.sum(np.isfinite(btd_arr)))
    cerca_px, mas_cercano = (0, None) if not ash_px else pixeles_cerca(
        btd_arr < -1.0, data["lat"], data["lon"],
        [v for v in CATALOG if v.zone != "test"])
    conf_cand = int(np.sum(conf_arr == 2)) if conf_arr.size else 0
    conf_debil = int(np.sum(conf_arr == 1)) if conf_arr.size else 0
    pct = f"{100*ash_px/total_px:.3f}%" if total_px else "s/d"

    # Agregar hora local al timestamp
    ts_raw = data.get("timestamp", "")
    ts_display = ts_raw
    try:
        # timestamp formato ISO: 2026-04-15T14:30:00+00:00 o similar
        dt_ts = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
        ts_display = fmt_both_long(dt_ts)
    except Exception:
        pass

    # Status banner: el diagnostico solo describe el presente si la escena es reciente.
    # Nunca "ok": el verde se lee como calma y este conteo no la puede afirmar.
    texto_banner, status = resumen_escena_ash(
        resumen_btd(ash_px, cerca_px, mas_cercano, total_px), "info", ts_raw)
    status_icons = {"info": "&#8505;", "warn": "&#9888;"}
    st.markdown(
        f'<div class="status-banner {status}">'
        f'<b>{status_icons[status]} {texto_banner}</b>'
        f'<span style="color:#556677; font-size:0.78rem;">{ts_display}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # ── KPIs ──
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        kpi_card(f"{total_px:,}", "Pixeles validos")
    with k2:
        kpi_card(f"{ash_px:,}", "BTD < -1K", delta=pct)
    with k3:
        kpi_card(f"{cerca_px:,}", f"de esos, a {RADIO_CERCA_KM} km o menos de un volcán")
    with k4:
        kpi_card(f"{conf_debil:,}", "Señal débil (-1 a -0,5 K)")

    st.markdown("<div style='height:0.4rem'></div>", unsafe_allow_html=True)

    # ── SO2 stats ──
    so2_arr = data.get("so2", np.array([]))
    so2_px = 0
    if so2_arr.size:
        valid_so2 = ~np.isnan(so2_arr)
        so2_px = int(np.sum(so2_arr[valid_so2] < -3.0)) if valid_so2.any() else 0

    # ── Tabs ──
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Ash RGB", "Ash/SO2 RGB", "BTD Split-Window", "SO2", "Señal BTD",
    ])

    with tab1:
        col_img, col_leg = st.columns([5, 1.2])
        with col_img:
            if "ash_rgb" in data:
                fig = _fig_ash_rgb(
                    data["ash_rgb"], data["lat"], data["lon"],
                    f"Ash RGB: {_n_pixeles(ash_px)} con BTD < -1 K", CATALOG,
                )
                st.plotly_chart(fig, width='stretch')
                st.caption(NOTA_SENAL_SO2)
        with col_leg:
            ash_legend()

    with tab2:
        col_img2a, col_leg2a = st.columns([5, 1.2])
        with col_img2a:
            if "ash_so2_rgb" in data:
                fig = _fig_ash_rgb(
                    data["ash_so2_rgb"], data["lat"], data["lon"],
                    titulo_senal_so2(so2_px), CATALOG,
                )
                st.plotly_chart(fig, width='stretch')
                st.caption(NOTA_SENAL_SO2)
            else:
                info_panel("Producto Ash/SO2 RGB no disponible en cache. Descarga una imagen fresca.")
        with col_leg2a:
            ash_so2_legend()

    with tab3:
        col_img3, col_leg3 = st.columns([5, 1.2])
        with col_img3:
            if btd_arr.size:
                btd_title = f"BTD 11,2 - 12,3 µm: {_n_pixeles(ash_px)} bajo el umbral de -1 K"
                fig = _fig_btd(btd_arr, data["lat"], data["lon"], btd_title, CATALOG)
                st.plotly_chart(fig, width='stretch')
        with col_leg3:
            btd_legend()

    with tab4:
        col_img4, col_leg4 = st.columns([5, 1.2])
        with col_img4:
            if so2_arr.size:
                fig = _fig_so2(so2_arr, data["lat"], data["lon"],
                               titulo_senal_so2(so2_px), CATALOG)
                st.plotly_chart(fig, width='stretch')
                st.caption(NOTA_SENAL_SO2)
            else:
                info_panel("Datos SO2 no disponibles. Descarga una imagen fresca.")
        with col_leg4:
            so2_legend()

    with tab5:
        if conf_arr.size:
            conf_title = (
                f"{_n_pixeles(conf_cand)} candidatos (BTD < -1 K): no confirma ceniza"
                if conf_cand > 0
                else "Ningún píxel bajo -1 K: no descarta ceniza"
            )
            fig = _fig_confidence(conf_arr, data["lat"], data["lon"], conf_title, CATALOG)
            st.plotly_chart(fig, width='stretch')
            st.caption(
                "Un candidato no confirma ceniza: cirros y nieve dan la misma "
                "BTD, se lee junto al Ash RGB. Una pluma opaca o con mucho hielo "
                "no da BTD negativa y no aparece aquí. Sin prueba con 8,4 µm "
                "desde dic-2026: borraba la ceniza de las erupciones grandes."
            )
