r"""S34d: viento GFS 1,0 grado de 2024 (21-09 a 21-11, 12, 15, 18 y 21 UTC) para FA24, que es informativo.

Por qué: la regla de S34d elige los píxeles a sotavento con el viento del GFS; para aplicarla fuera de muestra en 2024
hace falta el mismo viento. Usa el descargador de S27a sin cambiarlo, sólo con otra carpeta de salida (no se escribe en
la carpeta de S27a). Cajas chicas de 4 x 4 puntos, unos 4 KB por hora.
Uso: python -I -B s34d_viento24.py
"""
import os
import sys
from datetime import datetime, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "s27a_noche_causa", "scripts"))
import s27a_viento as V  # noqa: E402

V.OUT = r"D:\goes_notas\s34\s34d_gfs24"
T0, ND, HORAS = datetime(2024, 9, 21), 62, (12, 15, 18, 21)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(V.OUT, exist_ok=True)
    import s3fs
    s3 = s3fs.S3FileSystem(anon=True)
    fallas = 0
    for d in range(ND):
        for hh in HORAS:
            h = T0 + timedelta(days=d, hours=hh)
            for intento in range(3):
                try:
                    print(h, V.bajar(h, s3), flush=True)
                    break
                except Exception as e:  # noqa: BLE001
                    if intento == 2:
                        fallas += 1
                        print(h, "FALLA", repr(e), flush=True)
    print("fin, fallas", fallas, flush=True)
