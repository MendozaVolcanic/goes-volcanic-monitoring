r"""S34b: clase de VOLCAT de cada cuadro y de cada día desde el 28-11-2026, con la regla de S22b, para el gatillo de
criterio_2026-12-02.md §3 y §5 (commit 70d12a4, empujado antes de contar), con la enmienda 1 (commit 02908fb).

Por qué: la prueba por día de tarde necesita días CON (algún cuadro P en 16:50 a 21:00 UTC) y SIN (ni P ni "otro" en
todo el día, VOLCAT leído en 21 de 26 cuadros de la franja). Contar no es medir: este script no baja GOES ni corre el
detector; sólo lee los PNG de SSEC que guarda s33_cosechar_chillan_desde.py en D: y escribe la clase por cuadro
(como frames_calor.csv). Se corre cada semana, después de la cosecha.

Uso: python -I -B s34b_contar.py HASTA   (HASTA = último día completo, AAAA-MM-DD)
"""
import csv
import json
import os
import sys
from datetime import datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
OV = os.path.abspath(os.path.join(AQUI, "..", ".."))
RES = os.path.join(os.path.dirname(AQUI), "resultados")
sys.path.insert(0, os.path.join(OV, "s22b_pluma_vs_nubes", "scripts"))

DESDE = datetime(2026, 11, 28)
PNG_S32C = r"D:\goes_notas\s32\s32c\volcat\Chile_Central_2_km\frames"
FRANJA = set(range(101, 127))                   # 16:50 a 21:00 UTC
MIN_VOLCAT_FRANJA = 21


def clase_dia(cl_dia):
    """cl_dia: {slot: clase}. Devuelve CON, SIN o fuera (con el motivo). Regla de la enmienda 1 (02-12-2026): el día SIN
    acepta "otro" fuera de la franja; un P a cualquier hora sigue dejando el día fuera si no está en la franja."""
    pf = [s for s, c in cl_dia.items() if c == "P" and s in FRANJA]
    if pf:
        return "CON", f"{len(pf)} P en la franja"
    if any(c == "P" for c in cl_dia.values()):
        return "fuera", "P sólo fuera de la franja"
    n_otro_f = sum(1 for s, c in cl_dia.items() if c == "otro" and s in FRANJA)
    if n_otro_f:
        return "fuera", f"{n_otro_f} 'otro' en la franja"
    nf = sum(1 for s in cl_dia if s in FRANJA)
    if nf < MIN_VOLCAT_FRANJA:
        return "fuera", f"VOLCAT en {nf} de 26 cuadros de la franja"
    return "SIN", f"VOLCAT en {nf} de 26 cuadros de la franja"


def pruebas():
    assert clase_dia({101: "P"})[0] == "CON"
    assert clase_dia({50: "P", **{s: "N" for s in FRANJA}})[0] == "fuera"
    assert clase_dia({s: "N" for s in FRANJA})[0] == "SIN"
    assert clase_dia({**{s: "N" for s in FRANJA}, 10: "otro"})[0] == "SIN"          # enmienda 1
    assert clase_dia({**{s: "N" for s in FRANJA}, 110: "otro"})[0] == "fuera"
    assert clase_dia({s: "N" for s in list(FRANJA)[:20]})[0] == "fuera"


def main(hasta):
    pruebas()
    import s22b_volcat_clases as VC
    VC.PNG_DIRS[:] = [PNG_S32C] + VC.PNG_DIRS
    fin = datetime.strptime(hasta, "%Y-%m-%d")
    dias, d = [], DESDE
    while d <= fin:
        dias.append(f"{d:%Y-%m-%d}")
        d += timedelta(days=1)
    vecinos = {f"{DESDE - timedelta(days=1):%Y-%m-%d}", f"{fin + timedelta(days=1):%Y-%m-%d}"}
    inv = VC.inventario(set(dias) | vecinos)     # los días vecinos sólo para la regla de ±60 min de N
    cl = VC.clases(inv)
    por_dia = {x: {} for x in dias}
    filas = []
    for dt in sorted(cl):
        f = f"{dt:%Y-%m-%d}"
        if f in por_dia:
            s = dt.hour * 6 + dt.minute // 10
            por_dia[f][s] = cl[dt]
            filas.append([f"{dt:%Y-%m-%d %H:%M}", cl[dt]])
    os.makedirs(RES, exist_ok=True)
    with open(os.path.join(RES, "s34b_clases_desde_2811.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["dt", "clase"])
        w.writerows(filas)
    resumen = {}
    for x in dias:
        c = por_dia[x]
        k, motivo = clase_dia(c)
        cnt = {q: sum(1 for v in c.values() if v == q) for q in ("P", "N", "otro")}
        cntf = {q: sum(1 for s, v in c.items() if v == q and s in FRANJA) for q in ("P", "N", "otro")}
        resumen[x] = {"clase_dia": k, "motivo": motivo, "cuadros_volcat": len(c), "dia": cnt, "franja": cntf}
        print(x, k, motivo, "| día", cnt, "| franja", cntf, flush=True)
    n = {k: sum(1 for v in resumen.values() if v["clase_dia"] == k) for k in ("CON", "SIN", "fuera")}
    out = {"criterio": "criterio_2026-12-02.md (70d12a4) con enmienda_1_2026-12-02.md (02908fb)", "hasta": hasta, "por_dia": resumen, "totales": n,
           "nota": "gatillo (§5) además exige la compuerta del anillo en 6 cuadros de la franja (ACMF); no evaluada aquí"}
    json.dump(out, open(os.path.join(RES, f"s34b_conteo_{hasta}.json"), "w", encoding="utf-8"), ensure_ascii=False,
              indent=1)
    print("totales:", n)


if __name__ == "__main__":
    main(sys.argv[1])
