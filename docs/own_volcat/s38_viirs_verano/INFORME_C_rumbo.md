# S38c: ¿el lado más frío sigue al viento? Primavera, fuera de la muestra que lo sugirió. Informe, 08-12-2026

Criterio `criterio_rumbo_primavera_2026-12-08.md` (`52b27f5`), poder commiteado antes de medir (`9e916d8`), medida
única `resultados/s38c_resultado.json` (`dcf3d04`). Código `scripts/s38_rumbo.py`.

**Rótulo: NO SEPARA.** Chillán 2026 sigue al viento con fuerza, Chillán 2025 sin pluma no, pero Antuco, que no tiene
pluma, también lo sigue, y eso basta por la regla escrita para no atribuirlo a la pluma.

## Para geólogo

La idea salió del verano (S38b): el sector más frío de la corona de Chillán, en la diferencia 11 menos 12 µm de VIIRS,
apuntaba hacia donde sopla el viento. Se probó con otra estación, la primavera, que nunca se había mirado con esta cifra,
con el día como unidad y el viento de otro día como nulo. La prueba tenía poder de sobra: con una pluma falsa de 1 K la
encuentra 94 de cada 100 veces (59 con 0,5 K).

| Primavera, rumbo más frío del día contra el viento del día | Días | Diferencia mediana | Azar | p |
|---|---|---|---|---|
| **Chillán 2026 (con pluma)** | 33 | **58°** | 91° | **0,001** |
| Chillán 2025 (sin pluma) | 51 | 100° | 89° | 0,93 |
| **Antuco 2026 (sin pluma)** | 32 | **65°** | 101° | **0,004** |
| Longaví 2026 | 30 | 73° | 75° | 0,45 |
| Antuco 2025 (informativo) | 50 | 74° | 92° | 0,015 |
| Longaví 2025 (informativo) | 49 | 86° | 80° | 0,81 |

**Cómo se lee.** En Chillán el cambio de un año a otro es claro: en 2025, sin pluma, el lado frío apuntaba a cualquier
parte; en 2026 apunta hacia el viento. Es lo que haría la pluma. Pero Antuco, sin pluma, hace lo mismo los dos años:
algo del lugar o del tiempo, que el viento ordena, produce la misma firma en otro volcán. **Sospecha, no medida:** la
Laguna del Laja está pegada al E y NE de Antuco, dentro de la corona, y el agua y la tierra responden distinto al viento;
Chillán no tiene un lago así. Si fuera eso, Antuco sería un mal control para esta cifra y Longaví (sin lago, p 0,45 y
0,81) el bueno; pero cambiar de control después de ver el resultado no vale: queda escrito como pregunta para una
prueba nueva.

## Lo que dicen los dos días con verdad fina (excluidos de la cuenta)

- 25-10: el lado más frío apunta a **180°**; ECOSTRESS vio la pluma entre 180° y 210°. Viento GFS a 149°.
- 08-11: apunta a **150°**, con el viento a 147°.

El rumbo acierta. Lo que no alcanza es la magnitud: −0,4 a −0,55 K.

## Mapas por pasada de la primavera (para las cámaras)

Con la regla de S38b y su umbral de primavera (−1,34 K, fijado con 2025): de 154 pasadas, 60 evaluables, **ninguna
marca**, tampoco las de los días con verdad fina. Por pasada, la pluma pesa unos 0,5 K y lo normal de un día sin pluma
llega a 1,3 K: **VIIRS no detecta la pluma pasada por pasada con esta regla.** Lo que sí puede servir es el rumbo del
lado más frío (la cuña gris punteada de cada mapa): si en las cámaras la pluma va hacia ese lado más seguido que por
azar, el rumbo lleva información aunque la magnitud no alcance. Página: `camaras_primavera/index.html`.

## Qué sigue

- La verdad de Nicolás con las cámaras, ahora para dos páginas (verano y primavera), mirando sobre todo el rumbo.
- Prueba nueva, pre-registrada: la misma cifra con Longaví como control y una regla escrita para excluir controles con
  agua en la corona, medida en días que todavía no se miran (el resto del verano). No se hace sin el sí de Nicolás.
