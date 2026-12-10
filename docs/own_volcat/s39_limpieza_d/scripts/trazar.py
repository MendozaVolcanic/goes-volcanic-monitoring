"""Corre un script y anota cada ruta de D: que abre o lista (audit hook), mas los modulos cargados.

Uso: python -I trazar.py <salida.json> <script.py> [args...]
"""
import json
import os
import runpy
import sys

salida = sys.argv[1]
script = os.path.abspath(sys.argv[2])
args = sys.argv[3:]
vistos = set()


def hook(evento, a):
    if evento in ("open", "os.listdir", "os.scandir", "glob.glob", "os.stat"):
        try:
            p = a[0]
            if isinstance(p, bytes):
                p = p.decode(errors="ignore")
            p = os.fspath(p) if not isinstance(p, int) else None
        except Exception:
            return
        if p and p[:2].upper() == "D:":
            vistos.add(os.path.normpath(p))


sys.addaudithook(hook)
sys.argv = [script] + args
os.chdir(os.path.dirname(os.path.abspath(script)))
sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
codigo = 0
try:
    runpy.run_path(script, run_name="__main__")
except SystemExit as e:
    codigo = e.code
finally:
    mods = sorted({getattr(m, "__file__", None) or "" for m in list(sys.modules.values())})
    mods = [m for m in mods if "own_volcat" in m.replace("\\", "/")]
    with open(salida, "w", encoding="utf-8") as f:
        json.dump({"script": script, "args": args, "salida": codigo,
                   "rutas": sorted(vistos), "modulos": mods}, f, indent=1)
