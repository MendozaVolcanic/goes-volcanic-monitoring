"""¿Tiene opción MERSI-3 (250 m, 0,30 K por banda) de mostrar una emisión de Chillán? Se calcula ANTES de tener un solo dato de MERSI-3.

1. Edad de cada nube contra el desfase: si salió del cráter después de la pasada, no hay nada que ver en la posición conocida.
2. Contraste posible: temperatura del aire a la altura de la nube (GFS vía Open-Meteo) menos la nieve medida por Landsat.
3. Falsa alarma y mínimo detectable sobre terreno real: Landsat 15-09 y 17-10 (sin emisión) promediados al píxel de MERSI-3, más ruido.
4. Prueba con emisión real y desfase cero: Landsat 02-11 y 25-10 promediados igual. Es el mejor caso, no una predicción.
Uso: python -W ignore poder_mersi3.py CARPETA dem_local.npy
"""
import sys, json, numpy as np
from scipy.ndimage import uniform_filter, map_coordinates
D = sys.argv[1]; rng = np.random.default_rng(0); RUIDO = .30
J = json.load(open(f"{D}/cont.json", encoding="utf8")); EL = {**{k: v.get("elipses") for k, v in J["pasadas"].items()}, "2026-11-08": J["informativas"]["2026-11-08"]["elipses"]}
om = json.load(open(f"{D}/om.json"))["hourly"]
FOCO = np.array([-.17, -.47])                          # puntos calientes, 0,5 km al SSO de la referencia (S41)
EV = {"2026-10-18": (2, 21), "2026-11-13": (10, 25), "2026-11-08": (14, 19)}     # minutos que MERSI-3 pasó ANTES, ángulo cenital
print("== 1. edad de la nube contra el desfase ==")
for f, (dt, _) in EV.items():
    i = om["time"].index(f"{f}T{'14' if f == '2026-10-18' else '15'}:00")
    for n, q in enumerate(EL[f]):
        c = np.array(q[:2]); dist = np.hypot(*(c-FOCO)); lejos = dist+max(q[2:4]); o = []
        for l in (700, 650, 600):
            v = om[f"wind_speed_{l}hPa"][i]; o.append(f"{l} hPa {v:.1f} m/s: centro {dist*1000/v/60:.1f}, borde {lejos*1000/v/60:.1f} min")
        print(f, f"elipse {n+1}, a {dist:.1f} km; MERSI-3 {dt} min antes |", " | ".join(o))
def bloque(a, cel):
    n = a.shape[0]; g = (np.arange(n)+.5)*.03-n*.015; k = np.floor(g/cel).astype(int); k -= k.min(); m = k.max()+1
    KX, KY = np.meshgrid(k, k); ok = np.isfinite(a); idx = (KY*m+KX)[ok]
    s = np.bincount(idx, a[ok], m*m)/np.maximum(np.bincount(idx, minlength=m*m), 1); c = (np.arange(m)+np.floor(g/cel).min()+.5)*cel
    return s.reshape(m, m), c
L = {k: np.load(f"{D}/ls_{k}.npz") for k in ("2026-09-15", "2026-10-17", "2026-10-25", "2026-11-02")}
dem = np.load(sys.argv[2])
def campo(ev, ref, cel, q):
    a, c = bloque(L[ev][q].astype(float), cel); b, _ = bloque(L[ref][q].astype(float), cel); return a, b, c
def anom(x, k): 
    x = uniform_filter(x, k) if k > 1 else x
    return x
def local(x):                                          # resta el entorno de 2,5 km de lado (media): saca el calentamiento de gran escala
    return x-uniform_filter(x, 11)
REF = sys.argv[3] if len(sys.argv) > 3 else "2026-09-15"   # "2026-10-25": 8 días; su pluma, en la referencia, sólo puede dar tibio, y se saca su sector
print("referencia", REF)
print("== 3. mínimo detectable: 5 % de falsa alarma, 80 % de detección, nieve sobre 1.900 m, a 4 a 18 km ==")
UM = {}
for q, nom, rb in (("T", "10,8 um", RUIDO), ("D", "10,8 menos 12,0", RUIDO*2**.5)):
    for cel in (.27,):
        a, b, c = campo("2026-10-17", REF, cel, q); E, N = np.meshgrid(c, -c)
        t17, _ = bloque(L["2026-10-17"]["T"].astype(float), cel); t15, _ = bloque(L[REF]["T"].astype(float), cel); z, _ = bloque(dem.astype(float), cel); z = z[:a.shape[0], :a.shape[1]]
        nieve = (z > 1900) & (t17 < 276) & (t15 < 276); r = np.hypot(E, N)
        if REF == '2026-10-25': nieve &= np.cos(np.arctan2(E, N)-np.radians(252.5)) < np.cos(np.radians(45))
        if q == 'T': print('lugares de control: %d px, cota %d a %d m, pendiente mediana %.0f grados' % ((nieve & (r > 4) & (r < 18)).sum(), *np.percentile(z[nieve & (r > 4) & (r < 18)], [5, 95]), np.median(np.degrees(np.arctan(np.hypot(*np.gradient(z, cel*1000))))[nieve & (r > 4) & (r < 18)])), '; zona del crater (0 a 2 km): cota %d a %d m, nieve %.0f %%' % (*np.percentile(z[r < 2], [5, 95]), 100*nieve[r < 2].mean()))
        for modo in ("con fecha de referencia", "sola"):
            d0 = (a-b) if modo[0] == "c" else a
            for k in (1, 3):
                for R in (.4, 1.0, 2.0):
                    mins = []; ms = []
                    disco = [(i, j) for i in range(-9, 10) for j in range(-9, 10) if np.hypot(i, j)*cel <= R]
                    cen = np.argwhere(nieve & (r > 4) & (r < 18)); I = np.array(disco)
                    for s in range(12):
                        x = d0+rng.normal(0, rb*(2**.5 if modo[0] == "c" else 1), a.shape); x = local(x); x = anom(x, k); x = np.where(nieve, x, np.nan)
                        for p in cen[rng.choice(len(cen), 150)]:
                            P = p+I; ok = ((P >= 0) & (P < a.shape[0])).all(1); v = x[P[ok, 0], P[ok, 1]]
                            if np.isfinite(v).mean() > .6: mins.append(np.nanmin(v)); ms.append(v[len(v)//2] if np.isfinite(v[len(v)//2]) else np.nan)
                    u = np.percentile(mins, 5); m = u-np.nanpercentile(ms, 80)      # señal que baja el píxel central bajo el umbral en 80 % de los casos
                    UM[q, modo[0], k, R] = (u, m)
                    print(f"{nom:16s} {modo:24s} plantilla {k}x{k} radio {R} km ({len(I)} px): umbral {u:+.2f} K, minimo detectable {m:+.2f} K en la plantilla (n={len(mins)})")
print("== 2 y 4. señal posible y señal real a desfase cero ==")
g = (np.arange(1333)+.5)*.03-20; Ex, Nx = np.meshgrid(g, -g)
def el(q):
    c, s = np.cos(np.radians(q[4])), np.sin(np.radians(q[4])); u = (Ex-q[0])*c+(Nx-q[1])*s; v = -(Ex-q[0])*s+(Nx-q[1])*c; return (u/q[2])**2+(v/q[3])**2 < 1
sup = L["2026-10-17"]["T"].astype(float)
for f, (dt, ang) in EV.items():
    i = om["time"].index(f"{f}T{'14' if f == '2026-10-18' else '15'}:00")
    for n, q in enumerate(EL[f]):
        m = el(q); fr, c = bloque(m.astype(float), .27); ts = float(np.nanmedian(sup[m])); f3 = uniform_filter(fr, 3).max()
        print(f, f"elipse {n+1}: f max 1x1 {fr.max():.2f}, 3x3 {f3:.2f}; superficie Landsat 17-10 {ts:.1f} K (nieve {'si' if ts < 276 else 'no'});",
              "; ".join(f"nube opaca a {om[f'geopotential_height_{l}hPa'][i]:.0f} m ({om[f'temperature_{l}hPa'][i]+273.15:.1f} K): {om[f'temperature_{l}hPa'][i]+273.15-ts:+.1f} K, en el pixel {fr.max()*(om[f'temperature_{l}hPa'][i]+273.15-ts):+.1f}" for l in (650, 600)))
for ev in ("2026-11-02", "2026-10-25"):
    for q, nom in (("T", "10,8"), ("D", "resta")):
        a, b, c = campo(ev, "2026-10-17", .27, q); E, N = np.meshgrid(c, -c); r = np.hypot(E, N)
        for k in (1, 3):
            x = anom(local(a-b), k); 
            for R in (1.0, 2.0):
                w = np.where(np.hypot(E-FOCO[0], N-FOCO[1]) <= R, x, np.nan); j = np.unravel_index(np.nanargmin(w), w.shape); u = UM[q, "c", k, R][0]
                print(ev, nom, f"{k}x{k}", f"radio {R}: mínimo {w[j]:+.2f} K en ({E[j]:+.1f}, {N[j]:+.1f}) km contra umbral {u:+.2f}: {'PASA' if w[j] < u else 'no pasa'}")
