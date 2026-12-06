r"""S35a, línea base roja 1 de la enmienda 2: con las enmiendas apagadas, s35a_medir.py tiene que dar exactamente la
primera medida (resultados/s35a_medida_2026-12-03.json). Compara campo por campo y dice qué difiere.

Por qué: si el código de las enmiendas tocó algo del camino viejo, la diferencia aparece aquí antes de medir nada nuevo.
Uso: python -I -B s35a_comparar_base.py <s35a_medida_..._base.json>
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
RES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resultados")
IGNORAR = {"segundos", "enmiendas"}


def diferencias(a, b, ruta=""):
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            if k in IGNORAR:
                continue
            if k not in a or k not in b:
                out.append(f"{ruta}/{k}: sólo en {'la nueva' if k in b else 'la vieja'}")
            else:
                out += diferencias(a[k], b[k], f"{ruta}/{k}")
        return out
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in diferencias(x, y, f"{ruta}[{i}]")]
    return [] if a == b else [f"{ruta}: {a!r} contra {b!r}"]


vieja = json.load(open(os.path.join(RES, "s35a_medida_2026-12-03.json"), encoding="utf-8"))
nueva = json.load(open(sys.argv[1], encoding="utf-8"))
d = diferencias(vieja, nueva)
print("EXACTA" if not d else f"{len(d)} diferencias")
for x in d:
    print(" ", x)
sys.exit(0 if not d else 1)
