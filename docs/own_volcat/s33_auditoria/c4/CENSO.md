# S33, frente C4: censo de S28a a S32c (auditoría transversal de la detección propia de Chillán)

- **Hora del servidor**: inicio 2026-12-01 20:01 UTC, cierre del texto 2026-12-01 20:12 UTC en adelante (`date -u`).
- **Commit medido**: `c69ee52` (rama `claude/s33-auditoria-1d44bf`, base `origin/main` 976efa4). Durante el trabajo el
  HEAD del worktree pasó a `0bd8ab1` por commits de otras sesiones (síntesis S33 y S33b); `git diff --stat c69ee52
  0bd8ab1` no toca ninguna carpeta de mi período.
- **Modelo y esfuerzo**: Opus 5.5; el esfuerzo es el que fijó la sesión que me lanzó (no lo leí en ninguna salida).
- **Censo por fila**: `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s33-auditoria-1d44bf\docs\own_volcat\s33_auditoria\c4\censo.csv`
  (30 filas, escrito con el módulo `csv`; el texto del CSV va sin tildes para evitar problemas de codificación).
- **Scripts propios (sólo lectura y recálculo)** en el scratchpad de la sesión:
  `C:\Users\nmend\AppData\Local\Temp\claude\656c85a4236d5d2a\901783f4-8152-438f-be8b-b32bb8773333\scratchpad\p_sin_obs.py`,
  `...\scratchpad\se_dia.py` y `...\scratchpad\c4_censo_csv.py`.
- **Qué NO miré**: los scripts de medida de cada carpeta salvo `s30a_nulo.py`, `s30a_confirmar.py:300-378` y
  `s32b_medir.py:76-107`; los criterios salvo el de S28a, la parte 1 de S29a, la enmienda v1 de S30a y el inicio de la
  v2 (S31b); `PASO0_FUENTES.md` de S32b; los informes de los frentes F1 a F4 y verificadores de S28b (sólo `INFORME.md`,
  `hallazgos.csv` y el 406 de F4); las figuras; los datos de D: salvo `disparos_s30a.npz`, `clases_medida.csv`,
  `tabla_2026.csv` y los logs de calibración de S30a. No corrí ningún detector ni abrí L1b. No verifiqué empujes
  (reflog del remoto), sólo el orden de commits.

## En una pantalla

1. El NO CONFIRMA de la zona y la unión (S32a), que cerró las tres reglas, sale entero de meter los 3 días observados en
   el conjunto de referencia del nulo: con sólo días de 2025, la unión da p 8,2e-6 (ninguna de 121.511 colocaciones
   iguala R 0,85) y la zona 2,8e-4; ningún día de 2025 ni de 2024 se parece a esas tardes de 2026 (hallazgo 401).
2. En todo el período la única verdad de pluma fue VOLCAT, que según S32b y S32c no sigue la ceniza oficial en otros
   volcanes, nunca dibuja Chillán de noche y falta en 20 de 30 días con pluma; ningún script usó las cámaras del OVDAS.
   Lo que se cerró es "no reproducimos a VOLCAT", no "el IR de 2 km no ve la pluma" (402).
3. Tres lecturas que apagaron vías no separan lo que dicen: el sesgo SE del anillo es nocturno en 2025 (de día 21 de 52)
   y en 2026 de día es 32 de 32 (403); T1 pierde poder sobre una pluma sintética al SE tanto como pierde alcance (404);
   el espejo S31j fijó su falsa alarma sin la compuerta de calor que es justo lo que le da la suya a VOLCAT (405).
4. STATUS sube a "CONFIRMADO no separan" un conjunto de pruebas NO DECIDIBLE y SIN PODER (407), y el espejo de S32b y
   S32c usa una línea base de 30 días que absorbe una pluma diaria (406): los cierres "nacimiento por IR de 2 km" y "luz
   reflejada no ve" son DÉBILES.
5. Nunca se usaron: un fondo del mismo 2026 antes de la erupción (ene-jun), C08 a C13 y C16, GOES-18, C02 con fondo del
   mismo día; y la vía que recomiendan S31j y S32a (nacimiento desde cámaras o REAV) choca con la decisión de Nicolás del
   24-11 (detecta sólo GOES) y necesita su decisión (409 a 411).

## 1. Hallazgos (orden por gravedad)

### 401. El NO CONFIRMA de zona y unión de S32a depende entero de los días observados dentro del nulo

- PREGUNTA: Q4 (diseño que no puede ganar para una pluma continua) y Q3 (la pluma se define por las horas de VOLCAT).
- ARCHIVO:LÍNEA: `s30a_enmienda/enmienda_2026-11-26.md:53-63` (v1: la referencia incluye los k días nuevos);
  `s30a_enmienda/scripts/s30a_confirmar.py:350-357` (concatena los días nuevos al fondo); `s32a_confirmacion/INFORME.md:41-42`
  (p 0,015 y 0,010), `:58-62` ("Contra 2025 el acierto es raro (1,5 % y 1,0 % de las colocaciones lo igualan)").
  SCRIPT:SALIDA `p_sin_obs.py` (lee `D:\goes_notas\s30\s30a\disparos_s30a.npz` y `D:\goes_notas\s30\confirmacion\medida\clases_medida.csv`,
  P por día 8, 1, 11):
  `S26a fondo 2025 solo fondo: p=8.23e-06 R=0.85 validas=121511 ge=0`; `S25a ... p=2.80e-04 R=0.70 validas=121511 ge=33`;
  `S23b ... p=4.01e-03 R=0.50 validas=42891 ge=171`; con 2024 sólo: unión 1,05e-5 (0 de 95.152), zona 9,7e-3.
- QUÉ PASA: de las 1.534 colocaciones que igualan a la unión, ninguna está hecha sólo con días de 2025: todas usan alguno
  de los 3 días observados (25 a 27-11), que dispararon en 58 a 122 de 144 cuadros. En la zona, 33 de 2.207. Con la
  referencia que había pedido S28b (§4a.2, sólo 2025) la zona y la unión escribirían CONFIRMA (R 0,70 ≥ 0,25 y 0,85 ≥ 0,40,
  p bajo alfa 0,001). El cambio v1 se justificó por la calibración del anillo (`enmienda:220-226`) y es una permutación
  exacta válida, pero responde otra pregunta: "¿los aciertos son propios de las horas de VOLCAT dentro de esos días?". Un
  detector que vea una pluma que está todo el día (Nicolás, 24-11) no puede ganar esa prueba. La frase de S32a:61-62 está
  mal rotulada: el 1,0 % y el 1,5 % no son "contra 2025" sino colocaciones que mezclan 2025 con los días observados.
- QUÉ CAMBIA: "las tres reglas quedan cerradas" sigue valiendo como regla pre-registrada, pero la lectura "acertar es
  barato" se queda corta: ninguna combinación de días de dos años tranquilos alcanza lo que la zona y la unión hicieron en
  esas tres tardes. Si ese "encendido todo el día" es la pluma diaria o la cumbre de 2026 (nieve, S31i y S31f) no lo midió
  nadie, y es justo lo que las cámaras del OVDAS dirían. Reabre la vía "zona del cráter como detector de estado del día",
  no la de "detector de las horas de VOLCAT".
- CÓMO REPRODUCIRLO: `python -I -B C:\Users\nmend\AppData\Local\Temp\claude\656c85a4236d5d2a\901783f4-8152-438f-be8b-b32bb8773333\scratchpad\p_sin_obs.py`;
  comprobación del conteo: 65·64·63 − 1 = 262.079 y 58·57·56 − 1 = 185.135, las "colocaciones posibles" del JSON de S32a.
- CONFIANZA: CONFIRMADO (cifras recalculadas desde el fondo congelado y las clases medidas; no recalculé el p con los días
  observados porque sus F por cuadro no quedaron guardados y eso pediría correr el detector sobre días nuevos).
- GRAVEDAD: 5.

### 402. La única verdad de pluma del período es VOLCAT, y VOLCAT no sigue a la pluma

- PREGUNTA: Q3, Q2 (fuente de verdad nunca usada) y Q5.
- ARCHIVO:LÍNEA: `s32c_chillan_congelado/INFORME.md:19-23` (VOLCAT dibuja Chillán en 10 de 30 días y nunca de 21:00 a
  05:00 hora de Chile), `:114-115` ("la pluma diaria que reporta el observatorio no aparece en VOLCAT en 20 de 30 días");
  `s32b_otros_volcanes/INFORME.md:7-10,44-48` (pinta Sabancaya en días de sólo gas, casi nunca Reventador ni Fuego);
  `s30b_huella_volcat/INFORME.md:20` (P = objeto a 10 km o menos); `s31f_luz_reflejada/INFORME.md:36-40` (en 2026 casi
  toda tarde despejada es tarde con VOLCAT); `STATUS.md:149` (cámaras del OVDAS, decisión 4 sin cumplir). SCRIPT:SALIDA:
  `grep -rliE "camara|cámara|ovdas" --include=*.py` sobre las 16 carpetas con scripts del período: ningún archivo.
- QUÉ PASA: de las 30 filas del censo, 21 usan a VOLCAT como verdad o como control (P, N, huella, oráculo, nacimientos) y
  ninguna usa una verdad independiente de pluma cruzada con GOES (la única escena fina, S31g del 25-11, no se cruzó).
  Los controles "N" son a la vez días nublados (S31f) y días con pluma según el observatorio.
- QUÉ CAMBIA: la conclusión central que se le entrega a Nicolás ("el IR de 2 km no ve la pluma de Chillán") está probada
  en este período sólo como "no reproduce los cuadros P de VOLCAT", que cubren un tercio de los días con pluma y sólo de
  día. Las pruebas que miran posición (S30b, S31a, S31c, S31e, S31h) heredan además la huella truncada de VOLCAT.
- CÓMO REPRODUCIRLO: leer las líneas citadas; el `grep` de arriba.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 5.

### 403. El sesgo SE del anillo en 2025 es nocturno; de día, donde viven los P de VOLCAT, 2026 va al SE siempre y 2025 no

- PREGUNTA: Q1.
- ARCHIVO:LÍNEA: `s31d_sesgo_se/INFORME.md:84` (12 a 24 UTC: 21 de 52 al SE, 0,40; 00 a 12 UTC: 68 de 86, 0,79),
  `:63-67` ("Es el mismo lugar... puede ser esta propiedad del terreno encendida a la hora de la pluma"); `STATUS.md:113`
  y `:173-174` (el anillo "marca la cordillera alta, no la pluma"). SCRIPT:SALIDA `se_dia.py` sobre
  `D:\goes_notas\s26\s26a\tabla_2026.csv`: `12a24 todas SE 32 de 32 1.0`, `00a12 todas SE 18 de 20 0.9`; disparos
  diurnos en 6 días de 2026 (21-09, 25-10, 28-10, 08-11, 11-11, 12-11). Cruce de `s31d_resultado.json` (por día) con
  `F25_a_4.75` del npz: días de 2025 con disparo de día 7, de ellos 3 al SE (14, 16 y 17-11) y 4 fuera (27-10, 02-11,
  13-11, 18-11). Fisher por días 6/6 contra 3/7: p 0,049; por cuadros 32/32 contra 21/52: p 2e-9.
- QUÉ PASA: M2 (cada píxel de sus propios residuos) explica la cuota SE de toda la temporada, pero esa cuota la ponen
  las noches. S31d no estratificó M2 por mitad del día. De día, en 2025, el anillo fue al SE en 3 de 7 días; en 2026 en
  6 de 6, y 20 de los 23 P del anillo son de día (S31c).
- QUÉ CAMBIA: "lo que el anillo marca en 2026 al SE lejano es el lugar que el terreno favorece" vale de noche; de día no
  está mostrado y lo observado va en contra (con pocos días). La coincidencia diurna de rumbo con VOLCAT no queda
  explicada por la cordillera.
- CÓMO REPRODUCIRLO: `python -I -B ...\scratchpad\se_dia.py`; la lista por día sale de unir `M3_700.dias` de
  `s31d_resultado.json` con `disparos_s30a.npz['F25_a_4.75']` (138 disparos, cuadra con el total).
- CONFIANZA: SOSPECHA (el reparto diurno del 18-11-2025 lo deduje del total 21; con 13 días el p por días es marginal).
- GRAVEDAD: 4.

### 404. S31e atribuye a la cordillera la pérdida de alcance que su propia corrección le impone a una pluma real

- PREGUNTA: Q4 (diseño que no puede separar).
- ARCHIVO:LÍNEA: `s31e_anillo_pixel/INFORME.md:92` (poder sintético, firma 0,97 K: rayo SE 0,40 congelado contra 0,15 T1),
  `:53` ("buena parte de lo que el congelado alcanzaba en 2026 venía de la cordillera encendida"), `:140` (no adoptar T1).
- QUÉ PASA: T1 baja el alcance en los P de 23 a 11 (−52 %) y baja la detección de una pluma sintética al SE de 0,40 a 0,15
  (−62 %). Una pluma verdadera al SE perdería lo mismo o más. La caída observada no distingue "era cordillera" de "T1
  castiga el SE, que es donde va la pluma". S31e:132 lo dice bien ("tampoco que lo que el congelado alcanzaba fuera sólo
  terreno"), pero la lectura de :53 y la memoria `project_s31_anillo_terreno.md` lo dan como hecho.
- QUÉ CAMBIA: la frase que sostiene, junto con S31d, "el anillo marca terreno y no pluma" queda sin evidencia propia.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO (cifras del propio informe).
- GRAVEDAD: 4.

### 405. El espejo S31j fijó su falsa alarma sin la compuerta que le da a VOLCAT la suya

- PREGUNTA: Q4 y Q1.
- ARCHIVO:LÍNEA: `s31j_espejo_via_pluma/INFORME.md:99-100` (c se fija con 2025 "sin compuerta de calor"), `:109-111` y
  `:124` (con compuerta, 2025 publica 0 de 5.500 cuadros), `:149-158` (curva de c: a −2,5, 69 P y FA_N 0,27),
  `:161-163` (tardes despejadas: 78 % de P, 30 % de N, 19 % de 2025 sin compuerta), `:173-175` (z satura cerca de −3,3),
  `:189-190` (N no es falsa alarma segura), `:196-198` ("no insistir con nacimientos por BTD a 2 km").
- QUÉ PASA: la vía pluma de VOLCAT es barata porque se abre sólo con calor en el cráter. El espejo midió su presupuesto
  como si la compuerta estuviera siempre abierta sobre un volcán frío, una situación que no existe en los datos (2025
  tuvo 0 noches con calor). Con la compuerta, la falsa alarma de 2025 es 0 a cualquier c. El umbral elegido (−3,25)
  cae además en la saturación de z, y el siguiente (−3,00) se pasaba por 0,006. El "costo de una de cada cinco tardes
  tranquilas" es el de un volcán caliente sin pluma, que no se midió.
- QUÉ CAMBIA: el NO REPRODUCE es correcto por su regla, pero el cierre "no insistir con nacimientos por BTD a 2 km" pasa
  a DÉBIL: el resultado a −2,5 (78 % de P en tardes despejadas, con N que según Nicolás también tienen pluma) no se
  evaluó contra un presupuesto con compuerta.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO en el diseño; SOSPECHA en que un presupuesto con compuerta habría dado otro rótulo.
- GRAVEDAD: 4.

### 406. El espejo de S32b y S32c no puede ver una pluma diaria, y su lectura nocturna no se midió

- PREGUNTA: Q4 y cierre.
- ARCHIVO:LÍNEA: `s32b_otros_volcanes/scripts/s32b_medir.py:76-92` (mediana y MAD de 30 días del mismo periodo por
  hora UTC); `s32c_chillan_congelado/INFORME.md:104-105` ("La línea base absorbe la pluma diaria"), `:108` (sin máscara
  de nubes), `:48-49` ("Lo que el espejo enciende de noche es la cordillera alta y fría, que S31d ya mostró"),
  `:112-113` (cerrar nacimiento por IR de 2 km). SCRIPT:SALIDA `grep -rn "cordillera\|acimut\|rumbo\|dist"
  s32c_medir.py`: sólo `M.geometria` y llamadas a `M.espejo`; no hay análisis de dónde dispara de noche.
- QUÉ PASA: con pluma casi todos los días a la misma hora (Nicolás) la mediana de 30 días la incorpora: el diseño no puede
  ganar contra la pluma que se busca. La atribución de la noche a la cordillera no tiene medida en S32c (es otro detector
  que el de S31d, sin máscara de nubes).
- QUÉ CAMBIA: el cierre "nacimiento por IR de 2 km también en Chillán" y la memoria `project_s32b_s32c_otros_volcanes.md`
  ("no reproponer espejos de BTD 2 km") descansan en una prueba que no podía ganar en Chillán. La propia memoria anota el
  defecto ("medir contra un año tranquilo").
- CÓMO REPRODUCIRLO: leer las líneas; el `grep` citado.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 4.

### 407. STATUS convierte pruebas NO DECIDIBLE y SIN PODER en un negativo CONFIRMADO

- PREGUNTA: cierre (Q4).
- ARCHIVO:LÍNEA: `STATUS.md:175-176` ("CONFIRMADO (desarrollo): ni el IR de 2 km (S31c, S31e, S31h) ni la luz reflejada
  (S31f) separan la pluma junto al cráter"); `STATUS.md:113` (título: "ni el infrarrojo de 2 km ni la luz reflejada ven
  el tramo de 0 a 15 km"); contra `s31e_anillo_pixel/INFORME.md:132` ("NO DECIDIBLE, no un 'no'"),
  `s31h_corona_cercana/INFORME.md:155-156` (igual), `s31f_luz_reflejada/INFORME.md:10-16,130-132` (SIN PODER, "en esta temporada no
  puede decir si está").
- QUÉ PASA: de las cuatro pruebas citadas, una da un rótulo positivo de rumbo (S31c SÓLO LEJOS), dos NO DECIDIBLE y una
  SIN PODER. La coordinadora las junta como negativo confirmado.
- QUÉ CAMBIA: la vía "C02 de 0,5 km con fondo del mismo día" (S31f:152-154, nunca probada) queda apagada por un rótulo
  que no le corresponde.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 4.

### 408. "Más nieve, no ceniza" en la huella de VOLCAT (S31f) supone que los días sin VOLCAT no tienen pluma

- PREGUNTA: Q3 y Q1.
- ARCHIVO:LÍNEA: `s31f_luz_reflejada/INFORME.md:18-20` y `:89-91` (los días sin VOLCAT despejados hacen lo mismo, luego es
  superficie), `:101` (el cambio está en la huella, no en la zona), `:104-108` (más nieve justo donde VOLCAT dibuja "es
  raro"), `:145` (no comprobado con NDSI); `s29a_compuerta_regional/INFORME.md:30` (Chillán con casi la misma nieve los
  dos años, +0,02, en el círculo de 4 km).
- QUÉ PASA: la lectura descarta la pluma porque los días sin VOLCAT despejados muestran el mismo cambio, pero el
  observatorio dice que esos días también tienen pluma. El cambio cae en el flanco por donde va la pluma y no en el resto
  de la zona, y el óptico fino no ve más nieve en la zona de Chillán.
- QUÉ CAMBIA: "rojo más claro y 1,6 µm más oscuro es nieve" es una de dos lecturas; la otra (algo sobre el flanco a sotavento
  todos los días) no se separó. Con ese cierre (STATUS:191) se apaga la única banda de 0,5 km del período.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: SOSPECHA (no puedo decir qué firma tiene la pluma de Chillán en C02 y C05; sí que la lectura de nieve depende
  de un control contaminado).
- GRAVEDAD: 4.

### 409. Nunca se usó un fondo del mismo 2026 antes de la erupción, aunque el defecto señalado es el fondo de un año

- PREGUNTA: Q2 (años de fondo).
- ARCHIVO:LÍNEA: `STATUS.md:155-158` (lección: "Un fondo de un solo año traslada a la prueba lo que ese año tuvo de raro");
  `s29b_zona_2024/INFORME.md:183-185`; `s31h_corona_cercana/INFORME.md:168-170`; `s31i_antuco_dia/INFORME.md:93-96`;
  memoria `project_placebo_con_pluma_0511.md` (observación del OVDAS, N. Mendoza, 24-11-2026: la erupción comenzó en
  julio de 2026; hubo días sin pluma a comienzos de año). SCRIPT:SALIDA `grep -rlE "2026-0[1-3]-|datetime\(2026, ?[123]," --include=*.py` en
  `docs/own_volcat`: en mi período sólo `s31j_medir.py:469-470` y `s32b_medir.py:204`, `s32c_medir.py:57`, que usan
  2026-01-01 como corte o como origen de tiempo, no como datos.
- QUÉ PASA: todas las bases son oct-nov 2025 (con 2024 fuera de muestra, otro satélite). Ninguna prueba usó GOES-19 de
  ene a jun de 2026, que comparte año (nieve acumulada, calibración, máscara) y según Nicolás no tiene pluma.
- QUÉ CAMBIA: la explicación por nieve (S31i, S31f) y el traslado de sesgo de T1 (S31e) no se pusieron a prueba con un
  fondo que los resuelve en parte. Vía abierta, nunca cerrada.
- CÓMO REPRODUCIRLO: el `grep` citado.
- CONFIANZA: CONFIRMADO (para mi período; no revisé h24_verano, fuera de él).
- GRAVEDAD: 4.

### 410. La vía que recomiendan S31j y S32a choca con una decisión vigente de Nicolás

- PREGUNTA: Q5.
- ARCHIVO:LÍNEA: `s31j_espejo_via_pluma/INFORME.md:196-198` ("el nacimiento debería venir de una medida independiente
  (cámaras del OVDAS o el REAV)"); `s32a_confirmacion/INFORME.md:109-110` (igual); memoria
  `project_deteccion_solo_satelital.md` (Nicolás 24-11: el detector es sólo GOES; cámaras y satélites finos sólo para
  comprobar).
- QUÉ PASA: el único camino que el período deja abierto para un detector propio usa las cámaras para detectar, lo que la
  decisión del 24-11 excluye. Ningún informe lo dice.
- QUÉ CAMBIA: el "próximo mes de trabajo" queda sin vía de detección compatible con las reglas, salvo que Nicolás
  reconsidere o que se acepte un detector híbrido con su sí explícito.
- CÓMO REPRODUCIRLO: leer las líneas y la memoria.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 4.

### 411. Bandas y vistas nunca usadas en el período

- PREGUNTA: Q2.
- ARCHIVO:LÍNEA / SCRIPT:SALIDA: barrido `grep -rl` de C01 a C16 en los `.py` de las 16 carpetas con scripts: C01, C04,
  C06, C09 a C13, C16, "GOES-18", "meso", "ACHA": ningún archivo; C08 sólo en `s31g_catalogo.py` (es Landsat 8, no ABI);
  C07 sólo en `s31j_bajar_calor.py` (compuerta de calor); C02 y C05 en S31f; C03 y C05 en S31i; el resto, C14 y C15.
  `s31f_luz_reflejada/INFORME.md:152-154` (fondo del mismo día, "aquí no se probó").
- QUÉ PASA: toda prueba de pluma del período usa una sola cantidad infrarroja (BTD 11,2 menos 12,3 µm). No se usó 7,3,
  8,4, 10,3 ni 13,3 µm, ni juntas ni por separado; ni una segunda vista (GOES-18) que mida paralaje y altura; ni el visible
  de 0,5 km contra el mismo día. S31j:57-60 apunta a que VOLCAT decide con pruebas de contraste de color ("RGB1/RGB2").
- QUÉ CAMBIA: "el IR de 2 km no ve" en este período quiere decir "la BTD 11 menos 12 de 2 km no ve".
- CÓMO REPRODUCIRLO: el barrido citado (lo repitió la síntesis en `0bd8ab1`).
- CONFIANZA: CONFIRMADO (en los scripts propios de cada carpeta; las funciones importadas de S22 y S23 no las barrí).
- GRAVEDAD: 3.

### 412. Los controles a más de 45 km se suponen sin pluma y nadie lo midió

- PREGUNTA: Q1.
- ARCHIVO:LÍNEA: `s22a_detector_sectores/scripts/s22a_medir.py:37,94` (`R_CTRL` 45 km, en todo acimut);
  `s28a_vecinas/criterio_2026-11-25.md:66-67` ("el método ya supone... que lo que está a más de 45 km del cráter no ve su
  pluma"); `s30b_huella_volcat/INFORME.md:112-113` y `s31c_dos_coronas/INFORME.md:42-43` (ceniza desprendida a 23 a 39 km
  el 08-11); `s31c_dos_coronas/INFORME.md:1` (el anillo marca a 22 a 33 km).
- QUÉ PASA: M1 resta la mediana de controles de la misma cota y BT11 a más de 45 km. Con viento al SE y pluma diluida más
  allá de 40 km, los controles a sotavento tendrían la misma señal y la restarían. F4 de S28b (406) sólo midió el corrimiento
  por paralaje de esa frontera.
- QUÉ CAMBIA: una parte de la falta de señal lejana podría ser autocancelación. No cambia ningún rótulo por sí sola.
- CÓMO REPRODUCIRLO: leer las líneas.
- CONFIANZA: SOSPECHA.
- GRAVEDAD: 3.

### 413. "SÓLO LEJOS" y el cierre de posición dentro de 15 km se miden contra una huella truncada por definición

- PREGUNTA: Q3 y cierre.
- ARCHIVO:LÍNEA: `s30b_huella_volcat/INFORME.md:20` (P = objeto anclado a 10 km o menos); `s31c_dos_coronas/INFORME.md:42-47,77-88`
  (con toda la ceniza el oráculo pierde el poder lejos); `s31e_anillo_pixel/INFORME.md:109-116` (la cola esquiva el
  vértice también sin pluma; el 0,38 de S31c "era optimista"); `STATUS.md:188` (cierre que sigue citando "6 de 23 contra
  38 %"); `s31h_corona_cercana/INFORME.md:163-167`.
- QUÉ PASA: el tramo "donde VOLCAT dibuja" es el que la definición de P deja (mediana 9,7 km); lo desprendido quedó fuera.
  El nulo G de S31c esperaba demasiado del vértice de la tajada. El cierre de posición se apoya en el oráculo VOLCAT, cuya
  huella dilatada cubre media tajada.
- QUÉ CAMBIA: el cierre vale para "posición contra la huella de VOLCAT con píxel de 2 km" (EN PARTE); no cubre una verdad
  de posición fina (Sentinel-2, Landsat, cámaras) ni la ceniza lejana.
- CÓMO REPRODUCIRLO: leer las líneas.
- CONFIANZA: CONFIRMADO (los textos); el efecto sobre el rótulo de S31c no se recalculó.
- GRAVEDAD: 3.

### 414. "2025 tranquilo" se sostiene con la palabra de Nicolás y el VRP, y Chillán es la única cumbre que va al revés

- PREGUNTA: Q1 y Q5.
- ARCHIVO:LÍNEA: `s31i_antuco_dia/resultados/s31i_posthoc.json` (Chillán: `tasa_dia` 2024 0,00654, 2025 0,02552;
  `fs_media` 0,947 y 0,914; `S_dia_mediana` −0,275 y −0,278); `s29b_zona_2024/INFORME.md:59-65` (las vecinas suben en 2024
  y Chillán baja), `:189` (falta que el OVDAS confirme 2024); `s31j_espejo_via_pluma/INFORME.md:109` (VRP nocturno: 0 de 52
  noches con calor en 2025); `s23_fondo_2025/criterio_2026-11-24.md:39` ("el año fue tranquilo (Nicolás)").
- QUÉ PASA: con la misma nieve y la misma mediana diaria, la zona de Chillán dispara de día cuatro veces más en 2025 que en
  2024, al revés que Antuco y Longaví. La serie diaria de 2025 se hunde a fines de noviembre (valores de −0,59 a −0,75 K en
  el JSON). Si 2025 tuvo algo de desgasificación diurna, la base y el umbral quedan laxos y le restan sensibilidad a todo.
- QUÉ CAMBIA: el fondo que decide todas las pruebas no tiene verificación independiente de cámara ni de REAV en el repo.
- CÓMO REPRODUCIRLO: leer el JSON citado (bloque `chillan`).
- CONFIANZA: SOSPECHA (también puede ser diferencia GOES-16 contra GOES-19).
- GRAVEDAD: 3.

### 415. Las noches de 2026 de S31h se descartan como pluma porque 2024 hace lo mismo, con 2024 supuesto sin pluma

- PREGUNTA: Q1.
- ARCHIVO:LÍNEA: `s31h_corona_cercana/INFORME.md:122-127` ("estos disparos nocturnos de 2026 no se pueden leer como
  pluma"), `:116-120` (2024 en verde por REAV); `s29b_zona_2024/INFORME.md:189,193-195`.
- QUÉ PASA: el argumento pasa de "puede ser pluma o terreno, no se separa" (`:52-55`) a "no se pueden leer como pluma"
  con un año de comparación no verificado por cámaras y con VOLCAT que nunca dibuja de noche.
- QUÉ CAMBIA: la pluma nocturna queda sin examen; ninguna prueba del período tuvo verdad nocturna.
- CÓMO REPRODUCIRLO: leer las líneas.
- CONFIANZA: CONFIRMADO (la inferencia); SOSPECHA (que haya pluma de noche en la señal).
- GRAVEDAD: 3.

### 416. La única verdad fina independiente del período no se cruzó con GOES

- PREGUNTA: Q2.
- ARCHIVO:LÍNEA: `s31g_landsat_26nov/INFORME.md:47-59` (bocanada de 1,7 por 1,0 km, 546 m sobre el terreno, 14:43 UTC del
  25-11), `:92-93` ("no se cruzó con el detector GOES"); `s32c_chillan_congelado/INFORME.md:62-63` (píxel de 2,09 por
  2,85 km).
- QUÉ PASA: la escena mide directamente que la nube de ese momento es más chica que un píxel y baja; es el dato físico que
  respalda "pluma bajo la resolución", pero es una sola escena y el 25-11 es día gastado de la confirmación.
- QUÉ CAMBIA: nada de rótulo; deja en una escena la única medida física de tamaño de la pluma del período.
- CÓMO REPRODUCIRLO: leer las líneas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 2.

### 417. Premisas físicas opuestas sobre nieve y BTD, ninguna medida

- PREGUNTA: Q1.
- ARCHIVO:LÍNEA: `s29a_compuerta_regional/parte1_expectativas_2026-11-25.md:16-18` (menos nieve, roca al sol, abre BTD
  negativa); `s31i_antuco_dia/INFORME.md:19-22,85-87` (más nieve, menos contraste, BTD más baja; "lectura, sin medir el
  balance").
- QUÉ PASA: la misma pregunta se escribió con el signo contrario en dos sesiones seguidas; la segunda ajusta su física a lo
  observado después de medir.
- QUÉ CAMBIA: la explicación por nieve de S31i (que retira a Antuco y Longaví como placebo diurno) es post hoc con 5 puntos.
- CONFIANZA: CONFIRMADO (los textos).
- GRAVEDAD: 2.

### 418. La compuerta regional de S29a se midió con una regla que no podía pasar

- PREGUNTA: Q4.
- ARCHIVO:LÍNEA: `s29a_compuerta_regional/INFORME.md:74-75` ("La medida que elegí es floja por construcción"), `:77-84`
  (post hoc: anula 61 % de las falsas alarmas diurnas de 2025 contra 17 % de aciertos, d25 +0,43, IC 0,08 a 0,65);
  `STATUS.md:843` ("no reintentar igual").
- QUÉ CAMBIA: el cierre "no reintentar igual" es correcto en su letra; la idea no quedó probada en contra. S29b y S31i
  después quitan a las vecinas como placebo diurno, lo que la debilita por otro lado.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 2.

### 419. Hash de enmienda mal citado en S32c y STATUS

- PREGUNTA: documentación.
- ARCHIVO:LÍNEA: `s32c_chillan_congelado/INFORME.md:8` y `STATUS.md:26` citan la enmienda 1 como `a4b079f`; SCRIPT:SALIDA
  `git show --stat a4b079f` = `scripts/s32c_medir.py` (171 líneas); la enmienda es `c0bdd97`
  (`enmienda_1_antes_de_medir_2026-11-30.md`, 31 líneas). Las dos van antes del resultado (`79ac37e`).
- QUÉ CAMBIA: nada del pre-registro (el orden se sostiene); quien verifique con el hash citado abre otro archivo.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 2.

### 420. Memorias que dan por hecho lecturas post hoc

- PREGUNTA: documentación.
- ARCHIVO:LÍNEA: memoria `project_s31_anillo_terreno.md` ("más nieve que en 2025, no ceniza"; "venía en buena parte de la
  cordillera") contra `s31f_luz_reflejada/INFORME.md:145` ("lectura post hoc... no la comprobé con NDSI") y 404.
- CONFIANZA: CONFIRMADO. GRAVEDAD: 2.

### 421. Dos definiciones de cuadro P conviven

- PREGUNTA: Q3 (documentación).
- ARCHIVO:LÍNEA: `s30b_huella_volcat/INFORME.md` tabla por día (10-11: 12 P, 14-11: 33) contra
  `s32c_chillan_congelado/INFORME.md:29-38` (10-11: 14, 14-11: 37).
- QUÉ PASA: S22 a S31 usan las clases del CSV de la zona del cráter; S32b y S32c, objeto que toca el disco de 10 km en
  `Chile_Central_2_km`. Las cifras de "cuadros de VOLCAT" no se comparan directo entre bloques.
- CONFIANZA: CONFIRMADO. GRAVEDAD: 1.

## 2. Censo de pruebas (resumen; detalle en `censo.csv`)

| Prueba | Meta | Verdad | Veredicto | Clase Q4 |
|---|---|---|---|---|
| S28a noche / día | FA 2026 | ninguna | NO CONCLUYENTE / MIXTO | pocos días / no aplica |
| S28b | meta-auditoría | VOLCAT P | ningún rótulo cae; p25 sin tamaño | dependencia entre cuadros |
| S29a parte 1 | explicar FA | óptico fino | ninguna de las tres | pasada de mañana |
| S29a parte 2 | pluma | VOLCAT P | NO CONCLUYENTE | diseño que no puede ganar |
| S29b (b), (c), (d) | FA fuera de muestra | ninguna | AGUANTA; día MÁS ESTRICTO; "subida es de 2026" debilitada | no aplica |
| S30a | horas P contra 2025 | VOLCAT P | alfa 0,001; CONFIRMA falso ≤ 0,62 % | no aplica |
| S31b | horas P | VOLCAT P | gatillo v2 adoptado | no aplica |
| S30b anillo / zona y unión | pluma vía VOLCAT | huella VOLCAT | MISMO RUMBO, NO SEPARABLE / NO DECIDIBLE | verdad sin rumbo propio / diseño |
| S31a | pluma vía VOLCAT | huella VOLCAT | SIN PODER | pocos días |
| S31c | pluma vía VOLCAT | huella VOLCAT | SÓLO LEJOS | otra (nulo G optimista, huella truncada) |
| S31d | explicar FA | ninguna | RUIDO FIJO POR PÍXEL; viento SIN PODER | pocos días |
| S31e | pluma vía VOLCAT | huella VOLCAT | REDUCE EL SESGO, TRAMO NO DECIDIBLE | pocos días |
| S31f | pluma vía VOLCAT | huella VOLCAT | SIN PODER | nubes |
| S31g L8 / S2 | verdad fina | Landsat / Sentinel-2 | PENDIENTE / BOCANADA | dato no publicado |
| S31h | pluma vía VOLCAT | huella VOLCAT | NO DECIDIBLE; FA 2024 NO AGUANTA | pocos días; bajo la resolución |
| S31i | explicar FA | ninguna | NO SE SOSTIENE las tres | no aplica |
| S31j | reproducir VOLCAT | VOLCAT P | NO REPRODUCE | diseño (presupuesto sin compuerta) |
| S32a anillo / zona / unión | horas P | VOLCAT P | NO CONFIRMA (p 0,055 / 0,015 / 0,010) | pocos días / diseño (401) |
| S32b Sabancaya / Popocatépetl | reproducir VOLCAT | VOLCAT P | NO REPRODUCE / PARCIAL | línea base con pluma / un día |
| S32b VOLCAT contra oficial | describir VOLCAT | IGP, VAAC | VOLCAT no sigue la ceniza oficial | pocos días |
| S32c | reproducir VOLCAT | VOLCAT P | NO REPRODUCE | diseño (línea base de 30 días) |

Unidad estadística: el día en todas salvo S28a-posthoc y S30b (cuadro con nulo por día). Canal: BTD 11,2 menos 12,3 µm
de 2 km en 26 de 30 filas. Fondo: oct-nov 2025 en todas las de detector, salvo S32b y S32c (30 días del mismo periodo).

## 3. Censo de cierres

| Cierre (dónde) | Clase | Por qué |
|---|---|---|
| "Las tres reglas quedan cerradas" (S32a:75-77; enmienda §7) | SE SOSTIENE como procedimiento | regla escrita antes; la lectura física es DÉBIL (401) |
| "No armar una cuarta regla con estos días" (S32a:107-108) | SE SOSTIENE | días ya vistos |
| "La firma 11 menos 12 junto al cráter no separa la pluma de VOLCAT del resto del día" (S32a:65-66) | DÉBIL | pluma continua según Nicolás; con sólo 2025 la zona y la unión pasan (401) |
| "No insistir con nacimientos por BTD a 2 km" (S31j:196-198; STATUS:110) | DÉBIL | presupuesto sin compuerta, z saturada, N con pluma (405) |
| "Cerrar la línea nacimiento por IR de 2 km" (S32b:133; S32c:112-113; STATUS:39, 59) y "no reproponer espejos de BTD 2 km" (memoria S32b/S32c) | DÉBIL | línea base de 30 días con la pluma, sin máscara de nubes, verdad VOLCAT (402, 406) |
| "Lo que el espejo enciende de noche es la cordillera" (S32c:48-49) | SIN EVIDENCIA | S32c no mide posición (406) |
| "Pruebas de rumbo del anillo contra VOLCAT: no repetir" (STATUS:187) | EN PARTE | vale contra VOLCAT; con verdad de cámaras sigue abierta (S31a lo propone) |
| "Posición dentro de 15 km con IR de 2 km: no repetir" (STATUS:188; S31h:165-167; STATUS:161-163) | EN PARTE | vale contra la huella dilatada de VOLCAT; cita el 38 % que S31e llama optimista (413) |
| "El anillo marca la cordillera alta, no la pluma" (STATUS:113, 173-174; memoria S31) | DÉBIL | sesgo nocturno, de día va al revés (403); T1 no separa (404) |
| "Ni el IR de 2 km ni la luz reflejada separan la pluma junto al cráter: CONFIRMADO" (STATUS:175-176) | DÉBIL | NO DECIDIBLE y SIN PODER convertidos en negativo (407) |
| "Luz reflejada con fondo por píxel junto al cráter: no repetir" (STATUS:191) | EN PARTE | vale para fondo de 2025; el fondo del mismo día no se probó (S31f:152-154) |
| "Más nieve que en 2025, no ceniza" en la huella (S31f §5, memoria) | DÉBIL | control N con pluma (408) |
| "No adoptar T1" (S31e:140) y "no adoptar la corona" (S31h:163-164) | SE SOSTIENE | pierden alcance y no aguantan 2024 (con 2024 supuesto tranquilo) |
| "Antuco de día: no es nube, no son los controles, no es regional" (STATUS:192) | SE SOSTIENE | por su regla, con la limitación de la pasada óptica |
| "Antuco y Longaví no sirven como placebo diurno" (S31i:100-101) | EN PARTE | post hoc con 5 puntos (417) |
| "Menos nieve como causa está descartado" (STATUS:842) | SE SOSTIENE | 45 de 50 pares (S29a) |
| "Compuerta regional: no reintentar igual" (STATUS:843) | EN PARTE | medida floja por construcción (418) |
| "Zona y unión aguantan en 2024" (STATUS:844) | EN PARTE | depende de 2024 sin pluma, sin confirmación del OVDAS (S29b:189) |
| "La coincidencia por cuadro P con la huella ya está medida" (STATUS:845) | SE SOSTIENE | como medida contra VOLCAT |
| "De día no hay exceso atribuible sólo a la pluma" (S28a:60) | DÉBIL | S28b 206 (semilla, 10-11), S29b (2025 año bajo de las vecinas), S31i |
| "Estos disparos nocturnos de 2026 no se pueden leer como pluma" (S31h:124-125) | DÉBIL | 2024 supuesto tranquilo; sin verdad nocturna (415) |
| "Gatillo v2: no se vuelve a tocar antes de medir" (STATUS:193) | SE SOSTIENE | cumplido; la medida ya se hizo |
| Heredado: "nacimientos de VOLCAT como validación: cerrado" (STATUS:848) | SE SOSTIENE | S31j y S32 los usan sólo como informativo |
| Heredado: S27a "PLUMA NO, no repetir" (STATUS:847) | EN PARTE | fuera de mi período; S28b 203 lo recalculó |

Pendientes de S28b que mi período cerró o arrastra: 201, 961 y 962 (p25 sin tamaño) cerrados por S30a; 301, 302, 306,
307 y 303 (ejecución) cerrados por el envoltorio y verificados en S32a:84-96; 981 resuelto con el pN informativo; 206
(MIXTO de S28a cuelga del 10-11) sin recalcular en el período; el SIN DATO "si los disparos en cuadros N de 2026 son
pluma real (faltan cámaras del OVDAS)" (s28b INFORME:182) sigue igual al cierre de S32c y es el que decide 401, 405 y 408.

## 4. VERIFICADO LIMPIO

- **Conteo del nulo de S32a**: 262.079 = 65·64·63 − 1 y 185.135 = 58·57·56 − 1, como en `s30a_confirmacion.json`
  (vara: aritmética contra el JSON). El código del nulo (`s30a_nulo.py`) cuenta lo que dice la enmienda v1.
- **Fondo congelado**: con `disparos_s30a.npz['F25_a_4.75']` el total de disparos del anillo en 2025 es 138, igual a
  S31d y S30b (vara: suma del arreglo contra el informe).
- **Tajadas 2025 del anillo**: `tajadas_2025` de `s31d_resultado.json` = 9, 10, 1, 0, 41, 13, 35, 16, 6, 1, 4, 2, la
  columna "Congelado" de `s31e_anillo_pixel/INFORME.md` (vara: JSON contra informe).
- **2026 del anillo al SE**: 50 de 52 disparos en 120° a 210° desde `tabla_2026.csv`, como S30b:27 (vara: recálculo propio).
- **Cuota SE y M2 de S31d**: 0,645 y 0,634 en el JSON, como el informe.
- **Pre-registro por orden de commits** (no por empuje): en las 15 carpetas con criterio, el primer commit de
  `resultados/` es posterior al criterio o, si cae en el mismo commit o antes, contiene sólo entradas que no son el
  detector (S29b `geometria_atributos.json`, S31a inventario de VOLCAT y poder, S31g catálogo, S32b tabla VAAC, S32c
  lectura de VOLCAT después de la enmienda) (vara: `git log --reverse` y `git show --stat` por carpeta).
- **Fuera de muestra con otro satélite**: S29b comprobó grilla y corrimiento GOES-16 contra GOES-19 (correlación 0,997,
  0,05 a 0,10 píxel); no lo recalculé, leí la tabla G1 a G4 y no encontré contradicción con S29b:26-30.
- **Regla de VIIRS**: ningún script del período la usa (S29a parte 1:64; S31g:9); el barrido de canales no encuentra
  otro satélite polar fuera de Landsat y Sentinel-2 usados como comprobación.
- **Catálogo RNVV**: S32b usa volcanes de otros países sólo para aprender la regla, no para el dashboard; no viola la
  decisión del 18-11, cuyo alcance es el catálogo operativo (memoria `project_catalogo_solo_rnvv.md`).

## 5. SIN DATO

- **El p de S32a con los días observados, recalculado por mí**: los F por cuadro de los días 25 a 27-11 no quedaron
  guardados; recalcularlos es correr el detector sobre días nuevos, que la tarea prohíbe.
- **Si la zona y la unión encendidas todo el día en 2026 son pluma o superficie**: necesita las cámaras del OVDAS o una
  verdad fina en esas tardes; no hay ninguna en el repo para el período.
- **M2 de S31d estratificado por día y noche**: necesita correr su simulación con los residuos de 2025; no la corrí
  (sólo crucé conteos guardados).
- **Presupuesto del espejo S31j con compuerta**: no hay volcán caliente sin pluma en los datos para medirlo.
- **Si 2025 tuvo desgasificación diurna en Chillán**: no hay registro de cámara ni REAV de 2025 en el repo.
- **Empujes**: no comparé con el reflog del remoto; el orden de commits sí.
- **Esfuerzo efectivo** con que corrió esta sesión: no lo leí en ninguna parte.
