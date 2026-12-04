r"""V1, A1 (ID 301): ¿el exceso nocturno de 2026 en la zona del cráter tiene la forma de un corrimiento fijo?

Sólo lectura. Recalcula con las funciones de s25a_medir (sin tocarlas) el estadístico S de la zona:
  2025 (cada día sin sí mismo, como el ensayo en seco) y 2026 (base y umbral de los 62 días de 2025).
No mide ningún cuadro posterior al 24-11-2026 y no decide ningún veredicto.

Preguntas:
 1. ¿La distribución nocturna de S - U en 2026 es la de 2025 corrida en una constante (mismos cuantiles + d),
    o el exceso está sólo en la cola baja (episodios)?
 2. ¿El corrimiento está en los 11 píxeles de la zona o sólo en los que más disparan?
 3. ¿Es fijo noche a noche? (mediana por noche de S - U, 2025 contra 2026)
 4. ¿Qué tasa da D3 (mediana por noche de la fracción con disparo) si a 2025 se le SUMA un corrimiento de -0,2 K?
    (un depósito sintético de 0,2 K: ¿lo vería D3?)

Uso: python v1_a1_forma.py
"""
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
OV = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
sys.path.insert(0, os.path.join(OV, "s25a_crater", "scripts"))
import s25a_medir as Z  # noqa: E402

B, M, H24 = Z.B, Z.M, Z.H24
NOCHE = range(18, 54)        # 03:00 a 08:50 UTC
TARDE = range(90, 126)       # 15:00 a 20:50 UTC


def q(x, ps=(5, 10, 25, 50, 75, 90)):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return [round(float(np.percentile(x, p)), 3) for p in ps], len(x)


def main():
    btd25 = np.load(Z._npy("r25_btd"), mmap_mode="r")
    acm25 = np.load(Z._npy("r25_acm"))
    hay25 = np.isfinite(btd25[:, :, Z.ZONA[0]])
    est25 = Z.costumbre(acm25, hay25)
    FD25, DIN25 = Z.nubes(acm25, est25)
    G25 = FD25 <= B.G_MAX
    E125 = H24.despejada("chillan", acm25)
    USA25 = G25 & E125 & hay25
    btd25 = np.asarray(btd25)
    bctrl = Z.base(btd25, USA25, Z.CTRL)
    C25 = Z.regional(btd25, DIN25, bctrl)
    IZ = np.arange(len(Z.ZONA))
    Z25 = np.ascontiguousarray(btd25[:, :, Z.ZONA])
    BZ = np.array([Z.base(Z25, USA25, IZ, excl=d) for d in range(Z.NR)])
    SR, PR = Z.tabla_S(Z25, C25, BZ, G25)
    UL = [Z.umbral(SR, excl=d) for d in range(Z.NR)]
    nF = nE = 0
    F25 = np.zeros((Z.NR, 144), bool)
    E25 = np.zeros((Z.NR, 144), bool)
    for d in range(Z.NR):
        F, ev = Z.disparos(SR, d, UL[d], UL[d - 1] if d else None)
        F25[d], E25[d] = F, ev
        nF += int(F.sum())
        nE += int(ev.sum())
    print(f"comprobacion: seco 2025 {nF} de {nE} (s25a medir.log dice 176 de 5499)")
    U25m = np.array([[np.nan if UL[d][s] is None else UL[d][s] for s in range(144)] for d in range(Z.NR)])
    D25 = SR - U25m                                           # S - U, 2025 sin sí mismo
    U25 = Z.umbral(SR)

    est26 = np.load(Z.ESTAT26)
    btd26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_btd.npy")), np.load(Z._npy("n26_btd"))])
    acm26 = np.concatenate([np.load(os.path.join(B.TRAB, "dev_acm.npy")), np.load(os.path.join(B.TRAB, "nuevo_acm.npy"))])
    FD26, DIN26 = Z.nubes(acm26, est26)
    G26 = FD26 <= B.G_MAX
    C26 = Z.regional(btd26, DIN26, bctrl)
    bz = Z.base(Z25, USA25, IZ)
    ST, PT = Z.tabla_S(btd26[:, :, Z.ZONA], C26, bz, G26)
    CL = B.clases()
    ND = CL.shape[0]
    print("dias 2026:", ND, B.fecha(0), "a", B.fecha(ND - 1))
    U26 = np.array([np.nan if u is None else u for u in U25])[None, :].repeat(ND, 0)
    D26 = ST - U26
    F26 = np.zeros((ND, 144), bool)
    E26 = np.zeros((ND, 144), bool)
    for d in range(ND):
        F26[d], E26[d] = Z.disparos(ST, d, U25)
    noP = CL != "P"

    for nombre, SL in (("noche 03:00-08:50 UTC", NOCHE), ("tarde 15:00-20:50 UTC", TARDE)):
        sl = list(SL)
        a = D25[:, sl][E25[:, sl]]
        b = D26[:, sl][E26[:, sl] & noP[:, sl]]
        qa, na = q(a)
        qb, nb = q(b)
        print(f"\n== {nombre} ==")
        print(f"2025 (sin si mismo): n {na}  S<=U {np.mean(a <= 0):.3f}  F {F25[:, sl][E25[:, sl]].mean():.3f}")
        print(f"2026 fuera de P:     n {nb}  S<=U {np.mean(b <= 0):.3f}  F {F26[:, sl][E26[:, sl] & noP[:, sl]].mean():.3f}")
        print("cuantiles de S-U  p5, p10, p25, p50, p75, p90")
        print("  2025:", qa)
        print("  2026:", qb)
        print("  2026 - 2025:", [round(y - x, 3) for x, y in zip(qa, qb)])
        for d_ in (0.10, 0.20, 0.24, 0.30):
            print(f"  2025 con un corrimiento sintetico de -{d_:.2f} K: S<=U {np.mean(a - d_ <= 0):.3f}"
                  f"   | 2026 quitando {d_:.2f} K: S<=U {np.mean(b + d_ <= 0):.3f}")
        # por noche: mediana de S-U
        ma = [np.nanmedian(D25[d, sl][E25[d, sl]]) for d in range(Z.NR) if E25[d, sl].sum() >= 12]
        mb = [np.nanmedian(D26[d, sl][E26[d, sl] & noP[d, sl]]) for d in range(ND) if (E26[d, sl] & noP[d, sl]).sum() >= 12]
        print("mediana por franja-dia de S-U (dias con 12 o mas cuadros): p10, p25, p50, p75, p90")
        print("  2025:", q(ma, (10, 25, 50, 75, 90)))
        print("  2026:", q(mb, (10, 25, 50, 75, 90)))
        # D3 con deposito sintetico en 2025: S25 - d, misma regla de 2 cuadros seguidos
        for d_ in (0.0, 0.2, 0.24, 0.3, 0.5):
            fr = []
            for d in range(Z.NR):
                Fd, evd = Z.disparos(SR - d_, d, UL[d], UL[d - 1] if d else None)
                if evd[sl].sum() >= 12:
                    fr.append(Fd[sl][evd[sl]].mean())
            print(f"  D3 en 2025 con deposito sintetico de -{d_:.2f} K: mediana por noche de la fraccion con disparo "
                  f"{np.median(fr):.3f} (n {len(fr)}); tasa global "
                  f"{np.mean([x for x in fr]):.3f}")
        fr26 = [F26[d, sl][E26[d, sl] & noP[d, sl]].mean() for d in range(ND) if (E26[d, sl] & noP[d, sl]).sum() >= 12]
        print(f"  D3 en 2026 (percentil 5 de S25a, fuera de P): mediana {np.median(fr26):.3f} (n {len(fr26)})")

    # por pixel: anomalia A de cada pixel de la zona, cuadros con compuerta y despejada
    A25 = Z25 - BZ - C25                                      # (62,144,11) sin si mismo
    A26 = btd26[:, :, Z.ZONA] - bz[None] - C26
    E126 = H24.despejada("chillan", acm26)
    print("\n== mediana de A por pixel de la zona (cuadros con compuerta y despejada) ==")
    print("pixel(fila,col)  noche25  noche26  tarde25  tarde26   (n noche26)")
    for j, p in enumerate(Z.ZONA):
        v = []
        for A, G, E, nop in ((A25, G25, E125, None), (A26, G26, E126, noP)):
            for SL in (NOCHE, TARDE):
                sl = list(SL)
                m = G[:, sl] & E[:, sl]
                if nop is not None:
                    m = m & nop[:, sl]
                x = A[:, sl, j][m]
                v.append((float(np.nanmedian(x)), int(np.isfinite(x).sum())))
        print(f"  ({p // M.NX},{p % M.NX})   {v[0][0]:+.3f}   {v[2][0]:+.3f}   {v[1][0]:+.3f}   {v[3][0]:+.3f}   ({v[2][1]})")
    for nombre, SL in (("noche", NOCHE), ("tarde", TARDE)):
        sl = list(SL)
        m = G26[:, sl] & E126[:, sl] & noP[:, sl]
        x = A26[:, sl, :][m]
        print(f"mediana de A de los 11 pixeles juntos, 2026 {nombre}: {np.nanmedian(x):+.3f} (n cuadros {int(m.sum())})")
        m5 = G25[:, sl] & E125[:, sl]
        print(f"   idem 2025 sin si mismo: {np.nanmedian(A25[:, sl, :][m5]):+.3f} (n cuadros {int(m5.sum())})")


if __name__ == "__main__":
    main()
