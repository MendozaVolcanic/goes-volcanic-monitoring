"""CSS y estilos globales del dashboard.

Principios de visualizacion aplicados (data-visualization skill):
- Paleta colorblind-safe (#0077BB, #33BBEE, #009988, #EE7733, #CC3311)
- Titulos como insights, no descripciones
- Maximos 5-7 colores por grafico
- Anotaciones directas en datos clave
"""

import streamlit as st

# ── Paleta colorblind-safe (Tol bright) ──────────────────────────
# Ref: Paul Tol's colorblind-safe qualitative palette
COLORS = {
    "blue":    "#0077BB",
    "cyan":    "#33BBEE",
    "teal":    "#009988",
    "orange":  "#EE7733",
    "red":     "#CC3311",
    "magenta": "#EE3377",
    "grey":    "#BBBBBB",
}

# Colores semanticos para el dashboard
C_ASH = "#CC3311"       # ceniza = rojo
C_SO2 = "#009988"       # SO2 = teal
C_CLEAR = "#0077BB"     # sin ceniza = azul
C_WARN = "#EE7733"      # warning = naranja
C_ACCENT = "#33BBEE"    # accent = cyan
C_MUTED = "#667788"     # texto secundario

# ── Tamaño del marcador de volcán (triángulo) ─────────────────────
# FUENTE ÚNICA para TODAS las vistas. El triángulo marca la POSICIÓN del
# cráter: es una referencia geográfica, NO un dato. Si es grande tapa
# justamente lo que se está mirando — un frente de lava o un hotspot
# sub-kilométrico cae entero bajo el glifo, porque Plotly centra el símbolo en
# la coordenada (el cráter queda bajo el centro de masa del triángulo, el peor
# lugar posible). Escala física: en un encuadre de ±0.75° a −39°S el plot cubre
# ~130 km en ~700 px ⇒ ~5 px/km, así que un size=18 tapaba ~3.5 km de terreno,
# casi dos píxeles GOES completos. Reducido ~35% en ago-2026 a pedido de
# operaciones (SERNAGEOMIN).
#
# Al agregar una vista nueva: usar SIEMPRE una de estas claves, nunca un
# literal (`tests/test_marker_sizes.py` lo verifica).
VOLCANO_MARKER = {
    "wide":   5,   # país / disco completo, los 43 del catálogo   (4 → 3 → 5)
    "region": 6,   # región amplia con RGB de fondo               (antes 5)
    "zone":   7,   # zona o panel del mosaico                     (antes 9-12)
    "focus":  11,  # zoom sobre UN volcán                         (antes 14-18)
}

# El piso de la escala NO es estético: es el tamaño mínimo con el que el hueco
# existe (ago-2026, 3ª pasada). Plotly dibuja `triangle-up` con alto = 0.75·size,
# así que el alto útil del hueco es 0.75·size − 2·trazo. A `wide` = 3 con trazo
# 0.7 eso daba 0.85 px: el antialiasing lo cerraba y el marcador se leía como un
# punto RELLENO en Ash RGB, Live y RAMMB — el bug que reportó operaciones.
#
# Por qué importa el centro y no el área: la anomalía nace en el cráter, y el
# glifo se centra ahí. Un triángulo chico y opaco tapa el vent; uno más grande
# pero hueco mueve lo opaco al borde y deja una ventana sobre el vent. A escala
# país (~7 km/px) `wide` = 5 abre ~2.2 px ≈ 18 km de pluma temprana visible.
#
# Regla para cualquier nivel nuevo: 0.75·size − 2·trazo >= 2.0 px.
# (A esa escala un píxel GOES mide 0.29 px de pantalla: un hot spot aislado es
# invisible en el encuadre país con marcador o sin él. Lo que el hueco rescata
# acá es la pluma, no el punto caliente.)
VOLCANO_HOLE_MIN_PX = 2.0

# HUECO, no relleno. Reducir el tamaño achica el área tapada pero no la elimina:
# el cráter siempre cae bajo el centro del glifo, que es exactamente donde
# aparece la anomalía térmica. Con el contorno abierto el operador ve el dato A
# TRAVÉS del marcador — la referencia geográfica queda, la oclusión no.
VOLCANO_SYMBOL = "triangle-up-open"

# Grosor del contorno. En los símbolos `-open` Plotly no rellena: dibuja el
# trazo con `marker.color`, así que este ancho es lo único que ocupa área. Un
# trazo grueso reintroduce por el borde el problema que el hueco vino a
# resolver: a size=11 y 1.8 px de trazo, el contorno solo ya se comía ~0.7 km
# de cada lado. Afinado a ~0.6× en ago-2026 (2º pedido de operaciones) — el
# cian saturado se lee bien incluso con trazo delgado sobre Ash RGB y GeoColor.
VOLCANO_MARKER_LINE = {"wide": 0.7, "region": 0.8, "zone": 0.9, "focus": 1.1}


def volcano_marker(level: str = "focus", color: str = "#00ffff",
                   width: float = None) -> dict:
    """``marker`` de Plotly para el triángulo de volcán — FUENTE ÚNICA.

    Args:
        level: "wide" | "region" | "zone" | "focus" (ver VOLCANO_MARKER).
        color: color del contorno (en símbolos `-open` es ``marker.color``).
        width: grosor del contorno; None = el canónico del nivel.
    """
    return dict(
        symbol=VOLCANO_SYMBOL,
        size=VOLCANO_MARKER[level],
        color=color,
        line=dict(color=color,
                  width=VOLCANO_MARKER_LINE[level] if width is None else width),
    )

# Zonas volcanicas
ZONE_HEX = {
    "norte":  "#CC3311",
    "centro": "#EE7733",
    "sur":    "#009988",
    "austral":"#0077BB",
}

# Colorscale BTD divergente (colorblind-safe)
BTD_COLORSCALE = [
    [0.0, "#CC3311"],   # muy negativo = ceniza
    [0.25, "#EE7733"],  # ligeramente negativo
    [0.5,  "#f5f5f5"],  # neutro
    [0.75, "#33BBEE"],  # positivo
    [1.0,  "#0077BB"],  # muy positivo = nubes met.
]

# Colorscale confianza (secuencial)
CONF_COLORSCALE = [                 # nivel de señal BTD 11-12 µm (0-2)
    [0.0, "rgba(14,17,23,0.9)"],    # sin señal
    [0.5, "#EE7733"],               # débil: -1 a -0,5 K
    [1.0, "#CC3311"],               # candidato a ceniza: < -1 K
]


CUSTOM_CSS = """
<style>
/* ══════════════════════════════════════════════
   GOES Volcanic Monitor — Dark Volcanic Theme
   ══════════════════════════════════════════════ */

/* ── Global ── */
/* Compactar padding superior para maximizar area de mapas */
.block-container { padding-top: 0.6rem !important; padding-bottom: 1rem !important; }
.stApp { background: #0a0d14; }

/* Reducir el gap por defecto entre stVerticalBlock children — Streamlit
   pone 1rem entre cada widget que se acumula en paginas largas */
div[data-testid="stVerticalBlock"] > div { gap: 0.55rem !important; }

/* ── Header ── (super-compacto: ~50% menos altura que original) */
.main-header {
    background: linear-gradient(135deg, #0f1520 0%, #161d2e 50%, #1a1225 100%);
    padding: 0.35rem 0.9rem;
    border-radius: 6px;
    margin-bottom: 0.35rem;
    border: 1px solid rgba(204,51,17,0.15);
    border-left: 3px solid #CC3311;
    box-shadow: 0 2px 10px rgba(204,51,17,0.05), 0 1px 2px rgba(0,0,0,0.25);
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: baseline;
    gap: 0.7rem;
    flex-wrap: wrap;
}
.main-header::before {
    content: "";
    position: absolute;
    top: 0; right: 0;
    width: 140px; height: 100%;
    background: radial-gradient(ellipse at top right, rgba(204,51,17,0.06) 0%, transparent 70%);
    pointer-events: none;
}
.main-header h1 {
    margin: 0;
    font-size: 0.95rem;
    color: #f5f5f7;
    font-weight: 800;
    letter-spacing: -0.02em;
}
.main-header p {
    margin: 0;
    color: #778899;
    font-size: 0.7rem;
    letter-spacing: 0.01em;
}

/* ── Widget labels compactos ── */
.stCheckbox label p,
.stRadio label p {
    font-size: 0.8rem !important;
}
.stRadio [role="radiogroup"] label p {
    font-size: 0.8rem !important;
}
div[data-testid="stWidgetLabel"] p {
    font-size: 0.78rem !important;
}
/* Expander — cubrir varias versiones de Streamlit */
details[data-testid="stExpander"] summary,
details[data-testid="stExpander"] summary p,
details[data-testid="stExpander"] summary span,
div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary p,
[data-testid="stExpanderToggleIcon"] + * ,
.streamlit-expanderHeader,
.streamlit-expanderHeader p,
details summary,
details summary p {
    font-size: 0.8rem !important;
    font-weight: 500 !important;
}
details[data-testid="stExpander"] summary {
    padding-top: 0.4rem !important;
    padding-bottom: 0.4rem !important;
    min-height: 0 !important;
}

/* ── KPI Cards ── (super-compactado: ~65% menos altura que original) */
.kpi-card {
    background: linear-gradient(180deg, #111822 0%, #0e1319 100%);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 7px;
    padding: 0.35rem 0.6rem;
    text-align: center;
    box-shadow: 0 1px 4px rgba(0,0,0,0.18);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.kpi-card:hover {
    transform: translateY(-1px);
    box-shadow: 0 3px 10px rgba(0,0,0,0.28);
}
.kpi-value {
    font-size: 1.1rem;
    font-weight: 900;
    color: #f0f2f5;
    line-height: 1.0;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
}
.kpi-label {
    font-size: 0.58rem;
    color: #5a6a7a;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-top: 0.1rem;
    font-weight: 500;
}
.kpi-delta {
    font-size: 0.62rem;
    margin-top: 0.05rem;
    font-weight: 700;
    letter-spacing: 0.02em;
}
.kpi-delta.positive { color: #009988; }
.kpi-delta.negative { color: #CC3311; }
.kpi-delta.neutral  { color: #556677; }

/* ── Status banner ── (compactado) */
.status-banner {
    border-radius: 0 6px 6px 0;
    padding: 0.4rem 0.9rem;
    margin: 0.4rem 0;
    font-size: 0.82rem;
    color: #dde;
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.status-banner.ok {
    background: linear-gradient(90deg, rgba(0,153,136,0.12) 0%, rgba(10,13,20,0.95) 100%);
    border-left: 4px solid #009988;
}
.status-banner.info {
    background: linear-gradient(90deg, rgba(139,152,165,0.14) 0%, rgba(10,13,20,0.95) 100%);
    border-left: 4px solid #8b98a5;
}
.status-banner.warn {
    background: linear-gradient(90deg, rgba(238,119,51,0.12) 0%, rgba(10,13,20,0.95) 100%);
    border-left: 4px solid #EE7733;
}
.status-banner.alert {
    background: linear-gradient(90deg, rgba(204,51,17,0.15) 0%, rgba(10,13,20,0.95) 100%);
    border-left: 4px solid #CC3311;
    animation: pulse-alert 2s ease-in-out infinite;
}
@keyframes pulse-alert {
    0%, 100% { box-shadow: 0 0 0 0 rgba(204,51,17,0); }
    50% { box-shadow: 0 0 12px 2px rgba(204,51,17,0.15); }
}

/* ── Info panel ── (super-compacto) */
.info-panel {
    background: linear-gradient(135deg, #111822 0%, #0e1319 100%);
    border-left: 3px solid #0077BB;
    border-radius: 0 7px 7px 0;
    padding: 0.5rem 0.85rem;
    margin: 0.3rem 0;
    font-size: 0.78rem;
    color: #99aabb;
    line-height: 1.45;
    box-shadow: 0 1px 4px rgba(0,0,0,0.16);
}

/* ── Volcano card ── (compactado) */
.volcano-card {
    background: linear-gradient(135deg, #111822 0%, #0e1319 100%);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 8px;
    padding: 0.7rem 1rem;
    margin-bottom: 0.5rem;
    box-shadow: 0 1px 8px rgba(0,0,0,0.22);
}
.volcano-card h3 {
    margin: 0 0 0.35rem 0;
    color: #f0f2f5;
    font-size: 0.95rem;
    font-weight: 800;
}
.volcano-card .detail {
    color: #7a8a9a;
    font-size: 0.78rem;
    line-height: 1.55;
}

/* ── Ash legend ── (compactado) */
.legend-container {
    background: linear-gradient(180deg, #111822 0%, #0e1319 100%);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 8px;
    padding: 0.55rem 0.75rem;
    box-shadow: 0 1px 6px rgba(0,0,0,0.18);
}
.legend-title {
    font-size: 0.68rem;
    color: #5a6a7a;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 0.35rem;
    font-weight: 700;
    padding-bottom: 0.25rem;
    border-bottom: 1px solid rgba(255,255,255,0.04);
}
.legend-row {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    margin: 0.25rem 0;
    font-size: 0.78rem;
    color: #99aabb;
}
.legend-swatch {
    width: 14px;
    height: 14px;
    border-radius: 3px;
    border: 1px solid rgba(255,255,255,0.08);
    flex-shrink: 0;
    box-shadow: 0 1px 2px rgba(0,0,0,0.3);
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #080b10 0%, #0c0f16 100%) !important;
    border-right: 1px solid rgba(204,51,17,0.1);
}
section[data-testid="stSidebar"] .stRadio > div {
    gap: 2px;
}
section[data-testid="stSidebar"] .stRadio label {
    padding: 0.5rem 0.8rem !important;
    border-radius: 6px;
    transition: background 0.15s ease;
}
section[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(204,51,17,0.08);
}

/* ── Tabs ── (compactado) */
.stTabs [data-baseweb="tab-list"] {
    gap: 3px;
    border-bottom: 1px solid rgba(255,255,255,0.04);
}
.stTabs [data-baseweb="tab"] {
    background: rgba(17,24,34,0.6);
    border-radius: 6px 6px 0 0;
    border: 1px solid rgba(255,255,255,0.03);
    border-bottom: none;
    padding: 0.35rem 0.95rem;
    font-size: 0.8rem;
    font-weight: 500;
    transition: background 0.15s ease;
}
.stTabs [data-baseweb="tab"]:hover {
    background: rgba(204,51,17,0.06);
}
.stTabs [aria-selected="true"] {
    background: rgba(204,51,17,0.1) !important;
    border-color: rgba(204,51,17,0.2) !important;
    font-weight: 700 !important;
}

/* ── Metrics nativos ── (compactado) */
[data-testid="stMetric"] {
    background: #111822;
    border: 1px solid rgba(255,255,255,0.04);
    border-radius: 8px;
    padding: 0.45rem 0.7rem;
}
[data-testid="stMetricValue"] { font-size: 1.2rem !important; }
[data-testid="stMetricLabel"] { font-size: 0.7rem !important; }
[data-testid="stMetricDelta"] { font-size: 0.7rem !important; }

/* ── Boton primary ── */
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #CC3311 0%, #aa2200 100%) !important;
    border: none !important;
    font-weight: 700;
    letter-spacing: 0.03em;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(204,51,17,0.25);
    transition: all 0.2s ease;
}
.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(135deg, #dd4422 0%, #CC3311 100%) !important;
    box-shadow: 0 4px 16px rgba(204,51,17,0.35);
    transform: translateY(-1px);
}

/* ── Selectbox / Input ── */
.stSelectbox > div > div,
.stMultiSelect > div > div {
    background: #111822 !important;
    border-color: rgba(255,255,255,0.06) !important;
    border-radius: 8px;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    background: #111822;
    border-radius: 8px;
    font-weight: 600;
}

/* ── Dividers ── */
hr {
    border-color: rgba(255,255,255,0.04) !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0a0d14; }
::-webkit-scrollbar-thumb { background: #1a2030; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #253040; }
/* Celular: estado y mapa primero, controles al final. Con las columnas apiladas, los
   controles ocupaban hasta dos pantallas antes del primer mapa. 640 px es el ancho en
   que Streamlit apila las columnas. Cada vista mete los suyos en un contenedor
   cuya clave parte con "ctl_". */
@media (max-width: 640px) {
    [data-testid="stLayoutWrapper"]:has(> [class*="st-key-ctl_"]) { order: 10; }
    /* tarjetas de estado (clave "kpi_"): de a dos por fila */
    [class*="st-key-kpi_"] [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
    [class*="st-key-kpi_"] [data-testid="stColumn"] {
        flex: 1 1 calc(50% - 0.5rem) !important; min-width: calc(50% - 0.5rem) !important;
        width: auto !important;
    }
    /* Modo Evento: cada leyenda sobre su mapa, y no las tres antes del primero */
    .st-key-mapas_evento > *, .st-key-mapas_evento > * > [data-testid="stHorizontalBlock"] {
        display: contents;
    }
    .st-key-mapas_evento [data-testid="stColumn"] { flex: none !important; width: 100% !important; }
    .st-key-mapas_evento > :nth-child(1) [data-testid="stColumn"]:nth-child(1) { order: 1; }
    .st-key-mapas_evento > :nth-child(2) [data-testid="stColumn"]:nth-child(1) { order: 2; }
    .st-key-mapas_evento > :nth-child(1) [data-testid="stColumn"]:nth-child(2) { order: 3; }
    .st-key-mapas_evento > :nth-child(2) [data-testid="stColumn"]:nth-child(2) { order: 4; }
    .st-key-mapas_evento > :nth-child(1) [data-testid="stColumn"]:nth-child(3) { order: 5; }
    .st-key-mapas_evento > :nth-child(2) [data-testid="stColumn"]:nth-child(3) { order: 6; }
}
</style>
"""


def inject_css():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)



def render_html_iframe(html: str, height: int = 0) -> bool:
    """Renderiza HTML con JS en un iframe. Devuelve True si pudo.

    Existe porque `st.components.v1.html` quedo DEPRECADA con fecha de
    remocion **2026-06-01, ya pasada**: el server lo avisa en cada carga y la
    proxima actualizacion del runtime de HF puede llevarse los call-sites por
    delante. El reemplazo oficial es `st.iframe`, que auto-detecta HTML crudo.

    Se prefiere `st.iframe` y se cae a la API vieja si no existe, porque el
    deploy no siempre corre la misma version de Streamlit que el entorno local
    — migrar a ciegas rompe justo del lado que no se ve. Si no hay ninguna de
    las dos, devuelve False y el llamador degrada sin romper la app entera.
    (audit 2026-08-30)
    """
    try:
        import streamlit as _st
        if hasattr(_st, "iframe"):
            # `st.iframe` RECHAZA height=0 ("must be a positive integer"), y el
            # watchdog justamente pide un iframe invisible. Un pixel es
            # imperceptible y evita caer al fallback deprecado — que era lo que
            # pasaba: el helper parecia migrado y el server seguia avisando de
            # la API muerta en cada carga.
            _st.iframe(html, height=max(1, int(height)))
            return True
    except Exception:
        pass
    try:
        import streamlit.components.v1 as components
        components.html(html, height=height)
        return True
    except Exception:
        return False

def inject_reconnect_watchdog():
    """Watchdog JS que auto-recarga la app si Streamlit cae en 'Connection error'.

    EL PROBLEMA: 'Cached ForwardMsg MISS' es un error fatal del cliente de
    Streamlit — cuando el servidor se reinicia (sleep/wake de Streamlit Cloud,
    o la race del importlib de Python 3.14, misma familia que el KeyError
    documentado en CLAUDE.md), el navegador queda referenciando hashes de
    mensajes que ya no existen ni en cliente ni en servidor. Streamlit NO se
    auto-recupera: muestra el diálogo y el websocket queda muerto.

    LA SOLUCIÓN: un iframe invisible (components.html) cuyo JS sobrevive a la
    caída del websocket (es HTML estático, no depende del servidor). Cada 1.5s
    inspecciona el documento PADRE (el frame de la app) buscando el diálogo de
    error; si persiste > GRACE_MS, recarga el frame de la app.

    POR QUÉ window.parent.location.reload() y NO top:
      El sandbox de Streamlit Cloud bloquea navegar el TOP-frame (5 intentos
      fallidos documentados en map_helpers.py:122). Pero recargar el frame de
      la APP (el parent del component iframe) es la misma operación que el
      <a target="_self"> que SÍ funciona — no es top-nav. En Hugging Face (sin
      iframe) parent == la pestaña, también funciona.

    Anti-loop: backoff por sessionStorage (no recarga más de 1 vez cada
    BACKOFF_MS) — si el servidor está caído de verdad, no martillea reloads.
    """
    # El iframe es la UNICA via para ejecutar JS. `render_html_iframe` prefiere
    # `st.iframe` y cae a la API vieja; si no hay ninguna, degradamos SIN
    # watchdog en vez de crashear la app (esto corre en el top-level de app.py).
    try:
        render_html_iframe(
            """
        <script>
        (function(){
          var GRACE_MS = 8000;     // error visible este tiempo antes de recargar
          var BACKOFF_MS = 60000;  // como mucho 1 recarga cada 60s (anti-loop)
          var POLL_MS = 1500;
          var errorSince = null;

          function parentDoc(){
            try { return window.parent.document; } catch(e){ return null; }
          }
          function hasConnError(doc){
            if(!doc) return false;
            // Solo miramos diálogos/status (barato) — el error fatal es un modal.
            var nodes;
            try {
              nodes = doc.querySelectorAll(
                '[role="dialog"], [data-testid="stConnectionStatus"]');
            } catch(e){ return false; }
            var txt = '';
            for (var i=0; i<nodes.length; i++){ txt += (nodes[i].innerText || ''); }
            return /Failed to process a Websocket message/i.test(txt)
                || /Cached ForwardMsg/i.test(txt)
                || (/Connection error/i.test(txt) && /Websocket/i.test(txt));
          }
          function tryReload(){
            var now = Date.now(), last = 0;
            try { last = parseInt(sessionStorage.getItem('goesReloadAt')||'0',10); } catch(e){}
            if (now - last < BACKOFF_MS) return;   // backoff
            try { sessionStorage.setItem('goesReloadAt', String(now)); } catch(e){}
            // Recargar el frame de la APP (parent), NO el top (sandbox lo bloquea).
            try { window.parent.location.reload(); return; } catch(e){}
            try { window.location.reload(); } catch(e){}
          }
          setInterval(function(){
            var doc = parentDoc();
            if (hasConnError(doc)){
              if (errorSince === null) errorSince = Date.now();
              else if (Date.now() - errorSince > GRACE_MS) tryReload();
            } else {
              errorSince = null;
            }
          }, POLL_MS);
        })();
        </script>
        """,
            height=0,
        )
    except Exception:
        # Nunca dejar que el watchdog rompa el render principal.
        pass


def header(title: str, subtitle: str = ""):
    sub_html = (
        f'<span style="color:#445566; font-size:0.9rem;">·</span>'
        f'<p>{subtitle}</p>'
    ) if subtitle else ""
    st.markdown(
        f'<div class="main-header"><h1>{title}</h1>{sub_html}</div>',
        unsafe_allow_html=True,
    )


def kpi_card(value, label: str, delta: str = "", delta_type: str = "neutral"):
    """KPI card con valor, label y delta opcional.

    delta_type: "positive", "negative", "neutral"
    """
    delta_html = ""
    if delta:
        delta_html = f'<div class="kpi-delta {delta_type}">{delta}</div>'
    st.markdown(
        f'<div class="kpi-card">'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-label">{label}</div>'
        f'{delta_html}'
        f'</div>',
        unsafe_allow_html=True,
    )


def info_panel(text: str):
    st.markdown(f'<div class="info-panel">{text}</div>', unsafe_allow_html=True)


def refresh_info_badge(context: str = "general"):
    """Badge/expander global que explica cadencia de actualizacion.

    Debe ir visible en todas las vistas para que el usuario entienda
    cuanto tarda entre scan y scan y por que.

    context: "live"      = auto-refresh cada 60s (RAMMB Slider tiles).
             "general"   = carga manual; fuente generica GOES-19.
             "animation" = al recargar el animador (RAMMB).
             "volcat"    = productos SSEC/CIMSS (RealEarth + VOLCAT portal).
             "ash"       = L1b crudo de AWS S3 NOAA, procesado por nosotros.

    NOTA (mayo 2026): antes "general" decia "latencia RAMMB" pero lo usan
    vistas que NO consumen RAMMB (Ash=S3 NOAA, VOLCAT=SSEC, Series=FDCF).
    Se agregaron contextos dedicados por fuente para no mentir el origen.
    """
    # Resumen corto en badge inline
    resumen = {
        "live":      ("60 s", "#3fb950", "Polling al servidor cada 60 s; la imagen mas nueva tiene entre 16 y 32 min desde el inicio de su scan (medido el 25-12-2026). GOES-19 parte un scan cada 10 min."),
        "general":   ("manual", "#4a9eff", "Esta vista carga al abrirla. GOES-19 parte un scan cada 10 min; súmale el atraso de la fuente."),
        "animation": ("al cargar", "#d29922", "Arma una animación con los últimos cuadros disponibles. Vuelve a cargarla para traer el más nuevo."),
        "volcat":    ("manual", "#4a9eff", "Productos pre-procesados por SSEC/CIMSS (RealEarth + portal VOLCAT). Cadencia ABI 10 min; SSEC publica con 30 a 50 min de atraso desde el inicio del scan (es normal, no es una caida). Recarga la página para traer el cuadro más nuevo."),
        "ash":       ("manual", "#4a9eff", "Baja las 4 bandas L1b crudas de AWS S3 NOAA y las procesa aca (no usa RAMMB). El boton pide el último scan completo: parte uno cada 10 min y queda publicado unos 10 min despues de empezar."),
        "series":    ("al apretar Calcular", "#4a9eff", "Baja en el momento los ultimos scans de RAMMB para el volcan elegido y mide el % de pixeles rojos (Ash RGB) o verdes (SO2 RGB; sobre todo nube baja, no indica gas). El resultado se reutiliza 10 min."),
    }
    label, color, detail = resumen.get(context, resumen["general"])
    # Compactado: padding reducido, fuente mas chica, margin-bottom mas chico
    st.markdown(
        f'<div style="display:flex; gap:0.5rem; align-items:center; '
        f'background:rgba(17,24,34,0.55); padding:0.28rem 0.7rem; '
        f'border-radius:6px; border:1px solid rgba(100,120,140,0.2); '
        f'font-size:0.74rem; margin-bottom:0.35rem; line-height:1.35;">'
        f'<span style="color:{color}; font-weight:700;">↻</span>'
        f'<b style="color:#e6edf3;">{label}</b>'
        f'<span style="color:#556677;">·</span>'
        f'<span style="color:#8899aa;">{detail}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )
    # Detalle tecnico completo en expander — DEPENDIENTE DE LA FUENTE.
    # Antes era un texto fijo de la cadena RAMMB que aparecia en TODAS las
    # vistas, incluso VOLCAT (SSEC) y Ash (L1b propio) que NO usan RAMMB.
    # Ahora cada familia de fuente tiene su propia cadena correcta.
    # (mayo 2026)
    _ctx_to_family = {
        "live": "rammb", "animation": "rammb", "general": "rammb",
        "volcat": "ssec", "ash": "self_l1b", "series": "series",
    }
    family = _ctx_to_family.get(context, "rammb")
    _detail = _refresh_detail_html(family)
    with st.expander("Como se actualizan los datos (detalle)"):
        st.markdown(_detail, unsafe_allow_html=True)


def _refresh_detail_html(family: str) -> str:
    """HTML del detalle de actualizacion segun la FUENTE de datos real.

    family:
      "rammb"    -> tiles RGB pre-armados por RAMMB/CIRA (En Vivo, Guardia,
                    Comparador, Loops, Replay).
      "ssec"     -> productos VOLCAT pre-procesados por SSEC/CIMSS.
      "self_l1b" -> bandas L1b crudas de AWS S3 NOAA, procesadas por nosotros
                    (Ash + BTD).
      "series"   -> % de color por scan, sobre tiles RAMMB (Series de tiempo).
    """
    _wrap = ('<div style="font-size:0.78rem; line-height:1.55; '
             'color:#c0ccd8;">{}</div>')

    if family == "ssec":
        body = """
<b>Cadena de datos: VOLCAT (SSEC/CIMSS)</b><br>
Esta vista NO usa RAMMB. Los productos los pre-procesa la Universidad de
Wisconsin (SSEC/CIMSS) con el algoritmo Pavolonis 2013.

<table style="width:100%; font-size:0.78rem; border-collapse:collapse; margin-top:0.4rem;">
<tr style="color:#8899aa;">
  <th style="text-align:left; padding:2px 6px;">Paso</th>
  <th style="text-align:left; padding:2px 6px;">Tiempo</th>
  <th style="text-align:left; padding:2px 6px;">Que pasa</th></tr>
<tr><td style="padding:2px 6px;">1. Scan del satelite</td>
    <td style="padding:2px 6px;"><b>10 min</b></td>
    <td style="padding:2px 6px;">GOES-19 barre el disco completo</td></tr>
<tr><td style="padding:2px 6px;">2. Calibracion NOAA</td>
    <td style="padding:2px 6px;">1-2 min</td>
    <td style="padding:2px 6px;">El dato bruto se publica en AWS</td></tr>
<tr><td style="padding:2px 6px;">3. Procesamiento SSEC</td>
    <td style="padding:2px 6px;"><b>decenas de min</b></td>
    <td style="padding:2px 6px;">SSEC corre Pavolonis (deteccion + altura/carga) y publica en RealEarth + portal VOLCAT. En total el frame llega 30 a 50 min despues del inicio del scan (34,6 min medido el 17-11-2026)</td></tr>
<tr><td style="padding:2px 6px;">4. El dashboard consulta</td>
    <td style="padding:2px 6px;">al abrir</td>
    <td style="padding:2px 6px;">Pedimos el frame mas nuevo a la API de SSEC</td></tr>
<tr><td style="padding:2px 6px;">5. Descarga + dibujo</td>
    <td style="padding:2px 6px;">2-10 s</td>
    <td style="padding:2px 6px;">Bajamos el PNG del producto y lo mostramos</td></tr>
</table>

<b>Total desde que parte el scan hasta que se puede ver:</b> 30 a 50 min, a veces mas.<br>
<b>Satelite:</b> preferimos GOES-19 (East); si un sector solo tiene GOES-18 se usa ese.<br>
<b>Como recargar:</b> reabrir la vista, cambiar volcan/zona/producto, o tecla <b>R</b>.<br>
<b>Fuente:</b> <a href="https://volcano.ssec.wisc.edu" target="_blank" style="color:#4a9eff;">VOLCAT portal</a>
+ <a href="https://realearth.ssec.wisc.edu" target="_blank" style="color:#4a9eff;">RealEarth</a>, SSEC/CIMSS, Univ. Wisconsin.
"""
    elif family == "self_l1b":
        body = """
<b>Cadena de datos: Ash + BTD (procesamiento propio)</b><br>
Esta vista NO usa RAMMB ni SSEC: bajamos las bandas crudas y calculamos
todo aca (temperaturas de brillo, BTD split-window y nivel de señal).

<table style="width:100%; font-size:0.78rem; border-collapse:collapse; margin-top:0.4rem;">
<tr style="color:#8899aa;">
  <th style="text-align:left; padding:2px 6px;">Paso</th>
  <th style="text-align:left; padding:2px 6px;">Tiempo</th>
  <th style="text-align:left; padding:2px 6px;">Que pasa</th></tr>
<tr><td style="padding:2px 6px;">1. Scan del satelite</td>
    <td style="padding:2px 6px;"><b>10 min</b></td>
    <td style="padding:2px 6px;">GOES-19 barre el disco completo</td></tr>
<tr><td style="padding:2px 6px;">2. L1b en AWS S3 NOAA</td>
    <td style="padding:2px 6px;">al terminar el scan</td>
    <td style="padding:2px 6px;">NOAA publica las bandas crudas (radiancias) sin procesar</td></tr>
<tr><td style="padding:2px 6px;">3. Procesamiento propio</td>
    <td style="padding:2px 6px;">según la red</td>
    <td style="padding:2px 6px;">Bajamos 4 bandas (~100 MB), radiancia->temperatura (Planck), calculamos BTD</td></tr>
<tr><td style="padding:2px 6px;">4. Render</td>
    <td style="padding:2px 6px;">2-5 s</td>
    <td style="padding:2px 6px;">Dibujamos los cinco paneles: Ash RGB, Ash/SO2 RGB, BTD, SO2 y señal BTD</td></tr>
</table>

<b>Edad de la escena recien bajada:</b> 10 a 20 min desde que partio el scan, mas la descarga.<br>
<b>Guardado:</b> la ultima escena (todo Chile) queda en el servidor. Se abre sola si tiene menos de 30 min; si no, hay que pedirla. Cambiar de region la recorta, no descarga.<br>
<b>Como recargar:</b> boton <b>Descargar imagen fresca</b>.<br>
<b>Fuente:</b> <a href="https://registry.opendata.aws/noaa-goes/" target="_blank" style="color:#4a9eff;">AWS S3 noaa-goes19</a>: bandas L1b crudas (ABI-L1b-RadF).
"""
    elif family == "series":
        body = """
<b>Cadena de datos: Series de tiempo</b><br>
No hay un proceso que acumule estas series: se calculan al apretar
<b>Calcular</b>, sobre las mismas imágenes RAMMB/CIRA que muestra Vista Operacional.

<table style="width:100%; font-size:0.78rem; border-collapse:collapse; margin-top:0.4rem;">
<tr style="color:#8899aa;">
  <th style="text-align:left; padding:2px 6px;">Paso</th>
  <th style="text-align:left; padding:2px 6px;">Que pasa</th></tr>
<tr><td style="padding:2px 6px;">1. Imagenes RAMMB</td>
    <td style="padding:2px 6px;">Bajamos los ultimos scans (uno cada 10 min) alrededor del volcan</td></tr>
<tr><td style="padding:2px 6px;">2. Medida por scan</td>
    <td style="padding:2px 6px;">% de pixeles rojos en Ash RGB, o verdes en SO2 RGB (sobre todo nube baja: no indica gas)</td></tr>
<tr><td style="padding:2px 6px;">3. Resultado</td>
    <td style="padding:2px 6px;">Se reutiliza 10 min para el mismo volcan, producto y ventana</td></tr>
</table>

<b>Ojo:</b> es una medida de color, no de ceniza ni de gas. Sirve para ver cambios.<br>
<b>Fuente:</b> <a href="https://slider.cira.colostate.edu" target="_blank" style="color:#4a9eff;">RAMMB/CIRA SLIDER</a>.
"""
    else:  # "rammb"
        body = """
<b>Cuanto tarda una imagen nueva en aparecer aca</b>

<table style="width:100%; font-size:0.78rem; border-collapse:collapse;">
<tr style="color:#8899aa;">
  <th style="text-align:left; padding:2px 6px;">Paso</th>
  <th style="text-align:left; padding:2px 6px;">Tiempo</th>
  <th style="text-align:left; padding:2px 6px;">Que pasa</th></tr>
<tr><td style="padding:2px 6px;">1. Scan del satelite</td>
    <td style="padding:2px 6px;"><b>10 min</b></td>
    <td style="padding:2px 6px;">GOES-19 barre el disco completo cada 10 min</td></tr>
<tr><td style="padding:2px 6px;">2. Calibracion NOAA</td>
    <td style="padding:2px 6px;">1-2 min</td>
    <td style="padding:2px 6px;">NOAA publica el dato bruto en la nube (AWS)</td></tr>
<tr><td style="padding:2px 6px;">3. Generacion imagen</td>
    <td style="padding:2px 6px;">5 a 11 min</td>
    <td style="padding:2px 6px;">RAMMB/CIRA arma los mosaicos RGB que consumimos</td></tr>
<tr><td style="padding:2px 6px;">4. El dashboard chequea</td>
    <td style="padding:2px 6px;">≤ 60 s</td>
    <td style="padding:2px 6px;">Cada minuto preguntamos si hay imagen nueva</td></tr>
<tr><td style="padding:2px 6px;">5. Descarga + dibujo</td>
    <td style="padding:2px 6px;">5-20 s</td>
    <td style="padding:2px 6px;">Bajamos los mosaicos y los reproyectamos al mapa</td></tr>
</table>

<b>Edad de la imagen mas nueva, desde que partio su scan:</b>
<b>16 a 32 min</b> (medido durante 90 min el 25-12-2026).

<b>En que vistas aplica el auto-refresh:</b><br>
&bull; <b>Vista Operacional</b>, <b>Modo Guardia</b> y <b>Modo Evento</b>: buscan
  imagen nueva cada 60 s, sin tocar nada.<br>
&bull; <b>Loops, Comparador, Replay y Backfill</b>: cargan al abrir o al
  presionar un botón.

<b>Como forzar una recarga inmediata:</b><br>
&bull; Botón <b>🔄</b> de Vista Operacional<br>
&bull; Tecla <b>R</b> en el navegador<br>
&bull; Cambiar el producto o el volcan seleccionado

<b>Fuente:</b> <a href="https://slider.cira.colostate.edu" target="_blank"
style="color:#4a9eff;">RAMMB/CIRA SLIDER</a>, Colorado State University.
"""
    return _wrap.format(body)


def ash_legend():
    """Leyenda Ash RGB: la tabla única (`dashboard/colores_rgb.py`) y dos ajustes.

    El verde de la guía queda más lejos del SO2 real (Sierra Negra 2018) que el
    recuadro de "Nube baja": con él, el SO2 se leería como nube. Por eso el SO2 va
    con el color de esa escena, y se agrega el desierto, que la guía no trae.
    `tests/test_ash_btd_colores.py` lo compara con escenas reales.
    """
    from dashboard.colores_rgb import tira
    items = [("#62ffc8" if rotulo == "SO2" else color, rotulo)
             for color, rotulo in tira("eumetsat_ash")]
    items.append(("#a4f8ff", "Desierto: parecido al SO2"))
    html = '<div class="legend-container"><div class="legend-title">Interpretacion Ash RGB</div>'
    for color, label in items:
        html += (
            f'<div class="legend-row">'
            f'<div class="legend-swatch" style="background:{color}"></div>'
            f'<span>{label}</span></div>'
        )
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


def btd_legend():
    """Leyenda BTD split-window."""
    items = [
        (C_ASH,    "BTD < -1 K = posible ceniza"),
        ("#EE7733","BTD -1 a 0 K = ambiguo"),
        ("#f5f5f5","BTD ~ 0 K = neutro"),
        (C_CLEAR,  "BTD > 0 K = nubes meteorologicas"),
    ]
    html = '<div class="legend-container"><div class="legend-title">BTD Split-Window (11.2 - 12.3 um)</div>'
    for color, label in items:
        html += (
            f'<div class="legend-row">'
            f'<div class="legend-swatch" style="background:{color}"></div>'
            f'<span>{label}</span></div>'
        )
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


def ash_so2_legend():
    """Leyenda Ash/SO2 RGB (8.5-11-12 um).

    Los colores son los que da la receta: medianas de escenas reales GOES-16 (ceniza de
    La Soufrière 2021, SO2 de Sierra Negra 2018; desierto de Atacama, GOES-19 del
    04-11-2026), salvo la mezcla, que es calculada.
    `tests/test_ash_btd_colores.py` compara ceniza y SO2 con esas escenas.
    """
    items = [
        ("#d8003f","Ceniza volcanica"),
        ("#3affc4","SO2 (dioxido de azufre)"),
        ("#e8b040","Mezcla ceniza + SO2"),
        ("#055297","Cirro delgado"),
        ("#706700","Nube espesa y fria"),
        ("#2da3cd","Mar o superficie tibia"),
        ("#3effff","Desierto: casi igual al SO2"),
    ]
    html = '<div class="legend-container"><div class="legend-title">Ash/SO2 RGB (8.5 - 11 - 12 um)</div>'
    for color, label in items:
        html += (
            f'<div class="legend-row">'
            f'<div class="legend-swatch" style="background:{color}"></div>'
            f'<span>{label}</span></div>'
        )
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


def so2_legend():
    """Leyenda del indicador SO2: nombra la señal, no el gas (suelo seco y nube la dan igual)."""
    items = [
        ("#660022","< -5 K = señal fuerte"),
        (C_ASH,    "-5 a -3 K = bajo el umbral"),
        ("#EE7733","-3 a -1 K = señal débil"),
        ("#334455","> -1 K = sin señal"),
    ]
    html = '<div class="legend-container"><div class="legend-title">SO2 Index (BT 8.4 - BT 11.2 um)</div>'
    for color, label in items:
        html += (
            f'<div class="legend-row">'
            f'<div class="legend-swatch" style="background:{color}"></div>'
            f'<span>{label}</span></div>'
        )
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


# Colorscale SO2 (secuencial)
SO2_COLORSCALE = [
    [0.0,  "rgba(14,17,23,0.9)"],  # sin SO2
    [0.3,  "#EE7733"],              # posible
    [0.6,  "#CC3311"],              # probable
    [1.0,  "#660022"],              # intenso
]
