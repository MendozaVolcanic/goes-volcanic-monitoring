# S40: validación de altura del PR 49 repetida con la máscara de la BTD sola (resultado)

Medido el 11-12-2026, una vez, con el criterio escrito y empujado antes (`CRITERIO.md`, commit `3cb78bb`) y el script
empujado antes de la corrida (`scripts/s40_medir.py`, commit `1fe36ab`). Repetición aprobada por Nicolás el 11-12.
Resultados: `resultados/medida_parte0.json` a `medida_parte3.json` (por scan) y `resultados/resumen.json`.

## Lo que pasa físicamente

Las plumas de este conjunto (Sabancaya, Reventador y Chillán en oct-nov 2026, todas con tope fijado por VOLCAT) son,
en el infrarrojo de 2 km de GOES-19, tibias y casi sin firma de ceniza: cerca del cráter la diferencia 11,2 − 12,3 µm
rara vez baja de −1 K. Quitar la prueba tri-espectral (PR 173) sólo cambia algo donde la diferencia ya era negativa y
la prueba con 8,4 µm la borraba. Eso ocurrió en pocos scans y casi siempre en 1 a 3 píxeles sueltos de la caja de
±83 km, lejos del cráter. La máscara deja de borrar ceniza que ve, pero estas plumas casi no le muestran ceniza.

## Resultado

**Línea base roja: reproduce.** La copia fija de la máscara vieja da, scan por scan, lo mismo que el PR 49 en los 110
scans: 1 píxel en Reventador 07-11 20:40 y 0 en los otros 109. Ningún scan falló ni quedó sin medir. Se bajaron 8,7 GB
de L1b a C:, borrados tras cada scan.

**Sospecha de S39, lectura INTERMEDIA:** 8 de 110 scans tienen máscara nueva no vacía (el criterio fijó 11 o más para
CONFIRMADA y 2 o menos para REFUTADA). Sólo 1 de los 8 tiene píxeles a menos de 10 km del volcán.

| Evento | Scans | Máscara vieja no vacía | Máscara nueva no vacía | Nueva a < 10 km | BTD mínima a < 15 km |
|---|---|---|---|---|---|
| Reventador 07-11 | 3 | 1 | 3 | 1 | −1,37 K |
| Reventador 03-11 | 3 | 0 | 0 | 0 | +0,17 K |
| Reventador 26-10 | 6 | 0 | 0 | 0 | +0,72 K |
| Sabancaya 01-11 | 46 | 0 | 3 | 0 | −0,75 K |
| Sabancaya 26-10 | 20 | 0 | 0 | 0 | −0,21 K |
| Sabancaya 28-10 | 19 | 0 | 0 | 0 | −0,44 K |
| Chillán 08-11 | 13 | 0 | 2 | 0 | −0,98 K |
| **Total** | **110** | **1** | **8** | **1** | |

**Altura contra el bloque de VOLCAT (etapa B, criterio del 16-11 del PR 49, cruce sin margen):**

| Scan | VOLCAT (km) | Píxeles | BT-matching | Wen-Rose (banda β) | ACHA ∩ ceniza |
|---|---|---|---|---|---|
| Reventador 07-11 20:40 | 7 a 8 | 3 | 11,1, sobre | 11,1 a 12,9, sobre | 14,4, sobre |
| Reventador 07-11 20:50 | 8 a 9 | 1 | 7,6, bajo | 7,6 a 10,7, cruza | 8,6, cruza |
| Reventador 07-11 21:00 | 9 a 10 | 1 (en el cráter) | 9,6, cruza | 9,7 a 12,8, cruza | 11,6, sobre |
| Sabancaya 01-11 05:10 | 7 a 8 | 1 | 6,2, bajo | 6,2, bajo | 8,4, sobre |
| Sabancaya 01-11 06:20 | 7 a 8 | 2 | 7,0, bajo | 7,0 a 7,2, cruza | 8,6, sobre |
| Sabancaya 01-11 06:30 | 7 a 8 | 1 | 6,8, bajo | 6,8 a 7,1, cruza | sin tope |
| Chillán 08-11 19:20 | 3 a 4 | 1 | 3,03, cruza | 3,03 a 3,08, cruza | sin tope |
| Chillán 08-11 19:30 | 3 a 4 | 1 | 2,96, bajo | 2,96 a 3,01, cruza | sin tope |

Se cruzan con VOLCAT: **BT-matching 2 de 8, Wen-Rose 6 de 8, ACHA 1 de 5** (110 scans VOLCAT con tope en total).
Wen-Rose cruza más porque su banda β es ancha (hasta 3 km). Las 8 alturas tienen confianza "muy baja" en la app.

## Cómo leerlo

- **La prueba tri-espectral no era la causa principal del vacío del PR 49 en estas plumas.** Con la BTD sola la máscara
  pasa de 1 a 8 scans de 110; los otros 102 siguen vacíos porque la diferencia 11-12 µm no llega a −1 K. Coincide con
  la predicción escrita en el criterio y con lo que el PR 49 midió en Sabancaya.
- **Las alturas nuevas no validan la magnitud.** Salen de 1 a 3 píxeles y 7 de los 8 scans no tienen ninguno a menos
  de 10 km del cráter: no se comprobó que esos píxeles estén sobre la pluma que VOLCAT mide (el criterio no lo pedía).
  Que varias caigan en el rango de VOLCAT es compatible con que sean ceniza de la pluma, no lo prueba. Igual que en el
  PR 49, un píxel no es una pluma.
- Para validar la magnitud siguen haciendo falta plumas más densas, con la BTD claramente bajo −1 K en el cráter, que
  la máscara nueva sí ve (control positivo de S39: 3 de 5 erupciones grandes).

## Límites

- Los scans de un mismo evento van cada 10 min y no son independientes; no se calcula valor p.
- 85 de los 110 scans son de Sabancaya; el conteo por evento es el que pesa.
- Mismo conjunto, caja, perfil GFS archivado y guardas que el PR 49; lo único que cambió es la máscara (main `f93c65b`).
