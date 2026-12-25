# S42b: ¿el cráter de Chillán se ve distinto durante un pulso? METimage primero, MERSI-3 después. Criterio, 25-12-2026

Escrito **sin haber abierto ni bajado un solo gránulo de METimage o MERSI-3 sobre Chillán con pulso o sin él**. De METimage se vieron mosaicos de SLIDER
del 09 al 24-12, para ubicar la costa y la hora; ninguno cae en la lista. Existe un registro interno de cámaras del OVDAS con la hora de los pulsos: aquí
no se publica nada sacado de él.

**Decisión: con los días que hoy tiene la lista, SIN PODER. No se abre.** La prueba sí es alcanzable con más días, y sólo en la **resta 11 menos 12 µm de
METimage**. Con 10,8 µm harían falta muchos más. Las tres fechas con imagen fina siguen aparte, en `criterio_mersi3_2026-12-25.md`, y no se suman a ésta.

## 1. Lo físico

La temperatura de la cumbre cambia cada día con el sol, la nieve que se derrite y la nube: unos 2 K a las 10:30 de la mañana en la celda más
fría. Una emisión llena de ceniza o vapor la baja 2 a 5 K donde la cubre, así que se pierde. La resta 11 menos 12 µm casi no depende de eso: cambia
0,16 K de un día a otro. La ceniza la baja cerca de 1,5 K. Por eso manda la resta, **pero sólo ve ceniza**: el vapor la sube o la deja igual.

## 2. Unidad, clases y lista congelada

- **Unidad: el día**, con una sola pasada diurna por instrumento, la de menor ángulo. Ángulo cenital de 50° o menos.
- **PULSO:** hay un pulso activo o recién terminado a la hora de la pasada. **SIN PULSO:** no lo hay en los minutos previos y el registro está activo en
  esa misma hora. Los casos intermedios quedan fuera y no se reasignan.
- Los umbrales y la limpieza están escritos en `D:\goes_notas\s42\ovdas\s42b\regla_lista_2026-12-25.md`, fuera de git porque describen el registro. SHA-256:
  `3b29a9afe4fada459da76df04bf7496cf0d2cd92b24b39366c606bd004ed875c`.
- **Orden de instrumentos:** METimage decide. MERSI-3 de FY-3F es repetición. FY-3H se informa.

La lista no usa ningún dato de satélite, y por contener horas del registro queda fuera de git: `D:\goes_notas\s42\ovdas\s42b\lista_congelada_2026-12-25.csv`.
SHA-256: `fc32f5b8c6c4b2c39d1b9e60e8ffe100a6066a1b8d59d6f43e55cd1c96b4df91`.
Si el registro crece, se agregan días con esta misma regla y nuevo SHA-256, empujado **antes** de bajar esos días.

## 3. Nube, medida lejos del cráter

Con el propio polar y **un disco de 3 km tapado sobre los cráteres**: nube si la temperatura de 10,7 µm es menor que 260 K, o si la reflectancia en rojo pasa de 0,40 con
índice de nieve menor que 0,40. Fracción de nube entre 4 y 9 km de **0,30 o menos**: el día queda. La nube pegada a la cumbre no se filtra, porque
no se distingue de una emisión sin mirar el cráter; el poder ya la incluye. Primero se fija y empuja sólo la cantidad de días que quedan de forma
agregada (alcanza o no alcanza, §5), y recién después se destapa.

## 4. La cifra

1. Resta 10,7 menos 12,0 µm, promediada a celdas de 0,6 km (MERSI-3: 0,3 km).
2. Menos la mediana, ese mismo día, de las celdas de 2 a 9 km con cota a 500 m o menos de la del cráter.
3. Menos la mediana de esa celda en los **otros** días de la lista, de ambas clases.
4. **q** del día: el mínimo a 1,0 km o menos de los puntos calientes (0,5 km al SSO de la referencia).
5. **T** = media de q con PULSO menos media de q SIN PULSO. La ceniza da T menor que 0.
6. p por 9.999 permutaciones de los rótulos entre días, una cola. Es por día, no por píxel ni por gránulo.

Se informan sin decidir: 10,7 µm con la misma receta, radio de 1,5 km, tendencia lineal en la fecha quitada, y la banda cercana a 3,7 µm.

## 5. Poder y compuerta

Ruido entre días medido con Landsat 8 y 9 a las 14:30 UTC, octubre a comienzos de diciembre de 2023 a 2025, 10 días despejados de 21
(`scripts/poder_pulsos_manana.py`). Se inyecta la emisión en una celda al azar, con el tamaño de las 9 de S41. Se supone, sin medirlo, que en 30 % de los
días SIN PULSO hubo uno no anotado. Resta, radio 1,0 km, días despejados con pulso más sin pulso:

| Qué llevan los pulsos | METimage 10+5 | 20+10 | 40+20 | 80+40 | MERSI-3 20+10 | 40+20 |
|---|---|---|---|---|---|---|
| nada (falsa alarma) | 0,06 | 0,06 | 0,05 | 0,06 | 0,04 | 0,05 |
| todos ceniza, -1,5 K (franja del 25-10) | 0,67 | **0,93** | 1,00 | 1,00 | 0,63 | 0,90 |
| mitad ceniza, mitad vapor (+0,3 K) | 0,29 | 0,44 | **0,74** | 0,94 | 0,25 | 0,45 |
| como las nubes del 02-11 (-0,3 y +0,3 K) | 0,07 | 0,10 | 0,18 | 0,23 | 0,06 | 0,06 |

- En 10,8 µm, con nube opaca de -5 K, METimage da 0,50 con 20+10 y 0,94 con 80+40; con -2,2 K, 0,29 con 80+40. **No decide.**
- Agregando 2020 a 2022 (18 días, volcán activo) la resta no cambia: 0,91 con 20+10. La de 10,8 µm empeora a 0,27.
- A media tarde, con VIIRS de la primavera de 2025, la misma idea falla: 0,30 a 0,39 K entre días en la resta (`resultados/poder_pulsos.txt`). La hora importa.

**Compuerta de METimage:** al menos **20 días con pulso y 10 sin pulso despejados**. **Compuerta de MERSI-3:** 40 y 20. Si no se llega, **SIN PODER**: no se
destapa el cráter. Hoy no se llega.
Aun pasando la compuerta, el poder de 0,93 vale sólo si los pulsos llevan ceniza como la del 25-10. Con la mitad de vapor, 40 y 20 dan 0,74.

**Salvedades del cálculo:** son 10 días repetidos por sorteo, no cientos. La señal de -1,5 K sale de una sola pluma. El volcán de 2026 tiene puntos calientes que
los años de calma no tenían.

## 6. Prueba del instrumento, antes de destapar

1. Ubicación con orilla de lagos y costa: 1 celda o menos de error, y laderas nevadas a menos de 1 celda de la orilla.
2. Resta sobre mar despejado: desviación de 0,10 K o menos en METimage y de 0,65 K por píxel en MERSI-3. Sin rayas de más de 0,1 K entre detectores.
3. Desviación entre días de q en **Longaví** (-36,19; -71,16; sin agua en la corona, S38): 0,35 K o menos. Si es mayor, el poder del §5 no vale.
4. Señal puesta a mano de -1,5 K en Longaví en los días PULSO: tiene que dar p de 0,05 o menos. Sin señal, no.

## 7. Controles y rótulos

| Control | Por qué, fijado antes de mirar | Papel |
|---|---|---|
| Longaví, mismas pasadas y rótulos | cumbre nevada sin pluma ni lago | decide |
| Flancos de Chillán, 3 a 5 km, cota a 500 m o menos de la del cráter, en contra del viento de 650 hPa | misma nube y misma nieve, sin emisión encima | decide |
| Antuco | 51 km² de agua en la corona | **excluido** |

- **EL CRÁTER CAMBIA CON EL PULSO:** p de 0,05 o menos en el cráter, y mayor que 0,05 en los dos controles.
- **CONFUNDIBLE:** p de 0,05 o menos en el cráter y también en algún control.
- **NO SE SEPARA:** p mayor que 0,05. Con el poder del §5 al lado, siempre.
- **SIN PODER:** no pasa la compuerta. **NO DECIDIBLE:** falla el §6.

**La confusión que más preocupa:** cualquier registro por cámara depende del cielo. Si los días SIN PULSO tienen más velo alto sobre la cumbre, su resta sube
y aparece una diferencia falsa con el signo esperado. Para eso están los flancos. Además se informa T sin los días con velo entre 4 y 9 km.

## 8. Qué no puede decir

- SIN PULSO **no es calma**: que no haya pulso anotado no prueba que no hubiera emisión. La prueba compara más contra menos, no emisión contra nada.
- No dice que haya ceniza en un día dado, ni altura, ni masa. No es un detector ni mide su acierto. No dice qué hace VOLCAT.
- NO SE SEPARA no prueba que los pulsos sean invisibles.

## 9. Bajada, si se aprueba

- **METimage:** 1 o 2 gránulos de 1 minuto por día, 76 a 78 MB cada uno. Cada 30 días son 2 a 5 GB, bajados de a uno, recortados y borrados. Si el
  recorte en línea del Data Tailor funciona, menos.
- **MERSI-3:** 1,18 GB por día, de a uno. D: no baja de 8 GB en ningún momento.
- Todos los días de la lista se bajan juntos, sin mirar por clase. Recortes con nombres sin rótulo: los rótulos se unen al final.

No se abre nada del 15-12 ni del 18-12, y S35a mantiene la prioridad del §7 del criterio de MERSI-3.
