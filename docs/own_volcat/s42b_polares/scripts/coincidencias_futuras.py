"""Pasadas futuras de METimage y MERSI-3 a pocos minutos de un Sentinel-2 o Landsat sobre Chillán (TLE). Uso: python ... CARPETA AAAAMMDD AAAAMMDD
A más de un mes el TLE sirve para la fecha y para el minuto, no para el segundo."""
import sys, glob; sys.path.insert(0, __file__.replace("\\", "/").rsplit("/", 1)[0])
from datetime import datetime, timedelta, timezone
from concurrent.futures import ProcessPoolExecutor
from pasadas import pasadas
D, a, b = sys.argv[1], *[datetime.strptime(x, "%Y%m%d").replace(tzinfo=timezone.utc) for x in sys.argv[2:4]]
def corre(x):
    tle, d = x; return [(p[0], p[2], p[4]) for p in pasadas(tle, d+timedelta(hours=12.5), d+timedelta(hours=16)) if p[3] == "desc"]
if __name__ == "__main__":
    F = {"S2A": ("tle_SENTINEL-2A.txt", 10.9), "S2B": ("tle_SENTINEL-2B.txt", 10.9), "S2C": ("tle_SENTINEL-2C.txt", 10.9), "L8": ("tle_LANDSAT%208.txt", 7.9), "L9": ("tle_LANDSAT%209.txt", 7.9)}
    P = {"METimage": ("metopsg_tle_20261225.txt", 50), "FY-3F": ("fy3f.tle", 50)}
    dias = [a+timedelta(days=i) for i in range((b-a).days+1)]; T = [(n, f, c, d) for n, (f, c) in {**F, **P}.items() for d in dias]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(corre, [(f"{D}/{f}", d) for _, f, _, d in T], chunksize=8))
    H = {k: [] for k in {**F, **P}}
    for (n, _, c, _), r in zip(T, R): H[n] += [x for x in r if x[1] <= c]
    print("fecha | fina | hora | polar | hora | desfase min | cenital")
    for t, n in sorted((x[0], n) for n in F for x in H[n]):
        for k in P:
            for x in H[k]:
                m = (x[0]-t).total_seconds()/60
                if abs(m) <= 10: print(t.strftime("%Y-%m-%d"), n, t.strftime("%H:%M"), k, x[0].strftime("%H:%M"), f"{m:+.0f}", f"{x[1]:.0f}", sep=" | ")
