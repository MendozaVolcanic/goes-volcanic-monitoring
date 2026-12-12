# S40: repetir la validación de altura del PR 49 con la máscara de la BTD sola (criterio, escrito antes de medir)

Escrito el 11-12-2026, después de fusionar el PR 173 (fusión aprobada por Nicolás el 11-12) y **antes de bajar ningún
scan**. La medida no se corre hasta que Nicolás apruebe la repetición (decisión 3 de STATUS 0-prev58 §b).

## 1. Por qué

La validación de magnitud del PR 49 (`docs/own_volcat/validacion_magnitud/`) comparó la altura propia contra el bloque
de tope de VOLCAT en 110 scans de 9 eventos. Sólo 1 de 110 tuvo altura propia, porque la máscara de ceniza quedó vacía
en los otros 109. S39 encontró después que la prueba tri-espectral de esa máscara (`detect_ash_enhanced`) borraba
también las erupciones grandes (0 de 25 en el control positivo), y el PR 173 la quitó: la máscara de la escena de
altura es ahora `detect_ash_basic` (BT 11,2 µm > 200 K y BTD 11,2 − 12,3 µm < −1 K), en `src/process/scene.py:359`
de main `f93c65b`.

La pregunta es si la máscara vacía del PR 49 se debía a la prueba tri-espectral (y entonces ahora aparecen alturas que
se pueden comparar con VOLCAT) o a la BTD misma (y entonces nada cambia). El propio PR 49 ya midió un indicio en contra:
en Sabancaya 01-11 05:00, con VOLCAT dibujando una pluma de 7 a 8 km que nace en el cráter, la BTD mínima a menos de
15 km del volcán fue −0,56 K (`PLAN_VALIDACION_MAGNITUD.md`, §3.7), por encima del umbral de −1 K. Esa es una sola
escena; los otros eventos no se midieron así.

## 2. Qué se corre (mismo conjunto, misma regla, sólo cambia la máscara)

- **Scans:** los mismos 110 del PR 49: `volcat_lecturas.json` (sha256 `4615ac74…d577`) menos `exclusiones.json`
  (sha256 `bd04cc21…afe`), sin tocar ninguno de los dos. Ningún evento nuevo, ninguna exclusión nueva.
- **Datos:** GOES-19 L1b full disk de S3 (`noaa-goes19`), bandas C11, C14 y C15 del mismo scan que el PR 49
  (`download_band_at` sobre el instante del cuadro VOLCAT). Los L1b se bajan a `data/raw/` del worktree (disco C:, 18 GB
  libres hoy) y se borran tras cada scan. No se usa D:. Nada de SSEC entra al repo: las lecturas VOLCAT ya están en
  `volcat_lecturas.json` y los PNG se leen de `data/raw/volcat_validacion/` de la carpeta principal, sólo lectura.
- **Salidas:** carpeta nueva `docs/own_volcat/s40_altura_mascara_btd/`. Los JSON del PR 49 no se sobrescriben.

### Etapa A, barata: ¿la máscara nueva ve algo?

Por cada scan, con las tres bandas en memoria:

1. **Línea base roja.** Máscara vieja (copia fija de `detect_ash_enhanced` en
   `docs/own_volcat/s39_control_positivo/scripts/cp_medir.py`, `detectar(z, "enhanced")`) en la caja de ±0,75° del PR 49.
   Tiene que reproducir el PR 49 scan por scan: 1 píxel en Reventador 07-11 20:40 y 0 en los otros 109. **Si un solo
   scan no reproduce, la medida es INVÁLIDA y se detiene** (otro scan, otra caja u otra lectura de bandas que el PR 49).
2. **Máscara nueva** (`detect_ash_basic` de main) en la misma caja: píxeles en la caja y píxeles a menos de 10 km del
   volcán (el disco de anclaje de VOLCAT del PR 49).
3. Se guarda además la BTD mínima y el percentil 5 de la BTD a menos de 15 km, como en §3.7 del PR 49 (descriptivo).

### Etapa B, cara: altura en los scans donde la máscara nueva tiene píxeles

Sólo en los scans con al menos 1 píxel de máscara nueva en la caja, los tres métodos (BT-matching, Wen-Rose, ACHA ∩
ceniza) exactamente como el PR 49: `radius_deg = 0.75`, GFS archivado inyectado con el guard de 3 h, guard de mismo
scan activo, objeto VOLCAT recortado a la misma caja. En los demás scans los tres métodos dan `no_plume` por
construcción (los tres parten de la misma máscara, `acquire_ash_scene`), así que no se corren.

## 3. Regla de lectura (fijada antes de medir)

**Sospecha de S39** ("la máscara vacía explica parte de 1 de 110"), leída con la Etapa A, contando scans con al menos
1 píxel de máscara nueva en la caja:

| Scans con máscara nueva no vacía | Lectura |
|---|---|
| 11 o más de 110 (10 % o más) | **CONFIRMADA**: la prueba tri-espectral explicaba parte del vacío; la Etapa B dice si esas alturas sirven |
| 2 o menos de 110 (la línea base, con ±1) | **REFUTADA para este conjunto**: el límite es la BTD misma, como en Sabancaya 01-11 |
| 3 a 10 | **INTERMEDIA**: se informa por evento, sin conclusión general |

**Altura contra VOLCAT** (Etapa B): el criterio del 16-11-2026 del PR 49, sin cambios. Un scan es consistente si el
bloque del tope VOLCAT se cruza con nuestro intervalo, sin margen, por método; Wen-Rose con su banda β, BT-matching y
ACHA con su p95 como intervalo degenerado. Se informa cuántos scans cumplen, cuántos quedan sobre y cuántos bajo, por
evento y por método. No se fija un umbral de aprobación que el criterio original no tenía.

**Lo que no se hace:** no se cambia el umbral de −1 K ni la caja para "ver más"; no se repite con otra máscara si el
resultado no gusta; no se suman eventos. Una medida, una vez.

## 4. Dos preguntas del instrumento

1. **¿Puede la máscara nueva ver esta señal?** Sólo la ceniza densa: en el control positivo de S39 la BTD sola vio 3 de
   5 erupciones grandes y 0 falsas alarmas. Las plumas de este conjunto son más tenues (Sabancaya tibio y
   semitransparente según §3.7), así que la predicción escrita antes es que Sabancaya (85 de los 110 scans) siga vacío
   y que la lectura salga REFUTADA o INTERMEDIA. Si sale así, no prueba que la máscara esté mal: dice que la validación
   de magnitud necesita plumas más densas que éstas (lo mismo que concluyó el PR 49).
2. **¿Qué daría un resultado nulo?** La línea base roja del paso A.1: la máscara vieja tiene que dar 1 de 110, el número
   del PR 49. Sin eso no se sabe si un cero de la máscara nueva es la física o el montaje.

## 5. Unidad y límites

Los scans de un mismo evento van cada 10 min y no son independientes; el conteo de la Etapa A se informa también por
evento (9 eventos) y la lectura de la tabla de §3 no lleva valor p. Costo estimado: ~97 MB de L1b por scan (PR 49),
unos 10,7 GB bajados y borrados en total; la Etapa A no baja GFS.
