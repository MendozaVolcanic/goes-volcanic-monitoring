# S36e: ¿ve VIIRS la pluma diaria de Chillán? Factibilidad, criterio y decisión previa, 06-12-2026

Pedido de Nicolás del 06-12-2026 (probar VIIRS), que levanta **sólo para esta investigación** la regla del 13-09-2026
"nada de VIIRS en Goes": todo vive en `docs/own_volcat/s36e_viirs/`, nada entra al dashboard ni a `src/`. Escrito,
commiteado y empujado **antes de bajar un solo recorte para medir**: lo único leído hasta aquí es la lista de gránulos
de CMR y la geolocalización de dos semanas de muestra (§1), sin ninguna banda térmica.

## 0. Por qué VIIRS, en términos del fenómeno

La pluma de Chillán (gas, agua y algo de ceniza, 1 a 2 km sobre un cráter de 3,2 km, casi todos los días desde julio)
es una franja de 1,5 a 2 km de ancho (Landsat 25-10, S20b) que se aleja del cráter con el viento. En GOES-19 el píxel
mide 2 km y en Chillán, por la curvatura, más: la franja cubre a lo más un tercio de un píxel (S20b: 18 a 43 %). S36c
(PR 164) calculó lo que eso implica: con un tercio del píxel cubierto, ni 1 g/m2 de ceniza se ve en un cuadro, porque
el ruido propio de cada píxel de cordillera (0,42 K en la diferencia 11 menos 12 µm) es más grande que la señal
diluida. Ese ruido no baja promediando cuadros del mismo píxel, porque es suyo: es la mezcla fija de nieve, roca y
bosque dentro de él.

VIIRS cambia la fracción cubierta, no el fenómeno. Su banda M15 (10,76 µm) y M16 (12,01 µm) forman la misma ventana
partida que GOES usa (11,2 y 12,3 µm), con píxeles de 750 m en el nadir. Una franja de 1,5 a 2 km llena dos píxeles
enteros de ancho en vez de un tercio de uno. Si la señal por píxel es la que Landsat midió a 100 m el 25-10 (S20d:
la pluma da −2 a −3 K en 10,9 menos 12,0 µm contra −0,4 K de la nieve de al lado), un píxel de VIIRS lleno de pluma
debería bajar del orden de 1 K, que es lo que GOES no alcanza a ver diluido.

Lo que VIIRS pierde: viene de dos a cinco veces por la tarde (no cada 10 min), el píxel crece hacia el borde de la
pasada, y no pasa a la hora de las dos mañanas con verdad fina (14:34 y 14:53 UTC).

## 1. Factibilidad (sin medir la pluma)

### 1.1 Bandas: qué sirve y qué no

| Banda | Centro | Píxel nadir / borde | Para qué sirve aquí |
|---|---|---|---|
| M15 | 10.763 nm | 0,75 / 1,6 km | ventana partida, numerador |
| M16 | 12.013 nm | 0,75 / 1,6 km | ventana partida, denominador |
| I5 | 11.450 nm (ancho 1.900 nm) | 0,375 / 0,8 km | temperatura y textura; **no** sirve para la diferencia (una sola banda que abarca 10,5 a 12,4 µm) |
| M13 | 4.050 nm | 0,75 / 1,6 km | sólo para la línea base roja (a): el cráter caliente de noche |
| M05, M10 | 672 y 1.610 nm | 0,75 km | sólo la compuerta de nubes del anillo lejano (nube brillante que no es nieve) |

Fuentes: centros, de la tabla 2 (p. 6) del *JPSS ATBD VIIRS Radiometric Calibration* (SDR), rev. E, 22-07-2022,
`https://www.star.nesdis.noaa.gov/jpss/documents/ATBD/D0001-M01-S01-003_JPSS_ATBD_VIIRS-SDR_E.pdf`; ancho de I5 y
tamaños de píxel en nadir y borde de barrido, de la tabla "VIIRS Specifications" de
`https://www.star.nesdis.noaa.gov/jpss/VIIRS.php` (valores de especificación al lanzamiento). NEdT exigido: 0,070 K en
M15 y 0,072 K en M16 a 300 K (misma ATBD, tabla 4, p. 8), seis veces menos que el ruido de píxel de GOES de S36c, así
que el límite no es el detector sino la escena. La temperatura de brillo se toma de la tabla de consulta que trae cada
archivo L1B (`M15_brightness_temperature_lut`), sin constantes de Planck propias.

### 1.2 Pasadas sobre Chillán

Contado en CMR (gránulos de 6 min que contienen el cráter; `scripts/s36e_factibilidad.py`, salida
`resultados/s36e_factibilidad.json`):

| Plataforma | 2025 (21-09 a 21-11), pasadas de día por día | 2026 (21-09 a 24-11) | Hora UTC de las de día |
|---|---|---|---|
| SNPP | 1,40 | 0,97 (sólo hasta el 01-11) | 17:42 a 19:48 |
| NOAA-20 | 1,42 | 1,43 | 17:36 a 19:42 |
| NOAA-21 | 1,47 | 1,45 | 17:30 a 19:30 |

De noche hay otras tantas (04:30 a 07:00 UTC). Las de día caen entre las 14:30 y las 16:50 hora de Chile, en la
franja de 12 a 21 UTC que cubre el GFS ya bajado.

**Ángulo de vista y tamaño del píxel**, leídos de la geolocalización de una semana de cada año (01 al 07-10, 61
pasadas de día, 59 con el cráter dentro; separación entre centros de píxel en el cráter, a lo largo del barrido y del
paso):

| Ángulo cenital del sensor en el cráter | Pasadas | Barrido (km) | Paso (km) |
|---|---|---|---|
| 0 a 20° | 9 | 0,78 a 0,82 | 0,75 a 0,78 |
| 20 a 35° | 11 | 0,87 a 1,07 | 0,79 a 0,86 |
| 35 a 45° | 9 | 0,77 a 1,20 | 0,91 a 1,00 |
| 45 a 50° | 3 | 0,95 a 1,38 | 1,02 a 1,10 |
| 50 a 55° | 7 | 0,77 a 1,32 | 1,10 a 1,20 |
| 55 a 70° | 20 | 0,68 a 2,11 | 1,20 a 5,13 |

El tamaño a lo largo del barrido no crece parejo: cae de golpe dos veces en la muestra (entre 30 y 37° y entre 51 y
54° de ángulo cenital en el terreno): es el esquema de agregación de VIIRS, que junta tres submuestras por píxel cerca
del nadir, luego dos y luego una, para frenar el crecimiento hacia el borde (ATBD SDR, §2.2.7; los ángulos exactos del
cambio no se citan aquí porque no se leyeron en la fuente, sólo se midieron en la geolocalización). Hasta 50° el píxel no pasa de
1,4 km; sobre 55° el paso llega a 5 km por la superposición de barridos ("bowtie"). **32 de las 59 pasadas (54 %)
tienen el cráter a 50° o menos**: unas 2,2 pasadas útiles por día con tres satélites y unas 1,5 con dos (después del
02-11-2026), antes de nubes.

### 1.3 De dónde se baja, recortado

- **L1B de NASA en LAADS** (VNP02MOD/VNP03MOD v2 para SNPP; VJ102MOD/VJ103MOD v2.1 para NOAA-20; VJ202MOD/VJ203MOD
  v2.1 para NOAA-21), listados por CMR, el mismo camino que usa VRP Chile (`pipeline/fetch.py` en
  `MendozaVolcanic/VRP-chile`, leído con `gh api` en su remoto). La diferencia: VRP baja el gránulo entero; aquí se
  lee por rango HTTP sólo lo que hace falta. Los archivos vienen en trozos comprimidos de 16 filas (un barrido) por
  3.200 columnas; para los tres volcanes más 40 km bastan unos 20 a 25 barridos de 202. Medido en una pasada (NOAA-20, 02-10-2026 18:24): 339 filas por 186 columnas,
11,4 MB comprimidos leídos (suma del tamaño de los trozos en el índice del archivo) contra 240 MB de los dos gránulos
enteros, en unos 65 s. h5py sobre archivos remotos no es seguro con hilos (la primera corrida de factibilidad murió
sin aviso a mitad de camino): se usan procesos.
- **Por qué no el archivo de NOAA en S3** (`noaa-nesdis-n20-pds`, SDR por banda, sin credencial): guarda sólo desde el
  04-09-2026, así que no tiene 2025, y mezclar el procesamiento de NOAA (2026) con el de NASA (2025) metería una
  diferencia de calibración justo entre el año con pluma y el sin pluma.
- **SNPP dejó de entregarse el 02-11-2026** (VRP Chile, `experiments/_s159/cese_snpp/INFORME.md`; confirmado aquí: el
  último gránulo SNPP del S3 de NOAA es del 02-11). Desde esa fecha quedan NOAA-20 y NOAA-21.
- **Credencial**: el token de Earthdata local, fila 2b de `REGISTRO_CREDENCIALES.md` (vence el 22-01-2027), sólo para
  obtener la URL firmada. Existe (712 bytes) y no se imprimió.
- **Datos pesados**: `D:\goes_notas\s36\s36e\crop\` (un `.npz` por pasada, el recorte crudo). La pasada se grilla al leerla (§3) y se guarda sólo la grilla de los tres
volcanes, unos 0,3 a 0,5 MB por pasada: con unas 800 pasadas, menos de 0,5 GB. El recorte crudo se guarda sólo en las
tres fechas con Landsat (línea base (b) y (e)) y, de noche, en 12 km alrededor del cráter (línea base (a)). **Al
escribir este criterio D: tiene 3,2 GB libres**, bajo el piso de 6,5 GB, por causas ajenas a S36e; la carpeta de
trabajo se puede mover con la variable `S36E_TRABAJO` y la bajada se detiene sola bajo el piso del disco que use. Dónde
quedan los datos se dice en el informe.

## 2. Datos

- **Días**: los de S35e, para que las dos pruebas se lean juntas. 2025 del 21-09 al 21-11 (62 días); 2026 del 21-09 al
  24-11 (65 días). **Nada posterior al 24-11-2026** (los cubos GOES desde el 25-11 son ciegos para S36a; aunque VIIRS no
  es GOES, saber qué días de ese tramo tienen pluma visible contaminaría la lectura ciega de S36a).
- **Pasadas de día** (la luz del sol hace falta para la compuerta y el viento GFS bajado cubre 12 a 21 UTC) de las tres
  plataformas: M05, M10, M15, M16 y la geolocalización (latitud, longitud, cota del terreno, ángulos del sensor y del
  sol). Se guardan las pasadas con el cráter a 55° o menos de ángulo cenital del sensor; se usan las de 50° o menos.
- **Pasadas de noche** del 24-10 al 24-11-2026 (desde que el cráter está caliente según `calor_nocturno`): M13 y la
  geolocalización, sólo para la línea base roja (a).
- **Viento**: el GFS 1,0° ya bajado que usó S35e (2025 en `D:\goes_notas\s31\s31d\gfs\`, 2026 en
  `D:\goes_notas\s27\s27a\gfs\`), media vectorial de u y v a 650, 600 y 550 hPa, bilineal en la cumbre de cada volcán,
  lineal en el tiempo entre las horas GFS que encierran la pasada (`s34d_medir.leer_gfs` y `viento_cubo`, copiados sin
  cambios de fondo). θ = rumbo hacia donde sopla; V = rapidez.
- **Volcanes**: Chillán (−36,863; −71,377, el cráter de S20b), y los controles de S35e: Antuco (−37,41; −71,35) y
  Longaví (−36,19; −71,16). Todos salen de la misma pasada.

## 3. La cantidad

- **Grilla** (`s36e_comun.grillar`, hecha al bajar): por volcán, proyección azimutal equidistante centrada en la cumbre (WGS84), celdas de 0,75 km hasta 40 km.
  Cada celda toma el píxel válido más cercano a menos de 1,0 km (si no hay, queda vacía). Los píxeles "bowtie
  deleted" y de relleno del archivo no son válidos.
- **Pasada usable para un volcán**: cumbre a ≤ 50° de ángulo cenital del sensor; al menos 90 % de las celdas a ≤ 20 km
  con dato y 70 % del anillo de 20 a 40 km; **compuerta de nubes del anillo de 20 a 40 km** con fracción nublada ≤ 0,30,
  donde una celda es nube si su BT de M15 es menor que 250 K o si es brillante y no es nieve (reflectancia de M05 tal
  como viene en el archivo > 0,30 y (M05 − M10)/(M05 + M10) < 0,30). La compuerta mira sólo el anillo lejano y no
  depende del viento; la corona no se enmascara salvo lo que tenga BT de M15 bajo 250 K, que una pluma a 4,5 km (aire a
  unos 265 K) no puede producir.
- **Costumbre**: por celda, la mediana de BTD = BT(M15) − BT(M16) en las pasadas usables de 2025 (al menos 10), **sin el
  propio día** cuando se evalúa un día de 2025.
- **A′**: BTD de la celda menos su costumbre, menos el ajuste lineal por cota (A = a + b·cota) de esa pasada en las
  celdas sin nube del anillo de 20 a 40 km (al menos 200). Esto quita lo que cambia de un día a otro en toda la región
  (vapor de agua, ángulo de vista) y cómo cambia con la altura, que es lo que S34c hacía con su corrección regional.
- **Paralaje**: antes de calcular el acimut desde la cumbre, la posición de cada celda se corrige a 4,5 km (la de S35e):
  lo que está a esa altura se ve corrido lejos del satélite (Z − cota)·tan(ángulo cenital); se devuelve hacia el
  satélite con el acimut del sensor del archivo. A 40° de ángulo de vista y 2 km de cota son unos 2 km.
- **Corona**: celdas a 3 a 20 km de la cumbre (posición corregida). 3 km y no 4 como en S35e porque el píxel es 2,7
  veces más chico; bajo 3 km el cráter caliente puede subir la BTD (S26b).
- **D(pasada)** = media de A′ en el cuarto a sotavento (acimut a ±45° de θ) menos la media en el de barlovento (±45° de
  θ + 180°), con al menos 100 celdas con A′ en cada cuarto y V ≥ 3 m/s. Pluma que enfría sotavento: D negativo.
- **D_día** = media de los D de las pasadas usables del día. **Día evaluable**: al menos una pasada con D.
- **T** = media de D_día sobre los días evaluables. El 25-10 y el 08-11-2026 quedan **fuera** de T (decisión del
  03-12: nada nuevo sobre esas dos mañanas en las pruebas que deciden); se miran aparte en §7.

## 4. El nulo: el viento de otro día (el de S35e)

M[d, e] = D_día del día d calculado con el viento del día e a la misma hora UTC de cada pasada. La diagonal es lo
observado. 10.000 permutaciones de las etiquetas de viento entre los días del año (semilla 0); T* = media de
M[d, π(d)] sobre los d con dato; **p** = (1 + #{T* ≤ T}) / 10.001, una cola. Todo lo que no gira con el viento del día
(nieve, depósito, ruido propio de cada celda, calibración, preferencia estacional por el SE) queda igual en lo observado
y en el nulo.

## 5. Paso 0 (sólo viento y compuerta, antes de calcular D)

Por volcán y año: días con al menos una pasada usable y V ≥ 3 m/s, y su rumbo medio. **Fuera del SE**: rumbo medio fuera
de 90° a 180°. Chillán 2026 y Chillán 2025 tienen que tener cada uno **al menos 25 días y al menos 8 fuera del SE**; si
no, **NO DECIDIBLE (pocos días o pocos rumbos)** y la prueba se para.

## 6. Control positivo y poder (en 2025, antes de calcular T de 2026)

- **Pluma sintética**: en cada pasada usable de Chillán 2025 se resta δ a A′ de las celdas a ±15° del viento propio de
  esa pasada y a 3 a 12 km (posición corregida). δ = 0,25; 0,5 y 1,0 K. Con píxeles llenos, la pluma del 25-10 en
  Landsat (−1,5 a −2,5 K sobre su entorno a 100 m) daría del orden de 1 K o más; 0,5 K es la vara conservadora.
- **Poder**: 500 remuestreos de los días de 2025 con reposición; en cada uno la prueba de §4 con 2.000 permutaciones;
  poder = fracción con p ≤ 0,05. **El poder que cuenta es el de δ = 0,5 K**, escrito y commiteado antes de calcular
  2026.
- **Instrumento vivo**: con δ = 1,0 K el poder tiene que ser ≥ 0,8; si no, se dice y no se mide 2026 sin enmienda.

## 7. Verdad fina como control positivo (informativo, no decide)

VIIRS no pasa a la hora de Landsat (14:34) ni de Sentinel-2 (14:53). Lo que sí calza en hora es **ECOSTRESS del 25-10 a
las 17:35 UTC** (S20d: 28 km² de BTD pareada bajo −1 K entre 180° y 210°, hasta 20 km del cráter) y del 08-11 a las
19:28 (sin BTD negativa sobre la huella de VOLCAT). Para cada pasada usable de esos dos días se informa el mapa de A′ y
la media de A′ en el sector 180° a 225°, 3 a 15 km, con su rango entre las 12 rotaciones de 30° del mismo sector en la
misma pasada. **Expectativa escrita antes**: si VIIRS ve lo que vio ECOSTRESS, el 25-10 en una pasada cercana a las
17:35 ese sector queda entre los dos más fríos de los 12; el 08-11, no. Si no hay pasada usable esos días, se dice.

## 8. Decisión

Con p26 (Chillán 2026), p25 (Chillán 2025), pA y pL (Antuco y Longaví 2026), igual que S35e:

- **SIGUE AL VIENTO**: p26 ≤ 0,05 y p25, pA y pL todos > 0,10.
- **NO SEPARA (meteorología)**: p26 ≤ 0,05 y alguno de p25, pA, pL ≤ 0,05.
- **NO SIGUE**: p26 > 0,20 y poder a 0,5 K ≥ 0,8.
- **SIN PODER**: p26 > 0,05 y poder a 0,5 K < 0,5.
- **NO DECIDIBLE**: cualquier otro caso, o el paso 0 sin días, o una línea base roja que falle (§9).
- Se informan además T, el efecto contra el nulo, D_día contra el rumbo del día, Antuco y Longaví 2025 (informativo), y
  la comparación con S35e en los días que las dos pruebas comparten.

## 9. Las dos preguntas del instrumento (línea base roja, antes del paso 0)

1. *Si la medida estuviera rota, ¿fallaría?*
   - **(a) El cráter en su lugar.** En las noches usables (cumbre a ≤ 50°) del 24-10 al 24-11-2026, el píxel más
     caliente en M13 a menos de 6 km del cráter, si supera en 3 K o más a la mediana de los píxeles a 3 a 10 km. Pasa si
     hay al menos 5 noches así, la mediana de su distancia al cráter es ≤ 0,75 km y la media vectorial del corrimiento es
     ≤ 0,5 km.
   - **(b) Landsat del mismo día.** Para el 17-10, el 25-10 y el 02-11-2026 (HLS L30 con B10, ya en
     `D:\goes_notas\s20b\descargas\`), la pasada VIIRS de ese día con menor ángulo de vista (≤ 40°): la BT de Landsat
     B10, promediada al tamaño del píxel de VIIRS en esa pasada, se corre en una grilla de ±3 km cada 0,15 km sobre una
     ventana de 50 × 50 km centrada en Chillán, recortada por la tesela 19HBV (que termina 22 km al E y 27 km al S del
     cráter) (sin nubes de Fmask y sin la BT de M15 bajo 250 K); el corrimiento es el
     de máxima correlación con la BT de M15. Pasa si en al menos 2 de las 3 fechas la correlación es ≥ 0,6 y el
     corrimiento es ≤ 0,375 km (medio píxel). Landsat pasa 3,5 a 4,5 h antes y el patrón térmico del relieve cambia en
     amplitud, no de lugar.
   - **(c) Nulo calibrado**: en 2025, con el viento de otro día al azar (200 veces), la fracción de p ≤ 0,05 tiene que
     ser ≤ 0,09.
   - **(e) Convención del acimut del sensor**: en cada pasada de (b), el acimut del sensor en el cráter tiene que
     apuntar, a ±10°, al punto de la columna de nadir de su barrido (lo que da el signo de la paralaje).
2. *Si el instrumento estuviera muerto, ¿se vería distinto?* Sí: §6 (δ = 1,0 K con poder ≥ 0,8) antes de medir 2026.

Si (a), (b) o (e) fallan, no se calcula nada más sin enmienda: la georreferencia o la paralaje estarían mal, y con
celdas de 750 m eso basta para poner la pluma en el cuarto equivocado.

## 10. Orden y reglas

Bajar (`scripts/s36e_bajar.py`) → línea base (`scripts/s36e_lineabase.py`) → grilla y paso 0
(`scripts/s36e_medir.py --cubo --paso0`) → poder (`--poder`, commit con su resultado) → medida (`--medir`) → informe.
Piso de D: 6,5 GB, tamaño de cada bajada medido antes (§1.3). Nada de SSEC ni VOLCAT al repo; VOLCAT sólo como
comparación en el informe. No se tocan el dashboard, `src/`, `D:\vrp-trabajo` ni la carpeta principal, ni los cubos
GOES desde el 25-11. Cualquier cambio de §2 a §8 después del paso 0 va en una enmienda escrita y empujada antes de
calcular T de 2026.

## 11. Lo que no puede decir, y lo que espero

No dice si es ceniza, gas o agua (las tres bajan la BTD); no da altura; nada de la noche ni de la mañana (VIIRS de día
pasa entre las 17 y las 20 UTC, 14 a 17 hora de Chile). Un SIGUE AL VIENTO diría que a 750 m la señal está y gira con la
pluma; no que haya un detector por pasada.

**Expectativa escrita antes**: menos días evaluables que S35e por la nubosidad de la tarde y las pocas pasadas, pero cada
día con más señal por celda. Lo más probable: el poder a 0,5 K más alto que el de S35e (0,72); el resultado, SIGUE AL
VIENTO o NO DECIDIBLE, con NO SEPARA posible por el sotavento de la cordillera, como en Antuco 2025 en S35e.
