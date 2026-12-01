# S33: dónde nos quedamos cortos frente a VOLCAT en Nevados de Chillán. Informe, 01-12-2026

**De 74 hallazgos, 5 podrían cambiar la conclusión central o reabren una vía cerrada (gravedad 5) y 26 cambian la
lectura de un veredicto o el orden de las vías (gravedad 4).** Ver §9 para lo que pasó por el verificador.

- **Base**: `origin/main` = `976efa47` (01-12-2026 19:57 UTC). Plan pre-registrado `c69ee52`
  (`docs/own_volcat/s33_auditoria/PLAN.md`), empujado antes de lanzar auditores.
- **Quién hizo qué**: cuatro auditores de censo por período (Opus 5.5, esfuerzo de la sesión): C1 documentos raíz,
  sitio, reproducir y LUT; C2 pruebas H y temáticas; C3 de S20b a S27b; C4 de S28a a S32c. Dos verificadores de
  contexto limpio (Fable, esfuerzo alto) que no vieron el razonamiento de los auditores. La síntesis transversal de §2 a
  §8 es de la orquestadora (Opus 5.5) y se rotula así.
- **Qué no se miró**: el dashboard, `src/` salvo lo importado, los PNG y videos de cada prueba, ninguna medida nueva
  sobre cuadros GOES (la auditoría trabaja con lo escrito y lo guardado). Las memorias se leyeron como resúmenes.
- **Líneas base rojas**: los cuatro frentes volvieron a encontrar, sin que se les dijera, los defectos ya conocidos de
  su tramo (H24 usó REAV; β73 usó 7,3 µm; S20b usó Landsat y Sentinel-2; los placebo de S21e a S22b estaban
  contaminados; el umbral de S27a era inalcanzable; la línea base de 30 días de S32b; C02 y C05 en S31f; el p25 de
  S28b). C1 encontró lo de QUE_NOS_FALTA_S19 y leyó la auditoría bibliográfica, sin citar la frase "ningún documento
  describe el nacimiento": su ceguera en ese punto es SIN DATO.

## 1. Para geólogo, en una pantalla

1. **Lo que el programa probó es más chico que lo que concluyó.** Lo medido es "con la diferencia de 11 y 12 µm a 2 km
   no reproducimos los cuadros en que VOLCAT dibujó la pluma". Lo que se escribió es "el infrarrojo de 2 km no ve la
   pluma de Chillán". Lo segundo nunca se midió contra una verdad que no fuera VOLCAT después del 24-11, y casi nunca
   contra un Chillán sin pluma.
2. **VOLCAT no es la pluma.** Dibuja Chillán en 10 de 30 días, nunca de noche, pinta Sabancaya en días de sólo gas y casi
   nunca Reventador ni Fuego, que explotan a diario. Medir un detector por cuánto se parece a VOLCAT es medir cuánto se
   parece a la política de publicación de VOLCAT. Desde S23, todas las pruebas se juzgaron así.
3. **Cinco supuestos se repitieron sin probarse** (§2): que un día sin VOLCAT es un día sin pluma; que la huella de
   VOLCAT es donde está la pluma; que oct-nov 2025 fue tranquilo y su superficie es comparable a la de 2026; que la pluma
   es ceniza típica que enfría (β 0,7); y que basta una sola cantidad, la diferencia 11 menos 12 µm.
4. **Lo que nunca se usó** (§3): las bandas de vapor de agua (6,2 y 6,9 µm), la de 9,6 µm y la de 13,3 µm en ningún
   detector; 7,3, 8,4 y 10,3 µm nunca con un fondo de año tranquilo; el 3,9 µm reflejado de día (la razón que más pesa en
   las tablas de día de VOLCAT); GOES-18 como segunda vista; un fondo de enero a junio de 2026; los reportes del OVDAS de
   2025; y las cámaras del OVDAS, que hasta hoy no juzgaron ningún detector.
5. **Hay señal débil que nadie juntó.** Al menos nueve resultados dan la diferencia del lado ceniza (0,1 a 0,4 K) y cada
   uno queda justo bajo su propio umbral. Y la zona del cráter, medida contra 2025, está encendida en 2026 de un modo que
   ninguna combinación de días de 2025 ni de 2024 alcanza; se leyó como "acertar es barato" y puede ser la pluma diaria,
   o la nieve, o un depósito. Sólo una verdad independiente lo separa.

**Qué hacer primero** (§8): conseguir la verdad (planilla de 31 horas para las cámaras del OVDAS, ya lista; reportes
REAV/RAV de oct-nov 2025) y medir contra ella los detectores que ya existen, antes de construir otro.

## 2. Lo que se repitió sin probarse (Q1, síntesis de la orquestadora)

Cada supuesto con las pruebas que lo cargan y los hallazgos que lo documentan (IDs de los censos `c1` a `c4`).

### S-1. "Día sin VOLCAT (o sin REAV) = día sin pluma"

- Dónde se usó: controles y placebos de H13, H17, H22 a H27, H29, E2, β73, el detector del 17-11, S20c (pozo del 21-09
  al 21-10), S21e, S22a, S22b, y la mediana de 30 días del espejo S32b/S32c, que absorbe una pluma que está todos los
  días a la misma hora.
- Por qué falla: Nicolás dijo el 19-11 "muchos días con pulsos" y el 24-11 que Chillán tiene pluma todos los días desde
  julio de 2026 (cámaras del OVDAS). El reconocimiento formal sólo alcanzó a S20c y a la lista de STATUS.
- Efecto: sesgo hacia "sin señal". Si el control también tiene pluma, la diferencia se achica.
- Hallazgos: 101, 104, 208, 306, 312, 406, 408 (y 102: las falsas alarmas que hundieron al detector V2 del 17-11 caen en
  días con marcas de ceniza en el registro de eventos de VOLCAT, SOSPECHA a nivel de cuadro).

### S-2. "La huella de VOLCAT es donde está la pluma"

- Dónde se usó: H13, H17, H22, H26, H29 midieron dentro de la huella después de que H10 mostró que la huella no sigue
  al viento; S30b, S31a, S31c, S31e, S31h midieron posición contra una huella truncada a 10 km por definición de P.
- Por qué falla: la huella es un objeto seguido por VOLCAT (radio de 50 m/s, sin exigir señal, H28), no una medida de
  dónde hay ceniza. VOLCAT no dibuja en 20 de 30 días con pluma ni de noche.
- Hallazgos: 206, 303, 402, 413.

### S-3. "Oct-nov 2025 fue tranquilo, y su superficie se compara con la de 2026"

- Dónde se usó: base, umbral y falsa alarma de S23 a S27a, S29 a S32a; rótulo "esas noches no son pluma, 2025 fue
  tranquilo".
- Por qué es débil: descansa en la palabra de Nicolás (2024 sí se respaldó con un REAV). Y 2025 es el año de menos
  nieve en las cumbres (S31i). Una diferencia fija entre años basta para encender un detector medido contra 2025: un
  corrimiento de 0,2 K explica todo el exceso nocturno de la zona del cráter (30,7 % de cuadros bajo el umbral baja a
  3,9 %). Ese corrimiento puede ser pluma persistente, nieve, depósito o calibración: la cifra no distingue la causa.
- Hallazgos: 301, 305, 414, 415, 417. Ver la verificación de 301 en §9.

### S-4. "La pluma es ceniza típica que enfría contra la superficie"

- Dónde se usó: todos los controles positivos inyectan β 0,70; el poder se calcula restando una BTD constante a toda
  hora.
- Por qué falla: Nicolás describe "columnas de gas y ceniza"; con β cerca de 1 (vapor, SO2) la BTD casi no cambia
  (H23 lo midió: AUC 0,71 a 0,76). Y de noche la cumbre queda sólo 2,4 a 3,2 K más tibia que el aire a 4,5 km (de tarde
  8 a 14 K): una capa como la del 25-10 daría −0,23 a −0,31 K, bajo el umbral nocturno.
- Hallazgos: 207, 302.

### S-5. "Una sola cantidad basta: la diferencia 11 menos 12 µm, prueba por prueba"

- Dónde se usó: todos los detectores con fondo (C14 y C15 en los tres cubos, 2024, 2025 y 2026).
- Por qué falla: VOLCAT decide con varias bandas, contraste espacial, calor y seguimiento. Y cada prueba se juzgó sola:
  nueve resultados del lado ceniza (AUC 0,61 a 0,70, z hasta −2,44) nunca se juntaron con una regla escrita antes.
- Hallazgos: 202, 203, 214, 304, 411; barrido propio de canales (`sintesis/resultados/canales_por_carpeta_salida.txt`).

## 3. Lo que nunca se usó (Q2)

| Qué | Estado en el programa | Hallazgos |
|---|---|---|
| C08 y C09 (6,2 y 6,9 µm, vapor de agua) | ningún script | barrido propio |
| C12 (9,6 µm) | ningún script | barrido propio |
| C16 (13,3 µm, CO2) | sólo en `src/` como chequeo opcional de altura; nunca en detección | barrido propio, 108, 411 |
| C13 (10,3 µm) | una vez (Londres), donde separó mejor que C14; no se siguió | 214 |
| C11 (8,4 µm) | tres veces, nunca con criterio propio ni fondo de año tranquilo | 203 |
| C10 (7,3 µm) | β73 (19-11), inválida por controles con pluma (S20c) | C1 cierre β73 |
| 3,9 µm reflejado de día (NRAT) | una vez, en el paso 2 del 17-11, con controles en días con VOLCAT | 201 |
| C02 (0,5 km) contra un fondo del mismo día | nunca; S31f lo deja escrito como no probado | 407, 411 |
| GOES-18 como segunda vista (paralaje, altura) | sólo navegación en S21c | 411 |
| Fondo de ene a jun de 2026 (mismo año, sin pluma según Nicolás) | nunca | 409 |
| REAV/RAV de oct-nov 2025 | nunca | 305 |
| Cámaras del OVDAS como verdad de un detector | nunca (H24 usó REAV; ningún script lee cámaras) | 402; S33b abre la vía |
| Verdad fina (Landsat, Sentinel-2) contra los detectores con fondo de 2025 | nunca después de S22a | 303, 416 |
| Humedad (para el sesgo SE atribuido al foehn) | nunca medida | 309 |
| Emisividad de superficie climatológica, superficie nieve de día, β multicapa | nunca | 107, 108 |

## 4. Dónde VOLCAT hizo de verdad (Q3)

En el censo de 195 filas (conteo por palabra clave, `sintesis/resultados/conteo_censos.txt`), la columna "verdad"
menciona a VOLCAT en 81, al REAV en 10, al OVDAS en 9, a Landsat en 6, a Sentinel-2 en 4 y a las cámaras en 2 (estas
dos, como pedido, no como verdad usada). 86 filas tienen por meta reproducir a VOLCAT y 61 la pluma.

- **Legítimo**: reproducir a VOLCAT (H14, H16, H18 a H20c, H28, S31j, S32b, S32c). Esas pruebas se sostienen contra su
  propia vara (C2 VERIFICADO LIMPIO).
- **No legítimo**: concluir sobre la pluma desde el parecido con VOLCAT. Es el caso de S23 a S32a (detectores con fondo
  limpio juzgados por los cuadros P de VOLCAT) y de los "sin señal en la huella" (S-2).
- **Controles definidos por ausencia de VOLCAT**: S-1.

## 5. Pruebas sin poder y por qué (Q4)

Conteo por palabra clave en la columna de causa de los cuatro censos (una fila puede tener varias causas; orden de
magnitud, no cifra exacta): pocos días o eventos 49; controles contaminados 31; nubes 21; diseño que no puede ganar o
perder 12; pluma bajo la resolución 7; piso del nulo 5; dependencia entre cuadros 3.

Las tres primeras causas tienen un origen común: en oct-nov 2026 hay pluma todos los días, VOLCAT marca pocos días y las
tardes despejadas son escasas. Con VOLCAT como verdad siempre faltan días; con días sin VOLCAT como control siempre hay
contaminación. Una verdad propia (cámaras) resuelve las dos a la vez. Los diseños que no podían ganar: H13 (diferencias
entre cuadros cancelan una pluma persistente, 205), el espejo S32b/S32c (mediana de 30 días, 406), S29a (compuerta,
418), S27a D3 (no ve un corrimiento bajo el umbral, 301).

## 6. Decisiones de Nicolás que condicionan el camino (Q5)

| Decisión | Qué cierra | Qué se encontró |
|---|---|---|
| Sin VIIRS (13-09-2026, tomada para el dashboard) | la verdad térmica fina de tarde, que es cuando VOLCAT dibuja | se aplicó también a la investigación; la decisión del 24-11 la permitiría como comprobación (105) |
| Detecta sólo GOES; Landsat, Sentinel-2 y cámaras comprueban (24-11) | un detector híbrido | S31j y S32a recomiendan que el nacimiento venga de cámaras o REAV, lo que esta decisión excluye; ningún informe lo dijo (410) |
| Oct-nov 2025 tranquilo (24-11) | fija la base de S23 en adelante | sin respaldo instrumental (305, 414) |
| Catálogo RNVV (18-11) | Olca, Putana, Lautaro y otros | no traba ninguna vía de Chillán |
| Chillán tiene pluma todos los días (24-11) | invalida controles de 2026 | no se propagó a nueve pruebas H (208) |

Ninguna prueba violó una decisión.

## 7. Cierres que bajan

Tabla completa por período en cada `cN/CENSO.md` (sección de cierres). Los que apagan vías y quedan DÉBIL o SIN
EVIDENCIA según el auditor (la columna de verificación se llena en §9):

| Cierre | Dónde | Hallazgo | Verificación |
|---|---|---|---|
| Lista "no conviene repetir" (anomalía de fondo, β73, Londres, Test 3, CF y SO2, SECO, cambio entre cuadros) | `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:825-829` | 101 | §9 B2 |
| H1 canales solares "falsada" | `POR_QUE...:757` | 201 | §9 A5 |
| H5 8,4 µm "falsada" | `POR_QUE...:761` | 203 | sin verificar |
| H13 "lo temporal no rescata" | `temporal_h13/INFORME_H13.md:33-35` | 205 | sin verificar |
| H24 E8 "no sobrevive" | `h24_pulsos_reav/INFORME.md:36-41` | 204 | §9 B6 |
| H26 "este camino queda cerrado" | `h26_seguidor_volcat/INFORME.md:151` | 209 | sin verificar |
| S27a "DEPÓSITO NO", "no repetir depósito ni nieve" | `STATUS.md:1430, 1439` | 301, 314 | §9 A1, B5 |
| "El anillo marca la cordillera, no la pluma" | `STATUS.md:113, 173-174` | 403, 404 | §9 A4 |
| "Ni el IR de 2 km ni la luz reflejada separan: CONFIRMADO" | `STATUS.md:175-176` | 407 | §9 B5 |
| "No insistir con nacimientos por BTD a 2 km" | S31j:196-198 | 405 | sin verificar |
| "Cerrar nacimiento por IR de 2 km", "no reproponer espejos de BTD 2 km" | S32b:133, S32c:112-113, memoria | 402, 406 | §9 B3 |
| "La firma junto al cráter no separa la pluma del resto del día" | S32a:65-66 | 401 | §9 A3 |

## 8. Vías priorizadas, con su costo

Orden por cuánto deciden y cuánto cuestan. Ninguna se hace sin criterio escrito y empujado antes de medir.

| # | Vía | Qué decide | Costo | Depende de |
|---|---|---|---|---|
| 1 | **Planilla de 31 horas para las cámaras del OVDAS** (S33b, lista) | si la unión S26a ve pluma que VOLCAT no dibuja, y si VOLCAT acierta | 2 a 4 horas de un observador del OVDAS; cero cómputo | Nicolás la entrega |
| 2 | **REAV/RAV de oct-nov 2025 de Chillán** | si 2025 sirve de fondo tranquilo (S-3) | una búsqueda de Nicolás o en el archivo del RNVV | Nicolás |
| 3 | **Medir los detectores ya hechos (anillo S23b, zona S25a, unión S26a) contra la verdad fina** (4 cuadros Landsat/Sentinel-2 del 25-10 y 08-11, más Sentinel-2C del 25-11) | si el fondo de 2025 marca la pluma donde la verdad fina dice que está | una sesión corta; cubos ya en D:, sin descargas | nada |
| 4 | **Separar pluma de nieve en el corrimiento de 2026** (Sentinel-2 NDSI de la cumbre en 2025 y 2026; fondo de ene a jun de 2026 como tercer punto) | si el "encendido todo el día" de 2026 es superficie o pluma (301, 401) | una sesión; Sentinel-2 por Planetary Computer (sin credenciales) y L1b C14/C15 de 2026 (unos GB) | disco en D: |
| 5 | **Correo v7 a Pavolonis** (borrador listo, sin enviar) | lista de volcanes activos, si la vía pluma acepta gas, si funciona de noche, qué es la "time trend" | Nicolás lo revisa y envía | Nicolás |
| 6 | **Detector multibanda con fondo de 2025**: 7,3, 8,4, 10,3, 11,2, 12,3 y 13,3 µm (tri-espectral más β 12/11 y 8,4/11), de día, juzgado contra la verdad de las vías 1 y 3 | si otra banda separa lo que la 11 menos 12 no separa (S-5) | 2 o 3 sesiones; bajar 4 bandas más de oct-nov 2025 y 2026 en el sub-bloque de Chillán (del orden de 10 a 20 GB; medir antes) | vías 1 y 3 para juzgar; disco |
| 7 | **3,9 µm reflejado de día (NRAT) en el nacimiento**, con controles de 2025 | la vía H1 que quedó SIN PROBAR (201) | una sesión; C07 y C02 de 2025 y 2026 | vía 1 para juzgar |
| 8 | **Juntar las señales débiles** (202) con una regla escrita antes, por día y con dependencia declarada | si la firma de 0,1 a 0,4 K es sistemática | una sesión de lectura de resultados guardados | nada |
| 9 | **Clasificador que imite a VOLCAT con todas las bandas IR, aprendido en otros volcanes** | si se puede copiar la política de VOLCAT | alto: varias sesiones, más cosecha | Bajo esta auditoría no se recomienda antes de la vía 5: S32b indica que VOLCAT decide por volcán (lista activa), así que un clasificador aprendería la lista y no la física |
| 10 | **Propagar las rebajas de cierre** a STATUS y memorias (§7) | que la próxima sesión no herede negativos que no lo son | una hora | verificación de §9 |

**Lo que no se recomienda**: otro espejo de VOLCAT con BTD a 2 km; otra prueba juzgada sólo contra los cuadros P de
VOLCAT; detectores nocturnos por BTD (S-4: de noche la firma física queda bajo el umbral).

## 9. Verificación

(Se completa con los informes de los verificadores V1 y V2.)

## 10. Lo hecho en S33 además de la auditoría

- **Lista de horas para el OVDAS (S33b)**: criterio `384b343`, empujado antes de sortear; 31 horas (A 10, B 9, C 12),
  planilla ciega `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s33-auditoria-1d44bf\docs\own_volcat\s33b_lista_ovdas\PLANILLA_OVDAS.csv`,
  clave sellada por SHA-256 en `s33b_lista_ovdas/resultados/sorteo.json`. Contado antes: de día la unión casi no
  dispara con VOLCAT vacío (39 cuadros en 10 días); la mayoría de sus disparos son nocturnos.
- **Correo v7 a Pavolonis** (sólo borrador):
  `C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_3992a8e0-3367-4685-a58d-e87e60919b7b\Correo_VOLCAT_Pavolonis_v7.md`.
- **Cosecha VOLCAT** de Sabancaya, Reventador y Fuego desde el 14-11 (antes de que SSEC los borre hacia el 14-12), en
  `D:\goes_notas\s32\s32b\volcat\` con el script de S32b (estado en §11).

## 11. Archivos

- Plan: `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s33-auditoria-1d44bf\docs\own_volcat\s33_auditoria\PLAN.md`
- Censos: `...\s33_auditoria\c1\CENSO.md` a `...\c4\CENSO.md` y sus `censo.csv`; scripts de lectura en `cN\scripts\`.
- Verificación: `...\s33_auditoria\verificacion\V1.md` y `V2.md`.
- Síntesis: `...\s33_auditoria\sintesis\` (barrido de canales y conteo de censos).
- Hallazgos en tabla: `...\s33_auditoria\hallazgos.csv`.
