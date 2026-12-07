r"""S36c: perfiles GFS de Chillán a las 18 UTC (15 h de Chile, centro de la franja de S35e) para primavera y verano.

Reutiliza sin cambios `h3_h7/scripts_h3/fetch_gfs.py` (NOAA noaa-gfs-bdp-pds, byte-range, caja de 10 x 10 nodos);
sólo cambia la carpeta de salida. Primavera: 01-10 a 28-11-2026 cada 3 días (la estación con pluma). Verano: 05-01 a
26-02-2026 cada 3 días (antes de la erupción de julio de 2026; la estación de la repetición S36a).
Uso: python -I s36c_gfs.py   -> D:\goes_notas\s36\s36c\gfs\gfs_YYYYmmddHH.npz
"""
import os
import sys
from datetime import datetime, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "h3_h7", "scripts_h3")))
import fetch_gfs as F  # noqa: E402

F.OUT = r"D:\goes_notas\s36\s36c\gfs"
os.makedirs(F.OUT, exist_ok=True)


def fechas():
    out = []
    for a, b in ((datetime(2026, 10, 1, 18), datetime(2026, 11, 28, 18)), (datetime(2026, 1, 5, 18), datetime(2026, 2, 26, 18))):
        d = a
        while d <= b:
            out.append(d)
            d += timedelta(days=3)
    return out


def uno(d):
    try:
        return F.bajar(d)
    except Exception as e:  # noqa: BLE001
        return d, f"FALLA {e!r}"[:150]


if __name__ == "__main__":
    # Uno por vez: con 4 hilos decodificando GRIB a la vez eccodes respondió "no definitions found" y no bajó nada
    # (06-12-2026); fetch_gfs.bajar ya paraleliza los byte-range adentro.
    for d in fechas():
        print(uno(d), flush=True)
