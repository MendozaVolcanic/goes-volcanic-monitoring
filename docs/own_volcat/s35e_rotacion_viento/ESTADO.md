# S35e (vía V2): ¿la señal de la cumbre gira con el viento? Estado al 06-12-2026 (sin medir)

Criterio `criterio_2026-12-06.md` (`a95a853`), empujado antes de contar viento o calcular nada. Decisión de Nicolás
del 06-12, sobre la recomendación del mapa S35c (PR 158).

## Paso 0: hecho, PASA (sólo viento GFS, no se leyó GOES)

`scripts/s35e_paso0.py`, `resultados/s35e_paso0.json`. Días con al menos 6 cuadros de la franja 13 a 21 UTC con
viento de 3 m/s o más en la capa de 650 a 550 hPa, y su rumbo medio de sotavento (sin el 25-10 ni el 08-11):

| Volcán y año | Días con viento | Fuera del SE (90° a 180°) | Por cuadrante de 45° |
|---|---|---|---|
| Chillán 2026 | 63 | **16** | SE 26, E 16, S 13, NE 3, N 2, NO 2, O 1 |
| Chillán 2025 | 60 | **21** | SE 21, E 17, NE 12, S 8, N 1, NO 1 |
| Antuco 2026 | 63 | 17 | SE 24, E 18, S 12, NE 3, SO 2, N 2, NO 2 |
| Longaví 2026 | 63 | 9 | SE 35, E 9, S 13, NE 2, SO 1, N 2, NO 1 |

El mínimo era 25 días y 8 fuera del SE en Chillán, los dos años. Los rumbos van sobre todo del NE al S (unos 135°
de abanico); casi no hay viento hacia el O. Ninguna hora GFS faltante en los dos años.

## Lo que falta, en orden (criterio §6 a §8)

1. Programar la cantidad (A_p de S34c en la corona de 4 a 20 km, posición corregida por paralaje a 4,5 km, cuartos a
   sotavento y barlovento) para Chillán y las dos cumbres de control, y su línea base roja (§8).
2. Control positivo y poder en 2025 (pluma sintética de 0,25, 0,5 y 1,0 K), **antes** de calcular T de 2026.
3. Recién entonces T y p de Chillán 2026, 2025, Antuco y Longaví, y el rótulo.
