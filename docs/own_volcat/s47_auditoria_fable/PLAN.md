# Plan S47: qué puede aportar una auditoría en Fable a nuestro VOLCAT

Escrito el 28-12-2026 por S46. **Propuesta: nada está lanzado.** Falta que Nicolás apruebe los frentes. Antes de lanzar se sube el criterio
de cada uno, con sus números, y el verificador comprueba con `git diff` que no cambió.

## 1. Respuesta

**Sí puede aportar, pero no con otra auditoría general.** Ya hubo cuatro sobre esta línea (S15, S19i, S28b y S33) y Fable participó en
tres: en S19i dio las perspectivas, y en S28b y S33 verificó. Repetir el barrido daría sobre todo correcciones de texto. Rinde lo que ninguna hizo:

| Frente | Qué es nuevo | Qué puede mejorar |
|---|---|---|
| **A. Seguir los objetos de VOLCAT** | Preguntar si cada objeto salió del cráter y viaja con el viento. Se vio el 27-12-2026 (S46) | El panel: separar "pluma desprendida" de "nube cercana" |
| **B. Mirar las secuencias a ciegas** | Todo se midió con números por píxel; S33 declara que no miró las imágenes | Saber si hay forma o movimiento que los números perdieron |
| **C. Revisar los cierres desde S33** | Las pruebas de S34 a S46 no tienen auditoría | Saber qué vía se cerró sin poder y vale reabrir |

**Qué no va a dar.** No hay que esperar un detector que vea la pluma diaria en un cuadro de GOES. La pluma llena parte de un píxel de 2 km, y el
límite calculado en S36c pide más de 1 g/m² con 30 % del píxel cubierto. Cambiar de modelo no cambia ese límite.

## 2. Con qué casos

| Material | Cobertura | Uso |
|---|---|---|
| Cuadros de VOLCAT, Chile Central | 26-10 a 20-12 y 26 y 27-12-2026, en `D:\goes_notas` (s22, s23, s32, s45) | A |
| Señal de VOLCAT en Chillán a 10 km o menos (lectura S46) | 26-10 a 13-11: 55 cuadros en 5 días. 14-11 a 02-12: 67 en 5. 03 a 20-12: 4 en 3 | A y B |
| La misma a 30 km o menos | 61 cuadros en 6 días, 100 en 9 y 12 en 6 | A |
| Registro de cámaras del OVDAS | hasta el 02-12-2026. **Interno: ni horas ni conteos van a git** | verdad de A y B |
| Dos mañanas con satélite fino: 25-10 y 08-11 (S20b) | pluma ubicada y medida | control positivo de B |
| GOES de 2025, mismas fechas | Chillán sin la erupción de 2026 | control negativo de B |

**Prohibido:** L1b, BTD, Ash RGB y ACMF de Chillán desde el 25-11-2026, ventana ciega de S36a hasta el 01-02-2027. VOLCAT sí se puede usar.
Los datos de octubre y noviembre ya se miraron muchas veces: lo que salga de ellos es una hipótesis y se confirma con días nuevos.

## 3. Los tres frentes

### A. Seguir los objetos de VOLCAT (primero, el más útil)

- **Por qué.** Una pluma sale del cráter y se aleja con el viento de su altura. Una nube de tarde nace sobre la cordillera y crece en su sitio.
- **Qué hace.** Une cada objeto entre cuadros, mide rumbo y rapidez, lo compara con el viento GFS y calcula cuándo habría estado en el cráter.
- **Diseño y prueba.** La regla se arma con 26-10 a 13-11 y se congela. Se prueba una sola vez con 14-11 a 02-12. Controles: los otros
  volcanes del sector, que muestran cuánta nube cumple la regla por azar, y el viento de otro día como nulo.
- **Verdad.** Que las cámaras registren emisión en la hora de salida calculada, contra horas barajadas dentro del día. Un pulso no anotado no es calma.
- **Se detiene** si hay menos de 5 días evaluables en la prueba, o si el poder calculado antes es menor que 0,80: se rotula SIN PODER.
- **Si cumple:** PR aparte con la nota "se aleja del cráter con el viento". No pasa a ser detección sin decisión de Nicolás.

### B. Mirar las secuencias a ciegas (segundo, con compuerta barata)

- **Por qué.** El ojo sigue una forma alargada que persiste y se mueve aunque cada píxel cambie poco. Ninguna prueba anterior hizo eso.
- **Paso 0, compuerta.** Secuencias de 2025 de Chillán, la mitad con una pluma sintética de tamaño conocido. Si el lector no encuentra
  al menos 8 de 10 plumas claras, o marca más de 1 de 10 secuencias limpias, **se para ahí**: el lector no sirve y no se mira 2026.
- **Paso 1.** Secuencias del 25-10 al 24-11-2026 mezcladas con las de 2025 y con Antuco y Longaví. Sin fecha, hora ni nombre, en orden al azar.
  Quien las prepara no las lee. El lector dice si hay pluma, desde dónde, hacia dónde y con qué seguridad.
- **Qué se muestra.** Series de 2 h de temperatura en 11,2 µm, de las diferencias 11,2 menos 12,3 y 10,3 menos 12,3 µm, y de 0,64 y 1,6 µm de día,
  con la misma escala siempre. El criterio fija estas capas antes de ver nada.
- **Comparación.** Días de 2026 contra días de 2025, unidad día, y aparte las dos mañanas con satélite fino. La nieve de 2026 puede delatar el
  año: se pide además una lectura de "año" y, si acierta más que el azar, el resultado no vale como pluma.

### C. Revisar los cierres desde S33 (en paralelo con A, sólo lectura)

- **Qué hace.** Lista cada cierre de S34 a S46 y lo rotula: con poder, sin poder, control contaminado o sin evidencia. Comprueba si las diez vías
  que propuso S33 se hicieron, y qué bandas siguen sin usarse.
- **Entrega.** A lo más 5 vías que valga la pena abrir, cada una con el dato que falta, su costo y qué resultado la haría fracasar. Cero es respuesta válida.
- **Línea base.** Tiene que volver a encontrar, sin que se lo digan, dos defectos ya conocidos de ese tramo. Si no, su "no hay más" no cuenta.
  Los elige la coordinadora y quedan fuera de este plan, porque el auditor puede leerlo.

## 4. Quién hace qué

| Rol | Modelo | Por qué |
|---|---|---|
| Coordinar, preparar datos y anonimizar | Opus | trabajo de herramientas; no emite juicio ciego |
| Frentes A y C, lectura de B | Fable 5.2, esfuerzo `high` | juicio difícil y largo. `xhigh` no: más costo sin ganancia clara según Anthropic |
| Verificador de cada hallazgo grave | Fable 5.2, contexto limpio | recibe la afirmación y los datos, no el razonamiento del auditor |
| Contar cuadros, revisar rutas | Haiku o Sonnet | mecánico |

A lo más dos agentes a la vez. Orden: A y C; después B paso 0; B paso 1 sólo si pasa la compuerta. Verificar el modelo real con
`get_session` o en el transcripto: `start_session` ya ignoró una vez el pedido de Fable.

**Skills:** `test-driven-development` para el seguidor de A, `critico` sobre las vías de C y `verification-before-completion` antes de entregar.
Guías: `GUIA_MAESTRA_AUDITORIAS.md` (§2, §3, §3b y §4) y `GUIA_PROMPTING_prompting-claude-fable-5-2.md` (§3.1, §3.4 y §4).

## 5. Encargos

Cada encargo lleva, en este orden: el texto propio de abajo, el bloque oficial "Finishing work" (guía de Fable §3.1), el bloque "Communicating
clearly" (§3.4) y la parte común. No se le pega el `CLAUDE.md` ni las memorias: Fable obedece también cautelas que ya no aplican.

**Parte común**

```text
No necesitas aprobación para: leer cualquier archivo del repositorio y de D:\goes_notas, correr y repetir tus scripts, reintentar una lectura que
falló y escribir en tu carpeta de salida.
Límites puestos a propósito: no hagas commit, push ni PR, porque la coordinadora revisa y sube. No leas L1b, BTD, Ash RGB ni ACMF de Nevados de
Chillán desde el 25-11-2026, porque gastaría una prueba ciega que se mide una sola vez. No escribas en tu informe horas ni conteos del
registro de cámaras del OVDAS, porque es interno; déjalos en D:\goes_notas\s47\interno.
Trabaja sin subagentes: cada uno cuesta lo que un encargo entero.
Rotula cada afirmación como CONFIRMADO, SOSPECHA o SIN DATO, con archivo y línea o script y salida. Un negativo sin poder calculado es SIN PODER,
no "no hay". Escribe cada hallazgo en tu informe apenas aparezca. Si no encuentras nada que valga la pena, dilo: es un resultado útil.
Escribe en español de Chile, con tú, sin guiones largos ni medios.
```

**Frente A**

```text
VOLCAT (Universidad de Wisconsin) dibuja objetos de ceniza en imágenes de GOES-19 cada 10 minutos. Cerca de Nevados de Chillán algunos son
plumas y otros son nubes. Averigua si el movimiento los distingue: una pluma debería salir del cráter y viajar con el viento de su altura.
Construye un seguidor de objetos y una regla usando sólo del 26-10 al 13-11-2026. Entrega la regla congelada y su poder calculado ANTES de abrir
los cuadros del 14-11 al 02-12-2026. La coordinadora sube ese congelamiento y te avisa para medir una sola vez.
Parte de: src/process/volcat_deteccion.py (lectura de objetos), src/fetch/gfs_archive.py (viento),
docs/own_volcat/s46_radio_volcat/ y docs/own_volcat/h28_regla_seguimiento/.
Listo cuando: haya regla, poder, resultado con su nulo, y una lista de 5 casos para que un geólogo los mire en las cámaras.
```

**Frente B**

```text
Vas a ver secuencias de imágenes satelitales de una cumbre, sin fecha ni lugar. En algunas hay una pluma volcánica débil y en otras no. No sabes
cuántas hay de cada una. Para cada secuencia responde: si hay pluma, desde qué punto sale, hacia dónde va, en qué cuadros y en qué capa la ves, y tu
seguridad de 0 a 100. Una pluma persiste, sale siempre del mismo punto y se estira hacia un lado. Nieve y relieve no se mueven. Las nubes
llegan desde fuera o crecen en su sitio. Mira sólo las imágenes de la carpeta que te doy y escribe la respuesta de cada una antes de abrir la siguiente.
Listo cuando: todas tengan respuesta en el CSV, incluidas las que no puedas decidir.
```

A este lector no se le da acceso al repositorio ni a `D:\goes_notas`: la parte común va sin la línea de lectura. Debe correr en una carpeta
fuera del proyecto, porque si no carga las memorias, que dicen qué días hubo pluma.

**Frente C**

```text
Este programa lleva más de 80 pruebas para ver con GOES-19 la pluma que VOLCAT sí publica en Nevados de Chillán. Casi todas salieron negativas o
sin poder. La auditoría S33 (01-12-2026) revisó hasta esa fecha. Revisa lo cerrado después: docs/own_volcat/ desde s33b hasta s46, y las diez vías
del capítulo 8 de docs/own_volcat/s33_auditoria/INFORME.md. Para cada cierre: qué midió, contra qué verdad, con qué controles, con qué poder, y si
la frase con que se cerró dice más de lo que midió. Después propone a lo más cinco vías que valga la pena abrir, con el dato que falta, su costo y el
resultado que las haría fracasar. No propongas lo que ya se hizo: cita dónde lo comprobaste.
Listo cuando: todos los cierres del tramo estén en la tabla y cada vía propuesta tenga su comprobación.
```

## 6. Qué decide Nicolás

1. **Qué frentes lanzar.** Recomendado: A y C. B sólo hasta su compuerta, y seguir si la pasa.
2. **El uso del registro de cámaras** como verdad de A y B, siempre en disco y nunca en git.
3. **Los límites propuestos:** 5 días evaluables, poder 0,80, 8 de 10 plumas sintéticas y 1 de 10 falsas. Son convención nuestra, sin referencia.

Ayuda mucho, antes de empezar, lo que muestren las cámaras el 26-12 de 19:45 a 21:10 y el 27-12 de 18:05 a 18:25 (hora de Chile).
