[← Anterior](10-bits-que-prueban-su-inocencia.md) · [Índice](README.md) · [Siguiente →](12-la-memoria-honrada.md)

# Capítulo 11. Las imágenes: dos casos difíciles

La doctora Valcárcel dejó los dos expedientes sin sello sobre la mesa.

—Hasta ahora —dijo— casi siempre has estudiado soluciones. Un caso se abría, se resolvía y quedaba archivado. Hoy no. Vas a leer código que compila, que tiene buen aspecto, que cita sus especificaciones y que, en puntos concretos, **no puede funcionar**. El primer expediente sigue abierto. El segundo se reabrió, y la cadena se construyó de nuevo.

—¿Cómo se sabe que no puede, sin una señal real?

—Con tres herramientas: aritmética, un programa pequeño que reproduzca la lógica y una referencia que no haya escrito el propio autor. Las usarás las tres.

—¿Y los repararemos?

—El primero, no en este libro: aquí lo diagnosticamos, proponemos el remedio y decimos cómo comprobarlo. Del segundo verás la reparación, y también lo que le falta por demostrar. En los dos, el código del Códice es el código tal como está.

> **Axioma del arquitecto.** Que un programa compile y se explique bien no demuestra que haga lo que dice.

## Escena 1: Fotografías que silban

La **televisión de barrido lento**, o **SSTV**, envía una imagen línea a línea por un canal de voz. El brillo de cada punto se convierte en la **altura** de un tono.

```text
1500 Hz  → negro
2300 Hz  → blanco
1200 Hz  → sincronismo, por debajo del negro
```

—Suena como un silbido que gorjea —dijo Teseo—. Para reconstruir la imagen necesito saber, en cada instante, qué frecuencia suena.

—Y saber en qué **modo** viene: cuántos puntos tiene una línea y cuánto dura. Por eso cada transmisión empieza con una cabecera que lo dice.

La cadena tiene cuatro piezas.

```text
audio de FM
   ▼ SstvToneDemodulator
frecuencia instantánea, muestra a muestra
   ▼ SstvVisDecoder
número de modo (cabecera VIS)
   ▼ SstvImageDecoder, según SstvMode
píxeles
        (SstvDecoder coordina las tres)
```

### Los modos

```kotlin
package com.hj8mec.radio.sensors.sstv

/**
 * SSTV transmission modes this decoder understands,
 * with timing straight from the mode specification
 * (Bruchanov OK2MNM, "Image Communication on Short
 * Waves", sstv-handbook.com, tables 4.3 and 4.9) — the
 * two modes ISS actually uses for its SSTV events:
 * Robot 36 on the 70cm/UHF downlink and PD120 on the
 * classic 2m/VHF downlink.
 */
enum class SstvMode(
  val visCode: Int,
  val label: String,
  val widthPx: Int,
  val heightPx: Int
) {
  /**
   * 320x240, YCbCr 4:2:0, ~150ms/line (240 lines), ~36s
   * total. VIS 8.
   */
  ROBOT36(
    visCode = 8,
    label = "Robot 36",
    widthPx = 320,
    heightPx = 240
  ),

  /**
   * 640x480, YCbCr 4:2:0 sent as line-pairs, ~508.48ms
   * per line-pair (240 pairs), ~126s total. VIS 95.
   */
  PD120(
    visCode = 95,
    label = "PD120",
    widthPx = 640,
    heightPx = 480
  );

  companion object {
    fun fromVisCode(code: Int): SstvMode? =
      values().firstOrNull { it.visCode == code }
  }
}
```

Cada valor de la enumeración lleva sus datos: código, nombre y tamaño. `fromVisCode` busca el modo por su código y devuelve `null` si no lo conoce.

El comentario cita la fuente de los tiempos, un manual de OK2MNM. La aplicación entiende dos modos: **Robot 36** y **PD120**.

### El director

```kotlin
package com.hj8mec.radio.sensors.sstv

/**
 * Live decode state, published for the UI to render — a
 * growing preview while a picture is still being
 * received, then the finished image.
 */
sealed class SstvDecoderState {
  object SearchingVis : SstvDecoderState()
  data class Decoding(
    val mode: SstvMode,
    val progress: Float,
    val pixels: IntArray,
    val width: Int,
    val height: Int
  ) : SstvDecoderState()
  data class Complete(
    val mode: SstvMode,
    val pixels: IntArray,
    val width: Int,
    val height: Int
  ) : SstvDecoderState()
}

/**
 * Orchestrates the SSTV receive chain: demodulated
 * audio -> instantaneous tone frequency
 * ([SstvToneDemodulator]) -> VIS header hunt
 * ([SstvVisDecoder]) -> scan-line decode
 * ([SstvImageDecoder]) once a mode is identified.
 */
class SstvDecoder(private val sampleRateHz: Int) {

  private val tone = SstvToneDemodulator(sampleRateHz)
  private val vis = SstvVisDecoder(sampleRateHz)
  private var image: SstvImageDecoder? = null
  private var freqBuf = DoubleArray(4096)

  var state: SstvDecoderState =
    SstvDecoderState.SearchingVis
    private set

  fun process(samples: ShortArray, count: Int) {
    if (freqBuf.size < count) freqBuf =
      DoubleArray(count)
    tone.process(samples, count, freqBuf)

    val img = image
    if (img == null) {
      for (i in 0 until count) {
        val code = vis.process(freqBuf[i]) ?: continue
        // unrecognized code — keep hunting
        val mode =
          SstvMode.fromVisCode(code) ?: continue

        val newImg =
          SstvImageDecoder(mode, sampleRateHz)
        image = newImg
        val remaining = count - i - 1
        if (remaining > 0) {
          val done = newImg.process(
            freqBuf.copyOfRange(i + 1, count), remaining
          )
          state = if (done) {
            SstvDecoderState.Complete(
              mode,
              newImg.pixels,
              newImg.widthPx,
              newImg.heightPx
            )
          } else {
            SstvDecoderState.Decoding(
              mode,
              newImg.progress,
              newImg.pixels,
              newImg.widthPx,
              newImg.heightPx
            )
          }
        } else {
          state = SstvDecoderState.Decoding(
            mode,
            0f,
            newImg.pixels,
            newImg.widthPx,
            newImg.heightPx
          )
        }
        return
      }
    } else {
      val done = img.process(freqBuf, count)
      state = if (done) {
        SstvDecoderState.Complete(
          img.mode,
          img.pixels,
          img.widthPx,
          img.heightPx
        )
      } else {
        SstvDecoderState.Decoding(
          img.mode,
          img.progress,
          img.pixels,
          img.widthPx,
          img.heightPx
        )
      }
    }
  }

  /**
   * Drops the finished/aborted image and goes back to
   * hunting for the next VIS header — call this after
   * saving a completed picture, ISS sends a new one
   * every couple of minutes.
   */
  fun resetForNextImage() {
    image = null
    vis.reset()
    state = SstvDecoderState.SearchingVis
  }
}
```

`SstvDecoderState` es una **clase sellada** con tres estados: buscando cabecera, decodificando y completa. Al ser sellada, el compilador sabe que no existen otros, y un `when` que los cubra todos no necesita `else`. Los estados llevan los datos que tienen sentido en ellos: solo el que decodifica tiene un `progress`.

Mientras no hay imagen, cada frecuencia pasa por el buscador de cabecera. Cuando este devuelve un código conocido, se crea el decodificador de imagen y **el resto del mismo bloque** se le entrega con `copyOfRange`, para no perder muestras.

## Escena 2: De sonido a frecuencia

—Ya sabes medir la frecuencia de una señal compleja: el ángulo entre muestras. Pero aquí el audio es **real**, una sola serie de números.

—Puedo fabricar la parte imaginaria mezclando con dos osciladores desfasados.

—Eso hace. Mezcla con un coseno y un seno a **1700 Hz**, el centro de la banda de la imagen. Así los tonos de 1100 a 2300 Hz quedan alrededor de cero.

```kotlin
package com.hj8mec.radio.sensors.sstv

import com.hj8mec.radio.sensors.demod.Biquad
import kotlin.math.PI
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.sin

/**
 * Converts real SSTV audio (a tone whose instantaneous
 * frequency carries the picture, spanning roughly
 * 1100-2300 Hz) into a stream of
 * instantaneous-frequency estimates in Hz.
 *
 * Uses the same complex-conjugate discriminator trick
 * as [com.hj8mec.radio.sensors.demod.FmDemodulator]:
 * mix the real audio down to baseband around a center
 * frequency with a quadrature local oscillator,
 * low-pass filter both arms, then take the angle
 * between consecutive baseband samples to get the
 * frequency deviation from that center.
 */
class SstvToneDemodulator(
  private val sampleRateHz: Int,
  private val centerHz: Double = 1700.0
) {

  private var phaseAcc = 0.0
  private val omega = 2.0 * PI * centerHz / sampleRateHz

  private val lpI =
    Biquad.lowPass(900.0, sampleRateHz.toDouble())
  private val lpI2 =
    Biquad.lowPass(900.0, sampleRateHz.toDouble())
  private val lpQ =
    Biquad.lowPass(900.0, sampleRateHz.toDouble())
  private val lpQ2 =
    Biquad.lowPass(900.0, sampleRateHz.toDouble())

  private var lastI = 1.0
  private var lastQ = 0.0

  /**
   * Writes the instantaneous frequency (Hz) of each of
   * the first [count] entries of [samples] into
   * [freqOut] (must be at least [count] long).
   */
  fun process(
    samples: ShortArray,
    count: Int,
    freqOut: DoubleArray
  ) {
    for (n in 0 until count) {
      val x = samples[n] / 32768.0

      phaseAcc += omega
      if (phaseAcc > PI) phaseAcc -= 2.0 * PI

      val i =
        lpI2.process(lpI.process(x * cos(phaseAcc)))
      val q =
        lpQ2.process(lpQ.process(-x * sin(phaseAcc)))

      val re = i * lastI + q * lastQ
      val im = q * lastI - i * lastQ
      lastI = i
      lastQ = q

      val dPhase = if (
        re == 0.0 && im == 0.0
      ) 0.0 else atan2(im, re)
      freqOut[n] =
        centerHz + dPhase * sampleRateHz / (2.0 * PI)
    }
  }
}
```

Los pasos:

1. Multiplicar por `cos` y por `−sen`.
2. Filtrar cada brazo con dos pasa bajos de 900 Hz. Eliminan la **imagen** que la mezcla crea en torno a −3400 Hz.
3. Aplicar el discriminador del conjugado.
4. Sumar de nuevo los 1700 Hz.

```text
frecuencia = 1700 + Δfase × fs / (2π)
```

—El capítulo 7 explicaba por qué aquí se apagan los filtros de voz —recordó Teseo.

—Exacto. Un pasa banda de 300 a 3000 Hz y un control de ganancia no ayudan a medir la altura de un tono.

## Escena 3: Primer caso sin cerrar, la cabecera

Antes de cada imagen se envía el **VIS**. El formato habitual es este.

```text
1900 Hz   ~300 ms   guía
1200 Hz    ~10 ms   corte
1900 Hz   ~300 ms   guía
1200 Hz     30 ms   bit de arranque
datos       30 ms   7 bits, el menos
                    significativo primero
paridad     30 ms   1 bit, par
1200 Hz     30 ms   bit de parada

en datos y paridad: 1100 Hz = 1, 1300 Hz = 0
```

Siete bits de datos y uno de paridad: **ocho tonos**.

```kotlin
package com.hj8mec.radio.sensors.sstv

/**
 * Detects the standard SSTV VIS (Vertical Interval
 * Signaling) header — the tone sequence every mode
 * starts a transmission with, identifying which mode
 * follows — from a stream of instantaneous-frequency
 * estimates (see [SstvToneDemodulator]).
 *
 * The header is: 1900 Hz leader (~300ms) — 1200 Hz
 * break (~10ms) — 1900 Hz leader (~300ms) — 1200 Hz
 * start bit (~30ms) — 8 data bits (30ms each, LSB
 * first: 1100 Hz = 1, 1300 Hz = 0) — even parity bit
 * (30ms) — 1200 Hz stop bit. This is
 * timing/threshold-based (classifying each tone plateau
 * by how long it runs), the same approach real SSTV
 * hardware decoders use — it needs decent SNR to read
 * the 100 Hz-spaced VIS tones cleanly, same as any
 * other VIS decoder.
 */
class SstvVisDecoder(private val sampleRateHz: Int) {

  private enum class Bucket {
    F1100, F1200, F1300, OTHER
  }

  private enum class State {
    IDLE, EXPECT_BREAK, EXPECT_LEAD2, EXPECT_START,
      READING_BITS, EXPECT_STOP
  }

  private var state = State.IDLE
  private var currentBucket = Bucket.OTHER
  private var runSamples = 0L
  private var bits = IntArray(9)
  private var bitIndex = 0

  private fun classify(freqHz: Double): Bucket = when {
    freqHz in 1050.0..1150.0 -> Bucket.F1100
    freqHz in 1150.0..1250.0 -> Bucket.F1200
    freqHz in 1250.0..1350.0 -> Bucket.F1300
    else -> Bucket.OTHER
  }

  /**
   * Feeds one frequency sample; returns a decoded VIS
   * code (0-127) once a full header is read, or null
   * otherwise. Keep calling per-sample while searching
   * for a header.
   */
  fun process(freqHz: Double): Int? {
    val bucket = classify(freqHz)
    // 1900 Hz leaders and the "OTHER" bucket both fall
    // outside F1100/1200/1300; the state machine below
    // only cares about run *duration* while in
    // F1200/F1100/F1300, so lump everything else
    // together and just track how long we've sat there.
    if (bucket == currentBucket) {
      runSamples++
      return null
    }

    val durationMs = runSamples * 1000.0 / sampleRateHz
    val ended = currentBucket
    currentBucket = bucket
    runSamples = 1

    return onRunEnd(ended, durationMs)
  }

  private fun onRunEnd(
    bucket: Bucket, durationMs: Double
  ): Int? {
    when (state) {
      State.IDLE -> {
        // Looking for the ~300ms 1900Hz leader —
        // approximated here as any sufficiently long
        // run that is NOT one of the narrow VIS
        // data/sync tones.
        state = if (
          bucket == Bucket.OTHER &&
            durationMs in 150.0..500.0
        ) State.EXPECT_BREAK else State.IDLE
      }
      State.EXPECT_BREAK -> {
        state = if (
          bucket == Bucket.F1200 &&
            durationMs in 4.0..25.0
        ) State.EXPECT_LEAD2 else State.IDLE
      }
      State.EXPECT_LEAD2 -> {
        state = if (
          bucket == Bucket.OTHER &&
            durationMs in 150.0..500.0
        ) State.EXPECT_START else State.IDLE
      }
      State.EXPECT_START -> {
        if (
          bucket == Bucket.F1200 &&
            durationMs in 15.0..50.0
        ) {
          state = State.READING_BITS
          bitIndex = 0
        } else {
          state = State.IDLE
        }
      }
      State.READING_BITS -> {
        if (
          (
            bucket == Bucket.F1100 ||
              bucket == Bucket.F1300
          ) &&
            durationMs in 15.0..50.0
        ) {
          bits[bitIndex] =
            if (bucket == Bucket.F1100) 1 else 0
          bitIndex++
          state = if (
            bitIndex >= 9
          ) State.EXPECT_STOP else State.READING_BITS
        } else {
          state = State.IDLE
        }
      }
      State.EXPECT_STOP -> {
        state = State.IDLE
        if (
          bucket == Bucket.F1200 && durationMs >= 10.0
        ) {
          var code = 0
          for (b in 0 until 8) code =
            code or (bits[b] shl b)
          return code
        }
      }
    }
    return null
  }

  fun reset() {
    state = State.IDLE
    currentBucket = Bucket.OTHER
    runSamples = 0
    bitIndex = 0
  }
}
```

—La clasificación es clara —dijo la doctora—. `classify` reparte cada frecuencia en un **cubo**. Y el programa no mira el reloj: espera a que el cubo **cambie**, y entonces juzga cuánto duró el tramo que acaba de terminar.

A esa técnica se la llama codificación por longitud de tramos, o *run length*.

### Recorre la máquina

Teseo siguió los estados: guía, corte, guía, arranque, bits y parada. Después tomó el código de Robot 36, que es 8.

```text
8 en 7 bits, primero el menos significativo:
0 0 0 1 0 0 0     y paridad 1

tonos:
1300 1300 1300 1100 1300 1300 1300 1100
```

Empezó a recorrerlos y se detuvo en el segundo.

—Los tres primeros tonos son iguales. No hay ningún cambio de cubo entre ellos.

—¿Entonces?

—El programa no ve tres tramos de 30 ms. Ve **uno de 90**. Y el estado de lectura exige entre 15 y 50. Vuelve al reposo.

—Ese es el primer defecto: **dos bits iguales seguidos se funden**.

### El segundo defecto

—Busca ahora cuántos tonos de bit espera.

Teseo leyó `bits = IntArray(9)` y `if (bitIndex >= 9)`.

—Nueve. El comentario de la clase dice «8 bits de datos y paridad». Pero el código VIS tiene **7** bits de datos. Son ocho tonos.

—Luego, incluso con una cabecera en la que ningún bit se repitiera, tras el octavo tono llega el bit de parada, de 1200 Hz, cuando el programa aún espera un bit de 1100 o 1300.

### La prueba

Un programa de comprobación reprodujo `classify` y la máquina de estados, y le entregó cabeceras ideales, sin ruido, de **los 128 códigos posibles**.

```text
códigos decodificados con cabecera estándar:
0 de 128

si solo se corrige el número de tonos a 8:
2 de 128
```

—Los dos que se salvan son aquellos cuyos ocho bits se alternan sin una sola repetición.

—Es decir —concluyó Teseo—, con una cabecera estándar **la decodificación automática de imágenes no empieza nunca**.

La pantalla muestra «Buscando encabezado VIS…» y seguirá mostrándolo con la mejor señal del mundo. Y no hay ninguna prueba automática de las clases de SSTV, que es la razón de que haya pasado inadvertido.

### El tercer defecto, escondido detrás

—Imagina que arreglas los dos primeros —continuó la doctora—. Mira el final de la cabecera y el principio de la imagen.

—El bit de parada es de 1200 Hz. La primera línea empieza con su sincronismo...

—¿De qué frecuencia?

—También de 1200.

—¿Cuándo devuelve el código la máquina?

—Cuando **termina** el tramo de 1200. La parada y el primer sincronismo forman un solo tramo. El estado de parada solo exige 10 ms o más, así que lo acepta. Pero devuelve el código cuando el sincronismo ya **ha pasado**.

El decodificador de imagen supone que la primera muestra que recibe es el comienzo de ese sincronismo. Empezaría tarde: 20 ms en PD120.

```text
un punto de PD120: 121,6 ms / 640 = 0,19 ms
retraso 20 ms / 0,19 ms ≈ 105 puntos
```

—La imagen saldría corrida un sexto de su ancho. Ese defecto hoy no se ve porque los otros dos lo tapan.

> **Axioma del arquitecto.** Detrás de un fallo total pueden esperar otros. Tras cada reparación, vuelve a medir.

### El remedio

No hay que medir tramos y confiar en los cambios. Hay que **muestrear por tiempo**:

1. Detectar el flanco que abre el bit de arranque.
2. Desde ese instante, leer la frecuencia media en el **centro** de cada intervalo de 30 ms.
3. Leer exactamente ocho bits y comprobar la paridad.
4. Fijar el comienzo de la imagen **30 ms después** del comienzo del bit de parada, contando muestras, sin esperar un cambio de tono.

Y escribir primero la prueba: generar la cabecera de los dos códigos admitidos, con ruido, y exigir el código y el **instante** exacto.

## Escena 4: Pintar la imagen

Aunque hoy no llegue a arrancar sola, la segunda mitad de la cadena merece estudio.

```kotlin
class SstvImageDecoder(
  val mode: SstvMode, private val sampleRateHz: Int
) {

  val widthPx = mode.widthPx
  val heightPx = mode.heightPx
  val pixels = IntArray(widthPx * heightPx)

  var currentRow = 0
    private set
  var isComplete = false
    private set

  private enum class Kind { SYNC, Y, Y1, Y2, CR, CB }
  private data class Seg(
    val pixels: Int, val durationMs: Double
  )

  private val msPerSample = 1000.0 / sampleRateHz
  private val lineSegs: List<Seg> = when (mode) {
    SstvMode.ROBOT36 -> listOf(
      // sync + color-channel marker
      Seg(0, 10.5 + 4.5),
      Seg(widthPx, 90.0),   // Y
      // Cr or Cb, alternating by line
      Seg(widthPx / 2, 45.0)
    )
    SstvMode.PD120 -> listOf(
      Seg(0, 20.0 + 2.08), // sync + porch
      Seg(widthPx, 121.6), // Y1 (odd row of the pair)
      Seg(widthPx, 121.6), // R-Y
      Seg(widthPx, 121.6), // B-Y
      Seg(widthPx, 121.6)  // Y2 (even row of the pair)
    )
  }

  private var segIndex = 0
  private var sampleInSeg = 0
  private var pixCursor = 0
  private var pixAccum = 0.0
  private var pixAccumCount = 0

  private var robotUseCr = true
  private var linePairIndex = 0

  private val yRow = IntArray(widthPx)
  private val y1Row = IntArray(widthPx)
  private val y2Row = IntArray(widthPx)
  private val crRow = IntArray(widthPx)
  private val cbRow = IntArray(widthPx)
  private val lastCr = IntArray(widthPx / 2)
  private val lastCb = IntArray(widthPx / 2)
```

Cada línea se describe como una lista de **segmentos**, cada uno con sus puntos y su duración. Un segmento de cero puntos es sincronismo: se deja pasar.

### Color en dos planos

La imagen no viaja en rojo, verde y azul, sino como **luminancia** `Y` y dos **diferencias de color**. El ojo distingue mucho mejor el brillo que el color, así que dos líneas comparten la información de color. Es el esquema **4:2:0**.

- **PD120** envía de una vez dos líneas: `Y1`, diferencia roja, diferencia azul, `Y2`.
- **Robot 36** envía en cada línea su `Y` y **una** de las dos diferencias, alternando.

```kotlin
/**
 * Feeds [count] frequency samples from [freqHz];
 * returns true once the image is complete.
 */
fun process(freqHz: DoubleArray, count: Int): Boolean {
  var i = 0
  while (i < count && !isComplete) {
    val freq = freqHz[i]
    i++

    val seg = lineSegs[segIndex]
    if (seg.pixels > 0) {
      val samplesPerPixel =
        (seg.durationMs / msPerSample) / seg.pixels
      val pixelIdx = (sampleInSeg / samplesPerPixel)
        .toInt().coerceIn(0, seg.pixels - 1)
      if (pixelIdx != pixCursor) {
        flushPixel(seg.pixels)
        pixCursor = pixelIdx
      }
      pixAccum += freq
      pixAccumCount++
    }

    sampleInSeg++
    val segTotalSamples =
      (seg.durationMs / msPerSample).toInt()
    if (sampleInSeg >= segTotalSamples) {
      if (seg.pixels > 0) flushPixel(seg.pixels)
      sampleInSeg = 0
      pixCursor = 0
      segIndex++
      if (segIndex >= lineSegs.size) {
        segIndex = 0
        when (mode) {
          SstvMode.ROBOT36 -> composeRobotRow()
          SstvMode.PD120 -> composePdRows()
        }
      }
    }
  }
  return isComplete
}
```
```kotlin
private fun flushPixel(segPixelCount: Int) {
  if (pixAccumCount == 0) return
  val value = valueFromFreq(pixAccum / pixAccumCount)
  pixAccum = 0.0
  pixAccumCount = 0
  when (kindFor(segIndex)) {
    Kind.Y -> yRow[
      pixCursor.coerceIn(0, segPixelCount - 1)
    ] = value
    Kind.Y1 -> y1Row[
      pixCursor.coerceIn(0, segPixelCount - 1)
    ] = value
    Kind.Y2 -> y2Row[
      pixCursor.coerceIn(0, segPixelCount - 1)
    ] = value
    Kind.CR -> if (mode == SstvMode.ROBOT36) lastCr[
      pixCursor.coerceIn(0, segPixelCount - 1)
    ] = value
         else crRow[
           pixCursor.coerceIn(0, segPixelCount - 1)
         ] = value
    Kind.CB -> if (mode == SstvMode.ROBOT36) lastCb[
      pixCursor.coerceIn(0, segPixelCount - 1)
    ] = value
         else cbRow[
           pixCursor.coerceIn(0, segPixelCount - 1)
         ] = value
    Kind.SYNC -> {}
  }
}
```

```kotlin
private fun kindFor(segIndex: Int): Kind = when (mode) {
  SstvMode.ROBOT36 -> when (segIndex) {
    0 -> Kind.SYNC
    1 -> Kind.Y
    else -> if (robotUseCr) Kind.CR else Kind.CB
  }
  SstvMode.PD120 -> when (segIndex) {
    0 -> Kind.SYNC
    1 -> Kind.Y1
    2 -> Kind.CR
    3 -> Kind.CB
    else -> Kind.Y2
  }
}
```
```kotlin
private fun composeRobotRow() {
  for (x in 0 until widthPx) {
    pixels[currentRow * widthPx + x] =
      yuvToRgb(yRow[x], lastCb[x / 2], lastCr[x / 2])
  }
  currentRow++
  robotUseCr = !robotUseCr
  if (currentRow >= heightPx) isComplete = true
}
```

```kotlin
private fun composePdRows() {
  val row0 = linePairIndex * 2
  val row1 = row0 + 1
  for (x in 0 until widthPx) {
    val rgb0 = yuvToRgb(y1Row[x], cbRow[x], crRow[x])
    pixels[row0 * widthPx + x] = rgb0
    if (row1 < heightPx) pixels[row1 * widthPx + x] =
      yuvToRgb(y2Row[x], cbRow[x], crRow[x])
  }
  linePairIndex++
  currentRow =
    (linePairIndex * 2).coerceAtMost(heightPx)
  if (currentRow >= heightPx) isComplete = true
}
```
```kotlin
private fun valueFromFreq(freqHz: Double): Int =
  (((freqHz - 1500.0) / 800.0) * 255.0).roundToInt()
    .coerceIn(0, 255)
```

```kotlin
/**
 * [u] = B-Y (Cb-like), [v] = R-Y (Cr-like), both 0..255
 * with 128 = zero difference.
 */
private fun yuvToRgb(y: Int, u: Int, v: Int): Int {
  val yF = y.toDouble()
  val uF = (u - 128).toDouble()
  val vF = (v - 128).toDouble()
  val r =
    (yF + 1.402 * vF).roundToInt().coerceIn(0, 255)
  val g = (yF - 0.344136 * uF - 0.714136 * vF)
    .roundToInt().coerceIn(0, 255)
  val b =
    (yF + 1.772 * uF).roundToInt().coerceIn(0, 255)
  return (0xFF shl 24) or (r shl 16) or (g shl 8) or b
}
```

Cada punto es el **promedio** de las frecuencias que caen en su intervalo. La conversión a color usa los coeficientes habituales de YCbCr, y `shl` junta los cuatro bytes, transparencia, rojo, verde y azul, en un entero.

### Contar muestras sin redondear

—Mira `segTotalSamples` —dijo la doctora—. Convierte una duración en muestras con `toInt()`, que **corta** los decimales. Calcula para PD120 a 32 000.

```text
sincronismo: 22,08 ms × 32 = 706,56 → 706
cada barrido: 121,6 ms × 32 = 3891,2 → 3891

por pareja de líneas, usado:
706 + 4 × 3891 = 16 270 muestras
exacto: 508,48 × 32 = 16 271,36
se pierden 1,36 muestras por pareja
```

—Poca cosa.

—¿Cuántas parejas tiene la imagen?

```text
1,36 × 240 = 326 muestras ≈ 10,2 ms
10,2 ms / 0,19 ms por punto ≈ 54 puntos
```

Teseo levantó las cejas.

—Al final de la imagen, cada línea estaría corrida unos 54 puntos. Se vería **inclinada**.

—El comentario de la clase atribuye la posible inclinación a la diferencia entre los relojes del emisor y del receptor. Esta parte, en cambio, la pone el propio programa.

—¿Y en Robot 36?

—Allí 15, 90 y 45 ms dan 480, 2880 y 1440 muestras exactas. No hay pérdida.

El remedio es llevar el tiempo **acumulado** como número decimal y calcular los límites de cada segmento a partir del comienzo de la imagen, de modo que los restos no se sumen. Es la misma precaución del acumulador de fase de un oscilador.

> **Nota del arquitecto.** La cuenta es exacta sobre el código. Su efecto visible no se ha observado, porque hoy no se llega a decodificar una imagen desde el aire.

Un detalle menor: en Robot 36, la primera línea se compone antes de haber recibido la segunda diferencia de color. Su arreglo todavía contiene ceros, que no son «sin color» (el neutro es 128). La primera línea saldría teñida.

## Escena 5: Imágenes por paquetes

—Hay otra manera de enviar fotografías —dijo la doctora—, y esta sí tiene pruebas.

**SSDV** parte una imagen JPEG en paquetes independientes de 256 bytes. Cada uno lleva su cabecera, un trozo de la imagen comprimida y un CRC de 32 bits. Algunos satélites los envían dentro de tramas de telemetría, las que aprendiste a recuperar en el capítulo 10.

—¿Qué ventaja tiene sobre enviar el JPEG entero?

Teseo pensó en una pasada con huecos.

—Un JPEG corriente es una sola cadena comprimida. Si pierdo un trozo del medio, lo que sigue no se puede leer. Con paquetes independientes, pierdo solo la zona afectada.

### El problema de la cadena

En JPEG la imagen se divide en bloques llamados **MCU**. Hay dos razones por las que dependen unos de otros:

- los datos van en **códigos de Huffman** de longitud variable, uno detrás de otro, sin separadores;
- de cada bloque no se guarda el brillo medio, el coeficiente **DC**, sino su **diferencia** con el bloque anterior.

SSDV corta ambas dependencias en cada paquete: dice en qué byte empieza el primer MCU completo y cuál es su número, y envía ese primer DC como **valor absoluto**.

### La cabecera

```kotlin
/**
 * SSDV (Slow Scan Digital Video) packet reader and JPEG
 * rebuilder.
 *
 * SSDV is the amateur-radio way of sending a JPEG
 * picture as independent 256-byte packets. Each packet
 * carries a header, a slice of the baseline-JPEG
 * entropy stream (standard Huffman tables, quantisation
 * tables derived from a 3-bit quality level) and a
 * CRC-32; "normal" packets also carry 32 Reed-Solomon
 * bytes. This file re-implements the public format
 * (https://github.com/fsphil/ssdv, GPL; no code copied)
 * so pictures can be rebuilt from whatever packets were
 * received, with lost MCUs filled in as flat grey
 * instead of discarding the image.
 *
 * Reed-Solomon error correction is NOT implemented:
 * only packets whose CRC-32 is already correct are
 * used.
 */
class SsdvPacket(
  val type: Int, // 0 = normal (0x66), 1 = no FEC (0x67)
  val callsign: String,
  val imageId: Int,
  val packetId: Int,
  /** Width and height in 16 pixel units, as sent. */
  val widthUnits: Int,
  val heightUnits: Int,
  val eoi: Boolean,
  val quality: Int,
  val mcuMode: Int,
  /**
   * Byte offset of the first MCU that starts in this
   * packet (earlier bytes finish the previous MCU).
   */
  val mcuOffset: Int,
  /**
   * Index of that MCU, 0xFFFF when no MCU starts in
   * this packet.
   */
  val mcuId: Int,
  val payload: ByteArray
) {
  val width: Int get() = widthUnits * 16
  val height: Int get() = heightUnits * 16
  val mcuCount: Int
    get() = widthUnits * heightUnits * when (
      mcuMode and 3
    ) { 0 -> 1; 1, 2 -> 2; else -> 4 }
}
```

La clase lleva en sus parámetros los campos de la cabecera. `width` y `height` son propiedades calculadas: las medidas viajan en unidades de 16 puntos.

```kotlin
const val PACKET_SIZE = 256
// including the (unsent) 0x55 sync slot
private const val HEADER = 15
// 205
private const val PAYLOAD_NORMAL =
  PACKET_SIZE - HEADER - 4 - 32
// 237
private const val PAYLOAD_NOFEC =
  PACKET_SIZE - HEADER - 4
```

```text
paquete normal (256 bytes):
1 sincronismo + 14 cabecera + 205 imagen
+ 4 CRC + 32 Reed-Solomon = 256
```

El byte de sincronismo, `0x55`, no se transmite en estos satélites; el programa lo repone.

```kotlin
fun crc32(data: ByteArray, off: Int, len: Int): Long {
  var crc = 0xFFFFFFFFL
  for (k in off until off + len) {
    var x =
      (crc xor (data[k].toLong() and 0xFF)) and 0xFF
    for (i in 0 until 8) x = if (x and 1L != 0L) (
      x ushr 1
    ) xor 0xEDB88320L else x ushr 1
    crc = (crc ushr 8) xor x
  }
  return crc xor 0xFFFFFFFFL
}
```

```kotlin
fun decodeCallsign(code: Long): String {
  if (code > 0xF423FFFFL) return ""
  val sb = StringBuilder()
  var c = code
  while (c != 0L) {
    val s = (c % 40).toInt()
    sb.append(
      when {
        s == 0 -> '-'
        s < 11 -> '0' + (s - 1)
        s < 14 -> '-'
        else -> 'A' + (s - 14)
      }
    )
    c /= 40
  }
  return sb.toString()
}
```
```kotlin
/**
 * Parses one candidate packet: [raw] holds 255 bytes
 * starting at the 0x66/0x67 type byte (the 0x55 sync is
 * not sent).
 */
fun parse(raw: ByteArray, start: Int): SsdvPacket? {
  if (start + PACKET_SIZE - 1 > raw.size) return null
  val pkt = ByteArray(PACKET_SIZE)
  pkt[0] = 0x55
  System.arraycopy(raw, start, pkt, 1, PACKET_SIZE - 1)
  val type = when (pkt[1].toInt() and 0xFF) {
    0x66 -> 0; 0x67 -> 1; else -> return null
  }
  val payloadSize =
    if (type == 0) PAYLOAD_NORMAL else PAYLOAD_NOFEC
  val crcLen = HEADER + payloadSize - 1
  val at = 1 + crcLen
  val stored = ((pkt[at].toLong() and 0xFF) shl 24) or (
    (pkt[at + 1].toLong() and 0xFF) shl 16
  ) or
    ((pkt[at + 2].toLong() and 0xFF) shl 8) or (
      pkt[at + 3].toLong() and 0xFF
    )
  if (crc32(pkt, 1, crcLen) != stored) return null
  fun u(i: Int) = pkt[i].toInt() and 0xFF
  val p = SsdvPacket(
    type = type,
    callsign = decodeCallsign(
      (u(2).toLong() shl 24) or (
        u(3).toLong() shl 16
      ) or (u(4).toLong() shl 8) or u(5).toLong()
    ),
    imageId = u(6),
    packetId = (u(7) shl 8) or u(8),
    widthUnits = u(9), heightUnits = u(10),
    eoi = (u(11) shr 2) and 1 == 1,
    quality = ((u(11) shr 3) and 7) xor 4,
    mcuMode = u(11) and 3,
    mcuOffset = u(12),
    mcuId = (u(13) shl 8) or u(14),
    payload =
      pkt.copyOfRange(HEADER, HEADER + payloadSize)
  )
  if (
    p.widthUnits == 0 || p.heightUnits == 0
  ) return null
  if (
    p.mcuId != 0xFFFF &&
      (
        p.mcuId >= p.mcuCount ||
          p.mcuOffset >= payloadSize
      )
  ) return null
  return p
}
```

```kotlin
/**
 * Finds every CRC-valid SSDV packet in a decoded radio
 * frame (AX.25 header, KISS framing etc. are skipped by
 * scanning).
 */
fun scan(frame: ByteArray): List<SsdvPacket> {
  val found = ArrayList<SsdvPacket>(1)
  var i = 0
  while (i + PACKET_SIZE - 1 <= frame.size) {
    val b = frame[i].toInt() and 0xFF
    if (b == 0x66 || b == 0x67) {
      val p = parse(frame, i)
      if (p != null) {
        found.add(p); i += PACKET_SIZE - 1; continue
      }
    }
    i++
  }
  return found
}
```

El indicativo viaja comprimido en **base 40** dentro de 32 bits. Seis caracteres de un alfabeto de 40 dan `40⁶` combinaciones, y el límite `0xF423FFFF` es exactamente ese número menos uno.

`scan` no supone dónde empieza el paquete dentro de la trama: prueba en cada byte que valga `0x66` o `0x67`, y acepta solo si el CRC-32 coincide y los campos tienen sentido. Así atraviesa sin conocerlas las cabeceras de otros protocolos.

> **Nota del arquitecto.** Los 32 bytes de Reed-Solomon **no se usan**. El comentario lo declara sin rodeos: solo sirven los paquetes que ya llegan con el CRC correcto.

### Reconstruir el JPEG

—El programa no decodifica la imagen a puntos —explicó la doctora—. Hace algo más elegante: **reescribe** el flujo comprimido como un JPEG normal y deja que el teléfono lo abra.

A eso se le llama **transcodificar**. Hace falta:

1. Escribir las cabeceras de un JPEG: tablas de cuantificación según la calidad, tamaño y tablas de Huffman estándar.
2. Leer cada símbolo del paquete.
3. Volver a escribirlo, convirtiendo los DC absolutos otra vez en diferencias.
4. Rellenar los huecos.

Las tablas son listas largas de números de la norma JPEG. Están completas en el Códice.

```kotlin
private class Huffman(table: IntArray) {
  /** (length shl 16 or code) -> symbol */
  val decode = HashMap<Int, Int>()
  /** symbol -> (length shl 16 or code) */
  val encode = HashMap<Int, Int>()

  init {
    var code = 0
    var sym = 17
    for (len in 1..16) {
      repeat(table[len]) {
        val s = table[sym++]
        decode[(len shl 16) or code] = s
        encode[s] = (len shl 16) or code
        code++
      }
      code = code shl 1
    }
  }
}
```

Un código de Huffman **canónico** no necesita guardar los códigos: basta saber cuántos hay de cada longitud y en qué orden van los símbolos. Los códigos se numeran consecutivos y, al pasar a la longitud siguiente, se desplazan un bit. La clave del mapa junta longitud y código en un entero.

```kotlin
private fun scaledDqt(
  table: IntArray, quality: Int
): IntArray {
  val scale = DQT_SCALES[quality.coerceIn(0, 7)]
  return IntArray(65) { k ->
    if (k == 0) table[0] else (
      (table[k] * scale + 50) / 100
    ).coerceIn(1, 255)
  }
}
```

```kotlin
private fun jpegInt(bits: Int, width: Int): Int {
  val b = (1 shl width) - 1
  return if (bits <= (b shr 1)) -(bits xor b) else bits
}
```
```kotlin
// --- output
private fun putBits(bits: Int, len: Int) {
  if (len == 0) return
  outBits =
    (outBits shl len) or (bits and ((1 shl len) - 1))
  outLen += len
  while (outLen >= 8) {
    val b = (outBits ushr (outLen - 8)) and 0xFF
    out.write(b)
    outLen -= 8
    outBits = outBits and ((1 shl outLen) - 1)
    if (stuff && b == 0xFF) out.write(0)
  }
}
```

```kotlin
private fun sync() {
  if (outLen > 0) putBits(0xFF, 8 - outLen)
}
```

```kotlin
private fun marker(id: Int, data: IntArray?) {
  putBits(id, 16)
  if (data != null && data.isNotEmpty()) {
    putBits(data.size + 2, 16)
    for (d in data) putBits(d, 8)
  }
}
```

`putBits` es un escritor de bits: acumula y va sacando bytes. En los datos de un JPEG, un byte `0xFF` marca un comando; si aparece en la imagen, se le añade detrás un `0x00` para que no se confunda.

```kotlin
private fun writeHeaders(p: SsdvPacket) {
  val quality = p.quality
  marker(0xFFD8, null)
  marker(0xFFE0, APP0)
  marker(0xFFDB, scaledDqt(STD_DQT0, quality))
  marker(0xFFDB, scaledDqt(STD_DQT1, quality))
  val h = p.height
  val w = p.width
  val samp = when (p.mcuMode and 3) {
    0 -> 0x22; 1 -> 0x12; 2 -> 0x21; else -> 0x11
  }
  marker(
    0xFFC0,
    intArrayOf(
      8,
      h shr 8,
      h and 0xFF,
      w shr 8,
      w and 0xFF,
      3,
      1,
      samp,
      0,
      2,
      0x11,
      1,
      3,
      0x11,
      1
    )
  )
  marker(0xFFC4, STD_DHT00)
  marker(0xFFC4, STD_DHT10)
  marker(0xFFC4, STD_DHT01)
  marker(0xFFC4, STD_DHT11)
  marker(0xFFDA, SOS)
}
```
```kotlin
private fun emit(rle: Int, value: Int) {
  var width = 0
  var v = if (value < 0) -value else value
  while (v != 0) { width++; v = v shr 1 }
  var bits = value
  if (bits < 0) bits = (-bits) xor ((1 shl width) - 1)
  val code = HUFF[if (acPart > 0) 1 else 0][
    if (component > 0) 1 else 0
  ].encode[(rle shl 4) or (width and 0x0F)]
    ?: return
  putBits(code and 0xFFFF, code ushr 16)
  if (width != 0) putBits(bits, width)
}
```

```kotlin
// --- input
private fun lookup(): Int {
  val tbl = HUFF[if (acPart > 0) 1 else 0][
    if (component > 0) 1 else 0
  ].decode
  for (len in 1..16) {
    if (workLen < len) return FEED_ME
    val code = (
      (work ushr (workLen - len)) and ((1L shl len) - 1)
    ).toInt()
    val s = tbl[(len shl 16) or code]
    if (s != null) {
      lookupSym = s; lookupLen = len; return OK
    }
  }
  return ERROR
}
```

```kotlin
private fun consume(n: Int) {
  workLen -= n
  work = work and ((1L shl workLen) - 1)
}
```
```kotlin
private fun process(): Int {
  val firstOfPacket = {
    resetMcu == mcuId &&
      (mcuPart == 0 || mcuPart >= ycparts)
  }
  if (!inInt) {
    if (
      mcuPart == 0 && acPart == 0 &&
        nextResetMcu > resetMcu
    ) resetMcu = nextResetMcu
    val r = lookup()
    if (r != OK) return r
    val sym = lookupSym
    if (acPart == 0) {
      if (sym == 0x00) {
        if (firstOfPacket()) {
          emit(0, 0 - dc[component]); dc[component] = 0
        } else emit(0, 0)
        acPart++
      } else { inInt = true; needBits = sym }
    } else {
      acRle = 0
      when (sym) {
        0x00 -> { emit(0, 0); acPart = 64 }
        0xF0 -> { emit(15, 0); acPart += 16 }
        else -> {
          inInt = true; acRle = sym shr 4;
          acPart += acRle; needBits = sym and 0x0F
        }
      }
    }
    consume(lookupLen)
  } else {
    if (workLen < needBits) return FEED_ME
    val i = jpegInt(
      (work ushr (workLen - needBits)).toInt(), needBits
    )
    if (acPart == 0) {
      if (firstOfPacket()) {
        emit(0, i - dc[component]); dc[component] = i
      }
      else { dc[component] += i; emit(0, i) }
    } else emit(acRle, i)
    acPart++
    inInt = false
    consume(needBits)
  }
  if (acPart >= 64) {
    mcuPart++
    if (mcuPart == ycparts + 2) {
      mcuPart = 0
      mcuId++
      if (mcuId >= mcuCount) { sync(); return EOI }
    }
    component = if (
      mcuPart < ycparts
    ) 0 else mcuPart - ycparts + 1
    acPart = 0
  }
  return OK
}
```

`process` es una máquina que alterna entre leer un **código** y leer los bits del **valor** que el código anuncia. Si no tiene bits suficientes devuelve `FEED_ME`: «aliméntame». Los resultados son constantes enteras: seguir, pedir más, fin de imagen o error.

```kotlin
private fun emptyBlocksFrom(part: Int) {
  var m = part
  while (m < ycparts + 2) {
    mcuPart = m
    component = if (m < ycparts) 0 else m - ycparts + 1
    acPart = 0; emit(0, 0) // DC
    acPart = 1; emit(0, 0) // AC (EOB)
    m++
  }
  mcuPart = m
}
```

```kotlin
private fun fillGap(nextMcu: Int) {
  if (mcuPart > 0 || acPart > 0) {
    if (acPart > 0) { emit(0, 0); mcuPart++ }
    emptyBlocksFrom(mcuPart)
    mcuId++
  }
  while (mcuId < nextMcu) {
    emptyBlocksFrom(0); mcuId++
  }
}
```
```kotlin
fun feed(p: SsdvPacket) {
  if (p.mcuId != 0xFFFF) nextResetMcu = p.mcuId
  var i = 0
  if (p.packetId != expected) {
    if (p.packetId < expected) return
    // nothing new to resynchronise on
    if (p.mcuId == 0xFFFF) return
    fillGap(p.mcuId)
    i = p.mcuOffset
    inInt = false; component = 0; mcuPart = 0;
    acPart = 0
    expected = p.packetId
  }
  while (i < payloadSize) {
    if (i == p.mcuOffset && p.mcuId != 0xFFFF) {
      // the first MCU of a packet is byte aligned: drop
      // padding bits
      work = 0; workLen = 0
      // lost sync: wait for the next packet to
      // resynchronise
      if (mcuId != p.mcuId) return
    }
    work =
      (work shl 8) or (p.payload[i].toLong() and 0xFF)
    workLen += 8
    var r: Int
    do { r = process() } while (r == OK)
    if (r == EOI) { finished = true; return }
    if (r != FEED_ME) return
    i++
  }
  expected++
}
```

```kotlin
fun finish(): ByteArray {
  if (!finished && mcuId < mcuCount) fillGap(mcuCount)
  sync()
  stuff = false
  putBits(0xFFD9, 16)
  return out.toByteArray()
}
```
```kotlin
/**
 * Rebuilds a JPEG from the packets of one image (any
 * subset, any order, duplicates ignored). Null if
 * nothing usable.
 */
fun buildJpeg(
  packets: Collection<SsdvPacket>
): ByteArray? {
  if (packets.isEmpty()) return null
  val sorted = TreeMap<Int, SsdvPacket>()
  for (p in packets) sorted.putIfAbsent(p.packetId, p)
  val t = Transcoder(sorted.firstEntry().value)
  for (p in sorted.values) {
    if (t.finished) break; t.feed(p)
  }
  return t.finish()
}
```

`feed` es la parte resistente a las pérdidas. Si falta un paquete, rellena los bloques ausentes, salta hasta el primer MCU completo del paquete nuevo y sigue. Si el paquete no ofrece ningún punto de reenganche, lo ignora.

`buildJpeg` ordena los paquetes con un `TreeMap` y descarta repetidos con `putIfAbsent`. Se pueden entregar en cualquier orden.

### ¿De qué color es un hueco?

—El comentario dice que los MCU perdidos se rellenan de **gris plano**. Comprueba `emptyBlocksFrom`.

Teseo leyó: `emit(0, 0)` en el coeficiente DC.

—Escribe una diferencia **cero**. En JPEG eso significa «igual que el bloque anterior del mismo componente», no «gris».

—Luego el relleno es plano, pero hereda el brillo y el color del último bloque recibido. Es gris solo si ese bloque lo era, o si el hueco está al principio. Es una imprecisión del comentario, deducida de la regla de las diferencias.

### El almacén de imágenes

```kotlin
/**
 * Collects SSDV packets from decoded frames and
 * rebuilds one JPEG per (callsign, image id).
 * Thread-safe.
 */
class SsdvAssembler {
  class Image(val callsign: String, val imageId: Int) {
    internal val packets = TreeMap<Int, SsdvPacket>()
    val received: Int get() = packets.size
    val width: Int get() =
      packets.firstEntry()?.value?.width ?: 0
    val height: Int get() =
      packets.firstEntry()?.value?.height ?: 0

    /**
     * Highest packet id seen (+1) or, once the last
     * packet arrived, the exact packet count.
     */
    val expected: Int
      get() = packets.values.firstOrNull { it.eoi }
        ?.let { it.packetId + 1 }
        ?: ((packets.lastEntry()?.key ?: -1) + 1)
    val complete: Boolean get() =
      packets.values.any { it.eoi } &&
      received >= expected
    val label: String get() =
      "${callsign.ifEmpty { "?" }}-" +
        "${"%02X".format(imageId)}"
  }

  private val images = LinkedHashMap<String, Image>()

  /**
   * Packets accepted so far (CRC valid, not
   * duplicates).
   */
  var packetsAccepted = 0
    private set

  /**
   * Feeds a decoded radio frame; returns the images
   * that gained at least one packet.
   */
  @Synchronized
  fun feed(frame: ByteArray): List<Image> {
    val touched = LinkedHashSet<Image>()
    for (p in Ssdv.scan(frame)) {
      val img = images.getOrPut(
        "${p.callsign}/${p.imageId}"
      ) { Image(p.callsign, p.imageId) }
      if (
        img.packets.putIfAbsent(p.packetId, p) == null
      ) { packetsAccepted++; touched.add(img) }
    }
    return touched.toList()
  }

  @Synchronized fun allImages(): List<Image> =
    images.values.toList()

  /**
   * Current best JPEG of [image] (missing parts grey),
   * or null when it has no packets.
   */
  @Synchronized fun jpeg(image: Image): ByteArray? =
    Ssdv.buildJpeg(image.packets.values.toList())
}
```

Agrupa los paquetes por indicativo y número de imagen. `expected` es exacto cuando ha llegado el paquete marcado como último; si no, es el mayor número visto más uno. Sus funciones son `@Synchronized` porque los paquetes llegan desde el hilo de procesamiento.

### Una prueba bien hecha

La prueba de SSDV contiene un **codificador** pequeño, que fabrica paquetes, y un **lector** de JPEG independiente, que recorre el resultado y comprueba los niveles de brillo. Prueba imágenes completas, un paquete perdido, la falta del primero, datos dañados y repetidos. El lector no usa el transcodificador que se quiere probar. Solo comprueba el brillo, y tras una pérdida lo hace desde el punto de reenganche: el color de los huecos no se mira. Como en el capítulo 10, queda una limitación: la confirmación definitiva son paquetes de un satélite real.

## Escena 6: El caso que se reabrió

La doctora abrió el expediente más grueso. Tenía un sello antiguo, tachado.

Los satélites meteorológicos **Meteor-M** envían imágenes en un formato llamado **LRPT**, a 72 000 símbolos por segundo.

—La primera versión de la aplicación, la 2.0.0, ya traía una cadena para recibirlas. Su propio código decía que no estaba validada, y la pantalla la llamaba experimental. Después alguien pidió algo concreto: capturar las imágenes de los Meteor que siguen emitiendo.

—¿Y se repararon los defectos?

—Primero hubo que averiguar cuántos eran. Una lectura atenta encontró cinco. Mira el expediente de aquella primera lectura.

- La interpolación del demodulador no interpolaba: siempre devolvía la muestra actual.
- El detector de reloj no era el de Gardner: tomaba la muestra del medio en el mismo instante que la del símbolo.
- La marca de trama solo se buscaba en fronteras de byte: servía una alineación de cada ocho.
- Tras el enganche, un **alias** vaciaba los datos nuevos. En una comprobación, entraban 20 tramas y salían 2.
- El desaleatorizador generaba una secuencia equivocada: `FF 1A AF 66`, cuando la publicada empieza `FF 48 0E C0`.

Teseo leyó el final de la hoja.

—«El Viterbi y el Reed-Solomon pasan sus pruebas. Son exactamente las dos piezas que tienen pruebas.»

—¿Qué conclusión sacarías?

—Que esas dos están bien.

La doctora tomó un lápiz rojo y tachó la frase.

—Era falsa para el Viterbi. Esa lectura se creyó lo que esta misma sala había aprendido a no creer.

### La prueba que se daba la razón

Un **código convolucional** produce, por cada bit de entrada, dos bits de salida calculados a partir de él y de los seis anteriores. Qué bits entran en cada cuenta lo dicen dos **polinomios**. El estándar los escribe en octal: 171 y 133, o `0x79` y `0x5B`.

—El programa antiguo usaba `0x79` y `0x5B` —dijo Teseo—. Coinciden.

—Coinciden las **cifras**. ¿En qué extremo del número pone el estándar el bit más nuevo?

Teseo buscó.

—A la izquierda.

—¿Y dónde lo ponía el registro del programa?

—A la derecha, en el bit de menor peso.

—Entonces las mismas cifras describen las conexiones **leídas al revés**. Con el bit nuevo a la derecha, los números correctos son otros: `0x4F` y `0x6D`.

```text
0x79 = 1111001   al revés: 1001111 = 0x4F
0x5B = 1011011   al revés: 1101101 = 0x6D
```

—Pero la prueba pasaba. Miles de bits, con un 2 % de errores, recuperados sin un fallo.

—¿Quién codificaba esos bits?

Teseo tardó en contestar.

—Un codificador escrito junto al decodificador. Con los mismos polinomios.

—Un código al revés es también un código válido. Se entiende de maravilla consigo mismo. Solo hay una cosa que no puede hacer: entender al satélite.

> **Axioma del arquitecto.** Si el autor de la prueba y el autor del código comparten un error, la prueba lo aprueba.

—En aquella primera lectura, al hablar del Reed-Solomon, anotamos ese mismo límite.

—Lo anotamos para una pieza y no lo aplicamos a la de al lado. Esa es la parte que quiero que recuerdes.

### El testigo que faltaba

—¿Qué habría servido?

—Un número que no haya salido de nuestras manos.

Los receptores de LRPT buscan la marca de trama **ya codificada**, porque la ven antes de decodificar. Ese patrón de 64 bits está publicado: `035D49C24FF2686B`, y también aparece invertido, `FCA2B63DB00D9794`.

```text
marca de 32 bits: 1ACFFC1D
    ▼ codificador, empezando en cero
64 bits: deben ser 035D49C24FF2686B
```

Con `0x4F` y `0x6D` salen los 64 bits exactos. Con los polinomios antiguos no sale ninguno de los dos patrones.

Hubo una sorpresa más. La primera versión de esa prueba esperaba el patrón invertido, el que empieza por `FCA2`. Falló. Antes de tocar el programa se calcularon las variantes: desde un codificador en cero sale el otro, el que empieza por `035D`. La equivocada era la expectativa.

### La lista completa

—Con la sospecha despierta, se contrastó la cadena entera con la descripción publicada y con dos decodificadores libres, `meteor_demod` y `meteor_decode`, además de SatDump. Aparecieron cuatro defectos más, ahora en lo que la cadena **suponía**.

1. La modulación no es QPSK, sino **OQPSK**.
2. Faltaba la **decodificación diferencial**.
3. La trama se leía con una **distribución** equivocada.
4. La imagen no son archivos **JPEG**.

—Cinco en el expediente, el Viterbi y otros cuatro. Diez.

—Ningún eslabón podía alimentar al siguiente. La versión 2.1.0 no remendó la cadena: la escribió de nuevo. La antigua ya no está en la aplicación. De ella solo sobrevive el Reed-Solomon.

> **Nota del arquitecto.** La reconstrucción se apoya en trabajo ajeno, y se dice. El diseño del demodulador sigue de cerca el de `meteor_demod`, y el formato de tramas e imagen se estableció leyendo `meteor_decode` y SatDump. Los avisos de licencia están en el repositorio.

La cadena nueva tiene ocho eslabones.

```text
I/Q a 160 000 muestras por segundo
 1 ▼ OqpskDemodulator    valores blandos
 2 ▼ SoftViterbi         bits
 3 ▼ diferencia NRZ-M    bits
 4 ▼ CaduDeframer        tramas
 5 ▼ Cadu                aleatorizado, RS ×4
 6 ▼ VcduParser          paquetes
 7 ▼ MsuMrCodec          bloques de 8 × 8
 8 ▼ MsuMrImage          la imagen
```

### El director

```kotlin
/**
 * How far the reception has got, in the order the
 * stages come up.
 */
enum class LrptStage(val label: String) {
  SEARCHING("Buscando la señal"),
  CODE("Señal presente: buscando el código"),
  FRAMES("Código encontrado: buscando tramas"),
  IMAGE("Recibiendo imagen")
}
```

```kotlin
data class LrptStatus(
  val stage: LrptStage = LrptStage.SEARCHING,
  val snrDb: Double = 0.0,
  val carrierHz: Double = 0.0,
  /**
   * Fraction of channel bits that do not fit the
   * convolutional code (null before the first test).
   */
  val codeErrorRate: Double? = null,
  val framesGood: Int = 0,
  val framesBad: Int = 0,
  val correctedBytes: Long = 0,
  val packets: Int = 0,
  val segments: Int = 0,
  val lines: Int = 0,
  val apids: List<Int> = emptyList()
)
```

`LrptStage` dice hasta dónde ha llegado la recepción: buscando, señal presente, código encontrado o imagen. No es un adorno. Cuando algo falla, la etapa indica **en qué eslabón** mirar.

```kotlin
class LrptReceiver(sampleRate: Double) {
  val image = MsuMrImage()

  private val packetParser = VcduParser { packet ->
    packets++
    image.add(packet)
  }
  private val deframer = CaduDeframer(::onFrame)
  private val viterbi = SoftViterbi()
  private var previousBit = 0
  private val decodedBit: (Int) -> Unit = { bit ->
    // The transmitter encodes differences (NRZ-M)
    // before the convolutional code.
    deframer.push(bit xor previousBit)
    previousBit = bit
  }

  private val demodulator =
    OqpskDemodulator(sampleRate) { onSoft(it) }
```

La clase se lee de abajo arriba: cada pieza recibe en su constructor una función que entrega el resultado a la siguiente. Observa `decodedBit`: ahí vive el eslabón 3, en dos líneas.

```kotlin
fun process(
  i: DoubleArray, q: DoubleArray, length: Int
) {
  demodulator.process(i, q, length)
  publish()
}
```

```kotlin
/**
 * Decodes what the Viterbi decoder is still holding.
 * Call once at the end of a recording.
 */
fun finish() {
  if (offset >= 0) viterbi.flush(decodedBit)
  publish()
}
```

```kotlin
private fun onFrame(body: ByteArray) {
  val decoded = Cadu.decode(body)
  if (decoded == null) {
    framesBad++
    return
  }
  framesGood++
  correctedBytes += decoded.correctedBytes
  softSinceGoodFrame = 0
  packetParser.push(decoded.data)
}
```
```kotlin
private fun publish() {
  val rate = codeErrorRate
  val stage = when {
    synced -> LrptStage.IMAGE
    deframer.locked ||
      (
        rate != null && rate <= CODE_THRESHOLD
      ) -> LrptStage.FRAMES
    demodulator.snrDb > SIGNAL_SNR_DB -> LrptStage.CODE
    else -> LrptStage.SEARCHING
  }
  status = LrptStatus(
    stage = stage,
    snrDb = demodulator.snrDb,
    carrierHz = demodulator.carrierHz,
    codeErrorRate = rate,
    framesGood = framesGood,
    framesBad = framesBad,
    correctedBytes = correctedBytes,
    packets = packets,
    segments = image.segments,
    lines = image.lines,
    apids = image.apids
  )
}
```

`onFrame` cuenta las tramas buenas y las perdidas, y solo las buenas siguen adelante. `publish` decide la etapa preguntando **desde el final**: primero si hay tramas buenas, después si hay código y por último si hay señal.

> **Nota del arquitecto.** Todo lo que sigue se ha verificado con una señal **simulada** y con valores publicados. En el momento de escribir, la cadena no se ha probado con un pase real. La Escena 13 dice qué significa eso.

## Escena 7: Eslabón 1, portadora y reloj

**QPSK** codifica dos bits en cada símbolo, eligiendo una de cuatro fases.

```text
         Q
    •    │    •
         │
  ───────┼─────── I
         │
    •    │    •
```

En **OQPSK**, la rama Q va **medio símbolo** por detrás de la rama I.

```text
I:  |  i0  |  i1  |  i2  |
Q:      |  q0  |  q1  |  q2  |
    ───▶ tiempo
```

—¿Para qué retrasarla?

—Así nunca cambian las dos a la vez. La señal no pasa por el centro del dibujo, y su amplitud varía menos. Eso facilita el trabajo del amplificador del satélite.

—¿Y el receptor antiguo, que las leía en el mismo instante?

—Cada vez que miraba, una de las dos ramas estaba a medio cambiar.

### El filtro adaptado

El satélite da forma a cada símbolo con un pulso llamado **raíz de coseno alzado**, con un parámetro de caída de 0,5. El receptor filtra con el mismo pulso. A eso se le llama **filtro adaptado**: es el que deja la mejor relación entre señal y ruido en el instante de decidir.

—Hay un problema —dijo Teseo—. Llegan 160 000 muestras por segundo y hay 72 000 símbolos. Son 2,22 muestras por símbolo. El instante bueno casi nunca coincide con una muestra.

—Entonces el filtro no puede ser una sola lista de coeficientes. Se calculan **64 versiones**, cada una desplazada una fracción de muestra, y se interpola entre las dos más cercanas.

```kotlin
private val reach =
  (SPAN_SYMBOLS * samplesPerSymbol).toInt() + 1
private val tapsPerPhase = 2 * reach
private val filter = Array(PHASES + 1) { phase ->
  val fraction = phase.toDouble() / PHASES
  DoubleArray(tapsPerPhase) { k ->
    rootRaisedCosine(
      (k - reach + 1 - fraction) / samplesPerSymbol
    )
  }
}

private val ringI = DoubleArray(RING)
private val ringQ = DoubleArray(RING)
private var count = 0L
private var nextInstant = reach.toDouble()
private var periodError = 0.0
private var onIInstant = true
```

```kotlin
private fun sample() {
  val base = floor(nextInstant).toLong()
  val position = (nextInstant - base) * PHASES
  val index = position.toInt()
  val blend = position - index
  val a = filter[index]
  val b = filter[index + 1]
  var sumI = 0.0
  var sumQ = 0.0
  var at = base - reach + 1
  for (k in 0 until tapsPerPhase) {
    val h = a[k] + (b[k] - a[k]) * blend
    val slot = (at and RING_MASK).toInt()
    sumI += h * ringI[slot]
    sumQ += h * ringQ[slot]
    at++
  }
  sumI *= gain[0]
  sumQ *= gain[0]

  val squared = sumI * sumI + sumQ * sumQ
  level = if (
    level == 0.0
  ) squared else level + LEVEL_POLE * (squared - level)
  val scale =
    if (level > 1e-20) sqrt(2.0 / level) else 0.0

  val c = cos(phase)
  val s = sin(phase)
  val yi =
    ((sumI * c + sumQ * s) * scale).coerceIn(-4.0, 4.0)
  val yq =
    ((sumQ * c - sumI * s) * scale).coerceIn(-4.0, 4.0)

  var timingError = 0.0
  if (onIInstant) {
    // Gardner on Q: the sample half way between the
    // last two Q decisions was taken here.
    middleQ = yq
    timingError = middleI * (yi - previousI)
    previousI = yi
    decide(yi)
  } else {
    middleI = yi
    timingError = middleQ * (yq - previousQ)
    previousQ = yq
    decide(yq)
    carrier(previousI, yq)
    constellation[constellationPosition] =
      previousI.toFloat()
    constellation[constellationPosition + 1] =
      yq.toFloat()
    constellationPosition =
      (constellationPosition + 2) % constellation.size
  }

  phase += frequency
  if (phase > PI) phase -=
    2 * PI else if (phase < -PI) phase += 2 * PI

  timingError = timingError.coerceIn(-2.0, 2.0)
  periodError = (
    periodError - TIMING_INTEGRAL * timingError
  ).coerceIn(-MAX_PERIOD_ERROR, MAX_PERIOD_ERROR)
  nextInstant += halfSymbol + periodError -
    TIMING_PROPORTIONAL * timingError
  onIInstant = !onIInstant
}
```

`sample` es el corazón. En orden:

1. **Filtrar** en el instante exacto `nextInstant`, que lleva decimales. Las dos cosas que antes fallaban, interpolar y adaptar, son aquí la misma operación.
2. **Igualar el nivel.** Un control de ganancia estima la potencia media y escala la señal. Así las ganancias de los lazos significan lo mismo con una señal fuerte que con una débil.
3. **Girar** la muestra con la fase estimada de la portadora.
4. **Medir el error de reloj** y decidir una de las dos ramas.
5. **Programar** el siguiente instante, medio símbolo después.

```kotlin
fun process(
  i: DoubleArray, q: DoubleArray, length: Int
) {
  for (n in 0 until length) {
    if (estimator.push(i[n], q[n])) steer()
    ringI[(count and RING_MASK).toInt()] = i[n]
    ringQ[(count and RING_MASK).toInt()] = q[n]
    count++
    while (
      floor(nextInstant).toLong() + reach < count
    ) sample()
  }
}
```

```kotlin
private fun rootRaisedCosine(t: Double): Double {
  val a = ROLL_OFF
  if (abs(t) < 1e-9) return 1 - a + 4 * a / PI
  if (abs(abs(t) - 1 / (4 * a)) < 1e-9) {
    return a / sqrt(2.0) * (
      (1 + 2 / PI) * sin(PI / (4 * a)) + (
        1 - 2 / PI
      ) * cos(PI / (4 * a))
    )
  }
  val value = (
    sin(PI * t * (1 - a)) + 4 * a * t * cos(
      PI * t * (1 + a)
    )
  ) / (PI * t * (1 - (4 * a * t) * (4 * a * t)))
  // Fade the ends of the window so the cut does not
  // ring.
  val window =
    0.54 + 0.46 * cos(PI * t / (SPAN_SYMBOLS + 0.6))
  return value * window
}
```

`process` guarda cada muestra en un anillo y llama a `sample` cuando ya han llegado las muestras que el filtro necesita **a ambos lados** del instante. `rootRaisedCosine` calcula el pulso. Su fórmula tiene dos puntos en los que se dividiría cero entre cero; allí se usan los valores límite. Al final, una **ventana** suaviza los extremos, porque cortar el pulso de golpe ensuciaría el espectro.

### El método de Gardner, esta vez de verdad

El método de **Gardner** usa tres valores: el símbolo anterior, el actual y la muestra que cae **a medio camino** entre ambos.

```text
error = medio × (actual − anterior)
(el signo depende del convenio de la corrección)
```

Si el símbolo cambia de signo y el reloj está en su sitio, la muestra del medio vale cero. Si el reloj se adelanta o se atrasa, la muestra del medio se inclina hacia un lado, y eso señala el sentido.

—En OQPSK hay un regalo —dijo la doctora—. El instante central de la rama Q es justo el instante de decisión de la rama I.

Teseo miró las dos ramas del `if`.

—En el turno de I se guarda `middleQ` y se calcula el error con la mitad de I, que se guardó medio símbolo antes. En el turno de Q, al revés.

—Compáralo con el defecto antiguo. Allí «medio» y «anterior» eran el mismo valor, y el error tenía un promedio siempre positivo: empujaba el reloj hacia un lado hasta el tope. Aquí son muestras tomadas en momentos distintos.

La corrección tiene dos partes: una mueve el **instante** siguiente y otra, más lenta, corrige el **periodo**. Es el esquema proporcional e integral, y el periodo tiene un tope para no escaparse.

### El lazo de portadora

```kotlin
private fun decide(value: Double) {
  meanAbs += SNR_POLE * (abs(value) - meanAbs)
  meanSquare += SNR_POLE * (value * value - meanSquare)
  onSoft(
    (value * SOFT_SCALE).toInt().coerceIn(-127, 127)
  )
}
```

```kotlin
private fun carrier(i: Double, q: Double) {
  val error = (
    (tanh(2 * i) * q - tanh(2 * q) * i) / 2
  ).coerceIn(-1.0, 1.0)
  phaseErrorPower +=
    SNR_POLE * (error * error - phaseErrorPower)
  val bandwidth = if (
    decoding
  ) TRACKING_BANDWIDTH else SEARCH_BANDWIDTH
  val damping = sqrt(0.5)
  val denominator =
    1 + 2 * damping * bandwidth + bandwidth * bandwidth
  val alpha = 4 * damping * bandwidth / denominator
  val beta = 4 * bandwidth * bandwidth / denominator
  phase += alpha * error
  frequency = (frequency + beta * error / 2).coerceIn(
    -MAX_FREQUENCY, MAX_FREQUENCY
  )
}
```

El error de fase se calcula con la propia decisión. En lugar del signo se usa `tanh`, una versión **suave** del signo: cerca de cero, donde la decisión es dudosa, el error pesa poco.

El lazo tiene dos anchos. Mientras busca, es más ancho, para engancharse antes. Cuando llegan tramas buenas, se estrecha, para dejar entrar menos ruido. El cambio lo ordena el director con la variable `decoding`.

`decide` hace dos trabajos: acumula una estadística de señal contra ruido y entrega el **valor blando**, un entero entre −127 y 127. El signo es el bit; el tamaño, la confianza.

```kotlin
/**
 * Signal to noise of the symbol decisions, in dB. Pure
 * noise reads about 2.4 dB; reception starts to work
 * around 6 dB.
 */
val snrDb: Double
  get() {
    val variance = meanSquare - meanAbs * meanAbs
    return if (variance <= 1e-12) 0.0 else 10 * log10(
      meanAbs * meanAbs / variance
    )
  }
```

La medida compara el tamaño medio de las decisiones con lo que se dispersan. Como usa valores absolutos, el ruido puro tampoco da cero.

### Lo que el lazo no alcanza

—Un lazo estrecho solo engancha si empieza cerca. Pero el dongle puede errar varios kilohercios, y quizá no haya elementos orbitales para corregir el Doppler.

—Entonces hace falta una estimación gruesa antes del lazo.

—¿De dónde la sacas, si la portadora de una señal PSK no se ve en el espectro?

—Del capítulo 9: elevando al cuadrado aparecen líneas. Para OQPSK salen **dos**, en el doble del desvío más y menos la velocidad de símbolo.

```text
líneas del cuadrado:  2Δf + 72 000 Hz
                      2Δf − 72 000 Hz
```

```kotlin
/**
 * Coarse carrier offset of an OQPSK signal. Its square
 * has two lines, at twice the offset plus and minus the
 * symbol rate; the offset that puts both on a peak at
 * once is the answer. This covers what is left after
 * Doppler correction (dongle error, no orbital
 * elements), which the loop alone is too narrow to
 * catch.
 */
class OqpskFrequencyEstimator(
  private val sampleRate: Double,
  private val symbolRate: Double
) {
  private val real = DoubleArray(SIZE)
  private val imag = DoubleArray(SIZE)
  private val power = DoubleArray(SIZE)
  private var fill = 0
  private var blocks = 0

  /**
   * Last estimate in Hz, and how far its peak stands
   * above the typical value (1 = nothing there).
   */
  var offsetHz = 0.0
    private set
  var confidence = 0.0
    private set

  /** True when a new estimate has just been made. */
  fun push(i: Double, q: Double): Boolean {
    real[fill] = i * i - q * q
    imag[fill] = 2 * i * q
    if (++fill < SIZE) return false
    fill = 0
    for (n in 0 until SIZE) {
      val window = 0.5 - 0.5 * cos(2 * PI * n / SIZE)
      real[n] *= window
      imag[n] *= window
    }
    FFT.transform(real, imag)
    for (n in 0 until SIZE) power[n] +=
      real[n] * real[n] + imag[n] * imag[n]
    if (++blocks < BLOCKS) return false
    blocks = 0
    search()
    power.fill(0.0)
    return true
  }

  private fun bin(hz: Double): Int = Math.floorMod(
    Math.round(hz / sampleRate * SIZE).toInt(), SIZE
  )

  private fun search() {
    // one bin of the squared signal is half a bin of
    // the carrier
    val step = sampleRate / SIZE / 2
    val count = (2 * SEARCH_HZ / step).toInt() + 1
    val scores = DoubleArray(count)
    var best = 0
    for (k in 0 until count) {
      val f = -SEARCH_HZ + k * step
      scores[k] = sqrt(
        power[bin(2 * f + symbolRate)] * power[
          bin(2 * f - symbolRate)
        ]
      )
      if (scores[k] > scores[best]) best = k
    }
    offsetHz = -SEARCH_HZ + best * step
    val typical = scores.sortedArray()[count / 2]
    confidence =
      if (typical > 0) scores[best] / typical else 0.0
  }

  private companion object {
    const val SIZE = 4096
    const val BLOCKS = 12
    const val SEARCH_HZ = 6_000.0
  }
}
```

El estimador suma el espectro de 12 bloques y prueba cada desvío entre −6 y +6 kHz. La puntuación es la **media geométrica** de las dos líneas, `sqrt(a × b)`. Es alta solo si las **dos** están presentes: una interferencia suelta que imite una no basta.

`confidence` compara la mejor puntuación con la mediana. Con ruido solo, ningún candidato destaca.

```kotlin
private fun steer() {
  if (
    decoding ||
      estimator.confidence < ESTIMATE_CONFIDENCE
  ) return
  if (
    abs(
      estimator.offsetHz - carrierHz
    ) > ESTIMATE_TOLERANCE_HZ
  ) {
    frequency =
      estimator.offsetHz * 2 * PI / (2 * symbolRate)
  }
}
```

`steer` no toca el lazo cuando ya se decodifica, ni cuando la estimación es dudosa o casi coincide con la actual. Un ayudante que se entromete cuando todo va bien hace daño.

## Escena 8: Eslabón 2, el detective de Viterbi

El código tiene memoria de 6 bits, así que hay `2⁶ = 64` **estados** posibles. Cada bit de entrada lleva de un estado a otro y emite una pareja. Si dibujas los estados a lo largo del tiempo obtienes una **celosía**.

—Y el receptor ve parejas con errores. Tiene que averiguar **qué camino** se siguió.

—Hay `2ⁿ` caminos para `n` bits. ¿Los pruebas todos?

—Imposible.

—Piensa en dos caminos que llegan al **mismo estado** en el mismo instante. A partir de ahí tienen el mismo futuro.

—Entonces el que vaya peor nunca podrá alcanzar al otro. Lo puedo **descartar** ya.

—Eso es la **programación dinámica**. En cada paso sobreviven como máximo 64 caminos, uno por estado.

### Decisiones blandas

El decodificador antiguo recibía ceros y unos, y contaba cuántos no coincidían: la **distancia de Hamming**. El nuevo recibe los valores blandos y **suma confianza**.

```text
para cada estado de llegada:
  dos caminos candidatos
  coste = acumulado
        + a (o −a, según el bit esperado)
        + b (o −b, según el bit esperado)
  gana el MAYOR  (sumar, comparar, elegir)
```

—Un valor de 5 casi no inclina la balanza —observó Teseo—. Uno de 120 pesa mucho.

—Antes los dos eran un «1». Tirar la confianza es tirar información que ya habías pagado.

```kotlin
package com.hj8mec.radio.sensors.meteor

/**
 * CCSDS convolutional code, K = 7, rate 1/2, G1 = 171
 * and G2 = 133 (octal), without the G2 inversion
 * (Meteor-M does not use it).
 *
 * The standard writes the polynomials with the newest
 * bit on the left. Here the newest bit is the least
 * significant one of the register, so the same
 * connections read 0x4F and 0x6D. Using 0x79/0x5B with
 * this bit order gives the time-reversed code, which
 * only ever decodes its own encoder.
 */
object ConvCode {
  const val G1 = 0x4F
  const val G2 = 0x6D

  /**
   * Two output bits (G1 in bit 1, G2 in bit 0) for a
   * 7-bit register whose newest bit is bit 0.
   */
  fun symbol(register: Int): Int =
    (
      (Integer.bitCount(register and G1) and 1) shl 1
    ) or (Integer.bitCount(register and G2) and 1)

  /**
   * Streaming encoder. The state holds the last six
   * input bits.
   */
  class Encoder(private var state: Int = 0) {
    fun encode(bit: Int): Int {
      val register = ((state shl 1) or bit) and 0x7F
      state = register and 0x3F
      return symbol(register)
    }
  }
}

/**
 * Soft-decision Viterbi decoder for [ConvCode]. The
 * input is one signed value per channel bit (positive
 * means 1, the magnitude is the confidence), two per
 * decoded bit. It runs as a stream: bits come out
 * [DEPTH] to [DEPTH] + [CHUNK] steps late.
 */
class SoftViterbi {
  private var metric = IntArray(STATES)
  private var next = IntArray(STATES)
  private val survivors = LongArray(RING)
  private var steps = 0L
  private var emitted = 0L
  private val traced = ByteArray(RING)

  fun reset() {
    metric.fill(0)
    steps = 0
    emitted = 0
  }

  /**
   * Feeds the pair ([a], [b]) = (G1 soft value, G2 soft
   * value). Decoded bits are passed to [out] in order,
   * in bursts of [CHUNK].
   */
  fun push(a: Int, b: Int, out: (Int) -> Unit) {
    val bm0 = -a - b
    val bm1 = -a + b
    val bm2 = a - b
    val bm3 = a + b
    var decisions = 0L
    for (ns in 0 until STATES) {
      val s0 = ns shr 1
      val s1 = s0 or 32
      val m0 = metric[s0] + pick(
        SYMBOLS[ns].toInt(), bm0, bm1, bm2, bm3
      )
      val m1 = metric[s1] + pick(
        SYMBOLS[ns or 64].toInt(), bm0, bm1, bm2, bm3
      )
      if (m1 > m0) {
        next[ns] = m1
        decisions = decisions or (1L shl ns)
      } else next[ns] = m0
    }
    val swap = metric
    metric = next
    next = swap
    survivors[(steps and MASK).toInt()] = decisions
    steps++
    if ((steps and 255L) == 0L) {
      val floor = metric[0]
      for (s in 0 until STATES) metric[s] -= floor
    }
    if (steps - emitted >= DEPTH + CHUNK) traceback(
      CHUNK, out
    )
  }

  /**
   * Emits everything still held back (end of a
   * recording or of a test window).
   */
  fun flush(out: (Int) -> Unit) {
    val pending = (steps - emitted).toInt()
    if (pending > 0) traceback(pending, out)
  }

  private fun traceback(
    count: Int, out: (Int) -> Unit
  ) {
    var state = 0
    for (s in 1 until STATES) if (
      metric[s] > metric[state]
    ) state = s
    var t = steps - 1
    val last = emitted + count
    while (t >= emitted) {
      if (t < last) traced[(t - emitted).toInt()] =
        (state and 1).toByte()
      val x = (
        (
          survivors[(t and MASK).toInt()] ushr state
        ) and 1L
      ).toInt()
      state = (state shr 1) or (x shl 5)
      t--
    }
    for (i in 0 until count) out(traced[i].toInt())
    emitted += count
  }

  private fun pick(
    symbol: Int, m0: Int, m1: Int, m2: Int, m3: Int
  ): Int =
    when (symbol) {
      0 -> m0
      1 -> m1
      2 -> m2
      else -> m3
    }

  companion object {
    private const val STATES = 64
    const val DEPTH = 96
    const val CHUNK = 256
    private const val RING = 1024
    private const val MASK = (RING - 1).toLong()
    private val SYMBOLS =
      ByteArray(128) { ConvCode.symbol(it).toByte() }

    /**
     * Fraction of channel bits that disagree with the
     * re-encoded decision over a window: how well a
     * stream fits the code. Noise gives about 0.12 or
     * more; a usable signal, clearly less.
     */
    fun errorRate(
      soft: IntArray,
      offset: Int,
      negateSecond: Boolean,
      pairs: Int
    ): Double {
      val decoder = SoftViterbi()
      val bits = IntArray(pairs)
      var n = 0
      val sink: (Int) -> Unit = { bits[n++] = it }
      for (p in 0 until pairs) {
        val a = soft[offset + 2 * p]
        val b = soft[offset + 2 * p + 1]
        decoder.push(
          a, if (negateSecond) -b else b, sink
        )
      }
      decoder.flush(sink)
      var state = 0
      var errors = 0
      var counted = 0
      for (p in 0 until n) {
        val register =
          ((state shl 1) or bits[p]) and 0x7F
        state = register and 0x3F
        if (p < 6) continue
        val symbol = ConvCode.symbol(register)
        val a = soft[offset + 2 * p]
        var b = soft[offset + 2 * p + 1]
        if (negateSecond) b = -b
        if ((a > 0) != (symbol >= 2)) errors++
        if ((b > 0) != ((symbol and 1) == 1)) errors++
        counted += 2
      }
      return if (
        counted == 0
      ) 1.0 else errors.toDouble() / counted
    }
  }
}
```

### Tres ideas dentro de la clase

**Cuatro costes.** Una pareja solo puede esperar 00, 01, 10 o 11. Se calculan las cuatro sumas una vez y la tabla `SYMBOLS` dice cuál toca a cada transición.

**Un bit por estado.** De cada paso basta guardar **cuál** de los dos caminos ganó en cada estado: 64 decisiones de un bit caben en un `Long`. Esos números van a un **búfer circular** fijo. El decodificador antiguo copiaba dos arreglos por cada bit; este no pide memoria nueva mientras recorre la celosía.

**Decidir con retraso.** Cuando hay 96 más 256 pasos pendientes, se retrocede desde el mejor estado y se entregan de una vez los 256 más antiguos. Retroceder una vez cada 256 bits cuesta mucho menos que hacerlo en cada uno.

Cada 256 pasos se resta una referencia a todos los costes, para que no crezcan sin límite en una pasada larga.

### El código como juez

`errorRate` decodifica una ventana, **vuelve a codificar** el resultado y cuenta cuántos bits recibidos discrepan. Si lo que entra obedece al código, discrepan pocos. Si es ruido, o las parejas están mal formadas, muchos. La necesitaremos enseguida.

## Escena 9: Eslabón 3, las diferencias y las cuatro lecturas

—Antes de codificar —dijo la doctora—, el satélite no envía los bits tal como son. Envía **cambios**: un 1 invierte el valor anterior y un 0 lo conserva. Se llama **NRZ-M**.

```text
dato:     1  0  1  1  0
enviado:  1  1  0  1  1   (desde 0)

receptor: dato = recibido XOR anterior
```

—¿Para qué?

—Si el receptor ve todos los bits invertidos, ¿cuántas diferencias cambian?

—Ninguna, salvo la primera.

—Esa es la gracia. Ahora la pregunta importante: ¿dónde se deshace? ¿Antes del Viterbi o después?

Teseo repasó el orden del transmisor: primero las diferencias, luego el código.

—Se deshace en orden inverso. Primero Viterbi y después la diferencia, sobre los bits ya decodificados. Es lo que hace `decodedBit`.

—La cadena antigua no la deshacía en ningún sitio.

### Cuatro maneras de leer

El demodulador entrega un valor cada medio símbolo. Para el Viterbi hay que agruparlos en parejas, y quedan dos dudas:

1. ¿En qué valor **empieza** una pareja?
2. El lazo puede engancharse girado. ¿Hay que **invertir** el segundo valor de cada pareja?

—Dos por dos, cuatro lecturas. Antes había que probar ocho.

—Un giro de media vuelta, que invierte los dos valores, lo absorben el código y las diferencias.

—¿Y cómo eliges? No hay marca todavía.

—Con el juez: la que menos discrepe al volver a codificar.

```kotlin
private fun onSoft(value: Int) {
  if (
    softSinceGoodFrame < Long.MAX_VALUE / 2
  ) softSinceGoodFrame++
  demodulator.decoding = synced

  pair(value)

  // Tested after pairing: a new choice applies from the
  // first value of the next window.
  window[windowFill++] = value
  if (windowFill == window.size) {
    if (!synced) chooseHypothesis()
    windowFill = 0
  }
}
```

```kotlin
private fun pair(value: Int) {
  if (offset < 0) return
  if (skip > 0) {
    skip--
    return
  }
  if (!holding) {
    held = value
    holding = true
  } else {
    holding = false
    viterbi.push(
      held, if (negate) -value else value, decodedBit
    )
  }
}
```

```kotlin
private fun chooseHypothesis() {
  var bestRate = 1.0
  var bestOffset = 0
  var bestNegate = false
  var currentRate = 1.0
  for (candidateOffset in 0..1) {
    for (
      candidateNegate in booleanArrayOf(false, true)
    ) {
      val rate = SoftViterbi.errorRate(
        window,
        candidateOffset,
        candidateNegate,
        TEST_PAIRS
      )
      if (
        candidateOffset == offset &&
          candidateNegate == negate
      ) currentRate = rate
      if (rate < bestRate) {
        bestRate = rate
        bestOffset = candidateOffset
        bestNegate = candidateNegate
      }
    }
  }
  codeErrorRate = bestRate
  if (bestRate > CODE_THRESHOLD) return
  val changed =
    offset != bestOffset || negate != bestNegate
  if (
    changed &&
      (offset < 0 || bestRate < currentRate - 0.01)
  ) {
    offset = bestOffset
    negate = bestNegate
    // The window holds an even number of values, so the
    // next one has the parity of its first.
    skip = bestOffset
    holding = false
    viterbi.reset()
    deframer.reset()
  }
}
```

Cada ventana tiene 2 048 parejas. Una lectura se acepta si discrepa menos del 9,5 %. Y para **cambiar** de lectura hace falta una mejora clara, de un punto porcentual: así el receptor no salta entre dos casi iguales.

Mientras las tramas llegan bien, no se prueba nada. Si pasan 60 000 medios símbolos sin una trama buena, algo más de tres tramas, se vuelve a buscar.

### Enigma: cero tramas con el código perfecto

—Al probar la cadena nueva apareció un caso desconcertante —contó la doctora—. La tasa de discrepancia era casi **cero**. El código estaba encontrado. Y no salía ni una trama.

Teseo pensó.

—Si el código encaja, las parejas de la **ventana** eran correctas. Entonces las que se entregaban al Viterbi no eran esas.

—¿Por cuánto podían diferir?

—Por uno. Un desplazamiento de un solo valor cambia todas las parejas.

La causa era el **orden** de dos líneas. La función guardaba el valor en la ventana, elegía la lectura al llenarse y **después** emparejaba ese mismo valor. La lectura nueva empezaba a aplicarse en el último valor de la ventana, no en el primero de la siguiente. La cuenta de paridad quedaba corrida.

El remedio está a la vista: `pair(value)` va **antes** de probar la ventana, y los dos comentarios explican por qué.

> **Axioma del arquitecto.** Cuando una decisión cambia las reglas, di con precisión desde qué dato rige.

## Escena 10: Eslabones 4 y 5, la trama

Cada trama empieza con la marca fija `1A CF FC 1D`. Le siguen 1 020 bytes. Juntos son 1 024.

```kotlin
package com.hj8mec.radio.sensors.meteor

import com.hj8mec.radio.sensors.lrpt.ReedSolomon255

/**
 * Channel access data units: the marker 1A CF FC 1D
 * followed by 1020 bytes that are pseudo-randomized and
 * hold four interleaved Reed-Solomon (255,223)
 * codewords.
 */
object Cadu {
  const val ASM = 0x1ACFFC1D
  const val ASM_BITS = 32
  const val BODY_BYTES = 1020
  const val BITS = ASM_BITS + BODY_BYTES * 8
  const val INTERLEAVE = 4
  // 892
  const val DATA_BYTES = ReedSolomon255.K * INTERLEAVE

  /**
   * CCSDS pseudo-random sequence, h(x) = x^8 + x^7 +
   * x^5 + x^3 + 1, all ones at the start. It repeats
   * every 255 bytes.
   */
  val PN: ByteArray = ByteArray(255).also { out ->
    var state = 0xFF
    for (i in out.indices) {
      var value = 0
      repeat(8) {
        value = (value shl 1) or (state and 1)
        val feedback = (
          (state shr 7) xor (state shr 5) xor (
            state shr 3
          ) xor state
        ) and 1
        state = (state shr 1) or (feedback shl 7)
      }
      out[i] = value.toByte()
    }
  }

  /**
   * XORs the sequence over [body] in place; applying it
   * twice gives the original back.
   */
  fun randomize(body: ByteArray) {
    for (i in body.indices) body[i] = (
      body[i].toInt() xor PN[i % PN.size].toInt()
    ).toByte()
  }

  class Decoded(
    val data: ByteArray, val correctedBytes: Int
  )

  /**
   * Removes the randomization and corrects the four
   * codewords. Null if any of them is beyond repair.
   */
  fun decode(body: ByteArray): Decoded? {
    require(body.size == BODY_BYTES)
    val clear = body.copyOf()
    randomize(clear)
    val data = ByteArray(DATA_BYTES)
    val word = ByteArray(ReedSolomon255.N)
    var corrected = 0
    for (lane in 0 until INTERLEAVE) {
      for (i in 0 until ReedSolomon255.N) word[i] =
        clear[i * INTERLEAVE + lane]
      val result = ReedSolomon255.decode(word)
      if (result.correctedErrors < 0) return null
      corrected += result.correctedErrors
      for (i in 0 until ReedSolomon255.K) data[
        i * INTERLEAVE + lane
      ] = result.data[i]
    }
    return Decoded(data, corrected)
  }
}

/**
 * Finds frames in a decoded bit stream, at any bit
 * position. Once two markers are one frame apart it
 * keeps that rhythm (flywheel) through a few damaged
 * markers; Reed-Solomon has the final word.
 */
class CaduDeframer(
  private val onFrame: (ByteArray) -> Unit
) {
  private var shift = 0
  private val body = ByteArray(Cadu.BODY_BYTES)
  // -1 = hunting for the marker
  private var bitsInBody = -1
  // >= 0 while reading the marker expected right after
  // a frame
  private var markerBits = -1
  private var misses = 0

  var locked: Boolean = false
    private set

  fun reset() {
    shift = 0
    bitsInBody = -1
    markerBits = -1
    misses = 0
    locked = false
  }

  fun push(bit: Int) {
    shift = (shift shl 1) or bit
    if (bitsInBody >= 0) {
      val index = bitsInBody ushr 3
      body[index] =
        ((body[index].toInt() shl 1) or bit).toByte()
      if (++bitsInBody == Cadu.BODY_BYTES * 8) {
        onFrame(body.copyOf())
        bitsInBody = -1
        markerBits = 0
      }
    } else if (markerBits >= 0) {
      if (++markerBits == Cadu.ASM_BITS) {
        markerBits = -1
        if (
          Integer.bitCount(
            shift xor Cadu.ASM
          ) <= FLYWHEEL_ERRORS
        ) {
          locked = true
          misses = 0
          bitsInBody = 0
        } else if (locked && ++misses <= MAX_MISSES) {
          bitsInBody = 0
        } else {
          locked = false
          misses = 0
        }
      }
    } else if (
      Integer.bitCount(
        shift xor Cadu.ASM
      ) <= HUNT_ERRORS
    ) {
      bitsInBody = 0
    }
  }

  private companion object {
    const val HUNT_ERRORS = 2
    const val FLYWHEEL_ERRORS = 7
    const val MAX_MISSES = 4
  }
}
```

### La marca, bit a bit

`CaduDeframer` guarda los últimos 32 bits en un registro `shift` que se desplaza con cada bit nuevo. La marca se encuentra **empiece donde empiece**. El defecto de la frontera de bytes desaparece por construcción.

La comparación admite errores: `bitCount(shift xor ASM)` cuenta los bits distintos.

- **Cazando**, se toleran 2. Hay que ser exigente para no confundir ruido con una marca.
- **Donde se espera la siguiente**, se toleran 7. Allí hay una razón previa para creer.
- Si ya estaba enganchado, aguanta hasta 4 marcas seguidas malas sin perder el ritmo.

Eso último es un **volante de inercia**: una vez en marcha, sigue girando aunque falte un empujón. La palabra final no la tiene la marca, sino Reed-Solomon.

> **Nota del arquitecto.** El alias antiguo nació de vaciar una lista que se creía copiada. Aquí no hay listas que vaciar: el cuerpo es un arreglo fijo y se entrega con `copyOf()`, una copia de verdad.

### Quitar el disfraz

La trama viaja **aleatorizada** para que no tenga largas rachas. Se le aplica un `XOR` con una secuencia conocida; repetirlo la devuelve a su forma.

Un polinomio, `x⁸ + x⁷ + x⁵ + x³ + 1`, define una **recurrencia**: cada bit nuevo se obtiene de los anteriores.

```text
a[n+8] = a[n+7] + a[n+5] + a[n+3] + a[n]
(sumas módulo 2, o sea XOR)
```

Partiendo de ocho unos, produce `FF 48 0E C0 9A 0D 70 BC`, que es la secuencia publicada.

—En la tabla `PN` —señaló Teseo—, el bit 0 del registro es el más **antiguo** y las tomas son `7, 5, 3, 0`.

—Justo la recurrencia. El programa antiguo tomaba posiciones reflejadas y producía otra secuencia. Habría bastado una prueba de una línea. Ahora existe, y es la primera del archivo de pruebas.

> **Axioma del arquitecto.** Cuando existe un valor publicado, escribe la prueba contra él antes que cualquier otra cosa.

## Escena 11: Reed-Solomon

Estas son las matemáticas más bellas de la ciudad.

Reed-Solomon añade a 223 bytes de datos otros **32 de paridad**. Con ellos puede corregir hasta **16 bytes** erróneos en cualquier posición, sea cual sea el daño dentro de cada byte.

### Un cuerpo de 256 elementos

—Para que esto funcione hace falta sumar, restar, multiplicar y **dividir** bytes sin salirse de los 256 valores. La aritmética corriente no sirve.

Un **cuerpo de Galois** `GF(256)` lo consigue:

- cada byte representa un polinomio de grado menor que 8;
- **sumar** es `XOR`, y restar es lo mismo;
- **multiplicar** es multiplicar polinomios y tomar el resto al dividir por un polinomio fijo, aquí `0x187`.

Como hay un elemento cuyas potencias recorren todos los demás, se preparan dos tablas, de potencias y de **logaritmos**. Multiplicar se convierte en sumar logaritmos, como en una regla de cálculo.

```text
a × b = tabla_exp[(log a + log b) mod 255]
```

CCSDS usa un elemento base particular, `β = α¹¹`, y unas raíces que empiezan en la 112.

```kotlin
package com.hj8mec.radio.sensors.lrpt

/**
 * CCSDS Reed-Solomon (255,223) decoder over GF(256):
 * field polynomial x^8+x^7+x^2+x+1 (0x187), code
 * generator built from the primitive element β = α^11
 * (itself a full-order primitive element of GF(256),
 * since gcd(11,255)=1), with 32 parity symbols at
 * consecutive roots β^112..β^143 — the specific,
 * non-"textbook" convention CCSDS telemetry uses.
 * Systematic layout: 223 data bytes followed by 32
 * parity bytes. Corrects up to 16 byte errors per
 * block.
 *
 * Implemented in the "conventional" (non dual-basis) GF
 * representation — CCSDS also defines an alternate
 * dual-basis bit mapping for historical hardware
 * reasons; if real captures never manage to correct any
 * errors despite an otherwise-locked bitstream, that
 * bit-basis mismatch is the first place to look.
 */
object ReedSolomon255 {
  const val N = 255
  const val K = 223
  const val PARITY = N - K // 32
  private const val FIELD_POLY = 0x187
  // first consecutive root exponent
  private const val ROOT_BASE = 112

  private val alphaExp = IntArray(256)
  private val alphaLog = IntArray(256)
  // period 255, index 255 mirrors index 0 for
  // convenience
  private val betaExp = IntArray(256)
  private val betaLog = IntArray(256)

  init {
    var x = 1
    for (i in 0 until 255) {
      alphaExp[i] = x
      alphaLog[x] = i
      x = x shl 1
      if (x and 0x100 != 0) x = x xor FIELD_POLY
    }
    alphaExp[255] = alphaExp[0]

    for (i in 0 until 255) {
      val v = alphaExp[(11 * i) % 255]
      betaExp[i] = v
      betaLog[v] = i
    }
    betaExp[255] = betaExp[0]
  }

  private fun gMul(a: Int, b: Int): Int {
    if (a == 0 || b == 0) return 0
    return betaExp[(betaLog[a] + betaLog[b]) % 255]
  }

  private fun gPow(base: Int, e: Int): Int {
    if (base == 0) return 0
    val ee = ((e % 255) + 255) % 255
    return betaExp[(betaLog[base] * ee) % 255]
  }

  private fun gInv(a: Int): Int =
    betaExp[(255 - betaLog[a]) % 255]

  /**
   * Decode result: [data] is the 223-byte payload
   * (corrected in place from the input when possible);
   * [correctedErrors] is how many byte errors were
   * fixed, or -1 if the block was uncorrectable (more
   * errors than the code can handle).
   */
  data class Result(
    val data: ByteArray, val correctedErrors: Int
  )

  private val generator: IntArray by lazy {
    // g(x) = product_{j=ROOT_BASE}^{ROOT_BASE+PARITY-1}
    // (x - beta^j), low-degree-first, g[PARITY] = 1
    // (monic).
    var g = intArrayOf(1)
    for (j in 0 until PARITY) {
      val root = betaExp[ROOT_BASE + j]
      val next = IntArray(g.size + 1)
      for (i in g.indices) {
        next[i] = next[i] xor gMul(g[i], root)
        next[i + 1] = next[i + 1] xor g[i]
      }
      g = next
    }
    g
  }

  /**
   * Encodes [data] (223 bytes) into a systematic
   * 255-byte codeword (data followed by 32 parity
   * bytes) — not used by the live receive chain (which
   * only ever decodes), but lets this codec validate
   * itself end-to-end without a real capture.
   */
  fun encode(data: ByteArray): ByteArray {
    require(data.size == K)
    // Same "index 0 = highest degree" convention
    // decode() uses: data[i] is the coefficient of
    // x^(N-1-i); parity occupies degrees 0..PARITY-1.
    val remBuf = IntArray(N)
    for (i in 0 until K) remBuf[N - 1 - i] =
      data[i].toInt() and 0xFF
    for (i in N - 1 downTo PARITY) {
      val coef = remBuf[i]
      if (coef == 0) continue
      for (t in generator.indices) {
        val idx = i - PARITY + t
        remBuf[idx] =
          remBuf[idx] xor gMul(generator[t], coef)
      }
    }
    val out = ByteArray(N)
    for (i in 0 until K) out[i] = data[i]
    for (i in 0 until PARITY) out[K + i] =
      remBuf[PARITY - 1 - i].toByte()
    return out
  }

  fun decode(block: ByteArray): Result {
    require(block.size == N)
    val r = IntArray(N) { block[it].toInt() and 0xFF }

    // Syndromes S_j = R(beta^(ROOT_BASE+j)), j =
    // 0..PARITY-1, Horner's method.
    val syn = IntArray(PARITY)
    var allZero = true
    for (j in 0 until PARITY) {
      val root = betaExp[ROOT_BASE + j]
      var acc = 0
      for (i in 0 until N) acc =
        gMul(acc, root) xor r[i]
      syn[j] = acc
      if (acc != 0) allZero = false
    }
    if (allZero) return Result(
      block.copyOfRange(0, K), 0
    )

    // Berlekamp-Massey to find the error locator
    // polynomial.
    var lambda = intArrayOf(1)
    var prevLambda = intArrayOf(1)
    var l = 0
    var m = 1
    var b = 1
    for (n in 0 until PARITY) {
      var delta = syn[n]
      for (i in 1..l) delta =
        delta xor gMul(lambda[i], syn[n - i])
      if (delta == 0) {
        m++
      } else if (2 * l <= n) {
        val t = lambda.copyOf()
        val scale = gMul(delta, gInv(b))
        lambda = polyAdd(
          lambda, polyScaleShift(prevLambda, scale, m)
        )
        l = n + 1 - l
        prevLambda = t
        b = delta
        m = 1
      } else {
        val scale = gMul(delta, gInv(b))
        lambda = polyAdd(
          lambda, polyScaleShift(prevLambda, scale, m)
        )
        m++
      }
    }

    // Chien search: roots of lambda are
    // beta^(-position); position i in 0..N-1.
    val errorPositions = ArrayList<Int>()
    for (i in 0 until N) {
      val x = gInv(betaExp[i]) // beta^(-i)
      var acc = 0
      for (t in lambda.indices) acc =
        acc xor gMul(lambda[t], gPow(x, t))
      if (acc == 0) errorPositions.add(N - 1 - i)
    }
    if (
      errorPositions.isEmpty() ||
        errorPositions.size != (lambda.size - 1) ||
        errorPositions.size > PARITY / 2
    ) {
      return Result(block.copyOfRange(0, K), -1)
    }

    // Forney algorithm: error evaluator omega(x) =
    // [S(x)*lambda(x)] mod x^PARITY, then magnitude at
    // position i = omega(Xi^-1) / lambda'(Xi^-1).
    val omega = polyMulModXk(syn, lambda, PARITY)
    var errors = 0
    for (pos in errorPositions) {
      val i = N - 1 - pos
      val xi = betaExp[i]
      val xiInv = gInv(xi)

      var omegaVal = 0
      for (t in omega.indices) omegaVal =
        omegaVal xor gMul(omega[t], gPow(xiInv, t))

      var lambdaDerivVal = 0
      var t = 1
      while (t < lambda.size) {
        lambdaDerivVal = lambdaDerivVal xor gMul(
          lambda[t], gPow(xiInv, t - 1)
        )
        t += 2
      }
      if (lambdaDerivVal == 0) return Result(
        block.copyOfRange(0, K), -1
      )

      // The plain Omega/Lambda' ratio only gives the
      // right magnitude when the code's first root is
      // beta^0 (or beta^1). Ours starts at
      // beta^ROOT_BASE, so Forney's formula needs the
      // extra Xl^(1-ROOT_BASE) scale factor (GF(2^m)
      // negation is a no-op, so no separate sign to
      // track).
      val scale = gPow(xi, 1 - ROOT_BASE)
      val magnitude = gMul(
        gMul(omegaVal, gInv(lambdaDerivVal)), scale
      )
      if (pos < N) {
        r[pos] = r[pos] xor magnitude
        errors++
      }
    }

    // With more than 16 errors the steps above can
    // still produce an answer: accept it only if it is
    // a codeword.
    for (j in 0 until PARITY) {
      val root = betaExp[ROOT_BASE + j]
      var acc = 0
      for (i in 0 until N) acc =
        gMul(acc, root) xor r[i]
      if (acc != 0) return Result(
        block.copyOfRange(0, K), -1
      )
    }

    val out = ByteArray(K) { r[it].toByte() }
    return Result(out, errors)
  }

  // --- GF(2) polynomial helpers over this field,
  // coefficients index 0 = lowest degree ---

  private fun polyAdd(
    a: IntArray, b: IntArray
  ): IntArray {
    val n = maxOf(a.size, b.size)
    val out = IntArray(n)
    for (i in 0 until n) {
      val av = if (i < a.size) a[i] else 0
      val bv = if (i < b.size) b[i] else 0
      out[i] = av xor bv
    }
    return out
  }

  /** Returns scale * x^shift * poly. */
  private fun polyScaleShift(
    poly: IntArray, scale: Int, shift: Int
  ): IntArray {
    val out = IntArray(poly.size + shift)
    for (i in poly.indices) out[i + shift] =
      gMul(poly[i], scale)
    return out
  }

  /**
   * (a * b) truncated to the lowest [k] coefficients
   * (i.e. mod x^k).
   */
  private fun polyMulModXk(
    a: IntArray, b: IntArray, k: Int
  ): IntArray {
    val out = IntArray(k)
    for (i in a.indices) {
      if (i >= k) break
      for (j in b.indices) {
        val d = i + j
        if (d >= k) break
        out[d] = out[d] xor gMul(a[i], b[j])
      }
    }
    return out
  }
}
```

### Los cuatro actos de la corrección

1. **Síndromes.** Se evalúa el mensaje recibido en las 32 raíces del código. Una palabra correcta da cero en todas. Si todos son cero, no hay nada que hacer. Se usa el método de **Horner**, que evalúa un polinomio con una multiplicación y una suma por coeficiente.
2. **Berlekamp-Massey.** A partir de los síndromes construye el **polinomio localizador**, cuyas raíces señalan **dónde** están los errores. Crece paso a paso y solo cuando la predicción falla.
3. **Búsqueda de Chien.** Prueba las 255 posiciones para hallar esas raíces. Si el número de raíces no coincide con el grado, o pasa de 16, hay demasiados errores.
4. **Forney.** Calcula **cuánto** vale cada error. El comentario explica un factor extra necesario porque las raíces no empiezan en cero.

### El quinto acto: dudar del resultado

—Con más de 16 errores —advirtió la doctora—, los cuatro actos pueden terminar con una respuesta de aspecto perfecto y equivocada.

—¿Cómo se sabe?

—Una palabra del código tiene todos sus síndromes a cero. Compruébalo **después** de corregir.

Es el bloque que precede a `val out`. Se añadió en la versión 2.1.0, junto con el límite de 16 en el acto tercero. Si la «corrección» no produce una palabra del código, se devuelve `−1`. **No** se entregan datos inventados como buenos: la primera Ley, escrita en aritmética.

> **Nota del arquitecto.** Esto no hace imposible una falsa corrección: con daños enormes, el resultado podría caer en **otra** palabra válida. La hace mucho menos probable.

El comentario conserva una duda declarada: CCSDS define también otra representación, llamada **base dual**. Si un día hay marca y nunca se corrige nada, ese es un lugar donde mirar.

—Una pregunta —dijo Teseo—. Las pruebas codifican con el codificador de esta misma clase. Es la trampa del Viterbi.

—Lo es en parte. Hay un testigo pequeño y externo: el polinomio generador de CCSDS es **simétrico**, se lee igual en los dos sentidos. Una prueba lo exige. Con otra raíz inicial, esa simetría desaparecería.

—Eso comprueba las raíces, no la disposición de los bytes.

—Exacto. Lo que no comprueba sigue pendiente de una trama real.

### Entrelazado

La trama contiene **cuatro** bloques Reed-Solomon **entrelazados**: los bytes van 1, 2, 3, 4, 1, 2, 3, 4... Una ráfaga de 64 bytes erróneos se reparte en 16 por bloque, justo lo que cada uno puede reparar.

`Cadu.decode` deshace el aleatorizado y el reparto. Si **uno** de los cuatro bloques no se puede reparar, la trama entera se descarta.

## Escena 12: Eslabones 6, 7 y 8, de la trama a la fotografía

Los 892 bytes que quedan tienen cuatro partes.

```text
6  cabecera de la trama (con un contador)
2  zona de inserción
2  puntero al primer paquete nuevo
882  datos: trozos de paquetes
```

La cadena antigua suponía otra distribución: se saltaba la zona de inserción, así que leía el puntero donde no estaba.

```kotlin
package com.hj8mec.radio.sensors.meteor

/**
 * A CCSDS space packet: [payload] is everything after
 * the 6-byte primary header.
 */
class SpacePacket(
  val apid: Int,
  val sequence: Int,
  val payload: ByteArray
)

/**
 * Rebuilds space packets from the 892 data bytes of
 * consecutive frames: VCDU primary header (6), insert
 * zone (2), M_PDU header (2) and 882 bytes of packet
 * data. The M_PDU header says where the first packet
 * that starts in this frame is; that is how the parser
 * gets back in step after lost frames.
 */
class VcduParser(
  private val onPacket: (SpacePacket) -> Unit
) {
  private val pending = ByteArray(65_542)
  private var length = 0
  private var inStep = false
  private var lastCounter = -1

  /**
   * Frames that never arrived, according to the 24-bit
   * frame counter.
   */
  var missedFrames = 0
    private set

  fun push(frame: ByteArray) {
    require(frame.size == Cadu.DATA_BYTES)
    val version = (frame[0].toInt() and 0xFF) ushr 6
    val channel = frame[1].toInt() and 0x3F
    if (
      version != 1 || channel == 0 ||
        channel == FILL_CHANNEL
    ) return
    val counter = (
      (frame[2].toInt() and 0xFF) shl 16
    ) or ((frame[3].toInt() and 0xFF) shl 8) or (
      frame[4].toInt() and 0xFF
    )
    if (lastCounter >= 0) {
      val gap = (counter - lastCounter - 1) and 0xFFFFFF
      if (gap != 0) {
        if (gap < 100_000) missedFrames += gap
        inStep = false
        length = 0
      }
    }
    lastCounter = counter

    val pointer = (
      (frame[8].toInt() and 0x07) shl 8
    ) or (frame[9].toInt() and 0xFF)
    if (pointer == NO_HEADER) {
      if (inStep) append(frame, DATA_START, ZONE)
      return
    }
    if (pointer >= ZONE) {
      inStep = false
      length = 0
      return
    }
    if (inStep && pointer > 0) append(
      frame, DATA_START, pointer
    )
    length = 0
    inStep = true
    append(frame, DATA_START + pointer, ZONE - pointer)
  }

  private fun append(
    source: ByteArray, from: Int, count: Int
  ) {
    var offset = from
    var left = count
    while (left > 0) {
      val wanted =
        if (length < HEADER) HEADER else packetSize()
      val take = minOf(left, wanted - length)
      System.arraycopy(
        source, offset, pending, length, take
      )
      length += take
      offset += take
      left -= take
      if (length >= HEADER && length == packetSize()) {
        val apid = (
          (pending[0].toInt() and 0x07) shl 8
        ) or (pending[1].toInt() and 0xFF)
        val sequence = (
          (pending[2].toInt() and 0x3F) shl 8
        ) or (pending[3].toInt() and 0xFF)
        onPacket(
          SpacePacket(
            apid,
            sequence,
            pending.copyOfRange(HEADER, length)
          )
        )
        length = 0
      }
    }
  }

  private fun packetSize(): Int =
    HEADER + (
      ((pending[4].toInt() and 0xFF) shl 8) or (
        pending[5].toInt() and 0xFF
      )
    ) + 1

  private companion object {
    const val HEADER = 6
    const val DATA_START = 10
    const val ZONE = 882
    const val NO_HEADER = 0x7FF
    const val FILL_CHANNEL = 63
  }
}
```

### El puntero, en cada trama

Los paquetes pueden empezar en una trama y terminar en la siguiente. El programa antiguo usaba el puntero solo la **primera** vez. Este lo usa **siempre**, y además vigila el contador de 24 bits.

—Si el contador salta, falta alguna trama —dedujo Teseo—. El paquete a medias ya no se puede completar.

—Se tira, y el puntero de la trama que llega dice dónde volver a empezar.

`append` reconstruye cada paquete en dos fases: primero junta los 6 bytes de cabecera, aunque lleguen partidos; con ellos conoce la longitud y junta el resto.

### No son archivos JPEG

—La cadena antigua buscaba la marca de comienzo de un JPEG y entregaba los bytes al teléfono. En la primera lectura escribimos que esa era la afirmación menos comprobada.

—¿Qué viaja en realidad?

—La **compresión** de JPEG sin el **archivo** JPEG. Cada paquete trae 14 bloques de 8 × 8 puntos, con las tablas de Huffman estándar y una tabla de cuantificación ajustada por un número de calidad. No hay cabeceras. El receptor reconstruye los bloques por su cuenta.

```kotlin
package com.hj8mec.radio.sensors.meteor

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.roundToInt
import kotlin.math.sqrt

/**
 * The JPEG-like coding of the MSU-MR imager: 8x8 blocks
 * with the standard JPEG luminance Huffman tables and
 * quantization table. There are no JPEG file headers on
 * the air.
 */
object MsuMrCodec {
  /**
   * Natural (row, column) index of each coefficient in
   * transmission (zigzag) order.
   */
  val ZIGZAG = intArrayOf(
    0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4,
      5,
    12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7,
      14, 21, 28,
    35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30,
      37, 44, 51,
    58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47,
      55, 62, 63
  )

  private val QUANT = intArrayOf(
    16, 11, 10, 16, 24, 40, 51, 61,
    12, 12, 14, 19, 26, 58, 60, 55,
    14, 13, 16, 24, 40, 57, 69, 56,
    14, 17, 22, 29, 51, 87, 80, 62,
    18, 22, 37, 56, 68, 109, 103, 77,
    24, 35, 55, 64, 81, 104, 113, 92,
    49, 64, 78, 87, 103, 121, 120, 101,
    72, 92, 95, 98, 112, 100, 103, 99
  )

  /**
   * Number of codes of each length 1..16, then the
   * symbols in code order.
   */
  val DC_COUNTS = intArrayOf(
    0, 1, 5, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0
  )
  val DC_SYMBOLS = IntArray(12) { it }
  val AC_COUNTS = intArrayOf(
    0, 2, 1, 3, 3, 2, 4, 3, 5, 5, 4, 4, 0, 0, 1, 125
  )
  val AC_SYMBOLS: IntArray = (
    "01 02 03 00 04 11 05 12 21 31 41 06 13 51 61 " +
      "07 22 71 14 32 81 91 A1 08 23 42 B1 C1 15 52 " +
      "D1 F0 " +
      "24 33 62 72 82 09 0A 16 17 18 19 1A 25 26 " +
        "27 28 29 2A 34 35 36 37 38 39 3A 43 44 45 " +
        "46 47 48 49 " +
      "4A 53 54 55 56 57 58 59 5A 63 64 65 66 67 " +
        "68 69 6A 73 74 75 76 77 78 79 7A 83 84 85 " +
        "86 87 88 89 " +
      "8A 92 93 94 95 96 97 98 99 9A A2 A3 A4 A5 " +
        "A6 A7 A8 A9 AA B2 B3 B4 B5 B6 B7 B8 B9 BA " +
        "C2 C3 C4 C5 " +
      "C6 C7 C8 C9 CA D2 D3 D4 D5 D6 D7 D8 D9 DA " +
        "E1 E2 E3 E4 E5 E6 E7 E8 E9 EA F1 F2 F3 F4 " +
        "F5 F6 F7 F8 " +
      "F9 FA"
    ).split(" ").map { it.toInt(16) }.toIntArray()

  private class Huffman(
    counts: IntArray, private val symbols: IntArray
  ) {
    private val first = IntArray(17)
    private val number = IntArray(17)
    private val index = IntArray(17)

    init {
      var code = 0
      var position = 0
      for (length in 1..16) {
        first[length] = code
        number[length] = counts[length - 1]
        index[length] = position
        position += counts[length - 1]
        code = (code + counts[length - 1]) shl 1
      }
    }

    /**
     * Next symbol, or -1 if the bits run out or match
     * no code.
     */
    fun read(bits: Bits): Int {
      var code = 0
      for (length in 1..16) {
        val bit = bits.next()
        if (bit < 0) return -1
        code = (code shl 1) or bit
        val offset = code - first[length]
        if (
          offset >= 0 && offset < number[length]
        ) return symbols[index[length] + offset]
      }
      return -1
    }
  }

  private class Bits(
    private val data: ByteArray,
    private var position: Int
  ) {
    private val end = data.size * 8
    fun next(): Int {
      if (position >= end) return -1
      val bit = (
        data[position ushr 3].toInt() ushr (
          7 - (position and 7)
        )
      ) and 1
      position++
      return bit
    }

    /**
     * [size] bits as a JPEG signed magnitude value, or
     * null if they run out.
     */
    fun value(size: Int): Int? {
      if (size == 0) return 0
      var v = 0
      repeat(size) {
        val bit = next()
        if (bit < 0) return null
        v = (v shl 1) or bit
      }
      return if (v < (1 shl (size - 1))) v - (
        1 shl size
      ) + 1 else v
    }
  }

  private val dcTable = Huffman(DC_COUNTS, DC_SYMBOLS)
  private val acTable = Huffman(AC_COUNTS, AC_SYMBOLS)

  fun quantTable(quality: Int): IntArray {
    val ratio = if (
      quality in 1..49
    ) 5000 / quality else (
      200 - 2 * quality
    ).coerceAtLeast(0)
    return IntArray(64) {
      maxOf(1, (QUANT[it] * ratio / 50 + 1) / 2)
    }
  }

  private val basis = Array(8) { x ->
    DoubleArray(8) { u ->
      (if (u == 0) sqrt(0.5) else 1.0) * cos(
        (2 * x + 1) * u * PI / 16.0
      ) / 2.0
    }
  }

  private fun inverseDct(
    coefficients: DoubleArray,
    out: ByteArray,
    outOffset: Int,
    stride: Int
  ) {
    val temp = DoubleArray(64)
    for (v in 0 until 8) {
      for (x in 0 until 8) {
        var sum = 0.0
        for (u in 0 until 8) sum +=
          basis[x][u] * coefficients[v * 8 + u]
        temp[v * 8 + x] = sum
      }
    }
    for (y in 0 until 8) {
      for (x in 0 until 8) {
        var sum = 0.0
        for (v in 0 until 8) sum +=
          basis[y][v] * temp[v * 8 + x]
        out[outOffset + y * stride + x] = (sum + 128.0)
          .roundToInt().coerceIn(0, 255).toByte()
      }
    }
  }

  const val MCUS_PER_SEGMENT = 14
  const val SEGMENT_WIDTH = MCUS_PER_SEGMENT * 8

  /**
   * Decodes the 14 blocks that follow the segment
   * header into [pixels] (112 x 8). Returns how many
   * blocks came out; the rest stay black.
   */
  fun decodeBlocks(
    data: ByteArray,
    from: Int,
    quality: Int,
    pixels: ByteArray
  ): Int {
    val bits = Bits(data, from * 8)
    val quant = quantTable(quality)
    val zigzag = IntArray(64)
    val coefficients = DoubleArray(64)
    var dc = 0
    for (block in 0 until MCUS_PER_SEGMENT) {
      zigzag.fill(0)
      val category = dcTable.read(bits)
      if (category < 0) return block
      dc += bits.value(category) ?: return block
      zigzag[0] = dc
      var k = 1
      while (k < 64) {
        val symbol = acTable.read(bits)
        if (symbol < 0) return block
        if (symbol == 0) break // end of block
        val run = symbol ushr 4
        val size = symbol and 0x0F
        k += run
        // sixteen zeros
        if (size == 0) { k++; continue }
        if (k > 63) return block
        zigzag[k] = bits.value(size) ?: return block
        k++
      }
      for (i in 0 until 64) coefficients[ZIGZAG[i]] =
        (zigzag[i] * quant[ZIGZAG[i]]).toDouble()
      inverseDct(
        coefficients, pixels, block * 8, SEGMENT_WIDTH
      )
    }
    return MCUS_PER_SEGMENT
  }
}

/** A picture as ARGB pixels, ready for a bitmap. */
class MeteorPicture(
  val width: Int, val height: Int, val argb: IntArray
)

/**
 * Places the image segments of APIDs 64..69. Each
 * packet carries 14 blocks of a 196-block (1568 px)
 * line that is 8 rows tall; lost packets leave black
 * gaps in their place. One counter numbers all packets:
 * 43 per line (3 channels x 14 + 1 telemetry packet).
 * Safe to read from another thread.
 */
class MsuMrImage {
  private val channels =
    HashMap<Int, HashMap<Int, ByteArray>>()
  private var referenceStart = 0L
  private var hasReference = false
  private var lastSequence = 0L
  private var minLine = 0
  private var maxLine = 0

  var segments = 0
    private set

  /**
   * Bumped with every new segment, so a screen knows
   * when to redraw.
   */
  @Volatile
  var revision = 0
    private set

  val apids: List<Int> @Synchronized get() =
    channels.keys.sorted()
  val lines: Int @Synchronized get() =
    if (segments == 0) 0 else maxLine - minLine + 1

  @Synchronized
  fun add(packet: SpacePacket) {
    if (packet.apid !in FIRST_APID..LAST_APID) return
    val data = packet.payload
    // Time code (8), first block number, quantization
    // table, Huffman tables, quality header 0xFFF0 +
    // quality.
    if (data.size <= SEGMENT_HEADER) return
    val firstBlock = data[8].toInt() and 0xFF
    if (
      firstBlock % 14 != 0 ||
        firstBlock > BLOCKS_PER_LINE - 14
    ) return
    if (
      data[9].toInt() != 0 || data[10].toInt() != 0
    ) return
    if (
      (data[11].toInt() and 0xFF) != 0xFF ||
        (data[12].toInt() and 0xFF) != 0xF0
    ) return
    val quality = data[13].toInt() and 0xFF

    val pixels = ByteArray(MsuMrCodec.SEGMENT_WIDTH * 8)
    if (
      MsuMrCodec.decodeBlocks(
        data, SEGMENT_HEADER, quality, pixels
      ) == 0
    ) return

    val sequence = unwrap(packet.sequence)
    // Counter value of the packet that carries the
    // first block of this channel in this line.
    val start = sequence - firstBlock / 14
    if (!hasReference) {
      referenceStart = start
      hasReference = true
    }
    // The other channels of the same line start 14 or
    // 28 packets before or after the first one seen.
    val residue = Math
      .floorMod(
        start - referenceStart,
        PACKETS_PER_LINE.toLong()
      )
      .toInt()
    val slot = SLOT_OFFSETS.firstOrNull {
      Math.floorMod(it, PACKETS_PER_LINE) == residue
    }
      ?: return
    val line = (
      (start - referenceStart - slot) / PACKETS_PER_LINE
    ).toInt()
    if (line !in -MAX_LINES..MAX_LINES) return
    if (segments == 0) {
      minLine = line; maxLine = line
    }
    minLine = minOf(minLine, line)
    maxLine = maxOf(maxLine, line)

    val strip = channels
      .getOrPut(packet.apid) { HashMap() }
      .getOrPut(line) { ByteArray(WIDTH * 8) }
    for (row in 0 until 8) {
      System.arraycopy(
        pixels,
        row * MsuMrCodec.SEGMENT_WIDTH,
        strip,
        row * WIDTH + firstBlock * 8,
        MsuMrCodec.SEGMENT_WIDTH
      )
    }
    segments++
    revision++
  }

  private fun unwrap(sequence: Int): Long {
    if (!hasReference) {
      lastSequence = sequence.toLong()
      return lastSequence
    }
    var delta = Math.floorMod(
      sequence - lastSequence, SEQUENCE_MODULUS.toLong()
    )
    if (delta > SEQUENCE_MODULUS / 2) delta -=
      SEQUENCE_MODULUS.toLong()
    lastSequence += delta
    return lastSequence
  }

  private fun gray(apid: Int): ByteArray? {
    val strips = channels[apid] ?: return null
    val out = ByteArray(WIDTH * 8 * lines)
    for ((line, strip) in strips) System.arraycopy(
      strip,
      0,
      out,
      (line - minLine) * WIDTH * 8,
      strip.size
    )
    return out
  }

  /**
   * One channel in grey. [flip] turns it 180 degrees
   * (south-to-north passes arrive upside down).
   */
  @Synchronized
  fun render(
    apid: Int, flip: Boolean = false
  ): MeteorPicture? {
    val plane = gray(apid) ?: return null
    return picture(plane.size, flip) { i ->
      val v = plane[i].toInt() and 0xFF
      -0x1000000 or (v shl 16) or (v shl 8) or v
    }
  }

  /**
   * Which channels the colour picture would use as red,
   * green and blue, or null if there are not enough.
   */
  @Synchronized
  fun colourChannels(): Triple<Int, Int, Int>? = when {
    channels.keys.containsAll(
      listOf(64, 65, 66)
    ) -> Triple(66, 65, 64)
    channels.keys.containsAll(listOf(64, 65)) -> Triple(
      65, 65, 64
    )
    else -> null
  }

  /**
   * False colour: channels 3-2-1 when channel 3 is on
   * the air, otherwise 2-2-1.
   */
  @Synchronized
  fun renderColour(
    flip: Boolean = false
  ): MeteorPicture? {
    val (r, g, b) = colourChannels() ?: return null
    val red = gray(r) ?: return null
    val green = gray(g) ?: return null
    val blue = gray(b) ?: return null
    return picture(red.size, flip) { i ->
      -0x1000000 or (
        (red[i].toInt() and 0xFF) shl 16
      ) or ((green[i].toInt() and 0xFF) shl 8) or (
        blue[i].toInt() and 0xFF
      )
    }
  }

  private inline fun picture(
    size: Int, flip: Boolean, pixel: (Int) -> Int
  ): MeteorPicture {
    val argb = IntArray(size)
    for (i in 0 until size) argb[
      if (flip) size - 1 - i else i
    ] = pixel(i)
    return MeteorPicture(WIDTH, size / WIDTH, argb)
  }

  companion object {
    const val WIDTH = 1568
    const val FIRST_APID = 64
    const val LAST_APID = 69
    private const val SEGMENT_HEADER = 14
    private const val BLOCKS_PER_LINE = 196
    private const val PACKETS_PER_LINE = 43
    private val SLOT_OFFSETS =
      intArrayOf(0, 14, 28, -14, -28)
    private const val SEQUENCE_MODULUS = 16_384
    private const val MAX_LINES = 2_000

    /** What each MSU-MR channel measures. */
    fun channelName(apid: Int): String = when (apid) {
      64 -> "Canal 1 · visible"
      65 -> "Canal 2 · rojo/infrarrojo cercano"
      66 -> "Canal 3 · infrarrojo cercano"
      67 -> "Canal 4 · infrarrojo medio"
      68 -> "Canal 5 · térmico"
      69 -> "Canal 6 · térmico"
      else -> "APID $apid"
    }
  }
}
```

### Del bit al punto

`decodeBlocks` repite el camino de SSDV, pero esta vez hasta el final:

1. Lee con **Huffman** la categoría del coeficiente DC y su diferencia. La suma al DC anterior; dentro de cada paquete se empieza en cero.
2. Lee los demás coeficientes como parejas de «cuántos ceros» y «qué valor».
3. Deshace el orden en **zigzag** y multiplica por la tabla de cuantificación.
4. Aplica la **transformada inversa del coseno**, primero por filas y luego por columnas. Hacerlo en dos pasadas cuesta 16 operaciones por punto en vez de 64.
5. Suma 128 y recorta entre 0 y 255.

Si los bits se acaban o no forman un código, devuelve cuántos bloques logró. Lo demás queda negro.

### Colocar cada tira

—Un paquete dice su **primer bloque**, de 0 a 182. No dice en qué **línea** va. ¿Cómo la averiguas?

La pista es el número de secuencia. Un solo contador numera todos los paquetes, y cada línea de imagen gasta 43: 14 de cada uno de los tres canales y 1 de telemetría.

```text
inicio = secuencia − primerBloque / 14
línea  = (inicio − referencia − hueco) / 43
hueco ∈ {0, 14, 28, −14, −28}
```

—`inicio` es el número que tendría el paquete del bloque cero de su canal —dijo Teseo—. Y el hueco dice si ese canal va antes o después del primero que vimos.

—¿Qué ganas calculando la posición en lugar de contar paquetes?

—Si se pierde un paquete, no se corre nada. Queda un hueco negro **en su sitio**.

El contador tiene 14 bits y da la vuelta en 16 384. `unwrap` lo convierte en un número que no vuelve atrás, eligiendo la diferencia más corta, positiva o negativa.

### Color falso

Los canales llegan en gris. Una imagen **en color falso** asigna tres canales a rojo, verde y azul. Si está el canal 3 se usan 3, 2 y 1; con solo dos, 2, 2 y 1. No son los colores que vería un ojo.

Cuando el satélite va hacia el norte, la imagen llega cabeza abajo, y `flip` la gira.

> **Nota del arquitecto.** Esta cadena trata el modo de 72 000 símbolos por segundo. El modo intercalado de 80 000 no está implementado.

### El archivo que se puede repetir

```kotlin
package com.hj8mec.radio.sensors.meteor

import java.io.File
import java.io.RandomAccessFile
import java.nio.ByteBuffer
import java.nio.ByteOrder

/**
 * Complex baseband as a WAV file: 16-bit, two channels
 * (I left, Q right). SDR programs, SatDump among them,
 * read it directly. The header is brought up to date
 * every few seconds, so a recording survives the app
 * being killed in the middle of a pass.
 */
class BasebandWriter(
  file: File, private val sampleRate: Int
) {
  private val raf = RandomAccessFile(file, "rw").apply {
    setLength(0)
    write(header(sampleRate, 0))
  }
  private var dataBytes = 0L
  private var unsaved = 0
  private var buffer = ByteBuffer.allocate(65_536)
    .order(ByteOrder.LITTLE_ENDIAN)

  val bytesWritten: Long get() = dataBytes

  fun write(
    i: DoubleArray, q: DoubleArray, length: Int
  ) {
    if (length <= 0) return
    if (buffer.capacity() < length * 4) buffer =
      ByteBuffer
      .allocate(length * 4)
      .order(ByteOrder.LITTLE_ENDIAN)
    buffer.clear()
    for (n in 0 until length) {
      buffer.putShort(toSample(i[n]))
      buffer.putShort(toSample(q[n]))
    }
    raf.write(buffer.array(), 0, length * 4)
    dataBytes += length * 4L
    unsaved += length
    if (unsaved >= sampleRate * 3) saveHeader()
  }

  fun close() {
    runCatching { saveHeader() }
    runCatching { raf.close() }
  }

  private fun saveHeader() {
    unsaved = 0
    val end = raf.filePointer
    raf.seek(0)
    raf.write(header(sampleRate, dataBytes))
    raf.seek(end)
  }

  private fun toSample(v: Double): Short = (v * 32767)
    .toInt().coerceIn(-32768, 32767).toShort()

  private fun header(
    rate: Int, bytes: Long
  ): ByteArray {
    val h = ByteBuffer.allocate(HEADER_BYTES)
      .order(ByteOrder.LITTLE_ENDIAN)
    h.put("RIFF".toByteArray())
      .putInt((36 + bytes).toInt())
      .put("WAVE".toByteArray())
    h.put("fmt ".toByteArray()).putInt(16).putShort(1)
      .putShort(2).putInt(rate).putInt(rate * 4)
    h.putShort(4).putShort(16)
    h.put("data".toByteArray()).putInt(bytes.toInt())
    return h.array()
  }

  internal companion object {
    const val HEADER_BYTES = 44
  }
}

object BasebandFile {
  /**
   * Runs a recording made by [BasebandWriter] through a
   * fresh receiver. [onProgress] gets the fraction done
   * and the receiver, a few times per second of
   * recording; return false to stop.
   */
  fun decode(
    file: File,
    onProgress: (Double, LrptReceiver) -> Boolean = {
      _, _ ->
      true
    }
  ): LrptReceiver {
    RandomAccessFile(file, "r").use { raf ->
      val header =
        ByteArray(BasebandWriter.HEADER_BYTES)
      raf.readFully(header)
      val h = ByteBuffer.wrap(header)
        .order(ByteOrder.LITTLE_ENDIAN)
      require(String(header, 0, 4) == "RIFF" &&
        String(header, 36, 4) == "data" &&
        h.getShort(22).toInt() == 2 &&
          h.getShort(34).toInt() == 16) {
        "No es una grabación I/Q de esta app (WAV " +
          "de 16 bits, dos canales)"
      }
      val rate = h.getInt(24)
      require(rate >= 144_000) {
        "Frecuencia de muestreo insuficiente: $rate"
      }
      val receiver = LrptReceiver(rate.toDouble())
      // The file size rules: after a crash the header
      // may be a few seconds behind.
      val total =
        raf.length() - BasebandWriter.HEADER_BYTES
      val bytes = ByteArray(32_768)
      val i = DoubleArray(bytes.size / 4)
      val q = DoubleArray(bytes.size / 4)
      var done = 0L
      var blocks = 0
      while (done < total) {
        val read = raf.read(
          bytes,
          0,
          minOf(
            bytes.size.toLong(), total - done
          ).toInt()
        )
        if (read <= 0) break
        val samples = read / 4
        if (samples == 0) break
        val view = ByteBuffer
          .wrap(bytes, 0, samples * 4)
          .order(ByteOrder.LITTLE_ENDIAN)
        for (n in 0 until samples) {
          i[n] = view.short / 32767.0
          q[n] = view.short / 32767.0
        }
        if (read % 4 != 0) raf.seek(
          raf.filePointer - read % 4
        )
        receiver.process(i, q, samples)
        done += samples * 4L
        if (
          ++blocks % 32 == 0 &&
            !onProgress(
              done.toDouble() / total, receiver
            )
        ) break
      }
      receiver.finish()
      onProgress(1.0, receiver)
      return receiver
    }
  }
}
```

`BasebandWriter` guarda el I/Q del canal como un WAV de 16 bits y dos pistas, que otros programas de radio, SatDump entre ellos, pueden abrir. Reescribe la cabecera cada tres segundos: si la aplicación muere a mitad de pasada, la grabación sigue sirviendo. Y `decode` no se fía de esa cabecera para saber la longitud, sino del tamaño del archivo.

—La Tercera Ley.

—Y una herramienta de trabajo. La misma grabación se puede decodificar otra vez con una versión mejor del programa.

## Escena 13: El veredicto

—Ahora la pregunta de siempre —dijo la doctora—. ¿Cómo sabes que funciona?

Teseo no quiso repetir el error.

—Con testigos que no compartan nuestras suposiciones. Y, donde no los haya, diciendo cuáles faltan.

### Primer testigo: los valores publicados

- La secuencia del aleatorizador, contra `FF 48 0E C0 9A 0D 70 BC`.
- El codificador convolucional, contra los 64 bits de la marca codificada.
- Las raíces de Reed-Solomon, contra la simetría del generador.

### Segundo testigo: un satélite de mentira

Las pruebas contienen un **transmisor sintético**: fabrica la imagen, la comprime, arma paquetes y tramas, calcula la paridad, aleatoriza, hace las diferencias, codifica y modula en OQPSK. Después añade ruido y errores de frecuencia y de reloj, y la prueba exige que la **imagen** salga bien.

Estos son resultados obtenidos al ejecutar las pruebas. Cada imagen de prueba tiene 168 segmentos.

- Con 15 dB: 168 de 168.
- Con 8 dB, 450 Hz de desvío y 40 partes por millón de error de reloj: 168 de 168. La prueba exige al menos 160.
- En la prueba de sensibilidad, con 600 Hz y 10 partes por millón: 168 de 168 en cada nivel probado, de 7 hasta 3 dB.
- Con −3 300 Hz de desvío: 168 de 168.
- Con distintos giros de fase y con el espectro invertido: 168 de 168.
- Desde bytes de 8 bits a 960 000 muestras por segundo, pasando por el filtro de canal: 168 de 168.
- Con 4 segundos de desvanecimiento total en una señal más larga: la recepción vuelve sola. Salen 324 de 672 segmentos, y las 16 líneas quedan en su sitio.
- Con ruido solo: ninguna trama y ningún segmento.

La cifra de decibelios es la relación **Es/N0** de la simulación: la energía de cada símbolo frente a la densidad de ruido. No la compares sin más con el número que muestra la pantalla, que es una medida distinta, sacada de las decisiones. Con ruido puro, la pantalla marca unos 2,4 dB, no cero.

### Lo que ese testigo no sabe

—Es impresionante —dijo Teseo.

—¿Quién escribió el transmisor?

Teseo cerró los ojos.

—Quien escribió el receptor.

—Está en un archivo separado y no usa las funciones de recepción para modular. Pero comparte el codificador convolucional, el Reed-Solomon, las tablas de Huffman y, sobre todo, **la misma idea** de cómo es la señal. Si la idea está mal, los dos se equivocarán juntos.

—Los valores publicados protegen tres puntos.

—Tres. La distribución de la trama, el orden de los canales, la cabecera de cada paquete de imagen y las diferencias se apoyan en la documentación y en otros decodificadores. Ninguna grabación real las ha confirmado aquí. Y el canal simulado no tiene los desvanecimientos, las interferencias ni los defectos de un receptor de verdad.

El veredicto quedó así.

- **Cadena antigua:** no podía producir imagen. Retirada.
- **Cadena nueva con señal simulada:** produce la imagen.
- **Cadena nueva con un satélite real:** **sin comprobar**.
- **Pantalla en un teléfono y carga del procesador:** sin comprobar.

—¿No es decepcionante terminar así?

—Es exacto. La pantalla lo dice también, y pide dejar la grabación activada. Si el primer pase real falla, habrá un archivo con el que averiguar en qué eslabón.

> **Axioma del arquitecto.** «Funciona en simulación» es una frase completa. Quitarle las dos últimas palabras es empezar a mentir.

### Cómo se verá el fallo, si lo hay

Las etapas sirven de mapa:

- No pasa de **buscando la señal**: antena, ganancia, frecuencia o filtro.
- **Señal presente** pero sin código: demodulador, o un convenio de parejas no previsto.
- **Código encontrado** sin tramas: diferencias, marca, aleatorizador o Reed-Solomon.
- **Tramas buenas** sin imagen, o imagen rota: paquetes, cabeceras o canales.

## Lo aprendido

### Señales e imágenes

- SSTV codifica el brillo en la altura de un tono.
- JPEG encadena bloques por Huffman y por diferencias; SSDV corta la cadena en cada paquete.
- OQPSK retrasa la rama Q medio símbolo.
- El filtro adaptado con fases fraccionarias interpola y filtra a la vez.
- Viterbi es programación dinámica sobre 64 estados, y mejor con decisiones blandas.
- La codificación diferencial se deshace en el orden inverso al que se aplicó.
- Reed-Solomon corrige 16 bytes de cada 255, y conviene comprobar su respuesta.
- El número de secuencia permite colocar cada tira aunque falten otras.

### Método

- Medir tramos falla cuando dos símbolos iguales son contiguos.
- Redondear en cada paso acumula deriva.
- Asignar una lista no la copia.
- Los valores publicados son testigos independientes.
- Una prueba de ida y vuelta con tu propio codificador no demuestra compatibilidad con el mundo. Ni siquiera cuando pasa con ruido.
- «Estas piezas tienen pruebas» no significa «estas piezas están bien».
- Un simulador comprueba que el receptor cumple tu idea de la señal, no que tu idea sea cierta.

## Ejercicios para la próxima guardia

1. Escribe los ocho tonos VIS del modo PD120, cuyo código es 95. ¿Cuántos tramos de bit vería el decodificador actual?
2. ¿Cuántas muestras se pierden por pareja de líneas de PD120 a 48 000 con el mismo `toInt()`?
3. Escribe al revés los siete bits de `0x4F`. ¿Qué número obtienes? ¿Por qué una prueba de ida y vuelta no distingue los dos?
4. Con la recurrencia y ocho unos iniciales, calcula `a[8]` y `a[9]`.
5. Una ráfaga daña 80 bytes seguidos de una trama entrelazada en 4. ¿Se puede reparar?
6. Con NRZ-M y valor inicial 0, ¿qué se envía para los datos `1 1 0 1`? Invierte todo lo enviado y decodifica desde 0. ¿Qué bits cambian?

## Respuestas

1. 95 en 7 bits, menos significativo primero: `1111101`; paridad 0. Tonos: 1100, 1100, 1100, 1100, 1100, 1300, 1100, 1300. Vería cuatro tramos: 150, 30, 30 y 30 ms.
2. Sincronismo: 1059,84 → 1059. Barridos: 5836,8 → 5836. Se pierden 0,84 + 4 × 0,8 = 4,04 muestras.
3. `1001111` al revés es `1111001`, o sea `0x79`. Porque codificador y decodificador usan el mismo número, sea cual sea, y forman un código coherente.
4. `a[8]` = 1+1+1+1 = 0. `a[9]` = `a[8]`+`a[6]`+`a[4]`+`a[1]` = 0+1+1+1 = 1.
5. No: tocan 20 bytes a cada bloque, y cada uno repara 16.
6. Se envía `1 0 0 1`. Invertido es `0 1 1 0`, que decodifica como `0 1 0 1`. Cambia solo el primero.

## En el próximo capítulo

—Los casos abiertos —dijo la doctora— enseñan algo más. El día del primer pase real, o el día en que alguien repare la cabecera SSTV, ¿con qué lo comprobará?

—Con una grabación real.

—Si alguien la guardó, si sabe de qué satélite era, a qué hora, con qué ganancia y con qué versión del programa. Eso no es suerte. Es un diseño.

Abrió el archivo más largo del módulo común, después del de la telegrafía: más de mil líneas.

—**Capítulo 12: La memoria honrada**.

---

[← Anterior](10-bits-que-prueban-su-inocencia.md) · [Índice](README.md) · [Siguiente →](12-la-memoria-honrada.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
