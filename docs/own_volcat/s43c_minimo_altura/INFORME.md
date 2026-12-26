# Contacto con el volcán y área mínima para dar una altura propia: resultado (25-12-2026)

Criterio escrito y guardado antes de medir (`CRITERIO.md`). Tabla completa en `resultados.json`; se rehace con `medir.py`.
96 scans de un año, 43 volcanes (4.128 lecturas por encuadre) y 24 erupciones de S39.

| Regla (encuadre ±1°) | Falsas alturas | Fechas con alguna, de 24 | Erupciones con altura | Cuadros con altura |
|---|---|---|---|---|
| Hoy: un píxel en cualquier parte | 544 (13,2 %) | 24 | 15 | 105 |
| 12 km² en cualquier parte | 268 (6,5 %) | 22 | 10 | 61 |
| 20 km² en cualquier parte | 202 (4,9 %) | 21 | 9 | 54 |
| **Contacto a 30 km, sin área mínima** | **118 (2,9 %)** | 22 | 12 | 52 |
| Contacto a 30 km y 12 km² | 23 (0,6 %) | 11 | 8 | 32 |
| Contacto a 30 km y 20 km² | 13 (0,3 %) | 7 | 6 | 28 |
| Contacto a 20 km, sin área mínima | 70 (1,7 %) | 18 | 10 | 32 |
| Contacto a 10 km, sin área mínima | 33 (0,8 %) | 10 | 6 | 20 |

Con el encuadre de la grilla (±0,35°) la regla de hoy da 3,7 % y las de contacto dan lo mismo que arriba.

## Lo que se elige

Contacto a 30 km, sin área mínima. Cumplen la condición de no perder ninguna de las cuatro erupciones que la BTD ve bien
las tres reglas sin contacto de hasta 20 km² y esta, que es la de menor falsa alarma.

## Lo que hay que saber para decidir

- **La condición se cumple por poco.** La Soufrière del 12-04-2021 (11,6 km sobre el cráter) tiene firma en 9 cuadros,
  pero sólo en uno llega a 30 km o menos del cráter, y con menos de 12 km². La nube se abre lejos.
- **Agregar 12 km² (2 a 3 píxeles en Chile)** baja la falsa alarma cinco veces más, a 0,6 %, y a cambio esa erupción y otras
  tres quedan sin altura. Se cambia con una constante: `AREA_MIN_KM2` en `src/process/scene.py`.
- Descartar una firma no la esconde: la pantalla dice cuántos píxeles y km² hay y a qué distancia del volcán.

## Límites

- Se cuenta como falsa toda altura en un volcán del catálogo, aunque alguno pudo emitir: es un techo.
- Los cuadros de una misma fecha se parecen; por eso va la columna de fechas.
- Las erupciones son GOES-16 y GOES-19 de otros países en su mayoría: hay una sola chilena entre las cuatro bien vistas.
- De las 15 erupciones que hoy dan altura en algún cuadro, algunas son píxeles falsos por azar, así que 12 de 15 no es
  una tasa de detección.
