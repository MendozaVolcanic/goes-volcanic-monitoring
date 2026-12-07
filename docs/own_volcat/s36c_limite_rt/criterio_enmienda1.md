# S36c, enmienda 1 al criterio (06-12-2026): R1 con los canales que Pavolonis 2010 declara

Escrita después de que R1 fallara y ANTES de repetirlo. No toca nada de Chillán, que todavía no se simuló.

## Qué pasó

R1 tal como estaba en `criterio.md` §5 (Mie con Pollack 1973 y Downing y Williams 1975, lognormal σg 1,5, promedio en
las SRF del ABI C15, C14 y C11) **falló**: β(12,11) de la ceniza de 2 µm dio 0,504 (objetivo 0,564), β(8,5,11) 0,538
(objetivo 0,705) y β(8,5,11) del agua de 10 µm 0,929 (objetivo 0,981); sólo β(12,11) del agua pasó (1,197 contra 1,21).
Cifras en `resultados/s36c_R1_v1_falla.json`, script `scripts/s36c_r1_v1_abi.py`.

## Por qué (lo dice el paper, no se ajustó nada)

El criterio suponía que Pavolonis usó un canal de 8,5 µm parecido al del ABI. Al releer el texto (sección 3 del PDF
local, "we ... simulate the 8.5-, 11-, and 12-µm channels on the Spinning Enhanced Visible and Infrared Imager
(SEVIRI)"), sus simulaciones de la Tabla 2 son de **SEVIRI**: IR8.7 (centro 8,71 µm), IR10.8 y IR12.0. En ese tramo el
índice de la andesita de Pollack sube rápido (k = 0,27 a 8,5 µm, 0,48 a 8,75 µm, 0,85 a 9 µm), así que correr el
canal de 8,47 µm del ABI a 8,71 µm cambia mucho la absorción y es la causa esperable del fallo grande en β(8,5,11).
El error fue del criterio (supuso el canal), no de la cifra publicada.

## Qué cambia

- **R1 se repite con las SRF de SEVIRI de MSG-2** (Meteosat-9, el SEVIRI en servicio en esos años): canales 07, 09 y
  10 de la NWP SAF (`nwp-saf.eumetsat.int/downloads/rtcoef_info/visir_srf/rtcoef_msg_2_seviri_srf/`), copia en
  `D:\goes_notas\s36\s36c\rt_insumos\seviri\` con huellas en `SHA256SUMS`.
- **Todo lo demás de R1 queda igual**: mismas cuatro cifras, misma tolerancia ±0,05, σg 1,5 decide y σg 2,0 se informa
  sin decidir, misma mutación (agua en lugar de andesita tiene que fallar). Si esta versión también falla, se para y se
  informa; no hay segunda enmienda de R1.
- No se sabe la distribución de tamaños de Pavolonis (el texto no la da); si R1 pasa sólo con σg 2,0 cuenta como FALLA.
- Las simulaciones de Chillán siguen con las SRF del ABI (es el instrumento que se mide); R1 prueba la óptica de las
  partículas y el índice de refracción, que son los mismos en los dos instrumentos.

## Detalle de implementación (no cambia la lectura)

La óptica se tabula en 10 números de onda por banda (el índice de Pollack viene cada 0,25 µm, unos 20 cm-1 a 11 µm) y
con 160 radios por distribución; la función de fase de Mie es lenta en `miepython` sin compilar.
