# S33, frente C2: censo y hallazgos de las pruebas del 17 al 23-11-2026

- Hora del servidor al empezar (`date -u`): Tue Dec 1 20:01:05 UTC 2026.
- Commit medido: `c69ee52a61901dc7e215388f94d738f78aae6a37` (HEAD del worktree `s33-auditoria-1d44bf`; base declarada origin/main 976efa4). Nada se modificó fuera de `docs\own_volcat\s33_auditoria\c2\`.
- Modelo y esfuerzo: Claude Opus 5.5 (`claude-opus-5-5`), esfuerzo por defecto de la sesión (el encargo no fijó otro).
- Qué NO miré: `docs\own_volcat\s33_auditoria\PLAN.md` (prohibido); las carpetas de C1 (`sitio_volcat`, `reproducir_volcat`, `lut_h15`) y de C3 y C4 (`s20b` en adelante) salvo para seguir una referencia puntual (citada donde se usa); no reejecuté ningún script de las carpetas auditadas (los insumos están en `D:` y en scratchpads borrados, y el encargo no permite bajar datos); no leí completos los criterios de H19, H20a, H21, H22, H23, H24, H26 a H29 (leí sus INFORME completos o casi completos y los bloques de criterio que cito); no leí completo el INFORME de H28 (líneas 1 a 120 y las que cito) ni el de H29 (líneas 1 a 165).
- Archivos: este informe y `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s33-auditoria-1d44bf\docs\own_volcat\s33_auditoria\c2\censo.csv` (40 filas, escrito con el módulo `csv` de Python). Todas las rutas de evidencia son relativas a `docs\own_volcat\` del worktree salvo que digan otra cosa.

## En una pantalla

1. Censo de 30 carpetas del 17 al 23-11: 40 filas. 17 buscaban la pluma, 18 reproducían o validaban a VOLCAT, 2 medían estado térmico, 3 son infraestructura o revisión. Ninguna violó una decisión de Nicolás.
2. Lo más grave (201, G5): la vía "canales solares en el nacimiento" (H1) quedó cerrada como "falsada" con un paso 2 sobrepareado por BT11 y con 45 de 46 controles en días con VOLCAT, más un paso 4 cuyos cuadros nocturnos son continuaciones de una cadena nacida de día (H7, H28). La razón de reflectancias 3,9/0,65 µm (NRAT), la que más usan las tablas de día de VOLCAT (`h18_modo_dia/LECTURA_DIA.md:10-14`), no se volvió a medir nunca en Chillán.
3. Al menos nueve resultados dan BTD o β del lado ceniza (0,1 a 0,4 K, AUC 0,61 a 0,70, z hasta -2,44), cada uno bajo su propio umbral, y ninguna prueba los juntó (202). El hilo de 8,4 µm (203) y la única SEÑAL con verdad del OVDAS (E8, 204) se cerraron sin regla escrita.
4. Supuestos repetidos sin probar: "día sin VOLCAT = día sin pluma", "la huella de VOLCAT es la pluma", "β = 0,70", "la pluma enfría". Tras la decisión H6 del 19-11 (observación del OVDAS: muchos días con pulsos) nueve pruebas más siguieron definiendo nulos por ausencia de VOLCAT (208).
5. Limpio: la parte "reproducir VOLCAT" (H14, H16, H18 a H20c, H28), H9 rayos, el indicador VRP nocturno y C2 se sostienen contra su propia vara; los cierres que sí caen son los que extrapolan de VOLCAT o de controles contaminados a "el IR de 2 km no ve la pluma".

## Censo resumido (detalle por columna en `censo.csv`)

| id | carpeta | fecha | meta | veredicto | clase Q4 |
|---|---|---|---|---|---|
| P17-A | pruebas_17_18nov | 17-11 | pluma | FALSADA (paralaje) | controles contaminados; busca sólo frío |
| P17-B | pruebas_17_18nov | 17-11 | pluma | FALSADA (8,5 µm, AUC 0,26) | controles contaminados (nulo nublado) |
| P18-paso2 | pruebas_17_18nov | 18-11 | pluma (mecanismo VOLCAT) | FALSA (AUC 0,50) | controles contaminados; sobrepareo |
| P18-paso3 | pruebas_17_18nov | 18-11 | reproducir VOLCAT | NO CONCLUYENTE (R 3,19) | otra: dominado por el 16-11 |
| P18-paso4 | pruebas_17_18nov | 18-11 | reproducir VOLCAT | H1 FALSADA como explicación completa | otra: nocturnos son continuaciones |
| P18-A28oct | pruebas_17_18nov | 18-11 | pluma | FALSA H4 (BTD) / corrimiento no explicado (BT11) | pocos eventos |
| VM | validacion_magnitud | 18-11 | reproducir VOLCAT (altura) | sin magnitud: detección vacía 109 de 110 | diseño que no puede ganar |
| H3 | h3_h7 | 19-11 | pluma (mecanismo VOLCAT) | NO CONCLUYENTE | controles contaminados; terreno GFS |
| H7 | h3_h7 | 19-11 | reproducir VOLCAT | FALSADA | pocos eventos; instrumento insensible |
| B73 | beta73 | 19-11 | pluma (mecanismo VOLCAT) | NO CONCLUYENTE noche, SE FALSA día | controles contaminados; dependencia entre cuadros |
| LON | vaac_londres | 19-11 | pluma | NO CUMPLE | controles contaminados; pluma bajo resolución |
| H9-calor | calor_rayos | 19-11 | reproducir VOLCAT | SE FALSA (momento); contexto encendido | pocos eventos |
| H9-rayos | calor_rayos | 19-11 | reproducir VOLCAT | SE FALSA | ninguna |
| H10-dir | direccion_pluma | 19-11 | ubicar huella VOLCAT con REAV | NO CONCLUYENTE | pocos eventos |
| H10-S | direccion_pluma | 19-11 | pluma (verdad REAV) | "tampoco ahí" (AUC 0,684 y 0,698 contra 0,70) | controles contaminados; pocos eventos |
| H13 | temporal_h13 | 20-11 | pluma (mecanismo VOLCAT) | SE FALSA | diseño que no puede ganar; controles contaminados |
| H14 | eventos_h14 | 21-11 | reproducir VOLCAT | compatible, sin fuerza | pocos eventos |
| C2 | mauna_loa_c2b | 21-11 | infraestructura | CUMPLE | ninguna |
| C2b | mauna_loa_c2b | 21-11 | reproducir VOLCAT | NO CONCLUYENTE | nubes |
| H16 | h16_objeto | 21-11 | reproducir VOLCAT | NO SEPARA | ninguna |
| H17-T | h17_regla_propia | 21-11 | estado térmico | NO RECUPERA | pocos eventos |
| H17-P | h17_regla_propia | 21-11 | pluma con VOLCAT como verdad | NO SEPARA DEL FONDO | controles contaminados; línea base con nube |
| H18 | h18_modo_dia | 22-11 | reproducir VOLCAT | NO VALIDA | otra: la P alta no sale de tablas |
| H19 | h19_objeto_fuego | 22-11 | reproducir VOLCAT | REPRODUCE EN PARTE | ninguna |
| H20a | h20a_campos_evento | 22-11 | reproducir VOLCAT | CONFIRMADO (R1, R2) | ninguna |
| H20b | h20b_kirishima | 22-11 | reproducir VOLCAT | descriptivo | pocos eventos (1) |
| H20c | h20c_kirishima_luz | 22-11 | reproducir VOLCAT | SEGUIMIENTO 4 de 4 | pocos eventos (1) |
| H21 | h21_vaac | 22-11 | validar VOLCAT | NO COINCIDE (3 de 30) | ninguna |
| VRP | vrp_nocturno | 22-11 | estado térmico | VALIDA | pocos eventos (6 noches) |
| H22 | h22_pluma_desprendida | 22-11 | pluma | SIN SEÑAL IR medible a más de 30 km | pluma bajo resolución; pocos días placebo |
| H23 | h23_inyeccion | 22-11 | pluma (cota) | FALSADA EN PARTE; 3 km se sostiene; tarde SIN DATO | otra: circular; nubes |
| H24 | h24_pulsos_reav | 22/23-11 | pluma (verdad REAV) | NO CONCLUYENTE | nubes; controles contaminados; pocos eventos |
| H24v | h24_verano | 23-11 | pluma (verdad REAV) | PENDIENTE (prospectivo) | controles contaminados por diseño |
| H25 | h25_e6_gfs | 23-11 | pluma (verdad REAV) | SIN SEÑAL (capa); franja sin poder | pluma bajo resolución (franja) |
| H26 | h26_seguidor_volcat | 23-11 | reproducir VOLCAT | SIN PODER | nubes; línea base con nube |
| H27 | h27_fondo_espacial | 23-11 | pluma (verdad REAV) | INVÁLIDO | otra: nulo de cumbres no transfiere |
| H28 | h28_regla_seguimiento | 23-11 | reproducir VOLCAT | EN PARTE / COMPATIBLE | ninguna |
| H29 | h29_pluma_0811 | 23-11 | pluma | SEÑAL M1 (atribución SOSPECHA); M2 NO CONCLUYENTE | controles contaminados; pocos |
| REV-H13H17 | revision_h13_h17_nube | 23-11 | revisión | H13 en pie; física de H17 cae (-0,81 K) | ninguna |
| REV-S20H29 | revision_s20_h29 | 23-11 | revisión | NO CONCLUYENTE (p 0,095); sensibilidad p < 0,0001 | pocos eventos |

Ya identificado por el propio programa, y por eso no lo repito como hallazgo nuevo salvo donde un cierre sigue en pie: controles de las pareadas en días activos (MET-01, `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:731-743`), el pareo por BT11 anula la BT11 (MET-02, `s20c_controles_limpios/criterio_2026-11-23.md:71-72`), la huella PNG corrida un píxel (MET-03 y `eventos_h14/INFORME_H14.md:54-61`), la línea base nublada de H17 (`revision_h13_h17_nube/INFORME.md:3-9`) y "todo control sin actividad de sep-nov 2026 tenía pluma, fondos de H23/H24/H29" (`STATUS.md:1813`).

## Hallazgos (ordenados por gravedad)

### 201. La vía "canales solares en el nacimiento" (H1) quedó cerrada sin haberse probado
- PREGUNTA: Q1, Q2, Q3 y cierre.
- ARCHIVO:LÍNEA: `pruebas_17_18nov/resultados/paso2_resultado.txt:49-58`; conteo de días de control en el mismo archivo (script mío: `grep -o "control dia [0-9]*" | uniq -c` da 29 del 13-11, 16 del 12-11, 1 del 09-11); `calor_rayos/resultados/frames_calor.csv` (recuento mío por día: 12-11 con 12 cuadros "otro", 13-11 con 21 "otro"); `pruebas_17_18nov/resultados/paso4_resultado.txt:9-10,16`; `h3_h7/INFORME_H7.md:47`; `h28_regla_seguimiento/INFORME.md:59`; `eventos_h14/INFORME_H14.md:16-19`; `h18_modo_dia/LECTURA_DIA.md:14`; `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:70-71` y `:757`.
- QUÉ PASA: H1 se declaró falsada con dos patas. (a) Paso 2: el control "decide" es el día sin VOLCAT más parecido en BT11, y 45 de 46 caen el 12 o el 13-11, días con objetos de VOLCAT en el catálogo de H9; el pareo por la misma BT11 que la pluma modifica iguala lo que se quiere medir (sin pareo, la razón 3,9/0,65 da AUC 0,701 y r065 0,291, |AUC-0,5| = 0,209, sobre el umbral de "apoya" de 0,20; tampoco es válido, porque mezcla cielos nublados). (b) Paso 4: los 3 pares nocturnos del 29-10 son continuaciones de la cadena que H7 hace nacer el 28-10 a las 19:20 UTC, de día, y H28 mostró que VOLCAT continúa objetos sin exigir señal. Los 4 nacimientos de Chillán con archivo de evento (13-11 19:00, 14-11 12:40, 14-11 16:30, 18-11 10:10 UTC) son diurnos o al amanecer.
- QUÉ CAMBIA: "VOLCAT no necesita luz solar" vale para el seguimiento, no para el nacimiento. La razón NRAT (3,9 µm reflejado sobre 0,65 µm), que en las tablas de día de VOLCAT lleva la razón ceniza/nube de 2,2 a 193 en el tramo de emisividad de Chillán, sólo se midió en el paso 2. S21b y S31f usaron C02 y C05, no 3,9 µm (grep mío de `C07|3,9` en s2* y s3*: sólo aparece como calor). La vía queda SIN PROBAR, no falsada. También pierde apoyo `h16_objeto/INFORME.md:139-141`, que descarta las tablas de día citando el AUC 0,50 del paso 2.
- CÓMO REPRODUCIRLO: leer las líneas citadas; `grep -o "control dia [0-9]*" pruebas_17_18nov/resultados/paso2_resultado.txt | sort | uniq -c`; recuento por día de la columna `clase` de `frames_calor.csv`.
- CONFIANZA: CONFIRMADO en los hechos (pareo, días, continuaciones, horas de nacimiento); la reapertura es inferencia.
- GRAVEDAD: 5.

### 202. Nueve resultados del período dan la BTD (o β) del lado ceniza y ninguna prueba los juntó
- PREGUNTA: Q4 (diseño por umbral individual con pocos eventos) y cierre.
- ARCHIVO:LÍNEA: `direccion_pluma/INFORME.md:97-98` (sector REAV, AUC 0,684 [0,63; 0,74] y 0,698 [0,64; 0,75]; sector opuesto 0,561 y 0,572); `temporal_h13/INFORME_H13.md:62` (un solo cuadro, BTD AUC 0,612 [0,507; 0,692]); `vaac_londres/INFORME.md:98,102` (P - C +0,13 con C14 y +0,18 con C13); `h24_pulsos_reav/resultados/h24_episodios.csv` fila E8 (z -2,26, clase SEÑAL); `h27_fondo_espacial/INFORME.md:84-87` (E10 a E13: E de -0,18, -0,13, -0,17 y -0,04 K, z -1,86 a -2,44); `h17_regla_propia/INFORME.md:130` (ΔBTD -0,19 K); `h3_h7/INFORME_H3.md:129-131` (β12/11 "dirección más ceniza en los tres casos"); `h29_pluma_0811/INFORME.md:146` (M1 -0,372 K, SEÑAL); `revision_s20_h29/INFORME.md:24` (más de 15 km, p < 0,0001).
- QUÉ PASA: cada prueba tiene su umbral (AUC ≥ 0,70, z ≤ -2) y casi todas quedan justo bajo él, siempre del lado ceniza. En sentido contrario o nulo sólo hay H22 (+0,08 K), H25 (+0,06 K), E1, E6 y E7 de H24 (≈ 0) y los eventos de H23 (-0,12 a +0,12 K).
- QUÉ CAMBIA: el rótulo agregado "el IR de 2 km no ve la pluma" se apoya en sumar negativos individuales; la lectura alternativa, "firma débil y sistemática de 0,1 a 0,4 K, bajo el poder de cada prueba", no se probó con una regla escrita antes. No son pruebas independientes (comparten días, cachés y controles), así que no hago la cuenta: queda como vía.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: SOSPECHA (los números están CONFIRMADOS; el patrón es mi lectura).
- GRAVEDAD: 4.

### 203. El hilo de 8,4 µm aparece tres veces y nunca tuvo criterio propio
- PREGUNTA: Q2 y cierre.
- ARCHIVO:LÍNEA: `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:201-205` (prueba B, AUC 0,26, "falsada" contra un nulo nublado) y `:761` (H5 "Falsada hoy"); `vaac_londres/INFORME.md:127-131` (d87 baja 0,34 K contra el control pareado) y `:179-183` (pide criterio nuevo); `h22_pluma_desprendida/INFORME.md:246-255` (post hoc: ΔBTD(8,4-11,2) 0,20 K más baja, AUC 0,63, bajo el 93 % de las huellas corridas).
- QUÉ PASA: la única prueba con regla (B) usó un nulo de días nublados que la propia nota invalida; las dos que vieron algo fueron post hoc o secundarias. Ningún criterio posterior usa C11 como anomalía (grep mío de `8,4|C11` en los criterios de s2* y s3*: 0 coincidencias).
- QUÉ CAMBIA: H5 está rotulada "falsada" sin prueba válida; el término 8,4 µm (ceniza o SO2) queda SIN PROBAR.
- CÓMO REPRODUCIRLO: leer las líneas citadas; `grep -lE "8,4|C11" docs/own_volcat/s2*/criterio*.md docs/own_volcat/s3*/criterio*.md`.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 4.

### 204. La única SEÑAL con verdad del OVDAS (E8) se degradó con una variante que su propia regla declaró inválida
- PREGUNTA: Q4 y cierre.
- ARCHIVO:LÍNEA: `h24_pulsos_reav/INFORME.md:36-41`; `h24_pulsos_reav/resultados/h24_episodios.csv` fila E8 (`clase` SEÑAL, `chillan_D2_esperada_z` -2,264, `antuco_D2_esperada_z` -1,063); `h24_pulsos_reav/resultados/h24_explorar.csv` filas E8 (Antuco -2,061 y -2,191; Chillán -3,287 y -2,374); `h24_pulsos_reav/resultados/h24_explorar_resumen.json` (`veredicto_exploratorio` "INVÁLIDO", falsas alarmas 8 de 61 y 7 de 61).
- QUÉ PASA: con el criterio, E8 es SEÑAL y Antuco pasa (z -1,06). "No sobrevive" sale de la enmienda exploratoria con fondo de dos meses, que falla su umbral de falsas alarmas (13,1 % y 11,5 %); en esa misma variante Chillán da z -3,29, más extremo que Antuco.
- QUÉ CAMBIA: el informe tiene derecho a advertir del tiempo regional, pero el rótulo que circula ("con verdad del OVDAS los pulsos medibles no dejan firma IR", `STATUS.md:2347`) borra la única SEÑAL pre-registrada. Lectura justa: E8 = SEÑAL con advertencia; vía abierta.
- CÓMO REPRODUCIRLO: abrir las dos tablas CSV en las filas E8 y el JSON.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 4.

### 205. H13 concluye que "lo temporal no rescata", con un diseño que cancela una pluma persistente
- PREGUNTA: Q4 (diseño que no puede ganar) y cierre.
- ARCHIVO:LÍNEA: `temporal_h13/INFORME_H13.md:33-35` (cierre general), `:62` (un cuadro solo, BTD 0,612), `:74-77` ("una pluma que ya estaba antes no cambia").
- QUÉ PASA: las 18 variables son diferencias contra el cuadro anterior o la mediana de los tres previos. Una pluma que está en los cuatro tiempos se resta sola; el propio informe lo explica en 74-77 y la misma tabla muestra que el valor de un solo cuadro sí se corre (0,612, IC sobre 0,5).
- QUÉ CAMBIA: el veredicto "SE FALSA" vale para "la pluma aparece o cambia en 10 a 30 min", no para "no hay señal propia ni quieta ni en movimiento". La revisión S19e lo mantuvo en pie con 30 pares (`revision_h13_h17_nube/INFORME.md:5-7`) sin tocar este punto.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 4.

### 206. Después de que H10 mostró que la huella de VOLCAT no sigue el viento, las pruebas siguieron midiendo dentro de ella
- PREGUNTA: Q3 y Q1.
- ARCHIVO:LÍNEA: `direccion_pluma/INFORME.md:26-30` (la huella queda siempre entre S y E mientras el viento gira del N al SE) y `:140-141` ("No repetir: buscar la señal dentro de la huella VOLCAT con otro índice espectral sin antes preguntar si la huella está donde va el viento"); `h20a_campos_evento/INFORME.md:30-32` (la huella es el grupo de alerta; en Fuego 82 % de sus píxeles con P < 0,05); mediciones posteriores dentro de la huella: `temporal_h13/INFORME_H13.md:22` (20-11), `h17_regla_propia/INFORME.md:124-130` (21-11), `h22_pluma_desprendida/INFORME.md:43-46,65-68` (22-11), `h26_seguidor_volcat/INFORME.md:6-12` (23-11), `h29_pluma_0811/INFORME.md:3-7` (23-11).
- QUÉ PASA: la huella de VOLCAT es un objeto seguido, no una medición de dónde hay ceniza, y su posición no responde al viento; aun así siguió siendo la población que decide.
- QUÉ CAMBIA: los "sin señal en la huella" de H13, H17-P, H22 y H26 miden el objeto de VOLCAT, no la pluma. H22 (pluma "desprendida" a más de 30 km) puede estar midiendo píxeles que VOLCAT arrastra por seguimiento (H28) y no ceniza.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 4.

### 207. Todos los controles positivos inyectan ceniza "típica" (β 0,70): el "poder pleno" sólo vale para ella
- PREGUNTA: Q1.
- ARCHIVO:LÍNEA: `h22_pluma_desprendida/INFORME.md:203`; `h23_inyeccion/INFORME.md:252-256` (con β 0,95 la BTD baja a AUC 0,71 a 0,76 y no pasa 0,80 en ninguna celda de cumbre); `h24_pulsos_reav/INFORME.md:125`; `h25_e6_gfs/INFORME.md:72`; `h27_fondo_espacial/INFORME.md:112`; `h29_pluma_0811/INFORME.md:122`; `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:73-74` (observación del OVDAS, N. Mendoza, 19-11-2026: columnas de gas y ceniza).
- QUÉ PASA: las seis pruebas declaran el supuesto en sus límites, pero los resúmenes no: "SIN SEÑAL con poder pleno" de E6 (`h24_pulsos_reav/INFORME.md:3-6`; `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:706-707`).
- QUÉ CAMBIA: para una pluma rica en vapor y SO2 (β cerca de 1) las pruebas de BTD de H22 a H27 no tienen el poder que declaran; E6 queda SIN PODER para ese tipo de pluma.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 4.

### 208. Tras la decisión H6 del 19-11 (observación del OVDAS: muchos días con pulsos), nueve pruebas siguieron armando nulos y fondos por ausencia de VOLCAT
- PREGUNTA: Q5, Q1 y Q3.
- ARCHIVO:LÍNEA: `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:73-74` (observación del OVDAS, N. Mendoza, 19-11-2026); `temporal_h13/INFORME_H13.md:123-125`; `h17_regla_propia/INFORME.md:110-112`; `h22_pluma_desprendida/INFORME.md:88-90` ("días placebo ... sin ceniza VOLCAT"); `h23_inyeccion/INFORME.md:40` ("sin eventos VOLCAT conocidos (21-09 al 23-10)") y `:274`; `h24_pulsos_reav/enmienda_posthoc_1_2026-11-22.md:14-16`; `h25_e6_gfs/INFORME.md:24-25`; `h26_seguidor_volcat/INFORME.md:41-42`; `h27_fondo_espacial/INFORME.md:17-19`; `h29_pluma_0811/INFORME.md:108-110,120`; `STATUS.md:1813` (24-11: todo control sin actividad de sep-nov 2026 tenía pluma, incluidos H23, H24 y H29).
- QUÉ PASA: la frase del 19-11 ya implicaba controles con pluma; el reconocimiento formal llegó el 23 y 24-11 y sólo alcanzó a las pareadas (S20c) y a la lista de STATUS. H22, H25, H26 y H27 no están en esa lista, y los resúmenes de E6 y de la cota de H23 no llevan la salvedad.
- QUÉ CAMBIA: los "SIN SEÑAL" de E1, E6, E7 (H24, H25) y la frase "la pluma real queda bajo el límite" de H23 comparan contra nulos que también tenían pluma; el sesgo va hacia SIN SEÑAL.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 4.

### 209. H26 cierra "este camino" con un SIN PODER y con la línea base nublada que la revisión S19e ya corrigió
- PREGUNTA: cierre y Q1.
- ARCHIVO:LÍNEA: `h26_seguidor_volcat/INFORME.md:6-8` (SIN PODER), `:65` (cita "1,3 K más tibios"), `:151` ("Este camino queda cerrado"); `h26_seguidor_volcat/scripts/h26_seguidor.py:6,26-27,170` (usa `h17_pluma.base`); `h17_regla_propia/scripts/h17_pluma.py:61` (percentil 75); `revision_h13_h17_nube/INFORME.md:8-9,33` (con base despejada la huella queda 0,81 K más fría); `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:750-751`.
- QUÉ PASA: los candidatos de H26 (≥ 1 K más fríos que la base) salen de la misma base que la revisión mostró sesgada por nube; H26 no se rehízo y su variante R2 se diseñó con el dato superado (`h26_seguidor_volcat/criterio_2026-11-23.md:76-78`).
- QUÉ CAMBIA: el cierre es DÉBIL: un SIN PODER no cierra un camino, y con base despejada parte de la huella queda del lado frío.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 4.

### 210. H7 "falsada" sólo dice que tres instrumentos poco sensibles no ven la semilla
- PREGUNTA: cierre, Q4 (pocos eventos) y Q1.
- ARCHIVO:LÍNEA: `h3_h7/INFORME_H7.md:30-32` (señales: BTD < -1 K, hot spot FDCF, enfriamiento ≥ 2 K), `:58-68` (FDCF 0 % en la línea base; crecimiento en 19 a 61 % de los scans sin objeto); `vrp_nocturno/INFORME.md:48-50` (FDCF 0 de 624 cuadros nocturnos con el cráter caliente); `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:84`.
- QUÉ PASA: con 3 episodios, (a) usa el umbral de Prata que tampoco abre en Sabancaya (213), (b) usa un producto ciego al calor de Chillán, (c) dispara en el fondo. La huella de (a) era la PNG sin corregir (MET-03).
- QUÉ CAMBIA: EN PARTE: la semilla no tiene señal según esos tres instrumentos; no está medida con el indicador VRP propio ni con anomalía de fondo despejado.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 211. "No hay nada que aflojar" (H9) y "se agotan los mecanismos espectrales" se apoyan en pruebas después invalidadas
- PREGUNTA: cierre.
- ARCHIVO:LÍNEA: `calor_rayos/INFORME.md:34-38` y `:170-171`; `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:100` (19-11, tras β73 y Londres) y `:714` (S20c: paso 2, β73 y Londres inválidas; H3 y H13 sin poder).
- QUÉ PASA: las dos frases resumen pruebas cuyos controles tenían pluma.
- QUÉ CAMBIA: DÉBIL; el "modo volcán activo" (calor como compuerta para aflojar umbrales) no está descartado por H9, sólo como gatillo de momento.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 212. H22 declara la pluma "transparente" con un piso de detección del orden de la pluma que se estimó después
- PREGUNTA: Q4 (pluma bajo la resolución; pocos días placebo) y cierre.
- ARCHIVO:LÍNEA: `h22_pluma_desprendida/INFORME.md:207-211` (marca ε 0,10 a 255 K y ε 0,15 a 270 K; no marca ε 0,05), `:141-143` (sólo 3 de 15 días placebo con ese cielo), `:65-68`; `h29_pluma_0811/INFORME.md:56-60` (f·ε ≈ 0,12).
- QUÉ PASA: "transparente para el IR de 2 km" es en rigor "bajo ε 0,10 a 0,15 con β 0,70 y 3 días de comparación".
- QUÉ CAMBIA: EN PARTE; el resultado es compatible con una pluma de f·ε 0,12 que la prueba no podía ver.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 213. La compuerta común BTD < -1 K no abre ni en las plumas de Sabancaya
- PREGUNTA: Q1 y Q4 (diseño que no puede ganar).
- ARCHIVO:LÍNEA: `validacion_magnitud/tabla.md` (109 de 110 scans `no_plume` en los tres métodos); `PLAN_VALIDACION_MAGNITUD.md:298-312` (Sabancaya 01-11 con BTD mínima -0,56 K); `src/process/ash_detection.py:98-104`; `h3_h7/INFORME_H7.md:30`.
- QUÉ PASA: el umbral de Prata (1989), heredado del dashboard, es la compuerta de los tres métodos de altura y la señal (a) de H7; no abrió en plumas de 6 a 8 km de otro volcán.
- QUÉ CAMBIA: toda conclusión del tipo "no hay BTD < -1 K" no distingue a Chillán de plumas grandes y ricas en gas; el criterio sirve para ceniza densa, no para este régimen.
- CÓMO REPRODUCIRLO: leer la tabla y las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 214. La banda de 10,3 µm (C13) separó mejor en Londres y nunca se siguió
- PREGUNTA: Q2.
- ARCHIVO:LÍNEA: `vaac_londres/INFORME.md:102` (L0 C13, P - C +0,18 contra +0,13 con C14) y `:136-141` (con C13 la cola de falsas alarmas del disco cae de 25 % a 6 %).
- QUÉ PASA: C13 aparece sólo en Londres (conteo mío de scripts del período: 3 archivos con C13).
- QUÉ CAMBIA: una BTD 10,3 - 12,3 µm, menos afectada por vapor, quedó sin probar en Chillán.
- CÓMO REPRODUCIRLO: leer las líneas; `grep -rlE "\bC13\b" --include=*.py` en las carpetas del período.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 215. La dirección del sector (octante del REAV o viento GFS) se supone y no se comprueba
- PREGUNTA: Q1.
- ARCHIVO:LÍNEA: `direccion_pluma/INFORME.md:126-128` (el REAV es un octante leído de cámara); `h24_pulsos_reav/INFORME.md:122-124` (E6: REAV a 62° del GFS); `h25_e6_gfs/INFORME.md:67-69` (fuera de los dos sectores no se miró); `h27_fondo_espacial/INFORME.md:109-111`; `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:48` (25-10: la pluma fina iba al OSO, no al SE del REAV).
- QUÉ PASA: cuatro pruebas eligen el sector por una dirección que, en el único día con verdad fina, estaba equivocada.
- QUÉ CAMBIA: los SIN SEÑAL por sector (E1, E6, E7, E11, E13) dependen de esa elección.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 216. El registro prospectivo de verano repite la exclusión por VOLCAT y REAV, que con pluma diaria no deja días limpios
- PREGUNTA: Q5 y Q4 (controles contaminados por diseño).
- ARCHIVO:LÍNEA: `h24_verano/REGISTRO_PROSPECTIVO.md:16-18,24-25`; `STATUS.md:1813`.
- QUÉ PASA: se escribió el 23-11, un día antes de "todos los días tienen pluma"; si se corre tal cual en dic-feb, el nulo será de días con pluma chica no marcada.
- QUÉ CAMBIA: la "única vía limpia" para la tarde (H24 §7, H27 §5) no es limpia mientras dure la erupción; necesita una enmienda antes de diciembre (fondo de otro año o cumbres que pasen T1).
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 217. Veredictos "se falsa" con tres episodios o tres noches
- PREGUNTA: Q4 (pocos días o eventos).
- ARCHIVO:LÍNEA: `h3_h7/INFORME_H7.md:52-54` (regla sobre 3 episodios); `calor_rayos/INFORME.md:103,111-112` (16 positivos en 3 noches, IC [0,20; 0,64]); `beta73/INFORME_beta73.md:111-113` (5 de 7 pares de una noche, 3 con el mismo control).
- QUÉ PASA: los informes lo advierten, pero los rótulos que pasan a `POR_QUE` dicen "falsada".
- QUÉ CAMBIA: son "sin evidencia a favor con n de 3", no falsaciones.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 218. El documento madre mantiene "falsada" para H1 y H5 sin la salvedad de S20c
- PREGUNTA: cierre (documentación).
- ARCHIVO:LÍNEA: `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:70-71`, `:757`, `:761` frente a `:714`.
- QUÉ PASA: la tabla de hipótesis y el resumen siguen diciendo que los canales solares "no distinguen" (AUC 0,50) y que el 8,5 µm está falsado, mientras la fila de S20c del mismo documento declara inválido el paso 2.
- QUÉ CAMBIA: quien lea el resumen no reabre H1 ni H5.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 2.

### 219. El "1,3 K más tibia" de H17 sigue citado sin nota en H22 y H26
- PREGUNTA: Q1 (documentación).
- ARCHIVO:LÍNEA: `h22_pluma_desprendida/criterio_2026-11-22.md:88`; `h26_seguidor_volcat/criterio_2026-11-23.md:77`; `h26_seguidor_volcat/INFORME.md:65`; `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:750-751` (declara superadas esas citas).
- QUÉ PASA: las citas quedan en los informes de origen sin remisión a la revisión.
- QUÉ CAMBIA: sólo lectura; el efecto en H26 está en 209.
- CÓMO REPRODUCIRLO: `grep -rn "1,3 K" docs/own_volcat --include=*.md`.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 2.

### 220. Bandas, resoluciones y cadencias que el período nunca usó
- PREGUNTA: Q2.
- ARCHIVO:LÍNEA o SALIDA: conteo mío de scripts `.py` del período que nombran cada banda: C01 0, C02 2, C03 a C06 0, C07 9, C08 y C09 0, C10 11, C11 29, C12 0 (las 6 coincidencias del primer conteo eran `b12`, nombre de variable), C13 3, C14 51, C15 32, C16 0; `pruebas_17_18nov/criterio_paso2_canales_solares_2026-11-18.md:11` (C02 de 0,5 km promediado a 2 km); `temporal_h13/INFORME_H13.md:117-118` (mesoescala de 1 min no usada); `h18_modo_dia/LECTURA_DIA.md:34` (β 11/13,3 en cero en las tablas de VOLCAT).
- QUÉ PASA: ninguna prueba usó vapor de agua de 6,2 y 6,9 µm, 9,6 µm, 13,3 µm, 1,6 µm ni el 0,64 µm a su resolución nativa; todas son de 10 min de disco completo y de GOES-19 solo; el fondo es siempre de 2026.
- QUÉ CAMBIA: inventario para ordenar vías; lo más cercano a la pregunta es el 0,64 µm a 0,5 km y la mesoescala (decisión pendiente de Nicolás, `STATUS.md:1911`).
- CÓMO REPRODUCIRLO: el bucle `grep -rlE` por banda sobre las carpetas del período.
- CONFIANZA: CONFIRMADO para el conteo; un nombre de banda no detectado por mi expresión podría faltar.
- GRAVEDAD: 2.

### 221. La regla de "cráter visible" de H9 saca justo los cuadros con pluma fría sobre el cráter
- PREGUNTA: Q4 (otra: selección).
- ARCHIVO:LÍNEA: `calor_rayos/INFORME.md:50-52` (cuadro fuera si BT14 del cráter queda más de 4 K bajo el cielo despejado empírico).
- QUÉ PASA: una columna opaca sobre el cráter cumple esa condición y queda como "no visible".
- QUÉ CAMBIA: poco en H9 (mide calor, no pluma), pero el mismo filtro no sirve para preguntas de pluma.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: SOSPECHA (no medí cuántos cuadros con VOLCAT cayeron por esa regla).
- GRAVEDAD: 2.

## Cierres declarados en el período, clasificados

| Cierre | Dónde | Clase | Por qué |
|---|---|---|---|
| H1 canales solares "falsada" | `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:757` | DÉBIL | 201 |
| H5 8,5 µm "falsada hoy" | `POR_QUE...:761` | DÉBIL | 203 |
| H4 paralaje "falsada" | `POR_QUE...:760` | EN PARTE | busca sólo frío corrido; H14 encontró el corrimiento de la PNG en sentido opuesto al paralaje |
| H3 "ni M ni E separan" | `h3_h7/INFORME_H3.md:12` | EN PARTE | controles con pluma (MET-01) y terreno GFS |
| H7 "falsada" | `h3_h7/INFORME_H7.md:40` | EN PARTE | 210 |
| β73 "C10 mide el tiempo, no la pluma" | `beta73/INFORME_beta73.md:14-16` | SE SOSTIENE | el anillo y la escena lejana dan lo mismo (`:117-131`) |
| Londres "no cumple" | `vaac_londres/INFORME.md:11` | SE SOSTIENE (para el método Francis tal cual) | los filtros borran la pluma |
| "Se agotan los mecanismos espectrales" | `POR_QUE...:100` | DÉBIL | 211 |
| H9 "no hay nada que aflojar" | `calor_rayos/INFORME.md:38` | DÉBIL | 211 |
| H9 "rayos, fuera" | `calor_rayos/INFORME.md:163-164` | SE SOSTIENE | GLM contrastado con S3, 0 de 100 |
| H10 "tampoco ahí" | `direccion_pluma/INFORME.md:105` | DÉBIL | 202 |
| H10 "no repetir dentro de la huella" | `direccion_pluma/INFORME.md:140-141` | SE SOSTIENE (y no se respetó) | 206 |
| H13 "lo temporal no rescata" | `temporal_h13/INFORME_H13.md:33-35` | DÉBIL | 205 |
| H16 "ninguna de las dos ve estas plumas" | `h16_objeto/INFORME.md:153` | SE SOSTIENE (reproducir VOLCAT) | validado en Mauna Loa |
| H17 "no hay umbral que aflojar" | `h17_regla_propia/INFORME.md:63-64` | DÉBIL (ya corregido por S19e en la física) | 209, 219 |
| H18 "la pieza que falta es objeto o pluma" | `h18_modo_dia/INFORME.md:130-132` | EN PARTE | las tablas de día no validaron, así que tampoco se midieron en Chillán (201) |
| H22 "transparente" | `h22_pluma_desprendida/INFORME.md:65-68` | EN PARTE | 212 |
| H23 "la pluma real queda bajo el límite" | `h23_inyeccion/INFORME.md:302` | EN PARTE (SOSPECHA declarada) | 207, 208 |
| H24 E8 "no sobrevive" | `h24_pulsos_reav/INFORME.md:36-41` | DÉBIL | 204 |
| H24/H25 E6 "sin firma con poder" | `POR_QUE...:706-707` | DÉBIL | 207, 208, 215 |
| H25 "queda cerrada para una capa que cubra el sector" | `h25_e6_gfs/INFORME.md:5-7` | EN PARTE | vale para capa ancha con β 0,70 |
| H26 "este camino queda cerrado" | `h26_seguidor_volcat/INFORME.md:151` | DÉBIL | 209 |
| H27 "el sustituto de cumbres no sirve" | `h27_fondo_espacial/INFORME.md:51-53` | SE SOSTIENE | T1 falla por su regla |
| H21 "borde de lo que un IR de 2 km muestra" | `h21_vaac/INFORME.md:136-137` | EN PARTE | inferido de la conducta del analista del VAAC, no medido |
| Paso 4 "H1 cae como explicación completa" | `POR_QUE...:284` | EN PARTE | vale para el seguimiento, no para el nacimiento (201) |

## VERIFICADO LIMPIO

- Reproducir VOLCAT (H14, H16, H18, H19, H20a, H20b, H20c, H28): cada uno declara la meta como reproducir a VOLCAT y usa los archivos de VOLCAT como verdad de VOLCAT, no de la pluma. H16 valida la probabilidad de objeto en Mauna Loa (`h16_objeto/INFORME.md:97-101`, 126 objetos, 96,8 % dentro de una década); H20a encuentra identidad bit a bit con nulo informativo (`h20a_campos_evento/INFORME.md:82-83,97-101`); H28 deduce la regla en ajuste y la prueba en cuadros no abiertos (`h28_regla_seguimiento/INFORME.md:112-118`); H18 se declara NO VALIDA por su placebo y no aplica nada a Chillán (`h18_modo_dia/INFORME.md:86-91`). Vara: Q3 (VOLCAT como verdad legítima si la meta es reproducirlo) y pre-registro por commit citado.
- H9 rayos: GLM de Lightning-v1 contrastado contra GLM-L2-LCFA de NOAA, 26 de 26 destellos (`calor_rayos/INFORME.md:81-86`). Vara: instrumento comprobado contra la fuente cruda.
- Indicador VRP nocturno: verdad externa (MIROVA publicada por VRP Chile), 7 cumbres de control nuevas, control positivo en Sangay (`vrp_nocturno/INFORME.md:3-6,35-47`). No viola "sin VIIRS": consume la salida publicada de otro proyecto como comprobación, no cablea VIIRS en Goes. Vara: decisión de Nicolás del 13-09 y la del 24-11 (otras fuentes sólo comprueban).
- C2: el modelo radiativo repuesto da 0,000 K de diferencia y la mutación de SRF lo hace fallar con 7,24 K (`mauna_loa_c2b/INFORME_C2_C2b.md:78-80`). Vara: prueba que puede fallar.
- H21: completitud de la numeración por volcán, hash SHA-256 de los 37 textos, lector manual por falla del automático (`h21_vaac/INFORME.md:93-113`). Vara: las dos preguntas del instrumento.
- β73, diagnóstico de humedad: la diferencia de BT10-BT14 lejos de la huella acompaña al agua precipitable del GFS (ρ -0,58, p 1,4e-5, `beta73/INFORME_beta73.md:129-131`). Vara: control espacial dentro de la misma escena.
- H23: declara su circularidad, sus dos enmiendas y el sentido del sesgo (`h23_inyeccion/INFORME.md:3-8,98-101,322-328`). Vara: honestidad del rótulo (cota, no validación).
- Revisión S20 de H29: reproduce M1 con código propio a 0,0005 K (`revision_s20_h29/INFORME.md:8-11`).
- Decisiones de Nicolás: ninguna prueba del período usó VIIRS como detector (grep de "Sin VIIRS" en H7, H13 y H17); los volcanes de fuera del RNVV (Reventador, Sabancaya, Cotopaxi, Ruiz, Sangay, Fuego, Kirishima, San Cristóbal) entran sólo como casos de validación, no al catálogo; los archivos de evento de licencia restringida no se suben (`h28_regla_seguimiento/INFORME.md:17-21`, `eventos_h14/INFORME_H14.md:65-67`). Vara: decisiones del 13-09, 18-11 y 23-11 según la memoria del proyecto, ancladas en esas líneas del repo.

## SIN DATO

- No reejecuté ninguna prueba: los insumos (cachés L1b, PNG, archivos de evento) están en `D:\goes_cache`, `D:\goes_notas` o en scratchpads borrados (`pruebas_17_18nov/LEEME.md:9-19`), y el encargo prohíbe bajar de NOAA o SSEC. Todas las cifras salen de los INFORME, criterios y archivos de `resultados\` leídos, más dos recuentos míos sobre CSV guardados (`frames_calor.csv`, `paso2_resultado.txt`).
- No verifiqué si la desigualdad tri-espectral de `src/process/ash_detection.py:99,104` tiene el signo físico correcto; `vaac_londres/INFORME.md:175-178` advierte que es la inversa de la prueba 2 de Londres. Queda para quien audite `src/`.
- No medí cuántos cuadros con VOLCAT descartó la regla de "cráter visible" de H9 (221).
- No comprobé si el corrimiento de H14 (medido el 14-11 cerca del cráter) vale para el 08-11 lejos del cráter; H29 da M1 más fuerte sin corregir (-0,649 contra -0,372, `h29_pluma_0811/INFORME.md:154`).
- No pude juntar formalmente los resultados del hallazgo 202: comparten días y controles y no hay una cuenta de independencia en el repo.
- H11 y H12 (`reproducir_volcat`) son de C1: no los censé aunque varias pruebas mías los citan.
