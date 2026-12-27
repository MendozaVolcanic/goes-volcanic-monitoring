"""Modo Evento — vista focalizada para crisis volcánica activa.

Filosofia: cuando hay un evento volcánico activo (erupción confirmada,
incremento de hot spots, alerta SERNAGEOMIN), el operador no quiere
navegar 6 tabs. Quiere una pantalla con lo principal de ese volcán.

Layout: cabecera grande con el nombre del volcán + countdown desde
'inicio del evento' (que el usuario marca con un botón). Abajo:
Ash RGB, GeoColor y SO2 lado a lado, tabla de hot spots NOAA y viento GFS.
VOLCAT, altura de pluma y calor nocturno NO están acá: viven en la grilla de
volcán (Modo Guardia y Vista Operacional).

Usar via permalink: ?vista=evento&volcan=Villarrica para arrancar
inmediatamente sobre ese volcán (compartible por mail/Slack al equipo).
"""

import logging
from datetime import datetime, timezone

import numpy as np
import plotly.graph_objects as go
import streamlit as st

try:
    # WIND_LEVELS_VIZ: CANONICO en map_helpers, compartido con la leyenda
    # compacta (con una copia por vista, la leyenda podria mentir).
    from dashboard.map_helpers import WIND_LEVELS_VIZ
    from dashboard.style import volcano_marker
    from dashboard.utils import fmt_chile, parse_rammb_ts
    from src.fetch.goes_fdcf import fetch_latest_hotspots
    from src.fetch.rammb_slider import (
        fetch_frame_robust, get_latest_timestamps, zoom_reducido,
        ZOOM_VOLCAN, ZOOM_ZONE,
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

REFRESH_SECONDS = 60
RADIUS_DEG = 0.4
EVENT_BBOX_KM = 50  # radio para hot spots considerados del evento

# Anillos de distancia para estimar largo de pluma
RING_RADII_KM = [5, 10, 25, 50, 100]

PRODUCTS_GRID = [
    ("eumetsat_ash", "🌋 Ash RGB", "#ff6644"),
    ("geocolor", "🌍 GeoColor", "#4a9eff"),
    ("jma_so2", "🟢 SO2 RGB", "#44dd88"),
]


@st.cache_data(ttl=30, show_spinner=False)
def _recent_ts(product: str, n: int = 3) -> list[str]:
    return get_latest_timestamps(product, n=n)


@st.cache_data(ttl=300, show_spinner=False)
def _hotspots_volcan(lat: float, lon: float):
    bounds = {
        "lat_min": lat - 0.6, "lat_max": lat + 0.6,
        "lon_min": lon - 0.6, "lon_max": lon + 0.6,
    }
    # Sin `except Exception: return [], None`: eso convertia un timeout de S3 en
    # "cero hot spots" y esta es la PANTALLA DE CRISIS. `hotspots_verificados`
    # lanza si el scan no se pudo leer, y como esta funcion esta cacheada, el
    # fallo tampoco queda memorizado. (audit 2026-08-30)
    from dashboard.map_helpers import hotspots_verificados
    hs, dt = hotspots_verificados(
        *fetch_latest_hotspots(bounds=bounds, hours_back=2))
    # Filtro radio real
    out = []
    for h in hs:
        dlat = (h.lat - lat) * 111.0
        dlon = (h.lon - lon) * 111.0 * float(np.cos(np.radians(lat)))
        d = float(np.hypot(dlat, dlon))
        if d <= EVENT_BBOX_KM:
            out.append((h, d))
    return hs.con(out), dt


@st.cache_data(ttl=3600, show_spinner=False)
def _wind_volcan(lat: float, lon: float) -> dict:
    out = {}
    for level in ("300hPa", "500hPa", "850hPa"):
        w = fetch_wind_point(lat, lon, level=level)
        if w:
            out[level] = w
    return out


def _array_to_data_url(arr):
    # Lazy import (gotcha Streamlit Cloud — ver CLAUDE.md).
    from dashboard.map_helpers import array_to_data_url
    return array_to_data_url(arr)



def anillos_en_cuadro(lat: float) -> list[int]:
    """Los anillos que caben enteros en el cuadro, que no se agranda por ellos.

    El cuadro son ±RADIUS_DEG en los dos ejes y un grado de longitud mide menos:
    manda el semiancho este-oeste. Los de 50 y 100 km se dibujaban fuera de la
    imagen y la ayuda los prometía igual.
    """
    semiancho_km = RADIUS_DEG * 111.0 * float(np.cos(np.radians(lat)))
    return [r for r in RING_RADII_KM if r <= semiancho_km]


def _circle_points(lat0: float, lon0: float, radius_km: float, n: int = 64):
    theta = np.linspace(0, 2 * np.pi, n)
    dlat = (radius_km / 111.0) * np.cos(theta)
    dlon = (radius_km / (111.0 * float(np.cos(np.radians(lat0))))) * np.sin(theta)
    return (lat0 + dlat).tolist(), (lon0 + dlon).tolist()


def _wind_arrow_endpoints(lat0: float, lon0: float, u_kmh: float, v_kmh: float,
                          arrow_len_deg: float = 0.18):
    speed = float(np.hypot(u_kmh, v_kmh))
    if speed < 1e-3:
        return [lon0, lon0], [lat0, lat0]
    ux = u_kmh / speed
    vy = v_kmh / speed
    scale = arrow_len_deg * min(speed / 50.0, 2.0)
    lon_end = lon0 + ux * scale / float(np.cos(np.radians(lat0)))
    lat_end = lat0 + vy * scale
    return [lon0, lon_end], [lat0, lat_end]


def _ash_fig(img: np.ndarray | None, lat: float, lon: float, label: str,
             height: int = 580, show_rings: bool = False,
             wind_data: dict | None = None):
    fig = go.Figure()
    bounds = {
        "lat_min": lat - RADIUS_DEG, "lat_max": lat + RADIUS_DEG,
        "lon_min": lon - RADIUS_DEG, "lon_max": lon + RADIUS_DEG,
    }
    if img is not None:
        fig.add_layout_image(
            source=_array_to_data_url(img),
            xref="x", yref="y",
            x=bounds["lon_min"], y=bounds["lat_max"],
            sizex=2 * RADIUS_DEG, sizey=2 * RADIUS_DEG,
            sizing="stretch", layer="below",
        )

    # Anillos de distancia (debajo de marcadores y vientos)
    if show_rings:
        for r_km in anillos_en_cuadro(lat):
            lats, lons = _circle_points(lat, lon, r_km)
            fig.add_trace(go.Scatter(
                x=lons, y=lats, mode="lines",
                line=dict(color="rgba(255,255,255,0.4)", width=1, dash="dot"),
                hoverinfo="skip", showlegend=False,
            ))
            fig.add_annotation(
                x=lons[16], y=lats[16],
                text=f"{r_km} km", showarrow=False,
                font=dict(color="rgba(255,255,255,0.7)", size=9),
                bgcolor="rgba(10,14,20,0.6)", borderpad=2,
            )

    # Viento (vectores) si pidieron
    if wind_data:
        for level_id, _label, color in WIND_LEVELS_VIZ:
            w = wind_data.get(level_id)
            if w is None:
                continue
            xs, ys = _wind_arrow_endpoints(lat, lon, w["u"], w["v"])
            fig.add_trace(go.Scatter(
                x=xs, y=ys, mode="lines",
                line=dict(color=color, width=3),
                hovertemplate=(
                    f"<b>{level_id}</b><br>"
                    f"{w['speed']:.0f} km/h desde {w['direction']:.0f}°<extra></extra>"
                ),
                showlegend=False,
            ))
            fig.add_trace(go.Scatter(
                x=[xs[1]], y=[ys[1]], mode="markers",
                marker=dict(symbol="arrow", size=14, color=color,
                            angle=float(np.degrees(np.arctan2(w["u"], w["v"]))),
                            line=dict(color="white", width=1)),
                hoverinfo="skip", showlegend=False,
            ))

    fig.add_trace(go.Scatter(
        x=[lon], y=[lat], mode="markers",
        marker=volcano_marker("focus"),
        showlegend=False, hoverinfo="skip",
    ))
    cos_lat = max(0.1, float(np.cos(np.radians(lat))))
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
    fig.update_layout(
        title=dict(text=label, font=dict(size=12, color="#e0e0e0")),
        height=height, margin=dict(l=0, r=0, t=28, b=0),
        paper_bgcolor="#0a0e14", plot_bgcolor="#0a0e14",
    )
    if img is None:
        fig.add_annotation(text="Sin imagen", xref="paper", yref="paper",
                           x=0.5, y=0.5, showarrow=False,
                           font=dict(color="#7a8a9a", size=14))
    return fig


@st.fragment(run_every=f"{REFRESH_SECONDS}s")
def _live_panel(volcan_name: str, show_rings: bool = True,
                show_wind: bool = False):
    v = get_volcano(volcan_name)
    if v is None:
        st.error(f"Volcán '{volcan_name}' no encontrado.")
        return

    now = datetime.now(timezone.utc)

    # Inicio del evento (almacenado en session_state)
    event_start_key = f"event_start_{volcan_name}"
    event_started = st.session_state.get(event_start_key)

    # Header: nombre volcán + countdown si hay evento marcado
    countdown_html = ""
    if event_started:
        elapsed = now - event_started
        h = int(elapsed.total_seconds() // 3600)
        m = int((elapsed.total_seconds() % 3600) // 60)
        countdown_html = (
            f"<div style='font-size:0.85rem; color:#ff6644; margin-top:0.2rem;'>"
            f"⏱ Evento marcado hace <b>{h}h {m}min</b> "
            f"({event_started.strftime('%H:%M UTC')} / "
            f"{fmt_chile(event_started)})</div>"
        )

    head_l, head_r = st.columns([3, 1])
    with head_l:
        st.markdown(
            f"<div style='background:linear-gradient(135deg, rgba(255,102,68,0.15), "
            f"rgba(255,102,68,0.05)); border-left:6px solid #ff4444; "
            f"padding:0.9rem 1.2rem; border-radius:6px;'>"
            f"<div style='font-size:2rem; font-weight:900; color:#ff6644; "
            f"line-height:1;'>🚨 {v.name}</div>"
            f"<div style='font-size:0.85rem; color:#9aaabb; margin-top:0.3rem;'>"
            f"{v.region} · elev {v.elevation} m · {v.lat}°, {v.lon}°</div>"
            f"{countdown_html}</div>",
            unsafe_allow_html=True,
        )
    with head_r:
        # Estos botones mutan st.session_state (NO navegan URL/vista), asi
        # que st.button es correcto aca — el problema del iframe Streamlit
        # Cloud solo afecta navegacion por query_params. Aca el rerun aplica
        # el cambio de estado y refresca la misma vista.
        if event_started:
            if st.button("✖ Cerrar evento", width='stretch',
                         key=f"close_evt_{volcan_name}"):
                del st.session_state[event_start_key]
                # La URL también la lleva: si queda, el rerun la repone.
                if "inicio" in st.query_params:
                    del st.query_params["inicio"]
                st.rerun()
        else:
            if st.button("⏱ Marcar inicio del evento", type="primary",
                         width='stretch', key=f"start_evt_{volcan_name}"):
                st.session_state[event_start_key] = now
                st.rerun()

    # Bajar datos. Si FDCF no se pudo consultar NO es cero: se pinta aparte.
    from dashboard.map_helpers import FDCFNoVerificable, estado_hotspots
    try:
        hotspots_with_d, hs_dt = _hotspots_volcan(v.lat, v.lon)
    except FDCFNoVerificable:
        hotspots_with_d, hs_dt = [], None
    # Solo bajar viento si el toggle esta on (cache 1h asi que no cuesta)
    wind = _wind_volcan(v.lat, v.lon) if show_wind else {}

    # KPI row
    with st.container(key="kpi_evento"):
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            # Criterio compartido (`estado_hotspots`): verde SOLO si NOAA miro y no
            # vio nada; gris con guion si no se pudo consultar. En una crisis, un
            # cero verde falso es exactamente lo que no puede pasar.
            est_hs = estado_hotspots(hotspots_with_d, hs_dt)
            st.markdown(
                f"<div style='background:#0f1418; border-left:4px solid {est_hs['color']}; "
                f"padding:0.7rem 0.9rem; border-radius:4px;'>"
                f"<div style='font-size:0.7rem; color:#7a8a9a; text-transform:uppercase;'>"
                f"Hot spots NOAA ≤{EVENT_BBOX_KM} km</div>"
                f"<div style='font-size:1.6rem; font-weight:700; color:{est_hs['color']};'>"
                f"{est_hs['valor']}</div>"
                f"<div style='font-size:0.66rem; color:#7a8a9a;'>{est_hs['detalle']}</div>"
                f"</div>", unsafe_allow_html=True,
            )
        with k2:
            con_frp = [h for h, _d in hotspots_with_d if h.frp_informada]
            if hotspots_with_d and not con_frp:
                kc = "#d29922"; label = "s/d"
                sub = "NOAA marcó fuego sin informar FRP"
            elif con_frp:
                max_frp = max(h.frp_mw for h in con_frp)
                max_t = max(h.temp_k for h in con_frp)
                kc = "#ff4444" if max_frp > 100 else "#d29922" if max_frp > 10 else "#3fb950"
                label = f"{max_frp:.0f} MW"
                sub = f"max T = {max_t:.0f} K"
            elif hs_dt is None:
                # Sin scan no se puede decir "sin hot spot": nadie lo miró.
                kc = "#888"; label = "s/d"; sub = "FDCF no consultable"
            else:
                _visto = est_hs["valor"] == "0"
                kc = "#888"; label = "ninguno" if _visto else "s/d"
                sub = "sin hot spot" if _visto else est_hs["detalle"]
            st.markdown(
                f"<div style='background:#0f1418; border-left:4px solid {kc}; "
                f"padding:0.7rem 0.9rem; border-radius:4px;'>"
                f"<div style='font-size:0.7rem; color:#7a8a9a; text-transform:uppercase;'>"
                f"FRP máximo</div>"
                f"<div style='font-size:1.6rem; font-weight:700; color:{kc};'>{label}</div>"
                f"<div style='font-size:0.7rem; color:#556;'>{sub}</div>"
                f"</div>", unsafe_allow_html=True,
            )
        with k3:
            # Viento 500 hPa = nivel típico de plumas medias
            w500 = wind.get("500hPa")
            if w500:
                label = f"{w500['speed']:.0f} km/h"
                sub = f"desde {w500['direction']:.0f}° (500 hPa)"
                kc = "#4a9eff"
            elif not show_wind:
                kc = "#888"; label = "s/d"; sub = "viento apagado, préndelo en los controles"
            else:
                kc = "#888"; label = "s/d"; sub = "GFS no respondió"
            st.markdown(
                f"<div style='background:#0f1418; border-left:4px solid {kc}; "
                f"padding:0.7rem 0.9rem; border-radius:4px;'>"
                f"<div style='font-size:0.7rem; color:#7a8a9a; text-transform:uppercase;'>"
                f"Viento dispersión</div>"
                f"<div style='font-size:1.6rem; font-weight:700; color:{kc};'>{label}</div>"
                f"<div style='font-size:0.7rem; color:#556;'>{sub}</div>"
                f"</div>", unsafe_allow_html=True,
            )
        with k4:
            st.markdown(
                f"<div style='background:#0f1418; border-left:4px solid #d29922; "
                f"padding:0.7rem 0.9rem; border-radius:4px;'>"
                f"<div style='font-size:0.7rem; color:#7a8a9a; text-transform:uppercase;'>"
                f"Render UTC / Chile</div>"
                f"<div style='font-size:1.0rem; font-weight:700; color:#e0e0e0;'>"
                f"{now.strftime('%H:%M:%S')} <span style='color:#7a8a9a;'>/</span> "
                f"{fmt_chile(now)}</div></div>", unsafe_allow_html=True,
            )

    from dashboard.map_helpers import render_compact_legend
    # Leyenda por columna, alineada con la grilla de abajo. El viento se dibuja
    # SÓLO sobre Ash RGB (panel principal), los anillos en los 3 — la leyenda
    # declara exactamente eso para no explicar algo que no está en pantalla.
    # En el celular el CSS intercala cada leyenda con su mapa ("mapas_evento").
    with st.container(key="mapas_evento"):
        _leg_cols = st.columns(3)
        for _c, (_pid, _lbl, _col) in zip(_leg_cols, PRODUCTS_GRID):
            with _c:
                render_compact_legend(
                    _pid, height_px=32,
                    symbols=("volcano",)
                            + (("rings",) if show_rings else ())
                            + (("wind",) if (show_wind and wind
                                             and _pid == "eumetsat_ash") else ()),
                )

        # Grilla de 3 productos
        cols = st.columns(3)
        for i, (prod_id, label, _color) in enumerate(PRODUCTS_GRID):
            timestamps = _recent_ts(prod_id, n=3)
            if not timestamps:
                with cols[i]:
                    st.error(f"{label}: RAMMB no respondió, no hay imagen. Se reintenta "
                             "solo; que falte el mapa no dice nada del volcán.")
                continue
            bounds = {
                "lat_min": v.lat - RADIUS_DEG, "lat_max": v.lat + RADIUS_DEG,
                "lon_min": v.lon - RADIUS_DEG, "lon_max": v.lon + RADIUS_DEG,
            }
            img, used_ts, used_zoom = fetch_frame_robust(
                prod_id, timestamps, bounds,
                zoom_preferred=ZOOM_VOLCAN, zoom_fallback=ZOOM_ZONE,
            )
            ts_label = "sin hora"
            if used_ts:
                try:
                    dt = parse_rammb_ts(used_ts)
                    age = int((now - dt).total_seconds() / 60)
                    from dashboard.map_helpers import alerta_edad
                    ts_label = (f"{dt.strftime('%H:%M UTC')} (hace {age}m)"
                                f"{alerta_edad(age)}")
                    # Aviso de zoom: sólo si el frame vino más grueso de lo que el producto
                    # publica (`zoom_reducido`). Ash y SO2 topan en zoom 3 (bandas IR de
                    # 2 km): marcarlos siempre dejaba el aviso encendido y nadie lo leía.
                    if zoom_reducido(prod_id, used_zoom, ZOOM_VOLCAN):
                        ts_label += " ⚠z3"
                except Exception:
                    ts_label = used_ts
            # Wind overlay solo en Ash RGB (panel principal); rings en los 3
            wind_for_panel = wind if (prod_id == "eumetsat_ash" and show_wind) else None
            with cols[i]:
                st.plotly_chart(
                    _ash_fig(img, v.lat, v.lon,
                             f"{label} · {ts_label}", height=460,
                             show_rings=show_rings, wind_data=wind_for_panel),
                    width='stretch',
                    config={"displayModeBar": False},
                )

    # Tabla hot spots
    if hotspots_with_d:
        st.markdown(f"#### 🔥 Hot spots NOAA FDCF (≤{EVENT_BBOX_KM} km del cráter, "
                    "ordenados por distancia)")
        from dashboard.map_helpers import texto_temp
        rows = []
        for h, d in sorted(hotspots_with_d, key=lambda x: x[1]):
            rows.append({
                "Distancia": f"{d:.1f} km",
                "T (K)": texto_temp(h).removesuffix(" K"),
                "FRP (MW)": f"{h.frp_mw:.1f}" if h.frp_informada else "no informada",
                "Confianza": h.confidence,
                "Lat": f"{h.lat:.3f}",
                "Lon": f"{h.lon:.3f}",
            })
        st.dataframe(rows, width='stretch', hide_index=True)
        if hs_dt:
            st.caption(
                f"📡 Scan FDCF: {hs_dt.strftime('%Y-%m-%d %H:%M UTC')} · "
                f"hace {int((now - hs_dt).total_seconds() / 60)} min"
            )

    # Footer instrucciones
    st.markdown(
        "<div style='text-align:center; color:#445566; font-size:0.78rem; "
        "margin-top:1rem; padding-top:0.6rem; border-top:1px solid #223;'>"
        "Compartible: copia la URL de esta pestaña, incluye el volcán "
        "y la marca de inicio del evento.</div>",
        unsafe_allow_html=True,
    )


def render():
    from dashboard.manuals import render_manual
    render_manual("evento")
    st.markdown(
        """
        <style>
          [data-testid="stHeader"] { background: rgba(0,0,0,0); height: 0; }
          .block-container { padding-top: 0.5rem !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div style='display:flex; justify-content:space-between; align-items:center; "
        "padding-bottom:0.4rem; border-bottom:2px solid #223; margin-bottom:0.7rem;'>"
        "<div style='font-size:1.5rem; font-weight:800; color:#ff4444;'>"
        "🚨 MODO EVENTO</div>"
        "<div style='font-size:0.85rem; color:#7a8a9a;'>"
        "Ash RGB, GeoColor, SO2, hot spots y viento de un volcán · VOLCAT, altura y "
        "calor nocturno están en Modo Guardia → Volcán</div></div>",
        unsafe_allow_html=True,
    )

    # Selector volcán + permalink.
    #
    # El fallback a Villarrica NO puede ser mudo: Modo Evento solo cubre los
    # volcanes prioritarios, y un permalink a cualquier otro pintaba la pantalla
    # entera de Villarrica —header gigante, KPIs, 3 mapas— sin un solo aviso.
    # El operador que llega por un link compartido en plena crisis termina
    # mirando el volcán equivocado y no tiene como notarlo, porque el selector
    # tampoco ofrece el que pidió. (audit 2026-08-30)
    qp = st.query_params
    _pedido = qp.get("volcan")
    from dashboard.navegacion import (adoptar_inicio_de_url,
                                      publicar_inicio_en_url, volcan_de_url)
    initial = volcan_de_url(qp, PRIORITY_VOLCANOES)
    _fallback = bool(_pedido) and initial is None
    initial = initial or "Villarrica"
    if _fallback:
        st.warning(
            f"**Modo Evento no cubre «{_pedido}».** Esta vista existe solo para "
            f"los {len(PRIORITY_VOLCANOES)} volcanes prioritarios, así que abajo "
            f"estás viendo **Villarrica**, no «{_pedido}». Para ese volcán usa "
            "Vista Operacional → Volcán, que los cubre todos."
        )

    with st.container(key="ctl_evento"):
        cols = st.columns([2, 1, 1, 1])
        with cols[0]:
            volcan = st.selectbox(
                "Volcán en evento",
                options=PRIORITY_VOLCANOES,
                index=PRIORITY_VOLCANOES.index(initial),
                key="evento_volcan",
            )
        _anillos = anillos_en_cuadro(get_volcano(volcan).lat)
        _txt_anillos = f"{', '.join(map(str, _anillos[:-1]))} y {_anillos[-1]}"
        with cols[1]:
            show_rings = st.toggle(
                "⊙ Anillos",
                value=True,  # ON por default — util para medir largo de pluma
                key="evento_rings",
                help=f"Anillos a {_txt_anillos} km del cráter, los que caben en el "
                     "cuadro. Para medir más lejos usa la regla de Vista Operacional, "
                     "pestaña Volcán, y agranda el radio.",
            )
        with cols[2]:
            show_wind = st.toggle(
                "💨 Viento",
                value=False,
                key="evento_wind",
                help="Vectores GFS en 300/500/850 hPa sobre el cráter.",
            )
        with cols[3]:
            st.markdown(
                "<div style='font-size:0.72rem; color:#556; padding-top:0.6rem;'>"
                "Refresh 60s</div>",
                unsafe_allow_html=True,
            )

    # Sincronizar URL. El inicio del evento también: pantalla completa recarga
    # la página y sin esto la marca se perdía en plena crisis.
    adoptar_inicio_de_url(st.session_state, qp, volcan)
    publicar_inicio_en_url(st.session_state, st.query_params, volcan)
    if qp.get("volcan") != volcan:
        st.query_params["volcan"] = volcan

    _live_panel(volcan, show_rings=show_rings, show_wind=show_wind)
