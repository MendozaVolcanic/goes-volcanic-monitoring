"""Viento GFS archivado para el frente A (S47): u, v y altura geopotencial cada 3 h sobre el sector.

Por qué 0,5 grados y cada 3 h. El viento de la tropósfera libre cambia poco en 50 km y en 3 h, y la
regla lo compara con tolerancias de decenas de grados. La grilla de 0,5 grados del mismo modelo pesa
un tercio de la de 0,25 (10 MB por hora contra 33). Se usa el análisis (f000) y el pronóstico a 3 h
(f003) de cada ciclo de 00, 06, 12 y 18 UTC; entre horas se interpola lineal (ver `viento.py`).
El viento NO es parte de la prueba ciega: se baja para las dos ventanas.

Uso, desde la raíz del repositorio:
  python docs/own_volcat/s47_auditoria_fable/A/scripts/viento_gfs.py
Salida: D:/goes_notas/s47/A/gfs/gfsv_YYYYmmddHH.npz (una por hora válida) y D:/goes_notas/s47/A/viento.npz.
Fuente: s3://noaa-gfs-bdp-pds (NOAA, público, sin credenciales). Reusa `_parse_idx` y `_read_range`
de src/fetch/gfs_archive.py.
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, os.getcwd())
from src.fetch.gfs_archive import _mensajes, _parse_idx, _read_range  # noqa: E402

SALIDA = Path("D:/goes_notas/s47/A")
NIVELES = [850, 800, 750, 700, 650, 600, 550, 500, 450, 400, 350, 300, 250, 200]  # hPa
LATS = np.arange(-32.0, -43.0 - 1e-6, -0.5)
LONS = np.arange(286.0, 292.0 + 1e-6, 0.5)      # 74 a 68 grados O
INICIO, FIN = datetime(2026, 10, 25, 18), datetime(2026, 12, 3, 6)


def horas():
    t = INICIO
    while t <= FIN:
        yield t
        t += timedelta(hours=3)


def bajar(h):
    out = SALIDA / "gfs" / f"gfsv_{h:%Y%m%d%H}.npz"
    if out.exists():
        return "cache"
    import eccodes
    import s3fs
    cyc = h.replace(hour=(h.hour // 6) * 6)
    fh = int((h - cyc).total_seconds() // 3600)
    s3 = s3fs.S3FileSystem(anon=True)
    g = f"noaa-gfs-bdp-pds/gfs.{cyc:%Y%m%d}/{cyc:%H}/atmos/gfs.t{cyc:%H}z.pgrb2.0p50.f{fh:03d}"
    recs = _parse_idx(s3.cat(g + ".idx").decode())
    size = int(s3.info(g)["size"])
    idx = {(r["var"], r["level"]): r for r in recs}
    need = [(v, f"{p} mb") for v in ("UGRD", "VGRD", "HGT") for p in NIVELES]
    falta = [k for k in need if k not in idx]
    if falta:
        raise RuntimeError(f"{g}: faltan registros {falta[:4]}")

    def rango(k):
        r = idx[k]
        return _read_range(s3, g, r["start"], r["end"] if r["end"] is not None else size - 1)
    with ThreadPoolExecutor(6) as ex:
        raws = list(ex.map(rango, need))
    campos = {}
    for (var, niv), raw in zip(need, raws):
        (msg,) = list(_mensajes(raw))
        gid = eccodes.codes_new_from_message(msg)  # desde memoria: eccodes retiene archivos en Windows
        try:
            ni, nj = eccodes.codes_get(gid, "Ni"), eccodes.codes_get(gid, "Nj")
            lat0 = eccodes.codes_get(gid, "latitudeOfFirstGridPointInDegrees")
            lon0 = eccodes.codes_get(gid, "longitudeOfFirstGridPointInDegrees")
            d = eccodes.codes_get(gid, "iDirectionIncrementInDegrees")
            v = eccodes.codes_get_values(gid).reshape(nj, ni)
        finally:
            eccodes.codes_release(gid)
        jj = np.rint((lat0 - LATS) / d).astype(int)
        ii = np.rint(((LONS - lon0) % 360) / d).astype(int)
        campos.setdefault(var, []).append(v[np.ix_(jj, ii)])
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, u=np.array(campos["UGRD"], "f4"), v=np.array(campos["VGRD"], "f4"),
                        z=np.array(campos["HGT"], "f4"))
    os.replace(tmp, out)
    return "bajado"


def juntar():
    H = list(horas())
    u, v, z, ok = [], [], [], []
    for h in H:
        p = SALIDA / "gfs" / f"gfsv_{h:%Y%m%d%H}.npz"
        if not p.exists():
            continue
        d = np.load(p)
        u.append(d["u"]); v.append(d["v"]); z.append(d["z"]); ok.append(h.strftime("%Y-%m-%dT%H:%M"))
    np.savez_compressed(SALIDA / "viento.npz", horas=np.array(ok), niveles=np.array(NIVELES),
                        lats=LATS, lons=LONS - 360.0, u=np.array(u), v=np.array(v), z=np.array(z))
    print("horas con viento", len(ok), "de", len(H))


if __name__ == "__main__":
    for h in horas():
        for intento in range(3):
            try:
                r = bajar(h)
                break
            except Exception as e:  # una hora que no baja queda como hueco y se dice
                r = f"ERROR {type(e).__name__}: {e}"
        print(f"{h:%Y-%m-%d %H} {r}", flush=True)
    juntar()
