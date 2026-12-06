r"""S35a, enmiendas 1, 2 y 3 (enmienda_1_2026-12-03.md, enmienda_2_2026-12-06.md, enmienda_3_2026-12-06.md):
referencia de la máscara por mediana por celda, máscara de pluma sobre suelo sin nieve, y las dos partes de la máscara
sólo con componentes que nacen a 6 km o menos del cráter. Sólo reflectancia: no lee GOES.

Por qué la mediana (enmienda 2, b): la referencia de S20b toma en cada celda la pasada despejada más cercana, y como
Chillán emite a diario esa pasada también tiene pluma (la del 28-11 usaba la del 27-11). La pluma cambia de lugar con
el viento, así que en una celda falta en la mayoría de las pasadas: la mediana de los valores despejados la saca de la
referencia. Si la pluma va al mismo lado en la mitad o más de las pasadas, queda en la referencia y la máscara la
pierde ahí; el error es no ver pluma, nunca inventarla. Celdas con menos de 3 valores despejados quedan sin referencia.

Por qué la máscara sin nieve (enmienda 1): la de S20b busca el 1,6 µm que sube sobre nieve. Sobre roca o bosque la
pluma se ve porque el rojo sube mucho (roca 0,05 a 0,15, nube 0,3 o más) y el 1,6 µm es alto; la nieve nueva también
aclara el rojo, pero es oscura en 1,6 µm (NDSI alto). Sólo componentes que nacen a 6 km o menos del cráter.
"""
import os
import sys
import warnings
from datetime import datetime, timedelta

import numpy as np
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "s20b_verdad_alta_res", "scripts"))
import s20b_comun as C  # noqa: E402
import s20b_preparar as P  # noqa: E402

BANDAS = ("green", "red", "swir16", "swir22")
SUF = "_enm"                                       # salidas con las enmiendas 1, 2 y 3
ESPERA_DIAS = 12                                   # enmienda 2: el paso 2 corre 12 días después de la pasada
MIN_CLAROS = 3                                     # enmienda 2: menos de 3 valores despejados = sin referencia
# enmienda 1: umbrales fijados por la física, no calculados sobre ninguna pasada
SN_DROJO_MIN, SN_SW1_MIN, SN_NDSI_MAX, SN_DMAX_KM = 0.15, 0.20, 0.40, 6.0


def paso2_desde(dia):
    """Primer día en que se puede correr el paso 2 (10 días de ventana más 2 de publicación) y si ya llegó."""
    from datetime import date
    d = datetime.strptime(dia, "%Y-%m-%d").date() + timedelta(days=ESPERA_DIAS)
    return d.isoformat(), date.today() >= d


def stac(url, body, intentos=4):
    """El catálogo a veces contesta 504; se reintenta con espera creciente antes de rendirse."""
    import time
    for i in range(intentos):
        try:
            return C.stac_post(url, body)
        except Exception:  # noqa: BLE001
            if i == intentos - 1:
                raise
            time.sleep(15 * (i + 1))


def candidatas(dia, objetivo_id):
    """Las de S20b (Element 84 y Planetary Computer, nube de catálogo <= 60 %, sin el día), del día - 10 al día + 10."""
    d0 = datetime.strptime(dia, "%Y-%m-%d")
    rng = f"{d0 - timedelta(days=P.REF_DIAS):%Y-%m-%d}T00:00:00Z/{d0 + timedelta(days=P.REF_DIAS + 1):%Y-%m-%d}T00:00:00Z"
    pt = {"type": "Point", "coordinates": [C.CRATER[1], C.CRATER[0]]}
    cands = stac(P.E84, {"collections": ["sentinel-2-l2a"], "intersects": pt, "datetime": rng,
                                "limit": 50})["features"]
    cands += stac(P.PC, {"collections": ["landsat-c2-l2"], "intersects": pt, "datetime": rng, "limit": 50,
                                "query": {"platform": {"in": ["landsat-8", "landsat-9"]}}})["features"]
    cands = [c for c in cands if c["properties"]["datetime"][:10] != dia and c["id"] != objetivo_id
             and (c["properties"].get("eo:cloud_cover") or 0) <= 60]
    return sorted(cands, key=lambda c: (c["properties"]["datetime"][:10], c["id"]))


def pasada(c):
    """Una pasada = un satélite en un día. Element 84 repite tomas con otro procesamiento (_0_ y _1_) y una pasada
    Landsat puede venir en dos escenas (filas 085 y 086 del mismo minuto): en la mediana cuentan una sola vez."""
    return (str(c["properties"].get("platform", "")).lower(), c["properties"]["datetime"][:10])


def mediana_de(pilas):
    """pilas: lista de dicts con las 4 bandas y 'claro'. Devuelve (ref, n_claros). Mediana por celda de los valores
    despejados; NaN donde hay menos de MIN_CLAROS."""
    claro = np.stack([p["claro"] for p in pilas])
    n = claro.sum(0)
    ref = {}
    for k in BANDAS:
        v = np.stack([np.where(p["claro"], p[k], np.nan) for p in pilas]).astype("float32")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)          # celdas sin ningún valor despejado
            m = np.nanmedian(v, axis=0)
        m[n < MIN_CLAROS] = np.nan
        ref[k] = m
    return ref, n


def claro_de(b):
    """Despejado como en S20b: válido, bandas finitas, fuera de la nube dilatada 3 celdas."""
    return (b["valido"].astype(bool) & np.isfinite(b["green"]) & np.isfinite(b["swir16"])
            & ~ndimage.binary_dilation(b["nube"].astype(bool), iterations=P.DIL_NUBE))


def referencia_mediana(dia, objetivo_id):
    cands = candidatas(dia, objetivo_id)
    grupos = {}
    for c in cands:
        grupos.setdefault(pasada(c), []).append(c)
    pilas, usadas = [], []
    for clave, cs in grupos.items():
        pila = None
        for c in cs:          # escenas de la misma pasada: la primera manda y las otras llenan lo que le falte
            b = P.bandas(c)
            cl = claro_de(b)
            if pila is None:
                pila = {**{k: np.array(b[k], copy=True) for k in BANDAS}, "claro": cl.copy()}
            else:
                nuevo = cl & ~pila["claro"]
                for k in BANDAS:
                    pila[k][nuevo] = b[k][nuevo]
                pila["claro"] |= nuevo
        pilas.append(pila)
        usadas.append({"id": "+".join(c["id"] for c in cs), "fecha": cs[0]["properties"]["datetime"],
                       "celdas_despejadas": int(pila["claro"].sum())})
        print("  referencia", usadas[-1], flush=True)
    if not pilas:
        return {k: np.full((C.N, C.N), np.nan, "float32") for k in BANDAS}, np.zeros((C.N, C.N), int), usadas
    ref, n = mediana_de(pilas)
    return ref, n, usadas


def cerca_del_crater(m, dmax=SN_DMAX_KM):
    """Sólo los componentes cuya celda más cercana está a dmax km o menos del cráter (una pluma nace en el cráter)."""
    lab, nc = ndimage.label(m, structure=np.ones((3, 3)))
    if nc == 0:
        return m
    d = C.hav(C.GLAT, C.GLON, *C.CRATER)
    dmin = ndimage.minimum(d, lab, range(1, nc + 1))
    keep = np.zeros(nc + 1, bool)
    keep[1:] = np.asarray(dmin) <= dmax
    return keep[lab]


def mascara_s20b(bo, br, nieve, ok, enmienda_3=True):
    """Regla de S20b sin cambios; con la enmienda 3, sólo componentes que nacen a 6 km o menos del cráter (con la
    referencia por mediana, los bordes de nieve en deshielo de 6 a 15 km cumplían la regla, retro del 08-11)."""
    with np.errstate(invalid="ignore"):
        pl = (nieve & ok & ((bo["swir16"] - br["swir16"]) > P.DSW1_MIN) & (bo["red"] > P.ROJO_MIN)
              & (P.ndsi(bo) < P.NDSI_OBJ_MAX))
    pl = P.limpiar(pl)
    return cerca_del_crater(pl) if enmienda_3 else pl


def mascara_sin_nieve(bo, br, nieve, ok):
    """Enmienda 1: referencia no nieve (y con referencia), rojo sube > 0,15, 1,6 µm > 0,20, NDSI < 0,40; limpiada como
    S20b y sólo componentes cuya celda más cercana esté a 6 km o menos del cráter."""
    tiene_ref = np.isfinite(br["red"]) & np.isfinite(br["swir16"])
    with np.errstate(invalid="ignore"):
        m = (tiene_ref & ~nieve & ok & ((bo["red"] - br["red"]) > SN_DROJO_MIN) & (bo["swir16"] > SN_SW1_MIN)
             & (P.ndsi(bo) < SN_NDSI_MAX))
    return cerca_del_crater(P.limpiar(m))


def prueba_sintetica():
    """Línea base roja 3 de la enmienda 2 (mediana con 2 y con 3 de 5 contaminadas; celda con 2 despejados)."""
    rng = np.random.default_rng(0)
    base = {k: rng.uniform(0.05, 0.3, (20, 20)).astype("float32") for k in BANDAS}
    bloque = (slice(5, 10), slice(5, 10))

    def pila(contaminadas):
        out = []
        for i in range(5):
            p = {k: base[k].copy() for k in BANDAS}
            if i < contaminadas:
                for k in ("red", "swir16"):
                    p[k][bloque] += 0.30
            p["claro"] = np.ones((20, 20), bool)
            out.append(p)
        return out
    r2, _ = mediana_de(pila(2))
    r3, _ = mediana_de(pila(3))
    p = pila(0)
    for q in p[2:]:
        q["claro"][0, 0] = False
    r_pocos, n = mediana_de(p)
    res = {"dos_de_cinco_limpia": bool(np.allclose(r2["red"][bloque], base["red"][bloque])
                                       and np.allclose(r2["swir16"][bloque], base["swir16"][bloque])),
           "tres_de_cinco_contaminada": bool(np.allclose(r3["red"][bloque], base["red"][bloque] + 0.30)),
           "dos_claros_sin_referencia": bool(np.isnan(r_pocos["red"][0, 0]) and n[0, 0] == 2
                                             and np.isfinite(r_pocos["red"][0, 1]))}
    res["pasa"] = all(res.values())
    return res


if __name__ == "__main__":
    print(prueba_sintetica())
