# S42b: METimage y MERSI-3 sobre Nevados de Chillán. 25-12-2026

**Rótulo de la parte 1: NO DECIDIBLE.** El archivo de METimage en SLIDER parte el 08-12-2026 y las 9 emisiones con hora conocida son del
14-10 al 13-11. No se miró la zona del cráter en ninguna fecha con emisión, así que no hizo falta fijar un criterio.

**Corrección del mismo día:** esas pasadas de MERSI-3 no tienen opción de mostrar la emisión conocida; ver §4 y `criterio_mersi3_2026-12-25.md`.

**Lo útil:** los datos originales de esas fechas existen. Y el mejor candidato no es METimage, es **MERSI-3 de FY-3F**, que pasó 2 minutos
antes de la imagen fina del 18-10, 10 antes de la del 13-11 y 14 antes de la del 08-11, con píxel térmico de 250 m.

## 1. Lo físico

Una bocanada fría sólo enfría el píxel en la fracción que ocupa. La del 14-10 medía 0,10 km²: llena un 2 % de un píxel de GOES (unos
6 km² sobre Chillán), un 20 % de uno de METimage con el ángulo de ese día y más de uno de MERSI-3. Ahí está la ganancia de los polares.

El límite pasa a ser la hora. Una bocanada vive minutos, y con 10 m/s de viento (valor supuesto, para dar escala) se corre 6 km en 10
minutos. METimage cruza Chile entre las 13:15 y las 14:30 UTC, casi siempre 40 a 90 minutos antes que Sentinel-2 y Landsat: no ver la nube
con ese desfase no probaría nada. FY-3F cruza media hora más tarde que METimage y por eso coincide mejor.

## 2. METimage en SLIDER

### Ubicación: 1,9 km de error, justo bajo el límite de 2 km

- La configuración de SLIDER **no declara** la proyección de este sector (`js/define-products.js`: los sectores geoestacionarios traen
  `lat_lon_query` y éste no). Se dedujo de la capa de costas del mismo sector: ortográfica polar sobre esfera, girada 20 grados, con el
  disco de 16.000 px en zoom 4. Sin parámetros libres, la mediana contra la costa de OpenStreetMap cerca de Chile es 1,07 px.
- Cráter: columna 13.001, fila 11.995; tile `04/011_013.png`, a 5 px de su borde inferior.
- Un píxel del mosaico mide ahí **0,80 km de este a oeste y 1,33 km de norte a sur**: SLIDER ya perdió los 500 m del instrumento.
- Contra la imagen misma, en 5 tramos de costa entre 35,5 y 36,7° S y 4 fechas (8 calces aceptados): mediana **1,88 km**, máximo 1,99.
  Es casi todo un corrimiento parejo de 1,8 km hacia el oeste y 0,4 al norte. No se corrigió.
- **Salvedades.** Los rasgos son tramos de una misma costa: ningún lago dio calce por la nube y no se midieron volcanes. En la cumbre
  puede sumarse el efecto de la altura, que no se comprobó. El criterio de calce se ajustó durante el trabajo: la primera versión, con otra
  proyección, daba unos 5 km. Los 1,07 px son del contorno; los 1,9 km, de la imagen.

![Calce con la costa](figuras/calce_costa_2026-12-19.png)

### Hora real: la da la órbita, y el sello del mosaico va atrasado

El píxel de Chillán cambia dos veces al día, en el primer mosaico posterior a cada pasada, y queda igual hasta la siguiente.

| Sello SLIDER | Pasada por TLE | Nubes de GOES-19 sobre el mar | Gránulo EUMETSAT |
|---|---|---|---|
| 13-12 14:13:58 | 13:33:10 | 13:35 | 13:32:59 a 13:33:59 |
| 21-12 14:48:58 | 14:07:40 | 14:07 | no consultado |

- **El sello va unos 41 minutos después de la pasada diurna** y unos 10 después de la nocturna (13-12: 02:13:30 contra 02:23:59).
- Incertidumbre: menos de 1 minuto con TLE y gránulo; unos 5 minutos con las nubes solas. Las nubes se compararon entre 34 y 40° S y
  82 y 75° O, sin leer GOES sobre Chillán. Esa comprobación repite además, por otra vía, que la ubicación está bien.

### Archivo

- `band_vii37`: 17 días, del 08-12 al 24-12-2026. `band_vii39`: la misma lista.
- Los índices por hora de las 9 fechas con emisión, del 03-12 y del 07-12 responden 404. No se probó tile por tile en esas fechas,
  porque sin índice no se conoce el sello.
- Los tiles existen de verdad: se bajaron en 13 días distintos del 09 al 24-12. **No se pidió ningún tile del 15 ni del 18-12.**

### Qué permite el PNG

Permite ubicar y ver nubes por forma y contraste: la paleta es ordenada, más índice es más frío. No permite medir temperatura ni restar
11 menos 12 µm: no se conoce la tabla de conversión, cada banda usa otra paleta, son 8 bits y está remuestreado.

## 3. Qué pasada sirve para cada emisión

Desfase respecto de la imagen fina (negativo: el polar pasó antes). Entre paréntesis, ángulo cenital y píxeles que cubriría la
elipse mayor. Es geometría con TLE del 24-12 llevado hacia atrás; coincide con los gránulos revisados.

| Fecha | Área km² | % de un píxel GOES | METimage | MERSI-3, FY-3F |
|---|---|---|---|---|
| 14-10 | 0,10 | 2 | -39 min (38°; 0,2) | -35 min (17°; 1,4) |
| 16-10 | 0,57 | 9 | -71 min (26°; 1,7) | +37 min (61°; 1,4) |
| **18-10** | 0,03 | 1 | -12 min (55°; 0,03) | **-2 min** (21°; 0,4) |
| 24-10 | 0,27 | 4 | -46 min (30°; 0,7) | -27 min (4°; 4) |
| 29-10 | 0,31 | 5 | -50 min (25°; 1,0) | -22 min (4°; 5) |
| 31-10 | 0,82 | 14 | -91 min (39°; 1,7) | +40 min (68°; 1,1) |
| 02-11 | 0,57 | 9 | -13 min (46°; 0,9) | +20 min (39°; 5) |
| **08-11** (informativa) | 3,73 | 62 | -56 min (14°; 14) | **-14 min** (19°; 51) |
| 10-11 | 0,43 | 7 | -88 min (46°; 0,7) | -42 min (39°; 3) |
| **13-11** | 3,27 | 54 | -60 min (8°; 13) | **-10 min** (25°; 40) |

- La coincidencia más ajustada (18-10) es también la emisión más chica, bajo un velo de nube alta. Las dos más grandes quedan a 10 y
  14 minutos, y la del 13-11 podría ser meteorológica según S41. **Ninguna fecha es buena en todo.**
- La hora del 08-11 es 14:53 (catálogo STAC de Sentinel-2), no 14:43.

**Hacia adelante**, hasta el 31-01-2027, coincidencias de 10 minutos o menos con Sentinel-2 o Landsat y ángulo de hasta 50°: FY-3F el
**05-01 con Landsat 9 (-7 min, 3°)**, el **09-01 con Sentinel-2A (-2 min, 38°)** y el 19-01 con Sentinel-2A (+6 min, 47°). METimage, ninguna.

## 4. Datos originales

Consultado el 25-12-2026. **[C]**: comprobado por esta sesión. **[S]**: leído en la página o API oficial por un subagente, sin repetir.

| | METimage (MetOp-SG A1) | MERSI-3 (FY-3F, FY-3H) |
|---|---|---|
| Producto | VII-1B-RAD, nivel 1B, [EO:EUM:DAT:0464](https://user.eumetsat.int/catalogue/EO:EUM:DAT:0464) [S] | L1 `0250M`, más `GEOQK` con la geolocalización [S] |
| Estado | [preoperacional](https://user.eumetsat.int/news-events/news/pre-operational-release-of-metop-sga-1-me-timage-l1-global-data) [S] | publicado [S] |
| 11 y 12 µm | 10,69 y 12,02 µm a 500 m; ruido 0,05 K [S] | 10,8 y 12,0 µm a **250 m**; ruido 0,30 K, [NSMC](https://www.nsmc.org.cn/nsmc/en/instrument/MERSI-3.html) [C] |
| Desde | 27-08-2026 [S] | FY-3F 30-01-2024; FY-3H 01-06-2026 [S] |
| Cubre Chile | sí, gránulos del 18-10, 02-11 y 13-12 [C] | sí, gránulo del 18-10 14:40 [C]; 14-10, 24-10, 29-10, 02-11, 08-11 y 13-11 [S] |
| Demora | unos 45 min [S] | FY-3F 30 a 74 min; FY-3H hasta 12 h [S] |
| Formato | netCDF-4 en ZIP, 1 minuto [S] | HDF, 5 minutos [S] |
| Tamaño | 76 a 78 MB de día [C] | 788 MB más unos 400 de `GEOQK` [S] |
| Licencia | [CC-BY-4.0](https://www-cdn.eumetsat.int/files/2026-01/45173%20-%20Data_Policy.pdf), gratis [S] | gratis; **licencia general no encontrada** [S] |
| Cuenta | [registro web](https://user.eumetsat.int/register): usuario, correo, nombre, tipo de organización, país, clave y aceptar condiciones [S] | [formulario](https://img.nsmc.org.cn/PORTAL/NSMC/DATASERVICE/ApplicationForms/Fengyun_satellite_data_requirement_form.doc) por correo: país, organización, nombre, dirección, teléfono y objetivo; verifican identidad y tardan unos 7 días hábiles [S] |
| Límite | no encontrado | [30 GB diarios](https://satellite.nsmc.org.cn/DataPortal/en/support/faq.html) [S] |

- **¿Se distribuyen fuera de China los 250 m a 10,8 y 12,0 µm?** El catálogo público los lista sobre Chile y la consulta responde desde acá
  sin cuenta. La FAQ dice que el registro da acceso a todo lo publicado [S]. **La descarga con cuenta extranjera no se probó.**
- El archivo de 250 m trae ambas bandas (`EV_250_Emissive_b24` y `b25`), según su
  [guía](https://img.nsmc.org.cn/PORTAL/NSMC/DATASERVICE/OperatingGuide/FY3F/FY-3F_L1_Data_Instruction_MERSI-III.pdf) [S].
- FY-3H cruza cerca de las 14 h locales y no coincide con Sentinel-2 ni Landsat.

### Pasos, si Nicolás decide pedirlas

1. **EUMETSAT** (liviana): registrarse en el enlace, confirmar el correo, aceptar condiciones y generar la clave en el Data Store. La clave
   va en variable de entorno y con fila en el registro de credenciales. Primer pedido: 02-11, gránulo de 14:19:59, unos 76 MB.
2. **NSMC** (con datos personales e institucionales): llenar el formulario, mandarlo a iusc_nsmc@cma.gov.cn y esperar la revisión.
   Conviene consultar antes en SERNAGEOMIN, porque pide organización y verificación de identidad. Primer pedido: 18-10 14:40, 08-11 14:35
   y 13-11 14:40, unos 3,6 GB con geolocalización.

**Recomendación, corregida el 25-12 al calcular el poder** (`criterio_mersi3_2026-12-25.md`): **no pedir la cuenta de NSMC por estas fechas.** Las
tres pasadas cercanas de FY-3F son anteriores a la imagen fina. Con el viento de esos días, la nube del 18-10 no había salido y la del 08-11
apenas; y sobre la nieve, una nube a la temperatura del aire casi no contrasta. La primera versión de este informe recomendaba pedirla mirando sólo
el desfase y el tamaño del píxel, sin mirar el signo del desfase ni la temperatura. Tampoco METimage tiene mejor opción: el 02-11 pasó 13
minutos antes, con unos 14 m/s de viento.

## 5. Sin resolver

- Si una emisión de Chillán se distingue en 11 y 12 µm a 250 o 500 m: es la pregunta de fondo y sigue abierta.
- Error de ubicación sobre la cumbre, y si los datos originales corrigen el efecto de la altura.
- Descarga real de ambos productos, licencia general de NSMC, documento de identidad que exige y calidad de las bandas 24 y 25.
- El minuto del Sentinel-2 es el del catálogo STAC; no se revisó el instante exacto sobre el cráter.

## 6. Cómo se repite

Scripts en `scripts/`: `bajar.py`, `geo.py` (proyección), `ajustar_proyeccion.py` (primer ajuste, sólo identificó la familia; reemplazado
por `geo.py`), `error_ubicacion.py`, `pasadas.py`, `hora_con_goes.py`, `cruce_emisiones.py`, `llenado.py` y `coincidencias_futuras.py`. TLE usados y
salidas en `resultados/`. Tiles en `D:\goes_notas\s42\b\`, fuera de git. `error_ubicacion.py` lee además `rasgos.pkl`, lagos de Natural Earth
recortados, en esa misma carpeta. Imagen: SLIDER, CIRA; costa: © colaboradores de OpenStreetMap (ODbL).
