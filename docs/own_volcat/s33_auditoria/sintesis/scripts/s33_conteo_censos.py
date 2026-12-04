r"""S33, síntesis: conteo por palabra clave de las columnas clase_causa_Q4, meta y verdad de los cuatro censos.

Por qué existe: la tabla de causas de "sin poder" del INFORME sale de aquí. Es un conteo por palabra clave sobre
texto libre escrito por cuatro auditores distintos: sirve para el orden de magnitud, no como cifra exacta. Una fila
puede caer en varias causas. El censo C1 incluye planes y documentos además de pruebas.

Uso: python -I -B s33_conteo_censos.py  (desde esta carpeta; escribe ../resultados/conteo_censos.txt)
"""
import collections
import re
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).resolve().parents[2]
CAUSAS = [("pocos días o eventos", r"poc[oa]s"), ("controles contaminados", r"contamin"), ("nubes", r"nub"),
          ("piso del nulo", r"piso"), ("pluma bajo la resolución", r"resoluci|subp"),
          ("dependencia entre cuadros", r"dependen"), ("diseño que no puede ganar o perder", r"no puede|diseñ")]
VERDADES = ("volcat", "reav", "ovdas", "landsat", "sentinel", "cámara", "camara", "vaac", "igp", "ninguna")

lineas = []
causas, meta, verdad, n = collections.Counter(), collections.Counter(), collections.Counter(), 0
for c in ("c1", "c2", "c3", "c4"):
    d = pd.read_csv(AQUI / c / "censo.csv", encoding="utf-8")
    n += len(d)
    lineas.append(f"{c}: {len(d)} filas")
    for v in d["clase_causa_Q4"].fillna(""):
        for k, pat in CAUSAS:
            if re.search(pat, v, re.I):
                causas[k] += 1
    for v in d["meta"].fillna(""):
        meta["reproducir VOLCAT" if re.search("volcat", v, re.I) else ("pluma" if re.search("pluma", v, re.I) else "otra")] += 1
    for v in d["verdad"].fillna(""):
        for k in VERDADES:
            if k in v.lower():
                verdad[k] += 1
lineas += [f"filas: {n}", f"causas Q4: {causas.most_common()}", f"meta: {dict(meta)}", f"verdad: {dict(verdad)}"]
salida = AQUI / "sintesis" / "resultados" / "conteo_censos.txt"
salida.write_text("\n".join(lineas) + "\n", encoding="utf-8")
print("\n".join(lineas))
