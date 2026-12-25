"""Clasifica el inventario de D: del Goes en vivo / unica copia / documentos / reproducible sin uso."""
import csv
import sys

VIVO = [r"goes_notas\s35\s35a", r"goes_notas\s20b", r"goes_notas\s21\a1", r"goes_notas\s21\a2", r"goes_notas\s31\s31g",
        r"goes_notas\s22\s22b", r"goes_notas\s22\volcat_png", r"goes_notas\s23\s23b", r"goes_notas\s25\s25a",
        r"goes_notas\local_f3a7d295\cache_rescatada", r"goes_cache\etapa3_chillan", r"goes_notas\s35\s35e",
        r"goes_notas\s36\s36a", r"goes_notas\s32\s32c", r"goes_notas\s38", r"goes_notas\s36\s36e",
        r"goes_notas\s31\s31d", r"goes_notas\s27\s27a", r"goes_notas\s26\s26a", r"goes_notas\s33\s33b",
        r"goes_notas\volcat_validacion_copia", r"goes_notas\busqueda_2026-11-20", r"goes_notas\s37"]
UNICA = [r"goes_notas\s32\s32b", r"goes_notas\s16\modo_dia", r"goes_notas\s23\volcat_png", r"goes_cache\h13\png",
         r"goes_notas\s17\paquetes", r"goes_cache\volcat_test_mauna_loa", r"goes_notas\busqueda_2026-11-21",
         r"goes_notas\local_f3a7d295\capa_volcat_union"]
DOCS = [r"goes_notas\local_1055cba6\pdfs", r"goes_notas\s35\s35d", r"goes_notas\s21\biblio",
        r"goes_notas\s19\s19i_papers", r"goes_notas\s16\sitio"]

r = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")))
g = {"vivo": [], "unica": [], "docs": [], "borrar": []}
for x in r:
    d = x["Dir"][3:]
    mb = float(x["MB"].replace(",", "."))
    k = ("vivo" if any(d.startswith(p) for p in VIVO) else "unica" if any(d.startswith(p) for p in UNICA)
         else "docs" if any(d.startswith(p) for p in DOCS) else "borrar")
    g[k].append((mb, d, x["Ext"]))
for k, v in g.items():
    v.sort(reverse=True)
    print(f"## {k}: {sum(m for m, _, _ in v) / 1024:.2f} GB en {len(v)} carpetas")
    for m, d, e in v:
        if m >= 30 or k != "borrar":
            print(f"   {m:7.0f} MB  {d}   {e}")
