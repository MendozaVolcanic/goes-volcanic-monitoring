r"""S32c: constantes de Nevados de Chillán. La geometría y las utilidades son las de S32b
(`s32b_comun`, misma rama), sin cambios.

Volcán: ficha GVP 357070 (lat -36,868, lon -71,378, cota 3212 m). Sector VOLCAT: Chile_Central_2_km
(el que usa el dashboard para Chillán, `resolve_volcat_sector`).
"""
from __future__ import annotations

import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
S32B = AQUI.parents[1] / "s32b_otros_volcanes" / "scripts"
sys.path.insert(0, str(S32B))
import s32b_comun as K  # noqa: E402,F401  (se reexporta)

NOTAS = Path(r"D:\goes_notas\s32\s32c")
VOLCAT = NOTAS / "volcat"
L1B = NOTAS / "l1b"
CLAVE = "chillan"
NOMBRE, GVP, LAT, LON, COTA, SECTOR = "Nevados de Chillán", 357070, -36.868, -71.378, 3212, "Chile_Central_2_km"

# PNG de Chile_Central_2_km ya cosechados por sesiones anteriores (bajados de SSEC sin modificar). Se reúsan
# por nombre de cuadro en vez de volver a bajarlos.
PREVIOS = [Path(r"D:\goes_notas\s22\volcat_png\Chile_Central_2_km\frames"),
           Path(r"D:\goes_notas\s23\volcat_png\Chile_Central_2_km\frames"),
           Path(r"D:\goes_notas\volcat_validacion_copia_2026-11-21\Chile_Central_2_km\frames")]
