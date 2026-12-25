# S41: qué falta mirar para acercarse a lo que VOLCAT ve en Chillán. Búsqueda, 25-12-2026

Dos búsquedas con subagentes (satélites; sistemas y métodos) y comprobación propia de lo que sostiene la recomendación. No se
midió nada. **COMPROBADO** = página oficial o ficha Crossref abierta por la sesión. **SUBAGENTE** = leído sólo por el subagente.

## 1. Respuesta

No se encontró ningún sistema que detecte solo, desde un geoestacionario, bocanadas de 0,3 a 1 km, ni un texto que diga cómo
nace un evento ASHPLUMEPUFF de VOLCAT. Quedan tres vías sin explorar bien, en este orden:

1. **GOES-19 a 1,6 µm (C05, píxel de 1 km) sobre emisiones ya ubicadas.** Sobre nieve el suelo es oscuro en 1,6 µm y la nube
   clara. S21b y S31f lo probaron con pocos casos y sin poder. Ahora hay 9 emisiones con contorno (PR 178). Riesgos: cúmulos,
   deshielo (la misma deriva estacional que hundió a S41), sombras. **Calcular primero falsa alarma y poder con 2025.**
2. **Polares con 11 y 12 µm más finos que GOES**, como comprobación y no como detector (tabla). Entran sólo como
   investigación: el panel sigue sin polares nuevos.
3. **Popocatépetl con ABI** (Jiménez-Escudero et al., 07-12-2026, doi 10.1186/s13617-026-00176-5; ficha COMPROBADA, coautor
   Nieto-Torres): umbrales por hora del día. Cifras del resumen, SUBAGENTE: 62,8, 66,1 y 92,3 % de las emisiones en 2019, 2023 y
   2024. Falta leer el texto completo y su falsa alarma. S38 dejó otra ficha de Popocatépetl: ver si es el mismo trabajo.

## 2. Satélites

| Satélite | 11 y 12 µm | Estado del dato | Qué falta |
|---|---|---|---|
| FY-3F y FY-3H, MERSI-3 | 10,8 y 12,0 µm a 250 m, ruido 0,30 K | COMPROBADO (nsmc.org.cn/nsmc/en/instrument/MERSI-3.html y OSCAR de la OMM) | si se baja Chile, demora, cuenta |
| MetOp-SG A1, METimage | 10,69 y 12,02 µm a 500 m, ruido 0,05 K; crece a unos 2,5 km en el borde | COMPROBADO (OSCAR, guía de CIRA) | datos originales en EUMETSAT (cuenta) |
| SDGSAT-1, TIS | 30 m | SUBAGENTE, sin verificar | especificación, acceso, revisita |
| Sentinel-3 SLSTR | 1 km | SUBAGENTE | poca ganancia sobre GOES |
| Terra (ASTER, MISR) | | dejó de observar el 01-12-2026, SUBAGENTE | sólo archivo |

**METimage ya se puede mirar sin cuenta** (COMPROBADO el 25-12): SLIDER publica `jpss---southern_hemisphere`, productos `band_vii37`
(10,7) y `band_vii39` (12,0), cada unos 101 min, en mosaico PNG. El zoom más alto que respondió fue 4, unos 0,8 km por
píxel (cálculo propio). No se ubicó Chillán en el mosaico ni se comprobó la hora real de cada pasada.

## 3. Otros trabajos

- Naranjo et al. 2026, doi 10.5194/amt-19-4255-2026 (resumen COMPROBADO): red con 13 variables en SEVIRI, Etna; reconoce 66,0, 48,5
  y 84,1 % de los píxeles en tres eventos, con 7,7, 4,0 y 21,9 % de falsas alarmas. Entrenada sólo con Etna.
- Watine-Guiu et al. 2023, doi 10.1073/pnas.2310797120 (resumen COMPROBADO): fugas de metano con GOES en el infrarrojo cercano,
  cuadro a cuadro.
- GOES-18 de perfil: ya se probó (S21c), no concluyente. No es vía nueva.
- SACS avisa por correo sobre SO2 y ceniza en todo el mundo, sólo ante concentraciones excepcionales (SUBAGENTE).
