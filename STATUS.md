# STATUS — Goes Dashboard

**Última actualización:** 2026-12-28 (cierre de S47, bloque "## 0."; el de S46 es 0-prev65, el de S45 0-prev64 y el de S44 0-prev63; lo anterior está en [`STATUS_HISTORICO.md`](STATUS_HISTORICO.md)). Roadmap curado: 2026-08-30 (auditoría adversarial)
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

## 0. S47, 2026-12-28 (auditoría en Fable terminada, prueba ciega S36a enmendada, nota gris y medio píxel publicados)

### a. Todo en una pantalla

| Qué | Estado |
|---|---|
| **Hugging Face** | `build-20261228-1902-b9bcd53e`: lleva la nota gris (PR 202) y el medio píxel de RAMMB (PR 204). Aprobado por Nicolás el 28-12. La app responde; **nadie la ha mirado en pantalla** |
| PR 203 (documentos de S46) y 204 (medio píxel, 1101) | en main, aprobados por Nicolás el 28-12 |
| PR 205 | informes de la auditoría, enmienda 3 de S36a y este traspaso. **Sin fusionar.** No toca `src/` ni `dashboard/` |
| Auditoría en Fable | terminada. Empezar por `docs/own_volcat/s47_auditoria_fable/RESUMEN.md` |
| Frente A, seguir objetos VOLCAT | regla congelada (`ab651a5b`). La prueba se guarda: se abre con 10 días candidatos o se cierra el 28-02-2027 (`CRITERIO_A.md`, enmienda 1) |
| Frente B, mirar a ciegas | 9 de 10 plumas grandes y **0 de 10 del tamaño real**. Paso 1 no recomendado y no aprobado |
| Frente C, cierres de S34 a S46 | 27 hallazgos; 4 verificados, 2 de ellos graves |
| **Prueba ciega S36a** | enmienda 3: Antuco informa y no decide; Longaví necesita 8 días fuera del SE. Lo ya visto está en `DECLARACION_B.md` |
| Rutina del lunes 28-12 | orden correcto: rótulo del 15-12 en el remoto a las 15:21:11, primer GOES de ese día a las 15:23. 15-12 SIN PÍXEL. Bajada de B colgada desde las 16:26; avisada a las 22:16. **Falta ver su cierre y su PR** |

### b. Decisiones que espera Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Rotar el token de GitHub de `settings.json` y sus copias (desde S41) | Primero que todo |
| 2 | Fusionar el PR 205 (28-12) | Sí: la rutina del 04-01 debe leer la enmienda 3 desde main |
| 3 | Qué muestran las cámaras, hora de Chile: 26-12 de 19:45 a 21:10; 27-12 de 18:05 a 18:25; y para el frente A, 28-10 de 19:00 a 20:20 y 10-11 de 20:00 a 20:50 | Es lo que decide si fueron plumas |
| 4 | Reabrir la vía de 8,4 µm, que se cerró con el signo al revés (C01, 28-12) | Sí, con criterio nuevo y fondo propio de 2025. Antes, corregir el cierre en `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` |
| 5 | Mirar la app publicada: nota gris y calce de las imágenes. Nicolás pidió el 28-12 dejarlo para después, sin abrir Chrome | Cuando lo diga |
| 6 | Activar el reloj externo (26-12) | Sí |
| 7 | Prueba V1 con los meses previos a la actividad (27-12) | Ya se puede: la auditoría terminó |
| 8 | Correos, de a uno: cámaras del OVDAS (falta destinatario, 25-12), Pavolonis v8 y cotas a la RNVV | Sí, tras ver cada texto |
| 9 | Serie "% con firma de ceniza": rótulo, aviso y tendencia neutra (PR 195) | Sí |
| 10 | Área mínima para la altura propia, 0 o 12 km²; opacidad en β y bandera de calidad (PR 194) | Dejar 0; medir antes la segunda |
| 11 | Borrados del PR 187 | Empezar por los 7 PDF |
| 12 | Reserva de DIFROL; hot spots y VOLCAT en el mosaico | Sí a la reserva |
| 13 | Borrar `D:\goes_notas\s32\s32b\l1b` (0,36 GB) | Cuando falte espacio |
| 14 | Mover `D:\goes_cache` y `D:\goes_notas` a `D:\claude\goes\` | Después de medir S36a |
| 15 | Respaldo en disco externo: rama `audit/2026-11-previa-local`, `docs/cierre-2026-11-16`, `docs\auditoria_2026-11` y `-12`, `D:\goes_notas`, `D:\goes_cache` | Sí. OneDrive no está instalado: no es respaldo |
| 16 | 17 archivos sueltos en `D:\claude\goes\raiz_C\` | Revisar antes de borrar |

### c. Lo aprendido

- **Una rebaja que no se propaga vuelve como error.** S38d sacó a Antuco por el lago y S36a lo siguió usando; S39 mostró el signo de 8,4 µm y el cierre quedó igual.
- **El signo es el de la anomalía contra el despejado, no el de la resta cruda.** Vale para cualquier diferencia de bandas.
- Los agentes lanzados con `Agent` cargan el índice de memorias y el `CLAUDE.md`: no sirven como lectores ciegos de verdad ni para probar si reencuentran un defecto.
- Un lector al que se le ponen plumas parejas aprende la forma: conviene dibujarlas irregulares.
- Una bajada colgada tampoco avisa: comparar la hora del último archivo con el reloj. `s36a_bajar.py` no tiene límite de tiempo.

### d. Problemas abiertos

**CONFIRMADO:** 1102 (GeoColor de 0,5 km), 1008, 1009, 1011, 1012, 1013 y 1014; botón Atrás; 529, 128 y 418; `LIMITE_H`; loop, GeoTIFF en QGIS y tira de altura con pluma
real, sin ver. **CONFIRMADO:** el mapa nacional queda con 1,4 km de error, sin investigar.
**CONFIRMADO:** S36a lleva 3 de 8 días fuera del SE en Chillán y 2 en Longaví al 27-12: lo probable es alargar al 28-02 o NO DECIDIBLE.
**SOSPECHA:** el GFS se queda corto con viento débil en la cumbre: los objetos del 28-10 y 10-11 iban a 5 a 9 m/s y el modelo daba 1,3 a 1,6.
**SIN VERIFICAR:** 23 hallazgos de C (8 de gravedad 3) y V01 a V05: entrada de la próxima auditoría.
**No medir S34b antes del 01-02-2027**, aunque llegue a su gatillo.

### e. Cerrado, no rehacer

- Mirar secuencias de 2026 a ojo para la pluma diaria: el lector no ve ninguna del tamaño real.
- Otra auditoría general de la línea VOLCAT.
- Lo de S46 §e: ampliar el disco de 10 km y exigir 2 cuadros en 30 min.

### f. Prompt para la próxima sesión

```text
Título: S48 Goes: <tema>
Carpeta: C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes. Traspaso: STATUS.md §0 (rama claude/s47-coordinacion, PR 205, si no está en main).
Eres la coordinadora de Goes: dashboard GOES-19 de ceniza para Chile y programa VOLCAT propio. No invoques /retomar: verifica tú y sigue.
Verifica: git fetch, gh pr list, Tests en main, el build que muestra la app y si el PR 205 se fusionó.
Trabajo, en orden:
1. Rutina del lunes 28-12: que haya terminado la bajada de B, escrito su bloque y abierto su PR. Puede chocar con el PR 205 en los ESTADO.md de S36a y S34b.
2. Decisiones de STATUS §0.b, de a una, partiendo por el token y el PR 205.
3. Con el sí de Nicolás: corregir el cierre de 8,4 µm y escribir el criterio de su prueba nueva; después 1102.
4. El 04-01 la rutina toma la pasada del 18-12. Frente A: contar días candidatos sin mirar el movimiento.
Listo cuando: la rutina esté cerrada y revisada, y cada decisión tenga respuesta o siga anotada.
Reglas: fusionar, desplegar y borrar sólo con el sí directo de Nicolás en tu sesión; de Chillán desde el 25-11-2026 sólo VOLCAT, viento y cámaras hasta el
01-02-2027, y lo que se vea va a docs/own_volcat/s36a_repeticion_viento/DECLARACION_B.md; no abrir los cuadros de prueba del frente A; no tocar
D:\vrp-trabajo; D: con 6,5 GB libres o más; unidad = día; sin VIIRS ni polares en el panel; umbrales sólo con decisión de Nicolás; nada del registro del OVDAS ni
imágenes de SSEC al repo, que es público; sin citas de Nicolás en git; sin guiones largos ni medios; lo pesado por C:\dev\turno_cpu\turno.py.
Si no alcanza: deja cada línea con su estado en STATUS.md §0.
```

---

## 0-prev65. S46, 2026-12-28 (VOLCAT en Chillán el 26 y 27-12, nota gris en main sin desplegar, plan de auditoría en Fable aprobado)

### a. Todo en una pantalla

| Qué | Estado |
|---|---|
| PR 201 (cierre de S45) y 202 (nota gris) | en main (`ecec612f`, `50f119a8`), aprobados por Nicolás el 27 y 28-12; `Tests` en verde sobre `50f119a8` |
| **Hugging Face** | sigue en `build-20261227-1154-656d5499`: **sin** la nota gris. Despliegue pendiente, no aprobado al 28-12 |
| VOLCAT en Chillán, 26 y 27-12 | seguimiento terminado, sin confirmar con cámaras. Cinco casos con hora en `D:\goes_notas\s45\volcat_chillan_2712\RESULTADO.md` |
| Radio de la señal VOLCAT | medido: el disco sigue en 10 km (`docs/own_volcat/s46_radio_volcat/`) |
| Auditoría en Fable | plan en `docs/own_volcat/s47_auditoria_fable/PLAN.md`; frentes A, C y paso 0 de B aprobados por Nicolás el 28-12. **Nada lanzado** |
| Este cierre y el plan | rama `claude/s46-plan-auditoria-fable`, sin PR |
| Rutina del lunes 28-12 | **cortada a las 08:31 (Chile)** a media bajada; retomada a las 15:25 y corriendo al cerrar. El orden se respetó: al cortarse, el 15-12 no tenía rótulo ni lectura de GOES |
| Limpieza | 108 sesiones de Goes archivadas, ninguna borrada; 8 worktrees quitados, unos 1,5 GB. El 28-12 a las 15:20: C: 12,5 GB, D: 13,7 GB |
| Reloj externo | sin activar: `reloj.yml` sólo tiene la corrida manual del 26-12 |

### b. Decisiones que espera Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Rotar el token de GitHub de `settings.json` y sus copias (desde S41) | Primero que todo |
| 2 | Desplegar main con la nota gris (28-12) | Sí: el turno todavía ve verde |
| 3 | Fusionar este cierre y el plan, sólo documentos (28-12) | Sí |
| 4 | Qué muestran las cámaras (27-12): caso B, 26-12 de 19:45 a 21:10, y caso E, 27-12 de 18:05 a 18:25, hora de Chile; y a qué altura está la acumulación del 27-12, 5 km por confirmar | Es lo que decide si fueron plumas |
| 5 | Activar el reloj externo (26-12) | Sí |
| 6 | Corrimiento de medio píxel de RAMMB (27-12) | Arreglarlo: mueve todas las imágenes |
| 7 | Prueba V1 con los meses previos a la actividad (27-12) | Después de la auditoría |
| 8 | Correos, de a uno: cámaras del OVDAS (falta destinatario, 25-12), Pavolonis v8 y cotas a la RNVV | Sí, tras ver cada texto. El frente A puede dar una pregunta mejor para Pavolonis |
| 9 | Serie "% con firma de ceniza": rótulo, aviso y tendencia neutra (PR 195) | Sí |
| 10 | Área mínima para la altura propia, 0 o 12 km²; opacidad en β y bandera de calidad (PR 194) | Dejar 0; medir antes la segunda |
| 11 | Borrados del PR 187 | Empezar por los 7 PDF |
| 12 | Reserva de DIFROL; hot spots y VOLCAT en el mosaico | Sí a la reserva |
| 13 | Borrar `D:\goes_notas\s32\s32b\l1b` (0,36 GB) | Sí, cuando falte espacio. Los 8 worktrees de este punto ya se quitaron |
| 14 | Mover `D:\goes_cache` y `D:\goes_notas` a `D:\claude\goes\` | Después del 01-02-2027 |
| 15 | Respaldo en disco externo: rama `audit/2026-11-previa-local` (5 commits), `docs/cierre-2026-11-16` (2), `docs\auditoria_2026-11` y `-12`, `D:\goes_notas`, `D:\goes_cache` | Sí. OneDrive no está instalado: no es respaldo |
| 16 | 17 archivos sueltos en `D:\claude\goes\raiz_C\`, dejados por otra sesión sin confirmar | Revisar antes de borrar |

### c. Lo aprendido

- **Mirar los recortes, no sólo el lector.** `leer.py` decía "sin detección" con un objeto de VOLCAT a 23 km del cráter. De ahí salió la nota gris.
- VOLCAT marca casi sólo cerca de volcanes: que no marque en otras partes **no** descarta nube.
- Una rutina cortada no avisa: queda "stopped" y nadie la retoma. Revisar con `list_task_runs` el mismo día.
- El lector con texto en el PNG: el título con la hora se cuela como marca al restar lo fijo.
- **Qué trabó:** corte de internet y reinicio el 27-12, fila de CPU ocupada por otros proyectos y una sesión que se cargó de contexto.
  Se evita dejando la suite completa a `Tests` en el PR y sin pedir listas largas de sesiones.

### d. Problemas abiertos

**CONFIRMADO:** los de S45 §d siguen abiertos (0-prev64): 1101 medio píxel, 1102, 1008, 1009, 1011, 1012, 1013 y 1014; botón Atrás; 529, 128 y 418; `LIMITE_H`;
descarga de loop, GeoTIFF en QGIS y tira de altura con pluma real, sin ver.
**CONFIRMADO:** Planchón-Peteroa dio "detecta" en 6 cuadros de la tarde del 27-12 con píxeles sueltos que saltan de lugar.
**SOSPECHA:** los objetos del 27-12 de 12:20 a 13:20 y de 19:00 a 20:00 (Chile) son plumas desprendidas. A favor, rumbo y rapidez del viento; en contra,
altura de VOLCAT bajo la cumbre. **SOSPECHA:** Planchón-Peteroa es ruido. **SOSPECHA:** el objeto de las 14:20 a 15:30 es nube de tarde.
**Sin ver:** la nota gris en la app publicada; en la pared, si la franja VOLCAT más larga cabe en una línea.

**Prueba ciega S36a, declarar antes del 01-02-2027:** además de lo de S45, en S46 se vio el fondo infrarrojo de los PNG de VOLCAT de Chillán del 26 y 27-12, y se
contó su señal VOLCAT de diciembre. Nadie leyó L1b, BTD, Ash RGB ni ACMF de esos días.

### e. Cerrado, no rehacer

- Ampliar el disco de 10 km: a 30 km las falsas alarmas suben de 0,96 a 3,16 % de los volcán-días (55 días, 19 volcanes); ningún radio cumplió.
- Exigir 2 cuadros en 30 min: pierde los dos objetos que motivaron la prueba.
- Otra auditoría general de la línea VOLCAT: ya hubo cuatro (S15, S19i, S28b, S33).

**En vuelo al cerrar:** la rutina del lunes, retomada a las 15:25 (sesión "Goes VOLCAT propio: rutina semanal (lunes)", worktree `volcat-rutina`, con archivos sin commit).

### f. Prompt para la próxima sesión

```text
Título: S47 Goes: auditoría en Fable y coordinación
Carpeta: C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes. Traspaso: STATUS.md §0 (rama claude/s46-plan-auditoria-fable si no está en main).
Eres la coordinadora de Goes: dashboard GOES-19 de ceniza para Chile y programa VOLCAT propio. No invoques /retomar: verifica tú y sigue.
Verifica: git fetch, gh pr list, Tests en main, reloj.yml y el build que muestra la app.
Trabajo, en orden:
1. Rutina del lunes 28-12 (list_task_runs, worktree volcat-rutina): comprueba con git que el rótulo del 15-12 se empujó ANTES de leer GOES. Si sigue
   cortada, retómala. No abras la ventana B.
2. Auditoría en Fable: docs/own_volcat/s47_auditoria_fable/PLAN.md. Aprobados el 28-12: frentes A y C, y sólo el paso 0 de B. Lee antes
   GUIA_MAESTRA_AUDITORIAS.md y GUIA_PROMPTING_prompting-claude-fable-5-2.md. Sube el criterio de cada frente antes de lanzar, comprueba que el modelo
   sea Fable de verdad, a lo más dos agentes a la vez, y verifica cada hallazgo grave con contexto limpio. B paso 1 necesita pasar su compuerta.
3. Pide a Nicolás lo que muestran las cámaras en los casos B y E (STATUS §0.b, punto 4).
4. Con su sí: desplegar main y mirar la nota gris en la app; fusionar el cierre de S46; PR del medio píxel (1101).
5. Las demás decisiones de §0.b, de a una. El 04-01 la rutina toma la pasada del 18-12.
Listo cuando: la rutina esté revisada, A y C tengan informe verificado, B tenga su compuerta y Nicolás haya recibido el resumen.
Reglas: fusionar, desplegar y borrar sólo con el sí directo de Nicolás en tu sesión; de Chillán desde el 25-11-2026 sólo VOLCAT, viento y cámaras hasta el
01-02-2027; no tocar D:\vrp-trabajo; D: con 6,5 GB libres o más; unidad = día; sin VIIRS ni polares en el panel; umbrales sólo con decisión de Nicolás; nada
del registro del OVDAS ni imágenes de SSEC al repo, que es público; sin citas de Nicolás en git; sin guiones largos ni medios; lo pesado por
C:\dev\turno_cpu\turno.py. Recuérdale rotar el token de GitHub.
Otras sesiones: "S1 Workspace" ordena el disco.
Si no alcanza: deja cada línea con su estado en STATUS.md §0.
```

---

## 0-prev64. S45, 2026-12-27 (auditoría nocturna de los arreglos de S44; PR 198, 199 y 200 en main y desplegados; caso de hoy en Chillán con VOLCAT, abierto)

### a. Todo en una pantalla

| Qué | Estado |
|---|---|
| PR 198, 199 y 200 | en main (`656d5499`), aprobados por Nicolás el 26 y 27-12; `Tests` en verde sobre `656d5499` |
| Hugging Face | `build-20261227-1154-656d5499`, aprobado por Nicolás el 27-12. Vistas: pared de Láscar, Modo Evento, BTD en Loops; Series abre, sin calcular. **Sin mirar:** mosaico y Heatmap, porque muestran Nevados de Chillán |
| Auditoría nocturna | dos auditores sin contexto, 42 hallazgos, ninguno de gravedad 5. Los 19 de gravedad 3 o 4, comprobados: 11 corregidos, 8 abiertos (§d). `D:\goes_notas\s45\auditoria\RESULTADO.md` |
| Suite | en local, 1.362 pasan, 2 omitidas y 1 falla de un rótulo, corregida; completa en verde en GitHub |
| Reloj externo | listo, con el PR 199 dentro; **falta que Nicolás cree el token y el trabajo en cron-job.org** (`CRON_EXTERNO.md`) |
| VOLCAT en Chillán, 26 y 27-12 | leído el 27-12 a las 12:03 UTC: de 130 cuadros desde el 26-12 06:10, **6 marcan un objeto en el cráter** (26-12 16:20, 19:50, 23:00, 23:20 y 23:30; 27-12 00:00 UTC), de 12 a 28 km², tope de 3 a 4 km. De 00:10 a 11:30 UTC, ninguno. Lector y PNG en `D:\goes_notas\s45\volcat_chillan_2712\` |

### b. Decisiones que espera Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Rotar el token de GitHub de `settings.json` y sus copias (desde S41) | Primero que todo |
| 2 | Activar el reloj externo (26-12) | Sí: el 27-12 el GeoColor de 0,5 km iba 85 min atrás |
| 3 | Fusionar el PR de este cierre (sólo documentos) | Sí |
| 4 | Corrimiento de medio píxel de RAMMB (27-12) | Arreglarlo primero: es corto y mueve todas las imágenes |
| 5 | Prueba V1 con los meses previos a la actividad (27-12) | Sí, con criterio y poder escritos antes de leer 2026 (§f, punto 5) |
| 6 | Quién envía el correo de las cámaras del OVDAS y a quién (25-12) | Lo envía Nicolás; pedir 2 o 3 días completos y no 12 |
| 7 | Correo a Pavolonis (v8) y aviso de cotas a la RNVV | Sí, uno por uno, tras ver cada texto |
| 8 | Serie "% con firma de ceniza": rótulo, aviso y tendencia neutra (PR 195) | Sí |
| 9 | Área mínima para dar altura propia: 0 o 12 km² | Dejar 0 |
| 10 | Opacidad en β y bandera de calidad (PR 194) | Medir antes contra el control positivo |
| 11 | Borrados del PR 187: código sin uso, PDF con derechos, ramas | Empezar por los 7 PDF; repetir el inventario antes |
| 12 | Reserva de DIFROL en los mapas; hot spots y VOLCAT en el mosaico | Sí a la reserva; lo otro puede esperar |
| 13 | Quitar 8 worktrees de S37 a S44 (1,6 GB en C:) y `D:\goes_notas\s32\s32b\l1b` (0,37 GB) | Sí. Comprobado el 27-12: todo en main, sin cambios, `settings.local.json` idénticos |
| 14 | Mover `D:\goes_cache` y `D:\goes_notas` a `D:\claude\goes\` | Después del 01-02-2027: 266 scripts y la rutina de los lunes usan esas rutas |
| 15 | Respaldar en disco externo lo que sólo está en este PC: 5 commits de la rama `audit/2026-11-previa-local`, `docs\auditoria_2026-11` y `-12`, los correos y el registro del OVDAS | Sí. Nunca a GitHub |

### c. Lo aprendido

- Simular la falla de cada fuente y mirar el texto que queda en pantalla encontró lo que leer el código no vio. Va a la memoria del proyecto.
- El dato viejo engaña más que el que falta: casi todos los verdes falsos venían de una hora calculada en otro lado. Reglas nuevas en `CLAUDE.md`.
- `data/frp_timeline.json` y `data/calor_nocturno.json` incluyen Nevados de Chillán: filtrarlo antes de imprimir.
- **Qué trabó:** la memoria del PC, compartida con otros proyectos (la suite esperó turno), y las pruebas en cola en GitHub.

### d. Problemas abiertos

**CONFIRMADO**, gravedad 3 (números de la auditoría):
- 1101: toda imagen de RAMMB cae medio píxel al noroeste: 1,6 a 2,0 km en Ash y SO2, 3,2 a 4,0 km en el mapa nacional. Focos y triángulo van bien. `src/fetch/rammb_slider.py`, falta restar 0,5 a `src_col` y `src_row`.
- 1102: el GeoColor de 0,5 km se pinta como rectángulo: 0,3 a 1,3 km de corrimiento en el cráter. Pasar por `src/process/malla_latlon.py`.
- 1008: tiles faltantes sin texto en Chile, Nacional, grilla y Evento. 1009: una falla queda en caché hasta 2 h para ese scan.
- 1011: mapas de VOLCAT por zona no se refrescan. 1012: un tile caído baja la serie de Ash. 1014: un foco nuevo tarda hasta 15 min en la pared si RAMMB no publica.
- 1013: VOLCAT cae a GOES-18 sin decirlo (visto en el código, no ocurrido).

**SOSPECHA:** los 23 hallazgos de gravedad 1 y 2 no tienen segunda verificación (salvo 1105, corregido).

**De antes, siguen abiertos:** botón Atrás del navegador; 529, 128 y 418 en `dashboard/`; descargar un loop desde la app publicada, GeoTIFF en QGIS y tira de altura con pluma real, sin ver; `LIMITE_H` de 24 a 2 o 3 h cuando el reloj ande; aviso a la RNVV por Corcovado y Hornopirén.

**Prueba ciega S36a, declarar antes de medir el 01-02-2027:** el 27-12 los dos auditores y la coordinadora vieron, al listar la serie FRP, conteos de Nevados de Chillán de fines
de diciembre; y se leyó la señal de VOLCAT del 26 y 27-12 (§a). Nadie leyó L1b, BTD ni ACMF de esos días. El 28-12 y 04-01 la rutina baja los datos sin abrirlos.

### e. Cerrado, no rehacer

- "Sin la planilla de cámaras no hay con qué comparar": exagerado. Los meses de 2026 anteriores al 15-06 no se han usado; sirven para saber si el cráter cambió con la erupción, **no** para reconocer cada pulso (el cráter cambia solo 0,0065 entre cuadros y la emisión mediana suma 0,0010, S42d).
- Cuentas que la auditoría dio por buenas contra una implementación propia: navegación, paralaje, malla, GeoTIFF, FDCF, recetas RGB, GFS, Wen-Rose, sol, paso a 2027. Tabla en `D:\goes_notas\s45\auditoria\B\INFORME.md`.
- La leyenda de la BTD de RAMMB: magenta es negativo y rojo positivo, medido contra C13 y C15 del 10-11-2026.

**En vuelo al cerrar:** nada de esta sesión. La rutina de los lunes corre el 28-12 a las 08:09 (Chile).

### f. Prompt para la próxima sesión

```text
Título: S46 Goes: VOLCAT hoy en Chillán y coordinación
Carpeta: C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes. Traspaso: STATUS.md §0 (rama claude/s45-cierre si su PR sigue abierto).
Eres la coordinadora de Goes: dashboard GOES-19 de ceniza para Chile y programa VOLCAT propio. No invoques /retomar: verifica tú y sigue.
Verifica: git fetch, gh pr list, Tests en main, reloj.yml y el build que muestra la app.
Trabajo, en orden:
1. HOY 27-12, a pedido de Nicolás: seguir lo que VOLCAT muestra en Nevados de Chillán durante el día. Corre
   python -B D:\goes_notas\s45\volcat_chillan_2712\leer.py 30   y repítelo cada hora o dos hasta la tarde. Entrega: horas con señal, área, tope,
   hacia dónde va, viento GFS sobre la cumbre, y los cuadros para mirar. Mira los PNG: la señal sola no distingue pluma de nube.
   Pide a Nicolás qué ven las cámaras a esas horas, y confirma la altura que quiso decir (escribió 5 metros; quizás son 5 km).
   SÓLO VOLCAT, viento y cámaras: no leas L1b, BTD, Ash RGB ni ACMF de Chillán de hoy, porque el 27-12 está en la ventana ciega de S36a.
   Si Nicolás quiere probar el detector propio hoy, explícale antes que eso gasta la prueba del 01-02-2027 y espera su decisión.
2. PR del cierre de S45: pedir el sí.
3. Reloj externo: si ya está activado, comprobar 10 min y que FRP, calor nocturno e hi-res queden al día. Si no, recordarlo una vez.
4. Lunes 28-12: revisar que la rutina rotule y empuje antes de leer GOES (pasada del 15-12); el 04-01, la del 18-12.
5. Con el sí de Nicolás: PR del medio píxel (1101) con prueba de disco sintético; después 1102. Prueba V1: abril y mayo de 2026 contra 2025, corte antes
   del 15-06-2026, Antuco y Longaví de control, criterio y poder empujados antes de leer 2026.
6. Correos, de a uno: D:\goes_notas\s44\s44_correos\. Decisiones de STATUS §0.b, de a una.
Listo cuando: el seguimiento de hoy esté escrito con sus horas, el lunes 28 revisado y cada decisión con respuesta.
Reglas: fusionar, desplegar y borrar sólo con el sí directo de Nicolás en la sesión que lo hace; no abrir S36a antes del 01-02-2027; no tocar
D:\vrp-trabajo; D: con 6,5 GB libres o más; unidad = día; sin VIIRS ni polares en el panel; umbrales sólo con decisión de Nicolás; nada del registro del
OVDAS ni imágenes de SSEC al repo, que es público; sin citas de Nicolás en git; sin guiones largos ni medios; pruebas pesadas con C:\dev\turno_cpu\turno.py.
Otras sesiones: "S1 Workspace" ordena el disco y ya tiene la clasificación de Goes.
Si no alcanza: deja cada línea con su estado en STATUS.md §0.
```

---

## 0-prev63. S44, 2026-12-26 (arreglos de la auditoría en main y desplegados; revisión de noche y de día; faltan los correos, activar el reloj externo y las limpiezas)

### a. Todo en una pantalla

| Qué | Estado |
|---|---|
| PR 177 y 184 a 197 | en main (`1a7f29d9`), aprobados por Nicolás el 26-12; `Tests` en verde sobre `f38ee79f`, en cola sobre `1a7f29d9` |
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
- **Disco:** worktrees de S37 a S41 limpios, con todo en main y `settings.local.json` iguales al de la carpeta principal (comprobado el 26-12): cerca de 1 GB, se quitan con el sí de Nicolás. Los de S42 a S44 se van al archivar sus sesiones.

### d. Cuidado con la prueba ciega S36a

El 26-12 se cargaron en la app vistas de zona, nacionales y de sala que incluyen Nevados de Chillán, y el conteo nacional de VOLCAT y de cráteres con nube,
que lo cuenta entre los 44. Nadie las analizó para ese volcán. No se abrió S36a ni S35a. Declararlo, junto con lo de 0-prev62 §c, antes de la medida del 01-02-2027.

### e. Lo aprendido

- Un sí reenviado por otra sesión no autoriza una fusión: se pide directo a Nicolás.
- GitHub puede declarar en conflicto una rama que git une sin choque: se pone la rama al día con main y se fusiona.
- La sala se revisa con `?vista=guardia&fullscreen=1&tv=1`; sin `fullscreen=1` parece rota y no lo está.

### f. Decisiones que espera Nicolás

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | Activar el reloj externo: token de 90 días y trabajo en cron-job.org (`CRON_EXTERNO.md`) | Sí, es lo que más atrasa los datos del turno |
| 2 | Destinatario del correo de cámaras del OVDAS, y enviarlo (desde el 25-12) | Sí: es lo único que reabre Chillán |
| 3 | Enviar el correo a Pavolonis (v8) y el aviso de cotas a la RNVV | Sí, uno por uno, tras ver cada texto |
| 4 | Rotar el token de GitHub de `settings.json` y sus copias (desde S41) | Primero que todo |
| 5 | Serie "% con firma de ceniza": rótulo, aviso y tendencia neutra (texto en el PR 195) | Sí: llegó a 66 % en lugares sin volcán |
| 6 | Área mínima para dar altura propia: 0 o 12 km² | Dejar 0: con 12 km² reciben altura 8 erupciones y no 12 |
| 7 | Opacidad en β y descarte por bandera de calidad (PR 194) | Medir antes contra el control positivo |
| 8 | Borrados del PR 187: código sin uso, PDF con derechos, ramas | Empezar por los 7 PDF; repetir el inventario antes |
| 9 | Reserva de DIFROL en los mapas; hot spots y VOLCAT en el mosaico | Sí a la reserva; lo otro puede esperar |

### g. Cerrado, no rehacer

- "Corcovado y Macá tienen las cotas intercambiadas": falso. Terreno Copernicus de 30 m: 2.072 y 2.301 m.
- Achicar los mapas de la grilla para que quepa el pie: costaba 80 px de alto (457 a 377).
- Arreglar el botón Atrás recargando la página: queda atrapado; exige rediseñar cómo se escribe la URL.
- **Qué trabó:** un sí reenviado no vale para fusionar, así que las fusiones esperaron a que Nicolás respondiera aquí; y una sesión creada por otra no puede
  abrir hijas sin una orden directa. Se evita pidiéndole el sí en la sesión que lo va a usar.

### h. En vuelo al cerrar (26-12, 19:37 UTC)

- En cola en GitHub, sin resultado: `Tests` sobre `1a7f29d9` y la prueba en seco del reloj (corrida 51997838148). Los cambios desde `f38ee79f`, que quedó en
  verde, son el reloj y `STATUS.md`.
- Los robots de FRP, calor nocturno, hi-res y animación corrieron en verde el 26-12 después de la fusión del PR 196.
- Borradores de correo y notas de S42 a S44: `D:\goes_notas\s44\` (los correos en `s44_correos\`). Internos: no van a git.

### i. Prompt para la próxima sesión

```text
Título: S45 Goes: coordinadora
Carpeta: C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes. Traspaso: STATUS.md §0.
Eres la coordinadora de Goes: dashboard GOES-19 de ceniza para Chile y programa VOLCAT propio. No invoques /retomar: verifica tú y sigue.
Verifica: git fetch, gh pr list, última corrida de Tests en main y de reloj.yml, y el build que muestra la app.
Trabajo, en orden:
1. Reloj externo. Si Nicolás ya creó el token y el trabajo en cron-job.org: comprueba que reloj.yml corra cada 10 min y que FRP, calor nocturno e hi-res
   queden al día; después propone bajar LIMITE_H de 24 a 2 o 3 h. Si no, recuérdaselo una vez.
2. Correos, de a uno: D:\goes_notas\s44\s44_correos\. Muestra destinatario, asunto y texto completo antes de cada uno. Nada de eso va a git.
3. Rutina de los lunes (S35a): el 28-12 le toca la pasada del 15-12 y el 04-01 la del 18-12. Revisa que rotule y empuje antes de leer GOES.
4. Decisiones de STATUS §0.f, de a una.
5. App: descargar un loop de verdad, GeoTIFF en QGIS y la tira de altura si hay una erupción con ceniza.
6. Chillán: nada nuevo hasta que vuelva la planilla de cámaras.
Listo cuando: el reloj esté comprobado, cada correo tenga respuesta de Nicolás y el lunes 28 esté revisado.
Reglas: fusionar, desplegar y borrar sólo con el sí directo de Nicolás en la sesión que lo hace; no abrir S36a antes del 01-02-2027 ni usar Chillán
como caso de prueba; no tocar D:\vrp-trabajo; D: con 6,5 GB libres o más; unidad = día; sin VIIRS ni polares en el panel; umbrales sólo con decisión de
Nicolás; nada del registro del OVDAS ni de SSEC al repo, que es público; sin citas de Nicolás en git; sin guiones largos ni medios.
Si no alcanza: deja cada línea con su estado en STATUS.md §0.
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
