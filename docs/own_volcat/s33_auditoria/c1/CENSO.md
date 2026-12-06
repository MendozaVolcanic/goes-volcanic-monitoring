# S33, frente C1: censo y hallazgos de la raíz de `docs/own_volcat/`, `sitio_volcat/`, `reproducir_volcat/`, `lut_h15/` y la auditoría bibliográfica S21

- **Hora del servidor al empezar:** `date -u` = Tue Dec 1 20:01:03 UTC 2026.
- **Commit medido:** `c69ee52a61901dc7e215388f94d738f78aae6a37` (rama `claude/s33-auditoria-1d44bf`, base `origin/main` 976efa4).
- **Modelo y esfuerzo:** Claude Opus 5.5 (`claude-opus-5-5`), esfuerzo por defecto de la sesión (el encargo no lo fijó).
- **Archivos escritos:** sólo este `CENSO.md` y `censo.csv` (96 filas, módulo `csv` de Python; script en el scratchpad
  `C:\Users\nmend\AppData\Local\Temp\claude\656c85a4236d5d2a\901783f4-8152-438f-be8b-b32bb8773333\scratchpad\censo_c1.py`).
  No se modificó nada fuera de `docs\own_volcat\s33_auditoria\c1\`, no se bajó nada de NOAA ni SSEC, no se corrió
  ningún detector.
- **Qué NO miré:** los PDF de la raíz (ninguna afirmación dependió de comprobar uno); los scripts de `lut_h15/` y de
  `reproducir_volcat/` línea por línea (sólo `grep` dirigido y las salidas en `resultados/`); `cielo_sesgo/INFORME.md`
  entero (591 líneas: leí veredicto, §2 paso 4 y §3 y §4); `INFORME_H11.md` desde §3 y `INFORME_H12.md` fuera de §3 y
  §6; los criterios de la etapa 1 y 2 de H15; los textos de `D:\goes_notas\s21\biblio\` fuera del informe; las carpetas
  de otros frentes salvo para seguir una referencia concreta (h24 resultados, s20c, s28a, s32c, calor_rayos). Las filas
  de §3.9 del informe madre (H17 a S22c) están censadas sólo desde su resumen en ese informe.

## En una pantalla

1. La lista "no conviene repetir" del informe madre (11 vías, `POR_QUE...md:825-829`) sigue en pie aunque el mismo
   documento (S20c, `:714`, `:742-745`) declara inválidas o sin poder seis de las pruebas que la sostienen, y el
   "pozo limpio" de S20c (21-09 a 21-10) tiene pluma diaria según Nicolás (24-11). En este período ninguna prueba usó
   un fondo sin pluma (2024 o 2025): el "el IR de 2 km no ve" no está medido contra calma (hallazgo 101, gravedad 5).
2. El único detector del período con sensibilidad alta (V2 por anomalía, 17-11: 27 de 35) se rechazó por falsas
   alarmas que caen 9 el 12-11 y 9 el 13-11, días en que el registro de eventos del propio VOLCAT marca ceniza
   (12-11 18:56, 13-11 19:08 VCB y 19:21 UTC) dentro de la ventana de negativos (102, gravedad 4).
3. "Sin VOLCAT" se definió con el catálogo de PNG, que no es todo lo que VOLCAT marca: su registro Grafana tiene 30
   marcas de ceniza, tres el 27-10 (que los informes dan como "VOLCAT no dibujó nada"), y E2 usó como negativos
   escenas del 12-11 18:50 a 19:10 y 13-11 19:00 (104). La firma propia de Chillán (error de cielo de 8 a 9 K,
   T3 + 6 de 9 en 35 % de los cuadros con y sin VOLCAT y 0 % en cumbres quietas) se leyó como terreno sin compararla
   con Chillán antes de julio (103).
4. VOLCAT usa entradas que el proyecto nunca usó en este período: C13 (10,3 µm, mínimo del seguidor kd), C09, la
   εp(3,9) nocturna, NRAT y nieve de día, β multicapa, emisividad de superficie climatológica; la etapa 3 de H15 se
   cerró "robusta" con superficie tierra, sólo tablas IR y nivel B no aprobado (107, 108).
5. Decisiones que traban vías: "sin VIIRS" (13-09) deja la tarde sin verdad térmica fina, que es justo lo que no se
   entiende (105); el correo a Pavolonis sin enviar y C5 sin activar dejan a H14 y al nacimiento con 4 eventos (120).
   Las estimaciones "5 % o menos" de S18 cierran caminos sin medición (106).

## Hallazgos (lo peor primero)

### 101. La lista "no conviene repetir" y la respuesta vigente descansan en controles con pluma; ninguna prueba del período midió contra calma

- PREGUNTA: Q1, Q3, cierre.
- ARCHIVO:LÍNEA: `docs\own_volcat\POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:825-829` (lista, `git blame`: líneas del 17 y
  20-11); `:714` y `:742-745` (S20c, `git blame`: 23-11); `:731-741` (MET-01: controles en días con actividad);
  `docs\own_volcat\s20c_controles_limpios\INFORME.md:60` ("Pozo limpio: 21-09 al 21-10");
  `docs\own_volcat\s28a_vecinas\criterio_2026-11-25.md:8` ("tiene pluma todos los días desde julio (Nicolás, cámaras
  del OVDAS)"); `docs\own_volcat\s32c_chillan_congelado\criterio_2026-11-30.md:75`.
- QUÉ PASA: §6 del informe madre declara medidas y no repetibles la anomalía de fondo, β(7,3/11), Londres (Falconieri),
  Test 3 sin corregir terreno, CF y SO₂, SECO público y el cambio entre cuadros. Seis de las pruebas que las
  sostienen (paso 2, H3, β73, Londres, H13, H11/H12) quedaron "SIN PODER" o "inválidas" en S20c, escrito en el mismo
  archivo tres días después sin tocar la lista. Y S20c, la única que intentó un fondo limpio, lo tomó de 21-09 a
  21-10, que Nicolás declaró con pluma diaria (ceniza desde julio, 1 a 2 km desde septiembre). Un `grep` de 2024 y
  2025 en los documentos del período no da ningún fondo de esos años, sólo citas de papers.
- QUÉ CAMBIA: los cierres de §6 pasan de "medidos" a DÉBIL; el "sin firma" de las pruebas pareadas del 17 al 21-11 no
  se lee como ausencia en ninguna dirección. La conclusión central ("el IR de 2 km no ve") no está medida, en este
  período, contra un Chillán sin pluma. Las pruebas posteriores con 2025 (S23 en adelante) son de otro frente: si
  ellas no repitieron estas vías, siguen sin medir.
- CÓMO REPRODUCIRLO: `git blame -L 825,829 docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` y `-L 714,714`; leer las
  líneas citadas de s20c, s28a y s32c; `grep -nE "\b2025\b|\b2024\b"` sobre los documentos del período.
- CONFIANZA: CONFIRMADO (la contradicción interna y la fecha del pozo); que las vías vuelvan a dar señal es SOSPECHA.
- GRAVEDAD: 5.

### 102. El detector V2 (anomalía, 77 %) se rechazó por falsas alarmas en días en que VOLCAT mismo marcó ceniza

- PREGUNTA: Q3, Q1, Q4, cierre.
- ARCHIVO:LÍNEA: `docs\own_volcat\PLAN_VALIDACION_MAGNITUD.md:229-236` (negativos = "días sin ceniza 01 a 06, 09, 12, 13
  y 15-11"; criterio 4 contra la huella VOLCAT dilatada 1 px) y `:248-254` (V2: 27 de 35, FA 18 de 120, "9 falsas
  alarmas el 12-11 y 9 el 13-11"); `D:\goes_notas\local_f3a7d295\INFORME_variantes.md:57` y `:134-138` (panel negativo
  del 12-11 19:00 UTC con "una franja parecida, al SE del cráter"); `D:\goes_notas\local_f3a7d295\detector_plumas_debiles_criterio.md`
  (negativos de 14:00 a 23:50 UTC). SCRIPT:SALIDA, lectura de
  `D:\goes_notas\s16\sitio\grafana\chillan_eventos_2026-10-20_11-22.csv`: `2026-11-12 18:56 ash 0.8`,
  `2026-11-13 19:08 vcb 0.7`, `2026-11-13 19:21 ash 0.8`, además `2026-11-06 21:58 ash 0.8` (06-11 está en los negativos
  de ajuste).
- QUÉ PASA: las dos jornadas que hundieron a V2 tienen marcas de ceniza de VOLCAT dentro de la ventana horaria de los
  negativos; la marca del 12-11 queda a 4 minutos del panel que muestra la franja. El criterio 4 (50 % de nuestros
  píxeles dentro de la huella) se midió contra la huella PNG, que H14 encontró corrida 1 fila al S y 1 columna al E
  (`POR_QUE...md:142-143`), y que H28 mostró sostenida por seguimiento, no por ceniza. La referencia de V2 fueron los 3
  días más tibios de los 10 previos, del 25 al 31-10 (`INFORME_variantes.md`, "Para 01 a 06-11 los días previos son del
  25 al 31-10"), días con actividad.
- QUÉ CAMBIA: el rechazo de V2 (y el "anomalía de fondo" de la lista de §6) queda DÉBIL: sus falsas alarmas pueden ser
  pluma real que el PNG no mostraba. No reabre un detector probado, pero V2 es la configuración del período con mejor
  sensibilidad y nunca se reevaluó con negativos limpios (2025) ni con la huella `event_idx`.
- CÓMO REPRODUCIRLO: `python -I -c "import csv,datetime as d; r=csv.DictReader(open(r'D:/goes_notas/s16/sitio/grafana/chillan_eventos_2026-10-20_11-22.csv',encoding='utf-8-sig')); [print(d.datetime.utcfromtimestamp(int(x['Time'])/1000), x['Ash Event'], x['VCb Event']) for x in r if x['Ash Event'] not in ('0','') or x['VCb Event'] not in ('0','')]"`;
  leer `INFORME_variantes.md:57,134-138`.
- CONFIANZA: CONFIRMADO que las FA están en esos días y que hay marcas VOLCAT en la ventana; SOSPECHA que los scans
  con FA sean los de las marcas (el `por_scan_V2.csv` vivía en el scratchpad `det`, perdido según
  `INVENTARIO_REPRODUCIBILIDAD.md:150-152`).
- GRAVEDAD: 4.

### 103. La firma propia de Chillán se leyó como terreno; la lectura alternativa (pluma diaria) nunca se contrastó con Chillán antes de julio

- PREGUNTA: Q1.
- ARCHIVO:LÍNEA: `docs\own_volcat\POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:617-620` (error de 8 a 9 K "propio del macizo de
  Chillán ... sin medir"); `docs\own_volcat\reproducir_volcat\resultados\h12_resultado.txt:10` (T3 + 6 de 9: cuadros
  0,227 con pluma, 0,030 control, cumbres 0,000, llano 0,000); `docs\own_volcat\reproducir_volcat\resultados\h12_posterior_6de9_correccionB.txt:2-13`
  (por escena: 35 de 100 con VOLCAT, 228 de 655 sin VOLCAT); `docs\own_volcat\reproducir_volcat\INFORME_H12.md:125-131`
  ("se enciende igual sin pluma. No es candidato"); `docs\own_volcat\reproducir_volcat\INFORME_E2.md:55-60` (objetos:
  P 1,6 % contra 0,01 %, CF ≥ 3 73 % contra 21 %); `docs\own_volcat\QUE_NOS_FALTA_S19.md:278-291` (−1,26 K huella menos
  anillo, "casi todo es permanente"); `docs\own_volcat\POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:709` (H27: Chillán sin pluma
  1,54 veces más ruidoso que las cumbres).
- QUÉ PASA: varios resultados muestran que Chillán se comporta distinto de las cumbres quietas (error de cielo, T3 + 6
  de 9, contraste con el anillo, ruido 1,54 veces mayor en H27) y que esa diferencia está igual en cuadros con y sin
  VOLCAT. Los informes la atribuyen a terreno, nieve o depósito, sin medir. Con pluma diaria desde julio (hallazgo 101),
  "igual con y sin VOLCAT, ausente en cumbres quietas" es también lo que daría una pluma permanente.
- QUÉ CAMBIA: el "no es candidato" de T3 + 6 de 9 y el "mide el terreno" de H11 y H12 son DÉBIL hasta comparar con la
  misma cumbre en oct-nov 2025. En el período no hay ninguna prueba que lo haga (`grep` de 2025 vacío).
- CÓMO REPRODUCIRLO: leer las líneas citadas; `grep -rn "Test 3\|T3" --include=*.md docs/own_volcat` (ninguna carpeta
  posterior a H12 repite el Test 3).
- CONFIANZA: CONFIRMADO las cifras y la falta de contraste; SOSPECHA la lectura "pluma permanente".
- GRAVEDAD: 4.

### 104. "Sin VOLCAT" se definió con el catálogo de PNG, que no contiene todas las marcas de VOLCAT

- PREGUNTA: Q3, Q1.
- ARCHIVO:LÍNEA: `docs\own_volcat\reproducir_volcat\criterio_E2_2026-11-20.md:24-25` (negativos = sin objeto VOLCAT a
  ≤ 50 km y ±60 min); `docs\own_volcat\sitio_volcat\INFORME.md:92-96` (30 marcas de ceniza; los NetCDF cubren 3);
  `docs\own_volcat\POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:517-518` ("Llama la atención que VOLCAT no dibujara nada el
  27-10"); `docs\own_volcat\RESPUESTA_S18_lo_que_vio_volcat.md:80-82`; `docs\own_volcat\QUE_NOS_FALTA_S19.md:430-432`
  ("catálogo del PNG (que no incluye el evento del 13-11)"); `docs\own_volcat\PLAN_2026-11-21_LUT_VOLCAT.md:33-34`
  (capa PNG y sistema de eventos "parecen salidas distintas"). SCRIPT:SALIDA: el CSV Grafana lista ceniza el 27-10 a
  las 05:38, 11:08 y 18:37 UTC; `ls D:\goes_notas\local_f3a7d295\h12_datos\feat_e2` incluye `20261112_1850`,
  `_1900`, `_1910` y `20261113_1900` (escenas negativas de E2), y `e2_resultado.txt:15` da la FA del bosque con un
  máximo de 15 en una jornada no identificada (`e2_clasificador.py:259` sólo imprime el máximo).
- QUÉ PASA: el registro de eventos de VOLCAT tiene marcas en días y horas que las pruebas tomaron como "sin pluma" o
  como "VOLCAT no dibujó". La frase del 27-10 se usa en S18 como argumento de que VOLCAT no sigue a la pluma del OVDAS.
- QUÉ CAMBIA: los negativos de E2, del detector del 17-11, de β73 y de H13 (regla `_limpio`) incluyen momentos que
  VOLCAT marcó; la falsa alarma del bosque aleatorio de E2 (4,3 %) puede estar inflada. El argumento "VOLCAT ignoró el
  27-10" queda DÉBIL.
- CÓMO REPRODUCIRLO: el comando del hallazgo 102 y `ls D:/goes_notas/local_f3a7d295/h12_datos/feat_e2 | grep -E "2026111[23]"`.
- CONFIANZA: CONFIRMADO la discrepancia; SOSPECHA que las marcas Grafana del 27-10 sean objetos anclados (no se pueden
  ver: los NetCDF de esos días ya no existen).
- GRAVEDAD: 4.

### 105. La decisión "sin VIIRS" deja la tarde sin verdad térmica fina, que es justo lo que el programa no entiende

- PREGUNTA: Q5, Q2.
- ARCHIVO:LÍNEA: `STATUS.md:219` (regla "no VIIRS", repetida en `:285`, `:355` y otras);
  `docs\own_volcat\HOJA_DE_RUTA_VERDAD_ALTA_RESOLUCION.md:29` ("La tarde, cuando VOLCAT más dibuja en Chillán, queda sin
  verdad fina"); `docs\own_volcat\QUE_NOS_FALTA_S19.md:58-61` ("De tarde no basta, y ahí está lo que no entendemos");
  criterios del período con "Sin VIIRS": `reproducir_volcat\criterio_H11_2026-11-19.md:117`,
  `criterio_E2_2026-11-20.md:104`, `criterio_H12_2026-11-20.md:133`, `lut_h15\criterio_etapa2_validacion_2026-11-21.md:76`.
  Memoria (no repo): decisión del 13-09-2026 "no queremos nada de viirs aca", sobre el dashboard.
- QUÉ PASA: la decisión se tomó para el alcance del dashboard y se aplica a la investigación. Las verdades finas del
  programa son de media mañana (Sentinel-2, Landsat) o irregulares (ECOSTRESS). Un sensor con ventana partida a menos
  de 1 km que pase de tarde sería la comprobación que falta; la decisión del 24-11 ("detecta GOES; lo demás
  comprueba") la permitiría como comprobación.
- QUÉ CAMBIA: la vía "verdad térmica de tarde" está cerrada por decisión, no por medición. Ordena las vías: antes que
  otro detector GOES de tarde, conviene tener verdad de tarde.
- CÓMO REPRODUCIRLO: `grep -n "no VIIRS" STATUS.md`; leer las líneas citadas.
- CONFIANZA: CONFIRMADO la regla y el hueco; SOSPECHA la hora de paso de VIIRS sobre Chillán (no la medí).
- GRAVEDAD: 4.

### 106. S18 cierra caminos con probabilidades estimadas y atribuye a H24 un poder que no tuvo

- PREGUNTA: Q4, cierre.
- ARCHIVO:LÍNEA: `docs\own_volcat\RESPUESTA_S18_lo_que_vio_volcat.md:5-6` ("Las probabilidades son estimaciones mías,
  no mediciones"), `:42` y `:71` ("5 % o menos"), `:109-111` (cerrar "reproducir VOLCAT" si los pulsos no se ven),
  `:118-120` ("una prueba que habría visto ... una pluma angosta de ε 0,15"), `:126-127` ("mi estimación para el camino
  (a) baja"); `docs\own_volcat\QUE_NOS_FALTA_S19.md:368-373` (el control positivo pinta todo el sector y todos los
  cuadros: poder para capa ancha, no para bocanada) y `:459-463` (E1 a E5 medidos donde la pluma no estaba);
  `docs\own_volcat\POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:30-32` ("Una pluma angosta (6 km) queda sin probar").
- QUÉ PASA: dos documentos del mismo período se contradicen sobre el poder de H24 para una pluma angosta, y el que
  baja la estimación lo hace tras un NO CONCLUYENTE.
- QUÉ CAMBIA: los cierres de S18 para (a) y (b) son SIN EVIDENCIA; el de (a) tras H24, DÉBIL.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 107. La etapa 3 de H15 se cerró "robusta" con superficie tierra, sólo tablas IR, nivel B no aprobado y sin control positivo

- PREGUNTA: Q1, Q2, cierre.
- ARCHIVO:LÍNEA: `docs\own_volcat\lut_h15\etapa3_chillan\criterio_2026-11-21.md:44-48` ("superficie **tierra** en todo
  píxel"); `docs\own_volcat\lut_h15\etapa3_chillan\INFORME.md:3-6`, `:101-104` (de día VOLCAT usa tablas solares que no
  se reproducen) y `:117-118` ("cerrada con resultado negativo robusto"); `docs\own_volcat\lut_h15\LECTURA_LUT.md:101-116`
  (nieve sólo existe como superficie de día; régimen de día con 0,65, 3,9, NRAT); `grep -nic "ems7\|C07\|3,9"` en los
  scripts de la etapa 3: 0 en los ocho.
- QUÉ PASA: la cumbre de Chillán está nevada y los cuadros son casi todos de día; VOLCAT de día tiene tablas de nieve y
  canales solares, que la etapa 3 no aplicó. AUDITORIA_S15 ya marcó el nivel B, el control positivo y la asimetría de
  las bandas (H-1, H-4, H-5); lo de la superficie lo dejó como "seguimiento" (`AUDITORIA_S15_CADENA.md:206-208`).
- QUÉ CAMBIA: el cierre de H15 es EN PARTE (vale para la probabilidad IR sobre tierra con nuestro ε). La P baja que
  publica el sitio de VOLCAT (`sitio_volcat\INFORME.md:8-20`) atenúa el efecto: no cambia la decisión de no perseguir
  las tablas, pero el titular "las tablas de VOLCAT tampoco ven" no está probado de día y sobre nieve.
- CÓMO REPRODUCIRLO: el `grep` citado y la lectura de las líneas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 108. Entradas de VOLCAT que el proyecto nunca usó (o sólo una vez) en este período

- PREGUNTA: Q2.
- ARCHIVO:LÍNEA y SCRIPT:SALIDA: conteo de bandas en todos los `.py` de `docs\own_volcat` (`grep -rnoE "\b(C1[0-6]|C0[1-9])\b"`):
  C02 69, C03 2, C05 55, C06 8, C07 15, C10 15, C11 25, C13 10, C14 106, C15 61; C01, C04, C08, C09, C12 y C16 en cero.
  C13 sólo en `vaac_londres\scripts\` (y en un script de síntesis de S33); C03 sólo en `s31i_antuco_dia`.
  `docs\own_volcat\reproducir_volcat\LECTURA_CDR_2022.md:28-33` (entradas por defecto de VOLCAT con ABI: 0,64; 3,9;
  7,0; 7,4; 8,5; 10,3; 11,2; 12,3; 13,3 µm y GLM; el seguidor kd necesita como mínimo 10,3 y 11,2; "ninguna prueba
  calculó β(10,3/11,2)"); `docs\own_volcat\lut_h15\LECTURA_LUT.md:110-121` (noche con εp(3,9); día con NRAT y 0,65;
  β multicapa "no tenemos cómo calcularlos"); `docs\own_volcat\QUE_NOS_FALTA_S19.md:317-320` (VOLCAT trae a 2 km
  1,6 µm, 2,2 µm y el máximo del visible dentro del píxel); `docs\own_volcat\POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:332-337`
  (emisividad de superficie fija; CAMEL pedía cuenta Earthdata) y `:344-345` (0,03 de emisividad mueve 1,75 K en C14);
  `docs\own_volcat\PLAN_VOLCAT_PROPIO.md:124-125` (VOLCAT usa emisividad climatológica, "no tenemos").
- QUÉ PASA: lo que VOLCAT combina (espectral, espacial y temporal con C13 en el seguidor, 3,9 µm de noche, nieve y
  solares de día, emisividad de superficie por mes) nunca se probó junto en Chillán. La emisividad fija es la misma
  pieza que hace el error de cielo de 8 a 9 K que todas las pruebas con modelo atribuyeron al terreno.
- QUÉ CAMBIA: abre vías sin probar: β(10,3/11) y un seguidor con C13; cielo despejado con emisividad CAMEL (el token de
  Earthdata ya existe según la hoja de ruta); tablas nocturnas con εp(3,9) en los cuadros de noche del 28 y 29-10.
- CÓMO REPRODUCIRLO: `cd docs/own_volcat && grep -rnoE "\b(C1[0-6]|C0[1-9])\b" --include=*.py . | awk -F: '{print $NF}' | sort | uniq -c`.
- CONFIANZA: CONFIRMADO el conteo y las lecturas; que alguna de estas entradas separe la pluma es SOSPECHA.
- GRAVEDAD: 3.

### 109. El informe madre sigue explicando la bandera de VOLCAT por un error de terreno que C2b mostró que VOLCAT no comete

- PREGUNTA: Q1, documentación.
- ARCHIVO:LÍNEA: `docs\own_volcat\POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:526-529` (premisa: ninguna fuente dice que VOLCAT
  corrija el terreno), `:553-554` ("explica que la bandera no estorbe a VOLCAT en el cráter"), `:758` (tabla, H2) contra
  `:664-667` y `:144-145` (VOLCAT lleva la superficie a la cota fina, −3,75 K/km).
- QUÉ PASA: la premisa de H11 sobre VOLCAT quedó contradicha el 21-11 y el texto del 20-11 no se ajustó.
- QUÉ CAMBIA: la lectura de H11 "sobre VOLCAT" es DÉBIL; su lectura "sobre nuestro modelo" sigue.
- CÓMO REPRODUCIRLO: leer las líneas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 110. El calor de Chillán se dio por debajo del umbral de VOLCAT por el FDCF; el propio VOLCAT lo ve continuo y asociado a sus marcas

- PREGUNTA: Q1, Q2.
- ARCHIVO:LÍNEA: `docs\own_volcat\reproducir_volcat\LECTURA_CDR_2022.md:53-56` ("El calor de Chillán no lo ve ni el
  FDCF ... es dudoso que llegue al umbral de VOLCAT ... no se mide de nuevo"); `docs\own_volcat\sitio_volcat\INFORME.md:76-91`
  (VRP de VOLCAT entre 1 y 30 MW casi sin cortes; 43 % de los cuadros con 10 MW o más) y `:97-102` (20 de 30 marcas de
  ceniza con salto de VRP a 1 h o menos, p 0,03); `docs\own_volcat\PLAN_2026-11-21_LUT_VOLCAT.md:142-143`
  (`NRAT_HOT_SPOT_MIN = 2`, `BTD3911_HOT_SPOT_MIN = 15`). SCRIPT:SALIDA: `grep -rn "BTD3911\|HOT_SPOT_MIN"` sólo da
  menciones en informes; ningún script lo aplica a Chillán.
- QUÉ PASA: el proxy (FDCF) del supuesto era el instrumento equivocado; la asociación ceniza y salto de VRP es la única
  regularidad positiva de VOLCAT medida en el período y no tuvo seguimiento.
- QUÉ CAMBIA: el cierre "no se mide de nuevo" es DÉBIL. H9 midió el calor propio y lo falsó como gatillo del momento,
  así que no reabre el gatillo; sí queda sin probar el umbral `BTD3911` de VOLCAT en el cráter y la secuencia salto de
  VRP luego marca.
- CÓMO REPRODUCIRLO: leer las líneas; el `grep` citado.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 117. La máscara BTD < −1 K tampoco ve plumas de 7 a 8 km de Sabancaya; el "son la realidad, no un bug" de la Fase 0 no se sostiene como lectura de Chillán

- PREGUNTA: Q4, cierre.
- ARCHIVO:LÍNEA: `docs\own_volcat\PLAN_VALIDACION_MAGNITUD.md:298-305` (109 de 110 scans con máscara vacía; Sabancaya
  01-11 05:00, BTD mínima −0,56 K con VOLCAT dibujando 7 a 8 km); `docs\own_volcat\FASE0_ARRANQUE.md:111-112` ("las
  detecciones escasas (Chillán/Villarrica/Sangay = `no_plume`) son la realidad, no un bug").
- QUÉ PASA: el umbral absoluto no ve plumas semitransparentes en ningún volcán probado; la Fase 0 leyó su silencio en
  Chillán como calma.
- QUÉ CAMBIA: el cierre de Fase 0 es DÉBIL; el `no_plume` de la altura indicativa del dashboard no dice "sin pluma".
- CÓMO REPRODUCIRLO: leer las líneas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 120. El correo a Pavolonis sin enviar y C5 sin activar dejan a H14 y al nacimiento con 4 eventos

- PREGUNTA: Q5.
- ARCHIVO:LÍNEA: `STATUS.md:139` ("Correo v6 a Pavolonis | Redactado, sin enviar"); `docs\own_volcat\PLAN_2026-11-21_LUT_VOLCAT.md:133-138`
  (C5 "No se activa hasta tener autorización"); `docs\own_volcat\POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:771` (H14 "hacen
  falta ≥ 10"); `docs\own_volcat\sitio_volcat\INFORME.md:95-96` (de 30 marcas, los NetCDF cubren 3; "el resto ya salió de
  la ventana de ~7 días").
- QUÉ PASA: cada semana sin archivar eventos los pierde (retención ~7 días); la vía que el informe madre pone como la
  decisiva (nacimiento, §1) depende de esos archivos.
- QUÉ CAMBIA: H14 y la regla de nacimiento quedan sin poder por pocos eventos, por decisión pendiente y no por dato.
- CÓMO REPRODUCIRLO: leer las líneas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 111. El sitio de VOLCAT dio "BAJA" con el control de georreferencia fuera de su umbral

- PREGUNTA: Q4.
- ARCHIVO:LÍNEA: `docs\own_volcat\sitio_volcat\criterio_2026-11-22.md:37-40` (el cráter tiene que caer a ≤ 2 px);
  `docs\own_volcat\sitio_volcat\INFORME.md:58-63` y `resultados\resumen.json` (`"distancia_px": 3.07`).
- QUÉ PASA: el criterio no dijo qué hacer si el control fallaba; el informe lo declara y da el veredicto igual (con la
  posición desfasada también da BAJA, 36 de 41).
- QUÉ CAMBIA: nada en la decisión; la regla quedó incompleta.
- CÓMO REPRODUCIRLO: `python -I -c "import json;print(json.load(open('docs/own_volcat/sitio_volcat/resultados/resumen.json'))['geo'])"`.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 2.

### 112. La escala de `ash_spectral_signature_strength` es un supuesto que sostiene la frase "VOLCAT mismo dice que no tienen firma"

- PREGUNTA: Q1.
- ARCHIVO:LÍNEA: `docs\own_volcat\PLAN_2026-11-21_LUT_VOLCAT.md:31-32` ("Supuesto a confirmar: 1 = firma fuerte (la escala
  no está documentada)"); `docs\own_volcat\POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:138-141` y `:821` (la escala va al correo).
- QUÉ PASA: H14 se leyó con ese supuesto; H20a (otro frente) usa la probabilidad IR y lo respalda.
- QUÉ CAMBIA: poco; la frase debería citar H20a y no la firma.
- CONFIANZA: CONFIRMADO. GRAVEDAD: 2.

### 113. Documentación que quedó atrás (sin efecto en decisiones)

- PREGUNTA: documentación.
- `docs\own_volcat\POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:673` y `docs\own_volcat\lut_h15\INFORME_H15.md:5`: "Etapa 3 (Chillán):
  no se ejecutó", aunque `lut_h15\etapa3_chillan\INFORME.md` existe; `QUE_NOS_FALTA_S19.md:511` lo había pedido corregir.
- `docs\own_volcat\FASE3B_WENROSE.md:132` dice `BETA_RANGE` 0,85 a 0,95; el código dice `BETA_RANGE = (0.55, 0.95)`
  (`src\process\wen_rose_height.py:77`) y el mismo documento en `:53` dice 0,55 a 0,95; `PLAN_VOLCAT_PROPIO.md:246` aún
  dice "β=0.9 fijo".
- `docs\own_volcat\reproducir_volcat\LECTURA_CDR_2022.md:51-52` dice que los umbrales por volcán no son públicos;
  `QUE_NOS_FALTA_S19.md:258-271` los encontró públicos e iguales para casi todos.
- `docs\own_volcat\PLAN_2026-11-21_LUT_VOLCAT.md:19-21` presenta "sin historia temporal (0 !history flag)" como cómo decide
  VOLCAT con ABI, mientras H20c y H28 muestran selección temporal y la nube tenue tiene regla de primer cuadro
  (`lut_h15\nube_tenue\INFORME.md:3-7` y §1).
- El informe madre no recoge nada de S23 en adelante (último commit del archivo: 24-11, `git log -1`).
- CONFIANZA: CONFIRMADO. GRAVEDAD: 2.

### 118. Texto duplicado y cortado en el inventario

- PREGUNTA: documentación. `docs\own_volcat\INVENTARIO_REPRODUCIBILIDAD.md:58-59` (el párrafo de S28 se repite truncado
  en la línea 59). CONFIANZA: CONFIRMADO. GRAVEDAD: 1.

## Cierres declarados y su clasificación

| Cierre (dónde) | Clasificación | Por qué |
|---|---|---|
| "Pasos que no conviene repetir ... Están medidos" (`POR_QUE...md:825-829`) | DÉBIL | Controles con pluma (101); seis pruebas inválidas o sin poder por S20c en el mismo archivo |
| H1 falsada, luz solar no es la diferencia (`:284-299`, `:757`) | SE SOSTIENE para H1 (a) por el 29-10 nocturno; EN PARTE para H1 (b): el paso 2 fue inválido en S20c | |
| H4 falsada (`:189-199`, `:301-314`, `:760`) | SE SOSTIENE | Nulo nublado, pero los positivos solos no muestran frío |
| H5 falsada (`:201-205`, `:761`) | DÉBIL | Nulo nublado declarado; no se repitió con nulo despejado |
| H7 falsada (`:395-405`) | EN PARTE | Falsada con señales que ya se sabía que no veían la pluma (BTD < −1, FDCF) |
| β73 descartada (`:436-437`) | DÉBIL | S20c: inválida (nulo degenerado) |
| Londres Falconieri "no repetir" (`:826-827`) | DÉBIL | S20c: inválida; controles 38 de 45 con actividad |
| H9 calor y rayos como gatillo (`:483-495`) | EN PARTE | Noche con 16 cuadros en 3 días; el registro de VOLCAT asocia marcas y saltos de VRP (110) |
| H12 "no es candidato" el 6 de 9 (`INFORME_H12.md:131`) | DÉBIL | "Sin pluma" por ausencia de VOLCAT (103, 104) |
| H13 falsada (`:636`) | DÉBIL | S20c: sin poder; controles 62 de 72 con actividad |
| E2 "no cumple" SECO público (`INFORME_E2.md:18-22`) | SE SOSTIENE para el SECO propio (0 de 100); DÉBIL el techo del bosque (FA con negativos marcados, 104) | |
| H15 "cerrada con resultado negativo robusto" (`etapa3_chillan\INFORME.md:117-118`) | EN PARTE | Tierra, IR, nivel B, sin control positivo (107) |
| Sitio: "refuerza la vía ASHPLUMEPUFF" (`sitio_volcat\INFORME.md:44-46`) | SE SOSTIENE | P publicada baja en nominal y desfasada |
| "anomalía de fondo" no repetir; detector 17-11 "ninguna variante sirve" (`PLAN_VALIDACION_MAGNITUD.md:220-271`) | DÉBIL | 102 |
| Magnitud: "no hay magnitud que validar, falla la detección" (`PLAN_VALIDACION_MAGNITUD.md:273-311`) | SE SOSTIENE | La máscara vacía está medida |
| Fase 0: "detecciones escasas ... son la realidad, no un bug" (`FASE0_ARRANQUE.md:111-112`) | DÉBIL | 117 |
| Fase 4 (OE con pyCRTM) "NO salvo justificación" (`PLAN_VOLCAT_PROPIO.md:263-279`) | SE SOSTIENE (costo); no es un cierre científico | |
| S18 (a) y (b) "5 % o menos"; "cerrar la línea reproducir VOLCAT" (`RESPUESTA_S18...md:42,71,109-111`) | SIN EVIDENCIA | Estimaciones declaradas como tales (106) |
| LECTURA_CDR "no se mide de nuevo" el calor (`:53-56`) | DÉBIL | 110 |
| QUE_NOS_FALTA "Con el infrarrojo de 2 km solo no habrá un detector confiable" (`:82-83`) | DÉBIL | Sin fondo sin pluma (101); el propio documento la matiza en `:30-31` |
| AUDITORIA_S15 "Ningún veredicto de la cadena cambia" (`:17-20`) | EN PARTE | Los veredictos sobre P IR se sostienen; su alcance es IR, tierra, nuestro ε |
| Auditoría bibliográfica: "Nada de lo encontrado contradice" (`D:\goes_notas\s21\biblio\AUDITORIA_BIBLIOGRAFIA_VOLCAT.md:5`) | SE SOSTIENE como lectura de literatura; no prueba la regla | |
| C1 de PLAN_LUT: residuo C10 contra C09 "prioridad baja" (`:156-158`) | DÉBIL | Se apoya en β73, inválida por S20c |

## Censo (96 filas; columnas completas en `censo.csv`)

Resumen por familia (el detalle por fila, con meta, unidad, canales, controles, verdad, clase Q4, supuestos y
evidencia, está en el CSV):

| Familia | Filas | Meta | Verdad | Controles | Clase Q4 dominante |
|---|---|---|---|---|---|
| Pruebas del 17 y 18-11 (A, B, pasos 2 a 4, A del 28-10) | 7 | pluma y reproducir VOLCAT | huella PNG de VOLCAT | días sin VOLCAT | nubes; controles contaminados |
| H3, H7, β73, Londres, H9, H10 (resumen) | 6 | pluma | huella PNG | días sin VOLCAT pareados por BT11 | controles contaminados; pocos días |
| reproducir_volcat: H11, E2, H12, LECTURA_CDR | 4 | reproducir VOLCAT y pluma | huella PNG; etiqueta VOLCAT | pares de H3 y β73; escenas sin VOLCAT ±60 min | controles contaminados; terreno |
| H13 a H16, C2, C2b, H15 etapas y frentes | 11 | reproducir VOLCAT | `event_idx`; P de VOLCAT en Mauna Loa | pareo BT11 en el cuadro (valle) | pocos eventos; régimen distinto; sin control positivo |
| Tabla §3.9 (H17 a S22c), sólo resumen | 26 | variada | variada | variada | ver fila |
| Hipótesis, plan §6, respuesta vigente | 3 | | | | |
| QUE_NOS_FALTA (diagnóstico y 14 propuestas) | 15 | pluma | propone verdad fina | propone días antes del 24-10 | |
| RESPUESTA_S18 | 1 | reproducir VOLCAT | REAV | días sin REAV ni VOLCAT | estimación sin medición |
| PLAN_VALIDACION_MAGNITUD (pasos y detector del 17-11) | 6 | altura; pluma (vara VOLCAT) | PNG de altura VOLCAT | días sin VOLCAT | controles contaminados; diseño |
| PLAN_VOLCAT_PROPIO, FASE0, FASE3B | 3 | altura | ACHA, VOLCAT | | pocos eventos |
| PLAN_LUT C1 a C6 y fuera | 8 | reproducir VOLCAT | | | |
| Hoja de ruta, inventario, auditoría S15, sitio (2), auditoría bibliográfica | 6 | | | | |

Meta y Q3: en este período, toda prueba que buscó la pluma usó la huella o la ausencia de VOLCAT como verdad o
como control, salvo las de verdad fina y REAV, que son de otros frentes. Las que declaran meta "reproducir VOLCAT"
(paso 3, paso 4, H7, H9, H11, E2, H14 a H16, sitio) son legítimas como tales; las de meta "pluma" (paso 2, H3, β73,
Londres, H10, H12, H13, detector del 17-11) usan a VOLCAT como verdad sin declararlo como meta.

Unidad estadística: casi todas por píxel o por cuadro pareado; sólo H11, H12 y β73 informan un IC por día. Ninguna
del período decide con el día como unidad.

Canales y escalas: 2 km, 10 min, salvo C02 promediado a 2 km en el paso 2. Ninguna usa el sector de mesoescala (no
hubo sobre Chile, `QUE_NOS_FALTA_S19.md:228-232`).

Líneas base: 2026 únicamente (septiembre a noviembre); ninguna de 2024 o 2025 (hallazgo 101).

## VERIFICADO LIMPIO

- **Cifras de E2** en `INFORME_E2.md:42-51` contra `resultados/e2_resultado.txt:3-19`: 0 de 100, 0 de 655, 38 de 100,
  28 de 655, máximo 15, 232 de 361, sensibilidad por jornada. Coinciden.
- **Cifras de H11** en `POR_QUE...md:541-546` contra `h11_resultado.txt:72-84`: CF 0,621 y 0,662; βtot(12/11) AUC 0,582
  [0,542; 0,641], anillo 0,514; β(8,5/11) 0,453. Coinciden con el redondeo.
- **Cifras de H12** en `POR_QUE...md:604-614` contra `h12_resultado.txt:5-11`: AUC 0,581 [0,543; 0,710], anillo 0,491;
  T3 0,758 y 0,515; cumbres 0,348. Coinciden.
- **Sitio de VOLCAT**: la tabla de `sitio_volcat\INFORME.md:13-20` contra `resultados/resumen.json` (41, 40, 36; 0,2188;
  0,4737; 0,1094; 0,2292; 3,07 px). Coincide.
- **Marcas de VOLCAT** en `sitio_volcat\INFORME.md:93-96` contra el CSV de Grafana: 30 marcas de ceniza y 2 de VCB, con
  las fechas que el informe da. Coincide.
- **Lista de "no VIIRS" en los criterios** del período: presente en H11, E2, H12, etapa 2 y nube tenue; ninguna prueba
  del período la violó.
- **Catálogo RNVV (decisión del 18-11)**: la validación de magnitud usó Reventador, Cotopaxi y Sabancaya el 16-11, antes
  de la decisión, declarados "fuera del catálogo operacional" (`PLAN_VALIDACION_MAGNITUD.md:102-105`). No hay violación.
- **Criterio antes de resultado**: todos los informes del período lo declaran con commit; sólo verifiqué por
  `git blame` el orden del informe madre, no el de cada criterio (AUDITORIA_S15 §5 lo verificó en seis carpetas).
- **Guiones**: `'\u2014' in t` y `'\u2013' in t` dan False en `CENSO.md` y en `censo.csv` (comprobado con Python).

## SIN DATO

- Los scans exactos de las falsas alarmas de V2 y del bosque de E2: `por_scan_V2.csv` se perdió con el scratchpad
  `det`; E2 no guarda predicciones por escena. Sin eso no puedo decir si coinciden minuto a minuto con las marcas de
  VOLCAT (102, 104).
- Si las marcas Grafana del 27-10 y del 12-11 son objetos anclados al cráter: los NetCDF de esos días ya no están en
  SSEC y no bajé nada.
- La hora de paso de VIIRS sobre Chillán y su utilidad real como verdad de tarde (105): no medida.
- Si las pruebas de 2025 en adelante (S23 a S32, otro frente) repitieron alguna vía de la lista de §6 contra un fondo
  sin pluma: no lo censé; lo deja abierto el hallazgo 101.
- Contenido de los PDF de la raíz y de `D:\goes_notas\s21\biblio\*.txt`: no los abrí; las citas de literatura de este
  informe vienen de los documentos del repo.
