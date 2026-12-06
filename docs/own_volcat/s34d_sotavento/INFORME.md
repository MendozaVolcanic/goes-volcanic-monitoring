# S34d: el píxel de sotavento, despejado. Informe (02-12-2026)

Criterio `criterio_2026-12-02.md`, commit `6b0d6d4`, empujado antes de abrir el viento GFS de las mañanas con verdad
fina y antes de calcular. Código `scripts/s34d_medir.py` (commit `5dc9bc3`) y `scripts/s34d_viento24.py` (`bb5245c`,
viento de 2024 para FA24: 248 de 248 horas, 1,1 MB en `D:\goes_notas\s34\s34d_gfs24\`). Resultado
`resultados/s34d_resultado.json`, log `D:\goes_notas\s34\s34d_medir.log`. Una sola corrida, 173 s.

## 1. Qué se preguntó

S34c vio la verdad fina en el píxel de la pluma, pero con 42 píxeles por 49 cuadros al día la falsa alarma de 2025 no
bajó de 0,255. S34d bajó las oportunidades con dos razones físicas: sólo el cuarto de la corona a sotavento del viento
GFS en la capa de la pluma (media de 650, 600 y 550 hPa, ±45°, rapidez de 3 m/s o más) y sólo los píxeles que la ACMF
no llama nublados. Un cuadro se evalúa si pasa la compuerta del anillo, el viento alcanza 3 m/s y al menos la mitad de
los píxeles del sector son usables.

## 2. Rótulo: **NO SIRVE**

| q | Días de 2025 encendidos / evaluados | FA25 | Intervalo de Wilson 95 % |
|---|---|---|---|
| 0,1 | 4 / 35 | 0,114 | 0,045 a 0,26 |
| 0,25 | 4 / 35 | 0,114 | |
| 0,5 | 4 / 35 | 0,114 | |
| 1 | 7 / 35 | 0,200 | |
| 2 | 7 / 35 | 0,200 | |
| 3 | 12 / 35 | 0,343 | |
| 5 | 17 / 35 | 0,486 | |

Ningún q deja FA25 ≤ 0,10. Queda cerca (4 días de 35 contra 3,5 permitidos) y el intervalo incluye valores bajo 0,10,
pero el criterio decide con la fracción observada. Bajaron mucho las oportunidades: de 0,255 a 0,114 a q = 0,1, y de
47 a 35 días de 2025 evaluables (la nube y el viento débil se llevan 12). FA24, informativo: 0 de 10 días (intervalo 0
a 0,28; sólo 10 días evaluables en 2024).

**Línea base roja: exacta.** Con sector de 360°, sin exclusión por nube ni compuerta de viento, el mismo código da el
FA25 de S34c (12 de 47) y los A y U de sus cuatro cuadros con verdad. El viento interpolado en un punto de la grilla y
a una hora GFS exacta es el del archivo, y la convención de rumbo da 90° con u = +5 y 0° con v = +5. **Control
positivo: cumple** (poder 0,30 con 1,0 K contra 0,06 con 0,5 K; 0,025 sin inyectar).

## 3. La verdad fina: los cuatro cuadros quedan SIN EVALUAR

Por la regla, con NO SIRVE esto sólo se informa. Pero es lo más importante de la medida.

| Cuadro (UTC) | Sotavento GFS | Rapidez | Píxel con verdad (acimut) | ¿En el sector? | ACMF en él | Usables del sector | Por qué no se evalúa |
|---|---|---|---|---|---|---|---|
| 25-10 14:20 | 155° | 2,2 m/s | (43, 44), 224° | no (69° fuera) | 1 | 1 de 9 | viento débil, pocos usables |
| 25-10 14:30 | 155° | 2,3 m/s | (43, 44), 224° | no | 0 | 1 de 9 | viento débil, pocos usables |
| 08-11 14:40 | 159° | 3,1 m/s | (44, 46), 181° | sí | 0 | 3 de 9 | pocos usables |
| 08-11 14:50 | 159° | 3,2 m/s | (44, 46), 181° | sí | 0 | 3 de 9 | pocos usables |

- **25-10**: el GFS da viento flojo (2,2 a 2,3 m/s) hacia el SSE, y la pluma que vio Landsat va al SO, 69° fuera del
  sector. Con viento tan débil el GFS a 1° no dice dónde va la pluma, que es justo la razón de la compuerta de 3 m/s.
  El día habría sido "fuera del sotavento" aunque se evaluara.
- **08-11**: el GFS acierta lo suficiente: la pluma (181°) cae dentro del sector de 159° ± 45°, el píxel está
  despejado y es usable. Pero de los 9 píxeles del sector sólo 3 son usables (hacen falta 5): los otros 6 la ACMF los
  llama nublados o les falta A. El cuadro no se evalúa y la regla no mira.
- Post hoc, sólo leyendo la tabla (no cambia nada): en el 08-11 el A del píxel con verdad queda bajo su umbral en los
  dos cuadros seguidos (-1,07 contra -0,93 y -1,61 contra -0,93 K). Si el cuadro se hubiera evaluado, la regla habría
  disparado ahí. Qué son los 6 píxeles "nublados" del sector esa mañana no se sabe: puede ser nube meteorológica o la
  propia pluma, que la ACMF puede llamar nube.

En las dos mañanas, el rótulo informativo habría sido **SIN DATO**.

## 4. El resto (informativo)

- **C2**, días de 2026 sin VOLCAT: sólo 2 de 16 evaluables (04-11 con 44 cuadros evaluados y 05-11 con 10), ninguno
  encendido (0 de 2). Doce días no tienen ni un cuadro diurno evaluado; 23-10 y 06-11 tienen 2 y 3. Con 2 días no se puede decir ENCIENDE ni COMO:
  el código escribió "2026 COMO 2025", que con 2 días no significa nada.
- **2026 es mucho menos evaluable que 2025**: 422 cuadros diurnos evaluados en 65 días, contra 1162 en 62 días de 2025.
- **VOLCAT** (descriptivo): 39 cuadros P quedan evaluados (93 en S34c), 6 alcanzados (0,15), contra 10 de 134 N a ±60 min
  (0,07); Fisher p = 0,12. La asociación de S34c (p = 0,0008) se pierde al exigir sotavento y píxel despejado.

## 5. Las dos preguntas del instrumento

1. *Si la medida estuviera rota, ¿fallaría?* Sí: la línea base roja reproduce S34c entero y el viento pasa sus dos
   pruebas; el control positivo ordena 1,0 K sobre 0,5 K.
2. *Si el instrumento estuviera muerto, ¿se vería distinto?* **Aquí está ciego, no muerto**: no llega a mirar los cuatro
   cuadros. Es la tercera vez que una protección contra falsas alarmas deja sin dato justo a la pluma: la máscara de
   borde del anillo (S34a, 25-10), el pareo por BT11 (S34a, 08-11) y ahora la exigencia de la mitad del sector despejado
   (08-11) y el viento débil (25-10).

## 6. Lo que esto no dice

- No dice que el píxel no vea la pluma (S34c sí la vio en el píxel); dice que esta regla no la puede mirar esas mañanas.
- No dice si el GFS acierta el viento en el cráter en general: en estas dos mañanas acertó con viento de 3 m/s y no
  con viento de 2 m/s, que es lo esperable, pero son dos casos.
- Nada de la noche, ni de qué es lo que baja la BTD (ceniza, gas, nieve, depósito), ni de la altura.
- La exclusión por nube nació del post hoc de S34c (sesgo escrito en el criterio §1).

## 7. Qué queda

S34c y S34d muestran el mismo dilema con 2 km de píxel: lo que baja la falsa alarma (pedir cielo despejado alrededor,
pedir viento firme) se lleva las mañanas en que se vio la pluma, porque son mañanas con nube o con viento flojo cerca
del cráter, y quizá con la pluma marcada como nube. Seguir afinando la regla sobre las mismas dos mañanas ya no informa:
cada ajuste nuevo nacería de mirarlas. Lo que puede juzgar es verdad nueva: la planilla del OVDAS (31 horas) y una
pasada fina nueva (Landsat o Sentinel-2) con la regla congelada.
