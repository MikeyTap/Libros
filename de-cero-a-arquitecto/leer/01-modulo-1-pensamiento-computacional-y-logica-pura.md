[← Anterior](00-antes-de-empezar.md) · [Índice](README.md) · [Siguiente →](02-modulo-2-matematicas-discretas-para-programadores.md)

# Módulo 1: Pensamiento Computacional y Lógica Pura

En este módulo construirás los cimientos. Primero verás qué hace una máquina. Luego aprenderás la lógica con la que decide. Al final entenderás cómo guarda números y texto.

La ruta es esta:

```text
 +---------------------------+
 | Instrucciones y maquina   | 1.1 - 1.3
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Logica: verdadero y falso | 1.4 - 1.7
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Datos: numeros y texto    | 1.8 - 1.15
 +---------------------------+
```

## 1.1 ¿Qué es realmente programar?

### 1. Concepto intuitivo

Imagina un ayudante de cocina muy rápido y muy obediente, pero sin sentido común. Hace exactamente lo que le dices, ni más ni menos.

Si le dices "haz un té", no sabe qué hacer. Necesita pasos: llena la olla, enciende el fuego, espera a que el agua hierva, apaga, sirve, pon la bolsita.

**Programar** es escribir esos pasos con tanta claridad que una máquina pueda seguirlos sin adivinar nada.

La analogía completa es esta:

- El **hardware** es lo que se puede tocar: la cocina y el ayudante.
- El **software** son las instrucciones: las recetas.
- Un **programa** es una receta escrita para la máquina.
- Los **datos** son los ingredientes.
- El **resultado** es el plato servido.

La máquina no entiende tus intenciones. Solo ejecuta instrucciones. Si la receta dice "echa sal" donde querías decir "azúcar", echará sal sin protestar.

A un error en las instrucciones se le llama **bug**. Encontrarlo y corregirlo se llama **depurar**.

### 2. El fundamento

Un **algoritmo** es una secuencia de pasos que resuelve un problema. Un programa es un algoritmo escrito en un lenguaje que una máquina puede procesar.

Un buen algoritmo cumple cinco propiedades:

- **Finito:** termina tras un número limitado de pasos.
- **Definido:** cada paso tiene un solo significado posible.
- **Entrada:** recibe cero o más datos.
- **Salida:** produce al menos un resultado.
- **Efectivo:** cada paso se puede realizar de verdad.

"Añade sal al gusto" no es un paso definido. "Añade 5 gramos de sal" sí lo es.

En términos matemáticos, muchos programas se pueden ver como una transformación:

```text
 salida = proceso(entrada)
```

El **orden** importa. "Ponte los calcetines y luego los zapatos" no produce lo mismo que hacerlo al revés. A esto se le llama **secuencia**, la estructura más básica de todas.

¿Cómo llega tu texto a la máquina? El procesador solo ejecuta **código máquina**: números. Un **traductor** (compilador o intérprete) convierte lo que escribes a algo ejecutable. Lo estudiaremos en el Módulo 6.

### 3. Esquema visual

```text
 +---------+    +-----------+    +---------+
 | ENTRADA |--->|  PROCESO  |--->| SALIDA  |
 | datos   |    |  pasos    |    | result. |
 +---------+    +-----------+    +---------+

 De tu idea a la maquina:

 [ idea ]
     |
     v
 [ algoritmo (pasos claros) ]
     |
     v
 [ programa (texto escrito) ]
     |
     v
 [ traductor ]
     |
     v
 [ codigo maquina ] ---> [ hardware ]
```

### 4. Pseudocódigo paso a paso

Problema: vas a comprar panes. Quieres saber cuánto pagarás y cuánto cambio te darán.

```pseudo
ALGORITMO CompraDePan       // nombre
INICIO                      // empieza
  precio <- 3               // vale cada pan
  cantidad <- 4             // panes a llevar
  pago <- 20                // dinero entregado
  total <- precio * cantidad // costo total
  cambio <- pago - total    // lo que sobra
  ESCRIBIR total            // muestra costo
  ESCRIBIR cambio           // muestra cambio
FIN                         // termina
```

Observa que `total` se calcula después de conocer `precio` y `cantidad`. Una instrucción solo puede usar cajas que ya tienen un valor.

### 5. Traza de ejecución

El signo `?` significa "esta caja todavía no tiene valor".

```text
 Paso Linea           pre cant pago tot camb
 ---- --------------- --- ---- ---- --- ----
  1   precio <- 3      3   ?    ?    ?   ?
  2   cantidad <- 4    3   4    ?    ?   ?
  3   pago <- 20       3   4    20   ?   ?
  4   total <- ...     3   4    20   12  ?
  5   cambio <- ...    3   4    20   12  8
  6   ESCRIBIR total   salida: 12
  7   ESCRIBIR cambio  salida: 8
```

Cada fila es una foto de la memoria justo después de ejecutar la línea. La máquina avanza una instrucción a la vez.

### 6. Reto práctico

Tienes dos cajas: `a <- 5` y `b <- 9`. Escribe instrucciones para intercambiar sus contenidos, de modo que `a` termine con 9 y `b` con 5.

Pista: piensa en dos vasos, uno con jugo y otro con leche. ¿Cómo los cambias sin mezclarlos?

#### Solución

El intento ingenuo falla:

```pseudo
a <- b      // a vale 9; el 5 se perdio
b <- a      // b recibe 9, no 5
```

Al guardar algo en una caja, su valor anterior desaparece. Necesitamos un tercer vaso vacío: una variable auxiliar.

```pseudo
aux <- a    // salva el valor de a
a <- b      // a recibe el valor de b
b <- aux    // b recibe el a original
```

Traza de la solución:

```text
 Linea          a    b    aux
 ------------- ---  ---  ----
 (inicio)       5    9    ?
 aux <- a       5    9    5
 a <- b         9    9    5
 b <- aux       9    5    5
```

El resultado es correcto: `a` vale 9 y `b` vale 5. Has descubierto que el orden de las instrucciones puede salvar o destruir un dato.

## 1.2 La máquina por dentro

### 1. Concepto intuitivo

Piensa en un oficinista en su escritorio. Tiene un archivador con casillas numeradas y una sola libreta para hacer cuentas.

En las casillas hay dos cosas: órdenes y números. El oficinista lee una orden, la cumple y pasa a la siguiente. Nada más, pero muy deprisa.

Las partes principales de una computadora son:

- **CPU** (procesador): el oficinista. Ejecuta instrucciones.
- **Memoria RAM:** el archivador de trabajo. Es rápida, pero se borra al apagar.
- **Almacenamiento:** el disco o la tarjeta. Es más lento y conserva los datos.
- **Entrada y salida:** teclado, botones, pantalla, red.

Dentro de la CPU hay pequeñas cajas muy rápidas llamadas **registros**. La libreta del oficinista es uno de ellos.

### 2. El fundamento

La memoria es una fila de celdas. Cada celda tiene una **dirección** (su número) y un **contenido**. No confundas las dos: la casilla número 10 puede guardar un 7.

En el modelo clásico, llamado de **programa almacenado** o de Von Neumann, las instrucciones y los datos viven en la memoria.

La CPU repite sin parar el **ciclo de instrucción**:

1. **Buscar:** leer la instrucción que indica el contador de programa.
2. **Decodificar:** entender qué orden es.
3. **Ejecutar:** cumplirla.

El **contador de programa** (PC) es un registro que guarda la dirección de la próxima instrucción.

Usaremos una máquina de juguete. Los procesadores reales son más complejos, pero la idea central es la misma. Tiene un registro de cuentas llamado **acumulador** (ACC) y cuatro órdenes:

- `CARGAR d`: copia al ACC lo que hay en la dirección `d`.
- `SUMAR d`: suma al ACC lo que hay en `d`.
- `GUARDAR d`: copia el ACC en la dirección `d`.
- `PARAR`: detiene la máquina.

Copiar no borra el origen. `CARGAR 10` deja la celda 10 como estaba.

### 3. Esquema visual

```text
          CPU                  MEMORIA RAM
 +-------------------+     dir  contenido
 | PC   [ 0 ]        |    +----+-----------+
 | ACC  [ 0 ]        |<-->|  0 | CARGAR 10 |
 | unidad de control |    |  1 | SUMAR 11  |
 | unidad de calculo |    |  2 | GUARDAR 12|
 +-------------------+    |  3 | PARAR     |
                          | .. |    ...    |
                          | 10 |     7     |
                          | 11 |     5     |
                          | 12 |     0     |
                          +----+-----------+
```

El ciclo, en forma de rueda:

```text
 +-----------> [ BUSCAR ]
 |                 |
 |                 v
 |          [ DECODIFICAR ]
 |                 |
 |                 v
 |            [ EJECUTAR ]
 |                 |
 |    no es PARAR  |   es PARAR
 +-----------------+-------------> [ FIN ]
```

### 4. Pseudocódigo paso a paso

Vamos a escribir un programa que imita a la máquina. Cada instrucción tiene dos datos: `op[PC]` es la orden y `dir[PC]` es la dirección que usa.

```pseudo
ALGORITMO MaquinaDeJuguete  // simulador
INICIO                      // empieza
  PC <- 0                   // primera orden
  ACC <- 0                  // acumulador
  activa <- VERDADERO       // esta encendida
  MIENTRAS activa HACER     // ciclo
    orden <- op[PC]         // busca la orden
    d <- dir[PC]            // y su direccion
    PC <- PC + 1            // apunta a otra
    SI orden = "CARGAR" ENTONCES // decide
      ACC <- mem[d]         // copia al ACC
    FIN SI                  // fin prueba
    SI orden = "SUMAR" ENTONCES  // decide
      ACC <- ACC + mem[d]   // suma al ACC
    FIN SI                  // fin prueba
    SI orden = "GUARDAR" ENTONCES // decide
      mem[d] <- ACC         // copia a memoria
    FIN SI                  // fin prueba
    SI orden = "PARAR" ENTONCES  // decide
      activa <- FALSO       // apaga
    FIN SI                  // fin prueba
  FIN MIENTRAS              // repite ciclo
FIN                         // termina
```

En este simulador las órdenes están en las listas `op` y `dir` para que se lea con facilidad. `PARAR` no usa dirección.

### 5. Traza de ejecución

Al inicio: `mem[10] = 7`, `mem[11] = 5` y `mem[12] = 0`.

```text
 Ciclo Orden       PC  ACC  mem[12]
 ----- ----------  --  ---  -------
 inicio -           0    0     0
   1   CARGAR 10    1    7     0
   2   SUMAR 11     2   12     0
   3   GUARDAR 12   3   12    12
   4   PARAR        4   12    12
```

El PC mostrado es el valor después de cada ciclo. La máquina ha calculado 7 + 5 y guardado 12. Cuatro órdenes diminutas forman una operación útil.

### 6. Reto práctico

La memoria tiene `mem[10] = 7`, `mem[11] = 8`, `mem[12] = 5` y `mem[13] = 0`.

Se añade la orden `RESTAR d`, que resta `mem[d]` al ACC. Escribe un programa que calcule 7 + 8 - 5 y guarde el resultado en la celda 13.

#### Solución

```text
 dir  instruccion
 ---  -----------
  0   CARGAR 10
  1   SUMAR 11
  2   RESTAR 12
  3   GUARDAR 13
  4   PARAR
```

El simulador necesita un bloque nuevo:

```pseudo
SI orden = "RESTAR" ENTONCES // decide
  ACC <- ACC - mem[d]        // resta del ACC
FIN SI                       // fin prueba
```

Comprobación: el ACC pasa por 7, 15 y 10. Al final `mem[13]` vale 10, que es 7 + 8 - 5.

## 1.3 Pensar como programador

### 1. Concepto intuitivo

Antes de escribir instrucciones hay que pensar. El **pensamiento computacional** es una forma de atacar problemas para que se puedan resolver paso a paso.

Supón que organizas una mudanza. No "haces la mudanza" de golpe: separas por cuartos, notas tareas que se repiten y decides qué detalles importan.

Sus cuatro pilares son:

- **Descomposición:** partir un problema grande en partes pequeñas.
- **Reconocer patrones:** notar lo que se repite o se parece.
- **Abstracción:** quedarte con lo importante e ignorar el resto.
- **Diseño de algoritmos:** ordenar los pasos que resuelven el problema.

### 2. El fundamento

La **descomposición** funciona porque, si cada parte está bien resuelta y las partes encajan, el todo queda resuelto.

La **abstracción** consiste en crear un modelo. Para hallar el día más caluroso no importan el color del cielo ni el nombre de la ciudad. Solo importan los números.

El **patrón** de este ejemplo es "recordar el mejor visto hasta ahora". Miras cada número una sola vez y comparas con tu favorito actual.

¿Por qué es correcto? Mantiene una promesa en cada vuelta: "`mayor` es el número más grande de los que ya revisé".

La promesa es cierta al empezar, porque solo has visto el primero. Cada vuelta la conserva. Al terminar has visto todos, así que `mayor` es el máximo.

A una promesa así se le llama **invariante**. La estudiaremos a fondo en el Módulo 3.

Un detalle: el método exige que la lista tenga al menos un elemento. Una lista vacía no tiene máximo.

### 3. Esquema visual

```text
        [ PROBLEMA GRANDE ]
       "dia mas caluroso"
                 |
     +-----------+-----------+
     |           |           |
     v           v           v
 [ tomar el ] [ comparar ] [ mostrar ]
 [ primero  ] [ el resto ] [ mayor   ]

 Recordar el mejor visto:

 indice:    0     1     2     3     4
          +----+----+----+----+----+
 temps:   | 22 | 27 | 19 | 31 | 26 |
          +----+----+----+----+----+
 mayor:     22   27   27   31   31
```

### 4. Pseudocódigo paso a paso

```pseudo
ALGORITMO DiaMasCaluroso      // nombre
INICIO                        // empieza
  t <- [22, 27, 19, 31, 26]   // temperaturas
  mayor <- t[0]               // 1er candidato
  fin <- LONGITUD(t) - 1      // ultimo indice
  PARA i <- 1 HASTA fin HACER // el resto
    SI t[i] > mayor ENTONCES  // supera?
      mayor <- t[i]           // nuevo mejor
    FIN SI                    // fin prueba
  FIN PARA                    // siguiente
  ESCRIBIR mayor              // respuesta
FIN                           // termina
```

¿Por qué no empezar con `mayor <- 0`? Si todas las temperaturas fueran negativas, el resultado sería 0, un valor que ni siquiera está en la lista.

### 5. Traza de ejecución

```text
  i   t[i]  t[i] > mayor?   mayor
 ---  ----  -------------  -------
  -    -    (inicio)          22
  1    27   27 > 22: si       27
  2    19   19 > 27: no       27
  3    31   31 > 27: si       31
  4    26   26 > 31: no       31
 salida: 31
```

La lista tiene 5 elementos, pero solo hicimos 4 comparaciones: el primero ya era nuestro candidato inicial.

### 6. Reto práctico

Con la misma lista, cuenta cuántos días superaron los 25 grados. Identifica primero el patrón y después escribe el algoritmo.

#### Solución

El patrón es "contar los que cumplen una condición". Empezamos el contador en 0 y sumamos 1 cada vez que se cumple.

```pseudo
t <- [22, 27, 19, 31, 26]    // datos
cuenta <- 0                  // nada contado
fin <- LONGITUD(t) - 1       // ultimo indice
PARA i <- 0 HASTA fin HACER  // todos
  SI t[i] > 25 ENTONCES      // cumple?
    cuenta <- cuenta + 1     // anota uno
  FIN SI                     // fin prueba
FIN PARA                     // siguiente
ESCRIBIR cuenta              // respuesta
```

```text
  i   t[i]  t[i] > 25?  cuenta
 ---  ----  ----------  ------
  0    22      no          0
  1    27      si          1
  2    19      no          1
  3    31      si          2
  4    26      si          3
```

La respuesta es 3. Esta vez empezamos en el índice 0, porque ningún elemento había sido revisado de antemano.

## 1.4 Proposiciones: verdadero o falso

### 1. Concepto intuitivo

Una máquina decide haciendo preguntas que solo admiten dos respuestas: sí o no. ¿Hay batería? ¿La clave coincide? ¿Ya son las ocho?

Una **proposición** es una afirmación que es verdadera o falsa, pero no ambas cosas a la vez.

- "7 es mayor que 3" es una proposición verdadera.
- "Un triángulo tiene 4 lados" es una proposición falsa.
- "¿Qué hora es?" no lo es: es una pregunta.
- "Cierra la puerta" no lo es: es una orden.
- "x es mayor que 3" depende de `x`. Solo tiene valor cuando sabes cuánto vale `x`.

### 2. El fundamento

La lógica proposicional clásica se basa en dos principios:

- **Tercero excluido:** toda proposición es verdadera o falsa.
- **No contradicción:** no puede ser ambas a la vez y en el mismo sentido.

Al valor de una proposición se le llama **valor de verdad**. Lo escribiremos como `V` o `F`. En programación también se representa a menudo con 1 y 0.

El tipo de dato que guarda estos dos valores se llama **booleano**, en honor al matemático George Boole.

Usamos letras como `A` o `B` para nombrar proposiciones. Así estudiamos su forma sin importar de qué hablan.

Una **tabla de verdad** lista todos los casos posibles. Con una proposición hay 2 casos. Cada proposición nueva duplica la cantidad:

```text
 casos = 2 * 2 * ... * 2  (n veces)
 casos = 2^n
```

`2^n` se lee "dos elevado a n". Con 3 proposiciones hay 2^3 = 8 casos.

Las comparaciones producen booleanos. La expresión `edad >= 18` no es un número: su resultado es `V` o `F`.

### 3. Esquema visual

Cada proposición abre dos caminos:

```text
                 inicio
               /        \
            A=F          A=V
           /   \        /   \
        B=F    B=V   B=F     B=V
         |      |     |       |
       (F,F)  (F,V) (V,F)   (V,V)

  2 proposiciones ---> 2^2 = 4 casos
```

Una comparación es una máquina de producir verdades:

```text
 edad = 20 ---> [ edad >= 18 ? ] ---> V
 edad = 15 ---> [ edad >= 18 ? ] ---> F
```

### 4. Pseudocódigo paso a paso

```pseudo
ALGORITMO MiManana             // nombre
INICIO                         // empieza
  hora <- 7                    // hora actual
  bateria <- 15                // porcentaje
  es_temprano <- hora < 8      // proposicion
  bateria_baja <- bateria <= 20 // otra
  es_mediodia <- hora = 12     // y otra
  ESCRIBIR es_temprano         // muestra
  ESCRIBIR bateria_baja        // muestra
  ESCRIBIR es_mediodia         // muestra
FIN                            // termina
```

Fíjate en la diferencia: `<-` guarda un valor y `=` pregunta si dos valores son iguales.

### 5. Traza de ejecución

```text
 Expresion        Sustitucion   Resultado
 ---------------  ------------  ---------
 hora < 8         7 < 8             V
 bateria <= 20    15 <= 20          V
 hora = 12        7 = 12            F

 salida: V, V, F
```

El método para trazar es siempre igual: sustituye cada nombre por su valor y evalúa la comparación.

### 6. Reto práctico

Con `saldo <- 50` y `precio <- 50`, evalúa: (a) `saldo > precio`, (b) `saldo >= precio`, (c) `saldo <> precio`.

Además, decide si "Esta frase es falsa" es una proposición.

#### Solución

```text
 (a)  50 > 50    --->  F
 (b)  50 >= 50   --->  V
 (c)  50 <> 50   --->  F
```

La diferencia entre `>` y `>=` está en el caso límite. Si el saldo es exactamente igual al precio, debe alcanzar: la regla correcta para comprar es `>=`.

"Esta frase es falsa" no es una proposición. Si fuera verdadera, sería falsa; si fuera falsa, sería verdadera. No se le puede dar un solo valor.

## 1.5 Los operadores NOT, AND y OR

### 1. Concepto intuitivo

En la vida diaria unimos condiciones con "no", "y" y "o". La lógica da a estas palabras un significado exacto.

- **NOT** (no): invierte. "No está lloviendo".
- **AND** (y): exige todo. "Tengo boleto y llegué a tiempo".
- **OR** (o): basta con una. "Pago con efectivo o con vale".

Atención con el "o". En lógica, OR también es verdadero cuando se cumplen las dos cosas. Se llama **o inclusivo**.

### 2. El fundamento

Un **operador lógico** recibe valores de verdad y produce un valor de verdad. Se define por completo con su tabla.

**NOT** (negación) usa un solo valor:

```text
   A   | NOT A
  -----+------
   F   |   V
   V   |   F
```

**AND** (conjunción) solo es verdadero si ambos lo son:

```text
  A  B | A AND B
 ------+--------
  F  F |    F
  F  V |    F
  V  F |    F
  V  V |    V
```

**OR** (disyunción) solo es falso si ambos son falsos:

```text
  A  B | A OR B
 ------+-------
  F  F |   F
  F  V |   V
  V  F |   V
  V  V |   V
```

Si usas 1 para `V` y 0 para `F`, aparecen relaciones matemáticas muy útiles:

- `NOT A` equivale a `1 - A`.
- `A AND B` equivale al mínimo de ambos.
- `A OR B` equivale al máximo de ambos.

Además, negar dos veces devuelve el valor original: `NOT (NOT A)` es igual a `A`.

### 3. Esquema visual

Piensa en interruptores. La corriente llega a la lámpara si el camino está cerrado.

```text
 AND: interruptores en serie

 (+)----[ A ]----[ B ]----(lampara)

 Se enciende solo si A y B cierran.

 OR: interruptores en paralelo

        +----[ A ]----+
        |             |
 (+)----+             +----(lampara)
        |             |
        +----[ B ]----+

 Se enciende si cierra al menos uno.
```

Y la negación como una caja que invierte:

```text
 A = V ---> [ NOT ] ---> F
 A = F ---> [ NOT ] ---> V
```

### 4. Pseudocódigo paso a paso

Regla de una casa: "salgo en bicicleta si hay luz **y** **no** llueve". Regla del desayuno: "estoy listo si hay café **o** hay té".

```pseudo
FUNCION PuedeSalir(luz, llueve) // recibe
  seco <- NOT llueve            // invierte
  sale <- luz AND seco          // exige dos
  DEVOLVER sale                 // responde
FIN FUNCION                     // cierra

FUNCION HayBebida(cafe, te)     // recibe
  DEVOLVER cafe OR te           // basta una
FIN FUNCION                     // cierra

valores <- [FALSO, VERDADERO]   // dos casos
PARA i <- 0 HASTA 1 HACER       // valor 1
  PARA j <- 0 HASTA 1 HACER     // valor 2
    luz <- valores[i]           // elige luz
    llueve <- valores[j]        // elige lluvia
    r <- PuedeSalir(luz, llueve) // evalua
    ESCRIBIR luz, llueve, r     // fila
  FIN PARA                      // otra j
FIN PARA                        // otra i
```

Un bucle dentro de otro recorre todas las combinaciones. Así una máquina genera una tabla de verdad completa.

### 5. Traza de ejecución

```text
  i  j  luz  llueve  seco  r (sale)
 --- -- ---  ------  ----  --------
  0  0   F     F      V       F
  0  1   F     V      F       F
  1  0   V     F      V       V
  1  1   V     V      F       F
```

Solo hay un caso en que sales: hay luz y no llueve. Observa que `j` completa sus dos valores antes de que `i` cambie.

Traza de `HayBebida` en dos casos:

```text
 cafe  te   cafe OR te
 ----  --   ----------
  F    F        F
  V    V        V
```

### 6. Reto práctico

Una alarma suena (`S`) cuando está activada (`A`) y la puerta **no** está cerrada (`C`). Escribe la expresión y su tabla de verdad.

#### Solución

La expresión es `S = A AND (NOT C)`.

```text
  A  C | NOT C | A AND (NOT C)
 ------+-------+--------------
  F  F |   V   |       F
  F  V |   F   |       F
  V  F |   V   |       V
  V  V |   F   |       F
```

La alarma suena solo en la tercera fila: activada y con la puerta abierta. La columna intermedia `NOT C` evita errores al calcular.

## 1.6 El operador XOR

### 1. Concepto intuitivo

"El menú incluye sopa o ensalada." Normalmente significa una de las dos, no ambas. Ese es el **o exclusivo**, llamado **XOR**.

XOR responde a la pregunta: "¿son **diferentes** estos dos valores?".

Otro ejemplo: la lámpara de una escalera con un interruptor abajo y otro arriba. Mover cualquiera de los dos cambia el estado de la luz.

### 2. El fundamento

```text
  A  B | A XOR B
 ------+--------
  F  F |    F
  F  V |    V
  V  F |    V
  V  V |    F
```

XOR se puede construir con los operadores que ya conoces:

```text
 A XOR B = (A OR B) AND NOT (A AND B)
```

Se lee: "al menos uno, pero no los dos". Para valores booleanos también se cumple que `A XOR B` es igual a `A <> B`.

Tiene cuatro propiedades valiosas:

- `A XOR F` es `A`: con falso no cambia.
- `A XOR V` es `NOT A`: con verdadero invierte.
- `A XOR A` es `F`: consigo mismo se anula.
- `(A XOR K) XOR K` es `A`: repetir deshace.

La última se explica con las otras: `K XOR K` es `F`, y `A XOR F` es `A`. Podemos agrupar así porque XOR es **asociativo**: el orden de agrupar no cambia el resultado.

Al encadenar muchos XOR aparece la **paridad**: el resultado es `V` cuando la cantidad de valores verdaderos es impar. Se usa para detectar ciertos errores al transmitir datos.

### 3. Esquema visual

```text
 XOR como detector de diferencias:

   A ---+
        +---> [ son distintos? ] ---> A XOR B
   B ---+

 Cadena de paridad sobre 1 0 1 1:

 0 -XOR 1-> 1 -XOR 0-> 1 -XOR 1-> 0
                                  |
                              XOR 1
                                  v
                                  1
```

El 1 final indica que había una cantidad impar de unos (había tres).

### 4. Pseudocódigo paso a paso

Calcularemos la paridad de un grupo de bits. Un **bit** es un dato que vale 0 o 1.

```pseudo
FUNCION XorBit(a, b)          // dos bits
  SI a <> b ENTONCES          // distintos?
    DEVOLVER 1                // si: uno
  SINO                        // iguales
    DEVOLVER 0                // no: cero
  FIN SI                      // fin prueba
FIN FUNCION                   // cierra

bits <- [1, 0, 1, 1]          // datos
p <- 0                        // 0 no cambia
fin <- LONGITUD(bits) - 1     // ultimo
PARA i <- 0 HASTA fin HACER   // recorre
  p <- XorBit(p, bits[i])     // acumula
FIN PARA                      // siguiente
ESCRIBIR p                    // paridad
```

Empezamos con `p <- 0` porque combinar con 0 usando XOR no altera nada.

### 5. Traza de ejecución

```text
  i  bits[i]  p antes  p despues
 --- -------  -------  ---------
  0     1        0         1
  1     0        1         1
  2     1        1         0
  3     1        0         1
 salida: 1  (cantidad impar de unos)
```

Cada 1 invierte `p` y cada 0 lo deja igual. Por eso `p` termina en 1 si hubo una cantidad impar de inversiones.

Una aplicación: si envías los bits `1011` y agregas el bit de paridad 1, el total de unos es par. Si **un solo** bit se altera, el total queda impar y se detecta el error. Si se alteran dos, este método no lo nota.

### 6. Reto práctico

Un pasillo tiene tres interruptores: `X`, `Y`, `Z`. La luz es `X XOR Y XOR Z`. Haz la tabla completa. ¿Qué ocurre al mover un solo interruptor?

#### Solución

Primero calculamos `T = X XOR Y` y después `T XOR Z`.

```text
  X  Y  Z | T | Luz
 ---------+---+----
  F  F  F | F |  F
  F  F  V | F |  V
  F  V  F | V |  V
  F  V  V | V |  F
  V  F  F | V |  V
  V  F  V | V |  F
  V  V  F | F |  F
  V  V  V | F |  V
```

La luz está encendida cuando hay una cantidad impar de interruptores en `V`.

Mover un solo interruptor cambia esa cantidad en 1, así que cambia de impar a par o al revés. Por tanto, **la luz siempre cambia**.

## 1.7 Combinar operadores

### 1. Concepto intuitivo

Las decisiones reales mezclan varias condiciones. "Entras al cine si tienes boleto y, además, eres mayor o vienes acompañado de un adulto."

La forma de agrupar cambia el significado. Compara con la aritmética: `2 + 3 * 4` no es lo mismo que `(2 + 3) * 4`.

### 2. El fundamento

La **precedencia** dice qué se calcula primero. En este libro, de mayor a menor:

1. Paréntesis.
2. `NOT`.
3. `AND`.
4. `OR`.

La posición de `XOR` cambia según el lenguaje. Nuestra regla: si mezclas XOR con otros operadores, usa **siempre** paréntesis.

Nombramos así: `B` tiene boleto, `M` es mayor, `C` viene con un adulto. La regla correcta es:

```text
 E = B AND (M OR C)
```

Sin paréntesis, `B AND M OR C` significa `(B AND M) OR C`. Un acompañado **sin boleto** podría entrar. Es un bug real.

Para evaluar una expresión grande, divídela en partes y crea una columna para cada una. Con 3 proposiciones habrá 2^3 = 8 filas.

Dos expresiones son **equivalentes** si dan el mismo resultado en todas las filas. Una sola fila diferente basta para demostrar que no lo son.

Muchos lenguajes usan **evaluación de cortocircuito**:

- En `A AND B`, si `A` es falso, ya no se evalúa `B`.
- En `A OR B`, si `A` es verdadero, ya no se evalúa `B`.

No es una regla de la lógica, sino de ejecución. No todos los lenguajes la aplican, así que compruébalo en el tuyo.

### 3. Esquema visual

El **árbol de expresión** muestra el orden: se resuelve de abajo hacia arriba.

```text
  B AND (M OR C)      (B AND M) OR C

       AND                  OR
      /   \                /  \
     B     OR           AND    C
          /  \         /   \
         M    C       B     M
```

Las letras son las mismas, pero la forma del árbol es distinta.

### 4. Pseudocódigo paso a paso

Generaremos las 8 filas y contaremos en cuántas difieren las dos versiones.

```pseudo
ALGORITMO CompararReglas       // nombre
INICIO                         // empieza
  v <- [FALSO, VERDADERO]      // valores
  distintas <- 0               // contador
  PARA i <- 0 HASTA 1 HACER    // boleto
    PARA j <- 0 HASTA 1 HACER  // mayor
      PARA k <- 0 HASTA 1 HACER // compania
        B <- v[i]              // toma B
        M <- v[j]              // toma M
        C <- v[k]              // toma C
        bien <- B AND (M OR C) // correcta
        mal <- (B AND M) OR C  // erronea
        SI bien <> mal ENTONCES // difieren?
          distintas <- distintas + 1 // suma
        FIN SI                 // fin prueba
      FIN PARA                 // otra k
    FIN PARA                   // otra j
  FIN PARA                     // otra i
  ESCRIBIR distintas           // resultado
FIN                            // termina
```

### 5. Traza de ejecución

La columna `n` es el valor del contador `distintas` después de cada fila.

```text
  B  M  C | M|C | bien  mal | n
 ---------+-----+-----------+---
  F  F  F |  F  |  F     F  | 0
  F  F  V |  V  |  F     V  | 1
  F  V  F |  V  |  F     F  | 1
  F  V  V |  V  |  F     V  | 2
  V  F  F |  F  |  F     F  | 2
  V  F  V |  V  |  V     V  | 2
  V  V  F |  V  |  V     V  | 2
  V  V  V |  V  |  V     V  | 2
 salida: 2
```

En la columna `M|C`, la barra es una abreviatura de `M OR C`. Las dos filas erróneas son personas sin boleto, pero acompañadas.

Ejemplo de cortocircuito:

```pseudo
// si d es 0, la division no se evalua
SI d <> 0 AND 100 DIV d > 5 ENTONCES // prueba
  ESCRIBIR "Cumple"                  // avisa
FIN SI                               // cierra
```

Este código solo es seguro si tu lenguaje aplica cortocircuito. Si no, anida dos condiciones: primero comprueba `d <> 0` y dentro divide.

### 6. Reto práctico

"Salgo a correr si no llueve y, además, tengo tiempo libre o es domingo." Usa `L`, `T`, `D`. Escribe la expresión y su tabla.

#### Solución

La expresión es `R = (NOT L) AND (T OR D)`.

```text
  L  T  D | NOT L | T OR D | R
 ---------+-------+--------+---
  F  F  F |   V   |   F    | F
  F  F  V |   V   |   V    | V
  F  V  F |   V   |   V    | V
  F  V  V |   V   |   V    | V
  V  F  F |   F   |   F    | F
  V  F  V |   F   |   V    | F
  V  V  F |   F   |   V    | F
  V  V  V |   F   |   V    | F
```

Corres en 3 de los 8 casos. Cuando llueve (las cuatro últimas filas), `NOT L` es falso y un AND con falso siempre da falso.

En el Módulo 2 aprenderás a simplificar estas expresiones sin revisar todas las filas.

## 1.8 Bits y sistema binario

### 1. Concepto intuitivo

Los circuitos digitales distinguen de forma fiable entre dos estados, como un interruptor encendido o apagado. A esos estados les llamamos 1 y 0.

Cada uno de esos datos de dos valores es un **bit**. Con un solo bit dices poco. Con muchos bits en fila puedes representar números, letras, imágenes o sonidos.

El **sistema binario** es la forma de escribir números usando solo 0 y 1.

### 2. El fundamento

Tú usas el sistema **decimal**, de base 10, con diez dígitos. Es un sistema **posicional**: cada dígito vale según el lugar que ocupa.

```text
 352 = 3*100 + 5*10 + 2*1
 352 = 3*10^2 + 5*10^1 + 2*10^0
```

Recuerda: cualquier número distinto de cero elevado a 0 vale 1.

El binario funciona igual, pero en base 2. Los pesos son potencias de 2, y crecen de derecha a izquierda:

```text
 peso:  128  64  32  16   8   4   2   1
 pot:   2^7 2^6 2^5 2^4 2^3 2^2 2^1 2^0
```

Para saber cuánto vale un número binario, suma los pesos donde hay un 1.

Escribimos la base como subíndice o en palabras. `101` puede ser ciento uno en decimal, o cinco en binario. Cuando haya duda diremos "en binario".

Existe un método rápido, el **método de Horner**. Recorre los bits de izquierda a derecha y repite:

```text
 valor = valor * 2 + bit
```

Funciona porque añadir un bit a la derecha desplaza a todos los anteriores un lugar, y así cada uno duplica su peso.

### 3. Esquema visual

El número binario `1011`:

```text
 posicion:     3     2     1     0
             +-----+-----+-----+-----+
 bit:        |  1  |  0  |  1  |  1  |
             +-----+-----+-----+-----+
 peso:          8     4     2     1
 aporta:        8  +  0  +  2  +  1  = 11
```

Al bit de la izquierda, el de mayor peso, se le llama **MSB**. Al de la derecha, **LSB**. Si el LSB es 1, el número es impar.

### 4. Pseudocódigo paso a paso

El número llega como texto, por ejemplo `"1011"`.

```pseudo
FUNCION BinarioADecimal(s)     // texto
  valor <- 0                   // acumulado
  fin <- LONGITUD(s) - 1       // ultimo
  PARA i <- 0 HASTA fin HACER  // izq a der
    SI s[i] = "1" ENTONCES     // es un uno?
      bit <- 1                 // vale uno
    SINO                       // es "0"
      bit <- 0                 // vale cero
    FIN SI                     // fin prueba
    valor <- valor * 2 + bit   // Horner
  FIN PARA                     // siguiente
  DEVOLVER valor               // resultado
FIN FUNCION                    // cierra
```

Este código supone que el texto solo contiene los caracteres `0` y `1`. Validar las entradas es un tema del Módulo 6.

### 5. Traza de ejecución

Llamada: `BinarioADecimal("1011")`.

```text
  i  s[i]  bit  calculo       valor
 --- ----  ---  ------------  -----
  -    -    -   (inicio)        0
  0   "1"   1   0*2 + 1         1
  1   "0"   0   1*2 + 0         2
  2   "1"   1   2*2 + 1         5
  3   "1"   1   5*2 + 1        11
 devuelve: 11
```

Coincide con la suma por pesos: 8 + 2 + 1 = 11. Tener dos métodos permite comprobar tus respuestas.

### 6. Reto práctico

Convierte a decimal el número binario `11010110` con los dos métodos.

#### Solución

Por pesos:

```text
  1    1    0    1    0    1    1    0
 128  64   32   16    8    4    2    1

 128 + 64 + 16 + 4 + 2 = 214
```

Por Horner, el valor tras cada bit es:

```text
 bit:    1  1  0   1   0   1    1    0
 valor:  1  3  6  13  26  53  107  214
```

Los dos caminos dan **214**. El último bit es 0 y, en efecto, 214 es par.

## 1.9 De decimal a binario y los bytes

### 1. Concepto intuitivo

Ahora el viaje contrario. Imagina que repartes canicas por parejas. Lo que sobra (0 o 1) es un bit. Luego agrupas las parejas de dos en dos y repites.

### 2. El fundamento

Para convertir a binario, divide entre 2 una y otra vez. Anota cada resto. Termina cuando el cociente sea 0.

Los restos se leen **del último al primero**.

¿Por qué funciona? Todo número entero cumple:

```text
 n = 2 * (n DIV 2) + (n MOD 2)
```

El resto `n MOD 2` es el bit de menor peso. El cociente `n DIV 2` contiene todos los demás bits. Por eso salen de derecha a izquierda.

Un grupo de 8 bits se llama **byte**. Con `n` bits hay `2^n` combinaciones. Como se empieza en 0, el máximo sin signo es `2^n - 1`.

- 4 bits: 16 valores, de 0 a 15.
- 8 bits: 256 valores, de 0 a 255.
- 16 bits: 65 536 valores, de 0 a 65 535.

Para tamaños grandes hay dos familias de unidades:

- 1 kB = 1000 bytes (decimal).
- 1 KiB = 1024 bytes (binaria).
- 1 MB = 1000 kB.
- 1 MiB = 1024 KiB.

Verás "KB" usado con ambos sentidos. Revisa el contexto. Además, una `b` minúscula suele indicar bits y una `B` mayúscula, bytes.

### 3. Esquema visual

Divisiones sucesivas para 45:

```text
 45 / 2 = 22  resto 1  <- LSB     ^
 22 / 2 = 11  resto 0             |
 11 / 2 =  5  resto 1             | leer
  5 / 2 =  2  resto 1             | hacia
  2 / 2 =  1  resto 0             | arriba
  1 / 2 =  0  resto 1  <- MSB     |

 resultado: 101101
```

Un byte con ese valor se completa con ceros a la izquierda, que no cambian el número:

```text
 +---+---+---+---+---+---+---+---+
 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 1 |
 +---+---+---+---+---+---+---+---+
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION DecimalABinario(n)     // n >= 0
  SI n = 0 ENTONCES            // especial
    DEVOLVER "0"               // el cero
  FIN SI                       // fin prueba
  r <- ""                      // texto vacio
  MIENTRAS n > 0 HACER         // quedan?
    resto <- n MOD 2           // saca un bit
    SI resto = 1 ENTONCES      // es uno?
      r <- UNIR("1", r)        // pega delante
    SINO                       // es cero
      r <- UNIR("0", r)        // pega delante
    FIN SI                     // fin prueba
    n <- n DIV 2               // lo restante
  FIN MIENTRAS                 // repite
  DEVOLVER r                   // resultado
FIN FUNCION                    // cierra
```

Al pegar cada bit **delante** del texto, ya no hace falta invertirlo al final.

### 5. Traza de ejecución

Llamada: `DecimalABinario(45)`.

```text
 vuelta  n al entrar  resto  r         n
 ------  -----------  -----  --------  ---
   1         45         1    "1"        22
   2         22         0    "01"       11
   3         11         1    "101"       5
   4          5         1    "1101"      2
   5          2         0    "01101"     1
   6          1         1    "101101"    0
 devuelve: "101101"
```

Comprobación por pesos: 32 + 8 + 4 + 1 = 45.

El bucle termina siempre: cada vuelta reduce a la mitad un entero positivo, hasta llegar a 0.

### 6. Reto práctico

(a) Convierte 200 a binario. (b) ¿Cuántos bits necesitas, como mínimo, para distinguir 1000 elementos distintos?

#### Solución

(a) Divisiones sucesivas:

```text
 200 -> 100 r0
 100 ->  50 r0
  50 ->  25 r0
  25 ->  12 r1
  12 ->   6 r0
   6 ->   3 r0
   3 ->   1 r1
   1 ->   0 r1
```

Leyendo los restos de abajo hacia arriba obtienes **11001000**. Comprobación: 128 + 64 + 8 = 200.

(b) Buscamos el menor `n` tal que `2^n >= 1000`.

```text
 2^9  =  512   no alcanza
 2^10 = 1024   alcanza
```

Se necesitan **10 bits**. Sobran 24 combinaciones sin usar.

## 1.10 Sumar en binario con lógica

### 1. Concepto intuitivo

Sumas en binario igual que en la escuela: de derecha a izquierda y "llevando" cuando no cabe en una sola cifra.

La diferencia es que aquí solo caben 0 y 1. Al sumar 1 + 1 obtienes 2, que se escribe `10`: pones 0 y llevas 1.

Lo sorprendente es que esa suma se puede construir solo con la lógica que ya aprendiste.

### 2. El fundamento

Todas las sumas de dos bits son estas:

```text
  A  B | acarreo  suma
 ------+--------------
  0  0 |    0      0
  0  1 |    0      1
  1  0 |    0      1
  1  1 |    1      0
```

Mira las columnas. La **suma** es `A XOR B`. El **acarreo** es `A AND B`. A este circuito se le llama **semisumador**.

En las demás columnas entra además el acarreo anterior, `Ce`. El **sumador completo** usa tres bits:

```text
 S  = A XOR B XOR Ce
 Cs = (A AND B) OR (Ce AND (A XOR B))
```

`Cs` es el acarreo de salida. Vale 1 cuando al menos dos de los tres bits valen 1.

Aquí 1 significa verdadero y 0 falso.

Con un tamaño fijo de 8 bits, si queda un acarreo al final, no cabe. Sin signo, eso es un **desbordamiento**: se conservan los 8 bits de la derecha.

El resultado guardado equivale entonces a `(a + b) MOD 256`. Algunos lenguajes avisan o amplían el número; otros recortan en silencio.

### 3. Esquema visual

```text
          A      B     Ce
          |      |      |
          v      v      v
       +------------------+
       | SUMADOR COMPLETO |
       +------------------+
          |            |
          v            v
          Cs           S
```

Encadenando 8 sumadores se suman bytes. El acarreo viaja de derecha a izquierda:

```text
 bit 7          bit 1          bit 0
 [SUM]<-- ... <-[SUM]<---------[SUM]<-- 0
   |              |              |
   v              v              v
   S7             S1             S0
```

### 4. Pseudocódigo paso a paso

Ambos textos deben tener 8 bits. Aquí `x[i]` ya es el número 0 o 1, no un carácter. Reutilizamos `XorBit` de 1.6.

```pseudo
FUNCION SumarBytes(x, y)       // listas
  r <- [0,0,0,0,0,0,0,0]       // resultado
  c <- 0                       // sin acarreo
  i <- 7                       // bit derecho
  MIENTRAS i >= 0 HACER        // 8 columnas
    a <- x[i]                  // bit de x
    b <- y[i]                  // bit de y
    p <- XorBit(a, b)          // suma parcial
    r[i] <- XorBit(p, c)       // bit suma
    // formula del acarreo de salida
    SI (a=1 AND b=1) OR (c=1 AND p=1) ENTONCES
      c <- 1                   // llevo uno
    SINO                       // no llevo
      c <- 0                   // limpia
    FIN SI                     // fin prueba
    i <- i - 1                 // a la izq
  FIN MIENTRAS                 // repite
  DEVOLVER r, c                // suma, sobra
FIN FUNCION                    // cierra
```

La línea del `SI` es la fórmula de `Cs`: se calcula antes de reemplazar el acarreo `c`.

### 5. Traza de ejecución

Sumamos 91 (`01011011`) y 46 (`00101110`).

```text
  i  a  b  c entra  p  r[i]  c sale
 --- -- -- -------  -- ----  ------
  7  1  0     0     1    1      0
  6  1  1     0     0    0      1
  5  0  1     1     1    0      1
  4  1  1     1     0    1      1
  3  1  0     1     1    0      1
  2  0  1     1     1    0      1
  1  1  0     1     1    0      1
  0  0  0     1     0    1      0
```

El índice 7 es el bit de la derecha, por eso va primero. La columna `r[i]`, leída de abajo hacia arriba, forma el resultado.

```text
   acarreos:   111111
               01011011   (91)
             + 00101110   (46)
             ----------
               10001001   (137)
```

El acarreo final es 0. Comprobación: 128 + 8 + 1 = 137 = 91 + 46.

### 6. Reto práctico

Suma 200 y 100 en 8 bits. ¿Qué queda guardado? ¿Hay desbordamiento?

#### Solución

200 es `11001000` y 100 es `01100100`.

```text
     11001000   (200)
   + 01100100   (100)
   ----------
   1 00101100
   ^
   acarreo que no cabe
```

La suma real es 300, que necesita 9 bits. En 8 bits queda `00101100`, que vale 32 + 8 + 4 = **44**.

Hay desbordamiento sin signo. Se confirma así: 300 MOD 256 = 44.

## 1.11 Números negativos

### 1. Concepto intuitivo

Un bit no puede ser un signo "menos" dibujado. Todo debe ser 0 o 1. Necesitamos un acuerdo para que ciertos patrones signifiquen números negativos.

Piensa en un cuentakilómetros de tres cifras. Si retrocede una unidad desde 000, muestra 999. Podríamos acordar que 999 significa -1.

Esa es la idea del **complemento a dos**, el sistema habitual para enteros con signo.

### 2. El fundamento

En 8 bits, el complemento a dos le da al bit de la izquierda un peso **negativo**:

```text
 peso: -128 64 32 16  8  4  2  1
```

Los demás pesos no cambian. El rango va de -128 a 127. Si el primer bit es 1, el número es negativo.

Para cambiar el signo de un número:

1. Invierte todos los bits (aplica NOT).
2. Suma 1.
3. Descarta el acarreo que no quepa.

¿Por qué? Al sumar `x` con sus bits invertidos obtienes `11111111`, o sea 255. Si sumas 1 más, obtienes 256.

En 8 bits, 256 se guarda como 0 (se descarta el noveno bit). Así, `x + NOT x + 1` da 0: por eso `NOT x + 1` actúa como `-x`.

La gran ventaja: el mismo sumador de 1.10 sirve para sumar positivos y negativos. Restar `a - b` es sumar `a + (-b)`.

Hay una excepción: -128 no tiene pareja positiva en 8 bits. Al negarlo se obtiene otra vez `10000000`. Eso es un desbordamiento con signo.

También hay desbordamiento si sumas dos números del mismo signo y el resultado aparenta tener el signo contrario.

### 3. Esquema visual

Los 8 bits forman un círculo. Aquí se ven algunos puntos:

```text
                   00000000 (0)
              .---------*---------.
  11111111   *                     *  00000001
    (-1)     |                     |    (1)
             |                     |
  11000000   *                     *  01000000
    (-64)    |                     |    (64)
             *                     *
              '---------*---------'
        10000000 (-128) | 01111111 (127)
```

El salto está abajo: sumar 1 a 127 cae en -128.

### 4. Pseudocódigo paso a paso

La función recibe una lista de 8 bits y devuelve su opuesto.

```pseudo
FUNCION Negar(x)               // 8 bits
  inv <- [0,0,0,0,0,0,0,0]     // invertidos
  PARA i <- 0 HASTA 7 HACER    // cada bit
    inv[i] <- 1 - x[i]         // NOT del bit
  FIN PARA                     // siguiente
  c <- 1                       // el +1
  i <- 7                       // desde la der
  MIENTRAS i >= 0 HACER        // 8 columnas
    t <- inv[i] + c            // suma 0,1,2
    inv[i] <- t MOD 2          // bit final
    c <- t DIV 2               // acarreo
    i <- i - 1                 // a la izq
  FIN MIENTRAS                 // repite
  DEVOLVER inv                 // resultado
FIN FUNCION                    // cierra
```

El último acarreo se ignora: la función no lo devuelve.

### 5. Traza de ejecución

Calculamos -37. Primero, 37 es `00100101`.

```text
 original:    0 0 1 0 0 1 0 1
 invertido:   1 1 0 1 1 0 1 0
```

Ahora sumamos 1, de derecha a izquierda:

```text
  i  inv antes  c entra  t  bit  c sale
 --- ---------  -------  -- ---  ------
  7      0         1     1   1     0
  6      1         0     1   1     0
  5      0         0     0   0     0
  4      1         0     1   1     0
  3      1         0     1   1     0
  2      0         0     0   0     0
  1      1         0     1   1     0
  0      1         0     1   1     0
```

La columna `bit`, leída de abajo hacia arriba, da el resultado `11011011`.

```text
 -128 + 64 + 16 + 8 + 2 + 1 = -37
```

### 6. Reto práctico

Representa -100 en 8 bits. Después suma 50 + (-100) en binario y comprueba el resultado.

#### Solución

```text
 100        = 01100100
 invertido  = 10011011
 mas 1      = 10011100   (-100)
```

Ahora la suma:

```text
     00110010   (50)
   + 10011100   (-100)
   ----------
     11001110
```

Leemos con peso negativo: -128 + 64 + 8 + 4 + 2 = **-50**. Es correcto, y usamos la misma suma de siempre.

## 1.12 El sistema hexadecimal

### 1. Concepto intuitivo

Leer `1011111011101111` cansa y provoca errores. El **hexadecimal** es una forma corta de escribir lo mismo.

Es como contar en paquetes: en lugar de 4 bits sueltos escribes un solo símbolo.

### 2. El fundamento

El hexadecimal es base 16. Necesita 16 símbolos: los dígitos 0 a 9 y las letras A a F.

- A = 10, B = 11, C = 12.
- D = 13, E = 14, F = 15.

Los pesos son potencias de 16: 1, 16, 256, 4096...

La clave es que 16 = 2^4. Por eso **cada dígito hexadecimal equivale exactamente a 4 bits**. Un grupo de 4 bits se llama **nibble**, y un byte son 2 dígitos hex.

Para pasar de binario a hex, agrupa de 4 en 4 **desde la derecha**. Si faltan bits a la izquierda, completa con ceros.

Para indicar que un número es hexadecimal se suele escribir el prefijo `0x`. Así, `0x10` vale 16, no diez.

Se usa para mostrar bytes, direcciones de memoria y colores. En el color web `#RRGGBB` hay un byte para rojo, uno para verde y uno para azul.

### 3. Esquema visual

La equivalencia completa:

```text
 hex bin      hex bin      hex bin
 --- ----     --- ----     --- ----
  0  0000      6  0110      C  1100
  1  0001      7  0111      D  1101
  2  0010      8  1000      E  1110
  3  0011      9  1001      F  1111
  4  0100      A  1010
  5  0101      B  1011
```

Agrupar un número de 16 bits:

```text
 binario:  1011  1110  1110  1111
             |     |     |     |
             v     v     v     v
 hex:        B     E     E     F
```

### 4. Pseudocódigo paso a paso

Usamos divisiones sucesivas, como en binario, pero entre 16.

```pseudo
FUNCION DecimalAHex(n)         // n >= 0
  digitos <- "0123456789ABCDEF" // simbolos
  SI n = 0 ENTONCES            // especial
    DEVOLVER "0"               // el cero
  FIN SI                       // fin prueba
  r <- ""                      // texto vacio
  MIENTRAS n > 0 HACER         // quedan?
    d <- n MOD 16              // de 0 a 15
    r <- UNIR(digitos[d], r)   // pega delante
    n <- n DIV 16              // lo restante
  FIN MIENTRAS                 // repite
  DEVOLVER r                   // resultado
FIN FUNCION                    // cierra
```

El texto `digitos` funciona como un diccionario: en la posición 11 está la letra `B`.

### 5. Traza de ejecución

Llamada: `DecimalAHex(48879)`.

```text
 vuelta  n al entrar   d  simb  r        n
 ------  -----------  --  ----  ------  ----
   1        48879     15   F    "F"     3054
   2         3054     14   E    "EF"     190
   3          190     14   E    "EEF"     11
   4           11     11   B    "BEEF"     0
 devuelve: "BEEF"
```

Comprobación por pesos:

```text
 B * 4096 = 11 * 4096 = 45056
 E *  256 = 14 *  256 =  3584
 E *   16 = 14 *   16 =   224
 F *    1 = 15 *    1 =    15
                        -----
                        48879
```

Es el mismo número que agrupamos en el esquema.

### 6. Reto práctico

(a) Convierte `0x2F` a decimal. (b) Pasa `11010110` a hex. (c) ¿Qué cantidades de rojo, verde y azul tiene el color `#FF8000`?

#### Solución

(a) 2 * 16 + 15 = **47**.

(b) Agrupamos: `1101` y `0110`. Son D y 6, así que el resultado es **0xD6**. Es 13 * 16 + 6 = 214, el número del reto 1.8.

(c) Se separa en tres bytes:

```text
 FF -> rojo  = 255
 80 -> verde = 128
 00 -> azul  =   0
```

Mucho rojo, verde a la mitad y nada de azul: es un tono naranja. En una pantalla E-Ink en grises lo verías como un gris.

## 1.13 Cómo se representa el texto

### 1. Concepto intuitivo

La memoria no guarda letras dibujadas. Guarda números. Para que un número sea una letra hace falta un acuerdo, como un código secreto compartido.

"El 65 es la A." Si dos equipos usan el mismo acuerdo, leen el mismo texto. Si usan acuerdos distintos, aparecen símbolos extraños.

### 2. El fundamento

**ASCII** es un acuerdo clásico de 7 bits: 128 códigos, del 0 al 127. Algunos valores útiles:

- 32: el espacio.
- 48 a 57: los caracteres `0` a `9`.
- 65 a 90: de `A` a `Z`.
- 97 a 122: de `a` a `z`.

Mayúsculas y minúsculas son distintas: entre `A` y `a` hay 32 posiciones.

El carácter `"7"` tiene el código 55. No es lo mismo que el número 7. Para obtener su valor: 55 - 48 = 7.

ASCII no incluye la ñ ni las vocales con tilde. **Unicode** es un catálogo mucho mayor. Asigna a cada carácter un **punto de código**, escrito `U+` y un valor en hex.

El punto de código es un número. **UTF-8** es una regla para convertirlo en bytes. Usa de 1 a 4:

- Hasta U+007F: 1 byte.
- Hasta U+07FF: 2 bytes.
- Hasta U+FFFF: 3 bytes.
- Hasta U+10FFFF: 4 bytes.

El rango U+D800 a U+DFFF está reservado y no se codifica en UTF-8.

Los primeros 128 códigos son idénticos a ASCII. Un byte no siempre es un carácter. Y algo que ves como una sola letra o emoji puede estar formado por varios puntos de código.

### 3. Esquema visual

```text
 caracter --> punto de codigo --> bytes
   "A"          U+0041            41
```

Plantillas de UTF-8 (las `x` son los bits del punto de código):

```text
 1 byte:  0xxxxxxx
 2 bytes: 110xxxxx 10xxxxxx
 3 bytes: 1110xxxx 10xxxxxx 10xxxxxx
 4 bytes: 11110xxx 10xxxxxx
          10xxxxxx 10xxxxxx
```

Ejemplo: la letra "enie" (U+00F1).

```text
 valor 241 en 11 bits:  00011 110001
                          |      |
 plantilla:          110xxxxx 10xxxxxx
 bytes:              11000011 10110001
 hex:                   C3       B1
```

### 4. Pseudocódigo paso a paso

La función recibe un punto de código válido y devuelve sus bytes en decimal.

Sumar 192, 224 o 240 coloca el prefijo del primer byte. Sumar 128 coloca el prefijo `10`. DIV y MOD 64 separan grupos de 6 bits.

```pseudo
FUNCION Utf8(cp)               // punto
  SI cp <= 127 ENTONCES        // rango 1
    DEVOLVER [cp]              // un byte
  FIN SI                       // fin prueba
  b0 <- 128 + cp MOD 64        // ultimo byte
  SI cp <= 2047 ENTONCES       // rango 2
    a <- 192 + cp DIV 64       // primero
    DEVOLVER [a, b0]           // dos bytes
  FIN SI                       // fin prueba
  b1 <- 128 + (cp DIV 64) MOD 64 // medio
  SI cp <= 65535 ENTONCES      // rango 3
    a <- 224 + cp DIV 4096     // primero
    DEVOLVER [a, b1, b0]       // tres bytes
  FIN SI                       // fin prueba
  a <- 240 + cp DIV 262144     // primero
  b2 <- 128 + (cp DIV 4096) MOD 64 // 2do
  DEVOLVER [a, b2, b1, b0]     // cuatro
FIN FUNCION                    // cierra
```

Cada `DEVOLVER` termina la función. Por eso solo se ejecuta el camino del rango correcto.

### 5. Traza de ejecución

Llamada: `Utf8(241)`, la letra ñ.

```text
 Paso                      Resultado
 ------------------------  --------------
 241 <= 127 ?              no
 b0 <- 128 + 241 MOD 64    128 + 49 = 177
 241 <= 2047 ?             si
 a <- 192 + 241 DIV 64     192 + 3 = 195
 devuelve                  [195, 177]
```

En hex, 195 es C3 y 177 es B1: coincide con el esquema.

Ahora un texto completo en ASCII:

```text
 caracter  decimal  hex  binario
 --------  -------  ---  --------
   "H"        72     48  01001000
   "o"       111     6F  01101111
   "l"       108     6C  01101100
   "a"        97     61  01100001
```

"Hola" ocupa 4 bytes en UTF-8. Si un programa lee los bytes `C3 B1` con un acuerdo equivocado (Windows-1252), muestra dos símbolos raros en vez de la ñ.

### 6. Reto práctico

Codifica en UTF-8 el símbolo del euro, U+20AC (8364 en decimal).

#### Solución

8364 está entre 2048 y 65535: usa 3 bytes.

```text
 b0: 8364 MOD 64 = 44
     128 + 44 = 172            -> AC

 b1: 8364 DIV 64 = 130
     130 MOD 64 = 2
     128 + 2 = 130             -> 82

 a:  8364 DIV 4096 = 2
     224 + 2 = 226             -> E2
```

El resultado es `E2 82 AC`. Un solo carácter visible ocupa tres bytes.

## 1.14 Números con decimales

### 1. Concepto intuitivo

Intenta escribir un tercio con decimales: 0.3333... Nunca terminas. Si debes cortar en algún punto, guardas una aproximación.

En binario ocurre lo mismo con números que en decimal parecen muy sencillos, como 0.1.

### 2. El fundamento

Después del punto, los pesos binarios son mitades sucesivas:

```text
 peso:   1/2   1/4    1/8    1/16
 valor:  0.5   0.25   0.125  0.0625
```

Para convertir una fracción: multiplícala por 2. La parte entera (0 o 1) es el siguiente bit. Repite con lo que queda.

Una fracción reducida tiene escritura binaria finita solo si su denominador es una potencia de 2. 5/8 cumple. 1/10 no, porque contiene el factor 5.

Para guardar números con parte fraccionaria se usa muchas veces la **coma flotante**, según el estándar **IEEE 754**. Se parece a la notación científica:

```text
 valor = signo * 1.mantisa * 2^exponente
```

El formato de 32 bits reparte así:

- 1 bit de signo: 0 positivo, 1 negativo.
- 8 bits de exponente, guardado sumándole 127.
- 23 bits de fracción (mantisa).

En los números llamados **normales**, el `1.` inicial no se guarda. El cero, los números diminutos, el infinito y NaN ("no es un número") usan patrones especiales.

El formato de 64 bits usa 1, 11 y 52 bits. Es más preciso, pero sigue siendo finito.

Consecuencia: con coma flotante binaria, `0.1 + 0.2` en 64 bits da `0.30000000000000004` en muchos lenguajes.

### 3. Esquema visual

El número -6.5 en 32 bits. Primero: 6.5 es `110.1` en binario, o sea `1.101 * 2^2`. Sus 32 bits, por partes:

```text
 signo     : 1
 exponente : 10000001        (2+127=129)
 fraccion  : 10100000000
             000000000000
 en hex    : C0 D0 00 00
```

### 4. Pseudocódigo paso a paso

Para evitar errores usamos enteros. La fracción es `num / den`, con `num` menor que `den`. `limite` indica el máximo de bits.

```pseudo
// recibe la fraccion y el maximo de bits
FUNCION FraccionABinario(num, den, limite)
  r <- "0."                    // empieza
  n <- 0                       // bits hechos
  // sigue si queda resto y hay espacio
  MIENTRAS num > 0 AND n < limite HACER
    num <- num * 2             // duplica
    SI num >= den ENTONCES     // llega a 1?
      r <- UNIR(r, "1")        // bit uno
      num <- num - den         // quita el 1
    SINO                       // no llega
      r <- UNIR(r, "0")        // bit cero
    FIN SI                     // fin prueba
    n <- n + 1                 // cuenta bit
  FIN MIENTRAS                 // repite
  DEVOLVER r                   // resultado
FIN FUNCION                    // cierra
```

Si `num` llega a 0, la conversión es exacta. Si se llega al `limite`, el texto puede ser solo un recorte.

### 5. Traza de ejecución

Primero 5/8, con `limite = 8`:

```text
 n  num*2  >= 8?  bit  num  r
 -- -----  -----  ---  ---  -------
 1    10    si     1    2   "0.1"
 2     4    no     0    4   "0.10"
 3     8    si     1    0   "0.101"
 devuelve: "0.101"
```

Ahora 1/10, con `limite = 9`:

```text
 n  num*2  >= 10?  bit  num
 -- -----  ------  ---  ---
 1     2     no     0    2
 2     4     no     0    4
 3     8     no     0    8
 4    16     si     1    6
 5    12     si     1    2
 6     4     no     0    4
 7     8     no     0    8
 8    16     si     1    6
 9    12     si     1    2
 devuelve: "0.000110011"
```

El resto 2 reaparece, así que el patrón `0011` se repite sin fin. Con bits finitos solo se puede guardar una aproximación de 0.1.

Dos consejos prácticos:

- Al comparar resultados, comprueba si la diferencia es menor que una **tolerancia** adecuada al problema.
- Para dinero, usa enteros en la unidad mínima (centavos) o un tipo decimal.

```pseudo
dif <- a - b                 // diferencia
SI dif < 0 ENTONCES          // negativa?
  dif <- 0 - dif             // hazla positiva
FIN SI                       // fin prueba
casi_iguales <- dif <= tol   // dentro?
```

### 6. Reto práctico

(a) Convierte 3/8 a binario. (b) Sumas 10 centavos tres veces. ¿Cómo lo haces sin errores de redondeo?

#### Solución

(a) Aplicamos el método:

```text
 3*2 =  6  <  8  -> bit 0, queda 6
 6*2 = 12  >= 8  -> bit 1, queda 4
 4*2 =  8  >= 8  -> bit 1, queda 0
```

El resultado es **0.011**. Comprobación: 0.25 + 0.125 = 0.375.

(b) Guarda centavos como enteros:

```pseudo
total <- 0              // en centavos
PARA i <- 1 HASTA 3 HACER // tres veces
  total <- total + 10   // suma exacta
FIN PARA                // siguiente
ESCRIBIR total          // muestra 30
```

El total es exactamente 30. Solo al mostrarlo se presenta como 0.30.

## 1.15 Proyecto: el inspector de bytes

### 1. Concepto intuitivo

La palabra "banco" significa un asiento o una entidad financiera. El contexto decide. Con los bytes ocurre igual.

Un byte no dice por sí mismo qué es. El programa que lo lee decide si es un número, una letra o parte de una imagen.

Construiremos un **inspector** que muestra varias lecturas de un mismo byte.

### 2. El fundamento

Un byte es un patrón de 8 bits, con valor sin signo entre 0 y 255. Podemos interpretarlo así:

- **Sin signo:** el propio valor.
- **Con signo:** si es 128 o más, se resta 256.
- **Hex:** dos dígitos, `v DIV 16` y `v MOD 16`.
- **ASCII visible:** si está entre 32 y 126.

¿Por qué se resta 256? El bit izquierdo pesa 128 sin signo y -128 con signo. La diferencia entre ambos es 256.

Al significado que un programa asigna a unos bits lo asociamos con el **tipo de dato**.

### 3. Esquema visual

```text
                  [ 01000001 ]
                       |
      +----------+-----+----+----------+
      |          |          |          |
      v          v          v          v
  sin signo  con signo     hex       ASCII
     65          65         41        "A"
```

Con el primer bit en 1, las lecturas cambian:

```text
                  [ 11011011 ]
                       |
      +----------+-----+----+----------+
      |          |          |          |
      v          v          v          v
  sin signo  con signo     hex       ASCII
     219        -37         DB     no es ASCII
```

### 4. Pseudocódigo paso a paso

`TEXTO_ASCII(v)` es una operación ya disponible que devuelve el carácter del código `v`. Reutilizamos `DecimalABinario` de 1.9.

```pseudo
FUNCION Rellenar(s, ancho)     // ceros izq
  MIENTRAS LONGITUD(s) < ancho HACER // corto
    s <- UNIR("0", s)          // agrega cero
  FIN MIENTRAS                 // repite
  DEVOLVER s                   // completo
FIN FUNCION                    // cierra

FUNCION Inspeccionar(v)        // v: 0..255
  digitos <- "0123456789ABCDEF" // simbolos
  b <- DecimalABinario(v)      // binario
  b <- Rellenar(b, 8)          // 8 bits
  // une los dos digitos hex
  h <- UNIR(digitos[v DIV 16], // 1er digito
            digitos[v MOD 16]) // 2do digito
  SI v >= 128 ENTONCES         // bit alto?
    s <- v - 256               // negativo
  SINO                         // bit alto 0
    s <- v                     // igual
  FIN SI                       // fin prueba
  SI v >= 32 AND v <= 126 ENTONCES // visible?
    car <- TEXTO_ASCII(v)      // su letra
  SINO                         // no visible
    car <- "(ninguno)"         // aviso
  FIN SI                       // fin prueba
  ESCRIBIR b, h, v, s, car     // informe
FIN FUNCION                    // cierra
```

Usamos `DIV 16` y `MOD 16` en lugar de `DecimalAHex` para obtener siempre dos dígitos.

### 5. Traza de ejecución

```text
 variable    v = 65       v = 219
 ---------   ----------   ------------
 binario     "1000001"    "11011011"
 b (8 bits)  "01000001"   "11011011"
 v DIV 16    4            13
 v MOD 16    1            11
 h           "41"         "DB"
 v >= 128    no           si
 s           65           -37
 visible     si           no
 car         "A"          "(ninguno)"
```

El 219 es el mismo patrón que obtuviste como -37 en la sección 1.11. Los bits no cambiaron: cambió la lectura.

### 6. Reto práctico

Reto final del módulo. Alguien ocultó una palabra de dos letras ASCII. Aplicó XOR, bit a bit, entre cada byte y la clave 42. Recibes los bytes **121** y **99**.

"Bit a bit" significa aplicar XOR por separado a cada columna de los dos bytes.

Recupera la palabra y explica por qué el método funciona.

#### Solución

La clave 42 en binario es `00101010`. Como `(A XOR K) XOR K = A`, aplicamos la misma clave otra vez.

Primer byte:

```text
       01111001   (121)
   XOR 00101010   (42)
   ------------
       01010011   = 64+16+2+1 = 83
```

Segundo byte:

```text
       01100011   (99)
   XOR 00101010   (42)
   ------------
       01001001   = 64+8+1 = 73
```

83 es `S` y 73 es `I`. La palabra oculta es **"SI"**.

El método usa las propiedades de 1.6: la clave consigo misma se anula y combinar con cero no cambia nada.

Advertencia: un XOR con una clave tan corta es un ejercicio didáctico. **No protege información real.** Para eso existen bibliotecas de criptografía revisadas por especialistas.

## Cierre del Módulo 1

Has recorrido mucho camino desde cero. Comprueba que puedes explicar cada punto con tus propias palabras:

- [ ] Qué es un algoritmo y sus propiedades.
- [ ] Qué hacen la CPU y la memoria.
- [ ] Los cuatro pilares del pensamiento computacional.
- [ ] Las tablas de NOT, AND, OR y XOR.
- [ ] Por qué importan los paréntesis.
- [ ] Convertir entre decimal y binario.
- [ ] Sumar bytes y detectar desbordamiento.
- [ ] Usar el complemento a dos.
- [ ] Convertir entre binario y hex.
- [ ] La diferencia entre Unicode y UTF-8.
- [ ] Por qué 0.1 no es exacto en binario.
- [ ] Por qué un byte necesita contexto.

Si algún punto te cuesta, vuelve a su sección y rehaz la traza en papel sin mirar. Esa es la práctica que más rinde.

La idea que une todo el módulo es esta: una máquina ejecuta pasos precisos sobre patrones de bits, y nosotros definimos qué significan.

---

---

[← Anterior](00-antes-de-empezar.md) · [Índice](README.md) · [Siguiente →](02-modulo-2-matematicas-discretas-para-programadores.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
