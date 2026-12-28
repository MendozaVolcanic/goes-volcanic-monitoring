# Guía de revisión del dashboard GOES: qué mirar y cómo interpretarlo

> Para el geólogo de guardia (OVDAS/SERNAGEOMIN). Objetivo: saber **qué revisar**
> en cada vista, **cómo interpretarlo** y **qué NO sobre-leer**. Última actualización:
> 2026-12-26. App: https://mendozavolcanic-goes-volcanic-monitoring.hf.space

## Regla de oro (leer siempre)

- **VOLCAT/SSEC es el número cuantitativo de referencia.** Todo lo etiquetado
  **INDICATIVO** (altura propia, β-ratios) es cross-check, NO reemplaza a VOLCAT.
- **Resolución máxima del sensor:** ceniza/altura = **2 km** (IR de GOES-19, es el
  máximo físico); imagen visible/GeoColor = **0.5 km**. No hay ceniza IR más fina.
- **Ceniza ≠ gas.** Una pluma de SO₂/gas es transparente en 11 µm → NO da altura
  válida. Si el dashboard avisa "señal en 8,4 µm", **no confirma gas**: el suelo seco y la
  nube también la dan. Es gas sólo si nace en el cráter y sigue al viento.

---

## Vista por vista: qué revisar

Son **11 vistas**. Cada una se abre directo con `?vista=<nombre>` y trae su manual en
"📖 Cómo interpretar". Esto es el resumen de guardia.

### 1. 🌎 Vista Operacional: `?vista=operacional`
El último scan, con consulta cada 60 s. Pestañas Nacional, Por Zona Volcánica y Volcán
(los 4 productos a la vez, cualquier volcán, radio de 0,35° a 3°, regla en km).
- **Ash RGB**: **rojo a magenta** = ceniza probable; verde brillante = SO₂; celeste =
  superficie; azul oscuro a negro = cirro; café = nube de hielo espesa. Cirros y nieve
  dan falsos positivos en invierno.
- **SO₂ RGB (JMA)**: el SO₂ en altura sale **naranja** (fondo frío) o **amarillo claro**
  (fondo cálido); el SO₂ bajo, **verde claro**, parecido a la nube baja. **El verde por
  sí solo suele ser nube baja y media.** Fuente: `docs/Quick_Guide_SO2_RGB.pdf`.
- **GeoColor**: color casi real de día; de noche, infrarrojo: el celeste es nube baja y
  las **luces doradas son una capa fija**, no lo que se ve en ese momento. Hay una junto al
  cráter de Villarrica (origen sin confirmar): no la leas como incandescencia.
- De noche, en Ash RGB, el suelo seco tira a gris o rosado: no es nube baja ni ceniza.
- **Señal VOLCAT del volcán** (cabecera de la pestaña Volcán): dice si VOLCAT dibuja un
  objeto que toca un disco de 10 km en torno al cráter. Verde es "sin detección en el
  último cuadro" con el cráter despejado según NOAA, **no "sin pluma"**; con el cráter
  tapado sale gris. También sale gris, con distancia y rumbo, si VOLCAT marca algo entre
  10 y 30 km sin tocar el cráter: no es detección, puede ser nube. Un objeto de más de 2.000 km² puede ser un sistema
  meteorológico.
- **Hot spots del volcán** (misma cabecera): el 0 va en verde sólo si NOAA vio el cráter.
  Con nube sale gris. "FRP no informada" es una detección válida sin potencia publicada.
- **Calor nocturno en el cráter** (misma cabecera): sólo de noche y sobre unos 10 MW.
  "Bajo el límite" no es un volcán frío.
- **Qué revisar:** ¿hay color de ceniza que nace en el cráter y sigue al viento? ¿Lo
  apoya la BTD de la vista Ash + BTD?
- **Qué NO concluir:** ceniza sólo por el rojo, ni calma sólo porque no hay color.

### 2. 🛡 Modo Guardia: `?vista=guardia`
Vista de sala, con seis pestañas:
- **Vigilancia diaria**: las 4 zonas con el mismo producto.
- **Chile (vista nacional)**: el país completo.
- **VOLCAT por zona**: señal VOLCAT de los 44 volcanes y los mapas por zona.
- **Mosaico 5 prioritarios**: cinco volcanes con sus 3 productos.
- **Volcán (4 productos)**: GeoColor, Ash RGB, SO₂ RGB y VOLCAT, para los 8 prioritarios.
- **Loop 2h**: los últimos 12 scans de un volcán.
- **Modo Sala** (botón rojo) proyecta a pantalla completa: la de 4 zonas cambia de lámina
  cada 12 s, la de Chile cada 15 s, el mosaico cada 10 s y la de un volcán queda fija. El
  semáforo mide la imagen más vieja: verde hasta 32 min, ámbar después, rojo desde 45.
- Una **pluma alta aparece corrida hacia el sur** (unos 10 km en Villarrica con el tope a
  10 km): las imágenes no lo corrigen.
- **Qué NO concluir:** el **panel VOLCAT vacío es lo normal** y tampoco descarta una
  pluma chica.

### 3. 🔀 Comparador: `?vista=comparador`
Dos imágenes del **mismo producto**: Antes / Después, 2 Volcanes, Diff Temporal (resta de
dos momentos) y vs Baseline (la misma hora de hace 1 a 21 días).
- **Uso:** ver si algo apareció o se movió desde el cráter.
- **Qué NO concluir:** la resta es de colores, no de kelvin, y también marca nubes que se
  movieron. No compara dos productos; para eso, la pestaña Volcán de Vista Operacional.

### 4. 🚨 Modo Evento: `?vista=evento`
Un volcán en crisis, sólo entre los 8 prioritarios: 3 productos, viento, anillos y tabla de
**hot spots a 50 km, ordenados por distancia al cráter**. No muestra altura VOLCAT. La
marca de inicio queda en la dirección: se conserva al recargar y viaja en el enlace.
- **Qué revisar:** si el FRP (potencia radiativa, MW) sube o baja entre scans.
- **Qué NO concluir:** el FRP no es tasa de ceniza. Una explosión con ceniza fría puede
  dar cero con columna presente.

### 5. 📅 Heatmap actividad: `?vista=heatmap`
Hot spots de los 8 prioritarios: curva de FRP de 48 h y número de scans con detección por
día, en 7 días.
- **Qué NO concluir:** está en **cero casi siempre**. Se enciende con lava expuesta, no
  con ceniza ni gas. Una celda aislada suele ser un incendio o un reflejo del sol.

### 6. 🔁 Replay por fecha: `?vista=replay` (en el menú, "Replay reciente")
Cualquier volcán, en el día y la ventana horaria que elijas, scan por scan. La vista dice
hasta dónde llega el archivo: medido el 15-11-2026, continuo desde el 01-09-2026 más días
sueltos. Si un día no está, lo informa y no muestra otro.

### 7. 📅 Backfill histórico: `?vista=backfill`
Eventos ya armados (hoy Villarrica 7-jun-2026 y Láscar 8-feb-2026), con hot spots y altura
VOLCAT si se guardaron.
- **Qué NO concluir:** no trae altura propia. Los hot spots y la altura faltan si el
  evento se armó sin ellos; no es que no los hubiera.

### 8. 🌡 Ash + BTD (temperaturas K): `?vista=ash`
Cálculo propio en kelvin. En el mapa **BTD, rojo y naranja son negativos (posible ceniza
bajo −1 K); celeste y azul son positivos (nube)**. La pestaña Señal BTD separa débil (−1 a
−0,5 K) y candidato (bajo −1 K).
- **Qué revisar primero:** la hora de la escena; puede ser una guardada.
- **Qué NO concluir:** un candidato no confirma ceniza (cirros y nieve dan lo mismo), y la
  falta de señal no la descarta (plumas espesas, con hielo o de 1 a 2 km). El recuadro
  cuenta píxeles, no dice si hay actividad. En la pestaña Ash/SO2 RGB rojo es ceniza y
  verde agua es SO₂, pero el desierto sale casi del color del SO₂.

### 9. 📏 VOLCAT (altura pluma): `?vista=volcat`
Altura (km sobre el nivel del mar), carga (g/m²), probabilidad (%) y radio (µm) de SSEC.
Dibuja lo que toma por ceniza o polvo, y a veces es nube: revisa si nace en el cráter.
**Filtra por probabilidad sobre 60 %.** Incluye el Loop VOLCAT (2 h a 16 días), los avisos
VAA y la altura propia. Los cuadros llegan 30 a 50 min después del scan.
- **Qué NO concluir:** es una imagen, no el dato numérico certificado, y sólo 3 volcanes
  chilenos tienen sector propio. **Que no haya VAA no dice nada del volcán.**

### 10. 🎞 Loops descargables: `?vista=loops`
Animación de las últimas 1 a 12 h (Chile, zona o volcán) en MP4, GIF o ZIP de imágenes.

### 11. 📈 Series de tiempo: `?vista=series`
Porcentaje de píxeles con el **color** de ceniza, o verdes en SO₂ RGB, en 1 a 24 h. No trae
hot spots ni FRP.
- **Qué NO concluir:** medido sobre los 8 prioritarios **sin actividad** da entre 10 % y
  95 %: mira la **variación**, nunca un umbral. La serie de SO₂ cuenta sobre todo nube baja.

> **Slugs viejos que siguen funcionando** (redirigen solos, no rompen bookmarks):
> `?vista=live` → operacional · `?vista=zonas` → guardia · `?vista=animacion` → loops.

---

## La sección "Altura del tope · propia (INDICATIVO)": cómo leerla

Aparece tras apretar el botón (baja bandas + ACHA + perfil GFS), o sola si hay un hot spot
en el encuadre de la pestaña Volcán. Sólo da altura si los píxeles con firma de ceniza
llegan a 30 km o menos de la cumbre. Muestra **3 métodos
sobre los MISMOS píxeles de ceniza** de un scan:

| KPI | Qué es | Cómo leerlo |
|---|---|---|
| **ACHA NOAA** | Altura de tope de nube de NOAA (L2, Heidinger OE), 2 km | Referencia externa; puede decir "sin retrieval" sobre ceniza fina |
| **BT-matching · cota** | BT(11µm) del tope → perfil GFS T(z) | **Cota inferior**: subestima plumas semitransparentes |
| **Wen-Rose · corregido** | Corrige emisividad con 11/12 µm → tope más frío | **El número propio de referencia**; sube sobre la cota |

**Línea de confianza** (debajo de los KPI): `baja / media` (nunca "alta": es
indicativo) + confirmaciones y avisos:
- **`CO₂ 13.3µm ✓ semitransp.`** → un canal INDEPENDIENTE confirma que la pluma es
  semitransparente ⇒ la corrección Wen-Rose es real (buena señal).
- **`β-ratios ✓ silicato`** → la composición (Pavolonis 2010, canales 8.5/11/12)
  confirma **ceniza silicatada**, no hielo/agua (buena señal). Si dice
  **"β-ratios sugieren 'hielo'/'agua' (no silicato)"** → posible **falso positivo**
  (cirros), desconfiar del tope.
- **Avisos ⚠ (flags)** a vigilar:
  - `tope < 3 km` o `> 12 km`: fuera de la **banda fiable** (Saint 2024) → confianza baja.
  - `régimen opaco+alto`: ceniza gruesa/espesa → el tope es **cota inferior**, puede
    subestimar plumas altas.
  - `Ts de fallback` / `fondo heterogéneo`: el fondo cálido se estimó mal → corrección
    menos confiable.
  - `detección chica (N px)`: pocas muestras → estadístico ruidoso.

**Sesgo conocido a tener en cuenta:** los retrievals IR de altura **subestiman
sistemáticamente ~0.4-0.8 km** (el IR recibe emisión de toda la capa, no solo del
tope). Wen-Rose corrige parte de eso; aun así, trata el número como **piso indicativo**.

**Cuándo confiar más:** los 3 métodos concuerdan (|Δ| ≤ 2.5 km) + CO₂ ✓ + β-ratios ✓
silicato + tope en 3-12 km + varios píxeles. **Cuándo desconfiar:** β dice no-silicato,
tope fuera de 3-12 km, pocos píxeles, o solo SO₂ sin ceniza.

---

## Checklist rápido de guardia

1. ¿Hay color de ceniza (Ash RGB rojo a magenta) que nace en el cráter y sigue al viento?
   ¿Lo apoya la BTD (rojo en su mapa, bajo −1 K)? Una BTD sin señal no lo descarta.
2. Si hay ceniza: ¿qué dice VOLCAT Ash_Height (Probability > 60%)? Ese es el número.
3. Cross-check propio (INDICATIVO): ¿Wen-Rose y ACHA concuerdan? ¿CO₂ y β-ratios
   confirman (semitransp. + silicato)? ¿el tope cae en 3-12 km?
4. ¿Algún flag ⚠ activo? Ajustar la confianza en consecuencia.
5. ¿Hay VAA activo, hot spot o calor nocturno que corrobore? Que falten no descarta nada.
6. Recordar: número cuantitativo = **VOLCAT**; lo propio = respaldo indicativo.

---

## Notas de resolución y límites (para no sobre-vender)

- Ceniza/altura = **2 km** (máximo IR de GOES-19). Un sector VOLCAT de 250 m es una
  grilla más fina, no un dato más fino. Para tener más sectores hay que pedirlos a SSEC (ver `docs/EMAIL_SSEC_sectores_chillan_villarrica.md`: reactivar
  `Villarrica_250_m` + crear Chillán + acceso al dato gridded/NetCDF).
- La altura propia es **INDICATIVA**: método térmico de 2 canales, sin optimal
  estimation ni RTM (eso lo tiene VOLCAT). Detalle técnico: `docs/own_volcat/`.
- **Pendiente (no cableado aún):** árbitro de altura por **cizalla de viento**
  (Fase 3c): se activará como 4º método cuando se valide en un evento real.
