"""Manuales por vista: qué muestra y cómo interpretarlo.

Cada vista del dashboard tiene un manual breve (~150-200 palabras) que se
renderiza en un `st.expander` colapsado al INICIO de la sección. Incluye:
  - Qué muestra físicamente (radiancia, BTD, producto L2, etc.)
  - Cómo leer colores / features
  - Falsos positivos típicos (sobre todo Chile invierno: cirros, nieve)
  - Referencias bibliográficas / técnicas (link a paper o ATBD)

Filosofía: el operador de turno debería poder abrir el expander en 30s y
saber qué está mirando sin tener que conocer la receta RGB de memoria.

Regla: el manual describe lo que la app hace HOY. Si una función no existe, no se
nombra. `tests/test_manuales.py` compara lo comprobable con el código (pestañas,
ventanas, parámetros, color de la ceniza) y falla si se separan.

Para agregar/editar un manual: toca solo este archivo. Cada vista importa
`render_manual` y lo invoca con su `view_key`.
"""

from __future__ import annotations

import streamlit as st


# ── Manuales por vista ───────────────────────────────────────────
# Estructura: view_key -> (titulo_expander, cuerpo_markdown)
# El titulo_expander aparece como "📖 Cómo interpretar: <titulo>".
# El cuerpo es markdown estandar; puedes usar **bold**, listas, links.

_MANUALS: dict[str, tuple[str, str]] = {
    "operacional": (
        "Vista Operacional",
        """
**Qué muestra**: el último barrido (scan) de GOES-19, el satélite geoestacionario
que mira Chile desde 75,2°W. Hay uno nuevo cada 10 min y la vista busca cada 60 s.
Tiene tres pestañas: **🌎 Nacional**, **🗺️ Por Zona Volcánica** (4 zonas) y
**🔬 Volcán** (4 productos a la vez, cualquier volcán del catálogo).

**Ash RGB** (composición de color de RAMMB/CIRA, sirve de día y de noche):

| Color | Qué suele ser |
|---|---|
| Rojo a magenta | Ceniza |
| Verde brillante | Dióxido de azufre (SO2) |
| Amarillo | Ceniza mezclada con SO2 |
| Celeste | Superficie despejada |
| Azul oscuro a negro | Cirro: nube alta y delgada |
| Café | Nube de hielo alta y espesa |
| Verde claro a gris | Nube de agua baja y espesa |

**SO2 RGB** (receta de la agencia meteorológica japonesa, JMA). **Verde no quiere
decir SO2 por sí solo**:

| Color | Qué suele ser |
|---|---|
| Naranja | SO2 en altura sobre fondo frío (nube) |
| Amarillo claro a blanco | SO2 en altura sobre fondo cálido (suelo, mar) |
| Verde claro | SO2 bajo, **o nube baja: el color es parecido** |
| Verde | Nube baja y media |
| Café claro | Nube convectiva |
| Azul oscuro | Cirro |
| Celeste | Superficie |

Un verde claro es más creíble como gas si nace en el cráter y sigue al viento. Las
leyendas de la app usan esta misma tabla, que sale de la guía de CIRA para el
producto; la guía advierte que su lectura sigue en estudio. En los dos productos
los colores cambian con la hora, la estación y la latitud.

De noche, en Ash RGB, el suelo seco tira a gris o rosado, no a celeste.

**GeoColor**: color casi real de día, para ver columnas y plumas. De noche es
infrarrojo: el **celeste es nube baja** y el gris a blanco, nube alta. **Las luces
doradas son una capa fija**, armada con imágenes de otro satélite: no son lo que se ve
en ese momento. Hay una junto al cráter de **Villarrica** (1,1 km al este y 0,9 km al
norte): salió igual en las 9 noches revisadas, incluso con nube encima. **No la leas como
incandescencia.** No hemos confirmado de qué es.

**Controles de Nacional y Zona**: **💨 Viento (GFS)** dibuja el viento de un nivel
que eliges (300, 500 u 850 hPa; GFS es el modelo meteorológico de NOAA) y **🔥 Hot
spots FDCF** marca los puntos calientes que detecta NOAA (FDCF es su producto de
fuego). Los dos parten apagados.

**Pestaña Volcán**: agrega radio de 0,35° a 3°, viento, anillos y regla. En la
cabecera hay tres estados del volcán: hot spots, señal VOLCAT y calor nocturno.

**Hot spots del volcán**: el **0 va en verde sólo si NOAA vio el cráter** en ese scan y
no marcó fuego. Con nube, o donde NOAA no procesa, sale gris y dice por qué. Un foco con
"FRP no informada" es una detección válida: NOAA no publica la potencia en todas.

**Señal VOLCAT del volcán**: dice si VOLCAT, el sistema de la Universidad de
Wisconsin, dibuja un objeto que toca un disco de 10 km en torno al cráter en su
último cuadro.
- **Naranja**: detecta un objeto anclado al cráter, con área, tope y edad.
- **Ámbar, objeto extenso** (más de 2.000 km²): puede ser un sistema meteorológico
  o la nube de una erupción grande. Revisa el loop VOLCAT.
- **Verde, sin detección**: el cuadro es reciente, no hay nada anclado y NOAA vio el
  cráter despejado. **No descarta una pluma chica**: la mayoría de los volcanes se
  mira con píxel de 2 km.
- **Gris, sin detección con el cráter tapado**: NOAA marcó nube, o no procesó el
  cráter. No descarta ceniza.
- **Gris, marca algo cerca**: nada toca el cráter, pero hay un objeto entre 10 y 30 km,
  con su distancia y rumbo. **No es una detección**: puede ser nube, una pluma ya
  desprendida o de otro volcán. Mira el loop y las cámaras.
- **Ámbar, sin cuadro reciente** (120 min o más) y **gris, no disponible**: no se
  sabe. También es gris si el cráter está en negro, el color que VOLCAT usa para 18 a
  20 km y que no se distingue del fondo.
- Es una detección externa, experimental y no validada por nosotros. **No es una
  alerta del OVDAS.**

**Calor nocturno en el cráter**: indicador propio a 3,9 µm, sólo de noche.
- **Rojo anaranjado**: el cráter emitió más de unos **10 MW** en al menos 2 cuadros
  de la noche y en una cuarta parte o más de los cuadros sin nube fría encima.
- **Azul, bajo el límite**: no se midió calor sobre ese umbral. Una nube baja y tibia
  puede tapar el cráter sin que el indicador lo note. **No es un
  volcán frío**: una actividad débil, como un lago de lava chico, queda aquí.
- **Gris**: sin dato (nube o cuadros que faltan) o de día, cuando no se evalúa.
- Usa un cuadro cada 30 min. Mira siempre hasta qué hora llega la serie.

**📏 Medir hasta dónde llega la ceniza** (pestaña Volcán):
- Cada mapa trae una **barra de escala** en km. En Nacional y Zona la barra es
  **vertical (N-S)**, porque esos mapas están en grados y un km horizontal no mide
  lo mismo en Arica que en Magallanes.
- Prende **📏 Regla** y arrastra desde el cráter hasta el frente de la pluma: la
  línea muestra su largo en km, con error menor a 1,5 % hasta 3° de radio. Sirve en
  los cuatro productos. Para borrarla, tócala y usa la goma, arriba a la derecha.
  Con un scan nuevo se borra sola.
- **Paralaje**: GOES mira Chile de lado y una pluma alta se dibuja corrida **hacia
  el sur**: 0,4 km por cada km de altura en el extremo norte, 1 en Villarrica y 1,3
  en Hudson. Una pluma a 10 km sobre Villarrica aparece unos 10 km al sur. La regla
  no lo corrige.

**Altura de tope, cálculo propio** (debajo de los mapas de Volcán): corre sola si
hay un hot spot en el encuadre; si no, con el botón **Calcular altura de tope**. Baja
unos 78 MB y tarda cerca de 90 s. Sólo mide si los píxeles con firma de ceniza llegan
a **30 km o menos de la cumbre**; lo que queda más lejos se informa con su área y su
distancia, porque puede ser una pluma ya separada. Es indicativa y sólo mide ceniza
opaca en el infrarrojo: no da la altura de una pluma de gas. Un tope bajo la cumbre
no se usa.

**Descargas**:
- **PNG**: imagen con la hora y el encuadre impresos, para informes.
- **GeoTIFF**: la misma imagen con coordenadas, para QGIS. Trae los colores, no
  temperaturas.
- **📸 Captura** (pestaña Volcán): una lámina con Ash RGB, GeoColor y SO2 RGB. No
  incluye VOLCAT.

**Qué confunde**: cirros y nieve pueden verse rojizos en Ash RGB, sobre todo en
invierno. Cruza con el loop: la ceniza nace en el cráter y sigue al viento. **La
falta de hot spots no descarta ceniza**: la ceniza fría no los produce.

**Referencias**:
- [Guía rápida Ash RGB, CIRA (PDF)](https://rammb.cira.colostate.edu/training/visit/quick_guides/GOES_Ash_RGB.pdf)
- [Guía rápida SO2 RGB, CIRA (PDF)](https://rammb.cira.colostate.edu/training/visit/quick_guides/Quick_Guide_SO2_RGB.pdf)
- [Guía rápida GeoColor, CIRA (PDF)](https://rammb2.cira.colostate.edu/wp-content/uploads/2020/01/QuickGuide_CIRA_GeoColor_2025update.pdf)
- [Viento GFS, Open-Meteo](https://open-meteo.com/en/docs/gfs-api)
""",
    ),

    "guardia": (
        "Modo Guardia",
        """
**Qué muestra**: varias zonas o volcanes a la vez, para el turno. Tiene seis
pestañas:
- **🔭 Vigilancia diaria**: las 4 zonas (Norte, Centro, Sur, Austral) con el mismo
  producto. Se puede cambiar el producto o dejarlo rotar cada 15 s.
- **🌎 Chile (vista nacional)**: el país completo en un producto, con los hot spots
  de NOAA y la distancia del más cercano al volcán que elijas.
- **🌋 VOLCAT por zona**: arriba, cuántos volcanes tienen señal VOLCAT y cuáles;
  abajo, la altura, carga, probabilidad o tamaño de partícula de cada zona.
- **🗺 Mosaico 5 prioritarios**: Nevados de Chillán, Villarrica, Calbuco, Llaima y
  Cordón Caulle, cada uno con Ash RGB, GeoColor y SO2 RGB. **Hi-res** cambia GeoColor
  por una imagen nuestra: de día, visible de 0,5 km; de noche, un infrarrojo de 2 km,
  más grueso que RAMMB. Cada celda dice su hora.
- **🔬 Volcán (4 productos)**: GeoColor, Ash RGB, SO2 RGB y VOLCAT a la vez, para uno
  de los 8 prioritarios. El orden sigue las preguntas de una emergencia: ¿hay
  columna? (GeoColor), ¿es ceniza? (Ash RGB), ¿puede haber gas? (SO2 RGB), ¿qué
  altura? (VOLCAT). La cabecera trae la señal VOLCAT y el calor nocturno.
- **🎞 Loop 2h**: los últimos 12 scans (2 h) de uno de los 8 prioritarios, a unos
  38 km del cráter. Presiona **▶ Play**. No se descarga: para eso está Loops
  descargables.

Para un volcán fuera de los 8 prioritarios, o para ampliar el radio y medir con la
regla, usa **Vista Operacional, pestaña Volcán**. Ahí también está explicado cómo
leer los colores, la señal VOLCAT y el calor nocturno.

**VOLCAT sin dibujo es lo normal**: dibuja cuando cree ver ceniza o polvo, y a veces
también pinta nubes. Sus cuadros llegan 30 a 50 min después del scan. Que no dibuje
**no descarta una pluma chica**.

**Modo Sala** (botón rojo **🖥**): la misma información a pantalla completa y sin
controles. Se sale con **✖ Salir**, arriba a la izquierda. En la rotación `tv=1` una
franja superior trae la leyenda, el resumen VOLCAT y un semáforo con la edad de la
imagen **más vieja** en pantalla: verde hasta 32 min, que es lo normal en RAMMB, ámbar
después y rojo desde 45. Con VOLCAT los cortes son 60 y 120 min.

| Dirección | Qué proyecta |
|---|---|
| `?vista=guardia&fullscreen=1&tv=1` | 10 láminas, 12 s cada lámina: las 4 zonas en Ash RGB, GeoColor y SO2 RGB; la altura VOLCAT por zona; los 5 del mosaico, uno por lámina; y la altura VOLCAT de esos 5 |
| `?vista=guardia&fullscreen=1&tv=chile&volcan=Villarrica` | Chile completo, cambia de producto cada 15 s |
| `?vista=guardia&fullscreen=1&tv=mosaico` | El mosaico de 5, cambia de producto cada 10 s |
| `?vista=guardia&fullscreen=1&tv=volcan&volcan=Villarrica` | Un volcán con Ash RGB, GeoColor y SO2 RGB fijos |

**Enlaces directos a una vista**: `?vista=` acepta `operacional`, `guardia`,
`comparador`, `evento`, `heatmap`, `replay`, `backfill`, `ash`, `volcat`, `loops` y
`series`. Con `&fullscreen=1` se oculta el menú. `&volcan=` abre ese volcán en Vista
Operacional (cualquiera del catálogo) y, sólo para los 8 prioritarios, en Modo Guardia,
Modo Evento y las direcciones `tv=chile` y `tv=volcan`. Por ejemplo,
`?vista=guardia&volcan=Lascar`. En las demás vistas el volcán se elige a mano. La
dirección guarda también la pestaña, pero no los interruptores (viento, anillos, regla).
**El botón Atrás del navegador no cambia de vista**: usa el menú.

**Diamantes rojos**: hot spots de NOAA. Su ausencia no descarta ceniza.

**Referencias**:
- [Hot spots y fuego de GOES-R, NOAA](https://www.goes-r.gov/products/baseline-fire-hot-spot.html)
- [VOLCAT, Universidad de Wisconsin](https://volcano.ssec.wisc.edu/)
""",
    ),

    "comparador": (
        "Comparador",
        """
**Qué muestra**: dos imágenes del **mismo producto** (Ash RGB, GeoColor o SO2 RGB)
en un cuadro de unos 38 km en torno al volcán. Tiene cuatro pestañas:
- **⏱ Antes / Después**: un volcán en dos momentos de las últimas 6 h.
- **🌋 2 Volcanes**: dos volcanes a la misma hora. Si los dos muestran lo mismo,
  probablemente es nube.
- **🔥 Diff Temporal**: resta los colores de dos momentos del mismo volcán. Brillante
  es que cambió mucho, oscuro es que no cambió.
- **📅 vs Baseline**: el último scan contra la misma hora de hace 1, 3, 7, 14 o 21
  días. Ese día no es "normal" por definición: si había pluma, la comparación no
  sirve.

**Volcán**: todo el catálogo. Los 8 prioritarios van primero, con ★. Puedes escribir
el nombre para buscar.

**Cuidado con la resta**: también marca nubes que se movieron, el avance del día y la
sombra. Es una resta de colores, no de temperaturas, y no distingue ceniza. Para
kelvin usa **Ash + BTD**.

**Para comparar productos distintos** (por ejemplo, Ash RGB contra GeoColor) usa la
pestaña **Volcán** de Vista Operacional, que muestra los cuatro juntos.
""",
    ),

    "evento": (
        "Modo Evento",
        """
**Qué muestra**: un solo volcán en crisis, en una pantalla que se actualiza cada
60 s. Cubre los **8 volcanes prioritarios**. Para otro, usa Vista Operacional,
pestaña Volcán.

**Qué trae**:
- **Marcar inicio del evento**: empieza a contar el tiempo. La marca **queda
  en la dirección de la página**: se conserva al recargar y en pantalla completa. Si
  cambias de vista, se quita de la dirección.
- **Tres productos**: Ash RGB, GeoColor y SO2 RGB, en un cuadro de unos 44 km.
- **Tabla de hot spots de NOAA** a 50 km o menos, **ordenada por distancia al
  cráter**. Trae temperatura y FRP (potencia radiativa del fuego, en MW), o "no
  informada" si NOAA no la publica. El FRP máximo está en el recuadro de arriba.
- **⊙ Anillos**: 5, 10 y 25 km, los que caben en el cuadro.
- **💨 Viento**: parte apagado; al prenderlo dibuja 300, 500 y 850 hPa sobre el Ash
  RGB.

**No muestra la altura de la pluma**. Está en la página **📏 VOLCAT** y en el panel
VOLCAT de la pestaña Volcán (Vista Operacional o Modo Guardia).

**Compartir**: copia la dirección, por ejemplo `?vista=evento&volcan=Villarrica`. El
que la abre ve el mismo volcán y, si la marcaste, la misma hora de inicio.

**Cómo leer los hot spots**: una explosión con ceniza fría puede no producir ninguno.
Cero hot spots no significa que no haya columna. "s/d" es que no se pudo consultar.

**Referencias**:
- [Hot spots y fuego de GOES-R, NOAA](https://www.goes-r.gov/products/baseline-fire-hot-spot.html)
- [VOLCAT, Universidad de Wisconsin](https://volcano.ssec.wisc.edu/)
""",
    ),

    "heatmap": (
        "Pulso térmico y panorama de actividad",
        """
Dos lecturas de los hot spots de NOAA (producto FDCF de GOES-19) para los **8
volcanes prioritarios**, a 50 km o menos de cada cráter.

**1) Pulso térmico de las últimas 48 h**: la curva es el FRP (potencia radiativa del
fuego, en MW) sumado en torno a cada volcán, con un punto cada 10 min. Muestra cuándo
parte y cuándo crece una emisión de lava. Los satélites polares (MODIS, VIIRS) son
más sensibles, pero pasan pocas veces al día.

**2) Panorama de 7 días**: el color es **cuántos scans tuvieron detección** ese día
en ese volcán. Muchos scans indican señal sostenida. Una celda aislada suele ser un
incendio cercano o un reflejo del sol.

**Lo que no dice**:
- **Cero es lo habitual y no es calma**: el producto busca superficies muy calientes,
  como lava expuesta o incendios. No ve ceniza fría, gas ni fumarolas.
- Un día sin datos, uno incompleto y uno completo sin detección tienen **colores
  distintos**: mira la leyenda antes de leer una celda sin detección.
- Si la página avisa que el dato está vencido, la falta de señal no vale.
- Para calor débil usa VRP Chile o MIROVA. De noche, mira también el calor nocturno en
  el cráter (Vista Operacional, pestaña Volcán).

**De dónde sale**: una tarea automática programada cada 10 min guarda la serie; puede
correr con atraso. La página muestra la hora de la última actualización.

**Referencias**:
- [Documento del algoritmo de fuego de GOES-R, NOAA (PDF)](https://www.star.nesdis.noaa.gov/goesr/documents/ATBDs/Baseline/ATBD_GOES-R_FIRE_v2.6_Oct2013.pdf)
- [MIROVA](https://www.mirovaweb.it/)
""",
    ),

    "replay": (
        "Replay por fecha",
        """
**Qué muestra**: los scans de GOES-19 (GeoColor, Ash RGB o SO2 RGB) sobre cualquier
volcán del catálogo, en el **día y la ventana horaria** que elijas. Sirve para
revisar después qué se vio.

**Cómo usarlo**:
- **Volcán**: arriba van las sugerencias ★; más abajo, todo el catálogo.
- **Radio**: de 0,25° a 3°.
- **Día** y **ventana horaria** en hora de Chile. Debajo aparece el mismo tramo en
  UTC.
- Recorre con la barra o con **◀ ▶** (un scan son 10 min).
- **📏 Regla**: arrastra sobre la imagen para medir en km. No corrige el paralaje.

**Hasta dónde llega el archivo**: lo dice la vista en cada visita. Medido el
15-11-2026: tramo continuo desde el 01-09-2026 y, antes, días sueltos hasta julio de
2025. RAMMB sigue listando algunos días cuyas imágenes ya borró; la vista lo
comprueba. **Si un día no está, lo dice y no muestra otro en su lugar.**

**Lo que no hace**: no trae hot spots ni altura de esa fecha, y no decide si hay
pluma. Para bajar una animación reciente usa **Loops descargables**. Para eventos ya
armados con hot spots, **Backfill histórico**.

**Referencia**:
- [RAMMB Slider, fuente de las imágenes](https://slider.cira.colostate.edu/)
""",
    ),

    "backfill": (
        "Backfill histórico",
        """
**Qué muestra**: eventos pasados que ya fueron armados y guardados. Hoy hay dos:
**Villarrica 7-jun-2026** y **Láscar 8-feb-2026**.

**Cómo usarlo**: elige el evento, la vista (volcán o zona) y mueve la barra de
tiempo. Los productos son GeoColor, Ash RGB, SO2 RGB, BTD y VOLCAT. Los hot spots y
la altura VOLCAT aparecen sólo si se guardaron con el evento.

**Cómo agregar un evento** (lo hace quien mantiene la app, no el turno):
1. Correr el script con la fecha y las horas en UTC:
   `python scripts/build_backfill.py --date 2026-02-08 --start 10:36 --end 19:00 --volcan Lascar --zone norte`
2. Agregar `--include-hotspots`, `--include-volcat` o `--include-volcat-height` si se
   quieren esos datos. La altura VOLCAT sólo existe para unos 30 días atrás.
3. Si RAMMB ya no tiene la fecha, `--l1b-fallback` rehace los productos con los datos
   crudos de NOAA. En ese caso GeoColor es una aproximación.
4. El script deja imágenes PNG y un `manifest.json` en `out_backfill/`. Se suben a una
   publicación (release) de GitHub y se agrega su nombre a `AVAILABLE_BACKFILLS`, en
   `dashboard/views/backfill_viewer.py`.

Para mirar un día cualquiera sin armar nada, usa **Replay por fecha**.

**Referencia**:
- [Archivo de GOES en AWS, NOAA](https://registry.opendata.aws/noaa-goes/)
""",
    ),

    "ash": (
        "Ash + BTD (temperaturas K)",
        """
**Qué muestra**: productos calculados por nosotros desde las bandas infrarrojas
crudas de GOES-19, en kelvin (K). La cuenta central es la **BTD** (diferencia de
temperatura de brillo): 11,2 µm menos 12,3 µm. La ceniza fina de silicato la vuelve
negativa; el hielo y el agua, positiva.

**Mira la hora del recuadro de arriba**: es la del inicio del scan. Una escena guardada
de más de 30 min no se abre sola. **Descargar imagen fresca** (unos 100 MB) baja el
último scan completo.

**Pestañas**:
- **Ash RGB**: calculado por nosotros con la receta de la guía de CIRA. Rojo a magenta
  es ceniza; el tono puede variar un poco respecto del de Vista Operacional.
- **Ash/SO2 RGB**: otra composición, con la receta de EUMETSAT. Rojo es ceniza y verde
  agua es SO2. **El desierto sale casi del color del SO2**, aquí y en Ash RGB.
- **BTD Split-Window**: **rojo y naranja son negativos, posible ceniza bajo −1 K**.
  Blanco es cerca de cero. **Celeste y azul son positivos: nube**.
- **SO2**: temperatura en 8,4 µm menos 11,2 µm. Bajo −3 K es señal, **no confirma
  gas**: el suelo seco y la nube también la dan.
- **Señal BTD**: débil entre −1 y −0,5 K, candidato a ceniza bajo −1 K. Sólo esta
  pestaña descarta lo más frío que 200 K (topes de nube muy altos y espacio). El mapa
  y el conteo de BTD no aplican ese filtro.

El valor exacto aparece al pasar el cursor sobre el mapa de BTD.

**Cómo leerlo**:
- **Un candidato no confirma ceniza**: cirros y nieve dan la misma BTD. Mira si nace
  en el cráter y si se mueve con el viento.
- **Que no haya señal no descarta una pluma**: la ceniza espesa o con mucho hielo deja
  la BTD cerca de cero, y las plumas de 1 a 2 km no se distinguen con píxel de 2 km.
- El recuadro de arriba **cuenta píxeles** bajo −1 K y cuántos están a 100 km o menos de
  un volcán. No dice si hay actividad: el desierto frío también suma píxeles.

**Referencias**:
- [Prata 1989, ceniza con 11 y 12 µm](https://doi.org/10.1080/01431168908903916)
- [Documento del algoritmo de ceniza de GOES-R, NOAA (PDF)](https://www.star.nesdis.noaa.gov/goesr/documents/ATBDs/Baseline/ATBD_GOES-R_VolAsh_v3.0_July2012.pdf)
""",
    ),

    "volcat": (
        "VOLCAT (altura de pluma)",
        """
**Qué muestra**: **VOLCAT**, el sistema de la Universidad de Wisconsin (SSEC/CIMSS)
que detecta nubes de ceniza y estima cuatro cosas:
- **Altura** del tope, en km sobre el nivel del mar (no sobre el cráter).
- **Carga**: gramos de ceniza por metro cuadrado de columna.
- **Probabilidad** de que sea ceniza, en %.
- **Radio efectivo**: tamaño de la partícula, en µm.

**Llega 30 a 50 min después del scan.** Es el tiempo de proceso de SSEC, no una caída.

**Cómo leerlo**:
- **Sin dibujo es lo normal** y **no descarta una pluma chica**.
- **Con dibujo tampoco basta**: pinta lo que toma por ceniza o polvo, y a veces es nube.
  En el Altiplano pasa seguido, sin erupción. Revisa si nace en el cráter.
- La altura sale de comparar la temperatura de la nube con la del aire a cada nivel.
  Con ceniza delgada es más incierta.
- **Resolución**: Copahue, Calbuco y Planchón-Peteroa tienen sector propio (píxel de
  imagen de 250 a 500 m). El resto usa uno regional de 2 km. El infrarrojo de GOES
  mide a 2 km en todos los casos.
- Sirve para **dimensionar la columna y priorizar el turno**, no para la aviación (ver
  más abajo).

**Señal VOLCAT por volcán**: el resumen de los 44 volcanes está en Modo Guardia, 🌋
VOLCAT por zona. Vista Operacional explica cada estado.

**Avisos de ceniza (VAA)**: son mensajes para la aviación. **Que no haya aviso no dice
nada del estado del volcán**: puede haber ceniza a baja altura sin aviso.

**Altura propia** (botón **Calcular tope de pluma propio**): tres métodos nuestros que
sirven para contrastar. Son **indicativos** y no reemplazan a VOLCAT. No miden plumas
de gas, y piden que la firma de ceniza llegue a 30 km o menos de la cumbre.

**🎞 Loop VOLCAT** (debajo del último cuadro, en modo **Volcán** o
**Zona**): anima las últimas **2, 3, 6 o 12 h**, o **1, 3, 10 o 16 días**, del
producto elegido, con el mismo volcán y acercamiento (o la misma zona) de
arriba. Sirve para ver hacia dónde se mueve la pluma y si la columna crece o
se corta entre un cuadro y otro; con 10 días, para ver la evolución de un
volcán de un día a otro.
- Hasta 12 h entran todos los cuadros (uno cada 10 min). En ventanas de días
  se toma **un cuadro real por paso**: uno cada 30 min en 1 día y uno por
  hora desde 3 días (10 días = 240 cuadros, ~90 MB; 16 días = 384
  cuadros, ~150 MB la primera vez). Cada
  cuadro conserva su propia hora; si en un paso SSEC no publicó nada, el
  cuadro siguiente avisa el salto.
- SSEC guarda unos **30 días** de VOLCAT: más atrás no hay loop posible.
1. Elige la ventana y la velocidad y presiona **Generar loop**.
2. Se ve en pantalla el mismo GIF que se descarga; abajo están los botones
   **GIF** (para correo o web) y **MP4** (más liviano, para informes y
   presentaciones).
3. Cada cuadro trae impreso: volcán y radio (o zona), sector VOLCAT, hora
   UTC y hora de Chile, barra de escala en km y la barra de color del
   producto al costado (no encima de la cordillera). En **Zona** la barra de
   escala es **vertical (N-S)**: en 5 a 13 grados de latitud un km
   horizontal no mide lo mismo arriba que abajo del mapa.
4. **📏 Medir sobre un cuadro del loop** (desplegable bajo las descargas):
   elige un cuadro y se dibuja como mapa. En modo Volcán está en km del
   cráter con la regla prendida: arrastra del cráter al frente de la pluma
   y la línea muestra su largo en km. En Zona queda en grados con barra N-S
   y sin regla.

Cómo leerlo:
- **Cuadro sin dibujo es lo normal** y no descarta una pluma chica.
- La ventana termina en el **último cuadro que publicó SSEC**, no en la hora
  actual (SSEC publica con 30 a 50 min de atraso); la página dice esa edad.
- Si SSEC **no publicó** algún cuadro, o no se pudo bajar, la página lista
  las horas que faltan y **el loop no las rellena**: salta, y el cuadro
  siguiente dice "Salto de N min: faltan K cuadros antes de este". Un loop
  rellenado mostraría una pluma quieta que nadie observó.
- Si SSEC no responde, no hay loop y la página lo dice como falla del dato.
- El **GIF** guarda los colores de la escala **exactos** (tiene sólo 256
  colores y se reservan para la escala): un píxel de la pluma se lee contra
  la barra igual que en el producto. El **MP4** comprime con pérdida y puede
  correr levemente los colores: sirve para presentar, no para leer alturas.
- En los sectores regionales (todos menos Copahue, Calbuco y
  Planchón-Peteroa) el píxel es de 2 km: al acercar se ven los cuadros del
  dato, a propósito (no se suaviza, porque mezclar colores inventaría
  alturas).

**⛔ Este sistema NO se usa para alerta aeronáutica ni para definir niveles de
vuelo.** La altura propia es indicativa, con banda fiable sólo entre 3 y 12 km, y
tiende a quedar 0,4 a 0,8 km bajo el tope real, porque el infrarrojo recibe emisión de
toda la capa. El VOLCAT de esta página es una imagen, no el dato numérico certificado.

La información aeronáutica oficial la emite el **VAAC Buenos Aires** (centro de avisos
de ceniza volcánica del SMN de Argentina, que cubre Chile). Este dashboard apoya la
decisión **humana** de alerta técnica volcánica de SERNAGEOMIN.

**Referencias**:
- [VAAC Buenos Aires](https://www.smn.gob.ar/vaac/buenosaires/inicio.php)
- [VOLCAT, Universidad de Wisconsin](https://volcano.ssec.wisc.edu/)
- [Pavolonis y otros 2013, altura y carga de ceniza](https://doi.org/10.1002/jgrd.50173)
- [Pavolonis y otros 2015, detección por objetos](https://doi.org/10.1002/2014JD022969)
""",
    ),

    "loops": (
        "Loops descargables",
        """
**Qué muestra**: una animación de los últimos scans, para verla en pantalla o bajarla
para un informe.

**Cómo usarlo**:
1. Elige el producto: GeoColor, Ash RGB, SO2 o BTD.
2. Elige la duración: **1, 2, 3, 6, 8, 10 o 12 horas**. No hay loops de 24 h.
3. Elige la cobertura: Chile, una zona o un volcán (radio de 0,5° a 3°).
4. Presiona **Cargar animación** y mírala con ▶.
5. Abre **⬇ Descargar animación / frames** y genera el archivo:
   - **MP4**: video liviano, recomendado para informes y presentaciones. Puedes elegir
     la velocidad.
   - **GIF**: para correo o web. Pesa más.
   - En MP4 y GIF de un volcán, un km mide lo mismo a lo ancho y a lo alto: la barra de
     escala sirve en las dos direcciones.
   - **ZIP**: las imágenes sueltas, sin texto encima, con una tabla de coordenadas.

**✨ 0,5 km (hi-res)**: sólo para GeoColor de los 8 prioritarios. Tiene más detalle,
pero guarda un cuadro por corrida de un proceso que se atrasa: puede haber uno o dos en
12 h. Muestra todo lo guardado, sin respetar la duración ni el radio elegidos.

**Ojo con el BTD de esta página**: lo entrega RAMMB ya coloreado y usa 10,3 menos
12,3 µm. **Sus colores van al revés que en Ash + BTD**: lo negativo (posible ceniza,
pero también suelo desértico) es magenta, y el rojo es positivo. Para
valores en kelvin usa **Ash + BTD**.

**Loop de VOLCAT** (altura de pluma): está en la página **📏 VOLCAT**. Para una fecha
anterior usa **Replay por fecha**, que no se descarga como animación.

**Referencia**:
- [RAMMB Slider, fuente de las imágenes](https://slider.cira.colostate.edu/)
""",
    ),

    "series": (
        "Series de tiempo",
        """
**Qué muestra**: qué porcentaje de los píxeles en torno a un volcán tiene el **color**
de la ceniza (rojo en Ash RGB) o verde dominante (en SO2 RGB), scan a scan, en las
últimas 1, 3, 6, 12 o 24 h. Se calcula al presionar **Calcular**.

**No trae hot spots ni FRP**. Para eso usa **Heatmap actividad**.

**Cómo leerlo**:
- Mira **los cambios bruscos**, no el valor. Con los 8 prioritarios sin actividad el
  porcentaje de rojo dio entre 10 y 95 %: **ningún umbral fijo sirve**.
- Las dos imágenes de abajo son el pico y el último scan. Confirma ahí si el color nace
  en el cráter o es nube.
- **La serie de SO2 cuenta sobre todo nube baja y media**, que en ese producto también
  es verde. No la uses como medida de gas: el SO2 en altura sale naranja o amarillo y
  la cuenta no lo ve.
- Si subes el radio, el porcentaje cambia aunque la pluma sea la misma.

**Descarga**: tabla CSV con hora UTC, hora de Chile y porcentaje.

**Para una magnitud** usa la altura o la carga de **📏 VOLCAT**.
""",
    ),
}


# Una sola lista, al pie de todos los manuales: la sigla aparece en cualquier vista.
_SIGLAS = """
**Siglas y palabras en inglés**: **ABI**, la cámara de GOES-19 · **Ash**, ceniza ·
**BTD**, diferencia de temperatura de brillo entre dos bandas infrarrojas · **FDCF**,
producto de fuego de NOAA, de donde salen los hot spots · **FRP**, potencia radiativa
del fuego, en MW · **GFS**, modelo del tiempo de NOAA · **Hot spot**, punto caliente ·
**L1b**, dato calibrado del satélite, antes de armar productos · **RAMMB/CIRA**, centro
de Colorado que arma las imágenes a color · **RGB**, imagen que combina bandas en rojo,
verde y azul · **Scan**, barrido completo del satélite, uno cada 10 min · **SSEC/CIMSS**,
centro de Wisconsin que hace VOLCAT · **UTC**, hora universal · **VAA**, aviso de ceniza
para la aviación.
"""


def render_manual(view_key: str) -> None:
    """Renderiza el manual de una vista como expander colapsado.

    Llamar al PRINCIPIO del `def render()` de cada vista, antes de
    cualquier toolbar/selector. Si la view_key no existe en _MANUALS,
    no renderiza nada (silent skip, evita romper la pagina).

    Args:
        view_key: slug de la vista. Ver _MANUALS keys arriba.
    """
    if view_key not in _MANUALS:
        return
    title, body = _MANUALS[view_key]
    with st.expander(f"📖 Cómo interpretar: {title}", expanded=False):
        st.markdown(body + _SIGLAS, unsafe_allow_html=False)
