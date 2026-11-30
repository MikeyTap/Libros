[← Anterior](00-indice-general.md) · [Índice](README.md) · [Siguiente →](02-el-censo-de-los-cielos.md)

# Capítulo 1. La estación sorda

## Escena 1: El teléfono que no sabía que oía

—Primer enigma —dijo Valcárcel, y conectó el receptor al teléfono—. Esta cajita entrega números sin parar. Casi un millón de parejas por segundo. ¿Qué dicen?

Teseo observó el torrente que cruzaba la consola.

—No puedo saberlo. Son números sin etiquetas.

—Excelente. Es la respuesta más útil que podías darme. El receptor no entrega voces, ni Morse, ni fotografías. Entrega medidas. Todo lo demás lo tiene que *deducir* el programa.

—Entonces la aplicación es un detective.

—Una cadena de detectives. Escucha el caso completo antes de entrar en los detalles.

La doctora dibujó el recorrido en la pizarra:

1. Un satélite emite una señal de radio.
2. La antena la capta, mezclada con ruido y con otras señales.
3. El receptor, un **RTL-SDR**, la convierte en números.
4. El teléfono lee esos números por el cable USB.
5. El programa aísla el canal que interesa.
6. Un demodulador convierte el canal en sonido o en bits.
7. La aplicación muestra, reproduce y graba el resultado.

—**SDR** significa *radio definida por software* —continuó—. En una radio tradicional, buena parte del trabajo lo hacen circuitos. Aquí, los circuitos hacen lo mínimo y el programa hace el resto.

—¿Qué ventaja tiene?

—Cambiar un circuito exige soldar. Cambiar un algoritmo exige escribir. Y cuando el algoritmo se equivoca, podemos repetir el experimento sobre la misma grabación.

—La Tercera Ley.

—Ya empiezas.

### El propósito de la aplicación

HJ8MEC Radio tiene dos pestañas:

- **Radar:** muestra qué satélites hay sobre el horizonte, cuándo serán los próximos pases y en qué frecuencia escucharlos.
- **Radio:** contiene cinco puestos de trabajo: *Automático*, *Escucha*, *SSTV*, *Meteor* y *Repetidores*.

Un **pase** es el intervalo en que un satélite está por encima del horizonte del observador. En una órbita baja dura unos pocos minutos. No se puede pedir al satélite que repita.

### Lo que hoy no hace

Valcárcel señaló la pizarra con el dedo.

—Antes de admirar nada, la Primera Ley. ¿Qué no funciona?

La respuesta, según las pruebas del proyecto, es esta:

- La detección automática de imágenes **SSTV** tiene un defecto confirmado: no reconoce la cabecera estándar y no dibuja la imagen.
- La recepción de imágenes de los satélites **Meteor-M** se construyó de nuevo y funciona con una señal simulada, pero todavía **no se ha probado con un pase real**.
- La interfaz no se ha verificado todavía en un teléfono.

—¿Por qué estudiar un programa con defectos y dudas?

—Porque todos los programas interesantes los tienen. La diferencia está entre quien los conoce y quien los descubre en el peor momento. El capítulo 11 trata el defecto de SSTV y la historia de los Meteor.

## Escena 2: Los planos de la ciudad

—Un programa no es una sola hoja de papel —dijo la doctora—. Es una ciudad con planos. Abre el primero.

### El entorno de trabajo

- **Kotlin** es el lenguaje en que está escrita la aplicación.
- **Android** es el sistema operativo del teléfono. La app necesita Android 8.0 (API 26) como mínimo y apunta a la API 34.
- **JDK 17** aporta las herramientas de Java que usa la compilación.
- **Gradle 8.7** es el constructor: lee los planos, descarga dependencias, compila y empaqueta.
- **Android Gradle Plugin 8.5.2** enseña a Gradle a construir aplicaciones Android.
- **Jetpack Compose** es la biblioteca con la que se dibuja la interfaz.

**Compilar** es traducir el texto que escribimos a instrucciones que la máquina puede ejecutar. Un **APK** es el paquete instalable que resulta.

### El mapa: `settings.gradle.kts`

Este es el archivo completo. Es lo primero que Gradle lee.

```kotlin
pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(
        RepositoriesMode.FAIL_ON_PROJECT_REPOS
    )
    repositories {
        google()
        mavenCentral()
        maven { url = uri("https://jitpack.io") }
    }
}

rootProject.name = "HJ8MEC Radio"
include(":app", ":core")
```

Teseo lo leyó de arriba abajo.

—Veo nombres seguidos de llaves. ¿Son órdenes?

—Son llamadas. `repositories { ... }` llama a algo llamado `repositories` y le entrega, entre llaves, un bloque de instrucciones. Kotlin permite escribirlo así cuando el último dato que recibe una función es otro bloque de código. Esa sintaxis volverá a aparecer cientos de veces.

El significado, parte por parte:

- `pluginManagement`: dónde buscar los **plugins**, es decir, las extensiones de Gradle.
- `dependencyResolutionManagement`: dónde buscar las **dependencias**, el código ajeno que usamos.
- `google()`, `mavenCentral()`: dos grandes almacenes públicos de bibliotecas.
- `maven { url = uri(...) }`: un tercer almacén, indicado por su dirección.
- `FAIL_ON_PROJECT_REPOS`: si un módulo intenta declarar sus propios almacenes, la compilación falla. Todos se declaran en un solo lugar.
- `include(":app", ":core")`: la ciudad tiene dos barrios.

### Los dos módulos

Un **módulo** es una parte del proyecto que se compila como unidad.

- `:app` es lo que se ve: pantallas, navegación, colores y permisos.
- `:core` es lo que se piensa: receptor, señales, decodificadores, órbitas y registro de pases.

—La flecha va en un solo sentido —advirtió Valcárcel—. `:app` depende de `:core`. `:core` no sabe cómo son las pantallas.

—¿Por qué es importante?

—Porque lo que no depende de una pantalla se puede probar en un ordenador, sin teléfono. El proyecto tiene ciento siete pruebas automáticas del núcleo. Hay que añadir una advertencia honrada: no toda la lógica llegó al núcleo. Parte de las decisiones del modo Automático sigue dentro de su pantalla, y esa parte no tiene pruebas.

### Paquetes e importaciones

Dentro de cada módulo, los archivos se agrupan en **paquetes**:

```kotlin
package com.hj8mec.radio.sensors.demod
```

La primera línea de código de un archivo Kotlin suele decir a qué paquete pertenece. Para usar algo de otro paquete, se **importa**:

```kotlin
import com.hj8mec.radio.sensors.sstv.SstvMode
```

Piensa en el paquete como la dirección y en la importación como la forma de poder llamar a alguien solo por su nombre.

## Escena 3: Las cajas con nombre

—Ahora, el átomo de todo programa —dijo la doctora—. ¿Cómo recuerda algo una máquina?

—Con variables.

—Defínelas sin repetir un manual.

Teseo reflexionó.

—Una variable es un nombre que se refiere a un valor.

—Bien. Y Kotlin te obliga a decidir una cosa más: si ese nombre podrá referirse a otro valor después.

### `val` y `var`

- `val` declara un nombre que se asigna **una vez**.
- `var` declara un nombre que se puede **reasignar**.

Un ejemplo ilustrativo, que no es de la aplicación:

```kotlin
val muestrasPorSegundo = 960_000
var bloquesLeidos = 0

bloquesLeidos = bloquesLeidos + 1   // permitido
// muestrasPorSegundo = 48_000      // no compila
```

El guion bajo en `960_000` no cambia el número. Solo separa los millares para que un humano no cuente ceros.

—Si `var` permite todo lo que permite `val`, y además más, ¿por qué no usar siempre `var`? —preguntó Teseo.

—Dímelo tú. Encuentras un fallo: una frecuencia tiene un valor absurdo. Si era `val`, ¿cuántos lugares pudieron cambiarla?

—Ninguno después de crearla.

—¿Y si era `var`?

—Cualquiera con acceso a ella.

—Ahí tienes la razón. Una promesa de que algo no cambiará reduce el número de sospechosos.

Una precisión importante: `val` impide reasignar el **nombre**. No congela el objeto. Una lista mutable guardada en un `val` todavía puede recibir elementos.

### Los tipos de datos

Cada valor tiene un **tipo**, que determina qué se puede hacer con él. Estos son los que más usa la aplicación:

- `Int`: entero de 32 bits. Ejemplo: `noradId`, el número de catálogo de un satélite.
- `Long`: entero de 64 bits. Ejemplo: instantes medidos en milisegundos.
- `Double`: decimal de 64 bits. Ejemplo: frecuencias y fases.
- `Float`: decimal de 32 bits, menos preciso. Ejemplo: niveles y ganancias.
- `Boolean`: `true` o `false`.
- `String`: texto.
- `Byte`: entero de 8 bits **con signo**.
- `ByteArray`: una fila de bytes de tamaño fijo.

—¿Por qué dos clases de decimales?

—Haz una cuenta. Una frecuencia de 436 000 000 hercios. Un `Float` conserva unas siete cifras significativas. Cerca de ese número, dos valores `Float` consecutivos están separados por 32 Hz.

—Eso es un error grande para localizar una señal estrecha.

—Para una baliza Morse, enorme. Por eso las frecuencias absolutas se calculan en `Double`, con unas quince o dieciséis cifras.

El compilador suele deducir el tipo. También se puede escribir tras dos puntos:

```kotlin
val frecuencia = 436.0          // Double deducido
val satelite: Int = 25544       // Int declarado
val nivel: Float = 0.5f         // la f indica Float
```

Estas tres líneas son ejemplos ilustrativos.

### Los valores que pueden faltar

—¿Qué número de catálogo pondrías a un satélite que aún no lo tiene? —preguntó Valcárcel.

—Cero.

—¿Y cómo distinguirá el resto del programa entre «cero» y «no lo sé»?

—No podrá, salvo que todos recuerden esa convención.

—Los acuerdos que viven en la memoria de la gente se olvidan. Kotlin permite escribirlo en el tipo.

Un signo de interrogación significa que el valor puede ser `null`, es decir, estar ausente. Este fragmento pertenece a `SpecialSatelliteData.kt`:

```kotlin
data class SpecialSatellite(
    val id: String,
    val name: String,
    /** Null = no orbital elements found in
     *  CelesTrak: tuning works,
     *  tracking/Doppler don't. */
    val noradId: Int?,
```

El fragmento continúa con más campos, que estudiaremos en el capítulo 2.

Un `Int` siempre contiene un entero. Un `Int?` contiene un entero o `null`. El compilador **no permite** usar el segundo como si fuera el primero sin tratar la ausencia.

Las herramientas para tratarla:

- `x?.algo`: si `x` no es nulo, usa `algo`; si lo es, el resultado es `null`.
- `x ?: otro`: si `x` es nulo, usa `otro`. Se llama operador *Elvis*.
- `x!!`: «aseguro que no es nulo». Si me equivoco, el programa lanza una excepción.

En `RadioCatalog.kt` aparece esta línea:

```kotlin
val id = sat.noradId ?: return@forEach
```

Se lee así: «toma el número; si no existe, abandona esta vuelta y sigue con el siguiente satélite». El radar no puede seguir en el cielo algo cuya órbita no conoce.

> **Axioma del arquitecto.** La ausencia de un dato es un dato. Escríbela donde el compilador pueda verla.

## Escena 4: El vocabulario cerrado

Valcárcel pidió a Teseo que nombrara las formas de demodular una señal.

—FM, AM, banda lateral, Morse... Podría guardarlas como texto.

—¿Y si alguien escribe `"fm "` con un espacio al final?

—El programa no la reconocería.

—¿Cuándo lo sabrías?

—Al ejecutarlo. Quizá en mitad de un pase.

—Entonces no uses texto.

### Enumeraciones: `DemodMode.kt`

Una **enumeración** es un tipo cuyos valores posibles se declaran de antemano. Este es el archivo completo:

```kotlin
package com.hj8mec.radio.sensors.demod

enum class DemodMode(val label: String) {
    NFM("NFM"),
    WFM("FM"),
    AM("AM"),
    USB("USB"),
    LSB("LSB"),
    CW("CW")
}
```

Cada línea del interior es un valor:

- `NFM`: FM de banda estrecha, usada en voz y datos.
- `WFM`: FM de banda ancha.
- `AM`: modulación de amplitud.
- `USB` y `LSB`: banda lateral superior e inferior. Aquí `USB` no tiene relación con el cable.
- `CW`: onda continua, la telegrafía Morse.

La expresión `(val label: String)` da a cada valor una propiedad: el texto que verá la persona. El código razona con `DemodMode.NFM`; la pantalla muestra `"NFM"`. Se separa la **identidad** de la **presentación**.

—Observa el tercer beneficio —dijo la doctora—. Cuando una expresión `when` produce un resultado a partir de una enumeración, el compilador exige que cubras todos los casos.

En `RadioCatalog.kt`:

```kotlin
private fun tagOf(
    kind: SignalKind
): RadioTag = when (kind) {
    SignalKind.CW -> RadioTag.CW
    SignalKind.TELEMETRY -> RadioTag.DATA
    SignalKind.MUSIC -> RadioTag.MUSIC
    SignalKind.SSTV -> RadioTag.IMAGE
    SignalKind.SSB -> RadioTag.SSB
    SignalKind.FM -> RadioTag.FM
}
```

—Si mañana añades una clase de señal y olvidas esta función, no compilará —concluyó—. El olvido se descubre en la mesa de trabajo, no bajo el satélite.

### Un objeto único: `CoreIdentity.kt`

—El núcleo escribe informes —continuó—. Quiere poner en ellos el nombre de la aplicación. Pero acordamos que el núcleo no depende de la aplicación. ¿Cómo se entera?

—La aplicación puede decírselo.

—¿Cuántas copias de esa respuesta debe haber?

—Una.

Este es el archivo completo:

```kotlin
package com.hj8mec.radio

/**
 * The only thing the core module needs to know
 * about the app: the name it writes into pass
 * reports and exports. MainActivity sets it
 * once, first thing.
 */
object CoreIdentity {
    /** Full app name, as written in report.txt
     *  and in the shareable summary. */
    @Volatile
    var appName: String = "HJ8MEC"

    /** Short prefix of the decoder names
     *  recorded in pass.json
     *  (`decoders[].decoder_name`). */
    @Volatile
    var decoderPrefix: String = "HJ8MEC"

    fun set(
        appName: String,
        decoderPrefix: String
    ) {
        this.appName = appName
        this.decoderPrefix = decoderPrefix
    }
}
```

### Análisis línea por línea

**`object CoreIdentity`** declara un objeto del que existe una sola instancia. No se construye con paréntesis: se usa por su nombre. Es la forma que tiene Kotlin de expresar el patrón conocido como *Singleton*.

**`var appName: String = "HJ8MEC"`** es una propiedad modificable con un valor inicial. Si nadie llamara a `set`, el núcleo seguiría teniendo un nombre válido.

**`@Volatile`** es una anotación. Pide que una escritura hecha por un hilo sea visible para las lecturas posteriores de otros hilos. Un **hilo** es una secuencia de ejecución; veremos varios en el capítulo 4.

Una advertencia: `@Volatile` da *visibilidad*. No convierte en una sola operación indivisible dos cambios, ni una suma como `x = x + 1`. En este caso, `set` escribe dos propiedades, una tras otra, y el diseño confía en que se llama al arrancar, antes de que otros las lean.

**`fun set(...)`** declara una función. `fun` es la palabra clave. Entre paréntesis van los **parámetros**, cada uno con su nombre y su tipo.

**`this.appName = appName`** parece una redundancia. No lo es. El parámetro y la propiedad se llaman igual. `this.appName` es la propiedad del objeto; `appName`, a secas, es el parámetro que acaba de llegar.

—Un objeto global y modificable —observó Teseo—. Antes me advirtió contra los `var`.

—Y la advertencia sigue en pie. Es una concesión: poca superficie, dos textos, un solo escritor previsto. Si guardara aquí la frecuencia sintonizada, el estado del receptor y la lista de pases, tendrías un cajón donde cualquiera podría tocar cualquier cosa. Un patrón no es bueno por tener nombre. Es bueno cuando el problema es pequeño y la regla está clara.

## Escena 5: La puerta de entrada

—Una ciudad necesita una puerta —dijo Valcárcel—. En Android, una **Activity** es, en términos sencillos, una puerta de entrada con pantalla.

Antes de leerla, cinco conceptos:

- **Clase:** un plano para crear objetos.
- **Herencia:** `class A : B()` significa que `A` parte de lo que ya sabe hacer `B`.
- **`override`:** sustituye o amplía una función heredada.
- **Lambda:** un bloque de código entre llaves que se puede guardar o entregar.
- **Permiso:** autorización que la persona concede para usar algo sensible, como la ubicación o el micrófono.

### `MainActivity.kt`, primera parte

El archivo comienza con su paquete y sus importaciones:

```kotlin
package com.hj8mec.radio

import android.Manifest
import android.content.pm.PackageManager
import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract
    .ActivityResultContracts
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.core.content.ContextCompat
import androidx.lifecycle.viewmodel.compose
    .viewModel
import com.hj8mec.radio.ui.RadioRadarApp
import com.hj8mec.radio.ui.theme.RadioTheme
import com.hj8mec.radio.viewmodel
    .TrackerViewModel
```

Las líneas que continúan con un punto están partidas solo para la pantalla del lector.

### Segunda parte: preguntar antes de tomar

```kotlin
class MainActivity : ComponentActivity() {

    private var locationGranted =
        mutableStateOf(false)
    private var micGranted =
        mutableStateOf(false)

    private val locationPermissionLauncher =
        registerForActivityResult(
            ActivityResultContracts
                .RequestMultiplePermissions()
        ) { results ->
            locationGranted.value =
                results.values.any { it }
        }

    private val micPermissionLauncher =
        registerForActivityResult(
            ActivityResultContracts
                .RequestPermission()
        ) { granted ->
            micGranted.value = granted
        }
```

**`private`** limita el acceso: solo el código de esta clase puede usar ese nombre.

**`mutableStateOf(false)`** crea una caja *observable*. Guarda un valor en `.value`. Cuando Compose ha leído esa caja para dibujar algo y el valor cambia, vuelve a ejecutar las partes de la interfaz que la leyeron. Es el germen de una idea esencial: **la pantalla es un reflejo del estado**.

**`registerForActivityResult`** anota de antemano qué hacer cuando llegue una respuesta. Pedir un permiso no es instantáneo: Android muestra un diálogo y la persona decide cuando quiere.

**`{ results -> ... }`** es la lambda que se ejecutará entonces. Lo que está antes de la flecha es su parámetro.

**`results.values.any { it }`** significa: «¿hay al menos un `true` entre las respuestas?». Cuando una lambda tiene un solo parámetro, Kotlin permite llamarlo `it`.

—Se piden dos ubicaciones, precisa y aproximada —dijo Teseo—, y basta con una.

—Sí. Para saber cuándo pasa un satélite no hace falta saber en qué habitación estás.

### Tercera parte: el arranque

```kotlin
    override fun onCreate(
        savedInstanceState: Bundle?
    ) {
        super.onCreate(savedInstanceState)
        CoreIdentity.set(
            appName = "HJ8MEC Radio",
            decoderPrefix = "HJ8MEC"
        )
        // The screen stays on while the app is
        // in the foreground (aiming, tracking
        // and recording passes).
        window.addFlags(
            WindowManager.LayoutParams
                .FLAG_KEEP_SCREEN_ON
        )

        locationGranted.value =
            hasLocationPermission()
        micGranted.value = hasMicPermission()
        if (!locationGranted.value) {
            locationPermissionLauncher.launch(
                arrayOf(
                    Manifest.permission
                        .ACCESS_FINE_LOCATION,
                    Manifest.permission
                        .ACCESS_COARSE_LOCATION
                )
            )
        }
```

Android llama a **`onCreate`** cuando crea la actividad. El orden de las instrucciones importa:

1. `super.onCreate` deja que la clase heredada haga su preparación.
2. `CoreIdentity.set` informa al núcleo. Usa **argumentos con nombre**: `appName = ...`. Así no se pueden intercambiar por descuido dos textos.
3. `addFlags` pide mantener la pantalla encendida mientras la ventana está visible.
4. Se comprueba qué permisos existen ya.
5. Solo si falta la ubicación, se pide.

El `!` significa **no**. La condición `if` ejecuta su bloque cuando la expresión es verdadera.

—No pide el micrófono al arrancar —notó Teseo.

—No. Se pide cuando se va a usar. La persona entiende mejor para qué lo quieres.

—¿Por qué mantener la pantalla encendida?

—La aplicación no tiene un servicio que garantice la recepción en segundo plano. Durante un pase hay que mantenerla a la vista. Es una limitación declarada, no una virtud.

### Cuarta parte: levantar la interfaz

```kotlin
        setContent {
            RadioTheme {
                val viewModel:
                    TrackerViewModel =
                    viewModel()
                val locGranted by
                    locationGranted
                val micGrantedState by
                    micGranted
                RadioRadarApp(
                    viewModel = viewModel,
                    locationGranted =
                        locGranted,
                    micGranted =
                        micGrantedState,
                    onRequestPermission = {
                        locationPermissionLauncher
                            .launch(
                                arrayOf(
                                    Manifest
                                    .permission
                    .ACCESS_FINE_LOCATION,
                                    Manifest
                                    .permission
                    .ACCESS_COARSE_LOCATION
                                )
                            )
                    },
                    onRequestMicPermission = {
                        micPermissionLauncher
                            .launch(
                                Manifest
                                .permission
                            .RECORD_AUDIO
                            )
                    }
                )
            }
        }
    }
```

- **`setContent { ... }`** declara qué se dibuja, usando Compose.
- **`RadioTheme`** envuelve todo con colores y tipografías.
- **`viewModel()`** obtiene el objeto que conserva el estado de órbitas y sensores. Lo estudiaremos en el capítulo 6.
- **`by`** delega la lectura: `locGranted` se usa como un `Boolean` normal, pero su valor sale de la caja observable.
- **`onRequestPermission = { ... }`** entrega una función como argumento. La pantalla no sabe pedir permisos; solo sabe a quién avisar.

—El dato baja y el aviso sube —dijo Teseo.

—Retén esa frase. La actividad entrega valores a la interfaz y la interfaz devuelve intenciones: «necesito el permiso».

### Quinta parte: las dos preguntas

```kotlin
    private fun hasLocationPermission():
        Boolean {
        val fine = ContextCompat
            .checkSelfPermission(
                this,
                Manifest.permission
                    .ACCESS_FINE_LOCATION
            ) == PackageManager
                .PERMISSION_GRANTED
        val coarse = ContextCompat
            .checkSelfPermission(
                this,
                Manifest.permission
                    .ACCESS_COARSE_LOCATION
            ) == PackageManager
                .PERMISSION_GRANTED
        // Approximate-only ("aproximada")
        // location is enough to get a
        // NETWORK_PROVIDER fix.
        return fine || coarse
    }

    private fun hasMicPermission(): Boolean =
        ContextCompat.checkSelfPermission(
            this,
            Manifest.permission.RECORD_AUDIO
        ) == PackageManager.PERMISSION_GRANTED
}
```

- Tras los paréntesis, `: Boolean` indica el **tipo que devuelve** la función.
- `==` **compara**. Un solo `=` **asigna**.
- `||` significa **o**: basta con que una parte sea verdadera.
- `return` entrega el resultado.
- La segunda función usa la forma corta: cuando el cuerpo es una sola expresión, se escribe `= expresión`.

Con la llave final se cierra la clase. Ya has leído un archivo completo.

## Escena 6: La primera ley física

—Basta de puertas —dijo la doctora—. Un satélite pasa sobre nosotros a más de siete kilómetros por segundo respecto al centro de la Tierra. Emite en una frecuencia fija. ¿La recibes en esa frecuencia?

—No. El movimiento relativo la desplaza. Es el efecto Doppler.

—Si se aleja, ¿sube o baja?

—Baja.

—Entonces ya tienes el signo. Ahora la magnitud.

### La matemática

Lo que cuenta no es toda la velocidad, sino la parte que cambia la **distancia** entre satélite y estación. Se llama velocidad radial. Para velocidades mucho menores que la de la luz:

```text
          v
Δf = − f ───
          c

f   frecuencia emitida (Hz)
v   velocidad radial (m/s),
    positiva si se aleja
c   velocidad de la luz,
    299 792 458 m/s
Δf  desplazamiento (Hz)
```

Calculemos un caso inventado: 436 MHz y un satélite que se aleja a 7 km/s.

```text
v  = 7 km/s = 7 000 m/s

         436 000 000 × 7 000
Δf = − ───────────────────────
             299 792 458

Δf ≈ − 10 180 Hz
```

La señal llega unos 10,2 kHz **por debajo**.

—Una baliza Morse se escucha a través de un filtro de unos cientos de hercios o menos —dijo Teseo—. Sin corregir, estaríamos mirando a otro lugar.

—Y el valor cambia durante el pase: positivo mientras se acerca, cero cerca del punto de máxima aproximación, negativo mientras se aleja.

### El código: `Doppler.kt`

Archivo completo:

```kotlin
package com.hj8mec.radio.sensors.sstv

/** Doppler-shift math for a satellite pass,
 *  from predict4java's range-rate output. */
object Doppler {

    private const val SPEED_OF_LIGHT_M_S =
        299_792_458.0

    /**
     * Frequency shift in Hz for a signal
     * nominally at [freqHz] given a
     * line-of-sight speed of [rangeRateKmSec]
     * (predict4java convention: positive =
     * receding, negative = approaching).
     * A receding satellite's signal arrives
     * *lower* than transmitted, so the shift
     * is negative in that case — add this to
     * the nominal frequency to get where the
     * signal actually is.
     */
    fun shiftHz(
        freqHz: Double,
        rangeRateKmSec: Double
    ): Double =
        -freqHz *
            (rangeRateKmSec * 1000.0) /
            SPEED_OF_LIGHT_M_S
}
```

### Análisis

- **`const val`** declara una constante conocida al compilar. Su nombre en mayúsculas es una convención.
- **`299_792_458.0`**: el `.0` hace que sea un `Double`.
- **`shiftHz`**: el nombre incluye la unidad del resultado.
- **`freqHz`** y **`rangeRateKmSec`** también la incluyen.
- **`* 1000.0`** convierte kilómetros por segundo en metros por segundo.
- El **signo menos** convierte «positivo significa alejarse» en «la frecuencia baja».

—La función no guarda nada ni modifica nada —observó Teseo—. Con las mismas entradas devuelve la misma salida.

—Es una **función pura**. Se puede comprobar con una calculadora. Cuanta más matemática viva en funciones así, menos sitios habrá donde esconder un fallo.

—Hay algo extraño. Está en el paquete `sstv`, pero el Doppler afecta a todas las señales.

—Bien visto. Su ubicación no describe su alcance. Es un detalle de organización que convendría ordenar. No afecta al cálculo, pero sí a quien intente encontrarlo.

> **Axioma del arquitecto.** Escribe la unidad en el nombre cuando el tipo no pueda recordarla. Un `Double` no sabe si son metros o kilómetros.

## Escena 7: El fantasma del centro

La sala quedó en penumbra: la estación entraba en la sombra de la Tierra. En la consola, sin antena conectada a ninguna fuente conocida, aparecía una señal obstinada en el centro exacto del canal.

—Una transmisión —dijo Teseo—. Constante. Muy estable.

—¿La has comprobado?

—La veo.

—He preguntado otra cosa. Enumera quién pudo fabricarla.

—Un transmisor exterior. El propio receptor. O nuestro programa.

—Empieza por el sospechoso que puedes interrogar.

### Cómo llegan las muestras

El receptor entrega **muestras I/Q**. De momento basta saber que cada instante se describe con dos números, llamados I y Q, y que cada uno ocupa un byte. El capítulo 8 explicará por qué son dos.

La velocidad en el modo Automático es de 960 000 parejas por segundo:

```text
960 000 parejas/s × 2 bytes
        = 1 920 000 bytes/s

bloque de 32 768 bytes
        = 16 384 parejas

16 384 / 960 000 ≈ 0,0171 s
```

Cada bloque contiene unos 17 milisegundos de radio.

Cada byte representa un valor de 0 a 255, **sin signo**. Para obtener una señal que oscile alrededor de cero hay que restar el centro de esa escala.

### La trampa del tipo `Byte`

—Cuidado —dijo Valcárcel—. El `Byte` de Kotlin tiene signo. Va de −128 a 127. ¿Qué pasa cuando el receptor envía 200?

Teseo hizo la cuenta.

—Los ocho bits son `1100 1000`. Leídos como `Byte`, valen −56.

—¿Cómo recuperas el 200?

La respuesta está en esta expresión del programa:

```kotlin
iqBytes[2 * idx].toInt() and 0xff
```

Se resuelve en tres pasos:

1. `iqBytes[2 * idx]` toma un byte. Las posiciones pares contienen I; la siguiente, `2 * idx + 1`, contiene Q.
2. `.toInt()` lo amplía a 32 bits conservando el signo.
3. `and 0xff` conserva solo los ocho bits de abajo.

Visto en bits:

```text
−56 como Int
 1111 1111 ... 1111 1111 1100 1000
and 0xff
 0000 0000 ... 0000 0000 1111 1111
resultado
 0000 0000 ... 0000 0000 1100 1000 = 200
```

`0xff` es el número 255 escrito en hexadecimal. `and` es la operación *y* bit a bit: un bit del resultado vale 1 solo si vale 1 en los dos operandos.

### El interrogatorio

—Ya tienes bytes correctos —dijo la doctora—. ¿Dónde está el centro de 0 a 255?

—En 127,5. Pero muchos programas restarían 128.

—El código de esta aplicación usa **127,4** para este receptor. Supón que la señal real está en silencio alrededor de 127,4 y tú restas 128. ¿Qué queda?

```text
127,4 − 128 = − 0,6
```

—Un resto de −0,6 en cada muestra. No oscila. Es siempre el mismo.

—¿Qué es una señal que no cambia?

Teseo permaneció inmóvil.

—Una señal de frecuencia cero. Aparece en el centro. La hemos fabricado nosotros.

—¿De qué tamaño? Dividimos entre 128 para llevar la escala cerca de −1 a 1:

```text
error por canal:
    0,6 / 128 ≈ 0,0047

en I y Q a la vez:
    √2 × 0,0047 ≈ 0,0066
```

Para expresarlo en **dBFS**, decibelios respecto al máximo de la escala:

```text
nivel = 20 × log10(amplitud)

20 × log10(0,0047) ≈ −47 dBFS
20 × log10(0,0066) ≈ −44 dBFS
```

La cifra depende de si se mide un canal o la pareja. El comentario del código da un orden de magnitud de unos −48 dBFS. Ese valor no se ha vuelto a medir para este libro.

—Es un nivel débil —dijo Teseo.

—Débil comparado con el máximo. No necesariamente comparado con un satélite. Un demodulador de FM puede quedarse prendado de esa portadora falsa, y en CW se oye como un tono constante.

### La reparación

La aplicación prepara una tabla. Esta es la línea de `ChannelFilter.kt`, partida en dos:

```kotlin
private val BYTE_TO_FLOAT =
    DoubleArray(256) { (it - 127.4) / 128.0 }
```

Y así la usa:

```kotlin
// RTL-SDR bytes are centred on 127.4, not
// 128: subtracting 128 leaves a fake DC
// carrier (~-48 dBFS) that FM captures and
// CW hears as a constant tone.
val rawI = BYTE_TO_FLOAT[
    iqBytes[2 * idx].toInt() and 0xff
]
val rawQ = BYTE_TO_FLOAT[
    iqBytes[2 * idx + 1].toInt() and 0xff
]
```

### Por qué una tabla

**`DoubleArray(256) { ... }`** crea 256 números decimales. Para cada posición, ejecuta la lambda, y `it` es el índice: 0, 1, 2 y así hasta 255.

Solo existen 256 bytes posibles. En lugar de restar y dividir casi dos millones de veces por segundo, se calculan las 256 respuestas una vez y después se **consultan**.

Se llama **tabla de consulta**. Cambia un poco de memoria, unos dos kilobytes de datos, por menos aritmética repetida. El acceso cuesta un tiempo constante, que se escribe O(1): no crece con el tamaño de la tabla.

No se ha medido aquí cuánto tiempo ahorra en un teléfono concreto. El razonamiento explica el diseño; una medición diría cuánto importa.

—El nombre dice `FLOAT` —observó Teseo—, pero la tabla es de `Double`.

—Correcto. «Float» ahí significa, a lo sumo, «número con decimales». El nombre puede confundir al lector. El tipo es el que manda.

### El otro fantasma

—Entonces, corregido el 127,4, ¿desaparece todo lo que hay en el centro?

—No se puede afirmar.

—¿Por qué?

—Porque había tres sospechosos y solo he absuelto una parte de uno.

—Magnífico. El propio receptor puede producir un pico en el centro, por desajustes de sus circuitos y fugas de su oscilador. Para él la aplicación usa otra estrategia: en el modo Automático sintoniza el receptor **192 kHz por encima** de la frecuencia buscada y luego desplaza el canal por programa.

```text
 frecuencia
 buscada            centro del receptor
    │                        │
    ▼                        ▼
 ───┼────────────────────────┼──────►
    │◄────── 192 kHz ───────►│
  canal                 pico indeseado
```

—No elimina el fantasma —comprendió Teseo—. Se aparta de él.

—Y el filtro de canal, que estudiaremos en el capítulo 8, deja ese lugar fuera.

> **Axioma del arquitecto.** Antes de celebrar una señal, demuestra que no la has fabricado tú.

## Escena 8: El informe del aprendiz

La luz del sol volvió a entrar por la escotilla. Valcárcel apagó la pizarra.

—Resume el caso. Distingue lo que sabes de lo que supones.

Teseo respondió despacio.

—El receptor entrega bytes sin signo. Kotlin los interpreta con signo, y una máscara recupera su valor. Restar el centro equivocado fabrica una componente constante. El programa usa 127,4 mediante una tabla. Esa corrección no elimina el pico propio del aparato; para eso se sintoniza apartado.

—¿Y qué no sabes?

—No sé cuánto mide el pico en un receptor concreto. No sé si 127,4 es el centro exacto de cada unidad. No lo he medido.

La doctora asintió. Era la primera vez que parecía satisfecha.

## Lo aprendido

### Sobre el entorno

- Kotlin es el lenguaje; Gradle construye; Compose dibuja.
- El proyecto tiene dos módulos: `:app` y `:core`.
- La dependencia va de `:app` hacia `:core`.

### Sobre el lenguaje

- `val` no se reasigna; `var`, sí.
- Cada valor tiene un tipo.
- `?` en un tipo permite la ausencia.
- Una enumeración define un vocabulario cerrado.
- `object` declara una instancia única.
- Una función declara parámetros y puede devolver un resultado.
- Una lambda es un bloque de código que se puede entregar.

### Sobre las matemáticas

- Doppler: `Δf = −f · v / c`.
- Amplitud a decibelios: `20 · log10(a)`.
- Un error constante equivale a una señal de frecuencia cero.
- Una máscara de bits permite leer un byte sin signo.

### Sobre el oficio

- Las unidades deben verse.
- La ausencia de un dato debe declararse.
- Una explicación no sustituye a una medición.
- Los defectos conocidos se escriben.

## Ejercicios para la próxima guardia

Intenta resolverlos antes de mirar las respuestas.

1. Un byte recibido se lee en Kotlin como −1. ¿Qué número sin signo representa?
2. ¿Cuál es el desplazamiento Doppler a 145,9 MHz si el satélite **se acerca** a 5 km/s?
3. ¿Cuántos milisegundos contiene un bloque de 32 768 bytes a 1 024 000 parejas por segundo?
4. ¿Por qué `val lista = mutableListOf<Int>()` permite `lista.add(1)`?
5. Añades `PSK` a `SignalKind`. ¿Qué ocurrirá al compilar la función `tagOf` si no la modificas?

## Respuestas

1. 255. La operación `-1 and 0xff` conserva ocho unos.
2. La velocidad radial es −5 000 m/s. El resultado es de unos **+2 433 Hz**: llega por encima.
3. Son 16 384 parejas. Divididas entre 1 024 000 dan **16 ms**.
4. `val` impide que `lista` pase a referirse a otro objeto. No impide que ese objeto cambie.
5. No compilará: el `when` que produce el resultado dejaría un caso sin cubrir.

## En el próximo capítulo

Valcárcel proyectó una lista de nombres: satélites que emiten Morse, otros que envían música, otros que repiten voces. Algunos figuraban en dos catálogos a la vez.

—Si el mismo satélite aparece dos veces, ¿cuántas veces debe mostrarlo el radar?

—Una.

—¿Y si en un catálogo se llama de una forma y en otro, de otra?

Teseo miró la lista durante un segundo entero.

—Entonces no puedo identificarlo por su nombre.

—Nos vemos en el **Capítulo 2: El censo de los cielos**.

---

[← Anterior](00-indice-general.md) · [Índice](README.md) · [Siguiente →](02-el-censo-de-los-cielos.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
