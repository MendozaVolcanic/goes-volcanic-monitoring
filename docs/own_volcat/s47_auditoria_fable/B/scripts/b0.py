r"""S47, frente B paso 0: secuencias de 2025 con y sin pluma sintética para medir si un lector la ve. Criterio: ../../CRITERIO_B0.md.

Por qué así: la pluma se pone sobre cuadros reales de 2025, con la geometría del ABI y con contrastes ya medidos en el repo, para que
la nieve, el relieve y las nubes que confunden al ojo sean los de verdad.

Uso, desde la raíz del repo:  python b0.py elegir | bajar [nproc] | probar | armar | puntuar RESPUESTAS.csv
Datos en D:\goes_notas\s47\B; la clave en D:\goes_notas\s47\interno (nunca al repo antes de la lectura).
"""
import csv
import hashlib
import importlib.util
import json
import os
import shutil
import sys
from datetime import datetime, timedelta

import numpy as np

sys.path.insert(0, os.getcwd())
sys.stdout.reconfigure(encoding="utf-8")
OV = os.path.join(os.getcwd(), "docs", "own_volcat")
BASE, INTERNO = r"D:\goes_notas\s47\B", r"D:\goes_notas\s47\interno"
PLAN, CLAVE, LAM = os.path.join(BASE, "plan.json"), os.path.join(INTERNO, "B0_clave.json"), os.path.join(BASE, "laminas")
SEMILLA_SORTEO = 47
CRATER = (-36.863, -71.377)
WIN2 = dict(y0=4525, y1=4554, x0=2852, x1=2881)
BANDAS = {2: 4, 5: 2, 13: 1, 14: 1, 15: 1}
NC, PASO = 7, 2                                      # cuadros por secuencia y casillas de 10 min entre ellos
EPS14, B15, SENAL13 = 0.5, 0.7, 1.5                  # S20b §1.4 y S36c
T_VIS, RHO_VIS = 0.47, 0.109                         # S21b §1.3
CLASES = {"clara": dict(L=15.0, w0=1.0, crece=2 / 15, lj=.1), "real": dict(L=4.0, w0=0.3, crece=0.1, lj=.25)}   # km; w0 = medio ancho


def modulo(nombre, *ruta):
    s = importlib.util.spec_from_file_location(nombre, os.path.join(OV, *ruta))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def geo():
    return modulo("s21b_comun", "s21b_reflejadas", "scripts", "s21b_comun.py")


GFS = r"D:\goes_notas\s31\s31d\gfs"                    # bajado por S31d: 2025, cada 3 h


def a4500(t):
    """Viento (hacia dónde sopla) y temperatura a 4,5 km en el nodo GFS más cercano al cráter, a la hora sinóptica más próxima."""
    q = (t + timedelta(minutes=90)).replace(minute=0); q -= timedelta(hours=q.hour % 3)
    f = os.path.join(GFS, f"gfst1_{q:%Y%m%d%H}.npz")
    if not os.path.exists(f):
        return None
    z = np.load(f); i = int(np.abs(z["lat"] - CRATER[0]).argmin()); j = int(np.abs((z["lon"] + 180) % 360 - 180 - CRATER[1]).argmin())
    alt = z["z"][:, i, j]; o = np.argsort(alt)
    u, v = (float(np.interp(4500.0, alt[o], z[c][o, i, j])) for c in "uv")
    k = [int(np.flatnonzero(z["p"] == p)[0]) for p in z["p_t"]]; at = z["z"][k, i, j]; m = np.argsort(at)
    at, tk = at[m], z["t"][m, i, j]
    # el caché trae T sólo hasta 650 hPa (unos 3,7 km): los últimos 800 m siguen el gradiente entre 700 y 650 hPa del mismo perfil
    T = float(tk[-1] + (4500 - at[-1]) * (tk[-1] - tk[-2]) / (at[-1] - at[-2]))
    return dict(v=float(np.hypot(u, v)), rumbo=float(np.degrees(np.arctan2(u, v)) % 360), T=T)


def elegir():
    acm = np.load(r"D:\goes_notas\s25\s25a\r25_acm.npy", mmap_mode="r")
    ll = np.load(r"D:\goes_notas\local_f3a7d295\cache_rescatada\reproducir_volcat\latlon.npz")
    km = np.hypot((ll["lat"] - CRATER[0]) * 111, (ll["lon"] - CRATER[1]) * 111 * np.cos(np.radians(CRATER[0]))).ravel()
    an = np.flatnonzero((km >= 4) & (km <= 25))
    rng, cand = np.random.default_rng(SEMILLA_SORTEO), []
    for d in range(acm.shape[0]):
        ok = []
        for s in range(84, 115):
            q = np.asarray(acm[d, s:s + PASO * NC - 1:PASO])[:, an]
            if (q != 255).all() and (q <= 1).mean() >= 0.6:
                ok.append(s)
        if ok:
            cand.append((d, int(rng.choice(ok))))
    rng.shuffle(cand)
    print("días con ventana despejada", len(cand), "de", acm.shape[0], flush=True)

    r = []
    for d, c in cand:
        t = datetime(2025, 9, 21) + timedelta(days=int(d), minutes=10 * int(c))
        w = a4500(t + timedelta(hours=1))
        r.append(dict(t0=t.strftime("%Y%m%d_%H%M"), **w) if w else dict(error=True))
    print("sin GFS", sum("error" in x for x in r), "bajo 3 m/s", sum(x.get("v", 9) < 3 for x in r))
    r = [x for x in r if x.get("v", 0) >= 3]
    # el scan 21-10-2025 14:40 no existe en NOAA para 10,3 y 11,2 µm: su secuencia sale y entra la siguiente del sorteo (r[31])
    faltan = [i for i, x in enumerate(r[:30]) if datetime(2025, 10, 21, 14, 40) in horas(x)]
    for i in faltan:
        r[i] = r[31]
    json.dump(dict(prueba=r[30:31], secuencias=r[:30]), open(PLAN, "w"), indent=1)
    print("quedan", len(r), "se usan", len(r[:30]), "más", len(r[30:31]), "de prueba")


def horas(s):
    t = datetime.strptime(s["t0"], "%Y%m%d_%H%M")
    return [t + timedelta(minutes=10 * PASO * i) for i in range(NC)]


def bajar_uno(t):
    import h5py
    out = os.path.join(BASE, "l1b", f"{t:%Y%m%d_%H%M}.npz")
    if os.path.exists(out):
        return "cache"
    if shutil.disk_usage("D:\\").free < 6.5e9:
        return "sin_disco"
    B = modulo("s31f_bajar", "s31f_luz_reflejada", "scripts", "s31f_bajar.py")
    d = {}
    for b, k in BANDAS.items():
        key = B.clave(19, t, b)
        if key is None:
            return f"sin_clave_{b}"
        for i in range(4):
            try:
                with B.fs().open(key, "rb", block_size=2**18, cache_type="readahead") as fo, h5py.File(fo, "r") as f:
                    y0, y1, x0, x1 = (WIN2[c] * k for c in ("y0", "y1", "x0", "x1"))
                    r = f["Rad"]; raw = r[y0:y1, x0:x1].astype(float)
                    rad = raw * r.attrs["scale_factor"][0] + r.attrs["add_offset"][0]
                    rad[raw == r.attrs["_FillValue"][0]] = np.nan
                    ya, xa = f["y"].attrs, f["x"].attrs
                    d[f"y{b}"] = np.arange(y0, y1) * ya["scale_factor"][0] + ya["add_offset"][0]
                    d[f"x{b}"] = np.arange(x0, x1) * xa["scale_factor"][0] + xa["add_offset"][0]
                    d[f"r{b}"] = rad.astype("float32")
                    if b > 6:
                        d[f"p{b}"] = np.array([float(np.ravel(f[c][()])[0]) for c in ("planck_fk1", "planck_fk2", "planck_bc1", "planck_bc2")])
                    else:
                        d[f"k{b}"] = float(np.ravel(f["kappa0"][()])[0])
                break
            except Exception as e:  # noqa: BLE001
                err = repr(e)
        else:
            return "falla " + err
    np.savez_compressed(out + ".tmp.npz", **d)
    os.replace(out + ".tmp.npz", out)
    return "ok"


def bajar(n):
    from concurrent.futures import ProcessPoolExecutor
    p = json.load(open(PLAN))
    T = [t for s in p["prueba"] + p["secuencias"] for t in horas(s)]
    with ProcessPoolExecutor(n) as ex:
        r = list(ex.map(bajar_uno, T))
    print({k: r.count(k) for k in set(r)}, "de", len(T))


def bt(L, p):
    return (p[1] / np.log(p[0] / L + 1) - p[2]) / p[3]


def rad(T, p):
    return p[0] / (np.exp(p[1] / (p[2] + p[3] * T)) - 1)


def eps():
    """Emisividad por banda. 10,3: tal que la señal (ε13 - ε15) sea 1,5 veces (ε14 - ε15)."""
    e14 = EPS14; e15 = 1 - (1 - e14) ** B15
    return {13: e15 + SENAL13 * (e14 - e15), 14: e14, 15: e15}


def cobertura(G, banda, x, y, clase, rumbo, largo):
    """Fracción de cada píxel tapada por la pluma, puesta a 4,5 km donde el ABI la vería. Malla de 100 m."""
    c = CLASES[clase]; g = G.Banda(str(banda), x, y); h = 0.1
    s = np.arange(h / 2, c["L"] * largo, h); wmax = c["w0"] + c["crece"] * c["L"] * largo
    S, W = np.meshgrid(s, np.arange(-wmax, wmax + h, h))
    m = np.abs(W) <= c["w0"] + c["crece"] * S
    S, W, a = S[m], W[m], np.radians(rumbo)
    e, n = S * np.sin(a) + W * np.cos(a), S * np.cos(a) - W * np.sin(a)
    la, lo = CRATER[0] + n / 111.0, CRATER[1] + e / (111.3 * np.cos(np.radians(CRATER[0])))
    r, q, ok = g.indices(la, lo, 4500.0)
    f = np.zeros(g.shape); np.add.at(f, (r[ok], q[ok]), h * h)
    return np.clip(f / g.area, 0, 1)


def capas(t, seq, clase, rng, G):
    z = np.load(os.path.join(BASE, "l1b", f"{t:%Y%m%d_%H%M}.npz"))
    if clase:
        rumbo, largo = seq["rumbo"] + rng.uniform(-8, 8), 1 + CLASES[clase]["lj"] * rng.uniform(-1, 1)
        F = {b: cobertura(G, b, z[f"x{b}"], z[f"y{b}"], clase, rumbo, largo) for b in BANDAS}
    E, T, o = eps(), {}, {}
    for b in (13, 14, 15):
        L = z[f"r{b}"].astype(float)
        if clase:
            L = L * (1 - E[b] * F[b]) + E[b] * F[b] * rad(seq["T"], z[f"p{b}"])
        T[b] = bt(L, z[f"p{b}"])
    o["11,2"], o["11,2 - 12,3"], o["10,3 - 12,3"] = T[14], T[14] - T[15], T[13] - T[15]
    for b, n in ((2, "0,64"), (5, "1,6")):
        g = G.Banda(str(b), z[f"x{b}"], z[f"y{b}"])
        rho = z[f"k{b}"] * z[f"r{b}"].astype(float) / np.cos(np.radians(G.sol(t + timedelta(minutes=8), g.lat, g.lon)[0]))
        o[n] = rho * (1 - F[b] * (1 - T_VIS)) + F[b] * RHO_VIS if clase else rho
    return o, (float(F[14].max()) if clase else 0.0)


def lamina(o, nombres, esc, cr, out, asp):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(len(nombres), NC + 1, figsize=(2.0 * (NC + 1), 2.0 * asp * len(nombres) + .25), dpi=100, squeeze=False)
    for i, n in enumerate(nombres):
        pila = [c[n] for c in o]; pila.append(np.nanmedian(pila, 0))
        for j, a in enumerate(pila):
            q = ax[i, j]; H, W = a.shape
            q.imshow(a, vmin=esc[n][0], vmax=esc[n][1], cmap="gray_r" if n == "11,2" else ("gray" if n in ("0,64", "1,6") else "RdYlBu_r"), interpolation="nearest", aspect=asp)
            q.set_xticks([cr[1] * W - .5]); q.set_yticks([cr[0] * H - .5]); q.tick_params(labelbottom=False, labelleft=False, top=True, right=True, color="red", length=5, width=2)
            if i == 0:
                q.set_title("mediana" if j == NC else f"cuadro {j + 1}", fontsize=8)
            if j == 0:
                q.set_ylabel(n + " µm", fontsize=8)
    fig.subplots_adjust(0.02, 0.01, .995, .955, .05, .05)
    fig.savefig(out); plt.close(fig)


def aspecto(G):
    """Alto sobre ancho de un píxel en el terreno: sin esto el rumbo que se lee en la lámina sale torcido."""
    f = sorted(os.listdir(os.path.join(BASE, "l1b")))[0]; z = np.load(os.path.join(BASE, "l1b", f)); g = G.Banda("14", z["x14"], z["y14"])
    return float(abs(g.lat[15, 14] - g.lat[14, 14]) * 111.0 / (abs(g.lon[14, 15] - g.lon[14, 14]) * 111.3 * np.cos(np.radians(CRATER[0]))))


def crater_px(G):
    """Posición del cráter (cota 3.200 m) como fracción de la ventana de 11,2 µm."""
    f = sorted(os.listdir(os.path.join(BASE, "l1b")))[0]; z = np.load(os.path.join(BASE, "l1b", f))
    r, c, _ = G.Banda("14", z["x14"], z["y14"]).indices(np.array([CRATER[0]]), np.array([CRATER[1]]), 3200.0)
    return (r[0] + .5) / z["r14"].shape[0], (c[0] + .5) / z["r14"].shape[1]


NIR, NVI = ["11,2", "11,2 - 12,3", "10,3 - 12,3"], ["0,64", "1,6"]


def escala(o):
    return {n: [float(v) for v in np.nanpercentile(np.concatenate([c[n].ravel() for s in o for c in s]), [1, 99])] for n in NIR + NVI}


def probar():
    """Sólo la secuencia de prueba: controla el código y muestra cómo se ve cada clase. No entra a la cuenta."""
    G = geo(); s = json.load(open(PLAN))["prueba"][0]; cr = crater_px(G); base = None
    for cl in (None, "real", "clara"):
        rng = np.random.default_rng(1); r = [capas(t, s, cl, rng, G) for t in horas(s)]; o = [x[0] for x in r]
        if base is None:
            base = o; esc = escala([o])
        print(cl, "f máx", [round(x[1], 2) for x in r], {n: round(float(np.nanmin([(a[n] - b[n]).min() for a, b in zip(o, base)])), 2) for n in NIR})
        lamina(o, NIR, esc, cr, os.path.join(BASE, f"prueba_{cl}_ir.png"), aspecto(G)); lamina(o, NVI, esc, cr, os.path.join(BASE, f"prueba_{cl}_luz.png"), aspecto(G))
    print("rumbo", s["rumbo"], "v", s["v"], "T", s["T"], esc)


def armar():
    G = geo(); S = json.load(open(PLAN))["secuencias"]; cr = crater_px(G)
    assert not os.path.exists(CLAVE), "ya hay clave: no se rearma"
    rng = np.random.default_rng(int.from_bytes(os.urandom(8), "big"))
    clase = [None] * 10 + ["clara"] * 10 + ["real"] * 10; rng.shuffle(clase); orden = rng.permutation(30)
    esc = escala([[capas(t, s, None, rng, G)[0] for t in horas(s)] for s, c in zip(S, clase) if c is None])
    os.makedirs(LAM, exist_ok=True); clave = {}
    for k, i in enumerate(orden):
        r = [capas(t, S[i], clase[i], rng, G) for t in horas(S[i])]; n = f"{k + 1:02d}"
        lamina([x[0] for x in r], NIR, esc, cr, os.path.join(LAM, f"{n}_infrarrojo.png"), aspecto(G))
        lamina([x[0] for x in r], NVI, esc, cr, os.path.join(LAM, f"{n}_luz.png"), aspecto(G))
        clave[n] = dict(clase=clase[i] or "limpia", **S[i], fmax=max(x[1] for x in r))
    json.dump(dict(escala=esc, clave=clave), open(CLAVE, "w"), indent=1)
    print("láminas", len(os.listdir(LAM)), "sha256 de la clave", hashlib.sha256(open(CLAVE, "rb").read()).hexdigest())


def puntuar(f):
    K = json.load(open(CLAVE))["clave"]; R = {r["secuencia"].zfill(2): r for r in csv.DictReader(open(f, encoding="utf-8-sig"))}
    assert set(R) == set(K), "faltan respuestas"
    n = {"limpia": 0, "clara": 0, "real": 0}; dijo = dict(n)
    for k in sorted(K):
        si = R[k]["hay_pluma"].strip().lower().startswith("s"); c = K[k]["clase"]; dijo[c] += si; dif = None
        if si and c != "limpia" and R[k]["rumbo_grados"].strip():
            dif = abs((float(R[k]["rumbo_grados"]) - K[k]["rumbo"] + 180) % 360 - 180)
        n[c] += (si if c == "limpia" else (dif is not None and dif <= 45))
        print(k, c, "sí" if si else "no", "seguridad", R[k]["seguridad"], "rumbo puesto", round(K[k]["rumbo"]), "leído", R[k]["rumbo_grados"], "f", round(K[k]["fmax"], 2))
    print("dijo que hay pluma:", dijo, "\naciertos con rumbo (claras y reales) y falsas (limpias):", n)
    print("COMPUERTA:", "PASA" if n["clara"] >= 8 and n["limpia"] <= 1 else "NO PASA")


if __name__ == "__main__":
    a = sys.argv[1]
    bajar(int(sys.argv[2]) if len(sys.argv) > 2 else 4) if a == "bajar" else puntuar(sys.argv[2]) if a == "puntuar" else globals()[a]()
