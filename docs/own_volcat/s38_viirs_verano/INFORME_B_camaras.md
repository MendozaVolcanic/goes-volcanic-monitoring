# S38b: VIIRS pasada por pasada para comparar con las cámaras del OVDAS. Informe, 08-12-2026

Regla `criterio_camaras_2026-12-08.md` (`6d03b07`) y umbral `resultados/s38_umbral.json` (`428d544`), los dos
commiteados antes de armar el cubo de B. Tabla `resultados/s38_camaras_B.json`; mapas y página en `camaras/`.

**Estado: esperando la verdad de Nicolás con las cámaras.** Exploratorio: 13 días no prueban nada; dicen si vale seguir.

## Lo que marcó la regla

- Umbral U = −0,94 K (la cuña más fría tiene que quedar 0,94 K bajo el resto de la corona). Sin pluma, en el verano
  2025-26, marca 6 % de las pasadas de Chillán (7 % de los días), 10 % en Antuco y 2 % en Longaví.
- Del 25-11 al 07-12-2026: 23 pasadas (sólo NOAA-20 y NOAA-21: SNPP no tiene L1B en LAADS desde el 02-11-2026), 15
  evaluables, **1 marca: 30-11 a las 16:00 Chile, rumbo 135° (SE)**, cuña −1,13 K, viento GFS hacia 138°. En el mapa
  se ve una franja fría alargada del cráter al SE, que sigue al NO del cráter. Antuco a esa hora no marca.
- Del 04-12 al 07-12 no hay ninguna pasada evaluable (nubes en el anillo o la cumbre muy al borde del barrido).

## Post hoc (escrito después de ver la tabla; no decide)

En casi todas las pasadas, aun sin llegar al umbral, la cuña más fría apuntaba hacia el viento. Revisado con el viento de
otra pasada como nulo (`scripts/s38_posthoc_viento.py`):

| | Pasadas | Diferencia mediana cuña y viento | A menos de 30° | p |
|---|---|---|---|---|
| **Chillán B (con pluma)** | 12 | **10°** | **11 de 12** | **0,02** |
| Chillán A (sin pluma) | 113 | 67° | 21 % | 0,94 |
| Antuco B | 11 | 112° | 2 de 11 | 0,53 |
| Longaví B | 11 | 37° | 5 de 11 | 0,58 |
| Longaví A (sin pluma) | 107 | 54° | 28 % | 0,0007 |

**Cómo se lee.** En Chillán, la parte más fría de la corona gira con el viento este verano y no lo hacía el verano
pasado sin pluma; Antuco este verano no lo hace. Es lo que haría una pluma. Tres cautelas: es post hoc; el viento de
estas dos semanas casi no cambió de rumbo (desviación 21°, casi siempre al SE), así que no se separa bien de algo fijo al
SE, como el depósito o la nieve de 2026; y Longaví sin pluma también muestra algo de orden con el viento (p 0,0007,
aunque más débil: 54° contra 72° del nulo). **Lo que decide es la cámara**: si en las pasadas con la cuña alineada la
cámara muestra la pluma hacia ese lado, y en las que no, no.

## Qué sigue

1. Nicolás anota la cámara para las 23 horas (primero la lista de horas, después los mapas) y se cuentan aciertos,
   falsas alarmas, pérdidas y rumbos.
2. Si la cámara acompaña: la regla del rumbo (cuña más fría a menos de 30° del viento) se escribe como regla nueva y se
   mide en días que vengan después, con la cámara como verdad. Lo mismo se puede hacer con GOES cada 10 minutos.
