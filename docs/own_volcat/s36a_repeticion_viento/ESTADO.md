# S36a: repetición fuera de muestra de S35e. Estado al 06-12-2026

**Sin rótulo: la medida es una sola, desde el 01-02-2027.** Lo que hay hoy:

| Paso (criterio §4) | Estado | Dónde |
|---|---|---|
| 1. Criterio | empujado antes de bajar nada | `criterio_2026-12-06.md` (`4786442`) |
| Enmienda 1 (S1 y S2, lecturas secundarias) | empujada antes de abrir A o B | `enmienda_1_2026-12-06.md` (`3ac8213`) |
| 2. Código | `s36a_bajar.py`, `s36a_medir.py` | `scripts/` |
| 2. Línea base roja de código | **PASA**: A y G idénticos a S35e en los tres volcanes; T, p y días iguales en las seis pruebas | `resultados/s36a_reproducir.json` |
| 3. Ventana A (25-11-2025 al 31-01-2026) | bajándose (L1b, ACMF y GFS) | `D:\goes_notas\s36\s36a\A`, `...\gfs` |
| 3. Paso 0, líneas base y poder en A | pendiente: cuando A esté completa | `s36a_medir.py paso0 A`, `armar A`, `poder` |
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
