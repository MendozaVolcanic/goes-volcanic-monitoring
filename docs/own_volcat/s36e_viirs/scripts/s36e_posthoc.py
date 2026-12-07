r"""S36e post hoc (escrito después de ver el control fino §7; no cambia ningún rótulo).

(1) En 2025 (sin pluma), ¿qué rango tiene el sector 180-225° de Chillán entre sus 12 rotaciones? Si cae entre los dos
    más fríos a menudo, el frío al S en los días con verdad fina es costumbre del lugar, no pluma.
(2) Antuco en las mismas cuatro pasadas del 25-10 y 08-11: si su sector S también está frío, es regional (nieve o
    meteorología), no de Chillán.
(3) A′ medio en una franja de 3 km de ancho a lo largo del viento GFS (3 a 15 km) contra la misma franja girada, en
    las cuatro pasadas, para Chillán y Antuco.
Uso: python -I -B s36e_posthoc.py -> resultados/s36e_posthoc.json
"""
import json
import os
import sys
from datetime import datetime

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s36e_medir as M  # noqa: E402

RES = os.path.join(os.path.dirname(AQUI), "resultados")
FECHAS = ("2026-10-25", "2026-11-08")


def rotaciones(A, r, az, rmin=3, rmax=15):
    vals = []
    for k in range(12):
        a0 = (180.0 + 30.0 * k) % 360
        m = (r >= rmin) & (r <= rmax) & np.isfinite(A) & (M.angdif(az, a0 + 22.5) <= 22.5)
        vals.append(float(A[m].mean()) if m.sum() >= 30 else np.nan)
    return vals


def franja(A, x, y, th, ancho=1.5, rmin=3, rmax=15):
    ux, uy = np.sin(np.radians(th)), np.cos(np.radians(th))
    a = x * ux + y * uy
    p = np.abs(-x * uy + y * ux)
    m = (a >= rmin) & (a <= rmax) & (p <= ancho) & np.isfinite(A)
    return float(A[m].mean()) if m.sum() >= 15 else np.nan


def main():
    out = {}
    for volcan in ("chillan", "antuco"):
        meta, c = M.cargar_cubo(volcan)
        u, info = M.utiles(meta, c)
        A, reg = M.anomalia(meta, c, u)
        rangos = []
        for i, (_, t) in enumerate(meta):
            if t.year == 2025 and u[i] and reg[i]:
                r, az = M.geometria_pasada(c, i)
                v = rotaciones(A[i], r, az)
                if np.isfinite(v[0]):
                    rangos.append(int(1 + np.sum(np.array(v[1:]) < v[0])))
        rangos = np.array(rangos)
        res = {"2025_pasadas": int(len(rangos)), "2025_frac_rango_1_o_2": float(np.mean(rangos <= 2)),
               "2025_rango_mediano": float(np.median(rangos)), "fino": []}
        for i, (plat, t) in enumerate(meta):
            if f"{t:%Y-%m-%d}" not in FECHAS:
                continue
            r, az = M.geometria_pasada(c, i)
            x, y = M.corregidas(c, i)
            th, V = M.viento("2026", datetime(t.year, t.month, t.day), t.hour + t.minute / 60.0, volcan)
            v = rotaciones(A[i], r, az)
            fr = franja(A[i], x, y, th)
            giros = [franja(A[i], x, y, th + g) for g in range(30, 360, 30)]
            res["fino"].append({"plat": plat, "hora": f"{t:%Y-%m-%d %H:%M}", "usable": bool(u[i] and reg[i]),
                                "sector_180_225": v[0], "rango_de_12": int(1 + np.sum(np.array(v[1:]) < v[0])),
                                "viento_hacia": float(th), "franja_viento": fr,
                                "franja_rango_de_12": int(1 + np.sum(np.array(giros) < fr)) if np.isfinite(fr) else None,
                                "franja_giros": giros})
        out[volcan] = res
        print(volcan, {k: v for k, v in res.items() if k != "fino"}, flush=True)
        for f in res["fino"]:
            print("  ", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items() if k != "franja_giros"})
    with open(os.path.join(RES, "s36e_posthoc.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
