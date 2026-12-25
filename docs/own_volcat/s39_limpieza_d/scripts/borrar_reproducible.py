"""Borra los datos reproducibles de lineas cerradas del Goes en D: (S39, 10-12-2026).

Uso: python -I borrar_reproducible.py inventario.csv grupos.py manifiesto.csv [--borrar]
Sin --borrar solo cuenta y escribe el manifiesto. Se borran solo archivos de datos de las carpetas del grupo
"borrar" de grupos.py; se quedan guiones, notas, JSON, CSV, logs, todo lo de SSEC y los PNG de VOLCAT.
"""
import csv
import os
import sys

inv, grupos_py, manifiesto = sys.argv[1:4]
BORRAR = "--borrar" in sys.argv
ns = {}
src = open(grupos_py, encoding="utf-8").read()
exec(src.split("r = list(")[0], ns)          # solo las listas VIVO, UNICA y DOCS
VIVO, UNICA, DOCS = ns["VIVO"], ns["UNICA"], ns["DOCS"]

DATOS = {".npz", ".npy", ".tif", ".tiff", ".pkl", ".data", ".header"}
PNG_VOLCAT_SE_QUEDA = [r"goes_notas\local_f3a7d295\h12_datos", r"goes_cache\h13\shim"]

carpetas = []
for x in csv.DictReader(open(inv, encoding="utf-8-sig")):
    d = x["Dir"]
    rel = d[3:]
    if any(rel.startswith(p) for p in VIVO + UNICA + DOCS):
        continue
    carpetas.append(d)

filas, total = [], 0
for d in carpetas:
    suelto = d.endswith(r"\(archivos sueltos)")
    raiz = d[: -len(r"\(archivos sueltos)")] if suelto else d
    if suelto:
        it = [(raiz, [], [f for f in os.listdir(raiz) if os.path.isfile(os.path.join(raiz, f))])]
    else:
        def _sin_uniones(r):
            # Nunca entrar a uniones ni enlaces: en h12_datos apuntan a cache_rescatada, que S35a y S36a usan.
            for base, ds, fs in os.walk(r):
                ds[:] = [x for x in ds if not (os.path.isjunction(os.path.join(base, x))
                                               or os.path.islink(os.path.join(base, x)))]
                yield base, ds, fs
        if os.path.isjunction(raiz) or os.path.islink(raiz):
            continue
        it = _sin_uniones(raiz)
    for base, _, fs in it:
        for f in fs:
            p = os.path.join(base, f)
            ext = os.path.splitext(f)[1].lower()
            ok = ext in DATOS
            if ext == ".png":
                volcat = "ash_" in f.lower() or "volcat" in f.lower()
                en_excl = any(p[3:].startswith(e) for e in PNG_VOLCAT_SE_QUEDA)
                ok = not volcat and not en_excl
            if ok:
                s = os.path.getsize(p)
                filas.append((p, s))
                total += s

with open(manifiesto, "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["ruta", "bytes"])
    w.writerows(filas)
print(f"{len(filas)} archivos, {total / 2**30:.2f} GB en {len(carpetas)} carpetas; borrar={BORRAR}", flush=True)
if BORRAR:
    hechos = err = 0
    for p, _ in filas:
        try:
            os.remove(p)
            hechos += 1
        except OSError as e:
            err += 1
            print("ERROR", p, e)
    print(f"borrados {hechos}, errores {err}")
