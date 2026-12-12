"""S40b: altura propia (BT-matching y Wen-Rose) en las erupciones grandes de S39 que la máscara nueva ve.

Criterio escrito antes de medir: docs/own_volcat/s40b_altura_erupciones_grandes/CRITERIO.md.

Por qué: la cadena de altura propia nunca se probó sobre una pluma grande con la máscara de la BTD sola. En La Soufrière
de San Vicente (09-04 y 12-04-2021) S39 encontró que esa máscara sí ve ceniza; aquí se mide si la altura que sale de
esos píxeles tiene el orden de kilómetros que informaron los observatorios. GOES-16 era GOES-East en 2021 (mismo ABI y
misma posición que GOES-19), así que se usa la escena común del dashboard cambiando sólo el bucket.

Uso:
    python docs/own_volcat/s40b_altura_erupciones_grandes/scripts/s40b_medir.py medir [--solo G03] [--max N]
    python docs/own_volcat/s40b_altura_erupciones_grandes/scripts/s40b_medir.py resumen
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[3]
for p in (REPO, REPO / "scripts", REPO / "docs" / "own_volcat" / "s39_control_positivo" / "scripts"):
    sys.path.insert(0, str(p))

import validate_magnitud as VM  # noqa: E402  (resumen de cada método y borrado de L1b, como en el PR 49)
from cp_comun import dist_km  # noqa: E402  (la misma distancia que usó S39)

RES = AQUI.parent / "resultados"
RADIO_DEG = 1.0      # caja ±1°: contiene el disco de 100 km de S39
R_KM = 100.0         # disco de S39
K = 5                # umbral de S39 para estos dos eventos (cp_medida.json, variante basic)
DUR_H = 3.0
TOL_KM = 2.0
EVENTOS = {          # eventos.csv de S39: hora informada y altura informada (km s.n.m.)
    "G03": {"t0": datetime(2021, 4, 9, 12, 40, tzinfo=timezone.utc), "H_km": 8.0,
            "s39_cuadros_sobre_K": 5, "s39_N_max": 37},
    "G04": {"t0": datetime(2021, 4, 12, 8, 15, tzinfo=timezone.utc), "H_km": 12.8,
            "s39_cuadros_sobre_K": 6, "s39_N_max": 24},
}


def _volcan():
    from src.volcanos import Volcano
    return Volcano("Soufriere St. Vincent", 13.33, -61.18, 1220, "San Vicente y las Granadinas", "caribe", 0)


def _goes16():
    """GOES-East en 2021 era GOES-16: sólo cambia el bucket; la proyección se lee de cada NetCDF."""
    import src.fetch.goes_s3 as g
    g.GOES_BUCKET = "noaa-goes16"


def medir(args):
    _goes16()
    from src.fetch.gfs_archive import fetch_gfs_profile_archive
    from src.process.bt_matching_height import bt_matching_top_height
    from src.process.scene import acquire_ash_scene
    from src.process.wen_rose_height import wen_rose_top_height

    RES.mkdir(parents=True, exist_ok=True)
    salida = RES / "medida.json"
    mios = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else {}
    v = _volcan()
    perfiles = {}

    def perfil(lat, lon, dt):
        c = dt + timedelta(hours=3)       # ciclo de 6 h más cercano, como el PR 49
        k = (c.strftime("%Y%m%d"), c.hour // 6)
        if k not in perfiles:
            perfiles[k] = fetch_gfs_profile_archive(lat, lon, dt)
        return perfiles[k]

    n = 0
    for ev, e in EVENTOS.items():
        if args.solo and ev != args.solo:
            continue
        # Los mismos 18 cuadros que S39: scans que empiezan en [T0, T0 + 3 h], uno cada 10 min (modo 6), así que el
        # primero es el de la primera decena de minutos desde T0 (08:15 → 08:20) y el último empieza antes de T0 + 3 h.
        inicio = e["t0"] + timedelta(minutes=(-e["t0"].minute) % 10)
        for i in range(int(DUR_H * 6)):
            dt = inicio + timedelta(minutes=10 * i)
            clave = f"{ev}/{dt:%Y-%m-%dT%H:%M}"
            if clave in mios and "error" not in mios[clave]:
                continue
            if args.max and n >= args.max:
                break
            t0 = time.time()
            res = {}
            try:
                sc = acquire_ash_scene(dt, v, radius_deg=RADIO_DEG, with_profile=False, label="s40b")
                if isinstance(sc, dict):
                    res["error"] = f"escena: {sc.get('reason')}"
                else:
                    cerca = dist_km(np.asarray(sc.lat), np.asarray(sc.lon), v.lat, v.lon) <= R_KM
                    m = np.asarray(sc.mask, dtype=bool)
                    res["scan_dt"] = sc.scan_dt.strftime("%Y-%m-%dT%H:%M:%SZ") if sc.scan_dt else None
                    res["n_100km"] = int((m & cerca).sum())
                    res["n_caja"] = int(m.sum())
                    if res["n_100km"] >= K:          # sólo los cuadros que cuentan llevan altura
                        res["bt_matching"] = VM._resumen(bt_matching_top_height(
                            dt, v, radius_deg=RADIO_DEG, profile_fn=perfil), "bt_matching")
                        res["wen_rose"] = VM._resumen(wen_rose_top_height(
                            dt, v, radius_deg=RADIO_DEG, summit_km=v.elevation / 1000.0,
                            profile_fn=perfil), "wen_rose")
            except Exception as ex:  # se registra y se sigue; un error de red se reintenta
                res["error"] = f"{type(ex).__name__}: {ex}"
            res["l1b_mb"] = round(VM._limpiar_l1b(dt) / 1e6, 1)
            res["seg"] = round(time.time() - t0, 1)
            mios[clave] = res
            salida.write_text(json.dumps(mios, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
            n += 1
            bt = (res.get("bt_matching") or {})
            wr = (res.get("wen_rose") or {})
            print(f"{clave} scan {res.get('scan_dt')} n100 {res.get('n_100km')} caja {res.get('n_caja')} "
                  f"BTm {bt.get('top_km')} WR {wr.get('top_km')} [{wr.get('top_km_lo')}, {wr.get('top_km_hi')}] "
                  f"{bt.get('status', '')} {res.get('error', '')} · {res['seg']} s", flush=True)
    print(f"{n} cuadros → {salida}", flush=True)


def _lectura(valor, H, banda=None):
    if valor is None:
        return "SIN TOPE"
    if abs(valor - H) <= TOL_KM or (banda and banda[0] is not None and banda[0] <= H <= banda[1]):
        return "CONSISTENTE"
    return "BAJO" if valor < H else "SOBRE"


def resumen(_args):
    hechos = json.loads((RES / "medida.json").read_text(encoding="utf-8"))
    out = {"criterio": "CRITERIO.md", "eventos": {}}
    for ev, e in EVENTOS.items():
        filas = {k: r for k, r in hechos.items() if k.startswith(ev + "/")}
        errores = [k for k, r in filas.items() if "error" in r]
        n = [r["n_100km"] for r in filas.values() if "n_100km" in r]
        sobre_k = sum(x >= K for x in n)
        base_ok = (not errores and sobre_k == e["s39_cuadros_sobre_K"] and max(n, default=None) == e["s39_N_max"])
        cuentan = [r for r in filas.values() if r.get("n_100km", 0) >= K]
        bt = [r["bt_matching"]["top_km"] for r in cuentan
              if (r.get("bt_matching") or {}).get("top_km") is not None]
        wr = [r["wen_rose"] for r in cuentan if (r.get("wen_rose") or {}).get("top_km") is not None]
        wr_max = max(wr, key=lambda x: x["top_km"]) if wr else None
        banda = (wr_max.get("top_km_lo"), wr_max.get("top_km_hi")) if wr_max else None
        out["eventos"][ev] = {
            "H_km": e["H_km"], "cuadros": len(filas), "errores": errores,
            "cuadros_sobre_K": sobre_k, "N_max": max(n, default=None),
            "s39_cuadros_sobre_K": e["s39_cuadros_sobre_K"], "s39_N_max": e["s39_N_max"],
            "linea_base_ok": base_ok,
            "bt_matching_max_km": max(bt) if bt else None,
            "wen_rose_max_km": wr_max["top_km"] if wr_max else None, "wen_rose_banda": banda,
            "lectura_bt_matching": _lectura(max(bt) if bt else None, e["H_km"]) if base_ok else "INVÁLIDA",
            "lectura_wen_rose": (_lectura(wr_max["top_km"] if wr_max else None, e["H_km"], banda)
                                 if base_ok else "INVÁLIDA"),
        }
    L = out["eventos"]
    if not all(x["linea_base_ok"] for x in L.values()):
        rotulo = "INVÁLIDA"
    elif all(x["lectura_wen_rose"] == "CONSISTENTE" for x in L.values()):
        rotulo = "DA EL ORDEN CORRECTO"
    elif all(x["lectura_bt_matching"] == "BAJO" and x["lectura_wen_rose"] == "BAJO" for x in L.values()):
        rotulo = "SUBESTIMA"
    else:
        rotulo = "MIXTO"
    out["rotulo"] = rotulo
    (RES / "resumen.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="etapa", required=True)
    m = sub.add_parser("medir")
    m.add_argument("--solo")
    m.add_argument("--max", type=int, default=0)
    sub.add_parser("resumen")
    a = ap.parse_args()
    {"medir": medir, "resumen": resumen}[a.etapa](a)


if __name__ == "__main__":
    main()
