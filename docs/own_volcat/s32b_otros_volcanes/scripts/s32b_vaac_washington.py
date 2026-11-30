r"""S32b: avisos de ceniza (VAA) del VAAC de Washington para los candidatos, desde el
29-10-2026 (inicio de la ventana de VOLCAT) hasta hoy.

Por qué: el VAAC es una fuente oficial independiente de VOLCAT que dice cuándo hubo
ceniza y a qué altura (nivel de vuelo), con hora. Se baja el texto de cada aviso del
archivo público de NOAA/OSPO y se resume por día. No decide nada del espejo.

Salida: D:\goes_notas\s32\s32b\vaac\washington\<VOLCAN>\*.html (crudo, no se toca)
y ../resultados/s32b_vaac_washington.csv (una fila por aviso).
Uso: python -I -B s32b_vaac_washington.py
"""
from __future__ import annotations

import csv
import html
import re
import sys
import time
from pathlib import Path

import requests

BASE = "https://www.ospo.noaa.gov"
CRUDO = Path(r"D:\goes_notas\s32\s32b\vaac\washington")
RES = Path(__file__).resolve().parents[1] / "resultados"
VOLCANES = ["SANGAY", "SANTAMARIA", "REVENTADOR", "FUEGO", "PURACE", "POPOCATEPETL", "TELICA", "MASAYA"]
DESDE = "2026J29"  # año + letra de mes (J = octubre, K = noviembre) + día
UA = {"User-Agent": "Mozilla/5.0"}


def texto(h: str) -> str:
    h = re.sub(r"<br\s*/?>", "\n", h, flags=re.I)
    return html.unescape(re.sub(r"<[^>]+>", "", h))


def campo(t: str, nombre: str) -> str:
    m = re.search(rf"^{nombre}:\s*(.*?)(?=^[A-Z][A-Z ]+:|\Z)", t, flags=re.M | re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def main() -> int:
    RES.mkdir(parents=True, exist_ok=True)
    filas = []
    for v in VOLCANES:
        a = requests.get(f"{BASE}/products/atmosphere/vaac/{v}_volcanic_ash_archive.html", headers=UA, timeout=60)
        if a.status_code != 200:
            print(v, "archivo HTTP", a.status_code, flush=True)
            continue
        links = sorted(set(re.findall(r'href="(/VAAC/ARCH26/[^"]+/(2026[A-L]\d{6})\.html)"', a.text)))
        sel = [(u, k) for u, k in links if k >= DESDE]
        print(f"{v}: {len(links)} avisos 2026, {len(sel)} desde {DESDE}", flush=True)
        d = CRUDO / v
        d.mkdir(parents=True, exist_ok=True)
        for u, k in sel:
            p = d / f"{k}.html"
            if not p.exists():
                r = requests.get(BASE + u, headers=UA, timeout=60)
                if r.status_code != 200:
                    print("  falla", u, r.status_code, flush=True)
                    continue
                p.write_bytes(r.content)
                time.sleep(0.3)
            t = texto(p.read_text(encoding="utf-8", errors="replace"))
            filas.append({
                "volcan": v, "clave": k,
                "dtg": campo(t, "DTG"),
                "adv_nr": campo(t, "ADVISORY NR"),
                "info_source": campo(t, "INFO SOURCE"),
                "eruption_details": campo(t, "ERUPTION DETAILS"),
                "obs_va_dtg": campo(t, "OBS VA DTG") or campo(t, "EST VA DTG"),
                "obs_va_cld": campo(t, "OBS VA CLD") or campo(t, "EST VA CLD"),
                "obs_o_est": "OBS" if campo(t, "OBS VA DTG") else ("EST" if campo(t, "EST VA DTG") else ""),
                "rmk": campo(t, "RMK"),
            })
    with open(RES / "s32b_vaac_washington.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    print("filas", len(filas), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
