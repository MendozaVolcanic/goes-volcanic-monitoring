"""Paso 0 del frente A (S47): leer los PNG Ash_Height de VOLCAT a un archivo intermedio liviano.

Por qué existe. Clasificar el color de cada PNG es lo caro (unos segundos por cuadro) y no depende
de la regla. Se hace una vez y se guarda sólo lo que VOLCAT pintó: fila, columna y bloque de altura
de cada píxel con color de la barra. El seguidor y todas las pruebas leen ese archivo, no los PNG.

Candado de la prueba. Los cuadros del 14-11 al 02-12-2026 son la prueba que se mide una sola vez.
Este guion sólo los abre con `--etapa prueba`, y se niega si la regla no está subida a git o cambió
después (`comun.exigir_congelamiento`). Además exige la lectura del ajuste: de ahí salen la máscara de
lo fijo y la paleta, que NO se recalculan con la prueba.

Uso, desde la raíz del repositorio:
  python docs/own_volcat/s47_auditoria_fable/A/scripts/leer_volcat.py --etapa ajuste
  python docs/own_volcat/s47_auditoria_fable/A/scripts/leer_volcat.py --etapa prueba   (sólo etapa 2)

Salida en D:/goes_notas/s47/A/: lectura_<etapa>.npz y, del ajuste, fijo_y_paleta.npz.
Los PNG son de SSEC/CIMSS y quedan sólo en disco; al repositorio no va ninguno.
"""
import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, os.getcwd())

SECTOR = "Chile_Central_2_km"
CARPETAS = [f"D:/goes_notas/{d}/{SECTOR}/frames"
            for d in ("s22/volcat_png", "s23/volcat_png", "s32/s32c/volcat")]
SALIDA = Path("D:/goes_notas/s47/A")
# Ventanas en UTC, [inicio, fin): fijadas por CRITERIO_A.md.
VENTANAS = {"ajuste": (datetime(2026, 10, 26), datetime(2026, 11, 14)),
            "prueba": (datetime(2026, 11, 14), datetime(2026, 12, 3))}


def cuadros(etapa):
    """(hora, ruta) de los cuadros de la etapa, ordenados. La fecha sale del NOMBRE del archivo:
    ningún PNG fuera de la ventana llega a abrirse."""
    ini, fin = VENTANAS[etapa]
    d = {}
    for c in CARPETAS:
        for p in Path(c).glob("*-30.png"):
            t = datetime.strptime(p.stem, "%Y-%m-%d_%H-%M-%S")
            if ini <= t < fin:
                d.setdefault(t, p)
    return sorted(d.items())


def leer(etapa):
    from PIL import Image
    from src.process.volcat_colorbar import MAP_FRAC, _saturation, classify_pixels, palette_bins

    F = cuadros(etapa)
    assert all(VENTANAS[etapa][0] <= t < VENTANAS[etapa][1] for t, _ in F)
    fp = SALIDA / "fijo_y_paleta.npz"
    if etapa == "ajuste":
        # Lo fijo del mapa (bordes, costas, textos) tiene color en casi todos los cuadros: se saca
        # de 15 cuadros repartidos en el AJUSTE y se congela. La paleta, del primer cuadro.
        base = [np.asarray(Image.open(p).convert("RGB")) for _, p in F[::max(1, len(F) // 15)]]
        hm = int(MAP_FRAC * base[0].shape[0])
        fijo = np.mean([_saturation(b[:hm].astype(float)) >= .2 for b in base], 0) > .5
        bins = palette_bins(base[0][hm:].astype(float))
        np.savez_compressed(fp, fijo=fijo, hm=hm,
                            rgb=np.array([b["rgb"] for b in bins]),
                            lo=np.array([b["lo_km"] for b in bins]),
                            hi=np.array([b["hi_km"] for b in bins]))
    elif not fp.exists():
        sys.exit("Falta la lectura del ajuste: la prueba usa su máscara y su paleta congeladas.")
    z = np.load(fp)
    fijo, hm = z["fijo"], int(z["hm"])
    bins = [{"rgb": r, "lo_km": int(a), "hi_km": int(b)} for r, a, b in zip(z["rgb"], z["lo"], z["hi"])]

    tiempos, errores, fi, fila, col, lo, hi, alfa = [], [], [], [], [], [], [], []
    for t, p in F:
        try:
            a = np.asarray(Image.open(p).convert("RGB")).astype(float)
            if a.shape[0] * MAP_FRAC < hm or a.shape[1] != fijo.shape[1]:
                raise ValueError(f"tamaño distinto {a.shape}")
        except Exception as e:  # un PNG ilegible es un hueco, no un cuadro vacío
            errores.append(f"{t:%Y-%m-%dT%H:%M} {type(e).__name__}: {e}")
            continue
        k = len(tiempos)
        tiempos.append(t.strftime("%Y-%m-%dT%H:%M"))
        m = a[:hm]
        cand = (_saturation(m) >= .2) & ~fijo
        if not cand.any():
            continue
        c = classify_pixels(m[cand], bins)
        y, x = np.nonzero(cand)
        ok = c["ok"]
        fi.append(np.full(ok.sum(), k)); fila.append(y[ok]); col.append(x[ok])
        lo.append(c["lo_km"][ok]); hi.append(c["hi_km"][ok]); alfa.append(c["alpha"][ok])
        if k % 200 == 0:
            print(k, "de", len(F), t, flush=True)
    cat = lambda v, tipo: np.concatenate(v).astype(tipo) if v else np.zeros(0, tipo)
    np.savez_compressed(SALIDA / f"lectura_{etapa}.npz", tiempos=np.array(tiempos),
                        errores=np.array(errores), alto=hm, ancho=fijo.shape[1],
                        fi=cat(fi, np.int32), fila=cat(fila, np.int16), col=cat(col, np.int16),
                        lo=cat(lo, np.int8), hi=cat(hi, np.int8), alfa=cat(alfa, np.float32))
    print("cuadros leídos", len(tiempos), "ilegibles", len(errores), "píxeles con color", sum(map(len, fila)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--etapa", choices=("ajuste", "prueba"), required=True)
    etapa = ap.parse_args().etapa
    if etapa == "prueba":
        sys.path.insert(0, str(Path(__file__).parent))
        import comun
        comun.exigir_congelamiento()
    leer(etapa)
