r"""S35e (vía V2), paso 0 del criterio (criterio_2026-12-06.md §5): ¿hay días con viento de otros rumbos? Sólo viento
GFS: no lee GOES.

Por qué: la prueba compara el lado a sotavento con el de barlovento contra el viento de otros días. Si casi todos los
días el viento sopla hacia el SE, no hay rotación que medir y la prueba no puede decidir; eso se sabe antes de abrir
GOES. Usa s34d_medir.viento_cubo sin cambios (capa de 650 a 550 hPa, lineal entre las horas 12, 15, 18 y 21 UTC);
para Antuco y Longaví, la misma función con el punto de su cumbre.

Uso: python -I -B s35e_paso0.py   (escribe resultados/s35e_paso0.json)
"""
import json
import math
import os
import sys
from datetime import datetime, timedelta

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
OV = os.path.abspath(os.path.join(AQUI, "..", ".."))
RES = os.path.join(os.path.dirname(AQUI), "resultados")
sys.path.insert(0, os.path.join(OV, "s34d_sotavento", "scripts"))
import s34d_medir as D  # noqa: E402

FRANJA = list(range(78, 127))                       # 13:00 a 21:00 UTC
V_MIN, MIN_CUADROS, MIN_DIAS, MIN_FUERA = 3.0, 6, 25, 8
SE = (90.0, 180.0)
EXCLUIR = {"2026-10-25", "2026-11-08"}              # decisión del 03-12: nada nuevo sobre esas dos mañanas
SITIOS = {"chillan": D.C29.CRATER, "antuco": (-37.41, -71.35), "longavi": (-36.19, -71.16)}
ANIOS = {"2025": (D.GFS25, datetime(2025, 9, 21), 62), "2026": (D.GFS26, datetime(2026, 9, 21), 65)}


def viento_sitio(carpeta, t0, nd, la, lo):
    orig = D.leer_gfs
    D.leer_gfs = lambda c, h, la0=la, lo0=lo: orig(c, h, la0, lo0)
    try:
        return D.viento_cubo(carpeta, t0, nd)
    finally:
        D.leer_gfs = orig


def cuadrante(th):
    return ["N", "NE", "E", "SE", "S", "SO", "O", "NO"][int(((th + 22.5) % 360) // 45)]


def main():
    out = {"criterio": "criterio_2026-12-06.md", "umbral": {"V_min_m_s": V_MIN, "min_cuadros_dia": MIN_CUADROS,
                                                            "min_dias": MIN_DIAS, "min_fuera_SE": MIN_FUERA}}
    for anio, (carpeta, t0, nd) in ANIOS.items():
        for sitio, (la, lo) in SITIOS.items():
            TH, SP, faltan = viento_sitio(carpeta, t0, nd, la, lo)
            dias = []
            for d in range(nd):
                f = f"{t0 + timedelta(days=d):%Y-%m-%d}"
                if f in EXCLUIR:
                    continue
                th, sp = TH[d, FRANJA], SP[d, FRANJA]
                ok = np.isfinite(th) & (sp >= V_MIN)
                if ok.sum() < MIN_CUADROS:
                    continue
                u = (sp[ok] * np.sin(np.radians(th[ok]))).mean()
                v = (sp[ok] * np.cos(np.radians(th[ok]))).mean()
                r = math.degrees(math.atan2(u, v)) % 360
                dias.append({"dia": f, "cuadros": int(ok.sum()), "rumbo": round(r, 1), "rapidez": round(math.hypot(u, v), 1)})
            fuera = [x for x in dias if not (SE[0] <= x["rumbo"] <= SE[1])]
            cuad = {}
            for x in dias:
                cuad[cuadrante(x["rumbo"])] = cuad.get(cuadrante(x["rumbo"]), 0) + 1
            out[f"{sitio} {anio}"] = {"horas_gfs_faltantes": int(faltan), "dias_con_viento": len(dias),
                                      "dias_fuera_SE": len(fuera), "por_cuadrante": cuad,
                                      "rumbos_fuera_SE": [(x["dia"], x["rumbo"]) for x in fuera], "dias": dias}
            print(sitio, anio, "días con viento", len(dias), "fuera del SE", len(fuera), cuad, flush=True)
    ch26, ch25 = out["chillan 2026"], out["chillan 2025"]
    pasa = all(x["dias_con_viento"] >= MIN_DIAS and x["dias_fuera_SE"] >= MIN_FUERA for x in (ch26, ch25))
    out["paso0"] = "PASA" if pasa else "NO DECIDIBLE (pocos rumbos)"
    print("PASO 0:", out["paso0"], flush=True)
    os.makedirs(RES, exist_ok=True)
    with open(os.path.join(RES, "s35e_paso0.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
