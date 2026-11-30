r"""S32b: cosecha de cuadros VOLCAT Ash_Height (más su capa de anotación) de los
volcanes candidatos, antes de que venzan.

Por qué existe: SSEC guarda sólo 30 días rodantes. Lo que no se guarda hoy no se
vuelve a conseguir, y los datos GOES-19 (L1b) siguen en S3 para siempre. Por eso la
cosecha va antes del análisis y recorre los días de lo más viejo a lo más nuevo, en
ronda por sector: si se corta, se perdió lo más reciente, que todavía se puede bajar.

No clasifica ni decide nada. Baja archivos a D:\goes_notas\s32\s32b\volcat\
(fuera del repositorio: nada de SSEC se sube) y deja un manifiesto con URL, tamaño y
sha256 de cada archivo. Los archivos no se modifican después. Es idempotente.

Los sectores de Popocatépetl y Santa María salen cada 5 min (escaneo CONUS); se
guarda uno de cada dos (minuto terminado en 1) para quedar en 10 min como el resto
y no pasar el piso de disco.

Uso: python -I -B s32b_cosechar_volcat.py [--dry-run] [--piso-gb 7]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE = "https://volcano.ssec.wisc.edu"
OUT = Path(r"D:\goes_notas\s32\s32b\volcat")
FMT = "%Y-%m-%d_%H-%M-%S"

# sector -> submuestreo (None: todos; "x1": sólo minuto terminado en 1)
SECTORES = {
    "Sabancaya_250_m": None,
    "Reventador_250_m": None,
    "Ecuador_750_m": None,      # cubre Sangay (no tiene sector propio)
    # Purace_500_m va en una segunda pasada (--solo Purace_500_m), sólo si sobra disco: sus PNG pesan
    # el doble y el VAAC vio su ceniza en satélite 4 de 30 días (nubes). Medido el 29-11.
    "Fuego_250_m": None,
    "Santa_Maria_250_m": "x1",
    "Popocatepetl_250_m": "x1",
}
CAPAS = ("MAP.ASH_HGT-LOAD", "LATLON.CYAN", "VOLCANOES.CYAN")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def listar(sector: str):
    u = (f"{BASE}/imagery/get_list/json/sector:{sector}::instr:ABI::sat:GOES-19"
         f"::image_type:Ash_Height::endtime:latest::daterange:180")
    r = requests.get(u, timeout=60)
    r.raise_for_status()
    d = r.json()
    return d.get("endtime") or [], d.get("coordinates")


def bajar(url: str, destino: Path, previo: dict | None) -> dict:
    if previo and "sha256" in previo and destino.exists():
        return previo
    fila = {"url": url, "bajado_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    for intento in range(3):
        try:
            r = requests.get(url, timeout=60)
        except Exception as e:  # red caída: se anota, no se inventa el archivo
            fila["error"] = f"{type(e).__name__}: {e}"
            time.sleep(2)
            continue
        fila["http"] = r.status_code
        if r.status_code != 200 or not r.content:
            fila["error"] = f"HTTP {r.status_code}, {len(r.content)} bytes"
            if r.status_code == 404:
                break
            time.sleep(2)
            continue
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(r.content)
        fila.pop("error", None)
        fila["bytes"] = len(r.content)
        fila["sha256"] = sha(r.content)
        break
    return fila


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--piso-gb", type=float, default=7.0)
    ap.add_argument("--solo", default=None, help="un sector, aunque no esté en SECTORES")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    man_p = OUT / "manifiesto.json"
    man = json.loads(man_p.read_text(encoding="utf-8")) if man_p.exists() else {}
    hoy = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M")

    por_dia: dict[str, list] = defaultdict(list)
    sectores = {a.solo: None} if a.solo else SECTORES
    for sector, sub in sectores.items():
        frames, coords = listar(sector)
        d = OUT / sector
        d.mkdir(parents=True, exist_ok=True)
        (d / f"listado_{hoy}.json").write_text(
            json.dumps({"coordinates": coords, "endtime": frames}, indent=1), encoding="utf-8")
        sel = []
        for f in frames:
            dt = f.get("datetime", "")
            if sub == "x1" and dt[15:16] != "1":
                continue
            sel.append(f)
        print(f"{sector:22s} listados {len(frames):5d} a bajar {len(sel):5d} "
              f"{sel[0]['datetime'] if sel else '-'} a {sel[-1]['datetime'] if sel else '-'}", flush=True)
        for c in CAPAS:
            nombre = f"{sector}.{c}.png"
            sub_dir = {"MAP.ASH_HGT-LOAD": "maps", "LATLON.CYAN": "latlon", "VOLCANOES.CYAN": "volcanoes"}[c]
            url = f"{BASE}/data/sector_imagery_config/overlays/{sub_dir}/{nombre}"
            por_dia["0000-capas"].append((url, d / "capas" / nombre))
        for f in sel:
            dia = f["datetime"][:10]
            por_dia[dia].append((BASE + f["filename"], d / "frames" / f"{f['datetime']}.png"))
            if f.get("annot"):
                por_dia[dia].append((BASE + f["annot"], d / "frames" / f"{f['datetime']}_annot.png"))
    tot = sum(len(v) for v in por_dia.values())
    print(f"archivos: {tot} en {len(por_dia)} días", flush=True)
    if a.dry_run:
        return 0

    def uno(t):
        url, dest = t
        k = str(dest.relative_to(OUT)).replace("\\", "/")
        return k, bajar(url, dest, man.get(k))

    n = 0
    for dia in sorted(por_dia):
        libre = shutil.disk_usage("D:\\").free / 1e9
        if libre < a.piso_gb:
            print(f"PARO: D: con {libre:.1f} GB libres, piso {a.piso_gb}", flush=True)
            break
        with ThreadPoolExecutor(12) as ex:
            for k, fila in ex.map(uno, por_dia[dia]):
                man[k] = fila
                n += 1
        man_p.write_text(json.dumps(man, indent=0), encoding="utf-8")
        err = sum(1 for k, v in man.items() if k.split("/")[-1][:10] == dia and "error" in v)
        print(f"{dia}: {len(por_dia[dia])} archivos, errores del día {err}, D: libre {libre:.1f} GB", flush=True)
    errores = {k: v["error"] for k, v in man.items() if "error" in v}
    total = sum(v.get("bytes", 0) for v in man.values())
    print(f"listo: {len(man)} archivos, {total/1e9:.2f} GB, {len(errores)} con error", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
