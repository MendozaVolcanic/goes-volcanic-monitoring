r"""S33b: sorteo de horas de Nevados de Chillán para que el OVDAS las revise con cámaras.

Por qué existe: para saber si el detector propio (unión S26a, medido contra oct-nov 2025) ve pluma que VOLCAT no
dibuja hace falta una verdad que no sea ninguno de los dos. Las cámaras del OVDAS lo son. Este script sólo elige las
horas, según `docs/own_volcat/s33b_lista_ovdas/criterio_2026-12-01.md` (commit 384b343, antes del sorteo). No
recalcula el detector: lee los disparos que `s26a_medir.py medir` dejó el 25-11 en
D:\goes_notas\s26\s26a\tabla_2026.csv.

Salidas:
- D:\goes_notas\s33\s33b\clave_estratos.csv: hora y estrato (la clave; no va al OVDAS).
- docs/own_volcat/s33b_lista_ovdas/PLANILLA_OVDAS.csv: horas en orden cronológico, sin estrato, con columnas en
  blanco para llenar.
- docs/own_volcat/s33b_lista_ovdas/resultados/sorteo.json: tamaños, SHA-256 de la tabla de entrada y de la clave,
  poder con los tamaños reales.

Uso: python -I -B s33b_sortear.py
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from scipy.stats import fisher_exact

TABLA = Path(r"D:\goes_notas\s26\s26a\tabla_2026.csv")
CLAVE = Path(r"D:\goes_notas\s33\s33b\clave_estratos.csv")
AQUI = Path(__file__).resolve().parents[1]
PLANILLA = AQUI / "PLANILLA_OVDAS.csv"
RES = AQUI / "resultados" / "sorteo.json"
SEMILLA = 33
N_C = 12
DIA_INI, DIA_FIN = "2026-10-20", "2026-11-24"
H_INI, H_FIN = "11:00", "22:50"   # UTC; 08:00 a 19:50 en Chile (UTC-3 en oct-nov 2026)


def sha_archivo(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rachas(filas):
    """Rachas de cuadros seguidos (10 min) dentro de un día; devuelve listas de filas."""
    out, cur, prev = [], [], None
    for r in filas:
        t = datetime.strptime(r["dia"] + " " + r["hora"], "%Y-%m-%d %H:%M")
        if prev is not None and t - prev != timedelta(minutes=10):
            out.append(cur)
            cur = []
        cur.append(r)
        prev = t
    if cur:
        out.append(cur)
    return out


def medio_racha_mas_larga(filas):
    rs = rachas(sorted(filas, key=lambda r: r["hora"]))
    larga = max(rs, key=len)          # max conserva la primera en empate: la más temprana
    return larga[(len(larga) - 1) // 2]


def main() -> int:
    with TABLA.open(encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    u = [r for r in filas
         if r["clase"] in ("N", "P", "otro") and DIA_INI <= r["dia"] <= DIA_FIN and H_INI <= r["hora"] <= H_FIN]
    A = [r for r in u if r["clase"] == "N" and (r["F_a"] == "1" or r["F_z"] == "1")]
    B = [r for r in u if r["clase"] == "P"]
    C = [r for r in u if r["clase"] == "N" and r["ev_z"] == "1" and r["F_a"] == "0" and r["F_z"] == "0"]

    def por_dia(xs):
        d = {}
        for r in xs:
            d.setdefault(r["dia"], []).append(r)
        return d

    rng = np.random.default_rng(SEMILLA)
    elegidos = []
    for dia, xs in sorted(por_dia(A).items()):
        elegidos.append(("A", medio_racha_mas_larga(xs)))
    for dia, xs in sorted(por_dia(B).items()):
        elegidos.append(("B", medio_racha_mas_larga(xs)))
    dc = por_dia(C)
    dias_c = sorted(dc)
    for i in sorted(rng.choice(len(dias_c), size=min(N_C, len(dias_c)), replace=False)):
        xs = sorted(dc[dias_c[i]], key=lambda r: r["hora"])
        elegidos.append(("C", xs[int(rng.integers(len(xs)))]))

    elegidos.sort(key=lambda e: (e[1]["dia"], e[1]["hora"]))
    CLAVE.parent.mkdir(parents=True, exist_ok=True)
    with CLAVE.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["n", "dia_utc", "hora_utc", "estrato", "F_a", "F_z", "clase"])
        for i, (e, r) in enumerate(elegidos, 1):
            w.writerow([i, r["dia"], r["hora"], e, r["F_a"], r["F_z"], r["clase"]])

    with PLANILLA.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["n", "fecha_hora_chile", "fecha_hora_utc", "buscar_entre_chile",
                    "visibilidad (despejado/parcial/cubierto/sin imagen)", "se_ve_pluma (si/no)",
                    "tipo (con ceniza/blanca vapor o gas/no se distingue)", "rumbo (N,NE,E,SE,S,SO,O,NO,vertical)",
                    "altura_sobre_crater_m", "camara", "comentario"])
        for i, (e, r) in enumerate(elegidos, 1):
            t = datetime.strptime(r["dia"] + " " + r["hora"], "%Y-%m-%d %H:%M")
            tl = t - timedelta(hours=3)
            w.writerow([i, tl.strftime("%d-%m-%Y %H:%M"), t.strftime("%d-%m-%Y %H:%M"),
                        f"{(tl - timedelta(minutes=10)).strftime('%H:%M')} a {(tl + timedelta(minutes=10)).strftime('%H:%M')}",
                        "", "", "", "", "", "", ""])

    nA = sum(e == "A" for e, _ in elegidos)
    nC = sum(e == "C" for e, _ in elegidos)
    poder = {}
    for a_si in range(nA + 1):
        p = fisher_exact([[a_si, nA - a_si], [2, nC - 2]], alternative="greater").pvalue
        poder[f"A {a_si} de {nA} contra C 2 de {nC}"] = round(float(p), 4)
    out = {
        "criterio": "docs/own_volcat/s33b_lista_ovdas/criterio_2026-12-01.md (commit 384b343)",
        "semilla": SEMILLA,
        "tabla_entrada": str(TABLA), "sha256_tabla": sha_archivo(TABLA),
        "universo_cuadros": len(u),
        "cuadros_por_estrato": {"A": len(A), "B": len(B), "C": len(C)},
        "dias_por_estrato": {"A": len(por_dia(A)), "B": len(por_dia(B)), "C": len(dc)},
        "horas_sorteadas": {"A": nA, "B": sum(e == "B" for e, _ in elegidos), "C": nC, "total": len(elegidos)},
        "clave": str(CLAVE), "sha256_clave": sha_archivo(CLAVE),
        "sha256_planilla": sha_archivo(PLANILLA),
        "poder_fisher_si_C_da_2": poder,
    }
    RES.parent.mkdir(parents=True, exist_ok=True)
    RES.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("cuadros_por_estrato", "dias_por_estrato", "horas_sorteadas")},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
