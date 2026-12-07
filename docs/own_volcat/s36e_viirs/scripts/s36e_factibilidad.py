r"""S36e paso 1, factibilidad: cuántas pasadas VIIRS hay sobre Chillán, a qué hora y con qué ángulo de vista.

No mide la pluma: sólo lista gránulos en CMR (ventanas completas de 2025 y 2026, las de S35e) y lee la geolocalización
de una semana de cada año (ángulo cenital del sensor en el cráter y separación entre píxeles).

Uso: python -I -B s36e_factibilidad.py   -> resultados/s36e_factibilidad.json
"""
import json
import os
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s36e_comun as C  # noqa: E402

RES = os.path.join(os.path.dirname(AQUI), "resultados")
VENTANAS = {"2025": (datetime(2025, 9, 21), datetime(2025, 11, 22)),
            "2026": (datetime(2026, 9, 21), datetime(2026, 11, 25))}
SEMANA = {"2025": (datetime(2025, 10, 1), datetime(2025, 10, 8)),
          "2026": (datetime(2026, 10, 1), datetime(2026, 10, 8))}


def una(p):
    try:
        o = C.leer_pasada(p, solo_geo=True)
    except Exception as e:  # noqa: BLE001
        return {"plat": p["plat"], "t": p["t"], "error": repr(e)[:200]}
    if o is None:
        return {"plat": p["plat"], "t": p["t"], "fuera": True}
    i, j = o["fila_crater"] - o["fila0"], o["col_crater"] - o["col0"]
    sc, tr = C.pixel_km(o)
    return {"plat": p["plat"], "t": p["t"], "vza": round(float(o["sensor_zenith"][i, j]), 1),
            "vaz": round(float(o["sensor_azimuth"][i, j]), 1), "sza": round(float(o["solar_zenith"][i, j]), 1),
            "px_barrido_km": round(sc, 3), "px_paso_km": round(tr, 3), "forma": list(o["lat"].shape),
            "toca_borde": o["toca_borde"]}


def main():
    out = {"conteo": {}, "muestra": []}
    for anio, (t0, t1) in VENTANAS.items():
        por = defaultdict(list)
        for plat in C.PLATAFORMAS:
            for p in C.pasadas(plat, t0, t1):
                por[(plat, p["dn"])].append(p["t"])
        dias = (t1 - t0).days
        out["conteo"][anio] = {f"{k[0]}_{k[1]}": {"n": len(v), "por_dia": round(len(v) / dias, 2),
                                                   "horas_utc": sorted(Counter(x[11:13] for x in v).items()),
                                                   "primera": min(v), "ultima": max(v)} for k, v in por.items()}
        print(anio, {k: (v["n"], v["por_dia"], v["primera"][:10], v["ultima"][:10])
                     for k, v in out["conteo"][anio].items()}, flush=True)

    tareas = []
    for anio, (t0, t1) in SEMANA.items():
        for plat in C.PLATAFORMAS:
            tareas += [p for p in C.pasadas(plat, t0, t1) if p["dn"] == "DAY"]

    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(una, tareas):
            out["muestra"].append(r)
            print(r, flush=True)
    os.makedirs(RES, exist_ok=True)
    with open(os.path.join(RES, "s36e_factibilidad.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
