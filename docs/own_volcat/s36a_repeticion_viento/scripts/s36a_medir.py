r"""S36a: la repetición fuera de muestra de S35e (criterio_2026-12-06.md y enmienda_1_2026-12-06.md de esta carpeta).

Por qué: S35e dio SIGUE AL VIENTO con evidencia moderada. Una señal real tiene que reaparecer con días nuevos y la misma
regla. Este script NO reescribe la regla: importa `s35e_medir` (nubes, regional, matriz, prueba, geometría, parámetros)
y sólo cambia qué días se leen. La única pieza nueva es `armar_ventana`, que es la rama "2026" de `s35e_medir.armar`
aplicada a otra ventana; la línea base roja de código (`reproducir`) comprueba que da lo mismo que S35e.

Modos (en orden, criterio §4):
  reproducir   línea base roja de código: armar_ventana sobre los cubos de 2026 de S35e tiene que dar A y G idénticos
               a los de S35e en los tres volcanes, y la medida, los mismos T, p y días.
  armar A|B    cubos de la ventana (L1b y ACMF de D:\goes_notas\s36\s36a\<V>), A_p, compuerta y viento por volcán.
               B sólo desde el 01-02-2027 (o con todos sus días): ceguera del criterio §4.4.
  paso0 A|B    sólo viento (no lee GOES): días con viento suficiente y fuera del SE.
  poder        líneas base (b) y (c) y poder a 0,25, 0,5 y 1 K en Chillán A (S35e §6 sin cambios).
  elegir       enmienda 2: poder y líneas base de las seis opciones de franja y compuerta en Chillán A, sin p
               observados; escribe la opción elegida (o SIN PODER).
  medir        rótulo principal (§6) y lecturas secundarias S1 y S2 (enmienda 1), con la opción elegida. Una sola vez.
Uso: python -I -B s36a_medir.py <modo> [A|B]
"""
import json
import math
import os
import sys
import time
from datetime import datetime, timedelta

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
OV = os.path.abspath(os.path.join(AQUI, "..", ".."))
RES = os.path.join(os.path.dirname(AQUI), "resultados")
sys.path.insert(0, os.path.join(OV, "s35e_rotacion_viento", "scripts"))
import s35e_medir as E  # noqa: E402
import s35e_paso0 as P0  # noqa: E402

Z, B, H24 = E.Z, E.B, E.H24
RAIZ = r"D:\goes_notas\s36\s36a"
GFS_DIR = os.path.join(RAIZ, "gfs")
VENT = {"A": (datetime(2025, 11, 25), 68), "B": (datetime(2026, 11, 25), 68)}
B_DESDE = datetime(2027, 2, 1)
SE = (90.0, 180.0)
NPERM_S1, SEMILLA_S1 = 10000, 0
# Enmienda 2: franjas como índices dentro de E.FRANJA (slots 78 a 126 = 13:00 a 21:00 UTC) y umbrales de FD
FRANJAS = {"F0": slice(0, 49), "F1": slice(0, 19), "F2": slice(0, 31)}     # hasta 21:00, 16:00 y 18:00 UTC
COMPUERTAS = {"G5": 0.5, "G2": 0.2}
ORDEN = ["F0-G5", "F0-G2", "F2-G5", "F2-G2", "F1-G5", "F1-G2"]             # parecido a la regla original
ELECCION = os.path.join(RES, "s36a_eleccion.json")


def base_2025(sitio, btd25, acm25, est25):
    """Base por slot de 2025 (21-09 a 21-11) y de los controles, como en s35e_medir.armar."""
    g = E.geometria(sitio)
    FD25, _ = E.nubes(acm25, est25, g["anillo"], g["ctrl"])
    USA25 = (FD25 <= B.G_MAX) & H24.despejada(sitio, acm25) & np.isfinite(btd25[:, :, g["cumbre"]])
    bctrl = Z.base(btd25, USA25, g["ctrl"])
    bx = Z.base(np.ascontiguousarray(btd25[:, :, g["pix"]]), USA25, np.arange(len(g["pix"])))
    return g, bctrl, bx


def armar_ventana(g, bctrl, bx, btdW, acmW, estW):
    """La rama 2026 de s35e_medir.armar, sin cambios, sobre otra ventana. Devuelve además FD (enmienda 2)."""
    FDW, DINW = E.nubes(acmW, estW, g["anillo"], g["ctrl"])
    GW = FDW <= B.G_MAX
    AW = btdW[:, :, g["pix"]] - bx - E.regional(btdW, DINW, bctrl, g["ctrl"], g["pix"])
    return AW[:, E.FRANJA], GW[:, E.FRANJA], FDW[:, E.FRANJA]


def cubos_2025():
    btd25 = np.load(Z._npy("r25_btd"))
    acm25 = np.load(Z._npy("r25_acm"))
    est25 = Z.costumbre(acm25, np.isfinite(btd25[:, :, Z.ZONA[0]]))
    return btd25, acm25, est25


def reproducir():
    t0 = time.time()
    btd25, acm25, est25 = cubos_2025()
    btd26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_btd.npy")), np.load(Z._npy("n26_btd"))])
    acm26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_acm.npy")),
                            np.load(os.path.join(B.TRAB, "nuevo_acm.npy"))])
    est26 = np.load(Z.ESTAT26)
    out = {"que": "línea base roja de código: armar_ventana sobre 2026 de S35e", "volcanes": {}}
    ok = True
    for sitio in E.SITIOS:
        g, bctrl, bx = base_2025(sitio, btd25, acm25, est25)
        A, G, _ = armar_ventana(g, bctrl, bx, btd26, acm26, est26)
        z = np.load(os.path.join(E.CACHE, f"{sitio}_2026.npz"))
        igualA = bool(np.array_equal(A.astype("float32"), z["A"], equal_nan=True))
        igualG = bool(np.array_equal(G, z["G"]))
        out["volcanes"][sitio] = {"A_identico": igualA, "G_identico": igualG}
        ok &= igualA and igualG
        print(sitio, out["volcanes"][sitio], f"{time.time() - t0:.0f} s", flush=True)
    # la medida de S35e con su propia semilla y orden: mismos T, p y días
    ref = json.load(open(os.path.join(OV, "s35e_rotacion_viento", "resultados", "s35e_resultado.json"),
                         encoding="utf-8"))
    rng = np.random.default_rng(E.SEMILLA + 1)
    for sitio in E.SITIOS:
        for anio in ("2026", "2025"):
            z = np.load(os.path.join(E.CACHE, f"{sitio}_{anio}.npz"))
            keep = E.dias_validos(anio, z["A"].shape[0])
            T, p, n = E.prueba(E.matriz(z["A"][keep], z["G"][keep], z["TH"][keep], z["SP"][keep], z["az"]),
                               E.NPERM, rng)
            r = ref["pruebas"][f"{sitio} {anio}"]
            igual = T == r["T"] and p == r["p"] and n == r["dias_evaluables"]
            out["volcanes"][f"medida {sitio} {anio}"] = {"T": T, "p": p, "dias": n, "igual_S35e": igual}
            ok &= igual
    out["pasa"] = bool(ok)
    print("LÍNEA BASE ROJA DE CÓDIGO:", "PASA" if ok else "NO PASA", flush=True)
    with open(os.path.join(RES, "s36a_reproducir.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


def armar(v):
    t0d, nd = VENT[v]
    if v == "B" and datetime.utcnow() < B_DESDE:
        sys.exit("ceguera (criterio §4.4): B no se arma antes del 01-02-2027")
    if not json.load(open(os.path.join(RES, "s36a_reproducir.json"), encoding="utf-8"))["pasa"]:
        sys.exit("la línea base roja de código no pasa: no se sigue")
    t0 = time.time()
    btdW, acmW, inst = Z._leer(os.path.join(RAIZ, v), t0d, nd)
    estW = Z.costumbre(acmW, np.isfinite(btdW[:, :, Z.ZONA[0]]))
    print(v, "instrumento", json.dumps(inst), f"{time.time() - t0:.0f} s", flush=True)
    btd25, acm25, est25 = cubos_2025()
    out = {"ventana": v, "desde": f"{t0d:%Y-%m-%d}", "dias": nd, "instrumento": inst, "volcanes": {}}
    for sitio, (la, lo) in E.SITIOS.items():
        g, bctrl, bx = base_2025(sitio, btd25, acm25, est25)
        A, G, FD = armar_ventana(g, bctrl, bx, btdW, acmW, estW)
        TH, SP, falt = P0.viento_sitio(GFS_DIR, t0d, nd, la, lo)
        np.savez_compressed(os.path.join(RAIZ, f"{sitio}_{v}.npz"), A=A.astype("float32"), G=G, FD=FD,
                            TH=TH[:, E.FRANJA], SP=SP[:, E.FRANJA], az=g["az"], dist=g["dist"], pix=g["pix"])
        out["volcanes"][sitio] = {"horas_gfs_faltantes": int(falt), "pixeles": int(len(g["pix"]))}
        print(sitio, v, "armado", out["volcanes"][sitio], f"{time.time() - t0:.0f} s", flush=True)
    with open(os.path.join(RES, f"s36a_armar_{v}.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


def llega(x):
    """Paso 0 (criterio §5): días con viento suficiente y días fuera del SE."""
    return x["dias_con_viento"] >= P0.MIN_DIAS and x["dias_fuera_SE"] >= P0.MIN_FUERA


def paso0(v):
    t0d, nd = VENT[v]
    out = {"ventana": v, "volcanes": {}}
    for sitio, (la, lo) in E.SITIOS.items():
        TH, SP, falt = P0.viento_sitio(GFS_DIR, t0d, nd, la, lo)
        dias = []
        for d in range(nd):
            th, sp = TH[d, E.FRANJA], SP[d, E.FRANJA]
            ok = np.isfinite(th) & (sp >= E.V_MIN)
            if ok.sum() < E.MIN_CUADROS:
                continue
            u = (sp[ok] * np.sin(np.radians(th[ok]))).mean()
            w = (sp[ok] * np.cos(np.radians(th[ok]))).mean()
            dias.append({"dia": f"{t0d + timedelta(days=d):%Y-%m-%d}", "rumbo": round(math.degrees(math.atan2(u, w)) % 360, 1)})
        fuera = [x for x in dias if not (SE[0] <= x["rumbo"] <= SE[1])]
        out["volcanes"][sitio] = {"horas_gfs_faltantes": int(falt), "dias_con_viento": len(dias),
                                  "dias_fuera_SE": len(fuera), "dias": dias}
        print(sitio, v, "días con viento", len(dias), "fuera del SE", len(fuera), "horas GFS faltantes", falt, flush=True)
    out["chillan_llega"] = llega(out["volcanes"]["chillan"])
    out["longavi_llega"] = llega(out["volcanes"]["longavi"])          # enmienda 3
    with open(os.path.join(RES, f"s36a_paso0_{v}.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


def cargar(sitio, v, op="F0-G5"):
    """A, G, TH, SP, az, dist de la ventana con la opción de franja y compuerta (enmienda 2). F0-G5 es la de S35e."""
    z = np.load(os.path.join(RAIZ, f"{sitio}_{v}.npz"))
    fr, gt = op.split("-")
    s = FRANJAS[fr]
    G = z["G"] if gt == "G5" else (z["FD"] <= COMPUERTAS[gt])
    return z["A"][:, s], G[:, s], z["TH"][:, s], z["SP"][:, s], z["az"], z["dist"]


def poder_opcion(op, rng):
    """Enmienda 2: lo mismo que poder() para una opción, sin escribir ningún p observado."""
    A, G, TH, SP, az, dist = cargar("chillan", "A", op)
    M = E.matriz(A, G, TH, SP, az)
    dias = int(np.isfinite(np.diag(M)).sum())
    ps = [E.prueba(M, E.NPERM_BOOT, rng, obs=rng.permutation(M.shape[0]))[1] for _ in range(E.N_UNIF)]
    b = float(np.mean(np.array(ps) <= 0.05))
    c = E.prueba(E.matriz(A, G, np.full_like(TH, 135.0), np.full_like(SP, 10.0), az), 2000, rng)[1]
    pod = {}
    for delta in (0.5, 1.0):
        mask = (E.angdif(az[None, None, :], np.where(np.isfinite(TH), TH, -999.0)[:, :, None]) <= E.ANCHO_INY) \
            & (dist[None, None, :] <= E.R_INY) & (np.isfinite(TH) & (SP >= E.V_MIN))[:, :, None]
        Mi = E.matriz(A - delta * mask, G, TH, SP, az)
        n = Mi.shape[0]
        ex = sum(E.prueba(Mi[np.ix_(idx, idx)], E.NPERM_BOOT, rng)[1] <= 0.05
                 for idx in (rng.integers(0, n, n) for _ in range(E.N_BOOT)))
        pod[str(delta)] = ex / E.N_BOOT
    return {"dias_evaluables": dias, "b_frac_p_le_005": b, "c_p": float(c), "poder_05K": pod["0.5"],
            "poder_1K": pod["1.0"]}


def elegir():
    if os.path.exists(ELECCION):
        sys.exit("la elección ya está hecha: no se repite (enmienda 2)")
    rng = np.random.default_rng(E.SEMILLA)
    tabla = {}
    for op in ORDEN:
        tabla[op] = poder_opcion(op, rng)
        e = tabla[op]
        e["elegible"] = e["poder_1K"] >= 0.8 and 0.02 <= e["b_frac_p_le_005"] <= 0.09 and e["c_p"] == 1.0
        print(op, e, flush=True)
    eleg = [op for op in ORDEN if tabla[op]["elegible"]]
    if not eleg:
        gana = None
    else:
        mejor = max(tabla[op]["poder_05K"] for op in eleg)
        gana = next(op for op in ORDEN if op in eleg and tabla[op]["poder_05K"] >= mejor - 0.02)
    out = {"enmienda": "enmienda_2_2026-12-06.md", "aviso": "sólo poder y líneas base; ningún p observado",
           "opciones": tabla, "elegida": gana,
           "decision": "SIN PODER (verano): B no se mide" if gana is None else f"se mide B con {gana}"}
    if gana is not None:
        out["decision_previa"] = {"poder_05K": tabla[gana]["poder_05K"], "instrumento_vivo_1K": True, "se_mide_B": True}
    print("ELEGIDA:", gana, flush=True)
    with open(ELECCION, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


def poder():
    """S35e §6 y líneas base (b) y (c), sin cambios, con los días de Chillán A."""
    t0 = time.time()
    rng = np.random.default_rng(E.SEMILLA)
    A, G, TH, SP, az, dist = cargar("chillan", "A")
    M = E.matriz(A, G, TH, SP, az)
    out = {"criterio": "s36a criterio_2026-12-06.md", "linea_base_roja": {}, "poder_chillan_A": {}}
    ps = [E.prueba(M, E.NPERM_BOOT, rng, obs=rng.permutation(M.shape[0]))[1] for _ in range(E.N_UNIF)]
    out["linea_base_roja"]["b_viento_de_otro_dia"] = {"frac_p_le_005": float(np.mean(np.array(ps) <= 0.05))}
    Mc = E.matriz(A, G, np.full_like(TH, 135.0), np.full_like(SP, 10.0), az)
    out["linea_base_roja"]["c_viento_constante_SE"] = {"p": E.prueba(Mc, 2000, rng)[1]}
    print(out["linea_base_roja"], flush=True)
    for delta in E.DELTAS:
        mask = (E.angdif(az[None, None, :], np.where(np.isfinite(TH), TH, -999.0)[:, :, None]) <= E.ANCHO_INY) \
            & (dist[None, None, :] <= E.R_INY) & (np.isfinite(TH) & (SP >= E.V_MIN))[:, :, None]
        Mi = E.matriz(A - delta * mask, G, TH, SP, az)
        T_i, p_i, n_i = E.prueba(Mi, E.NPERM, rng)
        n = Mi.shape[0]
        ex = sum(E.prueba(Mi[np.ix_(idx, idx)], E.NPERM_BOOT, rng)[1] <= 0.05
                 for idx in (rng.integers(0, n, n) for _ in range(E.N_BOOT)))
        out["poder_chillan_A"][str(delta)] = {"T_inyectado": T_i, "p_muestra_completa": p_i, "dias": n_i,
                                              "poder": ex / E.N_BOOT}
        print("poder δ", delta, out["poder_chillan_A"][str(delta)], f"{time.time() - t0:.0f} s", flush=True)
    p05, p10 = out["poder_chillan_A"]["0.5"]["poder"], out["poder_chillan_A"]["1.0"]["poder"]
    out["decision_previa"] = {"poder_05K": p05, "instrumento_vivo_1K": p10 >= 0.8, "se_mide_B": p10 >= 0.8}
    with open(os.path.join(RES, "s36a_poder.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


def contribucion(Mx):
    return np.diag(Mx) - np.nanmean(Mx, axis=1)


def s1(c, rng, vecinas=("antuco", "longavi")):
    """Enmienda 1, S1: media de Δ = c(Chillán) − media de c en las vecinas y p por cambio de signo, una cola.
    Enmienda 3: la que decide usa sólo Longaví; la de las dos vecinas se publica al lado."""
    ok = np.isfinite(c["chillan"])
    for x in vecinas:
        ok = ok & np.isfinite(c[x])
    dl = c["chillan"][ok] - sum(c[x][ok] for x in vecinas) / len(vecinas)
    if dl.size == 0:
        return {"dias": 0, "media_K": None, "p": None}
    sg = rng.choice([-1.0, 1.0], size=(NPERM_S1, dl.size))
    p = (1 + np.sum((sg * dl).mean(1) <= dl.mean())) / (NPERM_S1 + 1)
    return {"dias": int(dl.size), "media_K": float(dl.mean()), "p": float(p)}


def rotulo_s1(s1B, s1A):
    if s1A["p"] is None or s1A["p"] <= 0.10:
        return "S1 INVÁLIDA"
    if s1B["p"] is not None and s1B["p"] <= 0.05:
        return "MÁS FRÍO QUE LAS VECINAS"
    if s1B["p"] is not None and s1B["p"] > 0.20:
        return "COMO LAS VECINAS"
    return "NO DECIDIBLE"


def rotular(pB, controles, p05, control_con_rumbos=True):
    """Rótulo del criterio §6 con los p de los controles que deciden. PURA.
    control_con_rumbos (enmienda 3): sin días fuera del SE, un control en calma no prueba nada y no puede respaldar un CONFIRMA."""
    if pB <= 0.05 and min(controles) <= 0.05:
        return "NO SEPARA (meteorología)"
    if pB <= 0.05 and min(controles) > 0.10:
        return "CONFIRMA" if control_con_rumbos else "NO DECIDIBLE (Longaví sin variedad de vientos)"
    if pB > 0.20 and p05 >= 0.8:
        return "NO SE REPITE"
    if pB > 0.05 and p05 < 0.5:
        return "SIN PODER"
    return "NO DECIDIBLE"


def medir():
    if datetime.utcnow() < B_DESDE:
        sys.exit("ceguera (criterio §4.5): la medida es desde el 01-02-2027")
    pod = json.load(open(ELECCION, encoding="utf-8"))        # enmienda 2: el poder de la opción elegida
    op = pod["elegida"]
    if op is None:
        sys.exit("enmienda 2: ninguna opción llegó a 0,8 a 1 K; S36a cerrada SIN PODER (verano), B no se mide")
    rng = np.random.default_rng(E.SEMILLA + 1)
    out = {"criterio": "s36a criterio_2026-12-06.md, enmiendas 1, 2 y 3", "opcion": op, "poder": pod["decision_previa"],
           "pruebas": {}, "secundarias": {}}
    cs = {}
    for v in ("B", "A"):
        cs[v] = {}
        for sitio in E.SITIOS:
            A, G, TH, SP, az, _ = cargar(sitio, v, op)
            Mx = E.matriz(A, G, TH, SP, az)
            T, p, n = E.prueba(Mx, E.NPERM, rng)
            cs[v][sitio] = contribucion(Mx)
            rumbo = []
            for t, w in zip(TH, SP):
                okw = np.isfinite(t) & (w >= E.V_MIN)
                rumbo.append(float(np.degrees(np.arctan2((w[okw] * np.sin(np.radians(t[okw]))).mean(),
                                                         (w[okw] * np.cos(np.radians(t[okw]))).mean())) % 360)
                             if okw.any() else np.nan)
            out["pruebas"][f"{sitio} {v}"] = {"T": T, "p": p, "dias_evaluables": n, "rumbo": rumbo}
            print(sitio, v, "T", round(T, 4), "p", round(p, 4), "días", n, flush=True)
    P = out["pruebas"]
    pB, pA, pAnt, pLon = P["chillan B"]["p"], P["chillan A"]["p"], P["antuco B"]["p"], P["longavi B"]["p"]
    p05 = pod["decision_previa"]["poder_05K"]
    # Enmienda 3: Antuco informa y no decide (51 km² de agua en su corona). El rótulo original se publica siempre al lado.
    paso = json.load(open(os.path.join(RES, "s36a_paso0_B.json"), encoding="utf-8"))
    lon_ok = llega(paso["volcanes"]["longavi"])
    rot = rotular(pB, (pA, pLon), p05, lon_ok)
    orig = rotular(pB, (pA, pAnt, pLon), p05)
    out["rotulo"], out["rotulo_original_con_antuco"], out["longavi_con_rumbos"] = rot, orig, lon_ok
    rs = np.random.default_rng(SEMILLA_S1)
    o1B, o1A = s1(cs["B"], rs), s1(cs["A"], rs)
    rs = np.random.default_rng(SEMILLA_S1)
    s1B, s1A = s1(cs["B"], rs, ("longavi",)), s1(cs["A"], rs, ("longavi",))
    r1 = rotulo_s1(s1B, s1A)
    out["secundarias"]["S1"] = {"B": s1B, "A": s1A, "rotulo": r1}
    out["secundarias"]["S1 original con Antuco"] = {"B": o1B, "A": o1A, "rotulo": rotulo_s1(o1B, o1A)}
    for v in ("B", "A"):
        R = np.array(P[f"chillan {v}"]["rumbo"])
        m = np.isfinite(cs[v]["chillan"]) & (R >= SE[0]) & (R < SE[1])
        c = cs[v]["chillan"][m]
        out["secundarias"][f"S2 {v}"] = {"dias_SE": int(m.sum()), "c_medio_K": float(c.mean()) if c.size else None,
                                         "error_tipico_K": float(c.std(ddof=1) / np.sqrt(c.size)) if c.size > 1 else None}
    print("RÓTULO:", rot, "| con Antuco, como en el criterio original:", orig, "| S1:", r1, flush=True)
    with open(os.path.join(RES, "s36a_resultado.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    v = sys.argv[2] if len(sys.argv) > 2 else None
    if modo == "reproducir":
        reproducir()
    elif modo == "armar" and v in VENT:
        armar(v)
    elif modo == "paso0" and v in VENT:
        paso0(v)
    elif modo == "poder":
        poder()
    elif modo == "elegir":
        elegir()
    elif modo == "medir":
        medir()
    else:
        sys.exit(__doc__)
