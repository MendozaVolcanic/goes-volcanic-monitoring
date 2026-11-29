r"""S32b: lo que VOLCAT publicó sobre Sabancaya, día por día, contra lo que vio el IGP. Descriptivo, sin GOES.

El IGP-CENVUL publica un reporte diario (16 h local, 21 UTC) que dice si hubo emisiones de CENIZA o sólo de gas y
vapor, y su altura sobre la cima (leídos de los 32 PDF en D:\goes_notas\s32\s32b\igp_reportes_diarios\, 28-10 a
28-11-2026). Si VOLCAT publica tanto o más en días de sólo gas que en días de ceniza, su vía pluma no está
siguiendo la ceniza que ve el observatorio en Sabancaya. Salida: ../resultados/s32b_igp_vs_volcat.csv.
"""
import csv
from collections import defaultdict
from pathlib import Path

RES = Path(__file__).resolve().parents[1] / "resultados"
# (tipo, altura sobre la cima en m) del reporte diario del IGP, transcritos de los PDF
IGP = {"2026-10-30": ("gas", 200), "2026-10-31": ("gas", 600), "2026-11-01": ("ceniza", 800),
       "2026-11-02": ("gas", 200), "2026-11-03": ("gas", 300), "2026-11-04": ("gas", 600),
       "2026-11-05": ("ceniza", 300), "2026-11-06": ("gas", 200), "2026-11-07": ("gas", 200),
       "2026-11-08": ("gas", 300), "2026-11-09": ("gas", 100), "2026-11-10": ("gas", 100),
       "2026-11-11": ("gas", 100), "2026-11-12": ("gas", 100), "2026-11-13": ("gas", 100),
       "2026-11-14": ("gas", 100), "2026-11-15": ("gas", 100), "2026-11-16": ("gas", 200),
       "2026-11-17": ("gas", 300), "2026-11-18": ("ceniza", 400), "2026-11-19": ("gas", 400),
       "2026-11-20": ("gas", 300), "2026-11-21": ("gas", 300), "2026-11-22": ("gas", 300),
       "2026-11-23": ("gas", 300), "2026-11-24": ("gas", 800), "2026-11-25": ("gas", 500),
       "2026-11-26": ("ceniza", 200), "2026-11-27": ("ceniza", 800), "2026-11-28": ("ceniza", 400)}


def main():
    d = defaultdict(lambda: [0, 0, 0])
    for r in csv.DictReader(open(RES / "s32b_volcat_por_cuadro.csv", encoding="utf-8")):
        if r["volcan"] != "sabancaya":
            continue
        x = d[r["cuadro"][:10]]
        x[0] += r["estado"] == "P"
        x[1] += r["estado"] in ("P", "N")
        x[2] += r["nacimiento"] == "1"
    filas = []
    for dia, (tipo, alt) in sorted(IGP.items()):
        if dia not in d:
            continue
        p, n, nac = d[dia]
        filas.append({"dia": dia, "igp": tipo, "altura_m": alt, "volcat_P": p, "cuadros": n, "nacimientos": nac,
                      "frac_P": round(p / n, 3) if n else ""})
        print(filas[-1])
    with open(RES / "s32b_igp_vs_volcat.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    for t in ("ceniza", "gas"):
        fr = [x["frac_P"] for x in filas if x["igp"] == t]
        print(t, "días", len(fr), "fracción P media", round(sum(fr) / len(fr), 3) if fr else "")


if __name__ == "__main__":
    main()
