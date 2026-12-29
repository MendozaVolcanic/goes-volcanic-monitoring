# Frente B, paso 0: el lector ve plumas grandes, no las del tamaño de Chillán. 28-12-2026

**La compuerta PASA y aun así el paso 1 no se recomienda.** El criterio (`../CRITERIO_B0.md`) lo decía antes de la lectura: con menos de 5
aciertos de 10 en plumas del tamaño real, no conviene mirar 2026. Hubo 0.

## Para geólogo

Se pusieron plumas de tamaño conocido sobre imágenes reales de GOES-19 de 2025 y un lector (Fable 5.2) las buscó sin saber cuáles tenían.

| Grupo | El lector dijo que hay pluma | Lectura |
|---|---|---|
| Pluma clara: 15 km de largo, llena píxeles de 2 km | **9 de 10**, rumbo a 21° o menos del puesto | la ve bien |
| Sin pluma | **1 de 10** | se equivoca poco |
| Pluma del tamaño real: 4 km de largo, llena un tercio a medio píxel | **0 de 10** | no la ve |

La pluma diaria de Chillán se parece a la tercera fila. Su señal queda dentro de lo que cambia el terreno nevado de un píxel a otro, y ni la forma ni la
persistencia la delatan. Es el mismo límite que ya habían dado los números por píxel: el ojo no lo rompe.

**Qué dice y qué no.** Dice que este lector, con estas láminas, no encuentra plumas así de chicas. Con 0 de 10, la tasa real podría llegar a 31 % (95 %). No dice
que Chillán no tenga pluma, ni prueba que ningún método la vea. Restar lo que cada píxel suele marcar podría ayudar al ojo; no se probó.

## Números

- Compuerta: 9 de 10 claras (se pedían 8) y 1 de 10 limpias (se permitía 1). Pasa justo en el segundo corte. Intervalo del 95 %: 55 a 100 % y 0 a 45 %.
- La clara que falló (07) iba al ESE, sobre la cresta nevada, rumbo habitual del viento en Chillán.
- Detalle por secuencia: `resultados/puntaje.txt`. Respuestas sin tocar: `resultados/respuestas.csv`. sha256 de la clave igual al sellado.

## Límites

- **No fue ciega del todo.** La app le cargó al lector el índice de memorias y el `CLAUDE.md`: sabía qué volcán era. No sabía qué secuencias tenían pluma.
- **El lector notó que las plumas eran puestas**, por rectas y parejas, desde la secuencia 09 o 10. Eso ayuda en las claras; el 9 de 10 es un techo.
  Buscar barras pudo restarle en las chicas.
- En la transcripción, el lector sólo abrió las 60 láminas y escribió sus respuestas, una por una.

## Reproducir

`python docs/own_volcat/s47_auditoria_fable/B/scripts/b0.py puntuar docs/own_volcat/s47_auditoria_fable/B/resultados/respuestas.csv`. Láminas y clave:
`D:\goes_notas\s47\B` y `D:\goes_notas\s47\interno\B0_clave.json`.
