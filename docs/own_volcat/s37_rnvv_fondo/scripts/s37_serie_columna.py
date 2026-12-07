r"""S37: serie diaria "Altura de columna de gas y/o piroclastos" del gráfico multiparamétrico del OVDAS para Nevados
de Chillán, leída de la captura de Wayback del 24-05-2025 (27-05-2024 a 24-05-2025).

Por qué: el programa VOLCAT propio usa oct-nov 2024 (S25b) y oct-nov 2025 (S23 en adelante) como fondo "sin pluma".
Esta serie es el único dato oficial diario encontrado sobre columnas visibles en esos años. No lee GOES.

Uso: python -I -B s37_serie_columna.py <multiparametrico_20250524.html> <salida.json>
La página es un gráfico Plotly; la traza viene con el nombre escapado ("Altura de columna<br>de gas...") y
luego sus listas "x" (fechas) e "y" (metros). Días sin valor o con 0 no cuentan.
"""
import collections
import json
import re
import sys

NOMBRE = "Altura de columna"


def main(html, salida):
    t = open(html, encoding="utf-8", errors="replace").read()
    i = t.find(NOMBRE)
    if i < 0:
        sys.exit("no está la traza " + NOMBRE)
    seg = t[i:i + 400000]
    xs = json.loads("[" + re.search(r'"x":\[(.*?)\]', seg).group(1) + "]")
    ys = json.loads("[" + re.search(r'"y":\[(.*?)\]', seg).group(1) + "]")
    if len(xs) != len(ys):
        sys.exit(f"x e y de distinto largo: {len(xs)} y {len(ys)}")
    dias = [(x[:10], float(y)) for x, y in zip(xs, ys) if y not in (None, 0)]
    por_mes = collections.defaultdict(list)
    for d, y in dias:
        por_mes[d[:7]].append({"dia": d, "altura_m": y})
    out = {"fuente": "OVDAS, gráfico multiparamétrico de Nevados de Chillán, captura Wayback 24-05-2025",
           "serie": "Altura de columna de gas y/o piroclastos (m sobre el cráter)",
           "dias_en_la_traza": len(xs), "dias_con_valor": len(dias),
           "por_mes": {m: {"dias": len(v), "max_m": max(e["altura_m"] for e in v), "detalle": v}
                       for m, v in sorted(por_mes.items())}}
    with open(salida, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for m, v in out["por_mes"].items():
        print(m, v["dias"], "días, máx", v["max_m"], "m")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
