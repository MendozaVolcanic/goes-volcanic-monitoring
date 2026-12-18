r"""S38: repetición ciega de la cuña de VIIRS (S36f T2) en verano. Implementa criterio_2026-12-08.md.

Por qué así: la prueba es la de S36f T2 sin tocar (cuña ±15° de 3 a 20 km a lo largo del viento GFS contra la cuña a
barlovento, nulo = el viento de otro día). Sólo cambian tres cosas, y por eso este archivo sólo reemplaza
`s36e_medir.preparar` y la anomalía: (1) las ventanas (A = verano 2025-26 sin pluma, B = verano 2026-27, la prueba);
(2) la costumbre de cada celda sale de A, no de la primavera de 2025 (la costumbre de nieve y nubes no se traslada de
estación); (3) el viento GFS se lee de la carpeta de S36a, que usa las mismas ventanas.

Modos (orden del criterio §4):
  reproducir   línea base de código: con ventanas y costumbre de primavera sobre los cubos de S36e tiene que dar
               exacto el bloque t2 de s36e_viirs/resultados/s36f_resultado.json
  armar A      cubo de A (D:\goes_notas\s38\viirs_verano\cubo_<volcan>_A.npz)
  paso0 A|B    días con la cumbre a VZA <= 50° y viento >= 3 m/s (sin radiancias: lee sólo el VZA anotado por el bajador)
  poder        en A: poder por n, nulo calibrado (c), Chillán/Antuco/Longaví A -> resultados/s38_poder.json
  armar B      sólo desde el 01-02-2027 (o el 01-03 si se alargó) y con s38_poder.json commiteado
  medir        medida única de B -> resultados/s38_resultado.json
"""
import json
import math
import os
import subprocess
import sys
import time
import warnings
from collections import defaultdict
from datetime import datetime, timedelta

os.environ.setdefault("S36E_TRABAJO", r"D:\goes_notas\s38\viirs_verano")
import numpy as np  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
warnings.simplefilter("ignore", RuntimeWarning)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "s36e_viirs", "scripts"))
import s36e_comun as C  # noqa: E402
import s36e_medir as M  # noqa: E402
import s36f_medir as F  # noqa: E402

RES = os.path.join(os.path.dirname(AQUI), "resultados")
TRABAJO_S38 = C.TRABAJO
TRABAJO_S36E = r"D:\goes_notas\s36\s36e"
RES_S36F = os.path.join(AQUI, "..", "..", "s36e_viirs", "resultados", "s36f_resultado.json")

# ---------- criterio §2, §4 y §5 ----------
GFS_S36A = r"D:\goes_notas\s36\s36a\gfs"
VERANO = {"A": (datetime(2025, 11, 25), 68), "B": (datetime(2026, 11, 25), 68)}
INVIERNO = {"I25": (datetime(2025, 7, 1), 82), "I26": (datetime(2026, 7, 1), 82)}
GFS_INVIERNO = r"D:\goes_notas\s38\gfs_invierno"
VERANO_LARGO = {"A": (datetime(2025, 11, 25), 96), "B": (datetime(2026, 11, 25), 96)}   # al 28-02, §4.6
NS_PODER = (20, 25, 30, 35, 40, 45, 50)
DELTAS = (0.5, 1.0)
NBOOT, NPERM_POD, NPERM, SEMILLA = 500, 2000, 10000, 0
NNULO = 200
MEDIDA_DESDE = datetime(2027, 2, 1)

# Configuración activa (la cambia `usar`): de dónde salen los cubos, qué ventana da la costumbre, días por ventana.
CONF = {}


def usar(modo):
    if modo == "primavera":       # S36e/S36f, sólo para la línea base de código
        CONF.update(trabajo=TRABAJO_S36E, cubos=lambda v: [f"cubo_{v}.npz"], base="2025",
                    vent={"2025": (datetime(2025, 9, 21), 62), "2026": (datetime(2026, 9, 21), 65)})
        M.GFS = {"2025": r"D:\goes_notas\s31\s31d\gfs", "2026": r"D:\goes_notas\s27\s27a\gfs"}
    elif modo == "invierno":       # S38d: criterio_invierno_2026-12-09.md
        CONF.update(trabajo=TRABAJO_S38, base="I25", vent=INVIERNO,
                    cubos=lambda v: [f"cubo_{v}_{w}.npz" for w in ("I25", "I26")
                                     if os.path.exists(os.path.join(TRABAJO_S38, f"cubo_{v}_{w}.npz"))])
        M.GFS = {"I25": GFS_INVIERNO, "I26": GFS_INVIERNO}
    else:
        largo = os.path.exists(os.path.join(TRABAJO_S38, "ALARGADA_AL_28-02"))
        CONF.update(trabajo=TRABAJO_S38, base="A", vent=VERANO_LARGO if largo else VERANO,
                    cubos=lambda v: [f"cubo_{v}_{w}.npz" for w in ("A", "B")
                                     if os.path.exists(os.path.join(TRABAJO_S38, f"cubo_{v}_{w}.npz"))])
        M.GFS = {"A": GFS_S36A, "B": GFS_S36A}
    M.VENT = CONF["vent"]
    M._GFS.clear()


def cargar(volcan):
    metas, partes = [], defaultdict(list)
    for nombre in CONF["cubos"](volcan):
        z = np.load(os.path.join(CONF["trabajo"], nombre))
        metas += [(p, datetime.fromisoformat(t)) for p, t in z["meta"]]
        for k in z.files:
            if k != "meta":
                partes[k].append(z[k])
    return metas, {k: np.concatenate(v) for k, v in partes.items()}


def en_ventana(t, w):
    t0, nd = CONF["vent"][w]
    return 0 <= (datetime(t.year, t.month, t.day) - t0).days < nd


def anomalia(meta, c, u):
    """A′ (criterio §2): BTD menos la mediana de la celda en las pasadas usables de la ventana base (sin el propio día si
    la pasada es de esa ventana), menos el ajuste lineal por cota en el anillo de 20 a 40 km. Es `s36e_medir.anomalia`
    con la ventana base en vez de "año 2025"; con la ventana base = primavera 2025 da lo mismo (línea base de código)."""
    btd = (c["bt15"] - c["bt16"]).astype(np.float64)
    btd[c["bt15"] < M.BT_NUBE_ALTA] = np.nan
    dia = np.array([t.date() for _, t in meta])
    de_base = np.array([en_ventana(t, CONF["base"]) for _, t in meta], bool)
    base = u & de_base
    A = np.full(btd.shape, np.nan)
    cost_all = np.nanmedian(np.where(base[:, None, None], btd, np.nan), axis=0)
    n_all = np.isfinite(btd[base]).sum(0)
    cost_all[n_all < M.MIN_COSTUMBRE] = np.nan
    for i in range(len(meta)):
        if de_base[i]:
            m = base & (dia != dia[i])
            cst = np.nanmedian(btd[m], axis=0)
            cst[np.isfinite(btd[m]).sum(0) < M.MIN_COSTUMBRE] = np.nan
        else:
            cst = cost_all
        A[i] = btd[i] - cst
    _, info = M.utiles(meta, c)
    ani = (M.GR >= M.ANI_IN) & (M.GR <= M.ANI_OUT)
    reg_ok = np.zeros(len(meta), bool)
    for i in range(len(meta)):
        m = ani & np.isfinite(A[i]) & np.isfinite(c["h"][i]) & ~info["nube"][i]
        if m.sum() < M.MIN_ANILLO_REG:
            continue
        X = np.c_[np.ones(m.sum()), c["h"][i][m] / 1000.0]
        coef, *_ = np.linalg.lstsq(X, A[i][m], rcond=None)
        A[i] = A[i] - (coef[0] + coef[1] * c["h"][i] / 1000.0)
        reg_ok[i] = True
    return A, reg_ok


def preparar(volcan, w):
    """Reemplaza `s36e_medir.preparar` (lo llama `s36f_medir.matriz_t2`): días de la ventana w, pasadas usables."""
    meta, c = cargar(volcan)
    u, info = M.utiles(meta, c)
    A, reg_ok = anomalia(meta, c, u)
    t0, nd = CONF["vent"][w]
    dias = [t0 + timedelta(days=k) for k in range(nd)]
    idx = defaultdict(list)
    for i, (_, t) in enumerate(meta):
        if u[i] and reg_ok[i] and en_ventana(t, w):
            idx[(datetime(t.year, t.month, t.day) - t0).days].append(i)
    geo = {i: M.geometria_pasada(c, i) for v in idx.values() for i in v}
    return meta, c, A, dias, idx, geo, info


M.preparar = preparar


def prueba_t2(volcan, w, rng, excluir=()):
    Mx, _, dias = F.matriz_t2(volcan, w, np.random.default_rng(SEMILLA + 1))
    for d in range(len(dias)):
        if f"{dias[d]:%Y-%m-%d}" in excluir:
            Mx[d, :] = np.nan
    filas = np.flatnonzero(np.isfinite(Mx).any(1))
    T, p, Ts = M.prueba(Mx, NPERM, rng, filas)
    diag = np.diag(Mx)
    return {"dias": int(np.isfinite(diag).sum()), "T": float(T), "p": p, "efecto": float(T - np.nanmean(Ts)),
            "sd_nulo": float(np.std(Ts)), "D_dia_media": float(np.nanmean(diag)), "D_dia_sd": float(np.nanstd(diag))}


# ---------- línea base de código (§4.2) ----------
def reproducir():
    usar("primavera")
    ref = json.load(open(RES_S36F, encoding="utf-8"))["t2"]
    rng = np.random.default_rng(SEMILLA)
    out, ok = {}, True
    for v, a in (("chillan", "2026"), ("chillan", "2025"), ("antuco", "2026"), ("longavi", "2026")):
        r = prueba_t2(v, a, rng, excluir=M.FUERA_2026)
        k = f"{v}_{a}"
        igual = (r["dias"] == ref[k]["dias"] and r["T"] == ref[k]["T"] and r["p"] == ref[k]["p"]
                 and r["efecto"] == ref[k]["efecto"])
        ok &= igual
        out[k] = {"nuevo": {x: r[x] for x in ("dias", "T", "p", "efecto")}, "s36f": ref[k], "igual": igual}
        print(k, out[k], flush=True)
    out["reproduce_exacto"] = bool(ok)
    with open(os.path.join(RES, "s38_reproducir.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("REPRODUCE" if ok else "NO REPRODUCE: no se sigue (criterio §4.2)")


# ---------- cubo ----------
def armar(w, camaras=False):
    """camaras=True: decisión de Nicolás del 08-12 (criterio_camaras_2026-12-08.md) de abrir B para compararlo con las
    cámaras del OVDAS; exige el umbral de A commiteado en vez de esperar al 01-02-2027."""
    usar("invierno" if w.startswith("I") else "verano")
    if w == "I26":                 # S38d §4.4: el cubo de la prueba sólo con el poder de I25 commiteado
        requeridos = ["s38d_poder.json"]
    if w == "B":
        requeridos = ["s38_poder.json"] + (["s38_umbral.json"] if camaras else [])
        if not camaras:
            assert datetime.utcnow() >= MEDIDA_DESDE, "criterio §4.4: el cubo de B no se arma antes de la medida única"
    if w in ("B", "I26"):
        for r in requeridos:
            assert os.path.exists(os.path.join(RES, r)), f"falta {r}"
            sucio = subprocess.run(["git", "status", "--porcelain", os.path.join(RES, r)],
                                   capture_output=True, text=True, cwd=AQUI).stdout.strip()
            assert not sucio, f"{r} tiene cambios sin commitear"
            nuevo = subprocess.run(["git", "log", "--oneline", "-1", "--", os.path.join(RES, r)],
                                   capture_output=True, text=True, cwd=AQUI).stdout.strip()
            assert nuevo, f"{r} no está commiteado"
    archivos = sorted(f for f in os.listdir(C.CROP) if f.endswith("_dia.npz"))
    sel = []
    for f in archivos:
        _, d, hm, _ = f.split("_")
        if en_ventana(datetime.strptime(d + hm, "%Y%m%d%H%M"), w):
            sel.append(f)
    print(f"{len(sel)} archivos de día en {w}", flush=True)
    for volcan in C.VOLCANES:
        meta, campos = [], defaultdict(list)
        for f in sel:
            z = np.load(os.path.join(C.CROP, f))
            if f"{volcan}_bt15" not in z.files:
                continue
            t = datetime.strptime(str(z["t"])[:19], "%Y-%m-%dT%H:%M:%S")
            meta.append((str(z["plat"]), t.isoformat()))
            for k, _ in C.CAMPOS_GRILLA:
                campos[k].append(C.decodificar(k, z[f"{volcan}_{k}"]))
        arr = {k: np.stack(v) for k, v in campos.items()}
        np.savez_compressed(os.path.join(TRABAJO_S38, f"cubo_{volcan}_{w}.npz"), meta=np.array(meta), **arr)
        print(volcan, w, len(meta), "pasadas grilladas", flush=True)


# ---------- paso 0, sin radiancias (§4.6) ----------
def paso0(w):
    """Días con al menos una pasada con la cumbre de Chillán a VZA <= 50° (el VZA que anota el bajador) y V >= 3 m/s a
    su hora, y su rumbo medio. Antuco y Longaví con la misma geometría de pasada (están a 60 y 75 km)."""
    usar("verano")
    t0, nd = CONF["vent"][w]
    horas = defaultdict(list)
    for f in sorted(os.listdir(C.CROP)):
        if not f.endswith("_dia.npz"):
            continue
        _, d, hm, _ = f.split("_")
        t = datetime.strptime(d + hm, "%Y%m%d%H%M")
        if not en_ventana(t, w):
            continue
        z = np.load(os.path.join(C.CROP, f))
        if "vza_crater" in z.files and float(z["vza_crater"]) <= M.VZA_MAX:
            horas[(datetime(t.year, t.month, t.day) - t0).days].append(t.hour + t.minute / 60.0)
    out = {}
    for volcan in C.VOLCANES:
        n_ok, fuera_se, cuad = 0, 0, defaultdict(int)
        for d, hs in horas.items():
            us, vs = [], []
            for hd in hs:
                th, V = M.viento(w, t0 + timedelta(days=d), hd, volcan)
                if np.isfinite(th) and V >= M.V_MIN:
                    us.append(V * math.sin(math.radians(th)))
                    vs.append(V * math.cos(math.radians(th)))
            if not us:
                continue
            n_ok += 1
            th_m = math.degrees(math.atan2(np.mean(us), np.mean(vs))) % 360
            fuera_se += not (90.0 <= th_m <= 180.0)
            cuad[["N", "E", "S", "O"][int(((th_m + 45) % 360) // 90)]] += 1
        out[volcan] = {"dias_con_pasada_vza50": len(horas), "dias_con_viento": n_ok, "fuera_del_SE": fuera_se,
                       "por_cuadrante": dict(cuad)}
        print(volcan, w, out[volcan], flush=True)
    ch = out["chillan"]
    out["chillan_llega"] = bool(ch["dias_con_viento"] >= 25 and ch["fuera_del_SE"] >= 8)
    out["ventana"] = {"inicio": f"{t0:%Y-%m-%d}", "dias": nd}
    out["calculado"] = f"{datetime.utcnow():%Y-%m-%dT%H:%MZ}"
    with open(os.path.join(RES, f"s38_paso0_{w}.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


# ---------- poder y línea base en A (§5, §6) ----------
def poder():
    usar("verano")
    Mx, Fm, dias = F.matriz_t2("chillan", "A", np.random.default_rng(SEMILLA + 1))
    filas = np.flatnonzero(np.isfinite(Mx).any(1))
    n_A = int(np.isfinite(np.diag(Mx)).sum())
    out = {"n_A": n_A, "filas_con_dato": int(len(filas)), "F_diag_medio": float(np.nanmean(np.diag(Fm))),
           "poder": {}}
    rng = np.random.default_rng(SEMILLA)
    for n in sorted(set(NS_PODER) | {n_A}):
        for dl in DELTAS:
            Md = Mx - dl * np.nan_to_num(Fm)
            Md[~np.isfinite(Mx)] = np.nan
            hits = 0
            for b in range(NBOOT):
                fb = rng.choice(filas, size=n, replace=True)
                _, pb, _ = M.prueba(Md[np.ix_(fb, fb)], NPERM_POD, rng, np.arange(n))
                hits += pb <= 0.05
            out["poder"][f"n{n}_d{dl}"] = hits / NBOOT
        print(n, {k: v for k, v in out["poder"].items() if k.startswith(f"n{n}_")}, flush=True)
    ps = []
    for k in range(NNULO):
        fb = rng.choice(filas, size=n_A, replace=True)
        pi = rng.permutation(n_A)
        _, pr, _ = M.prueba(Mx[np.ix_(fb, fb[pi])], NPERM_POD, rng, np.arange(n_A))
        ps.append(pr)
    out["lb_c_nulo_frac_p05"] = float(np.mean(np.array(ps) <= 0.05))
    out["control_A"] = {v: prueba_t2(v, "A", np.random.default_rng(SEMILLA)) for v in C.VOLCANES}
    out["p_A"] = out["control_A"]["chillan"]["p"]
    out["instrumento_vivo"] = bool(out["poder"][f"n{n_A}_d1.0"] >= 0.8)
    out["linea_base_c_ok"] = bool(out["lb_c_nulo_frac_p05"] <= 0.09)
    out["p_A_dispara"] = bool(out["p_A"] <= 0.05)
    out["calculado"] = f"{datetime.utcnow():%Y-%m-%dT%H:%MZ}"
    print({k: v for k, v in out.items() if k != "poder"}, flush=True)
    with open(os.path.join(RES, "s38_poder.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


# ---------- medida única (§7) ----------
def medir():
    assert datetime.utcnow() >= MEDIDA_DESDE, "criterio §4.5: medida única desde el 01-02-2027"
    usar("verano")
    pod = json.load(open(os.path.join(RES, "s38_poder.json"), encoding="utf-8"))
    if not (pod["instrumento_vivo"] and pod["linea_base_c_ok"]):
        raise SystemExit("criterio §5/§6: instrumento no vivo o nulo descalibrado en A; B no se mide sin enmienda")
    # n_B antes de T (§5): días evaluables de Chillán B
    Mx, _, _ = F.matriz_t2("chillan", "B", np.random.default_rng(SEMILLA + 1))
    n_B = int(np.isfinite(np.diag(Mx)).sum())
    usables = [n for n in sorted(set(NS_PODER) | {pod["n_A"]}) if n <= n_B]
    out = {"n_B": n_B}
    if not usables:
        out["rotulo"] = "NO DECIDIBLE (pocos días: n_B < 20)"
    else:
        pw = pod["poder"][f"n{usables[-1]}_d0.5"]
        out["poder_que_decide"] = {"n": usables[-1], "poder_0.5": pw}
        r = {v: prueba_t2(v, "B", np.random.default_rng(SEMILLA)) for v in C.VOLCANES}
        out["B"] = r
        pB, pA = r["chillan"]["p"], pod["p_A"]
        pAnt, pLon = r["antuco"]["p"], r["longavi"]["p"]
        if pB <= 0.05 and min(pA, pAnt, pLon) > 0.10:
            rot = "CONFIRMA"
        elif pB <= 0.05 and min(pA, pAnt, pLon) <= 0.05:
            rot = "NO SEPARA (meteorología)"
        elif pB > 0.20 and pw >= 0.8:
            rot = "NO SE REPITE"
        elif pB > 0.05 and pw < 0.5:
            rot = "SIN PODER"
        else:
            rot = "NO DECIDIBLE"
        out["rotulo"] = rot
        p36f = json.load(open(RES_S36F, encoding="utf-8"))["t2"]["chillan_2026"]["p"]
        chi = -2 * (math.log(p36f) + math.log(pB))
        out["fisher_s36f_B"] = {"p_s36f": p36f, "chi2_4gl": chi, "p": math.exp(-chi / 2) * (1 + chi / 2)}
    out["calculado"] = f"{datetime.utcnow():%Y-%m-%dT%H:%MZ}"
    print(out, flush=True)
    with open(os.path.join(RES, "s38_resultado.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    os.makedirs(RES, exist_ok=True)
    t0 = time.time()
    modo = sys.argv[1]
    if modo == "reproducir":
        reproducir()
    elif modo == "armar":
        armar(sys.argv[2])
    elif modo == "paso0":
        paso0(sys.argv[2])
    elif modo == "poder":
        poder()
    elif modo == "medir":
        medir()
    else:
        raise SystemExit(__doc__)
    print(f"{time.time() - t0:.0f} s")
