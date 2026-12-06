# S36c (vía V6): qué pluma puede ver un píxel GOES-19 sobre Chillán. Informe, 06-12-2026

Criterio `criterio.md` (`ee8d70f`), enmienda 1 (`643697a`) y enmienda 2 (`72069b0`), todos empujados antes de simular
Chillán. Código en `scripts/`, cifras en `resultados/` (`s36c_respuestas.json` responde las cuatro preguntas;
`s36c_ruido.json`, `s36c_simulacion.json` y `s36c_base_roja_*.json` las sostienen). Caché en `D:\goes_notas\s36\s36c`
(simulación completa en `sim.npz`, 72.200 casos). Nada de VIIRS ni de SSEC.

## 1. Para geólogo

**El fenómeno.** Una pluma tenue cambia lo que ve el satélite por tres vías: tapa parte del calor que sube del suelo,
emite el suyo a la temperatura del aire donde está (más frío), y refleja hacia el satélite un poco del cielo, que en
estas bandas es muy frío (165 a 210 K de brillo). La ceniza andesítica absorbe más a 10 a 11 µm que a 12 µm y por eso
baja C14 − C15; el agua hace lo contrario y la sube; el SO2 sólo absorbe cerca de 8,6 µm (C11). Las tres señales son
proporcionales a cuánto material hay (carga), a cuánto del píxel cubre la pluma (f) y al contraste térmico entre el
suelo y la pluma.

**Lo que dice la simulación** (modelo línea por línea propio de H3 extendido a C13, partículas por Mie, capa con
dispersión, 38 perfiles GFS reales de Chillán, superficie ajustada a lo que GOES-19 midió en los mismos píxeles):

1. **Por cuadro, una pluma que cubre un tercio del píxel no se ve en C14 − C15 ni con 1 g/m2.** Con el píxel entero
   cubierto se ve desde 0,28 a 0,38 g/m2. Promediando 28 días, una pluma de f = 0,3 se ve desde 0,23 a 0,29 g/m2; con
   60 días, desde 0,10 a 0,13 g/m2. El ruido que manda no es el del instrumento sino la variación propia de cada píxel
   de cordillera (0,42 K por cuadro en C14 − C15).
2. **C13 − C15 no gana**: da hasta 1,5 veces más señal pero es 1,3 veces más ruidoso; la razón señal a ruido queda
   igual (0,85 a 1,14).
3. **El verano no sube la señal del píxel despejado típico de la tarde**, porque en primavera esa superficie ya está
   tibia: la corona a sotavento está a 1,8 km de cota media y su C14 despejado a las 14 a 16 h de Chile tiene mediana
   296 K en primavera contra 305 K en verano. Lo que el verano sí cambia es la cola nevada: sobre nieve (piel a 267 K)
   la señal cae unas 20 veces, y en verano esa cola desaparece.
4. **Los 0,5 K de S35e son compatibles con ceniza** (0,6 a 0,85 g/m2 con f = 0,3; 0,3 a 0,5 g/m2 con f = 0,5) y **no
   con SO2, agua ni hielo**: el SO2 no toca C14 − C15 y el agua y el hielo la mueven en sentido contrario.

**Lo que no dice.** No dice cuánta ceniza tiene la pluma de Chillán; dice cuánta haría falta. No simula mezclas: una
pluma con agua y ceniza junta tendría menos señal que la ceniza sola, porque el agua empuja al revés. Todo está a las
15 h de Chile, la hora de más contraste; en la mañana la señal es menor.

## 2. Línea base roja

| Prueba | Resultado | Archivo |
|---|---|---|
| R1 v1: β de Pavolonis 2010 Tabla 2 con canales ABI | **FALLA** (3 de 4 cifras); el paper simula SEVIRI | `s36c_R1_v1_falla.json` |
| R1 v2 (enmienda 1, SEVIRI MSG-2), ceniza σg 1,5 | **FALLA**: 0,491 y 0,634 contra 0,564 y 0,705 | `s36c_base_roja_r1.json` |
| R1 v2, agua 10 µm σg 1,5 | pasa: 1,237 y 0,984 contra 1,21 y 0,981 | idem |
| R1 v2, mutación (agua en lugar de andesita) | falla, como debe | idem |
| R1 v3 (enmienda 2), ceniza σg 2,096 | **PASA**: 0,542 y 0,715 | `s36c_base_roja_r1v3.json` |
| R2: cielo despejado contra `rt.py` de H3 | pasa, 0,000 K (prueba de código; la física de gases la validó C2, PR 71) | `s36c_base_roja_r2.json` |
| R3: capa con dispersión | pasa tras corregir el código (Beer 2e-7, energía 1e-10, β observado a 2 % del teórico) | `s36c_base_roja_r3.json` |

**De dónde sale σg 2,096.** No se eligió porque pasa (decisión de S36 del 06-12): el documento de algoritmo de ceniza
de GOES-R del mismo autor (ATBD ABI Volcanic Ash v3.0, julio de 2012, pp. 50 y 51) usa una lognormal con ancho 0,74
(Wen y Rose 1994, de las mediciones de Hobbs et al. 1991 en Redoubt). La única lectura física es en unidades de
logaritmo: σg = e^0,74 = 2,096. La ecuación 51 del ATBD está escrita con ln σ, y leída al pie de la letra daría σg
equivalente 1,35, que falla (0,469 y 0,606). R1 con el σg 1,5 de Kylling y Piontek queda FALLA, escrito. Por eso todo se
simuló con los dos anchos, y una respuesta vale sólo si se sostiene con los dos (enmienda 2).

R3 v1 falló en la conservación de energía (1e-4 contra 1e-6): la capa inicial de la duplicación usaba la atenuación
exacta y la dispersión a primer orden, lo que no conserva energía en los ángulos rasantes. Se corrigió el código, no la
tolerancia (`b4accab` y el commit anterior de `s36c_rt.py`).

## 3. Ruido medido (`s36c_ruido.json`)

| Par | Primavera, σ por cuadro (K) | Verano, σ por cuadro (K) | Fuente |
|---|---|---|---|
| C14 − C15 | 0,42 | 0,41 | S35e Chillán 2025 (200 píxeles, 62 días); verano, muestra ene-feb 2026 |
| C13 − C15 | 0,54 (razón 1,28) | 0,54 | muestras propias (21 días de 2025, 18 de 2026) |
| C11 − C14 | 0,43 (1,03) | 0,38 | idem |
| TRI | 0,70 (1,66) | 0,64 | idem |

C14 − C15 con días seguidos (S35e): 0,32 K la media de un día, 0,20 con 5 días, 0,17 con 10, 0,13 con 20, 0,10 con 28
y 0,045 con 60. Con días al azar baja más rápido (0,07 con 28): los días seguidos no son independientes. La muestra de
primavera dio σ(C14 − C15) = 0,36 K, a 14 % de S35e, dentro del 30 % del criterio, así que se usó la razón entre pares.

## 4. Las cuatro respuestas

Ceniza de radio efectivo 3 µm. Los rangos son σg 1,5 / σg 2,096. Corona = píxeles de 4 a 12 km a sotavento de S35e.

**(1) Carga mínima detectable** (corona, pluma a 1 km sobre el cráter, `q1_masa_minima`; 2 km da cifras parecidas):

| Caso | Por cuadro (2 σ) | 5 días | 28 días | 60 días |
|---|---|---|---|---|
| Ceniza, C14 − C15, primavera, f = 1 | 0,28 / 0,38 g/m2 | 0,14 / 0,19 | 0,07 / 0,09 | ≤ 0,05 |
| Ceniza, C14 − C15, primavera, f = 0,3 | > 1 / > 1 | 0,52 / 0,66 | 0,23 / 0,29 | 0,10 / 0,13 |
| Ceniza, C14 − C15, verano, f = 0,3 | > 1 / > 1 | 0,48 / 0,62 | 0,22 / 0,27 | 0,10 / 0,12 |
| Ceniza, C11 − C14, primavera, f = 0,3 | 0,62 / 0,96 | 0,27 / 0,41 | 0,13 / 0,20 | 0,06 / 0,09 |
| SO2, C11 − C14, primavera, f = 1 | 0,74 g/m2 (≈ 26 DU) | 0,34 | 0,18 | 0,08 |
| SO2, C11 − C14, primavera, f = 0,3 | > 1 (> 35 DU) | > 1 | 0,59 | 0,25 |
| SO2, C14 − C15 o C13 − C15 | invisible (0,000 K) | | | |
| Agua 10 µm, C14 − C15, primavera, f = 1 | > 1 (y de signo opuesto) | > 1 | 0,61 | 0,25 |

Las dos distribuciones dicen lo mismo en cada fila: ninguna cruza el umbral de 1 g/m2 en sentido distinto.

**(2) ¿C13 − C15 da más señal que C14 − C15? IGUAL** (las dos distribuciones). Mediana de la razón señal a ruido 0,85
/ 1,14; de la señal sola 1,09 / 1,46; mismo signo en 100 % de la rejilla. Mecanismo: C13 absorbe más que C15 y se
enfría más, pero su ruido es 28 % mayor. Sobre nieve (poco contraste) C13 − C15 cambia de signo: ahí manda la
reflexión del cielo frío, y C15, que dispersa más (ω 0,65 contra 0,43), se enfría más que C13.

**(3) ¿El verano sube la señal? NO SUBE** (las dos distribuciones): mediana verano/primavera 1,04 en señal y 1,07 en
señal a ruido (C14 − C15); 0,99 en C13 − C15. Por qué: en primavera el píxel despejado de la tarde ya está tibio
(piel ajustada 298 a 299 K) y la pluma a 259 a 264 K; en verano, 309 a 313 K contra 265 a 272 K. El contraste casi no
cambia, porque el aire de la pluma también se calienta. **Post hoc, no decide**: sobre la cumbre con el p10 de
primavera (piel 267 K, nieve), 1 g/m2 con el píxel entero da −0,12 / −0,14 K, unas 20 veces menos; en verano el p10 de
la cumbre es 306 K. Para S36a esto quiere decir que el verano no agranda la señal de un día despejado de tarde, pero
sí debería quitar los cuadros nevados que no aportan nada. Cuántos son en primavera no se midió aquí.

**(4) ¿0,5 K a sotavento es compatible con una pluma diaria de 1 a 2 km? COMPATIBLE con ceniza** (las dos
distribuciones). Carga que da −0,5 K en C14 − C15, corona de primavera:

| f | 1 km sobre el cráter | 2 km |
|---|---|---|
| 0,2 | > 1 / > 1 | 0,95 / > 1 |
| 0,3 | 0,63 / 0,85 g/m2 | 0,57 / 0,75 |
| 0,5 | 0,34 / 0,48 | 0,31 / 0,42 |
| 1 | 0,17 / 0,22 | 0,15 / 0,21 |

SO2: INCOMPATIBLE (no toca C14 − C15). Agua y hielo: INCOMPATIBLES (suben C14 − C15: +0,30 y +0,04 K con 1 g/m2 y el
píxel entero). Es decir, si la señal de S35e es pluma, es la parte de ceniza la que la produce, con una carga promedio
del orden de décimas de g/m2 sobre buena parte de los píxeles de la cuña. Tres cosas suben esa exigencia: la
simulación es a las 15 h, la hora de más contraste (S35e promedia de 10 a 18 h); el agua de la pluma resta; y según
S36b la cifra por cuartos de S35e pesa sobre todo los anillos lejanos, donde la pluma ya está más diluida.

## 5. Contraste con Kylling 2015 y Piontek 2021

- **Piontek 2021** convierte τ(10,8 µm) = 0,04 en 0,2 g/m2 con 0,2 m2/g (media de su conjunto, índice de
  Eyjafjallajökull, esferoides). Nuestro coeficiente a 10,8 µm (SEVIRI) con andesita de Pollack y radio efectivo 3 µm es
  0,30 m2/g con σg 1,5 y 0,24 con σg 2,096 (`kext_10.8um_m2_por_g`): 0,2 g/m2 da τ 0,06 / 0,05. El orden calza; somos
  20 a 50 % más absorbentes por gramo, coherente con la diferencia de índice y forma.
- **Kylling 2015** pierde, aun sin ruido, los píxeles con menos de 0,5 g/m2 o bajo 4 km (p. 1944). Con ruido medido y
  el píxel entero cubierto, nuestro límite por cuadro es 0,28 a 0,38 g/m2 con la pluma a 4,2 a 5,2 km s.n.m.: mismo
  orden. Con el llenado parcial que mide el programa (f de 0,18 a 0,43 en S20b), el límite por cuadro sube por sobre
  1 g/m2. Esto confirma, con números propios, por qué trece detectores por cuadro no vieron la pluma: la física no lo
  permite con f ~ 0,3 salvo con más de 1 g/m2.

## 6. Sensibilidad (`sensibilidad`, corona, f = 0,3, 1 km, C14 − C15, señal con 1 g/m2)

- Radio efectivo: 1 µm −1,03 / −0,95 K; 2 µm −1,12 / −0,79; 3 µm −0,71 / −0,56; 5 µm −0,19 / −0,27. La ceniza gruesa
  casi no da señal: si la ceniza proximal de Chillán es mayor de 5 µm, la BTD no la ve.
- Temperatura de piel p10 / p90 observados: −0,59 a −0,85 K (σg 1,5). Emisividad ±0,02: menos de 0,1 %.
- Densidad 2,6 g/cm3 (la del ATBD) en vez de 2,3: las cargas mínimas suben 13 %.

## 7. Supuestos y límites (declarados)

Esferas de andesita de Pollack 1973 (no la composición de Chillán); capas de una sola especie, sin mezclas; una sola
hora (18 UTC); la capa de partículas va en la presión de su centro, sin gas propio, y no cambia la radiación que baja
al suelo; la cumbre se simuló a 3,2 km como fija el criterio, aunque la cota media de sus píxeles es 2,5 km; la
etiqueta "nieve" de primavera sólo fija la emisividad (0,99), porque la temperatura sale de lo observado y en la
corona de la tarde es de suelo tibio; perfiles GFS 2026 con ruido de 2025; el σ de N días de los otros pares se escaló
desde C14 − C15. El SO2 se calculó con la sección eficaz a la presión y temperatura del primer perfil de cada estación
y altura.

## 8. Qué haría ahora

1. **S36a (verano)**: no esperar más señal por cuadro despejado de tarde; sí menos cuadros perdidos por nieve.
2. **C11 − C14 para ceniza** resultó el par más sensible del modelo (post hoc, el criterio no lo preguntaba): con f =
   0,3 se ve por cuadro desde 0,62 a 0,96 g/m2, contra más de 1 en C14 − C15. Pero el SO2 empuja ese par al revés y una
   pluma de gas y ceniza los cancela. Merece una prueba propia, con criterio escrito antes.
3. Los detectores por cuadro con f ~ 0,3 no tienen base física bajo 1 g/m2; lo que sí la tiene es el promedio de
   semanas (20 a 60 días llegan a 0,1 a 0,3 g/m2), que es lo que hizo S35e.
