r"""S32c: el espejo de VOLCAT de S32b, congelado (c = -2,00, k = 2), en Nevados de Chillán (criterio_2026-11-30.md).

No reimplementa la regla: importa `linea_base`, `espejo`, `por_dia`, `resumen`, `nulo` y `sintetica` de
s32b_medir.py sin cambios. Para que `geometria`, `cargar_l1b` y `cobertura` de S32b lean Chillán, se apunta el
módulo común de S32b a la carpeta L1b de S32c y a un catálogo de un solo volcán. Una sola corrida.

Uso: python -I -B s32c_medir.py medir
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import s32c_comun as C  # noqa: E402

K = C.K
K.L1B = C.L1B
K.VOLCANES = {C.CLAVE: (C.NOMBRE, C.GVP, C.LAT, C.LON, C.COTA, C.SECTOR)}
import s32b_medir as M  # noqa: E402

RES = AQUI.parent / "resultados"
C_CONG, K_CONG = -2.00, 2
VENTANA = ("2026-10-30", "2026-11-28")


def derangements(n: int) -> int:
    d = [1, 0]
    for i in range(2, n + 1):
        d.append((i - 1) * (d[-1] + d[-2]))
    return d[n]


def etiquetas_volcat():
    et = {}
    for r in csv.DictReader(open(RES / "s32c_volcat_por_cuadro.csv", encoding="utf-8")):
        t = datetime.strptime(r["cuadro"], "%Y-%m-%d_%H-%M-%S").replace(tzinfo=timezone.utc)
        t = t.replace(minute=t.minute - t.minute % 10, second=0)
        et[(r["volcan"], t)] = (r["estado"], r["nacimiento"] == "1")
    return et


def sintetica_chillan():
    """La sintética de S32b (`s32b_medir.sintetica`) con la geometría de la ventana de Chillán. Copia línea a línea
    con un solo cambio (enmienda 1): el objeto chico de la prueba de continuación son los 2 píxeles más cercanos a
    (3 km, 0 km), porque en Chillán la caja de ±1,2 km de S32b no contiene ningún píxel (píxel de 2,09 x 2,85 km)."""
    from datetime import timedelta
    rng = np.random.default_rng(1)
    dist, xy = M.geometria(C.CLAVE)
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    ts = [t0 + timedelta(minutes=10 * i) for i in range(8)]
    ts = ts[:5] + [ts[4] + timedelta(minutes=40)] + [ts[4] + timedelta(minutes=50)]
    z = rng.normal(0, 1, (len(ts), 2 * M.MEDIO, 2 * M.MEDIO)).clip(-3.0, 3.0)
    ok = True
    z0 = z.copy()
    sal0 = M.espejo(ts, z0, dist, xy, -3.5, 1)
    ok &= not any(n for _p, n in sal0)
    for i, cx in enumerate((5.0, 15.0, 25.0, 35.0, 45.0, 55.0)):
        m = (np.abs(xy[..., 0] - cx) < 3) & (np.abs(xy[..., 1]) < 3)
        z[i][m] = -5.0
    sal = M.espejo(ts, z, dist, xy, -3.5, 1)
    ok &= sal[0][1] and sal[0][0]
    ok &= not sal[1][1] and not sal[1][0]
    cont = M.espejo(ts[:5], z[:5], dist, xy, -3.5, 1)
    print("sintética: sin pluma ningún nacimiento:", not any(n for _p, n in sal0),
          "| nace en 0:", sal[0], "| cuadro 1:", sal[1], "| tras hueco:", sal[5])
    ok &= not sal[5][1] and not sal[5][0]
    ok &= len(cont) == 5
    z2 = z0[:2].copy()
    m0 = (np.abs(xy[..., 0] - 5) < 3) & (np.abs(xy[..., 1]) < 3)
    dd = np.hypot(xy[..., 0] - 3, xy[..., 1])                        # enmienda 1
    m1 = dd <= np.sort(dd, axis=None)[1]
    z2[0][m0] = -5.0
    z2[1][m1] = -5.0
    s2 = M.espejo(ts[:2], z2, dist, xy, -3.5, 4)
    print("sintética continuación: tamaños", int(m0.sum()), int(m1.sum()), "salida", s2)
    ok &= s2[0] == (True, True) and s2[1] == (True, False) and 0 < m1.sum() < 4
    return bool(ok)


def medir() -> int:
    et = etiquetas_volcat()
    ok = sintetica_chillan()
    print("sintética (geometría de Chillán):", "OK" if ok else "FALLA", flush=True)
    if not ok:
        print("PARO: la comprobación sintética falló (criterio §5.1)")
        return 1
    cob = M.cobertura(et)
    btd = M.cargar_l1b(C.CLAVE)
    ts, z = M.linea_base(btd)            # §5.2: recibe sólo el cubo L1b
    dist, xy = M.geometria(C.CLAVE)
    print("línea base", len(ts), "cuadros,", ts[0], "a", ts[-1], flush=True)
    sal = M.espejo(ts, z, dist, xy, C_CONG, K_CONG)
    dev = M.por_dia(C.CLAVE, ts, sal, et, *VENTANA)
    r = {"criterio": "criterio_2026-11-30.md", "configuracion": {"c": C_CONG, "k": K_CONG},
         "cobertura": cob, "cuadros_l1b": len(ts)}
    r.update(M.resumen(dev))
    n = len(dev)
    piso = 1.0 / (derangements(n) + 1) if n >= 2 else 1.0
    r["piso_exacto_nulo"] = piso
    if n >= 2:
        T, p = M.nulo([(C.CLAVE, ts, sal, VENTANA[0], VENTANA[1], dev)], et, np.random.default_rng(M.SEMILLA))
        r["p_D"] = p
    if n < M.MIN_DIAS or piso > M.P_MAX:
        r["rotulo"] = "NO EVALUABLE"
    else:
        a_, b_ = r["sens"] >= M.SENS_MIN_R, r["fa"] <= M.FA_MAX_R
        r["rotulo"] = "REPRODUCE" if (r["p_D"] <= M.P_MAX and a_ and b_) else (
            "PARCIAL" if r["p_D"] <= M.P_MAX else "NO REPRODUCE")
    r["por_dia_evaluable"] = {d: {"sens": x[0], "fa": x[1], "P": x[2], "N": x[3]} for d, x in sorted(dev.items())}

    # ---- informativo
    pos = {t: i for i, t in enumerate(ts)}
    tp = fp = nP = nN = 0
    dia = defaultdict(lambda: Counter())
    hora_esp = Counter()
    nac_tot = nac_ok = 0
    filas = []
    for i, (t, (pp, nace)) in enumerate(zip(ts, sal)):
        d = t.strftime("%Y-%m-%d")
        if not (VENTANA[0] <= d <= VENTANA[1]):
            continue
        e = et.get((C.CLAVE, t), ("sin_png", False))
        filas.append({"volcan": C.CLAVE, "cuadro": t.strftime("%Y-%m-%d_%H-%M"), "c": C_CONG, "k": K_CONG,
                      "espejo_P": int(pp), "espejo_nace": int(nace), "volcat": e[0], "volcat_nace": int(e[1])})
        dia[d]["espejo_P"] += pp
        dia[d]["espejo_nace"] += nace
        dia[d]["cuadros"] += 1
        if pp:
            hora_esp[t.hour] += 1
        if e[0] == "P":
            nP += 1
            tp += pp
            dia[d]["P"] += 1
            dia[d]["P_con_espejo"] += pp
            if e[1]:
                nac_tot += 1
                nac_ok += any(sal[j][0] for j in range(max(0, i - 1), min(len(ts), i + 2)))
        elif e[0] == "N":
            nN += 1
            fp += pp
            dia[d]["N"] += 1
            dia[d]["N_con_espejo"] += pp
        else:
            dia[d][e[0]] += 1
    r["juntos"] = {"P": nP, "N": nN, "sens": tp / nP if nP else None, "fa": fp / nN if nN else None}
    r["nacimientos_volcat"] = nac_tot
    r["nacimientos_con_espejo_pm1"] = nac_ok
    r["por_dia_todos"] = {d: dict(c) for d, c in sorted(dia.items())}
    r["espejo_P_por_hora_utc"] = {h: hora_esp[h] for h in range(24)}
    print({q: r.get(q) for q in ("dias", "sens", "fa", "T", "p_D", "piso_exacto_nulo", "rotulo", "juntos",
                                 "nacimientos_volcat", "nacimientos_con_espejo_pm1")}, flush=True)
    with open(RES / "s32c_por_cuadro.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    json.dump(r, open(RES / "s32c_resultado.json", "w", encoding="utf-8"), indent=1, default=str)
    return 0


if __name__ == "__main__":
    if (sys.argv[1] if len(sys.argv) > 1 else "") == "medir":
        sys.exit(medir())
    print(__doc__)
