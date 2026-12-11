# S38: la cuña de VIIRS en el verano sin pluma (ventana A). Informe, 08-12-2026

Criterio `criterio_2026-12-08.md` (`df26389`), empujado antes de bajar un solo dato. Código `scripts/s38_medir.py`
(línea base de código en verde: reproduce exacto S36f T2). Cifras: `resultados/s38_poder.json` (`d195361`, commiteado
antes de tocar B), `resultados/s38_paso0_A.json` y `resultados/s38_diag_poder.txt`. **Nada de B se ha abierto**: sólo
se bajó y se contaron archivos.

**Rótulo de la fase A: INSTRUMENTO NO VIVO en verano.** Poder a 1 K de 0,36 con los 52 días evaluables de A (pide
0,8). Por el criterio §5, B no se mide sin una enmienda escrita antes de armar su cubo.

## Para geólogo

La prueba mira si, a sotavento de la cumbre, la diferencia 11 menos 12 µm de VIIRS queda más fría que a barlovento con
el viento del día, comparado con lo que daría el viento de otro día. Para saber si serviría en el verano, se le metió una
pluma falsa de 1 K a los días de verano de 2025-26, cuando Chillán no tenía pluma, y se contó cuántas veces la prueba la
encuentra. La encuentra en 36 de cada 100 remuestreos. En primavera, con el mismo código, la encontraba en 87.

**Por qué.** No es que el verano sea más ruidoso: la variación del D diario es igual o menor (0,43 contra 0,50 K), el
nulo es igual de angosto (0,044 contra 0,052 K) y la pluma falsa mueve la cifra lo mismo (0,23 contra 0,24). Lo que
cambia es el punto de partida: **en verano, sin pluma, el lado a sotavento de Chillán ya sale más tibio** que con el
viento de otro día (efecto +0,08 K, p 0,97). Una pluma de 1 K tiene que vencer primero esos 0,08 K y queda en sólo 1,5
veces el ancho del nulo. En primavera partía en cero (−0,008 K). Es lo mismo que S36a encontró en GOES para el mismo
verano (el sotavento 0,2 K más tibio en promedio): **dos sensores distintos ven el mismo sesgo de sotavento en la tarde
de verano**, probablemente el calentamiento del terreno y la convección de la tarde sobre la cordillera, que el viento
ordena.

**Lo que más pesa para leer S36f.** Antuco en el verano sin pluma **dispara solo**: efecto −0,11 K, p 0,026. Es más
grande que el −0,087 K que dio Chillán en la primavera de 2026 en S36f. O sea, en verano la meteorología sola produce,
en un volcán sin pluma, efectos del tamaño de la señal que buscamos, y del signo de una pluma. En primavera los tres
controles de S36f estaban en cero, así que S36f no queda invalidado; pero el −0,087 K deja de ser "diez veces más que
cualquier control": en otra estación un control sin pluma llega ahí.

| Ventana A (verano 2025-26, sin pluma) | Días | Efecto (K) | p | D diario: media y desviación (K) |
|---|---|---|---|---|
| Chillán | 52 | +0,081 | 0,97 | +0,07 y 0,43 |
| Antuco | 52 | **−0,113** | **0,026** | −0,03 y 0,45 |
| Longaví | 51 | −0,025 | 0,25 | −0,03 y 0,30 |
| Chillán, primavera 2025 (referencia) | 51 | −0,008 | 0,46 | −0,02 y 0,50 |

| Poder a 0,5 K / 1 K | n = 20 | 30 | 40 | 52 (n_A) |
|---|---|---|---|---|
| Verano A | 0,06 / 0,17 | 0,03 / 0,27 | 0,03 / 0,32 | 0,04 / 0,36 |

Línea base: nulo calibrado (0,06 de p ≤ 0,05 sin pluma, pide ≤ 0,09); paso 0 de A pasa (62 días con viento, 17 fuera
del SE).

## Qué queda y qué no hacer

- **B se sigue bajando a ciegas sin costo** (13 días al 07-12, 23 recortes, 6 MB), por si Nicolás pide una enmienda;
  nadie arma su cubo ni lo mira. No hay tarea programada para eso.
- **Una enmienda tendría que elegirse sólo por poder en A**, como S36a. Lo que se ve en A no la favorece: el sesgo de
  sotavento está en la tarde, y VIIRS de día sólo pasa en la tarde; no hay franja horaria que cortar. Mi recomendación
  es **no enmendar** y dejar la cuña de VIIRS de verano como SIN PODER por diseño, salvo que Nicolás quiera probar una
  variante concreta.
- No repetir: el poder de la cuña con 33 días en primavera (0,85 a 1 K) no se traslada al verano. Cualquier prueba de
  sotavento contra barlovento en verano tiene que medir antes el sesgo de sotavento sin pluma en el mismo volcán y en los
  controles.
