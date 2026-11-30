[← Anterior](07-nucleo-telegrafia.md) · [Índice](../README.md) · [Siguiente →](09-nucleo-imagenes-sstv-y-ssdv.md)

# Códice, tomo VIII. Núcleo: paquetes

De la frecuencia instantánea a tramas comprobadas.

## Gmsk9k6Decoder.kt

Capítulo 10. El decodificador GMSK y GFSK en vivo.

Ruta: `core/…/radio/sensors/demod/Gmsk9k6Decoder.kt`

### Gmsk9k6Decoder.kt, parte 1 de 2

```kotlin
package com.hj8mec.radio.sensors.demod

import kotlin.math.atan2

/**
 * 9600 baud GMSK/GFSK packet decoder (AX.25 / HDLC,
 * with or without the G3RUH scrambler).
 *
 * Why it exists: cubesat telemetry such as OUT OF THE
 * BOX or KOSTKA arrives as very short bursts (0.1-0.3 s
 * every minute or so). Played through an FM audio path
 * they are a faint buzz buried in saturated hiss, which
 * is why a "perfect" pass sounded like pure noise. The
 * bits have to be recovered and checked with the frame
 * CRC instead of listened to.
 *
 * Input is the channel-filtered complex baseband at 48
 * kS/s (5 samples per bit). Bursts are short, so no
 * clock-recovery loop has time to lock; instead every
 * one of the 5 possible sampling phases is decoded in
 * parallel, each in 3 flavours (G3RUH normal, G3RUH
 * inverted, plain NRZI). Only a frame whose CRC-16
 * checks out is reported.
 *
 * With [prefilterHz] above 0 a second front end runs
 * next to the plain one: a low-pass of that cut-off in
 * front of the discriminator, for when the channel is
 * much wider than the signal (the KOSTKA profile
 * records more than +-12 kHz). Both feed the same
 * output and duplicates are dropped.
 */
class Gmsk9k6Decoder(
  private val sampleRateHz: Int,
  private val baud: Int,
  private val prefilterHz: Double,
  private val onFrame: (ByteArray) -> Unit
) {
  constructor(
    sampleRateHz: Int = 48_000,
    baud: Int = 9_600,
    onFrame: (ByteArray) -> Unit
  ) :
    this(sampleRateHz, baud, 0.0, onFrame)

  private val sps = sampleRateHz / baud

  // Time constants were tuned at 5 samples per bit (9k6
  // at 48 kS/s); keep them constant in bits at other
  // rates.
  private val dcSpan = 240.0 * sps / 5.0
  private val peakDecay = 0.0015 * 5.0 / sps
  private val fronts: List<Front>

  /**
   * Frames decoded since creation (after de-duplication
   * across the parallel decoders).
   */
  var framesDecoded = 0
    private set

  /**
   * Recently reported frames: content hash -> sample
   * number.
   */
  private val recent = LinkedHashMap<Int, Long>()

  init {
    require(sampleRateHz % baud == 0) {
      "sample rate must be a multiple of the baud rate"
    }
    fronts = if (prefilterHz > 0.0) listOf(
      Front(0.0), Front(prefilterHz)
    ) else listOf(Front(0.0))
  }

  fun process(block: IqBlock) {
    for (k in 0 until block.length) {
      val i = block.i[k]
      val q = block.q[k]
      for (f in fronts) f.iq(i, q)
    }
  }

  /**
   * One FM-discriminator sample (radians per sample).
   * Also lets recorded FM audio be re-decoded offline.
   */
  fun processFreq(yIn: Double) = fronts[0].freq(yIn)

  private fun emit(frame: ByteArray, at: Long) {
    val h = frame.contentHashCode()
    val seen = recent[h]
    if (
      seen != null &&
        kotlin.math.abs(at - seen) < sampleRateHz * 3L
    ) return
    recent.remove(h)
    recent[h] = at
    if (recent.size > 16) recent.remove(
      recent.keys.first()
    )
    framesDecoded++
    onFrame(frame)
  }

  /**
   * One discriminator + slicer, with its own 3 flavours
   * x [sps] sampling phases.
   */
  private inner class Front(cutoffHz: Double) {
    private val fir = if (cutoffHz > 0.0) designLowPass(
      63, cutoffHz, sampleRateHz.toDouble()
    ) else null
    private val ringI = DoubleArray(fir?.size ?: 0)
    private val ringQ = DoubleArray(fir?.size ?: 0)
    private var ringPos = 0
    private var lastI = 0.0
    private var lastQ = 0.0
    private var dc = 0.0
    private var hi = 0.0
    private var lo = 0.0
    private var n = 0L
    private val acc = DoubleArray(sps)
    private val chains =
      Array(sps * 3) { Chain(it / 3, it % 3) }

    fun iq(inI: Double, inQ: Double) {
      var i = inI
      var q = inQ
      if (fir != null) {
        ringI[ringPos] = inI
        ringQ[ringPos] = inQ
        ringPos = if (
          ringPos == fir.size - 1
        ) 0 else ringPos + 1
        i = 0.0
        q = 0.0
        var p = if (
          ringPos == 0
        ) fir.size - 1 else ringPos - 1
        for (t in fir.indices) {
          i += fir[t] * ringI[p]
          q += fir[t] * ringQ[p]
          p = if (p == 0) fir.size - 1 else p - 1
        }
      }
      freq(
        atan2(
          q * lastI - i * lastQ, i * lastI + q * lastQ
        )
      )
      lastI = i
      lastQ = q
    }

    fun freq(yIn: Double) {
      val y = yIn.coerceIn(-1.2, 1.2)
      // Residual carrier offset (Doppler error,
      // transmitter drift) shows up as DC after the
      // discriminator.
      dc += (y - dc) / dcSpan

      val ph = (n % sps).toInt()
      for (p in 0 until sps) acc[p] += y
      // Symbol for phase p completes when (n - p) mod
      // sps == sps-1
      // phase whose window ends now
      val done = (ph + 1) % sps
      val raw = acc[done] / sps
      acc[done] = 0.0
      // Peak-detector midpoint: robust when the bit
      // stream is unbalanced (plain NRZI flags are 7/8
      // ones), where the one-pole average would drift
      // away from the true slicing level.
      hi = if (raw > hi) raw else hi - peakDecay
      lo = if (raw < lo) raw else lo + peakDecay
      if (hi < lo) {
        val m = (hi + lo) / 2; hi = m; lo = m
      }
      val mid = (hi + lo) / 2
      for (c in chains) if (c.phase == done) c.feed(
        if (c.flavour == 2) raw - mid else raw - dc
      )
      n++
    }

    private inner class Chain(
      val phase: Int, val flavour: Int
    ) {
      // flavour 0: scrambled, 1: scrambled + inverted
      // line polarity, 2: plain NRZI
      private var reg = 0
      private var prevBit = 0
      private var ones = 0
      private val cur = ArrayList<Boolean>(4096)
      private var inFrame = false

      fun feed(soft: Double) {
        var line = if (soft > 0) 1 else 0
        if (flavour == 1) line = line xor 1
        val bit: Int
        if (flavour == 2) {
          bit = line
        } else {
          bit = line xor ((reg shr 11) and 1) xor (
            (reg shr 16) and 1
          )
          reg = ((reg shl 1) or line) and 0x1ffff
        }
        // NRZI: no transition = 1
        val data = if (bit == prevBit) 1 else 0
        prevBit = bit
        hdlc(data)
      }

      private fun hdlc(b: Int) {
        if (b == 1) {
          ones++
          if (ones > 6) { // abort
            cur.clear(); inFrame = false; ones = 0
            return
          }
          if (inFrame) cur.add(true)
          return
        }
        // b == 0
        when (ones) {
          6 -> { // flag
            if (
              inFrame && cur.size >= 8 * 17 + 1
            ) finish()
            cur.clear()
            inFrame = true
          }
          5 -> { /* stuffed zero, drop */ }
          else -> if (inFrame) cur.add(false)
        }
        ones = 0
        // KOSTKA's team gives no frame length, so leave
        // room for long text frames.
        if (cur.size > 8 * MAX_FRAME_BYTES) {
          cur.clear(); inFrame = false
        }
      }

      private fun finish() {
        // cur ends with the closing flag's leading 0
        // and its six 1s were added before detection.
        val bitCount = cur.size - 7
        if (
          bitCount < 8 * 17 || bitCount % 8 != 0
        ) return
        val bytes = ByteArray(bitCount / 8)
        for (i in bytes.indices) {
          var v = 0
          for (k in 0 until 8) if (cur[i * 8 + k]) v =
            v or (1 shl k)
          bytes[i] = v.toByte()
        }
        val fcs = (
          bytes[bytes.size - 2].toInt() and 0xff
        ) or (
          (bytes[bytes.size - 1].toInt() and 0xff) shl 8
        )
        if (
          crc16X25(bytes, bytes.size - 2) == fcs
        ) emit(bytes.copyOf(bytes.size - 2), n)
      }
    }
  }
```

### Gmsk9k6Decoder.kt, parte 2 de 2

```kotlin
  companion object {
    private const val MAX_FRAME_BYTES = 1_024

    fun crc16X25(
      data: ByteArray, len: Int = data.size
    ): Int {
      var crc = 0xffff
      for (idx in 0 until len) {
        crc = crc xor (data[idx].toInt() and 0xff)
        for (k in 0 until 8) crc = if (crc and 1 != 0) (
          crc ushr 1
        ) xor 0x8408 else crc ushr 1
      }
      return crc xor 0xffff
    }

    /**
     * AX.25 address field: the callsigns (destination
     * first) and its length in bytes, or null if not
     * legible.
     */
    private fun addresses(
      frame: ByteArray
    ): Pair<List<String>, Int>? {
      var i = 0
      val calls = ArrayList<String>()
      while (i + 7 <= frame.size && calls.size < 10) {
        // Callsign characters are ASCII shifted left
        // one bit: A-Z, 0-9, padded with spaces.
        if (
          (0 until 6).any {
            frame[i + it].toInt() and 1 != 0
          }
        ) return null
        val call = (0 until 6)
          .map {
            (
              (frame[i + it].toInt() and 0xff) shr 1
            ).toChar()
          }
          .joinToString("").trimEnd(' ')
        // A space inside is allowed (T.MicroSat-1
        // really sends "TRON 1"); a leading one is not.
        if (
          call.isEmpty() || call[0] == ' ' ||
            call.any {
              it !in 'A'..'Z' && it !in '0'..'9' &&
                it != ' '
            }
        ) return null
        val ssid = (frame[i + 6].toInt() shr 1) and 0x0f
        calls.add(
          if (ssid != 0) "$call-$ssid" else call
        )
        i += 7
        if (frame[i - 1].toInt() and 1 == 1) return if (
          calls.size >= 2
        ) calls to i else null
      }
      return null
    }

    private fun printableShare(
      bytes: ByteArray
    ): Double {
      if (bytes.isEmpty()) return 0.0
      return bytes.count {
        it.toInt() in 32..126 || it.toInt() == 9 ||
          it.toInt() == 10 || it.toInt() == 13
      }
        .toDouble() / bytes.size
    }

    /**
     * Second check on top of the CRC (a 16-bit CRC can
     * pass by chance when thousands of noise candidates
     * are tried): the frame must carry a legible AX.25
     * address field or be readable CSV text.
     */
    fun isCoherent(frame: ByteArray): Boolean =
      addresses(frame) != null ||
        (
          printableShare(frame) >= 0.9 &&
            frame.count { it == ','.code.toByte() } >= 2
        )

    /**
     * Human readable summary: AX.25 callsigns when the
     * frame has them, then the text, or hex when
     * binary.
     */
    fun describe(frame: ByteArray): String {
      val sb = StringBuilder()
      val a = addresses(frame)
      var payloadStart = 0
      if (a != null) {
        val (calls, length) = a
        sb.append(calls[1]).append('>').append(calls[0])
        if (calls.size > 2) sb.append(" via ")
          .append(calls.drop(2).joinToString(","))
        sb.append(" | ")
        payloadStart = length
        // UI frame: control 0x03 + protocol id
        if (
          frame.size >= length + 2 &&
            frame[length] == 0x03.toByte()
        ) payloadStart = length + 2
      }
      val payload = frame.copyOfRange(
        minOf(payloadStart, frame.size), frame.size
      )
      if (printableShare(payload) >= 0.9) {
        sb.append(
          String(payload, Charsets.US_ASCII).replace(
            Regex("[\\r\\n\\t]+"), " "
          )
        )
      } else {
        sb.append(
          payload.take(32)
            .joinToString("") { "%02x".format(it) }
        )
        if (payload.size > 32) sb.append("…")
      }
      sb.append("  (").append(frame.size).append(" B)")
      return sb.toString()
    }
  }
}
```

## PacketReview.kt

Capítulo 10. El repaso de la grabación.

Ruta: `core/…/radio/sensors/demod/PacketReview.kt`

### PacketReview.kt, parte 1 de 5

```kotlin
package com.hj8mec.radio.sensors.demod

import com.hj8mec.radio.sensors.FFT
import java.util.concurrent.Callable
import java.util.concurrent.Executors
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.roundToInt
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * Second, slower look at a recorded complex baseband
 * for GMSK/GFSK packets, run when a pass has ended.
 *
 * The live [Gmsk9k6Decoder] has to decide bit by bit.
 * It can get nothing when the carrier sits several kHz
 * from the centre of the I/Q. With the whole recording
 * on disk three things become possible, following the
 * reference decoder used on the PC:
 * 1. estimate the carrier offset from the bursts
 * themselves ([CarrierEstimator]) and mix it to zero;
 * 2. several channel filters, a zero-delay DC remover,
 * a matched filter, 10 sampling phases x 3 symbol
 * clocks;
 * 3. the union of every preparation, always including
 * the uncorrected signal. A frame is reported only with
 * a correct CRC-16 and a coherent content
 * ([Gmsk9k6Decoder.isCoherent]). The estimated offset
 * is reported, never added to the receiver tuning.
 */
object PacketReview {

  val DECODER_NAME: String get() =
    "${
        com.hj8mec.radio.CoreIdentity.decoderPrefix
      }" +
      " packet review (GMSK block decoder)"
  const val DECODER_VERSION = "1"
  // Short enough that a phone holds every preparation
  // of a block in memory (about 50 MB).
  private const val BLOCK_SEC = 10.0
  private const val OVERLAP_SEC = 1.5

  /**
   * Channel low-pass cut-offs (Hz) at 9600 baud; scaled
   * with the baud rate.
   */
  private val CHANNEL_CUTS_9K6 =
    doubleArrayOf(6_000.0, 7_500.0, 10_000.0)
  private val MATCHED_CUTS_9K6 =
    doubleArrayOf(4_800.0, 6_000.0)
  private val CLOCK_PPM =
    doubleArrayOf(0.0, -60.0, 60.0)
  private const val PHASES = 10

  /**
   * Complex samples [start, start+count) of the
   * recording, in channel units; returns how many were
   * read.
   */
  fun interface IqSource {
    fun read(
      start: Long,
      i: FloatArray,
      q: FloatArray,
      count: Int
    ): Int
  }

  class Frame(
    val timeSec: Double,
    val data: ByteArray,
    var seen: Int = 1
  )

  class Result(
    val frames: List<Frame>,
    /**
     * Carrier offset estimated from the bursts, Hz from
     * the centre of the I/Q; null when no burst stood
     * out.
     */
    val detectedOffsetHz: Double?,
    val burstCandidates: Int,
    val offsetsTriedHz: List<Double>,
    val channelCutsHz: List<Double>,
    val secondsProcessed: Double,
    /**
     * Frames that passed the CRC but had no coherent
     * content (not counted).
     */
    val incoherent: Int
  )

  fun run(
    source: IqSource,
    totalSamples: Long,
    sampleRateHz: Int = 48_000,
    baud: Int = 9_600,
    threads: Int = (
      Runtime.getRuntime().availableProcessors() - 1
    ).coerceIn(1, 4),
    cancelled: () -> Boolean = { false },
    progress: (Double) -> Unit = {}
  ): Result {
    val block = (BLOCK_SEC * sampleRateHz).toInt()
    val size =
      block + (OVERLAP_SEC * sampleRateHz).toInt()
    val i = FloatArray(size)
    val q = FloatArray(size)
    val scale = baud / 9_600.0
    val starts = ArrayList<Long>()
    var a = 0L
    while (a < totalSamples) {
      if (totalSamples - a >= sampleRateHz) starts.add(
        a
      )
      a += block
    }

    // Pass 1: where is the carrier?
    val estimator = CarrierEstimator(sampleRateHz, baud)
    for ((n, s) in starts.withIndex()) {
      if (cancelled()) break
      val got = source.read(s, i, q, size)
      // The overlap belongs to the next block as far as
      // the bursts are concerned.
      estimator.feed(i, q, got, s, minOf(got, block))
      progress(0.15 * (n + 1) / starts.size)
    }
    val estimate = estimator.result()
    val offsets = ArrayList<Double>()
    offsets.add(0.0)
    if (estimate.offsetHz != null) {
      val f = estimate.offsetHz
      for (
        o in doubleArrayOf(
          f, f + 120.0 * scale, f - 130.0 * scale
        )
      ) if (
        offsets.none { abs(it - o) < 40.0 * scale }
      ) offsets.add(o)
    }
    val cuts = CHANNEL_CUTS_9K6.map { it * scale }
      .filter { it < sampleRateHz * 0.475 }

    // Pass 2: every preparation on every block.
    val found = ArrayList<Frame>()
    var incoherent = 0
    var processed = 0L
    val pool = Executors.newFixedThreadPool(threads)
    try {
      for ((n, s) in starts.withIndex()) {
        if (cancelled()) break
        val got = source.read(s, i, q, size)
        val tasks =
          ArrayList<Callable<List<Pair<Int,
            ByteArray>>>>()
        for (f0 in offsets) {
          val mi = FloatArray(got)
          val mq = FloatArray(got)
          mix(i, q, got, f0, sampleRateHz, mi, mq)
          for (cut in cuts) tasks.add(
            Callable {
              decodePreparation(
                mi, mq, cut, sampleRateHz, baud
              )
            }
          )
        }
        val here = ArrayList<Frame>()
        for (future in pool.invokeAll(tasks)) {
          for ((at, data) in future.get()) here.add(
            Frame(
              (s + at).toDouble() / sampleRateHz, data
            )
          )
        }
        here.sortBy { it.timeSec }
        for (f in here) {
          if (!Gmsk9k6Decoder.isCoherent(f.data)) {
            incoherent++; continue
          }
          val same = found.lastOrNull {
            abs(it.timeSec - f.timeSec) < 1.0 &&
              it.data.contentEquals(f.data)
          }
          if (same != null) same.seen++ else found.add(
            f
          )
        }
        processed = maxOf(processed, s + got)
        progress(0.15 + 0.85 * (n + 1) / starts.size)
      }
    } finally {
      pool.shutdownNow()
    }
    found.sortBy { it.timeSec }
    return Result(
      found,
      estimate.offsetHz,
      estimate.candidates,
      offsets,
      cuts,
      processed.toDouble() / sampleRateHz,
      incoherent
    )
  }
```

### PacketReview.kt, parte 2 de 5

```kotlin
  private fun mix(
    i: FloatArray,
    q: FloatArray,
    n: Int,
    f0: Double,
    rate: Int,
    outI: FloatArray,
    outQ: FloatArray
  ) {
    if (f0 == 0.0) {
      i.copyInto(outI, 0, 0, n)
      q.copyInto(outQ, 0, 0, n)
      return
    }
    val inc = -2.0 * PI * f0 / rate
    val stepC = cos(inc)
    val stepS = sin(inc)
    var c = 1.0
    var s = 0.0
    for (k in 0 until n) {
      if (k and 1023 == 0) {
        c = cos(inc * k); s = sin(inc * k)
      }
      outI[k] = (i[k] * c - q[k] * s).toFloat()
      outQ[k] = (i[k] * s + q[k] * c).toFloat()
      val nc = c * stepC - s * stepS
      s = c * stepS + s * stepC
      c = nc
    }
  }

  /**
   * Zero-delay FIR (odd length): same length as the
   * input, edges padded with zeros.
   */
  internal fun fir(
    x: FloatArray, h: FloatArray, n: Int = x.size
  ): FloatArray {
    val out = FloatArray(n)
    val half = h.size / 2
    for (k in 0 until n) {
      val from = maxOf(0, k + half - (n - 1))
      val to = minOf(h.size - 1, k + half)
      var acc = 0f
      var t = from
      var x0 = k + half - from
      while (t <= to) {
        acc += h[t] * x[x0]
        t++
        x0--
      }
      out[k] = acc
    }
    return out
  }

  private fun taps(
    count: Int, cutoffHz: Double, rate: Int
  ): FloatArray {
    val d =
      designLowPass(count, cutoffHz, rate.toDouble())
    return FloatArray(d.size) { d[it].toFloat() }
  }

  private fun decodePreparation(
    i: FloatArray,
    q: FloatArray,
    channelCut: Double,
    rate: Int,
    baud: Int
  ): List<Pair<Int, ByteArray>> {
    val n = i.size
    if (n < rate / 10) return emptyList()
    val channel = taps(129, channelCut, rate)
    val ci = fir(i, channel)
    val cq = fir(q, channel)
    // FM discriminator
    val disc = FloatArray(n)
    for (k in 1 until n) {
      disc[k] = atan2(
        cq[k] * ci[k - 1] - ci[k] * cq[k - 1],
        ci[k] * ci[k - 1] + cq[k] * cq[k - 1]
      )
    }
    // Residual offset and drift: remove a centred 12 ms
    // moving average.
    val w =
      ((rate * 0.012).toInt() or 1).coerceAtMost(n or 1)
    val y = FloatArray(n)
    var sum = 0.0
    for (k in 0 until minOf(w, n)) sum += disc[k]
    val half = w / 2
    for (k in 0 until n) {
      val left = (k - half).coerceIn(0, maxOf(0, n - w))
      if (k - half > 0 && k - half <= n - w) sum +=
        disc[left + w - 1] - disc[left - 1]
      y[k] = (disc[k] - sum / minOf(w, n)).toFloat()
    }
    val scale = baud / 9_600.0
    val matchedLength =
      (rate.toDouble() / baud * 8).toInt() or 1
    val found = ArrayList<Pair<Int, ByteArray>>()
    val step = rate.toDouble() / baud
    val hdlc = HdlcScanner()
    for (matched in MATCHED_CUTS_9K6) {
      val s = fir(
        y, taps(matchedLength, matched * scale, rate)
      )
      for (ppm in CLOCK_PPM) {
        val p = step * (1 + ppm * 1e-6)
        for (phase in 0 until PHASES) {
          var t = phase * step / PHASES
          var reg = 0
          var previous = 0
          hdlc.reset()
          while (t < n - 2) {
            val at = t.toInt()
            val frac = (t - at).toFloat()
            val level = if (
              s[at] * (1 - frac) + s[at + 1] * frac > 0f
            ) 1 else 0
            // G3RUH descrambler 1 + x^12 + x^17, then
            // NRZI (a change is a 0). Polarity does not
            // matter.
            val bit = level xor (
              (reg shr 11) and 1
            ) xor ((reg shr 16) and 1)
            reg = ((reg shl 1) or level) and 0x1ffff
            val data = if (bit == previous) 1 else 0
            previous = bit
            hdlc.feed(data)?.let { found.add(at to it) }
            t += p
          }
        }
      }
    }
    return found
  }
```

### PacketReview.kt, parte 3 de 5

```kotlin
  /**
   * Finds 0x7E flags, removes stuffed zeros and returns
   * a frame (without CRC) when its CRC-16/X-25 is
   * right.
   */
  private class HdlcScanner {
    private val buf = ByteArray(MAX_BITS + 16)
    private var count = 0
    private var ones = 0
    private var inFrame = false

    fun reset() { count = 0; ones = 0; inFrame = false }

    fun feed(b: Int): ByteArray? {
      if (b == 1) {
        ones++
        if (ones > 6) { inFrame = false; count = 0 }
        else if (inFrame) push(1)
        return null
      }
      var out: ByteArray? = null
      when (ones) {
        6 -> {
          if (inFrame) out = finish()
          inFrame = true
          count = 0
        }
        5 -> Unit // stuffed zero
        else -> if (inFrame) push(0)
      }
      ones = 0
      return out
    }

    private fun push(v: Int) {
      if (count >= buf.size) {
        inFrame = false; count = 0; return
      }
      buf[count++] = v.toByte()
    }

    private fun finish(): ByteArray? {
      // the closing flag's leading 0 and its six 1s
      val bits = count - 7
      if (bits < 144 || bits % 8 != 0) return null
      val bytes = ByteArray(bits / 8)
      for (i in bytes.indices) {
        var v = 0
        for (k in 0 until 8) v =
          v or (buf[i * 8 + k].toInt() shl k)
        bytes[i] = v.toByte()
      }
      val fcs = (
        bytes[bytes.size - 2].toInt() and 0xff
      ) or (
        (bytes[bytes.size - 1].toInt() and 0xff) shl 8
      )
      return if (
        Gmsk9k6Decoder.crc16X25(
          bytes, bytes.size - 2
        ) == fcs
      ) bytes.copyOf(bytes.size - 2) else null
    }

    companion object {
      private const val MAX_BITS = 8 * 1_026 + 8
    }
  }
}

/**
 * Carrier offset of GMSK bursts from the squared
 * signal: squaring a h=0.5 FSK signal produces two
 * lines at 2*offset -+ baud/2. In short windows, every
 * offset is scored by the geometric mean of the two
 * lines over the window's median power; the satellite
 * offset is the median over the ten best bursts.
 */
class CarrierEstimator(
  private val sampleRateHz: Int,
  private val baud: Int,
  private val maxOffsetHz: Double = 6_000.0
) {

  class Estimate(
    val offsetHz: Double?, val candidates: Int
  )

  private class Hit(
    val score: Double,
    val timeSec: Double,
    val offsetHz: Double
  )

  private val hits = ArrayList<Hit>()
  private val window = (0.16 * sampleRateHz).toInt()
  private val hop = (0.02 * sampleRateHz).toInt()
  private val nfft = nextPow2(window) * 2
  private val hann = DoubleArray(window) {
    0.5 - 0.5 * cos(2.0 * PI * it / (window - 1))
  }

  /**
   * [i]/[q]: [count] samples starting at sample
   * [start]; windows are taken only up to [useful].
   */
  fun feed(
    i: FloatArray,
    q: FloatArray,
    count: Int,
    start: Long,
    useful: Int = count
  ) {
    if (count < window) return
    // Low-pass (what is further away is not this
    // signal), then limit impulses to 3x the median
    // amplitude.
    val lp = designLowPass(
      127,
      minOf(
        9_500.0 * baud / 9_600.0 + 1_000.0,
        sampleRateHz * 0.45
      ),
      sampleRateHz.toDouble()
    )
    val h = FloatArray(lp.size) { lp[it].toFloat() }
    val fi = PacketReview.fir(i, h, count)
    val fq = PacketReview.fir(q, h, count)
    val amp = FloatArray(count) {
      sqrt(fi[it] * fi[it] + fq[it] * fq[it])
    }
    val sample = FloatArray((count + 15) / 16) {
      amp[it * 16]
    }.also { it.sort() }
    val limit = 3f * sample[sample.size / 2]
    if (limit <= 0f) return
    val sqI = FloatArray(count)
    val sqQ = FloatArray(count)
    for (k in 0 until count) {
      val g = if (amp[k] > limit) limit / amp[k] else 1f
      val a = fi[k] * g / limit
      val b = fq[k] * g / limit
      sqI[k] = a * a - b * b
      sqQ[k] = 2f * a * b
    }
    val binHz = sampleRateHz.toDouble() / nfft
    val lineBins = (baud / 2.0 / binHz).roundToInt()
    val reach = (2.0 * maxOffsetHz / binHz).toInt()
    val re = DoubleArray(nfft)
    val im = DoubleArray(nfft)
    val power = DoubleArray(nfft)
    val med = DoubleArray(nfft / 8)
    var at = 0
    while (at < useful && at + window <= count) {
      re.fill(0.0)
      im.fill(0.0)
      for (k in 0 until window) {
        re[k] = sqI[at + k] * hann[k];
        im[k] = sqQ[at + k] * hann[k]
      }
      FFT.transform(re, im)
      for (k in 0 until nfft) power[k] =
        re[k] * re[k] + im[k] * im[k]
      for (k in med.indices) med[k] = power[k * 8]
      med.sort()
      val floor = med[med.size / 2].coerceAtLeast(1e-30)
      var best = 0.0
      var bestBin = 0
      for (b in -reach..reach) {
        val lo = power[(b - lineBins + 2 * nfft) % nfft]
        val up = power[(b + lineBins + 2 * nfft) % nfft]
        val v = lo * up
        if (v > best) { best = v; bestBin = b }
      }
      val score = sqrt(best) / floor
      if (score >= THRESHOLD) hits.add(
        Hit(
          score,
          (start + at).toDouble() / sampleRateHz,
          bestBin * binHz / 2.0
        )
      )
      at += hop
    }
  }
```

### PacketReview.kt, parte 4 de 5

```kotlin
  fun result(): Estimate {
    val chosen = ArrayList<Hit>()
    for (h in hits.sortedByDescending { it.score }) {
      if (
        chosen.none {
          abs(it.timeSec - h.timeSec) <= 0.3
        }
      ) chosen.add(h)
      if (chosen.size >= MAX_CANDIDATES) break
    }
    if (chosen.isEmpty()) return Estimate(null, 0)
    val top =
      chosen.take(10).map { it.offsetHz }.sorted()
    val median = if (top.size % 2 == 1) top[
      top.size / 2
    ] else (
      top[top.size / 2 - 1] + top[top.size / 2]
    ) / 2.0
    // One or two lucky windows of noise are not a
    // measurement.
    return Estimate(
      if (
        chosen.size >= MIN_CANDIDATES
      ) median else null,
      chosen.size
    )
  }

  companion object {
    private const val THRESHOLD = 70.0
    private const val MAX_CANDIDATES = 60
    private const val MIN_CANDIDATES = 3
    private fun nextPow2(n: Int): Int {
      var v = 1; while (v < n) v *= 2; return v
    }
  }
}

/**
 * Where a BPSK 1200 downlink (FUNcube / AO-73) sits in
 * the recorded I/Q. Same method as the PC analyser:
 * first find the 500 Hz slot whose matched-filtered
 * envelope shows the 1200 baud clock line, then measure
 * the line of the squared signal (2 x carrier) in 4 s
 * windows and fit a straight, slowly drifting track
 * that ignores other carriers. It only measures the
 * position (for the "outside the audio passband"
 * warning): it decodes nothing and is not proof that
 * the satellite was received.
 */
object BpskCarrier {

  class Estimate(
    /** Carrier at [timeSec], Hz from the I/Q centre. */
    val hz: Double,
    val driftHzPerSec: Double,
    val timeSec: Double,
    /**
     * Seconds of the recording covered by windows that
     * agree with the track.
     */
    val fromSec: Double,
    val toSec: Double,
    val windows: Int
  )

  private const val INPUT = 48_000
  private const val RATE = 9_600
  private const val DECIM = INPUT / RATE

  private class Point(
    val t: Double, val hz: Double, val q: Double
  )

  fun estimate(
    source: PacketReview.IqSource,
    totalSamples: Long,
    sampleRateHz: Int = INPUT,
    cancelled: () -> Boolean = { false }
  ): Estimate? {
    if (sampleRateHz != INPUT) return null
    // At most 20 minutes (a pass is shorter); the
    // working copy is 9600 sps.
    val n = totalSamples.coerceAtMost(INPUT * 1_200L)
    val outN = (n / DECIM).toInt()
    if (outN < RATE * 30) return null
    val yi = FloatArray(outN)
    val yq = FloatArray(outN)
    val channel = designLowPass(
      201, 2_400.0, INPUT.toDouble()
    ).let { d ->
      FloatArray(d.size) { d[it].toFloat() }
    }
    val rrc = rrc(0.5, RATE / 1_200, 8)

    // 1. Which slot holds a 1200 baud signal?
    var bestSlot = 0.0
    var bestScore = 0.0
    var bestTop = DoubleArray(0)
    var slot = -3_000.0
    while (slot <= 3_000.0) {
      if (cancelled()) return null
      toBaseband(source, n, slot, channel, yi, yq)
      val fi = PacketReview.fir(yi, rrc)
      val fq = PacketReview.fir(yq, rrc)
      val scores = ArrayList<Double>()
      var a = 0
      while (a + 8 * RATE <= outN) {
        scores.add(clockLine(fi, fq, a, 8 * RATE))
        a += 8 * RATE
      }
      scores.sortDescending()
      val top = scores.take(8).toDoubleArray()
      val sum = top.sum()
      if (sum > bestScore) {
        bestScore = sum; bestSlot = slot; bestTop = top
      }
      slot += 500.0
    }
    if (
      bestTop.isEmpty() ||
        bestTop.sorted()[bestTop.size / 2] < 6.0
    ) return null

    // 2. The carrier track.
    toBaseband(source, n, bestSlot, channel, yi, yq)
    val nfft = 1 shl 17
    val re = DoubleArray(nfft)
    val im = DoubleArray(nfft)
    val mag = DoubleArray(nfft)
    val med = DoubleArray(nfft / 16)
    val window = 4 * RATE
    val binHz = RATE.toDouble() / nfft
    val reach = (1_100.0 / binHz).toInt()
    val points = ArrayList<Point>()
    var a = 0
    while (a + window <= outN) {
      if (cancelled()) return null
      re.fill(0.0)
      im.fill(0.0)
      for (k in 0 until window) {
        val w =
          0.5 - 0.5 * cos(2.0 * PI * k / (window - 1))
        re[k] = (
          yi[a + k] * yi[a + k] - yq[a + k] * yq[a + k]
        ) * w
        im[k] = 2.0 * yi[a + k] * yq[a + k] * w
      }
      FFT.transform(re, im)
      for (k in 0 until nfft) mag[k] =
        sqrt(re[k] * re[k] + im[k] * im[k])
      for (k in med.indices) med[k] = mag[k * 16]
      med.sort()
      val floor = med[med.size / 2].coerceAtLeast(1e-30)
      var best = 0.0
      var bin = 0
      for (b in -reach..reach) {
        val v = mag[(b + nfft) % nfft]
        if (v > best) { best = v; bin = b }
      }
      if (best / floor > 8.0) points.add(
        Point(
          (a + window / 2.0) / RATE,
          bestSlot + bin * binHz / 2.0,
          best / floor
        )
      )
      a += window / 2
    }
    // Robust line: the pair of points whose line
    // gathers the most weight (drift below 3 Hz/s).
    var bestWeight = 0.0
    var inliers: List<Point> = emptyList()
    val strongest =
      points.sortedByDescending { it.q }.take(120)
    for (x in strongest.indices) {
      for (z in x + 1 until strongest.size) {
        val p = strongest[x]
        val r = strongest[z]
        if (abs(p.t - r.t) < 6.0) continue
        val slope = (r.hz - p.hz) / (r.t - p.t)
        if (abs(slope) >= 3.0) continue
        var weight = 0.0
        for (o in strongest) if (
          abs(o.hz - p.hz - slope * (o.t - p.t)) < 8.0
        ) weight += o.q
        if (weight > bestWeight) {
          bestWeight = weight
          inliers = strongest.filter {
            abs(
              it.hz - p.hz - slope * (it.t - p.t)
            ) < 8.0
          }
        }
      }
    }
    if (inliers.size < 4) return null
    val sw = inliers.sumOf { it.q }
    val mt = inliers.sumOf { it.q * it.t } / sw
    val mf = inliers.sumOf { it.q * it.hz } / sw
    val variance =
      inliers.sumOf { it.q * (it.t - mt) * (it.t - mt) }
    val slope = if (variance > 0) inliers.sumOf {
      it.q * (it.t - mt) * (it.hz - mf)
    } / variance else 0.0
    val from = inliers.minOf { it.t }
    val to = inliers.maxOf { it.t }
    val middle = (from + to) / 2.0
    return Estimate(
      mf + slope * (middle - mt),
      slope,
      middle,
      from,
      to,
      inliers.size
    )
  }
```

### PacketReview.kt, parte 5 de 5

```kotlin
  /**
   * Mixes [f0] to zero, low-passes and keeps every
   * fifth sample, reading the recording one second at a
   * time.
   */
  private fun toBaseband(
    source: PacketReview.IqSource,
    n: Long,
    f0: Double,
    h: FloatArray,
    outI: FloatArray,
    outQ: FloatArray
  ) {
    val chunk = INPUT
    val half = h.size / 2
    val size = chunk + h.size
    val ri = FloatArray(size)
    val rq = FloatArray(size)
    val mi = FloatArray(size)
    val mq = FloatArray(size)
    val inc = -2.0 * PI * f0 / INPUT
    var first = 0
    while (first < outI.size) {
      val count =
        minOf(chunk / DECIM, outI.size - first)
      val from = (
        first.toLong() * DECIM - half
      ).coerceAtLeast(0L)
      val got = source.read(
        from,
        ri,
        rq,
        minOf(size.toLong(), n - from).toInt()
      )
      for (k in 0 until got) {
        val phase = inc * ((from + k) % (INPUT * 10L))
        val c = cos(phase)
        val s = sin(phase)
        mi[k] = (ri[k] * c - rq[k] * s).toFloat()
        mq[k] = (ri[k] * s + rq[k] * c).toFloat()
      }
      for (k in 0 until count) {
        val centre =
          ((first + k).toLong() * DECIM - from).toInt()
        var a = 0f
        var b = 0f
        for (t in h.indices) {
          val x = centre + half - t
          if (x >= 0 && x < got) {
            a += h[t] * mi[x]; b += h[t] * mq[x]
          }
        }
        outI[first + k] = a
        outQ[first + k] = b
      }
      first += count
    }
  }

  /**
   * Strength of the symbol-clock line (1194..1210 Hz)
   * of |y|^2 over the median between 900 and 1500 Hz.
   */
  private fun clockLine(
    i: FloatArray, q: FloatArray, from: Int, length: Int
  ): Double {
    val nfft = 1 shl 17
    val re = DoubleArray(nfft)
    val im = DoubleArray(nfft)
    var mean = 0.0
    for (k in 0 until length) {
      val p = (
        i[from + k] * i[from + k] + q[from + k] * q[
          from + k
        ]
      ).toDouble()
      re[k] = p
      mean += p
    }
    mean /= length
    for (k in 0 until length) re[k] = (re[k] - mean) * (
      0.5 - 0.5 * cos(2.0 * PI * k / (length - 1))
    )
    FFT.transform(re, im)
    val binHz = RATE.toDouble() / nfft
    fun mag(k: Int) =
      sqrt(re[k] * re[k] + im[k] * im[k])
    val low = (900 / binHz).toInt()
    val around = DoubleArray(
      ((1_500 - 900) / binHz).toInt()
    ) { mag(low + it) }
    around.sort()
    var best = 0.0
    for (
      k in (1_194 / binHz).toInt()..(1_210 / binHz)
        .toInt()
    ) best = maxOf(best, mag(k))
    return best / (around[around.size / 2] + 1e-12)
  }

  private fun rrc(
    alpha: Double, sps: Int, span: Int
  ): FloatArray {
    val h = DoubleArray(2 * span * sps + 1) { n ->
      val t = (n - span * sps).toDouble() / sps
      when {
        t == 0.0 -> 1 - alpha + 4 * alpha / PI
        abs(
          abs(t) - 1 / (4 * alpha)
        ) < 1e-9 -> alpha / sqrt(2.0) * (
          (1 + 2 / PI) * sin(PI / 4 / alpha) + (
            1 - 2 / PI
          ) * cos(PI / 4 / alpha)
        )
        else -> (
          sin(
            PI * t * (1 - alpha)
          ) + 4 * alpha * t * cos(PI * t * (1 + alpha))
        ) / (
          PI * t * (
            1 - (4 * alpha * t) * (4 * alpha * t)
          )
        )
      }
    }
    val energy = sqrt(h.sumOf { it * it })
    return FloatArray(h.size) {
      (h[it] / energy).toFloat()
    }
  }
}
```

---

[← Anterior](07-nucleo-telegrafia.md) · [Índice](../README.md) · [Siguiente →](09-nucleo-imagenes-sstv-y-ssdv.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
