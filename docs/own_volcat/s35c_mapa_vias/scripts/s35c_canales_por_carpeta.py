r"""S35c (copia del barrido de S33, sin cambiar la regla; sólo cambia la carpeta de salida): qué canales ABI menciona el código de cada carpeta de docs/own_volcat.

Por qué existe: la pregunta Q2 de la auditoría (qué bandas nunca se usaron) la contestan los auditores leyendo
informes. Este barrido la contesta por otro camino, leyendo sólo los scripts .py, para que las dos lecturas se
puedan contrastar (regla 1 de la guía de auditorías: dos herramientas que no comparten el eslabón roto).

Qué cuenta como mención de un canal en un script (versión estricta, 01-12-2026):
- el nombre ABI "C01" a "C16" (también dentro de "M6C14", "CMIP_C07", etc.);
- un número de banda 1 a 16 junto a la palabra band/banda: "band=14", "banda 14", "bandas=(11, 14, 15)".
La primera versión contaba también longitudes de onda escritas como número (6.2, 6.9, 0.47) y números entre comillas;
daba falsos positivos (tamaños de figura 12.4 x 6.9, formatos "+6.2f", nombres de escena Landsat "LC08", claves de
mes "11"/"12") y se sacó. Por eso un script que nombra la banda sólo por su longitud de onda ("bt11", "11 um") no
aparece aquí.

Es un piso, no un techo: un script que recibe la banda por argumento desde otro módulo no aparece aquí. Y es un techo
para "usó": mencionar no es usar en la decisión. Sirve para encontrar lo que NO aparece en ninguna parte.

Control positivo (línea base roja): tiene que encontrar C10 (7,3 µm) en beta73, C02 y C05 en s31f_luz_reflejada, y
C07 (3,9 µm) en vrp_nocturno. Si no, el barrido es ciego y su "nunca" no vale.

Uso: python -I -B s35c_canales_por_carpeta.py  (escribe ../resultados/canales_por_carpeta.csv y .json)
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]          # docs/own_volcat
SALIDA = Path(__file__).resolve().parents[1] / "resultados"

LONGITUDES = {
    1: ("0.47",), 2: ("0.64",), 3: ("0.86",), 4: ("1.37",), 5: ("1.6", "1.61"), 6: ("2.2", "2.24"),
    7: ("3.9",), 8: ("6.2", "6.19"), 9: ("6.9", "6.93"), 10: ("7.3", "7.34"), 11: ("8.4", "8.44", "8.5"),
    12: ("9.6", "9.61"), 13: ("10.3", "10.33"), 14: ("11.2", "11.21"), 15: ("12.3", "12.29"), 16: ("13.3", "13.28"),
}


def patrones():
    pats = {}
    for b, ls in LONGITUDES.items():
        # (?<![0-9L]): "LC08"/"LC09" son escenas Landsat, no canales ABI
        alts = [rf"(?<![0-9L])C{b:02d}(?![0-9])",
                rf"\b[Bb][Aa][Nn][Dd][a-zA-Z]*\s*[=:]?\s*{b}\b(?!\.)"]
        pats[b] = re.compile("|".join(alts))
    # listas de bandas: (11, 14, 15) o [7, 14] junto a la palabra band/banda
    lista = re.compile(r"[Bb][Aa][Nn][Dd][a-z]*\s*[=:]?\s*[\(\[]([0-9 ,]+)[\)\]]")
    return pats, lista


def main() -> int:
    pats, lista = patrones()
    por_carpeta: dict[str, dict[int, list[str]]] = defaultdict(lambda: defaultdict(list))
    for py in sorted(RAIZ.rglob("*.py")):
        rel = py.relative_to(RAIZ)
        if rel.parts[0] in ("s33_auditoria", "s35c_mapa_vias"):
            continue
        carpeta = rel.parts[0] if len(rel.parts) > 1 else "(raiz)"
        for n, linea in enumerate(py.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if linea.lstrip().startswith("#"):
                continue
            for b, p in pats.items():
                if p.search(linea):
                    por_carpeta[carpeta][b].append(f"{rel.as_posix()}:{n}")
            for m in lista.finditer(linea):
                for x in re.findall(r"\d+", m.group(1)):
                    if 1 <= int(x) <= 16:
                        por_carpeta[carpeta][int(x)].append(f"{rel.as_posix()}:{n}")
    SALIDA.mkdir(parents=True, exist_ok=True)
    with (SALIDA / "canales_por_carpeta.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["carpeta"] + [f"C{b:02d}" for b in range(1, 17)])
        for c in sorted(por_carpeta):
            w.writerow([c] + [len(por_carpeta[c].get(b, [])) for b in range(1, 17)])
    total = {f"C{b:02d}": sorted(c for c in por_carpeta if por_carpeta[c].get(b)) for b in range(1, 17)}
    ejemplos = {c: {f"C{b:02d}": v[:3] for b, v in sorted(d.items())} for c, d in sorted(por_carpeta.items())}
    (SALIDA / "canales_por_carpeta.json").write_text(
        json.dumps({"carpetas_por_canal": total, "ejemplos": ejemplos}, indent=1, ensure_ascii=False),
        encoding="utf-8")
    control = {"beta73 C10": "beta73" in total["C10"], "s31f C02": "s31f_luz_reflejada" in total["C02"],
               "s31f C05": "s31f_luz_reflejada" in total["C05"], "vrp_nocturno C07": "vrp_nocturno" in total["C07"]}
    print("control positivo:", control)
    for k, v in total.items():
        print(f"{k}: {len(v):3d} carpetas  {', '.join(v[:8])}{' ...' if len(v) > 8 else ''}")
    return 0 if all(control.values()) else 2


if __name__ == "__main__":
    sys.exit(main())
