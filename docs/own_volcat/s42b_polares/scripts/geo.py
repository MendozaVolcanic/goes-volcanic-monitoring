"""Paso entre lat/lon y píxel del mosaico de SLIDER jpss---southern_hemisphere (zoom 4: 16 x 16 tiles de 1000 px)."""
import numpy as np
# Ortográfica polar SOBRE ESFERA, girada 20 grados, disco de 16000 px. Sin parámetros libres: la latitud geodésica entra como si fuera esférica.
# Mediana contra la capa de costas de SLIDER en zoom 4 cerca de Chile: 1,07 px. La versión con elipsoide y ajuste libre en zoom 1 daba 3,3 px.
def a_pixel(lon, lat):
    c = 8000*np.cos(np.radians(np.asarray(lat, float))); a = np.radians(np.asarray(lon, float)+20)
    return 8000 - c*np.sin(a), 8000 + c*np.cos(a)

def local(lat, lon):
    """Matriz que pasa de píxeles (x, y) a km (este, norte) en ese punto."""
    x, y = a_pixel([lon, lon+.01, lon], [lat, lat, lat+.01]); k = np.cos(np.radians(lat))*1.1132
    return np.linalg.inv(np.array([[x[1]-x[0], x[2]-x[0]], [y[1]-y[0], y[2]-y[0]]])/np.array([k, 1.1099]))

if __name__ == "__main__":
    for n, lon, lat in [("Chillan", -71.377, -36.863), ("Pta Lavapie", -73.58, -37.15), ("Lago Laja", -71.3, -37.3),
                        ("Llanquihue", -72.8, -41.15), ("Villarrica", -71.94, -39.42), ("Nahuel Huapi", -71.5, -41.0)]:
        x, y = a_pixel(lon, lat); print(n, round(float(x)), round(float(y)), "tile r%03d c%03d" % (y//1000, x//1000))
