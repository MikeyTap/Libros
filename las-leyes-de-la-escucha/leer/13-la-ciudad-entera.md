[← Anterior](12-la-memoria-honrada.md) · [Índice](README.md) · [Siguiente →](codice/00-presentacion.md)

# Capítulo 13. La ciudad entera

El plano cubría la mesa. Teseo reconoció los nombres de las piezas, escritos en pequeños recuadros, y arriba los dos rectángulos grandes.

—`:app` y `:core` —leyó—. Y una flecha de `:app` hacia `:core`.

—¿Por qué no hay otra en sentido contrario?

—Porque el núcleo no necesita las pantallas.

—Más que eso. No **puede** conocerlas. Hoy estudiarás las reglas que mantienen en pie la ciudad. Son menos vistosas que un Viterbi, y de ellas depende que la ciudad pueda crecer.

## Escena 1: Dos distritos

El proyecto tiene 83 archivos Kotlin de aplicación, unas 17 100 líneas.

- **`:core`**, 61 archivos: receptor, señal, decodificadores, órbitas, catálogos y registro.
- **`:app`**, 22 archivos: pantallas, componentes, tema y el modelo de vista.

### El plano de las calles

```kotlin
// settings.gradle.kts
rootProject.name = "HJ8MEC Radio"
include(":app", ":core")
```

**Gradle** es el programa que construye la aplicación. Sus archivos `.kts` son Kotlin: la configuración es también código.

El archivo de ajustes declara además de dónde se descargan las bibliotecas.

```kotlin
dependencyResolutionManagement {
    repositoriesMode.set(
        RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
        maven {
            url = uri("https://jitpack.io")
        }
    }
}
```

`FAIL_ON_PROJECT_REPOS` impide que un módulo añada por su cuenta otro origen. Hay **un solo lugar** donde mirar de dónde viene el código ajeno.

El archivo raíz fija las versiones de las herramientas.

```kotlin
// build.gradle.kts de la raíz
plugins {
    id("com.android.application")
        version "8.5.2" apply false
    id("org.jetbrains.kotlin.android")
        version "1.9.24" apply false
}
```

`apply false` significa: esta es la versión, pero cada módulo decide si usa la herramienta. (Las líneas están partidas para tu pantalla; el texto exacto está en el Códice.)

### El distrito del motor

```kotlin
// core/build.gradle.kts (extracto)
plugins {
    id("com.android.library")
    id("org.jetbrains.kotlin.android")
}

dependencies {
    api("uk.me.g4dpz:predict4java:1.2.2")
    api("com.squareup.okhttp3:okhttp:4.12.0")
    // ... corrutinas, también con api
    implementation(
        "androidx.security:security-crypto:1.0.0")
    testImplementation("junit:junit:4.13.2")
}
```

- Es una **biblioteca**, no una aplicación.
- Una dependencia `api` también es visible para quien use el módulo.
- Una `implementation` queda **oculta** dentro.
- `testImplementation` solo existe en las pruebas.

El bloque `constraints` fija las versiones de bibliotecas que llegan de rebote, para que los dos módulos resuelvan las mismas.

—Observa que no hay ninguna dependencia de Compose —dijo la doctora.

—Entonces el núcleo no podría dibujar un botón aunque quisiera.

—La regla no está escrita en un documento que alguien deba recordar. La **impone el compilador**.

> **Axioma del arquitecto.** La mejor regla de arquitectura es la que no se puede incumplir sin que falle la construcción.

### El distrito de las pantallas

El módulo `:app` declara:

```kotlin
// app/build.gradle.kts (extracto)
defaultConfig {
    applicationId = "com.hj8mec.radio"
    minSdk = 26
    targetSdk = 34
    versionCode = 2
    versionName = "2.1.0"
}
```

- `minSdk`: la versión más antigua de Android donde se instala, la 8.0.
- `targetSdk`: la versión para cuyo comportamiento está preparada.
- `versionCode`: un número que debe crecer en cada actualización.
- `versionName`: el que leen las personas.

Y una línea que es la flecha del plano:

```kotlin
implementation(project(":core"))
```

Hay un detalle en `release`: `isMinifyEnabled = false`. No se reduce ni se ofusca el código. En un programa libre ofuscar aporta poco; reducir ahorraría tamaño, a cambio de tener que comprobar que no rompe nada. El archivo nombra además un `proguard-rules.pro` que no está en el repositorio; con la reducción apagada no se usa, pero habría que crearlo antes de encenderla.

### La llave que no está

```kotlin
val keystorePropsFile =
    rootProject.file("keystore.properties")
val keystoreProps = Properties().apply {
    if (keystorePropsFile.exists())
        keystorePropsFile.inputStream()
            .use { load(it) }
}
```

Android exige que cada aplicación vaya **firmada**. La firma demuestra que una actualización viene del mismo autor.

El almacén de claves y sus contraseñas **no están en el código**. Se leen de un archivo local excluido por `.gitignore`. Si no existe, la construcción sigue y produce un paquete sin firmar.

—Cualquiera puede compilar el programa —dijo Teseo—, pero nadie puede publicar actualizaciones haciéndose pasar por el autor.

—Siempre que el archivo secreto nunca haya entrado en el historial. Borrar un secreto después de publicarlo no lo borra del pasado.

La lista de exclusiones también deja fuera grabaciones, archivos comprimidos y paquetes instalables. Es la segunda Ley aplicada al repositorio.

## Escena 2: El enigma del nombre

—El núcleo escribe el nombre de la aplicación en los informes. Pero no puede conocer a `:app`. ¿Cómo sabe el nombre?

—Alguien de arriba se lo tiene que decir.

```kotlin
package com.hj8mec.radio

/**
 * The only thing the core module needs to know about
 * the app: the name it writes into pass reports and
 * exports. MainActivity sets it once, first thing.
 */
object CoreIdentity {
  /**
   * Full app name, as written in report.txt and in the
   * shareable summary.
   */
  @Volatile
  var appName: String = "HJ8MEC"

  /**
   * Short prefix of the decoder names recorded in
   * pass.json (`decoders[].decoder_name`).
   */
  @Volatile
  var decoderPrefix: String = "HJ8MEC"

  fun set(appName: String, decoderPrefix: String) {
    this.appName = appName
    this.decoderPrefix = decoderPrefix
  }
}
```

Y la pantalla principal lo dice **antes que nada**:

```kotlin
override fun onCreate(savedInstanceState: Bundle?) {
  super.onCreate(savedInstanceState)
  CoreIdentity.set(
    appName = "HJ8MEC Radio", decoderPrefix = "HJ8MEC"
  )
  // The screen stays on while the app is in the
  // foreground (aiming, tracking and recording passes).
  window.addFlags(
    WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON
  )
```

—La flecha del conocimiento sigue apuntando hacia abajo: `:app` llama a `:core`. El núcleo solo tiene un hueco que otro rellena.

Es una forma sencilla de **inversión de dependencias**: la capa de abajo declara lo que necesita y la de arriba lo suministra.

El valor por defecto es genérico, para que una prueba funcione sin configurar nada. `@Volatile` asegura que otros hilos vean el valor escrito.

## Escena 3: El catálogo de los patrones

—Un **patrón de diseño** es una solución que se repite, con un nombre para poder hablar de ella. Ya los has usado todos sin que te los presentara.

### Tubería

La señal pasa por etapas: receptor, filtro, demodulador, audio, decodificador. Cada una tiene una entrada y una salida claras, y casi todas se prueban sueltas.

### Productor y consumidor

`SdrStreamEngine` separa al que **lee** el USB del que **procesa**, con una cola acotada. Si el consumidor se retrasa, se descarta y se **cuenta**.

### Máquina de estados

El ciclo automático, el buscador VIS, el lector de Huffman de SSDV y el sincronismo de trama. Un conjunto finito de situaciones y reglas para pasar de una a otra.

### Clase sellada

`SstvDecoderState` enumera todos los estados posibles, y cada uno lleva solo sus datos. El compilador avisa si un `when` olvida alguno.

### Objeto único

`PassStore`, `PassAnalyzer`, `Ssdv`, los catálogos. Conviene cuando no hay estado variable, como en las tablas y funciones puras. Cuando lo hay, como en la cola del revisor, su estado es **global** y las pruebas pueden afectarse entre sí.

### Observador

`StateFlow` publica cambios; la interfaz los recoge y se redibuja. Quien publica no sabe quién escucha.

### Interfaz como enchufe

`PacketReview.IqSource` solo exige saber leer un trozo. Puede venir de un WAV o de una señal fabricada en una prueba.

### Devolver la llamada

Los decodificadores reciben una función a la que avisan, como `onText` en la telegrafía. No saben si el texto irá a una pantalla o a un archivo.

### Estimar y corregir

El NCO de Doppler, el rastreador alfa-beta, el lazo de Costas, el reloj de símbolo. Predecir, medir el error y corregir una fracción.

> **Axioma del arquitecto.** Un patrón es un nombre para una decisión. Úsalo para explicar el porqué, no para adornar.

### El patrón que falta

—¿Dónde vive la lógica del ciclo automático?

Teseo buscó en el plano.

—Dentro de `AutoSatScreen`, en el distrito de las pantallas. Más de 1400 líneas. `ListenScreen` pasa de 1300.

—¿Qué consecuencia tiene?

—Esa lógica no tiene pruebas. Probarla exigiría poner en marcha la pantalla.

—Es la deuda principal de la arquitectura. El camino es mover al núcleo un **controlador de pase** que reciba hechos —la hora, la elevación, el espacio libre, un bloque de señal— y devuelva órdenes. La pantalla solo las mostraría. El controlador se probaría con un reloj falso, simulando una pasada entera en un segundo.

## Escena 4: El coste

—Un teléfono es una estación con batería. ¿Cómo sabes qué es caro?

—Contando cómo crece el trabajo cuando crece la entrada.

La **notación O** describe ese crecimiento.

- **Mezclar y demodular:** `O(n)`, un trabajo fijo por muestra.
- **Filtro FIR:** salidas por número de coeficientes. Por eso se **diezma** por etapas: pocos coeficientes a ritmo alto, muchos a ritmo bajo.
- **FFT:** `O(N log N)` en lugar de `O(N²)`.
- **Viterbi:** lineal en los bits, con un factor de 64 estados por 2. Crece **exponencialmente** con la memoria del código.
- **CRC:** lineal en la longitud de la trama.
- **Repaso de paquetes:** lineal en la grabación, multiplicado por frentes, variantes, cortes y desplazamientos. Por eso corre aparte y en varios hilos.
- **Índice de pases:** relee todas las fichas en cada guardado. Crece con el historial.
- **Vista Meteor:** cada redibujo recompone todas las líneas recibidas. Por eso se redibuja cada pocos segundos y no en cada bloque; aun así, el trabajo total crece con el **cuadrado** de la duración.

```text
n = 1024
n²        = 1 048 576
n·log₂ n  =    10 240     unas 100 veces menos
```

### Optimizar con método

1. Primero, que sea **correcto** y esté probado.
2. Después, **medir**.
3. Optimizar donde la medida señale.
4. Volver a pasar las pruebas.

La aplicación ya reutiliza arreglos en los caminos de señal y diseña tablas una sola vez. Quedan lugares que crean mucha memoria nueva, como los arreglos del espectro de Meteor en cada bloque o la imagen completa que se compone para la vista previa. El Viterbi antiguo copiaba dos arreglos por bit; el nuevo usa un búfer circular fijo.

> **Nota del arquitecto.** No se ha medido el consumo de procesador, de memoria ni de batería en un teléfono. Todo lo anterior sobre coste es análisis del código.

## Escena 5: Los errores como parte del diseño

—La ciudad convive con fallos: el cable se suelta, el disco se llena, la red desaparece. Enumera las defensas.

- **`runCatching`** envuelve operaciones que pueden fallar.
- **`Result`** devuelve éxito o fallo como un valor.
- **`require`** rechaza entradas imposibles.
- **`null`** expresa «no hay respuesta», y el tipo obliga a tratarlo.
- **`finally`** limpia pase lo que pase.
- **Valores de respaldo:** elementos orbitales manuales cuando no hay red, última posición conocida cuando no hay satélites de posicionamiento.

—¿Es bueno atrapar todo?

Teseo recordó los casos.

—Depende de lo que se haga después. Si el revisor falla, anota `failed` y conserva la grabación: se sabe lo que pasó. Pero `writeIq` atrapa el error y calla. Si el disco se llenara, el archivo crudo quedaría truncado sin un aviso desde ese punto.

—Un error **tragado** en silencio contradice a la primera Ley si después el programa actúa como si todo hubiera ido bien. Como mínimo hay que contarlo.

> **Axioma del arquitecto.** Captura una excepción solo si sabes qué harás con ella. «Nada» tiene que ser una decisión escrita.

## Escena 6: Lo que certifican los jueces

El núcleo tiene **107 casos de prueba**. Corren en el computador, sin teléfono ni receptor.

- **Catálogos:** identificadores únicos, frecuencias en rango, enlaces que abren algo que existe.
- **Órbitas:** conversión de elementos, ventanas de pase y coherencia del Doppler.
- **Señal:** filtros, planes de ancho de banda, FM y espectro fino.
- **Telegrafía:** enganche, deriva, ruido que no escribe, barrido que no engancha, y el perfil de KOSTKA.
- **Paquetes:** variantes del decodificador, ruido sin tramas y ráfagas descentradas.
- **Imágenes y códigos:** SSDV y Reed-Solomon.
- **Meteor:** valores publicados, cada eslabón por separado y la cadena entera con un transmisor sintético.
- **Registro:** formatos, privacidad y hora de la primera muestra.

El guion `verificar.ps1` ejecuta las pruebas, compila la aplicación y, si se le pide, genera el paquete. `--rerun` obliga a repetirlas aunque Gradle crea que nada cambió.

### Lo que no certifican

- El controlador USB: necesita el aparato.
- Las pantallas: no hay pruebas de interfaz, aunque el módulo declara las bibliotecas para escribirlas.
- El ciclo automático completo en un teléfono.
- SSTV de principio a fin.
- La recepción Meteor con un satélite real.

—Ciento siete casos correctos —dijo la doctora—. ¿Significa que el programa funciona?

—Significa que **esos** comportamientos son los esperados. Conviven con el defecto de SSTV, porque ninguna prueba pasa por ahí. Y la versión anterior pasaba las suyas con una cadena LRPT incapaz de dar imagen.

### Tres niveles de evidencia

1. **Lectura de código.** Alguien razonó sobre él.
2. **Prueba sintética.** Funciona con señales fabricadas.
3. **Prueba de campo.** Funcionó con señales reales, en esas condiciones.

Ningún nivel hereda la certeza del siguiente. Di siempre en cuál estás.

## Escena 7: Hacer crecer la ciudad

—Mañana quieren un satélite nuevo. ¿Qué tocas?

—El catálogo: una entrada con sus señales. Las pruebas de catálogo comprueban que sea coherente.

—¿Y un modo nuevo, como BPSK a 1200?

—Una clase decodificadora en el núcleo, sus pruebas, la forma de reconocer que una señal la necesita, y conectarla en la pantalla.

—¿Cuál de esos pasos es incómodo?

—El último. La conexión está dentro de pantallas enormes. Haría falta una **interfaz común**: «te doy banda base y me devuelves tramas». La pantalla pediría un decodificador sin saber cuál es.

—¿Y otro receptor?

Teseo siguió la flecha del plano.

—El motor de captura trabaja con la clase concreta del receptor actual. Habría que definir una interfaz de **fuente de señal** —abrir, sintonizar, fijar ganancia, leer bloques— e implementarla dos veces. Además, el resto supone muestras de 8 bits y ciertos ritmos.

La aplicación **reconoce** por USB más aparatos de los que sabe manejar. El único admitido es el de chip RTL2832U con sintonizador R828D.

—¿Y si otra aplicación quisiera usar el motor?

—Depende de `:core`, llama a `CoreIdentity.set` y construye su propia interfaz.

> **Axioma del arquitecto.** No construyas la interfaz común el día que imaginas un segundo caso. Constrúyela el día que llega, cuando ya sabes en qué se parecen los dos.

## Escena 8: La muralla

—Seguridad. Empieza por la puerta por la que la ciudad pide cosas a su anfitrión.

### Los permisos

El **manifiesto** declara lo que la aplicación es y lo que pide.

```text
INTERNET               elementos orbitales y el
                       análisis opcional
ACCESS_NETWORK_STATE   estado de la red
ACCESS_FINE_LOCATION   posición precisa
ACCESS_COARSE_LOCATION posición aproximada
RECORD_AUDIO           analizador con micrófono
```

La ubicación y el micrófono se piden además **en marcha**, y la persona puede negarlos. Con ubicación aproximada basta para obtener una posición de red.

Las características de hardware se declaran con `required="false"`: la aplicación se puede instalar aunque falte una brújula.

### La puerta que se decidió no abrir

El manifiesto contiene un comentario que explica una **ausencia**. No se registra el aviso de «aparato USB conectado». Registrarlo haría que el sistema abriera la aplicación y le concediera el receptor en cuanto se enchufara. En su lugar, el permiso se pide cuando la persona pulsa para empezar a recibir.

—Documentar lo que se **decidió no hacer** evita que alguien lo añada mañana creyendo que faltaba.

Existe un recurso, `device_filter.xml`, con la lista de aparatos. El manifiesto actual no lo referencia.

### Compartir archivos

El `FileProvider` entrega a otra aplicación un permiso temporal para **un** archivo concreto.

- `exported="false"`: nadie puede interrogarlo por su cuenta.
- `grantUriPermissions="true"`: se concede el acceso caso por caso.

La ruta `path="."` cubre toda la carpeta externa de la aplicación. Nada se expone solo por eso, pero cualquier error que comparta la ruta equivocada tendría toda la carpeta a su alcance. Una lista más estrecha limitaría el daño.

### La red

Las direcciones del código son de CelesTrak y SatNOGS, para los elementos orbitales, y la del análisis opcional. Las consultas de órbitas llevan números de catálogo o nombres de grupo. En ellas no viaja la posición de la estación: el cálculo se hace **dentro** del teléfono. Como en toda conexión, el servidor ve la dirección de red desde la que llega.

### El enigma de la copia de seguridad

—Ahora un caso para la segunda Ley. La aplicación recuerda la última posición para funcionar sin satélites. Mira dónde.

```kotlin
val prefs = remember {
  context.getSharedPreferences(
    "hj8mec_pass", android.content.Context.MODE_PRIVATE
  )
}
// The last GPS fix is remembered, so radar and tracking
// still work when the phone has no fix right now.
val savedFix = remember {
  runCatching {
    val p = (
      prefs.getString("last_fix", null) ?: ""
    ).split(",")
    GeoFix(
      p[0].toDouble(),
      p[1].toDouble(),
      p[2].toDouble(),
      -1f
    )
  }.getOrNull()
}
val effFix: GeoFix? = uiState.geoFix ?: savedFix
val fixIsSaved =
  uiState.geoFix == null && savedFix != null
```

—En las preferencias de la aplicación, con latitud, longitud y altura **completas**, sin cifrar. Otras aplicaciones no las pueden leer.

—Ahora lee el manifiesto.

```text
android:allowBackup="true"
```

—Permite la copia de seguridad.

Teseo juntó las piezas.

—Según nuestro conocimiento de Android, la copia automática incluye por defecto las preferencias y los archivos de la carpeta externa de la aplicación, con un límite de tamaño y solo si el usuario la tiene activada. No he visto reglas que excluyan nada.

—¿Conclusión?

—La posición precisa, y quizá las fichas de pases, **podrían** salir del teléfono hacia la nube de la cuenta del usuario, aunque la aplicación nunca las envíe.

—El remedio es declarar `allowBackup="false"` o escribir reglas que excluyan las preferencias, los pases y el archivo de la clave. Esto último evita además otro problema conocido: restaurar en otro teléfono unos datos cifrados con una llave que no viajó con ellos.

> **Nota del arquitecto.** Es una deducción a partir del manifiesto y del comportamiento documentado de Android, según lo recordamos. No se ha comprobado qué contiene una copia real.

### El código ajeno

Cada dependencia es código que no escribiste y que corre con tus permisos.

- Fija versiones exactas, como hace el proyecto.
- Añade pocas.
- Declara solo los orígenes necesarios. El orden de la lista importa, porque se buscan de arriba abajo. Conviene comprobar si alguna biblioteca necesita realmente el tercero, JitPack; si ninguna lo usa, quitarlo.
- Revisa de vez en cuando si siguen mantenidas.

### La entrada hostil

—¿Hay datos que vengan de fuera y que el programa interprete?

—Todos los que llegan por radio. Y los de la red, y los archivos guardados.

—Cualquiera puede transmitir. El lector de SSDV comprueba el CRC y que las medidas tengan sentido; los paquetes pasan por CRC y coherencia. Un CRC protege contra el **ruido**, no contra un emisor malintencionado, que puede calcularlo. Por eso los límites sobre tamaños y la prudencia al interpretar siguen siendo necesarios, y nada recibido por radio se ejecuta.

## Escena 9: La carta de la ciudad

—Última pared. ¿Quién puede usar este programa?

Se publica bajo la **GNU GPL, versión 3 o posterior**.

- Puedes usarlo, estudiarlo, modificarlo y compartirlo.
- Si **distribuyes** el programa o una versión derivada, debes ofrecer su código bajo la misma licencia.
- Se entrega **sin garantía**.

Se llama **copyleft**: las libertades acompañan al código en cada copia.

—Cada archivo empieza con una línea `SPDX-License-Identifier`.

—Es un identificador estándar que una máquina puede leer. En el Códice la quitamos de cada archivo para no repetirla; está declarada una vez al comienzo.

### La herencia

El controlador del receptor es un **porte** a Kotlin de `librtlsdr`, publicado bajo GPL 2 o posterior. Traducir a otro lenguaje no borra la autoría: es una obra derivada. Por eso se conservan sus avisos de copyright, y por eso el «o posterior» permite distribuirlo bajo la versión 3.

En otros casos solo se **consultaron** proyectos: un formato publicado, unos parámetros, ideas de diseño. El archivo `NOTICE.md` distingue entre lo derivado, lo usado como biblioteca y lo consultado.

La recepción de Meteor es un caso intermedio y el archivo lo detalla: el diseño del demodulador sigue de cerca el de `meteor_demod`, publicado bajo licencia MIT, y su aviso se reproduce. El formato de tramas e imagen se estableció leyendo `meteor_decode` y SatDump.

> **Axioma del arquitecto.** Dar crédito es parte de la primera Ley: no afirmes haber creado lo que recibiste.

Esto es una explicación para aprender, no un consejo legal.

## Escena 10: El juicio de las tres Leyes

La doctora enrolló el plano.

—Al empezar escribimos tres Leyes. Juzga la ciudad entera con ellas.

### Primera: no afirmar lo no verificado

**A favor.** Los paquetes exigen CRC y coherencia. Los dudosos se guardan marcados y no cuentan. «Cero paquetes» dice lo que no demuestra. El informe separa lo sintonizado de lo detectado. La telemetría de telegrafía va como «sin verificar».

**En contra.** Hay comentarios que ya no describen su código y errores que se tragan en silencio. La pantalla de SSTV invita a esperar una imagen que hoy no puede llegar.

### Segunda: no revelar más de lo necesario

**A favor.** Resumen compartible por lista de permitidos, cuatro caracteres de cuadrícula, ZIP sin horas, indicativo vacío al empezar, claves del usuario cifradas y análisis externo solo a petición.

**En contra.** La posición completa en preferencias con la copia de seguridad permitida.

### Tercera: conservar lo oído

**A favor.** Banda base, ficha completa, huellas, versiones de los decodificadores y repaso posterior.

**En contra.** Un corte a mitad de pasada dejaría los WAV sin cabecera y la pasada sin ficha.

—No es un veredicto de aprobado o suspenso —dijo la doctora—. Es una **lista de trabajo**.

### La lista honrada

Estos son los asuntos abiertos que el libro ha ido encontrando.

**Funciones que no logran su objetivo o no lo han demostrado**

1. SSTV no reconoce una cabecera estándar.
2. La recepción Meteor funciona en simulación. Faltan un pase real, probar la pantalla en un teléfono y medir la carga del procesador.

**Comportamientos que conviene corregir**

3. El signo de la inclinación en la guía de apuntado, según la documentación de Android.
4. La ganancia del filtro grueso de canal, que no es exactamente 1.
5. Tres pantallas de recepción procesan en el hilo de la interfaz.
6. El espacio mínimo para empezar a grabar I/Q crudo es escaso.
7. La inclinación prevista en las imágenes PD120.
8. La posición precisa y la copia de seguridad.

**Robustez y mantenimiento**

9. Cabeceras WAV y ficha solo al final. La grabación de Meteor ya refresca la suya cada pocos segundos.
10. La lógica de operación dentro de las pantallas.
11. Comentarios desactualizados.

Cada uno se explicó en su capítulo, con su grado de certeza: unos están **comprobados** con cálculos o programas aparte; otros están **deducidos** de la lectura y esperan una prueba. Todos siguen abiertos en el código de este libro.

### Cómo cerrar un caso

1. **Reproducir** el fallo con una prueba que falle.
2. **Entender** la causa, no solo el síntoma.
3. **Corregir** lo mínimo.
4. Ver la prueba **pasar**, junto con todas las demás.
5. Comprobar en el **campo**.
6. **Anotar** qué quedó demostrado y qué no.

## Escena 11: La última guardia

Era de noche en Heliópolis. La antena giraba despacio sobre la cúpula.

—Cuando llegaste a la sala de radio —dijo la doctora— la estación estaba sorda. ¿Qué has aprendido?

Teseo tardó en contestar.

—Que una señal es una lista de números. Que con números complejos se puede apartar una voz de las demás. Que el cielo se puede predecir, que el ruido se parece a todo si uno quiere creerlo, y que un bit solo vale cuando puede probar su inocencia.

—¿Y sobre los programas?

—Que se construyen con piezas pequeñas que se puedan juzgar por separado. Y que las piezas sin juez son donde se esconden los fallos.

—¿Y sobre ti?

—Que «no lo sé» es una respuesta. —Se detuvo—. Y que la mayoría de las veces viene seguida de otra frase: «pero sé cómo averiguarlo».

La doctora Valcárcel asintió y le tendió el último volumen, el más grueso.

—Aquí está la ciudad entera, calle por calle, sin resumir. Ya no necesitas que te la expliquen. Necesitas leerla.

En el receptor, una línea tenue empezó a dibujarse en la cascada. Subía despacio, como suben las señales que vienen del cielo.

—¿Es un satélite? —preguntó ella.

Teseo la observó un buen rato.

—Todavía no puedo afirmarlo —dijo, y empezó a grabar.

## Lo aprendido

### Arquitectura

- Los módulos imponen la dirección de las dependencias.
- La inversión de dependencias deja a la capa baja pedir sin conocer a la alta.
- La lógica metida en las pantallas no se prueba.

### Ingeniería

- El coste se estima y después se mide.
- Cada prueba certifica solo el camino que recorre.
- Un error silenciado es información perdida.

### Responsabilidad

- Los secretos no entran en el repositorio.
- El sistema operativo también mueve datos.
- La licencia y el crédito viajan con el código.

## Ejercicios para la próxima guardia

1. ¿Qué fallaría si `:core` intentara usar una pantalla de `:app`?
2. Diseña las entradas y salidas de un controlador de pase que se pueda probar sin teléfono.
3. Escribe el enunciado de una prueba que habría detectado los polinomios invertidos del Viterbi antiguo, y otra para el defecto del alias.
4. ¿Por qué un CRC no protege contra un emisor malintencionado?
5. Elige un asunto de la lista honrada y aplícale los seis pasos para cerrar un caso.

## Respuestas

1. La compilación: `:core` no depende de `:app`, y además `:app` ya depende de `:core`; sería un ciclo.
2. Entradas: hora, elevación, espacio libre, estado del receptor y órdenes del operador. Salidas: sintonizar, empezar o cerrar la grabación, avisar. Sin llamadas directas al reloj ni al disco.
3. «Al codificar la marca `1ACFFC1D` desde cero salen los 64 bits publicados.» «Tras engancharse, al entregar N tramas salen N tramas», con N bastante mayor que 2.
4. Porque el CRC no usa ningún secreto: cualquiera puede calcularlo para el contenido que quiera.
5. No hay una única respuesta. Comprueba que tu primer paso sea una prueba que falle.

## Lo que sigue: el Códice

El **Códice Final** reúne el código completo de la aplicación. Léelo con este libro al lado, o mejor, con un computador delante: cambia algo, ejecuta las pruebas y observa quién protesta.

---

[← Anterior](12-la-memoria-honrada.md) · [Índice](README.md) · [Siguiente →](codice/00-presentacion.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
