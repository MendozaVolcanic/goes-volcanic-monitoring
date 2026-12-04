"""V1, A3: (a) serie diaria de la fraccion de cuadros evaluados con disparo (zona y union) en 2026 hasta el 24-11,
por franja (noche 03:00-08:50, tarde 16:50-21:00, todo el dia), y lo mismo en 2025, para ver si los dias anteriores
al 25-11 ya venian "encendidos" (tendencia) o no.
(b) tamano de la prueba SIN los dias observados en la referencia (v0), con las mascaras reales de 25 a 27-11:
trios de dias de 2025 (consecutivos, y 3000 al azar) hacen de "dias nuevos"; referencia = los otros dias de 2025;
se cuenta cuantas veces p <= 0,001 con R >= R minimo. Lo mismo con trios de 2026 sin VOLCAT.
Solo lectura de disparos_s30a.npz."""
import csv, os, sys
import numpy as np
OV = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(OV, "s30a_enmienda", "scripts"))
import s30a_nulo as N
z = np.load(r"D:\goes_notas\s30\s30a\disparos_s30a.npz")
CL = z["CL"]; dias26 = z["dias26"]
NOCHE = slice(18, 54); TARDE = slice(101, 127)

print("== (a) 2026, por dia: clase P en el dia, y disparos/evaluados zona (z 5.0) noche | tarde | dia; union (u 4.75) tarde ==")
Ez, Fz, Eu, Fu = z["E26_z_5.0"], z["F26_z_5.0"], z["E26_u_4.75"], z["F26_u_4.75"]
def fr(F, E, sl):
    e = int(E[sl].sum()); return f"{int((F & E)[sl].sum()):3d}/{e:3d}"
for d in range(len(dias26)):
    if d >= 40:
        print(dias26[d], "P" if (CL[d] == "P").any() else " ", "| zona noche", fr(Fz[d], Ez[d], NOCHE), "| zona tarde", fr(Fz[d], Ez[d], TARDE),
              "| zona dia", fr(Fz[d], Ez[d], slice(0, 144)), "| union tarde", fr(Fu[d], Eu[d], TARDE))
for nombre, a, b in (("21-09 a 20-10", 0, 30), ("21-10 a 09-11", 30, 50), ("10-11 a 24-11", 50, 65)):
    for et, E, F in (("zona", Ez, Fz), ("union", Eu, Fu)):
        sinp = np.array([not (CL[d] == "P").any() for d in range(a, b)])
        idx = np.arange(a, b)[sinp]
        print(f"2026 {nombre} dias sin P ({len(idx)}) {et}: noche {(F&E)[idx, NOCHE].sum()}/{E[idx, NOCHE].sum()}  tarde {(F&E)[idx, TARDE].sum()}/{E[idx, TARDE].sum()}  dia {(F&E)[idx].sum()}/{E[idx].sum()}")
E5, F5 = z["E25_z_5.0"], z["F25_z_5.0"]
for nombre, a, b in (("21-09 a 20-10", 0, 30), ("21-10 a 09-11", 30, 50), ("10-11 a 21-11", 50, 62)):
    print(f"2025 {nombre} zona: noche {(F5&E5)[a:b, NOCHE].sum()}/{E5[a:b, NOCHE].sum()}  tarde {(F5&E5)[a:b, TARDE].sum()}/{E5[a:b, TARDE].sum()}  dia {(F5&E5)[a:b].sum()}/{E5[a:b].sum()}")

print("\n== (b) tamano de la prueba sin dias observados en la referencia, mascaras reales (8, 1, 11 P) ==")
rows = list(csv.DictReader(open(r"D:\goes_notas\s30\confirmacion\medida\clases_medida.csv")))
dd = ["2026-11-25", "2026-11-26", "2026-11-27"]
P = np.zeros((3, 144), bool)
for r in rows:
    d, h = r["dt"].split(" ")
    if d in dd and r["clase"] == "P":
        hh, mm = map(int, h.split(":")); P[dd.index(d), hh * 6 + mm // 10] = True
rng = np.random.default_rng(1)
sinP = np.flatnonzero(~(CL == "P").any(1))
for nom, k, p, rmin in (("S25a zona", "z", "5.0", 0.25), ("S26a union", "u", "4.75", 0.40), ("S23b anillo", "a", "5.0", 0.40)):
    for fondo, pool in (("25", np.arange(62)), ("26", sinP)):
        E = z[f"E{fondo}_{k}_{p}"]; F = z[f"F{fondo}_{k}_{p}"]
        AL = np.array([N.alcanzado_dia(F[d], E[d]) for d in range(len(E))])
        ef, af = N.tabla_fondo(P, E, AL)
        consec = [(pool[i], pool[i + 1], pool[i + 2]) for i in range(len(pool) - 2) if pool[i + 2] - pool[i] == 2]
        azar = [tuple(rng.choice(pool, 3, replace=False)) for _ in range(3000)]
        for et, trios in (("consecutivos", consec), ("al azar", azar)):
            ndec = nconf = 0; ps = []
            for t in trios:
                e_obs = ef[np.arange(3), list(t)]; a_obs = af[np.arange(3), list(t)]
                if not N.decidible(e_obs):
                    continue
                ndec += 1
                resto = np.array([x for x in pool if x not in t])
                pv, R, nv, ng, nt = N.p_dia(e_obs, a_obs, ef, af, resto)
                ps.append(pv)
                nconf += (pv <= 0.001) and (R >= rmin) and (1.0 / (1 + nv) <= 0.001)
            ps = np.array(ps)
            print(f"{nom} | placebo 20{fondo}{' sin VOLCAT' if fondo == '26' else ''} | trios {et}: {len(trios)}, decidibles {ndec}, "
                  f"CONFIRMA falso (p<=0,001 y R minimo) {nconf} ({nconf / max(1, ndec):.3f}); p<=0,01: {int((ps <= 0.01).sum())}; p<=0,05: {int((ps <= 0.05).sum())}")
