# S36e: estado (06-12-2026)

- Criterio `criterio.md` empujado antes de bajar datos (`af31951`); scripts en commits aparte hasta `7d598b4`.
- Bajada: `scripts/s36e_bajar.py` a `D:\goes_notas\s36\s36e\crop\`, registro en `D:\goes_notas\s36\s36e\bajar.log`.
  620 pasadas en la lista (516 de día de las tres plataformas, 104 de noche). La grilla de los tres volcanes se guarda en
  enteros de 16 bits (0,26 a 0,44 MB por pasada de día).
- **Disco**: D: oscila alrededor del piso de 6,5 GB por escrituras de otros proyectos (6,2 a 6,7 GB libres entre las
  23:00 y las 23:10 UTC). La bajada revisa el espacio antes de cada archivo y se detiene bajo 6,5 GB; un ciclo la relanza
  cada 3 minutos y salta lo ya bajado. A las 23:10 UTC iban 63 pasadas (16 MB). C: no se usa (decisión de S36).
- **23:40 UTC: detenida por el piso.** D: bajó a 3,0 GB libres (escrituras ajenas). Hay 203 de 620 pasadas (todas de
  día de 2025, unos 55 MB). **Faltan 417**: 63 de día de 2025, 250 de día de 2026 y 104 de noche (unos 0,1 GB). El ciclo
  sigue reintentando cada 3 minutos hasta cerca de las 01:20 UTC; si D: no vuelve sobre 6,5 GB, se relanza con
  `python -I -B scripts/s36e_bajar.py` (salta lo ya bajado). Avisado a S36.
- **07-12, 00:40 UTC: bajada completa** (620 pasadas, 83 MB de recortes). Línea base roja en verde con la enmienda 1
  (la prueba (e) del acimut estaba mal escrita: se evaluó en el nadir). Paso 0 PASA. **Poder: 0,18 a 0,5 K y 0,59 a
  1,0 K: instrumento no vivo por la regla §6, 2026 NO se midió.** Rótulo: SIN PODER (diseño). Informativo: en los dos
  días con verdad fina VIIRS ve frío al S y SE del cráter que no está en Antuco ni es costumbre de 2025 (post hoc).
- **Siguiente (decisión de Nicolás o S36)**: enmienda 2 con una franja de 3 km a lo largo del viento, error de rumbo de
  ±30° en la pluma sintética y remuestreo de 33 días; poder calculado una sola vez antes de abrir los otros 31 días de
  2026. Ver INFORME §6.
- **07-12, S36f**: T1 (sector fijo SSE) no abre 2026 (poder 0,08 a 1 K, línea base (ii) falla); T2 (cuña ±15°, error de rumbo 30°) SIN PODER: Chillán 2026 efecto −0,087 K, p 0,128, controles en cero. Ver INFORME_S36f.md.
