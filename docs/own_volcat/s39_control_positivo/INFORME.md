# S39: el detector de ceniza del dashboard contra 25 erupciones con verdad independiente (10-12-2026)

Pedido de Nicolás: saber si el detector funciona con erupciones más grandes de los últimos años. Criterio escrito y
empujado antes de bajar datos (`criterio_2026-12-10.md`, `be97187`, enmienda 0 en `6054ea8`). Medida única el 10-12.
Resultados en `resultados/cp_medida.json`.

## 1. Respuesta corta

- **El detector del dashboard no ve ninguna de las 25 erupciones**, ni las grandes: 0 de 5 plumas de más de 6 km
  sobre el cráter (La Soufrière de San Vicente dos veces, Fuego 2018, Sangay 2020, Popocatépetl 2019), 0 de 9 de 3
  a 6 km y 0 de 11 de menos de 3 km. Rótulo del criterio: **NO FUNCIONA NI CON PLUMAS GRANDES**.
- **La causa principal es la prueba tri-espectral con 8,4 µm**, no la diferencia 11 menos 12 µm. La misma diferencia
  sin esa prueba (`detect_ash_basic`, la variante secundaria del criterio) ve 3 de 5 grandes (3 de 4 sin Sangay, cuya
  altura es sólo satelital), con 0 días de falsa alarma en los controles de esos volcanes.
- **Las plumas grandes que tampoco ve la diferencia sola** (Láscar 10-12-2022, Fuego 03-06-2018, Sangay 20-09-2020)
  tienen nube muy fría y opaca encima del volcán, con la diferencia 11 menos 12 µm en torno a 0: es la falla conocida
  del método con plumas opacas o cargadas de hielo.
- **Para Chillán:** la pluma diaria queda bajo lo que este método ve aun sin la prueba tri-espectral: con la
  diferencia sola, en los tramos chico y medio el detector ve 1 de 20 (la explosión del 29-08-2022).

## 2. Lo que se midió

Detector del repo sin cambios, sobre recuadros GOES-16 y GOES-19 de 110 km. Por evento: píxeles marcados a 100 km o
menos de la cumbre en cada cuadro de las 3 h siguientes a la hora informada; umbral K por volcán sacado antes de mirar
el evento, de 7 días de control a la misma hora (mínimo 5 píxeles); DETECTA si 2 cuadros o más llegan a K.

| Tramo (sobre el cráter) | Eventos | Detector del dashboard (con 8,4 µm) | Diferencia 11 menos 12 µm sola | Falsa alarma por día de control (sola) |
|---|---|---|---|---|
| Grande, más de 6 km | 5 | 0 | 3 (60 %; 3 de 4 sin Sangay) | 0 |
| Medio, 3 a 6 km | 9 | 0 | 0 | 0,03 |
| Chico, menos de 3 km | 11 | 0 | 1 (Chillán 29-08-2022) | 0 |

Con 5 eventos, 3 de 5 tiene un intervalo de Wilson al 95 % de 0,23 a 0,88: la diferencia sola **puede** ver plumas
grandes, pero cuántas no queda bien medido.

Por evento (detector del dashboard / diferencia sola, cuadros sobre K de los de la ventana):

| id | Volcán | Fecha | km sobre cráter | Dashboard | Sola |
|---|---|---|---|---|---|
| G04 | Soufrière | 12-04-2021 | 11,6 | no (0 píxeles) | **sí** (6 cuadros) |
| G06 | Popocatépetl | 17-06-2019 | 8,0 | no (0) | **sí** (3) |
| G05 | Sangay | 20-09-2020 | 6,9 (satelital) | no (0) | no (0 píxeles) |
| G03 | Soufrière | 09-04-2021 | 6,8 | no (0) | **sí** (5) |
| G02 | Fuego | 03-06-2018 | 6,2 | no (0) | no (0 píxeles) |
| G01 | Láscar | 10-12-2022 | 6,0 | no (0) | no (0 píxeles) |
| M01 a M08 | Chillán 2020, Ubinas, Sabancaya, Popocatépetl, Poás | 2019 a 2025 | 3,0 a 5,8 | no | no |
| P02 | Chillán | 29-08-2022 | 2,0 | no (0) | **sí** (4) |
| demás P y N01 | Chillán 2018 y 2026, Láscar 2023, Villarrica, Peteroa, Ubinas, Fuego | | 0,4 a 2,5 | no | no |

## 3. Por qué (diagnóstico POSTERIOR a la medida, no decide nada)

**La prueba tri-espectral pide lo contrario de lo que muestra la ceniza en estos datos.** El código exige
(BT8,4 − BT11,2) + (BT12,3 − BT11,2) < 0. Como en la ceniza BT12,3 − BT11,2 ya es más de 1 K (es la condición de la
diferencia 11 menos 12), la prueba pide que 8,4 µm esté al menos 1 K **más frío** que 11,2 µm. En los píxeles que la
diferencia sola marca dentro de las plumas, 8,4 µm sale **igual o más tibio** que 11,2: mediana de +3,8 y +4,4 K en
La Soufrière, +0,8 K en Popocatépetl 2019, −0,2 K en Chillán 2022, contra −1,5 a −2,5 K en el cielo despejado de los
controles (`resultados/diagnostico_tri_posterior.txt`). Por eso la prueba borra la ceniza y deja pasar sobre todo
píxeles con firma de superficie despejada. La fórmula está desde el primer commit del proyecto (05-04-2026) y no
tiene una referencia en el repo que la respalde (Prata 1989 es sólo la diferencia 11 menos 12 µm). La auditoría de
agosto ya había visto la consecuencia en β: "todo píxel que entra por la máscara tiene β85 > 1" (FICHA_SDA §B.5).

**Las plumas grandes que no ve ni la diferencia sola están bajo nube fría y opaca.** En Láscar 2022, Fuego 2018 y
Sangay 2020 el disco de 100 km tiene nube de 196 a 222 K que crece en la ventana, y la diferencia 11 menos 12 µm se
queda entre −0,2 y +0,4 K (`resultados/diagnostico_sin_pixel_posterior.txt`). Una pluma opaca, o con mucho hielo, no
da la diferencia negativa: ese es el límite del método y no un error de código.

## 4. Lo que esto toca fuera de la investigación (el dashboard está en producción, SDA)

`detect_ash_enhanced` no sólo pinta el mapa. Lo usan:
- `src/process/scene.py:355`, la escena común de los tres cálculos de altura propia (Wen-Rose, BT-matching y ACHA con
  ceniza): si la máscara queda vacía, no hay altura.
- `src/process/wind_shear_height.py:203`, la cizalla de viento.
- `compute_ash_confidence` (`src/process/pipeline.py:114`): el nivel 3, "alta confianza", queda casi fuera del alcance de la ceniza (en estos eventos sólo lo pasan píxeles con firma de superficie).

**SOSPECHA, sin medir:** esto puede explicar parte de "altura propia en 1 de 110 escenas" de la validación de magnitud
(PR 49). Se puede comprobar volviendo a correr esa validación con la máscara de la diferencia sola.

Esta sesión no toca el código del dashboard. El arreglo va en un PR propio, con decisión de Nicolás: quitar o corregir
la prueba tri-espectral (con una referencia que la sostenga), una prueba automática que use estos eventos como control
positivo, la ficha SDA al día y, después, este control repetido con criterio nuevo (lo de esta sesión ya se vio).

## 5. Límites

- La verdad viene de boletines, avisos VAAC y prensa que los cita; el sitio del GVP bloqueó la búsqueda. Las alturas
  de Sangay (sólo satelital) y de La Soufrière (probablemente del VAAC) son las más débiles.
- No hay ninguna pluma grande chilena con verdad del observatorio: Láscar 2022 (6,0 km) queda en el tramo medio.
- Una erupción se cuenta como vista con 5 píxeles o más en 2 cuadros dentro de 100 km; una pluma que se va lejos
  antes de abrirse no entra. Las 3 h desde la hora informada pueden ser poco para plumas que tardan en
  semitransparentarse.
- Disco usado: 225 MB en `D:\goes_notas\s39\control_positivo\` (recuadros reproducibles desde S3).
