r"""S47 frente C: cruce descriptivo entre el registro de verdad fina de S41 (12 mañanas) y los disparos ya
guardados de la unión S26a (D:\goes_notas\s26\s26a\tabla_2026.csv). Sólo lectura; nada posterior al 24-11-2026.

Por qué: S34a y S34c contaron como "días de 2026 sin VOLCAT" (costo C2) días en que S41 vio después una emisión en
la imagen fina. Aquí se mira, sin decidir nada, qué hizo el detector guardado a la hora de cada pasada.
Es POST HOC y descriptivo: 12 mañanas no prueban nada.
Uso: python -I -B c_cruce_s41_s26a.py
"""
import csv
import json
import sys
from pathlib import Path

TABLA = Path(r"D:\goes_notas\s26\s26a\tabla_2026.csv")
SALIDA = Path(__file__).resolve().parents[1] / "resultados" / "c_cruce_s41_s26a.json"
# rótulos de docs/own_volcat/s41_dosis_pasadas/resultados/contornos_2026-12-24.md
S41 = {"2026-09-21": "SIN PLUMA VISIBLE", "2026-10-14": "BOCANADA", "2026-10-16": "BOCANADA",
       "2026-10-17": "SIN PLUMA VISIBLE", "2026-10-18": "BOCANADA", "2026-10-24": "BOCANADA",
       "2026-10-29": "BOCANADA", "2026-10-31": "PLUMA VISIBLE", "2026-11-02": "PLUMA VISIBLE",
       "2026-11-05": "SIN PLUMA VISIBLE", "2026-11-10": "PLUMA VISIBLE", "2026-11-13": "PLUMA VISIBLE",
       "2026-10-25": "retro (Landsat 8)", "2026-11-08": "retro (Sentinel-2C)"}
SIN_VOLCAT_S34 = {"2026-10-20", "2026-10-21", "2026-10-23", "2026-10-26", "2026-10-30", "2026-10-31",
                  "2026-11-01", "2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-06",
                  "2026-11-09", "2026-11-17", "2026-11-19", "2026-11-23"}
PASADA = ("14:20", "14:30", "14:40", "14:50", "15:00")


def main():
    filas = list(csv.DictReader(TABLA.open(encoding="utf-8")))
    out = {}
    for dia, rot in sorted(S41.items()):
        d = [f for f in filas if f["dia"] == dia]
        man = [f for f in d if "13:00" <= f["hora"] <= "16:40"]
        pas = [f for f in d if f["hora"] in PASADA]

        def cuenta(fs):
            ev = sum(1 for f in fs if f["ev_a"] == "1" or f["ev_z"] == "1")
            fa = sum(1 for f in fs if f["F_a"] == "1")
            fz = sum(1 for f in fs if f["F_z"] == "1")
            return {"cuadros": len(fs), "evaluados": ev, "disparo_anillo": fa, "disparo_zona": fz}
        out[dia] = {"s41": rot, "en_lista_sin_VOLCAT_de_S34": dia in SIN_VOLCAT_S34,
                    "clases_VOLCAT_pasada": sorted(set(f["clase"] for f in pas)),
                    "pasada_14:20_a_15:00": cuenta(pas), "manana_13:00_a_16:40": cuenta(man)}
    SALIDA.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    for k, v in out.items():
        print(k, v["s41"], "| lista sin VOLCAT:", v["en_lista_sin_VOLCAT_de_S34"], "| clases:", v["clases_VOLCAT_pasada"],
              "| pasada:", v["pasada_14:20_a_15:00"], "| mañana:", v["manana_13:00_a_16:40"])


if __name__ == "__main__":
    main()
