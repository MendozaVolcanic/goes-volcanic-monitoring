r"""S35a: pasos 1 y 2 del criterio (cumbre visible y máscara de S20b) y figuras para el rótulo, en una pasada de
Sentinel-2. Sólo reflectancia: no lee GOES, ni térmico, ni VIIRS.

Por qué así: el evento se decide por lo que se ve en el visible y en 1,6 µm, antes de mirar GOES, para que la medida no
influya en qué cuenta como evento. Es el procedimiento de S31g (s31g_s2_25nov.py) generalizado a cualquier pasada, más
el paso 1 de S35a: fracción de la SCL con nube o sombra (clases 3, 8, 9 y 10) en el disco de 0 a 5 km, que tiene que
ser 0,50 o menos.

Cache: reflectancias ya bajadas (S20b, S21, S31g) sólo lectura; lo nuevo a D:\goes_notas\s35\s35a\fino.
Salidas: resultados/fino_<dia>.json, figuras/fino_<dia>_{color,swir,zoom}.png, máscara en D:.
Enmiendas 1, 2 y 3 (por defecto, desde el 06-12): referencia por mediana de las pasadas despejadas del día - 10 al día + 10
(s35a_referencia.referencia_mediana) y máscara = la de S20b unida a la sin nieve, las dos con componentes a 6 km o menos (enmienda 3). Salidas con sufijo _enm, para no
pisar las de la primera medida. Con --sin-enmiendas hace exactamente lo de antes (línea base roja).
Uso: python -I -B s35a_fino_s2.py <id E84, ej. S2A_19HBV_20261127_0_L2A> [--sin-enmiendas]
(--sin-enmiendas escribe con sufijo _base, para comparar con lo guardado sin pisarlo)
"""
import json
import math
import os
import sys

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.vrt import WarpedVRT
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
CACHES = [r"D:\goes_notas\s20b", r"D:\goes_notas\s21\a1", r"D:\goes_notas\s21\a2", r"D:\goes_notas\s31\s31g"]
SCL_MAX_0_5 = 0.50

_bandas_orig = P.bandas


def bandas(it):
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


P.bandas = bandas


def visual(it, medio_m, res):
    n = int(2 * medio_m / res)
    tr = from_origin(C.CX - medio_m, C.CY + medio_m, res, res)
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="4"):
        with rasterio.open(it["assets"]["visual"]["href"]) as ds:
            with WarpedVRT(ds, crs=C.CRS, transform=tr, width=n, height=n, resampling=Resampling.bilinear) as v:
                return np.moveaxis(v.read([1, 2, 3]), 0, -1)


def main(obj_id, enmiendas=True, sufijo=None):
    suf = sufijo if sufijo is not None else (R.SUF if enmiendas else "_base")
    for x in (TRAB, RES, FIG):
        os.makedirs(x, exist_ok=True)
    it = P.item_e84(obj_id)
    p = it["properties"]
    dia = p["datetime"][:10]
    hora = p["datetime"][11:19]
    d = C.hav(C.GLAT, C.GLON, *C.CRATER)
    scl = C.leer(it["assets"]["scl"]["href"], rs=C.Resampling.nearest, nodata=0)
    v5 = (d <= 5) & np.isfinite(scl) & (scl > 0)
    frac = float(np.isin(scl[v5], [3, 8, 9, 10]).mean()) if v5.any() else 1.0
    out = {"objetivo": obj_id, "dia": dia, "hora_utc": hora, "nube_catalogo": p.get("eo:cloud_cover"),
           "paso1_scl_nube_sombra_0_5km": round(frac, 4), "paso1_pasa": frac <= SCL_MAX_0_5}
    desde, listo = R.paso2_desde(dia)
    if frac > SCL_MAX_0_5:
        out["evento"] = False
        out["motivo"] = "paso 1: cumbre con nube o sombra"
    elif enmiendas and not listo:
        out["evento"] = None
        out["motivo"] = f"paso 1 pasa; el paso 2 espera a las referencias posteriores (enmienda 2): desde el {desde}"
        out["paso2_desde"] = desde
    else:
        dem = np.load(os.path.join(r"D:\goes_notas\s20b", "dem_local.npy")).astype(float)
        bo = bandas(it)
        ok = np.isfinite(bo["swir16"]) & np.isfinite(bo["red"])
        if enmiendas:
            br, n_claros, usadas = R.referencia_mediana(dia, obj_id)
            nieve = P.nieve_de(br)
            pl_s20b = R.mascara_s20b(bo, br, nieve, ok)
            pl_sn = R.mascara_sin_nieve(bo, br, nieve, ok)
            pl = pl_s20b | pl_sn
            out.update({"enmiendas": "1, 2 y 3", "celdas_s20b": int(pl_s20b.sum()), "celdas_sin_nieve": int(pl_sn.sum()),
                        "area_sin_nieve_0_6km_km2": round((pl_sn & (d <= 6)).sum() * 9e-4, 3),
                        "frac_sin_referencia_0_6km": round(float((n_claros[d <= 6] < R.MIN_CLAROS).mean()), 3)})
        else:
            br, quien, usadas = P.referencia_compuesta(dia, obj_id)
            nieve = P.nieve_de(br)
            with np.errstate(invalid="ignore"):
                pl = (nieve & ok & ((bo["swir16"] - br["swir16"]) > P.DSW1_MIN) & (bo["red"] > P.ROJO_MIN)
                      & (P.ndsi(bo) < P.NDSI_OBJ_MAX))
            pl = P.limpiar(pl)
            pl_sn = np.zeros_like(pl)
        fo = P.forma(pl)
        alt, _ = P.altura_por_sombra(pl, nieve & ok, bo, br, p["view:sun_azimuth"], p["view:sun_elevation"], dem,
                                     fo.get("azimut_eje_grados_0_180", 0.0))
        lab, nc = ndimage.label(pl, structure=np.ones((3, 3)))
        comp = []
        for k in range(1, nc + 1):
            m = lab == k
            comp.append({"celdas": int(m.sum()), "area_km2": round(m.sum() * 9e-4, 3),
                         "dist_min_km": round(float(d[m].min()), 2),
                         "azimut_centroide": P.forma(m).get("azimut_centroide_desde_crater")})
        comp.sort(key=lambda x: x["dist_min_km"])
        np.savez_compressed(os.path.join(TRAB, f"mascara_{dia}{suf}.npz"), pluma=pl, nieve=nieve, ok=ok, sin_nieve=pl_sn)
        clave = "celdas_despejadas" if enmiendas else "celdas_aportadas"
        out.update({"referencias": [(u["id"], u[clave]) for u in usadas],
                    "frac_nieve_ref_0_5km": round(float(nieve[d <= 5].mean()), 3),
                    "frac_nieve_ref_0_15km": round(float(nieve[d <= 15].mean()), 3),
                    "celdas_mascara": int(pl.sum()), "area_mascara_km2": round(pl.sum() * 9e-4, 3),
                    "area_mascara_0_6km_km2": round((pl & (d <= 6)).sum() * 9e-4, 3), "forma": fo,
                    "altura_sombra": alt, "componentes": len(comp), "componentes_mas_cercanos": comp[:10],
                    "evento": None, "motivo": "pasos 1 y 2 hechos; falta el rótulo leído en las figuras (paso 3)"})
        figuras(it, dia, hora, bo, br, pl, usadas, suf, pl_sn, clave)
    with open(os.path.join(RES, f"fino_{dia}{suf}.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "referencias"}, ensure_ascii=False, indent=1))


def figuras(it, dia, hora, bo, br, pl, usadas, suf="", pl_sn=None, clave="celdas_aportadas"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ext = [-10, 10, -10, 10]
    c, w = C.N // 2, int(10000 / C.RES_M)
    sl = (slice(c - w, c + w), slice(c - w, c + w))
    ref_id = max(usadas, key=lambda u: u[clave])["id"] if usadas else None
    sn = pl_sn if pl_sn is not None and pl_sn.any() else None
    ref_it = P.item_e84(ref_id) if ref_id and ref_id.startswith("S2") else None
    imgs = [(f"{dia} {hora[:5]} UTC, {it['id'][:3]}", visual(it, 10000.0, 10.0))]
    if ref_it:
        imgs.append((f"referencia {ref_id}", visual(ref_it, 10000.0, 10.0)))
    fig, ax = plt.subplots(1, len(imgs), figsize=(8 * len(imgs), 8), constrained_layout=True)
    ax = np.atleast_1d(ax)
    t = np.linspace(0, 2 * math.pi, 200)
    for j, (tit, img) in enumerate(imgs):
        ax[j].imshow(img, extent=ext)
        ax[j].contour(pl[sl][::-1], levels=[0.5], colors="magenta", linewidths=0.7, extent=ext)
        if sn is not None:
            ax[j].contour(sn[sl][::-1], levels=[0.5], colors="cyan", linewidths=0.7, extent=ext)
        ax[j].plot(0, 0, "^", mfc="none", mec="yellow", ms=10)
        for r in (1, 6):
            ax[j].plot(r * np.sin(t), r * np.cos(t), "y:", lw=0.7)
        ax[j].set_title(f"Color verdadero {tit}")
        ax[j].set_xlabel("km al E del cráter")
        ax[j].set_ylabel("km al N")
    fig.suptitle("Nevados de Chillán. Magenta: máscara usada" + (" (cian: parte sin nieve, enmienda 1)" if sn is not None else "")
                 + ". Círculos punteados: 1 y 6 km del cráter")
    fig.savefig(os.path.join(FIG, f"fino_{dia}{suf}_color.png"), dpi=70)
    plt.close(fig)

    def st(b, lo, hi):
        return np.clip((np.nan_to_num(b) - lo) / (hi - lo), 0, 1)
    fig, ax = plt.subplots(1, 2, figsize=(16, 8), constrained_layout=True)
    for j, (tit, b) in enumerate(((f"{dia} (día)", bo), ("referencia " + ("mediana" if suf else "compuesta"), br))):
        rgb = np.dstack([st(b["swir22"], 0, 0.4), st(b["swir16"], 0, 0.4), st(b["red"], 0, 1.2)])[sl]
        ax[j].imshow(rgb, extent=ext)
        ax[j].contour(pl[sl][::-1], levels=[0.5], colors="magenta", linewidths=0.7, extent=ext)
        ax[j].plot(0, 0, "^", mfc="none", mec="yellow", ms=10)
        ax[j].set_title(f"SWIR2, SWIR1, rojo: {tit}. Nieve azul oscura; nube o ceniza clara")
        ax[j].set_xlabel("km al E del cráter")
    fig.savefig(os.path.join(FIG, f"fino_{dia}{suf}_swir.png"), dpi=70)
    plt.close(fig)
    z = visual(it, 3000.0, 10.0)
    fig, ax = plt.subplots(figsize=(8, 8), constrained_layout=True)
    ax.imshow(z, extent=[-3, 3, -3, 3])
    ax.plot(0, 0, "^", mfc="none", mec="yellow", ms=12)
    ax.set_title(f"Acercamiento ±3 km, {dia} {hora[:5]} UTC (10 m)")
    ax.set_xlabel("km al E del cráter")
    fig.savefig(os.path.join(FIG, f"fino_{dia}{suf}_zoom.png"), dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], enmiendas="--sin-enmiendas" not in a)
