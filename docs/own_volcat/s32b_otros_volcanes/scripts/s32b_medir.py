r"""S32b: espejo de la vía pluma de VOLCAT en otros volcanes (criterio_2026-11-29.md).

Pasos (uno por subcomando):
  comprobar  §6 del criterio: sintética del espejo y cobertura por volcán (PNG, L1b, ambos)
  medir      línea base propia por píxel y hora; con la enmienda 1, para cada volcán elegible se aprende la
             configuración con los otros elegibles y se prueba una vez en él, nulo por días. Escribe ../resultados/.
Uso: python -I -B s32b_medir.py comprobar | medir
"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from scipy import ndimage

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import s32b_comun as K  # noqa: E402

RES = AQUI.parent / "resultados"
MEDIO = 32
C_GRILLA = [round(-1.0 - 0.25 * i, 2) for i in range(11)]       # -1,00 a -3,50
K_GRILLA = [1, 2, 3]
ANCLA_KM = 10.0
VEL_KMS = 0.05
GAP_S = 1800
FA_PRESUP_A = 0.10
FA_MAX_R = 0.20
SENS_MIN_R = 0.50
P_MAX = 0.01
NPERM = 9999
SEMILLA = 32002
MIN_PN = 3
MIN_DIAS = 5
ESTRUCT = np.ones((3, 3), bool)


# ---------------------------------------------------------------- geometría de la ventana
def geometria(clave):
    """lat, lon, distancia al volcán (km) y coordenadas planas locales (km) de cada píxel de la ventana."""
    _n, _g, lat0, lon0, _z, _s = K.VOLCANES[clave]
    w = K.ventana(lat0, lon0, MEDIO)
    filas = np.arange(w["y0"], w["y1"])[:, None] * np.ones((1, 2 * MEDIO))
    cols = np.ones((2 * MEDIO, 1)) * np.arange(w["x0"], w["x1"])[None, :]
    la, lo = K.xy_a_latlon(K.X0 + cols * K.PASO, K.Y0 - filas * K.PASO)
    d = K.hav_km(la, lo, lat0, lon0)
    y = np.radians(la - lat0) * 6371.0
    x = np.radians(lo - lon0) * 6371.0 * np.cos(np.radians(lat0))
    return d, np.stack([x, y], -1)


# ---------------------------------------------------------------- datos
def cargar_l1b(clave):
    """{datetime: BTD (64x64 float32)} del volcán. Sólo L1b: no toca VOLCAT."""
    out = {}
    for p in sorted(K.L1B.glob("*/*.npz")):
        t = datetime.strptime(p.stem, "%Y-%m-%d_%H-%M").replace(tzinfo=timezone.utc)
        z = np.load(p)
        bt = {}
        for b in (14, 15):
            raw = z[f"{clave}_c{b}"].astype("float64")
            sf, ao, fill, fk1, fk2, bc1, bc2 = z[f"meta_c{b}"]
            rad = raw * sf + ao
            rad[raw == fill] = np.nan
            rad[rad <= 0] = np.nan
            bt[b] = K.bt_de_rad(rad, (fk1, fk2, bc1, bc2))
        out[t] = (bt[14] - bt[15]).astype("float32")
    return out


def linea_base(btd: dict):
    """z por cuadro con la mediana y 1,4826·MAD del mismo píxel a la misma hora UTC (30 días). Recibe sólo el cubo
    L1b (§6.3: no ve VOLCAT). Menos de 15 valores en esa hora: se usa todo el día del píxel."""
    ts = sorted(btd)
    cubo = np.stack([btd[t] for t in ts])
    horas = np.array([t.hour for t in ts])
    med_d = np.nanmedian(cubo, 0)
    s_d = 1.4826 * np.nanmedian(np.abs(cubo - med_d), 0)
    z = np.empty_like(cubo)
    for h in range(24):
        sel = horas == h
        if not sel.any():
            continue
        sub = cubo[sel]
        n = np.isfinite(sub).sum(0)
        med = np.nanmedian(sub, 0)
        s = 1.4826 * np.nanmedian(np.abs(sub - med), 0)
        usa_dia = n < 15
        med = np.where(usa_dia, med_d, med)
        s = np.where(usa_dia, s_d, s)
        z[sel] = (sub - med) / np.maximum(s, 0.1)
    return ts, z


# ---------------------------------------------------------------- el espejo
def espejo(ts, z, dist, xy, c, k):
    """Devuelve por cuadro (P del espejo, hubo nacimiento). §3 del criterio."""
    pub_prev, t_prev = None, None
    salida = []
    ancla = dist <= ANCLA_KM
    paso = (float(np.nanmedian(np.hypot(*np.diff(xy, axis=0).transpose(2, 0, 1)))),
            float(np.nanmedian(np.hypot(*np.diff(xy, axis=1).transpose(2, 0, 1)))))
    for i, t in enumerate(ts):
        cand = np.nan_to_num(z[i], nan=0.0) <= c
        etq, n = ndimage.label(cand, ESTRUCT)
        pub = np.zeros_like(cand)
        nac = False
        if n:
            tam = ndimage.sum(cand, etq, index=np.arange(1, n + 1))
            toca = ndimage.maximum(ancla, etq, index=np.arange(1, n + 1)) > 0
            nace = np.concatenate([[False], (tam >= k) & toca])
            if nace.any():
                pub |= nace[etq]
                nac = True
            if pub_prev is not None and pub_prev.any() and (t - t_prev).total_seconds() <= GAP_S:
                radio = VEL_KMS * (t - t_prev).total_seconds()
                # Distancia de cada píxel al publicado más cercano del cuadro anterior: mapa de distancias en la
                # grilla con el lado medio del píxel de la ventana (en ±64 km difiere < 5 % de la geometría exacta).
                dmap = ndimage.distance_transform_edt(~pub_prev, sampling=paso)
                dmin = ndimage.minimum(dmap, etq, index=np.arange(1, n + 1))
                pub |= np.concatenate([[False], dmin <= radio])[etq]
        salida.append((bool((pub & ancla).any()), nac))
        pub_prev, t_prev = pub, t
    return salida


# ---------------------------------------------------------------- VOLCAT
def etiquetas_volcat():
    """{(volcán, datetime del disco completo): 'P'|'N'|'otro', y si es nacimiento de VOLCAT}."""
    et = {}
    for r in csv.DictReader(open(RES / "s32b_volcat_por_cuadro.csv", encoding="utf-8")):
        t = datetime.strptime(r["cuadro"], "%Y-%m-%d_%H-%M-%S").replace(tzinfo=timezone.utc)
        t = t.replace(minute=t.minute - t.minute % 10, second=0)
        et[(r["volcan"], t)] = (r["estado"], r["nacimiento"] == "1")
    return et


def por_dia(clave, ts, sal, et, desde, hasta, etiq_de=None):
    """Sens_d y FA_d por día evaluable. etiq_de: {día: día cuyas etiquetas se usan} (nulo)."""
    idx = defaultdict(list)
    for t, (p, _n) in zip(ts, sal):
        d = t.strftime("%Y-%m-%d")
        if desde <= d <= hasta:
            idx[d].append((t, p))
    res = {}
    for d, fr in idx.items():
        d2 = etiq_de.get(d, d) if etiq_de else d
        tp = fp = np_ = nn = 0
        for t, p in fr:
            t2 = t if d2 == d else t.replace(year=int(d2[:4]), month=int(d2[5:7]), day=int(d2[8:]))
            e = et.get((clave, t2))
            if e is None or e[0] == "otro":
                continue
            if e[0] == "P":
                np_ += 1
                tp += p
            else:
                nn += 1
                fp += p
        if np_ >= MIN_PN and nn >= MIN_PN:
            res[d] = (tp / np_, fp / nn, np_, nn)
    return res


def resumen(dias):
    if not dias:
        return {"dias": 0}
    s = [v[0] for v in dias.values()]
    f = [v[1] for v in dias.values()]
    return {"dias": len(dias), "sens": float(np.mean(s)), "fa": float(np.mean(f)),
            "T": float(np.mean(np.array(s) - np.array(f)))}


def nulo(bloques, et, rng):
    """bloques: [(clave, ts, sal, desde, hasta, dias_eval)]. T real y p_D por permutación sin puntos fijos."""
    reales = [v for b in bloques for v in b[5].values()]
    T = float(np.mean([v[0] - v[1] for v in reales]))
    cuenta = 0
    for _ in range(NPERM):
        vals = []
        for clave, ts, sal, desde, hasta, dev in bloques:
            dias = sorted(dev)
            while True:
                perm = rng.permutation(len(dias))
                if not (perm == np.arange(len(dias))).any():
                    break
            mapa = {dias[i]: dias[perm[i]] for i in range(len(dias))}
            r = por_dia(clave, ts, sal, et, desde, hasta, etiq_de=mapa)
            vals += [v[0] - v[1] for d, v in r.items() if d in dev]
        if vals and np.mean(vals) >= T:
            cuenta += 1
    return T, (1 + cuenta) / (NPERM + 1)


# ---------------------------------------------------------------- comprobaciones §6
def sintetica():
    rng = np.random.default_rng(1)
    dist, xy = geometria("sabancaya")
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    ts = [t0 + timedelta(minutes=10 * i) for i in range(8)]
    ts = ts[:5] + [ts[4] + timedelta(minutes=40)] + [ts[4] + timedelta(minutes=50)]
    z = rng.normal(0, 1, (len(ts), 2 * MEDIO, 2 * MEDIO)).clip(-3.0, 3.0)
    ok = True
    z0 = z.copy()
    sal0 = espejo(ts, z0, dist, xy, -3.5, 1)
    ok &= not any(n for _p, n in sal0)
    # pluma: nace a ~5 km del volcán y se mueve 10 km por cuadro hacia el este (cuadros 0 a 4, cada 10 min);
    # el cuadro 5 llega 40 min después del 4: aunque la pluma siga cerca, la cadena se corta (> 30 min).
    for i, cx in enumerate((5.0, 15.0, 25.0, 35.0, 45.0, 55.0)):
        m = (np.abs(xy[..., 0] - cx) < 3) & (np.abs(xy[..., 1]) < 3)
        z[i][m] = -5.0
    sal = espejo(ts, z, dist, xy, -3.5, 1)
    ok &= sal[0][1] and sal[0][0]                   # nace y toca el disco
    ok &= not sal[1][1] and not sal[1][0]           # a 12-18 km: no nace ni toca el disco
    cont = espejo(ts[:5], z[:5], dist, xy, -3.5, 1)
    print("sintética: sin pluma ningún nacimiento:", not any(n for _p, n in sal0),
          "| nace en 0:", sal[0], "| cuadro 1:", sal[1], "| tras hueco:", sal[5])
    ok &= not sal[5][1] and not sal[5][0]
    ok &= len(cont) == 5
    # continuación que sí toca el disco: con k = 4, el cuadro 0 nace (objeto de ~9 píxeles) y el 1 trae un objeto de
    # 1 a 2 píxeles junto al cráter, que no puede nacer por tamaño pero se publica por seguimiento.
    z2 = z0[:2].copy()
    m0 = (np.abs(xy[..., 0] - 5) < 3) & (np.abs(xy[..., 1]) < 3)
    m1 = (np.abs(xy[..., 0] - 3) < 1.2) & (np.abs(xy[..., 1]) < 1.2)
    z2[0][m0] = -5.0
    z2[1][m1] = -5.0
    s2 = espejo(ts[:2], z2, dist, xy, -3.5, 4)
    print("sintética continuación: tamaños", int(m0.sum()), int(m1.sum()), "salida", s2)
    ok &= s2[0] == (True, True) and s2[1] == (True, False) and 0 < m1.sum() < 4
    return bool(ok)


def cobertura(et):
    l1b = {datetime.strptime(p.stem, "%Y-%m-%d_%H-%M").replace(tzinfo=timezone.utc)
           for p in K.L1B.glob("*/*.npz")}
    out = {}
    for clave in K.VOLCANES:
        png = {t for (v, t) in et if v == clave and "2026-10-30" <= t.strftime("%Y-%m-%d") <= "2026-11-28"}
        ambos = png & l1b
        pn = [et[(clave, t)][0] for t in ambos]
        out[clave] = {"png": len(png), "l1b": len([t for t in l1b if "2026-10-30" <= t.strftime("%Y-%m-%d") <= "2026-11-28"]),
                      "ambos": len(ambos), "P": pn.count("P"), "N": pn.count("N"), "otro": pn.count("otro")}
        print(clave, out[clave])
    return out


# ---------------------------------------------------------------- medida (enmienda 1: dejar un volcán afuera)
TODOS = ("sabancaya", "popocatepetl", "sangay", "reventador", "fuego", "santamaria")
VENTANA = ("2026-10-30", "2026-11-13")   # enmienda 2: cosecha VOLCAT cortada por disco tras el 13-11


def elegir(tabla):
    validas = [r for r in tabla if r["dias"] and r["fa"] <= FA_PRESUP_A]
    if not validas:
        return None
    return sorted(validas, key=lambda r: (-r["T"], r["c"], -r["k"]))[0]


def medir():
    RES.mkdir(parents=True, exist_ok=True)
    et = etiquetas_volcat()
    if not sintetica():
        print("PARO: la comprobación sintética falló (§6.2)")
        return 1
    cob = cobertura(et)
    rng = np.random.default_rng(SEMILLA)
    resultado = {"criterio": "criterio_2026-11-29.md + enmienda_1_antes_de_medir_2026-11-29.md", "cobertura": cob}

    datos = {}
    for clave in TODOS:
        ts, z = linea_base(cargar_l1b(clave))
        dist, xy = geometria(clave)
        datos[clave] = (ts, z, dist, xy)
        print("línea base", clave, len(ts), "cuadros", flush=True)

    # elegibilidad (sólo VOLCAT): días con 3 P y 3 N con L1b
    eleg = {}
    for clave in TODOS:
        ts = datos[clave][0]
        dev = por_dia(clave, ts, [(False, False)] * len(ts), et, *VENTANA)
        eleg[clave] = len(dev)
    resultado["dias_evaluables"] = eleg
    elegibles = [v for v in TODOS if eleg[v] >= MIN_DIAS]
    resultado["elegibles"] = elegibles
    print("días evaluables", eleg, "elegibles", elegibles, flush=True)
    if len(elegibles) < 2:
        resultado["rotulo_global"] = "NO EVALUABLE (menos de 2 volcanes elegibles)"
        json.dump(resultado, open(RES / "s32b_resultado.json", "w", encoding="utf-8"), indent=1, default=str)
        return 0

    # el espejo de cada volcán elegible en las 33 configuraciones, y sus días
    salidas, dias = {}, {}
    for c in C_GRILLA:
        for k in K_GRILLA:
            for clave in elegibles:
                ts, z, dist, xy = datos[clave]
                sal = espejo(ts, z, dist, xy, c, k)
                salidas[(clave, c, k)] = sal
                dias[(clave, c, k)] = por_dia(clave, ts, sal, et, *VENTANA)
        print("configuraciones con c =", c, "listas", flush=True)

    filas_cuadro = []
    resultado["prueba"] = {}
    for V in elegibles:
        otros = [v for v in elegibles if v != V]
        tabla = []
        for c in C_GRILLA:
            for k in K_GRILLA:
                todos = {(v, d): x for v in otros for d, x in dias[(v, c, k)].items()}
                r = resumen(todos)
                r.update(c=c, k=k)
                tabla.append(r)
        el = elegir(tabla)
        r = {"aprende_con": otros, "aprendizaje": tabla}
        if el is None:
            r["rotulo"] = "NO APRENDIDA"
            resultado["prueba"][V] = r
            print(V, "NO APRENDIDA", flush=True)
            continue
        c, k = el["c"], el["k"]
        r["elegida"] = {"c": c, "k": k, "T_aprendizaje": el["T"], "fa_aprendizaje": el["fa"],
                        "sens_aprendizaje": el["sens"]}
        ts = datos[V][0]
        sal = salidas[(V, c, k)]
        dev = dias[(V, c, k)]
        r.update(resumen(dev))
        T, p = nulo([(V, ts, sal, VENTANA[0], VENTANA[1], dev)], et, rng)
        r["p_D"] = p
        a_, b_ = r["sens"] >= SENS_MIN_R, r["fa"] <= FA_MAX_R
        r["rotulo"] = "REPRODUCE" if (p <= P_MAX and a_ and b_) else ("PARCIAL" if p <= P_MAX else "NO REPRODUCE")
        pos = {t: i for i, t in enumerate(ts)}
        acierto = tot = 0
        for (v, t), (e, nace) in et.items():
            if v != V or not nace or t not in pos or not (VENTANA[0] <= t.strftime("%Y-%m-%d") <= VENTANA[1]):
                continue
            i = pos[t]
            tot += 1
            acierto += any(sal[j][0] for j in range(max(0, i - 1), min(len(ts), i + 2)))
        r["nacimientos_volcat"] = tot
        r["nacimientos_con_espejo_pm1"] = acierto
        r["por_dia"] = {d: {"sens": x[0], "fa": x[1], "P": x[2], "N": x[3]} for d, x in sorted(dev.items())}
        resultado["prueba"][V] = r
        print(V, {q: r[q] for q in ("elegida", "dias", "sens", "fa", "T", "p_D", "rotulo",
                                     "nacimientos_volcat", "nacimientos_con_espejo_pm1")}, flush=True)
        for t, (pp, n) in zip(ts, sal):
            if VENTANA[0] <= t.strftime("%Y-%m-%d") <= VENTANA[1]:
                e = et.get((V, t), ("sin_png", False))
                filas_cuadro.append({"volcan": V, "cuadro": t.strftime("%Y-%m-%d_%H-%M"), "c": c, "k": k,
                                     "espejo_P": int(pp), "espejo_nace": int(n), "volcat": e[0],
                                     "volcat_nace": int(e[1])})
    if filas_cuadro:
        with open(RES / "s32b_por_cuadro.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(filas_cuadro[0].keys()))
            w.writeheader()
            w.writerows(filas_cuadro)
    json.dump(resultado, open(RES / "s32b_resultado.json", "w", encoding="utf-8"), indent=1, default=str)
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "comprobar":
        ok = sintetica()
        print("sintética", "OK" if ok else "FALLA")
        cobertura(etiquetas_volcat())
    elif cmd == "medir":
        sys.exit(medir())
    else:
        print(__doc__)
