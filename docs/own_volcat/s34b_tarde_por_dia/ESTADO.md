# S34b: prueba por día de tarde. Estado al 02-12-2026 (sin medir)

> **No medir antes del 01-02-2027** (S47, 28-12-2026), aunque se llegue a 6 CON y 6 SIN: la medida lee GOES de Chillán de días de la ventana ciega de S36a.
> El gatillo vence el 31-01-2027; la medida no tiene fecha límite. Ver `../s36a_repeticion_viento/DECLARACION_B.md`.

## Conteo semanal al 27-12-2026 (tarea programada, cosecha del 28-12)

`scripts/s34b_contar.py 2026-12-27`, `resultados/s34b_conteo_2026-12-27.json`. Con la enmienda 1. La primera cosecha
del día falló en 118 PNG por cortes de red; se repitió hasta quedar en los 2 con error que ya venían de la semana
anterior, y se recontó (7.210 cuadros en total desde el 29-10). El CSV de clases sólo sumó filas (746 nuevas, del 21 al
27-12; `git diff --numstat` 746 / 0).

| Día | Clase | Por qué | En la franja (P / N / otro) |
|---|---|---|---|
| 21-12 | fuera | VOLCAT en 19 de 26 cuadros de la franja (pide 21) | 0 / 19 / 0 |
| 22-12 | fuera | VOLCAT en 18 de 26 | 0 / 18 / 0 |
| 23-12 | fuera | VOLCAT en 18 de 26 | 0 / 18 / 0 |
| 24-12 | fuera | VOLCAT en 19 de 26 | 0 / 19 / 0 |
| 25-12 | fuera | VOLCAT en 19 de 26 | 0 / 19 / 0 |
| 26-12 | fuera | P sólo fuera de la franja (23:00, 23:20 y 23:30 UTC); 18 "otro" en la franja | 0 / 0 / 18 |
| 27-12 | fuera | P sólo fuera de la franja (00:00 UTC); 13 "otro" en la franja | 0 / 6 / 13 |

**Total al 27-12: 2 CON, 6 SIN, 22 fuera.** Falta el lado CON (2 de 6), así que el gatillo no llega y **no se midió**.

**Cómo se lee.** VOLCAT volvió a marcar Chillán la noche del 26-12: cuatro cuadros entre las 23:00 y las 00:00 UTC (20 a
21 h de Chile), dos horas después de que cierra la franja (21:00 UTC). Es un solo episodio partido en dos fechas UTC, y no
cuenta como tarde. Del 21 al 25-12 no hubo pluma ni nube en la franja, pero SSEC publicó 18 o 19 de sus 26 cuadros y el
criterio pide 21: quedan fuera por falta de cuadros, no por lo que se ve. No se cambia el criterio.

## Conteo semanal al 20-12-2026 (tarea programada, cosecha del 21-12)

`scripts/s34b_contar.py 2026-12-20`, `resultados/s34b_conteo_2026-12-20.json`. Con la enmienda 1. Con espacio en D:
(unos 14 GB) la cosecha se puso al día desde el 07-12 (6.432 cuadros en total desde el 29-10; 2 con error de
descarga, que el registro no detalla). El CSV de clases sólo sumó filas (1.571 nuevas, del 07 al 20-12; ninguna fila
anterior cambió, `git diff --numstat` 1571 / 0).

| Día | Clase | Por qué | En la franja (P / N / otro) |
|---|---|---|---|
| 07-12 | **SIN** | VOLCAT en 26 de 26 cuadros de la franja, ningún P | 0 / 26 / 0 |
| 08-12 | **SIN** | VOLCAT en 25 de 26 | 0 / 25 / 0 |
| 09-12 | **SIN** | VOLCAT en 23 de 26 | 0 / 23 / 0 |
| 10-12 | **SIN** | VOLCAT en 22 de 26; 12 "otro" fuera de la franja (enmienda 1) | 0 / 22 / 0 |
| 11-12 | fuera | VOLCAT en 15 de 26 cuadros de la franja (pide 21) | 0 / 15 / 0 |
| 12-12 | fuera | VOLCAT en 16 de 26 | 0 / 16 / 0 |
| 13-12 | fuera | VOLCAT en 15 de 26 | 0 / 15 / 0 |
| 14-12 | fuera | 14 "otro" en la franja | 0 / 3 / 14 |
| 15-12 | **SIN** | VOLCAT en 21 de 26 (justo en el mínimo) | 0 / 21 / 0 |
| 16-12 | fuera | VOLCAT en 20 de 26 | 0 / 20 / 0 |
| 17-12 | fuera | P sólo fuera de la franja | 0 / 20 / 0 |
| 18-12 | fuera | VOLCAT en 19 de 26 | 0 / 19 / 0 |
| 19-12 | fuera | VOLCAT en 20 de 26 | 0 / 20 / 0 |
| 20-12 | fuera | VOLCAT en 17 de 26 | 0 / 17 / 0 |

**Total al 20-12: 2 CON, 6 SIN, 15 fuera.** El lado SIN ya llegó a 6; el CON sigue en 2 (el 02 y el 03-12). El gatillo
pide 6 y 6, así que **no se midió**. En lo físico: desde el 04-12 VOLCAT no ha marcado pluma de tarde en Chillán (el
único P, del 17-12, cae fuera de la franja). La mayoría de los días quedan fuera porque SSEC publica menos cuadros que
en noviembre (de 75 a 124 por día, contra unos 140), no porque haya nube ("otro"): el día no junta los 21 de 26
cuadros de la franja que pide el criterio.

## Sin conteo el 14-12-2026 (tarea programada): D: bajo el piso

**Falla anotada (regla 8 de la tarea).** D: quedó en 6,46 GB libres, bajo el piso de 6,5 GB, antes de la cosecha.
`s33_cosechar_chillan_desde.py` baja PNG de VOLCAT a D:, así que no se corrió, y tampoco `s34b_contar.py` (contar sin
cosechar dejaría días a medias en el CSV). El total sigue en el conteo al 06-12: **2 CON, 1 SIN, 6 fuera**. La
cosecha es reanudable desde el 28-11 y se pone al día en cuanto haya espacio.

## Conteo semanal al 06-12-2026 (S37, cosecha del 07-12)

`scripts/s34b_contar.py 2026-12-06`, `resultados/s34b_conteo_2026-12-06.json`. Con la enmienda 1. El CSV de clases
sólo sumó las 98 filas del 06-12 (ninguna fila anterior cambió).

| Día | Clase | Por qué | En la franja (P / N / otro) |
|---|---|---|---|
| 28-11 a 05-12 | como el conteo del 05-12 | 02 y 03-12 CON; los demás fuera | |
| 06-12 | **SIN** (el primero) | ningún P ni "otro" en el día; VOLCAT en 26 de 26 cuadros de la franja | 0 / 26 / 0 |

**2 CON, 1 SIN, 6 fuera.** SSEC sigue publicando menos cuadros que en noviembre (98 el 06-12 contra unos 140), pero el
06-12 la franja de tarde estuvo completa. El gatillo (6 y 6) sigue lejos.

Criterio: `criterio_2026-12-02.md`, commit `70d12a4`, empujado antes de contar las clases de los días nuevos y antes de
bajar GOES de ellos. **Enmienda 1** (`enmienda_1_2026-12-02.md`, commit `02908fb`, decisión de Nicolás del 02-12,
empujada antes de recontar): el día SIN acepta cuadros "otro" fuera de la franja; sigue exigiendo ningún P en el día,
ningún "otro" en la franja y VOLCAT en 21 de 26 cuadros de la franja. **No se midió**: falta el gatillo (6 días CON y 6
SIN con la compuerta del anillo en la franja).

**Con la enmienda 1** (recuento y poder rehechos): los cuatro días del 28-11 al 01-12 siguen fuera (28-11, 29-11 y
01-12 tienen 13, 6 y 10 "otro" en la franja; el 30-11 un P de mañana), como decía la enmienda antes de recontar. En el
desarrollo el pozo SIN pasa de 16 a 19 días por clase y de 2 a 4 con la tarde evaluable (X 0; 0; 0; 0,17); el poder
previo queda en 0,57 con 5 y 5, 0,78 con 6 y 6 y 0,94 con 8 y 8 (α 0,05), `resultados/s34b_poder_previo_enmienda1.json`.
Las secciones 1 a 3 de abajo son el estado con la regla original y quedan como registro.


## 0. Conteo semanal al 05-12-2026 (S35, cosecha del 06-12)

`scripts/s34b_contar.py 2026-12-05`, `resultados/s34b_conteo_2026-12-05.json`. Con la enmienda 1.

| Día | Clase | Por qué | En la franja (P / N / otro) |
|---|---|---|---|
| 28-11 a 01-12 | fuera | como antes | |
| 02-12 | **CON** | 3 P en la franja | 3 / 4 / 11 |
| 03-12 | **CON** | 2 P en la franja | 2 / 10 / 6 |
| 04-12 | fuera | VOLCAT en sólo 12 de 26 cuadros de la franja (mínimo 21) | 0 / 12 / 0 |
| 05-12 | fuera | un P fuera de la franja | 0 / 13 / 0 |

**2 CON, 0 SIN, 6 fuera.** El 04-12 habría sido el primer SIN, pero SSEC tiene pocos cuadros desde el 01-12 (105, 96,
102, 80 y 69 por día contra unos 140 en noviembre): si la falta de cuadros sigue, la vía junta días CON y casi ningún
SIN, y el gatillo de 6 y 6 se aleja.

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

Lo que se podía decidir sin mirar el detector en los días nuevos: dejar el criterio como estaba, o enmendarlo antes del
gatillo para que SIN acepte cuadros "otro" fuera de la franja. **Nicolás eligió enmendarlo (enmienda 1, 02-12).** La
enmienda amplía los días que pueden ser SIN, no los que se pueden evaluar: la nube de las tardes sin VOLCAT sigue
siendo el límite.

## 4. Próximo paso

Cada semana: `s33_cosechar_chillan_desde.py --desde 2026-11-28` y `s34b_contar.py <último día completo>`. Cuando haya
6 CON y 6 SIN por clase, bajar ACMF de esos días y ver la compuerta (gatillo); recién ahí L1b y la medida única.
