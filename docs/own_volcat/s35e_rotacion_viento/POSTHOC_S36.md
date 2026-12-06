# S35e: post hoc de S36 (06-12-2026). ¿De qué días sale la señal?

**POST HOC: no cambia el rótulo SIGUE AL VIENTO de S35e.** Escrito después de ver ese rótulo. Script
`scripts/s36_posthoc_dias_oeste.py`, cifras en `resultados/s36_posthoc_dias_oeste.json`. Lo que se aprendió aquí se
volvió prueba secundaria **antes** de abrir la ventana nueva: `docs/own_volcat/s36a_repeticion_viento/enmienda_1_2026-12-06.md`.

## Para geólogo

**La pregunta.** S35e encontró que, en primavera de 2026, el lado de Chillán hacia donde sopla el viento queda un poco
más frío en la diferencia 11,2 menos 12,3 µm, y que eso no pasa en 2025 ni en Antuco y Longaví en 2026. Pero un control
sin pluma (Antuco 2025) llegó al mismo nivel. ¿La señal está repartida en todos los días o la llevan unos pocos?

**Lo que salió.**

1. **La llevan los días con viento hacia el O.** En Chillán 2026, los 16 días con viento al SE (el rumbo habitual de la
   pluma) no aportan nada: +0,005 ± 0,020 K. Los 6 días con viento hacia el SO y el NO aportan −0,17 y −0,26 K por día.
   Sin esos 6 días, p sube de 0,032 a 0,29. Antuco 2025 hace lo mismo: su p de 0,021 sale de 3 días con viento
   hacia el S y el NO.
2. **Pero, esas mismas fechas, las vecinas no lo muestran.** En los 7 días de 2026 con viento hacia el O en alguno de
   los tres volcanes, Chillán da −0,22 K en promedio, Antuco −0,03 K y Longaví +0,05 K. Chillán queda más frío que sus
   dos vecinas en 6 de los 7 días (la excepción es el 06-11, en que Antuco da −0,40 K). Las tres cumbres comparten la
   meteorología del día, con Antuco a 61 km y Longaví a 77 km de Chillán.

| Fecha (2026) | Chillán c (rumbo) | Antuco c (rumbo) | Longaví c (rumbo) |
|---|---|---|---|
| 15-10 | −0,165 (200°) | −0,051 (206°) | −0,022 (188°) |
| 16-10 | −0,074 (170°) | +0,016 (189°) | −0,058 (144°) |
| 24-10 | −0,407 (271°) | +0,405 (236°) | sin día |
| 27-10 | −0,310 (350°) | −0,038 (355°) | +0,102 (350°) |
| 28-10 | −0,140 (340°) | −0,061 (351°) | +0,305 (318°) |
| 06-11 | −0,121 (305°) | −0,397 (308°) | −0,018 (163°) |
| 07-11 | −0,307 (325°) | −0,059 (324°) | −0,028 (338°) |

(c: cuánto más frío queda el lado a sotavento con el viento de su propio día que con el de un día cualquiera, en K.
Rumbo: hacia donde sopla el viento de 650 a 550 hPa en la franja de 10 a 18 hora de Chile.)

**Cómo se lee.** Las dos cosas tiran en sentidos opuestos. Que la señal dependa de pocos días de viento del E, y que un
control sin pluma haga lo mismo, apunta a meteorología de sotavento (los días de viento del E en la cordillera son
situaciones particulares, con nubes y humedad repartidas distinto a cada lado). Que esas mismas fechas Chillán quede
más frío que dos cumbres vecinas con el mismo tiempo apunta a algo propio de Chillán, como su pluma.

Hay una explicación física para el silencio de los días al SE, **sin probar**: con viento al SE la pluma pasa sobre la
cordillera alta y nevada, fría, y una capa tenue apenas cambia la diferencia 11 menos 12 µm cuando abajo hay poco
contraste térmico; con viento al O pasa sobre la ladera chilena, más baja y caliente, donde la misma capa se nota más.
El verano, sin nieve, lo pone a prueba: S2 de la enmienda 1 de S36a.

**Lo que esto no es.** No es una prueba: 7 fechas, elegidas después de ver el resultado. Por eso no se le pone p aquí y
se convirtió en la prueba S1 (Chillán contra sus vecinas el mismo día) de la repetición, escrita antes de abrir la
ventana nueva.

## Cifras por cuadrante (contribución media por día, K)

| Volcán y año | p del criterio | NE | SE | SO | NO | p sin días hacia el O |
|---|---|---|---|---|---|---|
| Chillán 2026 | 0,032 | −0,030 (n 6) | +0,005 (n 16) | −0,165 (n 1) | −0,257 (n 5) | 0,287 |
| Antuco 2026 | 0,802 | +0,100 (n 6) | +0,044 (n 17) | +0,123 (n 3) | −0,139 (n 4) | 0,777 |
| Longaví 2026 | 0,723 | +0,174 (n 3) | +0,004 (n 27) | −0,022 (n 1) | +0,126 (n 3) | 0,665 |
| Chillán 2025 | 0,383 | +0,023 (n 17) | −0,015 (n 27) | sin días | −0,065 (n 1) | 0,388 |
| Antuco 2025 | 0,021 | −0,013 (n 20) | −0,026 (n 23) | −0,313 (n 2) | −0,286 (n 1) | 0,096 |
| Longaví 2025 | 0,439 | +0,026 (n 14) | −0,003 (n 33) | sin días | −0,125 (n 1) | 0,437 |
