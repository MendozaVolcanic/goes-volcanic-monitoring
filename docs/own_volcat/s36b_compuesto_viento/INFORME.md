# S36b: la señal de S35e en coordenadas del viento. Informe, 06-12-2026

**POST HOC y descriptivo.** No decide nada ni cambia el rótulo SIGUE AL VIENTO de S35e, ni toca la repetición de S36a.
Criterio escrito y empujado antes de calcular: `criterio.md` (commit a971ec4). Script `scripts/s36b_compuesto.py`,
cifras en `resultados/s36b_compuesto.json`.

## Para geólogo

**La pregunta.** S35e encontró que, en primavera de 2026, el lado de Chillán hacia donde sopla el viento queda algo más
frío en la diferencia 11,2 menos 12,3 µm, y el post hoc de S36 mostró que eso sale de 6 días con viento hacia el O.
Pero S35e resume cada cuadro en una sola cifra (un cuarto de 90° a sotavento menos el de barlovento) y esa cifra no
distingue dos cosas muy distintas: una **pluma** (una franja angosta y fría que sale del cráter y se debilita al
diluirse) y el **sotavento meteorológico** (un sector ancho, nubes, humedad o aire que baja por la ladera, o un patrón
amarrado al relieve). Aquí se dibuja la señal en el plano, girando cada cuadro para que el viento sople siempre hacia la
derecha, y se le resta el mismo cuadro girado con el viento de otros días.

**Lo que se ve.**

1. **En Chillán, ningún grupo de días tiene forma de pluma.** En los 6 días hacia el O, lo frío no está en la cuña
   donde iría una pluma (a ±15° del viento y entre 4 y 12 km), sino lejos y repartido: sobre el eje del viento la
   anomalía es +0,06 K de 4 a 8 km, −0,09 K de 8 a 12 km, −0,18 K de 12 a 16 km y −0,11 K de 16 a 20 km. **Crece con
   la distancia**, al revés de una pluma, que es más fuerte cerca del cráter. El costado derecho del viento, en cambio,
   queda más tibio (+0,16 y +0,17 K a 90° y 120° a la derecha) y el barlovento algo tibio (+0,07 K). Eso es lo que la cifra de S35e convertía en −0,24 K por
   día: una mitad lejana y fría contra una mitad tibia, no una franja.
2. **Y ni siquiera esa forma se separa del azar.** Con sólo 6 días, componer el mismo GOES con el viento de otro día
   cualquiera da lóbulos fríos de la misma hondura en 1 de cada 5 intentos (el mínimo observado, −0,13 K, queda por
   encima del percentil 5 de los mapas al azar, −0,18 K). En los 16 días al SE no hay nada (el perfil de 4 a 12 km queda dentro de ±0,05 K).
   Chillán 2025, sin pluma, tampoco muestra nada.
3. **Un volcán sin pluma sí muestra estructura, y más fuerte.** Antuco, en sus 7 días de 2026 hacia el O y también en
   las 6 fechas hacia el O de Chillán, tiene un lóbulo frío de −0,26 a −0,28 K cerca de la cumbre (4 a 12 km), corrido
   hacia la izquierda del viento y de 120° de ancho, que ningún mapa al azar alcanza. Longaví, en sus 4 días hacia el O,
   tiene uno de −0,15 K perpendicular al viento, a su izquierda. Es decir: los días de viento hacia el O producen, en cumbres sin pluma,
   estructuras frías más marcadas que la de Chillán. La meteorología de esos días basta para dibujar lo que se ve.
4. **El relieve acompaña.** Con viento hacia el O, el lado a sotavento de Chillán es la ladera chilena: de 4 a 12 km
   queda 80 a 170 m más baja que lo que queda a sotavento con el viento de otro día, y más lejos la diferencia crece
   (figura 4). El mapa de Chillán en esos días se parece al
   del relieve (r = 0,46: más frío donde el terreno queda más bajo), cerca del umbral de 0,5 que se fijó antes para
   llamarlo "ligado al relieve", pero sin llegar.

**Cómo se lee.** La imagen no muestra la pluma. Lo que S35e detectó en Chillán en los días de viento hacia el O tiene
la forma de un sector ancho y lejano, más cercano a lo que hace el tiempo a sotavento de la cordillera que a una
columna diluida, y con 6 días no se distingue de lo que da un viento cualquiera. Esto pesa contra leer el SIGUE AL
VIENTO de S35e como pluma, aunque no lo anula: es post hoc, son 6 días, y no cambia el rótulo.

Hay una razón geométrica para que la cifra de S35e se fuera hacia afuera: el cuarto de 90° tiene mucho más área (y
píxeles) lejos que cerca. Los anillos de 4 a 8, 8 a 12, 12 a 16 y 16 a 20 km pesan en proporción 1 : 1,7 : 2,3 : 3. La
cifra de S35e mira sobre todo lo que pasa a 12 y 20 km del cráter, donde una pluma ya estaría más diluida y donde
manda la meteorología. Por lo mismo, la comparación por cuartos de S36 ("Chillán más frío que sus vecinas en 6 de 7
fechas") no veía el lóbulo cercano de Antuco: su cuarto a sotavento promedia ese frío cercano con un borde lejano tibio.

**Si hubiera una pluma, ¿se habría visto?** Depende de cuánto acierte el GFS el rumbo. Una pluma sintética de 0,5 K
con el rumbo exacto (la del modo `--poder` de S35e) da un lóbulo de −0,31 K justo sobre el eje, en la cuña, más fuerte
a 4 a 8 km (−0,41 K) y nulo a 16 a 20 km: con ese tamaño probablemente se habría leído en los 6 días de Chillán
(−0,31 K contra el percentil 5 de −0,18 K de los mapas al azar; no se inyectó en los días de 2026, es una comparación
de magnitudes). La misma pluma con
un error de rumbo de 30° por día (valor ilustrativo, el repo no tiene medido el error del GFS en la cumbre) queda en
−0,09 K, dentro del ruido. Así que esta imagen descarta una pluma de 0,5 K bien apuntada por el GFS en esos 6 días,
pero no una pluma más débil, o una de 0,5 K con un error de rumbo del GFS de 30° o más.

**Lo que esto no es.** No es una prueba ni cambia SIGUE AL VIENTO. No dice si lo frío es nube, humedad o gas. No ve de 0
a 4 km del cráter (la corona empieza a 4 km). Nada de la noche ni de la mañana.

## Figuras

Escala común ±0,3 K. Cada mapa gira el plano para que el viento de 650 a 550 hPa sople hacia la derecha; la izquierda
del viento queda arriba, como en un mapa. Triángulo hueco: la cumbre. Círculos punteados: 4, 12 y 20 km. Líneas grises:
los cuartos de S35e (±45°). Cuña negra: donde vive la pluma sintética (±15°, 4 a 12 km). Azul: más frío con el viento
del día que con el de otro día.

- Mapas de los grupos leídos (Chillán 2026, Chillán 2025, Antuco 2026, Longaví 2026; días hacia el O y al SE):
  `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\nifty-moore-866fc5\docs\own_volcat\s36b_compuesto_viento\figuras\s36b_fig1_mapas_grupos.png`
- Plantillas de pluma (exacta y con error de rumbo de 30°), Chillán 2025 con y sin la pluma sintética, Chillán 2026
  todos los días, Antuco 2025 hacia el O, Antuco y Longaví en las fechas hacia el O de Chillán:
  `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\nifty-moore-866fc5\docs\own_volcat\s36b_compuesto_viento\figuras\s36b_fig2_plantillas_informativos.png`
- Perfil angular de 4 a 12 km con la banda del 5 al 95 % de los mapas al azar y las dos plantillas:
  `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\nifty-moore-866fc5\docs\own_volcat\s36b_compuesto_viento\figuras\s36b_fig3_perfil_angular.png`
- El relieve en las mismas coordenadas (cota con el viento del día menos con el de otro día):
  `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\nifty-moore-866fc5\docs\own_volcat\s36b_compuesto_viento\figuras\s36b_fig4_relieve.png`

(Una vez fusionado el PR, las mismas figuras quedan en la carpeta principal del proyecto bajo
`C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s36b_compuesto_viento\figuras\`.)

## Lectura según el criterio (§5)

| Grupo | Días | Mínimo m (K) y dónde | Ancho W | Sobre el eje por anillo, 4-8 / 8-12 / 12-16 / 16-20 km (K) | m al azar, percentil 5 (fracción ≤ m) | r con el relieve | Lectura |
|---|---|---|---|---|---|---|---|
| Chillán 2026 hacia el O | 6 | −0,127 a −30° | 90° | +0,063 / −0,092 / −0,184 / −0,105 | −0,175 (0,205) | 0,46 | SIN FORMA LEGIBLE |
| Chillán 2026 al SE | 16 | −0,049 a +90° | 30° | −0,055 / −0,019 / +0,012 / −0,009 | −0,120 (0,83) | 0,08 | SIN FORMA LEGIBLE |
| Chillán 2025 hacia el O | 1 | | | | | | no se lee (menos de 4 días) |
| Chillán 2025 al SE | 27 | −0,054 a −120° | 30° | −0,029 / −0,028 / +0,007 / +0,017 | −0,060 (0,105) | 0,40 | SIN FORMA LEGIBLE |
| Antuco 2026 hacia el O | 7 | −0,258 a −30° | 120° | −0,160 / −0,108 / +0,133 / +0,211 | −0,153 (0,0) | −0,11 | INTERMEDIA |
| Antuco 2026 al SE | 17 | −0,097 a 180° | 30° | | −0,165 (0,48) | −0,05 | SIN FORMA LEGIBLE |
| Longaví 2026 hacia el O | 4 | −0,153 a −90° | 60° | +0,017 / +0,020 / −0,048 / +0,245 | −0,136 (0,01) | 0,01 | FORMA DE SECTOR (meteorología) |
| Longaví 2026 al SE | 27 | −0,066 a 150° | 30° | | −0,069 (0,08) | 0,36 | SIN FORMA LEGIBLE |
| *Informativos* | | | | | | | |
| Antuco 2026, fechas hacia el O de Chillán | 6 | −0,279 a −30° | 120° | −0,198 / −0,115 / +0,131 / +0,172 | −0,187 (0,0) | −0,09 | INTERMEDIA |
| Longaví 2026, fechas hacia el O de Chillán | 5 | −0,124 a −90° | 60° | | −0,140 (0,105) | 0,01 | SIN FORMA LEGIBLE |
| Antuco 2025 hacia el O | 3 | −0,276 a 0° | 60° | −0,383 / −0,169 / −0,195 / −0,401 | | | no se lee (menos de 4 días) |
| Chillán 2026, todos | 28 | −0,048 a −30° | 60° | | −0,081 (0,53) | 0,14 | SIN FORMA LEGIBLE |
| Plantilla 0,5 K exacta | 45 | −0,314 a 0° | 30° | −0,410 / −0,217 / −0,070 / 0,000 | | | FORMA DE PLUMA |
| Plantilla 0,5 K, error 30° | 45 | −0,093 a 0° | 30° | −0,110 / −0,075 / −0,024 / 0,000 | | | FORMA DE PLUMA |

Ángulos positivos: a la derecha mirando a sotavento; negativos, a la izquierda. "Fracción ≤ m": cuántos de los 200 mapas al azar (cada día con el
viento de otro día) tienen un mínimo igual o más frío que el observado.

**Aclaración sobre el aviso del 10 %.** El criterio pedía avisar si más del 10 % de los mapas al azar salían FORMA DE
PLUMA. Contando también la regla de legibilidad, esa fracción no puede pasar de 5 % por construcción, así que el aviso
se aplicó a las reglas de forma solas. Por forma sola, entre el 7,5 % y el 24 % de los mapas al azar parecen pluma: un
mínimo cualquiera de un mapa ruidoso tiende a ser un sector angosto, y cae cerca del eje 3 de cada 12 veces. **La
forma sola no discrimina; lo que separa es que el lóbulo sea más hondo que el azar.** En el JSON ese aviso va pegado a
la lectura de casi todos los grupos.

## Línea base roja (§6)

1. El compuesto reproduce a S35e: la matriz M[d, e] calculada con la maquinaria nueva coincide con
   `s35e_medir.matriz` en los cinco volcán-año, con diferencia máxima de 9e-8 K y los mismos días faltantes. El c por
   cuartos de Chillán 2026 hacia el O sale −0,242 K, el mismo que el post hoc de S36 (1 día a −0,165 y 5 a −0,257).
2. Con viento constante hacia el SE en todos los días, c es cero en todas las celdas (máximo 2e-15 K).
3. La plantilla exacta cae en el eje: −0,314 K en el sector 0° de 4 a 12 km, y el sector fuera del eje más frío da
   +0,002 K. Las dos plantillas salen FORMA DE PLUMA, así que las reglas de forma no están rotas.

## Para la repetición S36a (observación, no se tocó nada)

La prueba S1 de la enmienda 1 de S36a compara a Chillán con sus vecinas usando la cifra por cuartos. Esta imagen
sugiere que esa cifra está dominada por los anillos lejanos, y que en los días hacia el O las vecinas pueden tener
estructuras cercanas fuertes que la cifra por cuartos promedia con un borde lejano tibio. No cambia S36a (su criterio
ya está escrito); sirve para leer su resultado.

## Reglas cumplidas

Nada se bajó; se usaron sólo los cubos de S35e en `D:\goes_notas\s35\s35e\`. Bitácora de la corrida en
`D:\goes_notas\s36\s36b\run.log`. Nada de VIIRS ni de SSEC; no se tocó el dashboard, `src/`, D:\vrp-trabajo, la
carpeta principal ni `D:\goes_notas\s36\s36a`. Corrida de 345 s.
