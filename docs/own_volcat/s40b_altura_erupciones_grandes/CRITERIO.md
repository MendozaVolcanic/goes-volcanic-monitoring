# S40b: altura propia en las erupciones grandes que la máscara nueva sí ve (criterio, escrito antes de medir)

Escrito el 12-12-2026, antes de bajar ningún scan. Sigue a la repetición del PR 49 (`../s40_altura_mascara_btd/`), que
no pudo validar la magnitud porque las plumas de ese conjunto casi no tienen firma de ceniza. Medida aprobada por
Nicolás el 12-12.

## 1. Por qué

La cadena de altura propia (máscara de ceniza, después BT-matching y Wen-Rose contra el perfil GFS) nunca se ha probado
sobre una pluma grande de verdad con la máscara nueva: en el PR 49 y en su repetición la máscara casi no tenía píxeles.
El control positivo de S39 encontró erupciones donde la diferencia 11 − 12 µm sola sí ve ceniza. La pregunta es
sencilla: **en esas erupciones, ¿la altura propia da el orden de kilómetros que informaron los observatorios?**

Es una prueba de cordura, no una validación de magnitud. Tiene tres límites que se dicen antes de medir:

1. **Dos eventos.** De las 3 erupciones grandes que la máscara ve en S39 (La Soufrière de San Vicente 09-04-2021 y
   12-04-2021, Popocatépetl 17-06-2019), Popocatépetl queda fuera: el GFS archivado de `noaa-gfs-bdp-pds` empieza en
   2021 (comprobado el 12-12: no hay `gfs.20190617`) y el producto ACHA de 2 km no existe en GOES-16 en 2019. Las
   otras tres grandes (Láscar 2022, Fuego 2018, Sangay 2020) la máscara no las ve.
2. **Dos métodos.** ACHA ∩ ceniza usa `ABI-L2-ACHA2KMF`, que en GOES-16 no existe ni en 2019 ni en 2021 (sólo
   `ACHAF`, otro producto). Corren BT-matching y Wen-Rose.
3. **La verdad no es simultánea.** La altura informada (8 km s.n.m. el 09-04, 12,8 km s.n.m. el 12-04; UWI-SRC/NEMO y
   VAAC Washington vía el reporte semanal del GVP, `eventos.csv` de S39) es el máximo de la columna. En S39 la máscara
   vio la ceniza recién 80 a 85 min después de la hora informada, cuando la nube ya se extendía: lo que la máscara marca
   son sobre todo bordes semitransparentes de la nube, que BT-matching ubica más bajo que el tope.

## 2. Qué se corre

- **Datos:** GOES-16 L1b full disk de `noaa-goes16` (GOES-East hasta abril de 2025, mismo ABI y misma posición), bandas
  C11, C14 y C15, con la escena común del dashboard (`acquire_ash_scene`, main `f93c65b`, máscara `detect_ash_basic`).
  El script sólo cambia el bucket; la georreferencia se lee de cada archivo. GFS archivado inyectado, guard de 3 h. L1b
  a `data/raw/` del worktree (C:), borrados tras cada scan.
- **Volcán:** La Soufrière de San Vicente, 13,33° N, 61,18° O, cumbre 1.220 m (GVP, como en S39).
- **Cuadros:** todos los scans entre la hora informada y 3 h después (la ventana de S39), uno cada 10 min.
- **Caja:** ±1,0° alrededor del volcán, para que contenga el disco de 100 km de S39 (la app usa ±0,75°; con la nube
  ya extendida a +80 min, ±0,75° la cortaría).
- **Cuadros que cuentan:** los que tienen 5 o más píxeles de máscara a menos de 100 km de la cumbre (el K de S39 para
  estos dos eventos).

## 3. Línea base roja

Contando píxeles de máscara a menos de 100 km de la cumbre en cada cuadro, tiene que salir lo que midió S39 con la
diferencia sola (`cp_medida.json`, variante `basic`): **5 cuadros con 5 o más píxeles y máximo 37 el 09-04; 6 cuadros y
máximo 24 el 12-04.** Si no reproduce, la medida es INVÁLIDA (otra lectura de los mismos datos) y no se informan
alturas.

## 4. Regla de lectura (fijada antes de medir)

Por evento y por método, el valor es la **mayor altura p95 de los cuadros que cuentan** (km s.n.m.); para Wen-Rose
además su banda β en ese cuadro. Contra la altura informada H:

| Lectura | Condición |
|---|---|
| CONSISTENTE | el valor queda a 2 km o menos de H (para Wen-Rose, también si H cae dentro de su banda β) |
| BAJO | el valor queda más de 2 km por debajo de H |
| SOBRE | el valor queda más de 2 km por encima de H |

2 km porque la altura de un boletín va redondeada al kilómetro, no es del mismo instante y a esa altura una capa del
perfil GFS ya mueve el resultado más de 1 km.

**Rótulo general:**
- **DA EL ORDEN CORRECTO** si Wen-Rose sale CONSISTENTE en los dos eventos.
- **SUBESTIMA** si los dos métodos salen BAJO en los dos eventos.
- **MIXTO** en cualquier otro caso.

**Predicción escrita antes:** BT-matching BAJO en los dos (bordes semitransparentes, 80 min después); Wen-Rose más
cerca, posiblemente CONSISTENTE el 09-04 (8 km) y BAJO el 12-04 (12,8 km). Un BAJO de BT-matching solo no condena el
método: es su sesgo conocido en ceniza semitransparente, y Wen-Rose existe para corregirlo.

**Lo que no se hace:** no se cambia la ventana, la caja, el K ni la tolerancia después de ver números; no se agregan
eventos; una medida, una vez. La serie por cuadro se informa entera como descriptiva.

## 5. Dos preguntas del instrumento

1. **¿Puede la cadena ver esta señal?** La máscara sí (S39 la vio en estos dos eventos, con 0 falsas alarmas en 7 días
   de control). Lo que no se sabe es si los píxeles que marca son tope o borde de la nube: por eso la predicción es BAJO.
2. **¿Qué daría un resultado nulo?** La línea base de §3 asegura que se leen los mismos píxeles que en S39; sin
   píxeles no hay altura y el evento se informa SIN TOPE, no como BAJO.
