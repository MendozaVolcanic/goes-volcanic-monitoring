# Auditoría S47 en Fable 5.2: resumen, 28-12-2026

Plan en `PLAN.md`; criterios de A, B0 y C subidos antes de lanzar cada frente. Nicolás aprobó A, C y el paso 0 de B el 28-12-2026.

**Ninguna vía nueva permite ver hoy la pluma diaria de Chillán en GOES-19. Lo útil fue otro: una vía mal cerrada y una prueba ciega con un control malo,
corregida a tiempo.**

| Frente | Resultado | Estado |
|---|---|---|
| A. Seguir los objetos de VOLCAT | Regla congelada. En el ajuste, 0 de 3 días cumplen: los objetos salen del cráter hacia donde sopla el viento, pero 3 a 6 veces más rápido que el GFS | prueba guardada hasta juntar 10 días candidatos o el 28-02-2027 (enmienda 1, aprobada por Nicolás el 28-12-2026) |
| B. Mirar a ciegas, paso 0 | 9 de 10 plumas grandes, 1 falsa de 10, **0 de 10 del tamaño real** | compuerta pasada; el paso 1 no se recomienda |
| C. Cierres de S34 a S46 | 27 hallazgos, 2 graves. De 20 cierres, 15 sin poder | los 2 graves y otros 2, verificados con contexto limpio |

## Lo verificado de C

| ID | Qué | Veredicto | Qué se hizo |
|---|---|---|---|
| C01 | La vía de 8,4 µm se cerró con el signo al revés: la ceniza sube 8,4 menos 11,2 µm y se buscó que bajara | CONFIRMADO, gravedad 4 | nada aún: corregir el cierre en `POR_QUE_VOLCAT_VE_Y_NOSOTROS_NO.md` y decidir si se reabre |
| C02 | S36a decide con Antuco, con 51 km² de agua en su corona | CONFIRMADO, gravedad 4 | enmienda 3 de S36a, aprobada por Nicolás el 28-12-2026 |
| C04 | Lecturas dentro de la ventana ciega sin declarar | CONFIRMADO, gravedad 3 | `s36a_repeticion_viento/DECLARACION_B.md` |
| C05 | S34b choca con la ventana ciega | EN PARTE, gravedad 2 | nota en el `ESTADO.md` de S34b |

Los otros 23 hallazgos de C (8 de gravedad 3) **no están verificados**. Son la entrada de la próxima auditoría. Los propios del verificador (V01 a V05) tampoco.

## Las tres vías que propone C, sin decidir

1. **8,4 menos 11,2 µm con el signo correcto**, cada píxel contra su propio fondo de 2025. El signo es el de la anomalía, no el de la resta cruda (V01). Pide
   criterio nuevo y bajar la banda de 8,4 µm de 2025.
2. **Los detectores ya calculados contra el registro de cámaras.** Sin descargas. S42d ya mostró que faltan horas confirmadas sin emisión.
3. **3,9 µm reflejado de día**, como prueba corta.

## Cuánto vale esta auditoría

- C reencontró los dos defectos sellados, pero la app le había cargado el índice de memorias, que ya mencionaba uno.
- El lector de B sabía qué volcán era por la misma razón, y notó que las plumas eran puestas.
- Auditor y verificador fueron el mismo modelo, como decía el plan: comparten sesgos.
- La medida del ajuste de A se repitió y dio igual. Prueba que es estable, no que esté bien.
- Consumo informado: A 423 mil tokens, B 217 mil, C 708 mil, verificador 327 mil.
