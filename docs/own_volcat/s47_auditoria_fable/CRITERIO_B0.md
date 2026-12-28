# Criterio del frente B, paso 0: ¿puede el lector ver una pluma puesta a propósito?

Escrito por la coordinadora S47 el 28-12-2026, antes de bajar imágenes, dibujar plumas o lanzar al lector. Nicolás aprobó este paso y sus dos cortes
(8 de 10 y 1 de 10) el 28-12-2026. Los cortes son convención nuestra, sin referencia. No se usa ninguna imagen de 2026.

**Pregunta.** Un lector (Fable 5.2) mira secuencias de GOES-19 sin fecha ni lugar. ¿Encuentra una pluma clara y se calla cuando no hay?

**Secuencias.** 30, de 30 días distintos de 2025 (21-09 al 21-11), Nevados de Chillán, 2 horas cada una: 7 cuadros, uno cada 20 minutos.
Inicio entre las 14:00 y las 19:00 UTC. Se sortean entre las ventanas con 60 % o más de píxeles despejados a 4 a 25 km del cráter (máscara de
nube de NOAA) y viento GFS de 3 m/s o más a 4,5 km. La sortea un programa; la coordinadora no las mira antes de la lectura, salvo una de prueba
que no entra a la cuenta.

| Grupo | Cuántas | Pluma puesta |
|---|---|---|
| Limpias | 10 | ninguna |
| **Clara** | 10 | desde el cráter, 15 km de largo, 2 km de ancho al salir y unos 6 al final: llena píxeles completos |
| Del tamaño real | 10 | 4 km de largo y menos de 2 de ancho: llena parte de un píxel, como la del 25-10 y el 08-11-2026 (f de 0,18 y 0,43, S20b) |

**Física de la pluma.** Va hacia donde sopla el viento GFS de esa hora a 4,5 km, con la temperatura del aire a esa altura, y se dibuja donde el
satélite la vería (paralaje incluida). Emisividad 0,5 en 11,2 µm y razón de absorción 0,7 en 12,3 µm (S20b §1.4); en 10,3 µm, la razón que da 1,5 veces la
señal de 11,2 menos 12,3 (S36c). En 0,64 y 1,6 µm: deja pasar 0,47 de la luz del suelo y suma 0,109 (S21b §1.3, medido con Landsat). Entre cuadros
cambia un poco de largo y de rumbo.

**Lo que ve el lector.** Dos láminas por secuencia: infrarrojo (11,2; 11,2 menos 12,3; 10,3 menos 12,3 µm) y luz reflejada (0,64 y 1,6 µm). Siete cuadros
y la mediana de la secuencia. La misma escala en las 30: percentiles 1 y 99 de las secuencias sin pluma. Recorte de unos 60 km, el cráter
marcado en los bordes. Sin fecha, hora, nombre ni cantidad de plumas.

**Acierto.** Responde que hay pluma y su rumbo queda a 45° o menos del puesto. **Falsa:** responde que hay pluma en una limpia.

**Compuerta.** PASA si acierta 8 o más de las 10 claras y marca 1 o menos de las 10 limpias. Si no, NO PASA: el lector no sirve y no se mira 2026.

**Informativo, no decide la compuerta.** Aciertos en el grupo del tamaño real. Si son menos de 5 de 10, el paso 1 tendría poco poder para la pluma que de
verdad hay en Chillán, y la recomendación a Nicolás será no hacerlo aunque la compuerta pase. El paso 1 no está aprobado.

**Una sola lectura.** No se cambia la escala, el tamaño ni la pluma para pasar. La clave (qué secuencia lleva qué) se guarda fuera del repositorio y su
sha256 se sube antes de lanzar al lector.

**Límites.** La pluma dibujada es más ordenada que una real. Diez casos por grupo dan un intervalo ancho: con 8 de 10, el 95 % va de 44 a 97 %.
Que 2025 esté sin pluma es el supuesto del programa; si la hubo en alguna secuencia, contaría como falsa.

## Enmienda 1, 28-12-2026, antes de armar las láminas y de la lectura

- El scan del 21-10-2025 a las 14:40 UTC no existe en el archivo de NOAA para 10,3 y 11,2 µm. Su secuencia sale y entra la siguiente del mismo
  sorteo. Nadie vio ninguna de las dos.
- El recorte mide unos 60 km de ancho por 80 de alto, no 60 por lado: el píxel del satélite es más alto que ancho en Chile. Se dibuja con esa forma.
- La pluma del tamaño real llena hasta 0,33 a 0,48 de un píxel en la secuencia de prueba, parecido a los 0,43 del 08-11-2026.
- sha256 de la clave, antes de la lectura: `020930e8572b6497b88e0ec63ca35ce46200c3bc3bc7ce17b70adfdff374d172`.
