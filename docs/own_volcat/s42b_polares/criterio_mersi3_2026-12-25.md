# S42b: ¿se distingue una emisión de Chillán en MERSI-3? Criterio, 25-12-2026

Escrito y empujado **sin haber abierto ni bajado ningún dato de MERSI-3**, tampoco sus vistas previas. De MERSI-3 sólo se consultó el catálogo.

**Decisión: con las tres fechas conocidas la prueba NO TIENE OPCIÓN y no se corre.** FY-3F pasó antes de la imagen fina en las tres. El 18-10
la nube aún no había salido del cráter. El 08-11 había salido a lo más el borde delantero. El 13-11 pudo haber salido, pero sobre la nieve
una nube a esa altura casi no contrasta. No se justifica pedir la cuenta por estas tres fechas. El §4 deja la prueba congelada para una pasada futura.

**Prueba aparte:** la comparación de días con pulso y sin pulso está en `criterio_pulsos_2026-12-25.md`. No comparten datos ni rótulos.

## 1. La pregunta

¿Se distingue en 10,8 y 12,0 µm, a 250 m, una emisión de Chillán cuya posición conocemos por la imagen fina?

## 2. Por qué no hay opción con las fechas conocidas

Cálculo: `scripts/poder_mersi3.py`; salidas `resultados/poder_mersi3_ref_*.txt`. Viento y temperatura del aire: GFS vía Open-Meteo.

### 2.1 Edad de la nube contra el desfase

La edad es la distancia desde los puntos calientes dividida por el viento de 700, 650 y 600 hPa (3,1 a 4,4 km). Entre paréntesis, el borde delantero.

| Fecha | MERSI-3 pasó | Edad del centro (borde), min | Qué había en ese momento |
|---|---|---|---|
| 18-10 | 2 min antes | 0,3 a 0,6 (1,1 a lo más) | nada: no había salido, con ninguno de los tres vientos |
| 08-11 | 14 min antes | 6,6 a 10,3 (10,5 a 16,3) | a lo más el borde delantero, y sólo con el viento más lento |
| 13-11, nube cercana | 10 min antes | 5,1 a 12,7 (6,2 a 15,6) | no se sabe: depende de la altura |
| 13-11, nube lejana | 10 min antes | 8,6 a 21,5 (10,5 a 26,1) | probablemente ya había salido, si es del volcán |

Supone que la nube salió de los puntos calientes y viajó con el viento del modelo, que en la cumbre puede errar. Si en vez de bocanadas el volcán
emite de forma continua, habría algo que ver, pero sería **otra** emisión, de posición desconocida. Eso ya no es la pregunta del §1.

### 2.2 Contraste térmico

La nieve de la cumbre está cerca de 273 K, y el aire a la altura de estas nubes también. Una nube densa toma la temperatura del aire, así que
contrasta poco. Superficie medida por Landsat 9 el 17-10 en el lugar de cada nube. El signo menos es nube más fría.

| Nube | Superficie | Aire a unos 3,7 km | Aire a unos 4,3 km | Señal máxima (nube opaca) por píxel |
|---|---|---|---|---|
| 18-10 | 297 K, cráter caliente | 269,6 K | 265,2 K | -8 a -9 K con 0,29 del píxel cubierto, pero la nube no había salido |
| 08-11 | 274 K, nieve | 274,9 K | 270,3 K | **+0,8 a -3,8 K** |
| 13-11, cercana | 274 K, nieve | 278,3 K | 273,1 K | **+4,4 a -0,8 K** |
| 13-11, lejana | 290 K, sin nieve | 278,3 K | 273,1 K | -12 a -17 K, donde también lo haría cualquier cúmulo |

Son topes. En Landsat 9 del 02-11, sobre la elipse densa, se midieron 271,2 K contra 273,4 K del entorno a 100 m: unos 2 K.

### 2.3 Ruido y falsa alarma sobre el terreno real

El ruido del sensor (0,30 K por banda; 0,42 K en la resta, si son independientes; 0,60 K en la resta de dos fechas) no es lo que manda en
10,8 µm. Manda la montaña: la nieve cambia, y el sol calienta distinto cada ladera. Se midió con Landsat sin emisión, promediado a 270 m, más ruido,
en nieve entre 1.900 y 2.700 m. Mínimo detectable con 5 % de falsa alarma y 80 % de detección, píxel suelto y (promedio de 3 por 3):

| Zona de búsqueda | 10,8 µm, referencia a 8 días | 10,8 µm, referencia a 32 días | Resta, referencia a 8 días |
|---|---|---|---|
| 0,4 km (9 px) | -2,4 K (-1,5) | -3,6 K (-2,6) | -2,1 K (-0,8) |
| 1 km (45 px) | -4,1 K (-3,3) | -4,2 K (-3,0) | -2,3 K (-1,0) |
| 2 km (177 px) | -5,6 K (-4,3) | -5,5 K (-3,6) | -2,7 K (-1,3) |

**Buscar cuesta caro.** Pasar de 0,4 a 2 km de radio lleva el mínimo del píxel suelto de 2,4 a 5,6 K. El 08-11 ni su tope (-3,8 K) alcanza con
2 km de búsqueda y píxel suelto, y con promedio de 3 por 3 queda en el límite. El 13-11, sobre nieve, no alcanza con ninguna.

**La resta 11 menos 12 µm no decide.** En el píxel suelto pide -2 K o más. Una nube de agua no la baja, y la franja con ceniza del 25-10 dio
-1,5 K a 100 m. Sólo tendría opción con una pluma de ceniza que llene 3 por 3 píxeles. La prueba se define sobre 10,8 µm y la resta se informa.

### 2.4 El mejor caso posible: emisión real y desfase cero

Landsat a 270 m, con la referencia del 17-10. **02-11: pasa** (-3,9 K en 3 por 3 contra umbral de -2,8 K a 1 km; con 2 km queda justo en el
umbral). **25-10: no pasa** a menos de 2 km del cráter (-0,7 K). La resta no pasa en ninguna. Aquí la referencia fue la misma fecha en que se calculó
el umbral y no se sumó ruido, así que es optimista. Además el 02-11 el píxel más frío está cerca de los cráteres: **que se enfríe un punto caliente
da la misma señal que una nube encima**.

## 3. Trato de cada pasada

| Pasada | Gránulo `0250M` | Papel | Reparo resuelto por adelantado |
|---|---|---|---|
| 18-10 | 14:40 | no entra | nube no nacida |
| 08-11 | 14:35 | no entra | nube no nacida casi entera; contraste de signo incierto. Ya era informativa en S41 |
| 13-11 | 14:40 | no entra | edad incierta, sin contraste sobre nieve, posible nube meteorológica. **No cuenta a favor en ningún caso** |
| 21-09 | 14:55 | control disponible | cenital 43°, 6 min después de la imagen fina |
| 17-10 | 15:00 | control disponible | cenital 45°, 26 min después |
| 05-11 | 13:55 | control disponible | cenital 44°, 46 min antes: sólo como referencia de superficie |

Los tres controles tienen gránulo en el catálogo. Que no tengan emisión en la imagen fina no asegura que no la tuvieran a la hora de MERSI-3:
el volcán emite a diario. El 21-09 y el 17-10 tienen además otra pasada (13:15 y 13:20), que no se usa.

## 4. Prueba congelada para una pasada futura

**Entrada, sin mirar MERSI-3.** Una pasada entra si cumple todo:
1. Emisión con contorno leído y empujado desde Sentinel-2 o Landsat, a 10 minutos o menos.
2. Si MERSI-3 pasó antes, la edad del **centro** supera el desfase en 2 minutos o más con los tres vientos. Si pasó después, el desfase es de 5
   minutos o menos.
3. Cenital de 50° o menos, y cumbre visible en la imagen fina (nube de 0,50 o menos a 5 km).
4. Señal posible: 0,35 por (aire a 650 hPa menos superficie de la referencia) por la fracción cubierta en 3 por 3, igual o más fría que el mínimo
   detectable de su zona, con referencia a 8 días. El 0,35 sale del 02-11: 2,2 K medidos sobre 5,9 K posibles a 650 hPa. Es un solo caso.

**Referencia.** La pasada de FY-3F sin nube en 5 km más cercana en fecha, a 10 días o menos y con cenital a 10° o menos del evento.

**Estadístico.** B = temperatura de 10,8 µm del evento menos la referencia, menos el promedio de su entorno de 11 por 11 píxeles, y luego promedio
de 3 por 3. T es el mínimo de B en la zona. **Zona:** disco centrado en la posición de la nube corrida con el viento de 650 hPa hasta la hora de MERSI-3;
el radio es 0,4 km más la mitad de la distancia entre las posiciones que dan 700 y 600 hPa. Si pasa de 1 km, la pasada no entra.

**Nulo.** El mismo T en 1.000 discos iguales sobre nieve de la misma escena, a más de 4 km del cráter y fuera de ±45° del viento. p es la fracción de
discos con T igual o menor. Los discos se traslapan, así que p es aproximado.

**Controles, fijados por geografía:**

| Control | Relieve | Nieve | Agua | Papel |
|---|---|---|---|---|
| Macizo de Chillán, 4 a 18 km | 1.900 a 2.700 m, pendiente mediana 17° | sí, por construcción | 0 km² en la corona (S38) | nulo |
| La misma zona del cráter, en el control de fecha más cercana | 2.445 a 3.107 m | 68 a 88 % en 2 km | 0 | decide |
| Cumbre de Longaví (-36,19; -71,16), mismo gránulo | se mide con el modelo de terreno antes de abrir | se exige en ambas fechas, en 0,60 o más del disco | 0 km² (S38) | decide |
| Antuco | | | 51 km², Laguna del Laja | **excluido** |

Los discos del macizo no tienen puntos calientes: por eso hace falta el control en el propio cráter.

**Rótulos, uno por pasada:**
- **SE DISTINGUE EN ESTA PASADA:** p de 0,05 o menos, los dos controles que deciden con p mayor que 0,05, y el mínimo a más de 0,5 km de los puntos calientes.
- **CONFUNDIBLE:** igual, pero el mínimo cae a 0,5 km o menos de los puntos calientes, o algún control también da 0,05 o menos.
- **NO SE DISTINGUE:** p mayor que 0,05.
- **NO DECIDIBLE:** no entra, no hay referencia o falla el §5.

No se combinan pasadas en una cifra ni se calcula tasa de acierto. Se mide una vez; no se cambian radio, plantilla, altura ni referencia después.

**Qué no puede decir:** si es ceniza, vapor o gas; si MERSI-3 sirve para detectar sin saber dónde mirar; su falsa alarma como detector; ni nada de GOES
o VOLCAT. Una o tres pasadas no validan un detector. NO SE DISTINGUE no prueba que no hubiera nube.

## 5. Prueba del instrumento, antes de mirar el cráter

Con un disco de 5 km tapado sobre el cráter en todo el código y las figuras:
1. **Ubicación:** calce de la orilla de la Laguna del Laja y de la costa a 1 píxel (0,25 km) o menos. Si es más, se corrige con ese corrimiento, una vez; si pasa
   de 4 píxeles, no se usa.
2. **Terreno:** el calce de laderas a 2.000 a 3.000 m en nieve contra Landsat no puede diferir más de 1 píxel del de la orilla. Vigila la paralaje: a
   45°, 3 km de cota corren 3 km si el archivo no la corrige.
3. **Bandas:** en 10,8 y 12,0 µm, menos de 1 % de píxeles sin dato en 20 km, y sin rayas: la media por detector no se aparta más de 0,3 K de la de sus vecinos.
4. **Ruido:** desviación en agua despejada de 0,45 K o menos en 10,8 µm. La resta, de 0,65 K o menos.
5. **Temperatura:** mediana en mar despejado a 2 K o menos de la de GOES-19 a la misma hora, leída sólo sobre el mar.

Si 1 o 3 falla, NO DECIDIBLE. Si falla 4 ó 5, se informa y la resta no se interpreta.

## 6. Orden de bajada, si algún día hay cuenta

Cada pasada son `0250M` (788 MB) más `GEOQK` (390 MB): **1,18 GB**. De a una: bajar, comprobar, recortar a 60 km de Chillán, verificar el recorte y borrar
el original. Orden: referencia, prueba del instrumento con ella, control, y el evento al final. Si D: queda con menos de **8 GB** antes de una bajada,
se detiene, para no tocar el piso de 6,5 GB. Nada va a git salvo tablas y figuras propias.

## 7. Orden respecto de S35a

FY-3F coincide con Landsat 9 el 05-01-2027 (7 min antes) y con Sentinel-2A el 09-01-2027 (2 min antes). Esas imágenes finas pueden ser pasadas de S35a.
**El rótulo de S35a de esa fecha se empuja antes de abrir MERSI-3**, y el contorno de esta prueba se lee después de ese rótulo. No se abre
nada del 15-12 ni del 18-12. En ambas fechas MERSI-3 vuelve a pasar **antes**: el 09-01 sólo entraría una nube de más de 4 minutos de edad.

## 8. Lo que espero

Que casi ninguna pasada entre. Para que la prueba valga hace falta una pasada de MERSI-3 junto o poco después de la imagen fina, con una nube densa de 0,8 km o
más, y aire bien más frío que el suelo.
