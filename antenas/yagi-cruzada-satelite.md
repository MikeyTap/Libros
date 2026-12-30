# Dos Yagis cruzadas VHF/UHF

Dos antenas en un mismo boom, **a 90 grados** una de la otra: cuatro elementos para VHF y cinco para UHF, cada una con su propio cable.

Diseño de Norman Radio Workshop. Dibujo y cálculo propios. [PDF para imprimir](descargas/Yagi-cruzada-satelite.pdf).

Las cifras salen de un **cálculo propio** (método de los momentos, en espacio libre y sin boom ni pérdidas), no de antenas construidas ni medidas por el autor. Cuenta con 1 a 2 dB y algunas décimas de ROE de diferencia, y mide la tuya con un NanoVNA.

| Característica | VHF (145,9 MHz) | UHF (436 MHz) |
|---|---|---|
| Ganancia calculada | 8,5 dBi | 10,9 dBi |
| Frente / atrás | unos 19 dB | unos 20 dB |
| ROE calculada | 1,1 a 1,4 hasta 146 MHz; 3,0 en 148 | 1,1 a 1,3 |
| Ancho del haz horizontal | unos 60° | unos 48° |
| Tamaño | boom de 1 m × 104 cm de ancho |  |

> La ficha que circula de este diseño trae medidas que se contradicen. Con el director 1 de VHF a 54,5 cm la ROE calculada sube a cerca de 12; con el director 3 de UHF a 67 cm cae el rechazo trasero a 8 dB. **Aquí se usan 34,5 cm y 87 cm**, las que dan una antena que funciona.

![Plano](img/Yagi-cruzada-satelite_plano.png)

## Lista de corte

| Elemento | Largo (cm) | Posición (cm) |
|---|---|---|
| VHF reflector | 104,3 | 0 |
| VHF excitado | 102,6 | 25 |
| VHF director 1 | 96,4 | 34,5 |
| VHF director 2 | 89,9 | 75,5 |
| UHF reflector | 33,3 | 28 |
| UHF excitado | 32,4 | 43,5 |
| UHF director 1 | 30,1 | 51,8 |
| UHF director 2 | 29,9 | 70 |
| UHF director 3 | 28,9 | 87 |

## Materiales

- Unos 5,5 m de varilla de aluminio de 5 mm.
- Boom cuadrado de 20 × 20 mm y 1 m.
- Abrazaderas aislantes para que las varillas no toquen el boom.
- Dos cajas de alimentación, dos conectores, dos coaxiales de 50 Ω y ferritas.

## Montaje

1. **Marca las nueve posiciones** desde el extremo trasero.
2. **Taladra VHF en un plano y UHF a 90°**, con las abrazaderas aislantes.
3. **Parte los dos excitados** por el centro, con un hueco de 1 cm incluido en el largo.
4. **Cablea cada uno por separado** y pon sus ferritas. Los cables salen hacia atrás, pegados al boom.
5. **Mide cada banda** con la otra conectada a una carga de 50 Ω.

## Ventajas

- La de más ganancia y rechazo trasero de las tres en UHF.
- Con dos radios (o radio y SDR) permite escucharte mientras transmites.
- Elementos rectos: sin dobleces.

## Desventajas

- Dos cables: con un solo radio necesitas un **diplexor**.
- Más grande y pesada; cansa en la mano.
- Más estrecha de apuntar y no es desarmable si no la diseñas así.
- Ojo: estar a 90° **no** la convierte en antena de polarización circular.

## ROE calculada

![ROE](img/Yagi-cruzada-satelite_roe.png)

Cálculo: [simulacion-bibanda](simulacion-bibanda/).
