r"""S35a y S31g §1.1: la Landsat 8 del 26-11-2026 (14:34 UTC) desde HLS L30, sólo reflectancia y Fmask.

Por qué: la C2 L2 todavía no está en Planetary Computer ni en USGS, pero HLS L30 sí. La regla de S21a1 (§1) dice que
en ese caso vale la reflectancia de HLS L30 (B03, B04, B06, B07); esa rama nunca se había programado porque la única
pasada que la necesitaba (10-11) cayó en el paso 1. Aquí se programa sin cambiar umbrales y se aplican:
  - los pasos 1 a 3 de S21a1 (Fmask nube o sombra <= 0,30 en 2 a 15 km y en 0 a 5 km; máscara de S20b; >= 100 celdas
    tras erosionar 3, Fmask <= 20 % en la máscara, celda más cercana a <= 6 km), que deciden si la pasada se mide con
    la ventana partida a 100 m;
  - los pasos 1 y 2 de S35a (Fmask nube o sombra <= 0,50 en 0 a 5 km; la misma máscara) y las figuras para el rótulo.
No lee las bandas térmicas (B10, B11) ni GOES: eso viene después de commitear la elección y el rótulo.
Generalizado el 06-12 (S35): sirve para cualquier gránulo HLS L30 ya bajado con s21a1_bajar.py a
D:\goes_notas\s21\a1\hls\<gránulo> (capas B02, B03, B04, B06, B07, Fmask, SZA, SAA). La regla de S21a1 sigue con la
referencia y la máscara de S20b sin cambios (su criterio es otro). Para S35a se agregan las enmiendas 1, 2 y 3
(s35a_referencia: mediana del día - 10 al día + 10, máscara de S20b unida a la sin nieve, las dos con componentes a 6 km o menos), con sufijo _enm. Las
reflectancias de referencia que falten se guardan en D:\goes_notas\s35\s35a\fino, ya no en la carpeta de S20b.
Uso: python -I -B s35a_fino_l8.py [<gránulo HLS L30>]   (sin argumento: la Landsat 8 del 26-11, como antes)
"""
import json
import math
import os
import sys

import numpy as np
from rasterio.enums import Resampling
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "s20b_verdad_alta_res", "scripts"))
sys.path.insert(0, AQUI)          # con -I la carpeta del script no entra sola al path
import s20b_comun as C  # noqa: E402
import s20b_preparar as P  # noqa: E402
import s35a_referencia as R  # noqa: E402

RES = os.path.join(os.path.dirname(AQUI), "resultados")
FIG = os.path.join(os.path.dirname(AQUI), "figuras")
TRAB = r"D:\goes_notas\s35\s35a\fino"
GRAN = "HLS.L30.T19HBV.2026330T143436.v2.0"
DIR = os.path.join(r"D:\goes_notas\s21\a1\hls", GRAN)
DIA, HORA = "2026-11-26", "14:34:36"
CACHES = [r"D:\goes_notas\s20b", r"D:\goes_notas\s21\a1", r"D:\goes_notas\s21\a2", r"D:\goes_notas\s31\s31g"]


def configurar(gran):
    """Día y hora salen del nombre del gránulo (HLS.L30.T19HBV.AAAADDDTHHMMSS.v2.0)."""
    global GRAN, DIR, DIA, HORA
    from datetime import datetime
    t = datetime.strptime(gran.split(".")[3], "%Y%jT%H%M%S")
    GRAN, DIR, DIA, HORA = gran, os.path.join(r"D:\goes_notas\s21\a1\hls", gran), f"{t:%Y-%m-%d}", f"{t:%H:%M:%S}"


_bandas_orig = P.bandas


def bandas_ref(it):
    """Reflectancias de referencia: primero las cachés de sesiones anteriores; lo nuevo va a TRAB (antes se guardaba
    en la carpeta de S20b, ESTADO del 04-12)."""
    for c in CACHES + [TRAB]:
        f = os.path.join(c, it["id"] + ".npz")
        if os.path.exists(f):
            return dict(np.load(f))
    viejo = C.TRABAJO
    C.TRABAJO = TRAB
    try:
        return _bandas_orig(it)
    finally:
        C.TRABAJO = viejo


P.bandas = bandas_ref
# regla de S21a1 §1 y de S35a §1
FMASK_MAX_DISCO, FMASK_MAX_CUMBRE, MIN_EROS3, FMASK_MAX_MASC, DMIN_MAX = 0.30, 0.30, 100, 0.20, 6.0
S35_MAX_0_5 = 0.50


def capa(nombre, escala=1.0, rs=Resampling.bilinear, nodata=-9999):
    return C.leer(os.path.join(DIR, f"{GRAN}.{nombre}.tif"), escala, 0.0, rs=rs, nodata=nodata)


def angulo(nombre):
    """Ángulo solar (grados) de la capa HLS en la celda del cráter. Se lee directo: el remuestreo de C.leer con el
    relleno 40000 de estas capas uint16 devolvía todo NaN."""
    import rasterio
    from pyproj import Transformer
    # las capas de ángulos traen el norte sin el falso norte de 10.000 km del hemisferio sur: la fila se saca con la
    # georreferencia de B04, que es la misma grilla de 30 m
    with rasterio.open(os.path.join(DIR, f"{GRAN}.B04.tif")) as ref:
        x, y = Transformer.from_crs("EPSG:4326", ref.crs, always_xy=True).transform(C.CRATER[1], C.CRATER[0])
        r, c = ref.index(x, y)
    with rasterio.open(os.path.join(DIR, f"{GRAN}.{nombre}.tif")) as ds:
        a = ds.read(1, window=((r - 5, r + 6), (c - 5, c + 6))).astype(float)
    a = a[a != 40000]
    return float(np.median(a)) * 0.01


def bandas_hls():
    b = {"green": capa("B03", 1e-4), "red": capa("B04", 1e-4), "swir16": capa("B06", 1e-4),
         "swir22": capa("B07", 1e-4)}
    fm = capa("Fmask", rs=Resampling.nearest, nodata=255)
    fi = np.nan_to_num(fm, nan=255).astype(int)
    b["nube"] = ((fi >> 1) & 7) > 0                 # nube, nube adyacente o sombra (como s21a1_seleccion.fmask_de)
    b["valido"] = np.isfinite(fm)
    return b


def main():
    for x in (TRAB, RES, FIG):
        os.makedirs(x, exist_ok=True)
    d = C.hav(C.GLAT, C.GLON, *C.CRATER)
    bo = bandas_hls()
    val, nube = bo["valido"], bo["nube"]

    def frac(m):
        return round(float(nube[m & val].mean()), 4) if (m & val).any() else None
    f215, f05 = frac((d >= 2) & (d <= 15)), frac(d <= 5)
    sun_el, sun_az = 90.0 - angulo("SZA"), angulo("SAA")
    out = {"granulo": GRAN, "dia": DIA, "hora_utc": HORA, "nube_catalogo_hls": 0,
           "fmask_nube_sombra_2_15km": f215, "fmask_nube_sombra_0_5km": f05,
           "sol_elevacion": round(sun_el, 1), "sol_azimut": round(sun_az, 1)}
    br, quien, usadas = P.referencia_compuesta(DIA, GRAN)
    nieve = P.nieve_de(br)
    ok = np.isfinite(bo["swir16"]) & np.isfinite(bo["red"])
    with np.errstate(invalid="ignore"):
        pl = (nieve & ok & ((bo["swir16"] - br["swir16"]) > P.DSW1_MIN) & (bo["red"] > P.ROJO_MIN)
              & (P.ndsi(bo) < P.NDSI_OBJ_MAX))
    pl = P.limpiar(pl)
    fo = P.forma(pl)
    dem = np.load(os.path.join(r"D:\goes_notas\s20b", "dem_local.npy")).astype(float)
    alt, _ = P.altura_por_sombra(pl, nieve & ok, bo, br, sun_az, sun_el, dem, fo.get("azimut_eje_grados_0_180", 0.0))
    e3 = ndimage.binary_erosion(pl, iterations=3)
    lab, nc = ndimage.label(pl, structure=np.ones((3, 3)))
    comp = []
    for k in range(1, nc + 1):
        m = lab == k
        comp.append({"celdas": int(m.sum()), "area_km2": round(m.sum() * 9e-4, 3), "dist_min_km": round(float(d[m].min()), 2),
                     "azimut_centroide": P.forma(m).get("azimut_centroide_desde_crater")})
    comp.sort(key=lambda x: x["dist_min_km"])
    np.savez_compressed(os.path.join(TRAB, f"mascara_{DIA}.npz"), pluma=pl, nieve=nieve, ok=ok, quien=quien)
    fm_masc = round(float(nube[pl & val].mean()), 4) if pl.any() else None
    mot = []
    if f215 is None or f215 > FMASK_MAX_DISCO or f05 is None or f05 > FMASK_MAX_CUMBRE:
        mot.append("paso 1: cumbre o disco con nube")
    else:
        if e3.sum() < MIN_EROS3:
            mot.append(f"paso 3: {int(e3.sum())} celdas erosionadas (< {MIN_EROS3})")
        if pl.any() and fm_masc > FMASK_MAX_MASC:
            mot.append("paso 3: Fmask marca nube o sombra en la máscara")
        if pl.any() and fo.get("dist_min_km", 99) > DMIN_MAX:
            mot.append("paso 3: la máscara empieza a más de 6 km del cráter")
        if not pl.any():
            mot.append("paso 3: máscara vacía")
    out.update({"referencias": [(u["id"], u["celdas_aportadas"]) for u in usadas],
                "frac_nieve_ref_0_5km": round(float(nieve[d <= 5].mean()), 3),
                "celdas_mascara": int(pl.sum()), "area_mascara_km2": round(pl.sum() * 9e-4, 3),
                "area_mascara_0_6km_km2": round((pl & (d <= 6)).sum() * 9e-4, 3), "celdas_erosion_3": int(e3.sum()),
                "fmask_nube_sombra_mascara": fm_masc, "forma": fo, "altura_sombra": alt,
                "componentes": len(comp), "componentes_mas_cercanos": comp[:10],
                "s21a1_sirve": not mot, "s21a1_motivo": "; ".join(mot) or "cumple los pasos 1 a 3",
                "s35a_paso1_pasa": f05 is not None and f05 <= S35_MAX_0_5,
                "evento": None if (f05 is not None and f05 <= S35_MAX_0_5) else False})
    figuras(bo, br, pl)
    with open(os.path.join(RES, f"fino_{DIA}.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "referencias"}, ensure_ascii=False, indent=1))
    desde, listo = R.paso2_desde(DIA)
    if out["s35a_paso1_pasa"] and listo:
        enmiendas(bo, d, sun_az, sun_el, dem, out)
    elif out["s35a_paso1_pasa"]:
        with open(os.path.join(RES, f"fino_{DIA}{R.SUF}.json"), "w", encoding="utf-8") as fh:
            json.dump({"granulo": GRAN, "dia": DIA, "hora_utc": HORA, "paso1_pasa": True, "evento": None,
                       "motivo": f"paso 1 pasa; el paso 2 espera a las referencias posteriores (enmienda 2): desde el {desde}",
                       "paso2_desde": desde}, fh, ensure_ascii=False, indent=1)


def enmiendas(bo, d, sun_az, sun_el, dem, viejo):
    """S35a con las enmiendas 1, 2 y 3: referencia por mediana, máscara de S20b unida a la sin nieve. Sufijo _enm."""
    ok = np.isfinite(bo["swir16"]) & np.isfinite(bo["red"])
    br, n_claros, usadas = R.referencia_mediana(DIA, GRAN)
    nieve = P.nieve_de(br)
    pl_s20b = R.mascara_s20b(bo, br, nieve, ok)
    pl_sn = R.mascara_sin_nieve(bo, br, nieve, ok)
    pl = pl_s20b | pl_sn
    fo = P.forma(pl)
    alt, _ = P.altura_por_sombra(pl, nieve & ok, bo, br, sun_az, sun_el, dem, fo.get("azimut_eje_grados_0_180", 0.0))
    lab, nc = ndimage.label(pl, structure=np.ones((3, 3)))
    comp = []
    for k in range(1, nc + 1):
        m = lab == k
        comp.append({"celdas": int(m.sum()), "area_km2": round(m.sum() * 9e-4, 3), "dist_min_km": round(float(d[m].min()), 2),
                     "azimut_centroide": P.forma(m).get("azimut_centroide_desde_crater")})
    comp.sort(key=lambda x: x["dist_min_km"])
    np.savez_compressed(os.path.join(TRAB, f"mascara_{DIA}_enm.npz"), pluma=pl, nieve=nieve, ok=ok, sin_nieve=pl_sn)
    out = {"granulo": GRAN, "dia": DIA, "hora_utc": HORA, "enmiendas": "1, 2 y 3",
           "paso1_fmask_nube_sombra_0_5km": viejo["fmask_nube_sombra_0_5km"], "paso1_pasa": True,
           "referencias": [(u["id"], u["celdas_despejadas"]) for u in usadas],
           "frac_sin_referencia_0_6km": round(float((n_claros[d <= 6] < R.MIN_CLAROS).mean()), 3),
           "frac_nieve_ref_0_5km": round(float(nieve[d <= 5].mean()), 3),
           "celdas_s20b": int(pl_s20b.sum()), "celdas_sin_nieve": int(pl_sn.sum()),
           "area_sin_nieve_0_6km_km2": round((pl_sn & (d <= 6)).sum() * 9e-4, 3),
           "celdas_mascara": int(pl.sum()), "area_mascara_km2": round(pl.sum() * 9e-4, 3),
           "area_mascara_0_6km_km2": round((pl & (d <= 6)).sum() * 9e-4, 3), "forma": fo, "altura_sombra": alt,
           "componentes": len(comp), "componentes_mas_cercanos": comp[:10],
           "evento": None, "motivo": "pasos 1 y 2 hechos; falta el rótulo leído en las figuras (paso 3)"}
    figuras(bo, br, pl, R.SUF, pl_sn)
    with open(os.path.join(RES, f"fino_{DIA}_enm.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "referencias"}, ensure_ascii=False, indent=1))


def figuras(bo, br, pl, suf="", pl_sn=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ext = [-10, 10, -10, 10]
    c, w = C.N // 2, int(10000 / C.RES_M)
    sl = (slice(c - w, c + w), slice(c - w, c + w))
    blue = capa("B02", 1e-4)

    def st(b, lo, hi):
        return np.clip((np.nan_to_num(b) - lo) / (hi - lo), 0, 1)
    t = np.linspace(0, 2 * math.pi, 200)
    fig, ax = plt.subplots(1, 2, figsize=(16, 8), constrained_layout=True)
    rgb = np.dstack([st(bo["red"], 0, 1.0), st(bo["green"], 0, 1.0), st(blue, 0, 1.0)])[sl] ** 0.6
    ax[0].imshow(rgb, extent=ext)
    sw = np.dstack([st(bo["swir22"], 0, 0.4), st(bo["swir16"], 0, 0.4), st(bo["red"], 0, 1.2)])[sl]
    ax[1].imshow(sw, extent=ext)
    for j, tit in enumerate((f"Color verdadero {DIA} {HORA[:5]} UTC, Landsat (HLS L30, 30 m)",
                             "SWIR2, SWIR1, rojo. Nieve azul oscura; nube o ceniza clara")):
        ax[j].contour(pl[sl][::-1], levels=[0.5], colors="magenta", linewidths=0.7, extent=ext)
        if pl_sn is not None and pl_sn.any():
            ax[j].contour(pl_sn[sl][::-1], levels=[0.5], colors="cyan", linewidths=0.7, extent=ext)
        ax[j].plot(0, 0, "^", mfc="none", mec="yellow", ms=10)
        for r in (1, 6):
            ax[j].plot(r * np.sin(t), r * np.cos(t), "y:", lw=0.7)
        ax[j].set_title(tit)
        ax[j].set_xlabel("km al E del cráter")
    fig.suptitle("Nevados de Chillán. Magenta: máscara de S20b. Círculos punteados: 1 y 6 km del cráter")
    fig.savefig(os.path.join(FIG, f"fino_{DIA}{suf}_color.png"), dpi=70)
    plt.close(fig)
    w3 = int(3000 / C.RES_M)
    s3 = (slice(c - w3, c + w3), slice(c - w3, c + w3))
    fig, ax = plt.subplots(figsize=(8, 8), constrained_layout=True)
    ax.imshow(np.dstack([st(bo["red"], 0, 1.0), st(bo["green"], 0, 1.0), st(blue, 0, 1.0)])[s3] ** 0.6,
              extent=[-3, 3, -3, 3])
    ax.plot(0, 0, "^", mfc="none", mec="yellow", ms=12)
    ax.set_title(f"Acercamiento ±3 km, {DIA} {HORA[:5]} UTC (30 m)")
    fig.savefig(os.path.join(FIG, f"fino_{DIA}{suf}_zoom.png"), dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        configurar(sys.argv[1])
    main()
