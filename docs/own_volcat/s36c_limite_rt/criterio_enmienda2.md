# S36c, enmienda 2 al criterio (06-12-2026): la distribución de tamaños de la referencia

Escrita y empujada ANTES de simular Chillán, con la decisión de la sesión S36 (06-12-2026) sobre el fallo de R1.

## Qué queda como estaba

- **R1 con σg 1,5 (el de Kylling 2015 y Piontek 2021) queda FALLA** y no se borra: con las SRF de SEVIRI (enmienda 1)
  la ceniza de 2 µm da β(12,11) = 0,491 y β(8,5,11) = 0,634 contra 0,564 y 0,705 de Pavolonis 2010 Tabla 2
  (`resultados/s36c_base_roja_r1.json`). R2 (gases) y R3 (capa con dispersión) pasaron.

## La distribución que usa la referencia (no se eligió porque pasa)

Pavolonis 2010 no dice la distribución de tamaños de su Tabla 2. Sí lo dice el documento de algoritmo del mismo autor
para la ceniza de GOES-R, que usa las mismas relaciones β: **ATBD ABI Volcanic Ash v3.0, julio de 2012, pp. 50 y 51**
(`docs/ATBD_GOES-R_VolAsh_v3.0_July2012.pdf` de la carpeta principal, sólo leído): "the ash distribution is assumed to
be lognormal", ec. 51, y "σ is the width parameter of the lognormal distribution which is taken to be 0.74 (Wen and
Rose, 1994)". Wen y Rose 1994 (p. 5427, PDF local) toman esa cifra de las mediciones de Hobbs et al. 1991 en Redoubt:
"lognormal size distribution and 0.74 standard deviation".

**Ambigüedad de notación, declarada.** La ec. 51 del ATBD escribe la lognormal con ln σ, lo que leído al pie de la
letra haría σg = 0,74, imposible (una desviación geométrica es ≥ 1; su logaritmo sería negativo y el ancho efectivo
|ln 0,74| = 0,30, o sea σg equivalente 1,35). La lectura física de "desviación estándar 0,74" de una lognormal es en
unidades de logaritmo: **ln σg = 0,74, σg = e^0,74 = 2,096**. Esta enmienda usa esa lectura como montaje de la
referencia; R1 informa también σg 1,35 (lectura literal) y σg 2,0, sin que decidan.

El mismo ATBD da densidad de ceniza 2,6 g/cm3 (Neal et al. 1994, p. 51). El criterio fijó 2,3 (Saint 2024) con 2,6
como sensibilidad; eso no se cambia. La masa mínima con 2,6 es 2,6/2,3 = 1,13 veces la de 2,3 (el coeficiente másico
de extinción va como 1/ρ) y se informa.

## Qué cambia

1. **R1, versión 3** (sólo ceniza): mismo cálculo de la enmienda 1 (SEVIRI MSG-2, ±0,05, las dos cifras de la ceniza)
   con σg 2,096. Si pasa, la óptica de la ceniza queda "reproduce el montaje de la referencia". Si falla, se para y se
   entrega el ruido y el diagnóstico. El agua no cambia: ya pasó con σg 1,5 y el ATBD habla sólo de la ceniza.
2. **Chillán se simula con los dos anchos de la ceniza: σg 1,5 y σg 2,096.** Las cuatro respuestas se presentan como
   rango. **Una conclusión vale sólo si se sostiene con los dos**; si cambia de lado del umbral (2 σ, la regla de
   MEJOR/IGUAL/PEOR, SUBE/NO SUBE, COMPATIBLE/INCOMPATIBLE) o de signo entre uno y otro, se rotula **NO DECIDIBLE por la
   distribución de tamaños**.
3. El radio efectivo principal sigue en 3 µm, con 1, 2 y 5 µm de sensibilidad, ahora para los dos anchos.
