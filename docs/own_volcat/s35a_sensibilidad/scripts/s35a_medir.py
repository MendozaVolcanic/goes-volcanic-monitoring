r"""S35a: sensibilidad del píxel GOES donde una pasada fina ve la pluma. Implementa criterio_2026-12-03.md (a8f7645);
los eventos y sus rótulos salen de resultados/rotulos_2026-12-03.md (869bc4a), commiteados antes de leer GOES.

Por qué así: de S22 a S34d ninguna regla encontró la pluma sin saber dónde está; aquí se pregunta otra cosa, si el
píxel de 2 km que una imagen de 10 a 30 m marca con pluma está más bajo de lo que suele (A_p de S34c, contra sus
cuadros de 2026 sin VOLCAT) que los otros píxeles cerca del cráter en el mismo cuadro. El nulo sale del mismo cuadro
(p_e), así que lo que mueve a todo el entorno ese día (estación, nieve, nube regional) no cuenta como acierto.
Reusa sin cambiarlos: s34c_medir (A_p, base de 2025, corrección regional), s20b_comun y s20b_preparar (paralaje, f).

Uso: python -I -B s35a_medir.py   (escribe resultados/s35a_medida_<fecha>.json; registro en D:\goes_notas\s35\s35a\medir.log)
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
EVENTOS = {   # los tres eventos de rotulos_2026-12-03.md
    "2026-11-25": {"rotulo": "BOCANADA", "id": "S2C_19HBV_20261125_0_L2A", "fuente": "e84", "hora": "14:43:10",
                   "goes": r"D:\goes_notas\s23\s23b"},
    "2026-11-27": {"rotulo": "PLUMA VISIBLE", "id": "S2A_19HBV_20261127_0_L2A", "fuente": "e84", "hora": "14:43:15",
                   "goes": r"D:\goes_notas\s23\s23b"},
    "2026-11-28": {"rotulo": "PLUMA VISIBLE", "id": "S2C_19HBV_20261128_0_L2A", "fuente": "e84", "hora": "14:53:05",
                   "goes": r"D:\goes_notas\s35\s35a\goes"},
}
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


def main():
    t0 = time.time()
    out = {"criterio": "criterio_2026-12-03.md (a8f7645)", "rotulos": "rotulos_2026-12-03.md (869bc4a)",
           "eventos": {}, "retro": {}}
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
    bx = Z.base(X25, USA25, np.arange(len(PIX)))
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
        fila.update({"pixel": list(pv), "f": round(fmax, 3), "H_m": H, "cuadro": M.hhmm(s_dec)})
        out["retro"][dia] = fila
        print("RETRO", dia, json.dumps(fila, ensure_ascii=False), flush=True)
    out["linea_base_roja"] = {"pixel_f_y_A_de_S20b_y_S34c": True}
    print("línea base roja OK", flush=True)

    # ---------- eventos ----------
    filas_ok = []
    for dia, e in EVENTOS.items():
        fino = json.load(open(os.path.join(RES, f"fino_{dia}.json"), encoding="utf-8"))
        alt = fino.get("altura_sombra") or {}
        H, fuente_h = (float(alt["H_m"]), "sombra") if alt.get("valida") else (H_DEF, "fija 4.000 m (sombra no válida)")
        pl = np.load(os.path.join(FINO, f"mascara_{dia}.npz"))["pluma"]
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
        if j is None:
            fila["estado"] = "SIN PÍXEL"
            out["eventos"][dia] = fila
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
        if fila["decide"]["evaluable"]:
            filas_ok.append(fila["decide"])
        out["eventos"][dia] = fila
        print("EVENTO", dia, json.dumps(fila, ensure_ascii=False), flush=True)

    E = len(filas_ok)
    K = sum(int(x["acierto"]) for x in filas_ok)
    ps = [x["p_e"] for x in filas_ok]
    out["acumulado"] = {"E": E, "K": K, "suma_p_e": round(float(sum(ps)), 3),
                        "p_poisson_binomial": poisson_binomial_cola(ps, K) if E else None,
                        "nota": "parcial: el rótulo sale al juntar 6 eventos evaluables o el 31-01-2027 (criterio §4)"}
    print("ACUMULADO", out["acumulado"], flush=True)
    out["segundos"] = round(time.time() - t0)
    with open(os.path.join(RES, f"s35a_medida_{datetime.now():%Y-%m-%d}.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("listo", out["segundos"], "s", flush=True)


if __name__ == "__main__":
    main()
