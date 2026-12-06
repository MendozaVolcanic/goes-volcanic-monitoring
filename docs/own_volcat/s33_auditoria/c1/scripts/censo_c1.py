"""Escribe el censo del frente C1 (S33) con el modulo csv. Solo escribe en docs/own_volcat/s33_auditoria/c1/."""
import csv, os

OUT = r"C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s33-auditoria-1d44bf\docs\own_volcat\s33_auditoria\c1\censo.csv"
COLS = ["id_prueba", "carpeta", "fecha", "pregunta", "meta", "unidad_estadistica", "canales_abi", "resolucion_km",
        "cadencia", "variables_aux", "linea_base", "controles", "verdad", "n_dias_o_eventos", "veredicto",
        "clase_causa_Q4", "supuestos", "cierres_declarados", "evidencia"]
PQ = "POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md"
R = []


def f(*a):
    R.append(dict(zip(COLS, a)))


# ---- POR_QUE (informe madre), pruebas del 17 al 23-11 (resumen; la carpeta propia de cada una es de otro frente salvo las de C1)
f("A_paralaje", "raiz (POR_QUE §3)", "17-11", "huella VOLCAT corrida por paralaje?", "pluma", "pixel (AUC) y mediana",
  "C11 C14 C15", "2", "10 min", "ninguna", "sin linea base", "misma huella en dias negativos (sin VOLCAT)",
  "huella PNG VOLCAT como lugar de pluma", "56 cuadros, 520 px", "falsada", "nubes (nulo nublado) y controles por ausencia de VOLCAT",
  "huella PNG bien georreferenciada; dias sin VOLCAT = sin pluma", "H4 falsada", f"{PQ}:189-199")
f("B_8p5", "raiz (POR_QUE §3)", "17-11", "senal en 8,5 um?", "pluma", "pixel AUC", "C11 C14 C15", "2", "10 min", "ninguna",
  "sin linea base", "misma huella en dias negativos", "huella PNG VOLCAT", "56 cuadros", "falsada (AUC 0,26)",
  "nubes (nulo nublado)", "dias sin VOLCAT = sin pluma", "H5 falsada; 'banda de 8,5 sola' en no repetir",
  f"{PQ}:201-205; {PQ}:761")
f("hora_detecciones", "raiz (POR_QUE §3)", "17-11", "a que hora publica VOLCAT en Chillan?", "reproducir VOLCAT",
  "cuadro", "ninguno", "2 (PNG)", "10 min", "ninguna", "no aplica", "no aplica", "catalogo PNG VOLCAT",
  "2.304 slots 01 a 16-11", "58 cuadros anclados, todos de dia", "no aplica", "el PNG lista todo lo que VOLCAT publica",
  "ninguno (luego paso 4 lo corrige)", f"{PQ}:207-210")
f("paso3_objetos_lejos (H2)", "raiz (POR_QUE §3.1)", "18-11", "VOLCAT publica objetos chicos solo cerca de volcanes?",
  "reproducir VOLCAT", "densidad de objetos por zona", "ninguno", "2 (PNG)", "10 min", "lista GVP", "no aplica",
  "zona C (>50 km de un volcan)", "PNG VOLCAT", "2.181 cuadros, 16 dias", "no concluyente (R 3,2)",
  "pocos dias: un dia (16-11) pesa 73 %", "objeto PNG = objeto VOLCAT", "H2 sigue abierta", f"{PQ}:219-244")
f("paso2_canales_solares (H1b)", "raiz (POR_QUE §3.1)", "18-11", "rho(3,9/0,65), r065, textura separan la huella?",
  "pluma", "pixel AUC pareado", "C02 C07 C14", "2 (C02 promediado a 2)", "10 min", "irradiancia 3,9 de cuerpo negro",
  "sin linea base", "mismo minuto en dia sin pluma VOLCAT, pareado por BT11 (sin tope)", "huella PNG VOLCAT",
  "46 pares, 10 dias", "falsada (AUC 0,50)", "controles contaminados (45 de 46 en dias con actividad; S20c: invalida)",
  "dias sin VOLCAT = sin pluma; pareo BT11 iguala estado; C02 a 2 km basta", "H1 falsada; 'luz solar' descartada",
  f"{PQ}:246-267; {PQ}:731-741; QUE_NOS_FALTA_S19.md:333; QUE_NOS_FALTA_S19.md:379-381")
f("paso4_VOLCAT_nocturno (H1a)", "raiz (POR_QUE §3.1)", "18-11", "VOLCAT dibuja Chillan de noche?", "reproducir VOLCAT",
  "cuadro", "ninguno", "2 (PNG)", "10 min", "cenit solar", "no aplica", "no aplica", "PNG VOLCAT", "1.177 cuadros, 9 dias",
  "H1 falsada (29-10 de noche)", "no aplica", "regla de manto enmendada antes de ver", "H1 cae como explicacion completa",
  f"{PQ}:269-299")
f("pruebaA_28oct (H4)", "raiz (POR_QUE §3.1)", "18-11", "paralaje en el episodio del 28-10?", "pluma", "fraccion por corrimiento",
  "C14 C15", "2", "10 min", "altura VOLCAT 3,5 km", "referencia del cache", "sin control", "huella PNG VOLCAT", "4 cuadros, 1 episodio",
  "falsada por ceniza; corrimiento no explicado por paralaje", "pocos eventos (1 episodio)", "huella PNG en el lugar",
  "H4 no se reabre", f"{PQ}:301-314")
f("H3 cielo modelado y beta con C10", "h3_h7 (resumen en POR_QUE §3.2)", "19-11", "epsilon y beta contra cielo modelado separan?",
  "pluma", "pixel AUC pareado", "C10 C11 C14 C15", "2", "10 min", "GFS 0,25, HITRAN, MT_CKD, SRF, emisividad fija",
  "sin linea base", "mismo minuto dia sin pluma VOLCAT, pareado BT11 +-3 K", "huella PNG VOLCAT", "37 pares, 3 casos",
  "no concluyente", "controles contaminados (34 de 37) y error de terreno del modelo (7 K)",
  "dias sin VOLCAT = sin pluma; emisividad de superficie fija; GFS 0,25 en cumbre", "cerrada en la practica; beta73 no repetir",
  f"{PQ}:316-378; {PQ}:759")
f("H7 seguimiento", "h3_h7 (resumen en POR_QUE §3.2)", "19-11", "el primer cuadro de cada tramo tiene senal propia?",
  "reproducir VOLCAT", "episodio", "C14 C15 + FDCF", "2", "10 min", "FDCF", "10 min antes", "scans sin objeto",
  "PNG VOLCAT", "3 episodios", "falsada", "pocos eventos (3); instrumentos que ya no veian la pluma",
  "BTD<-1, FDCF y -2 K/10 min son las senales que VOLCAT usaria", "H7 falsada", f"{PQ}:380-405; {PQ}:763")
f("beta73 fuera de muestra", "beta73 (resumen en POR_QUE §3.3)", "19-11", "beta(7,3/11) separa fuera de muestra?", "pluma",
  "pixel AUC pareado", "C10 C14 (+C11 C15)", "2", "10 min", "GFS", "sin linea base", "dia sin pluma VOLCAT +-60 min, pareado BT11",
  "huella PNG VOLCAT", "49 pares, 10 dias (7 de noche en 3)", "noche no concluyente, dia falsada",
  "pocos dias de noche; controles contaminados (42 de 49; S20c invalida)", "anillo sin ceniza = sin pluma",
  "beta73 descartada; 'no repetir'", f"{PQ}:412-437; {PQ}:826")
f("VAAC Londres (Falconieri)", "vaac_londres (resumen en POR_QUE §3.3)", "19-11", "prueba tolerante de Londres ve la pluma?",
  "pluma", "cuadro (vara 17-11)", "C11 C13 C14 C15", "2", "10 min", "T_ref fija", "sin linea base",
  "scans sin pluma VOLCAT; pareado BT11", "huella PNG VOLCAT", "35 cuadros prueba, 120 negativos", "no cumple",
  "controles contaminados (38 de 45; S20c invalida); umbral de fuente secundaria", "dias sin VOLCAT = sin pluma",
  "'no repetir' la version Falconieri", f"{PQ}:439-467; {PQ}:826-827")
f("H9 calor 3,9 y rayos GLM", "calor_rayos (resumen en POR_QUE §3.4)", "19-11", "calor o rayos marcan cuando dibuja VOLCAT?",
  "reproducir VOLCAT", "cuadro AUC", "C07 C14 + GLM", "2", "10 min", "GLM Lightning-v1", "anillo de fondo",
  "Antuco y Longavi; controles pareados", "cuadros PNG VOLCAT", "16 cuadros de noche en 3 dias", "falsada como gatillo",
  "pocos dias (noche)", "VOLCAT usa el calor como gatillo del momento", "calor y rayos 'no repetir' como gatillo",
  f"{PQ}:469-495; {PQ}:828")
f("H10 direccion", "direccion_pluma (resumen en POR_QUE §3.4)", "19-11", "la huella esta donde estuvo la pluma?",
  "pluma", "jornada y AUC por sector", "C14 C15", "2", "10 min", "viento GFS, REAV", "dia sin pluma pareado BT11",
  "sector opuesto y dia sin pluma", "REAV (octante) y huella PNG", "6 jornadas, 2 comparables", "no concluyente",
  "pocos dias; 726 escenas sin bajar", "direccion del REAV fiable", "ninguno", f"{PQ}:497-518")
f("H11 terreno, filas de volcan, SO2", "reproducir_volcat", "20-11", "error de terreno pone CF=3 y deja pasar la pluma?",
  "reproducir VOLCAT", "cuadro y pixel AUC", "C10 C11 C14 C15", "2", "10 min", "GFS 0,25, RT propio, emisividad fija",
  "sin linea base", "pares de H3 y beta73 (dia sin pluma VOLCAT, pareo BT11)", "huella PNG VOLCAT", "66 pares, 10 dias",
  "no concluyente", "controles contaminados; terreno",
  "VOLCAT no corrige terreno (luego C2b lo contradice); dias sin VOLCAT = sin pluma",
  "'no repetir' CF y atajo SO2", "reproducir_volcat/INFORME_H11.md:14-24; reproducir_volcat/resultados/h11_resultado.txt:72-84; "
  f"{PQ}:520-554; {PQ}:828")
f("E2 SECO propio con etiqueta VOLCAT", "reproducir_volcat", "20-11", "SECO casero entrenado con VOLCAT reproduce sus cuadros?",
  "reproducir VOLCAT", "scan (vara 17-11), validacion por jornada", "C10 C11 C14 C15", "2", "10 min (no consecutivos)",
  "GFS, RT propio", "sin linea base", "scans sin objeto VOLCAT a 50 km y +-60 min (catalogo PNG)",
  "etiqueta = huella PNG VOLCAT", "100 positivos, 655 negativos, 10 jornadas", "no cumple (0/100); bosque 38/100, FA 4,3 %",
  "controles contaminados (negativos 12-11 18:50 a 19:10 y 13-11 19:00 con marca de ceniza VOLCAT en su propio registro)",
  "catalogo PNG = todo lo que VOLCAT marca; dias sin VOLCAT = sin pluma", "'no repetir' SECO con variables publicas",
  "reproducir_volcat/INFORME_E2.md:18-22,33-38; reproducir_volcat/resultados/e2_resultado.txt:3-19; "
  "reproducir_volcat/criterio_E2_2026-11-20.md:24-25; D:/goes_notas/s16/sitio/grafana/chillan_eventos_2026-10-20_11-22.csv")
f("H12 Test 3 original de Francis", "reproducir_volcat", "20-11", "BTD<+0,7 y BTD<BTDclr-1 separa la pluma?", "pluma",
  "pixel AUC y fraccion de cuadros", "C14 C15", "2", "10 min", "GFS, RT propio", "sin linea base",
  "pares de H11; cumbres Antuco y Longavi; llano", "huella PNG / huellas b73", "66 pares, 10 dias; replica 85",
  "no concluyente (AUC 0,58)", "control de terreno sin poder (cumbres con error 2 a 3 K); controles contaminados (S20c sin poder)",
  "el error de 8 a 9 K de Chillan es terreno (no pluma permanente)", "'no repetir' Test 3 sin corregir terreno; 6 de 9 'no es candidato'",
  "reproducir_volcat/resultados/h12_resultado.txt:5-11; reproducir_volcat/INFORME_H12.md:103,125-131; "
  "reproducir_volcat/resultados/h12_posterior_6de9_correccionB.txt:1-13; " f"{PQ}:585-620")
f("H13 cambio entre cuadros", "temporal_h13 (resumen en POR_QUE §3.6)", "20-11", "la diferencia de 10 min deja la pluma?",
  "pluma", "pixel AUC pareado", "C10 C11 C14 C15", "2", "10 min", "RT propio", "cuadros anteriores",
  "mismo pixel y minuto en dia sin pluma VOLCAT, pareado BT11", "huella PNG VOLCAT", "72 pares, 9 jornadas", "falsada",
  "controles contaminados (62 de 72; S20c sin poder)", "dias sin VOLCAT = sin pluma", "'no repetir' cambio entre cuadros",
  f"{PQ}:622-643; {PQ}:829")
f("H14 anatomia de eventos", "eventos_h14 (resumen en POR_QUE §3.7)", "21-11", "VOLCAT publica sin firma IR?",
  "reproducir VOLCAT", "pixel y primer cuadro", "los del NetCDF de evento", "2", "10 min", "campos VOLCAT",
  "no aplica", "no aplica", "event_idx", "4 eventos, 60 cuadros", "compatible, sin fuerza", "pocos eventos (4; pide 10)",
  "escala de ash_spectral_signature_strength: 1 = firma fuerte (no documentada)", "ninguno",
  f"{PQ}:654-659; PLAN_2026-11-21_LUT_VOLCAT.md:27-32")
f("C2 RT repuesto", "mauna_loa_c2b (resumen)", "21-11", "el RT propio reproduce el cielo de H11?", "otra (instrumento)",
  "pixel", "C10 C11 C14 C15", "2", "no aplica", "MT_CKD, SRF", "no aplica", "mutacion de SRF", "cielo guardado de H11",
  "5 escenas, 1.500 px", "cumple (0,0 K)", "no aplica", "ninguno", "ninguno",
  f"{PQ}:661-662; INVENTARIO_REPRODUCIBILIDAD.md:111")
f("C2b cielo de VOLCAT en Mauna Loa", "mauna_loa_c2b (resumen)", "21-11", "VOLCAT corrige la cota del cielo despejado?",
  "reproducir VOLCAT", "pixel", "C14", "2", "10 min", "geocatRTM", "no aplica", "mar", "salidas VOLCAT", "1 noche",
  "no concluyente; posterior: sigue la cota (-3,75 K/km)", "nubes", "Mauna Loa transfiere a Chillan", "ninguno",
  f"{PQ}:664-667")
f("H15 etapa 1 lectura LUT", "lut_h15", "21-11", "se leen las tablas de VOLCAT?", "reproducir VOLCAT", "tabla",
  "no aplica", "no aplica", "no aplica", "LUT y .config SSEC", "no aplica", "cordura", "LUT", "2 tablas", "suficiente",
  "no aplica", "regla de combinacion Bayes ingenuo (supuesto)", "ninguno",
  "lut_h15/LECTURA_LUT.md:123-138,173-184")
f("H15 etapa 2 validacion Mauna Loa", "lut_h15", "21-11", "la lectura reproduce la P de VOLCAT?", "reproducir VOLCAT",
  "pixel kappa", "C10 C11 C14 C15", "2", "10 min", "geocatRTM, GFS", "no aplica", "P de VOLCAT", "P VOLCAT por pixel (mar, noche)",
  "10 cuadros, 1 noche", "no aprobada (kappa 0,795 nivel A, 0,245 nivel B)", "otra: regimen distinto (mar, noche)",
  "mar de noche transfiere a cordillera de dia", "ninguno", f"lut_h15/INFORME_H15.md:3-5; {PQ}:669-673")
f("H15 nube tenue R1 a R3", "lut_h15/nube_tenue", "21-11", "que hace VOLCAT con nube tenue?", "reproducir VOLCAT",
  "pixel exacto", "C10 C11 C14 C15", "2", "10 min", "LUT", "no aplica", "linea base de 7 tablas", "P VOLCAT (mar, noche)",
  "cuadros 6 a 10, 1 noche", "validada nivel A sobre mar", "no aplica (nivel B y tierra sin probar)",
  "reglas del mar valen en tierra", "ninguno", "lut_h15/nube_tenue/INFORME.md:3-7")
f("H15 cielo_sesgo vueltas 1 a 6", "lut_h15/cielo_sesgo", "21-11", "que cielo despejado entra al epsilon de VOLCAT?",
  "reproducir VOLCAT", "pixel", "C11 C14 C15", "2", "10 min", "geocatRTM, GFS, TPW", "no aplica", "P VOLCAT",
  "salidas VOLCAT (mar)", "1 noche", "nivel B no aprobado; 'el cielo corregido no esta listo'", "otra: regimen (mar)",
  "desfase de mar transferible", "pista 1 (curvas HP2009) descartada", "lut_h15/cielo_sesgo/INFORME.md:4-10,561-567")
f("H15 cielo_lrc", "lut_h15/cielo_lrc", "21-11", "el LRC explica el epsilon tenue de VOLCAT?", "reproducir VOLCAT",
  "pixel", "C14 C15", "2", "10 min", "LRC reconstruido", "no aplica", "no aplica", "salidas VOLCAT", "cuadros 1 a 5",
  "ninguna candidata; sin criterio", "no aplica", "receta del ATBD de mascara", "LRC no explica", "lut_h15/cielo_lrc/INFORME.md:8-14")
f("H15 etapa 3 Chillan", "lut_h15/etapa3_chillan", "21-11", "las tablas de VOLCAT dan P alta en la huella?", "reproducir VOLCAT",
  "pixel F_h y AUC pareado", "C10 C11 C14 C15", "2", "10 min", "GFS, DEM, RT a la cota, TPW", "no aplica",
  "5 controles por pixel con igual BT11 en el mismo cuadro (valle, 611 m)", "event_idx", "4 eventos, 769 px (95 % de un evento)",
  "no separa", "pocos eventos; sin control positivo; superficie tierra e IR solo",
  "superficie tierra (no nieve); tablas IR; nivel B no aprobado; bandas de cielo solo hacia el frio",
  "'H15 cerrada con resultado negativo robusto'",
  "lut_h15/etapa3_chillan/INFORME.md:3-6,61-69,96-112,115-120; lut_h15/etapa3_chillan/criterio_2026-11-21.md:44-48")
f("H16 objeto", "h16_objeto (resumen)", "21-11", "P de objeto VOLCAT en la huella?", "reproducir VOLCAT", "objeto",
  "C11 C14 C15", "2", "10 min", "LUT objeto", "no aplica", "pareo BT11", "event_idx", "60 cuadros", "no separa (max 0,002)",
  "sin control positivo en el umbral 0,8 (AUDITORIA_S15 H-5)", "nivel B", "ninguno", f"{PQ}:679-688")
# §3.9 tabla
for idp, ver, cl, ln in [
    ("H17 regla propia calor + pluma anclada", "falla (13 %, FA 7 %)", "controles: base nublada (revision S19e)", 697),
    ("H18 tablas de dia", "no validan (kappa 0,002)", "otra: regimen", 698),
    ("H19 objeto en Fuego", "en parte", "no aplica", 700),
    ("H20a campos de evento", "P IR <0,05 en 762 de 767", "pocos eventos", 701),
    ("H20b y H20c Kirishima", "el seguimiento sube la P", "pocos eventos", 702),
    ("H21 VAAC Buenos Aires", "no coincide 3 de 30", "otra", 703),
    ("H22 pluma desprendida", "sin senal", "controles", 704),
    ("H23 inyeccion", "limite: epsilon 0,15 a 5 km; cota circular", "pluma bajo la resolucion", 705),
    ("H24 pulsos REAV", "no concluyente", "diseno que no puede ganar para bocanada; sector equivocado el 25-10", 706),
    ("H25 E6 viento GFS", "sin senal; pluma angosta sin poder", "pluma bajo la resolucion", 707),
    ("H26 seguidor VOLCAT", "sin poder", "control positivo 10 de 20", 708),
    ("H27 fondo espacial", "invalido", "controles (cumbres 1,54 veces menos ruidosas)", 709),
    ("H28 regla de seguimiento", "se sostiene en parte", "no aplica", 710),
    ("H29 pluma 08-11 lejos", "SENAL; atribucion SOSPECHA", "dependencia entre cuadros (rachas)", 711),
    ("S20b prueba 1 verdad fina", "SENAL dos dias", "pocos eventos (2)", 712),
    ("Revision S20 de H29", "no concluyente a 30 km; sigue a 15 km", "otra", 713),
    ("S20c controles limpios", "SIN PODER / invalidas", "controles contaminados (pozo 21-09 a 21-10 con pluma segun Nicolas 24-11)", 714),
    ("S20d ventana partida 100 m", "SIN FIRMA por la regla; artefacto post hoc", "controles (pareo con su cola)", 715),
    ("S21a1 ventana partida con control previo", "FIRMA confirmatoria", "pocos eventos (1, no independiente)", 716),
    ("S21b bandas reflejadas", "SIN PODER / no concluyente", "nubes", 717),
    ("S21c GOES-18 estereo", "no concluyente", "diseno que no puede ganar (estadistico)", 718),
    ("S21a2 repeticion S2", "no decide", "otra: mascara no transportable", 719),
    ("S21e detector anclado", "invalida", "controles (placebo escaso y contaminado)", 720),
    ("S22a detector por sectores", "SIN PODER", "controles (placebo nublado y con pluma)", 721),
    ("S22b sin bordes de nube", "NO DECIDIBLE en recuerdo", "pocos eventos", 722),
    ("S22c altura propia", "NO SIRVE", "otra: degeneracion viento y paralaje", 723)]:
    f(idp, "otra carpeta (resumen en POR_QUE §3.9)", "22 a 24-11", "ver fila de la tabla", "ver carpeta", "ver carpeta",
      "ver carpeta", "2", "10 min", "ver carpeta", "ver carpeta", "ver carpeta", "ver carpeta", "ver carpeta", ver, cl,
      "censado solo desde el resumen; detalle de otro frente", "ver carpeta", f"{PQ}:{ln}")
# Hipotesis y plan del informe madre
f("Tabla de hipotesis H1 a H15", "raiz", "17 a 23-11", "estado de cada hipotesis", "pluma y reproducir VOLCAT", "no aplica",
  "no aplica", "no aplica", "no aplica", "no aplica", "no aplica", "no aplica", "no aplica", "no aplica",
  "H1 H4 H5 H7 H13 falsadas; H3 cerrada en la practica; H2 H10 H11 H12 no concluyentes; H14 compatible; H15 sin probar",
  "ver filas", "H2 y H11: VOLCAT con error de terreno (contradicho por C2b en §3.7)", "ver filas", f"{PQ}:757-772")
f("Plan §6 y lista 'no conviene repetir'", "raiz", "17 a 21-11", "que no repetir", "pluma", "no aplica", "no aplica",
  "no aplica", "no aplica", "no aplica", "no aplica", "no aplica", "no aplica", "no aplica",
  "11 vias declaradas medidas y cerradas", "varias fueron invalidas o sin poder segun S20c (mismo documento, §3.9)",
  "controles de dias sin VOLCAT eran sin pluma", "'Pasos que no conviene repetir... Estan medidos'", f"{PQ}:825-829")
f("Respuesta vigente §1", "raiz", "23 y 24-11", "por que VOLCAT ve y nosotros no", "pluma", "no aplica", "no aplica",
  "no aplica", "no aplica", "no aplica", "no aplica", "no aplica", "no aplica", "no aplica",
  "GOES ve la ceniza diluida en un pixel; no hay detector", "no aplica",
  "S20c tuvo linea base limpia (21-09 a 21-10)", "no actualizado despues de S22 (24-11)", f"{PQ}:9-56")
# QUE_NOS_FALTA
f("QUE_NOS_FALTA diagnostico S19i", "raiz", "23-11", "que nos falta para entender?", "pluma", "no aplica", "C02 C05 C06 (propuestos)",
  "0,5 a 2", "propone mesoescala 1 min", "Landsat, S2, ECOSTRESS, EMIT, VAAC", "propone dias antes del 24-10",
  "propone cumbres de control y dias antes del 24-10", "propone verdad fina", "no aplica",
  "diagnostico: 5 faltas ordenadas; 14 pruebas propuestas", "ver §3.4: hasta 21-11 sin control positivo",
  "dias antes del 24-10 = limpios (contradicho por Nicolas 24-11)", "'con el IR de 2 km solo no habra un detector confiable'",
  "QUE_NOS_FALTA_S19.md:63-87,514-535")
for n, q, est in [(1, "huella conocida Landsat 25-10", "hecha en IR (S20b); reflejado S21b"),
                  (2, "crater en reflejado de tarde", "S21b, S31f (otra carpeta)"),
                  (3, "GOES-18", "S21c"), (4, "existencia IR con fondo limpio, dia como unidad", "sin rastro en este periodo"),
                  (5, "repetir H3 H12 H13 sin defectos y con control positivo", "S20c (sin control positivo inyectado en H12)"),
                  (6, "serie cuadro a cuadro en el crater", "sin rastro en este periodo"),
                  (7, "VCB del 13-11 bien medido", "sin rastro en este periodo"),
                  (8, "puerta de VOLCAT en 4 nacimientos", "sin rastro en este periodo"),
                  (9, "altura VOLCAT = valor de partida?", "sin rastro en este periodo"),
                  (10, "termico de 70 m", "S20d"), (11, "inyeccion con cobertura parcial", "sin rastro en este periodo"),
                  (12, "columnas sin rotulo de la base de criterios", "sin rastro en este periodo"),
                  (13, "se corrio el fondo con la erupcion", "sin rastro en este periodo"), (14, "verano", "registrada, enero 2027")]:
    f(f"QNF prueba {n}", "raiz (propuesta)", "23-11", q, "pluma", "propuesta", "ver texto", "ver texto", "10 min", "ver texto",
      "ver texto", "ver texto", "ver texto", "no aplica", f"propuesta; estado: {est}", "no aplica", "ver texto", "ninguno",
      "QUE_NOS_FALTA_S19.md:520-535")
# RESPUESTA S18
f("RESPUESTA_S18 caminos a, b, c", "raiz", "22-11", "podemos detectar lo que vio VOLCAT?", "reproducir VOLCAT y pluma", "no aplica",
  "no aplica", "2", "10 min", "no aplica", "no aplica", "dias sin REAV y sin VOLCAT (H24)", "REAV", "14 pulsos",
  "a: 5 % o menos; b: 5 % o menos; c: H24 (resultado no concluyente)", "estimaciones sin medicion",
  "H24 tenia poder para pluma angosta (contradice QUE_NOS_FALTA §3.4 y POR_QUE §1)",
  "'cerrar la linea reproducir VOLCAT' si los pulsos no se ven; 'mi estimacion baja'",
  "RESPUESTA_S18_lo_que_vio_volcat.md:42,71,101-111,118-128")
# PLAN_VALIDACION_MAGNITUD
f("Magnitud paso 0 cosecha", "raiz / validacion_magnitud", "16-11", "guardar VOLCAT antes de que venza", "otra (insumo)",
  "no aplica", "no aplica", "no aplica", "10 min", "API RealEarth", "no aplica", "no aplica", "no aplica", "989 archivos",
  "hecho", "no aplica", "API guarda 30 dias", "ninguno", "PLAN_VALIDACION_MAGNITUD.md:3-4,26-29")
f("Magnitud pasos 1 y 2 lectura de barra y anclaje", "raiz", "16 y 17-11", "lectura inversa del PNG de altura confiable?",
  "otra (instrumento)", "cuadro", "no aplica", "2 a 0,25 (PNG)", "10 min", "GVP", "no aplica", "mutacion", "PNG VOLCAT",
  "9 eventos", "hecho; bug SCALE_FACTOR y TOP_MIN_PX corregidos", "no aplica", "umbral 5 % del sector (no fisico)",
  "decision pendiente de Nicolas sobre mantos (a, b, c)", "PLAN_VALIDACION_MAGNITUD.md:83-115,148-194")
f("Magnitud §3.5 Chillan 14-11 8 a 12 km", "raiz", "17-11", "VOLCAT da 8 a 12 km donde no hay frio", "reproducir VOLCAT",
  "scan", "C14 C15", "2", "10 min", "GFS archivado", "no aplica", "3 scans de control", "camaras OVDAS (<6 km)", "9 scans",
  "sobreestimacion semitransparente de VOLCAT", "pocos eventos", "camaras como verdad de techo", "ninguno",
  "PLAN_VALIDACION_MAGNITUD.md:196-218")
f("Detector de plumas debiles 17-11 (V0 a V3)", "raiz (§3.6) + notas D:/goes_notas/local_f3a7d295", "17-11",
  "un detector mas sensible ve lo que VOLCAT ve sin falsas alarmas?", "pluma (vara VOLCAT)", "scan, umbrales ajuste/prueba",
  "C11 C14 C15", "2", "10 min positivos, 20 min negativos", "T_ref constante", "3 dias mas tibios de 10 previos (25-31-10 activos)",
  "dias 'sin ceniza' por ausencia de VOLCAT en PNG: 01-06, 09, 12, 13, 15-11", "huella PNG VOLCAT dilatada 1 px",
  "57 positivos, 300 negativos", "ninguna cumple; V2 77 % con FA 15 % (9 el 12-11, 9 el 13-11)",
  "controles contaminados (marcas de ceniza VOLCAT el 12-11 18:56 y 13-11 19:08/19:21 UTC); coincidencia contra huella corrida",
  "dias sin VOLCAT PNG = sin ceniza; huella PNG en su lugar", "'anomalia de fondo' en no repetir",
  "PLAN_VALIDACION_MAGNITUD.md:220-271; D:/goes_notas/local_f3a7d295/INFORME_variantes.md:57,134-138; "
  "D:/goes_notas/local_f3a7d295/detector_plumas_debiles_criterio.md; D:/goes_notas/s16/sitio/grafana/chillan_eventos_2026-10-20_11-22.csv")
f("Magnitud pasos 3 a 6", "raiz / validacion_magnitud", "18-11", "nuestra altura cruza la de VOLCAT?", "reproducir VOLCAT",
  "scan", "C11 C14 C15 (+ACHA)", "2", "10 min", "GFS archivado, ACHA", "no aplica", "no aplica", "altura PNG VOLCAT",
  "110 scans, 9 eventos", "no se puede validar: mascara vacia en 109 de 110", "otra: la mascara BTD<-1 no ve ni plumas de 7 a 8 km",
  "detect_ash_enhanced como puerta de los 3 metodos", "ninguno", "PLAN_VALIDACION_MAGNITUD.md:273-314")
f("Magnitud paso 7 cosecha continua", "raiz", "16-11", "cron de VOLCAT", "otra", "no aplica", "no aplica", "no aplica",
  "10 min", "no aplica", "no aplica", "no aplica", "no aplica", "no aplica", "opcional, no hecho", "no aplica",
  "no aplica", "ninguno", "PLAN_VALIDACION_MAGNITUD.md:343-345")
# PLAN_VOLCAT_PROPIO, FASE0, FASE3B
f("PLAN_VOLCAT_PROPIO fases 0 a 4", "raiz", "27-06 y jul", "altura propia de pluma", "otra (altura)", "no aplica",
  "C11 C14 C15 (+C10 C16 en plan)", "2", "10 min", "GFS Open-Meteo, ACHA", "no aplica", "no aplica", "ATBD 2012",
  "no aplica", "fases 0, 2, 3a, 3b hechas; 1 parcial; 4 'NO salvo justificacion'", "no aplica",
  "ATBD GOES-R 2012 describe VOLCAT; deteccion BTD<-1 alcanza", "Fase 4 OE: no emprender",
  "PLAN_VOLCAT_PROPIO.md:9-40,267-279")
f("FASE0 ACHA enmascarado", "raiz", "28-06", "altura ACHA en pixeles de ceniza", "otra (altura)", "scan", "C11 C14 C15 + ACHA2KMF",
  "2", "10 min", "ACHA", "no aplica", "no aplica", "VOLCAT orden de magnitud", "1 caso (Popocatepetl)", "PASS (orden de magnitud)",
  "pocos eventos", "mascara BTD<-1 ve las plumas", "'detecciones escasas (Chillan...) son la realidad, no un bug'",
  "FASE0_ARRANQUE.md:106-112")
f("FASE3B Wen-Rose", "raiz", "28-06", "corregir emisividad con 2 canales", "otra (altura)", "scan", "C14 C15 (+C16 arbitro)",
  "2", "10 min", "GFS skin-T, Ts de escena", "no aplica", "no aplica", "BT-matching y ACHA", "Lascar 2 dias",
  "desplegado, indicativo", "pocos eventos", "beta fija (doc 0,85-0,95, codigo 0,55-0,95)", "ninguno",
  "FASE3B_WENROSE.md:53,132-137; src/process/wen_rose_height.py:77")
# PLAN_LUT
for c, q, ln in [("C1 H14", "anatomia de eventos", "56-75"), ("C2 RT", "reponer RT", "77-84"), ("C2b", "cielo de VOLCAT en Mauna Loa", "86-95"),
                 ("C3 H15", "tablas reales sobre la huella", "97-121"), ("C4 correo v5", "preguntas a Pavolonis", "123-131"),
                 ("C5 archivo diario de eventos", "conservar eventos (7 dias)", "133-138"), ("C6 capa termica", "calor como contexto", "140-144"),
                 ("Fuera: residuo C10-C09", "metano a la Watine-Guiu", "156-158")]:
    f(f"PLAN_LUT {c}", "raiz", "21-11", q, "reproducir VOLCAT", "plan", "ver texto", "2", "10 min", "LUT, config", "no aplica",
      "pareado por BT11", "event_idx", "no aplica", "plan" if "C5" not in c else "no activado hasta autorizacion (licencia)",
      "no aplica", "config de ABI: '0 !history flag' (sin historia)", "ver texto", f"PLAN_2026-11-21_LUT_VOLCAT.md:{ln}")
# HOJA DE RUTA, INVENTARIO, AUDITORIA S15, SITIO, CDR, BIBLIO
f("HOJA_DE_RUTA verdad fina pasos 1 a 5", "raiz", "23-11 y 27-11", "pasadas finas como verdad periodica", "pluma (verdad)",
  "pasada", "C14 C15", "2", "10 min", "S2, Landsat, ECOSTRESS", "dias despejados", "no aplica", "verdad fina de manana",
  "5 pasadas registradas", "propuesta; registro vivo", "no aplica", "la tarde queda sin verdad fina", "ninguno",
  "HOJA_DE_RUTA_VERDAD_ALTA_RESOLUCION.md:29,47-64,81-87")
f("INVENTARIO reproducibilidad", "raiz", "21-11", "que se puede rehacer", "otra", "resultado", "no aplica", "no aplica", "no aplica",
  "no aplica", "no aplica", "no aplica", "no aplica", "20 resultados", "13 reproducibles, 1 fragil, 6 rotos", "no aplica",
  "no aplica", "ninguno", "INVENTARIO_REPRODUCIBILIDAD.md:184-198")
f("AUDITORIA_S15 cadena PR 75 a 83", "raiz", "22-11", "supuestos de regimen, observable y controles", "reproducir VOLCAT",
  "hallazgo", "no aplica", "no aplica", "no aplica", "no aplica", "no aplica", "no aplica", "no aplica", "6 carpetas",
  "ningun veredicto cambia; H-1 a H-10", "sin control positivo (H-5)", "cielo de mar transferible; nivel A = nivel B",
  "'Ningun veredicto de la cadena cambia'", "AUDITORIA_S15_CADENA.md:17-29,54-166")
f("Sitio VOLCAT P publicada", "sitio_volcat", "22-11", "que P publica VOLCAT en la huella?", "reproducir VOLCAT",
  "cuadro (fraccion de huella)", "PNG Ash_Probability (fondo C13)", "2", "10 min", "Grafana termico", "no aplica",
  "pixeles del mismo cuadro pareados por BT11 +-0,5 K", "event_idx", "41 cuadros con huella >= 5 px, 3 dias",
  "BAJA (40 de 41)", "otra: georreferencia del PNG 3,07 px contra 2 pedidos",
  "Ash_Probability = P de pixel final (etapa no documentada)", "'refuerza la via ASHPLUMEPUFF'",
  "sitio_volcat/INFORME.md:8-20,47-49,58-63; sitio_volcat/resultados/resumen.json; sitio_volcat/criterio_2026-11-22.md:37-44,57-62")
f("Sitio VOLCAT panel termico y eventos", "sitio_volcat", "22-11", "cuando marca VOLCAT ceniza y calor?", "reproducir VOLCAT",
  "marca", "C07 (de VOLCAT)", "2", "10 min", "VRP VOLCAT", "no aplica", "sorteo por hora del dia", "registro Grafana", "30 marcas",
  "ceniza y salto de VRP asociados (p 0,03)", "no aplica", "marcas del Grafana = eventos VOLCAT", "ninguno", "sitio_volcat/INFORME.md:76-102")
f("LECTURA_CDR_2022", "reproducir_volcat", "19-11", "que dice la CDR de umbrales, calor, temporal?", "reproducir VOLCAT",
  "no aplica", "lista de canales por defecto", "no aplica", "no aplica", "no aplica", "no aplica", "no aplica", "no aplica",
  "105 diapositivas", "lectura", "no aplica", "umbrales por volcan no publicos (luego contradicho); calor de Chillan bajo el umbral (por FDCF)",
  "'no se mide de nuevo' el calor", "reproducir_volcat/LECTURA_CDR_2022.md:13-33,50-56")
f("Auditoria bibliografica S21", "D:/goes_notas/s21/biblio", "24-11", "hay publicacion del nacimiento ASHPLUMEPUFF?",
  "reproducir VOLCAT", "documento", "no aplica", "no aplica", "no aplica", "OpenAlex", "no aplica", "no aplica", "no aplica",
  "62 documentos, 43 nuevos", "no hay descripcion publica", "no aplica", "seguidor de 2018 = kd-tree de hoy (indicio)",
  "'Nada... contradice la lectura'", "D:/goes_notas/s21/biblio/AUDITORIA_BIBLIOGRAFIA_VOLCAT.md:5,66-71,99-101,115")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    for r in R:
        w.writerow(r)
t = open(OUT, encoding="utf-8").read()
print(len(R), "filas;", "\u2014" in t, "\u2013" in t)
