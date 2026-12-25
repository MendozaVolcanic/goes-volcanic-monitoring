# S42c: Popocatépetl con GOES, qué se traslada a Chillán. Informe, 25-12-2026

Jiménez-Escudero et al. 2026, J. Appl. Volcanol. 15:21, doi 10.1186/s13617-026-00176-5. Leído completo en el PDF local
(`C:\Users\nmend\Downloads\s13617-026-00176-5.pdf`). **Es el mismo trabajo de la ficha de S38**
(`s35d_literatura/fichas/fichas_B_casos_volcan.md`): no es una vía nueva. Aquí se agregan los umbrales, el tamaño de las plumas
y una cuenta propia con días de 2025.

## 1. Para geólogo

El artículo detecta ceniza en columnas que pasan de 1 km sobre el cráter y en plumas que se extienden **de decenas a cientos de
kilómetros**. Cubren muchos píxeles de GOES enteros. En Chillán pasa lo contrario: la bocanada mide de 0,3 a 1 km y ocupa menos de
una décima de un píxel. El método no resuelve eso, porque mira la misma diferencia entre 11 y 12 µm que ya usamos.

Gana sensibilidad aflojando el umbral: acepta como "alta probabilidad de ceniza" píxeles con la diferencia hasta +1 K. En Chillán
**el suelo sin ceniza ya cumple eso casi siempre**, sobre todo de noche. Esa parte de la regla no se puede trasladar.

**Conclusión: no aporta un detector para Chillán y no conviene probar sus umbrales tal cual.** Sirve como referencia de qué tamaño
de pluma ve un método de umbrales en un volcán muy activo, y como contacto (coautor Amiel Nieto-Torres, Ckelar, Chile).

## 2. La regla del artículo

ΔT1 = 10,3 menos 12,3 µm; ΔT2 = 8,4 menos 10,3; ΔT3 = 3,9 menos 10,3; R = reflectancia a 1,37 µm (p. 8 a 10).

| Bloque (ángulo cenital del sol) | Ceniza confirmada | Alta probabilidad |
|---|---|---|
| Noche (> 85°) | ΔT1 < 0, ΔT2 > 0, ΔT3 > 2 K | ΔT1 < 1, ΔT2 > −0,5, ΔT3 > 2 K |
| Crepúsculo (70 a 85°) | igual que de noche | lo anterior, R > 0,002 y T de 10,3 µm < 273,15 K |
| Día (< 70°) | lo de noche y R > 0,002 | ΔT1 < 1, ΔT2 > −0,5, ΔT3 > 2 K, R > 0,002 |

- **Filtro local de 5 por 5 píxeles** (p. 10): recupera píxeles con ΔT1 < 0 (o < 1) si ΔT1 − (media × σ) < −1. Está impreso como un
  producto de la media por la desviación, que no tiene unidades de kelvin; el texto lo explica como una desviación respecto de la
  media. Antes de reproducirlo habría que preguntar a los autores cuál usaron.
- **Limpieza posterior** (p. 10 y 11), sólo en alta y baja probabilidad: quita píxeles con ΔT2 o ΔT3 bajos y los que la fase de nube
  de NOAA marca como hielo, mixta o agua sobreenfriada.
- La ceniza a 8,4 µm sale **más tibia** que a 10,3 µm (ΔT2 > 0). Coincide con lo que encontró S39 al quitar la prueba tri-espectral.
  No es motivo para agregar una prueba de 8,4 µm al detector: haría falta pasar el control positivo del repo.

## 3. Lo que detecta y lo que no mide

| | 2019 | 2023 | 2024 |
|---|---|---|---|
| Eventos detectados | 349 de 556 (62,8 %) | 41 de 62 (66,1 %) | 36 de 39 (92,3 %) |
| Perdidos por nube | 160 | 18 | 3 |
| Detectados entre los no tapados por nube (cálculo propio) | 349 de 396 (88 %) | 41 de 44 (93 %) | 36 de 36 (100 %) |

- **Tamaño.** La red de muestreo actúa con columnas de más de 1 km (p. 12). Hay un caso de menos de 3 km de altura que duró casi todo un
  día (17-06-2019) y uno de más de 3,5 km (19-03-2019) (p. 13). Las plumas contrastadas con VIIRS van de decenas a cientos de km (p. 12).
- **Falsa alarma: no se midió** (p. 22). Lo único cercano es el error de comisión contra VIIRS en siete escenas con pluma: de 6,7 a 54,6 %
  de los píxeles marcados (Tabla 4; el texto dice que el mínimo es 10,24 %, pero la tabla trae 6,73 %). No dice cada cuánto avisaría en
  un día tranquilo. Informa además humo de incendios confundido con ceniza.
- **Los umbrales se ajustaron con los mismos años que se evalúan** (p. 11: "2019, as well as from events of 2023 and 2024"), y un
  evento cuenta si hay tres imágenes seguidas y una inspección visual las da por coherentes. Los porcentajes son de ajuste, no de una
  prueba independiente.
- Los eventos por año suman 657 y el texto dice 662; no lo explica.
- Los autores dicen que para otro volcán hay que rehacer los umbrales con una base propia de píxeles con ceniza confirmada (p. 22).

## 4. Cuenta propia: el suelo de Chillán sin ceniza

62 días de 2025 (desde el 21-09), los 11 píxeles a menos de 4 km del cráter (o en su bloque de 3 por 3). Cuadros
despejados según la máscara de NOAA. Salida: `resultados/techo_2025.json`; código: `scripts/s42c_techo_2025.py`.

| ΔT1 en algún píxel del cráter | Día (13 a 20 UTC) | Noche (01 a 09 UTC) |
|---|---|---|
| < 0 K (ceniza confirmada) | 0,4 % de 278 cuadros; 0 de 19 días con 3 seguidos | 21 % de 936 cuadros; 6 de 32 días |
| < 1 K (alta probabilidad) | 51 % de los cuadros; 7 de 19 días | 100 % de los cuadros; 27 de 32 días |
| < −1 K (umbral del dashboard) | 0 | 0 |

- **De noche** ninguno de los dos umbrales separa: la nieve y el aire seco de la cumbre ya dan valores cercanos a 0.
- **De día** el límite de 0 K sí es limpio en 2025, pero la pluma de Chillán no lo alcanza salvo excepción: en 57 cuadros con VOLCAT la
  diferencia no bajó de −0,5 K (medido el 17-11, citado en `STATUS.md` 0-prev59) y los cuatro nacimientos que VOLCAT marcó tienen de
  −0,04 a +1,84 K (`STATUS.md`, bloque de S21).

**Qué no dice esta cuenta.** Es la frecuencia de una sola de las condiciones, no la falsa alarma de la regla completa: faltan
ΔT2, ΔT3 y 1,37 µm, que sólo pueden bajarla. Usa 11,2 en vez de 10,3 µm. Pocos días despejados de día (19). Es descriptiva y sólo
de 2025: no se leyó 2026.

## 5. Qué se traslada

| Idea | ¿Sirve en Chillán? |
|---|---|
| Umbral ampliado a +1 K | No: lo cumple el suelo |
| Umbrales por hora del día | Ya lo hacemos mejor: S25a compara cada píxel consigo mismo a la misma hora |
| Filtro local 5 por 5 | Poco: la bocanada no llena ni un píxel, y la fórmula impresa es dudosa |
| ΔT3 > 2 K de día (3,9 µm reflejado) | Es la vía 7 de S33, sin probar aquí. De día el suelo soleado también la cumple con facilidad (deducción, sin medir). Sólo como prueba con criterio previo |
| 1,37 µm | Marca nubes altas; una bocanada a 3 o 4 km queda bajo buena parte del vapor (deducción, sin medir) |
| Base de píxeles con ceniza confirmada en terreno | Sí, y es lo que falta: las horas de las cámaras del OVDAS harían ese papel |

**Sin resolver:** la falsa alarma de la regla completa y la fórmula del filtro. Ninguna justifica más trabajo mientras no haya
plumas mayores que un píxel con hora confirmada.
