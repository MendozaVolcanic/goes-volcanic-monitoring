"""¿La app responde y los datos siguen llegando? Sale con error si no.

Lo corre `.github/workflows/keepalive_hf.yml`. Por qué existe: el keepalive
terminaba en verde aunque la app diera HTTP 500, y ningún paso miraba la edad
de lo publicado, así que una caída sólo se notaba abriendo el dashboard. Un job
en rojo es el aviso; no agrega correos, claves ni servicios.

Sólo biblioteca estándar: corre sin instalar nada.

Uso: python scripts/revisar_vigencia.py app|datos
"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

APP = "https://mendozavolcanic-goes-volcanic-monitoring.hf.space"
REPO = "MendozaVolcanic/goes-volcanic-monitoring"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/data"
REL = f"https://github.com/{REPO}/releases/download"

# Los flujos declaran 10 min o 1 h, pero GitHub los atrasa: en las 60 corridas
# del 06 al 25-dic-2026 la mediana entre una y otra fue 6 h y el hueco mayor
# 21,5 h. Con 24 h el aviso marca una serie detenida y no el atraso habitual,
# que dejaría el job siempre en rojo.
LIMITE_H = 24.0
FUENTES = {
    "FRP (hot spots)": (f"{RAW}/frp_timeline.json",
                        lambda d: max(s["t"] for s in d["scans"])),
    "Calor nocturno": (f"{RAW}/calor_nocturno.json",
                       lambda d: d["ultimo_cuadro_utc"]),
    "GeoColor hi-res": (f"{REL}/hires-rolling/manifest.json",
                        lambda d: d["scan_dt_iso"]),
    "Caché de loops": (f"{REL}/animations-rolling/manifest.json",
                       lambda d: d["updated_utc"]),
}


def pedir(url: str, timeout: float = 60) -> tuple[int, bytes]:
    """(código HTTP, cuerpo). 0 si no hubo respuesta."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception as e:
        print(f"  sin respuesta: {type(e).__name__}")
        return 0, b""


def app_responde(intentos: int = 8, espera_s: float = 30) -> bool:
    """La app da 200 y su chequeo interno dice "ok".

    Se reintenta porque el Space gratuito duerme y al despertar contesta 503
    por unos minutos: eso es normal, seguir así después de 4 min no.
    """
    for i in range(1, intentos + 1):
        portada, _ = pedir(APP)
        salud, cuerpo = pedir(f"{APP}/_stcore/health")
        print(f"intento {i}: portada HTTP {portada}, salud HTTP {salud}")
        if portada == 200 and salud == 200 and cuerpo.strip() == b"ok":
            return True
        if i < intentos:
            time.sleep(espera_s)
    return False


def a_utc(texto: str) -> datetime:
    dt = datetime.fromisoformat(texto.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def datos_vencidos(ahora: datetime, limite_h: float = LIMITE_H) -> list[str]:
    """Una línea por fuente vieja o ilegible. No poder leerla también cuenta:
    no saber la edad de un dato no es que esté al día."""
    malas = []
    for nombre, (url, hora_de) in FUENTES.items():
        codigo, cuerpo = pedir(url)
        try:
            if codigo != 200:
                raise ValueError(f"HTTP {codigo}")
            edad_h = (ahora - a_utc(hora_de(json.loads(cuerpo)))).total_seconds() / 3600
        except Exception as e:
            malas.append(f"{nombre}: no se pudo leer su hora ({e!r})")
            continue
        print(f"{nombre}: {edad_h:.1f} h")
        if edad_h > limite_h:
            malas.append(f"{nombre}: último dato de hace {edad_h:.0f} h "
                         f"(límite {limite_h:.0f} h)")
    return malas


def main(que: str) -> int:
    if que == "app":
        errores = [] if app_responde() else [
            "La app no responde bien después de varios intentos."]
    elif que == "datos":
        errores = datos_vencidos(datetime.now(timezone.utc))
    else:
        raise SystemExit(f"uso: app|datos (llegó {que!r})")
    for e in errores:
        print(f"::error::{e}")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ""))
