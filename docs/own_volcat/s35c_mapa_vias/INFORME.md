# S35c: mapa priorizado de vías no probadas para que GOES-19 vea la pluma de Nevados de Chillán. Informe, 06-12-2026

Documento de decisión para Nicolás. No mide nada nuevo ni baja GOES: lee lo hecho, lo ancla a archivos y commits, lee
los manuales que ya están en el disco y ordena lo que queda por probar.

- **Base**: rama `claude/s35c-mapa-vias-e6ae61`, partida de `claude/s35-enmienda2-5c1e7a` en `62e7425` (enmienda 2 de
  S35a, 06-12). `origin/main` = `a1d9107` a la hora de escribir. Todo estado "hecho" o "abierto" se comprobó en esta
  base, no en la memoria.
- **Quién hizo qué**: la orquestadora (Opus 5.5) leyó STATUS §0 a §0-prev49, la auditoría S33 completa, los informes de
  S34a, S34c, S34d y S35a, verificó en el código seis hallazgos de S33 y repitió el barrido de canales. Dos lectores
  (subagentes, Opus 5.5) leyeron diez textos por página y dejaron sus informes con citas literales fuera del repo
  (contienen texto con derechos de terceros): `D:\goes_notas\s35\s35c\manuales_A.md` (Pavolonis 2006, 2010, 2017,
  2020, ATBD 2012, informe NOAA 2026) y `D:\goes_notas\s35\s35c\manuales_B.md` (Saint 2024, Bugliaro 2022, DL 2026,
  Heidinger y Pavolonis 2009). Las citas que sostienen una prioridad las volví a buscar yo en la capa de texto (TEXTO,
  página del PDF); aquí van en paráfrasis con su página.
- **Qué no se miró**: ningún cubo ni cuadro GOES; el dashboard; la literatura externa (la cubre la sesión hermana S35d,
  `claude/s35d-literatura-de4d93`, que no se duplicó); los 52 hallazgos de S33 que no tocan la prioridad.
- **Skills usadas**: `markitdown` y extracción por página (PDF), `scientific-brainstorming` (generación divergente,
  §5), `critico` (sobre las cinco mejores, §6).

## 1. Para geólogo, en media página

**El fenómeno.** Desde julio de 2026 Nevados de Chillán emite a diario columnas de gas y ceniza que suben 1 a 2 km
sobre un cráter de unos 3,2 km. Vista desde GOES-19, esa pluma es chica (llena 18 a 43 % de un píxel de 2 km en las dos
mañanas con verdad fina), está cerca de la superficie que tiene debajo y casi a su misma temperatura, y pasa sobre una
cumbre nevada. En el infrarrojo térmico eso es lo peor posible: la pluma casi no se distingue de su fondo. Los manuales
lo dicen sin rodeos: la detección infrarroja no es sensible a ceniza bajo unos 3 km sobre el suelo ni a cargas bajo
unos 0,25 g/m² (Saint et al. 2024, PDF p. 20 y conclusiones en p. 24, TEXTO; vale para el método del VAAC de Londres
simulado sobre océano), las emisiones menores escapan a la absorción inversa y al algoritmo de cuatro canales
(Pavolonis et al. 2006, PDF p. 28), y el cielo despejado que se calcula con un modelo meteorológico tiene sus peores
errores justo en montaña y en bordes de nieve (ATBD GOES-R 2012, PDF p. 67), con 5 K en BT11 y 1 K en la diferencia
11 menos 12 µm sobre tierra (tabla de incertidumbres, PDF p. 47).

**Por qué falló lo anterior.** De S22 a S34d se buscó la pluma con umbrales sobre una sola cantidad (la diferencia 11
menos 12 µm, C14 menos C15) contra un fondo de 2025, y se juzgó contra VOLCAT, que no es la pluma: dibuja un objeto que
sigue, de tarde y nunca de noche. Cada protección contra falsas alarmas (borde de nube, pareo por BT11, sector a
sotavento despejado) dejó ciego el píxel de la pluma. Lo probado es "no reproducimos a VOLCAT con la 11 menos 12 µm a
2 km", no "GOES no ve la pluma" (S33). Y cuando una imagen fina dice dónde mirar, el píxel de GOES sí baja cerca de
1 K (S20b): hay señal, pero de un píxel y sin un detector que la encuentre solo.

**Qué queda.** Tres tipos de vía, en este orden de valor:
1. **Verdades que no son VOLCAT**: la planilla de 31 horas para las cámaras del OVDAS (lista desde el 01-12, sin
   entregar), los reportes del RNVV de 2025 y del primer semestre de 2026, y el viento, que es física y no depende de
   nadie.
2. **Pruebas que se juzgan solas**: (a) que la señal gire con el viento en 2026 y no en 2025 (la pluma diaria, que
   arruinó los controles, aquí juega a favor); (b) que el corrimiento de 0,2 K de la cumbre de 2026 ya estuviera antes
   de la erupción, en abril a junio de 2026 contra abril a junio de 2025, los dos con GOES-19.
3. **Cantidades nuevas, con la física a favor**: la diferencia 10,3 menos 12,3 µm (C13 menos C15), que en el ejemplo
   de Fuego del propio Pavolonis da el mejor contraste para una pluma baja (capítulo 2020, PDF p. 4) y que en la prueba
   de Londres de este programa dejó la mitad de falsas alarmas que con C14; y de día, la reflectancia a 3,9 µm, porque
   la nieve es oscura en esa banda y una pluma la aclara.

**Qué recomiendo pre-registrar primero: la prueba de rotación con el viento (vía V2, §8).** Es la única que puede
mostrar "GOES ve la pluma de Chillán" con una verdad que no es VOLCAT, ni las cámaras, ni las dos mañanas cerradas, y
usa el día como unidad. Su primer paso no baja nada: contar, con el viento GFS ya guardado y el de julio a noviembre,
cuántos días tienen el viento de la capa de la pluma fuera del SE. Si son muy pocos, la prueba no puede decidir y se
para antes de gastar. En paralelo, como sesiones propias: el corrimiento antes de la erupción (V1) y el límite propio
por simulación con C13 (V6).

## 2. Lo que cambió desde S33 (para no repetirlo)

| Vía de S33 §8 | Estado hoy | Evidencia (archivo, commit) |
|---|---|---|
| 1. Planilla de 31 horas para las cámaras del OVDAS | lista, **sin entregar y sin volver** | `s33b_lista_ovdas/criterio_2026-12-01.md` (`384b343`), `PLANILLA_OVDAS.csv` (`5c1422d`); `STATUS.md` §0.b punto 1 (`98b807f`) |
| 2. REAV/RAV de oct-nov 2025 | **abierta**, ningún archivo en el repo la usa | `grep "REAV.*2025"` sólo encuentra documentos de S33 |
| 3. Prueba por día de tarde (902) | **escrita, sin medir**: 1 CON, 0 SIN, 4 fuera al 02-12; poder previo 0,57 con 5 y 5; en desarrollo sólo 2 a 4 tardes sin VOLCAT evaluables, lo probable es NO DECIDIBLE al 31-01-2027 | `s34b_tarde_por_dia/ESTADO.md` (`d686db4`), criterio `70d12a4`, enmienda 1 `02908fb` |
| 3b. Umbral contra la verdad fina | **hecha, cerrada**: la zona alcanza los 4 cuadros recién al percentil 17,5, con FA25 0,372; INÚTIL | `s34a_umbral_verdad_fina/INFORME.md` (`29e5351`), criterio `ec2094e` |
| (nueva) Píxel crudo de la corona | **hecha, cerrada**: NO SIRVE, FA25 0,255 aun a q 0,1; ve los 4 cuadros en el píxel de la pluma | `s34c_pixel_crudo/INFORME.md` (`7ef96de`), criterio `8efee25` |
| (nueva) Píxel de sotavento despejado | **hecha, cerrada**: NO SIRVE, FA25 0,114; ciega en los 4 cuadros | `s34d_sotavento/INFORME.md` (`87aedd8`), criterio `6b0d6d4` |
| (nueva) S35a, sensibilidad en el píxel que ubica una pasada fina | **viva**, 0 eventos evaluables; enmienda 1 (máscara sin nieve) y enmienda 2 (rango por día contra 2025) escritas, sin programar | `s35a_sensibilidad/ESTADO.md` (`54bc3da`), enmiendas `b7ff79a` y `62e7425` |
| 4. Separar pluma de nieve en el corrimiento (NDSI, fondo ene-jun 2026) | **abierta** | ningún script usa fechas de enero a junio de 2026 (las coincidencias de `grep` son orígenes de tiempo, `h23_medir.py:150`, `s32b_medir.py:204`) |
| 5. Correo v7 a Pavolonis | **sin enviar** | `STATUS.md` §0.b punto 3 |
| 6. Detector multibanda con fondo de 2025 | **abierta**; los manuales la bajan (§4) | barrido de canales de hoy, §3 |
| 7. 3,9 µm reflejado de día con controles de 2025 | **abierta** | C07 sólo en carpetas de calor (`calor_rayos`, `vrp_nocturno`, `s31j`, `h17`) y en el paso 2 del 17-11, cuyos insumos se perdieron (906) |
| 8. Juntar las señales débiles con regla escrita antes | **abierta**; baja por contaminación (§7) | |
| 9. Clasificador que imite a VOLCAT | **no recomendada** (S33) y sigue sin hacerse | |
| 10. Propagar las rebajas de cierre | **a medias**: STATUS sí; la lista "no conviene repetir" de `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` §6 sigue sin la salvedad, último cambio del archivo el 24-11 (`c91b9a3`) | `git log -- POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` |

## 3. Lo que nunca se usó, comprobado hoy

Barrido de canales repetido en `62e7425` con la misma regla de S33 (`scripts/s35c_canales_por_carpeta.py`, copia del de
S33 que sólo cambia la carpeta de salida y excluye esta carpeta; salida `resultados/canales_por_carpeta_salida.txt`).
Control positivo cumplido (C10 en beta73, C02 y C05 en s31f, C07 en vrp_nocturno). **Igual que el 01-12**: S34 y S35a
no agregaron ninguna banda.

| Qué | Estado hoy | Anclaje |
|---|---|---|
| C08 (6,2 µm), C09 (6,9 µm), C12 (9,6 µm), C16 (13,3 µm) | 0 carpetas | barrido de hoy |
| C13 (10,3 µm) | 1 carpeta (`vaac_londres`), donde separó mejor que C14 (verificado, §9) | barrido; `vaac_londres/INFORME.md:98-104,136-141` (`498dfff`) |
| C11 (8,4 µm) | 10 carpetas, nunca con criterio propio contra fondo tranquilo (verificado, §9) | barrido; hallazgo 203 |
| C10 (7,3 µm) | β73 con controles contaminados; 7 carpetas, ninguna con fondo 2025 | barrido; S20c |
| 3,9 µm reflejado de día contra fondo limpio | nunca | ver vía 7 arriba |
| C02 contra un fondo del mismo día | nunca (S31f contra 2025) | `s31f_luz_reflejada/INFORME.md` (`ae31b71`) |
| C06 (2,2 µm) | sólo S21b | barrido |
| GOES-18 como segunda vista | sólo C02 y navegación (S21c); su infrarrojo nunca | `s21c_goes18_estereo/` (`53eaf91`) |
| Fondo de enero a junio de 2026 | nunca | `grep` de fechas, §2 |
| Fondo de abril a junio de 2025 (GOES-19 ya operativo desde abril) | nunca | idem |
| REAV/RAV 2025 y primer semestre de 2026 | nunca | §2 |
| Cámaras del OVDAS como verdad | nunca; planilla pendiente | §2 |
| Viento como verdad propia (no como covariable) | nunca: el GFS se usó para dirigir sectores (S34d), altura (S22c, S27b) y para comparar con REAV (H10) | `direccion_pluma/`, `s34d_sotavento/` |
| Humedad en los detectores de S20 en adelante | nunca (sí en `lut_h15` y `beta73`, con TPW y GFS) | `grep "tpw\|pwat"` |
| Productos NOAA L2 | usados: ACMF, ACHA2KMF, FDCF, LVTPF (en `src/`); nunca: vientos por movimiento (DMW), aerosol (ADP, AOD), agua precipitable | `grep "ABI-L2-"` en `docs/own_volcat` y `src/` |
| Sector de mesoescala de 1 min | nunca; NOAA lo asigna y normalmente no apunta a Chile | `temporal_h13/INFORME_H13.md:117-118` |

## 4. Lo que dicen los manuales del disco

Lectura completa de los textos de `docs/own_volcat/` y de `D:\goes_notas\` que tratan de ceniza (lista en el
encabezado). Cada fila dice qué afirma el texto, en paráfrasis, con su página del PDF (TEXTO, capa de texto), y qué
significa aquí (INFERENCIA salvo que se diga). La cita literal está en los informes de los lectores en `D:\`.

### 4.1 Límites (descartan o bajan vías)

| Texto | Qué dice | Qué significa para Chillán |
|---|---|---|
| Saint et al. 2024, PDF p. 20 y 24 (comprobado por mí) | la detección y el retrieval infrarrojos (método de Francis 2012, radiancias simuladas, océano sin nubes) no son sensibles a ceniza bajo unos 3 km sobre el suelo ni bajo unos 0,25 g/m² | la pluma va 1 a 2 km sobre la cumbre: cae bajo ese límite. No es absoluto (sobre océano y con otro método), y S20b midió casi 1 K en el píxel de la pluma; pero dice que no hay que esperar un detector IR por umbral |
| Pavolonis et al. 2006, PDF p. 28 (comprobado) | ni la absorción inversa ni su algoritmo de cuatro canales son sensibles a emisiones volcánicas muy menores | lo mismo, para el método de día |
| Capítulo Pavolonis 2020, PDF p. 4 (comprobado) | la detección de ceniza de baja altura es la más afectada por los factores que interfieren | idem |
| ATBD GOES-R 2012, PDF p. 67 y tabla de p. 47 (comprobado) | el cielo despejado calculado tiene errores grandes en montaña, costas y bordes de nieve; sobre tierra supone 5 K en BT11 y 1 K en BTD 11-12 | explica por qué H3, H11, H12 y E2 (cielo GFS) no separaron; no volver a un cielo modelado sin corregir el terreno |
| Capítulo 2020, PDF p. 2 (comprobado) | C12 no se usa por la absorción del ozono, y C08 y C09 por la del vapor de agua | **C08, C09 y C12 salen del mapa**: el autor los descarta para nubes volcánicas, y una pluma a 4 o 5 km queda bajo el pico de sensibilidad de las bandas de vapor (INFERENCIA) |
| Capítulo 2020, PDF p. 3 y 4 (lector A) | C16 casi siempre queda más fría que las otras ventanas por el CO2 y no sirve para ceniza sin corrección atmosférica | C16 sirve para altura de capas finas de nivel medio (ATBD, PDF p. 12), no como detector |
| Capítulo 2020, PDF p. 19 (comprobado) | en Sabancaya, terreno complejo y una emisividad de superficie que varía entre 10 y 12 µm como la de la ceniza hacen de la falsa detección un problema común | el suelo volcánico imita a la ceniza en 11-12 µm: es la falsa alarma de 2025 de S34c y S34d |
| Heidinger y Pavolonis 2009, PDF p. 15 (lector B) | los imagers pasivos siguen a CALIPSO sólo desde emisividades de 0,2 a 0,4 | con f de 0,18 a 0,43 y emisividad propia baja, lo que ve el píxel es f·ε, debajo de eso |
| Pavolonis et al. 2006, PDF p. 26 (comprobado) | con nieve debajo, la prueba de la razón 3,75/0,65 µm pierde eficacia | de día sobre nieve, usar la reflectancia a 3,9 µm, no la razón |

### 4.2 Física o productos no explotados

| Idea | Qué dice el texto | Nota (lector o mía) |
|---|---|---|
| **C13 menos C15** (10,3 menos 12,3 µm) | en la pluma de Fuego del 05-12-2018, de troposfera baja a media, es la diferencia con mayor contraste contra el fondo (capítulo 2020, PDF p. 4, comprobado) | 4/5. Coincide con la prueba de Londres del programa: con C13 la variante L0 dispara en 1,6 % del control contra 8,5 % con C14, con casi la misma fracción en la huella, y en el disco sin pluma baja de 25 % a 6 % (`vaac_londres/INFORME.md:98-104,136-141`) |
| **β con 10,3 µm en el denominador** (12,3/10,3; 8,4/10,3; 7,3/10,3) | es la línea base operativa del componente de detección (capítulo 2020, PDF p. 12, comprobado) | 3/5. El programa usó 11,2 µm en el denominador en H3, H11, β73 y E2; nunca β(x/10,3) |
| **Reflectancia a 3,9 µm de día sobre nieve** | el hielo refleja menos a 3,75 µm que el agua o la ceniza (2006, PDF p. 10, comprobado); su tabla tiene una prueba diseñada para nieve que usa la reflectancia a 3,75 µm y no la razón, con BTD < −0,2 K y sólo al sur de 50° (2006, PDF p. 57, comprobado) | 4/5 para detectar "algo" sobre nieve. El agua de un cúmulo también refleja a 3,9 µm: separa nube de nieve, no pluma de cúmulo |
| **Umbral más agresivo cerca de una anomalía térmica** | para plumas con mucha agua líquida, aflojar la prueba de la razón 3,75/0,65 en píxeles cerca de anomalías térmicas (2006, PDF p. 22, comprobado) | 3/5. Es el trato especial al volcán que VOLCAT aplica (H2); Chillán tiene calor en el cráter desde el 24-10 |
| **Ángulo de dispersión** | los umbrales de día se definen por intervalos de 10° de ángulo de dispersión (2006, PDF p. 19, comprobado) | 3/5 como diagnóstico, sin bajar nada: ¿VOLCAT publica Chillán de tarde porque el ángulo de dispersión la favorece? No detecta; ordena en qué horas una vía de reflectancia tiene poder |
| **Simular la pluma para conocer el límite propio** | Saint usa radiancias simuladas porque ahí la verdad se conoce (PDF p. 3) y pide repetirlo con ABI (PDF p. 20); Bugliaro entrena con simulaciones (PDF p. 3) | 4/5. El programa tiene su propio modelo radiativo (`D:\goes_cache\rt`, PR 71) y nunca calculó qué f·ε ve cada combinación de bandas sobre una cumbre nevada a 3,2 km |
| Temperatura de la nube fijada a la altura conocida | en nube baja, β calculada con la tropopausa depende de la temperatura efectiva más que de la microfísica (2010, PDF p. 10, lector A) | 3/5, condicional: sólo si las β del programa usaron la tropopausa (no lo revisé) |
| 3,9 menos 10,3 µm de noche | la ceniza es más transparente a 3,9 que a 10,3 µm (capítulo 2020, PDF p. 6, lector A) | 2/5: de noche VOLCAT no dibuja Chillán y el contraste nocturno es de 2,4 a 3,2 K (A2 de S33) |
| Desviación estándar 3×3 como rasgo espacial | Heidinger y Pavolonis 2009, PDF p. 7 (lector B) | 2/5: ya es lo que el anillo y la textura miraron |
| Bosque aleatorio NOAA 2026 | POD 0,92, falsas alarmas 0,49 contra 0,75 (informe NOAA 2026, p. 8 y 109, lector A); no dice sensor ni variables | sin uso hasta saber qué es |

No se encontró en ninguno de los diez textos la regla de nacimiento ASHPLUMEPUFF ni la de seguimiento: sigue siendo lo
que sólo puede contestar el correo a Pavolonis.

## 5. Generación de opciones (divergente, antes de filtrar)

Con `scientific-brainstorming` (inversión de supuestos, cambio de escala, analogía de otras disciplinas). Se anota de
dónde sale cada una; el filtro viene en §6 y §7.

| # | Idea | Técnica | Pasa el filtro de decisiones firmes |
|---|---|---|---|
| V1 | El corrimiento de 0,2 K de 2026, ¿ya estaba antes de la pluma? Abril a junio de 2025 contra abril a junio de 2026, ambos GOES-19, y serie continua por píxel | inversión de S-3 | sí |
| V2 | Rotación con el viento: el lado bajo de la cumbre gira con el viento de la capa de la pluma en 2026 y no en 2025 ni en Antuco y Longaví | analogía con la estimación de fuentes puntuales por rotación con el viento en imágenes de gases; cambio de escala (del cuadro al día) | sí; verdad física, no VOLCAT |
| V3 | Reflectancia a 3,9 µm de día sobre nieve, cada píxel contra su costumbre a igual hora | física de §4.2 | sí; juzgar con planilla |
| V4 | Filtro adaptado a lo largo del eje de sotavento | analogía del filtro adaptado | sí, pero es pariente de S34d |
| V5 | Detector multibanda (anomalía tipo RX con C10, C11, C13, C14, C15, C16) | combinar | sí; los manuales lo bajan |
| V6 | Límite propio por simulación (modelo radiativo propio, cumbre nevada, f y ε variables, β de 0,7 a 1,0) para C14-C15, C13-C15, β(x/10,3) y 3,9 µm | analogía de Saint y Bugliaro | sí |
| V7 | Ángulo de dispersión contra la hora de publicación de VOLCAT | física de §4.2 | sí, como diagnóstico |
| V8 | GOES-18 en infrarrojo: el camino oblicuo (79°) alarga la pluma | cambio de geometría | sí, pero el píxel crece en el mismo factor (INFERENCIA) |
| V9 | Juntar señales débiles ya medidas (S33 vía 8) | combinar | sí, pero heredan S-1 y S-2 |
| V10 | Vientos por movimiento de GOES (DMW) en lugar del GFS para el rumbo | sustituir | sí, como insumo de V2 o V4 |
| V11 | Cambio de nivel de la cumbre en la fecha de inicio de la erupción (serie de 2026 menos 2025 de abril a diciembre) | cambio de escala temporal | sí; se funde con V1 |
| D1 | VIIRS como verdad de tarde | | **no**: decisión del 13-09 |
| D2 | Nacimiento desde cámaras o REAV (detector híbrido) | | **no**: decisión del 24-11 |
| D3 | Otra regla sobre el 25-10 o el 08-11 | | **no**: decisión del 03-12 |
| D4 | C08, C09, C12 | | descartadas por el manual (§4.1) |
| D5 | Pedir un sector de mesoescala sobre Chillán | | no depende del proyecto: lo asigna NOAA |

## 6. Crítica de las cinco mejores (skill `critico`)

Resumen del abogado del diablo sobre V1 a V5, con su evidencia:

1. **Sólo V1 y V2 traen su propia verdad.** V3, V4 y V5 necesitan la planilla del OVDAS o eventos de S35a para decir
   "ve la pluma"; la planilla no volvió y S35a tiene 0 eventos. Sin eso terminan juzgadas contra VOLCAT (S-2) o sólo
   contra la falsa alarma de 2025.
2. **Las tres infrarrojas chocan con el límite de Saint**, aunque no es absoluto (S20b midió casi 1 K). Juntar días
   achica el ruido al azar, no el sesgo que se repite; sumar píxeles a lo largo del eje diluye una pluma de 2 a 4
   píxeles. Antes de V4 o V5, la simulación de V6.
3. **V1 ya no puede separar "calibración"**: la corrección regional resta la mediana de los controles a más de 45 km
   (`s25a_crater/criterio_2026-11-25.md:44`) y Antuco y Longaví no repiten el corrimiento
   (`s33_auditoria/verificacion/V1.md:137`). Lo que separa es pluma contra superficie propia de Chillán, con dos
   confusiones: otoño no es primavera (otra nieve) y el inicio de la erupción es gradual y cae con la nieve de
   invierno. El corrimiento no es parejo entre píxeles ni entre noche y tarde (`V1.md:360`). "Sin pluma antes de julio"
   vuelve a ser la palabra de Nicolás si no hay RAV.
4. **V2 y V4 dependen del GFS justo donde falla**: acierta el rumbo con 3 a 36° sobre 3 m/s y falla en calma
   (`direccion_pluma/`, H10); el 25-10 erró 69° con 2,2 m/s (S34d). En primavera 60 de 90 huellas van entre E y S
   (S30b): pocos rumbos distintos, poco poder. Las nubes de sotavento y el foehn también giran con el viento (hallazgo
   309: nadie midió la humedad). V4 es casi S34d.
5. **V3 confunde pluma con cúmulo de cumbre** (en S21b, 85 a 93 % de los pares de tarde de control tenían cúmulos en la cumbre; tabla 3.9 de `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md`), las tablas de
   día de VOLCAT no validaron contra Fuego (H18) y la nieve se va: 33 a 39 % del círculo de 5 km a fines de noviembre
   (`s35a_sensibilidad/ESTADO.md` §3). La razón con 0,65 µm, que separa ceniza de agua, pierde eficacia sobre nieve
   (Pavolonis 2006, PDF p. 26).

**¿Siguen en pie?** Sí con condiciones: V1 y V2 son las únicas que se juzgan sin VOLCAT ni planilla; V3 espera la
planilla; V4 y V5 no se abren antes de V6.

## 7. Mapa priorizado

Riesgo de supuesto, por los cinco de S33: S-1 día sin VOLCAT = sin pluma; S-2 huella VOLCAT = pluma; S-3 2025 tranquilo
y misma superficie; S-4 pluma = ceniza β 0,7; S-5 una sola cantidad. Costos de disco con la referencia de S25b: C14,
C15 y ACMF del bloque de Chillán para dos meses ocupan 0,7 GB (`s25b_fondo_2024/INFORME.md:7`); el viento GFS de 248
horas, 1,1 MB (`s34d_sotavento/INFORME.md`). D: tenía unos 20 GB libres el 06-12 a las 05 UTC (piso 6,5 GB; otra sesión puede estar escribiendo), así que caben las tres
primeras en paralelo.

| Prioridad | Vía | Pregunta que decide | Verdad que la juzga (¿existe hoy?) | Costo | Poder esperado (día como unidad) | Riesgo de supuesto | ¿Sesión propia en paralelo? |
|---|---|---|---|---|---|---|---|
| 0 (sin cómputo) | Planilla de 31 h al OVDAS | ¿la unión S26a ve pluma que VOLCAT no dibuja? ¿VOLCAT acierta? | cámaras del OVDAS (no ha vuelto) | 2 a 4 h de un observador | descriptivo con 31 horas; juzga V3, V4, V5 | ninguno | no: la entrega Nicolás |
| 0 (sin cómputo) | RAV del RNVV de oct-nov 2025 y de ene a jun de 2026 | ¿2025 fue tranquilo? ¿antes de julio de 2026 no había pluma? | reportes oficiales (existen, no bajados) | una búsqueda en el RNVV o en Wayback (según la memoria del proyecto, el sitio nuevo del RNVV no guarda archivo y los PDF viejos se recuperan por Wayback; no comprobado hoy) | condiciona V1 y todo fondo de 2025 | quita S-3 | sí, sesión corta de búsqueda (skill `investigacion`) |
| **1** | **V2, rotación con el viento** | ¿el lado de la cumbre con la diferencia más baja (cada píxel contra su propia costumbre) gira con el rumbo GFS de 650 a 550 hPa en 2026, más que en 2025 y más que en Antuco y Longaví? | el viento (GFS existe; H10 lo valida sobre 3 m/s); 2025 y cumbres de control como nulo | paso 0 sin descarga (contar días por rumbo); luego 1 a 2 sesiones y unos 1,5 a 2 GB si hace falta julio a septiembre de 2025 y 2026 | desconocido: depende de cuántos días hay fuera del SE; **el paso 0 lo calcula antes de medir**, con un control positivo que inyecta una pluma sintética a lo largo del viento sobre días de 2025 | S-5 (sigue siendo BTD; mitigable sumando C13), S-3 (2025 como nulo; mitigado por las cumbres de control); evita S-1 y S-2 | **sí** |
| **2** | **V1, corrimiento antes de la erupción** (fundida con V11) | ¿la cumbre de Chillán ya estaba 0,2 K bajo su costumbre en abril a junio de 2026, contra abril a junio de 2025, antes de la pluma? ¿y la diferencia 2026 menos 2025 cambia de nivel con el inicio de la erupción? | ausencia de pluma antes de julio (palabra de Nicolás; mejor con el RAV de 2026) | 1 sesión; abril a junio de 2025 y 2026, unos 1,5 GB | alto para el nivel (unos 90 días por año, cada píxel contra sí mismo); bajo para atribuir la causa (otoño, nieve) | S-3 (es justo lo que prueba) | **sí** |
| **3** | **V6, límite propio por simulación, con C13** | ¿qué f·ε de una pluma a 1 a 2 km sobre una cumbre nevada a 3,2 km llega a ver C14-C15, C13-C15, β(12/10,3) y la reflectancia a 3,9 µm, con el ruido medido de cada píxel en 2025? | la física del modelo radiativo propio (`D:\goes_cache\rt`) y el ruido de los cubos de 2025 en D: | 1 sesión; sin descarga para C14 y C15; C13 de los días de 2025 y del cubo de 2026, unos 0,4 GB | no es una prueba de sí o no: da el poder de V2, V3, V4 y V5 antes de abrirlas | S-4 si sólo simula ceniza β 0,7: **exigir** β de 0,7 a 1,0 y una capa con agua | **sí** |
| 4 | V3, reflectancia a 3,9 µm de día sobre nieve | ¿el píxel de la pluma sube a 3,9 µm más de lo que sube por cúmulos a la misma hora? | planilla del OVDAS (horas de oct-nov, con nieve); S35a si junta eventos | 1 sesión; C07 y C02 de oct-nov 2025 y 2026, unos 1 a 2 GB | bajo sin planilla; el contraste se pierde con el deshielo, así que se juzga con horas de oct-nov ya pasadas | S-1 si el nulo es "día sin VOLCAT" | sí, después de que vuelva la planilla |
| 5 | Prueba por día de tarde (S34b) y S35a | ya escritas | VOLCAT por día (S34b); pasadas finas (S35a) | cosecha semanal | 0,57 con 5 y 5 (S34b); S35a casi seguro NO DECIDIBLE en verano | S-1 y S-2 (S34b) | ya están en curso |
| 6 | V7, ángulo de dispersión | ¿VOLCAT publica Chillán cuando el ángulo de dispersión favorece una pluma tenue? | catálogo VOLCAT ya cosechado (sólo explica a VOLCAT) | media sesión, sin descarga | descriptivo | S-2 | se puede sumar a V6 |
| 7 | V9, juntar señales débiles | ¿la firma de 0,1 a 0,4 K es sistemática? | resultados guardados | media sesión | bajo: casi todas esas señales se midieron dentro de huellas VOLCAT o con controles con pluma | S-1, S-2 | no |
| aplazar | V4, V5, V8 | | | | | | no antes de V6 |

**Qué vías pueden correr como sesiones propias a la vez**: V2, V1 y V6 tocan carpetas distintas, no dependen entre sí
y caben en D:. La búsqueda de RAV también. V3 espera la planilla.

## 8. Recomendación: la primera vía a pre-registrar es V2, rotación con el viento

**Por qué ésta y no otra.** La pluma de Chillán está todos los días y eso arruinó cada control de 2026. En esta prueba
la persistencia es la ventaja: una pluma diaria tiene que aparecer del lado hacia donde sopla el viento, y moverse
cuando el viento cambia. La nieve, el depósito, la calibración y el ruido fijo de los píxeles altos del SE (S31d) no
giran con el viento. Lo que sí gira con el viento son las nubes de sotavento y el foehn, y por eso el nulo es doble:
2025 en Chillán y 2026 en Antuco y Longaví. No usa VOLCAT, ni las cámaras, ni el 25-10 ni el 08-11, y su unidad es el
día.

**Esqueleto que el criterio tendría que fijar antes de medir** (no es el criterio; lo escribe y empuja la sesión que
la abra):
- **Paso 0, sin descargar nada**: con el GFS de 650 a 550 hPa, contar por año los días con rapidez de 3 m/s o más y
  el rumbo de la tarde (o de la mañana) en cada cuadrante. Si hay menos de un número fijado de días fuera del cuadrante
  SE en 2026, el rótulo es NO DECIDIBLE y la prueba se para. Si faltan días, ampliar a julio a septiembre (vientos del
  oeste y del suroeste tras los frentes) antes de abrir datos de pluma.
- **Cantidad**: por cuadro, la diferencia propia de cada píxel de la corona de 4 a 20 km contra su base de 2025 (la
  A_p de S34c, con su corrección regional), promediada en el semicírculo a sotavento menos el de barlovento, y
  promediada por día. Con C13 menos C15 como cantidad secundaria fijada antes, informativa.
- **Nulo**: permutar el rumbo entre días del mismo año (rotación de las etiquetas de viento), en 2026 y en 2025; y la
  misma cantidad en Antuco y Longaví en 2026.
- **Control positivo**: pluma sintética de f·ε fijada (por ejemplo la de S20b) pintada a lo largo del viento sobre días
  de 2025; el poder sale de ahí y se escribe antes.
- **Rótulos**: SIGUE AL VIENTO solo si 2026 rechaza, 2025 no rechaza y las cumbres de control no rechazan; si 2025 o
  las cumbres también rechazan, NO SEPARA (meteorología); si el paso 0 no junta días, NO DECIDIBLE.
- **Riesgos ya escritos**: GFS en calma (dejar fuera bajo 3 m/s), paralaje (corrige el rumbo aparente con la altura,
  como en S22c), nube de la ACMF que borra el píxel de la pluma (no exigir cielo despejado en sotavento: la lección de
  S34).

**Si V2 sale SIGUE AL VIENTO**, se tiene por primera vez una prueba de que GOES-19 ve la pluma de Chillán sin VOLCAT,
y recién entonces vale la pena un detector (V4 con el poder de V6). **Si sale NO SEPARA**, la meteorología de sotavento
pesa más que la pluma en el IR de 2 km, y el camino que queda es de día (V3) con la planilla.

## 9. Hallazgos de S33 verificados aquí (leyendo el código y los informes, sin recalcular)

| Hallazgo | Veredicto | Evidencia |
|---|---|---|
| 205: H13 concluye "lo temporal no rescata" con un diseño que cancela una pluma persistente | **CONFIRMADO** | `temporal_h13/INFORME_H13.md:74-77`: el propio informe dice que una pluma que ya estaba antes no cambia y que un solo cuadro sí queda del lado ceniza (BTD AUC 0,612). La diferencia de 10 min no es la escala de una pluma diaria; la rotación con el viento sí (V2) |
| 214: C13 separó mejor en Londres y no se siguió | **CONFIRMADO** | `vaac_londres/INFORME.md:98-104` (L0 con C13: P menos C +0,18 contra +0,13 con C14) y `:136-141` (falsas alarmas del disco de 25 % a 6 %); el barrido de hoy no encuentra C13 en ninguna otra carpeta. Sube a V6 |
| 203: el hilo de 8,4 µm nunca tuvo criterio propio | **CONFIRMADO** | `vaac_londres/INFORME.md:179-183` pide un criterio nuevo; `h22_pluma_desprendida/INFORME.md:244-256` lo deja en SOSPECHA débil, explicada en su mayor parte por suelo tibio. No sube de prioridad: el suelo silicatado baja el 8,4 µm igual que la ceniza (Londres §5, punto 1) |
| 409: nunca se usó un fondo del mismo 2026 antes de la erupción | **CONFIRMADO** | `grep` de fechas de enero a junio de 2026 en los `.py`: sólo orígenes de tiempo. Sostiene V1 |
| 309: el sesgo SE se atribuye a la humedad y nadie la mide | **CONFIRMADO EN PARTE** | en S20 a S34 ningún detector lee humedad; sí existen extractores de TPW en `lut_h15/cielo_sesgo/scripts/extraer_tpw.py` y del GFS en `beta73`. Entra como covariable de V2 |
| 108 y 220: entradas que el proyecto nunca usó | **CONFIRMADO** | barrido de hoy, §3 |

Uno nuevo (S35c-1, gravedad 3): **la rebaja de S33 no llegó al documento madre.** `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md`
§6 mantiene la lista "no conviene repetir" (anomalía de fondo, β73, Londres, cambio entre cuadros, 8,5 µm sola) sin
la salvedad de S20c; su último commit es del 24-11 (`c91b9a3`). Una sesión que lea sólo ese documento descartaría C13 y
la escala temporal larga. Arreglo: una hora, una nota al pie de la lista que apunte a S33 §7 y a este informe.

## 10. Lo que este informe no decide

- Si hay que levantar alguna decisión firme (VIIRS, detector híbrido): no se propone; las cinco vías vivas caben dentro.
- La literatura externa reciente (lo cubre S35d).
- Si el corrimiento de 0,2 K es pluma: lo pone a prueba V1, junto con el RAV de 2026.

## 11. Archivos

- Este informe: `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s35c-mapa-vias-e6ae61\docs\own_volcat\s35c_mapa_vias\INFORME.md`
- Barrido de canales: `...\s35c_mapa_vias\scripts\s35c_canales_por_carpeta.py` y `...\s35c_mapa_vias\resultados\canales_por_carpeta_salida.txt` (más `.csv` y `.json`).
- Informes de los lectores de manuales, con citas literales (fuera del repo): `D:\goes_notas\s35\s35c\manuales_A.md` y `D:\goes_notas\s35\s35c\manuales_B.md`.
- Textos por página usados por los lectores (temporales): `C:\Users\nmend\AppData\Local\Temp\claude\s\200168197319\scratchpad\pag\`.
