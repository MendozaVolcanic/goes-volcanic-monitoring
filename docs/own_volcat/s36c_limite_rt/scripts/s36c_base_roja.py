r"""S36c: línea base roja (criterio.md §5 con la enmienda 1). Tiene que pasar antes de simular Chillán.

R1  óptica contra Pavolonis 2010 Tabla 2 (SEVIRI MSG-2, enmienda 1), con mutación (agua en lugar de andesita).
R2  gases: la escena despejada de s36c_rt reproduce rt.Modelo.radiancia de H3 en C14 y C15 a 0,01 K.
R3  capa con dispersión: (a) ω = 0 da la emisión de Beer; (b) ω = 1 conserva energía; (c) β observado desde radiancias
    simuladas queda a 10 % del β teórico (Pavolonis 2010 ec. 5, Parol et al. 1991).

Uso: python -I s36c_base_roja.py r1|r2|r3   -> resultados/s36c_base_roja_<r>.json
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
RES = os.path.join(os.path.dirname(AQUI), "resultados")
SEV = r"D:\goes_notas\s36\s36c\rt_insumos\seviri"
OBJ = {"ceniza": (2.0, {"b12_11": 0.564, "b85_11": 0.705}), "agua": (10.0, {"b12_11": 1.21, "b85_11": 0.981})}
TOL = 0.05


def srf_sev(ch, n=30):
    a = np.loadtxt(os.path.join(SEV, f"seviri_msg2_ch{ch}.txt"), skiprows=4)
    a = a[np.argsort(a[:, 0])]
    nus = np.linspace(a[:, 0].min(), a[:, 0].max(), n)
    s = np.interp(nus, a[:, 0], a[:, 1])
    return nus, s / s.sum()


def betas(especie_indice, r_eff, sg):
    import s36c_optica as O
    f = {}
    for ch in ("07", "09", "10"):
        nus, s = srf_sev(ch)
        op = O.optica(especie_indice, r_eff, sg, nus, fase=False)
        f[ch] = ((1 - op["w"] * op["g"]) * op["kext"] * s).sum()
    return {"b12_11": f["10"] / f["09"], "b85_11": f["07"] / f["09"]}


def r1():
    out = {"prueba": "R1 (enmienda 1): beta de Pavolonis 2010 Tabla 2 con SRF SEVIRI MSG-2", "tolerancia": TOL, "casos": {}}
    ok_decide = True
    for esp, (re_, obj) in OBJ.items():
        for sg in (1.5, 2.0):
            b = betas(esp, re_, sg)
            dif = {k: b[k] - obj[k] for k in obj}
            pasa = all(abs(v) <= TOL for v in dif.values())
            out["casos"][f"{esp}_{re_:g}um_sg{sg}"] = {"beta": b, "objetivo": obj, "diferencia": dif, "pasa": pasa,
                                                      "decide": sg == 1.5}
            if sg == 1.5:
                ok_decide &= pasa
            print(esp, re_, sg, {k: round(v, 3) for k, v in b.items()}, "pasa" if pasa else "FALLA", flush=True)
    # mutación: índice del agua puesto en el lugar de la andesita (radio de la ceniza) tiene que fallar
    bm = betas("agua", 2.0, 1.5)
    dm = {k: bm[k] - OBJ["ceniza"][1][k] for k in bm}
    mut_falla = any(abs(v) > TOL for v in dm.values())
    out["mutacion_agua_por_andesita"] = {"beta": bm, "diferencia": dm, "falla_como_debe": mut_falla}
    out["rotulo"] = "PASA" if (ok_decide and mut_falla) else "FALLA"
    print("R1", out["rotulo"], "mutacion falla:", mut_falla, flush=True)
    json.dump(out, open(os.path.join(RES, "s36c_base_roja_r1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


SG_REF = float(np.exp(0.74))     # enmienda 2: ATBD VolAsh 2012 p. 51, ancho 0,74 de Wen y Rose 1994 en unidades de ln


def r1v3():
    """Enmienda 2: ceniza con el ancho de la referencia (sg = e^0,74) decide; 1,35 (lectura literal) y 2,0 informan."""
    obj = OBJ["ceniza"][1]
    out = {"prueba": "R1 version 3 (enmienda 2): ceniza 2 um, SEVIRI MSG-2, sg de la referencia", "tolerancia": TOL,
           "sg_referencia": SG_REF, "casos": {}}
    for sg in (SG_REF, float(np.exp(abs(np.log(0.74)))), 2.0):
        b = betas("ceniza", 2.0, sg)
        dif = {k: b[k] - obj[k] for k in obj}
        pasa = all(abs(v) <= TOL for v in dif.values())
        out["casos"][f"sg{sg:.3f}"] = {"beta": b, "objetivo": obj, "diferencia": dif, "pasa": pasa, "decide": sg == SG_REF}
        print(f"sg {sg:.3f}", {k: round(v, 3) for k, v in b.items()}, "pasa" if pasa else "FALLA", flush=True)
    out["rotulo"] = "PASA" if out["casos"][f"sg{SG_REF:.3f}"]["pasa"] else "FALLA"
    print("R1v3", out["rotulo"], flush=True)
    json.dump(out, open(os.path.join(RES, "s36c_base_roja_r1v3.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def perfil_prueba():
    import glob
    f = sorted(glob.glob(r"D:\goes_cache\h13\gfs\gfs_20261023*.npz"))[0]
    g = np.load(f)
    i, j = 4, 4                      # nodo -36,75 / -71,50 (el de h23_forma_rt.py)
    return {"p": g["p"], "T": g["T"][:, i, j], "q": g["q"][:, i, j], "o3": g["o3"][:, i, j],
            "tskin": float(g["tskin"][i, j]), "psfc": float(g["psfc"][i, j]) / 100.0 if g["psfc"][i, j] > 2000 else float(g["psfc"][i, j]),
            "zsfc": float(g["zsfc"][i, j]), "archivo": os.path.basename(f)}


def r2():
    import s36c_rt as S
    import rt
    G = S.Gases()
    H3 = rt.Modelo()
    pr = perfil_prueba()
    mu_s = float(np.cos(np.radians(rt.cenit_satelital(-36.86, -71.38))))
    co = coefs()
    out = {"prueba": "R2: escena despejada de s36c_rt contra rt.Modelo.radiancia (H3)", "perfil": pr["archivo"], "casos": []}
    peor = 0.0
    for z_pix in (2500.0, 3200.0):
        E = S.Escena(G, pr, z_pix, z_pix + 1000.0, mu_s)
        for eps in (0.97, 0.99):
            e = {b: eps for b in S.BANDAS}
            mio = E.despejado(e, pr["tskin"])
            ref = H3.radiancia(pr["p"], pr["T"], pr["q"], pr["o3"], E.psfc, pr["tskin"], 1 / mu_s,
                               emis={10: eps, 11: eps, 14: eps, 15: eps})
            d = {b: S.bt(mio[b], co[b]) - S.bt(ref[b], co[b]) for b in (11, 14, 15)}
            peor = max(peor, max(abs(d[14]), abs(d[15])))
            out["casos"].append({"z_pix": z_pix, "eps": eps, "dBT_K": d,
                                 "BT13_mio": S.bt(mio[13], co[13]), "BT14_mio": S.bt(mio[14], co[14])})
            print(z_pix, eps, {b: round(v, 4) for b, v in d.items()}, flush=True)
    out["peor_C14_C15_K"] = peor
    out["rotulo"] = "PASA" if peor <= 0.01 else "FALLA"
    out["recortes_T"] = getattr(G, "recortes", 0)
    print("R2", out["rotulo"], peor, flush=True)
    json.dump(out, open(os.path.join(RES, "s36c_base_roja_r2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def coefs():
    """Coeficientes de Planck de cada banda, del L1b de GOES-19 bajado para las muestras."""
    import glob
    co = {}
    f = sorted(glob.glob(r"D:\goes_notas\s36\s36c\p2025\l1b\*.npz"))[0]
    with np.load(f) as z:
        co[11], co[13] = z["co11"], z["co13"]
    f = sorted(glob.glob(r"D:\goes_notas\s22\s22d_2025\l1b\*.npz"))[0]
    with np.load(f) as z:
        co[14], co[15] = z["co14"], z["co15"]
    return co


def r3():
    import s36c_optica as O
    import s36c_rt as S
    mu_s = 0.75
    mu, wq = S.angulos(mu_s)
    out = {"prueba": "R3: capa con dispersión", "mu_s": mu_s}
    # (a) sin dispersión
    op = O.optica("ceniza", 3.0, 1.5, np.array([900.0]), fase=True)
    pp, pm = S.fase_azimut(O.COSTH, op["P"][0], mu)
    err_a = 0.0
    for tau in (0.01, 0.1, 1.0):
        R, T = S.capa(tau, 0.0, pp, pm, mu, wq)
        E = 1 - T[-1].sum() - R[-1].sum()
        err_a = max(err_a, abs(E - (1 - np.exp(-tau / mu_s))))
    out["a_omega0_err_emisividad"] = err_a
    # (b) conservativa
    pl = S.Pluma({**op, "w": np.array([1.0])}, mu_s)
    err_b = 0.0
    for tau in (0.01, 0.5, 2.0):
        R, T = S.capa(tau, 1.0, pl.Pp[0], pl.Pm[0], mu, wq)
        err_b = max(err_b, float(np.abs(1 - (R + T).sum(1)).max()))
    out["b_omega1_err_energia"] = err_b
    # (c) β observado contra teórico en C14/C15 de ABI, sin atmósfera, superficie negra 290 K, capa a 250 K
    import lbl
    filas = {}
    for b, nu in ((14, 893.0), (15, 813.0)):
        o = O.optica("ceniza", 3.0, 1.5, np.array([nu]), fase=True)
        filas[b] = (o, S.Pluma(o, mu_s))
    casos = []
    for tau14 in (0.5, 1.0, 2.0):
        masa = tau14 / filas[14][0]["kext"][0]
        eps = {}
        for b, (o, pl) in filas.items():
            Ts_, Rs_, Es_ = pl.filas(masa)
            nu = o["nus"][0]
            Bs, Bc = lbl.planck(np.array([nu]), np.array(290.0))[0], lbl.planck(np.array([nu]), np.array(250.0))[0]
            L = Ts_[0].sum() * Bs + Es_[0] * Bc          # arriba: superficie negra isotrópica; sin cielo
            eps[b] = (L - Bs) / (Bc - Bs)
        bobs = np.log(1 - eps[15]) / np.log(1 - eps[14])
        bteo = ((1 - filas[15][0]["w"] * filas[15][0]["g"]) * filas[15][0]["kext"] /
                ((1 - filas[14][0]["w"] * filas[14][0]["g"]) * filas[14][0]["kext"]))[0]
        casos.append({"tau14": tau14, "beta_obs": float(bobs), "beta_teo": float(bteo), "rel": float(bobs / bteo - 1)})
    out["c_beta"] = casos
    ok = err_a < 1e-3 and err_b < 1e-6 and all(abs(c["rel"]) <= 0.10 for c in casos)
    out["rotulo"] = "PASA" if ok else "FALLA"
    print(json.dumps(out, indent=1), flush=True)
    json.dump(out, open(os.path.join(RES, "s36c_base_roja_r3.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    {"r1": r1, "r1v3": r1v3, "r2": r2, "r3": r3}[sys.argv[1]]()
