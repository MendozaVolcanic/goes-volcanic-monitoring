# S38b: VIIRS pasada por pasada contra las cámaras del OVDAS. Regla fija, 08-12-2026

Decisión de Nicolás del 08-12 (S38): "nosotros sabemos dónde están las plumas, OVDAS sabe, yo veo las cámaras; si un día
encuentras, me las muestras y comparo". Escrito, commiteado y empujado **antes de armar el cubo de B y antes de mirar
cualquier pasada de B**.

## 0. Por qué cambia el diseño, y qué se pierde

La repetición ciega de la cuña (`criterio_2026-12-08.md`) necesitaba días sin pluma para su nulo y en verano no tiene
poder (`INFORME_A.md`). Con las cámaras como verdad la pregunta es más directa: **en cada pasada de VIIRS, ¿aparece frío
en la diferencia M15 menos M16 donde la cámara muestra la pluma, y no aparece cuando no hay pluma?** Eso no necesita días
sin pluma ni el viento de otro día.

**Lo que se pierde:** al abrir B, la repetición ciega de la cuña de verano deja de ser ciega y **queda cancelada** (su
fase A ya decía SIN PODER). Las noches de B no se bajaron ni se abren: una enmienda nocturna seguiría siendo posible
sobre noches nuevas.

## 1. La regla por pasada (fija desde hoy)

Todo §1 de `criterio_2026-12-08.md` sin cambios para la grilla, la pasada usable (VZA ≤ 50°, cobertura, compuerta de
nubes del anillo), la costumbre (de la ventana A, el verano 2025-26 sin pluma) y A′ con paralaje a 4,5 km. Encima:

- **Corona**: celdas de 3 a 20 km del cráter con A′.
- **Cuñas**: 24 rumbos cada 15° (0°, 15°, ..., 345°), cada una de ±15°. Para cada rumbo, **c(θ) = media de A′ en la
  cuña menos media de A′ en toda la corona**; una cuña con menos de 40 celdas no cuenta.
- **S** = el menor c(θ) de la pasada; **rumbo marcado** = el θ de ese mínimo (hacia dónde iría la pluma).
- **Umbral U** = percentil 5 de S en las pasadas usables de **Chillán A** (verano sin pluma). Así, sin pluma, la regla
  marca 1 de cada 20 pasadas; con el umbral escrito en un JSON commiteado antes de armar el cubo de B.
- **Pasada de B**: MARCA (S ≤ U, con su rumbo), NO MARCA (S > U) o NO EVALUABLE (nubes, geometría o cobertura; se dice
  por qué).
- **Día**: MARCA si alguna pasada usable del día marca.

## 2. Controles (informan la falsa alarma, no deciden)

- Antuco y Longaví con el mismo U y la misma regla, en A y en B: la fracción de pasadas que marcan sin pluma.
- Chillán A: fracción de días que marcan sin pluma (con unas 3 pasadas por día será más de 5 %).
- Rumbo del viento GFS de cada pasada, para comparar con el marcado. Si VIIRS marca siempre al SE pase lo que pase con
  el viento y con la cámara, es el depósito o la nieve, no la pluma.

## 3. La verdad: Nicolás con las cámaras del OVDAS

Para cada pasada de B se entrega la hora (UTC y Chile), el mapa de A′, lo que marcó la regla y el viento GFS.
**Recomendado**: anotar primero lo que muestra la cámara a esa hora (pluma sí o no, rumbo aproximado, altura si se ve,
nubes) mirando sólo la lista de horas, y recién después abrir los mapas. Así la comparación no se contagia del mapa.

Lo que se cuenta al final, con la verdad de Nicolás: aciertos (marca y hay pluma, rumbo a menos de 45° del de la cámara),
falsas alarmas (marca sin pluma), pérdidas (pluma sin marca) y rumbos errados. Con 13 días es exploratorio: dice si vale
la pena seguir, no prueba nada.

## 4. Reglas

Lo mismo que `criterio_2026-12-08.md` §10. Código `scripts/s38_camaras.py`. Las figuras de B y la tabla van al repo como
resultado de investigación (VIIRS sólo en `docs/`, nunca en el dashboard). Cambiar U, las cuñas o la corona después de
ver B exige escribirlo como regla nueva y medirla en días posteriores, no en estos.
