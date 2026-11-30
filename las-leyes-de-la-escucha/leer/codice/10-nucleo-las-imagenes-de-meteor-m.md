[← Anterior](09-nucleo-imagenes-sstv-y-ssdv.md) · [Índice](../README.md) · [Siguiente →](11-nucleo-la-memoria-honrada.md)

# Códice, tomo X. Núcleo: las imágenes de Meteor-M

De la banda base a la fotografía. Según el capítulo 11, la cadena da imagen con una señal simulada; todavía no se ha probado con un pase real.

## MeteorTuning.kt

Capítulo 7. Cómo se configura el receptor.

Ruta: `core/…/radio/sensors/meteor/MeteorTuning.kt`

```kotlin
package com.hj8mec.radio.sensors.meteor

/** How the dongle is set up to receive LRPT. */
object MeteorTuning {
  const val SDR_RATE = 960_000

  /**
   * The channel after decimating by six: 2.2 samples
   * per symbol.
   */
  const val CHANNEL_RATE = 160_000

  /**
   * The dongle is tuned this far above the signal, so
   * its centre spike stays out of the channel.
   */
  const val LO_OFFSET_HZ = 200_000.0

  const val FILTER_CUTOFF_HZ = 70_000.0
  const val FILTER_TAPS = 63
}
```

## MeteorCapture.kt

Capítulo 7. La recepción en vivo, con sus dos hilos.

Ruta: `core/…/radio/sensors/meteor/MeteorCapture.kt`

### MeteorCapture.kt, parte 1 de 2

```kotlin
package com.hj8mec.radio.sensors.meteor

import com.hj8mec.radio.sensors.FFT
import com.hj8mec.radio.sensors.demod.ChannelFilter
import com.hj8mec.radio.sensors.rtlsdr.RtlSdrDevice
import java.io.File
import java.util.concurrent.ArrayBlockingQueue
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicLong
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.log10

/**
 * Live Meteor-M reception. One thread only empties the
 * USB transfers; another one filters the channel,
 * records it and decodes it, so that nothing the screen
 * does can cost samples. [device] must already be open;
 * [stop] closes it.
 */
class MeteorCapture(
  private val device: RtlSdrDevice,
  private val frequencyHz: Long,
  private val gainTenthDb: Int,
  private val recordTo: File?
) {
  val receiver =
    LrptReceiver(MeteorTuning.CHANNEL_RATE.toDouble())

  private val filter = ChannelFilter(
    inputRateHz = MeteorTuning.SDR_RATE, outputRateHz =
      MeteorTuning.CHANNEL_RATE,
    cutoffHz = MeteorTuning
      .FILTER_CUTOFF_HZ, tuneOffsetHz =
        -MeteorTuning.LO_OFFSET_HZ,
    taps = MeteorTuning.FILTER_TAPS
  )

  @Volatile private var running = false
  private val queue =
    ArrayBlockingQueue<ByteArray>(QUEUE_BLOCKS)
  private val dropped = AtomicLong(0)
  private var usbThread: Thread? = null
  private var dspThread: Thread? = null
  @Volatile private var writer: BasebandWriter? = null

  /**
   * Blocks lost because the phone could not keep up.
   * Any of them leaves a gap in the picture.
   */
  val droppedBlocks: Long get() = dropped.get()

  @Volatile var recordedBytes = 0L
    private set

  /**
   * Why recording stopped while reception went on
   * (usually a full memory).
   */
  @Volatile var recordingError: String? = null
    private set

  /**
   * True once the dongle stops delivering samples on
   * its own (unplugged, USB error).
   */
  @Volatile var streamLost = false
    private set

  /**
   * Power in dB across the 160 kHz channel, lowest
   * frequency first. The signal is about 110 kHz wide.
   */
  @Volatile var spectrum = FloatArray(0)
    private set

  private val spectrumPower = DoubleArray(SPECTRUM_BINS)
  private var spectrumBlocks = 0

  fun start() {
    check(!running)
    device.setSampleRate(MeteorTuning.SDR_RATE)
    device.setCenterFrequency(
      frequencyHz + MeteorTuning.LO_OFFSET_HZ.toLong()
    )
    device.setAgcMode(false)
    device.setGain(true, gainTenthDb)
    writer = recordTo?.let { file ->
      try {
        BasebandWriter(file, MeteorTuning.CHANNEL_RATE)
      } catch (e: Exception) {
        recordingError =
          e.message ?: "no se pudo crear el archivo"
        null
      }
    }
    running = true

    usbThread = Thread({
      runCatching {
        device.streamBlocks(
          chunkSize = BLOCK_BYTES, running = { running }
        ) { block ->
          if (!queue.offer(block)) {
            queue.poll()
            dropped.incrementAndGet()
            queue.offer(block)
          }
        }
      }
      if (running) streamLost = true
    }, "meteor-usb").apply {
      priority = Thread.MAX_PRIORITY; start()
    }

    dspThread = Thread({
      while (running || queue.isNotEmpty()) {
        val block = try {
          queue.poll(200, TimeUnit.MILLISECONDS)
        } catch (_: InterruptedException) { null }
        if (block != null) handle(block) else if (
          !running
        ) break
      }
      receiver.finish()
      writer?.close()
      writer = null
    }, "meteor-dsp").apply {
      priority = Thread.NORM_PRIORITY + 1; start()
    }
  }
```

### MeteorCapture.kt, parte 2 de 2

```kotlin
  private fun handle(bytes: ByteArray) {
    val block = filter.process(bytes)
    writer?.let { w ->
      try {
        w.write(block.i, block.q, block.length)
        recordedBytes = w.bytesWritten
      } catch (e: Exception) {
        recordingError =
          e.message ?: "error al escribir"
        w.close()
        writer = null
      }
    }
    receiver.process(block.i, block.q, block.length)
    updateSpectrum(block.i, block.q, block.length)
  }

  private fun updateSpectrum(
    i: DoubleArray, q: DoubleArray, length: Int
  ) {
    if (length < SPECTRUM_BINS) return
    val re = DoubleArray(SPECTRUM_BINS) {
      i[it] * (
        0.5 - 0.5 * cos(2 * PI * it / SPECTRUM_BINS)
      )
    }
    val im = DoubleArray(SPECTRUM_BINS) {
      q[it] * (
        0.5 - 0.5 * cos(2 * PI * it / SPECTRUM_BINS)
      )
    }
    FFT.transform(re, im)
    for (k in 0 until SPECTRUM_BINS) spectrumPower[k] +=
      re[k] * re[k] + im[k] * im[k]
    if (++spectrumBlocks < SPECTRUM_AVERAGE) return
    spectrum = FloatArray(SPECTRUM_BINS) {
      val k = (it + SPECTRUM_BINS / 2) % SPECTRUM_BINS
      (
        10 * log10(
          spectrumPower[k] / spectrumBlocks + 1e-12
        )
      ).toFloat()
    }
    spectrumPower.fill(0.0)
    spectrumBlocks = 0
  }

  /**
   * Where the signal should be relative to
   * [frequencyHz], from the orbit: [shiftHz] now,
   * changing by [rateHzPerSec]. What is left over
   * (dongle error) is corrected by the demodulator.
   */
  fun setDoppler(
    shiftHz: Double, rateHzPerSec: Double
  ) {
    filter.setTuneOffset(
      -MeteorTuning.LO_OFFSET_HZ + shiftHz, rateHzPerSec
    )
  }

  /**
   * Stops, finishes the recording and closes the
   * dongle. Safe to call twice.
   */
  fun stop() {
    if (!running) return
    running = false
    usbThread?.interrupt()
    runCatching { usbThread?.join(1500) }
    runCatching { dspThread?.join(6000) }
    usbThread = null
    dspThread = null
    device.close()
  }

  companion object {
    private const val BLOCK_BYTES = 32_768 // 17 ms
    // 4 s of margin
    private const val QUEUE_BLOCKS = 240
    private const val SPECTRUM_BINS = 256
    private const val SPECTRUM_AVERAGE = 24

    /** Size of a recording per minute. */
    const val BYTES_PER_MINUTE =
      MeteorTuning.CHANNEL_RATE * 4L * 60
  }
}
```

## BasebandFile.kt

Capítulo 11. Grabar el I/Q y volver a decodificarlo.

Ruta: `core/…/radio/sensors/meteor/BasebandFile.kt`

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

## LrptReceiver.kt

Capítulo 11. Une los eslabones.

Ruta: `core/…/radio/sensors/meteor/LrptReceiver.kt`

### LrptReceiver.kt, parte 1 de 2

```kotlin
package com.hj8mec.radio.sensors.meteor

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

/**
 * Meteor-M N2-3 / N2-4 LRPT at 72 ksym/s, from complex
 * baseband to pictures: OQPSK demodulator → soft
 * Viterbi → differential decoding (applied to the
 * decoded bits) → frame sync → derandomizer and
 * Reed-Solomon → space packets → MSU-MR image strips.
 *
 * The demodulator cannot know which half symbol starts
 * a code pair nor which way round the carrier locked,
 * so while no good frames arrive the four possibilities
 * are tried against the code and the best one is kept.
 * The 80 ksym/s interleaved mode is not supported.
 *
 * Feed it from a single thread; [status] and [image]
 * may be read from any other.
 */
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

  private val window = IntArray(TEST_PAIRS * 2 + 2)
  private var windowFill = 0

  // -1 = no hypothesis chosen yet
  private var offset = -1
  private var negate = false
  private var skip = 0
  private var held = 0
  private var holding = false
  private var softSinceGoodFrame = Long.MAX_VALUE / 2

  private var framesGood = 0
  private var framesBad = 0
  private var correctedBytes = 0L
  private var packets = 0
  private var codeErrorRate: Double? = null

  @Volatile
  var status = LrptStatus()
    private set

  /**
   * Copy of the last constellation points, as (I, Q)
   * pairs.
   */
  fun constellation(): FloatArray =
    demodulator.constellation.copyOf()

  fun process(
    i: DoubleArray, q: DoubleArray, length: Int
  ) {
    demodulator.process(i, q, length)
    publish()
  }

  /**
   * Decodes what the Viterbi decoder is still holding.
   * Call once at the end of a recording.
   */
  fun finish() {
    if (offset >= 0) viterbi.flush(decodedBit)
    publish()
  }

  private val synced: Boolean get() =
    softSinceGoodFrame < GOOD_FRAME_MEMORY

  private fun onSoft(value: Int) {
    if (
      softSinceGoodFrame < Long.MAX_VALUE / 2
    ) softSinceGoodFrame++
    demodulator.decoding = synced

    pair(value)

    // Tested after pairing: a new choice applies from
    // the first value of the next window.
    window[windowFill++] = value
    if (windowFill == window.size) {
      if (!synced) chooseHypothesis()
      windowFill = 0
    }
  }
```

### LrptReceiver.kt, parte 2 de 2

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
      // The window holds an even number of values, so
      // the next one has the parity of its first.
      skip = bestOffset
      holding = false
      viterbi.reset()
      deframer.reset()
    }
  }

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

  private fun publish() {
    val rate = codeErrorRate
    val stage = when {
      synced -> LrptStage.IMAGE
      deframer.locked ||
        (
          rate != null && rate <= CODE_THRESHOLD
        ) -> LrptStage.FRAMES
      demodulator.snrDb > SIGNAL_SNR_DB -> LrptStage
        .CODE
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

  private companion object {
    const val TEST_PAIRS = 2_048
    const val CODE_THRESHOLD = 0.095
    const val SIGNAL_SNR_DB = 4.0

    /**
     * Half symbols (144 000 per second) without a good
     * frame before searching again: three frames and a
     * bit.
     */
    const val GOOD_FRAME_MEMORY = 60_000L
  }
}
```

## OqpskDemodulator.kt

Capítulo 11. Frecuencia, reloj, portadora y filtro adaptado. Su diseño sigue el de meteor_demod (licencia MIT).

Ruta: `core/…/radio/sensors/meteor/OqpskDemodulator.kt`

### OqpskDemodulator.kt, parte 1 de 3

```kotlin
// The demodulator design follows meteor_demod
// (https://github.com/dbdexter-dev/meteor_demod), MIT
// licence, Copyright (c) 2021 dbdexter-dev. See
// NOTICE.md.

package com.hj8mec.radio.sensors.meteor

import com.hj8mec.radio.sensors.FFT
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.floor
import kotlin.math.log10
import kotlin.math.sin
import kotlin.math.sqrt
import kotlin.math.tanh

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

/**
 * Offset QPSK demodulator for complex baseband (as many
 * samples per symbol as the caller has, two or more):
 * root raised cosine matched filter evaluated at the
 * exact sampling instants, gain control, Gardner timing
 * recovery and a decision-directed carrier loop.
 *
 * [onSoft] receives one value per half symbol: the I
 * decision, then half a symbol later the Q decision,
 * and so on. Positive means 1. Which of the two the
 * transmitter calls I, and any quarter turns of the
 * carrier, are for the decoder to find out.
 */
class OqpskDemodulator(
  val sampleRate: Double,
  private val symbolRate: Double = SYMBOL_RATE,
  private val onSoft: (Int) -> Unit
) {
  private val samplesPerSymbol = sampleRate / symbolRate
  private val halfSymbol = samplesPerSymbol / 2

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
```

### OqpskDemodulator.kt, parte 2 de 3

```kotlin
  private val ringI = DoubleArray(RING)
  private val ringQ = DoubleArray(RING)
  private var count = 0L
  private var nextInstant = reach.toDouble()
  private var periodError = 0.0
  private var onIInstant = true

  private var level = 0.0
  private var phase = 0.0
  private var frequency = 0.0 // radians per half symbol

  private var previousI = 0.0 // I at the last I instant
  private var previousQ = 0.0 // Q at the last Q instant
  // I seen at the last Q instant
  private var middleI = 0.0
  // Q seen at the last I instant
  private var middleQ = 0.0

  private var meanAbs = 0.0
  private var meanSquare = 0.0
  private var phaseErrorPower = 1.0

  private val estimator =
    OqpskFrequencyEstimator(sampleRate, symbolRate)

  /**
   * Set while the decoder is getting good frames: the
   * loop narrows and is left alone.
   */
  var decoding = false

  /**
   * The last sampling pairs as (I, Q), about unit
   * amplitude, for a constellation plot.
   */
  val constellation =
    FloatArray(CONSTELLATION_POINTS * 2)
  private var constellationPosition = 0

  private val gain = DoubleArray(1)

  init {
    var energy = 0.0
    for (v in filter[0]) energy += v * v
    gain[0] = 1.0 / sqrt(energy)
  }

  /** Carrier offset being corrected, in Hz. */
  val carrierHz: Double get() =
    frequency * 2 * symbolRate / (2 * PI)

  /**
   * Signal to noise of the symbol decisions, in dB.
   * Pure noise reads about 2.4 dB; reception starts to
   * work around 6 dB.
   */
  val snrDb: Double
    get() {
      val variance = meanSquare - meanAbs * meanAbs
      return if (variance <= 1e-12) 0.0 else 10 * log10(
        meanAbs * meanAbs / variance
      )
    }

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
    ) squared else level + LEVEL_POLE * (
      squared - level
    )
    val scale =
      if (level > 1e-20) sqrt(2.0 / level) else 0.0

    val c = cos(phase)
    val s = sin(phase)
    val yi = ((sumI * c + sumQ * s) * scale).coerceIn(
      -4.0, 4.0
    )
    val yq = ((sumQ * c - sumI * s) * scale).coerceIn(
      -4.0, 4.0
    )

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

### OqpskDemodulator.kt, parte 3 de 3

```kotlin
  private fun decide(value: Double) {
    meanAbs += SNR_POLE * (abs(value) - meanAbs)
    meanSquare +=
      SNR_POLE * (value * value - meanSquare)
    onSoft(
      (value * SOFT_SCALE).toInt().coerceIn(-127, 127)
    )
  }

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
    val denominator = 1 + 2 * damping * bandwidth +
      bandwidth * bandwidth
    val alpha = 4 * damping * bandwidth / denominator
    val beta = 4 * bandwidth * bandwidth / denominator
    phase += alpha * error
    frequency = (frequency + beta * error / 2).coerceIn(
      -MAX_FREQUENCY, MAX_FREQUENCY
    )
  }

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

  companion object {
    const val SYMBOL_RATE = 72_000.0
    const val CONSTELLATION_POINTS = 256
    private const val ROLL_OFF = 0.5
    private const val SPAN_SYMBOLS = 4
    private const val PHASES = 64
    private const val RING = 256
    private const val RING_MASK = (RING - 1).toLong()
    private const val LEVEL_POLE = 0.0005
    private const val SNR_POLE = 0.0002
    private const val SOFT_SCALE = 64.0
    private const val TIMING_PROPORTIONAL = 0.006
    private const val TIMING_INTEGRAL = 0.000004
    private const val MAX_PERIOD_ERROR = 0.002
    private const val SEARCH_BANDWIDTH = 0.006
    private const val TRACKING_BANDWIDTH = 0.003
    private const val MAX_FREQUENCY = 0.35
    private const val ESTIMATE_CONFIDENCE = 4.0
    private const val ESTIMATE_TOLERANCE_HZ = 250.0
  }
}
```

## SoftViterbi.kt

Capítulo 11. Código convolucional con decisiones blandas.

Ruta: `core/…/radio/sensors/meteor/SoftViterbi.kt`

### SoftViterbi.kt, parte 1 de 2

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
```

### SoftViterbi.kt, parte 2 de 2

```kotlin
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

## CcsdsFrames.kt

Capítulo 11. La marca, el aleatorizado y las tramas.

Ruta: `core/…/radio/sensors/meteor/CcsdsFrames.kt`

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

## ReedSolomon255.kt

Capítulo 11. Corrección Reed-Solomon.

Ruta: `core/…/radio/sensors/lrpt/ReedSolomon255.kt`

### ReedSolomon255.kt, parte 1 de 2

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
```

### ReedSolomon255.kt, parte 2 de 2

```kotlin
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

## VcduParser.kt

Capítulo 11. De las tramas a los paquetes.

Ruta: `core/…/radio/sensors/meteor/VcduParser.kt`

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

## MsuMr.kt

Capítulo 11. De los paquetes a la imagen.

Ruta: `core/…/radio/sensors/meteor/MsuMr.kt`

### MsuMr.kt, parte 1 de 4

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
```

### MsuMr.kt, parte 2 de 4

```kotlin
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
```

### MsuMr.kt, parte 3 de 4

```kotlin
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
```

### MsuMr.kt, parte 4 de 4

```kotlin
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

---

[← Anterior](09-nucleo-imagenes-sstv-y-ssdv.md) · [Índice](../README.md) · [Siguiente →](11-nucleo-la-memoria-honrada.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
