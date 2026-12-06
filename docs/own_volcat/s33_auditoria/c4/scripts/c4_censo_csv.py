# Escribe censo.csv del frente C4 (S33) con el modulo csv.
import csv
OUT = r"C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s33-auditoria-1d44bf\docs\own_volcat\s33_auditoria\c4\censo.csv"
COLS = ["id_prueba", "carpeta", "fecha", "pregunta", "meta", "unidad_estadistica", "canales_abi", "resolucion_km",
        "cadencia", "variables_aux", "linea_base", "controles", "verdad", "n_dias_o_eventos", "veredicto",
        "clase_causa_Q4", "supuestos", "cierres_declarados", "evidencia"]
IR = "C14, C15 (BTD 11,2 menos 12,3)"
B25 = "oct-nov 2025 (21-09 a 21-11, 62 dias), base por pixel y hora"
R = []


def f(*a):
    assert len(a) == len(COLS), (a[0], len(a))
    R.append(dict(zip(COLS, a)))


f("S28a-noche", "s28a_vecinas", "2026-11-25", "FA de la union S26a en Antuco y Longavi, 2026 contra 2025, de noche",
  "pluma (FA de 2026)", "dia (bootstrap de dias)", IR, "2", "10 min",
  "cota DEM, ACMF, nublado de costumbre, GFS 3-6 km (sensibilidad)", B25 + " de cada vecina",
  "vecinas sin pluma; tajadas a menos de 45 km de Chillan excluidas", "ninguna (solo tasa); Chillan como referencia",
  "62 dias 2025, 65 dias 2026", "NO CONCLUYENTE", "pocos dias o eventos (IC por dias ancho)",
  "vecinas sin pluma; 2025 sin pluma; controles a mas de 45 km sin pluma", "ninguno",
  "s28a_vecinas/INFORME.md:28-32,71-73")
f("S28a-dia", "s28a_vecinas", "2026-11-25", "FA de la union S26a en las vecinas, de dia", "pluma (FA de 2026)", "dia",
  IR, "2", "10 min", "cota, ACMF, GFS", B25, "vecinas sin pluma", "ninguna", "62 y 65 dias", "MIXTO (sube Antuco)",
  "no aplica (S28b 206: depende del 10-11 y de la semilla)",
  "vecinas sin pluma; misma nieve que 2025 (falso segun S29a y S31i)",
  "De dia no hay exceso atribuible solo a la pluma", "s28a_vecinas/INFORME.md:34-39,57-60,74-77")
f("S28a-posthoc", "s28a_vecinas", "2026-11-25", "union puesta en las vecinas como placebo de los P de VOLCAT",
  "reproducir VOLCAT (placebo)", "cuadro", IR, "2", "10 min", "", B25, "vecinas", "VOLCAT P de Chillan",
  "10-11 y 14-11", "post hoc: 20 de 88 (Antuco), 5 de 93 (Longavi) contra 63 de 93", "no aplica",
  "VOLCAT P = pluma", "ninguno", "s28a_vecinas/INFORME.md:46-53")
f("S28b", "s28b_auditoria", "2026-11-26", "auditoria de S23 a S28a", "meta-auditoria", "dia y cuadro", IR, "2",
  "10 min", "", B25, "placebos 2025 y 2026 sin VOLCAT", "VOLCAT P", "19 rotulos",
  "ningun rotulo cae por su regla; p25 por cuadro sin tamano nominal", "dependencia entre cuadros",
  "2025 sin pluma; VOLCAT P = pluma", "titular S24 no prueba exceso; S27a PLUMA NO",
  "s28b_auditoria/INFORME.md:1,22-45")
f("S29a-p1", "s29a_compuerta_regional", "2026-11-26", "por que la cumbre de Antuco dispara de dia (optico)",
  "explicar FA", "par de escenas por fecha", "ninguno (Sentinel-2, Landsat 8/9)", "0,02 a 0,03",
  "pasada 14:30 a 14:55 UTC", "SCL, QA, NDSI", "2025 contra 2026 a +-10 dias", "Longavi y Chillan como referencia",
  "optico fino como comprobacion", "244 escenas; 4 dias con paso a 1 h",
  "NINGUNA DE LAS TRES SE SOSTIENE (mas nieve en 2026)", "otra: pasada de media manana no ve la tarde",
  "menos nieve baja la BTD (fisica supuesta; S31i la da vuelta despues)", "menos nieve descartada",
  "s29a_compuerta_regional/INFORME.md:3-4,26-31,41-48; parte1_expectativas_2026-11-25.md:16-18")
f("S29a-p2", "s29a_compuerta_regional", "2026-11-26", "compuerta regional S26a+G", "pluma",
  "dia (bootstrap) y corrimiento de dias", IR, "2", "10 min", "", B25, "vecinas sin pluma como compuerta",
  "VOLCAT P (aciertos perdidos)", "6 dias con aciertos; 64 replicas", "NO CONCLUYENTE",
  "diseno que no puede ganar (Longavi casi no dispara) y piso 1/65",
  "vecinas sin pluma; disparo simultaneo = no pluma", "no reintentar igual (STATUS.md:843)",
  "s29a_compuerta_regional/INFORME.md:5-8,71-75,138-144")
f("S29b-b", "s29b_zona_2024", "2026-11-26", "FA de zona y union fuera de muestra en 2024", "pluma (FA)",
  "cuadro y media por dia", IR + ", GOES-16", "2", "10 min", "ACMF, cota",
  "base y umbral 2025; nublado de costumbre 2024", "2024 entero sin pluma", "ninguna", "62 dias 2024",
  "AGUANTA (zona 2,3 %, union 3,0 %)", "no aplica",
  "2024 sin pluma (alerta verde; confirmacion del OVDAS pendiente); GOES-16 igual a GOES-19",
  "FA fuera de muestra ya medida (STATUS.md:844)", "s29b_zona_2024/INFORME.md:3-7,96-101,189")
f("S29b-c", "s29b_zona_2024", "2026-11-26", "dia y noche 2024 contra 2025", "pluma (FA)", "dia (bootstrap)", IR, "2",
  "10 min", "", B25, "2024 sin pluma", "ninguna", "62 dias", "AGUANTA; union de dia MAS ESTRICTO", "no aplica",
  "2024 sin pluma", "ninguno", "s29b_zona_2024/INFORME.md:121-133")
f("S29b-d", "s29b_zona_2024", "2026-11-26", "la subida diurna es de 2026?", "explicar FA", "dia", IR, "2", "10 min", "",
  B25, "Chillan 2024 contra Antuco 2026", "ninguna", "62 dias",
  "LA SUBIDA DIURNA ES DE 2026 (debilitado por el post hoc)", "no aplica", "compara cumbres distintas", "ninguno",
  "s29b_zona_2024/INFORME.md:135-143,151-171")
f("S30a", "s30a_enmienda", "2026-11-26", "enmienda: nulo por dias y calibracion por placebo",
  "reproducir VOLCAT (horas P) contra fondo sin pluma", "dia (colocaciones de horas P)", IR, "2", "10 min", "ACMF",
  B25 + "; referencia incluye los dias observados (v1)", "placebos 2025, 2024, 2026 sin VOLCAT", "VOLCAT P",
  "68.076 casos placebo por regla", "alfa 0,001; CONFIRMA falso 0,62 % o menos", "no aplica",
  "dias nuevos intercambiables con 2025; 2026 sin VOLCAT informativo", "NO CONFIRMA cierra la regla (7)",
  "s30a_enmienda/enmienda_2026-11-26.md:53-63,94,166-174,220-226")
f("S31b", "s30a_enmienda", "2026-11-26", "gatillo v2: 20 P evaluables con 2 dias de 5 o mas", "reproducir VOLCAT",
  "dia", IR, "2", "10 min", "ACMF", B25, "placebos", "VOLCAT P", "plantillas de 10 dias",
  "ADOPTADO; poder de la union 0,79 a q 0,7", "no aplica",
  "poder calculado con dias placebo de fondo bajo, no con dias encendidos todo el dia",
  "no se vuelve a tocar antes de medir", "s30a_enmienda/enmienda_v2_2026-11-26.md:1-27")
f("S30b-anillo", "s30b_huella_volcat", "2026-11-26", "el anillo dispara en la tajada de la huella de VOLCAT?",
  "pluma, con VOLCAT como verdad", "cuadro con nulos por dia (girada, otro dia)", IR, "2", "10 min", "", B25,
  "huella girada y huella de otro dia", "huella anclada de VOLCAT (P = objeto a 10 km o menos)", "23 P en 4 dias",
  "MISMO RUMBO, NO SEPARABLE", "otra: verdad VOLCAT sin rumbo propio (el oraculo apenas pasa D)",
  "huella de VOLCAT = posicion de la pluma", "pruebas de rumbo contra VOLCAT: no repetir (STATUS.md:187)",
  "s30b_huella_volcat/INFORME.md:1,20,65-69")
f("S30b-zona-union", "s30b_huella_volcat", "2026-11-26", "zona y union coinciden con la huella?",
  "pluma, con VOLCAT como verdad", "cuadro", IR, "2", "10 min", "", B25, "huella de otro dia",
  "huella anclada de VOLCAT", "43 y 64 P", "NO DECIDIBLE",
  "diseno que no puede ganar (86 de 94 huellas tocan la zona)", "huella de VOLCAT = pluma",
  "la zona no se valida contra VOLCAT por posicion", "s30b_huella_volcat/INFORME.md:20,46-50,65-67")
f("S31a", "s31a_pluma_fuera_se", "2026-11-26", "el anillo sigue la pluma fuera del SE?",
  "pluma, con VOLCAT como verdad", "dia (signos)", IR, "2", "10 min", "", B25, "SE habitual",
  "huella anclada de VOLCAT fuera de 90 a 180 grados", "4 dias posibles", "SIN PODER",
  "pocos dias (piso 1/16) y verdad VOLCAT sin persistencia", "VOLCAT dibuja la direccion real; camaras no usadas",
  "no repetir (STATUS.md:187)", "s31a_pluma_fuera_se/INFORME.md:1,33-41")
f("S31c", "s31c_dos_coronas", "2026-11-26", "el anillo marca el tramo de 4 a 15 km de VOLCAT?",
  "pluma, con VOLCAT como verdad", "cuadro con nulos por dia (G, R, D)", IR, "2", "10 min", "", B25,
  "pixel cualquiera de la tajada (G)", "huella anclada de VOLCAT; oraculo VOLCAT t-1", "23 P en 4 dias",
  "SOLO LEJOS", "otra: nulo G optimista (S31e 3) y huella truncada por la definicion de P",
  "huella de VOLCAT = posicion; la cola de 8 puede caer en el vertice de la tajada",
  "posicion dentro de 15 km: no repetir (STATUS.md:188)",
  "s31c_dos_coronas/INFORME.md:1,49-55,66-68; s31e_anillo_pixel/INFORME.md:109-116")
f("S31d", "s31d_sesgo_se", "2026-11-26", "origen del sesgo SE del anillo en 2025", "explicar FA", "dia (IC por dias)",
  IR, "2", "10 min", "GFS 700 y 500 hPa, cota", B25, "simulacion M1 (ruido igual) y M2 (residuos propios)",
  "ninguna (2025 sin pluma)", "138 disparos en 15 dias; replica 2024 38 en 8",
  "RUIDO FIJO POR PIXEL; viento SIN PODER", "pocos dias (viento, piso 0,018)",
  "2025 sin pluma; el sesgo vale igual de dia que de noche (no medido por mitad)",
  "el lugar que marca en 2026 es el que favorece el terreno", "s31d_sesgo_se/INFORME.md:1,48-50,63-67,84,86")
f("S31e", "s31e_anillo_pixel", "2026-11-26", "anillo con cada pixel en su cuantil de 2025 (T1)",
  "pluma, con VOLCAT como verdad", "dia", IR, "2", "10 min", "", B25 + " (cuantil propio)", "huella girada, G, D",
  "huella anclada de VOLCAT", "11 P en 3 dias", "REDUCE EL SESGO Y EL TRAMO QUEDA NO DECIDIBLE",
  "pocos dias; T1 baja el poder sintetico al SE de 0,40 a 0,15", "perdida de alcance = cordillera",
  "No adoptar T1", "s31e_anillo_pixel/INFORME.md:1,44,53,92,132,140")
f("S31f", "s31f_luz_reflejada", "2026-11-27", "C02 y C05 junto al crater contra cada pixel en 2025",
  "pluma, con VOLCAT como verdad", "dia (promedio de dias)", "C02, C05 (C14 para nubes)", "0,5 y 1", "10 min",
  "cenit solar, modelo de pluma S21b", "2025 misma fecha +-7 d y hora +-20 min", "giros, dias sin VOLCAT 2026, 2024",
  "huella anclada de VOLCAT", "39 P en 5 dias", "SIN PODER (huella y zona); control positivo NO PASA",
  "nubes (6 % de cuadros diurnos sin VOLCAT despejados)", "dias sin VOLCAT sin pluma; signo del modelo S21b",
  "luz reflejada con fondo por pixel: no repetir (STATUS.md:191)",
  "s31f_luz_reflejada/INFORME.md:8-16,36-40,61-69,104-108,142-148")
f("S31g-L8", "s31g_landsat_26nov", "2026-11-27", "firma de ceniza a 100 m en Landsat 8 del 26-11",
  "pluma (verdad fina)", "escena", "ninguno (Landsat)", "0,1", "1 pasada", "", "S21a1", "",
  "Landsat como comprobacion", "0 escenas", "PENDIENTE", "otra: dato no publicado", "", "ninguno",
  "s31g_landsat_26nov/INFORME.md:11-15")
f("S31g-S2", "s31g_landsat_26nov", "2026-11-27", "Sentinel-2C del 25-11 14:43 UTC sobre el crater",
  "pluma (verdad fina)", "escena", "ninguno (Sentinel-2)", "0,01", "1 pasada", "SCL, sombra",
  "referencias S2B 23-11 y L9 18-11", "", "optico fino", "1 escena",
  "BOCANADA (1,7 x 1,0 km, 546 m sobre el terreno)", "no aplica", "capuchon orografico descartado a ojo", "ninguno",
  "s31g_landsat_26nov/INFORME.md:16-18,47-59,75-80")
f("S31h", "s31h_corona_cercana", "2026-11-27", "corona de 4 a 15 km con regla propia",
  "pluma, con VOLCAT como verdad", "dia", IR, "2", "10 min", "", B25 + " (cuantil propio)",
  "G calibrado, R, D; 2024 fuera de muestra", "huella anclada de VOLCAT; oraculo", "3 P en 1 dia",
  "NO DECIDIBLE; FA 2024 NO AGUANTA; SIN SESGO SE 2025",
  "pocos dias y pluma bajo la resolucion (oraculo p_Gc 0,013)", "2024 sin pluma; VOLCAT = posicion",
  "no volver a preguntar por la posicion dentro de 15 km con IR de 2 km; no adoptar la corona",
  "s31h_corona_cercana/INFORME.md:1,40-45,52-55,122-127,163-167")
f("S31i", "s31i_antuco_dia", "2026-11-27", "por que Antuco dispara de dia (nube, nieve-roca, regional)", "explicar FA",
  "dia (nulo por dias)", "C14, C15; C03, C05 para clases", "2 y 1", "10 min (BTD), 20 min (optico)", "ACM", B25,
  "misma hora de otros dias", "ninguna", "38 dias con disparo", "NO SE SOSTIENE las tres; post hoc nieve",
  "no aplica", "clases de nieve con umbrales MODIS; Chillan con nieve estable",
  "Antuco y Longavi no sirven como placebo diurno", "s31i_antuco_dia/INFORME.md:9-15,55-56,69-79,93-101")
f("S31j", "s31j_espejo_via_pluma", "2026-11-27", "espejo de la via pluma de VOLCAT (calor, objeto de 1 px, H28)",
  "reproducir VOLCAT", "dia (nulo D)", IR + "; C07 (VRP nocturno)", "2", "10 min", "VRP nocturno",
  B25 + " (cuantil propio); presupuesto de FA medido sin compuerta", "N de 2026; 2025 y 2024",
  "VOLCAT P y nacimientos", "100 P en 9 dias; 4 nacimientos", "NO REPRODUCE",
  "diseno que no puede ganar: presupuesto de FA sin la compuerta de calor; z satura cerca de -3,3",
  "N de 2026 = falsa alarma; presupuesto del detector congelado", "No insistir con nacimientos por BTD a 2 km",
  "s31j_espejo_via_pluma/INFORME.md:3-6,99-100,109-115,149-158,173-175,186-190,196-198")
f("S32a-anillo", "s32a_confirmacion", "2026-11-28", "confirmacion S23b en dias nuevos 25 a 27-11",
  "reproducir VOLCAT (horas P) contra 2025", "dia (colocaciones)", IR, "2", "10 min", "ACMF",
  B25 + " mas los 3 dias observados en la referencia", "2025 (decide), 2026 sin VOLCAT y 2024 (informan)",
  "VOLCAT P", "20 P en 3 dias", "NO CONFIRMA (p 0,055; con solo 2025 en la referencia 4,0e-3, recalculado)",
  "pocos dias (una sola tarde)", "dias nuevos intercambiables con 2025", "la regla queda cerrada",
  "s32a_confirmacion/INFORME.md:29-30,38-42,51-56")
f("S32a-zona", "s32a_confirmacion", "2026-11-28", "confirmacion S25a", "reproducir VOLCAT (horas P)",
  "dia (colocaciones)", IR, "2", "10 min", "ACMF", B25 + " mas dias observados", "2025 decide", "VOLCAT P",
  "20 P en 3 dias", "NO CONFIRMA (p 0,015; con solo 2025 en la referencia 2,8e-4, recalculado)",
  "diseno que no puede ganar para pluma continua (dias observados encendidos todo el dia dentro de la referencia)",
  "pluma = horas de VOLCAT", "la regla queda cerrada",
  "s32a_confirmacion/INFORME.md:41,58-66; s30a_enmienda/scripts/s30a_confirmar.py:350-357")
f("S32a-union", "s32a_confirmacion", "2026-11-28", "confirmacion S26a (titular)", "reproducir VOLCAT (horas P)",
  "dia (colocaciones)", IR, "2", "10 min", "ACMF", B25 + " mas dias observados", "2025 decide", "VOLCAT P",
  "20 P en 3 dias", "NO CONFIRMA (p 0,010; con solo 2025 en la referencia 8,2e-6, recalculado)",
  "diseno que no puede ganar para pluma continua", "pluma = horas de VOLCAT",
  "la regla queda cerrada; no armar una cuarta regla con estos dias",
  "s32a_confirmacion/INFORME.md:42,58-66,75-77,107-110")
f("S32b-Sabancaya", "s32b_otros_volcanes", "2026-11-29", "espejo aprendido en Popocatepetl probado en Sabancaya",
  "reproducir VOLCAT", "dia (nulo D)", IR, "2 (VOLCAT 250 m)", "10 min", "",
  "30 dias del mismo periodo (mediana por hora)", "N de VOLCAT", "VOLCAT P; IGP y VAAC solo descriptivo", "13 dias",
  "NO REPRODUCE", "otra: linea base de 30 dias incluye la pluma; sin mascara de nubes", "VOLCAT = verdad del objetivo",
  "cerrar nacimiento por IR de 2 km", "s32b_otros_volcanes/INFORME.md:3-5,101,113-120,130-133")
f("S32b-Popocatepetl", "s32b_otros_volcanes", "2026-11-29", "espejo aprendido en Sabancaya probado en Popocatepetl",
  "reproducir VOLCAT", "dia", IR, "2", "10 min", "", "30 dias del mismo periodo", "N de VOLCAT", "VOLCAT P",
  "13 dias", "PARCIAL (Sens 0,21, p_D 0,0009, cargado en el 06-11)", "pocos dias (un dia)", "VOLCAT = verdad",
  "Chillan habilitado pero no recomendado", "s32b_otros_volcanes/INFORME.md:102,108-109,113-114")
f("S32b-VOLCATvsOficial", "s32b_otros_volcanes", "2026-11-29", "VOLCAT sigue la ceniza oficial (IGP, VAAC)?",
  "describir VOLCAT", "dia", "ninguno", "no aplica", "10 min", "IGP, VAAC Washington", "", "",
  "IGP, VAAC (descriptivo)", "15 dias, 6 volcanes",
  "VOLCAT pinta Sabancaya en dias de gas y casi nunca Reventador ni Fuego", "pocos dias (2 dias de ceniza en Sabancaya)",
  "reportes de camara de dia", "ninguno", "s32b_otros_volcanes/INFORME.md:7-10,29-48")
f("S32c", "s32c_chillan_congelado", "2026-11-30", "espejo congelado (c -2,0, k 2) en Chillan", "reproducir VOLCAT",
  "dia (nulo D)", IR, "2 (2,09 x 2,85 km)", "10 min", "", "30 dias del mismo periodo (mediana por hora)",
  "N de VOLCAT", "VOLCAT P (Chile_Central_2_km)", "10 dias", "NO REPRODUCE (Sens 0,19, FA 0,30, p_D 0,20)",
  "diseno que no puede ganar para pluma diaria (la mediana de 30 dias la absorbe); sin mascara de nubes",
  "N = sin pluma; noche encendida = cordillera (sin medir)", "cerrar nacimiento por IR de 2 km tambien en Chillan",
  "s32c_chillan_congelado/INFORME.md:3-6,19-23,42-51,99-108,112-115")

with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(R)
for r in R:
    for v in r.values():
        assert "\u2014" not in v and "\u2013" not in v
print(len(R), "filas escritas en", OUT)
