"""Piezas compartidas por los guiones del frente A (S47): lectura guardada → objetos → pistas → tramos.

Nada de aquí decide la regla (eso es `seguidor.py`); sólo carga datos y los pasa por el seguidor.
"""
from __future__ import annotations

import json
import pickle
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))

import seguidor as S  # noqa: E402

DATOS = Path("D:/goes_notas/s47/A")
INTERNO = Path("D:/goes_notas/s47/interno")
RESULTADOS = Path(__file__).resolve().parent.parent / "resultados"
ORIGEN = datetime(2026, 10, 26)            # minuto 0 de todas las pistas (UTC)
VENTANAS = {"ajuste": (datetime(2026, 10, 26), datetime(2026, 11, 14)),
            "prueba": (datetime(2026, 11, 14), datetime(2026, 12, 3))}
CHILLAN = "Nevados de Chillan"
# Fuera de los controles, igual que S46: Chillán emite; Longaví y Antuco quedan a menos de 80 km de
# Chillán (su pluma puede llegarles); Villarrica desgasifica.
FUERA_DE_CONTROL = {CHILLAN, "Nevado de Longavi", "Antuco", "Villarrica"}
CUADROS_DIA_MIN = 72                        # un volcán-día cuenta si el día tiene la mitad de sus 144 cuadros


CONGELADOS = ("REGLA.md", "scripts/seguidor.py", "scripts/viento.py", "scripts/comun.py", "scripts/medir.py",
              "scripts/camaras.py", "scripts/leer_volcat.py", "resultados/poder.json", "resultados/poder_fino.json",
              "resultados/poder_camaras.json", "../CRITERIO_A.md")


def exigir_congelamiento():
    """Corta si la regla no está subida a git o cambió desde entonces. Es el candado de la prueba:
    los cuadros del 14-11 al 02-12-2026 se abren una sola vez y con la regla ya congelada."""
    import subprocess
    carpeta = Path(__file__).resolve().parent.parent
    for rel in CONGELADOS:
        f = (carpeta / rel).resolve()
        en_git = subprocess.run(["git", "ls-files", "--error-unmatch", str(f)], cwd=carpeta, capture_output=True)
        if en_git.returncode != 0:
            sys.exit(f"La prueba no se abre: {rel} todavía no está en git (falta el congelamiento).")
        sin_cambios = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", str(f)], cwd=carpeta)
        if sin_cambios.returncode != 0:
            sys.exit(f"La prueba no se abre: {rel} cambió después del congelamiento.")


def georef():
    g = json.load(open(DATOS / "georef.json", encoding="utf-8"))
    volcanes = {v["name"]: {"lat": v["lat"], "lon": v["lon"], "elev_km": v["elev"] / 1000.0} for v in g["volcanes"]}
    return S.Georef.de_coords(g["coords"]), volcanes


def minuto(t: datetime) -> float:
    return (t - ORIGEN).total_seconds() / 60.0


def hora(m: float) -> datetime:
    return ORIGEN + timedelta(minutes=float(m))


def dias(etapa):
    a, b = VENTANAS[etapa]
    return [(a + timedelta(days=k)).date() for k in range((b - a).days)]


def cargar_cuadros(etapa: str):
    """[(minuto, [Objeto...])] de la etapa y cuadros por día. Arma los objetos una vez y los guarda."""
    cache = DATOS / f"objetos_{etapa}.pkl"
    lectura = DATOS / f"lectura_{etapa}.npz"
    if cache.exists() and cache.stat().st_mtime > lectura.stat().st_mtime:
        return pickle.load(open(cache, "rb"))
    geo, _ = georef()
    z = np.load(lectura)
    tiempos = [datetime.strptime(str(t), "%Y-%m-%dT%H:%M") for t in z["tiempos"]]
    a, b = VENTANAS[etapa]
    assert all(a <= t < b for t in tiempos), "la lectura trae cuadros fuera de su ventana"
    fi = z["fi"]
    corte = np.searchsorted(fi, np.arange(len(tiempos) + 1))
    cuadros = []
    for k, t in enumerate(tiempos):
        s = slice(corte[k], corte[k + 1])
        cuadros.append((minuto(t), S.objetos_de_pixeles(z["fila"][s], z["col"][s], z["lo"][s], z["hi"][s], geo)))
    por_dia = {}
    for t in tiempos:
        por_dia[t.date()] = por_dia.get(t.date(), 0) + 1
    out = (cuadros, por_dia)
    pickle.dump(out, open(cache, "wb"))
    return out


def tramos_por_volcan(pistas, volcanes: dict, nombres=None) -> dict:
    """{volcán: [tramo...]}. Cada pista se le pasa sólo a los volcanes que tiene cerca, para no medir
    miles de pistas contra 23 cráteres."""
    cen = [(np.array([o.lat for _, o in p]), np.array([o.lon for _, o in p])) for p in pistas]
    out = {}
    for nombre in (nombres or volcanes):
        v = volcanes[nombre]
        cerca = []
        for p, (la, lo) in zip(pistas, cen):
            if len(p) < S.CUADROS_MIN:
                continue
            dn, de = S._km(la, lo, v["lat"], v["lon"])
            if np.hypot(dn, de).min() <= S.ZONA_KM + 25.0:      # margen: paralaje y largo del tramo
                cerca.append(p)
        tr = S.tramos_de_pistas(cerca, v["lat"], v["lon"], v["elev_km"])
        for t in tr:
            t["volcan"] = nombre
            t["dia"] = hora(t["t_med"]).date()
            t["pista_obj"] = cerca[t["pista"]]
        out[nombre] = tr
    return out
