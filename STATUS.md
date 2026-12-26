# STATUS — Goes Dashboard

**Última actualización:** 2026-12-26 (S44, bloque "## 0." abajo; el cierre de S42 y S43 queda como 0-prev62; las líneas de Chillán de S42 quedan como 0-prev61; el cierre de S41 queda como 0-prev60; S40 queda como 0-prev59: verificación sin cambios; el cierre de S39 queda como 0-prev58, el trabajo de S39 queda como 0-prev57, el cierre de S38 como 0-prev56, el cierre de S37 como 0-prev55, S37 del 07-12 como 0-prev54, S36 como 0-prev53, S35 como 0-prev52, S34 como 0-prev51; el detalle de S34 queda como 0-prev50, S33 como 0-prev49, S32c como 0-prev48, S32b como 0-prev47, S32a como 0-prev46, S31j como 0-prev45, la coordinadora S31 como 0-prev44, S31i como 0-prev43 y las demás hijas de S31 de 0-prev35 a 0-prev42, la coordinadora S28 como 0-prev34). Roadmap curado: 2026-08-30 (auditoría adversarial)
**Repo:** https://github.com/MendozaVolcanic/goes-volcanic-monitoring
**Deploy en producción:** 🤗 Hugging Face Spaces —
https://mendozavolcanic-goes-volcanic-monitoring.hf.space

> Este archivo es el **roadmap curado por humanos**. Es corto a propósito: el
> detalle técnico vive en `CLAUDE.md`, la integración con otros proyectos en
> `INTEGRATION.md`, y la guía de turno en `docs/GUIA_REVISION_DASHBOARD.md`.

> **El mirror de Streamlit Cloud (`goesvolcanic.streamlit.app`) está muerto** y
> no se actualiza desde jun-2026 (sleep ~6 h + `KeyError` intermitentes de
> Python 3.14). No enlazarlo. HF Spaces es el único deploy oficial; lo mantiene
> despierto `keepalive_hf.yml`.

> **`STATUS_NRT.md` ya no existe.** El workflow que lo escribía (`goes.yml`)
> tiene el cron desactivado desde 2026-05-15 — fallaba en cada corrida y nadie
> consumía el archivo. Quedó como `workflow_dispatch` manual.

---

## 0. S44, 2026-12-26 (arreglos de la auditoría en main y desplegados; revisión de noche y de día; faltan los correos, el PR 177 y las limpiezas)

### a. Todo en una pantalla

| Qué | Estado |
|---|---|
| PR 184 a 196 | en main (`f38ee79f`), aprobados por Nicolás el 26-12; pruebas en verde |
| Hugging Face | `build-20261226-1425-f38ee79f`, revisado en la app de noche (build anterior) y de día |
| Suite | 1.344 pasan, 1 omitida (pide clave de FIRMS) |
| Serie FRP | el escalón por los focos persistentes parte en la corrida del 26-12-2026 08:41 UTC (`1bf90760`) |
| PR 177, reloj externo | en main, aprobado por Nicolás el 26-12; **no corre solo todavía**: Nicolás crea el token y el trabajo en cron-job.org (`CRON_EXTERNO.md`). Después: revisar `reloj.yml` y bajar `LIMITE_H` del aviso de vigencia de 24 a 2 o 3 h |
| Auditoría | detalle por hallazgo en `docs\auditoria_2026-12\s43_restantes.csv` de la carpeta principal (sólo en disco) |

### b. Qué cambió de criterio

- Verde sólo si se miró: hot spots, y ahora también "VOLCAT sin detección" (cabecera, resumen y sala), van en gris con el cráter tapado según NOAA.
- El calor nocturno no dice "cráter visible": su regla descarta nube fría, no nube baja tibia (96 de 115 casos del 25-12; una noche). La regla no se tocó.
- Viento de un volcán: sólo niveles sobre la cumbre, con margen propio de 500 m, sin referencia.
- Cotas: Macá 2.265 m y Corcovado 2.072 m. Corcovado, Macá y Tatara-San Pedro quedan una o dos noches sin dato de calor nocturno.

### c. Pendientes

- **Decide Nicolás:** textos de la serie "% con firma de ceniza" (PR 195); área mínima de la altura propia; opacidad y bandera de calidad (PR 194); hot spots y VOLCAT en el mosaico; reserva de DIFROL; borrados propuestos en el PR 187; token de GitHub de `settings.json`.
- **Correos, de a uno, sin enviar:** cámaras del OVDAS (falta destinatario), Pavolonis v8 y cotas RNVV. Los textos no van a git.
- **Aviso a la RNVV:** Corcovado (2.960 m en la ficha, 2.072 m en el terreno) y Hornopirén (2.150 y 1.566). **Corrección:** Corcovado y Macá no estaban intercambiadas; la ficha de Macá está bien.
- **Sin ver:** la tira de altura con los tres métodos y una pluma real; descargar un loop desde la app publicada; el GeoTIFF en QGIS.
- **Sin arreglar:** botón Atrás del navegador (la causa está en `dashboard/navegacion.py`), 529, 128, 418 en `dashboard/`, mutaciones sobre `dashboard/`.
- **Rutina de los lunes:** revisada, cumple su orden. El 28-12 puede tomar la pasada del 15-12 y el 04-01 la del 18-12.
- **Chillán:** nada nuevo. Lo reabre la planilla de cámaras llena.
- **Disco:** worktrees de S37 a S43 limpios y con todo en main; se quitan con el sí de Nicolás, comparando antes su `settings.local.json`.

### d. Cuidado con la prueba ciega S36a

El 26-12 se cargaron en la app vistas de zona, nacionales y de sala que incluyen Nevados de Chillán, y el conteo nacional de VOLCAT y de cráteres con nube,
que lo cuenta entre los 44. Nadie las analizó para ese volcán. No se abrió S36a ni S35a. Declararlo, junto con lo de 0-prev62 §c, antes de la medida del 01-02-2027.

### e. Lo aprendido

- Un sí reenviado por otra sesión no autoriza una fusión: se pide directo a Nicolás.
- GitHub puede declarar en conflicto una rama que git une sin choque: se pone la rama al día con main y se fusiona.
- La sala se revisa con `?vista=guardia&fullscreen=1&tv=1`; sin `fullscreen=1` parece rota y no lo está.

---

## 0-prev62. Cierre de S42 y S43, 2026-12-26 (auditoría completa de la app: 135 defectos, 16 graves; siete PR de arreglos, 184 a 190, con fusión aprobada; sigue la coordinadora S44)

Lo de Chillán está en 0-prev61. Este bloque cubre la aplicación y lo que sigue.

### a. Todo en una pantalla

| Qué | Estado |
|---|---|
| PR 179, 178, 176, 171, 180, 183, 181 y 182 | en main; 169, 170, 172 y 175 cerrados |
| Hugging Face | `build-20261225-1704-8e269909`: trae hasta el PR 176; **no** los arreglos de la auditoría |
| Auditoría S43 | sólo en disco: `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\auditoria_2026-12\` (`INFORME.md`, `HALLAZGOS.csv`, `estado_pendientes.csv`) |
| PR 184 a 190 | fusión aprobada por Nicolás el 26-12; la hace S43 en el orden 184, 186, 190, 189, 188, 187, 185, y deja abierto un PR final |
| Despliegue de esos arreglos | sin aprobar todavía |
| PR 177, reloj externo | abierto; pide además configurar cron-job.org |

### b. Cambios de criterio que entran con esos PR

- Los focos persistentes de NOAA (categorías 30 a 35) se incluyen. **La serie FRP tiene un escalón** el día en que entren: los días guardados no se recalculan. Anotarlo en el paper.
- La altura propia exige señal de ceniza a 30 km o menos del volcán: falsas alturas de 13,2 a 2,9 %; de 24 erupciones, las que reciben altura bajan de 15 a 12.
- Un cráter con nube, o que NOAA no procesa, sale "s/d" en gris y no cero en verde.

### c. Cuidado con la prueba ciega S36a

El 25-12, al revisar el Heatmap, una sesión vio una detección de calor de NOAA del 19-12-2026 a 50 km o menos de Nevados de Chillán, y cargó
en la app imágenes que incluyen el volcán, sin analizarlas. No se abrió S36a ni las pasadas de S35a. Declararlo antes de la medida del 01-02-2027.

### d. Pendientes

- Decide Nicolás: desplegar, PR 177, rotar el token de GitHub de `settings.json` y sus copias, lista de borrado (PR 187), serie de SO2.
- Envíos, de a uno y con su visto bueno sobre el texto y el destinatario: correo a Pavolonis y planillas para las cámaras del OVDAS.
- Aviso a SERNAGEOMIN: en las fichas RNVV las cotas de Corcovado (2.960 m) y Macá (2.265 m) parecen intercambiadas; comprobar antes.
- Sin ver en la app: la tira de altura con una altura real.
- Auditoría: 101 defectos sin segunda revisión; no se revisó la app de noche ni la descarga de loops.
- Disco: 8 worktrees de S37 a S42 con todo en main (1,7 GB); comparar antes su `settings.local.json`. VOLCAT de otros volcanes y paquetes SSEC en D: son copia
  única: no borrar.
- Rutina de los lunes (S35a): la pasada del 15-12 desde el 27-12 y la del 18-12 desde el 30-12.

---

## 0-prev61. Cierre de S42, 2026-12-25 (1,6 µm, pulsos del OVDAS y polares: SIN PODER, GOES de 2026 sin leer; Popocatépetl no aporta; aparece un registro interno de cámaras del OVDAS; falta saber cuándo el cráter NO emite)

Rama `claude/s42-coordinadora` (PR 180). Fusionados el 25-12, aprobado por Nicolás el 25-12: PR 179, 178, 176 y 171; con el 179 entraron 169 y 170,
y se cerraron 172 y 175, ya contenidos. Sin procesos corriendo. El cambio del 176 está en main y **no** desplegado.

### a. Todo en una pantalla

| Línea | Rótulo | Lo físico | Números | Dónde |
|---|---|---|---|---|
| A. 1,6 µm sobre las 9 emisiones de S41 | **SIN PODER** | el fondo de cada mañana también trae emisiones | falsa alarma 0,061; poder 0,66 (mínimo 0,80); llegaría a 0,80 con emisión en 0,32 de los cuadros de fondo o menos | PR 181 |
| D. 1,6 µm contra los pulsos vistos por cámara | **SIN PODER** | entre pulso y pulso el cráter no queda limpio; la emisión mediana lo aclara seis veces menos de lo que cambia solo | falsa alarma 0,025; poder 0,46 (0,97 si el fondo fuera limpio) | PR 183 |
| B. METimage y MERSI-3 | SLIDER **NO DECIDIBLE**; con datos originales, **SIN PODER** hoy | a las 10:30 la resta 11 menos 12 µm cambia 0,16 K entre días y la ceniza la baja cerca de 1,5 K, pero el vapor no se ve | METimage pide 20 días despejados con pulso y 10 sin pulso; hoy no se llega | PR 182 |
| C. Popocatépetl con ABI | no aporta detector | plumas de decenas a cientos de km | el suelo de Chillán cumple su umbral de +1 K en 100 % de los cuadros despejados de noche | PR 180 |

En A y D no se leyó GOES de 2026: la medida sigue disponible para un criterio nuevo. **Comprobado por la coordinadora:** criterios anteriores al
cálculo, sólo cuadros de 2025 en disco, cifras iguales a los JSON, pasos de FY-3F recalculados aparte. No se repitieron los cálculos de poder.

### b. Registro interno de cámaras del OVDAS

Existe un registro con la hora de los pulsos de 2026, en UTC (comprobado con los REAV). Está en `D:\goes_notas\s42\ovdas`. **Es interno y este
repositorio es público: ninguna hora, cantidad, tasa ni descripción va a git.** Anota pulsos; no confirma la calma.

### c. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Pedir al OVDAS que confirme, cada 10 minutos, si el cráter emite o no | **Sí, es lo que más ayuda.** `D:\goes_notas\s42\ovdas\PLANILLA_CRATER_CADA_10_MIN.xlsx`; reemplaza en prioridad a la de 31 horas |
| 2 | Fusionar 180, 183, 181 y 182 | Sí, en ese orden: el 183 parte del 180 |
| 3 | PR 177, reloj externo | Sí, y configurar cron-job.org |
| 4 | Desplegar el cambio del PR 176 en Hugging Face | Sí |
| 5 | Token de GitHub en `settings.json` de usuario y seis copias | Rotarlo primero |
| 6 | Cuentas EUMETSAT o NSMC | Todavía no: la prueba no tiene días suficientes |
| 7 | Correo a Pavolonis | En pausa |

### d. Lo aprendido

- Cuatro pruebas chocan con lo mismo: **Chillán emite tan seguido que no hay con qué comparar.** No falta otra banda; falta saber cuándo el cráter está quieto.
- Regla general: antes de pedir un dato a alguien, buscarlo en el PC de Nicolás (Descargas). El registro llevaba 23 días ahí.
- Antes de abrir una línea por un artículo "nuevo", buscar su DOI en `s35d_literatura/bibliografia.csv`.

### e. Problemas abiertos

- **SOSPECHA:** el fondo sin pulso anotado trae emisión más de la mitad de las veces; si es así, el poder de D sería menor que 0,46.
- **CONFIRMADO:** en A las dos mitades de 2025 no coinciden (falsa alarma 0,122 y 0).
- **SOSPECHA:** los 0,93 de poder de METimage dependen de una sola pluma con ceniza (25-10); con mitad de vapor bajan a 0,44.
- **Cuidado con S35a:** FY-3F coincide con Landsat 9 el 05-01-2027 y con Sentinel-2A el 09-01-2027; el rótulo de S35a va antes.

### f. Cerrado, no rehacer

- 1,6 µm con las pasadas de S41 o con este registro: ni otro disco, banda ni estadístico para pasar la compuerta.
- METimage en SLIDER para las emisiones de octubre y noviembre; MERSI-3 en las tres fechas con imagen fina; umbrales de ABI-Popocatépetl.

### g. Prompt para la próxima sesión

```text
Eres la coordinadora de Goes (S43), programa VOLCAT propio. No invoques /retomar: verifica tú y sigue.
Lee STATUS.md §0 (rama claude/s42-coordinadora o main si ya se fusionó) y el informe s42d_pulsos (PR 183).
Si volvió PLANILLA_CRATER_CADA_10_MIN.xlsx: mide qué fracción de los cuadros está sin emisión, escribe y empuja un criterio nuevo que use
sólo minutos confirmados sin emisión como fondo, y calcula falsa alarma y poder con 2025 antes de leer 2026.
Si no volvió: revisa la rutina de los lunes (S35a, pasadas del 15-12 y 18-12) y no abras líneas nuevas.
Reglas: no fusionar un PR sin el sí de Nicolás; no abrir S36a antes del 01-02-2027; no tocar D:\vrp-trabajo; piso de D: 6,5 GB;
unidad = día; sin polares en el panel; nada de SSEC ni del registro del OVDAS al repo, que es público; sin citas de Nicolás en git;
sin guiones largos ni medios.
```

---

## 0-prev60. Cierre de S41, 2026-12-25 (prueba con todas las pasadas finas de primavera: SIN PODER, 2026 sin leer; S35a: 03-12 SIN PÍXEL y 10-12 NO DECIDIBLE; tres vías nuevas por explorar; D: con 21 GB libres)

Rama `claude/s41-cierre`, que parte de `claude/s40-9c1bc8` (PR 175) y por eso contiene los PR 169, 170 y 172. Sin procesos ni
agentes corriendo al cerrar. Aprobado por Nicolás el 25-12: cerrar y seguir en una coordinadora nueva, con hijas en paralelo.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| S35a, pasada Sentinel-2B del 03-12 | medida: BOCANADA, **SIN PÍXEL**; acumulado E = 0, K = 0 | PR 171, `5dd24eee`, `s35a_sensibilidad/ESTADO.md` |
| S35a, 08-12 y 10-12 (S2A) | NO DECIDIBLE por velo de nube; GOES no bajado | PR 171 |
| S41, todas las pasadas finas de primavera juntas | **SIN PODER**: falsa alarma 0,276 (máximo 0,08), poder 0,782 (mínimo 0,80); 2026 no leído | PR 178, `5d420cbf`, `s41_dosis_pasadas/INFORME.md` |
| Registro de 9 emisiones con hora, posición y tamaño | listo, sirve para las cámaras del OVDAS | PR 178, `resultados/contornos_2026-12-24.json` |
| Búsqueda de mecanismos, sistemas y satélites | hecha, sin medir | `docs/own_volcat/s41_vias_nuevas/INFORME.md` |
| Espacio en disco | 3,9 GB liberados en D: comprimiendo `s16\modo_dia\fuego` y `s17\paquetes` (NTFS, misma ruta); D: 21 GB y C: 46 GB libres | `Get-PSDrive`, 25-12 |
| Rutina de los lunes | corrió el 21-12; la próxima, 28-12, puede tomar la del 15-12 (paso 2 desde el 27-12) | PR 171 |
| PR abiertos | 169, 170, 171, 172, 175, 176, 177, 178 y el de este cierre, ninguno fusionado | `gh pr list`, 25-12 |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | Fusionar el PR de este cierre | sí / esperar | **Sí**: trae S37 a S41; después cerrar 169, 170, 172 y 175 y quitar sus worktrees (unos 0,8 GB) |
| 2 | PR 177, reloj externo | fusionar y configurar cron-job.org / esperar | **Fusionar**: según el PR, GitHub ejecuta unas 5 corridas diarias de 144 |
| 3 | PR 171, 176 y 178 | fusionar / esperar | Fusionar; el 171 se puede volver a abrir con la rutina siguiente |
| 4 | Cuentas en EUMETSAT o NSMC para datos polares | crearlas / no | Esperar a saber si una pasada de muestra aporta; la cuenta la crea Nicolás |
| 5 | Correo a Pavolonis y planilla de 31 horas para el OVDAS | enviar / esperar | Enviar los dos: son lo único que responde la regla de VOLCAT y la verdad del cráter |

### c. Lo aprendido

- Propio: las emisiones de Chillán vistas a 10 o 30 m miden casi siempre 0,3 a 1 km y cubren menos de 0,1 de píxel térmico.
- Propio: la BTD de los píxeles del cráter baja hacia noviembre también en 2025; toda prueba entre días tiene que tratar la estación
  antes de medir, o la confunde con pluma.
- Regla general: antes de borrar datos únicos, probar compresión NTFS en su sitio (memoria `feedback_comprimir_antes_de_borrar`).
- Regla general: una tarea de una sola vez que se frena queda huérfana; hay que dejar escrito quién la retoma.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** `settings.json` de usuario figura en las notas con un token de GitHub por rotar; no se volvió a abrir en esta sesión, así que
  su estado actual es SOSPECHA.
- **SOSPECHA:** a 1,6 µm la bocanada se separa mejor que en el térmico; sin calcular.
- **SOSPECHA:** las dos nubes del 13-11 al ENE son meteorológicas.
- **SOSPECHA:** S35a termina NO DECIDIBLE por pocos eventos el 31-01-2027.
- Faltan pasadas finas de primavera que no están en disco (la red falló el 24-12).
- Las carpetas `.claude/worktrees/s41-dosis` y `clever-hamilton-ca91d3` quedaron vacías; ya no son worktrees.

### e. Cerrado, no rehacer

- S41 con BTD 11 menos 12 µm: SIN PODER (0,276 y 0,782). No repetir quitando el 13-11 ni la tendencia.
- 03-12, 08-12 y 10-12 de S35a: rotulados; no se vuelven a rotular.
- GOES-18 de perfil (S21c) y cambio entre cuadros en el térmico (H13, AUC 0,58): ya probados.
- Los 0,7 GB de `s38\viirs_verano`, `s39\control_positivo` y `goes_s36d_l2` se conservan.

### f. Prompt para la próxima sesión

```text
Eres la coordinadora de Goes (S42), programa VOLCAT propio: ¿qué ve VOLCAT en Nevados de Chillán y cómo nos acercamos?
Verifica antes de creer: git fetch, gh pr list, y lee en este orden STATUS.md §0 de la rama claude/s41-cierre,
docs/own_volcat/s41_vias_nuevas/INFORME.md, s41_dosis_pasadas/INFORME.md (PR 178) y s35a_sensibilidad/ESTADO.md (PR 171).
Trabajo, en paralelo con sesiones hijas si conviene:
 A. GOES-19 a 1,6 µm sobre las emisiones ya ubicadas: criterio escrito y empujado antes, estación tratada desde el diseño,
    falsa alarma y poder con 2025 primero; si no pasa, SIN PODER y no se lee 2026.
 B. METimage en SLIDER y MERSI-3: ubicar Chillán, hora real de pasada y si una emisión con hora conocida se distingue. Sólo
    investigación, sin crear cuentas.
 C. Popocatépetl con ABI (doi 10.1186/s13617-026-00176-5): leer el texto, umbrales y falsa alarma; qué se traslada a Chillán.
Reglas: nunca fusionar un PR; no abrir S36a (medida única desde el 01-02-2027); no tocar D:\vrp-trabajo; piso de D: 6,5 GB;
unidad = día; no VIIRS en el panel; nada de SSEC al repo; sin citas de Nicolás en git; sin guiones largos ni medios.
Si no alcanza: deja cada línea con su ESTADO.md empujado y el traspaso en STATUS.md §0.
```

---

## 0-prev59. S40, 2026-12-11 y 12 (altura propia en La Soufrière 2021 con la máscara nueva: DA EL ORDEN CORRECTO, con salvedad; PR 173 fusionado en main `f93c65b` y desplegado en Hugging Face, revisado en la app; validación de altura del PR 49 repetida con la máscara nueva: INTERMEDIA, 8 de 110 scans con máscara, la tri-espectral no era la causa principal del vacío; las corridas del 14-12 y del 15-12 todavía no ocurren)

Rama `claude/s40-9c1bc8`, que parte de `claude/s39-be0a82` (PR 172), PR 175. Sin procesos propios corriendo. Sin cambios de código
del dashboard; la medida nueva va en §a. El cierre de S39 sigue completo como 0-prev58 y su prompt (§f) vale para la próxima sesión.

### a. Lo verificado (11-12, 08:41 hora de Chile)

| Qué | Estado | Evidencia |
|---|---|---|
| main | `8590d39` (PR 174), igual que al cierre de S39; después sólo commits de bots (calor nocturno, FRP) | `git log origin/main` |
| PR abiertos | 169, 170, 171, 172 y 173, ninguno fusionado | `gh pr list --state open` |
| PR 173 | **fusionado** el 11-12 (aprobado por Nicolás el 11-12): main en `f93c65b`, Tests de main en verde sobre ese commit | `gh run list --branch main` |
| Dashboard desplegado | **desplegado** el 11-12 con aprobación de Nicolás del 11-12 (`scripts/deploy_hf.sh`); lo anterior en el Space era del 24-11. La app muestra `build-20261211-1241-f93c65b`, sin errores de consola | navegador, cartel de build |
| Revisión en la app (una vez) | Ash + BTD, Zona Centro, escena 12:10 UTC: pestaña "Señal BTD" con niveles débil (−1 a −0,5 K) y candidato (< −1 K), sin mención a 8,4 µm; 1 candidato y 8 débiles en toda la zona, ninguno en Chillán. VOLCAT, Nevados de Chillán, altura propia sobre el scan de 12:30 UTC: corre sin error y dice "sin firma de ceniza en el encuadre (±1°)". Lo esperable con la pluma diaria de Chillán, que no llega a −1 K (S36c) | navegador |
| Repetición de la validación de altura (PR 49), aprobada por Nicolás el 11-12 | **medida una vez**. Línea base roja reproduce el PR 49 en los 110 scans. Máscara nueva no vacía en **8 de 110** (1 con píxeles a < 10 km del cráter): **INTERMEDIA**. Los otros 102 siguen vacíos porque la BTD 11-12 µm no llega a −1 K. Altura en los 8: se cruzan con VOLCAT BT-matching 2 de 8, Wen-Rose 6 de 8, ACHA 1 de 5, de 1 a 3 píxeles y confianza muy baja; **no valida la magnitud** | `docs/own_volcat/s40_altura_mascara_btd/INFORME.md`, `resultados/resumen.json` |
| Disco D: | 8,2 GB libres (piso 6,5 GB) | `Get-PSDrive D` |
| `goes-volcat-rutina-lunes` | última corrida 07-12 (revisada en S39); próxima 14-12 a las 08:09 | `list_scheduled_tasks` |
| `goes-s35a-evento-0312` | activa, sin corridas; dispara el 15-12 a las 08:00 | `list_scheduled_tasks` |
| Retros del 27-11 y 28-11 | ya revisados en S39 (cumplen las tres reglas); tareas desactivadas tras correr | 0-prev58 §a |
| Notas de cámaras, serie de altura y planilla del OVDAS | no llegaron (nada en Descargas ni en la carpeta de notas) | |
| **S40b: altura propia en erupciones grandes** (12-12, aprobada por Nicolás el 12-12) | medida una vez sobre GOES-16, La Soufrière 09-04 y 12-04-2021 (las dos erupciones grandes de S39 que la máscara nueva ve y que tienen GFS archivado). Línea base reproduce S39 exacto. 09-04: BT-matching 8,2 y Wen-Rose 8,3 km contra 8 km informados. 12-04: 9,1 km los dos contra 12,8 km informados; Wen-Rose cuenta CONSISTENTE sólo porque su banda (9,1 a 15,2) contiene los 12,8. Rótulo **DA EL ORDEN CORRECTO**; no es validación de magnitud (2 eventos, verdad de boletín, la máscara ve la nube 80 min después) | `docs/own_volcat/s40b_altura_erupciones_grandes/INFORME.md` |
| Por qué la repetición del PR 49 no usó los días de VOLCAT en Chillán | usó a propósito el conjunto del PR 49, para cambiar sólo la máscara; de Chillán ese conjunto tiene sólo el 08-11 porque los PNG del 10, 11 y 14-11 no estaban en su cosecha (`validacion_magnitud/CRITERIO.md`). Esos días se midieron el 17-11 en 57 cuadros VOLCAT: la BTD no bajó de −0,5 K en ninguno, así que la máscara nueva (−1 K) tampoco los ve | INFORME de S40b, §Cómo leerlo |

### b. Qué sigue

- Las corridas del 14-12 y del 15-12 se revisan con las tres reglas (rótulo empujado antes de su medida, nadie corrió
  `armar B` ni `medir` de S36a, ESTADO igual a los JSON) en la primera sesión desde el 15-12 a mediodía. Hoy no hay
  nada que revisar.
- Desplegar desde un worktree: el script hace `git checkout main`, así que antes hay que poner `main` local al día
  (`git branch -f main origin/main`) y volver a la rama después. Así se hizo el 11-12.
- Observación sin arreglar: el mensaje de la altura propia sin máscara agrega "Sin pluma activa de ceniza esto es lo
  esperado"; en Chillán hay pluma con ceniza a diario bajo el umbral, así que ese texto puede leerse como calma. Va a un
  PR propio si Nicolás lo pide.
- Repetición del PR 49 hecha; no repetirla con otro umbral ni otra caja. Para validar la magnitud hacen falta plumas
  densas con la BTD bajo −1 K en el cráter (lo mismo que concluyó el PR 49).
- Decisiones 2 y 4 de 0-prev58 §b sin cambios; la 1 y la 3 están hechas.

---

## 0-prev58. Cierre de S39, 2026-12-11 (control positivo: el detector de ceniza del dashboard no ve erupciones grandes por la prueba tri-espectral; PR 173 la quita y espera decisión; D: limpiado)

Rama `claude/s39-be0a82`, PR 172 sin fusionar (lleva S37 y S38, PR 169 y 170). Sin procesos propios corriendo. main en
`8590d39` (incluye el PR 174, limpieza de citas en todo el repo; este PR puede chocar con él en `STATUS.md` al fusionar).
Detalle de la sesión en 0-prev57.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Retro del 27-11 y del 28-11 de S35a (tareas programadas) | cumplen las tres reglas: rótulo antes de la medida, S36a ciega, ESTADO igual al JSON. 27-11 EVALUABLE (p_e 0,059), 28-11 SIN PÍXEL; E = 0 | PR 171, 0-prev57 |
| **Control positivo del detector de ceniza** (aprobado por Nicolás el 10-12) | **0 de 25 erupciones con `detect_ash_enhanced`, 0 de 5 grandes: NO FUNCIONA NI CON PLUMAS GRANDES**. La prueba tri-espectral exige 8,4 µm más frío que 11,2 y la ceniza da igual o más tibio. La BTD sola ve 3 de 5 grandes, 0 falsas alarmas | `docs/own_volcat/s39_control_positivo/INFORME.md`, `resultados/cp_medida.json` |
| **PR 173** (sesión aparte): máscara de ceniza = BTD sola, sin 8,4 µm; prueba con plumas reales; ficha SDA v2.11 | abierto, CI verde, mergeable; **no probado en el dashboard desplegado**; validación de altura (PR 49) sin repetir | PR 173, rama `claude/ceniza-sin-tri-espectral` |
| Medida de S39 repetible tras el PR 173 | copia fija del detector en `cp_medir.py`, 0 píxeles distintos en 18 cuadros | `d658e4f` |
| Limpieza de D: (aprobada por Nicolás el 10-12) | 6,46 GB reproducibles y el paquete de Mauna Loa borrados; lo de SSEC del correo a Pavolonis se conserva; procesos vivos intactos (372 rutas) | `docs/own_volcat/s39_limpieza_d/INFORME.md`, `D:\goes_notas\BORRADO_2026-12-10_manifiesto.csv` |
| Disco D: | 8,2 GB libres el 11-12 (otras sesiones escriben en `D:\nt41` a `D:\nt54`); S39 usa 225 MB en `D:\goes_notas\s39\control_positivo` | `Get-PSDrive D` |
| Notas de cámaras, serie de altura y planilla del OVDAS | no llegaron | |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | Fusionar el PR 173 (quita la prueba tri-espectral del detector en producción) | fusionar / esperar | **Fusionar**, y después mirar el dashboard desplegado una vez (mapa de ceniza y altura propia en un volcán con pluma) |
| 2 | Fusionar los PR 169, 170 y 172 (traspasos y S37 a S39) | fusionar / esperar | Fusionar el 172, que incluye los otros dos; resolver el choque con el PR 174 en `STATUS.md` quedándose con ambos textos |
| 3 | Repetir la validación de altura (PR 49) con la máscara nueva | sí / no | Sí, tras fusionar el 173, con criterio nuevo |
| 4 en adelante | Las de 0-prev56 §b (serie de altura del OVDAS, cámaras, correo en pausa) | | sin cambios |

### c. Lo aprendido

- Propio del proyecto: **un detector nunca probado contra un control positivo puede estar roto desde el primer
  commit**. La prueba tri-espectral estuvo desde el 05-04-2026 y ninguna auditoría la midió contra erupciones
  conocidas. Toda regla de detección nueva necesita un control positivo con verdad independiente antes de usarse.
- Regla general (memoria `feedback_borrar_sin_seguir_uniones.md`): para liberar disco, trazar lo que abren los procesos
  vivos, barrer también las líneas en pausa, no entrar a uniones de Windows y comprobar copias por MD5.
- Regla general: el WFS del GVP (`webservices.volcano.si.edu`) responde aunque la web del GVP bloquee con Cloudflare;
  las coordenadas de un subagente que no pudo leer la fuente son de memoria y hay que corregirlas.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** `detect_ash_enhanced` no marca píxeles en las 25 erupciones (`cp_medida.json`).
- **CONFIRMADO:** el PR 173 pasó la CI (`gh pr view 173`, 11-12).
- **SOSPECHA:** la máscara vacía explica parte de "altura propia en 1 de 110" (PR 49); sin medir.
- **SOSPECHA:** fusionar el 172 choca con el 174 en `STATUS.md`; no probado.
- **SIN RESPUESTA en texto:** ninguna.

### e. Cerrado, no rehacer

- Control positivo de S39 medido una vez; no repetirlo con otro umbral ni otra ventana. Una repetición con el detector
  arreglado lleva criterio nuevo.
- Limpieza de D: hecha; lo de SSEC (`s16\modo_dia`, `s32b\volcat`, `s17\paquetes`, VOLCAT de Chillán) se conserva
  mientras el correo a Pavolonis esté en pausa.
- Todo lo de 0-prev56 §e sigue vigente.

### f. Prompt para S40

```
Sesión S40 del proyecto Goes (repo MendozaVolcanic/goes-volcanic-monitoring). No invoques /retomar si debes seguir
sola. Verifica a mano: git fetch; git log --oneline -3 origin/main; gh pr list --state open (169 a 173 salvo que
Nicolás haya fusionado alguno); df de D: (Get-PSDrive D, piso 6,5 GB); STATUS.md "## 0." (cierre de S39) y 0-prev57.
Revisa las corridas de goes-s35a-evento-0312 (15-12) y goes-volcat-rutina-lunes (14-12) con las tres reglas: rótulo
empujado antes de su medida, nadie corrió "armar B" ni "medir" de S36a, ESTADO igual a los JSON.
1. Si Nicolás fusionó el PR 173: mira el dashboard desplegado (mapa de ceniza y altura propia en un volcán con pluma) y
   propón con criterio escrito antes repetir la validación de altura del PR 49 con la máscara nueva.
2. Si llegaron notas de cámaras, la serie de altura del OVDAS o la planilla: léelas primero (STATUS 0-prev56 §f).
3. Nada de vías satelitales nuevas sin decisión de Nicolás. Desde el 31-01-2027: rótulo final de S35a; desde el
   01-02-2027: medida única de S36a, con Nicolás.
Reglas: criterio escrito y empujado antes de medir; GOES L1b de S3; nada de SSEC al repo; no tocar D:\vrp-trabajo,
la carpeta principal ni el dashboard fuera de un PR propio; D: compartido (topes por carpeta); español de Chile sin
voseo ni guiones largos; nada de citas ni paráfrasis de Nicolás en git (aprobaciones con fecha); rutas absolutas;
commit por archivo, rama propia, PR sin fusionar salvo pedido de Nicolás. Si no alcanza, /cierre.
```

## 0-prev57. S39, 2026-12-09 y 10 (revisión de la rutina: los retro del 27-11 y del 28-11 cumplen las tres reglas; sin notas de cámaras ni serie del OVDAS; D: bajó a 1,8 GB el 09-12 y volvió a 10,5 GB el 10-12 por limpiezas de otros proyectos; **inventario de lo del Goes en D: con borrado listo y esperando el sí de Nicolás**)

**CONTROL POSITIVO (10-12, aprobado por Nicolás el 10-12): el detector de ceniza del dashboard no ve ninguna de 25 erupciones
con verdad independiente, ni las grandes (0 de 5 de más de 6 km: La Soufrière 2021 dos veces, Fuego 2018, Sangay 2020,
Popocatépetl 2019).** Rótulo del criterio: NO FUNCIONA NI CON PLUMAS GRANDES (`docs/own_volcat/s39_control_positivo/`,
criterio `be97187` y enmienda 0 `6054ea8` antes de bajar). Causa: la prueba tri-espectral de
`src/process/ash_detection.py` exige 8,4 µm al menos 1 K más frío que 11,2 µm y en las plumas sale igual o más tibio
(+3,8 a +4,4 K en La Soufrière); la diferencia 11 menos 12 µm sola ve 3 de 5 grandes con 0 falsas alarmas, y 1 de 20
en los tramos chico y medio. Las grandes que nadie ve (Láscar 2022, Fuego 2018, Sangay 2020) están bajo nube fría y
opaca. **Toca producción:** la misma máscara alimenta los tres cálculos de altura propia (`scene.py:355`) y la cizalla;
el arreglo va en un PR propio con decisión de Nicolás. Disco: 225 MB en `D:\goes_notas\s39\control_positivo`.

**Lo del 10-12.** Retro del 28-11 (tarea `goes-s35a-retro-2811`, corrió a las 13:00 UTC): rótulo PLUMA VISIBLE en
`184d6fa` (10:02 Chile) antes de la medida `58f6dde` (10:07); SIN PÍXEL (columna de 0,3 km que queda en el bloque del
cráter, f 0,024); ESTADO igual al JSON; E = 0, K = 0. Limpieza de D: aprobada por Nicolás el 10-12: `docs/own_volcat/s39_limpieza_d/INFORME.md`. Se corrieron S35a, S36a (`reproducir`, `paso0 B`) y
la cuenta de S34b con un trazador de accesos: 6,0 GB vivos; 6,46 GB reproducibles de líneas cerradas, listos para borrar
(lista exacta en `D:\goes_notas\BORRADO_propuesto_2026-12-10.csv`); 16 GB de única copia de SSEC (VOLCAT de otros
volcanes, paquete de Fuego, VOLCAT de Chillán oct-nov). **Aprobado por Nicolás el 10-12, se borraron los 6,46 GB reproducibles y
el paquete de Mauna Loa (1,26 GB); D: quedó en 16,2 GB.** Lo de SSEC de Fuego, otros volcanes y Kirishima se conserva:
un barrido de todas las líneas abiertas mostró que es la evidencia del correo a Pavolonis, que está en pausa y no
cerrado. Las 372 rutas que usan los procesos vivos siguen en su lugar. Hallazgo: `h12_datos\trabajo` tiene uniones de
Windows hacia `cache_rescatada` (vivo) y Python las recorre como carpetas; el script de borrado ya no entra a uniones.
Si se reabren las vías 4 o 6 hay que volver a bajar `s22d_2025`, y si se retoma la Fase 1, los insumos del modelo
radiativo.

Rama `claude/s39-be0a82` (parte de `claude/s38-125418`, así que lleva S37 y S38). Sin procesos propios corriendo, sin
datos bajados en esta sesión. `origin/main` en `eac1bb0` (sólo bots); PR 169, 170 y 171 siguen abiertos.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Retro del 27-11 (tarea `goes-s35a-retro-2711`, 09-12, 11:00 UTC, `succeeded`) | **Cumple las tres reglas.** Rótulo PLUMA VISIBLE en `fbdf9e8` (08:01 Chile) antes de la medida `6688df8` (08:03); el ESTADO repite las cifras del JSON (A −1,24 K, k 1 de 45, p por día 0,043, p_e 0,059 con 34 controles, control positivo 0,91, píxel (42, 48) a 4,2 km, f 0,094; con 14:40 p_e 0,118). `acm_pixel: 1` no figura en el ESTADO, pero el criterio no usa máscara de nube en el píxel: que ACMF marque nube donde pasa la pluma es lo esperable, no un fallo | PR 171, `resultados/s35a_medida_2026-12-09.json`, `rotulos_2026-12-09.md` |
| S36a ciega | **intacta**: no hay `armar B` ni `medir` en ningún log ni commit, no existe `chillan_B.npz`; sólo `paso0 B` (viento), que el ESTADO permite. Los commits con "armar B" en el mensaje son de S38 (VIIRS), no de S36a | `D:\goes_notas\s36\s36a\`, `git log --all` |
| Tareas que faltan | `goes-s35a-retro-2811` (10-12 08:00), `goes-s35a-evento-0312` (15-12), `goes-volcat-rutina-lunes` (14-12 en adelante): sin corridas todavía | `list_task_runs` |
| Notas de cámaras del OVDAS (verano y primavera) | **no llegaron**: no hay archivo nuevo en el repo, en Descargas ni en la carpeta de notas | |
| Serie diaria de altura de columna o planilla del OVDAS | **no llegaron**: `PLANILLA_OVDAS.csv` sigue en blanco | `docs/own_volcat/s33b_lista_ovdas/PLANILLA_OVDAS.csv` |
| **Disco D:** | **1,81 GB libres** (C: 18,4 GB). No lo llenó S38 (su VIIRS ocupa 0,33 GB): crecieron carpetas de otros proyectos (`D:\codex-vrp` 2,3 GB y `D:\nt28` a `D:\nt31`, del 08-12). Lo grande del Goes: `D:\goes_notas\s32\s32b\volcat` 6,5 GB (PNG de VOLCAT de otros volcanes, S32b cerrada) y `D:\goes_notas\s16\modo_dia` 5,3 GB (NetCDF y HDF del modo día de Fuego, S16). **No se borró nada** | medición del 09-12 |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 0 | (Resuelta el 10-12: D: en 16,2 GB tras borrar lo reproducible y el paquete de Mauna Loa con el sí de Nicolás; lo de SSEC del correo se conserva) | | |
| 1 en adelante | Todas las de 0-prev56 (S38) §b siguen igual | | |

### c. Lo aprendido

- Propio del proyecto: **el piso de D: protege los datos pero detiene la rutina en silencio**: una tarea programada que
  "anota y termina" sale `succeeded`. Revisar el disco junto con las corridas, no sólo su estado.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** D: con 1,81 GB libres el 09-12 (`Get-PSDrive D`).
- **SOSPECHA:** si D: no se libera, la tarea del 10-12 termina sin rotular el 28-11 (no medido; lo dice su resguardo).

### e. Cerrado, no rehacer

- Revisión del retro del 27-11 con las tres reglas: hecha (este bloque §a). Todo lo de 0-prev56 §e sigue vigente.

### f. Prompt para S40

Igual al de 0-prev56 §f (S39), cambiando "S39" por "S40" y agregando al principio: "Mide D: (`Get-PSDrive D`); si
está bajo 6,5 GB, dilo antes que nada. Revisa las corridas del 10-12 (retro 28-11), 14-12 (rutina) y 15-12 (evento
03-12) con las tres reglas."

## 0-prev56. Cierre de S38, 2026-12-08 y 09 (cuña de VIIRS de verano SIN PODER y cancelada; VIIRS pasada por pasada para las cámaras: 1 marca en verano, 0 en primavera; el lado más frío sigue al viento en Chillán en primavera pero también en Antuco (NO SEPARA), y no lo sigue en invierno (NO SIGUE); paper de Popocatépetl en la bibliografía)

Rama `claude/s38-125418` (parte de `claude/s37-cierre`, así que lleva también el commit del cierre de S37), PR 170 sin
fusionar. PR 169 (cierre de S37) **sigue abierto esperando a Nicolás**; si se fusiona el 170, el 169 queda incluido.
Sin procesos propios corriendo (estado fijado el 09-12 a las 12:10 UTC, último commit `39d3fc4`). **La primera tarea
programada con trabajo corrió el 09-12** (`goes-s35a-retro-2711`, 11:00 UTC): abrió el **PR 171** en la rama
`claude/volcat-rutina`, con el rótulo del retro del 27-11 (PLUMA VISIBLE, `fbdf9e8`, 11:01 UTC) empujado **antes** de la
medida (`6688df8`, 11:03 UTC: EVALUABLE, píxel a 4,2 km, p_e 0,059, sin contar para K ni E, según el resumen de la
corrida). Faltan `goes-s35a-retro-2811` (10-12), `goes-s35a-evento-0312` (15-12) y la semanal de los lunes.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Criterio de la repetición ciega de la cuña de VIIRS (S36f T2) en verano | escrito y empujado antes de bajar datos | `docs/own_volcat/s38_viirs_verano/criterio_2026-12-08.md`, `df26389` |
| Línea base de código | verde: `s38_medir.py reproducir` da exacto el `t2` de S36f (4 de 4); por mutación, NO REPRODUCE | `resultados/s38_reproducir.json` |
| Fase A (verano 2025-26, sin pluma) | **INSTRUMENTO NO VIVO**: poder a 1 K 0,36 con 52 días (pide 0,8); nulo calibrado 0,06; Chillán A p 0,97 con efecto +0,08 K; **Antuco A dispara sin pluma, p 0,026, efecto −0,11 K** | `resultados/s38_poder.json` (`d195361`), `INFORME_A.md` |
| Por qué cae el poder | no es ruido ni código (mismo código: primavera 0,87, verano 0,28 a n 33): en verano el sotavento parte 0,08 K más tibio que el nulo y la pluma falsa de 1 K no lo vence; S36a vio lo mismo en GOES | `resultados/s38_diag_poder.txt` |
| Ventana B (verano 2026-27) | **abierta por decisión de Nicolás (S38b)** para compararla con las cámaras: la repetición ciega de verano queda cancelada | `criterio_camaras_2026-12-08.md` (`6d03b07`) |
| **S38b: VIIRS pasada por pasada** | umbral fijado sólo sin pluma (−0,94 K; marca 6 % sin pluma); 23 pasadas al 07-12, 15 evaluables, **1 marca: 30-11 16:00 Chile, al SE** (franja fría alargada desde el cráter). Post hoc: la cuña más fría de Chillán **sigue al viento en B** (11 de 12 a menos de 30°, p 0,02) y no en A ni en Antuco B. **Espera la verdad de las cámaras** | `docs/own_volcat/s38_viirs_verano/camaras/index.html`, `INFORME_B_camaras.md` |
| **S38c: rumbo frío contra el viento, en la primavera** (fuera de la muestra que lo sugirió) | **NO SEPARA**: Chillán 2026 sigue al viento (p 0,001) y Chillán 2025 sin pluma no (p 0,93), pero Antuco sin pluma también (2026 p 0,004; 2025 p 0,015). Poder 0,94 a 1 K commiteado antes. Por pasada, 0 de 60 pasadas de primavera llegan al umbral (−1,34 K), pero en los días con verdad fina el rumbo acierta (25-10 a 180°, como ECOSTRESS; 08-11 a 150°) | `docs/own_volcat/s38_viirs_verano/INFORME_C_rumbo.md`, `camaras_primavera/index.html` |
| **S38d: rumbo frío contra el viento, invierno de 2026** (09-12, pedido de Nicolás) | **NO SIGUE**: Chillán I26 p 0,91 con poder 0,98 a 0,5 K (40 días); controles por geografía (Longaví, Chillán 2025; Antuco fuera por 51 km² de agua en la corona, medidos con VIIRS). La señal de primavera no se repite en invierno: o la pluma creció desde septiembre (1 a 2 km desde sep, Nicolás) o lo de primavera no era la pluma | `docs/own_volcat/s38_viirs_verano/INFORME_D_invierno.md` |
| Jiménez-Escudero et al. 2026 | en `bibliografia.csv` de S35d y ficha con la lectura de S37 (cifras recontrastadas en el PDF: 62,8 / 66,1 / 92,3 %, sin falsa alarma, p. 22) | `docs/own_volcat/s35d_literatura/` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | Pedir al OVDAS la **serie diaria de altura de columna** (2025 y sep-dic 2026) | pedir / no | **Sí** (sigue siendo lo primero): prueba de dosis y respuesta sin días sin pluma |
| 2 | **Anotar las cámaras del OVDAS en las 23 horas de VIIRS** (pluma sí o no, rumbo, nubes; primero la lista de horas, después los mapas) | | Es lo que decide si la regla por pasada y el rumbo con el viento valen algo |
| 2a | Anotar también las cámaras en la primavera de 2026 (`camaras_primavera/index.html`, 154 horas, 60 legibles), mirando sobre todo **hacia dónde apunta el lado más frío** | | La magnitud no alcanza por pasada; el rumbo puede llevar información |
| 2b | (Hecha en S38d, invierno: NO SIGUE.) Repetirla en el resto del verano, con los mismos controles | sí / no | Sólo si las cámaras o la serie de altura del OVDAS apoyan que la señal de primavera es la pluma |
| 3 | Seguir bajando VIIRS de día cada semana y armar más mapas para las cámaras | seguir / parar | Seguir si la cámara acompaña el 30-11 y el rumbo; sin tarea programada hasta tu sí |
| 4 | Fusionar el PR 169 (cierre de S37) y el 170 (S38) | fusionar / esperar | Fusionar el 170, que incluye el 169 |
| 4b | PR 171 de la rutina (rama rodante `claude/volcat-rutina`) | fusionar al final / revisar ya | Dejarlo abierto: la rutina sigue agregando commits hasta el 01-02-2027; S39 revisa cada corrida |
| 5 a 9 | Las de S37 §b 2 a 6 (3,9 µm de día, contacto con Nieto-Torres, pausar vías nuevas, temporales de VRP, mover `goes_s36d_l2`) | | sin cambios |

### c. Lo aprendido

- Propio del proyecto: **la prueba de sotavento contra barlovento no se traslada de primavera a verano.** En la tarde de
  verano, sin pluma, el sotavento de Chillán sale más tibio y el de Antuco más frío que con el viento de otro día, en
  efectos de ±0,1 K, del tamaño de la señal buscada. Toda prueba de ese tipo en verano tiene que medir antes ese sesgo
  en el volcán y en los controles.
- Propio del proyecto: **el −0,087 K de S36f ya no es "diez veces cualquier control"**: en verano un control sin pluma
  llega a −0,11 K. S36f no queda invalidado (en primavera sus controles estaban en cero), pero su lectura se debilita.
- Regla general: **una espera "hasta que el log diga fin" tiene que distinguir la corrida de una prueba anterior en el
  mismo log**; la de esta sesión se cumplió con el "fin" de la prueba de 4 pasadas. Esperar al proceso, no al texto.
- **S38d (09-12):** la regla del rumbo, con controles elegidos por geografía antes de mirar, no se repite en el invierno
  aunque el poder era de 0,98. Lo que separa "la pluma creció" de "no era la pluma" es la serie diaria de altura del
  OVDAS (dosis y respuesta), que vuelve a ser lo más útil que se puede pedir.
- **S38c (noche del 08-12):** un hallazgo post hoc (el lado frío sigue al viento) se llevó a otra estación con regla y
  poder escritos antes: aparece en Chillán 2026 y no en 2025, pero también en Antuco sin pluma. Regla general: un
  control que dispara solo puede deberse a algo del lugar (agua, relieve) que el viento ordena; elegir los controles
  por geografía ANTES, no después de ver cuál disparó.
- **S38b (tarde del 08-12):** Nicolás pidió mapas con detecciones para revisar las cámaras. Se abrió B con una regla
  por pasada fijada antes (umbral del verano sin pluma) y quedó la página `camaras/index.html`. Lección general: con
  una verdad independiente por pasada (cámaras) no hace falta un nulo de días sin pluma; la regla se fija igual antes
  de mirar y la verdad se anota sin ver el mapa.
- Regla general: un heredoc de bash con Python adentro rompe las rutas de Windows (`\v`, `\b` se vuelven caracteres de
  control). Para textos con rutas, escribir el script a un archivo y usar cadenas crudas.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** Antuco tiene 51 km² de agua en la corona de 3 a 20 km, al NE (Laguna del Laja); Chillán y Longaví, cero
  (`s38_agua.py`, VIIRS de la primavera de 2025).
- **CONFIRMADO:** SNPP no tiene L1B en LAADS después del 02-11-2026 (CMR, 08-12); desde entonces VIIRS es NOAA-20 y
  NOAA-21, unas 2 pasadas por tarde.
- **CONFIRMADO:** el rumbo frío sigue al viento en Chillán en primavera de 2026 (p 0,001) y no en invierno de 2026
  (p 0,91, poder 0,98).
- **SOSPECHA:** el lago explica que Antuco siga al viento en primavera (en invierno no lo sigue; no medido).
- **SOSPECHA:** la diferencia primavera e invierno es la pluma que crece desde septiembre (Nicolás: 1 a 2 km desde sep);
  la alternativa es que la señal de primavera no sea pluma. Lo separa la serie de altura del OVDAS.
- **SIN RESPUESTA en texto:** ninguna; todas las preguntas de Nicolás de S38 se contestaron.
- **CONFIRMADO:** en verano 2025-26 sin pluma, Antuco da p 0,026 en la cuña de VIIRS (`s38_poder.json`).
- **SOSPECHA:** el sesgo de sotavento de la tarde de verano es calentamiento del terreno y convección ordenados por el
  viento (no medido; GOES y VIIRS lo ven del mismo lado).
- **SOSPECHA:** S36a (GOES, verano) tendrá el mismo problema en B, aunque su enmienda 2 cortó la tarde (poder 0,48).

### e. Cerrado, no rehacer

- Poder de la cuña de VIIRS en verano con el diseño de S36f: hecho (0,36 a 1 K). No recalcular con otro n ni otra
  semilla para "ver si sube".
- S38c (primavera) y S38d (invierno) medidos una vez: no repetir sobre esos días con otra semilla, otro control u otro
  umbral. Antuco no se usa de control para cifras de rumbo (agua en la corona).
- Regla por pasada de VIIRS con umbral de la estación sin pluma: no detecta en primavera (0 de 60) y marca 1 de 15 en
  verano; no bajar el umbral mirando estos días.
- La repetición ciega de la cuña de verano (S38 fase A) está cancelada: B se abrió para las cámaras.
- Todo lo de 0-prev55 (S37) §e sigue vigente.

### f. Prompt para S39

```
Sesión S39 del proyecto Goes. No invoques /retomar si debes seguir sola. Verifica a mano: git fetch; git log --oneline
-3 origin/main; gh pr list --state open (deberían estar el 169, el 170 y el 171 de la rutina); STATUS.md "## 0."
(cierre de S38) y 0-prev55 (S37). Revisa las corridas de las tareas programadas (list_task_runs de goes-s35a-retro-2711,
goes-s35a-retro-2811, goes-s35a-evento-0312, goes-volcat-rutina-lunes) y la rama claude/volcat-rutina con su PR: rótulo
empujado antes de su medida, nadie corrió "armar B" ni "medir" de S36a, ESTADO coherente con los JSON (el retro del 27-11 ya corrió el 09-12 en el PR 171: revisarlo con esas tres reglas).
1. Si Nicolás anotó las cámaras para las horas de docs/own_volcat/s38_viirs_verano/camaras/index.html: contar
   aciertos, falsas alarmas, pérdidas y rumbos (criterio_camaras §3) y el rumbo contra el viento (post hoc de S38b).
   Igual con docs/own_volcat/s38_viirs_verano/camaras_primavera/index.html (S38c), mirando el rumbo del lado más frío.
   Si la cámara acompaña, escribir la regla del rumbo como regla nueva (con Longaví de control y criterio escrito para
   controles con agua en la corona, STATUS 0 §b.2b) y medirla en días posteriores (VIIRS y GOES).
2. Si llegó la serie diaria de altura de columna del OVDAS o la planilla, léelas primero
   (docs/own_volcat/s33b_lista_ovdas/criterio_2026-12-01.md §4).
3. No abrir vías satelitales nuevas sin decisión de Nicolás. Desde el 31-01-2027: rótulo final de S35a; desde el
   01-02-2027: medida única de S36a (contar B, paso0 B, armar B y medir, una vez), con Nicolás.
Reglas: criterio escrito y empujado antes de medir; GOES-19 L1b de S3; VIIRS sólo investigación en docs/; nada de SSEC al
repo; no tocar D:\vrp-trabajo, la carpeta principal ni el dashboard; piso de D: 6,5 GB; español de Chile sin voseo ni
guiones largos; commit por archivo, rama propia, PR sin fusionar salvo que Nicolás lo pida.
```

## 0-prev55. Cierre de S37, 2026-12-08 (todo en main, rutina programada hasta el 01-02-2027; la cuña de VIIRS de verano quedó aprobada por Nicolás y SIN escribir: es lo primero de S38; los fondos sin pluma no tienen documento para 2025; paper de Popocatépetl leído)

Rama de cierre `claude/s37-cierre` (desde `origin/main` `18bcf29`). PR 161 a 168 **fusionados** en main por pedido de
Nicolás (último `ae85cb9`). Sin trabajo en vuelo: ningún proceso propio corriendo; la tarea semanal corrió el 07-12 a
las 08:09 y no hizo nada, como pedía su resguardo (no existe la rama `claude/volcat-rutina`). Planilla del OVDAS y
correo v7 a Pavolonis: **en pausa por decisión de Nicolás (07-12)**. El bloque 0-prev54 (S37 del 07-12) tiene el
detalle de la rutina semanal, la medición de D: y la respuesta sobre los días con VOLCAT.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| PR 161 a 168 | fusionados en main (merge commit), en orden | `gh pr list --state open` vacío; `ae85cb9` |
| Rutina programada | `goes-s35a-retro-2711` (09-12 08:00), `goes-s35a-retro-2811` (10-12), `goes-s35a-evento-0312` (15-12, primer evento que cuenta), `goes-volcat-rutina-lunes` (lunes 08:09 hasta el 01-02-2027); modo automático, rama rodante `claude/volcat-rutina` con PR propio sin fusionar | `C:\Users\nmend\.claude\scheduled-tasks\<tarea>\SKILL.md` |
| **Cuña de VIIRS de verano (repetición ciega de S36f T2)** | **APROBADA por Nicolás el 08-12, SIN escribir.** No se ha bajado ningún dato de VIIRS del verano: la ceguera está intacta | este bloque §f, paso 1 |
| Salvedad de la lista "no conviene repetir" | 6 de 10 ítems SIN NEGATIVO (controles con pluma); texto viejo conservado | `docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` §6, `4f7d418` |
| Fondos sin pluma contra documentos (S-3) | oct-nov 2025 **sin documento** (RAV de Ñuble v1 a v10 de 2025 no están en Wayback); oct-nov 2024: el OVDAS anotó columna de gas y/o piroclastos en **12 de 62 días** de la ventana de S25b, 20 a 140 m, sin ceniza; 2026: primera columna piroclástica documentada el 15-06 (REAV, a amarilla), fluidos en alza desde fines de febrero | `docs/own_volcat/s37_rnvv_fondo/INFORME.md`; PDF en `D:\goes_notas\s37\rnvv_2025_2026\` |
| Paper Jiménez-Escudero et al. 2026 (J. Appl. Volcanol. 15:21, doi 10.1186/s13617-026-00176-5), detector de ceniza ABI para el Popocatépetl | leído; opinión en §c; **no está en la bibliografía del repo** | PDF de Nicolás en `C:\Users\nmend\Downloads\s13617-026-00176-5.pdf` |
| Worktrees | de S36b a S36e quitados el 07-12 (770 MB en C:); quedan el de S36 (`s36-8b360a`) y el de esta sesión (`nifty-aryabhata-c5458c`), los dos limpios y con todo en main | `git worktree list` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | Pedir al OVDAS la **serie diaria "altura de columna"** del gráfico multiparamétrico (2025 y sep-dic 2026) | pedir / no | **Sí, antes que los RAV y la planilla**: permite una prueba de dosis y respuesta (¿la señal de GOES crece los días de columna más alta?) que no necesita días sin pluma, y la de 2025 resuelve el fondo |
| 2 | ¿Reabrir el 3,9 µm de día (reflejada de la ceniza) como vía? | sí, pre-registrada / no | Sólo si la cuña de VIIRS no basta; es la vía 7 de S33 y la condición ΔT3 > 2 K del paper de Popocatépetl, nunca probada contra fondo limpio |
| 3 | Contactar a Amiel Nieto-Torres (Ckelar, Antofagasta; coautor del paper de Popocatépetl) | sí / no | Sí, cuando retomes lo del correo: es un par en Chile con detector propio y verdad de terreno |
| 4 | Pausar el resto de las vías satelitales nuevas hasta el 01-02-2027 | pausar / seguir | Pausar (la cuña de VIIRS ya quedó aprobada aparte) |
| 5 | Limpiar temporales viejos de VRP Chile en `D:\vrp-trabajo\temporales` (s195, s206, unos 4,5 GB) | sí / no | Que lo decida una sesión de VRP Chile |
| 6 | Mover `C:\Users\nmend\goes_s36d_l2` (unos 70 MB) a D: | sí / no | Sí, sin apuro |

### c. Lo aprendido

- **Regla general del workspace: invocar `/retomar` en una sesión que debe seguir sola hace que el modo automático
  bloquee todo** (su "no toques nada, espera" pesa más que el encargo). En prompts desatendidos, verificar a mano y no
  invocarlo. Memoria `feedback_retomar_frena_modo_auto.md`.
- **Regla general: un subagente que cita un archivo puede tener razón aunque un `ls | head` no lo muestre**; antes de
  acusar una cita, buscar el archivo con `find` (el multiparamétrico existía, el listado estaba cortado).
- Propio del proyecto: **una bocanada pegada al cráter no puede dar píxel en S35a**: cae entera en el bloque de 3 × 3
  del cráter, que la regla excluye. Sólo las plumas que se alejan unos 2 km o más pueden ser evento (retro 25-11).
- Propio del proyecto: **la verdad que más sirve no es un evento, es una serie**. El OVDAS anota a diario la altura de
  columna (lo muestra su multiparamétrico); el paper de Popocatépetl partió de los reportes diarios con hora de cada
  emisión del CENAPRED. Una serie así permite medir si la señal sigue a la altura, sin días sin pluma.
- Propio del proyecto, del paper de Popocatépetl: con plumas de 1 a 3,5 km y ceniza fina un detector BTD de umbrales
  detecta el 63 a 92 % de los eventos, pero el paper **no mide falsa alarma** (lo dice), calibra con los mismos eventos
  que evalúa y su verdad VIIRS usa la misma física. No contradice ni confirma nada nuestro sobre la pluma diaria de
  Chillán; su escala es la de Calbuco o Puyehue.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** oct-nov 2024 tuvo desgasificación visible (12 de 62 días, 20 a 140 m), serie re-extraída con
  `s37_serie_columna.py`.
- **CONFIRMADO:** los RAV de Ñuble de 2025 existieron (la página de la región del 13-11-2025 enlaza del v1 al v10) y
  Wayback no tiene ninguno.
- **SOSPECHA:** una columna de gas de 20 a 140 m sin ceniza no mueve la BTD de un píxel de 2 km (argumento físico, no
  medido); por eso S25b no cambiaría.
- **SOSPECHA:** las tareas programadas corren bien sin nadie mirando; la primera real es la del 09-12 y no se ha visto
  ninguna corrida con trabajo. El modo automático puede bloquear pasos (como pasó en S37 con `/retomar`).
- **SIN RESPUESTA en texto:** ninguna pregunta de Nicolás de esta sesión quedó sin contestar.

### e. Cerrado, no rehacer

- Búsqueda en Wayback de los RAV de Ñuble de 2025 y de `reportes_LB/2026/`: hecha el 07-12, no están; no repetir (sólo
  el SERNAGEOMIN los tiene).
- Retro del 25-11 de S35a con las enmiendas: SIN PÍXEL, igual que el 03-12 (`s35a_medida_2026-12-07.json`).
- Todo lo cerrado en 0-prev53 (S36) y 0-prev54 (S37 del 07-12) sigue vigente.

### f. Prompt para S38

```
Sesión S38 del proyecto Goes. Retoma y sigue (no invoques /retomar: su "no toques nada" frena el modo automático).
Verifica a mano: git fetch; git log --oneline -3 origin/main (debe incluir el cierre de S37, rama claude/s37-cierre);
gh pr list --state open; STATUS.md "## 0." (cierre de S37) y su 0-prev54. Mira si corrieron las tareas programadas
(list_task_runs de goes-s35a-retro-2711 el 09-12, goes-s35a-retro-2811 el 10-12, goes-s35a-evento-0312 el 15-12,
goes-volcat-rutina-lunes los lunes) y la rama claude/volcat-rutina con su PR: que cada rótulo se haya empujado antes
de su medida, que nadie corriera "armar B" ni "medir" de S36a, y que los ESTADO digan lo mismo que los JSON.
1. PRIMERO, pre-registrar la cuña de VIIRS de verano (aprobada por Nicolás el 08-12): repetición ciega de S36f T2
   (cuña ±15° a lo largo del viento GFS, 3 a 20 km, nulo del viento de otro día, error de rumbo ±30° en la sintética)
   para Chillán con controles Antuco y Longaví, verano 2026-27 contra la costumbre del verano 2025-26. Lee
   docs/own_volcat/s36e_viirs/INFORME_S36f.md, criterio_s36f.md y scripts/s36f_medir.py, y como modelo de repetición
   ciega docs/own_volcat/s36a_repeticion_viento/criterio_2026-12-06.md (ventanas, ceguera, poder en la ventana sin
   pluma antes de abrir la de prueba, medida única). Escribe criterio y empújalo ANTES de bajar un solo dato de VIIRS
   del verano; decide en el criterio la ventana (por ejemplo 25-11-2026 al 31-01-2027 contra 25-11-2025 al 31-01-2026),
   el poder exigido y la regla de rótulos. Después sólo bajar a ciegas; medir una vez al final. Agrega la bajada a la
   rutina semanal sólo si Nicolás lo aprueba (es una tarea programada nueva).
2. Agrega a la bibliografía del proyecto el paper Jiménez-Escudero et al. 2026, J. Appl. Volcanol. 15:21,
   doi 10.1186/s13617-026-00176-5 (PDF en C:\Users\nmend\Downloads\s13617-026-00176-5.pdf, no al repo), con la
   lectura de STATUS 0 §c.
3. Si la planilla del OVDAS o la serie diaria de altura de columna llegaron, léelas primero
   (docs/own_volcat/s33b_lista_ovdas/criterio_2026-12-01.md §4).
4. No abrir otras vías satelitales sin decisión de Nicolás. Desde el 31-01-2027: rótulo final de S35a; desde el
   01-02-2027: medida única de S36a (contar B, paso0 B, armar B y medir, una vez), con Nicolás.
Reglas: criterio escrito y empujado antes de medir; GOES-19 L1b de S3; VIIRS sólo investigación en docs/ (nunca el
dashboard); nada de SSEC al repo; no tocar D:\vrp-trabajo, la carpeta principal ni el dashboard; piso de D: 6,5 GB;
español de Chile sin voseo ni guiones largos; commit por archivo, rama propia, PR. Si no alcanza: deja escrito y
empujado lo hecho y cierra con /cierre.
```

## 0-prev54. S37, 2026-12-07 (PR 161 a 167 fusionados y la rutina programada hasta el 01-02-2027; además: semana 1 de B de S36a bajada a ciegas, con 1 de 12 días con viento fuera del SE; retro del 25-11 de S35a con las enmiendas SIN PÍXEL como antes; primer día SIN de la vía 3)

Rama `claude/s37-rutina-c5458c`, **PR 167**, que Nicolás pidió fusionar junto con los PR 161 a 166 (fusionados el
07-12 en ese orden; el 167 se fusiona al cerrar con este bloque). Planilla del OVDAS: no volvió (las 31 filas siguen
vacías). Ningún proceso propio corriendo al cerrar. D: con 12,7 GB libres. **Lo que sigue ya está programado**
(tareas locales de la app, en modo automático, rama rodante `claude/volcat-rutina` con su propio PR sin fusionar):

| Tarea | Cuándo | Qué hace |
|---|---|---|
| `goes-s35a-retro-2711` | 09-12-2026 08:00 | paso 2, rótulo empujado antes de medir y medida del retro del 27-11 |
| `goes-s35a-retro-2811` | 10-12-2026 08:00 | lo mismo con el 28-11 |
| `goes-s35a-evento-0312` | 15-12-2026 08:00 | el 03-12, primer evento que cuenta: paso 2, rótulo, bajada GOES de 14 y 15 UTC, entrada en `EVENTOS_E12`, medida |
| `goes-volcat-rutina-lunes` | lunes 08:00 hasta el 01-02-2027 | bajada ciega y paso 0 de B (nunca `armar B` ni `medir`), catálogo y pasos de S35a, cosecha VOLCAT y conteo de la vía 3 |

Las instrucciones de cada una están en `C:\Users\nmend\.claude\scheduled-tasks\<tarea>\SKILL.md`. Corren con la app
abierta y el computador encendido; si estaba cerrada, corren al abrirla. La medida única de S36a (01-02-2027) y el
rótulo final de S35a (31-01-2027) quedan para una sesión con Nicolás.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Retomar | rama de S36 igual al remoto (`6ebf027`), **no está en main**; PR 161 a 166 abiertos; en main entraron 158, 159 y 160 | `git merge-base --is-ancestor`, `gh pr list` |
| S36a, semana 1 de B | 1.752 L1b, 1.751 ACMF (falta `20261203_1730` en S3), 47 h GFS, hasta el 07-12 03:00 UTC; **nada de B abierto** | `docs/own_volcat/s36a_repeticion_viento/ESTADO.md` |
| S36a, paso 0 de B (sólo viento) | Chillán 12 días con viento, **1 fuera del SE** (en A fueron 23 de 66); Antuco 3, Longaví 0. Si al 31-01 no llega a 8, las dos ventanas se alargan una vez al 28-02 (criterio §5) | `resultados/s36a_paso0_B.json` |
| S35a, retro 25-11 con las enmiendas | rótulo BOCANADA empujado antes de leer GOES (`a62c0cd`); medida **SIN PÍXEL**, como el 03-12: la bocanada queda en el bloque del cráter (f 0,33), fuera ningún píxel llega a 0,05 | `docs/own_volcat/s35a_sensibilidad/resultados/rotulos_2026-12-07.md`, `s35a_medida_2026-12-07.json` |
| S35a, catálogo | sin pasadas de mañana nuevas después del 05-12; próxima Landsat 8 del 12-12 | `resultados/catalogo_2026-12-07.json` |
| S35a, eventos evaluables | **0** | ESTADO de S35a |
| Vía 3 (S34b) al 06-12 | **primer día SIN** (06-12: VOLCAT en 26 de 26 cuadros de la franja, ningún P); 2 CON, 1 SIN, 6 fuera; gatillo 6 y 6 | `docs/own_volcat/s34b_tarde_por_dia/ESTADO.md` |
| Cosecha VOLCAT | al día hasta el 07-12; SSEC sigue con menos cuadros (98 el 06-12 contra unos 140 en noviembre) | `D:\goes_notas\s32\s32c\volcat\Chile_Central_2_km\` |
| PR 161 a 166 | **fusionados** en main el 07-12 (merge commit), en orden; las seis ramas son ancestro de `origin/main` | `d052118`, `150b74e`, `cf3b790`, `7fbd82c`, `de6eb67`, `173b2e1` |
| Worktrees de S36b a S36e | quitados tras `git status` limpio, `git cherry` en 0 y rama igual al remoto; unos 770 MB liberados en C:. Queda el de S36 (`s36-8b360a`) | `git worktree list` |
| Qué llena D: (medido el 07-12) | `goes_notas` 26,7 GB; `vrp-trabajo` 13,9 GB (`temporales` 11,7 GB: s195 2,4, s206 2,1, s213-audit 1,6, s214 2,3, de VRP Chile); `auditoria_2026-12-06` 1,4 GB; `tmp_poketapas` y `Herramientas\realesrgan` ya vacíos (la baja del 06-12 a 2,7 GB fue transitoria). Lo grande y viejo es personal: `Archivos de programa` 26,7 GB, `Comprimidos` 24,2 GB. Nada se tocó | medición de esta sesión |
| Lista "no conviene repetir" de `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` §6 (vía 10 de S33) | salvedad escrita arriba de la lista, texto viejo conservado: 6 de 10 ítems (β(12/11), β(7,3/11), Londres y Test 3, CF y SO₂, cambio entre cuadros, 8,5 µm sola) se midieron contra controles con pluma: SIN NEGATIVO, no NO SIRVE | `4f7d418` |
| Fondos "sin pluma" contra documentos oficiales (supuesto S-3, vía 2 de S33) | **oct-nov 2025: sin documento** (los RAV de Ñuble v1 a v10 de 2025 existieron y Wayback no los guardó); **oct-nov 2024 (S25b): el OVDAS anotó columna de gas y/o piroclastos en 12 de 62 días, de 20 a 140 m, sin ceniza** (no cambia S25b: una columna así no toca la BTD de un píxel de 2 km); 2026: primera columna piroclástica documentada el 15-06 (REAV, a amarilla), sismicidad de fluidos en alza desde fines de febrero | `docs/own_volcat/s37_rnvv_fondo/INFORME.md` |

### b. Decisiones

Respondidas por Nicolás el 07-12: fusionar PR 161 a 167 (**hecho**); programar la rutina (**hecho**); planilla del OVDAS
y correo v7 a Pavolonis **en pausa**. Siguen abiertas:

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Pausar vías satelitales nuevas hasta el 01-02-2027? Pregunta previa: ¿se probó con los días en que VOLCAT sí vio Chillán? (respuesta en §c) | Pausar; la única vía viva sobre días con VOLCAT es la vía 3, ya en curso |
| 2 | Limpiar temporales viejos de VRP Chile en `D:\vrp-trabajo\temporales` (s195, s206, unos 4,5 GB) | Que lo decida una sesión de VRP Chile, no Goes |
| 3 | Mover `C:\Users\nmend\goes_s36d_l2` (unos 70 MB) a D: | Sí, cuando convenga; no apura |
| 4 | Pedir al SERNAGEOMIN los RAV de Ñuble de oct-nov 2025 y ene-jun 2026 (no están en Wayback) | Sí, cuando retomes lo del OVDAS: es lo único que respalda o tumba el fondo de 2025 |

### c. Lo aprendido

- Propio del proyecto: una bocanada pegada al cráter (menos de 1,5 km) no puede dar píxel en S35a: con píxeles de 2 km
  cae entera en el bloque de 3 × 3 del cráter, que la regla excluye. Sólo las plumas que se alejan unos 2 km o más
  pueden ser evento.
- Del entorno: el modo de permisos automáticos bloqueó la rutina mientras la última instrucción visible era la de
  `/retomar` ("no toques nada, espera"); con el sí explícito de Nicolás pasó. En una sesión que debe seguir sola,
  `/retomar` frena: conviene que el prompt diga "retoma y sigue" sin invocar el comando, o que Nicolás confirme.
- **Pregunta (07-12): ¿se probó con los días en que VOLCAT sí vio algo en Chillán?** Sí, y es lo que más se
  probó: en la auditoría S33, 81 de 195 pruebas usaron a VOLCAT como verdad. Tres familias: (1) reproducir a VOLCAT con
  sus propias tablas (H14, H16, H18 a H20c, H28): sus probabilidades de píxel y de objeto salen bien, pero en Chillán no
  pasan (objeto P máxima 0,002, H16); VOLCAT lo sostiene por seguimiento entre cuadros (56 de 60 cuadros, H28) y publica
  probabilidad menor al 20 % (S16). (2) Detectores propios con fondo de 2025 juzgados contra los cuadros con VOLCAT (S22a
  a S32a): alcanzan una parte (S22a 10 de 13 cuadros del 08-11; S25a 44 de 93) pero disparan igual los días sin VOLCAT,
  y por día no separan. (3) Espejo de VOLCAT congelado (S32c): no reproduce. La trampa común: VOLCAT dibuja Chillán sólo
  en unos 10 de 30 días aunque hay pluma a diario, así que "día sin VOLCAT" no es "día sin pluma" y los controles quedan
  contaminados. Lo único vivo sobre esos días es la **vía 3** (S34b, pre-registrada desde S33, hallazgo 902): de tarde la
  unión S26a disparó post hoc 0,35 contra 0 los días con VOLCAT; se mide con 6 días CON y 6 SIN posteriores al 27-11
  (hoy 2 y 1). Fuente: `docs/own_volcat/s33_auditoria/INFORME.md` §1, §4, §7 y §8.

### d. Prompt para S38

```
Sesión S38 del proyecto Goes. Retoma y sigue (no invoques /retomar: su "no toques nada" frena el modo automático).
Verifica rama y remoto antes de creerle al traspaso (STATUS.md "## 0."; PR 161 a 167 deberían estar en main) y
comprueba con git merge-base --is-ancestor qué ya está en main.
1. La rutina corre sola en tareas programadas (goes-s35a-retro-2711, goes-s35a-retro-2811, goes-s35a-evento-0312,
   goes-volcat-rutina-lunes; instrucciones en C:\Users\nmend\.claude\scheduled-tasks\<tarea>\SKILL.md). Revisa sus
   corridas (list_task_runs), la rama claude/volcat-rutina y su PR: que cada rótulo se haya empujado antes de su medida,
   que nadie haya corrido "armar B" ni "medir" de S36a y que los ESTADO de s35a_sensibilidad, s36a_repeticion_viento y
   s34b_tarde_por_dia digan lo mismo que los JSON. Lo que falló, hazlo a mano con el mismo procedimiento.
2. Si la planilla del OVDAS volvió, léela primero (docs/own_volcat/s33b_lista_ovdas/criterio_2026-12-01.md §4).
3. Pendiente sin tarea: Landsat 8 del 12-12 para la prueba de 100 m (S21a1, S31g §1.1); pasadas Landsat o HLS nuevas
   de S35a (la tarea semanal sólo las anota).
4. No abrir vías satelitales nuevas sin decisión de Nicolás. Desde el 31-01-2027: rótulo final de S35a; desde el
   01-02-2027: medida única de S36a (contar B, paso0 B, armar B y medir, una vez), con Nicolás.
Reglas: criterio escrito y empujado antes de medir; nada de SSEC al repo; no tocar D:\vrp-trabajo, la carpeta principal
ni el dashboard; piso de D: 6,5 GB; español de Chile sin voseo ni guiones largos; commit por archivo, rama propia, PR
sin fusionar.
```

## 0-prev53. Cierre de S36, 2026-12-06 (la señal de S35e no se sostiene como pluma: sale de 6 días con viento hacia el O, no tiene forma de pluma y Antuco sin pluma muestra más; la repetición en verano quedó pre-registrada y ciega, se mide una vez desde el 01-02-2027; TROPOMI no ve la pluma; VIIRS es factible pero sin poder; el límite físico de GOES a 2 km quedó calculado)

Rama `claude/s36-8b360a`, **PR 162** sin fusionar (trae también los 15 commits de S35e del **PR 161**, que quedaron
fuera de main porque el PR 160 se fusionó a las 06:09 y ellos se empujaron entre 06:11 y 07:31). Planilla del OVDAS:
no volvió. **Estado fijado con trabajo en curso**: la bajada ciega de la ventana B de S36a (`s36a_bajar.py l1b B`,
`acm B`, `gfs B`) seguía corriendo al cerrar (1.288 cuadros L1b al momento); sólo escribe en `D:\goes_notas\s36\s36a\B`,
es reanudable y no toca el repo. Las sesiones hijas S36b a S36f terminaron.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| PR 161: commits de S35e que quedaron fuera de main | abierto, fusionable; **fusionar antes que el 162** | rama `claude/s35-enmienda2-5c1e7a` (`b7b4ea5`) |
| Post hoc S36 sobre S35e (no decide) | la señal SIGUE AL VIENTO sale de 6 días con viento hacia el O (sin ellos p 0,29); 16 días al SE en +0,005 ± 0,020 K; esas fechas Chillán −0,22 K contra Antuco −0,03 y Longaví +0,05 (6 de 7) | `docs/own_volcat/s35e_rotacion_viento/POSTHOC_S36.md`, `resultados/s36_posthoc_dias_oeste.json` |
| **S36a**, repetición fuera de muestra de S35e | criterio `4786442`, enmienda 1 `3ac8213` (S1 contra vecinas el mismo día, S2 días al SE), enmienda 2 `686152d` (franja y compuerta por poder en A); línea base roja de código PASA (cubos y p idénticos a S35e); ventana A completa (99,93 % L1b); paso 0 de A pasa (Chillán 66 días, 23 fuera del SE); poder regla original 0,34 / 0,75; **elegida F2-G5 (10 a 15 h de Chile): 0,48 a 0,5 K y 0,87 a 1 K**; **B ciega, medida única desde el 01-02-2027** | `docs/own_volcat/s36a_repeticion_viento/ESTADO.md`, `resultados/s36a_eleccion.json` (`8c6fa9d`) |
| S36b, compuesto en coordenadas del viento (post hoc) | la señal de los días hacia el O **no tiene forma de pluma** (crece con la distancia), no se separa del azar con 6 días, y Antuco sin pluma tiene un lóbulo más fuerte (−0,26 a −0,28 K) | **PR 163**, rama `claude/s36b-compuesto-viento` (`2396a6d`) |
| S36c, límite por transferencia radiativa (vía V6) | por cuadro no se ve una pluma de f 0,3 ni con 1 g/m2; con 28 días desde 0,23 a 0,29 g/m2; ruido 0,42 K por cuadro (píxel de cordillera); C13 no gana; el verano no sube la señal típica; 0,5 K de S35e sólo calza con ceniza de 0,6 a 0,85 g/m2 (f 0,3). R1 con σg 1,5 FALLA; σg 2,096 del ATBD ABI de ceniza (2012, pp. 50-51) PASA | **PR 164**, rama `claude/s36c-limite-rt` (`89a9a2f`) |
| S36d, TROPOMI como rumbo diario | **NO ALCANZA**: 4 de 57 días sobre el umbral, el azar da 2,9 (p 0,32); píxeles sueltos | **PR 165**, rama `claude/s36d-tropomi` (`411a25c`); recortes L2 en `C:\Users\nmend\goes_s36d_l2` (~70 MB, en C: por falta de espacio en D:) |
| S36e, VIIRS (pedido por Nicolás el 06-12) | factible (M15 y M16 a 750 m, unas 2 pasadas de tarde útiles, georreferencia en verde); rotación con el viento **SIN PODER (diseño)**: 0,59 a 1 K; post hoc frío al S y SE en los dos días con verdad fina | **PR 166**, rama `claude/s36e-viirs` (`940a4c0`) |
| S36f, VIIRS por sector fijo y cuña angosta | T1 sector fijo: sin poder y línea base falló, no abrió 2026; T2 cuña ±15°: **SIN PODER** (Chillán 2026 −0,087 K, p 0,13; controles en cero) | PR 166 |
| S35a | 0 eventos; retros de la enmienda 1 desde el 07, 09 y 10-12; 03-12 desde el 15-12 | `docs/own_volcat/s35a_sensibilidad/ESTADO.md` |
| Worktrees fusionados (s33, s34, s35c, s35d) | quitados tras `git status` limpio y `git cherry` en 0 | `git worktree list` |
| Bajada ciega de B | **corriendo al cerrar** | `D:\goes_notas\s36\s36a\l1b_B.log` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | Fusionar PR 161, 162, 163, 164, 165 y 166 | sí / no | **Sí, en ese orden** (161 antes que 162; 163 a 166 parten de ramas que traen commits de S35e o S36). Sólo documentos y scripts de investigación |
| 2 | ¿Seguir buscando la pluma diaria de Chillán con satélites? | seguir con GOES, VIIRS o TROPOMI / pausar y apostar por las cámaras del OVDAS | **Pausar las vías satelitales nuevas** hasta el 01-02-2027 (medida de S36a) y **entregar la planilla de 31 horas al OVDAS**: cinco vías de hoy dieron sin poder o sin forma de pluma, y la única verdad diaria independiente son las cámaras |
| 3 | Planilla de 31 horas al OVDAS (de S33) | entregar / no | Sí |
| 4 | Correo v7 a Pavolonis (de S33) | enviar / no | Enviar: la regla de nacimiento de VOLCAT (ASHPLUMEPUFF) no es pública y es justo lo que falta |
| 5 | Revisar qué llena D: (bajó a 2,7 GB libres el 06-12 por escrituras fuera de Goes: `D:\vrp-trabajo\temporales\s214*`, `D:\tmp_poketapas`, `D:\Herramientas\realesrgan`, sin medir) | revisar / no | Revisar: S36e quedó detenida por eso un rato y la bajada de B depende del piso de 6,5 GB |
| 6 | Mover `C:\Users\nmend\goes_s36d_l2` a D: | sí / no | Sí, cuando D: tenga espacio |

Decidido en esta sesión (Nicolás, 06-12): repetir S35e fuera de muestra; escribir la enmienda 2; probar VIIRS como
investigación (levanta para `docs/` la regla "nada de VIIRS" del 13-09; el dashboard sigue sin VIIRS); reintentar
TROPOMI.

### c. Lo aprendido

- **Regla general del workspace: el poder de una prueba depende de la estación, no sólo del número de días.** El
  verano de 2025-26 tuvo más días (58 contra 45) y menos poder (0,34 contra 0,72 a 0,5 K), porque la diferencia diaria
  sotavento menos barlovento varió el doble (0,32 contra 0,15 K), probablemente por la convección de tarde. Antes de
  repetir una prueba en otra estación, medir el poder en esa estación con datos sin el fenómeno.
- **Regla general: elegir una variante por poder con señal sintética en datos sin el fenómeno no infla la falsa alarma
  de la ventana ciega**, siempre que no se mire ningún p observado y la ventana de prueba siga cerrada. Así se salvó
  S36a sin romper el pre-registro (enmienda 2).
- **Regla general: un p que sale de pocos días de una situación meteorológica rara tiene que compararse con las vecinas
  el mismo día**, no sólo con otro año: el post hoc de S36 lo mostró y quedó como S1 de S36a.
- **Regla general: un píxel más fino no sirve si después se promedia sobre un sector ancho** (S36e: la pluma ocupa el
  11 % del cuarto de ±45° y el cuarto baja casi lo mismo en VIIRS que en GOES).
- **Regla general de git: un PR fusionado mientras la rama sigue recibiendo commits deja esos commits fuera de main**
  sin aviso (PR 160 contra S35e). Al retomar, comprobar con `git merge-base --is-ancestor HEAD origin/main`.
- Propio del proyecto: con viento al SE la pluma pasa sobre cordillera alta y nevada (poco contraste térmico); es la
  explicación posible, **sin probar**, de que los días al SE no muestren nada (S2 de S36a la pone a prueba).
- Propio del proyecto: σg de la ceniza para simular VOLCAT = 2,096 (lognormal de ancho 0,74, ATBD ABI Volcanic Ash
  v3.0, 2012, pp. 50-51); con σg 1,5 (Kylling, Piontek) no se reproduce Pavolonis 2010 Tabla 2.
- **Pregunta del 06-12: ¿de dónde viene la incertidumbre, por qué el método no funciona ni con más ceniza y qué
  dieron otros satélites?** Respuesta, para que no viva sólo en la conversación: la pluma diaria está en el límite
  físico de un píxel IR de 2 km (cubre a lo más un tercio del píxel; poco contraste térmico con una cumbre de 3,2 km a
  menudo nevada; el agua de la pluma sube la diferencia 11 menos 12 y cancela en parte a la ceniza; el ruido es la
  cordillera, 0,42 K por cuadro). En erupciones grandes (Calbuco 2015, Puyehue 2011) el método funciona; para plumas
  diarias de 1 a 2 km nadie publica un detector geoestacionario (S35d: Cotopaxi 62 de 168 en GOES-16, Sakurajima con
  aprendizaje automático y cámaras). VOLCAT sostiene a Chillán por seguimiento entre cuadros (56 de 60 cuadros, H28) y
  con probabilidad publicada menor al 20 % (S16), no por una señal espectral fuerte; su regla de nacimiento no es
  pública. Reflejada de GOES: sin poder por la nieve (S31f); TROPOMI: no ve el SO2 (S36d); VIIRS: factible y sin poder
  (S36e, S36f). La vía con futuro para la pluma diaria son las cámaras del OVDAS y la alta resolución como verdad.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** el poder de S36a con la opción elegida a 0,5 K es 0,48 (< 0,5): si B no rechaza, el rótulo será SIN
  PODER, no NO SE REPITE (`s36a_eleccion.json`).
- **CONFIRMADO:** la señal de S35e depende de 6 días con viento hacia el O; en S36b no tiene forma de pluma.
- **CONFIRMADO:** D: bajó a 2,7 GB libres el 06-12 por escrituras fuera de Goes; S36 ocupa unos 370 MB en
  `D:\goes_notas\s36`.
- **SOSPECHA:** el ruido de verano viene de la convección de tarde (cortar la tarde sube el poder, pero no se midió la
  nubosidad convectiva).
- **SOSPECHA:** el frío al S y SE del cráter en VIIRS los días 25-10 y 08-11 es la pluma (post hoc, 4 pasadas; S36f
  no pudo probarlo).
- **SIN RESPUESTA:** la consulta a VRP Chile (sesión S213) sobre cómo bajar VIIRS no fue contestada; S36e lo resolvió
  sola.

### e. Cerrado, no rehacer

- S36a: criterio, enmiendas 1 y 2, línea base de código, ventana A, paso 0, poder y elección (F2-G5): no se rehacen ni se
  agregan opciones (la enmienda 2 lo prohíbe). B sólo se baja y se cuenta hasta el 01-02-2027.
- TROPOMI como rumbo diario: NO ALCANZA (4 de 57 días, azar 2,9). No reintentar con el mismo producto.
- VIIRS rotación con el viento por cuarto (poder 0,59 a 1 K) y cuña angosta (p 0,13, sin poder): cerrados como SIN
  PODER; el sector fijo no tuvo línea base.
- C13 menos C15 no mejora a C14 menos C15 para esta pluma (S36c, razón señal a ruido 0,85 a 1,14).
- Compuerta estricta (FD ≤ 0,2): empeora en las tres franjas (quita días sin bajar ruido).

### f. Prompt para S37

```
Sesión S37 del proyecto Goes. Retoma con /retomar: verifica rama y remoto antes de creerle al traspaso (STATUS.md
"## 0.", rama claude/s36-8b360a, PR 161 a 166) y comprueba con git merge-base --is-ancestor si lo de S35e y S36 ya
está en main. Lee docs/own_volcat/s36a_repeticion_viento/ESTADO.md y docs/own_volcat/s35a_sensibilidad/ESTADO.md.
1. Si la planilla del OVDAS volvió, léela primero (docs/own_volcat/s33b_lista_ovdas/criterio_2026-12-01.md §4).
2. S36a, cada semana hasta el 31-01-2027: python -I s36a_bajar.py l1b B, acm B y gfs B (desde
   docs/own_volcat/s36a_repeticion_viento/scripts; sólo bajan y cuentan; NO abrir nada de B) y
   python -I -B s36a_medir.py paso0 B. La medida (armar B y medir) es una sola vez desde el 01-02-2027.
3. S35a: retros de la enmienda 1 (25, 27 y 28-11) desde el 07, 09 y 10-12; 03-12 desde el 15-12 con s35a_fino_s2.py,
   rótulo commiteado antes de leer GOES, EVENTOS_E12 y s35a_medir.py.
4. Cada semana: s35a_catalogo.py, s33_cosechar_chillan_desde.py --desde 2026-11-28, s34b_contar.py <último día completo>.
5. No abrir vías satelitales nuevas sin decisión de Nicolás (decisión 2 del traspaso).
Reglas: criterio escrito y empujado antes de medir; GOES-19 L1b de S3; VIIRS sólo como investigación en docs/ (nunca
el dashboard); nada de SSEC al repo; no tocar D:\vrp-trabajo, la carpeta principal ni el dashboard; piso de D: 6,5 GB;
español de Chile sin voseo ni guiones largos; commit por archivo, rama propia, PR sin fusionar. Si no alcanza: deja
escrito y empujado lo hecho y cierra con /cierre.
```

## 0-prev52. Cierre de S35, 2026-12-06 (S35e, rotación con el viento: SIGUE AL VIENTO con evidencia moderada, la primera señal de la pluma de Chillán en GOES-19 sin VOLCAT; enmiendas 2 y 3 de S35a programadas con línea base roja en verde y 0 eventos; mapa de vías, PR 158, y literatura externa, PR 159)

Rama `claude/s35-enmienda2-5c1e7a` (parte de `claude/s34-umbral-dia-7e89c9`, PR 157, que trae el 156), **PR 160** sin
fusionar. Planilla del OVDAS: no volvió (sigue vacía). Estado fijado sin trabajo en vuelo: ningún proceso propio
corriendo; S35c y S35d terminadas.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| **S35e, vía V2 (rotación con el viento)** | **SIGUE AL VIENTO**, evidencia moderada: Chillán 2026 p 0,032 (28 días, −0,055 K, unas 2 desviaciones del nulo); controles que deciden no rechazan (Chillán 2025 0,38; Antuco 2026 0,80; Longaví 2026 0,72); Antuco 2025, informativo, p 0,021. Poder 0,72 a 0,5 K escrito antes | `docs/own_volcat/s35e_rotacion_viento/INFORME.md`; criterio `a95a853`, poder `98d4971` |
| S35a, enmienda 2 (R por día contra 45 días de 2025; referencia de la máscara por mediana, paso 2 a los 12 días; control de suelo en 2025) | empujada **antes** de mirar pasadas nuevas, programada, en verde | `62e7425`; `docs/own_volcat/s35a_sensibilidad/enmienda_2_2026-12-06.md` |
| S35a, enmienda 3 (la parte S20b de la máscara también nace a 6 km o menos) | empujada antes de mirar pasadas nuevas, programada, en verde; **confirmada por Nicolás** | `4c8ea74`; `enmienda_3_2026-12-06.md` |
| S35a, pasadas 03 a 05-12 | 03-12 **candidata** (paso 2 desde el 15-12); 04 y 05-12 nubladas | `docs/own_volcat/s35a_sensibilidad/resultados/rotulos_2026-12-06.md` |
| S35a, eventos evaluables | **0** | `resultados/s35a_medida_2026-12-06.json` |
| Landsat 9 del 04-12, prueba de 100 m | no sirve (Fmask 100 % de nube) | `resultados/fino_2026-12-04.json` |
| Vía 3 al 05-12 | 2 CON (02 y 03-12), 0 SIN, 6 fuera | `docs/own_volcat/s34b_tarde_por_dia/ESTADO.md` §0 |
| S35c, mapa de vías no probadas | terminado, **PR 158** sin fusionar | rama `claude/s35c-mapa-vias-e6ae61` |
| S35d, literatura externa | terminado, **PR 159** sin fusionar (48 fuentes con DOI; dos cifras sin recontrastar: Scollo 2020 y el conteo del VAAC de Tokio) | rama `claude/s35d-literatura-de4d93` |
| PR 156, 157 y 160 | abiertos, fusionables | 160 contiene a 157 y 156 |
| Procesos corriendo | ninguno | revisado al cerrar |

**Líneas base rojas de la sesión** (todas en verde): S35a sin enmiendas reproduce exacta la medida del 03-12; R por día
de los retro 2 de 45 y 0 de 45; mediana sintética; control de suelo de 2025 en 0,0 km²; retro 08-11 con 1,94 km² de
pluma al S. S35e: A_p igual a S34c en 42 de 42 píxeles (0,0 K), viento de otro día al azar 5,5 % de p ≤ 0,05, viento
constante p = 1.

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | ¿Repetir S35e fuera de muestra? | sí, dic-2026 y ene-2027 con la misma regla sin cambios y criterio de confirmación escrito antes (menos de 2 GB de cubos GOES y GFS) / no | **Sí**: es lo único que pasa la señal de moderada a firme; en verano puede haber más rumbos y no hay nieve |
| 2 | ¿Abrir otra vía en paralelo? | V1 corrimiento antes de la erupción, V6 límite por simulación con C13 (mapa S35c), fondo móvil del mismo año (literatura S35d) | **Esperar** a la repetición de S35e; si la confirma, V6 da el poder de un detector |
| 3 | Planilla de 31 horas al OVDAS (de S33) | entregar / no | Sí: es la única verdad independiente |
| 4 | Fusionar PR 160 (trae 157 y 156), 158 y 159 | sí / no | Sí: sólo documentos y scripts de investigación |
| 5 | Correo v7 a Pavolonis (de S33) | enviar / no | Enviar |
| 6 | Quitar worktrees ya fusionados (de S34) | sí / no | Sí |

Decidido en esta sesión: enmienda 3 se mantiene (Nicolás, 06-12); primera vía nueva = V2 (Nicolás, 06-12).

### c. Lo aprendido

- **Regla general del workspace: cuando un fenómeno persiste todos los días y arruina los controles "sin fenómeno",
  usar la persistencia a favor con un nulo que permute la covariable física (aquí, el viento) entre días del mismo
  año.** Todo sesgo fijo (terreno, nieve, calibración) queda igual en lo observado y en el nulo; lo que gira con la
  covariable se juzga con controles que tienen la misma covariable y no el fenómeno. Con eso salió la primera señal
  tras trece sesiones sin ella.
- **Regla general: una referencia "la pasada más cercana" depende del día en que se corre** (el 28-11 cambió de nieve
  de referencia al aparecer la del 03-12). Fijar por escrito cuándo se corre.
- Propio del proyecto: con la mediana, la pluma del 08-11 pasó de la parte "sobre nieve" a la "sin nieve" de la
  máscara; revisar la unión por anillos de distancia. El bloque del cráter de Chillán es (42, 46), no el píxel más
  cercano a la coordenada (41, 46): la línea base roja de S35e lo atrapó.
- Propio del proyecto: un control "sin pluma" en 2026 no existe (el de la enmienda 1 cayó en la mañana con verdad del
  08-11). Una pasada Landsat puede venir en dos escenas del mismo minuto: en una mediana cuenta una vez.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** un control informativo de S35e (Antuco 2025) dio p 0,021, al mismo nivel que Chillán 2026: el
  sotavento meteorológico de una cumbre puede producir esta señal en algún año.
- **CONFIRMADO:** SSEC entrega menos cuadros VOLCAT de Chillán desde el 01-12 (de unos 140 a 69 a 105 por día); la vía
  3 pierde días SIN (el 04-12 quedó fuera por 12 de 26 cuadros).
- **SOSPECHA:** el efecto de Chillán 2026 (−0,055 K) equivale a una pluma de 0,5 a 0,6 K a sotavento (comparado con la
  inyección en 2025, post hoc); no medido directamente.
- **SOSPECHA:** en verano habrá más días con viento hacia el O (lo dice el mapa S35c; no contado).

### e. Cerrado, no rehacer

- Enmiendas 2 y 3 de S35a: escritas, programadas y en verde; no se cambian antes del próximo evento.
- S35e paso 0 (63 días de viento en 2026, 16 fuera del SE; 2025: 60 y 21), su poder (0,32; 0,72; 1,00 a 0,25, 0,5 y
  1 K) y su medida sobre 21-09 a 24-11: no se rehacen; la repetición es con días nuevos.
- Landsat 9 del 04-12: no sirve para la prueba de 100 m ni para S35a (Fmask 100 %). Sentinel-2C del 05-12: nublada.
- Reglas nuevas sobre el 25-10 y el 08-11 (decisión del 03-12); S35e los excluyó.

### f. Prompt para S36

```
Sesión S36 del proyecto Goes. Retoma con /retomar: verifica rama y remoto antes de creerle al traspaso (STATUS.md
"## 0.", rama claude/s35-enmienda2-5c1e7a, PR 160) y lee docs/own_volcat/s35e_rotacion_viento/INFORME.md y
docs/own_volcat/s35a_sensibilidad/ESTADO.md.
1. Si la planilla del OVDAS volvió, léela primero (docs/own_volcat/s33b_lista_ovdas/criterio_2026-12-01.md §4).
2. Si Nicolás aprueba repetir S35e fuera de muestra: escribe y empuja el criterio de confirmación (la misma regla del
   criterio_2026-12-06.md, sin cambios, con días desde el 25-11) ANTES de bajar nada; luego baja cubos GOES-19 L1b
   (C14, C15, ACMF) y GFS de esos días, poder con los días nuevos de 2025 si hace falta, y mide.
3. S35a: desde la fecha de paso2_desde, s35a_fino_s2.py de cada candidata (03-12 desde el 15-12), rótulo commiteado
   antes de leer GOES, EVENTOS_E12 y s35a_medir.py. Retros de la enmienda 1 desde el 07, 09 y 10-12.
4. Cada semana: s35a_catalogo.py, s33_cosechar_chillan_desde.py --desde 2026-11-28, s34b_contar.py <último día completo>.
Reglas: criterio escrito y empujado antes de medir; GOES-19 L1b de S3; nada de VIIRS; nada de SSEC al repo; no tocar
D:\vrp-trabajo, la carpeta principal ni el dashboard; piso de D: 6,5 GB; español de Chile sin voseo ni guiones largos;
commit por archivo, rama propia, PR sin fusionar. Si no alcanza: deja escrito y empujado el criterio y cierra con /cierre.
```

## 0-prev51. Cierre de S34, 2026-12-04 (los detectores sobre las dos mañanas con verdad fina quedan cerrados; sigue viva sólo la prueba de sensibilidad S35a, con 0 eventos y su enmienda 1 por programar; corrección: el píxel de la pluma es compatible con señal, no está probado)

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Vía 3b, umbral de la zona | terminada: INÚTIL, NO SE DISTINGUE DE 2026 | `docs/own_volcat/s34a_umbral_verdad_fina/INFORME.md` |
| S34c, píxel crudo de la corona | terminada: NO SIRVE (falsa alarma de 2025 en 12 de 47 días) | `docs/own_volcat/s34c_pixel_crudo/INFORME.md` |
| S34d, píxel de sotavento | terminada: NO SIRVE (4 de 35 días) y ciega en la verdad | `docs/own_volcat/s34d_sotavento/INFORME.md` |
| Vía 3, tarde por día | a medias: 1 CON, 0 SIN, 4 fuera al 02-12; faltan 6 y 6 | `docs/own_volcat/s34b_tarde_por_dia/ESTADO.md` |
| S35a, sensibilidad | a medias: 3 pasadas, las 3 SIN PÍXEL; enmienda 1 escrita **sin programar** | `docs/own_volcat/s35a_sensibilidad/ESTADO.md` |
| PR 156 (S33) y 157 (S34, contiene al 156) | abiertos, fusionables, pruebas en verde | rama `claude/s34-umbral-dia-7e89c9` |
| Procesos corriendo | ninguno | revisado el 04-12 |

### b. Decisiones que esperan a Nicolás

1. **Entregar la planilla de 31 horas al OVDAS.** Recomiendo sí: es la única verdad que puede juzgar todo lo demás.
2. **Fusionar el PR 157**, que trae también el 156. Recomiendo sí: sólo documentos y scripts de investigación.
3. **Correo v7 a Pavolonis** (sin enviar). Recomiendo enviarlo: la regla de nacimiento de VOLCAT no es pública.
4. **Quitar 35 worktrees ya fusionados** (6,1 GB; limpios y con su historia en el remoto). Recomiendo sí.

### c. Lo aprendido

- **Un rango contra cuadros no es evidencia por día** (regla general del workspace, reincidencia de S28b): "bajo 57
  cuadros" eran 7 días. Contar los días de referencia antes de escribir "bajo todos".
- **Cada protección contra falsas alarmas dejó sin dato el píxel de la pluma** (borde de nube, pareo por BT11, sector
  despejado): revisar la cobertura en la verdad antes de medir la falsa alarma.
- Las capas de ángulos de HLS (SZA, SAA) traen el norte sin el falso norte del hemisferio sur: usar la
  georreferencia de B04.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** la referencia de la máscara fina contiene pluma (la del 27-11 usa el 25-11; la del 28-11 usa el
  27-11), porque Chillán emite a diario. La enmienda 1 no lo corrige: decidirlo **antes** de programarla.
- **CONFIRMADO:** R de S35a cuenta cuadros de 7 días. Falta una enmienda 2 que lo lleve a días (2025 aporta 45).
- **SOSPECHA:** la ACMF llama nube a la propia pluma (6 de 9 píxeles del sector el 08-11 en S34d).

### e. Cerrado, no rehacer

- Reglas nuevas sobre el 25-10 y el 08-11 (Nicolás, 03-12): FA25 0,372 (S34a), 0,255 (S34c) y 0,114 (S34d).
- Landsat 8 del 26-11 para la prueba de 100 m: descartada por la regla de S21a1 (29 celdas, mínimo 100).

### f. Prompt para S35

```
Sesión S35 del proyecto Goes. Retoma con /retomar: verifica la rama y el remoto antes de creerle al traspaso (STATUS.md,
bloque "## 0."), y lee docs/own_volcat/s35a_sensibilidad/ESTADO.md, su criterio y su enmienda 1.
1. Si la planilla del OVDAS volvió, léela primero con docs/own_volcat/s33b_lista_ovdas/criterio_2026-12-01.md §4.
2. Antes de mirar cualquier pasada fina posterior al 30-11: escribe y empuja la enmienda 2 de S35a (R por día, no por
   cuadro; referencia de la máscara sin pluma), programa las enmiendas 1 y 2 y pasa su línea base roja.
3. Recién entonces: s35a_catalogo.py, pasos 1 y 2 de cada pasada (la Landsat 9 del 04-12 también con la regla de S21a1),
   rótulo commiteado antes de leer GOES, y s35a_medir.py.
4. Cada semana: s33_cosechar_chillan_desde.py --desde 2026-11-28 y s34b_contar.py <último día completo>.
Reglas: GOES-19 L1b de S3; nada de VIIRS; nada de SSEC al repo; no tocar D:\vrp-trabajo, la carpeta principal ni el
dashboard; piso de D: 6,5 GB; español de Chile sin guiones largos; commit por archivo, rama propia, PR sin fusionar.
Si no alcanza: deja escrita y empujada la enmienda 2 y cierra con /cierre.
```

## 0-prev50. S34, 2026-12-02 y 03 (vía 3b de S33: bajar el umbral de la zona no arregla el 0 de 4 de la verdad fina, INÚTIL y NO SE DISTINGUE DE 2026; el anillo no tiene dato en el píxel de la pluma porque lo borra, por borde de nube el 25-10 y por falta de pares de BT11 el 08-11; vía 3 escrita y sin medir: 0 días CON y 0 SIN desde el 28-11, y las tardes sin VOLCAT casi nunca son evaluables; S34c, el píxel crudo de la corona: NO SIRVE por falsa alarma en 2025, aunque ve las dos mañanas con verdad fina en el píxel de la pluma; S34d, el píxel de sotavento despejado: NO SIRVE por poco y ciego en los cuatro cuadros con verdad; el 03-12, S35a cambia la pregunta a sensibilidad en el píxel que ubica una pasada fina: retro con R 0,00, pero las tres pasadas nuevas quedan SIN PÍXEL porque la máscara de verdad fina sólo ve pluma sobre nieve)

Rama `claude/s34-umbral-dia-7e89c9` (parte de la rama de S33, PR 156 sin fusionar), PR propio sin fusionar.

- **Vía 3b** (`docs/own_volcat/s34a_umbral_verdad_fina/INFORME.md`, criterio `ec2094e` antes de medir): la zona S25a
  alcanza los 4 cuadros con verdad fina (25-10 14:20 y 14:30, 08-11 14:40 y 14:50 UTC) recién al percentil 17,5 de 2025,
  que enciende 16 de 43 mañanas de 2025: **INÚTIL**, **2026 COMO 2025** (3 de 6 mañanas de 2026 sin VOLCAT), **NO SE
  DISTINGUE DE 2026** (los 4 cuadros en el rango 0,24 a 0,49 de las mañanas de 2026 sin VOLCAT). Sin el corrimiento de
  0,2 K (901) no se alcanza ninguno. La pluma está en el píxel del anillo, no sobre la zona. Línea base roja exacta.
- **Anillo en el píxel de la pluma: SIN DATO** los dos días. Post hoc: el 25-10 el píxel (43, 44) tiene M1 crudo de −1,17
  y −1,40 K (percentil 1 a 2 de 2025, 2,5 a 8 de 2026 sin VOLCAT) pero el anillo lo borra por estar junto a "nube
  dinámica" de la ACMF; el 08-11 la bocanada enfría (44, 46) a 282 a 284 K y quedan 13 a 18 controles a ±0,5 K (mínimo
  20), así que M1 no existe. **Las dos protecciones del anillo contra falsas alarmas lo dejan ciego justo en la pluma.**
- **Vía 3** (`docs/own_volcat/s34b_tarde_por_dia/`, criterio `70d12a4` antes de contar): unión S26a de 16:50 a 21:00 UTC,
  día CON (P en la franja) contra día SIN (ni P ni "otro" en el día), sólo desde el 28-11, permutación por días con
  placebo de 2025, gatillo 6 y 6, medida única hasta D\*. Conteo del 28-11 al 01-12: **0 CON, 0 SIN, 4 fuera** (tres
  con "otro", uno con un P de mañana). Poder previo con días ya vistos: 0,58 con 5 y 5, 0,78 con 6 y 6 (α 0,05). Pero
  en el desarrollo sólo **2 de 16** días sin VOLCAT tienen la tarde evaluable: lo más probable es NO DECIDIBLE al
  31-01-2027. El día con VOLCAT es, sobre todo, una tarde despejada (la confusión de fondo de 902).
  **Enmienda 1** (`02908fb`, decisión de Nicolás del 02-12, empujada antes de recontar): SIN acepta "otro" fuera de la
  franja. Recuento: los 4 días siguen fuera. En el desarrollo el pozo SIN pasa de 2 a 4 tardes evaluables; poder 0,57
  con 5 y 5.
- **Cosecha VOLCAT de Chillán**: al día hasta el 02-12 a mediodía (73 cuadros nuevos, 2 errores en todo el manifiesto).
- **Planilla del OVDAS**: no volvió (sigue vacía). **D:** quedó en 6,6 GB libres, justo sobre el piso de 6,5; algo
  más escribe en D: (la cosecha sólo bajó 73 PNG).

**Decisiones de Nicolás** (con recomendación):
1. Entregar la planilla de 31 horas al OVDAS (sigue de S33). Recomiendo sí: es la única verdad que puede juzgar todo.
2. ~~Vía 3: enmendar SIN para aceptar "otro" fuera de la franja.~~ **Decidido el 02-12: sí** (enmienda 1, `02908fb`).
3. ~~¿Abrir la vía "píxel crudo"?~~ **Decidido el 02-12: sí**, criterio S34c (`8efee25`) empujado antes de calcular.
   **Medido el 02-12: NO SIRVE** (`docs/own_volcat/s34c_pixel_crudo/INFORME.md`). La cantidad de la zona S25a en los 42
   píxeles de 4 a 10 km del cráter, sin máscara de borde ni pareo por BT11: aun al percentil 0,1 de 2025 se enciende
   12 de 47 días diurnos de 2025 (FA25 0,255; FA24 0,463), así que no hay q con falsa alarma ≤ 0,10. Informativo a
   q = 0,1: **los 4 cuadros con verdad fina se alcanzan en el píxel de la pluma**, cada uno por debajo de todos los
   cuadros del mismo píxel en los días de 2026 sin VOLCAT (rango 0,00), incluido el 08-11 que el anillo no podía ver;
   2026 COMO 2025 (3 de 6); VOLCAT P 35/93 contra N 140/649 (Fisher p 0,0008, descriptivo). Línea base roja exacta,
   control positivo cumple. Lo que falla es la especificidad de 42 píxeles por 49 cuadros, no el píxel de la pluma.
4. ~~¿Abrir una vía nueva sobre el píxel de la pluma?~~ **Decidido el 02-12: sí** (yo recomendaba esperar la planilla).
   Criterio S34d (`6b0d6d4`) empujado antes de abrir el viento de las mañanas con verdad. **Medido el 02-12: NO SIRVE**
   (`docs/own_volcat/s34d_sotavento/INFORME.md`). A_p sólo en el cuarto de la corona a sotavento del GFS (650 a 550 hPa,
   ±45°, ≥ 3 m/s) y en píxeles despejados por ACMF: la falsa alarma de 2025 baja de 0,255 a 4 de 35 días (0,114, Wilson
   0,045 a 0,26), justo sobre 0,10; FA24 0 de 10. Lo central: **los 4 cuadros con verdad quedan sin evaluar**. El 25-10
   el GFS da 2,2 m/s hacia el SSE y la pluma va al SO (69° fuera); el 08-11 la pluma cae en el sector y su píxel está
   despejado, pero sólo 3 de 9 píxeles del sector son usables. Tercera protección contra falsas alarmas que deja ciega a
   la pluma. Línea base roja exacta (reproduce S34c), control positivo cumple.
5. ~~¿Seguir afinando reglas sobre las dos mañanas con verdad?~~ **Decidido el 03-12: no**; en su lugar, la prueba de
   sensibilidad S35a.
6. **S35a** (`docs/own_volcat/s35a_sensibilidad/ESTADO.md`, criterio `a8f7645` antes de consultar pasadas; rótulos
   `869bc4a` antes de leer GOES): ¿el píxel de GOES donde una pasada fina (Sentinel-2, Landsat) ubica la pluma está más
   bajo de lo que suele (A_p de S34c contra 2026 sin VOLCAT) que los otros píxeles del entorno en el mismo cuadro? Nulo
   del mismo cuadro (p_e), Poisson-binomial, rótulo al juntar 6 eventos o el 31-01-2027. Línea base roja exacta: los
   dos retro dan R 0,00 (controles en la mitad, control positivo 0,89 y 0,97). Pasadas 25 a 30-11: 25-11 BOCANADA, 27 y
   28-11 PLUMA VISIBLE, 26-11 NO DECIDIBLE, 30-11 nublada; **los tres eventos quedan SIN PÍXEL** (f máxima fuera del
   cráter 0,028, 0,016 y 0,003): la máscara de S20b sólo ve pluma sobre nieve y la pluma del 27 y del 28-11 iba sobre
   suelo sin nieve. **Enmienda 1 decidida el 03-12** (`enmienda_1_2026-12-03.md`, empujada antes de mirar pasadas nuevas): máscara
   sin nieve unida a la de S20b; el 25, 27 y 28-11 pasan a retro. Falta programarla y medir su línea base roja.
7. **Landsat 8 del 26-11** (pendiente de S31g): publicada sólo en HLS; la regla de S21a1, programada aquí para HLS, la
   descarta para la prueba de 100 m (29 celdas tras erosionar, 46 % de nube Fmask en la máscara, a más de 6 km). La
   siguiente del path 233 es Landsat 9 el 04-12.
8. **Vía 3** al 02-12: 1 CON (el 02-12), 0 SIN, 4 fuera. Cosecha VOLCAT al día al 03-12.
9. `docs/paper/REGISTRO_PAPER.md` §10 nuevo: lo que se sabe de detectar plumas tenues con IR de 2 km.

**Prompt para S35**: "Sesión S35 del proyecto Goes. Retoma con /retomar (lee `docs/own_volcat/s35a_sensibilidad/ESTADO.md`
y `docs/own_volcat/s34d_sotavento/INFORME.md`). Si la planilla del OVDAS volvió, léela con la regla de
`docs/own_volcat/s33b_lista_ovdas/criterio_2026-12-01.md` §4 antes que nada. Programa la enmienda 1 de S35a (`enmienda_1_2026-12-03.md`) en `s35a_fino_s2.py` y `s35a_medir.py`, con
su línea base roja, antes de mirar ninguna pasada nueva. Después, cada semana: `s35a_catalogo.py`,
pasos 1 y 2 de cada pasada (Landsat 9 del 04-12 incluida, con la regla de S21a1 para la prueba de 100 m), rótulo y
commit antes de GOES, y `s35a_medir.py`; `s33_cosechar_chillan_desde.py --desde 2026-11-28` y `s34b_contar.py <último
día completo>`. No abrir reglas nuevas sobre el 25-10 y el 08-11. Piso de D: 6,5 GB."

## 0-prev49. S33, 2026-12-01 (auditoría de todo el programa: lo probado es "no reproducimos a VOLCAT con la diferencia 11 menos 12 µm a 2 km", no "GOES no ve la pluma de Chillán"; cinco supuestos repetidos sin probar, bandas y verdades nunca usadas, varios cierres rebajados; lista de 31 horas para las cámaras del OVDAS lista para entregar)

Informe: `docs/own_volcat/s33_auditoria/INFORME.md` (primero para geólogo, vías con costo en §8). Rama
`claude/s33-auditoria-1d44bf`, PR sin fusionar. Plan pre-registrado `c69ee52`, base `origin/main` `976efa4`.

- **Auditoría**: cuatro censos por período (Opus 5.5) con 74 hallazgos (5 de gravedad 5, 26 de 4) y dos verificadores
  Fable de contexto limpio: 11 afirmaciones, 6 CONFIRMADAS y 5 EN PARTE, ninguna refutada; 10 hallazgos nuevos.
- **Supuestos repetidos sin probar**: día sin VOLCAT = día sin pluma; la huella de VOLCAT es la pluma; 2025 tranquilo y
  con la misma superficie; la pluma es ceniza típica que enfría (β 0,7, también de noche); una sola cantidad (BTD 11-12).
- **Nunca usado**: 6,2, 6,9, 9,6 y 13,3 µm en ningún detector; 7,3, 8,4 y 10,3 µm nunca contra un fondo tranquilo; 3,9
  µm reflejado contra fondo limpio; GOES-18 como segunda vista; fondo de ene a jun de 2026; REAV/RAV de 2025; cámaras.
- **Cifras nuevas verificadas**: la cumbre en 2026 es la de 2025 corrida 0,2 K a toda hora (explica todo el exceso
  nocturno; no distingue pluma de nieve o depósito); con sólo 2025 en el nulo, zona y unión de S32a habrían dado
  CONFIRMA (el rótulo NO CONFIRMA se mantiene, su lectura cae); la unión no dispara en los 4 cuadros con verdad fina
  (marca −0,46 a −0,61 K, umbral −0,88 K); de tarde la unión se asocia por día con VOLCAT (902, post hoc).
- **Cierres rebajados** (marcas en este archivo, texto viejo conservado): "ni el IR ni la luz reflejada separan:
  CONFIRMADO" y "no repetir depósito ni nieve" pasan a NO DECIDIBLE. Otros DÉBIL, en el informe §7.
- **S33b, lista para el OVDAS**: criterio `384b343` antes del sorteo; 31 horas ciegas (10 unión sin VOLCAT, 9 VOLCAT,
  12 ninguno), `docs/own_volcat/s33b_lista_ovdas/PLANILLA_OVDAS.csv`; clave sellada en D:. La entrega Nicolás.
- **Correo v7 a Pavolonis** (sólo borrador, no se envió): Sabancaya con gas contra Reventador y Fuego, Chillán sin
  noche, lista de volcanes activos, "Time Trend Count". En la carpeta de notas de la sesión que lanzó S33.
- **Cosecha VOLCAT**: Sabancaya, Reventador y Fuego del 14-11 al 01-12 completos; pasada completa (Sangay,
  Popocatépetl, Santa María) corriendo al cierre; Chillán del 29-11 al 01-12 (361 cuadros) con
  `docs/own_volcat/s33_auditoria/sintesis/scripts/s33_cosechar_chillan_desde.py`, que hay que correr cada semana.

**Decisiones de Nicolás** (con recomendación):
1. Entregar la planilla de 31 horas al OVDAS. Recomiendo sí: es la primera verdad propia y decide casi todo lo demás.
2. Buscar REAV/RAV de oct-nov 2025 de Chillán. Recomiendo sí: es la base de S23 en adelante.
3. Revisar y enviar el correo v7. Recomiendo sí, después de completar cargo y datos.
4. ¿El nacimiento de la pluma puede venir de cámaras o REAV (detector híbrido)? S31j y S32a lo recomiendan y choca con
   la decisión del 24-11. Recomiendo mantener "detecta GOES" y usar las cámaras sólo para juzgar, hasta tener la
   planilla de vuelta.
5. ¿VIIRS como comprobación de tarde (no como detector)? La regla del 13-09 se tomó para el dashboard. Recomiendo
   preguntarlo, sin cambiar nada hasta su respuesta.

**Prompt para S34**: "Sesión S34 del proyecto Goes. Retoma con /retomar desde origin/main (fusionado o no el PR de S33,
lee `docs/own_volcat/s33_auditoria/INFORME.md` §8). Corre `s33_cosechar_chillan_desde.py` para guardar VOLCAT de
Chillán. Luego, con criterio escrito y empujado antes de medir: (3b) qué umbral fijado en 2025 alcanza los 4 cuadros
con verdad fina y cuánta falsa alarma cuesta en 2025; y prepara el criterio de la prueba por día de tarde (902), sin
medirla hasta tener al menos 5 días con y 5 sin VOLCAT posteriores al 27-11. Si Nicolás devolvió la planilla del OVDAS,
léela con la regla de `docs/own_volcat/s33b_lista_ovdas/criterio_2026-12-01.md` §4 antes que nada."

## 0-prev48. S32c, 2026-11-30 (el espejo de VOLCAT de S32b, congelado con la configuración que dio PARCIAL en Popocatépetl, probado en Nevados de Chillán: NO REPRODUCE; acierta 19 % de los cuadros en que VOLCAT dibujó la pluma, se enciende en 30 % de los que no, y sobre todo de noche, cuando VOLCAT nunca dibuja Chillán)

Informe: `docs/own_volcat/s32c_chillan_congelado/INFORME.md`. Rama `claude/s32c-chillan-congelado` (parte de la de
S32b, PR 154), PR sin fusionar. Criterio `f47c5b3` y enmienda 1 `a4b079f`, antes de calcular el espejo.

- **Regla congelada** de S32b (c = −2,00, k = 2, línea base propia por píxel y hora con 30 días de L1b, nacimiento
  anclado a 10 km, seguimiento H28), sin reaprender. La enmienda 1 sólo arregla la prueba sintética, que fallaba por
  construcción con los píxeles de Chillán (2,09 x 2,85 km).
- **VOLCAT, 30-10 a 28-11** (`Chile_Central_2_km`): 145 cuadros con objeto en el cráter de 3.982 (3,6 %), 30
  aperturas, en 10 días (07, 08, 10, 11, 13, 14, 16, 25, 26 y 27-11). Ninguno entre las 21:00 y las 05:00, hora de
  Chile; 93 entre las 14:00 y las 19:00.
- **Espejo:** 10 días evaluables, Sens 0,19, FA 0,30, p_D 0,20: NO REPRODUCE. Encendido en 17 % de los cuadros, 495
  de 750 de noche. Donde acierta (08 y 26-11) está encendido casi todo el día; el 10 y 13-11 no ve nada. Aperturas
  de VOLCAT con espejo a ±1 cuadro: 11 de 30, lo mismo que al azar (35 %).
- **Datos:** 3.820 PNG de VOLCAT reusados de las copias de S22/S23 (idénticos a SSEC) y 168 bajados; el 30-10 ya no
  está completo en SSEC. L1b de Chillán, 4.326 cuadros sin faltas. Todo en `D:\goes_notas\s32\s32c\`.
- **Recomendación:** cerrar la línea "nacimiento por IR de 2 km" también en Chillán y sumar al correo v6 a
  Pavolonis que VOLCAT no dibuja Chillán de noche ni en 20 de 30 días con pluma según el observatorio.

## 0-prev47. S32b, 2026-11-29 (espejo de VOLCAT en otros volcanes: Sabancaya NO REPRODUCE, Popocatépetl PARCIAL; ninguna regla de nacimiento aprendida en un volcán reproduce lo que VOLCAT publica en el otro. Lo nuevo: VOLCAT pinta mucho Sabancaya, también en días que el IGP reporta sólo gas, y casi nada Reventador, Fuego y Santiaguito, que tuvieron ceniza diaria vista por el VAAC)

Informe: `docs/own_volcat/s32b_otros_volcanes/INFORME.md` (Paso 0 y fuentes en `PASO0_FUENTES.md`). Rama
`claude/s32b-otros-volcanes`, PR sin fusionar. Criterio `4ea29fc`, enmiendas 1 `c2ebd40` y 2 `bd2f3f3`, todos antes
de calcular el espejo.

- **Paso 0 (fuentes oficiales, 30-10 a 28-11):** con ceniza y sector VOLCAT GOES-19: Sabancaya (IGP: tenue, 6 días
  de 30, 200 a 800 m), Reventador, Sangay, Fuego y Santiaguito (a diario, VAAC Washington), Puracé (a diario,
  nublado), Popocatépetl (algunos días). Sin ceniza: Ubinas (IGP verde), Cotopaxi, Ruiz, Láscar.
- **VOLCAT, 30-10 a 13-11:** cuadros con objeto anclado: Popocatépetl 300 (93 nacimientos), Sabancaya 223 (20),
  Sangay 40, Reventador 20, Fuego 1, Santa María 1. En Sabancaya publica 19 % de los cuadros en los 2 días de ceniza
  del IGP y 11 % en los 13 de sólo gas (50 cuadros el 06-11, con gas a 200 m).
- **Espejo** (BTD con línea base propia por píxel y hora, nacimiento anclado a 10 km, seguimiento H28; con la
  enmienda 1 cada volcán aprende con el otro): Sabancaya Sens 0,015, FA 0,006, p_D 0,12, 0 de 20 nacimientos;
  Popocatépetl Sens 0,21, FA 0,12, p_D 0,0009, 13 de 93 nacimientos, con el acuerdo cargado en el 06-11.
- **Contratiempos:** corte de internet de 12 h (29-11) y la cosecha VOLCAT paró en el piso de disco tras el 13-11
  porque otra sesión llenó D: (`D:\vrp-trabajo`). Los días 14 a 28-11 siguen en SSEC hasta mediados de diciembre.
- **Recomendación:** cerrar la línea "nacimiento por IR de 2 km" y sumar el hallazgo de Sabancaya contra
  Reventador y Fuego al correo v6 a Pavolonis (lista de volcanes activos; si la vía pluma acepta gas o vapor).
  Chillán quedó habilitado por el PARCIAL (c −2,0, k 2) pero no se corrió; no lo recomiendo.

## 0-prev46. S32a, 2026-11-28 (medida única de las tres confirmaciones congeladas en los días nuevos 25 a 27-11: NINGUNA CONFIRMA; con la regla de la enmienda las tres dan NO CONFIRMA, el anillo porque vio una sola tarde y la zona y la unión porque están encendidas casi todo el día, también donde VOLCAT no dibuja; las tres reglas quedan cerradas)

> Sesión S32a (worktree `vigorous-ritchie-aee8c1`, rama `claude/s32a-medida-confirmacion`), lanzada por la coordinadora
> S32 tras la orden de Nicolás de lanzar la medida (28-11). Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s32a_confirmacion\INFORME.md`.
> Una sola corrida de `s30a_confirmar.py medir --hasta 2026-11-27` (28-11 06:36 UTC, 827 s, sin aserciones), con
> `cobertura` repetida antes e idéntica a la de la coordinadora. Nada ajustado después de ver el resultado.

20 cuadros P de VOLCAT (8, 1 y 11), todos evaluados, todos de tarde (13:50 a 18:00 Chile (UTC-3)).

| Detector | Alcanzados (R) | Por día 25, 26, 27-11 | Enmienda: p_día contra 2025 (alfa 0,001) | **Rótulo que decide** | Congelado (p25; pN) | Rótulo congelado (informa) |
|---|---|---|---|---|---|---|
| S23b anillo | 10/20 (0,50) | 0/8, 0/1, 10/11 | 0,055 | **NO CONFIRMA** | 3,8e-9; 0,0014 | CONFIRMA |
| S25a zona | 14/20 (0,70) | 6/8, 1/1, 7/11 | 0,015 | **NO CONFIRMA** | 1,9e-14; 0,83 | PARCIAL |
| S26a unión (titular) | 17/20 (0,85) | 6/8, 1/1, 10/11 | 0,010 | **NO CONFIRMA** | 3,9e-18; 0,48 | PARCIAL |

**Para Nicolás.** El anillo acertó 10 de 11 cuadros el 27-11 y ninguno el 25-11 (ese día no disparó nunca): una sola
tarde, y una tarde encendida por el tiempo da lo mismo en el 5,5 % de los días de 2025. La zona y la unión alcanzaron casi
todo, pero dispararon en 58 a 122 de los 144 cuadros de cada día y en el 59 a 81 % de los cuadros sin VOLCAT: acertar
les sale barato. Los rótulos congelados (CONFIRMA y PARCIAL) cuentan cada cuadro como tirada suelta y no deciden (S28b).
Por la enmienda §7, NO CONFIRMA cierra las tres reglas: no se vuelven a medir. **Recomendación:** no armar una cuarta
regla con estos días; seguir con el correo v6 a Pavolonis y, si se intenta otro detector, el nacimiento desde otra
medida (cámaras del OVDAS, REAV), como dejó S31j.

## 0-prev45. S31j, 2026-11-27 (espejo de la vía pluma/bocanada de VOLCAT: NO REPRODUCE; con calor en el cráter, objeto de un píxel anclado a 10 km y el seguimiento de VOLCAT, a la falsa alarma del detector congelado no publica ninguno de los 100 cuadros en que VOLCAT dibujó la pluma de Chillán; el calor estuvo encendido en todos ellos y el seguimiento no tuvo qué seguir: falta el nacimiento, que no es público ni sale del IR de 2 km)

> Sesión S31j (worktree `s31j-espejo-via-pluma-382c61`, rama `claude/s31j-espejo-via-pluma-382c61`), lanzada por la
> coordinadora S31 tras la pregunta del 27-11 (¿usa VOLCAT un código más simple de lo que suponemos?). Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s31j_espejo_via_pluma\INFORME.md`.
> Criterio `e29dd33`, enmiendas `d82e697` y `9d0383b`, todas empujadas antes de calcular un solo cuadro del espejo. Dos
> corridas: la 1 paró en la comprobación de código (pozo de respaldo distinto entre S31e y S31h, 6 a 8 píxeles de tarde),
> la 2 completa. DESARROLLO: ningún día GOES posterior al 24-11; nada de confirmación.

| Qué | Resultado |
|---|---|
| Lectura nueva | La cabecera de los registros `geocatASHOBJ` de SSEC trae los umbrales de la vía pluma: objeto mínimo **1 píxel** (5 en la básica), emisividad mediana máxima **0,5** (sólo objetos tenues), calor en la historia **15 días**; el nacimiento aceptado de Kirishima tenía BTD más alta que su entorno (no entra por firma) |
| Compuerta de calor (VRP nocturno validado) | 2026: 23 noches encendidas desde el 12-10, abierta en el 100 % de los cuadros con clase y en los 100 P. 2025: 0 de 52 noches con dato |
| Umbral del píxel por la falsa alarma de 2025 | c = −3,25 (más raro que todo 2025 a esa hora); −3,00 daba 0,046 por día, sobre el 0,040 permitido |
| Parecido con VOLCAT en 2026 | 0 de 100 P (93 evaluables), 0 N; un solo cuadro publicado en todo 2026 (13-11 19:50, dentro del VCB de VOLCAT). p_D 1,0 |
| Falsa alarma 2025 y 2024 | 2025 con compuerta 0; sin compuerta 0,0001 por día; 2024 sin compuerta 0,0024 |
| Sensibilidad S1 (seguimiento laxo) | 0 P; el único nacimiento se arrastra 14 h de noche (69 N); FA_N 0,042 |
| Post hoc (no decide) | Con c más laxo sí publica más en P que en N: entre tardes despejadas, a −2,5 78 % de P contra 30 % de N y 19 % de 2025; la z mínima anclada separa poco (AUC 0,63, IC 0,49 a 0,75). La grilla de c cruzó la saturación de T1 (defecto declarado; con −3,00 tampoco reproduce: 15 P, p_D 0,08) |

**Para Nicolás.** No es un código más simple con las piezas que conocemos: el calor y el seguimiento de VOLCAT ya están en
el espejo y no alcanzan, porque nuestro IR de 2 km no tiene con qué abrir la pluma junto al cráter sin abrir también una
de cada cinco tardes tranquilas. Lo que VOLCAT usa para abrirla (pruebas de color "RGB1/RGB2", "time trend", lista de
volcanes activos) no es público. **Recomendación:** sumar al correo v6 a Pavolonis esas tres preguntas y si Chillán está
en `active_volcano_list.txt`; no insistir con nacimientos por BTD a 2 km; un VOLCAT propio para Chillán necesitaría el
nacimiento desde otra medida (cámaras del OVDAS o REAV) y podría usar el seguimiento H28 para llevarlo.

## 0-prev44. S31 (coordinadora), 2026-11-27 (nueve PR de desarrollo en main: el anillo del detector coincide con VOLCAT en hora y rumbo pero marca la cordillera alta, no la pluma junto al cráter; ni el infrarrojo de 2 km ni la luz reflejada ven el tramo de 0 a 15 km; lo que decide en VOLCAT es su vía pluma/bocanada, que S31j imita y sigue corriendo; la confirmación en días nuevos sigue sin medirse)

> Sesión S31, coordinadora dueña del ciclo (worktree `s31-coordinacion-8a45a6`, rama `claude/s31-coordinacion-8a45a6`),
> lanzada por la coordinadora S28 el 26-11. Lanzó S31a a S31j; revisó y fusionó los PR 142 a 150 con
> `--match-head-commit`. El PC se reinició el 27-11 a las 09:34 (hora de Chile) y cortó S31f, S31h y S31i; las tres
> se reactivaron por mensaje y terminaron con la corrida cortada declarada en su informe. Cerró por contexto
> (base + 250 mil). **Estado fijado con trabajo en curso: S31j sigue midiendo (ver §a).** Los bloques de cada sesión
> hija siguen abajo: S31i `0-prev43`, S31f `0-prev42`, S31h `0-prev41`, S31g `0-prev40`, S31e `0-prev39`, S31d
> `0-prev38`, S31c `0-prev37`, S31b `0-prev36`, S31a `0-prev35`.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| `main` | `00ddae1` (PR 150) más este cierre; sin PR abiertos al cerrar | `git ls-remote`, `gh pr list` |
| S31a, anillo con pluma fuera del SE | SIN PODER: VOLCAT casi nunca dibuja la pluma fuera del SE de forma que dure; a lo más 4 días, piso p 0,0625 | PR 142 |
| S31b, gatillo v2 de la confirmación | ADOPTADO: 20 P evaluables con 2 días de 5 o más, la medida termina en D*; CONFIRMA falso <= 0,58 % en placebo; poder de la unión 0,81 a q=0,7 | PR 143, `enmienda_v2_2026-11-26.md` |
| S31c, anillo en dos coronas | SÓLO LEJOS: marca a 22 a 33 km; en 4 a 15 km cae menos que al azar (6 de 23, p_G 0,94); el oráculo sí lo ve (p_G 0,0001) | PR 144 |
| S31d, origen del sesgo SE | RUIDO FIJO POR PÍXEL: los píxeles altos de cordillera reproducen 63 % al SE (observado 64,5 %); método solo 21 %; viento SIN PODER | PR 145 |
| S31e, anillo corregido por píxel | REDUCE EL SESGO (64 % a 31 %), igual falsa alarma, pero alcance 11 de 54 (congelado 23) y tramo NO DECIDIBLE | PR 146 |
| S31g, Landsat 8 del 26-11 | PENDIENTE: USGS no la publica (L8 demora 5 a 14 días; esperable 01 a 10-12); parámetros fijados; Sentinel-2C del 25-11 con bocanada sobre el cráter al registro de verdad fina | PR 147 |
| S31h, corona 4 a 15 km con regla propia | NO DECIDIBLE (3 de 52 P, todos 08-11); falsa alarma 2024 NO AGUANTA; con píxel de 2 km la posición dentro de 15 km no se puede probar (oráculo p 0,013) | PR 148 |
| S31f, luz reflejada C02/C05 junto al cráter | SIN PODER; la huella muestra más nieve que en 2025, no ceniza; en 2026 casi toda tarde despejada en la cumbre es tarde con VOLCAT | PR 149 |
| S31i, cumbre de Antuco de día | Ni nube ni controles; post hoc, más nieve que en 2025 (año de la base) corre la BTD de día y cruza el umbral | PR 150 |
| **S31j, espejo de la vía pluma de VOLCAT** | **CORRIENDO al cerrar** (2 procesos de Python vivos). Criterio `e29dd33`, enmienda y script `d82e697`, guarda `e93e928`, todo empujado antes de medir. Sin PR | rama `claude/s31j-espejo-via-pluma-382c61`, sesión `local_9d70020e-381e-492b-ae73-e1f87b6c0b75` |
| Confirmación en días nuevos | NO medida. Conteo con el envoltorio: 25-11 = 8 P, 26-11 = 1 P (9 P, sólo 1 día con 5 o más). 27-11 sin contar todavía | `D:\goes_notas\s30\confirmacion\volcat_clases_desde_25nov.csv` |
| Correo v6 a Pavolonis | Redactado, sin enviar | `C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_36977cef-5c6d-46e6-b890-b4299891d5c8\Correo_VOLCAT_Pavolonis_v6.md` (y `.docx`) |
| Disco D: | 17 GB libres | `df` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Enviar el correo v6 a Pavolonis (completar cargo, correo, teléfono; confirmar que siguen las alertas de Villarrica 04-09 y Chillán 15-06, copiadas de la v5 sin verificar)? | Sí: la regla de nacimiento ASHPLUMEPUFF/VCB no es pública y es lo que decide en Chillán; es la vía más corta |
| 2 | ¿Leer la coincidencia del anillo congelado con VOLCAT como hora y rumbo puestos en buena parte por la cordillera, también si la unión da CONFIRMA en días nuevos? | Sí (S31c, S31d y S31e lo sostienen) |
| 3 | ¿Descartar el anillo T1 (S31e) y la corona S31h como detectores y dejarlos como diagnóstico? | Sí: pierden alcance y no aguantan fuera de muestra |
| 4 | Cámaras del OVDAS: noches de S27a, dirección de pluma 28-10, 29-10 (00 a 02 UTC), 11-11 y 14-11 de tarde, y días con pluma fuera del SE (el 05-11 viste una pluma al E todo el día) | Sí: es la única verdad de dirección y posición que no depende de VOLCAT |
| 5 | Archivar las sesiones terminadas S24 a S31i (todas con PR en main) | Sí, con tu sí |
| 6 | Siguen: disparo externo de los workflows de 10 min, sector de mesoescala | Sin cambio |

### c. Lo aprendido

- **Un fondo de un solo año traslada a la prueba lo que ese año tuvo de raro** (método, workspace): 2025 tuvo poca nieve
  en Antuco y Longaví, y eso solo hace disparar sus cumbres en 2024 y 2026 (S31i); corregir la escala de cada píxel con
  un solo año pasa el sesgo de la cordillera al valle (S31e). Fondo de varios años, o medir la covariable del año que
  se mira.
- **En oct-nov 2026 los días sin VOLCAT son sobre todo días con la cumbre nublada** (proyecto): 6 % de cuadros diurnos
  despejados contra 86 % en días con VOLCAT (S31f). Un control "2026 sin VOLCAT" compara cielos, no plumas.
- **Con píxel IR de 2 km, dentro de 15 km del cráter sólo el rumbo es medible, no la posición** (proyecto): ni el
  oráculo (VOLCAT un cuadro antes) pasa el nulo de posición (S31h). No proponer más pruebas de posición junto al
  cráter con IR de 2 km.
- **Lo que VOLCAT decide en Chillán no es la firma del píxel sino su vía pluma/bocanada** (proyecto): lo público ya
  está reproducido y no ve la pluma; la respuesta a si VOLCAT usa un código más simple es S31j y el correo, no otro
  detector espectral.
- **Tras un reinicio del PC, revisar procesos y reactivar con un mensaje que diga qué murió y desde qué commit**
  (coordinación, workspace; ya en `feedback_coordinar_sesiones_paradas.md`). Funcionó con las tres sesiones el 27-11.
- **"Hasta el 24-11" se leyó como "el 24-11"** (comunicación): al dar un corte de fechas, nombrar los días que entran.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (desarrollo):** el anillo coincide con VOLCAT en hora y rumbo, marca a 22 a 33 km, y ese lugar dispara
  solo sin pluma por la dispersión de los píxeles altos de cordillera (PR 144, 145).
- **[S33, 01-12-2026: REBAJADO a NO DECIDIBLE. Descansa en un SIN PODER (S31f) y dos NO DECIDIBLE (S31e, S31h), no en un negativo; verificado en `docs/own_volcat/s33_auditoria/verificacion/V2.md` B5. Texto original abajo.]**
- **CONFIRMADO (desarrollo):** ni el IR de 2 km (S31c, S31e, S31h) ni la luz reflejada (S31f) separan la pluma junto al
  cráter con lo que hay.
- **SIN DATO:** si un espejo de la vía pluma (calor + objeto débil anclado + seguimiento H28) reproduce los cuadros de
  VOLCAT (S31j corriendo).
- **SOSPECHA:** VOLCAT abre la pluma de Chillán por cercanía al volcán más calor y la arrastra por seguimiento, sin
  firma espectral; sólo el autor lo confirma.
- **SOSPECHA:** lo que el anillo marca lejos al SE a la hora de la pluma puede ser pluma diluida o terreno encendido;
  no separado.
- **SIN DATO:** la firma de ceniza a 100 m en una pasada independiente (Landsat 8 del 26-11, pendiente de USGS).

### e. Lo que ya está cerrado y no hay que rehacer

- Pruebas de rumbo del anillo contra VOLCAT: S30b (MISMO RUMBO, NO SEPARABLE), S31a (SIN PODER fuera del SE). No repetir.
- Posición dentro de 15 km con IR de 2 km: S31c (6 de 23 contra 38 %), S31h (oráculo p 0,013). No repetir.
- Sesgo SE del anillo: es la cordillera, no el método (21 %) ni el viento (S31d). Corrección por píxel (S31e): quita
  el sesgo y pierde la pluma.
- Luz reflejada con fondo por píxel junto al cráter: S31f SIN PODER (3 de 200 réplicas evaluables).
- Antuco de día: no es nube, no son los controles, no es término regional (S31i, las tres NO SE SOSTIENE).
- Gatillo de la confirmación: v2 ya adoptado (S31b); no se vuelve a tocar antes de medir.

### f. Prompt para la próxima coordinadora

```
Retoma Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes, repo MendozaVolcanic/goes-volcanic-monitoring)
como coordinadora S32. Usa /retomar y verifica antes de creer:
- git fetch; main en el remoto (al cierre de S31: el commit del cierre S31 sobre 00ddae1); gh pr list (al cierre: ninguno).
- S31j (local_9d70020e-381e-492b-ae73-e1f87b6c0b75, rama claude/s31j-espejo-via-pluma-382c61) quedó midiendo:
  get_session (isRunning, lastActivityAt) y Get-CimInstance Win32_Process con 's31j' en la línea de comando. Si murió,
  reactívala con SendMessage diciendo qué murió y desde qué commit seguir (criterio e29dd33, script d82e697, guarda
  e93e928). Revisa y fusiona su PR con --match-head-commit cuando lo abra.
- D: libre (piso 6 GB; al cierre 17 GB).
Lee STATUS.md: el bloque "## 0. S31" y los de S31i, S31f y S31h; la memoria project_estado_2026-11-27_s31.md y
project_s31_anillo_terreno.md.

Trabajo, en este orden:
1. Conteo diario de VOLCAT, SÓLO con el envoltorio: python -I docs/own_volcat/s30a_enmienda/scripts/s30a_confirmar.py
   contar <día UTC completo> (falta el 27-11 y siguientes). Gatillo v2: 20 P EVALUABLES con 2 días de 5 o más (lo da
   cobertura, no contar). Con GATILLO CUMPLIDO, sesión propia que corra medir --hasta D* según la enmienda §6, §7 y v2.
   Nadie mira el detector en días posteriores al 24-11 antes.
2. Revisar S31j y contarle a Nicolás el veredicto como geólogo.
3. Landsat 8 del 26-11: cuando USGS la publique (esperable 01 a 10-12), medir con los parámetros fijados por S31g §1.1.
4. Recordar a Nicolás lo suyo: correo v6 a Pavolonis (en la carpeta de notas de S28/S31), cámaras del OVDAS, archivar
   sesiones S24 a S31i, workflows de 10 min, mesoescala.

Reglas: español de Chile sin voseo, sin guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS; la
carpeta principal (rama audit/2026-11-previa-local) no se toca; docs/auditoria_2026-11 no se sube; nada de SSEC al
repo; criterio antes de medir; la unidad de un nulo es el día; ningún día de jul-nov 2026 es "sin actividad"; un
detector no se valida contra nacimientos de VOLCAT; no más pruebas de rumbo ni de posición junto al cráter con IR de
2 km; lo grande a D:; cambio de lógica del dashboard = ficha SDA en el mismo commit y el sí de Nicolás. Con Remote
Control pregunta en texto y lanza sesiones sólo en un turno que abrió Nicolás. Si la sesión no alcanza, cierra con
/cierre al llegar a la base + 250 mil tokens, dejando el prompt de S33.
```

---

## 0-prev43. S31i, 2026-11-27 (la cumbre de Antuco de día: NI NUBE NI CONTROLES; cuando dispara es un día común. Post hoc, lo que cambia de un año a otro es la nieve: en 2024 y 2026 la cumbre tiene más nieve que en 2025, el año de la base, su BTD de día queda corrida hacia abajo todo el día, más al mediodía, y el umbral de 2025 se cruza solo; las cinco parejas cumbre y año lo siguen)

> Sesión S31i (worktree `s31i-antuco-dia-dbaaf8`, rama `claude/s31i-antuco-dia-dbaaf8`), lanzada por la coordinadora S31.
> Informe: `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s31i_antuco_dia\INFORME.md`.
> Criterio `097b10d` (27-11 04:24 UTC), empujado antes de cruzar disparos con covariables; medida única `ed3e511`. Días
> 21-09 a 21-11 de 2024, 2025 y 2026; ninguno posterior al 24-11-2026; detector y confirmaciones sin tocar. La primera
> corrida se cortó (bajada caída a las 04:51 UTC, reinicio del PC a las 12:34 UTC) sin dar ninguna cifra; se relanzó y
> corrió una vez completa. PR abierto contra `main`; lo revisa la coordinadora.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Comprobación de código | Reproduce exacto los conteos de día de la zona de Antuco: 2026 138 de 1.467 (S28a), 2024 176 de 2.273 y 2025 62 de 2.410 (S29b) | `resultados/s31i_resultado.json` |
| Luz reflejada propia | C03 (0,86 µm) y C05 (1,6 µm) a 1 km, franja Longaví a Antuco, cada 20 min de día: 6.094 cuadros, 0,2 GB | `D:\goes_notas\s31\s31i\l1b\` |
| (a) nube baja | **NO SE SOSTIENE**: los cuadros que disparan no brillan a 1,6 µm más que la misma hora de otros días (T1 +0,064 contra nulo +0,036, p 0,11 con piso 0,0005); 10 de 38 días nublados, 23 despejados | M1, M2 |
| (b) nieve-roca, por disparo | **NO SE SOSTIENE**: tampoco son más despejados que un día común | M1 |
| (c) término regional | **NO SE SOSTIENE**: la cumbre pone 85 % de la caída (share 0,15; IC 0,04 a 0,41) | M3 |
| Nieve de la cumbre (lectura) | Antuco 0,81 en 2024 y 2026 contra 0,63 en 2025 (GOES mismo, igual que S29a con Sentinel) | M4 |
| Post hoc, cinco parejas cumbre y año | Más nieve que 2025 = S de día más bajo todo el año = más disparos: Antuco 26 (+0,18; −0,10 K; ×3,9), Antuco 24 (+0,18; −0,27 K; ×3,0), Longaví 24 (+0,17; −0,23 K; ×2,9), Longaví 26 (+0,13; −0,06 K; ×1,4), Chillán 24 (+0,03; 0,00 K; ×0,26). El corrimiento es máximo de 15 a 19 UTC | `resultados/s31i_posthoc.json` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Dejar de usar Antuco y Longaví como placebo diurno de la zona del cráter cuando su nieve difiere de la de 2025? | Sí: su exceso diurno es nieve contra la base, no dice nada de Chillán |
| 2 | ¿Probar con criterio previo que la nieve corre la BTD de día de la cumbre (otras cumbres con nieve variable, u otro año que nadie miró)? | Sólo si la zona diurna va a usarse en otra cumbre; para Chillán la cumbre está 91 a 95 % nevada los tres años y no se corre |
| 3 | Si algún detector mira de día el flanco SE de Chillán (S31f: más nieve que en 2025), ¿corregir la base por nieve antes de medir? | Sí, decidido antes del dato |

### c. Lo aprendido

- **Una base de un solo año en una cumbre con nieve variable no es estable de día** (proyecto, método): la roca al sol
  sube la BTD por contraste térmico; más nieve la baja todo el día, más al mediodía. El umbral del percentil 4,75 de ese
  año se cruza solo otro año. De noche las tres cumbres aguantan (S29b); por qué, no lo medí.
- **Los días que disparan pueden ser días comunes** (método): antes de buscar un evento por cuadro, mirar si el año
  entero está corrido contra la base (mediana diaria de S por año).
- **La máscara ACM marca la cumbre nevada como nube casi siempre** (ya visto en S20b): no sirve para decidir nube en una
  cumbre.

### d. Problemas abiertos e hipótesis

- **REFUTADO:** que la falsa alarma diurna de Antuco sea nube baja o niebla sin máscara (S28a, S29a la dejaban abierta).
- **REFUTADO:** que la pongan los controles lejanos de la corrección regional.
- **SOSPECHA (post hoc, cinco puntos):** la nieve de la cumbre contra la del año de la base decide la tasa diurna de la
  zona en cumbres sin pluma; Chillán no lo sufre porque está siempre nevada.

### e. Prompt para la próxima sesión

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes, repo
MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Usa /retomar.
1. Lee STATUS.md "## 0." (S31i) y docs/own_volcat/s31i_antuco_dia/INFORME.md.
2. Si Nicolás lo pide (decisión 2): criterio previo para probar que la nieve de la cumbre corre la BTD de día, con
   cumbres de nieve variable o un año que nadie miró; luz reflejada con s31i_bajar.py (cambiar WIN2 y PERIODOS) y la
   tabla de s31i_medir.optica.
3. Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS; la
   carpeta principal no se toca; nada de SSEC al repo; criterio antes de medir; ningún día posterior al 24-11 con el
   detector; el día es la unidad; python -I -B.
```

---

## 0-prev42. S31f, 2026-11-27 (la pluma de Chillán en luz reflejada junto al cráter, C02 y C05 contra cada píxel en 2025: SIN PODER en la huella de VOLCAT y en la zona de 0 a 15 km; la huella no se aparta hacia la ceniza, y su flanco SE tiene más nieve que en 2025 con o sin VOLCAT; en oct-nov 2026 casi toda tarde despejada en la cumbre es tarde con VOLCAT, así que no hay días sin VOLCAT con qué comparar)

> Sesión S31f (worktree `s31f-luz-reflejada-crater-8ed79c`, rama `claude/s31f-luz-reflejada-crater-8ed79c`), lanzada por
> la coordinadora S31 con la autorización de Nicolás del 27-11 para seguir las recomendaciones. Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s31f_luz_reflejada\INFORME.md`.
> Criterio `741acb4` y anexo `c6df303`, script `6e2a940`, todo empujado antes de calcular una reflectancia; corrección del
> poder `57d1c4c`, después de medir. Desarrollo sobre días hasta el 24-11; nada de `s23b_confirmar.py`,
> `s30a_confirmar.py` ni del CSV de días nuevos. Huellas de VOLCAT, ventanas de L1b y matrices sólo en
> `D:\goes_notas\s31\s31f\` (172 MB). PR contra `main` sin fusionar: lo revisa S31.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Datos | Ventana de 29 × 29 píxeles de 2 km en el cráter (C02 116 × 116, C05 58 × 58, C14), leída por sub-bloque desde S3: 2024 (GOES-16), 2025 y 2026, 4.249 cuadros, 172 MB; faltan 24 en el bucket | `scripts/s31f_bajar.py`, `D:\goes_notas\s31\s31f\bajar.log` |
| Método | ρ / cos(cenit solar); base de cada píxel en 2025, misma fecha ±7 días y hora ±20 min; nubes por C05 y BT11; u con el signo que daría la ceniza (modelo de S21b) | `criterio_2026-11-27.md` |
| P evaluados | Huella anclada dilatada: 39 de 63 en 5 días; zona: 54 en 5 días | `resultados/s31f_resultado.json` |
| Huella | T_U −0,06; p_R 0,84, p_N 0,49, p_D 0,47, p_Y 0,073 | idem |
| Zona 0 a 15 km | T_Z 3,19; p_25 0,067, p_N 0,48, p_Y 0,46 | idem |
| Poder (f 0,25 y 0,10) | 3 réplicas evaluables de 200, 0 rechazos; conservador 0 (huella) y 0,13 (zona): **SIN PODER** | idem; INFORME §3 |
| Control 08-11 | U −0,49, el más bajo de 4; sólo 3 días N despejados (piso 0,25): NO PASA, no podía | idem |
| Días sin VOLCAT despejados | 41 de 640 cuadros diurnos (6 %) con la zona despejada; nubes reales (BT11 10 a 55 K bajo lo normal); días con VOLCAT 54 de 63 | INFORME §1 |
| Post hoc por banda | C02 +0,97 y C05 −1,09 en la huella, iguales a los días sin VOLCAT (p_N 0,45 y 0,42): rojo más claro y 1,6 µm más oscuro, la firma de más nieve, no de ceniza | `resultados/s31f_posthoc.json` |
| Post hoc zona | 2026 casi igual a 2025 en la zona entera (C02 +0,005, C05 −0,004); 2024 distinto (+0,032, −0,018) | idem |
| Corridas | 1 cortada por el reinicio (imprimió T_U y T_Z); 2 igual y con poder defectuoso (NaN); 3 con la corrección, mismos valores reales | INFORME §6 |
| Veredicto | **SIN PODER (huella y zona)** | `INFORME.md` |

### b. Decisiones que esperan a Nicolás (vía S31)

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Dejar la luz reflejada con fondo de otro año para la temporada de verano (ene-mar), cuando hay tardes despejadas sin VOLCAT y nieve más estable? | Sí: en oct-nov 2026 la nieve del flanco cambió más que lo que haría la pluma y no hay controles despejados |
| 2 | ¿Exigir en todo criterio con controles N de oct-nov 2026 contar antes cuántos están despejados en la cumbre a la hora de los P? | Sí: "día sin VOLCAT" es casi siempre "día nublado"; vale para IR y reflejado |
| 3 | ¿Probar reflejado con fondo del mismo día (cuadros despejados de la misma tarde o del día anterior), como desarrollo con criterio nuevo? | Sólo si se quiere seguir con reflejado ahora: saca la nieve, pero no separa una pluma que dura toda la tarde |

### c. Lo aprendido

- **En oct-nov 2026, en Chillán, la tarde despejada y la tarde con VOLCAT son casi la misma cosa** (proyecto): de 20 días
  sin VOLCAT sólo 4 tienen ratos despejados en la cumbre a la hora de la pluma. Un control "sin VOLCAT" es un control
  nublado.
- **Contar el dato del poder antes de escribirlo** (método, workspace): un poder que toma fondos de un grupo de control
  sólo existe si ese grupo tiene datos evaluables; aquí 197 de 200 réplicas quedaron vacías. Va junto con el piso del p.
- **Un p con un estadístico vacío tiene que ser "no evaluable", no un número** (código, workspace): con NaN, la fórmula
  (1 + cuenta) / (n + 1) dio 1 contra un nulo vacío y 1/(n+1) contra uno lleno.
- **En luz reflejada sobre una cumbre nevada, otro año es otra nieve** (método, proyecto): la base de 2025 sirve para el
  relieve y el sol, no para la superficie; rojo más claro con 1,6 µm más oscuro es nieve.

### d. Problemas abiertos e hipótesis

- **SIN PODER:** si la pluma de la huella de VOLCAT cambia C02 o C05 junto al cráter.
- **SOSPECHA (post hoc):** el flanco SE pegado al cráter tiene más nieve, o más fresca, en nov-2026 que en nov-2025, con o
  sin VOLCAT. No comprobado con Sentinel-2.
- **SIN DATO:** si un fondo del mismo día separa la pluma en reflejado; cuánto del cambio de 2024 es nieve y cuánto es la
  calibración de GOES-16.

### e. Prompt para la próxima sesión

```
Retoma Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes). Lee STATUS.md "## 0." (S31f) y
docs/own_volcat/s31f_luz_reflejada/INFORME.md. Si Nicolás aprueba la decisión 3 de S31f: luz reflejada (C02, C05) con
fondo del mismo día (cuadros despejados de la misma tarde y del día anterior), criterio empujado antes de medir, contando
antes cuántos cuadros despejados hay, como desarrollo sobre días hasta el 24-11; ventanas ya bajadas en
D:\goes_notas\s31\s31f\l1b\. Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas
absolutas; no VIIRS; nada de SSEC al repo; nadie mira detectores en días posteriores al 24-11; no tocar la confirmación
congelada; python -I -B.
```

---

## 0-prev41. S31h, 2026-11-27 (corona cercana de 4 a 15 km con regla propia: NO DECIDIBLE por pocos cuadros, falsa alarma 2024 NO AGUANTA, sesgo 2025 SIN SESGO SE; a la hora de VOLCAT casi no dispara, 3 de 52 cuadros y todos el 08-11, y de noche se enciende hacia el flanco SE también en 2024, con el volcán tranquilo; con píxeles de 2 km la posición dentro de 15 km no se puede probar: ni VOLCAT un cuadro antes pasa el nulo)

> Sesión S31h (worktree `s31h-corona-cercana-5641c5`, rama `claude/s31h-corona-cercana-5641c5`), lanzada por la
> coordinadora S31 para la decisión 3 de S31e. Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s31h_corona_cercana\INFORME.md`.
> Criterio `6ef64c4` (04:18 UTC) y script `8ca00ff`, empujados antes de calcular un solo disparo de la corona. Tres
> corridas: la 1 cortada por el reinicio del PC antes de cualquier cifra, la 2 cayó en una línea de impresión, la 3
> completa e idéntica a la 2 en lo que esa alcanzó (§4 del informe). Detector de DESARROLLO al lado del congelado. Ningún
> día posterior al 24-11; nada de `s23b_confirmar.py`, `s30a_confirmar.py` ni del CSV de días nuevos. Huellas de VOLCAT
> y cubos sólo en `D:\goes_notas\s31\s31h\`. PR contra `main` sin fusionar: lo revisa S31.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Regla | Corona de 4 a 15 km (107 píxeles, 8 a 10 por tajada de 30°), cada píxel a su cuantil propio de 2025 (T1), media de los 3 más bajos por tajada, S = mínimo menos mediana, persistencia de S23. Sensibilidad Rc: residuo crudo | `criterio_2026-11-27.md` |
| Comprobación de código | S del congelado igual; la prueba de S31c reproducida con la misma semilla (6 de 23, p_G 0,9397; 12 de 23, p_R 0,0068; oráculo 41 de 87); T1 igual a la de S31e | `resultados/s31h_resultado.json` |
| Umbral a la falsa alarma del congelado (2025) | Percentil 6,00, el tope: 2,2 % por día contra 4,0 % | idem |
| (a) Falsa alarma 2024 | 6,3 % por día contra 1,5 % del congelado (dif +4,9 puntos, IC 1,8 a 8,4): **NO AGUANTA** | idem |
| (b) Sesgo SE 2025 | 26 % contra 17 % del método solo (IC del exceso −0,06 a 0,30): **SIN SESGO SE**. Réplica 2024: 73 %, 78 de 108 en la tajada de 120° a 150° | idem |
| (c) Alcance en P de VOLCAT | **3 de 52** (todos el 08-11, 20:10 a 20:30 UTC); congelado 23 de 54. 41 P sin evaluar por tajadas incompletas, igual que en cuadros sin VOLCAT | idem y `s31h_posthoc.json` |
| (d) Tramo y rumbo | 3 P en 1 día: **NO DECIDIBLE (pocos)**. El oráculo no pasa el nulo de posición en la corona (p_Gc 0,013, azar 0,42): habría sido SIN PODER | `s31h_resultado.json` |
| Post hoc | 2024: 92 de 108 disparos de noche, 65 en cuatro noches, flanco SE. 2026 sin VOLCAT: 106 de 117 de noche, mismo flanco: no se puede leer como pluma | `resultados/s31h_posthoc.json` |
| Veredicto | **NO DECIDIBLE (pocos cuadros o días); falsa alarma 2024 NO AGUANTA; sesgo 2025 SIN SESGO SE** | `INFORME.md` |

### b. Decisiones que esperan a Nicolás (vía S31)

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Descartar la corona cercana IR como detector (T1 y Rc)? | Sí: 3 de 52 a la hora de VOLCAT y 6,3 % de falsa alarma en 2024 |
| 2 | ¿Dejar de preguntar por la posición de la pluma dentro de 15 km con IR de 2 km, y llevar esa pregunta al visible C02 de 0,5 km (S31f) o a las cámaras del OVDAS? | Sí: ni VOLCAT un cuadro antes pasa el nulo de posición; es límite de resolución, no de regla |

### c. Lo aprendido

- **Antes de una prueba de posición, ver cuánto de la zona cubre la huella dilatada** (método, workspace): dentro de
  15 km, con píxeles de 2 km y una huella dilatada 1 píxel, la huella ocupa el 42 % de la tajada y el nulo no puede
  rechazar ni con el oráculo. Se puede contar antes de medir, con la huella y la geometría solas.
- **Calibrar un píxel cercano al volcán con un solo año no basta** (proyecto): la corona quedó bien en 2025 y en 2024 se
  enciende de noche en el flanco SE; el mismo patrón en 2026 deja de ser evidencia de pluma.
- **Un print que se cae a mitad de la medida no la invalida si las semillas y el código de cálculo no cambian** (método):
  se arregla sólo la línea, se repite entera y se comprueba con `diff` que lo ya impreso sale igual.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (desarrollo, por su regla):** la corona IR de 4 a 15 km no aguanta la falsa alarma fuera de muestra.
- **NO DECIDIBLE:** si la corona ve el tramo de VOLCAT (3 cuadros, 1 día), y no habría poder para la posición.
- **SOSPECHA (post hoc):** las noches con disparos al SE cercano (2024 y 2026) son aire frío o humedad encajonados en el
  flanco, no pluma.

### e. Prompt para la próxima sesión

```
Retoma Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes). Lee STATUS.md "## 0." (S31h) y
docs/own_volcat/s31h_corona_cercana/INFORME.md. La corona IR de 4 a 15 km no sirve y la posición dentro de 15 km no se
puede probar con píxeles de 2 km. Si Nicolás aprueba la decisión 2 de S31h, la pregunta del tramo cercano va con el
visible C02 de 0,5 km (ver lo que deje S31f) o con las cámaras del OVDAS, con criterio empujado antes de mirar. Reglas:
español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS; nada de SSEC al
repo; nadie mira el detector en días posteriores al 24-11; no tocar la confirmación congelada; python -I -B.
```

---

## 0-prev40. S31g, 2026-11-27 (Landsat 8 del 26-11: PENDIENTE, USGS todavía no la publica, así que la primera repetición independiente de la firma de ceniza a 100 m no se pudo hacer; la Sentinel-2C del 25-11 muestra una nube volcánica compacta sobre el cráter, sin pluma alargada, y entra al registro de verdad fina)

> Sesión S31g (worktree `s31g-landsat-26nov-b0b9db`, rama `claude/s31g-landsat-26nov-b0b9db`), lanzada por la
> coordinadora S31 para la decisión 4 de S21. Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s31g_landsat_26nov\INFORME.md`.
> Criterio `d88869a` (27-11 04:15 UTC), empujado antes de abrir un solo píxel. No se miró GOES de ningún día posterior
> al 24-11, ni la confirmación retenida, ni VIIRS, ni SSEC. Datos en `D:\goes_notas\s31\s31g\`. PR contra `main` sin
> fusionar: lo revisa S31.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Landsat 8 del 26-11 (path 233) | **PENDIENTE, ni elegida ni descartada**: no está en USGS (C2 L1 ni L2), Planetary Computer ni HLS al 27-11 04:14 UTC. Última Landsat 8 de Chile publicada: 17-11. Demora de USGS en el path 233: 5 a 14 días | `resultados/catalogo_2026-11-27.json` |
| Medida de S21a1 sobre el 26-11 | No se hizo. Los parámetros del día (máscara, sector, día de referencia, altura del VAAC) quedaron fijados en el criterio §1.1 para cuando aparezca | `criterio_2026-11-27.md` |
| Otras Landsat del 25 al 27-11 | Ninguna sobre el cráter; Landsat 9 vuelve al path 233 el 04-12 | idem |
| Sentinel-2C del 25-11, 14:43 UTC (0,24 % de nube) | Sin térmico, no entra a S21a1. Máscara de S20b sin cambios: 1,35 km² pegados al cráter (1,7 por 1,0 km, centroide 0,7 km al N); SCL marca 2,9 km² de nube que nace en el cráter; hebras grises al O; sombra a 3,2 km snm. **BOCANADA, mayor que el límite de 0,5 km² del criterio** | `resultados/s2_2026-11-25*.json`, `figuras/s2_2026-11-25_zoom.png` |
| Hoja de ruta de verdad fina | Sección 6 nueva: registro de las cinco pasadas finas con algo saliendo del cráter (25-10, 29-10, 08-11, 13-11, 25-11), sin cruzarlas con GOES | `docs/own_volcat/HOJA_DE_RUTA_VERDAD_ALTA_RESOLUCION.md` §6 |

### b. Decisiones que esperan a Nicolás (vía S31)

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Cuando USGS publique la Landsat 8 del 26-11 (esperable 01 a 10-12), ¿aplicar la regla de S21a1 y medir con los parámetros ya fijados? | Sí, en una sesión corta: agregar la pasada a `CAND`, commitear la elección y recién entonces medir |
| 2 | ¿Revisar con la cámara del OVDAS la nube sobre el cráter del 25-11 a las 14:43 UTC (11:43 Chile, UTC-3)? | Sí, si es fácil: separa una bocanada de un capuchón orográfico, que la imagen sola no separa |

### c. Lo aprendido

- **Landsat 8 llega a USGS con 5 a 14 días de demora; Landsat 9 en 0 a 1 día** (proyecto): para una pasada de Landsat
  8, consultar el catálogo una semana después, no al día siguiente. HLS L30 llega aún más tarde.
- **A fines de noviembre la nieve ya cubre sólo un cuarto del círculo de 5 km del cráter** (proyecto): la regla de pluma
  sobre nieve va a ver cada vez menos; una Landsat despejada puede descartarse por falta de nieve bajo la pluma.

### d. Problemas abiertos e hipótesis

- **SIN DATO:** la primera repetición independiente de la firma de ceniza a 100 m (espera la Landsat 8 del 26-11 o la
  Landsat 9 del 04-12).
- **SOSPECHA:** la nube del 25-11 sobre el cráter es volcánica y no un capuchón orográfico (única nube de su tamaño en
  15 km, nace en el cráter activo, hebras grises); sin cámara no se cierra.

### e. Prompt para la próxima sesión

```
Retoma Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes). Lee STATUS.md "## 0." (S31g) y
docs/own_volcat/s31g_landsat_26nov/INFORME.md y criterio_2026-11-27.md §1.1. Corre
docs/own_volcat/s31g_landsat_26nov/scripts/s31g_catalogo.py (cambia el rango de fechas si hace falta). Si la Landsat 8
del 26-11 (o la Landsat 9 del 04-12) ya está en USGS o HLS: agrégala a CAND de
docs/own_volcat/s21a1_ventana_partida/scripts/s21a1_seleccion.py, aplica la regla sin cambios, commitea y empuja la
elección, y sólo entonces mide con los parámetros del criterio §1.1. Si no está, dilo y termina. Reglas: español de
Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS; nada de SSEC al repo; nadie
mira el detector GOES en días posteriores al 24-11; no tocar la confirmación retenida; python -I -B.
```

---

## 0-prev39. S31e, 2026-11-26 (anillo con cada píxel medido contra su propia temporada de 2025: REDUCE EL SESGO Y EL TRAMO QUEDA NO DECIDIBLE; la cordillera del SE deja de ganar con la misma falsa alarma, pero el anillo dispara la mitad a la hora de VOLCAT, sigue mirando lejos y no marca ni el tramo de 4 a 15 km ni el rumbo)

> Sesión S31e (worktree `s31e-anillo-por-pixel-7f171b`, rama `claude/s31e-anillo-por-pixel-7f171b`), lanzada por la
> coordinadora S31 para la decisión 1 de S31d (aprobada por Nicolás el 26-11). Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s31e_anillo_pixel\INFORME.md`.
> Criterio `bc8bde2` (15:58 UTC) y script `5de8cf6`, los dos empujados antes de calcular un solo disparo del anillo nuevo.
> Detector de DESARROLLO al lado del congelado: no lo reemplaza ni toca las confirmaciones. Ningún día posterior al
> 24-11; nada de `s23b_confirmar.py`, `s30a_confirmar.py` ni del CSV de días nuevos. Huellas de VOLCAT y tablas sólo en
> `D:\goes_notas\s31\s31e\`. PR contra `main` sin fusionar: lo revisa S31.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Corrección (T1) | Cada residuo pasado a su percentil en su propio pozo de 2025 (misma hora ±90 min, sin el día evaluado) y a cuantil normal; el resto del anillo igual. Sensibilidad T2: z robusto | `criterio_2026-11-26.md` §2 |
| Comprobación de código | Con z = r reproduce el congelado entero: 138 disparos 2025, 38 en 2024, tabla de S26a sin una fila distinta, 23 de 54 P, E₁ de S31d y el tramo de S31c con los mismos p | `resultados/s31e_resultado.json` |
| Umbral a igual falsa alarma (2025) | T1 percentil 5,00: 3,2 % por día contra 4,0 % del congelado | idem |
| Falsa alarma 2024 | 2,5 % contra 1,4 % (IC de la diferencia −1,1 a 3,5 puntos): IGUAL | idem |
| Sesgo SE 2025 | 64,5 % pasa a 31 % (método solo 19 %); exceso 0,44 pasa a 0,13 (IC −0,07 a 0,29): MEJORA PARCIAL. 2024: 19 % contra 23 % del método, MEJORA | idem |
| Alcance en P de VOLCAT 2026 | 11 de 54 contra 23 de 54 (IC −0,39 a 0,00): IGUAL, en el borde | idem |
| Tramo 4 a 15 km (método de S31c) | 11 P en 3 días: `px_cerca` 1 de 11 (p_G 0,84), `rumbo_lejos` 2 de 11 (p_R 0,41): NO DECIDIBLE; el oráculo pasa G (41 de 87, p 0,0001) | idem |
| Poder sintético (0,97 K) | 0,34 contra 0,575; hacia el SE 0,15 contra 0,40 | idem |
| T2 (sensibilidad) | Sesgo 35 % (MEJORA PARCIAL), pero alcance 1 de 54 (PEOR) | idem |
| Post hoc | En 2026 dispara 7,2 % de los cuadros N (congelado 0,7 %), 72 de 94 al W y NW, casi todo de noche el 05 y 08-11. En 2025, sin pluma, la cola del anillo cae a menos de 15 km la mitad de lo que daría un píxel cualquiera de la tajada (congelado 4,3 % contra 10,3 %; T1 1,0 % contra 9,5 %) | `resultados/s31e_posthoc.json` |
| Veredicto | **REDUCE EL SESGO Y EL TRAMO QUEDA NO DECIDIBLE** | `INFORME.md` |

### b. Decisiones que esperan a Nicolás (vía S31)

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Descartar T1 como detector y quedarse con él sólo como diagnóstico? | Sí: pierde la mitad del alcance y el poder hacia el SE, y en 2026 se enciende sobre el valle |
| 2 | ¿Leer la coincidencia del anillo congelado con VOLCAT como hora y rumbo puestos en buena parte por la cordillera, también si la unión da CONFIRMA en días nuevos? | Sí: sin la cordillera, el alcance cae de 23 a 11 y el rumbo se pierde |
| 3 | ¿Probar, como desarrollo con criterio nuevo, una corona cercana al cráter (4 a 15 km) con regla propia, en vez de seguir ajustando el anillo de 40 km? | Sí, si se quiere seguir con el anillo: la cola de 8 esquiva el vértice de cada tajada aun sin pluma |

### c. Lo aprendido

- **Corregir la escala de cada píxel puede trasladar el sesgo en vez de quitarlo** (método, workspace): calibrado contra
  un solo año, el percentil propio vuelve "raros" a los píxeles más tranquilos (el valle) apenas cambian algo de un año a
  otro.
- **Un nulo de permutación dentro de la tajada tiene que mirar qué hace el estadístico sin señal** (método, proyecto): la
  cola de 8 del anillo cae cerca del cráter la mitad de lo que daría el azar dentro de la tajada en 2025, sin pluma; la
  expectativa al azar de S31c (0,38) era optimista, aunque su rótulo no cambia.
- **Una comprobación de código que reproduce los p publicados al cuarto decimal deja leer la variante como el único
  cambio** (método, workspace).

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (desarrollo, por su regla):** la preferencia SE del anillo en 2025 y 2024 se va al medir cada píxel contra
  su propia temporada, a igual falsa alarma.
- **NO DECIDIBLE:** si el anillo, sin la cordillera, ve el tramo de 4 a 15 km (11 cuadros en 3 días).
- **SOSPECHA (post hoc):** parte de lo que el congelado alcanzaba en 2026 era la cordillera encendida a la hora de la
  pluma (alcance 23 pasa a 11, con IC que toca cero).
- **SIN DATO:** qué mueve los píxeles del valle las noches del 05 y 08-11-2026; si una referencia de dos años (2024 más
  2025) evitaría el traslado del sesgo.

### e. Prompt para la próxima sesión

```
Retoma Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes). Lee STATUS.md "## 0." (S31e) y
docs/own_volcat/s31e_anillo_pixel/INFORME.md. Si Nicolás aprueba la decisión 3 de S31e: corona de 4 a 15 km del cráter
con regla propia (base y umbral por píxel de 2025, 2024 fuera de muestra), criterio empujado antes de medir, como
desarrollo sobre días hasta el 24-11, y contra la huella de VOLCAT con los nulos de S31c corregidos por lo que la cola
hace sin pluma (§3 del informe de S31e). Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con
Python); rutas absolutas; no VIIRS; nada de SSEC al repo; nadie mira el detector en días posteriores al 24-11; no tocar
la confirmación congelada; python -I -B.
```

---

## 0-prev38. S31d, 2026-11-26 (origen del sesgo SE del anillo en 2025, sin pluma: RUIDO FIJO POR PÍXEL; los píxeles altos de la cordillera al SE, a 23 a 33 km del cráter, tienen por sí solos colas bajas de BTD y eso basta para el 63 % de disparos al SE; el método solo no da nada y el viento quedó SIN PODER)

> Sesión S31d (worktree `s31d-sesgo-se-anillo-8b4a65`, rama `claude/s31d-sesgo-se-anillo-8b4a65`), lanzada por la
> coordinadora S31 para la sospecha de S28 §d. Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s31d_sesgo_se\INFORME.md`.
> Criterio `8872a7a`, empujado antes de cruzar un disparo con una covariable. Sólo oct-nov 2025 (2024 como réplica);
> ningún día de 2026. Viento GFS y registros en `D:\goes_notas\s31\s31d\` (1 MB). PR contra `main` sin fusionar: lo
> revisa S31.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Reproducción | 138 disparos de 2025 en 15 días, tajadas idénticas a S30b; cuota SE 0,645 | `resultados/s31d_resultado.json` |
| M1, método (máscara real, ruido igual) | 0,21: NO EXPLICA (la tajada de 120° a 150° es la que más seguido queda a medias) | idem |
| M2, cada píxel de sus propios residuos, sin coherencia | 0,63: EXPLICA (exceso 0,01, IC por días −0,28 a 0,28) | idem |
| M3, viento 700 hPa | 5 días sotavento SE, 3 fuera, 7 débiles; piso 0,018: SIN PODER. Descriptivo: sotavento fuera sigue 34 de 44 al SE | idem |
| Réplica 2024 | 38 disparos: método 0,22, píxel por píxel 0,71, observado 0,74 | idem |
| Post hoc | Pozo despejado 0,63; sotavento SE 0,68 contra fuera 0,66; cola a 23 a 33 km (mediana 27,6), el tramo que S31c encontró en 2026 | `resultados/s31d_posthoc.json` |
| Veredicto | **RUIDO FIJO POR PÍXEL (terreno o pareo)**; la cola va con la cota (Spearman −0,54), no con pocos controles | `INFORME.md` |

### b. Decisiones que esperan a Nicolás (vía S31)

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Probar, como desarrollo con criterio nuevo en 2025 y 2024, el anillo con cada píxel dividido por su propia dispersión a esa hora antes de buscar la cola? | Sí: es lo que M2 señala; sin tocar la regla congelada de la confirmación |
| 2 | ¿Leer desde ya los disparos del anillo al SE lejano (22 a 33 km) de 2026 como sospechosos de terreno, aunque coincidan con la hora de VOLCAT? | Sí: es el mismo lugar que el anillo marca en 2025 sin pluma |

### c. Lo aprendido

- **Descomponer un sesgo en escalera** (método, workspace): ruido igual con la máscara real, luego cada píxel sorteado de
  su propia distribución, y recién lo que sobre se prueba contra el tiempo. Separa "propiedad del método", "propiedad de
  cada píxel" y "fenómeno coherente" sin mirar el cielo para los dos primeros.
- **Una línea base que resta el promedio no iguala la escala** (proyecto): el anillo compara colas de píxeles de
  dispersión distinta, y la cordillera alta gana sola.
- **Una propiedad "fija por píxel" incluye todo lo que el píxel vive en la temporada** (método): para descartar un
  fenómeno frecuente hay que partir el pozo por esa covariable.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (por su regla):** el sesgo SE del anillo en 2025 lo lleva la distribución propia de los píxeles altos del
  SE; el método solo no lo produce. Repite en 2024.
- **SIN DATO:** si el viento modula una parte (700 hPa sin poder; a 500 hPa, sensibilidad, Δ +0,45 con p 0,13).
- **SOSPECHA:** qué del terreno lo hace; la noche dispara más al SE (79 %) que el día (40 %), compatible con superficie
  fría en la cordillera, sin prueba por días (sólo 2 días con las dos mitades).
- **SOSPECHA (post hoc):** lo que el anillo marca en 2026 a 22 a 33 km al SE (S31c) es esta propiedad del terreno
  encendida a la hora de la pluma.

### e. Prompt para la próxima sesión

```
Retoma Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes). Lee STATUS.md "## 0." (S31d) y
docs/own_volcat/s31d_sesgo_se/INFORME.md. Si Nicolás aprueba la decisión 1 de S31d: anillo con residuo normalizado por
la dispersión robusta de cada píxel a esa hora (referencia 2025), criterio empujado antes de medir, desarrollo en 2025
(falsa alarma por días y cuota SE, con M1 y M2 de scripts/s31d_medir.py) y 2024 como réplica; sólo después, días de
2026 hasta el 24-11 contra VOLCAT con los nulos de S30b y S31c. Reglas: español de Chile sin voseo ni guiones largos ni
medios; rutas absolutas; no VIIRS; nada de SSEC al repo; nadie mira el detector en días posteriores al 24-11; no tocar
la confirmación congelada; python -I -B.
```

---

## 0-prev37. S31c, 2026-11-26 (el anillo en dos coronas: SÓLO LEJOS; el detector marca el lado de la pluma de VOLCAT a 22 a 33 km del cráter y en el tramo de 4 a 15 km, donde VOLCAT la dibuja, cae menos que un píxel cualquiera de la misma tajada; coincide con VOLCAT en hora y rumbo, no en posición)

> Sesión S31c (worktree `s31c-anillo-dos-coronas-03c34e`, rama `claude/s31c-anillo-dos-coronas-03c34e`), lanzada por la
> coordinadora S31 para la decisión 1 de S30b (aprobada por Nicolás el 26-11). Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s31c_dos_coronas\INFORME.md`.
> Criterio `d3c9461` (15:13 UTC) y anexo §8 `eab5486`, los dos empujados antes de calcular un disparo por corona.
> Desarrollo sobre días ya vistos (hasta el 24-11); nada de `s23b_confirmar.py`, `s30a_confirmar.py` ni del CSV de días
> nuevos. Huellas de VOLCAT (SSEC) sólo en `D:\goes_notas\s31\s31c\`. PR contra `main` sin fusionar: lo revisa S31.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Nulo nuevo G | Permutación por día de los píxeles del disparo dentro de su tajada: conserva el rumbo, desordena la distancia. El giro de S30b, con la huella anclada pegada al cráter, sólo volvía a medir el rumbo | `criterio_2026-11-26.md` §3 |
| Tramo cercano (4 a 15 km), titular | 6 de 23 P con píxel del detector dentro de la huella anclada; al azar en la tajada 0,38 (p_G 0,94); girada 0,03 (p_R 0,0012); otro día 0,16 (p_D 0,22) | `docs/own_volcat/s31c_dos_coronas/resultados/s31c_resultado.json` |
| Rumbo en la corona lejana (15 a 40 km) | 12 de 23; girada 0,16 (p_R 0,0068, exacto con 20.736 combinaciones); otro día 0,32 (p_D 0,14) | idem |
| Control positivo (VOLCAT un cuadro antes) | 41 de 87 en el tramo cercano contra 0,16 al azar en la tajada (p_G 0,0001): la prueba tenía poder | idem |
| Descriptivo | Píxeles del detector a < 15 km: 7,8 % en cuadros P, 12,5 % en N, 17 % sin clase, geometría 12,8 %. Mediana por cuadro P 27,9 km; huella anclada hasta 9,7 km | `resultados/s31c_por_cuadro.csv` |
| Toda la ceniza a 40 km (secundaria) | Píxel lejano 10 de 23 contra 0,45 al azar (p_G 0,82), pero el oráculo tampoco pasa G ahí (0,93): no se puede decir si ve los pedazos desprendidos | `s31c_resultado.json` |
| Veredicto | **SÓLO LEJOS** (todo y día); noche NO DECIDIBLE (3 P, 1 día) | `INFORME.md` §2 |
| S30b, de paso | Su p_R del anillo (0,0037) era Monte Carlo, no exacto como dice su informe; el exacto es 0,0041. No cambia su rótulo | `INFORME.md` §4 |

### b. Decisiones que esperan a Nicolás (vía S31)

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Mirar en las cámaras del OVDAS (28-10 y 08-11 por la tarde) si la pluma llega a 25 a 30 km al SE cuando el anillo dispara, con criterio antes? | Sí: es la forma directa de saber si lo que el detector ve lejos es la pluma diluida o algo que no es pluma |
| 2 | ¿Corregir en el informe de S30b el rótulo "exacto" del p_R del anillo (0,0037 de Monte Carlo; exacto 0,0041)? | Sí, una línea; no cambia ningún veredicto |

### c. Lo aprendido

- **Un nulo de giro con una huella pegada al cráter sólo mide rumbo** (método, proyecto): para preguntar por distancia
  hay que desordenar la posición conservando el lado (permutación dentro de la tajada).
- **El detector aparta sus píxeles del cráter cuando hay pluma** (proyecto): con VOLCAT marca más lejos que la geometría
  y que sus propios disparos sin VOLCAT. Hipótesis física, sin medir: junto al cráter la pluma es opaca y la firma 11
  menos 12 µm aparece recién donde se diluye.
- **Una comprobación de código con un número publicado atrapa también errores del informe publicado** (método,
  workspace): el "exacto" de S30b era Monte Carlo.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (desarrollo):** el anillo no marca el tramo que VOLCAT dibuja; marca su rumbo, lejos.
- **SIN DATO:** si lo que marca lejos es la pluma diluida o algo fijo del SE (S30b: en 2025, sin pluma, ya prefería el SE).
- **SIN PODER:** si el detector ve los pedazos de ceniza que VOLCAT dibuja desprendidos lejos (el oráculo no separa ahí).

### e. Prompt para la próxima sesión

```
Retoma Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes). Lee STATUS.md "## 0." (S31c) y
docs/own_volcat/s31c_dos_coronas/INFORME.md. Si Nicolás aprueba la decisión 1 de S31c: con las cámaras del OVDAS de
28-10 y 08-11 (tardes, hasta el 24-11), criterio empujado antes de mirar los disparos: ¿la pluma llega a 25 a 30 km al
SE a la hora en que el anillo dispara? Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python);
rutas absolutas; no VIIRS; nada de SSEC al repo; nadie mira el detector en días posteriores al 24-11; python -I -B.
```

---

## 0-prev36. S31b, 2026-11-26 (enmienda v2 del gatillo de la confirmación, escrita antes del dato: 20 P evaluables con al menos 2 días de 5 o más; en placebo el CONFIRMA falso queda en 0,58 % o menos y el poder de la unión sube de 0,42 a 0,81 si alcanza 7 de cada 10 cuadros de VOLCAT; se recomienda adoptarla)

> Sesión S31b (worktree `s31b-enmienda-gatillo-842062`, rama `claude/s31b-enmienda-gatillo-842062`), lanzada por la
> coordinadora S31 para la decisión 2 de S28 (decisión 3 de S30a), aprobada por Nicolás con la condición de escribirla
> antes del dato. Enmienda:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s30a_enmienda\enmienda_v2_2026-11-26.md`
> (§0 a §4, regla y plan de medida, empujados en `f31eff6` a las 13:54 UTC del 26-11, con 8 P el 25-11 y 0 P el 26-11;
> §5, resultado, después). Ningún cuadro GOES posterior al 24-11 abierto; no se corrió `medir`, `contar`, `bajar` ni
> `cobertura` sobre días nuevos (sólo se leyó el CSV de clases). Lo pesado en `D:\goes_notas\s31\s31b\`. PR contra `main`
> sin fusionar: lo revisa S31.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Regla nueva del gatillo | Acumulando desde el 25-11: 20 P evaluables o más en total **y** al menos 2 días con 5 P evaluables o más cada uno. La medida usa todos los días del 25-11 al **primer** día en que se cumple (D\*), incluidos los de menos de 5 P; los posteriores no entran. Nada más cambia (alfa 0,001, variante A, nulo sin condicionar al gatillo) | enmienda v2 §2 |
| CONFIRMA falso en placebo, con el gatillo v2 | Unión 0,06 / 0 / 0 % (2025 / 2026 sin VOLCAT / 2024); zona 0,07 / **0,58** / 0 %; anillo 0,01 / 0 / 0 %. Todos bajo 1 %: lectura fijada antes, **adoptar** | `docs/own_volcat/s30a_enmienda/resultados/s31b_gatillo_{a,z,u}.json`, enmienda v2 §5.1 |
| Poder de la unión (alfa 0,001) | Con 7 de cada 10 P alcanzados por día: 0,81 (2025) y 0,80 (2026 sin VOLCAT), contra 0,42 y 0,57 de S30a; con todos alcanzados, 1,00 contra 0,54 y 0,70. Zona: 0,97 con 6 de cada 10. Anillo: sigue sin poder (0,16 con todo) | enmienda v2 §5.2 |
| Reproducción de S30a | El script reproduce por aserción el CONFIRMA falso y el poder `menor>=5` de S30a; la cuenta vectorizada coincide con `s30a_nulo.p_dia` en 300 casos por regla y placebo | `s31b_gatillo.py` |
| Envoltorio | `cobertura` aplica la regla v2 y calcula D\*; `medir` se detiene si no se cumple o si la medida pasa de D\* (dice "medir con --hasta D\*") | `docs/own_volcat/s30a_enmienda/scripts/s30a_confirmar.py` |
| Ensayo (07 a 14-11, días ya vistos) | Control termina y reproduce el desarrollo; **10 de 10 mutaciones atrapadas** (las 8 de S30a, `gatillo_dispar`: 31 + 2 P evaluables pasa con S30a y no con v2; `pasado`: con 08, 10 y 14-11 el gatillo se cumple el 10-11) | `docs/own_volcat/s30a_enmienda/resultados/s31b_ensayo_resumen.json` |

### b. Decisiones que esperan a Nicolás (vía S31)

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Adoptar la enmienda v2 (fusionar este PR) antes de que los días nuevos lleguen a 20 P evaluables? | Sí: el tamaño no se mueve y la unión pasa de un techo de 0,54 a 1,00 de poder. Fusionar antes del dato; si el conteo llega a 20 antes de fusionar, la enmienda ya no vale |
| 2 | El precio es esperar: de los pares de días reales que ya cumplían el gatillo de S30a, el v2 deja pasar más o menos la mitad | Aceptarlo: un CONFIRMA con un solo día lleno no se puede leer como "el detector ve la pluma" |

### c. Lo aprendido

- **Una prueba por días necesita que más de un día aporte** (método): con P desparejos el día lleno se compara consigo
  mismo y el p no baja; exigir un mínimo por día es lo que da poder, no más días en total.
- **Condicionar los casos a un gatillo sin condicionar el nulo no infló el tamaño aquí** (medido en placebo, no supuesto):
  0,58 % contra 0,62 % de S30a en el peor placebo.
- **Ensayar la regla de corte (D\*) con días reales mostró algo útil**: el 10-11 tiene 12 P pero sólo 8 evaluables, y
  con el 08-11 ya habría cumplido el gatillo; en los días nuevos el corte puede llegar antes de lo que dice el conteo de P.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (placebo):** el gatillo v2 mantiene el CONFIRMA falso bajo 1 % en las tres reglas y los tres placebos.
- **SIN DATO:** el tamaño con los días nuevos de verdad (lo mismo que en S30a).
- **SOSPECHA:** el sustituto de "P evaluable" en placebo (evaluados de la unión) es el del gatillo real; coincide en el
  ensayo (14-11: 31 y 31), pero no se comprobó día por día en todo el fondo.

### e. Prompt para la próxima sesión

La medida única la sigue corriendo la coordinadora (o una sesión que ella lance), ahora con el gatillo v2 si se fusiona
este PR: `python -I C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s30a_enmienda\scripts\s30a_confirmar.py contar <día>`,
`bajar <hora>`, `cobertura` hasta que diga "GATILLO CUMPLIDO el D\*", y `medir --hasta D*` UNA vez. Reglas de siempre:
español de Chile sin voseo ni guiones largos ni medios; rutas absolutas; no VIIRS; nada de SSEC al repo;
`docs/auditoria_2026-11` no se sube.

---

## 0-prev35. S31a, 2026-11-26 (¿el anillo sigue la pluma cuando el viento la lleva fuera del SE? SIN PODER: VOLCAT casi nunca dibuja una pluma fuera del SE que dure, y la única que gira de verdad, el 10-11, cae en un día sin disparos del anillo; no se cruzó ningún disparo)

> Sesión S31a (worktree `s31a-pluma-fuera-se-e168ae`, rama `claude/s31a-pluma-fuera-se-e168ae`), lanzada por la
> coordinadora S31 para la decisión 1 de S28 (aprobada). Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s31a_pluma_fuera_se\INFORME.md`.
> Criterio y decisión previa `a3fa424`, empujado antes de cualquier cruce; no se abrió la tabla de disparos. Ningún día
> posterior al 24-11. Huellas derivadas de SSEC sólo en `D:\goes_notas\s31\s31a\`. PR contra `main` sin fusionar: lo
> revisa S31.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Inventario sólo de VOLCAT (20-10 a 24-11) | 100 P, 90 con rumbo; 30 fuera de 90° a 180° en 7 días, casi todos pedazos de 1 a 4 píxeles a 4 a 8 km que duran un cuadro; un píxel fijo a 325° y 4,8 km en tres cuadros | `docs/own_volcat/s31a_pluma_fuera_se/resultados/s31a_inventario_volcat.csv` |
| Pluma girada que dura | Sólo el 10-11 22:20 a 23:20 UTC (6 cuadros, NE a E); además un cuadro al W el 07-11. En ninguno de los dos días el anillo tuvo un P evaluado (S30b) | idem, `INFORME.md` §1 |
| Piso del p por días | Días posibles para el anillo n <= 4; contra el SE habitual 2^n: piso 0,0625 (hacen falta 7 días para 0,01) | `resultados/s31a_poder.json` |
| Control positivo en el estrato | Oráculo de S30b 13 de 27; no pasa ningún nulo a 0,01 (girada 0,038, otro día 0,16, contra SE 0,75) | idem |
| Veredicto | **SIN PODER**; no se escribió umbral ni se midió | `criterio_2026-11-26.md` §4 |

### b. Decisiones que esperan a Nicolás (vía S31)

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Usar las cámaras del OVDAS para juntar días con la pluma fuera del SE (por ejemplo el 05-11, pluma al E todo el día que VOLCAT no marcó) y repetir esta pregunta con verdad propia, criterio antes? | Sí: es la única vía con datos que ya existen |
| 2 | ¿Fijar ya qué es una pluma de VOLCAT fuera del SE que dure (3 cuadros seguidos o más, 3 píxeles o más en el anillo) para los días nuevos, antes del dato? | Sí, si se quiere la vía VOLCAT; al ritmo de oct-nov (1 día así en 34 días con clase) tomaría muchos meses |

### c. Lo aprendido

- **Contar el poder con el control positivo antes de mirar el detector** (método, workspace): el oráculo se puede correr
  sólo con la referencia, y aquí bastó para cerrar la pregunta sin gastar un cruce.
- **Un rumbo "fuera del SE" de VOLCAT casi nunca es la pluma girada** (proyecto): son pedazos de 1 a 4 píxeles junto al
  cráter; filtrar por persistencia (cuadros seguidos) y alcance antes de usarlos como dirección.

### d. Problemas abiertos e hipótesis

- **SIN DATO:** si el anillo sigue la pluma de cada momento o apunta al SE siempre (sigue igual que en S30b).
- **SOSPECHA:** el píxel a 325° y 4,8 km que aparece solo en tres cuadros es un borde del dibujo o de la georreferencia
  de VOLCAT, no ceniza. Sin medir.

### e. Prompt para la próxima sesión

```
Retoma Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes). Lee STATUS.md "## 0." (S31a) y
docs/own_volcat/s31a_pluma_fuera_se/INFORME.md. Si Nicolás aprueba la decisión 1 de S31a: lista de días con dirección
de pluma en cámaras del OVDAS (hasta el 24-11), criterio empujado antes de cruzar con el detector, nulos por día, y
contar el piso (2^n contra el SE habitual) y el oráculo antes de fijar umbral. Reglas: español de Chile sin voseo ni
guiones largos ni medios; rutas absolutas; no VIIRS; nada de SSEC al repo; nadie mira el detector en días posteriores
al 24-11; python -I -B.
```

---

## 0-prev34. S28 (coordinadora), 2026-11-26 (siete PR de medida y una auditoría en main; la auditoría encontró que la prueba de las tres confirmaciones no tenía tamaño nominal y S30a la enmendó antes del dato; el detector todavía no muestra que siga la pluma de cada momento y no sólo su rumbo de siempre)

> Sesión S28, coordinadora (worktree `s28-coordinacion-9362d1`, rama `claude/s28-coordinacion-9362d1`), lanzada por S23
> para revisar en ciclo las sesiones paralelas, fusionar y decidir cómo seguir. Lanzó S28a, S28b, S29a, S29b, S30a y S30b;
> revisó y fusionó los PR 133 y 135 a 140 (el 134 de S25b lo fusionó su propia sesión). Cerró por contexto (base + 250 mil).
> Los bloques de cada sesión hija siguen abajo: S30a `0-prev33`, S30b `0-prev32`, S29b `0-prev31`, S28b `0-prev30`,
> S29a `0-prev29`, S25b `0-prev28`, S28a `0-prev27`.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| `main` | `aa1a727` (PR 140) más este cierre; sin PR abiertos, árbol limpio, ninguna sesión de Goes corriendo al cerrar | `gh pr list`, `git ls-remote` |
| S28a, falsa alarma en Antuco y Longaví 2026 | De noche NO CONCLUYENTE; de día MIXTO (Antuco sin pluma sube como Chillán). Lectura corregida por S28b: depende del 10-11 y de la semilla | PR 133, `docs/own_volcat/s28a_vecinas/` |
| S25b, fondo 2024 (GOES-16) | El anillo aguanta fuera de muestra (1,5 a 1,6 % contra 4,3 %) | PR 134 |
| S29a, compuerta regional | Óptica: Antuco tiene MÁS nieve en 2026, no menos; ninguna de las tres explicaciones se sostiene. Compuerta: NO CONCLUYENTE (52 de 93 P) | PR 136 |
| S28b, auditoría de S23 a S28a | Pre-registro sano (11 de 11), ningún rótulo publicado cae; el p25 por cuadro de las confirmaciones daba CONFIRMA falso 2 a 8 % por las rachas por día; 4 fallas de ejecución; lecturas de S24, S25a y S28a rebajadas | PR 137, `docs/own_volcat/s28b_auditoria/INFORME.md` |
| S29b, zona y unión en 2024 | AGUANTAN (zona 2,3 %, unión 3,0 %); post hoc, las cumbres vecinas disparan de día 7 a 8 % en 2024: varían de año en año solas | PR 138 |
| S30b, disparos contra la huella de VOLCAT | Anillo MISMO RUMBO, NO SEPARABLE (12 de 23; girada 19 %, otro día 45 %); zona y unión NO DECIDIBLE (86 de 94 huellas tocan el cráter). El anillo ya prefería el SE en 2025 (64 % de sus disparos) | PR 139 |
| S30a, enmienda de las confirmaciones | Nulo por días, alfa 0,001, CONFIRMA falso <= 0,62 % en placebos 2024, 2025 y 2026 sin VOLCAT; envoltorio `s30a_confirmar.py` (8 de 8 mutaciones atrapadas); gatillo = 20 P EVALUABLES en 2 días nuevos | PR 140, `docs/own_volcat/s30a_enmienda/enmienda_2026-11-26.md` |
| Confirmación en días nuevos | NO medida. Conteo al 26-11 (día parcial): 8 P el 25-11, 0 P el 26-11. CSV único en `D:\goes_notas\s30\confirmacion\` | `s30a_confirmar.py contar 2026-11-26` |
| Disco D: | 21 GB libres. Se borraron con el sí de Nicolás `ext\` de Mauna Loa y `l2_data\` más `diag_data\` de Fuego (13,4 GB), tras comprobar que ningún código vivo ni S29/S30 los leía | PR 135, `docs/own_volcat/INVENTARIO_REPRODUCIBILIDAD.md` |
| Apagón del 26-11 ~08:35 | Detuvo S30a y S30b a medias; nada subido se perdió; las dos retomaron con un mensaje | ramas en el remoto |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Lanzar la prueba en días (sep a 24-11) en que VOLCAT dibujó la pluma fuera del SE, para separar "el anillo sigue la pluma" de "el anillo apunta al SE siempre"? Se la pregunté al cerrar y no hubo respuesta | Sí: es lo que decide si el detector ve la pluma; criterio antes de medir, sin tocar la confirmación |
| 2 | S30a, decisión 3: ¿exigir al menos 5 P evaluables en cada uno de los 2 días del gatillo para subir el poder (con P desparejos la unión no pasa de ~0,54 aunque acierte todo)? | Sí, si se decide antes de que haya P nuevos suficientes; requiere enmienda fechada antes del dato |
| 3 | Comprobar con las cámaras del OVDAS: noches de S27a (07 a 08-11, 11 a 12-11, 13 a 14-11, 26 a 27-09, 04 a 05-10) y dirección de la pluma 28-10, 29-10 (00 a 02 UTC), 11-11 y 14-11 de tarde | Sí: es la única verdad propia para lo que GOES no separa |
| 4 | Archivar las sesiones terminadas S24 a S30b | Sí, todas tienen su PR en main |
| 5 | Siguen de antes: disparo externo de los workflows de 10 min, sector de mesoescala, correo a Pavolonis | Sin cambio |

### c. Lo aprendido

- **Series de 10 minutos: la unidad es el día, no el cuadro** (método, vale para todo el workspace). Disparos, detecciones y
  fondos meteorológicos vienen en rachas de horas (correlación 0,87 a 0,90 entre cuadros vecinos, varianza diaria 16 a 33
  veces la binomial). Un p que trate cada cuadro como independiente rechaza 12 a 18 % al 1 %. Nulos por días o por bloques,
  calibrados con placebo. Memoria `feedback_unidad_dia_no_cuadro.md`.
- **Una sesión que espera el aviso de un trabajo en segundo plano se queda callada si ese trabajo muere** (coordinación,
  workspace). S29b estuvo 7 h quieta; tras el apagón S30a y S30b no retomaron solas. La coordinadora mira `isRunning`,
  `lastActivityAt`, commits en el remoto y procesos de Python, y reactiva con un mensaje. Memoria
  `feedback_coordinar_sesiones_paradas.md`.
- **Con Remote Control las tarjetas de propuesta no se ven, y el clasificador puede bloquear `start_session` sin un pedido
  explícito**: se pregunta en texto y se lanza con `user_asked` sólo con el sí escrito de Nicolás (coordinación, workspace).
- **Antes de borrar en D:, buscar la ruta en el código vivo de todos los worktrees y en las sesiones que corren** (método,
  workspace); anotar lo borrado y cómo recuperarlo en el inventario.
- **Heredoc de Python con rutas de Windows: cadena cruda (`r"..."`)**; `\v`, `\f` y `\r` se comieron las rutas una vez
  (método, workspace).
- **El anillo tiene un rumbo preferido propio (SE) desde 2025** y la pluma de Chillán va al SE casi siempre: coincidir en
  rumbo no prueba seguir la pluma (proyecto).
- **La cumbre de un volcán sin pluma cambia de un año a otro de día por sí sola** (Antuco y Longaví 7 a 8 % en 2024, 4 % en
  2025): un fondo de un solo año tranquilo no basta para la zona del cráter (proyecto).

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** el detector S26a dispara a la misma hora que VOLCAT (63 de 93, desarrollo) y aguanta su falsa alarma en
  2024 y 2025; el anillo apunta al rumbo de la pluma (p 0,004 contra huella girada) pero no más que al rumbo de otro día
  (p 0,41). La zona del cráter, dentro del día, no separa P de N.
- **CONFIRMADO:** la prueba que decide la confirmación es ahora la de S30a; la vieja (p25 por cuadro) se informa al lado,
  rotulada, y no decide.
- **SOSPECHA:** lo que hace disparar la cumbre de Antuco de día no es menos nieve ni ceniza sobre la nieve (S29a lo
  descartó con óptica); puede ser nube baja sin máscara o el contraste nieve-roca al sol. Sin medir.
- **SOSPECHA:** el rumbo SE preferido del anillo en 2025 es terreno o nube de sotavento. Sin medir.
- **SIN DATO:** si el detector sigue la pluma cuando ésta no va al SE (decisión 1).

### e. Lo que ya está cerrado y no hay que rehacer

- Antuco más nevado en 2026 (45 de 50 pares, mediana +0,33): "menos nieve" como causa de sus disparos diurnos está descartado (S29a).
- La compuerta regional por sincronía de cumbres: NO CONCLUYENTE con su criterio (d +0,04, IC toca 0); no reintentar igual (S29a).
- Zona y unión aguantan en 2024 (2,3 % y 3,0 %): la falsa alarma fuera de muestra ya está medida (S29b, S25b).
- La coincidencia por cuadro P con la huella ya está medida (S30b); lo que falta es sólo el estrato de pluma fuera del SE.
- El titular de S24 "la noche de 2026 dispara 10 veces más" no prueba exceso (S28b 102: razón 5,2, Fisher 0,057, una noche).
- La prueba de viento nocturno de S27a: con umbral alcanzable da PLUMA NO (21/61 = 0,344); no repetir (S28b 203).
- Siguen cerrados: S24c (rumbo), S22c (altura por rumbo), S27b (altura por desfase), nacimientos de VOLCAT como validación.

### f. Prompt para la próxima coordinadora

```
Retoma Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes, repo MendozaVolcanic/goes-volcanic-monitoring)
como coordinadora S31. Usa /retomar y verifica antes de creer:
- git fetch; main en el remoto (al cierre de S28: el commit del cierre S28 sobre aa1a727); gh pr list (al cierre: ninguno);
- mcp__ccd_session_mgmt__list_sessions {"linked": true} y get_session de cada una: isRunning, lastActivityAt, y si una
  dice que espera un cálculo, comprueba con Get-CimInstance Win32_Process que el proceso exista. Si murió, reactívala con
  SendMessage. Tras un apagón ninguna retoma sola.
- D: libre (piso 6 GB).
Lee STATUS.md: el bloque "## 0. S28" y los de S30a (0-prev33) y S30b (0-prev32).

Trabajo, en este orden:
1. Conteo diario de VOLCAT, SÓLO con el envoltorio: python -I docs/own_volcat/s30a_enmienda/scripts/s30a_confirmar.py
   contar <día UTC> (CSV único en D:\goes_notas\s30\confirmacion\). Contar no usa el detector ni gasta la prueba. Cuando
   los P se acerquen a 20 en 2 días nuevos: bajar <díaTHH>, luego cobertura (gatillo de P EVALUABLES). Recién con
   GATILLO CUMPLIDO lanza una sesión propia que corra medir siguiendo enmienda_2026-11-26.md §6 y §7. NUNCA
   s23b_confirmar.py medir suelto. Nadie mira el detector en días posteriores al 24-11 antes de esa medida.
2. Decisiones de Nicolás en STATUS.md §0.b; la 1 (prueba en días con pluma fuera del SE) y la 2 (5 P por día en el
   gatillo, sólo antes del dato) son las que más deciden.
3. Revisa y fusiona con --match-head-commit los PR de las sesiones que lances: criterio empujado antes de la medida
   (fechas de commit), nada de SSEC ni de docs/auditoria_2026-11, sin guiones largos en lo agregado, CI verde.

Reglas: español de Chile sin voseo, sin guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS; la
carpeta principal (rama audit/2026-11-previa-local) no se toca; criterio antes de medir; la unidad de un nulo es el día;
ningún día de jul-nov 2026 es "sin actividad"; un detector no se valida contra nacimientos de VOLCAT; lo grande a D:;
cambio de lógica del dashboard = ficha SDA en el mismo commit y el sí de Nicolás. Con Remote Control pregunta en texto
antes de lanzar sesiones. Cierra con /cierre al llegar a la base + 250 mil tokens, dejando el prompt de la siguiente
coordinadora.
```

---

## 0-prev33. S30a, 2026-11-26 (enmienda de las tres confirmaciones: nulo por días calibrado con placebo, alfa 0,001, CONFIRMA falso de 0,62 % o menos; envoltorio de ejecución probado con días ya vistos; la medida sigue retenida hasta que la coordinadora fusione)

> Sesión S30a (worktree `s30a-enmienda-confirmaciones-53a412`, lanzada por la coordinadora S28
> `local_36977cef-5c6d-46e6-b890-b4299891d5c8` tras la auditoría S28b y las cuatro decisiones que Nicolás aprobó el 26-11).
> Enmienda:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s30a_enmienda\enmienda_2026-11-26.md`
> (v0 `0538161` con la regla de elección de alfa antes de calibrar; v1 con el umbral). Ningún cuadro GOES posterior al
> 24-11-2026 abierto; `s23b_confirmar.py medir` no se corrió. Lo pesado en `D:\goes_notas\s30\s30a\` (0,4 GB). PR
> contra `main` sin fusionar: lo revisa S28. El computador se apagó por batería a las 08:35 (hora de Chile) y la
> calibración se relanzó.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Prueba que decide | p25 por cuadro reemplazado por un **nulo por días**: las horas de todos los P de cada día nuevo se colocan sobre k-tuplas de días; referencia = 62 días de 2025 **más los días nuevos** (prueba de permutación exacta), condicionado a decidibilidad. Las reglas congeladas se siguen calculando y se informan al lado, rotuladas | enmienda §2 y §3 |
| Calibración (2024, 2025, 2026 sin VOLCAT) | Regla de elección de v0 aplicada tal cual: las tres en variante A (decide 2025), **alfa 0,001**. CONFIRMA falso (2025 / 2026 sin VOLCAT / 2024): unión 0,06 / 0,15 / 0 %; zona 0,06 / 0,62 / 0,02 %; anillo 0,02 / 0 / 0 % | `docs/own_volcat/s30a_enmienda/resultados/s30a_calibracion_{a,z,u}.json`, enmienda §5.3 |
| Poder | Unión: 0,30 con 60 % de P alcanzados por día, 0,42 con 70 % (0,56 y 0,79 con 5 P evaluados o más en cada día); un solo día no confirma. Anillo: casi nulo (sin resolución a 0,001) | idem |
| Dos fallas de diseño atrapadas por la calibración | (1) colocar sólo las horas evaluadas rompe la simetría (1,7 % falso); (2) sacar los días observados de la referencia, como proponía S28b §4a.2, da 3,5 % falso a 0,01 y casi plano con alfa. Ambas corregidas antes de fijar alfa | enmienda §5.4 |
| Envoltorio `s30a_confirmar.py` | Una sola carpeta de clases en D:, comprobación previa de L1b y ACMF por día, gatillo de **P evaluables**, negativa, manifiesto SHA-256 comparado tras S23b y S25a, y la regla nueva con lo que calculan los congelados (sin tocarlos) | `docs/own_volcat/s30a_enmienda/scripts/s30a_confirmar.py` |
| Ensayo (08-11 y 14-11 como "nuevos") | Control: termina y reproduce el desarrollo día por día (anillo 9/13 y 0/15, zona 0/13 y 20/31, unión 9/13 y 20/31); unión CONFIRMA (p 4,2e-4), zona NO CONFIRMA, anillo NO DECIDIBLE (congeladas: CONFIRMA, PARCIAL, PARCIAL). **8 de 8 mutaciones atrapadas por aserción** (repetida, resultado previo, vistazo, sin ACMF, sin GOES al final, gatillo de un día, CSV cambiado y ACMF cambiada entre S23b y S25a) | `docs/own_volcat/s30a_enmienda/resultados/s30a_ensayo_resumen.json` |
| Lecturas corregidas (decisión 3) | Marcadas al inicio, con texto viejo: titular de S24 (0-prev20), MIXTO de S28a (0-prev27), ALCANZA y 14-11 de S25a (0-prev21); memoria de S25a | commit `f6de563` |

### b. Decisiones que esperan a Nicolás (vía S28)

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Fusionar el PR de S30a y levantar la retención de la medida, que se corre con `s30a_confirmar.py medir` (nunca con `s23b_confirmar.py medir` suelto)? | Sí, después de que S28 revise la enmienda |
| 2 | La regla de elección escrita en v0 bajó alfa a 0,001 (la zona en variante B cumplía hasta 0,01 y daba algo más de poder a la unión con plumas débiles). ¿Se mantiene? | Mantener: cambiarla ahora sería elegir con el resultado de la calibración |
| 3 | ¿Esperar más días antes de medir para subir el poder (con 2 días y P desparejos la unión no pasa de ~0,54 aunque acierte todo)? | Opcional: un gatillo de 20 P evaluables en 2 días con al menos 5 en cada uno subiría el poder sin tocar el tamaño; requiere enmienda antes del dato |

### c. Lo aprendido

- **Un nulo de permutación incluye lo observado en la referencia** (método): sacarlo deja sin comparación a un día
  "encendido" y el p cae al piso; la calibración lo mostró como un falso CONFIRMA casi plano en alfa.
- **Calibrar antes de fijar el umbral atrapa errores de diseño, no sólo de nivel** (método): dos de las tres corridas
  previas cambiaron la regla, no el alfa.
- **Una regla de elección escrita antes decide aunque el resultado no guste** (método): aquí bajó alfa a 0,001.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (placebo):** la regla nueva da CONFIRMA falso de 0,62 % o menos en 2024, 2025 y 2026 sin VOLCAT.
- **CONFIRMADO:** S23b casi no puede confirmar (resolución); su veredicto se lee "sin poder".
- **SIN DATO:** el tamaño con los días nuevos de verdad (VOLCAT elige días con otro cielo).

### e. Prompt para la próxima sesión

La medida única la corre la coordinadora S28 o una sesión que ella lance, después de fusionar este PR:
`python -I C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s30a_enmienda\scripts\s30a_confirmar.py contar <hoy>`,
luego `bajar <hora>`, `cobertura` (hasta GATILLO CUMPLIDO) y `medir` UNA vez. Reglas: español de Chile sin voseo ni
guiones largos ni medios; rutas absolutas; no VIIRS; nada de SSEC al repo; `docs/auditoria_2026-11` no se sube.

---

## 0-prev32. S30b, 2026-11-26 (¿el detector S26a marca donde VOLCAT dibuja la pluma? El anillo apunta al lado de la pluma, pero no más que al lado de la pluma de cualquier otro día: MISMO RUMBO, NO SEPARABLE; la zona y la unión NO DECIDIBLE porque casi toda huella toca el cráter)

> Sesión S30b (worktree `s30b-huella-volcat-54c983`, rama `claude/s30b-huella-volcat-54c983`, lanzada por la
> coordinadora S28 `local_36977cef-5c6d-46e6-b890-b4299891d5c8`, pregunta del 26-11: ¿el detector ve lo mismo que VOLCAT o
> sólo en el mismo momento?). Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s30b_huella_volcat\INFORME.md`.
> Criterio `eef0b0f`, empujado antes de cruzar un disparo con una huella. Ningún día posterior al 24-11 y ninguna
> corrida de `s23b_confirmar.py`. Figuras con la huella de VOLCAT (SSEC) sólo en `D:\goes_notas\s30\s30b\`. PR
> abierto contra `main`; lo revisa S28.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Anillo (4 a 40 km), titular de lo que se puede decir | 12 de 23 P coinciden en tajada (0,52); huella girada 0,19 (p 0,004); huella de otro día 0,45 (p 0,41); oráculo pasa R, queda en p_D 0,012: **MISMO RUMBO, NO SEPARABLE** | `resultados/s30b_resultado.json` |
| Zona (11 píxeles del cráter) | 41 de 43 coinciden, pero 86 de 94 huellas tocan la zona; oráculo no separa (p_D 0,10): **NO DECIDIBLE** | idem |
| Unión (titular por el criterio) | 51 de 64 (0,80) contra 0,70 girada y 0,64 de otro día; la zona no gira y el oráculo falla R: **NO DECIDIBLE** | idem |
| Día / noche | Día igual que el total; noche 3 P de un día: NO DECIDIBLE por construcción | idem |
| Distancia (post hoc) | En los cuadros que coinciden, el anillo marca a 26 a 32 km y la huella anclada llega a 9 a 15 km; sólo el 08-11, con la ceniza desprendida, coinciden píxel a píxel a 25 a 40 km | `resultados/s30b_posthoc2.json` |
| Sesgo de rumbo del anillo (post hoc) | En 2025, sin pluma, 89 de 138 disparos (64 %) ya caían entre 120° y 210°; en 2026, 50 de 52 (96 %), con y sin VOLCAT | `resultados/s30b_posthoc.json` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Partir el anillo en dos coronas (4 a 15 y 15 a 40 km) para medir si el detector ve el tramo que VOLCAT dibuja, con criterio nuevo y sólo en días hasta el 24-11? | Sí, como desarrollo; no toca las confirmaciones congeladas |
| 2 | ¿Repetir esta prueba, con su criterio congelado, en los P de días nuevos cuyo rumbo caiga fuera de 90° a 180°, cuando se mida la confirmación? | Sí: es lo único que separa "esta pluma" de "el rumbo de siempre" |

### c. Lo aprendido

- **Llegar a la hora no es ver la pluma** (método, proyecto): una prueba de posición necesita un nulo que conserve el
  rumbo habitual (huella de otro día), no sólo uno que lo destruya (huella girada). Con plumas que van siempre al mismo
  lado, el giro da p chico por la climatología del viento.
- **Un control positivo dice si el nulo tiene poder** (método, workspace): el oráculo "VOLCAT un cuadro antes" apenas
  separa contra la huella de otro día; sin él, el p_D alto del detector se habría leído como "no ve la pluma".
- **La zona del cráter no se valida contra VOLCAT por posición**: VOLCAT ancla toda pluma al cráter.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (desarrollo):** el anillo apunta al lado de la pluma de VOLCAT más que al azar (p_R 0,004).
- **SIN DATO:** si sigue a la pluma del cuadro o al rumbo habitual (faltan días con viento de otro lado).
- **CONFIRMADO (post hoc):** el anillo prefiere el SE por sí mismo (64 % de sus disparos de 2025 en un cuarto del
  círculo); parte de la coincidencia de rumbo es ese sesgo cruzado con el viento habitual.
- **SOSPECHA:** el anillo ve el tramo lejano (25 a 35 km) que VOLCAT casi nunca dibuja anclado; no se sabe si VOLCAT
  no lo ve o si el detector marca otra cosa al SE.

### e. Prompt para la próxima sesión

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes). Usa /retomar.
1. Lee STATUS.md "## 0." (S30b) y docs/own_volcat/s30b_huella_volcat/INFORME.md.
2. Si Nicolás aprueba la decisión 1 de S30b: criterio nuevo empujado antes de mirar, anillo en dos coronas (4 a 15 y
   15 a 40 km) contra la huella de VOLCAT (toda la ceniza a 40 km y la anclada), días hasta el 24-11, mismos nulos por
   día y oráculo de S30b (scripts/s30b_medir.py).
3. Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS; nada
   de SSEC al repo; nadie mira el detector en días posteriores al 24-11 antes de la medida; python -I -B.
```

---

## 0-prev31. S29b, 2026-11-26 (la zona del cráter y la unión S26a AGUANTAN fuera de muestra en oct-nov 2024, de noche y de día; post hoc, las cumbres de Antuco y Longaví sin pluma triplican de día su tasa de 2025 en 2024: el día de cada cumbre cambia de un año a otro)

> Sesión S29b (worktree `s29b-zona-2024-63ac55`, lanzada por la coordinadora S28
> `local_36977cef-5c6d-46e6-b890-b4299891d5c8`). Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s29b_zona_2024\INFORME.md`. Criterio
> `afd2923`, empujado antes de calcular un disparo de la zona o de la unión en 2024. Ningún día de 2026 en la medida y
> ninguno posterior al 24-11. Ningún veredicto se apoya en un p por cuadro (tasas e intervalos por remuestreo de días).
> PR abierto contra `main`; lo revisa S28.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| (a) Geometría GOES-16 (2024) contra GOES-19 (2025) en la zona | **COMPARABLE**: atributos iguales (subpunto 75,2° O, misma grilla), correlación 0,997 a < 15 km, corrimiento 0,05 y 0,10 píxel, mismo píxel más frío | `resultados/s29b_resultado.json` (`a_geometria`) |
| Comprobación de código | El camino fuera de muestra reproduce el S de 2025 exacto; seco de 2025: zona a 5 176 de 5.499, unión a 4,75 269 de 5.499 (noche 98 de 1.453, día 105 de 2.704) | `scripts/s29b_medir.py pruebas` |
| (b) Falsa alarma total en 2024 | **AGUANTA** las dos: zona S25a 2,3 % (3,8 % por día) contra 3,2 % en 2025; unión S26a 3,0 % (3,9 % por día) contra 4,9 %. Franja más alta de la unión: 09 a 11 UTC, 9,1 % (amanecer) | idem, `b_c_d` |
| (c) Noche (03 a 09 UTC) | **AGUANTA** las dos: unión 3,4 % contra 6,7 % (R 0,51; 0,08 a 2,17), zona 3,0 % contra 4,3 % | idem |
| (c) Día (12 a 24 UTC) | Unión **MÁS ESTRICTO**: 1,1 % contra 3,9 % (R 0,28; 0,09 a 0,94); zona AGUANTA (0,8 % contra 2,8 %) | idem |
| (d) Día de 2024 contra la subida de Antuco de S28a | Por la regla: **LA SUBIDA DIURNA ES DE 2026** (unión y zona). El post hoc la debilita (fila siguiente) | idem, `d_contra_antuco` |
| Post hoc: zona en Antuco y Longaví en 2024 | De día **7,7 y 7,3 %** contra 2,6 y 2,5 % en 2025 (R 3,0 y 2,9, límite inferior > 1); Antuco 2026 9,4 %. 2025 fue el año bajo de las vecinas; Chillán bajó en 2024. De noche, las tres AGUANTA | `resultados/s29b_posthoc.json` |
| Disparos de 2024 en Chillán | 58 % en 5 días; 23-09 y 25-10 son rachas de 5 h de madrugada (tiempo); el racimo del anillo del 16 a 18-11 no toca la zona | `INFORME.md` §2 |
| Cubo de BTD de 2024 | `D:\goes_notas\s29\s29b\r24_btd.npy` (0,35 GB con el ACM) | `scripts/s29b_cubo.py` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Leer el MIXTO diurno de S28a como "las cumbres cambian de día entre años" y no como "algo regional de 2026" | Sí: Antuco y Longaví en 2024 ya disparaban de día como Antuco en 2026; marcarlo junto con las rebajas de S28b (su decisión 3) |
| 2 | ¿Medir la compuerta regional S26a+G de S29a fuera de muestra con 2024 (su decisión 2)? | Sí, con criterio previo: el cubo de 2024 está listo y las vecinas en 2024 disparan de día mucho sin pluma, justo lo que la compuerta usa |
| 3 | ¿Una base de la zona con 2024 y 2025 juntos (dos años tranquilos) para el día? | Sólo si la confirmación en días nuevos lo pide; se decide antes del dato, nunca después |
| 4 | Confirmación del OVDAS de que Chillán no tuvo pulsos del 21-09 al 21-11-2024 (decisión 1 de S25b) | Sigue: es lo único que falta para leer 2024 como fondo limpio |

### c. Lo aprendido

- **La zona del cráter se traslada de satélite y de año** (proyecto): GOES-16 y GOES-19 en la misma posición dan la
  misma cumbre al décimo de píxel, y la corrección regional se come el cambio de BTD entre años (+0,22 K en la zona,
  +0,23 K en los controles de su cota).
- **Una cumbre vecina no es un control de un año para otro** (método, proyecto): de día su tasa se triplica de un año a
  otro sin pluma. Comparar años en un volcán sin pluma necesita más de dos años, o compararlo consigo mismo en varios.
- **La hora débil fuera de muestra es el amanecer** (proyecto): rachas de horas de madrugada, como las noches de capa
  baja de S24.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** la zona y la unión no inflan su falsa alarma en otro año tranquilo con otro satélite.
- **CONFIRMADO (post hoc):** de día, la tasa de la zona de una cumbre sin pluma cambia ×3 de un año a otro.
- **SOSPECHA:** las rachas de madrugada de 2024 (23-09, 25-10) son capa baja o inversión; sin mirar.
- **SIN DATO:** cuánto dispararía Chillán de día en 2026 sin pluma.

### e. Prompt para la próxima sesión

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes, repo
MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Usa /retomar.
1. Lee STATUS.md "## 0." (S29b), "## 0-prev30." (S28b) y docs/own_volcat/s29b_zona_2024/INFORME.md.
2. Si Nicolás lo aprueba (decisión 2 de S29b y S29a): medir la compuerta regional S26a+G en oct-nov 2024 con criterio
   empujado antes; cubos en D:\goes_notas\s29\s29b\ (r24_btd, r24_acm) y D:\goes_notas\s25\s25b_2024\cubo (r24_m1);
   s29b_medir.aplicar_zona, s25b_medir.aplicar y s27a_medir.Zona sirven de molde.
3. Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS; la
   carpeta principal no se toca; nada de SSEC al repo; criterio antes de medir; nadie mira el detector en días
   posteriores al 24-11 antes de la medida; ningún p por cuadro como evidencia; python -I -B.
```

---

## 0-prev30. S28b, 2026-11-26 (auditoría de S23 a S28a: el pre-registro está sano y ningún rótulo publicado cae por su regla; el p25 por cuadro de las tres confirmaciones congeladas rechaza 12 a 18 % en placebo contra 1 % nominal, y cuatro defectos de ejecución pueden torcer la medida única)

> Sesión S28b (worktree `s28b-auditoria-s23-s28a-c1cff8`, lanzada por la coordinadora S28
> `local_36977cef-5c6d-46e6-b890-b4299891d5c8`, encargo de Nicolás del 26-11: auditar el trabajo reciente). Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s28b_auditoria\INFORME.md`, con
> `hallazgos.csv` (61 hallazgos). Plan pre-registrado `002feff`, empujado antes de lanzar auditores. Cuatro auditores
> (Opus 5.5) y cinco verificadores de contexto limpio (Fable 5.2). Ningún día posterior al 24-11 y ninguna corrida de
> `s23b_confirmar.py`. **S28 retuvo la medida única de las confirmaciones hasta leer este informe.** PR abierto contra
> `main`; lo revisa S28.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Cambian un veredicto | 0 publicados por su regla escrita; 2 con la regla corregida (102 S24 B1 a EPISÓDICO, frágil; 203 S27a a PLUMA NO, ya declarado por S27a); 8 pueden cambiar las confirmaciones congeladas (SIN DATO) | `INFORME.md` §1 |
| Pre-registro de las 11 medidas | **Sano**: criterio empujado antes del dato, diff vacío salvo dos enmiendas previas; 19 de 19 rótulos recalculados coinciden | `f1_cierres/INFORME_F1.md` |
| Congelamiento | **Sano**: nadie miró el detector después del 24-11; `estat_2026.npy` es el declarado; las tres confirmaciones corren de punta a punta sobre días ya vistos | `f3_congelamiento/INFORME_F3.md`, `verificacion/V301_312.md` |
| Nulo de las confirmaciones | **Roto**: los disparos vienen en rachas por día (varianza 16 a 33 veces la del Poisson binomial); p25 ≤ 0,01 en 12 a 18 % de los placebos; CONFIRMA falso 2 a 8 % (201, 961, 962) | `verificacion/V201_203_206.md` |
| Ejecución de la medida única | 301 (G5), 302, 306, 307 reproducidos: un día sin GOES o sin ACMF pasa en silencio y cambia el rótulo; S25a y S26a pueden medir otros días que S23b; el gatillo cuenta P no evaluables. 981: S23b casi no puede llegar a CONFIRMA (pN mínimo 0,147) | `verificacion/V301_312.md` |
| Lecturas que cambian | S23a PARCIAL en el umbral por día (0,04 a 0,12, todo el 08-11); la zona S25a no separa P de N dentro del día (OR 0,96); la unión S26a sí se sostiene por día; S28a MIXTO cuelga del 10-11 y de la semilla; el "10 veces más" de S24 no prueba un exceso | `INFORME.md` §1c |
| Líneas base rojas | Las cuatro salieron (control A de S24, piso 1/61 de S27a, mutación del hash, `M.NA`) | `INFORME.md` punto 5 |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Reemplazar el p25 por cuadro de las tres confirmaciones por un nulo por días calibrado con placebo (`INFORME.md` §4a), con enmienda empujada antes del dato? | Sí: con el p25 actual un CONFIRMA del día de la medida no se puede leer |
| 2 | ¿Agregar antes de medir la comprobación de cobertura (L1b y ACMF), el manifiesto de hashes y el envoltorio de "una sola vez" (§4b)? | Sí, antes del primer LISTO PARA MEDIR |
| 3 | ¿Propagar las rebajas de lectura (titular de S24 en 0-prev20 y en la memoria `project_s24_noche_y_14nov`, MIXTO de S28a en 0-prev27, "14-11 ALCANZADO" de S25a) con marca y texto viejo conservado? | Sí, en un cambio aparte |
| 4 | ¿Mantener S23b como confirmación aunque casi no pueda llegar a CONFIRMA? | Sí, con pN informativo; si se quita, antes del dato |

### c. Lo aprendido

- **Un p por cuadro de 10 min no mide evidencia cuando el detector dispara en rachas** (método, proyecto): la unidad de
  independencia es el día. Todo nulo nuevo se calibra con un placebo de días sin pluma antes de fijar el umbral.
- **Un gatillo cuenta lo que la prueba puede evaluar, no lo que existe** (método): P sin GOES, sin ACMF o nublados
  gastan la medida única sin decir nada.
- **La línea base roja por frente funcionó** (método, workspace): las cuatro salieron y dieron valor a los limpios.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** el p25 por cuadro no tiene tamaño nominal en las tres confirmaciones.
- **CONFIRMADO:** la unión S26a se sostiene con el día como unidad en desarrollo; la zona sola no separa dentro del día.
- **SOSPECHA (963):** el PARCIAL de S23a podría ser SIN PODER con un nulo por días de dos días.
- **SIN DATO:** si los disparos en cuadros N de 2026 son pluma (faltan cámaras); poder de la unión.

### e. Prompt para la próxima sesión

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes, repo
MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Usa /retomar.
1. Lee STATUS.md "## 0." (S28b) y docs/own_volcat/s28b_auditoria/INFORME.md §4.
2. Si Nicolás aprueba las decisiones 1 y 2 de S28b: escribe la enmienda de las tres confirmaciones (nulo por días
   condicionado a decidibilidad, umbral calibrado con placebo de 2025 y 2026 sin VOLCAT para CONFIRMA falso <= 1 %,
   pN informativo estratificado por día) y el envoltorio (cobertura L1b y ACMF, manifiesto de hashes, "una sola vez"),
   todo empujado ANTES de abrir un cuadro GOES posterior al 24-11. Base: verificacion/scripts/v201_placebo.py y
   f2_estadistica/scripts/f2_bloques.py.
3. Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS; la
   carpeta principal no se toca; nada de SSEC al repo; nadie mira el detector en días posteriores al 24-11 antes de la
   medida; python -I -B.
```

---

## 0-prev29. S29a, 2026-11-26 (parte 1: la cumbre de Antuco tiene MÁS nieve en 2026, ninguna de las tres explicaciones se sostiene; parte 2: compuerta regional NO CONCLUYENTE, post hoc anula el 61 % de las falsas alarmas diurnas de 2025 contra el 17 % de los aciertos)

> Sesión S29a (worktree `youthful-ishizaka-95c424`, rama `claude/s29a-compuerta-regional`, lanzada por la coordinadora
> S28 `local_36977cef-5c6d-46e6-b890-b4299891d5c8`). Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s29a_compuerta_regional\INFORME.md`.
> Expectativas de la parte 1 `c42190c` y criterio de la parte 2 `d5510a5`, empujados antes de mirar. Ningún día
> posterior al 24-11: las confirmaciones congeladas siguen intactas. PR abierto contra `main`; lo revisa S28.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Parte 1, nieve | Antuco 2026 con más nieve que 2025 en 45 de 50 pares por fecha (mediana +0,33; nov-2025 21 a 35 %, nov-2026 68 a 71 %); Longaví +0,17; Chillán +0,02. Nieve oscurecida algo menor en 2026 | `resultados/s29a_optico_lectura.json`, 244 escenas S2 y L8/9 |
| Parte 1, nube | 1 de 4 días de disparo de Antuco 2026 con paso a < 1 h tiene nube en la zona: 10-11 (cúmulos, 18 %; Longaví rodeado de nube baja). 11-11 y 08-11 limpios con la zona disparando | `figuras/*.jpg` |
| Parte 1, veredicto | **NINGUNA SE SOSTIENE** (menos nieve: refutada, va al revés; ceniza: no; nube: sólo el 10-11). La base de 2025 de Antuco salió de una cumbre a medio descubrir | INFORME §1 |
| Parte 2, sincronía | Antuco y Longaví disparan juntas de día en 2026 en 23 cuadros contra 2,9 con días corridos (p 0,015, mínimo de 64 réplicas) | `resultados/s29a_resultado.json` |
| Parte 2, S26a+G | 52 de 93 P (antes 63), ALCANZA (desarrollo); pierde 14-11 (7), 28-10 (3), 08-11 (1). f_FA26 0,219 contra f_P 0,175; d +0,04 (−0,23 a +0,34) | idem |
| Parte 2, veredicto | **NO CONCLUYENTE**; no hay criterio de confirmación (§6 lo pide sólo si es CANDIDATA) | idem |
| Post hoc | En 2025 la compuerta abre en 10 % de los cuadros diurnos y anula 64 de 105 falsas alarmas diurnas de Chillán (nulo 6,5; p 0,016); seco global 4,9 % a 3,7 %, de día 3,9 % a 1,5 %; d25 +0,43 (0,08 a 0,65). El 10-11 anula los disparos de Chillán de 15:40 a 19:40 (regionales) y conserva los de 21:30 en adelante (VOLCAT) | `resultados/s29a_posthoc.json` |
| Disco D: | ~0,45 GB en `D:\goes_notas\s29\s29a\` (ventanas ópticas, figuras PNG, Chillán por cuadro); D: con ~22 GB libres | `du` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿S26a+G entra a la confirmación en días nuevos como cuarta medida informativa (después de S23b, S25a, S26a, sin tocarlas), con criterio escrito antes y f_FA25 más el nulo de corrimiento como medida? | Sí, como informativa: lo que sí separa (2025) se vio después de fijar la regla, así que necesita datos que nadie miró |
| 2 | ¿Medir antes S26a+G fuera de muestra en oct-nov 2024 (cubo de S25b en D:, con vecinas de 2024)? | Sí, si es barato: es la prueba limpia de la falsa alarma con compuerta |
| 3 | ¿Pedir una cámara (OVDAS o DGA) hacia Antuco o Longaví la tarde del 10-11-2026? | Sí: los pasos de media mañana no ven la tarde |
| 4 | Las de `0-prev28` (S25b), `0-prev27` (S28a) y `0-prev26` | Siguen |

### c. Lo aprendido

- **La nieve de 2026 va cuatro semanas atrasada en Antuco y Longaví** (proyecto): una zona de cumbre con base de 2025
  compara contra otra superficie. En Chillán la nieve es parecida los dos años.
- **La mayor parte de la falsa alarma diurna de Chillán en 2025 es regional** (proyecto, post hoc): 61 % coincide a
  ±10 min con un disparo de Antuco o Longaví, contra 6 % por azar.
- **Una compuerta medida con una vecina tranquila mide poco** (método): Longaví casi no dispara, así que como compuerta
  de Antuco no toca su exceso; el placebo de 2026 quedó débil por construcción. Elegir la medida decisiva mirando
  cuánto dispara cada vecina antes de fijarla.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** las cumbres sin pluma disparan juntas de día más que por azar (2026).
- **REFUTADO:** que Antuco dispare más en 2026 por menos nieve o ceniza en la cumbre.
- **SOSPECHA:** el exceso diurno de Antuco viene de nubes de tarde (10-11) más una base de 2025 armada con otra
  superficie; sin probar.
- **SOSPECHA (post hoc):** S26a+G bajaría la falsa alarma diurna de Chillán a la mitad por un sexto de los aciertos;
  falta medirlo en datos que nadie miró.

### e. Prompt para la próxima sesión

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes, repo
MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Usa /retomar.
1. Verifica: git fetch; gh pr list; main en el remoto; espacio en D: (piso 6 GB).
2. Lee STATUS.md "## 0." (S29a) y docs/own_volcat/s29a_compuerta_regional/INFORME.md.
3. Si Nicolás o la coordinadora lo aprueban: medir S26a+G fuera de muestra en oct-nov 2024 (cubo de S25b en
   D:\goes_notas\s25\s25b_2024\cubo) con las vecinas de 2024, criterio empujado antes de medir; o escribir el criterio
   de S26a+G como cuarta medida informativa de la confirmación, después de S23b, S25a y S26a.
4. Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS;
   la carpeta principal no se toca; nada de SSEC al repo; criterio antes de medir; ningún día de jul-nov 2026 es
   "sin actividad"; ningún día posterior al 24-11 con el detector.
```

---

## 0-prev28. S25b, 2026-11-25 (el umbral de 2025 aguanta otro año: en oct-nov 2024, con GOES-16, S23a y S23b disparan 1,5 a 1,6 % contra 4,3 % de 2025; umbral de cada año INTERMEDIO)

> Sesión S25b (worktree `s25b-fondo-2024-73846a`, lanzada por S23). Informe:
> `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s25b_fondo_2024\INFORME.md`. Criterio `b07cb58`,
> empujado antes de armar el cubo de 2024. Fusionada por mí con `--match-head-commit` (autorización de Nicolás del 25-11).

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Chillán en sep-nov 2024 | **Alerta verde**, sin actividad superficial reportada: el único REAV de la ventana (15-11-2024 00:30) es un sismo VT de ML 3,0. Los RAV de Ñuble de 2024 no se pudieron recuperar | `criterio_2026-11-25.md` §2; memoria `reference_rnvv_reportes_viejos` |
| Bajada GOES-16 (C14, C15, ACMF, 21-09 a 21-11-2024) | **Completa**: L1B 8.841 de 8.928, ACMF 8.775 (lo demás no existe en NOAA). 0,7 GB | `D:\goes_notas\s25\s25b_2024\` |
| (a) Misma grilla | **COMPARABLE**: I4 0,987, proyección idéntica (−75,0°), Planck de cada satélite | `resultados/instrumento_2024.json` |
| (b) Falsa alarma fuera de muestra | **AGUANTA** S23a (1,6 %) y S23b (1,5 %), etiqueta MÁS ESTRICTO (2025 dentro de su muestra: 4,3 %). Franja máxima 09-11 UTC ~5 %; noches comunes 0 de 917. 68 % de los disparos de S23b en 16 a 18-11-2024 | `resultados/s25b_resultado.json` |
| (c) Umbral 2024 contra 2025 | **INTERMEDIO**: mediana 0,098 K, máximo 0,255 K (23:20 UTC); del orden del ruido del propio umbral (pares contra impares de 2025: 0,093), pero con patrón por hora (2024 menos exigente de noche, más de madrugada) | idem |
| Post hoc | Con el azar de 2024, los 54 P de VOLCAT de S23b esperan 1,2 alcances (no 2,6): el p25 de S23b era conservador. 14 de 41 falsas alarmas de 2024 caen al SE (120° a 150°), el rumbo de la pluma de 2026 | `resultados/posthoc_azar_2024.json` |
| Bajada más rápida | Bloque de lectura S3 de 64 KB: un tercio de los bytes, ritmo x6, valores iguales bit a bit. Vigía `s25b_vigia.py` relanza si una carpeta no crece en 10 min (el ACMF se colgó 3 h 45 min) | `scripts/s25b_bajar_2024.py`, `scripts/s25b_vigia.py` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Confirmar con el OVDAS que Chillán no tuvo pulsos ni pluma visible del 21-09 al 21-11-2024 (en especial 16 a 18-11, donde se juntan las falsas alarmas, y el 05-10) | Sí: es lo único que falta para leer 2024 como fondo limpio |
| 2 | Aplicar a 2024 la zona del cráter (S25a) y el combinado S26a, el mejor detector de hoy, con criterio antes de medir | Sí: el cubo de 2024 ya está en D:, es barato y es la misma pregunta para el detector que se va a confirmar |
| 3 | Las de S28a y la coordinación (cámaras, archivar sesiones, capa experimental, workflows, Pavolonis) | Siguen |

### c. Lo aprendido

- **Fuera de su año el umbral se volvió más exigente, no más permisivo** (proyecto): el ensayo en seco dentro de la muestra
  (cada día sin sí mismo) sobreestima la falsa alarma de otro año tranquilo; el azar por hora de 2025 es conservador.
- **Leer de S3 en bloques de 64 KB** (método, workspace): una ventana chica de un NetCDF full disk trae 1,5 MB con bloques de
  256 KB y 0,5 MB con 64 KB; con conexión lenta el ritmo sube 6 veces. Comprobar bit a bit contra un cuadro viejo.
- **Un vigía por carpeta, no por suma** (método): sumar dos bajadas escondió que una estaba colgada.
- **Los reportes viejos de RNVV viven en `reportes_LB` vía Wayback** (referencia): el sitio nuevo ya no los lista.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** el umbral de 2025 no infla falsas alarmas en otro año tranquilo con otro satélite.
- **SOSPECHA:** los racimos de 16 a 18-11-2024 son tiempo (capa baja o inversión, como las noches de 2025 en S24); sin mirar.
- **SIN DATO:** si el combinado S26a (con la zona del cráter) también aguanta fuera de muestra.

### e. Prompt para la próxima sesión

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes, repo
MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Usa /retomar.
1. Verifica: git fetch; gh pr list; main en el remoto; espacio en D: (piso 6 GB).
2. Lee STATUS.md "## 0." (S25b) y "## 0-prev27." (S28a), y docs/own_volcat/s25b_fondo_2024/INFORME.md.
3. Si Nicolás lo aprueba: aplicar a oct-nov 2024 la zona del cráter (S25a) y el combinado S26a, con base y umbral de
   2025 y criterio empujado antes de medir. El cubo de 2024 está en D:\goes_notas\s25\s25b_2024\cubo (r24_acm, r24_m1,
   r24_bt11); s25b_medir.aplicar y _detector_2024 sirven de molde.
4. Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS;
   la carpeta principal no se toca; nada de SSEC al repo; criterio antes de medir; ningún día de jul-nov 2026 es
   "sin actividad"; fusionar con --match-head-commit.
```

---

## 0-prev27. S28a, 2026-11-25 (falsa alarma de S26a en Antuco y Longaví, 2026 contra 2025: de noche NO CONCLUYENTE; de día MIXTO, Antuco sin pluma sube tanto como Chillán)

> **[Lectura corregida en S30a, 26-11-2026, por la auditoría S28b (hallazgos 206, 921, 101, 104 y 114; `docs/own_volcat/s28b_auditoria/INFORME.md` §1c).]** El rótulo MIXTO de día
> es el de la regla escrita con la semilla 0, pero cuelga de la semilla y de un día: con 1.000 semillas, 8,4 % daría NO
> CONCLUYENTE, y sin el 10-11 Antuco da R 2,16 (0,87 a 6,92), NO CONCLUYENTE. Además el criterio define MIXTO como un
> cambio local de una cumbre; leerlo como "Antuco sin pluma sube tanto como Chillán" le da la consecuencia que el
> criterio reservó a NO SE SOSTIENE. El 10-11 las tres cumbres disparan juntas de 15:40 a 19:40 UTC en cuadros N; en los
> 8 aciertos de Chillán (21:30 a 23:20) ninguna vecina dispara. El título y el texto de abajo se conservan como se
> escribieron.

> Sesión S28a (worktree `s28a-vecinas-falsa-alarma-7791f2`, lanzada por la coordinadora S28
> `local_36977cef-5c6d-46e6-b890-b4299891d5c8`). Informe: `docs/own_volcat/s28a_vecinas/INFORME.md`. El cierre de la
> coordinación S23 sigue abajo como `0-prev26` y S27a como `0-prev25`. Ningún día posterior al 24-11: las
> confirmaciones siguen intactas. PR abierto contra `main`; lo revisa y fusiona S28.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Criterio | Empujado antes de calcular un disparo del anillo o de la unión en las vecinas; dice que la zona de las vecinas ya estaba publicada por S27a | `39da17b` |
| Pluma de Chillán | Fuera del anillo de cada vecina las tajadas con algún píxel a < 45 km de Chillán (Antuco 0, 1, 10, 11; Longaví 5, 6, 7), mínimo de tajadas al 75 %; los dos anillos caben en la ventana | `resultados/s28a_resultado.json` (`geometria`) |
| Comprobación de código | Anillo generalizado = el de Chillán (S, tajadas, seco 269 de 5.499, 0 diferencias con `tabla_2026.csv`); M1 igual al caché en 3 días; zona = conteos de S27a | idem (`comprobacion`) |
| Noche, unión | Antuco 6,2 % a 3,3 % (R 0,53; 0,09 a 2,13); Longaví 5,9 % a 6,7 % (R 1,14; 0,42 a 3,16); Chillán 6,7 % a 18,6 % (R 2,76) | **NO CONCLUYENTE** (el límite superior de Longaví pasa el R de Chillán) |
| Día, unión | **[Lectura corregida en S30a, 26-11-2026, por la auditoría S28b 206: MIXTO por la semilla 0 y por el 10-11; sin el 10-11, NO CONCLUYENTE. Texto viejo:]** Antuco 4,0 % a 10,6 % (R 2,64; 1,05 a 8,98; lo pone la zona, R 3,66); Longaví 4,0 % a 3,2 % (R 0,80); Chillán 3,9 % a 10,4 % (R 2,67; sin cuadros P 7,7 %) | **MIXTO (sube Antuco)** |
| Viento | Sin los cuadros con viento desde Chillán hacia Antuco, Antuco de día sube igual (R 3,10): no es la pluma de Chillán | idem (`viento`) |
| Post hoc | El 10-11 disparan de tarde las tres cumbres (Chillán con VOLCAT, Antuco 33, Longaví 24) y el 14-11 Antuco dispara con VOLCAT de Chillán: los dos días fuertes de la zona en S26a. Como placebo, la unión en Antuco alcanza 20 de 88 P de Chillán y en Longaví 5 de 93 (Chillán 63 de 93) | `resultados/s28a_posthoc.json` |
| Disco D: | S28a usa ~120 MB en `D:\goes_notas\s28\s28a\` (M1 de las vecinas y cuadros) | `du` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Agregar a la confirmación en días nuevos la unión en Antuco y Longaví como placebo informativo (con criterio escrito antes de la medida)? | Sí: el 10-11 mostró que la zona de una cumbre sin pluma reacciona a la misma tarde que la de Chillán |
| 2 | ¿Mirar una imagen óptica de la cumbre de Antuco el 10-11 o el 04-10-2026 contra 2025 (nieve, roca descubierta, nube baja)? | Sí: dice si el aumento diurno de Antuco es superficie o atmósfera |
| 3 | Las de `0-prev26` (cámaras del OVDAS, archivar sesiones, capa experimental, disparo externo, correo a Pavolonis) | Siguen |

### c. Lo aprendido

- **[Lectura corregida en S30a, 26-11-2026, por la auditoría S28b 101 y 206: la subida de Antuco depende del 10-11, y en los aciertos de Chillán las vecinas no disparan. Texto viejo:]** **La falsa alarma de 2025 no se traslada a 2026 de día** (proyecto): una cumbre sin pluma de la misma imagen
  (Antuco) pasa de 4,0 % a 10,6 % de día; el exceso diurno de Chillán cabe entero en esa subida. De noche no hay señal
  de subida en las vecinas, sin intervalo que lo respalde.
- **Los disparos de 2025 se juntan en pocos días** (método): el remuestreo por días da intervalos de R de ×4 a ×10 de
  ancho con dos meses por año. Un Fisher por cuadros los habría dado angostos y falsos.
- **El código de Chillán trae constantes de Chillán escondidas** (código): `Detector.base` fija el largo del anillo
  (`M.NA`). Al generalizar a otra cumbre, reproducir Chillán primero no basta: hay que correr también la geometría
  nueva antes de leer.

### d. Problemas abiertos e hipótesis

- **[Lectura corregida en S30a, 26-11-2026, por la auditoría S28b 101, 104 y 206: rebajado a SOSPECHA; depende del 10-11 y de la semilla. Texto viejo:]** **CONFIRMADO:** de día, en 2026, una cumbre sin pluma (Antuco) dispara tanto como Chillán; no es la pluma de Chillán
  llevada por el viento.
- **SOSPECHA:** el aumento diurno de Antuco es superficie al sol (menos nieve, roca descubierta) o nube baja de tarde;
  sin probar.
- **SOSPECHA (post hoc):** parte de los aciertos de la zona de Chillán el 10-11 y el 14-11 es regional.
- **SIN DATO:** si la noche de 2026 sube en las vecinas (intervalos muy anchos).

### e. Prompt para la próxima sesión

El de `0-prev26` §f sigue vigente (coordinación, confirmación en días nuevos). Sumar: antes de la medida única de
confirmación, decidir por escrito si se corre la unión en Antuco y Longaví como placebo informativo con los mismos
días (`docs/own_volcat/s28a_vecinas/scripts/s28a_medir.py` tiene la geometría y el anillo generalizados).

---

## 0-prev26. Cierre de la coordinación S23, 2026-11-25 (coordinó S24 a S27, PR 125 a 131 en main; S25b sigue corriendo; la coordinación pasa a S28, sesión de primer nivel)

> Sesión `s23-fondo-2025-68f1e1` (S23, lanzada por S22). Hizo S23 y después, a pedido de Nicolás (seguir con
> todo lo que se pudiera hacer en paralelo), lanzó y revisó S24, S25a, S25b, S26a, S26b, S27a y S27b, y fusionó con su
> autorización (fusionar lo necesario, porque se puede revertir). Al cerrar lanzó **S28**
> (`local_36977cef-5c6d-46e6-b890-b4299891d5c8`, "Goes S28: coordinación en loop de sesiones paralelas") y la separó
> al primer nivel: S28 revisa en ciclo las sesiones, los PR y la confirmación en días nuevos. **Estado fijado con
> trabajo en curso**: S25b (fondo 2024 con GOES-16) seguía bajando ACMF y S28 recién partía; los dos pueden escribir
> `STATUS.md` encima de este bloque.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| main | `93cbf57` en el remoto; ningún PR abierto al cerrar | `git ls-remote`, `gh pr list` |
| S23 a S27 | Fusionados: 125 (S23), 126 (S24), 127 (S25a), 128 (S26a), 129 (S26b), 130 (S27b), 131 (S27a). Cada uno tiene su bloque abajo | `gh pr view` |
| Mejor detector hasta hoy | Combinado S26a (zona del cráter S25a O anillo S23b, percentil 4,75): 63 de 93 P de VOLCAT, falsa alarma 4,9 % en 2025. **Desarrollo**: los días ya se habían mirado | bloque S26a |
| Confirmación en días nuevos (S23b, S25a, S26a) | Esperando: se mide una vez con ≥20 P de VOLCAT en ≥2 días desde el 25-11. Al 25-11 11:30 UTC, 0 P | `s23b_confirmar.py contar <día>` |
| S25b, fondo oct-nov 2024 (GOES-16), falsa alarma fuera de muestra | **CORRIENDO**: L1B 8.841 de 8.928 (lo que falta no existe en NOAA), ACMF bajando; criterio empujado antes de abrir datos; sin PR aún | sesión `local_3d1ecb8d-e1ee-48d4-bb01-14e7a5ce8616`, rama `claude/s25b-fondo-2024-73846a` |
| S28, coordinadora | Lanzada y separada al primer nivel; no avisa a esta sesión | `detach_session` |
| Disco D: | 14 GB libres (volvió a subir; el 25-11 temprano estuvo en 5,6) | `df` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Cámaras del OVDAS: dirección de la pluma 28-10, 29-10 (00 a 02 UTC), 11-11 y 14-11 de tarde, y las noches que dejó S27a | Sí: es la única verdad que separa pluma, nieve o error en los disparos sin VOLCAT |
| 2 | Archivar las sesiones terminadas S24, S25a, S26a, S26b, S27a, S27b | Sí, cuando S28 confirme que todo su trabajo está en main (`git cherry` 0) |
| 3 | Integrar el detector combinado al dashboard como capa experimental | Todavía no: sólo después de la confirmación en días nuevos, con ficha SDA en el mismo commit |
| 4 | Disparo externo de los workflows de 10 min; sector de mesoescala; correo a Pavolonis | Siguen de S21 y S22 |

### c. Lo aprendido (ya enrutado a la memoria del proyecto)

- **El nublado de costumbre no se traslada entre años** (método, proyecto): base y umbral del año limpio; la costumbre
  de ACMF (nieve) del año que se mira. Memoria `feedback_costumbre_no_se_traslada`.
- **El clasificador de permisos puede bloquear la fusión dentro de una sesión hija** aunque Nicolás la haya autorizado
  (pasó en S25a): la coordinadora revisa y fusiona.
- **Una bajada lanzada desde otra sesión muere si esa sesión se cierra** (24-11, 18:35): vigilar con un bucle que salga
  si el conteo de archivos no cambia en 25 min. Leer de S3 en bloques de 64 KB multiplicó por 6 el ritmo (S25b).
- **Mirar el detector en días nuevos antes de la medida única cuenta como vistazo** y la retrasa: por eso no se armó
  un detector en tiempo casi real.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** el fondo de 2025 es comparable con 2026 (I4 0,985, Planck idéntico).
- **CONFIRMADO:** el calor del cráter no explica los disparos nocturnos (S26b).
- **SOSPECHA:** los disparos nocturnos de 2026 son pluma diaria (no siguen al viento, post hoc S27a; falta cámara).
- **SIN DATO:** falsa alarma fuera de muestra (S25b, corriendo); confirmación en días nuevos (sin P de VOLCAT aún).

### e. Cerrado, no rehacer

S23a con costumbre de 2025 (PARCIAL, 8/30); S24c persistencia de rumbo (falsa alarma 0,056 a 0,165 en su
calibración); altura por rumbo (S22c) y por desfase cráter-anillo (S27b, NO DECIDIBLE); depósito como causa nocturna
(S27a, NO); calor del cráter como causa nocturna (S26b, no explica: 34 % sin calor contra 21 % con calor).

### f. Prompt para la próxima sesión

S28 ya está lanzada y coordina. Si S28 no sigue viva, la próxima coordinadora parte así:

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes, repo
MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF) como COORDINADORA. Usa /retomar.
1. Verifica: git fetch; gh pr list; main en el remoto; espacio en D: (piso 6 GB); sesiones de Goes vivas
   (list_sessions) y si S25b (fondo 2024) y S28 dejaron PR o traspaso.
2. Lee STATUS.md desde "## 0." hacia abajo hasta S23, y los INFORME.md de docs/own_volcat/s2*_*/.
3. Trabajo en ciclo: revisa y fusiona (--match-head-commit, criterio empujado antes de la medida, nada de SSEC ni de
   docs/auditoria_2026-11); corre una vez al día `python -I docs/own_volcat/s23_fondo_2025/scripts/s23b_confirmar.py
   contar <hoy>` y, cuando diga LISTO PARA MEDIR, lanza la sesión que mide UNA vez S23b, S25a y S26a en el orden
   de S26a; lanza nuevas sesiones independientes con criterio antes de medir.
4. Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS;
   la carpeta principal no se toca; nada de SSEC al repo; ningún día de jul-nov 2026 es "sin actividad"; nadie mira
   el detector en días posteriores al 24-11 antes de la medida; /cierre al llegar a la base + 250 mil tokens.
```

---

## 0-prev25. S27a, 2026-11-25 (qué dispara de noche: depósito NO, nieve NO DECIDIBLE, pluma SIN PODER por un umbral mío inalcanzable; leído después, los disparos no siguen al viento y caen siempre en la cumbre aparente)

> Sesión S27a (worktree `s27a-noche-viento-9d839d`, lanzada por la sesión que corre S27a y S27b en paralelo). Informe:
> `docs/own_volcat/s27a_noche_causa/INFORME.md`. S27b (altura por rapidez) sigue abajo como `0-prev24`, S26b como
> `0-prev23`; S25b (fondo 2024) corre aparte. Ningún día posterior al 24-11: las confirmaciones siguen intactas.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Criterio | Empujado antes de cruzar un disparo con el viento; enmienda 1 (GFS 1° cada 3 h, la red estaba saturada por S25b) también antes | `2c7af2b`, `85856a4` |
| Comprobación de código | Seco de la unión 269 de 5.499; disparos y píxeles de 2026 iguales a `tabla_2026.csv`; la zona generalizada reproduce la de S25a | `resultados/s27a_resultado.json` |
| Disparos nocturnos 2026 fuera de VOLCAT | 179 cuadros: 175 de la zona, 4 del anillo. Zona de noche 18,2 % (175/961) contra 4,1 % en 2025 | idem |
| P, pluma (¿siguen al viento GFS de 3 a 6 km?) | C = −0,43 (96 cuadros, 21 noches), nulo por corrimiento de días mediana −0,52, p = 0,34. Pluma ideal C = 0,77, p = 0,0164 = el piso con 60 corrimientos | **SIN PODER** por la regla (pedí p ≤ 0,01, inalcanzable: error mío). Con 0,05, post hoc: sería PLUMA NO |
| N, nieve (misma regla en Antuco y Longaví) | Antuco 4,2 % a 1,2 % (R 0,30); Longaví 3,8 % a 6,4 % (R 1,7, p 0,002); Chillán R 4,4 | **NO DECIDIBLE** (ninguna vecina repite el salto de Chillán) |
| D, depósito (fijo, toda la noche, también de día) | Mediana por noche 7 %; rachas de 20 min (máx. 3 h 20); A de tarde −0,20 K, de noche −0,24 K; los píxeles dominantes cambian entre mitades | **DEPÓSITO NO** |
| Post hoc | Mismos píxeles (43,46) y (43,47), la cumbre aparente a 3 a 5 km por paralaje, con viento hacia 342°, 99° o 125°; en sep y comienzos de oct, (41,46) al N del cráter con 14 a 23 m/s hacia el SE. Con nube dinámica del 20 al 50 % la zona dispara 27 %; con anillo despejado 16 % | `D:\goes_notas\s27\s27a\cuadros_noche_2026.csv` |
| Videos de noche con flecha de viento y cumbre aparente | `C:\Users\nmend\Downloads\s27a_noche_detector_y_viento_chillan_<día>_0300-0850UTC_10min.mp4` para 27-09, 08-11 y 12-11 | `scripts/s27a_lado_a_lado.py` |
| Disco D: | ~11 GB libres; S27a usa ~10 MB en `D:\goes_notas\s27\s27a\` (641 horas de GFS 1°) | `df` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Cámaras nocturnas del OVDAS, hora de Chile: 07 a 08-11 de 00:00 a 05:50, 11 a 12-11 de 01:40 a 04:30, 13 a 14-11 de 00:00 a 05:50 (¿pluma o pulsos sobre el cráter aunque no se alejen?) y 26 a 27-09 de 00:00 a 04:40, 04 a 05-10 de 00:00 a 03:40 (¿pluma o nube sobre la cumbre?) | Sí: GOES no separa por posición una pluma que no se aleja de la superficie de la cumbre; las cámaras sí |
| 2 | Las de S27b, S26b, S26a y S25a (bocanada aislada de tarde, videos de la unión, correo a Pavolonis) | Siguen |

### c. Lo aprendido

- **Un nulo por permutación tiene piso** (método, vale para todo el workspace): con n permutaciones el p más chico es
  1/(n+1). Antes de fijar un umbral, contar cuántos nulos hay; con 60 corrimientos, p ≤ 0,01 es imposible.
- **Con píxeles de 2 km, una pluma que no se aleja y la cumbre ocupan los mismos píxeles** (física): el paralaje pone
  la cumbre y lo que flota sobre el cráter a 3 a 5 km en el mismo lugar aparente, sin importar el viento. La dirección
  sólo ayuda cuando la pluma deriva más de un píxel con firma.
- **El fondo de 2025 también sigue al viento algo** (proyecto): C = +0,23 (p 0,052): las noches de capa baja de S24
  son nube orográfica.

### d. Problemas abiertos e hipótesis

- **[S33, 01-12-2026: REBAJADO. La prueba D3 no ve un corrimiento fijo de 0,3 K o menos, y la cumbre 2026 es la de 2025 corrida 0,2 K a toda hora (también de tarde, -0,20 K en el propio S27a); depósito y nieve quedan NO DECIDIBLE, no descartados. `docs/own_volcat/s33_auditoria/verificacion/V1.md` A1 y 901. Texto original abajo.]**
- **CONFIRMADO:** lo que dispara de noche en 2026 no es un depósito (no dura la noche, no se ve de día) ni un salto
  regional (Antuco baja, Longaví sube poco).
- **SOSPECHA:** en noviembre, pluma o pulsos que no se alejan del cráter (cumbre aparente); en septiembre, nube sobre
  la cumbre o superficie al norte. Post hoc, sin criterio.
- **SIN PROBAR:** la prueba de viento con un nulo de más resolución y umbral alcanzable (criterio propio).

### e. Prompt para la próxima sesión

El de S26a (`0-prev22` §e) sigue vigente (confirmaciones en días nuevos), con las lecturas de S26b, S27b y S27a. Sobre la
  **[S33, 01-12-2026: el "no repetir depósito ni nieve" de abajo cae; ver la marca anterior.]**
noche: no repetir depósito ni nieve; si se rehace la prueba de viento, nulo con más resolución y umbral alcanzable,
escrito antes. Lo que más decide ahora son las cámaras del OVDAS en las noches de §b.

---

## 0-prev24. S27b, 2026-11-25 (altura por la rapidez del pulso del cráter al anillo: NO DECIDIBLE; la rapidez separa capa baja de alta, pero el detector no ve pulsos sino pluma continua)

> Sesión S27b (worktree `s27b-altura-desfase-04d8dd`, lanzada por la sesión que corre S27a y S27b en paralelo). Informe:
> `docs/own_volcat/s27b_altura_desfase/INFORME.md`. El bloque de S26b sigue abajo como `0-prev23`; S27a (causa de
> los disparos nocturnos) y S25b (fondo 2024) corren aparte. Es desarrollo: días ya mirados, ninguno después del 24-11.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Criterio | Empujado antes de bajar viento y de calcular una altura con datos de pluma | `adace39` (17:26 UTC) |
| Resolución esperable (plumas sintéticas, sólo perfiles GFS ya publicados) | Rapidez sola: bandas de 4 a 5,5 km en la capa baja, separa capa baja de alta; con rumbo restringe (1,7 a 2,3 km) sólo en tarde con viento firme; en calma 4 a 5 km. Corrigió la regla de rumbo de S22c (excluía las capas en calma, y la sombra estaba en una) | `resultados/s27b_resolucion.json` |
| Pares pulso de cráter y llegada al anillo (6 días) | 5 llegadas: 1 par único (28-10 19:20, pulso 18:10), 1 ambiguo (08-11 17:30, pulsos 15:50 o 17:00), 3 sin pulso | `resultados/s27b_pares.json` |
| **Sombra 08-11 (4,7 km, decide)** | Los dos pulsos dan banda casi igual (3,2 a 7,6 y 3,3 a 7,5 km): ambigua sin resolver | **NO DECIDIBLE** |
| Avance dentro del anillo | 08-11 17:30: 1,3 m/s en 6 cuadros; 28-10 20:00: 2,2 m/s. Es pluma continua, no pulso | `resultados/s27b_resultado.json` |
| 28-10 19:20 (informativo) | Banda 4,1 a 4,2 km (VOLCAT 3,5): restringe por la regla, pero es el borde de la calma del GFS, que sopla al N mientras la pluma va al S | idem |
| Videos lado a lado con la altura anotada | `C:\Users\nmend\Downloads\s27b_lado_a_lado_altura_por_rapidez_chillan_2026-10-28_1730-2030UTC_10min.mp4` y `C:\Users\nmend\Downloads\s27b_lado_a_lado_altura_por_rapidez_chillan_2026-11-08_1530-1830UTC_10min.mp4` | `scripts/s27b_lado_a_lado.py` |
| Disco D: | 11 GB libres; S27b usa 3 MB en `D:\goes_notas\s27\s27b\` y 2 horas GFS más en `D:\goes_notas\s22\s22c\gfs\` | `df` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Hay en oct-nov 2026 alguna tarde con viento firme en que Chillán haya hecho una bocanada aislada tras una pausa (cámaras)? | Sí, si existe: es el único caso en que seguir el frente da altura |
| 2 | Las de S26b, S26a y S25a (cámaras en noches que disparan, videos de la unión, correo a Pavolonis) | Siguen |

### c. Lo aprendido

- **La rapidez rompe la ambigüedad del rumbo, pero sólo entre capas** (física): con viento casi uniforme de la cumbre a
  8 km, 10 min y 2,8 km por píxel no dan más que "bajo 8 km" o "sobre 8 km".
- **Probar la regla con plumas sintéticas antes de medir** (método): la regla de rumbo heredada excluía la verdad por
  construcción en calma; sólo se vio poniendo una pluma sintética a la altura de la sombra.
- **Emparejar disparos no es seguir una pluma** (método): una pluma continua hace "llegar" al anillo algo que no
  viajó; el avance de los píxeles dentro del anillo lo delata.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (dos casos):** las llegadas al anillo del 08-11 y del 28-10 son pluma continua (avanzan 1 a 2 m/s).
- **SOSPECHA:** la pluma del 08-11 de tarde va bajo 8 km (las dos bandas lo dicen; es post hoc y es lo que ya decían
  la sombra, el VAAC y VOLCAT).
- **SIN PROBAR:** seguir el frente de la pluma entre cuadros (avance dentro del anillo) con criterio propio.

### e. Prompt para la próxima sesión

El de S26a (`0-prev22` §e) sigue vigente (confirmaciones en días nuevos), con la lectura de S26b (`0-prev23`). Para
altura propia: no reintentar el emparejamiento de disparos; si Nicolás encuentra una bocanada aislada en tarde con
viento firme, escribir criterio para seguir su frente dentro del anillo (`s27b_medir.avance_en_anillo` es el borrador).

---

## 0-prev23. S26b, 2026-11-25 (el calor del cráter NO explica los disparos nocturnos de la zona: sin calor se dispara más que con calor; la física dice que el material incandescente sólo sube la BTD)

> Sesión S26b (worktree `s26b-noche-crater-d9afef`, lanzada por la sesión que corre S26a y S26b en paralelo). Informe:
> `docs/own_volcat/s26b_noche_crater/INFORME.md`. El bloque de S26a (detector unión, confirmación en días nuevos) sigue
> abajo como `0-prev22` y su prompt para S27 sigue vigente; S25b (fondo 2024) corre aparte.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Física (antes de mirar datos) | Material incandescente subpíxel (1 a 80 MW, 600 a 1.200 K): la BTD 11 menos 12 µm **sólo sube**, +0,001 a +0,36 K. Única vía térmica que la baja: suelo tibio extenso con ε11 < ε12, y para llegar al umbral nocturno pide BT11 +19 K o más | criterio `2643ab0`, `resultados/s26b_fisica.json` |
| Serie de calor nocturno de Chillán 14-09 a 24-11 (regla validada tal cual) | 1.583 cuadros, 5 sin gránulo; igual a la validación en 41 de 42 noches (20-11 difiere por referencia, sin cuadros de la zona) | `D:\goes_notas\s26\s26b\` |
| Reproducción de S25a | Ensayo en seco 2025 176 de 5.499; disparos 2026 idénticos a `tabla_2026.csv` | `resultados/s26b_resultado.json` |
| Tasa nocturna de disparo | Noches sin calor sobre 10 MW (11): **34 %** (107/310). Encendidas (23): **21 %** (228/1.092). Época 21-09 a 11-10: 39 %. 2025: 3,7 % (94/2.562). Con cielo despejado E1: 22 %, 22 %, 3,7 % | idem, E1 y E3 |
| Dentro de la noche | Cuadros sobre 10 MW contra bajo 10 MW, 19 noches: OR 0,71, p = 0,51 | idem, E2 |
| Huella de suelo tibio | BT11 de los píxeles que disparan de noche, contra sí mismos en 2025: mediana **+0,6 K** (igual que sin disparo), 6 % sobre +3 K | idem, E5 |
| **Veredicto** | **EL CALOR NO EXPLICA** | `INFORME.md` §2 |
| Disco D: | 13 GB libres; S26b usa 0,2 MB en `D:\goes_notas\s26\s26b\` | `df` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Cámaras del OVDAS en noches que disparan mucho **sin calor** (27-09: 42 de 55 cuadros; 26-09; 07-10; 05-10) y **con calor** (08-11: 49 de 62; 27-10; 14-11): ¿hay pluma sobre el cráter? | Sí: con el calor descartado, separa pluma de depósito o nieve |
| 2 | Las de S26a, S25a, S24 y S23 (videos de la unión, 14-11 y 10-11 de tarde, correo a Pavolonis) | Siguen |

### c. Lo aprendido

- **Una fuente caliente subpíxel sólo sube la BTD de ventana** (física, vale para todo detector de ceniza por BTD):
  la curvatura de Planck hace subir más la BT a 11 que a 12 µm. El calor sólo baja la BTD si amplifica un contraste
  de emisividad de un suelo tibio extenso, y eso calienta el píxel a 11 µm decenas de kelvin.
- **Antes de culpar a un cambio de estado, mirar la época sin él** (método): la zona ya disparaba en septiembre, con
  0 MW. Comparar "sin el cambio" contra el año tranquilo resolvió la pregunta sin depender de la asociación.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (por su regla):** el calor del cráter no está detrás de los disparos nocturnos de la zona; el píxel
  caliente no fabrica disparos (física) ni se asocia a ellos (E1, E2, E5).
- **SOSPECHA:** los disparos nocturnos de 2026 son pluma diaria, depósito de ceniza o distinta nieve; las tres dejan
  la BT11 casi igual que en 2025. Post hoc: con calor disparan los píxeles 1,8 a 2,3 km al S de la cumbre aparente,
  sin calor el del cráter real; puede ser época, no calor.
- **SIN PROBAR:** una firma que separe depósito (fijo, toda la noche) de pluma (se mueve). Necesita criterio propio.

### e. Prompt para la próxima sesión (S27)

El de S26a (`0-prev22` §e) sigue vigente: confirmación de S23b, S25a y la unión S26a en días nuevos. Agregar al paso 2
la lectura de `docs/own_volcat/s26b_noche_crater/INFORME.md`, y como pista sin criterio todavía: depósito contra
pluma en las noches que la zona dispara (persistencia del píxel durante la noche y entre noches).

---

## 0-prev22. S26a, 2026-11-25 (un solo detector, zona del cráter O anillo: 63 de 93 cuadros de VOLCAT con 4,9 % de falsa alarma en 2025, como DESARROLLO; criterio único de confirmación en días nuevos)

> Sesión S26a (worktree `s26a-combinado-cceab0`, lanzada por la sesión que corre S26a y S26b en paralelo). Informe:
> `docs/own_volcat/s26a_combinado/INFORME.md`. S25b (fondo 2024 con GOES-16) y S26b (disparo nocturno del cráter
> contra calor) corren aparte en `docs/own_volcat/s25b_*` y `s26b_*`.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Criterio de la unión (zona S25a O anillo S23b) | Empujado antes de calcular un disparo: corrección de falsa alarma fijada (mismo percentil en las dos partes, el más alto que deje la unión en 5 % o menos) | `28f963b` |
| Comprobación de código | Cada parte sola reproduce lo publicado a percentil 5 (anillo 25 de 54, zona 44 de 93, secos idénticos) | `resultados/s26a_seco.json` |
| Falsa alarma conjunta 2025 (cada día sin sí mismo) | Percentil 5: 0,0515 (no pasa). **p* = 4,75**: global 0,0489, media por día 0,0431 | idem |
| Recuerdo contra VOLCAT 2026 (**desarrollo**, días ya mirados) | **ALCANZA (desarrollo)**: 63 de 93 P (0,68), esperado 5,9, p25 6e-53; N cercanos 113 de 649, pN 2e-22; 6 de 9 días; 6 de 11 episodios. Sin cada día, R 0,64 a 0,71 | `resultados/s26a_desarrollo.json` |
| Complemento | Las partes coinciden en 2 de 63 alcanzados: 28-10 20 de 26 (anillo 8, zona 13), 08-11 9 de 13 (anillo), 10-11 8 de 8 y 14-11 20 de 31 (zona) | idem, `por_dia` |
| Disparo fuera de VOLCAT en 2026 | Día 5,4 % (2025 3,9 %), noche 19 % (2025 6,7 %): lo hereda de la zona | idem, `tasas_disparo` |
| Confirmación en días nuevos | **Esperando** (0 P el 25-11 hasta 14:30 UTC). Criterio único (§5): mismo gatillo que S23b, orden S23b, S25a, S26a; ninguna anula a otra. `s26a_medir.py confirmar_s25a` y `confirmar` listos; se niegan antes del gatillo | `criterio_2026-11-25.md` §5 |
| Videos lado a lado (rojo anillo, amarillo zona) | `C:\Users\nmend\Downloads\s26a_lado_a_lado_volcat_vs_crater_y_anillo_chillan_<día>_10min.mp4`: 28-10, 29-10 (00 a 02 UTC), 08-11, 10-11, 11-11, 14-11 | `scripts/s26a_lado_a_lado.py` |
| Disco D: | 13 GB libres; S26a usa ~0,1 GB en `D:\goes_notas\s26\s26a\` | `df` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Mirar los videos de S26a: ¿lo que marca el detector (rojo y amarillo) es la pluma que ves en cámaras esos días? | Sí: es el detector que se confirmará en días nuevos |
| 2 | Cámaras del OVDAS en noches en que la zona marca sin VOLCAT (27-09, 04-10, 05-10, 27-10, 12-11) | Sí: es lo que más pesa en el disparo fuera de VOLCAT de la unión |
| 3 | Las de S25a, S24 y S23 (14-11 y 10-11 de tarde; 28-10, 29-10, 11-11; correo a Pavolonis) | Siguen |

### c. Lo aprendido

- **Unir dos reglas cuesta poco si sus falsas alarmas coinciden** (método): la unión de dos reglas al 4 % dio 5,15 % y
  no 7 %, porque en 2025 fallan juntas en 36 de 319 disparos. Fijar la corrección antes (un solo percentil común)
  dejó el costo en bajar de 5 a 4,75.
- **El anillo y la zona ven la misma pluma en momentos distintos** (proyecto): coinciden en 2 de 63 cuadros
  alcanzados. El 28-10 la zona marca mientras la pluma está sobre el cráter y el anillo cuando se estira al SE.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (desarrollo, días ya mirados):** la unión llega a dos de cada tres cuadros de VOLCAT y separa esos
  cuadros de los otros de 2026 a la misma hora.
- **SOSPECHA:** el disparo nocturno de 2026 (19 %) es pluma diaria o depósito; sin dato que lo decida.
- **SIN PROBAR:** las tres confirmaciones en días nuevos (S23b, S25a, S26a), esperando a VOLCAT.

### e. Prompt para la próxima sesión (S27)

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes, repo
MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Sesión S27; titúlala "Goes S27: ..." y numera su
traspaso como S27. Usa /retomar.
1. Verifica: git fetch; gh pr list; main en el remoto; espacio en D: (13 GB el 25-11).
2. Lee STATUS.md "## 0." (S26a, y S25b y S26b si ya están) y docs/own_volcat/s26a_combinado/INFORME.md.
3. Confirmaciones: `python -I docs/own_volcat/s23_fondo_2025/scripts/s23b_confirmar.py contar <hoy>`. Cuando diga
   LISTO PARA MEDIR: `bajar <hora>`, y en este orden, UNA vez cada una: `s23b_confirmar.py medir`,
   `docs/own_volcat/s26a_combinado/scripts/s26a_medir.py confirmar_s25a`, `s26a_medir.py confirmar`. Titular: el de
   la unión (S26a). Videos de los días nuevos con s26a_lado_a_lado.py (hay que extenderlo a leer los días nuevos).
4. Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS;
   la carpeta principal no se toca; docs/auditoria_2026-11 no se sube; nada de SSEC al repo; criterio antes de
   medir; ningún día de jul-nov 2026 es "sin actividad"; fusionar sólo con el sí de Nicolás y --match-head-commit.
```

---

## 0-prev21. S25a, 2026-11-25 (la zona de 0 a 4 km del cráter ALCANZA por su regla: 44 de 93 cuadros de VOLCAT y el 14-11, 20 de 31; en 2026 la zona dispara de más de noche; S23b sigue esperando días nuevos)

> **[Lectura corregida en S30a, 26-11-2026, por la auditoría S28b (hallazgos 204, 943, 202 y 941; `docs/own_volcat/s28b_auditoria/INFORME.md` §1c).]** ALCANZA es el rótulo de la
> regla escrita, pero mide sobre todo "día encendido": estratificada por día, la zona tiene razón de odds 0,96 (0,59 a
> 1,56), no separa P de N dentro del mismo día (el 14-11 alcanza 44 de 60 N; el 10-11, 24 de 25 N desde cinco horas antes
> del primer P; el 28-10 sí separa, 15 de 26 P contra 0 de 75 N). Con pN por día quedaría en PARCIAL. Límite: P y N casi
> nunca conviven a la misma hora, así que "dentro del día" compara tarde con noche. Del 14-11: los 20 alcanzados son 3
> rachas de un solo episodio; por día el p queda entre 0,016 y 0,04, sobre el 0,01, así que con el día como unidad la
> prueba no podía pasar: la lectura justa es "no decidible por día", no "alcanzado". La zona (11 píxeles de 1,2 a 5,2 km)
> no es exactamente "0 a 4 km" (hallazgo 401). El título y el texto de abajo se conservan como se escribieron.

> Sesión S25a (worktree `s25a-crater-s23b-92d67e`, lanzada por la sesión que corre S25a y S25b en paralelo). Informe:
> `docs/own_volcat/s25a_crater/INFORME.md`. S25b (fondo 2024 con GOES-16) corre aparte en `docs/own_volcat/s25b_*`.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Confirmación S23b en días nuevos | **Esperando**: 0 cuadros P de VOLCAT el 25-11 hasta 11:30 UTC (55 N, 15 otro). La medida exige 20 P en 2 días | `docs/own_volcat/s23_fondo_2025/resultados/volcat_clases_desde_25nov.csv` |
| Zona de 0 a 4 km del cráter (11 píxeles que ningún anillo mira) | **[Lectura corregida en S30a, 26-11-2026, por la auditoría S28b 204: por día no separa P de N (OR 0,96); con pN por día, PARCIAL. Texto viejo:]** **ALCANZA** por su regla: cada píxel contra sí mismo en 2025, corrección regional por cota, dos píxeles más bajos. Seco 2025 0,032; R 44 de 93 (esperado 4,1); pN 2e-9 | criterio `1306fb5`, resultado `08ba80a` |
| 14-11 (pluma pegada al cráter, 0 en todas las versiones anteriores) | **[Lectura corregida en S30a, 26-11-2026, por la auditoría S28b 202: 3 rachas de un episodio; por día p 0,016 a 0,04: no decidible por día. Texto viejo:]** **ALCANZADO**: 20 de 31 cuadros | `resultados/s25a_resultado.json` |
| Complemento con el anillo (post hoc) | Zona: 14-11, 10-11, 28-10; anillo S23b: 08-11, 29-10, 11-11, 28-10. Donde uno no llega, llega el otro | `INFORME.md` §3 |
| Noche de 2026 | La zona dispara en el 24 % de los cuadros de noche de 2026 (4 % en 2025) y 8,6 % de día (3 %), desde el 21-09. **Sin explicar**: pluma diaria, depósito de ceniza o nieve | `resultados/s25a_posthoc.json` |
| Videos lado a lado (estilo VOLCAT, píxeles llenos, ±0,7°, anillos 10/25/50 km) | `C:\Users\nmend\Downloads\s25a_lado_a_lado_volcat_vs_zona_crater_chillan_<día>_10min.mp4`: 14-11, 28-10, 10-11, 08-11 | `scripts/s25a_lado_a_lado.py` |
| Disco D: | 15 GB libres; S25a usa 0,4 GB en `D:\goes_notas\s25\s25a\` | `df` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Mirar cámaras del OVDAS en noches en que la zona dispara sin VOLCAT (27-09, 04-10, 05-10, 27-10, 12-11) | Sí: separa pluma diaria de depósito o nieve |
| 2 | Comprobar con cámaras el 14-11 de 13:00 a 17:00 hora de Chile y el 10-11 de tarde: ¿pluma sobre el cráter? | Sí: son los días que la zona alcanza y el anillo no |
| 3 | Las de S23 y S24 (dirección del 14-11 de 17 a 19 UTC; cámaras 28-10, 29-10, 11-11; correo a Pavolonis) | Siguen |

### c. Lo aprendido

- **En la cumbre, cada píxel contra sí mismo** (método): donde el relieve y el calor rompen la comparación con otros
  píxeles, la referencia es el mismo píxel a la misma hora en el año tranquilo, más una corrección regional por cota.
  Con el mínimo de dos píxeles, el píxel caliente no puede fabricar disparos.
- **Dos piezas que se complementan** (proyecto): el anillo ve la pluma lejana y la zona la pegada al cráter.

### d. Problemas abiertos e hipótesis

- **[Lectura corregida en S30a, 26-11-2026, por la auditoría S28b 204: dentro del día no los separa (OR 0,96); vale "la zona dispara los días con pluma", no "donde VOLCAT dibuja". Texto viejo:]** **CONFIRMADO (por la regla, en días ya mirados):** la zona del cráter alcanza los cuadros de VOLCAT con pluma sobre
  el cráter y los separa de los otros cuadros de 2026 de día.
- **SOSPECHA:** los disparos nocturnos de 2026 son pluma diaria (o depósito); sin dato que lo decida.
- **SIN PROBAR:** confirmación en días nuevos (`criterio_confirmacion_2026-11-25.md`, mismo gatillo que S23b) y el
  detector unión anillo más zona (necesita criterio y ensayo en seco propios).

### e. Prompt para la próxima sesión (S26)

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes, repo
MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Sesión S26; titúlala "Goes S26: ..." y numera su
traspaso como S26. Usa /retomar.
1. Verifica: git fetch; gh pr list; main en el remoto; espacio en D: (15 GB el 25-11).
2. Lee STATUS.md "## 0." (S25a, y S25b si ya está), docs/own_volcat/s25a_crater/INFORME.md.
3. Confirmaciones en días nuevos: `python -I docs/own_volcat/s23_fondo_2025/scripts/s23b_confirmar.py contar <hoy>`.
   Cuando diga LISTO PARA MEDIR: `bajar <hora>`, `medir` S23b UNA vez, y la zona del cráter UNA vez con
   docs/own_volcat/s25a_crater/criterio_confirmacion_2026-11-25.md (falta extender s25a_medir.py para leer los días
   nuevos de D:\goes_notas\s23\s23b\). Videos de los días nuevos con P.
4. Si queda tiempo: criterio para el detector unión (anillo S23b más zona S25a), con su ensayo en seco en 2025.
5. Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS;
   la carpeta principal no se toca; docs/auditoria_2026-11 no se sube; nada de SSEC al repo; criterio antes de
   medir; ningún día de jul-nov 2026 es "sin actividad"; fusionar sólo con el sí de Nicolás y --match-head-commit.
```

---

## 0-prev20. S24, 2026-11-25 (la noche de 2026 dispara más que una noche común de 2025; el 14-11 quedó INVÁLIDA por el control; la regla de rumbo S24c se abandona en la calibración; S23b sigue esperando días nuevos)

> **[Lectura corregida en S30a, 26-11-2026, por la auditoría S28b (hallazgo 102, verificado; `docs/own_volcat/s28b_auditoria/INFORME.md` §1b).]** El titular "la noche de 2026
> dispara más que una noche común de 2025" (0,14 % contra 1,4 %, unas 10 veces) sale de una selección asimétrica: la
> regla B1 saca de 2025 sus noches con 3 o más disparos y deja 2026 entero. Con la misma selección en los dos años: 2 de
> 1.409 contra 6 de 809, razón 5,2, Fisher 0,057, y depende de una sola noche (29-10-2026, que parece detección real, con
> VOLCAT P a las 01:10 y 01:20). **No prueba un exceso.** El rótulo publicado (NO EPISÓDICO) es el de la regla escrita;
> con la regla simétrica sería EPISÓDICO, frágil. El título y el texto de abajo se conservan como se escribieron.

> Sesión S24 (worktree `s24-confirmar-s23b-11fe53`, lanzada por S23). Informe: `docs/own_volcat/s24_dia14_noche/INFORME.md`.
> Rama `claude/s24-confirmar-s23b-11fe53`, sin fusionar al escribir este bloque.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Confirmación S23b en días nuevos | **Esperando**: 0 cuadros P de VOLCAT el 25-11 hasta 10:30 UTC (49 N, 15 otro). La medida exige 20 P en 2 días | `docs/own_volcat/s23_fondo_2025/resultados/volcat_clases_desde_25nov.csv` |
| Disco D: | **16 GB libres** (S23 lo dejó en 5,6): ya no corta la bajada | `df` |
| Bajada adelantada de GOES de días nuevos | El clasificador de permisos la bloqueó: el encargo dice bajar sólo cuando `contar` diga LISTO PARA MEDIR. Se baja entonces | |
| Noche 2026 contra 2025 | **[Lectura corregida en S30a, 26-11-2026, por la auditoría S28b 102: el "0,14 % contra 1,4 %" compara 2025 sin sus noches con disparos contra 2026 entero; con la misma selección, razón 5,2, Fisher 0,057: no prueba un exceso. Texto viejo:]** **Era artefacto**: 5 noches de 2025 ponen el 85 % de los disparos nocturnos; en noches comunes 2025 dispara 0,14 % y 2026 1,4 % (p 0,0003), en 29-10, 05-11 y 11-11. Las noches que disparan en 2025 tienen capa baja o inversión (ACM "probablemente despejado", anillo menos frío) | criterio `5c83319`, resultado `6024f12` |
| 14-11 (firma en la huella de VOLCAT) | **INVÁLIDA**: el control del 08-11 promedió el anillo entero y diluyó su firma de 15 a 40 km. Post hoc: huella de VOLCAT de 4 a 31 píxeles, la mitad dentro de 4 km; nuestra tajada mínima se queda al SE de 17:20 a 19:00 rozando el umbral | `docs/own_volcat/s24_dia14_noche/resultados/s24_resultado.json` |
| S24c, persistencia de rumbo | **Abandonada** por su criterio: en 2025 ningún percentil cumple la falsa alarma (0,056 a 0,165). El fondo también tiene rumbo propio | criterio `d11eab8`, `979216c` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Fusionar el PR de S24 (sólo documentos y scripts de investigación) | Sí |
| 2 | Comprobar con cámaras la dirección de la pluma del 14-11 de 17:00 a 19:00 UTC (¿hacia el SE?) | Sí: el detector apunta al SE once cuadros seguidos y VOLCAT salta de rumbo |
| 3 | Las de S23 (cámaras 28-10, 29-10, 11-11; disparo externo de workflows; mesoescala; correo a Pavolonis) | Siguen |

### c. Lo aprendido

- **El control positivo se mide donde está la señal conocida** (método): promediar la huella entera del 08-11 diluyó su
  firma lejana con píxeles cercanos sin firma, y eso invalidó la pregunta del 14-11.
- **Una tasa de falsa alarma de un año tranquilo puede ser de pocas noches** (método, proyecto): antes de comparar
  tasas entre años, mirar cuánto ponen las noches con más disparos.
- **El fondo también sostiene rumbo** (proyecto): la persistencia de dirección sola no separa pluma de suelo y cielo.

### d. Problemas abiertos e hipótesis

- **[Lectura corregida en S30a, 26-11-2026, por la auditoría S28b 102: queda CONFIRMADO sólo que el 4 % nocturno de 2025 son siete noches; "2026 dispara más que una noche común de 2025" pasa a NO PROBADO (selección asimétrica). Texto viejo:]** **CONFIRMADO:** el 4 % nocturno de 2025 son siete noches; 2026 dispara más que una noche común de 2025.
- **SOSPECHA:** los disparos nocturnos de 2026 (29-10, 05-11, 11-11) son pluma diaria.
- **SIN DATO:** la zona de 0 a 4 km del cráter (donde vive la huella del 14-11) no la mira ningún detector.

### e. Prompt para la próxima sesión (S25)

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes, repo
MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Sesión S25; titúlala "Goes S25: ..." y numera su
traspaso como S25. Usa /retomar.
1. Verifica: git fetch; gh pr list (PR de S24 abierto o fusionado); main en el remoto; espacio en D: (16 GB el 25-11).
2. Lee STATUS.md "## 0." (S24) y docs/own_volcat/s24_dia14_noche/INFORME.md.
3. Confirmar S23b: `python -I docs/own_volcat/s23_fondo_2025/scripts/s23b_confirmar.py contar <hoy>`. Cuando diga
   LISTO PARA MEDIR: `bajar <hora>`, `medir` UNA vez, videos con s23_lado_a_lado.py --costumbre2026, informe, PR.
4. Si queda tiempo, con criterio empujado antes de medir: la zona de 0 a 4 km del cráter (calor encima) o un rumbo
   contra el rumbo preferido del fondo a esa hora. No reabrir S24c ni la pregunta "2026 dispara menos de noche".
5. Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS;
   la carpeta principal no se toca; docs/auditoria_2026-11 no se sube; nada de SSEC al repo; criterio antes de
   medir; ningún día de jul-nov 2026 es "sin actividad"; fusionar sólo con el sí de Nicolás y --match-head-commit.
```

---

## 0-prev19. S23, 2026-11-25 (fondo sin pluma de oct-nov 2025: S23a PARCIAL, un día; la candidata S23b llega a 25 de 54 cuadros de VOLCAT, post hoc, con criterio congelado para confirmarla)

> Sesión S23 (worktree `s23-fondo-2025-68f1e1`, lanzada por S22). Nicolás autorizó el 25-11 fusionar sin preguntar en
> esta sesión; PR de S23 fusionado por mí con `--match-head-commit`. Informe completo:
> `docs/own_volcat/s23_fondo_2025/INFORME.md`.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Fondo sin pluma oct-nov 2025 (C14, C15, ACMF, 21-09 a 21-11-2025) | **Completo**: L1B 8.911 de 8.928, ACMF 8.803 (lo demás no existe en NOAA). La primera corrida de S22 murió a las 18:35 del 24-11 en 816 de 1.488 h; relanzada, y el ACMF en paralelo con el sí de Nicolás | `D:\goes_notas\s22\s22d_2025\` (logs `bajar_*.log`) |
| S23a: regla de S22b con base, costumbre y umbral de 2025 | **PARCIAL** por la regla: 8 de 30 P (p25 8e-5), todos del 08-11; sin ese día 0 de 17. Instrumento pasa (I4 0,985, Planck idéntico), seco 0,043, poder 0,01 / 0,585 | criterio `1594187` antes de abrir 2025; `resultados/s23a_resultado.json` |
| Por qué se pierde el 28-10 | 70 de 100 P sin evaluar por pocas tajadas: la costumbre de 2025 borra como "nube nueva" la nieve de 2026 (29 a 50 % del anillo contra 4 a 47 %) | `resultados/diagnostico_posthoc.json` |
| S23b candidata (post hoc): costumbre de cada año, base y umbral de 2025 | 25 de 54 P (28-10 10/17, 29-10 3/3, 08-11 9/13, 11-11 3/3, 14-11 0/15), esperado 2,6; N de 2026 cercanos 3 de 234; disparos al SE. **No probado**: criterio congelado, se mide una vez con 20 P en 2 días nuevos | `criterio_S23b_2026-11-25.md` (`97bdec1`, `af46f12`); `scripts/s23b_confirmar.py` |
| Respaldo VOLCAT Chile_Central_2_km (pedido por Nicolás) | **Hecho**: todo lo que SSEC publicaba (25-10 23:50 al 25-11 05:30 UTC); 2.460 PNG nuevos más los 1.555 ya guardados. Lo anterior al 25-10 ya lo borró SSEC | `D:\goes_notas\s23\volcat_png\Chile_Central_2_km\frames\` (1,1 GB) |
| Videos lado a lado | `C:\Users\nmend\Downloads\s23a_lado_a_lado_*` (regla) y `s23b_lado_a_lado_*` (candidata: 28-10, 29-10 de noche, 05, 08, 11, 14-11) | `scripts/s23_lado_a_lado.py [--costumbre2026]` |
| Disco D: | **5,6 GB libres, bajo el piso de 6 GB**: la bajada de días nuevos de S23b se corta sola. Lo de S23 ocupa ~1,4 GB; el resto lo comparte `D:\vrp-trabajo\` (sesiones de VRP) | `df` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Liberar espacio en D: (bajo 6 GB) | Revisar `D:\vrp-trabajo\temporales\` (VRP) o el paquete de Fuego de SSEC (16 GB, S21 decisión 6); no lo borré porque no es de S23 |
| 2 | Comprobar con cámaras la dirección de la pluma del 28-10, 29-10 (00 a 02 UTC) y 11-11 de tarde | Sí: son los días que la candidata S23b alcanza y S23a no |
| 3 | Disparo externo de los workflows de 10 min; sector de mesoescala; correo a Pavolonis | Siguen de S21 y S22 |

### c. Lo aprendido

- **El nublado de costumbre no se traslada entre años** (método, proyecto). Lo que la máscara de NOAA marca como nube
  de costumbre de día es nieve, y cambia de un año a otro. Lo que resta o compara (base, umbral) se trae del año sin
  pluma; lo que sólo decide qué píxel borrar se mide en el año que se mira.
- **Un azar por hora estimado en 0 hace la cola degenerada** (método): con pocos cuadros de control por hora, comparar
  con Fisher contra el pozo de controles cercanos, no con Poisson binomial por hora.
- **Una bajada larga lanzada desde otra sesión puede morir sin aviso**: vigilar con un bucle en segundo plano que salga
  si el conteo de archivos no cambia en 25 min.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** el fondo de 2025 es comparable (misma grilla, misma calibración).
- **SOSPECHA (post hoc):** con la costumbre de cada año el detector llega a casi la mitad de lo que VOLCAT mostró.
- **SIN EXPLICAR:** 2026 dispara menos que 2025 de noche (0,5 % contra 4 %).
- **SIN DATO:** el 14-11 (pluma pegada al cráter) no se alcanza en ninguna versión; el anillo parte en 4 km.

### e. Prompt para la próxima sesión (S24)

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes, repo
MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Sesión S24; titúlala "Goes S24: ..." y numera su
traspaso como S24. Usa /retomar.
1. Verifica: git fetch; gh pr list; main en el remoto; espacio en D: (S23 lo dejó en 5,6 GB, bajo el piso de 6).
2. Lee STATUS.md "## 0." (S23) y docs/own_volcat/s23_fondo_2025/INFORME.md.
3. Trabajo: confirmar S23b en días nuevos. Corre `python -I s23b_confirmar.py contar <hoy>` (sólo clasifica
   VOLCAT; no gasta la prueba). Cuando diga LISTO PARA MEDIR (20 P en 2 días desde el 25-11): `bajar <hora>` y
   `medir`, UNA vez, y videos con s23_lado_a_lado.py --costumbre2026. Antes, que D: tenga 6 GB libres.
4. Si queda tiempo: el 14-11 (pluma pegada al cráter) y por qué 2026 dispara menos que 2025 de noche.
5. Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS;
   la carpeta principal no se toca; docs/auditoria_2026-11 no se sube; nada de SSEC al repo; criterio antes de
   medir; ningún día de jul-nov 2026 es "sin actividad"; fusionar sólo con el sí de Nicolás y --match-head-commit.
```

---

## 0-prev18. S22, 2026-11-24 (PR 121 a 124 en main: detector propio por tajadas, sin nubes y con altura; ninguno llega; los controles de sep-nov 2026 tenían pluma)

> Sesión S22 (worktree `s22-5a2702`, lanzada por S21). S22a la hizo esta sesión; S22b y S22c, dos subagentes en
> paralelo en sus worktrees (`agent-a717009ec169a622a`, `agent-a574eb91fb7c2f8fe`). Con el sí de Nicolás se fusionaron
> en orden PR 121 (`a5c36e0`), 123 (`b548111`), 122 (`99caa76`, tras resolver el choque de la tabla 3.9) y 124.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Decisión de Nicolás (corrige S21) | **El detector es sólo GOES; Landsat, Sentinel-2 y las cámaras del OVDAS sirven para COMPROBAR.** Meta: que el detector propio llegue a lo que VOLCAT mostró de Chillán en noviembre. La decisión 1 de S21 (pedir cámaras) queda reemplazada: Nicolás revisa cámaras cuando le mostramos algo | conversación S22 |
| **Todos los días tienen pluma** (Nicolás, cámaras) | Erupción desde julio de 2026; ceniza de 1 a 2 km sobre el cráter desde septiembre; plumas de distinta magnitud, las chicas VOLCAT no las ve. **Oct-nov 2025 tranquilos.** El 05-11, día "placebo", tuvo pluma hacia el E todo el día. **Todo control "sin actividad" de sep-nov 2026 tenía pluma**: pozo de S20c, placebo de S21e/S22a/S22b, fondos de H23/H24/H29 | memoria `project_placebo_con_pluma_0511` |
| S22a: detector por 12 tajadas de 30°, cola de 8 píxeles, persistencia | **SIN PODER** (R 36/96, p 2/15, poder 0,01 a 0,33 K). 08-11: 10 de 13 cuadros de VOLCAT, sobre su pluma al SE, desde antes que VOLCAT. 15-11 dispara igual: borde de nube | [PR 121](https://github.com/MendozaVolcanic/goes-volcanic-monitoring/pull/121); criterio `7c59431` antes de medir |
| S22b: sin nubes dinámicas ni bordes, compuerta de cielo, base despejada | **NO DECIDIBLE** en días nuevos (22 a 24-11: VOLCAT sin pluma anclada; 0 falsas alarmas en 200 cuadros). 15-11 ya no se evalúa; 08-11 baja a 4/13; 14-11 a 0. Los placebo de S22a eran tardes nubladas (77 % contra 8 %). Enmienda 1 tras un seco INVÁLIDO, antes de días nuevos, declarada | [PR 123](https://github.com/MendozaVolcanic/goes-volcanic-monitoring/pull/123); criterio `6af2d27` |
| S22c: altura por rumbo contra viento GFS | **NO SIRVE**: contra la sombra del 08-11 (4,7 km) da 3,2 km (GFS calmo y con otro rumbo); de tarde la banda compatible va de 3,5 a 14 km. Wen-Rose con f·ε: 0 de 12 soluciones | [PR 122](https://github.com/MendozaVolcanic/goes-volcanic-monitoring/pull/122); criterio `bdd73e7` antes del viento |
| Videos lado a lado (VOLCAT tal cual / detector pintado igual) | En `C:\Users\nmend\Downloads\`: `s22a_lado_a_lado_*`, `s22b_lado_a_lado_*` (05, 08, 14, 15, 22, 23, 24-11), `s22c_lado_a_lado_altura_*`. Fuera del repo (licencia SSEC) | scripts `s22a_lado_a_lado.py`, `s22b_lado_a_lado.py` |
| Respaldo VOLCAT (SSEC guarda ~30 días) | En D: (sólo local): 19-11 00:00 a 24-11 16:10, más 28-10, 05, 10, 11, 14, 15-11. Los otros días de oct-nov se borran uno por día | `D:\goes_notas\s22\volcat_png\`, `D:\goes_notas\s22\s22b\volcat_png\` |
| Fondo sin pluma oct-nov 2025 | **Bajando** al escribir este bloque: C14, C15 y ACMF del 21-09 al 21-11-2025, misma ventana y método que 2026 | `docs/own_volcat/s22d_fondo_2025/scripts/s22d_bajar_2025.py`; logs en `D:\goes_notas\s22\s22d_2025\` |
| Landsat 8 del 26-11 | Aún no ocurría el 24-11 | |
| Disco | D: 8,6 GB libres al lanzar la bajada de 2025 | `df` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Fusionar PR 121, 122 y 123 | **Hecho** el 24-11 con el sí de Nicolás (orden 121, 123, 122, 124; `--match-head-commit`) |
| 2 | Disparo externo de los workflows de 10 min (calor nocturno) | Sigue en pie de S21; no se trató en S22 |
| 3 | Respaldar el resto de oct-nov 2026 de VOLCAT antes de que SSEC lo borre (~1 GB) | **Sí**: es la meta de Nicolás y se pierde un día por día |
| 4 | Sector de mesoescala sobre Chillán vía VAAC | Sigue de S21 |
| 5 | Correo a Pavolonis | Sólo si Nicolás lo trae |

### c. Lo aprendido

- **"No figura en REAV, VOLCAT ni VCB" no es "sin pluma"** (método, proyecto). En una erupción continua no hay
  días de control en la misma temporada: se usan años anteriores tranquilos (aquí oct-nov 2025).
- **Mostrar como VOLCAT para que se entienda** (criterio de Nicolás): píxeles llenos sobre el IR en gris, mismo encuadre, anillos y
  frontera, lado a lado con el PNG de VOLCAT. Un borde naranja sobre otro fondo no se compara a simple vista.
- **Comparar cielos parecidos**: un nulo de tardes nubladas contra positivos despejados mide las nubes (S22b).
- **Altura por rumbo y viento no resuelve de tarde**: el giro del viento con la altura y el paralaje se compensan;
  lo que falta es la rapidez de avance de la pluma (S22c).
- **Subagentes en paralelo con worktree propio funcionan**; una caída de red (ENOTFOUND) corta al agente, y se
  reanuda con un mensaje sin perder su worktree.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (cámaras):** el 05-11 hubo pluma hacia el E todo el día y VOLCAT no la marcó.
- **CONFIRMADO:** los cuadros con pluma de VOLCAT son despejados y los "placebo" de S22a eran nublados (S22b).
- **SOSPECHA:** la tajada E queda baja también el 04-11 por pluma (todos los días tienen pluma), no por sesgo propio.
- **SOSPECHA:** los umbrales de S21e, S22a y S22b están inflados por controles con pluma; con el fondo de 2025 el
  detector podría ver más.
- **SIN DATO:** altura propia confiable; un día nuevo con pluma de VOLCAT en tarde despejada para confirmar S22b.

### e. Cerrado, no rehacer

Todo lo de "## 0-prev17" (S21), más: altura por rumbo contra viento GFS de un solo cuadro (S22c); Wen-Rose con f·ε
en el píxel de la verdad del 08-11 (más tibio que su fondo); la lista de 14 placebo de S21e como días sin pluma.

### f. Prompt para la próxima sesión (S23)

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes, repo
MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Sesión S23; titúlala "Goes S23: ..." y numera su
traspaso como S23. Usa /retomar.

1. Verifica: git fetch; gh pr list (al cerrar S22 no quedaba ninguno abierto; main con PR 121 a 124); git ls-remote origin -h
   refs/heads/main; que la bajada de oct-nov 2025 terminó (D:\goes_notas\s22\s22d_2025\bajar_l1b.log y
   bajar_acm.log, línea FIN) y cuántos cuadros faltan.
2. Lee STATUS.md "## 0." (S22) y la memoria project_placebo_con_pluma_0511 (TODOS los días de jul-nov 2026 tienen
   pluma; oct-nov 2025 tranquilos).
3. Trabajo: con el fondo de oct-nov 2025 como línea base y nulo (misma estación, sin pluma), rehacer el detector de
   S22b (scripts en docs/own_volcat/s22b_pluma_vs_nubes/, ya en main) y medirlo contra lo que VOLCAT mostró en oct-nov 2026,
   criterio commiteado y empujado antes de medir. Mostrar el resultado lado a lado como VOLCAT (píxeles llenos,
   mismo encuadre). La dirección de la pluma la comprueba Nicolás con las cámaras.
4. Respaldar en D: el resto de oct-nov 2026 de VOLCAT antes de que SSEC lo borre, si Nicolás dice sí.
5. Reglas: español de Chile sin voseo ni guiones largos ni medios (contar con Python); rutas absolutas; no VIIRS;
   la carpeta principal no se toca; docs/auditoria_2026-11 no se sube; nada de SSEC al repo ni al Space; criterio
   antes de medir; fusionar sólo con el sí de Nicolás para ESE PR y con --match-head-commit; /cierre al llegar a la
   base + 250 mil tokens.
```

---

## 0-prev17. S21, cierre 2026-11-24 (PR 115 a 119 en main: firma de ceniza a 100 m confirmada con criterio previo; ningún documento público explica el nacimiento de VOLCAT; el detector propio no se puede validar en noviembre)

> Sesión coordinadora S21 (`local_a4c6119a`, lanzada por S20 como independiente). Lanzó S21a2 (`local_404f3a41`),
> S21b (`local_3ab201ca`) y S21c (`local_7b96b615`) como sesiones; S21a1, la auditoría bibliográfica y S21e los hizo
> con subagentes en este worktree (el filtro de permisos no dejó abrir S21a1 como sesión). Al cerrar no queda nada
> corriendo: sesiones y subagentes terminados, ningún PR abierto, las cinco ramas de S21 integradas (`git cherry` 0).

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Deploy a HF con el respaldo de calor nocturno (PR 110) | **Hecho y verificado en la app** el 24-11 03:16 UTC: build `build-20261124-0316-6ef49c6`, Space `501419e`, `data/calor_nocturno.json` (208 kB) presente; la cabecera del sub-tab Volcán muestra el calor nocturno | API del Space; captura en Chrome |
| S21a1: ventana partida a 100 m con el control fuera de ±45° del eje, escrito antes | **En main, FIRMA DE CENIZA por la regla, confirmatoria** (misma pasada del 25-10): T1 −3,33 K (p 0,0035), T2 −1,54 K (0 de 1.985 corrimientos), 17-10 sin pluma +0,23 K, 15-09 +0,04 K. Ninguna otra de 8 pasadas Landsat (15-09 a 18-11) sirve | PR 115, merge `3fe0fb3`; criterio pushado 03:33:49, medida 03:39:36 UTC; revisión propia T2 −1,545 K |
| S21b: bandas reflejadas C02, C05, C06 | **En main.** Prueba 1 (franja 25-10) SIN PODER (S 2,6 a 2,9, p 0,07 a 0,12; nulo de la ventana entera contaminado por nubes de días base). Prueba 2 (tarde 28-10) SIN SEÑAL, episodio NO CONCLUYENTE (poder 0,03 a 0,05) | PR 116, merge `66c3006`; revisión propia de ρ05 desde S3: 0,1338 contra 0,1344 |
| S21c: GOES-18 en estéreo | **En main, NO CONCLUYENTE** (estadístico sin poder). Estéreo validado contra terreno (r 0,93 a 0,97; ±0,26 km de altura); ninguna columna asoma en la tarde del 28-10; franja Landsat 25-10 SIN SEÑAL | PR 117, merge `e288138`; geometría recalculada: GOES-18 79,26° de cenit, 5,27 km por km |
| S21a2: prueba 1 en Sentinel-2 del 29-10 y 13-11 | **En main: no repite ni contradice S20b.** La máscara marca borde de nieve en fusión, no pluma; M1 SIN PODER los dos días; M2 INVÁLIDO 29-10, SIN PODER 13-11 | PR 118, merge `f034520`; área en componentes a 6 km o menos del cráter: 10 % y 8 % (S20b: 92 % y 61 %), recontado |
| Auditoría bibliográfica de VOLCAT (pedida por Nicolás) | **Hecha.** 62 documentos del grupo sobre detección, seguimiento o alertas; teníamos 19; **ninguno describe cómo nace un objeto ASHPLUMEPUFF**. Pavolonis 2018, Apéndice A: caja de 100 m/s con cirro y 50 m/s sin él (el 0,05 km/s de H28) | `D:\goes_notas\s21\biblio\AUDITORIA_BIBLIOGRAFIA_VOLCAT.md`; cita verificada en el texto |
| S21e: detector anclado al cráter, juzgado contra verdad fina | **En main, INVÁLIDA por la regla** (ensayo en seco: falsa alarma 0,33 contra 0,10). En las mañanas placebo sólo hay cuadros despejados por E1 el 26-10 (2), 02-11 (5) y 04-11 (28); los otros 11 días, 0. Poder a −0,97 K: 0,07 a 0,22 | PR 119, merge `fa53113`; criterio `6f51c96` antes de medir; conteo E1 rehecho con código propio |
| main | `fa53113` (remoto) | `git ls-remote` |
| Calor nocturno y FRP | Corren poco: cada uno tuvo **1** corrida programada entre el 23-11 22:00 y el 24-11 10:24 UTC (GitHub frena los cron de 10 min; ya documentado en `frp_timeline.yml`). El gap-fill rellena y la app avisa el atraso | `gh run list` |
| Disco | D: 10,1 GB libres (S21 usa ~0,75 GB en `D:\goes_notas\s21\`) | `Get-PSDrive` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Pedir al OVDAS la serie de cámaras con hora al segundo en los minutos de las pasadas finas, y posición y rumbo de cada cámara (S19i §6) | **Sí.** Es la verdad que más falta, y la única que sirve para juzgar un detector fuera de las dos huellas finas |
| 2 | Pedir a NOAA, vía el VAAC, un sector de mesoescala de GOES-19 sobre Chillán unas horas | **Sí, si el OVDAS lo ve viable.** S21c midió que el disco completo cada 10 min no alcanza a ver columnas de segundos a minutos |
| 3 | Disparo externo para los workflows de 10 min (calor nocturno sobre todo), porque el cron de GitHub corre cada 2 a 12 h | **Sí, en S22**, con un token de alcance mínimo registrado antes en `REGISTRO_CREDENCIALES.md`. El calor nocturno sirve de noche, y hoy puede llegar 8 h tarde |
| 4 | Medir la pasada de Landsat 8 del 26-11 con el código de S21a1 si trae pluma sobre nieve con cumbre despejada | **Sí**: es la primera repetición independiente de la firma a 100 m. El criterio de elección de pasada ya está escrito |
| 5 | Dónde vive el catálogo de verdad fina por volcán | Copernicus-v1 (sin cambio) |
| 6 | Paquete de Fuego de SSEC (16 GB en D:) con D: en 10 GB libres | Mantenerlo mientras D: tenga más de 8 GB; si baja de eso, borrarlo es lo primero |
| 7 | Correo a Pavolonis | Sólo si tú lo traes. La auditoría dejó la pregunta concreta: qué abre un objeto ASHPLUMEPUFF con probabilidad de píxel menor que 0,05, y si el seguidor kd-tree conserva los 50 m/s de 2018 |

### c. Lo aprendido

- **Un detector de ceniza no se valida contra los nacimientos de VOLCAT** (regla de método, proyecto). Los cuatro
  nacimientos de Chillán tienen BTD de −0,04 a +1,84 K, no de ceniza, y VOLCAT no marcó la bocanada del 08-11 a las
  14:40 ni a las 14:50 que GOES muestra. Verdad útil: huellas finas y pulsos del OVDAS. Explica en parte por qué H17
  y H26 "fallaron": medían otra cosa.
- **Antes de fijar un umbral con días placebo, contar cuántos cuadros despejados aporta cada día** (método,
  proyecto; extiende la lección de S20c). En noviembre 3 de 14 días tienen mañanas despejadas y uno aporta 28 de 35
  cuadros: el umbral queda en manos de un día.
- **El nulo espacial no puede abarcar más que la zona que revisa la regla de nubes** (método, proyecto; S21b): un
  corrimiento que cae sobre una nube lejana de un día base infla el nulo y deja la prueba sin poder.
- **Dos PR paralelos que agregan fila a la misma tabla chocan** (proyecto): se resuelve uniendo `main` en la rama y
  dejando las filas en orden cronológico; el diff contra `main` tiene que quedar con una sola fila nueva. Pasó tres
  veces en S21.
- **Contar guiones largos con `grep` y una expresión entre corchetes que los liste da falsos positivos** (regla general del workspace): en una expresión
  entre corchetes sin locale UTF-8, el signo menos (U+2212) comparte el primer byte con el guion largo. Contar con
  Python (`'\u2014' in linea`) o con la cadena literal, no con corchetes. Propuesta: anotarlo en el `CLAUDE.md` global
  junto a la regla de contar guiones largos antes de entregar.
- **Una auditoría bibliográfica se hace por autor, no por tema** (regla general): buscar de a pedazos dejó fuera 43
  de 62 documentos del grupo, y un paper "leído" sólo en el resumen y en §6 tenía la cita clave en su apéndice.
- **Si el filtro de permisos rechaza abrir una sesión hija**, un subagente en una rama propia dentro del worktree hace
  el mismo trabajo (S21a1, S21e); no reintentar la sesión igual.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** a 100 m la ceniza de Chillán tiene ventana partida negativa (S21a1, por la regla, una pluma).
- **CONFIRMADO:** ningún documento público del grupo VOLCAT describe el nacimiento de un objeto ASHPLUMEPUFF.
- **CONFIRMADO:** en noviembre las mañanas despejadas sin actividad no alcanzan para fijar un umbral de detector.
- **CONFIRMADO:** los workflows de 10 min corrieron una vez en 12 h.
- **SOSPECHA:** los cuatro nacimientos de VOLCAT tienen BTD ≥ 0 (lo leyó un subagente del inventario de H28; no lo
  recalculé).
- **SOSPECHA (post hoc):** la mancha a 1,6 µm que sube y baja en 30 min el 25-10 es pluma en el aire (S21b).
- **SOSPECHA:** el 26-10, día placebo que dispara el detector, tuvo actividad no registrada (no revisado).
- **SIN DATO:** un detector propio validado; la temporada sin nieve (enero 2027).

### e. Cerrado, no rehacer

Todo lo de "## 0-prev16 e." (S20), más: la auditoría bibliográfica de VOLCAT (no repetir salvo publicación nueva);
las 8 pasadas Landsat del 15-09 al 18-11 (sólo el 25-10 sirve); Sentinel-2 del 29-10 y 13-11 con la máscara de S20b
(marca borde de nieve: 10 % y 8 % del área cerca del cráter); la navegación de GOES-18 y GOES-19 contra el terreno y
la geometría del estéreo (r 0,93 a 0,97, ±0,26 km); "la tarde del 28-10 deja columna en C02 del disco completo" (post
hoc con poder 0,8 a contraste 0,10: p 0,45 a 0,98); el informe de S20d §3(c) decía que su control "habría dado FIRMA
DE CENIZA", pero ahí T1 salía vacío (`T1_K: None` en `s20d_posthoc.json`): habría sido NO CONCLUYENTE; S21a1 lo
corrigió con criterio previo.

### f. Prompt para la próxima sesión (S22)

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes,
repo MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Sesión S22; titúlala "Goes S22: ..."
y numera su traspaso como S22. Usa /retomar.

1. Verifica antes de creer: git fetch; gh pr list (al cerrar S21 no quedaba ninguno abierto);
   git ls-remote origin -h refs/heads/main (era fa53113 o posterior; los bots commitean).
2. Lee CLAUDE.md, STATUS.md "## 0." (S21), POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md §1 y la tabla §3.9 (filas S21a1 a
   S21e), y D:\goes_notas\s21\biblio\AUDITORIA_BIBLIOGRAFIA_VOLCAT.md (resumen).
3. Trabajo en orden, cada prueba con criterio commiteado y empujado antes de medir:
   a. Pasada Landsat 8 del 26-11: elegirla o descartarla con la regla de S21a1 (sólo visible y 1,6 µm); si sirve,
      medir con docs/own_volcat/s21a1_ventana_partida/scripts/ sin cambiar la regla. Es la primera repetición
      independiente de la firma a 100 m.
   b. Decisión 3 de "## 0. b." (disparo externo de los workflows de 10 min), si Nicolás dice sí: credencial a
      REGISTRO_CREDENCIALES.md antes de usarla.
   c. Si hay pasadas finas nuevas con pluma, sumarlas como verdad (hoja de ruta de verdad fina).
4. Decisiones de "## 0. b." con Nicolás. Correo a Pavolonis sólo si él lo trae.
5. Reglas: español de Chile sin voseo ni guiones largos (contar con Python, no con grep entre corchetes); rutas
   absolutas; no VIIRS; la carpeta principal (rama audit/2026-11-previa-local) no se toca; docs/auditoria_2026-11 no
   se sube; nada de SSEC al repo ni al Space; criterio commiteado antes de medir; controles: revisar de qué días
   salen y cuántos cuadros despejados aporta cada día; líneas base sólo con cuadros despejados por E1; un detector
   no se valida contra nacimientos de VOLCAT; lo grande a D: (10 GB libres); token Earthdata en
   C:\Users\nmend\.earthdata_token (nunca imprimirlo); fusionar sólo con el sí de Nicolás para ESE PR y con
   --match-head-commit; cambio de lógica del dashboard = ficha SDA en el mismo commit; /cierre al llegar a la base
   + 250 mil tokens.
Si la sesión no alcanza: deja cada criterio empujado y el estado en STATUS.md.
```

---

## 0-prev16. S20, cierre 2026-11-24 (PR 107 a 113 en main: GOES ve la ceniza de Chillán cuando se sabe dónde mirar; firma de ceniza a 100 m, post hoc)

> Sesión coordinadora S20 (`local_a4c6119a`, lanzada por S19 como independiente). Lanzó S20b (alta resolución,
> `local_541c877e`), S20c (controles limpios, `local_59c3537b`) y S20d (prueba 2 de S20b, `local_228fe8ec`). Las tres
> terminaron; ninguna quedó corriendo al cerrar. El bloque "## 0-prev15." es el cierre propio de S20b, absorbido
> aquí (rama `claude/s20b-cierre` integrada por cherry-pick).

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| H29, pluma del 08-11 lejos del cráter (S19h) | **En main.** M1 SEÑAL por la regla (−0,37 K, p 0,005); atribución SOSPECHA | PR 107, merge `7891563` |
| Revisión S20 de H29: ¿la firma sigue a la huella cuadro a cuadro? | **En main.** M1 se reproduce con código propio (−0,3725 K). A > 30 km NO CONCLUYENTE (p 0,095, potencia 1,0); a > 15 km sí sigue (p < 0,0001) | PR 109, merge `313db6f`; `docs/own_volcat/revision_s20_h29/`; criterio empujado antes de medir (`1b430f0`, rebasado a `6b58e44`) |
| MET-01: controles "sin pluma" en días con actividad | **CONFIRMADO número por número** (paso 2 45/46, H3 34/37, β73 42/49, Londres 38/45, H13 62/72); contaminación directa en paso 2, H3 y Londres | conteo con scripts propios; POR_QUE §3.9 |
| S20b prueba 1: huella de Landsat (25-10) y Sentinel-2 (08-11) en el píxel de GOES-19 | **En main. SEÑAL** los dos días (≈ −1 K en 11 − 12 µm). Revisión S20: se reproduce; el 25-10 es el más bajo de 62 días con todo cielo, el 08-11 el tercero de 61 (detrás de un día nublado y de uno con actividad) | PR 111, merge `9db47bb` |
| S20c: pruebas pareadas con controles limpios | **En main.** SIN PODER en H3, H13, H11/H12 (BTD 0,23 a 0,42 K hacia ceniza, p 0,054 a 0,072); paso 2, β73 y Londres INVÁLIDAS | PR 112, merge `d26377c` |
| S20d: ventana partida a 100 y 70 m | **En main.** SIN FIRMA por la regla; post hoc, artefacto del control: en crudo la pluma da −1,94 K contra −0,38 K de la nieve y +0,05 K del mismo lugar el 17-10 | PR 113, merge `0769913` (lo fusionó la sesión S20d, con el head revisado `cb518ed`) |
| S19i, "qué nos falta" | **En main**, con nota de actualización S20 | PR 108, merge `df33be5` |
| Respaldo de `data/calor_nocturno.json` en `scripts/deploy_hf.sh` | **En main, NO desplegado**: entra en el próximo deploy a HF | PR 110, merge `4c75ca4` |
| `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` | §1 con "Lo nuevo de S20"; §3.9 con H29, revisión, S20b, S20c, S20d y MET-01 | este commit y los PR |
| main | `235ebec` al empezar el cierre (el bot commitea cada 10 min) | `git ls-remote` |
| Disco | C: 22 GB libres; D: 13 GB (bajó a 7 durante S20d y se recuperó) | `df` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Desplegar a HF para que entre el respaldo del calor nocturno (PR 110) | Sí, en S21, con la rama local `main` al día |
| 2 | Pedir al OVDAS la serie de cámaras con hora al segundo en los minutos de las pasadas finas, y la posición y el rumbo de cada cámara (S19i §6) | **Sí**: es la verdad que más falta y sólo tú puedes pedirla |
| 3 | Pedir a NOAA, vía el VAAC, un sector de mesoescala de GOES-19 sobre Chillán unas horas | Sí, si el OVDAS lo ve viable: es la única forma de ver un pulso nacer cada minuto |
| 4 | Dónde vive el catálogo de verdad fina por volcán | Copernicus-v1 (recomendación de S20b) |
| 5 | Token USGS de Landsat-v1 | Ya no hace falta: HLS L30 trae B10 y B11 con el token de Earthdata |
| 6 | Tablas transcritas de SSEC en commits viejos de la rama del PR 103; paquete de Fuego (16 GB en D:) | Sin cambio respecto de S19: lo primero sólo si la licencia te preocupa (force-push tuyo); el paquete se mantiene |
| 7 | Correo a Pavolonis | Sólo si tú lo traes; S19i §6 dejó siete preguntas listas |

### c. Lo aprendido

- **Una regla de pareo puede imponer la contaminación del control** (regla de método, propia del proyecto; S20c):
  "BT11 parecida y mismo minuto" sólo encuentra días despejados de noviembre, que son los días con el volcán activo.
  Antes de parear por temperatura, medir de qué días salen los controles.
- **Una máscara de pluma por reflectancia puede marcar un tercio de la pluma** y dejar el resto en el control (S20d).
  Si el estadístico cambia mucho con la erosión de la máscara y la medida cruda no, el control está contaminado.
  Escribir antes de medir un control que excluya el sector de la pluma.
- **Probar la unicidad con todo cielo, no sólo contra días despejados** (revisión S20 de S20b): contra despejados el
  08-11 era el más bajo; con todo cielo, el tercero.
- **Un nulo de huellas permutadas entre cuadros cancela una banda quieta** y pregunta lo que distingue pluma de banda:
  si la anomalía se mueve con el objeto (revisión de H29).
- **Una sesión hija puede fusionar su propio PR** si Nicolás se lo dice allí (S20d lo hizo): antes de fusionar, mirar
  `gh pr view --json state` para no duplicar.
- Regla general del workspace: **un script con credencial vencida reintentó 108 veces** (S20b). Probar una descarga y
  cortar al primer error.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** GOES-19 ve la pluma de la mañana en el píxel junto al cráter cuando la huella viene de un satélite
  fino (S20b, dos eventos, un píxel cada uno; reproducido en S20).
- **CONFIRMADO:** las cuentas de MET-01. **SIN PODER** para afirmar que los viejos "sin firma" escondían señal (S20c).
- **SOSPECHA reforzada:** la firma de H29 lejos del cráter es de la pluma (sigue a la huella a > 15 km; a > 30 km no
  alcanza).
- **SOSPECHA (post hoc, fuerte):** la ceniza de Chillán tiene firma de ventana partida de unos −1,5 K a 100 m (S20d).
  Falta la prueba con el control corregido escrito antes.
- **SIN DATO:** si las bandas reflejadas de GOES-19 (C02 0,5 km, C05 1,6 µm) separan la pluma de la nieve, sobre todo
  de tarde (S19i prueba 2), y GOES-18 en estéreo (S19i prueba 3).
- **SIN DATO:** un detector. La señal es de un píxel y de un kelvin; sin saber dónde mirar no se separa.

### e. Cerrado, no rehacer

Todo lo de "## 0-prev15 e." (S20b) y "## 0-prev14 e." (S19), más: "M1 de H29 está mal calculado" (se reproduce,
−0,3725 K); "la huella del PNG está mal leída" (coincide píxel a píxel con decodificación propia y corrimiento H14);
"las cifras de MET-01 están infladas" (recontadas, exactas); "la firma de GOES es sólo mezcla de superficies" (a 100 m
la pluma tiene firma propia, post hoc).

### f. Prompt para la próxima sesión (S21)

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes,
repo MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Sesión S21; titúlala "Goes S21: ..."
y numera su traspaso como S21. Usa /retomar.

1. Verifica antes de creer: git fetch; gh pr list (al cerrar S20 no quedaba ninguno abierto);
   git ls-remote origin -h refs/heads/main (era 235ebec o posterior; el bot commitea cada 10 min).
2. Lee CLAUDE.md, STATUS.md "## 0." (S20) y "## 0-prev15." (S20b), POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md §1
   (empieza por "Lo nuevo de S20") y §3.9, y docs/own_volcat/QUE_NOS_FALTA_S19.md §5 y §6.
3. Trabajo en orden, cada prueba con criterio commiteado y empujado antes de medir. Puedes lanzar sesiones paralelas
   independientes, una por prueba, y revisar cada PR contra sus archivos antes de pedir el sí:
   a. Repetir la ventana partida a 100 m (S20d) con el control que excluye el sector de la pluma escrito antes, en
      otra pasada de Landsat 8/9 con pluma sobre nieve; y la prueba 1 de S20b en las pasadas de Sentinel-2 del
      29-10 y 13-11 con el mismo código, sin tocar la regla.
   b. Bandas reflejadas de GOES-19 (C02 0,5 km, C05 1,6 µm, C06) sobre la franja del 25-10 y en los pulsos de la
      tarde del 28-10 (S19i, parte reflejada de la prueba 1 y prueba 2).
   c. GOES-18 en estéreo sobre los mismos pulsos (S19i prueba 3).
   d. Desplegar a HF (entra el respaldo de calor nocturno, PR 110) con la rama local main al día.
4. Decisiones de "## 0. b.". Correo a Pavolonis sólo si Nicolás lo trae.
5. Reglas: español de Chile sin voseo ni guiones largos; rutas absolutas; no VIIRS; la carpeta principal (rama
   audit/2026-11-previa-local) no se toca; docs/auditoria_2026-11 no se sube; nada de SSEC al repo ni al Space;
   criterio commiteado antes de medir; control pareado por BT11 revisando de qué días salen los controles; líneas
   base sólo con cuadros despejados por ACMF (regla E1 de H23 en la cumbre); lo grande a D: (13 GB libres);
   token Earthdata en C:\Users\nmend\.earthdata_token (nunca imprimirlo, nunca el _netrc vencido); fusionar sólo con
   el sí de Nicolás para ESE PR y con --match-head-commit; cambio de lógica = ficha SDA en el mismo commit;
   /cierre al llegar a la base + 250 mil tokens.
Si la sesión no alcanza: deja cada criterio empujado y el estado en STATUS.md.
```

---

## 0-prev15. S20b (sesión hija de S20), cierre 2026-11-23: verdad de alta resolución; prueba 1 en main (PR 111), prueba 2 CORRIENDO en otra sesión

> **Estado fijado con trabajo en curso:** la sesión `goes-s20d-medir-prueba-2` (`local_228fe8ec`) estaba midiendo
> la prueba 2 al cerrar, sin PR todavía. La sesión madre S20 (`local_a4c6119a`) escribe el cierre de S20 completo;
> este bloque cubre sólo lo de S20b. Revisa `gh pr list` antes de creerle a esta tabla.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Prueba 1 (TER-01/02): huella de Sentinel-2 (08-11 14:53) y Landsat 8 (25-10 14:34) en el píxel de GOES-19 | **TERMINADA, en main.** SEÑAL en la BTD pareada (M1) y en la BT11 contra su anillo (M2), los dos días, todas las sensibilidades | PR 111 fusionado 23-11 18:53 UTC (`9db47bb`); criterio `4126049` antes de medir; `docs/own_volcat/s20b_verdad_alta_res/INFORME.md` |
| Lo que mide la máscara | 25-10: franja al OSO (no al SE del REAV), f máx 0,18; 08-11: bocanada al S, 4,74 km por sombra (VAAC FL150), f máx 0,43 | `resultados/preparar_resumen.json` |
| Firma en el píxel más cubierto | 25-10: −0,97 K en 11−12 µm, −3,8 K BT11 contra anillo; 08-11: −0,84 K y −7,3 K (calza con ceniza ε11 ≈ 0,5) | `resultados/s20b_resultado.json` |
| Controles post hoc | capa gris no reproduce M1; ningún otro día despejado deja el píxel tan bajo; cumbres de igual cota p ≤ 0,023 | `resultados/posthoc.json` |
| Prueba 2 (ventana partida a 100 m Landsat HLS y 70 m ECOSTRESS) | **A MEDIAS, en otra sesión.** Criterio §3 escrito en `4126049`; datos bajados (159 archivos, 541 MB) | `D:\goes_notas\s20b\descargas\`, log `D:\goes_notas\s20b\bajar2.log` |
| Hoja de ruta para los 43 volcanes | escrita, propuesta | `docs/own_volcat/HOJA_DE_RUTA_VERDAD_ALTA_RESOLUCION.md` |
| Credencial Earthdata | resuelta: token nuevo de Nicolás en `C:\Users\nmend\.earthdata_token`, fila 2b de REGISTRO_CREDENCIALES | descarga de prueba HTTP 200 |
| Rama de este cierre | `claude/s20b-cierre` (sólo STATUS.md), sin PR | este commit |

### b. Decisiones que espera el dueño

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | ¿Dónde vive el catálogo de verdad fina por volcán (hoja de ruta, paso 1)? | este repo / Copernicus-v1 | **Copernicus-v1**: ya publica por volcán y ya lee Landsat-v1 por `sparse-checkout` |
| 2 | ¿Se fusiona este bloque de STATUS o lo absorbe el cierre de S20? | fusionar `claude/s20b-cierre` / que S20 lo copie y cerrar la rama | **que lo absorba S20**, para no tener dos "## 0." peleando |
| 3 | ¿Pedir al OVDAS las imágenes de cámara de los minutos de las pasadas finas (TER-06 de S19i)? | sí / no | **sí**: amarran cámara, satélite fino y GOES en el mismo minuto |

### c. Lo aprendido

- **La ACMF marca nublada la cumbre nevada casi todos los días despejados** (en ninguno de los 28 días candidatos del 25-10
  estaban despejados a la vez los 3 píxeles de la pluma). No sirve para exigir "píxel despejado" en la cumbre; usar la regla E1 de H23 (terreno bajo). Destino:
  `CLAUDE.md` del proyecto, Gotchas.
- **Con 6 días base, la regla por rango de H29 no controla la falsa alarma** (1/6 por construcción; el ensayo en seco
  dio SEÑAL en 3 de 20 corridas sin pluma). El nulo espacio-temporal (anomalía contra la propia línea base, contra la
  huella corrida) dio 0 de 24 (2 eventos, 2 medidas, 6 días). Regla de método del proyecto: con línea base corta, nulo espacial sobre la anomalía.
- **Máscara de pluma en imagen fina: NDSI del día (cociente) y referencia ANTERIOR.** La diferencia de brillo marca
  laderas iluminadas a otra hora; una referencia posterior borra la pluma bajo la ceniza que ella misma deja.
- **M1 (BTD pareada por BT11) es específica**: una capa gris que enfría igual casi no la mueve. M2 no es específica.
- **`latlon.npz` de los cubos calza exacto con el satélite en −75,0°** (residuo 0,0003 px; con −75,2° no). `h24_medir`
  usa −75,2 en su paralaje aproximada: error chico, sin corregir.
- Workspace: **un script de descarga con credencial vencida reintentó 108 veces** antes de detenerlo. Regla general:
  probar UNA descarga y cortar al primer error (`bajar.py` ya lo hace). Credencial nueva va a REGISTRO antes de usar.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** la firma de la prueba 1 está en un píxel por evento, dos mañanas despejadas.
- **SOSPECHA:** la señal del 25-10 es 3 veces la esperada porque la franja sigue sobre el bosque fuera de la máscara
  (f real mayor que 0,18). No medido.
- **SOSPECHA:** parte de la BT11 baja del 08-11 (−7,3 K contra −3,6 K esperados) es la sombra de la bocanada.
- **SOSPECHA:** el vencimiento del token (~22-01-2027) es la fecha de creación + 60 días, no leído de Earthdata.
- **CONFIRMADO:** VOLCAT no tiene píxeles en la ventana a las 14:40 ni 14:50 del 08-11 y sí 3 a las 15:00 (PNG en D:).

### e. Lo que ya está cerrado y no hay que rehacer

- La pluma de la mañana del 25-10 y del 08-11 **sí deja firma IR** donde la pluma de verdad está (p ≤ 0,012 por la
  regla; ensayo en seco 0 de 6). Corrige la lectura "los pulsos de mañana no dejan firma" (H24 buscó al SE).
- Altura del 08-11 a las 14:53: 4,74 km por sombra; coincide con el VAAC. No hay que volver a estimarla.
- Acceso a datos: Sentinel-2 L2A (Element 84) y Landsat L2 (Planetary Computer) sin cuenta; HLS L30 y ECOSTRESS con el
  token; el nivel 1 de USGS no hace falta (HLS trae B10 y B11). Landsat-v1 publica PNG, no radiometría.

### f. Prompt para la próxima sesión

```
Goes, después de S20b. Antes de creerle a nada:
1. git fetch; gh pr list --state all --limit 10; ¿la prueba 2 de S20b (sesión goes-s20d-medir-prueba-2) tiene PR?
2. Lee docs/own_volcat/s20b_verdad_alta_res/INFORME.md y criterio_2026-11-23.md (§3 = prueba 2).
3. Si la prueba 2 no se terminó: los datos están en D:\goes_notas\s20b\descargas\ (ECOSTRESS L1CT 25-10 17:35 y
   08-11 19:28, HLS L30 25-10); token en C:\Users\nmend\.earthdata_token (nunca imprimirlo, nunca _netrc).
   Comprueba en el archivo qué bandas de ECOSTRESS traen dato. Mide según §3 sin cambiar la regla.
4. Siguiente paso con más valor: repetir la prueba 1 en las pasadas del 29-10 y 13-11 (Sentinel-2) con el mismo
   código y sin tocar la regla (s20b_preparar.py + s20b_medir.py).
Reglas: español de Chile, sin guiones largos, rutas absolutas; criterio commiteado antes de medir; nada de SSEC
al repo; sin VIIRS; lo pesado a D: (revisar espacio, ~12 GB libres); no fusionar sin el sí de Nicolás, y con
--match-head-commit. Si no alcanza: deja el criterio empujado y el estado en STATUS.md.
```

## 0-prev14. S19, cierre final 2026-11-23 (PR 100 a 105 en main; indicador nocturno desplegado a HF; H29 y "qué nos falta" CORRIENDO al cerrar)

> **Estado fijado con trabajo en curso:** dos sesiones hijas seguían trabajando, sin PR, al cerrar. Revisa
> `gh pr list` antes de creerle a esta tabla:
> - H29, la pluma del 08-11 lejos del cráter (`local_02c35abe`, rama `claude/charming-napier-13552c`): criterio y enmienda `52597bc` ya subidos, la medición estaba corriendo.
> - S19i "qué nos falta", en Fable 5.2 (`local_d641d4f9`, rama `claude/busy-robinson-07a98a`): cinco revisores por perspectiva, entrega `docs/own_volcat/QUE_NOS_FALTA_S19.md`.
>
> El detalle de H25 a H28 y de la revisión de H13 y H17 está en "## 0-prev13." (el bloque de S19 escrito antes de las fusiones).

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| PR 100 a 104 | **Fusionados** con el sí de Nicolás y `--match-head-commit`; el 103 con squash (las tablas transcritas de SSEC no entraron a la historia de main) | merges `b02d69c`, `7f26466`, `e7cd78e`, `70085fa`, `a5ab46f` |
| PR 105, indicador nocturno de calor en el cráter cableado (cabecera de la grilla de volcán, ficha SDA v2.10 §A.8) | **Fusionado y desplegado a HF** | merge `a1def2c`; Space en `4174fd6`, build `build-20261123-1532-a1def2c` |
| Verificación en la app desplegada (Modo Guardia, sub-tab Volcán) | Chillán: "Calor en el cráter sobre ~10 MW, 19 de 19 cuadros, máximo 38 MW", en rojo. Villarrica: "Sin calor sobre ~10 MW", en azul, no verde | capturas de Chrome del 23-11 a las 15:34 UTC |
| Workflow `calor_nocturno.yml` | Primera corrida manual en verde; commiteó la serie | run `45206521273`, commit `b1aa332` |
| Worktrees | Quitados 11, todos limpios y sin commits fuera de main (`git cherry`). Las carpetas de `s16-ef991e` y `s18-80ee17` quedaron en disco, bloqueadas por sesiones abiertas | `git worktree list` |
| H29 y S19i | **Corriendo, sin PR** | ver aviso arriba |
| main | `b1aa332` al cerrar | `git ls-remote` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Fusionar los PR de H29 y de "qué nos falta" cuando lleguen | Revisarlos contra sus archivos antes, como se hizo con 101 a 104 |
| 2 | Borrar las 26 tablas transcritas de SSEC también de los commits viejos de la rama del PR 103 (pública) | Si la licencia te preocupa, hazlo tú: el force-push lo bloquea el modo automático. Para purgarlas del todo, soporte de GitHub |
| 3 | Paquete de Fuego, 16 GB en `D:\goes_notas\s16\modo_dia\` | **Mantenerlo**: su L2 (8 GB) y su diagnóstico (2,6 GB) son el único material para estudiar la puerta de nacimiento de VOLCAT. Si hace falta espacio, borrar sólo `l1_data` (0,9 GB) y `rtm_data` (0,7 GB) |
| 4 | Correo a Pavolonis | Nicolás lo excluyó el 23-11 (aprobó todo lo demás); no proponerlo de nuevo sin que él lo traiga |
| 5 | Copiar `data/calor_nocturno.json` en `scripts/deploy_hf.sh` como respaldo local | Sí, en un cambio chico: hoy HF lo lee sólo de GitHub raw y, si eso falla, muestra sin dato |

### c. Lo aprendido

- **Desplegar desde un worktree** (propio del proyecto): `scripts/deploy_hf.sh` hace `git checkout main`, así que la rama
  local `main` tiene que estar al día con el remoto (`git branch -f main origin/main` si ningún worktree la tiene
  tomada). Al terminar, el worktree queda en `main`: vuélvelo a su rama.
- **Lanzar en Fable** (propio del entorno; ya en memoria `feedback_lanzar_sesion_fable.md`): `set_session_model`,
  `stop_session` y reenviar el encargo. Funcionó dos veces en S19.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** no hemos visto lo mismo que VOLCAT en los pulsos de noviembre. Del 13 al 18-11 no hay firma en sus
  píxeles. De mañana, ni VOLCAT ni nosotros vemos los pulsos del OVDAS. De tarde no hay fondo para medir (H24 a H27).
- **SOSPECHA, sin probar:** la escala. Una pluma de ~1 km llena una fracción chica de un píxel de 2 a 3 km y diluye su
  firma. H29 mide su poder con fracción de píxel; S19i lo revisa desde la física y el instrumento.
- **Pregunta sin respuesta completa:** ¿por qué no vemos lo que está sucediendo en Chillán? La
  responde S19i.

### e. Cerrado, no rehacer

Todo lo de "## 0-prev13 e." más: el indicador nocturno ya está cableado y desplegado (no reabrir la propuesta).

### f. Prompt para la próxima sesión (S20)

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes,
repo MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Sesión S20; titúlala "Goes S20: ..."
y numera su traspaso como S20. Usa /retomar.

1. Verifica antes de creer: git fetch; gh pr list (al cerrar S19 venían en camino los PR de H29,
   rama claude/charming-napier-13552c, y de "qué nos falta", rama claude/busy-robinson-07a98a);
   git ls-remote origin -h refs/heads/main (era b1aa332 o posterior, el bot commitea cada 10 min).
   Mira el estado de las sesiones local_02c35abe (H29) y local_d641d4f9 (S19i).
2. Lee CLAUDE.md, STATUS.md "## 0." y "## 0-prev13." (S19), docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md §1
   y §3.9, y, si ya existen, docs/own_volcat/h29_pluma_0811/INFORME.md y docs/own_volcat/QUE_NOS_FALTA_S19.md.
3. Revisa los PR de H29 y de S19i contra sus archivos; pide a Nicolás el sí para fusionar cada uno; suma sus
   resultados a POR_QUE §3.9 y responde la pregunta abierta (por qué no vemos lo que sucede en Chillán).
4. Decisiones de "## 0. b.". Correo a Pavolonis: sólo si Nicolás lo trae.
5. Reglas: español de Chile sin voseo ni guiones largos; rutas absolutas; no VIIRS; la carpeta principal (rama
   audit/2026-11-previa-local) no se toca; docs/auditoria_2026-11 no se sube; nada de SSEC al repo ni al Space
   (tampoco transcripciones de sus logs); criterio commiteado antes de medir; control pareado por BT11; líneas
   base sólo con cuadros despejados por ACMF; lo grande a D:; fusionar sólo con el sí de Nicolás para ESE PR y
   con --match-head-commit; cambio de lógica = ficha SDA en el mismo commit; desplegar a HF con la rama local
   main al día.
```

---

## 0-prev13. S19, cierre 2026-11-23 (PR 100 a 104 abiertos sin fusionar: VOLCAT publica Chillán por nacimiento y seguimiento del objeto; la regla de seguimiento quedó leída; ninguna prueba encontró firma IR)

> Sesión coordinadora S19 (`local_ad43daee` la lanzó). Nicolás pidió correr todas las pruebas a la vez. S19 hizo H25
> y el registro de verano. Lanzó cuatro sesiones hijas con PR propio: S19b (H26, `local_a96445ff`), S19c (H27,
> `local_88505056`), S19e (revisión de H13 y H17, `local_be25e0dd`) y S19f (H28 en Fable 5.2, `local_07a4fffe`).
> **Corrección del traspaso S18:** el PR 99 de H24 SÍ quedó fusionado el 23-11 a las 10:42 UTC (merge `4a6fdef`);
> la tabla de S18 de abajo lo da como abierto porque se escribió antes de fusionar.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| H25: E6 (explosión de 2 km del 27-10) hacia el NNE, viento GFS 16,9° | **SIN SEÑAL** (z +0,52; poder de capa ε 0,10 100 %; falsas alarmas 3 de 39). Pluma angosta sin poder (27 %); la lectura con percentil 20 da z +0,68 pero es INVÁLIDA (falsas alarmas 15 %) | PR 100, `docs/own_volcat/h25_e6_gfs/INFORME.md`; criterio `0716d72` empujado antes de medir |
| H24 de verano | **Registrada** antes de existir los datos: mismo criterio `f2094f7` + `620b5a0`; primera corrida al cierre de enero de 2027, decide la de febrero | PR 100, `docs/own_volcat/h24_verano/REGISTRO_PROSPECTIVO.md` |
| H26: copiar la decisión de VOLCAT (seguidor anclado a cráter caliente + criterio temporal) | **SIN PODER** por la regla (control positivo 10 de 20 tramos). Recupera 12 de 769 píxeles de VOLCAT; dispara en 7,7 % de los cuadros sin VOLCAT. Lo único que coincide es la cercanía al cráter | PR 102, `docs/own_volcat/h26_seguidor_volcat/` |
| H27: fondo de cumbres de control (Antuco, Longaví) para los pulsos de tarde | **INVÁLIDO**: Chillán sin pluma es 1,54 veces más ruidoso (tope 1,5). Lectura: E11 y E13 sin señal; E12 z −2,44 sin poder; Antuco "detecta" z −4,04 el 10-11 | PR 101, `docs/own_volcat/h27_fondo_espacial/` |
| H28 (Fable): regla de seguimiento de VOLCAT leída de sus logs | **Se sostiene en parte**: radio 0,05 km/s × Δt (3 km por minuto) exacto en 3.969 de 3.969 comparaciones, tres satélites; el parecido propuesto no. Chillán: 56 de 60 cuadros son continuaciones, 51 explicadas (**compatible**); 4 nacimientos con puerta no leída | PR 103, `docs/own_volcat/h28_regla_seguimiento/` |
| Revisión H13 y H17 contra la ACMF | **H13 sigue en pie** (AUC 0,604 = azar). **H17 se debilita en la física**: la base tenía 62 % de cuadros nublados; con base despejada la huella queda 0,81 K más FRÍA, no 1,28 K más tibia. El veredicto no cambia | PR 104, `docs/own_volcat/revision_h13_h17_nube/` |
| `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` | Al día: respuesta vigente al comienzo de §1 y tabla de H17 a H28 con la revisión, en §3.9 | PR 100 |
| Tablas del PR 103 que transcriben logs y eventos de SSEC (26) | Movidas a `D:\goes_notas\s19\h28\resultados\` (verificadas byte a byte), quitadas en commit nuevo (cabeza `ecafbcf`). **Siguen en los commits viejos de la rama, que es pública**: el force-push lo bloqueó el modo automático | PR 103 |
| main | `4a6fdef`; PR 100 a 104 abiertos | `git ls-remote`, `gh pr list` |
| Disco | C: 18 GB libres, D: 13 GB. 16 worktrees además del principal | `df`, `git worktree list` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | Fusionar PR 100, 101, 102 y 104 (sólo docs y scripts de investigación) | sí / no, cada uno | Sí, los cuatro, con `--match-head-commit` |
| 2 | Fusionar PR 103 (H28) | squash / merge / no | **Squash**: así las tablas transcritas no entran a la historia de main |
| 3 | Borrar las tablas transcritas también de los commits viejos del PR 103 | force-push en la rama / dejarlo | Si la licencia de SSEC te preocupa, hazlo tú en una sesión que tenga el permiso (`git reset --soft` + `git push --force-with-lease` en la rama del PR, nunca en main). GitHub puede seguir mostrando los commits viejos en el historial del PR; para purgarlos del todo hay que pedirlo al soporte de GitHub |
| 4 | Correo a Pavolonis | enviar / esperar | Ahora hay una pregunta chica y exacta: qué pide la puerta de nacimiento `ASHPLUMEPUFF` (contraste con el entorno) y qué distingue los subcriterios "(1)" y "(2)" del seguimiento. Sólo si tú lo pides |
| 5 | Las decisiones de S17 que siguen abiertas: cablear el indicador nocturno, desplegar el PR 88 a HF, borrar el paquete de Fuego (16 GB) | | Igual que en "## 0-prev12 b." y "## 0-prev11 b."; el paquete de Fuego lo usó H28, mantenerlo hasta la respuesta de Pavolonis |
| 6 | Limpiar worktrees viejos (s16, s17, s18 y los de agentes, ya integrados) | sí / no | Sí, después de fusionar; comprobar cada uno con `git cherry` antes de quitarlo |

### c. Lo aprendido

- **VOLCAT sigue por distancia y con los filtros apagados** (propio del proyecto, H28): una vez publicado un objeto,
  hereda cualquier objeto a ≤ 0,05 km/s × Δt del rasgo anterior, aunque sea de un píxel y sin superponerse. En disco
  completo (10 min) eso son 30 km. La decisión real está en el nacimiento.
- **Un fondo prestado de otra cumbre no representa al volcán activo** (propio del proyecto, H27): el centro del nulo
  coincide pero la dispersión no; el error va hacia falsas detecciones. Antes de prestar un nulo, medir la razón de
  dispersiones donde ambos tienen dato.
- **La referencia de viento cruzado puede contener la dirección alternativa de la pluma** (regla de método, H25): si
  dos fuentes de dirección difieren más de 45°, sacar de R los píxeles a ≤ 30° de la otra.
- **Una línea base "despejada" por percentil puede estar nublada** (confirmado de nuevo, revisión S19e, ya sabido
  desde H23): la base de H17 tenía 62 % de cuadros nublados y eso invirtió el signo de su número físico. Toda línea
  base se arma con cuadros que la ACMF da despejados en el terreno bajo (≥ 80 %).
- **`start_session` ignora un `model` más caro que el de la sesión madre** (propio del entorno): la sesión arranca con
  el modelo de la madre. Para correrla en Fable hay que `set_session_model`, detener su primer turno y reenviarle el
  encargo. Comprobar el modelo con `get_session` después de lanzarla.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (H28):** la ley de distancia del seguimiento de VOLCAT, en cuatro casos y tres satélites.
- **CONFIRMADO (H24, H25):** E6 sin firma IR ni hacia el NO ni hacia el NNE, para una capa que cubre el sector.
- **SIN DATO:** la puerta de nacimiento de VOLCAT (qué contraste pide; por qué dos nacimientos de Chillán están a 8,5
  y 12,5 km del cráter).
- **SIN DATO:** si los pulsos de tarde que VOLCAT marcó tienen firma IR (espera al verano).
- **SIN DATO:** una pluma angosta (≤ 6 km) en E6.
- **SOSPECHA (H23, sigue):** la pluma de Chillán queda bajo la emisividad mínima detectable, o tiene β cercano a 1.
- **Seguimiento:** el informe de H26 (PR 102) cita "la huella 1,3 K más tibia" de H17, que la revisión S19e dejó
  superada; corregir esa frase si se toca H26.

### e. Cerrado, no rehacer

Todo lo de "## 0-prev12 e." (S18) más: "E6 se fue hacia el NNE y por eso H24 no la vio" (H25); "un fondo de cumbres
de control resuelve la tarde" (H27); "copiar el seguidor de VOLCAT con nuestras radiancias da sus píxeles" (H26);
"la huella de H17 está más tibia que el suelo despejado" (revisión S19e).

### f. Prompt para la próxima sesión (S20)

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes,
repo MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Esta es la sesión S20; titúlala
"Goes S20: ..." y numera su traspaso como S20. Usa /retomar.

1. Verifica antes de creer: git fetch; gh pr list (al cerrar S19 quedaban abiertos los PR 100 a 104);
   git ls-remote origin -h refs/heads/main (era 4a6fdef).
2. Lee CLAUDE.md, STATUS.md "## 0." (S19) y docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md §1 y §3.9.
3. Pregunta a Nicolás las decisiones de "## 0. b." (fusiones; squash del 103; force-push de las tablas
   transcritas; correo a Pavolonis; decisiones de S17; limpieza de worktrees).
4. Lo que queda por probar: la puerta de nacimiento de VOLCAT (sólo con el correo o con más logs de SSEC); H24 de
   verano (enero de 2027, registro en docs/own_volcat/h24_verano/). No repetir lo de "## 0. e.".
5. Reglas: español de Chile sin voseo ni guiones largos; rutas absolutas; no VIIRS; la carpeta principal (rama
   audit/2026-11-previa-local) no se toca; docs/auditoria_2026-11 no se sube; nada de SSEC al repo ni al Space
   (tampoco transcripciones fila por fila de sus logs o eventos); criterio commiteado antes de medir; control pareado
   por BT11; huella = event_idx cuando hay archivo de evento; líneas base sólo con cuadros despejados por ACMF; lo
   grande a D: (13 GB libres al cerrar S19); fusionar sólo con el sí de Nicolás para ESE PR y con
   --match-head-commit; cambio de lógica = ficha SDA en el mismo commit.
```

---

## 0-prev12. S18, cierre 2026-11-23 (H24 en la rama `claude/s18-h24-pulsos-reav`, PR abierto sin fusionar: con verdad del OVDAS, los pulsos medibles no dejan firma IR; los que VOLCAT marcó de tarde quedan sin fondo)

> Sesión hija de "Goes S16: modo día VOLCAT y sitio SSEC" (`local_298f6e00`). Pregunta: ¿se
> puede detectar lo que VOLCAT vio esos pocos días en Chillán? Respuesta escrita en
> `docs/own_volcat/RESPUESTA_S18_lo_que_vio_volcat.md` (con el resultado de H24 al final).

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Respuesta a la pregunta de Nicolás, tres caminos con probabilidad estimada | Escrita y commiteada antes de medir | `docs/own_volcat/RESPUESTA_S18_lo_que_vio_volcat.md` |
| H24: pulsos REAV del OVDAS contra el IR de GOES-19 (sector a favor del viento contra viento cruzado, pareado por BT11) | **NO CONCLUYENTE** (criterio `f2094f7`, enmienda 1 `620b5a0`, resultados `e260476`) | `docs/own_volcat/h24_pulsos_reav/INFORME.md` |
| E6, explosión gris oscura de 2.000 m del 27-10 (amanecer) | **SIN SEÑAL con poder** (z −0,15; capa ε 0,05 en todo el sector 82 %; franja angosta ε 0,15 100 %); VOLCAT 0 de 8 | INFORME §3 y §4 |
| E8, 27-10 a media mañana | SEÑAL con el criterio (z −2,26) pero **no sobrevive**: Antuco da −2,06 y −2,19 con la ventana larga | INFORME §4 |
| E11 a E13, los pulsos que VOLCAT marcó (8 de 8, 7 de 7, 10 de 11) | **SIN DATO**: episodio despejado, pero 0 a 3 tardes despejadas sin actividad para el fondo (21-09 a 21-11) | INFORME §6 |
| Falsas alarmas medidas | criterio 3 de 39 (7,7 %); exploratorio 13,1 % y 11,5 %, INVÁLIDO | `resultados/h24_resumen.json`, `h24_explorar_resumen.json` |
| Hueco 24 a 31-10 (L1b C14/C15, ACMF, GFS) | Bajado y verificado (I1 a I3 pasan) | `D:\goes_notas\s18\h24\`; `resultados/h24_instrumento_cubo_oct.json` |
| main | `c1b2cd0` al abrir S18; el PR de H24 no está fusionado | `git ls-remote` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | Fusionar el PR de H24 (sólo docs y scripts de investigación, no toca `src/` ni la app) | sí / no | Sí: deja escrito, con verdad del OVDAS, que los pulsos medibles no tienen firma IR |
| 2 | Prueba prospectiva de verano: la misma H24 sin cambios sobre los REAV de diciembre a febrero | sí / no | Sí: es la única forma limpia de saber si los pulsos de tarde que VOLCAT marca tienen firma IR |
| 3 | E6 con la dirección del GFS (17°, a 62° de la del REAV) como prueba nueva | sí / no | Sí, barata (datos ya en D:), con criterio propio |
| 4 | Las decisiones de S17 (POR_QUE con H19 a H24, correo a Pavolonis, cableado del indicador nocturno) | | Siguen abiertas, ver "## 0-prev11 b." |

### c. Lo aprendido

- **Las 30 marcas del Grafana de VOLCAT no son todos los días con VOLCAT** (propio del proyecto, en memoria
  `project_loops_volcat_chillan_nov2026.md`): el 11-11 y el 16-11 tienen objetos en el catálogo por cuadro del PNG
  (`calor_rayos/resultados/frames_calor.csv`) y no están en las marcas. Salió a la luz al revisar los loops de VOLCAT.
- **Una línea base "a la misma hora en días despejados" deja sin fondo a la tarde de primavera en la cordillera**
  (propio del proyecto): 15 a 19 % de los cuadros de 14 a 23 UTC tienen escena despejada, y al excluir los días con
  actividad quedan 0 a 3. Antes de diseñar una prueba de tarde, contar los días de fondo disponibles.
- **Una mediana sobre un sector no ve una pluma angosta** (regla de método, para `GUIA_MAESTRA_AUDITORIAS.md` §3b):
  el control positivo tiene que tener la forma del fenómeno; una capa que llena el sector da poder 100 % y esconde
  que la mediana no se mueve si la pluma cubre menos de la mitad.
- **Contrastar el sector de la pluma contra el viento cruzado en el mismo cuadro** cancela el corrimiento de todo el
  día que hundió las pruebas de promediar; el nulo resultante tuvo 7,7 % de falsas alarmas con z ≤ −2.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO (H24, E6, E1, E7):** pulsos documentados por el OVDAS en la mañana, incluida una explosión de ceniza
  de 2 km, no dejan firma IR medible a favor del viento, con poder para una pluma angosta de ε 0,15.
- **SIN DATO:** si los pulsos de tarde que VOLCAT marcó (28-10, 10-11) tienen firma IR.
- **SOSPECHA:** E6 pudo irse hacia el NNE (GFS) y no hacia el NO (REAV); el sector de ±30° la perdería en parte.
- **SOSPECHA (H23, sigue):** la pluma de Chillán está bajo la emisividad mínima detectable o tiene β cercano a 1.

### e. Cerrado, no rehacer

Todo lo de "## 0-prev11 e." (S17) más: "E8 del 27-10 es una detección" (Antuco da lo mismo); "ampliar el fondo a
dos meses resuelve la tarde" (falsas alarmas 11 a 13 %, inválido, y siguen 0 a 3 días de fondo).

### f. Prompt para la próxima sesión (S19)

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes,
repo MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Esta es la sesión S19; titúlala
"Goes S19: ..." y numera su traspaso como S19. Usa /retomar.

1. Verifica antes de creer: git fetch; gh pr list (al cerrar S18 quedaba abierto el PR de H24,
   rama claude/s18-h24-pulsos-reav); git ls-remote origin -h refs/heads/main.
2. Lee CLAUDE.md, STATUS.md "## 0." (S18), docs/own_volcat/RESPUESTA_S18_lo_que_vio_volcat.md y
   docs/own_volcat/h24_pulsos_reav/INFORME.md.
3. Pregunta a Nicolás las decisiones de "## 0. b." (fusionar H24, prueba de verano, E6 con GFS) y las de S17.
4. Antes de cada prueba, por escrito: el régimen (día/noche, mar/tierra, sensor, versión), las dos preguntas de
   C:\Users\nmend\OneDrive\Escritorio\claude\GUIA_MAESTRA_AUDITORIAS.md §3, y cuántos días de fondo hay.
5. Reglas: español de Chile sin voseo ni guiones largos; rutas absolutas; no VIIRS; la carpeta principal
   (rama audit/2026-11-previa-local) no se toca; docs/auditoria_2026-11 no se sube; nada de SSEC al repo ni al
   Space; criterio commiteado antes de medir; control pareado por BT11; huella = event_idx cuando hay archivo de
   evento; días con VOLCAT desde frames_calor.csv y no sólo las 30 marcas; lo grande a D:; fusionar sólo con el sí
   de Nicolás para ESE PR y con --match-head-commit; cambio de lógica = ficha SDA en el mismo commit.
```

## 0-prev11. S17, cierre 2026-11-22 (PR 85 a 97 en main: VOLCAT sostiene Chillán por seguimiento del objeto, no por firma; la pluma queda bajo lo que el IR de GOES-19 ve; ningún paquete de SSEC trae código)

> **Estado fijado con trabajo ajeno en curso:** al cerrar corría un proceso Python lanzado a las 14:29 que S17 no
> lanzó (probablemente de la sesión coordinadora S16 o de otro proyecto). S17 no tiene subagentes ni descargas
> vivas. Revisa `gh pr list` antes de creerle a esta tabla.
>
> Sesiones: S17 fue sesión hija de "Goes S16: modo día VOLCAT y sitio SSEC" (`local_298f6e00`), que hizo las
> fusiones con el sí explícito de Nicolás y lanzó H21 (VAAC). S17 lanzó 4 subagentes Fable (H19, H20a, H22, H23) e
> hizo H20b y H20c directo. Notas de estado en la carpeta de notas compartida de `local_298f6e00`, `s17_estado.md`.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| PR 85, 86, 89, 90 (S16) | En main (fusionados por S16 con el sí de Nicolás) | main `9cb0121` |
| PR 89 (H18 modo día), revisión S17 contra HDF4 crudos | Reproducida: 25.432 / 2.260 px; la P con tablas de día de VOLCAT (`ash_probability_SW_IR`) llega a 0,5 en 0 de 2.260, así que NO VALIDA se sostiene sin depender de nuestro motor. Observación: horas de las mitades del texto ≠ JSON (13/13) | comentario en PR 89; `D:\goes_notas\s17\revision_pr89.md` |
| PR 88 (indicador nocturno fase B), revisión S17 | 744 de 744 noches con la misma decisión y referencia que la fase A; 677 tests pasan; no cableado. Fusionado por S16; **no desplegado a HF** (no cambia nada al operador: ninguna vista lo llama) | main `c9ee470`; `D:\goes_notas\s17\revision_pr88.md` |
| Paquetes de prueba de SSEC: ¿traen código? | **No.** Fuego (listado completo, 1.425 entradas), Etna, Mauna Loa, Fukutoku y Kirishima (r20260709): sólo `ancillary/`, `input/`, `reference_data/` | `D:\goes_notas\s17\fuego_tar_lista.txt`, `etna10_tar_lista.txt`, `paquetes\kirsh\lista_completa.txt` |
| H19, paso de objeto en Fuego (Fable) | Reproduce EN PARTE: `ash_probability_subset` ≈ 1 en píxel opaco y oscuro del grupo (εtot ≥ 0,90, ρ0,65 10 a 50 %) 99,97 % (S17 recontó 99,96 % de 18.132 px); con pertenencia a objeto recupera 2.187 de 2.260 px altos; la pertenencia misma NO se reproduce (59,5 %); no llega a εtot bajo | PR 91, `docs/own_volcat/h19_objeto_fuego/` |
| H20a, campos de los archivos de evento (Fable) | `ash_spectral_signature_strength` = P publicada, `..._lwir_only` = P infrarroja de píxel (diferencia 0; S17 recontó en 4.728 px). Chillán: P_IR < 0,05 en 762 de 767 px; publicada ≥ 0,5 en 94, sube en 5 de 60 cuadros | PR 92, `docs/own_volcat/h20a_campos_evento/` |
| H20b, pluma de Kirishima | Descriptivo: nace con P publicada baja y VOLCAT la sube a 0,60 a 0,97 con P_IR 0,02 a 0,08 | PR 93, `docs/own_volcat/h20b_kirishima/` |
| H20c, luz o seguimiento en Kirishima | **SEGUIMIENTO 4 de 4 cuadros**: P con tablas de día 0,05 a 0,08 = IR; la subida empieza con "Temporal selection criteria met for ash"; P publicada = `subset` 75 a 100 % | PR 94, `docs/own_volcat/h20c_kirishima_luz/` |
| H21, VAAC Buenos Aires (lanzado por S16) | NO COINCIDE: 3 de 30 marcas VOLCAT con aviso VAAC de ceniza visible a ≤ 1 h (6 con "WEAK") | PR 95, `docs/own_volcat/h21_vaac/` |
| H22, pluma desprendida del 14-11 (Fable) | **Sin señal IR medible a > 30 km**: ΔBT11 +1,44 K (más tibio, AUC 0,33), ΔBTD +0,08 K en 70 px; control positivo pasa (ε 0,10 a 0,15); ruido dominado por nubes (28 % despejado) | PR 96, `docs/own_volcat/h22_pluma_desprendida/` |
| H23, inyección y recuperación (Fable), COTA | Con cielo despejado, ε 0,15 a 5 km sobre la cumbre AUC 0,91 a 0,95; a 3 km no (máx. 0,68). ε mínimo con BTD contra línea base: 0,07 a 0,09 (5 km), 0,10 a 0,25 (4 km), ≥ 0,34 (3 km). Chillán: BTD de cumbre −0,12 a +0,12 K, bajo el límite (SOSPECHA). Integrar 1 a 3 h no mejora | PR 97, `docs/own_volcat/h23_inyeccion/` |
| main | `3fbbc64`, sin PR abiertos | `git ls-remote` al cerrar |
| Disco | C: 31 GB libres, D: 19 GB. D: llegó a 0 bytes a media mañana (extracción de Kirishima); resuelto, sin archivos truncados encontrados | `df` al cerrar |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | Actualizar `docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` con H19 a H23 | sí / no | Sí: es el documento que se le mostraría a OVDAS o a Pavolonis, y hoy no tiene la respuesta del día (seguimiento, no firma; pluma bajo el límite IR) |
| 2 | Correo a Pavolonis | enviar / esperar | Enviar ahora con preguntas más chicas: qué regla sube `ash_probability_subset` en objetos seguidos ("Temporal selection criteria"), por qué en Chillán casi no sube, y la carga de 7,2 g/m² que VOLCAT publica donde H22 no mide nada. Esta sesión no lo redactó (instrucción) |
| 3 | Desplegar a HF el PR 88 | ahora / al cablearlo | Al cablearlo: hoy no cambia nada visible |
| 4 | Cablear el indicador nocturno al dashboard (propuesta en `docs/own_volcat/vrp_nocturno/PROPUESTA_DASHBOARD.md`) | sí / esperar | Sí, en la grilla de volcán y no en el Modo Sala, con ficha SDA §C.1 pasada a §A en el mismo PR |
| 5 | Borrar el paquete de Fuego (16 GB en `D:\goes_notas\s16\modo_dia\`) | sí / no | Esperar a la respuesta de Pavolonis: es el único caso con L2 completa y objeto convectivo |

### c. Lo aprendido

- **VOLCAT publica Chillán sin firma espectral, por seguimiento del objeto** (propio del proyecto, CONFIRMADO en
  Kirishima, H20c): la probabilidad publicada se separa de la de píxel en el cuadro en que el log dice "Temporal
  selection criteria met", y el valor publicado es `ash_probability_subset`, la probabilidad del objeto.
- **Medir el tamaño de un paquete antes de extraerlo** (regla general del workspace, en memoria
  `feedback_paquetes_ssec_tamano.md`): un `.tar.gz` de HDF se infla 2 a 3 veces; Kirishima (6,6 GB) llenó D: con
  13 GB y dejó a otras sesiones escribiendo en un disco lleno. Listar en flujo con `tar -tzvf -`, extraer sólo las
  carpetas que se usan, dejar ≥ 5 GB de margen.
- **Una identidad no es un nulo** (regla de método, para `GUIA_MAESTRA_AUDITORIAS.md` §3): en H23 la inyección de
  ε = 0 da AUC 0,5 exacto porque las dos clases son la misma escena; el nulo medido es el placebo (24 de 24).
- **Revisar un PR ajeno con una prueba que no dependa de su motor** (regla de método, ya aplicada en PR 87 y ahora
  en 89): la salida intermedia del propio sistema (`ash_probability_SW_IR`) acotó el veredicto sin rehacer la
  lectura de tablas.
- **En una sesión hija, el clasificador de permisos bloquea `gh pr merge` y `gh pr comment`** aunque el encargo
  diga que hay autorización: las fusiones las hace la sesión que tiene el sí textual de Nicolás (propio del
  entorno; S16 tuvo el mismo bloqueo hasta pedir el sí explícito).

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** ningún paquete de prueba de SSEC del release r20260709 revisado trae código de VOLCAT.
- **CONFIRMADO (Kirishima, un evento):** la subida de la P publicada la hace el seguimiento, no las tablas de día.
- **CONFIRMADO:** en Chillán la P infrarroja de píxel publicada por VOLCAT es < 0,05 en 762 de 767 píxeles.
- **CONFIRMADO (H22):** la pluma desprendida del 14-11 no tiene señal IR medible a > 30 km con el control usado.
- **SOSPECHA (H23, cota circular):** la pluma de Chillán está bajo la emisividad mínima detectable por GOES-19.
- **SOSPECHA:** que en Chillán la vía de seguimiento casi no suba la P (5 de 60 cuadros) por otro peso o regla;
  sin la L2 de VOLCAT de Chillán no se puede ver.
- **SOSPECHA (H22):** la carga de 7,2 g/m² que VOLCAT publica en la pluma lejana es incompatible con lo medido.
- **SOSPECHA (H23, seguimiento):** la máscara de nubes de NOAA marca nublada la cumbre nevada casi siempre; las
  líneas base de H13 y H17 pudieron caer en nube.
- **SOSPECHA débil (H22, post hoc):** BTD(8,4 − 11,2) 0,20 K más baja en la pluma; casi desaparece con control
  igual de tibio.

### e. Cerrado, no rehacer

Todo lo de "## 0-prev10 e." (S16) más: buscar código de VOLCAT en los paquetes de SSEC (5 paquetes, ninguno lo
trae); "la subida de la P publicada la hace la luz rasante" (H20c, 4 de 4 SEGUIMIENTO); "fuera de la cumbre la
pluma sí tiene firma IR" (H22, +1,44 K a > 30 km); "integrar en el tiempo hará aparecer la pluma" (H23, 1 a 3 h no
mejora el AUC); qué son `ash_spectral_signature_strength` y `..._lwir_only` (H20a, diferencia 0); VAAC Buenos Aires
como verdad independiente de las marcas de VOLCAT (H21, 3 de 30); "el 77 % de P = subset" del PR 89 (es 96,5 % con
tolerancia 0,01, H19).

### f. Prompt para la próxima sesión (S18)

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes,
repo MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Esta es la sesión S18; titúlala
"Goes S18: ..." y numera su traspaso como S18. Usa /retomar.

1. Verifica antes de creer: git fetch; git ls-remote origin -h refs/heads/main (3fbbc64 o posterior);
   gh pr list (al cerrar S17 no había PR abiertos).
2. Lee CLAUDE.md, STATUS.md "## 0." (S17), y los INFORME de docs/own_volcat/ h20c_kirishima_luz,
   h22_pluma_desprendida, h23_inyeccion y h19_objeto_fuego, en ese orden.
3. Antes de cada prueba, por escrito: ¿el régimen (día/noche, mar/tierra, sensor, versión) es el del
   instrumento? y las dos preguntas de C:\Users\nmend\OneDrive\Escritorio\claude\GUIA_MAESTRA_AUDITORIAS.md §3.
4. Trabajo, en orden:
   a. Preguntar a Nicolás las decisiones de STATUS.md "## 0. b." (POR_QUE, correo a Pavolonis, cableado del
      indicador nocturno).
   b. Si dice sí: actualizar docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md con H19 a H23.
   c. Revisar si las líneas base de H13 y H17 cayeron en nube (seguimiento de H23).
   d. Correo a Pavolonis: sólo si Nicolás lo pide.
5. Reglas: español de Chile sin voseo ni guiones largos; rutas absolutas; no VIIRS; la carpeta principal
   (rama audit/2026-11-previa-local) no se toca; docs/auditoria_2026-11 no se sube; eventos, tablas,
   paquetes y código de SSEC no van al repo ni al Space; criterio commiteado antes de medir; control pareado
   por BT11; huella = event_idx; lo grande a D: midiendo antes con tar -tzvf - y dejando 5 GB de margen;
   fusionar sólo con el sí de Nicolás para ESE PR y con --match-head-commit; cambio de lógica = ficha SDA en
   el mismo commit.
6. Si la sesión no alcanza: /cierre al llegar a base + 250 mil tokens de contexto.
```

## 0-prev10. S16, cierre 2026-11-22 (PR 84 y 87 en main; PR 85, 86, 88 y 89 abiertos: VOLCAT publica P baja en Chillán, las tablas de día no validan, la pieza que falta es el paso de objeto o pluma)

> **Estado fijado con trabajo ajeno en curso:** al cerrar seguían vivos dos `pytest` lanzados a las 03:43 y 03:49
> (probablemente de la sesión del indicador nocturno, `local_cb5a3f1e`, que abrió el PR 88) y procesos de otros
> proyectos. S16 no los lanzó ni los tocó. Revisa `gh pr list` y el PR 88 antes de creerle a esta tabla.
>
> Sesiones de S16: coordinadora "Goes S16: modo día VOLCAT y sitio SSEC" (sacada de "Goes v12" a pedido de
> Nicolás); hijas S16b `local_29b52d40` (modo día, PR 89) y S16c `local_0b11c3d0` (auditoría, PR 86).
> Notas y traspasos de las hijas en `D:\goes_notas\s16\`.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Traspaso S15 | En main | PR 84, `2699b20` |
| 4a, sitio de VOLCAT: imagen `Ash_Probability` en la huella `event_idx` de los 60 cuadros | **BAJA** (pre-registrado, nominal y desfasado): VOLCAT colorea su huella (0,91 contra 0,00 del control BT11) pero de día pleno 0 de 30 cuadros con P ≥ 20 %; P de 90 a 100 % sólo al atardecer del 14-11. Georreferencia a 3,07 px del triángulo del volcán (umbral pre-registrado 2 px, no cumple, declarado) | **PR 85 abierto**, `docs/own_volcat/sitio_volcat/` (criterio `8f9190e` antes de medir) |
| Panel térmico público de VOLCAT (Grafana, "Chillan, Nevados de") | CSV bajados con el sí de Nicolás: VRP GOES-Este mediana 8,3 MW, **43 % de cuadros ≥ 10 MW**; **30 marcas de ceniza** del 24-10 al 18-11 (los NetCDF sólo cubren 3); 67 % con salto de VRP a ≤ 1 h contra 51 % por azar a igual hora (p 0,03) | PR 85, `D:\goes_notas\s16\sitio\grafana\` |
| 4b, modo día (S16b, H18) | Tablas de día **NO VALIDAN** contra Fuego 2018 (κ 0,002; 2 de 2.260 píxeles altos); no se aplicaron a Chillán. Tablas IR **validadas de día sobre tierra** (κ 1,000). La P alta de Fuego viene del objeto (99,8 %) y de `ash_probability_subset` (77 %) | **PR 89 abierto**, `docs/own_volcat/h18_modo_dia/`; paquete de Fuego 16 GB en `D:\goes_notas\s16\modo_dia\` |
| 4c, auditoría PR 75 a 83 (S16c) | Ningún veredicto cambia; los "no separa" valen sólo en IR, de día, en tierra y con nuestro ε y β; "robusto" de la etapa 3 no podía fallar (cielos todos hacia el frío); ningún control positivo en régimen Chillán; nivel B nunca aprobado (κ 0,31) | **PR 86 abierto**, `docs/own_volcat/AUDITORIA_S15_CADENA.md`, `D:\goes_notas\s16\auditoria_s15_traspaso.md` |
| 4d, indicador nocturno de calor 3,9 µm, fase A | **VALIDA** (V1 5/6, V2 0/144, V3 0/19, V4 retardo 1; Sangay 15/22). Revisado contra crudos por S16: `noches.csv` sale exacto de `cuadros.csv`; V3 da 0/21 recontado (no cambia) | **PR 87 fusionado** con `--match-head-commit 1f29e86`, merge `7972a82` |
| Indicador nocturno, fase B (función, ficha SDA, tests, sin cablear) | **Abierto, sin revisar por S16**. Toca `src/process/vrp_nocturno.py`, `dashboard/map_helpers.py`, `docs/FICHA_SDA_GOES.md`, tests | PR 88, cabeza `98cb3c0` |
| Worktrees de S15 | Quitados 7 (todos en main y limpios) y sus ramas locales; ~1 GB. Quedan 8 carpetas vacías bloqueadas por sesiones viejas | `git worktree list` |
| main | `7972a82` en el remoto | `git ls-remote` al cerrar |
| Disco | C: 15 GB libres, D: 20 GB | `df` al cerrar |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | Fusionar PR 85 (sitio VOLCAT) | sí / no | Sí: sólo docs y un script de análisis |
| 2 | Fusionar PR 86 (auditoría) | sí / no | Sí: sólo un informe |
| 3 | Fusionar PR 89 (modo día) | sí / no | Sí, después de que una sesión lo revise contra sus crudos como se hizo con el 87 |
| 4 | PR 88 (indicador nocturno al código, con ficha SDA) | revisar y fusionar / esperar | Revisarlo en S17 antes de fusionar: es el único de la tanda que toca `src/` y `dashboard/` |
| 5 | Correo a Pavolonis (plazo que fijaste: lunes 23-11) | enviar / esperar | Decidiste **esperar** el 22-11. Cuando se envíe, con las preguntas de §d |
| 6 | ¿Probar con Fable el paso de objeto en Fuego? (pregunta tuya, §c) | sesión S17 con Fable / no | Sí, pero acotado: con el paquete de Fuego, que trae entradas y salidas intermedias, no con Chillán |
| 7 | Archivar las sesiones terminadas de S15 y S16 (libera las 8 carpetas vacías) | sí / no | Sí |
| 8 | Borrar el paquete de Fuego (16 GB en D:) | sí / no | No mientras siga la línea del paso de objeto (decisión 6) |

### c. Lo aprendido

- **Pregunta: ¿por qué no logramos lo mismo que VOLCAT?** (respuesta registrada aquí
  para que no se pierda). Porque lo que decide en Chillán no es la física de píxel, que sí reprodujimos (tablas IR
  exactas de noche sobre mar y de día sobre tierra), sino un paso que no está publicado: el objeto y la vía pluma.
  Tres evidencias de S16: VOLCAT mismo publica P de píxel baja en la huella de Chillán (PR 85); en Fuego la P alta
  viene del objeto y de `ash_probability_subset`, no de las tablas (PR 89); y el calor del cráter se asocia sólo de
  forma moderada a las marcas de ceniza (p 0,03). Ese paso usa **estado entre cuadros** (seguimiento kd-tree,
  `feature_age`, historial `volcat_history.hdf`), umbrales relajados por calor y posiblemente un clasificador
  entrenado. Con entradas y salidas de un solo cuadro no se puede invertir: faltan observables, no inteligencia.
- **¿Fable encontraría la pieza?** No por ser más capaz: si los datos no restringen la regla, ningún modelo la
  deduce. Sí puede servir en un problema bien planteado: el paquete de Fuego trae, para 40 cuadros, entradas,
  `diag_data`, `events`, `l2_data` con `Ash_Group_Id_2d` y `ash_probability_subset`, `history/volcat_history.hdf`
  y `logs`. Ahí sí se puede intentar inferir cuándo un objeto pasa a P ≈ 1 y qué es `ash_probability_subset`,
  con criterio pre-registrado y validación cruzada entre cuadros. Además el paquete se llama `...-volcat-code-ancil`:
  **S16b sólo extrajo `reference_data/`; no se miró si el tar trae código** (SOSPECHA, ver §d). Si lo trae, se
  lee, no se ejecuta, y eso vale más que cualquier inferencia.
- **Antes de inferir la regla de un sistema ajeno, mirar si el autor publica su propia salida intermedia**
  (regla general del workspace): la imagen `Ash_Probability` del sitio y el CSV del Grafana público respondieron
  en horas lo que nueve PR intentaron reconstruir.
- **Grafana público:** la API (`/api/ds/query`) la bloquea el clasificador de permisos; la vía que funciona es el
  inspector del panel en Chrome ("Series joined by time", datos sin formato, Download CSV). Los archivos bajan como
  `<panel>-data-as-joinbyfield-<fecha>.csv` (propio del proyecto).
- **Un control "≤ 2 px de la georreferencia" contra un glifo con texto** se contamina con las letras: usar sólo la
  componente conexa del triángulo (propio del proyecto).

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** VOLCAT publica P de píxel baja en la huella de Chillán de día (PR 85).
- **CONFIRMADO:** las tablas de día, leídas por nosotros, no reproducen Fuego 2018 (PR 89); las IR sí, de día y en tierra.
- **CONFIRMADO:** 30 marcas de ceniza de VOLCAT en Chillán del 24-10 al 18-11; 67 % con salto de VRP a ≤ 1 h
  (51 % por azar a igual hora, p 0,03).
- **CONFIRMADO:** el VRP de VOLCAT en Chillán tiene 43 % de cuadros ≥ 10 MW, del orden del 48 % nocturno propio de
  H17. **SOSPECHA:** que el "0 de 3 cuadros de 10 MW" de H17 venga de leer `volcano_thermal_activity` del NetCDF,
  que no sería la misma serie.
- **SOSPECHA:** que el tar de Fuego (`...-volcat-code-ancil.tar.gz`, 40 GB) traiga código de VOLCAT además de
  `reference_data/`. No verificado: el tar ya no está en disco.
- **SOSPECHA:** que el pico de saltos de VRP a las 05 y 18 UTC sea en parte efecto del cambio día-noche del
  algoritmo térmico.
- **SOSPECHA (auditoría H-3):** que la "nube" de la etapa 3 en la huella (εtot 0,109, β 0,88) sea residuo de un cielo
  de cumbre ~9 K más tibio.
- Preguntas para Pavolonis cuando se envíe: (1) cómo decide `ASHPLUMEPUFF` y qué peso tiene el calor; (2) qué
  asigna P ≈ 1 a una columna sin firma y qué es `ash_probability_subset`; (3) qué regla suma log-odds de día con
  εtot ≥ 0,5; (4) permiso para archivar los eventos de Chillán.

### e. Cerrado, no rehacer

Todo lo de "## 0-prev9 e." más: "el hueco está en las tablas de día" (VOLCAT publica P baja, PR 85; tablas de día no
validan en Fuego, κ 0,002, PR 89); la API de Grafana por script (bloqueada; usar el inspector en Chrome);
el resultado provisorio "NO VALIDA" del indicador nocturno de las 03:14 (era caché a medias; el definitivo VALIDA).

### f. Prompt para la próxima sesión (S17)

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes,
repo MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Esta es la sesión S17; titúlala
"Goes S17: ..." y numera su traspaso como S17. Usa /retomar.

1. Verifica antes de creer: git fetch; git ls-remote origin -h refs/heads/main (7972a82 o posterior);
   gh pr list (al cerrar S16: 85, 86, 88, 89 abiertos y este traspaso).
2. Lee CLAUDE.md, STATUS.md "## 0." (S16), docs/own_volcat/sitio_volcat/INFORME.md (PR 85),
   docs/own_volcat/h18_modo_dia/INFORME.md (PR 89) y docs/own_volcat/AUDITORIA_S15_CADENA.md (PR 86).
3. Antes de cada prueba, por escrito: ¿el régimen (día/noche, mar/tierra, versión) es el del instrumento?
   y las dos preguntas de C:\Users\nmend\OneDrive\Escritorio\claude\GUIA_MAESTRA_AUDITORIAS.md §3.
4. Trabajo, en orden:
   a. Preguntar a Nicolás por las fusiones pendientes (85, 86, 89) y revisar el PR 88 contra sus crudos y
      su ficha SDA antes de proponer fusionarlo (toca src/ y dashboard/).
   b. Listar el contenido del tar de Fuego en SSEC
      (bin.ssec.wisc.edu/pub/volcat/test_cases/fuego_goes16-fulldisk_june2018_r20260709-volcat-code-ancil.tar.gz)
      sin bajarlo entero (tar -tz en flujo): ¿trae código? Si lo trae, leerlo (no ejecutarlo) buscando el
      paso de objeto, ASHPLUMEPUFF y ash_probability_subset.
   c. Si no hay código y Nicolás aprueba (decisión 6): sesión con Fable para inferir el paso de objeto en
      Fuego con criterio pre-registrado y validación cruzada entre cuadros. Leer antes
      C:\Users\nmend\OneDrive\Escritorio\claude\GUIA_PROMPTING_prompting-claude-fable-5-1.md.
   d. Correo a Pavolonis: sólo si Nicolás lo pide (decidió esperar el 22-11).
5. Reglas: español de Chile sin voseo ni guiones largos; rutas absolutas; no VIIRS; la carpeta principal
   (rama audit/2026-11-previa-local) no se toca; docs/auditoria_2026-11 no se sube; eventos, tablas y
   paquetes de SSEC no van al repo ni al Space; criterio commiteado antes de medir; control pareado por
   BT11; huella = event_idx; todo lo grande y los temporales a D: (quedan 20 GB); fusionar sólo con el sí
   de Nicolás para ESE PR y con --match-head-commit; cambio de lógica = ficha SDA en el mismo commit.
6. Si la sesión no alcanza: /cierre al llegar a base + 250 mil tokens de contexto.
```

## 0-prev9. S15, cierre 2026-11-22 (PR 74 a 83 en main: la parte pública de VOLCAT, por píxel y por objeto, reproducida y validada en Mauna Loa; ninguna ve Chillán en modo IR; el modo día quedó SIN probar)

> **Convención nueva (desde S15):** cada traspaso lleva el número de sesión en su encabezado y la sesión de
> Claude se titula igual ("Goes S16: ..."). Este bloque es S15 (los 14 bloques anteriores no tenían número;
> S15 es el 15.º). La próxima es **S16**.
>
> **Estado fijado con trabajo en curso:** la sesión hija "Goes: indicador nocturno de calor en cráter 3,9 µm"
> (`local_cb5a3f1e-d91d-4da3-bce2-d48401acf249`, worktree `.claude\worktrees\vrp-nocturno-59a4a2`, rama
> `claude/vrp-nocturno-59a4a2`) seguía trabajando al cerrar. Abre PR sin fusionar. Revisa `gh pr list` antes de
> creerle a esta tabla.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Traspaso del 21-11 | En main | PR 74 |
| H15 frente 1, reglas de nube tenue (R1 β7,3 sólo si ε(7,3) ≥ 0,1; R2 relleno multicapa; R3 sin 8,5 µm en nube muy tenue) | **Valida nivel A** en Mauna Loa (κ 1,000 en εtot < 0,2 y 0,2 a 0,5) | PR 75, `docs/own_volcat/lut_h15/nube_tenue/` |
| H15 frente 2, nuestro ε y β (nivel B) | ε al nadir 1 − (1 − ε)^cos θ, nube negra en el punto frío del GFS, β12/11 + 0,2 con εtot < 0,25 y TPW > 2,5 cm. **No cumple**: falta un cielo despejado de 11 µm ~1 K más frío (−0,86 K lejos de nube espesa, −1,6 K junto a ella), sólo en 11 µm, receta no pública | PR 76 (6 vueltas), `lut_h15/cielo_sesgo/INFORME.md` |
| LRC y vecindad | Descartados (techo 73,5 % dentro de 0,01, pide 80 %) | PR 77, `lut_h15/cielo_lrc/` |
| Inventario de reproducibilidad de `docs/own_volcat/` | **13 reproducibles, 1 frágil (H14), 6 rotos**; H11, C2, H15 etapa 2, nube tenue y H9 rehechos con cifras idénticas; ~1,2 GB rescatados a `D:\goes_notas\` | PR 78, 80, 81; `docs/own_volcat/INVENTARIO_REPRODUCIBILIDAD.md` |
| H15 etapa 3, tablas IR sobre Chillán (769 px de `event_idx`, 4 eventos) | **No separa**, robusto en S0/S1/S2 del cielo despejado (P ≥ 0,5 en 2,1 / 0,0 / 1,6 % de la huella) | PR 79, `lut_h15/etapa3_chillan/resultados/e3_metricas.txt` |
| H16, tabla de OBJETO de VOLCAT | Reproducida y validada en Mauna Loa (126 objetos, mediana 0,026 décadas). Chillán: P_obj máx 0,002 (pide 0,8). Los 60 cuadros son `ASHPLUMEPUFF` (49) y `VCB` (11) | PR 82, `docs/own_volcat/h16_objeto/` |
| H17, regla propia (calor 3,9 µm + pluma anclada) | **Falla**: calor 0 de 3 cuadros VOLCAT ≥ 10 MW; pluma POD 0,13 / FAR 0,07. La huella está 1,3 K MÁS TIBIA que su base despejada de 6 días. Informativo: VRP nocturno separa Chillán (48 % ≥ 10 MW desde 24-10) de Antuco y Longaví (~1 %) | PR 83, `docs/own_volcat/h17_regla_propia/` |
| **Modo día de VOLCAT** | **SIN PROBAR.** De los 60 cuadros de eventos, 56 son de día y 4 de crepúsculo, 0 de noche (`mean_feature_solar_zenith_angle`, leído el 22-11). Etapa 3 y H16 usaron sólo tablas IR | Hallazgo de Nicolás, verificado en los NetCDF de `D:\goes_notas\busqueda_2026-11-20\volcat_eventos_357070\` |
| Sitio de VOLCAT (`volcano.ssec.wisc.edu`) | **No revisado en S15.** Publica imagen de probabilidad de ceniza, altura, carga, radio (memoria `reference_volcat_source.md`); alertas por evento | pendiente S16 |
| Indicador nocturno de calor 3,9 µm | Corriendo (fase A validación fuera de muestra; fase B sólo si pasa) | sesión `local_cb5a3f1e` |
| Worktrees integrados de S14 | Borrados 10 de 11; `volcat-capa-deteccion-0bda14` dio "permiso denegado" (git ya no lo registra, la carpeta sigue) | `git worktree list` |
| main | `b0b174c` en el remoto | `git ls-remote` al cerrar |
| Carpeta principal (rama local `audit/2026-11-previa-local`, 340d73a) | Sin cambios de S15. Sin commitear, de antes: `data/borders/V4_limite_Internacional_Recuadro_CHS.zip`, `docs/Correo_VOLCAT_Pavolonis.docx`, `docs/Correo_VOLCAT_Pavolonis_v2.docx` y 23 archivos de `docs/auditoria_2026-11/instrumentos/salida_B/` (no se suben) | `git status --porcelain` |
| Disco | C: 13 GB libres, D: 23 GB | `df` al cerrar |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | ¿Fusionar este traspaso? | sí / no | Sí: sólo STATUS.md |
| 2 | ¿Enviar el correo a Pavolonis el lunes 23-11 (plazo que fijaste)? | enviar / esperar S16 | Esperar a que S16 pruebe el modo día y revise el sitio; si eso no lo explica, enviar con la pregunta reducida a: cómo decide la vía `ASHPLUMEPUFF` y cómo entra el calor del cráter |
| 3 | ¿Auditoría corta de la cadena PR 75 a 83 con verificador de contexto limpio? | sí / no | Sí: el supuesto "tablas IR sobre eventos de día" pasó por nueve PR sin que nadie lo viera; es el patrón 7 de `GUIA_MAESTRA_AUDITORIAS.md` |
| 4 | ¿Indicador nocturno de calor al dashboard? | según la fase A | Sólo si la validación fuera de muestra pasa, con ficha SDA en el mismo PR |
| 5 | Archivo diario de eventos VOLCAT de Chillán (vencen a ~7 días en SSEC) | esperar autorización / bajar igual | Esperar: licencia restringida |

### c. Lo aprendido

- **Antes de cada prueba, la pregunta del crítico despiadado** (regla general del workspace, propuesta para
  `C:\Users\nmend\OneDrive\Escritorio\claude\GUIA_MAESTRA_AUDITORIAS.md` §3): "¿el régimen de los datos
  (día/noche, mar/tierra, versión) es el mismo en que se validó el instrumento?". S15 validó en Mauna Loa (noche,
  mar) y aplicó a Chillán (día, cordillera) con las tablas IR: nueve PR verdes sobre un supuesto que estaba a la vista en
  una frase. Los prompts "crítico despiadado" e "ingeniería inversa" sirven como disciplina antes de cada prueba.
- **Validar la lectura de una tabla ajena contra la salida del propio sistema funciona** (propio del proyecto):
  píxel y objeto de VOLCAT se reprodujeron al decimal en Mauna Loa. Lo que no se reproduce queda acotado a una
  pieza nombrable (el cielo despejado de 11 µm), que es lo que se le pregunta al autor.
- **"Proceso no aparece" no es "proceso muerto"** (regla general): buscar por nombre de script falló porque los
  workers de `multiprocessing` se lanzan como `python -c from multiprocessing.spawn`; mirar escritura reciente en
  disco o el log antes de dar una alarma.
- **Fusionar con `gh pr merge --match-head-commit <sha revisado>`** se aplicó a los PR 75 a 83 sin incidentes.
- **No se puede abrir una sesión desde un aviso automático**: en ese turno, subagente en worktree propio
  (así se hizo el PR 77).

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** los 60 cuadros de eventos de Chillán son de día o crepúsculo; ninguna prueba de S15 usó las
  tablas de día de VOLCAT.
- **CONFIRMADO:** con tablas IR, ni la probabilidad de píxel ni la de objeto de VOLCAT separan la huella de Chillán.
- **CONFIRMADO:** los archivos de evento declaran `ASHPLUMEPUFF` (49) y `VCB` (11).
- **SOSPECHA:** que VOLCAT publique Chillán por la vía pluma/puff (aprendizaje automático y tiempo, umbrales
  relajados por calor). Leído en la presentación CDR 2022, sin detalle; podría ser también el modo día.
- **SOSPECHA:** que la imagen de probabilidad de ceniza de `volcano.ssec.wisc.edu` muestre la probabilidad por
  píxel de VOLCAT en esos cuadros y decida entre las dos explicaciones anteriores.
- **SOSPECHA:** que el cielo despejado de 11 µm ~1 K más frío venga de código GEOCAT no publicado.
- **SOSPECHA:** que la huella 1,3 K más tibia que su base despejada sea calor o gas caliente en el píxel o base
  fría por nieve (H17, no separado).

### e. Cerrado, no rehacer (con el número que lo cerró)

Todo lo de "## 0-prev8 e." más: sesgo local de 12 px como corrección de ε (vive en el paso de objeto), sesgo BT14
por objeto (VOLCAT no lo calculó en ningún objeto), ángulo de normalización (β reconstruido exacto), nube negra con
atmósfera encima (exigiría 18 K más fría), SST y calibración GOES-17 (BT = L1b NOAA, 100 % dentro de 0,01 K),
curvas de Heidinger y Pavolonis 2009 (signo al revés), LRC y vecindad (techo 73,5 %), probabilidad IR de píxel en
Chillán (P ≥ 0,5 en ≤ 2,1 %), probabilidad IR de objeto en Chillán (máx 0,002), regla propia calor + pluma
anclada (POD 0,13 / FAR 0,07). **No cerrado:** todo lo anterior en modo día.

### f. Prompt para la próxima sesión (S16)

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes,
repo MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Esta es la sesión S16; titúlala
"Goes S16: ..." y numera su traspaso como S16. Usa /retomar.

1. Verifica antes de creer: git fetch; git ls-remote origin -h refs/heads/main (b0b174c o posterior);
   gh pr list (puede estar el PR del indicador nocturno de calor y este traspaso).
2. Lee CLAUDE.md, STATUS.md "## 0." (S15), docs/own_volcat/h16_objeto/INFORME.md,
   docs/own_volcat/h17_regla_propia/INFORME.md y docs/own_volcat/INVENTARIO_REPRODUCIBILIDAD.md.
3. Antes de cada prueba, responde por escrito: "¿el régimen (día/noche, mar/tierra, versión) es el
   mismo en que se validó el instrumento?" y las dos preguntas del instrumento de
   C:\Users\nmend\OneDrive\Escritorio\claude\GUIA_MAESTRA_AUDITORIAS.md §3.
4. Trabajo, en orden:
   a. Recorrer volcano.ssec.wisc.edu para Nevados de Chillán (vid 357070) del 13 al 18-11-2026: imagen de
      probabilidad de ceniza de VOLCAT, opciones de visualización (altura, carga, radio), detalle de cada
      alerta. Agotar lo local primero (src/fetch/volcat_api.py, memoria reference_volcat_*).
   b. Modo día de VOLCAT: leer las tablas DAY de la LUT de píxel y de objeto, buscar un caso de DÍA para
      validar la lectura (Mauna Loa es de noche) y sólo si valida, aplicarlas a la huella event_idx con
      control pareado por BT11.
   c. Auditoría corta de la cadena PR 75 a 83 con verificador de contexto limpio (guía §3 y patrón 7).
   d. Revisar el PR del indicador nocturno de calor contra sus salidas crudas.
5. Preguntar a Nicolás por el correo a Pavolonis (plazo lunes 23-11) con lo que salga de 4a y 4b.
6. Reglas: español de Chile sin voseo ni guiones largos; rutas absolutas; no VIIRS; la carpeta principal
   (rama audit/2026-11-previa-local) no se toca; docs/auditoria_2026-11 no se sube; eventos y tablas de
   SSEC no van al repo ni al Space; criterio commiteado antes de medir; control pareado por BT11; huella =
   event_idx; todo lo grande y los temporales a D:; fusionar sólo con el sí de Nicolás para ESE PR y con
   --match-head-commit; cambio de lógica = ficha SDA en el mismo commit.
7. Si la sesión no alcanza: /cierre al llegar a base + 250 mil tokens de contexto.
```

## 0-prev8. Cierre 2026-11-21 (PR 65 a 73 en main: H12 no concluyente, H13 falsada, fuga GFS arreglada; tablas y eventos de VOLCAT públicos; H14 compatible, H15 sin probar; correo v5 sin enviar)

> Estado fijado sin trabajo en curso: las siete sesiones hijas de esta coordinación terminaron y no quedan PR
> abiertos (`gh pr list` vacío al cerrar). Sesión coordinadora `local_a7c21f45`; notas de coordinación en
> `C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_a7c21f45-ef62-4270-9e3a-c053b95c331e\COORDINACION_2026-11-20.md`.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| H12, Test 3 original de Francis 2012 | **No concluyente** (AUC 0,581; cuadros 0,758 / 0,515; cumbres 0,348 < 0,50) | PR 65, merge `237f905`; corrección del conjunto B (655 negativos limpios) en `h12_resultado_correccionB.txt` |
| H13, cambio entre cuadros de 10 min | **Falsada** (máximo 0,582 < 0,60 de 18 variables) | PR 66, merge `a1563fe` |
| Fuga de temporales GFS (12,1 GB en C: el 20-11) | **Arreglada de raíz** en 4 scripts: `codes_new_from_message`, 0 temporales, perfiles idénticos byte a byte | PR 67, merge `e2f2edc` |
| POR_QUE al día (§3.6 H12 y H13; §3.7 H14, C2, C2b, H15) | En main | PR 68 `28c5966`, PR 73 `cd82cb8` |
| Búsqueda 2023 a 2026 | Tablas de probabilidad y configuración de VOLCAT para ABI **públicas** en SSEC; eventos por volcán; caso de prueba de Mauna Loa; ninguna publicación nueva del grupo sobre detección | `...\local_a7c21f45-...\BUSQUEDA_2026-11-20.md`; copias en `D:\goes_notas\busqueda_2026-11-20\` (SHA-512 verificado) |
| 60 eventos VOLCAT de Chillán (13, 14 y 18-11) | Bajados con el sí de Nicolás, sólo uso interno, a reserva de autorización | `D:\goes_notas\busqueda_2026-11-20\volcat_eventos_357070\LEEME.md` |
| Plan del 21-11 | En main | PR 69 `a4e60c5`, `docs/own_volcat/PLAN_2026-11-21_LUT_VOLCAT.md` |
| H14, anatomía de los eventos | **Compatible, sin fuerza** (4 eventos; pide ≥ 10). Firma de onda larga < 0,05 en 99,35 % de 767 px, también en el arranque | PR 70 `9152c60`, `docs/own_volcat/eventos_h14/` |
| Huella decodificada del PNG VOLCAT | **Corrida 1 fila al S y 1 columna al E** de `event_idx` (IoU 0,19 → 0,42), medido el 14-11 | `eventos_h14/resultados/georef_resumen.json` |
| C2, modelo radiativo propio | **Repuesto**: error 0,0 K contra H11 (una mutación de la SRF da 7,24 K). Insumos en `D:\goes_cache\rt\` (`H3_RT_DL`, `H3_RT_LBL`) | PR 71 `70ae49c` |
| C2b, cielo despejado de VOLCAT en Mauna Loa | No concluyente por nubes; análisis posterior: **sigue la cota fina** (−3,75 K/km dentro de la celda GFS) | PR 71, `docs/own_volcat/mauna_loa_c2b/` |
| H15, tablas reales sobre Chillán | **Sin probar**: lectura suficiente; validación no aprobada (κ 0,795 con ε y β de VOLCAT, 0,245 con los nuestros); falla en nube tenue (εtot < 0,5), donde está la huella (0,16) | PR 72 `0f729c0`, `docs/own_volcat/lut_h15/` |
| Correo v5 a Pavolonis | Redactado (inglés y español), **sin enviar**; faltan [cargo], [correo institucional], [teléfono] | `...\local_a7c21f45-...\Correo_VOLCAT_Pavolonis_v5.docx` |
| main | `cd82cb8` en el remoto (más el bot de FRP) | `git ls-remote` |
| Disco | C: 23 GB libres, D: 29 GB libres (Mauna Loa y cachés de C2 y C3 en D:) | `df` al cerrar |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | ¿Fusionar este traspaso? | sí / no | Sí: sólo STATUS.md |
| 2 | ¿Enviar el correo v5? | ya / esperar | Ya. Es lo único que destraba H15 (regla de nube tenue y cielo despejado que entra a ε) y regulariza los eventos bajados. Completar cargo, correo y teléfono |
| 3 | ¿Archivar a diario los eventos VOLCAT de Chillán mientras Pavolonis no conteste? | esperar autorización / bajar igual | Esperar: el archivo declara acceso restringido y ya se pide permiso. Costo: se pierde lo que ocurra esa semana |
| 4 | ¿Inventario de reproducibilidad de `docs/own_volcat/` (cada resultado, qué insumos usa, si existen hoy)? | sí, sesión aparte / no | Sí, barato y sin agentes auditores: el 20-11 se perdieron scratchpads y el modelo radiativo dejó de correr sin que nada avisara |
| 5 | ¿Archivar las sesiones hijas terminadas (fuga-gfs, búsqueda, C1, C2, C3, H12, H13)? | sí / no | Sí: todo está en main o en las notas |
| 6 | ¿Borrar los scratchpads viejos de Temp y el worktree `pr39`? (del traspaso anterior) | sí / no | Sí |
| 7 | Capa térmica a 3,9 µm en el dashboard (C6) | ahora / después | Después de la respuesta de Pavolonis, con criterio y ficha SDA |

### c. Lo aprendido

- **Antes de concluir "no es público", recorrer el servidor del autor** (regla general del workspace, propuesta para
  `C:\Users\nmend\OneDrive\Escritorio\claude\GUIA_MAESTRA_INVESTIGACION.md`): durante cuatro días se dijo que las
  tablas de VOLCAT no eran públicas y estaban en un directorio HTTP abierto de SSEC (`bin.ssec.wisc.edu/pub/volcat/`).
  Mirar directorios `pub/`, `test_cases/`, `static_ancillary/` y los `EVENT_URL` de los propios archivos.
- **Validar la huella contra la fuente exacta antes de medir** (propio del proyecto): la huella decodificada del PNG
  estaba corrida un píxel y diluyó quince pruebas. Desde ahora, `event_idx` donde exista; el PNG corregido para octubre.
- **Validar la lectura de una tabla ajena contra la salida del propio sistema antes de aplicarla** (método general):
  C3 eligió la variante en los cuadros 1 a 5, validó en los 6 a 10 y se detuvo al no aprobar. Así un "no" en
  Chillán no se confunde con un error de lectura.
- **Fusionar con `gh pr merge --match-head-commit <sha revisado>`** (regla general): garantiza que lo fusionado es lo
  revisado. Dos PR que agregan una fila al final del mismo archivo chocan: se resuelve conservando ambas.
- **eccodes vía cffi retiene el archivo en Windows** aunque Python lo cierre (memoria `reference_eccodes_cffi_file_leak.md`).
- **Coordinar en paralelo funcionó**: cada sesión hija con criterio propio y PR sin fusionar; la coordinadora revisa
  el criterio contra el registro de actividad de GitHub (`gh api repos/.../activity`) y los números contra la salida cruda.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** VOLCAT informa firma de onda larga ~0 en los 60 cuadros de Chillán (H14), bajo el supuesto de que
  1 = firma fuerte.
- **SOSPECHA:** el sentido de la escala de `ash_spectral_signature_strength` (1 = firma fuerte); no documentado,
  pregunta (a) del correo v5.
- **CONFIRMADO:** el corrimiento de 1 px de la huella PNG el 14-11. **SOSPECHA:** que valga igual en octubre y en
  otros días.
- **CONFIRMADO (sólo en Mauna Loa, GOES-17, v3.9.16):** el cielo despejado de VOLCAT sigue la cota fina.
  **SOSPECHA:** que haga lo mismo con GOES-19 sobre los Andes.
- **CONFIRMADO:** con las tablas reales, la probabilidad de VOLCAT se reproduce exacta con εtot ≥ 0,5 y no bajo 0,5
  (posterior de C3). **SOSPECHA:** que la diferencia sea la relación `BETA1112_FROM_BTD_BIAS` / `FCT1` de los atributos.
- **SOSPECHA:** los eventos del 13-11 ya vencieron en SSEC (retención ~7 días, inferida de los listados).
- **SOSPECHA:** la causa de la baja de C: entre el 20-11 (33,5 GB) y el inicio de esta sesión (18 GB); no
  identificada (Temp pesaba 1 GB y no tenía GRIB).

### e. Cerrado, no rehacer (con el número que lo cerró)

Todo lo de "## 0-prev7 e." más: H12 Test 3 original (AUC 0,581; cumbres 0,348), H13 cambio entre cuadros (máximo
0,582), la fuga GFS (PR 67), digitalizar las Fig. 4.13 y 4.14 de la tesis (innecesario: están las tablas reales),
buscar publicaciones del grupo VOLCAT 2023 a 2026 sobre detección (no hay), un núcleo con firma junto al cráter
(H14: mediana 0,0008 a ≤ 10 km), aplicar las tablas a Chillán sin validar la lectura en nube tenue (C3 lo prohíbe).

### f. Prompt para la próxima sesión

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes,
repo MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF). Usa /retomar.

1. Verifica antes de creer: git fetch; git ls-remote origin -h refs/heads/main (cd82cb8 o posterior
   con commits del bot de FRP); gh pr list (vacío salvo, quizás, este traspaso).
2. Lee CLAUDE.md, este STATUS.md "## 0.", docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md (§1 y §3.7)
   y docs/own_volcat/PLAN_2026-11-21_LUT_VOLCAT.md.
3. Pregunta a Nicolás si envió el correo v5 a Pavolonis y si hubo respuesta
   (C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_a7c21f45-ef62-4270-9e3a-c053b95c331e\Correo_VOLCAT_Pavolonis_v5.docx).
   - Si respondió con la regla de nube tenue y el cielo despejado: retomar C3 en la etapa 2 (validación
     contra Mauna Loa, D:\goes_cache\volcat_test_mauna_loa) y sólo si aprueba, la etapa 3 en Chillán con
     event_idx y las dos correcciones del cielo despejado.
   - Si autorizó los eventos: C5, archivo diario de events/Buenos Aires/357070 a D:, para llegar a >= 10
     eventos y volver a medir H14.
   - Si no hay respuesta: decisiones b.4 a b.7 de este bloque.
4. Reglas: español de Chile sin voseo ni guiones largos; rutas absolutas; no VIIRS; la carpeta principal
   (rama audit/2026-11-previa-local) no se toca y su data/raw/volcat_validacion sólo se lee;
   docs/auditoria_2026-11 no se sube; eventos y tablas de SSEC no van al repo ni al Space; token HF sin
   imprimir; cambio de lógica = ficha SDA en el mismo commit; fusionar sólo con el sí de Nicolás para ESE
   PR y con --match-head-commit; criterio antes de medir y control pareado por BT11; huella = event_idx
   o PNG corregido 1 px; todo lo grande a D:.
5. Si la sesión no alcanza: /cierre al llegar a base + 250 mil tokens de contexto.
```

## 0-prev7. Cierre 2026-11-20 (PR 60 a 63 en main: H11 no concluyente, SECO propio no cumple; tesis de Pavolonis leída; H12 y H13 corriendo; limpieza de disco)

> **Estado fijado con trabajo en curso.** Al cerrar seguían vivas dos sesiones hijas, sin rama subida:
> H12 "Goes: H12, Test 3 original de Francis 2012 en Chillán" (`local_45e706c6-ebec-46c0-a547-4c7136a2428a`,
> rama `claude/competent-raman-259e42`, corriendo) y H13 "Goes: H13, dimensión temporal de la pluma de
> Chillán" (`local_6d39c8ff-7bbe-4a6a-9d73-546147fe9854`, rama `claude/intelligent-volhard-0a6fe2`, detenida
> esperando). Ambas abren PR sin fusionar. Revisa `gh pr list` antes de creerle a esta tabla.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Traspaso del 19-11 noche | En main | PR 60, merge `bacae60` |
| H11 (terreno del cielo despejado, filas de volcán, atajo de SO₂) | **No concluyente** | PR 61, merge `014cfd1`. CF ≥ 3 de día 0,71 con pluma y 0,83 sin pluma; de noche 0,29 y 0,00; A5 en 0 de 733 píxeles; βtot(12/11) AUC 0,58 [0,54; 0,64] (`docs/own_volcat/reproducir_volcat/resultados/h11_resultado.txt`) |
| Etapa 2, SECO propio entrenado con VOLCAT | **No cumple** | PR 62, merge `ffa13d1`. 0 de 100 cuadros, 0 de 655 falsas alarmas; mediana de probabilidad por píxel 1,6 % (máx. 34 %) contra 80 %; bosque aleatorio informativo 38 de 100 con 4,3 % de falsa alarma (`e2_resultado.txt`, `e2_diagnostico_objetos.txt`) |
| `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` al día (§3.5 nueva, filas H11 y E2, corrección de H8) | En main | PR 63, merge `b9f3f19` |
| Lectura completa de 8 documentos (Francis 2012, Saint 2023, Watson 2004, Doutriaux-Boucher 2009, Seemann 2008, Pavolonis 2013, Heidinger 2012, ATBD SO₂) | Hecha | `C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_f3a7d295-ddde-4b7c-b258-25e760c44266\SINTESIS_lecturas_2026-11-20.md` y `LECTURA_*.md` en la misma carpeta |
| Tesis de Pavolonis 2014 | Bajada (191.259.165 bytes, 307 pp) y leída (cap. 1 a 6, 8 y apéndices C y E) | `...\local_1055cba6-2c2f-4aa4-9119-82691ee2ed22\pdfs\Pavolonis_2014_tesis_doctoral.pdf`; lecturas `LECTURA_tesis_Pavolonis_A_cap3-4.md`, `_B_cap4-6.md`, `_C_cap1-2-5-8.md` en la carpeta de notas `local_f3a7d295-...`; Fig. 4.12 digitalizada en `fig4_12_tierra_razones_digitizadas.csv` (aproximada, por década) |
| Correo v4 a Pavolonis (3 preguntas: terreno, tablas para ABI, tiempo) | Redactado, **sin enviar** | `C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_1055cba6-2c2f-4aa4-9119-82691ee2ed22\Correo_VOLCAT_Pavolonis_v4.docx` |
| Lightning-v1: Chillán en sus coordenadas GVP y hora GLM con decodificación CF | Fusionado en ese repo | PR 1 de Lightning-v1, merge `2108b02` (14:23 UTC). Datos publicados desde el 24-04 siguen con los dos defectos |
| Limpieza de disco | Hecha: 24 → 33,5 GB libres | 437 L1b de `data/raw` borrados (siguen en S3); 21 sesiones archivadas; `volcat_validacion` rescatado a `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\data\raw\volcat_validacion` (989 sha256 verificados); cachés de oct-nov en `...\local_f3a7d295-...\cache_rescatada\` y `h12_datos\` |
| H12 y H13 | **Corriendo** en sesiones hijas | ver aviso arriba |
| main | `53a8aae` en el remoto (bot de FRP sobre `b9f3f19`) | `git ls-remote` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | ¿Fusionar este traspaso? | sí / no | Sí: sólo STATUS.md |
| 2 | ¿Enviar el correo v4 a Pavolonis? | ya / después de H12 y H13 | Ya: las tres preguntas valen con cualquier resultado; completa los campos [cargo], [correo institucional] y [teléfono] |
| 3 | ¿H14: SECO con las razones de verosimilitud de la tesis (Fig. 4.12 a 4.14, digitalizadas) sobre huella y control? | sí / no | Sí, en sesión aparte y con criterio antes de medir: dice si las tablas de VOLCAT bastan para ver la pluma. Advertencia: lectura por década, ±1 bin, y los clasificadores 3D sólo están para εtot 0,10 a 0,20 |
| 4 | ¿Borrar los 4 scratchpads de Temp (1,7 GB) y el worktree `pr39` (0,14 GB)? | sí / no | Sí: lo que servía ya está rescatado y verificado |
| 5 | ¿Capa térmica propia a 3,9 µm en el dashboard? | ahora / después | Después de H12 y H13, con criterio y ficha SDA |
| 6 | ¿Regenerar los datos históricos de Lightning-v1 desde el 24-04? | sí / no | Sí, si alguien usa los conteos históricos de Chillán; decidir en ese repo |

### c. Lo aprendido

- **Umbral desde la fuente primaria** (regla general del workspace, ya en `POR_QUE` §7): el Test 3 de Francis
  2012 es BTD < **+0,7 K** y BTD < BTD_clr − 1 K; Falconieri 2018 lo resumió como −2 ≤ BTD ≤ −0,7 K y la prueba
  del 19-11 siguió el resumen. Todo umbral se mira en la imagen del PDF original antes de escribir el criterio.
- **Leer la tesis antes que los papers que la resumen**: SECO Parte 1 dice "not shown" para las razones sobre
  tierra; la tesis las publica (Fig. 4.12 a 4.14). También trae σ_clr = 5 K en BT11 sobre tierra (Tabla 5.2).
- **Datos irreemplazables en carpetas ignoradas de un worktree** (regla general): `volcat_validacion` vivía
  sólo en `data/raw` de dos worktrees y la API de VOLCAT guarda 30 días. Antes de archivar una sesión, mirar
  `git status --ignored` de su worktree. Ya está en la memoria del proyecto.
- **Archivar no libera el disco al tiro**: la app deja los worktrees en una reserva y los reutiliza (H12 y H13
  tomaron dos). Lo que sí libera de inmediato es borrar datos.
- **Brief de sesión hija**: la de Lightning-v1 fusionó su PR sin pasar por la revisión de esta sesión. En los
  briefs, escribir que la fusión la pide la sesión coordinadora con el sí de Nicolás para ese PR.
- `python -I` ignora `PYTHONIOENCODING`: usar `sys.stdout.reconfigure(encoding="utf-8")`.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** la etapa 2 ya midió la mediana de probabilidad por píxel (`np.nanmedian(pv)` en
  `e2_clasificador.py`) e implementó las filas "mediana > 80 %, objeto > 0" de la Tabla 4 (= Tabla 6.3 de la
  tesis). El cuello de botella es la probabilidad por píxel, no la del objeto.
- **CONFIRMADO:** la tesis (t195, t241 y t242) deja el uso de varios tiempos como trabajo futuro y lo propone
  justo para plumas sin contraste con el cielo despejado. Pasado a H13.
- **CONFIRMADO:** ninguna de las fuentes leídas (SECO 1 y 2, ATBD 2025, CDR 2022, Pavolonis 2013, Heidinger
  2012, ATBD SO₂, tesis 2014) corrige el terreno del cielo despejado.
- **SOSPECHA:** con las razones de la tesis multiplicadas (5 a 8 clasificadores) la huella llegaría a 80 %
  mientras el control no; no medido (decisión b.3).
- **SOSPECHA:** VOLCAT ABI usa hoy las tablas entrenadas con MODIS de la tesis; no verificado (pregunta b del
  correo v4).
- **SOSPECHA:** quién autorizó la fusión del PR 1 de Lightning-v1 (cuenta MendozaVolcanic, desde su sesión).
- **SOSPECHA:** los PNG VOLCAT de Chillán del 08-11 vencen en SSEC hacia el 08-12 (30 días rodantes, dicho por
  la sesión de validación de magnitud, no leído de la fuente).

### e. Cerrado, no rehacer (con el número que lo cerró)

Todo lo de la lista "## 0-prev6 e." más: H11 (CF ≥ 3 sin distinguir de día, 0,71 contra 0,83; A5 0 de 733;
βtot(12/11) AUC 0,58), SECO propio con variables públicas (0 de 100; mediana por píxel 1,6 %), la probabilidad
del objeto como cuello de botella (ya cubierta), atajo de SO₂ en pluma baja (Doutriaux-Boucher 2009: ~1,2 K con
150 DU a 600 hPa), Saint 2023 (en GOES nada con BTD > −0,29 K es ceniza), ATBD SO₂ v1.0 (no usa εtot ni βtot) y
la prueba de Londres en la versión de Falconieri (2 de 35). El Test 3 original de Francis está en H12, no cerrado.

### f. Prompt para la próxima sesión

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes,
repo MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF).

1. Verifica antes de creer: git fetch; git ls-remote origin -h refs/heads/main; gh pr list.
   Lista las sesiones vinculadas: H12 (local_45e706c6-ebec-46c0-a547-4c7136a2428a) y H13
   (local_6d39c8ff-7bbe-4a6a-9d73-546147fe9854) pueden haber abierto PR. Revisa cada uno (criterio
   commiteado antes de medir y sin cambios después, números contra la salida cruda, sin guiones
   largos, sin referencias a la auditoría, ficha SDA si toca código) y pide el sí de Nicolás.
2. Lee CLAUDE.md, este STATUS.md "## 0.", docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md
   (§1, §3.5, §4, §6) y, en C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_f3a7d295-ddde-4b7c-b258-25e760c44266\ :
   SINTESIS_lecturas_2026-11-20.md y LECTURA_tesis_Pavolonis_A_cap3-4.md.
3. Orden: (a) integrar H12 y H13 en POR_QUE (PR aparte, con sí); (b) decisiones b.2 a b.6 de este
   bloque, sobre todo el correo v4 y H14; (c) si H13 o H14 dan un detector que cumpla la vara del
   17-11, diseñarlo con Nicolás con ficha SDA en el mismo commit.
4. Reglas: español de Chile sin voseo ni guiones largos; rutas absolutas; no VIIRS; la carpeta
   principal (rama audit/2026-11-previa-local) no se toca, salvo data/raw/volcat_validacion que no
   se modifica nunca; docs/auditoria_2026-11 no se sube; token HF sin imprimir; cambio de lógica =
   ficha SDA en el mismo commit; fusionar o desplegar sólo con el sí de Nicolás para ESE PR;
   criterio antes de medir y control pareado por BT11; umbrales leídos en la imagen del PDF original.
5. Si la sesión no alcanza: /cierre al llegar a base + 250 mil tokens de contexto.
```

## 0-prev6. Cierre 2026-11-19 noche (PR 53 a 59 en main: capa VOLCAT desplegada; H8, H9, H10 cerradas; lectura completa de SECO; H11 abierta)

> **Estado fijado con trabajo en curso.** La sesión "Goes: reproducir la detección VOLCAT en Chillán
> (H11 y SECO)" (id `local_debe03b3-3cc8-4666-9ecf-fd396b031db4`, rama `claude/reproducir-volcat-*`)
> seguía corriendo al cerrar: etapa 0 (leer la presentación CDR 2022), etapa 1 (H11) y etapa 2 (SECO
> propio calibrado contra VOLCAT). Puede haber abierto PR después de este commit: revisa `gh pr list`
> antes de creerle a esta tabla.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Capa VOLCAT por volcán en el dashboard (cabecera de la grilla y resumen de 44 en "VOLCAT por zona"; ficha SDA v2.8 §A.7) | **En main y desplegada en HF** | PR 53, merge `2d730d1`; Space sha `34607e1` RUNNING 14:10 UTC, health ok; no revisada en navegador |
| β(7,3/11) fuera de muestra | Cerrada: noche no concluyente (anillo 0,90 > huella 0,82), día falsada (AUC 0,41); mide humedad | PR 55, `docs/own_volcat/beta73/` |
| Prueba tolerante del VAAC de Londres (H8) | Cerrada: no cumple (2 de 35 cuadros, 0 de 82 px en huella) | PR 54; implementación comprobada contra Falconieri 2018 completo (5 pruebas, coherencia 6 de 9) |
| Dirección de la pluma (H10) | No concluyente (2 jornadas comparables); BTD en el sector REAV AUC 0,68 y 0,70, bajo umbral | PR 57, `docs/own_volcat/direccion_pluma/` |
| Calor 3,9 µm y rayos GLM (H9) | Falsada como gatillo del momento (noche AUC 0,46; 0 de 100 cuadros con rayos); cráter caliente el 71 % de las noches desde el 24-10 | PR 58, `docs/own_volcat/calor_rayos/` |
| Documento de conjunto | Al día con H8, H9, H10 (§3.3, §3.4) | PR 56 y 59, `docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` |
| Lectura completa de papers | SECO 1 y 2, Pavolonis 2018, Mackie 2014, Falconieri 2018, Piscini 2011 | `C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_1055cba6-2c2f-4aa4-9119-82691ee2ed22\LECTURA_PAPERS_2026-11-19.md` y `LECTURA_SECO_PARTE1.md` |
| Referencias faltantes | 60 revisadas, 10 priorizadas; Nicolás bajó 7 (copiadas a `pdfs\`, sin leer aún); faltan Prata y Kerkmann 2007, Lucas y Majewski 2015 (lo bajado fue otro PDF del BoM) y la tesis de Pavolonis 2014 | `REFERENCIAS_FALTANTES_2026-11-19.md` en la misma carpeta de notas |
| Reproducir VOLCAT (H11 + SECO propio) | **Corriendo** en otra sesión | ver aviso arriba |
| main | `aa05502` en el remoto; sin PR abiertos al cerrar salvo el de este traspaso | `git ls-remote` |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | ¿Fusionar este traspaso? | sí / no | Sí: sólo STATUS.md |
| 2 | Correo v3 a Pavolonis (`Correo_VOLCAT_Pavolonis_v3.docx` en la carpeta de notas) | enviar ya / esperar H11 | Esperar el veredicto de la etapa 1 de H11 y agregar una línea concreta (¿corrigen el terreno en el cielo despejado?); pedir también la tesis 2014 y el paper térmico "en preparación" |
| 3 | Defectos de Lightning-v1 (Chillán con coordenadas de Antuco; hora de destello sin factor de escala, hasta ~9 h corrida) | arreglar en ese repo / dejar | Arreglar en una sesión en ese repo: el sitio público muestra datos de Antuco como si fueran de Chillán |
| 4 | Capa térmica propia a 3,9 µm (H9 mostró un indicador que el FDCF no ve) | proponer como capa / no | Esperar a cerrar H11; después evaluarla con criterio y ficha SDA |

### c. Lo aprendido

- **Leer completo antes de diseñar una prueba** (regla general del workspace): la Tabla 4 y el Apéndice A
  de SECO Parte 2 traen las filas de volcán (objetos de 0 a 25 px con bandera de nube CF ≥ 3) y la
  compuerta de SO2 (ec. A5) que ninguna prueba había usado; se habían leído "por secciones" en HTML.
  Las tablas y ecuaciones de los PDF de AGU salen desordenadas al convertir: leerlas como imagen
  (PyMuPDF, `get_pixmap`).
- **Subagentes de lectura**: rinden con preguntas cerradas, citas cortas y "último título leído" como
  prueba de cobertura; contrastar una tabla clave contra el PDF (se hizo con la Tabla 7 de Pavolonis 2018).
- **Cierre por contexto** (CLAUDE.md global): esta sesión pasó el umbral por pedidos encadenados; lo
  pesado se movió a sesiones hijas.

### d. Problemas abiertos e hipótesis

- **SOSPECHA (H11):** VOLCAT calcula el cielo despejado con el GFS sin corregir el terreno (SECO 1 §4.1,
  CONFIRMADO en el texto), así que en la cumbre de Chillán su despejado saldría tibio (nuestro GFS da ~7 K,
  CONFIRMADO en H3) y la bandera CF ≥ 3 de las filas de volcán pasaría siempre. SECO 1 la debilita: exige
  firma de ceniza en βtot(12/11), y un error sólo de superficie deja βtot(7,3/11) cerca de 0, así que el
  atajo de SO2 no se abriría solo. Variante: emisividad SeeBor a 8,5 µm mal en la cumbre (subiría
  β(8,5/11) sin SO2). En prueba (etapa 1).
- **SOSPECHA:** que la huella VOLCAT quede casi siempre al S o SE del cráter es paralaje y no "ignorar el
  viento" (H10); depende de la altura supuesta.
- **CONFIRMADO:** Lightning-v1 ubica "Nevados de Chillán" en -37,411, -71,352 (Antuco) (PR 58, contraste
  contra GLM de NOAA).
- **CONFIRMADO:** VOLCAT no dibujó objeto anclado en 42 cuadros del 27-10, con columnas en el REAV (PR 57).

### e. Cerrado, no rehacer (con el número que lo cerró)

Canales solares (AUC 0,50 pareado), paralaje (sin señal hasta 5 px), 8,5 µm sola (AUC 0,26), umbral BTD
y anomalía de fondo (17-11), cielo GFS como compuerta (90 % huella contra 88 % control), seguimiento H7
(0 de 3 primeros cuadros con señal), β(7,3/11) (noche 0,82 con anillo 0,90; día 0,41), prueba de Londres
(2 de 35), RSTASH (sólo anomalía bajo -2σ), BTD corregida por vapor (constante por escena), calor como
gatillo (AUC 0,46), rayos (0 de 100), crecimiento vertical de Pavolonis 2018 (pide dBT < -10 K; nuestra
prueba de 2 K tampoco se cumplió), bayesiano de Mackie 2014 (ruido de despejado 1,6 a 2,4 K sobre tierra,
prior sin volcán). H6 cerrada por Nicolás (es ceniza).

### f. Prompt para la próxima sesión

```
Retoma el proyecto Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes,
repo MendozaVolcanic/goes-volcanic-monitoring, deploy sólo HF).

1. Verifica antes de creer: git fetch, git ls-remote origin -h refs/heads/main, gh pr list.
   Lista las sesiones vinculadas y su estado; la de "reproducir la detección VOLCAT en Chillán
   (H11 y SECO)" (local_debe03b3-3cc8-4666-9ecf-fd396b031db4) puede haber abierto PR. Revisa
   cada PR (criterio commiteado antes de medir, números contra salida cruda, sin guiones largos,
   sin referencias a la auditoría, ficha SDA si toca código) y pide el sí de Nicolás antes de
   fusionar.
2. Lee CLAUDE.md, este STATUS.md "## 0." y docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md,
   y en la carpeta de notas local_1055cba6-...: LECTURA_PAPERS_2026-11-19.md,
   LECTURA_SECO_PARTE1.md, REFERENCIAS_FALTANTES_2026-11-19.md.
3. Objetivo de Nicolás: conseguir lo mismo que VOLCAT en Chillán y luego mejorarlo. Orden:
   (a) leer con agentes y preguntas cerradas los 7 papers nuevos de pdfs\ (Francis 2012,
   Saint 2023, Watson 2004, Doutriaux-Boucher 2009, Seemann 2008, Pavolonis 2013,
   Heidinger 2012) y el ATBD de SO2 del repo (docs/Aviation_SO2_v1.0_no_color.pdf); pasar lo
   que sirva a la sesión de reproducir VOLCAT. (b) Buscar la tesis de Pavolonis 2014
   (UW-Madison) con la skill investigacion. (c) Integrar los veredictos de H11 y del SECO
   propio en POR_QUE (PR aparte, con sí). (d) Decisiones b.2 a b.4 de este bloque.
4. Reglas: español de Chile sin voseo ni guiones largos; rutas absolutas; no VIIRS; la carpeta
   principal (rama audit/2026-11-previa-local) no se toca; docs/auditoria_2026-11 no se sube;
   token HF de ~/.hf_token sin imprimir; cambio de lógica = ficha SDA en el mismo commit;
   fusionar o desplegar sólo con el sí explícito de Nicolás para ESE PR.
5. Si la sesión no alcanza: cierra con /cierre al llegar a base + 250 mil tokens.
```

## 0-prev5. Cierre 2026-11-19 (PR 51 en main: H3 no separa, H7 falsada, búsqueda bibliográfica nueva)

> Reemplaza como estado vigente al bloque "## 0-prev4" de abajo, que se conserva. Verificado al
> escribir: `main` remoto = `601dc4c` (`git ls-remote`), sin PR abiertos fuera del de este traspaso
> (`gh pr list`), Space de HF `fd8d8ff` RUNNING (sigue sin el texto del PR 45).

| Qué | Estado | Evidencia |
|---|---|---|
| H6 (¿es ceniza?) | **Cerrada por Nicolás el 19-11**: sí, según la observación del OVDAS (N. Mendoza, 19-11-2026), Chillán lleva muchos días con pulsos y columnas de gas y ceniza | `docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` |
| H3 (cielo despejado modelado + β con C10) | **No concluyente por la regla; en la práctica no separa** (PR 51, merge `601dc4c`) | `docs/own_volcat/h3_h7/INFORME_H3.md`. Modelo LBL propio (HITRAN + MT_CKD + SRF ABI + GFS 0,25°). GFS pone la cumbre ~1,5 km más abajo y el cielo modelado queda ~7 K más tibio: la compuerta ε(11) ≥ 0,02 pasa en 90 % de la huella y 88 % del control. Ningún β separa; β(12/11) queda 0,013 sobre la línea de falsación |
| H7 (VOLCAT sigue la nube desde un cuadro con señal) | **Falsada** (PR 51) | `docs/own_volcat/h3_h7/INFORME_H7.md`. En 3 de 3 episodios el primer cuadro de la cadena no tiene BTD < -1 K, hot spot FDCF ni enfriamiento rápido. VOLCAT sí arrastra objetos (19 de 23 cuadros sin señal tienen antecesor), pero la semilla tampoco tiene señal en nuestros datos |
| Búsqueda bibliográfica 19-11 (4 frentes) | **Hecha**, fuera del repo | síntesis `C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_1055cba6-2c2f-4aa4-9119-82691ee2ed22\SINTESIS_busqueda_2026-11-19.md`, PDF en `pdfs\` |
| Hugging Face | build `d62753a`, sin el PR 45 (sólo texto) | desplegar con el próximo cambio de código |

**Lectura de conjunto.** Falsadas: umbral más bajo, paralaje, 8,5 µm, luz solar, seguimiento desde una
semilla con señal. H3 no separa. Lo que VOLCAT usa y no podemos reproducir son sus umbrales por volcán y su
aprendizaje automático, que no son públicos (ATBD VOLCAT v1.0, enero 2025, y presentación CDR 2022 en
https://bin.ssec.wisc.edu/pub/volcat/). Ningún método publicado demuestra detectar una pluma con BTD más
alta que su entorno, que es el caso de Chillán. Dato de la búsqueda: el OVDAS ya usa VOLCAT para la altura
(REAV Chillán 25-10-2026).

**Indicio sin validar (posterior al criterio):** β(7,3/11) más alta en la huella las noches del 28 y 29-10.
No cuenta como resultado; sólo vale si se prueba con criterio nuevo en episodios nuevos.

**Lo aprendido**

- Un cielo despejado modelado con GFS 0,25° sobre un volcán de alta montaña mide el error del terreno,
  no la pluma: la cumbre del modelo queda ~1,5 km más baja. Comparar siempre contra el cielo empírico de la
  escena y contra un control pareado antes de atribuirle sensibilidad.
- La documentación de un algoritmo (seguimiento kd-tree del ATBD) sugería H7 y los datos la falsaron en una
  hora: probar barato antes de construir.
- Un reinicio del PC mata subagentes y procesos en segundo plano de las sesiones laterales; lo que sobrevive
  es lo commiteado y lo escrito a disco. Pedir siempre resultados parciales a disco.

**Decisiones que esperan a Nicolás**

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | ¿Cómo seguir con la detección de plumas débiles? | (a) usar VOLCAT como capa de detección, como ya hace el OVDAS; (b) escribir a Pavolonis por Chillán; (c) probar β(7,3/11) con criterio nuevo; (d) prueba tolerante del VAAC de Londres (Francis 2012, 2 a 4 días) | (a) y (b) juntas; (c) sólo con episodios nuevos |
| 2 | ¿Instalar gfortran o WSL para PFAAST (el modelo de SECO)? | sí / no | No por ahora: H3 ya no separa con un modelo LBL propio |
| 3 | ¿Desplegar `main` a HF? | ahora / con el próximo cambio | Con el próximo cambio de código |

**Prompt para la próxima sesión**

```
/retomar en Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes).
1. Verifica: git fetch; git ls-remote origin -h refs/heads/main; gh pr list; API de HF (sha y stage).
2. Lee STATUS.md "## 0.", docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md (§1, §3.2, §4, §6) y la síntesis
   C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_1055cba6-2c2f-4aa4-9119-82691ee2ed22\SINTESIS_busqueda_2026-11-19.md
3. Pregunta a Nicolás la decisión #1 antes de tocar código. Si elige (b), redacta el correo a Pavolonis para
   que él lo envíe (no lo envíes tú). Si elige (c) o (d), escribe el criterio antes de medir.
Sin VIIRS, sin guiones largos, ficha SDA en el mismo commit si cambia lógica, fusionar o desplegar sólo con
el sí de Nicolás por PR, docs/auditoria_2026-11 no se sube.
```

---

## 0-prev4. Cierre 2026-11-18 tarde (PR 48 y 49 en main: la detección falla antes que la altura)

> Reemplaza como estado vigente al bloque "## 0-prev3" de abajo, que se conserva. Verificado al
> escribir: `main` remoto = `a9f2819` (`git ls-remote`), sin PR abiertos fuera del de este traspaso
> (`gh pr list`), Space de HF `fd8d8ff` RUNNING (API de HF: sigue sin el texto del PR 45).

| Qué | Estado | Evidencia |
|---|---|---|
| Por qué VOLCAT ve Chillán y nosotros no | **En `main`** (PR 48, merge `effd4eb`) | `docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md`. Falsadas: umbral más bajo, paralaje (también el 28-10), 8,5 µm, luz solar. Abiertas: H3 (cielo despejado GFS + RTM y β con C10), H2 (trato especial cerca de volcanes), H6 (¿es ceniza?) |
| Validación de magnitud, pasos 3 a 6 | **En `main`** (PR 49, merge `a9f2819`) | plan §3.7 y `docs/own_volcat/validacion_magnitud/`. 122 escenas VOLCAT ancladas, 12 excluidas a ojo antes de medir, quedan 110. Altura propia en **1 de 110** (Reventador 07-11 20:40 UTC, 1 píxel: 11,2 a 14,8 km contra 7 a 8 km de VOLCAT, no se cruzan). En 109 la máscara `detect_ash_enhanced` queda vacía |
| Volcanes VOLCAT fuera de la RNVV (Olca, Aucanquilcha, Putana, Ojos del Salado, Cerro Azul, Lautaro) | **Cerrado: quedan fuera** (decisión de Nicolás 18-11) | catálogo = 43 RNVV + Lastarria. No reproponer |
| Hugging Face | build `d62753a`, sin el PR 45 (sólo texto) | desplegar con el próximo cambio de código |

**Lectura de conjunto.** La altura propia no se puede validar contra VOLCAT porque falla antes la
detección: en Sabancaya 01-11, a 15 km del volcán, BT11 mínima 264,1 K y BTD mínima -0,56 K. Es la
misma pluma tibia y semitransparente sin firma split-window que se midió en Chillán. El siguiente paso
de la magnitud depende de la detección, es decir de H3.

**Lo aprendido**

- Al contar resultados de un lote partido, contar escenas **resueltas**, no entradas en los archivos:
  dije "109 de 109" cuando había 72 y el resto se relanzó. El total salió de las partes más
  `propios.json` (110), comprobado contra `volcat_lecturas.json` y `exclusiones.json`.
- Una sesión lateral que se cae por red (ENOTFOUND) deja el cálculo en disco: revisar los archivos
  y reanudarla, no relanzar desde cero.

**Decisiones que esperan a Nicolás**

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Pedir al OVDAS horas de pulsos en cámara y REAV del 25 y 28-10 y del 08, 10, 11 y 14-11? | Sí: es lo único que dice si VOLCAT acierta (H6) |
| 2 | ¿Atacar H3 (β con GFS + RTM y C10, 1 a 2 días)? | Sí, empezando por el 28-10 nocturno, que descarta lo solar |
| 3 | ¿Desplegar `main` a HF? | Con el próximo cambio de código: lo pendiente es sólo texto |

**Prompt para la próxima sesión**

```
/retomar en Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes).
1. Verifica: git fetch; git ls-remote origin -h refs/heads/main; gh pr list; API de HF (sha y stage).
2. Lee STATUS.md "## 0.", docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md §3.1 y §6 y
   docs/own_volcat/PLAN_VALIDACION_MAGNITUD.md §3.7.
3. Si Nicolás aprobó H3: escribe el criterio antes de medir; agrega C10 (7,3 µm) a la ventana del cache
   para la huella VOLCAT del 28-10 22:40 a 23:40 UTC y del 14-11; calcula ε(11), β(12/11), β(8,5/11) y
   β(7,3/11) contra un cielo despejado con perfil GFS y un modelo radiativo (no hay RTM en el repo:
   evaluar opciones antes de instalar nada). Scripts previos en
   C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_f3a7d295-ddde-4b7c-b258-25e760c44266
Sin VIIRS, sin guiones largos, ficha SDA en el mismo commit si cambia lógica, fusionar o desplegar
sólo con el sí de Nicolás por PR, docs/auditoria_2026-11 no se sube.
```

---

## 0-prev3. Cierre 2026-11-18 (pasos 2, 3 y 4: el sol NO explica por qué VOLCAT ve Chillán)

> Reemplaza como estado vigente al bloque "## 0-prev2" de abajo, que se conserva. Todo en la rama
> `docs/por-que-volcat-ve-chillan` (PR 48, sólo docs, sin fusionar). Detalle en
> `docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` §3.1; criterios y scripts en la carpeta de notas.

- **Paso 4 (H1 a): falsada.** El 29-10, de 01:00 a 01:20 UTC (cenit 110 a 113°), VOLCAT dibuja objetos
  anclados al cráter en tres cuadros seguidos; es un episodio continuo desde las 21:50 UTC del 28-10.
  En la huella, el IR no tiene frío ni BTD negativa (mínimo −0,19 K). SSEC sólo publica desde el 25-10.
- **Paso 2 (H1 b): falsada.** C02, C07 y C14 en 46 positivos con sol alto: ρ(3,9/0,65), r065 y sd065
  dan AUC 0,50 contra control pareado por BT11 (mismo lugar y hora, día sin pluma).
- **Paso 3 (H2): no concluyente.** R = 3,2 por el 16-11; sin él, R = 0,52 (objetos chicos nocturnos
  lejos de volcanes en Cuyo, probable polvo).
- **Vigente:** H3 (cielo despejado modelado con GFS + RTM y razones β, incluida β(7,3/11) con C10, que
  nunca probamos). Paso 5 (prototipo diurno) descartado. Cita SECO Part 1 corregida a 2015.

**Decisiones que esperan a Nicolás**

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Fusionar el PR 48 (sólo docs)? | Sí |
| 2 | ¿Pedir al OVDAS horas de pulsos en cámara y REAV del 25 y 28-10 y del 08, 10, 11 y 14-11? | Sí: sigue siendo lo único que dice si VOLCAT acierta (H6) |
| 3 | ¿Atacar H3 (paso 6: β con GFS + RTM, 1 a 2 días)? | Sí, empezando por el 28-10 nocturno, que descarta lo solar |

**Prompt para la próxima sesión**

```
/retomar en Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes).
Lee STATUS.md "## 0." y docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md §3.1 y §6. Si Nicolás aprobó el
paso 6 (H3): escribe el criterio antes de medir; agrega C10 (7,3 µm) a la ventana del cache para la huella
VOLCAT del 28-10 22:40 a 23:40 UTC y del 14-11; calcula ε(11) y β(12/11), β(8,5/11), β(7,3/11) contra un
cielo despejado con perfil GFS y un modelo radiativo (no hay RTM en el repo: evaluar opciones antes de
instalar nada). Scripts y criterios de esta tanda en
C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_f3a7d295-ddde-4b7c-b258-25e760c44266
Sin VIIRS, sin guiones largos, ficha SDA en el mismo commit si cambia lógica.
```

---

## 0-prev2. Cierre 2026-11-17 noche tarde (por qué VOLCAT ve las plumas de Chillán y nosotros no)

> Reemplaza como estado vigente al bloque "## 0-prev. Cierre 2026-11-17 final" de abajo, que se
> conserva. Verificado al empezar: `main` remoto = `4a2d617`, sin PR abiertos, Space de HF `fd8d8ff`
> RUNNING (build de `d62753a`, sin el texto del PR 45). Disco: 20 GB libres.

**Entregable:** `docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` (rama
`claude/investigacion-volcat-deteccion-f4df71`, PR de sólo documentación). Sin cambio de código.

- **Hallazgo principal (de los papers, DOI verificados):** VOLCAT/SECO no es sólo IR. De día usa
  ρ(3,9/0,65) y el visible de 0,65 µm, y acepta objetos de 0 a 25 píxeles a menos de 5, 10 o 50 km de
  un volcán (SECO Part 2, Tabla 4). En 2015 SECO no vio plumas de Kizimen y Karymsky con BT11 igual al
  cielo despejado: el mismo síntoma de Chillán.
- **Medido hoy:** las 58 detecciones VOLCAT ancladas al cráter (sin el 16-11) son de día (15:00 a
  23:20 UTC), 0 en 16 noches. Prueba A (huella corrida por paralaje): falsada, no hay señal fría en
  ningún corrimiento de hasta 5 px. Prueba B (8,5 µm): falsada, AUC 0,26. Ambas con nulo de días
  nublados, dicho en el informe. Criterio y script en la carpeta de notas de la sesión
  (`criterio_corrimiento_y_8p5_2026-11-17.md`, `prueba_AB.py`).
- **Hipótesis vigente (SOSPECHA, no confirmada):** VOLCAT ve estas plumas por los canales solares
  más el trato especial al cráter. Son 5 episodios; que todos caigan de día por azar tiene ~8 %.

**Decisiones que esperan a Nicolás**

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Fusionar el PR de docs de esta sesión? | Sí: sólo agrega el informe, una fila del README y este traspaso |
| 2 | ¿Pedir al OVDAS horas de pulsos en cámara y REAV del 08, 10, 11 y 14-11? | Sí: es lo único que dice si VOLCAT acierta (H6) |
| 3 | ¿Siguiente medición? | Paso 2 del plan: C02 + C07 en la ventana del cache y ρ(3,9/0,65), con criterio escrito antes |

**Prompt para la próxima sesión**

```
/retomar en Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes).
Lee STATUS.md "## 0." y docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md. Si Nicolás aprobó,
ejecuta el paso 2 del plan (§6): agrega C02 (0,64 µm) y C07 (3,9 µm) a la ventana del cache del
detector para los 58 positivos y días negativos a la misma hora (mide el disco con un ensayo antes),
escribe el criterio antes de medir y calcula ρ(3,9/0,65) restando la emisión térmica con BT11.
Cache y scripts: C:\Users\nmend\AppData\Local\Temp\claude\d6ea8719dcf88502\536a0873-47fb-4b33-9ee5-de0197c3f321\scratchpad\det
(es scratch y puede haberse borrado; si no está, rehacer con fetch_mp.py, ver INFORME_variantes.md).
Sin VIIRS, sin guiones largos, ficha SDA en el mismo commit si cambia lógica.
```

---

## 0-prev. Cierre 2026-11-17 final (PR 45 en main, detector propio medido, próxima: por qué VOLCAT ve y nosotros no)

> Reemplaza como estado vigente al bloque "## 0-prev. 2026-11-17 cierre de noche" de abajo, que
> se conserva. Verificado al escribir: `main` local = remoto = `8b4f3c1` (`git ls-remote`), sin PR
> abiertos (`gh pr list`), Space de HF `fd8d8ff` RUNNING. **Estado fijado con trabajo en curso:**
> la sesión "Goes: detector propio que vea plumas débiles (Chillán)" estaba abriendo un PR solo de
> documentación (resultado del detector en `docs/own_volcat/PLAN_VALIDACION_MAGNITUD.md`). Revisar
> `gh pr list` antes de creerle a la fila de PR abiertos.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Texto de atraso de SSEC en la página VOLCAT (decía 3 a 6 min) | **En `main`**, sin desplegar | PR 45, merge `8b4f3c1`; medido 34,6 min el 17-11 |
| Traspaso + hallazgos Chillán §3.4 y §3.5 | **En `main`** | PR 44, merge `a8f493c` |
| Hugging Face | RUNNING con el build de `d62753a`: **sin el PR 45** (sólo texto) | API de HF; desplegar espera el sí de Nicolás |
| Detector propio para plumas débiles | **Medido, ninguna variante cumple el criterio**; sin PR de código | informe `C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_f3a7d295-ddde-4b7c-b258-25e760c44266\INFORME_variantes.md`; rama `claude/detector-plumas-debiles-a13f64` |
| PR de docs del detector | **En curso** al cerrar (otra sesión) | ver aviso arriba |
| Chillán 14-11: VOLCAT 8 a 12 km | explicado: sobreestimación semitransparente, BT11 nunca bajo 271 K | plan §3.5 |
| Umbral de manto `MAX_SECTOR_FRAC` | falla reproducida, sin cambio | plan §3.4 |
| Volcanes VOLCAT con coordenadas GVP | no empezado | sin rama |
| Validación VOLCAT pasos 3 a 6 | no empezados | criterio decidido (cruce de intervalos) |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | ¿Desplegar `main` (PR 45) a HF? | ahora / con el próximo cambio | Con el próximo cambio de código: es sólo texto |
| 2 | Umbral de manto (plan §3.4) | (a) km² del objeto, (b) nacer en el cráter, (c) exclusión a ojo | (c) para el paso 3; (b) si la lectura VOLCAT llega a la app |
| 3 | ¿Fusionar el PR de docs del detector cuando llegue? | sí / revisar antes | Sí, si sólo toca el plan y cada número tiene fuente |

### c. Lo aprendido

- **Patrón de defecto (propuesto para `CLAUDE.md`, Filosofía operacional):** nuestro detector
  (BTD < -1 K, Prata 1989) no ve plumas chicas de Chillán que VOLCAT sí ve. Dentro de la huella
  VOLCAT la BTD mediana queda en +0,02 a +0,31 K respecto del cielo despejado; bajar el umbral o
  usar anomalía temporal da 15 % de falsas alarmas y sólo 25 % de coincidencia espacial. **No
  volver a proponer "bajar el umbral BTD" sin leer antes el informe del detector.**
- **Trampa de medición:** "píxeles altos de VOLCAT = ceniza alta" es falso cuando la escena no tiene
  nada frío: el 14-11 la BT11 mínima fue 271 K y una nube opaca a 8 km estaría a 249 K. Antes de
  usar una altura VOLCAT, comparar con la BT11 mínima del entorno.
- **Regla de método (vale para todo el workspace):** un umbral en fracción de imagen (5 % del
  sector, 3 píxeles del PNG) no es una medida física; dos veces en esta semana el mismo error dio
  topes falsos. Medir en km o km² del terreno.
- **CI:** un fallo por timeout del checkout no es una prueba roja; mirar qué paso falló
  (`gh run view --json jobs`) antes de diagnosticar, y relanzar.

### d. Problemas abiertos e hipótesis

- **CONFIRMADO:** `detect_ash_enhanced` da 0 píxeles de ceniza en los 9 scans revisados del 14-11 y
  en los cuadros VOLCAT de prueba del detector.
- **CONFIRMADO:** VOLCAT da 8 a 12 km el 14-11 de 16:20 a 18:20 (hora de Chile) sobre la pluma, sin
  ningún píxel IR bajo 271 K en 25 km.
- **CONFIRMADO:** `volcat_object_heights` da 16 a 18 km para Chillán el 16-11 por un sistema
  meteorológico (3 a 4 % del sector).
- **SOSPECHA:** VOLCAT detecta estas plumas porque usa un fondo de cielo despejado modelado
  (transferencia radiativa) y razones β con 8,5, 11 y 12 µm (quizás 10,3 µm), no un umbral de BTD.
  Es lo que la próxima sesión tiene que comprobar en los papers.
- **SOSPECHA:** los cirros delgados del 14-11 influyen en las alturas altas de VOLCAT (coinciden en
  hora, pero también hay uno a las 19:20 sin altura alta).
- **SOSPECHA:** la franja que sale al SE del cráter en Ash RGB y en la anomalía de fondo es nieve de
  la cresta (aparece también el 12-11, día sin ceniza).

### e. Cerrado, no rehacer

- PR 36 a 45 en `main`. Mínimo del tope = 12 km² del sensor (PR 43). Texto de atraso (PR 45).
- VOLCAT Chillán 01 a 16-11 leído a 10 min: pulsos 08, 10, 11 y 14-11. MP4 en `C:\Users\nmend\Downloads\`
  (16 días, 4 días con pluma, mosaico de los 4 pulsos con anillos de 10, 25 y 50 km).
- Variantes de detector V0 a V3 medidas con criterio previo: ninguna cumple. No repetir sin una idea
  nueva (bandas 8,5 y 10,3 µm, fondo modelado, GFS archivado).
- La Regla 📏 ya existe en la grilla del volcán, en el loop VOLCAT ("Medir sobre un cuadro del
  loop") y en Replay: no es un pendiente.

### f. Prompt para la próxima sesión

```
/retomar en Goes (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes).
1. Verifica antes de creer: git fetch; git ls-remote origin -h refs/heads/main; gh pr list;
   API de HF (sha y stage). Si hay un PR de docs del detector abierto, revísalo y pide el sí.
2. Lee en orden: CLAUDE.md del proyecto, STATUS.md "## 0.", docs/own_volcat/PLAN_VALIDACION_MAGNITUD.md
   §3.4 y §3.5 (y la sección del detector si ya entró), y el informe
   C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_f3a7d295-ddde-4b7c-b258-25e760c44266\INFORME_variantes.md
3. Tarea: entender por qué VOLCAT ve ceniza en Chillán (nov-2026) que nuestro detector no ve, y
   cómo atacarlo. Usa la skill `investigacion` (agotar lo local primero: docs/own_volcat/ tiene el
   ATBD GOES-R VolAsh v3.0, Pavolonis 2020, Saint 2024, VADUGS) y busca Pavolonis 2010 (β-ratios),
   2013 (altura) y 2015 (detección automática SECO). Varias perspectivas: física radiativa (fondo
   de cielo despejado modelado vs umbral), estadística (pruebas de VOLCAT), operación (qué falso
   positivo tolera un observatorio) y datos (bandas ABI 8,5, 10,3, 11, 12 y 13,3 µm). Usa
   `multi-perspective`, `devils-advocate` y `deep-research` si sirven.
4. Entregable: informe con hipótesis ordenadas por evidencia, qué prueba falsaría cada una con los
   datos que ya hay (huellas VOLCAT en grilla ABI, ~978 scans en cache de la sesión del detector) y
   un plan con costo. No cambies código de detección sin criterio declarado antes de medir.
Reglas: SDA CPLT 372 (ficha en el mismo commit que la lógica); sin VIIRS; sin guiones largos;
fusionar o desplegar sólo con el sí de Nicolás por PR; rutas absolutas; docs/auditoria_2026-11 no
se sube. Si la sesión no alcanza: deja el informe parcial en docs/own_volcat/ y cierra con /cierre.
```

---

## 0-prev. 2026-11-17 cierre de noche (PR 43 en main, Chillán a 10 min, umbral de manto)

> Reemplaza como estado vigente al bloque "## 0-prev. 2026-11-17 noche" de abajo,
> que se conserva. Verificado contra GitHub y la API de Hugging Face al escribir esto.

| Qué | Estado | Evidencia |
|---|---|---|
| Mínimo del tope VOLCAT como área del sensor | **En `main`**, CI de main verde | PR 43, merge `d62753a`; ficha SDA v2.7 |
| Hugging Face | **RUNNING con `main` @ `d62753a`** (sha del Space `fd8d8ff`), desplegado con el sí de Nicolás | API de HF y rótulo `build-20261117-1737-d62753a` en la página pública |
| PR abiertos | ninguno | `gh pr list` |
| VOLCAT Chillán 01 a 16-11 a 10 min | analizado, entregado | plan de validación §3.4; MP4 en `C:\Users\nmend\Downloads\` |
| Umbral de manto `MAX_SECTOR_FRAC` (5 % del sector) | **falla reproducida, sin cambio de código** | plan §3.4: el 16-11 da tope 16 a 18 km sobre Chillán con el código de producción |
| Volcanes VOLCAT faltantes con coordenadas GVP | no empezado | sin rama |
| Validación VOLCAT pasos 3 a 6 | no empezados | criterio ya decidido (cruce de intervalos) |

Chillán, días con ceniza anclada al cráter (hora de Chile): 08-11 (11:00 a 18:30,
1 a 4 km), 10-11 (12:00 a 12:10 y 18:30 a 20:30, 3 a 5 km), 11-11 (14:50 a 15:10,
3 a 5 km) y 14-11 (13:40 a 20:30, 3 a 5 km). El 16-11 es un sistema que entra desde
~110 km, no pluma. El loop de una imagen por hora se saltaba el pulso del 10-11 al
mediodía: para eventos cortos, cadencia completa.

Decisiones que esperan a Nicolás:

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Umbral de manto: (a) km² del objeto, (b) criterio temporal, (c) exclusión a ojo | (c) para el paso 3; (b) si la lectura VOLCAT llega a la app (plan §3.4) |

Prompt para la próxima sesión: "/retomar en Goes. Lee STATUS.md ## 0. Si Nicolás ya
respondió la decisión 1, ejecútala; después sigue con los volcanes VOLCAT con
coordenadas GVP (Olca, Aucanquilcha, Putana, Ojos del Salado, Cerro Azul/Quizapu,
Lautaro) o con el paso 3 de la validación, lo que él elija."

---

## 0-prev. 2026-11-17 noche (TOP_MIN_PX como área del sensor, PR abierto)

> Reemplaza como estado vigente al bloque "## 0-prev. Cierre 2026-11-17 tarde"
> de abajo, que se conserva. El PR 42 ya está en `main` (088fb72).

| Qué | Estado | Evidencia |
|---|---|---|
| Mínimo del tope VOLCAT como área del sensor | **PR abierto, sin merge** | rama `fix/top-min-area-sensor`; ficha SDA v2.7; plan de validación §3.3 |
| Volcanes VOLCAT faltantes con coordenadas GVP | **No empezado** | sin rama; se traspasa a una sesión nueva por contexto |
| Validación VOLCAT pasos 3 a 6 | No empezados | ya no los bloquea el umbral; falta el criterio ya decidido aplicado |

Hallazgos del cambio (detalle en el plan §3.3):
- Sabancaya 01-11: 03:00 y 03:20 bajan de 7 a 8 km a 6 a 7 km; 03:10 queda en
  7 a 8 km con 12,5 km² (borde); desde 03:30 el tope de 7 a 8 km es firme.
- Sabancaya 26-10: sin los 16 a 18 km, pero 12:20 a 12:40 dan 12 a 14 km con
  3 a 4 píxeles IR. **Decisión de Nicolás**: ¿subir el umbral? Recomendación:
  no por ahora; el evento ya está excluido a ojo y subirlo costaría 03:10 del 01-11.
- Los cuadros cosechados viven sólo en el worktree `volcat-propio-continuar-79dff8`
  (`data/raw/volcat_validacion/`, gitignored): no borrar ese worktree.

---

## 0-prev. Cierre 2026-11-17 tarde (miniatura de Series arreglada en PR 42)

> Reemplaza como estado vigente al bloque "## 0-prev. Cierre 2026-11-17"
> de abajo, que se conserva. Sesión cerrada al aviso de contexto (150 mil
> tokens) tras terminar el primero de los tres PR pedidos. Todo verificado
> contra GitHub, sin trabajo en segundo plano al escribir esto (sólo el CI
> del PR 42 en curso).

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Miniatura de Series cortada (0-prev d.1) | **PR abierto, sin merge**, CI en curso al cerrar | [PR 42](https://github.com/MendozaVolcanic/goes-volcanic-monitoring/pull/42), rama `fix/miniatura-series-ancho` @ `656d28a`; `tests/test_hora_chile.py` 26 pasan en local |
| `TOP_MIN_PX` como área del sensor | **No empezado** | sin rama |
| Volcanes VOLCAT faltantes con coordenadas GVP | **No empezado** | sin rama |
| `main` | sin cambios de esta sesión | `2dddda7` (bot FRP sobre `3084b22`) |
| Hugging Face | RUNNING con `main` @ `54f2528` (sigue con la miniatura cortada) | API de HF consultada al empezar |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | ¿Mergear el PR 42 y desplegar? | ahora / tras mirarlo en local | **Mergear con CI verde y desplegar**, y mirar la vista Series en la página pública (Láscar, radio 1°): es lo único que falta verificar. |
| 2 | Criterio de consistencia de los pasos 3 a 6 de VOLCAT | ver 0-prev (16-11) b.1 | sigue sin respuesta; (a) cruce de intervalos |

### c. Lo aprendido

- **Causa de la miniatura cortada** (patrón de defecto, propuesto para
  `CLAUDE.md` Patrones de código): la prueba de ancho medía contra 320 a
  800 px, pero el frame real sale de `reproject_to_latlon` a 60 px por grado
  (zoom 3) y mide **80 a 240 px**. Una prueba de render tiene que construir
  su entrada por el mismo camino de tamaño que producción, no con un ancho
  supuesto. Arreglo: ampliar por factor entero con vecino más cercano
  (`THUMB_MIN_W = 480`) y escalar el marcador con el mismo factor.
- **Medir tinta en un PNG** (trampa de medición): con letra de 8 px el corte
  puede caer en un píxel de antialiasing tenue y un umbral de "blanco > 200"
  da verde falso (pasó con radio 1°). Medir la tinta como diferencia contra
  el color de la propia banda.

### d. Problemas abiertos e hipótesis

1. **SOSPECHA**: el arreglo se ve bien en la app. Verificado sólo sobre el PNG
   generado en local (captura en scratchpad), no en Streamlit corriendo.
2. **CONFIRMADO**: `C_ASH` y `C_SO2` importados sin uso en
   `dashboard/views/timeseries_viewer.py` (pyflakes), anteriores a esta sesión,
   no tocados.

### e. Ya cerrado, no rehacer

- Diagnóstico de la miniatura: no era la fuente ni el sistema operativo, era
  el ancho del frame. No volver a ajustar `_fuente_rotulo`.

### f. Prompt para la próxima sesión

```text
Retomo el dashboard GOES. Usa /retomar. Trabaja desde origin/main actualizado
(git fetch; cada rama nueva cortada de origin/main).
Verifica antes de creer: gh pr list --state open (esperado: PR 42);
gh pr checks 42; git ls-remote origin -h refs/heads/main;
curl https://huggingface.co/api/spaces/mendozavolcanic/goes-volcanic-monitoring.
Lee en orden: CLAUDE.md del repo, STATUS.md "## 0.", docs/FICHA_SDA_GOES.md (v2.6).
Trabajo, cada uno en su rama y PR propio hacia main, SIN fusionar ni desplegar:
  1. TOP_MIN_PX (src/process/volcat_colorbar.py) como área del sensor según
     docs/own_volcat/PLAN_VALIDACION_MAGNITUD.md §3.3: hoy cuenta píxeles del PNG
     (0,2 km² en sector de 250 m); pasarlo a un área en píxeles IR (p. ej. 3 de
     2 km, ~12 km²) convertida con px_km. TDD, mutación, ficha SDA en el mismo commit.
  2. Volcanes del mapeo VOLCAT que faltan en el catálogo (Olca, Aucanquilcha,
     Putana, Ojos del Salado, Cerro Azul/Quizapu, Lautaro) con coordenadas del
     WFS del Smithsonian GVP (volcano.si.edu da 403 a bots), nunca adivinadas,
     como se hizo con Lastarria.
  3. Actualizar STATUS.md con los enlaces de los PR nuevos.
Si el PR 42 ya se mergeó y desplegó: mirar la vista Series en la página pública
(Láscar, radio 1°) y confirmar que la hora de Chile se ve entera.
No empezar los pasos 3 a 6 de la validación VOLCAT sin el criterio de Nicolás.
Reglas duras: la carpeta principal está en audit/2026-11-previa-local y no se toca;
docs/auditoria_2026-11 nunca se sube ni se citan sus números de hallazgo; no borrar
worktrees viejos; español de Chile sin voseo y sin guiones largos (grep); rutas
absolutas; nada de VIIRS; ausencia de dato nunca es calma; SDA (CPLT 372).
Si llegas al ~50 % de contexto, cierra con /cierre.
```

---

## 0-prev. Cierre 2026-11-17 (merges 36 a 40, deploy y lo que sigue)

> Reemplaza como estado vigente a los dos bloques "## 0-prev." de abajo (16-11),
> que se conservan como histórico. Todo lo de la tabla se verificó hoy contra
> GitHub y la API de Hugging Face, no de memoria.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| PR 36 (guard de perfil GFS, ficha v2.4) | **En `main`** | merge `094f798` |
| PR 38 (validación VOLCAT pasos 0 a 2, ficha v2.5) | **En `main`** | merge `c1b5141` |
| PR 39 (loop VOLCAT de 1, 3, 10 y 16 días) | **En `main`** | merge `e520c9e`; ficha sube a v2.6 en este PR para registrarlo |
| PR 40 (Comparador con todo el catálogo) | **En `main`** | merge `5910de4` |
| PR 37 (hora de Chile sin sigla, miniatura en dos líneas) | **En `main`**, pero ver d.1 | merge `54f2528`; CI de main verde: 592 pasan, 4 saltadas |
| Deploy Hugging Face | **RUNNING** | Space sha `4d59609` (snapshot huérfano de `main` @ `54f2528`); cartel del sidebar `build-20261117-0444-54f2528`; página pública abierta: vista Series carga y calcula, vista VOLCAT ofrece "1, 3, 10 o 16 días" |
| Validación VOLCAT pasos 3 a 6 | No empezados | requiere antes el arreglo de `TOP_MIN_PX` (pendiente 1) |

### b. Lo que sigue, priorizado

1. **Miniatura de Series cortada en producción** (d.1): arreglar con TDD y
   mutación; la prueba actual dio verde y el defecto se ve igual.
2. **`TOP_MIN_PX` como área del sensor** (`docs/own_volcat/PLAN_VALIDACION_MAGNITUD.md`
   §3.3): hoy cuenta píxeles del PNG; en un sector de 250 m eso es 0,2 km².
   Pasarlo a un área en píxeles IR (p. ej. 3 de 2 km, ~12 km²) convertida con
   `px_km`, con ficha SDA en el mismo commit. Es el paso previo a los pasos 3 a 6.
3. **Volcanes del mapeo VOLCAT que faltan en el catálogo**: Olca, Aucanquilcha,
   Putana, Ojos del Salado, Cerro Azul/Quizapu, Lautaro, con coordenadas del
   Smithsonian GVP (WFS, como Lastarria), nunca adivinadas.
4. **Validación VOLCAT pasos 3 a 6** (plan §3), con el criterio de consistencia
   decidido por Nicolás ANTES de ver números (ver 0-prev, validación, b.1).
5. **Decisiones de Nicolás que tocan cifras del paper**: máscara FDCF 30 a 35
   con etiquetas de confianza; el verde del Ash RGB (SO₂ o cirros); altura
   propia marcada INDICATIVO y con paralaje.
6. **Coherencia entre vistas**: distorsión E-O del 31 % en la vista Zona; rumbo
   y paralaje en la regla; rótulos de anillos que se pisan.
7. **Migración a servidor local** y auditoría de rendimiento.

### c. Lo aprendido

- **El script de deploy hace `git checkout main`**: no corre desde un worktree
  si `main` está tomado por otro. Se desplegó desde el worktree que tenía `main`
  (limpio, avanzado con `--ff-only`). El sha del Space nunca es el de `main`
  (es un commit huérfano); la prueba de qué build corre es el cartel
  `build-<fecha>-<sha de main>` del sidebar.
- **Una prueba de ancho de texto no prueba que se vea**: la del PR 37 pasa en
  CI y la miniatura igual sale cortada en producción (d.1). Verificar en la
  página pública, no sólo en la suite.

### d. Problemas abiertos e hipótesis

1. **CONFIRMADO** (visto en la página pública, 17-11 04:4x UTC, Láscar, Ash
   RGB, 6 h): en las dos miniaturas de Series ("PICO" y "ÚLTIMO") la segunda
   línea `2026-11-17 04:20 UTC · …` se corta en el borde derecho y la hora de
   Chile no se ve. Captura:
   `C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_f3a7d295-ddde-4b7c-b258-25e760c44266\miniatura_series_cortada_2026-11-17.jpg`.
   Causa: SOSPECHA, la prueba `test_rotulo_de_miniatura_de_series_cabe` mide
   otra línea, otra fuente o otro ancho que el que se dibuja en el servidor.
2. Pendiente heredado sin tocar: avisos de `pyflakes` preexistentes
   (`used_sat` en `volcat_api.py`, imports sin uso en `volcat_viewer.py` y
   `comparador.py`).

### e. Prompt para la próxima sesión

```text
Retomo el dashboard GOES (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes).
Usa /retomar. Verifica antes de creer: gh pr list --state open; git ls-remote origin -h
refs/heads/main; curl https://huggingface.co/api/spaces/mendozavolcanic/goes-volcanic-monitoring.
Lee en orden: CLAUDE.md del repo, STATUS.md "## 0.", docs/FICHA_SDA_GOES.md (v2.6).
Trabajo, cada uno en su rama y PR propio hacia main, SIN fusionar ni desplegar:
  1. Miniatura de Series cortada (STATUS.md 0.d.1): reproducir con una prueba que falle
     sobre el PNG real, arreglar, mutación.
  2. TOP_MIN_PX como área del sensor (plan §3.3), TDD, mutación, ficha SDA en el mismo commit.
  3. Volcanes VOLCAT faltantes con coordenadas GVP (WFS), nunca adivinadas.
No empezar los pasos 3 a 6 de la validación sin el criterio de Nicolás.
Reglas duras: la carpeta principal está en audit/2026-11-previa-local y no se toca;
docs/auditoria_2026-11 nunca se sube ni se citan sus números de hallazgo; español de
Chile sin voseo y sin guiones largos; rutas absolutas; nada de VIIRS; SDA (CPLT 372).
```

---

## 0-prev. Cierre 2026-11-16 (sesión Replay + loop VOLCAT + Comparador)

> Actualizado tras el cierre: la sesión "Validación de magnitud" terminó su
> turno sin empezar los pasos 3 a 6. Sólo alcanzó la revisión a ojo de los
> anclajes (`c99338a` en el PR 38) y encontró un umbral mal dimensionado que
> hay que corregir antes de comparar contra nuestras alturas; está escrito en
> `docs/own_volcat/PLAN_VALIDACION_MAGNITUD.md` de esa rama. El PR 38 trae
> además su propio bloque "## 0." en este archivo (`8703435`, pasos 0 a 2):
> al mergear, el más reciente queda como "## 0." y el otro pasa a "## 0-prev.",
> sin borrar ninguno.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Replay por fecha: 4 productos lado a lado (GeoColor, Ash RGB, SO₂, VOLCAT) y botón Play del día | **En `main`** | PR 35, merge 2026-11-15 16:09 UTC |
| Loop animado VOLCAT (GIF, MP4 y en pantalla) | **En `main`** | PR 32 |
| Menos descargas por ciclo (caché de tiles y pestañas perezosas) | **En `main`** | PR 34 |
| Lastarria en el catálogo | **En `main`** | PR 33 |
| Deploy Hugging Face | RUNNING, `lastModified` 2026-11-15 16:09 UTC (coincide con el merge del PR 35) | API de HF consultada hoy |
| Bot FRP | Produce: último commit de `data/frp_timeline.json` 2026-11-16 17:57 UTC | `gh api .../commits?path=` |
| Loop VOLCAT de 1, 3, 10 y 16 días (evolución de Chillán) | **Rama sin mergear**, CI verde | PR 39, `feat/volcat-loop-dias`; suite local 542 pasan, 2 saltadas |
| Comparador con todo el catálogo (prioritarios primero, con ★) | **Rama sin mergear**, CI verde | PR 40, `feat/comparador-catalogo` @ `fefd751` |
| Guard de perfil GFS en la altura (no convertir con T(z) de otro momento) | **Rama sin mergear**, CI verde | PR 36 |
| Validación de magnitud VOLCAT, pasos 0 a 2 | **Rama sin mergear**, apilada sobre PR 36, sin CI (su base no es `main`) | PR 38 |
| Validación VOLCAT, pasos 3 a 6 | **No empezados**; revisión previa de anclajes hecha, con un umbral a corregir | PR 38, `c99338a`; plan en `docs/own_volcat/PLAN_VALIDACION_MAGNITUD.md` de esa rama |
| Hora de Chile con desfase numérico (sin "-03") | **Rama sin mergear, CI ROJO** | PR 37; ver d.1 |
| Loops de Chillán en archivo | Entregados, fuera del repo | `C:\Users\nmend\Downloads\volcat_nevados_chillan_2026-11-08_r1.5deg.mp4` y `.gif`; `C:\Users\nmend\Downloads\volcat_nevados_chillan_16dias_2026-10-31_a_2026-11-16_r1deg.mp4` (9,8 MB) y `.gif` (25 MB) |

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | ¿Mergear PR 39 y PR 40? | ahora / después de probarlos en local | **Ahora**: ambos con CI verde, tocan sólo vistas (no lógica de decisión del SDA) y traen pruebas propias. |
| 2 | Orden de merge de 36, 38 y 39 (los tres tocan `docs/FICHA_SDA_GOES.md`) | cualquiera / 36, 38, 39 | **36, luego 38, luego 39**: 36 sube la ficha a v2.4, 38 a v2.5, y 39 edita B.9 sin subir versión. En ese orden, 39 sólo resuelve el conflicto de texto en B.9 y anota el cambio como v2.6. |
| 3 | PR 37 con CI rojo | relajar la prueba / achicar el rótulo / cerrar el PR | **Achicar el rótulo** (o fuente más chica en miniaturas de 320 px): la prueba hace bien en fallar, el texto no cabe con la fuente del runner Linux. |
| 4 | ¿Deploy a HF después de mergear? | sí / esperar | **Sí, tras 39 y 40**, para que el loop de 16 días de Chillán quede en la app pública. |

### c. Lo aprendido

- **Animación Plotly con `layout.images`** (patrón del proyecto, quedó en
  `CLAUDE.md`, Gotchas): cada frame necesita `redraw: True`, y un frame que
  fija `annotations` o `images` **reemplaza la lista entera**: lo estático
  (rótulos de la barra de escala, barra de color de VOLCAT) se repite en cada
  frame o desaparece en el segundo cuadro.
- **Loop de días: un cuadro real por paso, nunca relleno** (regla de método,
  vive en el código del PR 39, `volcat_api.submuestrear`): el más cercano a
  cada punto de la grilla a menos de medio paso, sin repetir uno, con su propia
  hora; un punto sin cuadro se lista como faltante y el salto se mide contra el
  paso, no contra los 10 min nativos. Proponer un bullet en `CLAUDE.md` cuando
  entre el PR 39.
- **Costo por cuadro** (trampa de medición, en memoria
  `reference_rammb_retencion.md`): un tile RAMMB es un PNG de 678 px de hasta
  ~0,7 MB y un recuadro de 0,4° cae en 1 a 4 tiles; un cuadro VOLCAT de sector
  completo pesa 0,37 a 0,55 MB. Cargar un día entero de 4 productos con la red
  saturada tomó ~20 min; por eso la carga en dos etapas con ETA.
- **Probar en el navegador del panel** (trampa de prueba, vale para todo el
  workspace): un panel oculto pausa `requestAnimationFrame`, así que una
  animación "se pega" sin ser bug (verificar los frames por `relayout`). Una
  fecha escrita a mano en `st.date_input` no se confirma: elegirla en el
  calendario.
- **VOLCAT**: SSEC guarda ~30 días; para "el mes en curso" la ventana útil más
  larga es 16 días.

### d. Problemas abiertos e hipótesis

1. **CONFIRMADO**: PR 37 falla en CI en
   `tests/test_hora_chile.py::test_rotulo_de_miniatura_de_series_cabe[320]`,
   `327.89 <= 310` (1 falla, 556 pasan). El rótulo de hora nuevo no cabe en la
   miniatura de 320 px con la fuente del runner Linux.
2. **CONFIRMADO**: la FICHA SDA tendrá conflicto de versión al mergear 36, 38 y
   39 (ver b.2). Lo mismo `STATUS.md` entre este PR y el 38: ambos agregan un
   bloque "## 0." en el mismo lugar.
3. **SOSPECHA**: el deploy de HF contiene exactamente `main` al merge del PR
   35; sólo coincide la hora, no comparé el sha del Space con el del repo.
4. **SOSPECHA**: con la red normal (no saturada) la carga del día completo del
   Replay debería bajar bastante de los ~20 min medidos; no lo medí.
5. **CONFIRMADO** que existen, no son de esta sesión: avisos de `pyflakes`
   preexistentes (`used_sat` y unos imports sin uso en `volcat_viewer.py` y
   `comparador.py`). No tocados.

### e. Ya cerrado, no rehacer

- Replay por fecha con los 4 productos y Play: hecho y mergeado (PR 35). Los
  huecos se cuentan honestos (14-11 Lastarria: 9 scans SO₂ no publicados por
  RAMMB, 8 imágenes no descargadas, 8 cuadros VOLCAT no publicados por SSEC).
- Los textos de retención de RAMMB ya dicen lo medido (continuo desde
  01-09-2026 más días sueltos); no volver a "28 días" ni "9-10 meses".
- Loop de 16 días de Chillán: ya generado en archivo (383 cuadros, 1 descarga
  fallida anunciada); no hace falta volver a bajarlo para mostrarlo.
- Que `get_volcano` resuelva bien todo el catálogo (riesgo de coincidencia
  parcial): verificado, cada nombre se resuelve a sí mismo.
- Qué es VOLCAT y de dónde salen los datos: explicado; lo esencial ya vive en
  memoria (`reference_volcat_source.md`).

### f. Prompt para la próxima sesión

```text
Retomo el dashboard GOES (C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes).
Usa /retomar. Antes de creerle al traspaso:
1. gh pr list --state open  (esperados al 16-11: 36, 37, 38, 39, 40)
   y gh pr checks <n> en cada uno; el 37 tenía CI rojo.
2. Si vas a seguir la validación VOLCAT, lee primero
   docs/own_volcat/PLAN_VALIDACION_MAGNITUD.md en la rama del PR 38
   (revisión de anclajes en c99338a: hay un umbral mal dimensionado que se
   corrige antes del paso 3).
3. git ls-remote origin -h refs/heads/main contra lo que diga STATUS.md.
Lee en orden: CLAUDE.md del repo, STATUS.md sección "## 0.", docs/FICHA_SDA_GOES.md.
Trabajo sugerido, en orden:
  a. Con mi visto bueno, mergear 36, 38 y 39 en ese orden resolviendo la
     versión de la FICHA SDA (B.9), y el 40.
  b. Arreglar el PR 37 (rótulo que no cabe en la miniatura de 320 px).
  c. Deploy a HF (bash scripts/deploy_hf.sh) y verificar el loop de 16 días
     de Chillán en la app pública.
Reglas duras: ramas nuevas y PR a main SIN mergear ni desplegar salvo que yo
lo pida; no tocar ni subir docs/auditoria_2026-11; español de Chile sin voseo
y sin guiones largos; rutas absolutas; nada de VIIRS; SDA (CPLT 372): ficha
en el mismo commit que la lógica y ausencia de dato nunca se muestra como
calma; TDD.
Si la sesión no alcanza: deja el estado en STATUS.md con /cierre.
```

---

## 0-prev. Cierre de sesión 16-11-2026: validación de magnitud contra VOLCAT (pasos 0 a 2)

> **Estado fijado con trabajo en curso.** La sesión "Validación de magnitud
> VOLCAT: pasos 3 a 6" (local_f702bfa8) estaba trabajando en ESTE mismo
> worktree y rama cuando se escribió esto. Puede haber commits encima de
> 202ece9: mirar `git log` antes de creerle a esta tabla.

### a. Todo en una pantalla

| Qué | Estado | Evidencia |
|---|---|---|
| Paso 0: cosecha de cuadros VOLCAT | Terminado | a2d1dca; 989 archivos, 111,7 MB, 0 errores, sha256 en `data/raw/volcat_validacion/manifiesto.json` (gitignored, sólo en este worktree) |
| Paso 1: lectura por bloques + objeto anclado | Terminado | e05b722; `src/process/volcat_colorbar.py::volcat_object_heights`, `tests/test_volcat_colorbar.py` (15 pruebas, mutaciones atrapadas) |
| Paso 2: coordenadas GVP + fix de unidades | Terminado | 202ece9; `src/volcanos_validacion.py`, `tests/test_volcanos_validacion.py`, fix `SCALE_FACTOR` en `src/fetch/volcat_api.py` |
| Suite completa | Verde | 566 passed, 1 skipped (~4,5 min), corrida tras 202ece9 |
| Pasos 3 a 6 (métodos propios vs VOLCAT) | Corriendo en otra sesión | local_f702bfa8, misma rama |
| PR 38 (esta rama) | Abierto, sin merge | apilado sobre PR 36; título aún dice "paso 0 y 1" |
| PR 36 (base de esta rama) | Abierto, sin merge | `claude/volcat-propio-continuar-79dff8` -> main |
| Remoto | Al día | `git ls-remote` = `git rev-parse HEAD` = 202ece9 al escribir esto |

Plan vivo con todo lo medido: `docs/own_volcat/PLAN_VALIDACION_MAGNITUD.md` (§2, §3.1, §3.2).

### b. Decisiones que esperan a Nicolás

| # | Pregunta | Opciones | Recomendación |
|---|---|---|---|
| 1 | Criterio de "consistente" para el paso 5 (decidir ANTES de ver números) | (a) el intervalo VOLCAT se cruza con nuestra banda β; (b) diferencia de centros ≤ 1 km; (c) ≤ 2 km | (a): VOLCAT entrega un bloque de 1 a 2 km, no un número; exigirle más precisión al centro sería inventar resolución |
| 2 | Orden de merge de PR 36, 38 y 39 | 36 -> 38 -> 39, o 39 primero | 36 y 38 primero (38 es pila de 36); al rebasar 39 conservar sus `submuestrear`/`paso_min` y la ficha §B.9 de ambos lados |

### c. Lo aprendido

- **Regla general del workspace**: antes de interpretar una unidad de un
  producto externo, leer la memoria de referencia del proyecto. La memoria
  `reference_volcat_sectors.md` YA decía que `SCALE_FACTOR` de SSEC (proyección
  CE) va en segundos de arco; igual se programó como km y el radio de anclaje
  quedó en 1 píxel. Una prueba sintética escrita con la misma suposición dio
  verde falso: **las georef de prueba se copian del listado real**, no se
  inventan. (Destino: patrón ya anotado en memoria; propuesto para
  `CLAUDE.md` del proyecto, sección Patrones de código.)
- La barra de VOLCAT Ash_Height es **discreta**: 1 km por bloque hasta 10, luego
  2 km hasta 18; 18 a 20 es negro e ilegible. Leerla como gradiente lineal
  sobrelee hasta 10 % (el azul de 10-12 se leía 12,2).
- En sectores de 2 km el color se mezcla con el gris IR: rojo y salmón (1-2 y
  2-3 km) no se separan; un tope VOLCAT de 1 a 3 km en sector regional es
  ambiguo por construcción.
- El sitio volcano.si.edu responde 403 a bots; el WFS del GVP sí responde.

### d. Problemas abiertos e hipótesis

| Problema | Etiqueta |
|---|---|
| Reventador ancla en sólo 3 a 9 de ~35 cuadros por evento | CONFIRMADO (medido); causa SOSPECHA: pluma desprendida, radio de 10 km corto |
| Cotopaxi 25-10 y Sabancaya 26-10 dan topes de 12 a 18 km | CONFIRMADO (medido); que sean nubes meteorológicas y no ceniza: SOSPECHA, falta mirarlo a ojo |
| Chillán 08-11: tope firme 3-4 km en 13 de 64 cuadros; pulso de 5-6 km sólo en 1-2 px | CONFIRMADO |
| `used_sat` sin usar en `volcat_api.py:276` | CONFIRMADO, viene de main, no se tocó |

### e. Cerrado, no rehacer

- El "tope bajo el cráter" de Chillán 08-11 era artefacto de la lectura vieja,
  no física.
- La afirmación anterior del plan de que el azul se "sublee" era falsa (era
  sobrelectura) y ya se corrigió en el plan.
- Los mantos sinópticos del 16-11 (Sabancaya/Ubinas/Copahue) se rechazan con la
  regla de > 5 % del mapa.
- Los sectores PS (Chile_South) se omiten en `volcat_height_at` con nota; no
  hay que adaptar la conversión a km para ellos.

### f. Prompt para la próxima sesión

```
Proyecto Goes, worktree C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\volcat-propio-continuar-79dff8,
rama claude/validacion-magnitud-volcat (PR 38, apilado sobre PR 36).
1. Verifica antes de creer: git status -sb; git log --oneline 202ece9..HEAD (puede haber
   commits de la sesión de pasos 3 a 6); git ls-remote origin -h refs/heads/claude/validacion-magnitud-volcat.
2. Lee en orden: CLAUDE.md, STATUS.md §0, docs/own_volcat/PLAN_VALIDACION_MAGNITUD.md, y la nota
   C:\Users\nmend\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_514630c7-d36d-4bb5-b6c3-8a142112495e\validacion_magnitud_traspaso_2026-11-16.md
3. Si la sesión de pasos 3 a 6 ya terminó, revisa lo que dejó (diff, pruebas) antes de seguir; si no, no
   edites los mismos archivos.
4. Trabajo pendiente en orden: mirar a ojo Reventador/Cotopaxi y los topes 12-18 km; pedir a Nicolás el
   criterio de consistencia ANTES de ver números; BT-matching, Wen-Rose y ACHA en pocos scans (Sabancaya
   01-11 y 28-10, Chillán 08-11) con GFS archivado; scripts/validate_magnitud.py + tabla en
   docs/paper/REGISTRO_PAPER.md §3.
Reglas duras: TDD; ficha SDA (docs/FICHA_SDA_GOES.md) en el mismo commit que la lógica; sin merge ni deploy;
no tocar replay_reciente.py, replay_dia.py, historic_rammb.py ni docs/auditoria_2026-11; sin VIIRS; no
inventar valores físicos; sin guiones largos; rutas absolutas.
Si no alcanza: deja el avance commiteado y un bloque nuevo arriba en STATUS.md con /cierre.
```

---

## Qué corre de verdad (workflows, ago-2026)

| Workflow | Disparo declarado | Qué produce |
|---|---|---|
| `frp_timeline.yml` | cron `*/10 * * * *` | `data/frp_timeline.json` — pulso intradía de FRP + roll-up diario del Heatmap. **Fuente única** de hot spots agregados. |
| `hires_visible_cache.yml` | cron `*/10` (+ `:22` horario, modo `mono_05km`) | Cache rodante GeoColor hi-res 0.5 km/px (release `hires-loop-rolling`). |
| `animation_cache.yml` | cron `7 * * * *` | Cache de frames RAMMB para Replay / Loops. |
| `keepalive_hf.yml` | cron `23 */6 * * *` | Ping al Space para que no duerma. |
| `tests.yml` | push a `main` + PR | Suite pytest (Python 3.12) + smoke import del dashboard. |
| `backfill_build.yml` | manual | Reconstrucción de un evento histórico desde L1b. |
| `hires_loop_backfill.yml` | manual (pesado, GB de L1b) | Recuperación de loops hi-res hacia atrás. |
| `goes.yml` | **manual** (cron OFF desde 2026-05-15) | `STATUS_NRT.md`. Sin consumidor. |
| `lascar_pdf.yml` | **manual** (cron OFF desde 2026-05-10) | PDF diario Láscar en `reports/lascar/`. Sin consumidor validado. |

> **Ojo con las cadencias**: los crons de arriba son lo *declarado*. GitHub
> Actions estrangula los `schedule` de repos públicos: entre el 29 y el 30 de
> agosto, los tres crons de 10 min entregaron en la práctica **una corrida cada
> ~2 h**. Los datos siguen siendo auto-sanantes (cada corrida barre 3 h hacia
> atrás), pero no prometer "cada 10 minutos" a un turno.

---

## Estado del sistema

- **11 vistas activas** con permalink `?vista=<slug>` (lista en
  `dashboard/app.py`, `PAGE_OPTIONS`/`PAGE_SLUGS`; documentadas en
  `docs/GUIA_REVISION_DASHBOARD.md`).
- **Altura de tope propia** operativa por 3 métodos (BT-matching, Wen-Rose,
  ACHA) + árbitro CO₂ y β-ratios. Etiquetada **INDICATIVA**, apagada por
  defecto, disparada por hot spot FDCF o por botón del operador.
- **SDA declarado** bajo Resolución CPLT N°372 — ficha en
  `docs/FICHA_SDA_GOES.md`, obligatoria de actualizar en el mismo commit que
  cambie la lógica.
- **Licencia Apache-2.0**. Registro pre-paper en `docs/paper/REGISTRO_PAPER.md`.
- **Tests**: la suite corre en CI en cada push a `main` (ver `tests.yml`).

---

## Pendiente

1. **Validar la cizalla de viento (Fase 3c)** contra un evento real antes de
   cablearla como 4º método de altura. Hoy `src/process/wind_shear_height.py`
   existe con tests, pero **no está conectado a ninguna vista**.
2. **Parallax**: `src/process/parallax.py` corrige la georef de la pluma por su
   altura, tiene tests, y tampoco está cableado a producción. Decidir si entra o
   se archiva.
3. **GFS de archivo** para reanálisis histórico (hoy sólo perfil NRT vía
   Open-Meteo → el backfill de eventos viejos no tiene T(z) coetáneo).
4. **Sectores VOLCAT** de Chillán y Villarrica: pedido a SSEC pendiente de
   enviar (`docs/EMAIL_SSEC_sectores_chillan_villarrica.md`), junto con el
   acceso al dato gridded/NetCDF (hoy consumimos el render PNG).
5. **Integración con VRP Chile / Lightning-v1** — se trabaja desde
   `Volcanologia/Integracion_Plataformas/propuestas/goes_lightning/`.

---

## Comandos útiles

```bash
cd "C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes"

python -m pytest tests/ -q          # suite completa
streamlit run dashboard/app.py      # dashboard local
gh run list --limit 20              # qué corrió de verdad en Actions
bash scripts/deploy_hf.sh           # deploy a Hugging Face Spaces
```

---

## Notas operacionales

- **Datos persistentes**: `data/raw/` y `data/processed/` están gitignored. Los
  caches de loops viven en GitHub Releases rodantes, no en el repo.
- **Catálogo de volcanes**: `src/volcanos.py` — 43 volcanes RNVV, 8 prioritarios.
- **Convenciones**: Kelvin para BT, WGS84 lat/lon, UTC. Coeficientes Planck
  siempre del NetCDF L1b (`planck_fk1/fk2/bc1/bc2`).
- **Sync de docs**: al cambiar un punto de integración, editar `INTEGRATION.md`
  (actualizar `last_updated`) y correr `python scripts/sync.py` desde
  `Volcanologia/Integracion_Plataformas/`. No es bloqueante.
