# S46: resultado de ampliar el radio de la señal VOLCAT

Medido el 28-12-2026 (UTC) con el criterio de `CRITERIO.md`, subido antes en `792049ee`. 7.112 cuadros leídos; cuentan 55 días completos
(26-10 a 20-12-2026) y 19 volcanes de control: 1.045 volcán-días.

**Conclusión: ningún radio cumple el criterio. Se mantiene el de 10 km.**

| Radio | Volcán-días con aviso [IC 95 %] | Puntos sobre 10 km [IC 95 %] | Días del sector con aviso | Avisa del objeto de 15:20 a 16:20 | Avisa del objeto de 22:00 a 23:00 |
|---|---|---|---|---|---|
| 10 km (actual) | 0,96 % [0,29; 1,82] | | 6 de 55 | no | no |
| 15 km | 1,72 % [0,86; 2,68] | +0,77 [0,19; 1,44] | 12 de 55 | no | no |
| 20 km | 2,20 % [1,05; 3,44] | +1,24 [0,48; 2,11] | 13 de 55 | no | sí, 1 cuadro |
| 30 km | 3,16 % [1,72; 4,69] | +2,20 [1,15; 3,44] | 17 de 55 | sí, 1 cuadro | sí, 1 cuadro |
| 40 km | 5,36 % [3,44; 7,37] | +4,40 [2,87; 6,12] | 25 de 55 | sí, 1 cuadro | sí, 1 cuadro |

- Pedir 2 cuadros en 30 min baja las falsas alarmas (30 km: +1,24 puntos), pero pierde los dos objetos, que sólo llegan a 12 km² en un cuadro cada uno.
- En Nevados de Chillán, del 26-10 al 24-11, pasar de 10 a 30 km sube de 89 a 98 los cuadros con aviso y de 6 a 8 los días. Se gana poco.
- Comprobación: con 10 km, este guion da los mismos 6 cuadros y las mismas áreas que el lector de producción el 26 y 27-12-2026.

**Qué se hizo.** El disco sigue en 10 km. Un objeto entre 10 y 30 km sólo le quita el verde al "sin detección" y se nombra con su distancia y rumbo
(`objeto_cercano`). En los controles eso pasa en 27 de 1045 volcán-días (2,6 %), calculado con las lecturas de esta medición: a 30 km hay aviso y a 10 km no.

**Límites.** "Falsa alarma" supone que los 19 controles no emitieron; no hay cámaras de cada uno. Un solo sector y casi dos meses de primavera: no dice nada
del invierno ni del norte. Los dos objetos del 27-12 no están confirmados como pluma.

**Reproducir.** `python docs/own_volcat/s46_radio_volcat/medir_radio.py leer SALIDA.csv K N` y después `resumir`. Los PNG son de SSEC y quedan sólo en disco.
