# S39: qué del Goes en D: sigue en uso y qué se puede borrar (10-12-2026)

Pedido de Nicolás (09 y 10-12): no mover datos de disco, sino terminar lo que los usa y borrar lo que ya no haga falta.
**Hecho el 10-12 con su sí** (sección 4): se borraron 6,46 GB reproducibles y el paquete de Mauna Loa (1,26 GB); lo de
SSEC que sirve al correo a Pavolonis se conserva.

## 1. Cómo se decidió qué está vivo

Lo vivo son las líneas que todavía corren o esperan un dato: S35a (rótulo final desde el 31-01-2027), S36a (medida única
desde el 01-02-2027), la rutina semanal (bajada ciega de B, cosecha de VOLCAT y conteo de la vía 3), S38 (espera las
notas de las cámaras) y S33b (espera la planilla del OVDAS). El dashboard y las pruebas (`src`, `tests`, `dashboard`)
no leen nada de D:.

Como las cadenas de importación son largas (S35a importa S34c y S20b; S36a importa S35e), no bastó con buscar rutas en
el código: se corrieron los procesos vivos con un trazador (`scripts/trazar.py`, gancho de auditoría de Python que anota
cada archivo de D: que se abre o se lista):

| Corrida | Resultado | Lo que abrió en D: |
|---|---|---|
| `s35a_medir.py` | repite lo commiteado (retro 25-10, 08-11, 27-11, 28-11 SIN PÍXEL; línea base roja OK) | `s35\s35a`, `s20b`, `s22\s22b`, `s23\s23b`, `s25\s25a`, `local_f3a7d295\cache_rescatada`, `goes_cache\etapa3_chillan` |
| `s36a_medir.py reproducir` | LÍNEA BASE ROJA DE CÓDIGO: PASA | `s35\s35e`, `s22\s22b`, `s23\s23b`, `s25\s25a` y los mismos comunes |
| `s36a_medir.py paso0 B` (sólo viento, permitido) | 12 días, 1 fuera del SE, como el 07-12 | `s36\s36a\gfs` |
| `s34b_contar.py 2026-12-06` | igual que lo commiteado | `s22\volcat_png`, `s22\s22b`, `s32\s32c` |

Se agregó por lectura del código lo que no se puede correr hoy: el paso 2 del 03-12 (S35a, el 15-12) busca escenas en
`s20b`, `s21\a1`, `s21\a2` y `s31\s31g`; S38 lee `s36\s36e`, `s36\s36a\gfs`, `s31\s31d`, `s27\s27a` y `s38`; S33b lee
`s26\s26a` y `s33\s33b`. Trazas en `resultados/traza_*.json`.

## 2. Los tres grupos (`scripts/grupos.py`, inventario en `resultados/inventario_D_2026-12-10.csv`)

| Grupo | Tamaño | Qué es | Propuesta |
|---|---|---|---|
| **Vivo** | 6,0 GB | lo de la sección 1, más la copia de `volcat_validacion` y las tablas y eventos de SSEC de `busqueda_2026-11-20` | no tocar hasta que terminen S35a, S36a y la rutina (01-02-2027) |
| **Reproducible sin uso vivo** | 6,46 GB en 106.904 archivos | cubos y cachés de GOES L1b, ACMF y GFS (S3 de NOAA, se pueden volver a bajar) y figuras derivadas de líneas cerradas (S17 a S31, H12, H13, S36c...) | **borrar con tu sí**. Lista exacta: `D:\goes_notas\BORRADO_propuesto_2026-12-10.csv` |
| **Única copia** (SSEC) | 16,0 GB | PNG de VOLCAT y paquetes de SSEC, que SSEC borra o reemplaza | **decidir aparte**; ver sección 3 |
| Documentos | 0,8 GB | PDF de bibliografía | dejar |

Del grupo reproducible sólo se borran archivos de datos (`.npz`, `.npy`, `.tif`, `.pkl`, `.data`, `.header` y PNG de
figuras). Se quedan guiones, notas, JSON, CSV y logs, todo lo de SSEC (`.nc`, `.zip`, `.config`) y los PNG de VOLCAT
de `h12_datos` y `h13\shim` (sólo una parte está repetida en carpetas vivas: 282 de 822 y 141 de 411).

**Hallazgo que cambió el borrado.** Dentro de `local_f3a7d295\h12_datos\trabajo` hay 11 uniones de Windows
(junctions); cuatro apuntan a `cache_rescatada`, que S35a y S36a leen hoy. Python las recorre como carpetas normales, así
que el primer ensayo habría borrado datos vivos (salía 1.319 MB en `h12_datos` contra 810 MB reales). El script ya no
entra a uniones ni enlaces; el ensayo corregido da 0 rutas dentro de carpetas vivas.

## 3. Lo que es única copia (no se puede volver a bajar igual)

Comprobado por firma MD5 contra las carpetas vivas y contra el original de `volcat_validacion` en C:.

| Carpeta | Tamaño | Qué es | Repetido en otra parte | Quién la usaba |
|---|---|---|---|---|
| `D:\goes_notas\s32\s32b\volcat` | 6,4 GB | PNG de VOLCAT de otros volcanes (Fuego, Sabancaya, Reventador, Popocatépetl, Puracé, Santa María, Ecuador) | 304 de 56.665 | S32b, cerrada (NO reproduce) |
| `D:\goes_notas\s16\modo_dia` | 5,3 GB | resto del paquete de SSEC de Fuego (HDF, NetCDF), ya recortado en S28 | no | H18 y H16, cerradas |
| `D:\goes_cache\volcat_test_mauna_loa\paquete.tar.gz` | 1,3 GB | caso de prueba de SSEC con URL y MD5 en su LEEME (se baja de nuevo mientras SSEC lo publique) | no | C2b, H15, PR 75 a 77, cerradas |
| `D:\goes_notas\s23\volcat_png` | 1,2 GB | PNG de VOLCAT de Chillán 25-10 a 27-11 | 0 de 2.847 | S23, cerrada |
| `D:\goes_notas\s17\paquetes` | 0,6 GB | paquetes de SSEC de Fukutoku y Kirishima | no | S17, cerrada |
| `D:\goes_cache\h13\png` | 0,6 GB | PNG de VOLCAT de Chillán 22-10 a 14-11 | 619 de 1.394 | H13, cerrada |

Ninguna corrida viva las abre (sólo guiones de líneas cerradas: S23b, S24, S25a). Son registro de lo que VOLCAT mostró
en esas fechas y SSEC no lo guarda; la de Chillán (`s23\volcat_png`, `h13\png`) es la única copia de los cuadros de
octubre y noviembre de 2026 que no están en `s22\volcat_png`.
La primera recomendación (borrar `s32b\volcat`, `s16\modo_dia` y `s17\paquetes`) **se retiró** tras barrer todas las
líneas abiertas o en pausa de `STATUS.md` y de la memoria (sección 5): las tres son la evidencia del correo a Pavolonis,
que está en pausa por decisión de Nicolás (07-12), no cerrado. El correo v7 cita Sabancaya contra Reventador y Fuego
(`s32b`); la pregunta del correo es la vía pluma (ASHPLUMEPUFF), cuyos umbrales salen de los logs de Kirishima
(`s17\paquetes`); y S17 dejó escrito para Fuego (`s16\modo_dia`) "esperar a la respuesta de Pavolonis".

## 4. Lo que se hizo (10-12-2026, con el sí de Nicolás: "lo que creas que ya no se va a usar o lo que sea reproducible,
solo si ya no lo usaremos por un tiempo")

| Qué | Tamaño | Registro |
|---|---|---|
| Grupo reproducible de líneas cerradas | 106.904 archivos, 6,46 GB, 0 errores | `D:\goes_notas\BORRADO_2026-12-10_manifiesto.csv` |
| `D:\goes_cache\volcat_test_mauna_loa\paquete.tar.gz` (ninguna línea abierta lo usa; URL y MD5 en su LEEME) | 1,26 GB | nota agregada al LEEME |
| Se conserva | `s16\modo_dia`, `s32b\volcat`, `s17\paquetes` (correo), `s23\volcat_png` y `h13\png` (respaldo pedido por Nicolás), `busqueda_2026-11-20` (eventos de SSEC) | |

Comprobado después: las 372 rutas que abrieron S35a, S36a y la cuenta de S34b siguen todas en su lugar, y
`cache_rescatada` (destino de las uniones) tiene sus 1.107 archivos. D: libre: 10,5 GB antes, **16,2 GB** después.

## 5. Barrido de líneas abiertas (subagente de sólo lectura, citas comprobadas a mano)

Fuera de las vivas de la sección 1, quedan abiertas o en pausa: el correo a Pavolonis (datos: sección 3 y
`busqueda_2026-11-20`); la vía 7, 3,9 µm de día (pediría C07 y C02 nuevos); las vías 4, 6 y 8 de
`s35c_mapa_vias/INFORME.md`, en espera de la decisión de pausar vías nuevas; la prueba de 100 m con la próxima Landsat
despejada (STATUS "Pendiente sin tarea: Landsat 8 del 12-12"; usa `s20b`, `s21\a1`, `s21\a2` y `s31\s31g`, que se
conservaron); la Fase 1 del plan VOLCAT propio; y pendientes de código y contacto que no usan D: (Nieto-Torres, RAV de
Ñuble, workflows, LVTPF, paralaje, ola 2). La validación de magnitud, pasos 3 a 6, ya está hecha (PR 49).

**Lo borrado que una línea abierta tendría que volver a bajar** (todo desde S3 de NOAA o fuentes públicas):
- `s22\s22d_2025` (C14, C15 y ACMF de oct-nov 2025): si se reabre la vía 6, o la vía 4 comparada con 2025.
- `goes_cache\rt`, cubos de `h12_datos`, `lut_h15`, `cielo_lrc` y `cielo_sesgo`: si se retoma la Fase 1 (modelo
  radiativo); MT_CKD y SRF tienen SHA-256 en `mauna_loa_c2b/resultados/insumos_rt.txt`. Por eso H11, C2 y H15 ya no
  se reproducen tal como dice `INVENTARIO_REPRODUCIBILIDAD.md` §5 sin volver a bajar sus insumos (nota agregada allí).
