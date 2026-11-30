[← Anterior](01-modulo-1-pensamiento-computacional-y-logica-pura.md) · [Índice](README.md) · [Siguiente →](03-modulo-3-algoritmia-fundamental-y-control-de-flujo.md)

# Módulo 2: Matemáticas Discretas para Programadores

Las **matemáticas discretas** estudian cosas que se pueden contar una por una: valores de verdad, enteros, listas, conjuntos. Son las matemáticas naturales de una computadora.

La ruta de este módulo:

```text
 +---------------------------+
 | Algebra y logica          | 2.1 - 2.5
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Conjuntos y funciones     | 2.6 - 2.10
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Contar y probabilidad     | 2.11 - 2.14
 +---------------------------+
```

## 2.1 Álgebra booleana: axiomas

### 1. Concepto intuitivo

En la escuela aprendiste reglas para reordenar cuentas: 2 + 3 es igual a 3 + 2. La lógica también tiene reglas así.

Con ellas puedes cambiar la forma de una condición sin cambiar su significado. Es como decir la misma idea con menos palabras.

El **álgebra booleana** es el conjunto de esas reglas para operar con verdadero y falso.

### 2. El fundamento

Un **axioma** es una regla que se toma como punto de partida. Una **ley** o teorema se deduce de los axiomas.

El matemático E. V. Huntington mostró que bastan pocos axiomas. Para todo `A`, `B` y `C`:

**Conmutativa:** el orden no importa.

```text
 A OR B  = B OR A
 A AND B = B AND A
```

**Distributiva:** cada operador reparte sobre el otro.

```text
 A AND (B OR C) = (A AND B) OR (A AND C)
 A OR (B AND C) = (A OR B) AND (A OR C)
```

La segunda no tiene equivalente en la aritmética: `2 + (3*4)` no es `(2+3) * (2+4)`.

**Identidad:** existe un valor que no cambia nada.

```text
 A OR F  = A
 A AND V = A
```

**Complemento:** cada valor tiene su opuesto.

```text
 A OR (NOT A)  = V
 A AND (NOT A) = F
```

De ellos se deducen otras leyes de uso diario:

- **Dominancia:** `A OR V = V` y `A AND F = F`.
- **Idempotencia:** `A OR A = A` y `A AND A = A`.
- **Asociativa:** `(A OR B) OR C = A OR (B OR C)`, y lo mismo con AND.
- **Doble negación:** `NOT (NOT A) = A`.

El **principio de dualidad** dice: si en una ley válida cambias AND por OR y V por F (y al revés), obtienes otra ley válida.

Aquí podemos demostrar con certeza total revisando todos los casos. Eso se llama **demostración por exhaustión**.

Así se deduce la idempotencia de OR usando solo axiomas:

```text
 A = A OR F                 (identidad)
   = A OR (A AND NOT A)     (complemento)
   = (A OR A) AND (A OR NOT A)  (distrib.)
   = (A OR A) AND V         (complemento)
   = A OR A                 (identidad)
```

### 3. Esquema visual

La distributiva como circuitos. Los dos hacen lo mismo:

```text
 A AND (B OR C)

            +--[ B ]--+
 o--[ A ]---+         +---o
            +--[ C ]--+

 (A AND B) OR (A AND C)

     +--[ A ]--[ B ]--+
 o---+                +---o
     +--[ A ]--[ C ]--+
```

El primer circuito usa 3 interruptores y el segundo, 4. Cambiar la forma puede ahorrar piezas.

### 4. Pseudocódigo paso a paso

Un programa que comprueba la distributiva de OR sobre AND en los 8 casos.

```pseudo
ALGORITMO ProbarDistributiva    // nombre
INICIO                          // empieza
  v <- [FALSO, VERDADERO]       // valores
  fallos <- 0                   // contador
  PARA i <- 0 HASTA 1 HACER     // valores A
    PARA j <- 0 HASTA 1 HACER   // valores B
      PARA k <- 0 HASTA 1 HACER // valores C
        A <- v[i]               // toma A
        B <- v[j]               // toma B
        C <- v[k]               // toma C
        izq <- A OR (B AND C)   // lado 1
        der <- (A OR B) AND (A OR C) // 2
        SI izq <> der ENTONCES  // difieren?
          fallos <- fallos + 1  // anota
        FIN SI                  // fin prueba
      FIN PARA                  // otra C
    FIN PARA                    // otra B
  FIN PARA                      // otra A
  ESCRIBIR fallos               // 0 = vale
FIN                             // termina
```

### 5. Traza de ejecución

```text
  A B C | B.C | izq | A+B  A+C | der | fallos
 -------+-----+-----+----------+-----+------
  F F F |  F  |  F  |  F    F  |  F  |  0
  F F V |  F  |  F  |  F    V  |  F  |  0
  F V F |  F  |  F  |  V    F  |  F  |  0
  F V V |  V  |  V  |  V    V  |  V  |  0
  V F F |  F  |  V  |  V    V  |  V  |  0
  V F V |  F  |  V  |  V    V  |  V  |  0
  V V F |  F  |  V  |  V    V  |  V  |  0
  V V V |  V  |  V  |  V    V  |  V  |  0
 salida: 0
```

En las cabeceras abreviamos: el punto es AND y el signo `+` es OR. Es la notación clásica del álgebra booleana.

Como las columnas `izq` y `der` coinciden en las 8 filas, la ley queda demostrada.

### 6. Reto práctico

Comprueba con una tabla que `A OR (A AND V)` es igual a `A`. Después escribe la ley **dual** de `A OR V = V`.

#### Solución

Por identidad, `A AND V` es `A`. Queda `A OR A`, que por idempotencia es `A`.

```text
  A | A AND V | A OR (A AND V)
 ---+---------+---------------
  F |    F    |       F
  V |    V    |       V
```

La última columna es igual a la primera.

Para el dual de `A OR V = V`, cambia OR por AND y V por F. Resulta `A AND F = F`. Es la otra ley de dominancia.

## 2.2 Las leyes de De Morgan

### 1. Concepto intuitivo

"No es cierto que tenga llaves **y** cartera." ¿Qué significa? Que me falta al menos una: no tengo llaves **o** no tengo cartera.

"No quiero ni café **ni** té." Es decir: no quiero café **y** no quiero té.

Al negar una frase, el "y" se convierte en "o", y al revés.

### 2. El fundamento

Las **leyes de De Morgan** son:

```text
 NOT (A AND B) = (NOT A) OR (NOT B)
 NOT (A OR B)  = (NOT A) AND (NOT B)
```

La receta tiene tres pasos:

1. Niega cada parte.
2. Cambia AND por OR, o OR por AND.
3. Conserva la agrupación con paréntesis.

Se extienden a cualquier cantidad de términos: negar un AND de muchas partes da un OR de sus negaciones.

Las comparaciones también tienen su opuesto exacto:

- Lo contrario de `x < n` es `x >= n`.
- Lo contrario de `x > n` es `x <= n`.
- Lo contrario de `x = n` es `x <> n`.

El error clásico es creer que lo contrario de `x > n` es `x < n`. Olvida el caso `x = n`.

Esto sirve mucho en bucles. Si quieres repetir **hasta** que se cumpla `P`, debes escribir `MIENTRAS NOT P`.

### 3. Esquema visual

Imagina el rango válido del 1 al 10:

```text
       invalido      valido       invalido
 <---------------|=============|----------->
               1               10

 valido:   x >= 1  AND  x <= 10
 invalido: x <  1  OR   x >  10
```

La negación, paso a paso:

```text
 NOT (  P  AND  Q  )
        |    |    |
        v    v    v
     NOT P  OR  NOT Q
```

### 4. Pseudocódigo paso a paso

Pediremos un número del 1 al 10 y rechazaremos los demás. `datos` simula lo que teclea la persona.

```pseudo
ALGORITMO PedirNumero          // nombre
INICIO                         // empieza
  datos <- [0, 11, 10]         // intentos
  i <- 0                       // cual toca
  x <- datos[i]                // primer dato
  // se repite mientras NO sea valido
  MIENTRAS x < 1 OR x > 10 HACER
    ESCRIBIR "Fuera de rango"  // avisa
    i <- i + 1                 // siguiente
    x <- datos[i]              // nuevo dato
  FIN MIENTRAS                 // repite
  ESCRIBIR x                   // aceptado
FIN                            // termina
```

El ejemplo supone que la lista contiene al final un valor válido. Con una persona real, `LEER x` reemplazaría a la lista.

### 5. Traza de ejecución

```text
  i   x   x < 1  x > 10  OR  accion
 ---  --  -----  ------  --  --------------
  0    0    V      F     V   rechaza
  1   11    F      V     V   rechaza
  2   10    F      F     F   sale del bucle
 salida: Fuera de rango, Fuera de rango, 10
```

El 10 se acepta porque está en el límite y la condición de rechazo es `x > 10`, no `x >= 10`.

Probar los límites (0, 1, 10 y 11) es la mejor forma de cazar errores de rango.

### 6. Reto práctico

Niega la expresión `(a OR NOT b) AND c` y deja los NOT pegados a las letras. Después niega `edad >= 18 AND saldo > 0`.

#### Solución

Primero se niega el AND exterior:

```text
 NOT ((a OR NOT b) AND c)
 = NOT (a OR NOT b) OR NOT c
```

Después se niega el OR interior y se quita la doble negación:

```text
 = (NOT a AND NOT NOT b) OR NOT c
 = (NOT a AND b) OR NOT c
```

La segunda negación es `edad < 18 OR saldo <= 0`. Cada comparación se cambió por su opuesto exacto y el AND pasó a OR.

## 2.3 Simplificar condiciones

### 1. Concepto intuitivo

"Entra si es socio, o si es socio y trae gorra." La gorra no importa: basta ser socio.

Las condiciones enredadas esconden errores. **Simplificar** es hallar una expresión más corta que dé siempre el mismo resultado.

### 2. El fundamento

Tres leyes muy útiles:

```text
 Absorcion:
   A OR (A AND B)  = A
   A AND (A OR B)  = A

 Complemento combinado:
   (A AND B) OR (A AND NOT B) = A

 Eliminacion:
   A OR (NOT A AND B) = A OR B
```

La del complemento combinado se demuestra así:

```text
 (A AND B) OR (A AND NOT B)
 = A AND (B OR NOT B)       (distributiva)
 = A AND V                  (complemento)
 = A                        (identidad)
```

**Formas normales.** A partir de cualquier tabla de verdad se puede construir una expresión:

- **Forma normal disyuntiva (FND):** un OR de grupos AND. Se hace un grupo por cada fila que da V.
- **Forma normal conjuntiva (FNC):** un AND de grupos OR. Se hace un grupo por cada fila que da F.

Cada grupo AND de la FND que menciona todas las variables se llama **minitérmino**. Si la tabla no tiene ninguna fila V, la expresión es simplemente F.

**Mapa de Karnaugh.** Es una tabla de verdad reacomodada. Las columnas van en el orden 00, 01, 11, 10, para que dos casillas vecinas difieran en un solo bit.

Reglas para agrupar los unos:

- Grupos rectangulares de 1, 2, 4 u 8 casillas.
- Lo más grandes posible.
- Todos los unos deben quedar cubiertos.
- Se permite solaparlos.
- Los bordes opuestos también son vecinos.

En cada grupo se eliminan las variables que cambian y se conservan las que permanecen fijas.

### 3. Esquema visual

Función **mayoría**: vale 1 si al menos dos de `A`, `B`, `C` valen 1.

```text
            BC
          00   01   11   10
        +----+----+----+----+
  A = 0 |  0 |  0 |  1 |  0 |
        +----+----+----+----+
  A = 1 |  0 |  1 |  1 |  1 |
        +----+----+----+----+
```

Los tres grupos de dos casillas:

```text
 columna 11 (las dos filas) -> B AND C
 fila A=1, columnas 01 y 11 -> A AND C
 fila A=1, columnas 11 y 10 -> A AND B
```

Resultado: `(A AND B) OR (A AND C) OR (B AND C)`.

### 4. Pseudocódigo paso a paso

Compararemos la forma larga (cuatro minitérminos) con la corta. Aquí 1 es V.

```pseudo
FUNCION Larga(A, B, C)          // FND
  m3 <- NOT A AND B AND C       // 011
  m5 <- A AND NOT B AND C       // 101
  m6 <- A AND B AND NOT C       // 110
  m7 <- A AND B AND C           // 111
  DEVOLVER m3 OR m5 OR m6 OR m7 // alguno
FIN FUNCION                     // cierra

FUNCION Corta(A, B, C)          // Karnaugh
  x <- A AND B                  // par 1
  y <- A AND C                  // par 2
  z <- B AND C                  // par 3
  DEVOLVER x OR y OR z          // alguno
FIN FUNCION                     // cierra
```

Para convencerse, se llama a las dos funciones con las 8 combinaciones, igual que en 2.1.

### 5. Traza de ejecución

```text
  A B C | Larga | x  y  z | Corta
 -------+-------+---------+------
  0 0 0 |   0   | 0  0  0 |  0
  0 0 1 |   0   | 0  0  0 |  0
  0 1 0 |   0   | 0  0  0 |  0
  0 1 1 |   1   | 0  0  1 |  1
  1 0 0 |   0   | 0  0  0 |  0
  1 0 1 |   1   | 0  1  0 |  1
  1 1 0 |   1   | 1  0  0 |  1
  1 1 1 |   1   | 1  1  1 |  1
```

Las columnas `Larga` y `Corta` son idénticas. La versión corta usa menos operaciones y se lee mejor.

La más corta no siempre es la más clara. En el código real, elige la forma que un compañero entienda sin dudar, o dale un nombre: `hay_mayoria`.

### 6. Reto práctico

Una función vale 1 en las filas `ABC` = 000, 010, 100, 110 y 111. Simplifícala con un mapa de Karnaugh.

#### Solución

```text
            BC
          00   01   11   10
        +----+----+----+----+
  A = 0 |  1 |  0 |  0 |  1 |
        +----+----+----+----+
  A = 1 |  1 |  0 |  1 |  1 |
        +----+----+----+----+
```

Las columnas 00 y 10 están en bordes opuestos, así que son vecinas. Forman un grupo de 4 donde solo `C` queda fija en 0: `NOT C`.

Queda el uno de 111. Se agrupa con 110, donde `A` y `B` quedan fijas en 1: `A AND B`.

El resultado es **`(NOT C) OR (A AND B)`**. Comprobación en 111: `NOT C` es 0, pero `A AND B` es 1.

## 2.4 Implicación y equivalencia

### 1. Concepto intuitivo

"Si llueve, llevo paraguas." Es una promesa. ¿Cuándo la rompo? Solo cuando llueve y **no** llevo paraguas.

Si no llueve, no he roto nada, lleve o no lleve paraguas. La promesa no decía qué haría sin lluvia.

### 2. El fundamento

La **implicación** `P -> Q` se lee "si P, entonces Q". `P` es la **hipótesis** y `Q`, la **conclusión**.

```text
  P  Q | P -> Q
 ------+-------
  F  F |   V
  F  V |   V
  V  F |   F
  V  V |   V
```

Es equivalente a `(NOT P) OR Q`. Cuando `P` es falsa, se dice que la implicación es verdadera **por vacuidad**.

No expresa causa. Solo describe qué combinaciones de verdad permite.

Su negación es `P AND (NOT Q)`: justo el caso que rompe la promesa.

De `P -> Q` salen otras tres frases:

- **Recíproca:** `Q -> P`.
- **Inversa:** `NOT P -> NOT Q`.
- **Contrarrecíproca:** `NOT Q -> NOT P`.

La original **equivale** a la contrarrecíproca. La recíproca equivale a la inversa. Pero la original **no** equivale a la recíproca.

La **equivalencia** o bicondicional, `P <-> Q`, se lee "P si y solo si Q". Es verdadera cuando ambas tienen el mismo valor. Es lo contrario de XOR.

No confundas la implicación con el `SI` del pseudocódigo. `P -> Q` es un valor de verdad; `SI` es una orden que ejecuta instrucciones.

### 3. Esquema visual

```text
      P -> Q  <==equivale==>  no Q -> no P
        |                          |
        | reciproca                |
        v                          v
      Q -> P  <==equivale==>  no P -> no Q
```

Visto como zonas: todo lo que está en P está dentro de Q.

```text
 +-------------------------------+
 | universo                      |
 |   +-----------------------+   |
 |   | Q: numeros pares      |   |
 |   |   +---------------+   |   |
 |   |   | P: mult. de 4 |   |   |
 |   |   +---------------+   |   |
 |   +-----------------------+   |
 +-------------------------------+
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Implica(p, q)          // p -> q
  DEVOLVER (NOT p) OR q        // definicion
FIN FUNCION                    // cierra

v <- [FALSO, VERDADERO]        // valores
PARA i <- 0 HASTA 1 HACER      // valores P
  PARA j <- 0 HASTA 1 HACER    // valores Q
    P <- v[i]                  // toma P
    Q <- v[j]                  // toma Q
    orig <- Implica(P, Q)      // original
    reci <- Implica(Q, P)      // reciproca
    inve <- Implica(NOT P, NOT Q) // inversa
    contra <- Implica(NOT Q, NOT P) // cr
    // muestra una fila
    ESCRIBIR orig, reci, inve, contra
  FIN PARA                     // otra Q
FIN PARA                       // otra P
// la linea ESCRIBIR muestra una fila
```

### 5. Traza de ejecución

```text
  P  Q | orig  reci  inve  contra
 ------+-------------------------
  F  F |  V     V     V      V
  F  V |  V     F     F      V
  V  F |  F     V     V      F
  V  V |  V     V     V      V
```

Mira las columnas: `orig` coincide con `contra`, y `reci` coincide con `inve`. En cambio, `orig` y `reci` difieren en dos filas.

### 6. Reto práctico

Frase: "Si un entero es múltiplo de 4, entonces es par". Escribe su recíproca y su contrarrecíproca. ¿Cuáles son verdaderas para todos los enteros?

#### Solución

- **Original:** verdadera. Si `n = 4k`, entonces `n = 2 * (2k)`, que es par.
- **Recíproca:** "si es par, es múltiplo de 4". Es falsa: 6 es par y no es múltiplo de 4.
- **Contrarrecíproca:** "si no es par, no es múltiplo de 4". Es verdadera.

El 6 es un **contraejemplo**. Para demostrar que una afirmación general es falsa, basta con uno. Para demostrar que es verdadera, unos cuantos ejemplos no bastan.

## 2.5 Predicados y cuantificadores

### 1. Concepto intuitivo

"Es mayor de edad" no es verdadero ni falso hasta que sabes de quién se habla. Es una frase con un hueco.

Además, solemos hablar de grupos: "**todos** aprobaron" o "**alguien** aprobó".

### 2. El fundamento

Un **predicado** es una afirmación con variables. `P(x)` produce V o F cuando se le da un valor a `x`. El conjunto de valores posibles es el **dominio**.

Los **cuantificadores** convierten un predicado en una proposición:

- **Universal:** "para todo x, P(x)". Es V si P se cumple en cada elemento.
- **Existencial:** "existe x tal que P(x)". Es V si se cumple en al menos uno.

En un dominio finito, "para todo" es un AND gigante y "existe" es un OR gigante.

Con un dominio **vacío**, "para todo" es V y "existe" es F. No hay ningún elemento que rompa la regla, ni ninguno que la cumpla.

Las negaciones siguen a De Morgan:

```text
 NOT (para todo x: P(x))
     = existe x: NOT P(x)

 NOT (existe x: P(x))
     = para todo x: NOT P(x)
```

El **orden** de cuantificadores distintos importa. "Para toda cerradura existe una llave" no dice lo mismo que "existe una llave para todas las cerraduras".

Al programar, cada cuantificador es un bucle que puede **terminar antes**: basta un contraejemplo para "para todo" y un ejemplo para "existe".

### 3. Esquema visual

```text
 notas:   [ 75 ]  [ 88 ]  [ 52 ]  [ 90 ]
 >= 60?      V       V       F       V
                             ^
                             |
        "para todo" se detiene aqui: F

 "existe" se detiene en la primera V:
             ^
             |  resultado: V
```

### 4. Pseudocódigo paso a paso

`DEVOLVER` dentro de un bucle termina la función en ese mismo instante.

```pseudo
FUNCION TodosAprueban(notas)     // para todo
  fin <- LONGITUD(notas) - 1     // ultimo
  PARA i <- 0 HASTA fin HACER    // recorre
    SI notas[i] < 60 ENTONCES    // falla?
      DEVOLVER FALSO             // basta uno
    FIN SI                       // fin prueba
  FIN PARA                       // siguiente
  DEVOLVER VERDADERO             // ninguno
FIN FUNCION                      // cierra

FUNCION AlguienAprueba(notas)    // existe
  fin <- LONGITUD(notas) - 1     // ultimo
  PARA i <- 0 HASTA fin HACER    // recorre
    SI notas[i] >= 60 ENTONCES   // cumple?
      DEVOLVER VERDADERO         // basta uno
    FIN SI                       // fin prueba
  FIN PARA                       // siguiente
  DEVOLVER FALSO                 // ninguno
FIN FUNCION                      // cierra
```

Si la lista está vacía, `LONGITUD - 1` vale -1 y el bucle `PARA` no se ejecuta. Se devuelve el valor correcto para el dominio vacío.

### 5. Traza de ejecución

`TodosAprueban([75, 88, 52, 90])`:

```text
  i  notas[i]  notas[i] < 60?  accion
 --- --------  --------------  -----------
  0     75          F          sigue
  1     88          F          sigue
  2     52          V          devuelve F
```

El índice 3 nunca se revisa.

`AlguienAprueba([75, 88, 52, 90])`:

```text
  i  notas[i]  notas[i] >= 60?  accion
 --- --------  ---------------  ----------
  0     75           V          devuelve V
```

### 6. Reto práctico

(a) Niega en español: "todos los sensores responden". (b) Con `t = [5, 12, 8]`, evalúa "existe x < 0" y "para todo x > 0".

#### Solución

(a) "**Existe** al menos un sensor que **no** responde." No es "ningún sensor responde": eso es mucho más fuerte.

(b) Se revisa cada elemento:

```text
  x    x < 0   x > 0
 ----  -----   -----
   5     F       V
  12     F       V
   8     F       V
```

"Existe x < 0" es **F**, porque ninguna fila da V. "Para todo x > 0" es **V**, porque todas las filas dan V.

## 2.6 Conjuntos: pertenencia e inclusión

### 1. Concepto intuitivo

Un **conjunto** es una colección de cosas distintas en la que solo importa quién está. No importa el orden ni cuántas veces lo nombres.

Piensa en la lista de invitados de la puerta: o estás, o no estás. Que tu nombre aparezca dos veces no te hace dos personas.

### 2. El fundamento

Los elementos se escriben entre llaves: `A = {2, 4, 6}`.

- **Pertenencia:** `4 en A` es V; `5 en A` es F.
- **Conjunto vacío:** `{}` no tiene elementos.
- **Cardinalidad:** `|A|` es la cantidad de elementos. Aquí `|A| = 3`.
- **Subconjunto:** `A` está incluido en `B` si **todo** elemento de `A` está en `B`.
- **Igualdad:** `A = B` si cada uno está incluido en el otro.

Por tanto, `{1, 2}`, `{2, 1}` y `{2, 1, 1}` son el mismo conjunto.

La inclusión se define con una implicación: para todo `x`, si `x` está en `A`, entonces está en `B`.

De ahí sale algo curioso: el vacío es subconjunto de **todo** conjunto. No tiene ningún elemento que pueda fallar.

No confundas pertenecer con estar incluido: `2` pertenece a `{1, 2}`, mientras que `{2}` está incluido en él.

El **conjunto potencia** es el conjunto de todos los subconjuntos. Si `|A| = n`, tiene `2^n` miembros: cada elemento puede entrar o quedarse fuera.

### 3. Esquema visual

```text
 +---------------------------+
 | B = {1, 2, 3, 4}          |
 |                           |
 |    1        3             |
 |      +---------------+    |
 |      | A = {2, 4}    |    |
 |      |    2     4    |    |
 |      +---------------+    |
 +---------------------------+

 A esta incluido en B.
```

### 4. Pseudocódigo paso a paso

Representamos un conjunto como una lista sin repetidos.

```pseudo
FUNCION Pertenece(x, S)         // x en S?
  fin <- LONGITUD(S) - 1        // ultimo
  PARA i <- 0 HASTA fin HACER   // recorre
    SI S[i] = x ENTONCES        // hallado?
      DEVOLVER VERDADERO        // si esta
    FIN SI                      // fin prueba
  FIN PARA                      // siguiente
  DEVOLVER FALSO                // no esta
FIN FUNCION                     // cierra

FUNCION EsSubconjunto(A, B)     // A en B?
  fin <- LONGITUD(A) - 1        // ultimo
  PARA i <- 0 HASTA fin HACER   // cada de A
    // busca A[i] dentro de B
    SI NOT Pertenece(A[i], B) ENTONCES
      DEVOLVER FALSO            // uno falta
    FIN SI                      // fin prueba
  FIN PARA                      // siguiente
  DEVOLVER VERDADERO            // todos
FIN FUNCION                     // cierra
// la prueba del SI busca A[i] dentro de B
```

`EsSubconjunto` es un "para todo" y `Pertenece` es un "existe". Son los dos patrones de 2.5.

### 5. Traza de ejecución

`EsSubconjunto([2, 4], [1, 2, 3, 4])`:

```text
  i  A[i]  comparaciones en B   halla?
 --- ----  -------------------  ------
  0    2   1 no, 2 si             V
  1    4   1, 2, 3 no, 4 si       V
 devuelve: V
```

Al revés, `EsSubconjunto(B, A)` falla en el primer elemento: el 1 no está en `[2, 4]`.

### 6. Reto práctico

(a) Escribe el conjunto potencia de `{a, b, c}`. (b) ¿Es `{}` subconjunto de `{a}`? ¿Pertenece a `{a}`?

#### Solución

(a) Hay 2^3 = 8 subconjuntos. Se pueden generar contando en binario: un 1 significa "incluir".

```text
 abc   subconjunto
 ---   -----------
 000   {}
 001   {c}
 010   {b}
 011   {b, c}
 100   {a}
 101   {a, c}
 110   {a, b}
 111   {a, b, c}
```

(b) `{}` **sí** es subconjunto de `{a}`. Pero **no** pertenece a `{a}`, porque el único elemento de ese conjunto es `a`.

## 2.7 Operaciones entre conjuntos

### 1. Concepto intuitivo

Tienes dos listas: quienes saben nadar y quienes saben andar en bici. Puedes preguntar quién sabe alguna de las dos cosas, quién sabe ambas o quién solo nada.

Cada pregunta es una **operación entre conjuntos** y produce un conjunto nuevo.

### 2. El fundamento

Cada operación es un operador lógico aplicado a la pertenencia:

- **Unión** `A U B`: está en A **OR** en B.
- **Intersección** `A n B`: está en A **AND** en B.
- **Diferencia** `A - B`: está en A **AND NOT** en B.
- **Diferencia simétrica:** está en A **XOR** en B.

El **complemento** de `A` contiene todo lo que **no** está en `A`. Solo tiene sentido respecto de un **universo** `U` definido: es `U - A`.

Por eso De Morgan también vale: el complemento de una unión es la intersección de los complementos, y viceversa.

Dos conjuntos son **disjuntos** si su intersección es vacía.

Para contar una unión se usa el **principio de inclusión-exclusión**:

```text
 |A U B| = |A| + |B| - |A n B|
```

Se resta la intersección porque se había contado dos veces.

El **producto cartesiano** `A x B` es el conjunto de todos los **pares ordenados** `(a, b)`. Su tamaño es `|A| * |B|`. En un par, el orden sí importa.

### 3. Esquema visual

Diagrama de Venn dibujado con cajas:

```text
 +-----------------+
 | A           +---+-------------+
 |             |   |           B |
 |   solo A    |A n|   solo B    |
 |             | B |             |
 |             |   |             |
 +-------------+---+             |
               +-----------------+

 union        = las tres zonas
 interseccion = la zona central
 A - B        = solo A
 dif. simetr. = solo A y solo B
```

Un producto cartesiano es una cuadrícula:

```text
        x         y
   +---------+---------+
 1 |  (1,x)  |  (1,y)  |
   +---------+---------+
 2 |  (2,x)  |  (2,y)  |
   +---------+---------+
```

### 4. Pseudocódigo paso a paso

Reutilizamos `Pertenece` de 2.6. Las entradas no tienen repetidos.

```pseudo
FUNCION Interseccion(A, B)      // en ambos
  R <- []                       // vacio
  fin <- LONGITUD(A) - 1        // ultimo
  PARA i <- 0 HASTA fin HACER   // recorre A
    SI Pertenece(A[i], B) ENTONCES // en B?
      AGREGAR(R, A[i])          // guarda
    FIN SI                      // fin prueba
  FIN PARA                      // siguiente
  DEVOLVER R                    // resultado
FIN FUNCION                     // cierra

FUNCION Union(A, B)             // en alguno
  R <- []                       // vacio
  // recorre la lista A
  PARA i <- 0 HASTA LONGITUD(A) - 1 HACER
    AGREGAR(R, A[i])            // copia A
  FIN PARA                      // siguiente
  // recorre la lista B
  PARA j <- 0 HASTA LONGITUD(B) - 1 HACER
    // evita repetidos
    SI NOT Pertenece(B[j], A) ENTONCES
      AGREGAR(R, B[j])          // solo nuevo
    FIN SI                      // fin prueba
  FIN PARA                      // siguiente
  DEVOLVER R                    // resultado
FIN FUNCION                     // cierra
// cada PARA de Union recorre una lista;
// el SI evita agregar repetidos
```

### 5. Traza de ejecución

Con `A = [1, 2, 3]` y `B = [3, 4]`. Primero la intersección:

```text
  i  A[i]  en B?   R
 --- ----  -----  ----
  0    1     F    []
  1    2     F    []
  2    3     V    [3]
```

Ahora la unión. Tras copiar `A`, `R` es `[1, 2, 3]`:

```text
  j  B[j]  en A?   R
 --- ----  -----  -------------
  0    3     V    [1, 2, 3]
  1    4     F    [1, 2, 3, 4]
```

Comprobación: `|A U B| = 3 + 2 - 1 = 4`.

### 6. Reto práctico

Sea `U = {1..8}`, `A = {1,2,3,4}` y `B = {3,4,5}`. Halla la unión, intersección, `A - B`, diferencia simétrica y complemento de la unión.

#### Solución

```text
 A U B          = {1,2,3,4,5}
 A n B          = {3,4}
 A - B          = {1,2}
 dif. simetrica = {1,2,5}
 compl(A U B)   = {6,7,8}
```

Comprobemos De Morgan:

```text
 compl(A)          = {5,6,7,8}
 compl(B)          = {1,2,6,7,8}
 compl(A) n compl(B) = {6,7,8}
```

Coincide con el complemento de la unión. Además, `|A U B| = 4 + 3 - 2 = 5`.

## 2.8 Conjuntos y datos

### 1. Concepto intuitivo

Cuando buscas "libros de ficción disponibles" en una biblioteca estás cruzando conjuntos. Gran parte del trabajo con datos consiste en filtrar, quitar repetidos y combinar.

### 2. El fundamento

**Un tipo de dato se puede ver como un conjunto de valores posibles** (junto con las operaciones que admite).

- Booleano: `{F, V}`, 2 valores.
- Byte sin signo: `{0, ..., 255}`, 256 valores.

Un **registro** agrupa varios campos. Sus valores posibles forman un producto cartesiano, así que los tamaños se multiplican.

Un tipo que es "una cosa **o** la otra", distinguiendo cuál, suma los tamaños. Se llama **tipo suma** o unión etiquetada.

Un **filtro** construye un subconjunto: "los x de S que cumplen P(x)". En matemáticas se escribe `{x en S : P(x)}`.

Distingue tres colecciones:

- **Conjunto:** sin repetidos y sin orden.
- **Multiconjunto:** admite repetidos, sin orden.
- **Lista:** admite repetidos y tiene orden.

Una **combinación de tablas** (en bases de datos, *join*) equivale a formar el producto cartesiano y filtrar los pares que coinciden en un campo. Las bases de datos reales usan formas más rápidas, pero el significado es ese.

### 3. Esquema visual

```text
 Tipo registro: (activo, nivel)

 activo = {F, V}      nivel = {0, 1, 2}

 valores posibles = 2 * 3 = 6

 (F,0) (F,1) (F,2)
 (V,0) (V,1) (V,2)

 Tuberia de datos:

 [todos] -> [filtro] -> [sin repetidos]
```

Una combinación:

```text
 alumnos            clubes
 (1, "Ana")         (1, "ajedrez")
 (2, "Leo")         (1, "musica")
 (3, "Sol")         (3, "ajedrez")
        \              /
         unir donde el id coincide
```

### 4. Pseudocódigo paso a paso

Quitar duplicados conservando el orden de la primera aparición. Reutilizamos `Pertenece`.

```pseudo
FUNCION SinDuplicados(lista)    // entrada
  vistos <- []                  // conjunto
  fin <- LONGITUD(lista) - 1    // ultimo
  PARA i <- 0 HASTA fin HACER   // recorre
    x <- lista[i]               // actual
    // es un valor nuevo?
    SI NOT Pertenece(x, vistos) ENTONCES
      AGREGAR(vistos, x)        // nuevo
    FIN SI                      // fin prueba
  FIN PARA                      // siguiente
  DEVOLVER vistos               // resultado
FIN FUNCION                     // cierra
// el SI deja pasar solo valores nuevos
```

Esta versión es fácil de entender, pero se vuelve lenta con listas grandes. En el Módulo 4 las tablas hash la acelerarán.

### 5. Traza de ejecución

`SinDuplicados([3, 1, 3, 2, 1])`:

```text
  i  x  esta en vistos?  vistos
 --- -- ---------------  ---------
  0  3         F         [3]
  1  1         F         [3, 1]
  2  3         V         [3, 1]
  3  2         F         [3, 1, 2]
  4  1         V         [3, 1, 2]
 devuelve: [3, 1, 2]
```

En cada vuelta se cumple el invariante: `vistos` contiene, sin repetir, todo lo revisado hasta ahora.

### 6. Reto práctico

(a) ¿Cuántos valores tiene un registro `(booleano, byte)`? (b) Con las tablas del esquema, lista los pares (nombre, club).

#### Solución

(a) 2 * 256 = **512** valores.

(b) El producto tiene 3 * 3 = 9 pares. Solo se conservan los que tienen el mismo identificador:

```text
 (Ana, ajedrez)    id 1
 (Ana, musica)     id 1
 (Sol, ajedrez)    id 3
```

Leo no aparece porque ningún club tiene su identificador 2. Si quisieras conservarlo con el club vacío, usarías otra operación llamada combinación externa izquierda.

## 2.9 Funciones matemáticas

### 1. Concepto intuitivo

Una función es como una máquina expendedora: eliges un código y sale **un** producto determinado. El mismo código da siempre el mismo producto.

Dos códigos distintos pueden entregar el mismo producto. Lo que no puede pasar es que un código entregue dos cosas distintas a la vez.

### 2. El fundamento

Una **función** `f: A -> B` asigna a **cada** elemento de `A` **exactamente un** elemento de `B`.

- **Dominio:** el conjunto `A` de entradas.
- **Codominio:** el conjunto `B` donde viven las salidas.
- **Rango** o imagen: las salidas que realmente aparecen.

Formalmente, es un subconjunto de `A x B` en el que cada `a` aparece en un solo par.

Tipos importantes:

- **Inyectiva:** entradas distintas dan salidas distintas.
- **Sobreyectiva:** cada elemento de `B` es alcanzado. El rango es igual al codominio.
- **Biyectiva:** es las dos cosas.

Solo una función biyectiva tiene **inversa** de `B` en `A`: se puede volver sin ambigüedad.

El **principio del palomar** dice que si `|A| > |B|` (finitos), no puede haber una función inyectiva. Con 13 personas, al menos dos comparten mes de nacimiento.

La **composición** `g(f(x))` aplica primero `f` y después `g`. La salida de `f` debe ser una entrada válida para `g`.

Que sea inyectiva o sobreyectiva depende también del dominio y del codominio, no solo de la fórmula.

### 3. Esquema visual

```text
 Inyectiva         NO inyectiva

 a ----> 1         a ----> 1
 b ----> 2         b --+
         3             +-> 2
 c ----> 4         c --+

 Sobreyectiva      NO es funcion

 a ----> 1         a --+--> 1
 b ----> 2             +--> 2
 c ----> 2         b -----> 3
```

La composición como tubería:

```text
 x --->[ f ]--- f(x) --->[ g ]--- g(f(x))
```

### 4. Pseudocódigo paso a paso

Con dominio finito podemos comprobar las propiedades. `img[i]` es la salida de la entrada `i`.

```pseudo
FUNCION EsInyectiva(img)         // salidas
  usadas <- []                   // ya vistas
  fin <- LONGITUD(img) - 1       // ultimo
  PARA i <- 0 HASTA fin HACER    // recorre
    // salida repetida?
    SI Pertenece(img[i], usadas) ENTONCES
      DEVOLVER FALSO             // repetida
    FIN SI                       // fin prueba
    AGREGAR(usadas, img[i])      // la anota
  FIN PARA                       // siguiente
  DEVOLVER VERDADERO             // todas dif.
FIN FUNCION                      // cierra

FUNCION EsSobreyectiva(img, B)   // cubre B?
  DEVOLVER EsSubconjunto(B, img) // todo B
FIN FUNCION                      // cierra
// el SI detecta una salida repetida
```

Se supone que cada valor de `img` pertenece al codominio `B`.

### 5. Traza de ejecución

Sea `f(x) = x * x` sobre `[-2, -1, 0, 1, 2]`. Las salidas son `[4, 1, 0, 1, 4]`.

```text
  i   x   img[i]  repetida?  usadas
 --- ---  ------  ---------  ---------
  0  -2     4        no      [4]
  1  -1     1        no      [4, 1]
  2   0     0        no      [4, 1, 0]
  3   1     1        si      devuelve F
```

No es inyectiva porque -1 y 1 producen el mismo resultado. Con codominio `{0, 1, 4}` sí es sobreyectiva.

### 6. Reto práctico

`f(x) = 2x + 1` con dominio `{0,1,2,3}`. ¿Es biyectiva hacia `{1,3,5,7}`? ¿Es sobreyectiva hacia `{0,...,7}`?

#### Solución

```text
  x   2x + 1
 ---  ------
  0     1
  1     3
  2     5
  3     7
```

Las salidas no se repiten (inyectiva) y cubren `{1,3,5,7}` (sobreyectiva). Es **biyectiva** hacia ese conjunto. Su inversa es `(y - 1) DIV 2`.

Hacia `{0,...,7}` **no** es sobreyectiva: nunca produce, por ejemplo, 0 ni 2. La fórmula es la misma, pero cambió el codominio.

## 2.10 Funciones al programar

### 1. Concepto intuitivo

En programación también llamamos "función" a un bloque que recibe datos y devuelve un resultado. Pero puede hacer cosas que una función matemática no hace.

Puede escribir en pantalla, cambiar una variable de fuera o responder distinto cada vez, como un reloj.

### 2. El fundamento

Vocabulario:

- **Parámetro:** el nombre que aparece en la definición.
- **Argumento:** el valor concreto que se entrega al llamar.
- **Retorno:** el resultado que vuelve al lugar de la llamada.

Un **efecto secundario** es cualquier cambio observable además de devolver un valor: modificar datos externos, escribir un archivo, enviar un mensaje.

Una función es **determinista** si con los mismos argumentos y el mismo estado inicial produce siempre lo mismo.

Una función **pura** cumple dos cosas:

1. Su resultado depende solo de sus argumentos.
2. No tiene efectos secundarios.

Las puras se comportan como las matemáticas. Tienen **transparencia referencial**: puedes reemplazar la llamada por su resultado sin cambiar el programa.

Además, muchas funciones son **parciales**: no están definidas para toda entrada. Dividir entre 0 es el ejemplo clásico. Una función **total** responde para todo su dominio.

Para evitar sorpresas, declara una **precondición** (qué entradas aceptas) o devuelve un aviso de error.

Los efectos no son malos: un programa sin ninguno no podría mostrar nada. La idea es saber dónde están.

### 3. Esquema visual

```text
 Funcion pura:

 args ----> [ calcula ] ----> resultado

 Funcion con efectos:

              +------------+
 args ------> |  calcula   | ----> resultado
              +--+------+--+
                 |      ^
        escribe  v      |  lee
              +------------+
              | mundo      |
              | exterior   |
              +------------+
```

### 4. Pseudocódigo paso a paso

`contador` es una variable **global**: existe fuera de las funciones.

```pseudo
contador <- 0                 // global

FUNCION Doble(x)              // pura
  DEVOLVER x * 2              // solo usa x
FIN FUNCION                   // cierra

FUNCION Siguiente(x)          // impura
  contador <- contador + 1    // efecto
  DEVOLVER x + contador       // usa global
FIN FUNCION                   // cierra

a <- Doble(5)                 // llamada 1
b <- Doble(5)                 // llamada 2
c <- Siguiente(5)             // llamada 3
d <- Siguiente(5)             // llamada 4

FUNCION DivisionSegura(a, b)  // total
  SI b = 0 ENTONCES           // peligro?
    DEVOLVER FALSO, 0         // sin exito
  FIN SI                      // fin prueba
  DEVOLVER VERDADERO, a DIV b // con exito
FIN FUNCION                   // cierra
```

`DivisionSegura` devuelve dos cosas: si tuvo éxito y el cociente. Trabaja con `a >= 0` y `b >= 0`.

### 5. Traza de ejecución

```text
 llamada        contador  devuelve
 -------------  --------  --------
 (inicio)           0        -
 Doble(5)           0       10
 Doble(5)           0       10
 Siguiente(5)       1        6
 Siguiente(5)       2        7
```

`Doble(5)` siempre da 10. En cambio, la misma llamada `Siguiente(5)` dio 6 y luego 7.

```text
 llamada               devuelve
 --------------------  --------
 DivisionSegura(17,5)  V, 3
 DivisionSegura(17,0)  F, 0
```

Quien llama debe mirar primero el aviso de éxito y solo después usar el número.

### 6. Reto práctico

Clasifica como pura o impura: (a) devuelve el área de un cuadrado de lado `n`; (b) devuelve la hora actual; (c) agrega un elemento a una lista recibida; (d) devuelve una copia con el elemento agregado.

#### Solución

- **(a) Pura:** solo depende de `n`.
- **(b) Impura:** el resultado cambia sin que cambien los argumentos.
- **(c) Impura:** modifica la lista de quien llamó.
- **(d) Pura**, si crea una lista nueva, no altera la original y no hace otros efectos.

La diferencia entre (c) y (d) parece pequeña, pero evita errores difíciles. Volverá en el Módulo 5, con la inmutabilidad.

## 2.11 Contar: reglas básicas

### 1. Concepto intuitivo

¿Cuántas combinaciones de ropa puedes armar? ¿Cuántas claves de 4 dígitos existen? Contar bien permite saber si un problema se puede resolver probando todo o si tardaría demasiado.

### 2. El fundamento

**Regla de la suma.** Si eliges **una** cosa entre opciones que no se solapan, se suman. Con 3 sopas **o** 2 ensaladas hay 3 + 2 = 5 elecciones.

**Regla del producto.** Si tomas una decisión **y** luego otra, y la segunda tiene siempre la misma cantidad de opciones, se multiplican.

Es el tamaño del producto cartesiano. Con 3 camisas y 2 pantalones hay 3 * 2 = 6 conjuntos de ropa.

Consecuencias:

- Cadenas de `n` bits: `2^n`.
- Claves de `L` símbolos con un alfabeto de `s`: `s^L`.

Si las opciones **se solapan**, se usa inclusión-exclusión: sumar y restar lo repetido.

**Contar por complemento** suele ser más fácil para frases con "al menos uno":

```text
 con al menos uno = total - sin ninguno
```

El crecimiento exponencial es enorme. Cada bit extra **duplica** la cantidad de casos. Una tabla de verdad con 30 variables tiene más de mil millones de filas.

### 3. Esquema visual

Árbol de decisiones: 3 camisas y 2 pantalones.

```text
                  inicio
         /          |           \
       C1          C2           C3
      /  \        /  \         /  \
    P1    P2    P1    P2     P1    P2

 hojas = 3 * 2 = 6
```

Cada camino desde la raíz hasta una hoja es un resultado distinto.

### 4. Pseudocódigo paso a paso

Los bucles anidados recorren un producto.

```pseudo
ALGORITMO Vestuario             // nombre
INICIO                          // empieza
  camisas <- ["C1", "C2", "C3"] // opciones
  pantalones <- ["P1", "P2"]    // opciones
  total <- 0                    // contador
  PARA i <- 0 HASTA 2 HACER     // camisa
    PARA j <- 0 HASTA 1 HACER   // pantalon
      // muestra un conjunto
      ESCRIBIR camisas[i], pantalones[j]
      total <- total + 1        // cuenta
    FIN PARA                    // otro pant.
  FIN PARA                      // otra camisa
  ESCRIBIR total                // cantidad
FIN                             // termina
// el primer ESCRIBIR muestra un conjunto
```

El bucle interior se ejecuta completo por cada vuelta del exterior: 3 veces 2 vueltas.

### 5. Traza de ejecución

```text
  i  j  salida   total
 --- -- -------  -----
  0  0  C1, P1     1
  0  1  C1, P2     2
  1  0  C2, P1     3
  1  1  C2, P2     4
  2  0  C3, P1     5
  2  1  C3, P2     6
 salida final: 6
```

### 6. Reto práctico

(a) ¿Cuántas claves de 4 dígitos tienen al menos un dígito repetido? (b) ¿Cuántas palabras de 3 letras sobre `{A, B, C}` contienen al menos una `A`?

#### Solución

(a) Contamos por complemento.

```text
 total:             10*10*10*10 = 10000
 sin repetir:       10*9*8*7    =  5040
 con algun repetido: 10000-5040 =  4960
```

Casi la mitad de las claves de 4 dígitos repite alguno.

(b) Igual:

```text
 total:     3^3 = 27
 sin A:     2^3 =  8
 con A:  27 - 8 = 19
```

Sumar "A en la primera, segunda o tercera posición" sin cuidado daría 27, porque contaría varias veces las palabras con más de una A.

## 2.12 Permutaciones y combinaciones

### 1. Concepto intuitivo

En una carrera, quedar primero Ana y segundo Leo no es lo mismo que al revés. En cambio, para formar una pareja de limpieza, "Ana y Leo" es igual que "Leo y Ana".

La pregunta clave es: **¿importa el orden?**

### 2. El fundamento

El **factorial** de `n` es el producto de los enteros de 1 a `n`:

```text
 n! = n * (n-1) * ... * 2 * 1
 0! = 1
 5! = 120
```

`n!` cuenta las formas de ordenar `n` objetos distintos.

**Permutaciones de k entre n** (el orden importa, sin repetir):

```text
 P(n,k) = n * (n-1) * ... (k factores)
        = n! / (n-k)!
```

**Combinaciones** (el orden no importa):

```text
 C(n,k) = n! / (k! * (n-k)!)
```

Se divide entre `k!` porque cada grupo se había contado una vez por cada forma de ordenarlo. `C(n,k)` es el **coeficiente binomial**. Valen para `0 <= k <= n`.

Dos propiedades:

- `C(n,k) = C(n,n-k)`: elegir quién entra es elegir quién queda fuera.
- **Regla de Pascal**, para `0 < k < n`: `C(n,k) = C(n-1,k-1) + C(n-1,k)`.

La regla de Pascal sale de mirar un elemento concreto: o está en el grupo o no está.

Calcular los factoriales completos genera números enormes. Se puede avanzar multiplicando y dividiendo en cada paso. Todas las divisiones son exactas, porque tras el paso `i` se tiene `C(n-k+i, i)`, que es entero.

### 3. Esquema visual

Triángulo de Pascal. Cada número es la suma de los dos que tiene encima.

```text
 n=0                  1
 n=1                1   1
 n=2              1   2   1
 n=3            1   3   3   1
 n=4          1   4   6   4   1
 n=5        1   5  10  10   5   1
```

La fila `n` y la posición `k` (desde 0) dan `C(n,k)`.

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Combinaciones(n, k)   // 0<=k<=n
  r <- 1                      // vale C(m,0)
  PARA i <- 1 HASTA k HACER   // k pasos
    r <- r * (n - k + i)      // multiplica
    r <- r DIV i              // exacta
  FIN PARA                    // siguiente
  DEVOLVER r                  // resultado
FIN FUNCION                   // cierra

FUNCION Permutaciones(n, k)   // con orden
  r <- 1                      // acumulado
  PARA i <- 0 HASTA k - 1 HACER // k pasos
    r <- r * (n - i)          // opciones
  FIN PARA                    // siguiente
  DEVOLVER r                  // resultado
FIN FUNCION                   // cierra
```

El orden es importante: primero se multiplica y después se divide. Al revés, `DIV` podría perder decimales.

### 5. Traza de ejecución

`Combinaciones(6, 3)`:

```text
  i  n-k+i  r*(n-k+i)  DIV i   r
 --- -----  ---------  -----  ---
  -    -        -        -     1
  1    4        4        4     4
  2    5       20       10    10
  3    6       60       20    20
 devuelve: 20
```

`Permutaciones(6, 3)`:

```text
  i   n-i   r
 ---  ---  ----
  0    6     6
  1    5    30
  2    4   120
```

Observa que 120 / 3! = 120 / 6 = 20.

### 6. Reto práctico

(a) ¿Cuántos comités de 3 se forman con 8 personas? (b) ¿De cuántas maneras se eligen presidencia, secretaría y tesorería? (c) ¿De cuántas se ordenan 4 libros?

#### Solución

(a) No hay cargos, así que no importa el orden: `C(8,3) = 56`.

(b) Los cargos son distintos: `P(8,3) = 8 * 7 * 6 = 336`.

(c) Se ordenan todos: `4! = 24`.

Relación entre (a) y (b): cada comité de 3 puede repartirse los cargos de 3! = 6 formas, y 56 * 6 = 336.

## 2.13 Probabilidad básica

### 1. Concepto intuitivo

La **probabilidad** mide qué tan esperable es algo, desde 0 (imposible) hasta 1 (seguro).

Al lanzar un dado equilibrado, sacar un 3 tiene 1 posibilidad entre 6. En programación sirve para razonar sobre pruebas, fallos y qué condición revisar primero.

### 2. El fundamento

El **espacio muestral** es el conjunto de resultados posibles. Un **evento** es un subconjunto de él.

Si los resultados son finitos e **igualmente probables**:

```text
 P(E) = |E| / |espacio|
```

Reglas, con los conjuntos de 2.7:

```text
 P(no E)   = 1 - P(E)
 P(A o B)  = P(A) + P(B) - P(A y B)
```

La **probabilidad condicional** responde: sabiendo que ocurrió `B`, ¿qué probabilidad tiene `A`? Exige `P(B) > 0`.

```text
 P(A | B) = P(A y B) / P(B)
```

Se lee "probabilidad de A dado B". El universo se reduce a los casos de `B`.

`A` y `B` son **independientes** si `P(A y B) = P(A) * P(B)`. Saber una cosa no cambia la probabilidad de la otra.

No confundas independientes con **excluyentes**. Si dos eventos posibles no pueden ocurrir juntos, saber que pasó uno descarta el otro: son muy dependientes.

Tampoco es lo mismo `P(A | B)` que `P(B | A)`.

**Aplicación a la lógica.** Con cortocircuito, si dos pruebas en un AND son independientes, cuestan igual y no tienen efectos, conviene poner primero la que más veces resulta falsa. Así la segunda se evalúa menos.

### 3. Esquema visual

Los 36 resultados de dos dados. La `x` marca suma 7.

```text
        dado 2:  1  2  3  4  5  6
 dado 1: 1       .  .  .  .  .  x
         2       .  .  .  .  x  .
         3       .  .  .  x  .  .
         4       .  .  x  .  .  .
         5       .  x  .  .  .  .
         6       x  .  .  .  .  .
```

Hay 6 marcas entre 36 casillas: `6/36 = 1/6`.

### 4. Pseudocódigo paso a paso

Contamos casos para calcular una probabilidad condicional: suma 8, dado que el primer dado es par.

```pseudo
ALGORITMO SumaOcho              // nombre
INICIO                          // empieza
  casosB <- 0                   // 1ro es par
  casosAB <- 0                  // par y 8
  PARA a <- 1 HASTA 6 HACER     // dado 1
    PARA b <- 1 HASTA 6 HACER   // dado 2
      SI a MOD 2 = 0 ENTONCES   // ocurre B?
        casosB <- casosB + 1    // cuenta B
        SI a + b = 8 ENTONCES   // tambien A?
          casosAB <- casosAB + 1 // cuenta
        FIN SI                  // fin A
      FIN SI                    // fin B
    FIN PARA                    // otro b
  FIN PARA                      // otro a
  ESCRIBIR casosAB, casosB      // fraccion
FIN                             // termina
```

El programa escribe numerador y denominador por separado para evitar decimales.

### 5. Traza de ejecución

La tabla muestra los contadores al terminar cada valor de `a`.

```text
  a  par?  b que suma 8  casosB  casosAB
 --- ----  ------------  ------  -------
  1   no        -           0       0
  2   si        6           6       1
  3   no        -           6       1
  4   si        4          12       2
  5   no        -          12       2
  6   si        2          18       3
 salida: 3, 18
```

`P(suma 8 | primero par) = 3/18 = 1/6`.

Sin la condición, las parejas que suman 8 son 5 de 36. Saber que el primer dado es par cambia la probabilidad: los eventos no son independientes.

### 6. Reto práctico

Lanzas dos monedas equilibradas. (a) ¿Probabilidad de al menos una cara? (b) Si sabes que hubo al menos una cara, ¿probabilidad de dos caras?

#### Solución

El espacio tiene 4 resultados igual de probables, con `C` de cara y `X` de cruz:

```text
 CC    CX    XC    XX
```

(a) Por complemento: solo `XX` no tiene cara.

```text
 1 - 1/4 = 3/4
```

(b) El universo se reduce a `CC`, `CX` y `XC`. Solo uno tiene dos caras: **1/3**.

Muchas personas responden 1/2. Esa sería la respuesta a otra pregunta: "si **la primera** moneda fue cara, ¿cuál es la probabilidad de dos caras?".

## 2.14 Proyecto: auditor de condiciones

### 1. Concepto intuitivo

Vas a limpiar una condición enredada en un programa. ¿Cómo sabes que tu versión corta no cambió el comportamiento?

Construiremos un **auditor**: prueba todos los casos y, si hay una diferencia, te enseña dónde.

### 2. El fundamento

Con 3 variables hay 8 casos. En 2.6 viste que los números en binario recorren todas las combinaciones. Usaremos un contador `m` de 0 a 7.

Cada bit de `m` es una variable:

```text
 A = (m DIV 4) MOD 2
 B = (m DIV 2) MOD 2
 C =  m        MOD 2
```

Un bit 1 significa V. Dos expresiones son equivalentes si no existe ningún `m` donde difieran. El primer `m` donde difieren es un **contraejemplo**.

Revisaremos esta condición:

```text
 original = (A AND B) OR (A AND NOT B)
            OR (NOT A AND C)
```

Los dos primeros grupos se reducen a `A` (2.3). Queda `A OR (NOT A AND C)`, que por eliminación es `A OR C`.

Este método sirve con pocas variables y expresiones sin efectos secundarios. El número de casos crece como `2^n`.

### 3. Esquema visual

```text
 m = 0 .. 7
      |
      v
 [ separar bits ] --> A, B, C
                         |
           +-------------+------------+
           v                          v
     [ original ]               [ propuesta ]
           |                          |
           +----------> [ <> ? ] <----+
                         |    |
                      si |    | no
                         v    v
                 contraejemplo  siguiente m
```

### 4. Pseudocódigo paso a paso

`Propuesta` es la versión que queremos auditar.

```pseudo
FUNCION Original(A, B, C)       // la larga
  g1 <- A AND B                 // grupo 1
  g2 <- A AND NOT B             // grupo 2
  g3 <- NOT A AND C             // grupo 3
  DEVOLVER g1 OR g2 OR g3       // resultado
FIN FUNCION                     // cierra

FUNCION Propuesta(A, B, C)      // la corta
  DEVOLVER A OR C               // candidata
FIN FUNCION                     // cierra

FUNCION Auditar()               // 8 casos
  PARA m <- 0 HASTA 7 HACER     // cada caso
    A <- (m DIV 4) MOD 2 = 1    // bit alto
    B <- (m DIV 2) MOD 2 = 1    // bit medio
    C <- m MOD 2 = 1            // bit bajo
    x <- Original(A, B, C)      // valor 1
    y <- Propuesta(A, B, C)     // valor 2
    SI x <> y ENTONCES          // difieren?
      DEVOLVER m                // prueba
    FIN SI                      // fin prueba
  FIN PARA                      // siguiente
  DEVOLVER -1                   // sin fallos
FIN FUNCION                     // cierra
```

La función devuelve -1 cuando no encuentra diferencias. Es un valor que no puede ser un caso.

### 5. Traza de ejecución

```text
  m  A B C | g1 g2 g3 | x  y | difieren
 --- ------+----------+------+---------
  0  F F F | F  F  F  | F  F |   no
  1  F F V | F  F  V  | V  V |   no
  2  F V F | F  F  F  | F  F |   no
  3  F V V | F  F  V  | V  V |   no
  4  V F F | F  V  F  | V  V |   no
  5  V F V | F  V  F  | V  V |   no
  6  V V F | V  F  F  | V  V |   no
  7  V V V | V  F  F  | V  V |   no
 devuelve: -1
```

La propuesta queda confirmada: nueve operaciones se convirtieron en una.

Ahora supón una propuesta errónea, `A AND C`. El auditor se detiene en `m = 1`: `Original` da V y la propuesta da F.

### 6. Reto práctico

Un compañero afirma que `NOT (A OR B)` es igual a `(NOT A) OR (NOT B)`. Adapta el auditor a 2 variables y halla el primer contraejemplo.

#### Solución

Con 2 variables, `m` va de 0 a 3, con `A = (m DIV 2) MOD 2` y `B = m MOD 2`.

```text
  m  A B | NOT(A OR B) | no A OR no B
 --- ----+-------------+-------------
  0  F F |      V      |      V
  1  F V |      F      |      V
```

El auditor se detiene en **m = 1**: `A = F` y `B = V`.

La ley correcta de De Morgan es `NOT (A OR B) = (NOT A) AND (NOT B)`. Al compañero le faltó cambiar el operador.

## Cierre del Módulo 2

Comprueba que puedes explicar:

- [ ] Los axiomas y leyes del álgebra booleana.
- [ ] Cómo negar condiciones con De Morgan.
- [ ] Cómo leer un mapa de Karnaugh.
- [ ] Cuándo es falsa una implicación.
- [ ] La diferencia entre "para todo" y "existe".
- [ ] Las operaciones entre conjuntos.
- [ ] Función inyectiva y sobreyectiva.
- [ ] Qué hace pura a una función.
- [ ] Cuándo sumar y cuándo multiplicar.
- [ ] Permutación contra combinación.
- [ ] Qué significa una probabilidad condicional.

La idea que une el módulo: las condiciones y los datos obedecen leyes exactas, y esas leyes se pueden comprobar.

---

---

[← Anterior](01-modulo-1-pensamiento-computacional-y-logica-pura.md) · [Índice](README.md) · [Siguiente →](03-modulo-3-algoritmia-fundamental-y-control-de-flujo.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
