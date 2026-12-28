# S35a: sensibilidad del píxel GOES donde una pasada fina ve la pluma. Estado al 28-12-2026 (sin rótulo, 0 eventos)

## Lo del 28-12-2026 (tarea programada): el 15-12 medido, SIN PÍXEL

- **En lo físico.** El 15-12 a las 14:43 UTC, con cielo limpio sobre el cono, había una bocanada muy chica (0,05 km²,
  unos 0,2 km de ancho) recién salida, de 0,8 a 1,0 km al S del cráter. En GOES cubre cerca del 1 % de un píxel, y cae
  además en el bloque de 3 × 3 píxeles del cráter que la regla excluye: a 2 km no hay nada que medir.
- **Números.** Rótulo **BOCANADA**, empujado antes de leer GOES (`d8634492`, `resultados/rotulos_2026-12-28.md`). Estado
  **SIN PÍXEL**: f 0 fuera del bloque y 0,009 dentro. No hay R ni p_e. Línea base roja OK. Medida:
  `resultados/s35a_medida_2026-12-28.json`.
- **Ojo con esa f.** La máscara no marcó la bocanada, sino 59 celdas de borde de nieve a 2 a 3 km al OSO: donde estaba la
  bocanada no había referencia (93 % de las celdas a 6 km o menos sin 3 valores despejados, por la nube de las otras
  pasadas). El estado sería el mismo con la bocanada marcada, por su tamaño y su lugar. No se cambió el método.
- **Catálogo** (`resultados/catalogo_2026-12-28.json`): dos pasadas nuevas, Sentinel-2B del 23-12 y Sentinel-2C del
  25-12, descartadas en el paso 1 (cumbre cubierta, SCL 1,00 y 0,99). Ninguna Landsat nueva.
- **Sigue:** Sentinel-2C del **18-12**, paso 2 desde el **30-12** (la toma la rutina del 04-01). La Landsat 9 del 20-12
  sigue anotada para una sesión con Nicolás.
- Acumulado oficial: **E = 0, K = 0**. De las cinco pasadas con bocanada o pluma desde el 25-11, cuatro dieron SIN
  PÍXEL. Con menos de 3 eventos evaluables el 31-01-2027 el rótulo será NO DECIDIBLE (pocos eventos), que sigue siendo
  lo más probable.

## Lo del 22-12-2026: el 03-12 medido, SIN PÍXEL; el 10-12, NO DECIDIBLE

- **En lo físico.** El 03-12 a las 14:53 UTC había una bocanada chica (unos 0,3 km) recién salida, 1,2 km al S del punto
  del cráter, y otra de unos 0,9 km desprendida a 3,3 km al SE. Son tan chicas que en GOES, con píxeles de 2 km o más,
  casi no llenan ninguno. La cercana cae además junto al cráter, en la zona que la regla excluye.
- **Números.** Rótulo **BOCANADA**, empujado antes de leer GOES (`7cfd6ee`). La máscara salió vacía aunque las nubes se
  ven (`resultados/rotulos_2026-12-22.md` dice por qué), así que f = 0 en todos los píxeles: estado **SIN PÍXEL**. No hay
  R ni p_e. Línea base roja OK. Medida: `resultados/s35a_medida_2026-12-22.json`.
- **10-12 (Sentinel-2A): NO DECIDIBLE**, velo de nube sobre el cono. No se bajó GOES. El choque de nombres de ese día
  quedó resuelto sin tocar código (mismo archivo de rótulos).
- Acumulado oficial: **E = 0, K = 0**.
- **Aviso sobre el final (no cambia el criterio).** De las cuatro pasadas con bocanada o pluma medidas desde el 25-11,
  tres dieron SIN PÍXEL (25-11, 28-11 y 03-12) y sólo una fue evaluable (27-11, retro, no cuenta). Quedan dos candidatas
  (15-12 y 18-12, paso 2 desde el 27 y el 30-12) y las pasadas de enero. Con menos de 3 eventos evaluables el
  31-01-2027, el rótulo será NO DECIDIBLE (pocos eventos), que es lo más probable hoy.

## Lo del 21-12-2026 (tarea programada)

- **Catálogo** (`resultados/catalogo_2026-12-21.json`, sólo metadatos) y pasos 0 y 1 de las pasadas de mañana del 15
  al 20-12 (`resultados/rotulos_2026-12-21.md`). No se leyó GOES de ningún día nuevo.
- **Candidatas nuevas:** Sentinel-2C del **15-12** (SCL 0,023; paso 2 desde el **27-12**) y Sentinel-2C del **18-12**
  (SCL 0,390; paso 2 desde el **30-12**). Descartadas: Sentinel-2A del 17-12 y Sentinel-2B del 20-12 (cumbre cubierta,
  SCL 1,0). **Landsat 9 del 20-12** (dos escenas, 88 y 60 % de nube): anotada para una sesión con Nicolás, sin correr.
- **08-12 (Sentinel-2C 14:53), paso 2 y rótulo: NO DECIDIBLE**, commiteado y empujado antes de leer GOES (`a45395a`).
  En lo físico: un velo de nube translúcido cubre la mitad O de la escena y hay cúmulos de 3 a 10 km al O y SO; sobre
  el cono, de 0 a 2 km al S del cráter, se ve una franja blanca difusa que podría ser vapor, pero no se separa del velo,
  no aparece en el SWIR y la máscara no la marca (la arman el velo y los cúmulos, 17 km² a 6 km o menos). No es evento:
  no se bajó GOES del 08-12 ni se midió.
- **03-12 sigue sin procesar.** Esta rutina lo salta por instrucción (lo hacía la tarea del 15-12, que no corrió por el
  piso de D:). Hoy D: tiene unos 14 GB libres, así que ya se puede correr; falta que Nicolás lo relance o corrija la
  rutina. Es el primer evento que podría contar.
- **10-12 S2A:** su paso 2 corre desde el **22-12**, así que hoy no entra. Sigue pendiente el choque de nombres de las
  dos pasadas del 10-12 (`fino_2026-12-10_enm.json`), para una sesión con Nicolás.
- Acumulado oficial: **E = 0, K = 0**.

## Lo del 15-12-2026 (tarea programada): el 03-12 no se procesó, D: bajo el piso

**Falla anotada (regla 3 de la tarea).** Al empezar, D: tenía **3,28 GB libres**, bajo el piso de 6,5 GB. El paso 2 de
la Sentinel-2B del 03-12 14:53:08 UTC baja las bandas de las pasadas de referencia y las escribe en D:, así que no se
corrió. No hay figuras, ni rótulo, ni medida, y no se abrió ningún dato GOES del 03-12.

- **En lo físico no se sabe nada nuevo:** sólo que la cumbre estaba despejada (SCL 0,023, paso 1 del 06-12). Falta ver
  si había pluma, hacia dónde iba y si sale del bloque de 3 × 3 píxeles del cráter.
- **El retraso no daña la prueba.** El 15-12 es el primer día en que se puede correr el paso 2 (enmienda 2), no un
  plazo, y la ventana de referencias (23-11 al 13-12) es fija. La prueba sigue ciega, siempre que se mantenga el orden:
  rótulo commiteado y empujado antes de leer GOES.
- **Qué llenó D:** lo escrito en las últimas 30 horas está casi todo en `D:\vrp-trabajo\temporales` (otro proyecto, no
  se tocó): `s224` 2,94 GB, `congreso_s218` 2,58 GB, `congreso_s220` 2,41 GB y `s223` 0,58 GB.
- **Para retomar:** con 6,5 GB o más libres en D:, `python -I -B scripts\s35a_fino_s2.py S2B_19HBV_20261203_0_L2A` y
  seguir el orden de siempre (figuras, rótulo, commit y push, cuadros GOES de 14 y 15 UTC, entrada en `EVENTOS_E12`,
  medida). `EVENTOS_E12` sigue vacío.
- **Ojo, hoy nadie la tiene agendada:** esta tarea era de una sola vez y la rutina de los lunes salta el 03-12 porque
  lo daba por hecho aquí. Hay que relanzarla a mano o corregir la rutina.
- Acumulado oficial: **E = 0, K = 0**. El rótulo final sigue saliendo con 6 eventos evaluables o el 31-01-2027 (§4).

## Lo del 14-12-2026 (tarea programada)

- **Catálogo** (`resultados/catalogo_2026-12-14.json`, sólo metadatos) y pasos 0 y 1 de las pasadas de mañana
  posteriores al 05-12 (`resultados/rotulos_2026-12-14.md`). No se leyó GOES de ningún día nuevo.
- **Candidatas nuevas:** Sentinel-2C del **08-12** (SCL 0,093; paso 2 desde el **20-12**) y Sentinel-2A del **10-12**
  14:53 (SCL 0,219; paso 2 desde el **22-12**). En las dos la escena está muy nublada (92 y 84 %), pero la cumbre quedó
  libre.
- **Descartadas:** Sentinel-2B del 10-12 14:43 (SCL 0,573) y del 13-12 (SCL 0,728), cumbre con nube.
- **Landsat 8 del 12-12:** sólo está en HLS (97 % de nube); Collection 2 de USGS aún no la publica. Anotada para una
  sesión con Nicolás, sin correr.
- **Choque de nombres:** las dos pasadas del 10-12 escriben `fino_2026-12-10_enm.json`; quedó la de la S2A. No se
  cambió el código; revisarlo antes del paso 2 del 22-12.
- Ninguna candidata con paso 2 vencido salvo la del 03-12 (la hace otra tarea el 15-12). Eventos: siguen en **0**.
- D: quedó en 6,46 GB, bajo el piso de 6,5 GB, después de estas bajadas (ver ESTADO de S36a).

## Lo del 10-12-2026 (tarea programada)

- **Retro de la enmienda 1, 28-11** (no cuenta para K ni E): paso 2 con las tres enmiendas
  (`fino_2026-11-28_enm.json`), rótulo **PLUMA VISIBLE** (sin cambio) commiteado y empujado antes de leer GOES
  (`resultados/rotulos_2026-12-10.md`, `184d6fa`), medida `resultados/s35a_medida_2026-12-10.json`. Línea base roja OK.
- **En lo físico.** El 28-11 la pluma es una columna angosta (unos 0,3 km) que va hacia el S sobre el cono sin nieve y
  que la máscara marca entre 0,8 y 2,3 km del cráter (0,14 km²; la primera medida no la veía, porque no está sobre
  nieve). No cae en ningún píxel útil por dos razones: llega tan poco lejos que, puesta a 4.000 m, queda en el bloque de
  3 × 3 píxeles del cráter (que la regla excluye), y es tan chica que aun ahí cubre sólo un 2 % de un píxel (f 0,024),
  bajo el mínimo de 5 %. Fuera del bloque f es 0 (con la pluma 1 km más alta, 0,02).
- **Números.** Estado **SIN PÍXEL** (con H ± 1 km tampoco hay píxel). No hay R ni p_e para este día. Acumulado
  oficial: E = 0, K = 0.
- **Los tres retro de la enmienda 1:** 25-11 SIN PÍXEL (bocanada sobre el cráter), 27-11 EVALUABLE con acierto (píxel a
  4,2 km, R 0,022, p_e 0,059) y 28-11 SIN PÍXEL (columna corta y angosta); sólo la pluma que se alejó unos 4 km dio
  un píxel que medir.
- Sigue: paso 2 de la Sentinel-2B del **03-12** desde el **15-12**, el primer evento que podría contar.

## Lo del 09-12-2026 (tarea programada)

- **Retro de la enmienda 1, 27-11** (no cuenta para K ni E): paso 2 con las tres enmiendas
  (`fino_2026-11-27_enm.json`), rótulo **PLUMA VISIBLE** (sin cambio) commiteado y empujado antes de leer GOES
  (`resultados/rotulos_2026-12-09.md`, `fbdf9e8`), medida `resultados/s35a_medida_2026-12-09.json`. Línea base roja OK.
- **En lo físico.** El 27-11 la pluma nace pegada al cráter por el E y se alarga unos 4 km hacia el ENE; con la
  mediana la máscara recoge también la parte que pasa sobre roca del flanco E (1,45 km², todo a 4,7 km o menos; la
  primera medida tenía 0,54 km²). A diferencia de la bocanada del 25-11, que quedó entera dentro del bloque de 3 × 3
  píxeles del cráter, esta pluma se aleja lo bastante como para tener cobertura fuera de él: el píxel (42, 48), a 4,2 km
  del cráter, la cubre con f 0,094 (0,125 con la pluma 1 km más baja). Es un píxel de 2 km con menos de un décimo de
  pluma, así que la señal esperada es débil, no nula.
- **Números.** Estado **EVALUABLE** (cuadro 14:30, 5 min antes de la pasada; también evaluable el 14:40). Compuerta
  abierta, A = −1,24 K, R = 0,022 (k = 1 de n = 45 días de 2025), p por día 0,043, p_e = 0,059 con 34 controles,
  control positivo a 1 K 0,91, `acierto: true`. Con el cuadro 14:40: p_e 0,118. Acumulado oficial sigue en E = 0, K = 0
  (es retro). El 25-11 repite SIN PÍXEL.
- Falta la máscara del 28-11 (`falta la máscara 2026-11-28 _enm`): su paso 2 y su rótulo van el **10-12**, y la medida
  después del rótulo.


## Lo de S37 (07-12-2026)

- **Retro de la enmienda 1, 25-11** (no cuenta): paso 2 con las enmiendas (`fino_2026-11-25_enm.json`, máscara
  1,93 km² a 6 km o menos), rótulo **BOCANADA** commiteado antes de leer GOES (`resultados/rotulos_2026-12-07.md`,
  `a62c0cd`), medida `resultados/s35a_medida_2026-12-07.json`: **SIN PÍXEL**, igual que en la primera medida. La
  bocanada queda entera sobre el bloque de 3 × 3 píxeles del cráter (f 0,33 en el bloque, que la regla excluye) y
  fuera de él ningún píxel llega a f 0,05 (máximo 0,0; con la pluma 1 km más baja, 0,03). Es lo esperable para una
  bocanada pegada al cráter: con píxeles de 2 km, lo que no se aleja más de 1 a 2 km queda en el píxel del cráter.
  Los retro del 25-10 y del 08-11 dieron lo mismo que el 06-12 (línea base roja OK).
- **Catálogo** (`resultados/catalogo_2026-12-07.json`, sólo metadatos): no hay pasadas de mañana nuevas después del
  05-12 (las dos Landsat 9 del 06-12, path 119, son nocturnas). Próxima candidata: Landsat 8 del 12-12.
- Eventos evaluables: siguen en **0**. Faltan los retro del 27-11 (desde el 09-12) y del 28-11 (desde el 10-12), y el
  paso 2 de la del 03-12 (desde el 15-12).

## Lo de S35 (06-12-2026), arriba; lo anterior queda abajo como registro

**Tres enmiendas, escritas y empujadas antes de mirar ninguna pasada posterior al 30-11, programadas y con su línea
base roja en verde.**

| Enmienda | Qué cambia | Commit |
|---|---|---|
| 1 (03-12, Nicolás) | máscara de S20b unida a una sin nieve (pluma sobre roca) | `b7ff79a` |
| 2 (06-12, pedida en el prompt de S35) | (a) R por **día** contra los 45 días de 2025 (antes, cuadros de 7 días de 2026); (b) referencia de la máscara = **mediana** por celda del día − 10 al día + 10, celdas con menos de 3 valores sin referencia, paso 2 a los 12 días de la pasada; control de suelo en 2025 | `62e7425` |
| 3 (06-12, Claude; confirmada por Nicolás el mismo día) | la parte de S20b de la máscara también sólo con componentes que nacen a 6 km o menos | `4c8ea74` |

**Por qué la 3.** Con la mediana, el retro del 08-11 marcó 3,8 km² de bordes de nieve en deshielo a 6 a 15 km al NE
(no son pluma: iba al S) que en una pluma tenue podían quedarse con el píxel con verdad.
`figuras/fino_2026-11-08_e12_color.png`.

**Línea base roja** (todo en verde):
1. Sin enmiendas, `s35a_medir.py --sin-enmiendas` reproduce **exacta** la medida del 03-12
   (`resultados/s35a_medida_2026-12-06_base.json`, `scripts/s35a_comparar_base.py`). La máscara vieja del 25, 27 y
   28-11 sale idéntica celda por celda (`fino_*_base.json`; la lista de referencias suma ahora la pasada del 03-12, que
   cambia la nieve de referencia del 28-11 y no la máscara: es la dependencia de la fecha que corrige la enmienda 2).
2. R por día de los retro: 25-10 en (43, 44), k = 2 de n = 45 (R 0,044, acierto); 08-11 en (44, 46), 0 de 45 (R 0,00,
   acierto). p_e por día: 0,00 y 0,03 (por cuadro eran 0,03 y 0,18). Control positivo por día: 0,63 y 0,82.
3. Mediana sintética: limpia con 2 de 5 contaminadas, contaminada con 3 de 5, sin referencia con 2 despejados.
4. Control de suelo 2025 (Sentinel-2B 25-11-2025, decide): máscara sin nieve **0,0 km²** a 6 km o menos: pasa. El de
   2026 que fijaba la enmienda 1 resultó ser la Sentinel-2C del **08-11**, mañana con pluma conocida: marca 2,0 km² al
   S del cráter, donde S20b ubicó la pluma. No decide (la enmienda 2 ya lo preveía).
5. Retro 08-11 con las tres enmiendas: nada más allá de 6 km y 1,94 km² de pluma a 2 a 4 km al S (mínimo 1,5).

**Lo que la mediana cambió en el 08-11** (informativo): la pluma del S ya no cae en la parte de S20b (la mediana no
ve nieve bajo ella) y la recoge la parte sin nieve; la unión a 0 a 6 km queda en 2,4 km² (la original tenía 3,2).

**Pasadas posteriores al 30-11** (`resultados/rotulos_2026-12-06.md`, commiteado antes de leer GOES; no se leyó GOES
de ningún día posterior al 30-11):

| Pasada | Paso 1 | Estado |
|---|---|---|
| Sentinel-2B 03-12 14:53 | nube o sombra 0,023 a 0 a 5 km | candidata; paso 2 desde el **15-12** |
| Landsat 9 04-12 14:34 | Fmask 1,00 | descartada; tampoco sirve para la prueba de 100 m (S21a1) |
| Sentinel-2C 05-12 14:43 | SCL 0,69 | descartada |

**Eventos evaluables: 0.** Retro de la enmienda 1 (25, 27, 28-11): paso 2 desde el 07, 09 y 10-12.

**Costo de la espera de 12 días.** Una pasada del 20-01-2027 o posterior no alcanza a tener su paso 2 antes del plazo
(31-01-2027); se corre ese día con lo que haya, como dice la enmienda 2.

**Próximos pasos.** Desde el 15-12: `s35a_fino_s2.py S2B_19HBV_20261203_0_L2A` (paso 2 con las enmiendas), rótulo en
las figuras `_enm`, commit y push, y recién entonces agregarla a `EVENTOS_E12` de `s35a_medir.py` (con la carpeta GOES
de `H23_DIR=D:\goes_notas\s35\s35a\goes`) y medir. Cada semana: `s35a_catalogo.py` y paso 1 de las nuevas. Desde el
07-12, los retro de la enmienda 1. Landsat 8 del 12-12 para la prueba de 100 m.

---

# Estado al 03-12-2026 (registro)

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
