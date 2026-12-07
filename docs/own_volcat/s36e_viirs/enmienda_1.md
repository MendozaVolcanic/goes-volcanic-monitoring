# S36e, enmienda 1 (07-12-2026): la prueba (e) del acimut del sensor se evalúa donde está definida

Escrita y empujada **después** de correr la línea base roja (`resultados/s36e_lineabase.json`) y **antes** de armar el
cubo, del paso 0, del poder y de cualquier D. Ninguna cifra de la pluma se ha calculado.

## Qué pasó

La línea base dio (a) PASA (54 noches con el cráter caliente, mediana 0,71 km, corrimiento medio 0,19 km) y (b) PASA
(17-10 y 25-10: correlación 0,76 y 0,93, corrimiento 0,30 km al O en las dos; 02-11: correlación 0,25, sin decidir,
probablemente nubes distintas a 4 h de diferencia). **(e) FALLA tal como se escribió**: 37° y 133° de diferencia el
17-10 y el 02-11, 3° el 25-10.

## Por qué la regla (e) estaba mal escrita, no la geolocalización

El criterio §9 (e) evaluaba el acimut del sensor "en cada pasada de (b)", y (b) elige la pasada de menor ángulo de
vista: las tres resultaron a 0,0°, 0,5° y 1,1° del nadir. Con el satélite casi encima del cráter, el acimut del sensor
no está definido (es la dirección de un vector de largo casi cero) y la paralaje que su signo debía controlar vale
(4,5 − cota)·tan(0,5°) ≈ 0,02 km. Las dos fallas son las dos pasadas más cercanas al nadir; la de 1,1° ya calza a 3°.
La prueba tenía que mirar las pasadas donde la paralaje importa.

## La prueba (e), reescrita

- **Pasadas**: todas las de día de 2025 y 2026 con el cráter de Chillán a 20° a 50° de ángulo cenital del sensor (las
  que llevan paralaje de 0,5 a 3 km), de la grilla ya bajada.
- **Dirección al nadir sin usar el acimut**: el ángulo cenital del sensor baja hacia la traza del satélite. En la grilla
  de cada pasada se toma el gradiente del ángulo cenital en el cráter (diferencias centradas a ±3 celdas, 2,25 km) y la
  dirección en que baja.
- **Pasa** si la mediana de |acimut del sensor − dirección en que baja el ángulo cenital| es ≤ 10° y el 90 % de las
  pasadas queda a ≤ 20°.
- Si (e) reescrita falla, no se sigue (como decía el criterio). Nada más del criterio cambia.

Código: `scripts/s36e_lineabase.py --e2`, resultado agregado a `resultados/s36e_lineabase.json` como `e2`, y
`pasa_todo` pasa a ser (a) y (b) y (e2).
