# S33, frente C3 (S20b a S27b): censo y hallazgos Q1 a Q5

- **Hora del servidor**: inicio 01-12-2026 20:01:04 UTC; cierre de la redacción 20:10:55 UTC más el tiempo de escribir
  este archivo (`date -u`).
- **Commit medido**: `c69ee52` (rama `claude/s33-auditoria-1d44bf`). Durante la auditoría la rama avanzó a `0bd8ab1`
  (commits de S33b y de la síntesis); `git diff --stat c69ee52 0bd8ab1` sobre las 19 carpetas del período y
  `STATUS.md` sale vacío, así que lo auditado es idéntico en los dos.
- **Modelo y esfuerzo**: Opus 5.5; esfuerzo el de la sesión que lanzó el frente (no lo leí, SIN VERIFICAR).
- **Qué NO miré**: las figuras PNG y los videos; los criterios completos (los leí por partes donde el hallazgo lo
  pedía: S20b, S22a, S25a, S27a completos en lo citado; los demás por grep); los scripts en detalle salvo las líneas
  citadas; ECOSTRESS más allá del informe; ninguna carpeta fuera del período salvo para seguir una referencia
  (S28b, h24_medir.py, h29_comun.py y títulos de bloques de `STATUS.md`); los PNG de VOLCAT; no corrí ningún detector
  sobre cuadros nuevos. Lo que recomputé lo hice con dos scripts de lectura en el scratchpad
  (`contraste_noche.py`, `corrimiento.py`), sobre cubos y tablas que ya estaban en D:, sin escribir en D:.
- Censo fila a fila: `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s33-auditoria-1d44bf\docs\own_volcat\s33_auditoria\c3\censo.csv`
  (29 filas, escrito con el módulo csv).

## En una pantalla

1. El período no muestra que "el IR de 2 km no ve la pluma": S20b vio la pluma en el píxel correcto (−0,84 a −0,97 K
   en 11 − 12 µm) y S21a1 la confirmó a 100 m con regla previa. Lo que falla es encontrarla sin saber dónde mirar, y
   desde S23 ningún detector se volvió a medir contra esa verdad independiente: sólo contra VOLCAT.
2. El exceso nocturno de la zona del cráter se explica entero con un corrimiento fijo de 0,2 K: quitándolo, el 30,7 %
   de cuadros nocturnos bajo el umbral baja a 3,9 %. Es justo el corrimiento que S27a midió (−0,24 K) y descartó como
   depósito con una prueba (D3) que no puede ver un corrimiento bajo el umbral. El cierre "no repetir depósito ni
   nieve" es débil.
3. De noche el contraste térmico entre la cumbre y una pluma a 4,5 km es de 2,4 a 3,2 K (11 a 14 K de tarde): una capa
   de ceniza como la del 25-10 daría −0,27 K, bajo el umbral nocturno. La lectura "los disparos nocturnos son la pluma
   diaria" y el poder por inyección aditiva constante no tienen soporte físico de noche.
4. Todos los detectores y los tres fondos (2024, 2025, 2026) usan sólo C14 y C15; 8,4, 7,3, 10,3 y 13,3 µm nunca
   entraron a un detector con fondo limpio, y la humedad (foehn) que se culpa del sesgo SE nunca se midió.
5. "Oct-nov 2025 tranquilo" descansa sólo en el dicho de Nicolás (2024 sí tiene REAV): ese supuesto fija base, umbral y
   falsa alarma de S23 a S27, y se usa para rotular falsas alarmas ("esas noches no son pluma, 2025 fue tranquilo").

## Hallazgos (ordenados por gravedad)

### 301. "Depósito NO" no puede ver un corrimiento bajo el umbral, y un corrimiento de 0,2 K explica todo el exceso nocturno
- PREGUNTA: Q1 y cierre.
- ARCHIVO:LÍNEA: `docs/own_volcat/s27a_noche_causa/criterio_2026-11-25.md:116-117` (D3 pide mediana de la fracción de
  cuadros con disparo ≥ 0,5), `:135-136` (la expectativa se escribió conociendo el 21 % ya publicado); `:16-18` (el propio criterio predice que el depósito "crece después de días con pluma hacia ese lado");
  `s27a_noche_causa/INFORME.md:36-40` y `:72-75`; `resultados/s27a_resultado.json` clave `D`; `STATUS.md:1367`,
  `:1430` ("CONFIRMADO: ... no es un depósito"), `:1439` ("no repetir depósito ni nieve"); `s25a_crater/criterio_2026-11-25.md:25-28`
  (S25a contaba con un depósito y lo cubría con pN). SCRIPT:SALIDA `corrimiento.py` sobre
  `D:\goes_notas\s25\s25a\tabla_2026.csv`, cuadros evaluados no P de 03 a 09 UTC (n = 961).
- QUÉ PASA: D3 supone que un depósito dispararía toda la noche, pero un piso fijo bajo el umbral sólo corre la cola del
  percentil 5. Medido: de noche S ≤ U en 30,7 % de los cuadros (F de dos cuadros 20,3 %); restando 0,10, 0,20, 0,24 y
  0,30 K a S queda en 12,4 %, 3,9 %, 3,0 % y 1,5 %. El corrimiento que S27a midió en los píxeles dominantes fue
  −0,24 K de noche y −0,20 K de tarde (`mediana_A_noche` −0,2367, `mediana_A_dia_15_21UTC` −0,2039), que el informe
  llama "leve y parejo" y no relaciona con la tasa. Además el JSON trae la prueba descriptiva de crecimiento que el
  criterio pidió (Spearman exposición contra A: (43,47) −0,44, p 0,012; (43,46) −0,42, p 0,017; (41,46) +0,65,
  p 6e-5) y no aparece ni en el informe ni en `STATUS.md`.
- QUÉ CAMBIA: el rótulo DEPÓSITO NO y el "CONFIRMADO" de `STATUS.md:1430` quedan sin base; un cambio fijo de la
  superficie de la cumbre (depósito o nieve; S31i, fuera del período, `STATUS.md:230`, encontró después que 2025 es el
  año de menos nieve) basta para el exceso nocturno. Reabre la vía cerrada "superficie de la cumbre" y debilita la
  lectura de la zona como detector de pluma de noche.
- CÓMO REPRODUCIRLO: `python corrimiento.py` (scratchpad de esta sesión; lee `tabla_2026.csv`, columnas S, U, F,
  evaluado, clase); `python -c "import json;print(json.load(open('s27a_noche_causa/resultados/s27a_resultado.json',encoding='utf-8'))['D'])"`.
- CONFIANZA: CONFIRMADO (las cifras); que la causa sea depósito y no nieve, SOSPECHA.
- GRAVEDAD: 5 (reabre una vía cerrada).

### 302. De noche la pluma sobre la cumbre casi no tiene contraste térmico: la firma esperada queda bajo el umbral
- PREGUNTA: Q1.
- ARCHIVO:LÍNEA: modelo del propio proyecto `s20b_verdad_alta_res/criterio_2026-11-23.md:168-169`
  (BTD_ceniza ≈ −(ε11 − ε12)·(T_superficie − T_tope)); umbral nocturno de la zona −0,37 a −0,49 K
  (`s25a_crater/INFORME.md:62`); inyección aditiva constante (`s22a_detector_sectores/criterio_2026-11-24.md:76-80`,
  `s23_fondo_2025/criterio_2026-11-24.md:66`); lectura "pluma diaria" (`STATUS.md:1361`, `s27a_noche_causa/INFORME.md:49-54`).
  SCRIPT:SALIDA `contraste_noche.py` (cubos H23/H24 y GFS vía `h24_medir.cargar` y `gfs_t`, cuadros despejados por E1).
- QUÉ PASA: BT11 del píxel menos T del GFS a 4,5 km, mediana, 22-10 a 21-11: de noche (03 a 09 UTC) +3,2 K (43,46),
  +2,4 K (43,47), +2,8 K (41,46), con 6 a 18 % de cuadros invertidos; de tarde (15 a 21 UTC) +14,0, +11,1 y +8,0 K.
  Con β = 0,7, ε11 = 0,38 (la del 25-10) da −0,23 a −0,31 K y ε11 = 0,5 da −0,28 a −0,37 K para 2,4 a 3,2 K de
  contraste. La inyección de poder resta 0,33 o 0,97 K sin importar la hora.
- QUÉ CAMBIA: el poder de 0,785 a 0,97 K de la zona (y todo poder por inyección) vale de día y no de noche; una pluma
  como la del 25-10 sobre la cumbre de noche no llega al umbral de dos píxeles. La hipótesis "los disparos nocturnos
  son la pluma diaria" pierde soporte físico frente a la superficie (refuerza 301). El orden de las vías cambia.
- CÓMO REPRODUCIRLO: correr `contraste_noche.py` (importa `docs/own_volcat/h24_pulsos_reav/scripts/h24_medir.py`;
  usa unos 600 MB de memoria); `python -c` con ε12 = 1 − (1 − ε11)^0,7.
- CONFIANZA: CONFIRMADO (cifras); la altura de la pluma de noche (4,5 km) es supuesto.
- GRAVEDAD: 4.

### 303. Desde S23 ningún detector se midió contra la única verdad que no es VOLCAT
- PREGUNTA: Q3 (y Q5).
- ARCHIVO:LÍNEA: `s22a_detector_sectores/criterio_2026-11-24.md:8-10` (meta fijada el 24-11: llegar a VOLCAT);
  `s22a_detector_sectores/INFORME.md:77-80` (último detector que miró los cuatro cuadros de verdad fina, con umbral de
  2026 contaminado); `s25a_crater/criterio_2026-11-25.md:103` (los píxeles de verdad (43,44) y (44,46) quedan fuera de
  la zona); `grep -l verdad` sobre `s23_fondo_2025/resultados`, `s25a_crater/resultados`, `s26a_combinado/resultados`
  no devuelve nada. `s20b_verdad_alta_res/INFORME.md:76-78`: VOLCAT no dibujó la bocanada del 08-11 a las 14:40 y 14:50.
- QUÉ PASA: S23, S25a y S26a miden recuerdo y pN sólo contra la clase P de VOLCAT. Los cuatro cuadros con huella de
  Landsat y Sentinel-2 (25-10 14:20 y 14:30; 08-11 14:40 y 14:50), los únicos donde se sabe dónde está la pluma sin
  VOLCAT y dos de ellos sin dibujo de VOLCAT, no se evaluaron con el fondo de 2025.
- QUÉ CAMBIA: el programa optimiza el parecido con VOLCAT, que por dicho de Nicolás no ve las plumas chicas
  (`STATUS.md:1813`). Queda sin probar la pregunta "¿el detector con fondo limpio ve la pluma donde la verdad fina dice
  que está?", que es barata (cubos en D:, misma grilla).
- CÓMO REPRODUCIRLO: leer las líneas citadas; `grep -rl "verdad" docs/own_volcat/s23_fondo_2025/resultados docs/own_volcat/s25a_crater/resultados docs/own_volcat/s26a_combinado/resultados`.
- CONFIANZA: CONFIRMADO dentro del período (S31c, fuera del período, lo propone como pendiente en su `INFORME.md:132`;
  no revisé si alguna carpeta posterior lo hizo).
- GRAVEDAD: 4.

### 304. Todos los detectores y los tres fondos usan sólo 11 y 12 µm
- PREGUNTA: Q2.
- ARCHIVO:LÍNEA: `docs/own_volcat/h24_pulsos_reav/scripts/h24_medir.py:127-128` (el cubo sólo carga `rad14` y
  `rad15`); `s20c_controles_limpios/INFORME.md:62` y `:172-173` ("sólo 11 y 12 µm ... no hay cubos de esas bandas");
  `s23_fondo_2025/INFORME.md:22` (2025: C14 y C15); `s25b_fondo_2024/INFORME.md:31-32` (2024: 11 y 12 µm).
  SCRIPT:SALIDA: barrido de `C0x`/`C1x` en `s2*/scripts/*.py` de esta sesión: sólo C02, C05, C06 (S21b), C02 (S21c),
  C14 y C15; C07 sólo indirecto por la regla VRP en S26b.
- QUÉ PASA: ninguna prueba del período combina 8,4 (C11), 7,3 (C10), 10,3 (C13) o 13,3 µm (C16) con 11 y 12 µm,
  ni la detección tri-espectral que el propio dashboard documenta (`CLAUDE.md`, BTD más (BT8,4 − BT11,2)). El visible
  y 1,6 µm (S21b, S21c) se usaron sólo en dos mañanas y una tarde, nunca como detector con fondo de otro año.
- QUÉ CAMBIA: toda conclusión del período sobre "lo que GOES ve" es una conclusión sobre un par de bandas. Las
  plumas de gas y ceniza (pulsos mixtos) tienen firma a 7,3 y 8,4 µm que nunca entró con fondo limpio. Vía sin probar,
  que pide bajar bandas nuevas de 2025 y 2026 (no se bajó nada en esta auditoría).
- CÓMO REPRODUCIRLO: `grep -nE "C(0[1-9]|1[0-6])\b" docs/own_volcat/s2[0-7]*/scripts/*.py`; leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 4.

### 305. "Oct-nov 2025 tranquilo" no se comprobó con ningún instrumento, y se usa para rotular falsas alarmas
- PREGUNTA: Q5 y Q1.
- ARCHIVO:LÍNEA: `s23_fondo_2025/criterio_2026-11-24.md:39` ("el año fue tranquilo (Nicolás)");
  `s24_dia14_noche/INFORME.md:25` ("Esas noches no son pluma (2025 fue tranquilo)"); `s27a_noche_causa/INFORME.md:66`
  y `:83-84` (en 2025 los disparos nocturnos siguen algo al viento, C = +0,23, p 0,052, leído como nube orográfica sin
  prueba); contraste: `s25b_fondo_2024/INFORME.md:23-26` y `:84-87` (2024 sí se respaldó con el REAV del 15-11-2024 y
  la alerta verde). `grep` de REAV o RAV de 2025 en `docs/own_volcat/**/*.md`: sólo una mención de un objeto de VOLCAT
  de julio de 2025 (`h28_regla_seguimiento/00_INVENTARIO_E_HIPOTESIS_INICIAL.md:114`).
- QUÉ PASA: la base, el umbral, la falsa alarma y la calibración de S23, S24, S24c, S25a, S26a y S27a salen de 2025,
  y su limpieza descansa en una frase. Las siete noches de 2025 con racimos de disparo se declaran "no pluma" por ese
  mismo supuesto, y la única señal de que siguen al viento (p 0,052) se atribuye a nube sin medir.
- QUÉ CAMBIA: si 2025 tuvo desgasificación visible, la falsa alarma de 2025 incluye pluma (umbrales más exigentes y
  calibraciones como S24c abandonadas por ello). Si 2025 es atípico en nieve (S31i, fuera del período,
  `STATUS.md:230`), las anomalías de 2026 contra 2025 miden nieve. Pedir a Nicolás el REAV/RAV de oct-nov 2025 es barato.
- CÓMO REPRODUCIRLO: `grep -rn -E "(REAV|RAV).{0,60}-2025|-2025.{0,60}(REAV|RAV)" docs/own_volcat --include=*.md`;
  leer las líneas citadas.
- CONFIANZA: CONFIRMADO (que no hay comprobación en el repo); que 2025 tuviera pluma, SOSPECHA sin dato.
- GRAVEDAD: 4.

### 306. Los tres SIN PODER de S20c nunca se rehicieron con el fondo limpio de 2025
- PREGUNTA: Q4 (controles contaminados) y Q3.
- ARCHIVO:LÍNEA: `s20c_controles_limpios/INFORME.md:28-35` (las seis pruebas bajo el placebo hacia la ceniza, p 0,054
  a 0,072), `:60-61` (pozo 21-09 a 21-10-2026 y 14 placebo de noviembre); `STATUS.md:1813` (pozo de S20c y placebos con
  pluma); `s26b_noche_crater/INFORME.md:32` (la zona ya disparaba en el 39 % de los cuadros nocturnos del 21-09 al 11-10).
- QUÉ PASA: las dos fuentes de contaminación (pozo y placebo) empujan S hacia cero, y aun así las tres pruebas
  válidas quedaron a p 0,054 a 0,072 con S − E_orig de −0,15 a −0,25 K. Con oct-nov 2025 como pozo y como placebo de
  temporada (cubos de C14 y C15 en D:, misma grilla), el diseño de S20c se podría repetir sin tocar 2026.
- QUÉ CAMBIA: H3, H13 y H11/H12 siguen rotuladas "sin firma" o "SIN PODER" con controles que hoy se saben
  contaminados; es la vía más directa para saber si las pruebas viejas no vieron por diseño.
- CÓMO REPRODUCIRLO: leer las líneas citadas; `grep -rn "s20c" docs/own_volcat/s2[3-7]*` no devuelve una repetición
  (no lo corrí fuera del período).
- CONFIANZA: CONFIRMADO en el período; fuera del período, SIN VERIFICAR.
- GRAVEDAD: 4.

### 307. Las decisiones vigentes dejan la tarde sin verdad independiente, y la verdad barata (cámaras) lleva una semana pendiente
- PREGUNTA: Q5.
- ARCHIVO:LÍNEA: `STATUS.md:1812` (24-11: "El detector es sólo GOES; Landsat, Sentinel-2 y las cámaras del OVDAS
  sirven para COMPROBAR"; meta llegar a VOLCAT); `s20b_verdad_alta_res/criterio_2026-11-23.md:213` y
  `s21e_detector_anclado/INFORME.md:124` (sin VIIRS); `s21a1_ventana_partida/INFORME.md:40-48` (una sola pasada
  Landsat útil en dos meses, de mañana); `s20b_verdad_alta_res/INFORME_S20d_prueba2.md:113-128` (ECOSTRESS de tarde,
  sin veredicto); cámaras pedidas desde S25a (`s25a_crater/INFORME.md:83-84`) y aún pendientes en `STATUS.md:149` y `:216`.
- QUÉ PASA: con detección sólo GOES, comprobación fina sólo de mañana (Landsat y Sentinel-2 pasan 14:34 a 14:53 UTC)
  y sin VIIRS, la tarde, cuando VOLCAT dibuja, sólo se puede comparar contra VOLCAT. Las noches de S26b y S27a, que
  deciden la vía nocturna, esperan una revisión de cámaras que no se ha hecho.
- QUÉ CAMBIA: el orden de las vías: la revisión de cámaras en las noches listadas (`s27a_noche_causa/INFORME.md:108-114`)
  decide más que cualquier prueba GOES nueva sobre la noche. Ninguna prueba del período violó las decisiones.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 4.

### 308. Las "0 falsas alarmas en 200 cuadros" de S22b son, con pluma diaria, 0 detecciones
- PREGUNTA: Q3.
- ARCHIVO:LÍNEA: `s22b_pluma_vs_nubes/INFORME.md:11-14`, `:72` (0 de 200 cuadros N de VOLCAT, 22 a 24-11),
  `:119-123` (el 22-11 VOLCAT dibuja una bocanada ESE de clase "otro" y el detector apunta allá sin llegar al umbral);
  `STATUS.md:1813` (todos los días de sep-nov 2026 tienen pluma); `STATUS.md:1815` repite "0 falsas alarmas".
- QUÉ PASA: la única medida en días no mirados del período cuenta como "sin pluma" los cuadros en que VOLCAT no dibujó.
- QUÉ CAMBIA: el resultado se lee como "el detector no habla en días con pluma" (recuerdo cero de la pluma diaria),
  no como "no da falsas alarmas". El detector S22b quedó superado por S23, así que no cambia una decisión vigente.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 309. El sesgo SE se atribuye a humedad (foehn) y ninguna prueba mide la humedad
- PREGUNTA: Q2.
- ARCHIVO:LÍNEA: `s22b_pluma_vs_nubes/criterio_2026-11-24.md:19-20` y `INFORME.md:19-22` (el contraste de humedad
  produce BTD baja falsa); `INFORME.md:102-105` (el sesgo SE no se fue: 18 % contra 8 %); `s25b_fondo_2024/INFORME.md:76-80`
  (14 de 41 disparos de 2024 al SE). SCRIPT:SALIDA: `grep -i "tpw|vapor|humed|PWAT"` en `s2[0-7]*/scripts/*.py`: ninguna
  variable de humedad (sólo comentarios).
- QUÉ PASA: ni las bandas de vapor (C08 a C10), ni el TPW de NOAA, ni la humedad del GFS entran a la línea base o al
  pareo; el control del pareo a más de 45 km mezcla los dos lados de la divisoria.
- QUÉ CAMBIA: la explicación del sesgo SE (que fuera del período S31d atribuye a ruido fijo de píxeles altos) quedó sin
  la prueba física que el propio criterio propuso. Vía sin probar.
- CÓMO REPRODUCIRLO: el grep citado.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 310. E1 (terreno bajo despejado) se sigue usando como "cumbre despejada" después de que S21b mostró que no lo es
- PREGUNTA: Q1.
- ARCHIVO:LÍNEA: definición `h24_pulsos_reav/scripts/h24_medir.py:179-184` (≥ 80 % de píxeles a 10 a 30 km y bajo
  1.300 m con ACM 0 o 1); `s21b_reflejadas/INFORME.md:118-122` (en 33 de 39, 48 de 52 y 42 de 45 pares "despejados" la
  cumbre tiene nube); usos posteriores: `s23_fondo_2025/criterio_2026-11-24.md:41-44` (base por píxel),
  `s25a_crater/criterio_2026-11-25.md:41-42` (base de la zona), `s26b_noche_crater/INFORME.md:38-39`,
  `s27a_noche_causa/criterio_2026-11-25.md:118-121` (D4).
- QUÉ PASA: la base "despejada" de cada píxel de cumbre puede incluir cúmulos de cordillera. Se aplica igual a los dos
  años, pero si la nubosidad de cumbre difiere entre 2025 y 2026, entra a la anomalía.
- QUÉ CAMBIA: lectura de las bases por píxel y de D4; ningún rótulo por sí solo.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO (el uso); el efecto en la base, SOSPECHA.
- GRAVEDAD: 3.

### 311. "Altura por rumbo: NO SIRVE, no rehacer" se decidió en un solo caso de calma
- PREGUNTA: cierre (Q4: pocos eventos).
- ARCHIVO:LÍNEA: `s22c_altura_propia/INFORME.md:34-38` (a 4,7 km el GFS da 2,3 m/s; "con calma, la dirección del GFS
  no significa nada"), `:73` (FALLA decide); `s27b_altura_desfase/INFORME.md:25-26` (la regla de rumbo de S22c excluía
  las capas en calma, y la sombra estaba en una); `STATUS.md:1367` y bloque S22 "Cerrado, no rehacer".
- QUÉ PASA: la única verdad cayó en la condición que el método ya sabía que no maneja; de tarde con viento firme el
  resultado fue NO RESTRINGE por la degeneración paralaje y viento, que es física real.
- QUÉ CAMBIA: el cierre es EN PARTE: vale "el rumbo solo no fija altura de tarde"; no vale "el viento no sirve". S27b
  ya mostró que la rapidez corta la degeneración.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 312. El detector de un píxel (S21e) quedó INVÁLIDO por tres días placebo con pluma y no se rehízo con 2025
- PREGUNTA: Q4 (pocos días, controles contaminados).
- ARCHIVO:LÍNEA: `s21e_detector_anclado/INFORME.md:31-34` (sólo 26-10, 02-11 y 04-11 despejados de mañana),
  `:109-115` (los dos cuadros bajos del 26-10 fijan el umbral; "no se revisó"); `s22a_detector_sectores/INFORME.md:132-134`
  (el 04-11 también pudo tener pluma).
- QUÉ PASA: el número que más se repite después ("la firma de un píxel no sale del ruido de 65 píxeles") sale de un
  nulo de tres días de 2026 con pluma. Con 2025 hay 62 días de mañanas.
- QUÉ CAMBIA: el cierre implícito de la vía "píxel anclado" es EN PARTE (fuera del período, S31h probó una corona de 4
  a 15 km; no lo revisé).
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 313. El abandono de S24c y "el rumbo por sí solo no separa" dependen de que 2025 no tenga pluma
- PREGUNTA: cierre (DÉBIL por Q1).
- ARCHIVO:LÍNEA: `s24_dia14_noche/INFORME.md:70-78` ("No pruebo percentiles más bajos"; "En el año tranquilo la
  tajada más baja también sostiene su rumbo"); `STATUS.md:1367` (S24c en "Cerrado, no rehacer").
- QUÉ PASA: si 2025 tuvo plumas de desgasificación (305), la falsa alarma de calibración cuenta plumas que sostienen
  rumbo, y la regla se habría abandonado por ver pluma.
- QUÉ CAMBIA: el cierre queda DÉBIL hasta comprobar 2025.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO (la dependencia); el efecto, SOSPECHA.
- GRAVEDAD: 3.

### 314. STATUS sube a "CONFIRMADO" un NO DECIDIBLE (nieve) y cierra la vía
- PREGUNTA: cierre (documentación que apaga trabajo).
- ARCHIVO:LÍNEA: `s27a_noche_causa/INFORME.md:71` (N: NO DECIDIBLE); `STATUS.md:1430` ("CONFIRMADO: ... ni un salto
  regional"); `STATUS.md:1439` ("no repetir depósito ni nieve"). Fuera del período, `STATUS.md:1127` y `:230` (S29a y
  S31i encuentran después diferencias de nieve entre años).
- QUÉ PASA: el traspaso convierte un veredicto no decidible en una confirmación y en una prohibición de repetir.
- QUÉ CAMBIA: la vía "nieve de la cumbre" quedó apagada en el traspaso por una lectura más fuerte que su prueba.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 3.

### 315. "Cierra el camino mismo cuadro, otro día para la tarde" quedó superado por el fondo de 2025
- PREGUNTA: cierre.
- ARCHIVO:LÍNEA: `s21b_reflejadas/INFORME.md:158-159`; `s23_fondo_2025/INFORME.md:15-18`.
- QUÉ PASA: el cierre vale sólo dentro de 2026; S23 abrió la misma vía con otro año.
- QUÉ CAMBIA: nada vigente; el cierre es EN PARTE y su frase no debe citarse sola.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 2.

### 316. "La tarde del 28-10 no deja columna en C02" se probó sólo con columna vertical
- PREGUNTA: cierre (Q4: diseño).
- ARCHIVO:LÍNEA: `s21c_goes18_estereo/INFORME.md:117-119`, `:142-143` (la columna inclinada no se buscó con filtro
  adaptado); `STATUS.md` bloque S21 "Cerrado, no rehacer" (cita la frase como cerrada).
- QUÉ PASA: a 6 y 9 min del pulso, con 10 a 20 m/s, la columna ya está inclinada; Z4 no tiene poder.
- QUÉ CAMBIA: cierre EN PARTE: vale para columna vertical en el instante del barrido.
- CÓMO REPRODUCIRLO: leer las líneas citadas.
- CONFIANZA: CONFIRMADO.
- GRAVEDAD: 2.

## Tablas de apoyo

### Q3: dónde VOLCAT (o su ausencia) hace de verdad

| Prueba | Uso | ¿Declarado? |
|---|---|---|
| S20b, S21a2 | días base de la lista H24 (excluye VOLCAT, REAV, VCB) | sí (MET-01, sesga a cero) |
| S20c | positivos = pares VOLCAT de pruebas previas; pozo y placebo por ausencia | sí en parte (STATUS:1813 lo reconoce después) |
| S21e, S22a | placebo por ausencia de REAV, VOLCAT y VCB | reconocido después (S22a INFORME:127-134) |
| S22a, S22b, S23, S25a, S26a | meta: recuerdo de la clase P de VOLCAT; pN contra cuadros N | sí, meta declarada el 24-11 (legítimo como reproducción) |
| S22b | falsa alarma en días nuevos contada en cuadros N de VOLCAT | no (hallazgo 308) |
| S24-A | huella de VOLCAT como ubicación de la pluma del 14-11 | sí |
| S21b-P2, S21c-A | pulsos del REAV/OVDAS como verdad; controles de días "sin pulso" en plena erupción | sí en S21c (INFORME:144) |

### Q4: clase de cada veredicto sin poder

| Prueba | Veredicto | Clase |
|---|---|---|
| S20d-P2 | SIN FIRMA (artefacto) | controles contaminados (pluma en el control) |
| S20c x3 | SIN PODER | pocos días; controles contaminados |
| S20c x3 | INVÁLIDA | pocos días (nulo degenerado) |
| S21a2 | SIN PODER / INVÁLIDO | otra: máscara marca borde de nieve; pluma dentro del bloque excluido |
| S21b-P1 | SIN PODER | diseño (nulo con nubes); pocos días (3) |
| S21b-P2 | NO CONCLUYENTE | diseño que no puede ganar (poder 0,03 a 0,05); nubes en cumbre |
| S21c-A | NO CONCLUYENTE | diseño (estadístico sin poder) |
| S21c-C | SIN SEÑAL | pluma bajo la resolución (1 píxel) |
| S21e | INVÁLIDA, SIN PODER | pocos días; controles contaminados |
| S22a | SIN PODER | controles contaminados (pluma y nubes); pocos días |
| S22b | NO DECIDIBLE | pocos eventos (sin P de VOLCAT) |
| S22c | NO SIRVE / NO RESTRINGE | pocos eventos (1 verdad, en calma); otra: degeneración paralaje y viento |
| S24-A | INVÁLIDA | diseño (control diluido) |
| S24c | abandonada | otra: calibración en 2025 (supuesto 305) |
| S27a-P | SIN PODER | piso del nulo 1/(n+1) |
| S27a-N | NO DECIDIBLE | otra: un control intermedio |
| S27a-D | DEPÓSITO NO | diseño que no puede ganar (301) |
| S27b | NO DECIDIBLE | pocos eventos; otra: pluma continua, no pulso |

### Q5: decisiones de Nicolás que tocan el período

| Decisión (fecha) | Qué cierra | ¿Alguna prueba la violó o quedó trabada? |
|---|---|---|
| Sin VIIRS en Goes (13-09-2026; `s20b .../criterio_2026-11-23.md:213`) | verdad fina de tarde y split-window de 750 m dos veces al día | ninguna la violó; deja la tarde sin verdad fina (307) |
| Detector sólo GOES, lo fino y las cámaras sólo comprueban; meta llegar a VOLCAT (24-11, `STATUS.md:1812`) | Landsat/Sentinel como detector; fija VOLCAT como vara | ninguna la violó; S23 a S26a sólo se miden contra VOLCAT (303) |
| Todos los días de sep-nov 2026 tienen pluma (24-11, `STATUS.md:1813`) | controles "sin actividad" de 2026 | S22b se midió en días nuevos de 2026 contándolos sin pluma (308) |
| Oct-nov 2025 tranquilo (S23, `criterio_2026-11-24.md:39`) | abre 2025 como fondo | sin comprobación documental (305) |

### Cierres del período

| Frase | Dónde | Clase |
|---|---|---|
| "el control no puede estar en el camino de la pluma" | S20d INFORME:149-151 | SE SOSTIENE |
| "la regla imponía la contaminación; no se puede repetir con días limpios" | S20c INFORME:21-22 | SE SOSTIENE (dentro de 2026) |
| "la máscara de S20b no es una regla transportable" | S21a2 INFORME:78-82 | EN PARTE (primavera con fusión) |
| "las 8 pasadas Landsat, sólo el 25-10 sirve" | STATUS bloque S21 | SE SOSTIENE |
| "cierra el camino mismo cuadro, otro día para la tarde" | S21b INFORME:158-159 | EN PARTE (315) |
| "la tarde del 28-10 no deja columna en C02" | S21c INFORME:117-119 | EN PARTE (316) |
| navegación y estéreo G18/G19 verificados | S21c INFORME:7-9 | SE SOSTIENE |
| "la firma de un píxel no sale sola del ruido de 65 píxeles" | S21e INFORME:128-130 | EN PARTE (312) |
| "la lista de 14 placebo como días sin pluma" cerrada | STATUS bloque S22 | SE SOSTIENE |
| "comparar con días del mismo cielo" | S22b INFORME:143-144 | SE SOSTIENE |
| "altura por rumbo contra viento GFS: no rehacer" | S22c; STATUS:1367 | EN PARTE (311) |
| "Wen-Rose f·ε en el píxel de la verdad: no rehacer" | STATUS bloque S22 | EN PARTE (fondo de otros días de primavera; fondo modelado no probado, S22c INFORME:117-119) |
| "S23a con costumbre de 2025" cerrado; la costumbre se mide en el año que se mira | S23 INFORME:29-33 | SE SOSTIENE |
| S24c abandonada; "el rumbo solo no separa" | S24 INFORME:68-78 | DÉBIL (313) |
| "EL CALOR NO EXPLICA" | S26b INFORME:8-11 | SE SOSTIENE |
| "DEPÓSITO NO", "no repetir depósito ni nieve" | S27a; STATUS:1430, 1439 | DÉBIL (301, 314) |
| prueba de viento nocturno "no repetir" igual | STATUS:847 | EN PARTE (la zona corregida mira al norte, S27a INFORME:25-27) |
| "no reintentar el emparejamiento de disparos" | S27b; STATUS bloque S27b | SE SOSTIENE (pluma continua) |
| "el umbral de 2025 no infla falsas alarmas en otro año" | S25b; STATUS:1230 | EN PARTE (2024 tranquilo por REAV; satélite y año confundidos) |

## VERIFICADO LIMPIO

- **S20b prueba 1 y S21a1**: la firma de ceniza en el píxel correcto y a 100 m. Vara: veredicto por la regla escrita
  antes (`INFORME.md:41-46`; `s21a1 INFORME.md:56-62`), control gris post hoc que separa firma espectral de
  enfriamiento (`s20b INFORME.md:88-92`) y control de sitio sin pluma (+0,23 y +0,04 K). Es la evidencia más sólida
  del período contra "el IR no ve la pluma".
- **S26b, el calor no explica**: física (el material caliente sólo sube la BTD) más tres pruebas, incluida la de
  dentro de la misma noche (OR 0,71, p 0,51), que no confunde épocas. Vara: tabla de veredictos `INFORME.md:58-67`.
- **S21c paso 0**: navegación de G18 y G19 contra el terreno, r 0,93 a 0,97. Vara: regla escrita (r ≥ 0,6 y
  diferencia ≤ 1 px), `INFORME.md:48-58`.
- **Canales y fondos**: confirmé por grep y por `h24_medir.cargar` que los cubos de 2026 sólo traen `rad14` y `rad15`
  y que los scripts del período no usan otras bandas IR (base de 304).
- **Pre-registro, estadística y magnitudes de S23 a S27**: no los repetí; la auditoría S28b
  (`s28b_auditoria/INFORME.md`, 61 hallazgos) los cubre. Mis hallazgos no duplican ninguno de su lista
  (`hallazgos.csv`, leída entera): lo más cercano es su 203 (piso de S27a-P) y 408 (la inyección traza recta), que son
  otros ejes.
- **Las rutas de worktrees ajenos** citadas en S21e, S22a, S22b, S22c y S23 existen en disco (comprobado), así que no
  son referencias rotas hoy.

## SIN DATO

- **Si oct-nov 2025 tuvo pluma**: no hay REAV, RAV ni cámara de 2025 en el repo; lo puede decir Nicolás o el archivo
  del OVDAS.
- **Si el corrimiento de 0,2 K de la cumbre es depósito o nieve**: con 11 y 12 µm no se separan; la nieve se ve en
  1,6 µm de día (C05) y el depósito no cambia de un día al otro. No lo medí.
- **Cuánto pesa la ACMF como "cumbre despejada" en la base de 2025 contra 2026**: requeriría recalcular bases con otra
  regla de cielo; no lo hice.
- **El efecto de 302 sobre la zona en cifras de poder**: no recalculé el poder con una inyección física dependiente del
  contraste; sólo di la firma esperada con el modelo del proyecto.
- **El esfuerzo con que corrió esta sesión**: no lo leí.
- **Carpetas posteriores al período** (S28 a S32): sólo seguí referencias; no verifiqué si alguna rehízo S20c, S21e o
  la verdad fina con fondo de 2025.
