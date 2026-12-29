"""Pruebas del seguidor de objetos VOLCAT (frente A, S47). Se escribieron ANTES que el seguidor.

Qué fijan, en palabras:
- un objeto sintético que sale del cráter y viaja con un viento conocido tiene que dar ese rumbo,
  esa rapidez y esa hora de salida, y cumplir la regla;
- uno fijo y uno que crece en su sitio NO cumplen (el movimiento no dice nada de ellos);
- una nube que cruza sobre el cráter viniendo de otra parte NO cumple (no salió de ahí);
- uno que se aleja del cráter contra el viento NO cumple.

Correr, desde la raíz del repositorio:
  python -m pytest docs/own_volcat/s47_auditoria_fable/A/scripts/test_seguidor.py -q
"""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parent))

import seguidor as S  # noqa: E402
import sintetico as X  # noqa: E402
from viento import Viento, rumbo_rapidez  # noqa: E402

CHILLAN = dict(lat=-36.86, lon=-71.38, elev_km=3.212)
GEO = S.Georef.de_coords(X.COORDS_CHILE_CENTRAL)


def _evaluar(cuadros, viento_uv, volcan=CHILLAN):
    """Sigue los cuadros y evalúa cada tramo con un viento constante (u, v) en m/s."""
    pistas = S.enlazar(cuadros)
    tramos = S.tramos_de_pistas(pistas, volcan["lat"], volcan["lon"], volcan["elev_km"])
    return [S.evaluar_tramo(t, viento_uv) for t in tramos]


# ── Geometría ────────────────────────────────────────────────────────────────

def test_georef_ida_y_vuelta_y_tamano_del_pixel():
    f, c = GEO.pixel(-36.86, -71.38)
    assert (round(f), round(c)) == (286, 480)          # mismo píxel que volcat_deteccion.georef_pixel
    lat, lon = GEO.latlon(f, c)
    assert abs(lat + 36.86) < 1e-9 and abs(lon + 71.38) < 1e-9
    assert abs(GEO.px_km - 2.2486) < 1e-3


def test_paralaje_en_chillan_corre_el_objeto_hacia_el_sur():
    # GOES-19 está en 75,2° O sobre el ecuador: un objeto alto se ve más lejos del satélite, o sea al sur.
    dn, de = S.paralaje_km(-36.86, -71.38, 5.0)
    assert -5.2 < dn < -4.2          # ~0,93 km por km de altura
    assert 0.2 < de < 1.0            # y un poco al este, porque Chillán queda al este de 75,2° O
    assert S.paralaje_km(-36.86, -71.38, 0.0) == (0.0, 0.0)


def test_rumbo_y_rapidez_del_viento():
    r, v = rumbo_rapidez(10.0, 0.0)      # u hacia el este
    assert abs(r - 90) < 1e-9 and abs(v - 10) < 1e-9
    r, v = rumbo_rapidez(0.0, -5.0)      # v hacia el sur
    assert abs(r - 180) < 1e-9 and abs(v - 5) < 1e-9


# ── El caso que debe cumplir ─────────────────────────────────────────────────

@pytest.mark.parametrize("rumbo,rapidez,h", [(60.0, 8.0, 4.5), (135.0, 12.0, 5.5), (350.0, 5.0, 3.5),
                                             (250.0, 15.0, 7.0)])
def test_objeto_que_viaja_con_el_viento_da_rumbo_rapidez_y_hora_de_salida(rumbo, rapidez, h):
    u, v = X.uv(rumbo, rapidez)
    cuadros = X.escena(GEO, CHILLAN, [X.Bocanada(salida_min=60.0, u=u, v=v, h_km=h, radio_km=3.0)],
                       minutos=range(0, 200, 10))
    res = _evaluar(cuadros, (u, v))
    cumplen = [r for r in res if r["cumple"]]
    assert cumplen, [r["motivo"] for r in res]
    for r in cumplen:
        dif = abs((r["rumbo"] - rumbo + 180) % 360 - 180)
        assert dif < 8, (r["rumbo"], rumbo)
        assert abs(r["rapidez_ms"] / rapidez - 1) < 0.12
        assert abs(r["salida_min"] - 60.0) < 10          # un cuadro de 10 minutos


def test_la_hora_de_salida_usa_la_correccion_de_paralaje():
    # Sin corregir, un objeto a 8 km de altura se ve 7 km al sur; con viento hacia el norte a 6 m/s la
    # hora de salida saldría ~20 min tarde. Corregida, queda dentro de un cuadro.
    u, v = X.uv(0.0, 6.0)
    cuadros = X.escena(GEO, CHILLAN, [X.Bocanada(salida_min=30.0, u=u, v=v, h_km=8.0, radio_km=3.0)],
                       minutos=range(0, 160, 10))
    cumplen = [r for r in _evaluar(cuadros, (u, v)) if r["cumple"]]
    assert cumplen
    assert all(abs(r["salida_min"] - 30.0) < 10 for r in cumplen)


def test_aguanta_un_cuadro_perdido():
    u, v = X.uv(90.0, 9.0)
    minutos = [m for m in range(0, 160, 10) if m != 80]
    cuadros = X.escena(GEO, CHILLAN, [X.Bocanada(salida_min=40.0, u=u, v=v, h_km=4.5, radio_km=3.0)], minutos)
    assert any(r["cumple"] for r in _evaluar(cuadros, (u, v)))
    assert len(S.enlazar(cuadros)) == 1      # sigue siendo una sola pista


# ── Los casos que NO deben cumplir ───────────────────────────────────────────

def test_objeto_fijo_no_cumple():
    cuadros = X.escena(GEO, CHILLAN, [X.Fijo(norte_km=-8.0, este_km=5.0, h_km=3.5, radio_km=3.0)],
                       minutos=range(0, 200, 10))
    res = _evaluar(cuadros, X.uv(60.0, 8.0))
    assert res and not any(r["cumple"] for r in res)
    assert all(r["motivo"] == "sin_movimiento" for r in res)


def test_objeto_que_crece_en_su_sitio_no_cumple():
    cuadros = X.escena(GEO, CHILLAN, [X.Fijo(norte_km=-4.0, este_km=3.0, h_km=3.5, radio_km=2.0,
                                             crece_km_min=0.12)], minutos=range(0, 200, 10))
    res = _evaluar(cuadros, X.uv(60.0, 8.0))
    assert res and not any(r["cumple"] for r in res)
    assert all(r["motivo"] == "sin_movimiento" for r in res)


def test_objeto_que_parpadea_en_su_sitio_no_cumple():
    # La máscara de VOLCAT cambia de tamaño entre cuadros: el centroide salta sin que nada viaje.
    rng = np.random.default_rng(7)
    cuadros = X.escena(GEO, CHILLAN, [X.Fijo(norte_km=-6.0, este_km=4.0, h_km=3.5, radio_km=5.0,
                                             parpadeo=0.5)], minutos=range(0, 400, 10), rng=rng)
    res = _evaluar(cuadros, X.uv(135.0, 6.0))
    assert not any(r["cumple"] for r in res)


def test_nube_que_cruza_sobre_el_crater_viniendo_de_fuera_no_cumple():
    # Viaja con el viento y pasa por el cráter, pero ya existía 40 km viento arriba.
    u, v = X.uv(90.0, 10.0)
    nube = X.Bocanada(salida_min=70.0, u=u, v=v, h_km=4.5, radio_km=3.0, desde_min=0.0)
    cuadros = X.escena(GEO, CHILLAN, [nube], minutos=range(0, 200, 10))
    res = _evaluar(cuadros, (u, v))
    assert res and not any(r["cumple"] for r in res)
    assert any(r["motivo"] == "no_sale_del_crater" for r in res)


def test_nube_que_nace_lejos_y_viaja_con_el_viento_no_cumple():
    # Aparece 25 km al norte del cráter y se va con el viento: su recorrido hacia atrás no pasa por él.
    u, v = X.uv(90.0, 10.0)
    nube = X.Bocanada(salida_min=70.0, u=u, v=v, h_km=4.5, radio_km=3.0, corrido_norte_km=25.0)
    cuadros = X.escena(GEO, CHILLAN, [nube], minutos=range(0, 130, 10))
    res = _evaluar(cuadros, (u, v))
    assert res and not any(r["cumple"] for r in res)
    assert any(r["motivo"] == "no_sale_del_crater" for r in res)


def test_objeto_grande_que_se_acerca_al_crater_no_cumple():
    # Viene con el viento, su borde ya toca el disco del cráter, y se disipa al llegar: llegó, no salió.
    u, v = X.uv(90.0, 8.0)
    nube = X.Bocanada(salida_min=60.0, u=u, v=v, h_km=4.5, radio_km=12.0, desde_min=20.0, hasta_min=60.0)
    cuadros = X.escena(GEO, CHILLAN, [nube], minutos=range(0, 100, 10))
    res = _evaluar(cuadros, (u, v))
    assert any(r["evaluable"] for r in res)
    assert not any(r["cumple"] for r in res)


def test_objeto_que_salta_una_vez_no_cumple():
    # Quieto 40 min, aparece 10 km más allá y se queda: un brinco de la máscara, no un viaje.
    a = X.Fijo(norte_km=0.0, este_km=2.0, h_km=3.5, radio_km=3.0, hasta_min=45.0)
    b = X.Fijo(norte_km=0.0, este_km=12.0, h_km=3.5, radio_km=3.0, desde_min=45.0)
    cuadros = X.escena(GEO, CHILLAN, [a, b], minutos=range(0, 100, 10))
    assert len(S.enlazar(cuadros)) == 1
    res = _evaluar(cuadros, X.uv(90.0, 6.0))
    assert res and all(r["motivo"] == "sin_movimiento" for r in res)


def test_objeto_que_se_aleja_contra_el_viento_no_cumple():
    u, v = X.uv(60.0, 8.0)
    cuadros = X.escena(GEO, CHILLAN, [X.Bocanada(salida_min=60.0, u=u, v=v, h_km=4.5, radio_km=3.0)],
                       minutos=range(0, 200, 10))
    for otro in (X.uv(240.0, 8.0), X.uv(150.0, 8.0), X.uv(60.0, 30.0), X.uv(60.0, 2.0)):
        res = _evaluar(cuadros, otro)
        assert res and not any(r["cumple"] for r in res)
        assert all(r["motivo"] in ("no_va_con_el_viento", "sin_movimiento") for r in res)


def _camino(puntos, viento):
    cuadros = X.escena(GEO, CHILLAN, [X.Camino(puntos=puntos, h_km=4.5, radio_km=3.0)], minutos=sorted(puntos))
    return _evaluar(cuadros, viento)


def test_camino_parejo_cumple_y_sirve_de_control_de_los_tres_siguientes():
    res = _camino({0: (0, 0), 10: (0, 4), 20: (0, 8), 30: (0, 12)}, X.uv(90.0, 6.5))
    assert len(res) == 1 and res[0]["cumple"]


def test_avance_en_zigzag_hacia_los_lados_no_cumple():
    # Avanza al este 4 km por cuadro, pero brinca 4 km al norte y al sur: no es una recta.
    res = _camino({0: (4, 0), 10: (-4, 4), 20: (4, 8), 30: (-4, 12)}, X.uv(90.0, 6.5))
    assert res and all(r["motivo"] == "sin_movimiento" for r in res)


def _pista_exacta(puntos, h_km=4.5):
    """Pista con centroides exactos (sin pasar por la grilla), ya corridos por el paralaje."""
    dn, de = S.paralaje_km(CHILLAN["lat"], CHILLAN["lon"], h_km)
    pista = []
    for m, (n, e) in sorted(puntos.items()):
        lat = CHILLAN["lat"] + (n + dn) / S.KM_GRADO
        lon = CHILLAN["lon"] + (e + de) / (S.KM_GRADO * math.cos(math.radians(CHILLAN["lat"])))
        pista.append((float(m), S.Objeto(n=4, lat=lat, lon=lon, area_km2=16.0, h_km=h_km,
                                         lats=np.array([lat]), lons=np.array([lon]))))
    return pista


def _tramos_exactos(puntos, h_km=4.5):
    return S.tramos_de_pistas([_pista_exacta(puntos, h_km)], CHILLAN["lat"], CHILLAN["lon"], CHILLAN["elev_km"])


def test_avance_con_retroceso_no_cumple():
    # 6 km adelante, 2 atrás, 6 adelante: el centroide de una máscara que cambia, no un objeto que viaja.
    (t,) = _tramos_exactos({0: (0, 0), 10: (0, 6), 20: (0, 4), 30: (0, 10)})
    assert t["evaluable"] is False and t["motivo"] == "sin_movimiento"
    (t,) = _tramos_exactos({0: (0, 0), 10: (0, 4), 20: (0, 6), 30: (0, 10)})    # el mismo avance, sin retroceso
    assert t["evaluable"] is True


def test_el_avance_minimo_son_seis_km_en_el_tramo():
    (t,) = _tramos_exactos({0: (0, 0), 10: (0, 1.8), 20: (0, 3.6), 30: (0, 5.4)})
    assert t["motivo"] == "sin_movimiento"
    (t,) = _tramos_exactos({0: (0, 0), 10: (0, 2.2), 20: (0, 4.4), 30: (0, 6.6)})
    assert t["evaluable"] and abs(t["rumbo"] - 90) < 1e-6 and abs(t["rapidez_ms"] - 3.667) < 0.01
    assert abs(t["salida_min"]) < 1e-6 and t["paso_crater_km"] < 1e-6


def test_solo_se_juzgan_tramos_a_cuarenta_km_o_menos_del_crater():
    tr = _tramos_exactos({m: (0, 0.5 * m) for m in range(0, 200, 10)})      # 8,3 m/s hacia el este
    assert tr and all(math.hypot(t["norte_km"], t["este_km"]) <= S.ZONA_KM for t in tr)
    assert max(t["t_fin"] for t in tr) <= 100                               # a los 100 min va a 50 km


def test_la_altura_de_trabajo_no_baja_del_crater():
    # VOLCAT a veces da 1 a 2 km en Chillán, cuya cumbre está a 3,2 km: se usa la cota más 0,5 km.
    (t,) = _tramos_exactos({0: (0, 0), 10: (0, 4), 20: (0, 8), 30: (0, 12)}, h_km=1.5)
    assert abs(t["h_trabajo_km"] - (CHILLAN["elev_km"] + S.SOBRE_CRATER_KM)) < 1e-9
    assert t["h_volcat_km"] == 1.5


def test_tramo_necesita_cuatro_cuadros_seguidos():
    # Con un cuadro perdido en medio quedan tres: la pista sigue, pero ese tramo no se juzga.
    res = _camino({0: (0, 0), 10: (0, 4), 30: (0, 12)}, X.uv(90.0, 6.5))
    assert res == []


def test_pluma_anclada_que_se_alarga_da_el_rumbo_y_la_mitad_de_la_rapidez():
    # La cola sigue en el cráter y la cabeza viaja con el viento: el centroide avanza a la mitad. Por eso
    # la regla acepta desde 0,4 veces el viento. La hora de salida sigue siendo la del inicio.
    u, v = X.uv(120.0, 10.0)
    cuadros = X.escena(GEO, CHILLAN, [X.Anclada(salida_min=30.0, u=u, v=v, h_km=3.5)], minutos=range(0, 110, 10))
    res = _evaluar(cuadros, (u, v))
    cumplen = [r for r in res if r["cumple"]]
    assert cumplen
    for r in cumplen:
        assert abs((r["rumbo"] - 120.0 + 180) % 360 - 180) < 10
        assert 0.4 < r["rapidez_ms"] / 10.0 < 0.6
        assert abs(r["salida_min"] - 30.0) <= 15


def test_tolerancias_de_rumbo_y_rapidez():
    tramo = dict(rumbo=90.0, rapidez_ms=6.0)
    assert S.va_con_el_viento(tramo, X.uv(90.0, 6.0))
    assert S.va_con_el_viento(tramo, X.uv(134.0, 6.0)) and not S.va_con_el_viento(tramo, X.uv(136.0, 6.0))
    assert S.va_con_el_viento(tramo, X.uv(46.0, 6.0)) and not S.va_con_el_viento(tramo, X.uv(44.0, 6.0))
    assert S.va_con_el_viento(tramo, X.uv(90.0, 14.9)) and not S.va_con_el_viento(tramo, X.uv(90.0, 15.1))   # 0,4
    assert S.va_con_el_viento(tramo, X.uv(90.0, 3.05)) and not S.va_con_el_viento(tramo, X.uv(90.0, 2.95))   # 2
    assert not S.va_con_el_viento(tramo, None) and not S.va_con_el_viento(tramo, (0.0, 0.0))


def test_sistema_extenso_no_es_evaluable():
    u, v = X.uv(90.0, 10.0)
    cuadros = X.escena(GEO, CHILLAN, [X.Bocanada(salida_min=60.0, u=u, v=v, h_km=9.0, radio_km=30.0)],
                       minutos=range(0, 200, 10))
    res = _evaluar(cuadros, (u, v))
    assert not any(r["cumple"] for r in res)


# ── Enlace entre cuadros ─────────────────────────────────────────────────────

def test_dos_objetos_a_la_vez_no_se_cruzan():
    u, v = X.uv(90.0, 9.0)
    viaja = X.Bocanada(salida_min=20.0, u=u, v=v, h_km=4.5, radio_km=3.0)
    fijo = X.Fijo(norte_km=30.0, este_km=-20.0, h_km=3.5, radio_km=3.0)
    cuadros = X.escena(GEO, CHILLAN, [viaja, fijo], minutos=range(0, 120, 10))
    pistas = S.enlazar(cuadros)
    assert len(pistas) == 2
    res = _evaluar(cuadros, (u, v))
    assert sum(r["cumple"] for r in res) >= 1
    assert any(r["motivo"] == "sin_movimiento" for r in res)


def test_no_enlaza_un_salto_imposible():
    # Dos objetos distintos, uno desaparece y otro aparece a 60 km en 10 min (100 m/s): son dos pistas.
    a = X.Fijo(norte_km=0.0, este_km=0.0, h_km=3.5, radio_km=3.0, hasta_min=25.0)
    b = X.Fijo(norte_km=0.0, este_km=60.0, h_km=3.5, radio_km=3.0, desde_min=25.0)
    cuadros = X.escena(GEO, CHILLAN, [a, b], minutos=range(0, 60, 10))
    assert len(S.enlazar(cuadros)) == 2


# ── Viento ───────────────────────────────────────────────────────────────────

def _viento_de_juguete():
    horas = np.array(["2026-10-26T00:00", "2026-10-26T03:00", "2026-10-27T00:00", "2026-10-27T03:00"])
    niveles = np.array([700, 600, 500])
    lats, lons = np.array([-36.5, -37.0]), np.array([-71.5, -71.0])
    z = np.empty((4, 3, 2, 2)); u = np.empty_like(z); v = np.zeros_like(z)
    z[:, 0], z[:, 1], z[:, 2] = 3000.0, 4200.0, 5600.0
    for k, base in enumerate((10.0, 20.0, -10.0, -10.0)):      # u crece con la hora y con la altura
        u[k, 0], u[k, 1], u[k, 2] = base, base + 12.0, base + 26.0
    return Viento(horas, niveles, lats, lons, u, v, z)


def test_viento_interpola_en_hora_y_en_altura():
    from datetime import datetime
    w = _viento_de_juguete()
    u, v = w.en(-36.86, -71.38, 3.5, datetime(2026, 10, 26, 0, 0), capa_km=0.0)
    assert abs(u - 15.0) < 1e-6 and abs(v) < 1e-9             # 10 m/s a 3,0 km y 22 a 4,2 km: a 3,5 km, 15
    u, _ = w.en(-36.86, -71.38, 3.0, datetime(2026, 10, 26, 1, 30), capa_km=0.0)
    assert abs(u - 15.0) < 1e-6                               # a media hora entre 10 y 20
    u, _ = w.en(-36.86, -71.38, 3.6, datetime(2026, 10, 26, 0, 0), capa_km=1.0)
    assert abs(u - 16.0) < 1e-6                               # media de la capa de 3,1 a 4,1 km (lineal)


def test_viento_de_otro_dia_es_otro_viento():
    from datetime import datetime
    w = _viento_de_juguete()
    hoy = w.en(-36.86, -71.38, 3.0, datetime(2026, 10, 26, 0, 0), capa_km=0.0)
    otro = w.en(-36.86, -71.38, 3.0, datetime(2026, 10, 27, 0, 0), capa_km=0.0)
    assert hoy[0] == pytest.approx(10.0) and otro[0] == pytest.approx(-10.0)


def test_viento_fuera_de_las_horas_bajadas_no_se_inventa():
    from datetime import datetime
    w = _viento_de_juguete()
    assert w.en(-36.86, -71.38, 3.0, datetime(2026, 10, 26, 12, 0)) is None   # hueco de 21 h: no se interpola
    assert w.en(-36.86, -71.38, 3.0, datetime(2026, 10, 28, 0, 0)) is None


# ── Regla del día ────────────────────────────────────────────────────────────

def test_dia_evaluable_y_dia_que_cumple():
    mueve_si = dict(evaluable=True, cumple=True)
    mueve_no = dict(evaluable=True, cumple=False)
    quieto = dict(evaluable=False, cumple=False)
    assert S.resumen_del_dia([quieto, quieto]) == dict(evaluable=False, cumple=False, n_evaluables=0, n_cumplen=0)
    assert S.resumen_del_dia([quieto, mueve_no])["evaluable"] is True
    assert S.resumen_del_dia([quieto, mueve_no])["cumple"] is False
    assert S.resumen_del_dia([mueve_si, mueve_no, quieto])["cumple"] is True
    assert S.resumen_del_dia([])["evaluable"] is False


# ── Rótulo final (CRITERIO_A.md) ─────────────────────────────────────────────

def test_rotulos_de_cada_resultado_posible():
    from medir import rotulo
    base = dict(n_evaluables=6, p1=0.01, tasa_control=0.0, poder1=0.95, p3=0.01, poder3=0.9)
    assert rotulo(**base)["rotulo"] == "CUMPLE"
    assert rotulo(**{**base, "p3": 0.30})["rotulo"] == "VIAJA CON EL VIENTO, SIN CONFIRMAR"
    r = rotulo(**{**base, "poder3": 0.4})          # la fila 3 sin poder no confirma, aunque su p sea chico
    assert r["rotulo"] == "VIAJA CON EL VIENTO, SIN CONFIRMAR" and r["fila3"] == "SIN PODER"
    r = rotulo(**{**base, "p3": None, "poder3": None})      # ninguna salida que comparar con las cámaras
    assert r["rotulo"] == "VIAJA CON EL VIENTO, SIN CONFIRMAR" and r["fila3"] == "SIN PODER"
    assert rotulo(**{**base, "p1": 0.20})["rotulo"] == "NO DISTINGUE"
    assert rotulo(**{**base, "tasa_control": 0.02})["rotulo"] == "NO DISTINGUE"
    assert rotulo(**{**base, "p1": 0.051})["rotulo"] == "NO DISTINGUE"
    assert rotulo(**{**base, "tasa_control": 0.01})["rotulo"] == "CUMPLE"          # "a lo más 1 %" incluye el 1 %


def test_con_menos_de_cinco_dias_o_poco_poder_es_sin_poder_salga_lo_que_salga():
    from medir import rotulo
    base = dict(n_evaluables=4, p1=0.001, tasa_control=0.0, poder1=0.95, p3=0.001, poder3=0.9)
    assert rotulo(**base)["rotulo"] == "SIN PODER"
    assert rotulo(**{**base, "n_evaluables": 0, "p1": None})["rotulo"] == "SIN PODER"
    assert rotulo(**{**base, "n_evaluables": 9, "poder1": 0.79, "p1": 0.5})["rotulo"] == "SIN PODER"
    assert rotulo(**{**base, "n_evaluables": 5})["rotulo"] == "CUMPLE"


def test_el_poder_se_lee_de_la_tabla_hacia_abajo():
    from medir import poder_de
    tabla = [dict(n=3, forma="bocanada", poder=0.3), dict(n=5, forma="bocanada", poder=0.9),
             dict(n=8, forma="bocanada", poder=0.99), dict(n=5, forma="anclada", poder=0.8)]
    assert poder_de(tabla, 5, forma="bocanada") == 0.9
    assert poder_de(tabla, 7, forma="bocanada") == 0.9        # 7 no está: se usa el de 5, no el de 8
    assert poder_de(tabla, 20, forma="bocanada") == 0.99
    assert poder_de(tabla, 2, forma="bocanada") is None
    assert poder_de([dict(dias_con_salida=2, supuesto="C", poder=0.4)], 3, supuesto="C") == 0.4


def test_permutacion_de_dias():
    from medir import p_permutacion
    # 5 días evaluables de 19; cada uno cumple sólo con su propio viento: lo observado es el máximo posible.
    y = np.zeros((5, 19), bool); propios = [0, 3, 7, 11, 18]
    y[np.arange(5), propios] = True
    r = p_permutacion(y, propios, n_perm=4000)
    assert r["S"] == 5 and r["p"] < 0.01 and r["tasa_con_otro_dia"] == 0.0
    # Si cumplen con el viento de cualquier día, el viento del día no agrega nada: p = 1.
    r = p_permutacion(np.ones((5, 19), bool), propios, n_perm=2000)
    assert r["S"] == 5 and r["p"] == 1.0
    # Si no cumple ninguno, p = 1 y no hay nada que celebrar.
    assert p_permutacion(np.zeros((4, 19), bool), [1, 2, 3, 4], n_perm=2000)["p"] == 1.0
    assert p_permutacion(np.zeros((0, 19), bool), [])["p"] is None


def test_objeto_que_estaba_lejos_veinte_minutos_antes_de_la_salida_no_salio_del_crater():
    # La pista ya existía 20 km al oeste, fuera del disco del cráter, 20 min antes de la hora de salida.
    lejos = _tramos_exactos({0: (0, -20), 20: (0, 0), 30: (0, 4), 40: (0, 8), 50: (0, 12)})
    (t,) = [x for x in lejos if x["evaluable"]]
    assert abs(t["salida_min"] - 20) < 1e-6 and t["anclado_antes"] is False and t["sale_del_crater"] is False
    # La misma pista, pero antes estaba pegada al cráter (a 6 km): sí salió de ahí.
    pegado = _tramos_exactos({0: (0, -6), 20: (0, 0), 30: (0, 4), 40: (0, 8), 50: (0, 12)})
    (t,) = [x for x in pegado if x["evaluable"]]
    assert t["anclado_antes"] is True and t["sale_del_crater"] is True


def test_un_cambio_de_bloque_de_altura_no_mueve_al_objeto():
    # Objeto quieto en el mapa; VOLCAT lo pinta de 3 a 4 km en dos cuadros y de 9 a 10 km en los otros dos.
    # Corregir cada cuadro con su altura lo correría 5,5 km al norte: tiene que quedar sin movimiento.
    lat, lon = CHILLAN["lat"] - 0.05, CHILLAN["lon"] + 0.05
    pista = [(float(m), S.Objeto(n=4, lat=lat, lon=lon, area_km2=16.0, h_km=h, lats=np.array([lat]), lons=np.array([lon])))
             for m, h in ((0, 3.5), (10, 3.5), (20, 9.5), (30, 9.5))]
    (t,) = S.tramos_de_pistas([pista], CHILLAN["lat"], CHILLAN["lon"], CHILLAN["elev_km"])
    assert t["avance_km"] < 1e-9 and t["motivo"] == "sin_movimiento"
