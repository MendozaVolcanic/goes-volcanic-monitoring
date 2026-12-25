# S42d: ¿cambia el cráter visto por GOES-19 cuando las cámaras registran un pulso? Informe, 25-12-2026

**Rótulo: SIN PODER. GOES de 2026 no se leyó.** Criterio `criterio_2026-12-25.md` (`65ef40d1`), en el remoto antes de calcular nada.
Cifras de `resultados/s42d_poder.json`. Se usó un registro interno de cámaras del OVDAS; ninguna cifra sacada de él va aquí.

## 1. Para geólogo

Cuando sale un pulso, la nube tapa nieve y el cráter debería verse más claro a 1,6 µm. Saber la hora de los pulsos ayuda mucho: si
entre pulso y pulso el cráter quedara limpio, la prueba detectaría el cambio 97 de cada 100 veces.

El problema es que no queda limpio. En las imágenes finas de S41 hay una emisión en 9 de 12, así que se supuso que también la hay en la
mitad de los cuadros sin pulso anotado. Con eso, los cuadros "con" y "sin" se parecen demasiado y la prueba detecta 46 de cada 100.

La segunda causa es el tamaño. Una emisión típica es tan chica que aclara el cráter seis veces menos de lo que éste cambia
solo de un cuadro a otro. Sólo las nubes densas, como la del 16-10, sobresalen.

## 2. Compuerta

| | Resultado | Exigido |
|---|---|---|
| Falsa alarma con días de 2025 | **0,025** | 0,08 o menos |
| **Poder** | **0,456** | **0,80 o más** |
| Experimentos con 10 días útiles o más | 1.000 de 1.000 | |

Informativo, no decide. Cambia sólo lo que dice la fila:

| Supuesto | Poder |
|---|---|
| Emisión en 0 % de los cuadros sin pulso | 0,972 |
| En 25 % | 0,793 |
| En 50 % (el que decide) | 0,456 |
| En 75 % | 0,168 |
| En 50 %, contraste a la mitad | 0,297 |
| En 50 %, contraste al doble | 0,624 |

Error de sorteo: 0,016 o menos (1.000 experimentos). Ni con el doble de contraste llega a 0,80.

**Señal y ruido, en reflectancia media del disco.** Una emisión suma 0,0054 en promedio, 0,0010 la mediana y 0,019 una de cada diez. El
cráter cambia solo 0,0065 entre cuadros en un día típico de 2025 (0,0026 a 0,0142 en la mitad central de los días).

**Datos.** 2.194 de 2.196 cuadros de 2025; 1.551 pasan la regla de nubes.

**Instrumento.** Si el índice es la dosis misma, p = 0,002, el mínimo posible. Si es una curva lenta, el numerador queda en 7e-7.

## 3. Desvíos

- La primera corrida se detuvo en la prueba de instrumento, antes de calcular falsa alarma y poder: el código pedía menos de 1e-9
  donde el redondeo deja 7e-7. Se subió la tolerancia a 1e-5. No cambia ninguna cifra.
- Antes de repetirla se contaron los cuadros limpios de 2025. No se cambió ninguna regla del criterio.

## 4. Qué no puede decir

- No dice que GOES no cambie con los pulsos: no se miró.
- Nada de la noche, de la tarde después de las 15:50 de Chile, ni de si es ceniza o vapor.
- La falsa alarma comprueba el cálculo, no el sesgo de quien anota. Que salga bajo 0,05 dice que la regla es algo exigente.

## 5. Qué queda sin resolver

- **Cuántos cuadros sin pulso anotado traen una emisión.** De eso depende todo y el 50 % es un supuesto. Se necesita una cámara mirada
  a hora fija, cada 10 minutos, con sí o no. Un registro de pulsos destacados no lo da.
- **El disco de 1,5 km diluye las emisiones chicas**: cubre 14 píxeles y casi todas ocupan menos de uno. Se eligió así porque no se sabe
  hacia dónde va cada nube. Un disco más chico podría rendir más, pero buscarlo ahora sería ajustar para pasar.
- **Más días ayudan poco.** Cuenta a mano, no calculada: llegar a 0,80 pediría entre dos y tres veces más días parecidos.
- **Supuestos que favorecen a la prueba:** cada cuadro sortea su emisión por separado. Una nube que dura 20 minutos quedaría en
  los cuadros con y sin pulso, y el poder real sería menor.

Con este registro y 1,6 µm no conviene otra variante. Lo que cambiaría la respuesta son horas en que una cámara confirme el cráter
**sin** emisión, y un criterio nuevo.
