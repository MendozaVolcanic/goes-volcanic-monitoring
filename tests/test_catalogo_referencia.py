"""El catálogo contra dos fuentes externas (dic-2026).

Corcovado estaba 58 km al este de su cumbre y Tatara-San Pedro 18 km al oeste: todo
lo que se centra en el volcán (grilla, hot spots cercanos, señal VOLCAT, calor
nocturno, altura propia) miraba otro cerro, y podía salir en verde sin haberlo
mirado. Nada comparaba el catálogo con una fuente.

`fixtures/volcanes_referencia.csv`: coordenadas y cota de las fichas públicas de la
RNVV (SERNAGEOMIN, web del 29-10-2026) y del Global Volcanism Program (Smithsonian,
WFS del 25-12-2026). Lastarria no tiene ficha RNVV; Ollagüe y San Pedro no están en
la lista holocena del GVP.
"""
import csv
import math
from pathlib import Path

import pytest

from src.volcanos import CATALOG

REF = {r["volcan"]: r for r in csv.DictReader(
    (Path(__file__).parent / "fixtures" / "volcanes_referencia.csv").open(encoding="utf-8"),
    delimiter=";")}
CHILE = [v for v in CATALOG if v.zone != "test"]


def _km(v, lat, lon):
    return math.hypot((v.lat - lat) * 111.2,
                      (v.lon - lon) * 111.2 * math.cos(math.radians(v.lat)))


def test_la_tabla_cubre_los_44():
    assert len(CHILE) == 44 and {v.name for v in CHILE} == set(REF)


@pytest.mark.parametrize("v", CHILE, ids=lambda v: v.name)
def test_el_volcan_esta_donde_dicen_las_fuentes(v):
    """5 km o menos de una de las dos fuentes. No de ambas: la RNVV ubica
    Puyehue-Cordón Caulle a 8 km (el complejo es largo) y Laguna del Maule es un
    campo de centros de 4 a 5 km de diferencia."""
    r = REF[v.name]
    dist = [_km(v, float(r[f"{f}_lat"]), float(r[f"{f}_lon"]))
            for f in ("rnvv", "gvp") if r[f"{f}_lat"]]
    assert dist and min(dist) <= 5.0, f"{v.name}: a {min(dist):.0f} km de la fuente"
