r"""S32b: resumen por volcán y día de los avisos del VAAC de Washington (s32b_vaac_washington.csv).

Por aviso: nivel de vuelo máximo de la nube observada o estimada (FL, centenas de pies sobre
el nivel del mar), y si el pronosticador dice que la ceniza se VIO en satélite. La lectura es
por oración del campo RMK: una oración que nombra el satélite (STLT, SAT) cuenta como "no visto"
si dice NOT/UNABLE y como "visto" si dice OBS/OBSD/DETECTED/DTC/SEEN/VISIBLE/IDENTIF sin negación.
Salida: ../resultados/s32b_vaac_por_dia.csv. Descriptivo, no mira GOES ni VOLCAT.
"""
from __future__ import annotations

import csv
import re
from collections import defaultdict
from pathlib import Path

RES = Path(__file__).resolve().parents[1] / "resultados"
SAT = re.compile(r"\b(STLT|SAT|SATELLITE|GOES)\b")
NEG = re.compile(r"\b(NOT|UNABLE|NO VA)\b")
POS = re.compile(r"\b(OBS|OBSD|OBSERVED|DETECTED|DTC|DTCD|SEEN|VISIBLE|IDENTIF\w*|DISCERNIBLE)\b")


def visto_en_satelite(rmk: str) -> str:
    si = no = False
    for o in re.split(r"\.\s+", rmk):
        if not SAT.search(o):
            continue
        if NEG.search(o):
            no = True
        elif POS.search(o):
            si = True
    return "si" if si else ("no" if no else "sin_dato")


def main():
    filas = list(csv.DictReader(open(RES / "s32b_vaac_washington.csv", encoding="utf-8")))
    dia = defaultdict(lambda: {"avisos": 0, "fl_max": 0, "visto_sat": 0, "no_visto_sat": 0})
    for r in filas:
        d = dia[(r["volcan"], r["dtg"][:8])]
        d["avisos"] += 1
        fl = [int(x) for x in re.findall(r"FL(\d{3})", r["obs_va_cld"])]
        d["fl_max"] = max([d["fl_max"]] + fl)
        v = visto_en_satelite(r["rmk"])
        d["visto_sat"] += v == "si"
        d["no_visto_sat"] += v == "no"
    with open(RES / "s32b_vaac_por_dia.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["volcan", "dia", "avisos", "fl_max", "km_snm_max", "avisos_visto_sat", "avisos_no_visto_sat"])
        for (v, dd), d in sorted(dia.items()):
            w.writerow([v, dd, d["avisos"], d["fl_max"], round(d["fl_max"] * 100 * 0.3048 / 1000, 1),
                        d["visto_sat"], d["no_visto_sat"]])
    for v in sorted({k[0] for k in dia}):
        ds = [d for k, d in dia.items() if k[0] == v and "20261030" <= k[1] <= "20261128"]
        print(f"{v:13s} días con aviso {len(ds):2d}/30  días visto en satélite {sum(d['visto_sat'] > 0 for d in ds):2d}  "
              f"FL máx {max(d['fl_max'] for d in ds) if ds else 0}")


if __name__ == "__main__":
    main()
