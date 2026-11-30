[← Anterior](05-modulo-5-paradigmas-y-modelos-de-programacion.md) · [Índice](README.md) · [Siguiente →](07-epilogo-de-cero-a-arquitecto.md)

# Módulo 6: Arquitectura y Nivel Avanzado

Has aprendido a escribir piezas. Este módulo trata de cómo **organizarlas** para que un sistema se pueda entender, probar y cambiar. Terminarás construyendo un pequeño intérprete.

La ruta de este módulo:

```text
 +---------------------------+
 | Arquitectura y patrones   | 6.1 - 6.6
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Errores, pruebas, bugs    | 6.7 - 6.10
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Compiladores por dentro   | 6.11 - 6.16
 +-------------+-------------+
               |
               v
 +-------------+-------------+
 | Capas y proyecto final    | 6.17 - 6.18
 +---------------------------+
```

## 6.1 ¿Qué es la arquitectura?

### 1. Concepto intuitivo

En una casa, mover un mueble es fácil y mover una columna es carísimo. La **arquitectura** de software son las decisiones sobre las columnas: las que cuestan mucho cambiar.

### 2. El fundamento

La arquitectura describe las **partes** de un sistema, sus **responsabilidades**, cómo se **relacionan** y las decisiones importantes que las gobiernan.

Además de funcionar, un sistema tiene **atributos de calidad**: rendimiento, seguridad, fiabilidad, facilidad de cambio y costo. Mejorar uno puede empeorar otro. La arquitectura elige **compromisos**.

Dos medidas guían casi todo:

- **Cohesión:** cuánto tienen que ver entre sí las cosas dentro de un módulo. Se busca **alta**.
- **Acoplamiento:** cuánto depende un módulo de los detalles de otro. Se busca **bajo**.

Un módulo bien diseñado ofrece una **interfaz pequeña** y esconde mucho trabajo detrás.

Una forma de visualizarlo es como un **grafo de dependencias** (4.14). Los **ciclos** obligan a entender y cambiar juntas varias partes.

Si `A` depende de `B` y `B` de `C`, un cambio en `C` **puede** afectar a `A`. Cuántos módulos podrían verse afectados es el **radio de impacto**.

Buenas prácticas: anota las decisiones importantes y su **porqué**. No existe la arquitectura perfecta, solo una adecuada a un contexto.

### 3. Esquema visual

```text
 Muy acoplado            Poco acoplado

  [A]<--->[B]            [A] ---> [Interfaz]
   ^ \   / ^                         ^
   |  \ /  |                         |
   |   X   |                 [B] ----+
   |  / \  |                         ^
   v /   \ v                 [C] ----+
  [C]<--->[D]
```

### 4. Pseudocódigo paso a paso

Calcularemos qué módulos podrían verse afectados al cambiar uno. `usan[x]` lista quienes dependen directamente de `x`.

```pseudo
FUNCION Impacto(usan, x)        // BFS
  // nadie visto aun
  visto <- ListaDe(LONGITUD(usan), FALSO)
  visto[x] <- VERDADERO         // origen
  cola <- [x]                   // frontera
  f <- 0                        // frente
  // atiende la cola
  MIENTRAS f < LONGITUD(cola) HACER
    m <- cola[f]                // atiende
    f <- f + 1                  // avanza
    // cada cliente
    PARA k <- 0 HASTA LONGITUD(usan[m]) - 1
    HACER                       // cliente
      d <- usan[m][k]           // cual
      SI NOT visto[d] ENTONCES  // nuevo?
        visto[d] <- VERDADERO   // marca
        AGREGAR(cola, d)        // encola
      FIN SI                    // fin nuevo
    FIN PARA                    // otro
  FIN MIENTRAS                  // repite
  DEVOLVER cola                 // afectados
FIN FUNCION                     // cierra
// es el recorrido en anchura de 4.15
// la 2da linea marca a nadie visto
// el MIENTRAS atiende la cola
```

### 5. Traza de ejecución

Numeración: 0 Datos, 1 Reglas, 2 Web, 3 Reportes. `Reglas` usa `Datos`; `Web` y `Reportes` usan `Reglas`.

```text
 usan[0] = [1]      usan[2] = []
 usan[1] = [2, 3]   usan[3] = []
```

`Impacto(usan, 0)`:

```text
 atiende   agrega   cola
 -------   ------   --------
 (inicio)    -      0
    0        1      0 1
    1       2, 3    0 1 2 3
    2        -      0 1 2 3
    3        -      0 1 2 3
```

Cambiar `Datos` puede afectar a los cuatro módulos. Cambiar `Web` solo afecta a `Web`. Es una cota: si la interfaz de `Datos` no cambia, quizá nada más se vea afectado.

### 6. Reto práctico

Una clase `Util` contiene: calcular impuestos, enviar correos y convertir fechas. La usan 20 módulos. ¿Qué problemas tiene y cómo la mejorarías?

#### Solución

- **Cohesión baja:** las tres tareas no tienen relación.
- **Radio de impacto grande:** quien solo convierte fechas depende de una pieza que cambia por los impuestos o por el correo.
- **Nombre vago:** "Util" no dice qué responsabilidad tiene.

```text
 antes:    20 modulos --> [Util]

 despues:  facturas   --> [Impuestos]
           alertas    --> [Correo]
           agendas    --> [Fechas]
```

Haz el cambio por pasos: crea los módulos nuevos, mueve una función, actualiza a sus usuarios, ejecuta las pruebas y repite. Un gran cambio de golpe es más arriesgado.

## 6.2 ¿Qué es un patrón de diseño?

### 1. Concepto intuitivo

En ajedrez hay jugadas con nombre. No son movimientos obligatorios, sino ideas probadas para ciertas posiciones.

Un **patrón de diseño** es una solución conocida a un problema que se repite.

### 2. El fundamento

Un patrón no es código para copiar. Es un **esquema** que se adapta.

Se describe con:

- **Nombre:** crea vocabulario común.
- **Problema:** cuándo aparece.
- **Solución:** las piezas y sus relaciones.
- **Consecuencias:** qué ganas y qué pagas.

El libro *Design Patterns* (1994), de Gamma, Helm, Johnson y Vlissides, popularizó 23 patrones en tres grupos:

- **Creacionales:** cómo se crean objetos (Singleton, Factory).
- **Estructurales:** cómo se combinan (Adaptador, Decorador).
- **De comportamiento:** cómo colaboran (Observer, Strategy).

Muchos patrones se apoyan en lo que ya sabes: interfaces, composición e inversión de dependencias.

En lenguajes con funciones de primera clase, algunos se vuelven mucho más simples.

El riesgo mayor es usarlos sin tener el problema. Empieza con el código **más simple que funcione** y aplica un patrón cuando el dolor sea real.

### 3. Esquema visual

```text
 problema repetido
        |
        v
 [ hay una razon de cambio clara? ]
        |                  |
       si                  no
        v                  v
 [ evaluar patron ]   [ codigo simple ]
        |
        v
 [ ganancia > costo ? ] -- no --> simple
        |
       si ---> aplicar y adaptar
```

### 4. Pseudocódigo paso a paso

Un ejemplo pequeño: el patrón **Adaptador**. Tenemos un sensor ajeno que entrega grados Fahrenheit, y nuestro sistema espera Celsius.

```pseudo
CLASE SensorAjeno              // no tocar
  METODO ReadF()               // su forma
    DEVOLVER 212               // Fahrenheit
  FIN METODO                   // fin
FIN CLASE                      // cierra

INTERFAZ Termometro            // lo nuestro
  METODO Celsius()             // promete
FIN INTERFAZ                   // cierra

// traduce al sensor
CLASE Adaptador IMPLEMENTA Termometro
  PRIVADO sensor               // el ajeno
  CONSTRUCTOR(s)               // envuelve
    ESTE.sensor <- s           // guarda
  FIN CONSTRUCTOR              // listo
  METODO Celsius()             // traduce
    f <- ESTE.sensor.ReadF()   // pide F
    DEVOLVER (f - 32) * 5 DIV 9 // a C
  FIN METODO                   // fin
FIN CLASE                      // cierra
// el adaptador cumple Termometro
```

La división entera es suficiente con el valor del ejemplo, que es exacto y no negativo.

### 5. Traza de ejecución

```text
 paso                      valor
 ------------------------  -----
 a.Celsius() llama ReadF     212
 212 - 32                    180
 180 * 5                     900
 900 DIV 9                   100
```

El resto del sistema solo ve `Termometro`. Si mañana cambia el proveedor, se escribe **otro adaptador**.

### 6. Reto práctico

¿Qué grupo corresponde a cada necesidad? (a) avisar a varias partes cuando algo cambia; (b) decidir qué clase concreta crear; (c) usar una pieza cuya interfaz no coincide; (d) cambiar el algoritmo de cálculo.

#### Solución

```text
 necesidad   grupo            patron
 ---------   --------------   ---------
    (a)      comportamiento   Observer
    (b)      creacional       Factory
    (c)      estructural      Adaptador
    (d)      comportamiento   Strategy
```

Fíjate en que primero se identifica la **necesidad** y después el nombre. Ir en sentido contrario ("quiero usar Observer, ¿dónde lo meto?") produce complejidad sin beneficio.

## 6.3 Patrón Singleton

### 1. Concepto intuitivo

En una oficina hay **una** única hoja de turnos oficial. Si cada quien tuviera la suya, habría contradicciones.

El **Singleton** garantiza que una clase tenga una sola instancia y ofrece un punto de acceso a ella.

### 2. El fundamento

Piezas:

- Un atributo **ESTATICO**, que pertenece a la clase y no a cada objeto.
- Un constructor **privado**, para que nadie más cree instancias.
- Un método estático que crea la instancia la primera vez y luego devuelve siempre la misma.

Crearla solo cuando se pide se llama **inicialización perezosa**.

La unicidad suele ser **por proceso** (o incluso por ámbito de carga), no por todo un sistema distribuido.

Con varios hilos, la versión simple tiene una **condición de carrera** (5.19): dos hilos pueden ver que no existe y crear dos. Se protege con un candado o con un mecanismo del lenguaje.

Riesgos:

- Es **estado global** disfrazado.
- Oculta dependencias: no se ven en los parámetros.
- Complica las pruebas, porque el estado pasa de una prueba a otra.

Alternativa preferida en muchos casos: crear **una** instancia al arrancar e **inyectarla** (5.12). Hay una sola, sin obligar a nadie a depender de un punto global.

### 3. Esquema visual

```text
 modulo A --\
             \   Config.Instancia()
 modulo B ----->  +----------------+
             /    | instancia: [*]-+--> obj
 modulo C --/     +----------------+    unico

 Con inyeccion:

 inicio --crea--> [obj]
                    |
        se entrega a A, B y C
```

### 4. Pseudocódigo paso a paso

```pseudo
CLASE Config                    // unica
  // la instancia
  PRIVADO ESTATICO unica <- NULO
  // candado de clase
  PRIVADO ESTATICO m <- NUEVO Candado()
  PRIVADO idioma                // dato
  // unica y m son de la clase

  PRIVADO CONSTRUCTOR()         // oculto
    ESTE.idioma <- "es"         // inicial
  FIN CONSTRUCTOR               // listo

  ESTATICO METODO Instancia()   // acceso
    BLOQUEAR(Config.m)          // protege
    // aun no existe?
    SI Config.unica = NULO ENTONCES
      // la crea una vez
      Config.unica <- NUEVO Config()
    FIN SI                      // ya hay
    LIBERAR(Config.m)           // suelta
    DEVOLVER Config.unica       // la misma
  FIN METODO                    // fin
  // solo la 1ra vez se construye

  METODO Fijar(i)               // cambia
    ESTE.idioma <- i            // guarda
  FIN METODO                    // fin
  METODO Idioma()               // consulta
    DEVOLVER ESTE.idioma        // lee
  FIN METODO                    // fin
FIN CLASE                       // cierra
```

El candado protege la **creación**. `Fijar` necesitaría su propia protección si varios hilos cambiaran el idioma.

### 5. Traza de ejecución

```text
 linea               unica   resultado
 -----------------   -----   -------------
 (inicio)            NULO       -
 a <- Instancia()    obj1    a = obj1
 b <- Instancia()    obj1    b = obj1
 a.Fijar("en")       obj1    cambia obj1
 b.Idioma()          obj1    "en"
```

`b` ve el cambio hecho con `a` porque son el mismo objeto. Eso es la utilidad y también el peligro.

### 6. Reto práctico

Dos pruebas usan `Config`. La primera fija `"en"` y la segunda espera `"es"`. ¿Por qué falla según el orden? Propón un diseño mejor.

#### Solución

```text
 orden        idioma que ve 2a   resultado
 -----------  ----------------   ---------
 prueba2, 1   "es"               pasa
 prueba1, 2   "en"               falla
```

La instancia sobrevive entre pruebas: la primera deja **estado residual**.

Mejor diseño: `Config` es una clase normal con constructor público. El arranque del programa crea una y la **inyecta** donde hace falta. Cada prueba crea la suya:

```pseudo
c <- NUEVO Config()           // propia
pantalla <- NUEVO Pantalla(c) // inyecta
// cada prueba parte de un estado limpio
```

Las pruebas dejan de depender del orden y la dependencia se ve en el constructor.

## 6.4 Patrón Factory

### 1. Concepto intuitivo

En una cafetería pides "un capuchino" y recibes la bebida. No necesitas saber con qué máquina se prepara.

Una **fábrica** concentra la decisión de **qué objeto crear**.

### 2. El fundamento

Cuando muchos lugares escriben `NUEVO ClaseConcreta`, todos quedan acoplados a esas clases.

Variantes que se suelen llamar "factory":

- **Fábrica simple:** una función que recibe datos y devuelve un objeto que cumple una interfaz. Es un recurso muy usado, aunque no es uno de los 23 patrones clásicos.
- **Factory Method:** una clase define un método de creación que las **subclases** redefinen.
- **Abstract Factory:** crea **familias** de objetos que deben combinar entre sí.

La fábrica no elimina la decisión: la **concentra en un solo lugar**. El resto del programa trabaja con la interfaz (polimorfismo, 5.7).

La alternativa es un **registro**: una tabla hash que asocia un nombre con una función creadora. Agregar un tipo es registrar una entrada.

Siempre hay que decidir qué pasa con un tipo desconocido. Lo mejor es **fallar de forma clara**, no devolver un objeto cualquiera.

### 3. Esquema visual

```text
 [ cliente ] --"csv"--> [ Fabrica ]
      |                  /   |    \
      |            Json /  Csv     \ Texto
      |                    |
      |                    v
      +--- usa --->  << Exportador >>
                       Exportar()
```

El cliente solo conoce la fábrica y la interfaz.

### 4. Pseudocódigo paso a paso

`LANZAR` señala un error (se detalla en 6.7).

```pseudo
INTERFAZ Exportador            // contrato
  METODO Exportar(nom, n)      // texto
FIN INTERFAZ                   // cierra

CLASE Csv IMPLEMENTA Exportador // tipo 1
  METODO Exportar(nom, n)      // con coma
    // une con coma
    DEVOLVER Unir3(nom, ",", TEXTO(n))
  FIN METODO                   // fin
FIN CLASE                      // cierra
// Unir3 pega tres textos

CLASE Linea IMPLEMENTA Exportador // tipo 2
  METODO Exportar(nom, n)      // legible
    // une con dos puntos
    DEVOLVER Unir3(nom, ": ", TEXTO(n))
  FIN METODO                   // fin
FIN CLASE                      // cierra
// usa dos puntos y un espacio

FUNCION CrearExportador(tipo)  // fabrica
  SI tipo = "csv" ENTONCES     // caso 1
    DEVOLVER NUEVO Csv()       // crea
  // caso 2
  SINO SI tipo = "linea" ENTONCES
    DEVOLVER NUEVO Linea()     // crea
  FIN SI                       // fin casos
  LANZAR "tipo desconocido"    // claro
FIN FUNCION                    // cierra
// el SINO SI es el caso 2
```

El formato CSV real tiene más reglas, como proteger comas dentro de un texto. Este es un ejemplo simplificado.

### 5. Traza de ejecución

```text
 llamada                    crea    salida
 -------------------------  -----   --------
 CrearExportador("csv")     Csv       -
   .Exportar("Ana", 9)      -       "Ana,9"
 CrearExportador("linea")   Linea     -
   .Exportar("Ana", 9)      -       "Ana: 9"
 CrearExportador("xml")     -       error
```

El código que llama a `Exportar` es idéntico en ambos casos.

### 6. Reto práctico

Convierte la fábrica en un **registro** con una tabla. ¿Cómo agregarías el tipo `"tab"` sin modificar la función que crea?

#### Solución

Cada entrada guarda una función sin argumentos que crea el objeto.

```pseudo
registro <- CrearMapa()        // tabla
// registra csv
registro["csv"] <- () => NUEVO Csv()
// registra linea
registro["linea"] <- () => NUEVO Linea()
// cada entrada sabe construir su tipo

FUNCION Crear(tipo)            // generica
  // tipo desconocido?
  SI NOT TIENE(registro, tipo) ENTONCES
    LANZAR "tipo desconocido"  // claro
  FIN SI                       // fin guarda
  crea <- registro[tipo]       // la funcion
  DEVOLVER crea()              // construye
FIN FUNCION                    // cierra
// la guarda revisa que exista
```

Para `"tab"` basta crear la clase y **añadir una entrada**:

```pseudo
// registra el nuevo
registro["tab"] <- () => NUEVO Tabulado()
// Crear() no se modifica
```

La función `Crear` queda cerrada a modificaciones (5.9). El costo es que los errores en el registro solo aparecen al ejecutar, y conviene probarlos.

## 6.5 Patrón Observer

### 1. Concepto intuitivo

Te suscribes a un boletín. Cuando se publica algo, llega a todos los suscriptores. Quien publica no necesita saber qué hará cada uno.

### 2. El fundamento

Piezas:

- **Sujeto:** mantiene una lista de observadores y les avisa.
- **Observador:** implementa un método de aviso.
- **Suscribir** y **cancelar**.

El sujeto solo conoce la **interfaz** del observador. Así se desacoplan quien produce el evento y quienes reaccionan.

Cada aviso cuesta `O(n)` para `n` observadores.

Decisiones que hay que tomar:

- **Cancelar:** quien no se da de baja puede causar fugas de memoria (3.8) y seguir recibiendo avisos.
- **Cambios durante el aviso:** si alguien se suscribe o cancela mientras se avisa, conviene recorrer una **copia** de la lista.
- **Errores:** ¿si uno falla, se avisa a los demás?
- **Orden:** evita que la corrección dependa de él.
- **Ciclos:** un observador que modifica el sujeto puede provocar avisos sin fin.

Es la base de muchas interfaces gráficas y sistemas de eventos.

### 3. Esquema visual

```text
              +---------------+
              |    Sujeto     |
              |  (sensor)     |
              +-------+-------+
                      | Avisar(31)
        +-------------+-------------+
        v             v             v
   [ Pantalla ]  [ Registro ]  [ Alarma ]

 Todos cumplen: Actualizar(valor)
```

### 4. Pseudocódigo paso a paso

```pseudo
INTERFAZ Observador            // contrato
  METODO Actualizar(valor)     // aviso
FIN INTERFAZ                   // cierra

CLASE Sensor                   // sujeto
  PRIVADO subs                 // lista
  CONSTRUCTOR()                // nace
    ESTE.subs <- []            // nadie
  FIN CONSTRUCTOR              // listo
  METODO Suscribir(o)          // alta
    AGREGAR(ESTE.subs, o)      // anota
  FIN METODO                   // fin
  METODO Cancelar(o)           // baja
    QuitarValor(ESTE.subs, o)  // lo quita
  FIN METODO                   // fin
  METODO Nuevo(valor)          // evento
    copia <- Copiar(ESTE.subs) // foto
    // cada suscrito
    PARA i <- 0 HASTA LONGITUD(copia) - 1
    HACER                      // a todos
      // le avisa
      copia[i].Actualizar(valor)
    FIN PARA                   // otro
  FIN METODO                   // fin
  // la linea interior avisa a uno
FIN CLASE                      // cierra

// un observador
CLASE Registro IMPLEMENTA Observador
  datos                        // visible
  CONSTRUCTOR()                // nace
    ESTE.datos <- []           // vacio
  FIN CONSTRUCTOR              // listo
  METODO Actualizar(valor)     // reacciona
    AGREGAR(ESTE.datos, valor) // anota
  FIN METODO                   // fin
FIN CLASE                      // cierra
// Registro guarda lo que recibe
```

### 5. Traza de ejecución

```text
 paso           suscritos  r1.datos  r2.datos
 -------------  ---------  --------  --------
 inicio         -          []        []
 Suscribir(r1)  r1         []        []
 Nuevo(20)      r1         [20]      []
 Suscribir(r2)  r1 r2      [20]      []
 Nuevo(25)      r1 r2      [20,25]   [25]
 Cancelar(r1)   r2         [20,25]   [25]
 Nuevo(31)      r2         [20,25]   [25,31]
```

`r2` no recibe lo anterior a su suscripción y `r1` deja de recibir tras cancelar.

### 6. Reto práctico

Escribe un observador `Alarma` que cuente las veces que el valor **supera** 30. Pruébalo con 29, 30, 31 y 35.

#### Solución

```pseudo
// otro observador
CLASE Alarma IMPLEMENTA Observador
  veces                        // contador
  CONSTRUCTOR()                // nace
    ESTE.veces <- 0            // cero
  FIN CONSTRUCTOR              // listo
  METODO Actualizar(valor)     // reacciona
    SI valor > 30 ENTONCES     // supera?
      ESTE.veces <- ESTE.veces + 1 // suma
    FIN SI                     // fin prueba
  FIN METODO                   // fin
FIN CLASE                      // cierra
// la clase cumple Observador
```

```text
 valor   > 30?   veces
 -----   -----   -----
   29      F       0
   30      F       0
   31      V       1
   35      V       2
```

`Sensor` no se modificó: solo se suscribió un observador nuevo.

## 6.6 Patrón Strategy

### 1. Concepto intuitivo

Para ir al trabajo puedes elegir bus, bici o caminar. El objetivo es el mismo y la **estrategia** se puede cambiar.

### 2. El fundamento

**Strategy** define una familia de algoritmos intercambiables, cada uno detrás de la misma interfaz. Un objeto **contexto** usa la estrategia que recibe.

- El contexto no pregunta qué estrategia es.
- Se puede cambiar durante la ejecución.
- Cada estrategia se prueba por separado.

Es composición (5.6), polimorfismo (5.7) y abierto/cerrado (5.9) trabajando juntos.

Cuando la estrategia es una sola operación sin estado propio, **basta pasar una función** (5.15). Ordenar con un criterio de comparación es un ejemplo muy común.

Diferencia con otros patrones: la **Factory** decide **qué crear**; Strategy decide **cómo hacer** algo. A menudo se combinan: una fábrica crea la estrategia adecuada.

Costo: quien configura debe conocer las opciones y hay más piezas. Con dos variantes fijas y simples, un `SI` puede ser lo mejor.

### 3. Esquema visual

```text
 +-------------+  usa   +-----------------+
 |  Ordenador  |------->| << Criterio >>  |
 |  (contexto) |        |   Antes(a, b)   |
 +-------------+        +--------+--------+
                           ^           ^
                           |           |
                     [Ascendente] [Descendente]
```

### 4. Pseudocódigo paso a paso

Reutilizamos el ordenamiento por inserción (4.18) con el criterio como función. `antes(a, b)` dice si `a` debe ir antes que `b`.

```pseudo
FUNCION Ordenar(t, antes)      // estrategia
  r <- Copiar(t)               // no muta
  // toma cada elemento
  PARA i <- 1 HASTA LONGITUD(r) - 1 HACER
    x <- r[i]                  // carta
    j <- i - 1                 // a la izq
    // debe ir antes?
    MIENTRAS j >= 0 AND antes(x, r[j])
    HACER                      // va antes
      r[j + 1] <- r[j]         // desplaza
      j <- j - 1               // sigue
    FIN MIENTRAS               // lugar
    r[j + 1] <- x              // inserta
  FIN PARA                     // otro
  DEVOLVER r                   // ordenada
FIN FUNCION                    // cierra
// el PARA toma cada elemento

asc <- (a, b) => a < b         // regla 1
desc <- (a, b) => a > b        // regla 2
```

El criterio debe ser coherente. Debe responder F con elementos equivalentes, para conservar la estabilidad.

### 5. Traza de ejecución

`Ordenar([3, 1, 2], desc)`:

```text
  i   x   desplaza   r al final
 ---  --  --------   ----------
  -   -      -       [3,1,2]
  1   1      0       [3,1,2]
  2   2      1       [3,2,1]
```

Con `asc`:

```text
  i   x   desplaza   r al final
 ---  --  --------   ----------
  1   1      1       [1,3,2]
  2   2      1       [1,2,3]
```

El algoritmo no cambió ni una línea.

### 6. Reto práctico

Ordena `[13, 21, 4, 35]` por **último dígito** (ascendente). Escribe el criterio e indica el resultado. ¿Importa la estabilidad con `[21, 11]`?

#### Solución

```pseudo
// compara el ultimo digito
porUltimo <- (a, b) => a MOD 10 < b MOD 10
// compara solo el ultimo digito
```

```text
 numero   ultimo digito
 ------   -------------
   13           3
   21           1
    4           4
   35           5
```

El resultado es `[21, 13, 4, 35]`.

Con `[21, 11]` ambos terminan en 1: `porUltimo` responde F en los dos sentidos. La inserción no los intercambia, así que quedan `[21, 11]`, en su orden original. Eso es **estabilidad**.

## 6.7 Gestión de errores

### 1. Concepto intuitivo

Un buen piloto no supone que nada fallará: tiene un plan para cada fallo. Un programa robusto también prevé qué hacer cuando algo sale mal.

### 2. El fundamento

Conviene distinguir:

- **Errores esperables:** un dato mal escrito, un archivo que no existe, la red caída. Se deben **manejar**.
- **Defectos del programa:** un índice imposible o un invariante roto. Se deben **corregir**; ocultarlos es peligroso.

Formas de comunicar un error:

- **Códigos de retorno:** un valor especial. Es fácil olvidar revisarlo.
- **Excepciones:** `LANZAR` interrumpe y sube por la pila (3.7) hasta un `CAPTURAR`.
- **Tipo resultado:** devuelve "éxito con valor" o "fallo con motivo", como en `DivisionSegura` (2.10).

Principios:

1. **Falla pronto:** valida en la entrada, antes de cambiar nada.
2. Captura solo lo que sepas **resolver**.
3. No silencies errores con capturas vacías.
4. Da contexto útil, sin exponer datos sensibles.
5. **Libera recursos siempre:** `FINALMENTE` se ejecuta haya error o no, en una salida normal del bloque.
6. Que un fallo no deje el estado a medias.

Si una operación debe ser "todo o nada", se dice que es **atómica**.

### 3. Esquema visual

```text
 Principal  INTENTAR ... CAPTURAR <--+
    |                                |
    v                                | sube
 Procesar                            | hasta
    |                                | quien
    v                                | capture
 Validar -- LANZAR "cantidad mala" --+
```

Resultado explícito:

```text
 operacion --> [ exito? ] -- si --> valor
                   |
                   no ----------> motivo
```

### 4. Pseudocódigo paso a paso

Un pedido a un almacén: o se aplica entero o no se aplica nada.

```pseudo
FUNCION Validar(stock, pedido)  // revisa
  // cada linea
  PARA i <- 0 HASTA LONGITUD(pedido) - 1
  HACER                         // cada linea
    SI pedido[i] <= 0 ENTONCES  // mala?
      LANZAR "cantidad mala"    // corta
    FIN SI                      // fin 1
    // hay suficiente?
    SI pedido[i] > stock[i] ENTONCES
      LANZAR "sin existencias"  // corta
    FIN SI                      // fin 2
  FIN PARA                      // otra
FIN FUNCION                     // cierra
// la 2da prueba compara con el stock

FUNCION Despachar(stock, pedido) // aplica
  Validar(stock, pedido)        // 1ro todo
  // cada linea
  PARA i <- 0 HASTA LONGITUD(pedido) - 1
  HACER                         // luego
    // descuenta
    stock[i] <- stock[i] - pedido[i]
  FIN PARA                      // otra
FIN FUNCION                     // cierra
// solo se llega aqui si todo es valido

INTENTAR                        // prueba
  Despachar(stock, pedido)      // opera
  ESCRIBIR "enviado"            // exito
CAPTURAR motivo                 // fallo
  ESCRIBIR motivo               // informa
FINALMENTE                      // siempre
  ESCRIBIR "fin"                // cierra
FIN INTENTAR                    // cierra
```

Se supone que `pedido` y `stock` tienen la misma longitud y que nadie más modifica el stock a la vez.

### 5. Traza de ejecución

`stock = [5, 2]` y `pedido = [3, 4]`:

```text
 paso                 i  stock  salida
 ------------------  --  -----  ----------
 valida 3 <= 5        0  [5,2]
 valida 4 > 2         1  [5,2]
 LANZAR               -  [5,2]
 CAPTURAR             -  [5,2]  sin exist.
 FINALMENTE           -  [5,2]  fin
```

El motivo completo es "sin existencias". Aunque la primera línea era válida, **no se descontó nada**.

Si se descontara mientras se valida, el stock habría quedado a medias en `[2,2]`.

### 6. Reto práctico

Escribe `LeerEdad(texto)` que devuelva un resultado explícito, usando `TextoAEntero` (3.4). Rechaza lo que no sea número y las edades mayores que 130.

#### Solución

Devuelve tres datos: éxito, edad y motivo.

```pseudo
FUNCION LeerEdad(texto)        // resultado
  ok, v <- TextoAEntero(texto) // convierte
  SI NOT ok ENTONCES           // no numero
    // informa el motivo
    DEVOLVER FALSO, 0, "no es numero"
  FIN SI                       // fin 1
  SI v > 130 ENTONCES          // excesiva
    // informa el motivo
    DEVOLVER FALSO, 0, "fuera de rango"
  FIN SI                       // fin 2
  DEVOLVER VERDADERO, v, ""    // exito
FIN FUNCION                    // cierra
```

```text
 texto     ok   edad   motivo
 ------    --   ----   --------------
 "25"       V    25
 "abc"      F     0    no es numero
 "131"      F     0    fuera de rango
 "130"      V   130
 "-1"       F     0    no es numero
```

`"-1"` se rechaza porque `TextoAEntero` no acepta el signo. El límite 130 es una decisión de diseño: documéntala.

## 6.8 Pruebas unitarias

### 1. Concepto intuitivo

Antes de montar un auto se revisa cada pieza. Una **prueba unitaria** comprueba una pieza pequeña de forma automática y repetible.

### 2. El fundamento

Una prueba ejecuta código con una entrada conocida y compara con el resultado esperado.

Estructura **AAA**:

1. **Preparar** (*arrange*).
2. **Actuar** (*act*).
3. **Afirmar** (*assert*).

Una buena prueba es rápida, determinista, independiente de las demás y clara cuando falla.

**Qué probar:**

- Casos normales.
- **Límites:** el valor exacto del borde y sus vecinos.
- Vacíos y tamaños mínimos.
- Entradas inválidas y errores esperados.
- Cada camino importante.

Agrupar entradas que se comportan igual se llama **clases de equivalencia**.

Los **dobles de prueba** reemplazan dependencias lentas o impredecibles:

- **Stub:** devuelve respuestas preparadas.
- **Fake:** implementación simple que funciona.
- **Mock** o **espía:** permite verificar cómo fue usado.

Dijkstra observó que las pruebas pueden mostrar la **presencia** de errores, no demostrar su ausencia. La **cobertura** dice qué código se ejecutó, no si se comprobó bien.

### 3. Esquema visual

```text
 [preparar] --> [actuar] --> [afirmar]
                              |    |
                        igual |    | distinto
                              v    v
                            PASA  FALLA

 Limites del rango 1..10:

   0    1    2   ...   9    10    11
  mal  bien bien      bien  bien  mal
```

### 4. Pseudocódigo paso a paso

Un probador mínimo y las pruebas de `Letra` (3.9).

```pseudo
FUNCION Afirmar(obt, esp, nombre) // compara
  SI obt = esp ENTONCES        // coincide
    DEVOLVER 0                 // 0 fallos
  FIN SI                       // fin prueba
  ESCRIBIR "FALLA", nombre     // informa
  ESCRIBIR esp, obt            // detalle
  DEVOLVER 1                   // 1 fallo
FIN FUNCION                    // cierra

FUNCION ProbarLetra(f)         // f: a probar
  // pares [nota, esperado]
  casos <- [[100,"A"], [90,"A"],
    [89,"B"], [60,"D"], [59,"F"],
    [0,"F"], [101,"invalida"]]
  fallos <- 0                  // contador
  // cada caso
  PARA i <- 0 HASTA LONGITUD(casos) - 1
  HACER                        // cada caso
    nota <- casos[i][0]        // entrada
    esp <- casos[i][1]         // esperado
    obt <- f(nota)             // actuar
    // afirma y suma
    fallos <- fallos + Afirmar(obt, esp, nota)
  FIN PARA                     // otro
  DEVOLVER fallos              // total
FIN FUNCION                    // cierra
// la lista casos: [nota, esperado]
// la linea del total afirma y suma
```

Recibir la función como parámetro permite probar distintas implementaciones.

### 5. Traza de ejecución

Probamos una versión con un defecto: usa `n > 90` en lugar de `n >= 90`.

```text
 nota   esperado   obtenido   fallos
 ----   --------   --------   ------
  100   A          A            0
   90   A          B            1
   89   B          B            1
   60   D          D            1
   59   F          F            1
    0   F          F            1
  101   invalida   invalida     1
```

Solo el caso **del límite**, 90, descubre el error. Los demás pasan.

### 6. Reto práctico

Diseña casos de prueba para `Envio(monto, lejano)` de 3.9. Cubre límites y todos los caminos.

#### Solución

```text
 monto   lejano   esperado   que cubre
 -----   ------   --------   -----------
    -1     F          -1     invalido
     0     F         800     minimo
  4999     F         800     bajo limite
  4999     V        1500     lejano
  5000     V           0     limite exacto
  5001     F           0     sobre limite
```

Se cubren las cuatro salidas posibles (-1, 0, 800 y 1500) y los dos bordes: 0 y 5000.

El caso `(5000, V)` verifica además que la regla de envío gratis tiene **prioridad** sobre el destino lejano. Es una decisión de negocio que la prueba deja registrada.

## 6.9 Desarrollo guiado por pruebas

### 1. Concepto intuitivo

Antes de fabricar una llave, defines qué cerradura debe abrir. Escribir primero la prueba aclara qué quieres del código.

### 2. El fundamento

El **desarrollo guiado por pruebas** (TDD) repite un ciclo corto:

1. **Rojo:** escribe una prueba que falle por la razón esperada.
2. **Verde:** escribe lo mínimo para que pase.
3. **Refactorizar:** mejora el diseño sin cambiar el comportamiento, con las pruebas en verde.

**Refactorizar** es cambiar la estructura interna, no lo que el programa hace.

Ver fallar la prueba al principio importa: si pasa antes de escribir el código, quizá no prueba nada.

Beneficios: obliga a pensar en la interfaz y el contrato antes que en los detalles, deja una red de seguridad y favorece piezas fáciles de probar.

Límites: no garantiza buen diseño ni ausencia de errores. Una prueba mal planteada confirma un comportamiento equivocado. En exploración, puede convenir experimentar primero y probar después.

Una práctica valiosa incluso sin TDD: al hallar un bug, escribe **primero una prueba que lo reproduzca**. Así no volverá sin que te enteres.

### 3. Esquema visual

```text
         +--------> [ ROJO ] ----------+
         |        prueba que falla     |
         |                             v
 [ REFACTORIZAR ] <------------- [ VERDE ]
   mejorar sin                    lo minimo
   cambiar conducta               para pasar
```

### 4. Pseudocódigo paso a paso

Reglas: dado un entero positivo, devolver `"Fizz"` si es múltiplo de 3, `"Buzz"` si lo es de 5, `"FizzBuzz"` si lo es de ambos, y si no, el número como texto.

Tras varios ciclos se llega a esta versión:

```pseudo
FUNCION Fizz(n)                // n > 0
  r <- ""                      // vacio
  SI n MOD 3 = 0 ENTONCES      // de 3?
    r <- UNIR(r, "Fizz")       // agrega
  FIN SI                       // fin 3
  SI n MOD 5 = 0 ENTONCES      // de 5?
    r <- UNIR(r, "Buzz")       // agrega
  FIN SI                       // fin 5
  SI r = "" ENTONCES           // ninguno
    DEVOLVER TEXTO(n)          // el numero
  FIN SI                       // fin prueba
  DEVOLVER r                   // palabra
FIN FUNCION                    // cierra
```

La construcción en partes evita un tercer caso especial para el 15.

### 5. Traza de ejecución

La historia de los ciclos:

```text
 ciclo  prueba nueva        antes  tras codigo
 -----  ------------------  -----  ----------
   1    Fizz(1) = "1"       rojo   verde
   2    Fizz(3) = "Fizz"    rojo   verde
   3    Fizz(5) = "Buzz"    rojo   verde
   4    Fizz(15)="FizzBuzz" rojo   verde
```

Traza de la versión final:

```text
  n    MOD 3  MOD 5   r           devuelve
 ----  -----  -----  ----------  ----------
   1     1      1    ""          "1"
   3     0      3    "Fizz"      "Fizz"
   5     2      0    "Buzz"      "Buzz"
  15     0      0    "FizzBuzz"  "FizzBuzz"
```

Tras cada refactorización se ejecutan **las cuatro** pruebas.

### 6. Reto práctico

Nueva regla: los múltiplos de 7 agregan `"Bazz"` al final. Aplica un ciclo: escribe la prueba, el cambio y calcula `Fizz(7)`, `Fizz(21)` y `Fizz(105)`.

#### Solución

**Rojo:** afirmar que `Fizz(7) = "Bazz"`. La versión actual devuelve `"7"`, así que falla.

**Verde:** añadir antes de la prueba `r = ""`:

```pseudo
SI n MOD 7 = 0 ENTONCES    // de 7?
  r <- UNIR(r, "Bazz")     // agrega
FIN SI                     // fin 7
```

```text
   n    r
 -----  --------------
    7   "Bazz"
   21   "FizzBazz"
  105   "FizzBuzzBazz"
```

**Refactorizar:** como ya hay tres reglas iguales, se podría usar una lista de pares `[divisor, palabra]` y un bucle. Las pruebas anteriores confirman que nada se rompió.

## 6.10 Depuración mental y metódica

### 1. Concepto intuitivo

Un buen médico no receta al azar: observa síntomas, plantea una causa posible y hace un examen para confirmarla o descartarla. Depurar es igual.

### 2. El fundamento

Método:

1. **Reproduce** el fallo de forma fiable.
2. **Reduce** el caso al más pequeño que aún falla.
3. Escribe lo **esperado** y lo **observado**.
4. Plantea **una hipótesis**.
5. Haz un experimento que pueda **refutarla**.
6. Corrige la **causa**, no solo el síntoma.
7. Añade una prueba que lo reproduzca (6.9).
8. Busca el mismo error en otros lugares.

**Bisección:** si hay un punto donde todo está bien y otro donde está mal, revisa la mitad. Es la búsqueda binaria (4.17). Sirve con líneas de código, con datos y con el historial de versiones, siempre que el fallo aparezca en un punto y permanezca.

La **depuración mental** es la traza de escritorio: ejecutas el código **como está escrito**, no como crees que está escrito.

Ayudas: lee el mensaje de error completo y la pila de llamadas; usa registros o un depurador; explica el código en voz alta a alguien o a un objeto.

Cambia **una cosa a la vez**. Si cambias cinco, no sabrás cuál fue.

### 3. Esquema visual

```text
 [observar] -> [hipotesis] -> [experimento]
                    ^               |
                    |   refutada    |
                    +---------------+
                                    |
                         confirmada v
                         [corregir + probar]

 Biseccion:  OK ....... ? ....... MAL
                        ^
                   revisar aqui
```

### 4. Pseudocódigo paso a paso

Este programa **tiene un error**. Debe calcular el promedio entero.

```pseudo
FUNCION PromedioMal(t)          // con bug
  n <- LONGITUD(t)              // cantidad
  s <- 0                        // suma
  PARA i <- 1 HASTA n - 1 HACER // recorre
    s <- s + t[i]               // acumula
  FIN PARA                      // otro
  DEVOLVER s DIV n              // promedio
FIN FUNCION                     // cierra
```

Reporte: con `[10, 10, 10]` devuelve 6 en lugar de 10.

Hipótesis posibles: (1) la división está mal; (2) la suma está incompleta. Experimento: trazar la suma antes de dividir.

### 5. Traza de ejecución

```text
  i   t[i]   s
 ---  ----  ----
  -     -     0
  1    10    10
  2    10    20
 al salir: s = 20, n = 3
 20 DIV 3 = 6
```

La suma debía ser 30. La hipótesis 2 se **confirma** y la 1 se descarta: dividir 30 entre 3 da 10.

La tabla muestra la causa: `i` nunca vale 0. El primer elemento se salta.

Corrección: `PARA i <- 0 HASTA n - 1 HACER`.

Además, una revisión del contrato: con la lista vacía hay división entre cero. Se documenta la precondición o se maneja el caso.

### 6. Reto práctico

Esta función debe hallar el máximo, pero falla con `[-5, -2, -9]`. Aplica el método y corrígela.

```pseudo
FUNCION MaximoMal(t)           // con bug
  m <- 0                       // inicial
  // recorre la lista
  PARA i <- 0 HASTA LONGITUD(t) - 1 HACER
    SI t[i] > m ENTONCES       // supera?
      m <- t[i]                // nuevo
    FIN SI                     // fin prueba
  FIN PARA                     // otro
  DEVOLVER m                   // maximo
FIN FUNCION                    // cierra
// el PARA recorre toda la lista
```

#### Solución

Esperado: -2. Observado: 0.

```text
  i   t[i]   t[i] > m?    m
 ---  ----   ---------   ---
  -     -        -        0
  0    -5        F        0
  1    -2        F        0
  2    -9        F        0
```

**Causa:** `m` empieza en 0, un valor que no está en la lista y es mayor que todos. El invariante de 1.3 ("`m` es el mayor de los revisados") es falso desde el inicio.

**Corrección:** exigir lista no vacía y empezar con `m <- t[0]`. Se añade la prueba con todos negativos para que no vuelva.

## 6.11 Compiladores e intérpretes

### 1. Concepto intuitivo

Para entender un libro en otro idioma puedes pedir una **traducción completa** o un **intérprete** que vaya traduciendo mientras escuchas. Los lenguajes de programación hacen algo parecido.

### 2. El fundamento

- Un **compilador** traduce un programa de un lenguaje a otro, a menudo de más alto a más bajo nivel, antes de ejecutarlo.
- Un **intérprete** ejecuta el programa directamente desde una representación suya, sin entregar antes un programa nativo independiente.

La frontera real es difusa. Muchas implementaciones combinan ambas ideas:

- Compilan a **bytecode**, instrucciones para una **máquina virtual**.
- Usan compilación **JIT** (*just in time*): traducen a código máquina durante la ejecución las partes más usadas.

Ser compilado o interpretado es propiedad de la **implementación**, no estrictamente del lenguaje.

Fases típicas:

1. **Análisis léxico:** caracteres a *tokens*.
2. **Análisis sintáctico:** tokens a un árbol.
3. **Análisis semántico:** nombres, tipos y reglas de significado.
4. **Optimización:** mejorar sin cambiar el comportamiento definido.
5. **Generación de código** o **evaluación**.

El **front-end** entiende el código; el **back-end** produce o ejecuta.

### 3. Esquema visual

```text
 codigo fuente
       |
       v
 [ Lexer ] --> tokens
       |
       v
 [ Parser ] --> AST
       |
       v
 [ Semantica ] --> AST verificado
       |
       +-----------------+
       v                 v
 [ Evaluar ]      [ Generar codigo ]
  resultado              |
                         v
                  [ maquina o VM ]
```

### 4. Pseudocódigo paso a paso

La estructura general del intérprete que construiremos. Cada función se escribe en las próximas secciones.

```pseudo
FUNCION Interpretar(fuente)     // texto
  tokens <- Lexer(fuente)       // 6.12
  arbol <- Parsear(tokens)      // 6.14
  valor <- Evaluar(arbol)       // 6.16
  DEVOLVER valor                // resultado
FIN FUNCION                     // cierra

FUNCION Compilar(fuente)        // variante
  tokens <- Lexer(fuente)       // igual
  arbol <- Parsear(tokens)      // igual
  codigo <- []                  // salida
  Generar(arbol, codigo)        // 6.16
  DEVOLVER codigo               // programa
FIN FUNCION                     // cierra
```

Nuestro lenguaje tiene expresiones aritméticas, así que la fase semántica será mínima.

### 5. Traza de ejecución

Para el texto `2 + 3 * 4`:

```text
 fase       produce
 ---------  ----------------------------
 fuente     "2 + 3 * 4"
 lexer      2, +, 3, *, 4, FIN
 parser     (+ 2 (* 3 4))
 evaluar    14
 generar    PUSH 2, PUSH 3, PUSH 4,
            MUL, ADD
```

`(+ 2 (* 3 4))` es una forma de escribir el árbol en texto: primero el operador y después sus hijos.

### 6. Reto práctico

¿Qué fase detecta cada error? (a) el carácter `@` en el programa; (b) `2 + * 3`; (c) usar una variable que no existe; (d) dividir entre una variable que vale 0.

#### Solución

```text
 error            fase que lo detecta
 --------------   ---------------------------
 (a) "@"          lexer: no forma un token
 (b) 2 + * 3      parser: orden invalido
 (c) sin definir  semantica o ejecucion
 (d) divisor 0    normalmente en ejecucion
```

Para (c), depende del lenguaje: uno con comprobación estática lo detecta antes de ejecutar; en nuestro intérprete aparecerá al evaluar.

En (d), el valor solo se conoce al ejecutar, aunque un compilador podría advertir si el divisor es la constante 0.

## 6.12 El analizador léxico (Lexer)

### 1. Concepto intuitivo

Al leer una frase no piensas letra por letra: reconoces palabras y signos. El **lexer** agrupa caracteres en piezas con significado.

### 2. El fundamento

Un **token** es una unidad del lenguaje: tiene un **tipo** y, si hace falta, un **valor**. El texto concreto que lo forma es el **lexema**.

En nuestro lenguaje:

- `NUM`: uno o más dígitos.
- `+ - * /`: operadores.
- `( )`: paréntesis.
- `FIN`: marca el final.

Los espacios separan y se descartan.

Los patrones léxicos se suelen describir con **expresiones regulares**; por ejemplo, un número es `[0-9]+`, "uno o más dígitos". Se reconocen con **autómatas finitos**: máquinas con una cantidad fija de estados.

Se usa la regla del **trozo más largo**: al ver dígitos, se leen todos juntos. `123` es un número, no tres.

El lexer **no** comprueba el orden. `2 2 + +` produce tokens válidos; es el parser quien lo rechazará.

Recorre cada carácter una vez: `O(n)`, contando la aritmética de cada dígito como un paso.

### 3. Esquema visual

```text
 texto:  1 2   +   3 *  ( 4 - 1 )

          |    |   |  |  | | | | |
          v    v   v  v  v v v v v
 tokens: NUM  [+] NUM [*] ( NUM - NUM ) FIN
          12        3       4       1
```

Autómata de un número:

```text
 (inicio) --digito--> ((numero)) --+
                          ^        | digito
                          +--------+
```

### 4. Pseudocódigo paso a paso

Cada token es un par `[tipo, valor]`.

```pseudo
FUNCION EsDigito(c)             // "0".."9"
  k <- CODIGO(c)                // codigo
  DEVOLVER k >= 48 AND k <= 57  // rango
FIN FUNCION                     // cierra

FUNCION Lexer(s)                // a tokens
  tk <- []                      // salida
  i <- 0                        // posicion
  MIENTRAS i < LONGITUD(s) HACER // quedan
    c <- s[i]                   // actual
    SI c = " " ENTONCES         // espacio
      i <- i + 1                // se salta
    SINO SI EsDigito(c) ENTONCES // numero
      v <- 0                    // valor
      // junta mientras coincida
      MIENTRAS i < LONGITUD(s) AND
        EsDigito(s[i]) HACER
        // Horner en base 10
        v <- v*10 + CODIGO(s[i]) - 48
        i <- i + 1              // avanza
      FIN MIENTRAS              // completo
      AGREGAR(tk, ["NUM", v])   // emite
    // es un simbolo?
    SINO SI Contiene("+-*/()", c) ENTONCES
      AGREGAR(tk, [c, c])       // simbolo
      i <- i + 1                // avanza
    SINO                        // otro
      LANZAR "caracter invalido" // error
    FIN SI                      // cierra
  FIN MIENTRAS                  // repite
  AGREGAR(tk, ["FIN", ""])      // marca
  DEVOLVER tk                   // tokens
FIN FUNCION                     // cierra
// el bucle interno junta los digitos
// con Horner en base 10, como en 3.4
// y la 3ra rama busca un simbolo
```

`Contiene(texto, c)` pregunta si el carácter está en el texto.

### 5. Traza de ejecución

`Lexer("12 + 3*(4-1)")`:

```text
  i   leido   token emitido
 ---  ------  --------------
  0   "12"    NUM 12
  2   " "     (ninguno)
  3   "+"     +
  4   " "     (ninguno)
  5   "3"     NUM 3
  6   "*"     *
  7   "("     (
  8   "4"     NUM 4
  9   "-"     -
 10   "1"     NUM 1
 11   ")"     )
 12   -       FIN
```

La columna `i` indica dónde **empieza** cada lexema.

### 6. Reto práctico

¿Qué tokens produce `"7+(40)"`? ¿Qué ocurre con `"3 $ 4"`? ¿Y con `"12 34"`?

#### Solución

```text
 "7+(40)"
 NUM 7, +, (, NUM 40, ), FIN

 "3 $ 4"
 NUM 3 ... al llegar a "$":
 error "caracter invalido"

 "12 34"
 NUM 12, NUM 34, FIN
```

En el último caso el lexer **no** protesta: ambos son tokens correctos. Que haya dos números seguidos es un problema de **sintaxis**, que descubrirá el parser.

Un lexer de uso real también guardaría la línea y la columna de cada token, para dar mensajes de error útiles.

## 6.13 Gramáticas formales

### 1. Concepto intuitivo

En español, "el gato duerme" está bien formado y "duerme el el" no. Una **gramática** son las reglas que dicen qué secuencias son válidas.

### 2. El fundamento

Una **gramática libre de contexto** tiene:

- **Terminales:** los tokens.
- **No terminales:** nombres de estructuras, como `expr`.
- **Producciones:** reglas para sustituir un no terminal.
- Un **símbolo inicial**.

Notación: `|` significa "o" y `{ }` significa "cero o más veces".

```text
 expr   = termino { ("+"|"-") termino }
 termino = factor { ("*"|"/") factor }
 factor = NUM | "(" expr ")" | "-" factor
```

La **precedencia** queda grabada en los niveles: una expresión suma términos y cada término multiplica factores. Por eso `*` se agrupa antes que `+`.

La repetición `{ }` permite agrupar de **izquierda a derecha**: `10 - 4 - 3` es `(10 - 4) - 3`.

La gramática es **recursiva**: `factor` puede contener una `expr` entre paréntesis. Esto permite anidar sin límite, algo que una expresión regular clásica no puede describir.

Una gramática es **ambigua** si alguna secuencia admite dos árboles distintos. `E = E "+" E | E "*" E | NUM` lo es, y los dos árboles dan resultados diferentes.

### 3. Esquema visual

Los dos árboles de la gramática ambigua para `2 + 3 * 4`:

```text
        +                    *
      /   \                /   \
     2     *              +     4
         /   \          /   \
        3     4        2     3

      vale 14              vale 20
```

Los niveles de nuestra gramática:

```text
 expr    -> + -      se agrupa al final
   |
 termino -> * /      se agrupa antes
   |
 factor  -> NUM ( )  lo mas pegado
```

### 4. Pseudocódigo paso a paso

Para ver la ambigüedad, calculamos **todos** los valores posibles. `x` alterna números y operadores `+` o `*`.

```pseudo
// valores de x entre las posiciones a y b
// a y b apuntan a numeros
FUNCION Valores(x, a, b)        // todos
  SI a = b ENTONCES             // un numero
    DEVOLVER [x[a]]             // su valor
  FIN SI                        // fin base
  r <- []                       // salida
  p <- a + 1                    // 1er oper.
  MIENTRAS p < b HACER          // como raiz
    izq <- Valores(x, a, p - 1) // lado 1
    der <- Valores(x, p + 1, b) // lado 2
    // cada valor izq
    PARA i <- 0 HASTA LONGITUD(izq) - 1
    HACER                       // cada izq
      // cada valor der
      PARA j <- 0 HASTA LONGITUD(der) - 1
      HACER                     // cada der
        // combina los lados
        AGREGAR(r, Op(x[p], izq[i], der[j]))
      FIN PARA                  // otro der
    FIN PARA                    // otro izq
    p <- p + 2                  // otro oper.
  FIN MIENTRAS                  // repite
  DEVOLVER r                    // lista
FIN FUNCION                     // cierra
// Op aplica el operador a dos numeros
// la linea del medio combina ambos lados
```

### 5. Traza de ejecución

`Valores([2,"+",3,"*",4], 0, 4)`:

```text
 raiz   izquierda      derecha        valor
 ----   ------------   ------------   -----
  +     [2]            3*4 -> [12]      14
  *     2+3 -> [5]     [4]              20
 devuelve: [14, 20]
```

Dos árboles, dos resultados. Un lenguaje no puede dejarlo sin decidir.

Con nuestra gramática por niveles solo existe el primero:

```text
 expr
  = termino + termino
  = factor  + factor * factor
  = 2       + 3 * 4
```

### 6. Reto práctico

Con nuestra gramática, ¿son válidas estas secuencias? (a) `- - 5`; (b) `(2 + 3) * 4`; (c) `2 3`; (d) `(1 + )`.

#### Solución

- (a) **Válida.** `factor` puede ser `"-" factor`, dos veces: es `-(-5)`.
- (b) **Válida.** El paréntesis es un `factor` que contiene una `expr`.
- (c) **Inválida.** Después de un factor solo puede venir un operador, un `)` o el final.
- (d) **Inválida.** Tras `+` debe venir un `termino`, y `)` no puede empezar uno.

```text
 que puede empezar un factor:
   NUM    (    -
```

Saber qué tokens pueden **empezar** cada regla es lo que permite al parser decidir mirando solo el siguiente.

## 6.14 El analizador sintáctico (Parser)

### 1. Concepto intuitivo

El lexer te dio las palabras. El **parser** descubre cómo se agrupan: qué va con qué.

### 2. El fundamento

El parser comprueba que los tokens cumplen la gramática y construye una estructura.

Usaremos **descenso recursivo**: una función por cada regla.

- `{ ... }` se convierte en un `MIENTRAS`.
- `|` se convierte en un `SI`.
- Un no terminal se convierte en una **llamada**.
- Un terminal se **comprueba y consume**.

La recursión de la gramática se convierte en recursión del código: la pila de llamadas (3.7) recuerda en qué paréntesis estamos.

Nuestro parser decide mirando **un solo token** por adelantado. Es una técnica de la familia **LL(1)**.

Una regla como `expr = expr "+" termino` es **recursiva por la izquierda**: implementada tal cual, `Expr` se llamaría a sí misma sin consumir nada, sin fin. Por eso usamos la forma con repetición.

Al final hay que exigir el token `FIN`. Si no, `2 3` se aceptaría parcialmente.

Cada token se consume una vez: `O(n)`. Muchísimos paréntesis anidados pueden agotar la pila.

### 3. Esquema visual

```text
 Parsear
   +- Expr
       +- Termino -- Factor (12)
       |  "+"
       +- Termino
            +- Factor (3)
            |  "*"
            +- Factor "("
                 +- Expr
                     +- Termino (4)
                     |  "-"
                     +- Termino (1)
                 ")"
```

### 4. Pseudocódigo paso a paso

`p` es un registro con `tk` (tokens) y `pos`. Los nodos se definen así: `Num(v)`, `Neg(hijo)` y `Bin(op, izq, der)`; todos tienen un campo `tipo`.

```pseudo
FUNCION Actual(p)              // mira
  DEVOLVER p.tk[p.pos][0]      // su tipo
FIN FUNCION                    // cierra

FUNCION Avanzar(p)             // consume
  t <- p.tk[p.pos]             // el token
  p.pos <- p.pos + 1           // siguiente
  DEVOLVER t                   // entrega
FIN FUNCION                    // cierra

FUNCION Exigir(p, tipo)        // obligado
  SI Actual(p) <> tipo ENTONCES // otro?
    LANZAR "error de sintaxis" // falla
  FIN SI                       // fin prueba
  Avanzar(p)                   // consume
FIN FUNCION                    // cierra

FUNCION Expr(p)                // sumas
  n <- Termino(p)              // primero
  // mas sumas o restas
  MIENTRAS Actual(p) = "+" OR
    Actual(p) = "-" HACER
    op <- Avanzar(p)[0]        // operador
    d <- Termino(p)            // derecho
    n <- NUEVO Bin(op, n, d)   // agrupa
  FIN MIENTRAS                 // a la izq
  DEVOLVER n                   // subarbol
FIN FUNCION                    // cierra
// el bucle toma cada + o -

FUNCION Termino(p)             // productos
  n <- Factor(p)               // primero
  // mas productos
  MIENTRAS Actual(p) = "*" OR
    Actual(p) = "/" HACER
    op <- Avanzar(p)[0]        // operador
    d <- Factor(p)             // derecho
    n <- NUEVO Bin(op, n, d)   // agrupa
  FIN MIENTRAS                 // a la izq
  DEVOLVER n                   // subarbol
FIN FUNCION                    // cierra
// el bucle toma cada * o /

FUNCION Factor(p)              // lo basico
  SI Actual(p) = "NUM" ENTONCES // numero
    // hoja con su valor
    DEVOLVER NUEVO Num(Avanzar(p)[1])
  // signo negativo
  SINO SI Actual(p) = "-" ENTONCES
    Avanzar(p)                 // consume -
    // niega el factor
    DEVOLVER NUEVO Neg(Factor(p))
  // abre parentesis
  SINO SI Actual(p) = "(" ENTONCES
    Avanzar(p)                 // consume (
    n <- Expr(p)               // interior
    Exigir(p, ")")             // cierre
    DEVOLVER n                 // subarbol
  FIN SI                       // ninguno
  LANZAR "se esperaba un valor" // error
FIN FUNCION                    // cierra
// 2da rama: signo; 3ra: parentesis

FUNCION Parsear(tokens)        // entrada
  p <- NUEVO Cursor(tokens, 0) // inicio
  n <- Expr(p)                 // analiza
  Exigir(p, "FIN")             // nada mas
  DEVOLVER n                   // arbol
FIN FUNCION                    // cierra
```

### 5. Traza de ejecución

Parsear `10 - 4 - 3`:

```text
 accion               token  n construido
 -------------------  -----  -------------
 Expr pide Termino    10     10
 mira "-": entra      -      10
 consume, Termino     4      10
 agrupa               -      (- 10 4)
 mira "-": sigue      -      (- 10 4)
 consume, Termino     3      (- 10 4)
 agrupa               FIN    (- (- 10 4) 3)
 Exigir FIN: correcto
```

El árbol se agrupa a la izquierda y vale 3. Agrupado a la derecha, daría 9: otro resultado.

### 6. Reto práctico

¿En qué función y con qué mensaje fallan `"2 +"`, `"(5"` y `"2 3"`?

#### Solución

```text
 texto   falla en  mensaje
 ------  --------  ---------------------
 "2 +"   Factor    se esperaba un valor
 "(5"    Exigir    error de sintaxis
 "2 3"   Exigir    error de sintaxis
```

- `"2 +"`: tras `+` se pide un término, y `Factor` encuentra `FIN`.
- `"(5"`: `Factor` exige `)` y encuentra `FIN`.
- `"2 3"`: `Expr` termina tras el 2. `Parsear` exige `FIN` y encuentra otro número.

El tercer caso muestra por qué es imprescindible la última comprobación.

## 6.15 El árbol sintáctico (AST)

### 1. Concepto intuitivo

Un mapa conceptual conserva las ideas y sus relaciones, y deja fuera las muletillas. El **AST** conserva la estructura del programa y descarta los detalles de escritura.

### 2. El fundamento

El **árbol de sintaxis abstracta** representa la estructura con significado.

- Las **hojas** son valores o nombres.
- Los **nodos internos** son operaciones.

Es "abstracto" porque omite lo que ya queda expresado por la forma. Los **paréntesis desaparecen**: su efecto es la posición de cada nodo. Los espacios tampoco están.

Un **árbol de derivación** o concreto, en cambio, reflejaría cada regla y símbolo de la gramática.

Nuestros nodos:

- `Num(valor)`: hoja.
- `Neg(hijo)`: un hijo.
- `Bin(op, izq, der)`: dos hijos.

Casi todo lo posterior es un **recorrido** del AST (4.11), con una acción distinta en cada tipo de nodo: mostrarlo, comprobar tipos, optimizar, evaluar o generar código.

El **postorden** es natural para calcular: primero los hijos y después la operación del padre.

Formateadores y analizadores de código también trabajan sobre árboles, aunque a menudo conservan además comentarios y posiciones.

### 3. Esquema visual

AST de `12 + 3 * (4 - 1)`:

```text
              Bin +
             /     \
        Num 12     Bin *
                  /     \
              Num 3     Bin -
                       /     \
                   Num 4    Num 1
```

Textos distintos, mismo árbol:

```text
 "2+3"      "(2 + 3)"      "((2)+3)"
        \        |        /
              Bin +
             /     \
         Num 2    Num 3
```

### 4. Pseudocódigo paso a paso

Mostraremos el árbol en notación **prefija**.

```pseudo
FUNCION Mostrar(n)              // a texto
  SI n.tipo = "Num" ENTONCES    // hoja
    DEVOLVER TEXTO(n.valor)     // numero
  // es una negacion
  SINO SI n.tipo = "Neg" ENTONCES
    h <- Mostrar(n.hijo)        // interior
    // arma el texto
    DEVOLVER Unir3("(neg ", h, ")")
  FIN SI                        // si no
  a <- Mostrar(n.izq)           // hijo 1
  b <- Mostrar(n.der)           // hijo 2
  r <- Unir3("(", n.op, " ")    // abre
  r <- Unir3(r, a, " ")         // izq
  DEVOLVER Unir3(r, b, ")")     // cierra
FIN FUNCION                     // cierra
// la 2da rama muestra la negacion

FUNCION Contar(n)               // nodos
  SI n.tipo = "Num" ENTONCES    // hoja
    DEVOLVER 1                  // uno
  // es una negacion
  SINO SI n.tipo = "Neg" ENTONCES
    DEVOLVER 1 + Contar(n.hijo) // y su hijo
  FIN SI                        // si no
  // nodo y dos hijos
  DEVOLVER 1 + Contar(n.izq) + Contar(n.der)
FIN FUNCION                     // cierra
// 2da rama: negacion; final: binario
```

### 5. Traza de ejecución

`Mostrar` se resuelve de las hojas hacia la raíz:

```text
 subarbol    texto devuelto
 ---------   -----------------------
 Num 4       4
 Num 1       1
 Bin -       (- 4 1)
 Num 3       3
 Bin *       (* 3 (- 4 1))
 Num 12      12
 Bin +       (+ 12 (* 3 (- 4 1)))
```

`Contar` da 7 nodos: cuatro números y tres operaciones.

### 6. Reto práctico

Dibuja el AST de `-(2 + 5) * 3` y escribe su forma prefija.

#### Solución

El signo menos se aplica al `factor` que le sigue, que aquí es todo el paréntesis.

```text
           Bin *
          /     \
        Neg    Num 3
         |
       Bin +
      /     \
   Num 2   Num 5
```

Forma prefija:

```text
 (* (neg (+ 2 5)) 3)
```

Tiene **6 nodos** y vale -21. Los paréntesis del texto original no son nodos: decidieron que `Bin +` quedara **debajo** de `Neg`.

## 6.16 Evaluar y generar código

### 1. Concepto intuitivo

Con el árbol en la mano hay dos caminos: calcular el resultado ahora (**evaluar**) o escribir las instrucciones para calcularlo después (**generar código**).

### 2. El fundamento

**Evaluar** es un recorrido en postorden: evaluar los hijos y aplicar la operación.

Hay que definir la **semántica** de cada operación. En nuestro lenguaje:

- `+`, `-`, `*`: aritmética entera.
- `/`: división entera (`DIV`). Es error si el divisor es 0 o si algún operando es negativo.

Para generar código usaremos una **máquina de pila** con estas instrucciones: `PUSH v`, `NEG`, `ADD`, `SUB`, `MUL` y `DIV`.

Regla de generación: primero el código de los hijos y después la instrucción del padre. El resultado es la **notación postfija** de 4.7.

Invariante: ejecutar el código de un subárbol deja **exactamente un valor nuevo** en la pila.

Un compilador puede **optimizar**. El **plegado de constantes** calcula durante la compilación `3 * 4` y emite `PUSH 12`. Una optimización solo es válida si conserva el comportamiento, incluidos los errores que el lenguaje exige.

Este esquema de bytecode se parece en la idea al de varias máquinas virtuales reales.

### 3. Esquema visual

```text
 AST ---------> Evaluar ---------> 21
  |
  +--> Generar --> PUSH 12
                   PUSH 3
                   PUSH 4
                   PUSH 1
                   SUB
                   MUL
                   ADD ----> VM ----> 21
```

### 4. Pseudocódigo paso a paso

```pseudo
FUNCION Aplicar(op, a, b)       // calcula
  SI op = "+" ENTONCES          // suma
    DEVOLVER a + b              // r
  SINO SI op = "-" ENTONCES     // resta
    DEVOLVER a - b              // r
  SINO SI op = "*" ENTONCES     // producto
    DEVOLVER a * b              // r
  FIN SI                        // queda "/"
  // division valida?
  SI b = 0 OR a < 0 OR b < 0 ENTONCES
    LANZAR "division invalida"  // error
  FIN SI                        // fin guarda
  DEVOLVER a DIV b              // cociente
FIN FUNCION                     // cierra
// la guarda valida la division

FUNCION Evaluar(n)              // el AST
  SI n.tipo = "Num" ENTONCES    // hoja
    DEVOLVER n.valor            // su valor
  // es una negacion
  SINO SI n.tipo = "Neg" ENTONCES
    DEVOLVER 0 - Evaluar(n.hijo) // opuesto
  FIN SI                        // binario
  a <- Evaluar(n.izq)           // hijo 1
  b <- Evaluar(n.der)           // hijo 2
  DEVOLVER Aplicar(n.op, a, b)  // opera
FIN FUNCION                     // cierra
// 2da rama: negacion

FUNCION Generar(n, cod)         // emite
  SI n.tipo = "Num" ENTONCES    // hoja
    // apila el numero
    AGREGAR(cod, ["PUSH", n.valor])
  // es una negacion
  SINO SI n.tipo = "Neg" ENTONCES
    Generar(n.hijo, cod)        // hijo
    AGREGAR(cod, ["NEG", 0])    // opera
  SINO                          // binario
    Generar(n.izq, cod)         // hijo 1
    Generar(n.der, cod)         // hijo 2
    // luego la operacion
    AGREGAR(cod, [Nombre(n.op), 0])
  FIN SI                        // cierra
FIN FUNCION                     // cierra
// hoja: PUSH; 2da rama: negacion
// Nombre: + ADD, - SUB, * MUL, / DIV

FUNCION Ejecutar(cod)           // la VM
  pila <- []                    // vacia
  // cada instruccion
  PARA i <- 0 HASTA LONGITUD(cod) - 1
  HACER                         // en orden
    ins <- cod[i][0]            // cual
    SI ins = "PUSH" ENTONCES    // apilar
      AGREGAR(pila, cod[i][1])  // el valor
    // cambia el signo
    SINO SI ins = "NEG" ENTONCES
      x <- QuitarUltimo(pila)   // saca
      AGREGAR(pila, 0 - x)      // opuesto
    SINO                        // binaria
      b <- QuitarUltimo(pila)   // derecho
      a <- QuitarUltimo(pila)   // izquierdo
      s <- Simbolo(ins)         // + - * /
      // apila el resultado
      AGREGAR(pila, Aplicar(s, a, b))
    FIN SI                      // cierra
  FIN PARA                      // otra
  DEVOLVER pila[0]              // resultado
FIN FUNCION                     // cierra
// Simbolo es lo inverso de Nombre
// 2da rama de la VM: NEG
// la ultima linea apila el resultado
```

La máquina supone código bien formado, como el que produce `Generar`.

### 5. Traza de ejecución

Ejecución del código de `12 + 3 * (4 - 1)`:

```text
 instruccion   pila (base -> cima)
 -----------   -------------------
 PUSH 12       12
 PUSH 3        12 3
 PUSH 4        12 3 4
 PUSH 1        12 3 4 1
 SUB           12 3 3
 MUL           12 9
 ADD           21
```

El resultado es **21**, igual que el de `Evaluar`. Comparar las dos vías es una excelente forma de probarlas.

### 6. Reto práctico

Genera el código de `(8 - 2) * -3` y ejecútalo. Después aplica plegado de constantes a `2 * 3 + 4`.

#### Solución

```text
 instruccion   pila
 -----------   ------
 PUSH 8        8
 PUSH 2        8 2
 SUB           6
 PUSH 3        6 3
 NEG           6 -3
 MUL           -18
```

El resultado es **-18**.

Plegado: el árbol de `2 * 3 + 4` solo tiene constantes. Se calcula de abajo hacia arriba: `2 * 3` es 6 y `6 + 4` es 10.

```text
 sin optimizar: PUSH 2, PUSH 3, MUL,
                PUSH 4, ADD
 optimizado:    PUSH 10
```

## 6.17 Arquitectura por capas

### 1. Concepto intuitivo

En un restaurante, quien atiende toma el pedido, la cocina prepara y la bodega guarda. Cada zona tiene su función y hay una manera ordenada de comunicarse.

### 2. El fundamento

Una arquitectura por capas separa responsabilidades:

- **Presentación:** recibe peticiones y muestra respuestas.
- **Aplicación:** coordina los casos de uso.
- **Dominio:** las reglas del negocio.
- **Infraestructura:** base de datos, red, archivos.

En el modelo **clásico**, cada capa usa la que está debajo, y el dominio acaba dependiendo de la infraestructura.

Los estilos **hexagonal** (puertos y adaptadores) y **limpia** invierten esa última flecha con el principio de 5.12: el núcleo define interfaces, llamadas **puertos**, y la infraestructura las implementa con **adaptadores**.

La **regla de dependencia** de estos estilos: las dependencias del código apuntan hacia el núcleo.

Ventajas: las reglas se prueban sin base de datos ni pantalla, y los detalles se pueden cambiar.

Costos: más archivos, más conversiones y más indirección.

Sistemas pequeños pueden necesitar mucho menos. Y separar en capas no obliga a separar en **servicios** distribuidos, que añaden fallos de red y complejidad. Un **monolito modular** bien organizado es un excelente punto de partida.

### 3. Esquema visual

```text
 [ Presentacion ]
        |
        v
 [ Aplicacion: casos de uso ]
        |
        v
 [ Dominio: reglas ] <--- implementan ---+
        |                                |
        | define y usa                   |
        v                                |
 << Puerto: Repositorio >>   [ Adaptador BD ]
                             [ Adaptador RAM ]
```

El puerto pertenece al núcleo. Los adaptadores viven fuera.

### 4. Pseudocódigo paso a paso

Un gestor de tareas con una regla: el título no puede estar vacío ni repetido.

```pseudo
INTERFAZ RepoTareas             // puerto
  METODO Existe(titulo)         // consulta
  // devuelve VERDADERO o FALSO
  METODO Agregar(titulo)        // guarda
FIN INTERFAZ                    // cierra

CLASE CrearTarea                // caso uso
  PRIVADO repo                  // el puerto
  CONSTRUCTOR(r)                // inyecta
    ESTE.repo <- r              // guarda
  FIN CONSTRUCTOR               // listo
  METODO Ejecutar(titulo)       // regla
    SI titulo = "" ENTONCES     // vacio
      DEVOLVER "titulo vacio"   // rechaza
    FIN SI                      // fin 1
    // ya existe?
    SI ESTE.repo.Existe(titulo) ENTONCES
      DEVOLVER "repetida"       // rechaza
    FIN SI                      // fin 2
    ESTE.repo.Agregar(titulo)   // guarda
    DEVOLVER "creada"           // exito
  FIN METODO                    // fin
FIN CLASE                       // cierra
// la 2da regla consulta el puerto

// adaptador de memoria
CLASE RepoEnMemoria IMPLEMENTA RepoTareas
  PRIVADO datos                 // lista
  CONSTRUCTOR()                 // nace
    ESTE.datos <- []            // vacia
  FIN CONSTRUCTOR               // listo
  METODO Existe(titulo)         // cumple
    // busca en la lista
    DEVOLVER Pertenece(titulo, ESTE.datos)
  FIN METODO                    // fin
  METODO Agregar(titulo)        // cumple
    AGREGAR(ESTE.datos, titulo) // guarda
  FIN METODO                    // fin
FIN CLASE                       // cierra
// este es un adaptador de memoria
```

Con usuarios simultáneos, comprobar y agregar tendría una carrera (5.19). La base de datos real debería garantizar la unicidad.

### 5. Traza de ejecución

```text
 titulo   vacio existe respuesta     datos
 -------  ----- ------ ------------  ------
 "Leer"     F     F    creada        [Leer]
 "Leer"     F     V    repetida      [Leer]
 ""         V     -    titulo vacio  [Leer]
```

Probamos todas las reglas del caso de uso **sin base de datos**, usando el adaptador en memoria como fake.

### 6. Reto práctico

Ubica cada elemento en su capa: (a) "un pedido no puede tener total negativo"; (b) leer el formulario web; (c) escribir en la base de datos; (d) "al confirmar un pedido: validar, guardar y avisar".

#### Solución

```text
 elemento   capa              razon
 --------   ---------------   ----------------
   (a)      Dominio           regla del negocio
   (b)      Presentacion      entrada
   (c)      Infraestructura   detalle tecnico
   (d)      Aplicacion        coordina pasos
```

En (d), la aplicación decide el **orden** de los pasos; cada regla sigue en el dominio y cada envío o escritura se hace tras un puerto.

Una prueba útil: si cambias de web a línea de comandos, ¿hay que tocar la regla (a)? No debería.

## 6.18 Proyecto final: mini intérprete

### 1. Concepto intuitivo

Vas a unir el recorrido completo. Tu intérprete aceptará líneas como `a = 2 + 3` y recordará los valores para las siguientes.

Es un lenguaje diminuto, pero es **un lenguaje**.

### 2. El fundamento

Ampliamos lo construido:

- **Nuevos tokens:** `ID` (nombres de letras minúsculas) y `=`.
- **Nueva gramática:**

```text
 linea  = ID "=" expr
        | expr
 factor = NUM | ID | "(" expr ")"
        | "-" factor
```

- **Nuevos nodos:** `Var(nombre)` y `Asigna(nombre, valor)`.
- **Entorno:** una tabla hash (4.10) que asocia cada nombre con su valor. Es el **estado** (5.2) del programa.

Una `linea` puede empezar con `ID` en las dos alternativas. Para decidir miramos **dos** tokens: es asignación solo si el primero es `ID` y el segundo es `=`.

Si una expresión usa un nombre ausente del entorno, es un error semántico, detectado aquí al ejecutar.

Si falla una línea, **no debe cambiar** el entorno. Se consigue evaluando primero y guardando solo al final (6.7).

### 3. Esquema visual

```text
 linea --> [Lexer] --> [Parser] --> AST
                                     |
                                     v
                  +--------+    [Evaluar]
                  | ENTORNO|<------>|
                  | a: 5   |        v
                  | b: 20  |    resultado
                  +--------+
```

AST de `b = a * 4`:

```text
        Asigna b
            |
          Bin *
         /     \
     Var a    Num 4
```

### 4. Pseudocódigo paso a paso

Solo se muestra lo **nuevo**. Primero, una rama más en `Lexer`, antes del `SINO` final:

```pseudo
// EsLetra: codigo de 97 a 122
SINO SI EsLetra(c) ENTONCES    // nombre
  nom <- ""                    // vacio
  // junta mientras coincida
  MIENTRAS i < LONGITUD(s) AND
    EsLetra(s[i]) HACER
    nom <- UNIR(nom, s[i])     // junta
    i <- i + 1                 // avanza
  FIN MIENTRAS                 // completo
  AGREGAR(tk, ["ID", nom])     // emite
// el bucle toma todas las letras
```

El símbolo `=` se añade al texto de símbolos: `"+-*/()="`.

Después, el parser y la evaluación:

```pseudo
// nueva rama dentro de Factor
SINO SI Actual(p) = "ID" ENTONCES
  // nodo de nombre
  DEVOLVER NUEVO Var(Avanzar(p)[1])
// crea un nodo con el nombre

FUNCION ParsearLinea(tokens)   // linea
  p <- NUEVO Cursor(tokens, 0) // inicio
  // es asignacion?
  SI Actual(p) = "ID" AND
    tokens[1][0] = "=" ENTONCES
    nom <- Avanzar(p)[1]       // nombre
    Avanzar(p)                 // el "="
    // nodo de asignacion
    n <- NUEVO Asigna(nom, Expr(p))
  SINO                         // expresion
    n <- Expr(p)               // analiza
  FIN SI                       // cierra
  Exigir(p, "FIN")             // nada mas
  DEVOLVER n                   // arbol
FIN FUNCION                    // cierra
// la condicion mira dos tokens

// ramas nuevas de Evaluar(n, ent)
SI n.tipo = "Var" ENTONCES     // lectura
  // existe el nombre?
  SI NOT TIENE(ent, n.nombre) ENTONCES
    LANZAR "nombre sin definir" // error
  FIN SI                       // fin guarda
  DEVOLVER ent[n.nombre]       // su valor
FIN SI                         // fin Var
SI n.tipo = "Asigna" ENTONCES  // escritura
  v <- Evaluar(n.valor, ent)   // primero
  ent[n.nombre] <- v           // despues
  DEVOLVER v                   // informa
FIN SI                         // fin Asigna
// la guarda exige que exista

FUNCION Sesion(lineas)         // programa
  ent <- CrearMapa()           // entorno
  // cada linea
  PARA i <- 0 HASTA LONGITUD(lineas) - 1
  HACER                        // cada una
    INTENTAR                   // protege
      tk <- Lexer(lineas[i])   // tokens
      arbol <- ParsearLinea(tk) // AST
      // evalua y muestra
      ESCRIBIR Evaluar(arbol, ent)
    CAPTURAR motivo            // fallo
      ESCRIBIR motivo          // informa
    FIN INTENTAR               // sigue
  FIN PARA                     // otra
FIN FUNCION                    // cierra
// la 3ra linea protegida evalua y muestra
```

En las ramas antiguas de `Evaluar`, las llamadas recursivas deben pasar también `ent`. Como `Lexer` usa `Contiene` y el parser reutiliza `Expr`, no hay que reescribir lo demás.

### 5. Traza de ejecución

`Sesion(["a = 2 + 3", "b = a * 4", "b - a"])`:

```text
 linea       AST                 salida
 ----------  ------------------  ------
 a = 2 + 3   (= a (+ 2 3))          5
 b = a * 4   (= b (* a 4))         20
 b - a       (- b a)               15
```

El entorno tras cada línea:

```text
 linea     a    b
 -------  ---  ---
 1         5    -
 2         5   20
 3         5   20
```

Una línea con error:

```text
 linea       salida              entorno
 ----------  ------------------  -----------
 a = c + 1   nombre sin definir  a=5, b=20
```

La variable `a` conserva su 5: el fallo ocurrió **antes** de guardar.

### 6. Reto práctico

Añade el operador `%` (resto), con la misma precedencia que `*` y las mismas restricciones que `/`. Indica todos los cambios y traza `17 % 5 * 3`.

#### Solución

Hay que tocar cuatro puntos:

1. **Lexer:** añadir `%` al texto de símbolos.
2. **Gramática y `Termino`:** aceptar `%` en la condición del bucle.
3. **`Aplicar`:** tratar el caso después de la guarda de división:

```pseudo
// "/" y "%" comparten la guarda anterior
SI op = "%" ENTONCES        // resto
  DEVOLVER a MOD b          // calcula
FIN SI                      // fin resto
```

4. **Generador y VM:** `Nombre` y `Simbolo` deben relacionar `%` con `MOD`.

```text
 accion           arbol           valor
 ---------------  --------------  -----
 Factor           17                17
 agrupa "%" 5     (% 17 5)           2
 agrupa "*" 3     (* (% 17 5) 3)     6
```

El resultado es **6**. Si `%` estuviera en otro nivel, `17 % (5 * 3)` daría 2: la gramática define el significado.

No olvides las pruebas: un caso normal, la precedencia y el divisor 0.

## Cierre del Módulo 6

Comprueba que puedes explicar:

- [ ] Cohesión y acoplamiento.
- [ ] Qué es y qué no es un patrón.
- [ ] Singleton, Factory, Observer y Strategy.
- [ ] Cómo comunicar y manejar errores.
- [ ] Cómo elegir casos de prueba.
- [ ] El ciclo rojo, verde, refactorizar.
- [ ] Cómo depurar con hipótesis.
- [ ] Las fases de un compilador.
- [ ] Qué hacen el lexer y el parser.
- [ ] Para qué sirve el AST.
- [ ] La regla de dependencia.

---

---

[← Anterior](05-modulo-5-paradigmas-y-modelos-de-programacion.md) · [Índice](README.md) · [Siguiente →](07-epilogo-de-cero-a-arquitecto.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
