"""Reloj externo: lanza los flujos casi en tiempo real que GitHub no agenda.

Por qué existe: GitHub ejecuta unas 5 corridas al día de las 144 que declaran
los cron `*/10` de este repo (medido en el remoto, 18 al 20-dic-2026), con
huecos de 3 a 6 h. GOES-19 entrega un disco completo cada 10 min, así que el
panel queda horas atrás. cron-job.org llama a `reloj.yml` cada 10 min y este
script decide, flujo por flujo, si corresponde lanzarlo.

Regla para no gastar ni cancelar nada: un flujo se lanza sólo si no tiene
ninguna corrida en curso o en espera (lanzar encima reemplazaría su corrida
pendiente, porque GitHub guarda una sola en espera por grupo de concurrencia)
y si su última corrida, de cualquier origen, empezó hace al menos su
intervalo. Así el `schedule` de GitHub sigue de respaldo sin duplicar trabajo.

Sólo usa la biblioteca estándar. Variables: GH_TOKEN, GITHUB_REPOSITORY, RAMA,
SOLO_PROBAR ("true" decide e informa sin lanzar).
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

# Flujo -> intervalo mínimo entre corridas. 10 min menos un margen, porque el
# reloj externo también tiene unos segundos de juego; la animación es horaria.
FLUJOS: dict[str, timedelta] = {
    "frp_timeline.yml": timedelta(minutes=8),
    "calor_nocturno.yml": timedelta(minutes=8),
    "hires_visible_cache.yml": timedelta(minutes=8),
    "animation_cache.yml": timedelta(minutes=55),
}

ACTIVOS = {"queued", "in_progress", "waiting", "pending", "requested"}


def decidir(corridas: list[dict], ahora: datetime, intervalo: timedelta) -> tuple[bool, str]:
    """Devuelve (lanzar, motivo) a partir de las corridas recientes del flujo."""
    for c in corridas:
        if c.get("status") in ACTIVOS:
            return False, f"ya hay una corrida {c['status']} (#{c.get('id')})"
    if not corridas:
        return True, "sin corridas previas"
    ultima = max(
        datetime.fromisoformat(c["created_at"].replace("Z", "+00:00")) for c in corridas
    )
    edad = ahora - ultima
    if edad < intervalo:
        return False, f"la última empezó hace {int(edad.total_seconds() // 60)} min"
    return True, f"la última empezó hace {int(edad.total_seconds() // 60)} min"


def _api(metodo: str, ruta: str, cuerpo: dict | None = None) -> dict | None:
    req = urllib.request.Request(
        f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{ruta}",
        method=metodo,
        data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
        headers={
            "Authorization": f"Bearer {os.environ['GH_TOKEN']}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        datos = r.read()
    return json.loads(datos) if datos else None


def main() -> int:
    rama = os.environ.get("RAMA", "main")
    probar = os.environ.get("SOLO_PROBAR", "false").lower() == "true"
    ahora = datetime.now(timezone.utc)
    fallas = 0
    for flujo, intervalo in FLUJOS.items():
        try:
            corridas = _api("GET", f"actions/workflows/{flujo}/runs?per_page=10")["workflow_runs"]
            lanzar, motivo = decidir(corridas, ahora, intervalo)
            if lanzar and not probar:
                _api("POST", f"actions/workflows/{flujo}/dispatches", {"ref": rama})
            accion = ("lanzaría" if probar else "lanzado") if lanzar else "omitido"
            print(f"::notice::{flujo}: {accion}, {motivo}")
        except Exception as e:  # un flujo caído no debe frenar a los demás
            fallas += 1
            print(f"::warning::{flujo}: error al consultar o lanzar: {e}")
    # Rojo si falla cualquiera: en verde nadie lee el aviso, y la serie detenida
    # recién la nota `revisar_vigencia.py` a las 24 h.
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
