"""La caja "cómo se actualizan los datos" no puede afirmar cadencias que no ocurren."""
import pytest

import dashboard.style as estilo


@pytest.fixture()
def caja(monkeypatch):
    def armar(contexto):
        salida = []

        class Abierto:
            def __enter__(self): return self
            def __exit__(self, *a): return False
        monkeypatch.setattr(estilo.st, "markdown", lambda html, **k: salida.append(html))
        monkeypatch.setattr(estilo.st, "expander", lambda *a, **k: Abierto())
        estilo.refresh_info_badge(contexto)
        return " ".join("".join(salida).split())
    return armar


def test_series_describe_lo_que_la_vista_hace(caja):
    """Decía que un GitHub Action agregaba hot spots a las 02:00 UTC: no existe, y la
    vista no usa FDCF. Baja los últimos scans de RAMMB cuando se aprieta Calcular."""
    t = caja("series")
    for falso in ("02:00", "GitHub Action", "diario", "FDCF"):
        assert falso not in t
    assert "RAMMB" in t and "Calcular" in t and "10 min" in t


def test_volcat_no_se_contradice_con_su_propia_tabla(caja):
    """El total decía 13 a 18 min y la fila de arriba 30 a 50."""
    t = caja("volcat")
    assert "13-18" not in t
    assert t.count("30 a 50 min") >= 3


def test_ash_describe_el_boton_y_no_una_cache_de_dos_horas(caja):
    """Nada borra lo guardado a las 2 h, y cambiar de región no descarga."""
    t = caja("ash")
    for falso in ("~2 h", "o cambiar de region", "mapa de confianza", "13-16"):
        assert falso not in t
    assert "último scan completo" in t


def test_las_cajas_no_ofrecen_un_total_de_rammb_menor_que_el_medido(caja):
    assert "8-10 min" not in caja("live")
