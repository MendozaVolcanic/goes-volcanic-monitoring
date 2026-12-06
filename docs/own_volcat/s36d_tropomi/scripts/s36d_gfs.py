r"""S36d: viento GFS 1 grado de las horas que la caché de S27a no tiene (criterio.md, sección Datos).

Por qué: S35e usó la caché de S27a (2026-09-21 a 2026-11-24). Para comparar el rumbo de TROPOMI con el GFS en toda
la ventana de 2026 faltan del 01 al 20-09 y del 25-11 al 01-12. Se usa el descargador de S27a sin cambios
(s27a_viento.bajar: mismo archivo noaa-gfs-bdp-pds, mismos niveles), sólo con la carpeta de salida cambiada a
D:\goes_notas\s36\s36d\gfs. Sólo las horas 15, 18 y 21 UTC, que rodean el paso de TROPOMI (17:30 a 20:00 UTC).

Uso: python -I s36d_gfs.py
"""
import os
import sys
from datetime import datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "s27a_noche_causa", "scripts"))
import s27a_viento as V  # noqa: E402

S27A = V.OUT
V.OUT = r"D:\goes_notas\s36\s36d\gfs"
HORAS = (15, 18, 21)
DIAS = [datetime(2026, 9, 1) + timedelta(days=d) for d in range(20)] + \
       [datetime(2026, 11, 25) + timedelta(days=d) for d in range(7)]

if __name__ == "__main__":
    os.makedirs(V.OUT, exist_ok=True)
    for d in DIAS:
        for hh in HORAS:
            h = d + timedelta(hours=hh)
            if os.path.exists(os.path.join(S27A, f"gfst1_{h:%Y%m%d%H}.npz")):
                print(h, "en S27a")
                continue
            try:
                print(h, V.bajar(h), flush=True)
            except Exception as e:
                print(h, "ERROR", type(e).__name__, str(e)[:150], flush=True)
