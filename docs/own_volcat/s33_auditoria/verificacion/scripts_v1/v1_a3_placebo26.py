"""V1, A3: (a) placebo de 2026 sin VOLCAT medido contra el nulo SOLO 2025 (referencia sin dias observados):
si p(2025) fuera solo "2026 no es 2025", estos trios (dias de 2026 en que VOLCAT no dibujo) tambien darian CONFIRMA.
(b) por dia de 2026: fraccion alcanzada en la franja 16:50-21:00 UTC, dias con P de VOLCAT contra dias sin P
(solo dias con 6 o mas cuadros evaluados en la franja). Solo lectura de disparos_s30a.npz (hasta 24-11-2026)."""
import csv, os, sys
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
rng = np.random.default_rng(2)
print("== (a) trios de 2026 sin VOLCAT como 'dias nuevos', nulo = los 62 dias de 2025 (sin dias observados) ==")
for nom, k, p, rmin in (("S25a zona", "z", "5.0", 0.25), ("S26a union", "u", "4.75", 0.40), ("S23b anillo", "a", "5.0", 0.40)):
    E5, F5 = z[f"E25_{k}_{p}"], z[f"F25_{k}_{p}"]
    AL5 = np.array([N.alcanzado_dia(F5[d], E5[d]) for d in range(62)])
    ef5, af5 = N.tabla_fondo(P, E5, AL5)
    E6, F6 = z[f"E26_{k}_{p}"], z[f"F26_{k}_{p}"]
    AL6 = np.array([N.alcanzado_dia(F6[d], E6[d]) for d in range(len(E6))])
    ef6, af6 = N.tabla_fondo(P, E6, AL6)
    # distribucion nula de 2025 una sola vez
    T = N._tuplas(62, 3, None)
    Et = ef5[np.arange(3)[None, :], T].sum(1); At = af5[np.arange(3)[None, :], T].sum(1)
    val = (Et >= 10) & ((ef5[np.arange(3)[None, :], T] > 0).sum(1) >= 2)
    Rn = np.sort(At[val] / Et[val]); nv = len(Rn)
    todos = [tuple(t) for t in sinP[N._tuplas(len(sinP), 3, None)]]
    idx = rng.choice(len(todos), 20000, replace=False)
    ndec = nconf = 0
    for i in idx:
        t = list(todos[i])
        e = ef6[np.arange(3), t]; a = af6[np.arange(3), t]
        if not N.decidible(e):
            continue
        ndec += 1
        R = a.sum() / e.sum()
        ge = nv - np.searchsorted(Rn, R - 1e-12, "left")
        pv = (1 + ge) / (1 + nv)
        nconf += (pv <= 0.001) and (R >= rmin)
    print(f"{nom}: 20000 trios al azar, decidibles {ndec}, CONFIRMA falso contra 2025 {nconf} ({nconf / max(1, ndec):.3f})")
print("\n== (b) 2026 por dia, franja 16:50-21:00 UTC, union (4,75): alcanzados/evaluados ==")
E6, F6 = z["E26_u_4.75"], z["F26_u_4.75"]
AL6 = np.array([N.alcanzado_dia(F6[d], E6[d]) for d in range(len(E6))])
fr = slice(101, 127)
conP, sin = [], []
for d in range(len(E6)):
    e = int(E6[d, fr].sum())
    if e < 6:
        continue
    a = int((E6 & AL6)[d, fr].sum())
    esP = bool((CL[d] == "P").any())
    (conP if esP else sin).append(a / e)
    print(dias26[d], "P" if esP else "-", f"{a}/{e} = {a / e:.2f}", "| P en la franja:", int((CL[d, fr] == "P").sum()))
print("dias con P:", len(conP), "mediana", np.median(conP), "| dias sin P:", len(sin), "mediana", np.median(sin), "max", max(sin))
print("Mann-Whitney una cola (con P > sin P):", stats.mannwhitneyu(conP, sin, alternative="greater"))
print("observado 25, 26 y 27-11 (s30a_confirmacion.json): union 6/8, 1/1, 10/11")
E5, F5 = z["E25_u_4.75"], z["F25_u_4.75"]
AL5 = np.array([N.alcanzado_dia(F5[d], E5[d]) for d in range(62)])
v = [(E5 & AL5)[d, fr].sum() / E5[d, fr].sum() for d in range(62) if E5[d, fr].sum() >= 6]
print("2025: dias con 6+ evaluados en la franja", len(v), "| fraccion alcanzada: mediana", np.median(v), "p90", np.percentile(v, 90), "max", max(v))
