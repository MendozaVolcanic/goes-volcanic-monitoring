"""Falsas alarmas de la señal VOLCAT por radio del disco (CRITERIO.md). Sólo lee PNG de VOLCAT guardados en disco.

Uso, desde la raíz del repo:
  python medir_radio.py leer SALIDA.csv K N   (parte K de N; se corren a la vez)
  python medir_radio.py resumir SALIDA*.csv
"""
import glob
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, os.getcwd())
logging.disable(50)
RADIOS = (10, 15, 20, 30, 40)
SECTOR = "Chile_Central_2_km"
CARPETAS = [f"D:/goes_notas/{d}/{SECTOR}/frames" for d in ("s22/volcat_png", "s23/volcat_png", "s32/s32c/volcat")]
HOY = "D:/goes_notas/s45/volcat_chillan_2712/png"
FUERA = {"Nevados de Chillan", "Nevado de Longavi", "Antuco", "Villarrica"}


def cuadros():
    d = {}
    for c in CARPETAS:
        for p in Path(c).glob("*-30.png"):
            d.setdefault(datetime.strptime(p.stem, "%Y-%m-%d_%H-%M-%S"), p)
    for p in Path(HOY).glob("2026*.png"):
        d.setdefault(datetime.strptime(p.stem, "%Y%m%d_%H%M"), p)
    return sorted(d.items())


def leer(salida, k, n):
    from PIL import Image
    from src.fetch import volcat_api as A
    from src.process.volcat_colorbar import (MAP_FRAC, NEGRO_MAX, _saturation, classify_pixels, palette_bins)
    from src.process.volcat_deteccion import evaluar_senal, georef_pixel, leer_objeto_anclado
    from src.volcanos import CATALOG
    fr, co = A._query_frames(SECTOR, "ABI", "Ash_Height", "GOES-19")
    coords = A._frame_meta(fr[0], SECTOR, "ABI", "Ash_Height", co)["coords"]
    V = [v for v in CATALOG if A.resolve_volcat_sector(v)[0] == SECTOR]
    F = cuadros()
    # Lo fijo (bordes, textos) se clasifica una vez y se quita: ahorra casi todo el tiempo.
    base = [np.asarray(Image.open(p).convert("RGB")) for _, p in F[::max(1, len(F) // 15)]]
    H = base[0].shape[0]; hm = int(MAP_FRAC * H)
    fijo_sat = np.mean([_saturation(b[:hm].astype(float)) >= .2 for b in base], 0) > .5
    bins = palette_bins(base[0][hm:])
    G = {v.name: georef_pixel(coords, v.lat, v.lon) for v in V}
    r = np.array([g["row"] for g in G.values()]); c = np.array([g["col"] for g in G.values()])
    out = open(salida, "w", encoding="utf-8"); out.write("t,volcan,radio,estado,area\n")
    for j, (t, p) in enumerate(F):
        if j % n != k:
            continue
        try:
            a = np.asarray(Image.open(p).convert("RGB")).astype(float)
        except Exception as e:
            out.write(f"{t:%Y-%m-%dT%H:%M},,,error,\n"); continue
        m = a[:hm]; cand = (_saturation(m) >= .2) & ~fijo_sat
        out.write(f"{t:%Y-%m-%dT%H:%M},,,cuadro,{int(cand.sum())}\n")
        if not cand.any():
            continue
        z = classify_pixels(m[cand], bins)
        ok = np.zeros(cand.shape, bool); lo = np.full(cand.shape, -1); hi = lo.copy(); al = np.zeros(cand.shape)
        ok[cand], lo[cand], hi[cand], al[cand] = z["ok"], z["lo_km"], z["hi_km"], z["alpha"]
        if not ok.any():
            continue
        y, x = np.nonzero(ok)
        mapa = {"ok": ok, "lo_km": lo, "hi_km": hi, "alpha": al, "negro": m.max(-1) <= NEGRO_MAX}
        tt = t.replace(tzinfo=timezone.utc)
        for v in V:
            g = G[v.name]
            dk = np.hypot(y - g["row"], x - g["col"]).min()
            for R in RADIOS:
                if dk > round(R / g["px_km"]):
                    continue
                e = evaluar_senal(leer_objeto_anclado(a, coords, v.lat, v.lon, seed_radius_km=R, mapa=mapa), tt, tt)
                out.write(f"{t:%Y-%m-%dT%H:%M},{v.name},{R},{e['estado']},{(e['area_km2'] or 0):.0f}\n")
    out.close()


def resumir(archivos):
    import pandas as pd
    from src.fetch import volcat_api as A
    from src.volcanos import CATALOG
    d = pd.concat([pd.read_csv(f) for p in archivos for f in glob.glob(p)])
    d["t"] = pd.to_datetime(d.t); d["dia"] = d.t.dt.date
    print("cuadros", (d.estado == "cuadro").sum(), "ilegibles", (d.estado == "error").sum())
    n = d[d.estado == "cuadro"].groupby("dia").size()
    dias = [x for x in n.index if n[x] >= 72 and str(x) < "2026-12-21"]
    V = [v.name for v in CATALOG if A.resolve_volcat_sector(v)[0] == SECTOR and v.name not in FUERA]
    print("días", len(dias), dias[0], dias[-1], "controles", len(V), "volcán-días", len(dias) * len(V))
    rng = np.random.default_rng(46); idx = rng.integers(0, len(dias), (4000, len(dias)))
    av = d[d.estado == "detecta"].copy(); av["radio"] = av.radio.astype(int)
    M = {}
    for var in ("un cuadro", "2 en 30 min"):
        for R in RADIOS:
            q = av[(av.radio == R) & av.volcan.isin(V) & av.dia.isin(dias)].sort_values(["volcan", "t"])
            if var != "un cuadro":
                g = q.groupby("volcan").t
                q = q[((q.t - g.shift(1)) <= pd.Timedelta("30min")) | ((g.shift(-1) - q.t) <= pd.Timedelta("30min"))]
            m = (q.groupby(["dia", "volcan"]).size() > 0).unstack(fill_value=False).reindex(index=dias, columns=V, fill_value=False)
            m = m.fillna(False).astype(bool).to_numpy(); M[var, R] = m
            f = m.mean(1); f0 = M[var, 10].mean(1); b = f[idx].mean(1) * 100; e = (f - f0)[idx].mean(1) * 100
            print(f"{var:12s} R={R:2d}: {m.mean()*100:5.2f} % volcán-días [{np.percentile(b,2.5):.2f}; {np.percentile(b,97.5):.2f}] | "
                  f"sobre 10 km {(f-f0).mean()*100:+.2f} [{np.percentile(e,2.5):+.2f}; {np.percentile(e,97.5):+.2f}] | "
                  f"días del sector con aviso {m.any(1).sum()}/{len(dias)} | cuadros {len(q)}")
    print("\nvolcán-días con aviso, por volcán y radio")
    print(pd.DataFrame({R: M["un cuadro", R].sum(0) for R in RADIOS}, index=V).to_string())
    ch = av[av.volcan == "Nevados de Chillan"]
    o = ch[(ch.t < "2026-11-25")]
    print("\nChillán 26-10 a 24-11, cuadros con aviso:", {R: int((o.radio == R).sum()) for R in RADIOS}, "días:", {R: o[o.radio == R].dia.nunique() for R in RADIOS})
    for nom, a, b in (("mediodía", "2026-12-27 15:20", "2026-12-27 16:20"), ("noche", "2026-12-27 22:00", "2026-12-27 23:00")):
        s = ch[(ch.t >= a) & (ch.t <= b)]
        print("27-12", nom, {R: s[s.radio == R].t.dt.strftime("%H:%M").tolist() for R in RADIOS})


if __name__ == "__main__":
    if sys.argv[1] == "leer":
        leer(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    else:
        resumir(sys.argv[2:])
