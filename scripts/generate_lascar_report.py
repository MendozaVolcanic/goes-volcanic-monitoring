"""Reporte PDF diario para Volcan Lascar.

Genera un PDF de 1 pagina A4 con:
  - Header (fecha UTC + Chile, alerta operacional placeholder)
  - Ash RGB ultimo scan (zoom volcan)
  - Serie de tiempo % de color de ceniza (lo que liste RAMMB, unas 17 h)
  - Tabla hot spots ultimas 24h dentro de 50 km, con cuantos scans vio NOAA el
    crater: una tabla vacia con nube encima no es calma
  - Footer (link dashboard, fuentes)

Output: reports/lascar/YYYY-MM-DD.pdf

Disenado para correr de GitHub Actions una vez al dia. Si un fetcher falla
no aborta: pone "sin datos" en el slot correspondiente. Asi el PDF se
genera siempre y queda traza historica aunque RAMMB/NOAA esten caidos.

Uso:
    python scripts/generate_lascar_report.py            # las 24 h hasta ahora
"""

import argparse
import logging
import sys
import traceback
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages

# Permitir ejecucion desde raiz del repo
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dashboard.utils import fmt_both_long, parse_rammb_ts
from src.fetch.goes_fdcf import (CRATER_FUEGO, CRATER_NUBE, CRATER_VISTO, HotSpot,
                                 fetch_hotspots_at_time)
from src.fetch.rammb_slider import fetch_frame_for_bounds, get_latest_timestamps
from src.fetch.timeseries import fetch_volcano_timeseries
from src.volcanos import get_volcano

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("lascar_report")

LASCAR = get_volcano("Lascar")   # el catálogo lo escribe sin tilde; con tilde daba None
DASHBOARD_URL = "https://mendozavolcanic-goes-volcanic-monitoring.hf.space"
HOT_SPOT_RADIUS_KM = 50
HOT_SPOT_HORAS = 24
CADENCIA_MIN = 10          # Full Disk de GOES-19
# El FDCF aparece en S3 a los 10,8 min como maximo (medido, granule_select.py):
# pedir un scan mas nuevo contaria como hueco lo que todavia no se publica.
LATENCIA_FDCF_MIN = 15
FILAS_TABLA = 10

# Bounds para frame Ash RGB: ~30 km de radio alrededor del crater
FRAME_RADIUS_DEG = 0.3


def _safe_call(label: str, fn, *args, **kwargs):
    """Ejecutar fetcher con captura de excepcion. Loggear y devolver None si falla.

    El reporte debe generarse aunque algun fetcher caiga: mejor un PDF con
    "sin datos" que no tener PDF.
    """
    try:
        return fn(*args, **kwargs)
    except Exception as e:
        log.warning("%s fallo: %s", label, e)
        log.debug(traceback.format_exc())
        return None


def fetch_latest_ash_frame() -> tuple[np.ndarray | None, str | None]:
    """Bajar el ultimo frame Ash RGB centrado en Lascar."""
    bounds = {
        "lat_min": LASCAR.lat - FRAME_RADIUS_DEG,
        "lat_max": LASCAR.lat + FRAME_RADIUS_DEG,
        "lon_min": LASCAR.lon - FRAME_RADIUS_DEG,
        "lon_max": LASCAR.lon + FRAME_RADIUS_DEG,
    }
    timestamps = _safe_call("get_latest_timestamps", get_latest_timestamps, "eumetsat_ash", n=1)
    if not timestamps:
        return None, None
    ts = timestamps[0]
    img = _safe_call("fetch_frame_for_bounds", fetch_frame_for_bounds,
                     "eumetsat_ash", ts, bounds, zoom=4)
    return img, ts


def fetch_24h_timeseries() -> list:
    """% de pixeles con color de ceniza, ya en 0 a 100.

    Pide 144 scans (24 h), pero RAMMB lista a lo mas 100: el titulo del grafico
    dice las horas que llegaron.
    """
    pts = _safe_call("fetch_volcano_timeseries", fetch_volcano_timeseries,
                     LASCAR.lat, LASCAR.lon, "eumetsat_ash", n_frames=144)
    return pts or []


@dataclass
class HotSpots24h:
    """Lo que dijo NOAA sobre Lascar en la ventana, scan por scan.

    ``focos`` son ``(hora del scan, HotSpot)``. ``crater`` cuenta los scans leidos
    segun lo que NOAA pudo ver en el pixel del crater (``goes_fdcf.CRATER_*``).
    ``esperados`` menos ``leidos`` son scans que no se pudieron consultar.
    """
    esperados: int
    focos: list = field(default_factory=list)
    crater: Counter = field(default_factory=Counter)

    @property
    def leidos(self) -> int:
        return sum(self.crater.values())


def _distancia_km(h: HotSpot) -> float:
    dlat = (h.lat - LASCAR.lat) * 111.0
    dlon = (h.lon - LASCAR.lon) * 111.0 * np.cos(np.radians(LASCAR.lat))
    return float(np.hypot(dlat, dlon))


def fetch_hotspots_24h(ahora: datetime) -> HotSpots24h:
    """Leer el FDCF de cada scan de las ultimas 24 h y quedarse con lo cercano.

    Un scan que no se pudo leer queda fuera de ``leidos``: no aporta un cero.
    """
    fin = ahora - timedelta(minutes=LATENCIA_FDCF_MIN)
    fin = fin.replace(minute=fin.minute - fin.minute % CADENCIA_MIN,
                      second=0, microsecond=0)
    pedidos = [fin - timedelta(minutes=CADENCIA_MIN * i)
               for i in range(HOT_SPOT_HORAS * 60 // CADENCIA_MIN)]
    bounds = {
        "lat_min": LASCAR.lat - 0.6, "lat_max": LASCAR.lat + 0.6,
        "lon_min": LASCAR.lon - 0.6, "lon_max": LASCAR.lon + 0.6,
    }

    def _uno(t):
        # Medio paso de tolerancia: mas lejos ya es el scan de otro pedido.
        return _safe_call(f"FDCF {t:%H:%M}", fetch_hotspots_at_time, t, bounds,
                          max_gap_s=CADENCIA_MIN * 60 / 2)

    out, vistos = HotSpots24h(esperados=len(pedidos)), set()
    with ThreadPoolExecutor(max_workers=6) as ex:
        for res in ex.map(_uno, pedidos):
            if not res or res[1] is None or res[1] in vistos:
                continue
            focos, scan_dt = res
            vistos.add(scan_dt)
            out.crater[focos.crateres.get(LASCAR.name, "sin_lectura")] += 1
            out.focos.extend((scan_dt, h) for h in focos
                             if _distancia_km(h) <= HOT_SPOT_RADIUS_KM)
    out.focos.sort(key=lambda f: (f[0], f[1].frp_mw), reverse=True)
    return out


def resumen_hotspots(d: HotSpots24h) -> str:
    """Que se puede afirmar de los hot spots, y con cuantos scans.

    El FDCF no detecta fuego bajo nube ni en pixeles que no procesa: ahi la lista
    sale vacia igual que sobre un crater frio. Solo los scans con el crater a la
    vista sostienen "sin hot spots".
    """
    if d.leidos == 0:
        return "FDCF no consultable:\nno se sabe si hubo hot spots"
    visto = d.crater[CRATER_VISTO] + d.crater[CRATER_FUEGO]
    nube = d.crater[CRATER_NUBE]
    cuenta = (f"Scans leídos: {d.leidos} de {d.esperados}. Cráter a la vista: {visto};\n"
              f"con nube: {nube}; sin procesar o sin lectura: {d.leidos - visto - nube}")
    if d.focos:
        return cuenta
    if visto == 0:
        return ("Sin dato: NOAA no vio el cráter\nen ningún scan de las 24 h.\n"
                "No se puede afirmar calma.\n\n" + cuenta)
    return ("Sin hot spots en los scans\ncon el cráter a la vista.\n\n" + cuenta)


def fila_hotspot(h: HotSpot) -> list[str]:
    """Fila de la tabla de hot spots: confianza, temperatura, potencia y distancia.

    NOAA detecta fuego sin publicar potencia ni temperatura en varias categorías;
    ahí la celda dice "no informada" y no un cero, que se leería como medición.
    """
    return [h.confidence.split(",")[0],
            f"{h.temp_k:.0f}" if h.temp_k > 0 else "no informada",
            f"{h.frp_mw:.1f}" if h.frp_informada else "no informada",
            f"{_distancia_km(h):.1f}"]


def render_pdf(out_path: Path, report_date: datetime) -> None:
    """Construye el PDF A4 de 1 pagina."""
    log.info("Bajando datos...")
    ash_img, ash_ts = fetch_latest_ash_frame()
    timeseries = fetch_24h_timeseries()
    hotspots = fetch_hotspots_24h(report_date)
    log.info("ash_img=%s | ts_points=%d | scans FDCF=%d/%d | hotspots=%d",
             "OK" if ash_img is not None else "MISSING",
             len(timeseries), hotspots.leidos, hotspots.esperados, len(hotspots.focos))

    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig = plt.figure(figsize=(8.27, 11.69))  # A4 vertical en pulgadas
    fig.suptitle(
        f"Volcán Láscar: reporte diario GOES-19\n"
        f"{report_date.strftime('%Y-%m-%d')} (UTC)",
        fontsize=14, fontweight="bold", y=0.97,
    )

    gs = fig.add_gridspec(
        nrows=4, ncols=2,
        height_ratios=[0.6, 2.5, 2.0, 1.5],
        hspace=0.45, wspace=0.25,
        left=0.08, right=0.95, top=0.92, bottom=0.05,
    )

    # ── Header info ──────────────────────────────────────────────
    ax_h = fig.add_subplot(gs[0, :])
    ax_h.axis("off")
    info = (
        f"Coordenadas: {abs(LASCAR.lat)}°S, {abs(LASCAR.lon)}°W   |   "
        f"Elevación: {LASCAR.elevation} m   |   "
        f"Región: {LASCAR.region}\n"
        f"Generado: {fmt_both_long(report_date)}\n"
        f"Dashboard NRT: {DASHBOARD_URL}"
    )
    ax_h.text(0.0, 0.5, info, fontsize=9, va="center", family="monospace")

    # ── Ash RGB ──────────────────────────────────────────────────
    ax_ash = fig.add_subplot(gs[1, 0])
    if ash_img is not None:
        ax_ash.imshow(ash_img, extent=[
            LASCAR.lon - FRAME_RADIUS_DEG, LASCAR.lon + FRAME_RADIUS_DEG,
            LASCAR.lat - FRAME_RADIUS_DEG, LASCAR.lat + FRAME_RADIUS_DEG,
        ])
        # Triángulo HUECO (markerfacecolor="none"): relleno taparía el píxel
        # del cráter, que es donde aparece la anomalía térmica. Mismo criterio
        # que dashboard.style.volcano_marker y map_helpers en PIL.
        ax_ash.plot(LASCAR.lon, LASCAR.lat, "^", markersize=10,
                    markerfacecolor="none", markeredgecolor="#ff3333",
                    markeredgewidth=1.4)
        ax_ash.set_title(f"Ash RGB, scan\n{fmt_both_long(parse_rammb_ts(ash_ts))}", fontsize=8.5)
        ax_ash.set_xlabel("Longitud", fontsize=8)
        ax_ash.set_ylabel("Latitud", fontsize=8)
        ax_ash.tick_params(labelsize=7)
    else:
        ax_ash.text(0.5, 0.5, "Sin datos\nAsh RGB", ha="center", va="center",
                    fontsize=11, color="gray")
        ax_ash.set_xticks([]); ax_ash.set_yticks([])

    # ── Hot spots tabla ──────────────────────────────────────────
    ax_hs = fig.add_subplot(gs[1, 1])
    ax_hs.axis("off")
    n_focos = len(hotspots.focos)
    mas = (f", últimas {FILAS_TABLA} de {n_focos}" if n_focos > FILAS_TABLA else "")
    ax_hs.set_title(f"Hot spots FDCF, {HOT_SPOT_HORAS} h "
                    f"(≤{HOT_SPOT_RADIUS_KM} km{mas})", fontsize=10)
    if hotspots.focos:
        rows = [["UTC", "Conf.", "T (K)", "MW", "km"]]
        for scan_dt, h in hotspots.focos[:FILAS_TABLA]:
            rows.append([f"{scan_dt:%d %H:%M}", *fila_hotspot(h)])
        tbl = ax_hs.table(cellText=rows[1:], colLabels=rows[0],
                          loc="center", cellLoc="center",
                          colWidths=[0.2, 0.17, 0.25, 0.25, 0.11])
        tbl.auto_set_font_size(False)
        tbl.set_fontsize(7)
        tbl.scale(1, 1.4)
        ax_hs.text(0.5, 0.0, resumen_hotspots(hotspots), ha="center", va="top",
                   fontsize=7.5, color="gray", transform=ax_hs.transAxes)
    else:
        ax_hs.text(0.5, 0.5, resumen_hotspots(hotspots), ha="center", va="center",
                   fontsize=8.5, color="gray")

    # ── Time series ──────────────────────────────────────────────
    ax_ts = fig.add_subplot(gs[2, :])
    avail = [p for p in timeseries if p.available]
    if avail:
        xs = [p.dt for p in avail]
        ys = [p.metric for p in avail]  # ya viene en porcentaje, 0 a 100
        # Las horas que hay de verdad: RAMMB lista a lo mas 100 scans (unas 17 h).
        horas = (timeseries[-1].dt - timeseries[0].dt).total_seconds() / 3600
        ax_ts.plot(xs, ys, "-o", markersize=3, color="#c0392b", linewidth=1.2)
        ax_ts.fill_between(xs, 0, ys, color="#c0392b", alpha=0.15)
        ax_ts.set_title(
            f"Últimas {horas:.0f} h: píxeles con color de ceniza en Ash RGB, radio 1° "
            f"({len(avail)} de {len(timeseries)} scans)",
            fontsize=10,
        )
        ax_ts.set_ylabel("% de píxeles", fontsize=9)
        ax_ts.set_xlabel("UTC", fontsize=9)
        ax_ts.tick_params(labelsize=8)
        ax_ts.grid(alpha=0.3)
        # Anotar pico
        i_max = int(np.argmax(ys))
        ax_ts.annotate(f"pico {ys[i_max]:.1f}%",
                       xy=(xs[i_max], ys[i_max]),
                       xytext=(10, 10), textcoords="offset points",
                       fontsize=8, color="#c0392b",
                       arrowprops=dict(arrowstyle="->", color="#c0392b", lw=0.8))
    else:
        ax_ts.text(0.5, 0.5, "Sin serie de tiempo disponible",
                   ha="center", va="center", fontsize=11, color="gray",
                   transform=ax_ts.transAxes)
        ax_ts.set_xticks([]); ax_ts.set_yticks([])

    # ── Footer ───────────────────────────────────────────────────
    ax_f = fig.add_subplot(gs[3, :])
    ax_f.axis("off")
    footer = (
        "Fuentes: RAMMB/CIRA (Ash RGB), NOAA NESDIS FDCF L2 (hot spots),\n"
        "        SSEC/CIMSS VOLCAT (altura: ver dashboard).\n"
        "Algoritmo Ash RGB: receta EUMETSAT (B15-B14, B14-B11, B13).\n"
        "El color de la serie no confirma ceniza: nube y suelo también lo dan.\n"
        "Sin actividad se ha medido hasta 70.3 % (8 volcanes): mirar cambios, no el nivel.\n"
        "Reporte automático: verificar en dashboard antes de decisiones operativas.\n"
        "SERNAGEOMIN: generado sin intervención humana."
    )
    ax_f.text(0.0, 0.95, footer, fontsize=7.5, va="top", family="monospace",
              color="#555")

    with PdfPages(out_path) as pp:
        pp.savefig(fig, bbox_inches="tight")
        # Metadata embebido
        d = pp.infodict()
        d["Title"] = f"Lascar reporte {report_date.strftime('%Y-%m-%d')}"
        d["Author"] = "SERNAGEOMIN, GOES Volcanic Monitor"
        d["Subject"] = "Reporte diario automatico"
        d["Keywords"] = "Lascar, GOES-19, Ash RGB, FDCF, ceniza"
        d["CreationDate"] = report_date

    plt.close(fig)
    log.info("PDF generado: %s", out_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="reports/lascar",
                    help="Directorio de salida")
    args = ap.parse_args()

    # Sin --date a proposito: ponia la fecha pedida sobre los datos de hoy.
    report_date = datetime.now(timezone.utc)

    out_path = Path(args.out_dir) / f"{report_date.strftime('%Y-%m-%d')}.pdf"
    render_pdf(out_path, report_date)


if __name__ == "__main__":
    main()
