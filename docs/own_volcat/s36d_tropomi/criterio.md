# S36d: ¿ve TROPOMI la pluma diaria de Chillán? Criterio (escrito antes de calcular, 06-12-2026)

## Pregunta

Entre septiembre y diciembre de 2026, ¿cuántos días ve TROPOMI (Sentinel-5P, SO2) una pluma de Nevados de Chillán
por sobre el ruido, a menos de 50 km del cráter, y con qué rumbo? ¿Coincide ese rumbo con el viento GFS de 650 a
550 hPa que usó S35e? Es factibilidad: no se mide nada de GOES y no se abre ningún cubo GOES del 25-11-2026 en
adelante (reservados a S36a).

## Por qué

S35e encontró una señal débil en GOES que gira con el viento GFS, pero el GFS de 1 grado no es el rumbo real de la
pluma. Una verdad independiente del rumbo de cada día cambiaría esa prueba. TROPOMI mide SO2 en el ultravioleta una
vez al día (paso de las 13:30 hora solar, 17:30 a 20:00 UTC en Chile), con píxeles de 5,5 x 3,5 km.

Antecedentes ya vistos antes de escribir esto (no son resultado):
- VolcPlume-v1 no publica nada (un commit del 05-04-2026, sin datos ni releases).
- MOUNTS-Chile publica la masa de SO2 de MOUNTS por paso de TROPOMI: Chillán no tiene ninguna detección de MOUNTS
  desde 2021 (198 pasos de julio a diciembre de 2026, todos en el piso de 0,1 t). El detector de MOUNTS es
  conservador; por eso se mira el L2 píxel a píxel.

## Datos

- L2 SO2 OFFL de TROPOMI, espejo público de AWS (`s3://meeo-s5p/OFFL/L2__SO2___`, sin cuenta), leído por rango de
  bytes: sólo una caja alrededor de Chillán (latitud -40,5 a -32,0, longitud -75,5 a -67,5). Las mismas órbitas que
  lista el CMR de NASA (GES DISC pide aceptar la EULA de Sentinel en Earthdata; no se usa).
- Ventanas: 2026-09-01 a 2026-12-01 (lo que hay en AWS) y, como referencia del mismo lugar y estación,
  2025-09-01 a 2025-12-01.
- Cambio de procesador: 2.8 hasta el 07-11-2026, 3.0 desde el 08-11-2026. Los umbrales se calibran por grupo
  (2025, 2026 v2.8, 2026 v3.0).
- Viento: GFS 1 grado, media de 650, 600 y 550 hPa, interpolado al cráter (`s34d_medir.leer_gfs`, sin cambios),
  lineal en el tiempo a la hora del paso de TROPOMI sobre el cráter. Caché de S27a (2026-09-21 a 2026-11-24); las
  horas que falten se bajan con el descargador de S27a a una carpeta propia (D:\goes_notas\s36\s36d\gfs).
  Rumbo = hacia dónde sopla.

## Variables y calidad

- Columna: `sulfurdioxide_total_vertical_column_7km` (caja a 7 km s.n.m.). La pluma va a 4 a 5 km s.n.m.; la caja de
  7 km sólo cambia la escala (subestima la columna), no dónde está el SO2. Se reporta también la caja de 3 km como
  segunda escala.
- Píxel válido: `qa_value > 0,5` (recomendación del Readme del producto, issue 2.10, p. 5).
- Cráter: (-36,863, -71,377).

## Medida

Por paso de TROPOMI que cubra el cráter:

1. Fondo: píxeles válidos a 100-300 km del cráter, sin los que caen a menos de 60 km de emisores conocidos
   (Copahue, Planchón-Peteroa, Callaqui, Lonquimay, Llaima, Villarrica) ni de Concepción-Coronel. Mediana y
   sigma robusta (1,4826 x MAD). z = (columna - mediana) / sigma.
2. Paso evaluable: al menos 50 % de los píxeles a menos de 50 km del cráter son válidos.
3. Objeto de pluma: componente conexo (vecindad de 8 en la grilla del L2) de píxeles válidos con z >= 2 que tiene al
   menos un píxel a menos de 10 km del cráter; sólo cuentan sus píxeles a menos de 50 km. Estadístico S = suma de z
   del objeto (0 si no hay objeto).
4. Si dos pasos del mismo día son evaluables, se usa el de menor ángulo cenital de observación en el cráter (píxel
   más chico). Se decide antes de mirar S.
5. Umbral: S95 = percentil 95 de S en controles, por grupo. Controles: puntos de una grilla de 0,5 grados en la
   franja cordillerana (latitud -39,5 a -34,0, longitud -72,5 a -69,5) a más de 100 km de Chillán y a más de 60 km
   de los emisores y de Concepción-Coronel, cada uno tratado igual que el cráter en los mismos pasos. Así la falsa
   alarma por paso queda en 5 % por construcción.
6. Día con pluma: S > S95. Se cuentan días con pluma de 2026 y se comparan con lo esperado por azar (5 % de los días
   evaluables; binomial, una cola). 2025 se informa al lado como referencia del mismo sitio.
7. Rumbo del día: acimut del centroide, pesado por z, de los píxeles del objeto entre 5 y 50 km del cráter. Si no
   hay píxeles en ese anillo, el día cuenta como detectado sin rumbo.
8. Acuerdo con GFS: diferencia angular |rumbo TROPOMI - rumbo GFS| (0 a 180 grados). Si el rumbo fuera al azar, la
   fracción con diferencia de 45 grados o menos sería 0,25. Se informa aparte cuando el viento GFS es menor que
   3 m/s (rumbo mal definido, `V_MIN` de S34d).

## Lectura (fijada antes)

Se cuenta en la ventana de S35e (2026-09-21 a 2026-11-24, 65 días) los días con rumbo de TROPOMI:
- ALCANZA para una versión de S35e con el rumbo de TROPOMI: 20 días o más con rumbo y la tasa de detección en 2026
  supera la falsa alarma (p binomial < 0,01).
- PARCIAL: 10 a 19 días con rumbo, o 20 o más sin superar la falsa alarma con p < 0,01.
- NO ALCANZA: menos de 10 días con rumbo.

Si alcanza, sólo se propone el criterio de esa versión; usar TROPOMI como verdad lo decide Nicolás.

## Línea base roja

Antes de leer Chillán se comprueba que el método ve una pluma de SO2 cuando la hay: se corre igual sobre
Planchón-Peteroa (-35,24, -70,57; su fondo excluye a Chillán y a los demás emisores), el único volcán de la caja con
detecciones de MOUNTS en las ventanas (17 pasos en sep-nov de 2025, 2 en oct de 2026; Copahue no tiene ninguna, lo
que se comprobó en el CSV de MOUNTS-Chile antes de escribir esto). Se reporta cuántos de los días que MOUNTS detecta
quedan sobre S95 con este método. Si quedan menos de la mitad, el método es menos sensible que MOUNTS y no se lee
Chillán como "no la ve": se informa como no decidible.
