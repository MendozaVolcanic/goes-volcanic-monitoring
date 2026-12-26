# Mínimo de área y contacto con el volcán para dar una altura propia: criterio (25-12-2026)

Escrito antes de medir. Hoy basta un píxel con BTD 11 menos 12 µm < -1 K en cualquier parte del encuadre para que la
altura propia entregue kilómetros. Se busca una regla que calle en un volcán quieto sin perder erupciones reales.

## Regla que se prueba

Se agrupan los píxeles de la máscara que están dentro del encuadre (vecinos por lado o esquina). Se conservan los grupos
que tocan un disco de radio R alrededor de la cumbre y se suma su área en km² en el terreno, píxel por píxel según su
latitud y longitud. Hay altura sólo si el área llega a A.

- R: sin contacto, 10, 15, 20 y 30 km.
- A: cualquiera (un píxel), 12, 20, 40 y 80 km².

## Datos

- **Falsa alarma:** 96 scans de GOES-19, días 5 y 20 de cada mes de diciembre de 2025 a noviembre de 2026, a las 05, 11,
  16 y 20 UTC (el más cercano), sobre 43 volcanes del catálogo. Nevados de Chillán queda fuera (tuvo pluma). Corcovado y
  Tatara-San Pedro se miden en la coordenada del Smithsonian. Toda altura se cuenta como falsa alarma, aunque el volcán
  pueda haber emitido algo: es un techo.
- **Erupciones:** los recuadros de 24 de las 25 erupciones de S39 (`../s39_control_positivo/eventos.csv`), con todos sus
  cuadros de las 3 h siguientes. P08 (Chillán, 27-11-2026) queda fuera porque es posterior al 24-11-2026.
- Encuadres de 0,35° (el de la grilla) y 1,0°.

## Cómo se elige

1. La regla no puede perder ninguna de las cuatro erupciones que S39 dio por vistas con la BTD sola (G03, G04, G06 y
   P02): cada una conserva al menos un cuadro con altura a 1,0°.
2. Entre las que cumplen, se elige la de menor falsa alarma a 1,0°. Si dos quedan a menos de 0,2 puntos porcentuales, la
   de menor área, y después la de mayor radio.
3. Se informa además cuántas erupciones y cuántos cuadros con máscara pierde cada regla respecto de la de hoy.

Un intervalo por cuadros sueltos sobra de optimismo: los scans de una misma fecha se parecen. La falsa alarma se informa
también como número de fechas distintas con alguna altura.
