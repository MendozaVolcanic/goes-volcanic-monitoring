r"""S47 frente C: barrido de canales ABI por carpeta, con la regla de S33 y S35c sin cambios.

Por qué: saber qué bandas de GOES-19 siguen sin usarse después de S46. Lee sólo los .py de docs/own_volcat
(no abre datos). Marca aparte las carpetas del tramo s33b a s46.
Control positivo: C10 en beta73, C02 y C05 en s31f, C07 en vrp_nocturno; y del tramo, C13 en s36c y C05 en s42a.
Uso: python -I -B c_canales.py   (escribe ../resultados/c_canales.json y c_canales.txt)
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]          # docs/own_volcat
SALIDA = Path(__file__).resolve().parents[1] / "resultados"
EXCLUIR = ("s33_auditoria", "s35c_mapa_vias", "s47_auditoria_fable")
TRAMO = re.compile(r"^s(33b|3[4-9]|4[0-6])")


def patrones():
    pats = {}
    for b in range(1, 17):
        alts = [rf"(?<![0-9L])C{b:02d}(?![0-9])",
                rf"\b[Bb][Aa][Nn][Dd][a-zA-Z]*\s*[=:]?\s*{b}\b(?!\.)"]
        pats[b] = re.compile("|".join(alts))
    lista = re.compile(r"[Bb][Aa][Nn][Dd][a-z]*\s*[=:]?\s*[\(\[]([0-9 ,]+)[\)\]]")
    return pats, lista


def main():
    pats, lista = patrones()
    por = defaultdict(lambda: defaultdict(list))
    for py in sorted(RAIZ.rglob("*.py")):
        rel = py.relative_to(RAIZ)
        if rel.parts[0] in EXCLUIR:
            continue
        carpeta = rel.parts[0] if len(rel.parts) > 1 else "(raiz)"
        for n, linea in enumerate(py.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if linea.lstrip().startswith("#"):
                continue
            for b, p in pats.items():
                if p.search(linea):
                    por[carpeta][b].append(f"{rel.as_posix()}:{n}")
            for m in lista.finditer(linea):
                for x in re.findall(r"\d+", m.group(1)):
                    if 1 <= int(x) <= 16:
                        por[carpeta][int(x)].append(f"{rel.as_posix()}:{n}")
    total = {f"C{b:02d}": sorted(c for c in por if por[c].get(b)) for b in range(1, 17)}
    tramo = {k: [c for c in v if TRAMO.match(c)] for k, v in total.items()}
    control = {"beta73 C10": "beta73" in total["C10"], "s31f C02": "s31f_luz_reflejada" in total["C02"],
               "s31f C05": "s31f_luz_reflejada" in total["C05"], "vrp_nocturno C07": "vrp_nocturno" in total["C07"],
               "s36c C13": "s36c_limite_rt" in total["C13"], "s42a C05": "s42a_c05" in total["C05"]}
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "c_canales.json").write_text(json.dumps(
        {"control_positivo": control, "todas": total, "tramo_s33b_s46": tramo,
         "ejemplos_tramo": {c: {f"C{b:02d}": v[:2] for b, v in sorted(d.items())}
                            for c, d in sorted(por.items()) if TRAMO.match(c)}},
        ensure_ascii=False, indent=1), encoding="utf-8")
    lineas = [f"control positivo: {control}"]
    for k in total:
        lineas.append(f"{k}: {len(total[k]):3d} carpetas en total; en el tramo: {', '.join(tramo[k]) or 'ninguna'}")
    (SALIDA / "c_canales.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(lineas))
    return 0 if all(control.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
