r"""S33, síntesis: arma docs/own_volcat/s33_auditoria/hallazgos.csv desde los cuatro CENSO.md.

Por qué existe: la guía de auditorías pide una tabla filtrable de hallazgos escrita con una biblioteca de CSV (una
escrita a mano corrió columnas sin error). Lee cada bloque "### NNN." de c1 a c4 y saca título, pregunta, archivo:línea,
confianza, gravedad y cómo reproducir. El veredicto del verificador se agrega a mano en VEREDICTOS (sólo los que pasaron
por V1 o V2, con su ID de afirmación).

Uso: python -I -B s33_hallazgos_csv.py
"""
import csv
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parents[2]

# id del hallazgo -> (afirmación del verificador, veredicto). Se llena con V1.md y V2.md.
VEREDICTOS: dict[str, tuple[str, str]] = {
    "301": ("V1 A1", "CONFIRMADO"), "302": ("V1 A2", "CONFIRMADO EN PARTE"), "401": ("V1 A3", "CONFIRMADO"),
    "403": ("V1 A4", "CONFIRMADO EN PARTE"), "201": ("V1 A5", "CONFIRMADO EN PARTE"),
    "304": ("V2 B1", "CONFIRMADO EN PARTE"), "411": ("V2 B1", "CONFIRMADO EN PARTE"),
    "101": ("V2 B2", "CONFIRMADO EN PARTE"), "208": ("V2 B2", "CONFIRMADO EN PARTE"),
    "303": ("V2 B3", "CONFIRMADO"), "402": ("V2 B3", "CONFIRMADO"),
    "305": ("V2 B4", "CONFIRMADO EN PARTE"), "414": ("V2 B4", "CONFIRMADO EN PARTE"),
    "407": ("V2 B5", "CONFIRMADO"), "314": ("V2 B5", "CONFIRMADO"), "204": ("V2 B6", "CONFIRMADO"),
}


def campo(bloque: str, nombre: str) -> str:
    m = re.search(rf"^-\s*{nombre}[^:]*:\s*(.*?)(?=^\s*-\s*[A-ZÁÉÍÓÚ][A-ZÁÉÍÓÚ :]+:|\Z)", bloque, re.S | re.M)
    return " ".join(m.group(1).split()) if m else ""


def main() -> int:
    filas = []
    for frente in ("c1", "c2", "c3", "c4"):
        t = (AQUI / frente / "CENSO.md").read_text(encoding="utf-8")
        for b in re.split(r"\n### ", t)[1:]:
            m = re.match(r"(\d{3})\.?\s*(.*)", b)
            if not m:
                continue
            hid, titulo = m.group(1), m.group(2).strip()
            g = re.search(r"GRAVEDAD[^0-9]{0,15}(\d)", b)
            c = re.search(r"CONFIANZA[^A-Z]{0,6}(CONFIRMADO|SOSPECHA)", b)
            v = VEREDICTOS.get(hid, ("", "sin verificar"))
            filas.append({
                "id": hid, "frente": frente, "titulo": titulo,
                "pregunta": campo(b, "PREGUNTA"),
                "archivo_linea": re.sub(r"^L[IÍ]NEA:\s*", "", campo(b, "ARCHIVO")),
                "confianza": (c.group(1).strip() if c else ""),
                "gravedad": (g.group(1) if g else ""),
                "comando_reproduccion": campo(b, "CÓMO REPRODUCIR"),
                "salida_cruda": f"docs/own_volcat/s33_auditoria/{frente}/CENSO.md",
                "verificacion": v[0], "veredicto_verificador": v[1],
            })
    out = AQUI / "hallazgos.csv"
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    por_g = {}
    for r in filas:
        por_g[r["gravedad"]] = por_g.get(r["gravedad"], 0) + 1
    print(f"{len(filas)} hallazgos; por gravedad {dict(sorted(por_g.items()))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
