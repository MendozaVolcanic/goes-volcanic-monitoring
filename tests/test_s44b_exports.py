"""S44b: los archivos que se bajan de un volcán muestran lo mismo que la pantalla."""
import io

import numpy as np
import pytest
from PIL import Image, ImageDraw


def _abrir(png):
    return np.array(Image.open(io.BytesIO(png)).convert("RGB"))


@pytest.mark.parametrize("size", [6, 8, 12])
def test_el_borde_del_triangulo_no_entra_al_hueco(size):
    """Con halo y sin halo, el hueco del cráter tiene que medir lo mismo."""
    from dashboard.map_helpers import draw_volcano_marker_pil

    def hueco(halo):
        img = Image.new("RGB", (61, 61), (255, 255, 255))
        draw_volcano_marker_pil(ImageDraw.Draw(img), 30, 30, size=size, halo=halo)
        a = np.array(img)
        ImageDraw.floodfill(img, (30, 30), (255, 0, 0))
        return int((np.array(img) == (255, 0, 0)).all(-1).sum()), a
    con, a = hueco((15, 18, 24))
    sin, _ = hueco(None)
    assert con == sin > 0
    assert (a == (15, 18, 24)).all(-1).any(), "se perdió el borde oscuro"


# ── PNG de un volcán ────────────────────────────────────────────────────────

LAT, LON, R = -23.37, -67.73, 0.35
CAJA = {"lat_min": LAT - R, "lat_max": LAT + R, "lon_min": LON - R, "lon_max": LON + R}
GRIS = np.full((80, 120, 3), 130, dtype=np.uint8)
ROTULO = ("GOES-19 SO2 RGB - Lascar (+/-0.35 deg (~39 km)) - 03:20 UTC · 00:20 "
          "Chile (UTC-3) · ~3.4 km/px ⚠ scan previo")


def test_el_texto_no_tapa_la_imagen():
    """80 x 120 píxeles, el radio de fábrica: el rótulo cubría la imagen entera."""
    from dashboard.exports import img_to_png_bytes
    a = _abrir(img_to_png_bytes(GRIS, ROTULO))
    alto = round(80 * a.shape[1] / 120)
    limpias = [f for f in a if (f == 130).all()]
    assert len(limpias) == alto and a.shape[1] >= 900


def test_la_escena_de_un_volcan_va_en_km_con_triangulo_y_barra():
    from dashboard.exports import escena_en_km
    from dashboard.regla import km_por_grado_lat, km_por_grado_lon
    img = escena_en_km(GRIS, CAJA, (LAT, LON))
    assert img.width / img.height == pytest.approx(
        km_por_grado_lon(LAT) / km_por_grado_lat(LAT), abs=0.003)
    a = np.array(img)
    m = img.width // 2
    centro = a[img.height // 2 - 20:img.height // 2 + 20, m - 20:m + 20]
    assert (centro == (0, 255, 255)).all(-1).any(), "sin triángulo"
    assert tuple(a[img.height // 2, m]) == (130, 130, 130), "cráter tapado"
    # barra de 20 km: un tercio del ancho (71 km) admite 20
    fila = a[round(0.95 * img.height)]
    blancos = (fila == 255).all(-1).sum()
    assert blancos / img.width == pytest.approx(20 / 71.4, abs=0.01)


def test_la_escena_cabe_en_la_caja_sin_deformarse():
    from dashboard.exports import escena_en_km
    img = escena_en_km(GRIS, CAJA, (LAT, LON), caja=(553, 748))
    assert img.width <= 553 and img.height <= 748
    assert img.width / img.height == pytest.approx(0.92, abs=0.01)


def test_el_aviso_no_sale_como_cuadrito():
    from dashboard.exports import texto_png
    assert texto_png("~3.4 km/px ⚠ scan previo") == "~3.4 km/px AVISO: scan previo"


def test_la_captura_y_los_archivos_llevan_la_direccion_viva():
    from pathlib import Path

    from dashboard.exports import URL_APP
    raiz = Path(__file__).resolve().parents[1]
    assert URL_APP in (raiz / "scripts" / "revisar_vigencia.py").read_text("utf-8")
    vista = (raiz / "dashboard/views/modo_guardia_volcan.py").read_text("utf-8")
    assert "streamlit.app" not in vista and "{URL_APP}" in vista


# ── GeoTIFF: el 0 es un color ───────────────────────────────────────────────

def test_el_geotiff_no_marca_el_cero_como_sin_dato():
    """En SO2 RGB el rojo vale 0 en casi toda la escena."""
    rasterio = pytest.importorskip("rasterio")
    from src.export.geotiff import build_geotiff_bytes
    arr = np.dstack([np.zeros((8, 8)), np.full((8, 8), 90),
                     np.full((8, 8), 160)]).astype("uint8")
    with rasterio.io.MemoryFile(build_geotiff_bytes(arr, CAJA)) as m, m.open() as ds:
        assert ds.nodata is None
        assert all((ds.read_masks(b) == 255).all() for b in (1, 2, 3))


# ── Descargar no vuelve a correr la página, y trae la escena de ahora ───────

class _St:
    def __init__(self):
        self.botones = []

    def download_button(self, label, **kw):
        self.botones.append(kw)

    def caption(self, *a, **k):
        pass

    def columns(self, n):
        import contextlib
        return [contextlib.nullcontext() for _ in range(n)]


def test_ningun_boton_de_descarga_vuelve_a_correr_la_pagina(monkeypatch):
    import dashboard.exports as ex
    import dashboard.views.modo_guardia_volcan as mgv
    from src.volcanos import get_volcano
    st = _St()
    monkeypatch.setattr(ex, "st", st)
    monkeypatch.setattr(mgv, "st", st)
    ex.download_buttons(GRIS, CAJA, "x", "rotulo", "SO2", "k", centro=(LAT, LON))
    mgv._capture_button.__wrapped__(get_volcano("Lascar"), False)
    assert [b["on_click"] for b in st.botones] == ["ignore"] * 3


def test_la_captura_se_arma_al_apretar(monkeypatch):
    """Dibujar el botón no puede congelar la escena: al apretar manda la última."""
    import dashboard.views.modo_guardia_volcan as mgv
    from src.volcanos import get_volcano
    st, escena = _St(), {"v": 40}
    monkeypatch.setattr(mgv, "st", st)
    monkeypatch.setattr(mgv, "_hotspots_volcan_seguro", lambda *a: ([], None))
    monkeypatch.setattr(mgv, "fetch_volcan_product", lambda *a: (
        np.full((80, 120, 3), escena["v"], dtype=np.uint8), "03:20 UTC"))
    mgv._capture_button.__wrapped__(get_volcano("Lascar"), False)
    escena["v"] = 200
    a = _abrir(st.botones[0]["data"]())
    assert (a == 200).all(-1).sum() > 100_000 and not (a == 40).all(-1).sum() > 1000


def test_los_archivos_por_producto_se_refrescan_con_los_paneles():
    import ast
    from pathlib import Path
    import dashboard.views.modo_guardia_volcan as mgv
    arbol = ast.parse(Path(mgv.__file__).read_text("utf-8"))
    deco = {n.name: [ast.unparse(d) for d in n.decorator_list]
            for n in arbol.body if isinstance(n, ast.FunctionDef)}
    for f in ("_download_expander", "_capture_button"):
        assert any("st.fragment(run_every" in d and "RAMMB_REFRESH_S" in d
                   for d in deco[f]), f


@pytest.mark.parametrize("noche", [True, False])
def test_el_archivo_de_geocolor_nocturno_explica_las_luces(monkeypatch, noche):
    """El PNG de Villarrica se manda solo: la luz fija no puede leerse como lava."""
    import contextlib

    import dashboard.views.modo_guardia_volcan as mgv
    import src.process.vrp_nocturno as vn
    from src.volcanos import get_volcano
    rotulos = {}
    st = _St()
    st.expander = lambda *a, **k: contextlib.nullcontext()
    monkeypatch.setattr(mgv, "st", st)
    monkeypatch.setattr(vn, "es_nocturno", lambda *a: noche)
    monkeypatch.setattr(mgv, "fetch_volcan_product",
                        lambda *a: (GRIS, "03:20 UTC (hace 9 min)"))
    monkeypatch.setattr(mgv, "download_buttons", lambda img, **k: rotulos.update(
        {k["prod_label"]: k["label_overlay"]}))
    mgv._download_expander.__wrapped__(get_volcano("Villarrica"))
    assert ("no prueba incandescencia" in rotulos["GeoColor"]) is noche
    assert "incandescencia" not in rotulos["Ash RGB"]
    assert "hace" not in rotulos["Ash RGB"]
