# S36d: ¿ve TROPOMI la pluma diaria de Chillán lo bastante seguido para dar su rumbo? Informe, 06-12-2026

Criterio `criterio.md` (`4cfe053`), escrito y commiteado antes de bajar datos. Código en `scripts/`, cifras en
`resultados/`, figuras en `figuras/`. Recortes del L2 en `C:\Users\nmend\goes_s36d_l2` (239 órbitas, ~0,3 MB cada
una; D: quedó bajo su piso durante la sesión, ver §5), bitácoras y GFS nuevo en `D:\goes_notas\s36\s36d`. No se
abrió ningún cubo GOES; nada de SSEC.

**Respuesta corta: NO ALCANZA.** TROPOMI no ve la pluma de Chillán sobre el ruido ningún día de septiembre a
noviembre de 2026 de forma distinguible del azar: hay 4 días "sobre el umbral" de 57 evaluables cuando el azar da
2,9, y en los mapas son píxeles sueltos, no una pluma. No hay rumbos diarios que usar en una versión de S35e.

## 1. Para geólogo

**El fenómeno.** TROPOMI (Sentinel-5P) mide la columna de SO2 en el ultravioleta, una vez al día, a las 13:30 hora
solar (17:30 a 20:00 UTC sobre Chile), con píxeles de 5,5 x 3,5 km. Ve el gas, no la ceniza. Si la pluma diaria de
Chillán llevara suficiente SO2, TROPOMI la vería como una lengua de píxeles con más SO2 que el fondo, que sale del
cráter hacia donde sopla el viento, y su eje daría el rumbo real de ese día, independiente del GFS.

**La prueba.** Cada día se comparó la columna de SO2 a menos de 50 km del cráter con el fondo de la misma pasada a
100-300 km (sin otros volcanes ni Concepción), y se buscó una mancha continua de píxeles altos que tocara el cráter.
El umbral salió de 54 puntos de control en la cordillera, tratados igual que el cráter, de modo que el azar da 5 % de
días "con pluma". Antes de mirar Chillán se comprobó si el método ve plumas que sí existen: Planchón-Peteroa, el
único volcán de la caja que MOUNTS detecta en esas fechas.

**Lo que salió.**

| | Días con pasada | Evaluables | Sobre el umbral | Esperados por azar | p |
|---|---|---|---|---|---|
| Chillán 2026 (01-09 a 22-11) | 83 | 57 | 4 | 2,9 | 0,32 |
| Chillán, ventana de S35e (21-09 a 24-11) | 63 | 40 | 3 | 2,0 | 0,33 |
| Chillán 2025, misma estación | 92 | 35 | 0 | 1,8 | 1,0 |

Con calidad relajada (post hoc, §3) Chillán 2026 queda igual: 4 de 68 (3,4 esperados) y 4 de 79 (4,0 esperados).

Los 4 días de 2026 no son pluma: el 13-09 es un solo píxel de 20,7 DU a 10 km al ONO (un píxel aislado de esa
columna no es una pluma tenue), el 06-11 es un píxel suelto y el 10 y 11-10 son grupos de 4 píxeles apenas sobre el
umbral, sin forma de lengua (`figuras/s36d_dias_pluma.png`). Sus rumbos difieren del GFS en 35 a 138 grados, que es
lo esperable de manchas de ruido.

**El método sí ve plumas reales.** Con el filtro de calidad recomendado (`qa_value > 0,5`) la línea base roja no
pasó: de los 18 días que MOUNTS detecta en Planchón-Peteroa sólo 3 fueron evaluables. La causa está en el propio
producto: desde la versión 2 el `qa_value` incorpora nubes, nieve o hielo y "posible contaminación por SO2
volcánico" (Readme 2.10, §3.1), y en el día más fuerte de MOUNTS (26-10-2025) los píxeles de la pluma tienen 3,5 a
4 DU con `qa_value` 0,49. Relajando la calidad (post hoc), el mismo método ve 12 de 16 y 14 de 18 de esos días, con
plumas desde lo que MOUNTS mide como 10 a 25 t (`figuras/s36d_planchon_posthoc_qa20.png`), y en 2025 encuentra pluma en
Planchón en 25 a 37 de 74 a 88 días. Es decir: con la misma geometría, el mismo ruido (0,2 DU por píxel en la caja de
7 km) y los mismos días, una pluma de SO2 del tamaño de la de Planchón 2025 se ve casi siempre que el cielo lo deja.
La de Chillán 2026 no se ve nunca.

**Lectura.** En septiembre a noviembre de 2026, a la hora del paso de TROPOMI, la pluma de Chillán llevaba menos SO2
del que TROPOMI separa del ruido en una pasada. Coincide con MOUNTS, que no marca ninguna detección en Chillán desde
agosto de 2021. No dice si la pluma es pobre en SO2 o si su SO2 se diluye bajo el ruido: sólo que TROPOMI no da su rumbo día
por día.

**Cada cuánto difiere el rumbo de TROPOMI del GFS.** En Chillán no se puede medir (no hay días con pluma). Como
analogía (post hoc), en las plumas de Planchón-Peteroa 2025 el rumbo de TROPOMI difiere del GFS de 650 a 550 hPa en
17 a 22 grados de mediana; 71 a 76 % de los días quedan a 45 grados o menos y 5 a 10 % van opuestos (más de 90).
Ojo: es otro volcán, a otra altura de emisión, y los días con pluma visible tienden a ser de viento firme (mediana de
10,9 m/s), donde el GFS acierta más.

**Qué significa para S35e.** No hay versión de S35e con el rumbo de TROPOMI: no alcanza ni de lejos (0 días útiles
contra los 20 que fijó el criterio). Lo que sí deja, post hoc: si el error del GFS en Chillán se pareciera al de
Planchón, el cuarto a sotavento de S35e (±45 grados) quedaría bien puesto unos 3 de cada 4 días. El GFS diluye la
señal pero no la borra; S36b ya mostró que con 30 grados de error una pluma sintética de 0,5 K cae de −0,31 a
−0,09 K en el eje.

## 2. Lo que se hizo, en orden

1. **VolcPlume-v1** (remoto, `gh api`): un solo commit del 05-04-2026, sin datos, releases ni workflows. No publica
   nada que consumir.
2. **MOUNTS-Chile** (remoto) publica la masa de SO2 de MOUNTS por paso: Chillán con una sola detección en toda la serie (10-08-2021, 669 t) y ninguna después (198 pasos
   de julio a diciembre de 2026 en el piso de 0,1 t). Copahue tampoco tiene en las ventanas (lo había supuesto y se
   comprobó en el CSV antes de cerrar el criterio); Planchón-Peteroa sí (17 pasos en sep-nov de 2025, 2 en oct de 2026).
3. **Criterio** (`4cfe053`): objeto conexo de z >= 2 que toca 10 km del cráter, S = suma de z a < 50 km, umbral S95 de
   controles cordilleranos por grupo de procesador, rumbo por centroide, acuerdo con GFS. Lectura fijada: ALCANZA con
   20 días con rumbo en la ventana de S35e y p < 0,01.
4. **Datos.** GES DISC (NASA) pide aceptar la EULA de Sentinel en la cuenta Earthdata (403 "EULA Acceptance Failure");
   no se usó. Se leyó el mismo L2 OFFL desde el espejo público de AWS (`s3://meeo-s5p`, sin cuenta), por rango de bytes,
   sólo la caja de latitud −40,5 a −32 y longitud −75,5 a −67,5: 252 órbitas listadas por el CMR de NASA, 239
   recortadas (14 de noviembre de 2025 llegaron como RPRO, mismo procesador 2.8), 13 sin archivo en AWS (el OFFL
   del espejo se corta desde el 23-11-2026; sólo hay NRTI y no se cambió de producto). Grupos de procesador: 2025 (2.7
   y 2.8), 2026 v2.8 (hasta el 07-11), 2026 v3.0 (desde el 08-11).
5. **Viento.** GFS 1 grado, media de 650, 600 y 550 hPa, lector de S34d copiado sin cambios, interpolado a la hora
   del paso. Caché de S27a (21-09 a 24-11-2026); 81 horas nuevas (01 a 20-09 y 25-11 a 01-12, 15, 18 y 21 UTC) con el
   descargador de S27a (`s36d_gfs.py`). Para 2025, la caché de S31d (sólo en el post hoc de Planchón).
6. **Medida del criterio** (`s36d_medir.py`, `resultados/s36d_resultado.json`): umbrales con falsa alarma real de 5,0
   a 5,1 % (3.338, 2.322 y 585 días de control). Chillán como en la tabla. **Línea base roja: NO PASA** (1 de 3
   evaluables). Rótulo: **NO ALCANZA**, y por la línea base, "no la ve" queda no decidible con el criterio solo.
7. **Post hoc de calidad** (`s36d_posthoc_qa.py`): todo de nuevo, umbrales incluidos, con `qa_value > 0,2` y `> 0`.
   La línea base pasa (12/16 y 14/18) y Chillán sigue en el azar. Esto es lo que permite leer "no la ve".
8. **Post hoc de rumbo** (`s36d_posthoc_rumbo_planchon.py`): Planchón 2025 contra GFS, 21 y 29 días.

## 3. Cifras

| Medida | qa > 0,5 (criterio) | qa > 0,2 (post hoc) | qa > 0 (post hoc) |
|---|---|---|---|
| S95 2025 / 2026 v2.8 / 2026 v3.0 | 4,4 / 5,0 / 5,7 | 4,8 / 5,2 / 6,3 | 5,2 / 5,7 / 6,5 |
| Línea base: días de MOUNTS vistos / evaluables | 1 / 3 | 12 / 16 | 14 / 18 |
| Planchón 2025: días con pluma / evaluables | 1 / 15 | 25 / 74 | 37 / 88 |
| Planchón 2026: días con pluma / evaluables | 0 / 73 | 0 / 75 | 1 / 76 |
| Chillán 2026: sobre S95 / evaluables (esperados) | 4 / 57 (2,9) | 4 / 68 (3,4) | 4 / 79 (4,0) |
| Chillán ventana S35e | 3 / 40 (2,0) | 3 / 50 (2,5) | 3 / 60 (3,0) |
| Chillán 2025 | 0 / 35 (1,8) | 3 / 79 (4,0) | 4 / 89 (4,5) |
| Rumbo Planchón 2025 contra GFS: días, mediana | | 21, 22° | 29, 17° |
| ... a 45° o menos / más de 90° | | 71 % / 5 % | 76 % / 10 % |

Ruido por píxel (sigma robusta del fondo, caja de 7 km): mediana 0,23 DU en 2026 y 0,21 DU en 2025.

Planchón 2026 casi sin pluma calza con MOUNTS (2 detecciones en oct de 2026, ambas con nubes de 0,7 a 0,9 en la zona,
que este método tampoco ve).

## 4. Qué haría ahora (decide Nicolás)

1. **Cerrar TROPOMI como verdad diaria del rumbo de Chillán** para esta época. No hay que decidir si entrenar con
   TROPOMI: no hay qué usar.
2. **Si interesa saber si Chillán emite SO2 medible en absoluto**, la vía es promediar muchos pasos (sobremuestreo de
   TROPOMI en semanas), comparando 2026 con 2025. Eso no da rumbo diario, sólo una cota de emisión; sería una
   comprobación al estilo de S35d, no una entrada para S35e.
3. **Usar el desacuerdo de Planchón como error del GFS** en el cálculo de poder de S36a o en la pluma sintética de
   S36b (30 grados de error ya probado; la mediana de Planchón es 17 a 22). Barato y no toca datos ciegos. Es analogía:
   la verdad de rumbo propia de Chillán seguiría siendo las cámaras del OVDAS.

## 5. Límites y avisos

- La regla "conexo al cráter" pierde plumas desprendidas o cortadas por filas sin dato: el 26-10-2025 (1.970 t según
  MOUNTS) hay una lengua al S de Planchón que empieza a 11 km del cráter (filas sin dato la cortan), no toca
  los 10 km y da S = 0. En Chillán
  no hay ningún día así en los mapas, pero el método es conservador en ese sentido.
- La caja de 7 km subestima la columna de una pluma a 4 a 5 km; cambia la escala, no dónde está el SO2. La caja de
  3 km no existe en el procesador 2.7 (2025).
- El post hoc de calidad no decide. Su fuerza viene de que la línea base pasa con el mismo umbral recalculado, no de
  haber buscado un filtro que diera algo en Chillán: en ninguno de los tres filtros Chillán supera el azar.
- La ventana de 2026 llega al 22-11 en la práctica (AWS); en la de S35e faltan el 23 y 24-11.
- **Disco.** D: bajó de 14 a 3,2 GB libres a las 19:50 por escrituras en `D:\vrp-trabajo\worktrees` (VRP Chile, otro
  proyecto, no se tocó). El extractor se detuvo solo por su piso de 6,5 GB y siguió en C:
  (`C:\Users\nmend\goes_s36d_l2`, variable `S36D_L2`). Al cierre D: tenía 6,6 GB.
- Si algún día se quiere GES DISC (otra copia del mismo dato, con OPeNDAP), hay que aceptar la EULA de Sentinel en el
  perfil de Earthdata; eso lo hace Nicolás. Para este estudio no hizo falta.
