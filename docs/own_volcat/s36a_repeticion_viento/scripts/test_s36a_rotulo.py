"""Rótulos de S36a (criterio §6 y enmienda 3) y S1 con y sin Antuco. No lee GOES. Uso: python -m pytest test_s36a_rotulo.py"""
import itertools

import numpy as np
import pytest

import s36a_medir as M


def original(pB, pA, pAnt, pLon, p05):
    """La regla de §6 tal como estaba en el código antes de la enmienda 3."""
    if pB <= 0.05 and min(pA, pAnt, pLon) > 0.10:
        return "CONFIRMA"
    if pB <= 0.05 and min(pA, pAnt, pLon) <= 0.05:
        return "NO SEPARA (meteorología)"
    if pB > 0.20 and p05 >= 0.8:
        return "NO SE REPITE"
    if pB > 0.05 and p05 < 0.5:
        return "SIN PODER"
    return "NO DECIDIBLE"


def test_el_rotulo_original_no_cambio():
    P = (0.01, 0.05, 0.07, 0.10, 0.15, 0.20, 0.5)
    for pB, pA, pAnt, pLon, p05 in itertools.product(P, P, P, P, (0.48, 0.6, 0.85)):
        assert M.rotular(pB, (pA, pAnt, pLon), p05) == original(pB, pA, pAnt, pLon, p05)


@pytest.mark.parametrize("pLon,rumbos,espera", [
    (0.5, True, "CONFIRMA"), (0.5, False, "NO DECIDIBLE (Longaví sin variedad de vientos)"),
    (0.03, True, "NO SEPARA (meteorología)"), (0.03, False, "NO SEPARA (meteorología)"), (0.07, True, "NO DECIDIBLE")])
def test_enmienda_3_con_chillan_positivo(pLon, rumbos, espera):
    assert M.rotular(0.02, (0.5, pLon), 0.48, rumbos) == espera


def test_s1_sin_antuco_no_depende_de_antuco():
    r = np.random.default_rng(0)
    c = {k: r.normal(0, 0.3, 40) for k in ("chillan", "antuco", "longavi")}
    a = M.s1(c, np.random.default_rng(0), ("longavi",))
    c["antuco"][:] = np.nan
    assert M.s1(c, np.random.default_rng(0), ("longavi",)) == a and M.s1(c, np.random.default_rng(0))["dias"] == 0


def test_paso0_pide_dias_y_rumbos():
    assert M.llega({"dias_con_viento": 25, "dias_fuera_SE": 8})
    assert not M.llega({"dias_con_viento": 60, "dias_fuera_SE": 7}) and not M.llega({"dias_con_viento": 24, "dias_fuera_SE": 9})
