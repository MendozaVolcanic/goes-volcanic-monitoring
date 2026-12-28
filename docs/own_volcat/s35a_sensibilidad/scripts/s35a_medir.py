r"""S35a: sensibilidad del píxel GOES donde una pasada fina ve la pluma. Implementa criterio_2026-12-03.md (a8f7645);
los eventos y sus rótulos salen de resultados/rotulos_2026-12-03.md (869bc4a), commiteados antes de leer GOES.

Por qué así: de S22 a S34d ninguna regla encontró la pluma sin saber dónde está; aquí se pregunta otra cosa, si el
píxel de 2 km que una imagen de 10 a 30 m marca con pluma está más bajo de lo que suele (A_p de S34c, contra sus
cuadros de 2026 sin VOLCAT) que los otros píxeles cerca del cráter en el mismo cuadro. El nulo sale del mismo cuadro
(p_e), así que lo que mueve a todo el entorno ese día (estación, nieve, nube regional) no cuenta como acierto.
Reusa sin cambiarlos: s34c_medir (A_p, base de 2025, corrección regional), s20b_comun y s20b_preparar (paralaje, f).

Enmiendas 1, 2 y 3 (por defecto, desde el 06-12; enmienda_1_2026-12-03.md, enmienda_2_2026-12-06.md y enmienda_3_2026-12-06.md): el rango decide
por DÍA contra los días de 2025 (por_dia de s35a_dias_ref.py: mínimo de A_p del día a ±60 min, R = k / n; controles con
20 días o más), y la máscara es la _enm de s35a_fino_s2.py (S20b unida a la sin nieve, las dos a 6 km o menos, referencia por mediana). El R por
cuadro y por día contra 2026 sin VOLCAT se informan y no deciden. El 25, el 27 y el 28-11 pasan a retro.
Con --sin-enmiendas hace exactamente lo de la primera medida (línea base roja 1) y escribe con sufijo _base.

Uso: python -I -B s35a_medir.py [--sin-enmiendas]
     (escribe resultados/s35a_medida_<fecha>[_base].json; registro en D:\goes_notas\s35\s35a\logs)
"""
import json
import math
import os
import sys
import time
import warnings
from datetime import datetime, timedelta

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore", RuntimeWarning)
AQUI = os.path.dirname(os.path.abspath(__file__))
OV = os.path.abspath(os.path.join(AQUI, "..", ".."))
RES = os.path.join(os.path.dirname(AQUI), "resultados")
sys.path.insert(0, os.path.join(OV, "s34c_pixel_crudo", "scripts"))
sys.path.insert(0, os.path.join(OV, "s20b_verdad_alta_res", "scripts"))
import s34c_medir as S  # noqa: E402
import s20b_comun as F  # noqa: E402
import s20b_preparar as P  # noqa: E402
Z, B, M, H24, C29 = S.Z, S.B, S.M, S.H24, S.C29

# ---------- parámetros del criterio ----------
H_DEF, F_PIX, F_EXCL, R_ACIERTO, W_REF = 4000.0, 0.05, 0.02, 0.10, 6
BLOQUE_CENTRO = (42, 46)
FINO = r"D:\goes_notas\s35\s35a\fino"
EVENTOS_V1 = {   # los tres eventos de rotulos_2026-12-03.md; con las enmiendas pasan a retro (enmienda 1)
    "2026-11-25": {"rotulo": "BOCANADA", "id": "S2C_19HBV_20261125_0_L2A", "fuente": "e84", "hora": "14:43:10",
                   "goes": r"D:\goes_notas\s23\s23b"},
    "2026-11-27": {"rotulo": "PLUMA VISIBLE", "id": "S2A_19HBV_20261127_0_L2A", "fuente": "e84", "hora": "14:43:15",
                   "goes": r"D:\goes_notas\s23\s23b"},
    "2026-11-28": {"rotulo": "PLUMA VISIBLE", "id": "S2C_19HBV_20261128_0_L2A", "fuente": "e84", "hora": "14:53:05",
                   "goes": r"D:\goes_notas\s35\s35a\goes"},
}
# Eventos que cuentan con las enmiendas: sólo pasadas posteriores al 30-11 con rótulo commiteado antes de leer GOES.
# Se agregan aquí al rotularlas (rótulo, id, fuente, hora UTC de la pasada, carpeta GOES).
EVENTOS_E12 = {
    "2026-12-03": {"rotulo": "BOCANADA", "id": "S2B_19HBV_20261203_0_L2A", "fuente": "e84", "hora": "14:53:08",
                   "goes": r"D:\goes_notas\s35\s35a\goes"},
    "2026-12-15": {"rotulo": "BOCANADA", "id": "S2C_19HBV_20261215_0_L2A", "fuente": "e84", "hora": "14:43:10",
                   "goes": r"D:\goes_notas\s35\s35a\goes"},
}
SUF_ENM = "_enm"      # máscaras y fino con las enmiendas 1, 2 y 3 (s35a_referencia.SUF)
DIAS_REF_MIN = 20     # enmienda 2: un control entra con 20 días de 2025 o más
S35A_DIAS = {"2026-10-25": (2, 45), "2026-11-08": (0, 45)}   # s35a_dias_ref.json: (k, n) por día contra 2025
RETRO = {     # las dos mañanas ya vistas (S20b): no cuentan
    "2026-10-25": {"id": "LC08_L2SP_233085_20261025_02_T1", "fuente": "pc", "hora": "14:34:31", "pixel": (43, 44),
                   "f_s20b": 0.18},
    "2026-11-08": {"id": "S2C_19HBV_20261108_0_L2A", "fuente": "e84", "hora": "14:53:02", "pixel": (44, 46),
                   "f_s20b": 0.43},
}
S34C_A = {"2026-10-25 14:30": -1.08178, "2026-11-08 14:40": -1.06773}

PIX = S.PIX
RC = np.array([divmod(int(g), M.NX) for g in PIX])
EN_BLOQUE = (np.abs(RC[:, 0] - BLOQUE_CENTRO[0]) <= 1) & (np.abs(RC[:, 1] - BLOQUE_CENTRO[1]) <= 1)


def item(fuente, iid):
    return P.item_e84(iid) if fuente == "e84" else P.item_pc(iid)


def fraccion(pl, H, it):
    """f por píxel ABI (lo de s20b_preparar.main: paralaje del sensor fino devuelta, máscara a H con la de GOES)."""
    dem = np.load(os.path.join(r"D:\goes_notas\s20b", "dem_local.npy")).astype(float)
    vza, vaa = P.angulos_vista(it)
    h_ag = max(H - float(np.nanmedian(dem[pl])), 0.0) if pl.any() else 0.0
    dpar = h_ag * math.tan(math.radians(vza)) if np.isfinite(vza) else 0.0
    plv = F.mover(pl, dpar * math.sin(math.radians(vaa)), dpar * math.cos(math.radians(vaa)))
    area = F.area_pixel_km2()
    return {k: F.acumular(plv, hh) / area for k, hh in (("H", H), ("H-1km", H - 1000), ("H+1km", H + 1000))}


def pixel_y_controles(f):
    fp = f.ravel()[PIX]
    cand = np.where(EN_BLOQUE, -1.0, fp)
    j = int(np.argmax(cand))
    con = fp >= F_EXCL
    cerca = np.zeros(len(PIX), bool)
    for r, c in RC[con]:
        cerca |= (np.abs(RC[:, 0] - r) <= 1) & (np.abs(RC[:, 1] - c) <= 1)
    ctrl = np.flatnonzero(~EN_BLOQUE & ~cerca & ~con)
    return (j if cand[j] >= F_PIX else None), float(cand[j]), ctrl


def cuadro(carpeta, dia, hora):
    """El cuadro que barre Chillán más cerca de la hora de la pasada (S20b §1.3): inicio + fracción del barrido."""
    t = datetime.strptime(f"{dia} {hora}", "%Y-%m-%d %H:%M:%S")
    _, y = F.barrido(F.CRATER[0], F.CRATER[1], 3000.0)
    frac = (0.151844 - float(y)) / (2 * 0.151844)
    filas = []
    base = t.replace(minute=(t.minute // 10) * 10, second=0)
    for k in (-2, -1, 0, 1):
        dt = base + timedelta(minutes=10 * k)
        f = os.path.join(carpeta, "l1b", f"{dt:%Y%m%d_%H%M}.npz")
        if not os.path.exists(f):
            continue
        key = str(np.load(f)["key14"])
        s = datetime.strptime(key.split("_s")[1][:13], "%Y%j%H%M%S")
        e = datetime.strptime(key.split("_e")[1][:13], "%Y%j%H%M%S")
        hc = s + (e - s) * frac
        filas.append({"cuadro": f"{dt:%H:%M}", "hora_chillan": f"{hc:%H:%M:%S}", "dt_min": round((hc - t).total_seconds() / 60, 1)})
    filas.sort(key=lambda r: abs(r["dt_min"]))
    return filas


def rango(a, ref):
    return float((ref <= a).mean()) if ref.size else None


def poisson_binomial_cola(ps, k):
    dist = np.zeros(len(ps) + 1)
    dist[0] = 1.0
    for p in ps:
        dist[1:] = dist[1:] * (1 - p) + dist[:-1] * p
        dist[0] *= (1 - p)
    return float(dist[k:].sum())


def minimos_por_dia(A, EV, dias, s, j):
    """Mínimo de A del píxel j en los cuadros evaluables de cada día a ±60 min del slot s (por_dia de s35a_dias_ref)."""
    zs = [z for z in range(144) if M.dslot(z, s) <= W_REF]
    v = A[np.ix_(list(dias), zs, [j])][:, :, 0]
    ok = EV[np.ix_(list(dias), zs)] & np.isfinite(v)
    m = np.where(ok, v, np.inf).min(1)
    return m[np.isfinite(m)]


def main(enmiendas=True):
    t0 = time.time()
    out = {"criterio": "criterio_2026-12-03.md (a8f7645)", "rotulos": "rotulos_2026-12-03.md (869bc4a)",
           "enmiendas": "1, 2 y 3 (enmienda_1_2026-12-03.md, enmienda_2_2026-12-06.md, enmienda_3_2026-12-06.md)" if enmiendas else "ninguna",
           "eventos": {}, "retro": {}}
    EVENTOS = EVENTOS_E12 if enmiendas else EVENTOS_V1
    # ---------- 2025: base y corrección regional (lo de S34c) ----------
    btd25 = np.load(Z._npy("r25_btd"), mmap_mode="r")
    acm25 = np.load(Z._npy("r25_acm"))
    hay25 = np.isfinite(btd25[:, :, Z.ZONA[0]])
    est25 = Z.costumbre(acm25, hay25)
    FD25, _ = Z.nubes(acm25, est25)
    G25 = FD25 <= B.G_MAX
    USA25 = G25 & H24.despejada("chillan", acm25) & hay25
    btd25 = np.asarray(btd25)
    bctrl = Z.base(btd25, USA25, Z.CTRL)
    X25 = np.ascontiguousarray(btd25[:, :, PIX])
    IP = np.arange(len(PIX))
    bx = Z.base(X25, USA25, IP)
    if enmiendas:      # A_p de 2025 de cada día con la base sin ese día (lo de s35a_dias_ref.py)
        _, DIN25 = Z.nubes(acm25, est25)
        A25 = (X25 - np.array([Z.base(X25, USA25, IP, excl=d) for d in range(Z.NR)])
               - S.regional_px(btd25, DIN25, bctrl, PIX))
        EV25 = G25 & (np.isfinite(A25[:, :, :S.NC]).sum(2) >= S.MIN_PIX)
    del btd25, X25
    # ---------- 2026 del desarrollo: referencias ----------
    est26 = np.load(Z.ESTAT26)
    btd26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_btd.npy")), np.load(Z._npy("n26_btd"))])
    acm26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_acm.npy")), np.load(os.path.join(B.TRAB, "nuevo_acm.npy"))])
    A26, EV26, G26, _, _ = S.preparar(btd26, acm26, est26, bx, bctrl)
    del btd26
    sinv = [B.dia_idx(x) for x in S.SIN_V]
    print(f"base y referencias listas en {time.time() - t0:.0f} s", flush=True)

    def refs(j, s):
        zs = [z for z in range(144) if M.dslot(z, s) <= W_REF]
        v = A26[np.ix_(sinv, zs, [j])][:, :, 0]
        ev = EV26[np.ix_(sinv, zs)]
        return v[ev & np.isfinite(v)]

    def medir(A_d, G_d, acm_d, s, j, ctrl):
        fila = {"compuerta": bool(G_d[s]), "A": S._r(A_d[s, j]), "acm_pixel": int(acm_d[s, PIX[j]])}
        if not (G_d[s] and np.isfinite(A_d[s, j])):
            fila["evaluable"] = False
            return fila
        if enmiendas:
            return medir_dia(A_d, s, j, ctrl, fila)
        r_ref = refs(j, s)
        fila.update({"evaluable": True, "R": rango(A_d[s, j], r_ref), "n_ref": int(r_ref.size)})
        rc, pos = [], []
        for c in ctrl:
            if not np.isfinite(A_d[s, c]):
                continue
            rr = refs(c, s)
            if rr.size < 20:
                continue
            rc.append(rango(A_d[s, c], rr))
            pos.append(rango(A_d[s, c] - 1.0, rr))
        rc, pos = np.array(rc), np.array(pos)
        fila.update({"n_controles": int(rc.size), "p_e": float((rc <= R_ACIERTO).mean()) if rc.size else None,
                     "rango_controles_mediana": float(np.median(rc)) if rc.size else None,
                     "control_positivo_1K": float((pos <= R_ACIERTO).mean()) if pos.size else None,
                     "acierto": fila["R"] is not None and fila["R"] <= R_ACIERTO})
        return fila

    def medir_dia(A_d, s, j, ctrl, fila):
        a = A_d[s, j]
        m25 = minimos_por_dia(A25, EV25, range(Z.NR), s, j)
        k, n = int((m25 <= a).sum()), int(m25.size)
        r_cuadro = refs(j, s)
        m26 = minimos_por_dia(A26, EV26, sinv, s, j)
        fila.update({"evaluable": True, "R": k / n if n else None, "k_dias": k, "n_dias": n,
                     "p_por_dia": round((k + 1) / (n + 1), 3),
                     "no_decide_R_cuadros_2026_sin_VOLCAT": rango(a, r_cuadro), "no_decide_n_cuadros": int(r_cuadro.size),
                     "no_decide_R_dias_2026_sin_VOLCAT": rango(a, m26), "no_decide_n_dias_2026": int(m26.size)})
        rc, pos = [], []
        for c in ctrl:
            if not np.isfinite(A_d[s, c]):
                continue
            mc = minimos_por_dia(A25, EV25, range(Z.NR), s, c)
            if mc.size < DIAS_REF_MIN:
                continue
            rc.append(rango(A_d[s, c], mc))
            pos.append(rango(A_d[s, c] - 1.0, mc))
        rc, pos = np.array(rc), np.array(pos)
        fila.update({"n_controles": int(rc.size), "p_e": float((rc <= R_ACIERTO).mean()) if rc.size else None,
                     "rango_controles_mediana": float(np.median(rc)) if rc.size else None,
                     "control_positivo_1K": float((pos <= R_ACIERTO).mean()) if pos.size else None,
                     "acierto": fila["R"] is not None and fila["R"] <= R_ACIERTO})
        return fila

    # ---------- retro: línea base roja ----------
    for dia, e in RETRO.items():
        z = np.load(os.path.join(r"D:\goes_notas\s20b", f"mascara_{dia}.npz"))
        H = float(z["H"])
        fs = fraccion(z["pluma"], H, item(e["fuente"], e["id"]))
        f = fs["H"]
        j, fmax, ctrl = pixel_y_controles(f)
        pv = tuple(int(x) for x in RC[j]) if j is not None else None
        assert pv == e["pixel"], (dia, pv)
        assert abs(f[pv] - float(z["f"][pv])) < 0.01 and abs(f[pv] - e["f_s20b"]) < 0.01, (dia, f[pv])
        d = B.dia_idx(dia)
        s_dec = M.slot("14:30" if dia == "2026-10-25" else "14:40")       # el cuadro que decidió en S20b
        fila = medir(A26[d], G26[d], acm26[d], s_dec, j, ctrl)
        assert abs(fila["A"] - S34C_A[f"{dia} {M.hhmm(s_dec)}"]) < 1e-3, fila
        if enmiendas:      # línea base roja 2 de la enmienda 2: el (k, n) por día de s35a_dias_ref.json
            assert (fila["k_dias"], fila["n_dias"]) == S35A_DIAS[dia], (dia, fila["k_dias"], fila["n_dias"])
        fila.update({"pixel": list(pv), "f": round(fmax, 3), "H_m": H, "cuadro": M.hhmm(s_dec)})
        out["retro"][dia] = fila
        print("RETRO", dia, json.dumps(fila, ensure_ascii=False), flush=True)
    out["linea_base_roja"] = {"pixel_f_y_A_de_S20b_y_S34c": True}
    if enmiendas:
        out["linea_base_roja"]["k_n_por_dia_de_s35a_dias_ref"] = True
    print("línea base roja OK", flush=True)

    # ---------- eventos (y, con las enmiendas, los retro de la enmienda 1) ----------
    filas_ok = []
    lista = [(d, e, False) for d, e in EVENTOS.items()]
    if enmiendas:
        lista = [(d, e, True) for d, e in EVENTOS_V1.items()] + lista
    for dia, e, es_retro in lista:
        suf = SUF_ENM if enmiendas else ""
        if not os.path.exists(os.path.join(FINO, f"mascara_{dia}{suf}.npz")):
            print("falta la máscara", dia, suf, "(correr s35a_fino_s2.py)", flush=True)
            continue
        fino = json.load(open(os.path.join(RES, f"fino_{dia}{suf}.json"), encoding="utf-8"))
        alt = fino.get("altura_sombra") or {}
        H, fuente_h = (float(alt["H_m"]), "sombra") if alt.get("valida") else (H_DEF, "fija 4.000 m (sombra no válida)")
        pl = np.load(os.path.join(FINO, f"mascara_{dia}{suf}.npz"))["pluma"]
        it = item(e["fuente"], e["id"])
        fs = fraccion(pl, H, it)
        j, fmax, ctrl = pixel_y_controles(fs["H"])
        fila = {"rotulo": e["rotulo"], "hora_pasada": e["hora"], "H_m": H, "fuente_H": fuente_h,
                "f_max_fuera_del_bloque": round(fmax, 3),
                "pixeles_f_ge_002": int((fs["H"].ravel()[PIX] >= F_EXCL).sum()),
                "f_bloque_crater": round(float(fs["H"].ravel()[PIX][EN_BLOQUE].sum()), 3)}
        for k in ("H-1km", "H+1km"):
            jj, ff, _ = pixel_y_controles(fs[k])
            fila[f"pixel_{k}"] = (list(map(int, RC[jj])) if jj is not None else None, round(ff, 3))
        destino = out.setdefault("retro_enmienda_1", {}) if es_retro else out["eventos"]
        if es_retro:
            fila["no_cuenta"] = "retro: la enmienda 1 se pensó mirando sus figuras"
        if j is None:
            fila["estado"] = "SIN PÍXEL"
            destino[dia] = fila
            print("EVENTO", dia, json.dumps(fila, ensure_ascii=False), flush=True)
            continue
        pv = tuple(int(x) for x in RC[j])
        g = PIX[j]
        fila.update({"pixel": list(pv), "dist_km": round(float(S.DIST[g]), 1)})
        cs = cuadro(e["goes"], dia, e["hora"])
        fila["cuadros"] = cs
        btd, acm, inst = Z._leer(e["goes"], datetime.strptime(dia, "%Y-%m-%d"), 1)
        A_d, _, G_d, _, _ = S.preparar(btd, acm, est26, bx, bctrl)
        s = M.slot(cs[0]["cuadro"])
        fila["decide"] = medir(A_d[0], G_d[0], acm[0], s, j, ctrl)
        if len(cs) > 1:
            fila["otro_cuadro"] = {"cuadro": cs[1]["cuadro"], **medir(A_d[0], G_d[0], acm[0], M.slot(cs[1]["cuadro"]), j, ctrl)}
        fila["estado"] = "EVALUABLE" if fila["decide"]["evaluable"] else "SIN DATO"
        if fila["decide"]["evaluable"] and not es_retro:
            filas_ok.append(fila["decide"])
        destino[dia] = fila
        print("EVENTO", dia, json.dumps(fila, ensure_ascii=False), flush=True)

    E = len(filas_ok)
    K = sum(int(x["acierto"]) for x in filas_ok)
    ps = [x["p_e"] for x in filas_ok]
    out["acumulado"] = {"E": E, "K": K, "suma_p_e": round(float(sum(ps)), 3),
                        "p_poisson_binomial": poisson_binomial_cola(ps, K) if E else None,
                        "nota": "parcial: el rótulo sale al juntar 6 eventos evaluables o el 31-01-2027 (criterio §4)"}
    print("ACUMULADO", out["acumulado"], flush=True)
    out["segundos"] = round(time.time() - t0)
    suf = "" if enmiendas else "_base"
    with open(os.path.join(RES, f"s35a_medida_{datetime.now():%Y-%m-%d}{suf}.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("listo", out["segundos"], "s", flush=True)


if __name__ == "__main__":
    main(enmiendas="--sin-enmiendas" not in sys.argv[1:])
