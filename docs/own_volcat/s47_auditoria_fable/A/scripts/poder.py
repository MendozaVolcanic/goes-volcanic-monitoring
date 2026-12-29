"""Poder de la comparación 1 del frente A (S47), calculado ANTES de abrir la prueba.

La pregunta. Si los objetos de VOLCAT cerca de Chillán fueran de verdad bocanadas que salen del cráter y
viajan con el viento de su altura, ¿con qué probabilidad la comparación 1 daría p de 0,05 o menos?

Cómo se calcula. Se simula la prueba entera muchas veces, pasando por el MISMO seguidor y la MISMA regla:
1. se sortean n días de la ventana de la prueba (14-11 a 02-12-2026) y una hora en cada uno;
2. en cada día se dibuja una pluma que sale del cráter de Chillán con el viento GFS de ese día a 3,7 km,
   más un error del modelo (normal, por componente). Dos formas: una bocanada desprendida que viaja
   entera, y una pluma que sigue pegada al cráter y se alarga. La máscara parpadea y faltan cuadros,
   como en los PNG reales. Si no alcanza a moverse 6 km en 30 min, ese día no es evaluable y se sortea otro;
3. se sigue el objeto, se evalúa con el viento de cada uno de los 19 días y se calcula el p por
   permutación, igual que en `medir.py`;
4. poder = fracción de simulaciones con p de 0,05 o menos.

Qué NO usa: ningún cuadro de VOLCAT de la prueba. Sólo el viento GFS de esas fechas, que no es ciego.

Uso, desde la raíz del repositorio:
  python docs/own_volcat/s47_auditoria_fable/A/scripts/poder.py            (tabla completa, 250 simulaciones por celda)
  python docs/own_volcat/s47_auditoria_fable/A/scripts/poder.py --fino     (n = 5, 6 y 7 del caso base, 600 por celda)
Salida: resultados/poder.json y poder.txt; con --fino, resultados/poder_fino.json y poder_fino.txt.
"""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))

import comun as C  # noqa: E402
import seguidor as S  # noqa: E402
import sintetico as X  # noqa: E402
from medir import ALFA, p_permutacion  # noqa: E402
from viento import Viento  # noqa: E402

SEMILLA = 4747
REPETICIONES = 250
N_PERM = 4000
H_BOCANADA_KM = 3.5          # el bloque de altura que VOLCAT dio casi siempre en Chillán en el ajuste (3 a 4 km)
RADIO_KM = 3.0               # objetos de unos 8 píxeles, como la mediana de los tramos de Chillán del ajuste
PARPADEO = 0.3               # la máscara pierde hasta 30 % de su radio de un cuadro a otro
FALTA_CUADRO = 0.07          # 7 % de cuadros perdidos (ajuste: 2.552 de 2.736)
DURACION_MIN = 90
ERRORES_GFS = (0.0, 2.0, 3.0)   # m/s por componente; 2 es el caso base (ver REGLA.md, sección del poder)
FRACCIONES_PLUMA = (1.0, 0.7)   # parte de los días evaluables que de verdad son pluma; el resto, objetos con rumbo al azar
ENES = (3, 4, 5, 6, 8)
FORMAS = ("bocanada", "anclada")   # desprendida que viaja entera, o pegada al cráter que se alarga


def un_dia(rng, viento, volcan, geo, dias, i, es_pluma, sigma, forma="bocanada", intentos=20):
    """Simula el día ``i`` como evaluable. Devuelve y[j] = cumple con el viento del día j, o None si en
    ``intentos`` horas sorteadas el objeto nunca alcanzó a moverse (viento muy débil todo el día)."""
    for _ in range(intentos):
        t0 = datetime.combine(dias[i], datetime.min.time()) + timedelta(minutes=10 * int(rng.integers(6, 132)))
        hw = max(H_BOCANADA_KM, volcan["elev_km"] + S.SOBRE_CRATER_KM)
        w = viento.en(volcan["lat"], volcan["lon"], hw, t0, capa_km=S.CAPA_VIENTO_KM)
        if w is None:
            continue
        if es_pluma:
            u, v = w[0] + rng.normal(0, sigma), w[1] + rng.normal(0, sigma)
        else:   # un objeto que se mueve, pero no con el viento: rumbo al azar, rapidez como la del viento
            u, v = X.uv(rng.uniform(0, 360), max(4.0, math.hypot(*w)))
        m0 = C.minuto(t0)
        minutos = [m0 + 10 * k for k in range(DURACION_MIN // 10 + 1) if rng.random() > FALTA_CUADRO]
        if forma == "anclada" and es_pluma:
            cosa = X.Anclada(salida_min=m0, u=u, v=v, h_km=H_BOCANADA_KM, parpadeo=PARPADEO)
        else:
            cosa = X.Bocanada(salida_min=m0, u=u, v=v, h_km=H_BOCANADA_KM, radio_km=RADIO_KM, parpadeo=PARPADEO)
        cuadros = X.escena(geo, volcan, [cosa], minutos, rng=rng)
        tramos = S.tramos_de_pistas(S.enlazar(cuadros), volcan["lat"], volcan["lon"], volcan["elev_km"])
        if not any(t["evaluable"] for t in tramos):
            continue      # no se movió lo suficiente: no es un día evaluable
        y = np.zeros(len(dias), bool)
        for j, otro in enumerate(dias):
            cumple = False
            for t in tramos:
                if not t["evaluable"]:
                    continue
                wj = viento.en(volcan["lat"], volcan["lon"], t["h_trabajo_km"],
                               C.hora(t["t_med"]) + timedelta(days=(otro - dias[i]).days), capa_km=S.CAPA_VIENTO_KM)
                cumple |= S.evaluar_tramo(t, wj)["cumple"]
            y[j] = cumple
        return y
    return None


def poder(viento, volcan, geo, dias, n, sigma, fraccion, rng, forma="bocanada", repeticiones=REPETICIONES):
    rechaza, hechas, s_propios, tasa_otro = 0, 0, [], []
    for r in range(repeticiones):
        filas, propios = [], []
        for i in rng.permutation(len(dias)):        # días distintos, en orden sorteado
            y = un_dia(rng, viento, volcan, geo, dias, int(i), rng.random() < fraccion, sigma, forma)
            if y is not None:
                filas.append(y); propios.append(int(i))
            if len(filas) == n:
                break
        if len(filas) < n:
            continue
        c = p_permutacion(np.array(filas), propios, n_perm=N_PERM, semilla=int(rng.integers(1 << 30)))
        rechaza += c["p"] <= ALFA
        hechas += 1
        s_propios.append(c["S"] / n); tasa_otro.append(c["tasa_con_otro_dia"])
    return {"n": n, "forma": forma, "error_gfs_ms": sigma, "fraccion_pluma": fraccion, "poder": rechaza / hechas, "simulaciones": hechas,
            "cumple_con_su_viento": float(np.mean(s_propios)), "cumple_con_otro_dia": float(np.mean(tasa_otro))}


def clima(viento, volcan, dias):
    """Cuánto se parece el viento de un día al de otro, a la misma hora, a 3,7 km sobre Chillán."""
    hw = volcan["elev_km"] + S.SOBRE_CRATER_KM
    W = np.array([[viento.en(volcan["lat"], volcan["lon"], hw, datetime.combine(d, datetime.min.time())
                             + timedelta(hours=h)) for h in range(0, 24, 3)] for d in dias])   # (día, hora, 2)
    rap = np.hypot(W[..., 0], W[..., 1])
    rum = np.degrees(np.arctan2(W[..., 0], W[..., 1])) % 360
    dif = np.abs((rum[:, None] - rum[None, :] + 180) % 360 - 180)
    raz = rap[:, None] / rap[None, :]
    par = ~np.eye(len(dias), dtype=bool)[:, :, None] & np.ones(rap.shape[1], bool)[None, None, :]
    ok = (dif <= S.TOL_RUMBO_GRADOS) & (raz >= S.RAZON_RAPIDEZ[0]) & (raz <= S.RAZON_RAPIDEZ[1])
    return {"rapidez_ms_pct10_50_90": [float(x) for x in np.percentile(rap, [10, 50, 90])],
            "viento_bajo_3_3_ms": float((rap < 3.3).mean()),
            "otro_dia_mismo_rumbo_y_rapidez": float(ok[par].mean()),
            "otro_dia_mismo_rumbo": float((dif <= S.TOL_RUMBO_GRADOS)[par].mean())}


def fino(repeticiones=600):
    """Las celdas que deciden el mínimo de días (caso base, n = 5, 6 y 7), con más simulaciones."""
    geo, volcanes = C.georef()
    volcan, viento, dias = volcanes[C.CHILLAN], Viento.cargar(), C.dias("prueba")
    rng = np.random.default_rng(SEMILLA + 1)
    tabla, lineas = [], [f"Caso base (error GFS 2 m/s, todos los días pluma), {repeticiones} simulaciones por celda:"]
    for fo in FORMAS:
        for n in (5, 6, 7):
            r = poder(viento, volcan, geo, dias, n, 2.0, 1.0, rng, forma=fo, repeticiones=repeticiones)
            ee = math.sqrt(r["poder"] * (1 - r["poder"]) / r["simulaciones"])
            r["error_estandar"] = ee
            tabla.append(r)
            lineas.append(f"  {fo:8s} | n = {n} | poder {r['poder']:.3f} +- {ee:.3f}")
            print(lineas[-1], flush=True)
    json.dump({"tabla": tabla, "repeticiones": repeticiones, "semilla": SEMILLA + 1},
              open(C.RESULTADOS / "poder_fino.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(C.RESULTADOS / "poder_fino.txt", "w", encoding="utf-8").write("\n".join(lineas) + "\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--fino":
        fino()
        sys.exit()
    geo, volcanes = C.georef()
    volcan = volcanes[C.CHILLAN]
    viento = Viento.cargar()
    dias = C.dias("prueba")
    rng = np.random.default_rng(SEMILLA)
    lineas = []

    def di(s=""):
        print(s, flush=True); lineas.append(s)

    cl = clima(viento, volcan, dias)
    di("Viento GFS a 3,7 km sobre Chillán, 14-11 a 02-12-2026 (cada 3 h):")
    di(f"  rapidez percentiles 10, 50 y 90: {cl['rapidez_ms_pct10_50_90'][0]:.1f}, {cl['rapidez_ms_pct10_50_90'][1]:.1f} y "
       f"{cl['rapidez_ms_pct10_50_90'][2]:.1f} m/s; bajo 3,3 m/s (no mueve 6 km en 30 min): {cl['viento_bajo_3_3_ms']:.0%}")
    di(f"  el viento de OTRO día, a la misma hora, queda dentro de 45° y entre 0,4 y 2 veces la rapidez: "
       f"{cl['otro_dia_mismo_rumbo_y_rapidez']:.0%} de los pares (sólo el rumbo: {cl['otro_dia_mismo_rumbo']:.0%})")
    tabla = []
    di("\nPoder de la comparación 1 (p <= 0,05 por permutación), por número de días evaluables:")
    di("  forma    |  n | error GFS | parte pluma | poder | cumple con su viento | cumple con el de otro día")
    casos = [(fo, sg, 1.0) for fo in FORMAS for sg in ERRORES_GFS] + [(fo, 2.0, fr) for fo in FORMAS
                                                                      for fr in FRACCIONES_PLUMA if fr < 1]
    for fo, sg, fr in casos:
        for n in ENES:
            r = poder(viento, volcan, geo, dias, n, sg, fr, rng, forma=fo)
            tabla.append(r)
            di(f"  {fo:8s} | {n:2d} | {sg:3.0f} m/s   | {fr:4.0%}        | {r['poder']:.2f}  | {r['cumple_con_su_viento']:.2f}"
               f"                 | {r['cumple_con_otro_dia']:.2f}")
    C.RESULTADOS.mkdir(exist_ok=True)
    json.dump({"clima": cl, "tabla": tabla, "repeticiones": REPETICIONES, "semilla": SEMILLA},
              open(C.RESULTADOS / "poder.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(C.RESULTADOS / "poder.txt", "w", encoding="utf-8").write("\n".join(lineas) + "\n")
