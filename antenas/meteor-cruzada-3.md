# Yagi cruzada de 3 elementos para Meteor (137 MHz)

Dos yagis de 3 elementos a 90° sobre un palo de madera de 1" × 1" × 80 cm, de cinta métrica de 22 mm, para 137,1–137,9 MHz. Polarización circular derecha sin arnés de fase: la dan los dos largos distintos de los dipolos. [PDF para imprimir](descargas/Meteor-cruzada-3.pdf).

> **Diseño simulado, sin construir ni medir.** Las cifras salen de un simulador propio de método de momentos (no es NEC-2). Comprueba la tuya con un NanoVNA; una ROE baja **no** demuestra que la polarización sea la correcta. Es para recepción.

| Ganancia simulada | ROE esperada | Cinta |
|---|---|---|
| 7,6 dBic | 1,3 a 1,6 entre 137 y 138 MHz | 6,05 m más el sobrante |

## Medidas (mm)

| Pieza | Largo punta a punta | Distancia desde atrás |
|---|---|---|
| Reflector H | 1080 | 90 |
| Reflector V | 1080 | 115 |
| Dipolo H (**largo**) | 1063 | 418 |
| Dipolo V (**corto**) | 951 | 443 |
| Director H | 936 | 765 |
| Director V | 936 | 790 |

Los dipolos van partidos, con 10 mm de hueco (incluido en el largo). Reflectores y directores son de una pieza.

![Plano](img/Meteor-cruzada-3_p1.png)

## Conexión y montaje

Vista desde atrás: el **vivo** va al brazo derecho y al de arriba; la **malla**, al izquierdo y al de abajo. Si se invierte un solo dipolo, el giro queda al revés y se pierden unos 13 dB.

![Conexión y señal calculada](img/Meteor-cruzada-3_p2.png)
