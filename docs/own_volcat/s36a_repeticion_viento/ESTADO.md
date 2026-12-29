# S36a: repetición fuera de muestra de S35e. Estado al 28-12-2026

**Sin rótulo. Enmienda 2 hecha: se mide B el 01-02-2027 con la franja de 10 a 15 h de Chile (F2-G5).**

## Enmienda 3 (28-12-2026, S47): Antuco informa y no decide

`enmienda_3_2026-12-28.md`, aprobada por Nicolás el 28-12-2026, escrita sin abrir B. Longaví tiene que llegar a 8 días fuera del SE para respaldar un
CONFIRMA. Se publican los dos rótulos, con y sin Antuco. Lo ya visto de B está en `DECLARACION_B.md`.

## Semana 4 de B (28-12-2026, tarea programada): ventana al día, sin abrir nada de B

La semana 3 (21-12) no dejó bloque: esa corrida sólo alcanzó a bajar parte del L1b antes de cortarse. Ésta recuperó todo
lo atrasado desde el 07-12.

| Qué | Resultado | Dónde |
|---|---|---|
| `s36a_bajar.py l1b B 10` | 4.902 cuadros (25-11 al 29-12 00:50 UTC), 0 sin dato | `D:\goes_notas\s36\s36a\l1b_B_2026-12-28c.log` |
| `s36a_bajar.py acm B 10` | 4.899 cuadros; faltan `20261203_1730`, `20261221_0430` y `20261224_1630` (sin archivo en S3) | `acm_B_2026-12-28c.log` |
| `s36a_bajar.py gfs B` | 132 horas (85 nuevas), completas hasta el 27-12 | `gfs_B_2026-12-28.log` |
| `s36a_bajar.py contar B` | 144 cuadros L1b y ACMF por día del 25-11 al 28-12 (143 ACMF el 03, el 21 y el 24-12); D: 19,7 GB libres | `contar_B_2026-12-28.log` |
| `s36a_medir.py paso0 B` (sólo viento, hasta el 27-12) | Chillán 33 días con viento, **3 fuera del SE**; Antuco 33 y 5; Longaví 33 y 2 | `resultados/s36a_paso0_B.json` |

**Cómo se lee.** El viento sigue empujando casi siempre hacia el SE. En Chillán se salió tres días: el 02-12 (hacia el E,
90°), el 14-12 (hacia el NE, 37°) y el 26-12 (hacia el NE, 54°). El criterio (§5) pide 8 al final. A este ritmo, 3 en 33
días, el 31-01-2027 habría unos 6, así que **lo más probable es que las dos ventanas se alarguen al 28-02**, y aun así
se llegaría justo. En A hubo 23 de 66.

**Fallas del día, ninguna del método.** La primera corrida murió a las 08:33 con la sesión y la segunda se quedó colgada
a las 16:26, a 10 horas de terminar. Se cerraron sólo esos procesos y se relanzó el mismo comando con un tope de tiempo.
Se comprobó que los archivos de hoy estuvieran completos por su contenedor zip, sin leer su contenido.

**GOES del 15-12 en S35a, para la declaración.** S35a bajó hoy una copia propia de los cuadros del 15-12 de 14 y 15 UTC
(`D:\goes_notas\s35\s35a\goes`), como manda su criterio. No llegó a abrirlos: el día dio SIN PÍXEL y `s35a_medir.py` sale
antes de leer GOES. No se vio ningún valor de Chillán de ese día.

## Semana 2 de B (14-12-2026, tarea programada): bajada frenada por el piso de D:, sin abrir nada de B

**Falla anotada (regla 8 de la tarea): D: llegó al piso de 6,5 GB.** Al empezar había 6,55 GB libres; durante la
bajada quedó en 6,46 GB y `s36a_bajar.py` dejó de pedir horas nuevas (marca `DISCO` en el log). No se cambió nada del
método ni se borró nada de D:. Para la semana 3 hace falta liberar espacio en D: (decisión de Nicolás).

| Qué | Resultado | Dónde |
|---|---|---|
| `s36a_bajar.py l1b B 10` | 1.812 cuadros (60 nuevos, hasta el 07-12 13:50 UTC); 165 horas sin bajar por `DISCO` | `D:\goes_notas\s36\s36a\l1b_B_2026-12-14.log` |
| `s36a_bajar.py acm B 10` | 0 nuevos: las 467 horas cayeron en `DISCO`; siguen 1.751 cuadros | `acm_B_2026-12-14.log` |
| `s36a_bajar.py gfs B` | 0 nuevas: las 76 horas pedidas cayeron en `DISCO`; siguen 47 | `gfs_B_2026-12-14.log` |
| `s36a_bajar.py contar B` | 144 cuadros L1b y ACMF por día completo del 25-11 al 06-12 (143 ACMF el 03-12); 07-12 parcial (84 L1b, 24 ACMF); D: 6,5 GB | `contar_B_2026-12-14.log` |
| `s36a_medir.py paso0 B` (sólo viento) | sin cambio: Chillán 12 días con viento, **1 fuera del SE**; Antuco 12 y 3; Longaví 12 y 0 | `resultados/s36a_paso0_B.json` (idéntico al de la semana 1) |

**Cómo se lee.** Como no entró ninguna hora GFS nueva, el paso 0 repite el de la semana 1: en los 12 días de B con
viento, éste sopló casi siempre hacia el SE, y sólo uno se salió en Chillán. El criterio (§5) pide 8 días fuera del SE
en Chillán al final; si no llegan al 31-01-2027, las dos ventanas se alargan al 28-02. Las bajadas son reanudables: lo
que faltó esta semana se baja la próxima si hay espacio.

## Semana 1 de B (07-12-2026, S37): bajada y paso 0, sin abrir nada de B

| Qué | Resultado | Dónde |
|---|---|---|
| `s36a_bajar.py l1b B` | 1.752 cuadros (25-11 al 07-12 03:00 UTC), 0 sin dato | `D:\goes_notas\s36\s36a\l1b_B_s37.log` |
| `s36a_bajar.py acm B` | 1.751 cuadros; falta `20261203_1730` (sin archivo en S3) | `acm_B_s37.log` |
| `s36a_bajar.py gfs B` | 47 horas (46 ya estaban, 1 nueva) | `gfs_B_s37.log` |
| `s36a_bajar.py contar B` | 144 cuadros L1b y ACMF por día completo (143 ACMF el 03-12); D: 12,7 GB libres | `contar_B_s37.log` |
| `s36a_medir.py paso0 B` (sólo viento) | Chillán 12 días con viento, **1 fuera del SE**; Antuco 12 y 3; Longaví 12 y 0 | `resultados/s36a_paso0_B.json` |

**Cómo se lee.** El paso 0 sólo mira el viento GFS: en los primeros 12 días de B el viento empujó casi siempre hacia el
SE (rumbo cerca de 128°). En A hubo 23 días fuera del SE en 66. El criterio (§5) pide al menos 8 fuera del SE al final
de la ventana; si al 31-01-2027 no llega, las dos ventanas se alargan una sola vez al 28-02. Todavía es temprano para
leerlo como problema. `chillan_llega` dice false porque la ventana recién empieza (las 225 horas GFS "faltantes" son
fechas que aún no ocurren).

## Enmienda 2 (06-12-2026, `enmienda_2_2026-12-06.md`, elección en `resultados/s36a_eleccion.json`)

Nicolás pidió la enmienda después de que el poder con la regla original no llegara. Seis opciones fijas, elegidas sólo
por poder con pluma sintética en A, sin mirar ningún p observado y sin abrir B:

| Opción | Franja (hora de Chile) | Compuerta | Días | (b) | Poder 0,5 K | Poder 1 K | Elegible |
|---|---|---|---|---|---|---|---|
| F0-G5 (original) | 10 a 18 h | FD ≤ 0,5 | 58 | 0,055 | 0,34 | 0,75 | no |
| F0-G2 | 10 a 18 h | FD ≤ 0,2 | 53 | 0,055 | 0,24 | 0,64 | no |
| **F2-G5** | **10 a 15 h** | **FD ≤ 0,5** | **58** | **0,030** | **0,48** | **0,87** | **sí, elegida** |
| F2-G2 | 10 a 15 h | FD ≤ 0,2 | 52 | 0,045 | 0,22 | 0,62 | no |
| F1-G5 | 10 a 13 h | FD ≤ 0,5 | 58 | 0,035 | 0,49 | 0,92 | sí (empata con F2-G5 dentro de 0,02; gana la más parecida a la original) |
| F1-G2 | 10 a 13 h | FD ≤ 0,2 | 51 | 0,015 | 0,53 | 0,90 | no: (b) bajo 0,02 |

**Cómo se lee.** Cortar la tarde, cuando crece la convección, sube el poder; pedir el anillo más despejado lo baja,
porque quita días sin bajar el ruido. Con F2-G5 el poder a 0,5 K queda en 0,48, todavía bajo 0,5: si B no rechaza, el
rótulo será SIN PODER (criterio §6), no NO SE REPITE. La repetición ya no usa exactamente la regla de S35e (franja más
corta); un CONFIRMA se leerá como "reaparece con la regla adaptada al verano".

Antes de la enmienda:

## Lo que dio la ventana A (06-12-2026, `s36a_poder.json`, commiteado antes de tocar B)

| Qué | Verano A (25-11-2025 a 31-01-2026) | Primavera 2025 de S35e |
|---|---|---|
| Paso 0, Chillán: días con viento / fuera del SE | 66 / 23 (pasa) | 60 / 21 |
| Paso 0, Antuco y Longaví | 65 / 23 y 65 / 19 | |
| Días evaluables | 58 | 45 |
| Línea base (b), viento de otro día: fracción de p ≤ 0,05 | 0,055 | 0,055 |
| Línea base (c), viento constante: p | 1 | 1 |
| Poder a 0,25 / 0,5 / 1 K | 0,19 / **0,34** / **0,74** | 0,32 / 0,72 / 1,00 |
| D del día: media y desviación (K) | +0,20 y 0,32 | +0,03 y 0,15 |
| Desviación del nulo de T (K) | 0,029 | 0,014 |

**Por qué.** En verano la diferencia entre el lado a sotavento y el de barlovento varía el doble de un día a otro
(desviación 0,32 contra 0,15 K) y además el sotavento queda, en promedio, 0,2 K más tibio. La pluma sintética mueve T lo
mismo que en primavera (unos −0,05 K por cada 0,5 K), pero el ruido del nulo es el doble. La sospecha, no medida, son
las nubes de convección de tarde sobre la cordillera, que la compuerta FD ≤ 0,5 deja pasar en parte. Con poder 0,74 a
1 K, el instrumento no ve con seguridad ni una pluma fuerte: §6 del criterio dice que B no se mide hasta una enmienda.

Lo que había hoy antes de eso:

| Paso (criterio §4) | Estado | Dónde |
|---|---|---|
| 1. Criterio | empujado antes de bajar nada | `criterio_2026-12-06.md` (`4786442`) |
| Enmienda 1 (S1 y S2, lecturas secundarias) | empujada antes de abrir A o B | `enmienda_1_2026-12-06.md` (`3ac8213`) |
| 2. Código | `s36a_bajar.py`, `s36a_medir.py` | `scripts/` |
| 2. Línea base roja de código | **PASA**: A y G idénticos a S35e en los tres volcanes; T, p y días iguales en las seis pruebas | `resultados/s36a_reproducir.json` |
| 3. Ventana A (25-11-2025 al 31-01-2026) | bajándose (L1b, ACMF y GFS) | `D:\goes_notas\s36\s36a\A`, `...\gfs` |
| 3. Paso 0, líneas base y poder en A | hechos: paso 0 pasa, líneas base en verde, **poder 0,34 a 0,5 K y 0,74 a 1 K: no llega** | `resultados/s36a_paso0_A.json`, `s36a_armar_A.json`, `s36a_poder.json` |
| 4. Ventana B (25-11-2026 al 31-01-2027) | GFS bajado hasta hoy; L1b y ACMF por bajar a medida que salen, **sin abrir** | `D:\goes_notas\s36\s36a\B` |
| 5. Medida | desde el 01-02-2027 | `s36a_medir.py armar B` y `medir` (el código se niega antes) |

## Qué sigue, en orden

1. Hecho el 06-12: ventana A completa (`armar A`, `paso0 A`, `poder`, `elegir`). La elección (F2-G5) está commiteada.
2. Cada semana hasta el 31-01-2027: `python -I s36a_bajar.py l1b B`, `acm B` y `gfs B` (reanudables; sólo bajan y
   cuentan; piso de D: 6,5 GB) y `python -I -B s36a_medir.py paso0 B` (sólo viento). Primera bajada de B: 06-12.
3. Desde el 01-02-2027: `contar B` (todos los días presentes), `paso0 B`; si Chillán no llega a 25 días con viento y
   8 fuera del SE en A o en B, alargar las dos ventanas al 28-02 (criterio §5); si llega, `armar B` y `medir`, una vez,
   con la opción elegida.

## Lo que hay que saber

- El post hoc de S36 sobre S35e (`docs/own_volcat/s35e_rotacion_viento/POSTHOC_S36.md`) encontró que la señal de S35e
  sale de 6 días con viento hacia el O, y que esas fechas Antuco y Longaví no la muestran. De ahí la enmienda 1.
- Velocidad medida hoy: unos 65 cuadros L1b por minuto con 10 procesos; la ventana A completa son unas 3 horas. La línea base roja de código tardó 39 min con las bajadas corriendo.
