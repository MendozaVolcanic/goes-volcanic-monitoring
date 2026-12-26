"""S44b: la cota del catálogo contra las fichas y el terreno.

La cota se muestra en la cabecera, decide si un tope de pluma queda bajo la cumbre y
qué niveles de viento pasan sobre el cráter. Macá estaba 659 m arriba del terreno y
Corcovado 228.

`terreno30_cota_m`: máximo del modelo Copernicus GLO-30 a unos 5 km del volcán,
medido el 26-12-2026 sólo donde las fichas no coinciden entre sí.
"""
import csv
from pathlib import Path

import pytest

from src.volcanos import CATALOG

REF = {r["volcan"]: r for r in csv.DictReader(
    (Path(__file__).parent / "fixtures" / "volcanes_referencia.csv").open(encoding="utf-8"),
    delimiter=";")}
CHILE = [v for v in CATALOG if v.zone != "test"]


@pytest.mark.parametrize("v", CHILE, ids=lambda v: v.name)
def test_la_cota_calza_con_el_terreno_o_con_una_ficha(v):
    """Donde se midió el terreno manda el terreno: una ficha errada no alcanza. La
    holgura de 150 m deja pasar las cumbres que un modelo de 30 m suaviza y a
    Planchón-Peteroa, 130 m sobre las dos fichas."""
    r = REF[v.name]
    cotas = [r["terreno30_cota_m"]] if r["terreno30_cota_m"] else [
        r[f"{f}_cota_m"] for f in ("rnvv", "gvp") if r[f"{f}_cota_m"]]
    assert min(abs(v.elevation - float(c)) for c in cotas) <= 150, (v.elevation, cotas)


def test_la_tabla_trae_el_terreno_de_los_que_discrepan():
    assert {n for n, r in REF.items() if r["terreno30_cota_m"]} == {
        "Maca", "Corcovado", "Hornopiren"}
