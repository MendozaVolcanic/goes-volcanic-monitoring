"""Helpers compartidos para mapas Plotly del dashboard.

Centraliza overlays comunes (frontera Chile, anillos de distancia, etc.)
que cualquier vista puede invocar sin duplicar codigo.

NOTA: las coordenadas de Chile estan inline aca (no importadas de
src.borders) para evitar problemas de import en Streamlit Cloud
(cache stale entre deploys). El modulo src.borders sigue existiendo
por si otro proyecto del ecosistema lo necesita.
"""

import base64
import io

import numpy as np
import plotly.graph_objects as go

from dashboard import colores_rgb


# ── Lazy load de geometria Chile ─────────────────────────────────────
# _COAST y _BORDER son arrays grandes (~4500 puntos c/u) que estaban
# inline antes — eso hacia map_helpers.py de 110KB y causaba race
# conditions de Streamlit Cloud hot-reload (KeyError 'dashboard.*' al
# importar mientras Streamlit detecta cambio). Ahora viven en JSON.
import json as _json
from pathlib import Path as _Path
_GEO_CACHE: dict | None = None


def _load_geo() -> dict:
    """Cargar chile_geometry.json una vez. Cache en module-level.

    DEFENSIVO: si falla por CUALQUIER razon (archivo missing, JSON corrupto,
    permisos, OOM, lo que sea), devolver dict vacio. La app sigue cargando
    SIN frontera de Chile pero NO crashea. Mejor app degradada que 'Oh no'.
    """
    import logging
    global _GEO_CACHE
    if _GEO_CACHE is None:
        try:
            path = _Path(__file__).parent / "chile_geometry.json"
            with open(path, encoding="utf-8") as f:
                data = _json.load(f)
            coast = [tuple(p) if p[0] is not None else (None, None) for p in data["coast"]]
            border = [tuple(p) for p in data["border"]]
            _GEO_CACHE = {"coast": coast, "border": border}
        except Exception as e:
            logging.exception("Error cargando chile_geometry.json: %s", e)
            _GEO_CACHE = {"coast": [], "border": []}
    return _GEO_CACHE


def _COAST_lazy():
    return _load_geo()["coast"]


def _BORDER_lazy():
    return _load_geo()["border"]




def array_to_data_url(arr: "np.ndarray") -> str:
    """Convertir array numpy uint8 (H, W, 3) a data URL PNG para layout_image.

    Uso tipico en plotly: `fig.add_layout_image(source=array_to_data_url(rgb), ...)`.

    Centraliza la receta que estaba copiada en 8 vistas (modo_guardia,
    modo_guardia_volcan, mosaico_chile, comparador, zonas_fullscreen,
    modo_evento, replay_reciente, backfill_viewer).
    """
    from PIL import Image
    img = Image.fromarray(arr.astype(np.uint8))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def hotspot_distance_km(lat1: float, lon1: float,
                        lat2: float, lon2: float) -> float:
    """Distancia plana km entre dos puntos cercanos (small-angle approximation).

    Usa cos(lat) para corregir la separacion de meridianos. Valido para
    distancias < ~500 km. Centraliza calculo duplicado en modo_guardia,
    modo_evento y heatmap_actividad.
    """
    dlat = (lat2 - lat1) * 111.0
    dlon = (lon2 - lon1) * 111.0 * float(np.cos(np.radians(lat1)))
    return float(np.hypot(dlat, dlon))


# Distancia maxima (km) para considerar un foco de calor RELEVANTE para el
# monitoreo volcanico. Focos mas lejos (incendios forestales, industria,
# quemas agricolas) NO son relevantes y solo ensucian el mapa. 30 km da margen
# para el error de geolocalizacion del FDCF (~2 km) + cráteres satelite.
HOTSPOT_NEAR_KM = 30.0


def filter_hotspots_near_volcanoes(hotspots, max_km: float = HOTSPOT_NEAR_KM):
    """Quedarse SOLO con los focos a <= max_km de ALGUN volcan del CATALOG.

    Los focos FDCF lejos de cualquier volcan (incendios, industria) no aportan
    al monitoreo volcanico — el usuario pidio no mostrarlos. (jun 2026 OVDAS)
    """
    if not hotspots:
        return hotspots
    from src.volcanos import CATALOG
    vs = [(v.lat, v.lon) for v in CATALOG if v.zone != "test"]
    cerca = [h for h in hotspots
             if any(hotspot_distance_km(h.lat, h.lon, vlat, vlon) <= max_km
                    for vlat, vlon in vs)]
    # Filtrar no puede perder lo que la lista sabe del scan (qué cráteres se
    # vieron): sin eso el cero que queda se leería como calma.
    if hasattr(hotspots, "con"):
        return hotspots.con(cerca, radio_km=max_km,
                            n_lejos=len(hotspots) - len(cerca))
    return cerca


def _campo(h, nombre, defecto=None):
    return (h.get(nombre, defecto) if isinstance(h, dict)
            else getattr(h, nombre, defecto))


def texto_frp(h) -> str:
    """"FRP 12.3 MW", o "FRP no informada": NOAA detecta fuego sin publicar
    potencia en varias categorías, y ahí un "0.0 MW" sería un dato inventado."""
    if not _campo(h, "frp_informada", True):
        return "FRP no informada"
    return f"FRP {_campo(h, 'frp_mw', 0.0):.1f} MW"


def texto_temp(h) -> str:
    """"330 K", o "T no informada" (mismo motivo que `texto_frp`)."""
    t = _campo(h, "temp_k", 0.0)
    return f"{t:.0f} K" if t > 0 else "T no informada"


def nearest_hotspot(hotspots, lat: float, lon: float):
    """Hotspot mas cercano a (lat, lon) + distancia km. (None, inf) si lista vacia.

    `hotspots` debe ser iterable de objetos con atributos .lat y .lon.
    """
    if not hotspots:
        return None, float("inf")
    best, best_d = None, float("inf")
    for h in hotspots:
        d = hotspot_distance_km(lat, lon, h.lat, h.lon)
        if d < best_d:
            best, best_d = h, d
    return best, best_d


def render_top_navigation_button(label: str, query_string: str,
                                  key: str | None = None,
                                  height: int = 50, full_width: bool = False,
                                  bg: str = "#ff4b4b") -> None:
    """Boton de navegacion interna: setea query_params + rerun.

    HISTORIA de 5 intentos fallidos para "navegar el top frame":
    1. `st.button + st.rerun` — pareciamos pensar que NO funcionaba.
    2. `<a target="_top">` href relativo — resolvia contra iframe URL.
    3. `<button onclick>` en st.markdown — Streamlit sanitiza on*.
    4. `components.html` con onclick top.location — write bloqueado.
    5. `components.html` con anchor + target=_top — sandbox bloquea
       `allow-top-navigation`. Error explicito en console:
       "frame attempting navigation of the top-level window is sandboxed,
        but the flag of 'allow-top-navigation' is not set".

    APRENDIZAJE: el iframe sandbox de Streamlit Cloud NUNCA permite navegar
    el top frame. NINGUN truco JS/HTML funciona. NO insistir.

    SOLUCION DEFINITIVA (intento 6 = vuelta a 1): NO intentar navegar el
    top. Solo setear st.query_params + st.rerun. La URL del browser
    principal NO cambia, pero:
    - app.py lee st.query_params y aplica CSS fullscreen
    - modo_guardia.py lee tv_mode y entra al branch TV
    - El user VE el TV mode aunque la URL del browser sea la misma

    Es la unica forma 100% confiable en Streamlit Cloud.

    Args:
        label:        texto del boton.
        query_string: query params a setear (ej. 'vista=guardia&tv=mosaico').
                      SIN el `?` inicial. Separados por `&`.
        key:          key unico para el st.button (REQUERIDO si hay varios
                      botones en la misma vista — Streamlit lanza error sino).
        height:       NO USADO en esta version (st.button es nativo).
        full_width:   si True, button ocupa 100% del column width.
        bg:           NO USADO (st.button usa estilo primary de Streamlit).
    """
    import streamlit as st
    # CAUSA RAIZ ENCONTRADA (mayo 2026, diagnostico empirico en Chrome):
    # el bug de "Salir no escapa el fullscreen" NUNCA fue el iframe ni el
    # fragment. Era que `st.link_button` renderiza el <a> con
    # **target="_blank"** SIEMPRE (Streamlit lo fuerza). Al hacer click
    # abria una PESTANA NUEVA en ?vista=guardia y dejaba la pantalla de
    # sala intacta en fullscreen. Verificado en vivo: cambiando el target
    # del mismo <a> a "_self" y clickeando, la URL paso de
    # ?vista=guardia&fullscreen=1&tv=1 a ?vista=guardia (escapo OK).
    #
    # Historia de intentos previos (todos fallaban por NO atacar el target):
    #   1. st.button + st.rerun           4. components.html onclick
    #   2. <a> sin target                 5. st.link_button (target=_blank)
    #   3. <form method=get>
    #
    # SOLUCION DEFINITIVA: <a> propio en st.markdown con **target="_self"**
    # (navega la pestana actual). En HF la app NO esta en iframe, asi que
    # _self == pestana. En Streamlit Cloud (iframe) _self recarga el
    # iframe a la nueva query, que tambien sale del fullscreen. href es
    # query-relativa (`?vista=...`) -> reemplaza la querystring actual.
    # Streamlit NO sanitiza href/target en <a> de markdown.
    width_css = "display:block; width:100%; box-sizing:border-box;" if full_width \
        else "display:inline-block;"
    st.markdown(
        f'<a href="?{query_string}" target="_self" '
        f'style="{width_css} text-decoration:none; text-align:center; '
        f'padding:0.4rem 1.2rem; background:{bg}; color:white; '
        f'border-radius:6px; font-weight:600; font-size:0.9rem; '
        f'cursor:pointer; margin-bottom:0.4rem;">{label}</a>',
        unsafe_allow_html=True,
    )


def _interp_segments(pts: list[tuple[float | None, float | None]],
                      n_extra: int = 2
                      ) -> list[tuple[float | None, float | None]]:
    """Linea mas suave: agrega `n_extra` puntos interpolados entre cada
    par consecutivo.

    Soporta (None, None) como separador "lift pen" entre segments
    discontinuos (ej. costa Pacifica chilena = 82 segments separados de
    Natural Earth: continente + islas Chiloe + Tierra del Fuego + etc).
    Plotly interpreta None en x/y arrays como "no conectar" — ESENCIAL
    para no dibujar lineas falsas entre islas.

    Skip interpolacion alrededor de None (evita TypeError).
    """
    out = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        out.append(a)
        # Skip si alguno de los dos es separador (None, None)
        if a[0] is None or b[0] is None:
            continue
        for k in range(1, n_extra + 1):
            t = k / (n_extra + 1)
            out.append((
                a[0] + t * (b[0] - a[0]),
                a[1] + t * (b[1] - a[1]),
            ))
    out.append(pts[-1])
    return out


# Costa Pacifica (oeste) — Arica -> Cabo de Hornos + grandes islas
# (Chiloe, Tierra del Fuego, archipelagos australes).
#
# Fuente: Natural Earth 10m coastline (public domain). Filtrado a bbox
# Chile (lat -56.5 a -17, lon -76.5 a -68.5) + simplificacion Douglas-
# Peucker tolerance 0.003° (~300m).
# 82 segments separados con (None, None) como "lift pen" para Plotly
# (sin las None, dibujaria lineas falsas entre islas distantes).
# Total: 4541 vertices vs 89 hardcoded simplificado antes.
# _COAST removido — ahora se carga lazy desde chile_geometry.json (ver _load_geo)
# Frontera Andina (este, con Argentina/Bolivia/Peru)
# Sur a norte: Tierra del Fuego -> frontera Peru
# Generado desde data/borders/V4_limite_internacional_50k.shp (IGM Chile,
# SIRGAS-Chile / GRS80 ~ WGS84). Concatena: Deslinde ZEE austral + Argentina
# austral (shape 5) + Argentina norte (shape 2) + Bolivia (shape 4).
# 79.158 vertices originales decimados 1:98 -> 809 puntos para Plotly.
# _BORDER removido — ahora se carga lazy desde chile_geometry.json (ver _load_geo)
# Leyendas inline compactas para los 3 productos (modo TV).
# Se renderizan como una sola fila horizontal — caben en el espacio
# negro de la parte superior sin alterar las proporciones del grid.
_LEGEND_ITEMS = {
    # Los dos RGB salen de la tabla única (`dashboard/colores_rgb.py`), tomada
    # de las guías de RAMMB/CIRA. No escribir colores acá.
    "eumetsat_ash": colores_rgb.tira("eumetsat_ash"),
    "jma_so2": colores_rgb.tira("jma_so2"),
    # BTD split-window (10,3 menos 12,3 µm, bandas 13 y 15): versión de una línea de style.btd_legend,
    # para el backfill, que muestra varios productos lado a lado.
    "split_window_difference_10_3-12_3": [
        # Paleta de RAMMB, medida contra la BT de C13 y C15 del mismo scan (10-11-2026
        # 15:00 UTC, norte). Rojo es POSITIVO, al revés que en nuestra Ash + BTD.
        ("#ff00ff", "< −1 K: puede ser ceniza, suelo desértico o nieve"),
        ("#a800ff", "−1 a 0 K"),
        ("#0037c8", "0 a 1 K"),
        ("#4be31c", "1 a 4 K"),
        ("#ff5800", "> 4 K"),
    ],
    # VOLCAT: producto cuantitativo con barra de color propia por variable.
    "volcat": [],
    # GeoColor NO lleva código de color: son los colores reales de cualquier
    # imagen satelital y un swatch "blanco = nubes" solo gasta la tira. Lo
    # único que sí hay que decir es que de noche NO es color real (ver
    # _PRODUCT_NOTES): el visible no existe sin sol, así que CIRA compone IR +
    # luces de ciudad y la escena cambia de naturaleza al anochecer.
    "geocolor": [],
}

# Nota corta en vez de swatches, para los productos sin código de color.
_PRODUCT_NOTES = {
    "geocolor": ("día: color real · noche: infrarrojo, celeste = nube baja, "
                 "luces fijas (no en vivo)"),
    # VOLCAT trae su propia barra de color por producto (altura, carga,
    # probabilidad, radio): repetirla acá la duplicaría con distinta escala.
    "volcat": "escala cuantitativa en la barra de color de cada panel",
}

# Fuente: guía rápida de GeoColor de CIRA/RAMMB (19-10-2017). De noche compone la
# banda 13 y la diferencia 10,3 - 3,9 µm sobre "a static city lights background"
# hecho con la banda Día/Noche de VIIRS; la nube baja de agua va en celeste y las
# luces en dorado. La guía avisa que un corte de luz no se ve: el mapa es fijo.
NOTA_GEOCOLOR_NOCHE = ("Infrarrojo de noche: celeste = nube baja. Las luces doradas "
                       "son un mapa fijo de ciudades, no lo que se ve ahora.")
# Único de 43 volcanes con una luz a menos de 4 km del cráter: mismo píxel, 1,1 km
# al E y 0,9 km al N, en nueve noches revisadas del 29-10 al 12-12-2026, incluso a
# través de nube. Que sea del mapa fijo se DEDUCE de eso: la guía no lo dice.
NOTA_LUZ_VILLARRICA = ("⚠ La luz junto al cráter de Villarrica probablemente es del "
                       "mapa fijo de luces: salió igual en las noches revisadas (oct "
                       "a dic 2026). No afirma ni descarta incandescencia.")


# El mismo aviso, corto, para la tira de arriba del mapa: el pie puede quedar bajo
# el borde de la pantalla.
AVISO_LUZ_VILLARRICA = "⚠ luz junto al cráter: probable mapa fijo de luces"


def nota_geocolor_noche(volcan: str) -> str:
    """Pie del GeoColor nocturno de un volcán, con el aviso propio de Villarrica."""
    return (f"{NOTA_GEOCOLOR_NOCHE} {NOTA_LUZ_VILLARRICA}"
            if volcan == "Villarrica" else NOTA_GEOCOLOR_NOCHE)


_PRODUCT_LABELS_TV = {
    "eumetsat_ash": f"Ash RGB · {colores_rgb.RECETAS['eumetsat_ash']}",
    "jma_so2": f"SO2 RGB · {colores_rgb.RECETAS['jma_so2']}",
    "geocolor": "GeoColor · CIRA",
    "volcat": "VOLCAT · SSEC/CIMSS (Pavolonis 2013)",
    "split_window_difference_10_3-12_3": "BTD split-window · 10,3 menos 12,3 µm",
}


# ── Latencia de RAMMB ────────────────────────────────────────────────────────
#
# El scan se rotula por su INICIO y RAMMB lo publica cuando ya terminó y lo
# procesó, así que una imagen al día nunca es de hace 5 minutos. Medido el
# 25-12-2026, una lectura por minuto (89 por producto): GeoColor y Ash RGB entre
# 16 y 27 min, SO2 entre 21 y 31,5. Con el corte antiguo de 15 min el cartel
# "Latencia elevada" estaba prendido siempre, y un aviso permanente no avisa.
LATENCIA_NORMAL_MAX_MIN = 32    # hasta aquí es la operación normal del más lento
LATENCIA_ATRASO_MIN = 45        # sobre esto faltan dos scans seguidos
LATENCIA_PUBLICACION_MIN = 17   # lo antes que aparece un scan nuevo en RAMMB

COLOR_LATENCIA = {"normal": "#3fb950", "elevada": "#d29922",
                  "atrasado": "#ff4444", "sin_dato": "#888888"}


def nivel_latencia(edad_min) -> str:
    """"normal" | "elevada" | "atrasado" | "sin_dato" para un scan de RAMMB."""
    if edad_min is None:
        return "sin_dato"
    if edad_min <= LATENCIA_NORMAL_MAX_MIN:
        return "normal"
    return "elevada" if edad_min < LATENCIA_ATRASO_MIN else "atrasado"


def render_scan_status_badge(scan_dt, refresh_seconds: int,
                              now=None) -> str:
    """HTML compacto con hora del scan + edad + cadencia de refresh.

    Devuelve un fragment HTML para insertar en otros banners (no usa
    st.markdown directamente). Pensado para Modo Sala: el operador ve
    de un vistazo cuán fresca es la imagen y cuándo viene la próxima
    actualizacion.

    Args:
        scan_dt:          datetime UTC del scan satelital (puede ser None).
        refresh_seconds:  cadencia del fragment (10 = TV rotando,
                          60 = panel normal).
        now:              datetime UTC actual (default = now()).
    """
    from datetime import datetime, timezone
    if now is None:
        now = datetime.now(timezone.utc)
    if scan_dt is None:
        return (
            '<span style="color:#888; font-size:0.78rem;">'
            f'Sin scan · refresh cada {refresh_seconds}s</span>'
        )
    age_min = int((now - scan_dt).total_seconds() / 60)
    c = COLOR_LATENCIA[nivel_latencia(age_min)]
    # Hora local con su desfase en numeros (UTC-3 verano / UTC-4 invierno).
    # Antes decia "CLT" a mano, que es la sigla de invierno, tambien en verano.
    try:
        from dashboard.utils import fmt_chile
        clt_str = fmt_chile(scan_dt)
    except Exception:
        clt_str = ""
    return (
        f'<span style="font-size:0.78rem; color:#cdd; '
        f'display:flex; gap:0.6rem; align-items:center;">'
        f'<span><b style="color:#aabbcc;">Scan:</b> '
        f'{scan_dt.strftime("%H:%M UTC")}'
        f'{(" · " + clt_str) if clt_str else ""}</span>'
        f'<span style="color:{c}; font-weight:700;">·  hace {age_min} min</span>'
        f'<span style="color:#778; border-left:1px solid #334; '
        f'padding-left:0.6rem;">↻ refresh cada {refresh_seconds}s</span>'
        f'</span>'
    )


# ── Simbología del mapa ─────────────────────────────────────────────────
# Los colores del RGB explican la IMAGEN; estos glifos explican lo que el
# dashboard DIBUJA ENCIMA. Hasta ago-2026 no estaban documentados en ninguna
# vista: que el diamante rojo es un hot spot de NOAA, o que su tamaño codifica
# el FRP, se aprendía preguntando — inaceptable para una sala de turno.
# Los glifos se dibujan en SVG para que sean EL MISMO símbolo del mapa (el
# triángulo hueco, el diamante relleno), no un emoji parecido.

# Niveles de viento GFS y su color. CANÓNICO: lo comparten el overlay de las
# vistas y esta leyenda, para que no puedan divergir.
WIND_LEVELS_VIZ = [
    ("300hPa", "300 hPa (~9 km)", "#ff4444"),    # plumas explosivas altas
    ("500hPa", "500 hPa (~5.5 km)", "#ffaa44"),  # circulación media
    ("850hPa", "850 hPa (~1.5 km)", "#44dd88"),  # capa límite
]

# Altura de cada nivel en la atmósfera estándar (US Standard Atmosphere 1976).
ALTURA_NIVEL_M = {"300hPa": 9164, "500hPa": 5574, "850hPa": 1457}
# La altura real de un nivel cambia con la latitud y la estación. Margen PROPIO,
# sin referencia: evita esconder 500 hPa en Láscar (5.592 m) por 18 m.
MARGEN_NIVEL_M = 500


def niveles_sobre_cumbre(cota_m) -> tuple[str, ...]:
    """Niveles de viento que pasan sobre el cráter, o a lo más 500 m bajo él.

    El viento de un nivel que queda bajo la cumbre no mueve lo que sale del cráter,
    y en el altiplano 850 hPa (~1,5 km) está bajo el suelo: ahí el número es una
    extrapolación del modelo, no aire que exista.
    """
    return tuple(n for n, _, _ in WIND_LEVELS_VIZ
                 if ALTURA_NIVEL_M[n] >= cota_m - MARGEN_NIVEL_M)


def texto_viento(w: dict) -> str:
    """"20 km/h desde 250° (O)": la dirección es de DÓNDE viene el viento."""
    rumbos = ("N", "NE", "E", "SE", "S", "SO", "O", "NO")
    r = rumbos[int((w["direction"] % 360) / 45 + 0.5) % 8]
    return f"{w['speed']:.0f} km/h desde {w['direction']:.0f}° ({r})"


HOTSPOT_COLOR = "#ff3300"
VOLCANO_COLOR = "#00ffff"

# Los 3 RGB que el turno compara lado a lado, con su receta de bandas.
# CANONICO: lo usan el sub-tab "Volcán (3 productos)" y el mosaico, para que
# ambos muestren los mismos productos en el mismo orden.
RGB_PRODUCTS = [
    ("eumetsat_ash", "Ash RGB", colores_rgb.RECETAS["eumetsat_ash"]),
    ("geocolor", "GeoColor", "CIRA: visible de día, infrarrojo de noche"),
    ("jma_so2", "SO2 RGB", colores_rgb.RECETAS["jma_so2"]),
]


def draw_volcano_marker_pil(draw, cx: float, cy: float, size: float = 6,
                            color: tuple = (0, 255, 255),
                            halo: tuple = (15, 18, 24)) -> None:
    """Triángulo HUECO de volcán sobre un ``ImageDraw`` (PIL).

    Gemelo de ``dashboard.style.volcano_marker`` para los renders PNG del lado
    servidor: el Modo Sala en modo imagen, el GIF/PNG de los loops y el
    thumbnail de Series. Sin este helper esos caminos se quedaron con el
    triángulo RELLENO cuando el resto pasó a hueco (ago-2026) — y son
    justamente los que se proyectan en la sala.

    Mismo criterio que en Plotly: el glifo se centra en la coordenada, así que
    relleno taparía el píxel del cráter, que es donde aparece la lava.

    Args:
        draw:  ImageDraw activo.
        cx/cy: centro en píxeles de la imagen.
        size:  medio-ancho del triángulo en píxeles.
        color: color del trazo.
        halo:  color del contorno de contraste, por FUERA (None = sin halo).
               Necesario sobre nubes blancas, donde el cian fino se pierde.
    """
    pts = [(cx, cy - size), (cx + size, cy + size * 0.75),
           (cx - size, cy + size * 0.75)]
    w = max(1, int(round(size * 0.22)))
    if halo is not None:
        # PIL traza el ancho hacia ADENTRO del polígono: con el mismo triángulo el
        # halo tapaba el hueco. Va en uno más grande, a `b` px por fuera de cada
        # lado, y se ve sólo ese borde.
        b = 2
        lado = float(np.hypot(size, size * 1.75))
        punta = b * lado / size                    # corrimiento del vértice de arriba
        base = b * (lado + size) / (size * 1.75)   # y de los dos de abajo, en x
        draw.polygon([(cx, cy - size - punta),
                      (cx + size + base, cy + size * 0.75 + b),
                      (cx - size - base, cy + size * 0.75 + b)],
                     fill=None, outline=halo, width=b + (w > 1))
    draw.polygon(pts, fill=None, outline=color, width=w)


def _svg(inner: str, size: int = 13) -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 12 12" '
            f'style="flex:none;">{inner}</svg>')


def _symbol_html(key: str, niveles_viento: tuple | None = None) -> str:
    """Glifo + texto de un símbolo del mapa. '' si la clave no existe."""
    if key == "volcano":
        return (_svg(f'<polygon points="6,1.6 10.8,10.4 1.2,10.4" fill="none" '
                     f'stroke="{VOLCANO_COLOR}" stroke-width="1.4"/>')
                + "Volcán (coord. del cráter)")
    if key in ("hotspot", "hotspot_frp"):
        txt = ("Hot spot NOAA FDCF" if key == "hotspot"
               else "Hot spot NOAA FDCF · tamaño = FRP")
        return (_svg(f'<polygon points="6,1 11,6 6,11 1,6" '
                     f'fill="{HOTSPOT_COLOR}" stroke="#fff" '
                     f'stroke-width="0.9"/>') + txt)
    if key == "rings":
        return (_svg('<circle cx="6" cy="6" r="4.6" fill="none" '
                     'stroke="rgba(255,255,255,0.75)" stroke-width="1" '
                     'stroke-dasharray="2 1.6"/>')
                + "Anillos de distancia (rótulo en km)")
    if key == "wind":
        dibujados = [(n, c) for n, _lbl, c in WIND_LEVELS_VIZ
                     if niveles_viento is None or n in niveles_viento]
        arrows = "".join(
            _svg(f'<path d="M1,6 L9,6 M6.5,3.2 L9.6,6 L6.5,8.8" fill="none" '
                 f'stroke="{c}" stroke-width="1.5"/>', size=14)
            for _lvl, c in dibujados)
        nombres = "/".join(n.removesuffix("hPa") for n, _c in dibujados)
        return arrows + f"Viento GFS {nombres} hPa, hacia dónde sopla"
    return ""


def render_compact_legend(product: str, extra_left: str = "",
                          extra_right: str = "",
                          height_px: int = 36,
                          symbols: tuple = (),
                          tv: bool = False,
                          niveles_viento: tuple | None = None,
                          aviso: str = "") -> None:
    """Leyenda compacta horizontal: cómo leer el producto y sus símbolos.

    Una sola tira, arriba del mapa, con el mínimo para interpretar lo que se
    está viendo. Es el formato que el operador puede leer sin desplegar nada
    (a diferencia de las leyendas largas de la vista Ash + BTD).

    Args:
        product:     clave RAMMB ('eumetsat_ash' | 'jma_so2' | 'geocolor').
                     Los productos sin código de color propio (GeoColor) no
                     llevan swatches, sólo su nota — ver _PRODUCT_NOTES.
        extra_left:  HTML opcional a la izquierda (ej. el marcador '🔄').
        extra_right: HTML opcional a la derecha (ej. el badge de scan).
        symbols:     glifos del mapa a explicar — 'volcano', 'hotspot',
                     'hotspot_frp', 'rings', 'wind'. Pasar SÓLO los que la
                     vista dibuja de verdad: una leyenda que explica algo que
                     no está en pantalla hace dudar de la que sí está.
        tv:          True en Modo Sala — agrega la clase `tv-legend`, que el
                     CSS de TV convierte en overlay translúcido sobre el mapa
                     para no restarle alto al grid.
        aviso:       texto corto en ámbar pegado al nombre del producto, en el
                     espacio libre de esa fila para no sumar otra.
        niveles_viento: niveles que el mapa dibuja de verdad (None = los tres).
    """
    import streamlit as st
    items = _LEGEND_ITEMS.get(product, [])
    note = _PRODUCT_NOTES.get(product, "")
    label = _PRODUCT_LABELS_TV.get(product, product)
    cls = "compact-legend tv-legend" if tv else "compact-legend"
    html = (
        f'<div class="{cls}" style="display:flex; gap:0.8rem; '
        f'align-items:center; '
        f'background:rgba(0,0,0,0.65); padding:6px 14px; border-radius:4px; '
        f'margin-bottom:0.3rem; min-height:{height_px}px; '
        f'font-size:0.76rem; color:#e0e0e0; flex-wrap:wrap;">'
    )
    if extra_left:
        html += extra_left
    html += (
        f'<span style="color:#ff6644; font-weight:700; '
        f'border-right:1px solid #334; padding-right:0.7rem; '
        f'margin-right:0.2rem;">{label}</span>'
    )
    if aviso:
        html += (f'<span style="color:#d8b45a; font-size:0.7rem;">'
                 f'{aviso}</span>')
    for color, txt in items:
        html += (
            f'<span style="display:flex; align-items:center; gap:4px;">'
            f'<span style="display:inline-block; width:11px; height:11px; '
            f'background:{color}; border:1px solid rgba(255,255,255,0.3); '
            f'border-radius:2px;"></span>{txt}</span>'
        )
    if note:
        html += (f'<span style="color:#9fb0c0; font-style:italic;">'
                 f'{note}</span>')
    if symbols:
        html += ('<span style="border-left:1px solid #334; '
                 'padding-left:0.7rem; display:flex; gap:0.8rem; '
                 'align-items:center; flex-wrap:wrap;">')
        for key in symbols:
            frag = _symbol_html(key, niveles_viento)
            if frag:
                html += (f'<span style="display:flex; align-items:center; '
                         f'gap:4px;">{frag}</span>')
        html += '</span>'
    if extra_right:
        html += (
            f'<span style="margin-left:auto; padding-left:0.8rem;">'
            f'{extra_right}</span>'
        )
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


def add_chile_border(fig: go.Figure, color: str = "rgba(255,255,255,0.65)",
                     width: float = 1.4, dash: str = "solid",
                     smooth: bool = False) -> go.Figure:
    """Agrega el contorno de Chile (costa + frontera Andina) como 2 lineas.

    smooth=False (default desde 2026-05-18): _COAST y _BORDER ahora tienen
    densidad nativa alta (Natural Earth 10m + Douglas-Peucker 200-300m).
    Interpolar mas seria desperdicio. Ya no se ven 'jagged' a la escala
    del mosaico.

    Antes (con coords hardcoded de baja densidad) smooth=True triplicaba
    densidad para suavizar — innecesario ahora.
    """
    coast_pts = _COAST_lazy()
    border_pts = _BORDER_lazy()
    coast = _interp_segments(coast_pts, n_extra=2) if smooth else coast_pts
    border = _interp_segments(border_pts, n_extra=2) if smooth else border_pts
    coast_lons = [pt[1] for pt in coast]
    coast_lats = [pt[0] for pt in coast]
    border_lons = [pt[1] for pt in border]
    border_lats = [pt[0] for pt in border]
    # NOTA: shape='spline' rompe en algunas versiones Plotly/Streamlit Cloud.
    # Usamos shape='linear' (default) — la densidad de puntos ya da curvas
    # visualmente suaves sin necesidad de spline.
    line_style = dict(color=color, width=width, dash=dash)
    fig.add_trace(go.Scatter(
        x=coast_lons, y=coast_lats, mode="lines",
        line=line_style,
        hoverinfo="skip", showlegend=False, name="Costa Pacifica",
    ))
    fig.add_trace(go.Scatter(
        x=border_lons, y=border_lats, mode="lines",
        line=line_style,
        hoverinfo="skip", showlegend=False, name="Frontera Andina",
    ))
    return fig


# ── Estado del producto FDCF (hot spots NOAA) ────────────────────────
#
# POR QUE ESTO EXISTE, y por que vive aca y no en cada vista:
#
# `fetch_latest_hotspots` devuelve `(hotspots, scan_dt)` y su contrato dice que
# `scan_dt is None` significa **no se pudo verificar** (S3 caido, sin granulo
# publicado, NetCDF ilegible), mientras que `scan_dt` valido con lista vacia
# significa **NOAA miro y no detecto nada**. Son estados opuestos.
#
# Las cuatro vistas que consumen hot spots pintaban los dos igual: un `0`, y dos
# de ellas en VERDE. O sea que un timeout de AWS a las 3 de la manana se leia
# como "volcan tranquilo". En un sistema que existe para avisar, ese es el peor
# modo de falla posible — peor que un crash, porque nadie lo nota.
#
# Cuatro auditores independientes cayeron sobre este mismo bug por caminos
# distintos (audit 2026-08-30). El criterio se centraliza aca para que no vuelva
# a divergir entre vistas: seis implementaciones con seis criterios fue como
# llegamos hasta aca.

COLOR_SIN_DATO = "#8b98a5"
COLOR_DATO_VENCIDO = "#ffaa44"
COLOR_CALMA = "#44dd88"
COLOR_NEUTRO = "#6fa8dc"    # hay un dato, y no habla ni bien ni mal del cráter
# FDCF sale cada 10 min y llega antes que las imágenes de RAMMB: a los 30 min ya
# faltan al menos dos scans seguidos.
FDCF_SCAN_VENCIDO_MIN = 30
ESCENA_ASH_VIGENTE_MIN = 30
# Rótulo "atrasada" de una imagen: apenas pasa la latencia normal (el SO2 llega
# hasta 31,5 min sin que falle nada).
IMAGEN_ATRASADA_MIN = LATENCIA_NORMAL_MAX_MIN + 1


class FDCFNoVerificable(Exception):
    """FDCF no se pudo consultar en este intento.

    Existe para un motivo concreto: `@st.cache_data` **no cachea** el resultado
    de una llamada que lanza. Sin esto, un blip de 2 segundos de AWS quedaba
    guardado 5 minutos y congelaba "sin hot spots" en la pared del Modo Sala,
    saltandose ademas el scan siguiente. Levantarla dentro de la funcion
    cacheada y atraparla afuera hace que el fallo NO se memorice y se reintente
    al proximo rerun.
    """


def hotspots_verificados(hotspots, scan_dt):
    """Normaliza la salida del fetcher; lanza si el dato no es verificable.

    Uso: llamarla DENTRO de la funcion decorada con `@st.cache_data`, y atrapar
    `FDCFNoVerificable` afuera devolviendo `([], None)`.
    """
    if scan_dt is None:
        raise FDCFNoVerificable()
    return hotspots, scan_dt


# Lo que se dice de un cráter que NOAA no vio despejado. Mismo texto en todas
# las vistas. Los estados salen de `goes_fdcf.clasificar_mask`.
_CRATER_TXT = {
    "nube": "cráter con nube según NOAA",
    "no_procesado": "NOAA no procesa este cráter",
    "sin_lectura": "NOAA no procesó el cráter en este scan",
    "fuego": "NOAA marcó fuego en el cráter",
    None: "no se sabe si el cráter estaba a la vista",
}


def crater_del_encuadre(hotspots):
    """Estado del cráter en el centro del encuadre pedido, o None.

    Las vistas de un volcán piden una caja centrada en su coordenada exacta: por
    eso el centro basta para saber de qué cráter hablan, sin que cada una tenga
    que pasarlo (y olvidarlo).
    """
    b = getattr(hotspots, "bounds", None)
    crateres = getattr(hotspots, "crateres", None)
    if not b or not crateres:
        return None
    from src.volcanos import CATALOG
    lat = (b["lat_min"] + b["lat_max"]) / 2
    lon = (b["lon_min"] + b["lon_max"]) / 2
    for v in CATALOG:
        if (v.name in crateres and abs(v.lat - lat) < 1e-3
                and abs(v.lon - lon) < 1e-3):
            return crateres[v.name]
    return None


def fdcf_vencido(scan_dt, ahora=None) -> bool:
    """¿El scan de FDCF no sirve para hablar de ahora? Sin hora, tampoco sirve."""
    from datetime import datetime, timezone
    if scan_dt is None:
        return True
    ahora = ahora or datetime.now(timezone.utc)
    return (ahora - scan_dt).total_seconds() / 60 > FDCF_SCAN_VENCIDO_MIN


def crater_vigente(hotspots, scan_dt, ahora=None):
    """`crater_del_encuadre`, o None si el scan está vencido.

    Por qué: "cráter a la vista" habilita el verde de VOLCAT, y un cráter despejado
    hace 100 min no dice cómo está ahora.
    """
    return None if fdcf_vencido(scan_dt, ahora) else crater_del_encuadre(hotspots)


def resumen_crateres(hotspots) -> str:
    """"NOAA vio 3 de 44 cráteres (38 con nube, 3 sin procesar)", o ""."""
    estados = list(getattr(hotspots, "crateres", {}).values())
    if not estados:
        return ""
    vistos = sum(e in ("visto", "fuego") for e in estados)
    nube = estados.count("nube")
    resto = len(estados) - vistos - nube
    partes = ([f"{nube} con nube"] if nube else []) + (
        [f"{resto} sin procesar"] if resto else [])
    return (f"NOAA vio {vistos} de {len(estados)} cráteres"
            + (f" ({', '.join(partes)})" if partes else ""))


def estado_hotspots(hotspots, scan_dt, ahora=None, crater=None):
    """Como presentar el conteo de hot spots sin mentir.

    Devuelve un dict con `color`, `valor`, `detalle` y `verificado`, para que la
    vista arme su propio HTML pero el CRITERIO sea uno solo:

    - `scan_dt is None`  -> gris, valor "s/d", "FDCF no consultable". **Nunca un
      cero**: ese cero seria ausencia de informacion disfrazada de ausencia de
      anomalia termica.
    - `n > 0`            -> rojo, el conteo, con la edad del scan.
    - `n == 0` con scan reciente Y el cráter a la vista -> verde, "0". Es el
      único verde: NOAA procesó ese cráter hace poco y no marcó fuego. En una
      vista de varios volcanes hacen falta todos.
    - `n == 0` con el cráter bajo nube o sin procesar -> gris "s/d" y el motivo.
      El FDCF no ve fuego bajo la nube: ese cero no es calma. Con varios
      volcanes, gris y cuántos cráteres se vieron.
    - `n == 0` con scan vencido -> ambar: el cero existe, pero es de hace rato y
      no dice nada de lo que pasa ahora.

    La edad va SIEMPRE junto al numero: un conteo sin hora no dice si es de hace
    ocho minutos o de ayer.

    `crater`: estado del cráter (`goes_fdcf.clasificar_mask`) si la vista lo
    sabe. Sin él se saca del encuadre de la propia lista.
    """
    from datetime import datetime, timezone

    if scan_dt is None:
        return {"verificado": False, "color": COLOR_SIN_DATO, "valor": "s/d",
                "detalle": "FDCF no consultable · reintentando"}

    ahora = ahora or datetime.now(timezone.utc)
    edad_min = None
    try:
        edad_min = int((ahora - scan_dt).total_seconds() / 60)
        edad = f"scan hace {edad_min} min"
    except (TypeError, ValueError):
        edad = "scan sin fecha"

    # El radio del conteo y lo que quedó fuera van pegados al número: cada vista
    # cuenta con el suyo y un "2" sin radio incluía incendios de Bolivia.
    radio = getattr(hotspots, "radio_km", None)
    lejos = getattr(hotspots, "n_lejos", 0)
    if radio:
        edad = f"a ≤{radio:.0f} km de un volcán · {edad}"
    if lejos:
        edad += f" · {lejos} más en el mapa, lejos de los volcanes"

    crater = crater or crater_del_encuadre(hotspots)
    n = len(hotspots)
    if n > 0:
        tapado = ("" if crater in (None, "visto", "fuego")
                  else f" · {_CRATER_TXT[crater]}")
        return {"verificado": True, "color": "#ff4444", "valor": str(n),
                "detalle": edad + tapado}
    if edad_min is not None and edad_min > FDCF_SCAN_VENCIDO_MIN:
        return {"verificado": True, "color": COLOR_DATO_VENCIDO, "valor": "0",
                "detalle": f"{edad} · vencido, no descarta anomalía térmica"}
    crateres = getattr(hotspots, "crateres", None) or {}
    if crater is None and crateres:
        # Vista de varios volcanes: el cero vale por los cráteres vistos.
        todos = all(e == "visto" for e in crateres.values())
        return {"verificado": True, "valor": "0",
                "color": COLOR_CALMA if todos else COLOR_SIN_DATO,
                "detalle": f"{resumen_crateres(hotspots)} · {edad}"}
    if crater != "visto":
        return {"verificado": True, "valor": "s/d",
                "color": (COLOR_DATO_VENCIDO if crater == "fuego"
                          else COLOR_SIN_DATO),
                "detalle": f"{_CRATER_TXT[crater]} · {edad}"}
    return {"verificado": True, "color": COLOR_CALMA, "valor": "0",
            "detalle": f"sin detecciones, cráter a la vista · {edad}"}


def kpi_hotspot_cercano(nearest, dist_km, scan_dt, ahora=None, crater=None):
    """(color, valor, detalle) del KPI "hot spot más cercano".

    Comparte criterio con `estado_hotspots`: sin scan, con uno vencido, o con el
    cráter tapado, "no hay hot spots a 100 km" no se puede afirmar y el KPI no
    puede quedar en verde. `crater` es el estado del cráter seleccionado.
    """
    estado = estado_hotspots([], scan_dt, ahora=ahora, crater=crater)
    if not estado["verificado"]:
        return COLOR_SIN_DATO, "s/d", "FDCF no consultable"
    if nearest is not None and dist_km < 100:
        # Un foco a 60 km no dice nada del cráter, y un foco no es calma: neutro.
        # Con el cráter tapado o el scan vencido manda ese aviso.
        lejos = (COLOR_NEUTRO if estado["color"] == COLOR_CALMA
                 else estado["color"])
        color = ("#ff4444" if dist_km < 10
                 else "#ffaa44" if dist_km < 30 else lejos)
        tapado = "" if crater in ("visto", "fuego") else f" · {_CRATER_TXT[crater]}"
        return (color, f"{dist_km:.0f} km",
                f"{texto_temp(nearest)}, {texto_frp(nearest)}{tapado}")
    if estado["color"] == COLOR_DATO_VENCIDO:
        return (COLOR_DATO_VENCIDO,
                "s/d" if crater == "fuego" else "sin dato reciente",
                estado["detalle"])
    if estado["color"] != COLOR_CALMA:
        return estado["color"], "s/d", estado["detalle"]
    return COLOR_CALMA, "sin hotspots", "≤100 km del volcán"


def _cerca_de_volcan(hotspots) -> int:
    """Cuántos focos quedan a ≤HOTSPOT_NEAR_KM. Acepta objetos o dicts."""
    from types import SimpleNamespace
    objs = [SimpleNamespace(**h) if isinstance(h, dict) else h for h in hotspots]
    return len(filter_hotspots_near_volcanoes(objs))


def frase_hotspots_chile(n, scan_ts, hotspots=None):
    """Frase bajo el mapa nacional. None si no hay nada que se pueda afirmar.

    `scan_ts` es el ISO del scan o None. Sin scan no se dice "es lo normal": el
    llamador ya avisó que FDCF no contestó. `hotspots` es la lista del fetcher:
    de ahí sale cuántos cráteres pudo ver NOAA, que es lo que vale ese cero.
    """
    if n == 0 and not scan_ts:
        return None
    hora = f"{scan_ts[11:16]} UTC" if scan_ts else "s/d"
    if n > 0:
        # El recuadro del mapa incluye países vecinos: no se dice "en Chile".
        cerca = ("" if hotspots is None else
                 f", {_cerca_de_volcan(hotspots)} a ≤{HOTSPOT_NEAR_KM:.0f} km de un volcán")
        return (f"🔥 {n} hot spot(s) NOAA FDCF en el mapa, que incluye países "
                f"vecinos{cerca} (scan {hora}). Más información al pasar el "
                "mouse por cada punto.")
    vistos = resumen_crateres(hotspots) or "No se sabe cuántos cráteres vio NOAA"
    return (f"🔥 Sin hot spots FDCF en el mapa en este scan ({hora}). {vistos}. "
            "No equivale a calma: el algoritmo sólo detecta superficies muy "
            "calientes y sin nube encima (lava expuesta, incendios), no ceniza fría.")


def aviso_altura_sin_disparo(scan_dt, costo_txt, crater=None):
    """Texto de la tira de altura cuando el cálculo no se disparó solo.

    `crater` es el estado del cráter (`crater_del_encuadre`): bajo nube, o donde
    NOAA no procesa, que no haya hot spot no dice que el cráter esté frío.
    """
    if scan_dt is None:
        return (f"FDCF no consultable: no se sabe si hay hot spot en el encuadre. "
                f"Si ves columna en los mapas de arriba, aprieta el botón (el "
                f"cálculo cuesta {costo_txt}).")
    inicio = ("Sin hot spot en el encuadre, cráter a la vista" if crater == "visto"
              else "Sin hot spot marcado, pero no se sabe si lo hay en el cráter: "
                   f"{_CRATER_TXT[crater]}, así que no descarta calor")
    return (f"{inicio}. Si ves columna en los mapas de arriba, aprieta el botón "
            f"(el cálculo cuesta {costo_txt}).")


def aviso_altura_disparada(hotspots, lat, lon) -> str:
    """Texto de la tira de altura cuando la disparó un hot spot del encuadre.

    Dice a qué distancia está: el encuadre llega a 3° de radio y el foco puede ser
    de otro volcán o un incendio, no del cráter que se mira.
    """
    d = min(hotspot_distance_km(lat, lon, h.lat, h.lon) for h in hotspots)
    return (f"▶ Disparado automáticamente: {len(hotspots)} hot spot(s) NOAA FDCF en "
            f"el encuadre, el más cercano a {d:.0f} km del cráter. Un hot spot marca "
            "calor, no pluma, y lejos del cráter puede ser otro volcán o un incendio: "
            "el cálculo dirá si hay firma de ceniza que medir.")


def mensaje_vaa(vaa):
    """HTML del panel VAA sin avisos activos. `vaa` None es descarga fallida."""
    if vaa is None:
        return ("<b>No se pudo consultar los Volcanic Ash Advisories.</b><br>"
                "RealEarth no respondió en este intento. Esto NO significa que "
                "no haya avisos activos: revisa directamente el VAAC.")
    return ("<b>Sin Volcanic Ash Advisories activos.</b><br>"
            "Los VAA son emitidos por los VAACs (Volcanic Ash Advisory Centers) "
            "cuando se detecta ceniza volcanica que puede afectar la aviacion. "
            "Que no haya un aviso aeronáutico no dice nada del estado del volcán: "
            "una pluma baja o débil puede emitirse a diario sin VAA.")


def resumen_escena_ash(insight, status, ts_iso, ahora=None):
    """(texto, clase) del banner de Ash + BTD, según la edad de la escena.

    La escena puede venir del caché en disco, que nadie limpia: su diagnóstico
    sólo describe el presente si la escena es reciente.
    """
    from datetime import datetime, timezone

    ahora = ahora or datetime.now(timezone.utc)
    try:
        escena = datetime.fromisoformat(str(ts_iso).replace("Z", "+00:00"))
        if escena.tzinfo is None:
            escena = escena.replace(tzinfo=timezone.utc)
        edad_min = int((ahora - escena).total_seconds() / 60)
    except (TypeError, ValueError):
        return ("Escena sin fecha legible: no representa el estado actual", "warn")
    if edad_min <= ESCENA_ASH_VIGENTE_MIN:
        return insight, status
    if edad_min >= 2880:
        edad = f"{edad_min // 1440} días"
    elif edad_min >= 120:
        edad = f"{edad_min // 60} horas"
    else:
        edad = f"{edad_min} min"
    return (f"Escena en caché de hace {edad}: no representa el estado actual. "
            "Presiona Descargar imagen fresca", "warn")


def alerta_edad(edad_min, limite_min=IMAGEN_ATRASADA_MIN):
    """Sufijo para el rótulo de una imagen: vacío si está al día.

    VOLCAT pasa `limite_min=120`: SSEC tarda 30 a 50 min por diseño, y eso no es
    una caída.
    """
    if edad_min is None or edad_min < limite_min:
        return ""
    return " ⚠ atrasada"


def separar_edad(rotulo: str) -> tuple[str, int | None]:
    """Saca "(hace N min)" de un rótulo de imagen: (rótulo estable, N).

    El rótulo estable solo cambia con un scan nuevo; la edad cambia cada
    minuto. Va dentro del mapa lo primero y fuera lo segundo, porque cualquier
    cambio de la figura redibuja el mapa y borra las líneas que el operador
    trazó con la regla. El aviso "atrasada" queda en el rótulo estable: cambia
    una sola vez, al cruzar el límite.
    """
    import re

    m = re.search(r" \(hace (\d+) min\)", rotulo)
    if not m:
        return rotulo, None
    return rotulo[:m.start()] + rotulo[m.end():], int(m.group(1))


def clase_banner_edad(edad_min, limite_min=IMAGEN_ATRASADA_MIN):
    """Clase del banner de estado: "ok" sólo con edad conocida y al día."""
    if edad_min is None or edad_min >= limite_min:
        return "warn"
    return "ok"


def texto_fdcf(scan_dt, ahora=None) -> str:
    """Por qué un mapa sin diamantes no dice nada, o "" si el scan es reciente.

    Con la hora del scan y no su edad: también va dentro de PNG que quedan fijos.
    """
    if scan_dt is None:
        return "FDCF no consultable"
    if fdcf_vencido(scan_dt, ahora):
        return f"FDCF vencido, último scan {scan_dt:%H:%M} UTC"
    return ""


def aviso_fdcf_html(scan_dt=None, ahora=None):
    """Aviso flotante para pantallas sin lugar en el flujo (Modo Sala). "" si no hace falta.

    `position: fixed` porque un elemento en flujo desborda el `100vh` de la sala.
    """
    texto = texto_fdcf(scan_dt, ahora)
    if not texto:
        return ""
    return ("<div style='position:fixed; left:12px; bottom:12px; z-index:9999; "
            "background:rgba(15,20,24,0.92); border-left:4px solid #8b98a5; "
            "padding:0.35rem 0.7rem; border-radius:4px; color:#e6edf3; "
            f"font-size:0.85rem;'>⚠ {texto}: la ausencia de "
            "diamantes NO descarta anomalía térmica</div>")


# ── Señal VOLCAT por volcán (nov-2026) ───────────────────────────────────
#
# Mismo principio que `estado_hotspots`: un criterio, muchas vistas. El estado
# lo decide `src/process/volcat_deteccion.evaluar_senal`; aquí sólo se elige
# color y texto. Tres cosas que el texto dice SIEMPRE, porque sin ellas la
# señal se lee como algo que no es:
#   1. que la detección es de SSEC/CIMSS, experimental y no validada por
#      nosotros, y que NO es una alerta del OVDAS;
#   2. qué sector usa y con qué resolución (40 de 43 volcanes caen en uno
#      regional de 2 km, donde VOLCAT pierde plumas chicas);
#   3. la edad del cuadro. Un "sin detección" de hace tres horas no es calma.

AVISO_VOLCAT_FUENTE = ("Detección de VOLCAT (SSEC/CIMSS), experimental y no "
                       "validada por nosotros. No es una alerta del OVDAS.")

COLOR_VOLCAT_DETECTA = "#ff6644"

_ESTADO_VOLCAT_TXT = {
    "detecta": "VOLCAT detecta un objeto anclado al cráter",
    "extenso": "VOLCAT pinta un objeto extenso sobre el cráter",
    "sin_deteccion": "VOLCAT sin detección",
    "atrasado": "VOLCAT sin cuadro reciente",
    "no_disponible": "VOLCAT no disponible",
}


def _miles(x) -> str:
    """Entero con punto de miles, como se escribe en Chile: 2.320."""
    return f"{x:,.0f}".replace(",", ".")


def _edad_txt(edad_min):
    if edad_min is None:
        return "cuadro sin hora"
    if edad_min >= 120:
        return f"cuadro de hace {edad_min // 60} h {edad_min % 60:02d} min"
    return f"cuadro de hace {edad_min} min"


def _tope_txt(lo, hi):
    if lo is None or hi is None:
        return "tope no fijado"
    return f"tope VOLCAT {lo} a {hi} km s.n.m."


def estado_volcat(senal: dict) -> dict:
    """Color y texto de la señal VOLCAT de un volcán, sin mentir.

    ``senal`` es la salida de ``evaluar_senal`` más ``etiqueta_sector``.
    Devuelve ``{color, titulo, detalle, verificado}``:

    - ``detecta`` -> naranja, con área, tope y edad. Naranja y no rojo: es una
      detección externa, no una alarma nuestra.
    - ``extenso`` -> ámbar: VOLCAT pinta algo más grande que toda pluma medida
      (o un manto del sector). Puede ser un sistema meteorológico o la nube de
      una erupción grande: se pide mirar el loop, no se descarta.
    - ``sin_deteccion`` -> verde, el ÚNICO verde: SSEC publicó hace poco y no
      dibujó nada que toque el cráter. Es el estado normal. Si el llamador pone
      ``senal["crater"]`` (estado del cráter según NOAA, `crater_del_encuadre`) y
      ese cráter no estaba a la vista, sale gris: bajo la nube VOLCAT tampoco ve
      la ceniza, y ese "nada" no es calma. Sin la clave, el texto dice que no se
      miró la nube.
      Tampoco es verde si VOLCAT dibujó algo entre 10 y 30 km (``cercano``): va en
      gris y lo dice, sin llamarlo pluma.
    - ``atrasado`` -> ámbar: el "nada" es viejo y no describe el presente.
    - ``no_disponible`` -> gris "s/d". Nunca verde: no saber no es calma.
    """
    from src.process.volcat_deteccion import AREA_EXTENSO_KM2

    estado = senal.get("estado", "no_disponible")
    edad = _edad_txt(senal.get("edad_min"))
    sector = senal.get("etiqueta_sector") or "sector desconocido"
    atrasada = alerta_edad(senal.get("edad_min"), limite_min=120)
    area = senal.get("area_km2")
    area_txt = f"{_miles(area)} km²" if area is not None else ""
    titulo = _ESTADO_VOLCAT_TXT.get(estado, _ESTADO_VOLCAT_TXT["no_disponible"])

    if estado == "detecta":
        color = COLOR_VOLCAT_DETECTA
        detalle = (f"{area_txt} · "
                   f"{_tope_txt(senal.get('top_lo_km'), senal.get('top_hi_km'))}"
                   f" · {edad}{atrasada}")
    elif estado == "extenso":
        color = COLOR_DATO_VENCIDO
        if senal.get("manto"):
            tam = (f"manto del {100 * (senal.get('frac_sector') or 0):.0f} % "
                   "del sector")
        else:
            tam = (f"{area_txt}, más que toda pluma medida (umbral "
                   f"{_miles(AREA_EXTENSO_KM2)} km²)")
        detalle = (f"{tam}: puede ser un sistema meteorológico o la nube de una "
                   f"erupción grande, revisa el loop VOLCAT · {edad}{atrasada}")
    elif estado == "sin_deteccion":
        crater = senal.get("crater")
        cerca = senal.get("cercano")
        tapado = "crater" in senal and crater not in ("visto", "fuego")
        if cerca:
            color = COLOR_SIN_DATO
            titulo = "VOLCAT sin detección en el cráter, pero marca algo cerca"
            detalle = (f"objeto de {_miles(cerca['area_km2'])} km² a "
                       f"{cerca['dist_km']:.0f} km al {cerca['rumbo']}: puede ser "
                       "nube, una pluma ya desprendida o de otro volcán, revisa el "
                       "loop VOLCAT · "
                       + (f"{_CRATER_TXT[crater]}: no descarta ceniza · "
                          if tapado else "")
                       + edad)
        elif tapado:
            color = COLOR_SIN_DATO
            detalle = (f"nada anclado, pero {_CRATER_TXT[crater]}: no descarta "
                       f"ceniza · {edad}")
        else:
            color = COLOR_CALMA
            nube = "" if crater else ", sin revisar si había nube encima"
            detalle = (f"nada anclado al cráter{nube}, es el estado normal · "
                       f"{edad}")
    elif estado == "atrasado":
        color = COLOR_DATO_VENCIDO
        detalle = (f"{edad}: no dice nada de lo que pasa ahora "
                   "(SSEC publica con 30 a 50 min de atraso por diseño)")
    else:
        color = COLOR_SIN_DATO
        motivo = senal.get("motivo") or "sin cuadro VOLCAT"
        detalle = f"{motivo}. No descarta ceniza"
    return {"color": color, "titulo": titulo,
            "detalle": f"{detalle} · sector {sector}",
            "verificado": estado != "no_disponible"}


# ── Calor nocturno en el cráter (VRP a 3,9 µm, ficha SDA §A.8) ──────────────
# Mismo principio que FDCF y VOLCAT: el color lo decide un criterio único. Acá hay
# una regla más: "bajo el límite" tampoco es verde. El indicador no ve bajo ~10 MW,
# así que Villarrica o Láscar con su actividad débil de siempre quedan "bajo el
# límite" aunque tengan calor; pintarlo verde diría "volcán frío", que es falso.

COLOR_CALOR_ENCENDIDO = "#ff5533"
COLOR_BAJO_LIMITE = "#6fa8dc"
AVISO_CALOR_NOCTURNO = ("Indicador propio a 3,9 µm, sólo de noche, ve sobre ~10 MW. "
                        "No es una alerta del OVDAS.")

_ESTADO_CALOR_TXT = {
    "encendido": "Calor en el cráter sobre ~10 MW",
    "bajo_limite": "No se midió calor sobre ~10 MW",
    "sin_dato": "Calor nocturno sin dato",
    "de_dia": "Calor nocturno: sólo de noche",
}


def _mw(x) -> str:
    return "s/d" if x is None else f"{x:.0f} MW".replace(".", ",")


def estado_calor_nocturno(res: dict, noche_txt: str = "") -> dict:
    """Color y texto del indicador nocturno de un volcán, sin mentir.

    ``res`` es la salida de ``src.process.vrp_nocturno.estado_noche``. Devuelve
    ``{color, titulo, detalle, verificado}``:

    - ``encendido`` -> rojo anaranjado, con cuántos cuadros útiles pasaron 10 MW
      y la potencia máxima.
    - ``bajo_limite`` -> azul, NUNCA verde: no se midió calor sobre ~10 MW, lo que
      no descarta actividad débil ni un cráter tapado.

    El texto no dice "cráter visible": la regla sólo descarta los cuadros en que el
    cráter está más de 4 K bajo su cielo despejado, o sea con nube fría encima. Una
    nube baja, casi tan tibia como el suelo, pasa esa vara y tapa el calor igual
    (25-12-2026: NOAA marcaba nube en 96 de los 115 casos contados como vistos).
    - ``sin_dato`` -> gris "s/d": nube sobre el cráter o sin cuadros. No es calma.
    - ``de_dia`` -> gris: de día el 3,9 µm suma sol reflejado y no se evalúa.
    """
    estado = res.get("estado", "sin_dato")
    titulo = _ESTADO_CALOR_TXT.get(estado, _ESTADO_CALOR_TXT["sin_dato"])
    pre = f"{noche_txt} · " if noche_txt else ""
    nv, k = res.get("n_visibles", 0), res.get("n_sobre_umbral", 0)
    if estado == "encendido":
        color = COLOR_CALOR_ENCENDIDO
        detalle = (f"{pre}{k} de {nv} cuadros sin nube fría encima sobre 10 MW, "
                   f"máximo {_mw(res.get('vrp_max_mw'))}")
    elif estado == "bajo_limite":
        color = COLOR_BAJO_LIMITE
        detalle = (f"{pre}{nv} cuadros sin nube fría sobre el cráter, {k} sobre "
                   "10 MW. No descarta actividad débil (bajo ~10 MW) ni una nube "
                   "baja tibia, que tapa el calor y esta regla no distingue")
    elif estado == "de_dia":
        color = COLOR_SIN_DATO
        detalle = f"{pre}de día no se evalúa (sol reflejado a 3,9 µm)"
    else:
        color = COLOR_SIN_DATO
        motivo = res.get("motivo") or "sin cuadros"
        detalle = f"{pre}{motivo}. No descarta calor"
    # Huecos y edad van SIEMPRE pegados al estado (ficha §A.8): "encendido" o "bajo el
    # límite" de hace seis horas no describe la noche de hoy, y una noche a la que le
    # faltan cuadros se lee distinto de una completa.
    huecos = res.get("n_huecos") or 0
    if huecos:
        detalle += f" · faltan {huecos} cuadros en la serie"
    detalle += f" · {_edad_serie_txt(res)}"
    return {"color": color, "titulo": titulo, "detalle": detalle,
            "verificado": estado in ("encendido", "bajo_limite")}


def _edad_serie_txt(res: dict) -> str:
    """"serie hasta 11:30 Chile (UTC-3), hace 52 min", más el aviso de atraso."""
    hasta = res.get("serie_hasta")
    if hasta is None:
        return "serie sin hora: no se sabe de cuándo es el dato"
    from dashboard.utils import fmt_chile
    edad = res.get("edad_min")
    if edad is None:
        hace = ""
    elif edad >= 120:
        hace = f", hace {edad // 60} h {edad % 60:02d} min"
    else:
        hace = f", hace {edad} min"
    txt = f"serie hasta {fmt_chile(hasta)}{hace}"
    if res.get("atrasada"):
        a = res.get("atraso_min") or 0
        txt += (f" ⚠ atrasada {a // 60} h {a % 60:02d} min respecto del último scan"
                if a >= 60 else f" ⚠ atrasada {a} min respecto del último scan")
    return txt
