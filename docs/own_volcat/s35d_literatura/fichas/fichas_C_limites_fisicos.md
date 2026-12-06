# Fichas frontera C: límites físicos de detección de plumas tenues y bajas (IR/VIS, 1 a 3 km)

Agente C, S35d, 06-12-2026. Completo: 14 fichas, síntesis y "Buscado y no encontrado" al final.

Caso de referencia para la traducción (cálculo del agente, no del paper): pluma que llena 20 a 40 % de un
píxel de 2 km, tope a 1 a 2 km sobre una cumbre de 3,2 km (tope 4,2 a 5,2 km s.n.m.), superficie nevada,
emisividad efectiva de la pluma ε de 0,1 a 0,2.

## Cálculo base del agente para traducir límites (vale para todas las fichas)

Esto es cálculo mío, aproximación de capa delgada, no sale de ningún paper:
- Emisividad efectiva del píxel a 11 µm: ε_px = f·ε, con f = 0,2 a 0,4 y ε = 0,1 a 0,2, da ε_px = 0,02 a 0,08.
- En capa delgada, ε12 ≈ β·ε11 con β ≈ 0,7 a 0,8 para ceniza andesítica de radio efectivo 2 a 4 µm (orden de
  magnitud del propio programa; no es cifra de estas fichas). La diferencia de emisividad entre canales queda en
  0,004 a 0,024.
- Contraste térmico pluma contra cumbre: con gradiente de 6,5 K/km y tope a 1 a 2 km sobre la cumbre, la pluma
  está 6,5 a 13 K más fría que el aire de la cumbre; sobre nieve con inversión nocturna el contraste puede ser
  menor o incluso invertido.
- Señal BTD esperada ≈ −(ε11 − ε12)·ΔT ≈ −0,03 a −0,3 K. Ruido ABI (NEdT ~0,1 K por canal) y, sobre todo, la
  variabilidad natural de la BTD de cielo despejado (del orden de 1 K en terreno nevado y con humedad) quedan por
  encima. Esta es la escala contra la que se comparan los límites publicados abajo.

## Fichas

### Kylling et al. 2015, Atmos. Meas. Tech. 8:1935-1949
- DOI: 10.5194/amt-8-1935-2015 (Crossref sí) | Acceso: abierto (CC BY 3.0) | Lectura: E (secciones 3 a 5) | PDF local: D:\goes_notas\s35\s35d\pdf\Kylling_2015_nubes_ceniza.pdf
- Sensor y resolución: SEVIRI simulado (3 km en el nadir, mayor en Islandia) con modelo radiativo 3D (MYSTIC/libRadtran) | Volcán y tipo de pluma: Eyjafjallajökull 2010 (ceniza efectiva ~6 km) y Grímsvötn 2011 (ceniza efectiva a 2 a 3 km, salvo el 22-05), campos de ceniza de FLEXPART, nubes de ECMWF.
- Método y bandas: BTD 10,8-12,0 µm (absorción inversa) más retrieval de masa; simulación con y sin nubes de agua y hielo.
- Verdad usada: el propio campo FLEXPART (experimento sintético, verdad conocida por construcción).
- Límite reportado: con ceniza > 0,2 g/m2 (umbral de "baja contaminación", 0,2 mg/m3 en 1 km de espesor), sólo 14,6 % (nublado) y 22,1 % (despejado) de los píxeles se detectan en Eyjafjallajökull; con > 1,0 g/m2, 54,7 % y 74,7 % (p. 1941, sección 4.1). En Grímsvötn, pluma BAJA de 2 a 3 km: 3,6 % (nublado) y 10,0 % (despejado) sobre 0,2 g/m2, y 4,8 % y 15,1 % sobre 1,0 g/m2 (p. 1944). Los píxeles perdidos están "a menos de 4 km de altura o con carga menor a 0,5 g/m2" (p. 1944, Fig. 15). Discusión (p. 1944): la detección depende de la diferencia de temperatura superficie contra nube y la pluma baja se pierde por poco contraste y mezcla con nubes bajas. Nubes de agua y hielo quitan 6 a 12 % de los píxeles en promedio y hasta 40 % en escenas individuales (resumen).
- Clase: (c) evidencia de límite físico.
- ¿Funcionaría en Chillán? Es el resultado más directo contra nosotros: aun en simulación perfecta y sin nubes, una pluma de ceniza a 2 a 3 km se detecta en 10 a 15 % de los píxeles con carga real. Nuestra pluma es aún más baja respecto de la superficie (1 a 2 km sobre una cumbre a 3,2 km) y llena 20 a 40 % del píxel; por mi cálculo base cae por debajo del límite de la BTD.

### Stevenson et al. 2015, Atmos. Meas. Tech. 8:2069-2091
- DOI: 10.5194/amt-8-2069-2015 (Crossref sí) | Acceso: abierto (CC BY 3.0) | Lectura: E (secciones 4 y 5) | PDF local: D:\goes_notas\s35\s35d\pdf\Stevenson_2015_granos_grandes.pdf
- Sensor y resolución: SEVIRI simulado con RTTOV-11 y retrieval operativo del Met Office (Francis 2012) | Volcán y tipo de pluma: nubes de Eyjafjallajökull 2010 modeladas con NAME (12 escenas), distales y semitransparentes.
- Método y bandas: BTD 10,8-12,0 µm; se varía la mediana de masa de la distribución de tamaños (lognormal, σ = 2,0) de 0,5 a 32 µm.
- Verdad usada: campo NAME (sintético).
- Límite reportado: con Mie y andesita, una partícula aislada da BTD negativa sólo si su radio es < ~6 µm, más fuerte bajo 3 µm (p. 2081, Fig. 7). Una distribución con σ = 2 da BTD negativa débil hasta mediana de masa de 21,5 µm (reff = 16,5 µm); la sensibilidad es baja sobre 6 µm de mediana (p. 2081). La fracción de píxeles bien identificados cae ~5 % por cada µm de aumento de la mediana de masa (p. 2083, Fig. 11). El corte de 0,2 g/m2 se usa porque Prata y Prata (2012) lo sugieren como límite de sensibilidad del BTD (p. 2083). En plumas reales, mucho vapor da BTD positiva y las inversiones sobre terreno con hielo dan BTD negativa (p. 2085, citando Prata et al. 2001).
- Clase: (c) evidencia de límite físico.
- ¿Funcionaría en Chillán? Cerca del cráter la ceniza es más gruesa que en las nubes distales, y la parte gruesa no aporta BTD negativa: la fracción "activa" de la masa sería pequeña. Además, la inversión sobre nieve produce BTD negativa falsa justo en nuestra cumbre. Ambos efectos van contra un detector BTD en Chillán.

### Corradini, Merucci y Prata 2009, Atmos. Meas. Tech. 2:177-191
- DOI: 10.5194/amt-2-177-2009 (Crossref sí) | Acceso: abierto (CC BY 3.0) | Lectura: E (secciones 3 y 6) | PDF local: D:\goes_notas\s35\s35d\pdf\Corradini_2009_SO2_ceniza.pdf
- Sensor y resolución: MODIS (1 km) y SEVIRI (3 km) | Volcán y tipo de pluma: Etna 24-11-2006, pluma de SO2 y ceniza troposférica (simulaciones con tope a 5 km y 1 km de espesor).
- Método y bandas: SO2 por mínimos cuadrados a 7,3 y 8,7 µm con tablas MODTRAN; ceniza por BTD 11-12 µm; corrección de la ceniza sobre el SO2.
- Verdad usada: comparación cruzada MODIS, SEVIRI, AIRS.
- Límite reportado: la banda de 7,3 µm "se usa en general cuando la pluma sube sobre 3 a 4 km", por encima de la mayor parte del vapor; la de 8,7 µm sirve en la troposfera baja (pp. 179-180, sección 3.1). En el caso troposférico de Etna, MODIS 7,3 µm dio 1017 t de SO2 y 8,7 µm dio 22 660 t: el vapor tapa la señal a 7,3 µm y la subestima fuertemente; incertidumbre 40 % a 7,3 µm contra 3 % a 8,7 µm (pp. 183-184, sección 6.2 y Tabla 2). La ceniza con reff 1 a 10 µm baja la radiancia en todo el IR y hace sobreestimar el SO2 si no se corrige (resumen).
- Clase: (c) evidencia de límite físico (para la banda 7,3 µm en plumas bajas).
- ¿Funcionaría en Chillán? Nuestra pluma tiene tope a 4,2 a 5,2 km s.n.m., en el borde inferior del rango útil de 7,3 µm y con poca columna de SO2: la 7,3 µm (C10 de ABI) queda casi ciega. La 8,7 µm (C11, ya probada como 8,4) es la única banda de SO2 con chance, pero su señal también depende del contraste térmico, que es bajo sobre la cumbre.

### Piontek et al. 2021b, Remote Sensing 13:3128 (VACOS, parte 2: validación)
- DOI: 10.3390/rs13163128 (Crossref sí) | Acceso: abierto (CC BY) | Lectura: E (resumen y secciones 2.2 y 2.3) | PDF local: D:\goes_notas\s35\s35d\pdf\Piontek_2021_VACOS_2_validacion.pdf (copia del repositorio DLR elib 144549; MDPI bloqueó la descarga directa)
- Sensor y resolución: SEVIRI (3 km), redes neuronales entrenadas con transferencia radiativa 1D | Volcán y tipo de pluma: datos simulados más Eyjafjallajökull 2010 y Puyehue-Cordón Caulle 2011 (nube distal sobre el Atlántico); nubes de ceniza con tope de hasta 18 km.
- Método y bandas: bandera binaria de ceniza más profundidad óptica a 10,8 µm, altura de tope y radio efectivo (VACOS, sucesor de VADUGS).
- Verdad usada: datos simulados, CALIOP, lidar e in situ de aviones DLR y FAAM, ensambles de dispersión.
- Límite reportado: conversión que usan: τ(10,8 µm) = 0,04 equivale a 0,2 g/m2 con coeficiente de extinción másica de 200 m2/kg (pp. 9-10, sección 2.3). Con carga > 0,2 g/m2 la probabilidad de detección es 70 a más de 90 % con falsas alarmas de 0,3 a 3 % (resumen). Con BTD(12-10,8) > 1,58 K la POD es ~70 %; para τ < 0,5 y τ < 0,2 la POD "es mucho menor" mientras la falsa alarma sigue alta (pp. 9-10, Fig. 5). Con la red y τ_umbral = 0,04: POD 98,7 % (todo), 95,4 % (τ < 0,5), 86,8 % (τ < 0,2) con 1 % de falsa alarma (pp. 9-10). OJO: el conjunto simulado sólo incluye muestras de ceniza con BTD(10,8-12) < 0 (pp. 9-10), así que la POD está inflada para nubes que no dan BTD negativa. Error de masa ~40 % sólo para τ ≥ 0,1 (0,3 a 0,7 g/m2); error de altura hasta 10 % sólo sobre 5 km; el error crece al bajar el espesor y la altura del tope (resumen). Superficies de hielo y nieve "pueden introducir errores" por su emisividad (p. 9).
- Clase: (c) evidencia de límite físico (umbral de 0,2 g/m2 y τ 0,04 a 0,1 como piso de cuantificación).
- ¿Funcionaría en Chillán? Traducción mía: con ε = 0,1 a 0,2 dentro de la pluma, τ_abs ≈ 0,1 a 0,22; promediado en el píxel con 20 a 40 % de llenado da τ_px ≈ 0,02 a 0,09, o sea 0,1 a 0,45 g/m2 con 200 m2/kg. Queda en el borde del umbral de 0,2 g/m2 y bajo τ = 0,1, donde ni la red con entrenamiento a medida cuantifica bien, y con tope bajo 5 km sobre nieve, fuera de su dominio validado.

### Western, Watson y Francis 2015, Bulletin of Volcanology 77:67
- DOI: 10.1007/s00445-015-0950-y (Crossref sí) | Acceso: abierto (CC BY) | Lectura: E (secciones de método y Tabla 4) | PDF local: D:\goes_notas\s35\s35d\pdf\Western_2015_incertidumbre_BTD.pdf
- Sensor y resolución: SEVIRI (3 km) | Volcán y tipo de pluma: Eyjafjallajökull, nubes del 6 y 13-05-2010.
- Método y bandas: detección por BTD(10,8-12,0) < −1,5 K y retrieval de Wen y Rose con tabla de búsqueda; sensibilidad a índice de refracción, temperatura de superficie y de tope, densidad y ancho de la distribución de tamaños.
- Verdad usada: mediciones in situ de tamaños (aviones) para acotar los parámetros.
- Límite reportado: los autores dicen que el umbral de −1,5 K "probablemente detecta algunos falsos positivos y deja de detectar muchos más", y que una BTD más negativa no implica más ceniza, así que nubes ópticamente delgadas y opacas pueden quedar sin identificar (p. 3). El ancho de la distribución (σg 1,8 a 2,5) es la mayor incertidumbre de la masa (sesgo hasta +51,5 %); un error de 1σ en la temperatura de superficie da sesgo de masa hasta 17,8 % y tope 2,5 km más alto hasta −32,8 % (Tabla 4, p. 9). No da un límite de detección en g/m2.
- Clase: (c) evidencia de límite físico (secundaria: incertidumbre, no detección).
- ¿Funcionaría en Chillán? Indica que, aun detectada, la cantidad sería poco cuantificable: con poco contraste el error relativo de la temperatura de superficie pesa más, y sobre nieve esa temperatura es justo lo que peor conocemos.

### Simpson et al. 2000, Remote Sens. Environ. 72:191-217, con el comentario de Prata et al. 2001, Remote Sens. Environ. 78:341-346 y la respuesta de Simpson et al. 2001, 78:347-357
- DOI: 10.1016/S0034-4257(99)00103-0; comentario 10.1016/S0034-4257(01)00231-0; respuesta 10.1016/S0034-4257(01)00230-9 (Crossref sí, los tres) | Acceso: cerrado (el comentario tiene copia web en geo.mtu.edu/volcanoes/Simpsondebacle/simpson.html) | Lectura: R para Simpson 2000 (resumen por índices secundarios); comentario leído por extracción automática de la copia web (equivale a E parcial, sin números de página) | PDF local: no
- Sensor y resolución: AVHRR y GOES (1 a 4 km) | Volcán y tipo de pluma: seis erupciones (Soufrière Hills, Crater Peak/Spurr, Augustine, Ruapehu, Popocatépetl, Rabaul) con humedad y magma variados.
- Método y bandas: BTD T4-T5 (11-12 µm) con umbral.
- Verdad usada: avisos, observación y nube identificada por analistas.
- Límite reportado: Simpson et al. concluyen que la técnica "no es uniformemente efectiva" y puede confundir nubes meteorológicas con ceniza; su respuesta dice que T4-T5 subdetecta ceniza y da muchas falsas alarmas. Según el comentario, Simpson reportó hasta 99 % de clasificación falsa en Soufrière Hills (agua precipitable 4,8 ± 0,5 cm) y fallas de 3 a 89,3 % en Spurr (0,64 cm). Prata et al. aceptan las condiciones de falla: inversiones fuertes de temperatura y humedad en superficie; de noche sobre tierra despejada y sobre nieve "se espera que T4-T5 sea negativa" (falso positivo); suelos con mucho cuarzo; superficies muy frías (< 220 K); partículas cubiertas de hielo dan T4-T5 positiva (Rabaul).
- Clase: (c) evidencia de límite físico (condiciones de falla documentadas).
- ¿Funcionaría en Chillán? Las dos condiciones de falla que ambos bandos aceptan, inversión de noche sobre nieve (BTD negativa sin ceniza) y vapor abundante (BTD positiva con ceniza), son exactamente las de nuestra cumbre nevada con pluma de vapor y algo de ceniza. Coincide con lo que el programa midió (noche dispara sin pluma, mañanas sin firma).

### Liu et al. 2026, Atmos. Chem. Phys. 26:16741-16764
- DOI: 10.5194/acp-26-16741-2026 (Crossref sí) | Acceso: abierto | Lectura: E (secciones 1, 3 y 4.1) | PDF local: D:\goes_notas\s35\s35d\pdf\Liu_2026_Kanlaon_SO2_GEO.pdf
- Sensor y resolución: FY-4B/GIIRS (sondeador hiperespectral geoestacionario, píxel de ~12 km según el texto) más LEO (IASI, CrIS, HIRAS, TROPOMI) | Volcán y tipo de pluma: Kanlaon (Filipinas), erupción moderada del 03-06-2024, SO2 a 10 a 15 km.
- Método y bandas: espectro de 1000 a 1131 cm-1 (banda ν1 del SO2, ~8,7 µm) con estimación óptima e índice HRI.
- Verdad usada: comparación cruzada con TROPOMI, IASI y CrIS.
- Límite reportado: las cámaras GEO multiespectrales (SEVIRI, GOES) dependen de canales anchos, con "límites de detección altos" e interferencia fuerte de vapor y ceniza; SEVIRI tiene errores por píxel de hasta ±10 DU (p. 16742, citando trabajos previos). Límite teórico de GIIRS: 3 DU para pluma a 10 km (resumen; Fig. 3, p. 16748). Límite empírico 2σ sobre 15 000 píxeles sin SO2: ~4 DU si se supone pluma a 15 km y ~6 DU a 10 km, "por menor contraste térmico y señal a ruido en altitudes más bajas" (p. 16750). Ceniza con AOD 0,1 y 0,5 a 10 µm sobre o junto al SO2 atenúa la señal 9,5 % y 39,3 %; ceniza bajo el SO2 reduce el contraste (p. 16748). La precisión mejora con la temperatura de superficie (contraste) (p. 16748, Fig. S2).
- Clase: (c) evidencia de límite físico.
- ¿Funcionaría en Chillán? Hasta un sondeador GEO hiperespectral necesita ~4 a 6 DU con la pluma a 10 a 15 km; el límite sube al bajar la pluma. Una banda ancha de ABI (C11 8,4 µm) sobre pluma a 4 a 5 km s.n.m. y sobre nieve fría estaría muy por encima de esos límites; no hay medición publicada del SO2 de Chillán aquí para comparar (no la invento).

### Bauduin et al. 2016, Atmos. Meas. Tech. 9:721-740
- DOI: 10.5194/amt-9-721-2016 (Crossref sí) | Acceso: abierto (CC BY 3.0) | Lectura: E (resumen, secciones 2.3) | PDF local: D:\goes_notas\s35\s35d\pdf\Bauduin_2016_SO2_superficie_IASI.pdf
- Sensor y resolución: IASI (polar, 12 km en nadir, ruido 0,2 K) | Volcán y tipo de pluma: SO2 de 0 a 4 km sobre el suelo, antropogénico y desgasificación volcánica.
- Método y bandas: índice HRI en la banda ν3 (1300 a 1410 cm-1, 7,3 µm) y tablas con contraste térmico (−30 a +40 K) y columna de agua.
- Verdad usada: otro retrieval iterativo y OMI.
- Límite reportado: los instrumentos TIR tienen "poca sensibilidad a la capa límite" por el bajo contraste térmico superficie contra aire (resumen). Con contraste y humedad favorables IASI ve hasta el suelo, pero con contraste bajo o mucha agua "se vuelve insensible a la parte baja de la capa de 0 a 4 km" (p. 723). El signo de la señal sigue al del contraste: con contraste negativo (inversión) las líneas de SO2 pasan a emisión y la señal cambia de signo (p. 724, Fig. 2). Después del contraste, la humedad es el parámetro que más decide (resumen).
- Clase: (c) evidencia de límite físico (sensor polar, física general del TIR).
- ¿Funcionaría en Chillán? Física aplicable a cualquier TIR: una capa a 1 a 2 km sobre nieve fría tiene contraste cercano a cero o negativo, y con contraste cero la señal de SO2 (y de ceniza) desaparece o cambia de signo entre el día y la noche. Un detector con umbral de signo fijo no puede funcionar a toda hora.

### Naeger y Christopher 2014, Atmos. Meas. Tech. 7:581-597
- DOI: 10.5194/amt-7-581-2014 (Crossref sí) | Acceso: abierto (CC BY 3.0) | Lectura: R más secciones 1 y 2 | PDF local: D:\goes_notas\s35\s35d\pdf\Naeger_2014_ceniza_SEVIRI_umbrales_temporales.pdf (mismo archivo, bajado también por otro agente; borré mi duplicado)
- Sensor y resolución: SEVIRI de día (3 km, visible 0,6 µm y 1,6 µm más IR), 15 min | Volcán y tipo de pluma: Eyjafjallajökull, nube distal del 14-04 al 17-05-2010.
- Método y bandas: umbrales espectrales, espaciales y TEMPORALES (variación entre cuadros) con siete canales, de día.
- Verdad usada: avión FAAM BAe146 (AOD medido), MODIS y MISR.
- Límite reportado: el algoritmo sigue la ceniza sólo con ángulo cenital solar menor a ~65°; según el avión detecta "casi todas" las zonas con ceniza cuando AOD > 0,2, con mayor incertidumbre cuando AOD < 0,1 sobre agua y < 0,2 sobre tierra (resumen, p. 581). En la introducción recuerdan que mucho vapor enmascara la BTD negativa y que se ha sugerido 0,2 g/m2 como carga mínima detectable con corrección de vapor (p. 582).
- Clase: (c) evidencia de límite físico (piso en AOD visible, de día).
- ¿Funcionaría en Chillán? Con C02 de 0,5 km el llenado subpíxel mejora (la pluma de ~8 km ocupa varios píxeles enteros), pero el fondo es nieve, más brillante que "tierra", donde ya el límite es AOD ~0,2; sobre nieve el contraste de una pluma blanquecina es aún menor. No conozco el AOD visible de la pluma de Chillán (no lo invento); sólo con AOD > 0,2 en el píxel tendría chance de día y con sol alto.

### Ellrod, Connell y Hillger 2003, J. Geophys. Res. 108(D12):4356
- DOI: 10.1029/2002JD002802 (Crossref sí) | Acceso: copia pública en el servidor RAMMB/CIRA (ramsdis.cira.colostate.edu/rammb/resources/docs/JGRatm_ash.pdf); licencia AGU, por eso no la guardé en la carpeta de PDF | Lectura: E (secciones 1 y 2) | PDF local: no (sólo copia temporal en la carpeta de trabajo del agente)
- Sensor y resolución: GOES-8/10 imager (4 km IR) | Volcán y tipo de pluma: dos casos GOES de nubes de ceniza (detalle no anotado).
- Método y bandas: producto de tres bandas: BTD 12-10,7 µm más BTD 3,9-10,7 µm escaladas (TVAP).
- Verdad usada: perfiles de brillo y tasa de píxeles falsos contra escenas analizadas.
- Límite reportado: "un fondo frío (terreno cubierto de nieve y hielo, u océano frío) puede anular el uso efectivo" de la BTD split-window (párrafo 8, citando Spurr). Grandes BTD 3,9-10,7 negativas con ceniza "sólo se han observado de noche cuando la pluma está sobre superficie fría nevada" (párrafo 24). La técnica funciona mejor de día sobre cualquier superficie y de noche sólo sobre océano u otra masa de agua (resumen). Nota: posible solape con el corpus NOAA ya revisado (Ellrod es NOAA/NESDIS); lo incluyo porque su cita sobre nieve no figura en las fichas previas.
- Clase: (c) evidencia de límite físico.
- ¿Funcionaría en Chillán? La señal de 3,9 µm de noche existe sobre nieve fría, pero también existe sin ceniza (inversión y nieve), y la BTD split-window queda anulada por el fondo frío. De día la 3,9 µm reflejada es la vía que el paper favorece; está en la lista de "nunca probado con fondo limpio" del programa.

### Tupper et al. 2004, Remote Sens. Environ. 91:27-46
- DOI: 10.1016/j.rse.2004.02.004 (Crossref sí) | Acceso: copia del autor en el sitio del Bureau of Meteorology (verde) | Lectura: E (resumen, sección 2) | PDF local: D:\goes_notas\s35\s35d\pdf\Tupper_2004_deteccion_Pacifico.pdf
- Sensor y resolución: GMS-5/VISSR (5 km en el nadir, GEO), MODIS, AVHRR, TOMS | Volcán y tipo de pluma: cinco eventos y ocho volcanes del Pacífico occidental e Indonesia, nubes en alta troposfera o baja estratosfera.
- Método y bandas: absorción inversa 11-12 µm y "análisis de patrones" de analistas.
- Verdad usada: observaciones de superficie, reportes de pilotos, encuentros de aviones, modelos de dispersión.
- Límite reportado: impedimentos principales: nube encima y mucho hielo dentro de la nube volcánica (resumen). Limitaciones listadas (p. 3 a 4 del manuscrito): el hielo enmascara total o parcialmente la señal (Rose 1995); la absorción positiva del vapor abundante tapa la señal; falsas alarmas con inversiones cerca de la superficie. La absorción inversa exige nube semitransparente, típicamente en fase de disipación (p. 4). Para comparación con tierra: "muchos volcanes, como Semeru o Suwanosejima, han estado en erupción frecuente de bajo nivel, pero las erupciones a menudo han quedado bajo la resolución del satélite o completamente tapadas por nubes" (p. 5).
- Clase: (c) evidencia de límite físico (comparación GEO contra observación de superficie).
- ¿Funcionaría en Chillán? El caso de Semeru y Suwanosejima es el análogo operativo más cercano: actividad diaria de bajo nivel que un VAAC con GEO de 5 km reconocía no ver. Con 2 km mejora la resolución, pero no el contraste ni el vapor.

### Rose et al. 1995, Nature 375:477-479
- DOI: 10.1038/375477a0 (Crossref sí) | Acceso: cerrado | Lectura: R (resumen vía índices) | PDF local: no
- Sensor y resolución: IR satelital (los resúmenes no nombran el sensor; probablemente AVHRR bandas 4 y 5, inferencia no confirmada) | Volcán y tipo de pluma: Rabaul, septiembre de 1994, nube eruptiva con entrada de agua de mar al conducto.
- Método y bandas: split-window para hielo y ceniza; TOMS para SO2.
- Verdad usada: no indicada en el resumen.
- Límite reportado: más de 2 millones de toneladas de hielo en la nube, primera evidencia directa; SO2 bajo (80 ± 50 kt). "La capacidad del hielo de enmascarar la firma espectral característica de la ceniza" dificulta los sistemas de detección (resumen). Sin cifra de umbral.
- Clase: (c) evidencia de límite físico (cualitativa).
- ¿Funcionaría en Chillán? Una pluma de vapor con algo de ceniza que sube a 4 a 5 km s.n.m. puede condensar o congelar; el agua o hielo sobre la ceniza empuja la BTD hacia valores positivos y borra la firma. Es un mecanismo más contra la BTD, no una cifra.

### Yu, Rose y Prata 2002, J. Geophys. Res. 107(D16):AAC 10
- DOI: 10.1029/2001JD000706 (Crossref sí) | Acceso: cerrado | Lectura: R (resumen por índices secundarios) | PDF local: no
- Sensor y resolución: GOES y AVHRR (1 a 4 km) | Volcán y tipo de pluma: Crater Peak/Spurr 1992 y Soufrière Hills (Montserrat).
- Método y bandas: corrección de la BTD 11-12 µm por vapor de la troposfera baja, estimando el corrimiento de la BTD con los dos canales.
- Verdad usada: comparación entre esquemas sin y con corrección.
- Límite reportado: con la corrección, la nube aparece ~50 % más grande y bajan τ y radio efectivo medios; la nube de Montserrat, más chica, es más sensible a la humedad (resumen según índices). No anoté cifras de corrimiento en K porque no leí el texto.
- Clase: (c) evidencia de límite físico (el vapor quita área detectable, sobre todo en nubes chicas).
- ¿Funcionaría en Chillán? Indica que, sin corrección, la parte tenue y chica de una nube se pierde por el vapor. Nuestra corrección por fondo de año tranquilo cumple un papel parecido (ya probado, clase b para el método); el paper confirma que lo que queda bajo el corrimiento del vapor es justo lo tenue.

### Mackie y Watson 2014, J. Geophys. Res. Atmos. 119:2409-2428
- DOI: 10.1002/2013JD021077 (Crossref sí) | Acceso: abierto (CC BY; texto en Europe PMC PMC4379904) | Lectura: R más búsqueda en texto completo | PDF local: no (la descarga del PDF devolvió HTML; leí el XML de Europe PMC)
- Sensor y resolución: SEVIRI (3 km) | Volcán y tipo de pluma: Eyjafjallajökull 2010, escena con tierra, mar y polvo del desierto.
- Método y bandas: clasificación bayesiana con modelo radiativo y datos de NWP (temperatura de superficie, vapor total, emisividad de superficie) como incertidumbres.
- Verdad usada: inspección de escenas e imagen de referencia.
- Límite reportado: en la introducción resumen las condiciones de falla del BTD: inversiones de temperatura y cielo despejado sobre desierto dan señal parecida a la ceniza; el vapor da una señal opuesta y puede "anular" la de la ceniza (citando Prata 1989 y Simpson 2000). No dan un límite en g/m2.
- Clase: (b) ya probado aquí (clasificador bayesiano estilo VOLCAT con fondo modelado).
- ¿Funcionaría en Chillán? El programa ya corrió un clasificador bayesiano con cielo modelado y no separó; este paper no aporta un umbral nuevo que cambie esa conclusión.

## Síntesis para Chillán (lectura del agente; cálculo propio marcado)

Las tres cifras de límite más útiles:
1. Kylling et al. 2015 (p. 1944): en simulación perfecta, la ceniza de Grímsvötn a 2 a 3 km se detecta por BTD en sólo 10 % de los píxeles con carga > 0,2 g/m2 sin nubes (3,6 % con nubes), y los píxeles que se pierden están bajo 4 km o con menos de 0,5 g/m2. Nuestra pluma (tope 4,2 a 5,2 km s.n.m., 1 a 2 km sobre la superficie) está en ese régimen o peor.
2. Piontek et al. 2021b (pp. 9-10): τ(10,8 µm) = 0,04 equivale a 0,2 g/m2 (200 m2/kg) y la cuantificación sólo es fiable con τ ≥ 0,1 (0,3 a 0,7 g/m2). Cálculo mío: nuestra pluma promediada en el píxel de 2 km da τ ≈ 0,02 a 0,09, o sea 0,1 a 0,45 g/m2: en el borde del umbral de detección y bajo el de cuantificación, con la señal BTD esperada de −0,03 a −0,3 K, por debajo de la variabilidad del fondo.
3. Liu et al. 2026 (p. 16750): hasta un sondeador GEO hiperespectral necesita ~4 DU (pluma a 15 km) a ~6 DU (10 km) a 2σ, y el límite sube al bajar la pluma por menor contraste; Corradini et al. 2009 (pp. 179-180) pone la banda de 7,3 µm útil sólo sobre 3 a 4 km. Para SO2 con ABI de banda ancha, una pluma a 4 a 5 km s.n.m. sobre nieve queda por debajo de lo publicado.

Mecanismos que apuntan en la misma dirección, todos documentados: contraste térmico chico o negativo sobre nieve (Kylling 2015, Bauduin 2016, Ellrod 2003, Prata et al. 2001), vapor que tapa la BTD negativa (Yu 2002, Tupper 2004, Simpson 2000), hielo o agua sobre la ceniza (Rose 1995), granos gruesos cerca del cráter que no aportan BTD (Stevenson 2015), y en visible un piso de AOD ~0,2 sobre tierra (Naeger 2014), peor sobre nieve. Ninguna ficha publica un límite medido para una pluma a 1 a 2 km sobre una cumbre nevada con 20 a 40 % de llenado de un píxel de 2 km: la traducción a ese caso es mía.

## Buscado y no encontrado

Consultas exactas (WebSearch salvo indicación):
- "Kylling 2015 model sensitivity study impact of clouds on satellite detection and retrieval of volcanic ash AMT" (encontrado).
- Crossref query.bibliographic: "Piontek new volcanic ash satellite retrieval VACOS MSG SEVIRI artificial neural networks development"; "Western Watson Francis uncertainty two-channel infrared remote sensing retrievals well-characterised volcanic ash cloud"; "Mackie Watson probabilistic detection of volcanic ash using a Bayesian approach"; "Simpson Hufford Pieri Berg failures in detecting volcanic ash from a satellite-based technique"; "Yu Rose Prata atmospheric correction satellite-based volcanic ash mapping split window GOES AVHRR"; "Prata Grant retrieval of microphysical and morphological properties of volcanic ash plumes Ruapehu"; "Tupper evaluation of volcanic cloud detection techniques during recent significant eruptions western Ring of Fire"; "Tupper Wunderman reducing discrepancies in ground and satellite-observed eruption heights"; "Rose Delene Schneider ice in the 1994 Rabaul eruption cloud".
- "Piontek VACOS validation SEVIRI volcanic ash detection probability mass loading 0.2 g m-2 elib.dlr.de" (parte 2 sí; parte 1 sin copia descargable: MDPI y HAL bloquean con desafío anti-bot, no lo eludí).
- "Simpson Hufford Pieri Berg 2000 "Failures in detecting volcanic ash from a satellite-based technique" abstract Remote Sensing of Environment" (sólo resumen y comentario).
- "Prata Prata 2012 Eyjafjallajökull volcanic ash concentrations SEVIRI detection limit 0.2 g m-2 pdf": NO encontrado el texto; Prata y Prata 2012 (JGR 117, D20, DOI 10.1029/2011JD016800, cerrado) sólo citado de segunda mano: Stevenson 2015 dice que ahí se sugiere 0,2 g/m2 como límite del BTD; un informe NILU dice que usaron −0,8 K de corte. Sin ficha por no haberlo leído.
- "SO2 detection limit Dobson units SEVIRI 8.7 µm 7.3 µm low altitude plume thermal contrast passive degassing geostationary": no apareció un límite en DU para SEVIRI, AHI ni ABI en plumas bajas (sólo Mota 2025, ya fichado, y TROPOMI).
- "Watson Realmuto Rose 2004 "Thermal infrared remote sensing of volcanic emissions using the moderate resolution imaging spectroradiometer" SO2 8.6 µm detection limit": registro sí (JVGR 135:75-89, DOI 10.1016/j.jvolgeores.2003.12.017, sin verificar en Crossref), texto no disponible; sin ficha.
- "Himawari-8 AHI SO2 retrieval 8.6 µm 7.3 µm detection limit DU volcanic plume altitude sensitivity": sólo Ishii 2018 (ya fichado) y Liu 2026 (fichado).
- "sub-pixel volcanic plume fraction split-window brightness temperature difference detection limit low altitude plume small thermal contrast snow surface emissivity": no hay estudio publicado específico de llenado subpíxel con pluma baja sobre nieve; sólo Ellrod 2003 (fichado) y un preprint de metano (EGUsphere 2026-4225) que no revisé.
- "SEVIRI Etna SO2 flux passive degassing comparison ground-based FLAME network geostationary underestimation low plume": aparecen Queißer 2019 (TROPOMI, polar), Corradini 2020 y Lamotte 2023 (Navidad 2018, eruptivo); ninguno cuantifica qué fracción de la desgasificación pasiva pierde SEVIRI. Sin ficha.
- "Himawari-8 Sakurajima eruptions detection rate ash plume height threshold satellite detected fraction small eruptions JMA records": no se encontró una tasa de detección publicada de eventos chicos de Sakurajima con AHI.
- "volcanic plume visible reflectance detection over snow bright surface low contrast aerosol optical depth threshold geostationary 0.64 µm 1.6 µm ash": no hay umbral de AOD sobre nieve; sólo Naeger 2014 (sobre tierra).
- No buscados por falta de tiempo y quedan como pista: Clarisse (IASI, polar), Gangale 2010, Millington 2012, Prata y Grant 2001 (cerrado, sin resumen), Kylling 2014 (forma de partículas), Watson 2004 (texto), Tupper y Wunderman 2009 (alturas de tierra contra satélite, cerrado).
