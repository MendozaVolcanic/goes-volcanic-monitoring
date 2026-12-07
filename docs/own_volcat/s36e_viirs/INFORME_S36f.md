# S36f: sector fijo y cuña angosta con VIIRS. Informe, 07-12-2026

Criterio `criterio_s36f.md` (`1f0a0be`), empujado antes de calcular nada de 2026; poder commiteado antes de medir.
Código `scripts/s36f_medir.py`; cifras `resultados/s36f_poder.json` y `resultados/s36f_resultado.json`. Mismos datos
que S36e (nada se bajó). El 25-10 y el 08-11 quedan fuera de todo lo que decide.

**Rótulos: T1 (sector fijo SSE) NO SE ABRE 2026 (sin poder y línea base fallida). T2 (cuña ±15° a lo largo del viento)
SIN PODER, con Chillán 2026 en la dirección de una pluma: efecto −0,087 K, p 0,13, y los tres controles en cero.**

## Para geólogo

La pista de S36e era frío en la diferencia 11 menos 12 µm al S y SE del cráter en los dos días con verdad fina. Se
probaron dos formas de convertirla en prueba sin abrir esos dos días:

- **T1, un sector fijo** de 135° a 180° y de 5 a 25 km, contra 2025 y contra el mismo sector de Antuco. No sirve:
  una franja de pluma de 3 km de ancho ocupa poco de un sector de 45° y además no va siempre ahí, así que una pluma de
  1 K corre el sector sólo 0,036 K por día contra 0,22 K de variación de un día a otro (poder 0,08). Y en 2025, sin
  pluma, el sector SSE de Chillán ya salía más frío que el de Antuco contra sus propias costumbres (p 0,042): la
  comparación con Antuco estaba sesgada desde antes. Por la regla, 2026 no se abrió para T1.
- **T2, una cuña angosta** de ±15° a lo largo del viento GFS, de 3 a 20 km, con el nulo del viento de otro día. En la
  pluma sintética se metió un error de rumbo al azar de ±30°, lo que el GFS se equivoca. Así el poder fue 0,85 con 1 K y
  0,39 con 0,5 K, con el nulo calibrado (3 %).

| T2 | Días | Efecto contra el nulo (K) | p |
|---|---|---|---|
| **Chillán 2026** | 33 | **−0,087** | **0,128** |
| Chillán 2025 | 51 | −0,008 | 0,45 |
| Antuco 2026 | 29 | −0,006 | 0,46 |
| Longaví 2026 | 28 | −0,003 | 0,58 |

**Lectura.** Chillán 2026 es el único que se aparta del nulo, del lado de una pluma, y unas diez veces más que los
controles; el tamaño equivale a una pluma de unos 0,4 K en la franja (con 0,5 K la sintética daba −0,118 K). No llega a
p ≤ 0,05 y el poder a 0,5 K era 0,39: por la regla escrita, SIN PODER. Es coherente con S35e en GOES (−0,055 K, p 0,03)
y con la pista de los días con verdad fina, pero no la confirma.

**Lo que no dice.** Si es ceniza, gas o agua; si se distingue del depósito o de la nieve local (T2 gira con el viento,
así que estas dos confusiones fijas el nulo las absorbe; lo que no absorbe es meteorología de sotavento, y los tres
controles no la muestran).

## Qué falta para decidir

Más días. Con 33 días el poder a 0,5 K es 0,39; el número de días tendría que subir varias veces para llegar a 0,8.
Las opciones son julio y agosto de 2026 (hay pluma desde julio; costumbre de julio y agosto de 2025) o el verano, ya
como repetición ciega como S36a. Los datos de VIIRS cuestan poco (11 MB por pasada); el viento GFS de esos meses no
está bajado.
