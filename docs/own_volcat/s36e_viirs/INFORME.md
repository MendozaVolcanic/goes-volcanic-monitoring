# S36e: ¿ve VIIRS la pluma diaria de Chillán? Informe, 07-12-2026

Criterio `criterio.md` (`af31951`), empujado antes de bajar un solo dato térmico; enmienda 1 (`e703f49`), empujada
después de la línea base y antes de calcular cualquier cantidad de la pluma. Código en `scripts/`, cifras en
`resultados/`, figuras en `figuras/`. Datos en `D:\goes_notas\s36\s36e\` (190 MB: recortes grillados y cubos).

**Rótulo según el criterio: SIN PODER (diseño). 2026 no se midió.** La regla §6 pedía que una pluma sintética de 1,0 K
se detectara con poder ≥ 0,8 antes de mirar 2026; dio 0,59 (y 0,18 con 0,5 K). Por la regla escrita, la prueba de
rotación con el viento no se corre en 2026 sin una enmienda.

**Lo que sí quedó establecido:**
1. **VIIRS es factible y la georreferencia es buena.** Bandas M15 y M16 de 750 m, unas 2 pasadas de tarde útiles por
   día, lectura parcial de 11 MB por pasada, y la línea base roja en verde: el cráter caliente cae a 0,7 km de su
   coordenada, Landsat calza a 0,3 km y la paralaje se corrige en la dirección correcta.
2. **En los dos días con verdad fina, VIIRS muestra una zona fría en M15 − M16 al S y SE del cráter** (de −0,2 a −0,4 K
   en promedio de sector, con celdas de −1 a −1,5 K) que no aparece en Antuco en las mismas pasadas, y que en 2025 no
   es costumbre del lugar. Es una lectura post hoc de 4 pasadas en 2 días: una pista, no una prueba.

## 1. Para geólogo

**El fenómeno.** Desde julio de 2026 Chillán emite casi todos los días una pluma tenue de gas, agua y algo de ceniza,
de 1,5 a 2 km de ancho, que sube 1 a 2 km sobre el cráter. La ceniza absorbe más en 11 µm que en 12 µm, así que donde
pasa la pluma la diferencia entre esas dos bandas baja. En GOES-19 el píxel mide 2 km o más y la pluma llena a lo más
un tercio de uno: la señal se diluye bajo el ruido propio de cada píxel de cordillera (S36c). VIIRS mira la misma
ventana partida (M15 a 10,76 µm y M16 a 12,01 µm) con píxeles de 750 m en el nadir, de modo que la franja de la pluma
llena dos píxeles enteros de ancho. La pregunta era si ese cambio de tamaño basta para verla.

**La prueba.** La misma de S35e, para poder leer las dos juntas: cada tarde con VIIRS se compara el cuarto a sotavento
del viento GFS (650 a 550 hPa) con el de barlovento, cada celda de 0,75 km contra su propia costumbre de 2025, y la
comparación justa es contra el mismo día **con el viento de otro día**. Lo que no gira con el viento (nieve, depósito,
ruido fijo de cada celda) queda igual en lo observado y en el nulo.

**Por qué no alcanzó.** El problema dejó de ser el tamaño del píxel. Ahora son dos cosas:

- **Pocas miradas por día.** VIIRS pasa unas 2 veces por tarde con el cráter a menos de 50° de ángulo de vista; GOES
  mira 49 veces. La diferencia sotavento menos barlovento de un día con VIIRS varía 0,38 K de un día a otro en 2025,
  sin pluma, y eso es lo que la pluma tiene que superar.
- **La dilución del cuarto.** Una pluma de 2 a 4 km de ancho ocupa sólo el 11 % de un cuarto de ±45° entre 3 y 20 km.
  Con 0,5 K en la pluma, el cuarto baja 0,057 K, casi lo mismo que en GOES (0,048 K): el píxel fino no sirve de nada si
  después se promedia sobre un cuarto entero. Y no se puede achicar el cuarto sin saber mejor hacia dónde va la pluma:
  el GFS se equivoca en el rumbo (el 25-10 decía SE y la pluma fue al SO, S20b).

**Lo que se vio igual.** En las cuatro pasadas de los dos días con verdad fina (25-10 y 08-11, fuera de la prueba por
la decisión del 03-12) hay una mancha fría en la diferencia M15 − M16 al S y SE del cráter, de 5 a 25 km, donde las
celdas bajan 1 a 1,5 K bajo su costumbre (figura `s36e_verdad_fina_mapas.png`). Tres controles post hoc dicen que no es
el lugar: en 2025 ese sector es de los dos más fríos sólo en el 22 % de las pasadas (el azar da 17 %); Antuco, en las
mismas pasadas, no muestra nada; y a lo largo del viento GFS, en una franja de 3 km de ancho, Chillán queda la más fría
de 12 rotaciones en dos pasadas y segunda en otra. La pasada que no sigue al GFS es la del 25-10 a las 18:36, justo el
día en que Landsat, ECOSTRESS y el VAAC vieron la pluma ir al SO y no al SE. Eso es lo que se espera de una pluma real
mal apuntada por el modelo.

**Lo que no dice.** Si la mancha es ceniza, gas o agua (las tres bajan la diferencia; S36c mostró que con este tamaño
sólo la ceniza la explica en GOES, aquí no se calculó); si la ve todos los días (sólo se miraron dos, elegidos por
tener pluma); nada de la noche (no hay viento GFS bajado de noche).

## 2. Factibilidad (criterio §1)

| | Cifra | De dónde |
|---|---|---|
| Bandas | M15 10.763 nm, M16 12.013 nm (I5 11.450 nm es una sola banda: no sirve para la diferencia) | ATBD SDR de JPSS rev. E, tabla 2 |
| NEdT exigido | 0,070 K (M15) y 0,072 K (M16) a 300 K | misma ATBD, tabla 4 |
| Pasadas de día sobre el cráter | 1,40 a 1,47 por día por satélite; SNPP sólo hasta el 01-11-2026 | CMR, `s36e_factibilidad.json` |
| Hora | 17:30 a 19:48 UTC (14:30 a 16:50 hora de Chile) | ídem |
| Con el cráter a ≤ 50° | 54 % de las pasadas: unas 2,2 por día con tres satélites, 1,5 con dos | geolocalización de 2 semanas |
| Píxel a ≤ 50° | 0,75 a 1,38 km (barrido) y 0,75 a 1,10 km (paso) | ídem |
| Lectura por pasada | 11,4 MB en vez de 240 MB (lectura por rango de los barridos que cubren los volcanes) | índice de trozos del archivo |
| Fuente | L1B de NASA en LAADS para 2025 y 2026 (el S3 de NOAA sólo guarda desde el 04-09-2026) | CMR y S3 de NOAA |

Lo bajado (`D:\goes_notas\s36\s36e\bajar.log`): 620 pasadas listadas (516 de día, 104 de noche); 318 de día con el
cráter a ≤ 55° quedaron grilladas. La bajada se detuvo dos veces porque D: bajó del piso de 6,5 GB por escrituras de
otro proyecto, y se retomó sola cuando volvió a haber espacio. Nada se escribió en C:.

## 3. Línea base roja (criterio §9 y enmienda 1)

| Prueba | Resultado | Pasa |
|---|---|---|
| (a) cráter caliente en M13 de noche (24-10 a 24-11) | 54 noches; mediana 0,71 km del cráter; corrimiento medio 0,19 km | sí |
| (b) Landsat del mismo día (HLS B10) | 17-10: r 0,76, 0,30 km; 25-10: r 0,93, 0,30 km; 02-11: r 0,25 (probablemente nubes distintas a 4 h de Landsat; no decide) | sí (2 de 3) |
| (e) acimut del sensor, como se escribió | falla: las pasadas de (b) estaban en el nadir (0 a 1°), donde el acimut no está definido | no |
| (e2) acimut contra la dirección en que baja el ángulo de vista, 20 a 50° (enmienda 1) | 185 pasadas, mediana 3,7°, máximo 18° | sí |
| (c) nulo calibrado en 2025 (200 vientos al azar) | 2,5 % de p ≤ 0,05 | sí |

Dos lecturas de la línea base que no cambian el veredicto: en las 42 noches en que el píxel más caliente está a menos de
1,5 km, cae 0,35 km al O y 0,39 km al S de la coordenada del cráter (mediana 0,27 y 0,35 km), menos de medio píxel; las
otras 12 noches el máximo está a 3 a 6 km con excesos chicos (3,6 a 9,8 K), que son bordes de nube y no el cráter. Y
Landsat pide correr VIIRS 0,3 km al O las dos veces que calza, también bajo medio píxel.

## 4. Paso 0 y poder

**Paso 0: PASA.** Días con pasada útil y viento ≥ 3 m/s: Chillán 2026, 33 (10 fuera del SE); Chillán 2025, 51 (16);
Antuco 2026, 30; Longaví 2026, 28. Las pasadas útiles son 2,1 por día en promedio.

**Poder** (pluma sintética en 2025, ±15° del viento, 3 a 12 km; 500 remuestreos de 53 días, 2.000 permutaciones):

| δ en la pluma | Cuánto corre T | Poder |
|---|---|---|
| 0,25 K | −0,028 K | 0,10 |
| 0,5 K | −0,057 K | **0,18** |
| 1,0 K | −0,114 K | **0,59** (se exigía ≥ 0,8) |

Para comparar: S35e con GOES tuvo 0,72 a 0,5 K. VIIRS corre T casi lo mismo por kelvin de pluma; lo que cambia es el
ruido de un día, que con dos miradas no se promedia. Además, el remuestreo usa 53 días de 2025 y 2026 tiene 33: el poder
real en 2026 sería aún menor.

**Ruido por celda** (`s36e_ruido.json`, figura `s36e_costumbre_ruido.png`): la desviación de A′ en una celda de un pase
a otro en 2025 es 0,74 K en la mediana de la corona de Chillán (0,93 K el percentil 90), contra 0,42 K por cuadro del
píxel de GOES (S36c). Una celda de VIIRS por pasada es más ruidosa que un píxel de GOES por cuadro: mezcla tres
satélites, ángulos de vista de 0 a 50° y el vecino más cercano de un píxel que cambia de tamaño. Lo que VIIRS gana es
que la pluma llena la celda; lo que pierde es el promedio.

## 5. Verdad fina (criterio §7, informativo) y controles post hoc

| Pasada | Ángulo de vista | Viento GFS hacia | Sector 180-225° (K) | Rango de 12 | Lo más frío |
|---|---|---|---|---|---|
| 25-10 N21 18:36 | 1° | 149° | −0,44 | **1** | SSO y S (−0,44 y −0,41) |
| 25-10 SNPP 19:12 | 36° | 149° | −0,23 | **2** | S (−0,36) |
| 08-11 N20 18:30 | 21° | 147° | −0,17 | **2** | SE (−0,22) |
| 08-11 N21 19:12 | 50° (no usable, borde) | 146° | −0,17 | 2 | SE (−0,25) |

Expectativa escrita (§7): el 25-10, cerca de las 17:35 de ECOSTRESS, el sector SSO entre los dos más fríos (**se
cumplió**, rango 1); el 08-11, no (**no se cumplió**, rango 2). El 08-11 ECOSTRESS miró la huella ancha de VOLCAT a las
19:28 y no vio BTD negativa, pero VIIRS ve el frío más cerca del cráter y hacia el SE.

Controles post hoc (`scripts/s36e_posthoc.py`, `resultados/s36e_posthoc.json`; escritos después de ver lo anterior):

- **Costumbre del lugar**: en las 109 pasadas usables de 2025 el sector 180-225° de Chillán queda entre los dos más
  fríos el 22 % de las veces (rango mediano 6); en 2026 lo hizo 4 de 4.
- **Antuco en las mismas pasadas**: rango 7, 7, 4 y 4 en ese sector. Lo frío es de Chillán, no de la región.
- **Franja de 3 km a lo largo del viento GFS (3 a 15 km)**: Chillán, rango 1, 2 y 1 de 12 en tres pasadas; 11 en la
  del 25-10 18:36 (la pluma iba al SO, no al SE). Antuco: 6, 8, 2 y 11.

## 6. Qué significa y qué propongo

1. **VIIRS no resuelve el problema por sí solo, pero cambia dónde está.** El límite de GOES era el píxel; el de VIIRS
   es saber hacia dónde va la pluma en cada pasada y tener pocas miradas. Una estadística que aproveche el píxel fino
   tiene que mirar una franja angosta, y eso sólo sirve si el rumbo está bien.
2. **La pista de la verdad fina es coherente con una pluma real**: fría donde la pluma va, ausente en Antuco y en la
   costumbre de 2025. Pero son dos días elegidos por tener pluma, y post hoc.
3. **Enmienda 2 posible, para decidir antes de mirar el resto de 2026** (los otros 31 días siguen sin abrir): cambiar
   el cuarto de ±45° por una franja de 3 km a lo largo del viento, con la pluma sintética del poder corrida por un error
   de rumbo realista (por ejemplo ±30°, la escala de S36b) y el remuestreo con los 33 días de 2026, no los 53 de 2025.
   Si con eso el poder a 1,0 K no llega a 0,8, la vía VIIRS de rotación con el viento queda cerrada para esta ventana, y
   lo que queda es sumar días (julio a septiembre de 2026, con su costumbre de 2025) o un rumbo que no sea del GFS.
   **Recomiendo** escribir esa enmienda y calcular el poder una sola vez; es barato (los datos ya están en D:) y no toca
   los días ciegos de S36a.

## 7. Archivos

- Criterio y enmienda: `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\wonderful-varahamihira-b4e6f1\docs\own_volcat\s36e_viirs\criterio.md`,
  `...\s36e_viirs\enmienda_1.md`
- Figuras:
  - `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\wonderful-varahamihira-b4e6f1\docs\own_volcat\s36e_viirs\figuras\s36e_verdad_fina_mapas.png`
    (A′ de las cuatro pasadas; flecha verde = viento GFS; líneas a 180° y 225°)
  - `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\wonderful-varahamihira-b4e6f1\docs\own_volcat\s36e_viirs\figuras\s36e_lineabase.png`
    (correlación con Landsat contra el corrimiento, y el píxel más caliente de cada noche)
  - `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\wonderful-varahamihira-b4e6f1\docs\own_volcat\s36e_viirs\figuras\s36e_costumbre_ruido.png`
    (costumbre de 2025 y ruido por celda)
- Cifras: `resultados/s36e_factibilidad.json`, `s36e_lineabase.json`, `s36e_paso0.json`, `s36e_poder.json`,
  `s36e_fino.json`, `s36e_ruido.json`, `s36e_posthoc.json` (misma carpeta `docs\own_volcat\s36e_viirs\`).
- Datos: `D:\goes_notas\s36\s36e\crop\` (una grilla por pasada, enteros de 16 bits), `cubo_<volcán>.npz`, registros
  `bajar.log` y `factibilidad.log`.
- VRP Chile: la respuesta sobre cómo bajar VIIRS no llegó a esta sesión; se leyó su `pipeline/fetch.py` y
  `experiments/_s159/cese_snpp/INFORME.md` en el remoto con `gh api`. La diferencia con VRP es la lectura por rango.
- Nada de SSEC ni VOLCAT entró al repo; no se tocó el dashboard, `src/`, `D:\vrp-trabajo`, la carpeta principal ni
  los cubos GOES desde el 25-11.
