"""V1, A3 (ID 401). Solo lectura del fondo congelado (disparos_s30a.npz) y del CSV de clases de la medida.
(a) Repite p_dia con la referencia SOLO fondo (sin los 3 dias observados) para 2025, 2024 y, lo que el script del
    auditor no hizo, para "2026 sin VOLCAT" (los dias de 21-09 a 24-11-2026 sin ningun cuadro P).
(b) Tasa de fondo: fraccion de cuadros evaluados "alcanzados" a las horas P (16:50 a 21:00 UTC) en cada fondo, para
    ver contra que se compara el R observado.
No usa ningun cuadro GOES posterior al 24-11: los R observados (e_obs, a_obs) se copian de
s30a_enmienda/resultados/s30a_confirmacion.json (por_dia)."""
import csv, json, os, sys
import numpy as np
OV = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(OV, "s30a_enmienda", "scripts"))
import s30a_nulo as N

z = np.load(r"D:\goes_notas\s30\s30a\disparos_s30a.npz")
conf = json.load(open(os.path.join(OV, "s30a_enmienda", "resultados", "s30a_confirmacion.json"), encoding="utf-8"))
rows = list(csv.DictReader(open(r"D:\goes_notas\s30\confirmacion\medida\clases_medida.csv")))
dias = ["2026-11-25", "2026-11-26", "2026-11-27"]
P = np.zeros((3, 144), bool)
for r in rows:
    d, h = r["dt"].split(" ")
    if d in dias and r["clase"] == "P":
        hh, mm = map(int, h.split(":")); P[dias.index(d), hh * 6 + mm // 10] = True
print("P por dia", P.sum(1), "horas P (slots) min/max", [(int(np.flatnonzero(p).min()), int(np.flatnonzero(p).max())) for p in P])
CL = z["CL"]
sinP = np.flatnonzero(~(CL == "P").any(1))
print("dias 2026 sin P:", len(sinP), "de", len(CL))
franja = np.zeros(144, bool); franja[101:127] = True     # 16:50 a 21:00 UTC
for nom, k, p in (("S23b", "a", "5.0"), ("S25a", "z", "5.0"), ("S26a", "u", "4.75")):
    pd = conf["reglas"][nom]["por_dia"]
    e_obs = np.array([x["P_evaluados"] for x in pd]); a_obs = np.array([x["P_alcanzados"] for x in pd])
    print(f"\n{nom}: observado e={e_obs.tolist()} a={a_obs.tolist()} R={a_obs.sum()/e_obs.sum():.2f}; "
          f"v1 publicado: " + "; ".join(f"{f}: p={v['p_dia']:.4f} ({v['con_R_mayor_o_igual']} de {v['colocaciones_validas']})"
                                        for f, v in conf["reglas"][nom]["nulos"].items()))
    for fondo, pool in (("25", None), ("24", None), ("26", sinP)):
        E = z[f"E{fondo}_{k}_{p}"]; F = z[f"F{fondo}_{k}_{p}"]
        AL = np.array([N.alcanzado_dia(F[d], E[d]) for d in range(len(E))])
        ef, af = N.tabla_fondo(P, E, AL)
        pool_ = np.arange(len(E)) if pool is None else pool
        pv, R, nv, ng, nt = N.p_dia(e_obs, a_obs, ef, af, pool_)
        ev = E[pool_][:, franja]; al = (E & AL)[pool_][:, franja]
        pordia = [al[i].sum() / ev[i].sum() for i in range(len(pool_)) if ev[i].sum() >= 6]
        print(f"   fondo 20{fondo}{' sin VOLCAT' if pool is not None else ''} SOLO fondo: p={pv:.2e} validas={nv} ge={ng} posibles={nt}"
              f" | alcanzado en la franja 16:50-21:00: {al.sum()}/{ev.sum()} = {al.sum()/max(1,ev.sum()):.3f}; "
              f"dias con 6+ evaluados {len(pordia)}, de ellos con fraccion >= R observado: {int(np.sum(np.array(pordia) >= R))}")
