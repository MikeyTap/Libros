[← Anterior](03-la-puerta-de-cobre.md) · [Índice](README.md) · [Siguiente →](05-el-reloj-de-los-cielos.md)

# Capítulo 4. Tres mensajeros y dos colas

## Escena 1: Los chasquidos

Por los altavoces de la sala salía una portadora de prueba. Cada pocos segundos se oía un chasquido.

—La señal tiene interferencias —dijo Teseo.

—Observa cuándo suenan.

Teseo miró la pantalla. La cascada de colores se redibujaba. Chasquido. La aplicación escribía en el disco. Chasquido.

—Coinciden con el trabajo del propio programa.

—Una versión anterior de la aplicación hacía todo en el hilo de la interfaz: leer USB, filtrar, grabar, reproducir y dibujar. Cada tarea lenta retrasaba la lectura. El receptor se quedaba sin sitio y las muestras se perdían.

### Qué es un hilo

Un **hilo** es una secuencia de instrucciones que avanza por su cuenta. Un teléfono tiene varios núcleos y puede ejecutar varios hilos a la vez.

Android reserva un **hilo principal** para la interfaz. Si se le encarga un trabajo largo, la pantalla se congela.

—Entonces pongo cada tarea en un hilo.

—¿Y cómo pasa los datos el uno al otro?

—Una variable compartida.

—Mientras uno escribe, el otro lee a medias. O el productor sobrescribe un bloque antes de que se haya usado. Necesitas un objeto diseñado para eso: una **cola**.

## Escena 2: El problema del productor y el consumidor

Valcárcel puso sobre la mesa una bandeja con capacidad para pocas fichas.

—Un trabajador deja fichas. Otro las recoge. ¿Qué pasa si el primero es más rápido?

—La bandeja se llena.

—¿Opciones?

Teseo enumeró:

1. Una bandeja sin límite.
2. Que el productor espere.
3. Que se tire alguna ficha.

—La primera consume memoria sin fin: solo aplaza el fallo. La segunda, en nuestro caso, detiene la lectura del USB. ¿Y la tercera?

—Pierde datos.

—Todas pierden algo cuando el consumidor no da abasto. La pregunta del arquitecto es **qué prefieres perder y si lo sabrás**.

### El motor de recepción

```kotlin
/**
 * Receive pipeline split over three threads so that
 * nothing slow can starve the dongle:
 *
 * 1. USB reader — only moves buffers from the queued
 * bulk transfers into a bounded queue.
 * 2. DSP — channel filter + demodulator + whatever
 * [onBlock] does (recording to disk).
 * 3. Audio — owns the blocking `AudioTrack.write`, fed
 * through its own small queue.
 *
 * Previously all of this ran on the UI thread, so a
 * recomposition or a disk write stalled the USB read
 * and the dongle's FIFO overflowed: lost I/Q, clicks
 * and hiss. When the DSP falls behind, the oldest work
 * is dropped and counted ([droppedBlocks]) instead of
 * blocking.
 */
```

```kotlin
class SdrStreamEngine(
  private val device: RtlSdrDevice,
  private val demod: AnalogDemodulator,
  private val player: LiveAudioPlayer?,
  private val audioEnabled: () -> Boolean,
  /**
   * Called on the DSP thread for every block: raw I/Q
   * bytes, demodulated audio (may be empty) and the
   * monotonic time (System.nanoTime) at which the USB
   * transfer completed.
   */
  private val onBlock: (
    iq: ByteArray,
    pcm: ShortArray,
    demod: AnalogDemodulator,
    arrivalNanos: Long
  ) -> Unit
) {
  private class Arrived(
    val bytes: ByteArray, val nanos: Long
  )
  @Volatile private var running = false
  private val iqQueue = ArrayBlockingQueue<Arrived>(48)
  private val audioQueue =
    ArrayBlockingQueue<ShortArray>(24)
  private val dropped = AtomicLong(0)
  private val received = AtomicLong(0)
  private var usbThread: Thread? = null
  private var dspThread: Thread? = null
  private var audioThread: Thread? = null

  val droppedBlocks: Long get() = dropped.get()
  val receivedBlocks: Long get() = received.get()
```

El diseño tiene tres trabajadores y dos colas:

```text
 receptor
    │
 [hilo sdr-usb]    solo mueve bloques
    │
 cola I/Q: 48 bloques
    │
 [hilo sdr-dsp]    demodula y graba
    │
 cola de audio: 24 bloques
    │
 [hilo sdr-audio]  entrega al altavoz
```

—**DSP** significa procesamiento digital de señales —aclaró la doctora.

El constructor revela un diseño cuidadoso:

- `device`, `demod` y `player` llegan de fuera.
- `player` es opcional: su tipo es `LiveAudioPlayer?`.
- `audioEnabled: () -> Boolean` es **una función**. El motor pregunta cada vez, así que el audio se puede silenciar sin reiniciar.
- `onBlock` es otra función: lo que el dueño del motor quiera hacer con cada bloque.

La notación `(A, B) -> C` es el tipo de una función que recibe `A` y `B` y devuelve `C`. `Unit` significa «no devuelve nada útil».

`Arrived` agrupa un bloque con su **hora de llegada**, medida con `System.nanoTime()`. Es un reloj **monótono**: nunca retrocede, aunque se ajuste la hora del teléfono. Sirve para medir intervalos, no para saber qué hora es.

`ArrayBlockingQueue` es una cola de tamaño fijo, segura entre hilos. `AtomicLong` es un contador que varios hilos pueden usar sin perder incrementos.

### Por qué `x++` no basta

—Dos hilos ejecutan `contador++` sobre el mismo `Long`. ¿Puede perderse una cuenta?

—La suma son tres pasos: leer, sumar y escribir. Si ambos leen 7, ambos escriben 8.

—Eso es una **condición de carrera**. `incrementAndGet` hace los tres pasos como uno indivisible.

### Arrancar

```kotlin
fun start() {
  if (running) return
  running = true

  usbThread = Thread({
    runCatching {
      device.streamBlocks(
        running = { running }
      ) { block ->
        received.incrementAndGet()
        val arrived = Arrived(block, System.nanoTime())
        if (!iqQueue.offer(arrived)) {
          // DSP is behind: discard the oldest, keep the
          // stream current
          iqQueue.poll()
          dropped.incrementAndGet()
          iqQueue.offer(arrived)
        }
      }
    }
    running = false
  }, "sdr-usb").apply {
    priority = Thread.MAX_PRIORITY; start()
  }

  dspThread = Thread({
    while (running || iqQueue.isNotEmpty()) {
      val block = try {
        iqQueue.poll(200, TimeUnit.MILLISECONDS)
      } catch (_: InterruptedException) { null }
      if (block == null) {
        if (!running) break else continue
      }
      runCatching {
        val pcm = demod.process(block.bytes)
        onBlock(block.bytes, pcm, demod, block.nanos)
        if (pcm.isNotEmpty() && audioEnabled()) {
          if (!audioQueue.offer(pcm)) {
            audioQueue.poll(); audioQueue.offer(pcm)
          }
        }
      }
      if (!running) break
    }
  }, "sdr-dsp").apply {
    priority = Thread.NORM_PRIORITY + 1; start()
  }

  audioThread = Thread({
    while (running) {
      val pcm = try {
        audioQueue.poll(200, TimeUnit.MILLISECONDS)
      } catch (_: InterruptedException) { null }
      if (pcm != null) player?.write(pcm)
    }
  }, "sdr-audio").apply {
    priority = Thread.MAX_PRIORITY - 1; start()
  }
}
```

**El lector USB** tiene la prioridad más alta. Su trabajo por bloque es mínimo: anotar la hora y meterlo en la cola.

El fragmento más importante es este:

```kotlin
if (!iqQueue.offer(arrived)) {
```

`offer` intenta insertar y devuelve `false` si no hay sitio. **Nunca espera**. En ese caso:

1. `poll` saca el bloque **más antiguo**.
2. Se incrementa el contador de **descartes**.
3. Se inserta el nuevo.

—Aquí sí se sabe lo que se perdió —notó Teseo.

—Se sabe **cuántos** bloques. Ese número puede ir al informe del pase. Una grabación con descartes se puede usar, pero no se puede presentar como completa.

> **Axioma del arquitecto.** Si no puedes evitar una pérdida, cuéntala.

¿Cuánto tiempo caben 48 bloques? A 960 000 parejas por segundo:

```text
48 × 17,07 ms ≈ 0,82 s
```

El DSP puede detenerse casi un segundo sin perder nada.

**El hilo DSP** usa `poll` con un plazo de 200 milisegundos. Si no llega nada, vuelve a mirar si debe seguir. `runCatching` rodea el procesamiento: una excepción en un bloque no mata el hilo.

—Si `runCatching` captura todo y no hace nada con ello —objetó Teseo—, un error que se repita en cada bloque sería invisible.

—Es un riesgo real de esta decisión. Mantiene viva la recepción a costa de callar el motivo.

**El hilo de audio** existe porque escribir en el altavoz **bloquea**: la llamada no vuelve hasta que hay sitio. Mejor que espere él. Su cola también descarta lo viejo cuando se llena, pero esos descartes **no se cuentan**. Afectan a lo que oyes, no a lo grabado: la grabación ocurre antes, en `onBlock`.

### Detener

```kotlin
/**
 * Stops all threads and waits for them; call before
 * closing the device.
 */
fun stop() {
  running = false
  listOf(usbThread, dspThread, audioThread).forEach {
    it?.interrupt()
  }
  listOf(usbThread, dspThread, audioThread).forEach {
    runCatching { it?.join(1500) }
  }
  usbThread = null; dspThread = null; audioThread = null
  iqQueue.clear(); audioQueue.clear()
}
```

El orden es: bajar la bandera, interrumpir las esperas, aguardar a los hilos y vaciar las colas.

La bandera `running` lleva `@Volatile` para que los otros hilos vean el cambio.

—Mira el bucle del DSP —dijo Valcárcel—. La condición dice `while (running || iqQueue.isNotEmpty())`. ¿Qué intención se adivina?

—Procesar lo que quede en la cola antes de salir.

—Lee la última línea del cuerpo.

—`if (!running) break`. Después de procesar un bloque, si ya no está en marcha, sale.

—¿Entonces?

—Al detener, procesa como mucho un bloque más. Y `stop` vacía la cola. Los bloques pendientes no se graban.

—Eso se deduce leyendo el código. En condiciones normales la cola está casi vacía y no se pierde casi nada. Pero la condición del bucle promete más de lo que el cuerpo cumple. Y esos bloques no entran en el contador de descartes.

## Escena 3: Del número al altavoz

El audio digital que produce el demodulador es **PCM de 16 bits**: una lista de enteros entre −32 768 y 32 767, a intervalos regulares.

### El reproductor

```kotlin
/**
 * Thin streaming PCM16 mono player for demodulated
 * audio (e.g. from [NfmDemodulator]).
 */
class LiveAudioPlayer(sampleRateHz: Int) {

  private val minBuf = AudioTrack.getMinBufferSize(
    sampleRateHz, AudioFormat
      .CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT
  ).coerceAtLeast(4096)

  private val track = AudioTrack.Builder()
    .setAudioAttributes(
      AudioAttributes.Builder()
        .setUsage(AudioAttributes.USAGE_MEDIA)
        .setContentType(
          AudioAttributes.CONTENT_TYPE_SPEECH
        )
        .build()
    )
    .setAudioFormat(
      AudioFormat.Builder()
        .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
        .setSampleRate(sampleRateHz)
        .setChannelMask(AudioFormat.CHANNEL_OUT_MONO)
        .build()
    )
    .setBufferSizeInBytes(minBuf * 4)
    .setTransferMode(AudioTrack.MODE_STREAM)
    .build()

  init {
    runCatching { track.play() }
  }

  fun write(samples: ShortArray) {
    if (samples.isEmpty()) return
    runCatching {
      track.write(samples, 0, samples.size)
    }
  }

  fun release() {
    runCatching { track.stop() }
    runCatching { track.release() }
  }
}
```

`AudioTrack` es el componente de Android que reproduce muestras. Se configura con el patrón **constructor**: una cadena de llamadas `.setAlgo(...)` terminada en `.build()`. Es útil cuando hay muchas opciones.

- Un canal, `MONO`.
- 16 bits por muestra.
- Modo `STREAM`: las muestras se van entregando poco a poco.
- Un búfer cuatro veces el mínimo, para absorber irregularidades.

El bloque **`init`** se ejecuta al crear el objeto. `release` devuelve el recurso al sistema.

El comentario de la clase menciona un `NfmDemodulator` que ya no tiene ese nombre. Un comentario más que quedó atrás.

## Escena 4: El archivo que se escribe de atrás adelante

—Para la Tercera Ley hay que guardar. Un archivo WAV empieza con una cabecera que declara cuántos bytes de audio contiene. ¿Cuál es el problema?

—Al empezar a grabar no lo sé.

—¿Soluciones?

—Guardar todo en memoria y escribir al final. O dejar un hueco y rellenarlo al terminar.

```kotlin
/**
 * Streams mono PCM16 samples straight to a WAV file,
 * patching the header on [close].
 */
class WavRecorder(
  file: File,
  private val sampleRateHz: Int,
  private val channels: Int = 1
) {

  private val raf = RandomAccessFile(file, "rw").apply {
    setLength(0)
    write(ByteArray(44)) // placeholder header
  }
  private var bytesWritten = 0L

  fun write(
    samples: ShortArray, count: Int = samples.size
  ) {
    if (count <= 0) return
    val buf = java.nio.ByteBuffer.allocate(count * 2)
      .order(java.nio.ByteOrder.LITTLE_ENDIAN)
    for (i in 0 until count) buf.putShort(samples[i])
    raf.write(buf.array())
    bytesWritten += count * 2
  }

  fun close() {
    writeHeader()
    runCatching { raf.close() }
  }

  private fun writeHeader() {
    val bitsPerSample = 16
    val byteRate =
      sampleRateHz * channels * bitsPerSample / 8
    val header = ByteArray(44)
    fun putStr(
      offset: Int, s: String
    ) = s.forEachIndexed { i, c ->
      header[offset + i] = c.code.toByte()
    }
    fun putIntLE(offset: Int, v: Int) {
      header[offset] = (v and 0xff).toByte()
      header[offset + 1] = ((v shr 8) and 0xff).toByte()
      header[offset + 2] =
        ((v shr 16) and 0xff).toByte()
      header[offset + 3] =
        ((v shr 24) and 0xff).toByte()
    }
    fun putShortLE(offset: Int, v: Int) {
      header[offset] = (v and 0xff).toByte()
      header[offset + 1] = ((v shr 8) and 0xff).toByte()
    }
    putStr(0, "RIFF")
    putIntLE(4, (36 + bytesWritten).toInt())
    putStr(8, "WAVE")
    putStr(12, "fmt ")
    putIntLE(16, 16)
    putShortLE(20, 1)
    putShortLE(22, channels)
    putIntLE(24, sampleRateHz)
    putIntLE(28, byteRate)
    putShortLE(32, channels * bitsPerSample / 8)
    putShortLE(34, bitsPerSample)
    putStr(36, "data")
    putIntLE(40, bytesWritten.toInt())
    raf.seek(0)
    raf.write(header)
  }
}
```

Es la segunda solución:

1. Al abrir, se escriben 44 bytes vacíos.
2. Cada bloque se añade al final.
3. Al cerrar, se vuelve al principio y se escribe la cabecera con las cifras reales.

`RandomAccessFile` permite **saltar** a cualquier posición con `seek`.

### La cabecera, byte a byte

```text
pos  tam  contenido
  0    4  "RIFF"
  4    4  36 + bytes de audio
  8    4  "WAVE"
 12    4  "fmt "
 16    4  16 (tamaño del formato)
 20    2  1  (PCM sin compresión)
 22    2  canales
 24    4  muestras por segundo
 28    4  bytes por segundo
 32    2  bytes por instante
 34    2  16 (bits por muestra)
 36    4  "data"
 40    4  bytes de audio
```

Los números se guardan en **little-endian**: el byte menos significativo primero. Las funciones `putIntLE` y `putShortLE` lo hacen con desplazamientos.

```text
48000 = 0x0000BB80
en el archivo:  80 BB 00 00
```

—¿Qué pasa si la aplicación muere antes de `close`?

Teseo revisó el código.

—Los datos están, pero la cabecera son ceros. Un reproductor no sabría qué hacer con el archivo.

—Los datos se podrían recuperar a mano conociendo el formato. El código no lo hace por sí solo.

Un detalle de límites: los campos de tamaño tienen 32 bits. Para duraciones de un pase, de minutos, sobra con holgura.

## Escena 5: El prisma

La doctora colocó un prisma junto a la escotilla. La luz se abrió en colores.

—Un prisma separa una luz en sus frecuencias. ¿Puedes hacer lo mismo con un bloque de muestras?

### La transformada discreta de Fourier

La **DFT** responde a esta pregunta: ¿cuánto de cada frecuencia hay en *N* muestras?

```text
          N−1
X[k] =     Σ   x[n] · e^(−2πi·k·n/N)
          n=0

x[n]   muestra número n
X[k]   contenido de la frecuencia k
i      unidad imaginaria
```

La idea es esta: para cada frecuencia, se multiplica la señal por una onda de esa frecuencia que gira en sentido contrario, y se suma. Si la señal contiene esa frecuencia, los productos apuntan en la misma dirección y la suma crece. Si no, se cancelan.

—Calcularla así —dijo Teseo— cuesta N operaciones por cada una de las N frecuencias: O(N²).

—Para 1024 puntos, más de un millón de multiplicaciones complejas.

### La idea de la FFT

La **transformada rápida de Fourier** parte el problema por la mitad: las muestras pares por un lado y las impares por otro.

```text
X[k]       = P[k] + W^k · I[k]
X[k + N/2] = P[k] − W^k · I[k]

P: transformada de las pares
I: transformada de las impares
W = e^(−2πi/N)
```

Un solo producto, `W^k · I[k]`, sirve para **dos** resultados. Esa operación se llama **mariposa**.

Aplicando la idea una y otra vez:

```text
N = 1024  →  10 niveles
512 mariposas por nivel
total: 5120 mariposas
```

El coste baja a O(N log N).

### El código

```kotlin
/**
 * Iterative radix-2 Cooley-Tukey FFT, in place. Size
 * must be a power of two.
 */
object FFT {
  fun transform(real: DoubleArray, imag: DoubleArray) {
    val n = real.size
    require(n and (n - 1) == 0) {
      "FFT size must be a power of two"
    }

    // Bit-reversal permutation.
    var j = 0
    for (i in 1 until n) {
      var bit = n shr 1
      while (j and bit != 0) {
        j = j xor bit
        bit = bit shr 1
      }
      j = j or bit
      if (i < j) {
        val tr = real[i]; real[i] = real[j];
        real[j] = tr
        val ti = imag[i]; imag[i] = imag[j];
        imag[j] = ti
      }
    }

    var len = 2
    while (len <= n) {
      val ang = -2 * PI / len
      val wr = cos(ang)
      val wi = sin(ang)
      var i = 0
      while (i < n) {
        var curWr = 1.0
        var curWi = 0.0
        for (k in 0 until len / 2) {
          val ur = real[i + k]
          val ui = imag[i + k]
          val vr = real[i + k + len / 2] * curWr - imag[
            i + k + len / 2
          ] * curWi
          val vi = real[i + k + len / 2] * curWi + imag[
            i + k + len / 2
          ] * curWr
          real[i + k] = ur + vr
          imag[i + k] = ui + vi
          real[i + k + len / 2] = ur - vr
          imag[i + k + len / 2] = ui - vi
          val nwr = curWr * wr - curWi * wi
          val nwi = curWr * wi + curWi * wr
          curWr = nwr
          curWi = nwi
        }
        i += len
      }
      len = len shl 1
    }
  }
}
```

**La comprobación.** `require` lanza una excepción si la condición es falsa. `n and (n - 1) == 0` es cierto cuando *n* es potencia de dos:

```text
n     = 1000 0000
n − 1 = 0111 1111
and   = 0000 0000
```

**La reordenación por bits invertidos.** Al separar pares e impares repetidamente, las muestras terminan en el orden de sus índices leídos al revés. Para N = 8:

```text
índice  binario  invertido  posición
  0       000       000        0
  1       001       100        4
  2       010       010        2
  3       011       110        6
  4       100       001        1
  5       101       101        5
  6       110       011        3
  7       111       111        7
```

El bucle no invierte cada índice desde cero. Mantiene en `j` el índice invertido y le «suma uno» de izquierda a derecha, propagando el acarreo. La condición `i < j` evita intercambiar dos veces la misma pareja.

**Las mariposas.** El bucle exterior duplica `len`: 2, 4, 8... Para cada tamaño, `curWr` y `curWi` representan el factor de giro, que se actualiza multiplicando números complejos:

```text
(a + bi)(c + di)
      = (ac − bd) + (ad + bc)i
```

Calcular cada factor a partir del anterior ahorra llamadas a `cos` y `sin`. A cambio, acumula pequeños errores de redondeo. Para tamaños como los de esta aplicación son despreciables en una pantalla.

**En el sitio.** La función escribe sobre los mismos vectores de entrada. No pide memoria nueva. Quien necesite conservar los originales debe copiarlos antes.

## Escena 6: Pintar el cielo

### Una escala que no engaña

La cascada es una imagen donde cada fila es un instante, cada columna una frecuencia y el color indica la intensidad.

—Durante mucho tiempo —contó Valcárcel— la pantalla se veía casi toda naranja y roja. No se distinguía una señal del fondo. ¿Qué podía fallar si el cálculo de la FFT era correcto?

—La conversión a color.

—La escala era **absoluta**: tantos decibelios, tal color. Con la ganancia al máximo, el ruido normal del receptor caía cerca del 80 % de la escala.

—Entonces hay que medir respecto al ruido de cada momento.

```kotlin
/**
 * One scale for every RF waterfall: values are 0..1
 * *relative to the noise floor*, so the picture does
 * not depend on the gain, the antenna or the dongle.
 * Noise sits at [FLOOR] (dark), +[SPAN_DB] dB x (1 -
 * FLOOR) saturates.
 */
object WaterfallScale {
  const val FLOOR = 0.10f
  const val SPAN_DB = 32.0

  fun value(dbOverFloor: Double): Float =
    (FLOOR + dbOverFloor / SPAN_DB)
    .toFloat().coerceIn(0f, 1f)

  fun dbOverFloor(value: Float): Double =
    (value - FLOOR) * SPAN_DB
}
```

El ruido queda en el 10 % de la escala, casi oscuro. Por encima, cada decibelio sube un poco.

```text
color = 0,10 + dB sobre el suelo / 32

  0 dB   →  0,10   fondo
 +9 dB   →  0,38
+29 dB   →  1,00   saturado
```

La función `dbOverFloor` hace el camino inverso. Tener ambas juntas evita que otra parte del programa escriba su propia fórmula y se desajuste.

### El suelo de ruido

—¿Cómo estimas el nivel del ruido?

—Con la media de todas las frecuencias.

—Imagina una emisora potentísima en una de ellas.

—La media subiría. Todo lo demás parecería más débil.

—Usa la **mediana**: el valor central de la lista ordenada. Mientras las señales ocupen menos de la mitad del ancho, la mediana seguirá en el ruido. Es una estadística **robusta**.

### De muestras a una fila

```kotlin
/**
 * Turns a chunk of raw interleaved unsigned-8-bit I/Q
 * samples into one waterfall row (see
 * [WaterfallScale]).
 */
object RfScopeEngine {

  const val COLUMNS = 256
  /**
   * The strongest of the 4 bins of a pixel sits about
   * this far above the median bin when there is only
   * noise.
   */
  private const val POOL_BIAS_DB = 1.2

  private fun hann(n: Int) = DoubleArray(n) { i ->
    0.5 - 0.5 * cos(2.0 * PI * i / (n - 1))
  }

  /**
   * Averages the power of every non-overlapping
   * [fftSize] window of [iqBytes] (a 32 KB block holds
   * 16), takes the median bin as the noise floor of
   * this row and returns [COLUMNS] pixels (strongest
   * bin of each) in dB over it.
   *
   * Until 1.18 the row used a fixed dB scale: ordinary
   * receiver noise at full gain landed around 80 % of
   * it, so the whole waterfall was amber and red and a
   * signal could not be told from the background.
   */
  fun spectrum(
    iqBytes: ByteArray,
    fftSize: Int = 1024,
    maxFrames: Int = Int.MAX_VALUE
  ): FloatArray {
    val window = hann(fftSize)
    val totalPairs = iqBytes.size / 2
    val frameCount = (totalPairs / fftSize)
      .coerceAtLeast(1).coerceAtMost(maxFrames)
    val accum = DoubleArray(fftSize)

    for (f in 0 until frameCount) {
      val base = f * fftSize
      val real = DoubleArray(fftSize)
      val imag = DoubleArray(fftSize)
      for (i in 0 until fftSize) {
        val idx = base + i
        if (idx >= totalPairs) break
        val iSample = (
          (iqBytes[2 * idx].toInt() and 0xff) - 127.4
        ) / 128.0
        val qSample = (
          (
            iqBytes[2 * idx + 1].toInt() and 0xff
          ) - 127.4
        ) / 128.0
        real[i] = iSample * window[i]
        imag[i] = qSample * window[i]
      }
      FFT.transform(real, imag)
      for (i in 0 until fftSize) {
        // Complex FFT of I/Q: shift so DC/center
        // frequency sits in the middle of the display.
        val src = (i + fftSize / 2) % fftSize
        accum[i] +=
          real[src] * real[src] + imag[src] * imag[src]
      }
    }

    val sorted = accum.copyOf().also { it.sort() }
    val floor = sorted[fftSize / 2].coerceAtLeast(1e-20)
    val columns = minOf(COLUMNS, fftSize)
    return FloatArray(columns) { c ->
      val from = c * fftSize / columns
      val to = (
        (c + 1) * fftSize / columns
      ).coerceAtLeast(from + 1)
      var max = 0.0
      for (i in from until to) if (accum[i] > max) max =
        accum[i]
      WaterfallScale.value(
        10.0 * log10(max / floor + 1e-12) - POOL_BIAS_DB
      )
    }
  }
}
```

Los pasos de `spectrum`:

1. Partir el bloque en ventanas de 1024 parejas. En 32 768 bytes caben 16.
2. Convertir cada byte con el centro 127,4.
3. Multiplicar por una **ventana de Hann**.
4. Aplicar la FFT.
5. Acumular la **potencia**, I² + Q².
6. Ordenar una copia y tomar la mediana.
7. Reducir 1024 frecuencias a 256 columnas.

### La ventana

La FFT trata cada ventana como si se repitiera sin fin. Si la onda no encaja al unir los extremos, aparece un salto que reparte energía por frecuencias donde no la hay. Es la **fuga espectral**.

La ventana de Hann atenúa suavemente los bordes:

```text
w[i] = 0,5 − 0,5 · cos(2πi / (N − 1))

w[0] = 0,  centro ≈ 1,  w[N−1] = 0
```

A cambio, ensancha un poco cada pico. En procesamiento de señales casi nada es gratis.

### Promediar y reducir

Sumar la potencia de 16 ventanas **suaviza el ruido**: sus altibajos se compensan, mientras una portadora estable permanece.

Cada columna toma el **máximo** de sus 4 frecuencias, para que una señal estrecha no desaparezca al promediarla con tres vecinas. Pero el máximo de cuatro valores de ruido es mayor que un valor típico. La constante `POOL_BIAS_DB` resta 1,2 dB para compensarlo.

`(i + fftSize / 2) % fftSize` rota el resultado para que la frecuencia central quede en medio de la pantalla. El operador `%` da el resto de la división.

### La resolución

```text
ancho de cada frecuencia
  = 960 000 / 1024 ≈ 938 Hz

ancho de cada columna
  = 4 × 938 = 3750 Hz
```

—Una portadora de CW ocupa mucho menos que una columna —dijo Teseo.

—En esta cascada, una señal muy débil y estrecha se diluye entre el ruido de su columna. Por eso el capítulo 9 usa además un **espectro fino** alrededor del canal.

## Escena 7: El otro oído

La aplicación también puede analizar el **micrófono**. Sirve para ver el audio de otra radio que suene cerca del teléfono.

```kotlin
@SuppressLint("MissingPermission")
fun spectra(): Flow<FloatArray> = callbackFlow {
  val minBuf = AudioRecord.getMinBufferSize(
    SAMPLE_RATE, AudioFormat
      .CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT
  )
  val bufSize = max(minBuf, FFT_SIZE * 4)
  val record = AudioRecord(
    MediaRecorder.AudioSource
      .MIC, SAMPLE_RATE, AudioFormat.CHANNEL_IN_MONO,
    AudioFormat.ENCODING_PCM_16BIT, bufSize
  )

  if (record.state != AudioRecord.STATE_INITIALIZED) {
    record.release()
    close(
      IllegalStateException(
        "No se pudo inicializar el micrófono"
      )
    )
    return@callbackFlow
  }

  record.startRecording()

  val job = launch(Dispatchers.Default) {
    val window = DoubleArray(FFT_SIZE) { i ->
      0.5 - 0.5 * cos(2 * Math.PI * i / (FFT_SIZE - 1))
    }
    val pcm = ShortArray(FFT_SIZE)
    val byteBuf = java.nio.ByteBuffer
      .allocate(FFT_SIZE * 2)
      .order(java.nio.ByteOrder.LITTLE_ENDIAN)

    while (isActive) {
      val read = record.read(pcm, 0, FFT_SIZE)
      if (read <= 0) continue

      recordingOut?.let { out ->
        byteBuf.clear()
        for (i in 0 until read) byteBuf.putShort(pcm[i])
        val len = byteBuf.position()
        synchronized(this@AudioScopeEngine) {
          out.write(byteBuf.array(), 0, len)
          recordingBytes += len
        }
      }

      val real = DoubleArray(FFT_SIZE)
      val imag = DoubleArray(FFT_SIZE)
      for (i in 0 until read) real[i] =
        (pcm[i] / 32768.0) * window[i]
      FFT.transform(real, imag)

      val bins = FFT_SIZE / 2
      val mags = FloatArray(bins)
      for (i in 0 until bins) {
        val mag =
          sqrt(real[i] * real[i] + imag[i] * imag[i])
        val db = 20.0 * log10(mag + 1e-6)
        // x0.75: the shared colour ramp turns
        // cold-to-warm; this keeps the quiet microphone
        // background dark.
        mags[i] = (
          ((db + 70.0) / 70.0).coerceIn(0.0, 1.0) * 0.75
        ).toFloat()
      }
      trySend(mags)
    }
  }

  awaitClose {
    job.cancel()
    runCatching { record.stop() }
    record.release()
  }
}
```

El comentario de la clase lo dice sin rodeos: es un analizador de **audio**, no un receptor de radio.

Aquí las muestras son reales, no parejas I/Q. El vector imaginario queda en cero. Para una señal real, la segunda mitad de la FFT es un reflejo de la primera, y por eso solo se usan `FFT_SIZE / 2` valores.

```text
44 100 / 1024 ≈ 43 Hz por columna
```

La escala es distinta de la anterior: va de −70 a 0 dB, sin referencia al suelo de ruido, y se multiplica por 0,75 para que el fondo quede oscuro. Estos decibelios no están normalizados: sirven para comparar a simple vista.

La palabra `launch` inicia una **corrutina** en un grupo de hilos preparado para cálculo. El capítulo 6 las explica. `trySend` entrega cada espectro al flujo.

Observa `if (read <= 0) continue`: si el micrófono devolviera errores de forma continua, el bucle giraría sin pausa. Es una fragilidad visible en el código.

### Grabar y capturar

```kotlin
fun startRecording(): File {
  val dir = File(
    context.getExternalFilesDir(null), "grabaciones"
  ).apply { mkdirs() }
  val name =
    "REC_${
        SimpleDateFormat(
          "yyyyMMdd_HHmmss", Locale.US
        ).format(Date())
      }" +
      ".wav"
  val file = File(dir, name)
  val raf = RandomAccessFile(file, "rw")
  raf.setLength(0)
  // placeholder header, patched on stop
  raf.write(ByteArray(44))
  synchronized(this) {
    recordingFile = file
    recordingBytes = 0L
    recordingOut = raf
  }
  return file
}
```

```kotlin
fun stopRecording() {
  synchronized(this) {
    val out = recordingOut ?: return
    writeWavHeader(out, recordingBytes)
    runCatching { out.close() }
    recordingOut = null
    recordingFile = null
    recordingBytes = 0L
  }
}
```

```kotlin
fun listRecordings(): List<File> {
  val dir = File(
    context.getExternalFilesDir(null), "grabaciones"
  )
  return dir.listFiles { f -> f.extension == "wav" }
    ?.sortedByDescending { it.lastModified() }
    ?: emptyList()
}
```

**`synchronized`** garantiza que solo un hilo a la vez ejecute el bloque protegido por el mismo objeto.

—Compara los dos hilos —pidió la doctora—. El que graba hace `recordingOut?.let` y **dentro** entra en `synchronized` para escribir. El que detiene entra en `synchronized` y cierra el archivo.

Teseo trazó la secuencia:

```text
hilo A: lee recordingOut (no es nulo)
hilo B: entra, cierra, pone null, sale
hilo A: entra y escribe en el archivo
        ya cerrado  →  excepción
```

—La ventana es de instantes, pero existe. La lectura de la variable debería estar dentro de la misma sección protegida que su uso. No se ha observado en un aparato; se deduce del código.

> **Axioma del arquitecto.** Proteger la escritura no basta si la decisión de escribir se tomó fuera de la protección.

```kotlin
/**
 * Saves a snapshot of the waterfall (upscaled for
 * legibility) as a PNG for later analysis.
 */
fun saveWaterfallSnapshot(
  bitmap: android.graphics.Bitmap
): File {
  val dir = File(
    context.getExternalFilesDir(null), "capturas"
  ).apply { mkdirs() }
  val name =
    "CAP_${
        SimpleDateFormat(
          "yyyyMMdd_HHmmss", Locale.US
        ).format(Date())
      }" +
      ".png"
  val file = File(dir, name)
  val scale = 4
  val upscaled =
    android.graphics.Bitmap.createScaledBitmap(
    bitmap, bitmap.width * scale, bitmap
      .height * scale, false
  )
  file.outputStream().use { out ->
    upscaled.compress(
      android.graphics.Bitmap.CompressFormat.PNG,
      100,
      out
    )
  }
  if (upscaled != bitmap) upscaled.recycle()
  return file
}
```

```kotlin
fun listCaptures(): List<File> {
  val dir =
    File(context.getExternalFilesDir(null), "capturas")
  return dir.listFiles { f -> f.extension == "png" }
    ?.sortedByDescending { it.lastModified() }
    ?: emptyList()
}
```

La captura amplía la imagen cuatro veces sin suavizar, para conservar los bloques nítidos. `use` cierra el flujo de salida al terminar, aunque haya una excepción. `recycle` libera la memoria de la imagen temporal.

`listFiles` puede devolver `null`; `?: emptyList()` lo convierte en una lista vacía.

La función `writeWavHeader` de esta clase repite casi línea por línea la de `WavRecorder`. Es **duplicación**: si un día se corrige una, habrá que acordarse de la otra. La mejora natural es que el analizador use `WavRecorder`. Ambas versiones completas están en el Códice.

## Lo aprendido

### Concurrencia

- Un hilo avanza por su cuenta.
- Las colas acotadas conectan productores y consumidores.
- `offer` no espera; `poll` puede esperar con plazo.
- `Atomic*` evita cuentas perdidas.
- `@Volatile` da visibilidad; `synchronized`, exclusión.

### Algoritmos

- DFT: O(N²). FFT: O(N log N).
- Permutación por bits invertidos y mariposas.
- Mediana como estimación robusta.

### Señales

- La ventana de Hann reduce la fuga.
- Promediar potencia suaviza el ruido.
- La resolución es la frecuencia de muestreo entre N.

## Ejercicios para la próxima guardia

1. El DSP se detiene 1,5 s a 960 000 parejas por segundo. ¿Cuántos bloques se descartan, aproximadamente?
2. ¿Cuál es el índice invertido de 3 en una FFT de 16 puntos?
3. ¿Qué color da una señal 16 dB sobre el suelo?
4. Con FFT de 4096 a la misma velocidad, ¿cuál es la resolución? ¿Qué se pierde a cambio?
5. En la lista `2, 3, 3, 4, 90`, compara media y mediana.

## Respuestas

1. En 1,5 s llegan unos 88 bloques. La cola admite 48: se descartan alrededor de 40, algo menos si se cuenta el que está en proceso.
2. 3 es 0011. Invertido, 1100: 12.
3. 0,10 + 16 / 32 = 0,60.
4. Unos 234 Hz. Cada ventana dura cuatro veces más: se pierde detalle en el tiempo, y en un bloque caben menos ventanas para promediar.
5. La media es 20,4. La mediana es 3. El valor extremo arrastra la primera y casi no afecta a la segunda.

## En el próximo capítulo

—Puedes oír y ver —dijo Valcárcel—. Pero ¿hacia dónde miras? ¿Y cuándo? El satélite no avisa.

Abrió una escotilla. Sobre el limbo de la Tierra, un punto de luz cruzaba en silencio.

—Dentro de nueve minutos habrá desaparecido. En el **Capítulo 5: El reloj de los cielos** aprenderemos a saber que venía antes de verlo.

---

[← Anterior](03-la-puerta-de-cobre.md) · [Índice](README.md) · [Siguiente →](05-el-reloj-de-los-cielos.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
