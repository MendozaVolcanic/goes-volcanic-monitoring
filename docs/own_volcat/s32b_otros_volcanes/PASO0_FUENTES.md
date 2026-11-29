# S32b, Paso 0: qué volcanes emitieron ceniza entre el 30-10 y el 28-11 de 2026

Leído el 29-11-2026, antes de abrir cualquier dato GOES-19. Ningún volcán se da por activo sin un reporte oficial.

## Resultado por volcán (dentro del disco de GOES-19)

| Volcán | ¿Ceniza en el periodo? | Qué dice la fuente | Altura sobre el cráter | Sector VOLCAT GOES-19 |
|---|---|---|---|---|
| Sabancaya (Perú) | Sí, tenue y pocos días | IGP-CENVUL, reporte diario: ceniza el 01-11 (800 m), 05-11 (300 m, nubes), 18-11 (400 m), 26-11 (200 m), 27-11 (800 m) y 28-11 (400 m); los otros días, sólo gas y vapor de 100 a 800 m. Sin explosiones en todo el periodo (GVP). Última alerta de ceniza del IGP: 01-06-2026. Anomalías térmicas del domo de 1 a 2 MW o menos | 200 a 800 m | Sabancaya_250_m |
| Reventador (Ecuador) | Sí, todos los días | GVP con IG-EPN: 63 a 89 explosiones por día (4 a 11-11); VAAC Washington: aviso los 30 días, ceniza vista en satélite 23 días, hasta FL165 (5,0 km s.n.m.) | hasta 1,5 km | Reventador_250_m |
| Sangay (Ecuador) | Sí, todos los días | GVP con IG-EPN: 3 a 19 explosiones por día; VAAC: aviso los 30 días, visto en satélite 22, hasta FL260 (7,9 km s.n.m.) | hasta 1,5 km (GVP); VAAC hasta 2,6 km | Ecuador_750_m (sin sector propio) |
| Puracé (Colombia) | Sí, casi todos los días | GVP con SGC: 13 a 31 emisiones de ceniza por semana; VAAC: aviso 27 días, visto en satélite sólo 4 (nubes), hasta FL210 | 1 a 2,1 km | Purace_500_m |
| Fuego (Guatemala) | Sí, todos los días | GVP con INSIVUMEH: 1 a 9 explosiones por hora, caída de ceniza en poblados; VAAC: aviso 30 días, visto en satélite 29, hasta FL160 | hasta 1,2 km | Fuego_250_m |
| Santa María, domo Santiaguito (Guatemala) | Sí, casi todos los días | GVP con INSIVUMEH: 0 a 4 explosiones por hora, caída de ceniza; VAAC: aviso 24 días, visto en satélite 17, hasta FL150 | hasta 1 km | Santa_Maria_250_m (cada 5 min, CONUS) |
| Popocatépetl (México) | Sí, algunos días | GVP con CENAPRED: emisiones con ceniza ocasional; VAAC: aviso 16 días, visto en satélite 13, hasta FL220 (6,7 km s.n.m.) | hasta 400 m (GVP) | Popocatepetl_250_m (cada 5 min, CONUS) |
| Telica (Nicaragua) | Poco | VAAC: 02-11 (sólo cámara) y 22-11, hasta 1,2 km s.n.m. | unos 200 m | ninguno |
| Masaya (Nicaragua) | Un día | VAAC: 30-10, cámara, 1,8 km s.n.m. | | ninguno |
| Rincón de la Vieja (Costa Rica) | No | OVSICORI vía GVP: plumas de vapor | | |
| Nevados de Chillán (Chile) | Sí (el caso a reproducir; no entra en esta prueba) | GVP con VAAC Buenos Aires y SERNAGEOMIN | | Chile_Central_2_km |
| Ubinas (Perú) | No | IGP: alerta verde (boletín 02-11) | | Ubinas_250_m |
| Cotopaxi, Nevado del Ruiz, Láscar | Sin reporte de ceniza en el periodo | ausentes de los reportes semanales del GVP | | |
| Kīlauea (EE. UU.) | Tefra de fuentes de lava | GVP; está en el borde del disco y es efusivo: no sirve como caso de ceniza | | |

## Fuentes

| Fuente | Qué se leyó | Enlace |
|---|---|---|
| Smithsonian/USGS Weekly Volcanic Activity Report | semanas del 22-10, 29-10, 05-11, 12-11 y 19-11 de 2026 (archivo por año y semana en la misma página) | https://volcano.si.edu/reports_weekly.cfm |
| GVP, fichas de volcán (coordenadas y cota) | Sabancaya 354006, Reventador 352010, Sangay 352090, Puracé 351060, Fuego 342090, Santa María 342030, Popocatépetl 341090 | https://volcano.si.edu/volcano.cfm?vn=354006 (y el número de cada uno) |
| VAAC Washington (NOAA/OSPO), archivo de avisos | 644 avisos del 29-10 al 29-11 de 8 volcanes; tabla en `resultados/s32b_vaac_washington.csv` y resumen por día en `resultados/s32b_vaac_por_dia.csv` | https://www.ospo.noaa.gov/products/atmosphere/vaac/messages.html y `.../vaac/<VOLCAN>_volcanic_ash_archive.html` |
| IGP, Centro Vulcanológico Nacional (CENVUL) | 32 reportes vulcanológicos diarios del 28-10 al 28-11, boletines de Sabancaya y Ubinas, lista de alertas de ceniza | https://cenvul.igp.gob.pe/productos/reportes-vulcanologicos-diarios , https://cenvul.igp.gob.pe/productos/alertas-vulcanologicas |
| VOLCAT (SSEC/CIMSS), lista de cuadros por sector | sectores con cuadros GOES-19 el 29-11 | https://volcano.ssec.wisc.edu (API `imagery/get_list/json`) |
| VAAC Buenos Aires | no leído: pide verificación de Cloudflare que debe marcar una persona | https://vaac.smn.gob.ar/vaac/buenosaires/productos.php?lang=es |
| IG-EPN, INSIVUMEH, CENAPRED, SGC | no leídos directamente; su información llega aquí citada por el GVP y por el VAAC | https://www.igepn.edu.ec , https://insivumeh.gob.gt , https://www.gob.mx/cenapred , https://www.sgc.gov.co |

Copias locales (fuera del repositorio): reportes del IGP en `D:\goes_notas\s32\s32b\igp_reportes_diarios\`,
avisos del VAAC en `D:\goes_notas\s32\s32b\vaac\washington\`, PNG de VOLCAT en `D:\goes_notas\s32\s32b\volcat\`.
