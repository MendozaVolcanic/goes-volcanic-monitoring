# V2: lista de caminos por los que cada afirmación podría estar mal

Escrita ANTES de abrir cualquier archivo citado (sólo había corrido `date -u`, `git rev-parse HEAD` y un `ls` de la carpeta s33_auditoria). No se edita después: las correcciones van en V2.md.

## B1. "Los detectores con fondo sólo usan C14 y C15; C10, C11, C13 y C16 nunca se midieron contra un fondo de año tranquilo"

1. Un script de una carpeta s2*/s3* carga otra banda con otro nombre (por longitud de onda "8.4", "bt84", "b11", "CMI_C11", "band=11", "ch11", "tri", "so2") y el barrido por "C01 a C16" no la ve.
2. El cubo de fondo 2025 o 2024 sí guardó más bandas (C07, C11, C13) aunque el detector final sólo use dos; entonces "nunca entraron" sería cierto para el detector pero no para el dato disponible.
3. Una prueba fuera del rango S20c a S32c (H3, H11, H12, H15, beta73, SECO propio) sí midió C10/C11/C13/C16 contra un fondo de otro año o contra un cielo modelado, y la afirmación la ignora por el recorte de fechas.
4. El detector usa un producto derivado que ya trae otras bandas adentro (ACM, ACHA, máscara de nube, FDCF, VOLCAT) y eso cuenta o no como "entrar al detector".
5. Las pruebas de luz reflejada (S31f: C02, C05) sí se midieron contra 2025: la frase habla sólo de IR 7,3/8,4/10,3/13,3, pero "sólo C14 y C15" sería falso para el conjunto.
6. El detector de calor (C07, 3,9 µm; S26b) se midió contra fondo.
7. h24_medir.py:127-128 carga más bandas de las que usa, o usa C13 como BT11.
8. Los INFORME de s23 y s25b dicen "C14 y C15" pero el script baja C13 o C11 también (texto contra código).
9. Una prueba posterior (S32b, S32c, S31j) agregó bandas.
10. La afirmación confunde "fondo de año tranquilo" con "línea base del mismo año": pruebas con SO2 (C11) contra mediana 2026.
11. El barrido de la orquestadora (canales_por_carpeta_salida.txt) se hizo sobre .md y no sobre .py, o al revés.

## B2. "Controles sin pluma definidos por ausencia de VOLCAT/REAV/VCB o con días sep-nov 2026; la lista 'no conviene repetir' sigue vigente pese a las invalidaciones"

1. El "casi todo" es exagerado: desde S23 el fondo es 2025 o 2024, no 2026; hay que contar cuántas pruebas usan control 2026 y cuántas no.
2. El pozo de S20c no es 21-09 a 21-10, o es un pozo de búsqueda de días despejados y no un control "sin pluma".
3. La observación del OVDAS (N. Mendoza: pluma todos los días desde julio) es posterior (24-11) a las pruebas, y los documentos ya lo reconocen y enmiendan (S23 nació por eso); entonces el hecho es cierto pero ya está corregido.
4. La lista "no conviene repetir" (:825-829) ya trae una nota de vigencia o una enmienda en otra parte del archivo, o las líneas citadas no son esa lista.
5. Las líneas :714 y :742-745 invalidan pruebas que NO son las que sostienen la lista.
6. s28a criterio :8 define controles por otra cosa (vecinas = otros volcanes), no por ausencia de VOLCAT.
7. La memoria project_placebo_con_pluma_0511 dice otra cosa que la que se le atribuye (por ejemplo "desde ~jul ceniza, 1 a 2 km desde ~sep").
8. Los controles definidos por "ausencia de VOLCAT" pueden ser correctos si la pregunta era "reproducir a VOLCAT" y no "ver la pluma".
9. Números de línea corridos por ediciones posteriores.

## B3. "Desde S23 ningún detector se midió contra verdad que no sea VOLCAT (ni los 4 cuadros Landsat/Sentinel-2, ni cámaras)"

1. Alguna carpeta posterior a S23 (s31g_landsat_26nov, s30b, s31c, s25a, s26a, s29b) sí midió contra la huella fina: grep por "huella", "landsat", "sentinel", "S2", "L8", "verdad fina", "14:20", "1420".
2. S31g usó Landsat pero quedó pendiente (escena no publicada): cuenta como "no se midió".
3. Las cámaras: alguna prueba usó REAV o registro de cámaras tras S23 (S27a dice "deciden las cámaras"; H24 es anterior).
4. Los 4 cuadros con huella no son esos (fechas u horas distintas); verificar en s20b INFORME :76-78.
5. S22a (:77-80) midió contra la huella antes de S23; ¿S23 heredó y repitió?
6. La consecuencia ("lo cerrado es 'no reproducimos VOLCAT', no 'el IR no ve la pluma'") puede no seguirse: S20b/S21 midieron la firma a 100 m y el contraste IR esperado; hay argumento físico independiente (subpíxel, S19i, H22/H23).
7. La verdad "REAV del OVDAS" de H24 es de pulsos, no de pluma continua.
8. Los resultados/ contienen columnas de verdad fina aunque el INFORME no las cite.
9. S31j o S32 usaron Sentinel-2 del 25-11 ("bocanada al registro de verdad fina").

## B4. "2025 tranquilo descansa sólo en la palabra de Nicolás; 2024 sí con REAV"

1. Hay un REAV/RAV de 2025 citado en algún documento (reference_rnvv_reportes_viejos habla de Wayback y oct-nov 2024): buscar "2025" junto a REAV, RAV, alerta, verde, amarilla.
2. Hay un dato VRP/MIROVA/FDCF de 2025 usado como respaldo (S26b calor; frp_timeline).
3. El criterio s23 :39 dice otra cosa (por ejemplo cita la alerta técnica).
4. El supuesto se comprobó a posteriori con la tasa de falsa alarma fuera de muestra (S25b: umbral de 2025 aguanta en 2024), que es respaldo indirecto.
5. El uso para "rotular falsas alarmas" (s24 :25) puede haber sido corregido después (S28b 102).
6. "Fija base, umbral y FA de S23 a S27a": puede que S25b ya cambiara a 2024 antes de S27a.
7. El REAV de 2024 respalda sólo oct-nov 2024 (15-11-2024), no todo el año.

## B5. "STATUS.md convierte NO DECIDIBLE / SIN PODER en negativos CONFIRMADO"

1. STATUS.md :175-176 no dice "CONFIRMADO" de un negativo sino de otra cosa (por ejemplo confirma que no hay poder).
2. La palabra "CONFIRMADO" viene de una prueba distinta de la que el INFORME rotula SIN PODER.
3. Los INFORME tienen dos veredictos (uno por pregunta) y STATUS cita el que sí cerró.
4. STATUS fue enmendado después; líneas corridas.
5. En S27a el INFORME dice "depósito NO, nieve no decidible, pluma sin poder" y STATUS puede decirlo igual.
6. Que "apaguen vías" depende de si alguna lista de vías cita esa línea.

## B6. "La única SEÑAL con verdad OVDAS (E8 de H24) se rebajó con una variante exploratoria que la regla de H24 declara inválida"

1. E8 no es la única SEÑAL, o no fue SEÑAL según el criterio pre-registrado.
2. La rebaja vino de una enmienda pre-registrada, no exploratoria.
3. La regla de H24 no declara inválidas las variantes exploratorias, sino que las rotula "post hoc, no cambian el veredicto".
4. La rebaja está en STATUS o en memoria, no en el INFORME de H24 (o al revés).
5. El veredicto global de H24 (NO CONCLUYENTE) se obtuvo por el criterio original, con o sin E8.
6. E8 es de otra carpeta (H24b, S19).
7. Hay más de una señal con verdad OVDAS (cámaras en S27a, REAV en otras).
