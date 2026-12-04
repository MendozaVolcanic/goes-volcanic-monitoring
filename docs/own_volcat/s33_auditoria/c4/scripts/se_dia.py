# Cuota de disparos del anillo en tajadas 4,5,6 (120-210 grados) en 2026 hasta el 24-11, por hora UTC (00-12 / 12-24) y clase.
import csv, collections
rows = list(csv.DictReader(open(r"D:\goes_notas\s26\s26a\tabla_2026.csv")))
print("columnas k_a ejemplo", set(r["k_a"] for r in rows[:2000] if r["F_a"]=="1"))
c = collections.Counter()
for r in rows:
    if r["F_a"] != "1": continue
    h = int(r["hora"][:2]); mitad = "00a12" if h < 12 else "12a24"
    se = r["k_a"] in ("4","5","6")
    cl = r["clase"] or "sin"
    c[(mitad, cl, se)] += 1; c[(mitad, "todas", se)] += 1
for m in ("00a12","12a24"):
    for cl in ("todas","P","N","otro","sin"):
        a, b = c[(m,cl,True)], c[(m,cl,False)]
        if a+b: print(m, cl, "SE", a, "de", a+b, round(a/(a+b),2))
