# Recalcula el p_dia de S32a con el conjunto de referencia SOLO 2025 (sin los 3 dias observados), desde el npz congelado.
import sys, csv, numpy as np
sys.path.insert(0, r"C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s33-auditoria-1d44bf\docs\own_volcat\s30a_enmienda\scripts")
import s30a_nulo as N
z = np.load(r"D:\goes_notas\s30\s30a\disparos_s30a.npz")
rows = list(csv.DictReader(open(r"D:\goes_notas\s30\confirmacion\medida\clases_medida.csv")))
dias = ["2026-11-25", "2026-11-26", "2026-11-27"]
P = np.zeros((3, 144), bool)
for r in rows:
    d, h = r["dt"].split(" ")
    if d in dias and r["clase"] == "P":
        hh, mm = map(int, h.split(":")); P[dias.index(d), hh*6+mm//10] = True
print("P por dia", P.sum(1))
obs = {"S23b": ("a", "5.0", [8,1,11], [0,0,10]), "S25a": ("z", "5.0", [8,1,11], [6,1,7]), "S26a": ("u", "4.75", [8,1,11], [6,1,10])}
for nom, (k, p, e_obs, a_obs) in obs.items():
    for fondo in ("25", "24"):
        E = z[f"E{fondo}_{k}_{p}"]; F = z[f"F{fondo}_{k}_{p}"]
        AL = np.array([N.alcanzado_dia(F[d], E[d]) for d in range(len(E))])
        ef, af = N.tabla_fondo(P, E, AL)
        pv, R, nv, ng, nt = N.p_dia(np.array(e_obs), np.array(a_obs), ef, af, np.arange(len(E)))
        print(nom, "fondo 20"+fondo, "solo fondo: p=%.2e R=%.2f validas=%d ge=%d posibles=%d" % (pv, R, nv, ng, nt))
