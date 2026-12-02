# S34a (vía 3b de S33): ¿un umbral de año tranquilo alcanza los cuadros con verdad fina? Informe, 02-12-2026

Criterio `criterio_2026-12-02.md`, commit `ec2094e`, empujado antes de calcular. Script `scripts/s34a_medir.py`,
resultado `resultados/s34a_resultado.json`, registro `D:\goes_notas\s34\s34a_medir.log`. Nada se bajó: todo sale de los
cubos de S22b, S23a y S25a en D:.

**Zona del cráter: INÚTIL, 2026 COMO 2025, NO SE DISTINGUE DE 2026.** El percentil que alcanza los cuatro cuadros es
17,5, y con él la zona enciende de mañana 16 de los 43 días evaluables de 2025 (37 %). Los cuatro cuadros con pluma
quedan en el medio de los días de 2026 en que VOLCAT no dibujó nada (rango 0,24 a 0,49), y sin el corrimiento de 0,2 K
de 2026 no se alcanza ninguno. **Anillo en el píxel de la pluma: SIN DATO, los dos días.** El anillo borra justo ese
píxel: el 25-10 por estar en el borde de una "nube dinámica" de la máscara ACMF, el 08-11 porque la bocanada lo enfría
y se queda sin controles de su misma BT11. Post hoc, el píxel crudo del 25-10 queda en el percentil 1 a 2 de 2025.

## 1. El fenómeno, antes de los números

Las dos mañanas con pasada fina (25-10 y 08-11-2026, 11:20 a 11:50 Chile, UTC−3) muestran una pluma o una bocanada que
llena 18 a 43 % de un píxel GOES al lado del cráter, en (43, 44) y (44, 46), a 6,4 y 7,5 km del centro del cráter. Esos
píxeles no son de la zona S25a (11 píxeles a menos de 4 km y el bloque de 3 × 3), son del anillo. Así que lo que la
zona marque esos días no viene del píxel de la pluma sino de la cumbre de al lado.

Lo que la zona marca esos días (−0,46 a −0,61 K) es más bajo que lo habitual en 2025 a esa hora: queda en el percentil
15 a 26 de 2025. Pero en 2026 la cumbre entera está corrida 0,2 K hacia abajo (hallazgo 901), y entre los días de 2026
sin VOLCAT esos mismos valores quedan en el percentil 24 a 49: son una mañana común de 2026. La zona no ve la pluma de
la verdad fina; ve el nivel de la temporada.

## 2. Parte A: la zona con otro percentil

Línea base roja: con q = 4,75 el código reproduce S y U de la zona en los cuatro cuadros de la tabla de S26a, y con q = 5
el ensayo en seco de S25a (0,0320); los dos pasaron antes de leer nada nuevo.

| q | Cuadros alcanzados (25-10 14:20, 14:30; 08-11 14:40, 14:50) | C1: días de 2025 encendidos de mañana | C2: días de 2026 sin VOLCAT encendidos de mañana |
|---|---|---|---|
| 4,75 | 0 de 4 | 5 de 43 (0,12) | 3 de 6 (0,50) |
| 7,5 | 0 de 4 | 5 de 43 (0,12) | 3 de 6 |
| 10 | 1 de 4 (sólo 25-10 14:20) | 6 de 43 (0,14) | 3 de 6 |
| 15 | 1 de 4 | 15 de 43 (0,35) | 3 de 6 |
| **17,5 = q\*** | **4 de 4** | **16 de 43 (0,37)** | **3 de 6 (0,50)** |
| 25 | 4 de 4 | 21 de 43 (0,49) | 4 de 6 |
| 50 | 4 de 4 | 32 de 43 (0,74) | 5 de 6 |

Franja de mañana 13:00 a 16:40 UTC; un día cuenta si tiene al menos 6 cuadros evaluados en ella. De los 16 días de 2026
sin VOLCAT, sólo 6 tienen la mañana evaluable.

- **Rótulo de costo: INÚTIL** (C1 0,37 > 0,30). Para alcanzar dos mañanas con pluma, la zona tiene que encenderse en más
  de un tercio de las mañanas del año tranquilo.
- **Rótulo 2026: 2026 COMO 2025** (C2 0,50 no llega a 2 × 0,37). Ojo: a q = 4,75 la relación ya es 0,50 contra 0,12;
  los días de 2026 sin VOLCAT están encendidos desde el umbral original (901), y a q\* el año tranquilo los alcanza.
- **Especificidad: NO SE DISTINGUE DE 2026.** Rango de los cuatro cuadros entre los días de 2026 sin VOLCAT a ±60 min:
  0,35; 0,49; 0,24; 0,24 (mediana 0,30 > 0,25). Entre 2025: 0,15; 0,26; 0,15; 0,17.
- **Sin el corrimiento** (S de 2026 más 0,20 K, informativo): a q\* no se alcanza ninguno de los cuatro cuadros; C2
  sigue en 3 de 6. Lo que separa los cuatro cuadros del año tranquilo es justo el corrimiento de toda la temporada.
- **Poder** (franja de mañana, 200 pares de 2025, firma en 2 píxeles de la zona): a q = 4,75, 0,055 para 0,33 K y 0,49
  para 0,97 K; a q\* = 17,5, 0,215 y 0,855. El control positivo pasa: el poder sube con el percentil. La firma de
  0,97 K se midió con suelo caliente (904); de mañana sobre nieve una capa igual da menos.

**Expectativa escrita antes** (§5 del criterio): percentil de 20 a 30, INÚTIL, ENCIENDE 2026. Salió percentil 17,5,
INÚTIL y 2026 COMO 2025: no encendió 2026 por encima de 2025 a q\* porque a ese percentil 2025 también se enciende
mucho, y con 6 días de 2026 evaluables la comparación es gruesa.

## 3. Parte B: el anillo en el píxel de la pluma

Línea base roja: S y U del anillo a 4,75 el 08-11 a 14:40 y 14:50 reproducen la tabla de S26a (−0,458 y −0,391 contra
−0,536 y −0,534).

**Rótulo, los dos días: SIN DATO.** En los cuatro cuadros con verdad, la anomalía del anillo en el píxel de la pluma es
NaN, aunque la compuerta del anillo pasa en los cuatro. La regla del criterio (§3) dice SIN DATO, y no hay costo ni
especificidad que calcular. El 25-10 el anillo entero queda sin evaluar (S nulo).

**Por qué (POST HOC, `scripts/s34a_posthoc_anillo.py`, `resultados/s34a_posthoc_anillo.json`; no cambia el rótulo).**
El anillo tiene dos protecciones, y cada día una de ellas borra justo el píxel de la pluma:

| Cuadro | Píxel | Qué lo borra | M1 crudo | Rango en 2025 (mismo píxel, ±60 min) | Rango en 2026 sin VOLCAT |
|---|---|---|---|---|---|
| 25-10 14:20 | (43, 44) | borde de nube dinámica (1 vecino con nube dinámica en la ACMF) | −1,17 K | 0,021 (de 584) | 0,079 (de 164) |
| 25-10 14:30 | (43, 44) | borde de nube dinámica (2 vecinos) | −1,40 K | 0,012 (de 581) | 0,025 (de 163) |
| 08-11 14:40 | (44, 46) | sin pares: BT11 283,8 K, 18 controles a ±0,5 K (mínimo 20) | no existe | | |
| 08-11 14:50 | (44, 46) | sin pares: BT11 282,1 K, 13 controles a ±0,5 K | no existe | | |

- **25-10**: el M1 crudo del píxel de la pluma es de los más bajos de su historia, en 2025 y también entre las mañanas de
  2026 sin VOLCAT. A diferencia de la zona, ese píxel sí se aparta de la temporada. Pero uno o dos vecinos salen como
  "nube dinámica" en la máscara de nubes de NOAA (ACMF) y el anillo borra el borde de toda nube. Qué es esa "nube" no lo
  sé: puede ser la pluma misma (la franja que Landsat ve cruzar la nieve), y entonces la máscara esconde la pluma.
- **08-11**: la bocanada enfría el píxel unos 7 K (S20b, M2), a 282 a 284 K, por debajo del percentil 5 de la BT11 de
  los controles de su cota. M1 empareja cada píxel con controles de su misma BT11 (±0,5 K) y no encuentra 20: el
  píxel queda sin valor. Una nube o pluma que enfría el píxel lo saca de la comparación.

Los rangos de la tabla son sin compuerta ni máscara (todo cuadro de 2025 con M1 crudo), así que no son el umbral de una
regla: dicen que el píxel crudo está en la cola, no cuánto costaría una regla que lo use.

## 4. Lectura

1. **El 0 de 4 de 952 no se arregla bajando el umbral de la zona.** La zona alcanza los cuatro cuadros recién al
   percentil 17,5, encendiendo 37 % de las mañanas de 2025, y lo que la acerca a esos cuadros es el corrimiento de toda
   la temporada 2026, no la pluma: entre las mañanas de 2026 sin VOLCAT los cuatro cuadros son comunes. Era lo esperable:
   la pluma no está sobre la zona sino en el píxel de al lado.
2. **El anillo no ve la pluma de la verdad fina porque la borra antes de mirarla.** Las dos protecciones que se pusieron
   contra falsas alarmas (borde de nube y pareo por BT11) eliminan el píxel de la pluma las dos mañanas. Esto es una
   respuesta a la pregunta 2 del instrumento para el anillo, que ninguna prueba anterior hizo: en las únicas dos mañanas
   con verdad independiente, el instrumento estaba ciego justo ahí.
3. **El píxel crudo del 25-10 sí es raro** (percentil 1 a 2 en 2025, 2,5 a 8 en 2026 sin VOLCAT). Es un solo día y un
   solo píxel, mirado sabiendo dónde estaba la pluma: no es un detector. Abre una vía barata: una regla por píxel sin la
   máscara de borde y con un pareo que no dependa de la BT11 (o con la BT11 del cuadro anterior), escrita antes, con su
   costo por día en 2025 y en 2026 sin VOLCAT, y juzgada contra la planilla del OVDAS.

## 5. Las dos preguntas del instrumento

1. *Si la medida estuviera rota, ¿fallaría?* Sí: la línea base roja reproduce S y U de la tabla de S26a (zona y anillo)
   y el ensayo en seco de S25a al último decimal, y el control positivo pasa (el poder de 0,97 K sube de 0,49 a 0,855
   de q = 4,75 a q\*).
2. *Si el instrumento estuviera muerto, ¿se vería distinto?* Para la zona, el control de especificidad dice que se ve
   igual: los cuadros con pluma son mañanas comunes de 2026. Para el anillo, el instrumento estaba literalmente sin dato
   en el píxel de la pluma (§3).

## 6. Lo que no dice

Nada de la tarde ni de la noche; nada de otros días con pluma (son dos mañanas despejadas); no dice que la "nube
dinámica" del 25-10 sea la pluma (no se miró la imagen fina contra la máscara); los rangos post hoc del píxel crudo no
tienen umbral ni costo escritos antes.
