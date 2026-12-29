"""Comparación 3 del frente A (S47): ¿las cámaras anotaron emisión a la hora de salida que calcula la regla?

El fenómeno. Si un objeto salió del cráter a cierta hora, las cámaras del OVDAS tendrían que haber visto
una emisión a esa hora. Pero Chillán pulsa casi todo el día: preguntar "¿hubo algún pulso cerca?" se
responde que sí a cualquier hora. Por eso se mide CUÁNTA emisión anotada hay alrededor de la hora de
salida (minutos de pulso dentro de más o menos 15 min) y se compara con la misma cuenta a horas
barajadas dentro del mismo día UTC. Un pulso no anotado no es calma: sólo se compara anotado contra anotado.

Reserva. El registro de cámaras es interno y el repositorio es público. Este guion escribe en el
repositorio sólo el p, el poder y el número de salidas (que viene de VOLCAT, no de las cámaras). Las
horas y los conteos del registro van a D:/goes_notas/s47/interno/.

Uso, desde la raíz del repositorio:
  python docs/own_volcat/s47_auditoria_fable/A/scripts/camaras.py --etapa ajuste
  python docs/own_volcat/s47_auditoria_fable/A/scripts/camaras.py --poder
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))

import comun as C  # noqa: E402

REGISTRO = Path("D:/goes_notas/s42/ovdas/reg.pkl")
TOL_SALIDA_MIN = 15.0      # media ventana alrededor de la hora de salida (la dispersión de la hora calculada)
JUNTAR_MIN = 30.0          # tramos de una misma pista con salidas a menos de esto son UNA salida
N_BARAJADAS = 20000
SEMILLA = 473
ALFA = 0.05


def pulsos(ini: datetime, fin: datetime):
    """(inicio, fin) en minutos desde C.ORIGEN de cada pulso anotado entre ``ini`` y ``fin`` (UTC)."""
    import pandas as pd
    r = pd.read_pickle(REGISTRO)
    r = r[(r.f >= ini - timedelta(days=1)) & (r.f < fin + timedelta(days=1))]
    a = np.array([C.minuto(f.to_pydatetime()) + i / 60.0 for f, i in zip(r.f, r.i)])
    dur = np.nan_to_num(r.durmin.to_numpy(float), nan=1.0)      # sin hora de término: se cuenta un minuto
    return a, a + np.maximum(dur, 1.0 / 60.0)


def minutos_de_emision(t, a, b, tol=TOL_SALIDA_MIN):
    """Minutos de pulso anotado dentro de [t - tol, t + tol], para cada t de un arreglo."""
    t = np.atleast_1d(np.asarray(t, float))[:, None]
    return np.clip(np.minimum(b[None, :], t + tol) - np.maximum(a[None, :], t - tol), 0, None).sum(1)


def salidas_de(filas, solo_cumplen=True):
    """Horas de salida (minutos desde C.ORIGEN) de los tramos de Chillán, una por episodio."""
    por_pista = {}
    for f in filas:
        if f["volcan"] != C.CHILLAN or f["salida"] == "":
            continue
        if (f["cumple"] == "True") if solo_cumplen else (f["sale_del_crater"] == "True"):
            por_pista.setdefault(f["t_ini"][:10], []).append(C.minuto(datetime.fromisoformat(f["salida"])))
    out = []
    for v in por_pista.values():
        v = sorted(v)
        grupo = [v[0]]
        for x in v[1:]:
            if x - grupo[-1] <= JUNTAR_MIN:
                grupo.append(x)
            else:
                out.append(float(np.median(grupo))); grupo = [x]
        out.append(float(np.median(grupo)))
    return sorted(out)


def comparar(salidas, a, b, rng, n=N_BARAJADAS):
    """p de una cola: emisión anotada alrededor de las salidas contra horas barajadas en el mismo día UTC."""
    if not salidas:
        return None
    s = np.array(salidas)
    obs = minutos_de_emision(s, a, b).sum()
    dia0 = np.floor(s / 1440.0) * 1440.0
    nulo = np.zeros(n)
    for d in dia0:
        nulo += minutos_de_emision(d + rng.uniform(0, 1440.0, n), a, b)
    return {"obs": float(obs), "nulo_media": float(nulo.mean()), "p": float((1 + (nulo >= obs).sum()) / (1 + n))}


def medir(etapa):
    ini, fin = C.VENTANAS[etapa]
    a, b = pulsos(ini, fin)
    filas = list(csv.DictReader(open(C.DATOS / f"tramos_{etapa}.csv", encoding="utf-8")))
    rng = np.random.default_rng(SEMILLA)
    publico, interno = {"etapa": etapa}, [f"Comparación 3, etapa {etapa}. INTERNO: no copiar al repositorio."]
    for nombre, solo in (("regla_completa", True), ("solo_sale_del_crater", False)):
        s = salidas_de(filas, solo_cumplen=solo)
        r = comparar(s, a, b, rng)
        publico[nombre] = {"salidas": len(s), "dias": len({int(x // 1440) for x in s}), "p": r["p"] if r else None}
        interno.append(f"\n{nombre}: {len(s)} salidas")
        for x in s:
            m = minutos_de_emision(x, a, b)[0]
            cerca = int(((a <= x + TOL_SALIDA_MIN) & (b >= x - TOL_SALIDA_MIN)).sum())
            interno.append(f"  salida {C.hora(x):%Y-%m-%d %H:%M} UTC: {m:.1f} min de emisión anotada en ±{TOL_SALIDA_MIN:.0f} min, {cerca} pulsos")
        if r:
            interno.append(f"  total observado {r['obs']:.1f} min; media de horas barajadas {r['nulo_media']:.1f}; p = {r['p']:.4f}")
    C.INTERNO.mkdir(parents=True, exist_ok=True)
    open(C.INTERNO / f"camaras_{etapa}.txt", "w", encoding="utf-8").write("\n".join(interno) + "\n")
    json.dump(publico, open(C.RESULTADOS / f"camaras_{etapa}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(publico, ensure_ascii=False))


def poder():
    """Poder de la comparación 3 con el registro del AJUSTE (26-10 a 13-11), para 1 a 6 días con salida.

    Dos supuestos sobre de dónde sale el objeto que VOLCAT sigue:
    A. del pulso más largo anotado ese día;
    C. de uno de los pulsos del décimo más largo de ese día (la emisión grande es la que VOLCAT alcanza a
       ver). Es el supuesto que se usa para el rótulo de la fila 3;
    B. de un pulso cualquiera del día.
    La hora de salida calculada se equivoca en 10 min (desviación estándar)."""
    ini, fin = C.VENTANAS["ajuste"]
    a, b = pulsos(ini, fin)
    rng = np.random.default_rng(SEMILLA + 1)
    dias = [d for d in range((fin - ini).days) if ((a >= d * 1440) & (a < (d + 1) * 1440)).sum() >= 10]
    # Nulo por día: minutos de emisión alrededor de 4.000 horas al azar de ese día.
    nulo = {d: minutos_de_emision(d * 1440 + rng.uniform(0, 1440, 4000), a, b) for d in dias}
    out = {"tabla": []}
    for supuesto in ("A_pulso_mas_largo", "C_decimo_mas_largo", "B_pulso_cualquiera"):
        for n in (1, 2, 3, 4, 5, 6):
            rechaza = 0
            for _ in range(1000):
                elegidos = rng.choice(dias, n, replace=False)
                obs, sim = 0.0, np.zeros(4000)
                for d in elegidos:
                    k = np.nonzero((a >= d * 1440) & (a < (d + 1) * 1440))[0]
                    largo = (b - a)[k]
                    if supuesto.startswith("A"):
                        j = k[np.argmax(largo)]
                    elif supuesto.startswith("C"):
                        j = rng.choice(k[largo >= np.percentile(largo, 90)])
                    else:
                        j = rng.choice(k)
                    obs += minutos_de_emision(a[j] + rng.normal(0, 10.0), a, b)[0]
                    sim += rng.permutation(nulo[d])
                rechaza += (1 + (sim >= obs).sum()) / 4001 <= ALFA
            out["tabla"].append({"supuesto": supuesto, "dias_con_salida": n, "poder": rechaza / 1000})
            print(supuesto, n, rechaza / 1000, flush=True)
    json.dump(out, open(C.RESULTADOS / "poder_camaras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--etapa", choices=("ajuste", "prueba"))
    ap.add_argument("--poder", action="store_true")
    arg = ap.parse_args()
    if arg.poder:
        poder()
    else:
        if arg.etapa == "prueba":
            C.exigir_congelamiento()
        medir(arg.etapa)
