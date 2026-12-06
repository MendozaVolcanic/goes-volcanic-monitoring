"""Auditoria S33 C3: contraste termico nocturno entre la cumbre (pixeles dominantes de la zona) y el aire a 4,5 km.
Solo lectura de cubos existentes. BTD de ceniza ~ (eps11 - eps12) * (T_tope - T_superficie): si T_tope > T_sup, la ceniza
sube la BTD en vez de bajarla."""
import os, sys
import numpy as np
OV = r"C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s33-auditoria-1d44bf\docs\own_volcat"
sys.path.insert(0, os.path.join(OV, "h24_pulsos_reav", "scripts"))
import h24_medir as H  # noqa

r14, r15, acm, co14, co15 = H.cargar()
bt11 = H.bt_de_rad(r14, co14)
bt12 = H.bt_de_rad(r15, co15)
Tz = H.gfs_t(np.array([4500.0, 3200.0]))  # (dia, slot, 2)
desp = H.despejada("chillan", acm)        # (dia, slot)
pix = {"43,46": 43 * H.NX + 46, "43,47": 43 * H.NX + 47, "41,46": 41 * H.NX + 46}
print("cota DEM:", {k: float(H.ZDEM[v]) for k, v in pix.items()})
for etiqueta, slots in (("noche 03-09 UTC", range(18, 54)), ("tarde 15-21 UTC", range(90, 126))):
    for mes, dias in (("21-09 a 21-10", range(0, 31)), ("22-10 a 21-11", range(31, 62))):
        for k, v in pix.items():
            d = []
            for di in dias:
                for s in slots:
                    if desp[di, s] and np.isfinite(bt11[di, s, v]) and np.isfinite(Tz[di, s, 0]):
                        d.append((bt11[di, s, v] - Tz[di, s, 0], bt11[di, s, v], Tz[di, s, 0], bt11[di, s, v] - bt12[di, s, v]))
            d = np.array(d)
            if len(d) == 0:
                print(etiqueta, mes, k, "sin dato"); continue
            print(f"{etiqueta} | {mes} | {k} | n={len(d)} | BT11-T(4,5km) mediana {np.median(d[:,0]):+.1f} K "
                  f"(p10 {np.percentile(d[:,0],10):+.1f}, p90 {np.percentile(d[:,0],90):+.1f}) | fraccion BT11<T4,5 "
                  f"{np.mean(d[:,0]<0):.2f} | BT11 {np.median(d[:,1]):.1f} | T4,5 {np.median(d[:,2]):.1f} | BTD {np.median(d[:,3]):+.2f}")
