"""Poder de comparar días con pulso y sin pulso en el cráter, con ruido real entre días: VIIRS diurno de primavera de 2025 (S36e), sin leer 2026.
Q = anomalía media a menos de R km de los cráteres menos la de 2,5 a 6 km; se quita la tendencia lineal en el tiempo. Prueba: diferencia de medias, permutación
de días, una cola (más frío). Señal por día con pulso = fracción del disco cubierta (sorteada de las emisiones de S41) por contraste.
Uso: python -W ignore poder_pulsos.py CUBO CONTORNOS.json"""
import sys, json, numpy as np
from datetime import datetime
from math import comb
z = np.load(sys.argv[1]); t = np.array([datetime.fromisoformat(b) for _, b in z["meta"]]); y25 = np.array([x.year == 2025 for x in t])
S = {k: z[k][y25] for k in ("bt15", "bt16", "r5", "r10", "h", "vza")}; t = t[y25]; n = S["bt15"].shape[1]
def dec(a, e, b): 
    if a.dtype != np.int16: return a.astype(float)
    o = a*e+b; return np.where(a == -32768, np.nan, o)
T, T16, r5, r10, h, v = dec(S["bt15"], .01, 200.), dec(S["bt16"], .01, 200.), dec(S["r5"], 1e-4, 0), dec(S["r10"], 1e-4, 0), dec(S["h"], 1., 0), dec(S["vza"], .01, 0)
g = (np.arange(n)-(n-1)/2)*.75; X, Y = np.meshgrid(g, g)
norte = 1                                             # GY de S36e crece hacia el norte
r = np.hypot(X+.17, Y+.47*norte); ani = (r > 8) & (r < 20); c0 = n//2
nube = (T < 260) | ((r5 > .4) & ((r5-r10)/(r5+r10) < .4)); hay = np.isfinite(T)
dia = np.array([x.hour >= 12 for x in t]); fn = (nube & hay)[:, ani].sum(1)/np.maximum(hay[:, ani].sum(1), 1)
u = dia & (v[:, c0, c0] <= 50) & (hay[:, ani].mean(1) > .7) & (fn <= .3) & (hay[:, r < 1.5].all(1))
print("pasadas diurnas 2025 con angulo<=50:", int((dia & (v[:, c0, c0] <= 50)).sum()), "| usables con nube <=30 % en 8 a 20 km:", int(u.sum()), "| días:", len({x.date() for x in t[u]}))
def serie(A, R):
    med = np.nanmedian(A[u], 0); B = A-med; Q = []
    for i in np.flatnonzero(u):
        m = (r > 2.5) & (r < 8) & np.isfinite(B[i]) & ~nube[i]; co = np.polyfit(h[i][m], B[i][m], 1); b = B[i]-np.polyval(co, h[i]); Q.append(np.nanmean(b[r <= R])-np.nanmean(b[(r > 2.5) & (r < 6)]))
    Q = np.array(Q); d = np.array([x.toordinal() for x in t[u]]); D = np.unique(d); q = np.array([Q[d == k].mean() for k in D]); return D, q-np.polyval(np.polyfit(D, q, 1), D), Q
E = json.load(open(sys.argv[2], encoding="utf8")); EL = [v_["elipses"] for v_ in E["pasadas"].values() if v_["elipses"]]
gg = np.arange(-3, 3, .02); GX, GY = np.meshgrid(gg-.17, gg-.47)
def cub(L, R):
    m = np.zeros(GX.shape, bool)
    for q in L:
        c, s = np.cos(np.radians(q[4])), np.sin(np.radians(q[4])); m |= (((GX-q[0])*c+(GY-q[1])*s)/q[2])**2+((-(GX-q[0])*s+(GY-q[1])*c)/q[3])**2 < 1
    return m[np.hypot(GX+.17, GY+.47) <= R].mean()
rng = np.random.default_rng(0)
def poder(q, n1, n0, f, con, reps=400, per=399):
    ok = 0
    for _ in range(reps):
        x = q[rng.choice(len(q), n1+n0, replace=len(q) < n1+n0)].copy(); x[:n1] += con*rng.choice(f, n1)
        o = x[:n1].mean()-x[n1:].mean(); P = np.argsort(rng.random((per, n1+n0)), 1)[:, :n1]; s = x[P].sum(1); nul = s/n1-(x.sum()-s)/n0; ok += (1+(nul <= o).sum())/(per+1) <= .05
    return ok/reps
for R in (1.0, 1.5):
    f = np.array([cub(L, R) for L in EL]); print(f"\nR {R} km: fracción del disco cubierta en las 9 emisiones de S41:", f.round(2), "media", f.mean().round(2))
    for nom, A, cons in (("temperatura 10,8", T, (-2.2, -5., -10.)), ("resta", T-T16, (-.4, -1.5))):
        D, q, Q = serie(A, R); rob = 1.4826*np.median(abs(q-np.median(q))); print(nom, f"días {len(q)}, desviación entre días {q.std(ddof=1):.2f} K (robusta {rob:.2f}), autocorrelación a un paso {np.corrcoef(q[1:], q[:-1])[0,1]:+.2f}")
        for con in (0,)+cons:
            print(f"   contraste {con:+.1f} K:", "  ".join(f"{a}+{b}: {poder(q, a, b, f, con):.2f}" for a, b in ((10, 5), (20, 10), (20, 20), (40, 40), (80, 80), (160, 160))))

print("\n== píxel más frío del disco contra nieve de la misma cota ==")
nie = (r10 < .25) & (r5 > .3) & ((r5-r10)/(r5+r10) > .4)
hc = np.nanmedian(h[:, r <= 1.5])
AREA = [max(np.pi*q[2]*q[3] for q in L) for L in EL]
def mapas(A):
    M = []; D = []
    for i in np.flatnonzero(u):
        m = nie[i] & (r > 2) & (r < 15) & (abs(h[i]-hc) < 500) & np.isfinite(A[i])
        if m.sum() < 8: continue
        M.append(A[i]-np.median(A[i][m])); D.append(t[i].toordinal())
    M = np.array(M); D = np.array(D); return M, D
def poder_min(M, D, R, n1, n0, f, con, reps=300, per=399):
    d = r <= R; W = (M-np.nanmedian(M, 0))[:, d]; ds = np.unique(D); ok = 0       # un mapa por día: el primero
    W = np.array([W[np.flatnonzero(D == k)[0]] for k in ds])
    for _ in range(reps):
        x = W[rng.choice(len(W), n1+n0, replace=len(W) < n1+n0)].copy()
        x[np.arange(n1), rng.integers(0, d.sum(), n1)] += con*rng.choice(f, n1); q = np.nanmin(x, 1)
        P = np.argsort(rng.random((per, n1+n0)), 1)[:, :n1]; s_ = q[P].sum(1); nul = s_/n1-(q.sum()-s_)/n0; ok += (1+(nul <= q[:n1].mean()-q[n1:].mean()).sum())/(per+1) <= .05
    return ok/reps, np.nanmin(W, 1).std(ddof=1), len(W)
for nom, A, cons in (("temperatura 10,8", T, (-2.2, -5.)), ("resta", T-T16, (-.4, -1.5))):
    M, D = mapas(A)
    for ins, px in (("METimage", .35), ("MERSI-3", .09)):
        f = np.minimum(1, np.array(AREA)/px)
        for R in (1.0, 1.5):
            for con in (0,)+cons:
                o = [poder_min(M, D, R, a, b, f, con) for a, b in ((10, 5), (20, 20), (40, 40), (80, 80))]
                print(f"{nom:16s} {ins:8s} f media {f.mean():.2f} R {R} contraste {con:+.1f}: desv. entre días {o[0][1]:.2f} K (n={o[0][2]}) | 10+5 {o[0][0]:.2f}  20+20 {o[1][0]:.2f}  40+40 {o[2][0]:.2f}  80+80 {o[3][0]:.2f}")
print("deriva: temperatura del disco (r<=1 km) por tercio de la ventana:", [np.nanmedian(T[u][k][:, r <= 1]).round(1) for k in np.array_split(np.arange(u.sum())[np.argsort([x.toordinal() for x in t[u]])], 3)])
