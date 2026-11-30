[← Anterior](08-nucleo-paquetes.md) · [Índice](../README.md) · [Siguiente →](10-nucleo-las-imagenes-de-meteor-m.md)

# Códice, tomo IX. Núcleo: imágenes SSTV y SSDV

Aviso: según el capítulo 11, SSTV no reconoce hoy una cabecera estándar. El código se muestra tal como está.

## SstvMode.kt

Capítulo 11. Los modos admitidos.

Ruta: `core/…/radio/sensors/sstv/SstvMode.kt`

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

## SstvDecoder.kt

Capítulo 11. El director de SSTV.

Ruta: `core/…/radio/sensors/sstv/SstvDecoder.kt`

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

## SstvToneDemodulator.kt

Capítulo 11. De audio a frecuencia.

Ruta: `core/…/radio/sensors/sstv/SstvToneDemodulator.kt`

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

## SstvVisDecoder.kt

Capítulo 11. La cabecera VIS. Tiene defectos confirmados.

Ruta: `core/…/radio/sensors/sstv/SstvVisDecoder.kt`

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

## SstvImageDecoder.kt

Capítulo 11. De frecuencia a píxeles.

Ruta: `core/…/radio/sensors/sstv/SstvImageDecoder.kt`

### SstvImageDecoder.kt, parte 1 de 2

```kotlin
package com.hj8mec.radio.sensors.sstv

import kotlin.math.roundToInt

/**
 * Decodes SSTV scan-lines from a stream of
 * instantaneous-frequency estimates (see
 * [SstvToneDemodulator]) once [SstvVisDecoder] has
 * identified the mode, straight from the mode's
 * published timing table (see [SstvMode]): 1500 Hz =
 * black, 2300 Hz = white, YCbCr chroma shared between
 * adjacent lines (4:2:0).
 *
 * This free-runs off the VIS-decode instant rather than
 * re-detecting every line's sync pulse — simple, and
 * matches how the classic SSTV converters worked ("the
 * line speed describes the free-run speed, but in
 * reality it can be deviated up to ±5%", per the mode
 * spec). A long transmission can accumulate a little
 * slant from clock drift between transmitter and
 * receiver; that is an SSTV limitation, not specific to
 * this decoder.
 */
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

  /**
   * Feeds [count] frequency samples from [freqHz];
   * returns true once the image is complete.
   */
  fun process(
    freqHz: DoubleArray, count: Int
  ): Boolean {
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

### SstvImageDecoder.kt, parte 2 de 2

```kotlin
  private fun kindFor(segIndex: Int): Kind =
    when (mode) {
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

  private fun composeRobotRow() {
    for (x in 0 until widthPx) {
      pixels[currentRow * widthPx + x] =
        yuvToRgb(yRow[x], lastCb[x / 2], lastCr[x / 2])
    }
    currentRow++
    robotUseCr = !robotUseCr
    if (currentRow >= heightPx) isComplete = true
  }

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

  private fun valueFromFreq(freqHz: Double): Int =
    (((freqHz - 1500.0) / 800.0) * 255.0).roundToInt()
      .coerceIn(0, 255)

  /**
   * [u] = B-Y (Cb-like), [v] = R-Y (Cr-like), both
   * 0..255 with 128 = zero difference.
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

  /** Fraction of the image received so far, 0..1. */
  val progress: Float get() =
    currentRow.toFloat() / heightPx
}
```

## Doppler.kt

Capítulo 1. La fórmula del Doppler.

Ruta: `core/…/radio/sensors/sstv/Doppler.kt`

```kotlin
package com.hj8mec.radio.sensors.sstv

/**
 * Doppler-shift math for a satellite pass, from
 * predict4java's range-rate output.
 */
object Doppler {

  private const val SPEED_OF_LIGHT_M_S = 299_792_458.0

  /**
   * Frequency shift in Hz for a signal nominally at
   * [freqHz] given a line-of-sight speed of
   * [rangeRateKmSec] (predict4java convention: positive
   * = receding, negative = approaching). A receding
   * satellite's signal arrives *lower* than
   * transmitted, so the shift is negative in that case
   * — add this to the nominal frequency to get where
   * the signal actually is.
   */
  fun shiftHz(
    freqHz: Double, rangeRateKmSec: Double
  ): Double =
    -freqHz * (
      rangeRateKmSec * 1000.0
    ) / SPEED_OF_LIGHT_M_S
}
```

## Ssdv.kt

Capítulo 11. Imágenes por paquetes.

Ruta: `core/…/radio/sensors/ssdv/Ssdv.kt`

### Ssdv.kt, parte 1 de 4

```kotlin
package com.hj8mec.radio.sensors.ssdv

import java.io.ByteArrayOutputStream
import java.util.TreeMap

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

object Ssdv {
  const val PACKET_SIZE = 256
  // including the (unsent) 0x55 sync slot
  private const val HEADER = 15
  // 205
  private const val PAYLOAD_NORMAL =
    PACKET_SIZE - HEADER - 4 - 32
  // 237
  private const val PAYLOAD_NOFEC =
    PACKET_SIZE - HEADER - 4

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

  /**
   * Parses one candidate packet: [raw] holds 255 bytes
   * starting at the 0x66/0x67 type byte (the 0x55 sync
   * is not sent).
   */
  fun parse(raw: ByteArray, start: Int): SsdvPacket? {
    if (start + PACKET_SIZE - 1 > raw.size) return null
    val pkt = ByteArray(PACKET_SIZE)
    pkt[0] = 0x55
    System.arraycopy(
      raw, start, pkt, 1, PACKET_SIZE - 1
    )
    val type = when (pkt[1].toInt() and 0xFF) {
      0x66 -> 0; 0x67 -> 1; else -> return null
    }
    val payloadSize =
      if (type == 0) PAYLOAD_NORMAL else PAYLOAD_NOFEC
    val crcLen = HEADER + payloadSize - 1
    val at = 1 + crcLen
    val stored = (
      (pkt[at].toLong() and 0xFF) shl 24
    ) or ((pkt[at + 1].toLong() and 0xFF) shl 16) or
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

### Ssdv.kt, parte 2 de 4

```kotlin
  /**
   * Finds every CRC-valid SSDV packet in a decoded
   * radio frame (AX.25 header, KISS framing etc. are
   * skipped by scanning).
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

  // ------------ tables (JPEG baseline standard, ITU
  // T.81 Annex K)

  private val APP0 = intArrayOf(
    0x4A, 0x46, 0x49, 0x46, 0x00, 0x01, 0x01, 0x01,
    0x00, 0x48, 0x00, 0x48, 0x00, 0x00
  )
  private val SOS = intArrayOf(
    0x03, 0x01, 0x00, 0x02, 0x11, 0x03, 0x11, 0x00,
    0x3F, 0x00
  )
  private val DQT_SCALES =
    intArrayOf(5000, 357, 172, 116, 100, 58, 28, 0)

  private val STD_DQT0 = intArrayOf(
    0x00, 0x10, 0x0C, 0x0C, 0x0E, 0x0C, 0x0A, 0x10,
      0x0E, 0x0E, 0x0E, 0x12, 0x12, 0x10, 0x14, 0x18,
    0x28, 0x1A, 0x18, 0x16, 0x16, 0x18, 0x32, 0x24,
      0x26, 0x1E, 0x28, 0x3A, 0x34, 0x3E, 0x3C, 0x3A,
    0x34, 0x38, 0x38, 0x40, 0x48, 0x5C, 0x4E, 0x40,
      0x44, 0x58, 0x46, 0x38, 0x38, 0x50, 0x6E, 0x52,
    0x58, 0x60, 0x62, 0x68, 0x68, 0x68, 0x3E, 0x4E,
      0x72, 0x7A, 0x70, 0x64, 0x78, 0x5C, 0x66, 0x68,
    0x64
  )
  private val STD_DQT1 =
    IntArray(65) { if (it == 0) 0x01 else 0x64 }.also {
    val head = intArrayOf(
      0x12, 0x12, 0x12, 0x16, 0x16, 0x16, 0x30, 0x1A,
      0x1A, 0x30, 0x64, 0x42, 0x38, 0x42
    )
    for (k in head.indices) it[1 + k] = head[k]
    it[15] = 0x64
  }
  private val STD_DHT00 = intArrayOf(
    0x00, 0x00, 0x01, 0x05, 0x01, 0x01, 0x01, 0x01,
      0x01, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06,
      0x07, 0x08, 0x09, 0x0A, 0x0B
  )
  private val STD_DHT01 = intArrayOf(
    0x01, 0x00, 0x03, 0x01, 0x01, 0x01, 0x01, 0x01,
      0x01, 0x01, 0x01, 0x01, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06,
      0x07, 0x08, 0x09, 0x0A, 0x0B
  )
  private val STD_DHT10 = intArrayOf(
    0x10, 0x00, 0x02, 0x01, 0x03, 0x03, 0x02, 0x04,
      0x03, 0x05, 0x05, 0x04, 0x04, 0x00, 0x00, 0x01,
    0x7D, 0x01, 0x02, 0x03, 0x00, 0x04, 0x11, 0x05,
      0x12, 0x21, 0x31, 0x41, 0x06, 0x13, 0x51, 0x61,
    0x07, 0x22, 0x71, 0x14, 0x32, 0x81, 0x91, 0xA1,
      0x08, 0x23, 0x42, 0xB1, 0xC1, 0x15, 0x52, 0xD1,
    0xF0, 0x24, 0x33, 0x62, 0x72, 0x82, 0x09, 0x0A,
      0x16, 0x17, 0x18, 0x19, 0x1A, 0x25, 0x26, 0x27,
    0x28, 0x29, 0x2A, 0x34, 0x35, 0x36, 0x37, 0x38,
      0x39, 0x3A, 0x43, 0x44, 0x45, 0x46, 0x47, 0x48,
    0x49, 0x4A, 0x53, 0x54, 0x55, 0x56, 0x57, 0x58,
      0x59, 0x5A, 0x63, 0x64, 0x65, 0x66, 0x67, 0x68,
    0x69, 0x6A, 0x73, 0x74, 0x75, 0x76, 0x77, 0x78,
      0x79, 0x7A, 0x83, 0x84, 0x85, 0x86, 0x87, 0x88,
    0x89, 0x8A, 0x92, 0x93, 0x94, 0x95, 0x96, 0x97,
      0x98, 0x99, 0x9A, 0xA2, 0xA3, 0xA4, 0xA5, 0xA6,
    0xA7, 0xA8, 0xA9, 0xAA, 0xB2, 0xB3, 0xB4, 0xB5,
      0xB6, 0xB7, 0xB8, 0xB9, 0xBA, 0xC2, 0xC3, 0xC4,
    0xC5, 0xC6, 0xC7, 0xC8, 0xC9, 0xCA, 0xD2, 0xD3,
      0xD4, 0xD5, 0xD6, 0xD7, 0xD8, 0xD9, 0xDA, 0xE1,
    0xE2, 0xE3, 0xE4, 0xE5, 0xE6, 0xE7, 0xE8, 0xE9,
      0xEA, 0xF1, 0xF2, 0xF3, 0xF4, 0xF5, 0xF6, 0xF7,
    0xF8, 0xF9, 0xFA
  )
  private val STD_DHT11 = intArrayOf(
    0x11, 0x00, 0x02, 0x01, 0x02, 0x04, 0x04, 0x03,
      0x04, 0x07, 0x05, 0x04, 0x04, 0x00, 0x01, 0x02,
    0x77, 0x00, 0x01, 0x02, 0x03, 0x11, 0x04, 0x05,
      0x21, 0x31, 0x06, 0x12, 0x41, 0x51, 0x07, 0x61,
    0x71, 0x13, 0x22, 0x32, 0x81, 0x08, 0x14, 0x42,
      0x91, 0xA1, 0xB1, 0xC1, 0x09, 0x23, 0x33, 0x52,
    0xF0, 0x15, 0x62, 0x72, 0xD1, 0x0A, 0x16, 0x24,
      0x34, 0xE1, 0x25, 0xF1, 0x17, 0x18, 0x19, 0x1A,
    0x26, 0x27, 0x28, 0x29, 0x2A, 0x35, 0x36, 0x37,
      0x38, 0x39, 0x3A, 0x43, 0x44, 0x45, 0x46, 0x47,
    0x48, 0x49, 0x4A, 0x53, 0x54, 0x55, 0x56, 0x57,
      0x58, 0x59, 0x5A, 0x63, 0x64, 0x65, 0x66, 0x67,
    0x68, 0x69, 0x6A, 0x73, 0x74, 0x75, 0x76, 0x77,
      0x78, 0x79, 0x7A, 0x82, 0x83, 0x84, 0x85, 0x86,
    0x87, 0x88, 0x89, 0x8A, 0x92, 0x93, 0x94, 0x95,
      0x96, 0x97, 0x98, 0x99, 0x9A, 0xA2, 0xA3, 0xA4,
    0xA5, 0xA6, 0xA7, 0xA8, 0xA9, 0xAA, 0xB2, 0xB3,
      0xB4, 0xB5, 0xB6, 0xB7, 0xB8, 0xB9, 0xBA, 0xC2,
    0xC3, 0xC4, 0xC5, 0xC6, 0xC7, 0xC8, 0xC9, 0xCA,
      0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7, 0xD8, 0xD9,
    0xDA, 0xE2, 0xE3, 0xE4, 0xE5, 0xE6, 0xE7, 0xE8,
      0xE9, 0xEA, 0xF2, 0xF3, 0xF4, 0xF5, 0xF6, 0xF7,
    0xF8, 0xF9, 0xFA
  )
```

### Ssdv.kt, parte 3 de 4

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

  // [ac][chroma]
  private val HUFF = arrayOf(
    arrayOf(Huffman(STD_DHT00), Huffman(STD_DHT01)),
    arrayOf(Huffman(STD_DHT10), Huffman(STD_DHT11))
  )

  /**
   * (length shl 16) or code of [symbol] in the standard
   * table (ac 0/1, chroma 0/1). For tests that build
   * packets.
   */
  internal fun huffCode(
    ac: Int, chroma: Int, symbol: Int
  ): Int =
    HUFF[ac][chroma].encode[symbol]
      ?: error("symbol $symbol not in table")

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

  private fun jpegInt(bits: Int, width: Int): Int {
    val b = (1 shl width) - 1
    return if (bits <= (b shr 1)) -(
      bits xor b
    ) else bits
  }

  // ------------ the transcoder

  private const val OK = 0
  private const val FEED_ME = 1
  private const val EOI = 2
  private const val ERROR = 3

  /**
   * Turns SSDV packet payloads (absolute DC at each
   * packet start) into a normal JPEG scan with
   * differential DC.
   */
  private class Transcoder(first: SsdvPacket) {
    val out = ByteArrayOutputStream(64 * 1024)
    private var outBits = 0
    private var outLen = 0
    private var stuff = false

    private val payloadSize = if (
      first.type == 0
    ) PAYLOAD_NORMAL else PAYLOAD_NOFEC
    private val ycparts = when (first.mcuMode and 3) {
      0 -> 4; 1, 2 -> 2; else -> 1
    }
    private val mcuCount = first.mcuCount

    var finished = false
      private set

    private var expected = 0
    private var work = 0L
    private var workLen = 0
    private var inInt = false
    private var needBits = 0
    private var mcuId = 0
    private var mcuPart = 0
    private var acPart = 0
    private var component = 0
    private var acRle = 0
    private val dc = IntArray(3)
    private var resetMcu = 0
    private var nextResetMcu = 0
    private var lookupSym = 0
    private var lookupLen = 0

    init { writeHeaders(first); stuff = true }

    // --- output
    private fun putBits(bits: Int, len: Int) {
      if (len == 0) return
      outBits = (outBits shl len) or (
        bits and ((1 shl len) - 1)
      )
      outLen += len
      while (outLen >= 8) {
        val b = (outBits ushr (outLen - 8)) and 0xFF
        out.write(b)
        outLen -= 8
        outBits = outBits and ((1 shl outLen) - 1)
        if (stuff && b == 0xFF) out.write(0)
      }
    }

    private fun sync() {
      if (outLen > 0) putBits(0xFF, 8 - outLen)
    }

    private fun marker(id: Int, data: IntArray?) {
      putBits(id, 16)
      if (data != null && data.isNotEmpty()) {
        putBits(data.size + 2, 16)
        for (d in data) putBits(d, 8)
      }
    }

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

    private fun emit(rle: Int, value: Int) {
      var width = 0
      var v = if (value < 0) -value else value
      while (v != 0) { width++; v = v shr 1 }
      var bits = value
      if (bits < 0) bits =
        (-bits) xor ((1 shl width) - 1)
      val code = HUFF[if (acPart > 0) 1 else 0][
        if (component > 0) 1 else 0
      ].encode[(rle shl 4) or (width and 0x0F)]
        ?: return
      putBits(code and 0xFFFF, code ushr 16)
      if (width != 0) putBits(bits, width)
    }

    // --- input
    private fun lookup(): Int {
      val tbl = HUFF[if (acPart > 0) 1 else 0][
        if (component > 0) 1 else 0
      ].decode
      for (len in 1..16) {
        if (workLen < len) return FEED_ME
        val code = (
          (work ushr (workLen - len)) and (
            (1L shl len) - 1
          )
        ).toInt()
        val s = tbl[(len shl 16) or code]
        if (s != null) {
          lookupSym = s; lookupLen = len; return OK
        }
      }
      return ERROR
    }

    private fun consume(n: Int) {
      workLen -= n
      work = work and ((1L shl workLen) - 1)
    }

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
              emit(0, 0 - dc[component]);
              dc[component] = 0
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
          (work ushr (workLen - needBits)).toInt(),
          needBits
        )
        if (acPart == 0) {
          if (firstOfPacket()) {
            emit(0, i - dc[component]);
            dc[component] = i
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

### Ssdv.kt, parte 4 de 4

```kotlin
    private fun emptyBlocksFrom(part: Int) {
      var m = part
      while (m < ycparts + 2) {
        mcuPart = m
        component =
          if (m < ycparts) 0 else m - ycparts + 1
        acPart = 0; emit(0, 0) // DC
        acPart = 1; emit(0, 0) // AC (EOB)
        m++
      }
      mcuPart = m
    }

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
          // the first MCU of a packet is byte aligned:
          // drop padding bits
          work = 0; workLen = 0
          // lost sync: wait for the next packet to
          // resynchronise
          if (mcuId != p.mcuId) return
        }
        work = (work shl 8) or (
          p.payload[i].toLong() and 0xFF
        )
        workLen += 8
        var r: Int
        do { r = process() } while (r == OK)
        if (r == EOI) { finished = true; return }
        if (r != FEED_ME) return
        i++
      }
      expected++
    }

    fun finish(): ByteArray {
      if (!finished && mcuId < mcuCount) fillGap(
        mcuCount
      )
      sync()
      stuff = false
      putBits(0xFFD9, 16)
      return out.toByteArray()
    }
  }
}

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

---

[← Anterior](08-nucleo-paquetes.md) · [Índice](../README.md) · [Siguiente →](10-nucleo-las-imagenes-de-meteor-m.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
