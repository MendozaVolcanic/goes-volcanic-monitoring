# S38d: el rumbo más frío contra el viento en el invierno de 2026, con controles elegidos por geografía. Criterio, 09-12-2026

Decisión de Nicolás del 09-12 ("si podemos medir antes, mejor"): medir en el invierno de 2026, que ya ocurrió y nadie ha
mirado, en vez de esperar al resto del verano. Escrito, commiteado y empujado **antes de bajar un solo archivo VIIRS o
GFS de julio a septiembre** de 2025 o 2026.

## 0. Por qué

S38c dio NO SEPARA: en la primavera, el lado más frío de la corona sigue al viento en Chillán 2026 (p 0,001) y no en
Chillán 2025 sin pluma (p 0,93), pero también lo sigue Antuco sin pluma (p 0,004). Antuco tiene 51 km² de agua dentro de
la corona, al NE (la Laguna del Laja; `resultados/s38_agua.json`), y Chillán y Longaví no tienen nada. Nicolás (09-12):
Longaví no tiene actividad hace siglos. Cambiar de control en la primavera, después de ver cuál disparó, no vale; sí vale
fijar ahora una regla geográfica y medirla en días que nadie ha mirado.

**Lo que se arriesga.** La regla del control se escribió sabiendo que Antuco disparó en primavera; lo que la hace honesta
es que se aplica a días nuevos, donde Longaví puede disparar igual. Si Longaví dispara en invierno, se acaba la
explicación del lago.

## 1. Regla de controles (geográfica, fija desde hoy)

Un volcán sirve de control si (a) no tiene pluma en la ventana (Longaví: sin actividad hace siglos, Nicolás; Chillán 2025:
días limpios antes de julio de 2026, Nicolás 24-11) y (b) tiene menos de 1 % de la corona de 3 a 20 km con agua según
`s38_agua.py`. **Controles que deciden: Chillán invierno 2025 y Longaví invierno 2026.** Antuco queda fuera por (b) y se
informa sin decidir.

## 2. La cifra

La de `criterio_rumbo_primavera_2026-12-08.md` §1 sin cambios (perfil del día de las 24 cuñas de ±15°, θ_frío del día,
viento GFS del día como media vectorial a la hora de las pasadas usables con V ≥ 3 m/s, Q = mediana de la diferencia,
nulo de 10.000 permutaciones del viento entre días de la misma ventana y volcán, semilla 0, una cola). Pasada usable y A′
como en S36e y S38, con la **costumbre del invierno de 2025** (sin el propio día si la pasada es de 2025): la nieve y las
nubes de invierno no se trasladan desde la primavera.

## 3. Ventanas y datos

| Ventana | Fechas | Qué es |
|---|---|---|
| **I26** (prueba) | 01-07-2026 al 20-09-2026 (82 días) | pluma con ceniza desde julio (Nicolás, 24-11); el 21-09 en adelante ya lo miraron S36e y S38c |
| **I25** (costumbre, poder y control) | 01-07-2025 al 20-09-2025 (82 días) | Chillán sin pluma |

- VIIRS L1B de LAADS, día, las tres plataformas (SNPP tiene L1B hasta el 02-11-2026), con `s38_bajar.py` y el mismo
  lector, a `D:\goes_notas\s38\viirs_verano\crop\` (unos 100 MB las dos ventanas).
- GFS 1,0° f000 a las 12, 15, 18 y 21 UTC con `s27a_viento.bajar` (el de S35e y S36a), a `D:\goes_notas\s38\gfs_invierno\`.
- Una pasada u hora que falte no se evalúa.

## 4. Orden

1. Este criterio, empujado.
2. Bajar I25 e I26 y el GFS. **De I26 sólo se cuentan archivos** hasta tener el poder commiteado.
3. Cubo de I25, **poder** con la pluma sintética de S38c §3 (franja de 3 km, 3 a 20 km, error de rumbo N(0°, 30°), δ = 0,5
   y 1,0 K) en Chillán I25, con 500 remuestreos de n días para **n = 20, 25, 30, 35, 40, 45, 50**, y nulo calibrado (200
   remuestreos sin pluma, fracción de p ≤ 0,05 ≤ 0,09). Commit y push.
4. Cubo de I26 y **medida única**: primero n_26 (días evaluables de Chillán I26); el poder que decide es el del mayor n de
   la tabla que no pase de n_26 (si n_26 < 20: NO DECIDIBLE, pocos días); después Q y p de los grupos.
5. **Instrumento vivo**: poder a 1,0 K ≥ 0,8 con ese n; si no, el rótulo es SIN PODER aunque p26 salga chico, y se dice.

## 5. Rótulos (escritos antes)

- **SIGUE AL VIENTO**: p26 ≤ 0,05 y p de Chillán I25 y de Longaví I26 los dos > 0,10.
- **NO SEPARA**: p26 ≤ 0,05 y alguno de esos dos con p ≤ 0,05.
- **NO SIGUE**: p26 > 0,20 y poder a 0,5 K ≥ 0,8.
- **SIN PODER**: p26 > 0,05 y poder a 0,5 K < 0,5, o instrumento no vivo.
- **NO DECIDIBLE**: cualquier otro caso.

**Informativo**: Antuco I25 e I26 (si el lago explica S38c, Antuco dispara en los dos inviernos); Longaví I25; la
combinación de Fisher con S38c (p 0,001), y la fracción de días a menos de 30°.

## 6. Expectativa escrita antes

Invierno: más nubes y nieve, menos días evaluables que en primavera (S36e tuvo 33 días con viento en 65). Pluma de julio y
agosto posiblemente más chica que la de primavera (1 a 2 km desde septiembre, Nicolás). Lo más probable: NO DECIDIBLE o
SIN PODER por pocos días; un SIGUE AL VIENTO sería la primera señal de la pluma en VIIRS fuera de las ventanas que la
sugirieron, con controles limpios.

## 7. Reglas

VIIRS sólo en `docs/`; nada de SSEC; no se toca el dashboard, `src/`, `D:\vrp-trabajo` ni la carpeta principal; piso de
D: 6,5 GB. Cualquier cambio después del poder: enmienda escrita antes de armar el cubo de I26.
