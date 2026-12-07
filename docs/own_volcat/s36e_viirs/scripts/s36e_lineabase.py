r"""S36e: línea base roja (criterio §9): (a) el cráter caliente en su lugar, (b) Landsat del mismo día,
(e) convención del acimut del sensor. Se corre antes del paso 0; si (a), (b) o (e) fallan, no se sigue.

Uso: python -I -B s36e_lineabase.py   -> resultados/s36e_lineabase.json, figuras/s36e_lineabase_*.png
"""
import glob
import json
import math
import os
import sys

import numpy as np
import rasterio
from pyproj import Transformer
from scipy.ndimage import map_coordinates, uniform_filter

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s36e_comun as C  # noqa: E402

RES = os.path.join(os.path.dirname(AQUI), "resultados")
FIG = os.path.join(os.path.dirname(AQUI), "figuras")
LA0, LO0 = C.VOLCANES["chillan"]
DESC = r"D:\goes_notas\s20b\descargas"
HLS = {"2026-10-17": os.path.join(DESC, "HLSL30_ref", "HLS.L30.T19HBV.2026290T143436.v2.0", "HLS.L30.T19HBV.2026290T143436.v2.0.{}.tif"),
       "2026-10-25": os.path.join(DESC, "HLSL30", "HLS.L30.T19HBV.2026298T143431.v2.0", "HLS.L30.T19HBV.2026298T143431.v2.0.{}.tif"),
       "2026-11-02": os.path.join(DESC, "HLSL30_ref", "HLS.L30.T19HBV.2026306T143434.v2.0", "HLS.L30.T19HBV.2026306T143434.v2.0.{}.tif")}
AEQD = Transformer.from_crs("EPSG:4326", f"+proj=aeqd +lat_0={LA0} +lon_0={LO0} +ellps=WGS84 +units=km", always_xy=True)


def vza_crater(z):
    i, j = int(z["fila_crater"] - z["fila0"]), int(z["col_crater"] - z["col0"])
    return float(z["sensor_zenith"][i, j]), i, j


def linea_a():
    filas = []
    for f in sorted(glob.glob(os.path.join(C.CROP, "*_noche.npz"))):
        z = np.load(f)
        if "BT13" not in z.files:
            continue
        vza = float(z["vza_crater"])
        if not vza <= 50.0:
            continue
        x, y = AEQD.transform(z["lon"], z["lat"])
        r = np.hypot(x, y)
        bt = z["BT13"]
        cerca = (r < 6.0) & np.isfinite(bt)
        fondo = (r >= 3.0) & (r <= 10.0) & np.isfinite(bt)
        if cerca.sum() < 5 or fondo.sum() < 20:
            continue
        k = np.flatnonzero(cerca.ravel())[np.argmax(bt[cerca])]
        exceso = float(bt.ravel()[k] - np.median(bt[fondo]))
        filas.append({"archivo": os.path.basename(f), "vza": round(vza, 1), "exceso_K": round(exceso, 2),
                      "dx_km": float(x.ravel()[k]), "dy_km": float(y.ravel()[k])})
    cal = [r for r in filas if r["exceso_K"] >= 3.0]
    d = np.array([math.hypot(r["dx_km"], r["dy_km"]) for r in cal])
    vx = float(np.mean([r["dx_km"] for r in cal])) if cal else np.nan
    vy = float(np.mean([r["dy_km"] for r in cal])) if cal else np.nan
    pasa = len(cal) >= 5 and float(np.median(d)) <= 0.75 and math.hypot(vx, vy) <= 0.5
    return {"noches_usables": len(filas), "noches_con_crater_caliente": len(cal),
            "mediana_dist_km": float(np.median(d)) if len(d) else None, "corrimiento_medio_km": [vx, vy],
            "pasa": bool(pasa), "detalle": filas}


def landsat(fecha):
    with rasterio.open(HLS[fecha].format("B10")) as r:
        b10 = r.read(1).astype(np.float64)
        tf = r.transform
        crs = r.crs
    with rasterio.open(HLS[fecha].format("Fmask")) as r:
        fm = r.read(1)
    b10[b10 == -9999] = np.nan
    b10 = b10 * 0.01 + 273.15       # escala y unidad del archivo: scale_factor 0,01, "Celsius"
    malo = ((fm >> 1) & 1) | ((fm >> 2) & 1) | ((fm >> 3) & 1)   # nube, adyacente a nube, sombra (Fmask v2 de HLS)
    b10[(malo == 1) | (fm == 255)] = np.nan
    return b10, tf, crs


def bloque(a, k):
    n0, n1 = a.shape[0] // k * k, a.shape[1] // k * k
    v = a[:n0, :n1].reshape(n0 // k, k, n1 // k, k)
    ok = np.isfinite(v).sum((1, 3))
    m = np.nansum(v, (1, 3)) / np.maximum(ok, 1)
    m[ok < k * k * 0.6] = np.nan
    return m


def suave_nan(a, size):
    w = np.isfinite(a).astype(float)
    s = uniform_filter(np.nan_to_num(a), size, mode="constant")
    n = uniform_filter(w, size, mode="constant")
    out = s / np.maximum(n, 1e-6)
    out[n < 0.6] = np.nan
    return out


def linea_b_e():
    out = {}
    for fecha in HLS:
        cand = []
        for f in glob.glob(os.path.join(C.CROP, f"*_{fecha.replace('-', '')}_*_dia_crudo.npz")):
            z = np.load(f)
            if "BT15" not in z.files:
                continue
            vza, i, j = vza_crater(z)
            if vza <= 40.0:
                cand.append((vza, f))
        if not cand:
            out[fecha] = {"pasada": None}
            continue
        vza, f = min(cand)
        z = np.load(f)
        _, i, j = vza_crater(z)
        sc, tr = C.pixel_km({k: z[k] for k in ("lat", "lon", "fila_crater", "fila0", "col_crater", "col0")})
        # (e) acimut del sensor contra la dirección hacia el nadir a lo largo del barrido
        col_abs = int(z["col_crater"])
        paso = 1 if col_abs < 1600 else -1
        la, lo = z["lat"], z["lon"]
        dy = (la[i, j + paso] - la[i, j]) * 111.2
        dx = (lo[i, j + paso] - lo[i, j]) * 111.2 * math.cos(math.radians(LA0))
        az_nadir = math.degrees(math.atan2(dx, dy)) % 360
        vaz = float(z["sensor_azimuth"][i, j]) % 360
        dif_e = abs((vaz - az_nadir + 180) % 360 - 180)
        # (b) Landsat promediado al píxel de VIIRS y corrido
        b10, tf, crs = landsat(fecha)
        k = 5
        l150 = bloque(b10, k)
        res = 30.0 * k
        lsm = suave_nan(l150, max(1, int(round(math.sqrt(sc * tr) * 1000 / res))))
        utm = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
        ux, uy = utm.transform(z["lon"], z["lat"])
        cx, cy = utm.transform(LO0, LA0)
        bt = z["BT15"].astype(np.float64)
        rr = np.hypot(ux - cx, uy - cy)
        sel = (np.abs(ux - cx) <= 25e3) & (np.abs(uy - cy) <= 25e3) & (rr >= 3e3) & np.isfinite(bt) & (bt >= 250)
        x0, y0 = tf.c, tf.f
        mejor = (-2, 0, 0)
        mapa = np.full((41, 41), np.nan)
        for a_, sx in enumerate(np.arange(-3000, 3001, 150)):
            for b_, sy in enumerate(np.arange(-3000, 3001, 150)):
                col = ((ux[sel] + sx) - x0) / res - 0.5
                fil = (y0 - (uy[sel] + sy)) / res - 0.5
                v = map_coordinates(lsm, [fil, col], order=1, mode="constant", cval=np.nan)
                m = np.isfinite(v)
                if m.sum() < 300:
                    continue
                cc = float(np.corrcoef(bt[sel][m], v[m])[0, 1])
                mapa[b_, a_] = cc
                if cc > mejor[0]:
                    mejor = (cc, sx, sy)
        cc0 = mapa[20, 20]
        corr = math.hypot(mejor[1], mejor[2]) / 1000
        out[fecha] = {"pasada": os.path.basename(f), "vza": round(vza, 1), "px_barrido_km": round(sc, 3),
                      "px_paso_km": round(tr, 3), "corr_max": round(mejor[0], 3), "corr_sin_correr": round(float(cc0), 3),
                      "corrimiento_km": [mejor[1] / 1000, mejor[2] / 1000], "modulo_km": round(corr, 3),
                      "pasa_b": bool(mejor[0] >= 0.6 and corr <= 0.375),
                      "e_acimut_sensor": round(vaz, 1), "e_acimut_hacia_nadir": round(az_nadir, 1),
                      "e_dif": round(dif_e, 1), "pasa_e": bool(dif_e <= 10.0)}
        np.save(os.path.join(C.TRABAJO, f"lineabase_corr_{fecha}.npy"), mapa)
        print(fecha, out[fecha], flush=True)
    con = [v for v in out.values() if v.get("pasada")]
    return out, bool(sum(v["pasa_b"] for v in con) >= 2), bool(con and all(v["pasa_e"] for v in con))


def linea_e2():
    """Enmienda 1: acimut del sensor contra la dirección en que baja el ángulo cenital, a 20-50° de vista."""
    c0 = (C.N - 1) // 2
    k = 3
    difs, filas = [], []
    for f in sorted(glob.glob(os.path.join(C.CROP, "*_dia.npz"))):
        z = np.load(f)
        if "chillan_vza" not in z.files:
            continue
        vza = C.decodificar("vza", z["chillan_vza"])
        vaz = C.decodificar("vaz", z["chillan_vaz"])
        v0 = vza[c0, c0]
        if not 20.0 <= v0 <= 50.0:
            continue
        gx = (vza[c0, c0 + k] - vza[c0, c0 - k]) / (2 * k * C.CELDA)
        gy = (vza[c0 + k, c0] - vza[c0 - k, c0]) / (2 * k * C.CELDA)
        if not (np.isfinite(gx) and np.isfinite(gy) and np.isfinite(vaz[c0, c0])):
            continue
        baja = math.degrees(math.atan2(-gx, -gy)) % 360
        d = abs((float(vaz[c0, c0]) % 360 - baja + 180) % 360 - 180)
        difs.append(d)
        filas.append({"archivo": os.path.basename(f), "vza": round(float(v0), 1), "acimut_sensor": round(float(vaz[c0, c0]) % 360, 1),
                      "baja_vza_hacia": round(baja, 1), "dif": round(d, 2)})
    difs = np.array(difs)
    pasa = bool(len(difs) > 0 and np.median(difs) <= 10.0 and np.mean(difs <= 20.0) >= 0.9)
    return {"pasadas": len(difs), "mediana_dif": float(np.median(difs)), "frac_hasta_20": float(np.mean(difs <= 20.0)),
            "max_dif": float(difs.max()), "pasa": pasa, "detalle": filas}


def main():
    if "--e2" in sys.argv:
        fn = os.path.join(RES, "s36e_lineabase.json")
        res = json.load(open(fn, encoding="utf-8"))
        e2 = linea_e2()
        res["e2_acimut_20_50"] = e2
        res["pasa_e2"] = e2["pasa"]
        res["pasa_todo"] = bool(res["pasa_a"] and res["pasa_b"] and e2["pasa"])
        res["nota"] = "pasa_todo = (a) y (b) y (e2), enmienda_1.md; (e) original evaluada en el nadir, ver enmienda"
        with open(fn, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        print("e2", {k: v for k, v in e2.items() if k != "detalle"}, "PASA TODO:", res["pasa_todo"])
        return
    a = linea_a()
    print("a", {k: v for k, v in a.items() if k != "detalle"}, flush=True)
    b, pasa_b, pasa_e = linea_b_e()
    res = {"a_crater": a, "b_landsat": b, "pasa_a": a["pasa"], "pasa_b": pasa_b, "pasa_e": pasa_e}
    res["pasa_todo"] = bool(a["pasa"] and pasa_b and pasa_e)
    with open(os.path.join(RES, "s36e_lineabase.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print("PASA (a, b, e):", a["pasa"], pasa_b, pasa_e)


if __name__ == "__main__":
    main()
