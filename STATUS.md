# STATUS — Goes Dashboard

**Última actualización:** 2026-12-26 (cierre de S44, bloque "## 0."; el de S42 y S43 es 0-prev62; lo anterior está en [`STATUS_HISTORICO.md`](STATUS_HISTORICO.md)). Roadmap curado: 2026-08-30 (auditoría adversarial)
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

## 0. S44, 2026-12-26 (arreglos de la auditoría en main y desplegados; revisión de noche y de día; faltan los correos, activar el reloj externo y las limpiezas)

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

> Bloques anteriores (0-prev61 hacia atrás): [`STATUS_HISTORICO.md`](STATUS_HISTORICO.md).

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
