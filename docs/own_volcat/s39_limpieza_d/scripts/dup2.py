"""Cuenta cuantos PNG de cada carpeta candidata tienen una copia identica (MD5) en una carpeta viva."""
import hashlib
import os
import sys
from collections import defaultdict

VIVAS = [r"D:\goes_notas\s22\volcat_png", r"D:\goes_notas\s22\s22b\volcat_png", r"D:\goes_notas\s32\s32c\volcat",
         r"C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\data\raw\volcat_validacion"]
CAND = sys.argv[1:]


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def pngs(raiz):
    for d, _, fs in os.walk(raiz):
        for f in fs:
            if f.lower().endswith(".png"):
                yield os.path.join(d, f)


vivo = set()
for r in VIVAS:
    n = 0
    for p in pngs(r):
        vivo.add(md5(p)); n += 1
    print("viva", r, n, flush=True)
for r in CAND:
    tot = rep = 0
    mb_rep = mb_tot = 0
    for p in pngs(r):
        s = os.path.getsize(p); tot += 1; mb_tot += s
        if md5(p) in vivo:
            rep += 1; mb_rep += s
    print(f"cand {r}: {rep} de {tot} PNG repetidos en carpeta viva ({mb_rep/2**20:.0f} de {mb_tot/2**20:.0f} MB)", flush=True)
