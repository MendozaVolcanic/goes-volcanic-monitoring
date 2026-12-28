# S46: ¿avisar de objetos VOLCAT a más de 10 km del cráter?

Escrito el 28-12-2026 (UTC) antes de medir. Medición aprobada por Nicolás el 27-12-2026. No cambia el panel.

**Por qué.** El lector (`src/process/volcat_deteccion.py`) sólo cuenta el objeto que toca un disco de 10 km alrededor del cráter
(`SEED_RADIUS_KM`). Una pluma ya desprendida queda fuera y el panel dice "sin detección" en verde. Un disco más grande también
atrapa más nubes. Aquí se mide cuántas.

**Datos.** PNG Ash_Height de VOLCAT, sector Chile_Central_2_km, guardados en disco: del 26-10 al 20-12-2026. Sólo días con 72 cuadros o más.
No se lee L1b, BTD, Ash RGB ni máscara de nube.

**Controles.** Los volcanes chilenos del sector, menos cuatro: Nevados de Chillán (emite), Nevado de Longaví y Antuco (a menos de 80 km de
Chillán: su pluma puede entrar en el disco) y Villarrica (desgasificación propia). Un aviso en los demás cuenta como falsa alarma. Límite:
no hay registro de cámaras de cada uno, así que "falsa" es un supuesto.

**Regla medida.** La de producción completa (unión a 6 km, área de 12 a 2.000 km², manto), cambiando sólo el radio: 10 (actual), 15, 20, 30 y 40 km.
Variante: además, aviso en 2 cuadros o más dentro de 30 min.

**Medida.** Unidad = día. Porcentaje de volcán-días con al menos un aviso, con intervalo del 95 % remuestreando días enteros, y días del sector
con al menos un aviso.

**Criterio.** Un radio se recomienda sólo si cumple las dos:
1. sube las falsas alarmas a lo más 1 punto sobre el radio de 10 km (1 volcán-día de cada 100; con 44 volcanes, un aviso falso más cada dos días);
2. avisa al menos en un cuadro de cada uno de los dos objetos del 27-12-2026 que se alejaron de Chillán (15:20 a 16:20 y 22:00 a 23:00 UTC).

El límite de 1 punto es nuestro, sin referencia. Los objetos del 27-12 ya se habían medido antes de escribir esto (12 a 16 km² en su mejor cuadro),
no están confirmados como pluma y no sirven para estimar aciertos. Para Chillán, de 26-10 a 24-11 se informa cuántos cuadros se ganan, sin criterio.
