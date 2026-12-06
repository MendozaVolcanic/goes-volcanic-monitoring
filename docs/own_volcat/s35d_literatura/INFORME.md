# S35d: qué hacen otros grupos con plumas tenues en satélites geoestacionarios. Informe, 06-12-2026

Pregunta (una línea): ¿qué métodos publicados por grupos distintos del de VOLCAT detectan o caracterizan plumas
volcánicas tenues y persistentes (0,5 a 3 km sobre el cráter) con ABI, AHI, SEVIRI, FCI o AMI, cuáles no probó este
programa, y qué límite físico publicado aplica a la pluma de Nevados de Chillán?

Alcance: literatura externa. La del grupo VOLCAT (62 documentos, S21) y los 19 trabajos fichados el 20-11
(`D:\goes_notas\local_a7c21f45_busqueda\tema4_plumas_debiles_geo.md`) no se repiten; se citan sólo si aportan un dato
nuevo. No se midió ni se bajó GOES. Nada de VIIRS.

## 1. Para geólogo, en una pantalla

**Qué hacen otros.** Nadie publica un detector automático que vea, día a día, una pluma de desgasificación de 1 a 2 km
sobre un cráter con un geoestacionario. Lo que existe se reparte en tres grupos:

- **Erupciones chicas pero discretas** (explosiones vulcanianas de Sakurajima, emisiones de ceniza de Cotopaxi y
  Sangay): se ven en parte, y la parte que se pierde está medida contra cámaras o contra la lista de erupciones del
  observatorio. En Sakurajima, un clasificador Random Forest con las 16 bandas de Himawari más un seguimiento de la
  pluma en el tiempo captura 80 % (día) y 76 % (noche) de las erupciones de la JMA en días sin nubes, y 44 a 45 % con
  todos los días (Ohashi y Nakayama 2022, Tabla 1, p. 61). En Cotopaxi, de 168 emisiones de ceniza vistas por las
  cámaras del IG-EPN (0,1 a 3 km sobre el cráter, media 1,17 km), sólo las 62 más grandes se distinguen con claridad en
  GOES-16, y los autores dicen que las tenues no tienen crecimiento, espesor óptico ni contraste suficientes para VOLCAT
  (Vásconez Müller et al. 2024, PDF p. 3 y p. 9).
- **Desgasificación persistente de un volcán grande** (Etna): se ve el SO2 con SEVIRI, entrenando una red con TROPOMI
  (Dozzo et al. 2026), pero son miles de toneladas por día y plumas más anchas que el píxel.
- **Métodos de fondo hechos para otra cosa** (polvo débil, incendios, metano): fondo compuesto móvil del mismo período
  (Murray et al. 2016), filtros de Kalman o ciclo diurno por píxel (Roberts y Wooster 2014; Hally et al. 2017),
  descomposición en componentes de un día (Waqas et al. 2026). Ninguno se aplicó a plumas volcánicas chicas.

**Qué no hemos probado que sí funcionó en otro lado.** (1) Un fondo compuesto **móvil del mismo año** (21 días) con
doble diferencia de bandas, que en el sur de África sacó emisiones de polvo débiles y de poco contraste térmico; es la
respuesta directa al problema de la nieve distinta entre años (S31i) y del 2025 dudoso como fondo (S33, S-3). (2) Un
clasificador multibanda con **seguimiento en el tiempo** (Sakurajima), juzgado contra la lista del observatorio, no
contra VOLCAT. (3) La **geometría de dispersión** sol-pluma-satélite como explicación de cuándo una pluma fina se ve en
el visible (vog de Kilauea en GOES-14). (4) El índice RST de SO2 a 8,7 µm normalizado por la variabilidad de cada
píxel (Etna, SEVIRI).

**Límite físico: el resultado más firme de esta revisión.** Cinco líneas independientes ponen a la pluma de Chillán
en el borde o bajo lo detectable con la diferencia 11 menos 12 µm a 2 km: simulación sin ruido (Kylling et al. 2015:
la ceniza a 2 a 3 km se detecta en 10 % de los píxeles con más de 0,2 g/m2, p. 1944), el piso de 0,2 g/m2
(τ = 0,04 a 10,8 µm, Piontek et al. 2021), el enmascaramiento por vapor e hielo (Simpson 2000, Prata 2001, Rose 1995),
la inversión sobre nieve que da diferencia negativa sin ceniza (Prata et al. 2001; Ellrod et al. 2003) y los granos
gruesos cerca del cráter que no aportan señal (Stevenson et al. 2015). Los centros operativos con mejores sensores
también pierden la mayoría de estas plumas: el VAAC de Tokio, con Himawari-9 cada 2,5 min, no identificó en satélite
9 de 13 eventos de Sakurajima de noviembre de 2026, 7 de ellos con columna de ~1 a 1,3 km sobre la cumbre (avisos de
texto, leídos uno por uno; no dicen si había nubes).

**Recomendación.** Antes de un detector nuevo, dejar escrito para el paper que **no detectar la mayoría de los días es
lo esperado** y está documentado en otros volcanes, y medir el programa contra esa vara, no contra VOLCAT. Después, en
este orden: el fondo móvil del mismo año (barato, sin descarga: los cubos de 2026 ya existen), la geometría de
dispersión como covariable (sólo geometría y la lista VOLCAT ya cosechada), y comprobar con TROPOMI si hay SO2 de
Chillán medible antes de gastar en cualquier vía de SO2. La lista ordenada está en §2.

## 2. Lista corta: métodos aplicables y no probados, ordenados

Orden por cuánto deciden sobre lo que ya se sabe y cuánto cuestan. Ninguno se mide sin criterio escrito y empujado
antes, con el día como unidad, y la verdad no es VOLCAT (cámaras del OVDAS, S33b; Landsat y Sentinel-2 para comprobar).

| # | Método | De dónde | Qué decide para Chillán | Costo | Riesgo conocido |
|---|---|---|---|---|---|
| 1 | **Fondo compuesto móvil del mismo año** con doble diferencia: para cada píxel y hora, ventana de 21 días, se toma la tercera más baja (en visible) o el día despejado más tibio (en IR) y se resta la diferencia de bandas instantánea menos la del compuesto | Murray et al. 2016 (PDF p. 6 a 8); variante de 14 días en Naeger y Christopher 2014 | si la huella de 0,1 a 0,6 K que el programa ve donde la pluma está ubicada (S20b, S33 §1.5) se separa cuando el fondo tiene la nieve de esa semana y no la de 2025 | bajo: C14 y C15 de 2026 ya están en el cubo de D:; sin descarga | la pluma es diaria: en el píxel del cráter el compuesto la absorbe. Sirve a sotavento, donde el rumbo cambia de día en día (se cruza con la V2 de S35c, rotación con el viento) |
| 2 | **Ángulo de dispersión sol-pluma-GOES-19** como covariable de cuándo VOLCAT publica y de cuándo C02 puede ver la pluma | blog CIMSS del vog de Kilauea (GOES-14 contra GOES-11); Scollo et al. 2020 (la parte fina de una pluma débil casi no deja huella IR: AOD de SEVIRI 0,02 contra 0,7 a 0,9 del lidar, sec. 3.4) | si "VOLCAT publica algunas tardes" es geometría de luz y no actividad; si la geometría lo explica, el resto de la comparación con VOLCAT cambia de lectura | muy bajo: geometría solar y de satélite más la lista VOLCAT de S33 | es covariable, no detector; la fuente es un blog, sin cifra de ángulo |
| 3 | **Primero TROPOMI (comprobación), después SO2 en GEO**: ver si TROPOMI mide SO2 de Chillán sobre su ruido en días con y sin VOLCAT; sólo si lo mide, probar el índice RST ⊗(C11 menos C14) < −2 (fondo por píxel, misma hora y mes, dividido por σ) y, más adelante, una red como la de Dozzo entrenada con TROPOMI | Marchese et al. 2019 (sec. 4.1, Fig. 7); Dozzo et al. 2026; límites en Thomas y Prata 2011 (p. 6873) y Corradini et al. 2009 (pp. 179 a 180) | si la vía del SO2 existe para Chillán; los límites publicados (7,3 µm sólo sobre ~3 km y ~5 DU; GEO hiperespectral 4 a 6 DU) hacen esperar que no | TROPOMI: bajo, sin GOES. RST: medio, hay que bajar C11 de 2025 y 2026 (los cubos sólo tienen C14 y C15) | entrenar con TROPOMI es usar un polar como etiqueta: **decisión de Nicolás** (hoy los polares sólo comprueban) |
| 4 | **Clasificador IR multibanda con seguimiento temporal**: Random Forest con las bandas IR y diferencias (incluidas 9,6 y 13,3 µm, nunca usadas), más una elipse que exige que los candidatos sigan una trayectoria entre cuadros | Ohashi y Nakayama 2022 (pp. 58 a 59, Tabla 1, Fig. 5); Cubbons 2022 con etiquetas débiles | si con todas las bandas hay algo que la 11 menos 12 no ve; la importancia de rasgos dice qué banda mirar | alto: bandas nuevas de 2025 y 2026 y etiquetas de cámara | con etiquetas VOLCAT aprende la política de VOLCAT (S33 vía 9); en Sakurajima se entrenó con erupciones más grandes y cuadros de 2,5 min, cuatro veces más que los nuestros |
| 5 | **Componentes de un día (POD/PCA)** en una ventana de 15x15 píxeles alrededor del cráter, por banda o por diferencia | Waqas et al. 2026 (fuego); Hillger y Clark 2002 y 2003 (PCA espectral de ceniza) | si los pulsos (no la pluma continua) aparecen como modo propio en los días con cámara del OVDAS | bajo: una SVD por día sobre el cubo existente | una pluma que está todo el día cae en los primeros modos como fondo; es exploración, sin umbral publicado |

**Lo que la literatura desaconseja probar aquí**, con la razón leída:

- Filtro de Kalman o ciclo diurno por píxel: el fondo modelado tiene 0,78 K (por píxel) a 0,94 K (BAT de 30 días) de
  error en días buenos, contra 0,33 K del fondo contextual del mismo cuadro (Hally et al. 2017, Tabla 2, PDF p. 10); en
  fuego, ganar detecciones chicas duplicó las falsas alarmas (Roberts y Wooster 2014, según su resumen). La señal de
  Chillán es del mismo orden que ese error.
- Visible contra fondo compuesto sobre la cumbre nevada: con reflectancia de fondo sobre 0,35 no se puede derivar una
  máscara de nubes, y sobre tierra oscura hace falta espesor óptico de 2,6 a 3 (Bley y Deneke 2013, p. 2716, Fig. 4).
  Sólo quedaría el tramo de la pluma sobre valles sin nieve.
- SO2 a 7,3 µm (C10): sólo sirve sobre 3 a 4 km y con varios DU; en el Etna troposférico subestimó 20 veces frente a
  8,7 µm (Corradini et al. 2009, pp. 183 a 184, Tabla 2; Thomas y Prata 2011, p. 6873).
- VPR (interpolar el fondo bajo la pluma con los vecinos): recupera masa y SO2 de una pluma ya ubicada, no la
  encuentra, y falla cuando los dos bordes caen sobre superficies distintas (Pugnaghi et al. 2013, p. 1317 a 1318,
  Fig. 1b), que es el caso de una cumbre con nieve, roca y valle.

## 3. Clase (a): aplicables y no probados aquí

| Trabajo | Sensor, volcán | Método | Verdad | Límite o desempeño (fuente) | Con ABI en Chillán |
|---|---|---|---|---|---|
| Ohashi y Nakayama 2022 | AHI 2 km, 2,5 min; Sakurajima | Random Forest 16 bandas (sólo IR de noche) + elipse de trayectoria 3D | lista de erupciones JMA | 80 % y 76 % sin nubes; 44 y 45 % con todo (Tabla 1, p. 61). Rasgo principal B13 menos B11 (10,4 menos 8,6 µm), Fig. 5 | receta trasladable; cadencia 4 veces menor; necesita etiquetas de cámara |
| Cubbons 2022 (informe MPhys, Oxford) | AHI 10 bandas IR; Nishinoshima, Suwanosejima | Random Forest con polígonos VAAC como etiqueta débil, textura de BT11 | polígonos VAAC | separó una pluma chica de cúmulos, pero generaliza mal a volcanes no vistos (p. 10) | idea de etiqueta débil; aprende el volcán, no la ceniza |
| Putra et al. 2019 | AHI; Merapi | red neuronal por píxel | MODIS | 93,71 % por píxel (resumen) | evidencia débil: la exactitud por píxel la domina el fondo |
| Murray et al. 2016 | SEVIRI 3 km; polvo débil, sur de África | fondo móvil de 21 días, tercera más baja, doble diferencia IR | CALIPSO en un caso | sin umbral automático (PDF p. 6 a 9) | §2, fila 1 |
| Naeger y Christopher 2014 | SEVIRI; Eyjafjallajökull | fondo visible de 14 días, σ de tres cuadros como prueba anti nube | avión FAAM, MODIS, MISR | no ve ceniza con AOD < 0,2 sobre tierra; enmascara la nieve (p. 581, p. 586) | la σ de tres cuadros, al revés: la pluma persistente es "suave" frente a los cúmulos de cumbre |
| Marchese et al. 2019 | SEVIRI; Etna dic-2015 | RST de SO2: ⊗(BT8,7 menos BT11) < −2 y ⊗(BT3,9 menos BT11) > 0 | GOME-2, Ash RGB | sin cifra; "evaluación preliminar" (sec. 5) | §2, fila 3 |
| Dozzo et al. 2026 | SEVIRI 11 canales; Etna desgasificación | MLP entrenado con TROPOMI; máscara por Otsu en la escena | TROPOMI y cámaras UV del INGV | R² ~0,8 contra TROPOMI (p. 9); ruido del modelo 0,04 DU (p. 10) | §2, fila 3; Etna emite miles de t/d |
| Waqas et al. 2026 | SEVIRI 3,9 µm; incendios | POD de un día en ventanas 3x3 a 45x45 | RST-FIRES | sin cifras (resumen) | §2, fila 5 |
| Hillger y Clark 2002, 2003 | MODIS y GOES; Popocatépetl, Cleveland | PCA espectral | visual | sin umbral (resúmenes) | exploración de bandas, incluida 9,6 µm |
| Roberts y Wooster 2014; van den Bergh y Frost 2009; Milani et al. 2018; Hally et al. 2017 | SEVIRI, AHI; incendios y aire despejado | fondo temporal por píxel (Kalman, ciclo diurno) | MODIS, máscaras de nubes | error del fondo 0,78 a 1,15 K (Hally, Tabla 2) | §2, desaconsejado |
| Blog CIMSS, vog de Kilauea | GOES-11 y GOES-14 visible | geometría de dispersión | OMI | sin cifra | §2, fila 2 (el blog es del grupo SSEC; se cita sólo por este dato) |
| Pugnaghi et al. 2013, 2016 | MODIS, SEVIRI; Etna | VPR | MODTRAN, LUT | recuperación, no detección | sólo para cuantificar días ya ubicados |

## 4. Clase (b): ya probados aquí (no repetir)

| Trabajo | Qué hace | Equivalente en el programa |
|---|---|---|
| Piñón Juárez et al. 2024 (Popocatépetl, GOES-16) | BTD 10,3 menos 12,3, tri-espectral con 8,4 µm, crecimiento por histéresis | BTD y tri-espectral (S22 a S34). Dato útil: la prueba de 8,4 µm borra justo los píxeles del cráter (p. 17), como en Chillán |
| Marchese et al. 2018 (Agung, AHI) | RST_ASH: BTD con fondo por píxel | fondo por píxel de 2024 y 2025 |
| Miller et al. 2017 (DEBRA) | cielo despejado esperado como mínimo de escala | cielo modelado con GFS (H3, H11); confianza alta sólo con τ visible > 1 (p. 22) |
| Mackie y Watson 2014 | clasificador bayesiano con NWP | SECO propio (E2) y tablas VOLCAT (H15) |
| Corradini et al. 2020 (Etna 2018) | RGB IR y altura por BT | altura por BT y GFS (S27b, `src/process/`) |

## 5. Clase (c): límites físicos publicados

| Fuente | Cifra o hecho (página) | Supuestos | Qué significa para Chillán |
|---|---|---|---|
| Kylling et al. 2015 | BTD detecta 10,0 % (despejado) y 3,6 % (nublado) de los píxeles con más de 0,2 g/m2 de una pluma a 2 a 3 km; se pierden los píxeles bajo 4 km o con menos de 0,5 g/m2 (p. 1944) | SEVIRI simulado, Grímsvötn 2011, sin ruido de fondo | aun sin ruido, una pluma baja casi no se ve |
| Piontek et al. 2021 (VACOS) | τ(10,8 µm) = 0,04 equivale a 0,2 g/m2 (200 m2/kg); POD 86,8 % para τ < 0,2 con 1 % de falsa alarma, sólo sobre muestras con BTD negativa (PDF p. 10) | SEVIRI, entrenamiento a medida | la POD publicada no vale para nubes sin BTD negativa |
| Thomas y Prata 2011 | límite de la ceniza SEVIRI ~0,5 g/m2; SO2 a 7,3 µm sobre ~3 km y ~5 DU (p. 6873) | Eyjafjallajökull | C10 casi ciega para una pluma a 4 a 5 km s.n.m. |
| Corradini et al. 2009 | 7,3 µm útil sobre 3 a 4 km; en el caso troposférico 1017 t contra 22 660 t a 8,7 µm (pp. 179 a 184) | Etna 2006 | igual que la anterior |
| Liu et al. 2026 | GEO hiperespectral: ~4 DU (pluma a 15 km) a ~6 DU (10 km) a 2σ; peor al bajar (p. 16750) | GIIRS, Kanlaon | el SO2 de banda ancha de ABI en pluma baja queda lejos |
| Bauduin et al. 2016 | la señal TIR del SO2 cambia de signo con el contraste térmico (p. 724, Fig. 2) | IASI, capa de 0 a 4 km | un umbral de signo fijo no vale de día y de noche |
| Stevenson et al. 2015 | partículas sobre ~6 µm no dan BTD negativa (p. 2081, Fig. 7) | andesita, Mie | cerca del cráter la masa gruesa no suma señal |
| Simpson et al. 2000; Prata et al. 2001; Simpson et al. 2001 | la BTD falla con vapor abundante (positiva con ceniza) y con inversión sobre nieve de noche (negativa sin ceniza); ambos bandos lo aceptan | AVHRR, GOES | son las dos condiciones de la cumbre de Chillán |
| Ellrod et al. 2003 | un fondo frío y nevado puede anular la BTD (párrafo 8) | GOES-8/10 | igual |
| Rose et al. 1995; Yu et al. 2002; Tupper et al. 2004 | hielo y vapor ocultan la firma; la corrección por vapor agranda la nube ~50 % (Yu, resumen); Semeru y Suwanosejima "a menudo" bajo la resolución GEO (Tupper, p. 5 del manuscrito) | varios | lo tenue y chico es lo primero que se pierde |
| Naeger y Christopher 2014 | sin detección fiable con AOD < 0,2 sobre tierra (p. 581) | SEVIRI de día | sobre nieve, peor |
| Bley y Deneke 2013 | espesor óptico mínimo 2,6 a 2,95 sobre tierra; sin máscara posible con fondo > 0,35 (p. 2716) | SEVIRI HRV, nubes | C02 no sirve sobre la cumbre nevada |
| Scollo et al. 2020 | pluma débil del Etna: AOD de SEVIRI 0,02 contra 0,7 a 0,9 del lidar (sec. 3.4) | SEVIRI, cielo limpio sobre mar | la parte fina de la pluma no existe para el IR |
| Vásconez Müller et al. 2024 | 62 de 168 emisiones de cámara se distinguen con claridad en GOES-16 (PDF p. 3); las tenues "no tienen" crecimiento, espesor ni contraste para VOLCAT (PDF p. 9); "al menos la mitad" eran tenues (PDF p. 10) | Cotopaxi, ojo de analista | la vara externa más parecida a Chillán: ~4 de 10 |
| Ohashi y Nakayama 2022 | aun sin nubes se pierden 20 a 24 % de las erupciones (Tabla 1) | Sakurajima, erupciones más grandes | techo de lo que un clasificador logra con 2,5 min |
| VAAC de Tokio, avisos de nov-2026 | 4 de 13 eventos con ceniza identificada en Himawari-9; 7 de los 9 restantes con columna FL070 a FL080 (avisos 2026/343 a 2026/360) | operativo, sin dato de nubes | el mejor centro GEO del mundo no ve dos de cada tres columnas de ~1 km |
| Lucas y Majewski 2015 (BoM) | VOLCAT no detectó en forma consistente la extensión de las nubes; sobre tierra sólo detectó de noche en Cordón Caulle (pp. 1, 48 a 49) | MTSAT | evaluación independiente de VOLCAT: sobre tierra el cuello es el cielo despejado |
| Engwell et al. 2021 | los avisos de nubes bajas (FL101 a FL200) suben desde que entran AHI y ABI (p. 13) | 10 años de VAA | lo que no se reportaba antes era invisible, no ausente |

Saint et al. 2024 (insensible bajo ~3 km sobre el suelo y bajo ~0,25 g/m2) ya lo leyó S35c contra el texto; no se
repite aquí.

## 6. Lo que esto dice del programa

1. **Señal y ruido son del mismo tamaño, y eso lo dice la física, no un error del programa.** El agente C calculó, en
   capa delgada y con supuestos propios (no de un paper), que una pluma que llena 20 a 40 % de un píxel de 2 km con
   emisividad 0,1 a 0,2 daría una diferencia 11 menos 12 µm de −0,03 a −0,3 K. Lo medido aquí donde una imagen fina
   ubica la pluma es algo mayor: −0,46 a −0,61 K en la zona y cerca de −1 K en el píxel (S33 §1.5; S20b), lo que sugiere
   más contraste térmico de día que el supuesto. En los dos casos es el orden del ruido de cualquier fondo publicado
   (0,33 K contextual, 0,78 a 1,15 K temporal, Hally et al. 2017) y del umbral de 2025 a esa hora (−0,88 K, S33). Por
   eso la pluma se ve donde se sabe que está y no se separa donde no se sabe.
2. **La vara externa no es VOLCAT.** Con cámaras como verdad, otros grupos ven entre ~4 de 10 (Cotopaxi, analista) y
   8 de 10 (Sakurajima sin nubes, erupciones más grandes) de los eventos. Un detector propio que en Chillán vea pocos
   días está dentro de lo publicado; el número que falta es el de Chillán contra las cámaras del OVDAS (S33b).
3. **Lo que ningún trabajo hace** y queda como pregunta original del programa: un fondo que siga la nieve de la semana
   en una cumbre (Murray lo hace en salares, no en nieve), y la comparación por día contra cámaras de una pluma de
   desgasificación (todos comparan eventos).
4. **Cruce con S35c (PR 158).** Su V2 (rotación del lado bajo de la cumbre con el viento) y su V6 (límite propio por
   simulación) encajan con esta revisión: la fila 1 de §2 es el fondo natural para V2, y las cifras de §5 (Kylling,
   Piontek) son la vara contra la que V6 debería comparar su simulación.

## 7. Verificación

- **DOI:** 45 DOI consultados uno por uno en `api.crossref.org/works/<doi>`: 44 responden 200 con título y autor que
  coinciden; el de Ohashi y Nakayama (10.11203/jar.37.57) es de JaLC y `doi.org` resuelve a J-STAGE 37_370114.
  Tres fuentes sin DOI (Cubbons 2022, blog CIMSS, avisos del VAAC de Tokio) van con su URL.
- **Cifras recontrastadas contra el PDF** (extracción de texto, búsqueda literal): Vásconez Müller (168, 62, "at
  least half", la frase sobre VOLCAT), Kylling (10,0 % y 3,6 %), Ohashi (Tabla 1: 128/44, 70/80, 62/45, 37/76), Bley y
  Deneke (0,35), Murray (21 días, tercera más baja), Dozzo (0,04 DU), Thomas y Prata (0,5 g/m2, 3 km, 5 DU), Piontek
  (τ 0,04 = 0,2 g/m2; POD 98,7/95,4/86,8 %), Naeger (AOD 0,2 sobre tierra), Hally (Tabla 2).
- **Correcciones hechas a las fichas de los agentes** (ya aplicadas en `fichas/`): Hally 2017, el 0,94 K es del BAT de
  30 días (el de 10 días da 1,15 K); Putra 2019 es AIP Conf. Proc. 2202:020112, no 2169; las páginas de Vásconez
  Müller citadas como 410 y 411 son PDF p. 9 y 10 (páginas de revista 413 y 414).
- **No recontrastado:** Scollo et al. 2020 (MDPI bloqueó la descarga; el agente B lo leyó en el navegador), los avisos
  del VAAC de Tokio (recuento del agente B), y todo lo marcado con lectura R o T en `bibliografia.csv`.
- **Sin guiones largos ni medios:** comprobado con Python en este informe, en `bibliografia.csv` y en las tres fichas
  (0 y 0).

## 8. Buscado y no encontrado (resumen; consultas exactas en cada ficha)

- Ningún trabajo GEO sobre plumas chicas de Villarrica, Láscar, Nevados de Chillán, Santiaguito, Sabancaya, Masaya,
  Turrialba o Kilauea fuera de VOLCAT y blogs. Para Popocatépetl, LANOT-UNAM anunció en 2025 un algoritmo con GOES-16
  validado con CENAPRED, sin publicación.
- Ningún límite en DU para SO2 con ABI, AHI o SEVIRI en plumas bajas; ninguna tasa publicada de cuánta
  desgasificación pasiva pierde SEVIRI frente a la red FLAME.
- Ninguna aplicación de RST, Kalman, ciclo diurno, PCA temporal o flujo óptico a plumas volcánicas en ABI.
- Ningún trabajo con las bandas de 6,2 y 6,9 µm para plumas bajas, ni con AMI (GK-2A) para SO2 volcánico.
- No leídos por acceso: Marchese 2018 completo (cómo arman el fondo RST con 10 min), Prata y Kerkmann 2007 (regresión
  entre bandas), Hillger y Clark completos, Piontek parte 1, Prata y Prata 2012. MDPI, AMS, Wiley y Taylor and Francis
  rechazaron la descarga automática y no se intentó saltar ningún bloqueo; se pueden bajar a mano por navegador.

## 9. Archivos

- Este informe: `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s35d_literatura\INFORME.md`
  una vez fusionado; mientras tanto, en la rama `claude/s35d-literatura-de4d93`, carpeta de trabajo
  `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s35d-literatura-de4d93\docs\own_volcat\s35d_literatura\`.
- `bibliografia.csv`: 48 filas (45 con DOI verificado, 3 sin DOI), con clase, nivel de lectura, acceso y ruta del PDF.
- `fichas/`: las tres fichas de los agentes (A métodos de fondo, B casos por volcán, C límites físicos), con las
  correcciones de §7.
- PDF de acceso abierto o versión de autor (25, todos empiezan con %PDF y pesan más de 100 KB):
  `D:\goes_notas\s35\s35d\pdf\`. Textos extraídos: `D:\goes_notas\s35\s35d\txt\`. No van al repositorio.
- Brief común de los agentes: `D:\goes_notas\s35\s35d\BRIEF_AGENTES.md`.
