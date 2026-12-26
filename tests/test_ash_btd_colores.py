"""Los colores de los RGB propios de ceniza y SO2, contra su receta y su leyenda.

Hasta dic-2026 el Ash/SO2 RGB restaba al revés en rojo y verde: la ceniza salía verde
y el SO2 magenta, con una leyenda al lado que decía rojo = ceniza y verde = SO2.

``fixtures/rgb_ceniza_so2.npz`` son dos recortes reales de GOES-16, 24 x 24 px en K:
  - ceniza: La Soufrière de San Vicente, 12-04-2021 09:50 UTC.
  - so2: Sierra Negra (Galápagos), 27-06-2018 01:30 UTC.
"""
import re
from pathlib import Path

import numpy as np
import pytest
import xarray as xr

from src.process.ash_rgb import generate_ash_rgb, generate_ash_so2_rgb

FIXTURE = Path(__file__).parent / "fixtures" / "rgb_ceniza_so2.npz"


def _da(a):
    return xr.DataArray(np.atleast_2d(np.asarray(a, "float64")), dims=("y", "x"))


def _ash_so2(b):
    return generate_ash_so2_rgb(_da(b[11]), _da(b[14]), _da(b[15]))


def _ash(b):
    return generate_ash_rgb(_da(b[11]), _da(b[13]), _da(b[14]), _da(b[15]))


def _real(caso):
    z = np.load(FIXTURE)
    b = {k: z[f"{caso}_bt{k}"].astype("float64") for k in (11, 13, 14, 15)}
    firma = (b[14] - b[15] < -1) if caso == "ceniza" else (
        (b[11] - b[14] < -6) & (b[14] > 280))
    assert firma.sum() >= 20
    return b, firma


def _color(rgb, firma):
    return np.median(rgb[firma], axis=0)


def test_ash_so2_sigue_la_receta_eumetsat():
    """R = 12 - 11 en (-4, 2); G = 11 - 8,x en (-4, 5); B = 11 en (243, 303)."""
    r, g, b = _ash_so2({11: 270.0, 14: 273.0, 15: 272.0})[0, 0]
    assert r == pytest.approx((-1 + 4) / 6)
    assert g == pytest.approx((3 + 4) / 9)
    assert b == pytest.approx(30 / 60)


def test_ash_rgb_sigue_la_receta_rammb():
    """R = 12,3 - 10,3 (B15 - B13), no 12,3 - 11,2: el rango es de esa resta."""
    r, g, b = _ash({11: 270.0, 13: 275.0, 14: 273.0, 15: 272.0})[0, 0]
    assert r == pytest.approx((-3 + 6.7) / 9.3)
    assert g == pytest.approx((3 + 6.0) / 12.3)
    assert b == pytest.approx((275 - 243.6) / 58.8)


@pytest.mark.parametrize("receta", [_ash, _ash_so2])
def test_la_ceniza_real_sale_roja_y_el_so2_real_verde(receta):
    r, g, b = _color(receta(_real("ceniza")[0]), _real("ceniza")[1])
    assert r > 0.7 and r > 2 * g and r > 2 * b, (r, g, b)
    r, g, b = _color(receta(_real("so2")[0]), _real("so2")[1])
    assert g > 0.9 and g > 1.5 * r and g > b, (r, g, b)


def _muestras(fn, monkeypatch):
    import dashboard.style as estilo
    salida = []
    monkeypatch.setattr(estilo.st, "markdown", lambda html, **k: salida.append(html))
    getattr(estilo, fn)()
    pares = re.findall(r"background:(#[0-9a-fA-F]{6})\"></div><span>(.*?)</span>",
                       "".join(salida))
    return {t: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255 for c, t in pares}


@pytest.mark.parametrize("leyenda,receta,caso,rotulo", [
    ("ash_legend", _ash, "ceniza", "Ceniza"),
    ("ash_legend", _ash, "so2", "SO2"),
    ("ash_so2_legend", _ash_so2, "ceniza", "Ceniza volcanica"),
    ("ash_so2_legend", _ash_so2, "so2", "SO2 (dioxido de azufre)")])
def test_la_leyenda_nombra_el_color_que_sale(monkeypatch, leyenda, receta, caso, rotulo):
    """El cuadrito más parecido al color real tiene que ser el que lo nombra."""
    b, firma = _real(caso)
    color = _color(receta(b), firma)
    muestras = _muestras(leyenda, monkeypatch)
    mejor = min(muestras, key=lambda t: np.linalg.norm(muestras[t] - color))
    assert mejor == rotulo, f"{color.round(2)} se lee como «{mejor}»"
