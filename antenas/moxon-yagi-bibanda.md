# Moxon-Yagi bibanda

Un rectángulo grande para 2 m (la **Moxon**) que abraza una pequeña Yagi para 70 cm. **Un solo cable** para las dos bandas: el elemento corto junto al excitado toma la energía de UHF sin necesidad de conexión.

Diseño de CE4IEY. Dibujo y cálculo propios. [PDF para imprimir](descargas/Moxon-Yagi-bibanda.pdf).

Las cifras salen de un **cálculo propio** (método de los momentos, en espacio libre y sin boom ni pérdidas), no de antenas construidas ni medidas por el autor. Cuenta con 1 a 2 dB y algunas décimas de ROE de diferencia, y mide la tuya con un NanoVNA.

| Característica | VHF (146 MHz) | UHF (436 MHz) |
|---|---|---|
| Ganancia calculada | 6,2 dBi | 10,3 dBi |
| Frente / atrás | unos 22 dB | unos 15 dB |
| ROE calculada en la banda | 1,1 a 1,4 | 1,1 a 1,8 |
| Ancho del haz horizontal | unos 76° | unos 55° |
| Tamaño | 76 cm de largo × 73 cm de ancho |  |

![Plano](img/Moxon-Yagi-bibanda_plano.png)

## Lista de corte

| Pieza | Largo a cortar (cm) | Posición (cm) |
|---|---|---|
| Reflector VHF (una pieza, doblada) | 101,4 (73 + dos puntas de 14,2) | 0 |
| Excitado VHF (dos mitades) | 93,6 en total (73 + dos puntas de 10,3) | 27,3 |
| Reflector UHF | 32,6 | 15,8 |
| Elemento acoplado UHF | 32,5 | 29,3 |
| Director 1 | 29,9 | 40,2 |
| Director 2 | 29,7 | 56,3 |
| Director 3 | 28,5 | 75,4 |

## Materiales

- Unos 3,6 m de alambre o varilla de 5 mm (aluminio, cobre o latón).
- Boom de 80 cm: tubo de PVC o madera (no metálico).
- Dos tramos de manguera o tubo plástico para unir las puntas con 2,8 cm de separación.
- Caja o taco aislante para el punto de alimentación, coaxial de 50 Ω y 4 a 6 ferritas.

## Montaje

1. **Marca el boom** desde donde irá el reflector (posición 0) y taladra para cada elemento.
2. **Dobla el reflector:** 73 cm de frente y dos puntas de 14,2 cm en ángulo recto, hacia delante.
3. **Dobla el excitado:** dos mitades, cada una con 36,5 cm de frente y una punta de 10,3 cm hacia atrás.
4. **Une las puntas** con el plástico dejando 2,8 cm: esa separación es crítica.
5. **Conecta** el centro del coaxial a una mitad y la malla a la otra, a 27,3 cm; pon las ferritas pegadas.
6. **Monta los cinco elementos de UHF** centrados. El de 29,3 cm queda a 2 cm del excitado, sin tocarlo.
7. **Mide** con el NanoVNA y ajusta primero la separación de las puntas (VHF) y luego la del elemento acoplado (UHF).

## Ventajas

- Las dos bandas con un solo cable y sin diplexor: ideal para un portátil.
- En el cálculo es la más equilibrada: buena adaptación en las dos bandas.
- Muy poco lóbulo trasero en VHF y haz ancho: fácil de apuntar.
- Materiales baratos y corta (menos de 80 cm).

## Desventajas

- Mide 73 cm de ancho y no se desarma fácilmente.
- Hay que doblar con precisión; la separación de las puntas y del elemento acoplado es delicada.
- En VHF gana menos que la log periódica o la Yagi de cuatro elementos.

## ROE calculada

![ROE](img/Moxon-Yagi-bibanda_roe.png)

Cálculo: [simulacion-bibanda](simulacion-bibanda/).
