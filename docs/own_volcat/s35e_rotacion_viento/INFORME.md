# S35e (vía V2): ¿la señal de la cumbre de Chillán gira con el viento? Informe, 06-12-2026

Criterio `criterio_2026-12-06.md` (`a95a853`), empujado antes de contar viento o calcular nada; decisión de Nicolás del
06-12. Código `scripts/s35e_paso0.py`, `scripts/s35e_medir.py` (modo `--poder`, commiteado con su resultado en
`98d4971` antes de calcular 2026; modo `--medir`), post hoc `scripts/s35e_posthoc.py`. Cifras en `resultados/`
(`s35e_paso0.json`, `s35e_poder.json`, `s35e_resultado.json`, `s35e_posthoc.json`). Caché en `D:\goes_notas\s35\s35e\`.
Datos: cubos GOES-19 de S25a (2025 del 21-09 al 21-11; 2026 del 21-09 al 24-11, sin el 25-10 ni el 08-11) y GFS ya
bajado. Nada de VIIRS ni de VOLCAT.

**Rótulo según el criterio: SIGUE AL VIENTO**, con evidencia moderada (un p de 0,03 con 28 días, y un control
informativo que llegó al mismo nivel). Es la primera prueba del programa que da señal de la pluma de Chillán en GOES-19
sin usar VOLCAT, las cámaras ni las dos mañanas con verdad fina. Necesita repetirse con días nuevos.

## 1. Para geólogo

**El fenómeno.** Desde julio de 2026, Nevados de Chillán emite todos los días una pluma tenue de gas y ceniza que sube
1 a 2 km sobre el cráter y la lleva el viento. Una pluma así enfría un poco la diferencia de temperatura de brillo entre
11,2 y 12,3 µm del lado hacia donde sopla el viento. Lo que no es pluma (la nieve, el depósito de ceniza, la diferencia
de calibración, el ruido propio de cada píxel de cordillera) está siempre en el mismo lugar, sople hacia donde sople el
viento.

**La prueba.** Cada día de la franja de 10 a 18 hora de Chile, en los píxeles de 4 a 20 km del cráter, se comparó el
cuarto a sotavento del viento de 650 a 550 hPa del GFS con el cuarto a barlovento (cada píxel contra su propia
costumbre de 2025, con la corrección regional de S34c y la paralaje corregida a 4,5 km). La comparación justa es contra
el mismo día **con el viento de otro día**: así, todo lo que no gira con el viento del día queda igual a los dos lados.
Para saber si lo que gira con el viento es pluma o es meteorología de sotavento (nubes, foehn), la misma prueba se pasó
en Chillán 2025 y en Antuco y Longaví 2026, con la misma meteorología y sin pluma.

**Lo que salió.**

| Volcán y año | Días evaluables | Efecto (K) | p | ¿Decide? |
|---|---|---|---|---|
| **Chillán 2026** | 28 | −0,055 | **0,032** | sí |
| Chillán 2025 | 45 | −0,004 | 0,38 | sí (control) |
| Antuco 2026 | 30 | +0,039 | 0,80 | sí (control) |
| Longaví 2026 | 34 | +0,018 | 0,72 | sí (control) |
| Antuco 2025 | 46 | −0,039 | 0,021 | no (informativo) |
| Longaví 2025 | 49 | −0,002 | 0,44 | no (informativo) |

(Efecto: T menos la media del nulo, post hoc. p de una cola con 10.000 permutaciones.)

En Chillán 2026 el lado a sotavento queda más frío de lo que quedaría con el viento de otro día, por unas dos
desviaciones del nulo. En el mismo volcán en 2025, sin pluma, no pasa, y en Antuco y Longaví en 2026 tampoco. El tamaño
calza con la física esperada: equivale a pintar una pluma de unos 0,5 a 0,6 K de enfriamiento en una cuña de ±15° y 4 a
12 km a sotavento (en 2025, una pluma sintética de 0,5 K corrió T en −0,048 K; Chillán 2026 está −0,055 K bajo su
nulo), del orden de lo que S20b midió en el píxel con pluma (cerca de 1 K con f de 0,18 a 0,43).

**Por qué la evidencia es moderada y no fuerte.**
1. **Un control informativo llegó al mismo nivel.** Antuco 2025 dio p 0,021 (−2,09 desviaciones), igual que Chillán
   2026 (−2,05). De las cinco pruebas sin pluma esperada, una cayó bajo 0,05, lo que es compatible con el azar (se
   esperaban 0,25), pero muestra que el sotavento meteorológico de una cumbre puede producir este nivel en algún año. El
   criterio lo dejó como informativo y no decide; la lectura sí lo pesa.
2. **28 días evaluables** de 63 con viento (la compuerta de nube del anillo y el mínimo de 5 píxeles por lado se llevan
   el resto). Sacando un día a la vez, p va de 0,016 a 0,059: sólo 1 de los 28 días lo deja sobre 0,05.
3. **El poder a 0,5 K era 0,72** (escrito antes de medir): la prueba estaba en el borde de poder ver una pluma de ese
   tamaño, y la vio en el borde.
4. Los rumbos van casi todos del NE al S (paso 0: 16 días fuera del SE en 2026); casi no hay viento hacia el O.

**Lo que no dice.** Si la pluma es ceniza, gas o agua (las tres bajan la BTD); su altura; nada de la noche; ni que
exista un detector: dice que la señal está en promedio sobre semanas y gira con la pluma.

## 2. Lo que se hizo, en orden

1. Criterio empujado (`a95a853`) antes de contar viento.
2. **Paso 0** (sólo viento): Chillán 2026 con 63 días de viento suficiente y 16 fuera del SE; 2025 con 60 y 21.
   **Pasa** (mínimo 25 y 8). Ninguna hora GFS faltante.
3. **Línea base roja y poder en 2025** (`--poder`), commiteados antes de calcular 2026 (`98d4971`):
   - (a) A_p de Chillán de 4 a 10 km igual al de S34c: 42 de 42 píxeles, diferencia máxima 0,0 K, mismos NaN. La
     primera corrida falló aquí: el bloque del cráter estaba centrado en el píxel más cercano a la coordenada (41, 46)
     y no en el del cráter de S34c (42, 46), y faltaban 2 píxeles. Se corrigió (`s35e_medir.py`, commit aparte) y se
     rehízo el modo de poder; su registro viejo queda en `D:\goes_notas\s35\s35e\poder_v1_bloque_mal.log`.
   - (b) Viento de otro día al azar en 2025: 5,5 % de p ≤ 0,05 en 200 reasignaciones (se espera 5 %).
   - (c) Viento constante hacia el SE: p = 1.
   - Poder (500 remuestreos de días de 2025, pluma sintética a ±15° y 4 a 12 km): 0,32 a 0,25 K; **0,72 a 0,5 K**; 1,00
     a 1,0 K. Decisión previa: el instrumento ve una pluma fuerte, se mide 2026; si 2026 no rechazaba, el rótulo era NO
     DECIDIBLE.
4. **Medida** (`--medir`): tabla de arriba. Rótulo por §7: p26 ≤ 0,05 y p25, pA, pL > 0,10, **SIGUE AL VIENTO**.
5. **Post hoc** (no decide): efectos en K y en desviaciones del nulo, y p sacando un día a la vez.

## 3. Qué haría ahora

1. **Repetirla fuera de muestra con la misma regla, sin cambiar nada**: diciembre de 2026 y enero de 2027 en Chillán,
   Antuco y Longaví (bajar los cubos GOES y el GFS de esos días; menos de 2 GB). En verano no hay nieve que complique y el
   viento puede traer más rumbos del O. Criterio de confirmación escrito antes: el mismo §7 con los días nuevos solos.
2. **Revisar Antuco 2025** como diagnóstico: qué días lo llevan bajo 0,05 y con qué rumbo, para entender cómo se ve el
   sotavento meteorológico en esta cantidad. Post hoc, no decide.
3. Para el paper: es la primera señal de la pluma tenue de Chillán en GOES-19 que no se juzga contra VOLCAT, y su tamaño
   (unos 0,5 K de enfriamiento a sotavento en promedio) es un dato de sensibilidad que la literatura (S35d) no tiene para
   plumas de desgasificación.
