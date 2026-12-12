# V1: lista de caminos por los que cada afirmación podría estar mal

Escrita ANTES de abrir el material citado (ni PLAN.md, ni scripts, ni informes).
Sólo conozco el texto de las afirmaciones que me pasó la orquestadora.

## A1 (ID 301): D3 de S27a no ve un corrimiento fijo; 30,7 % a 3,9 % con 0,2 K

1. El script corrimiento.py no reproduce la tasa de base: el 30,7 % no es la cifra que S27a o S25a informan para la noche (otra ventana horaria, otro conjunto de fechas, otra definición de "disparo": por píxel, por cuadro, k de 11).
2. El script resta 0,2 K a la anomalía con el signo equivocado, o la resta a una variable que no es la que el detector compara con el umbral (anomalía contra base 2025 versus BTD cruda).
3. La tabla D:\goes_notas\s25\s25a\tabla_2026.csv no es la que usó S27a (S27a pudo usar otra tabla, de S26a, o regenerar la suya); la cifra saldría de otro instrumento.
4. "3,9 %" puede ser igual a la tasa de 2025 por construcción (si el umbral es un percentil de 2025, cualquier corrimiento que alinee las medianas lleva la tasa al nivel nominal): eso sería circular, no evidencia de depósito.
5. D3 sí podía ver un corrimiento fijo: hay que leer qué mide D3 (por ejemplo, diferencia antes y después de un evento, o comparación con viento). Si D3 compara fracción de cuadros con y sin algo, un corrimiento fijo no aparece; pero si D3 mide directamente la mediana de la anomalía, sí lo ve.
6. El -0,24 K: puede ser de otra magnitud (BTD cruda, no anomalía), de otra zona (anillo, no cráter) o de otra franja horaria; o S27a sí lo relacionó con la tasa en otra sección.
7. Las correlaciones p 0,012 y 0,017: pueden estar en el JSON pero corresponder a una prueba que el criterio declaró exploratoria o que se informó con otro nombre en el INFORME; o hay muchas correlaciones en el JSON y dos bajo 0,05 son lo esperable por azar (multiplicidad).
8. Explicación alternativa a "depósito": un corrimiento fijo de -0,2 K de noche también lo da la nieve, un cambio de calibración entre años, humedad distinta, o la propia pluma persistente (según la observación del OVDAS hay pluma a diario). Que un corrimiento explique la tasa no dice de qué es el corrimiento.
9. STATUS.md:1430 y :1439 pueden no decir "no repetir depósito ni nieve", o decirlo con una condición que ya recoge la debilidad.
10. El corrimiento podría no ser fijo: si varía noche a noche, restar una constante es un ajuste post hoc con un grado de libertad elegido para dar el resultado (0,2 K elegido a ojo).

## A2 (ID 302): contraste térmico nocturno de 2,4 a 3,2 K

1. La BT11 de "los píxeles de la cumbre" puede estar contaminada por nubes: de noche con nube alta la BT11 baja y el contraste con GFS a 4,5 km se achica o se vuelve negativo; la mediana depende de si se filtró despejado.
2. La altura de 4,5 km puede no ser la altura de la pluma del 25-10 (¿de dónde sale 4,5 km?). Con otra altura el contraste cambia varios K.
3. La relación "BTD = k × contraste" (de -0,23 a -0,31 K) supone una pluma con la misma emisividad y el mismo beta que el 25-10: hay que ver de dónde sale el factor (¿BTD del 25-10 dividida por su contraste?). Si el 25-10 es de tarde con 8 a 14 K de contraste y BTD medida X, la escala lineal vale sólo para pluma ópticamente delgada.
4. El umbral nocturno de la zona (-0,37 a -0,49 K) puede no ser el vigente o ser de otro detector (anillo S22a contra zona S25a).
5. h24_medir puede calcular BT11 con otra unidad u otro recorte (píxeles distintos de los 11 de la zona del cráter).
6. GFS a 4,5 km: interpolación en altura geopotencial; la cumbre está a 3,2 km. La temperatura del aire a 4,5 km versus superficie fría de noche (inversión, nieve) hace que el contraste nocturno sea chico: plausible físicamente. Pero la superficie nevada de noche puede estar MÁS fría que el aire a 4,5 km en algunas noches: contraste negativo daría BTD positiva; un promedio esconde eso.
7. La ventana 03 a 09 UTC es noche local (00 a 06 h): correcto, pero "de tarde 8 a 14 K" podría ser otra ventana distinta de las que usó VOLCAT.
8. Los criterios citados (S20b, S22a, S25a) pueden no haber inyectado una BTD constante: quizás inyectaron en proporción al contraste o midieron el poder sólo de día. Hay que leer cómo se calculó el poder.
9. Aunque el contraste sea bajo, VOLCAT dibujó la pluma de noche (memoria: "VOLCAT ve Chillán de noche sin señal IR"); la conclusión "el poder no vale de noche" es compatible con lo ya sabido y no reabre nada: puede ser cifra cierta con gravedad baja.
10. El script puede no correr hoy (falta caché, módulo h24_medir movido).

## A3 (ID 401): NO CONFIRMA de S32a sale de incluir los días observados en el nulo

1. El recálculo "sólo 2025" puede no ser el nulo anterior a la enmienda (v0): la enmienda pudo cambiar más cosas (estadístico, unidad día, número de réplicas).
2. p 8,2e-6 puede estar bajo el piso de permutación 1/(n+1): si el nulo tiene n réplicas, un p así sólo sale de una aproximación paramétrica (cola normal) o de una enumeración exacta, no de conteo. Ver cómo se calcula.
3. Hipótesis nula: con sólo días de 2025 la nula es "los días observados de 2026 se comportan como un día cualquiera de 2025 en esa métrica". Rechazarla dice que 2026 difiere de 2025 (nieve, pluma persistente, sesgo SE, calibración), no que el detector siga a VOLCAT. La enmienda v1 pudo incluir los días observados justamente para que el nulo absorba el nivel de 2026 y pruebe la coincidencia cuadro a cuadro con VOLCAT.
4. La métrica puede ser "aciertos sobre cuadros P de VOLCAT"; un nulo que permuta días de 2025 con la tasa base de 2025 da pocos aciertos si en 2026 la tasa base es 3 a 10 veces mayor (ya documentado: noche 2026 dispara 24 %). El p bajo reflejaría la tasa base.
5. El script p_sin_obs.py puede reimplementar el nulo con diferencias respecto de s30a_nulo.py (semilla, bloques, n).
6. "Sale entero": puede haber otros motivos del NO CONFIRMA (criterio de 2 días con 5 o más, cobertura, D*).
7. Incluir los días observados en la referencia sesga el nulo hacia NO rechazar (conservador) cuando hay pocos días: con 3 días observados entre N de referencia el efecto debería ser chico salvo que el nulo sea por máximo o esos 3 días dominen la cola. Si pasar de p 8e-6 a no significativo se debe a 3 días, el estadístico es de cola extrema y frágil.
8. Los 3 días observados pueden ser de la confirmación (días nuevos) y su inclusión ser parte del criterio congelado antes de medir: entonces cambiarlo después es post hoc.

## A4 (ID 403): sesgo SE del anillo es nocturno; de día 21/52 en 2025, 32/32 en 2026

1. La tabla D:\goes_notas\s26\s26a\tabla_2026.csv es de 2026: ¿de dónde saca el script los disparos de 2025? Puede leer otra tabla o columnas mezcladas.
2. Definición de "día": ventana UTC; definición de "SE": sector de 90 grados o de 45; S31d pudo usar otra.
3. 32 de 32 en 6 días: n efectivo es 6 días (rachas), y esos 6 días pueden ser los días con VOLCAT (seleccionados), no todos los días de 2026.
4. 52 disparos de día en 2025 contra cuántos días y cuántos cuadros: si 2025 tiene 10 veces más cuadros, la tasa de disparo de día en 2025 es bajísima y los 21/52 son ruido repartido.
5. S31d pudo ya separar día y noche y decirlo; entonces no es hallazgo nuevo, o contradice la cifra.
6. El "anillo" tiene varias coronas (4 a 15 km, 22 a 33 km): el script puede usar otra que S31d.
7. Aunque sea cierto, 32/32 al SE de día con viento dominante del O-NO es lo esperable de una pluma real Y de nube orográfica a sotavento: no distingue.
8. Umbral: 2026 medido con umbral de 2025; nieve de día corre la BTD (S31i): los disparos diurnos de 2026 pueden ser nieve al SE (ladera).

## A5 (ID 201): H1 canales solares cerrada sin prueba válida

1. Los 45 de 46 controles en 12 y 13-11: contar en el archivo de resultados del paso 2; puede ser otra cifra, o los días 12 y 13 no tener objetos VOLCAT (verificar contra el registro de cuadros VOLCAT).
2. Aunque VOLCAT dibujara objetos el 12 y 13-11, los controles pueden estar a otra hora o en otro lugar (fuera de la huella): control contaminado sólo si el píxel de control cae dentro de la pluma.
3. Pareo por BT11: es deliberado (memoria: "control siempre pareado por BT11"); puede ser correcto y no un defecto.
4. El paso 4 nocturno: verificar que los cuadros nocturnos son continuaciones (H28 dice 56 de 60 son continuaciones); pero el argumento original era "VOLCAT ve de noche, luego no puede ser solar". Si el nacimiento es de día, lo solar puede actuar en el nacimiento: lógico. Verificar las horas de los nacimientos (memoria S21: "los 4 nacimientos de Chillán tienen BTD >= 0").
5. NRAT nunca medida: grep puede mostrar que sí se midió con otro nombre (razón 3,9/0,65, "reflectancia 3,9", C07/C02), por ejemplo en S31f (reflejada sin poder) o S19i/S20.
6. H1 pudo cerrarse también por S31f (C02/C05 SIN PODER), que es otra prueba; "sin prueba válida" exigiría que ninguna valga. SIN PODER no es falsada: el rótulo "falsada" seguiría mal.
7. Las tablas LUT de VOLCAT (H15/H16) reproducidas dieron P baja de día: eso es evidencia independiente contra la vía solar en el píxel, aunque no en el nacimiento por ASHPLUMEPUFF.
8. El rótulo en el documento vigente puede ya no decir "falsada".
