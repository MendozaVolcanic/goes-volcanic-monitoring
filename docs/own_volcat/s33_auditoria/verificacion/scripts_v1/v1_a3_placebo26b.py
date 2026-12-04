"""V1, A3: de donde salen los CONFIRMA falsos del placebo "2026 sin VOLCAT" contra el nulo SOLO 2025.
Enumera TODOS los trios ordenados de dias de 2026 sin P (no una muestra) y cuenta, por dia, en cuantos CONFIRMA falsos
participa. Repite sin el 12-11 y el 13-11 (dias sin clase P pero con actividad documentada: REAV del 12-11 20:03,
objetos VOLCAT 'otro' el 13-11 de 18:20 a 22:00). Tambien: Fisher por dias para A4. Solo lectura."""
import csv, os, sys, collections
import numpy as np
from scipy import stats
OV = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(OV, "s30a_enmienda", "scripts"))
import s30a_nulo as N
z = np.load(r"D:\goes_notas\s30\s30a\disparos_s30a.npz")
CL = z["CL"]; dias26 = z["dias26"]
rows = list(csv.DictReader(open(r"D:\goes_notas\s30\confirmacion\medida\clases_medida.csv")))
dd = ["2026-11-25", "2026-11-26", "2026-11-27"]
P = np.zeros((3, 144), bool)
for r in rows:
    d, h = r["dt"].split(" ")
    if d in dd and r["clase"] == "P":
        hh, mm = map(int, h.split(":")); P[dd.index(d), hh * 6 + mm // 10] = True
sinP = np.flatnonzero(~(CL == "P").any(1))
for nom, k, p, rmin in (("S25a zona", "z", "5.0", 0.25), ("S26a union", "u", "4.75", 0.40)):
    E5, F5 = z[f"E25_{k}_{p}"], z[f"F25_{k}_{p}"]
    AL5 = np.array([N.alcanzado_dia(F5[d], E5[d]) for d in range(62)])
    ef5, af5 = N.tabla_fondo(P, E5, AL5)
    T = N._tuplas(62, 3, None)
    E_ = ef5[np.arange(3)[None, :], T]; Et = E_.sum(1); At = af5[np.arange(3)[None, :], T].sum(1)
    val = (Et >= 10) & ((E_ > 0).sum(1) >= 2)
    Rn = np.sort(At[val] / Et[val]); nv = len(Rn)
    E6, F6 = z[f"E26_{k}_{p}"], z[f"F26_{k}_{p}"]
    AL6 = np.array([N.alcanzado_dia(F6[d], E6[d]) for d in range(len(E6))])
    ef6, af6 = N.tabla_fondo(P, E6, AL6)
    for etiqueta, pool in (("los 55 dias sin P", sinP),
                           ("sin 12-11 ni 13-11", np.array([d for d in sinP if dias26[d] not in ("2026-11-12", "2026-11-13")]))):
        T6 = pool[N._tuplas(len(pool), 3, None)]
        e = ef6[np.arange(3)[None, :], T6]; a = af6[np.arange(3)[None, :], T6]
        et, at = e.sum(1), a.sum(1)
        dec = (et >= 10) & ((e > 0).sum(1) >= 2)
        R = np.where(dec, at / np.maximum(et, 1), np.nan)
        ge = nv - np.searchsorted(Rn, R[dec] - 1e-12, "left")
        pv = (1 + ge) / (1 + nv)
        conf = (pv <= 0.001) & (R[dec] >= rmin)
        cuenta = collections.Counter(dias26[d] for t in T6[dec][conf] for d in t)
        print(f"{nom} | {etiqueta}: trios {len(T6)}, decidibles {int(dec.sum())}, CONFIRMA falso {int(conf.sum())} "
              f"({conf.sum() / max(1, dec.sum()):.4f}); dias que mas participan: {cuenta.most_common(4)}")
print("\nA4, por dias: 2026 de dia 6 de 6 dias con todo al SE; 2025 de dia 3 de 7. Fisher una cola:",
      stats.fisher_exact([[6, 0], [3, 4]], alternative="greater"))
print("A4, de noche: 2026 5 de 6 dias con todo al SE; 2025 7 de 10:", stats.fisher_exact([[5, 1], [7, 3]], alternative="greater"))
