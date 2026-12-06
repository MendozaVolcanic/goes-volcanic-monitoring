# S33: auditoría de dónde nos quedamos cortos frente a VOLCAT en Nevados de Chillán. Plan pre-registrado, 01-12-2026

Escrito, commiteado y empujado **antes** de lanzar un solo auditor. El verificador comprueba con
`git diff <commit de este plan> -- docs/own_volcat/s33_auditoria/PLAN.md` que la vara no cambió. Lo que se agregue
después va en una enmienda fechada y rotulada.

- **Base medida**: `origin/main` = `976efa47e90379bc969c83cec5e6046248d9a2cb` (01-12-2026 19:57 UTC, hora del
  servidor; contiene `8ac43fb`, cierre de S32c, más dos commits del bot de series).
- **Pedido**: Nicolás, vía la sesión que inició S33: "continúa con todo lo que falte; quizás sea bueno realizar una
  auditoría para saber dónde nos estamos quedando cortos".
- **Auditar no es arreglar**: ningún script, resultado ni informe de las carpetas auditadas se modifica.

## 0. Por qué esta auditoría y qué eje estrena

Desde el 17-11 el proyecto corrió más de 60 pruebas (H3 a H29, S20 a S32c) para reproducir con GOES-19 la pluma de
Nevados de Chillán que VOLCAT publicó en oct-nov 2026, o ver más que él. Todas dieron negativo, sin poder o no
decidible. Una serie larga de negativos tiene dos lecturas que desde afuera no se distinguen: (a) la pluma no deja
señal en el IR de 2 km, o (b) todas las pruebas comparten un supuesto, un dato faltante o una vara que las hace ciegas
por construcción. S32b encontró un caso de (b): la línea base de 30 días del mismo 2026 absorbe la ceniza persistente.
Si hay más, los cierres "no reproponer" apagaron vías que nunca se probaron de verdad.

**Eje nuevo** (§4 de la guía): las auditorías anteriores miraron la cadena VOLCAT (S15), el dashboard (jun a ago) y la
corrección interna de S23 a S28a (S28b: pre-registro, estadística, congelamiento, magnitudes). Ninguna miró el programa
entero **por transversal**: qué comparten todas las pruebas, qué nunca se usó y qué decide cada cierre. Todo el eje es
nuevo. Los pendientes de S28b entran como insumo del censo de cierres (C4).

## 1. Alcance

**Objeto**: `docs/own_volcat/` completo en la base (raíz y 89 carpetas), los bloques "## 0" y "0-prev" de `STATUS.md`,
las memorias del proyecto
(`C:\Users\nmend\.claude\projects\C--Users-nmend-OneDrive-Escritorio-claude-Volcanologia-Goes\memory\`) y
`D:\goes_notas\s21\biblio\AUDITORIA_BIBLIOGRAFIA_VOLCAT.md`. Las memorias son resúmenes: un hallazgo se ancla en el
repo, no en la memoria.

**Fuera de alcance**: el dashboard, `src/` salvo lo que un script de `docs/own_volcat/` importe, la carpeta principal del
repo (rama `audit/2026-11-previa-local`), `docs/auditoria_2026-11`.

## 2. Preguntas (las del encargo, con su definición)

- **Q1. Supuestos repetidos sin probar.** Supuesto: una premisa de la que depende el veredicto de una prueba (si fuera
  falsa, el rótulo cambiaría) y que ninguna prueba del repo puso a prueba con un instrumento propio. Interesan los que se
  repiten en varias pruebas. Ejemplo ya conocido (línea base roja de C4): la línea base de 30 días del mismo 2026.
- **Q2. Bandas, variables y datos nunca usados.** Censo por prueba de canales ABI (C01 a C16), resolución, cadencia,
  variables auxiliares (GFS, ACMF, ACHA, terreno, viento), años de fondo y fuentes de verdad. Lo que nunca aparece, o
  aparece sólo por separado (por ejemplo 7,3, 8,5 y 13,3 µm juntas), o sólo en otra unidad.
- **Q3. VOLCAT usado como verdad.** Una prueba usa a VOLCAT como verdad cuando cuenta "VOLCAT dibujó / no dibujó" como
  presencia / ausencia de pluma para medir aciertos o falsas alarmas de un detector cuya meta es la pluma. Es legítimo
  cuando la pregunta es reproducir a VOLCAT (espejo): se registra igual, con la meta declarada. También cuenta definir
  controles "sin pluma" por la ausencia de VOLCAT, REAV o VCB.
- **Q4. Pruebas sin poder.** Toda prueba rotulada SIN PODER, NO DECIDIBLE, NO CONCLUYENTE, INVÁLIDA o equivalente: causa
  en una de estas clases (o "otra", descrita): pocos días o eventos; controles contaminados; nubes; piso del nulo
  (1/(n+1)); pluma bajo la resolución; dependencia entre cuadros; diseño que no puede perder o no puede ganar.
- **Q5. Decisiones de Nicolás que condicionan.** Sin VIIRS (13-09), catálogo RNVV (18-11), detección sólo GOES con
  comprobación aparte (24-11), oct-nov 2025 como año tranquilo (24-11), y cualquier otra que el censo encuentre con su
  frase y fecha. Para cada una: qué vías cierra y si alguna prueba la violó o quedó trabada por ella.

## 3. Definiciones comunes (la vara)

- **Hallazgo**: algo comprobado en la sesión con una herramienta propia (lectura archivo:línea o salida de un comando)
  que responde Q1 a Q5. Una opinión sin anclaje es SOSPECHA.
- **Cierre**: toda frase que apaga trabajo futuro ("no reproponer", "no reintentar", "cerrada", "agotado", "no sirve",
  "falsada", "no cumple"). Un cierre se clasifica: SE SOSTIENE, EN PARTE (bajo qué lectura), DÉBIL (depende de un
  supuesto de Q1 sin probar o de una vara de Q3), SIN EVIDENCIA (no hay script ni resultado citable).
- **Gravedad 1 a 5**, por la decisión que sostiene: 5 = podría cambiar la conclusión central del programa ("el IR de 2 km
  no ve la pluma de Chillán") o reabre una vía cerrada; 4 = cambia la lectura de un veredicto o el orden de las vías; 3 =
  cifra o rótulo mal sin cambio de decisión; 2 = documentación que miente sin efecto; 1 = estilo.
- **Confianza**: CONFIRMADO (lo vio en una herramienta suya) o SOSPECHA.

## 4. Frentes: censo por período (disjuntos), con su línea base roja

Cada auditor hace el **censo completo** de su período (una fila por prueba, también las limpias) y reporta hallazgos de
Q1 a Q5 en su rango de IDs. Ninguno filtra por gravedad. Cada uno escribe a medida que avanza en
`docs/own_volcat/s33_auditoria/<frente>/CENSO.md` y `censo.csv` (con el módulo `csv`), columnas:
`id_prueba, carpeta, fecha, pregunta, meta (pluma o reproducir VOLCAT), unidad_estadistica, canales_abi, resolucion_km,
cadencia, variables_aux, linea_base (años y ventana), controles (cómo se definieron), verdad (fuente y papel),
n_dias_o_eventos, veredicto, clase_causa_Q4, supuestos (lista corta), cierres_declarados, evidencia (archivo:línea)`.

| Frente | Período | IDs | Línea base roja (tiene que encontrarla sin que se la digan antes; si no, su censo es ciego) |
|---|---|---|---|
| C1 | Documentos raíz de `docs/own_volcat/` (POR_QUE, QUE_NOS_FALTA_S19, PLAN_*, FASE*, HOJA_DE_RUTA, INVENTARIO, AUDITORIA_S15, RESPUESTA_S18), `sitio_volcat/`, `reproducir_volcat/`, `lut_h15/` y la auditoría bibliográfica de S21 | 101-199 | QUE_NOS_FALTA_S19 dice qué falta (verdad propia, luz reflejada C02/C05, GOES-18); la auditoría bibliográfica dice que ninguno de los 62 documentos describe el nacimiento de la vía pluma |
| C2 | Carpetas H y temáticas sin prefijo s (h3_h7 a h29, beta73, calor_rayos, direccion_pluma, eventos_h14, temporal_h13, vaac_londres, validacion_magnitud, vrp_nocturno, pruebas_17_18nov, mauna_loa_c2b, revision_*) | 201-299 | H24 usó registros REAV del OVDAS como verdad; beta73 usó 7,3 µm |
| C3 | `s20b` a `s27b` | 301-399 | S20b usó Sentinel-2/Landsat como verdad fina; los "placebo" de S21e/S22a/S22b se definieron como días sin pluma en sep-nov 2026, contaminados según Nicolás (24-11); el umbral de S27a (p ≤ 0,01 con 60 corrimientos) es inalcanzable |
| C4 | `s28a` a `s32c` (de `s28b_auditoria` basta su INFORME y `hallazgos.csv`) | 401-499 | S32b/S32c usan línea base de 30 días del mismo 2026; S31f usó C02 y C05; S28b encontró que el p25 por cuadro rechaza 12 a 18 % en placebo |

Cada auditor puede leer fuera de su período sólo para seguir una referencia; no censa lo de otro.

## 5. Síntesis y verificación (fijado ahora)

- La orquestadora junta los cuatro censos y busca lo **transversal** (Q1 a Q3 repetidos entre períodos). Esa síntesis es
  propia y se rotula así.
- Pasa por un verificador de contexto limpio, de otro modelo (Fable), todo hallazgo con gravedad 5, todo cierre
  clasificado DÉBIL o SIN EVIDENCIA con gravedad ≥ 4 y toda afirmación transversal de la síntesis que entre a la lista
  de vías. Tope: dos agentes verificadores; si hay más candidatos que lo que dos alcanzan, entran primero los de gravedad
  5 y el resto se publica con su conteo y rotulado "sin verificar". El verificador recibe sólo la afirmación y su
  archivo:línea, escribe sus caminos de ruptura antes de releer, y numera lo nuevo desde 901.
- **Modelos**: auditores con el modelo de esta sesión (Opus 5.5), esfuerzo alto; verificadores Fable.

## 6. Prohibiciones (valen para todo agente)

1. No modificar nada fuera de `docs/own_volcat/s33_auditoria/<frente>/`. Nada de commit, push, merge ni ramas.
2. No bajar datos de NOAA ni de SSEC; no copiar al repo PNG ni datos de SSEC/VOLCAT. Lectura de `D:\goes_notas\` sí.
3. Disco: D: está casi lleno (otra sesión, `D:\vrp-trabajo`, que no se toca). Nada de escribir más de 100 MB por agente;
   si D: baja de 6 GB libres, no escribir en D:.
4. No correr detectores sobre cuadros nuevos ni medir nada que decida un veredicto: es una auditoría de lo escrito y de
   los resultados guardados. Recomputar una cifra desde `resultados/` sí.

## 7. Entregables

- `docs/own_volcat/s33_auditoria/cN/CENSO.md` y `censo.csv` de cada auditor, con sus hallazgos, VERIFICADO LIMPIO y SIN
  DATO.
- `docs/own_volcat/s33_auditoria/verificacion/` del verificador.
- `docs/own_volcat/s33_auditoria/INFORME.md`, **primero para geólogo**: dónde nos quedamos cortos y por qué, y una lista
  priorizada de vías con su costo (horas de cómputo, disco, datos externos, decisión de Nicolás). Encabezado con base,
  modelos, qué no se miró. `hallazgos.csv` con el módulo `csv`.
- Bloque "## 0. S33" en `STATUS.md`; PR contra `main` sin fusionar.

## 8. Lo que no es auditoría (parte 2 del encargo, aparte)

Cosecha de PNG VOLCAT 14-11 en adelante de Sabancaya, Reventador y Fuego (no mide nada; idempotente; piso de disco
6,5 GB) corre en paralelo desde el 01-12 19:50 UTC. La lista de horas para el OVDAS y el agregado al correo v6 se hacen
después de la síntesis, cada uno con su criterio escrito antes de leer resultados.

## 9. Preámbulo del auditor (se pega entero en cada prompt; adaptado de S28b y de `ARSAND\docs\_prompts\PREAMBULO-AUDITOR.md`)

```text
Contexto: esto es el programa de detección propia de la pluma de Nevados de Chillán con GOES-19 del proyecto Goes
(SERNAGEOMIN, OVDAS), un Sistema de Decisiones Automatizadas bajo la Resolución CPLT 372. Desde el 17-11-2026 corrió
más de 60 pruebas para ver con GOES lo que VOLCAT (SSEC/CIMSS) mostró de esa pluma en oct-nov 2026, y todas dieron
negativo. De esta auditoría sale qué vías se abren o se cierran para Nicolás, geólogo del OVDAS, que tiene que decidir
dónde poner el próximo mes de trabajo. Un supuesto compartido no da error: da una serie de negativos que parece un
hecho físico. No estás revisando código de laboratorio: estás revisando por qué un programa entero no ve algo que el
observatorio ve todos los días con sus cámaras.

Límite: auditar no es arreglar. No modifiques ningún archivo de las carpetas auditadas. Tu entregable es tu evaluación.

Regla obligatoria: antes de reportar, audita cada afirmación contra un resultado de herramienta de TU propia sesión.
Sólo reporta lo que puedas respaldar con evidencia archivo:línea que leíste o con la salida de un comando que corriste;
si algo no lo verificaste, dilo. Nada de citar de memoria: si escribes un número de línea o una cifra, tienes que haberla
visto en la salida de una herramienta tuya en esta sesión. Si una afirmación te parece obvia pero no la comprobaste,
márcala SOSPECHA sin ninguna vergüenza. Reporta todo lo que encuentres, con su confianza y su gravedad: el filtrado lo
hace otro después; no te autocensures por gravedad.

Formato de cada hallazgo:
- ID (en tu rango) y TÍTULO en una línea
- PREGUNTA (Q1 a Q5)
- ARCHIVO:LÍNEA (ruta exacta) o SCRIPT:SALIDA
- QUÉ PASA: en una o dos frases
- QUÉ CAMBIA: qué veredicto o cierre queda mal leído, o qué vía queda sin probar
- CÓMO REPRODUCIRLO: los comandos exactos o las líneas a leer
- CONFIANZA: CONFIRMADO o SOSPECHA
- GRAVEDAD 1 a 5 (5 podría cambiar la conclusión central del programa o reabre una vía cerrada)

Ordena por gravedad, lo peor primero.

Cierra siempre con una sección VERIFICADO LIMPIO: qué miraste y está sano, y contra qué vara lo verificaste. Y una
sección SIN DATO: lo que no pudiste medir y por qué. Saber qué no hay que volver a mirar vale tanto como los hallazgos.
```
