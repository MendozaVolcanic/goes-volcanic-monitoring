"""Exportacion de un frame satelital a archivo: PNG y GeoTIFF.

Por que un modulo propio: estas tres funciones vivian dentro de
`dashboard/views/live_viewer.py` y las necesitan ahora tambien los paneles de
la grilla de volcan (`modo_guardia_volcan.py`). Una vista importando de otra
vista solo para bajar un archivo es el acoplamiento que ya nos dejo dos
fuentes de verdad de las recetas de producto en esta rama. `map_helpers.py`
tampoco es el lugar: ese archivo dibuja mapas y leyendas, esto escribe
archivos.

Las dos salidas no son intercambiables:

- **PNG**: para informes y correo. Lleva el timestamp (y el encuadre) impresos
  en una banda FUERA de la imagen, asi que el archivo se explica solo cuando
  alguien lo encuentra suelto meses despues. El de un volcan va ademas en km
  iguales en los dos ejes, con el triangulo y la barra de escala, como en
  pantalla.
- **GeoTIFF**: para QGIS/ArcGIS. EPSG:4326, 3 bandas RGB, sin texto encima —
  el texto arruinaria el analisis del pixel.
"""

from __future__ import annotations

import logging

import numpy as np
import streamlit as st

logger = logging.getLogger(__name__)

# La app publicada. Va impresa en los archivos que salen de aca.
URL_APP = "mendozavolcanic-goes-volcanic-monitoring.hf.space"

# Ancho minimo de un PNG con texto. El encuadre de fabrica de un volcan son 120
# pixeles: ahi la letra minima legible tapaba la imagen completa.
ANCHO_MIN_PNG = 900


def _fmt_size(n_bytes: int) -> str:
    """Tamano legible: KB debajo de 1 MB.

    Por que: el encuadre de un volcan pesa decenas de KB, no megas como el
    nacional. Con "MB" fijo el boton rotulaba "0.0 MB" y parecia que no iba a
    bajar nada.
    """
    kb = n_bytes / 1024
    return f"{kb/1024:.1f} MB" if kb >= 1024 else f"{kb:.0f} KB"


def _fuente(fs: int):
    from PIL import ImageFont as _IF
    for nombre in ("DejaVuSans-Bold.ttf", "arial.ttf"):
        try:
            return _IF.truetype(nombre, fs)
        except Exception:
            continue
    return _IF.load_default()


def texto_png(s: str) -> str:
    """El ⚠ no esta en las fuentes que usa PIL y salia como cuadrito."""
    return s.replace("⚠", "AVISO:")


def partir_en_lineas(draw, texto: str, font, util: int) -> list[str]:
    """Corta por palabra para que cada linea quepa en `util` px. No recorta."""
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = f"{actual} {palabra}".strip()
        if actual and draw.textlength(prueba, font=font) > util:
            lineas.append(actual)
            actual = palabra
        else:
            actual = prueba
    return lineas + [actual] if actual else lineas


def escena_en_km(arr: np.ndarray, bounds: dict, centro: tuple[float, float],
                 caja: tuple[int, int] | None = None, hotspots=None):
    """Imagen PIL de un volcan con un km igual de largo en los dos ejes.

    La imagen viene en una grilla de grados: pegada tal cual, sale estirada (38 %
    en vertical en Lascar). Lleva el triangulo del crater, la barra de escala y los
    hot spots que se le pasen, igual que el mapa en pantalla.

    `caja` = (ancho, alto) maximos; sin ella crece hasta ANCHO_MIN_PNG y nunca
    pierde resolucion. Bilineal a proposito: Lanczos inventa colores en los bordes.
    """
    from PIL import Image as _PIL, ImageDraw as _ID
    from dashboard.map_helpers import HOTSPOT_COLOR, draw_volcano_marker_pil
    from dashboard.regla import (km_por_grado_lat, km_por_grado_lon,
                                 largo_barra_km)

    lat, lon = centro
    dlon = bounds["lon_max"] - bounds["lon_min"]
    dlat = bounds["lat_max"] - bounds["lat_min"]
    ancho_km = dlon * km_por_grado_lon(lat)
    aspecto = ancho_km / (dlat * km_por_grado_lat(lat))
    if caja:
        w = int(min(caja[0], caja[1] * aspecto))
    else:
        w = int(max(arr.shape[1], np.ceil(arr.shape[0] * aspecto), ANCHO_MIN_PNG))
    h = int(round(w / aspecto))
    img = (_PIL.fromarray(arr.astype(np.uint8)).convert("RGB")
           .resize((w, h), _PIL.BILINEAR))
    draw = _ID.Draw(img)

    def _xy(la, lo):
        return ((lo - bounds["lon_min"]) / dlon * w,
                (bounds["lat_max"] - la) / dlat * h)
    r = max(5, w // 110)
    for hs in hotspots or ():
        x, y = _xy(hs.lat, hs.lon)
        draw.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)],
                     fill=HOTSPOT_COLOR, outline=(255, 255, 255))
    draw_volcano_marker_pil(draw, *_xy(lat, lon), size=max(8, w // 70))

    km = largo_barra_km(ancho_km)
    x0, y0, largo = 0.05 * w, 0.95 * h, km / ancho_km * w
    draw.line([x0 - 2, y0, x0 + largo + 2, y0], fill=(10, 14, 20), width=8)
    draw.line([x0, y0, x0 + largo, y0], fill=(255, 255, 255), width=4)
    draw.text((x0 + largo / 2, y0 - 7), f"{km} km", anchor="mb",
              font=_fuente(max(14, w // 45)), fill=(255, 255, 255),
              stroke_width=2, stroke_fill=(10, 14, 20))
    return img


def cinta_texto(draw, label: str, ancho: int, fs_min: int = 9):
    """Fuente y lineas para que el label quepa ENTERO en la cinta del PNG.

    Primero achica la letra (1.8% del ancho, hasta fs_min); si con la letra
    minima todavia no cabe, corta en lineas por palabra. Nunca recorta: el
    label lleva la hora UTC, la hora de Chile y la resolucion, y un PNG que
    pierde el final ya no se explica solo meses despues.

    Devuelve (font, lineas, pad).
    """
    fs = max(11, int(ancho * 0.018))
    pad = max(5, fs // 3)
    font = _fuente(fs)
    util = ancho - 2 * pad
    while fs > fs_min and draw.textlength(label, font=font) > util:
        fs -= 1
        font = _fuente(fs)
    if draw.textlength(label, font=font) <= util:
        return font, [label], pad
    return font, partir_en_lineas(draw, label, font, util), pad


def img_to_png_bytes(arr: np.ndarray, label: str | None = None,
                     bounds: dict | None = None,
                     centro: tuple[float, float] | None = None) -> bytes:
    """numpy array -> PNG bytes (con label opcional en una banda al pie).

    El texto va FUERA de la imagen, no encima. Con `bounds` y `centro` (lat, lon
    del volcan) la escena sale en km, con triangulo y barra (`escena_en_km`).

    Usado por los botones de descarga. label deberia ser el timestamp UTC +
    scope (volcan, encuadre) para que el archivo descargado sea
    autoexplicativo: si solo guardaste el PNG, no pierdes el contexto.
    """
    import io as _io
    from PIL import Image as _PIL, ImageDraw as _ID

    if bounds and centro:
        img = escena_en_km(arr, bounds, centro)
    else:
        img = _PIL.fromarray(arr).convert("RGB")
        if label and img.width < ANCHO_MIN_PNG:
            img = img.resize((ANCHO_MIN_PNG,
                              round(img.height * ANCHO_MIN_PNG / img.width)),
                             _PIL.BILINEAR)
    if label:
        # Cinta inferior con timestamp, en tantas lineas como haga falta, y
        # arriba la marca: las dos fuera de la imagen.
        label = texto_png(label)
        draw = _ID.Draw(img)
        font, lineas, pad = cinta_texto(draw, label, img.width)
        alto_linea = draw.textbbox((0, 0), "Ag", font=font)[3] + 2
        band_h = alto_linea * len(lineas) + pad * 2
        arriba = alto_linea + pad * 2
        y0 = arriba + img.height
        lienzo = _PIL.new("RGB", (img.width, y0 + band_h), (10, 14, 20))
        lienzo.paste(img, (0, arriba))
        img = lienzo
        draw = _ID.Draw(img)
        for i, ln in enumerate(lineas):
            draw.text((pad, y0 + pad + i * alto_linea), ln,
                      fill=(255, 255, 255), font=font)
        # Marca arriba-derecha
        brand = "GOES-19 / RAMMB-CIRA"
        bb = draw.textbbox((0, 0), brand, font=font)
        bw = bb[2] - bb[0]
        draw.text((img.width - bw - pad, pad), brand,
                  fill=(180, 200, 220), font=font)

    buf = _io.BytesIO()
    # Sin optimize: tardaba 1 s por archivo y se rehace con cada refresco.
    img.save(buf, format="PNG")
    return buf.getvalue()


def png_download_button(arr: np.ndarray, filename: str, label_overlay: str,
                        button_label: str, key: str, bounds: dict | None = None,
                        centro: tuple[float, float] | None = None) -> None:
    """Boton de descarga compacto para un frame estatico.

    `on_click="ignore"`: bajar un archivo no vuelve a correr la pagina. Con el
    rerun de fabrica se borraba la altura recien calculada y un segundo clic
    seguido podia dar 404.
    """
    if arr is None:
        return
    png = img_to_png_bytes(arr, label_overlay, bounds, centro)
    st.download_button(
        f"⬇ {button_label} ({_fmt_size(len(png))})",
        data=png,
        file_name=filename,
        mime="image/png",
        on_click="ignore",
        key=key,
        width='stretch',
    )


def download_buttons(arr: np.ndarray, bounds: dict, base_filename: str,
                     label_overlay: str, prod_label: str,
                     key_prefix: str,
                     centro: tuple[float, float] | None = None) -> None:
    """Pareja de botones PNG + GeoTIFF en columnas.

    PNG: visualizacion (con timestamp impreso en banda inferior, ideal para
    informes / mail). Con `centro` (lat, lon del volcan) va en km, con triangulo
    y barra de escala; sin el (Nacional, Zona) va en grados, como en pantalla.
    GeoTIFF: archivo georeferenciado para QGIS / analisis posterior. CRS
    EPSG:4326, 3 bandas RGB, sin overlay de texto.
    """
    if arr is None:
        return
    from src.export.geotiff import build_geotiff_bytes

    col_png, col_tif = st.columns(2)
    with col_png:
        png_download_button(
            arr,
            filename=f"{base_filename}.png",
            label_overlay=label_overlay,
            button_label=f"PNG · {prod_label}",
            key=f"{key_prefix}_png",
            bounds=bounds,
            centro=centro,
        )
    with col_tif:
        try:
            tif_bytes = build_geotiff_bytes(
                arr, bounds, description=label_overlay,
            )
        except Exception as e:
            logger.warning("GeoTIFF build failed: %s", e)
            tif_bytes = b""
        if tif_bytes:
            st.download_button(
                f"⬇ GeoTIFF · {prod_label} ({_fmt_size(len(tif_bytes))})",
                data=tif_bytes,
                file_name=f"{base_filename}.tif",
                mime="image/tiff",
                on_click="ignore",
                key=f"{key_prefix}_tif",
                width='stretch',
                help=(
                    "Imagen georeferenciada (EPSG:4326, RGB). Abre directo en "
                    "QGIS, ArcGIS o cualquier viewer GIS. Conserva las "
                    "coordenadas exactas de cada pixel."
                ),
            )
        else:
            # Sin bytes no hay archivo: mejor decirlo que ofrecer un boton que
            # baja 0 KB y se descubre recien al abrirlo en QGIS.
            st.caption("GeoTIFF no disponible para este frame")
