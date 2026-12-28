# Ficha de Transparencia Algorítmica — Monitoreo Volcánico GOES-19 (dashboard + retrieval de altura de pluma)

**Identificador interno:** SDA-GOES-01   **Versión:** v2.18, 2026-12-28
*(Resolución CPLT N°372; ver `GUIA_MAESTRA_TRANSPARENCIA_ALGORITMICA.md` del workspace)*

> **Qué cambió respecto de la v1.0 (2026-07-01):** ver §"Historial de versiones" al final.
> En resumen: se sacaron de la lista de componentes activos dos módulos que **no están
> cableados a producción**, se incorporaron dos clasificadores que sí corren y no
> figuraban (indicador SO₂ y filtro de hot spots FDCF), se documentó el **disparo
> automático** del retrieval de altura y se explicitaron los límites conocidos,
> incluido el **no-uso aeronáutico**.

## Subítem 1 — Identificación (CPLT 6.5)

- **Canal de consulta/reclamación:** sí — issues del repositorio público
  (github.com/MendozaVolcanic/goes-volcanic-monitoring) y canales institucionales
  SERNAGEOMIN.
- **¿Permite oposición a decisión automatizada?:** No aplica — el sistema NO toma
  decisiones automatizadas sobre personas; produce indicadores geofísicos que un
  geólogo interpreta. La decisión de alerta volcánica es siempre humana.
- **Titularidad:** desarrollo abierto (licencia **Apache-2.0**), uso operacional
  por SERNAGEOMIN/OVDAS (organismo del Estado de Chile).
- **Proveedor:** No aplica (desarrollo propio, código abierto).
- **Más información:** README.md del repositorio + `docs/GUIA_REVISION_DASHBOARD.md`.

## Subítem 2 — Servicios/procedimientos (CPLT 6.6)

- **Servicio/trámite donde se usa:** apoyo a la vigilancia volcánica de la Red
  Nacional de Vigilancia Volcánica (RNVV) — insumo para la evaluación del nivel
  de alerta técnica volcánica.
- **Unidad que lo usa:** OVDAS (Observatorio Volcanológico de los Andes del Sur),
  SERNAGEOMIN.
- **Acto que lo estableció:** sin acto administrativo específico (herramienta de
  apoyo técnico interno; el procedimiento de alerta se rige por la normativa
  general de SERNAGEOMIN).

## Subítem 3 — Especificaciones (CPLT 6.7)

- **Objetivo:** detectar ceniza volcánica y SO₂ en imágenes del satélite GOES-19
  y estimar la altura del tope de la pluma en tiempo casi-real (~13 min), como
  complemento INDICATIVO del producto de referencia (VOLCAT, NOAA/CIMSS), para
  apoyar — nunca reemplazar — la decisión humana de alerta.
- **Funcionamiento/lógica (lenguaje claro):** la ceniza silicatada absorbe la
  radiación infrarroja de forma distinta en 11 y 12 µm ("absorción inversa");
  el sistema detecta esa firma, estima la temperatura del tope de la pluma y la
  convierte a altura buscándola en un perfil vertical de temperatura del modelo
  meteorológico GFS. Métodos encadenados: detección BTD split-window (Prata
  1989), cota por BT-matching, corrección de emisividad de 2 canales (Wen &
  Rose 1994), composición por β-ratios (Pavolonis 2010), árbitro CO₂ 13.3 µm
  con gate de altura, y cruce con el producto ACHA de NOAA. Además, desde
  nov-2026, el sistema lee el último cuadro de VOLCAT (SSEC/CIMSS) y dice por
  volcán si VOLCAT dibuja un objeto que toca el cráter (§A.7): esa detección es
  de SSEC/CIMSS, no nuestra, y no es una alerta del OVDAS.
- **¿Categoriza/perfila individuos?:** **No** (sistema geofísico).
- **Método/modelo:** reglas determinísticas + umbrales físicos publicados +
  inversión radiativa simple (búsqueda en grilla). **Sin machine learning, sin
  caja negra** — todo el código es abierto y auditable.
- **Efecto de las variables principales:** BTD(11−12 µm) < −1 K dispara la
  detección de ceniza; BT(11 µm) y el perfil GFS T(z) fijan la altura; β
  (microfísica, barrido 0.55–0.95) fija el ancho de la banda de incertidumbre;
  BT(8.4−11.2) < −3 K es compatible con SO₂, pero también con suelo seco o nube
  (no confirma gas y no da altura).
- **Categorías de datos:** imágenes satelitales GOES-19 (NOAA, dominio público),
  perfiles meteorológicos GFS (Open-Meteo), productos L2 de NOAA (ACHA, FDCF) y
  CIMSS (VOLCAT). **¿Datos personales?: No. ¿Sensibles?: No.**
- **Datos de entrenamiento/validación/prueba:** No aplica (sin ML). Validación
  física: >200 tests automatizados en CI (round-trips con coeficientes reales del
  sensor) + casos reales documentados (Láscar 27-jun-2026, Popocatépetl
  26-jun-2026, Chillán 27-jun-2026) en `docs/paper/REGISTRO_PAPER.md` §3.
- **Política de privacidad:** No aplica (sin datos personales).
- **Si es caja negra (5.5):** No aplica — código 100% abierto (Apache-2.0).

---

## A. Componentes que clasifican y **están cableados a producción**

Esta lista es la que debe leerse como "lo que el sistema hace hoy". Cada entrada
declara qué decide, con qué umbral, con qué fuente y cuál es su límite conocido.

### A.1 Detección de ceniza (BTD split-window)
- **Archivo:** `src/process/ash_detection.py` (`detect_ash_basic`, umbrales en
  `src/config.py`) y `src/process/ash_rgb.py` (Ash RGB / Ash-SO₂ RGB).
- **Qué decide:** si un píxel es candidato a ceniza silicatada. Esa máscara es la
  que usan los tres cálculos de altura propia (`src/process/scene.py`), la
  cizalla de viento (`src/process/wind_shear_height.py`, no cableada) y el nivel
  de señal de la vista Ash + BTD (`compute_ash_confidence`: 0 sin señal,
  1 débil entre −1 y −0,5 K, 2 candidato bajo −1 K).
- **Umbral:** BTD(11,2 − 12,3 µm) < **−1,0 K** con BT(11,2 µm) > 200 K (Prata 1989).
- **Fuente:** bandas L1b GOES-19 C14/C15 (AWS S3 `noaa-goes19`); C11 (8,4 µm) sólo
  para el indicador SO₂ (§A.2) y los β-ratios, no para la máscara.
- **Cambio de v2.11 (dic-2026): se quitó la prueba tri-espectral.** Hasta v2.10 la
  máscara exigía además (BT8,4 − BT11,2) + (BT12,3 − BT11,2) < 0, o sea 8,4 µm al
  menos 1 K más frío que 11,2 µm. La fórmula estaba desde el primer commit sin
  referencia. El control positivo de S39 (25 erupciones con altura conocida,
  criterio escrito antes de bajar datos, `docs/own_volcat/s39_control_positivo/`)
  mostró que con ella el detector no marcaba **un solo píxel** en ninguna, tampoco
  en las 5 de más de 6 km sobre el cráter: en las plumas 8,4 µm sale igual o más
  tibio que 11,2 µm (mediana +4,4 K en La Soufrière 12-04-2021). La BTD sola vio 3
  de esas 5, con 0 días de falsa alarma en sus controles. Ninguna fuente revisada
  sostiene la prueba quitada: la del ATBD GOES-R VolAsh v3.0 (§3.4.2.4.1, Tabla 5)
  trabaja con β(8,5/11) y β(12/11) contra un cielo claro modelado por píxel y
  acepta ceniza con β(8,5/11) de 0,8 a 10; Piñón Juárez et al. 2024 usa
  BT8,4 − BT10,3 > 0, el signo contrario. Sin RTM de cielo claro la del ATBD no se
  reproduce. La prueba `tests/test_control_positivo_ceniza.py` fija el
  comportamiento con recortes reales de dos de esas erupciones.
- **Límites conocidos:** (1) cirros delgados y nieve dan la misma BTD: un píxel
  candidato no confirma ceniza, se lee junto al Ash RGB, y el proyecto NO deriva
  ninguna métrica automática de "% de ceniza" del color del Ash RGB (ver §B.5).
  La prueba quitada se presentaba como filtro de cirros, pero no hay medida de
  cuántos filtraba. (2) Una pluma opaca o con mucho hielo no da BTD negativa
  (queda cerca de 0): en S39 la BTD sola no vio Láscar 10-12-2022, Fuego
  03-06-2018 ni Sangay 20-09-2020. (3) No ve las plumas diarias de 1 a 2 km de
  Nevados de Chillán (1 de 20 eventos chicos y medianos en S39). (4) No detecta
  gas/SO₂.
- **Cómo se muestra en la vista Ash + BTD** (`dashboard/views/ash_viewer.py`):
  - *Lugar.* La grilla del satélite es curva en lat/lon. Cada píxel se lleva a una
    malla regular de 0,019° con el vecino más cercano, sin interpolar
    (`src/process/malla_latlon.py`); la celda sin píxel a 4,5 km o menos queda vacía.
    Hasta dic-2026 el recorte se estiraba como rectángulo y en "Chile completo" el
    píxel de cada volcán se dibujaba a entre 370 y 620 km de su triángulo.
  - *Hora.* La escena lleva el inicio real de su scan y sus cuatro bandas son del
    mismo scan; si falta una, no se arma (`src/process/pipeline.py`). El botón pide el
    último scan completo. Una escena de más de 30 min no se abre sola.
  - *Texto.* El banner informa cuántos píxeles de la región tienen BTD < −1 K y
    cuántos están a 100 km o menos de un volcán (`resumen_btd`). Nunca va en verde ni
    afirma calma: antes decía "Sin actividad significativa" con hasta 100 píxeles, y
    en el control positivo S39 la erupción con más píxeles tuvo 91, mientras el
    desierto frío del 11-11-2026 09:00 UTC sumó 709 sin erupción. Los 100 km son los
    del control S39 y sirven para mirar el mapa, no son un criterio de detección.
- **Colores** (`src/process/ash_rgb.py`, rangos en `src/config.py`): son una ayuda
  visual, ninguna decisión sale de ellos. El Ash RGB sigue la guía RAMMB/CIRA (rojo =
  12,3 − 10,35 µm; hasta dic-2026 restaba 11,2 µm con ese rango). El Ash/SO₂ RGB sigue
  la receta EUMETSAT (rojo = 12,3 − 11,2; verde = 11,2 − 8,4 µm); hasta dic-2026 tenía
  esos dos signos invertidos y la ceniza salía verde y el SO₂ magenta, al revés de su
  leyenda. `tests/test_ash_btd_colores.py` lo fija con recortes reales de La Soufrière
  2021 (ceniza) y Sierra Negra 2018 (SO₂). El suelo del desierto da casi el mismo
  color que el SO₂ en las dos recetas (§A.2).

### A.2 Indicador de SO₂ — BTD(8,4 − 11,2 µm)
- **Archivo:** `src/process/ash_rgb.py` (`generate_so2_indicator`), invocado
  desde `src/process/pipeline.py`; se muestra en
  `dashboard/views/ash_viewer.py` (panel "SO₂" + conteo de píxeles).
- **Qué decide:** marca cada píxel como con o sin señal compatible con SO₂. No confirma gas.
- **Umbral:** BT(8,4 µm) − BT(11,2 µm) < **−3 K** sugiere SO₂ (el SO₂ absorbe
  fuertemente en 8,4 µm, lo que enfría esa banda respecto de la ventana de
  11,2 µm). El viewer cuenta los píxeles bajo ese umbral y muestra el campo
  continuo con signo invertido (más intenso = diferencia más negativa, no más gas).
- **Fuente:** bandas L1b GOES-19 C11 (8,4 µm) y C14 (11,2 µm).
- **Límites conocidos:**
  - Es un **indicador cualitativo, no una columna de SO₂** (no hay unidades de
    Dobson ni retrieval radiativo): sirve para ver *dónde* y *si*, no *cuánto*.
  - La banda de 8,4 µm también responde a vapor de agua y a la emisividad de la
    superficie; sobre desierto y sobre nubes altas hay falsos positivos. Conteo del
    25-12-2026 (dos scans, recuadros de ±1°, mínimo de 6 píxeles): a las 16:50 UTC el
    umbral se cumplió en 4 de 4 volcanes y en 5 de 6 lugares sin volcán (mar, campo,
    estepa, pampa y desierto; 7.863 de 9.506 píxeles en Atacama); a las 06:30 UTC, en
    2 de 4 y en 3 de 6. **No distingue por sí solo gas de fondo.**
  - El mismo umbral agrega un aviso en la altura propia (§A.4) cuando no hay ceniza:
    `mensaje_sin_ceniza` en `dashboard/views/volcat_viewer.py`. Informa la señal y
    dice que no confirma gas; no es una detección.
  - **No tiene altura asociada**: una pluma de gas sin ceniza es prácticamente
    transparente en 11 µm y ningún retrieval de altura del sistema le aplica
    (ver §B.4).
  - El panel de SO₂ que se ve en la vista de volcán es un producto **externo**
    (RAMMB/SLIDER `jma_so2`), distinto de este indicador propio; los dos
    coexisten y no deben confundirse.
  - La serie de SO₂ de la vista Series (`src/fetch/timeseries.py`) tampoco mide gas:
    cuenta los píxeles **verdes** de ese producto externo, que son sobre todo nube baja
    y media. El SO₂ en altura sale naranja o amarillo claro y no se cuenta. Los rótulos
    lo dicen.

### A.3 Filtro de hot spots FDCF (NOAA L2) + filtro de proximidad a volcán
- **Archivos:** `src/fetch/goes_fdcf.py` (`HOTSPOT_MASK_VALUES`,
  `PERSISTENT_MASK_VALUES`, `HIGH_CONF_MASK`, `extract_hotspots`) y
  `dashboard/map_helpers.py` (`filter_hotspots_near_volcanoes`).
- **Qué decide:** qué píxeles calientes del producto FDCF de NOAA se muestran
  como "hot spot volcánico" en el dashboard — y, desde ago-2026, cuáles
  **disparan automáticamente** el retrieval de altura (ver §A.4).
- **Umbrales / reglas:**
  - Se aceptan las categorías de la variable `Mask` del FDCF
    `HOTSPOT_MASK_VALUES = {10, 11, 12, 13, 14, 15}` (10 = bueno, 11 = saturado,
    12 = contaminado por nube, 13 = probabilidad alta, 14 = media, 15 = baja,
    según `flag_meanings` del NetCDF y el PUG vol. 5) y
    sus gemelas **persistentes** `PERSISTENT_MASK_VALUES = {30, ..., 35}`: el
    mismo fuego, que NOAA ya había visto ahí en los scans previos. Hasta dic-2026
    se descartaban creyendo que eran nube, y son la firma de la lava sostenida
    (Villarrica 24-10-2023: NOAA publicó 50 MW y se mostraba cero). Se rotulan
    "persistente".
  - Una detección **sin potencia informada** también se muestra: NOAA no publica
    FRP para las categorías 12, 15, 32 y 35. Se lee "FRP no informada" y aporta
    cero a las sumas de FRP, pero sí cuenta como detección.
  - Existe un modo restringido `high_conf_only` con
    `HIGH_CONF_MASK = {10, 11, 30, 31}` (30/31 = *processed temporally
    filtered*, que ya pasaron un test de persistencia en scans previos). **Está
    apagado por defecto** en todos los llamadores del dashboard, o sea que la
    vista operacional muestra también las detecciones de baja confianza,
    etiquetadas como tales (`goes_fdcf.CONFIANZA`).
  - Filtro geográfico: se descarta todo foco a más de **30 km**
    (`HOTSPOT_NEAR_KM`) de cualquier volcán del catálogo RNVV, para no
    contaminar la vista con incendios forestales e industria. Los conteos dicen
    su radio al lado del número. Modo Evento y Heatmap usan 50 km. Los mapas
    nacionales dibujan todos los focos del recuadro, que incluye países vecinos,
    y cuentan aparte los cercanos a un volcán.
- **Cuándo un cero se muestra en verde (dic-2026):** sólo si NOAA procesó el
  píxel del cráter en ese scan y no marcó fuego (`Mask` 100). El FDCF no detecta
  fuego bajo una nube ni en los píxeles que no procesa, y en los dos casos la
  lista sale vacía igual que en un cráter despejado y frío. Por volcán
  (`goes_fdcf.clasificar_mask`): 200 a 245 = "cráter con nube según NOAA"; 150 a
  153 (agua, desierto) = "NOAA no procesa este cráter"; el resto = "no lo procesó
  en este scan". Los tres van en gris y sin número. En la vista nacional el cero
  va con cuántos cráteres se vieron. El píxel es el de la **cumbre aparente** (la
  altura del catálogo corre la imagen 1 a 2 píxeles al sur), igual que en §A.8.
  Medido en cinco scans diurnos de nov-dic 2026, sin Nevados de Chillán: de 43
  cráteres, entre 3 y 15 estaban a la vista, 24 a 35 con nube y 4 nunca se
  procesan. La máscara de nube de NOAA puede confundir nieve fría con nube: el
  error va hacia "s/d", no hacia el verde.
- **Fuente:** producto pre-procesado NOAA `ABI-L2-FDCF` (Full Disk, cada 10 min,
  latencia ~6–8 min), leído desde AWS S3 sin credenciales.
- **Límites conocidos:**
  - El algoritmo FDCF de NOAA está **optimizado para incendios forestales**.
    Detecta bien la lava expuesta (erupciones efusivas tipo Villarrica) y **no
    detecta erupciones explosivas con ceniza fría**: la ausencia de hot spot no
    es ausencia de erupción.
  - El filtro de 30 km es un radio fijo: un incendio forestal en el flanco de un
    volcán pasa el filtro y se muestra como hot spot. La discriminación
    incendio/volcán la hace la persona, no el sistema.
  - Con el modo de alta confianza apagado, entran detecciones de probabilidad media y baja (Mask 14/15 y 34/35):
    ganamos sensibilidad a costa de falsos positivos.
  - Cruce con VRP (MODIS/VIIRS) sigue siendo necesario para validar.

### A.4 Retrieval propio de altura de tope + su disparador
- **Archivos:** `src/process/scene.py` (adquisición y guards),
  `src/process/wen_rose_height.py`, `src/process/acha_plume_height.py`,
  `src/process/beta_ratios.py`; vistas
  `dashboard/views/modo_guardia_volcan.py` (decide CUÁNDO se ejecuta) y
  `dashboard/views/volcat_viewer.py` (presenta el número y sus advertencias).
- **Qué decide:** la altura del tope de la pluma de ceniza (km s.n.m.), su banda
  de incertidumbre y su nivel de confianza; y si la detección es silicato,
  hielo o agua (β-ratios).
- **Cuándo se ejecuta (cambio de ago-2026):** NO corre en cada scan. Una escena
  cuesta ~78 MB y ~90 s (bandas L1b C11/C14/C15, medido contra S3 con caché
  frío), así que en la vista de volcán se dispara sólo en dos casos:
  (a) **automáticamente** cuando el producto FDCF de NOAA reporta un *hot spot*
  dentro del encuadre (`modo_guardia_volcan.py`, función `_tira_altura_propia`: `auto = bool(hotspots)`),
  y (b) **a pedido del operador**, con un botón siempre disponible que declara
  el costo antes de gastarlo. Sin hot spot, el aviso dice si NOAA pudo ver el cráter:
  con nube, que no haya foco no descarta calor. Cuando el disparo es automático, la interfaz lo
  dice explícitamente y recuerda que el hot spot marca anomalía térmica en el
  cráter, **no** pluma. La tira de altura está **apagada por defecto**
  (`mostrar_altura=False`) y nunca se enciende en la pared del Modo Sala.
- **Por qué NO hay un disparador por color:** se evaluó y **descartó** usar la
  fracción de rojo del Ash RGB (`_ash_red_fraction_v2`): medida sobre los 8
  volcanes prioritarios sin actividad da 9,9–95,5 % (mediana 76 %), o sea que
  con cualquier umbral absoluto dispara siempre o nunca.
- **Lo que se muestra junto al número (dic-2026):** la página VOLCAT y la tira de la
  grilla usan el mismo bloque (`render_topes`): topes de los tres métodos, banda,
  píxeles y km² con firma de ceniza, cima del volcán, confianza, avisos, edad del
  perfil GFS y la palabra INDICATIVO. Antes la tira, que es la vista de turno,
  omitía píxeles, banda, confianza y avisos. Sin máscara, las dos dicen que la falta
  de firma no quiere decir que no haya pluma. Si todos los topes quedan bajo la cima,
  se dice que es imposible para una pluma del cráter, que no se use el número y que
  no descarta una pluma; ya no se atribuye a gas.

### A.5 Dónde viven los guards de adquisición
Los retrievals de altura comparten `src/process/scene.py` (`acquire_ash_scene`).
Ahí —y sólo ahí— se decide *no reportar*: banda ausente, bbox fuera del disco,
bandas de scans distintos (misregistro), falta de perfil GFS, perfil a más de
`MAX_PROFILE_AGE_H` (3 h) del scan o con hora ilegible, y perfil sin tropopausa
(v2.4). Hasta la ola 2 del
audit ago-2026 ese bloque estaba duplicado en tres módulos, con el riesgo de que
un fix a un guard se aplicara sólo a uno. Desde dic-2026 también viven ahí: un
error de red de S3 (503, corte), que se informa como "sin dato" y ya no como una
excepción en pantalla, y el **recorte al encuadre**: la ventana que se baja es el
rectángulo de la grilla del satélite que contiene el encuadre y sobra entre 12 y
28 % alrededor; la máscara y el conteo de 8,4 µm usan sólo los píxeles de adentro.
La **regla de contacto**
(`objeto_del_volcan`): sólo dan altura los grupos de píxeles con firma que llegan
a 30 km o menos de la cumbre; el resto se informa en pantalla con su área y su
distancia, porque puede ser una pluma ya separada del cráter. Medida con criterio
escrito antes (`docs/own_volcat/s43c_minimo_altura/`), en 96 scans de un año por 43
volcanes, encuadre de ±1°: las falsas alturas bajan de 13,2 a 2,9 % (con ±0,35°, de
3,7 a 2,9 %), y 12 de las 15 erupciones con algún píxel conservan altura, incluidas
las cuatro que la BTD ve bien. No hay área mínima: un solo píxel (4,8 a 7,5 km²)
sigue dando altura, con confianza "muy baja".
Cualquier cambio a un criterio de
degradación va en `scene.py` y en esta ficha, mismo commit.

### A.6 Tope de desfase del gránulo S3 (sep-2026)
- **Archivos:** `src/fetch/granule_select.py` (`SCAN_MAX_GAP_S`,
  `nearest_granule_key(..., max_gap_s)`), aplicado en
  `goes_s3.download_band_at`, `goes_fdcf.fetch_hotspots_at_time` (y su alias
  `frp_timeline.fetch_scan_sliced`) y `goes_acha.fetch_acha_height_at`. Desde v2.14,
  también en el GeoColor de 0,5 km y en la regeneración de fechas viejas.
- **Qué decide:** si el gránulo más cercano al instante pedido está lo bastante
  cerca para usarse como *el scan de ese instante*. Si su inicio de scan dista
  más de **30 min**, el sistema lo trata como **no verificable** (sin banda, sin
  hot spots verificados, sin ACHA) en vez de entregarlo con la hora pedida.
- **Por qué existe:** los productos ABI se buscan en la unión de tres carpetas
  horarias. Ante un hueco de datos NOAA, el "más cercano" podía estar a ~60 min
  y se mostraba como vigente: una escena o una altura de otro momento con la
  hora equivocada, o hot spots de backfill guardados bajo otra etiqueta.
- **Por qué 30 min (medido, no supuesto):** en NRT se pide `dt = ahora`, y el
  scan más nuevo empieza hasta cadencia + latencia antes. Medición del
  13-sep-2026 sobre 24 h del bucket `noaa-goes19` (LastModified menos inicio de
  scan): L1b C14 máx 10,1 min, FDCF 10,8, ACHA 12,4, LVTPF 13,1; cadencia fija
  de 10 min. El desfase normal llega a ~23 min y el tope deja ~7 min de margen:
  un tope más estricto convertiría latencia normal en "sin dato", que es un
  negativo silencioso. En uso histórico el desfase normal es de 0 a 5 min.
- **Límites conocidos:** si NOAA aumenta su latencia más de ~7 min sobre lo
  medido, la vista NRT empezaría a reportar "sin dato" con el scan publicado; el
  warning de `granule_select` registra el desfase para detectarlo. En backfill
  el tope es laxo (tolera un hueco de un par de scans). **LVTPF no lleva tope**
  (decisión pendiente, comentada en `goes_lvtp.py`): no está cableado al
  dashboard y un perfil clear-sky a 40 min puede seguir siendo útil.

### A.7 Señal por volcán: "VOLCAT detecta un objeto anclado al cráter" (nov-2026)
- **Archivos:** `src/process/volcat_deteccion.py` (`georef_pixel`,
  `leer_objeto_anclado`, `evaluar_senal`), `src/process/volcat_colorbar.py`
  (`clasificar_mapa`, `volcat_object_heights`, `anchored_object`),
  `dashboard/volcat_senal.py` (lectura cacheada por cuadro),
  `dashboard/map_helpers.py` (`estado_volcat`, `AVISO_VOLCAT_FUENTE`). Se ve en
  la cabecera de la grilla de volcán (Modo Guardia pestaña Volcán y Vista
  Operacional pestaña Volcán) y en el resumen de los 44 volcanes de la pestaña
  "VOLCAT por zona" del Modo Guardia. En la pared del
  Modo Sala las dos láminas VOLCAT llevan una franja con el conteo por estado,
  los volcanes detectados y el aviso de fuente (`_resumen_volcat_html`). Es verde
  sólo si los 44 están sin detección y NOAA vio despejados sus cráteres; un resumen de más de 10 min se muestra
  como "sin dato reciente".
- **Por qué existe:** nuestro detector split-window (§A.1) no ve las plumas
  débiles de Nevados de Chillán de octubre y noviembre de 2026, que VOLCAT sí
  dibuja y que el OVDAS confirmó como ceniza; reproducir VOLCAT no es posible
  (umbrales por volcán y aprendizaje automático no públicos,
  `docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md`). Decisión del 19-11-2026:
  usar VOLCAT como capa de detección.
- **Qué decide:** nada por sí sola. Pone a cada volcán en uno de cinco estados
  según lo que VOLCAT dibujó en el **último cuadro publicado** del sector que
  le corresponde (`resolve_volcat_sector`):
  - **detecta**: objeto que toca un disco de 10 km alrededor del cráter, no
    manto, de **12 km² o más** (3 píxeles IR de 2 km, el mismo mínimo que fija
    un tope, §C) y de **2.000 km² o menos**;
  - **extenso**: objeto anclado de más de 2.000 km² o manto de más del 5 % del
    sector. Puede ser un sistema meteorológico o la nube de una erupción
    grande: se muestra aparte y se pide revisar el loop, no se descarta;
  - **sin detección**: cuadro de menos de 120 min sin objeto anclado (o con uno
    de menos de 12 km²). Es el estado normal y el único en verde, y sólo si NOAA vio
    el cráter despejado (§A.3); con nube, sin procesar o sin consulta va en gris.
    También va en gris, con distancia y rumbo, si VOLCAT dibuja un objeto de 12 a
    2.000 km² a 30 km o menos sin tocar el disco de 10 km (`objeto_cercano`). No
    cambia el estado ni cuenta como detección;
  - **atrasado**: sin objeto, pero el cuadro tiene 120 min o más;
  - **no disponible**: SSEC no respondió, no publicó, el PNG no bajó o no se
    pudo leer, el volcán cae fuera del sector, o 12 km² o más del disco del
    cráter están en **negro puro**: es el color de la barra de SSEC para 18 a
    20 km y este lector no lo distingue del fondo IR, así que antes salía como
    "sin detección". Medido el 25-12-2026 en 192 cuadros de 6 sectores (8 días,
    uno cada 6 h, 1.376 lecturas de cráter sin erupción): ninguna tenía negro
    puro sobre 30 % del disco. En gris, nunca verde.
- **Umbrales nuestros y su porqué:**
  - **2.000 km² (objeto extenso):** la pluma anclada más grande de Chillán en
    2.181 cuadros del 01 al 16-11 midió ~270 km²; las de los sectores de 250 m
    llegan al 1,7 % del sector (~950 km²); los mantos de esos sectores van
    desde ~6.700 km² y el sistema del 16-11 sobre Chillán midió ~126.000 km².
  - **Unión de pedazos a 6 km (3 píxeles IR):** un sistema grande sale roto al
    leer el PNG (el bloque de 18 a 20 km de la barra es negro, como el suelo
    caliente en el IR) y un pedazo anclado se leía como pluma. Criterio escrito
    antes de medir (carpeta de notas de la sesión, 19-11-2026), contra 100
    cuadros de pulsos de Chillán (08, 10, 11 y 14-11), 22 del sistema del 16-11
    y 108 lecturas de volcanes del norte con un sistema de 16 a 18 km el
    19-11: sin unión, 4 cuadros del 16-11 y 13 lecturas del norte salían como
    detección; con 2 km quedaban 2 (Taapaca, un pedazo de 3 a 4 píxeles a 3
    píxeles del sistema); con 6 km, ninguna, y los pulsos de Chillán siguen
    todos como detección (el mayor, 247 km²).
  - **30 km (nota de objeto cercano):** el radio más chico de los medidos (15, 20, 30
    y 40 km) que alcanza los dos objetos que el 27-12-2026 se alejaron de Chillán, sin
    confirmar como pluma. No se amplió el disco de detección: en 55 días y 19 volcanes
    de control, pasar de 10 a 30 km sube los avisos de 0,96 a 3,16 % de los
    volcán-días (`docs/own_volcat/s46_radio_volcat/`). La nota sale en 2,6 % de ellos.
  - **120 min (atrasado):** el mismo límite de `alerta_edad` para VOLCAT; SSEC
    publica con 30 a 50 min de atraso por diseño.
- **Georreferencia:** CE lineal (segundos de arco por píxel) y estereográfica
  polar para Chile_South_2_km (9 volcanes de Huequi a Hudson). Comprobada de nuevo
  el 25-12-2026 contra la capa de volcanes de SSEC: los 41 volcanes de los sectores
  regionales caen a 2,2 píxeles o menos de esa capa. La comprobación del 19-11-2026
  decía lo mismo de los 44 y estaba equivocada en dos, porque la capa trae también los
  nombres escritos: Corcovado, 58 km al este de su cumbre, caía sobre las letras, y
  Tatara-San Pedro estaba a 7,6 píxeles. Las dos coordenadas se corrigieron y ahora
  `tests/test_catalogo_referencia.py` compara los 44 con las fichas de la RNVV y con el
  Smithsonian.
- **Costo:** cero descargas extra; lee el mismo PNG que ya baja el panel VOLCAT
  y lo clasifica una vez por cuadro y sector. Los 6 sectores se consultan en
  paralelo.
- **Límites conocidos:** la detección es de SSEC/CIMSS, experimental en GOES-19
  y **no validada por nosotros**; en VIIRS el método vigente tiene una tasa de
  falsas alarmas de 0,75 según los informes JPSS de 2026, y no hay cifra para
  GOES. 40 de 43 volcanes caen en sectores regionales de 2 km, donde VOLCAT
  pierde plumas chicas. VOLCAT también dibuja objetos que no son volcánicos: el
  19-11-2026, de 10:00 a 13:30 UTC, pintó sobre el Altiplano y Atacama un
  sistema de 16 a 18 km sin erupción; con la unión de 6 km los volcanes del
  norte que toca quedan en "extenso", no en "detecta", pero un objeto chico
  y aislado que VOLCAT pinte cerca de un cráter sí saldría como detección.
  Sin corrección de
  paralaje (§C); un pulso ya desprendido a más de 10 km del cráter no se
  atribuye: hasta 30 km sale la nota gris, más lejos no se dice nada. Un sistema de más de
  2.000 km² que pasa cerca sin tocar el disco tampoco da nota. Un criterio temporal (el objeto tiene que existir anclado antes de
  crecer) atraparía mejor los sistemas que pasan por encima, pero pide varios
  cuadros por ciclo y queda como mejora posible.

### A.8 Indicador nocturno de calor en el cráter (VRP a 3,9 µm, nov-2026)
- **Archivos:** `src/process/vrp_nocturno.py` (la regla validada, sin cambios desde
  v2.9), `src/process/calor_nocturno.py` (agrupa la serie por noche y aplica la
  regla), `scripts/build_calor_nocturno.py` + workflow `calor_nocturno.yml` (la
  serie `data/calor_nocturno.json`), `dashboard/calor_nocturno.py` (lectura y
  HTML), `dashboard/map_helpers.estado_calor_nocturno` (color y texto). Se ve en
  la cabecera de la grilla de volcán, debajo de la señal VOLCAT, en la pestaña
  Volcán del Modo Guardia y en la de Vista Operacional. **No** está en la pared
  del Modo Sala (decisión de Nicolás, 23-11-2026: primero lo lee el turno).
- **Qué se muestra:** de noche, la noche en curso si ya tiene 4 cuadros
  nocturnos; si no, y de día, la última noche terminada. El texto dice cuál es,
  cuántos cuadros visibles pasaron 10 MW, la potencia máxima, cuántos cuadros
  faltan en la serie y hasta qué hora llega la serie, con el aviso "atrasada"
  si va más de 30 min detrás del último scan que NOAA ya publicó (scan de :00 o
  :30 de hace 15 min o más).
- **Serie:** el workflow pide correr cada 10 min (GitHub lo corre cada 3 a 10 h, medido
  entre el 19 y el 26-12-2026), con grupo de concurrency propio
  (`calor-nocturno`), y baja C07 y C14 de ABI L1b RadF sólo en las ventanas de
  25 × 25 píxeles de los 44 volcanes (lectura por rebanada, sin bajar el disco
  entero). Guarda una fila por cuadro y por volcán de noche, para la última
  noche terminada, sus 7 previas (las que pide la referencia de cielo
  despejado) y la que esté en curso. Rellena huecos del más nuevo al más viejo
  con presupuesto por corrida (`--gap-fill`), porque GitHub atrasa los cron.
  La serie anota dónde midió cada volcán (`sitios`): si su coordenada o su cota
  cambian en el catálogo y eso mueve los píxeles, sus cuadros viejos se descartan y el
  volcán queda "sin dato" hasta juntar una referencia nueva (v2.14).
  **Un cuadro que falta es un hueco, nunca un cero**: una lectura fallida se
  reintenta en la corrida siguiente y un gránulo que NOAA no publicó en 2 h se
  anota en `sin_granulo`.
- **Supuesto de cadencia:** se evalúan los cuadros de :00 y :30, la cadencia con
  que se validó la regla. Con los de 10 min los mínimos de la regla (2 cuadros
  sobre 10 MW, 4 visibles, 10 para la referencia) se cumplirían tres veces más
  rápido y eso no está medido (INFORME §3). Pasar a 10 min exige revalidar.
- **Comprobación de que la regla no cambió al cablearla:** la función que usa
  el dashboard reconstruye las 744 noches por volcán de la validación desde sus
  cuadros, con el mismo estado y el mismo número de cuadros visibles
  (`tests/test_calor_nocturno.py`).

**Qué decide.** Por volcán y por noche, uno de cuatro estados: `encendido`
(material incandescente con más de ~10 MW), `bajo_limite` (cráter visible sin
calor sobre ~10 MW), `sin_dato` (nube sobre el cráter, sin referencia o con
menos de 4 cuadros visibles) y `de_dia` (no se evalúa). Es contexto térmico para
el turno; no es una alerta del OVDAS ni detecta explosiones o ceniza.

**Cómo.** A 3,9 µm un material incandescente que ocupa una fracción mínima del
píxel de 2 km sube mucho la temperatura de brillo y casi nada a 11 µm. En la zona
del cráter (6 km alrededor de la cumbre aparente, corregida por paralaje con la
altura del catálogo) se buscan píxeles cuya BT7 − BT14 supera la del anillo de 8 a
14 km en máx(2 K, 3 desviaciones robustas); su exceso de radiancia contra un fondo
coherente (Planck7 de la BT14 del propio píxel más la diferencia típica del
anillo) se convierte en MW con el método del infrarrojo medio (Wooster y otros
2003, coeficientes Planck del propio NetCDF). La noche se enciende si al menos 2
cuadros con el cráter visible, y al menos el 25 % de ellos, pasan 10 MW. Un cuadro
es visible si la BT14 del cráter está a menos de 4 K del cielo despejado de las 7
noches previas.

**Validación (PR 87, `docs/own_volcat/vrp_nocturno/INFORME.md`).** Criterio
subido antes de medir; verdad independiente: MIROVA (MODIS/VIIRS) publicado por
VRP Chile. Detección 5 de 6 noches con MIROVA ≥ 10 MW en Nevados de Chillán (IC 95
% de 44 a 97 %); falsa alarma 0 de 144 noches en siete cumbres sin actividad de
−18° a −46°; 0 de 19 noches antes del encendido de Chillán; retardo de una noche.
Por pasada, la VRP de ABI es 0,86 veces la de MIROVA (mediana) y se ordena igual
(Spearman 0,70). El FDCF de NOAA no marcó fuego en ninguna de esas noches.

**Límites.**
- **No ve bajo ~5 a 10 MW.** Láscar, Villarrica, Isluga y los otros siete volcanes
  con actividad térmica débil quedan siempre en `bajo_limite`. Por eso
  `bajo_limite` **no es verde** y su texto dice que no descarta actividad débil.
- **Sólo de noche** (cenit solar ≥ 90°): de día el 3,9 µm suma sol reflejado.
- **La nube deja la noche sin dato** (Chillán: 17 de 52 noches de la validación).
  `sin_dato` es gris y nunca se lee como calma.
- Validado en un solo volcán chileno sobre el límite y con 6 noches positivas: la
  sensibilidad tiene intervalo ancho. Sin corrección atmosférica.
- Tras una nevada que enfríe la cumbre más de 4 K, la referencia de cielo
  despejado tarda hasta 7 noches en ajustarse y el cráter puede quedar `sin_dato`
  aunque esté despejado (error conservador).
- **Un hueco largo de la serie deja la noche sin dato** aunque el cráter haya
  estado despejado: el cron de GitHub corre cada 2 a 12 h en este repo y el
  relleno de huecos tarda varias corridas en ponerse al día.

---

## B. Límites, sesgos y usos excluidos

Un SDA debe declarar su frontera. Estos son los límites verificados del sistema.

### B.1 Resolución espacial: 2 km es el techo físico
El infrarrojo del ABI (GOES-19) tiene **2 km/píxel en el nadir**, y peor en Chile
por el ángulo de vista oblicuo. Todos los productos de ceniza, SO₂ y altura
heredan esa resolución. Los sectores VOLCAT rotulados **"250 m" o "500 m" son la
grilla del ráster de salida, NO la resolución nativa del dato**: el remuestreo no
crea información. Una resolución realmente sub-kilométrica sólo la dan sensores
polares (VIIRS 375 m), con ~2 pasadas diarias en vez de una cada 10 minutos.

### B.2 Sesgo IR sistemático de −0,4 a −0,8 km
Los retrievals IR de altura **subestiman** el tope entre 0,4 y 0,8 km
(documentado en la auditoría jul-2026 y en la guía de turno). El número que se
muestra es una cota inferior en promedio, no un valor centrado.
*Brecha conocida (audit ago-2026 §3.5): este sesgo está documentado en la guía,
pero todavía no se muestra en la pantalla donde aparece el número.*

### B.3 Banda fiable de altura: 3–12 km
Fuera de ese rango la confianza se degrada automáticamente. Bajo ~3 km la pluma
se confunde con la superficie y con nubes bajas; sobre ~12 km el perfil GFS y el
guard de tropopausa dominan el resultado. Toda altura propia se etiqueta
**INDICATIVO**, con banda de incertidumbre y con un nivel de confianza que
**nunca es "alta"**; el producto cuantitativo de referencia sigue siendo VOLCAT.

### B.4 No hay altura válida sobre plumas de SO₂ / gas sin ceniza
Una pluma de gas es prácticamente **transparente en 11 µm**: el satélite ve a
través de ella y mide la superficie. Los tres métodos devuelven entonces topes
bajo la cota del volcán. Eso significa "no se encontró ceniza IR-opaca", no
"la pluma es baja". Validado contra Chillán, 27-jun-2026.

### B.5 La ceniza ópticamente gruesa puede etiquetarse "hielo" (limitación abierta)
Hallazgo confirmado en la auditoría del 30-ago-2026 sobre
`src/process/beta_ratios.py` (`classify_composition`). Cuando la pluma es **ópticamente gruesa** (cerca
del cráter, temprano en la erupción: el caso peligroso) la emisividad satura y
β → 1, que es la firma del hielo. Reproducido con los coeficientes Planck reales:
con `t11 = 0,001`, β(12,11) = 0,896 → etiqueta `hielo`, `is_ash = False`. Y esa
etiqueta es la que enciende en el panel el aviso de *posible falso positivo de
ceniza*. El efecto operativo es una **asimetría de consecuencias invertida**: el
sistema pide desconfiar justo cuando la detección es más real. La auditoría
verificó además que el disparador dominante no es β(12,11) sino **β(8,5;11)**:
como el test tri-espectral exigía que 8,4 µm estuviera más frío que 11,2 µm, *todo*
píxel que entraba por la máscara tenía β₈₅ > 1, así que el aviso de "no silicato"
podía saltar incluso con plumas semitransparentes bien modeladas. Esa prueba se
quitó en v2.11 (§A.1), así que la máscara ya no impone β₈₅ > 1; no se ha vuelto a
medir con qué frecuencia salta el aviso ahora. El problema de la pluma gruesa con
β → 1 sigue igual. Los β-ratios de
Pavolonis discriminan composición en el régimen **semitransparente**; usarlos
fuera de él sin un guard de opacidad les pide algo que no pueden dar.
**Estado: limitación conocida, sin corregir a la fecha de esta versión.** Desde
v2.14 el propio aviso dice que una pluma opaca da lo mismo aunque sea ceniza y que
no la descarta. Un guard de opacidad exige un umbral que todavía no se ha medido.

### B.6 Otras cosas que el retrieval sabe y todavía no muestra (audit ago-2026 §3.4)
- *(Resuelto en dic-2026.)* El tope no conocía la cumbre: ahora la app la pasa al
  cálculo y un tope a más de 0,8 km bajo ella lleva el aviso "tope bajo la
  cumbre". Se marca, no se corrige el número.
- *(Resuelto.)* El **desfase temporal del perfil GFS** se muestra junto al tope.
- *(Resuelto en v2.14.)* `solar_elevation`, que decide día o noche en el GeoColor de
  0,5 km con umbral de 5°, no aplicaba la ecuación del tiempo y erraba hasta 4,0°. Ahora
  usa la fórmula de la NOAA: error máximo 0,46° en un año y tres latitudes de Chile.
- Los indicadores de calidad por píxel (`DQF`) de las bandas L1b no se leen: un píxel
  que NOAA marca como dudoso entra igual al cálculo. Sin medir cuántos son.

### B.7 Uso EXCLUIDO: alerta aeronáutica / flight levels
**Este sistema no sirve para decidir niveles de vuelo ni para emitir avisos
aeronáuticos.** Su altura es INDICATIVA, con banda fiable 3–12 km, sesgo negativo
conocido y sin corrección de parallax cableada (§C.1). La autoridad para avisos de
ceniza a la aviación es el **VAAC Buenos Aires**; el producto cuantitativo de
referencia es **VOLCAT (NOAA/CIMSS)**. Cualquier documentación interna que sugiera
lo contrario debe corregirse.

### B.8 Riesgos latentes registrados (verificados como seguros HOY)
Dos hallazgos que la verificación adversarial del 30-ago-2026 **refutó como bug**
pero que dependen de una condición del entorno, y por eso quedan registrados:

1. **Guard de tropopausa** — `src/process/wen_rose_height.py` (comentario en
   `_revert_unreliable`): si `_tropopause` devolviera `None`, el
   umbral pasa a `+inf` y el guard de *runaway* se apaga entero. Se refutó porque
   el **único proveedor de perfil cableado es Open-Meteo** (`scene.acquire_ash_scene`)
   y su API no devuelve nulls: verificado sobre Láscar, 72 h × 19 niveles, 0 nulls
   en T y Z, incluidos los nueve niveles 400–70 hPa necesarios. El modo de falla
   realista (perfil caído entero) ya lo corta el guard "sin perfil GFS".
   **Condición de seguridad: un solo proveedor de perfil. El día que se cablee
   LVTP, GRIB o cualquier otro, revisar este guard ANTES de conectarlo.**
   *(v2.4: revisado al abrir `profile_fn` para el GFS archivado. La escena ahora
   rechaza todo perfil sin tropopausa, sea cual sea su proveedor, así que esta
   condición ya no depende de que Open-Meteo no traiga nulls.)*
2. **`well_constrained` no mide la calidad del ajuste** — mide el ancho del mínimo
   de residuo, no su valor. Se refutó porque `_revert_unreliable` neutraliza los
   casos malos (la altura clampa en la tropopausa, `reliable` pasa a `False` y el
   resultado vuelve a la cota BT-matching), y porque `well_constrained` **no sale
   del módulo**. Un barrido β_true 0,45–1,00 × t11 0,15–0,9 no produjo ningún tope
   alto espurio marcado como confiable. **Condición de seguridad: `well_constrained`
   se consume siempre a través de `_revert_unreliable`. Si algún consumidor futuro
   lo lee directo, el guard deja de existir.**

### B.9 Loop VOLCAT: visualización, y cómo muestra el cuadro faltante (nov-2026)
- **Archivos:** `src/fetch/volcat_api.py` (`volcat_ventana`,
  `seleccionar_ventana`, `huecos_en_ventana`), `dashboard/volcat_loop.py`
  (armado del GIF/MP4) y `dashboard/views/volcat_viewer.py`
  (`_render_volcat_loop`, `_figura_medicion`; página 📏 VOLCAT, modos Volcán
  y Zona).
- **Qué decide:** nada. Anima los cuadros del producto VOLCAT de SSEC/CIMSS de
  las últimas 2 h a 16 días alrededor de un volcán. No mide ni clasifica la
  pluma.
- **Ventanas de días (16-11-2026):** desde 1 día se toma un cuadro real por
  paso (`submuestrear`: 30 min en 1 día, 60 min desde 3 días), el más
  cercano a cada punto de la grilla a menos de medio paso, sin repetir uno y
  con su propia hora. Un punto sin cuadro cerca es faltante y se lista; el
  aviso de salto se mide contra el paso, no contra los 10 min nativos.
- **Reglas de presentación:**
  - Un cuadro que SSEC **no publicó** (hueco en su lista) o que **no se pudo
    bajar** no se rellena con el anterior: el loop salta y el cuadro siguiente
    lleva impreso "Salto de N min: faltan K cuadros antes de este". En pantalla
    se listan las horas faltantes. Rellenar mostraría una pluma quieta que nadie
    observó.
  - Si SSEC no responde, la página lo dice como falla del dato y no arma loop;
    nunca lo presenta como ausencia de ceniza.
  - Cada cuadro lleva hora UTC y hora de Chile, sector VOLCAT usado
    (`etiqueta_sector_volcat`), la nota "sin dibujo = VOLCAT no detecta ceniza
    (normal, no es una falla)", barra de escala en km y la barra de color del
    producto al costado del mapa.
  - El mapa se agranda por vecino más cercano: interpolar crearía colores (y
    por lo tanto alturas) que no están en la paleta de VOLCAT.
  - El GIF (256 colores) se arma con una paleta que contiene **exactos** los
    colores de la barra de la escala; con la paleta adaptativa de PIL el fondo
    IR en grises competía por los cupos y se corrían (medido: 7 de 40 colores
    de una escala sintética). El MP4 (H.264) es con pérdida: para presentar,
    no para leer alturas.
  - En modo Zona la barra de escala es vertical N-S (un km horizontal no vale
    lo mismo en 5 a 13 grados de latitud). La medición con regla sobre un
    cuadro sólo se ofrece en modo Volcán, en km del cráter (`regla.py`); en
    Zona el cuadro queda en grados, sin regla.
- **Límites conocidos:** la ventana termina en el último cuadro publicado, que
  llega con 30 a 50 min de atraso; la página muestra esa edad. Hereda todos los
  límites del render PNG de VOLCAT (§B.1, §B.7) y no corrige parallax (§C).

### B.10 Imagen incompleta y edad de lo que se proyecta (dic-2026)
- **Archivos:** `src/fetch/rammb_slider.py` (`fetch_frame_robust_detallado`,
  `_trama_sin_dato`) y `dashboard/views/zonas_fullscreen.py` (`_hora_del_slot`).
- **Qué decide:** nada. Fija cómo se muestra lo que falta.
- **Tile de RAMMB que no baja:** se prefiere el scan anterior completo, rotulado
  "scan previo". Si ninguno está completo, el hueco va con una trama diagonal
  gris; sala, mosaico, Loop 2h y Replay dicen además qué porcentaje falta. Antes quedaba en negro, que en Ash
  RGB se lee como nube alta y fría.
- **Semáforo del Modo Sala:** mide la imagen más vieja de las que están en
  pantalla, no el último scan publicado. Sin hora conocida lo dice en gris.
- **Límite conocido:** `src/fetch/timeseries.py` calcula sus series sobre la
  imagen sin mirar cuánto falta: un hueco cuenta como píxel sin ceniza.

---

## C. Implementado pero **NO cableado a producción**

Código presente en el repositorio, con tests y cabecera FICHA SDA, que **ningún
camino del dashboard ejecuta**. Se lista para que la ficha no atribuya al sistema
capacidades que no tiene, y para que la revisión de un cambio futuro sepa que
conectarlos exige actualizar esta ficha.

| Módulo | Qué haría | Quién lo usa hoy |
|---|---|---|
| `src/process/parallax.py` | Corregir la georreferencia de la pluma por su altura (desplazamiento geoestacionario, Vicente et al. 2002) | sólo sus tests. `parallax_correct_field` no se llama desde ninguna vista. **Consecuencia: la pluma se dibuja sin corrección de parallax: un tope a 10 km sobre el nivel del mar aparece corrido hacia el sur 5 km en Láscar, 10 en Villarrica y 13 en Hudson. Desde dic-2026 se avisa en pantalla, con los km de cada volcán, bajo la grilla y bajo el mapa de altura propia (`texto_corrimiento`).** |
| `src/process/wind_shear_height.py` | Estimar altura por deriva/cizalle del viento (árbitro independiente del IR) | `scripts/validate_fase3c.py` (validación offline) |
| `src/process/bt_matching_height.py` | Módulo autónomo de cota por BT-matching | scripts de validación y tests. *(El **método** BT-matching sí está en producción, calculado dentro de `wen_rose_height.py` como `top_bt_matching_km`; lo no cableado es el módulo separado.)* |
| `src/fetch/goes_lvtp.py` | Perfil T(z) del propio GOES-19 (LVTPF) como cross-check del GFS | `scripts/compare_lvtp_vs_gfs.py`. Ver §B.8.1: cablearlo obliga a revisar el guard de tropopausa. |
| `src/fetch/volcat_api.py` (`volcat_height_at`) | Leer la altura VOLCAT del PNG de SSEC (barra por bloques discretos, objeto que toca el volcán, rechazo de mantos del tamaño del sector) como **referencia de validación** de la altura propia | `scripts/validate_fase3b.py` y el plan `docs/own_volcat/PLAN_VALIDACION_MAGNITUD.md`. *(Desde v2.8 la lectura por objeto de `volcat_colorbar.py` SÍ está en producción, como señal de detección por volcán, §A.7; lo que sigue fuera del dashboard es el uso de esa lectura como altura de validación. La validación lee sin unión de pedazos, la señal con unión de 6 km.)* |
| `src/fetch/viirs_firms.py`, `src/fetch/viirs_gibs.py` | Hot spots térmicos VIIRS 375 m e imagen VIIRS para volcanes australes | `scripts/viirs_patagonia_snapshots.py` (uso manual) |

---

## Historial de versiones

### v2.18: 2026-12-28 (imagen de RAMMB en su lugar)
**No cambia ninguna detección ni sus umbrales.** Mueve dónde se dibuja la imagen.
- **Imágenes de RAMMB (Ash RGB, SO2 y GeoColor):** se dibujaban medio píxel al noroeste, 1 a 2 km en
  Ash RGB y SO2 y 2 a 4 km en el mapa nacional, mientras que los hot spots, el triángulo y los anillos iban en
  su lugar. Comparado con un scan real de NOAA en Láscar: Ash y SO2 quedan sin corrimiento medible; el mapa
  nacional pasa de unos 4,6 a 1,4 km, menos de un píxel. El corrimiento por la altura de la pluma sigue sin corregirse.
  `tests/test_rammb_medio_pixel.py` lo vigila.

### v2.17: 2026-12-28 (objeto VOLCAT cerca del cráter)
**No cambia ninguna detección ni sus umbrales.** Aprobado por Nicolás el 28-12-2026.
- **Señal VOLCAT (§A.7):** si nada toca el cráter pero VOLCAT dibuja un objeto a 30 km o
  menos, "sin detección" sale en gris con la distancia y el rumbo. Antes iba en verde: el
  27-12-2026 VOLCAT siguió dos objetos que se alejaban de Chillán y el panel mostraba calma.
  Se ve en la grilla de volcán, en "VOLCAT por zona" y en la franja del Modo Sala.

### v2.16: 2026-12-27 (lo que se afirma con un dato viejo)
**No cambia ningún umbral ni máscara.**
- **Señal VOLCAT (§A.7):** el estado del cráter según NOAA vale sólo si ese scan tiene 30 min
  o menos, el mismo corte del conteo de hot spots. Con uno más viejo, "sin detección" sale
  en gris. Antes quedaba en verde con un cráter visto hacía 100 min.
- **Hot spots:** los mapas de la sala, de Vigilancia diaria y de Vista Operacional por zona
  avisan también cuando el scan está vencido, no sólo cuando NOAA no contesta. El Heatmap
  ya no lista "sin señal" un volcán donde NOAA marcó un foco sin informar potencia.
- **Leyenda de la BTD de RAMMB** (Loops descargables y Replay por fecha): estaba al revés. En
  esa imagen lo negativo es magenta y el rojo es positivo. Medido contra la temperatura
  propia de C13 y C15 del mismo scan.

### v2.15: 2026-12-26 (lo que se dice con el cráter tapado, viento y cotas)
**No cambia ningún umbral ni máscara.**
- **Señal VOLCAT (§A.7):** "sin detección" sale en verde sólo si NOAA vio el cráter
  despejado. Con nube, sin procesar o sin consulta sale en gris y dice que no descarta
  ceniza: en la cabecera del volcán, en el resumen de los 44 y en la pared de la sala.
- **Calor nocturno (§A.8):** la regla validada es la misma. El texto ya no dice que el
  cráter estaba visible: la regla descarta nube fría, no una nube baja tibia. El 25-12-2026
  NOAA marcaba nube en 96 de 115 casos que la regla contaba como útiles (una noche).
- **Viento:** en la vista de un volcán se muestran sólo los niveles que pasan sobre la
  cumbre, o hasta 500 m bajo ella. Ese margen es propio, sin referencia.
- **Cotas:** Macá pasa de 2.960 a 2.265 m (RNVV) y Corcovado de 2.300 a 2.072 m (modelo de
  terreno Copernicus de 30 m). Entran al aviso de tope bajo la cumbre y a la posición
  aparente del cráter.
- **Archivos:** el GeoTIFF ya no marca el 0 como sin dato, y la captura y los PNG van en
  kilómetros iguales en los dos ejes.

### v2.14: 2026-12-26 (lo que corre solo: scans, reintentos y serie de calor)
**No cambia ningún umbral, máscara ni altura.**
- **Calor nocturno (§A.8):** la serie descarta los cuadros medidos en otra coordenada.
  Corcovado y Tatara-San Pedro, corregidos en v2.13, quedan "sin dato" una o dos noches.
- **Hot spots, ACHA y LVTPF (§A.3, §A.4):** el listado y la lectura en S3 se intentan tres
  veces, con pausa. Agotados los intentos el resultado es el mismo de antes: no
  verificable, nunca cero, y la falla no se memoriza.
- **GeoColor de 0,5 km:** las bandas tienen que ser del mismo scan y la hora que se muestra
  es la de ese scan. Antes cada banda tomaba el último archivo de la hora. El paso de día a
  noche usa la elevación solar corregida (§B.6), así que puede moverse hasta un cuarto de
  hora; el umbral de 5° es el mismo.
- **Altura propia (§B.5):** dos avisos de texto. Uno nuevo cuando la firma está tan tibia
  como el fondo y no se pudo corregir, que antes se leía como pluma opaca; y el de
  composición aclara que no descarta ceniza.
- **Informe de Láscar en PDF (manual):** mostraba el porcentaje de la serie multiplicado
  por 100 y decía "sin hot spots en 24 h" habiendo leído una. Ahora lee los 144 scans y
  dice en cuántos NOAA vio el cráter. Los PDF generados antes tienen ese error.
- Las citas al código van por nombre de función, no por número de línea.

### v2.13: 2026-12-26 (falsa calma, hot spots persistentes, altura propia y colores)
**Cambia lo que ve el operador y cuándo se muestra una altura. No cambian el umbral ni la
máscara de ceniza.**

**Hot spots (§A.3).** El cero se muestra en verde sólo si NOAA procesó el píxel del cráter
(cumbre aparente) sin marcar fuego. Se corrigen las unidades del área (m² a km²) y los
rótulos de confianza según `flag_meanings`. Se incluyen las categorías 30 a 35
(persistentes) y las detecciones sin potencia informada, que en todas las vistas y en el
informe de Láscar dicen "no informada" y no un cero. **La serie FRP y el Heatmap tienen un
escalón en la primera corrida del robot posterior al 26-12-2026 04:10 UTC**, hora en que
estas categorías entraron a main (aprobado por Nicolás el 26-12-2026): los datos
anteriores se guardaron con el criterio viejo y no se recalcularon, así que un alza que
parta ese día no prueba más actividad. La altura propia se dispara con más frecuencia por
el mismo motivo.

**Altura propia (§A.4, §A.5, §B.6).** Regla de contacto a 30 km de la cumbre, recorte al
encuadre, error de S3 como "sin dato", aviso de tope bajo la cumbre activo y el mismo
bloque en las dos vistas. Sin disparo automático, la tira dice si el cráter estaba a la
vista.

**Vista Ash + BTD (§A.1).** Cada píxel en su lat/lon, hora real del scan, cuatro bandas del
mismo scan, banner sin afirmación de calma y recetas de color corregidas (signos del
Ash/SO₂ RGB, rojo del Ash RGB).

**Señal en 8,4 µm y series de SO₂ (§A.2).** Al aviso de v2.12 se suma la serie de SO₂, cuyos
rótulos dicen ahora que cuenta píxeles verdes y que no indica gas. La cuenta es la misma.

**VOLCAT, coordenadas y paralaje (§A.7, §C).** El negro sobre el cráter es "no disponible".
Coordenadas de Corcovado y Tatara-San Pedro corregidas: la comprobación de
georreferencia del 19-11-2026 estaba equivocada en esos dos y se rehízo. El paralaje se
avisa en pantalla.

**Sala, imagen incompleta y edad de lo proyectado (§A.7, §B.10).** No cambia ninguna
detección, umbral ni cifra. Un tile de RAMMB que no baja se muestra con trama y no en
negro; el semáforo del Modo Sala mide la imagen más vieja en pantalla; las láminas VOLCAT
de la pared llevan el resumen por volcán y el aviso de fuente. El aviso de latencia usa en
toda la app los cortes medidos (33 y 45 min).

**Leyendas.** Una sola tabla de colores para Ash RGB y SO₂ RGB (`dashboard/colores_rgb.py`),
comparada por prueba con las guías de RAMMB/CIRA.

### v2.12: 2026-12-25 (el aviso de 8,4 µm deja de afirmar que hay gas)
**Cambia un texto que ve el operador; ningún umbral ni cálculo.** En la altura propia,
cuando no había ceniza y 6 píxeles o más del encuadre cumplían BT(8,4−11,2) < −3 K, la
app decía "nuestra detección marcó pluma de SO₂/gas". Ese umbral también se cumple sobre
mar, campo, estepa y desierto sin volcán emisor (§A.2). Ahora informa la señal, dice que
no confirma gas y conserva siempre la advertencia de que no ver ceniza no significa que
no haya pluma, que antes quedaba tapada en esa rama. En la vista Ash + BTD, los títulos
"pixeles con SO2 probable" y "Sin deteccion de SO2" y la leyenda del indicador pasan a
nombrar la señal, con una nota de que no confirma ni descarta gas.

### v2.11: 2026-12-10 (se quita la prueba tri-espectral de la detección de ceniza)
**Cambia lo que ve el operador.** La máscara de ceniza (§A.1) pasa a ser la BTD
split-window sola. Motivo: el control positivo de S39 mostró que con la prueba
con 8,4 µm el detector no marcaba ni un píxel en 25 erupciones, incluidas 5 de
más de 6 km, y ninguna fuente revisada sostiene esa prueba. Efectos: (a) los tres
cálculos de altura propia tienen píxeles de ceniza en plumas donde antes tenían
máscara vacía; (b) la vista Ash + BTD deja de mostrar "confianza alta" y "ceniza
confirmada": muestra candidatos (BTD < −1 K) y señal débil (−1 a −0,5 K), con el
aviso de que cirros y nieve dan lo mismo; (c) la cizalla de viento (no cableada)
deja de bajar C11. Pueden aparecer más candidatos falsos por cirros o nieve que
antes: la prueba quitada se presentaba como filtro de cirros, sin medida de
cuánto filtraba. §B.5 actualizado.

### v2.10: 2026-11-23 (indicador nocturno de calor en el cráter, cableado)
**Componente nuevo en producción (§A.8), sale de §C.** La cabecera de la grilla
de volcán (pestaña Volcán del Modo Guardia y de Vista Operacional, no la pared
del Modo Sala) dice el estado de la noche en curso o de la última noche:
`encendido`, `bajo_limite` (azul, nunca verde), `sin_dato` o `de_dia` (grises),
con la noche, el conteo, los huecos y la edad de la serie. La regla de
`src/process/vrp_nocturno.py` no cambia (ni umbral, ni zona, ni anillo, ni
prueba de visibilidad). Se agregan la serie `data/calor_nocturno.json`, el
workflow `calor_nocturno.yml` (cada 10 min, grupo propio, relleno de huecos) y
su lector. Supuesto explícito: se evalúan los cuadros de :00 y :30, la cadencia
validada.

### v2.9: 2026-11-22 (indicador nocturno de calor en el cráter, validado y no cableado)
**Nada cambia para el operador.** Se agrega a §C (y §C.1) el indicador nocturno de
VRP a 3,9 µm (`src/process/vrp_nocturno.py`) y su criterio de presentación
(`dashboard/map_helpers.estado_calor_nocturno`), con la validación fuera de
muestra del PR 87. Ningún camino del dashboard lo ejecuta todavía; la propuesta
de dónde mostrarlo está en `docs/own_volcat/vrp_nocturno/PROPUESTA_DASHBOARD.md`.

### v2.8: 2026-11-19 (señal por volcán "VOLCAT detecta un objeto anclado al cráter")
**Componente nuevo en producción (§A.7).** El dashboard dice por volcán si
VOLCAT (SSEC/CIMSS) dibuja un objeto que toca el cráter en su último cuadro, en
cinco estados (detecta, extenso, sin detección, atrasado, no disponible), en la
cabecera de la grilla de volcán y en un resumen de los 44 volcanes en "VOLCAT
por zona". La detección es de SSEC/CIMSS y el texto lo dice; no es una alerta
del OVDAS.
- La lectura por objeto de `volcat_colorbar.py`, que sólo se usaba para validar
  alturas (§C), pasa a producción. Cambios en ella: devuelve un `motivo`
  legible por máquina, separa la clasificación del cuadro
  (`clasificar_mapa`) del anclaje por volcán, y acepta una unión de pedazos en
  km (`gap_km`, 0 por defecto: la validación no cambia).
- Umbrales nuevos, nuestros y medidos: objeto extenso sobre 2.000 km², unión de
  pedazos a 6 km, cuadro atrasado desde 120 min. Su porqué está en §A.7.
- `volcat_height_at` usa la misma georreferencia que la señal
  (`volcat_deteccion.georef_pixel`), sin cambio de resultado.
- `_volcat_image_bytes` ya no memoriza una descarga fallida: antes el vacío
  quedaba guardado las 2 h del caché para ese cuadro.

### v2.7: 2026-11-17 (mínimo del tope VOLCAT como área del sensor)
**Sólo cambia un componente de validación (§C); nada de lo que ve el operador
cambia.** El tope que se lee del PNG de VOLCAT exigía 3 píxeles del bloque más
alto, contados en píxeles del PNG. En un sector de 250 m eso son 0,2 km², una
fracción de un píxel IR de ABI (~2 km), y dejó pasar como topes de 16 a 18 km
píxeles IR sueltos sobre fondo cálido (Sabancaya 26-10, revisado a ojo).
- Ahora el mínimo es un **área: 12 km², unos 3 píxeles IR de 2 km** (umbral
  nuestro), pasada a píxeles del cuadro con el tamaño de su píxel: lado N-S por
  lado E-O, que en la grilla CE de SSEC es el N-S por cos(latitud), redondeado
  hacia arriba (`top_min_px`). En el sector de 2 km a la latitud de Chillán
  sigue siendo 3 píxeles; en uno de 250 m a la de Sabancaya son 163.
- Efecto medido sobre los cuadros guardados: en Sabancaya 01-11 los cuadros de
  03:00 y 03:20 UTC pasan de 7 a 8 km a 6 a 7 km (148 y 151 píxeles, 10,9 y
  11,1 km²) y el de 03:10 queda en 7 a 8 km (12,5 km²); desde 03:30 el tope de
  7 a 8 km es firme. En Sabancaya 26-10 desaparecen los topes de 16 a 18 km,
  pero de 12:20 a 12:40 UTC quedan topes de 12 a 14 km con 12,5 a 15,2 km²:
  un ruido de 3 a 4 píxeles IR no se distingue de un tope con un umbral de 3.
  Ese evento ya estaba fuera de la comparación por la revisión a ojo.

### v2.6: 2026-11-17 (loop VOLCAT de días, registro de un cambio ya en producción)
**Sólo visualización (§B.9); ninguna detección, umbral ni cifra de altura
cambia.** Esta entrada registra un cambio que entró a `main` el 16-11 (loop de
1, 3, 10 y 16 días) con el texto de §B.9 al día pero sin subir la versión de la
ficha:
- El loop VOLCAT pasó de cubrir 2 a 12 h a cubrir de 2 h a 16 días (16 días es
  lo más largo útil dentro de los ~30 días que guarda SSEC).
- En las ventanas de días se toma **un cuadro real por paso**
  (`volcat_api.submuestrear`: 30 min en 1 día, 60 min desde 3 días), el más
  cercano a cada punto de la grilla a menos de medio paso, sin repetir uno y con
  su propia hora. Un punto sin cuadro cerca se lista como faltante y no se
  rellena; el aviso de salto se mide contra el paso, no contra los 10 min
  nativos.

### v2.5: 2026-11-16 (lectura de la referencia VOLCAT)
**Sólo cambia un componente de validación (§C); nada de lo que ve el operador
cambia.** La lectura de altura desde el PNG de VOLCAT se rehízo tras medirla
sobre 989 cuadros reales guardados el 16-11:
- La barra de SSEC son bloques discretos (1 km por color hasta 10 km, 2 km
  arriba). La lectura lineal anterior leía hasta 10 % alto (el azul de 10 a 12 km
  salía 12,2). Ahora el tope se informa como el intervalo del bloque.
- En los sectores regionales de 2 km el color viene mezclado con el fondo IR; se
  separa "color de barra + gris" y, si dos intervalos lo explican, el píxel no se
  usa. Un tope necesita al menos 3 píxeles del bloque.
- Sólo cuenta el objeto que toca el volcán (radio 10 km, por el paralaje), y un
  objeto que cubre más del 5 % del sector se rechaza como manto sinóptico
  (medido: plumas hasta 1,7 %, mantos falsos del 16-11 de 29 a 68 %).
Los umbrales de 10 km, 5 %, 3 píxeles y los de la separación de color son
nuestros, declarados en el código.
- Corrección del mismo día: el tamaño del píxel se calculaba tomando
  `SCALE_FACTOR` de SSEC como km, pero está en segundos de arco; el radio de
  anclaje quedaba en 1 píxel. Ahora sale del ángulo del píxel por el radio medio
  terrestre.

### v2.4: 2026-11-15 (perfil T(z) del momento correcto)
**Criterio de "no reportar" nuevo en `src/process/scene.py`.** Ningún umbral de
detección ni cifra de altura cambia en NRT.
- Si el perfil T(z) está a más de 3 h del scan, o su hora no se puede leer, el
  retrieval de altura no reporta. Antes, para un scan de más de ~2 días,
  Open-Meteo devolvía el perfil de otro día y la altura salía con la atmósfera
  equivocada, sin aviso en pantalla. En el dashboard (scan de hace minutos) el
  perfil es horario y este guard no se activa.
- BT-matching y Wen-Rose aceptan un perfil inyectado (`profile_fn`), para
  validar eventos viejos con el GFS archivado (`src/fetch/gfs_archive.py`).
  Ningún camino del dashboard lo usa.
- Un perfil sin tropopausa tampoco se usa (cierra la condición de §B.8.1 para
  cualquier proveedor).

### v2.3: 2026-11-15 (menos descargas por ciclo)
**Cómo se adquieren los datos, no qué se decide con ellos.** Ninguna detección,
umbral ni cifra cambia.
- Tiles RAMMB y gránulos FDCF se bajan una vez por scan y se reutilizan
  (`src/fetch/cache_inmutable.py`). Las fallas no se guardan, y el listado de
  FDCF se consulta en cada llamada: con S3 caído, el scan sigue siendo "no
  verificable" aunque el anterior esté en memoria.
- Ash RGB y SO2 se piden a zoom 3, el máximo que RAMMB publica para esas
  bandas IR de 2 km. El aviso "zoom reducido" ahora sólo se enciende cuando el
  frame vino más grueso de lo que el producto permite.
- Modo Guardia y Vista Operacional sólo ejecutan la pestaña que se mira.

### v2.2: 2026-11-15 (revisión interna)
Nueva vista: **loop animado de VOLCAT** (GIF, MP4 y animación en pantalla) en la
página 📏 VOLCAT, por volcán o por zona, con medición en km sobre cualquier cuadro.
No agrega ninguna detección ni cifra; agrega §B.9 con las reglas de presentación
del cuadro faltante (no se rellena, se avisa el salto), de SSEC caído (falla del
dato, no calma) y de los colores de la escala en el GIF (exactos).

### v2.1: 2026-11-09 (revisión interna)
**Cómo se presenta la ausencia de dato** (`dashboard/map_helpers.py`). No cambia
ninguna detección ni cifra: cambia lo que la página afirma cuando no puede saber.
- Con FDCF no consultable, ninguna vista muestra un cero ni una frase de calma.
- Un cero de hot spots con un scan de más de 30 min se muestra en ámbar y no en
  verde, porque ya faltan al menos dos scans seguidos.
- Una imagen con 30 min o más de atraso se rotula "atrasada" (VOLCAT desde 120 min,
  por la latencia normal de SSEC).
- Una escena Ash + BTD del caché con más de 30 min no conserva su diagnóstico.
- Un fallo de descarga de los VAA no se lee como condiciones normales.

**Pendiente de decisión del dueño:** la descripción de las categorías `Mask` de
§A.3 está en revisión.

### v2.0 — 2026-08-30 (auditoría adversarial del 30-ago-2026, §2.5)
**Sacado / corregido**
- `wind_shear_height.py` y `parallax.py` dejaron de figurar como componentes
  activos: verificado por grep que ningún módulo de `dashboard/` ni de `src/`
  los importa. Se movieron a §C con lo que su ausencia implica (en particular:
  **la georreferencia de la pluma NO está corregida por parallax**).
- La lista de "módulos con cabecera FICHA SDA" ya no se presenta como lista de
  componentes en producción; §A y §C separan lo cableado de lo que no lo está.

**Agregado**
- §A.2 — indicador de SO₂ propio (`ash_rgb.py`, umbral −3 K), que clasificaba
  en producción sin figurar en la ficha, con sus límites (cualitativo, falsos
  positivos por vapor de agua y emisividad de superficie, sin altura asociada) y
  la aclaración de que el panel SO₂ de la vista de volcán es RAMMB, no éste.
- §A.3 — filtro de hot spots FDCF (`goes_fdcf.py`) y filtro de proximidad de
  30 km (`map_helpers.py`), con las categorías `Mask` aceptadas, el modo
  `high_conf_only` apagado por defecto, y el límite mayor: el algoritmo de NOAA
  está optimizado para incendios y **no detecta erupciones explosivas con ceniza
  fría**.
- §A.4 — **disparo automático** del retrieval de altura por hot spot FDCF, además
  del botón manual (cambio de ago-2026 no reflejado en la v1.0).
- §B completo — límites y sesgos explícitos: resolución IR 2 km y qué significan
  de verdad los sectores VOLCAT "250 m/500 m"; sesgo IR −0,4 a −0,8 km; banda
  fiable 3–12 km; sin altura sobre plumas de gas; **ceniza opaca clasificada como
  hielo** (`beta_ratios.py`, confirmado ese día, sin corregir); brechas del §3.4
  del audit; y el **uso excluido: alerta aeronáutica / flight levels**.
- §B.8 — dos riesgos latentes que la verificación adversarial refutó (guard de
  tropopausa de `wen_rose_height.py` y dependencia de `well_constrained` respecto
  de `_revert_unreliable`), con la condición de entorno que hoy los hace seguros:
  Open-Meteo como único proveedor de perfil.

**Pendiente de verificar / fuera del alcance de esta edición**
- No se auditó si la app desplegada declara al usuario que es un SDA ni si
  enlaza esta ficha (hallazgo abierto del audit §2.5).

### v1.0 — 2026-07-01
Primera ficha publicable del SDA-GOES-01.

---

**Mantenimiento de esta ficha:** revisar cuando cambie la lógica, el método, las
variables o las fuentes de datos (regla: **mismo commit** que el cambio). Módulos
con cabecera "FICHA SDA" (Nivel 1): `src/process/ash_detection.py`, `scene.py`,
`bt_matching_height.py`, `wen_rose_height.py`, `beta_ratios.py`,
`wind_shear_height.py`, `acha_plume_height.py`, `parallax.py`,
`dashboard/views/modo_guardia_volcan.py`, `dashboard/volcat_loop.py` y el bloque
`volcat_ventana` de `src/fetch/volcat_api.py`. **Ojo:** llevar cabecera FICHA no
implica estar en producción — el mapa de qué corre y qué no es §A vs §C.
`src/process/ash_rgb.py` (indicador SO₂) y `src/fetch/goes_fdcf.py` (filtro de
hot spots) clasifican y **todavía no llevan cabecera FICHA**; agregarla es tarea
pendiente en `src/`, fuera del alcance de esta edición de la ficha.
