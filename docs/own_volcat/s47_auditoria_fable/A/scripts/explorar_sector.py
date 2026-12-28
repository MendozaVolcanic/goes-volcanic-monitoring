"""Exploración del ajuste (frente A, S47): de TODOS los objetos del sector que se mueven, ¿cuántos van con
el viento GFS de su altura? No es parte de la regla ni de la prueba. Sirve para saber si "moverse con el
viento" es algo que cualquier objeto de VOLCAT hace solo (no lo es) y si hay con qué calibrar tolerancias.

Cada pista se mide respecto de su propio primer centroide, sin zona de volcán y sin piso de cráter.

Uso, desde la raíz del repositorio (sólo ajuste):
  python docs/own_volcat/s47_auditoria_fable/A/scripts/explorar_sector.py
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))

import comun as C  # noqa: E402
import seguidor as S  # noqa: E402
from viento import Viento, rumbo_rapidez  # noqa: E402

if __name__ == "__main__":
    cuadros, _ = C.cargar_cuadros("ajuste")
    viento = Viento.cargar()
    pistas = S.enlazar(cuadros)
    S.ZONA_KM = 1e9                      # sin zona: se miran todos los tramos del mapa
    filas = []
    for p in pistas:
        if len(p) < S.CUADROS_MIN:
            continue
        o = p[0][1]
        for t in S.tramos_de_pistas([p], o.lat, o.lon, -S.SOBRE_CRATER_KM):
            if not t["evaluable"]:
                continue
            lat = o.lat + t["norte_km"] / S.KM_GRADO
            lon = o.lon + t["este_km"] / (S.KM_GRADO * math.cos(math.radians(o.lat)))
            w = viento.en(lat, lon, t["h_trabajo_km"], C.hora(t["t_med"]))
            rw, vw = rumbo_rapidez(*w)
            filas.append((C.hora(t["t_med"]).toordinal(), t["h_volcat_km"], t["n_px"], vw,
                          abs((t["rumbo"] - rw + 180) % 360 - 180), t["rapidez_ms"] / vw, S.va_con_el_viento(t, w)))
    a = np.array(filas, float)
    lineas = [f"Ajuste, todo el sector: {len(pistas)} pistas, {len(a)} tramos que se mueven, en {len(set(a[:, 0]))} días."]

    def fila(nombre, m):
        if m.sum():
            lineas.append(f"  {nombre:22s} n = {int(m.sum()):3d} | rumbo a 45° o menos del viento: {(a[m, 4] <= 45).mean():4.0%}"
                          f" | rapidez entre 0,4 y 2 veces: {((a[m, 5] >= .4) & (a[m, 5] <= 2)).mean():4.0%}"
                          f" | van con el viento: {a[m, 6].mean():4.0%} | mediana de rapidez objeto/viento: {np.median(a[m, 5]):.2f}")
    fila("todos", np.ones(len(a), bool))
    fila("VOLCAT bajo 5 km", a[:, 1] < 5)
    fila("VOLCAT de 5 a 8 km", (a[:, 1] >= 5) & (a[:, 1] < 8))
    fila("VOLCAT sobre 8 km", a[:, 1] >= 8)
    fila("hasta 30 píxeles", a[:, 2] <= 30)
    fila("más de 30 píxeles", a[:, 2] > 30)
    por_dia = [a[a[:, 0] == d, 6].mean() for d in np.unique(a[:, 0])]
    lineas.append(f"  días en que algún tramo va con el viento: {sum(x > 0 for x in por_dia)} de {len(por_dia)}")
    # Cuadros con algún píxel de VOLCAT cerca de Chillán, por radio (posición aparente, sin corregir paralaje).
    geo, volcanes = C.georef()
    z = np.load(C.DATOS / "lectura_ajuste.npz")
    ch = volcanes[C.CHILLAN]
    lat, lon = geo.latlon(z["fila"].astype(float), z["col"].astype(float))
    dn, de = S._km(lat, lon, ch["lat"], ch["lon"])
    dist = np.hypot(dn, de)
    for radio in (10, 30, 60):
        k = np.unique(z["fi"][dist <= radio])
        lineas.append(f"  píxeles a {radio} km o menos de Chillán: {len(k)} cuadros en {len({str(z['tiempos'][i])[:10] for i in k})} días")
    print("\n".join(lineas))
    open(C.RESULTADOS / "explorar_sector_ajuste.txt", "w", encoding="utf-8").write("\n".join(lineas) + "\n")
