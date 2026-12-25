"""Para cada pasada fina con hora conocida, la pasada de METimage más cercana (TLE) y su desfase."""
import sys; sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor
from pasadas import pasadas
E = """2026-10-14 14:53 B|2026-10-16 14:43 B|2026-10-18 14:43 B|2026-10-24 14:53 B|2026-10-29 14:53 B|2026-10-31 14:53 P|2026-11-02 14:34 P|2026-11-08 14:53 I|2026-11-10 14:43 P|2026-11-13 14:53 P|2026-09-21 14:53 S|2026-10-17 14:34 S|2026-11-05 14:43 S""".split("|")
print("fecha | hora fina | rotulo | METimage | desfase min | angulo cenital | lado")
for e in E:
    f, h, r = e.split(); t = datetime.fromisoformat(f"{f}T{h}").replace(tzinfo=timezone.utc)
    for p in pasadas(sys.argv[1], t-timedelta(hours=2.2), t+timedelta(hours=1.5)):
        if p[2] < 68: print(f, h, r, p[0].strftime("%H:%M:%S"), round((p[0]-t).total_seconds()/60), p[2], p[4], sep=" | ")
