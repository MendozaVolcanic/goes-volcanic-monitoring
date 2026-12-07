r"""S36c: tabla de óptica de Mie por banda del ABI para cada juego de partículas (criterio §2, enmienda 2).

Juegos: ceniza con σg 1,5 y 2,096 (e^0,74, ATBD VolAsh 2012 p. 51) y radio efectivo 3 µm (principal), 1, 2 y 5 µm;
agua líquida 10 µm σg 1,5; hielo 20 µm σg 1,5 (sensibilidad). 10 números de onda por banda, repartidos en el tramo de
la SRF del ABI FM4. Guarda un npz por (juego, banda) en D:\goes_notas\s36\s36c\optica.
Uso: python -I s36c_optica_tabla.py [nproc]
"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
OPT = r"D:\goes_notas\s36\s36c\optica"
SG_REF = float(np.exp(0.74))
JUEGOS = [("ceniza", re_, sg) for sg in (1.5, SG_REF) for re_ in (3.0, 1.0, 2.0, 5.0)] + \
         [("agua", 10.0, 1.5), ("hielo", 20.0, 1.5)]
NPB = 10


def nombre(esp, re_, sg, b):
    return os.path.join(OPT, f"{esp}_re{re_:g}_sg{sg:.3f}_C{b}.npz")


def nus_banda(b):
    import s36c_rt as S
    a = np.loadtxt(S.SRF_ARCH[b])
    return np.linspace(a[:, 0].min(), a[:, 0].max(), NPB)


def tarea(esp, re_, sg, b):
    import s36c_optica as O
    out = nombre(esp, re_, sg, b)
    if os.path.exists(out):
        return out, 0.0
    t = time.time()
    op = O.optica(esp, re_, sg, nus_banda(b), fase=True)
    np.savez(out, **op)
    return out, time.time() - t


if __name__ == "__main__":
    os.makedirs(OPT, exist_ok=True)
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    tareas = [(e, r, s, b) for (e, r, s) in JUEGOS for b in (11, 13, 14, 15)]
    with ProcessPoolExecutor(n) as ex:
        fut = [ex.submit(tarea, *t) for t in tareas]
        for f in as_completed(fut):
            print(*f.result(), flush=True)
    print("FIN", flush=True)
