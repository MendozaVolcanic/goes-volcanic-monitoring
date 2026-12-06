# S34c: el píxel crudo de la corona. Informe (02-12-2026)

Criterio `criterio_2026-12-02.md`, commit `8efee25`, empujado antes de calcular nada en estos 42 píxeles. Medida:
`scripts/s34c_medir.py` (commit `8a0fb22`), resultado `resultados/s34c_resultado.json` (commit `72ec3c4`), log en
`D:\goes_notas\s34\s34c_medir.log`. Una sola corrida, 158 s.

**Corrección del 04-12-2026 (por día).** El "rango 0,00" de este documento cuenta cuadros de 10 minutos, y la unidad es
el día. Los cuadros de 2026 sin VOLCAT vienen de **sólo 7 días**: estar bajo todos da p = 0,125, que es el mínimo
posible con 7 días. Contra los 45 días evaluables de 2025, el 25-10 da p = 0,065 (2 días tienen algún cuadro tan bajo) y
el 08-11 da p = 0,022 (ninguno). Compatible con señal en el píxel de la pluma, **no probada**.
(`docs/own_volcat/s35a_sensibilidad/scripts/s35a_dias_ref.py`, `resultados/s35a_dias_ref.json`.)

## 1. Qué se preguntó y por qué

S34a mostró que el anillo de S23b no tiene dato en el píxel de la pluma las dos mañanas con verdad fina: el 25-10 lo
borra la máscara de borde de nube dinámica y el 08-11 el pareo por BT11 se queda sin controles. La pregunta de S34c es
física: si se le quitan al anillo esas dos protecciones y se mira cada píxel de 4 a 10 km del cráter contra su propia
costumbre de 2025 (A_p de S25a: BTD propia menos su base de 2025 menos la corrección regional por cota), ¿la pluma de
esas dos mañanas aparece por debajo de lo que el mismo píxel hace en un año tranquilo, a un costo de falsa alarma
aceptable?

## 2. Rótulo: **NO SIRVE**

Por la regla de §4: ningún q de la grilla deja la falsa alarma diurna de 2025 por día en 0,10 o menos.

| q (percentil) | Días de 2025 encendidos / evaluados | FA25 |
|---|---|---|
| 0,1 | 12 / 47 | 0,255 |
| 0,25 | 12 / 47 | 0,255 |
| 0,5 | 14 / 47 | 0,298 |
| 1 | 20 / 47 | 0,426 |
| 2 | 26 / 47 | 0,553 |
| 3 | 33 / 47 | 0,702 |
| 5 | 42 / 47 | 0,894 |

Con 42 píxeles y 49 cuadros diurnos, aun el percentil 0,1 de cada píxel se cruza en dos cuadros seguidos en uno de cada
cuatro días de 2025. Fuera de muestra (oct-nov 2024, informativo) es peor: **FA24 = 19/41 = 0,463**.

**Línea base roja: exacta.** `regional_px` igual a `Z.regional` en la zona; ensayo en seco de S25a con q = 5: 0,0320;
S de la zona en los cuatro cuadros igual a la tabla de S26a (-0,574; -0,455; -0,608; -0,598 K). **Control positivo:
cumple** (poder 0,22 con 1,0 K contra 0,09 con 0,5 K).

## 3. Lo que se informa sin decidir (a q = 0,1, el menos permisivo)

Por la regla, con NO SIRVE todo lo que sigue sólo se informa y no cambia el rótulo.

**V, verdad fina: los cuatro cuadros se alcanzan, en el píxel de la pluma.**

| Cuadro (UTC) | Píxel con verdad | A en ese píxel (K) | Umbral U (K) | Disparo que lo alcanza | Rango contra 2026 sin VOLCAT |
|---|---|---|---|---|---|
| 25-10 14:20 | (43, 44) | -1,11 | -1,01 | (43, 44) a las 14:10, A -1,37 | 0,00 (n 63) |
| 25-10 14:30 | (43, 44) | -1,08 | -1,12 | (44, 44) a las 14:20, A -1,33 | 0,00 (n 60) |
| 08-11 14:40 | (44, 46) | -1,07 | -0,91 | (44, 46) a las 14:50, A -1,61 | 0,00 (n 50) |
| 08-11 14:50 | (44, 46) | -1,61 | -1,32 | (44, 46) a las 14:50 | 0,00 (n 50) |

El píxel que dispara es el de la pluma o su vecino inmediato, y su A queda **por debajo de todos** los A de ese mismo
píxel en los cuadros evaluados de los 16 días de 2026 sin VOLCAT a ±60 min (rango 0,00). Si la vía hubiera pasado el
filtro de §4, el rótulo habría sido VE LA VERDAD FINA. La expectativa escrita antes (que el 08-11 no se alcanzara porque
la bocanada enfría el píxel) salió equivocada: a diferencia del pareo por BT11 del anillo, A_p no depende de la BT11.

**C2, 2026 sin VOLCAT:** 3 de 6 días evaluables encendidos (0,50); igual con el corrimiento de 0,20 K quitado. Con FA25
0,255 eso es **2026 COMO 2025** (no cumple C2 ≥ 2·FA25). Los días encendidos son 26-10, 31-10 y 06-11 (1, 10 y 5
cuadros con disparo); los evaluables sin disparo, 02-11, 04-11 y 05-11. De los otros 10, ocho no tienen ningún cuadro
diurno evaluado y dos tienen menos de 6 (23-10 con 5, que tiene 4 disparos; 30-10 con 3).

**VOLCAT (descriptivo):** 35 de 93 cuadros P alcanzados (0,38) contra 140 de 649 cuadros N a ±60 min (0,22), Fisher de
una cola p = 0,0008. Hay asociación, débil, con la misma confusión de fondo de 902 (P es sobre todo de tarde despejada).

**Poder:** 0,065 sin inyectar (la falsa alarma por par de cuadros), 0,09 con 0,5 K y 0,22 con 1,0 K. Una capa de 1 K en
un píxel al azar de la corona se ve en uno de cada cinco intentos: la pluma de las dos mañanas está más cerca del borde
inferior de su píxel que una inyección al azar.

## 4. Post hoc: qué enciende los días de 2025

**Post hoc, escrito después de ver NO SIRVE; no cambia ningún rótulo.** `scripts/s34c_posthoc.py`, resultado
`resultados/s34c_posthoc.json`, log `D:\goes_notas\s34\s34c_posthoc.log`. Describe los 105 píxeles que disparan en los
12 días encendidos de 2025 (a q = 0,1) y la máscara ACMF en ellos (0 despejado, 1 probablemente despejado, 2
probablemente nublado, 3 nublado).

- **El 63 % de los disparos de 2025 cae en un píxel que la ACMF llama nublado** (62 con 3, 4 con 2; 28 con 0 y 11 con 1).
  Mediana de A -1,39 K, distancia mediana 8 km (la mitad exterior de la corona), FD mediana 0,22: pasan la compuerta
  del anillo, pero la nube está sobre el píxel mismo. Cuatro días (26-10, 28-10, 29-10 y 16-11) disparan **sólo** en
  píxeles nublados, casi todos de tarde y con los 8 vecinos nublados: el borde de un banco de nube que la compuerta por
  fracción no ve.
- **Los píxeles con verdad fina están despejados para la ACMF**: (43, 44) da 1 a las 14:10 y 14:20 y 0 a las 14:30 del
  25-10; (44, 46) da 0 a las 14:40 y 14:50 del 08-11. El 25-10, en cambio, (44, 46) está nublado (3): la nube del borde
  que borró al anillo en S34a está al lado de la pluma, no encima.
- **Quitar la nube EN el píxel no alcanza por sí solo.** Aun descartando a mano los disparos en píxeles con ACMF 2 o 3
  (sin rehacer la persistencia, así que es una cota optimista), 8 de los 12 días siguen con algún disparo en píxel
  despejado (07-10, 08-10, 05-11, 08-11, 14-11, 15-11, 18-11 y 20-11): del orden de 8/47 = 0,17, sobre 0,10. Pidiendo
  además los 8 vecinos despejados quedan 3 días (05-11, 14-11 y 18-11), pero esa exigencia volvería a borrar el 25-10,
  igual que la máscara de borde.
- El 05-11-2025 dispara de 13:50 a 14:20 en dos píxeles a 9,6 y 9,7 km con el píxel y los vecinos despejados: algo que
  no es nube baja el A de la mañana en el borde exterior de la corona (nieve o sombra de relieve, sin probar).

La lectura, que es una hipótesis y no una prueba: la cola baja de A en la corona de 2025 es sobre todo nube sobre el
píxel, y una exclusión por ACMF en el píxel conservaría las dos mañanas con verdad fina; pero no basta para bajar la
falsa alarma a 0,10, y lo que lo bajaría (exigir vecinos despejados) es justo lo que deja ciego al anillo.

## 5. Las dos preguntas del instrumento

1. *Si la medida estuviera rota, ¿fallaría?* Sí: la línea base roja reproduce la zona al milésimo y el ensayo en seco
   de S25a, y el control positivo ordena 1,0 K sobre 0,5 K.
2. *Si el instrumento estuviera muerto, ¿se vería distinto?* Sí, y no lo está en el píxel de la pluma: los cuatro
   cuadros quedan en el extremo de 2026 sin VOLCAT (rango 0,00), no en el medio. Lo que está muerto es la
   **especificidad en la corona entera**: 42 píxeles por 49 cuadros por día son demasiadas oportunidades, y la cola
   baja de cada píxel en 2025 se cruza sola en uno de cada cuatro días.

## 6. Lo que esto no dice

- No dice que la regla vea la pluma: son dos mañanas y la regla nació de mirarlas (sesgo escrito en el criterio §8).
- El rango 0,00 se calcula sobre el **píxel que dispara**, elegido por el disparo; un día de 2026 sin VOLCAT tiene 42
  píxeles para disparar y el cuadro con verdad uno. Es el mismo problema de comparaciones múltiples que dio FA25 0,255.
- Nada de la noche, ni si lo que baja es ceniza, gas, depósito o nieve, ni la altura.
- **Desvío de procedimiento**: FA24 usó el cubo de 2024 ya armado por S29b (`D:\goes_notas\s29\s29b\r24_btd.npy` y
  `r24_acm.npy`), leído con el mismo lector de S25b, en vez de armarlo en memoria desde la bajada de S25b como decía §5.
  Son los mismos datos y el mismo lector; FA24 es informativo y no decide.

## 7. Qué queda

NO SIRVE cierra la vía del píxel crudo de 2 km **tal como está escrita** (42 píxeles, sin protección de nube). Lo que
sí dejó es que A_p en el píxel de la pluma ve las dos mañanas por debajo de todo 2026 sin VOLCAT. Una vía nueva
necesitaría criterio propio antes de medir, y tendría que bajar las oportunidades sin volver a ciega el píxel de la
pluma. El post hoc (§4) dice que la exclusión de nube EN el píxel sola no basta (cota optimista 0,17); habría que
sumarle menos píxeles, fijados con algo externo a estas dos mañanas (por ejemplo, el rumbo de VOLCAT o del viento). La comprobación natural sigue siendo la planilla del OVDAS (31 horas) y una pasada fina nueva.
