"""Igual pregunta que poder_pulsos.py, con el ruido entre días medido a la hora de METimage: Landsat 8/9 de primaveras sin actividad (2023 a 2025) y, si se pide, 2020 a 2022, 14:30 UTC.
Todo promediado a celdas de 0,6 km (METimage, 25 a 45 grados) o 0,3 km (MERSI-3). Estadístico por día: el valor más frío a menos de R km de los cráteres,
relativo a la nieve de la misma cota, menos la mediana de esa celda en los otros días. Nube medida lejos del cráter, de 4 a 9 km. Uso: python -W ignore poder_pulsos_manana.py CARPETA_HLS dem_local.npy CONTORNOS.json"""
import sys, glob, json, numpy as np
D0, DEM, CON = sys.argv[1:4]; rng = np.random.default_rng(0)
E = json.load(open(CON, encoding="utf8")); AREA = np.array([max(np.pi*q[2]*q[3] for q in v["elipses"]) for v in E["pasadas"].values() if v["elipses"]])
dem = np.load(DEM); k0 = (dem.shape[0]-600)//2; dem = dem[k0:k0+600, k0:k0+600].astype(float)
F = sorted(f for d in D0.split(",") for f in glob.glob(d+"/*.npz"))
# contraste por píxel lleno. 10,8 um: -2,2 K medido el 02-11, -5 K nube opaca a 4,3 km. Resta: -1,5 K franja con ceniza del 25-10; +0,3 y -0,3 K, las dos nubes del 02-11
ESC_T = (("0", [0]), ("-2,2", [-2.2]), ("-5", [-5.]))
ESC_D = (("0", [0]), ("toda ceniza -1,5", [-1.5]), ("mitad ceniza, mitad vapor", [-1.5, .3]), ("como el 02-11", [-.3, .3]))
CONTAM = .3                                             # parte de los días "sin pulso" que sí tenían uno sin anotar (supuesto)
def bl(a, n): m = 600//n; return np.nanmean(np.nanmean(a[:m*n, :m*n].reshape(m, n, m, n), 3), 1)
for ins, n, sens in [i for i in (("METimage", 20, .05), ("MERSI-3", 10, .30)) if len(sys.argv) < 5 or sys.argv[4] == i[0]]:
    g = (np.arange(600//n)+.5)*n*.03-9; X, Y = np.meshgrid(g, -g); r = np.hypot(X+.17, Y+.47); z = bl(dem, n); zc = np.median(z[r < 1]); T, D, fe = [], [], []
    for f in F:
        o = np.load(f); a = [np.where(o[b][:600, :600] == -9999, np.nan, o[b][:600, :600]*.01+273.15) for b in ("B10", "B11")]
        q = o["Fmask"][:600, :600]; nub = ((q & 0b1010) > 0); an = np.hypot(*np.meshgrid((np.arange(600)+.5)*.03-9, (np.arange(600)+.5)*.03-9)); an = (an > 4) & (an < 9)
        if a[0].shape != (600, 600) or np.isfinite(a[0]).mean() < .9 or nub[an].mean() > .3: continue
        t10, t11 = bl(a[0], n), bl(a[1], n); ref = (r > 2) & (abs(z-zc) < 500)
        T.append(t10-np.nanmedian(t10[ref])); D.append((t10-t11)-np.nanmedian((t10-t11)[ref])); fe.append(f.split(".T19HBV.")[1][:7])
    print(f"== {ins}, celda {n*.03} km: {len(T)} días con nube <=30 % a 4 a 9 km de {len(F)}:", *fe)
    for nom, M, cons, sr in (("10,8 um", np.array(T), ESC_T, sens), ("resta", np.array(D), ESC_D, sens*2**.5)):
        for R in (1., 1.5):
            d = r <= R; W = M[:, d]; W = np.array([W[i]-np.nanmedian(np.delete(W, i, 0), 0) for i in range(len(W))])+rng.normal(0, sr, W.shape)
            m0 = np.nanmin(W, 1); sd = m0.std(ddof=1); fr = np.minimum(1, AREA/(n*.03)**2); o = []
            for nc, con in cons:
                p = []
                for a, b in ((10, 5), (20, 10), (40, 20), (80, 40)):
                    ok = 0
                    for _ in range(400):
                        x = W[rng.integers(0, len(W), a+b)].copy(); hay = np.r_[np.ones(a, bool), rng.random(b) < CONTAM]; x[np.arange(a+b), rng.integers(0, d.sum(), a+b)] += hay*rng.choice(con, a+b)*rng.choice(fr, a+b); q = np.nanmin(x, 1)          # nanmin: una celda vacía no puede contar como fría
                        P = np.argsort(rng.random((299, a+b)), 1)[:, :a]; s = q[P].sum(1); ok += (1+(s/a-(q.sum()-s)/b <= q[:a].mean()-q[a:].mean()).sum())/300 <= .05
                    p.append(ok/400)
                o.append(f"{nc}: "+" ".join(f"{v:.2f}" for v in p))
            print(f"{nom} R {R}: desviación entre días {sd:.2f} K (robusta {1.4826*np.median(abs(m0-np.median(m0))):.2f}) | poder con 10+5, 20+10, 40+20, 80+40 |", " | ".join(o))
