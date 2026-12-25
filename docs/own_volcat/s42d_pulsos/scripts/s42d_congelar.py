r"""S42d: pasa el registro interno de cámaras del OVDAS a una dosis por cuadro de GOES y la congela en D: con su SHA-256.
Por qué así: la dosis (minutos con pulso en los 10 min previos al barrido) usa pulsos largos y seguidos sin tener que partirlos en
"con" y "sin"; y sólo valen los cuadros en que alguien estaba anotando con el cráter a la vista.
No imprime nada del registro. Dato interno: su salida no va a git.
Uso: python -I -B s42d_congelar.py
"""
import hashlib

import numpy as np
import pandas as pd

REG = r"D:\goes_notas\s42\ovdas\reg.pkl"
SAL = r"D:\goes_notas\s42\d\seleccion.npy"          # [día, cuadro]: dosis de 0 a 1; NaN = cuadro que no se usa
DIAS = pd.date_range("2026-10-10", "2026-11-24")
MIN = pd.Timedelta(minutes=1)
VENTANA, VIGIA, DUR_MAX, DUDA = 10, 60, 60, 30      # minutos (criterio §2)


def dosis():
    d = pd.read_pickle(REG)
    d["t0"] = d.f + pd.to_timedelta(d.i, unit="s")
    d["t1"] = d.t0 + pd.to_timedelta(d.durmin, unit="m")
    ok = d.durmin.le(DUR_MAX)
    b, m = d[ok].sort_values("t0"), d[~ok]
    U = []                                          # unión: un pulso anotado en dos cámaras cuenta una vez
    for a, z in zip(b.t0, b.t1):
        if U and a <= U[-1][1]:
            U[-1][1] = max(U[-1][1], z)
        else:
            U.append([a, z])
    a, z = (np.array([u[k].value for u in U]) / 6e10 for k in (0, 1))
    ini = b.t0.astype("datetime64[ns]").astype("int64").to_numpy() / 6e10
    out = np.full((len(DIAS), 36), np.nan)
    for i, f in enumerate(DIAS):
        for j in range(36):
            t = (f + (780 + 10 * j + 8.65) * MIN).value / 6e10
            visto = ((ini > t - VIGIA) & (ini <= t)).any() and ((ini > t) & (ini < t + VIGIA)).any()
            mt = (m.t0.astype("datetime64[ns]").astype("int64") / 6e10).to_numpy()
            fin = np.where(m.durmin.notna(), mt + np.minimum(m.durmin.fillna(0), 180), mt)
            if not visto or ((mt - DUDA <= t) & (fin + DUDA >= t)).any():
                continue
            out[i, j] = np.clip(np.minimum(z, t) - np.maximum(a, t - VENTANA), 0, None).sum() / VENTANA
    return out


if __name__ == "__main__":
    x = dosis()
    assert np.nanmax(x) <= 1 + 1e-9 and np.nanmin(x) >= 0
    np.save(SAL, x)
    print("SHA-256", hashlib.sha256(open(SAL, "rb").read()).hexdigest())
