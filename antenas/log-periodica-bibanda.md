# Log periódica bibanda (tipo Elk)

Cinco elementos sobre **dos tubos paralelos** que hacen a la vez de soporte y de línea de alimentación. Cada tubo lleva una mitad de cada elemento, **alternando de lado**. Sin ajustes ni bobinas.

Medidas publicadas por PS8BR y PT2VM, inspiradas en la antena comercial Elk. Dibujo y cálculo propios. [PDF para imprimir](descargas/Log-periodica-bibanda.pdf).

Las cifras salen de un **cálculo propio** (método de los momentos, en espacio libre y sin boom ni pérdidas), no de antenas construidas ni medidas por el autor. Cuenta con 1 a 2 dB y algunas décimas de ROE de diferencia, y mide la tuya con un NanoVNA.

| Característica | VHF (146 MHz) | UHF (436 MHz) |
|---|---|---|
| Ganancia calculada | 7,7 dBi | 8,6 dBi |
| Frente / atrás | unos 6 dB | unos 5 dB |
| ROE calculada en la banda | 1,1 a 1,4 | 1,9 a 2,8 * |
| Ancho del haz horizontal | unos 60° | unos 24° |
| Tamaño | 60 cm entre elementos × 97 cm de ancho |  |

* La ROE de UHF depende mucho de la línea que forman los dos tubos, que el cálculo solo aproxima (entre 1,5 y 3,1 según lo supuesto). Como referencia real, una log periódica bibanda comercial de cinco elementos, con otras medidas, dio 1,04 en VHF y 1,06 en UHF con NanoVNA.

![Plano](img/Log-periodica-bibanda_plano.png)

## Lista de corte

| Elemento | Cada varilla (cm), dos iguales | Separación con el anterior (cm) |
|---|---|---|
| 1 (corto, adelante) | 41,27 | — |
| 2 | 41,91 | 13,97 |
| 3 | 44,45 | 13,97 |
| 4 | 45,72 | 15,56 |
| 5 (largo, atrás) | 47,63 | 16,67 |

## Materiales

- Unos 4,5 m de varilla de aluminio de 6,35 mm (1/4").
- Dos tubos cuadrados de aluminio de 15 × 15 mm y 70 cm.
- Separadores de plástico para mantener los tubos a 3 mm, sin que se toquen.
- Mango de PVC de 3/4" (20 mm), tornillos, coaxial RG-58 de 50 Ω.

## Montaje

1. **Perfora los dos tubos** a las mismas distancias, con el mismo cero.
2. **Monta las varillas alternando:** en el tubo A, el 1 hacia la derecha, el 2 hacia la izquierda, el 3 a la derecha… y en el tubo B al revés. Mide cada varilla desde el centro de su tubo.
3. **Une los tubos** con los separadores: 3 mm parejos en todo el largo. Comprueba con el multímetro que **no hay contacto**.
4. **Alimenta en el extremo corto:** centro del coaxial a un tubo, malla al otro.
5. **Fija el mango** aislado de los dos tubos, hacia atrás.
6. **Mide** con el NanoVNA. Si UHF sale alta, prueba 2 a 4 mm de separación entre tubos.

## Ventajas

- Un solo cable, dos bandas y sin ajustes finos.
- Se puede hacer desarmable con varillas roscadas: cabe en una mochila.
- Banda ancha en VHF.
- Buena para repetidores FM: el mismo equipo transmite y recibe.

## Desventajas

- Poco rechazo trasero: recibe más ruido de atrás.
- Pide tubos de aluminio y taladrado preciso.
- En UHF el haz es estrecho y la adaptación depende del montaje.

## ROE calculada

![ROE](img/Log-periodica-bibanda_roe.png)

Cálculo: [simulacion-bibanda](simulacion-bibanda/).
