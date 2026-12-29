r"""S47 frente C: signo de 8,4 menos 11,2 um en los píxeles con firma de ceniza del control positivo S39.

Lee sólo docs/own_volcat/s39_control_positivo/resultados/diagnostico_tri_posterior.txt (ya en el repo).
Por evento con píxeles marcados por la BTD sola: mediana de (BT8,4 - BT11,2) en esos píxeles menos la mediana
del cielo despejado de sus días de control. P08 (Chillán, 27-11-2026) se deja fuera: cae en la ventana ciega de S36a.
POST HOC y descriptivo: los píxeles los eligió la BTD < -1 K en 100 km y algunos pueden no ser pluma.
Uso: python -I -B c_s39_signo_84.py
"""
import json
import statistics
import sys
from pathlib import Path

TXT = Path(__file__).resolve().parents[3] / "s39_control_positivo" / "resultados" / "diagnostico_tri_posterior.txt"
SALIDA = Path(__file__).resolve().parents[1] / "resultados" / "c_s39_signo_84.json"


def main():
    filas = []
    for linea in TXT.read_text(encoding="utf-8").splitlines():
        if linea.startswith("#") or linea.startswith("id ") or "|" not in linea:
            continue
        izq, der = linea.split("|")
        ctrl = float(der.split()[-1])
        p = izq.split()
        ident = p[0]
        # las columnas numéricas van al final de la parte izquierda: pix med p10 p90 med2 pasan
        pix, med = p[-6], p[-5]
        if pix == "0" or med == "-" or ident == "P08":
            continue
        filas.append({"id": ident, "pix_btd": int(pix), "mediana_84_112": float(med), "despejado_ctrl": ctrl,
                      "diferencia_K": round(float(med) - ctrl, 2)})
    dif = [f["diferencia_K"] for f in filas]
    res = {"eventos_con_pixeles": len(filas), "con_diferencia_positiva": sum(d > 0 for d in dif),
           "mediana_diferencia_K": statistics.median(dif), "min_K": min(dif), "max_K": max(dif), "filas": filas,
           "aviso": "post hoc; P08 fuera por la ventana ciega; píxeles elegidos por BTD < -1 K"}
    SALIDA.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print({k: v for k, v in res.items() if k != "filas"})
    for f in filas:
        print(f)


if __name__ == "__main__":
    main()
