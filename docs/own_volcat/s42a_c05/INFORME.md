# S42a: ¿registra GOES-19 a 1,6 µm las emisiones que muestra la imagen fina? Informe, 25-12-2026

**Rótulo: SIN PODER. GOES de 2026 no se leyó.** Criterio `criterio_2026-12-25.md` (`1008c3c0`) y enmienda 1 (`871cbbd8`), los dos en
el remoto antes de leer reflectancias. Las cifras salen de `resultados/s42a_poder.json`, salvo donde se dice otra cosa.

## 1. Para geólogo

A 1,6 µm las emisiones de Chillán sí contrastan con la nieve. En la imagen fina, las nubes densas del 16 y del 24-10 reflejan 0,45 a
0,47 y la nieve a su lado 0,03 a 0,13. Las delgadas, como la franja del 31-10 y la nube del 10-11, apenas la aclaran: 0,03 y 0,07.

Al restar a cada mañana su propio fondo, la estación deja de imitar a la pluma, que fue lo que botó a S41: la falsa alarma baja de
0,276 a 0,061. Lo que ahora quita poder es otra cosa: **el volcán emite casi todo el tiempo**. Si en 9 de 12 imágenes hay una
emisión, los cuadros de 20 a 30 minutos antes y después, que sirven de fondo, también tendrían las suyas, y al restarlos se va parte
de la señal. Sin esas otras emisiones la prueba tendría poder (0,87). Con ellas, no (0,66).

El tamaño sigue mandando. Una nube densa de casi 1 km se distinguiría bien del ruido de 2025; una franja delgada, no.

## 2. Compuerta

| | Resultado | Exigido |
|---|---|---|
| Días con plantilla útil | 5 de 7 | 5 o más |
| Días evaluables de 2025 | 72 de 101 (29 por nube) | 20 o más |
| Falsa alarma | **0,061** (0,122 y 0,000 en cada mitad) | 0,08 o menos |
| **Poder, k = 1, con emisiones de fondo** | **0,660** (0,828 y 0,493) | **0,80 o más** |

Informativo, no decide:

| Poder | Promedio |
|---|---|
| Sin emisiones de fondo | 0,871 |
| Contraste a la mitad, k = 0,5 | 0,490 |
| k = 0,8 (25 % más de ruido) | 0,601 |
| Contraste al doble, k = 2 | 0,782 |
| Mitad más nevada de 2025 (falsa alarma 0,056) | 0,776 |

Ni con el doble de contraste llega a 0,80.

**Por día.** «Ruido» es la desviación de M en 2025, en unidades de la señal esperada: 1 es ruido igual a señal.

| Día | Cobertura máxima (f̄) | Cambio esperado en ρ | Ruido | Z medio pintado, sin y con fondo (tope 3) |
|---|---|---|---|---|
| 16-10 | 0,268 | 0,088 | 0,24 | 2,54 y 2,41 |
| 24-10 | 0,129 | 0,044 | 0,56 | 2,45 y 2,24 |
| 29-10 | 0,177 | 0,025 | 0,92 | 1,84 y 1,00 |
| 31-10 | 0,191 | 0,005 | 4,21 | 1,59 y 0,86 |
| 10-11 | 0,134 | 0,009 | 2,54 | 1,63 y 1,13 |
| 14-10 y 18-10 | 0,048 y 0,016 | 0,003 y 0,004 | no entran | no entran |

**Instrumento.** La plantilla pintada da M = 1,000; una recta en el tiempo, 0,000; la plantilla corrida cinco píxeles, 0,000.

**Nieve de 2026.** La mitad más nevada de 2025 da más poder que el total (0,776 contra 0,660), así que más nieve no parece jugar en
contra. No lo asegura: son la mitad de los días, y con 25 % más de ruido el poder baja a 0,601.

## 3. Correcciones y desvíos

- **Error de código, corregido después de ver el resultado.** La corrida 1 sorteaba las emisiones de fondo sólo entre los cinco días
  útiles; el criterio dice los siete. Daba poder 0,592 (`resultados/s42a_poder_corrida1_fondo_de_5_dias.json`). El arreglo lo sube a
  0,660. El rótulo es el mismo en las dos.
- **Enmienda 1.** El criterio no decía si los días sin plantilla útil entraban al promedio. Se fijó que no, con las plantillas ya
  vistas y sin leer reflectancias.
- Las ventanas de S21b y S31f se habían borrado el 10-12. Se bajaron de nuevo 909 cuadros de 2025, sin faltas.

## 4. Qué no puede decir

- No dice que GOES no vea las emisiones de 2026: no se miró.
- No dice nada de la tarde, de la noche, ni de si es ceniza o vapor.
- El «ruido» por día viene de señal pintada sobre 2025, no de una emisión real vista por GOES.

## 5. Qué queda sin resolver

- **Cuánto se repiten las emisiones de fondo decide el resultado**, y el 0,75 sale de 12 imágenes sueltas. Las cámaras del OVDAS
  podrían medirlo: cuántas emisiones hay por hora y cuánto duran. Bajar ese número ahora para pasar la compuerta sería ajustar.
- **Las dos mitades de 2025 no coinciden**: los umbrales son 0,649 y 1,094, con unos 36 días cada una. La falsa alarma de 0,061 es un
  promedio de dos valores muy distintos, y no hay que leerla como un número firme.
- **Cinco días era el mínimo.** Aun con poder, una sola mañana nublada en 2026 habría dejado la prueba SIN PODER.
- **Supuestos que favorecen a la prueba:** la nube no cambia de tamaño en 5 minutos, y el contraste visto desde arriba vale para la
  mirada de GOES a 43°. **Supuesto sin comprobar:** viento radial de 0 a 12 m/s, igual de probable en todo el rango.

Con estas pasadas no conviene otra variante. Lo que cambiaría la respuesta son más nubes densas de 1 km o más con hora conocida, y para
ellas un criterio nuevo con días que no se hayan visto.
