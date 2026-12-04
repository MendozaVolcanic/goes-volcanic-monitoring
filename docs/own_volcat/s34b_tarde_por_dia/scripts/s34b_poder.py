r"""S34b: poder y tamaño previos de la prueba por día de tarde (criterio_2026-12-02.md §6), con días YA VISTOS.

Por qué: el criterio pide dejar escrito, antes del gatillo, qué poder tiene la prueba con 5 y 5 días (y 6 y 6, 8 y 8),
y qué α deja el placebo de 2025 con sorteos al azar (la parte (b) de la calibración; la (a), deslizar la secuencia real,
sólo se puede hacer al medir). No mira ningún día desde el 28-11: lee las X de la unión S26a (p* 4,75) en la franja de
tarde de disparos_s30a.npz (21-09 a 24-11-2026 y 2025) y las tres X de 25 a 27-11 que informó la verificación V1 de S33
(hallazgo 902: 0,75; 1,0; 0,91).

Uso: python -I -B s34b_poder.py
"""
import itertools
import json
import os
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
OV = os.path.abspath(os.path.join(AQUI, "..", ".."))
RES = os.path.join(os.path.dirname(AQUI), "resultados")
sys.path.insert(0, os.path.join(OV, "s30a_enmienda", "scripts"))
import s30a_nulo as N  # noqa: E402

NPZ = r"D:\goes_notas\s30\s30a\disparos_s30a.npz"
TARDE = slice(101, 127)
MIN_EV = 6
ALFAS = (0.05, 0.025, 0.01, 0.005)
SIN_V = ["2026-10-20", "2026-10-21", "2026-10-23", "2026-10-26", "2026-10-30", "2026-10-31", "2026-11-01",
         "2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-06", "2026-11-09", "2026-11-17",
         "2026-11-19", "2026-11-23"]
X_25_27 = [0.75, 1.0, 0.91]


def x_dia(F, E):
    e = np.asarray(E, bool)
    al = np.asarray(N.alcanzado_dia(F, E), bool) & e
    n = int(e[TARDE].sum())
    return (float(al[TARDE].sum()) / n) if n >= MIN_EV else None


_COMB = {}


def p_perm(xc, xs):
    """Permutación exacta: fracción de asignaciones con T >= T observado (incluida la observada)."""
    x = np.array(list(xc) + list(xs), float)
    nc, nt = len(xc), len(xc) + len(xs)
    if (nc, nt) not in _COMB:
        _COMB[(nc, nt)] = np.array(list(itertools.combinations(range(nt), nc)))
    sc = x[_COMB[(nc, nt)]].sum(1)
    t = sc / nc - (x.sum() - sc) / (nt - nc)
    t0 = np.mean(xc) - np.mean(xs)
    return float(np.mean(t >= t0 - 1e-12))


def main():
    z = np.load(NPZ, allow_pickle=True)
    CL, dias = z["CL"], [str(d) for d in z["dias26"]]
    E26, F26 = z["E26_u_4.75"], z["F26_u_4.75"]
    E25, F25 = z["E25_u_4.75"], z["F25_u_4.75"]
    con = [x_dia(F26[d], E26[d]) for d in range(len(dias)) if (CL[d][TARDE] == "P").any()]
    con = [x for x in con if x is not None] + X_25_27
    sin = [x_dia(F26[dias.index(f)], E26[dias.index(f)]) for f in SIN_V]
    sin_orig = [x for x in sin if x is not None]
    # enmienda 1 (02908fb): sin P en el día, sin "otro" en la franja, VOLCAT en 21 de 26 cuadros de la franja
    franja = CL[:, TARDE]
    sin_e1_dias = [dias[d] for d in range(len(dias)) if not (CL[d] == "P").any() and not (franja[d] == "otro").any()
                   and int((franja[d] != "").sum()) >= 21]
    sin = [x_dia(F26[dias.index(f)], E26[dias.index(f)]) for f in sin_e1_dias]
    sin = [x for x in sin if x is not None]
    print(f"SIN regla original: {len(sin_orig)} evaluables; enmienda 1: {len(sin_e1_dias)} días por clase "
          f"{sin_e1_dias}, {len(sin)} evaluables", flush=True)
    x25 = [x_dia(F25[d], E25[d]) for d in range(len(E25))]
    x25 = [x for x in x25 if x is not None]
    print(f"pozos: CON {len(con)} {np.round(con, 3).tolist()}", flush=True)
    print(f"       SIN {len(sin)} {np.round(sin, 3).tolist()}", flush=True)
    print(f"       2025 evaluables {len(x25)}, media {np.mean(x25):.3f}", flush=True)
    rng = np.random.default_rng(0)
    out = {"criterio": "criterio_2026-12-02.md (70d12a4) con enmienda 1 (02908fb)", "pozo_CON": con, "pozo_SIN": sin,
           "pozo_SIN_regla_original": sin_orig, "dias_SIN_enmienda_1": sin_e1_dias,
           "n_2025_evaluables": len(x25), "media_2025": float(np.mean(x25)), "por_tamano": {}}
    for n in (5, 6, 8):
        # (b) placebo de 2025: n y n días al azar, sin reemplazo
        pp = [p_perm(*np.split(rng.choice(x25, 2 * n, replace=False), [n])) for _ in range(3000)]
        tasa = {str(a): float(np.mean(np.array(pp) <= a)) for a in ALFAS}
        a_cal = next((a for a in ALFAS if tasa[str(a)] <= a), None)
        # poder con días ya vistos (con reemplazo: los pozos son chicos)
        pw = [p_perm(rng.choice(con, n), rng.choice(sin, n)) for _ in range(2000)]
        poder = {str(a): float(np.mean(np.array(pw) <= a)) for a in ALFAS}
        out["por_tamano"][f"{n}+{n}"] = {"placebo_2025_tasa": tasa, "alfa_cal_b": a_cal, "poder": poder}
        print(f"{n}+{n}: placebo 2025 {tasa} -> alfa_cal(b) {a_cal}; poder {poder}", flush=True)
    os.makedirs(RES, exist_ok=True)
    json.dump(out, open(os.path.join(RES, "s34b_poder_previo_enmienda1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
