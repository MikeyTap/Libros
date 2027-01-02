# Bibanda de cinta métrica en 80 cm

Antena para los **satélites repetidores FM**: 2 m (subida, 145,8–146,0 MHz) y 70 cm (bajada, 435–438 MHz) con **un solo coaxial** y sin diplexor. Diez tiras de cinta métrica sobre un palo de madera de 2,5 × 2,5 × 80 cm.

[PDF para imprimir](descargas/Bibanda-cinta-80cm.pdf) · [cálculo y programas](simulacion-cinta-80cm/) · [archivo NEC](datos/Bibanda-cinta-80cm.nec)

> **Diseño simulado, todavía sin construir ni medir.** Las cifras salen de un cálculo propio. Mide la tuya con un NanoVNA.

| Característica | 2 m (145,9 MHz) | 70 cm (436,8 MHz) |
|---|---|---|
| Ganancia realizada (con pérdidas del acero y desadaptación) | 7,1 dBi | 11,2 dBi |
| ROE | 1,3 | 1,2 |
| Frente / atrás | 14 dB | 13 dB |
| Ancho del haz, plano de los elementos | 65° | 31° |
| Ancho del haz, plano perpendicular | 112° | 69° |
| Polarización | Lineal | Lineal |
| Tamaño | 80 cm de largo × 100 cm de ancho |  |

![Plano](img/Bibanda-cinta-80cm_plano.png)

## Lista de corte

La **posición** es la del centro de la cinta, en cm desde el extremo trasero del palo.

| Marca | Función | Posición | Largo |
|---|---|---|---|
| R2 | Reflector 2 m | 0,7 | 100,0 |
| UA | Reflector 70 cm | 5,7 | 31,5 |
| UB | Reflector 70 cm | 11,7 | 35,0 |
| U1 | Pasivo 70 cm | 23,7 | 29,0 |
| EXC | **Excitado: dos mitades** | 28,7 | 2 × 49,0 (1 cm en medio) |
| AC | Acoplado 70 cm | 32,7 | 31,5 |
| U2 | Director 70 cm | 44,2 | 30,0 |
| D2 | Director 2 m | 52,7 | 86,5 |
| U3 | Director 70 cm | 58,2 | 29,5 |
| U4 | Director 70 cm (el de delante) | 79,2 | 27,5 |

## Materiales

- Unos 5,2 m de **cinta métrica de acero de 25 mm**. Con 16 o 19 mm valen las mismas medidas; en 70 cm rinde de 0,5 a 1 dB menos.
- El palo de 80 cm, seco. Barnizado si va a mojarse.
- Coaxial de 50 Ω con el conector de tu radio, lo más corto posible (1 m o menos si es RG-174).
- 4 a 6 ferritas de broche.
- 2 terminales de ojo, tornillos cortos y cinta aislante.
- Peso estimado: unos 400 g.

## Montaje

1. **Marca** las diez posiciones en una cara del palo.
2. **Corta** cada cinta a su largo. Redondea las esquinas y cubre las puntas: cortan.
3. **Fija** cada cinta plana sobre la misma cara, centrada y en ángulo recto, con la cara cóncava hacia el mismo lado. Un tornillo corto en el centro o cinta fuerte.
4. **Excitado:** dos mitades de 49,0 cm con 1 cm entre las puntas internas. Raspa la pintura hasta el metal y atornilla un terminal en cada una. El centro del coaxial va a una mitad y la malla a la otra.
5. **Ferritas** pegadas a la conexión. Sujeta el coaxial al palo, por debajo, y sácalo hacia atrás.

Solo el excitado lleva cable. Ningún elemento toca a otro.

## Ajuste con NanoVNA

Mide lejos del suelo y de metales, a 2 m o más.

| Si | Haz |
|---|---|
| ROE en 2 m mayor de 1,5 | Recorta 5 mm cada mitad del excitado y vuelve a medir |
| ROE en 70 cm mayor de 1,5 | Aleja AC 5 mm del excitado; si empeora, acércalo |

Sensibilidad calculada: 5 mm en la posición de AC cambian la ROE de 70 cm de 1,19 a 1,47 (más cerca) o a 1,03 (más lejos).

## Cómo usarla

- El extremo de U4 apunta al satélite.
- La polarización es lineal: gira la muñeca hasta que la señal mejore; se desvanece y vuelve mientras el satélite se mueve.
- En 70 cm el haz es estrecho en el plano de las cintas (unos 15° a cada lado): corrige la puntería oyendo la bajada.
- Al transmitir no acerques los elementos a la cara.

# La simulación

## Requisitos de partida

Un solo cable a la radio; satélites con repetidor FM; elementos de cinta métrica; un palo de 2,5 × 2,5 cm y 80 cm; el mayor rendimiento posible dentro de eso.

## Cómo funciona

Tres elementos forman una Yagi de 2 m: R2, el excitado y D2. En 70 cm, **AC** está a 4 cm del excitado y recibe de él la energía por acoplamiento, sin conexión (técnica *open sleeve*); así el mismo coaxial ve cerca de 50 Ω en las dos bandas. Los demás elementos cortos refuerzan el haz de 70 cm.

## Método

- **Método de los momentos** (Galerkin, funciones senoidales por tramos) para elementos rectos y paralelos, en espacio libre: [`solver.py`](simulacion-cinta-80cm/solver.py).
- La cinta se trata como un cilindro de **radio igual a un cuarto de su ancho** (6,25 mm para 25 mm).
- **Pérdidas del acero** por efecto pelicular: conductividad 5 MS/m y permeabilidad relativa 50. Son valores supuestos, no medidos.
- La **ganancia realizada** descuenta además lo que se refleja por desadaptación.

## Cómo se llegó a este diseño

| Paso | Qué se probó | Mejor resultado (2 m / 70 cm, dBi) |
|---|---|---|
| 1 | 60 arranques; 3 elementos de 2 m, acoplado, reflector y 3 a 5 directores de 70 cm | 7,4 / 10,3 |
| 2 | Variantes: con y sin director de 2 m, uno o dos reflectores de 70 cm, 4 a 6 directores (cálculo incompleto en algunas) | 7,2 / 10,8 |
| 3 | Seis rondas de perturbar y reoptimizar las mejores | 7,1 / 11,1 |
| 4 | Ajuste fino con el cálculo corregido, exigiendo que aguante errores de modelo y de corte | **7,1 / 11,2** |

Quitar el director de 2 m bajaba esa banda unos 0,8 dB sin ganar nada en 70 cm.

**Un error que hubo que corregir:** en los pasos 1 a 3 la distancia de un elemento consigo mismo se aproximaba (*núcleo reducido*). Con cinta tan ancha, al afinar la malla los resultados de 70 cm seguían cambiando. El paso 4 usa el núcleo exacto, promediado alrededor del elemento, y la malla gruesa y la fina coinciden en este diseño. Los JSON intermedios se calcularon con la aproximación: al repetir los pasos 1 a 3 con el programa actual saldrán candidatos algo distintos.

## ROE, impedancia y ganancia

![Patrones y ROE](img/Bibanda-cinta-80cm_patrones_roe.png)

| MHz | R (Ω) | X (Ω) | ROE | Ganancia realizada (dBi) | Frente/atrás (dB) |
|---|---|---|---|---|---|
| 144,0 | 40,8 | 6,0 | 1,27 | 7,1 | 11,0 |
| 145,0 | 42,4 | 8,1 | 1,27 | 7,1 | 12,5 |
| 145,8 | 43,0 | 9,7 | 1,29 | 7,1 | 13,8 |
| 146,0 | 43,0 | 10,1 | 1,30 | 7,1 | 14,1 |
| 148,0 | 42,0 | 15,0 | 1,45 | 7,1 | 17,8 |
| 430,0 | 44,7 | −13,2 | 1,35 | 10,1 | 11,1 |
| 435,0 | 43,6 | −6,0 | 1,21 | 10,9 | 12,5 |
| 436,0 | 43,1 | −4,2 | 1,19 | 11,1 | 12,7 |
| 438,0 | 42,5 | −0,3 | 1,18 | 11,3 | 13,1 |
| 440,0 | 42,4 | 3,5 | 1,20 | 11,2 | 13,4 |

Datos completos: [`barrido.csv`](simulacion-cinta-80cm/barrido.csv) y [`patrones.csv`](simulacion-cinta-80cm/patrones.csv).

## Pruebas de robustez

ROE / ganancia realizada en dBi.

| Caso | 145,8 | 145,9 | 146,0 | 435,4 | 436,8 | 437,8 |
|---|---|---|---|---|---|---|
| Diseño (cinta 25 mm) | 1,30/7,1 | 1,30/7,1 | 1,31/7,1 | 1,20/11,2 | 1,20/11,3 | 1,20/11,2 |
| Malla fina (1,8 cm) | 1,30/7,1 | 1,31/7,1 | 1,31/7,1 | 1,21/11,2 | 1,21/11,2 | 1,22/11,1 |
| Cinta de 16 mm | 1,33/7,0 | 1,34/7,0 | 1,34/7,0 | 1,14/10,0 | 1,13/10,3 | 1,13/10,4 |
| Cinta de 19 mm | 1,31/7,0 | 1,32/7,0 | 1,32/7,0 | 1,07/10,5 | 1,02/10,7 | 1,05/10,8 |
| Sin pérdidas | 1,30/7,3 | 1,30/7,3 | 1,31/7,3 | 1,25/11,5 | 1,23/11,6 | 1,23/11,6 |
| Acero muy perdidoso | 1,31/6,6 | 1,32/6,6 | 1,32/6,6 | 1,10/10,1 | 1,13/10,0 | 1,17/9,9 |
| Todos los elementos −1 % | 1,27/7,1 | 1,27/7,1 | 1,27/7,1 | 1,29/10,6 | 1,25/10,9 | 1,22/11,0 |
| Todos los elementos +1 % | 1,38/7,1 | 1,39/7,1 | 1,40/7,1 | 1,25/11,1 | 1,28/10,9 | 1,32/10,7 |

**Errores de corte y colocación de ±5 mm** (300 ensayos al azar): la ROE mediana es 1,30 en 145,9, 1,25 en 436,8 y 1,26 en 437,8 MHz; 95 de cada 100 quedan por debajo de 1,39, 1,67 y 1,70, y en 70 cm con 10,3 dBi o más.

## Comprobaciones del programa

| Prueba | Resultado |
|---|---|
| Dipolo fino de media onda | 2,16 dBi (teórico 2,15); 80 + 44j Ω (teórico cerca de 73 + 42j) |
| Potencia radiada integrada frente a potencia de entrada, sin pérdidas | 1,000 |
| Segundo programa de momentos ([`momentos.py`](simulacion-bibanda/momentos.py)), este diseño | ROE 1,31 y 1,25 (frente a 1,30 y 1,22) |
| [ALCOTÁN 7](alcotan-7.md), construida y medida | ROE simulada entre 1,19 y 1,75 donde la medida va de 1,36 a 1,72; la diferencia llega a 0,5 |

Las dos primeras y la de ALCOTÁN 7 se hicieron con el núcleo reducido, antes de la corrección.

## Lo que no incluye el cálculo

- La madera, los tornillos, los terminales, la curvatura de las cintas, el coaxial y el suelo.
- No es NEC-2. El [archivo NEC](datos/Bibanda-cinta-80cm.nec) está para quien quiera contrastarlo (por ejemplo con 4nec2); el autor no lo ha ejecutado, y no lleva pérdidas.

## Límites del diseño

- En 2 m, tres elementos en este largo dan unos 7 dBi; no hay sitio para más.
- En 70 cm, los elementos de 2 m estrechan el haz en su plano y crean lóbulos laterales: es el precio de usar un solo cable.

Frente a la [Moxon-Yagi bibanda](moxon-yagi-bibanda.md), el cálculo da cerca de 1 dB más en cada banda, pero esta es más ancha (100 cm frente a 73). Las dos cifras salen de programas distintos y el de la Moxon no incluye pérdidas.

## Repetir el cálculo

Python con numpy, scipy y matplotlib, desde [`simulacion-cinta-80cm`](simulacion-cinta-80cm/):

| Orden | Programa | Qué hace |
|---|---|---|
| Comprobar | `python simular.py` | Repite las tablas, la figura, los CSV y el archivo NEC |
| Dibujar | `python plano.py` | Genera el plano y el PDF |
| Optimizar (horas de cálculo) | `python variantes.py` → `python refinar.py` → `python final.py` | Pasos 2 a 4. `optimizar.py` es el paso 1 |
