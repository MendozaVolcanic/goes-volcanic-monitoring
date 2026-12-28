"""Perfil del viento GFS sobre un volcán a horas dadas (frente A, S47). Sirve para ver si ALGÚN nivel
explica el movimiento de un objeto, no sólo el nivel que fija la regla.

Uso, desde la raíz del repositorio:
  python docs/own_volcat/s47_auditoria_fable/A/scripts/perfil_viento.py "Nevados de Chillan" 2026-10-28T22:55 2026-11-10T23:30
Rumbo = hacia dónde va el aire. Capa de 1 km centrada en cada altura, igual que la regla.
"""
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import comun as C  # noqa: E402
from viento import Viento, rumbo_rapidez  # noqa: E402

if __name__ == "__main__":
    _, volcanes = C.georef()
    v, w = volcanes[sys.argv[1]], Viento.cargar()
    for txt in sys.argv[2:]:
        t = datetime.strptime(txt, "%Y-%m-%dT%H:%M")
        fila = []
        for z in (3.2, 3.7, 4.5, 5.5, 6.5, 7.5, 9.0, 10.5):
            r, s = rumbo_rapidez(*w.en(v["lat"], v["lon"], z, t))
            fila.append(f"{z:.1f} km: {r:3.0f}° {s:4.1f} m/s")
        print(f"{sys.argv[1]} {txt} UTC | " + " | ".join(fila))
