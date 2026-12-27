"""Heatmap calendario de actividad — días × volcanes prioritarios.

Muestra una grilla similar a GitHub contributions: cada celda es un día
× volcán, coloreada por número de hot spots NOAA FDCF detectados ese día.

Limitación: implementación MVP usa hot spots de la última hora * 24 / día
como aproximación. Para una versión real hay que escanear el archivo S3
diario de FDCF (~144 archivos/día × 7 días = 1000 fetches), idealmente
pre-cocinado en GitHub Actions.

Usar como termómetro visual de "qué se está moviendo en Chile".
"""

import json
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

try:
    from dashboard.style import header
    from src.volcanos import PRIORITY_VOLCANOES, get_volcano
except Exception:
    # Streamlit Cloud hot-reload race condition: retry import dentro de funciones.
    # Si esto se ejecuta, hay un bug — log y reraise para que Streamlit muestre el error.
    import logging as _logging
    _logging.exception("Cross-package import fallo top-level — gotcha Streamlit Cloud")
    raise

logger = logging.getLogger(__name__)

LOOKBACK_DAYS = 7
RADIUS_KM = 50
FRP_TIMELINE_PATH = Path(__file__).parent.parent.parent / "data" / "frp_timeline.json"

# El cron `frp_timeline.yml` commitea data/frp_timeline.json a main cada 10 min, pero
# el deploy de HF es un SNAPSHOT (deploy_hf.sh copia el archivo al orphan branch): sin
# esta descarga remota, el panel mostraría eternamente el pulso térmico del día del
# último deploy manual, y semanas de atraso se leerían como "calma térmica". Bajamos el
# JSON de raw.githubusercontent (el bot lo mantiene fresco en main) con fallback al
# archivo local. Mismo espíritu que el cache hi-res, que ya se sirve del release.
FRP_TIMELINE_URL = ("https://raw.githubusercontent.com/MendozaVolcanic/"
                    "goes-volcanic-monitoring/main/data/frp_timeline.json")
# Edad del pre-cocinado a partir de la cual el panel deja de afirmar "calma" y avisa
# que el dato está vencido (el cron corre cada 10 min; 3 h ya es una anomalía real).
FRP_STALE_HOURS = 3.0

# Paleta estable por volcán prioritario (para el timeline intradía).
_VOLCANO_COLORS = {
    "Villarrica": "#ff5252", "Lascar": "#ffb74d", "Copahue": "#ba68c8",
    "Puyehue-Cordon Caulle": "#4fc3f7", "Calbuco": "#81c784",
    "Nevados de Chillan": "#f06292", "Llaima": "#fff176", "Hudson": "#a1887f",
}


# Un día completo son 144 scans de 10 min. Se acepta como completo con 9 de cada
# 10: NOAA se salta algún scan y eso no cambia la lectura del día.
SCANS_POR_DIA = 144
COBERTURA_COMPLETA = 0.9

# Color de las celdas SIN detección. Tres estados distintos que antes salían
# iguales: no hay dato, se miró una parte del día, se miró el día entero.
CELDA_SIN_DETECCION = {
    "sin_dato": ("#7a8088", "sin dato"),
    "incompleto": ("#3d4c7d", "día incompleto, sin detección en lo revisado"),
    "sin_deteccion": ("#16202a", "día completo, sin detección"),
}

LIMITE_FDCF = ("FDCF no ve ceniza, gas ni calor bajo la nube, y esta serie no "
               "separa los scans en que el cráter estaba nublado.")


def _estado_celda(dia: dict, volcan: str, esperados: int = SCANS_POR_DIA) -> str:
    """"deteccion" | "sin_deteccion" | "incompleto" | "sin_dato"."""
    if dia.get(volcan, 0) > 0:
        return "deteccion"
    n = dia.get("_scans") or 0
    if n == 0:
        return "sin_dato"
    return ("sin_deteccion" if n >= COBERTURA_COMPLETA * esperados
            else "incompleto")


def _esperados_hoy(ahora: datetime) -> int:
    """Scans que ya deberían existir hoy (uno cada 10 min desde las 00 UTC)."""
    cero = ahora.replace(hour=0, minute=0, second=0, microsecond=0)
    return max(1, int((ahora - cero).total_seconds() // 600))


def _build_heatmap(counts_by_day: list[dict], today: datetime) -> go.Figure:
    """Heatmap semanal: días en X, volcanes en Y, scans-con-detección como color.

    La métrica (counts_by_day[i][volcan]) es el número de scans de ~10 min con
    ≥1 hotspot ese día — medida de persistencia derivada del roll-up diario de
    frp_timeline.json (NO de un solo scan).
    """
    # Las claves que empiezan con "_" son metadata del roll-up (hoy "_scans",
    # el denominador), no volcanes. Se itera PRIORITY_VOLCANOES asi que no se
    # cuelan, pero queda dicho para quien agregue otra metrica.
    days = [(today - timedelta(days=i)).strftime("%d-%b") for i in range(LOOKBACK_DAYS)][::-1]
    esperados = [SCANS_POR_DIA] * (LOOKBACK_DAYS - 1) + [_esperados_hoy(today)]
    codigos = list(CELDA_SIN_DETECCION)
    z, base, texto = [], [], []
    for name in PRIORITY_VOLCANOES:
        fila_z, fila_b, fila_t = [], [], []
        for dia, esp in zip(counts_by_day, esperados):
            estado = _estado_celda(dia, name, esp)
            detecta = estado == "deteccion"
            fila_z.append(dia[name] if detecta else None)
            fila_b.append(None if detecta else codigos.index(estado))
            fila_t.append("" if detecta else CELDA_SIN_DETECCION[estado][1]
                          + f" ({dia.get('_scans') or 0} de {esp} scans)")
        z.append(fila_z); base.append(fila_b); texto.append(fila_t)

    n = len(codigos)
    escala = [[k, CELDA_SIN_DETECCION[c][0]]
              for i, c in enumerate(codigos) for k in (i / n, (i + 1) / n)]
    fig = go.Figure(go.Heatmap(
        z=base, x=days, y=PRIORITY_VOLCANOES, text=texto,
        colorscale=escala, zmin=-0.5, zmax=n - 0.5, showscale=False,
        xgap=2, ygap=2,
        hovertemplate="<b>%{y}</b><br>%{x}<br>%{text}<extra></extra>",
    ))
    fig.add_trace(go.Heatmap(
        z=z,
        x=days,
        y=PRIORITY_VOLCANOES,
        colorscale=[[0, "#1a3322"], [0.3, "#3fb950"],
                    [0.6, "#d29922"], [1.0, "#ff4444"]],
        zmin=0, zmax=12, xgap=2, ygap=2,
        hovertemplate=("<b>%{y}</b><br>%{x}<br>Scans con detección: "
                       "%{z}<extra></extra>"),
        colorbar=dict(title="Scans", thickness=12, len=0.6),
    ))
    fig.update_layout(
        height=420, margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor="#0a0e14", plot_bgcolor="#0a0e14",
        font=dict(color="#e0e0e0"),
        xaxis=dict(tickfont=dict(size=11)),
        yaxis=dict(tickfont=dict(size=11)),
    )
    return fig


def _load_frp_timeline_local() -> dict:
    """Lee el frp_timeline.json del disco (snapshot del deploy). Fallback."""
    if not FRP_TIMELINE_PATH.exists():
        return {}
    try:
        return json.loads(FRP_TIMELINE_PATH.read_text())
    except Exception as e:
        logger.warning("frp_timeline.json local corrupto: %s", e)
        return {}


@st.cache_data(ttl=300, show_spinner=False)
def _load_frp_timeline() -> dict:
    """Serie pre-cocinada de FRP, preferentemente la VIVA del repo.

    Baja el JSON que el cron mantiene fresco en `main` (cache-buster para saltear
    el CDN de raw.githubusercontent) y cae al archivo local si la red falla. El
    dict devuelto lleva ``_source`` ('remoto'/'local') para que la vista pueda
    decir de dónde salió el dato. Cacheado 5 min: el cron corre cada 10.
    """
    try:
        import time as _t

        from src.fetch._http_session import get_session

        r = get_session().get(f"{FRP_TIMELINE_URL}?_={int(_t.time())}", timeout=12)
        r.raise_for_status()
        data = r.json()
        if isinstance(data, dict) and data.get("scans") is not None:
            data["_source"] = "remoto"
            return data
        logger.warning("frp_timeline remoto sin 'scans'; uso el local")
    except Exception as e:
        logger.warning("frp_timeline remoto falló (%s); uso el local", e)

    data = _load_frp_timeline_local()
    if data:
        data["_source"] = "local"
    return data


def _frp_age_hours(tl: dict) -> float | None:
    """Antigüedad en horas del dato: la del ÚLTIMO SCAN de la serie.

    ``last_updated_utc`` es la hora en que corrió el robot, que publica igual
    aunque S3 no le haya dado un solo scan nuevo; sólo se usa si la serie no
    trae scans. None si no hay fecha que leer.
    """
    scans = (tl or {}).get("scans") or []
    raw = (max(str(s.get("t", "")) for s in scans) if scans
           else (tl or {}).get("last_updated_utc"))
    if not raw:
        return None
    try:
        ts = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - ts).total_seconds() / 3600.0
    except Exception:
        return None


def _serie_vencida(tl: dict) -> bool:
    """¿La serie es demasiado vieja para hablar del presente? Sin scans o sin
    fecha legible, sí: no saber la edad no es estar al día."""
    if not (tl or {}).get("scans"):
        return True
    edad = _frp_age_hours(tl)
    return edad is None or edad > FRP_STALE_HOURS


def _build_frp_timeline_fig(scans: list[dict]) -> tuple[go.Figure, dict]:
    """Line chart de FRP (MW) vs tiempo, una traza por volcán con actividad.

    Devuelve (fig, stats) donde stats trae pico/volcán/total para el resumen.
    Volcanes con FRP=0 en toda la ventana NO se grafican (serían líneas planas
    en cero que ensucian) — se listan aparte como 'calmos'.
    """
    times = [datetime.strptime(s["t"], "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=timezone.utc) for s in scans]

    # Sumar FRP por volcán para decidir cuáles tienen señal en la ventana.
    active_total: dict[str, float] = {}
    for s in scans:
        for name, frp in s.get("frp", {}).items():
            if frp and frp > 0:
                active_total[name] = active_total.get(name, 0.0) + frp

    # NOAA marca fuego en varias categorías sin publicar potencia: esos scans no
    # aparecen en la curva, y sin contarlos el volcán salía como "sin señal".
    con_foco: dict[str, int] = {}
    for s in scans:
        for name, n in (s.get("n") or {}).items():
            if n:
                con_foco[name] = con_foco.get(name, 0) + 1
    sin_frp = {k: v for k, v in con_foco.items() if k not in active_total}

    fig = go.Figure()
    peak = {"frp": 0.0, "volcano": None, "t": None}
    for name in sorted(active_total, key=lambda k: -active_total[k]):
        ys = [s.get("frp", {}).get(name, 0.0) for s in scans]
        color = _VOLCANO_COLORS.get(name, "#26c6da")
        fig.add_trace(go.Scatter(
            x=times, y=ys, mode="lines+markers", name=name,
            line=dict(color=color, width=2),
            marker=dict(size=5, color=color),
            hovertemplate=(f"<b>{name}</b><br>%{{x|%d-%b %H:%M}} UTC"
                           "<br>FRP: %{y:.1f} MW<extra></extra>"),
        ))
        m = max(ys) if ys else 0.0
        if m > peak["frp"]:
            peak = {"frp": m, "volcano": name, "t": times[ys.index(m)]}

    fig.update_layout(
        height=380, margin=dict(l=50, r=20, t=20, b=40),
        paper_bgcolor="#0a0e14", plot_bgcolor="#0a0e14",
        font=dict(color="#e0e0e0"),
        xaxis=dict(title="Tiempo (UTC)", gridcolor="#1a2230",
                   tickfont=dict(size=10)),
        yaxis=dict(title="FRP (MW)", gridcolor="#1a2230", rangemode="tozero",
                   tickfont=dict(size=10)),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0,
                    font=dict(size=11)),
        hovermode="x unified",
    )
    stats = {
        "peak": peak,
        "active": active_total,
        "sin_frp": sin_frp,
        "n_scans": len(scans),
        "span_h": round((times[-1] - times[0]).total_seconds() / 3600, 1)
        if len(times) >= 2 else 0,
    }
    return fig, stats


def _render_frp_timeline_section():
    """Sección PRIMARIA: pulso térmico intradía (cadencia GOES 10 min)."""
    header(
        "🌡️ Pulso térmico del día, con un punto cada 10 min",
        "FRP (potencia radiativa del fuego) por volcán. La fortaleza de GOES: "
        "evolución temporal que MODIS/VIIRS (2-4 pasadas/día) no capta.",
    )

    tl = _load_frp_timeline()
    scans = tl.get("scans", [])

    if not scans:
        st.info(
            "📡 Aún no hay serie pre-cocinada. El GitHub Action "
            "`frp_timeline.yml` la genera de forma incremental; la ventana de "
            f"{int(tl.get('window_hours', 48))}h se llena con las corridas. "
            "Primera corrida tras el deploy."
        )
        return

    fig, stats = _build_frp_timeline_fig(scans)
    radius = tl.get("radius_km", RADIUS_KM)
    last_upd = tl.get("last_updated_utc", "?")

    # Guard de frescura: con el pre-cocinado vencido, "0 MW" NO significa calma —
    # significa que nadie actualizó la serie. Avisar ANTES de cualquier lectura, para
    # que un guardia no interprete dato viejo como ausencia de actividad.
    age_h = _frp_age_hours(tl)
    stale = _serie_vencida(tl)
    # Huecos: cuántos scans hay de los que debería tener la ventana.
    esperados_v = int(tl.get("window_hours", 48) * 60 // 10)
    if stale:
        _edad = ("no tiene fecha legible" if age_h is None
                 else f"termina hace {age_h:.0f} h")
        st.warning(
            f"⚠️ **Serie vencida**: el último scan {_edad}. "
            "Lo de abajo NO refleja la actividad actual: la ausencia de señal "
            "aquí no descarta actividad. Revisar el workflow "
            "`frp_timeline.yml`."
        )

    focos_sin_frp = ", ".join(f"{k} ({n} scans)" for k, n in stats["sin_frp"].items())
    aviso_sin_frp = (f"🔥 **NOAA marcó foco sin informar potencia** (≤{radius:.0f} km): "
                     f"{focos_sin_frp}. No sale en la curva de FRP.")

    if stats["active"]:
        peak = stats["peak"]
        st.plotly_chart(fig, width="stretch",
                        config={"displayModeBar": False})
        cols = st.columns(3)
        cols[0].metric("🔥 Pico FRP", f"{peak['frp']:.1f} MW",
                       help="Máximo radiativo en la ventana")
        cols[1].metric("Volcán pico", peak["volcano"] or "ninguno")
        cols[2].metric("Scans en ventana", stats["n_scans"],
                       help=f"~{stats['span_h']} h de cobertura GOES")
        activos = ", ".join(f"{k} ({v:.0f} MW acum.)"
                            for k, v in sorted(stats["active"].items(),
                                               key=lambda x: -x[1]))
        st.success(f"🔥 **Con señal térmica** (≤{radius:.0f} km): {activos}")
        if focos_sin_frp:
            st.success(aviso_sin_frp)
        calmos = [n for n in PRIORITY_VOLCANOES
                  if n not in stats["active"] and n not in stats["sin_frp"]]
        if calmos:
            st.caption(f"Sin señal FDCF en la ventana: {', '.join(calmos)}. "
                       f"{LIMITE_FDCF}")
    elif focos_sin_frp:
        st.success(aviso_sin_frp)
    elif not stale:
        st.info(
            f"**Sin señal FDCF**: 0 MW en los {len(PRIORITY_VOLCANOES)} "
            f"volcanes prioritarios en {stats['n_scans']} de ~{esperados_v} "
            f"scans de las últimas ~{stats['span_h']:.0f} h. No equivale a "
            f"calma: {LIMITE_FDCF} Este panel se *enciende* con lava expuesta "
            "y cielo despejado."
        )
    else:
        # Vencida y sin señal: el warning de arriba ya explicó por qué no se puede
        # concluir calma. No repetir el mensaje verde que afirmaría lo contrario.
        st.info("Sin señal en la serie disponible: dato vencido, ver aviso arriba. "
                + LIMITE_FDCF)

    src = tl.get("_source", "?")
    age_txt = f" · último scan hace {age_h:.1f} h" if age_h is not None else ""
    st.caption(f"⏱️ El robot corrió: {last_upd}{age_txt} "
               f"({src}) · radio de atribución {radius:.0f} km · "
               f"fuente NOAA FDCF GOES-19")


def render():
    from dashboard.manuals import render_manual
    render_manual("heatmap")

    # ── SECCIÓN PRIMARIA: timeline intradía de FRP (fortaleza de GOES) ──
    _render_frp_timeline_section()
    st.markdown("---")

    # ── SECCIÓN SECUNDARIA: panorama semanal (roll-up diario) ──
    header(
        "📅 Panorama semanal: persistencia térmica (7 días)",
        f"Cuántos scans de ~10 min tuvieron detección FDCF ≤{RADIUS_KM} km de "
        "cada volcán, por día. Derivado de la MISMA serie intradía (una sola "
        "fuente), no de un scan suelto. Más scans = actividad más sostenida.",
    )

    today = datetime.now(timezone.utc)

    # Fuente ÚNICA: roll-up diario derivado de frp_timeline.json (los mismos
    # scans de 10 min de la curva de arriba). Hoy y días previos salen del
    # mismo lugar — sin el bug del "conteo de un solo scan".
    _tl_sem = _load_frp_timeline()
    daily = _tl_sem.get("daily", {})

    # MISMO guard que la seccion intradia (vivia 90 lineas mas arriba y no se
    # reusaba): con la serie vencida, "sin deteccion" no es calma — es que nadie
    # actualizo el pre-cocinado. La conclusion de abajo depende de esto.
    _stale_sem = _serie_vencida(_tl_sem)

    counts_by_day = []
    covered_days = 0  # días con al menos un scan revisado
    for i in range(LOOKBACK_DAYS):
        day_key = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        if (daily.get(day_key) or {}).get("_scans"):
            covered_days += 1
        counts_by_day.insert(0, daily.get(day_key, {}))

    fig = _build_heatmap(counts_by_day, today)
    st.plotly_chart(fig, width='stretch', config={"displayModeBar": False})

    st.markdown(
        "<div style='font-size:0.78rem; color:#c0ccd8;'>Celdas sin detección: "
        + " &nbsp; ".join(
            f"<span style='display:inline-block; width:11px; height:11px; "
            f"background:{c}; border:1px solid #889; border-radius:2px;'></span> {t}"
            for c, t in CELDA_SIN_DETECCION.values()) + "</div>",
        unsafe_allow_html=True)

    counts_today = counts_by_day[-1]  # último elemento = hoy
    # "_scans" es el DENOMINADOR (cuántos scans se bajaron hoy), no un volcán.
    scans_hoy = counts_today.get("_scans")
    active = sorted([k for k, v in counts_today.items()
                     if v > 0 and not k.startswith("_")],
                    key=lambda k: -counts_today[k])

    _esperados = _esperados_hoy(today)
    _cobertura = (scans_hoy / _esperados) if scans_hoy else 0.0

    if active:
        st.success(
            f"🔥 **Hoy ({today.strftime('%d-%b')})**: detección térmica en "
            f"{len(active)} volcán(es): "
            + ", ".join(f"{k} ({counts_today[k]} scans)" for k in active)
        )
    elif _stale_sem or scans_hoy is None or _cobertura < COBERTURA_COMPLETA:
        # Sin detecciones PERO sin base para concluir calma: la serie está
        # vencida, o al día le faltan más de 1 de cada 10 scans esperados.
        # Un día con 60 de 144 scans se ve igual que uno completo en calma, y
        # esa es justamente la confusión que no puede pasar en un SDA.
        if scans_hoy is None:
            _det = ("el pre-cocinado no registra cuántos scans se revisaron hoy"
                    " (serie generada antes de que el roll-up guardara ese dato)")
        else:
            _det = (f"hoy sólo se revisaron **{scans_hoy} de ~{_esperados}** "
                    "scans esperados")
        st.warning(
            f"⚠️ **Hoy ({today.strftime('%d-%b')})**: sin detección FDCF, pero "
            f"{_det}. **Falta dato para concluir algo.** {LIMITE_FDCF}"
        )
    else:
        st.info(
            f"**Hoy ({today.strftime('%d-%b')})**: sin detección FDCF en los "
            f"{len(PRIORITY_VOLCANOES)} volcanes prioritarios, sobre "
            f"**{scans_hoy} de ~{_esperados}** scans del día. No equivale "
            f"a calma: {LIMITE_FDCF}"
        )

    # Cobertura por día: el denominador es lo que separa "no hubo nada" de
    # "no miramos". Sin esto, `covered_days` contaba la CLAVE del día, que el
    # productor crea aunque no haya bajado un solo scan.
    _cob = []
    for i in range(LOOKBACK_DAYS):
        _d = (today - timedelta(days=LOOKBACK_DAYS - 1 - i))
        _n = counts_by_day[i].get("_scans")
        _cob.append(f"{_d.strftime('%d')}: {_n if _n is not None else 's/d'}")
    st.caption(
        f"📊 {covered_days}/{LOOKBACK_DAYS} días con datos. Scans por día "
        f"({' · '.join(_cob)}); un día completo son ~{SCANS_POR_DIA} scans de 10 min. "
        "Menos scans = menos base para descartar actividad, no menos actividad. "
        "Fuente: workflow `frp_timeline.yml`."
    )

    # Tabla de detalle del día actual
    # `active`, no `counts_today`: desde que el roll-up guarda el denominador
    # ("_scans"), el dict nunca esta vacio y la tabla saldria siempre, con todos
    # los volcanes en "Calmo" incluso en un dia sin cobertura.
    if active:
        st.markdown("### Detalle día actual")
        rows = []
        for name in PRIORITY_VOLCANOES:
            v = get_volcano(name)
            if v is None:
                continue
            n = counts_today.get(name, 0)
            rows.append({
                "Volcán": name,
                "Scans con detección": n,
                "Estado": "🔥 Con detección" if n > 0 else "Sin detección",
                "Región": v.region,
                "Elev (m)": v.elevation,
            })
        st.dataframe(rows, width='stretch', hide_index=True)
