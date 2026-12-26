"""Qué significa cada color en Ash RGB y SO2 RGB: UNA tabla para toda la app.

QUÉ: por producto, cada color con lo que representa. De aquí salen la tira de
leyenda de todas las vistas y el desplegable "Cómo leer".

POR QUÉ: había tres leyendas de Ash RGB que se contradecían, y la de SO2 RGB
enseñaba que el verde es SO2 cuando en esa receta casi siempre es nube baja.

DE DÓNDE: los recuadros de color de las guías que publica RAMMB/CIRA, que es
quien sirve las imágenes: `docs/GOES_Ash_RGB.pdf` y
`docs/Quick_Guide_SO2_RGB.pdf`, página 2. El color es el relleno exacto del
recuadro (`tests/test_colores_rgb.py` lo compara contra el PDF). La guía de Ash
no trae recuadro para la superficie: ese color se leyó de su imagen de ejemplo.

Las dos guías avisan que los colores cambian con la hora, la estación y la
latitud. La de SO2 dice además que su interpretación sigue en estudio.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ColorRGB:
    color: str              # relleno del recuadro de la guía
    corto: str              # rótulo de la tira
    nombre_color: str       # cómo se nombra el color
    detalle: str            # qué es
    en_tira: bool = True    # False = sólo en el desplegable
    de_recuadro: bool = True


TABLA_RGB = {
    "eumetsat_ash": [
        ColorRGB("#f63232", "Ceniza", "rojo a magenta",
                 "<b>Ceniza volcánica</b> pura. El polvo del desierto y el suelo "
                 "rocoso que se enfría al anochecer se le parecen."),
        ColorRGB("#eae98f", "Ceniza + SO2", "amarillo",
                 "<b>Ceniza mezclada con SO2</b>."),
        ColorRGB("#43ff89", "SO2", "verde brillante",
                 "<b>SO2</b>. Con vista oblicua, como en el sur de Chile, las "
                 "nubes bajas salen de un verde parecido."),
        ColorRGB("#01144f", "Nube alta delgada", "azul oscuro a negro",
                 "Cirros."),
        ColorRGB("#947501", "Nube alta espesa", "café",
                 "Nube de hielo gruesa: topes de tormenta y sistemas frontales."),
        ColorRGB("#a0bea0", "Nube baja", "verde claro a gris",
                 "Nube baja y espesa, de agua."),
        ColorRGB("#afb464", "Nube media espesa", "verde oliva claro",
                 "Nube media y espesa.", en_tira=False),
        ColorRGB("#236e64", "Nube media delgada", "verde oscuro",
                 "Nube media y delgada.", en_tira=False),
        # La tira lo dice porque de noche, en Atacama, casi todo el suelo queda más
        # cerca del recuadro de "Nube baja" que de este (medido el 26-12-2026).
        ColorRGB("#57b6d1", "Superficie (suelo de noche: gris o rosado)", "celeste",
                 "Mar o suelo despejado. De noche el suelo tira a gris o rosado.",
                 de_recuadro=False),
    ],
    "jma_so2": [
        ColorRGB("#ff8001", "SO2 alto, fondo frío", "naranja",
                 "<b>SO2 en altura sobre nubes frías</b>."),
        ColorRGB("#fffcbf", "SO2 alto, fondo tibio", "amarillo claro",
                 "<b>SO2 en altura</b> sobre mar o suelo."),
        ColorRGB("#04fbcd", "SO2 bajo", "verde claro",
                 "<b>SO2 a baja altura</b>. Se confunde con la nube baja: por sí "
                 "solo no basta."),
        ColorRGB("#339966", "Nube baja o media", "verde",
                 "Nube baja o media. <b>Verde no es sinónimo de SO2.</b>"),
        ColorRGB("#a26701", "Nube convectiva", "café",
                 "Nube espesa de gran altura. Tapa el SO2 que haya debajo."),
        ColorRGB("#003366", "Nube alta delgada", "azul oscuro", "Cirros."),
        ColorRGB("#0492a3", "Superficie", "celeste", "Mar o suelo despejado."),
    ],
}

RECETAS = {
    "eumetsat_ash": "EUMETSAT B15-B14 / B14-B11 / B13",
    "jma_so2": "JMA B09-B10 / B13-B11 / B13",
}

# Frase bajo el mapa.
NOTAS = {
    "eumetsat_ash": ("Ash RGB: ceniza rojo a magenta, SO2 verde brillante, "
                     "nube alta espesa café, cirro azul oscuro a negro."),
    "jma_so2": ("SO2 RGB: SO2 en altura naranja o amarillo claro, SO2 bajo verde "
                "claro; el verde común es nube baja o media."),
    # Guía rápida de CIRA (QuickGuide_CIRA_GeoColor_2025update.pdf): de noche la
    # nube baja va en celeste, y las luces salen de una base fija del sensor VIIRS
    # (un corte de luz no se ve).
    "geocolor": ("GeoColor: color casi real de día. De noche es infrarrojo: el celeste "
                 "es nube baja y las luces doradas son una capa fija, no lo que el "
                 "satélite ve ahora."),
}


def nota(producto: str) -> str:
    """La frase del producto sin repetir su nombre, para listas ya rotuladas."""
    return NOTAS[producto].split(": ", 1)[1]

_TITULO = {
    "eumetsat_ash": ("Cómo leer Ash RGB: qué colores indican ceniza", "#ff8866"),
    "jma_so2": ("Cómo leer SO2 RGB: qué colores indican SO2", "#ffb066"),
}

_EXPLICACION = {
    "eumetsat_ash": """
      <b>Receta (EUMETSAT, servida por RAMMB/CIRA)</b><br>
      Rojo: diferencia entre 12,3 y 11,2 µm. La ceniza absorbe más en 11 µm que
      en 12 µm, al revés que el hielo, y por eso sube el rojo.<br>
      Verde: 11,2 menos 8,4 µm. El SO2 absorbe en 8,4 µm y sube el verde.<br>
      Azul: temperatura en 10,3 µm; lo cálido aporta más azul.""",
    "jma_so2": """
      <b>Receta (Agencia Meteorológica de Japón, servida por RAMMB/CIRA)</b><br>
      Rojo: 6,95 menos 7,34 µm. El SO2 en altura absorbe fuerte en 7,34 µm y sube
      el rojo.<br>
      Verde: 10,35 menos 8,50 µm. Lo suben el SO2, la ceniza y también la nube
      baja y media.<br>
      Azul: temperatura en 10,35 µm.""",
}

_CONSEJO = {
    "eumetsat_ash": """
      Busca <i>manchas rojas o magenta que salen de un volcán</i>, siguen varios
      scans y se mueven con el viento. Si hay nube de hielo en la zona la receta
      pierde eficacia. Cruza siempre con GeoColor.""",
    "jma_so2": """
      Busca naranja o amarillo claro que nace en el volcán y se desplaza con el
      viento. Un verde quieto o muy extenso es casi siempre nube. Para cantidades
      de SO2 usa TROPOMI (Sentinel-5P).""",
}

_A = 'target="_blank" style="color:#4a9eff;"'
_FUENTES = {
    "eumetsat_ash": f"""
      &bull; <a href="https://rammb.cira.colostate.edu/training/visit/quick_guides/GOES_Ash_RGB.pdf" {_A}>Guía rápida Ash RGB (RAMMB/CIRA)</a>: colores de esta tabla<br>
      &bull; <a href="https://resources.eumetrain.org/rgb_quick_guides/index.html" {_A}>Guías rápidas RGB (EUMeTrain)</a><br>
      &bull; <a href="https://doi.org/10.1080/01431168908903916" {_A}>Prata 1989: diferencia entre 11 y 12 µm</a>""",
    "jma_so2": f"""
      &bull; <a href="https://rammb.cira.colostate.edu/training/visit/quick_guides/Quick_Guide_SO2_RGB.pdf" {_A}>Guía rápida SO2 RGB (CIRA)</a>: colores de esta tabla. La propia guía dice que su interpretación sigue en estudio<br>
      &bull; <a href="https://sentiwiki.copernicus.eu/web/s5p-products" {_A}>TROPOMI/Sentinel-5P: medición UV independiente</a>""",
}


def tira(producto: str) -> list[tuple[str, str]]:
    """(color, rótulo) de la leyenda de una línea."""
    return [(f.color, f.corto) for f in TABLA_RGB[producto] if f.en_tira]


def leyenda_html(producto: str) -> str:
    """Desplegable "Cómo leer" con la tabla completa. HTML sin sangría: con
    cuatro espacios al inicio de línea Markdown lo mostraría como código."""
    titulo, acento = _TITULO[producto]
    filas = "".join(
        f'<tr><td style="padding:0.25rem 0.5rem; white-space:nowrap;">'
        f'<span style="display:inline-block; width:14px; height:14px; '
        f'background:{f.color}; border:1px solid rgba(255,255,255,0.4); '
        f'border-radius:2px; vertical-align:middle;"></span> {f.nombre_color}</td>'
        f'<td style="padding:0.25rem 0.5rem;">{f.detalle}</td></tr>'
        for f in TABLA_RGB[producto])
    html = f"""
<details style="margin-top:0.4rem; background:rgba(17,24,34,0.55); border:1px solid rgba(255,136,102,0.3); border-radius:8px; padding:0.5rem 0.8rem;">
<summary style="cursor:pointer; font-weight:700; color:{acento}; font-size:0.88rem;">{titulo}</summary>
<div style="font-size:0.82rem; color:#c0ccd8; line-height:1.7; margin-top:0.5rem;">
{_EXPLICACION[producto]}
<table style="width:100%; margin-top:0.6rem; border-collapse:collapse; font-size:0.8rem;">{filas}</table>
<div style="margin-top:0.4rem; font-size:0.76rem; color:#8899aa;">Los colores cambian con la hora, la estación y la latitud.</div>
<div style="margin-top:0.6rem; font-size:0.76rem; color:#8899aa; border-top:1px solid rgba(255,255,255,0.08); padding-top:0.4rem;"><b style="color:#ffaa66;">Consejo:</b>{_CONSEJO[producto]}</div>
<div style="margin-top:0.5rem; font-size:0.72rem; color:#667788; line-height:1.6;"><b style="color:#8899aa;">Fuentes:</b><br>{_FUENTES[producto]}</div>
</div></details>"""
    return "\n".join(l.strip() for l in html.splitlines() if l.strip())
