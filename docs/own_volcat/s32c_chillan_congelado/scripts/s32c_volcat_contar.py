r"""S32c: qué dibujó VOLCAT sobre Nevados de Chillán, cuadro por cuadro. Descriptivo.

La misma lectura que s32b_volcat_contar.py (`volcat_deteccion.leer_objeto_anclado`, objeto que toca un disco de
10 km alrededor del volcán, pedazos unidos a 6 km), con las coordenadas GVP de Chillán y la georreferencia del
sector Chile_Central_2_km del listado de SSEC. Lee los PNG donde diga el manifiesto de la cosecha
(copias de S22/S23 o bajados hoy). P, N, otro y nacimiento como en S32b.
Sale ../resultados/s32c_volcat_por_cuadro.csv. No mira datos GOES.
Uso: python -I -B s32c_volcat_contar.py
"""
from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent
ROOT = AQUI.parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(AQUI))
import s32c_comun as C  # noqa: E402
from src.process.volcat_colorbar import clasificar_mapa  # noqa: E402
from src.process.volcat_deteccion import leer_objeto_anclado  # noqa: E402

RES = AQUI.parent / "resultados"
FMT = "%Y-%m-%d_%H-%M-%S"
CACHE = C.NOTAS / "volcat_lectura_por_cuadro.jsonl"
_CO: dict = {}


def coords():
    if not _CO:
        ls = sorted((C.VOLCAT / C.SECTOR).glob("listado_*.json"))
        _CO.update(json.loads(ls[-1].read_text(encoding="utf-8"))["coordinates"])
    return _CO


def leer_uno(arg):
    cuadro, ruta = arg
    try:
        img = np.asarray(Image.open(ruta).convert("RGB"))
        r = leer_objeto_anclado(img, coords(), C.LAT, C.LON, mapa=clasificar_mapa(img))
    except Exception as e:  # noqa: BLE001
        r = {"motivo": f"ilegible {type(e).__name__}"}
    keep = {k: r[k] for k in ("motivo", "n", "area_km2", "top_lo_km", "max_lo_km", "frac_sector") if k in r}
    return {"volcan": C.CLAVE, "cuadro": cuadro, **keep}


def main() -> int:
    from concurrent.futures import ProcessPoolExecutor
    RES.mkdir(parents=True, exist_ok=True)
    # la georreferencia del sector tiene que ser la misma en el listado de hoy y en el que usó S22/S23
    viejo = json.loads(Path(r"D:\goes_notas\volcat_validacion_copia_2026-11-21\Chile_Central_2_km\listado_20261116.json")
                       .read_text(encoding="utf-8"))["coordinates"]
    print("georef igual a la del 16-11:", viejo == coords(), coords(), flush=True)
    man = json.loads((C.VOLCAT / C.SECTOR / "manifiesto.json").read_text(encoding="utf-8"))
    hechos = {}
    if CACHE.exists():
        for ln in CACHE.read_text(encoding="utf-8").splitlines():
            d = json.loads(ln)
            hechos[d["cuadro"]] = d
    tareas = [(k, v["ruta"]) for k, v in sorted(man.items()) if "sha256" in v and k not in hechos]
    print(f"por leer {len(tareas)}, en caché {len(hechos)}", flush=True)
    with ProcessPoolExecutor(10) as ex, open(CACHE, "a", encoding="utf-8") as fc:
        for i, d in enumerate(ex.map(leer_uno, tareas, chunksize=8), 1):
            if str(d.get("motivo", "")).startswith("ilegible"):
                print("ilegible", d, flush=True)
                continue
            hechos[d["cuadro"]] = d
            fc.write(json.dumps(d) + "\n")
            if i % 500 == 0:
                fc.flush()
                print(f"  {i}/{len(tareas)}", flush=True)
    filas = []
    previo_t, previo_e = None, None
    for cuadro, r in sorted(hechos.items()):
        t = datetime.strptime(cuadro, FMT).replace(tzinfo=timezone.utc)
        m = r.get("motivo", "")
        e = "P" if m in ("tope", "sin_tope") else ("N" if m == "sin_objeto" else "otro")
        nac = ""
        if e == "P":
            cerca = previo_t is not None and (t - previo_t).total_seconds() <= 1800
            nac = "1" if (not cerca or previo_e == "N") else "0"
        filas.append({"volcan": C.CLAVE, "sector": C.SECTOR, "cuadro": cuadro, "estado": e, "motivo": m,
                      "nacimiento": nac, "n_px": r.get("n", ""),
                      "area_km2": round(r["area_km2"], 2) if "area_km2" in r else "",
                      "top_lo_km": r.get("top_lo_km", ""), "max_lo_km": r.get("max_lo_km", ""),
                      "frac_sector": round(r["frac_sector"], 5) if "frac_sector" in r else ""})
        previo_t, previo_e = t, e
    print(f"cuadros {len(filas)}  P {sum(f['estado']=='P' for f in filas)}  N {sum(f['estado']=='N' for f in filas)}  "
          f"otro {sum(f['estado']=='otro' for f in filas)}  nacimientos {sum(f['nacimiento']=='1' for f in filas)}",
          flush=True)
    with open(RES / "s32c_volcat_por_cuadro.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    return 0


if __name__ == "__main__":
    sys.exit(main())
