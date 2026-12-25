"""Pasadas de Metop-SG A1 sobre Chillán con TLE: hora de máxima cercanía, distancia al punto subsatelital y ángulo de visión."""
import sys, numpy as np
from datetime import datetime, timedelta, timezone
from skyfield.api import load, EarthSatellite, wgs84
ts = load.timescale(builtin=True)
def pasadas(tle, ini, fin, lat=-36.863, lon=-71.377):
    l = [x.rstrip() for x in open(tle) if x.strip()]
    sat = EarthSatellite(l[1], l[2], l[0], ts); lugar = wgs84.latlon(lat, lon)
    n = int((fin-ini).total_seconds()/10); T = [ini+timedelta(seconds=10*i) for i in range(n)]
    t = ts.from_datetimes(T); alt, az, r = (sat-lugar).at(t).altaz(); alt = alt.degrees
    la = sat.at(t).position.km[2]            # basta el signo de su cambio: distingue pasada descendente de ascendente
    out = []
    for i in range(1, n-1):
        if alt[i] > alt[i-1] and alt[i] >= alt[i+1] and alt[i] > 15:
            out.append((T[i], round(float(alt[i]), 1), round(float(90-alt[i]), 1), "desc" if la[i+1] < la[i] else "asc", "O" if az.degrees[i] > 180 else "E"))
    return out
if __name__ == "__main__":
    a, b = [datetime.strptime(x, "%Y%m%d").replace(tzinfo=timezone.utc) for x in sys.argv[2:4]]
    print("hora UTC max. cercania | elevacion | angulo cenital vision | sentido | satelite al")
    for p in pasadas(sys.argv[1], a, b): print(p[0].strftime("%m-%d %H:%M:%S"), *p[1:])
    print("epoca TLE", open(sys.argv[1]).read().split()[4])
