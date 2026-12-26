"""Pagina VOLCAT: productos pre-procesados por SSEC/CIMSS.

Dos APIs distintas:
- RealEarth API (https://realearth.ssec.wisc.edu): Ash RGB + SO2 RGB Full Disk +
  Volcanic Ash Advisories como overlay.
- VOLCAT portal API (https://volcano.ssec.wisc.edu/imagery): productos
  cuantitativos por sector — Ash Height (km), Ash Loading (g/m²), Ash
  Probability, Ash Reff (radio efectivo de partícula).
"""

import logging

import numpy as np
import plotly.graph_objects as go
import streamlit as st

try:
    from dashboard.style import (
        C_ACCENT, C_ASH, C_SO2, volcano_marker,
        ash_legend, ash_so2_legend, header, info_panel, kpi_card, refresh_info_badge,
    )
    from dashboard.utils import fmt_both_long
    from src.config import CHILE_BOUNDS, VOLCANIC_ZONES
    from src.fetch.realearth_api import (
        fetch_image,
        fetch_vaa_geojson,
        get_latest_time,
    )
    from src.fetch.volcat_api import (
        VOLCANO_TO_SECTOR, get_sector_for_volcano, resolve_volcat_sector,
        volcat_latest,
    )
    from src.volcanos import CATALOG, PRIORITY_VOLCANOES, get_volcano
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


def _norm_origin_lon(origin_lon: float) -> float:
    """ORIGIN_LON de SSEC normalizado a [-180, 180]. Los sectores regionales lo
    dan en forma 0-360 (286 -> -74, hay que restar 360) pero algunos chicos ya
    vienen negativos (Planchon_500m: -73.5). Restar 360 incondicionalmente daba
    -433 y rompia el georef de esos sectores. (fix jun 2026)"""
    return origin_lon - 360.0 if origin_lon > 180.0 else origin_lon


def _overlay_volcanoes_border(fig, bounds, level: str = "zone"):
    """Dibuja TODOS los volcanes monitoreados (CATALOG = RNVV) dentro de
    `bounds` como triangulos cyan + etiqueta anti-encime (prioritarios
    primero), y la frontera Chile-Argentina con halo (oscuro ancho + claro
    fino, visible sobre nubes/oceano).

    Compartido por la vista de altura georef y los RGB SSEC -> los MISMOS
    volcanes monitoreados + la frontera en todas las vistas VOLCAT. Antes la
    altura no mostraba ningun volcan y ninguna de las dos tenia frontera.
    (jun 2026, pedido OVDAS)
    """
    lat0, lat1 = bounds["lat_min"], bounds["lat_max"]
    lon0, lon1 = bounds["lon_min"], bounds["lon_max"]
    vis = [v for v in CATALOG if lat0 <= v.lat <= lat1 and lon0 <= v.lon <= lon1
           and v.zone != "test"]
    if vis:
        fig.add_trace(go.Scatter(
            x=[v.lon for v in vis], y=[v.lat for v in vis], mode="markers",
            marker=volcano_marker(level),
            hovertext=[f"{v.name} ({v.elevation:,} m)" for v in vis],
            hoverinfo="text", showlegend=False, name="Volcanes monitoreados",
        ))
        # Etiqueta a la IZQUIERDA (xanchor=right): si hay pluma se va al ESTE,
        # asi el nombre no la tapa. Anti-encime greedy (prioritarios primero).
        _mdlat = (lat1 - lat0) * 0.04
        _placed: list[tuple[float, float]] = []
        for v in sorted(vis, key=lambda v: (v.name not in PRIORITY_VOLCANOES,
                                            v.lat)):
            if any(abs(v.lat - pl) < _mdlat and abs(v.lon - pn) < 0.45
                   for pl, pn in _placed):
                continue
            fig.add_annotation(
                x=v.lon, y=v.lat, text=v.name, showarrow=False,
                font=dict(size=11, color="#ffffff"), xanchor="right",
                yanchor="middle", xshift=-7, bgcolor="rgba(8,11,16,0.42)",
                borderpad=2,
            )
            _placed.append((v.lat, v.lon))
    try:
        from dashboard.map_helpers import add_chile_border
        add_chile_border(fig, color="rgba(20,24,32,0.9)", width=3.2)
        add_chile_border(fig, color="rgba(235,240,250,0.9)", width=1.2)
    except Exception:
        logger.warning("add_chile_border fallo en vista VOLCAT", exc_info=True)
    return fig


def _fig_volcat_height_geo(img_bytes, bounds, title, view_bounds=None):
    """Producto VOLCAT (altura/carga/prob/reff) GEOREFERENCIADO + volcanes
    monitoreados + frontera, como plotly.

    `img_bytes` = recorte del mapa (sin titulo ni colorbar quemados) que
    devuelve `_volcat_map_only`; `bounds` = sus lat/lon. Reemplaza al
    `st.image` plano de la seccion de altura para que muestre NUESTROS
    volcanes (RNVV) y la frontera, georeferenciados sobre el sector.

    `view_bounds`: encuadre opcional (zoom). La IMAGEN siempre se coloca sobre
    el sector completo `bounds`, pero los EJES se recortan a `view_bounds`
    (clampeado al sector) -> zoom al volcan elegido en vez del sector regional
    gigante. None = mostrar el sector completo (modo Zona). (jun 2026)
    """
    import base64
    fig = go.Figure()
    if img_bytes:
        b64 = base64.b64encode(img_bytes).decode()
        fig.add_layout_image(
            source=f"data:image/png;base64,{b64}", xref="x", yref="y",
            x=bounds["lon_min"], y=bounds["lat_max"],
            sizex=bounds["lon_max"] - bounds["lon_min"],
            sizey=bounds["lat_max"] - bounds["lat_min"],
            sizing="stretch", layer="below",
        )
    # Encuadre de los ejes: zoom (view_bounds) clampeado al sector, o el sector
    # completo. La imagen ya quedo colocada en `bounds` -> recortar los ejes
    # hace el zoom sin re-descargar nada.
    if view_bounds:
        vb = {
            "lat_min": max(view_bounds["lat_min"], bounds["lat_min"]),
            "lat_max": min(view_bounds["lat_max"], bounds["lat_max"]),
            "lon_min": max(view_bounds["lon_min"], bounds["lon_min"]),
            "lon_max": min(view_bounds["lon_max"], bounds["lon_max"]),
        }
    else:
        vb = bounds
    # Scatter invisible para fijar el dominio de los ejes al encuadre.
    fig.add_trace(go.Scatter(
        x=[vb["lon_min"], vb["lon_max"]],
        y=[vb["lat_min"], vb["lat_max"]],
        mode="markers", marker=dict(opacity=0), showlegend=False,
        hoverinfo="skip",
    ))
    _overlay_volcanoes_border(fig, vb, level="zone")
    cos_lat = max(0.1, float(np.cos(np.radians(
        (vb["lat_min"] + vb["lat_max"]) / 2))))
    fig.update_xaxes(range=[vb["lon_min"], vb["lon_max"]],
                     showgrid=False, visible=False, constrain="domain")
    fig.update_yaxes(range=[vb["lat_min"], vb["lat_max"]],
                     showgrid=False, visible=False, scaleanchor="x",
                     scaleratio=1.0 / cos_lat, constrain="domain")
    fig.update_layout(
        title=dict(text=title, font=dict(size=13, color="#ccc")),
        height=640, margin=dict(l=0, r=0, t=34, b=0),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def _fig_ssec_image(img_rgba, bounds, title, volcanoes):
    """Mostrar imagen SSEC como go.Image con volcanes."""
    fig = go.Figure()

    lat_min = bounds["lat_min"]
    lat_max = bounds["lat_max"]
    lon_min = bounds["lon_min"]
    lon_max = bounds["lon_max"]

    import base64, io
    from PIL import Image as PILImage

    # Convertir RGBA a RGB
    rgb = img_rgba[:, :, :3].copy()
    alpha = img_rgba[:, :, 3:4].astype(np.float32) / 255.0
    rgb = (rgb.astype(np.float32) * alpha).astype(np.uint8)

    buf = io.BytesIO()
    PILImage.fromarray(rgb).save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()

    # Scatter invisible para fijar el dominio del eje
    fig.add_trace(go.Scatter(
        x=[lon_min, lon_max], y=[lat_min, lat_max],
        mode="markers", marker=dict(opacity=0), showlegend=False,
        hoverinfo="skip",
    ))

    # Imagen georeferenciada con add_layout_image (respeta eje Y geográfico)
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

    # Volcanes monitoreados (RNVV) + frontera Chile-Argentina (helper comun
    # con la vista de altura). marker_size chico porque la region RGB puede
    # ser Chile completo (muchos volcanes apilados).
    _overlay_volcanoes_border(fig, bounds, level="region")

    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color="#ccc")),
        xaxis_title="Longitud", yaxis_title="Latitud",
        height=700, template="plotly_dark",
        # constrain="domain": sin esto Plotly ensancha el RANGO para cumplir el
        # aspecto de scaleanchor, en vez de encoger el area de dibujo.
        xaxis=dict(constrain="domain"),
        yaxis=dict(scaleanchor="x", scaleratio=1, constrain="domain"),
        margin=dict(t=45, b=40, l=50, r=20),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig


# ── VOLCAT portal: productos por sector (Ash Height, Loading, Probability, Reff) ──

# Cada producto tiene 4 campos:
#   label_es: nombre en dropdown (con unidad)
#   short:    descripcion corta (1 linea, para badge debajo del selector)
#   icon:     icono visual para cheat-sheet
#   long:     panel interpretativo extendido (Markdown) usado en expander
VOLCAT_PRODUCTS = {
    "Ash_Height": {
        "label_es": "Altura de pluma (km AMSL)",
        "short":    "Altura del tope de la pluma sobre el nivel del mar. Más alto = más energético.",
        "icon":     "⬆",
        "long":     """
- **Unidad**: km sobre el nivel del mar (AMSL).
- **Algoritmo**: Pavolonis et al. 2013: ajuste simultáneo de
  temperatura del tope, espesor óptico y radio efectivo contra
  forward model RTM. Tc → altura usando perfil GFS de temperatura.
- **Precisión**: ±1-2 km en plumas opacas, ±3-4 km en plumas
  delgadas (τ<0.5) o sobre cirrus.
- **Limitación**: si pluma transparente al IR, subestima. Si hay
  nube meteo debajo, también subestima. Cruzar con Ash RGB.
""",
    },
    "Ash_Loading": {
        "label_es": "Carga columnar (g/m²)",
        "short":    "Cuántos gramos de ceniza por m² hay en la columna. Más alto = pluma más densa.",
        "icon":     "⚖",
        "long":     """
- **Unidad**: g/m² (carga columnar de masa de ceniza).
- **Uso**: integrar sobre área de pluma → tonelaje total.
  Combinado con velocidad → tasa de emisión (MER, kg/s).
- **Limitación**: solo cuantificable cuando hay detección estable
  y τ moderado (0.3-2). Plumas opacas saturan; delgadas tienen
  ruido alto.
""",
    },
    "Ash_Probability": {
        "label_es": "Probabilidad de ceniza (%)",
        "short":    "Confianza de que el píxel sea ceniza real (no cirrus/polvo). Filtro recomendado: >60%.",
        "icon":     "✓",
        "long":     """
- **Unidad**: 0-100%.
- **Uso**: confianza de que el píxel contiene ceniza volcánica
  vs cirrus / dust del desierto / nube de hielo.
- **Tip operativo**: usar como filtro sobre Ash_Height y
  Ash_Loading. Solo confiar en valores con probability > 60-70%.
""",
    },
    "Ash_Reff": {
        "label_es": "Radio efectivo (μm)",
        "short":    "Tamaño típico de partícula. <5 μm = fino (transporte largo). >10 μm = grueso (cae cerca).",
        "icon":     "●",
        "long":     """
- **Unidad**: μm (radio efectivo de partícula).
- **Uso**: indicador del modo de eyección. Finas (Reff < 5 μm)
  → eyección violenta + transporte largo. Gruesas (Reff > 10 μm)
  → eyección débil o cerca del cráter.
- **Limitación**: requiere asunción de composición (silicato).
  Basáltica vs riolítica tienen propiedades ópticas distintas.
""",
    },
}


def _volcat_cheatsheet_html() -> str:
    """Mini cheat-sheet de los 4 productos VOLCAT como chips visuales.

    Pensado para ir arriba del selector — el usuario ve los 4 productos
    de un vistazo antes de elegir.
    """
    chips = []
    for k, p in VOLCAT_PRODUCTS.items():
        chips.append(
            f'<div style="background:rgba(17,24,34,0.55); '
            f'border:1px solid rgba(100,120,140,0.2); '
            f'border-radius:6px; padding:0.35rem 0.6rem; '
            f'font-size:0.72rem; line-height:1.35; flex:1; min-width:160px;">'
            f'<div style="color:#c0ccd8; font-weight:700; margin-bottom:0.1rem;">'
            f'<span style="color:#4a9eff;">{p["icon"]}</span> '
            f'{p["label_es"]}'
            f'</div>'
            f'<div style="color:#7a8a99; font-size:0.7rem;">{p["short"]}</div>'
            f'</div>'
        )
    return (
        '<div style="display:flex; gap:0.4rem; flex-wrap:wrap; margin:0.3rem 0 0.5rem 0;">'
        + "".join(chips) + '</div>'
    )


try:
    from src.cache_ttl import TTL_VOLCAT, TTL_FRAME_IMAGE
except Exception:
    # Fallback si Streamlit Cloud falla el import cross-package
    TTL_VOLCAT = 300
    TTL_FRAME_IMAGE = 7200


@st.cache_data(ttl=TTL_VOLCAT, show_spinner=False)
def _volcat_latest_cached(sector: str, instr: str, image_type: str) -> dict | None:
    """Cache TTL_VOLCAT — el VOLCAT publica cada 10 min con scan ABI."""
    return volcat_latest(sector, instr=instr, image_type=image_type)


# Wrappers cacheados de RealEarth API. Antes las llamadas a fetch_image y
# fetch_vaa_geojson eran sin cache → cada rerun bajaba 600x600 PNGs (~50KB c/u).
# Con cache TTL_VOLCAT, dentro de la misma ventana 5 min se reutilizan.
@st.cache_data(ttl=TTL_VOLCAT, show_spinner=False)
def _get_latest_time_cached(product_key: str) -> str | None:
    return get_latest_time(product_key)


@st.cache_data(ttl=TTL_VOLCAT, show_spinner=False)
def _fetch_image_cached(product_key: str, bounds: dict, time: str | None):
    """Wrapper cacheado de RealEarth fetch_image. Bounds cacheado por dict
    serializable (Streamlit hashea el dict)."""
    return fetch_image(product_key, bounds=bounds, time=time)


@st.cache_data(ttl=TTL_VOLCAT, show_spinner=False)
def _fetch_vaa_cached():
    return fetch_vaa_geojson()


@st.cache_data(ttl=TTL_FRAME_IMAGE, show_spinner=False)
def _volcat_image_bytes_cached(image_url: str) -> bytes:
    """Core cacheado: LANZA si la descarga falla o viene vacía.

    st.cache_data no guarda excepciones, así que una falla no queda memorizada
    y el próximo llamado reintenta. Antes devolvía b"" desde aquí y ese vacío
    quedaba guardado las 2 h del TTL para ese cuadro: el colorbar y la señal
    VOLCAT por volcán (dashboard/volcat_senal.py) se quedaban sin PNG aunque
    SSEC ya respondiera.
    """
    import requests
    r = requests.get(image_url, timeout=30)
    r.raise_for_status()
    if not r.content:
        raise ValueError("PNG VOLCAT vacío")
    return r.content


def _volcat_image_bytes(image_url: str) -> bytes:
    """PNG raw del VOLCAT, cacheado por URL (la URL incluye el timestamp del
    cuadro). b"" si no se pudo bajar en este intento."""
    try:
        return _volcat_image_bytes_cached(image_url)
    except Exception as e:
        logger.warning("Error bajando %s: %s", image_url, e)
        return b""


@st.cache_data(ttl=TTL_FRAME_IMAGE, show_spinner=False)
def _volcat_colorbar_strip(image_url: str) -> bytes:
    """Extrae la TIRA DEL COLORBAR (escala km AMSL) de la imagen VOLCAT completa.

    El `legend_url` de SSEC (overlays/maps/...MAP...) NO es un colorbar: es un
    mapa de costa. El colorbar REAL está QUEMADO al pie de la imagen del producto
    (image_url): a la derecha 'Ash/Dust Height [km AMSL]' (arcoíris) y a la
    izquierda '10.3 µm BT [K]'. Recortamos esa franja inferior EXCLUYENDO el
    globo RealEarth (izq) y los logos NOAA (der). Reutiliza el download cacheado.
    """
    import io
    from PIL import Image
    raw = _volcat_image_bytes(image_url)
    if not raw:
        return b""
    try:
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        w, h = im.size
        # Fracciones medidas sobre el layout SSEC (1000x821). El globo RealEarth
        # y los logos NOAA/CIMSS están ARRIBA (y<0.93); los 2 colorbars con sus
        # NÚMEROS y UNIDADES ("10.3 µm BT [K]" / "Ash/Dust Height [km, ASL]")
        # están en la franja inferior (y 0.935→1.0). Tomamos esa franja desde
        # 0.065*w hasta el BORDE DERECHO (w) para NO cortar ni el inicio de la
        # escala BT ni el final de la escala de altura. (fix jun 2026: el 0.985*w
        # previo cortaba el "0" del "20" en Ash/Dust Height — verificado contra
        # la imagen SSEC 1000×821: el "20" llega hasta ~x=993, no hay logo a la
        # derecha de la franja inferior.)
        crop = im.crop((int(0.065 * w), int(0.935 * h), w, h))
        buf = io.BytesIO()
        crop.save(buf, format="PNG")
        return buf.getvalue()
    except Exception as e:
        logger.warning("colorbar strip fail: %s", e)
        return b""


# Fraccion del ANCHO del strip donde cae el GAP entre la barra BT (grayscale,
# izq) y la de altura (arcoiris, der). Medido sobre el layout SSEC (935px): BT
# ~x[0,440], gap blanco ~[420,467], altura ~[467,935]. Cortar a 0.48 separa las
# dos escalas sin partir numeros ni labels. (jun 2026)
_COLORBAR_SPLIT_FRAC = 0.48


def _volcat_colorbar_split_vertical(image_url: str) -> tuple[bytes, bytes]:
    """Separa el colorbar VOLCAT en sus DOS escalas y las devuelve VERTICALES.

    El strip SSEC trae dos escalas pegadas: '10.3 µm BT [K]' (grayscale, izq) y
    'Ash/Dust Height [km, ASL]' (arcoiris, der). Las corto en el gap (~48% del
    ancho) y roto cada una 90° CCW (valores abajo→arriba, label de costado).
    Devuelve (bt_vertical, height_vertical) para incrustar una a cada lado del
    mapa -> ninguna tapa la cordillera ni va debajo (evita scroll). Reusa el
    strip horizontal cacheado. (jun 2026, pedido OVDAS)
    """
    raw = _volcat_colorbar_strip(image_url)
    if not raw:
        return b"", b""
    try:
        import io
        from PIL import Image
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        w, h = im.size
        split = int(_COLORBAR_SPLIT_FRAC * w)
        parts = (im.crop((0, 0, split, h)).rotate(90, expand=True),      # BT
                 im.crop((split, 0, w, h)).rotate(90, expand=True))      # altura
        out = []
        for p in parts:
            buf = io.BytesIO()
            p.save(buf, format="PNG")
            out.append(buf.getvalue())
        return out[0], out[1]
    except Exception as e:
        logger.warning("colorbar split vertical fail: %s", e)
        return b"", b""


@st.cache_data(ttl=TTL_FRAME_IMAGE, show_spinner=False)
def _volcat_image_with_overlays(image_url: str,
                                 volcanoes_url: str | None,
                                 latlon_url: str | None) -> bytes:
    """Compone la imagen VOLCAT base + overlays de SSEC (fronteras lat/lon
    y marcadores de volcanes), todos pre-alineados al mismo sector.

    Los overlays de SSEC son PNG RGBA del MISMO tamano que la base, asi que
    es alpha-composite directo (fronteras primero, volcanes encima). Asi la
    imagen VOLCAT pasa a mostrar los volcanes — antes era IR pelado sin
    referencia geografica. Cacheada por las 3 URLs (incluyen timestamp).
    """
    import io
    from concurrent.futures import ThreadPoolExecutor
    import requests
    from PIL import Image

    def _dl(url):
        """Baja una URL y la abre como PIL RGBA (None si falla/vacia)."""
        if not url:
            return None
        try:
            r = requests.get(url, timeout=30)
            r.raise_for_status()
            return Image.open(io.BytesIO(r.content)).convert("RGBA")
        except Exception as e:
            logger.warning("VOLCAT dl %s: %s", url, e)
            return None

    # Descargas EN PARALELO (base + fronteras + volcanes). Antes eran
    # seriales -> 3 round-trips x 3 zonas = 9 seriales, hacian el frame
    # VOLCAT tan lento que trababa la rotacion de 10s del Modo Sala.
    with ThreadPoolExecutor(max_workers=3) as ex:
        f_base = ex.submit(_dl, image_url)
        f_ll = ex.submit(_dl, latlon_url)
        f_vol = ex.submit(_dl, volcanoes_url)
        base, ll, vol = f_base.result(), f_ll.result(), f_vol.result()

    if base is None:
        return b""
    # Composicion: fronteras/grilla primero, volcanes ENCIMA (mas visibles).
    for ov in [ll, vol]:
        if ov is not None and ov.size == base.size:
            base = Image.alpha_composite(base, ov)
    buf = io.BytesIO()
    base.convert("RGB").save(buf, format="PNG")
    return buf.getvalue()


def _volcat_reproject_ps(base, coords: dict, left: int, top: int,
                         right: int, bot: int) -> dict | None:
    """Reproyecta la region [left,right]x[top,bot] de una imagen VOLCAT en
    Polar Stereographic (sector Chile_South_2_km) a una grilla regular lat/lon
    (Plate Carree), y devuelve {'png','bounds'} listo para georeferenciar lineal
    en plotly. None si faltan pyproj/scipy.

    POR QUE: el sector sur de SSEC se sirve en PS (coords PROJECTION='PS',
    SCALE_FACTOR en metros/pixel, ECCENT/SECOND_REF_LAT/REF_LON). La imagen es
    lineal en el PLANO de proyeccion, NO en lat/lon, asi que el stretch lineal
    de plotly desalinea el overlay (volcanes/frontera) hacia los bordes: medido
    ~0.45 deg ~ 50 km abajo, vs ~ancho de linea con esta reproyeccion. El path
    CE (Chile_North/Central) NO pasa por aca.

    Convencion SSEC validada (jun 2026) contra la grilla cyan: el pixel origen
    (col=OFFSET_X, row=OFFSET_Y) cae en (ORIGIN_LAT, ORIGIN_LON); el paso es
    SCALE_FACTOR metros/pixel en el plano; proj stere lat_0=-90 lat_ts=
    SECOND_REF_LAT lon_0=REF_LON sobre WGS84. -> lat enteras -42..-54 y lon
    enteras -85..-60 caen exactas en sus lineas.
    """
    try:
        import io as _io
        import numpy as np
        from pyproj import Transformer
        from scipy.ndimage import map_coordinates
    except Exception:
        return None
    try:
        reflon = _norm_origin_lon(coords["REF_LON"])
        olon = _norm_origin_lon(coords["ORIGIN_LON"])
        olat = coords["ORIGIN_LAT"]
        OX = coords.get("OFFSET_X", 0)
        OY = coords.get("OFFSET_Y", 0)
        SF = float(coords["SCALE_FACTOR"])          # metros/pixel en el plano
        lat_ts = coords.get("SECOND_REF_LAT", -60)
        P = Transformer.from_crs(
            "EPSG:4326",
            f"+proj=stere +lat_0=-90 +lat_ts={lat_ts} +lon_0={reflon} "
            f"+ellps=WGS84 +x_0=0 +y_0=0",
            always_xy=True)
        Xo, Yo = P.transform(olon, olat)            # (X,Y) del pixel origen
        # pixel (col,row) -> plano: X = Xo+(col-OX)*SF ; Y = Yo+(OY-row)*SF
        arr = np.asarray(base.convert("RGB"))

        # bounds lat/lon de la region cropeada (muestreo grueso -> min/max, PS
        # curva los meridianos asi que no basta con las 4 esquinas).
        cc = np.linspace(left, right, 40)
        rr = np.linspace(top, bot, 40)
        CC, RR = np.meshgrid(cc, rr)
        Xg = Xo + (CC - OX) * SF
        Yg = Yo + (OY - RR) * SF
        lon_g, lat_g = P.transform(Xg.ravel(), Yg.ravel(), direction="INVERSE")
        lon_g = np.asarray(lon_g); lat_g = np.asarray(lat_g)
        bounds = {
            "lat_min": float(np.nanmin(lat_g)), "lat_max": float(np.nanmax(lat_g)),
            "lon_min": float(np.nanmin(lon_g)), "lon_max": float(np.nanmax(lon_g)),
        }

        # grilla de salida Plate Carree; cada pixel de salida -> pixel fuente.
        out_w = max(64, int(right - left))
        out_h = max(64, int(bot - top))
        lats_out = np.linspace(bounds["lat_max"], bounds["lat_min"], out_h)
        lons_out = np.linspace(bounds["lon_min"], bounds["lon_max"], out_w)
        LON, LAT = np.meshgrid(lons_out, lats_out)
        Xs, Ys = P.transform(LON.ravel(), LAT.ravel())   # latlon -> plano
        Xs = np.asarray(Xs); Ys = np.asarray(Ys)
        src_col = (Xs - Xo) / SF + OX                     # -> pixel original
        src_row = OY - (Ys - Yo) / SF
        rc = np.array([src_row, src_col])                # (2, N)
        out = np.zeros((out_h, out_w, 3), dtype=np.uint8)
        for ch in range(3):
            vals = map_coordinates(arr[:, :, ch].astype(np.float32), rc,
                                   order=1, mode="constant", cval=0.0,
                                   prefilter=False)
            out[:, :, ch] = np.clip(vals.reshape(out_h, out_w), 0, 255
                                    ).astype(np.uint8)
        from PIL import Image as _PILImg
        buf = _io.BytesIO()
        _PILImg.fromarray(out).save(buf, format="PNG")
        return {"png": buf.getvalue(), "bounds": bounds}
    except Exception as e:
        logger.warning("VOLCAT PS reproject fallo: %s", e)
        return None


class _VolcatMapUnavailable(Exception):
    """Fallo TRANSITORIO al bajar/recortar el frame VOLCAT (SSEC caido o coords
    rotas). El core cacheado lo LANZA en vez de devolver {} porque st.cache_data
    NO cachea excepciones -> la proxima llamada reintenta hasta exito, en lugar
    de dejar la zona en blanco las 2h del TTL. (fix jun 2026, audit Modo Guardia)
    """


@st.cache_data(ttl=TTL_FRAME_IMAGE, show_spinner=False)
def _volcat_map_only_cached(image_url: str, latlon_url: str | None,
                            coords: dict) -> dict:
    """Core cacheado de _volcat_map_only. Lanza _VolcatMapUnavailable en fallo
    (NO devuelve {}) para no envenenar la cache con el negativo. Solo los
    EXITOS quedan cacheados. Usar via el wrapper _volcat_map_only."""
    import io
    import math
    from concurrent.futures import ThreadPoolExecutor
    import numpy as np
    import requests
    from PIL import Image

    def _dl(url):
        if not url:
            return None
        try:
            r = requests.get(url, timeout=30)
            r.raise_for_status()
            return Image.open(io.BytesIO(r.content)).convert("RGBA")
        except Exception as e:
            logger.warning("VOLCAT dl %s: %s", url, e)
            return None

    with ThreadPoolExecutor(max_workers=2) as ex:
        f_base = ex.submit(_dl, image_url)
        f_ll = ex.submit(_dl, latlon_url)
        base, ll = f_base.result(), f_ll.result()
    if base is None:
        raise _VolcatMapUnavailable("descarga SSEC del frame fallo")
    w, h = base.size

    # Extent del mapa via lineas de grilla cyan del overlay latlon.
    top, bot, left, right = 0, h - 1, 0, w - 1
    if ll is not None and ll.size == base.size:
        a = np.array(ll)
        alpha = a[:, :, 3] > 40
        cyan = (a[:, :, 1] > 150) & (a[:, :, 2] > 150) & (a[:, :, 0] < 120) & alpha
        ys = np.where(cyan.any(axis=1))[0]
        xs = np.where(cyan.any(axis=0))[0]
        if len(ys) and len(xs):
            top, bot = int(ys.min()), int(ys.max())
            left, right = int(xs.min()), int(xs.max())

    # SSEC tambien quema el texto amarillo "GOES-19 ABI (fecha)" SOBRE la
    # esquina superior del mapa (debajo del titulo blanco ya recortado).
    # Lo detectamos por su color amarillo brillante y recortamos hasta
    # despues — redundante con nuestro header de zona+hora.
    try:
        rgb = np.array(base.convert("RGB"))
        scan_to = min(top + 70, h)
        yellow = ((rgb[:scan_to, :, 0] > 170) & (rgb[:scan_to, :, 1] > 170)
                  & (rgb[:scan_to, :, 2] < 110))
        yrows = np.where(yellow.sum(axis=1) > 5)[0]
        if len(yrows):
            top = max(top, int(yrows.max()) + 4)
    except Exception:
        pass

    # PROYECCION: Chile_South_2_km se sirve en Polar Stereographic (PS), no en
    # Plate Carree como North/Central. En PS la imagen es lineal en el plano de
    # proyeccion, NO en lat/lon -> reproyectamos a Plate Carree para que el
    # stretch lineal de plotly + el overlay (volcanes/frontera) alineen (sin
    # esto el corrimiento llega a ~0.45 deg ~50 km en los bordes). El path CE de
    # abajo queda intacto para los demas sectores. (fix jun 2026, validado vs la
    # grilla cyan)
    if str(coords.get("PROJECTION", "")).upper() == "PS":
        ps = _volcat_reproject_ps(base, coords, left, top, right, bot)
        if ps is not None:
            return ps
        # sin pyproj/scipy -> caemos al path CE lineal (aproximado pero algo).

    try:
        dp = math.degrees(coords["SCALE_FACTOR"] / coords["EQ_RADIUS"])
        lat0 = coords["ORIGIN_LAT"] + coords.get("OFFSET_Y", 0) * dp
        lon0 = _norm_origin_lon(coords["ORIGIN_LON"]) + coords.get("OFFSET_X", 0) * dp
        bounds = {
            "lat_max": lat0 - top * dp, "lat_min": lat0 - bot * dp,
            "lon_min": lon0 + left * dp, "lon_max": lon0 + right * dp,
        }
    except Exception as e:
        raise _VolcatMapUnavailable("coords del sector invalidas") from e

    crop = base.crop((left, top, right + 1, bot + 1)).convert("RGB")
    buf = io.BytesIO()
    crop.save(buf, format="PNG")
    return {"png": buf.getvalue(), "bounds": bounds}


def _volcat_map_only(image_url: str, latlon_url: str | None,
                     coords: dict) -> dict:
    """Baja la imagen VOLCAT y la RECORTA al area del mapa, quitando el titulo
    quemado (arriba) y la colorbar quemada (abajo) de SSEC. Usa el overlay de
    grilla latlon como referencia robusta del extent. Devuelve {'png','bounds'}
    o {} si el frame no esta disponible.

    Wrapper NO cacheado sobre _volcat_map_only_cached: traduce el fallo
    transitorio (_VolcatMapUnavailable) a {} para los callers, SIN cachear el
    negativo -> un blip de SSEC no deja la zona en blanco las 2h del TTL; se
    reintenta en cada render hasta que SSEC responde. (fix jun 2026)
    """
    try:
        return _volcat_map_only_cached(image_url, latlon_url, coords)
    except _VolcatMapUnavailable:
        return {}


def _volcat_sector_bounds(coords: dict, w: int, h: int) -> dict | None:
    """Deriva los lat/lon bounds de la imagen VOLCAT desde la proyeccion
    Cylindrical Equidistant (Plate Carree) de SSEC.

    OJO: SOLO vale para sectores CE (Chile_North/Central). Para PS
    (Chile_South_2_km) la relacion pixel->lat/lon NO es lineal -> usar el
    camino de _volcat_reproject_ps. Esta funcion hoy NO tiene call sites (el
    georef vivo pasa por _volcat_map_only); se mantiene como utilitario CE.

    VALIDADO (mayo 2026) contra las lineas de grilla del overlay latlon:
    con OFFSET_Y aplicado al lat de origen, las lineas caen en enteros
    exactos (lon -75/-65, lat -18/-20/...-30). Esto permite georeferenciar
    la imagen en plotly y dibujar NUESTROS volcanes (mismos que las RGB)
    en vez del overlay sobrecargado de SSEC.
    """
    try:
        import math
        dp = math.degrees(coords["SCALE_FACTOR"] / coords["EQ_RADIUS"])
        lon_min = _norm_origin_lon(coords["ORIGIN_LON"]) + coords.get("OFFSET_X", 0) * dp
        lat_max = coords["ORIGIN_LAT"] + coords.get("OFFSET_Y", 0) * dp
        return {
            "lon_min": lon_min, "lon_max": lon_min + w * dp,
            "lat_max": lat_max, "lat_min": lat_max - h * dp,
        }
    except Exception:
        return None


def _volcat_dt_obj(s: str | None):
    """'2026-04-25_17-20-30' -> datetime UTC (o None)."""
    if not s:
        return None
    try:
        from datetime import datetime, timezone
        d, t = s.split("_")
        hh, mm, ss = t.split("-")
        return datetime(*map(int, d.split("-")), int(hh), int(mm), int(ss),
                        tzinfo=timezone.utc)
    except Exception:
        return None


def _parse_volcat_dt(s: str | None) -> str:
    """'2026-04-25_17-20-30' -> '2026-04-25 17:20 UTC (...CL)'."""
    dt = _volcat_dt_obj(s)
    if dt is None:
        return s or "s/d"
    return fmt_both_long(dt)


# ── Altura propia INDICATIVA: ACHA NOAA (ABI-L2-ACHA2KMF) ∩ máscara de ceniza ──
# Complementa al VOLCAT (que sigue siendo el primario cuantitativo) con MENOR
# latencia (~13 min vs 30-50) y de forma independiente del host SSEC. NO es el
# producto VAA: ACHA es altura de nube genérica, la máscara de ceniza la pone
# nuestra detección por BTD split-window. Ver docs/own_volcat/FASE0_ARRANQUE.md.


@st.cache_data(ttl=TTL_VOLCAT, show_spinner=False)
def _acha_plume_cached(volc_name: str, radius_deg: float, bucket: str) -> dict | None:
    """Wrapper cacheado de plume_top_height. `bucket` (cuño de 10 min) invalida
    el cache cuando llega un scan nuevo. Lazy import por el gotcha de hot-reload.

    El dict resultante trae numpy arrays (field_km/lat/lon) — picklables, ok
    para st.cache_data. Devuelve None si el módulo no carga (deploy degradado)."""
    from datetime import datetime, timezone
    try:
        from src.process.acha_plume_height import plume_top_height
    except Exception:
        logger.exception("acha_plume_height no importable")
        return None
    return plume_top_height(datetime.now(timezone.utc), volc_name,
                            radius_deg=radius_deg)


@st.cache_data(ttl=TTL_VOLCAT, show_spinner=False)
def _wenrose_cached(volc_name: str, radius_deg: float, bucket: str) -> dict | None:
    """Wrapper cacheado del retrieval propio de altura (Wen-Rose, Fase 3b):
    despeje de emisividad de 2 canales (11/12 µm) → Tc corregido → perfil GFS.

    Devuelve EN UN SOLO resultado el tope **Wen-Rose** (`top_km`, corregido) y el
    **BT-matching** (`top_bt_matching_km`, cota opaca, Fase 3a) del MISMO scan —
    así el dashboard muestra los dos sin descargar las bandas dos veces.
    Independiente de SSEC y de la L2 de NOAA."""
    from datetime import datetime, timezone
    try:
        from src.process.wen_rose_height import wen_rose_top_height
    except Exception:
        logger.exception("wen_rose_height no importable")
        return None
    v = get_volcano(volc_name)
    return wen_rose_top_height(
        datetime.now(timezone.utc), volc_name, radius_deg=radius_deg,
        summit_km=v.elevation / 1000.0 if v and v.elevation else None)


def _fig_acha_field(field_km, lat, lon, view_bounds, title: str):
    """Campo de altura del tope (km) sobre los píxeles de ceniza, georef +
    volcanes monitoreados + frontera. Heatmap plotly: las celdas sin ceniza
    quedan transparentes (NaN), así se ve SOLO la pluma coloreada.

    La grilla del satélite es curva: usar la fila y la columna centrales como ejes
    corría la pluma hasta 12 km en las esquinas (Láscar a ±1,5°). El campo se
    remuestrea al píxel más cercano en una malla lat/lon regular de 0,01° (~1 km,
    la mitad del píxel), sin interpolar alturas.
    """
    h, w = field_km.shape
    # Defensivo: si _plume_top_stats recortó field_km (guard de shapes), lat/lon
    # conservan el shape original de la ventana ACHA → alinearlos a field_km
    # antes de derivar los ejes, o el Heatmap quedaría desfasado. (review jun 2026)
    lat = lat[:h, :w]
    lon = lon[:h, :w]
    from scipy.spatial import cKDTree
    paso = 0.01
    lat_1d = np.arange(view_bounds["lat_min"], view_bounds["lat_max"], paso) + paso / 2
    lon_1d = np.arange(view_bounds["lon_min"], view_bounds["lon_max"], paso) + paso / 2
    k = float(np.cos(np.radians(lat_1d.mean())))      # 1° de lon en grados de lat
    ok = np.isfinite(lat) & np.isfinite(lon)
    LON, LAT = np.meshgrid(lon_1d, lat_1d)
    _, idx = cKDTree(np.c_[lon[ok] * k, lat[ok]]).query(np.c_[LON.ravel() * k, LAT.ravel()])
    field_km = field_km[ok][idx].reshape(LAT.shape)
    finite = field_km[np.isfinite(field_km)]
    vmax = float(finite.max()) if finite.size else 12.0
    fig = go.Figure()
    fig.add_trace(go.Heatmap(
        z=field_km, x=lon_1d, y=lat_1d,
        colorscale="Turbo", zmin=0.0, zmax=max(vmax, 4.0),
        hoverongaps=False,
        colorbar=dict(title=dict(text="km<br>AMSL", side="right"),
                      thickness=14, len=0.9),
        hovertemplate="lat %{y:.2f}°, lon %{x:.2f}°<br>"
                      "tope %{z:.1f} km<extra></extra>",
    ))
    _overlay_volcanoes_border(fig, view_bounds, level="focus")
    cos_lat = max(0.1, float(np.cos(np.radians(
        (view_bounds["lat_min"] + view_bounds["lat_max"]) / 2))))
    fig.update_xaxes(range=[view_bounds["lon_min"], view_bounds["lon_max"]],
                     showgrid=False, visible=False, constrain="domain")
    fig.update_yaxes(range=[view_bounds["lat_min"], view_bounds["lat_max"]],
                     showgrid=False, visible=False, scaleanchor="x",
                     scaleratio=1.0 / cos_lat, constrain="domain")
    fig.update_layout(
        title=dict(text=title, font=dict(size=13, color="#ccc")),
        height=560, margin=dict(l=0, r=0, t=34, b=0),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(8,11,16,1)",
    )
    return fig


# Mínimo de píxeles con señal en 8,4 µm (BT 8.4−11.2 < umbral) para mencionarla
# cuando no hay máscara de ceniza. Es un aviso de contexto, no una detección de gas.
_SO2_CONTEXT_MIN_PX = 6


def mensaje_sin_ceniza(ts_txt: str, radius_deg: float, so2_px: int,
                       so2_min: float | None,
                       descartado: dict | None = None) -> str:
    """Texto cuando ningún método encontró ceniza en el encuadre. PURA.

    QUÉ: siempre advierte que puede haber pluma; si además hay señal en 8,4 µm, la
    informa sin afirmar que sea gas.
    POR QUÉ: (1) la máscara es BTD 11-12 µm < -1 K y una pluma tenue o con poca ceniza
    no llega a ese umbral (la diaria de Nevados de Chillán no baja de -0,5 K en los
    cuadros con VOLCAT; S40 vio máscara en 8 de 110 scans con VOLCAT dibujando pluma).
    (2) BT 8,4-11,2 µm < -3 K también sale de suelo seco (emite menos en 8,4 µm) y de
    nube. El 25-12-2026 a las 16:50 UTC pasó el mínimo en 5 de 6 lugares sin volcán, y el
    texto anterior lo llamaba "pluma de SO2/gas" y tapaba la advertencia (1).
    """
    if descartado:
        from src.process.scene import CONTACTO_KM
        n = descartado["px"]
        return (
            f"Scan **{ts_txt}**: hay firma de ceniza en {n} "
            f"píxel{'es' if n != 1 else ''} del encuadre ({descartado['km2']:.0f} km²), "
            f"pero lo más cercano está a {descartado['dist_km']:.0f} km del volcán y "
            f"no se le atribuye una altura (se pide contacto a {CONTACTO_KM:.0f} km o "
            "menos). Lejos del cráter lo más común es una firma falsa, pero también "
            "**puede ser una pluma que ya se alejó**: revisa GeoColor, Ash RGB y VOLCAT.")
    texto = (
        f"Scan **{ts_txt}**: sin firma de ceniza en el encuadre "
        f"(±{radius_deg:g}°) → sin tope que reportar. **Que no haya "
        "firma no quiere decir que no haya pluma**: una pluma tenue o con "
        "poca ceniza (como la diaria de Nevados de Chillán) no baja la "
        "diferencia 11−12 µm de −1 K y queda bajo lo que este método ve. "
        "Revisa GeoColor, Ash RGB y VOLCAT."
    )
    if so2_px >= _SO2_CONTEXT_MIN_PX:
        minimo = f", mínimo {so2_min:.1f} K" if so2_min is not None else ""
        texto += (
            f"\n\nAdemás hay señal en 8,4 µm ({so2_px} píxeles en todo el "
            f"encuadre{minimo}). **Por sí sola no confirma gas**: el SO₂ la "
            "produce, pero también el suelo seco y la nube. Mira en el "
            "indicador SO₂ si nace en el cráter y sigue al viento. Si es gas, "
            "la altura propia no aplica: el SO₂ es transparente en 11 µm."
        )
    return texto


def render_topes(v_obj, wr: dict | None, acha: dict | None) -> None:
    """Los topes de los tres métodos con todo lo que hay que saber para usarlos.

    La usan la página VOLCAT y la tira de la grilla de volcán. Eran dos copias y la
    de la grilla, que es la vista de turno, mostraba un tope de un píxel sin la
    confianza "muy baja" ni los avisos que el cálculo ya traía. Se llama sólo si al
    menos un método dio tope.
    """
    acha_ok = bool(acha) and acha.get("status") == "ok"
    wr_ok = bool(wr) and wr.get("status") == "ok"
    cima_km = (v_obj.elevation or 0) / 1000.0

    cols = st.columns(5)
    with cols[0]:
        if acha_ok:
            kpi_card(f"{acha['top_km']:.1f} km", "ACHA NOAA · p95")
        else:
            kpi_card("s/d", "ACHA (sin retrieval)")
    with cols[1]:
        bt_cota = wr.get("top_bt_matching_km") if wr_ok else None
        kpi_card(f"{bt_cota:.1f} km" if bt_cota is not None else "s/d",
                 "BT-matching · cota")
    with cols[2]:
        if wr_ok:
            lo, hi = wr.get("top_km_lo"), wr.get("top_km_hi")
            n_corr = wr.get("n_corrected") or 0
            # Si todo se revirtió a la cota (corrección no confiable), el headline
            # es la cota, no un "corregido" — el sublabel lo dice.
            base = "Wen-Rose · corregido" if n_corr > 0 else "Wen-Rose · cota (≥)"
            sub = base
            if lo is not None and hi is not None and (hi - lo) > 0.3:
                sub = f"{base} · {lo:.1f} a {hi:.1f} km"
            kpi_card(f"{wr['top_km']:.1f} km", sub)
        else:
            kpi_card("s/d", "Wen-Rose")
    with cols[3]:
        medido = wr if wr_ok else acha
        km2 = medido.get("mask_km2")
        kpi_card(f"{medido.get('mask_px') or 0} px", "Con firma de ceniza"
                 + (f" · {km2:.0f} km²" if km2 is not None else ""))
    with cols[4]:
        kpi_card(f"{cima_km:.1f} km", f"Cima de {v_obj.name}")

    def _capped_txt(r):
        nc = (r or {}).get("n_capped") or 0
        if (r or {}).get("all_capped"):
            return " · ⚠ todos los píxeles en la tropopausa (cirros/overshooting)"
        return (f" · {nc} px en la tropopausa excluidos del tope" if nc else "")

    # Corrección Wen-Rose sobre el BT-matching (la mejora de Fase 3b).
    if wr_ok:
        d = wr.get("delta_km")
        n_corr = wr.get("n_corrected") or 0
        ts_k = wr.get("ts_k")
        ts_src = wr.get("ts_source", "s/d")
        lat_min = wr.get("latency_min")
        ts_part = (f"Ts fondo ≈ {ts_k:.0f} K [{ts_src}]" if ts_k is not None
                   else "Ts no disponible")
        lat_part = f" · latencia ~{lat_min:.0f} min" if lat_min is not None else ""
        if n_corr > 0 and d is not None:
            st.caption(
                f"**Wen-Rose corrigió +{d:.1f} km** sobre el BT-matching en "
                f"{n_corr:,}/{wr.get('mask_px', 0):,} píxeles semitransparentes "
                f"(despeje de emisividad 11/12 µm, β={wr.get('beta')}). El "
                f"BT-matching es cota inferior; Wen-Rose acerca al tope real. "
                f"{ts_part}{lat_part}.{_capped_txt(wr)}"
            )
        elif (wr.get("n_reverted") or 0) > 0:
            st.caption(
                f"Wen-Rose **no pudo restringir la magnitud** en "
                f"{wr['n_reverted']:,}/{wr.get('mask_px', 0):,} píxeles (pluma muy "
                f"fina o corrección saturada en la tropopausa) → se reporta la "
                f"**cota {wr['top_km']:.1f} km** como límite inferior (el tope real "
                f"puede ser mayor; ver banda y CO₂). {ts_part}{lat_part}."
            )
        elif (wr.get("n_sin_contraste") or 0) > 0:
            st.caption(
                f"**{wr['n_sin_contraste']:,} de {wr.get('mask_px', 0):,} píxeles** "
                f"están tan tibios como el fondo: no se sabe si la pluma es opaca y "
                f"Wen-Rose no pudo corregir. El tope de **{wr['top_km']:.1f} km** es "
                f"un límite inferior. {ts_part}{lat_part}.")
        else:
            st.caption(
                f"Todos los píxeles resultaron **opacos** → Wen-Rose = BT-matching "
                f"(sin corrección de emisividad que aplicar). Tope p95 "
                f"**{wr['top_km']:.1f} km** (máx {wr.get('top_max_km', 0):.1f} km). "
                f"{ts_part}{lat_part}.{_capped_txt(wr)}"
            )

        # Confianza INDICATIVA (nunca "alta") + flags de honestidad. La banda β
        # ya va en el sublabel del KPI; acá el badge de confianza y los avisos.
        conf = wr.get("confidence")
        conf_color = {"media": "#7fd17f", "baja": "#ffb020",
                      "muy baja": "#ff6b6b"}.get(conf, "#aabbc8")
        flags = wr.get("flags") or []
        flags_html = ""
        if flags:
            flags_html = (' · <span style="color:#ffb020;">⚠ '
                          + " · ".join(flags) + "</span>")
        # Veredicto del árbitro CO₂ 13.3µm — HONESTO respecto de su degeneración
        # (fix F1, audit jul-2026): con cota baja el BTD no distingue fina-alta de
        # opaca-baja → "n/c", nunca un ✓ verde que "confirme" de más.
        co2 = wr.get("co2_semitransp_btd")
        cv = wr.get("co2_verdict")
        co2_html = ""
        if cv == "consistente_semitransp":
            co2_html = (f' · <span style="color:#7fd17f;">CO₂ 13.3µm consistente '
                        f'c/ semitransp. ({co2:.1f} K)</span>')
        elif cv == "no_discrimina" and co2 is not None:
            co2_html = (' · <span style="color:#8899aa;">CO₂ 13.3µm n/c '
                        '(tope bajo: no distingue fina-alta de opaca-baja)</span>')
        # Confirmación de composición por β-ratios (Pavolonis 2010): el caso
        # "no silicato" ya va en flags; acá la confirmación positiva de ceniza.
        comp = wr.get("composition")
        comp_html = ""
        if comp and comp.get("is_ash"):
            comp_html = (f' · <span style="color:#7fd17f;">β-ratios ✓ silicato '
                         f'(β12/11={comp["beta_12_11"]}, β8.5/11={comp["beta_85_11"]})'
                         f'</span>')
        if conf:
            st.markdown(
                f'<div style="font-size:0.74rem; color:#8899aa; '
                f'margin:-0.3rem 0 0.4rem 0;">Confianza del tope: '
                f'<b style="color:{conf_color};">{conf}</b> '
                f'<span style="color:#66737f;">(INDICATIVO, nunca reemplaza al '
                f'VOLCAT cuantitativo)</span>{co2_html}{comp_html}{flags_html}</div>',
                unsafe_allow_html=True,
            )

    # Cross-check con ACHA (OE independiente de NOAA).
    if acha_ok and wr_ok:
        da = wr["top_km"] - acha["top_km"]
        agree = ("✓ concuerdan (|Δ| ≤ 2.5 km)" if abs(da) <= 2.5
                 else "⚠ discrepan > 2.5 km, revisar")
        st.caption(
            f"Cross-check: Δ(Wen-Rose − ACHA NOAA) = **{da:+.1f} km** · {agree}. "
            "ACHA es un retrieval de altura de nube genérico (OE de NOAA): "
            "coincidencia entre dos métodos independientes sube la confianza."
        )
    elif acha_ok and not wr_ok:
        st.caption(
            f"Sólo ACHA dio un tope (pico {acha['top_max_km']:.1f} km). Es "
            "**INDICATIVO** y sin nivel de confianza, porque ese nivel lo calcula "
            "Wen-Rose: trátalo como confianza muy baja.")

    for metodo, r in (("Wen-Rose y BT-matching", wr), ("ACHA", acha)):
        if r is None or r.get("status") == "no_data":
            st.caption(f"⚠ {metodo} no se pudo calcular: "
                       f"{(r or {}).get('reason') or 'fuente no disponible'}.")

    # Edad del perfil GFS: el tope es tan bueno como el perfil que convierte
    # temperatura en altura.
    gap = (wr or {}).get("profile_gap_min")
    if gap is not None:
        aviso = " ⚠ perfil viejo" if gap > 240 else ""
        st.caption(
            f"Perfil GFS usado para convertir temperatura en altura: "
            f"**{gap:.0f} min** de diferencia con el scan{aviso}. GFS publica cada "
            "6 h: uno de más de 4 h merece desconfianza si el viento cambió.")

    topes = [r["top_km"] for r, ok in ((wr, wr_ok), (acha, acha_ok))
             if ok and r.get("top_km") is not None]
    if topes and max(topes) < cima_km:
        st.warning(
            f"Todos los topes quedan **bajo la cima** ({cima_km:.1f} km), y eso es "
            "imposible para una pluma que sale del cráter: el cálculo midió suelo, "
            "nube baja o una firma falsa. **No uses el número. No descarta una "
            "pluma**: revisa GeoColor, Ash RGB y VOLCAT.")


def _render_acha_indicative_section(v_obj, radius_deg: float,
                                    key_suffix: str) -> None:
    """Bloque de la altura propia INDICATIVA para UN volcán: tres métodos sobre
    los mismos píxeles de ceniza — ACHA NOAA, BT-matching (cota) y Wen-Rose
    (corrección de emisividad sobre el BT-matching).

    Detrás de un botón (baja 3 bandas L1b + el gránulo ACHA, ~varios MB) y
    cacheado 10 min. Etiquetado sin ambigüedad: complementa, no reemplaza, al
    VOLCAT cuantitativo de arriba.
    """
    st.markdown(
        '<div style="background:rgba(255,176,32,0.08); '
        'border-left:3px solid #ffb020; padding:0.45rem 0.75rem; '
        'border-radius:0 6px 6px 0; margin:0.5rem 0; font-size:0.78rem; '
        'line-height:1.5;">'
        '<b style="color:#ffb020;">⬆ Altura del tope · propia (INDICATIVO)</b> '
        '<span style="color:#aabbc8;">Sobre los píxeles de <b>ceniza</b> del '
        'scan: <b>(1) ACHA NOAA</b> (<code>ABI-L2-ACHA2KMF</code>) enmascarado '
        'por nuestra detección, <b>(2) BT-matching</b> (BT 11 µm → perfil GFS, '
        'cota inferior) y <b>(3) Wen-Rose</b> (corrige emisividad con 11/12 µm → '
        'sube el tope en plumas semitransparentes). (2) y (3) son propios e '
        'independientes de SSEC/NOAA. <b>No es VOLCAT</b> ni mide gas/SO₂; el '
        'VOLCAT/SSEC de arriba sigue siendo el número de referencia.</span></div>',
        unsafe_allow_html=True,
    )

    flag_key = f"acha_go_{v_obj.name}_{key_suffix}"
    if st.button("Calcular tope de pluma propio (ACHA + BT-matching + Wen-Rose)",
                 key=f"acha_btn_{v_obj.name}_{key_suffix}"):
        st.session_state[flag_key] = True
    if not st.session_state.get(flag_key):
        st.caption("Producto propio NRT: aprieta para bajar las bandas del scan, "
                   "el gránulo ACHA y el perfil GFS, y calcular el tope por los "
                   "tres métodos. El VOLCAT de arriba sigue siendo la referencia.")
        return

    from datetime import datetime, timezone
    bucket = datetime.now(timezone.utc).strftime("%Y%m%d%H") + \
        str(datetime.now(timezone.utc).minute // 10)
    acha_radius = min(float(radius_deg), 1.5)   # acotar la ventana de descarga
    with st.spinner("Bajando bandas + ACHA + perfil GFS y calculando el tope "
                    "(3 métodos)..."):
        acha = _acha_plume_cached(v_obj.name, acha_radius, bucket)
        wr = _wenrose_cached(v_obj.name, acha_radius, bucket)

    acha_ok = bool(acha) and acha.get("status") == "ok"
    wr_ok = bool(wr) and wr.get("status") == "ok"
    acha_nd = (acha is None) or acha.get("status") == "no_data"
    wr_nd = (wr is None) or wr.get("status") == "no_data"

    if acha_nd and wr_nd:
        reason = (acha or wr or {}).get("reason", "sin datos accesibles")
        st.warning(f"No pude calcular la altura propia: {reason}. "
                   "Puede ser scan ABI atrasado o S3/Open-Meteo intermitente: "
                   "reintenta. No descarta una pluma.")
        return

    # scan/contexto: preferir ACHA (trae el contexto SO2), si no Wen-Rose.
    primary = acha if (acha and acha.get("status") in ("ok", "no_plume")) else wr
    scan_dt = (primary or {}).get("scan_dt")
    ts_txt = "s/d"
    if scan_dt is not None:
        ts_txt = fmt_both_long(scan_dt)

    # ── Sin ceniza por ninguno de los métodos ───────────────────────────
    if not acha_ok and not wr_ok:
        # El contexto SO2 puede venir de cualquiera de los dos resultados (ACHA
        # falla a no_data sin SO2; entonces lo toma de Wen-Rose). (review jun)
        so2_px = int((acha or {}).get("so2_px") or (wr or {}).get("so2_px") or 0)
        so2_min = (acha or {}).get("so2_min") or (wr or {}).get("so2_min")
        st.info(mensaje_sin_ceniza(ts_txt, acha_radius, so2_px, so2_min,
                                   (wr or {}).get("descartado")
                                   or (acha or {}).get("descartado")))
        return

    # ── Al menos un método dio tope ─────────────────────────────────────
    render_topes(v_obj, wr, acha)

    # Mapa del campo: preferir Wen-Rose (corregido), si no ACHA.
    fld = wr if wr_ok else acha
    method_lbl = "Wen-Rose ∩ ceniza" if wr_ok else "ACHA ∩ ceniza"
    view_bounds = {
        "lat_min": v_obj.lat - acha_radius, "lat_max": v_obj.lat + acha_radius,
        "lon_min": v_obj.lon - acha_radius, "lon_max": v_obj.lon + acha_radius,
    }
    # El timestamp del título debe ser el del CAMPO ploteado (fld), no el de
    # `primary` — el gránulo ACHA L2 puede diferir un scan del L1b de Wen-Rose.
    # (fix C3, audit jul-2026)
    fld_dt = fld.get("scan_dt")
    fld_ts_txt = fmt_both_long(fld_dt) if fld_dt else ts_txt
    st.plotly_chart(
        _fig_acha_field(fld["field_km"], fld["lat"], fld["lon"], view_bounds,
                        f"Tope de pluma ({method_lbl}) · INDICATIVO · {fld_ts_txt}"),
        width="stretch",
        config={"displayModeBar": False, "responsive": True},
        key=f"acha_field_{v_obj.name}_{key_suffix}",
    )
    st.caption(
        "▲ cyan = volcanes monitoreados (RNVV) · color = altura del tope (km "
        f"AMSL) SOLO donde hay firma de ceniza · **fuente**: {fld['source']}."
    )
    from src.process.parallax import texto_corrimiento
    st.caption(f"↓ {texto_corrimiento(v_obj)}")
    with st.expander("Cómo se calculan y sus límites", expanded=False):
        from src.process.wen_rose_height import BETA_RANGE, BETA_SILICATE
        beta_txt = (f"β={BETA_SILICATE:g} para ceniza de silicato, banda con β de "
                    f"{BETA_RANGE[0]:g} a {BETA_RANGE[1]:g}")
        st.markdown(
            "**Tres métodos sobre los mismos píxeles de ceniza** "
            "(BTD split-window 11-12 µm < −1 K, del MISMO scan ABI). Sin "
            "prueba con 8,4 µm desde dic-2026: borraba las plumas grandes. "
            "Una pluma opaca o con mucho hielo no da BTD negativa y queda "
            "sin altura propia:\n\n"
            "1. **ACHA NOAA** (`ABI-L2-ACHA2KMF`, var `HT`): retrieval de altura "
            "de tope de nube de NOAA (Heidinger OE), 2 km, filtrado por DQF "
            "(*good*+*marginal*+*opaque*). Latencia ~13 min.\n"
            "2. **BT-matching propio** (Fase 3a): la BT(11 µm) del tope **opaco** ≈ "
            "su temperatura efectiva; se la busca en el **perfil GFS T(z)** "
            "(Open-Meteo) y se interpola a altitud. **Cota inferior**: subestima "
            "plumas semi-transparentes.\n"
            "3. **Wen-Rose propio** (Fase 3b, *Wen & Rose 1994*): usa la "
            "diferencia espectral 11 vs 12 µm para **despejar la emisividad** y "
            "obtener una temperatura de tope corregida (más fría) antes de mapear "
            "a altitud. **Sube** el tope respecto del BT-matching en "
            f"semi-transparentes ({beta_txt}; Ts de cielo claro de la escena). "
            "Misma física que VOLCAT, sin optimal estimation ni RTM.\n\n"
            "- **Tope reportado**: percentil 95 (robusto) + pico de referencia.\n"
            "- **No miden gas**: una pluma de SO₂/gas (transparente en 11 µm) NO "
            "da altura válida y se reporta aparte.\n"
            "- **Sesgo conocido (literatura)**: los retrievals IR de altura "
            "**subestiman sistemáticamente ~0.4 a 0.8 km** (Pavolonis 2020; Saint "
            "2024) porque el IR recibe emisión de toda la capa, no solo del tope; "
            "el Wen-Rose corrige parte de eso. La altura es **fiable en 3 a 12 km**; "
            "fuera de esa banda la confianza baja (avisos automáticos).\n"
            "- **Cuantitativo validado**: el primario sigue siendo el "
            "**VOLCAT/SSEC** de arriba (Pavolonis 2013)."
        )


def sector_y_encuadre_zona(zona: str) -> tuple[str, str, dict]:
    """(sector, instrumento, encuadre) de una zona, igual que en Modo Guardia.

    `Chile_South_2_km` parte en -40,3°, así que no contiene Villarrica ni Llaima:
    la zona Sur tiene que leerse del sector central y recortarse a su franja.
    """
    from src.fetch.volcat_api import ZONE_TO_SECTOR_4
    from dashboard.views.zonas_fullscreen import VOLCAT_VIEW_4

    sector, instr = ZONE_TO_SECTOR_4[zona]
    return sector, instr, VOLCAT_VIEW_4[zona]


# ── Loop VOLCAT (GIF / MP4 / animacion en pantalla) ──────────────────────
#
# FICHA SDA (Nivel 1): visualizacion, no decide nada. Ver la cabecera de
# dashboard/volcat_loop.py y src/fetch/volcat_api.py::volcat_ventana.
#
# Ventanas de 2 h a 16 dias. SSEC guarda ~30 dias (4000+ cuadros por sector)
# y cada cuadro es una descarga de ~0,4 MB (Chile_Central_2_km: 0,37 MB de
# promedio, medido 16-11-2026). Hasta 12 h van todos los cuadros (cada
# 10 min). Para ventanas de dias (pedido 16-11-2026: ver la evolucion de
# Nevados de Chillan) se toma un cuadro real por paso: 10 dias a uno por hora
# son 240 cuadros, ~90 MB, en vez de 1440. 16 dias (384 cuadros, ~150 MB)
# alcanza para un mes en curso hasta su dia 16 (pedido para Chillan,
# 16-11-2026); SSEC guarda ~30 dias, asi que no hay ventana mas larga util.
# El paso queda escrito en pantalla y en el nombre del archivo, y un salto
# mayor que el paso se avisa igual.
LOOP_HORAS = (2, 3, 6, 12, 24, 72, 240, 384)
LOOP_PASO_MIN = {2: 10, 3: 10, 6: 10, 12: 10, 24: 30, 72: 60, 240: 60,
                 384: 60}
_MB_POR_CUADRO = 0.4
LOOP_FPS = (1, 2, 3, 5)
# Descargas en paralelo contra SSEC: suficiente para que 72 cuadros no tarden
# minutos, sin martillar un servidor universitario que nos da el dato gratis.
_LOOP_HILOS = 6


def _n_cuadros(horas: int) -> int:
    return int(horas * 60 / LOOP_PASO_MIN[horas])


def _rotulo_ventana(horas: int) -> str:
    """'2 h (12 cuadros)', '10 días (240 cuadros, 1 por hora)'."""
    n = _n_cuadros(horas)
    paso = LOOP_PASO_MIN[horas]
    if horas < 24:
        return f"{horas} h ({n} cuadros)"
    dias = f"{horas // 24} día" + ("s" if horas >= 48 else "")
    cada = "1 por hora" if paso == 60 else f"1 cada {paso} min"
    return f"{dias} ({n} cuadros, {cada})"


@st.cache_data(ttl=TTL_VOLCAT, show_spinner=False)
def _volcat_ventana_cached(sector: str, instr: str, product: str,
                           horas: int, paso_min: int = 10) -> dict:
    """Lista de cuadros de la ventana (cache 5 min, igual que el ultimo
    cuadro). El JSON de SSEC trae ~30 dias y pesa ~1 MB: no se pide en cada
    rerun. Los cuadros en si se cachean por URL en `_volcat_map_only`."""
    from src.fetch.volcat_api import volcat_ventana
    return volcat_ventana(sector, instr, product, horas=horas,
                          paso_min=paso_min)


def _armar_loop_volcat(enc: dict, ventana: dict, product_label: str,
                       sector_txt: str, fps: int, progreso=None) -> dict:
    """Baja, recorta y anota cada cuadro de la ventana; arma GIF y MP4.

    `enc` es un encuadre de `dashboard.volcat_loop` (`encuadre_volcan` o
    `encuadre_zona`): trae la vista, el centro, el titulo y el tipo de barra.

    Un cuadro listado por SSEC que no se pudo bajar queda en `fallidos` y NO
    entra al loop; el cuadro siguiente lleva el aviso del salto. Igual que
    los faltantes de la lista: se muestran, no se rellenan.
    """
    import io as _io
    from concurrent.futures import ThreadPoolExecutor

    from PIL import Image

    from dashboard.volcat_loop import (aviso_salto, armar_gif, armar_mp4,
                                       colores_de_escala, componer_cuadro,
                                       recortar_encuadre)

    frames = ventana["frames"]
    view = enc["view"]

    # Barra de color de la escala del producto: la misma paleta en todos los
    # cuadros, se toma del ultimo (ya cacheado por el panel de arriba).
    barra = None
    _bt, ht = _volcat_colorbar_split_vertical(frames[-1]["image_url"])
    if ht:
        barra = Image.open(_io.BytesIO(ht)).convert("RGB")

    def _bajar(m):
        return _volcat_map_only(m["image_url"], m.get("latlon_url"),
                                m.get("coords") or {})

    # Con ventanas de dias la descarga es lo largo (240 cuadros): el
    # progreso la cuenta, no solo la composicion.
    from concurrent.futures import as_completed
    geos = [None] * len(frames)
    with ThreadPoolExecutor(max_workers=_LOOP_HILOS) as ex:
        futs = {ex.submit(_bajar, m): i for i, m in enumerate(frames)}
        for n, fut in enumerate(as_completed(futs), start=1):
            geos[futs[fut]] = fut.result()
            if progreso is not None:
                progreso.progress(n / len(frames) * 0.8,
                                  text=f"Bajando cuadro {n} de {len(frames)} "
                                       f"de SSEC")
    # Un salto se mide contra el paso del loop: con un cuadro por hora, una
    # hora entre cuadros es lo normal y no se avisa.
    paso_min = ventana.get("paso_min", 10)

    cuadros, fallidos, usados, prev_dt = [], [], [], None
    titulo = f"{enc['titulo']} · {product_label}"
    for i, (m, geo) in enumerate(zip(frames, geos)):
        if progreso is not None:
            progreso.progress(0.8 + 0.2 * (i + 1) / len(frames),
                              text=f"Componiendo cuadro {i + 1} de {len(frames)}")
        mapa = (recortar_encuadre(geo["png"], geo["bounds"], view)
                if geo and geo.get("png") else None)
        if mapa is None:
            fallidos.append(m["dt"])
            continue
        img, _g = componer_cuadro(mapa, view, enc["centro"], m["dt"],
                                  titulo, sector_txt, barra_color=barra,
                                  aviso=aviso_salto(prev_dt, m["dt"],
                                                    cadencia_min=paso_min),
                                  alto_mapa=enc["alto"], barra=enc["barra"])
        cuadros.append(img)
        usados.append({k: m.get(k) for k in
                       ("dt", "image_url", "latlon_url", "coords")})
        prev_dt = m["dt"]

    # `usados`: los cuadros que SI entraron al loop, para poder medir sobre
    # cualquiera de ellos con la regla (seccion de abajo del GIF).
    return {"n": len(cuadros), "fallidos": fallidos, "usados": usados,
            # Los colores de la escala van exactos al GIF (256 colores): asi
            # el pixel de la pluma coincide con su color en la barra.
            "gif": armar_gif(cuadros, ms_por_cuadro=int(1000 / fps),
                             colores_fijos=(colores_de_escala(barra)
                                            if barra is not None else None)),
            "mp4": armar_mp4(cuadros, fps=fps)}


def _figura_medicion(enc: dict, geo: dict, legend_pair: tuple, dt,
                     height: int):
    """Un cuadro del loop como mapa Plotly, para medir sobre el.

    Volcan: se pasa a km del crater (`regla.figura_en_km`) con barra de
    escala y la 📏 Regla prendida, igual que la grilla del volcan: arrastrar
    traza una linea rotulada con su largo en km (error < 1,5 % hasta 3 grados).
    Zona: queda en grados con barra N-S y SIN regla, como las vistas Nacional
    y Zona: en grados un km horizontal no mide lo mismo arriba que abajo.

    `legend_pair` como en `_volcat_zone_fig`; aca se pasa solo la escala del
    producto (derecha): la de BT [K] taparia la barra de escala a la izquierda.
    """
    from dashboard.views.zonas_fullscreen import _volcat_zone_fig
    from dashboard.volcat_loop import rotulo_hora

    # Misma hora que el GIF: rotulo_hora, con fecha y "hora de Chile (UTC-3)".
    fig = _volcat_zone_fig(geo["png"], geo["bounds"], enc["view"],
                           enc["titulo"], rotulo_hora(dt), height,
                           legend_pair=legend_pair)
    if enc["barra"] == "ew":
        from dashboard.regla import (activar_regla, agregar_barra_escala,
                                     figura_en_km)
        lat0, lon0 = enc["centro"]
        figura_en_km(fig, lat0, lon0)
        agregar_barra_escala(fig, fig.layout.xaxis.range,
                             fig.layout.yaxis.range)
        radio = (enc["view"]["lat_max"] - enc["view"]["lat_min"]) / 2
        activar_regla(fig, decimales=1 if radio < 1.0 else 0)
    else:
        from dashboard.regla import agregar_barra_ns
        agregar_barra_ns(fig, enc["view"])
    return fig


def _render_volcat_loop(enc: dict, sector: str, instr: str, product: str,
                        product_label: str, key_suffix: str) -> None:
    """Seccion '🎞 Loop VOLCAT': genera a pedido y muestra el loop animado
    (el mismo GIF que se descarga, asi lo que se ve es lo que se archiva).

    Honestidades que la seccion muestra antes del loop: que sector usa, que
    un cuadro sin dibujo es normal, la edad del ultimo cuadro publicado, si
    SSEC no respondio, y que cuadros faltan o no se pudieron bajar.

    `enc`: `encuadre_volcan` (barra horizontal en km del crater) o
    `encuadre_zona` (barra N-S, porque en 5 a 13 grados de latitud un km
    horizontal no vale lo mismo arriba que abajo).
    """
    from datetime import datetime, timezone

    from dashboard.map_helpers import alerta_edad, render_compact_legend
    from dashboard.views.modo_guardia_volcan import etiqueta_sector_volcat
    from dashboard.volcat_loop import rotulo_hora

    st.markdown("#### 🎞 Loop VOLCAT")
    render_compact_legend("volcat", symbols=("volcano",))
    sector_txt = etiqueta_sector_volcat(sector)
    st.caption(
        f"Sector **{sector_txt}** · sin dibujo = VOLCAT no marcó nada: "
        "no es una falla y no descarta ceniza · cada cuadro lleva hora UTC y de Chile, barra de "
        f"escala en km{' (vertical, N-S)' if enc['barra'] == 'ns' else ''} "
        "y la escala de color del producto. Los cuadros que SSEC "
        "no publicó **no se rellenan**: el siguiente avisa el salto.")

    c1, c2, c3 = st.columns([1.4, 1.2, 1])
    with c1:
        horas = st.select_slider(
            "Ventana del loop", options=list(LOOP_HORAS), value=2,
            format_func=_rotulo_ventana,
            key=f"volcat_loop_horas_{key_suffix}",
            help="Hacia atrás desde el último cuadro publicado por SSEC (no "
                 "desde ahora: SSEC publica con 30 a 50 min de atraso). Hasta "
                 "12 h entran todos los cuadros (cada 10 min); en ventanas de "
                 "días, uno cada 30 o 60 min. SSEC guarda unos 30 días.")
    paso_min = LOOP_PASO_MIN[horas]
    with c2:
        fps = st.select_slider(
            "Velocidad", options=list(LOOP_FPS), value=3,
            format_func=lambda f: f"{f} cuadros/s",
            key=f"volcat_loop_fps_{key_suffix}")
    with c3:
        st.markdown("<div style='height:1.7rem'></div>", unsafe_allow_html=True)
        generar = st.button("Generar loop", type="primary", width='stretch',
                            key=f"volcat_loop_btn_{key_suffix}")

    # `archivo` ya distingue volcan y radio, o zona.
    clave = (enc["archivo"], sector, instr, product, horas, paso_min, fps)
    estado_key = f"volcat_loop_res_{key_suffix}"
    if generar:
        with st.spinner(f"Consultando la lista de cuadros de SSEC ({sector})..."):
            ventana = _volcat_ventana_cached(sector, instr, product, horas,
                                             paso_min)
        res = {"clave": clave, "ventana": ventana}
        if ventana["ok"] and ventana["frames"]:
            barra = st.progress(0.0, text="Bajando cuadros de SSEC...")
            res.update(_armar_loop_volcat(enc, ventana, product_label,
                                          sector_txt, fps, progreso=barra))
            barra.empty()
        st.session_state[estado_key] = res

    res = st.session_state.get(estado_key)
    # El resultado guardado vale solo para la seleccion que lo genero: con
    # otro volcan, zona, radio o ventana se descargaria el loop equivocado.
    if not res or res["clave"] != clave:
        n_cuadros = _n_cuadros(horas)
        st.info(f"Elige la ventana y presiona **Generar loop**. Baja hasta "
                f"{n_cuadros} cuadros de SSEC "
                f"(~{str(_MB_POR_CUADRO).replace('.', ',')} MB c/u, "
                f"~{n_cuadros * _MB_POR_CUADRO:.0f} MB) la primera vez; los "
                "cuadros quedan en caché 2 h.")
        return

    ventana = res["ventana"]
    if not ventana["ok"]:
        st.error(f"⚠ {ventana['error']}. No hay loop: sin la lista de cuadros "
                 "no se puede saber qué publicó VOLCAT. Esto es una falla del "
                 "dato, no ausencia de ceniza.")
        return
    if not ventana["frames"]:
        st.warning(f"⚠ {ventana['error'] or 'SSEC no devolvió cuadros'}.")
        return

    edad = int((datetime.now(timezone.utc) - ventana["fin"]).total_seconds() / 60)
    st.caption(f"Del {rotulo_hora(ventana['inicio'])} al "
               f"{rotulo_hora(ventana['fin'])} · último cuadro publicado hace "
               f"{edad} min{alerta_edad(edad, 120)}")

    faltantes = ventana["faltantes"]
    fallidos = res.get("fallidos", [])
    if faltantes or fallidos:
        # En ventanas de dias la hora sola no dice que dia falto.
        fmt = "%d-%m %H:%M" if horas > 24 else "%H:%M"

        def _lista(dts):
            txt = ", ".join(d.strftime(fmt) for d in dts[:12])
            return txt + (f" y {len(dts) - 12} más" if len(dts) > 12 else "")
        partes = []
        if faltantes:
            partes.append(f"SSEC no publicó {len(faltantes)} cuadro(s): "
                          f"{_lista(faltantes)} UTC")
        if fallidos:
            partes.append(f"{len(fallidos)} cuadro(s) listados no se pudieron "
                          f"bajar: {_lista(fallidos)} UTC")
        st.warning("⚠ " + " · ".join(partes) + ". El loop salta esos "
                   "minutos (no se rellenan) y el cuadro siguiente lo avisa.")

    if not res.get("n"):
        st.error("⚠ No se pudo bajar ningún cuadro de SSEC. No hay loop.")
        return

    paso_txt = ("todos los cuadros (cada 10 min)" if paso_min <= 10
                else f"un cuadro cada {paso_min} min")
    st.image(res["gif"],
             caption=f"{res['n']} cuadros · {paso_txt} · {fps} cuadros/s · "
                     "el mismo GIF que se descarga")

    base = (f"volcat_loop_{enc['archivo']}_"
            f"{product.lower()}_{ventana['inicio']:%Y%m%dT%H%M}-"
            f"{ventana['fin']:%Y%m%dT%H%MZ}_{horas}h"
            + (f"_cada{paso_min}min" if paso_min > 10 else ""))
    d1, d2 = st.columns(2)
    with d1:
        st.download_button(f"⬇ GIF ({len(res['gif']) / 1e6:.1f} MB)",
                           data=res["gif"], file_name=f"{base}.gif",
                           mime="image/gif", width='stretch',
                           key=f"volcat_loop_gif_{key_suffix}")
    with d2:
        if res.get("mp4"):
            st.download_button(f"⬇ MP4 ({len(res['mp4']) / 1e6:.1f} MB)",
                               data=res["mp4"], file_name=f"{base}.mp4",
                               mime="video/mp4", width='stretch',
                               key=f"volcat_loop_mp4_{key_suffix}")
        else:
            st.caption("MP4 no disponible (falta imageio-ffmpeg en el "
                       "servidor); el GIF sí.")

    # ── Medir sobre un cuadro: el GIF es una imagen y no se puede medir. ──
    usados = res.get("usados") or []
    if not usados:
        return
    with st.expander("📏 Medir sobre un cuadro del loop", expanded=False):
        etiquetas = [rotulo_hora(u["dt"]) for u in usados]
        k = st.select_slider("Cuadro", options=list(range(len(usados))),
                             value=len(usados) - 1,
                             format_func=lambda i: etiquetas[i],
                             key=f"volcat_loop_medir_idx_{key_suffix}")
        u = usados[k]
        # Mismo cache por URL que uso el loop: no se vuelve a bajar.
        geo = _volcat_map_only(u["image_url"], u.get("latlon_url"),
                               u.get("coords") or {})
        if not (geo and geo.get("png")):
            st.warning("⚠ SSEC no entregó ese cuadro ahora; prueba de nuevo "
                       "o elige otro.")
            return
        _bt, ht = _volcat_colorbar_split_vertical(u["image_url"])
        regla = enc["barra"] == "ew"
        from dashboard.views.modo_guardia_volcan import _config_plotly
        st.plotly_chart(_figura_medicion(enc, geo, (b"", ht), u["dt"], 560),
                        width='stretch', config=_config_plotly(regla),
                        key=f"volcat_loop_medir_{key_suffix}_{k}")
        if regla:
            st.caption("Arrastra sobre el mapa, por ejemplo del cráter al "
                       "frente de la pluma: la línea muestra su largo en km. "
                       "Para borrarla, tócala y usa la goma. Ojo con el "
                       "paralaje: una pluma alta aparece corrida hacia el sur "
                       "entre 0,4 km (norte) y 1,5 km (austral) por cada km de "
                       "altura.")
        else:
            st.caption("En zona el mapa está en grados: la barra N-S mide en "
                       "vertical. Para medir distancias con la regla, usa "
                       "**Ver por** Volcán.")


def _render_height_section(key_suffix: str = "tab") -> None:
    """Render del bloque Altura/Loading/Probability/Reff.

    Reutilizado en la tab dedicada (cuando se hizo fetch del RGB) y en la
    pantalla inicial (cuando no se hizo fetch — porque la altura no requiere
    descarga pesada).
    """
    # Bajada compacta — solo lo esencial, fuentes en expander al final.
    st.markdown(
        '<div style="font-size:0.78rem; color:#8899aa; margin-bottom:0.2rem;">'
        '<b style="color:#c0ccd8;">VOLCAT</b> · SSEC/CIMSS · Pavolonis 2013 '
        '(optimal estimation 3-canal IR) · cadencia 10 min ABI + refuerzo MODIS/VIIRS'
        '</div>',
        unsafe_allow_html=True,
    )

    # Cheat-sheet con los 4 productos antes del selector — ayuda a elegir.
    st.markdown(_volcat_cheatsheet_html(), unsafe_allow_html=True)

    # ── Modo de seleccion: por VOLCAN puntual o por ZONA regional ──
    # VOLCAT tiene sectores regionales (Chile_North/Central/South_2km) que
    # cubren zonas completas. Antes solo se accedia eligiendo un volcan;
    # ahora ofrecemos el acceso directo por zona tambien.
    from src.fetch.volcat_api import ZONE_TO_SECTOR_4
    modo_sel = st.radio(
        "Ver por", ["Volcán", "Zona"], horizontal=True,
        index=1,  # default = Zona (la zona default es Norte) al abrir la vista
        key=f"volcat_height_modo_{key_suffix}",
        help="Volcán = el sector VOLCAT que cubre al volcán elegido. "
             "Zona = sector regional completo (Norte/Centro/Sur).",
    )

    # TODOS los volcanes monitoreados (RNVV), no solo los con sector dedicado.
    # Los que no tienen sector propio resuelven al regional por zona via
    # resolve_volcat_sector. Antes el filtro `v.name in VOLCANO_TO_SECTOR`
    # dejaba afuera ~la mitad (nombres con/sin tilde no matcheaban + muchos sin
    # mapeo: Tupungatito, San Jose, Antuco, Sollipulli, Osorno...). (jun 2026)
    _cat = [v for v in CATALOG if v.zone != "test"]
    priority_names = [v.name for v in _cat if v.name in PRIORITY_VOLCANOES]
    other_names    = [v.name for v in _cat if v.name not in PRIORITY_VOLCANOES]
    volc_options   = [f"★ {n}" for n in priority_names] + other_names

    cv1, cv2 = st.columns([1.5, 1.5])
    with cv1:
        if modo_sel == "Zona":
            zona_sel = st.selectbox(
                "Zona volcánica", list(ZONE_TO_SECTOR_4), index=0,
                key=f"volcat_height_zona_{key_suffix}",
                help="Sector regional VOLCAT, con el mismo encuadre de las 4 "
                     "zonas de Modo Guardia.",
            )
            volc_name_h = f"Zona {zona_sel}"
        else:
            sel_raw = st.selectbox(
                "Volcán", volc_options, index=0,
                key=f"volcat_height_volcano_{key_suffix}",
                help="★ = volcán prioritario. Sólo Copahue, Calbuco y Planchón-Peteroa tienen sector VOLCAT dedicado",
            )
            volc_name_h = sel_raw.replace("★ ", "")
            # Control de acercamiento: radio del encuadre alrededor del volcan.
            # Default ±1° (~111 km) — bastante cerca; bajable a ±0.5° (~55 km)
            # para maximo detalle. (jun 2026, pedido OVDAS "aun mas zoom")
            zoom_pad = st.select_slider(
                "Acercamiento",
                options=[0.5, 0.75, 1.0, 1.5, 2.0, 3.0], value=1.0,
                format_func=lambda d: f"±{d:g}° (~{int(round(d * 111))} km)",
                key=f"volcat_height_zoom_{key_suffix}",
                help="Radio del encuadre alrededor del volcán. Más cerca = más "
                     "detalle, pero el producto VOLCAT es ~2 km/px en los "
                     "sectores regionales (se pixela al acercar mucho).",
            )
    with cv2:
        # Tooltip ampliado en el selectbox + descripción inline debajo.
        help_text = "\n".join(
            f"• {p['icon']} {p['label_es']}: {p['short']}"
            for p in VOLCAT_PRODUCTS.values()
        )
        prod_h = st.selectbox(
            "Producto VOLCAT",
            list(VOLCAT_PRODUCTS.keys()),
            format_func=lambda k: VOLCAT_PRODUCTS[k]["label_es"],
            index=0, key=f"volcat_height_product_{key_suffix}",
            help=help_text,
        )

    # Descripción visible del producto seleccionado (inline, destacado).
    sel_meta = VOLCAT_PRODUCTS[prod_h]
    st.markdown(
        f'<div style="background:rgba(74,158,255,0.08); '
        f'border-left:3px solid #4a9eff; padding:0.4rem 0.7rem; '
        f'border-radius:0 6px 6px 0; margin:0.3rem 0; '
        f'font-size:0.78rem; line-height:1.45;">'
        f'<span style="color:#4a9eff; font-weight:700;">'
        f'{sel_meta["icon"]} {sel_meta["label_es"]}</span> '
        f'<span style="color:#aabbc8;">· {sel_meta["short"]}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # view_bounds: en modo Volcán encuadramos CERCA del volcán elegido (±_PAD)
    # en vez del sector regional gigante. En modo Zona, el encuadre de la zona.
    view_bounds = None
    if modo_sel == "Zona":
        # Sector regional directo — no pasa por resolve_volcat_sector.
        sector, instr, view_bounds = sector_y_encuadre_zona(zona_sel)
    else:
        v_obj = get_volcano(volc_name_h)
        if v_obj is None:
            st.error(f"No encontré '{volc_name_h}' en el catálogo RNVV.")
            return
        # Sector dedicado si existe (match exacto sin tildes), si no el regional
        # por zona -> TODOS los volcanes resuelven a algo (nunca None).
        sector, instr = resolve_volcat_sector(v_obj)
        _PAD = float(zoom_pad)   # radio del encuadre, elegido en el slider
        view_bounds = {
            "lat_min": v_obj.lat - _PAD, "lat_max": v_obj.lat + _PAD,
            "lon_min": v_obj.lon - _PAD, "lon_max": v_obj.lon + _PAD,
        }
    with st.spinner(
        f"Consultando VOLCAT para {volc_name_h} (sector {sector}, {prod_h})..."
    ):
        meta = _volcat_latest_cached(sector, instr, prod_h)

    if meta is None:
        st.warning(
            f"VOLCAT no devolvió frames recientes para sector "
            f"**{sector}** producto **{prod_h}** instr **{instr}**. "
            "Posibles causas: scan ABI atrasado, sector con cobertura "
            "intermitente, o el producto solo está disponible cuando "
            "VOLCAT detecta una pluma activa (Ash_Loading/Reff suelen "
            "ser nulos sin erupción). Prueba Ash_Probability como "
            "indicador siempre disponible."
        )
        return

    ts_h = _parse_volcat_dt(meta.get("datetime"))
    kh1, kh2, kh3 = st.columns(3)
    with kh1:
        kpi_card(volc_name_h, "Zona" if modo_sel == "Zona" else "Volcán")
    with kh2:
        kpi_card(sector.replace("_", " "), "Sector VOLCAT")
    with kh3:
        short_ts = meta.get("datetime", "s/d").split("_")[-1].replace("-", ":")
        from datetime import datetime, timezone
        from dashboard.map_helpers import alerta_edad
        _dt_scan = _volcat_dt_obj(meta.get("datetime"))
        _edad = (int((datetime.now(timezone.utc) - _dt_scan).total_seconds() / 60)
                 if _dt_scan else None)
        # 120 min: SSEC publica con 30 a 50 min de latencia normal.
        kpi_card(short_ts[:5] + " UTC" if len(short_ts) >= 5 else "s/d",
                 (f"Hora del scan · hace {_edad} min{alerta_edad(_edad, 120)}"
                  if _edad is not None else "Hora del scan"))

    def _render_map_block():
        # Georef + NUESTROS volcanes monitoreados (RNVV) + frontera, igual que
        # las vistas RGB / zonas. `_volcat_map_only` recorta el mapa (saca
        # titulo y colorbar quemados de SSEC) y da los lat/lon bounds. Si falla
        # (sin coords o sin grid latlon detectable) -> fallback a imagen plana.
        img_bytes = _volcat_image_bytes(meta["image_url"])
        try:
            geo = _volcat_map_only(meta["image_url"], meta.get("latlon_url"),
                                   meta.get("coords") or {})
        except Exception:
            logger.warning("VOLCAT georef fallo, uso imagen plana", exc_info=True)
            geo = None
        if geo and geo.get("png"):
            st.plotly_chart(
                _fig_volcat_height_geo(geo["png"], geo["bounds"],
                                       f"{sel_meta['label_es']} · {ts_h}",
                                       view_bounds=view_bounds),
                width='stretch',
                config={"displayModeBar": False, "responsive": True},
                key=f"volcat_height_geo_{sector}_{prod_h}_{key_suffix}",
            )
            st.caption("▲ cyan = volcanes monitoreados (RNVV) · línea = "
                       "frontera Chile-Argentina · producto VOLCAT "
                       "georreferenciado sobre el sector.")
        elif img_bytes:
            st.image(img_bytes, caption=f"{sel_meta['label_es']} · {ts_h}",
                     width='stretch')
        if img_bytes:
            st.download_button(
                f"⬇ Descargar PNG VOLCAT ({len(img_bytes)//1024} KB)",
                data=img_bytes,
                file_name=(
                    f"volcat_{prod_h.lower()}_{sector.lower()}_"
                    f"{(meta.get('datetime') or 'latest').replace(':', '-')}.png"
                ),
                mime="image/png",
                key=f"dl_volcat_height_{prod_h}_{sector}_{key_suffix}",
                width='stretch',
            )
        elif not (geo and geo.get("png")):
            st.error("No se pudo descargar la imagen.")
            st.caption(f"URL: {meta.get('image_url', '?')}")

    # Colorbar VERTICAL dividido en dos, FLANQUEANDO el mapa (BT [K] a la izq,
    # escala del producto a la der) como el Modo Sala -> mucho mas grande y
    # legible que la tira horizontal chica. (jun 2026, pedido OVDAS "color bar
    # vertical y dividida en dos"). Fallback a la tira horizontal si el split
    # no esta disponible para este producto.
    bt_leg, ht_leg = _volcat_colorbar_split_vertical(meta["image_url"])
    if bt_leg and ht_leg:
        col_bt, col_im, col_ht = st.columns([0.62, 6, 0.72],
                                            vertical_alignment="center")
        with col_bt:
            st.image(bt_leg, width='stretch')   # 10.3 µm BT [K]
        with col_im:
            _render_map_block()
        with col_ht:
            st.image(ht_leg, width='stretch')   # escala del producto (km/% /…)
    else:
        col_im, col_lg = st.columns([4, 1.4])
        with col_im:
            _render_map_block()
        with col_lg:
            st.markdown("<b style='font-size:0.78rem; color:#8899aa;'>"
                        "Colorbar</b>", unsafe_allow_html=True)
            leg_bytes = _volcat_colorbar_strip(meta["image_url"])
            if leg_bytes:
                st.image(leg_bytes, width='stretch')
            else:
                st.caption("(sin leyenda)")

    # ── Loop VOLCAT: como evoluciona la pluma en las ultimas horas. Va justo
    # debajo del ultimo cuadro porque usa la MISMA seleccion (volcan o zona,
    # sector, producto, acercamiento); en la vista Loops habria que volver a
    # elegir todo y esa vista esta armada sobre la cache de RAMMB, no sobre
    # SSEC. En modo Zona el encuadre es el mismo de Modo Guardia. ──
    st.markdown("---")
    from dashboard.volcat_loop import encuadre_volcan, encuadre_zona
    enc = (encuadre_volcan(v_obj, float(zoom_pad)) if modo_sel == "Volcán"
           else encuadre_zona(zona_sel, view_bounds))
    _render_volcat_loop(enc, sector, instr, prod_h, sel_meta["label_es"],
                        key_suffix)

    # ── Altura propia INDICATIVA (ACHA NOAA ∩ ceniza). Solo en modo Volcán
    # (es el tope de UN volcán, necesita lat/lon puntual). Va DEBAJO del VOLCAT
    # primario, claramente diferenciada. ──
    if modo_sel == "Volcán":
        st.markdown("---")
        _render_acha_indicative_section(v_obj, float(zoom_pad), key_suffix)

    # Panel interpretativo: usa el campo "long" de cada producto.
    with st.expander(
        f"Cómo leer {sel_meta['label_es']} (detalle técnico)", expanded=False,
    ):
        st.markdown(sel_meta["long"])

    st.markdown(
        f'<div style="font-size:0.72rem; color:#445566; margin-top:0.7rem;">'
        f'Ver en el portal SSEC: '
        f'<a href="https://volcano.ssec.wisc.edu/imagery/view/'
        f'#sector:{sector}::instr:{instr}::sat:all'
        f'::image_type:{prod_h}::endtime:latest::daterange:2880" '
        f'target="_blank" style="color:#667788;">abrir en VOLCAT viewer →</a>'
        f'</div>',
        unsafe_allow_html=True,
    )


def _parse_timestamp(ts_str):
    """Convertir timestamp SSEC (YYYYMMDD.HHMMSS) a legible con hora local."""
    if not ts_str:
        return "s/d"
    try:
        from datetime import datetime, timezone
        date_part = ts_str.split(".")[0]
        time_part = ts_str.split(".")[1] if "." in ts_str else "000000"
        dt = datetime(
            int(date_part[:4]), int(date_part[4:6]), int(date_part[6:8]),
            int(time_part[:2]), int(time_part[2:4]),
            tzinfo=timezone.utc,
        )
        return fmt_both_long(dt)
    except Exception:
        return ts_str


def _ssec_png_download(img_rgba, filename: str, button_label: str, key: str):
    """Boton de descarga para imagen SSEC (RGBA -> PNG con alpha aplicado)."""
    if img_rgba is None:
        return
    import io as _io
    from PIL import Image as _PIL
    rgb = img_rgba[:, :, :3].copy()
    alpha = img_rgba[:, :, 3:4].astype(np.float32) / 255.0
    rgb = (rgb.astype(np.float32) * alpha).astype(np.uint8)
    buf = _io.BytesIO()
    _PIL.fromarray(rgb).save(buf, format="PNG", optimize=True)
    png = buf.getvalue()
    size_kb = len(png) / 1024
    size_str = f"{size_kb/1024:.1f} MB" if size_kb >= 1024 else f"{size_kb:.0f} KB"
    st.download_button(
        f"⬇ {button_label} ({size_str})",
        data=png, file_name=filename, mime="image/png",
        key=key, width='stretch',
    )


def _render_vaa_block():
    """Avisos VAA (Volcanic Ash Advisories) globales — GeoJSON liviano."""
    vaa = _fetch_vaa_cached()
    feats = vaa.get("features", []) if vaa else []
    if feats:
        st.markdown(
            f'<div class="status-banner warn">'
            f'<b>&#9888; {len(feats)} Volcanic Ash Advisory(ies) activos globalmente</b>'
            f'</div>',
            unsafe_allow_html=True,
        )
        for feat in feats:
            props = feat.get("properties", {})
            name = props.get("name", props.get("title", "Sin nombre"))
            desc = props.get("description", "")
            st.markdown(
                f'<div class="volcano-card"><h3>{name}</h3>'
                f'<div class="detail">{desc}</div></div>',
                unsafe_allow_html=True,
            )
    else:
        from dashboard.map_helpers import mensaje_vaa
        info_panel(mensaje_vaa(vaa))


def _render_ssec_rgb_block():
    """Ash/SO2 RGB de SSEC (RealEarth) — REDUNDANTE con Modo Guardia.

    Se renderiza colapsado como respaldo. La descarga es pesada (Full Disk),
    por eso detras de un boton explicito.
    """
    st.caption(
        "Estos Ash/SO2 RGB vienen de **SSEC RealEarth** y son equivalentes a "
        "los de **Modo Guardia** (que usan RAMMB/CIRA): misma idea, otro "
        "proveedor. Utiles solo como respaldo si RAMMB no responde."
    )
    c1, c2 = st.columns([1.5, 1])
    with c1:
        zone_key = st.selectbox("Region", list(ZONE_OPTIONS.keys()), index=0,
                                key="volcat_zone")
    with c2:
        st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)
        fetch = st.button("Obtener imagenes SSEC", type="primary", width='stretch')
    bounds = ZONE_OPTIONS[zone_key]

    if not fetch:
        ash_ts = get_latest_time("ash_rgb")
        so2_ts = get_latest_time("so2_rgb")
        st.markdown(
            f'<div class="legend-container">'
            f'<div class="legend-title">Ultima imagen disponible</div>'
            f'<div style="font-size:0.82rem; color:#99aabb; line-height:2;">'
            f'<b>Ash RGB:</b> {_parse_timestamp(ash_ts)}<br>'
            f'<b>SO2 RGB:</b> {_parse_timestamp(so2_ts)}'
            f'</div></div>',
            unsafe_allow_html=True,
        )
        st.info("Aprieta **Obtener imágenes SSEC** para descargar los RGB Full Disk (~10s).")
        return

    with st.spinner("Descargando productos SSEC (Ash RGB + SO2 RGB)..."):
        ash_ts = _get_latest_time_cached("ash_rgb")
        so2_ts = _get_latest_time_cached("so2_rgb")
        ash_img = _fetch_image_cached("ash_rgb", bounds, ash_ts)
        so2_img = _fetch_image_cached("so2_rgb", bounds, so2_ts)

    products_ok = sum(1 for x in [ash_img, so2_img] if x is not None)
    ts_display = _parse_timestamp(ash_ts)
    st.markdown(
        f'<div class="status-banner ok">'
        f'<b>&#10003; {products_ok}/2 productos descargados</b>'
        f'<span style="color:#556677; font-size:0.78rem;">{ts_display}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    tab1, tab2 = st.tabs(["Ash RGB (SSEC)", "SO2 RGB (SSEC)"])
    with tab1:
        col_img, col_leg = st.columns([5, 1.2])
        with col_img:
            if ash_img is not None:
                fig = _fig_ssec_image(
                    ash_img, bounds,
                    f"Ash RGB · SSEC/CIMSS GOES-19 ({ts_display})", CATALOG,
                )
                st.plotly_chart(fig, width='stretch')
                _ssec_png_download(
                    ash_img, filename=f"volcat_ssec_ash_rgb_{ash_ts or 'latest'}.png",
                    button_label="Descargar Ash RGB SSEC (PNG)", key="dl_volcat_ash",
                )
            else:
                st.error("No se pudo descargar la imagen Ash RGB de SSEC")
        with col_leg:
            ash_legend()
    with tab2:
        col_img2, col_leg2 = st.columns([5, 1.2])
        with col_img2:
            if so2_img is not None:
                fig = _fig_ssec_image(
                    so2_img, bounds,
                    f"SO2 RGB · SSEC/CIMSS GOES-19 ({_parse_timestamp(so2_ts)})", CATALOG,
                )
                st.plotly_chart(fig, width='stretch')
                _ssec_png_download(
                    so2_img, filename=f"volcat_ssec_so2_rgb_{so2_ts or 'latest'}.png",
                    button_label="Descargar SO2 RGB SSEC (PNG)", key="dl_volcat_so2",
                )
            else:
                st.error("No se pudo descargar la imagen SO2 RGB de SSEC")
        with col_leg2:
            ash_so2_legend()


def render():
    from dashboard.manuals import render_manual
    render_manual("volcat")
    header(
        "VOLCAT: altura de pluma (SSEC/CIMSS)",
        "Caracterizacion cuantitativa de pluma via algoritmo Pavolonis 2013 &middot; GOES-19",
    )

    refresh_info_badge(context="volcat")

    # ── PROTAGONISTA: altura de pluma VOLCAT. Es lo UNICO exclusivo de
    # esta pagina (altura km / carga g/m² / probabilidad / radio µm que
    # ningun otro modulo calcula). Va ARRIBA, disponible siempre, sin
    # botones pesados. (reordenado mayo 2026 — antes estaba al final y lo
    # primero era el boton de RGB redundantes). ──
    _render_height_section(key_suffix="main")

    # ── Complemento opcional y colapsado: Ash/SO2 RGB de SSEC (redundantes
    # con Modo Guardia, otro proveedor) + Avisos VAA de aviacion. ──
    st.markdown("---")
    with st.expander(
        "🛰 Ash / SO2 RGB de SSEC + Avisos VAA (respaldo opcional)",
        expanded=False,
    ):
        _render_ssec_rgb_block()
        st.markdown("---")
        st.markdown("**Avisos de ceniza volcánica (VAA), global**")
        _render_vaa_block()
