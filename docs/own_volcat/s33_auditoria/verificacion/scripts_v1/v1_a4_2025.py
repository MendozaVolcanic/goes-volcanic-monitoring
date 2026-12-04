"""V1, A4 (ID 403): disparos del anillo en 2025 por dia y mitad del dia UTC, con su tajada.
Recalcula los 138 disparos de 2025 con las funciones de s31d_medir (sin llamar a medir(), que escribe resultados):
solo lectura. Comprueba que las cuentas por tajada sean las de REPRO."""
import collections, os, sys
import numpy as np
OV = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(OV, "s31d_sesgo_se", "scripts"))
import s31d_medir as X
S, B = X.S, X.B
B.PCT_U = X.P_STAR
D = S.Detector(ref="2025", con_blanco=False)
disp = X.disparos_anio(D.SR, D.KR, D.DIASR, lambda d: D.umbral(d)[0])
cuenta = {int(a): int(b) for a, b in zip(*np.unique([k for *_, k in disp], return_counts=True))}
print("disparos", len(disp), "reproduce REPRO:", cuenta == X.REPRO)
por = collections.defaultdict(list)
for d, s, k in disp:
    por[(d, "12a24" if s >= 72 else "00a12")].append((s, k))
for m in ("12a24", "00a12"):
    print("==", m, "==")
    tot = se = nd = todo = nada = 0
    for (d, mm), v in sorted(por.items()):
        if mm != m:
            continue
        ks = collections.Counter(k for _, k in v)
        nse = sum(n for k, n in ks.items() if k in X.SE)
        tot += len(v); se += nse; nd += 1; todo += nse == len(v); nada += nse == 0
        s0, s1 = min(s for s, _ in v), max(s for s, _ in v)
        print(f"  dia {d:2d} ({(X.T0 + X.timedelta(days=int(d))):%Y-%m-%d}): {len(v):2d} disparos, {s0 // 6:02d}:{s0 % 6}0 a {s1 // 6:02d}:{s1 % 6}0; tajadas {dict(ks)}; SE {nse}")
    print(f"  total {se} de {tot} al SE; dias {nd}; dias con todo al SE {todo}; dias con nada al SE {nada}")
