r"""S32c: cuadros VOLCAT Ash_Height del sector Chile_Central_2_km, 29-10 23:00 a 28-11 23:59 UTC.

Por qué así: SSEC guarda 30 días rodantes y el 30-10 ya está saliendo. Las sesiones S22 y S23 dejaron en D:
copias de ese sector bajadas de SSEC sin modificar; se reúsan por nombre de cuadro (no se copian: se anota su
ruta y su sha256) y sólo se baja de SSEC lo que falta. No clasifica nada. Los archivos nuevos van a
D:\goes_notas\s32\s32c\volcat\Chile_Central_2_km\frames\ (fuera del repositorio); el manifiesto dice de
dónde salió cada cuadro. No se bajan las capas de anotación: la lectura no las usa.

Uso: python -I -B s32c_cosechar_volcat.py [--piso-gb 6]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s32c_comun as C  # noqa: E402

BASE = "https://volcano.ssec.wisc.edu"
DESDE, HASTA = "2026-10-29_23-00-00", "2026-11-28_23-59-59"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--piso-gb", type=float, default=6.0)
    a = ap.parse_args()
    out = C.VOLCAT / C.SECTOR
    (out / "frames").mkdir(parents=True, exist_ok=True)
    u = (f"{BASE}/imagery/get_list/json/sector:{C.SECTOR}::instr:ABI::sat:GOES-19"
         f"::image_type:Ash_Height::endtime:latest::daterange:180")
    d = requests.get(u, timeout=60).json()
    hoy = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M")
    (out / f"listado_{hoy}.json").write_text(json.dumps({"coordinates": d["coordinates"], "endtime": d["endtime"]},
                                                         indent=1), encoding="utf-8")
    ssec = {f["datetime"]: f["filename"] for f in d["endtime"] if DESDE <= f["datetime"] <= HASTA}
    previos = {}
    for p in C.PREVIOS:
        for f in p.glob("*.png"):
            if not f.name.endswith("_annot.png") and DESDE <= f.stem <= HASTA:
                previos.setdefault(f.stem, f)
    man_p = out / "manifiesto.json"
    man = json.loads(man_p.read_text(encoding="utf-8")) if man_p.exists() else {}
    for k, f in previos.items():
        if k not in man or "sha256" not in man[k]:
            b = f.read_bytes()
            man[k] = {"ruta": str(f), "origen": "copia previa en D: (S22/S23)", "bytes": len(b),
                      "sha256": hashlib.sha256(b).hexdigest(), "en_ssec_hoy": k in ssec}
    faltan = sorted(k for k in ssec if k not in man or "sha256" not in man[k])
    print(f"SSEC en ventana {len(ssec)}, copias previas {len(previos)}, a bajar {len(faltan)}", flush=True)
    libre = shutil.disk_usage("D:\\").free / 1e9
    if libre - 0.5 * len(faltan) / 1000 < a.piso_gb:
        print(f"PARO: D: con {libre:.1f} GB libres, piso {a.piso_gb}", flush=True)
        return 1

    def uno(k):
        url = BASE + ssec[k]
        dest = out / "frames" / f"{k}.png"
        for _ in range(3):
            try:
                r = requests.get(url, timeout=60)
            except Exception as e:  # noqa: BLE001
                err = f"{type(e).__name__}: {e}"
                continue
            if r.status_code == 200 and r.content:
                dest.write_bytes(r.content)
                return k, {"ruta": str(dest), "origen": "SSEC", "url": url, "bytes": len(r.content),
                           "sha256": hashlib.sha256(r.content).hexdigest(),
                           "bajado_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
            err = f"HTTP {r.status_code}"
            if r.status_code == 404:
                break
        return k, {"url": url, "error": err}

    with ThreadPoolExecutor(8) as ex:
        for i, (k, fila) in enumerate(ex.map(uno, faltan), 1):
            man[k] = fila
            if i % 100 == 0:
                man_p.write_text(json.dumps(man, indent=0), encoding="utf-8")
                print(f"  {i}/{len(faltan)}", flush=True)
    man_p.write_text(json.dumps(man, indent=0), encoding="utf-8")
    err = {k: v["error"] for k, v in man.items() if "error" in v}
    por_dia = {}
    for k, v in man.items():
        if "sha256" in v:
            por_dia[k[:10]] = por_dia.get(k[:10], 0) + 1
    print("cuadros por día:", json.dumps(dict(sorted(por_dia.items()))), flush=True)
    print(f"listo: {sum('sha256' in v for v in man.values())} cuadros, {len(err)} con error", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
