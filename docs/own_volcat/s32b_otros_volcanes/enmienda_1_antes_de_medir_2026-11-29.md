# S32b, enmienda 1 al criterio (29-11-2026), antes de medir

Escrita y empujada antes de calcular un solo valor GOES-19 (la bajada L1b corre, nadie la abrió). Lo único nuevo
que se sabe desde el criterio (`4ea29fc`) es el conteo de lo que VOLCAT dibujó, que no usa GOES.

## Qué se encontró

Lectura de los PNG de VOLCAT del 30-10 al 02-11 (`s32b_volcat_contar.py`):

| Volcán | Cuadros | P | Nacimientos de VOLCAT |
|---|---|---|---|
| Sabancaya | 502 | 81 | 7 |
| Popocatépetl | 433 | 53 | 34 |
| Sangay | 577 | 7 | 3 |
| Reventador | 577 | 0 | 0 |
| Fuego | 452 | 0 | 0 |
| Santa María | 433 | 0 | 0 |

En Reventador, Fuego y Santa María VOLCAT no dibujó nada en esos cuatro días, aunque el VAAC vio ceniza en
satélite casi todos ellos. La lectura no es la que falla: sobre la cosecha anterior del proyecto (Reventador, 03 y
07-11, `data/raw/volcat_validacion/`) ve objetos anclados en 3 de 24 cuadros muestreados, y un PNG de Reventador
del 30-10 mirado a ojo está limpio (nubes, nada pintado). VOLCAT simplemente publica poco en esos volcanes.

Consecuencia: el bloque A del criterio (Reventador, Fuego y Sangay) tendría casi ningún día evaluable (3 P y 3 N)
y la regla quedaría NO APRENDIDA por diseño, no por los datos GOES. Lo mismo R1.

## Qué cambia

1. **Elegibilidad por volcán**, sólo con VOLCAT y sobre toda la ventana (30-10 a 28-11): entra un volcán con 5 o más
   días evaluables (3 P o más y 3 N o más con L1b). Si entran menos de 2, se para: NO EVALUABLE, y se informa.
2. **Separación por volcán, dejando uno afuera**: para cada volcán elegible V, la configuración (c, k) se aprende con
   la regla del §4 del criterio sobre todos los días evaluables de los OTROS volcanes elegibles, y se prueba una sola
   vez en V con el §5 (Sens ≥ 0,50, FA ≤ 0,20, nulo por días con p_D ≤ 0,01). Cada V tiene su configuración congelada
   antes de mirarse. Desaparecen A, R1 y R2 como bloques fijos.
3. El presupuesto de aprendizaje queda en FA ≤ 0,10 y el de prueba en 0,20, como en el criterio.
4. Puracé, si su segunda pasada de cosecha no se completa, no entra (igual que en el criterio).
5. Todo lo demás del criterio sigue: señal, línea base propia, regla de nacimiento y continuación, grilla de 33
   configuraciones, nulo, informativos y la condición para mirar Chillán (§7: sólo si algún V da REPRODUCE o
   PARCIAL).

## Por qué esto no se ajusta a los datos

La elegibilidad usa sólo los PNG de VOLCAT, que son la referencia y no el resultado. Ninguna cifra del espejo existe.
Dejar un volcán afuera mantiene la regla vinculante del criterio: aprender y probar nunca en el mismo volcán, y la
unidad del nulo sigue siendo el día.
