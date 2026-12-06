r"""S36c: simulación de la pluma de Chillán (criterio.md §2 con enmiendas 1 y 2). Corre sólo con la línea base en verde.

Para cada estación (primavera con nieve, verano con roca), sitio (cumbre a 3,2 km y corona de 4 a 12 km a sotavento
de S35e), perfil GFS de las 18 UTC, altura de la pluma (1 y 2 km sobre el cráter), juego de partículas y carga:
radiancias de banda despejadas y con la capa cubriendo todo el píxel; después la mezcla con f.

La temperatura de piel de cada perfil se ajusta para que la BT de C14 despejada simulada iguale la mediana observada
de C14 despejado a las 17-19 UTC en ese sitio y estación (resultados/s36c_ruido.json, "blancos_superficie").

Uso: python -I s36c_simular.py   -> D:\goes_notas\s36\s36c\sim.npz y resultados/s36c_simulacion.json
"""
import glob
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import brentq

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import s36c_rt as S  # noqa: E402
import s36c_base_roja as BR  # noqa: E402
import s36c_optica_tabla as OT  # noqa: E402
import rt  # noqa: E402

RES = os.path.join(os.path.dirname(AQUI), "resultados")
GFS = r"D:\goes_notas\s36\s36c\gfs"
SIM = r"D:\goes_notas\s36\s36c\sim.npz"
CRATER_Z = 3200.0
ALTURAS = (1000.0, 2000.0)
MASAS = (0.05, 0.1, 0.2, 0.5, 1.0)
FS = (0.1, 0.2, 0.3, 0.5, 1.0)
NODO = (4, 4)                                    # -36,75 / -71,50, el nodo de h23_forma_rt.py
EMIS = {"nieve": {11: 0.99, 13: 0.99, 14: 0.99, 15: 0.99},          # supuesto declarado (criterio §2)
        "roca": {11: 0.90, 13: 0.95, 14: 0.96, 15: 0.96}}
ESTACION = {"primavera": ("nieve", "primavera_2025", lambda m: m in (10, 11)),
            "verano": ("roca", "verano_2026", lambda m: m in (1, 2))}
PARES = ("C14-C15", "C13-C15", "C11-C14", "TRI")


def pares(bt):
    return {"C14-C15": bt[14] - bt[15], "C13-C15": bt[13] - bt[15], "C11-C14": bt[11] - bt[14],
            "TRI": (bt[11] - bt[14]) + (bt[15] - bt[14])}


def perfiles(cond):
    out = []
    for f in sorted(glob.glob(os.path.join(GFS, "gfs_*.npz"))):
        g = np.load(f)
        mes = int(os.path.basename(f)[8:10])
        if not cond(mes):
            continue
        i, j = NODO
        out.append({"p": g["p"], "T": g["T"][:, i, j], "q": g["q"][:, i, j], "o3": g["o3"][:, i, j],
                    "psfc": float(g["psfc"][i, j]), "zsfc": float(g["zsfc"][i, j]), "nombre": os.path.basename(f)})
    return out


def juegos_carga(mu_s):
    """filas de la capa (independientes del perfil) por juego, carga y banda."""
    import s36c_optica as O  # noqa: F401
    out = {}
    for esp, re_, sg in OT.JUEGOS:
        clave = f"{esp}_re{re_:g}_sg{sg:.3f}"
        nus, filas = {}, {m: {} for m in MASAS}
        for b in S.BANDAS:
            op = dict(np.load(OT.nombre(esp, re_, sg, b)))
            pl = S.Pluma(op, mu_s)
            nus[b] = op["nus"]
            for m in MASAS:
                filas[m][b] = pl.filas(m)
        kx = dict(np.load(OT.nombre(esp, re_, sg, 14)))
        out[clave] = {"nus": nus, "filas": filas, "kext14_media": float(kx["kext"].mean()),
                      "w14_media": float(kx["w"].mean()), "g14_media": float(kx["g"].mean())}
        print("optica", clave, round(out[clave]["kext14_media"], 3), flush=True)
    return out


def ajustar_ts(E, eps, co14, objetivo):
    f = lambda ts: S.bt(E.despejado(eps, ts)[14], co14) - objetivo      # noqa: E731
    return brentq(f, 200.0, 345.0, xtol=0.01)


def main():
    t0 = time.time()
    co = BR.coefs()
    ruido = json.load(open(os.path.join(RES, "s36c_ruido.json"), encoding="utf-8"))
    geo = ruido["geometria"]
    SITIOS = {"cumbre": CRATER_Z, "corona": geo["cota_corona_mediana_m"]}
    mu_s = float(np.cos(np.radians(rt.cenit_satelital(-36.86, -71.38, sat_lon=-75.2))))
    G = S.Gases()
    J = juegos_carga(mu_s)
    filas_out, resumen = [], {"mu_s": mu_s, "sitios_cota_m": SITIOS, "juegos": {k: {kk: v[kk] for kk in ("kext14_media", "w14_media", "g14_media")} for k, v in J.items()}}
    so2_k = {}
    for est, (sup, clave_ruido, cond) in ESTACION.items():
        pr = perfiles(cond)
        resumen[f"perfiles_{est}"] = [p["nombre"] for p in pr]
        print(est, len(pr), "perfiles", flush=True)
        for sitio, z_pix in SITIOS.items():
            bl = ruido[clave_ruido]["blancos_superficie"][sitio]
            for h in ALTURAS:
                for ip, p in enumerate(pr):
                    E = S.Escena(G, p, z_pix, CRATER_Z + h, mu_s)
                    for ets, obj in (("mediana", bl["BT14_mediana"]), ("p10", bl["BT14_p10"]), ("p90", bl["BT14_p90"])):
                        for eem, dem in (("base", 0.0), ("menos", -0.02), ("mas", 0.02)):
                            if ets != "mediana" and eem != "base":
                                continue
                            eps = {b: min(1.0, v + dem) for b, v in EMIS[sup].items()}
                            ts = ajustar_ts(E, eps, co[14], obj)
                            Lc = E.despejado(eps, ts)
                            btc = {b: S.bt(Lc[b], co[b]) for b in S.BANDAS}
                            base = dict(est=est, sitio=sitio, h=h, perfil=ip, ts_var=ets, emis_var=eem, Ts=ts,
                                        Tc=E.Tc, Tsfc_aire=E.Tair_sfc, pc=E.pc, psfc=E.psfc,
                                        **{f"BTclr{b}": btc[b] for b in S.BANDAS})
                            casos = []
                            for jn, jj in J.items():
                                if (ets != "mediana" or eem != "base") and jn not in ("ceniza_re3_sg1.500", "ceniza_re3_sg2.096"):
                                    continue
                                for m in MASAS:
                                    casos.append((jn, m, E.con_capa(eps, ts, jj["filas"][m], jj["nus"])))
                            if ets == "mediana" and eem == "base":
                                kk = (est, h)
                                if kk not in so2_k:
                                    so2_k[kk] = (E.pc, E.Tc)
                                for m in MASAS:
                                    du = S.so2_dobson(m)
                                    pc, tcc = so2_k[kk]
                                    if ("k", kk) not in so2_k:
                                        so2_k[("k", kk)] = S.k_so2(G.nu, pc, tcc)
                                    casos.append(("so2", m, E.con_gas(eps, ts, du * S.DU * so2_k[("k", kk)])))
                            for jn, m, Lp in casos:
                                for f in FS:
                                    bt = {b: S.bt(f * Lp[b] + (1 - f) * Lc[b], co[b]) for b in S.BANDAS}
                                    d = {k: pares(bt)[k] - pares(btc)[k] for k in PARES}
                                    filas_out.append({**base, "juego": jn, "masa": m, "f": f, **{f"d_{k}": v for k, v in d.items()}})
                    print(est, sitio, h, ip, f"{time.time() - t0:.0f}s", flush=True)
    resumen["so2_estado_capa"] = {f"{k[0]}_{k[1]:g}": {"p_hPa": v[0], "T_K": v[1]} for k, v in so2_k.items() if k[0] != "k"}
    resumen["recortes_T_lut"] = getattr(G, "recortes", 0)
    cols = sorted({k for r in filas_out for k in r})
    np.savez_compressed(SIM, **{c: np.array([r.get(c) for r in filas_out]) for c in cols})
    json.dump(resumen, open(os.path.join(RES, "s36c_simulacion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("FIN", len(filas_out), "filas", f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
