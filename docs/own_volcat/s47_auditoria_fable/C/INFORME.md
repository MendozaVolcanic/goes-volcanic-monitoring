# S47, frente C: revisión de los cierres de S33b a S46. Informe, 28-12-2026

## 0. Encabezado

- **Commit medido:** `075b953f6155d258d6e1019a2d2a090fcf04826d` (rama `claude/s47-coordinacion`, árbol limpio al empezar).
- **Cambio durante el trabajo:** la rama recibió un merge de `main` y HEAD pasó a `cb806b2d`. Comprobé con `git diff --stat 075b953f HEAD` que no cambió ninguna carpeta del tramo, ni `STATUS.md`, ni `STATUS_HISTORICO.md`, ni `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md`, ni `CRITERIO_C.md`. En `docs/FICHA_SDA_GOES.md` cambiaron el encabezado y un bloque desde la línea 661; las líneas que cito (106 a 110 y 276 a 283) no se movieron.
- **Hora:** 28-12-2026, de 18:25 a 19:00 UTC (reloj del sistema).
- **Criterio:** `docs/own_volcat/s47_auditoria_fable/CRITERIO_C.md`, leído antes que nada. No lo toqué.
- **Población:** 28 carpetas de `docs/own_volcat/` entre `s33b_lista_ovdas` y `s46_radio_volcat`. Revisé las 28. Tres traen más de una prueba (`s34a` con sus partes A y B; `s36e_viirs` con S36e y las dos pruebas de S36f; `s38_viirs_verano` con la fase A, S38b, S38c y S38d), así que la tabla tiene 34 filas. Además revisé las diez vías del capítulo 8 de `s33_auditoria/INFORME.md`.
- **Cómo trabajé:** lectura completa de criterios, enmiendas, informes y estados de cada carpeta. Comparé las cifras que sostienen cada cierre con su archivo de resultados cuando estaba en el repositorio. Corrí cuatro scripts propios, cortos y de sólo lectura (`scripts/`, salidas en `resultados/`). No repetí ninguna medida de las sesiones.
- **Sin subagentes.**

**Qué no miré.**

- La carpeta vecina `s47_auditoria_fable/A` y `D:\goes_notas\s47`.
- Los datos de `D:\goes_notas\s36\s36a\B`, y cualquier L1b, BTD, Ash RGB o ACMF de Nevados de Chillán desde el 25-11-2026. Tampoco abrí `cubo_chillan_B.npz` de S38, ni los mapas de `s38_viirs_verano/camaras/mapas/`, ni `s38_camaras_B.json`.
- El registro de cámaras del OVDAS: sólo listé los nombres de archivo de `D:\goes_notas\s42\ovdas`. No lo abrí.
- Las tres fichas de `s35d_literatura/fichas/` (leí el informe y no las fichas enteras), las figuras PNG y JPG, y el código de los scripts salvo los fragmentos que cito.
- El panel: sólo busqué frases con `grep` en `dashboard/` y `src/`. La ficha SDA la leí en los párrafos que citan S39, S43c y Chillán.
- No calculé de nuevo ningún poder ni ninguna medida de 2026.

**Lo que debo declarar.**

1. **Tenía conclusiones previas en mi contexto.** Al empezar, la sesión me cargó sola el índice de memorias del proyecto (`MEMORY.md`), que resume en una línea cada sesión anterior (por ejemplo, que la señal de S35e sale de seis días, que S39 encontró la falla de la prueba tri-espectral, la regla de controles por geografía y que S42 quedó sin poder). También me cargó el `CLAUDE.md` del proyecto. No abrí ningún archivo de memoria ni transcripto. Cada juicio de este informe cita un documento o un dato del repositorio, pero no partí en blanco.
2. **Leí tres cifras ya publicadas de Chillán posteriores al 25-11-2026**, porque están dentro de los documentos que tenía que revisar: el valor del píxel del 27-11 en `s35a_sensibilidad/ESTADO.md` y `s35a_medida_2026-12-09.json`; la fila P08 (27-11) de `s39_control_positivo/resultados/cp_medida.json` y `diagnostico_tri_posterior.txt`; y el texto de `s38_viirs_verano/INFORME_B_camaras.md` (VIIRS del 25-11 al 07-12). No abrí datos, cubos ni imágenes de esas fechas. Esto se suma a lo que hay que declarar antes de la medida de S36a (hallazgo C04).

**Línea base.** No conozco los dos defectos que selló la coordinadora. Los defectos ya reconocidos por el propio programa que volví a encontrar en el tramo están en la sección 8.

## 1. Resumen en cinco líneas

1. De 34 pruebas revisadas, 14 no son cierres (instrumentos, inventarios o pruebas abiertas). De las 20 que cierran algo, sólo una tiene poder suficiente y control sano (S39, que encontró la falla de la prueba tri-espectral). Las demás son SIN PODER, o cierran por falsa alarma o por modelo. Casi todas lo dicen con honestidad en su propio texto.
2. Encontré dos hallazgos graves. Uno: la vía de 8,4 µm se cerró el 17-11 con el signo al revés, S39 mostró después el signo correcto y nadie reabrió el cierre (C01). Dos: S36a, que se mide una sola vez el 01-02-2027, todavía decide con Antuco, el control que S38d sacó por tener un lago en su corona (C02).
3. Hay diez hallazgos de gravedad 3. Los que más pesan: lecturas de Chillán dentro de la ventana ciega que no están en la lista por declarar (C04), un choque de fechas que cerraría S34b sin medirla (C05), y el límite de S36c, que se cita como física general cuando depende del ruido de una estadística y de una carga que nadie midió (C07 y C08).
4. De las diez vías de S33 (once filas con la 3b): dos hechas (la 3b y la búsqueda de la 2), una escrita sin medir (la 3), una a medias (la 10, propagar las rebajas) y siete abiertas (1, 4, 5, 6, 7, 8 y 9).
5. Propongo tres vías, no cinco: la diferencia 8,4 menos 11,2 µm con el signo correcto y fondo de 2025; los detectores ya calculados contra el registro de pulsos de las cámaras, que está en disco y no pide descargas; y el 3,9 µm reflejado de día, cuya condición para reabrirlo (escrita en S37) ya se cumplió. Bandas sin usar: C08, C09, C12 y C16 nunca; C11 nunca con el signo correcto; C07 nunca de día.

## 2. Tabla de cierres

Rótulos de la última columna según `CRITERIO_C.md`. "Proporcionada" quiere decir que la frase de cierre no dice más de lo que se midió.

| # | Prueba | Qué midió | Verdad | Controles | Poder | Rótulo propio | Rótulo C | Frase de cierre y juicio |
|---|---|---|---|---|---|---|---|---|
| 1 | S33b, lista para las cámaras | sorteo de 31 horas en tres estratos | cámaras del OVDAS, sin respuesta | estratos B y C | declarado antes: sólo un efecto grande | sin rótulo | NO ES CIERRE | Planilla sin entregar desde el 01-12 (`STATUS.md:50`). |
| 2 | S34a, parte A: zona con otro percentil | percentil que alcanza 4 cuadros con verdad fina y su costo en 2025 | Landsat 8 del 25-10 y Sentinel-2 del 08-11 (2 mañanas) | 43 días de 2025; 6 días de 2026 sin VOLCAT | 0,215 para 0,33 K y 0,855 para 0,97 K, al percentil 17,5 | INÚTIL, 2026 COMO 2025, NO SE DISTINGUE | SIN PODER para la firma chica; control de 2026 contaminado (C10) | "El 0 de 4 de 952 no se arregla bajando el umbral de la zona" (`INFORME.md:92`). Proporcionada. |
| 3 | S34a, parte B: anillo en el píxel | anomalía del anillo en el píxel de la pluma | la misma | 2025 | sin calcular | SIN DATO | NO ES CIERRE | El anillo borra el píxel de la pluma. Abrió S34c. |
| 4 | S34b, tarde por día | escrita; conteo semanal de clases de VOLCAT | VOLCAT por día | días SIN; placebo 2025 | previo 0,57 con 5 y 5; 0,78 con 6 y 6 | sin medir | NO ES CIERRE | 2 CON y 6 SIN al 20-12. Ver C05 y C06. |
| 5 | S34c, píxel crudo de la corona | falsa alarma diurna por día en 2025 de una regla por píxel | 4 cuadros con verdad fina, informativos | 47 días de 2025; 41 de 2024; 6 de 2026 sin VOLCAT | 0,09 con 0,5 K y 0,22 con 1 K | NO SIRVE (FA25 0,255) | SIN PODER; control de 2026 contaminado (C10) | "NO SIRVE cierra la vía del píxel crudo de 2 km tal como está escrita" (`INFORME.md:121`). Proporcionada. Cierra por costo, no por falta de señal: los 4 cuadros se alcanzan. |
| 6 | S34d, sotavento despejado | la misma regla en el cuarto a sotavento del GFS y sin píxeles nublados | 4 cuadros, que quedaron sin evaluar | 35 días de 2025; 10 de 2024; 2 de 2026 | 0,06 con 0,5 K y 0,30 con 1 K | NO SIRVE (FA25 0,114, 4 de 35) | SIN PODER | "Ningún q deja FA25 de 0,10 o menos" (`INFORME.md:28`). Proporcionada, pero decide por medio día: 4 contra 3,5 permitidos, con intervalo de 0,045 a 0,26. La verdad no llegó a mirarse. |
| 7 | S35a, sensibilidad en el píxel con verdad fina | rango del píxel contra 45 días de 2025 y contra píxeles control del mismo cuadro | pasadas Sentinel-2 y Landsat | píxeles control del cuadro | escrito antes para 3 y 6 eventos | sin rótulo; E = 0 | NO ES CIERRE | Retro: 3 de 3 evaluables aciertan (25-10, 08-11, 27-11). Ver C11 y C13. |
| 8 | S35c, mapa de vías | lectura de manuales y barrido de canales | no aplica | no aplica | no aplica | mapa | NO ES CIERRE | Contiene un cierre por cita: "C08, C09 y C12 salen del mapa" (`INFORME.md:119`). SIN EVIDENCIA propia (C20). |
| 9 | S35d, literatura externa | 48 trabajos | no aplica | no aplica | no aplica | informe | NO ES CIERRE | De sus cinco métodos sólo se hizo el tercero (TROPOMI, S36d). |
| 10 | S35e, rotación con el viento | sotavento menos barlovento en la corona de 4 a 20 km, contra el viento de otro día | el viento GFS | Chillán 2025; Antuco y Longaví 2026 | 0,72 con 0,5 K; 1,00 con 1 K | SIGUE AL VIENTO, p 0,032, 28 días | SIN PODER (0,72) y control en duda (Antuco) | "Es la primera prueba del programa que da señal de la pluma" (`INFORME.md:11`). **Dice más**: S36 mostró que sale de 6 días y S36b que no tiene forma de pluma. El informe no lo anota (C09). |
| 11 | S36a, repetición ciega | ventana A (verano sin pluma): poder y elección de franja | el viento | Chillán A; Antuco y Longaví B | 0,48 con 0,5 K; 0,87 con 1 K | sin medir hasta el 01-02-2027 | NO ES CIERRE | Sólo puede salir CONFIRMA, NO SEPARA, SIN PODER o NO DECIDIBLE. Ver C02, C04, C18 y C19. |
| 12 | S36b, forma en coordenadas del viento | compuesto de la señal de S35e girado con el viento | plantilla sintética | vecinas; mapas al azar | la plantilla exacta se habría leído; con 30° de error de rumbo queda en el ruido | SIN FORMA LEGIBLE en Chillán | SIN PODER (6 días) | "En Chillán, ningún grupo de días tiene forma de pluma" (`INFORME.md:19`). Proporcionada: el propio informe dice qué no descarta. |
| 13 | S36c, límite por simulación | señal simulada de ceniza, SO2, agua y hielo, contra el ruido medido en 2025 | modelo radiativo propio; óptica contra Pavolonis 2010 | no aplica | no aplica | cuatro respuestas | SIN EVIDENCIA empírica: cierra por modelo | "La física no lo permite con f ~ 0,3 salvo con más de 1 g/m2" (`INFORME.md:130-131`). **Dice más** (C07 y C08). |
| 14 | S36d, TROPOMI | días con objeto de SO2 conexo al cráter | MOUNTS en Planchón-Peteroa como control positivo | 54 puntos de la cordillera | con el filtro del criterio, la línea base falló (1 de 3); post hoc, 12 de 16 y 14 de 18 | NO ALCANZA (4 de 57, azar 2,9) | SIN PODER (0,75 a 0,78 para plumas como las de Planchón; desconocido para Chillán) | "Cerrar TROPOMI como verdad diaria del rumbo" (`INFORME.md:114`). Proporcionada. "TROPOMI no ve la pluma" (`INFORME.md:8`) descansa en el post hoc (C15). |
| 15 | S36e, VIIRS por cuartos | poder en 2025; 2026 sin medir | no aplica | no aplica | 0,18 con 0,5 K; 0,59 con 1 K | SIN PODER (diseño) | SIN PODER | `INFORME.md:7`. Proporcionada. |
| 16 | S36f, T1: sector fijo | poder y línea base en 2025 | no aplica | Antuco | 0,08 con 1 K; línea base falló (p 0,042) | NO SE ABRE | SIN PODER | Proporcionada (`INFORME_S36f.md:7`). |
| 17 | S36f, T2: cuña de ±15° | cuña a sotavento contra barlovento, VIIRS | el viento | Chillán 2025; Antuco y Longaví 2026 | 0,39 con 0,5 K; 0,85 con 1 K | SIN PODER; Chillán 2026 p 0,128 | SIN PODER | Proporcionada. S38 fase A rebajó después su lectura "diez veces cualquier control". |
| 18 | S37, documentos del fondo | búsqueda de RAV y serie del OVDAS | documentos oficiales | no aplica | no aplica | S-3 sin respaldo | NO ES CIERRE | "El supuesto S-3 sigue sin respaldo documental" (`INFORME.md:14`). |
| 19 | S38 fase A, cuña de verano | poder en el verano sin pluma | no aplica | Antuco A dispara solo (p 0,026) | 0,36 con 1 K | INSTRUMENTO NO VIVO | SIN PODER | Proporcionada (`INFORME_A.md:8`). |
| 20 | S38b, VIIRS por pasada | regla por pasada sobre la ventana B abierta | cámaras, sin respuesta | Antuco, Longaví, verano A | no calculado | esperando verdad | NO ES CIERRE | Abrió VIIRS del 25-11 al 07-12 (C04). |
| 21 | S38c, rumbo del lado frío, primavera | ángulo entre el lado más frío y el viento | el viento | Chillán 2025; Antuco y Longaví 2026 | 0,59 con 0,5 K; 0,94 con 1 K | NO SEPARA (Chillán p 0,001; Antuco p 0,004) | CONTROL CONTAMINADO, como sospecha: Antuco tiene 51 km² de agua en su corona | `INFORME_C_rumbo.md:6`. Proporcionada; el propio informe deja escrita la duda del lago. |
| 22 | S38d, rumbo del lado frío, invierno | lo mismo, del 01-07 al 20-09-2026 | el viento | Chillán 2025; Longaví 2026 | 0,98 con 0,5 K, 40 días | NO SIGUE (p 0,91) | Poder para el efecto esperado sin calcular (C03) | "Con un poder de 0,98 para una pluma de 0,5 K" (`INFORME_D_invierno.md:6`). **Dice más**: los 0,5 K no se escalaron al contraste de invierno. |
| 23 | S39, control positivo | detecciones del detector del panel en 25 erupciones | boletines, VAAC y prensa | 7 días de control por volcán | no declarado; lo calculo abajo | NO FUNCIONA NI CON PLUMAS GRANDES (0 de 25) | **CON PODER** | `INFORME.md:11`. Proporcionada. Si el detector funcionara al 80 %, ver 2 o menos de 5 tendría probabilidad 0,058. |
| 24 | S39, limpieza de D: | inventario de disco | no aplica | no aplica | no aplica | hecho | NO ES CIERRE | |
| 25 | S40, PR 49 con la máscara nueva | scans con máscara no vacía | bloque de tope de VOLCAT | máscara vieja como línea base (reproduce) | sin valor p, declarado | INTERMEDIA (8 de 110) | NO ES CIERRE: la validación de magnitud sigue abierta | "La prueba tri-espectral no era la causa principal del vacío" (`INFORME.md:53`). Proporcionada. |
| 26 | S40b, altura en La Soufrière | altura propia en 2 erupciones | boletines, no simultáneos | no | no | DA EL ORDEN CORRECTO | SIN PODER (2 eventos) | `INFORME.md:26`. El rótulo sale porque 12,8 km cae en una banda de 6 km de ancho. El propio informe lo dice. |
| 27 | S41, dosis con pasadas finas | poder y falsa alarma con 2025; 2026 sin leer | 12 mañanas con contorno leído a mano | 2025 | 0,782; falsa alarma 0,276 | SIN PODER | SIN PODER | "Se da por cerrada esta versión" (`INFORME.md:40`). Proporcionada. |
| 28 | S41, vías nuevas | búsqueda | no aplica | no aplica | no aplica | tres vías | NO ES CIERRE | |
| 29 | S42a, 1,6 µm sobre emisiones ubicadas | compuerta con 2025; 2026 sin leer | contornos de S41 | 2025 | 0,66; falsa alarma 0,061 | SIN PODER | SIN PODER | `INFORME.md:80`. Proporcionada: "No dice que GOES no vea las emisiones de 2026: no se miró". |
| 30 | S42b, METimage y MERSI-3 | factibilidad y poder | registro de cámaras | Longaví; flancos | 0,93 con 20 y 10 días si todo es ceniza | NO DECIDIBLE y SIN PODER | SIN PODER; nada se abrió | Proporcionada (`INFORME.md:3`, `:119`). |
| 31 | S42c, Popocatépetl | lectura de un artículo y cuenta de una condición en 2025 | no aplica | 2025 | no aplica | "no aporta un detector" | SIN EVIDENCIA completa: cuenta 1 de 4 condiciones y con 11,2 en vez de 10,3 µm | `INFORME.md:17`. Proporcionada, porque el cierre se limita a "sus umbrales tal cual" y el informe dice qué no midió. |
| 32 | S42d, 1,6 µm contra pulsos de cámara | compuerta con 2025; 2026 sin leer | registro de cámaras | horario de otro día | 0,456; falsa alarma 0,025 | SIN PODER | SIN PODER | `INFORME.md:67`. Proporcionada. |
| 33 | S43c, contacto y área mínima para dar altura | falsas alturas con cada regla, en un año | 24 erupciones de S39 | 43 volcanes y 96 scans | no aplica | contacto a 30 km, sin área mínima | NO ES CIERRE de vía: ajuste de instrumento | "Contacto a 30 km, sin área mínima" (`INFORME.md:21`). Proporcionada. Ver C16. |
| 34 | S46, radio de la señal VOLCAT | avisos por volcán y día con radios de 10 a 40 km | 2 objetos del 27-12, sin confirmar | 19 volcanes y 55 días, que se suponen sin emisión | no aplica | ningún radio cumple; sigue en 10 km | NO ES CIERRE de vía: ajuste de instrumento | "Se mantiene el de 10 km" (`RESULTADO.md:6`). Proporcionada. |

**Conteo.** De 34 filas, 14 no son cierres (filas 1, 3, 4, 7, 8, 9, 11, 18, 20, 24, 25, 28, 33 y 34). Las otras 20 se reparten así: CON PODER, 1 (fila 23); SIN PODER, 15 (filas 2, 5, 6, 10, 12, 14, 15, 16, 17, 19, 26, 27, 29, 30 y 32; la 10 tiene además un control en duda); cierre por modelo o por cuenta parcial, 2 (filas 13 y 31); control contaminado como sospecha, 1 (fila 21); poder calculado para un efecto mayor que el esperado, 1 (fila 22). Frases que dicen más de lo medido: 3 (filas 10, 13 y 22).

## 3. Hallazgos

Cada uno lleva su rótulo (CONFIRMADO, SOSPECHA o SIN DATO), mi confianza y la gravedad de 1 a 5. Los mismos están en `hallazgos.csv`, con el comando que los reproduce.

### Graves (gravedad 4)

**C01. La vía de 8,4 µm se cerró con el signo al revés, y la corrección de S39 no llegó a ese cierre.** CONFIRMADO, confianza alta. Gravedad 4.

- *Lo físico.* La ceniza absorbe menos a 8,4 que a 11 µm. Sobre una pluma con ceniza, la temperatura de brillo de 8,4 µm queda más tibia respecto de la de 11,2 µm.
- *Qué se cerró.* La prueba B del 17-11 definió su medida como la probabilidad de que un píxel de la huella tenga la anomalía de (BT8,5 menos BT11) **más negativa** que uno del nulo (`pruebas_17_18nov/criterio_corrimiento_y_8p5_2026-11-17.md:30-31`, regla en `:36`). Dio 0,26 y la regla "falsa si es menor que 0,60" la rotuló falsada (`POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:201-205` y fila H5, `:761`).
- *Por qué el cierre no vale.* Con el signo real, una señal de ceniza habría dado un valor **bajo** 0,5, y la regla la habría rotulado falsada igual. La prueba no podía ganar. Es el mismo signo equivocado que tenía la prueba tri-espectral del panel.
- *Qué lo mostró después.* S39 (10-12): en los píxeles con firma de ceniza de las erupciones reales, 8,4 µm sale igual o más tibio (`s39_control_positivo/INFORME.md:54-57`). Con mi script sobre el diagnóstico de S39: en 13 de 14 eventos con píxeles, (BT8,4 menos BT11,2) queda sobre su control despejado, con mediana de +2,2 K (`resultados/c_s39_signo_84.json`). Incluye dos eventos de Chillán (2022 y 28-10-2026). El modelo de S36c dice lo mismo: la ceniza sube C11 menos C14 en 1,26 a 0,90 K con 1 g/m² y un tercio del píxel, contra 0,71 a 0,56 K de baja en C14 menos C15 (`s36c_respuestas.json`).
- *Dónde no llegó la rebaja.* La fila H5 sigue diciendo "Falsada hoy". La salvedad del 07-12 la pasó a "sin negativo válido" por los controles, pero agrega que "el 8,4 µm baja igual sobre suelo silicatado" (`POR_QUE...:835`) y la deja fuera de las vías recomendadas. S35c hace lo mismo (`s35c_mapa_vias/INFORME.md:257`). Ninguno se revisó después del 10-12. La lista "no conviene repetir" (`:843-847`) todavía nombra "la banda de 8,5 µm sola".
- *Lo que NO afirmo.* Leer el 0,26 como "0,74 hacia la ceniza" no prueba ceniza: el nulo de esa prueba estaba dominado por días nublados, y una nube también mueve el 8,5 µm. Lo que afirmo es que la vía nunca se probó con el signo correcto y un fondo limpio, y que hoy figura como cerrada.
- *Qué hacer.* Corregir la fila H5 y la salvedad. La vía 1 de la sección 5 la prueba.

**C02. S36a todavía decide con Antuco, el control que el programa descartó por geografía.** CONFIRMADO en los documentos; el efecto sobre el resultado es SIN DATO. Confianza alta. Gravedad 4.

- *Lo físico.* Antuco tiene 51 km² de agua (Laguna del Laja) dentro de su corona, al NE (`s38_viirs_verano/resultados/s38_agua.json`). El agua y la tierra responden distinto al viento, así que Antuco puede "seguir al viento" sin pluma.
- *Lo que pasó.* Antuco disparó sin pluma en tres pruebas: S35e (2025, p 0,021), S38 fase A (verano, p 0,026) y S38c (2026, p 0,004; 2025, p 0,015). S38d fijó una regla geográfica y lo sacó (`criterio_invierno_2026-12-09.md:23`). S42b también lo excluye.
- *El problema.* El criterio de S36a, escrito el 06-12, pide que Antuco B tenga p mayor que 0,10 para CONFIRMA y manda a NO SEPARA si tiene p de 0,05 o menos (`s36a_repeticion_viento/criterio_2026-12-06.md:84-88`). No hay enmienda 3. La prueba se mide una sola vez el 01-02-2027.
- *Riesgo.* Un control inválido puede convertir un CONFIRMA en NO SEPARA o en NO DECIDIBLE, y ese rótulo cerraría la vía del viento.
- *Qué hacer, y su costo.* Una enmienda antes del 01-02-2027 que deje a Antuco como informativo y decida con Chillán A y Longaví B, informando el resultado de las dos maneras. La regla viene de S38d, que usó otros datos. Cautela: S38b ya abrió VIIRS de la ventana B y publicó que Antuco B no sigue al viento (p 0,53). Hay que declarar eso en la enmienda. La decisión es de Nicolás.

### Gravedad 3

**C03. S38d informa un poder de 0,98 para una pluma que el invierno no deja esperar.** CONFIRMADO lo medido; el tamaño real del efecto en invierno es SOSPECHA. Confianza media. Gravedad 3.

- La pluma sintética de 0,5 K se restó tal cual a la anomalía, igual que en primavera (`criterio_invierno_2026-12-09.md:50`). S36c mostró que la señal depende del contraste entre el suelo y el aire de la pluma, y que sobre nieve fría cae hasta 20 veces (`s36c_limite_rt/INFORME.md:29`, `:101`).
- Lo medí con los cubos de VIIRS de 2025, sin pluma: la corona de 3 a 20 km está a 275,9 K en invierno y a 289,6 K en primavera, mediana de 118 y 110 pasadas (`resultados/c_contraste_invierno.json`). Son 14 K menos. Con el aire de la pluma cerca de 260 K, el contraste de invierno queda entre la mitad y dos tercios del de primavera. La temperatura del aire de invierno no la medí: SIN DATO.
- Una pluma que diera 0,5 K en primavera daría del orden de 0,25 a 0,33 K en invierno. S38d sólo calculó poder para 0,5 y 1 K.
- El informe da dos lecturas ("la pluma creció" o "no era la pluma", `INFORME_D_invierno.md:20-25`) y omite la tercera: menos contraste. `STATUS_HISTORICO.md:343`, `:370` y `:390` repiten "poder 0,98".
- *Qué hacer.* Recalcular el poder de S38d con la inyección escalada por el contraste de cada pasada. Los cubos están en `D:\goes_notas\s38\viirs_verano\`. No reabre la medida: el p de 0,91 queda igual.

**C04. Hay lecturas de Chillán dentro de la ventana ciega de S36a que no están en la lista por declarar.** CONFIRMADO, confianza alta. Gravedad 3.

- S39 leyó el 10-12 las bandas C11, C14 y C15 de GOES-19 sobre Chillán del 27-11-2026, de 12:30 a 15:20 UTC, 18 cuadros, y publicó sus conteos (evento P08: `eventos.csv:9`, `cp_medida.json`, `diagnostico_tri_posterior.txt`). Esas horas caen en la ventana B y en la franja elegida de S36a (13:00 a 18:00 UTC). S43c sí lo vio y dejó a P08 fuera (`s43c_minimo_altura/CRITERIO.md:22`).
- S38b abrió el 08-12 la diferencia 11 menos 12 µm de VIIRS sobre Chillán del 25-11 al 07-12, 23 pasadas, con mapas en el repositorio y un post hoc de rumbo (`INFORME_B_camaras.md:13`, `:24`). El criterio de S36e había dicho que mirar VIIRS de ese tramo "contaminaría la lectura ciega de S36a" (`s36e_viirs/criterio.md:109-110`).
- Las listas de "declarar antes del 01-02-2027" (`STATUS.md:78-79`, `:169-170`, `:241-244`, `:326-329`) nombran conteos de FRP y fondos de PNG de VOLCAT, pero no estas dos. `s36a_repeticion_viento/ESTADO.md` tampoco. `STATUS_HISTORICO.md:289` dice "S36a ciega: intacta" el mismo día en que S39 leyó el 27-11.
- *Alcance.* Las dos lecturas son posteriores al congelamiento de la regla de S36a (06-12), así que no pudieron elegirla. El daño es de transparencia, y pesa si la ventana se alarga al 28-02 o si se enmienda (C02).

**C05. S34b puede cerrarse NO DECIDIBLE por un choque de fechas, no por los datos.** CONFIRMADO en los documentos, confianza alta. Gravedad 3.

- El gatillo de S34b pide la máscara de nubes (ACMF) de los días nuevos, y su medida pide C14 y C15 de Chillán desde el 28-11 (`s34b_tarde_por_dia/criterio_2026-12-02.md:55-56`, `:68-72`). Su plazo es el 31-01-2027 (`:76`).
- La regla vigente prohíbe abrir L1b y ACMF de Chillán desde el 25-11 hasta el 01-02-2027 (`STATUS.md:106`).
- Ningún documento dice cuál va primero. El criterio de S36a sólo resuelve el cruce con S35a (`criterio_2026-12-06.md:72`).
- Tiene salida sin tocar nada: el criterio de S34b permite medir "aunque se mida más tarde" (`:73`). Basta escribir que el gatillo y la medida de S34b se evalúan después de la medida de S36a, con los días hasta el 31-01.

**C06. La regla de S34b concede NO SIGUE con un poder de 0,5.** CONFIRMADO, confianza alta. Gravedad 3.

- `criterio_2026-12-02.md:102`: "NO SIGUE POR DÍA: p mayor que alfa y poder de 0,5 o más". El poder previo con 6 y 6 días es 0,776 (`resultados/s34b_poder_previo_enmienda1.json`). Con la vara de `CRITERIO_C.md` ese negativo sería SIN PODER.
- El poder sale de los días que eligieron la regla, y el pozo SIN tiene 4 días (0; 0; 0; 0,17). Está inflado por construcción. El propio estado lo llama informativo.
- *Qué hacer.* Si llega a medirse y no rechaza, leerlo como SIN PODER.

**C07. En S36c, el ruido de 60 días no es un ruido de 60 días.** CONFIRMADO, confianza alta. Gravedad 3.

- El script arma ventanas corridas de N días sobre una serie de 62 días y saca la desviación de todos los valores de todas las ventanas y todos los píxeles juntos (`s36c_limite_rt/scripts/s36c_ruido.py:52-66`). Con N = 60 hay 3 ventanas casi idénticas: lo que queda es la dispersión entre píxeles de su media de temporada, no la variación en el tiempo.
- Se ve en las cifras: 0,100 K con 28 días y 0,045 K con 60 (`s36c_ruido.json`). Si fuera ruido temporal bajaría a cerca de 0,068. Y el valor "al azar" con 60 de 62 días da lo mismo, 0,045.
- Sostiene "con 60 días, desde 0,10 a 0,13 g/m2" (`INFORME.md:22`) y "20 a 60 días llegan a 0,1 a 0,3 g/m2" (`:156-157`). La cifra de 28 días sale de 35 ventanas muy traslapadas de una sola temporada: es débil. Las de 60 días no tienen sostén.

**C08. El límite de S36c se cita como física general, y depende de dos cosas que no son física de la pluma.** CONFIRMADO lo citado; la lectura es mía. Confianza media. Gravedad 3.

- "Esto confirma, con números propios, por qué trece detectores por cuadro no vieron la pluma: la física no lo permite con f ~ 0,3 salvo con más de 1 g/m2" (`INFORME.md:130-131`).
- Primero: el umbral es dos veces 0,42 K, que es la desviación de la anomalía de S35e en 200 píxeles con la sola compuerta del anillo. Incluye píxeles nublados. Es el ruido de una estadística, no un piso físico.
- Segundo: la carga de la pluma de Chillán no se midió. El mismo informe lo dice (`:33`).
- Tercero: los tres eventos con verdad fina evaluables superan ese umbral por cuadro. El píxel marcó -1,08, -1,07 y -1,24 K con 18 %, 43 % y 9 % cubierto (`s35a_medida_2026-12-09.json`). Con el modelo de S36c, 1 g/m² y 20 % del píxel da -0,47 a -0,37 K. O esas bocanadas llevaban varios g/m², o la máscara fina subestima cuánto cubre la pluma, o la señal no es ceniza. S36c no confronta su límite con esos casos, y ningún documento lo hace.
- Dos de los trece detectores no vieron la pluma porque la borraban antes de mirarla (S34a), no por física.
- La frase viaja: `s39_control_positivo/criterio_2026-12-10.md:9`, `s40b.../INFORME.md:60` y `s47_auditoria_fable/PLAN.md:17-18` ("Cambiar de modelo no cambia ese límite").
- *Lectura justa.* El límite vale para la pluma tenue y continua con menos de 1 g/m². Las bocanadas densas sí dejan señal por cuadro; lo que las tapa es la falsa alarma (S34c).

**C09. El informe de S35e sigue diciendo "primera señal de la pluma" sin la rebaja.** CONFIRMADO, confianza alta. Gravedad 3.

- `s35e_rotacion_viento/INFORME.md:10-12` y `ESTADO.md:1` no apuntan a `POSTHOC_S36.md` (la señal sale de 6 días con viento hacia el O; sin ellos p sube a 0,29), ni a S36b (sin forma de pluma; Antuco muestra más), ni a S38 fase A (un control sin pluma llega a -0,11 K). El archivo no cambió desde su creación (`git log`: un solo commit, `87d1c336`).
- La rebaja sí está en `STATUS_HISTORICO.md:620`. Pero documentos posteriores citan el p de 0,03 como apoyo: `s36e_viirs/INFORME_S36f.md:33` y `s38_viirs_verano/criterio_2026-12-08.md:15`.
- S34c sí recibió su nota de corrección arriba del informe. S35e no.

**C10. Los "días de 2026 sin VOLCAT" de S34a y S34c incluyen días con pluma comprobada después.** CONFIRMADO, confianza alta en el hecho y media en su peso. Gravedad 3.

- La lista de 16 días (`s34a.../criterio_2026-12-02.md:35-37`) incluye el 31-10 y el 02-11. S41 leyó después las imágenes finas: los dos tienen PLUMA VISIBLE (`s41_dosis_pasadas/resultados/contornos_2026-12-24.md`).
- S34c contó el 31-10 como día "encendido" del costo C2, con 10 cuadros con disparo (`s34c.../INFORME.md:61-63`). Ese día había una franja de 1,6 a 5 km al SE, es decir, dentro de la corona que S34c mira. Lo que se contó como costo pudo ser un acierto.
- No cambia los rótulos: decidieron con la falsa alarma de 2025. Cambia la lectura "2026 COMO 2025".
- Cruce propio, post hoc y descriptivo (`resultados/c_cruce_s41_s26a.json`): a la hora de la pasada, la unión S26a congelada dispara en 1 de 8 mañanas evaluables con emisión y en 0 de 3 mañanas sin pluma visible. Y VOLCAT estaba en clase N en 5 de las 8 mañanas con emisión en que su imagen era legible. Son 14 mañanas: no prueban nada, pero son los primeros negativos verificados de 2026.

**C11. En S35a, el "sin píxel" del 03-12 es una pérdida de la máscara, y el estado lo cuenta como tamaño.** CONFIRMADO, confianza alta. Gravedad 3.

- `resultados/rotulos_2026-12-22.md:25`: "Es una pérdida de la máscara, no ausencia de nube". La máscara salió vacía con dos nubes a la vista. `ESTADO.md:5-7` dice que las bocanadas "casi no llenan ninguno" de los píxeles. Esa fracción nunca se calculó, porque sin máscara no hay fracción.
- Una de las dos nubes medía unos 0,9 km y estaba a 3,3 km al SE. Pudo dar un píxel útil. SOSPECHA: no lo calculé.
- S41 dejó de confiar en esa máscara el 24-12 y leyó contornos a mano (`s41.../criterio_2026-12-24.md:32`). S35a no se enmendó, aunque su criterio lo permite antes de cada evento nuevo. Tres de cuatro pasadas con emisión dieron SIN PÍXEL.
- *Consecuencia.* Lo más probable es que S35a cierre NO DECIDIBLE el 31-01-2027 por el instrumento que lleva la verdad al píxel, no por GOES. Conviene que el cierre lo diga así.

**C12. Las pruebas de viento suponen una pluma continua de 4 a 20 km, y el registro de S41 muestra otra cosa.** SOSPECHA, confianza media. Gravedad 3.

- De 12 mañanas legibles, 9 tienen emisión, y casi todas son bocanadas de 0,3 a 1 km pegadas a los puntos calientes. Sólo 2 pasan de 4 km (31-10 y 13-11, esta última dudosa), más las tres con verdad fina previa.
- S35e, S36a, S36f y S38c miran desde 3 o 4 km hacia afuera y calculan su poder con una cuña sintética diaria de 3 o 4 a 12 o 20 km. El "efecto esperado" de esos poderes no está anclado en lo que muestran las imágenes finas de la mañana.
- Límite: las pasadas finas son de media mañana. De tarde, VOLCAT dibuja plumas más largas. Por eso es sospecha.

### Gravedad 2

- **C13.** SOSPECHA. S41 encontró que, en 2025 y sin pluma, los píxeles junto al cráter bajan hacia noviembre (`s41.../INFORME.md:15`; falsa alarma 0,276). S35a compara eventos de diciembre y enero contra días del 21-09 al 21-11-2025 y confía en que los píxeles control absorban la estación (`enmienda_2_2026-12-06.md:35-38`). Si la deriva es propia de los píxeles altos con nieve, no la absorben. Nadie lo midió.
- **C14.** CONFIRMADO. "Las tres (ceniza, gas y agua) bajan la BTD" sigue en `s35e.../INFORME.md:59`, `s36e_viirs/criterio.md:230` e `INFORME.md:52`, y `s38.../criterio_2026-12-08.md:156`. S36c midió que el agua la sube y el SO2 no la toca.
- **C15.** CONFIRMADO. En S36d, con el filtro de calidad del criterio, la línea base roja no pasó (1 de 3), y por su propia regla "no la ve" queda no decidible (`s36d_resultado.json`, campo `lectura`). "TROPOMI no ve la pluma" se sostiene sólo con el post hoc de calidad relajada. El cierre "no sirve como rumbo diario" sí se sostiene: 4 días de 57 contra 2,9 por azar.
- **C16.** CONFIRMADO. Con la regla elegida en S43c quedan 22 de 24 fechas con alguna altura falsa en el catálogo (`resultados.json`). La ficha SDA cita sólo el 2,9 % por lectura (`docs/FICHA_SDA_GOES.md:276-283`). La condición "no perder ninguna de las cuatro" se cumple por un solo cuadro de La Soufrière del 12-04-2021.
- **C17.** CONFIRMADO que no hay medida. `src/process/ash_detection.py:8` dice "falsos positivos por cirros y nieve (30-60 % en invierno chileno)". La cifra viene del `CLAUDE.md`, donde habla de métricas de color del Ash RGB. La ficha dice que no hay medida para la BTD. S43c midió 3,7 a 13,2 % de lecturas con algún píxel.
- **C18.** CONFIRMADO. `s36a_repeticion_viento/ESTADO.md` dice "Estado al 07-12" y su última entrada es del 14-12. No registra las semanas del 21-12 ni del 28-12. El estado de la bajada de B es SIN DATO en el repositorio.
- **C19.** Dato para decidir, no defecto. Con poder de 0,48, S36a no puede dar NO SE REPITE. La ventana ciega bloquea todo uso de Chillán durante dos meses para proteger una prueba que sólo puede confirmar. Vale saberlo al leer su resultado.
- **C20.** CONFIRMADO. S35c saca C08, C09 y C12 "del mapa" por una frase del manual y una inferencia (`s35c_mapa_vias/INFORME.md:119`), sin medida propia. Creo que la conclusión es correcta para detectar (sección 6), pero es un cierre por autoridad.

### Gravedad 1

- **C21.** `s34a.../INFORME.md:83` dice que el 08-11 el píxel queda "bajo el percentil 5" de la BT11 de los controles. Vale para un cuadro de dos: 283,82 contra 282,12 K a las 14:40 y 282,12 contra 282,39 K a las 14:50 (`s34a_posthoc_anillo.json`).
- **C22.** `s35e_rotacion_viento/ESTADO.md:19` tiene una línea cortada: "Ninguna hora GFS f## Medida".
- **C23.** `s39.../INFORME.md:15` nombra a Láscar entre "las plumas grandes" que la BTD no ve. La enmienda 0 lo dejó en el tramo medio (`criterio_2026-12-10.md:91`).
- **C24.** S36b dice que el repositorio no tiene medido el error de rumbo del GFS (`criterio.md:61`, `INFORME.md:56`). S35c cita 3 a 36° de H10 (`s35c.../INFORME.md:183`) y S36d dio después 17 a 22° en Planchón.
- **C25.** `s40.../CRITERIO.md:9` y `:82` dicen "9 eventos". El resultado tiene 7 (`resumen.json`). SOSPECHA: puede ser otra forma de contar.
- **C26.** El manual del panel dice que "las plumas de 1 a 2 km no se distinguen con píxel de 2 km" (`dashboard/manuals.py:402`). Es absoluto: S39 vio la explosión de Chillán del 29-08-2022, de 2,0 km. La frase empuja hacia la cautela, así que no hace daño.
- **C27.** S40b: el rótulo DA EL ORDEN CORRECTO sale con 2 eventos y por una banda de 6 km. El informe lo dice. Lo anoto para que el título no viaje solo.

## 4. Las diez vías de S33, capítulo 8

| # | Vía | Estado al 28-12 | Evidencia |
|---|---|---|---|
| 1 | Planilla de 31 horas para las cámaras | **Abierta.** Sin entregar. Apareció un registro interno de pulsos (25-12) que sólo se usó para diseñar S42b y S42d | `STATUS.md:50`; `STATUS_HISTORICO.md:23-26` |
| 2 | REAV y RAV de oct-nov 2025 | **Búsqueda hecha, sin dato.** No están en Wayback. El supuesto de 2025 tranquilo sigue sin documento | `s37_rnvv_fondo/INFORME.md:10-14` |
| 3 | Prueba por día de tarde | **Escrita, sin medir.** 2 CON y 6 SIN al 20-12. Choca con la ventana ciega (C05) | `s34b_tarde_por_dia/ESTADO.md` |
| 3b | Umbral contra la verdad fina | **Hecha.** INÚTIL. Siguieron S34c y S34d | fila 2 de la tabla |
| 4 | Separar pluma de nieve; fondo de ene a jun de 2026 | **Abierta.** Es la prueba V1, que espera decisión. S37 le puso un límite: sismicidad de fluidos desde fines de febrero y primeros pulsos el 15-06-2026 | `STATUS.md:49`; `s37.../INFORME.md:26-30` |
| 5 | Correo a Pavolonis | **Sin enviar** | `STATUS.md:50` |
| 6 | Detector multibanda con fondo de 2025 | **Abierta.** S36c simuló C11, C13 y la suma tri-espectral, y midió su ruido en muestras. No hay detector ni prueba contra verdad | `s36c.../INFORME.md:153-155` |
| 7 | 3,9 µm reflejado de día | **Abierta.** S37 dejó la decisión "sólo si la cuña de VIIRS no basta". La cuña quedó SIN PODER y nadie la reabrió | `STATUS_HISTORICO.md:458`; `s42c.../INFORME.md:84` |
| 8 | Juntar las señales débiles | **Abierta.** S35c la bajó por contaminación de las señales viejas | `s35c.../INFORME.md:213` |
| 9 | Clasificador que imite a VOLCAT | **Sin hacer.** No recomendada | |
| 10 | Propagar las rebajas | **A medias.** La salvedad de la lista "no conviene repetir" se escribió el 07-12 (`4f7d418c`). Faltan C01, C09 y C14 | `git log -- POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` |

## 5. Vías propuestas

Tres. No propongo cinco porque no encontré cinco que valgan su costo. Cada una dice dónde comprobé que no se hizo. No repito las que ya esperan decisión: la prueba V1, la planilla del cráter cada 10 minutos y la serie diaria de altura de columna del OVDAS.

### Vía 1. La diferencia 8,4 menos 11,2 µm con el signo correcto, contra el fondo propio de 2025

- **Por qué.** La ceniza sube esta diferencia y baja la de 11 menos 12 µm. El agua casi no la mueve (+0,17 K contra +1,26 K de la ceniza, con un tercio del píxel y 1 g/m², según `s36c_respuestas.json`), mientras que en 11 menos 12 µm el agua empuja en contra de la ceniza. Las emisiones de Chillán son vapor con ceniza: en la banda que el programa usó siempre, las dos se cancelan en parte. Sumando las dos diferencias, la señal modelada por unidad de ruido es cerca de 1,6 veces la de 11 menos 12 µm sola. El SO2 la baja, pero S36d mostró que Chillán no tiene SO2 medible. Y es el rasgo principal en dos trabajos que el programa ya leyó (Sakurajima y Popocatépetl, `s35d.../INFORME.md:86`; `s42c.../INFORME.md:35`).
- **Dónde comprobé que no se hizo.** Barrido propio de canales: en el tramo, C11 sólo aparece en S36c (simulación y ruido), S39 y S40 (máscara vieja) (`resultados/c_canales.txt`). S36c lo dejó escrito: "Merece una prueba propia" (`INFORME.md:155`). `STATUS_HISTORICO.md`, líneas 1 a 700: ninguna sesión la abrió. Las tres pruebas anteriores con 8,4 µm tienen el signo al revés (prueba B, C01), controles con pluma (Londres) o un umbral absoluto.
- **Dato que falta.** C11 de GOES-19 en la ventana de Chillán, de día, del 21-09 al 21-11-2025 y del 21-09 al 24-11-2026. Los cubos sólo tienen C14 y C15.
- **Costo.** Una sesión. Del orden de 0,5 a 0,7 GB de bajada, estimado con la referencia de S25b; hay que medirlo antes. Nada posterior al 24-11-2026.
- **Diseño mínimo.** Primero, como sensibilidad: el rango del píxel con verdad fina del 25-10 y del 08-11 contra sus días de 2025, con la regla de S35a, en C11 menos C14 y en la suma. Son retro y no prueban nada, pero dicen si la palanca existe. Después, la compuerta de falsa alarma de S34c con la cantidad nueva. Antes de todo, pasar el control positivo de S39 con el signo correcto, como exige el `CLAUDE.md`.
- **Qué la haría fracasar.** Que en esas dos mañanas el píxel no quede en el 10 % más alto de sus días de 2025. O que la falsa alarma diurna por día en 2025 no baje de la de S34c (0,255). Cualquiera de las dos la cierra.
- **Riesgos que veo.** La roca desnuda emite poco a 8,4 µm y el deshielo cambia esa diferencia a lo largo de la estación: es la misma deriva que hundió a S41. Un cirro delgado empuja para el mismo lado que la ceniza.

### Vía 2. Los detectores ya calculados, contra el registro de pulsos de las cámaras

- **Por qué.** La pregunta de la vía 1 de S33 (¿el detector propio ve pluma que VOLCAT no dibuja?, ¿acierta VOLCAT?) espera desde el 01-12 una planilla que nadie entregó. Desde el 25-12 hay en disco un registro de pulsos con hora. Los disparos de la unión S26a y las clases de VOLCAT por cuadro están guardados hasta el 24-11.
- **Dónde comprobé que no se hizo.** El único script que lee el registro es `s42d_pulsos/scripts/s42d_congelar.py`, y S42d sólo lo cruzó con 1,6 µm. Los scripts que leen `tabla_2026.csv` son de S25a a S28a, anteriores al registro (`grep -rl` en `docs/own_volcat`).
- **Dato que falta.** Ninguno. Cero descargas.
- **Costo.** Media sesión. El criterio va antes, y el poder se calcula con 2025 antes de cruzar nada, como en S42d. Las horas y los conteos del registro no van al repositorio: sólo el rótulo.
- **Diseño mínimo.** Las 31 horas de S33b ya tienen estrato sellado. En cada una: ¿hay un pulso anotado en la ventana, con el registro activo a esa hora? Se lee con la regla de S33b, sección 4, sin cambios. Aparte, una tabla descriptiva de las clases de VOLCAT contra los pulsos, que le sirve al frente A.
- **Qué la haría fracasar.** La regla 1 de S33b: si las horas en que VOLCAT dibuja no tienen más pulsos que las horas en que nadie marca (diferencia menor que 0,30), la verdad no separa y el resultado es INVÁLIDA. Es lo más probable, porque Chillán emite casi todo el tiempo y el registro no anota la calma. Aun así cierra con un dato una vía que lleva un mes esperando.

### Vía 3. El 3,9 µm reflejado de día, sólo como prueba de ida o vuelta

- **Por qué.** Sobre nieve fría, la banda de 3,9 µm es muy sensible a un cambio chico de reflectancia. Cuenta propia de orden de magnitud, sin fuente en el repositorio: con nieve a 273 K, subir en 0,01 la reflectancia media del píxel sube la temperatura de brillo cerca de 1,8 K. Una nube o ceniza que cubra un décimo del píxel daría 2 a 4 K. Es SOSPECHA hasta que alguien la mida.
- **Dónde comprobé que no se hizo.** Barrido propio: C07 no aparece en ningún script del tramo. `s42c.../INFORME.md:84`: "sin probar aquí". La decisión de S37 ("sólo si la cuña de VIIRS no basta", `STATUS_HISTORICO.md:458`) ya cumplió su condición con S38 y nadie la retomó. La única medida es el paso 2 del 17-11, con controles en días con VOLCAT e insumos perdidos (S33, hallazgo 906).
- **Dato que falta.** C07 de los cuadros de las mañanas con verdad fina fuera del cráter (25-10, 31-10 y 08-11-2026) y de las mismas horas de 2025.
- **Costo.** Media sesión y menos de 0,3 GB.
- **Diseño mínimo.** En el píxel que la imagen fina ubica, a más de 4 km del cráter: ¿la diferencia 3,9 menos 11,2 µm sobresale de sus vecinos de la misma cota y nieve en el mismo cuadro? El ruido sale de 2025. No se compara un año con otro, porque la nieve cambia (lección de S31f).
- **Qué la haría fracasar.** Que en ninguna de las tres mañanas el píxel pase de dos desviaciones de sus vecinos. Entonces la vía 7 de S33 se cierra con un dato.
- **Por qué va tercera.** Cerca del cráter manda el calor de la lava, que es justo donde están casi todas las bocanadas. Un cúmulo también brilla a 3,9 µm. Y el píxel es de 2 km. Sólo serviría para plumas que se alejan.

### Lo que no propongo, y por qué

- **Fondo móvil del mismo año** (S35d, método 1): la falsa alarma de S34c viene de nube sobre el píxel dentro del mismo 2025, no de la diferencia entre años. No la arregla.
- **Sobremuestreo de TROPOMI** (S36d, punto 2): da una cota de emisión, no una detección.
- **Juntar las señales débiles** (S33, vía 8): las señales nuevas (S35e, S36f, S38c y los retro de S35a) comparten días. S36a y S35a ya son la repetición pendiente.
- **Sombra de la bocanada sobre la nieve en C02 de 0,5 km**: se vio una vez (`s21b_reflejadas/INFORME.md:88-89`). Tiene el mismo problema de fondo contaminado que S42a, y sólo sirve con nieve.

## 6. Bandas de GOES-19 que siguen sin usarse

Barrido propio con la regla de S33 y S35c (`scripts/c_canales.py`; el control positivo pasa en 6 de 6). El barrido marca C01 en S40b: es un falso positivo de la regla (`banda[1]` en una línea de código), lo revisé a mano.

| Banda | Uso en el programa | Para qué serviría |
|---|---|---|
| C08 (6,2 µm) y C09 (6,9 µm), vapor de agua | Nunca | No para detectar. Cuenta propia de orden de magnitud: el vapor de una pluma débil es del orden del 1 % de la columna sobre la cumbre. Sí como covariable: humedad del lado de sotavento en las pruebas de viento (hallazgo 309 de S33, sigue abierto) y para marcar cirros. |
| C10 (7,3 µm) | β73 y otras seis carpetas, nunca con fondo de año limpio | Lo mismo: covariable de humedad. Para SO2 no sirve bajo 3 a 4 km (S35d). |
| C12 (9,6 µm), ozono | Nunca | No sirve. |
| C16 (13,3 µm), CO2 | Nunca en `own_volcat`; opcional en `src/process/wen_rose_height.py` | Altura de una capa semitransparente. No detecta. |
| C11 (8,4 µm) | 13 carpetas; nunca con el signo correcto y fondo limpio | **Sí sirve.** Vía 1. |
| C13 (10,3 µm) | Londres, y simulación y ruido en S36c | Señal por ruido igual a C14 (0,85 a 1,14). En Londres bajó las falsas alarmas del disco de 25 a 6 %. Eso no se volvió a medir. Ganancia posible en falsa alarma, no en señal. |
| C07 (3,9 µm) de día | Sólo como calor | Vía 3, con sus límites. |
| C04 (1,37 µm) | Una vez (S20b) | Marca nube alta. Poca utilidad para una pluma a 4 km (deducción de S42c, sin medir). |
| C06 (2,2 µm) | Una vez (S21b) | Peor que C05: la misma física con píxel de 2 km. |
| C01 (0,47 µm) y C03 (0,86 µm) | Nunca; una vez (S31i) | Sin contraste sobre nieve. No sirven. |
| C02 (0,64 µm, 0,5 km) | S21b y S31f, sin poder | Sólo la sombra sobre nieve, ver arriba. |
| C05 (1,6 µm, 1 km) | S42a y S42d, sin poder | Queda disponible si las cámaras dicen cuándo el cráter no emite. |

## 7. Lo verificado limpio, y contra qué vara

Vara: la cifra del informe contra su archivo de resultados en el repositorio. Todas coinciden salvo donde hay un hallazgo.

- **S34a:** percentil 17,5; C1 16 de 43; C2 3 de 6; rangos 0,35, 0,49, 0,24 y 0,24; poder 0,055, 0,49, 0,215 y 0,855; línea base roja al milésimo (`s34a_resultado.json`, `s34a_posthoc_anillo.json`).
- **S34b:** conteo al 20-12, 2 CON, 6 SIN y 15 fuera; poder 0,57, 0,78 y 0,94 (`s34b_conteo_2026-12-20.json`, `s34b_poder_previo_enmienda1.json`).
- **S34c:** barrido de falsa alarma; los cuatro cuadros; C2; VOLCAT 35 de 93 contra 140 de 649; poder; FA24 19 de 41 (`s34c_resultado.json`).
- **S34d:** 4 de 35 con su intervalo; C2 0 de 2; VOLCAT 6 de 39 contra 10 de 134; poder (`s34d_resultado.json`).
- **S35a:** retro del 25-10, 08-11 y 27-11; por día 2 de 45 y 0 de 45 (`s35a_medida_2026-12-09.json`, `s35a_dias_ref.json`).
- **S35e:** p 0,032 con 28 días; efectos; poder 0,32, 0,716 y 0,996; línea base (`s35e_resultado.json`, `s35e_poder.json`, `s35e_posthoc.json`).
- **S36a:** tabla de las seis opciones y poder en A (`s36a_eleccion.json`, `s36a_poder.json`).
- **S36b:** lecturas por grupo (`s36b_compuesto.json`).
- **S36c:** cargas mínimas, razón C13 contra C14, verano y compatibilidad con 0,5 K (`s36c_respuestas.json`). El defecto está en el ruido de N días (C07), no en la transcripción.
- **S36d:** 4 de 57; 3 de 40; línea base 1 de 3; post hoc 12 de 16 y 14 de 18 (`s36d_resultado.json`, `s36d_posthoc_qa20.json`, `s36d_posthoc_qa00.json`).
- **S36e y S36f:** poder; T2 (`s36e_poder.json`, `s36f_poder.json`, `s36f_resultado.json`).
- **S38:** fase A (`s38_poder.json`); S38c (`s38c_resultado.json`, `s38c_poder.json`); S38d (`s38d_poder.json`, `s38d_resultado.json`); agua (`s38_agua.json`).
- **S39:** 0 de 25; la BTD sola, 3 de 5 (`cp_medida.json`).
- **S40:** 8 de 110 y la tabla por evento (`resumen.json`). **S41:** 0,276 y 0,782 (`s41_poder.json`). **S42a:** 0,061 y 0,660. **S42d:** 0,025 y 0,456. **S43c:** tabla completa y `CONTACTO_KM = 30.0` en `src/process/scene.py:109`.
- **Pre-registro:** en toda prueba que mide, el informe cita el commit del criterio anterior a la medida. No comprobé las fechas de cada commit contra `git log`: es SIN DATO de mi parte.
- **Honestidad de los rótulos:** de las 20 pruebas que cierran, 17 usan una frase proporcionada, y varias dicen de forma explícita qué no midieron (S42a, S42d, S34d).

## 8. Defectos ya conocidos del tramo que volví a encontrar

No sé cuáles dos selló la coordinadora. Estos son los que el propio programa ya reconoció, con el lugar donde lo hace:

1. El "rango 0,00" de S34c y S35a contaba cuadros y no días: venía de 7 días, con p mínimo de 0,125 (corrección del 04-12; enmienda 2 de S35a).
2. Las referencias compuestas de S35a estaban contaminadas con pluma (enmienda 2, parte b).
3. La máscara de verdad fina sólo veía pluma sobre nieve (enmienda 1 de S35a).
4. La señal de S35e sale de 6 días con viento hacia el O y no tiene forma de pluma (`POSTHOC_S36.md`, S36b).
5. Antuco es mal control por el lago, y se cambió de control sólo para días nuevos (S38c y S38d).
6. La línea base R1 de S36c falló por suponer el canal de 8,5 µm de ABI cuando la referencia usó SEVIRI (enmiendas 1 y 2).
7. La prueba (e) de S36e se evaluó en el nadir, donde el acimut no está definido (enmienda 1).
8. La prueba tri-espectral del panel borraba la ceniza (S39).
9. En S41, la estación imitaba a la pluma y un día pesaba 72 %.
10. En S42a, un error de código sorteaba las emisiones de fondo entre 5 días y no 7 (corregido después de ver el resultado, rótulo igual).
11. En S35e, la primera corrida tenía el bloque del cráter centrado en otro píxel (corregido antes de medir 2026).
12. En verano, el sotavento sin pluma ya sale más tibio o más frío, y el poder de primavera no se traslada (S36a, S38 fase A).

## 9. Lo que quedó sin dato

- Cuánta ceniza lleva una bocanada de Chillán. Sin eso, el límite de S36c no se puede comparar con los tres eventos con verdad fina (C08).
- La temperatura del aire a la altura de la pluma en invierno, para cerrar la cuenta de C03.
- Si Antuco dispara o no con la estadística de GOES en la ventana A de S36a. Ese p no se miró, a propósito.
- En qué cuadros disparó S34c el 31-10. El JSON guarda el conteo del día, no las horas. Se puede recalcular con los cubos, que son anteriores al 25-11.
- Si la deriva estacional de S41 es igual en el píxel con verdad y en los píxeles control de S35a (C13).
- El estado real de la bajada de la ventana B de S36a después del 14-12 (C18).
- Si las fechas de los commits de criterio son anteriores a las de medida. Leí lo que dicen los informes, no el historial de cada uno.
- Si el registro de cámaras anota la altura o el rumbo de cada pulso. No lo abrí. De eso depende cuánto se puede afinar la vía 2.

## 10. Archivos

- Informe: `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\gallant-wilson-f9212e\docs\own_volcat\s47_auditoria_fable\C\INFORME.md`
- Hallazgos: `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\gallant-wilson-f9212e\docs\own_volcat\s47_auditoria_fable\C\hallazgos.csv` (lo escribe `scripts\c_hallazgos.py`)
- Scripts, todos de sólo lectura, en `...\s47_auditoria_fable\C\scripts\`:
  - `c_canales.py`: barrido de canales por carpeta.
  - `c_cruce_s41_s26a.py`: verdad fina de S41 contra los disparos guardados de S26a (hasta el 24-11).
  - `c_s39_signo_84.py`: signo de 8,4 menos 11,2 µm en los eventos de S39, sin P08.
  - `c_contraste_invierno.py`: temperatura de la corona en invierno y primavera de 2025, con VIIRS.
- Salidas en `...\s47_auditoria_fable\C\resultados\`.
