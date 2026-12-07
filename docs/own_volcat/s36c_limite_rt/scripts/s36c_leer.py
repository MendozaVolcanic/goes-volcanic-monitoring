r"""S36c: lectura de la simulación contra el ruido medido (criterio.md §3 y §4, enmienda 2).

Señal de cada caso = mediana sobre perfiles GFS del cambio de la diferencia de bandas (con pluma menos despejado), con
la temperatura de piel en la mediana observada y la emisividad base. Ruido:
- primavera: σ1 de C14 − C15 de S35e (Chillán 2025); los otros pares, ese σ1 por la razón σ(par)/σ(C14 − C15) de la
  muestra de primavera, salvo que la muestra difiera en más de 30 % de S35e (entonces el σ directo de la muestra);
- verano: σ directo de la muestra de verano (no hay cubo S35e de verano);
- N días: σN de S35e (ventanas de días seguidos) escalado por σ1(par, estación)/σ1(S35e).
Detección: |señal| ≥ 2 σ (también 3 σ). Enmienda 2: cada respuesta se calcula con σg 1,5 y 2,096 y vale sólo si
coincide; si no, NO DECIDIBLE por la distribución de tamaños.

Uso: python -I s36c_leer.py   -> resultados/s36c_respuestas.json
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
RES = os.path.join(os.path.dirname(AQUI), "resultados")
SIM = r"D:\goes_notas\s36\s36c\sim.npz"
PARES = ("C14-C15", "C13-C15", "C11-C14", "TRI")
MASAS = (0.05, 0.1, 0.2, 0.5, 1.0)
FS = (0.1, 0.2, 0.3, 0.5, 1.0)
NS = (5, 10, 20, 28, 60)
J15, J21 = "ceniza_re3_sg1.500", "ceniza_re3_sg2.096"
ESPECIES = {"ceniza_sg1.5": J15, "ceniza_sg2.096": J21, "so2": "so2", "agua": "agua_re10_sg1.500",
            "hielo": "hielo_re20_sg1.500"}


def cargar():
    z = np.load(SIM, allow_pickle=True)
    return {k: z[k] for k in z.files}


def ruidos(R):
    s35 = R["s35e_C14-C15_primavera_2025"]
    out = {}
    pm = R["primavera_2025"]["anomalia"]
    directo = abs(pm["C14-C15"]["sigma1_K"] / s35["sigma1_K"] - 1) > 0.30
    out["primavera_usa_muestra_directa"] = bool(directo)
    out["primavera"] = {p: (pm[p]["sigma1_K"] if directo else s35["sigma1_K"] * pm[p]["razon_a_C14-C15"]) for p in PARES}
    vm = R["verano_2026"]["anomalia"]
    out["verano"] = {p: vm[p]["sigma1_K"] for p in PARES}
    out["N"] = {}
    for est in ("primavera", "verano"):
        out["N"][est] = {p: {N: s35["sigmaN_ventanas_K"][str(N)] * out[est][p] / s35["sigma1_K"] for N in NS
                             if str(N) in s35["sigmaN_ventanas_K"]} for p in PARES}
    return out


def senal(Z, est, sitio, h, juego, m, f, par, ts="mediana", em="base"):
    s = ((Z["est"] == est) & (Z["sitio"] == sitio) & (Z["h"] == h) & (Z["juego"] == juego) & (Z["masa"] == m) &
         (Z["f"] == f) & (Z["ts_var"] == ts) & (Z["emis_var"] == em))
    v = Z[f"d_{par}"][s].astype(float)
    if v.size == 0:
        return None
    return {"mediana": float(np.median(v)), "p10": float(np.percentile(v, 10)), "p90": float(np.percentile(v, 90)), "n": int(v.size)}


def masa_min(sig, umbral):
    """Menor carga con |señal| ≥ umbral, interpolada en log; None si ninguna llega a 1 g/m2."""
    a = [abs(sig[m]["mediana"]) for m in MASAS]
    if a[0] >= umbral:
        return MASAS[0]
    for i in range(1, len(MASAS)):
        if a[i] >= umbral:
            x0, x1 = np.log(MASAS[i - 1]), np.log(MASAS[i])
            t = (umbral - a[i - 1]) / (a[i] - a[i - 1]) if a[i] != a[i - 1] else 0.0
            return float(np.exp(x0 + t * (x1 - x0)))
    return None


def fmt(x):
    return "> 1" if x is None else (f"≤ {MASAS[0]}" if x == MASAS[0] else round(x, 3))


def main():
    Z = cargar()
    R = json.load(open(os.path.join(RES, "s36c_ruido.json"), encoding="utf-8"))
    sz = ruidos(R)
    out = {"ruido_usado": sz}
    # ---------- tablas de señal
    tabla = {}
    for est in ("primavera", "verano"):
        for sitio in ("cumbre", "corona"):
            for h in (1000.0, 2000.0):
                for esp, j in ESPECIES.items():
                    for par in PARES:
                        for f in FS:
                            sig = {m: senal(Z, est, sitio, h, j, m, f, par) for m in MASAS}
                            if any(v is None for v in sig.values()):
                                continue
                            tabla[(est, sitio, h, esp, par, f)] = sig
    # ---------- (1) masa mínima
    q1 = {}
    for (est, sitio, h, esp, par, f), sig in tabla.items():
        s1 = sz[est][par]
        fila = {"cuadro_2sigma": fmt(masa_min(sig, 2 * s1)), "cuadro_3sigma": fmt(masa_min(sig, 3 * s1))}
        for N, sN in sz["N"][est][par].items():
            fila[f"N{N}_2sigma"] = fmt(masa_min(sig, 2 * sN))
        fila["senal_1gm2_K"] = sig[1.0]["mediana"]
        q1[f"{est}|{sitio}|{h / 1000:g}km|{esp}|{par}|f{f}"] = fila
    out["q1_masa_minima"] = q1
    # ---------- (2) C13-C15 contra C14-C15 (ceniza, corona, primavera)
    q2 = {}
    for esp in ("ceniza_sg1.5", "ceniza_sg2.096"):
        r_sn, r_s, mismo_signo = [], [], []
        for h in (1000.0, 2000.0):
            for f in FS:
                a = tabla[("primavera", "corona", h, esp, "C13-C15", f)]
                b = tabla[("primavera", "corona", h, esp, "C14-C15", f)]
                for m in MASAS:
                    sa, sb = a[m]["mediana"], b[m]["mediana"]
                    if sb == 0:
                        continue
                    r_s.append(abs(sa) / abs(sb))
                    r_sn.append((abs(sa) / sz["primavera"]["C13-C15"]) / (abs(sb) / sz["primavera"]["C14-C15"]))
                    mismo_signo.append(np.sign(sa) == np.sign(sb))
        med = float(np.median(r_sn))
        q2[esp] = {"mediana_razon_SN": med, "mediana_razon_senal": float(np.median(r_s)),
                   "fraccion_mismo_signo": float(np.mean(mismo_signo)),
                   "rotulo": "MEJOR" if med >= 1.2 else ("IGUAL" if med >= 0.8 else "PEOR")}
    q2["final"] = q2["ceniza_sg1.5"]["rotulo"] if q2["ceniza_sg1.5"]["rotulo"] == q2["ceniza_sg2.096"]["rotulo"] \
        else "NO DECIDIBLE por la distribución de tamaños"
    out["q2_C13_contra_C14"] = q2
    # ---------- (3) verano contra primavera (ceniza, corona, C14-C15; se informa también C13-C15)
    q3 = {}
    for esp in ("ceniza_sg1.5", "ceniza_sg2.096"):
        q3[esp] = {}
        for par in ("C14-C15", "C13-C15"):
            rs, rsn = [], []
            for h in (1000.0, 2000.0):
                for f in FS:
                    a, b = tabla[("verano", "corona", h, esp, par, f)], tabla[("primavera", "corona", h, esp, par, f)]
                    for m in MASAS:
                        if b[m]["mediana"] == 0:
                            continue
                        rs.append(abs(a[m]["mediana"]) / abs(b[m]["mediana"]))
                        rsn.append(rs[-1] * sz["primavera"][par] / sz["verano"][par])
            ms, msn = float(np.median(rs)), float(np.median(rsn))
            rot = ("SUBE" if msn >= 1.2 else "SUBE LA SEÑAL PERO NO LA S/R") if ms >= 1.2 else "NO SUBE"
            q3[esp][par] = {"mediana_razon_senal": ms, "mediana_razon_SN": msn, "rotulo": rot}
    q3["final_C14-C15"] = q3["ceniza_sg1.5"]["C14-C15"]["rotulo"] if q3["ceniza_sg1.5"]["C14-C15"]["rotulo"] == \
        q3["ceniza_sg2.096"]["C14-C15"]["rotulo"] else "NO DECIDIBLE por la distribución de tamaños"
    out["q3_verano"] = q3
    # ---------- (4) ¿-0,5 K en la corona de primavera?
    q4 = {}
    for esp in ESPECIES:
        casos, contorno = [], {}
        for h in (1000.0, 2000.0):
            for f in FS:
                sig = tabla[("primavera", "corona", h, esp, "C14-C15", f)]
                v = [sig[m]["mediana"] for m in MASAS]
                if f <= 0.5:
                    casos += [x for x in v]
                mm = None
                for i in range(len(MASAS)):
                    if v[i] <= -0.5:
                        if i == 0:
                            mm = MASAS[0]
                        else:
                            t = (-0.5 - v[i - 1]) / (v[i] - v[i - 1])
                            mm = float(np.exp(np.log(MASAS[i - 1]) + t * (np.log(MASAS[i]) - np.log(MASAS[i - 1]))))
                        break
                contorno[f"{h / 1000:g}km_f{f}"] = fmt(mm)
            sig1 = tabla[("primavera", "corona", h, esp, "C14-C15", 1.0)]
            contorno[f"{h / 1000:g}km_f1_1gm2_K"] = sig1[1.0]["mediana"]
        comp = any(x <= -0.5 for x in casos)
        alguno = any(tabla[("primavera", "corona", h, esp, "C14-C15", 1.0)][1.0]["mediana"] <= -0.5 for h in (1000.0, 2000.0))
        q4[esp] = {"rotulo": "COMPATIBLE" if comp else ("INCOMPATIBLE" if not alguno else "SÓLO CON f > 0,5"),
                   "carga_que_da_-0.5K": contorno, "minimo_K_con_f_hasta_0.5": float(min(casos))}
    q4["final_ceniza"] = q4["ceniza_sg1.5"]["rotulo"] if q4["ceniza_sg1.5"]["rotulo"] == q4["ceniza_sg2.096"]["rotulo"] \
        else "NO DECIDIBLE por la distribución de tamaños"
    out["q4_0.5K"] = q4
    # ---------- sensibilidades (corona, f 0,3, 1 km, C14-C15, ceniza)
    sens = {}
    for est in ("primavera", "verano"):
        for jn in (J15, J21):
            for ts, em in (("mediana", "base"), ("p10", "base"), ("p90", "base"), ("mediana", "menos"), ("mediana", "mas")):
                sig = {m: senal(Z, est, "corona", 1000.0, jn, m, 0.3, "C14-C15", ts, em) for m in MASAS}
                if any(v is None for v in sig.values()):
                    continue
                sens[f"{est}|{jn}|Ts_{ts}|emis_{em}"] = {"senal_1gm2_K": sig[1.0]["mediana"],
                                                          "masa_min_cuadro": fmt(masa_min(sig, 2 * sz[est]["C14-C15"]))}
            for re_ in (1, 2, 5):
                jr = jn.replace("re3", f"re{re_}")
                sig = {m: senal(Z, est, "corona", 1000.0, jr, m, 0.3, "C14-C15") for m in MASAS}
                if any(v is None for v in sig.values()):
                    continue
                sens[f"{est}|{jr}"] = {"senal_1gm2_K": sig[1.0]["mediana"], "masa_min_cuadro": fmt(masa_min(sig, 2 * sz[est]["C14-C15"]))}
    sens["densidad_2.6"] = "las cargas mínimas se multiplican por 2,6/2,3 = 1,13 (k_ext va como 1/ρ)"
    out["sensibilidad"] = sens
    # ---------- contraste con Piontek 2021: k_ext a 10,8 µm (SEVIRI MSG-2 ch09)
    import s36c_base_roja as BR
    import s36c_optica as O
    nus, s = BR.srf_sev("09")
    kx = {}
    for sg in (1.5, float(np.exp(0.74))):
        for re_ in (1.0, 2.0, 3.0, 5.0):
            op = O.optica("ceniza", re_, sg, nus, fase=False)
            kx[f"re{re_:g}_sg{sg:.3f}"] = float((op["kext"] * s).sum())
    out["kext_10.8um_m2_por_g"] = kx
    out["piontek_2021"] = "k_ext 10,8 µm = 0,2 m2/g (200 m2/kg, media de su conjunto); tau 0,04 = 0,2 g/m2"
    json.dump(out, open(os.path.join(RES, "s36c_respuestas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: out[k] for k in ("q2_C13_contra_C14", "q3_verano")}, ensure_ascii=False, indent=1))
    print(json.dumps({k: {kk: vv for kk, vv in v.items()} if isinstance(v, dict) else v for k, v in out["q4_0.5K"].items()}, ensure_ascii=False, indent=1))
    print(json.dumps(out["kext_10.8um_m2_por_g"], indent=1))


if __name__ == "__main__":
    main()
