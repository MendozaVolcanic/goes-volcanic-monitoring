# S36a: repetición fuera de muestra de S35e. Estado al 06-12-2026

**Sin rótulo. El poder en A no llega: por el criterio §6, B no se mide hasta una enmienda escrita (decisión de Nicolás).**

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

1. Cuando termine la bajada de A (`s36a_bajar.py contar A`: 9.792 cuadros L1b y ACMF, 272 horas GFS):
   `python -I -B s36a_medir.py armar A`, `paso0 A`, `poder`. Commitear `s36a_poder.json` **antes** de tocar B.
2. Cada semana: `python -I s36a_bajar.py l1b B`, `acm B` y `gfs B` (reanudables; sólo bajan y cuentan) y
   `paso0 B` (sólo viento).
3. Desde el 01-02-2027: `contar B` (todos los días), `paso0 B`; si Chillán no llega a 25 días con viento y 8 fuera del
   SE en A o en B, alargar las dos ventanas al 28-02 (criterio §5) y esperar; si llega, `armar B` y `medir`, una vez.

## Lo que hay que saber

- El post hoc de S36 sobre S35e (`docs/own_volcat/s35e_rotacion_viento/POSTHOC_S36.md`) encontró que la señal de S35e
  sale de 6 días con viento hacia el O, y que esas fechas Antuco y Longaví no la muestran. De ahí la enmienda 1.
- Velocidad medida hoy: unos 65 cuadros L1b por minuto con 10 procesos; la ventana A completa son unas 3 horas. La línea base roja de código tardó 39 min con las bajadas corriendo.
