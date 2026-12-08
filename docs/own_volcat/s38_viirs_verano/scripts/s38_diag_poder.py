"""Diagnóstico: ¿por qué el poder de verano cae? Compara primavera 2025 y verano A con el mismo código."""
import sys
import numpy as np

sys.path.insert(0, sys.argv[1])
import s38_medir as S  # noqa: E402

N = 33
for modo, w in (("primavera", "2025"), ("verano", "A")):
    S.usar(modo)
    Mx, Fm, dias = S.F.matriz_t2("chillan", w, np.random.default_rng(1))
    filas = np.flatnonzero(np.isfinite(Mx).any(1))
    d = np.diag(Fm)
    off = Fm[np.ix_(filas, filas)].copy()
    np.fill_diagonal(off, np.nan)
    print(modo, "filas", len(filas), "diag finitas", int(np.isfinite(np.diag(Mx)).sum()),
          "F diag", round(float(np.nanmean(d)), 3), "F fuera diag", round(float(np.nanmean(off)), 3),
          "frac celdas Mx finitas", round(float(np.isfinite(Mx[np.ix_(filas, filas)]).mean()), 3), flush=True)
    rng = np.random.default_rng(0)
    for dl in (1.0,):
        Md = Mx - dl * np.nan_to_num(Fm)
        Md[~np.isfinite(Mx)] = np.nan
        hits = 0
        for b in range(300):
            fb = rng.choice(filas, size=N, replace=True)
            _, pb, _ = S.M.prueba(Md[np.ix_(fb, fb)], 1000, rng, np.arange(N))
            hits += pb <= 0.05
        print(modo, "poder n33 d1.0 (300 x 1000)", hits / 300, flush=True)
