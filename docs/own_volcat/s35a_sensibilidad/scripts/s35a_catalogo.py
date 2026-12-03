r"""S35a: pasadas finas sobre el cráter de Nevados de Chillán desde el 25-11-2026, sólo por metadatos (paso 0 del
criterio). No lee ningún píxel ni nada de GOES.

Por qué: el criterio S35a §1 empieza por el catálogo; una pasada con 100 % de nube de catálogo se descarta sin bajar
nada. Fuentes: Planetary Computer (Sentinel-2 L2A y Landsat C2 L2), Element 84 (Sentinel-2 L2A), USGS LandsatLook
(Landsat C2 L1 y L2) y CMR (HLS L30 y S30). Es el buscador de S31g con otro rango.
Uso: python -I -B s35a_catalogo.py [hasta AAAA-MM-DD]   (escribe resultados/catalogo_<fecha UTC>.json)
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(os.path.dirname(AQUI), "resultados")
PT = {"type": "Point", "coordinates": [-71.377, -36.863]}
DESDE = "2026-11-25"


def post(url, body):
    r = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=120))


def main():
    ahora = datetime.now(timezone.utc)
    hasta = sys.argv[1] if len(sys.argv) > 1 else (ahora + timedelta(days=1)).strftime("%Y-%m-%d")
    rng = f"{DESDE}T00:00:00Z/{hasta}T00:00:00Z"
    out = {"consulta_utc": ahora.strftime("%Y-%m-%dT%H:%MZ"), "rango": rng, "fuentes": {}}
    stac = {
        "USGS landsat-c2l1": ("https://landsatlook.usgs.gov/stac-server/search", "landsat-c2l1"),
        "USGS landsat-c2l2-sr": ("https://landsatlook.usgs.gov/stac-server/search", "landsat-c2l2-sr"),
        "PC landsat-c2-l2": ("https://planetarycomputer.microsoft.com/api/stac/v1/search", "landsat-c2-l2"),
        "PC sentinel-2-l2a": ("https://planetarycomputer.microsoft.com/api/stac/v1/search", "sentinel-2-l2a"),
        "E84 sentinel-2-l2a": ("https://earth-search.aws.element84.com/v1/search", "sentinel-2-l2a"),
    }
    for nom, (url, col) in stac.items():
        try:
            fs = post(url, {"collections": [col], "intersects": PT, "datetime": rng, "limit": 100})["features"]
            out["fuentes"][nom] = sorted(([f["id"], f["properties"]["datetime"], f["properties"].get("eo:cloud_cover")]
                                          for f in fs), key=lambda x: x[1])
        except Exception as e:  # noqa: BLE001
            out["fuentes"][nom] = f"ERROR {e}"
    for sn in ("HLSL30", "HLSS30"):
        u = (f"https://cmr.earthdata.nasa.gov/search/granules.json?short_name={sn}&version=2.0"
             f"&point=-71.377,-36.863&temporal={DESDE}T00:00:00Z,{hasta}T00:00:00Z&page_size=100")
        try:
            es = json.load(urllib.request.urlopen(u, timeout=120))["feed"]["entry"]
            out["fuentes"][f"CMR {sn}"] = [[e["title"], e["time_start"], e.get("cloud_cover")] for e in es]
        except Exception as e:  # noqa: BLE001
            out["fuentes"][f"CMR {sn}"] = f"ERROR {e}"
    os.makedirs(RES, exist_ok=True)
    with open(os.path.join(RES, f"catalogo_{out['consulta_utc'][:10]}.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
