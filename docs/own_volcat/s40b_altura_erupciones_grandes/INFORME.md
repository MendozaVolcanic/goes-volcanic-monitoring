# S40b: altura propia en las erupciones grandes que la máscara nueva ve (resultado)

Medido el 12-12-2026, una vez, con el criterio escrito y empujado antes (`CRITERIO.md`, commit `0cff4c7`) y el script
empujado antes de la corrida (`scripts/s40b_medir.py`, commit `ce5ee82`). Medida aprobada por Nicolás el 12-12.
Resultados: `resultados/medida.json` (por cuadro) y `resultados/resumen.json`.

## Lo que pasa físicamente

En las dos erupciones de La Soufrière de San Vicente (09-04 y 12-04-2021) la máscara de la diferencia 11 − 12 µm
empieza a ver ceniza 80 a 85 min después de la hora informada y la sigue unos 40 a 60 min. Lo que ve es la nube ya
extendida, no la columna sobre el cráter. Sobre esos píxeles, BT-matching y Wen-Rose dan topes de 6 a 9 km: el
09-04 eso coincide con los 8 km informados; el 12-04 queda bajo los 12,8 km informados, y el tope baja de 9,1 a 6,3 km
a medida que la nube se adelgaza. Es lo que se espera de leer la temperatura de bordes semitransparentes: la cadena
da el orden de kilómetros correcto, pero no alcanza el tope de una columna de 12 a 13 km.

## Resultado

**Línea base roja: reproduce.** Píxeles de máscara a menos de 100 km de la cumbre, cuadro por cuadro, igual que S39:
5 cuadros con 5 o más píxeles y máximo 37 el 09-04; 6 cuadros y máximo 24 el 12-04. Sin errores; 36 cuadros.

| Evento | Altura informada | Cuadros con máscara (≥ 5 px) | BT-matching, máximo p95 | Wen-Rose, máximo p95 y banda β | Lectura BT-matching | Lectura Wen-Rose |
|---|---|---|---|---|---|---|
| La Soufrière 09-04-2021 (12:40) | 8,0 km s.n.m. | 14:00 a 14:40 (5) | 8,2 km | 8,3 km, banda 8,3 a 13,5 | CONSISTENTE | CONSISTENTE |
| La Soufrière 12-04-2021 (08:15) | 12,8 km s.n.m. | 09:40 a 10:30 (6) | 9,1 km | 9,1 km, banda 9,1 a 15,2 | BAJO | CONSISTENTE (por la banda) |

**Rótulo del criterio: DA EL ORDEN CORRECTO** (Wen-Rose CONSISTENTE en los dos eventos).

**Salvedad que pesa más que el rótulo:** el 12-04 Wen-Rose queda CONSISTENTE sólo porque los 12,8 km caen dentro de su
banda β, que tiene 6 km de ancho. Su valor p95 (9,1 km) queda 3,7 km por debajo, igual que BT-matching. La regla de la
banda estaba escrita antes de medir y se aplica tal cual, pero lo que dice es "Wen-Rose no descarta los 12,8 km", no
"Wen-Rose los mide".

Serie por cuadro (p95 en km s.n.m.; la máscara cuenta a < 100 km):

| Cuadro | Píxeles | BT-matching | Wen-Rose |
|---|---|---|---|
| 09-04 14:00 | 9 | 8,24 | 8,31 |
| 09-04 14:10 | 23 | 8,13 | 8,18 |
| 09-04 14:20 | 29 | 8,01 | 8,10 |
| 09-04 14:30 | 37 | 8,04 | 8,13 |
| 09-04 14:40 | 13 | 7,87 | 7,92 |
| 12-04 09:40 | 22 | 9,11 | 9,15 |
| 12-04 09:50 | 24 | 8,81 | 8,89 |
| 12-04 10:00 | 18 | 8,43 | 8,47 |
| 12-04 10:10 | 5 | 7,89 | 7,95 |
| 12-04 10:20 | 8 | 6,68 | 6,78 |
| 12-04 10:30 | 5 | 6,27 | 6,41 |

## Cómo leerlo

- **Es la primera vez que la cadena de altura propia da números sobre una pluma grande real**, y dan el orden de
  kilómetros correcto: 8 km donde se informaron 8, y 6 a 9 km donde se informaron 12,8.
- **No es una validación de magnitud.** Dos eventos, dos métodos, verdad de boletín redondeada y no simultánea (la
  máscara ve la nube 80 min después). El 12-04 los dos métodos se quedan unos 4 km bajo el máximo informado, que es lo
  esperable al leer bordes semitransparentes de la nube.
- La predicción escrita se cumplió en lo de Wen-Rose (CONSISTENTE el 09-04) y en BT-matching BAJO el 12-04; no en
  BT-matching del 09-04, que salió CONSISTENTE.
- Para Chillán no cambia nada: el 17-11 se midieron los 57 cuadros con objeto VOLCAT anclado del 08, 10, 11 y 14-11 y
  la diferencia 11 − 12 µm no bajó de −0,5 K en ninguno (0 detecciones; dentro de la huella VOLCAT la mediana fue de
  +0,02 a +0,31 K). Sin máscara no hay altura. El límite radiativo que lo explica está en S36c.

## Límites

- Popocatépetl 2019 quedó fuera (sin GFS archivado ni ACHA de 2 km en GOES-16 ese año); ACHA ∩ ceniza no corrió en
  ningún evento (no existe `ABI-L2-ACHA2KMF` en GOES-16 en 2021).
- Caja de ±1° (la app usa ±0,75°), para contener la nube extendida.
- Los cuadros de un evento van cada 10 min y no son independientes; no hay valor p.
