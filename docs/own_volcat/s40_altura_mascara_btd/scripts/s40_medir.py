"""S40: repetir la validación de altura del PR 49 con la máscara de la BTD sola (PR 173).

Criterio escrito antes de medir: docs/own_volcat/s40_altura_mascara_btd/CRITERIO.md.

Por qué: en el PR 49 la máscara de ceniza quedó vacía en 109 de 110 scans y no hubo altura que comparar con VOLCAT.
S39 mostró que la prueba tri-espectral de esa máscara borraba hasta las erupciones grandes; el PR 173 la quitó. Aquí se
mide si con la BTD sola aparecen píxeles (etapa A) y, donde aparecen, si la altura propia cae en el bloque de VOLCAT
(etapa B), con el mismo conjunto, la misma caja y la misma regla del PR 49.

Cada scan se baja una vez: con las bandas C11/C14/C15 de la escena común (`acquire_ash_scene`, la del dashboard) se
cuentan la máscara vieja (copia fija de S39, línea base roja) y la nueva; si la nueva tiene píxeles, los tres métodos
corren sobre el mismo L1b antes de borrarlo (etapa B, exactamente como el PR 49).

Uso:
    python docs/own_volcat/s40_altura_mascara_btd/scripts/s40_medir.py medir [--partes N --parte i] [--solo EV] [--max N]
    python docs/own_volcat/s40_altura_mascara_btd/scripts/s40_medir.py resumen
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import time
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[3]
for p in (REPO, REPO / "scripts", REPO / "docs" / "own_volcat" / "s39_control_positivo" / "scripts"):
    sys.path.insert(0, str(p))

import validate_magnitud as VM  # noqa: E402  (PR 49: conjunto, exclusiones, regla de cruce)
from cp_medir import detectar as detectar_s39  # noqa: E402  (copia fija de detect_ash_enhanced)

RES = AQUI.parent / "resultados"
SHA_LECT = "4615ac74539aeddf1afcc3abc2d4ae92d8b7ae83462099f9f634318fafd1d577"
SHA_EXCL = "bd04cc21cbfd17cc35a52b1622882110c556fa2a002e19adc7ab0aee04399afe"


def _sha(p: Path) -> str:
    import hashlib
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _dist_km(lat, lon, lat0, lon0):
    """Distancia haversine (km) de cada píxel al volcán."""
    r = 6371.0
    p1, p2 = np.radians(lat0), np.radians(lat)
    dphi = p2 - p1
    dl = np.radians(lon - lon0)
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))


def _entradas():
    lect_p, excl_p = VM.F_VOLCAT, VM.F_EXCL
    # Las entradas del PR 49 no se tocan: si cambiaron, la medida ya no es la misma.
    assert _sha(lect_p) == SHA_LECT, "volcat_lecturas.json cambió desde el PR 49"
    assert _sha(excl_p) == SHA_EXCL, "exclusiones.json cambió desde el PR 49"
    lect = json.loads(lect_p.read_text(encoding="utf-8"))
    excl = json.loads(excl_p.read_text(encoding="utf-8"))
    return list(VM._cuadros_a_correr(lect, excl))


def etapa_a(scene, v) -> dict:
    """Máscara vieja (línea base) y nueva en la caja; nueva a <10 km; BTD a <15 km."""
    bts = scene.bts
    vieja = detectar_s39({"bt11": bts[11], "bt14": bts[14], "bt15": bts[15]}, "enhanced")
    nueva = np.asarray(scene.mask, dtype=bool)
    d = _dist_km(np.asarray(scene.lat), np.asarray(scene.lon), v.lat, v.lon)
    btd = np.asarray(bts[14]) - np.asarray(bts[15])
    cerca = (d < 15.0) & np.isfinite(btd)
    return {
        "scan_dt": scene.scan_dt.strftime("%Y-%m-%dT%H:%M:%SZ") if scene.scan_dt else None,
        "px_caja": int(nueva.size),
        "vieja_px": int(vieja.sum()),
        "nueva_px": int(nueva.sum()),
        "nueva_px_10km": int((nueva & (d < 10.0)).sum()),
        "btd_min_15km": float(btd[cerca].min()) if cerca.any() else None,
        "btd_p5_15km": float(np.percentile(btd[cerca], 5)) if cerca.any() else None,
        "n_15km": int(cerca.sum()),
    }


def medir(args):
    from src.fetch.gfs_archive import fetch_gfs_profile_archive
    from src.process.acha_plume_height import plume_top_height
    from src.process.bt_matching_height import bt_matching_top_height
    from src.process.scene import acquire_ash_scene
    from src.process.wen_rose_height import wen_rose_top_height

    RES.mkdir(parents=True, exist_ok=True)
    salida = RES / f"medida_parte{args.parte}.json"
    mios = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else {}
    base = VM._propios()  # resultados del PR 49, para la línea base roja
    perfiles = {}

    def perfil(lat, lon, dt):
        c = dt + VM.timedelta(hours=3)       # ciclo de 6 h más cercano, como el PR 49
        k = (round(lat, 3), round(lon, 3), c.strftime("%Y%m%d"), c.hour // 6)
        if k not in perfiles:
            perfiles[k] = fetch_gfs_profile_archive(lat, lon, dt)
        return perfiles[k]

    n = 0
    for i, (ev, d, f) in enumerate(_entradas()):
        if args.solo and ev != args.solo:
            continue
        if i % args.partes != args.parte:
            continue
        clave = f"{ev}/{f['cuadro']}"
        if clave in mios and "error" not in mios[clave]:
            continue
        if args.max and n >= args.max:
            break
        libre = shutil.disk_usage(REPO).free / 1e9
        if libre < args.min_libre_gb:
            print(f"PARO: quedan {libre:.1f} GB libres (< {args.min_libre_gb})", flush=True)
            break
        v = VM._volcan(d["volcan"])
        dt = VM._dt_cuadro(f["cuadro"])
        t0 = time.time()
        res = {}
        try:
            scene = acquire_ash_scene(dt, v, radius_deg=VM.RADIO_DEG, with_profile=False,
                                      with_coefs=True, label="s40")
            if isinstance(scene, dict):
                res["error"] = f"escena: {scene.get('reason')}"
            else:
                a = etapa_a(scene, v)
                pr49 = ((base.get(clave) or {}).get("bt_matching") or {}).get("mask_px")
                a["pr49_mask_px"] = pr49
                a["linea_base_ok"] = (pr49 is not None and a["vieja_px"] == pr49)
                res["a"] = a
                if a["nueva_px"] >= 1:   # etapa B, sólo donde la máscara nueva ve algo
                    res["b"] = {
                        "bt_matching": VM._resumen(bt_matching_top_height(
                            dt, v, radius_deg=VM.RADIO_DEG, profile_fn=perfil), "bt_matching"),
                        "wen_rose": VM._resumen(wen_rose_top_height(
                            dt, v, radius_deg=VM.RADIO_DEG, summit_km=v.elevation / 1000.0,
                            profile_fn=perfil), "wen_rose"),
                        "acha": VM._resumen(plume_top_height(dt, v, radius_deg=VM.RADIO_DEG), "acha"),
                    }
        except Exception as e:  # se registra y se sigue; un error de red se reintenta en otra pasada
            res["error"] = f"{type(e).__name__}: {e}"
        res["l1b_mb"] = round(VM._limpiar_l1b(dt) / 1e6, 1)
        res["seg"] = round(time.time() - t0, 1)
        mios[clave] = res
        salida.write_text(json.dumps(mios, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
        n += 1
        a = res.get("a") or {}
        print(f"{clave}: vieja {a.get('vieja_px')} (PR49 {a.get('pr49_mask_px')}) nueva {a.get('nueva_px')} "
              f"<10km {a.get('nueva_px_10km')} btdmin15 {a.get('btd_min_15km')} "
              f"{'B' if 'b' in res else ''} {res.get('error', '')} · {res['seg']} s", flush=True)
        if a and not a.get("linea_base_ok"):
            print(f"LINEA BASE NO REPRODUCE en {clave}: medida INVÁLIDA, me detengo", flush=True)
            break
    print(f"{n} scans → {salida}", flush=True)


def resumen(_args):
    entradas = _entradas()
    hechos = {}
    for p in sorted(RES.glob("medida_parte*.json")):
        hechos.update(json.loads(p.read_text(encoding="utf-8")))
    metodos = ("bt_matching", "wen_rose", "acha")
    faltan = [f"{ev}/{f['cuadro']}" for ev, d, f in entradas
              if f"{ev}/{f['cuadro']}" not in hechos or "a" not in hechos[f"{ev}/{f['cuadro']}"]]
    base_mal = [k for k, r in hechos.items() if "a" in r and not r["a"]["linea_base_ok"]]
    por_ev, filas_b = {}, []
    for ev, d, f in entradas:
        k = f"{ev}/{f['cuadro']}"
        r = hechos.get(k) or {}
        a = r.get("a")
        e = por_ev.setdefault(ev, {"scans": 0, "medidos": 0, "vieja": 0, "nueva": 0, "nueva_10km": 0,
                                   "btd_min_15km": None,
                                   **{m: {"tope": 0, "cruza": 0, "sobre": 0, "bajo": 0} for m in metodos}})
        e["scans"] += 1
        if not a:
            continue
        e["medidos"] += 1
        e["vieja"] += a["vieja_px"] >= 1
        e["nueva"] += a["nueva_px"] >= 1
        e["nueva_10km"] += a["nueva_px_10km"] >= 1
        if a["btd_min_15km"] is not None:
            e["btd_min_15km"] = a["btd_min_15km"] if e["btd_min_15km"] is None else min(e["btd_min_15km"],
                                                                                        a["btd_min_15km"])
        if "b" in r:
            iv = (f["caja"]["top_lo_km"], f["caja"]["top_hi_km"])
            fila = {"cuadro": k, "volcat": iv, "nueva_px": a["nueva_px"]}
            for m in metodos:
                ip = VM.intervalo_propio(r["b"].get(m) or {}, m)
                fila[m] = None if ip is None else [round(ip[0], 2), round(ip[1], 2)]
                if ip is None:
                    continue
                e[m]["tope"] += 1
                if VM.se_cruzan(iv, ip):
                    e[m]["cruza"] += 1
                elif ip[0] > iv[1]:
                    e[m]["sobre"] += 1
                else:
                    e[m]["bajo"] += 1
            filas_b.append(fila)
    n_nueva = sum(e["nueva"] for e in por_ev.values())
    total = sum(e["scans"] for e in por_ev.values())
    if faltan or base_mal:
        lectura = "INVÁLIDA" if base_mal else "INCOMPLETA"
    elif n_nueva >= 11:
        lectura = "CONFIRMADA"
    elif n_nueva <= 2:
        lectura = "REFUTADA para este conjunto"
    else:
        lectura = "INTERMEDIA"
    out = {"total_scans": total, "faltan": faltan, "linea_base_no_reproduce": base_mal,
           "scans_nueva_no_vacia": n_nueva, "lectura_sospecha_s39": lectura,
           "por_evento": por_ev, "etapa_b": filas_b}
    (RES / "resumen.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("total_scans", "scans_nueva_no_vacia", "lectura_sospecha_s39")},
                     ensure_ascii=False))
    print(f"faltan {len(faltan)}, línea base mal {len(base_mal)}")
    for ev, e in por_ev.items():
        print(ev, {k: e[k] for k in ("scans", "medidos", "vieja", "nueva", "nueva_10km", "btd_min_15km")},
              {m: e[m] for m in metodos})


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="etapa", required=True)
    m = sub.add_parser("medir")
    m.add_argument("--partes", type=int, default=1)
    m.add_argument("--parte", type=int, default=0)
    m.add_argument("--solo")
    m.add_argument("--max", type=int, default=0)
    m.add_argument("--min-libre-gb", type=float, default=6.0)
    sub.add_parser("resumen")
    a = ap.parse_args()
    {"medir": medir, "resumen": resumen}[a.etapa](a)


if __name__ == "__main__":
    main()
