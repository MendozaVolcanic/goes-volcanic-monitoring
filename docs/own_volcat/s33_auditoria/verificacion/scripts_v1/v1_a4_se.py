"""V1, A4 (ID 403): disparos del anillo (S26a, percentil 4,75) en 2026 hasta el 24-11, por dia, mitad del dia UTC,
tajada y clase VOLCAT. Solo lectura de D:\goes_notas\s26\s26a\tabla_2026.csv."""
import csv, collections
rows = list(csv.DictReader(open(r"D:\goes_notas\s26\s26a\tabla_2026.csv")))
ev = collections.Counter(); dis = collections.defaultdict(list)
for r in rows:
    h = int(r["hora"][:2]); m = "00a12" if h < 12 else "12a24"
    if r["ev_a"] == "1":
        ev[m] += 1
    if r["F_a"] == "1":
        dis[(r["dia"], m)].append((r["hora"], r["k_a"], r["clase"] or "sin"))
print("cuadros evaluados por el anillo:", dict(ev))
for m in ("12a24", "00a12"):
    print("==", m, "==")
    tot = se = dias = dias_todo_se = 0
    for (d, mm), v in sorted(dis.items()):
        if mm != m:
            continue
        ks = collections.Counter(k for _, k, _ in v); cl = collections.Counter(c for *_, c in v)
        nse = sum(n for k, n in ks.items() if k in ("4", "5", "6"))
        tot += len(v); se += nse; dias += 1; dias_todo_se += nse == len(v)
        print(f"  {d}: {len(v)} disparos, {v[0][0]} a {v[-1][0]}; tajadas {dict(ks)}; clases {dict(cl)}; SE {nse}")
    print(f"  total {se} de {tot} al SE (tajadas 4, 5, 6 = 120 a 210 grados); dias {dias}, con todo al SE {dias_todo_se}")
