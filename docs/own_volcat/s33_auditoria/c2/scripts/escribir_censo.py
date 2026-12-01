import csv
OUT = r"C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s33-auditoria-1d44bf\docs\own_volcat\s33_auditoria\c3\censo.csv"
COLS = ["id_prueba", "carpeta", "fecha", "pregunta", "meta", "unidad_estadistica", "canales_abi", "resolucion_km",
        "cadencia", "variables_aux", "linea_base", "controles", "verdad", "n_dias_o_eventos", "veredicto",
        "clase_causa_Q4", "supuestos", "cierres_declarados", "evidencia"]
F = []
def f(*a):
    assert len(a) == len(COLS), (a[0], len(a))
    F.append(a)

f("S20b-P1", "s20b_verdad_alta_res", "2026-11-23",
  "La huella fina (Landsat 25-10, Sentinel-2 08-11) deja firma en el pixel GOES-19 que la contiene?",
  "pluma", "corrimientos espaciales de la huella en un cuadro (1.182 y 1.062)", "C14, C15", "2", "1 cuadro (+1 informativo)",
  "ACMF (regla E1), GFS T, DEM, reflectancia Landsat/S2, sombra", "6 dias despejados 2026 (10, 15, 16, 17-10; 02, 04-11)",
  "corrimientos de la huella; dias base de la lista H24 (excluye dias con VOLCAT, REAV o VCB)",
  "huella Landsat 8 y Sentinel-2 (independiente de VOLCAT); VOLCAT solo contexto", "2 eventos",
  "SENAL / SENAL (M1 y M2, los dos eventos)", "ninguna",
  "eps11=0,5 y beta=0,7 capa unica (potencia); dias base sin pluma (MET-01, sesga a cero); altura VAAC/sombra",
  "ninguno",
  "s20b_verdad_alta_res/INFORME.md:6-7,41-46; criterio_2026-11-23.md:83,199-200")
f("S20d-P2", "s20b_verdad_alta_res", "2026-11-23", "La pluma tiene ventana partida negativa a 100 m (Landsat TIRS)?",
  "pluma", "corrimientos de la mascara (2.077)", "ninguno ABI (Landsat B10/B11; ECOSTRESS descriptivo)", "0,1",
  "1 escena", "GFS T, Fmask", "17-10 mismo lugar (control de sitio)",
  "nieve de igual BT10 y cota; contenia pluma no marcada (post hoc)", "mascara de reflectancia Landsat", "1 escena",
  "SIN FIRMA por la regla (artefacto del control, post hoc T2 -1,54 K)", "controles contaminados (pluma en el control)",
  "beta=0,7; mascara de reflectancia marca toda la pluma (falso: 1/3)",
  "leccion: el control no puede estar en el camino de la pluma",
  "s20b_verdad_alta_res/INFORME_S20d_prueba2.md:9-16,57,88-96,149-151")
f("S20c-validas", "s20c_controles_limpios", "2026-11-23",
  "Los controles de H3, H13 y H11/H12 tenian pluma? (BTD de la huella contra pozo limpio y placebo)",
  "pluma (repite pruebas cuyo positivo es VOLCAT)", "dia positivo (permutacion de dias enteros, 2.000 replicas)",
  "C14, C15", "2", "10 min, +-60 min", "ACMF (E1 al 60 %), GFS T (control positivo)",
  "pozo 21-09 a 21-10-2026; placebo 14 dias 22-10 a 21-11-2026",
  "dias no excluidos por H24 (sin VOLCAT, REAV ni VCB)", "positivos = pares VOLCAT de pruebas previas (Q3)",
  "3 a 5 dias positivos", "SIN PODER x3 (p 0,054 a 0,072, todo hacia la ceniza)",
  "pocos dias; controles contaminados (pozo y placebo con pluma)",
  "pozo sep-oct 2026 sin pluma; placebo sin pluma; E1 al 60 % ve nubes",
  "'la contaminacion la imponia la regla'; 'no se puede repetir esa regla con dias limpios'",
  "s20c_controles_limpios/INFORME.md:21-22,32-35,60-61,91-98,148-151")
f("S20c-invalidas", "s20c_controles_limpios", "2026-11-23", "Idem para paso 2, beta73 y VAAC Londres",
  "pluma (positivo VOLCAT)", "dia positivo", "C14, C15", "2", "10 min", "ACMF", "idem S20c-validas", "idem",
  "positivos VOLCAT", "3 dias", "INVALIDA x3 (nulo degenerado)", "pocos dias (nulo degenerado)", "idem",
  "ninguno", "s20c_controles_limpios/INFORME.md:93-96,152-154")
f("S21a1", "s21a1_ventana_partida", "2026-11-24", "Ventana partida a 100 m con control fijado antes (+-45 grados)",
  "pluma", "corrimientos de la mascara (1.985)", "ninguno ABI (Landsat)", "0,1", "1 escena", "GFS T, Fmask, HLS",
  "17-10 y 15-09 (Landsat 9) mismo lugar", "nieve fuera del sector de +-45 grados del eje de la pluma",
  "mascara de reflectancia Landsat", "1 escena (la misma de S20d, confirmatoria)", "FIRMA DE CENIZA", "ninguna",
  "beta=0,7 (medido casi el doble); hielo fino no separable",
  "'las 8 pasadas Landsat 15-09 a 18-11, solo el 25-10 sirve' (STATUS)",
  "s21a1_ventana_partida/INFORME.md:10-15,40-48,75-83")
f("S21a2", "s21a2_prueba1_s2", "2026-11-24", "Repetir la prueba 1 de S20b en Sentinel-2 29-10 y 13-11",
  "pluma", "corrimientos de la huella", "C14, C15", "2", "1 cuadro", "ACMF (E1), GFS, DEM, Sentinel-2",
  "los mismos 6 dias base de S20b", "corrimientos; dias base sin VOLCAT/REAV/VCB",
  "mascara Sentinel-2 (marca borde de nieve en fusion)", "2 pasadas",
  "M1 SIN PODER x2; M2 INVALIDO (29-10) y SIN PODER (13-11)",
  "otra: mascara no transportable (borde de nieve) y pluma dentro del bloque excluido del crater; nube en el cuadro",
  "mascara de S20b transportable; altura VAAC/piloto",
  "'la mascara de S20b no es una regla transportable'",
  "s21a2_prueba1_s2/INFORME_S21a2.md:9-12,36-41,73-82")
f("S21b-P1", "s21b_reflejadas", "2026-11-24", "La franja de Landsat 25-10 cambia la reflectancia GOES (C02, C05, C06)?",
  "pluma", "corrimientos de la huella en toda la ventana", "C02, C05, C06", "0,5 / 1 / 2", "1 cuadro",
  "ACMF, regla de nubes rho05", "3 dias base 15, 16, 17-10-2026", "corrimientos (ventana entera, con nubes)",
  "huella Landsat", "1 evento", "SIN PODER (C02, C05, C06)", "diseno: nulo de toda la ventana contaminado por nubes; pocos dias (3)",
  "dias base sin pluma; modelo de pluma de Landsat al nadir", "ninguno",
  "s21b_reflejadas/INFORME.md:9-12,41-45,56-60")
f("S21b-P2", "s21b_reflejadas", "2026-11-24", "Los pulsos de la tarde del 28-10 (E10 a E12) dejan rasgo en C02/C05?",
  "pluma", "par de cuadros (sector de 30 grados)", "C02, C05", "0,5 / 1", "10 min",
  "ACMF (E1)", "tardes 21-09, 17-10, 04-11-2026", "pares de cuadros de tardes despejadas por E1 (cumbre nublada en 33/39 a 48/52)",
  "pulsos del REAV/OVDAS (H24)", "3 pulsos", "SIN SENAL x3; episodio NO CONCLUYENTE",
  "diseno que no puede ganar (poder 0,03 a 0,05); controles con nubes en la cumbre",
  "E1 indica cumbre despejada (falso); sector de 30 grados capta la franja",
  "'cierra el camino mismo cuadro, otro dia para la tarde, en IR y en reflejado'",
  "s21b_reflejadas/INFORME.md:13-14,102-108,118-122,158-159")
f("S21c-A", "s21c_goes18_estereo", "2026-11-24", "Asoma una columna sobre la cumbre en GOES-18 C02 en los pulsos del 28-10?",
  "pluma", "par de cuadros (nulo 125 pares)", "C02 de GOES-18 y GOES-19", "0,5", "10 min",
  "ACMF (E1), DEM, Sentinel-2 para navegacion", "mismo dia y 21-09, 15, 16, 17-10-2026",
  "cuadros sin pulso (mismo dia con volcan activo y otros dias)", "pulsos REAV/OVDAS", "3 pulsos (+1 informativo)",
  "NO CONCLUYENTE (SIN PODER x3); post hoc con filtro adaptado: nada",
  "diseno: estadistico sin poder (umbral 4 sigma con fondo de toda la ventana)",
  "columna vertical (filtro); explosion visible en el barrido",
  "'la tarde del 28-10 deja columna en C02 del disco completo' cerrado (STATUS)",
  "s21c_goes18_estereo/INFORME.md:10-12,69-76,98-103,110-119")
f("S21c-C", "s21c_goes18_estereo", "2026-11-24", "La franja de Landsat 25-10 se ve en C02 de GOES-18/19?", "pluma",
  "corrimientos", "C02", "0,5", "1 cuadro", "DEM", "ninguna", "corrimientos", "huella Landsat", "1 evento",
  "SIN SENAL (G18 p 0,069; G19 p 0,38)", "pluma bajo la resolucion (1 pixel en G18)", "la franja oscurece la nieve en 0,64 um",
  "ninguno", "s21c_goes18_estereo/INFORME.md:14-15,85-94,146-147")
f("S21c-paso0", "s21c_goes18_estereo", "2026-11-24", "Navegacion de G18 y G19 contra el terreno", "instrumento",
  "correlacion con C02 simulado", "C02", "0,5", "1 cuadro", "DEM, Sentinel-2", "ninguna", "ninguno", "terreno", "4 cuadros",
  "VERIFICADA", "ninguna", "ninguno critico", "'navegacion y geometria del estereo' cerrado (STATUS)",
  "s21c_goes18_estereo/INFORME.md:7-9,48-58")
f("S21e", "s21e_detector_anclado", "2026-11-24", "Detector de un pixel (minimo de 65 a 12 km) ve la verdad fina sin saber donde mirar?",
  "pluma", "cuadro y par de cuadros", "C14, C15", "2", "10 min", "ACMF (E1), DEM",
  "14 dias placebo 2026 (solo 3 con cuadros despejados de manana)", "dias sin REAV, VOLCAT ni VCB (Q3)",
  "huella fina S20b (25-10, 08-11)", "2 eventos", "INVALIDA (falsa alarma 0,33); con los numeros, SIN PODER",
  "pocos dias (3 dias placebo despejados); controles contaminados",
  "placebo sin pluma; E1 indica cumbre despejada", "'la firma de un pixel no sale sola del ruido de 65 pixeles'",
  "s21e_detector_anclado/INFORME.md:12-16,40-41,67-68,109-120")
f("S22a", "s22a_detector_sectores", "2026-11-24", "Detector por 12 tajadas con persistencia llega a lo que VOLCAT mostro?",
  "reproducir VOLCAT (declarado)", "cuadro P de VOLCAT; nulo de 14 dias", "C14, C15", "2", "10 min", "ACMF (E1 informativo), DEM",
  "14 dias placebo 2026 (cualquier cielo)", "dias sin REAV, VOLCAT ni VCB; tardes nubladas (S22b)",
  "clase P de VOLCAT (frames_calor.csv)", "13 episodios, 96 cuadros", "SIN PODER (R 0,375; p 2/15)",
  "controles contaminados (pluma y nubes); pocos dias (2 deciden)",
  "ninguna tajada con sesgo propio (falso: SE); placebo sin pluma; inyeccion aditiva constante",
  "'la lista de 14 placebo como dias sin pluma' cerrada (STATUS)",
  "s22a_detector_sectores/INFORME.md:12-16,47-52,106-109; criterio_2026-11-24.md:8-10,68-82")
f("S22b", "s22b_pluma_vs_nubes", "2026-11-24", "Separar pluma de bordes de nube; confirmar en dias nuevos 22 a 24-11",
  "reproducir VOLCAT", "cuadro", "C14, C15", "2", "10 min", "ACMF (nube dinamica, compuerta), DEM",
  "cuadros N de VOLCAT de 31 dias de 2026", "cuadros sin dibujo de VOLCAT (Q3)", "clase P de VOLCAT",
  "3 dias nuevos sin P", "NO DECIDIBLE (recuerdo); falsa alarma 0 de 200",
  "pocos eventos (VOLCAT no dibujo P en los dias nuevos)",
  "cuadro N de VOLCAT = sin pluma; humedad (foehn) no corregida",
  "leccion: comparar con dias del mismo cielo",
  "s22b_pluma_vs_nubes/INFORME.md:11-14,57-61,70-74,102-105,133")
f("S22c", "s22c_altura_propia", "2026-11-24", "Altura de los pixeles del detector por rumbo contra viento GFS y por Wen-Rose f.eps",
  "pluma (altura)", "cuadro / disparo", "C14, C15", "2", "10 min", "GFS viento 0,25 grados, paralaje, Wen-Rose",
  "6 dias despejados 2026 (para Wen-Rose)", "ninguno", "sombra Sentinel-2 08-11 (4,7 km); VOLCAT y VAAC referencia",
  "1 verdad (+23 y 8 disparos)", "NO SIRVE (FALLA contra la sombra; NO RESTRINGE de tarde)",
  "pocos eventos (1 verdad, en calma); otra: degeneracion paralaje y viento",
  "viento GFS representa la cumbre (falso en calma); columna igual de manana y tarde",
  "'altura por rumbo contra viento GFS de un solo cuadro' y 'Wen-Rose f.eps en el pixel de la verdad' cerrados (STATUS)",
  "s22c_altura_propia/INFORME.md:11-15,34-38,73-78,115-119")
f("S22d", "s22d_fondo_2025", "2026-11-24", "Bajar C14, C15 y ACMF de 21-09 a 21-11-2025", "instrumento", "n/a", "C14, C15",
  "2", "10 min", "ACMF", "oct-nov 2025", "n/a", "n/a", "62 dias", "sin veredicto (bajada)", "n/a",
  "2025 sin pluma (Nicolas)", "ninguno", "s22d_fondo_2025/scripts/s22d_bajar_2025.py; STATUS.md:1819")
f("S23a", "s23_fondo_2025", "2026-11-25", "Detector S22b con base y umbral de oct-nov 2025 llega a VOLCAT?",
  "reproducir VOLCAT", "cuadro P (p25 Poisson binomial por cuadro)", "C14, C15", "2", "10 min", "ACMF, DEM",
  "21-09 a 21-11-2025 (62 dias)", "todo 2025 (ano tranquilo por dicho de Nicolas); N de 2026 cercanos",
  "clase P de VOLCAT", "5 episodios, 30 P evaluados", "PARCIAL (8/30, un dia); SEPARA VOLCAT (debil)",
  "ninguna (PARCIAL); costumbre de nubes de otro ano",
  "2025 sin pluma; nublado de costumbre transportable entre anos (falso)",
  "'S23a con costumbre de 2025' cerrado; leccion: la costumbre se mide en el ano que se mira",
  "s23_fondo_2025/INFORME.md:8-11,52-58; criterio_2026-11-24.md:37-44")
f("S23b-candidata", "s23_fondo_2025", "2026-11-25", "Version post hoc con costumbre de 2026 (congelada para confirmar)",
  "reproducir VOLCAT", "cuadro P", "C14, C15", "2", "10 min", "ACMF, DEM", "2025 (base y umbral) + costumbre 2026",
  "N 2026", "clase P de VOLCAT", "5 dias, 54 P", "candidata post hoc 25/54 (confirmacion fuera de este periodo)",
  "n/a", "2025 sin pluma", "criterio congelado", "s23_fondo_2025/INFORME.md:34-38,69-75")
f("S24-A", "s24_dia14_noche", "2026-11-25", "El 14-11 deja firma en la huella de VOLCAT por bandas de distancia?",
  "reproducir VOLCAT (ubicacion)", "cuadro, percentil q", "C14, C15", "2", "10 min", "ACMF", "2025",
  "control positivo 08-11 (huella VOLCAT en anillo entero)", "huella VOLCAT", "1 dia + control", "INVALIDA (control positivo falla)",
  "diseno (control diluido por el promedio del anillo)", "la huella de VOLCAT marca la pluma", "ninguno",
  "s24_dia14_noche/INFORME.md:32-40,45-55")
f("S24-B", "s24_dia14_noche", "2026-11-25", "La noche de 2026 dispara menos que 2025? Que tienen las noches que disparan en 2025?",
  "pluma (falsa alarma del fondo)", "cuadro nocturno", "C14, C15", "2", "10 min", "ACMF (prob. despejado)", "2025",
  "noches comunes de 2025", "ninguna", "62 noches", "NO EPISODICO (S28b 102: con seleccion simetrica EPISODICO, fragil)",
  "otra: seleccion asimetrica (S28b)", "2025 sin pluma: 'esas noches no son pluma (2025 fue tranquilo)'", "ninguno",
  "s24_dia14_noche/INFORME.md:8-9,22-25,48")
f("S24c", "s24_dia14_noche", "2026-11-25", "Persistencia de rumbo (4 de 6 cuadros en 90 grados) con umbral mas blando",
  "pluma", "cuadro", "C14, C15", "2", "10 min", "ACMF", "2025", "2025 entero como sin pluma", "ninguna", "2025",
  "ABANDONADA (seco 0,056 a 0,165)", "otra: calibracion en 2025 no cumple", "2025 sin pluma",
  "'S24c persistencia de rumbo' cerrado; 'no pruebo percentiles mas bajos'", "s24_dia14_noche/INFORME.md:68-78")
f("S25a", "s25a_crater", "2026-11-25", "La zona de 0 a 4 km (11 pixeles contra si mismos en 2025) alcanza a VOLCAT?",
  "reproducir VOLCAT", "cuadro P (p25 y Fisher por cuadro)", "C14, C15", "2", "10 min", "ACMF (compuerta), DEM",
  "2025, cada pixel a +-90 min; correccion regional >45 km", "N 2026 cercanos (con pluma, declarado)",
  "clase P de VOLCAT", "93 P, 9 dias", "ALCANZA (44/93; 14-11 20/31)",
  "ninguna (S28b 204: por dia no separa P de N)",
  "2025 sin pluma; nieve de cumbre igual entre anos; E1 para la base; inyeccion aditiva",
  "ninguno", "s25a_crater/INFORME.md:8-10,26-36,51-60; criterio_2026-11-25.md:25-28,41-42,103")
f("S25b", "s25b_fondo_2024", "2026-11-25", "El umbral de 2025 aguanta en oct-nov 2024 (GOES-16)?",
  "pluma (falsa alarma fuera de muestra)", "cuadro", "C14, C15", "2", "10 min", "ACMF, DEM",
  "2025 aplicado a 2024", "2024 entero (REAV y alerta verde)", "ninguna", "2 anos",
  "COMPARABLE; AGUANTA (mas estricto); INTERMEDIO", "ninguna",
  "2024 sin pluma (REAV, no camaras); cambio de satelite y ano confundidos",
  "'el umbral de 2025 no infla falsas alarmas en otro ano' (STATUS)",
  "s25b_fondo_2024/INFORME.md:9-12,23-26,56-60,84-87")
f("S26a", "s26a_combinado", "2026-11-25", "Union zona del crater O anillo llega a VOLCAT con falsa alarma <= 5 %?",
  "reproducir VOLCAT", "cuadro P", "C14, C15", "2", "10 min", "ACMF, DEM", "2025", "N 2026 cercanos",
  "clase P de VOLCAT", "93 P, 11 episodios", "ALCANZA (desarrollo) 63/93", "ninguna",
  "2025 sin pluma; inyeccion aditiva no recalculada a p*", "ninguno",
  "s26a_combinado/INFORME.md:8-9,42-48,59-68")
f("S26b", "s26b_noche_crater", "2026-11-25", "El calor del crater explica los disparos nocturnos de la zona?",
  "causa de la falsa alarma", "noche y cuadro dentro de la noche", "C14, C15 (+VRP 3,9 um de la regla validada)", "2", "10 min",
  "VRP nocturno (C07 via vrp_nocturno), ACMF (E1)", "2025", "noches sin calor 2026 y 2025", "ninguna", "41 noches 2026",
  "EL CALOR NO EXPLICA", "ninguna", "emisividades supuestas (barrido); 2025 sin pluma",
  "'calor del crater como causa nocturna' cerrado (STATUS)", "s26b_noche_crater/INFORME.md:8-11,30-41,58-67")
f("S27a-P", "s27a_noche_causa", "2026-11-25", "Los disparos nocturnos siguen al viento (pluma)?", "pluma",
  "cuadro (nulo de 60 corrimientos de dias)", "C14, C15", "2", "10 min", "GFS 1 grado viento, paralaje 4,5 km", "2025",
  "viento de otras noches", "ninguna", "96 cuadros, 21 noches", "SIN PODER (piso 1/61); leido despues PLUMA NO",
  "piso del nulo 1/(n+1)", "la zona corregida por paralaje ve el lado de sotavento (falso: mira al norte)",
  "'no repetir' la prueba de viento igual (STATUS)", "s27a_noche_causa/INFORME.md:21-28,64-68,77-81,90-94")
f("S27a-N", "s27a_noche_causa", "2026-11-25", "Nieve distinta: Antuco y Longavi repiten el salto?", "causa", "cuadro nocturno",
  "C14, C15", "2", "10 min", "GFS T700", "2025", "Antuco y Longavi", "ninguna", "2 cumbres", "NO DECIDIBLE",
  "otra: un control intermedio (Longavi 1,7x)", "cumbres vecinas representan la nieve de Chillan",
  "STATUS:1430 'CONFIRMADO ... ni un salto regional'; STATUS:1439 'no repetir deposito ni nieve'",
  "s27a_noche_causa/INFORME.md:42-47,69-71")
f("S27a-D", "s27a_noche_causa", "2026-11-25", "Deposito de ceniza: piso fijo, toda la noche, tambien de dia?", "causa",
  "noche y pixel", "C14, C15", "2", "10 min", "ACMF (E1), GFS viento (exposicion)", "2025", "ninguno", "ninguna", "31 noches",
  "DEPOSITO NO", "diseno que no puede ganar (D3 pide >=50 % de cuadros con el 21 % ya publicado)",
  "un deposito dispara toda la noche (falso para un corrimiento bajo el umbral)",
  "STATUS:1367 'deposito como causa nocturna (S27a, NO)'; STATUS:1430 'CONFIRMADO no es un deposito'; STATUS:1439",
  "s27a_noche_causa/INFORME.md:35-40,72-75; criterio_2026-11-25.md:108-123,135-136; resultados/s27a_resultado.json (D)")
f("S27b", "s27b_altura_desfase", "2026-11-25", "Altura por la rapidez del pulso del crater al anillo", "pluma (altura)",
  "par pulso-llegada", "C14, C15", "2", "10 min", "GFS viento", "2025 (detector)", "ninguno",
  "sombra Sentinel-2 08-11; VOLCAT referencia", "5 llegadas, 2 con pulso", "NO DECIDIBLE",
  "pocos eventos; otra: la pluma es continua, no pulso", "lo que llega al anillo es lo que salio del crater (falso)",
  "'no reintentar el emparejamiento de disparos' (STATUS)", "s27b_altura_desfase/INFORME.md:9-11,28-36,40-48,63-70")

with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(COLS)
    w.writerows(F)
t = open(OUT, encoding="utf-8").read()
print(len(F), "filas;", "\u2014" in t, "\u2013" in t)
