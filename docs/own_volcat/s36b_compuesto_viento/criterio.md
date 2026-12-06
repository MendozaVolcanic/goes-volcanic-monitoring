# S36b: la señal de S35e en coordenadas del viento. Criterio de lectura, 06-12-2026

**POST HOC y descriptivo.** No decide nada ni cambia el rótulo SIGUE AL VIENTO de S35e, ni toca la repetición de S36a.
Escrito, commiteado y empujado **antes** de calcular un solo mapa, para no leer la imagen a gusto. Lo único que se
conoce de antemano son las cifras de S35e y de su post hoc de S36 (`docs/own_volcat/s35e_rotacion_viento/INFORME.md` y
`POSTHOC_S36.md`): el valor c por día y su rumbo, no su forma en el plano.

## 0. Por qué

S35e mide una sola cifra por cuadro: el cuarto a sotavento (±45° del viento GFS de 650 a 550 hPa) menos el de
barlovento, en la corona de 4 a 20 km. Esa cifra no distingue entre dos cosas físicamente distintas:

- **Una pluma**: una capa tenue que sale del cráter y se aleja con el viento. Enfría la diferencia 11,2 menos 12,3 µm en
  una franja angosta (2 a 4 píxeles de ancho, como las de VOLCAT), centrada en el eje del viento, más fuerte cerca del
  cráter y más débil a medida que se diluye.
- **El sotavento meteorológico**: nubes, humedad o descenso de aire a un lado de la cordillera, o un patrón amarrado al
  relieve (un valle, la ladera chilena más baja y más caliente). Ocupa un sector ancho, de medio plano o más, no nace en
  el cráter y no necesariamente se debilita con la distancia.

El post hoc de S36 mostró que la señal sale de 6 días con viento hacia el O, y que las vecinas esas fechas no la
muestran. Mirar la forma en el plano es la manera más directa de ver cuál de las dos es.

## 1. Datos (nada se baja)

Los cubos de S35e en `D:\goes_notas\s35\s35e\{chillan,antuco,longavi}_{2025,2026}.npz` (A_p de la corona de 4 a 20 km,
compuerta G, rumbo θ y rapidez V del GFS por cuadro de la franja 13:00 a 21:00 UTC, acimut corregido por paralaje a
4,5 km), con los mismos días de S35e (2026 sin el 25-10 ni el 08-11). Relieve: `ZDEM` de la grilla de S29, en el píxel
de origen de cada píxel de la corona.

## 2. El compuesto

- **Coordenadas del viento**: cada píxel de la corona, en su posición corregida por paralaje, se pasa al sistema del
  viento de su cuadro: x a sotavento (en el sentido hacia donde sopla θ), y transversal (positivo a la derecha mirando a
  sotavento). Origen en la cumbre.
- **Cuadros**: exactamente los que S35e cuenta para el día d con el viento e (compuerta, V ≥ 3 m/s, al menos 5 píxeles
  en cada cuarto), y el día sólo si llega a 6 cuadros con ese viento. Así el compuesto reproduce a S35e.
- **Celdas**: (1) polares, 12 sectores de 30° centrados en 0°, ±30°, ..., 180° respecto del eje del viento, por cuatro
  anillos de 4-8, 8-12, 12-16 y 16-20 km (distancia corregida por paralaje); (2) cartesianas de 2,5 km de lado entre
  −20 y +20 km, sólo para la imagen.
- **Por cuadro**, media de A_p de los píxeles que caen en cada celda; **por día y viento**, media de esas medias sobre
  los cuadros válidos: K[d, e, celda].
- **Lo observado menos el nulo**: c[d, celda] = K[d, d, celda] menos la media de K[d, e, celda] sobre los otros días e
  evaluables del mismo año y volcán (el nulo de S35e: el mismo GOES con el viento de otro día). Todo lo que no gira con
  el viento del día (ruido fijo de píxeles altos, nieve, depósito) se cancela.
- **Entre días**: media simple de c[d, celda] sobre los días del grupo, con su error típico (desviación entre días
  sobre la raíz de n).

**Grupos**, por el rumbo medio de sotavento del día de S35e (`s35e_resultado.json`): **O** = 180° a 360°; **SE** = 90° a
180°. Los días al NE (0° a 90°) quedan fuera de ambos y sólo entran al compuesto de todos los días. Grupos leídos:
Chillán 2026, Chillán 2025, Antuco 2026 y Longaví 2026, cada uno O y SE. Informativos (se muestran, no se clasifican si
tienen menos de 4 días): Antuco 2025 O (el control que llegó a p 0,021) y Antuco y Longaví 2026 en las fechas de los
días hacia el O de Chillán 2026 (la comparación por fecha de S36). Un grupo con menos de 4 días se dibuja pero no se lee.

## 3. Plantillas: cómo se ve una pluma en esta imagen

- **Plantilla exacta**: la pluma sintética del modo `--poder` de S35e (δ = 0,5 K restado a los píxeles a ±15° del θ del
  cuadro y a menos de 12 km de distancia sin corregir), inyectada en Chillán 2025; la plantilla es el compuesto con la
  inyección menos el compuesto sin ella, sobre todos los días evaluables. Es la forma que tendría una pluma de 0,5 K si
  el GFS acertara el rumbo exacto.
- **Plantilla con error de rumbo**: lo mismo, pero la pluma inyectada sigue θ más un error fijo por día, normal de 30°
  de desviación (semilla 0). **El 30° es ilustrativo, no medido**: el repo no tiene una medida del error de rumbo del GFS
  en la cumbre de Chillán. Muestra cuánto se ensancharía una pluma real por ese error.
- **Prueba de que la lectura no está rota**: la plantilla exacta tiene que salir clasificada FORMA DE PLUMA con las
  reglas de forma de §5 (la de legibilidad no se le aplica: la plantilla no tiene ruido). Si no, las reglas están mal: se dice y no se clasifica ningún grupo.

## 4. Las cifras de forma (sobre las celdas polares)

- **Perfil angular** P(φ): media de c en los anillos de 4 a 12 km, por sector. **m** = su mínimo; **φmin** = el sector
  del mínimo.
- **Ancho W**: los sectores contiguos al de φmin con P ≤ m/2, contando el propio, por 30°. (Con m ≥ 0 no hay lóbulo
  frío y W no se define.)
- **Caída con la distancia**, en el sector φmin: R_in = media de los anillos de 4 a 12 km; R_out = el anillo de 16 a 20
  km. **Decae** si R_out > R_in/2 (afuera queda menos de la mitad de frío que adentro).
- **Eje**: E = media de c en el sector 0° y los anillos de 4 a 12 km.
- **Barlovento**: media de c en los sectores con |φ| ≥ 120°, anillos de 4 a 20 km.
- **Relieve**: el mismo compuesto hecho con la cota del píxel en lugar de A_p (cuánto más alto o más bajo queda el
  terreno en cada celda con el viento del día que con el de otro día). Se informa r de Pearson entre el mapa cartesiano
  de c y el de la cota, sobre las celdas con dato, y el perfil angular de la cota.
- **Azar**: 200 reasignaciones (semilla 0) en que cada día del grupo se compone con el viento de otro día evaluable al
  azar del mismo año y volcán, menos el mismo nulo. Da la banda del 5 al 95 % de P(φ), la distribución de m y la fracción
  de mapas al azar que las reglas de §5 clasifican como pluma.

## 5. Lectura (escrita antes)

En cada grupo con al menos 4 días:

- **SIN FORMA LEGIBLE**: m no queda bajo el percentil 5 de m en los mapas al azar. Lo frío que haya no se distingue de
  lo que da un viento cualquiera, y no se lee forma.
- **FORMA DE PLUMA**: legible, y además φmin en 0° o ±30°, W ≤ 90°, decae con la distancia, y el barlovento no más frío
  que m/2. Un lóbulo frío angosto sobre el eje, más fuerte cerca del cráter.
- **FORMA DE SECTOR (meteorología)**: legible, y además W ≥ 150°, o φmin a 60° o más del eje, o no decae (R_out ≤ R_in,
  es decir, igual o más frío afuera que adentro).
- **INTERMEDIA**: legible y ni una ni otra (por ejemplo, W de 120°, o angosto sin caída clara).
- **Calificativo de relieve**: si |r| ≥ 0,5 con la cota, se agrega "ligada al relieve". Si la forma es de pluma y la
  cota también tiene su extremo en el sector 0° de 4 a 12 km, se lee **PLUMA O VALLE: la imagen no separa**.
- **Si más del 10 % de los mapas al azar salen FORMA DE PLUMA**, la clasificación no discrimina en ese grupo y se dice.

Lo que se espera de cada hipótesis en los grupos clave: si es pluma, Chillán 2026 O sale FORMA DE PLUMA y Antuco y
Longaví esas fechas sin forma legible; si es sotavento meteorológico, Chillán 2026 O sale FORMA DE SECTOR, y lo más
probable es que alguna vecina o Antuco 2025 O muestre el mismo sector.

**Expectativa escrita antes**: el c de Chillán en los días hacia el O es de unos −0,2 K por día medido en cuartos de
90°, y la pluma sintética de 0,5 K mueve el T de S35e sólo −0,02 K a −0,07 K respecto de la muestra sin pluma (la cuña
de ±15° y 4 a 12 km es cerca de un noveno del cuarto). Para que una cuña angosta dé −0,2 K en el cuarto tendría que
enfriar del orden de 2 K, el doble de lo que S20b midió en el píxel con pluma. Por eso lo más probable, antes de mirar,
es un sector ancho o intermedio. Con 6 días hacia el O, también es posible SIN FORMA LEGIBLE.

## 6. Línea base roja

1. El compuesto tiene que reproducir a S35e: calculando con la misma maquinaria el cuarto de sotavento menos el de
   barlovento por cuadro, la matriz M[d, e] tiene que coincidir con `s35e_medir.matriz` (diferencia máxima ≤ 1e-6 K), y
   c del cuarto con el c por día del post hoc de S36.
2. Con un viento constante hacia el SE para todos los días, c tiene que ser cero en todas las celdas (no hay rotación
   que separe lo observado del nulo).
3. La plantilla exacta tiene que concentrarse en el sector 0° de 4 a 12 km (la inyección vive ahí); si aparece en otro
   lado, la rotación está mal.

## 7. Lo que no puede decir

Si lo frío es ceniza, gas, agua o nube meteorológica; nada de 0 a 4 km del cráter (la corona empieza a 4 km, así que
"nace en el cráter" se lee como "más fuerte en 4 a 8 km que afuera"); nada de la noche ni de la mañana. Con 6 días hacia
el O, cualquier forma es una descripción con mucho ruido, no una prueba. No cambia el rótulo de S35e ni la repetición de
S36a.

## 8. Reglas

Nada se baja; piso de D: 6,5 GB; nada de VIIRS ni de SSEC al repo; no se toca el dashboard, `src/`, D:\vrp-trabajo, la
carpeta principal ni `D:\goes_notas\s36\s36a`. Salidas pesadas (si las hay) en `D:\goes_notas\s36\s36b`.
