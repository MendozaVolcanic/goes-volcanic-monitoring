# S32c: el espejo de VOLCAT congelado, probado en Nevados de Chillán. Informe, 30-11-2026

**Veredicto (por la regla del criterio): NO REPRODUCE.** La regla que dio PARCIAL en Popocatépetl (c = −2,00,
k = 2), llevada a Chillán sin tocar nada, no se aparta del azar por días (p_D 0,20) y queda bajo el azar en el
balance: acierta 19 % de los cuadros en que VOLCAT dibujó la pluma y se enciende en 30 % de los que no dibujó. Es lo
que se esperaba antes de medir.

Criterio `f47c5b3` y enmienda 1 `a4b079f`, los dos empujados antes de calcular un solo valor del espejo. Rama
`claude/s32c-chillan-congelado` (parte de `claude/s32b-otros-volcanes`, PR 154 sin fusionar). Archivos fuera del
repositorio en `D:\goes_notas\s32\s32c\`.

## 1. Para geólogo

**La pregunta.** En S32b se aprendió en Sabancaya una regla simple para el momento en que VOLCAT "abre" una pluma
tenue (un objeto débil en la diferencia de 11 y 12 µm pegado al cráter) y luego la arrastra cuadro a cuadro. En
Popocatépetl esa regla coincidió con VOLCAT algo más que el azar, casi sólo por un día. Aquí se llevó tal cual a
Chillán para ver si coincide con lo que VOLCAT publica sobre la pluma de Chillán.

**Qué publicó VOLCAT (30-10 a 28-11).** De 3.982 cuadros con imagen, VOLCAT dibujó un objeto pegado al cráter en
145 (3,6 %), con 30 aperturas. Los dibujó en 10 días: 07, 08, 10, 11, 13, 14, 16, 25, 26 y 27-11, con 3 a 37
cuadros por día; el 14-11 fue el de más (37) y el 08-11 el segundo (24). Nunca de noche: entre las 21:00 y las
05:00, hora de Chile (UTC−3), no hay ni un cuadro. Se concentran en la tarde (14:00 a 19:00, 93 de los 145) y en la
mañana temprano (05:00 a 10:00, 24).

**Qué hizo el espejo.** Dijo "pluma" en 750 de 4.320 cuadros (17 %), cinco veces más que VOLCAT, y sobre todo de
noche: 495 de los 750 caen entre las 18:00 y las 06:00, hora de Chile, y la mayoría de ellos en horas en que
VOLCAT nunca dibuja. En los diez días de VOLCAT:

| Día | Cuadros P de VOLCAT | Acierto del espejo | Espejo encendido sin VOLCAT |
|---|---|---|---|
| 07-11 | 6 | 0 % | 12 % |
| 08-11 | 24 | 67 % | 84 % |
| 10-11 | 14 | 0 % | 0 % |
| 11-11 | 4 | 0 % | 5 % |
| 13-11 | 9 | 0 % | 1 % |
| 14-11 | 37 | 11 % | 44 % |
| 16-11 | 21 | 19 % | 14 % |
| 25-11 | 14 | 29 % | 18 % |
| 26-11 | 3 | 67 % | 55 % |
| 27-11 | 13 | 0 % | 66 % |

Donde acierta algo (08 y 26-11), el espejo está encendido casi todo el día: acierta porque no se apaga, no porque
siga a VOLCAT. Donde VOLCAT tuvo la pluma más clara de la tarde (10 y 13-11), el espejo no vio nada (un solo cuadro en los dos días, y fuera de la pluma). El nulo por
días lo confirma: emparejar el espejo de un día con lo que VOLCAT dibujó otro día a la misma hora da, en promedio,
el mismo balance que con el día correcto.

**Qué significa.** Es la misma conclusión de S22 a S31j, ahora con una regla traída de otro volcán: la diferencia
de 11 y 12 µm con píxeles de 2 km no ve la pluma que VOLCAT dibuja en Chillán. Lo que el espejo enciende de noche es
la cordillera alta y fría, que S31d ya mostró que tiene ruido propio en esa diferencia, más nubes. La pista sigue
siendo la de S32b: lo que decide si VOLCAT publica parece estar en su lista de volcanes y en pruebas que no son
públicas. Recomiendo cerrar la línea "nacimiento de la pluma por infrarrojo de 2 km" también para Chillán.

## 2. Datos

- **VOLCAT**: PNG Ash_Height del sector `Chile_Central_2_km`, 29-10 23:40 a 28-11 23:50: 3.988 cuadros con archivo.
  3.820 vienen de copias que S22 y S23 bajaron de SSEC (4 de 4 comparados hoy contra SSEC, idénticos byte a byte) y
  168 se bajaron hoy; uno (25-11 13:40) da 404 en SSEC. SSEC ya no tiene el 30-10 antes de las 23:50: sin las copias
  de S22/S23 ese día estaría perdido. Manifiesto con origen y sha256 en
  `D:\goes_notas\s32\s32c\volcat\Chile_Central_2_km\manifiesto.json`. Georreferencia del sector igual a la del
  16-11. Lectura por cuadro: `resultados/s32c_volcat_por_cuadro.csv` (145 P, 3.843 N, 0 "otro").
- **GOES-19 L1b**: C14 y C15 del disco completo desde S3 `noaa-goes19`, ventana de 64 x 64 píxeles alrededor de
  Chillán (lat −36,868, lon −71,378, ficha GVP 357070), 4.326 cuadros del 29-10 23:00 al 28-11 23:50, ninguno sin
  dato, en `D:\goes_notas\s32\s32c\l1b\`. El píxel ahí mide 2,09 km de este a oeste y 2,85 km de norte a sur.
- Cobertura en la ventana de días: 3.982 cuadros con PNG y L1b (145 P, 3.837 N).
- Días 19 a 21-11: VOLCAT tiene 41 a 57 cuadros menos por día (huecos de SSEC, que S22/S23 tampoco tienen).

## 3. La regla y la enmienda

La de S32b sin cambios (`s32b_medir.linea_base` y `s32b_medir.espejo`, importadas): BTD 11,2 menos 12,3 µm; línea
base propia de cada píxel por hora UTC con los 30 días; candidato z ≤ −2,00; nace un objeto de 2 píxeles o más con
algún píxel a 10 km o menos del volcán; continúa por el seguimiento H28 (0,05 km/s × Δt, corte a 30 min); el espejo
dice P si algo publicado toca el disco de 10 km. Métricas y nulo del §5 de S32b (Sens ≥ 0,50, FA ≤ 0,20, nulo por
días con 9.999 réplicas y semilla 32002, p_D ≤ 0,01; día evaluable con 3 P y 3 N). El criterio agregó, antes de
medir, el piso exacto del nulo 1/(D_n + 1); con 10 días es 7,5e-7 y no pesa.

**Enmienda 1** (antes de medir): la prueba sintética de continuación de S32b arma un objeto chico con los píxeles a
menos de 1,2 km de un punto; con los píxeles de Chillán, más grandes, esa caja no tenía ninguno y la prueba fallaba
por construcción. Se cambió por los 2 píxeles más cercanos al punto. La regla no cambió.

## 4. Resultados (`resultados/s32c_resultado.json`, `s32c_por_cuadro.csv`; registro `D:\goes_notas\s32\s32c\medir.log`)

Comprobaciones: sintética OK con la geometría de Chillán (sin pluma no nace; nace y toca el disco; continúa sin
poder nacer; se corta tras 40 min); la línea base recibe sólo el cubo L1b; cobertura informada antes del espejo.

| Días evaluables | Sens | FA | T | p_D | Piso exacto | Rótulo |
|---|---|---|---|---|---|---|
| 10 | 0,192 | 0,298 | −0,106 | 0,20 | 7,5e-7 | **NO REPRODUCE** |

Informativo:
- Todos los cuadros juntos: Sens 0,21 (30 de 145), FA 0,17.
- Aperturas de VOLCAT con espejo P a ±1 cuadro: 11 de 30 (37 %). Al azar, una ventana de tres cuadros cualquiera de
  esos diez días tiene al espejo encendido en 35 %: no es acuerdo.
- El espejo se enciende 28 % de los cuadros en los días con VOLCAT y 12 % en los otros 20. Esa diferencia es de
  días, no de horas, y el nulo por días la descuenta; puede ser tiempo atmosférico común (nubes que pasan sobre la
  cordillera) más que pluma.
- Espejo P por hora UTC (0 a 23): 34, 39, 44, 44, 42, 41, 42, 46, 40, 35, 30, 24, 31, 21, 20, 19, 10, 4, 19, 16, 26,
  45, 46, 32. VOLCAT P por hora UTC: 0 de 00 a 07, luego 4, 6, 6, 4, 4, 1, 3, 5, 4, 16, 22, 24, 16, 15, 10, 5.

## 5. Lo que podría estar equivocado

1. **VOLCAT no es verdad de terreno**, y en Chillán menos: según Nicolás hay pluma todos los días de octubre y
   noviembre. Que el espejo se encienda de noche cuando VOLCAT no dibuja no prueba que sea falso; sí prueba que no
   hace lo que hace VOLCAT, que es lo que se preguntó.
2. **La línea base absorbe la pluma diaria.** Si la pluma está casi todos los días a la misma hora, la mediana por
   hora la incorpora y el espejo la pierde. Afecta más a las tardes, que es cuando dibuja VOLCAT.
3. **Sector de 2 km.** VOLCAT ve Chillán en una grilla de 2 km, no de 250 m como en Popocatépetl y Sabancaya: la
   regla se aprendió con otra resolución de referencia.
4. **Sin máscara de nubes**, y la ventana tiene cumbres nevadas y cordillera alta.

## 6. Qué sigue (propuesto, no hecho)

- Cerrar la línea "nacimiento por IR de 2 km" también en Chillán: ni las reglas propias (S22 a S31j) ni la traída de
  otro volcán (S32c) reproducen lo que VOLCAT publica.
- Correo a Pavolonis (v6, redactado): sumar que VOLCAT nunca dibuja Chillán entre las 21:00 y las 05:00 hora local en
  este mes, y que la pluma diaria que reporta el observatorio no aparece en VOLCAT en 20 de 30 días.

## 7. Cómo reproducirlo

```
cd C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\docs\own_volcat\s32c_chillan_congelado\scripts
python -I -B s32c_cosechar_volcat.py
python -I -B s32c_bajar_l1b.py 16
python -I -B s32c_volcat_contar.py
python -I -B s32c_medir.py medir
```

Necesita la rama de S32b (los scripts importan `s32b_comun` y `s32b_medir` de
`docs\own_volcat\s32b_otros_volcanes\scripts\`). La cosecha de VOLCAT sólo sirve dentro de los 30 días de SSEC o con
las copias de S22/S23 en D:. La L1b tarda 20 min (16 procesos); el conteo y la medida, unos minutos cada uno.
