"""V1, A5 (ID 201). Solo lectura.
(a) Cuenta los dias de control del paso 2 en paso2_resultado.txt.
(b) Para cada par del paso 2, mira en el catalogo por cuadro de VOLCAT (calor_rayos/resultados/frames_calor.csv,
    clases de H9: P = objeto anclado al crater, otro = ceniza a <= 50 km o a +-60 min de un objeto, N = nada)
    que clase tenia el cuadro de CONTROL (mismo minuto UTC, dia de control).
(c) Clases por dia del 12 y 13-11 entre 15:00 y 22:00 UTC, y secuencia del 28-10 21:00 al 29-10 02:00 (paso 4)."""
import csv, collections, os, re
OV = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
cl = {r["dt"][:16]: (r["clase"], r["n_anc"], float(r["sza"])) for r in csv.DictReader(open(os.path.join(OV, "calor_rayos", "resultados", "frames_calor.csv"), encoding="utf-8"))}
pares = []
for ln in open(os.path.join(OV, "pruebas_17_18nov", "resultados", "paso2_resultado.txt"), encoding="utf-8"):
    m = re.match(r"\s+11-(\d\d) (\d\d:\d\d) control dia (\d\d)", ln)
    if m:
        pares.append((int(m.group(1)), m.group(2), int(m.group(3))))
print("pares", len(pares), "| dias de control:", dict(collections.Counter(c for *_, c in pares)))
c_ctl = collections.Counter(); c_pos = collections.Counter(); det = collections.Counter()
for dp, hm, dc in pares:
    kp, kc = f"2026-11-{dp:02d} {hm}", f"2026-11-{dc:02d} {hm}"
    c_pos[cl.get(kp, ("sin dato",))[0]] += 1
    c = cl.get(kc, ("sin dato",))[0]
    c_ctl[c] += 1; det[(dc, c)] += 1
print("clase VOLCAT del cuadro POSITIVO:", dict(c_pos))
print("clase VOLCAT del cuadro de CONTROL:", dict(c_ctl))
print("  por dia de control:", {f"{d:02d}-11 {c}": n for (d, c), n in sorted(det.items())})
for dia in ("2026-11-12", "2026-11-13", "2026-11-09"):
    c = collections.Counter(v[0] for k, v in cl.items() if k.startswith(dia))
    c2 = collections.Counter(v[0] for k, v in cl.items() if k.startswith(dia) and "15:00" <= k[11:] <= "22:00")
    hs = sorted(k[11:] for k, v in cl.items() if k.startswith(dia) and v[0] in ("P", "otro"))
    print(dia, "todo el dia", dict(c), "| 15:00-22:00", dict(c2), "| P u otro:", (hs[0], hs[-1], len(hs)) if hs else None)
print("\n28-10 21:00 a 29-10 02:00 (clase, n_anclados, cenit solar):")
for k in sorted(cl):
    if "2026-10-28 21:00" <= k <= "2026-10-29 02:00":
        print(" ", k, cl[k])
