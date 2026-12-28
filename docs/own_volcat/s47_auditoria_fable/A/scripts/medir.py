"""Mide la regla del frente A (S47) en una etapa: Nevados de Chillán, los 19 controles y el nulo de viento.

Qué hace, en orden:
1. lee los objetos guardados de la etapa, los enlaza en pistas y saca los tramos de 30 min de cada volcán;
2. a cada tramo que se mueve le pone el viento GFS de su altura, a su hora y sobre su volcán;
3. comparación 1: días de Chillán que cumplen con su propio viento, contra el viento de otro día
   (permutación de los días de la etapa);
4. comparación 2: porcentaje de volcán-días de control en que la regla se cumple.
La comparación 3 (cámaras) está en `camaras.py`, porque sus cifras son internas.

Candado. `--etapa prueba` abre la lectura del 14-11 al 02-12-2026 y se corre UNA vez, después de que
la coordinadora suba el congelamiento. Este guion se niega si la regla no está en git o cambió después.

Uso, desde la raíz del repositorio:
  python docs/own_volcat/s47_auditoria_fable/A/scripts/medir.py --etapa ajuste
  python docs/own_volcat/s47_auditoria_fable/A/scripts/medir.py --etapa ajuste --rotular   (después de camaras.py)
Salida: resultados/medir_<etapa>.json y .txt (agregados) y D:/goes_notas/s47/A/tramos_<etapa>.csv (detalle).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))

import comun as C  # noqa: E402
import seguidor as S  # noqa: E402
from viento import Viento, rumbo_rapidez  # noqa: E402

N_PERM = 20000
SEMILLA = 47
ALFA = 0.05
TOPE_CONTROL = 0.01       # la regla puede cumplirse a lo más en 1 % de los volcán-días de control
DIAS_MIN = 5              # menos días evaluables que esto en la prueba es SIN PODER (CRITERIO_A.md)
PODER_MIN = 0.80          # poder mínimo para que un negativo cuente (CRITERIO_A.md)


def con_viento(tramos, volcan, viento, desfase_dias=0):
    """Evalúa los tramos de un volcán con el viento GFS de su altura, corrido ``desfase_dias`` días."""
    out = []
    for t in tramos:
        w = None
        if t["evaluable"]:
            w = viento.en(volcan["lat"], volcan["lon"], t["h_trabajo_km"],
                          C.hora(t["t_med"]) + timedelta(days=desfase_dias), capa_km=S.CAPA_VIENTO_KM)
        r = S.evaluar_tramo(t, w)
        r["viento_uv"] = w
        out.append(r)
    return out


def matriz_dias(tramos, volcan, viento, dias):
    """y[i, j] = 1 si el día evaluable i cumple la regla con el viento del día j de la etapa (misma hora).

    Devuelve (días evaluables, y). La diagonal "propia" es la columna del mismo día."""
    ev = sorted({t["dia"] for t in tramos if t["evaluable"]})
    y = np.zeros((len(ev), len(dias)), bool)
    for i, d in enumerate(ev):
        del_dia = [t for t in tramos if t["dia"] == d]
        for j, otro in enumerate(dias):
            res = con_viento(del_dia, volcan, viento, desfase_dias=(otro - d).days)
            y[i, j] = S.resumen_del_dia(res)["cumple"]
    return ev, y


def p_permutacion(y, propios, n_perm=N_PERM, semilla=SEMILLA):
    """Comparación 1. ``y``: días evaluables por días de la etapa; ``propios``: columna propia de cada fila.

    Estadístico: número de días evaluables que cumplen con su propio viento. Nulo: se barajan los días
    de la etapa y cada día evaluable recibe el viento del día que le tocó (a la misma hora). p de una
    cola = (1 + veces que el barajado iguala o supera lo observado) / (1 + barajados).
    """
    y = np.asarray(y, bool)
    n, m = y.shape
    if n == 0:
        return {"S": 0, "n": 0, "p": None, "esperado_nulo": None}
    s_obs = int(y[np.arange(n), propios].sum())
    rng = np.random.default_rng(semilla)
    perm = np.argsort(rng.random((n_perm, m)), axis=1)          # una permutación de los m días por fila
    s_nulo = y[np.arange(n)[None, :], perm[:, propios]].sum(1)
    return {"S": s_obs, "n": n, "p": float((1 + (s_nulo >= s_obs).sum()) / (1 + n_perm)),
            "esperado_nulo": float(s_nulo.mean()),
            "tasa_con_otro_dia": float(np.mean([y[i, [j for j in range(m) if j != propios[i]]].mean() for i in range(n)]))}


def rotulo(n_evaluables, p1, tasa_control, poder1, p3=None, poder3=None) -> dict:
    """Rótulo de CRITERIO_A.md a partir de los números de la prueba. PURA.

    - SIN PODER: menos de 5 días evaluables, o poder de la comparación 1 menor que 0,80.
    - NO DISTINGUE: falla la comparación 1 (p > 0,05) o la 2 (más de 1 % de los volcán-días de control).
    - La fila 3 (cámaras) lleva su propio poder: con menos de 0,80, o sin salidas que comparar, es SIN PODER
      y no confirma nada, salga el p que salga.
    - CUMPLE: las tres. VIAJA CON EL VIENTO, SIN CONFIRMAR: la 1 y la 2, sin la 3.
    """
    if poder3 is None or p3 is None or poder3 < PODER_MIN:
        fila3 = "SIN PODER"
    else:
        fila3 = "CUMPLE" if p3 <= ALFA else "NO CUMPLE"
    if n_evaluables < DIAS_MIN or poder1 is None or poder1 < PODER_MIN:
        return {"rotulo": "SIN PODER", "fila3": fila3}
    if p1 is None or p1 > ALFA or tasa_control > TOPE_CONTROL:
        return {"rotulo": "NO DISTINGUE", "fila3": fila3}
    return {"rotulo": "CUMPLE" if fila3 == "CUMPLE" else "VIAJA CON EL VIENTO, SIN CONFIRMAR", "fila3": fila3}


def linea_tramo(r) -> str:
    """Un tramo que se mueve, en una línea: qué hizo el objeto, qué viento había y qué dijo la regla."""
    w = r["viento_uv"]
    rw, vw = rumbo_rapidez(*w) if w else (float("nan"), float("nan"))
    return (f"    {C.hora(r['t_ini']):%H:%M} a {C.hora(r['t_fin']):%H:%M}  objeto {r['rumbo']:3.0f}° a {r['rapidez_ms']:4.1f} m/s"
            f" | viento a {r['h_trabajo_km']:.1f} km {rw:3.0f}° a {vw:4.1f} m/s | pasa a {r['paso_crater_km']:4.1f} km"
            f" del cráter, salida {C.hora(r['salida_min']):%H:%M} | {r['motivo']}")


def poder_de(tabla, n, **filtro):
    """Poder de la fila de ``tabla`` con el mayor n que no pase de ``n`` (el poder crece con n: es
    prudente). None si la tabla no llega tan abajo."""
    filas = [f for f in tabla if all(f[k] == v for k, v in filtro.items())]
    clave = "n" if filas and "n" in filas[0] else "dias_con_salida"
    abajo = [f for f in filas if f[clave] <= n]
    return max(abajo, key=lambda f: f[clave])["poder"] if abajo else None


def rotular(etapa: str):
    """Junta los resultados ya escritos de la etapa y da el rótulo de CRITERIO_A.md."""
    m = json.load(open(C.RESULTADOS / f"medir_{etapa}.json", encoding="utf-8"))
    cam = json.load(open(C.RESULTADOS / f"camaras_{etapa}.json", encoding="utf-8"))["regla_completa"]
    p1t = json.load(open(C.RESULTADOS / "poder.json", encoding="utf-8"))["tabla"]
    # Las celdas que deciden (n = 5, 6 y 7 del caso base) se calcularon aparte con más simulaciones: mandan.
    fino = json.load(open(C.RESULTADOS / "poder_fino.json", encoding="utf-8"))["tabla"]
    finas = {(f["forma"], f["n"]) for f in fino}
    p1t = fino + [f for f in p1t if (f["forma"], f["n"]) not in finas or f["error_gfs_ms"] != 2.0 or f["fraccion_pluma"] != 1.0]
    p3t = json.load(open(C.RESULTADOS / "poder_camaras.json", encoding="utf-8"))["tabla"]
    n = len(m["chillan"]["dias_evaluables"])
    # Poder de la comparación 1: el menor de las dos formas de pluma, con error GFS de 2 m/s y todos los días pluma.
    por_forma = [poder_de(p1t, n, forma=f, error_gfs_ms=2.0, fraccion_pluma=1.0) for f in ("bocanada", "anclada")]
    poder1 = None if None in por_forma else min(por_forma)
    poder3 = poder_de(p3t, cam["dias"], supuesto="C_decimo_mas_largo") if cam["dias"] else None
    r = rotulo(n, m["chillan"]["comparacion_1"]["p"], m["controles"]["tasa"], poder1, cam["p"], poder3)
    r.update(dias_evaluables=n, p1=m["chillan"]["comparacion_1"]["p"], tasa_control=m["controles"]["tasa"],
             poder1=poder1, p3=cam["p"], poder3=poder3)
    json.dump(r, open(C.RESULTADOS / f"rotulo_{etapa}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(r, ensure_ascii=False))
    return r


def medir(etapa: str):
    cuadros, por_dia = C.cargar_cuadros(etapa)
    _, volcanes = C.georef()
    viento = Viento.cargar()
    dias = C.dias(etapa)
    pistas = S.enlazar(cuadros)
    T = C.tramos_por_volcan(pistas, volcanes)
    lineas = []

    def di(s=""):
        print(s); lineas.append(s)

    di(f"Etapa {etapa}: {dias[0]} a {dias[-1]}. Cuadros leídos {len(cuadros)}, pistas {len(pistas)}.")
    completos = [d for d in dias if por_dia.get(d, 0) >= C.CUADROS_DIA_MIN]
    di(f"Días con {C.CUADROS_DIA_MIN} cuadros o más: {len(completos)} de {len(dias)}.")

    # ── Chillán ──
    ch = volcanes[C.CHILLAN]
    propios_res = con_viento(T[C.CHILLAN], ch, viento)
    ev, y = matriz_dias(T[C.CHILLAN], ch, viento, dias)
    propios = [dias.index(d) for d in ev]
    c1 = p_permutacion(y, propios)
    di(f"\nNevados de Chillán: {len(T[C.CHILLAN])} tramos en la zona, "
       f"{sum(r['evaluable'] for r in propios_res)} se mueven, en {len(ev)} días evaluables.")
    for d in ev:
        rs = [r for r in propios_res if r["dia"] == d and r["evaluable"]]
        di(f"  {d}: {len(rs)} tramos que se mueven; salen del cráter {sum(r['sale_del_crater'] for r in rs)}; "
           f"cumplen {sum(r['cumple'] for r in rs)}")
        for r in rs:
            di(linea_tramo(r))
    di(f"Comparación 1 (viento de otro día): cumplen {c1['S']} de {c1['n']} días evaluables; "
       f"p = {c1['p']}; con el viento de otro día se espera {c1['esperado_nulo']}.")

    # ── Controles ──
    controles = [n for n in volcanes if n not in C.FUERA_DE_CONTROL]
    filas, n_cumple, n_eval = [], 0, 0
    for nombre in controles:
        res = con_viento(T[nombre], volcanes[nombre], viento)
        for d in completos:
            r = S.resumen_del_dia([x for x in res if x["dia"] == d])
            n_cumple += r["cumple"]; n_eval += r["evaluable"]
            if r["evaluable"]:
                filas.append((nombre, str(d), r["n_evaluables"], r["n_cumplen"]))
    total = len(controles) * len(completos)
    tasa = n_cumple / total if total else float("nan")
    di(f"\nComparación 2 (controles): {len(controles)} volcanes por {len(completos)} días = {total} volcán-días. "
       f"Con algún tramo que se mueve: {n_eval}. La regla se cumple en {n_cumple} ({tasa:.2%}); tope {TOPE_CONTROL:.0%}.")
    for f in filas:
        di(f"  {f[0]} {f[1]}: tramos que se mueven {f[2]}, cumplen {f[3]}")
        for r in con_viento(T[f[0]], volcanes[f[0]], viento):
            if r["evaluable"] and str(r["dia"]) == f[1]:
                di("  " + linea_tramo(r))

    # ── Detalle a disco (fuera del repositorio) y agregados al repositorio ──
    campos = ["volcan", "dia", "t_ini", "t_fin", "n_cuadros", "n_px", "norte_km", "este_km", "avance_km", "rms_km",
              "rumbo", "rapidez_ms", "h_volcat_km", "h_trabajo_km", "evaluable", "motivo", "salida", "paso_crater_km",
              "se_aleja", "anclado_antes", "sale_del_crater", "viento_rumbo", "viento_ms", "cumple"]
    with open(C.DATOS / f"tramos_{etapa}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        for nombre in volcanes:
            for r in con_viento(T[nombre], volcanes[nombre], viento):
                fila = dict(r)
                fila["t_ini"], fila["t_fin"] = C.hora(r["t_ini"]).isoformat(), C.hora(r["t_fin"]).isoformat()
                fila["salida"] = C.hora(r["salida_min"]).isoformat() if r.get("salida_min") is not None else ""
                if r["viento_uv"]:
                    fila["viento_rumbo"], fila["viento_ms"] = rumbo_rapidez(*r["viento_uv"])
                w.writerow(fila)
    resumen = {"etapa": etapa, "dias": [str(dias[0]), str(dias[-1])], "cuadros": len(cuadros),
               "dias_completos": len(completos),
               "chillan": {"tramos": len(T[C.CHILLAN]), "dias_evaluables": [str(d) for d in ev],
                           "dias_que_cumplen": [str(d) for i, d in enumerate(ev) if y[i, propios[i]]],
                           "comparacion_1": c1},
               "controles": {"volcanes": len(controles), "volcan_dias": total, "evaluables": n_eval,
                             "cumplen": n_cumple, "tasa": tasa, "tope": TOPE_CONTROL}}
    C.RESULTADOS.mkdir(exist_ok=True)
    json.dump(resumen, open(C.RESULTADOS / f"medir_{etapa}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(C.RESULTADOS / f"medir_{etapa}.txt", "w", encoding="utf-8").write("\n".join(lineas) + "\n")
    return resumen


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--etapa", choices=("ajuste", "prueba"), required=True)
    ap.add_argument("--rotular", action="store_true", help="sólo junta lo ya medido y da el rótulo")
    a = ap.parse_args()
    if a.etapa == "prueba":
        C.exigir_congelamiento()
    rotular(a.etapa) if a.rotular else medir(a.etapa)
