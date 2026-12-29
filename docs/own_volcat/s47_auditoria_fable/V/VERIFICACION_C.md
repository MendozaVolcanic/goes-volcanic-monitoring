# S47, frente V: verificación independiente de C01, C02, C04 y C05

Fecha: 28-12-2026. Verificador: sesión aparte, sin acceso al razonamiento de quien encontró los hallazgos.

**Qué traía mi contexto antes de empezar.** La sesión cargó sola el índice de memoria del proyecto (una línea por nota, no las notas). Ese índice ya decía tres cosas que tocan estas afirmaciones: (a) que S39 midió que la prueba con 8,4 µm del detector pedía el signo contrario al de la ceniza real, (b) que S38 dejó la regla de medir agua y relieve de cada control antes de medir, y (c) que S36a es ciega y se mide una vez desde el 01-02-2027. No abrí ninguna nota de memoria ni transcripto. Cada veredicto de abajo se apoya solo en archivos del repositorio y en su historia de git, con el comando al lado.

**Límites que respeté.** No abrí `D:\goes_notas\s36\s36a\B`. No leí L1b, BTD, Ash RGB, ACMF ni VIIRS de Nevados de Chillán desde el 25-11-2026. No leí `docs/own_volcat/s47_auditoria_fable/C/` hasta tener escritos los cuatro veredictos. No escribí horas ni conteos del registro de cámaras del OVDAS.

---

## Paso 1. Por dónde podría estar mal cada afirmación (escrito antes de abrir los archivos)

### C01 (la vía de 8,4 µm se cerró con el signo al revés)

1. Las líneas citadas del criterio del 17-11 dicen otra cosa: la prueba B podría no fijar un signo, o fijar el correcto.
2. El signo depende de cómo se define la resta. "8,4 menos 11,2" y "11,2 menos 8,4" dan signos opuestos. La prueba B podría usar la resta al revés que S39, y entonces el mismo fenómeno físico tendría el signo que B esperaba.
3. La prueba B podría trabajar en espacio β (cociente de emisividades efectivas) o con anomalía contra un fondo, no con la resta cruda. En ese caso el signo crudo de S39 no se traslada directo.
4. El signo de 8,4 menos 11,2 en ceniza no es único: depende de la composición (sílice), del tamaño de partícula, del espesor óptico, del contraste térmico con la superficie y de si hay SO2 (que absorbe en 8,6 µm y empuja hacia negativo). S39 midió erupciones grandes y espesas; una pluma tenue sobre nieve podría comportarse distinto. La afirmación podría ser cierta para ceniza espesa y falsa o indeterminada para Chillán.
5. Un documento posterior ya corrigió el cierre: una enmienda, una nota en POR_QUE, el informe de S39 o un PR posterior que reabra o marque la fila H5.
6. La fila H5 podría haberse cerrado por otra razón independiente del signo (por ejemplo, falsa alarma, o ruido de la banda), y entonces el signo al revés no cambia el cierre.
7. La corrección de S39 podría haber tocado solo el código del dashboard (la máscara) y no los documentos de la investigación; hay que distinguir "no llegó" de "no tenía por qué llegar".
8. Las líneas 761, 835 y 843 a 847 de POR_QUE podrían haberse corrido con ediciones posteriores y no hablar de esto hoy.

### C02 (S36a decide con Antuco, descartado por S38d)

1. La línea 29 del criterio de S36a podría nombrar a Antuco como una de varias vecinas, o como dato descriptivo, sin que entre en la regla de decisión (líneas 84 a 88).
2. Antuco podría entrar pero no decidir: la regla podría usar una mediana de varios controles, o exigir acuerdo de varios, de modo que uno contaminado no mueve el veredicto.
3. Una enmienda de S36a posterior al 09-12 podría haber sacado o reemplazado a Antuco.
4. S38d podría haber descartado a Antuco para otra medida (VIIRS a 375 m, reflectancia, otra corona, otro radio). Los 51 km² de agua podrían referirse a una corona que S36a no usa, o el agua podría no afectar la cantidad que S36a mide (BTD en infrarrojo térmico contra sí mismo en otro año).
5. La cifra de 51 km² podría ser de otro volcán o de otro radio en `s38_agua.json`.
6. El criterio de S38 línea 23 podría decir "se excluye por agua" de forma condicional o solo para invierno.
7. S36a podría comparar cada volcán contra sí mismo, y entonces el agua, que es constante, se cancela.

### C04 (lecturas de Chillán dentro de la ventana ciega que no están declaradas)

1. El evento P08 de S39 podría ser de otro volcán o de otra fecha, o el recorte podría no contener a Chillán.
2. La lectura de S39 podría ser de otra variable o de otro lugar que el que S36a mide; la ventana ciega podría prohibir solo la medida propia de S36a y no toda lectura.
3. La lectura de S38b podría ser de cámaras o de un catálogo, no de píxeles VIIRS de Chillán; o de VIIRS pero sobre otro volcán.
4. La lista por declarar de STATUS.md podría ya incluir estas lecturas con otro nombre, o un documento de S36a (enmienda, bitácora de contaminación) podría tenerlas.
5. La ventana B podría haber empezado en otra fecha cuando se hicieron esas lecturas (por una enmienda que la movió), y entonces en su momento no caían dentro.
6. Las lecturas podrían ser anteriores al registro del criterio de S36a (06-12), y el criterio podría tratar distinto lo leído antes de fijarse.
7. `cp_medida.json` podría no guardar ninguna cifra de Chillán aunque el evento esté en la lista (evento descartado o no bajado).

### C05 (S34b choca con la ventana ciega de S36a)

1. Las líneas 55 a 56 y 68 a 76 de S34b podrían no pedir datos de Chillán, o pedirlos de fechas fuera de la ventana B.
2. La enmienda de S34b podría haber cambiado el plazo o la fuente.
3. La línea 72 de S36a podría prohibir menos de lo que se afirma (solo ciertas bandas, solo ciertas horas, solo la medida de S36a), o tener una excepción para S34b.
4. S34b podría usar un dato que no es el prohibido (por ejemplo, VOLCAT de SSEC o cámaras, y no L1b propio).
5. El plazo de S34b podría no ser fijo, o su regla podría decir que al vencer se prorroga en vez de cerrar NO DECIDIBLE.
6. El ESTADO.md de S34b podría ya reconocer el choque y resolverlo.
7. Las horas del día podrían no solaparse (S34b es de tarde; S36a podría ser de otra franja), y la ventana ciega podría estar definida por franja.

---

## Avisos sobre mi propio trabajo (léelos antes de los veredictos)

1. **Vi por accidente líneas sueltas del informe del que encontró, antes de escribir mis veredictos.** Un `git grep` mío con el patrón de ruta `docs/own_volcat/s4*` incluyó `s47_auditoria_fable/C/INFORME.md` y mostró diez líneas cortadas a 260 caracteres (32, 86, 88, 91, 92, 93, 220, 225, 263 y 302). De ahí supe que su veredicto de C01 era CONFIRMADO con gravedad 4 y que mencionaba la relectura 0,26 a 0,74. En ese momento yo ya había leído el criterio, el script y el informe de S39, y ya había anotado la convención del AUC y el 0,74. No vi su razonamiento sobre C02, C04 ni C05. Lo digo porque la separación que pidió la coordinadora quedó rota en esa parte, y un tercero tiene que saberlo.
2. **Vi cifras ya publicadas de Chillán de días dentro de la ventana ciega**, al leer documentos que sí podía leer: la fila P08 de `s39_control_positivo/resultados/diagnostico_tri_posterior.txt`, la tabla de `s38_viirs_verano/INFORME_B_camaras.md`, el `ESTADO.md` de S38 y una fila de `STATUS_HISTORICO.md` sobre los retro de S35a. No copio ninguna aquí y no las usé en ningún cálculo (mi cuenta de eventos de S39 excluye P08).
3. **Un `find` por nombre de archivo recorrió `D:\goes_notas` hasta cuatro niveles**, lo que incluye listar la carpeta `s36\s36a\B`. No imprimió nada de ahí y no abrió ningún archivo. Después listé sólo el nivel de arriba (`D:\goes_notas\s36\s36a`).

---

## Paso 2 y 3. Comprobación y veredictos

Rutas relativas a `docs/own_volcat/` salvo que se diga otra cosa. Los comandos se corren desde la raíz del repositorio.

### Resumen

| Afirmación | Veredicto | Gravedad (1 a 5) |
|---|---|---|
| C01. La vía de 8,4 µm se cerró con el signo al revés y S39 no llegó a ese cierre | **CONFIRMADO**, con dos precisiones | 4 |
| C02. S36a decide con Antuco, que S38d descartó, y no hay enmienda | **CONFIRMADO** | 4 |
| C04. Hay lecturas de Chillán dentro de la ventana que no están en la lista por declarar | **CONFIRMADO**, y la lista tiene más huecos | 3 |
| C05. S34b puede cerrarse NO DECIDIBLE por un choque de fechas con S36a | **CONFIRMADO EN PARTE** | 2 |

---

### C01. La vía de 8,4 µm se cerró con el signo al revés. CONFIRMADO, gravedad 4

**El fenómeno, primero.** La ceniza de silicato absorbe menos cerca de 8,5 µm que cerca de 11 µm. Una pluma de ceniza semitransparente y más fría que el suelo deja pasar más calor del suelo en 8,4 µm que en 11,2 µm. Por eso la resta "8,4 menos 11,2 µm" **sube** donde hay ceniza, respecto del mismo lugar despejado. El SO2 hace lo contrario: absorbe cerca de 8,6 µm y **baja** esa resta.

**Lo que dice la prueba B, tal como se escribió.** `pruebas_17_18nov/criterio_corrimiento_y_8p5_2026-11-17.md:28-36`:

- La señal es la anomalía de (BT8,5 menos BT11) respecto de la referencia despejada del propio píxel (línea 28-29).
- La métrica es el AUC definido como "probabilidad de que un píxel de huella tenga la anomalía **más negativa** que uno del nulo" (línea 30-31).
- "Apoya" si AUC es 0,70 o más. "Falsa" si AUC es menor que 0,60 (líneas 34-36).

El script hace lo mismo. `pruebas_17_18nov/scripts/prueba_AB.py:25` calcula `d85 = (b11 - b14)` de la escena menos lo mismo de la referencia, o sea 8,4 menos 11,2 µm (C11 menos C14). La función `auc` (líneas 48-54) devuelve P(huella < nulo). Lo comprobé con números al azar: una huella 0,9 desviaciones **más positiva** que el nulo da 0,256, y una más negativa da 0,73.

Con esa métrica, una pluma de ceniza real, que sube la resta, da AUC bajo 0,5 y la regla la rotula "Falsa", por fuerte que sea. **La prueba B, tal como se escribió, no podía ver una pluma de ceniza.** Sólo podía "apoyar" con una señal negativa, que es la dirección del SO2 o de un suelo más tibio.

**Los caminos que comprobé (lista del paso 1).**

1. *La línea citada dice otra cosa.* No. Dice lo de arriba. La copia del repositorio es idéntica al original de la sesión del 17-11 (`diff` contra `D:\goes_notas\local_f3a7d295\criterio_corrimiento_y_8p5_2026-11-17.md` y contra `prueba_AB.py`: sin diferencias).
2. *El signo depende de cómo se define la resta.* La prueba B y S39 usan la misma resta, 8,4 menos 11,2 µm (`prueba_AB.py:25`; encabezado de `s39_control_positivo/resultados/diagnostico_tri_posterior.txt`). No hay inversión de convención que salve el cierre.
3. *Trabaja en otro espacio (β o anomalía).* Trabaja en anomalía contra el despejado. Eso es correcto y es lo que hay que conservar (ver V01). El signo esperado de la anomalía en ceniza es positivo.
4. *El signo no es único en la física.* Es cierto en parte, y es mi primera precisión. Lo comprobé por cuatro vías independientes:
   - **Teoría, PDF local.** `Pavolonis_2010_CloudCompositionTheory.pdf`, Tabla 2: para andesita de radio efectivo 2 µm, β(8,5; 11) = 0,705 y β(12; 11) = 0,564. Un β menor que 1 quiere decir que la nube absorbe menos en 8,5 que en 11 µm. (Extraje el texto con `pdftotext -layout`.)
   - **Texto del autor, PDF local.** `Pavolonis_2020_RemoteSensingVolcanicAsh_GOESR_chapter.pdf`, sección del canal de 8,4 µm: en la imagen de falso color con la resta invertida (10,3 menos 8,4) la ceniza sale roja si hay poco SO2 y amarilla si hay mucho, y el SO2 solo sale verde. Rojo quiere decir resta invertida baja, o sea 8,4 relativamente tibio.
   - **Modelo propio del programa, en la geometría de Chillán.** `s36c_limite_rt/resultados/s36c_respuestas.json`, bloque `q1_masa_minima`, campo `senal_1gm2_K` del par `C11-C14`: positivo en los 80 casos de ceniza (primavera y verano, cumbre y corona, 1 y 2 km, cinco fracciones de cobertura, dos anchos de distribución) y negativo en los 40 de SO2. Con cobertura 0,3 la ceniza da de +0,9 a +1,6 K por g/m2 y el SO2 de -0,32 a -0,42 K. El agua y el hielo también salen positivos, cinco a diez veces menos por gramo. El propio informe lo dice (`s36c_limite_rt/INFORME.md:153-155`): C11 menos C14 es el par más sensible del modelo para ceniza, el SO2 lo empuja al revés, y "merece una prueba propia".
   - **Medida en erupciones reales.** `s39_control_positivo/resultados/diagnostico_tri_posterior.txt`. Mi tabulación, sin P08: de los 14 eventos con píxeles marcados, la mediana de 8,4 menos 11,2 µm queda **sobre** el despejado de control en 13 (de +0,5 a +6,6 K) y bajo él en 1 (M07, Popocatépetl 17-06-2019 de mañana, -1,5 K). En valor absoluto la resta es positiva sólo en 7 de 14.
   - La excepción cuenta: el signo no está garantizado para una pluma con mucho gas. Chillán emite gas y ceniza, y `h22_pluma_desprendida/INFORME.md:246-255` midió post hoc una resta 0,20 K **más baja** en la pluma desprendida del 14-11, explicada en su mayor parte por suelo tibio. Por eso la regla correcta no es "signo positivo" a secas sino una prueba de dos colas o con el signo declarado para cada agente.
5. *Un documento posterior ya lo corrigió.* No para el signo. Hay tres rebajas del cierre, todas por otra razón:
   - `vaac_londres/INFORME.md:127-131 y 179-183` (19-11) ya vio que en la huella el término de 8,4 µm se mueve 0,34 K en la dirección de la ceniza contra un control pareado, y pidió "un criterio nuevo". No dice que la métrica de B estuviera al revés.
   - `s33_auditoria/hallazgos.csv`, hallazgo 203 (01-12): H5 está "falsada" sin prueba válida, por el nulo nublado.
   - `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md:825-842` (salvedad del 07-12): pasa "la banda de 8,5 µm sola" a SIN NEGATIVO, por los controles con pluma.
   - Ninguna menciona el signo. Y la fila H5 (`POR_QUE...:761`) sigue diciendo "Falsada hoy, con la salvedad del nulo nublado", y la lista de la línea 844 sigue con "la banda de 8,5 µm sola" entre lo que no conviene repetir.
6. *Se cerró por otra razón independiente.* No. La única razón escrita es "AUC de 8,5 µm < 0,60" (`POR_QUE...:202`).
7. *S39 sólo tocó el código.* Así fue, y por eso "no llegó". `s39_control_positivo/INFORME.md` no nombra H5 ni la prueba B (`grep -n "H5\|prueba B" ...` no da nada). `POR_QUE...` no nombra S39 (`grep -n -i "S39\|control positivo"` sólo da dos filas de noviembre que hablan de otra cosa). Su último cambio de contenido es del 07-12, tres días antes de S39; el commit del 11-12 (`49e7b348`) sólo reescribe citas (lo leí línea por línea con `git show`).
8. *Las líneas citadas se corrieron.* No. Las líneas 201-205, 761, 835 y 843-847 dicen hoy lo que la afirmación les atribuye.

**¿Se puede releer el resultado guardado con el signo correcto, sin bajar datos?** Sí en el número, no en la conclusión.

- Lo único guardado de la prueba B son tres AUC (`POR_QUE...:201-202`): 0,50 para la resta 11 menos 12, **0,26** para la de 8,5 menos 11 y 0,05 para BT11. El script imprimía también las medianas (líneas 96-98) pero esa salida no se guardó, y los insumos están perdidos (`pruebas_17_18nov/LEEME.md`).
- Con valores continuos, la probabilidad de que la huella sea **más positiva** es 1 menos 0,26, o sea **0,74**. Eso cumple los dos umbrales que el propio criterio ponía para "apoya": 0,70 o más, y 0,10 o más por encima del 0,50 de la resta 11 menos 12.
- Pero no sirve como evidencia de ceniza. El nulo eran días nublados (BT11 de 9 a 25 K más frío, AUC 0,05), y la nube también mueve este par. El texto del 17-11 ya lo decía. Además S20c mostró después que los "días negativos" de noviembre tenían pluma.
- Una segunda cifra guardada apunta al mismo lado con mejor control: `vaac_londres/resultados/diagnostico.csv`, mediana de (10,8 menos 8,7) de 1,31 K en la huella contra 1,65 K en el control pareado por temperatura. Es +0,34 K en la resta 8,4 menos 10,8. Es chica: el ruido por cuadro de este par es 0,43 K (`s36c_limite_rt/INFORME.md:66`).
- **Para rehacerla de verdad hay material en disco de antes de la ventana.** `D:\goes_notas\local_f3a7d295\cache_rescatada\h3\cache` tiene 423 cuadros del 26-10 al 15-11 con `bt11`, `bt14` y `bt15` (abrí un archivo y sólo miré las claves). Falta reconstruir las huellas desde los PNG guardados. Eso es una medida nueva y pide criterio escrito antes; no la hice.

**Segunda precisión: la frase de la salvedad del 07-12 está al revés respecto de su fuente.** `POR_QUE...:835` da como argumento propio en contra que "el 8,4 µm baja igual sobre suelo silicatado (`vaac_londres/INFORME.md` §5, punto 1)". La fuente dice otra cosa (`vaac_londres/INFORME.md:127-131`): la pluma deja el 8,4 µm relativamente **más tibio**, que es "la dirección que predice la ceniza", y un aerosol o una nube delgada que tape el suelo silicatado empuja para el mismo lado. Es una advertencia de especificidad (no distingue ceniza de nube delgada), no una razón para decir que la banda no ve.

**Veredicto.** CONFIRMADO. La fila H5 se rotuló "falsada" con una métrica de una cola que mira hacia el lado contrario al de la ceniza. Leído con el signo de la ceniza, el mismo número cruza el umbral de "apoya" del propio criterio. S39 corrigió el código del panel y no tocó este cierre. Lo que **no** queda probado es que la banda vea la pluma de Chillán: el nulo era inválido, el SO2 puede cancelar la señal y una nube delgada la imita.

**Gravedad 4.** El par C11 menos C14 es, según el modelo del propio programa, el más sensible a la ceniza, y figura como "falsado" y como "no conviene repetir" en el documento madre. No es 5 porque tres documentos ya decían que el cierre no era válido y S36c ya pedía una prueba propia: lo nuevo es el signo, y que la relectura cambia el rótulo de "falsada" a "apoya, con nulo inválido".

---

### C02. S36a decide con Antuco, que S38d descartó. CONFIRMADO, gravedad 4

**Lo que encontré.**

- `s36a_repeticion_viento/criterio_2026-12-06.md:29`: "cumbres de control: Antuco y Longaví".
- Líneas 84-88: CONFIRMA exige p de Antuco B **mayor que 0,10**; NO SEPARA si alguno de los tres controles da 0,05 o menos; la línea 92 manda a NO DECIDIBLE si un control queda entre 0,05 y 0,10. **Antuco entra y decide**: por sí solo puede impedir el CONFIRMA. No es una mediana ni un voto.
- La lectura secundaria S1 de la enmienda 1 (`enmienda_1_2026-12-06.md`, líneas 32-33) compara a Chillán con el promedio de Antuco y Longaví el mismo día. Antuco pesa la mitad ahí también.
- `s38_viirs_verano/criterio_invierno_2026-12-09.md:21-24`: un control sirve si tiene menos de 1 % de agua en la corona. "Antuco queda fuera por (b) y se informa sin decidir."
- `s38_viirs_verano/resultados/s38_agua.json`: Antuco 90 celdas, 50,6 km2, 4,1 % de la corona de 3 a 20 km, rumbo medio 39° (NE). Chillán y Longaví, cero.
- `STATUS_HISTORICO.md:405` lo dejó como regla del programa al cerrar S38: "Antuco no se usa de control para cifras de rumbo (agua en la corona)". S36a es una cifra de rumbo (sotavento contra barlovento con el viento del día).
- **No hay enmienda que lo cambie.** S36a tiene dos enmiendas, las dos del 06-12, tres días antes de S38d. `git log --all --since=2026-12-08 -- docs/own_volcat/s36a_repeticion_viento/` sólo muestra conteos semanales, el commit de citas y el paso 0 de viento (el último, `71aed4fa` del 28-12, en la rama `claude/volcat-rutina`). El `ESTADO.md` de S36a no nombra el lago.

**Los caminos que comprobé.**

1. *Antuco se nombra pero no decide.* Refutado: decide (líneas 86-88 y 92).
2. *Hay otra enmienda.* No, en ninguna rama.
3. *S38d lo descartó para otra cosa.* En parte. La regla de S38d se escribió para VIIRS a 750 m y corona de 3 a 20 km; S36a usa GOES a 2 km y corona de 4 a 20 km con paralaje. Pero la cantidad física es la misma (la resta 11 menos 12 µm, ordenada por el viento del día), el lago está en las dos coronas y la regla general de `STATUS_HISTORICO.md:405` no distingue sensor. No medí la fracción de agua en la geometría exacta de S36a.
4. *La base por píxel cancela el lago.* No lo garantiza. La base quita lo fijo. Lo que hace disparar a un control es que la diferencia agua y tierra cambie de un día a otro con el tiempo que trae el viento. No encontré máscara de agua en `s35e_medir.py` ni en `s36a_medir.py` (`grep -i "agua\|lago\|laja\|water"`: nada). No revisé los módulos que importan.
5. *Antuco en la práctica no dispara.* Refutado con cifras fuera de la ventana. En la misma estadística de GOES, Antuco 2025 sin pluma dio p 0,021 (`s35e_rotacion_viento/resultados/s35e_resultado.json`). En VIIRS dio 0,026 en el verano A, 0,004 y 0,015 en las dos primaveras, y no disparó en los dos inviernos (`s38_viirs_verano/INFORME_A.md:36`, `INFORME_C_rumbo.md:20-22`, `INFORME_D_invierno.md:14`). Cuatro disparos en las siete medidas sin pluma que leí. Hay al menos una más que no leí, S36f en la primavera de 2026, donde según `s38_viirs_verano/criterio_2026-12-08.md:13-15` Antuco quedó en cero.

**Qué cambia.** Con la regla de hoy, si la pluma de Chillán da señal en B y Antuco dispara por su cuenta, el rótulo será NO SEPARA o NO DECIDIBLE, y esa medida no se repite. El sesgo va hacia **perder un resultado verdadero**, no hacia fabricar uno. Eso es menos grave que lo contrario, pero la prueba es de un solo tiro.

**Límite de mi veredicto.** Que el lago sea la causa no está probado. S38d lo dejó así: en invierno Antuco no disparó y "la explicación del lago queda sin apoyo ni refutación" (`INFORME_D_invierno.md:27-28`). La exclusión es una regla geográfica escrita antes de medir, no un mecanismo demostrado.

**El cambio más chico que lo arregla, antes de abrir la ventana.** Una enmienda 3 de S36a, escrita y empujada antes de calcular nada de B (el criterio lo permite, líneas 112-113), con una sola regla nueva: **el p de Antuco B pasa de decidir a informar**, en el rótulo de §6 y en S1, por la regla geográfica del 09-12. Deciden Chillán A y Longaví B.

**Riesgos de cambiar un control a esta altura.** Son reales y los ordeno por peso:

1. **Afloja la prueba a favor de la hipótesis, sabiendo cuál control dispara.** Quitar a Antuco hace más fácil el CONFIRMA, y se hace después de verlo disparar en otras pruebas. Lo que lo sostiene es que la regla geográfica se escribió el 09-12 para otra prueba y que nadie ha abierto GOES de B. Lo que lo debilita es el punto 2.
2. **Ya se sabe cómo se portaron Chillán, Antuco y Longaví en los primeros 13 días de B con otro sensor** (S38b, ver C04 y V02). Quien escriba la enmienda conoce ese resultado. Hay que declararlo en la enmienda misma.
3. **Longaví puede quedar como único control de la misma ventana y casi sin poder.** El paso 0 sólo exige variedad de rumbos a Chillán (criterio §5). Al 27-12, con 33 de 68 días, Longaví tiene 2 días con viento fuera del SE, Chillán 3 y Antuco 5 (`git show 71aed4fa:docs/own_volcat/s36a_repeticion_viento/resultados/s36a_paso0_B.json`, sólo viento). Un control cuyo viento casi no cambia de rumbo tiene poco con qué mostrar un artefacto ordenado por el viento: su "p mayor que 0,10" diría poco. Ver V03.
4. **Si lo de Antuco no es el lago sino meteorología que también toca a Chillán**, sacarlo quita la única alarma. El cierre de S36 se apoyó justo en eso ("Antuco sin pluma muestra más", `STATUS_HISTORICO.md:620`).
5. **S1 cambia de diseño** (una vecina en vez de dos) y su línea base roja en A hay que correrla de nuevo con la definición nueva antes de B. A está armada y no es ciega.

**Lo que yo le pondría a esa enmienda para que el riesgo sea aceptable** (la decisión es del dueño del proyecto):

- Informar los **dos** rótulos, el de la regla original y el de la enmendada, y dejar escrito desde ya cuál es el principal.
- Declarar dentro de la enmienda lo que ya se vio de B (C04).
- Pedirle a Longaví B el mismo mínimo de rumbos que a Chillán, o rotular "control sin rumbos" si no llega.

**Alternativa que no toca la regla:** dejar a Antuco decidiendo y agregar una lectura secundaria pre-registrada "con controles por geografía". No arregla el rótulo principal, pero no afloja nada. **Alternativa más grande:** mantener a Antuco y enmascarar los píxeles del lago; pide código nuevo y una línea base en A, y su efecto no se conoce.

**Gravedad 4.** Prueba de un tiro, control que el propio programa declaró no apto, y nada escrito que lo resuelva a 35 días de la medida. No es 5 porque el error va hacia el lado conservador y porque el arreglo también tiene costo.

---

### C04. Lecturas de Chillán dentro de la ventana que no están declaradas. CONFIRMADO, gravedad 3

**La lista por declarar.** Está repartida en cuatro bloques de `STATUS.md`: líneas 78-79 (S46), 169-170 (S45), 241-244 (26-12) y 326-329 (25-12). Nombra: una detección de calor del 19-12 y vistas de la app, el conteo de VOLCAT, conteos de la serie FRP de fines de diciembre, la señal de VOLCAT del 26 y 27-12 y el fondo infrarrojo de sus PNG. `grep -n -i "declar" STATUS_HISTORICO.md` no da ninguna entrada sobre la prueba ciega. **Ni S39 ni S38b aparecen** (`grep -n -i "P08\|S38b" STATUS.md`: nada).

**S39, evento P08.**

- `s39_control_positivo/eventos.csv:9`: P08, Nevados de Chillán, 27-11-2026, 12:22 UTC. Es Chillán y es un día de B.
- Qué se leyó: `s39_control_positivo/scripts/cp_comun.py:16` fija las bandas 11, 14 y 15 de GOES L1b; el criterio (§4) fija la ventana de la hora del evento a tres horas después, en un recuadro de 110 km. Los 7 días de control van de 21 a 15 días antes, o sea del 06 al 12-11, fuera de la ventana. Lo que cae dentro es el tramo del 27-11.
- Ese tramo pisa la franja que S36a eligió (13:00 a 18:00 UTC, `s36a_repeticion_viento/ESTADO.md`) y usa las mismas dos bandas que S36a (C14 y C15), más C11.
- Qué quedó publicado: `resultados/cp_medida.json` tiene la entrada `/eventos/P08` (comprobé que existe y sus claves, sin leer valores) y `resultados/diagnostico_tri_posterior.txt` tiene una fila P08 con estadísticas de sus píxeles.
- Cuándo: medida del 10-12 (`1fc65596`), cuatro días después del criterio de S36a.
- El programa ya sabe que P08 está dentro: `s43c_minimo_altura/CRITERIO.md:22` lo deja fuera "porque es posterior al 24-11-2026". Pero la lectura original no se anotó. El mismo bloque de `STATUS_HISTORICO.md` que informa el control positivo dice "S36a ciega: intacta" (línea 289), con la definición angosta (no se armó el cubo de B).

**S38b, VIIRS del 25-11 al 07-12.**

- `s38_viirs_verano/INFORME_B_camaras.md:12` da el tramo de fechas; la línea 24 es la fila de Chillán B de una prueba post hoc.
- Qué se leyó: la resta M15 menos M16 de VIIRS (11 menos 12 µm) sobre Chillán, Antuco y Longaví, pasada por pasada, con mapas (`s38_viirs_verano/camaras/mapas`) y una tabla (`resultados/s38_camaras_B.json`).
- Fue una decisión explícita del dueño del proyecto el 08-12 (`criterio_camaras_2026-12-08.md:3-16`), que cancelaba la repetición ciega **de VIIRS**. Ese documento no nombra a S36a (`grep -n "S36a"` sobre los dos archivos de S38b: nada), aunque el criterio de S38 dice que sus ventanas "son las de S36a, a propósito" (`criterio_2026-12-08.md:52`).
- Es más que una lectura. Ver V02.

**Los caminos que comprobé.**

1. *Otro volcán u otra fecha.* No: es Chillán, 27-11-2026, y Chillán del 25-11 al 07-12.
2. *La ventana ciega cubre otra cosa.* **En su letra, sí.** `s36a_repeticion_viento/criterio_2026-12-06.md:67-69` prohíbe calcular A_p, D o T de B y mirar "una imagen de B", y la línea 72 deja pasar a S35a porque lee GOES de su propia carpeta. Con esa letra, S39 y S38b no rompen la ceguera: los cubos de B no se han armado (hoy no hay ningún `*_B.npz` en el nivel de arriba de `D:\goes_notas\s36\s36a`). Lo que no cumplen es la norma más ancha que el programa aplica desde el 25-12: "nada de GOES posterior al 24-11-2026" (`s42a_c05/criterio_2026-12-25.md:105`, `s42d_pulsos/criterio_2026-12-25.md:90`) y "no leas L1b, BTD, Ash RGB ni ACMF de Chillán" (`STATUS.md:192`). Con esa norma, que es la que usa la lista por declarar, las dos lecturas faltan.
3. *Ya están declaradas con otro nombre.* No.
4. *La ventana empezó después.* No: B parte el 25-11 desde el criterio original.
5. *Son anteriores al criterio.* No: 08-12 y 10-12, después del 06-12.
6. *No quedó cifra guardada.* Quedó, en los dos casos.

**Veredicto.** CONFIRMADO. Las dos lecturas existen, son de Chillán, caen en B, son posteriores al criterio y no están en la lista. La ceguera de S36a en su letra sigue intacta.

**Gravedad 3.** La medida de S36a es mecánica (el código se niega antes del 01-02 y la regla está fija), así que estas lecturas no pueden mover su número. Pueden mover decisiones alrededor: si se alarga la ventana, y sobre todo cualquier enmienda (C02). Si se enmienda S36a sin declarar esto, yo lo subiría a 4. El arreglo cuesta dos líneas.

---

### C05. S34b y la ventana de S36a. CONFIRMADO EN PARTE, gravedad 2

**Lo que sí se sostiene.**

- El gatillo de S34b necesita un dato GOES de Chillán de días de B. `s34b_tarde_por_dia/criterio_2026-12-02.md:69-71`: un día cuenta si su clase es CON o SIN **y** la compuerta de nubes del anillo, "que sale sólo de la ACMF", se cumple en 6 cuadros de la franja. Los días son del 28-11 en adelante (línea 35).
- La medida necesita L1b C14 y C15 y ACMF de esos mismos días (líneas 55-56).
- El plazo del gatillo es el 31-01-2027 (línea 76). La medida de S36a parte el 01-02-2027.
- Nadie escribió cómo se ordenan. `grep -rn "S34b\|vía 3"` en la carpeta de S36a y `grep -rn "S36a"` en la de S34b no dan nada. La línea 72 del criterio de S36a sólo deja pasar a S35a.
- El `ESTADO.md` de S34b tiene escrito el orden que choca (§4, última línea): "cuando haya 6 CON y 6 SIN por clase, bajar ACMF de esos días y ver la compuerta (gatillo); recién ahí L1b y la medida única". Si eso ocurre en enero, se leen ACMF y L1b de Chillán dentro de la ventana.

**Lo que no se sostiene.**

1. **La línea 72 de S36a no prohíbe.** Dice que S35a no se ve afectada. La ceguera escrita (líneas 67-69) cubre los cubos y las cantidades de S36a. La prohibición ancha existe como práctica desde el 25-12 (ver C04, camino 2), no como regla que alcance a S34b. El choque es con esa práctica.
2. **La medida de S34b no tiene plazo.** Línea 73: usa los días hasta D* "aunque se mida más tarde". Puede hacerse el 01-02 o después, detrás de S36a.
3. **El NO DECIDIBLE no es forzoso.** La línea 76 dice "si el gatillo no **se cumple** al 31-01-2027". Que se cumpla es un hecho de los días, y D* es "el primer día en que se cumple". La ACMF y el L1b quedan en S3 de NOAA sin fecha de borrado, y los PNG de VOLCAT, que sí se borran, se cosechan cada semana. Se puede revisar la compuerta el 01-02, con los días hasta el 31-01, sin tocar la ventana y sin enmienda. Sólo una lectura estricta ("hay que haberlo verificado antes del 31-01") fuerza el cierre.
4. **Lo que hoy empuja a S34b al NO DECIDIBLE es otra cosa.** Al 20-12 el conteo por clase va en 2 CON y 6 SIN, y pide 6 y 6 (`s34b_tarde_por_dia/ESTADO.md`, bloque del 20-12). El lado CON no sube desde el 03-12.

**Qué no pude ver.** Las instrucciones de la tarea semanal están fuera del repositorio (`STATUS_HISTORICO.md:545` da la ruta, dentro de `C:\Users\nmend\.claude`). No las abrí. No sé qué hace la rutina si el conteo llega a 6 y 6. **SIN DATO** en esa parte.

**Veredicto.** CONFIRMADO EN PARTE. Es cierto que hay un cruce de fechas sin resolver por escrito y que el paso siguiente anotado en S34b leería datos de la ventana. No es cierto que S36a lo prohíba en su texto, ni que la medida tenga plazo, ni que el cierre NO DECIDIBLE sea la consecuencia necesaria. El riesgo real es el contrario: que alguien siga el `ESTADO.md` y lea ACMF y L1b de Chillán en enero.

**Gravedad 2.** Se arregla con una nota de tres líneas en el `ESTADO.md` de S34b: la compuerta y la medida se revisan desde el 01-02-2027, después de S36a, con los días hasta el 31-01.

---

## Paso 4. Hallazgos propios

### V01. El signo que importa es el de la anomalía, no el de la resta cruda (gravedad 3)

En las erupciones de S39 la resta cruda 8,4 menos 11,2 µm sólo es positiva en 7 de los 14 eventos con píxeles (sin P08). Lo que es casi constante es que queda **sobre el despejado del mismo volcán** (13 de 14), porque el suelo despejado ya parte entre -1,1 y -5,7 K (`diagnostico_tri_posterior.txt`, columna `despejado_ctrl`). M01 (Chillán 2020) tiene la resta en -3,9 K con un despejado en -4,3 K: es ceniza con resta negativa. Si alguien reabre la vía con una regla de "8,4 más tibio que 11,2", repite el error de la prueba tri-espectral con el signo cambiado. La prueba B hacía bien esa parte (medía contra la referencia del propio píxel). Lo que hay que cambiar es la cola, no el diseño.
Cómo repetirlo: leer el archivo y restar la columna `despejado_ctrl` a la mediana de cada fila con píxeles.

### V02. S38b no fue sólo una lectura: probó la misma hipótesis de S36a sobre los primeros 13 días de B (gravedad 4 si S36a se enmienda, 3 si no)

`s38_viirs_verano/INFORME_B_camaras.md:17-35` trae una prueba post hoc de si el lado frío de la corona sigue al viento, con una fila para Chillán B, una para Antuco B y una para Longaví B, y su lectura. Es la pregunta de S36a, en días de B, con la misma resta de bandas en otro sensor, y el resultado está también en `STATUS_HISTORICO.md:341`. No copio las cifras. La consecuencia: desde el 08-12, cualquier decisión sobre S36a (alargar, enmendar, cambiar un control) la toma alguien que conoce ese resultado, incluido cómo se portó Antuco. Esto une C02 con C04: la enmienda que arregla C02 tiene que declarar S38b.

### V03. El paso 0 de S36a no le pide variedad de rumbos a los controles (gravedad 3)

`s36a_repeticion_viento/criterio_2026-12-06.md:77-80` exige 25 días con viento y 8 fuera del SE sólo a Chillán A y B. La regla de decisión trata un "p mayor que 0,10" de un control como prueba de que la meteorología no produce el efecto. Con el viento casi siempre hacia el SE, permutar el viento entre días cambia poco, y el control tiene poco poder para mostrar un artefacto. Al 27-12: Longaví 2 días fuera del SE de 33, Antuco 5, Chillán 3 (rama `claude/volcat-rutina`, `71aed4fa`, sólo viento). De paso: Chillán lleva 3 de los 8 que necesita con la mitad de la ventana corrida, así que lo más probable hoy es el alargue al 28-02 o NO DECIDIBLE por pocos rumbos. El criterio sólo calcula poder para Chillán A; no hay poder de los controles.

### V04. La lista por declarar no tiene un lugar único y le faltan más entradas (gravedad 2)

Está repartida en cuatro bloques de `STATUS.md` que se encadenan con "además de lo de S45". Además de S39 y S38b, encontré:

- **S42b** vio mosaicos de METimage en SLIDER del 09 al 24-12 "para ubicar la costa y la hora" (`s42b_polares/criterio_pulsos_2026-12-25.md:3-4`; `INFORME.md:55` dice que bajó tiles de 13 días). Son imágenes infrarrojas polares que cubren la zona. No verifiqué qué muestra cada una.
- **Los días 25 a 27-11 ya se habían medido con GOES antes de escribir S36a**: S32a corrió las tres confirmaciones "en los días nuevos 25 a 27-11" el 28-11 (`STATUS_HISTORICO.md:1034-1039`), y el criterio de S34b cita esos valores en su §0. El criterio de S36a sólo dice que ningún día de B entró en S35e (línea 35). No es una falta contra la ceguera, porque es anterior, pero es conocimiento previo de tres días de B que la declaración debería nombrar.
- **S35a** lee GOES de Chillán en pasadas del 25-11 en adelante. Está permitido por la línea 72 del criterio y documentado en su carpeta. Lo anoto para que la declaración final sea una sola lista completa.

Sugerencia: un archivo `DECLARACION_B.md` en la carpeta de S36a, con una fila por lectura (quién, cuándo, qué dato, qué quedó publicado).

### V05. La frase "el 8,4 µm baja igual sobre suelo silicatado" de la salvedad del 07-12 invierte su fuente (gravedad 2)

Detalle en C01, segunda precisión. `POR_QUE...:835` contra `vaac_londres/INFORME.md:127-131`. Cuenta aparte porque esa frase es hoy el único argumento escrito "propio" contra la vía, y no dice lo que dice su cita.

---

## Comparación con el informe del que encontró (escrita después de los veredictos)

Leí `docs/own_volcat/s47_auditoria_fable/C/INFORME.md` (líneas 86 a 128) recién con los cuatro veredictos de arriba ya escritos, salvo las diez líneas sueltas que confieso en los avisos. No cambié ningún veredicto ni gravedad después de leerlo. Lo que sigue son las diferencias.

| | Quien encontró | Yo | Dónde diferimos |
|---|---|---|---|
| C01 | CONFIRMADO, gravedad 4 | CONFIRMADO, gravedad 4 | En nada de fondo. Su cuenta de S39 (13 de 14 sobre el despejado, sin P08) coincide con la mía, hecha aparte. |
| C02 | CONFIRMADO en documentos, efecto SIN DATO, gravedad 4 | CONFIRMADO, gravedad 4 | Mismo arreglo propuesto. Yo agrego dos riesgos que su texto no trae (abajo). |
| C04 | CONFIRMADO, gravedad 3 | CONFIRMADO, gravedad 3 | Él trae una cita que yo no tenía y que refuerza el hallazgo (abajo). Yo agrego más huecos de la lista (V04). |
| C05 | CONFIRMADO en documentos, gravedad 3 | CONFIRMADO EN PARTE, gravedad 2 | En el rótulo y en la gravedad, no en los hechos. |

**C01. Lo que yo agrego.**
- El 0,74 no sólo "apunta hacia la ceniza": cruza los dos umbrales que el criterio del 17-11 ponía para "apoya". Él dice, y coincido, que no prueba ceniza por el nulo nublado.
- En valor absoluto la resta es positiva sólo en 7 de 14 eventos (V01). Su texto dice "más tibia" y su vía 1 ya habla de "contra el fondo propio"; lo dejo explícito porque una regla de signo absoluto repetiría el error.
- La frase de `POR_QUE...:835` no es sólo una rebaja que no llegó: invierte lo que dice su fuente (V05). Él la cita sin marcar eso.
- La comprobación física por fuentes del repositorio que él no cita: Tabla 2 de Pavolonis 2010 y el capítulo de 2020.
- Hay 423 cuadros con C11 de antes de la ventana en el caché rescatado, por si se decide rehacer la prueba sin bajar nada de 2026.

**C02. Lo que yo agrego.**
- `STATUS_HISTORICO.md:405` ya tenía la regla general ("Antuco no se usa de control para cifras de rumbo"). El incumplimiento es contra una regla escrita del programa, no sólo contra el criterio de otra prueba.
- El riesgo de Longaví (V03): si Antuco sale, el único control de la misma ventana tiene, al 27-12, 2 días de 33 con viento fuera del SE.
- Que el lago sea la causa no está probado (S38d lo dice), así que sacar a Antuco también puede quitar una alarma real.
- Él dice además que S42b excluye a Antuco. Lo comprobé después: es cierto (`s42b_polares/criterio_pulsos_2026-12-25.md:84`, `criterio_mersi3_2026-12-25.md:112`). Refuerza que la regla geográfica es práctica del programa.
- Él cita la cifra de S38b para Antuco B. Yo no la copio (es de la ventana), pero coincido en que hay que declararla en la enmienda.

**C04. Lo que él trae y yo no tenía.** `s36e_viirs/criterio.md:108-110` (06-12) dice que no se usa nada posterior al 24-11 porque, "aunque VIIRS no es GOES, saber qué días de ese tramo tienen pluma visible contaminaría la lectura ciega de S36a". Lo comprobé: la cita es exacta. Esto corrige una frase mía de C04 (camino 2): escribí que la norma ancha rige "desde el 25-12". En realidad ya estaba escrita el 06-12, dos días antes de que S38b abriera VIIRS de B. Mi veredicto no cambia, pero el hallazgo queda más firme de lo que yo lo dejé: S38b contradijo una cautela escrita 48 horas antes en la carpeta vecina. Mantengo la gravedad en 3 por la misma razón que él da: las lecturas son posteriores a la regla de S36a y no pudieron elegirla.

**C05. Por qué quedo en "en parte" y gravedad 2.** Los hechos que él lista son los mismos que yo encontré, y él mismo escribe la salida ("aunque se mida más tarde"). La diferencia es de lectura:
- La afirmación que recibí dice que la ventana de S36a "prohíbe" y cita la línea 72 de su criterio. Esa línea no prohíbe nada. La regla que sí prohíbe está en las instrucciones de sesión de `STATUS.md:106-107` (que él cita y yo no había visto; yo había citado `STATUS.md:192` y los criterios de S42). Es una regla vigente, pero no es parte de ningún criterio pre-registrado.
- "Puede cerrarse NO DECIDIBLE" sólo ocurre si alguien lee "no se cumple al 31-01" como "no se verificó al 31-01". El texto no dice eso.
- El riesgo que yo veo más cerca es el inverso: que la rutina o una sesión siga el `ESTADO.md` de S34b y lea ACMF y L1b en enero.
- Con el conteo en 2 CON de 6, el NO DECIDIBLE más probable no viene del choque.
Si el dueño del proyecto prefiere su 3, no lo discuto: el arreglo es el mismo y cuesta tres líneas.

**Lo que no comparé.** Sólo leí de su informe las entradas C01, C02, C04 y C05, y de pasada C03 al ubicar las líneas. No revisé sus vías propuestas ni sus scripts.

---

## Lo que no hice

- No rehice la prueba B con el caché rescatado. Es una medida nueva y pide criterio antes.
- No medí el agua de la corona de Antuco en la geometría de GOES.
- No leí las instrucciones de la tarea programada (fuera del repositorio).
- No comprobé el contenido de los mosaicos de S42b.
- No corrí la suite de pruebas: no cambié código.

## Comandos principales, para repetir

```
# C01
sed -n 26,37p docs/own_volcat/pruebas_17_18nov/criterio_corrimiento_y_8p5_2026-11-17.md
sed -n 16,26p docs/own_volcat/pruebas_17_18nov/scripts/prueba_AB.py ; sed -n 48,55p (mismo archivo)
sed -n 201,205p docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md ; sed -n 761p ; sed -n 825,847p
grep -n -i "S39\|control positivo" docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md
git log --format='%h %ad %s' --date=short -3 -- docs/own_volcat/POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md
cat docs/own_volcat/s39_control_positivo/resultados/diagnostico_tri_posterior.txt   (ojo: la fila P08 es de la ventana)
python: json de s36c_limite_rt/resultados/s36c_respuestas.json, claves con "|C11-C14|", campo senal_1gm2_K, contar signo por especie
pdftotext -layout docs/own_volcat/Pavolonis_2010_CloudCompositionTheory.pdf  (Tabla 2)
sed -n 108,131p y 175,183p docs/own_volcat/vaac_londres/INFORME.md

# C02
sed -n 29p y 84,93p docs/own_volcat/s36a_repeticion_viento/criterio_2026-12-06.md
sed -n 19,24p docs/own_volcat/s38_viirs_verano/criterio_invierno_2026-12-09.md
cat docs/own_volcat/s38_viirs_verano/resultados/s38_agua.json
sed -n 405p STATUS_HISTORICO.md
git log --all --since=2026-12-08 --format='%h %ad %s' --date=short -- docs/own_volcat/s36a_repeticion_viento/
git show 71aed4fa:docs/own_volcat/s36a_repeticion_viento/resultados/s36a_paso0_B.json   (sólo viento)

# C04
sed -n 9p docs/own_volcat/s39_control_positivo/eventos.csv
grep -n "BANDAS" docs/own_volcat/s39_control_positivo/scripts/cp_comun.py
sed -n 3,16p docs/own_volcat/s38_viirs_verano/criterio_camaras_2026-12-08.md
grep -n -i "declarar\|ciega" STATUS.md ; grep -n -i "P08\|S38b" STATUS.md
sed -n 22p docs/own_volcat/s43c_minimo_altura/CRITERIO.md
ls D:/goes_notas/s36/s36a      (sólo el nivel de arriba)

# C05
sed -n 53,76p docs/own_volcat/s34b_tarde_por_dia/criterio_2026-12-02.md
tail -3 docs/own_volcat/s34b_tarde_por_dia/ESTADO.md
grep -rn "S36a" docs/own_volcat/s34b_tarde_por_dia/ ; grep -rn "S34b" docs/own_volcat/s36a_repeticion_viento/
```
