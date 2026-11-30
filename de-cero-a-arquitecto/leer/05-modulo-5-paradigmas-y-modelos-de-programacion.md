[← Anterior](04-modulo-4-estructuras-de-datos-y-complejidad-big-o.md) · [Índice](README.md) · [Siguiente →](06-modulo-6-arquitectura-y-nivel-avanzado.md)

# Módulo 5: Paradigmas y Modelos de Programación

Ya sabes construir algoritmos y organizar datos. Ahora verás distintas **maneras de pensar un programa completo**. Ninguna es la mejor para todo: cada una ilumina un aspecto.

La ruta de este módulo:

```text
 +---------------------------+
 | Imperativa y estructurada | 5.1 - 5.3
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Objetos y SOLID           | 5.4 - 5.12
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Programacion funcional    | 5.13 - 5.16
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Concurrencia y asincronia | 5.17 - 5.22
 +---------------------------+
```

## 5.1 ¿Qué es un paradigma?

### 1. Concepto intuitivo

Para explicar cómo llegar a un lugar puedes dar indicaciones ("gira, avanza, gira") o dar la dirección y dejar que otro decida la ruta. Son dos estilos para el mismo fin.

Un **paradigma** es un estilo de organizar y pensar programas.

### 2. El fundamento

Dos grandes familias:

- **Imperativa:** describes **cómo** hacerlo, con órdenes que cambian el estado.
- **Declarativa:** describes **qué** quieres, y otra capa decide cómo. SQL, el lenguaje de consultas de bases de datos, es un ejemplo conocido.

Dentro de ellas:

- **Estructurada:** imperativa con control ordenado.
- **Orientada a objetos:** el programa son objetos que colaboran.
- **Funcional:** el programa son funciones que transforman valores.
- **Lógica:** se declaran hechos y reglas, y el sistema busca respuestas.

La mayoría de lenguajes actuales son **multiparadigma**: permiten mezclar estilos.

Un paradigma no cambia **qué** problemas se pueden resolver con un lenguaje de propósito general. Cambia qué tan claro, seguro y fácil de modificar queda el código.

La pregunta útil no es "¿cuál es mejor?", sino "¿qué dificultad quiero controlar?".

### 3. Esquema visual

```text
                  Paradigmas
                 /          \
         Imperativo        Declarativo
          /     \            /      \
   Estructur.  Objetos  Funcional  Logico

 Los objetos tambien pueden usarse en estilo
 mas declarativo: son enfoques que se mezclan.
```

### 4. Pseudocódigo paso a paso

El mismo problema, sumar los cuadrados de los números pares, en dos estilos.

```pseudo
// estilo imperativo: como hacerlo
total <- 0                     // acumulador
// recorre la lista
PARA i <- 0 HASTA LONGITUD(t) - 1 HACER
  SI t[i] MOD 2 = 0 ENTONCES   // es par?
    total <- total + t[i]*t[i] // suma
  FIN SI                       // fin prueba
FIN PARA                       // siguiente

// estilo funcional: que quiero
pares <- Filtrar(t, x => x MOD 2 = 0)
// eleva al cuadrado
cuad <- Mapear(pares, x => x * x)
// suma todo
total <- Reducir(cuad, (a, b) => a + b, 0)
```

La notación `x => x * x` es una función sin nombre: recibe `x` y devuelve `x * x`. En 5.15 construirás `Filtrar`, `Mapear` y `Reducir`.

### 5. Traza de ejecución

Con `t = [1, 2, 3, 4]`. Estilo imperativo:

```text
  i  t[i]  par?  total
 --- ----  ----  -----
  -    -     -      0
  0    1    no      0
  1    2    si      4
  2    3    no      4
  3    4    si     20
```

Estilo funcional:

```text
 paso      resultado
 -------   ---------
 Filtrar   [2, 4]
 Mapear    [4, 16]
 Reducir   20
```

Ambos dan 20. El primero muestra los cambios paso a paso; el segundo, la cadena de transformaciones.

### 6. Reto práctico

Clasifica como más imperativo o declarativo: (a) una receta con pasos; (b) "dame los alumnos mayores de 18, ordenados por nombre"; (c) un bucle que cambia un contador.

#### Solución

- (a) **Imperativo:** indica el orden de las acciones.
- (b) **Declarativo:** describe el resultado sin decir cómo recorrer los datos ni cómo ordenarlos.
- (c) **Imperativo:** cambia estado en cada vuelta.

La frontera es relativa. "Ordena por nombre" es declarativo para quien lo pide, pero por debajo alguien ejecuta un algoritmo imperativo como los de 4.19 o 4.20.

## 5.2 Programación imperativa

### 1. Concepto intuitivo

Es el estilo más cercano a la máquina de 1.2: una lista de órdenes que van cambiando el contenido de la memoria.

### 2. El fundamento

Sus piezas son:

- **Estado:** los valores de las variables.
- **Asignación:** la operación que cambia el estado.
- **Secuencia:** el orden de las órdenes.
- **Control de flujo:** decidir y repetir.

El significado de un programa se puede describir como una cadena de estados:

```text
 estado0 -> estado1 -> estado2 -> ...
```

Ventajas: es directo, se parece a la ejecución real y permite controlar el uso de memoria.

Dificultad: cuanto más **estado compartido** haya, más difícil es saber quién lo cambió y cuándo. El resultado puede depender de la historia completa.

Consejos:

- Declara las variables cerca de donde se usan.
- Reduce su alcance al mínimo.
- Evita las variables globales modificables.
- Da a cada variable un único propósito.

Con procedimientos, el estilo se llama **procedural**.

### 3. Esquema visual

```text
 +-------------+    orden 1    +-------------+
 | s=0, i=1    |-------------->| s=1, i=1    |
 +-------------+               +------+------+
                                      | orden 2
                                      v
 +-------------+    orden 3    +------+------+
 | s=3, i=2    |<--------------| s=1, i=2    |
 +-------------+               +-------------+

 ordenes:  s <- s+i ; i <- i+1 ; s <- s+i
```

### 4. Pseudocódigo paso a paso

Un inventario que procesa movimientos: positivos son entradas y negativos, salidas.

```pseudo
ALGORITMO Inventario            // nombre
INICIO                          // empieza
  existencias <- 10             // estado
  rechazados <- 0               // estado
  mov <- [5, -12, -8, 4]        // datos
  PARA i <- 0 HASTA 3 HACER     // en orden
    nuevo <- existencias + mov[i] // prueba
    SI nuevo < 0 ENTONCES       // imposible
      // cuenta el rechazo
      rechazados <- rechazados + 1
    SINO                        // valido
      existencias <- nuevo      // actualiza
    FIN SI                      // cierra
  FIN PARA                      // otro
  // estado final
  ESCRIBIR existencias, rechazados
FIN                             // termina
// el contador sube al rechazar
// la ultima linea muestra el estado final
```

### 5. Traza de ejecución

```text
  i  mov  nuevo  accion    exist  rech
 --- ---  -----  --------  -----  ----
  -   -     -    inicio      10     0
  0    5    15   aplica      15     0
  1  -12     3   aplica       3     0
  2   -8    -5   rechaza      3     1
  3    4     7   aplica       7     1
 salida: 7, 1
```

El **orden** importa: la misma colección de movimientos, en otra secuencia, puede dar un estado distinto o rechazar cosas distintas. El reto lo muestra.

### 6. Reto práctico

Con las mismas reglas, 10 existencias iniciales y los movimientos `[-12, 5, -12]`, calcula el resultado. ¿Qué cambia si el orden es `[5, -12, -12]`?

#### Solución

```text
 orden A: [-12, 5, -12]

 mov    nuevo   accion    exist  rech
 ----   -----   -------   -----  ----
 -12     -2     rechaza     10     1
   5     15     aplica      15     1
 -12      3     aplica       3     1
```

```text
 orden B: [5, -12, -12]

 mov    nuevo   accion    exist  rech
 ----   -----   -------   -----  ----
   5     15     aplica      15     0
 -12      3     aplica       3     0
 -12     -9     rechaza      3     1
```

Aquí ambos terminan en 3 con un rechazo, pero **se rechazó un movimiento distinto**. El número final no cuenta toda la historia. Si importa qué se rechazó, hay que registrarlo.

## 5.3 Programación estructurada

### 1. Concepto intuitivo

Un libro con capítulos y párrafos se entiende mejor que uno con saltos del tipo "ahora ve a la página 80". La **programación estructurada** ordena el flujo en bloques con una entrada y una salida claras.

### 2. El fundamento

Usa tres estructuras de control:

1. **Secuencia.**
2. **Selección** (`SI`).
3. **Repetición** (`MIENTRAS`).

El **teorema del programa estructurado** (asociado a Böhm y Jacopini, 1966) dice que cualquier función computable que se pueda expresar con un diagrama de flujo se puede expresar combinando esas tres, usando variables auxiliares si hace falta.

Es decir: los saltos libres, el famoso `GOTO`, no son necesarios.

En 1968 Edsger Dijkstra publicó una influyente crítica al uso sin disciplina de `GOTO`. El problema es que cuesta saber cómo se llegó a una línea.

Cada bloque con **una entrada y una salida** se puede entender y probar por separado.

En la práctica, salir pronto de una función (como las guardas de 3.9) o de un bucle es habitual y puede mejorar la claridad. La meta es que el flujo se entienda, no cumplir una regla a ciegas.

### 3. Esquema visual

Flujo enredado contra estructurado:

```text
 Con saltos libres      Estructurado

 [A] ------+            [A]
  ^        v             |
  |       [C]            v
  |        |          +- B -----------+
 [B] <-----+          | si ...  sino  |
  |        ^          +---------------+
  +--> [D] +             |
                         v
                      [mientras ...]
```

Cada caja del lado derecho tiene una sola puerta de entrada y una de salida.

### 4. Pseudocódigo paso a paso

Un programa pensado con saltos, reescrito de forma estructurada. La versión con saltos sería:

```text
 1  n <- 0
 2  si i >= LONGITUD(t) ir a 6
 3  si t[i] >= 0 ir a 5
 4  n <- n + 1
 5  i <- i + 1; ir a 2
 6  escribir n
```

La versión estructurada:

```pseudo
n <- 0                       // negativos
i <- 0                       // indice
MIENTRAS i < LONGITUD(t) HACER // recorre
  SI t[i] < 0 ENTONCES       // negativo?
    n <- n + 1               // cuenta
  FIN SI                     // fin prueba
  i <- i + 1                 // avanza
FIN MIENTRAS                 // repite
ESCRIBIR n                   // resultado
```

### 5. Traza de ejecución

Con `t = [3, -1, -7, 2]`:

```text
  i  t[i]  t[i] < 0?  n
 --- ----  ---------  ---
  0    3       F       0
  1   -1       V       1
  2   -7       V       2
  3    2       F       2
 salida: 2
```

La condición del bucle se evalúa 5 veces: la última, con `i = 4`, es falsa.

### 6. Reto práctico

Reescribe de forma estructurada esta lógica: "Empieza con `x = 1`. Paso A: duplica `x`. Si `x < 100`, vuelve a A. Muestra `x`". Di cuántas duplicaciones ocurren.

#### Solución

La pregunta va **después** del trabajo, así que encaja `REPETIR`.

```pseudo
x <- 1              // inicio
REPETIR             // al menos una
  x <- x * 2        // duplica
HASTA x >= 100      // para al llegar
ESCRIBIR x          // resultado
```

La condición de parada es la **negación** de la de repetir (2.2): lo contrario de `x < 100` es `x >= 100`.

```text
 vuelta   1  2  3   4   5   6    7
 x        2  4  8  16  32  64  128
```

Son **7 duplicaciones** y se muestra 128.

## 5.4 Clases y objetos

### 1. Concepto intuitivo

Un plano describe cómo son las casas. Con él se construyen muchas casas, cada una con su color y sus ocupantes.

La **clase** es el plano; cada **objeto** es una casa construida.

### 2. El fundamento

Un **objeto** junta:

- **Estado:** sus atributos.
- **Comportamiento:** sus métodos.
- **Identidad:** es distinto de otro objeto aunque tengan el mismo estado.

Una **clase** define qué atributos y métodos tendrán sus objetos. Crear un objeto se llama **instanciar**.

Nuestra notación:

- `CLASE ... FIN CLASE` define el plano.
- `CONSTRUCTOR` prepara el objeto nuevo.
- `METODO` es una función del objeto.
- `ESTE` es el objeto sobre el que se llamó el método.
- `NUEVO Clase(...)` crea un objeto en el heap y devuelve una referencia.

Como las listas, los objetos se manejan por **referencia** (3.8): `b <- a` crea un alias.

No toda la programación orientada a objetos usa clases: hay lenguajes basados en **prototipos**.

La idea central es poner juntos los datos y las operaciones que los mantienen correctos.

### 3. Esquema visual

```text
              CLASE Contador
          +--------------------+
          | valor              |  atributos
          +--------------------+
          | Sumar()            |  metodos
          | Leer()             |
          +--------------------+
             /              \
     NUEVO  /                \ NUEVO
           v                  v
     +-----------+      +-----------+
     | valor: 2  |      | valor: 0  |
     +-----------+      +-----------+
          a                   b
```

### 4. Pseudocódigo paso a paso

```pseudo
CLASE Contador                // plano
  valor                       // atributo

  CONSTRUCTOR(inicial)        // al nacer
    ESTE.valor <- inicial     // guarda
  FIN CONSTRUCTOR             // listo

  METODO Sumar()              // accion
    ESTE.valor <- ESTE.valor + 1 // cambia
  FIN METODO                  // fin

  METODO Leer()               // consulta
    DEVOLVER ESTE.valor       // entrega
  FIN METODO                  // fin
FIN CLASE                     // cierra

a <- NUEVO Contador(0)        // objeto 1
b <- NUEVO Contador(0)        // objeto 2
c <- a                        // alias de a
a.Sumar()                     // cambia a
c.Sumar()                     // el mismo
ESCRIBIR a.Leer(), b.Leer()   // 2 y 0
```

### 5. Traza de ejecución

```text
 linea            a.valor  b.valor  c
 ---------------  -------  -------  ----
 a <- NUEVO(0)        0       -      -
 b <- NUEVO(0)        0       0      -
 c <- a               0       0     =a
 a.Sumar()            1       0     =a
 c.Sumar()            2       0     =a
 salida: 2, 0
```

Dentro de `c.Sumar()`, `ESTE` es el mismo objeto que `a`. `b` conserva su propio estado.

### 6. Reto práctico

Diseña la clase `Rectangulo` con ancho y alto, y métodos `Area()` y `EsCuadrado()`. Pruébala con (3, 4) y (5, 5).

#### Solución

```pseudo
CLASE Rectangulo             // plano
  ancho                      // atributo
  alto                       // atributo

  CONSTRUCTOR(an, al)        // nace
    ESTE.ancho <- an         // guarda
    ESTE.alto <- al          // guarda
  FIN CONSTRUCTOR            // listo

  METODO Area()              // calcula
    // multiplica lados
    DEVOLVER ESTE.ancho * ESTE.alto
  FIN METODO                 // fin
  // la linea del area multiplica lados

  METODO EsCuadrado()        // pregunta
    // compara lados
    DEVOLVER ESTE.ancho = ESTE.alto
  FIN METODO                 // fin
  // compara los dos lados
FIN CLASE                    // cierra
```

```text
 objeto   Area()   EsCuadrado()
 ------   ------   ------------
 (3,4)      12          F
 (5,5)      25          V
```

El área no se guarda como atributo: se calcula. Así no puede quedar desactualizada.

## 5.5 Encapsulamiento

### 1. Concepto intuitivo

Un cajero automático te deja retirar y consultar, pero no abrir la caja y mover billetes a mano. La interfaz protege lo de dentro.

### 2. El fundamento

**Encapsular** es agrupar datos y operaciones, y **controlar el acceso** al estado interno.

- `PRIVADO`: solo se usa dentro de la clase.
- `PUBLICO`: se puede usar desde fuera. En nuestro pseudocódigo, lo no marcado es público.

El objetivo principal es proteger un **invariante de clase**: una condición que todo objeto debe cumplir cada vez que se observa desde fuera. Por ejemplo: "el saldo nunca es negativo".

Cómo se garantiza:

1. El constructor crea el objeto en un estado válido.
2. Cada método público que parte de un estado válido lo deja válido.
3. Nadie de fuera puede modificar el estado directamente.

Es el invariante de 3.11 aplicado a un objeto.

Un segundo beneficio es **ocultar decisiones**: puedes cambiar cómo se guardan los datos sin romper a quien usa la clase.

Cuidado: si un método devuelve una referencia a una lista privada, quien la recibe puede modificarla. Devuelve una copia o una vista de solo lectura.

Poner un "obtener" y un "asignar" para cada atributo no protege nada.

### 3. Esquema visual

```text
                +--------------------+
 Depositar ---->|  PUBLICO           |
 Retirar  ----->|  valida y aplica   |
 Saldo    <-----|                    |
                |  +--------------+  |
   acceso  - X->|  | PRIVADO      |  |
   directo      |  | saldo        |  |
                |  +--------------+  |
                +--------------------+
```

### 4. Pseudocódigo paso a paso

Todos los montos están en centavos.

```pseudo
CLASE Cuenta                   // plano
  PRIVADO saldo                // oculto

  CONSTRUCTOR()                // nace
    ESTE.saldo <- 0            // valido
  FIN CONSTRUCTOR              // listo

  METODO Depositar(m)          // ingresar
    SI m <= 0 ENTONCES         // invalido
      DEVOLVER FALSO           // rechaza
    FIN SI                     // fin guarda
    ESTE.saldo <- ESTE.saldo + m // aplica
    DEVOLVER VERDADERO         // exito
  FIN METODO                   // fin

  METODO Retirar(m)            // sacar
    // protege el invariante
    SI m <= 0 OR m > ESTE.saldo ENTONCES
      DEVOLVER FALSO           // rechaza
    FIN SI                     // fin guarda
    ESTE.saldo <- ESTE.saldo - m // aplica
    DEVOLVER VERDADERO         // exito
  FIN METODO                   // fin
  // la guarda protege el invariante

  METODO Saldo()               // consulta
    DEVOLVER ESTE.saldo        // solo lee
  FIN METODO                   // fin
FIN CLASE                      // cierra
```

### 5. Traza de ejecución

```text
 llamada           resultado  saldo
 ----------------  ---------  -----
 NUEVO Cuenta()        -          0
 Depositar(500)        V        500
 Retirar(800)          F        500
 Depositar(-100)       F        500
 Retirar(500)          V          0
```

El invariante `saldo >= 0` se cumple en **todas** las filas. No hay ninguna forma pública de romperlo.

### 6. Reto práctico

Crea una clase `Termostato` cuya temperatura objetivo siempre esté entre 10 y 30. Los valores fuera de rango se rechazan.

#### Solución

```pseudo
CLASE Termostato              // plano
  PRIVADO objetivo            // oculto

  CONSTRUCTOR()               // nace
    ESTE.objetivo <- 20       // en rango
  FIN CONSTRUCTOR             // listo

  METODO Ajustar(t)           // cambiar
    SI t < 10 OR t > 30 ENTONCES // fuera
      DEVOLVER FALSO          // rechaza
    FIN SI                    // fin guarda
    ESTE.objetivo <- t        // aplica
    DEVOLVER VERDADERO        // exito
  FIN METODO                  // fin

  METODO Objetivo()           // consulta
    DEVOLVER ESTE.objetivo    // lee
  FIN METODO                  // fin
FIN CLASE                     // cierra
```

```text
 llamada       resultado  objetivo
 -----------   ---------  --------
 (nace)            -         20
 Ajustar(25)       V         25
 Ajustar(31)       F         25
 Ajustar(10)       V         10
 Ajustar(9)        F         10
```

Se probaron los límites exactos y sus vecinos.

## 5.6 Herencia y composición

### 1. Concepto intuitivo

Un "perro" **es un** animal. Un auto **tiene un** motor. Son relaciones distintas, y confundirlas causa problemas.

### 2. El fundamento

La **herencia** permite que una subclase tome atributos y métodos de una clase base, y añada o redefina comportamiento. Escribimos `CLASE B HEREDA A`.

`SUPER` llama a la versión de la clase base.

La herencia expresa **"es un"**, pero no basta con que la frase suene bien: la subclase debe poder usarse donde se espera la base sin romper nada (5.10).

La **composición** construye un objeto a partir de otros y les **delega** trabajo. Expresa **"tiene un"**.

Riesgos de la herencia:

- Acopla la subclase a detalles de la base.
- Un cambio en la base puede romper a las hijas.
- Las jerarquías profundas son difíciles de seguir.
- Combinar varias características puede multiplicar subclases.

Una recomendación común es **preferir composición** cuando solo quieres reutilizar código. La herencia es útil cuando existe una verdadera relación de sustitución.

Con composición las piezas se pueden cambiar, incluso durante la ejecución.

### 3. Esquema visual

```text
 Herencia ("es un")       Composicion ("tiene")

      +----------+         +----------+
      | Empleado |         |   Auto   |
      +----------+         +----+-----+
           ^                    | tiene
           |                    v
      +----------+         +----------+
      | Gerente  |         |  Motor   |
      +----------+         +----------+
```

Explosión de subclases:

```text
 Bici, BiciElectrica, BiciPlegable,
 BiciElectricaPlegable, ... y sigue

 Con composicion:  Bici tiene motor? plegado?
```

### 4. Pseudocódigo paso a paso

```pseudo
CLASE Empleado                  // base
  PRIVADO sueldo                // dato

  CONSTRUCTOR(s)                // nace
    ESTE.sueldo <- s            // guarda
  FIN CONSTRUCTOR               // listo

  METODO Pago()                 // base
    DEVOLVER ESTE.sueldo        // sueldo
  FIN METODO                    // fin
FIN CLASE                       // cierra

CLASE Gerente HEREDA Empleado   // hija
  PRIVADO bono                  // extra

  CONSTRUCTOR(s, b)             // nace
    SUPER.CONSTRUCTOR(s)        // base
    ESTE.bono <- b              // guarda
  FIN CONSTRUCTOR               // listo

  METODO Pago()                 // redefine
    // pago base mas bono
    DEVOLVER SUPER.Pago() + ESTE.bono
  FIN METODO                    // fin
  // reutiliza el pago de la base
FIN CLASE                       // cierra
```

`Gerente` no accede directamente a `sueldo`, que es privado: usa `SUPER.Pago()`.

### 5. Traza de ejecución

```text
 llamada               ejecuta         da
 --------------------  --------------  -----
 e = Empleado(1000)    constructor       -
 g = Gerente(1000,300) SUPER y bono      -
 e.Pago()              Empleado.Pago  1000
 g.Pago()              Gerente.Pago      ?
   SUPER.Pago()        Empleado.Pago  1000
   + bono              1000 + 300     1300
```

El mismo nombre `Pago` ejecuta código diferente según la clase del objeto.

### 6. Reto práctico

Modela con **composición** un `Auto` que tiene un `Motor`. El motor puede encenderse; el auto solo avanza si está encendido.

#### Solución

```pseudo
CLASE Motor                    // pieza
  PRIVADO encendido            // estado

  CONSTRUCTOR()                // nace
    ESTE.encendido <- FALSO    // apagado
  FIN CONSTRUCTOR              // listo

  METODO Encender()            // accion
    ESTE.encendido <- VERDADERO // activa
  FIN METODO                   // fin

  METODO Activo()              // consulta
    DEVOLVER ESTE.encendido    // estado
  FIN METODO                   // fin
FIN CLASE                      // cierra

CLASE Auto                     // todo
  PRIVADO motor                // tiene un

  CONSTRUCTOR(m)               // recibe
    ESTE.motor <- m            // lo guarda
  FIN CONSTRUCTOR              // listo

  METODO Avanzar()             // accion
    // delega la pregunta
    SI NOT ESTE.motor.Activo() ENTONCES
      DEVOLVER "apagado"       // no puede
    FIN SI                     // fin guarda
    DEVOLVER "avanza"          // puede
  FIN METODO                   // fin
  // el auto delega la pregunta
FIN CLASE                      // cierra
```

```text
 paso                  resultado
 --------------------  ---------
 a.Avanzar()           "apagado"
 m.Encender()          -
 a.Avanzar()           "avanza"
```

Se podría entregar al auto otro tipo de motor con los mismos métodos.

## 5.7 Polimorfismo e interfaces

### 1. Concepto intuitivo

El botón "reproducir" funciona con una canción o con un video. Tú pides lo mismo y cada cosa sabe cómo hacerlo.

### 2. El fundamento

**Polimorfismo** significa "muchas formas". El más usado en objetos es el de **subtipo**: una misma llamada ejecuta distinto código según el objeto real.

El **despacho dinámico** elige en tiempo de ejecución qué método correr.

Una **interfaz** es un contrato: dice **qué** métodos existen, sin decir cómo funcionan. Una clase que la `IMPLEMENTA` se compromete a cumplirlo.

El contrato no son solo los nombres. También incluye qué significan los resultados y qué promesas se hacen.

Hay otros polimorfismos:

- **Paramétrico** (genéricos): el mismo código sirve para muchos tipos, como una lista de cualquier cosa.
- **Ad hoc** (sobrecarga): varias versiones de una operación según los tipos.

La gran ventaja: puedes agregar un tipo nuevo **sin modificar** el código que usa la interfaz.

Si ves muchos `SI tipo = ...` repetidos por el programa, quizá convenga polimorfismo.

### 3. Esquema visual

```text
           INTERFAZ Figura
           +-------------+
           |   Area()    |
           +------+------+
                  ^
        +---------+----------+
        |                    |
  +-----------+        +-----------+
  | Cuadrado  |        | Triangulo |
  | lado*lado |        | b*h DIV 2 |
  +-----------+        +-----------+

 AreaTotal() solo conoce a Figura
```

### 4. Pseudocódigo paso a paso

Para evitar decimales, el triángulo del ejemplo usa base por altura par.

```pseudo
INTERFAZ Figura              // contrato
  METODO Area()              // >= 0
FIN INTERFAZ                 // cierra

CLASE Cuadrado IMPLEMENTA Figura // tipo 1
  lado                       // dato
  CONSTRUCTOR(l)             // nace
    ESTE.lado <- l           // guarda
  FIN CONSTRUCTOR            // listo
  METODO Area()              // su forma
    DEVOLVER ESTE.lado * ESTE.lado // l*l
  FIN METODO                 // fin
FIN CLASE                    // cierra

CLASE Triangulo IMPLEMENTA Figura // 2
  base                       // dato
  altura                     // dato
  CONSTRUCTOR(b, h)          // nace
    ESTE.base <- b           // guarda
    ESTE.altura <- h         // guarda
  FIN CONSTRUCTOR            // listo
  METODO Area()              // su forma
    // mitad de b por h
    DEVOLVER ESTE.base * ESTE.altura DIV 2
  FIN METODO                 // fin
  // mitad de base por altura
FIN CLASE                    // cierra

FUNCION AreaTotal(figuras)   // cualquiera
  s <- 0                     // acumulador
  // cada figura
  PARA i <- 0 HASTA LONGITUD(figuras) - 1
  HACER                      // cada una
    s <- s + figuras[i].Area() // despacho
  FIN PARA                   // siguiente
  DEVOLVER s                 // total
FIN FUNCION                  // cierra
// el PARA no pregunta el tipo
```

### 5. Traza de ejecución

`AreaTotal([Cuadrado(3), Triangulo(4,5), Cuadrado(2)])`:

```text
  i  objeto           metodo usado      s
 --- ---------------  ---------------  ---
  -  -                -                 0
  0  Cuadrado(3)      Cuadrado.Area     9
  1  Triangulo(4,5)   Triangulo.Area   19
  2  Cuadrado(2)      Cuadrado.Area    23
 devuelve: 23
```

La línea `figuras[i].Area()` es siempre la misma; el método ejecutado cambia.

### 6. Reto práctico

Añade la figura `Rectangulo`. ¿Qué líneas de `AreaTotal` debes cambiar? Calcula el total si agregas un rectángulo de 2 por 6.

#### Solución

```pseudo
CLASE Rectangulo IMPLEMENTA Figura // 3
  a                          // ancho
  b                          // alto
  CONSTRUCTOR(a, b)          // nace
    ESTE.a <- a              // guarda
    ESTE.b <- b              // guarda
  FIN CONSTRUCTOR            // listo
  METODO Area()              // su forma
    DEVOLVER ESTE.a * ESTE.b // producto
  FIN METODO                 // fin
FIN CLASE                    // cierra
```

**Ninguna** línea de `AreaTotal` cambia. El nuevo total es `23 + 12 = 35`.

Solo el lugar que **crea** las figuras necesita conocer la clase nueva. La Factory de 6.4 trata justamente ese lugar.

## 5.8 SOLID: responsabilidad única

### 1. Concepto intuitivo

Una navaja con veinte funciones es práctica de bolsillo, pero si se rompe una pieza se complica todo. En el código, mezclar tareas distintas hace que un cambio afecte a lo que no debía.

### 2. El fundamento

**SOLID** son cinco principios de diseño orientado a objetos, popularizados por Robert C. Martin:

- **S:** responsabilidad única.
- **O:** abierto/cerrado.
- **L:** sustitución de Liskov.
- **I:** segregación de interfaces.
- **D:** inversión de dependencias.

Son **guías**, no leyes. Aplicadas sin necesidad, añaden complejidad.

**Responsabilidad única** se formula así: un módulo debe tener **una sola razón para cambiar**, es decir, responder a un solo tipo de necesidad o grupo de interesados.

No significa "un solo método" ni clases diminutas. Significa que las cosas que cambian por motivos distintos estén separadas.

Señales de alerta:

- La descripción de la clase necesita muchas "y".
- Para probar un cálculo hace falta una pantalla o un archivo.
- Dos equipos modifican la misma clase por razones ajenas entre sí.

El concepto relacionado es la **cohesión**: qué tan relacionadas están las partes de un módulo (6.1).

### 3. Esquema visual

```text
 Antes: una clase, tres razones

 +----------------------------+
 | Factura                    |
 |  calcular total   (negocio)|
 |  formatear texto  (vista)  |
 |  guardar          (datos)  |
 +----------------------------+

 Despues:

 [Factura]   [FormatoFactura]   [Repositorio]
  calcula        presenta          guarda
```

### 4. Pseudocódigo paso a paso

`TEXTO(n)` convierte un número en texto.

```pseudo
CLASE Factura                   // negocio
  importes                      // centavos
  CONSTRUCTOR(lista)            // nace
    ESTE.importes <- lista      // guarda
  FIN CONSTRUCTOR               // listo
  METODO Total()                // calcula
    s <- 0                      // suma
    // recorre los importes
    PARA i <- 0 HASTA
      LONGITUD(ESTE.importes) - 1 HACER
      s <- s + ESTE.importes[i] // acumula
    FIN PARA                    // otro
    DEVOLVER s                  // total
  FIN METODO                    // fin
FIN CLASE                       // cierra

CLASE FormatoTexto              // vista
  METODO Mostrar(factura)       // presenta
    DEVOLVER UNIR("Total: ",    // etiqueta
      TEXTO(factura.Total()))   // y monto
  FIN METODO                    // fin
FIN CLASE                       // cierra

CLASE Repositorio               // datos
  PRIVADO guardadas             // almacen
  CONSTRUCTOR()                 // nace
    ESTE.guardadas <- []        // vacio
  FIN CONSTRUCTOR               // listo
  METODO Guardar(factura)       // persiste
    AGREGAR(ESTE.guardadas, factura) // add
  FIN METODO                    // fin
FIN CLASE                       // cierra
// el PARA de Total recorre importes
```

El repositorio del ejemplo guarda en memoria; uno real usaría una base de datos.

### 5. Traza de ejecución

```text
 llamada             hace          da
 ------------------  ------------  ------
 f = Factura([...])  guarda lista    -
 f.Total()           suma           750
 formato.Mostrar(f)  une el texto   (1)
 repo.Guardar(f)     agrega          -

 (1) "Total: 750"
```

Aquí `importes = [250, 500]`. Cada clase se puede probar sola: para comprobar el total no hace falta guardar ni mostrar nada.

### 6. Reto práctico

Una clase `Alumno` calcula el promedio, genera un boletín en texto y envía correos. Propón una separación y di qué cambio afectaría a cada parte.

#### Solución

```text
 clase              cambia cuando cambia...
 -----------------  -----------------------
 Calificaciones     la regla del promedio
 GeneradorBoletin   el formato del boletin
 EnviadorCorreo     el medio de envio
```

- `Calificaciones` guarda las notas y calcula.
- `GeneradorBoletin` recibe resultados y produce texto.
- `EnviadorCorreo` recibe destinatario y texto.

Otro código los coordina: calcula, genera y envía. Así, cambiar de correo a mensajes no toca el cálculo del promedio. Si el sistema fuera un pequeño ejercicio que nunca cambiará, una separación tan fina quizá no compense.

## 5.9 SOLID: abierto/cerrado

### 1. Concepto intuitivo

Un enchufe permite conectar aparatos nuevos sin abrir la pared. Un buen diseño permite **añadir** comportamiento sin reabrir el código que ya funciona.

### 2. El fundamento

El principio, formulado por Bertrand Meyer y reinterpretado después, dice: las entidades de software deben estar **abiertas a la extensión** y **cerradas a la modificación**.

La forma común de lograrlo es depender de una **interfaz** estable y añadir implementaciones nuevas.

El síntoma contrario es una cadena que crece con cada caso:

```pseudo
SI tipo = "fijo" ENTONCES         // caso 1
  d <- 500                        // regla 1
// caso 2
SINO SI tipo = "porciento" ENTONCES
  d <- total * 10 DIV 100         // regla 2
FIN SI                            // y crece
// cada tipo nuevo obliga a editar aqui
```

Matices importantes:

- No se puede estar cerrado ante **todo** cambio. Se eligen las variaciones probables.
- Corregir un error **sí** modifica código.
- Crear abstracciones antes de necesitarlas también cuesta.

Una regla práctica: cuando aparece la segunda o tercera variación del mismo tipo, considera extraer la interfaz.

### 3. Esquema visual

```text
 [ Caja ] ---> << Descuento >>
                  ^    ^    ^
                  |    |    |
              [Fijo] [Pct] [Nuevo]
                                ^
                     se agrega sin tocar
                     a la Caja
```

### 4. Pseudocódigo paso a paso

```pseudo
INTERFAZ Descuento             // contrato
  METODO Rebaja(total)         // 0..total
FIN INTERFAZ                   // cierra

CLASE Fijo IMPLEMENTA Descuento // regla 1
  METODO Rebaja(total)         // calcula
    SI total < 500 ENTONCES    // poco?
      DEVOLVER total           // no excede
    FIN SI                     // fin prueba
    DEVOLVER 500               // fija
  FIN METODO                   // fin
FIN CLASE                      // cierra

// regla 2
CLASE DiezPorCiento IMPLEMENTA Descuento
  METODO Rebaja(total)         // calcula
    DEVOLVER total * 10 DIV 100 // 10 %
  FIN METODO                   // fin
FIN CLASE                      // cierra
// la 2da clase usa la misma interfaz

CLASE Caja                     // estable
  METODO Cobrar(total, desc)   // recibe
    // resta la rebaja
    DEVOLVER total - desc.Rebaja(total)
  FIN METODO                   // fin
  // resta la rebaja que toque
FIN CLASE                      // cierra
```

### 5. Traza de ejecución

```text
 total   descuento        rebaja   cobra
 -----   ---------------  ------  ------
  2000   Fijo                500    1500
   300   Fijo                300       0
  2000   DiezPorCiento       200    1800
```

El caso de 300 muestra el contrato en acción: la rebaja nunca supera el total, así que el cobro nunca es negativo.

### 6. Reto práctico

Agrega un descuento "mitad si el total supera 10000; si no, nada". ¿Qué clases modificas? Prueba con 10000 y 10001.

#### Solución

```pseudo
// regla nueva
CLASE MitadGrande IMPLEMENTA Descuento
  METODO Rebaja(total)          // calcula
    SI total > 10000 ENTONCES   // supera?
      DEVOLVER total DIV 2      // mitad
    FIN SI                      // fin prueba
    DEVOLVER 0                  // nada
  FIN METODO                    // fin
FIN CLASE                       // cierra
// nueva clase; Caja no cambia
```

```text
 total   rebaja   cobra
 -----   ------   -----
 10000       0    10000
 10001    5000     5001
```

No se modifica ninguna clase existente. Estos dos casos prueban que "supera" significa `>` y no `>=`.

## 5.10 SOLID: sustitución de Liskov

### 1. Concepto intuitivo

Si pides un taxi y llega un vehículo que se llama taxi pero no puede llevar pasajeros, el nombre no sirve. Un subtipo debe **comportarse** como lo que promete ser.

### 2. El fundamento

El principio, asociado a Barbara Liskov (y precisado junto con Jeannette Wing), se puede resumir así: donde se espera un objeto del tipo base, un objeto del subtipo debe poder usarse **sin romper las propiedades** que el programa espera.

En términos de contratos (3.1), el subtipo:

- No puede **exigir más** (precondiciones más fuertes).
- No puede **prometer menos** (postcondiciones más débiles).
- Debe **conservar los invariantes** de la base.
- No debe permitir cambios de estado que el contrato base prohíbe.

Ejemplo famoso: un `Cuadrado` que hereda de un `Rectangulo` **modificable**. Quien usa un rectángulo espera que cambiar el ancho no altere el alto. El cuadrado no puede cumplirlo.

En geometría un cuadrado es un rectángulo. Pero en el programa lo que importa es el **comportamiento** prometido.

Soluciones: hacer las figuras inmutables o no relacionarlas por herencia y usar una interfaz común como `Figura`.

### 3. Esquema visual

```text
 contrato del Rectangulo modificable:
 "FijarAncho no cambia el alto"

 r.FijarAncho(5)
 r.FijarAlto(4)
 area esperada: 20

 Rectangulo:  ancho=5  alto=4  area=20  bien
 Cuadrado:    ancho=4  alto=4  area=16  rompe
```

### 4. Pseudocódigo paso a paso

```pseudo
CLASE Rectangulo               // base
  PRIVADO ancho                // dato
  PRIVADO alto                 // dato
  METODO FijarAncho(v)         // solo ancho
    ESTE.ancho <- v            // cambia
  FIN METODO                   // fin
  METODO FijarAlto(v)          // solo alto
    ESTE.alto <- v             // cambia
  FIN METODO                   // fin
  METODO Area()                // calcula
    DEVOLVER ESTE.ancho * ESTE.alto // a*h
  FIN METODO                   // fin
FIN CLASE                      // cierra

CLASE Cuadrado HEREDA Rectangulo // mal
  METODO FijarAncho(v)         // redefine
    SUPER.FijarAncho(v)        // ancho
    SUPER.FijarAlto(v)         // y alto
  FIN METODO                   // fin
  METODO FijarAlto(v)          // redefine
    SUPER.FijarAncho(v)        // ancho
    SUPER.FijarAlto(v)         // y alto
  FIN METODO                   // fin
FIN CLASE                      // cierra

FUNCION Probar(r)              // cliente
  r.FijarAncho(5)              // paso 1
  r.FijarAlto(4)               // paso 2
  DEVOLVER r.Area()            // espera 20
FIN FUNCION                    // cierra
```

### 5. Traza de ejecución

Por brevedad se omiten los constructores; ambos empiezan en 1 por 1.

```text
 paso            Rectangulo    Cuadrado
 --------------  ------------  ------------
 (inicio)        1 x 1         1 x 1
 FijarAncho(5)   5 x 1         5 x 5
 FijarAlto(4)    5 x 4         4 x 4
 Area()          20            16
```

`Probar` funciona con la base y falla con el subtipo. La sustitución no es segura.

### 6. Reto práctico

La interfaz `Ave` tiene el método `Volar()`. `Pinguino` la implementa lanzando un error. ¿Qué principio se rompe? Rediseña.

#### Solución

Se rompe **Liskov**: el contrato de `Ave` promete que se puede volar, y quien recibe un `Ave` lo da por hecho.

```text
 Antes:                Despues:

 <<Ave: Volar>>        <<Ave: Comer>>
    ^      ^              ^        ^
    |      |              |        |
 Aguila Pinguino       Aguila   Pinguino
         (falla)          |
                    tambien implementa
                    <<Volador: Volar>>
```

`Ave` conserva solo lo que **todas** pueden hacer. Quien necesita volar pide un `Volador`, y un pingüino nunca llega allí. Esto enlaza con el siguiente principio.

## 5.11 SOLID: segregación de interfaces

### 1. Concepto intuitivo

Un control remoto con cien botones cuando solo quieres subir el volumen es confuso. Es mejor ofrecer a cada quien solo lo que necesita.

### 2. El fundamento

El principio dice: **ningún cliente debe verse obligado a depender de métodos que no usa**.

Una interfaz demasiado grande ("gorda") provoca:

- Clases que implementan métodos vacíos o que fallan.
- Cambios en un método que afectan a quien no lo usa.
- Pruebas que necesitan simular operaciones irrelevantes.

La solución es dividirla en interfaces **pequeñas por rol**. Una clase puede implementar varias.

El criterio para dividir son las necesidades de **quienes usan** la interfaz, no simplemente poner un método en cada una.

Ejemplo: un aparato multifunción puede imprimir y escanear; una impresora simple solo imprime. La función que imprime un informe debería pedir un `Impresor`, nada más.

Esto reduce el **acoplamiento** y hace más claro lo que una función necesita de verdad.

### 3. Esquema visual

```text
 Interfaz gorda          Interfaces por rol

 <<Multifuncion>>        <<Impresor>>
   Imprimir()              Imprimir()
   Escanear()            <<Escaner>>
   EnviarFax()             Escanear()

 ImpresoraSimple         ImpresoraSimple
  obligada a los 3         -> Impresor
                         Multifuncional
                           -> Impresor
                           -> Escaner
```

### 4. Pseudocódigo paso a paso

```pseudo
INTERFAZ Impresor              // rol 1
  METODO Imprimir(doc)         // promete
FIN INTERFAZ                   // cierra

INTERFAZ Escaner               // rol 2
  METODO Escanear()            // promete
FIN INTERFAZ                   // cierra

CLASE Simple IMPLEMENTA Impresor // basica
  METODO Imprimir(doc)         // cumple
    DEVOLVER UNIR("papel: ", doc) // salida
  FIN METODO                   // fin
FIN CLASE                      // cierra

// cumple dos roles
CLASE Combo IMPLEMENTA Impresor, Escaner
  METODO Imprimir(doc)         // cumple
    DEVOLVER UNIR("papel: ", doc) // salida
  FIN METODO                   // fin
  METODO Escanear()            // cumple
    DEVOLVER "imagen"          // salida
  FIN METODO                   // fin
FIN CLASE                      // cierra
// Combo cumple los dos contratos

FUNCION Informe(equipo)        // pide poco
  // equipo es cualquier Impresor
  DEVOLVER equipo.Imprimir("informe")
FIN FUNCION                    // cierra
```

### 5. Traza de ejecución

```text
 llamada            objeto  resultado
 -----------------  ------  ----------------
 Informe(Simple)    Simple  "papel: informe"
 Informe(Combo)     Combo   "papel: informe"
 Combo.Escanear()   Combo   "imagen"
 Simple.Escanear()  -       no existe
```

La última fila es una ventaja: el error se ve en el diseño, y en lenguajes con tipado estático se detecta antes de ejecutar.

### 6. Reto práctico

Una interfaz `Trabajador` tiene `Trabajar()`, `Comer()` y `Dormir()`. Un robot debe implementarla. Sepárala.

#### Solución

```text
 interfaz       metodo      la implementan
 -------------  ----------  --------------
 Trabajador     Trabajar()  Persona, Robot
 SeAlimenta     Comer()     Persona
 Descansa       Dormir()    Persona
```

- El planificador de tareas pide `Trabajador`.
- El comedor pide `SeAlimenta`.
- El robot ya no necesita un `Comer()` vacío.

Si `Comer` y `Dormir` siempre se usaran juntos, podrían compartir una sola interfaz. La división la marcan los clientes.

## 5.12 SOLID: inversión de dependencias

### 1. Concepto intuitivo

Una lámpara no está soldada a la central eléctrica: se conecta a un enchufe estándar. Tanto la lámpara como la red dependen de ese **estándar**.

### 2. El fundamento

El principio tiene dos partes:

1. Los módulos de **alto nivel** (las reglas importantes) no deben depender de los de **bajo nivel** (detalles técnicos). Ambos deben depender de **abstracciones**.
2. Las abstracciones no deben depender de los detalles; los detalles dependen de ellas.

La abstracción debe expresar lo que necesita la regla de negocio, con su vocabulario.

La técnica habitual para conectar las piezas es la **inyección de dependencias**: el objeto **recibe** sus colaboradores (por el constructor, por ejemplo) en lugar de crearlos él mismo.

No son lo mismo: **inversión** es el principio sobre la dirección de las dependencias; **inyección** es una forma de entregar objetos. Tampoco exige un framework.

Beneficios:

- Cambiar de detalle (otro tipo de almacenamiento, otro envío) sin tocar las reglas.
- Probar las reglas con **dobles**, versiones falsas y controladas (6.8).

El lugar donde se crean y conectan las piezas suele estar al arrancar el programa.

### 3. Esquema visual

```text
 Antes:
 [ Alertas ] -------> [ CorreoSMTP ]
   regla                 detalle

 Despues:
 [ Alertas ] ----> << Notificador >>
                          ^       ^
                          |       |
                    [ Correo ] [ Memoria ]
                      real        de prueba

 La flecha del detalle apunta
 hacia la abstraccion.
```

### 4. Pseudocódigo paso a paso

```pseudo
INTERFAZ Notificador            // abstracto
  METODO Enviar(mensaje)        // promete
FIN INTERFAZ                    // cierra

CLASE Alertas                   // regla
  PRIVADO canal                 // un Notif.
  CONSTRUCTOR(n)                // inyeccion
    ESTE.canal <- n             // recibe
  FIN CONSTRUCTOR               // listo

  METODO Revisar(temp)          // regla
    SI temp > 40 ENTONCES       // alta?
      ESTE.canal.Enviar("calor") // avisa
    FIN SI                      // fin prueba
  FIN METODO                    // fin
FIN CLASE                       // cierra

// doble de prueba
CLASE EnMemoria IMPLEMENTA Notificador
  enviados                      // registro
  CONSTRUCTOR()                 // nace
    ESTE.enviados <- []         // vacio
  FIN CONSTRUCTOR               // listo
  METODO Enviar(mensaje)        // cumple
    AGREGAR(ESTE.enviados, mensaje) // anota
  FIN METODO                    // fin
FIN CLASE                       // cierra
// EnMemoria sirve para probar

doble <- NUEVO EnMemoria()      // falso
a <- NUEVO Alertas(doble)       // conecta
a.Revisar(35)                   // normal
a.Revisar(40)                   // limite
a.Revisar(41)                   // alta
```

### 5. Traza de ejecución

```text
 llamada       temp > 40?   doble.enviados
 ------------  ----------   --------------
 Revisar(35)       F        []
 Revisar(40)       F        []
 Revisar(41)       V        ["calor"]
```

Se probó la regla completa, incluido el límite, sin enviar ningún correo real.

### 6. Reto práctico

Una clase `Reporte` crea por dentro un `RelojDelSistema` para poner la fecha. Eso impide probarla. Aplica el principio.

#### Solución

Define lo que el reporte necesita: saber la fecha.

```pseudo
INTERFAZ Reloj                 // necesidad
  METODO Hoy()                 // fecha
FIN INTERFAZ                   // cierra

CLASE RelojFijo IMPLEMENTA Reloj // doble
  METODO Hoy()                 // cumple
    DEVOLVER "2000-01-01"      // constante
  FIN METODO                   // fin
FIN CLASE                      // cierra

CLASE Reporte                  // regla
  PRIVADO reloj                // dependencia
  CONSTRUCTOR(r)               // inyecta
    ESTE.reloj <- r            // recibe
  FIN CONSTRUCTOR              // listo
  METODO Titulo()              // usa reloj
    // etiqueta y fecha
    DEVOLVER UNIR("Reporte ", ESTE.reloj.Hoy())
  FIN METODO                   // fin
  // une la etiqueta con la fecha
FIN CLASE                      // cierra
```

```text
 prueba                  resultado
 ----------------------  --------------------
 Reporte(RelojFijo)      "Reporte 2000-01-01"
```

En producción se entrega un reloj real. En las pruebas, la fecha fija hace que el resultado sea **determinista** (2.10).

## 5.13 Inmutabilidad

### 1. Concepto intuitivo

Un documento firmado no se tacha: si hay cambios, se hace una versión nueva. La anterior sigue intacta y todos saben qué decía.

Un dato **inmutable** no cambia después de crearse.

### 2. El fundamento

En lugar de **modificar** un valor, se **crea otro** con el cambio.

Distingue dos cosas:

- **Reasignar** una variable: ahora apunta a otro valor.
- **Mutar** un objeto: cambia el objeto mismo (3.8).

Una variable "constante" puede impedir lo primero sin impedir lo segundo, según el lenguaje.

Ventajas:

- Compartir un dato es seguro: nadie lo cambiará por sorpresa.
- Se puede razonar por sustitución.
- Es más fácil guardar el historial.
- Los datos inmutables compartidos no sufren condiciones de carrera por escritura (5.19).

Costo: crear versiones nuevas usa memoria y tiempo. Las **estructuras persistentes** lo reducen compartiendo las partes que no cambian.

En una lista enlazada inmutable, agregar al frente crea un solo nodo y reutiliza toda la lista anterior. Es seguro porque nadie la modificará.

La inmutabilidad es **profunda** solo si lo que está dentro tampoco puede cambiar.

### 3. Esquema visual

```text
 v1 = [B] -> [C] -> NULO

 v2 = AlFrente(v1, "A")

 v2 --> [A] --+
              v
 v1 -------> [B] -> [C] -> NULO

 v1 sigue igual. v2 comparte B y C.
```

Mutar contra crear:

```text
 mutar:   [1,2,3]  -->  el mismo: [1,9,3]
 crear:   [1,2,3]  y un nuevo:    [1,9,3]
```

### 4. Pseudocódigo paso a paso

Ambas funciones dejan intacto su argumento.

```pseudo
FUNCION ConCambio(t, pos, v)   // nueva
  r <- []                      // otra lista
  // recorre la lista
  PARA i <- 0 HASTA LONGITUD(t) - 1 HACER
    SI i = pos ENTONCES        // la elegida
      AGREGAR(r, v)            // el nuevo
    SINO                       // las demas
      AGREGAR(r, t[i])         // se copian
    FIN SI                     // cierra
  FIN PARA                     // siguiente
  DEVOLVER r                   // resultado
FIN FUNCION                    // cierra
// el PARA copia cambiando una posicion

FUNCION AlFrente(lista, x)     // enlazada
  DEVOLVER NUEVO Nodo(x, lista) // 1 nodo
FIN FUNCION                    // cierra

a <- [1, 2, 3]                 // version 1
b <- ConCambio(a, 1, 9)        // version 2
c <- ConCambio(b, 0, 7)        // version 3
```

`ConCambio` cuesta `O(n)`; `AlFrente`, `O(1)`.

### 5. Traza de ejecución

```text
 linea         a        b        c
 ------------  -------  -------  -------
 a <- [1,2,3]  [1,2,3]     -        -
 b (cambia 1)  [1,2,3]  [1,9,3]     -
 c (cambia 0)  [1,2,3]  [1,9,3]  [7,9,3]
```

Las tres versiones existen a la vez. "Deshacer" consiste en volver a usar una anterior.

### 6. Reto práctico

Escribe `SinUltimo(t)` y `ConNuevo(t, x)` sin mutar. Construye un historial: empieza con `[]`, agrega 5, agrega 8 y quita el último.

#### Solución

```pseudo
FUNCION ConNuevo(t, x)         // agrega
  r <- Copiar(t)               // copia
  AGREGAR(r, x)                // muta copia
  DEVOLVER r                   // entrega
FIN FUNCION                    // cierra

FUNCION SinUltimo(t)           // requiere 1+
  r <- []                      // nueva
  // recorre la lista
  PARA i <- 0 HASTA LONGITUD(t) - 2 HACER
    AGREGAR(r, t[i])           // copia
  FIN PARA                     // otro
  DEVOLVER r                   // entrega
FIN FUNCION                    // cierra
// el PARA omite el ultimo elemento
```

`ConNuevo` muta solo una lista **propia** que nadie más ha visto. Desde fuera sigue siendo pura.

```text
 version  operacion       valor
 -------  --------------  ------
   v0     inicio          []
   v1     ConNuevo(v0,5)  [5]
   v2     ConNuevo(v1,8)  [5,8]
   v3     SinUltimo(v2)   [5]
```

`v3` es igual en contenido a `v1`, y ambas siguen disponibles.

## 5.14 Funciones puras

### 1. Concepto intuitivo

Una calculadora ideal: la misma operación, el mismo resultado, sin tocar nada más. Se puede confiar en ella y probarla en cualquier momento.

### 2. El fundamento

Como viste en 2.10, una función **pura** depende solo de sus argumentos y no tiene efectos secundarios.

Gracias a ello:

- **Se prueba fácil:** das entradas y comparas la salida.
- **Se puede memorizar:** guardar el resultado de cada entrada y reutilizarlo.
- **Se puede reordenar** entre llamadas puras que no dependan una de otra.
- **Es segura en concurrencia** si sus argumentos no cambian mientras se ejecuta.

Un programa útil necesita efectos. Una arquitectura muy práctica es:

```text
 nucleo puro  +  borde con efectos
```

El **borde** lee los datos, llama al **núcleo** que decide y después ejecuta lo decidido. La lógica difícil queda en la parte fácil de probar.

La **memorización** cambia los costos. En 3.14, `FibRec` repetía cálculos; guardando resultados, cada valor se calcula una sola vez: `O(n)` llamadas que hacen trabajo, contando las sumas como un paso.

La memoria que usa la caché es interna y no cambia el resultado observable.

### 3. Esquema visual

```text
      mundo exterior
 +---------------------+
 | BORDE (impuro)      |
 |  leer     escribir  |
 |    |         ^      |
 |    v         |      |
 |  +--------------+   |
 |  | NUCLEO PURO  |   |
 |  | datos -> res |   |
 |  +--------------+   |
 +---------------------+
```

### 4. Pseudocódigo paso a paso

`CrearMapa()` crea una tabla hash vacía; `TIENE(m, k)` pregunta si existe la clave `k`.

```pseudo
FUNCION FibMemo(n, memo)        // n >= 0
  SI n <= 1 ENTONCES            // bases
    DEVOLVER n                  // directo
  FIN SI                        // fin base
  SI TIENE(memo, n) ENTONCES    // ya visto?
    DEVOLVER memo[n]            // reutiliza
  FIN SI                        // fin cache
  r <- FibMemo(n - 1, memo)     // parte 1
  r <- r + FibMemo(n - 2, memo) // parte 2
  memo[n] <- r                  // guarda
  DEVOLVER r                    // resultado
FIN FUNCION                     // cierra

FUNCION Fib(n)                  // fachada
  DEVOLVER FibMemo(n, CrearMapa()) // limpia
FIN FUNCION                     // cierra
```

Vista desde fuera, `Fib` es pura: la tabla se crea y muere en cada llamada.

### 5. Traza de ejecución

`Fib(5)`. El sangrado muestra qué llamada hace a cuál.

```text
 llamada          como responde
 ---------------  ----------------------
 F5               calcula
   F4             calcula
     F3           calcula
       F2         calcula
         F1       base: 1
         F0       base: 0
       F2 = 1     guarda
       F1         base: 1
     F3 = 2       guarda
     F2           de memo: 1
   F4 = 3         guarda
   F3             de memo: 2
 F5 = 5           guarda
```

Son **9 llamadas**, frente a las 15 de la versión sin memoria.

### 6. Reto práctico

Separa en núcleo puro y borde: "lee una temperatura en Celsius, la convierte a Fahrenheit (usa enteros: `c * 9 DIV 5 + 32`) y la muestra con un aviso si pasa de 100".

#### Solución

```pseudo
FUNCION AFahrenheit(c)        // pura
  DEVOLVER c * 9 DIV 5 + 32   // formula
FIN FUNCION                   // cierra

FUNCION Mensaje(f)            // pura
  SI f > 100 ENTONCES         // alta?
    DEVOLVER "alta"           // aviso
  FIN SI                      // fin prueba
  DEVOLVER "normal"           // normal
FIN FUNCION                   // cierra

ALGORITMO Borde               // impuro
INICIO                        // empieza
  LEER c                      // efecto
  f <- AFahrenheit(c)         // nucleo
  ESCRIBIR f, Mensaje(f)      // efecto
FIN                           // termina
```

```text
  c    f    mensaje
 ---  ----  -------
  25    77  normal
  40   104  alta
```

Las dos funciones puras se prueban sin teclado ni pantalla. `DIV` descarta decimales; aquí se usan valores no negativos.

## 5.15 Funciones de orden superior

### 1. Concepto intuitivo

Una máquina de cortar admite distintas cuchillas. El mecanismo de avanzar es el mismo; la cuchilla decide la forma.

Una **función de orden superior** recibe otra función como pieza intercambiable, o devuelve una función.

### 2. El fundamento

Cuando las funciones se pueden guardar en variables, pasar como argumentos y devolver, se dice que son **valores de primera clase**.

Tres operaciones fundamentales sobre listas:

- **Mapear:** aplica `f` a cada elemento. La salida tiene la **misma longitud**.
- **Filtrar:** conserva los que cumplen un predicado (2.5).
- **Reducir:** combina todos en un solo valor, a partir de un valor **inicial**.

En términos de conjuntos y funciones: mapear es aplicar una función a cada elemento; filtrar es construir el subconjunto que cumple una condición (2.8), pero conservando el orden de la lista.

El valor inicial de reducir suele ser el **elemento neutro**: 0 para la suma, 1 para el producto, `[]` para construir listas.

Nuestra `Reducir` avanza de izquierda a derecha. El orden importa si la operación no es asociativa, como la resta.

Con una función por parámetro, el bucle se escribe una vez y se reutiliza para siempre. Cada una cuesta `n` llamadas a la función recibida.

### 3. Esquema visual

```text
 lista:      [ 1 ]   [ 2 ]   [ 3 ]   [ 4 ]

 Mapear x*x    |       |       |       |
               v       v       v       v
             [ 1 ]   [ 4 ]   [ 9 ]   [16 ]

 Filtrar par   x     [ 2 ]     x     [ 4 ]

 Reducir +:
   0 -> +1 -> 1 -> +2 -> 3 -> +3 -> 6
                           -> +4 -> 10
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Mapear(t, f)           // transforma
  r <- []                      // salida
  // recorre la lista
  PARA i <- 0 HASTA LONGITUD(t) - 1 HACER
    AGREGAR(r, f(t[i]))        // aplica f
  FIN PARA                     // otro
  DEVOLVER r                   // lista
FIN FUNCION                    // cierra
// el PARA visita cada elemento

FUNCION Filtrar(t, cumple)     // selecciona
  r <- []                      // salida
  // recorre la lista
  PARA i <- 0 HASTA LONGITUD(t) - 1 HACER
    SI cumple(t[i]) ENTONCES   // pasa?
      AGREGAR(r, t[i])         // conserva
    FIN SI                     // fin prueba
  FIN PARA                     // otro
  DEVOLVER r                   // lista
FIN FUNCION                    // cierra
// el PARA prueba el predicado

FUNCION Reducir(t, g, inicial) // combina
  ac <- inicial                // arranque
  // recorre la lista
  PARA i <- 0 HASTA LONGITUD(t) - 1 HACER
    ac <- g(ac, t[i])          // combina
  FIN PARA                     // otro
  DEVOLVER ac                  // un valor
FIN FUNCION                    // cierra
// el PARA pliega de izq a derecha
```

### 5. Traza de ejecución

`Reducir([5, 8, 2], (a, x) => a - x, 20)`:

```text
  i  t[i]  ac antes  ac despues
 --- ----  --------  ----------
  0    5      20         15
  1    8      15          7
  2    2       7          5
 devuelve: 5
```

`Mapear([5,8,2], x => x * 10)` da `[50,80,20]` y `Filtrar([5,8,2], x => x > 4)` da `[5,8]`.

Sobre una lista vacía, `Reducir` devuelve el valor inicial.

### 6. Reto práctico

(a) Obtén el máximo de `[3, 9, 4]` con `Reducir`. (b) Escribe `Mapear` usando solo `Reducir` y `ConNuevo` (5.13).

#### Solución

(a) Con una lista no vacía, el valor inicial puede ser el primer elemento:

```pseudo
mayor <- Reducir(t,           // la lista
  (m, x) => Maximo(m, x),     // combina
  t[0])                       // inicial
```

`Maximo(a, b)` devuelve el mayor de dos.

```text
 x      m antes   m despues
 ----   -------   ---------
  3        3          3
  9        3          9
  4        9          9
```

(b)

```pseudo
FUNCION Mapear2(t, f)          // con fold
  DEVOLVER Reducir(t,          // pliega t
    (r, x) => ConNuevo(r, f(x)), // agrega
    [])                        // inicial
FIN FUNCION                    // cierra
```

Es correcto y puro, pero copia la lista en cada paso: cuesta `O(n^2)`. La versión con bucle es `O(n)`. Elegante no siempre significa eficiente.

## 5.16 Composición y clausuras

### 1. Concepto intuitivo

En una línea de montaje, la salida de una estación entra en la siguiente. Y una estación puede quedar **configurada** de fábrica: "corta siempre a 10 cm".

### 2. El fundamento

**Componer** es crear una función nueva encadenando otras:

```text
 (g o f)(x) = g(f(x))
```

Primero actúa `f` y después `g`. La salida de `f` debe ser compatible con la entrada de `g`.

La composición es **asociativa**, pero en general no es **conmutativa**: duplicar y sumar 1 no da lo mismo en el otro orden.

La función **identidad**, `x => x`, es el elemento neutro.

Una **clausura** es una función que recuerda variables del lugar donde fue creada, aun después de que esa función terminó.

```pseudo
FUNCION Sumador(n)      // fabrica
  DEVOLVER x => x + n   // recuerda n
FIN FUNCION             // cierra
```

Esto muestra un límite del modelo de pila de 3.7: las variables capturadas deben seguir vivas, así que el lenguaje las guarda donde corresponda, a menudo en el heap.

La **aplicación parcial** fija algunos argumentos de una función y deja los demás para después.

### 3. Esquema visual

```text
 x -->[ recortar ]-->[ duplicar ]--> y
      \___________ una sola funcion ___/

 Clausuras:

 mas5  = Sumador(5)     mas10 = Sumador(10)
 +----------------+     +----------------+
 | x => x + n     |     | x => x + n     |
 | recuerda n = 5 |     | recuerda n =10 |
 +----------------+     +----------------+
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Componer(g, f)         // g tras f
  DEVOLVER x => g(f(x))        // nueva
FIN FUNCION                    // cierra

FUNCION Sumador(n)             // fabrica
  DEVOLVER x => x + n          // clausura
FIN FUNCION                    // cierra

FUNCION Tuberia(funciones)     // en orden
  total <- x => x              // identidad
  // cada funcion
  PARA i <- 0 HASTA LONGITUD(funciones) - 1
  HACER                        // cada una
    // envuelve la anterior
    total <- Componer(funciones[i], total)
  FIN PARA                     // otra
  DEVOLVER total               // compuesta
FIN FUNCION                    // cierra
// cada vuelta envuelve a la anterior

doble <- x => x * 2            // funcion
mas1 <- Sumador(1)             // funcion
a <- Componer(mas1, doble)     // 2x + 1
b <- Componer(doble, mas1)     // 2(x + 1)
c <- Tuberia([mas1, doble, mas1]) // tres
```

### 5. Traza de ejecución

Evaluamos con 5:

```text
 funcion   pasos                    da
 -------   ----------------------   ----
 a(5)      doble 10, luego mas1      11
 b(5)      mas1 6, luego doble       12
 c(5)      mas1 6, doble 12, mas1    13
```

`a` y `b` usan las mismas piezas y dan resultados distintos: el orden importa.

### 6. Reto práctico

Crea una fábrica `MayorQue(limite)` que devuelva un predicado. Úsala con `Filtrar` sobre `[3, 12, 7, 20]` con límites 5 y 10.

#### Solución

```pseudo
FUNCION MayorQue(limite)       // fabrica
  DEVOLVER x => x > limite     // predicado
FIN FUNCION                    // cierra

p5 <- MayorQue(5)              // recuerda 5
p10 <- MayorQue(10)            // recuerda 10
r1 <- Filtrar([3,12,7,20], p5) // usa p5
r2 <- Filtrar([3,12,7,20], p10) // usa p10
```

```text
   x    x > 5   x > 10
 ----   -----   ------
    3     F        F
   12     V        V
    7     V        F
   20     V        V
```

`r1 = [12, 7, 20]` y `r2 = [12, 20]`. Cada clausura conserva su propio límite.

## 5.17 Procesos e hilos

### 1. Concepto intuitivo

Imagina varias cocinas separadas, cada una con su despensa: son **procesos**. Dentro de una cocina pueden trabajar varios cocineros que comparten la despensa: son **hilos**.

Compartir es cómodo, pero dos cocineros pueden estorbarse.

### 2. El fundamento

Un **proceso** es un programa en ejecución, con su propio espacio de memoria y recursos del sistema.

Un **hilo** es una secuencia de ejecución dentro de un proceso. Los hilos de un proceso **comparten** el heap y las variables globales, pero cada uno tiene su **pila** y sus registros.

- Los procesos están **aislados**. Para comunicarse usan mecanismos explícitos: tuberías, red o memoria compartida pedida a propósito.
- Los hilos se comunican fácilmente por memoria compartida, con el riesgo que eso trae.
- Normalmente crear procesos cuesta más que crear hilos.

El **planificador** del sistema operativo reparte los núcleos de la CPU. Puede interrumpir un hilo para ejecutar otro. Es un **cambio de contexto**.

No debes suponer en qué orden avanzarán los hilos. Los detalles varían según sistema y lenguaje, e incluso algunos limitan que ciertos hilos ejecuten código a la vez.

Nuestra notación: `INICIAR f()` crea un hilo y devuelve su identificador; `ESPERAR(h)` aguarda a que termine.

### 3. Esquema visual

```text
 PROCESO A                      PROCESO B
 +--------------------------+   +------------+
 | heap y globales          |   | su memoria |
 | (compartidos)            |   | aparte     |
 | +--------+  +--------+   |   | +--------+ |
 | | hilo 1 |  | hilo 2 |   |   | | hilo 1 | |
 | | pila   |  | pila   |   |   | | pila   | |
 | +--------+  +--------+   |   | +--------+ |
 +--------------------------+   +------------+
```

### 4. Pseudocódigo paso a paso

Dos hilos suman mitades distintas. Cada uno escribe en una casilla **propia**, así que no se estorban.

```pseudo
// suma t desde a hasta b
FUNCION SumarTramo(t, a, b, res, k)
  s <- 0                       // local
  PARA i <- a HASTA b - 1 HACER // su tramo
    s <- s + t[i]              // acumula
  FIN PARA                     // otro
  res[k] <- s                  // su casilla
FIN FUNCION                    // cierra
// k indica donde dejar el resultado

t <- [4, 8, 1, 9, 3, 5]        // datos
res <- [0, 0]                  // salidas
// crea el hilo 1
h1 <- INICIAR SumarTramo(t, 0, 3, res, 0)
// crea el hilo 2
h2 <- INICIAR SumarTramo(t, 3, 6, res, 1)
ESPERAR(h1)                    // aguarda 1
ESPERAR(h2)                    // aguarda 2
total <- res[0] + res[1]       // combina
// cada INICIAR crea un hilo
```

Leer `res` antes de los dos `ESPERAR` daría resultados impredecibles.

### 5. Traza de ejecución

Este es **un** orden posible. Otros órdenes son válidos y dan el mismo final.

```text
 evento                 s1   s2   res
 --------------------  ---  ---   -------
 se inician h1 y h2      0    0   [0,0]
 h1 suma 4               4    0   [0,0]
 h2 suma 9               4    9   [0,0]
 h1 suma 8 y 1          13    9   [0,0]
 h1 escribe             13    9   [13,0]
 h2 suma 3 y 5          13   17   [13,0]
 h2 escribe             13   17   [13,17]
 principal combina: 30
```

El resultado es siempre 30, porque los hilos no comparten datos que alguno modifique en la misma casilla.

### 6. Reto práctico

¿Elegirías procesos o hilos para: (a) ejecutar complementos poco confiables que no deben corromper la aplicación; (b) tareas de una misma aplicación que consultan mucho una tabla grande en memoria?

#### Solución

- (a) **Procesos:** el aislamiento de memoria limita el daño de un fallo. Un proceso, por sí solo, **no es una caja de seguridad completa**: hay que restringir además sus permisos.
- (b) **Hilos** pueden convenir: evitan duplicar la tabla. Si la tabla no cambia mientras se consulta, leerla desde varios hilos es seguro en la mayoría de diseños; verifica las garantías de tu estructura.

Antes de elegir, mide. Y considera que más hilos no siempre significan más velocidad.

## 5.18 Concurrencia y paralelismo

### 1. Concepto intuitivo

Un cocinero que alterna entre dos platos trabaja de forma **concurrente**. Dos cocineros que cortan a la vez trabajan en **paralelo**.

### 2. El fundamento

- **Concurrencia:** varias tareas están en progreso en el mismo periodo. Pueden turnarse en un solo núcleo. Es una forma de **estructurar**.
- **Paralelismo:** varias tareas se ejecutan **en el mismo instante**, con varios núcleos u otras unidades. Es una forma de **ejecutar**.

La **aceleración** es:

```text
 S = tiempo_con_1 / tiempo_con_p
```

La **ley de Amdahl** pone un límite. Si una fracción `f` del trabajo se puede paralelizar perfectamente y el resto no:

```text
 S(p) = 1 / ((1 - f) + f / p)
```

Aunque `p` crezca sin límite, `S` no supera `1 / (1 - f)`.

Con `f = 0.9`, el máximo es 10 veces, sin importar cuántos núcleos agregues.

Es un modelo ideal para un problema de **tamaño fijo**: ignora coordinación, comunicación y esperas. En la realidad suele haber costos adicionales.

Tareas limitadas por **CPU** se benefician de paralelismo. Las limitadas por **entrada/salida** (esperar red o disco) se benefician sobre todo de la concurrencia.

### 3. Esquema visual

```text
 Concurrencia, 1 nucleo (por turnos):

 nucleo: [A1][B1][A2][B2][A3]
         ------ tiempo ------>

 Paralelismo, 2 nucleos:

 nucleo 1: [A1][A2][A3]
 nucleo 2: [B1][B2]
           ---- tiempo ---->
```

Amdahl:

```text
 trabajo:  [serie 10%][ paralelizable 90% ]
 p grande: [serie 10%][~]
                       casi desaparece
```

### 4. Pseudocódigo paso a paso

Calculamos la aceleración ideal con enteros: `f` es un porcentaje y el resultado se expresa en centésimas.

```pseudo
// f: porcentaje paralelizable 0..100
// total de referencia: 10000 unidades
FUNCION Aceleracion(f, p)     // p >= 1
  serie <- (100 - f) * 100    // no divide
  paral <- f * 100 DIV p      // repartido
  tiempo <- serie + paral     // con p
  DEVOLVER 1000000 DIV tiempo // en cent.
FIN FUNCION                   // cierra
// 316 significa 3.16 veces
```

`DIV` trunca decimales: el resultado es aproximado.

### 5. Traza de ejecución

Con `f = 90`:

```text
   p  serie  paral  tiempo  S (cent.)
 ---  -----  -----  ------  ---------
   1   1000   9000   10000      100
   2   1000   4500    5500      181
   4   1000   2250    3250      307
   8   1000   1125    2125      470
  90   1000    100    1100      909
```

Es decir: 1.00, 1.81, 3.07, 4.70 y 9.09 veces. Con 90 núcleos todavía no se llega a 10.

### 6. Reto práctico

Si el 50 % de un programa se puede paralelizar, ¿cuál es la aceleración con 2 y 10 núcleos? ¿Y el límite?

#### Solución

```text
  p   serie  paral  tiempo   S (cent.)
 ---  -----  -----  ------   ---------
   2   5000   2500    7500      133
  10   5000    500    5500      181
```

Son 1.33 y 1.81 veces.

El límite es `1 / (1 - 0.5) = 2`. Ni con un millón de núcleos se duplica por completo la velocidad.

Antes de añadir núcleos, conviene reducir la parte serie o mejorar el algoritmo: pasar de `O(n^2)` a `O(n log n)` (4.2) suele rendir muchísimo más con datos grandes.

## 5.19 Condiciones de carrera

### 1. Concepto intuitivo

Dos personas ven que queda una entrada. Ambas la compran "a la vez" y el sistema vende dos. Cada una actuó bien por separado; falló el **entrelazado**.

### 2. El fundamento

Una **condición de carrera** ocurre cuando el resultado depende del orden o del momento en que se intercalan tareas, y algunos órdenes son incorrectos.

`contador <- contador + 1` parece una sola acción, pero suele ser:

1. **Leer** el contador.
2. **Sumar** uno.
3. **Escribir** el resultado.

Si otro hilo actúa entre la lectura y la escritura, se puede **perder una actualización**.

Un caso concreto es la **carrera de datos**: dos hilos acceden a la misma memoria sin sincronización, al menos uno escribe. En varios lenguajes esto tiene consecuencias aún más graves que un valor viejo.

Otro patrón peligroso es **comprobar y luego actuar**: la condición puede dejar de ser cierta entre una cosa y otra.

La **sección crítica** es la parte que no debe intercalarse con otras sobre los mismos datos.

Estos errores son difíciles porque pueden aparecer una vez entre miles. Que una prueba pase **no demuestra** que no existan.

### 3. Esquema visual

```text
 tiempo   hilo A          hilo B      cont
   |                                    0
   |      lee 0                         0
   |                      lee 0         0
   |      calcula 1                     0
   |                      calcula 1     0
   |      escribe 1                     1
   |                      escribe 1     1
   v
        se hicieron 2 sumas, quedo 1
```

### 4. Pseudocódigo paso a paso

Dividimos el incremento para ver sus pasos.

```pseudo
contador <- 0                  // compartido

FUNCION Incrementar()          // insegura
  local <- contador            // 1) lee
  local <- local + 1           // 2) suma
  contador <- local            // 3) escribe
FIN FUNCION                    // cierra

h1 <- INICIAR Incrementar()    // hilo A
h2 <- INICIAR Incrementar()    // hilo B
ESPERAR(h1)                    // aguarda
ESPERAR(h2)                    // aguarda
ESCRIBIR contador              // 1 o 2
```

El programa es **incorrecto**: la salida deseada es 2, pero el resultado depende del planificador. Este modelo supone, para simplificar, que cada paso se ve de inmediato y en orden.

### 5. Traza de ejecución

Un orden correcto por casualidad:

```text
 paso           localA  localB  contador
 -------------  ------  ------  --------
 A lee             0      -         0
 A suma            1      -         0
 A escribe         1      -         1
 B lee             1      1         1
 B suma            1      2         1
 B escribe         1      2         2
```

Un orden que pierde una suma:

```text
 paso           localA  localB  contador
 -------------  ------  ------  --------
 A lee             0      -         0
 B lee             0      0         0
 A suma            1      0         0
 B suma            1      1         0
 A escribe         1      1         1
 B escribe         1      1         1
```

### 6. Reto práctico

Hay 1 asiento libre. Dos hilos ejecutan: "si `libres > 0`, entonces `libres <- libres - 1` y confirmar". Muestra un orden que venda dos veces.

#### Solución

```text
 paso                libres  A       B
 ------------------  ------  ------  ------
 A pregunta > 0         1    V       -
 B pregunta > 0         1    V       V
 A lee 1 y escribe 0    0    vende   V
 B lee 0 y escribe -1  -1    vende   vende
```

Se venden **dos** asientos y `libres` queda en -1: el invariante `libres >= 0` se rompe.

La comprobación y la actualización deben formar **una sola operación indivisible**. No basta con proteger solo la resta. En la siguiente sección verás cómo.

## 5.20 Sincronización

### 1. Concepto intuitivo

Un baño con llave: quien entra la toma, y los demás esperan. Al salir, la devuelve. Si alguien se la lleva a casa, todos quedan esperando.

### 2. El fundamento

- Un **candado** (*mutex*) garantiza **exclusión mutua**: solo un hilo a la vez lo posee. `BLOQUEAR(m)` lo toma o espera; `LIBERAR(m)` lo devuelve.
- Un **semáforo** tiene un contador de permisos. `ADQUIRIR` espera si no hay y resta 1; `SOLTAR` suma 1. Sirve para limitar a `k` usos simultáneos.
- Una **operación atómica** se realiza de forma indivisible, por ejemplo un incremento atómico.

Reglas:

1. Protege **todos** los accesos al dato compartido con el **mismo** candado.
2. La sección crítica debe abarcar el invariante completo.
3. Mantenla corta.
4. Libera siempre, también si ocurre un error (6.7).

Un **interbloqueo** (*deadlock*) ocurre cuando tareas se esperan en círculo. Requiere a la vez cuatro condiciones: exclusión mutua, retener y esperar, no poder quitar el recurso y espera circular.

Para prevenirlo, basta romper una. Lo más común: pedir los candados **siempre en el mismo orden**.

Otro riesgo es la **inanición**: una tarea nunca obtiene su turno.

### 3. Esquema visual

```text
 hilo A: [BLOQUEAR][ critica ][LIBERAR]
 hilo B:     [ espera........ ][BLOQUEAR]..
         ------------- tiempo ----------->
```

Interbloqueo:

```text
      tiene            espera
 [A] --------> (m1)  [A] - - - - -> (m2)

      tiene            espera
 [B] --------> (m2)  [B] - - - - -> (m1)

 ciclo:  A -> m2 -> B -> m1 -> A
```

### 4. Pseudocódigo paso a paso

`m` es un candado compartido por todos los vendedores.

```pseudo
libres <- 1                    // compartido
m <- NUEVO Candado()           // protege

FUNCION Reservar()             // segura
  BLOQUEAR(m)                  // entra
  ok <- FALSO                  // sin exito
  SI libres > 0 ENTONCES       // comprueba
    libres <- libres - 1       // actua
    ok <- VERDADERO            // exito
  FIN SI                       // fin prueba
  LIBERAR(m)                   // sale
  DEVOLVER ok                  // informa
FIN FUNCION                    // cierra
```

Comprobar y restar quedan dentro de la **misma** sección crítica. En código real, la liberación debe estar garantizada aunque falle algo.

### 5. Traza de ejecución

```text
 paso              dueno  libres  A    B
 ----------------  -----  ------  ---  -------
 A bloquea           A       1    -    -
 B pide candado      A       1    -    espera
 A comprueba y       A       0    -    espera
 resta
 A libera            -       0    V    espera
 B bloquea           B       0    V    -
 B comprueba: no     B       0    V    -
 B libera            -       0    V    F
```

Si B llegara primero, ganaría B. Lo garantizado es que **exactamente uno** obtiene V.

### 6. Reto práctico

`Transferir(a, b, m)` bloquea la cuenta `a` y luego la `b`. Si a la vez se transfiere de 1 a 2 y de 2 a 1, puede haber interbloqueo. Corrígelo.

#### Solución

Se impone un **orden global**: siempre se bloquea primero la cuenta con identificador menor. Supón identificadores únicos y `a` distinta de `b`.

```pseudo
FUNCION Transferir(a, b, monto) // a <> b
  SI a.id < b.id ENTONCES       // ordena
    p <- a                      // primero
    s <- b                      // segundo
  SINO                          // al reves
    p <- b                      // primero
    s <- a                      // segundo
  FIN SI                        // cierra
  BLOQUEAR(p.candado)           // menor
  BLOQUEAR(s.candado)           // mayor
  ok <- FALSO                   // sin exito
  // valida con candados
  SI monto > 0 AND a.saldo >= monto ENTONCES
    a.saldo <- a.saldo - monto  // resta
    b.saldo <- b.saldo + monto  // suma
    ok <- VERDADERO             // exito
  FIN SI                        // fin prueba
  LIBERAR(s.candado)            // suelta
  LIBERAR(p.candado)            // suelta
  DEVOLVER ok                   // informa
FIN FUNCION                     // cierra
// el SI valida con ambos candados
```

```text
 transferencia   pide primero  pide despues
 -------------   ------------  ------------
 de 1 a 2             1             2
 de 2 a 1             1             2
```

Ambas compiten primero por el candado 1. Quien lo obtiene puede tomar el 2, así que no se forma un ciclo, siempre que **todo** el código respete ese orden.

## 5.21 Asincronía

### 1. Concepto intuitivo

Pides comida y te dan un aparato que vibra cuando está lista. No te quedas paralizado en el mostrador: haces otra cosa.

### 2. El fundamento

Una operación **asíncrona** se inicia y su resultado llega más tarde, sin obligar a quien la inició a quedarse bloqueado esperando.

Piezas habituales:

- **Promesa** (o futuro): representa un resultado que estará disponible o fallará.
- **Función asíncrona:** devuelve una promesa.
- **ESPERAR** (*await*): suspende **esa** función hasta que haya resultado, y permite que otras tareas avancen.
- **Bucle de eventos:** toma tareas listas de una cola y las ejecuta una tras otra.

En el modelo de un bucle de un solo hilo, una tarea avanza hasta que **cede** el control (por ejemplo en un `ESPERAR` pendiente). Un cálculo largo que no cede **bloquea a todas**.

Asincronía no implica paralelismo. Los detalles (cuándo empieza una tarea, si hay varios hilos) cambian según el lenguaje. En **nuestro** modelo: al llamar a una función asíncrona sin `ESPERAR`, se programa como tarea y se obtiene su promesa.

Aun con un solo hilo puede haber carreras lógicas: otra tarea puede cambiar datos entre dos `ESPERAR`.

### 3. Esquema visual

```text
        +---------------------------+
        |      BUCLE DE EVENTOS     |
        +---------------------------+
             ^                 |
   tareas    |                 | ejecuta una
   listas    |                 v
        [ cola ]          [ tarea ]
             ^                 | espera algo
             |                 v
             +------ [ temporizador o red ]
```

Esperar en serie contra en conjunto:

```text
 serie:    |--A 3s--|--B 2s--|          5 s
 conjunto: |--A 3s--|
           |--B 2s--|                   3 s
```

### 4. Pseudocódigo paso a paso

`Dormir(s)` es una espera asíncrona de `s` segundos que simula una consulta.

```pseudo
ASINCRONA FUNCION Tarea(nom, s)  // simula
  ESCRIBIR UNIR("inicia ", nom)  // avisa
  ESPERAR Dormir(s)              // cede
  ESCRIBIR UNIR("lista ", nom)   // termino
  DEVOLVER nom                   // valor
FIN FUNCION                      // cierra

ASINCRONA FUNCION EnSerie()      // lento
  a <- ESPERAR Tarea("A", 3)     // espera A
  b <- ESPERAR Tarea("B", 2)     // luego B
FIN FUNCION                      // cierra

ASINCRONA FUNCION EnConjunto()   // rapido
  pa <- Tarea("A", 3)            // programa
  pb <- Tarea("B", 2)            // programa
  a <- ESPERAR pa                // recoge A
  b <- ESPERAR pb                // recoge B
FIN FUNCION                      // cierra
```

Solo conviene lanzar en conjunto tareas **independientes**. Si B necesita el resultado de A, deben ir en serie.

### 5. Traza de ejecución

Tiempos ideales de `EnConjunto`, en segundos:

```text
 t   suceso            recibido
 --  ----------------  --------------
 0   inicia A          -
 0   inicia B          -
 2   lista B           (b ya esta)
 3   lista A           a = "A"
 3   recoge pb         b = "B"
```

Total ideal: **3 s**. B termina antes, aunque se recoge después.

`EnSerie`:

```text
 t   suceso
 --  ----------
 0   inicia A
 3   lista A
 3   inicia B
 5   lista B
```

Total ideal: **5 s**. En sistemas reales hay costos extra y las duraciones varían.

### 6. Reto práctico

Tres consultas independientes tardan 4, 1 y 2 segundos. ¿Cuánto tarda en serie y en conjunto? ¿Y si la tercera necesita el resultado de la primera?

#### Solución

```text
 plan                        tiempo ideal
 --------------------------  ------------
 las tres en serie           4+1+2 = 7 s
 las tres en conjunto        max   = 4 s
 la 3a depende de la 1a      max(4+2, 1)
                             = 6 s
```

Con la dependencia, la cadena "primera y después tercera" suma 6 s. La segunda, de 1 s, avanza a la vez y no alarga el total.

La cadena de dependencias más larga se llama **ruta crítica**. Acortar tareas fuera de ella no reduce el tiempo total.

Además, lanzar miles de tareas sin límite puede saturar recursos. Conviene limitar cuántas hay activas.

## 5.22 Proyecto: un sistema, tres estilos

### 1. Concepto intuitivo

Resolveremos un mismo problema con tres paradigmas. No es una competencia: es mirar un objeto desde tres ángulos.

El problema: dado un grupo de pedidos, sumar los importes de los **pagados**.

### 2. El fundamento

Cada pedido tiene `importe` (centavos) y `pagado` (booleano).

**Especificación**, igual para las tres soluciones:

```text
 resultado = suma de importe
             sobre los pedidos con pagado = V
```

Con una lista vacía, el resultado es 0.

Las tres deben cumplir la misma especificación. Eso permite **probar una contra otra**.

Qué aporta cada estilo:

- **Imperativo:** muestra el recorrido y el estado paso a paso.
- **Objetos:** pone la regla "qué suma cada pedido" junto a sus datos y la protege.
- **Funcional:** expresa la solución como una cadena de transformaciones sin mutar la entrada.

Las tres cuestan `O(n)` en tiempo. La funcional, con nuestras `Filtrar` y `Mapear`, crea listas intermedias: usa `O(n)` de memoria extra.

La elección real depende del equipo, del lenguaje y de cómo se espera que cambie el sistema.

### 3. Esquema visual

```text
 pedidos: [1000 V] [250 F] [400 V]

 imperativo:  total: 0 -> 1000 -> 1000 -> 1400

 objetos:     cada pedido responde Cobrado()
              1000      0       400

 funcional:   filtrar -> mapear -> reducir
              2 ped.    [1000,400]   1400
```

### 4. Pseudocódigo paso a paso

Imperativo:

```pseudo
FUNCION TotalA(pedidos)        // estado
  total <- 0                   // acumula
  // cada pedido
  PARA i <- 0 HASTA LONGITUD(pedidos) - 1
  HACER                        // cada uno
    SI pedidos[i].pagado ENTONCES // pago?
      // suma el importe
      total <- total + pedidos[i].importe
    FIN SI                     // fin prueba
  FIN PARA                     // otro
  DEVOLVER total               // resultado
FIN FUNCION                    // cierra
// la linea interior suma el importe
```

Orientado a objetos:

```pseudo
CLASE Pedido                   // dato+regla
  PRIVADO importe              // centavos
  PRIVADO pagado               // booleano
  CONSTRUCTOR(i, p)            // requiere
    ESTE.importe <- i          // i >= 0
    ESTE.pagado <- p           // estado
  FIN CONSTRUCTOR              // listo
  METODO Cobrado()             // su aporte
    SI ESTE.pagado ENTONCES    // pago?
      DEVOLVER ESTE.importe    // aporta
    FIN SI                     // fin prueba
    DEVOLVER 0                 // nada
  FIN METODO                   // fin
FIN CLASE                      // cierra

FUNCION TotalB(pedidos)        // objetos
  total <- 0                   // acumula
  // cada pedido
  PARA i <- 0 HASTA LONGITUD(pedidos) - 1
  HACER                        // cada uno
    // suma su aporte
    total <- total + pedidos[i].Cobrado()
  FIN PARA                     // otro
  DEVOLVER total               // resultado
FIN FUNCION                    // cierra
// cada pedido calcula su aporte
```

Funcional, con registros de campos visibles que no se modifican:

```pseudo
FUNCION TotalC(pedidos)        // tuberia
  // solo pagados
  a <- Filtrar(pedidos, p => p.pagado)
  b <- Mapear(a, p => p.importe) // montos
  // suma los montos
  DEVOLVER Reducir(b, (s, x) => s + x, 0)
FIN FUNCION                    // cierra
// filtra, mapea y reduce en orden
```

### 5. Traza de ejecución

Pedidos: `(1000, V)`, `(250, F)` y `(400, V)`.

```text
  i  importe pagado  TotalA  Cobrado()  TotalB
 --- ------- ------  ------  ---------  ------
  0    1000     V     1000      1000     1000
  1     250     F     1000         0     1000
  2     400     V     1400       400     1400
```

`TotalC`:

```text
 etapa    valor
 -------  ----------------------------
 Filtrar  pedidos de 1000 y de 400
 Mapear   [1000, 400]
 Reducir  0 -> 1000 -> 1400
```

Las tres devuelven **1400**.

### 6. Reto práctico

Nuevo requisito: los pedidos pagados llevan 100 centavos de envío **si su importe es menor que 500**. ¿Qué cambias en la versión funcional? ¿Y en la de objetos?

#### Solución

**Funcional:** se crea una función pura y se usa al mapear.

```pseudo
FUNCION Monto(p)               // pura
  SI p.importe < 500 ENTONCES  // pequeno?
    DEVOLVER p.importe + 100   // con envio
  FIN SI                       // fin prueba
  DEVOLVER p.importe           // sin envio
FIN FUNCION                    // cierra

// en TotalC cambia solo el mapeo
b <- Mapear(a, Monto)          // nueva
```

**Objetos:** se cambia únicamente `Cobrado()`, que primero devuelve 0 si no está pagado y después aplica la regla.

```text
 pedido     aporte
 ---------  ------
 (1000, V)    1000
 (250, F)        0
 (400, V)      500
 total        1500
```

El nuevo total es **1500**. En `TotalA` habría que cambiar la línea que suma. En los tres casos, un buen lugar para la regla es **uno solo y con nombre**.

## Cierre del Módulo 5

Comprueba que puedes explicar:

- [ ] La diferencia entre imperativo y declarativo.
- [ ] Las tres estructuras de control.
- [ ] Clase, objeto y referencia.
- [ ] Encapsulamiento e invariantes de clase.
- [ ] Cuándo usar herencia o composición.
- [ ] Qué es el polimorfismo.
- [ ] Los cinco principios SOLID.
- [ ] Inmutabilidad y funciones puras.
- [ ] Mapear, filtrar y reducir.
- [ ] Composición y clausuras.
- [ ] Proceso contra hilo.
- [ ] Concurrencia contra paralelismo.
- [ ] Carreras, candados e interbloqueos.
- [ ] Qué hace `ESPERAR` en asincronía.

La idea que une el módulo: cada paradigma es una estrategia para controlar la complejidad, sobre todo la que nace del **estado que cambia**.

---

---

[← Anterior](04-modulo-4-estructuras-de-datos-y-complejidad-big-o.md) · [Índice](README.md) · [Siguiente →](06-modulo-6-arquitectura-y-nivel-avanzado.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
