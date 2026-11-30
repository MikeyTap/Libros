[← Anterior](02-modulo-2-matematicas-discretas-para-programadores.md) · [Índice](README.md) · [Siguiente →](04-modulo-4-estructuras-de-datos-y-complejidad-big-o.md)

# Módulo 3: Algoritmia Fundamental y Control de Flujo

Ya sabes decidir con lógica y representar datos. Ahora aprenderás a construir algoritmos completos: cómo se organizan, dónde viven sus datos y cómo controlan el orden de ejecución.

La ruta de este módulo:

```text
 +---------------------------+
 | Anatomia y diagramas      | 3.1 - 3.2
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Datos y memoria           | 3.3 - 3.8
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Control y subprogramas    | 3.9 - 3.15
 +---------------------------+
```

## 3.1 Anatomía de un algoritmo

### 1. Concepto intuitivo

Una receta dice qué ingredientes necesitas, qué haces con ellos y qué obtienes. Un algoritmo bien planteado también tiene esas tres partes: **entrada**, **proceso** y **salida**.

Además conviene decir bajo qué condiciones funciona. Una receta para hornear supone que tienes horno.

### 2. El fundamento

- **Entrada:** los datos que el algoritmo recibe.
- **Proceso:** las operaciones que transforman esos datos.
- **Salida:** el resultado que entrega.

Dos promesas completan la descripción:

- **Precondición:** lo que debe ser cierto **antes**. Es responsabilidad de quien usa el algoritmo.
- **Postcondición:** lo que queda garantizado **después**, si se cumplió la precondición. Es responsabilidad del algoritmo.

Juntas forman un **contrato**. Se parece a la implicación de 2.4: "si la precondición se cumple, entonces se cumple la postcondición".

Un algoritmo es **correcto** si para toda entrada que cumpla la precondición termina y cumple la postcondición.

Antes de escribir código responde cuatro preguntas:

1. ¿Qué entra?
2. ¿Qué debe salir?
3. ¿Qué casos especiales hay?
4. ¿Cómo sabré que el resultado es correcto?

### 3. Esquema visual

```text
 precondicion          postcondicion
 "lista no vacia"      "promedio entero"
        |                      ^
        v                      |
 +-----------+   +---------+   +----------+
 |  ENTRADA  |-->| PROCESO |-->|  SALIDA  |
 | notas     |   | sumar y |   | promedio |
 |           |   | dividir |   |          |
 +-----------+   +---------+   +----------+
```

### 4. Pseudocódigo paso a paso

```pseudo
// Entrada: lista de enteros >= 0
// Precondicion: al menos un elemento
// Salida: promedio sin decimales
// Postcondicion: p = suma DIV cantidad
FUNCION Promedio(notas)        // contrato
  n <- LONGITUD(notas)         // cuantas
  suma <- 0                    // acumulador
  PARA i <- 0 HASTA n - 1 HACER // recorre
    suma <- suma + notas[i]    // acumula
  FIN PARA                     // siguiente
  p <- suma DIV n              // divide
  DEVOLVER p                   // entrega
FIN FUNCION                    // cierra
```

Si la lista estuviera vacía, `n` sería 0 y habría una división entre cero. La precondición lo prohíbe de forma explícita.

### 5. Traza de ejecución

`Promedio([80, 90, 72])`:

```text
 paso         i  notas[i]  suma   p
 -----------  -  --------  ----  ----
 inicio       -     -        0    ?
 vuelta 1     0    80       80    ?
 vuelta 2     1    90      170    ?
 vuelta 3     2    72      242    ?
 division     -     -      242   80
 devuelve: 80
```

El promedio real es 80.67. `DIV` descarta la parte decimal. La postcondición lo dice, así que no es un error, sino una decisión documentada.

### 6. Reto práctico

Diseña un algoritmo que convierta una cantidad de segundos en horas, minutos y segundos. Escribe su contrato y pruébalo con 3725.

#### Solución

- **Entrada:** `t`, entero.
- **Precondición:** `t >= 0`.
- **Salida:** `h`, `m`, `s`.
- **Postcondición:** `t = h*3600 + m*60 + s`, con `m` y `s` entre 0 y 59.

```pseudo
h <- t DIV 3600          // horas completas
resto <- t MOD 3600      // lo que sobra
m <- resto DIV 60        // minutos
s <- resto MOD 60        // segundos
```

```text
 t      h   resto   m   s
 ----  ---  -----  ---  ---
 3725   1    125    2    5
```

Comprobación con la postcondición: 3600 + 120 + 5 = 3725.

## 3.2 Diagramas de flujo en ASCII

### 1. Concepto intuitivo

Un **diagrama de flujo** es un mapa de un algoritmo. Muestra con cajas y flechas por dónde puede avanzar la ejecución.

Sirve para ver de un vistazo los caminos posibles antes de escribirlos.

### 2. El fundamento

Los diagramas clásicos usan figuras. En ASCII usaremos estas convenciones:

- `( INICIO )`: principio o final.
- `[ proceso ]`: un cálculo o asignación.
- `/ dato /`: entrada o salida.
- `< pregunta ? >`: una decisión.
- Flechas `v`, `>`, `<`, `^`: el orden.

Reglas para un diagrama claro:

1. Hay un solo inicio.
2. Toda decisión tiene salidas etiquetadas (`si` y `no`).
3. Todo camino llega a un final.
4. Las flechas no deben dejar dudas.

Un diagrama de flujo es un **grafo dirigido**: cajas unidas por flechas. Los grafos se estudian en el Módulo 4.

Hay tres figuras de control fundamentales: **secuencia**, **selección** (decidir) y **repetición** (volver atrás). Casi cualquier algoritmo se arma combinándolas.

En pantallas pequeñas conviene dividir un diagrama grande en varios chicos.

### 3. Esquema visual

Las tres figuras de control:

```text
 Secuencia     Seleccion

   [ A ]         < c ? >--- no --> [ B ]
     |              |                |
     v             si                |
   [ B ]            v                |
                  [ A ] ------> union <

 Repeticion

     +-------> < c ? >---- no ----> sigue
     |            |
     |           si
     |            v
     +--------- [ A ]
```

Diagrama completo: decir el signo de un número.

```text
          ( INICIO )
              |
              v
          / leer n /
              |
              v
          < n > 0 ? >-- si --> / "positivo" /
              |                      |
              no                     |
              v                      |
          < n < 0 ? >-- si --> / "negativo"/
              |                      |
              no                     |
              v                      |
          / "cero" /                 |
              |                      |
              v                      |
           ( FIN ) <-----------------+
```

### 4. Pseudocódigo paso a paso

La traducción del diagrama es directa: cada rombo es un `SI`.

```pseudo
ALGORITMO Signo              // nombre
INICIO                       // empieza
  LEER n                     // dato
  SI n > 0 ENTONCES          // rombo 1
    ESCRIBIR "positivo"      // rama si
  SINO                       // rama no
    SI n < 0 ENTONCES        // rombo 2
      ESCRIBIR "negativo"    // rama si
    SINO                     // rama no
      ESCRIBIR "cero"        // lo que queda
    FIN SI                   // cierra 2
  FIN SI                     // cierra 1
FIN                          // termina
```

### 5. Traza de ejecución

Para probar un diagrama, recorre **cada camino** al menos una vez.

```text
  n    n > 0  n < 0  camino         salida
 ----  -----  -----  -------------  --------
   7     V      -    si             positivo
  -3     F      V    no, si         negativo
   0     F      F    no, no         cero
```

El guion indica que esa pregunta nunca se hizo. Con tres entradas se recorren los tres caminos.

### 6. Reto práctico

Dibuja el diagrama de un algoritmo que muestre el mayor de dos números `a` y `b`. ¿Qué ocurre si son iguales?

#### Solución

```text
        ( INICIO )
            |
            v
       / leer a, b /
            |
            v
       < a >= b ? >--- no --> [ m <- b ]
            |                     |
            si                    |
            v                     |
       [ m <- a ]                 |
            |                     |
            v                     |
       / mostrar m / <------------+
            |
            v
         ( FIN )
```

Si son iguales, la pregunta `a >= b` es verdadera y se muestra `a`. Como ambos valen lo mismo, el resultado es correcto.

Prueba con (5, 2), (2, 5) y (4, 4): las salidas son 5, 5 y 4.

## 3.3 Variables y asignación

### 1. Concepto intuitivo

Una variable es una caja con etiqueta. La etiqueta es el **nombre**; lo que hay dentro, el **valor**. El contenido puede cambiar, de ahí lo de "variable".

### 2. El fundamento

Una variable se describe con:

- **Nombre:** cómo la llamas.
- **Valor:** lo que guarda ahora.
- **Tipo:** qué clase de valores admite (3.4).
- **Alcance:** en qué parte del programa se puede usar.

La **asignación** `x <- expresión` ocurre en dos tiempos:

1. Se evalúa la expresión de la derecha.
2. El resultado se guarda en `x`.

El **estado** de un programa es el conjunto de valores de sus variables en un momento dado. Cada asignación transforma un estado en otro.

Con enteros, copiar una variable copia su valor. Después, ambas son independientes:

```text
 b <- a     copia el valor actual de a
 a <- 99    no cambia b
```

Con estructuras como las listas la situación puede ser distinta. Lo verás en 3.8.

**Inicializar** es dar el primer valor. Leer una variable sin inicializar es un error: según el lenguaje, falla o entrega basura.

Un **acumulador** guarda un total parcial. Un **contador** cuenta ocurrencias. Ambos deben inicializarse antes del bucle.

### 3. Esquema visual

```text
 nombre      memoria
           +--------+
 saldo --> |  100   |
           +--------+

 saldo <- saldo - 30

   1) lee:      100
   2) calcula:  100 - 30 = 70
   3) guarda:
           +--------+
 saldo --> |   70   |
           +--------+
```

### 4. Pseudocódigo paso a paso

```pseudo
ALGORITMO Alcancia           // nombre
INICIO                       // empieza
  saldo <- 100               // inicializa
  copia <- saldo             // copia valor
  saldo <- saldo - 30        // retiro
  saldo <- saldo + 50        // deposito
  movimientos <- 0           // contador
  movimientos <- movimientos + 1 // retiro
  movimientos <- movimientos + 1 // dep.
  ESCRIBIR saldo             // actual
  ESCRIBIR copia             // el de antes
FIN                          // termina
```

### 5. Traza de ejecución

```text
 linea                      saldo copia mov
 -------------------------  ----- ----- ---
 saldo <- 100                100    ?    ?
 copia <- saldo              100   100   ?
 saldo <- saldo - 30          70   100   ?
 saldo <- saldo + 50         120   100   ?
 movimientos <- 0            120   100   0
 movimientos <- mov. + 1     120   100   1
 movimientos <- mov. + 1     120   100   2
 salida: 120 y 100
```

`copia` conservó 100 aunque `saldo` cambió. Es una foto, no un enlace.

### 6. Reto práctico

Predice los valores finales sin ejecutar nada más que tu lápiz:

```pseudo
x <- 4          // inicio
y <- x * 2      // usa x
x <- y - 1      // usa y
y <- y + x      // usa ambos
z <- x          // copia
x <- 0          // reinicia
```

#### Solución

```text
 linea        x    y    z
 ----------  ---  ---  ---
 x <- 4       4    ?    ?
 y <- x * 2   4    8    ?
 x <- y - 1   7    8    ?
 y <- y + x   7   15    ?
 z <- x       7   15    7
 x <- 0       0   15    7
```

Finales: `x = 0`, `y = 15`, `z = 7`. La variable `y` no se recalcula sola cuando cambia `x`: solo cambia cuando se le asigna.

## 3.4 Tipos de datos y conversiones

### 1. Concepto intuitivo

No puedes sumar "tres manzanas" con la palabra "azul". El **tipo** de un dato dice qué es y qué se puede hacer con él.

El texto `"12"` y el número `12` se parecen en pantalla, pero se comportan de forma distinta.

### 2. El fundamento

Tipos básicos habituales:

- **Entero:** sin parte fraccionaria.
- **Real:** con decimales, casi siempre en coma flotante (1.14).
- **Booleano:** V o F.
- **Carácter** y **texto** (1.13).

Un tipo define un conjunto de valores (2.8) y las operaciones permitidas.

Los lenguajes difieren en dos ejes independientes:

- **Tipado estático:** los tipos se comprueban antes de ejecutar. **Dinámico:** se comprueban durante la ejecución.
- **Tipado más fuerte:** hace pocas conversiones automáticas. **Más débil:** convierte solo con facilidad. No es una frontera exacta.

**Convertir** cambia la representación:

- De entero a real: casi siempre segura, pero un entero enorme puede perder precisión.
- De real a entero: pierde la fracción. Truncar y redondear no son lo mismo.
- De texto a número: puede fallar. `"hola"` no es un número.

Muchos enteros tienen tamaño fijo y pueden **desbordarse** (1.10). Otros lenguajes usan enteros que crecen mientras haya memoria.

En nuestro pseudocódigo los enteros no se desbordan salvo que se indique.

`CODIGO(c)` devuelve el código numérico del carácter `c`.

### 3. Esquema visual

```text
 "12" + "3"  --> texto: se pegan  --> "123"
  12  +  3   --> numeros: se suman --> 15

 (en lenguajes que usan + para ambas cosas)

 Conversion de texto a entero:

 [ "507" ] --> [ analizar ] --> [ 507 ]
                    |
                    v
          error si hay otra cosa
```

### 4. Pseudocódigo paso a paso

Convertiremos un texto de dígitos en entero usando Horner (1.8) en base 10.

```pseudo
// devuelve: exito, valor
FUNCION TextoAEntero(s)         // texto
  SI LONGITUD(s) = 0 ENTONCES   // vacio?
    DEVOLVER FALSO, 0           // falla
  FIN SI                        // fin prueba
  v <- 0                        // acumulado
  // revisa cada caracter
  PARA i <- 0 HASTA LONGITUD(s) - 1 HACER
    c <- CODIGO(s[i])           // codigo
    SI c < 48 OR c > 57 ENTONCES // digito?
      DEVOLVER FALSO, 0         // no lo es
    FIN SI                      // fin prueba
    v <- v * 10 + (c - 48)      // Horner
  FIN PARA                      // siguiente
  DEVOLVER VERDADERO, v         // exito
FIN FUNCION                     // cierra
```

Los códigos de `"0"` a `"9"` son del 48 al 57. Restar 48 da el valor del dígito.

### 5. Traza de ejecución

`TextoAEntero("507")`:

```text
  i  s[i]  c   c - 48  calculo     v
 --- ----  --  ------  ---------  ----
  -    -   -      -    inicio       0
  0   "5"  53     5    0*10 + 5     5
  1   "0"  48     0    5*10 + 0    50
  2   "7"  55     7    50*10 + 7  507
 devuelve: V, 507
```

`TextoAEntero("4x")` procesa el 4 y, al ver `"x"` (código 120), devuelve F, 0. El cero acompaña al fallo, no es el resultado.

### 6. Reto práctico

Amplía la función para aceptar un signo `-` al principio. Prueba con `"-42"` y con `"-"`.

#### Solución

La idea es separar el signo y reutilizar la función anterior.

```pseudo
FUNCION EnteroConSigno(s)       // texto
  signo <- 1                    // positivo
  inicio <- 0                   // 1er digito
  SI LONGITUD(s) > 0 AND s[0] = "-" ENTONCES
    signo <- 0 - 1              // negativo
    inicio <- 1                 // salta "-"
  FIN SI                        // fin prueba
  resto <- ""                   // digitos
  // toma los digitos
  PARA i <- inicio HASTA LONGITUD(s) - 1 HACER
    resto <- UNIR(resto, s[i])  // copia
  FIN PARA                      // siguiente
  ok, v <- TextoAEntero(resto)  // convierte
  DEVOLVER ok, signo * v        // aplica
FIN FUNCION                     // cierra
```

Supone cortocircuito (1.7) en la primera condición.

```text
 entrada  signo  resto  resultado
 -------  -----  -----  ---------
 "-42"     -1    "42"   V, -42
 "-"       -1    ""     F, 0
 "15"       1    "15"   V, 15
```

El caso `"-"` funciona solo porque la función original rechaza el texto vacío.

## 3.5 Constantes y buenos nombres

### 1. Concepto intuitivo

Si ves `total <- x * 119 DIV 100`, ¿qué es 119? Quien lo escribió quizá lo sabía. Dentro de seis meses, nadie.

Un **nombre** explica la intención. Una **constante** es un nombre para un valor que no debe cambiar.

### 2. El fundamento

Una constante recibe valor una sola vez. Si el programa intenta cambiarla, es un error.

Se escribe en mayúsculas por costumbre:

```pseudo
CONSTANTE IVA <- 19   // porcentaje
```

Un **número mágico** es un valor escrito suelto sin explicación. Tiene dos problemas:

- No se entiende qué significa.
- Si cambia, hay que buscar todas sus copias. Es fácil olvidar una.

Es el principio **DRY** (no te repitas): cada dato importante debe tener un lugar único.

Reglas para nombrar:

- Di **qué es**, no solo su tipo: `precio_neto`, no `n1`.
- Los booleanos suenan a pregunta: `esta_activo`, `tiene_saldo`.
- Las funciones usan verbos: `CalcularTotal`.
- Incluye la unidad si hay duda: `espera_ms`, `precio_centavos`.
- Los nombres cortos como `i` son aceptables en bucles breves.

El dinero se guarda como entero en la unidad mínima (1.14). La tasa de este ejemplo es solo ilustrativa: la real depende del país y puede cambiar.

### 3. Esquema visual

```text
 Con numeros magicos       Con constante

  a <- x * 19 DIV 100        IVA = 19
  b <- y * 19 DIV 100          |
  c <- z * 19 DIV 100       +--+--+--+
        ^                   v     v  v
   hay que cambiar         usa   usa usa
   tres sitios          cambia en un sitio
```

### 4. Pseudocódigo paso a paso

```pseudo
CONSTANTE IVA <- 19            // porcentaje
CONSTANTE CIEN <- 100          // base %

FUNCION CalcularTotal(neto_ctv) // centavos
  // calcula el impuesto
  impuesto_ctv <- neto_ctv * IVA DIV CIEN
  // suma el impuesto
  total_ctv <- neto_ctv + impuesto_ctv
  DEVOLVER total_ctv           // entrega
FIN FUNCION                    // cierra
// primero impuesto, luego se suma
```

Se multiplica antes de dividir. Si primero se hiciera `neto_ctv DIV CIEN`, se perderían los centavos. `DIV` descarta la fracción final: una aplicación real debe seguir la regla de redondeo que corresponda.

### 5. Traza de ejecución

```text
 neto_ctv  neto*IVA  impuesto  total_ctv
 --------  --------  --------  ---------
   2500      47500      475       2975
    199       3781       37        236
```

Orden contrario, con 199:

```text
 199 DIV 100 = 1
 1 * 19      = 19     (se esperaba 37)
```

El orden de las operaciones cambió casi a la mitad el impuesto calculado.

### 6. Reto práctico

Mejora este fragmento con nombres y constantes. `r` representa los minutos de `d` días.

```pseudo
r <- d * 24 * 60    // calculo oscuro
```

#### Solución

```pseudo
CONSTANTE HORAS_POR_DIA <- 24      // dia
CONSTANTE MINUTOS_POR_HORA <- 60   // hora
horas <- dias * HORAS_POR_DIA      // paso 1
minutos <- horas * MINUTOS_POR_HORA // 2
```

```text
 dias  horas  minutos
 ----  -----  -------
   1     24     1440
   3     72     4320
```

Ahora el código explica sus propias unidades. No hace falta un comentario para saber que `1440` son los minutos de un día.

## 3.6 Expresiones y precedencia

### 1. Concepto intuitivo

Una **expresión** es una combinación de valores y operadores que produce un resultado. Como en la escuela, hay un orden: primero unas operaciones y luego otras.

### 2. El fundamento

Orden de nuestro pseudocódigo, de mayor a menor:

1. Paréntesis.
2. Signo negativo.
3. `*`, `DIV`, `MOD`.
4. `+`, `-`.
5. Comparaciones.
6. `NOT`.
7. `AND`.
8. `OR`.

Entre operadores aritméticos del mismo nivel se avanza de **izquierda a derecha**. `20 - 8 - 2` vale 10, no 14.

Como las comparaciones van antes que `NOT`, la expresión `NOT x = 3` significa `NOT (x = 3)`.

Cada lenguaje tiene su propia tabla. Ante la duda, usa paréntesis. No cuestan nada y evitan errores.

Una expresión se puede dibujar como un **árbol**. Las hojas son valores y los nodos son operadores. En el Módulo 6 verás que así la entiende un compilador.

Ejemplo clásico: un año es **bisiesto** en el calendario gregoriano si es múltiplo de 4 y no de 100, o si es múltiplo de 400.

### 3. Esquema visual

Árbol de `2 + 3 * 4`:

```text
        (+)
       /   \
      2    (*)
          /   \
         3     4

 1) 3 * 4 = 12
 2) 2 + 12 = 14
```

La regla del año bisiesto:

```text
                   OR
                 /    \
              AND      a MOD 400 = 0
            /     \
 a MOD 4 = 0      a MOD 100 <> 0
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION EsBisiesto(a)          // anio > 0
  m4 <- a MOD 4 = 0            // de 4?
  m100 <- a MOD 100 = 0        // de 100?
  m400 <- a MOD 400 = 0        // de 400?
  r <- (m4 AND NOT m100) OR m400 // regla
  DEVOLVER r                   // respuesta
FIN FUNCION                    // cierra
```

Dar nombre a cada parte convierte una expresión difícil en tres preguntas sencillas.

### 5. Traza de ejecución

```text
  a     m4  m100  m400  m4 y no m100   r
 -----  --  ----  ----  ------------  ---
 2024   V    F     F         V         V
 1900   V    V     F         F         F
 2000   V    V     V         F         V
 2025   F    F     F         F         F
```

Los cuatro casos cubren todos los caminos de la regla. 1900 y 2000 son los que descubren las implementaciones incompletas.

### 6. Reto práctico

Evalúa paso a paso: (a) `2 + 3 * 4 DIV 5 - 1`; (b) `(7 MOD 3) * 2 = 2 AND NOT 5 < 3`.

#### Solución

(a) `*` y `DIV` tienen el mismo nivel: de izquierda a derecha.

```text
 2 + 3 * 4 DIV 5 - 1
 2 + 12 DIV 5 - 1
 2 + 2 - 1
 4 - 1
 3
```

(b) Aritmética, comparaciones y después lógica:

```text
 (7 MOD 3) * 2 = 2 AND NOT 5 < 3
 1 * 2 = 2       AND NOT 5 < 3
 2 = 2           AND NOT 5 < 3
 V               AND NOT F
 V               AND V
 V
```

## 3.7 Memoria: la pila (Stack)

### 1. Concepto intuitivo

Imagina una pila de platos. Pones un plato encima y, para sacar uno, tomas el de arriba. El último en llegar es el primero en salir.

La memoria usa esa idea para llevar la cuenta de las funciones que se están ejecutando.

### 2. El fundamento

La **pila de llamadas** es una zona de memoria que sigue el orden **LIFO** (último en entrar, primero en salir).

Cada llamada a una función crea un **marco** (en inglés, *frame*). El marco guarda:

- Los parámetros.
- Las variables locales.
- El punto al que se debe regresar.

Al terminar la función, su marco se elimina y se continúa donde estaba quien llamó.

El **alcance** de una variable local es su función. Dos funciones pueden tener una `x` cada una sin mezclarse.

La pila tiene tamaño limitado. Demasiadas llamadas anidadas la agotan: es un **desbordamiento de pila** (*stack overflow*).

Este es un **modelo conceptual**. Los compiladores reales pueden guardar variables en registros u optimizar marcos. El comportamiento observable se mantiene.

La gestión es automática y muy rápida: crear o quitar un marco suele consistir en mover un puntero.

### 3. Esquema visual

Mientras se ejecuta `Cuadrado`, llamada por `SumaCuadrados`:

```text
          cima (lo mas nuevo)
      +------------------------+
      | Cuadrado    n = 3      |
      +------------------------+
      | SumaCuadr.  a = 3      |
      |             b = 4      |
      +------------------------+
      | Principal   r = ?      |
      +------------------------+
          base (lo mas viejo)
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Cuadrado(n)          // hoja
  c <- n * n                 // local
  DEVOLVER c                 // regresa
FIN FUNCION                  // cierra

FUNCION SumaCuadrados(a, b)  // media
  x <- Cuadrado(a)           // llamada 1
  y <- Cuadrado(b)           // llamada 2
  DEVOLVER x + y             // regresa
FIN FUNCION                  // cierra

ALGORITMO Principal          // inicio
INICIO                       // empieza
  r <- SumaCuadrados(3, 4)   // llama
  ESCRIBIR r                 // muestra
FIN                          // termina
```

### 5. Traza de ejecución

La pila se escribe con la base a la izquierda y la cima a la derecha. `P` es Principal, `S` es SumaCuadrados y `C` es Cuadrado.

```text
 evento              pila        valor
 ------------------  ----------  --------
 empieza             P           r = ?
 llama S(3,4)        P S         a=3 b=4
 llama C(3)          P S C       n=3 c=9
 regresa C           P S         x = 9
 llama C(4)          P S C       n=4 c=16
 regresa C           P S         y = 16
 regresa S           P           r = 25
 salida: 25
```

El marco de `C(3)` desaparece antes de crear el de `C(4)`. La pila nunca pasa de 3 marcos.

### 6. Reto práctico

Con `F(x)` que devuelve `x + 1` y `G(x)` que devuelve `F(x * 2) * 3`, evalúa `G(F(2))`. Anota la profundidad máxima de la pila contando a Principal.

#### Solución

Primero se evalúa el argumento `F(2)`. Solo después se llama a `G`.

```text
 evento            pila    valor
 ----------------  ------  --------
 llama F(2)        P F     da 3
 regresa           P       argum. 3
 llama G(3)        P G     x = 3
 llama F(6)        P G F   da 7
 regresa           P G     7 * 3
 regresa           P       21
```

El resultado es **21** y la profundidad máxima es **3** (`P G F`). Las llamadas `F(2)` y `G` nunca están a la vez en la pila.

## 3.8 Memoria: el montículo (Heap)

### 1. Concepto intuitivo

La pila es como los platos: ordenada y automática. El **heap** es como una bodega: puedes pedir un espacio del tamaño que quieras y se queda ahí mientras lo necesites.

Para encontrar tu caja guardas un papelito con su ubicación. Ese papelito es una **referencia**.

### 2. El fundamento

El **heap** (montículo) es una zona para datos creados durante la ejecución, cuyo tamaño o duración no se ajusta bien al orden de la pila. No tiene que ver con la estructura "montículo" de 4.13.

Una **referencia** o **puntero** es un valor que indica dónde está un dato. `NULO` significa "no apunta a nada".

Desde ahora, en nuestro pseudocódigo **las listas viven en el heap** y una variable de lista guarda una referencia. Por eso:

```pseudo
b <- a      // copia la referencia
```

Ahora `a` y `b` son **alias**: dos nombres para la misma lista. Un cambio hecho con uno se ve con el otro.

- **Copia superficial:** crea una lista nueva, pero los elementos que sean referencias se comparten.
- **Copia profunda:** copia también lo que está dentro, a todos los niveles.

Hay lenguajes con gestión manual (se pide y se libera) y otros con gestión automática. Problemas típicos:

- **Fuga:** memoria que ya no sirve pero no se libera.
- **Puntero colgante:** apunta a memoria ya liberada.
- **Doble liberación:** liberar dos veces lo mismo.

El **recolector de basura** libera objetos inalcanzables. Dos técnicas comunes son **contar referencias** (por sí sola no resuelve ciclos) y **rastrear** desde las raíces. Aun así puede haber fugas si conservas referencias innecesarias.

El detalle exacto de qué va en pila o heap depende del lenguaje.

### 3. Esquema visual

```text
      PILA                  HEAP
 +-------------+
 | a  [ *------+-----> +----+----+----+
 +-------------+  +--> | 10 | 20 | 30 |
 | b  [ *------+--+    +----+----+----+
 +-------------+
 | c  [ *------+-----> +----+----+----+
 +-------------+       | 10 | 20 | 30 |
                       +----+----+----+

 a y b: alias.   c: copia independiente.
```

Un objeto inalcanzable:

```text
 d [ NULO ]       +----+   nadie lo apunta
                  | 5  |   -> es basura
                  +----+
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Copiar(lista)          // copia
  nueva <- []                  // en heap
  // recorre el original
  PARA i <- 0 HASTA LONGITUD(lista) - 1 HACER
    AGREGAR(nueva, lista[i])   // elemento
  FIN PARA                     // siguiente
  DEVOLVER nueva               // referencia
FIN FUNCION                    // cierra

a <- [10, 20, 30]              // objeto 1
b <- a                         // alias
c <- Copiar(a)                 // objeto 2
b[0] <- 99                     // cambia 1
c[1] <- 77                     // cambia 2
ESCRIBIR a, b, c               // compara
```

`Copiar` basta aquí porque los elementos son enteros.

### 5. Traza de ejecución

```text
 linea           a           b     c
 --------------  ----------  ----  ----------
 a <- [...]      [10,20,30]   -         -
 b <- a          [10,20,30]  =a         -
 c <- Copiar(a)  [10,20,30]  =a    [10,20,30]
 b[0] <- 99      [99,20,30]  =a    [10,20,30]
 c[1] <- 77      [99,20,30]  =a    [10,77,30]
```

`=a` significa "apunta al mismo objeto que `a`". Cambiar `b[0]` modificó `a`; cambiar `c[1]` no afectó a nadie más.

### 6. Reto práctico

Con `m <- [[1, 2], [3]]` y `n <- Copiar(m)`, se ejecuta `n[0][0] <- 50` y luego `n[1] <- [8]`. ¿Cuánto valen `m` y `n`?

#### Solución

`Copiar` es superficial: `n` es una lista nueva, pero `n[0]` y `m[0]` apuntan a la misma lista interior.

```text
 m --> [ * , * ]
         |   |
         v   v
      [1,2] [3]
         ^   ^
         |   |
 n --> [ * , * ]
```

- `n[0][0] <- 50` modifica la lista **compartida**.
- `n[1] <- [8]` cambia solo la referencia guardada en `n`.

```text
 m = [[50, 2], [3]]
 n = [[50, 2], [8]]
```

La distinción clave es **mutar un objeto** frente a **cambiar a qué apunta una referencia**.

## 3.9 Condicionales

### 1. Concepto intuitivo

Un condicional es una bifurcación en el camino. Según la respuesta a una pregunta, el programa toma una ruta u otra.

### 2. El fundamento

- **Simple:** hace algo solo si la condición es V.
- **Doble:** elige entre dos caminos.
- **Múltiple:** elige entre varios con `SINO SI`.

En una cadena `SI ... SINO SI ...` las condiciones se prueban en orden. Se ejecuta **solo la primera** que sea verdadera.

Por eso el orden importa. Si preguntas primero `n >= 60`, un 95 entra ahí y nunca llega a `n >= 90`.

Buenos condicionales cubren **todos** los casos (el conjunto completo) y, si es posible, sin solaparse. Forman una **partición** de las entradas.

`SEGUN` elige comparando un mismo valor con varias opciones:

```pseudo
SEGUN dia HACER           // compara dia
  CASO 6, 7:              // fin de semana
    ESCRIBIR "Libre"      // accion
  OTRO:                   // resto
    ESCRIBIR "Clases"     // accion
FIN SEGUN                 // cierra
```

Una **cláusula de guarda** atiende primero los casos inválidos y sale. Así el camino normal queda sin anidar.

### 3. Esquema visual

Los rangos de calificación parten la recta:

```text
  0        60     70     80     90     100
  |---------|------|------|------|------|
  |    F    |   D  |   C  |   B  |   A  |
```

Anidado contra guardas:

```text
 Anidado:                 Con guardas:

 si valido                si no valido: sale
    si activo             si no activo: sale
       si saldo           si no saldo:  sale
          pagar           pagar
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Letra(n)                // nota
  SI n < 0 OR n > 100 ENTONCES  // guarda
    DEVOLVER "invalida"         // sale
  FIN SI                        // fin guarda
  SI n >= 90 ENTONCES           // mas alto
    DEVOLVER "A"                // rango A
  SINO SI n >= 80 ENTONCES      // ya < 90
    DEVOLVER "B"                // rango B
  SINO SI n >= 70 ENTONCES      // ya < 80
    DEVOLVER "C"                // rango C
  SINO SI n >= 60 ENTONCES      // ya < 70
    DEVOLVER "D"                // rango D
  SINO                          // ya < 60
    DEVOLVER "F"                // rango F
  FIN SI                        // cierra
FIN FUNCION                     // cierra
```

No hace falta escribir `n >= 80 AND n < 90`. Si se llega a esa pregunta, ya se sabe que `n < 90`.

### 5. Traza de ejecución

```text
  n    guarda >=90 >=80 >=70 >=60  da
 ----  ------ ---- ---- ---- ----  --------
  95     F     V    -    -    -    A
  80     F     F    V    -    -    B
  59     F     F    F    F    F    F
 101     V     -    -    -    -    invalida
```

El guion marca preguntas que no se evaluaron. El 80 prueba un límite exacto: pertenece a B.

### 6. Reto práctico

El envío es gratis para compras de 5000 centavos o más. Si no, cuesta 800, o 1500 si el destino es lejano. Un monto negativo es inválido (devuelve -1). Escríbelo con guardas.

#### Solución

```pseudo
FUNCION Envio(monto, lejano)   // centavos
  SI monto < 0 ENTONCES        // guarda 1
    DEVOLVER -1                // invalido
  FIN SI                       // fin guarda
  SI monto >= 5000 ENTONCES    // guarda 2
    DEVOLVER 0                 // gratis
  FIN SI                       // fin guarda
  SI lejano ENTONCES           // destino
    DEVOLVER 1500              // tarifa alta
  FIN SI                       // fin prueba
  DEVOLVER 800                 // normal
FIN FUNCION                    // cierra
```

```text
 monto  lejano  resultado
 -----  ------  ---------
   -1     F        -1
 5000     V         0
 4999     V      1500
 4999     F       800
```

La pareja 4999 / 5000 comprueba el límite. Ese par de pruebas detecta un `>` escrito donde iba `>=`.

## 3.10 Bucles

### 1. Concepto intuitivo

Un **bucle** repite instrucciones. En lugar de escribir cien veces "suma el siguiente", lo escribes una vez y dices cuántas veces o hasta cuándo.

### 2. El fundamento

Tres formas:

- `MIENTRAS`: pregunta **antes** de cada vuelta. Puede dar cero vueltas.
- `REPETIR ... HASTA`: pregunta **después**. Da al menos una vuelta y se detiene cuando la condición es V.
- `PARA`: recorre un rango conocido. Si el inicio supera al final, no da vueltas.

Todo bucle tiene cuatro piezas:

1. **Inicio:** preparar variables.
2. **Condición:** cuándo seguir o parar.
3. **Cuerpo:** el trabajo.
4. **Avance:** acercarse al final.

Sin avance, aparece un **bucle infinito**.

Dos patrones básicos: el **contador** suma 1; el **acumulador** combina cada valor con un total. El acumulador de una suma empieza en 0 y el de un producto en 1.

El **error de límite** (*off-by-one*) es dar una vuelta de más o de menos. Del índice `a` al `b`, ambos incluidos, hay `b - a + 1` elementos.

Ejemplo: una cerca de 10 metros con un poste cada metro necesita 11 postes.

### 3. Esquema visual

```text
 MIENTRAS              REPETIR

 +-> < c ? > no -+     +-> [ cuerpo ]
 |       |       |     |        |
 |      si       |     |        v
 |       v       |     |     < c ? > si -+
 +--[ cuerpo ]   |     |        |        |
                 v     +--- no -+        v
               sigue                   sigue
```

Los índices de una lista de 5 elementos:

```text
 indice:    0     1     2     3     4
          +-----+-----+-----+-----+-----+
          |     |     |     |     |     |
          +-----+-----+-----+-----+-----+
          ^                       ^
       primero              LONGITUD - 1
```

### 4. Pseudocódigo paso a paso

La suma de 1 hasta `n`, de tres maneras. Supone `n >= 1`.

```pseudo
// forma 1: MIENTRAS
s <- 0                   // acumulador
i <- 1                   // inicio
MIENTRAS i <= n HACER    // condicion
  s <- s + i             // cuerpo
  i <- i + 1             // avance
FIN MIENTRAS             // repite

// forma 2: REPETIR
s <- 0                   // acumulador
i <- 1                   // inicio
REPETIR                  // entra siempre
  s <- s + i             // cuerpo
  i <- i + 1             // avance
HASTA i > n              // para si V

// forma 3: PARA
s <- 0                   // acumulador
PARA i <- 1 HASTA n HACER // rango
  s <- s + i             // cuerpo
FIN PARA                 // avance solo
```

Para `n = 0`, las formas 1 y 3 dan 0. La forma 2 daría 1, porque ejecuta el cuerpo antes de preguntar. Por eso exigimos `n >= 1`.

### 5. Traza de ejecución

Forma 1 con `n = 4`:

```text
 prueba i<=n   s antes  s despues  i nueva
 -----------   -------  ---------  -------
 1 <= 4  V        0         1         2
 2 <= 4  V        1         3         3
 3 <= 4  V        3         6         4
 4 <= 4  V        6        10         5
 5 <= 4  F       sale con s = 10
```

La condición se evaluó 5 veces y el cuerpo, 4. Siempre hay una prueba extra: la que decide salir.

Fórmula para comprobar: `n * (n + 1) DIV 2 = 10`.

### 6. Reto práctico

Cuenta cuántos dígitos tiene un entero `n >= 0`. El 0 tiene 1 dígito. ¿Qué bucle conviene?

#### Solución

Conviene `REPETIR`, porque todo número tiene al menos un dígito.

```pseudo
FUNCION ContarDigitos(n)   // n >= 0
  c <- 0                   // contador
  REPETIR                  // al menos 1
    n <- n DIV 10          // quita digito
    c <- c + 1             // cuenta
  HASTA n = 0              // sin digitos
  DEVOLVER c               // resultado
FIN FUNCION                // cierra
```

Traza con 5072:

```text
 vuelta  n despues  c   n = 0?
 ------  ---------  --  ------
   1        507     1     F
   2         50     2     F
   3          5     3     F
   4          0     4     V
```

Devuelve 4. Con `n = 0` da una vuelta y devuelve 1. Un `MIENTRAS n > 0` habría devuelto 0, que es incorrecto.

## 3.11 Invariantes de bucle

### 1. Concepto intuitivo

¿Cómo sabes que un bucle está bien si no puedes probar todas las entradas? Busca una **promesa que no se rompe**: algo cierto antes y después de cada vuelta.

Es como una balanza equilibrada: puedes mover pesas, siempre que ambos platos sigan iguales.

### 2. El fundamento

Un **invariante** es una afirmación sobre las variables. Para demostrar que un bucle es correcto:

1. **Inicio:** es cierto antes de la primera vuelta.
2. **Conservación:** si era cierto antes de una vuelta, sigue cierto después.
3. **Final:** al salir, el invariante junto con la condición de salida da el resultado buscado.

Es una forma de **inducción matemática**.

Eso demuestra la **corrección parcial**: si termina, acierta. Para la corrección total falta demostrar que **termina**. Se usa una **variante**: un entero que nunca es negativo y disminuye en cada vuelta.

Ejemplo: **potencia rápida**. Calcula `x^n` mirando los bits de `n`. Mantiene este invariante:

```text
 r * b^e = x^n
```

- Si `e` es impar: `b^e = b * b^(e-1)`. Un factor `b` pasa a `r`.
- Con `e` par: `b^e = (b*b)^(e DIV 2)`.

El código hace ambas cosas: pasa el factor si es impar y luego eleva `b` al cuadrado dividiendo `e` entre 2.

La variante es `e`. Disminuye en cada vuelta hasta 0.

### 3. Esquema visual

```text
        [ preparar ]   invariante: cierto
             |
             v
    +--> < seguir ? > --- no --+
    |        |                 |
    |       si                 v
    |        v          invariante +
    |   [ una vuelta ]  condicion de salida
    |        |                 |
    +--------+                 v
     sigue cierto         resultado
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Potencia(x, n)        // n >= 0
  r <- 1                      // acumulado
  b <- x                      // base
  e <- n                      // exponente
  // invariante: r * b^e = x^n
  MIENTRAS e > 0 HACER        // quedan bits
    SI e MOD 2 = 1 ENTONCES   // bit en 1?
      r <- r * b              // pasa factor
    FIN SI                    // fin prueba
    b <- b * b                // cuadrado
    e <- e DIV 2              // quita bit
  FIN MIENTRAS                // repite
  DEVOLVER r                  // e = 0
FIN FUNCION                   // cierra
```

Al salir, `e = 0`, así que `b^e = 1` y el invariante dice `r = x^n`.

### 5. Traza de ejecución

`Potencia(3, 13)`. En binario, 13 es `1101`.

```text
 vuelta  e   impar?  r nuevo   b nuevo  e
 ------  --  ------  -------  --------  --
   -     -     -           1         3  13
   1     13    si          3         9   6
   2      6    no          3        81   3
   3      3    si        243      6561   1
   4      1    si    1594323  43046721   0
 devuelve: 1594323
```

Verifiquemos el invariante tras la vuelta 2: `r = 3`, `b = 81`, `e = 3`.

```text
 3 * 81^3 = 3 * 3^12 = 3^13
```

Se hicieron 4 vueltas. Multiplicar de uno en uno habría necesitado 13.

### 6. Reto práctico

Esta división por restas supone `a >= 0` y `b > 0`. Encuentra su invariante y su variante, y prueba con 17 y 5.

```pseudo
q <- 0                 // cociente
r <- a                 // resto
MIENTRAS r >= b HACER  // cabe b?
  r <- r - b           // quita un b
  q <- q + 1           // lo cuenta
FIN MIENTRAS           // repite
```

#### Solución

**Invariante:** `a = q * b + r`, con `r >= 0`.

- Inicio: `a = 0 * b + a`.
- Conservación: `(q+1)*b + (r-b)` es igual a `q*b + r`. Y como `r >= b`, el nuevo resto no es negativo.
- Final: además `r < b`. Eso es justo la definición de cociente y resto.

**Variante:** `r`. Baja `b > 0` en cada vuelta y no se hace negativa.

```text
  q    r    q*5 + r
 ---  ----  -------
  0    17      17
  1    12      17
  2     7      17
  3     2      17
```

Resultado: cociente 3 y resto 2.

## 3.12 Subprogramas

### 1. Concepto intuitivo

Un **subprograma** es una tarea con nombre que puedes reutilizar. Como pedir un café: no explicas cómo moler el grano cada vez.

La pregunta delicada es: cuando entregas un dato a un subprograma, ¿le das una fotocopia o el original?

### 2. El fundamento

- Una **función** devuelve un valor.
- Un **procedimiento** realiza una acción sin devolver valor.

Formas de pasar argumentos:

- **Por valor:** el parámetro recibe una copia. Cambiarlo no afecta al original.
- **Por referencia:** el parámetro es otro nombre para la variable original. Lo escribiremos con `REF`.

Con las listas pasa algo intermedio, que muchos lenguajes usan para objetos: se pasa **por valor una referencia**. El subprograma puede **mutar** la lista compartida, pero si reasigna el parámetro, la variable de fuera no cambia.

Buen diseño:

- Una función debe hacer **una** cosa.
- Pocos parámetros y bien nombrados.
- Preferir devolver un resultado antes que modificar datos ajenos.
- Documentar cualquier modificación.

Dividir en subprogramas es la **descomposición** de 1.3 llevada al código. Además permite probar cada parte por separado.

### 3. Esquema visual

```text
 Por valor              Por referencia

 n [ 5 ]                n [ 5 ] <----+
     | copia                         |
     v                               |
 x [ 5 ] se cambia      x [ otro nombre ]
 n sigue en 5           cambiar x cambia n

 Referencia por valor (listas)

 lista [ * ]----+
                v
              [ 1, 2, 3 ]
                ^
 p     [ * ]----+   mutar: se ve fuera
                    reasignar p: no
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION CambiarCopia(x)        // valor
  x <- x + 100                 // solo local
FIN FUNCION                    // cierra

FUNCION CambiarRef(REF x)      // referencia
  x <- x + 100                 // original
FIN FUNCION                    // cierra

FUNCION Mutar(p)               // lista
  p[0] <- 99                   // se ve fuera
  p <- [7, 7]                  // solo local
  p[1] <- 0                    // en la local
FIN FUNCION                    // cierra

n <- 5                         // entero
CambiarCopia(n)                // no afecta
CambiarRef(n)                  // si afecta
lista <- [1, 2, 3]             // lista
Mutar(lista)                   // llamada
ESCRIBIR n, lista              // resultado
```

### 5. Traza de ejecución

```text
 evento              n    lista     p
 ------------------  ---  --------  -------
 n <- 5                5     -         -
 CambiarCopia(n)       5     -         -
 CambiarRef(n)       105     -         -
 lista <- [1,2,3]    105  [1,2,3]      -
 entra en Mutar      105  [1,2,3]   =lista
 p[0] <- 99          105  [99,2,3]  =lista
 p <- [7, 7]         105  [99,2,3]  [7,7]
 p[1] <- 0           105  [99,2,3]  [7,0]
 salida: 105 y [99,2,3]
```

Después de reasignar `p`, ya no está conectada con `lista`. La lista `[7, 0]` queda como basura al terminar la función.

### 6. Reto práctico

Escribe `Intercambiar(REF a, REF b)` y úsalo para ordenar dos números de menor a mayor. ¿Por qué no funciona sin `REF`?

#### Solución

```pseudo
FUNCION Intercambiar(REF a, REF b) // dos
  aux <- a                     // salva a
  a <- b                       // mueve b
  b <- aux                     // repone a
FIN FUNCION                    // cierra

x <- 8                         // primero
y <- 3                         // segundo
SI x > y ENTONCES              // mal orden?
  Intercambiar(x, y)           // arregla
FIN SI                         // fin prueba
```

```text
 momento      x    y
 ----------  ---  ---
 antes        8    3
 despues      3    8
```

Sin `REF`, la función intercambiaría solo sus copias locales. Al regresar, `x` seguiría en 8 e `y` en 3.

## 3.13 Recursividad paso a paso

### 1. Concepto intuitivo

Unas muñecas rusas: abres una y dentro hay otra igual pero más pequeña, hasta llegar a una que no se abre.

Una función **recursiva** se llama a sí misma para resolver una versión más pequeña del mismo problema.

### 2. El fundamento

Toda recursión correcta tiene:

- **Caso base:** se resuelve directamente, sin más llamadas.
- **Caso recursivo:** se reduce el problema y se llama de nuevo.
- **Progreso:** cada llamada se acerca al caso base.

El factorial se define de forma recursiva:

```text
 0! = 1
 n! = n * (n - 1)!     si n > 0
```

¿Por qué es válido confiar en la llamada interior? Por **inducción**:

1. El caso base es correcto.
2. Si la llamada con `n - 1` es correcta, entonces `n *` ese resultado es correcto.

Cada llamada crea su propio **marco** en la pila (3.7), con su propia `n`. Hay dos fases: la **bajada**, que apila llamadas, y la **subida**, que devuelve resultados.

Sin caso base, o sin progreso, las llamadas no paran y la pila se desborda.

La recursión es natural cuando los datos son recursivos, como los árboles (4.11).

### 3. Esquema visual

```text
 Bajada (apilar)        Subida (resolver)

 F(4) = 4 * F(3)        F(4) = 4 * 6 = 24
   |                      ^
   v                      |
 F(3) = 3 * F(2)        F(3) = 3 * 2 = 6
   |                      ^
   v                      |
 F(2) = 2 * F(1)        F(2) = 2 * 1 = 2
   |                      ^
   v                      |
 F(1) = 1 * F(0)        F(1) = 1 * 1 = 1
   |                      ^
   v                      |
 F(0) = 1  ---------------+
       caso base
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Factorial(n)           // n >= 0
  SI n = 0 ENTONCES            // caso base
    DEVOLVER 1                 // 0! = 1
  FIN SI                       // fin base
  previo <- Factorial(n - 1)   // reduce
  DEVOLVER n * previo          // combina
FIN FUNCION                    // cierra
```

La precondición `n >= 0` es esencial. Con `n = -1` nunca se llegaría a 0.

### 5. Traza de ejecución

`Factorial(4)`. La pila muestra el valor de `n` de cada marco activo.

```text
 evento         pila (base -> cima)
 -------------  -------------------
 llama F(4)     4
 llama F(3)     4 3
 llama F(2)     4 3 2
 llama F(1)     4 3 2 1
 llama F(0)     4 3 2 1 0
 F(0) da 1      4 3 2 1
 F(1) da 1      4 3 2
 F(2) da 2      4 3
 F(3) da 6      4
 F(4) da 24     (vacia)
```

La pila llega a 5 marcos: para `n`, hacen falta `n + 1`.

### 6. Reto práctico

Escribe una función recursiva que sume los dígitos de `n >= 0`. Trázala con 507.

#### Solución

- **Base:** si `n < 10`, la suma es `n`.
- **Paso:** último dígito más la suma del resto.

```pseudo
FUNCION SumaDigitos(n)         // n >= 0
  SI n < 10 ENTONCES           // un digito
    DEVOLVER n                 // caso base
  FIN SI                       // fin base
  ultimo <- n MOD 10           // el final
  resto <- n DIV 10            // lo demas
  // suma y vuelve a llamar
  DEVOLVER ultimo + SumaDigitos(resto)
FIN FUNCION                    // cierra
// la ultima linea suma y recurre
```

```text
 llamada    ultimo  resto  devuelve
 ---------  ------  -----  -----------
 S(507)       7      50    7 + 5 = 12
 S(50)        0       5    0 + 5 = 5
 S(5)         -       -    5 (base)
```

El progreso está garantizado: `n DIV 10` es menor que `n` cuando `n >= 10`.

## 3.14 Iteración contra recursividad

### 1. Concepto intuitivo

Para subir una escalera puedes contar peldaños uno a uno (**iterar**) o decir "subir 10 es subir 1 y luego subir 9" (**recurrir**). Ambas llegan arriba, con costos distintos.

### 2. El fundamento

- La **iteración** usa bucles y variables que se actualizan.
- La **recursión** usa llamadas y la pila.

Todo algoritmo recursivo se puede convertir en iterativo, a veces usando una pila propia. También al revés.

La sucesión de **Fibonacci**:

```text
 F(0) = 0     F(1) = 1
 F(n) = F(n-1) + F(n-2)
```

La traducción directa es muy clara, pero repite trabajo. Para calcular `F(5)` se calcula `F(2)` tres veces. El número de llamadas crece de forma **exponencial**.

La versión iterativa recuerda solo los dos últimos valores y avanza `n` pasos.

La culpa no es de la recursión en sí, sino de recalcular. La **memorización** guarda resultados ya obtenidos y elimina las repeticiones.

Una **recursión de cola** es la que no hace nada después de la llamada. Algunos lenguajes la optimizan para no apilar, pero muchos no: no des por hecho que ocurre.

Criterio práctico: recursión para estructuras ramificadas; bucle para recorridos lineales largos.

### 3. Esquema visual

Árbol de llamadas de `Fib(5)`:

```text
                    F5
               /          \
            F4              F3
          /    \           /  \
        F3      F2       F2    F1
       /  \    /  \     /  \
     F2   F1  F1  F0   F1  F0
    /  \
   F1  F0
```

Son 15 llamadas para obtener el número 5.

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION FibRec(n)             // directa
  SI n <= 1 ENTONCES          // bases
    DEVOLVER n                // 0 o 1
  FIN SI                      // fin base
  // dos llamadas recursivas
  DEVOLVER FibRec(n-1) + FibRec(n-2)
FIN FUNCION                   // cierra
// la linea anterior hace dos llamadas

FUNCION FibIt(n)              // con bucle
  a <- 0                      // F(0)
  b <- 1                      // F(1)
  PARA i <- 1 HASTA n HACER   // n pasos
    sig <- a + b              // siguiente
    a <- b                    // avanza a
    b <- sig                  // avanza b
  FIN PARA                    // otro paso
  DEVOLVER a                  // es F(n)
FIN FUNCION                   // cierra
```

Invariante del bucle: tras `i` pasos, `a = F(i)` y `b = F(i+1)`.

### 5. Traza de ejecución

`FibIt(5)`:

```text
  i  sig    a    b
 --- ----  ---  ---
  -    -    0    1
  1    1    1    1
  2    2    1    2
  3    3    2    3
  4    5    3    5
  5    8    5    8
 devuelve: 5
```

Llamadas que hace `FibRec(n)`:

```text
   n    F(n)   llamadas
 ----  ------  --------
   5        5        15
  10       55       177
  20     6765     21891
```

El bucle necesitó solo `n` pasos.

### 6. Reto práctico

El **máximo común divisor** cumple `mcd(a, 0) = a` y, si `b > 0`, `mcd(a, b) = mcd(b, a MOD b)`. Escríbelo de las dos formas y traza `mcd(48, 18)`.

#### Solución

```pseudo
FUNCION McdRec(a, b)         // a,b >= 0
  SI b = 0 ENTONCES          // caso base
    DEVOLVER a               // resultado
  FIN SI                     // fin base
  DEVOLVER McdRec(b, a MOD b) // reduce
FIN FUNCION                  // cierra

FUNCION McdIt(a, b)          // con bucle
  MIENTRAS b > 0 HACER       // queda resto
    r <- a MOD b             // resto
    a <- b                   // corre
    b <- r                   // corre
  FIN MIENTRAS               // repite
  DEVOLVER a                 // resultado
FIN FUNCION                  // cierra
```

```text
  a    b    a MOD b
 ---  ----  -------
  48   18      12
  18   12       6
  12    6       0
   6    0     fin
```

El resultado es **6**. Termina porque el resto siempre es menor que `b`. Funciona porque los divisores comunes de `a` y `b` son los mismos que los de `b` y `a MOD b`.

## 3.15 Proyecto: cajero de cambio

### 1. Concepto intuitivo

Un cajero debe entregar un monto con billetes y monedas. Lo natural es empezar por el más grande que quepa. Este proyecto une todo el módulo y muestra cuándo esa intuición falla.

### 2. El fundamento

La estrategia de tomar siempre lo mejor en el momento se llama **voraz** (*greedy*).

Entrada: un monto entero, las denominaciones en orden descendente y cuántas piezas hay de cada una.

Por cada denominación `d`:

```text
 quiero = resto DIV d
 uso    = el menor entre quiero y stock
 resto  = resto - uso * d
```

Invariante: `monto = valor entregado + resto`.

Si al final el resto es 0, el cambio está completo. Si no, esta estrategia no lo logró.

**Advertencia:** el método voraz no siempre da la menor cantidad de piezas, y con inventario limitado puede fallar aunque exista una solución.

Con denominaciones `[500, 200, 100, 50, 20, 10, 5, 1]` y piezas de sobra, el voraz sí es óptimo. Con `[4, 3, 1]` para pagar 6, no: elige 4+1+1 en lugar de 3+3.

La corrección de una estrategia voraz **hay que demostrarla**. No basta con que funcione en algunos ejemplos.

### 3. Esquema visual

```text
 monto = 786

 [500] x1 --> resta 286
 [200] x1 --> resta  86
 [100] x0 --> resta  86
 [ 50] x1 --> resta  36
 [ 20] x1 --> resta  16
 [ 10] x1 --> resta   6
 [  5] x1 --> resta   1
 [  1] x1 --> resta   0   listo
```

### 4. Pseudocódigo paso a paso

```pseudo
// den: de mayor a menor, todas > 0
// stock[i]: piezas disponibles de den[i]
// monto >= 0
FUNCION Cambio(monto, den, stock) // voraz
  uso <- []                    // respuesta
  resto <- monto               // falta
  fin <- LONGITUD(den) - 1     // ultimo
  PARA i <- 0 HASTA fin HACER  // cada tipo
    k <- resto DIV den[i]      // quiero
    SI k > stock[i] ENTONCES   // no hay?
      k <- stock[i]            // lo que hay
    FIN SI                     // fin prueba
    AGREGAR(uso, k)            // anota
    resto <- resto - k * den[i] // descuenta
  FIN PARA                     // siguiente
  DEVOLVER resto = 0, uso      // exito?
FIN FUNCION                    // cierra
```

La función no modifica el inventario. Quien la llama debe descontarlo solo si hubo éxito. Así un intento fallido no deja el cajero a medias.

### 5. Traza de ejecución

`Cambio(786, [500,200,100,50,20,10,5,1], stock)`, con 10 piezas de cada tipo:

```text
  i  den  resto antes  k  resto despues
 --- ---  -----------  -  -------------
  0  500      786      1       286
  1  200      286      1        86
  2  100       86      0        86
  3   50       86      1        36
  4   20       36      1        16
  5   10       16      1         6
  6    5        6      1         1
  7    1        1      1         0
 devuelve: V, [1,1,0,1,1,1,1,1]
```

Son 7 piezas. Comprobación: 500+200+50+20+10+5+1 = 786.

Un fallo con inventario: pagar 60 con `den = [50, 20]` y una pieza de 50 y tres de 20. El voraz usa 50, quedan 10 y falla. Sin embargo, 20+20+20 sí pagaba 60.

### 6. Reto práctico

Escribe una función **recursiva** que halle el mínimo número de piezas, con piezas ilimitadas. Pruébala con `[4, 3, 1]` y monto 6. Devuelve -1 si es imposible.

#### Solución

Para cada moneda que quepa, se resuelve el resto y se suma 1. Se conserva la mejor opción.

```pseudo
FUNCION MinPiezas(m, den)      // m >= 0
  SI m = 0 ENTONCES            // caso base
    DEVOLVER 0                 // cero piezas
  FIN SI                       // fin base
  mejor <- -1                  // sin hallar
  // prueba cada pieza
  PARA i <- 0 HASTA LONGITUD(den) - 1 HACER
    SI den[i] <= m ENTONCES    // cabe?
      // resuelve lo que falta
      s <- MinPiezas(m - den[i], den)
      // hay solucion y es mejor?
      SI s >= 0 AND (mejor < 0 OR s+1 < mejor)
      ENTONCES                 // mejora?
        mejor <- s + 1         // la guarda
      FIN SI                   // fin mejora
    FIN SI                     // fin cabe
  FIN PARA                     // otra pieza
  DEVOLVER mejor               // respuesta
FIN FUNCION                    // cierra
```

Primer nivel de `MinPiezas(6, [4,3,1])`:

```text
 moneda  falta  minimo de lo que falta  total
 ------  -----  ----------------------  -----
   4       2        2  (1+1)              3
   3       3        1  (3)                2
   1       5        2  (4+1)              3
```

La mejor opción son **2 piezas**: 3 + 3. Esta función prueba todas las posibilidades, así que es correcta, pero repite cálculos como Fibonacci. Con memorización sería mucho más rápida.

## Cierre del Módulo 3

Comprueba que puedes explicar:

- [ ] Qué es un contrato de algoritmo.
- [ ] Cómo leer un diagrama de flujo.
- [ ] Cómo funciona la asignación.
- [ ] Por qué una conversión puede fallar.
- [ ] Para qué sirven las constantes.
- [ ] En qué se diferencian pila y heap.
- [ ] Qué es un alias.
- [ ] Cuándo usar cada tipo de bucle.
- [ ] Cómo demostrar un bucle con invariantes.
- [ ] El paso por valor y por referencia.
- [ ] Las partes de una recursión.
- [ ] Cuándo un método voraz puede fallar.

La idea que une el módulo: controlar el flujo es controlar cómo cambia el estado, y puedes razonar sobre ese cambio con precisión.

---

---

[← Anterior](02-modulo-2-matematicas-discretas-para-programadores.md) · [Índice](README.md) · [Siguiente →](04-modulo-4-estructuras-de-datos-y-complejidad-big-o.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
