# S36f: ¿está más frío el sector SSE de Chillán en 2026? Criterio y decisión previa, 07-12-2026

Encargo de la sesión S36 del 07-12 (Nicolás pidió seguir), sobre la pista post hoc de S36e (`INFORME.md` §5). Escrito,
commiteado y empujado **antes de calcular cualquier cantidad de 2026** salvo las cuatro pasadas del 25-10 y del 08-11
que generaron la hipótesis (y que quedan fuera). Usa sólo los datos ya bajados para S36e
(`D:\goes_notas\s36\s36e\cubo_*.npz`); no baja nada.

## 0. Por qué

S36e no alcanzó poder porque el cuarto de ±45° alrededor del viento GFS diluye la pluma (ocupa el 11 % del cuarto) y
el rumbo del GFS no es fiable a la escala de un píxel de 750 m. Pero la pluma de Chillán va casi siempre al E y SE
(S30b: 60 de 90 huellas de VOLCAT entre 90° y 180°; paso 0 de S36e: 29 de 33 días con viento hacia el E o el S). Un
**sector fijo y angosto** donde la pluma suele ir no depende del rumbo del GFS y se diluye menos. En los dos días con
verdad fina, las cuatro pasadas de VIIRS mostraron frío en M15 − M16 entre el SE y el S del cráter, que no estaba en
Antuco ni es costumbre del lugar en 2025.

Lo que esta prueba **no puede** separar por sí sola de la pluma: cualquier cosa fija en 2026 que enfríe la BTD en ese
sector y no en 2025. Las dos candidatas: **el depósito de ceniza** al SE (ceniza en el suelo también baja la BTD) y
**nieve distinta en 2026** (S31f: la huella de 2026 tenía más nieve que la de 2025). Antuco controla la nieve regional,
no la del macizo de Chillán ni el depósito. Por eso hay una lectura con el viento (§5), informativa.

## 1. Datos y cantidad por pasada

- Cubos de S36e (pasadas de tarde, las tres plataformas), con `utiles` y `anomalia` de `scripts/s36e_medir.py` sin
  cambios: celdas de 0,75 km, cumbre a ≤ 50°, compuerta de nubes del anillo de 20 a 40 km, A′ = BTD menos su
  costumbre de 2025 (sin el propio día si es de 2025) menos el ajuste por cota del anillo, celdas con BT de M15 bajo 250
  K fuera, posición corregida por paralaje a 4,5 km.
- **Ocho sectores de 45° con bordes en múltiplos de 45°** desde el N, entre 5 y 25 km de la cumbre (posición
  corregida). **Sector fijado: 135° a 180°** (entre el SE y el S), el centro de lo frío en las cuatro pasadas de la
  pista (las rotaciones más frías estuvieron centradas en 142°, 172° y 202°). Cada sector necesita al menos 30 celdas
  con A′; si no, la pasada no cuenta.
- **E(pasada)** = media de A′ en el sector fijado menos la media de las medias de los otros siete. Pluma o depósito en
  el sector: E negativo.
- **R(pasada)** = 1 si el sector fijado está entre los dos más fríos de los ocho (secundario; la referencia de 2025 con
  la versión de 12 rotaciones fue 22 %, el azar es 25 %).
- **Unidad: el día** (regla del workspace). E_día = media de E de las pasadas usables del día; R_día igual.
- **Días**: 2025 del 21-09 al 21-11; 2026 del 21-09 al 24-11 **sin el 25-10 ni el 08-11**. No hace falta viento.

## 2. T1: las dos comparaciones que deciden

- **Año (p_año)**: T_año = media de E_día en Chillán 2026 menos media de E_día en Chillán 2025. Nulo: 10.000
  permutaciones de la etiqueta de año entre los días (semilla 0). p de una cola (2026 más frío).
- **Antuco (p_par)**: en los días de 2026 con E_día en Chillán y en Antuco, Δ_día = E_día(Chillán) − E_día(Antuco)
  (cada volcán con su propio sector 135° a 180°, 5 a 25 km, contra su propia costumbre). T_par = media de Δ_día. Nulo:
  10.000 cambios de signo al azar por día. p de una cola.
- Se informan también: R (fracción de días con el sector entre los dos más fríos) en Chillán 2026, 2025 y Antuco 2026;
  Antuco 2026 contra Antuco 2025 y Longaví 2026 contra Longaví 2025 (mismo T_año, informativo: si la región entera se
  enfrió en ese sector, es nieve o meteorología, no pluma).

## 3. Poder y línea base roja (sólo 2025, antes de abrir 2026)

- **Pluma sintética**: en cada pasada usable de Chillán 2025, una franja de 3 km de ancho (lo que mide la pluma en
  Landsat más medio píxel) a lo largo del viento GFS de esa pasada, de 3 a 25 km del cráter, con δ = 0,5 y 1,0 K
  restados a A′. El viento GFS sólo pone la pluma donde suele ir en primavera (casi siempre al E y SE), no entra en el
  estadístico. Las pasadas sin viento GFS o con V < 3 m/s no llevan pluma (como una tarde en calma).
- **Poder de T_año**: 500 divisiones al azar de los días de 2025 en dos mitades disjuntas; una hace de "2026" con la
  pluma, la otra de referencia sin pluma; prueba de §2 con 2.000 permutaciones. **Poder de T_par**: en la mitad "2026",
  Chillán con pluma contra Antuco sin pluma los mismos días, 2.000 cambios de signo. **Poder = fracción de divisiones
  con p_año ≤ 0,05 y p_par ≤ 0,05 a la vez.** Las mitades tienen 26 y 27 días contra los ~34 y 53 reales: el poder
  queda corto, no largo.
- **Instrumento vivo**: poder a 1,0 K ≥ 0,8. Si no, 2026 no se abre (como S36e).
- **Línea base roja**: (i) sin pluma, la fracción de divisiones con p_año ≤ 0,05 tiene que ser ≤ 0,09 (nulo
  calibrado); (ii) en 2025 completo, Chillán contra Antuco (p_par de 2025) tiene que dar p > 0,05: sin pluma, el sector
  de Chillán no puede estar más frío que el de Antuco contra sus propias costumbres. Si (i) o (ii) fallan, no se abre
  2026.

## 4. Rótulos (escritos antes)

- **VE EL SECTOR**: p_año ≤ 0,05 y p_par ≤ 0,05. El sector SSE de Chillán está más frío en 2026 que en 2025 y que el
  mismo sector de Antuco los mismos días.
- **NO SE DISTINGUE**: p_año > 0,20 y poder a 0,5 K ≥ 0,8.
- **SIN PODER**: p_año > 0,05 y poder a 0,5 K < 0,5.
- **NO DECIDIBLE**: cualquier otro caso (incluido uno de los dos p ≤ 0,05 y el otro no).
- Un VE EL SECTOR **no distingue la pluma del depósito ni de la nieve local de 2026** (§0). Eso lo lee §5.

## 5. Lectura con el viento (informativa, no decide)

Los días de Chillán 2026 se parten según el viento GFS medio de la tarde (650 a 550 hPa, V ≥ 3 m/s): **hacia el
sector** (rumbo a ≤ 45° de 157,5°) y **lejos del sector** (a más de 90°). Pluma: E_día más negativo los días hacia el
sector. Depósito o nieve: igual los dos grupos. Se informa la diferencia de medias y un p por permutación de los grupos
(10.000). Con pocos días lejos del sector (el paso 0 de S36e dio 10 días fuera del SE), puede no decir nada.

## 6. T2: cuña angosta a lo largo del viento (opcional)

La prueba de S36e (matriz M[d, e] con el viento de otro día como nulo, mismos controles Chillán 2025, Antuco y Longaví
2026 y mismas reglas de rótulo) con **cuñas de ±15°** a sotavento y barlovento **de 3 a 20 km** en vez de cuartos. Poder
en 2025 con una franja de 3 km de ancho y 3 a 20 km de largo a lo largo del viento GFS **corrido por un error de rumbo
al azar N(0°, 30°)** por pasada (la escala de S36b), 500 remuestreos con reposición de **33 días** (los evaluables de
2026 en el paso 0), 2.000 permutaciones. T2 sólo se mide en 2026 si su poder a 1,0 K es ≥ 0,8; si no, T2 = SIN PODER y
no se abre.

## 7. Reglas

Nada se baja. Piso de D: 6,5 GB (S36f sólo escribe resultados chicos). Nada de VIIRS al dashboard ni a `src/`, nada de
SSEC ni VOLCAT. El 25-10 y el 08-11 quedan fuera de todo lo que decide. Cualquier cambio después de ver el poder va en
una enmienda empujada antes de abrir 2026. Código: `scripts/s36f_medir.py` (`--poder`, commiteado con su resultado antes
de `--medir`).
