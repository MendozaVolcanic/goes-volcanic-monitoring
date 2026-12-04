# S35a: sensibilidad del píxel GOES donde una pasada fina ve la pluma. Estado al 03-12-2026 (sin rótulo)

Criterio `criterio_2026-12-03.md` (`a8f7645`), empujado antes de consultar pasadas nuevas. Rótulos de las pasadas
`resultados/rotulos_2026-12-03.md` (`869bc4a`), empujados antes de leer GOES. Medida `scripts/s35a_medir.py`,
resultado `resultados/s35a_medida_2026-12-03.json`, log `D:\goes_notas\s35\s35a\medir.log`. El rótulo final sale al
juntar 6 eventos evaluables o el 31-01-2027 (criterio §4); hoy hay **0 evaluables**.

**Corrección del 04-12-2026 (por día).** El "rango 0,00" de este documento cuenta cuadros de 10 minutos, y la unidad es
el día. Los cuadros de 2026 sin VOLCAT vienen de **sólo 7 días**: estar bajo todos da p = 0,125, que es el mínimo
posible con 7 días. Contra los 45 días evaluables de 2025, el 25-10 da p = 0,065 (2 días tienen algún cuadro tan bajo) y
el 08-11 da p = 0,022 (ninguno). Compatible con señal en el píxel de la pluma, **no probada**.
(`docs/own_volcat/s35a_sensibilidad/scripts/s35a_dias_ref.py`, `resultados/s35a_dias_ref.json`.)

**Otros dos límites vistos al cerrar.** (1) CONFIRMADO en las figuras: las referencias compuestas están contaminadas,
porque la pluma es diaria. La del 27-11 usa la del 25-11 (con bocanada) y la del 28-11 usa la del 27-11 (con pluma).
Una referencia con pluma esconde pluma; el SIN PÍXEL del 27-11 puede deberse en parte a eso y no sólo al deshielo
(SOSPECHA). (2) `s35a_fino_l8.py` no redirige la caché: guardó reflectancias de referencia en `D:\goes_notas\s20b\`
(sólo agregó archivos). Además, la enmienda 1 dice "antes de consultar" pasadas posteriores al 30-11: el catálogo del
03-12 ya cubría esas fechas, sólo metadatos, y no listó ninguna.

## 1. Qué se pregunta

No si una regla encuentra la pluma (eso falló de S22 a S34d), sino si el píxel de GOES a 2 km donde una imagen de 10 a
30 m ve la pluma está más bajo de lo que suele (A_p de S34c contra sus cuadros de 2026 sin VOLCAT) que los otros
píxeles cerca del cráter en el mismo cuadro.

## 2. Línea base roja y casos ya vistos (no cuentan)

| Retro | Píxel (f) | Cuadro | A (K) | R contra 2026 sin VOLCAT | p_e del cuadro | Control positivo 1 K |
|---|---|---|---|---|---|---|
| 25-10, Landsat 8 | (43, 44), 0,18 | 14:30 | -1,08 | 0,00 (n 57) | 0,03 (35 controles) | 0,89 |
| 08-11, Sentinel-2C | (44, 46), 0,43 | 14:40 | -1,07 | 0,00 (n 54) | 0,18 (33 controles) | 0,97 |

El código encuentra el píxel y la f de S20b y el A de S34c: **línea base roja exacta**. En los dos casos el píxel con
pluma está bajo todos sus cuadros de referencia, mientras la mediana de los controles queda en 0,54 y 0,37. El 08-11 el
entorno entero estaba más bajo que lo normal (p_e 0,18), y aun así el píxel de la pluma quedó en el extremo. Esto
muestra cómo responde la medida; no prueba nada, porque son los casos que la inspiraron.

## 3. Pasadas nuevas del 25 al 30-11

| Pasada | Rótulo (sólo reflectancia) | f máxima fuera del bloque del cráter | Estado |
|---|---|---|---|
| Sentinel-2C 25-11 14:43 | BOCANADA | 0,028 (0,37 dentro del bloque) | **SIN PÍXEL** |
| Landsat 8 26-11 14:34 | NO DECIDIBLE | | no evento |
| Sentinel-2A 27-11 14:43 | PLUMA VISIBLE | 0,016 | **SIN PÍXEL** |
| Sentinel-2C 28-11 14:53 | PLUMA VISIBLE | 0,003 | **SIN PÍXEL** |
| Sentinel-2B 30-11 14:43 | | | no evento (cumbre nublada) |

H = 4.000 m en los tres (la sombra no fue válida). Con H ± 1 km sólo el 25-11 a 3.000 m llega a 0,05 en un píxel,
(40, 46); no decide.

**Lo que pasó.** La pluma se ve en las figuras el 27-11 (unos 5 km hacia el ENE) y el 28-11 (2 km hacia el S, sobre el
cono), pero la máscara de S20b sólo marca pluma **sobre nieve de referencia**, y a fines de noviembre la nieve ya se
retiró del cono: en la referencia de estas pasadas cubre del 33 al 39 % del círculo de 5 km y del 8 al 11 % del de
15 km, y el flanco S del cono, donde iba la pluma del 28-11, está sin nieve. La máscara no ve esas plumas, f queda en casi cero y el
evento no llega al píxel. El 25-11 la bocanada está sobre el cráter, dentro del bloque de 3 × 3 que se excluye por el
calor de la colada.

**No es GOES el que no ve: es la regla que lleva la verdad fina al píxel la que quedó ciega con el deshielo.** Si
nada cambia, en diciembre y enero casi todo evento dará SIN PÍXEL y el rótulo al 31-01-2027 será NO DECIDIBLE (pocos
eventos).

## 4. Decisión que espera a Nicolás

¿Enmendar el paso de la máscara para que vea pluma sobre suelo sin nieve? Por ejemplo, nube blanca sobre roca oscura:
el rojo y el azul suben mucho contra la referencia compuesta del mismo lugar, sin exigir nieve debajo, con la SCL o la
Fmask como apoyo. La enmienda tendría que escribirse y empujarse **antes** de la próxima pasada, y como se pensaría
mirando el 27 y el 28-11, esos dos días pasarían a ser retro (no contarían). Mi recomendación: **sí**, porque sin ella
la vía no puede juntar eventos en verano.

**Decidido el 03-12: sí.** Enmienda 1 (`enmienda_1_2026-12-03.md`), empujada antes de mirar pasadas nuevas: máscara
de S20b unida a una máscara sin nieve (rojo +0,15 sobre la referencia, 1,6 µm > 0,20, NDSI < 0,40, componentes a 6 km
o menos del cráter). El 25, el 27 y el 28-11 pasan a retro. No se aplicó todavía: falta programarla en
`s35a_fino_s2.py` y `s35a_medir.py`, con su línea base roja.

## 5. Próximo paso

Cada semana: `scripts/s35a_catalogo.py`, luego `s35a_fino_s2.py <id>` (o `s35a_fino_l8.py` adaptado para Landsat 9
del 04-12), rótulo en las figuras, commit y push, y recién entonces agregar el evento a `EVENTOS` de `s35a_medir.py` y
medir. Los cuadros GOES de días nuevos se bajan con el descargador de H23 y `H23_DIR=D:\goes_notas\s35\s35a\goes`.
