r"""V1, A2 (ID 302): contraste térmico cumbre contra aire a la altura de la pluma, de noche y a la hora de la
firma de referencia (25-10-2026 14:30 UTC, píxel (43,44), -0,97 K según S20b INFORME:57).

Sólo lectura de los cubos de H23/H24 por h24_medir.cargar(). No mide cuadros posteriores al 21-11-2026.

Preguntas:
 1. ¿Qué contraste (BT11 del píxel sin pluma menos T del GFS a la altura de la pluma) había a la hora de la firma
    de -0,97 K? Sin ese número no se puede escalar la firma a la noche.
 2. ¿Cuánto vale el contraste de noche, con qué filtro de nubes, a qué altura supuesta y con cuánta dispersión
    noche a noche?
 3. Firma nocturna escalada = -0,97 K x contraste_noche / contraste_evento.
"""
import os
import sys
from datetime import datetime

import numpy as np

OV = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(OV, "h24_pulsos_reav", "scripts"))
import h24_medir as H  # noqa: E402

ALT = np.array([3500.0, 4267.0, 4500.0, 5500.0])
r14, r15, acm, co14, co15 = H.cargar()
bt11 = H.bt_de_rad(r14, co14)
bt12 = H.bt_de_rad(r15, co15)
Tz = H.gfs_t(ALT)
desp = H.despejada("chillan", acm)
NX = H.NX


def di(fecha):
    return (datetime.strptime(fecha, "%Y-%m-%d") - H.T0).days


def sl(hhmm):
    return int(hhmm[:2]) * 6 + int(hhmm[3:]) // 10


print("T0", H.T0, "NDIAS", H.NDIAS, "NX", NX)
print("\n== 1. Contraste a la hora de la firma de referencia (S20b) ==")
p = 43 * NX + 44
base = {"2026-09-27": ["14:20"], "2026-10-15": ["14:20", "14:30", "14:40"], "2026-10-16": ["14:20", "14:30", "14:40"],
        "2026-10-17": ["14:20", "14:30", "14:40"], "2026-11-02": ["14:30", "14:40"],
        "2026-11-04": ["14:20", "14:30", "14:40"]}   # dias_nulos de resultados/esperado.json (25-10)
for h in ("14:20", "14:30"):
    d, s = di("2026-10-25"), sl(h)
    print(f"evento 25-10 {h}: BT11 (43,44) {bt11[d, s, p]:.2f} K; BTD {bt11[d, s, p] - bt12[d, s, p]:+.2f}; "
          f"T GFS a 3,5/4,27/4,5/5,5 km {np.round(Tz[d, s], 2)}; BT11-T(4,27) {bt11[d, s, p] - Tz[d, s, 1]:+.2f} K")
cb = []
for f, hs in base.items():
    for h in hs:
        d, s = di(f), sl(h)
        cb.append((bt11[d, s, p] - Tz[d, s, 1], bt11[d, s, p], Tz[d, s, 1]))
        print(f"  base {f} {h}: BT11 {bt11[d, s, p]:.2f}  T(4,27) {Tz[d, s, 1]:.2f}  contraste {bt11[d, s, p] - Tz[d, s, 1]:+.2f}")
cb = np.array(cb)
d, s = di("2026-10-25"), sl("14:30")
c_ev_base = float(np.nanmedian(cb[:, 0]))
# contraste del propio dia: BT11 del pixel mas lo que la pluma le quito a la BT11 (S20b INFORME:59, M2 -3,8 K)
c_ev_dia = float(bt11[d, s, p] + 3.8 - Tz[d, s, 1])
print(f"contraste sin pluma a la hora del evento: mediana de dias base {c_ev_base:+.2f} K; "
      f"mismo dia (BT11 + 3,8 K que quito la pluma) {c_ev_dia:+.2f} K")

zona = [(40, 46), (41, 45), (41, 46), (41, 47), (41, 48), (42, 45), (42, 46), (42, 47), (43, 45), (43, 46), (43, 47)]
dom = [(43, 46), (43, 47), (41, 46)]
print("\n== 2. Contraste de noche (03:00 a 08:50 UTC), 22-10 a 21-11-2026 ==")
dias = range(31, 62)
NOCHE = range(18, 54)
for nombre, pix in (("3 dominantes", dom), ("11 de la zona", zona), ("(43,44) pixel de la firma", [(43, 44)])):
    idx = [f * NX + c for f, c in pix]
    for filtro in ("E1 (terreno bajo despejado)", "E1 y ACM del pixel 0 o 1", "sin filtro"):
        for ia, alt in enumerate(ALT):
            v, pn = [], []
            for dd in dias:
                vn = []
                for s in NOCHE:
                    if filtro != "sin filtro" and not desp[dd, s]:
                        continue
                    for q in idx:
                        if not (np.isfinite(bt11[dd, s, q]) and np.isfinite(Tz[dd, s, ia])):
                            continue
                        if filtro.startswith("E1 y") and acm[dd, s, q] > 1:
                            continue
                        vn.append(bt11[dd, s, q] - Tz[dd, s, ia])
                v += vn
                if len(vn) >= 12:
                    pn.append(np.median(vn))
            if not v:
                print(f"{nombre} | {filtro} | {alt / 1000:.2f} km | sin dato")
                continue
            v, pn = np.array(v), np.array(pn)
            print(f"{nombre} | {filtro} | {alt / 1000:.2f} km | n {len(v)} | mediana {np.median(v):+.1f} K "
                  f"(p10 {np.percentile(v, 10):+.1f}, p90 {np.percentile(v, 90):+.1f}) | por noche (n {len(pn)}): "
                  f"p10 {np.percentile(pn, 10):+.1f}, mediana {np.median(pn):+.1f}, p90 {np.percentile(pn, 90):+.1f}, "
                  f"noches con 6 K o mas: {int((pn >= 6).sum())}")

print("\n== 3. Firma nocturna escalada: -0,97 K x contraste_noche / contraste_evento ==")
for ce, et in ((c_ev_base, "dias base"), (c_ev_dia, "mismo dia")):
    for cn in (2.4, 3.2):
        print(f"contraste del evento {ce:+.1f} K ({et}); noche {cn} K -> firma {-0.97 * cn / ce:+.2f} K")
print("tambien con la firma del 08-11 (-0,84 K, pixel (44,46), 14:40 UTC):")
p2 = 44 * NX + 46
d2, s2 = di("2026-11-08"), sl("14:40")
Tz2 = H.gfs_t(np.array([4735.0]))
c2 = float(bt11[d2, s2, p2] + 7.3 - Tz2[d2, s2, 0])
print(f"  08-11 14:40 BT11 {bt11[d2, s2, p2]:.2f}, T(4,735 km) {Tz2[d2, s2, 0]:.2f}; contraste sin pluma (BT11 + 7,3) {c2:+.1f} K")
for cn in (2.4, 3.2):
    print(f"  noche {cn} K -> firma {-0.84 * cn / c2:+.2f} K")
