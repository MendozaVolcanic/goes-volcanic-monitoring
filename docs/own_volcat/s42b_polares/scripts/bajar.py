"""Bajador de SLIDER: 4 a la vez, plazos cortos, reanuda (no repite lo que ya está en disco).

Uso: python bajar.py lista.txt CARPETA   (lista: ruta relativa a la raíz de SLIDER, una por línea)
Un 404 se anota en CARPETA/_404.txt: es respuesta del servidor, no falla de red. Lo que falla por red queda pendiente
y el programa lo dice; se corre de nuevo.
"""
import sys, time, pathlib, concurrent.futures as cf
import requests

RAIZ = "https://slider.cira.colostate.edu/"
PRESUPUESTO_S = 55


def bajar(ruta, dest, fin):
    f = dest / ruta.replace("/", "__")
    if f.exists() and f.stat().st_size > 0:
        return ruta, "en disco"
    err = "sin tiempo"
    while time.time() < fin:
        try:
            r = requests.get(RAIZ + ruta, timeout=(5, 15))
            if r.status_code == 404:
                return ruta, "404"
            if r.ok and r.content:
                tmp = f.with_suffix(f.suffix + ".parcial")
                tmp.write_bytes(r.content)
                tmp.replace(f)
                return ruta, "ok"
            err = str(r.status_code)
        except requests.RequestException as e:
            err = type(e).__name__
        time.sleep(1)
    return ruta, "PENDIENTE " + err


if __name__ == "__main__":
    rutas = [x.strip() for x in open(sys.argv[1]) if x.strip()]
    dest = pathlib.Path(sys.argv[2]); dest.mkdir(parents=True, exist_ok=True)
    fin = time.time() + PRESUPUESTO_S
    with cf.ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda r: bajar(r, dest, fin), rutas))
    with open(dest / "_404.txt", "a") as g:
        g.writelines(r + "\n" for r, e in res if e == "404")
    for r, e in res:
        if e not in ("ok", "en disco"):
            print(e, r)
    print({k: sum(e.split()[0] == k for _, e in res) for k in ("ok", "en", "404", "PENDIENTE")})
