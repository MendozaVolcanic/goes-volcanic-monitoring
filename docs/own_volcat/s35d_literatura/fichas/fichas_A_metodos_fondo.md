# Fichas frontera A: métodos de fondo y temporales (S35d, 06-12-2026)

Agente A. Métodos para sacar una pluma tenue de una imagen geoestacionaria IR o visible: interpolación de fondo bajo la
pluma (VPR), RST/ALICE, fondo por píxel con ciclo diurno o Kalman, cambio temporal multi-cuadro, PCA, y SO2/vapor con
7,3 / 8,5-8,7 / 6,2-6,9 µm con normalización por escena.

Resumen (19 fichas, 10 PDF bajados por este agente):
- Clase (a), lo más prometedor para Chillán: (1) fondo compuesto de ventana móvil del MISMO año con doble diferencia
  de bandas (Murray 2016; también Naeger 2014), porque sigue la nieve de la semana, que fue lo que rompió el fondo de
  2024/2025 (S31i); (2) índice RST de SO2 ⊗(BT8,4 − BT11,2) normalizado por la σ de cada píxel (Marchese 2019, línea
  de Mota 2025), barato con los cubos que ya existen; (3) POD/PCA de un día en una ventana de 15x15 píxeles
  (Waqas 2026), que separa el ciclo diurno sin otro año, útil para pulsos y no para la pluma continua.
- Clase (c), límites que conviene tener a la vista: el visible contra fondo compuesto necesita espesor óptico ~2 a 3
  sobre tierra y no funciona con fondo de reflectancia > 0,35 (Bley y Deneke 2013), o sea, nunca sobre la cumbre
  nevada; el fondo modelado por ciclo diurno tiene ~0,8 a 1 K de error RMS en días buenos (Hally 2017); 7,3 µm ve SO2
  sólo sobre ~3 km y de varios DU (Thomas y Prata 2011); el SO2 de capa límite de una erupción salió con 100 % de error
  en SEVIRI (Prata y Kerkmann 2007); DEBRA da confianza alta sólo con τ visible > 1 (Miller 2017).
- Ninguno de los trabajos leídos detecta algo tan chico como la pluma de Chillán (subpíxel, 1 a 2 km sobre una cumbre
  nevada) con un método de fondo; el más cercano en escala es Dozzo 2026 (desgasificación del Etna, miles de t/d).


## Tema 1: interpolación del fondo bajo la pluma (VPR)

### Pugnaghi et al. 2013, Atmos. Meas. Tech. 6:1315-1327
- DOI: 10.5194/amt-6-1315-2013 (Crossref sí) | Acceso: abierto (CC BY 3.0) | Lectura: E (resumen, sec. 2.1, 4, conclusiones y tablas 3 a 5) | PDF local: D:\goes_notas\s35\s35d\pdf\Pugnaghi_2013_VPR_MODIS.pdf
- Sensor y resolución: MODIS Terra/Aqua, bandas 29, 31, 32 (8,6 / 11 / 12 µm), 1 km. | Volcán y tipo de pluma: Etna, plumas troposféricas eruptivas (3 dic 2006 y 23 oct 2011), alturas de prueba 2,75 a 6,5 km s.n.m. (tabla 4, p. 1325); la cumbre del Etna está a ~3,3 km, así que lo más bajo probado es del orden de 0,5 km sobre el cráter.
- Método y bandas: el fondo "sin pluma" se arma interpolando LINEALMENTE la radiancia de los píxeles que rodean la pluma, a lo largo de transectas normales al eje (fig. 1, p. 1317-1318); sólo se reemplazan los píxeles dentro de la máscara. Con la imagen original y la virtual se calcula la transmitancia de la pluma en cada banda (ec. 2), y de ahí AOD, radio efectivo, masa de ceniza (11/12 µm) y columna de SO2 (8,6 µm). Entradas: altura y temperatura media de la pluma; no usa emisividad de superficie, perfiles ni modelo radiativo en línea.
- Verdad usada: más de 200 000 simulaciones MODTRAN y comparación con el método LUT del INGV en dos imágenes reales (tabla 3).
- Límite reportado: no da umbral de detección (la máscara de pluma es una ENTRADA, no un producto). Errores contra MODTRAN: AOD550 < ±0,125 en >80 % de los casos, columna de SO2 < ±0,5 g m⁻² en >60 % (resumen, p. 1315). La propia sec. 2.1 (fig. 1b, p. 1318) dice que el fondo falla cuando los dos bordes de la pluma caen sobre superficies distintas (mar y tierra): la recta no representa lo que hay debajo. La aproximación de "capa sobre la pluma transparente" empeora a medida que la pluma baja (p. 1318 y conclusiones, p. 1324); con ±500 m de error en altura la masa cambia 15 a 33 % (p. 1323).
- Clase: (a) aplicable y no probado (como recuperación una vez detectada la pluma), con reserva fuerte por el terreno.
- ¿Funcionaría con ABI en Chillán? Como DETECTOR no: necesita una máscara previa. Como forma de armar el fondo del mismo cuadro sí se puede copiar (interpolar los vecinos a ambos lados del eje de la pluma, que es de 1 a 2 píxeles de ancho), pero la cumbre de Chillán es justo el caso de fig. 1b: bordes sobre nieve, roca y valle con temperaturas distintas, y una pluma 1 a 2 km sobre el cráter tiene casi el mismo contraste térmico que el suelo. Sirve más para estimar SO2/ceniza en días en que VOLCAT ya marcó la pluma que para encontrarla.

### Pugnaghi et al. 2016, Atmos. Meas. Tech. 9:3053-3062
- DOI: 10.5194/amt-9-3053-2016 (Crossref sí) | Acceso: abierto (CC BY 3.0) | Lectura: R+ (resumen, sec. 1 y 2 hasta fig. 2) | PDF local: D:\goes_notas\s35\s35d\pdf\Pugnaghi_2016_VPR_tiempo_real.pdf
- Sensor y resolución: MODIS (coeficientes tabulados), con mención de SEVIRI (MSG) como sensor de uso (p. 3054). | Volcán y tipo de pluma: Etna y Eyjafjallajökull 2010, nubes eruptivas.
- Método y bandas: misma imagen virtual sin pluma (8,7 / 11 / 12 µm), ahora con la capa sobre la pluma y la radiancia de superficie dispersada por las partículas; sólo pide la temperatura media de la pluma. La máscara de pluma la define el operador o sale de BTD, de "análisis de componentes principales (Hillger y Clark 2002a, b)" o de redes neuronales (p. 3054, citado por los autores).
- Verdad usada: simulaciones MODTRAN, dos imágenes sintéticas y comparación con LUT en Eyjafjallajökull 11-05-2010.
- Límite reportado: no lo leí en cifras; el resumen no da límite de detección. Notar en p. 3054: la máscara sigue siendo insumo.
- Clase: (a) para recuperación, con la misma reserva del terreno; (d) como detector.
- ¿Funcionaría con ABI en Chillán? Igual que la versión 2013: el aporte útil es la idea de la imagen virtual sin pluma por interpolación espacial del mismo cuadro, que evita depender de un año de fondo con otra nieve (lección S31i). El costo de llevarlo a ABI es bajo (interpolar vecinos), pero el sesgo de terreno no está resuelto por los autores para tierra montañosa.

## Tema 2: RST (Robust Satellite Techniques) para ceniza y SO2

Nota común: el índice RST es siempre la misma forma, ⊗X(x,y,t) = [X(x,y,t) − µX(x,y)] / σX(x,y), con µ y σ calculados
por píxel sobre una serie multianual de registros SIN NUBES, seleccionados por "mismo canal, misma hora del día y mismo
mes calendario" (Marchese et al. 2019, sec. 3.1). Para ceniza X = BT11 − BT12 (más BT3,7 − BT11 o visible); eso es,
en esencia, lo que el programa ya probó con fondo por píxel de 2025 y 2024 (clase b). Lo NO probado es la versión SO2
con X = BT8,7 − BT11 (o 8,4 − 11 en ABI) contra un año tranquilo, y la división por σ de cada píxel.

### Marchese et al. 2019, Sensors 19:1174
- DOI: 10.3390/s19051174 (Crossref sí) | Acceso: abierto (CC BY 4.0) | Lectura: E (texto completo vía Europe PMC, PMC6427348; secs. 2, 3.1, 4.1, 5) | PDF local: no (MDPI rechaza la descarga automática; texto leído en Europe PMC)
- Sensor y resolución: AVHRR 1,1 km (RST_ASH operacional en IMAA, ~10 pasadas por día sobre Italia) y SEVIRI 3 km cada 15 min (producto SO2 experimental). | Volcán y tipo de pluma: Etna, diciembre 2015; paroxismos con columna hasta 15 km s.n.m. y emisiones menores de ceniza del NEC (~3,3 km) del 6 al 15 de diciembre, con alturas recuperadas de 3,2 a 4,4 km (tabla 1).
- Método y bandas: RST_ASH: ⊗(BT11 − BT12) negativo y ⊗(BT3,7 − BT11) levemente positivo (ecs. 1 y 2), de día con un índice visible ⊗VIS (canal 1 de SEVIRI). Producto SO2 experimental en SEVIRI: ⊗(BT8,7 − BT11) < −2 Y ⊗(BT3,9 − BT11) > 0 (sec. 4.1 y fig. 7). Fondo: µ y σ por píxel, mismo mes y misma hora, serie multianual sin nubes.
- Verdad usada: producto Ash RGB de EUMETSAT y SO2 de GOME-2 (SACS), cualitativo.
- Límite reportado: no da límite en DU ni K. Dice que con la cobertura temporal de AVHRR "no se identificaron las emisiones intermitentes y débiles" que estaban ocurriendo (sec. 4.2), y que el producto SO2 tiene "sólo una evaluación preliminar" contra GOME-2 (sec. 5). El 3 de diciembre RST_ASH no vio ceniza a las 04:20 y 04:40 por una nube mixta de hielo y SO2 (resumen y sec. 5).
- Clase: (b) para el índice de ceniza (equivale al BTD con fondo por píxel ya probado); (a) para el índice SO2 ⊗(BT8,7 − BT11) normalizado por σ, contra año tranquilo.
- ¿Funcionaría con ABI en Chillán? El índice SO2 se traslada directo a ABI (C11 8,4 µm menos C14 11,2 µm, fondo por píxel y hora de 2024 o 2025). Costo bajo: el programa ya tiene cubos de fondo de 2024 y 2025. Pero el producto sólo se mostró en una nube eruptiva grande; nada indica que vea 1 a 2 km de gas sobre un cráter nevado, y la lección S31i (nieve distinta entre años corre la BTD de día) aplica igual a la diferencia 8,4 − 11.

### Marchese et al. 2018, Remote Sensing 10:919
- DOI: 10.3390/rs10060919 (Crossref sí) | Acceso: abierto | Lectura: R (resumen vía OpenAlex) | PDF local: no (MDPI e IRIS de Basilicata rechazan la descarga automática)
- Sensor y resolución: AHI Himawari-8, 2 km IR, 10 min. | Volcán y tipo de pluma: Agung, noviembre 2017, pluma eruptiva hasta ~9,3 km s.n.m. (resumen).
- Método y bandas: primera aplicación de RST_ASH a AHI, con un "esquema de implementación ad hoc para reducir el tiempo de elaboración" (resumen); el detalle de cómo armaron µ y σ con 10 min no lo leí.
- Verdad usada: no leída.
- Límite reportado: el resumen reconoce "subestimación de la cobertura de ceniza en ciertas condiciones" y "artefactos residuales". Sin cifras leídas.
- Clase: (b) (el índice de ceniza con fondo por píxel ya se probó aquí); queda como referencia de cómo se arma el fondo RST con un imager de 10 min parecido a ABI.
- ¿Funcionaría con ABI en Chillán? Es lo más cercano a nuestro sensor, pero el caso es una erupción grande. Vale la pena conseguir el texto completo (a mano, por navegador) sólo para copiar cómo resolvieron la cantidad de cuadros de referencia por hora con 10 min, no como detector nuevo.

### Pergola et al. 2001, Annals of Geophysics 44(2)
- DOI: 10.4401/ag-3590 (Crossref sí) | Acceso: abierto | Lectura: E parcial (pp. 169 a 173, escaneadas, leídas como imagen) | PDF local: D:\goes_notas\s35\s35d\pdf\Pergola_2001_RST_volcanes.pdf
- Sensor y resolución: AVHRR 1,1 km, pasadas de 11 a 15 GMT de 1980 a 1998. | Volcán y tipo de pluma: Etna y Stromboli; incluye un evento "muy débil" del 21-12-1995, con baja emisión de ceniza o gas, dos días antes de una erupción (p. 173).
- Método y bandas: exceso de albedo normalizado SNAE = [ρ(x,y,d) − ρ'min(x,y,m)] / σ'(x,y,m) en el canal visible, SÓLO SOBRE MAR (p. 170-172). Fondo: por píxel y por mes, el mínimo de reflectancia de todas las imágenes del mes (compuesto de valor mínimo), más la media y σ de los píxeles sin nubes; luego un filtro de recorte a 3σ que se itera para sacar sombras de nubes y otros espurios (p. 172, fig. 3). Antes, un test de razón canal 1 / canal 2 separa nube meteorológica (razón ~1) de aerosol sobre mar (1,75 a 2) (p. 169).
- Verdad usada: eventos documentados en la literatura (tabla II, no leída).
- Límite reportado: cualitativo; dice que el evento débil del 21-12-1995 "fue detectado automáticamente" (p. 173). Sin cifra mínima.
- Clase: (d) no aplica a Chillán (el fondo de reflectancia depende de una superficie oscura y homogénea como el mar).
- ¿Funcionaría con ABI en Chillán? No: el SNAE necesita superficie de albedo bajo y estable; Chillán está sobre cordillera con nieve que cambia día a día. Lo rescatable es el armado del fondo (mínimo mensual por píxel más recorte iterativo a 3σ), que se podría copiar para C02 sólo sobre la parte del recorrido de la pluma que cae en valles sin nieve.

## Tema 3: fondo por píxel con ciclo diurno o filtro de Kalman en GEO (incendios y nubes)

Nota común: todos estos métodos modelan la temperatura "sin anomalía" de UN píxel a lo largo del día (ciclo diurno,
DTC) y marcan anomalía cuando la medida se aleja del modelo. Fueron hechos para anomalías POSITIVAS y grandes en 3,9 µm
(fuego). Una pluma de 1 a 2 km sobre el cráter da en cambio una anomalía chica, de signo variable según banda, y casi
del tamaño del error del propio modelo de ciclo diurno (ver Hally 2017, tabla 2).

### Hally et al. 2017, Remote Sensing 9:167
- DOI: 10.3390/rs9020167 (Crossref sí) | Acceso: abierto | Lectura: E (secs. 1 a 5, tabla 2) | PDF local: D:\goes_notas\s35\s35d\pdf\Hally_2017_ciclo_diurno_BAT_AHI.pdf (copia del repositorio de la U. de Twente)
- Sensor y resolución: AHI Himawari-8, banda 3,9 µm, 2 km, 10 min (142 cuadros por día, p. 4). | Volcán y tipo de pluma: no es volcán; fondo para incendios en Australia, noviembre 2015.
- Método y bandas: "Broad Area Training" (BAT): en vez de entrenar el ciclo diurno con la historia del mismo píxel (que se pierde con nubes), arma una curva tipo agregando bloques de 0,25° de la misma latitud por hora solar local, filtra medianas, y ajusta esa curva a las temperaturas del píxel con el método SVD robusto de Roberts y Wooster 2014 (secs. 2.2 y 2.3). Compara contra fondo por píxel (30 días) y contra fondo contextual (vecinos del mismo cuadro).
- Verdad usada: temperaturas de brillo AHI en momentos marcados como despejados por la máscara de nubes del BoM (19 916 píxeles al azar; sólo 28,9 % tuvo historia suficiente para el método por píxel, p. 9).
- Límite reportado: error RMS del fondo modelado contra la medida despejada en días con 10 o menos cuadros nublados (tabla 2, p. 10): fondo por píxel 0,78 K, BAT de 30 días 0,94 K (corrección S35d: el BAT de 10 días da 1,15 K, PDF p. 10), fondo contextual 0,33 K (la tabla sale desalineada en la extracción de texto; las tres cifras de esa fila coinciden con el texto de p. 9). Con 51 a 70 cuadros nublados el método por píxel sube a 3,25 K y con más de 70 a 10,4 K. En p. 2 recuerdan (citando a Giglio y Kendall) que 1 K de error en el fondo cambia el área de un fuego subpíxel en un factor de 100. Los autores advierten (p. 14) que el contextual "sale bien" en parte porque las nubes y el humo también afectan a los vecinos (autocorrelación espacial).
- Clase: (a) aplicable y no probado (filtros temporales tipo ciclo diurno nunca se probaron aquí), pero con (c) evidencia de límite: el ruido del fondo modelado es de 0,8 a 1 K en 3,9 µm en días buenos.
- ¿Funcionaría con ABI en Chillán? Se puede armar igual con ABI (misma cadencia de 10 min, 2 km), pero con un error de fondo de ~0,8 K por cuadro en un píxel de llanura; en cumbre nevada será peor. Para que sirva, la pluma tendría que mover la banda usada más de ~1 K en el píxel; habría que comprobarlo primero con el contraste que ya conocemos de los cuadros VOLCAT. Más útil en 3,9 µm de día (luz reflejada por la pluma, nunca probado) que en 11 µm.

### Roberts y Wooster 2014, Remote Sensing of Environment 152:392-412
- DOI: 10.1016/j.rse.2014.06.020 (Crossref sí) | Acceso: cerrado (sin copia en texto completo en el repositorio de Southampton) | Lectura: T (resumen leído sólo a través de un resultado de búsqueda; OpenAlex no trae el resumen) | PDF local: no
- Sensor y resolución: SEVIRI 3 km, 15 min, banda 3,9 µm. | Volcán y tipo de pluma: no es volcán; incendios en África, un mes de imágenes.
- Método y bandas: filtro de Kalman que mezcla un conjunto de ciclos diurnos base con las observaciones despejadas y sin fuego del píxel, para predecir su temperatura de fondo (según Hally 2017, p. 3: hasta 6 cuadros con nube o fuego de 96 permitidos para que un día entre al entrenamiento; ajuste inicial por SVD; si faltan días limpios en 30, usa una biblioteca de ciclos de zonas parecidas).
- Verdad usada: fuegos activos de MODIS.
- Límite reportado: según el resumen (no leído directo), detecta 60 % más fuegos MODIS que el algoritmo contextual FTA pero con el DOBLE de falsas alarmas, y necesita el ciclo del día completo, así que en su forma original no sirve en tiempo real. Sin cifra de anomalía mínima leída.
- Clase: (a) no probado aquí, con la advertencia del costo en falsas alarmas.
- ¿Funcionaría con ABI en Chillán? Es el método de referencia para fondo temporal en GEO, y el dato que importa es el intercambio: ganar detecciones chicas duplicó las falsas alarmas en un caso con anomalías mucho más fuertes que nuestra pluma. Costo de llevarlo a ABI: medio (cubos diarios por píxel, que ya tenemos para 2024 y 2025); conviene leer el texto completo antes, por navegador.

### van den Bergh y Frost 2009, IGARSS 2009, IV-77
- DOI: 10.1109/igarss.2009.5417370 (Crossref sí) | Acceso: cerrado | Lectura: R (resumen vía OpenAlex) | PDF local: no
- Sensor y resolución: SEVIRI. | Volcán y tipo de pluma: no es volcán; fuegos.
- Método y bandas: filtro de Kalman extendido que predice la temperatura de brillo esperada de cada píxel usando SÓLO sus observaciones anteriores (sin vecinos); umbral adaptativo sobre la diferencia observado menos predicho (resumen).
- Verdad usada: producto FIR de EUMETSAT.
- Límite reportado: "desempeño comparable al producto FIR" (resumen); sin cifras leídas.
- Clase: (a) no probado.
- ¿Funcionaría con ABI en Chillán? Es la versión más simple de fondo temporal (sólo la historia del píxel), justo la que cae con la autocorrelación de una pluma DIARIA: si la pluma está todos los días desde julio, el filtro la aprende como fondo. Habría que entrenarlo con 2024 o 2025 y congelarlo, y entonces se vuelve el mismo problema del fondo por píxel de otro año (nieve distinta, S31i).

### Milani et al. 2018, IGARSS 2018, 6879-6882
- DOI: 10.1109/igarss.2018.8517396 (Crossref sí) | Acceso: cerrado (ficha en IRIS de Sapienza sin PDF a la vista) | Lectura: R (resumen vía OpenAlex) | PDF local: no
- Sensor y resolución: SEVIRI, visible e IR. | Volcán y tipo de pluma: no es volcán; detección de "aire despejado" contra cualquier anomalía (nube) en África occidental, tres meses.
- Método y bandas: filtro de Kalman modificado sobre el ciclo diario de medidas de cada píxel en condición despejada; una medida que se aleja mucho de lo predicho es "no despejado". Da estimaciones a priori para aplicarlo en cualquier lugar (resumen).
- Verdad usada: máscara de nubes de EUMETSAT.
- Límite reportado: coincidencia de ~90 % con la máscara de EUMETSAT (resumen). No reporta anomalías débiles.
- Clase: (a) no probado.
- ¿Funcionaría con ABI en Chillán? Es el único de esta familia que no busca fuego sino "cualquier cosa en el aire", que es nuestra pregunta. Pero 90 % de acuerdo con una máscara de nubes dice que detecta nubes, no plumas subpíxel; la pluma de Chillán probablemente cae dentro del 10 % de desacuerdo. Útil como idea para separar "cielo raro" de "cielo normal" por hora, no como detector de pluma.

### Waqas et al. 2026, Atmosphere 17:851
- DOI: 10.3390/atmos17090851 (Crossref sí) | Acceso: abierto | Lectura: R (resumen vía OpenAlex; MDPI rechaza la descarga automática) | PDF local: no
- Sensor y resolución: SEVIRI 3,9 µm, 15 min, un día completo. | Volcán y tipo de pluma: no es volcán; tres incendios en el sur de Italia (2021).
- Método y bandas: Descomposición Ortogonal Propia (POD, equivalente a PCA espacio-temporal) sobre ventanas de 3x3 a 45x45 píxeles por un día; los primeros modos se llevan la variabilidad de fondo (ciclo diurno) y los modos 6, 7 y 8 concentran la anomalía del fuego. La ventana de 15x15 fue el mejor compromiso (resumen).
- Verdad usada: detecciones de RST-FIRES.
- Límite reportado: sin cifras de anomalía mínima en el resumen.
- Clase: (a) no probado (PCA nunca probado aquí).
- ¿Funcionaría con ABI en Chillán? Interesante porque separa el ciclo diurno sin modelarlo ni usar otro año: la base sale del mismo día. Una ventana de 15x15 píxeles ABI (30 km) alrededor del cráter, un día de 144 cuadros, por banda o por diferencia de bandas. Riesgo: una pluma que está TODO el día y siempre al SE entra a los primeros modos como "fondo"; funciona para anomalías que aparecen y desaparecen, como los pulsos. Costo bajo (una SVD por día).

## Tema 4: fondo compuesto, cambio temporal y PCA

### Murray et al. 2016, J. Geophys. Res. Atmos. 121 (doi 10.1002/2016JD025221)
- DOI: 10.1002/2016JD025221 (Crossref sí) | Acceso: abierto (Creative Commons, p. 1) | Lectura: E (secs. 1 a 2.4) | PDF local: D:\goes_notas\s35\s35d\pdf\Murray_2016_CSD_senales_debiles_SEVIRI.pdf (copia de White Rose)
- Sensor y resolución: SEVIRI 3 km, 15 min, de día (05 a 16 UTC). | Volcán y tipo de pluma: no es volcán; emisiones de polvo DÉBILES y transitorias en el sur de África (Makgadikgadi, Etosha, costa de Namibia), con poco contraste térmico contra el suelo (p. 2).
- Método y bandas: "clear-sky difference" (CSD). Fondo por píxel y por hora: ventana móvil de 21 días centrada en el día; se toma la TERCERA reflectancia más baja de 0,6 µm (para no caer en sombras de nubes), se guardan los días que están dentro de +12 % de ese valor y se promedian (ec. 6, p. 7). Los MISMOS días elegidos se usan para armar el fondo de todas las demás bandas (p. 8), para que el compuesto sea coherente entre bandas. Luego se resta: en visible (0,6 / 0,8 / 1,6 µm) la diferencia directa, y en IR una DOBLE diferencia (BTD instantánea menos BTD del compuesto) en 12,0 − 10,8, 3,9 − 10,8 y 8,7 − 10,8 µm (ec. 8). Se muestra como falso color, interpretado por un experto.
- Verdad usada: CALIPSO (AOD 532 nm) en un caso (fig. 5) y casos de estudio; no hay tabla de aciertos.
- Límite reportado: en p. 9 una variación de reflectancia de 0,01 entre días (que atribuyen a bruma de humo) equivale al 15 % del rango de color; el compuesto promediado subestima la BT de 10,8 µm a ciertas horas (fig. 4) y por eso usan la doble diferencia en IR. No dan umbral automático ni AOD mínimo.
- Clase: (a) aplicable y no probado (C02 contra fondo de las semanas vecinas del MISMO año, y BTD doble diferencia contra fondo de 21 días en vez de contra otro año).
- ¿Funcionaría con ABI en Chillán? Es lo más cercano a "C02 contra fondo del mismo período" que figura como nunca probado. Ventaja clave frente al fondo de 2024/2025: la nieve de la cumbre cambia de semana en semana y una ventana de 21 días la sigue (lección S31i). Riesgo: la pluma es diaria, pero su rumbo cambia; para los píxeles a sotavento la tercera más baja de 21 días debería caer en días sin pluma sobre ese píxel, no así en el píxel del cráter. Costo bajo: 21 días de C01, C02, C03, C05, C07, C11, C13, C15 a la misma hora.

### Miller et al. 2017, J. Geophys. Res. Atmos. 122 (doi 10.1002/2017JD027365)
- DOI: 10.1002/2017JD027365 (Crossref sí) | Acceso: abierto (copia en el repositorio de NOAA) | Lectura: E parcial (resumen, secs. 2, 3 (fondo) y conclusiones) | PDF local: D:\goes_notas\s35\s35d\pdf\Miller_2017_DEBRA_fondo_polvo.pdf
- Sensor y resolución: SEVIRI y AHI en el artículo; pensado para ABI (p. 4). | Volcán y tipo de pluma: no es volcán; tormentas de polvo.
- Método y bandas: DEBRA ("realce dinámico con reducción de fondo"): para cada prueba espectral (ventana partida invertida 12 − 10 µm, etc.) se calcula la señal ESPERADA en cielo despejado y se usa como mínimo de la escala, de modo que una superficie que "parece polvo" deja de dar falsa alarma. El fondo sale de la base de emisividad UW Baseline Fit (mensual, 2003-2010) más una temperatura de superficie horaria de MERRA (pp. 11-12), o de un compuesto regional de píxeles despejados. Detalle práctico (p. 11): los compuestos de diferencias de bandas se anclan al día en que la banda ventana fue la más cálida, para no mezclar bandas de días distintos.
- Verdad usada: casos de tormentas de polvo y comparación con otros productos.
- Límite reportado: la confianza alta corresponde en general a polvo ópticamente espeso, profundidad óptica visible > 1,0 (conclusiones, p. 22); los autores reconocen que DEBRA "puede perder señales débiles" cuando el fondo estimado no representa el real por error en emisividad o temperatura de superficie (p. 22).
- Clase: (b) en lo esencial (el cielo despejado modelado con GFS y modelo radiativo ya se probó aquí) y (c) evidencia de límite (τ > 1 para confianza alta).
- ¿Funcionaría con ABI en Chillán? No como detector: su propio límite (τ visible > 1) está muy por encima de una pluma subpíxel, y depende de una emisividad mensual de 2003-2010 que no sabe de la nieve de esta semana. Sí vale la regla de anclar todas las bandas del fondo al mismo día, que conviene revisar en nuestros cubos de 2024/2025.

### Naeger y Christopher 2014, Atmos. Meas. Tech. 7:581-597
- DOI: 10.5194/amt-7-581-2014 (Crossref sí) | Acceso: abierto | Lectura: E parcial (resumen, sec. 3.3, tabla 2, conclusiones) | PDF local: D:\goes_notas\s35\s35d\pdf\Naeger_2014_ceniza_SEVIRI_umbrales_temporales.pdf
- Sensor y resolución: SEVIRI 3 km, 15 min, sólo de día. | Volcán y tipo de pluma: Eyjafjallajökull, abril y mayo 2010, ceniza dispersa sobre mar y tierra.
- Método y bandas: (1) fondo de reflectancia 0,6 µm = mínimo por píxel en los 14 días previos a la MISMA hora UTC (sobre superficies brillantes, la del día con BT10,8 más cálida); un píxel es "rasgo" si |R0,6 actual − R0,6 fondo| > 1,5 % (tabla 2, p. 586). (2) Pruebas TEMPORALES: desviación estándar de tres cuadros sucesivos de 15 min centrados en el actual (σT) en 1,6 µm; la ceniza es más homogénea en el tiempo que la nube, σT1,6 < 1,5 % para todas las muestras de ceniza sobre tierra (p. 587). Usan sólo tres cuadros a propósito para no mezclar ceniza y nube (p. 587). La nieve se enmascara con NDSI y se ignora (p. 586).
- Verdad usada: MODIS, MISR y avión FAAM BAe146.
- Límite reportado: el algoritmo tiene problemas con ceniza de AOD < 0,1 sobre agua y < 0,2 sobre tierra (conclusiones, p. 595); no sirve con ángulo cenital solar > 65° (p. 586).
- Clase: (a) aplicable y no probado (fondo visible de 14 días del mismo año, y σ temporal de tres cuadros como prueba anti nube).
- ¿Funcionaría con ABI en Chillán? Parcialmente: la parte de fondo es la misma idea de Murray 2016 y es barata con C02/C03/C05. Pero dos supuestos chocan con Chillán: enmascara la nieve (que cubre el cráter casi todo el año) y su límite es AOD 0,2 sobre tierra para ceniza que llena píxeles de 3 km; nuestra pluma llena 18 a 43 % de un píxel de 2 km. La prueba σT de tres cuadros es interesante al revés: la pluma persistente sería "temporalmente suave" frente a cúmulos de cumbre.

### Hillger y Clark 2002, J. Appl. Meteor. 41:985-1001 y 41:1003-1010 (partes I y II)
- DOI: 10.1175/1520-0450(2002)041<0985:PCIAOM>2.0.CO;2 y 10.1175/1520-0450(2002)041<1003:PCIAOM>2.0.CO;2 (Crossref sí) | Acceso: abierto en AMS, pero la descarga automática fue rechazada | Lectura: R (resúmenes vía OpenAlex) | PDF local: no
- Sensor y resolución: MODIS (36 bandas); parte II simula el imager GOES de entonces. | Volcán y tipo de pluma: Popocatépetl y Cleveland, ceniza.
- Método y bandas: análisis de componentes principales ESPECTRAL de una escena (transformación por autovectores de las bandas IR). Las bandas MODIS 28 a 32 (7,3 a 12 µm), incluida la 30 de 9,7 µm, fueron las que más aportaron a separar ceniza (parte I, resumen). La parte II muestra que reemplazar 12 µm por 13,3 µm degrada la detección "especialmente de ceniza difusa" y sube los falsos positivos por nubes (resumen).
- Verdad usada: inspección visual.
- Límite reportado: los componentes útiles tienen varianza explicada y relación señal/ruido "generalmente pequeñas", pero dan buen contraste de la ceniza contra el fondo (parte I, resumen). Sin cifras de umbral.
- Clase: (a) aplicable y no probado (PCA nunca probado aquí; banda 9,6 µm de ABI, C12, tampoco).
- ¿Funcionaría con ABI en Chillán? ABI tiene casi todas las bandas que Hillger echaba de menos (6,2 / 6,9 / 7,3 / 8,4 / 9,6 / 10,3 / 11,2 / 12,3 / 13,3 µm). Un PCA de las 10 bandas IR sobre una ventana alrededor del cráter es barato, pero es visual y por escena: no da umbral ni prueba estadística, y la pluma subpíxel aportará muy poca varianza frente al relieve. Sirve para descubrir qué combinación de bandas separa la pluma en los cuadros que VOLCAT ya marcó, no como detector final.

### Hillger y Clark 2003, J. Appl. Meteor. 42:611-629
- DOI: 10.1175/1520-0450(2003)042<0611:DOIAAS>2.0.CO;2 (Crossref sí) | Acceso: abierto en AMS (descarga automática rechazada) | Lectura: R (resumen vía OpenAlex) | PDF local: no
- Sensor y resolución: imager GOES de cinco bandas. | Volcán y tipo de pluma: no es volcán; polvo, puntos calientes de incendios y humo.
- Método y bandas: imágenes de componentes principales (PCI) de las tres ventanas IR para polvo y del visible para humo; conclusión: los rasgos se ven más fácil en las PCI que en imágenes de una banda o en diferencias de dos bandas (resumen).
- Verdad usada: inspección visual.
- Límite reportado: no da cifras.
- Clase: (a) no probado.
- ¿Funcionaría con ABI en Chillán? Igual que la ficha anterior: exploración de bandas, no detector. Su conclusión de que la PCI supera a la diferencia de dos bandas es cualitativa y con nubes y humo extensos, no con algo subpíxel.

### Bley y Deneke 2013, Atmos. Meas. Tech. 6:2713-2723
- DOI: 10.5194/amt-6-2713-2013 (Crossref sí) | Acceso: abierto | Lectura: E parcial (resumen, sec. 2 y 3.1, fig. 4, tabla 2) | PDF local: D:\goes_notas\s35\s35d\pdf\Bley_2013_HRV_fondo_compuesto.pdf
- Sensor y resolución: SEVIRI HRV (visible de alta resolución, 1 km) contra canales de 3 km. | Volcán y tipo de pluma: no es volcán; nubes cúmulo chicas, SUBPÍXEL para los canales de 3 km, en Atlántico, Alpes, valle del Rin y España.
- Método y bandas: umbral sobre la reflectancia HRV RELATIVA a un compuesto de cielo despejado = mediana de todas las reflectancias despejadas de 16 días por píxel y hora (sec. 3.1, p. 2717; la mediana en vez del promedio para no arrastrar nubes chicas no detectadas). Umbral adaptado por región.
- Verdad usada: máscara de nubes de EUMETSAT (3 km) como referencia de consistencia.
- Límite reportado: espesor óptico mínimo detectable, calculado con un modelo de albedo de Lacis y Hansen (ecs. 1 y 2, fig. 4): 0,88 sobre el Atlántico y 2,62 a 2,95 sobre tierra (Alpes, Rin, España) en verano (p. 2716). Con reflectancia de fondo sobre 0,25 "es muy difícil" detectar nubes, y sobre 0,35 "no se puede derivar una máscara precisa" (p. 2716). En el resumen: 0,8 sobre mar y 2 sobre tierra.
- Clase: (c) evidencia de límite físico (para C02 contra fondo compuesto); el método en sí, (a) no probado.
- ¿Funcionaría con ABI en Chillán? Es la mejor cifra encontrada para la pregunta "¿ve el visible de alta resolución algo tenue contra un fondo compuesto?": sobre tierra hace falta espesor óptico de ~2 a 3 para que se vea, y sobre superficies con reflectancia de fondo > 0,35 no funciona. La cumbre nevada de Chillán está muy por encima de 0,35 en C02. Sólo quedaría el tramo de la pluma que pasa sobre valles oscuros y sin nieve, y aun ahí una pluma de gas con algo de ceniza difícilmente llega a espesor 2. Costo de probarlo: bajo, pero lo esperable por física es que no alcance.

## Tema 5: SO2 y vapor con 7,3 / 8,5-8,7 µm en GEO

### Dozzo et al. 2026, Bulletin of Volcanology 88:114
- DOI: 10.1007/s00445-026-02036-x (Crossref sí) | Acceso: abierto (licencia Creative Commons según Crossref) | Lectura: E parcial (resumen, métodos de máscara y flujo, resultados de error, límite de detección) | PDF local: D:\goes_notas\s35\s35d\pdf\Dozzo_2026_SO2_SEVIRI_IA_Etna.pdf
- Sensor y resolución: SEVIRI 3 km, 5 a 15 min, 11 canales (0,6 / 0,8 / 1,6 / 3,9 / 6,2 / 7,3 / 8,7 / 9,7 / 10,8 / 12,0 / 13,4 µm, p. 12). | Volcán y tipo de pluma: Etna, volcán de conducto abierto con DESGASIFICACIÓN PERSISTENTE más paroxismos; días de 2021 con emisión pasiva sostenida y episodios explosivos (p. 9).
- Método y bandas: (1) máscara de pluma por escena con un índice (BT10,8 − BT12,0) + ½(BT8,7 − BT10,8) (ec. 3, p. 5), suavizado gaussiano de 1 píxel y umbral automático de Otsu (por escena, sin fondo de otro día); el ½ se eligió comparando con contornos hechos a mano. (2) Un perceptrón multicapa (128 y 64 neuronas) aprende a dar la columna de SO2 de TROPOMI a partir de los 11 canales SEVIRI. (3) Para el flujo, el fondo de SO2 de cada imagen es la mediana de los píxeles positivos, y la pluma es lo que supera mediana + 2σ de la escena (p. 9).
- Verdad usada: TROPOMI (entrenamiento) y flujos de la red de cámaras UV del INGV-OE a ~3 km de los cráteres (p. 10).
- Límite reportado: límite de detección "alrededor de 0,04 DU", estimado de la variabilidad del fondo PREDICHO por la red (p. 10); es ruido del modelo, no un límite físico comprobado. R² píxel a píxel contra TROPOMI de ~0,8, entre 0,75 (14-07-2021) y 0,86 (28-02-2021) (p. 9); contra cámaras UV, R² 0,51 y 0,47 en dos fechas, sesgo 1397 t/d y RMSE 2061 t/d el 24-12-2018 sin la fase de fuente de lava (p. 12); los autores reconocen "la dificultad de separar señales débiles de SO2 de nubes, ceniza y vapor" (p. 10). El rango de flujos comparado es de miles de t/d.
- Clase: (a) aplicable y no probado (aprendizaje automático con bandas IR, entrenado con verdad polar, nunca probado aquí); el índice de máscara es (b) (variante del tri-espectral ya probado).
- ¿Funcionaría con ABI en Chillán? Es el único trabajo encontrado que aplica GEO a desgasificación persistente y lo valida contra suelo. Pero el Etna emite miles de t/d de SO2 y su pluma es mucho más ancha que un píxel; nada asegura que una red así vea Chillán. Llevarlo a ABI cuesta bastante (colocar TROPOMI con ABI por meses, entrenar) y depende de que TROPOMI vea a Chillán con algo más que su ruido; antes de eso, mirar si TROPOMI mismo detecta Chillán en los días de VOLCAT (eso es verdad polar, permitida).

### Prata y Kerkmann 2007, Geophys. Res. Lett. 34 (número de artículo sin verificar)
- DOI: 10.1029/2006GL028691 (Crossref sí) | Acceso: cerrado en Wiley (no se pudo leer) | Lectura: R (resumen vía OpenAlex); el método de fondo, sólo T (descrito por otros autores en un resultado de búsqueda: "suponiendo una correlación lineal con otra banda") | PDF local: no
- Sensor y resolución: SEVIRI 3 km, 15 min. | Volcán y tipo de pluma: Karthala (Comoras), noviembre 2005: nube de SO2 alta (~12 km), ceniza a ~8 km y una pluma de SO2 en la capa límite (< 3 km) (resumen).
- Método y bandas: recuperación simultánea de ceniza (11/12 µm) y SO2 (7,3 µm, y 8,7 µm) cada 15 min. El fondo sin SO2 en 7,3 µm se estimaría por correlación lineal con otra banda (no leído en el original).
- Verdad usada: no leída.
- Límite reportado: masa de SO2 de la capa límite 0,009 ± 0,01 Tg (S) (resumen): el error es del mismo tamaño que el valor, o sea que la pluma baja quedó en el borde de lo detectable aun en una erupción.
- Clase: (c) evidencia de límite (el SO2 bajo en IR GEO queda en el ruido); el método de regresión entre bandas, (a) sin leer.
- ¿Funcionaría con ABI en Chillán? La cifra del resumen es la advertencia útil: con una erupción entera detrás, el SO2 bajo dio un valor con 100 % de error. Para Chillán (pluma a ~4 a 5 km s.n.m. por cumbre de 3,2 km) el 7,3 µm queda en el límite de su función de peso (ver Thomas y Prata 2011). Vale leer el original (por navegador) sólo para copiar cómo arman la regresión entre bandas por escena.

### Thomas y Prata 2011, Atmos. Chem. Phys. 11:6871-6880
- DOI: 10.5194/acp-11-6871-2011 (Crossref sí) | Acceso: abierto | Lectura: E parcial (sec. 2.1 y 2.2, p. 6873) | PDF local: D:\goes_notas\s35\s35d\pdf\Thomas_2011_SO2_SEVIRI_73.pdf
- Sensor y resolución: SEVIRI (ceniza) y AIRS (SO2 en 7,3 µm; polar, citado aquí sólo por la física de la banda). | Volcán y tipo de pluma: Eyjafjallajökull 2010.
- Método y bandas: ceniza por BTD 11/12 µm en SEVIRI cada 15 min; SO2 por la banda de 7,3 µm de AIRS (Prata y Bernardo 2007).
- Verdad usada: OMI, GOME-2, IASI, CALIOP.
- Límite reportado: límite de detección de la ceniza SEVIRI ~0,5 g m⁻² (~0,001 g m⁻³ para una nube de 500 m de espesor), precisión de masa ±50 % (p. 6873). Para SO2 en 7,3 µm: errores de ±3 a ±6 DU según el vapor, recuperación restringida a nubes "sobre la troposfera húmeda (ca. 3 km)", límite de detección ~5 DU (p. 6873).
- Clase: (c) evidencia de límite físico.
- ¿Funcionaría con ABI en Chillán? No es un método nuevo; es el dato de cuánto ve la banda de 7,3 µm (C10 de ABI): sólo SO2 sobre ~3 km y de varios DU. La pluma de Chillán está apenas sobre ese límite en altura (~4 a 5 km s.n.m.) y, por su ancho subpíxel, diluida en el píxel de 2 km. Refuerza que 7,3 µm sirve para Chillán sólo si la columna dentro del píxel supera varios DU, cosa que habría que comprobar con TROPOMI en un día de VOLCAT.

## Buscado y no encontrado

Consultas exactas usadas (Crossref query.bibliographic salvo indicación; Semantic Scholar respondió 429 desde el
primer pedido y no se usó; OpenAlex para resúmenes y copias en repositorios):
- "volcanic plume removal VPR SO2 ash retrieval SEVIRI Etna Pugnaghi"; "simplified approach simultaneous retrieval SO2
  ash tropospheric volcanic clouds Etna"; "real time retrieval volcanic cloud particles SO2 improved simplified
  approach": encontrados Pugnaghi 2013 y 2016 y Guerrieri 2015 (JVGR 291:63, VPR con SEVIRI; cerrado, sin resumen en
  OpenAlex, NO fichado). No se encontró ninguna aplicación de VPR sobre tierra montañosa ni con plumas de desgasificación.
- "Robust Satellite Techniques volcanic ash SEVIRI"; "improving volcanic ash cloud detection robust satellite
  technique Pergola"; "ash cloud detection RST AVHRR Marchese Pergola Tramutoli"; "RST volcanic SO2 detection SEVIRI
  Tramutoli"; "RST SO2 Himawari AHI volcanic"; "Robust Satellite Techniques Himawari volcanic ash Raung"; WebSearch
  "Robust Satellite Techniques RST GOES-16 ABI OR GOES-R volcanic ash OR SO2 Marchese Falconieri Pergola": NO hay
  aplicación de RST a ABI; con AHI sólo Marchese 2018 (Agung). Pergola 2004 (RSE 90:1), Marchese 2011 y Piscini 2011
  (GNHR 2:247 y 2:263) existen pero no se pudieron leer (cerrado o descarga rechazada por Taylor & Francis); el resumen
  de Piscini 2011 dice que RST_ASH y BTD con corrección de vapor mejoran la detección "especialmente con baja carga de
  ceniza", sin cifras.
- "Kalman filter geostationary active fire detection multi-temporal Roberts Wooster"; "diurnal temperature cycle model
  geostationary fire detection Hally Wallace Reinke Jones"; "multi-temporal approach fire detection MSG van den Bergh
  Frost"; "Himawari-8 active fire detection diurnal temperature cycle broad area Wickramasinghe": Hally 2018 (RS
  10:1368, fondo contextual en AHI; recomienda >= 65 % de vecinos válidos y ventana no mayor de 5x5, según resumen) y
  Hally et al. 2018 (IJDE 12:1030-1045, doi 10.1080/17538947.2018.1497099; detecta anomalía en hasta 99 % de los fuegos LEO, según resumen) quedaron sin ficha por no aportar a plumas;
  Xu 2021 (SRS 3:100016, FTA en ABI) es contextual, no temporal. No se encontró ningún trabajo de filtro de Kalman o
  ciclo diurno aplicado a plumas volcánicas o a SO2 en GEO.
- "principal component image analysis MODIS volcanic ash Hillger Clark"; "principal component analysis geostationary
  volcanic ash plume detection time series"; "proper orthogonal decomposition wildfire SEVIRI": no se encontró PCA
  TEMPORAL por píxel aplicado a plumas volcánicas en GEO; Li 2014 (Comput. Electr. Eng. 40:204, PCA para ceniza) no
  se revisó.
- "optical flow volcanic plume geostationary satellite tracking"; "temporal median background subtraction geostationary
  smoke plume detection"; "time series decomposition per pixel geostationary anomaly detection plume"; "smoke plume
  detection GOES-16 ABI temporal information background"; "small volcanic plume detection geostationary multitemporal
  statistics weak emissions"; WebSearch "geostationary per-pixel temporal anomaly detection volcanic plume degassing
  time series background subtraction SEVIRI OR Himawari OR ABI weak plume": no se encontró flujo óptico, mediana móvil
  ni descomposición de serie temporal aplicada a plumas volcánicas chicas en GEO; lo más cercano son los trabajos de
  polvo (Murray 2016, Ashpole y Washington 2012, doi 10.1029/2011JD016845, este último sin leer).
- "simultaneous retrieval volcanic ash SO2 MSG SEVIRI Prata Kerkmann"; "SO2 detection Himawari-8 AHI 8.6 micron
  brightness temperature volcanic"; "GK-2A AMI volcanic SO2 detection"; "volcanic SO2 7.3 micron geostationary
  regression clear-sky radiance estimate"; "SEVIRI water vapour channels 6.2 7.3 volcanic plume detection lower
  troposphere"; WebSearch "GOES ABI 8.4 µm 7.3 µm SO2 detection tropospheric degassing plume Kilauea OR Masaya OR
  Popocatepetl brightness temperature difference background normalization" y "Himawari-8 AHI SO2 detection low altitude
  passive degassing 7.3 µm 8.6 µm sensitivity detection limit DU": no se encontró ningún trabajo GEO con 6,2 / 6,9 µm
  para plumas bajas, ni con AMI (GK-2A) para SO2 volcánico, ni un límite de detección en DU publicado para AHI o ABI.
  Doutriaux-Boucher y Dubuisson 2009 (Atmos. Res. 92:69, interpolación de la banda de 7,3 µm a partir de otras dos)
  existe pero está cerrado y sin resumen en OpenAlex. Ackerman et al. 2008 (JGR 113, sondeador GOES y SO2) es del grupo
  SSEC/CIMSS ya cubierto.
- Descargas rechazadas o bloqueadas (no se insistió): MDPI (Marchese 2018 y 2019, Waqas 2026, Hally 2018), Taylor &
  Francis (Marchese 2011, Piscini 2011), AMS (Hillger y Clark 2002 y 2003), Wiley (Prata y Kerkmann 2007), IRIS de
  Basilicata y de UniPA. Marchese 2019 se leyó completo en Europe PMC (PMC6427348).
