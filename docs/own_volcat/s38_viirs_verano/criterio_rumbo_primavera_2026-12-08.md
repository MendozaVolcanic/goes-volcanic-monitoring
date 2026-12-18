# S38c: ¿el lado más frío de la corona sigue al viento? Prueba en la primavera, fuera de la muestra que lo sugirió. Criterio, 08-12-2026

Encargo de Nicolás del 08-12 ("continúa con todo"), mientras anota las cámaras de S38b. Escrito, commiteado y empujado
**antes de calcular esta cifra en cualquier pasada de la primavera** (2025 o 2026).

## 0. Por qué

En S38b, post hoc, la cuña más fría de la corona de Chillán apuntó hacia el viento GFS en 11 de 12 pasadas del verano
2026-27 (con pluma), y no en el verano 2025-26 sin pluma ni en Antuco (`INFORME_B_camaras.md`). Es lo que haría una
pluma: el frío de la diferencia 11 menos 12 µm se va donde el viento lleva la ceniza. Pero se vio en los mismos datos que
lo sugirieron, con 12 pasadas y un viento casi siempre al SE. **Una regla vista en un lado tiene que aparecer en datos
que no la generaron.** La primavera ya está bajada (S36e) y nunca se miró con esta cifra.

Lo que no es independiente: S36e y S36f ya usaron la primavera de 2026 con otras cifras (la cuña a sotavento contra la
de barlovento, p 0,13). Esta cifra es otra (hacia dónde apunta el mínimo, no cuánto más frío es el sotavento), pero los
datos son los mismos: un resultado positivo aquí es apoyo, no una confirmación ciega.

## 1. La cifra

Todo de `criterio_camaras_2026-12-08.md` §1 sin cambios (grilla, pasada usable, A′, corona de 3 a 20 km, 24 cuñas de
±15°, al menos 40 celdas, c(θ) = media de la cuña menos media de la corona), con la **costumbre de la primavera de
2025** (la de S36e: 21-09 al 21-11-2025, sin el propio día si la pasada es de 2025). Por día:

- **Perfil del día**: media de c(θ) entre las pasadas usables del día, rumbo por rumbo.
- **θ_frío** = el rumbo del mínimo del perfil del día.
- **Viento del día** = media vectorial del viento GFS (650 a 550 hPa) a la hora de cada pasada usable con V ≥ 3 m/s;
  sin ninguna, el día no cuenta.
- **Diferencia del día** = ángulo entre θ_frío y el viento del día (0° a 180°).
- **Q** = mediana de las diferencias. Pluma: Q chico.
- **Nulo**: 10.000 permutaciones del viento entre los días de la misma ventana y volcán (semilla 0); p = (1 + #{Q* ≤ Q})
  / 10.001, una cola. Lo que es fijo del lugar (depósito, nieve, relieve) apunta igual con cualquier viento y lo absorbe el
  nulo.
- Unidad: **el día** (regla del workspace).

## 2. Grupos

- **Decide**: Chillán, primavera 2026 (21-09 al 24-11, **sin el 25-10 ni el 08-11**).
- **Controles**: Chillán primavera 2025 (sin pluma), Antuco 2026 y Longaví 2026.
- **Informativo**: Antuco y Longaví 2025; los dos días excluidos uno por uno (θ_frío contra el viento y contra lo que mostró
  la verdad fina: el 25-10, ECOSTRESS 180° a 210°); el verano A y B con la misma cifra por día (B es de donde salió la
  idea: no cuenta).

## 3. Poder y línea base (sólo con 2025, antes de calcular 2026)

- **Pluma sintética**: en cada pasada usable de Chillán 2025, franja de 3 km de ancho y 3 a 20 km de largo a lo largo del
  viento GFS de esa pasada corrido por un error de rumbo N(0°, 30°) (semilla 1), δ = 0,5 y 1,0 K restados a A′ (la de
  S36f §6). Pasadas sin viento no llevan pluma.
- **Poder** = fracción de 500 remuestreos con reposición de **33 días** de 2025 (los días con viento de Chillán 2026 en
  el paso 0 de S36e) con p ≤ 0,05 (2.000 permutaciones). **Instrumento vivo**: poder a 1,0 K ≥ 0,8; si no, 2026 no se
  mide y se dice.
- **Nulo calibrado**: 200 remuestreos de 33 días de 2025 sin pluma; la fracción con p ≤ 0,05 tiene que ser ≤ 0,09.
- El JSON del poder se commitea y empuja antes de calcular cualquier día de 2026.

## 4. Rótulos (escritos antes)

- **SIGUE AL VIENTO**: p26 ≤ 0,05 y los tres controles con p > 0,10.
- **NO SEPARA**: p26 ≤ 0,05 y algún control con p ≤ 0,05.
- **NO SIGUE**: p26 > 0,20 y poder a 0,5 K ≥ 0,8.
- **SIN PODER**: p26 > 0,05 y poder a 0,5 K < 0,5.
- **NO DECIDIBLE**: cualquier otro caso.

## 5. Mapas de la primavera de 2026 para las cámaras

La regla por pasada de S38b aplicada a la primavera de 2026, con su propio umbral: **U_primavera = percentil 5 de S en
las pasadas usables de Chillán primavera 2025**, commiteado antes de armar los mapas. Página aparte en
`camaras_primavera/`, con las horas primero y los mapas después, para que Nicolás las compare con las cámaras igual que
las de S38b. Incluye el 25-10 y el 08-11 marcados como días con verdad fina (control positivo visible, no cuenta).

## 6. Reglas

Mismos datos de S36e (nada se baja), mismo código que S38b (`s38_camaras.py`) más `scripts/s38_rumbo.py`. VIIRS sólo en
`docs/`. Cualquier cambio después de ver el poder va como enmienda escrita antes de calcular 2026.
