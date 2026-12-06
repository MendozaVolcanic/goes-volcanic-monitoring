# S36c (vía V6): límite propio por simulación. Criterio, 06-12-2026

Escrito y empujado ANTES de simular ninguna pluma. Vía V6 del mapa S35c (`s35c_mapa_vias/INFORME.md:155`), con las
varas de S35d (`s35d_literatura/INFORME.md` §5: Kylling 2015, Piontek 2021, Saint 2024).

## 0. Pregunta (una línea)

¿Qué pluma (ceniza, SO2 o agua; carga de 0,05 a 1 g/m2; fracción de píxel f de 0,1 a 1; 1 a 2 km sobre el cráter) puede
ver un píxel GOES-19 de 2 km en Chillán, con qué par de bandas, en primavera (nieve) y en verano (roca)?

## 1. Por qué así (el fenómeno)

Una capa de partículas sobre el terreno cambia lo que ve el satélite de dos maneras: tapa parte de la radiación que
sube desde la superficie y emite la suya, a la temperatura del aire donde está. La diferencia entre dos bandas sale
de que la ceniza andesítica absorbe más a 10 a 11 µm que a 12 µm (absorción inversa, Prata 1989), el agua al revés y
el SO2 sólo cerca de 8,6 µm. Con una pluma tenue y baja, la señal es el producto de tres cosas chicas: cuánto absorbe
(carga), cuánto del píxel cubre (f) y cuánto contraste térmico hay entre el suelo y la pluma. La nieve de primavera
está fría y quita contraste; la roca de verano, a pleno sol, lo da. Por eso se simula cada pieza y no se adivina.

Los programas previos midieron, no simularon. S35e encontró una señal promediada de ~0,5 K en C14 menos C15 a
sotavento (`s35e_rotacion_viento/INFORME.md` §1). Esta prueba dice si la física deja esperar esa cifra y qué falta
para verla por cuadro.

## 2. Modelo (piezas y de dónde sale cada constante)

| Pieza | Qué se usa | Fuente |
|---|---|---|
| Gases (H2O, CO2, O3, N2O, CH4) | modelo línea por línea propio de H3 (`h3_h7/scripts_h3/lbl.py`, `rt.py`), validado en C2 (PR 71): HITRAN vía HAPI, MT_CKD 4.3 | `mauna_loa_c2b/INFORME_C2_C2b.md` |
| Extensión a C13 | SRF ABI FM4 CH13 de CIMSS (misma serie que las otras cuatro); líneas HITRAN de 981 a 1045 cm-1 bajadas aquí; rejilla nueva de 958 a 1020 cm-1 con la misma rejilla de T por capa de la tabla de H3 | `cimss.ssec.wisc.edu/goes/calibration/SRF/abiFM4/ABI_FM4_10Mar2016_CH13.SRF`, SHA-256 `74dbaada...` |
| SO2 | líneas HITRAN de SO2 (molécula 9) de 729 a 1271 cm-1, calculadas a la presión y temperatura de la capa de la pluma; 1 DU = 2,6867e16 molec/cm2 | HITRAN vía HAPI |
| Ceniza | esferas, Mie (`miepython`), índice de andesita de Pollack et al. 1973 (archivo ARIA interpolado) | ARIA Oxford, SHA-256 en `D:\goes_notas\s36\s36c\rt_insumos\ri\SHA256SUMS` |
| Distribución de tamaños | lognormal, desviación geométrica 1,5 | Kylling et al. 2015 p. 1939; Piontek et al. 2021 p. 11 |
| Radio efectivo de ceniza | principal 3 µm; sensibilidad 1, 2 y 5 µm | 3 µm: entre el previo de Kylling 2015 (3,5 µm, p. 1939) y la media de Spurr de Wen y Rose 1994 (2,8 µm, p. 5425). Es supuesto: no hay medición en Chillán |
| Densidad de la ceniza | 2,3 g/cm3; sensibilidad 2,6 | Saint et al. 2024 (2.300 kg/m3, citando a Beckett); 2,6 es supuesto declarado |
| Agua | gotas líquidas, Downing y Williams 1975 (300 K), radio efectivo 10 µm; hielo (Warren y Brandt 2008, 266 K, esferas, 20 µm) como sensibilidad | ARIA; radios de Pavolonis 2010 Tabla 2 |
| Atmósfera | perfiles GFS 0,25° del nodo más cercano al cráter (-36,75, -71,50), 18 UTC (15 h de Chile, centro de la franja de S35e). Primavera: oct-nov 2026 (caché H13). Verano: ene-feb 2026, bajados con `fetch_gfs.py` de H3 | `D:\goes_cache\h13\gfs`; NOAA `noaa-gfs-bdp-pds` |
| Superficie | se corta la columna a la cota del píxel. Dos casos: cumbre (3,2 km) y la corona a sotavento de S35e (mediana de la cota DEM de sus píxeles de 4 a 12 km). Temperatura de piel ajustada para que la BT de C14 despejada simulada iguale la mediana observada de C14 despejado (máscara ACMF) en esos píxeles de 17 a 19 UTC: primavera con 2025 (caché S22d), verano con ene-feb 2026 (bajado aquí). Percentiles 10 y 90 como sensibilidad | `D:\goes_notas\s22\s22d_2025` |
| Emisividad de superficie | **supuesto declarado, sin fuente local**: nieve 0,99 en C11, C13, C14 y C15; roca 0,90 / 0,95 / 0,96 / 0,96. Sensibilidad ±0,02. La señal es una diferencia pluma menos despejado y debería depender poco de esto; se medirá | ninguna |
| Capa de pluma | isoterma a la T del GFS en su centro, 0,5 km de espesor, centro a 1 y a 2 km sobre el cráter (4,2 y 5,2 km s.n.m.); espesor 1 km como sensibilidad | enunciado de la tarea |
| Solución con dispersión | duplicación y suma (doubling-adding), 16 ángulos de Gauss por hemisferio, función de fase de Mie promediada en azimut; emisión de capa isoterma por Kirchhoff (1 menos R menos T); superficie lambertiana | Hansen y Travis 1974 (método); no se usa δ-M |
| Geometría | cenit satelital de GOES-19 (75,2° O) en Chillán con `rt.cenit_satelital` | atributo del L1b, ya en `rt.py` |
| Mezcla en el píxel | radiancia del píxel = f · L(con pluma) + (1 − f) · L(despejado); BT con los coeficientes de Planck de cada banda | mismo esquema que `h23_forma_rt.py` |

Casos: ceniza, SO2 y agua; carga en la pluma 0,05, 0,1, 0,2, 0,5 y 1 g/m2 (SO2: 1,7 a 35 DU); f 0,1, 0,2, 0,3, 0,5 y
1; dos alturas; dos estaciones; dos sitios (cumbre y corona). Salidas: ΔBTD = BTD(con pluma) − BTD(despejado) para
C14−C15, C13−C15, C11−C14 y el índice tri-espectral TRI = (C11 − C14) + (C15 − C14) (la combinación de
`CLAUDE.md` del proyecto, signo de la absorción inversa).

## 3. Ruido (contra qué se compara la señal)

- **C14 − C15, primavera**: la anomalía por píxel de S35e en Chillán 2025 sin pluma (`D:\goes_notas\s35\s35e\chillan_2025.npz`,
  `A` con su compuerta `G`): desviación por cuadro (σ1), de la media diaria por píxel (σd) y de la media de N días
  por píxel (N = 1, 5, 10, 20, 28, 60) por remuestreo de días, no por σ/√N, porque los días no son independientes.
- **C13 − C15, C11 − C14 y TRI**: no hay cubos. Se baja C11 y C13 de una muestra de días de primavera 2025 (mismos
  cuadros que S22d, 13 a 21 UTC) y C11, C13, C14, C15 y ACMF de una muestra de verano (ene-feb 2026). En cada muestra se
  arma la misma anomalía simple para todos los pares (píxel contra su propia mediana por hora del día en la muestra,
  menos la mediana regional de los controles a más de 45 km del cuadro, sólo cuadros despejados por ACMF) y se usa la
  RAZÓN σ(par)/σ(C14−C15) de esa muestra para escalar el σ de S35e. Si la muestra da para C14−C15 un σ que difiere
  en más de 30 % del de S35e en los mismos días, se informa y se usa el σ directo de la muestra (no la razón).
- Línea de detección: **un cuadro ve la pluma si |ΔBTD| ≥ 2 σ1** (falsa alarma ~2 % de una cola si fuera normal; se
  informa también 3 σ). **N días la ven si |ΔBTD| ≥ 2 σN.** Masa mínima = la menor carga de la rejilla que cumple,
  interpolada en log entre puntos de la rejilla.

## 4. Cómo se leen las cuatro preguntas (escrito antes)

1. **Masa mínima detectable**: tabla por especie, estación, sitio, altura y f, por cuadro y con N días. Sin lectura
   binaria.
2. **¿C13 − C15 da más señal que C14 − C15?** Se compara la razón señal/ruido (|ΔBTD|/σ1) en la ceniza, sitio corona,
   primavera, sobre la rejilla carga × f × altura. **MEJOR** si la mediana de la razón (C13−C15)/(C14−C15) es ≥ 1,2;
   **IGUAL** entre 0,8 y 1,2; **PEOR** bajo 0,8. Se informa también la razón de la señal sola.
3. **¿El verano sube la señal?** Misma rejilla, ceniza, corona: **SUBE** si la mediana de |ΔBTD| verano/primavera es
   ≥ 1,2 y además la de señal/ruido es ≥ 1,2; **SUBE LA SEÑAL PERO NO LA S/R** si sólo la primera; **NO SUBE** si la
   primera es < 1,2.
4. **¿0,5 K a sotavento es compatible con una pluma diaria de 1 a 2 km?** COMPATIBLE si algún caso de ceniza con carga
   ≤ 1 g/m2 y f ≤ 0,5 da ΔBTD(C14−C15) ≤ −0,5 K en la corona de primavera; se informa el contorno carga × f que da
   −0,5 K. INCOMPATIBLE si ningún caso con carga ≤ 1 g/m2 llega a −0,5 K ni con f = 1. Lo mismo para SO2 y agua
   (que una u otra lleguen dice que la cifra de S35e no identifica la especie).

Contraste con la literatura, sin decidir nada: Kylling 2015 (pierde los píxeles con menos de 0,5 g/m2 o bajo 4 km,
p. 1944) y Piontek 2021 (τ(10,8 µm) = 0,04 equivale a 0,2 g/m2, 200 m2/kg, p. 10): se compara nuestro coeficiente
másico de extinción a 10,8 µm y nuestra masa mínima con los de ellos.

## 5. Línea base roja (tiene que pasar ANTES de simular Chillán; si falla, se para y se informa)

- **R1, óptica contra cifra publicada.** Pavolonis 2010 (J. Appl. Meteor. Climatol., Tabla 2, PDF local
  `docs/own_volcat/Pavolonis_2010_CloudCompositionTheory.pdf`, página 2001 de la revista) publica, desde propiedades de
  dispersión simple (su ec. 4, β = [(1 − ωg)σext]λ1 / [(1 − ωg)σext]λ2):
  andesita de radio efectivo 2 µm, β(12, 11) = 0,564 y β(8,5, 11) = 0,705; agua líquida de 10 µm, β(12, 11) = 1,21 y
  β(8,5, 11) = 0,981. Nuestro Mie con Pollack 1973 y Downing y Williams 1975, lognormal σg 1,5, promediado en las SRF de
  C15, C14 y C11, tiene que dar las cuatro cifras a ±0,05. No sabemos sus canales exactos (8,5 µm, no 8,4) ni su
  ancho de distribución: la tolerancia cubre eso, y se informa además σg 2,0 sin que decida.
  **Mutación** (para que la prueba no pase por construcción): con el índice del agua en lugar de la andesita, la
  andesita tiene que FALLAR.
- **R2, gases.** Con la tabla de H3 y la extensión nueva, la BT despejada de C14 y C15 de un perfil GFS de Chillán
  tiene que ser igual a la de `rt.py` sin cambios a 0,01 K (la extensión no rompe lo validado en C2).
- **R3, solución con dispersión.** (a) Con ω = 0 la capa tiene que dar la emisión de Beer (1 − e^(−τ/μ)) a 0,001 K;
  (b) con ω = 1, R + T = 1 a 1e-6; (c) β observado desde las radiancias simuladas de una capa de ceniza de τ 0,5 a 2
  sobre superficie negra tiene que quedar a 10 % del β teórico (la afirmación de Pavolonis 2010 ec. 5, que cita a Parol
  et al. 1991).

Informativo (no decide): BT de C13 despejada simulada contra la observada en la muestra.

## 6. Qué no se hace

Nada de VIIRS; nada de SSEC al repo; no se toca el dashboard, `src/`, `D:\vrp-trabajo`, la carpeta principal ni
`D:\goes_notas\s36\s36a`. Caché en `D:\goes_notas\s36\s36c`. Piso de D: 6,5 GB.

## 7. Entregables

`INFORME.md` (lectura para geólogo primero), `resultados/*.json`, `scripts/`. Rama propia y PR sin fusionar.
