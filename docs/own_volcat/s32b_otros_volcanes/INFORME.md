# S32b: espejo de VOLCAT en otros volcanes. Informe, 29-11-2026

**Veredicto (por la regla, con las enmiendas 1 y 2):** Sabancaya **NO REPRODUCE**; Popocatépetl **PARCIAL**. Los
demás volcanes no entran: VOLCAT casi no publicó en ellos. Ninguna regla de nacimiento aprendida en un volcán
reproduce lo que VOLCAT publica en el otro.

**Lo más útil de la sesión no es el espejo**, es lo que muestra VOLCAT: publica mucho sobre Sabancaya, que en
el periodo tuvo sólo ceniza tenue en 2 de 15 días según el IGP, y casi nada sobre Reventador, Fuego y Santiaguito,
que emitieron ceniza todos los días según el VAAC de Washington. En Sabancaya también publica en días en que el
observatorio vio sólo gas y vapor.

Criterio `4ea29fc`, enmienda 1 `c2ebd40`, enmienda 2 `bd2f3f3`, todos empujados antes de calcular un solo valor
del espejo. Rama `claude/s32b-otros-volcanes`. Archivos fuera del repositorio en `D:\goes_notas\s32\s32b\`.

## 1. Para geólogo

**La pregunta.** VOLCAT publica la pluma tenue de Nevados de Chillán por su vía pluma o bocanada: calor en el
cráter, un objeto débil pegado al cráter y un seguimiento que lo arrastra cuadro a cuadro. En Chillán no se pudo
aprender cómo nace esa pluma (sólo 4 nacimientos). La idea era aprenderlo en volcanes con explosiones chicas y
frecuentes, donde VOLCAT abriría plumas a menudo, y probarlo en otros que no se usaron para aprender.

**Qué volcanes emitieron ceniza (Paso 0, `PASO0_FUENTES.md`).** Según fuentes oficiales, entre el 30-10 y el
28-11: Reventador, Sangay, Fuego y Santiaguito todos o casi todos los días (explosiones de hasta 1 a 1,5 km sobre
el cráter, el VAAC de Washington las vio en satélite de 17 a 29 días); Puracé casi a diario, pero tapado por nubes;
Popocatépetl algunos días (hasta 400 m); Sabancaya, tenue: el IGP reporta ceniza sólo el 01, 05, 18, 26, 27 y
28-11, de 200 a 800 m, y el resto sólo gas y vapor, sin explosiones en todo el periodo. Ubinas, Cotopaxi, Ruiz y
Láscar no emitieron.

**Qué hizo VOLCAT (30-10 a 13-11, 15 días).** Cuadros con objeto anclado al volcán (P) y nacimientos:

| Volcán | Cuadros | P | Nacimientos | Ceniza según la fuente oficial |
|---|---|---|---|---|
| Popocatépetl | 2.023 | 300 (15 %) | 93 | algunos días, hasta 400 m |
| Sabancaya | 2.056 | 223 (11 %) | 20 | 2 de 15 días, tenue |
| Sangay | 2.155 | 40 | 12 | todos los días |
| Reventador | 2.155 | 20 | 6 | todos los días, 63 a 89 explosiones diarias |
| Fuego | 2.155 | 1 | 1 | todos los días, 1 a 9 explosiones por hora |
| Santa María (Santiaguito) | 2.152 | 1 | 1 | casi todos los días |

La lectura de los PNG no es la que falla: ve los objetos de Reventador en la cosecha anterior del proyecto (03 y
07-11) y un PNG de Reventador mirado a ojo está limpio. VOLCAT publica poco donde hay explosiones de verdad y
mucho donde la actividad es tenue.

**Sabancaya contra el IGP (`resultados/s32b_igp_vs_volcat.csv`).** En los dos días de ceniza del periodo VOLCAT
publica 46 cuadros (01-11) y 4 (05-11); en los 13 días de sólo gas publica de 0 a 50 por día, con 50 el 06-11 (gas
a 200 m) y 34 el 10-11 (gas a 100 m). Media: 19 % de los cuadros en días de ceniza y 11 % en días de gas, con sólo
dos días de ceniza. Lo que VOLCAT pinta en Sabancaya no sigue a la ceniza que ve el observatorio. Puede ser gas,
vapor o nubes de convección sobre una cumbre de 6 km; el PNG no lo dice.

**Qué reprodujo el espejo.** La regla aprendida en Popocatépetl, puesta sobre Sabancaya, no publica casi nada:
1,5 % de los cuadros de VOLCAT, ninguno de sus 20 nacimientos, y no se aparta del azar por días (p_D 0,12). La
regla aprendida en Sabancaya, puesta sobre Popocatépetl, publica 21 % de los cuadros de VOLCAT con 12 % de falsa
alarma y sí se aparta del azar (p_D 0,0009), pero la sensibilidad queda lejos del 50 % exigido. Mirado por día, el
acuerdo lo carga el 06-11 (87 % de los cuadros de VOLCAT con 10 % de falsa alarma); el 10 y 11-11 el espejo está
encendido casi todo el día (falsa alarma de 74 y 57 %), el mismo defecto que cerró las reglas de S32a.

**Qué significa.** Con la diferencia de 11 y 12 µm a 2 km y una regla de nacimiento simple no se aprende lo que
hace VOLCAT de un volcán a otro. Lo que decide si VOLCAT publica parece depender del volcán más que de la señal:
pinta Sabancaya en días de gas y casi no pinta Reventador ni Fuego con explosiones diarias que el VAAC ve en
satélite. Eso calza con lo que S31j encontró en los registros de VOLCAT: una lista de volcanes activos y pruebas
de contraste que no son públicas. Es una pregunta para Pavolonis, no para otro umbral nuestro.

## 2. Datos y fuentes

- Paso 0 y tabla de fuentes con enlaces: `PASO0_FUENTES.md`.
- VOLCAT: 26.537 PNG Ash_Height y sus anotaciones de 7 sectores, 29-10 23:40 a 13-11 23:50 (3,24 GB, sin errores),
  en `D:\goes_notas\s32\s32b\volcat\` con manifiesto sha256. La cosecha paró en el piso de disco de D: (otra sesión
  llenó el disco); los días 14 a 28-11 siguen en SSEC hasta mediados de diciembre. Puracé sólo 2 días (sus PNG
  pesan el doble). Lectura por cuadro: `resultados/s32b_volcat_por_cuadro.csv`.
- GOES-19 L1b: C14 y C15 del disco completo, ventanas de 64 x 64 píxeles en los 7 volcanes, 4.326 cuadros del
  29-10 23:00 al 28-11 23:50, ninguno sin dato (`D:\goes_notas\s32\s32b\l1b\`). Geometría con lon_0 = −75,0 leído
  del NetCDF (no la posición nominal −75,2), validada contra la grilla de Chillán del proyecto (1,3e-5 grados).
- VAAC Washington: 644 avisos (`resultados/s32b_vaac_washington.csv`, por día en `s32b_vaac_por_dia.csv`).
- IGP: 32 reportes diarios en `D:\goes_notas\s32\s32b\igp_reportes_diarios\`.

## 3. La regla y las enmiendas

Criterio (`criterio_2026-11-29.md`): BTD 11,2 menos 12,3 µm; línea base propia de cada píxel por hora UTC con los
30 días de L1b (no usa VOLCAT); candidato z ≤ c; nace un objeto de k píxeles o más con algún píxel a 10 km o menos
del volcán; continúa por el seguimiento de VOLCAT (H28: 0,05 km/s × Δt, corte a 30 min); el espejo dice P si algo
publicado toca el disco de 10 km. Grilla de 33 configuraciones (c de −1,00 a −3,50, k de 1 a 3). Se elige la que
maximiza Sens − FA con falsa alarma de aprendizaje ≤ 0,10. Prueba: Sens ≥ 0,50, FA ≤ 0,20 y nulo por días
(emparejar el espejo de un día con las etiquetas de otro día del mismo volcán a la misma hora, 9.999 réplicas)
con p_D ≤ 0,01.

- **Enmienda 1** (antes de medir): VOLCAT no dibujó nada en Reventador, Fuego ni Santa María en los primeros días,
  así que el bloque de aprendizaje original (esos volcanes) quedaba sin nacimientos por diseño. Pasa a dejar un
  volcán afuera: cada volcán elegible (5 días con 3 P y 3 N) se prueba con la regla aprendida en los demás.
- **Enmienda 2** (antes de medir): por el corte de la cosecha, las etiquetas VOLCAT van del 30-10 al 13-11.

Elegibles: Sabancaya y Popocatépetl (13 días evaluables cada uno). Sangay (3) y Reventador (4) no llegan a 5.
Con dos elegibles, cada uno aprende con el otro: es el mínimo que permite la enmienda 1.

## 4. Resultados (`resultados/s32b_resultado.json`, `s32b_por_cuadro.csv`; registro `D:\goes_notas\s32\s32b\medir.log`)

Comprobaciones: sintética OK (nace, continúa sin poder nacer, se corta tras 40 min sin cuadro; sin pluma no nace);
cobertura: todo cuadro con PNG tiene L1b.

| Volcán probado | Aprende con | Configuración | Sens | FA | p_D | Nacimientos VOLCAT con espejo a ±1 cuadro | Rótulo |
|---|---|---|---|---|---|---|---|
| Sabancaya | Popocatépetl | c −2,50, k 2 | 0,015 | 0,006 | 0,117 | 0 de 20 | NO REPRODUCE |
| Popocatépetl | Sabancaya | c −2,00, k 2 | 0,213 | 0,123 | 0,0009 | 13 de 93 | PARCIAL |

En el aprendizaje, ninguna configuración llega cerca: en Popocatépetl la mejor con FA ≤ 0,10 acierta 18 % de los
P (c −2,5, k 2); en Sabancaya, 15 % (c −2,0, k 2). Las configuraciones laxas aciertan más, pero están encendidas
más de la mitad del tiempo (c −1,0: 83 % de los P con 68 % de falsa alarma en Popocatépetl).

Por día en Popocatépetl (Sens, FA): 06-11 0,87 y 0,10; 04-11 0,33 y 0,04; 09-11 0,15 y 0,02; 10-11 0,81 y 0,74;
11-11 0,60 y 0,57; los otros 8 días, 0 de Sens. En Sabancaya sólo el 01-11 tiene Sens distinta de cero (0,20).

## 5. Lo que podría estar equivocado

1. **Dos volcanes es poco.** El PARCIAL de Popocatépetl descansa casi en un día (06-11); el criterio no pedía
   más, pero un solo día con pluma clara puede bastar para pasar el nulo.
2. **La línea base de 30 días incluye las plumas**, sobre todo en Popocatépetl, donde VOLCAT publica 15 % de los
   cuadros: lo que se repite a la misma hora entra a la mediana y el espejo lo pierde.
3. **Sin máscara de nubes.** Un día nublado pesa igual para el espejo y para VOLCAT, y en Sabancaya parte de lo
   que pinta VOLCAT puede ser nube de convección.
4. **VOLCAT no es verdad de terreno**, y el reporte del IGP es de cámara y de día: "sólo gas" no descarta ceniza
   tenue de noche. La comparación del §1 es descriptiva, con dos días de ceniza.
5. **Santa María y Popocatépetl** se compararon contra VOLCAT de escaneo CONUS, 1 a 3 min después del disco
   completo.

## 6. Qué sigue (propuesto, no hecho)

- **Correo a Pavolonis (v6, ya redactado):** agregar este hallazgo con números. VOLCAT publicó Sabancaya en 11 %
  de los cuadros, también en días de sólo gas según el IGP, y casi nunca Reventador, Fuego ni Santiaguito, con
  ceniza diaria vista por el VAAC. Preguntar qué volcanes están en su lista activa, si eso abre la vía pluma y si la
  vía pluma acepta plumas de gas o vapor.
- **Chillán:** el §7 del criterio lo permite porque Popocatépetl dio PARCIAL (configuración congelada c −2,0, k 2).
  No se corrió: necesita la ventana de Chillán con la misma línea base de 30 días. Dado que el PARCIAL descansa en
  un día y que S22 a S31j ya mostraron que la BTD de 2 km no abre la pluma de Chillán, mi recomendación es no
  gastar más ahí y cerrar la línea de "nacimiento por IR de 2 km".
- **Reserva por días:** si se libera disco antes de mediados de diciembre, la cosecha (`s32b_cosechar_volcat.py`,
  reanudable) completa del 14 al 28-11 y se puede correr la misma configuración congelada por volcán, sin
  reaprender, como prueba aparte.

## 7. Cómo reproducirlo

```
cd C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s32b_otros_volcanes\scripts
python -I -B s32b_cosechar_volcat.py --piso-gb 7
python -I -B s32b_vaac_washington.py
python -I -B s32b_vaac_resumen.py
python -I -B s32b_bajar_l1b.py 16
python -I -B s32b_volcat_contar.py
python -I -B s32b_igp_vs_volcat.py
python -I -B s32b_medir.py medir
```

La cosecha de VOLCAT sólo funciona dentro de los 30 días que guarda SSEC; la L1b sigue en S3. El conteo tarda
unos 2 s por PNG (10 procesos) y la medida unos 20 min.
