"""Cuánto del píxel llena cada emisión conocida: GOES (2 km), METimage (0,5 km) y MERSI-3 (0,25 km), con el ángulo de cada pasada.
Tamaño de píxel por geometría esférica (órbita a 832 km): crece d/H a lo largo y d/H/cos(cenital) a lo ancho. Supone la emisión entera en un píxel."""
import json, sys, math
J = json.load(open(sys.argv[1], encoding="utf8"))
E = dict(J["pasadas"]); E["2026-11-08"] = J["informativas"]["2026-11-08"]
def area(res, cen, H=832, R=6371):
    z = math.radians(cen); d = -R*math.cos(z)+math.sqrt((R*math.cos(z))**2+2*R*H+H*H); return res*d/H*res*d/H/math.cos(z)
goes = 2.0*2.0*1.05**2/math.cos(math.radians(43))
P = {f: {} for f in E}
for n, a in (("M", sys.argv[2]), ("F", sys.argv[3])):
    for l in open(a):
        q = [x.strip() for x in l.split("|")]
        if len(q) == 7 and q[0] in P:
            v = (int(q[4]), float(q[5]))
            if n not in P[q[0]] or abs(v[0]) < abs(P[q[0]][n][0]): P[q[0]][n] = v
print("fecha | elipse mayor km2 | GOES % | METimage desfase, cenital, píxeles que cubre | MERSI-3 FY-3F desfase, cenital, píxeles que cubre")
for f in sorted(E):
    el = E[f].get("elipses") or []
    if not el: continue
    A = max(math.pi*x[2]*x[3] for x in el); o = [f, f"{A:.2f}", f"{100*min(1, A/goes):.0f}"]
    for n, r in (("M", .5), ("F", .25)):
        t, c = P[f][n]; o += [f"{t:+d} min, {c:.0f}°, {A/area(r, c):.2f}"]
    print(*o, sep=" | ")
