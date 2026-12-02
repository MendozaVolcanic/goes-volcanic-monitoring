# S34b: prueba por día de tarde. Estado al 02-12-2026 (sin medir)

Criterio: `criterio_2026-12-02.md`, commit `70d12a4`, empujado antes de contar las clases de los días nuevos y antes de
bajar GOES de ellos. **No se midió**: falta el gatillo (6 días CON y 6 SIN con la compuerta del anillo en la franja).

## 1. Conteo de VOLCAT del 28-11 al 01-12 (sin GOES ni detector)

`scripts/s34b_contar.py 2026-12-01`, regla de S22b sobre los PNG de la cosecha. Salidas
`resultados/s34b_clases_desde_2811.csv` (clase por cuadro) y `resultados/s34b_conteo_2026-12-01.json`.

| Día | Clase del día | Por qué | Cuadros P / N / otro en el día | En la franja 16:50 a 21:00 UTC |
|---|---|---|---|---|
| 28-11 | fuera | "otro" en el día | 0 / 123 / 20 | 0 / 13 / 13 |
| 29-11 | fuera | "otro" en el día | 0 / 112 / 28 | 0 / 19 / 6 |
| 30-11 | fuera | un P sólo fuera de la franja | 1 / 121 / 9 | 0 / 22 / 0 |
| 01-12 | fuera | "otro" en el día (y SSEC con 105 cuadros) | 0 / 53 / 52 | 0 / 6 / 10 |

**0 CON, 0 SIN.** En estos cuatro días VOLCAT casi no dibujó a Chillán (un solo cuadro P, de mañana) y casi todo
día tiene algún cuadro "otro" (ceniza a menos de 50 km sin objeto anclado, manto o barra sin leer). La cosecha llega al
02-12 a mediodía, con 2 errores en todo el manifiesto.

## 2. Poder y tamaño previos (días ya vistos, criterio §6)

`scripts/s34b_poder.py`, `resultados/s34b_poder_previo.json`. X = fracción de cuadros de la franja alcanzados por la
unión S26a.

- Pozo CON (días del desarrollo con P en la franja y tarde evaluable, más 25 a 27-11 de V1): 11 días, X de 0 a 1,
  media 0,47.
- Pozo SIN (los 16 días sin VOLCAT de 903 con tarde evaluable): **2 días**, los dos con X = 0. Los otros 14 tienen la
  tarde nublada o sin evaluar.
- 2025: 39 de 62 días con tarde evaluable, media 0,062.

| Días | Rechazo del placebo 2025 (b) a α 0,05 | α_cal (b) | Poder a α 0,05 | Poder a α 0,01 |
|---|---|---|---|---|
| 5 + 5 | 0,002 | 0,05 | 0,58 | 0,20 |
| 6 + 6 | 0,008 | 0,05 | 0,78 | 0,48 |
| 8 + 8 | 0,013 | 0,05 | 0,96 | 0,61 |

El placebo rechaza muy poco porque la mayoría de las tardes de 2025 dan X = 0 (empates). La parte (a) del placebo, que
desliza la secuencia real de etiquetas sobre 2025, sólo se puede hacer al medir.

## 3. Lo que esto dice del plazo

En el desarrollo, **2 de 16** días sin VOLCAT tienen la tarde evaluable: VOLCAT dibuja en tardes despejadas y las tardes
sin VOLCAT suelen estar nubladas. Al mismo ritmo, juntar 6 días SIN toma meses, y en 4 días nuevos hubo 0 SIN por la
regla de "ni un cuadro otro en todo el día". Lo más probable es que al 31-01-2027 el rótulo sea **NO DECIDIBLE (pocos
días)**. Ésa es la confusión de fondo de 902: el día con VOLCAT es, sobre todo, un día despejado de tarde.

Lo que se puede decidir sin mirar el detector en los días nuevos (decisión de Nicolás, §STATUS S34): dejar el criterio
como está, o enmendarlo **antes del gatillo** para que SIN acepte cuadros "otro" fuera de la franja. Cualquier enmienda
se escribe y se empuja antes de volver a contar.

## 4. Próximo paso

Cada semana: `s33_cosechar_chillan_desde.py --desde 2026-11-28` y `s34b_contar.py <último día completo>`. Cuando haya
6 CON y 6 SIN por clase, bajar ACMF de esos días y ver la compuerta (gatillo); recién ahí L1b y la medida única.
