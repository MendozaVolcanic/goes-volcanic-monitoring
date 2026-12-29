# Regla del frente A (S47): objeto de VOLCAT que sale del cráter y viaja con el viento

Escrita el 28-12-2026 por el auditor del frente A, con los cuadros del 26-10 al 13-11-2026 y **antes de abrir los del 14-11 al
02-12-2026**. Cumple `../CRITERIO_A.md`. La aplican `scripts/seguidor.py` (la regla), `scripts/viento.py` (el viento),
`scripts/medir.py` (comparaciones 1 y 2 y el rótulo) y `scripts/camaras.py` (comparación 3). Si este texto y el código
difieren, manda el código y la diferencia se informa como defecto.

Todas las constantes son convención nuestra, sin referencia externa, salvo donde se dice otra cosa. La sección 10 las lista.

## 1. La idea, para geólogo

Una bocanada de ceniza sale del cráter y el viento de su altura se la lleva. En cuadros sucesivos se la ve cada vez más lejos,
siempre hacia el mismo lado y a la rapidez del aire. Una nube que nace sobre la cordillera crece en su sitio. Una nube que viene
de otra parte también viaja con el viento, pero su recorrido hacia atrás no termina en el cráter.

La regla mide tres cosas de cada objeto que VOLCAT dibuja cerca de un volcán:

1. **si se mueve**: avanza de manera pareja al menos 6 km en 30 min;
2. **si salió del cráter**: su recorrido, seguido hacia atrás, pasa a 10 km o menos del cráter, se aleja de él, y antes de esa
   hora el objeto o no existía o estaba pegado al cráter;
3. **si va con el viento de su altura**: su rumbo queda a 45° o menos del rumbo del viento GFS, y su rapidez entre 0,4 y 2 veces
   la del viento.

Un objeto que no se mueve no cumple ni deja de cumplir: **el movimiento no dice nada de él**. Una pluma pegada al cráter y
estable es un objeto quieto. La regla sólo habla de lo que se desplaza.

## 2. Objetos y unión entre cuadros (punto 1 del criterio)

- **Lectura.** `scripts/leer_volcat.py` clasifica el color de cada PNG Ash_Height con las funciones de producción
  (`src/process/volcat_colorbar.py`) y guarda fila, columna y bloque de altura de cada píxel con color. Lo fijo del mapa
  (bordes, textos) y la paleta se sacan de 15 cuadros del ajuste y se reutilizan sin cambio en la prueba.
- **Objeto.** Conjunto de píxeles con color conectados (8 vecinos), después de unir huecos de un píxel de radio. Su posición es
  el centroide. Un objeto de más de 2.000 km² es un sistema y no se juzga (mismo límite que el panel).
- **Enlace.** Cada objeto de un cuadro se une al objeto más cercano del cuadro anterior, si el centroide no se movió más de
  1,5 km por minuto (25 m/s). Se asigna de menor a mayor distancia y uno a uno. La pista aguanta un cuadro perdido (20 min).
  No se usa la cadena de VOLCAT: H28 midió que VOLCAT hereda cualquier objeto a 3 km por minuto, y eso no prueba que sea el mismo.
- **Tramo.** Cuatro cuadros seguidos de una pista, sin hueco: 30 min. Una recta por mínimos cuadrados sobre los cuatro
  centroides da el rumbo y la rapidez. Con tres cuadros un salto de la máscara no se distingue de un viaje; por eso son cuatro.
- **Trayectoria evaluable = tramo que se mueve.** Tiene que cumplir todo esto:
  - avanza 6 km o más en los 30 min (unos 3 píxeles; equivale a 3,3 m/s);
  - la dispersión de los centroides respecto de la recta es 25 % del avance o menos;
  - ningún paso de 10 min va a más del doble de la rapidez media (un brinco único no es viajar);
  - ningún cuadro del tramo es un sistema de más de 2.000 km²;
  - el centro del tramo queda a 40 km o menos del cráter.
- Los tramos de una pista se traslapan (uno parte cada 10 min). No se cuentan como casos: la unidad es el día.

## 3. Posición, altura y paralaje

- **Altura de trabajo** del tramo: la mediana del bloque de altura que VOLCAT pinta en el objeto, pero nunca menos que la cota
  del cráter más 0,5 km. Por qué el piso: en el sector de 2 km VOLCAT confunde los bloques bajos y a veces da 1 a 2 km en
  Chillán, cuya cumbre está a 3,2 km.
- **Paralaje.** GOES-19 mira a Chile en diagonal y un objeto alto se ve corrido hacia el sur: 0,93 km por cada km de altura en
  Chillán. Los cuatro cuadros del tramo se corrigen con una sola altura, la de trabajo, antes de medir la distancia al cráter y
  la hora de salida. Con una altura por cuadro, un cambio de bloque de VOLCAT movería un objeto que no se movió.
  SOSPECHA: se supone que el PNG de SSEC no viene corregido. Si SSEC ya lo corrige, el error es de unos 3,5 km a 3,7 km de altura,
  dentro de la tolerancia de 10 km. El rumbo y la rapidez no dependen de esto.

## 4. Comparación con el viento (punto 2 del criterio)

- **Fuente.** GFS de NOAA, archivo público `noaa-gfs-bdp-pds`, grilla de 0,5°, análisis y pronóstico a 3 h de cada ciclo: un
  campo cada 3 h. Se interpola lineal en la hora, bilineal en el lugar (sobre el volcán) y lineal en la altura
  (`scripts/viento_gfs.py` lo baja, `scripts/viento.py` lo interpola). Un hueco de más de 3 h no se interpola.
- **Nivel.** El viento de la altura de trabajo del tramo: promedio de una capa de 1 km centrada en ella. Por qué ese nivel y no
  "el que mejor calce": la pregunta es si viaja con el viento **de su altura**, y la altura la da VOLCAT. Buscar el nivel que
  mejor calza daría un acierto casi a cualquier objeto, porque el viento gira con la altura.
- **Tolerancia de rumbo: 45°.** Es el umbral de coincidencia que ya usó H10. Apoyo interno: en H10 el GFS quedó a 3 a 36° del
  rumbo que dio el OVDAS en 6 de 7 casos con viento de más de 3 m/s.
- **Tolerancia de rapidez: entre 0,4 y 2 veces la del viento.** El doble cubre el error del modelo y el de la medida. El 0,4
  existe porque una pluma que sigue pegada al cráter y se alarga mueve su centroide a la mitad de la rapidez del viento.
- **Hora de salida.** Es la hora en que la recta del tramo, seguida hacia atrás, pasa más cerca del cráter. En el ajuste, tramos
  traslapados del mismo objeto dieron horas que difieren hasta 23 min: la hora vale con más o menos 15 min.
- **"Salió del cráter"** pide tres cosas: la recta pasa a 10 km o menos del cráter; en su primer cuadro el objeto ya pasó por
  ese punto o le faltan a lo más 10 km; y todo cuadro de la pista anterior a la hora de salida menos 10 min tiene algún píxel a
  10 km o menos del cráter. La tercera condición deja fuera a la nube que viene de lejos y cruza.

**Punto ciego conocido.** Un tramo evaluable va a 3,3 m/s o más. Si el GFS da menos de 1,65 m/s, la regla no puede cumplirse.
Con viento débil el rumbo del modelo tampoco es confiable (H10 ya lo vio). En el ajuste los dos días de Chillán con objeto que
sale del cráter caen ahí.

## 5. Día evaluable (punto 3 del criterio)

Un día UTC es **evaluable** para un volcán si tiene al menos un tramo que se mueve (sección 2) en su zona de 40 km. El tramo
pertenece al día de su hora central. Que un día sea evaluable no depende del viento: por eso se puede barajar el viento sin
cambiar qué días cuentan.

## 6. Estadístico del día y las tres comparaciones (punto 4 del criterio)

**Estadístico del día:** el día **cumple** si al menos uno de sus tramos que se mueven salió del cráter y va con el viento de
su altura. Si no, no cumple.

| # | Qué se calcula | Se exige |
|---|---|---|
| 1 | S = días evaluables de Chillán que cumplen. Nulo: se barajan los 19 días de la ventana y cada día evaluable se evalúa con el viento del día que le tocó, a la misma hora y altura (20.000 barajadas, semilla fija). p = (1 + barajadas con S igual o mayor) / (1 + barajadas) | p de 0,05 o menos |
| 2 | Porcentaje de volcán-días de control en que el día cumple. Controles: los 19 de S46. Denominador: 19 volcanes por los días con 72 cuadros o más | 1 % o menos |
| 3 | Minutos de emisión anotada por las cámaras dentro de más o menos 15 min de cada hora de salida de los tramos que cumplen, sumados. Nulo: cada salida se mueve a una hora al azar del mismo día UTC (20.000 veces). p de una cola | p de 0,05 o menos |

Por qué la comparación 3 cuenta minutos y no "hubo o no hubo pulso": los pulsos anotados son tan frecuentes que casi
cualquier hora tiene alguno cerca. Tramos de un mismo día con salidas a menos de 30 min son una sola salida.

La comparación 2 se informa junto con el número de volcán-días de control que tienen algún tramo que se mueve. Si son muy
pocos, el 1 % se cumple porque casi no hay objetos, y eso se dice.

## 7. Poder (calculado antes de abrir la prueba)

`scripts/poder.py`, salida en `resultados/poder.txt`, `poder.json`, `poder_fino.txt` y `poder_fino.json`. Se simula la prueba completa con el mismo
seguidor y la misma regla: en n días sorteados de la ventana de la prueba se dibuja una pluma que sale del cráter con el viento
GFS de ese día a 3,7 km, más un error del modelo; la máscara parpadea y faltan 7 % de los cuadros; se evalúa con el viento de
los 19 días y se calcula el p por permutación. Sólo usa el viento de la ventana de la prueba, que no es ciego.

Supuesto base: todos los días evaluables son pluma y el GFS se equivoca 2 m/s por componente (SOSPECHA: sale de la
dispersión de rumbo de H10, no de una validación del viento). Dos formas de pluma: bocanada desprendida y pluma pegada al
cráter que se alarga. El poder que se usa para el rótulo es el menor de las dos formas.

| Días evaluables | Bocanada desprendida | Pluma pegada que se alarga | Poder que se usa | Simulaciones por celda |
|---|---|---|---|---|
| 3 | 0,16 | 0,24 | 0,16 | 250 |
| 4 | 0,50 | 0,45 | 0,45 | 250 |
| 5 | 0,77 | 0,74 | **0,74** | 600 |
| 6 | 0,85 | 0,83 | **0,83** | 600 |
| 7 | 0,94 | 0,89 | 0,89 | 600 |
| 8 | 0,96 | 0,95 | 0,95 | 250 |

Error estándar: 0,03 en las celdas de 250 simulaciones y 0,02 o menos en las de 600 (`resultados/poder_fino.txt`).

**Consecuencia: con 5 días evaluables el poder es 0,74 y el rótulo es SIN PODER. Hacen falta 6 o más.**

Por qué el poder es bajo con pocos días: una pluma verdadera cumple con su propio viento 96 % de las veces, pero cumple
también con el viento de otro día 45 a 48 % de las veces. En esas tres semanas el viento a 3,7 km sobre Chillán fue casi
siempre hacia el mismo lado: dos días cualesquiera quedan a 45° o menos en 65 % de los pares.

Qué pasa si los supuestos fallan (250 simulaciones por celda, bocanada y pluma pegada):

| Supuesto | 5 días | 6 días | 8 días |
|---|---|---|---|
| GFS sin error | 0,88 y 0,84 | 0,99 y 0,95 | 1,00 y 1,00 |
| GFS con 3 m/s de error | 0,50 y 0,56 | 0,64 y 0,67 | 0,87 y 0,80 |
| Sólo 7 de cada 10 días evaluables son pluma | 0,45 y 0,38 | 0,49 y 0,53 | 0,70 y 0,68 |

El poder del rótulo vale para el caso más favorable: todos los días evaluables son pluma. Si parte son nubes, es menor.

**Comparación 3** (`scripts/camaras.py --poder`, `resultados/poder_camaras.json`, con el registro del ajuste): el poder depende
de qué pulso origina el objeto. Para el rótulo se usa el supuesto C.

| Días con salida | A: sale del pulso más largo del día | C: sale de un pulso del décimo más largo | B: sale de un pulso cualquiera |
|---|---|---|---|
| 1 | 0,42 | 0,21 | 0,09 |
| 2 | 0,66 | 0,38 | 0,11 |
| 3 | 0,80 | 0,54 | 0,11 |
| 4 | 0,92 | 0,68 | 0,15 |
| 5 | 0,96 | 0,78 | 0,16 |
| 6 | 0,99 | 0,84 | 0,20 |

La hora de salida calculada se supone errada en 10 min (desviación estándar). **Con el supuesto C la fila 3 tiene poder sólo
con 6 días con salida.** Si el objeto sale de un pulso cualquiera, la comparación 3 no puede ver nada: las cámaras anotan
pulsos casi todo el día.

## 8. Rótulos (punto 5 del criterio)

La función es `medir.rotulo`, con pruebas en `scripts/test_seguidor.py`.

| Días evaluables de Chillán en la prueba | Comparación 1 | Comparación 2 | Comparación 3 | Rótulo |
|---|---|---|---|---|
| menos de 5 | cualquiera | cualquiera | cualquiera | **SIN PODER** |
| 5 (poder 0,74 en la tabla de la sección 7) | cualquiera | cualquiera | cualquiera | **SIN PODER** |
| 6 o más | p > 0,05 | cualquiera | cualquiera | **NO DISTINGUE** |
| 6 o más | p ≤ 0,05 | más de 1 % | cualquiera | **NO DISTINGUE** |
| 6 o más | p ≤ 0,05 | 1 % o menos | p ≤ 0,05 y poder de la fila 3 de 0,80 o más | **CUMPLE** |
| 6 o más | p ≤ 0,05 | 1 % o menos | p > 0,05, o poder de la fila 3 menor que 0,80, o ninguna salida que comparar | **VIAJA CON EL VIENTO, SIN CONFIRMAR** |

- El poder para n días se lee de la tabla en la fila con el mayor n que no pase del observado, y es el menor de las dos
  formas de pluma. Las celdas de 5, 6 y 7 días salen de `resultados/poder_fino.json`; las demás, de `resultados/poder.json`.
- La fila 3 con poder menor que 0,80 se informa SIN PODER aunque su p salga chico: no confirma.
- Con menos de 5 días evaluables los números se informan igual, como descripción y sin rótulo de resultado.

## 9. Orden de la etapa 2

1. La coordinadora sube este congelamiento. `comun.exigir_congelamiento` corta si algún archivo congelado no está en git o cambió.
2. `leer_volcat.py --etapa prueba`: lee los cuadros del 14-11 al 02-12-2026 una vez.
3. `medir.py --etapa prueba`: cuenta los días evaluables y calcula las comparaciones 1 y 2.
4. `camaras.py --etapa prueba`: comparación 3. Las horas y los conteos del registro quedan en `D:\goes_notas\s47\interno\`.
5. `medir.py --etapa prueba --rotular`: el rótulo.
6. Lista de 5 casos para que un geólogo los mire en las cámaras.

Nada se vuelve a medir con otra constante. Lo que se mire después de ver el resultado va rotulado **post hoc**.

## 10. Constantes congeladas (`scripts/seguidor.py`, `scripts/medir.py`, `scripts/camaras.py`)

| Constante | Valor | Qué es |
|---|---|---|
| `GAP_PX` | 1 píxel | hueco que se une dentro de un objeto |
| `AREA_EXTENSO_KM2` | 2.000 km² | sobre esto es un sistema (igual que `volcat_deteccion.AREA_EXTENSO_KM2`) |
| `V_PUERTA_KM_MIN` | 1,5 km/min | corrimiento máximo del centroide entre cuadros para enlazar |
| `SALTO_MAX_MIN` | 20 min | la pista aguanta un cuadro perdido |
| `VENTANA_MIN`, `CUADROS_MIN` | 30 min, 4 cuadros | tramo |
| `AVANCE_MIN_KM` | 6 km | avance mínimo para decir que se mueve |
| `PAREJO_MAX` | 0,25 | dispersión máxima respecto de la recta, como fracción del avance |
| `PASO_MAX_VECES` | 2 | ningún paso a más del doble de la rapidez media |
| `ZONA_KM` | 40 km | distancia máxima del centro del tramo al cráter |
| `R_CRATER_KM` | 10 km | paso máximo de la recta por el cráter, y "pegado al cráter" (igual que `SEED_RADIUS_KM`) |
| `TOL_RUMBO_GRADOS` | 45° | diferencia máxima de rumbo con el viento |
| `RAZON_RAPIDEZ` | 0,4 a 2 | rapidez del objeto dividida por la del viento |
| `SOBRE_CRATER_KM` | 0,5 km | piso de la altura de trabajo sobre la cota del cráter |
| `CAPA_VIENTO_KM` | 1 km | espesor de la capa de viento |
| `CUADROS_DIA_MIN` | 72 | cuadros para que un día cuente en los controles (igual que S46) |
| `TOL_SALIDA_MIN`, `JUNTAR_MIN` | 15 min, 30 min | ventana de la comparación 3 y unión de salidas |
| `ALFA`, `TOPE_CONTROL`, `DIAS_MIN`, `PODER_MIN` | 0,05, 1 %, 5, 0,80 | de `CRITERIO_A.md` |
| `N_PERM`, `SEMILLA` (medir); `N_BARAJADAS`, `SEMILLA` (cámaras) | 20.000 y 47; 20.000 y 473 | barajadas y semillas de los nulos |

Elegido mirando el ajuste: nada que mueva un resultado. El hueco de 1 píxel se comparó con 0, 2 y 3 y en todos Chillán tiene los
mismos días con objeto que sale del cráter (28-10 y 10-11). El 0,4 de la rapidez se fijó con plumas sintéticas, no con los datos.

## 11. Lo que la regla no ve

- **La pluma quieta.** Pegada al cráter y estable, no se mueve: el movimiento no dice nada. En el ajuste, 39 de los 47 tramos de
  Chillán son así.
- **Viento débil.** Bajo 1,65 m/s de GFS la regla no puede cumplirse (sección 4).
- **Objetos de menos de 30 min** o con un cuadro perdido en medio: no forman tramo.
- **La detección es de VOLCAT.** Si VOLCAT no dibuja el objeto, o lo dibuja a saltos, no hay nada que seguir.
- **El paralaje se corrige con la altura de VOLCAT**, que en plumas delgadas puede estar errada.
- **Los controles casi no tienen objetos.** La comparación 2 mide poco: dice que la regla no se dispara sola, no que separe
  plumas de nubes cuando hay un objeto.
