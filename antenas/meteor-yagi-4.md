# Yagi compacta de 4 elementos para Meteor (137 MHz)

Cuatro trozos de cinta métrica de 22 mm sobre un palo de madera de 1" × 1" × 80 cm, para 137,1–137,9 MHz. Polarización lineal. [PDF para imprimir](descargas/Meteor-Yagi-4-compacta.pdf).

> **Diseño simulado, sin construir ni medir.** Las cifras salen de un simulador propio de método de momentos (no es NEC-2). Comprueba la tuya con un NanoVNA. Es para recepción.

| Ganancia calculada | ROE esperada | Cinta | Haz |
|---|---|---|---|
| 8,3 dBi (con la pérdida de la cinta) | menor de 1,5 entre 137 y 138 MHz | 4,07 m más lo de soldar | unos 58° × 81° |

## Medidas (mm)

Las marcas se miden **desde la punta trasera del palo**.

| Elemento | Largo total | Cada lado | Marca en el palo |
|---|---|---|---|
| Reflector | 1084 | 542 | 90 |
| Dipolo (al cable) | 1008 | 499 + 499 | 318 |
| Director 1 (acoplado) | 995 | 497,5 | 388 |
| Director 2 | 978 | 489 | 790 |

El dipolo va partido, con 10 mm de hueco en el centro (incluido en el largo). Los otros tres son de una pieza. La separación de 70 mm entre dipolo y director 1 es la más delicada: ±5 mm y sin que las cintas se toquen.

![Plano](img/Meteor-Yagi-4-compacta_p1.png)

## Conexión, montaje y uso

Vivo del coaxial a una mitad del dipolo y malla a la otra, con 4 a 6 ferritas (o 4 vueltas de cable de 8 cm) junto al dipolo. Apunta la punta delantera al satélite y gira el palo sobre su eje si la señal cae.

![Montaje y señal calculada](img/Meteor-Yagi-4-compacta_p2.png)
