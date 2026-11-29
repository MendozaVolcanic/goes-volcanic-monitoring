r"""S32b: qué dibujó VOLCAT sobre cada volcán, cuadro por cuadro. Descriptivo.

Lee los PNG Ash_Height cosechados (D:\goes_notas\s32\s32b\volcat\) con la misma lectura
del dashboard (`volcat_deteccion.leer_objeto_anclado`: objeto que toca un disco de 10 km
alrededor del volcán, pedazos unidos a 6 km) y clasifica:
  P     objeto anclado (motivo "tope" o "sin_tope": cualquier tamaño, incluso 1 píxel IR)
  N     sin objeto anclado
  otro  manto del sector (> 5 %), PNG sin barra, volcán fuera o PNG ilegible
Un NACIMIENTO de VOLCAT es un P cuyo cuadro anterior del mismo sector, a 30 min o menos,
fue N (o no hay cuadro anterior en 30 min). Sale ../resultados/s32b_volcat_por_cuadro.csv.
No mira datos GOES.
Uso: python -I -B s32b_volcat_contar.py
"""
from __future__ import annotations

import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent
ROOT = AQUI.parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(AQUI))
import s32b_comun as K  # noqa: E402
from src.process.volcat_colorbar import clasificar_mapa  # noqa: E402
from src.process.volcat_deteccion import leer_objeto_anclado  # noqa: E402

RES = AQUI.parent / "resultados"
FMT = "%Y-%m-%d_%H-%M-%S"


def coords_sector(sector: str) -> dict:
    ls = sorted((K.VOLCAT / sector).glob("listado_*.json"))
    return json.loads(ls[-1].read_text(encoding="utf-8"))["coordinates"]


CACHE = K.NOTAS / "volcat_lectura_por_cuadro.jsonl"   # una línea por PNG leído; las corridas siguientes la reusan
_CO: dict = {}


def leer_uno(arg):
    clave, sector, lat, lon, ruta = arg
    if sector not in _CO:
        _CO[sector] = coords_sector(sector)
    try:
        img = np.asarray(Image.open(ruta).convert("RGB"))
        r = leer_objeto_anclado(img, _CO[sector], lat, lon, mapa=clasificar_mapa(img))
    except Exception as e:  # noqa: BLE001
        r = {"motivo": f"ilegible {type(e).__name__}"}
    keep = {k: r[k] for k in ("motivo", "n", "area_km2", "top_lo_km", "max_lo_km", "frac_sector") if k in r}
    return {"volcan": clave, "cuadro": Path(ruta).stem, **keep}


def main() -> int:
    from concurrent.futures import ProcessPoolExecutor
    RES.mkdir(parents=True, exist_ok=True)
    hechos = {}
    if CACHE.exists():
        for ln in CACHE.read_text(encoding="utf-8").splitlines():
            d = json.loads(ln)
            hechos[(d["volcan"], d["cuadro"])] = d
    tareas = []
    for clave, (_n, _g, lat, lon, _z, sector) in K.VOLCANES.items():
        for p in sorted((K.VOLCAT / sector / "frames").glob("*.png")):
            if p.name.endswith("_annot.png") or (clave, p.stem) in hechos:
                continue
            if time.time() - p.stat().st_mtime < 120:   # puede estar a medio escribir por la cosecha
                continue
            tareas.append((clave, sector, lat, lon, str(p)))
    print(f"por leer {len(tareas)}, en caché {len(hechos)}", flush=True)
    with ProcessPoolExecutor(10) as ex, open(CACHE, "a", encoding="utf-8") as fc:
        for i, d in enumerate(ex.map(leer_uno, tareas, chunksize=8), 1):
            if str(d.get("motivo", "")).startswith("ilegible"):
                continue                                  # no se guarda en caché: se reintenta
            hechos[(d["volcan"], d["cuadro"])] = d
            fc.write(json.dumps(d) + "\n")
            if i % 500 == 0:
                fc.flush()
                print(f"  {i}/{len(tareas)}", flush=True)
    filas = []
    for clave, (_n, _g, _la, _lo, _z, sector) in K.VOLCANES.items():
        previo_t, previo_e = None, None
        for (_v, cuadro), r in sorted((k, v) for k, v in hechos.items() if k[0] == clave):
            t = datetime.strptime(cuadro, FMT).replace(tzinfo=timezone.utc)
            m = r.get("motivo", "")
            e = "P" if m in ("tope", "sin_tope") else ("N" if m == "sin_objeto" else "otro")
            nac = ""
            if e == "P":
                cerca = previo_t is not None and (t - previo_t).total_seconds() <= 1800
                nac = "1" if (not cerca or previo_e == "N") else "0"
            filas.append({"volcan": clave, "sector": sector, "cuadro": cuadro, "estado": e, "motivo": m,
                          "nacimiento": nac, "n_px": r.get("n", ""),
                          "area_km2": round(r["area_km2"], 2) if "area_km2" in r else "",
                          "top_lo_km": r.get("top_lo_km", ""), "max_lo_km": r.get("max_lo_km", ""),
                          "frac_sector": round(r["frac_sector"], 5) if "frac_sector" in r else ""})
            previo_t, previo_e = t, e
        n = [f for f in filas if f["volcan"] == clave]
        print(f"{clave:13s} cuadros {len(n):5d}  P {sum(f['estado']=='P' for f in n):5d}  "
              f"N {sum(f['estado']=='N' for f in n):5d}  otro {sum(f['estado']=='otro' for f in n):4d}  "
              f"nacimientos {sum(f['nacimiento']=='1' for f in n):4d}", flush=True)
    with open(RES / "s32b_volcat_por_cuadro.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    return 0


if __name__ == "__main__":
    sys.exit(main())
