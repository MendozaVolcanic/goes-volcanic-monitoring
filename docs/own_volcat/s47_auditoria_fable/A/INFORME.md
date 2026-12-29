# Frente A (S47): ¿el movimiento distingue una pluma de una nube entre los objetos de VOLCAT? Informe

**Estado: etapa 1 cerrada el 28-12-2026. La etapa 2 no ha empezado.** Los cuadros de VOLCAT del 14-11 al 02-12-2026 no se han
abierto. Todo lo que sigue sale del ajuste (26-10 al 13-11-2026) y de objetos sintéticos.

## Resumen de la etapa 1

- **Hay regla congelada** (`REGLA.md`) y seguidor con 39 pruebas en verde (`scripts/test_seguidor.py`), validadas por mutación.
- **El seguidor mide viento real.** El 26-10 siguió una nube a 8,5 a 9 km cerca de Descabezado Grande: 137 a 145° a 13,4 a
  14,3 m/s. El GFS daba 145 a 152° a 15,1 a 16,1 m/s a esa altura.
- **En el ajuste la regla no se cumple ningún día en Chillán**: 0 de 3 días evaluables, p = 1,0. Los objetos que salen del cráter
  (28-10 y 10-11) van hacia el SE a 5 a 9 m/s, y el GFS da viento hacia el SE pero de sólo 1,3 a 1,6 m/s.
- **Poder de la comparación 1:** 0,74 con 5 días evaluables y 0,83 con 6, si todos esos días fueran pluma. Con 5 días no
  alcanza el 0,80 del criterio: hacen falta 6.
- **Lo más probable es que la prueba salga SIN PODER por falta de días.** La lectura de S46 deja unos 6 días de la prueba con
  4 cuadros seguidos cerca de Chillán, y hacen falta los 6. En el ajuste, de 4 días así, 3 fueron evaluables.
- **Decisión que queda para la coordinadora:** abrir la prueba igual, o dejarla sellada hasta juntar más días (sección 4).

## 1. Para geólogo: qué se ve en el ajuste

**Lo que VOLCAT dibuja en Chillán casi nunca se desprende.** Es un objeto pegado al cráter, de 3 a 4 km de altura según VOLCAT,
que se alarga hacia el SE y después se acorta. De los 47 tramos de 30 min que hay cerca de Chillán, 39 no se mueven: para ellos
el movimiento no dice nada.

**Cuando se mueve, sale del cráter hacia el SE, pero más rápido que el viento del modelo.** Hay dos episodios:

- 28-10, de 22:20 a 23:20 UTC. El objeto avanza hacia 132 a 134° a 4,9 a 9,3 m/s. Su recorrido hacia atrás pasa a 2 km del
  cráter, con salida entre las 22:02 y las 22:25. El GFS a 3,7 km da viento hacia 139°, a 7° o menos del objeto, pero de 1,3 a 1,6 m/s.
  El objeto va 3,9 a 6,2 veces más rápido.
- 10-11, de 23:10 a 23:50 UTC. Avanza hacia 107 a 141° a 5,3 a 5,8 m/s, con salida entre las 23:01 y las 23:11. El GFS da 119 a
  123° a 1,5 m/s. El objeto va 3,6 a 4 veces más rápido.

Ningún nivel del GFS entre 3 y 10 km tiene esos días viento hacia el SE de más de 3 m/s (`resultados/perfil_viento_ajuste.txt`):
sobre los 4,5 km el viento va hacia el norte, el noreste o el este. Así que no es un problema de haber elegido mal la altura.

**Después el objeto vuelve.** El 28-10 desde las 23:40 y hasta la 01:20 del 29-10 el centroide regresa hacia el cráter (306 a
341° a 5 m/s). Una pluma no viaja contra su propio recorrido: es la huella que se acorta desde la punta. Eso dice que parte del
"movimiento" del centroide es la huella de VOLCAT que crece y se encoge, y no aire que se traslada.

**Dos lecturas posibles, y el ajuste no decide entre ellas** (SOSPECHA las dos):

1. El objeto es una pluma, y el GFS se queda corto con el viento a la altura de la cumbre cuando el flujo es débil. A favor: el
   rumbo calza en los dos días (a 7° y a 16 a 22°), con un viento que 1 km más arriba va en otra dirección.
2. El objeto no viaja con el aire: su centroide se corre porque VOLCAT pinta más o menos píxeles hacia el SE. A favor: la
   rapidez no calza, el objeto vuelve, y H10 ya vio que la huella queda entre el S y el E con cualquier viento.

Con el viento de otro día cualquiera, la regla se habría cumplido en 1,2 de esos 3 días. Con el viento del propio día, en 0.
En el ajuste el viento del día no explica el movimiento mejor que el de otro día.

## 2. Hallazgos, uno por uno

| # | Afirmación | Rótulo | Dónde se comprueba |
|---|---|---|---|
| 1 | La lectura del ajuste está completa: 2.552 cuadros de 2.736 posibles, ninguno ilegible. El 08-11 tiene 78 | CONFIRMADO | `scripts/leer_volcat.py --etapa ajuste`; `D:\goes_notas\s47\A\leer_ajuste.log` |
| 2 | El viento GFS bajó completo: 309 horas de 309, del 25-10 al 03-12-2026 | CONFIRMADO | `scripts/viento_gfs.py`; `D:\goes_notas\s47\A\viento_gfs.log` |
| 3 | El seguidor recupera rumbo, rapidez y hora de salida de un objeto sintético, y no deja cumplir al fijo, al que crece, al que parpadea, al que salta, al que cruza, al que nace lejos ni al que va contra el viento | CONFIRMADO | `scripts/test_seguidor.py`, 39 pruebas; cada criterio de la regla se quitó una vez y alguna prueba falló |
| 4 | El seguidor mide viento real en una nube real: 26-10, Descabezado Grande, 137 a 145° a 13,4 a 14,3 m/s contra GFS 145 a 152° a 15,1 a 16,1 m/s | CONFIRMADO | `resultados/medir_ajuste.txt`, bloque de controles |
| 4b | VOLCAT casi no dibuja objetos desprendidos en Chillán: hay píxeles a 10 km o menos del cráter en 77 cuadros de 7 días, y a 60 km o menos en 91 cuadros de 8 días | CONFIRMADO | `scripts/explorar_sector.py`; `resultados/explorar_sector_ajuste.txt` |
| 5 | Cerca de Chillán hay 47 tramos, 8 se mueven, en 3 días evaluables (28-10, 29-10 y 10-11) | CONFIRMADO | `resultados/medir_ajuste.txt` |
| 6 | 5 tramos salen del cráter, en 2 días. Ninguno va con el viento del GFS: el rumbo calza y la rapidez no | CONFIRMADO | `resultados/medir_ajuste.txt` |
| 7 | Comparación 1 en el ajuste: 0 de 3 días cumplen; p = 1,0; con el viento de otro día se espera 1,2 | CONFIRMADO | `resultados/medir_ajuste.json` |
| 8 | Comparación 2 en el ajuste: la regla se cumple en 0 de 361 volcán-días de control. Sólo 2 volcán-días tienen algún tramo que se mueve (Descabezado Grande y Laguna del Maule, el 26-10, la misma nube) | CONFIRMADO | `resultados/medir_ajuste.txt` |
| 9 | Comparación 3 en el ajuste: no se puede calcular, porque ningún tramo cumple la regla completa. Con las 2 salidas que sólo "salen del cráter", p = 0,94: alrededor de ellas no hay más emisión anotada que a una hora cualquiera | CONFIRMADO, con 2 salidas | `resultados/camaras_ajuste.json`; detalle interno en `D:\goes_notas\s47\interno\camaras_ajuste.txt` |
| 10 | El GFS subestima el viento a la altura de la cumbre con flujo débil | SOSPECHA | sólo 2 días; nada independiente lo mide |
| 11 | El PNG de SSEC no viene corregido por paralaje | SIN DATO | la regla lo supone; el error posible (3,5 km) cabe en la tolerancia de 10 km |
| 12 | En todo el sector hay 77 tramos que se mueven en el ajuste y sólo 1 de cada 10 va con el viento GFS de su altura. Tres de cada cuatro son objetos que VOLCAT pone sobre 8 km y que avanzan a 0,13 veces el viento. Mi lectura (SOSPECHA): son bordes de sistemas altos cuya máscara cambia, no nubes que se trasladan | CONFIRMADO el conteo | `scripts/explorar_sector.py`; `resultados/explorar_sector_ajuste.txt`. No entra en la regla |
| 13 | El objeto del 13-11 (19:20 a 21:00 UTC) son 2 píxeles que no cambian de lugar en 9 cuadros, a 7 km al SE del cráter (10 km sin corregir el paralaje) | CONFIRMADO | conteo sobre `lectura_ajuste.npz`; la regla lo deja como "sin movimiento" |

## 3. Poder

Script `scripts/poder.py`, salidas `resultados/poder.txt`, `poder.json`, `poder_fino.txt` y `poder_fino.json`. CONFIRMADO como
cálculo; los supuestos son SOSPECHA y están dichos.

**Comparación 1.** Se simula la prueba completa con el mismo seguidor y la misma regla: plumas sintéticas que salen del cráter con
el viento GFS de días sorteados de la ventana de la prueba, con un error del modelo de 2 m/s por componente, máscara que
parpadea y 7 % de cuadros perdidos. El poder es la fracción de simulaciones con p de 0,05 o menos.

| Días evaluables | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|
| Poder (el menor de dos formas de pluma) | 0,16 | 0,45 | **0,74** | **0,83** | 0,89 | 0,95 |

- **Con 5 días el poder no llega a 0,80. El mínimo útil son 6 días evaluables.**
- El poder es bajo porque el viento se repite: una pluma verdadera cumple con su viento 96 % de las veces, y con el viento de otro
  día 45 a 48 %. En la ventana de la prueba, dos días cualesquiera tienen el viento a 3,7 km a 45° o menos en 65 % de los pares.
- Es el caso más favorable. Si el GFS se equivoca 3 m/s, con 6 días el poder baja a 0,64. Si sólo 7 de cada 10 días evaluables
  son pluma, baja a 0,49.

**Comparación 3** (`scripts/camaras.py --poder`, `resultados/poder_camaras.json`, con el registro del ajuste). Depende de qué
pulso origina el objeto. Si sale del pulso más largo del día, el poder llega a 0,80 con 3 días con salida. Si sale de uno de
los pulsos del décimo más largo (el supuesto del rótulo), llega a 0,84 recién con 6 días. Si sale de un pulso cualquiera, el
poder es 0,09 a 0,20: SIN PODER. La fila 3 sólo puede confirmar algo con 6 días con salida.

## 4. Qué rótulo saldría en cada caso

La tabla completa está en `REGLA.md`, sección 8, y la aplica `medir.rotulo`. En corto:

- **5 días evaluables o menos en Chillán: SIN PODER**, salga lo que salga (con 5, el poder es 0,74);
- 6 o más, y la comparación 1 o la 2 fallan: **NO DISTINGUE**;
- 6 o más, pasan la 1 y la 2, y la 3 pasa con poder: **CUMPLE**;
- 6 o más, pasan la 1 y la 2, y la 3 no pasa o no tiene poder: **VIAJA CON EL VIENTO, SIN CONFIRMAR**.

El rótulo del ajuste, como ensayo de la cadena completa: SIN PODER, con 3 días evaluables (`resultados/rotulo_ajuste.json`).

**Qué espero, antes de abrir** (SOSPECHA, es una previsión):

- La lectura que S46 ya hizo de la prueba (`D:\goes_notas\s46\radio_*.csv`) dice que sólo 6 días tienen 4 cuadros seguidos con
  algún píxel a 40 km o menos de Chillán: 14, 16, 25, 27, 29 y 30-11. Ese es el techo de días evaluables. El 16-11 es el día
  del sistema extenso, y el 29 y el 30 tienen rachas de 4 y 5 cuadros. En el ajuste había 4 días así y 3 fueron evaluables.
- El techo no es exacto: S46 midió la distancia en píxeles, y hacia el este y el oeste sus 40 km son 32 km. Un objeto entre
  32 y 40 km al este o al oeste podría sumar un día.
- **Para tener poder hacen falta los 6 días, todos.** Lo más probable es 3 o 4 días evaluables y rótulo SIN PODER.
- Si aun así hay 6 días, el ajuste sugiere que la comparación 1 fallaría (0 de 3 aquí), y el rótulo sería NO DISTINGUE.

**Recomendación para la coordinadora.** El criterio dice que la prueba no se abre si ya se sabe que no hay poder. No se sabe
con certeza, pero casi: el techo es 6 días y se necesitan 6. Hay dos caminos, y los dos respetan la regla congelada:

1. Abrir igual. El primer paso de la etapa 2 cuenta los días evaluables sin mirar el viento. Con menos de 6, el rótulo es SIN
   PODER y la ventana queda gastada para esta pregunta.
2. No abrir y dejar la ventana sellada hasta juntar más días con objeto en movimiento (S46 contó pocos en diciembre: 12
   cuadros en 6 días a 30 km). Exige una enmienda al criterio antes de abrir.

Recomiendo el camino 2 si importa conservar una prueba ciega con poder, y el 1 si basta con cerrar el frente con SIN PODER.

Usé de S46 sólo el conteo de cuadros por día y el largo de las rachas. No miré posiciones ni abrí ningún cuadro de la prueba.

## 5. Casos del ajuste para mirar en las cámaras

Horas en UTC, sacadas de VOLCAT. Los 5 casos de la prueba se agregan en la etapa 2.

| # | Cuándo | Qué hizo el objeto | Qué mirar |
|---|---|---|---|
| 1 | 28-10-2026, 22:00 a 23:20 | Sale del cráter hacia el SE (133°) a 5 a 9 m/s. Salida calculada entre 22:02 y 22:25 | ¿La columna se inclina al SE? ¿Con qué rapidez se aleja el frente? Decide entre las dos lecturas de la sección 1 |
| 2 | 28-10 23:40 a 29-10 01:20 | El mismo objeto se acorta hacia el cráter | ¿Cesó la emisión? ¿La pluma se disipa desde la punta? |
| 3 | 10-11-2026, 23:00 a 23:50 | Sale hacia el SE y el E a 5,5 m/s. Salida entre 23:01 y 23:11 | Lo mismo que en el caso 1 |
| 4 | 27-10-2026, 05:50 a 06:20 | Un píxel suelto que se aleja hacia el N, de 18 a 27 km del cráter, a unos 5 m/s. El GFS da viento hacia el N a 3,8 m/s. No es evaluable (3 cuadros, falta uno) | ¿Hubo un pulso entre las 04:40 y las 04:50? Es de noche en Chile |
| 5 | 13-11-2026, 19:20 a 21:00 | 2 píxeles inmóviles a 7 km al SE del cráter | ¿Nube pegada al cerro o pluma? Es el ejemplo de objeto fijo |

## 6. Desviaciones y límites

- **Una corrida de más de un minuto fuera de la fila.** La comparación de huecos de 0 a 3 píxeles tardó unos 2,5 min y la lancé
  directo, por error. Las demás corridas largas fueron por `turno.py`.
- **Usé la lectura de S46 para acotar los días de la prueba** (sección 4). No es abrir los cuadros, pero es información de la
  prueba. La usé porque el criterio dice que la prueba no se abre si ya se sabe que no hay poder.
- **El viento es de la grilla de 0,5°, no de 0,25°** como `src/fetch/gfs_archive.py`. Pesa un tercio y la regla compara con
  tolerancias anchas.
- **Las tolerancias no tienen referencia externa.** No encontré con qué calibrarlas en el ajuste: los objetos que se mueven en
  el sector casi nunca son nubes rígidas (hallazgo 12).
- **Tres días evaluables en el ajuste** no alcanzan para estimar nada. Lo del ajuste es una hipótesis, no un resultado.
- **Los controles casi no tienen objetos**, así que la comparación 2 mide poco (2 volcán-días con movimiento de 361).

## 7. Archivos

En el repositorio, bajo `docs/own_volcat/s47_auditoria_fable/A/`:

- `REGLA.md`: la regla congelada.
- `scripts/seguidor.py`, `viento.py`, `comun.py`: seguidor, viento y carga de datos.
- `scripts/test_seguidor.py`, `sintetico.py`: pruebas y objetos sintéticos.
- `scripts/leer_volcat.py`, `viento_gfs.py`: lectura de PNG y descarga de viento.
- `scripts/medir.py`, `camaras.py`, `poder.py`, `perfil_viento.py`, `explorar_sector.py`: comparaciones, poder, perfil y exploración.
- `resultados/`: `medir_ajuste.txt` y `.json`, `camaras_ajuste.json`, `poder.txt` y `.json`, `poder_fino.txt` y `.json`,
  `poder_camaras.json`,
  `perfil_viento_ajuste.txt`, `explorar_sector_ajuste.txt`, `rotulo_ajuste.json`.

Fuera del repositorio:

- `D:\goes_notas\s47\A\`: lectura del ajuste, objetos, viento GFS, detalle de tramos (`tramos_ajuste.csv`) y registros de corrida.
- `D:\goes_notas\s47\interno\camaras_ajuste.txt`: horas y conteos del registro de cámaras. Interno.

## Etapa 2

Pendiente. Empieza cuando la coordinadora suba el congelamiento y escriba.
