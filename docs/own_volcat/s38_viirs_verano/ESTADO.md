# S38: repetición ciega de la cuña de VIIRS en verano. Estado al 08-12-2026

**Sin rótulo de B. Fase A: INSTRUMENTO NO VIVO en verano (poder a 1 K 0,36 con 52 días; pide 0,8). Por el criterio §5, B no se mide sin enmienda; recomendación: no enmendar (INFORME_A.md). B se sigue bajando a ciegas.**

| Paso del criterio (§4) | Estado | Dónde |
|---|---|---|
| 1. Criterio empujado antes de bajar datos | hecho, `df26389` (08-12) | `criterio_2026-12-08.md` |
| 2. Código y línea base de código | hecho: `s38_medir.py reproducir` da exacto el `t2` de S36f (4 de 4: días, T, p y efecto); por mutación (BT de nube a 255 K) da NO REPRODUCE | `resultados/s38_reproducir.json`, `0e916f2` |
| 3. Ventana A: bajar, cubo, paso 0, línea base y poder | hecho: 293 pasadas (179 recortes, 0 errores, 46 MB); paso 0 pasa (62 días, 17 fuera del SE); nulo calibrado 0,06; Chillán A p 0,97 (efecto +0,08 K); Antuco A dispara sin pluma (p 0,026, −0,11 K); **poder a 1 K 0,36: no vivo** | `resultados/s38_poder.json` (`d195361`), `INFORME_A.md` |
| 4. Ventana B: bajar a ciegas, sólo contar | al 07-12: 38 pasadas, 23 recortes en 13 días, 0 errores; sin abrir | `D:\goes_notas\s38\viirs_verano\bajar_B.log` |
| 5. Medida única | bloqueada hasta una enmienda (y no antes del 01-02-2027) | |

## Cómo se baja B sin abrirlo

`python -I -B docs/own_volcat/s38_viirs_verano/scripts/s38_bajar.py bajar B` (salta lo ya bajado; sólo hasta ayer en
UTC) y después `... s38_bajar.py contar B`, que lee sólo el VZA del cráter que anota el bajador. Nada más sobre B hasta
la medida: `s38_medir.py armar B` y `medir` se niegan a correr antes del 01-02-2027. **No hay tarea programada para
esto**: agregarla a la rutina de los lunes necesita el sí de Nicolás (criterio §10).

## S38b: B abierto para comparar con las cámaras (decisión de Nicolás, 08-12)

La repetición ciega de la cuña de verano queda **cancelada** (B ya no es ciego). En su lugar, regla por pasada
(`criterio_camaras_2026-12-08.md`, umbral de A commiteado antes de abrir B): 23 pasadas al 07-12, 15 evaluables, 1 marca
(30-11 16:00 Chile, al SE). Post hoc: la cuña más fría de Chillán sigue al viento en B y no en A. **Espera la verdad de
Nicolás** con las cámaras: `camaras/index.html`. Informe: `INFORME_B_camaras.md`.

## S38c: el rumbo frío contra el viento en la primavera (08-12)

Criterio `criterio_rumbo_primavera_2026-12-08.md`, poder 0,94 a 1 K commiteado antes de medir. **NO SEPARA**: Chillán
2026 sigue al viento (p 0,001), Chillán 2025 no (p 0,93), pero Antuco sin pluma también (2026 p 0,004; 2025 p 0,015).
Por pasada, ninguna de las 60 pasadas evaluables de la primavera de 2026 llega al umbral (−1,34 K); en los días con
verdad fina el rumbo acierta (25-10 a 180°, 08-11 a 150°) con −0,4 a −0,55 K. Mapas en `camaras_primavera/index.html`.
Informe: `INFORME_C_rumbo.md`.

## S38d: el rumbo frío contra el viento en el invierno de 2026 (09-12)

Controles por geografía (Longaví y Chillán 2025; Antuco fuera por 51 km² de agua en la corona). Poder 0,98 a 0,5 K con
40 días. **NO SIGUE**: Chillán I26 p 0,91 (94° contra 79° del azar). La señal de primavera (S38c) no se repite en invierno;
o la pluma creció desde septiembre o lo de primavera no era la pluma. Informe: `INFORME_D_invierno.md`.
