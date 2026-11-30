# S32c, enmienda 1 al criterio (30-11-2026), antes de medir

Escrita y empujada antes de calcular un solo valor del espejo en Chillán. No se ha abierto la L1b de Chillán (la
bajada sigue corriendo) ni se ha mirado el conteo de VOLCAT.

## Qué pasó

La comprobación sintética del §5.1 (`s32b_medir.sintetica` con la geometría de la ventana de Chillán) falló en su
última parte. Salida:

```
sintética: sin pluma ningún nacimiento: True | nace en 0: (True, True) | cuadro 1: (False, False) | tras hueco: (False, False)
sintética continuación: tamaños 5 0 salida [(True, True), (False, False)]
```

Las tres primeras partes pasan (sin pluma no nace; la pluma nace y toca el disco; la cadena se corta tras 40 min).
La de continuación arma un objeto chico con los píxeles a menos de 1,2 km del punto (3 km al este, 0 km al norte) del
volcán. En Sabancaya eso da 1 a 3 píxeles; en Chillán da **0**, porque ahí el píxel de ABI mide 2,85 km de norte a
sur y 2,09 km de este a oeste (latitud 37° S, más lejos del punto bajo el satélite). Sin objeto no hay nada que
continuar y la prueba falla por cómo se construyó, no por la regla.

## Qué cambia

Sólo la construcción de ese objeto de prueba: en vez de la caja de ±1,2 km se toman **los 2 píxeles de la ventana
más cercanos al punto (3 km, 0 km)**. Con k = 4 no pueden nacer por tamaño, están a menos de 10 km del volcán y a
menos de 30 km del objeto publicado en el cuadro anterior, que es justo lo que la prueba quiere comprobar: que se
publican por seguimiento. La exigencia sigue igual: salida (P, nace) en el cuadro 0 y (P, no nace) en el 1.

La regla del espejo, la configuración congelada (c = −2,00, k = 2), las métricas, el nulo y el rótulo no cambian.
La comprobación se escribe en `scripts/s32c_medir.py` (`sintetica_chillan`), copia de la de S32b con ese único
cambio.
