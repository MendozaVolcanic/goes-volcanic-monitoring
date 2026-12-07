# S37: ¿estuvo Chillán sin pluma en los años que usamos de fondo? Lo que dicen los documentos oficiales (07-12-2026)

Vía "0 sin cómputo" del mapa S35c (§7, fila 2) y supuesto S-3 de la auditoría S33 ("oct-nov 2025 fue tranquilo"). Es
búsqueda de documentos, no una vía satelital: no se leyó GOES. La búsqueda en Wayback la hizo un subagente; lo que
sigue está comprobado contra los archivos que dejó (PDF con `%PDF` y `%%EOF`, ninguno bajo 100 KB) y la serie del
OVDAS se volvió a extraer con `scripts/s37_serie_columna.py`.

## 1. Para geólogo

- **Oct-nov 2025 (el fondo de S23 a S36): sin documento.** Los RAV de Ñuble de 2025 existieron (la página de la región
  guardada el 13-11-2025 enlaza del v1 al v10; el v10, del 06-11-2025, cubre octubre), pero Wayback no guardó ninguno y
  el servidor vivo devuelve una página vacía. En 2025 Chillán no aparece en los RAV de Biobío (seis leídos). El único
  documento de Chillán de 2025 es un REAV del 18-05 (sismo VT de ML 3,1, alerta verde) que no habla de actividad
  superficial. **El supuesto S-3 sigue sin respaldo documental, ni a favor ni en contra.**
- **Oct-nov 2024 (el fondo fuera de muestra de S25b) sí tiene dato, y no estaba "sin pluma".** El gráfico
  multiparamétrico del OVDAS (captura de Wayback del 24-05-2025) trae la serie diaria "altura de columna de gas y/o
  piroclastos". En la ventana de S25b (21-09 al 21-11-2024) hay columna en **12 de 62 días**, de 20 a 140 m sobre el
  cráter (80 m el 28-10, 120 m el 17-11, 140 m el 18-11). Las series de ceniza e incandescencia están vacías: es
  desgasificación visible de baja altura, sin ceniza. De ene a may-2025 hay 8 días con columna, de 20 a 100 m.
- **Qué pesa eso para el infrarrojo de 2 km.** Poco: una columna de gas de 20 a 140 m, sin ceniza, queda dentro del
  píxel del cráter y no tiene absorción de ceniza que baje la diferencia 11 menos 12 µm. La pluma de 2026 es otra cosa
  (1 a 2 km, con ceniza, a diario). La lectura justa es que un volcán en alerta verde **desgasifica a la vista unos
  días al mes**, y que "año tranquilo" quiere decir "sin pluma de ceniza documentada", no "sin pluma". S25b no cambia:
  su resultado (falsa alarma 1,5 % en 2024 contra 4,3 % en 2025) va en el sentido de un fondo limpio, y una
  contaminación del fondo subiría la falsa alarma, no la bajaría.
- **Antes de julio de 2026.** El REAV del 15-06-2026 17:00 sube la alerta de verde a amarilla: "al menos cinco pulsos
  de material piroclástico", hasta 160 m, hacia el SE, y sismicidad de fluidos en alza "desde finales de febrero de
  2026". Es la primera columna con piroclastos documentada de 2026. De ene a jun-2026 no se encontró ningún RAV
  (Wayback no tiene `reportes_LB/2026/`; el sitio nuevo lista desde el 28-10-2026). Para un fondo de ene a jun de 2026
  (vía V1 de S35c) esto pone un límite: después de fines de febrero el sistema ya estaba agitado.

## 2. Documentos

| Documento | Período | Qué dice de Chillán | Archivo (fuera del repo) |
|---|---|---|---|
| Gráfico multiparamétrico OVDAS (HTML Plotly), captura 24-05-2025 | 27-05-2024 a 24-05-2025 | columna de gas y/o piroclastos en 46 días; por mes en `resultados/columna_ovdas_2024_2025.json` | `D:\goes_notas\s37\rnvv_2025_2026\paginas\multiparametrico_20250524.html` |
| REAV 18-05-2025 00:15 | sismo VT ML 3,1 | alerta verde se mantiene; no habla de superficie | `D:\goes_notas\s37\rnvv_2025_2026\REAV_20250518_0015_NevChillan.pdf` |
| RAV Biobío 2025 (v2, v3, v5, v6, v7, v9) | mar a oct 2025 | Chillán no aparece (sólo Antuco, Copahue y Callaqui) | `D:\goes_notas\s37\rnvv_2025_2026\RAV_2025*_Biobio_v*.pdf` |
| REAV 15-06-2026 17:00 | 15-06-2026 | de verde a amarilla; pulsos piroclásticos de hasta 160 m al SE | `D:\goes_notas\s37\rnvv_2025_2026\REAV_NevChillan_20260615_1700-1.pdf` |
| Smithsonian GVP (fuente secundaria) | 2023 a 2026 | sin reporte semanal de Chillán entre ene-2023 y el 11-06-2026 | `D:\goes_notas\s37\rnvv_2025_2026\gvp\` |

Resumen del subagente, listados CDX y capturas: `D:\goes_notas\s37\rnvv_2025_2026\RESUMEN.md`. Los PDF y las páginas
quedan en D: (documentos públicos del SERNAGEOMIN, no van al repo).

## 3. Qué falta y quién lo tiene

- Los RAV de Ñuble de oct-nov 2025 y de ene-jun 2026: los tiene el SERNAGEOMIN (y los registros de cámara del OVDAS).
  Es la vía 2 de S33 §8; sólo Nicolás puede pedirlos.
- La serie multiparamétrica después del 24-05-2025: el sitio nuevo de la RNVV toma sus datos de un servidor que no está
  en Wayback y que el subagente no pudo consultar.
