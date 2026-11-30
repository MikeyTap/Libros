[← Anterior](03-modulo-3-algoritmia-fundamental-y-control-de-flujo.md) · [Índice](README.md) · [Siguiente →](05-modulo-5-paradigmas-y-modelos-de-programacion.md)

# Módulo 4: Estructuras de Datos y Complejidad (Big O)

Un mismo problema se puede resolver de muchas formas. Algunas tardan un instante y otras, años. Aquí aprenderás a medir esa diferencia y a organizar los datos para que el trabajo sea fácil.

La ruta de este módulo:

```text
 +---------------------------+
 | Medir: Big O              | 4.1 - 4.4
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Estructuras lineales      | 4.5 - 4.8
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Hash, arboles y grafos    | 4.9 - 4.16
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Buscar y ordenar          | 4.17 - 4.21
 +---------------------------+
```

## 4.1 Medir el costo de un algoritmo

### 1. Concepto intuitivo

¿Qué ruta al trabajo es mejor? Podrías medirla con un reloj, pero el resultado depende del tráfico del día. También podrías contar semáforos.

Con los algoritmos pasa igual: el reloj depende de la máquina. Contar **pasos** describe mejor el método.

### 2. El fundamento

El tiempo medido en segundos depende del procesador, del lenguaje, del traductor y de otros programas.

Por eso usamos un modelo: cada **operación básica** (sumar, comparar, asignar, leer una posición) cuesta un paso. Es el **modelo RAM**.

Es una simplificación: supone números de tamaño acotado, y las máquinas reales tienen memorias de distinta velocidad.

El **tamaño de la entrada** se llama `n`. En una lista, es su cantidad de elementos. Queremos una función `T(n)` que diga cuántos pasos hacen falta.

Muchas veces basta contar la **operación dominante**, la que más se repite. Al sumar una lista, son las sumas.

Un bucle que se ejecuta `n` veces con un cuerpo de costo fijo hace trabajo proporcional a `n`.

Medir con reloj sigue siendo útil: sirve para comprobar en la práctica lo que el análisis predice.

### 3. Esquema visual

```text
 entrada (n)       algoritmo       T(n) pasos
 +-----------+    +----------+    +---------+
 |  n datos  |--->| contar   |--->|  2n + 2 |
 +-----------+    | pasos    |    +---------+
                  +----------+

 Costo de sumar una lista:

 [prep] [vuelta][vuelta] ... [vuelta] [fin]
   1       2       2            2       1
        \_________ n vueltas ______/
```

### 4. Pseudocódigo paso a paso

Contaremos solo asignaciones, sumas de datos y el retorno. No contamos el manejo interno del bucle.

```pseudo
FUNCION SumaContada(lista)    // y cuenta
  total <- 0                  // 1 paso
  pasos <- 1                  // lo anota
  // recorre toda la lista
  PARA i <- 0 HASTA LONGITUD(lista) - 1 HACER
    v <- lista[i]             // 1: leer
    total <- total + v        // 1: sumar
    pasos <- pasos + 2        // anota 2
  FIN PARA                    // siguiente
  pasos <- pasos + 1          // el retorno
  DEVOLVER total, pasos       // resultado
FIN FUNCION                   // cierra
```

Con este criterio, `T(n) = 2n + 2`. Con otro criterio de conteo saldría, por ejemplo, `5n + 4`. En 4.2 verás por qué eso no cambia lo esencial.

### 5. Traza de ejecución

`SumaContada([4, 7, 9])`:

```text
 momento     v   total  pasos
 ---------  ---  -----  -----
 inicio      -     0      1
 vuelta 0    4     4      3
 vuelta 1    7    11      5
 vuelta 2    9    20      7
 retorno     -    20      8
 devuelve: 20, 8
```

Comprobación: `2 * 3 + 2 = 8`.

### 6. Reto práctico

¿Cuántas veces se ejecuta `c <- c + 1`? Da la fórmula para `n` y el valor para `n = 5`.

```pseudo
c <- 0                          // contador
PARA i <- 0 HASTA n - 1 HACER   // externo
  PARA j <- 0 HASTA n - 1 HACER // interno
    c <- c + 1                  // cuenta
  FIN PARA                      // otra j
FIN PARA                        // otra i
```

#### Solución

El bucle interno da `n` vueltas **por cada** vuelta del externo. Son `n * n = n^2` ejecuciones.

```text
  i   vueltas de j   c al terminar
 ---  ------------   -------------
  0        5               5
  1        5              10
  2        5              15
  3        5              20
  4        5              25
```

Para `n = 5`, son **25**. Si `n` se duplica, el trabajo se multiplica por 4.

## 4.2 Notación Big O intuitiva

### 1. Concepto intuitivo

Para comparar transportes no importa si caminas un poco más rápido: a grandes distancias, un avión siempre gana.

**Big O** describe cómo **crece** el trabajo cuando la entrada se hace grande. Ignora los detalles pequeños.

### 2. El fundamento

Para simplificar una función de costo:

1. Quédate con el término que más crece.
2. Quita su constante multiplicativa.

Así, `3n^2 + 10n + 500` es `O(n^2)`.

De menor a mayor crecimiento:

- `O(1)` **constante:** leer una posición de un array.
- `O(log n)` **logarítmico:** búsqueda binaria.
- `O(n)` **lineal:** recorrer una lista.
- `O(n log n)`: buenos ordenamientos.
- `O(n^2)` **cuadrático:** comparar todos los pares.
- `O(2^n)` **exponencial:** probar todos los subconjuntos.
- `O(n!)` **factorial:** probar todos los órdenes.

El **logaritmo** en base 2 de `n` responde: ¿cuántas veces puedo dividir `n` entre 2 hasta llegar a 1? Para 1024, son 10. La base no cambia la clase Big O.

Reglas:

- Bloques **seguidos**: se suman y manda el mayor.
- Bloques **anidados** e independientes: se multiplican.
- Entradas **distintas** usan letras distintas: `O(n + m)`.

Las constantes importan en la práctica: para entradas pequeñas, un algoritmo `O(n^2)` puede ganar a uno `O(n log n)`.

### 3. Esquema visual

```text
 pasos
   ^
   |  2^n      n^2
   |   |       .'
   |   |     .'           n log n
   |   |   .'          .-'
   |   |  /       .--''        n
   |   | /   .--''  .---------''
   |   |/.--' .----''
   |   .-----''           log n
   |  /___...------------------------
   +---------------------------------> n
```

El dibujo es cualitativo. Los números exactos, redondeados:

```text
     n   log n   n log n      n^2     2^n
 -----   -----   -------  -------  ------
    10       3        33      100    1024
   100       7       664    10000   1e30
  1000      10      9966    1e6    1e301
```

`1e6` significa 1 seguido de 6 ceros.

### 4. Pseudocódigo paso a paso

Contaremos los pares distintos de `n` elementos.

```pseudo
FUNCION ContarPares(n)         // n >= 0
  c <- 0                       // contador
  PARA i <- 0 HASTA n - 1 HACER // primero
    // segundo del par
    PARA j <- i + 1 HASTA n - 1 HACER
      c <- c + 1               // par (i, j)
    FIN PARA                   // otra j
  FIN PARA                     // otra i
  DEVOLVER c                   // total
FIN FUNCION                    // cierra
// j empieza despues de i: sin repetir
```

El resultado es `n(n-1)/2`, que es `C(n,2)` de 2.12. Es la mitad de un cuadrado, pero sigue siendo `O(n^2)`.

### 5. Traza de ejecución

`ContarPares(4)`:

```text
  i   valores de j   c al terminar
 ---  ------------   -------------
  0    1, 2, 3             3
  1    2, 3                5
  2    3                   6
  3    (ninguno)           6
 devuelve: 6
```

Comprobación: `4 * 3 / 2 = 6`.

Al duplicar `n`: con 8 son 28 pares y con 16 son 120. La razón se acerca a 4, la huella de un crecimiento cuadrático.

### 6. Reto práctico

Da la complejidad de: (a) `7n + 3`; (b) `n^2 + n log n`; (c) un bucle de `n` vueltas seguido de otro de `m`; (d) un bucle donde `i` se duplica desde 1 mientras `i < n`.

#### Solución

- (a) `O(n)`.
- (b) `O(n^2)`: crece más que `n log n`.
- (c) `O(n + m)`. No se puede descartar ninguno sin saber su relación.
- (d) `O(log n)`.

Veamos (d) con `n = 20`:

```text
 vuelta   1   2   3   4   5
 i        1   2   4   8  16
 despues  2   4   8  16  32
```

Son 5 vueltas para 20 elementos. Duplicar `n` añade solo una vuelta más.

## 4.3 Big O formal

### 1. Concepto intuitivo

Decir "crece como mucho así" necesita precisión. La definición formal es un reto entre dos personas: una promete un **techo** y la otra intenta romperlo con entradas enormes.

### 2. El fundamento

Sean `f` y `g` funciones no negativas. Decimos que `f(n)` es `O(g(n))` si existen constantes `c > 0` y `n0` tales que:

```text
 f(n) <= c * g(n)    para todo n >= n0
```

Es una afirmación con cuantificadores (2.5): **existen** `c` y `n0` tales que **para todo** `n >= n0` se cumple.

- **O** (cota superior): crece como mucho como `g`.
- **Omega** (cota inferior): `f(n) >= c * g(n)` desde cierto `n0`.
- **Theta**: es a la vez O y Omega. Crece exactamente al ritmo de `g`.

Ejemplo: `3n + 5` es `O(n)`. Con `c = 4`:

```text
 3n + 5 <= 4n
      5 <= n      -> basta n0 = 5
```

Técnicamente, `3n + 5` también es `O(n^2)`: es un techo verdadero, aunque flojo. Cuando se dice "es O(n)" se suele buscar la cota más ajustada.

O, Omega y Theta **no** significan peor, mejor y caso promedio. Son cotas que se pueden aplicar a cualquiera de esos casos.

Probar ejemplos con un programa ayuda a encontrar errores, pero la demostración es el razonamiento algebraico.

### 3. Esquema visual

```text
 valor
   ^                          c*g(n) = 4n
   |                        .'
   |                     .:'  f(n) = 3n + 5
   |                  .:''
   |              .::'
   |          ..:'
   |      ..''|
   |  ..''    |
   +----------+----------------------> n
             n0 = 5
   antes: no importa | despues: f <= c*g
```

### 4. Pseudocódigo paso a paso

Revisa la desigualdad en un tramo. Sirve para buscar contraejemplos, no para demostrar.

```pseudo
// busca un n que rompa f(n) <= c*g(n)
FUNCION BuscarFallo(c, n0, tope) // rango
  PARA n <- n0 HASTA tope HACER  // prueba
    f <- 3 * n + 5               // costo
    techo <- c * n               // cota
    SI f > techo ENTONCES        // rompe?
      DEVOLVER n                 // fallo
    FIN SI                       // fin prueba
  FIN PARA                       // siguiente
  DEVOLVER -1                    // sin fallo
FIN FUNCION                      // cierra
```

### 5. Traza de ejecución

Con `c = 4` y empezando en 1:

```text
  n    f = 3n+5   techo = 4n   f > techo?
 ----  --------   ----------   ----------
  1        8           4           V
  devuelve: 1
```

Empezando en `n0 = 5`:

```text
  n    f = 3n+5   techo = 4n   f > techo?
 ----  --------   ----------   ----------
  5       20          20           F
  6       23          24           F
  7       26          28           F
```

Con `c = 3` siempre falla, porque `3n + 5 > 3n`. Eso no impide que sea O(n): basta que **exista** alguna `c` válida.

### 6. Reto práctico

Demuestra que `2n^2 + 3n + 1` es `Theta(n^2)`. Encuentra las constantes.

#### Solución

**Cota superior.** Si `n >= 1`, entonces `n <= n^2` y `1 <= n^2`:

```text
 2n^2 + 3n + 1 <= 2n^2 + 3n^2 + n^2
                = 6n^2
```

Sirven `c = 6` y `n0 = 1`.

**Cota inferior.** Los términos `3n + 1` son positivos:

```text
 2n^2 + 3n + 1 >= 2n^2
```

Sirven `c = 2` y `n0 = 1`. Al cumplirse O y Omega, es **Theta(n^2)**. Esta sí es una demostración: vale para todo `n >= 1`.

## 4.4 Complejidad en espacio

### 1. Concepto intuitivo

Cocinar rápido usando veinte ollas tiene un costo: espacio. Los algoritmos también gastan memoria. A veces se gasta más memoria para ahorrar tiempo.

Además, el costo depende de la suerte: buscar algo que está al principio es mucho más rápido.

### 2. El fundamento

La **memoria auxiliar** es la que el algoritmo necesita además de la entrada.

- Variables sueltas: `O(1)`.
- Una copia de la lista: `O(n)`.
- Una recursión de profundidad `d`: al menos `O(d)` por los marcos de la pila.

Para un tamaño `n` fijo se distinguen:

- **Mejor caso:** la entrada más favorable.
- **Peor caso:** la más costosa. Es una garantía.
- **Caso promedio:** el promedio según una distribución de entradas que hay que declarar.

En la búsqueda lineal: el mejor caso es 1 comparación y el peor, `n`. Si el dato está y todas las posiciones son igual de probables, el promedio es `(n+1)/2`.

El **costo amortizado** es el promedio **garantizado** por operación en una secuencia completa, incluso en el peor caso. No usa probabilidades.

Si una operación cara ocurre muy de vez en cuando, su costo se reparte entre las baratas. Lo verás con los arrays dinámicos en 4.5.

Trabajar **en sitio** significa modificar la entrada usando poca memoria extra.

### 3. Esquema visual

```text
 Copiar e invertir       Invertir en sitio

 [1 2 3 4 5]             [1 2 3 4 5]
      |                   ^       ^
      v                   i       j
 [5 4 3 2 1]             intercambiar y
  otra lista             acercar i y j
  espacio O(n)           espacio O(1)
```

Buscar en una lista:

```text
 [ x | . | . | . | . ]   mejor: 1
 [ . | . | . | . | x ]   peor: n
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Invertir(t)           // en sitio
  i <- 0                      // izquierda
  j <- LONGITUD(t) - 1        // derecha
  MIENTRAS i < j HACER        // no cruzan
    aux <- t[i]               // salva
    t[i] <- t[j]              // mueve
    t[j] <- aux               // repone
    i <- i + 1                // avanza
    j <- j - 1                // retrocede
  FIN MIENTRAS                // repite
FIN FUNCION                   // cierra
```

Usa tres variables extra sin importar el tamaño: espacio auxiliar `O(1)`. Hace `n DIV 2` intercambios: tiempo `O(n)`.

### 5. Traza de ejecución

`Invertir([1, 2, 3, 4, 5])`:

```text
 vuelta  i  j  aux   t despues
 ------ -- --  ---  -------------
 inicio  0  4   -   [1,2,3,4,5]
   1     0  4   1   [5,2,3,4,1]
   2     1  3   2   [5,4,3,2,1]
 sale: i = 2, j = 2
```

El elemento central no necesita moverse. Solo hubo 2 intercambios para 5 datos.

### 6. Reto práctico

Da el tiempo y el espacio auxiliar de: (a) `Factorial(n)` recursivo, contando cada multiplicación como un paso; (b) el factorial con un bucle; (c) saber si hay repetidos comparando todos los pares.

#### Solución

```text
 algoritmo            tiempo    espacio
 ------------------  --------  --------
 (a) recursivo         O(n)      O(n)
 (b) con bucle         O(n)      O(1)
 (c) todos los pares   O(n^2)    O(1)
```

(a) apila `n + 1` marcos. (c) podría hacerse en tiempo promedio `O(n)` con un conjunto basado en hash (4.10), pagando `O(n)` de espacio.

Esta simplificación ignora que los factoriales son números gigantes, cuyas operaciones cuestan más al crecer.

## 4.5 Arrays estáticos y dinámicos

### 1. Concepto intuitivo

Un **array** es una fila de casilleros iguales y pegados. Para ir al casillero 500 no recorres los anteriores: calculas dónde está.

Pero si la fila está llena, no puedes estirarla: hay que mudarse a una más grande.

### 2. El fundamento

Los elementos ocupan memoria **contigua** y del mismo tamaño. La posición se calcula así:

```text
 direccion(i) = base + i * tamano
```

Son una multiplicación y una suma, sin importar `i`. Por eso el acceso es `O(1)`.

Un **array estático** tiene capacidad fija.

Un **array dinámico** guarda `tamano` (usados) y `capacidad` (reservados). Cuando se llena, reserva uno mayor, copia todo y suelta el viejo.

Si la capacidad **se duplica**, al agregar `n` elementos desde capacidad 1 se hacen menos de `2n` copias:

```text
 1 + 2 + 4 + ... < 2n
```

Por eso agregar al final cuesta `O(1)` **amortizado**, aunque una operación concreta cueste `O(n)`.

Si se aumentara en 1 cada vez, las copias totales serían `O(n^2)`.

Costos: leer o escribir por índice, `O(1)`; insertar o borrar en medio, `O(n)` porque hay que desplazar; buscar sin orden, `O(n)`.

La **lista** de nuestro pseudocódigo se comporta como un array dinámico.

### 3. Esquema visual

```text
 base = 1000, cada entero ocupa 4 bytes

 indice:     0      1      2      3
          +------+------+------+------+
 valor:   |  15  |  22  |   8  |  41  |
          +------+------+------+------+
 direcc.:  1000   1004   1008   1012
```

Insertar 99 en la posición 1:

```text
 antes:    [15][22][ 8][41][  ]
 mover:    [15][  ][22][ 8][41]
 escribir: [15][99][22][ 8][41]
```

Se desplaza empezando por el final, para no pisar datos.

### 4. Pseudocódigo paso a paso

`CrearArray(c)` reserva un array de capacidad `c`. `v` es un registro con tres campos: `datos`, `tam` y `cap`, con `cap >= 1`.

```pseudo
FUNCION Agregar(v, x)          // al final
  copias <- 0                  // contador
  SI v.tam = v.cap ENTONCES    // lleno?
    nuevo <- CrearArray(2 * v.cap) // doble
    // recorre lo usado
    PARA i <- 0 HASTA v.tam - 1 HACER
      nuevo[i] <- v.datos[i]   // copia
      copias <- copias + 1     // cuenta
    FIN PARA                   // siguiente
    v.datos <- nuevo           // cambia
    v.cap <- 2 * v.cap         // capacidad
  FIN SI                       // fin lleno
  v.datos[v.tam] <- x          // guarda
  v.tam <- v.tam + 1           // crece
  DEVOLVER copias              // costo
FIN FUNCION                    // cierra
```

`v.tam` se lee "el campo `tam` de `v`".

### 5. Traza de ejecución

Empezamos con capacidad 1 y agregamos del 10 al 50.

```text
 agrega  tam antes  cap antes  cap  copias
 ------  ---------  ---------  ---  ------
   10        0          1       1      0
   20        1          1       2      1
   30        2          2       4      2
   40        3          4       4      0
   50        4          4       8      4
 total de copias: 7
```

7 copias para 5 elementos, menos de `2 * 5 = 10`.

### 6. Reto práctico

Escribe el algoritmo que **elimina** el elemento de la posición `p` desplazando los posteriores. Pruébalo con `[15, 99, 22, 8]` y `p = 1`.

#### Solución

```pseudo
// requiere 0 <= p < v.tam
FUNCION EliminarEn(v, p)        // borra
  // desde el hueco
  PARA i <- p HASTA v.tam - 2 HACER
    v.datos[i] <- v.datos[i + 1] // a la izq
  FIN PARA                      // siguiente
  v.tam <- v.tam - 1            // encoge
FIN FUNCION                     // cierra
// el bucle recorre de izq a derecha
```

```text
  i    datos usados + sobrante     tam
 ---   -------------------------   ---
  -    [15, 99, 22,  8]             4
  1    [15, 22, 22,  8]             4
  2    [15, 22,  8,  8]             4
 fin   [15, 22,  8] (8)             3
```

El 8 sobrante queda fuera del tamaño usado. Aquí se desplaza de izquierda a derecha; al insertar, era al revés. En el peor caso el costo es `O(n)`.

## 4.6 Listas enlazadas

### 1. Concepto intuitivo

Una búsqueda del tesoro: cada pista contiene un mensaje y dice dónde está la siguiente. Para llegar a la quinta, pasas por las cuatro primeras.

A cambio, meter una pista nueva en medio es fácil: solo cambias a dónde apuntan.

### 2. El fundamento

Una **lista enlazada** está hecha de **nodos**. Cada nodo tiene un `valor` y una referencia `sig` al siguiente. La **cabeza** apunta al primero; el último tiene `sig = NULO`.

Creamos un nodo así:

```pseudo
n <- NUEVO Nodo(7, NULO)  // valor, sig
```

Los nodos viven en el heap y no necesitan estar juntos.

Costos:

- Insertar al inicio: `O(1)`.
- Buscar o llegar a la posición `i`: `O(n)`.
- Insertar o borrar **después de un nodo que ya tienes**: `O(1)`.
- Insertar al final: `O(1)` si guardas la cola; si no, `O(n)`.

En una lista **doblemente enlazada** cada nodo tiene además `ant`. Permite retroceder y quitar un nodo conocido en `O(1)`, a cambio de más memoria y más enlaces que mantener.

Regla de oro: **conecta lo nuevo antes de romper lo viejo**. Si pierdes la única referencia, pierdes el resto de la lista.

En la práctica, los arrays suelen recorrerse más rápido gracias a la memoria caché.

### 3. Esquema visual

```text
 cabeza
   |
   v
 +----+---+    +----+---+    +----+------+
 | 10 | *-+--->| 20 | *-+--->| 30 | NULO |
 +----+---+    +----+---+    +----+------+

 Eliminar el 20: el 10 salta al 30

 +----+---+                  +----+------+
 | 10 | *-+----------------->| 30 | NULO |
 +----+---+    +----+---+    +----+------+
               | 20 | *-+------^
               +----+---+  (inalcanzable)
```

Lista doble:

```text
 NULO <--[10]<====>[20]<====>[30]--> NULO
```

### 4. Pseudocódigo paso a paso

Elimina la primera aparición de `x` y devuelve la cabeza, que puede cambiar.

```pseudo
FUNCION Eliminar(cabeza, x)     // borra x
  SI cabeza = NULO ENTONCES     // vacia
    DEVOLVER NULO               // nada
  FIN SI                        // fin vacia
  SI cabeza.valor = x ENTONCES  // 1ro?
    DEVOLVER cabeza.sig         // nueva
  FIN SI                        // fin 1ro
  previo <- cabeza              // anterior
  // mira el nodo siguiente
  MIENTRAS previo.sig <> NULO HACER
    // es el buscado?
    SI previo.sig.valor = x ENTONCES
      previo.sig <- previo.sig.sig // salta
      DEVOLVER cabeza           // listo
    FIN SI                      // fin prueba
    previo <- previo.sig        // avanza
  FIN MIENTRAS                  // repite
  DEVOLVER cabeza               // no estaba
FIN FUNCION                     // cierra
// el bucle mira el nodo siguiente
// el SI compara el valor siguiente
```

Miramos `previo.sig` porque para borrar un nodo hay que cambiar el enlace del **anterior**.

### 5. Traza de ejecución

`Eliminar(cabeza, 30)` sobre `10 -> 20 -> 30 -> 40`:

```text
 previo  previo.sig  es 30?  accion
 ------  ----------  ------  -------------
   10        20        F     avanza
   20        30        V     20.sig <- 40
 lista: 10 -> 20 -> 40
```

`Eliminar(cabeza, 10)` sobre la lista resultante devuelve el nodo 20 como cabeza nueva. Quien llama debe guardarla: `cabeza <- Eliminar(cabeza, 10)`.

### 6. Reto práctico

**Invierte** una lista enlazada en sitio, sin crear nodos. Traza `1 -> 2 -> 3`.

#### Solución

Recorremos la lista girando cada flecha hacia atrás. Antes de girarla, guardamos el siguiente.

```pseudo
FUNCION InvertirLista(cabeza)  // en sitio
  ant <- NULO                  // ya girados
  act <- cabeza                // por girar
  MIENTRAS act <> NULO HACER   // quedan
    prox <- act.sig            // 1) salva
    act.sig <- ant             // 2) gira
    ant <- act                 // 3) avanza
    act <- prox                // 4) avanza
  FIN MIENTRAS                 // repite
  DEVOLVER ant                 // cabeza
FIN FUNCION                    // cierra
```

```text
 vuelta  prox  act.sig  ant   act
 ------  ----  -------  ----  ----
 inicio    -      -     NULO    1
   1       2    NULO      1     2
   2       3      1       2     3
   3     NULO     2       3   NULO
```

Resultado: `3 -> 2 -> 1`. Tiempo `O(n)`, espacio `O(1)`.

## 4.7 Pilas (Stacks)

### 1. Concepto intuitivo

El botón "deshacer" revierte primero lo último que hiciste. Una **pila** es una colección donde solo se toca la cima.

### 2. El fundamento

Una pila es un **tipo abstracto de datos**: se define por sus operaciones, no por cómo está hecha. Sigue el orden **LIFO**.

- `Apilar(x)`: pone `x` en la cima.
- `Desapilar()`: quita y devuelve la cima.
- `Cima()`: mira sin quitar.
- `Vacia()`: dice si no hay elementos.

Se puede construir con un array dinámico (cima al final) o con una lista enlazada (cima en la cabeza). Las operaciones cuestan `O(1)`; con array dinámico, apilar es `O(1)` amortizado.

Desapilar de una pila vacía es un error: hay que comprobarlo antes.

Usos: la pila de llamadas, deshacer, recorrer árboles y grafos, y revisar estructuras **anidadas**.

Para paréntesis, lo último que se abre es lo primero que se debe cerrar: justo LIFO.

### 3. Esquema visual

```text
 Apilar 3            Desapilar

 |   |   | 3 | <-    | 3 | -> sale 3
 | 2 |   | 2 |       | 2 | <- nueva cima
 | 1 |   | 1 |       | 1 |
 +---+   +---+       +---+
```

Revisar `{[()]}`:

```text
 lee   {     [      (      )     ]    }
 pila  {     {[     {[(    {[    {    -
```

### 4. Pseudocódigo paso a paso

`QuitarUltimo(p)` elimina el último elemento de la lista y lo devuelve.

```pseudo
FUNCION Pareja(c)              // apertura
  SI c = ")" ENTONCES          // redondo
    DEVOLVER "("               // su par
  SINO SI c = "]" ENTONCES     // corchete
    DEVOLVER "["               // su par
  SINO                         // llave
    DEVOLVER "{"               // su par
  FIN SI                       // cierra
FIN FUNCION                    // cierra

// texto formado solo por ()[]{}
FUNCION Balanceado(s)          // bien?
  p <- []                      // pila
  // lee cada simbolo
  PARA i <- 0 HASTA LONGITUD(s) - 1 HACER
    c <- s[i]                  // simbolo
    // es apertura?
    SI c = "(" OR c = "[" OR c = "{" ENTONCES
      AGREGAR(p, c)            // apilar
    SINO                       // es cierre
      SI LONGITUD(p) = 0 ENTONCES // nada
        DEVOLVER FALSO         // sobra
      FIN SI                   // fin vacia
      // compara con la cima
      SI QuitarUltimo(p) <> Pareja(c)
      ENTONCES                 // no casa
        DEVOLVER FALSO         // cruzados
      FIN SI                   // fin casa
    FIN SI                     // fin tipo
  FIN PARA                     // siguiente
  DEVOLVER LONGITUD(p) = 0     // sin sobras
FIN FUNCION                    // cierra
// el PARA lee cada simbolo
// el primer SI detecta aperturas
// el ultimo SI saca y compara la cima
```

### 5. Traza de ejecución

`Balanceado("([)]")`:

```text
  i  c    accion             pila
 --- ---  -----------------  ------
  0  "("  apila              (
  1  "["  apila              ( [
  2  ")"  quita [ , pide (   (
 devuelve: F
```

Hay la misma cantidad de aperturas y cierres, pero están **cruzados**. Contar símbolos no bastaría.

### 6. Reto práctico

En notación **postfija** el operador va después: `3 4 + 5 *` significa `(3 + 4) * 5`. Evalúala con una pila. Los elementos llegan en una lista y la expresión es válida.

#### Solución

Los números se apilan. Con un operador se sacan dos, se opera y se apila el resultado. **El primero que sale es el operando derecho.**

```pseudo
// recorre la expresion
PARA i <- 0 HASTA LONGITUD(e) - 1 HACER
  x <- e[i]                  // elemento
  SI x = "+" OR x = "*" ENTONCES // oper.
    b <- QuitarUltimo(p)     // derecho
    a <- QuitarUltimo(p)     // izquierdo
    SI x = "+" ENTONCES      // suma
      AGREGAR(p, a + b)      // apila
    SINO                     // producto
      AGREGAR(p, a * b)      // apila
    FIN SI                   // cierra op
  SINO                       // numero
    AGREGAR(p, x)            // apila
  FIN SI                     // cierra
FIN PARA                     // siguiente
// el PARA recorre la expresion; p = []
```

```text
 lee   accion        pila
 ----  ------------  ------
  3    apila         3
  4    apila         3 4
  +    3 + 4         7
  5    apila         7 5
  *    7 * 5         35
```

Resultado: **35**. No hicieron falta paréntesis.

## 4.8 Colas (Queues)

### 1. Concepto intuitivo

En la fila del banco, quien llegó primero es atendido primero. Eso es una **cola**.

### 2. El fundamento

Sigue el orden **FIFO** (primero en entrar, primero en salir).

- `Encolar(x)`: agrega al final.
- `Desencolar()`: quita y devuelve el del frente.

Con un array, quitar del inicio desplazando todo cuesta `O(n)`. La **cola circular** evita eso: mueve un índice `frente` y reutiliza los huecos.

Las posiciones dan la vuelta con `MOD`:

```text
 libre = (frente + cantidad) MOD capacidad
 frente <- (frente + 1) MOD capacidad
```

Guardar `cantidad` permite distinguir la cola vacía de la llena.

Variantes:

- **Deque:** permite insertar y quitar por ambos extremos.
- **Cola de prioridad:** sale primero el elemento de mayor prioridad, no el más antiguo. Se suele construir con un montículo (4.13).

Usos: tareas pendientes, impresión, mensajes entre partes de un sistema y el recorrido en anchura (4.15).

Con cola circular o lista enlazada con cabeza y cola, las operaciones son `O(1)`.

### 3. Esquema visual

```text
 sale <- [ A ][ B ][ C ] <- entra
          frente        final
```

Cola circular de capacidad 4, con frente en 2:

```text
 indice:    0     1     2     3
          +-----+-----+-----+-----+
          |  E  |     |  C  |  D  |
          +-----+-----+-----+-----+
             ^           ^
           ultimo      frente

 orden logico: C, D, E
```

### 4. Pseudocódigo paso a paso

`q` es un registro con `datos`, `frente`, `cant` y `cap`.

```pseudo
FUNCION Encolar(q, x)          // entra
  SI q.cant = q.cap ENTONCES   // llena?
    DEVOLVER FALSO             // no cabe
  FIN SI                       // fin llena
  // primera casilla libre
  pos <- (q.frente + q.cant) MOD q.cap
  q.datos[pos] <- x            // guarda
  q.cant <- q.cant + 1         // una mas
  DEVOLVER VERDADERO           // exito
FIN FUNCION                    // cierra

FUNCION Desencolar(q)          // sale
  SI q.cant = 0 ENTONCES       // vacia?
    DEVOLVER FALSO, NULO       // nada
  FIN SI                       // fin vacia
  x <- q.datos[q.frente]       // el 1ro
  // avanza en circulo
  q.frente <- (q.frente + 1) MOD q.cap
  q.cant <- q.cant - 1         // una menos
  DEVOLVER VERDADERO, x        // entrega
FIN FUNCION                    // cierra
// pos es la primera casilla libre
// frente avanza en circulo
```

### 5. Traza de ejecución

Capacidad 4, vacía. `_` marca casillas libres (el valor viejo puede seguir ahí, pero no cuenta).

```text
 operacion    pos  frente cant  casillas
 -----------  ---  ------ ----  --------
 encola A      0      0     1   A _ _ _
 encola B      1      0     2   A B _ _
 encola C      2      0     3   A B C _
 desencola A   -      1     2   _ B C _
 desencola B   -      2     1   _ _ C _
 encola D      3      2     2   _ _ C D
 encola E      0      2     3   E _ C D
```

`E` volvió a la casilla 0: eso es dar la vuelta.

### 6. Reto práctico

Cinco personas `A B C D E` están en una cola. En cada ronda, dos pasan del frente al final y la siguiente sale. ¿Quién queda?

#### Solución

Es el **problema de Josefo**. Se simula con una cola.

```pseudo
// hasta quedar una
MIENTRAS LONGITUD(cola) > 1 HACER
  PARA i <- 1 HASTA 2 HACER    // dos pasan
    // del frente al final
    Encolar(cola, Desencolar(cola))
  FIN PARA                     // listo
  Desencolar(cola)             // sale una
FIN MIENTRAS                   // repite
// el MIENTRAS deja a una persona
// la linea interior la pasa al final
```

Aquí usamos versiones abreviadas que no devuelven el aviso de éxito.

```text
 ronda   al empezar   sale   queda
 -----   ----------   ----   -------
   1     A B C D E     C     D E A B
   2     D E A B       A     B D E
   3     B D E         E     B D
   4     B D           B     D
```

Queda **D**.

## 4.9 Funciones hash

### 1. Concepto intuitivo

En un guardarropa te dan un número según una regla, y así encuentran tu abrigo sin revisar todos.

Una **función hash** convierte un dato en un número que sirve para decidir dónde guardarlo.

### 2. El fundamento

Una función hash toma datos de cualquier tamaño y produce un valor en un rango fijo. Para una tabla de `m` casillas, el índice va de 0 a `m - 1`.

Una buena función para tablas:

- Es **determinista** dentro de la vida de la tabla: la misma clave da el mismo índice.
- Es **rápida**.
- **Reparte** bien las claves.
- Respeta que claves **iguales** den el mismo hash.

Como hay más claves posibles que casillas, habrá **colisiones**: claves distintas con el mismo índice. Es el principio del palomar (2.9).

Para textos es común un hash **polinómico**:

```text
 h <- (h * 31 + codigo) MOD m
```

El multiplicador hace que **el orden** de las letras influya. Pero hay que elegir bien `m`: si es 10, como `31 MOD 10 = 1`, multiplicar por 31 no cambia nada y el resultado depende solo de la suma. A menudo se usa un `m` primo.

Las funciones **criptográficas** tienen exigencias mucho mayores. Este hash **no** sirve para seguridad. Las contraseñas requieren funciones especiales, lentas y con sal, de bibliotecas confiables.

### 3. Esquema visual

```text
 clave "SOL" --> [ hash ] --> 8 --+
                                  |
                                  v
 indice:  0  1  2  3  4  5  6  7  8  9  10
        +--+--+--+--+--+--+--+--+--+--+--+
        |  |  |  |  |  |  |  |  |* |  |  |
        +--+--+--+--+--+--+--+--+--+--+--+

 Colision:

 clave X --> [ hash ] --+
                        +--> misma casilla
 clave Y --> [ hash ] --+
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Hash(clave, m)          // m > 0
  h <- 0                        // inicial
  // cada caracter
  PARA i <- 0 HASTA LONGITUD(clave) - 1 HACER
    // mezcla el codigo
    h <- h * 31 + CODIGO(clave[i])
    h <- h MOD m                // acota
  FIN PARA                      // siguiente
  DEVOLVER h                    // indice
FIN FUNCION                     // cierra
// el bucle mezcla cada caracter
// primero multiplica y suma el codigo
```

Aplicar `MOD` en cada vuelta evita que el número crezca sin control. Recorrer la clave cuesta tiempo proporcional a su longitud.

### 5. Traza de ejecución

`Hash("SOL", 11)`:

```text
 letra  codigo  h*31 + codigo   MOD 11
 -----  ------  -------------   ------
  "S"     83     0 + 83 =  83      6
  "O"     79   186 + 79 = 265      1
  "L"     76    31 + 76 = 107      8
 devuelve: 8
```

El índice 8 no dice cuál era la clave: muchos textos comparten ese valor. Por eso una tabla debe guardar también la clave y compararla.

### 6. Reto práctico

Calcula el hash de `"LOS"` con `m = 11`. Después calcula `"SOL"` y `"LOS"` con `m = 10`. ¿Qué observas?

#### Solución

Con `m = 11`:

```text
 "L"    0 + 76 =  76    MOD 11 = 10
 "O"  310 + 79 = 389    MOD 11 =  4
 "S"  124 + 83 = 207    MOD 11 =  9
```

`"LOS"` da 9 y `"SOL"` da 8: se distinguen.

Con `m = 10`, ambos dan **8**: colisionan. La suma de códigos es 238 en los dos, y con `m = 10` el multiplicador 31 actúa como 1. Toda reordenación de las mismas letras colisionará.

Un detalle numérico puede arruinar una función hash.

## 4.10 Tablas hash y colisiones

### 1. Concepto intuitivo

Un diccionario de pares **clave y valor**: das un nombre y recibes su dato casi al instante. La tabla calcula en qué casillero mirar.

Si dos claves quieren el mismo casillero, necesitas un plan.

### 2. El fundamento

Dos planes principales:

- **Encadenamiento:** cada casilla guarda una lista con todos los pares que caen en ella.
- **Direccionamiento abierto:** si la casilla está ocupada, se busca otra dentro de la tabla. En el **sondeo lineal** se prueba la siguiente, dando la vuelta.

El **factor de carga** es:

```text
 alfa = elementos / casillas
```

Cuanto mayor es, más colisiones. Cuando supera un umbral, se **redimensiona**: se crea una tabla mayor y se **reinsertan** todas las claves, porque el índice depende de `m`.

Si el hash reparte bien y `alfa` se mantiene acotado, insertar, buscar y borrar cuestan `O(1)` **en promedio** (insertar, además, amortizado por los redimensionados). En el **peor caso** cuestan `O(n)`.

Esto no cuenta el costo de calcular el hash de claves largas.

**Borrar con sondeo lineal** es delicado. Si dejas la casilla como vacía, una búsqueda puede detenerse antes de tiempo. Se usa una marca especial, llamada **lápida** (`BORRADO`).

Una tabla hash no mantiene las claves ordenadas por valor.

### 3. Esquema visual

Claves 10, 17, 24 y 5 con `h = k MOD 7`. Encadenamiento:

```text
 0: -
 1: -
 2: -
 3: --> [10] --> [17] --> [24]
 4: -
 5: --> [5]
 6: -
```

Sondeo lineal:

```text
 indice:   0    1    2    3    4    5    6
         +----+----+----+----+----+----+----+
         |    |    |    | 10 | 17 | 24 |  5 |
         +----+----+----+----+----+----+----+
 hogar:                   3    3    3    5
```

### 4. Pseudocódigo paso a paso

Versión con sondeo lineal para enteros no negativos, sin borrados. `VACIO` marca una casilla libre.

```pseudo
FUNCION Insertar(T, k)          // clave k
  m <- LONGITUD(T)              // casillas
  PARA p <- 0 HASTA m - 1 HACER // intentos
    i <- (k MOD m + p) MOD m    // casilla
    // libre o misma clave?
    SI T[i] = VACIO OR T[i] = k ENTONCES
      T[i] <- k                 // guarda
      DEVOLVER VERDADERO        // exito
    FIN SI                      // fin prueba
  FIN PARA                      // otra
  DEVOLVER FALSO                // llena
FIN FUNCION                     // cierra

FUNCION Buscar(T, k)            // esta?
  m <- LONGITUD(T)              // casillas
  PARA p <- 0 HASTA m - 1 HACER // intentos
    i <- (k MOD m + p) MOD m    // casilla
    SI T[i] = VACIO ENTONCES    // hueco
      DEVOLVER -1               // no esta
    FIN SI                      // fin hueco
    SI T[i] = k ENTONCES        // hallada
      DEVOLVER i                // posicion
    FIN SI                      // fin igual
  FIN PARA                      // otra
  DEVOLVER -1                   // no esta
FIN FUNCION                     // cierra
// el SI de Insertar admite libre o igual
```

### 5. Traza de ejecución

Inserciones en una tabla de 7 casillas:

```text
 clave  hogar  casillas probadas   queda en
 -----  -----  ------------------  --------
   10     3    3                       3
   17     3    3, 4                    4
   24     3    3, 4, 5                 5
    5     5    5, 6                    6
```

El 5 chocó aunque ninguna otra clave tenía su hogar. Las claves forman **grupos** que se alargan.

Buscar 31 (hogar 3): prueba 3, 4, 5, 6 y 0. La casilla 0 está vacía, así que devuelve -1.

El factor de carga es 4/7, cerca de 0.57.

### 6. Reto práctico

Si borras el 17 poniendo `VACIO` en la casilla 4, ¿qué pasa al buscar 24? Corrígelo.

#### Solución

```text
 buscar 24, hogar 3:
 casilla 3 -> 10   no es
 casilla 4 -> VACIO  --> devuelve -1  (mal)
```

El 24 sigue en la casilla 5, pero la búsqueda ya no llega.

La corrección es poner `BORRADO` en la casilla 4:

- Al **buscar**, una lápida no detiene: se sigue.
- Al **insertar**, la lápida se puede reutilizar, pero solo después de comprobar que la clave no está más adelante.

```text
 casilla 3 -> 10        sigue
 casilla 4 -> BORRADO   sigue
 casilla 5 -> 24        hallada
```

Si se acumulan muchas lápidas, conviene reconstruir la tabla.

## 4.11 Árboles: vocabulario y recorridos

### 1. Concepto intuitivo

Las carpetas de tu equipo forman un **árbol**: una carpeta principal contiene otras, que contienen otras. No hay ciclos.

En informática el árbol se dibuja al revés: la raíz arriba.

### 2. El fundamento

Vocabulario:

- **Nodo:** cada elemento. **Raíz:** el único sin padre.
- **Padre e hijo:** relación directa. **Hermanos:** comparten padre.
- **Hoja:** nodo sin hijos.
- **Profundidad:** aristas desde la raíz hasta el nodo.
- **Altura:** aristas del camino más largo hasta una hoja. Un árbol de un nodo tiene altura 0; el vacío, -1.
- **Subárbol:** un nodo con todos sus descendientes.

Un árbol con `n >= 1` nodos tiene exactamente `n - 1` aristas.

En un árbol **binario** cada nodo tiene a lo sumo dos hijos: `izq` y `der`. Es una estructura **recursiva**: cada hijo es la raíz de otro árbol binario.

Recorridos:

- **Preorden:** nodo, izquierda, derecha.
- **Inorden:** izquierda, nodo, derecha.
- **Postorden:** izquierda, derecha, nodo.
- **Por niveles:** de arriba abajo con una cola.

Todos visitan cada nodo una vez: `O(n)`.

### 3. Esquema visual

```text
                 [A]            nivel 0
               /     \
            [B]       [C]       nivel 1
           /   \         \
         [D]   [E]       [F]    nivel 2

 raiz: A      hojas: D, E, F
 altura: 2
```

```text
 preorden:   A B D E C F
 inorden:    D B E A C F
 postorden:  D E B F C A
 niveles:    A B C D E F
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Inorden(n, salida)     // recorre
  SI n = NULO ENTONCES         // vacio
    DEVOLVER                   // caso base
  FIN SI                       // fin base
  Inorden(n.izq, salida)       // izquierda
  AGREGAR(salida, n.valor)     // el nodo
  Inorden(n.der, salida)       // derecha
FIN FUNCION                    // cierra

FUNCION PorNiveles(raiz)       // anchura
  salida <- []                 // orden
  cola <- [raiz]               // no NULO
  i <- 0                       // frente
  // atiende la cola
  MIENTRAS i < LONGITUD(cola) HACER
    n <- cola[i]               // frente
    i <- i + 1                 // avanza
    AGREGAR(salida, n.valor)   // visita
    SI n.izq <> NULO ENTONCES  // hijo 1
      AGREGAR(cola, n.izq)     // a la cola
    FIN SI                     // fin hijo 1
    SI n.der <> NULO ENTONCES  // hijo 2
      AGREGAR(cola, n.der)     // a la cola
    FIN SI                     // fin hijo 2
  FIN MIENTRAS                 // repite
  DEVOLVER salida              // resultado
FIN FUNCION                    // cierra
// el MIENTRAS atiende la cola
```

Aquí la cola es una lista con un índice de frente: no se borra nada, solo se avanza.

### 5. Traza de ejecución

`PorNiveles(A)`:

```text
 visita   agrega    pendientes
 ------   -------   ----------
 (inicio)    -      A
    A       B, C    B C
    B       D, E    C D E
    C        F      D E F
    D        -      E F
    E        -      F
    F        -      (nada)
```

`Inorden(A)` baja primero a `B` y después a `D`. `D` es lo primero que se anota, seguido de `B`, `E`, `A`, `C` y `F`.

### 6. Reto práctico

Escribe funciones recursivas para la **altura** y el **número de hojas**. Aplícalas al árbol del esquema.

#### Solución

```pseudo
FUNCION Altura(n)            // en aristas
  SI n = NULO ENTONCES       // vacio
    DEVOLVER -1              // convenio
  FIN SI                     // fin base
  a <- Altura(n.izq)         // lado izq
  b <- Altura(n.der)         // lado der
  SI a > b ENTONCES          // mayor?
    DEVOLVER 1 + a           // por izq
  FIN SI                     // fin prueba
  DEVOLVER 1 + b             // por der
FIN FUNCION                  // cierra

FUNCION Hojas(n)             // cuenta
  SI n = NULO ENTONCES       // vacio
    DEVOLVER 0               // ninguna
  FIN SI                     // fin base
  // no tiene hijos?
  SI n.izq = NULO AND n.der = NULO ENTONCES
    DEVOLVER 1               // es hoja
  FIN SI                     // fin hoja
  // suma ambos lados
  DEVOLVER Hojas(n.izq) + Hojas(n.der)
FIN FUNCION                  // cierra
// el 2do SI detecta nodos sin hijos
// la ultima linea suma ambos lados
```

```text
 nodo   altura   hojas
 ----   ------   -----
  D        0       1
  E        0       1
  F        0       1
  B        1       2
  C        1       1
  A        2       3
```

Se calculan de abajo hacia arriba, como un postorden.

## 4.12 Árboles binarios de búsqueda (BST)

### 1. Concepto intuitivo

El juego de adivinar un número: "¿mayor o menor?". Con cada respuesta descartas una zona. Un **BST** guarda los datos organizados para jugar así.

### 2. El fundamento

La **regla del BST**, usando claves sin repetidos: para todo nodo,

- **Todas** las claves de su subárbol izquierdo son menores.
- **Todas** las de su subárbol derecho son mayores.

No basta con comparar cada nodo con sus hijos directos.

Gracias a la regla, el recorrido **inorden** entrega las claves ordenadas.

Buscar e insertar bajan por un solo camino: cuestan `O(h)`, donde `h` es la altura.

**Eliminar** tiene tres casos:

1. **Hoja:** se quita.
2. **Un hijo:** el hijo ocupa su lugar.
3. **Dos hijos:** se copia la clave de su **sucesor** (el mínimo del subárbol derecho) y después se elimina el sucesor.

Si el árbol está equilibrado, `h` es `O(log n)`. Si insertas datos ya ordenados, se vuelve una cadena y `h = n - 1`: todo cuesta `O(n)`.

Los árboles **balanceados**, como **AVL** y **rojo-negro**, garantizan altura `O(log n)`. Usan **rotaciones**, que reacomodan nodos sin romper el orden.

### 3. Esquema visual

Tras insertar 50, 30, 70, 20, 40, 60 y 80:

```text
                  [50]
               /        \
           [30]          [70]
          /    \        /    \
       [20]   [40]   [60]   [80]
```

Insertando 1, 2, 3, 4 en orden:

```text
 [1]
    \
    [2]
       \
       [3]
          \
          [4]
```

Una rotación a la derecha conserva el orden:

```text
       [y]                 [x]
      /   \               /   \
    [x]    C     --->    A    [y]
   /   \                     /   \
  A     B                   B     C
```

### 4. Pseudocódigo paso a paso

Cada función devuelve la raíz del subárbol, que puede cambiar. `NUEVO Arbol(k)` crea un nodo sin hijos.

```pseudo
FUNCION Insertar(n, k)           // en n
  SI n = NULO ENTONCES           // hueco
    DEVOLVER NUEVO Arbol(k)      // crea
  FIN SI                         // fin hueco
  SI k < n.clave ENTONCES        // menor
    n.izq <- Insertar(n.izq, k)  // baja izq
  SINO SI k > n.clave ENTONCES   // mayor
    n.der <- Insertar(n.der, k)  // baja der
  FIN SI                         // repetida
  DEVOLVER n                     // raiz
FIN FUNCION                      // cierra

FUNCION Eliminar(n, k)           // quita k
  SI n = NULO ENTONCES           // no esta
    DEVOLVER NULO                // nada
  FIN SI                         // fin base
  SI k < n.clave ENTONCES        // a la izq
    n.izq <- Eliminar(n.izq, k)  // baja
  SINO SI k > n.clave ENTONCES   // a la der
    n.der <- Eliminar(n.der, k)  // baja
  SINO                           // hallado
    SI n.izq = NULO ENTONCES     // sin izq
      DEVOLVER n.der             // sube der
    FIN SI                       // fin caso
    SI n.der = NULO ENTONCES     // sin der
      DEVOLVER n.izq             // sube izq
    FIN SI                       // fin caso
    s <- n.der                   // sucesor
    MIENTRAS s.izq <> NULO HACER // minimo
      s <- s.izq                 // baja
    FIN MIENTRAS                 // hallado
    n.clave <- s.clave           // copia
    // borra el sucesor
    n.der <- Eliminar(n.der, s.clave)
  FIN SI                         // cierra
  DEVOLVER n                     // raiz
FIN FUNCION                      // cierra
// la penultima recursion borra el sucesor
```

### 5. Traza de ejecución

Buscar 60 en el árbol del esquema:

```text
 nodo   comparacion   decision
 ----   -----------   --------
  50     60 > 50      derecha
  70     60 < 70      izquierda
  60     60 = 60      hallado
```

Eliminar 50, que tiene dos hijos:

```text
 paso                    resultado
 ----------------------  -------------
 ir a la derecha         70
 bajar a la izquierda    60 (sucesor)
 copiar 60 en la raiz    raiz = 60
 borrar 60 de abajo      era una hoja
```

```text
                  [60]
               /        \
           [30]          [70]
          /    \             \
       [20]   [40]          [80]

 inorden: 20 30 40 60 70 80
```

### 6. Reto práctico

Inserta en un BST vacío las claves en estos dos órdenes y compara alturas: (a) 1,2,3,4,5; (b) 3,1,4,2,5.

#### Solución

```text
 (a)                      (b)

 1                              3
  \                           /   \
   2                         1     4
    \                         \     \
     3                         2     5
      \
       4
        \
         5

 altura 4                  altura 2
```

Las claves son las mismas y el inorden de ambos es `1 2 3 4 5`. Solo cambió el orden de llegada.

En (a) buscar el 5 toma 5 comparaciones de nodos; en (b), 3. Un árbol que se balancea solo evita depender de esa suerte.

## 4.13 Montículos binarios (Heaps)

### 1. Concepto intuitivo

En una sala de urgencias pasa primero el caso más grave, no quien llegó antes. Necesitas sacar siempre el más prioritario y admitir nuevos casos.

Un **montículo** hace eso sin mantener todo ordenado.

### 2. El fundamento

Un montículo binario **mínimo** cumple:

1. **Forma:** es un árbol binario **completo**. Los niveles se llenan de izquierda a derecha.
2. **Orden:** cada padre es menor o igual que sus hijos.

Así, el mínimo está en la raíz. Entre hermanos no hay ningún orden. No es un BST.

Como el árbol es completo, se guarda en un array sin punteros:

```text
 padre(i)      = (i - 1) DIV 2     si i > 0
 hijo_izq(i)   = 2*i + 1
 hijo_der(i)   = 2*i + 2
```

- **Insertar:** se pone al final y **sube** mientras sea menor que su padre.
- **Extraer el mínimo:** se guarda la raíz, el último pasa a la raíz y **baja** cambiándose con su hijo menor.

La altura es de orden `log n`. Insertar y extraer son `O(log n)`; mirar el mínimo, `O(1)`.

Construir un montículo a partir de `n` datos se puede hacer en `O(n)`. Extrayendo todo se obtiene **HeapSort**, `O(n log n)`.

Es la base habitual de las colas de prioridad. No es el "heap" de memoria de 3.8.

### 3. Esquema visual

```text
 Como arbol:            Como array:

          [3]            i: 0 1 2 3 4
        /     \            +-+-+-+-+-+
      [5]     [8]          |3|5|8|9|6|
     /   \                 +-+-+-+-+-+
   [9]   [6]
```

Insertar 2:

```text
 [3,5,8,9,6,2]   2 en i=5, padre i=2 (8)
 [3,5,2,9,6,8]   2 en i=2, padre i=0 (3)
 [2,5,3,9,6,8]   2 en la raiz
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION InsertarMonton(h, x)    // sube
  AGREGAR(h, x)                 // al final
  i <- LONGITUD(h) - 1          // su lugar
  MIENTRAS i > 0 HACER          // no raiz
    p <- (i - 1) DIV 2          // padre
    SI h[p] <= h[i] ENTONCES    // en orden?
      DEVOLVER                  // listo
    FIN SI                      // fin prueba
    aux <- h[p]                 // cambia
    h[p] <- h[i]                // sube hijo
    h[i] <- aux                 // baja padre
    i <- p                      // sigue
  FIN MIENTRAS                  // repite
FIN FUNCION                     // cierra
```

La bajada se pide en el reto.

### 5. Traza de ejecución

`InsertarMonton([3,5,8,9,6], 2)`:

```text
  i   p   h[p]  h[i]  accion   h
 --- ---  ----  ----  ------  -------------
  5   2    8     2    cambia  [3,5,2,9,6,8]
  2   0    3     2    cambia  [2,5,3,9,6,8]
  0   -    -     -    fin     [2,5,3,9,6,8]
```

Solo se tocaron las posiciones de un camino hasta la raíz.

### 6. Reto práctico

Escribe `ExtraerMin` y aplícalo a `[2,5,3,9,6,8]`.

#### Solución

```pseudo
// requiere un monton no vacio
FUNCION ExtraerMin(h)           // baja
  minimo <- h[0]                // guarda
  ultimo <- QuitarUltimo(h)     // saca fin
  SI LONGITUD(h) = 0 ENTONCES   // era 1
    DEVOLVER minimo             // listo
  FIN SI                        // fin caso
  h[0] <- ultimo                // a la raiz
  i <- 0                        // posicion
  // mientras tenga hijos
  MIENTRAS 2*i + 1 < LONGITUD(h) HACER
    c <- 2*i + 1                // hijo izq
    SI c+1 < LONGITUD(h) ENTONCES // hay 2
      SI h[c+1] < h[c] ENTONCES // menor?
        c <- c + 1              // el der
      FIN SI                    // fin menor
    FIN SI                      // fin hay 2
    SI h[i] <= h[c] ENTONCES    // en orden
      DEVOLVER minimo           // listo
    FIN SI                      // fin orden
    aux <- h[i]                 // cambia
    h[i] <- h[c]                // sube hijo
    h[c] <- aux                 // baja
    i <- c                      // sigue
  FIN MIENTRAS                  // repite
  DEVOLVER minimo               // el menor
FIN FUNCION                     // cierra
// el MIENTRAS sigue si hay hijos
```

```text
 paso             h             i   hijo
 ---------------  -----------  ---  ----
 subir ultimo     [8,5,3,9,6]   0    -
 cambia con 3     [3,5,8,9,6]   2    2
 sin hijos        [3,5,8,9,6]   2    -
 devuelve: 2
```

## 4.14 Grafos y su representación

### 1. Concepto intuitivo

Un mapa de ciudades unidas por carreteras, una red de amistades o páginas con enlaces: todo son puntos conectados. Eso es un **grafo**.

### 2. El fundamento

Un grafo es un par `(V, E)`: un conjunto de **vértices** y un conjunto de **aristas** que los unen.

- **Dirigido:** las aristas tienen sentido. **No dirigido:** valen en ambos.
- **Ponderado:** cada arista tiene un peso.
- **Vecinos:** vértices unidos por una arista.
- **Grado:** número de aristas de un vértice. En grafos dirigidos hay grado de entrada y de salida.
- **Camino:** secuencia de vértices unidos. **Ciclo:** camino que vuelve al inicio sin repetir aristas.
- **Conexo:** en un grafo no dirigido, hay camino entre todo par.

Un árbol es un grafo no dirigido, conexo y sin ciclos.

En un grafo no dirigido sin lazos, la suma de grados es `2 * |E|`: cada arista cuenta en sus dos extremos.

Representaciones:

- **Matriz de adyacencia:** tabla `V x V`. Consultar una arista es `O(1)`; el espacio es `O(V^2)`.
- **Lista de adyacencia:** para cada vértice, sus vecinos. El espacio es `O(V + E)`.

Los grafos con pocas aristas se llaman **dispersos** y suelen ir en listas.

### 3. Esquema visual

Grafo que usaremos:

```text
        [A]-------[B]
         |         |
         |         |
        [C]-------[D]-------[E]
```

```text
 Lista de adyacencia:

 A: B, C
 B: A, D
 C: A, D
 D: B, C, E
 E: D
```

```text
 Matriz:    A B C D E
          A 0 1 1 0 0
          B 1 0 0 1 0
          C 1 0 0 1 0
          D 0 1 1 0 1
          E 0 0 0 1 0
```

La matriz de un grafo no dirigido es simétrica.

### 4. Pseudocódigo paso a paso

Numeramos A=0, B=1, C=2, D=3, E=4.

```pseudo
FUNCION CrearGrafo(n, aristas)  // lista
  g <- []                       // vacio
  PARA i <- 0 HASTA n - 1 HACER // vertices
    AGREGAR(g, [])              // sin vec.
  FIN PARA                      // otro
  // cada arista
  PARA k <- 0 HASTA LONGITUD(aristas) - 1
  HACER                         // arista
    u <- aristas[k][0]          // extremo 1
    v <- aristas[k][1]          // extremo 2
    AGREGAR(g[u], v)            // u ve a v
    AGREGAR(g[v], u)            // v ve a u
  FIN PARA                      // otra
  DEVOLVER g                    // grafo
FIN FUNCION                     // cierra
// el 2do PARA recorre las aristas

// las cinco aristas
aristas <- [[0,1],[0,2],[1,3],[2,3],[3,4]]
// cinco conexiones del dibujo
```

Para un grafo dirigido se omitiría la línea `AGREGAR(g[v], u)`.

### 5. Traza de ejecución

```text
 arista   g[0]   g[1]   g[2]   g[3]    g[4]
 ------   -----  -----  -----  ------  ----
 inicio   []     []     []     []      []
 0-1      [1]    [0]    []     []      []
 0-2      [1,2]  [0]    [0]    []      []
 1-3      [1,2]  [0,3]  [0]    [1]     []
 2-3      [1,2]  [0,3]  [0,3]  [1,2]   []
 3-4      [1,2]  [0,3]  [0,3]  [1,2,4] [3]
```

Los grados son 2, 2, 2, 3 y 1. Suman 10, que es `2 * 5` aristas.

### 6. Reto práctico

Para un grafo dirigido con aristas `A->B`, `A->C`, `C->B`, escribe su matriz y el grado de entrada y salida de cada vértice.

#### Solución

La fila es el origen y la columna, el destino.

```text
        A B C     salida
      A 0 1 1       2
      B 0 0 0       0
      C 0 1 0       1
 entr.  0 2 1
```

La matriz **no** es simétrica. La suma de salidas (3) y la de entradas (3) coinciden con el número de aristas.

`A` solo envía y `B` solo recibe. En un grafo de dependencias, esto ayuda a decidir qué hacer primero.

## 4.15 Recorrer grafos: BFS y DFS

### 1. Concepto intuitivo

Para explorar un laberinto puedes revisar primero todo lo cercano, como ondas en el agua (**BFS**). O seguir un pasillo hasta el fondo y retroceder (**DFS**).

### 2. El fundamento

**BFS** (en anchura) usa una **cola**. Visita primero el origen, luego los vértices a 1 arista, después a 2, y así sucesivamente.

Por eso halla caminos con el **menor número de aristas** en grafos sin pesos.

**DFS** (en profundidad) usa una **pila**, a menudo la de la recursión. Avanza todo lo posible antes de retroceder. Sirve para detectar ciclos, hallar componentes y ordenar dependencias en grafos sin ciclos.

Como un grafo puede tener ciclos, hay que marcar los **visitados**. En BFS se marca **al encolar**, para no meter el mismo vértice dos veces.

Con lista de adyacencia, ambos cuestan `O(V + E)` en total: cada vértice se procesa una vez y cada arista se mira una cantidad fija de veces.

El orden concreto depende de cómo estén ordenadas las listas de vecinos.

Si el grafo no es conexo, solo se alcanza una parte. Para recorrerlo entero, se reinicia desde cada vértice no visitado.

### 3. Esquema visual

BFS desde A, por capas:

```text
 distancia 0:        [A]
                    /   \
 distancia 1:     [B]   [C]
                    \   /
 distancia 2:        [D]
                      |
 distancia 3:        [E]
```

DFS desde A:

```text
 A --> B --> D --> C   (sin salida)
                   |
             regresa a D
                   |
                   +--> E
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION BFS(g, origen)          // anchura
  n <- LONGITUD(g)              // vertices
  dist <- []                    // distancias
  PARA i <- 0 HASTA n - 1 HACER // todos
    AGREGAR(dist, -1)           // sin ver
  FIN PARA                      // otro
  dist[origen] <- 0             // inicio
  cola <- [origen]              // frontera
  f <- 0                        // frente
  // queda frontera
  MIENTRAS f < LONGITUD(cola) HACER
    u <- cola[f]                // atiende
    f <- f + 1                  // avanza
    // cada vecino
    PARA k <- 0 HASTA LONGITUD(g[u]) - 1
    HACER                       // vecino
      v <- g[u][k]              // cual
      SI dist[v] = -1 ENTONCES  // nuevo?
        dist[v] <- dist[u] + 1  // marca
        AGREGAR(cola, v)        // encola
      FIN SI                    // fin nuevo
    FIN PARA                    // otro
  FIN MIENTRAS                  // repite
  DEVOLVER cola, dist           // orden
FIN FUNCION                     // cierra
// el MIENTRAS vacia la frontera
// el PARA interno mira los vecinos

FUNCION DFS(g, u, visto, orden) // fondo
  visto[u] <- VERDADERO         // marca
  AGREGAR(orden, u)             // anota
  // cada vecino
  PARA k <- 0 HASTA LONGITUD(g[u]) - 1
  HACER                         // vecino
    v <- g[u][k]                // cual
    SI NOT visto[v] ENTONCES    // nuevo?
      DFS(g, v, visto, orden)   // baja
    FIN SI                      // fin nuevo
  FIN PARA                      // otro
FIN FUNCION                     // cierra
// el PARA recorre vecinos de u
```

### 5. Traza de ejecución

BFS desde A. `dist` se muestra en el orden A B C D E.

```text
 atiende  descubre  cola pendiente  dist
 -------  --------  --------------  ------
 inicio      A      A               0----
    A       B, C    B C             011--
    B        D      C D             0112-
    C        -      D               0112-
    D        E      E               01123
    E        -      (vacia)         01123
```

DFS desde A, con vecinos en orden alfabético:

```text
 llamada   orden hasta ahora
 -------   -----------------
 DFS(A)    A
 DFS(B)    A B
 DFS(D)    A B D
 DFS(C)    A B D C
 DFS(E)    A B D C E
```

`E` se llama desde `D`, después de volver de `C`.

### 6. Reto práctico

Modifica BFS para guardar el **padre** de cada vértice y reconstruye el camino más corto de A a E.

#### Solución

Al descubrir `v` desde `u`, se añade `padre[v] <- u`. `padre` empieza con -1 en todas las posiciones. Después se sigue la cadena hacia atrás.

```pseudo
camino <- []                 // al reves
x <- destino                 // desde el fin
MIENTRAS x <> -1 HACER       // hay padre
  AGREGAR(camino, x)         // anota
  x <- padre[x]              // retrocede
FIN MIENTRAS                 // repite
Invertir(camino)             // en orden
```

El destino debe ser alcanzable (`dist` distinto de -1).

```text
 vertice   A    B    C    D    E
 padre     -    A    A    B    D

 hacia atras:  E, D, B, A
 invertido:    A, B, D, E
```

El camino tiene 3 aristas. `A, C, D, E` es igual de corto: BFS devuelve uno de los óptimos.

## 4.16 Caminos mínimos: Dijkstra

### 1. Concepto intuitivo

Un navegador no busca la ruta con menos calles, sino la de **menor tiempo**. Cuando las aristas tienen costo, contar aristas ya no basta.

### 2. El fundamento

El algoritmo de **Dijkstra** halla las distancias mínimas desde un origen cuando **ningún peso es negativo**.

1. La distancia del origen es 0; las demás, infinito.
2. Elige el vértice no fijado con la menor distancia provisional.
3. **Fíjalo.**
4. **Relaja** sus aristas: si pasar por él mejora la distancia a un vecino, actualízala.
5. Repite.

Relajar la arista de `u` a `v` con peso `w`:

```text
 si dist[u] + w < dist[v]:
     dist[v] = dist[u] + w
```

¿Por qué se puede fijar el menor? Cualquier otro camino hacia él tendría que salir por un vértice pendiente que ya está igual o más lejos. Sin pesos negativos, seguir avanzando no puede abaratarlo.

Con pesos negativos esa razón falla. Para esos casos existe, por ejemplo, **Bellman-Ford**.

La versión simple, que busca el mínimo recorriendo todo, cuesta `O(V^2 + E)`. Con una cola de prioridad basada en montículo binario es típico `O((V + E) log V)`.

### 3. Esquema visual

Grafo no dirigido con pesos:

```text
              4              1
       [A]----------[B]------------[D]
         \         /              /  \
          \1     2/            5 /    \3
           \     /              /      \
            +--[C]-------------+       [E]
```

Aristas: A-B 4, A-C 1, C-B 2, B-D 1, C-D 5 y D-E 3.

```text
 El camino directo A-B cuesta 4.
 El rodeo A-C-B cuesta 1 + 2 = 3.
```

### 4. Pseudocódigo paso a paso

Cada `g[u]` es una lista de pares `[v, w]`. `INF` representa infinito.

```pseudo
// requiere pesos >= 0
FUNCION Dijkstra(g, origen)     // minimos
  n <- LONGITUD(g)              // vertices
  dist <- ListaDe(n, INF)       // sin ruta
  fijo <- ListaDe(n, FALSO)     // ninguno
  dist[origen] <- 0             // inicio
  PARA paso <- 1 HASTA n HACER  // n veces
    u <- -1                     // elegido
    PARA i <- 0 HASTA n - 1 HACER // busca
      // el pendiente mas cercano
      SI NOT fijo[i] AND (u = -1 OR
         dist[i] < dist[u]) ENTONCES
        u <- i                  // el menor
      FIN SI                    // fin prueba
    FIN PARA                    // otro
    fijo[u] <- VERDADERO        // definitivo
    // cada vecino
    PARA k <- 0 HASTA LONGITUD(g[u]) - 1
    HACER                       // arista
      v <- g[u][k][0]           // vecino
      w <- g[u][k][1]           // peso
      // la ruta nueva mejora?
      SI dist[u] + w < dist[v] ENTONCES
        dist[v] <- dist[u] + w  // mejora
      FIN SI                    // fin relax
    FIN PARA                    // otra
  FIN PARA                      // otro paso
  DEVOLVER dist                 // minimos
FIN FUNCION                     // cierra
// el SI largo elige el pendiente menor
// el PARA de k recorre las aristas
// el ultimo SI compara la ruta nueva
```

`ListaDe(n, x)` crea una lista con `n` copias de `x`. Sumar algo a `INF` sigue dando `INF`.

### 5. Traza de ejecución

`?` representa infinito.

```text
 fija   A    B    C    D    E
 -----  ---  ---  ---  ---  ---
 -       0    ?    ?    ?    ?
 A       0    4    1    ?    ?
 C       0    3    1    6    ?
 B       0    3    1    4    ?
 D       0    3    1    4    7
 E       0    3    1    4    7
```

La distancia a `B` bajó de 4 a 3, y a `D`, de 6 a 4. Guardando el padre en cada mejora, el camino a `E` es `A, C, B, D, E`: 1 + 2 + 1 + 3 = 7.

### 6. Reto práctico

Si la arista C-B pasa a costar 10, recalcula las distancias y el camino a E.

#### Solución

```text
 fija   A    B    C    D    E
 -----  ---  ---  ---  ---  ---
 -       0    ?    ?    ?    ?
 A       0    4    1    ?    ?
 C       0    4    1    6    ?
 B       0    4    1    5    ?
 D       0    4    1    5    8
 E       0    4    1    5    8
```

El nuevo camino es `A, B, D, E`, con costo **8**.

Desde `C`, la ruta a `B` costaría 11, que no mejora 4. Ante datos que cambian, el algoritmo se vuelve a ejecutar.

## 4.17 Búsqueda lineal y binaria

### 1. Concepto intuitivo

Para hallar un calcetín en un cajón revuelto, revisas uno por uno. Para buscar una palabra en un diccionario impreso, abres por la mitad y descartas un lado.

### 2. El fundamento

La **búsqueda lineal** revisa en orden. Funciona con cualquier lista y cuesta `O(n)`.

La **búsqueda binaria** exige una lista **ordenada** con acceso rápido por índice. Mira el centro:

- Si es el objetivo, termina.
- Si el centro es menor, descarta la mitad izquierda.
- Si es mayor, descarta la derecha.

Invariante: si el objetivo está en la lista, está entre las posiciones `bajo` y `alto`.

Cada paso deja a lo sumo la mitad. Por eso cuesta `O(log n)`: en un millón de datos bastan 20 comparaciones de posición central.

Errores típicos:

- Escribir `bajo <- medio` sin el `+ 1`: puede crear un bucle infinito.
- Usar `<` donde iba `<=`: deja un elemento sin revisar.

En lenguajes con enteros de tamaño fijo, `(bajo + alto) DIV 2` puede desbordarse. Es más seguro `bajo + (alto - bajo) DIV 2`.

Ordenar cuesta tiempo. Para una sola búsqueda en datos desordenados, la lineal es mejor. Si habrá muchas, ordenar puede compensar.

### 3. Esquema visual

Buscar 31:

```text
 indice:  0   1   2   3   4   5   6   7
        +---+---+---+---+---+---+---+---+
        | 3 | 8 |12 |19 |23 |31 |42 |57 |
        +---+---+---+---+---+---+---+---+
          b           m               a
        19 < 31: descartar la izquierda
                          b   m       a
                          4   5       7
        31 = 31: hallado en 5
```

### 4. Pseudocódigo paso a paso

```pseudo
// t ordenada de menor a mayor
FUNCION Binaria(t, x)           // busca x
  bajo <- 0                     // limite
  alto <- LONGITUD(t) - 1       // limite
  MIENTRAS bajo <= alto HACER   // quedan
    // punto central
    medio <- bajo + (alto - bajo) DIV 2
    SI t[medio] = x ENTONCES    // hallado
      DEVOLVER medio            // posicion
    SINO SI t[medio] < x ENTONCES // chico
      bajo <- medio + 1         // derecha
    SINO                        // grande
      alto <- medio - 1         // izquierda
    FIN SI                      // cierra
  FIN MIENTRAS                  // repite
  DEVOLVER -1                   // no esta
FIN FUNCION                     // cierra
// medio es el punto central
```

### 5. Traza de ejecución

Buscar 31:

```text
 bajo  alto  medio  t[medio]  decision
 ----  ----  -----  --------  ---------
   0     7     3       19     derecha
   4     7     5       31     devuelve 5
```

Buscar 10, que no está:

```text
 bajo  alto  medio  t[medio]  decision
 ----  ----  -----  --------  ----------
   0     7     3       19     izquierda
   0     2     1        8     derecha
   2     2     2       12     izquierda
   2     1     -        -     devuelve -1
```

Al cruzarse los límites no queda ningún candidato.

### 6. Reto práctico

Con repetidos, `Binaria` puede devolver cualquiera de ellos. Modifícala para hallar la **primera** aparición. Prueba `[2,4,4,4,7]` buscando 4.

#### Solución

Al encontrar el valor, no se termina: se anota y se sigue por la izquierda.

```pseudo
FUNCION Primera(t, x)          // 1ra vez
  bajo <- 0                    // limite
  alto <- LONGITUD(t) - 1      // limite
  r <- -1                      // sin hallar
  MIENTRAS bajo <= alto HACER  // quedan
    // punto central
    medio <- bajo + (alto - bajo) DIV 2
    SI t[medio] = x ENTONCES   // hallado
      r <- medio               // anota
      alto <- medio - 1        // mas a izq
    SINO SI t[medio] < x ENTONCES // chico
      bajo <- medio + 1        // derecha
    SINO                       // grande
      alto <- medio - 1        // izquierda
    FIN SI                     // cierra
  FIN MIENTRAS                 // repite
  DEVOLVER r                   // posicion
FIN FUNCION                    // cierra
// medio es el punto central
```

```text
 bajo  alto  medio  t[medio]   r
 ----  ----  -----  --------  ----
   0     4     2        4       2
   0     1     0        2       2
   1     1     1        4       1
   1     0     -        -       1
```

Devuelve **1** y sigue siendo `O(log n)`.

## 4.18 Ordenamientos elementales

### 1. Concepto intuitivo

Cuando ordenas cartas en la mano, tomas una nueva y la deslizas hasta su lugar. Eso es **ordenar por inserción**.

### 2. El fundamento

Tres métodos sencillos:

- **Burbuja:** compara vecinos y los intercambia si están al revés. En cada pasada, el mayor pendiente llega al final.
- **Selección:** busca el menor de lo pendiente y lo coloca al inicio.
- **Inserción:** mantiene ordenada la parte izquierda e inserta ahí el siguiente.

Los tres cuestan `O(n^2)` en el peor caso y usan `O(1)` de memoria auxiliar.

- **Inserción** cuesta `O(n)` si los datos ya están ordenados. Va bien con listas pequeñas o casi ordenadas.
- **Burbuja** también es `O(n)` en ese caso si se detiene al no haber cambios.
- **Selección** siempre hace del orden de `n^2` comparaciones, pero pocos intercambios.

Un ordenamiento es **estable** si los elementos con la misma clave conservan su orden relativo. Inserción y burbuja (cambiando solo si es estrictamente mayor) lo son. La selección con intercambios, en general, no.

La estabilidad permite ordenar primero por nombre y luego por curso, conservando los nombres ordenados dentro de cada curso.

En proyectos reales usa la función de ordenamiento de tu lenguaje, y revisa si es estable.

### 3. Esquema visual

Inserción: la barra separa lo ordenado.

```text
 [ 5 | 2  4  6  1 ]
 [ 2  5 | 4  6  1 ]
 [ 2  4  5 | 6  1 ]
 [ 2  4  5  6 | 1 ]
 [ 1  2  4  5  6 |]
```

Selección: se elige el mínimo.

```text
 [ 5  2  4  6  1 ]   min = 1
 [ 1 | 2  4  6  5 ]  cambia 1 y 5
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Insercion(t)            // en sitio
  // toma cada elemento
  PARA i <- 1 HASTA LONGITUD(t) - 1 HACER
    x <- t[i]                   // carta
    j <- i - 1                  // a la izq
    // abre espacio
    MIENTRAS j >= 0 AND t[j] > x HACER
      t[j + 1] <- t[j]          // desplaza
      j <- j - 1                // sigue
    FIN MIENTRAS                // lugar
    t[j + 1] <- x               // inserta
  FIN PARA                      // siguiente
FIN FUNCION                     // cierra
// el PARA toma cada elemento
// el MIENTRAS abre espacio
```

Supone cortocircuito: si `j` es -1, no se evalúa `t[j]`.

### 5. Traza de ejecución

`Insercion([5, 2, 4, 6, 1])`:

```text
  i   x   desplazados   t al final
 ---  --  -----------   -----------
  1   2        1        [2,5,4,6,1]
  2   4        1        [2,4,5,6,1]
  3   6        0        [2,4,5,6,1]
  4   1        4        [1,2,4,5,6]
 total de desplazamientos: 6
```

Los 6 desplazamientos equivalen a los 6 pares que estaban en orden incorrecto, llamados **inversiones**.

Invariante: al terminar la vuelta `i`, las posiciones 0 a `i` contienen sus elementos originales, ordenados.

### 6. Reto práctico

Escribe burbuja con parada temprana y trázala con `[3, 1, 2]`.

#### Solución

```pseudo
FUNCION Burbuja(t)             // en sitio
  fin <- LONGITUD(t) - 1       // limite
  REPETIR                      // pasadas
    cambio <- FALSO            // sin mover
    // pares vecinos
    PARA j <- 0 HASTA fin - 1 HACER
      SI t[j] > t[j + 1] ENTONCES // mal
        aux <- t[j]            // salva
        t[j] <- t[j + 1]       // mueve
        t[j + 1] <- aux        // repone
        cambio <- VERDADERO    // hubo
      FIN SI                   // fin prueba
    FIN PARA                   // otro par
    fin <- fin - 1             // fijo el max
  HASTA NOT cambio             // ordenada
FIN FUNCION                    // cierra
// el PARA compara pares vecinos
```

```text
 pasada  j   compara   t
 ------ ---  -------  --------
   1     0    3 > 1   [1,3,2]
   1     1    3 > 2   [1,2,3]
   2     0    1 > 2   [1,2,3]
 sin cambios en la pasada 2: termina
```

La segunda pasada no mueve nada y confirma que la lista está ordenada.

## 4.19 MergeSort trazado

### 1. Concepto intuitivo

Dos montones de exámenes, cada uno ya ordenado, se unen fácilmente: miras la carta de arriba de cada uno y tomas la menor.

**MergeSort** divide hasta tener montones de uno y luego los va uniendo.

### 2. El fundamento

Usa **divide y vencerás**:

1. **Dividir** la lista en dos mitades.
2. **Ordenar** cada mitad de forma recursiva.
3. **Mezclar** las dos mitades ordenadas.

Caso base: una lista de 0 o 1 elementos ya está ordenada.

Mezclar dos listas de tamaño total `n` cuesta `O(n)`: cada paso coloca un elemento.

El costo total cumple:

```text
 T(n) = 2 * T(n/2) + O(n)
```

Hay unos `log n` niveles de división y en cada nivel las mezclas suman `O(n)`. El total es `O(n log n)` en el mejor, promedio y peor caso.

Esta versión usa `O(n)` de memoria auxiliar.

Es **estable** si, ante un empate, toma primero el elemento de la izquierda.

Es una buena opción para listas enlazadas y para datos que no caben en memoria, porque recorre en secuencia.

### 3. Esquema visual

División:

```text
          [38 27 43 3 9 82 10]
             /             \
     [38 27 43]         [3 9 82 10]
      /      \            /      \
   [38]   [27 43]      [3 9]   [82 10]
           /   \       /   \    /    \
        [27]  [43]   [3]   [9] [82]  [10]
```

Mezcla:

```text
        [27 43]      [3 9]      [10 82]
           \           \          /
  [38] + [27 43]       [3 9] + [10 82]
       |                      |
   [27 38 43]            [3 9 10 82]
              \          /
          [3 9 10 27 38 43 82]
```

### 4. Pseudocódigo paso a paso

`Trozo(t, a, b)` devuelve una lista nueva con las posiciones desde `a` hasta `b - 1`.

```pseudo
FUNCION Mezclar(a, b)          // ordenadas
  r <- []                      // resultado
  i <- 0                       // en a
  j <- 0                       // en b
  // compara los frentes
  MIENTRAS i < LONGITUD(a) AND
    j < LONGITUD(b) HACER
    SI a[i] <= b[j] ENTONCES   // empate: a
      AGREGAR(r, a[i])         // toma a
      i <- i + 1               // avanza
    SINO                       // b menor
      AGREGAR(r, b[j])         // toma b
      j <- j + 1               // avanza
    FIN SI                     // cierra
  FIN MIENTRAS                 // repite
  MIENTRAS i < LONGITUD(a) HACER // resto a
    AGREGAR(r, a[i])           // copia
    i <- i + 1                 // avanza
  FIN MIENTRAS                 // listo a
  MIENTRAS j < LONGITUD(b) HACER // resto b
    AGREGAR(r, b[j])           // copia
    j <- j + 1                 // avanza
  FIN MIENTRAS                 // listo b
  DEVOLVER r                   // mezclada
FIN FUNCION                    // cierra
// el 1er MIENTRAS compara los frentes
// su condicion ocupa dos lineas

FUNCION MergeSort(t)           // ordena
  n <- LONGITUD(t)             // tamano
  SI n <= 1 ENTONCES           // caso base
    DEVOLVER t                 // ordenada
  FIN SI                       // fin base
  m <- n DIV 2                 // mitad
  a <- MergeSort(Trozo(t, 0, m)) // izq
  b <- MergeSort(Trozo(t, m, n)) // der
  DEVOLVER Mezclar(a, b)       // une
FIN FUNCION                    // cierra
```

### 5. Traza de ejecución

La mezcla final: `a = [27,38,43]` y `b = [3,9,10,82]`.

```text
 a[i]  b[j]  toma  r
 ----  ----  ----  ---------------------
  27     3     3   [3]
  27     9     9   [3,9]
  27    10    10   [3,9,10]
  27    82    27   [3,9,10,27]
  38    82    38   [3,9,10,27,38]
  43    82    43   [3,9,10,27,38,43]
   -    82    82   [3,9,10,27,38,43,82]
```

El 82 se copia en el bucle del resto, sin compararse con nadie, porque `a` ya se terminó.

Orden en que terminan las mezclas:

```text
 1) [27]+[43]          = [27,43]
 2) [38]+[27,43]       = [27,38,43]
 3) [3]+[9]            = [3,9]
 4) [82]+[10]          = [10,82]
 5) [3,9]+[10,82]      = [3,9,10,82]
 6) la mezcla final
```

### 6. Reto práctico

Ordena `[5, 1, 4, 2]` con MergeSort y cuenta las comparaciones **entre elementos**.

#### Solución

```text
 division:  [5,1]          [4,2]
            [5] [1]        [4] [2]

 mezcla 1:  [5]+[1] -> [1,5]       1 comp.
 mezcla 2:  [4]+[2] -> [2,4]       1 comp.
 mezcla 3:  [1,5]+[2,4]
            1 vs 2 -> 1
            5 vs 2 -> 2
            5 vs 4 -> 4
            resto  -> 5            3 comp.
```

Resultado `[1,2,4,5]` con **5 comparaciones**. Ordenar por inserción esa misma lista necesita también unas pocas; la ventaja de MergeSort aparece cuando `n` es grande.

## 4.20 QuickSort trazado

### 1. Concepto intuitivo

Para ordenar personas por estatura, eliges una de referencia. Las más bajas o iguales van a un lado y las más altas al otro. La referencia ya está en su lugar. Luego repites en cada grupo.

### 2. El fundamento

**QuickSort** también usa divide y vencerás:

1. Elegir un **pivote**.
2. **Particionar:** menores o iguales antes, mayores después.
3. Ordenar de forma recursiva cada lado, **sin incluir el pivote**.

Usaremos la **partición de Lomuto**, con el último elemento como pivote.

Invariante durante el recorrido:

- Desde `lo` hasta `i - 1`: valores menores o iguales que el pivote.
- Desde `i` hasta `j - 1`: valores mayores.

Costos de tiempo:

- Particiones equilibradas y promedio con pivotes al azar sobre claves distintas: `O(n log n)`.
- Peor caso: `O(n^2)`. Con esta versión sucede, por ejemplo, si la lista ya está ordenada.

Elegir el pivote al azar hace muy improbable el peor caso con claves distintas. Con muchas claves iguales, Lomuto sigue siendo lento: conviene una **partición en tres** (menores, iguales y mayores).

Ordena en sitio, pero usa pila: `O(log n)` en el caso equilibrado y `O(n)` en el peor de esta versión. No es estable.

### 3. Esquema visual

```text
 antes:    [7  2  9  4  3  8 | 5]  pivote 5

 despues:  [2  4  3] [5] [9  8  7]
            <= 5      ^     > 5
                      |
                posicion final
```

Zonas durante la partición:

```text
 lo           i            j         hi
  |  <= p     |    > p     | sin ver | p |
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Cambiar(t, a, b)       // swap
  aux <- t[a]                  // salva
  t[a] <- t[b]                 // mueve
  t[b] <- aux                  // repone
FIN FUNCION                    // cierra

FUNCION Particion(t, lo, hi)   // Lomuto
  p <- t[hi]                   // pivote
  i <- lo                      // limite
  PARA j <- lo HASTA hi - 1 HACER // ver
    SI t[j] <= p ENTONCES      // va antes
      Cambiar(t, i, j)         // a su zona
      i <- i + 1               // crece
    FIN SI                     // fin prueba
  FIN PARA                     // otro
  Cambiar(t, i, hi)            // el pivote
  DEVOLVER i                   // su lugar
FIN FUNCION                    // cierra

FUNCION QuickSort(t, lo, hi)   // ordena
  SI lo < hi ENTONCES          // 2 o mas
    q <- Particion(t, lo, hi)  // divide
    QuickSort(t, lo, q - 1)    // menores
    QuickSort(t, q + 1, hi)    // mayores
  FIN SI                       // base
FIN FUNCION                    // cierra
```

Llamada inicial: `QuickSort(t, 0, LONGITUD(t) - 1)`.

### 5. Traza de ejecución

Primera partición de `[7,2,9,4,3,8,5]`, pivote 5.

```text
  j  t[j]  <= 5?  i nuevo  t
 --- ----  -----  -------  ---------------
  0    7     F       0     [7,2,9,4,3,8,5]
  1    2     V       1     [2,7,9,4,3,8,5]
  2    9     F       1     [2,7,9,4,3,8,5]
  3    4     V       2     [2,4,9,7,3,8,5]
  4    3     V       3     [2,4,3,7,9,8,5]
  5    8     F       3     [2,4,3,7,9,8,5]
 fin: cambia 3 y 6         [2,4,3,5,9,8,7]
```

El 5 queda en el índice 3. Llamadas siguientes:

```text
 rango    pivote  resultado del rango
 ------   ------  -------------------
 0..2       3     [2,3,4]
 4..6       7     [7,8,9]
 final: [2,3,4,5,7,8,9]
```

Los rangos de un solo elemento son casos base.

### 6. Reto práctico

(a) Particiona `[4,1,3,2]`. (b) ¿Cuántas comparaciones con el pivote hace esta versión sobre `[1,2,3,4,5]`?

#### Solución

(a) Pivote 2:

```text
  j  t[j]  <= 2?  i   t
 --- ----  -----  --  ---------
  0    4     F     0  [4,1,3,2]
  1    1     V     1  [1,4,3,2]
  2    3     F     1  [1,4,3,2]
 fin: cambia 1 y 3    [1,2,3,4]
```

El pivote queda en el índice 1.

(b) El pivote siempre es el máximo, así que solo se reduce en 1 cada vez:

```text
 tamano:       5   4   3   2
 comparaciones 4 + 3 + 2 + 1 = 10
```

En general son `n(n-1)/2`: el peor caso `O(n^2)`.

## 4.21 Proyecto: agenda indexada

### 1. Concepto intuitivo

Una agenda necesita dos cosas: encontrar rápido a alguien por su nombre y mostrar la lista en orden alfabético. Una sola estructura no es ideal para ambas, así que combinaremos dos.

### 2. El fundamento

Nuestro diseño:

- Una **tabla hash con encadenamiento** (4.10) asocia cada nombre con su extensión.
- Una **lista ordenada** de nombres sirve para mostrarlos en orden.

Costos esperados, considerando acotada la longitud de los nombres:

- Buscar o actualizar: `O(1)` promedio.
- Insertar un nombre nuevo: buscar su posición con búsqueda binaria es `O(log n)`, pero desplazar en el array es `O(n)`.
- Listar en orden: `O(n)`.

**Invariante del diseño:** un nombre está en la tabla si y solo si está una vez en la lista ordenada. Toda operación debe conservarlo.

Mantener datos duplicados acelera consultas, a cambio de memoria y de la obligación de actualizar ambos.

Si hubiera muchísimas altas, un árbol balanceado sería mejor para la parte ordenada.

Los datos del ejemplo son ficticios. Comparamos textos sin tildes y con la misma forma de mayúsculas; el orden alfabético real tiene más reglas.

### 3. Esquema visual

Con `Hash(nombre, 7)` de 4.9:

```text
 tabla hash                  lista ordenada

 0: -                        0  Ana
 1: -                        1  Leo
 2: -                        2  Max
 3: -                        3  Sol
 4: [Ana, 101]
 5: [Sol, 103] -> [Max, 104]
 6: [Leo, 102]
```

### 4. Pseudocódigo paso a paso

`ag.tabla` es una lista de 7 listas de pares `[nombre, ext]`. `InsertarEn(lista, p, x)` desplaza e inserta en la posición `p`.

```pseudo
// posicion donde va x en orden
FUNCION PosicionDe(lista, x)    // binaria
  bajo <- 0                     // limite
  alto <- LONGITUD(lista)       // abierto
  MIENTRAS bajo < alto HACER    // quedan
    // centro del rango
    m <- bajo + (alto - bajo) DIV 2
    SI lista[m] < x ENTONCES    // va antes
      bajo <- m + 1             // derecha
    SINO                        // va aqui
      alto <- m                 // o antes
    FIN SI                      // cierra
  FIN MIENTRAS                  // repite
  DEVOLVER bajo                 // posicion
FIN FUNCION                     // cierra
// m es el centro del rango

FUNCION Guardar(ag, nombre, ext) // alta
  h <- Hash(nombre, 7)          // casilla
  cadena <- ag.tabla[h]         // su lista
  // recorre la cadena
  PARA i <- 0 HASTA LONGITUD(cadena) - 1
  HACER                         // revisa
    // es ese nombre?
    SI cadena[i][0] = nombre ENTONCES
      cadena[i][1] <- ext       // actualiza
      DEVOLVER                  // listo
    FIN SI                      // fin igual
  FIN PARA                      // otro
  AGREGAR(cadena, [nombre, ext]) // nuevo
  // halla su lugar
  p <- PosicionDe(ag.orden, nombre)
  // lo inserta en orden
  InsertarEn(ag.orden, p, nombre)
FIN FUNCION                     // cierra
// el PARA recorre la cadena
// el SI compara el nombre guardado
// p es su lugar; luego se inserta

FUNCION Consultar(ag, nombre)   // busca
  // ubica la cadena
  cadena <- ag.tabla[Hash(nombre, 7)]
  // recorre la cadena
  PARA i <- 0 HASTA LONGITUD(cadena) - 1
  HACER                         // revisa
    // es ese nombre?
    SI cadena[i][0] = nombre ENTONCES
      // entrega la extension
      DEVOLVER VERDADERO, cadena[i][1]
    FIN SI                      // fin igual
  FIN PARA                      // otro
  DEVOLVER FALSO, 0             // no esta
FIN FUNCION                     // cierra
// primero ubica la cadena
// el SI compara y entrega la extension
```

`cadena` es una referencia (3.8): al modificarla, cambia la tabla.

### 5. Traza de ejecución

Cálculo de los hash:

```text
 nombre  tras cada letra   casilla
 ------  ---------------   -------
 Sol         6, 3, 5          5
 Ana         2, 4, 4          4
 Leo         6, 0, 6          6
 Max         0, 6, 5          5
```

Altas en este orden:

```text
 alta        casilla  p   orden
 ----------  -------  --  ----------------
 Sol, 103       5      0  Sol
 Ana, 101       4      0  Ana Sol
 Leo, 102       6      1  Ana Leo Sol
 Max, 104       5      2  Ana Leo Max Sol
```

`Max` colisiona con `Sol`. `Consultar(ag, "Max")` revisa `Sol`, luego `Max`, y devuelve V y 104.

`Guardar(ag, "Leo", 110)` actualiza la extensión sin duplicar el nombre.

### 6. Reto práctico

Escribe `Borrar(ag, nombre)` conservando el invariante. `QuitarEn(lista, i)` elimina la posición `i`.

#### Solución

Hay que borrar en **las dos** estructuras, y solo si el nombre existe.

```pseudo
FUNCION Borrar(ag, nombre)       // baja
  // ubica la cadena
  cadena <- ag.tabla[Hash(nombre, 7)]
  // recorre la cadena
  PARA i <- 0 HASTA LONGITUD(cadena) - 1
  HACER                          // revisa
    // es ese nombre?
    SI cadena[i][0] = nombre ENTONCES
      QuitarEn(cadena, i)        // de hash
      // halla su lugar
      p <- PosicionDe(ag.orden, nombre)
      QuitarEn(ag.orden, p)      // de orden
      DEVOLVER VERDADERO         // borrado
    FIN SI                       // fin igual
  FIN PARA                       // otro
  DEVOLVER FALSO                 // no estaba
FIN FUNCION                      // cierra
// ubica la cadena del nombre
// el SI halla el par; p da su lugar
```

Como el nombre existe en `orden` (invariante), `PosicionDe` devuelve exactamente su índice.

```text
 Borrar(ag, "Sol")
 casilla 5:  [Sol][Max]  ->  [Max]
 orden:      Ana Leo Max Sol
             -> Ana Leo Max
```

Devuelve V. Repetir la llamada devuelve F y no cambia nada.

## Cierre del Módulo 4

Comprueba que puedes explicar:

- [ ] Qué mide Big O y qué ignora.
- [ ] La definición con `c` y `n0`.
- [ ] La diferencia entre amortizado y promedio.
- [ ] Cuándo usar array o lista enlazada.
- [ ] LIFO y FIFO.
- [ ] Cómo se resuelven las colisiones.
- [ ] La regla de un BST y su peor caso.
- [ ] Cómo se guarda un montículo en un array.
- [ ] Cuándo usar BFS, DFS o Dijkstra.
- [ ] Qué exige la búsqueda binaria.
- [ ] Cómo funcionan MergeSort y QuickSort.

Resumen de costos habituales:

- **Array:** índice `O(1)`; insertar en medio `O(n)`.
- **Lista enlazada:** inicio `O(1)`; buscar `O(n)`.
- **Tabla hash:** `O(1)` promedio; `O(n)` peor.
- **BST balanceado:** `O(log n)`.
- **Montículo:** mínimo `O(1)`; extraer `O(log n)`.

La idea que une el módulo: elegir bien cómo organizar los datos suele importar más que escribir el código con astucia.

---

---

[← Anterior](03-modulo-3-algoritmia-fundamental-y-control-de-flujo.md) · [Índice](README.md) · [Siguiente →](05-modulo-5-paradigmas-y-modelos-de-programacion.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
