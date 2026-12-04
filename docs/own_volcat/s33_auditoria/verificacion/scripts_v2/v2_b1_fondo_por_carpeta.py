r"""V2 (S33, verificación), B1: por carpeta de docs/own_volcat, cuántos scripts nombran un fondo de 2024 o 2025, qué canales
ABI nombra el código (barrido de la orquestadora, por nombre C01 a C16) y qué menciones hay por longitud de onda o por
nombre de variable (búsqueda propia, distinta: bt73, bt85, "8,4 um", so2, rad10, co11, etc.).

Sirve para una sola pregunta: ¿alguna carpeta que mide contra 2024 o 2025 nombra 7,3, 8,4, 10,3 o 13,3 um?
Además abre un npz de cada cubo de fondo guardado en D: (sólo lectura) y lista sus claves.
Uso: python -I -B v2_b1_fondo_por_carpeta.py
"""
import json
import os
import pathlib
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
R = pathlib.Path(__file__).resolve().parents[3]            # docs/own_volcat
J = json.load(open(R / "s33_auditoria" / "sintesis" / "resultados" / "canales_por_carpeta.json", encoding="utf-8"))["ejemplos"]
ANIO = re.compile(r"datetime\(\s*(2024|2025)\b|\b(2024|2025)[-_/]?(0[1-9]|1[0-2])|goes16|GOES-16|\b2025\b|\b2024\b")
ONDA = re.compile(r"(?i)\bbt_?(7|73|84|85|8|10|103|13|133)\b|7[.,]3\s*(µ|u|micr)|8[.,][45]\s*(µ|u|micr)|10[.,]3\s*(µ|u|micr)"
                  r"|13[.,]3\s*(µ|u|micr)|\bso2\b|tri_?espec|rad(7|8|10|11|13|16)\b|co(10|11|13|16)\b")
OTRAS = {"C08", "C09", "C10", "C11", "C12", "C13", "C16"}

print("carpeta | scripts con 2024/2025 | canales por nombre (orquestadora) | menciones por longitud de onda (propia)")
choque = []
for d in sorted(p for p in R.iterdir() if p.is_dir() and p.name != "s33_auditoria"):
    ys, wl = [], []
    for py in d.rglob("*.py"):
        code = "\n".join(l for l in py.read_text(encoding="utf-8", errors="replace").splitlines()
                         if not l.lstrip().startswith("#"))
        if ANIO.search(code):
            ys.append(py.name)
        wl += [m.group(0).lower() for m in ONDA.finditer(code)]
    can = sorted(J.get(d.name, {}).keys())
    print(f"{d.name} | {len(ys)} | {','.join(can)} | {sorted(set(wl))}")
    if ys and (OTRAS & set(can) or wl):
        choque.append(d.name)
print("\nCarpetas con fondo 2024/2025 Y alguna mención de C08 a C13 o C16 (por nombre o por longitud de onda):", choque or "ninguna")

for base in (r"D:\goes_notas\s22\s22d_2025", r"D:\goes_notas\s25\s25b_2024"):
    for sub in ("l1b", "acm"):
        c = os.path.join(base, sub)
        if not os.path.isdir(c):
            print(c, "SIN DATO")
            continue
        npz = sorted(f for f in os.listdir(c) if f.endswith(".npz"))
        import numpy as np
        with np.load(os.path.join(c, npz[0]), allow_pickle=False) as z:
            print(c, len(npz), "npz; claves de", npz[0], list(z.keys()))
