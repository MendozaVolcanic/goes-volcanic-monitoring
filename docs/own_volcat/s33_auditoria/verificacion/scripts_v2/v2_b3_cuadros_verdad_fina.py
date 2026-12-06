r"""V2 (S33, verificación), B3: qué dicen las tablas por cuadro guardadas sobre los cuatro cuadros con verdad fina de S20b
(25-10 14:20 y 14:30; 08-11 14:40 y 14:50 UTC). Sólo lectura: no corre ningún detector ni baja nada.

Fuentes: s31j_por_cuadro.csv y s32c_por_cuadro.csv (repo), y D:\goes_notas\s26\s26a\tabla_2026.csv (detector congelado S26a).
Uso: python -I -B v2_b3_cuadros_verdad_fina.py
"""
import csv
import os
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
OV = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
VERDAD = [("2026-10-25", "14:20"), ("2026-10-25", "14:30"), ("2026-11-08", "14:40"), ("2026-11-08", "14:50")]


def leer(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


print("== S31j (espejo de la vía pluma), s31j_por_cuadro.csv")
r = leer(os.path.join(OV, "s31j_espejo_via_pluma", "resultados", "s31j_por_cuadro.csv"))
print("clases:", dict(Counter(x["clase"] or "(vacía)" for x in r)))
for x in r:
    if (x["dia"], x["hora"]) in VERDAD:
        print(" ", x["dia"], x["hora"], "clase", x["clase"], "evaluable", x["evaluable"], "calor", x["calor"],
              "publicado", x["publicado"], "sin_compuerta", x["publicado_sin_compuerta"])

print("== S32c (espejo congelado), s32c_por_cuadro.csv")
r = leer(os.path.join(OV, "s32c_chillan_congelado", "resultados", "s32c_por_cuadro.csv"))
dias = sorted({x["cuadro"][:10] for x in r})
print("días en la tabla:", dias[0], "a", dias[-1], "(", len(dias), ")")
for x in r:
    d, h = x["cuadro"][:10], x["cuadro"][11:].replace("-", ":")
    if (d, h) in VERDAD:
        print(" ", x["cuadro"], "espejo_P", x["espejo_P"], "espejo_nace", x["espejo_nace"], "volcat", x["volcat"])
d8 = [x for x in r if x["cuadro"].startswith("2026-11-08")]
n = [x for x in d8 if x["volcat"] == "N"]
print("08-11: cuadros", len(d8), "| clase N", len(n), "| N con espejo_P=1:", sum(x["espejo_P"] == "1" for x in n),
      "| P:", sum(x["volcat"] == "P" for x in d8), "| P con espejo_P=1:",
      sum(x["espejo_P"] == "1" for x in d8 if x["volcat"] == "P"))

p = r"D:\goes_notas\s26\s26a\tabla_2026.csv"
print("== S26a (detector congelado: anillo a, zona z),", p)
if os.path.exists(p):
    r = leer(p)
    print("clases:", dict(Counter(x["clase"] or "(vacía)" for x in r)))
    for x in r:
        if (x["dia"], x["hora"]) in VERDAD:
            print(" ", x["dia"], x["hora"], "clase", x["clase"], "| anillo ev", x["ev_a"], "F", x["F_a"], "S", x["S_a"],
                  "U", x["U_a"], "| zona ev", x["ev_z"], "F", x["F_z"], "S", x["S_z"], "U", x["U_z"])
else:
    print("  SIN DATO: no está el archivo")
