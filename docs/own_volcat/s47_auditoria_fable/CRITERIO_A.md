# Criterio del frente A: seguir los objetos de VOLCAT cerca de Nevados de Chillán

Escrito por la coordinadora S47 el 28-12-2026, antes de lanzar al auditor. Los cortes de 5 días y poder 0,80 vienen del plan, aprobado por
Nicolás el 28-12-2026. Los demás son convención nuestra, sin referencia externa.

**Pregunta.** ¿El movimiento de un objeto de VOLCAT dice si salió del cráter y viaja con el viento de su altura?

**Datos.** PNG Ash_Height de VOLCAT, sector Chile_Central_2_km, guardados en `D:\goes_notas`. Ajuste: 26-10 a 13-11-2026. Prueba: 14-11 a
02-12-2026, se abre una sola vez y después de subir la regla congelada. Viento: GFS archivado. No se lee L1b, BTD, Ash RGB ni ACMF.

**Unidad.** El día UTC. Los objetos y cuadros de un mismo día no cuentan como casos separados.

**Qué congela el auditor antes de abrir la prueba** (`A/REGLA.md` y su código):
1. cómo une objetos entre cuadros y qué es una trayectoria evaluable (mínimo de cuadros, distancia y duración);
2. cómo compara con el viento: qué nivel usa y por qué, tolerancia de rumbo y de rapidez, cálculo de la hora de salida;
3. qué es un día evaluable;
4. el estadístico por día y sus tres comparaciones (abajo), con el poder calculado para la primera;
5. el rótulo que daría con cada resultado posible.

**Comparaciones.**

| # | Contra qué | Se exige |
|---|---|---|
| 1 | el viento de otro día (permutación de días) | p de 0,05 o menos, una cola |
| 2 | los volcanes de control del sector (los 19 de S46) | que la regla se cumpla a lo más en 1 % de los volcán-días de control |
| 3 | emisión anotada por las cámaras en la hora de salida calculada, contra horas barajadas dentro del mismo día | p de 0,05 o menos, una cola |

**Rótulos.**
- **CUMPLE**: las tres.
- **VIAJA CON EL VIENTO, SIN CONFIRMAR**: 1 y 2, sin 3.
- **NO DISTINGUE**: falla 1 o 2, con poder de 0,80 o más.
- **SIN PODER**: menos de 5 días evaluables en la prueba, o poder menor que 0,80. En ese caso no se abre la prueba si el poder ya se sabe antes.
- La comparación 3 lleva su propio poder. Si es menor que 0,80 se informa SIN PODER para esa fila: un pulso no anotado no es calma.

**Salvedades conocidas.**
- S46 ya contó cuántos cuadros con señal tiene la prueba (67 a 10 km, en 5 días). Nadie miró el movimiento.
- H28 (S19) midió que VOLCAT hereda como continuación cualquier objeto a 3 km o menos por minuto transcurrido. Una cadena de VOLCAT no prueba
  que sea la misma nube.
- H10 (S17) vio que la huella queda entre el S y el E aunque cambie el viento. El paralaje corre un objeto alto hacia el S.

**Verificación.** `git diff` de este archivo y de `A/REGLA.md` contra el commit de congelamiento debe dar vacío.
