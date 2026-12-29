# Criterio del frente C: revisar los cierres de S34 a S46

Escrito por la coordinadora S47 el 28-12-2026, antes de lanzar al auditor. Sólo lectura.

**Población.** Todas las carpetas de `docs/own_volcat/` desde s33b hasta s46, y las diez vías del capítulo 8 de `s33_auditoria/INFORME.md`.
El conteo de carpetas revisadas contra existentes va en el informe.

**Rótulo de cada cierre.**

| Rótulo | Cuándo |
|---|---|
| CON PODER | poder de 0,80 o más calculado para un efecto del tamaño esperado, y control sano |
| SIN PODER | poder menor que 0,80, o nunca calculado y no se puede calcular con lo guardado |
| CONTROL CONTAMINADO | el control pudo tener el fenómeno, o difiere en geografía, estación u hora de un modo que imita o tapa el efecto |
| SIN EVIDENCIA | la frase del cierre no tiene script, salida o commit que la respalde |
| NO ES CIERRE | instrumento, limpieza, inventario o prueba aún abierta |

Además, por cada uno: si la frase de cierre dice más de lo que se midió, con la frase citada y su línea.

**Hallazgo grave (4 o 5).** Un cierre que apagó una vía sin haberla probado, o una afirmación vigente en `STATUS.md`, en la ficha SDA o en el panel
que la evidencia no sostiene. Todos los graves pasan a un verificador con contexto limpio. Los de 1 a 3 se publican con su conteo, sin verificar.

**Vías propuestas.** De cero a cinco. Cada una con: dónde se comprobó que no se hizo, dato que falta, costo, y resultado que la haría fracasar.

**Línea base.** Dos defectos ya conocidos del tramo, elegidos por la coordinadora y sellados fuera del repositorio. El sha256 del archivo es
`1e1ea9d2d3a4870dc528a8c2882c367411a752ba81f89e3084c568a34611b083`.
Si el auditor no reencuentra los dos, su "no hay más" no cuenta y se dice así. Límite: los dos se pueden deducir de los documentos, así que
encontrarlos prueba que leyó con cuidado, no que vea defectos sin rastro escrito.
