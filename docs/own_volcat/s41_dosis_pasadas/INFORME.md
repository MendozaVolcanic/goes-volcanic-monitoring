# S41: ¿baja más GOES-19 donde la imagen fina muestra más pluma? Informe, 24-12-2026

**Rótulo: SIN PODER. GOES de 2026 no se leyó y la medida no se corre** (criterio `criterio_2026-12-24.md` §4, enmienda 1).

## 1. Para geólogo

En 14 pasadas de Sentinel-2 y Landsat del 21-09 al 18-11 con la cumbre a la vista, 12 se pudieron leer y **9 muestran una
emisión**: casi siempre una bocanada de 0,3 a 1 km pegada a los puntos calientes, 0,5 km al SSO del punto de referencia del
cráter. Las imágenes finas la ven bien. El problema es el tamaño: la mayoría cubre menos de una décima de un píxel de GOES,
y la mayor (dos nubes al ENE el 13-11) cubre un tercio.

Eso deja la prueba sin apoyo por dos lados:

- **Un solo día decide.** El 13-11 pesa 72 % del total. Y es la lectura más dudosa: esas nubes podrían ser meteorológicas.
- **La estación imita a la pluma.** Ese día es el último de la serie. En 2025, sin pluma, esos píxeles también bajan hacia
  noviembre, y la prueba daría "sí" 28 de cada 100 veces sin que haya nada. El máximo fijado antes era 8.

## 2. Números

| | Resultado | Exigido |
|---|---|---|
| Días decidibles | 12 (9 con emisión, 3 sin) | 8 o más |
| Días con algún píxel con f ≥ 0,05 | 6 | 5 o más |
| Falsa alarma con días de 2025 | **0,276** | 0,08 o menos |
| Poder con 2 K por píxel lleno | **0,782** | 0,80 o más |
| Poder con 5 K por píxel lleno | 1,00 | informativo |
| Poder con 2 K y 70 % de las pasadas | 0,58 | informativo |

Con la falsa alarma en 0,276, los poderes de la tabla están inflados: parte de esos "sí" saldría igual sin pluma. Ruido de A
entre días en los píxeles cubiertos: 0,37 K. T sin pluma tiene mediana −0,99 K por píxel lleno, cuando debería ser 0.

**Instrumento.** Con una relación sintética de −3 recupera −3,000; con los días corridos, 0,30. El contorno del 08-11 da f 0,38 en
el píxel (44, 46), contra 0,43 de la máscara de S20b.

## 3. Qué no se hizo y por qué

- No se quitó la tendencia estacional, ni se sacó el 13-11, ni se cambió el estadístico para pasar la compuerta: el criterio lo
  prohíbe. Quitar la tendencia estaba escrito sólo como dato informativo.
- Faltan pasadas que no están en disco (la red no respondía el 24-12). La enmienda 1 permite agregarlas, pero no arreglan lo
  principal: las emisiones son chicas y la estación sigue confundida con el calendario. Se da por cerrada esta versión.
- El cálculo del poder partió con los contornos ya commiteados (`cfc0a9fc`), pero el push, por la red, salió unos minutos
  después de lanzarlo y antes de ver su resultado. No se retocaron.

## 4. Qué queda

Lo que sirve de aquí es el **registro de 9 emisiones con hora, posición y tamaño** (`resultados/contornos_2026-12-24.json`),
que se puede comparar directamente con las cámaras del OVDAS. Repetir la idea con GOES pide plumas de varios kilómetros en
varios días distintos, repartidos en la estación, y un criterio nuevo.
