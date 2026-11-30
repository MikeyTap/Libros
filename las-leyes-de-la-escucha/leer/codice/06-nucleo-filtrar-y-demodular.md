[← Anterior](05-nucleo-mensajeros-audio-y-sentidos.md) · [Índice](../README.md) · [Siguiente →](07-nucleo-telegrafia.md)

# Códice, tomo VI. Núcleo: filtrar y demodular

De la banda ancha al audio.

## DemodMode.kt

Capítulo 1. Los modos de demodulación.

Ruta: `core/…/radio/sensors/demod/DemodMode.kt`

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

## ChannelFilter.kt

Capítulo 8. Mezcla, filtra y diezma el canal.

Ruta: `core/…/radio/sensors/demod/ChannelFilter.kt`

### ChannelFilter.kt, parte 1 de 2

```kotlin
package com.hj8mec.radio.sensors.demod

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * A block of complex baseband samples; only the first
 * [length] entries are valid.
 */
class IqBlock(
  val i: DoubleArray,
  val q: DoubleArray,
  val length: Int
)

/**
 * Windowed-sinc (Hamming) low-pass prototype,
 * DC-normalized to unity gain.
 */
internal fun designLowPass(
  taps: Int, cutoffHz: Double, sampleRateHz: Double
): DoubleArray {
  val m = taps - 1
  val fc =
    (cutoffHz / sampleRateHz).coerceIn(0.0002, 0.49)
  val h = DoubleArray(taps)
  for (n in 0 until taps) {
    val k = n - m / 2.0
    val sinc = if (k == 0.0) 2 * fc else sin(
      2 * PI * fc * k
    ) / (PI * k)
    val w = 0.54 - 0.46 * cos(2 * PI * n / m)
    h[n] = sinc * w
  }
  val sum = h.sum()
  if (sum != 0.0) for (n in h.indices) h[n] /= sum
  return h
}

/**
 * Down-converts the SDR's wideband capture to a narrow,
 * channel-filtered complex baseband.
 *
 * This is the stage that was missing: demodulating
 * straight off the full ~2 MHz capture meant a ~12 kHz
 * voice channel competed with the noise of the whole
 * span (>20 dB of needless noise, and an FM
 * discriminator just captures whatever is strongest in
 * that span), so everything came out as hiss. Here the
 * wanted channel is tuned to 0 Hz, low-pass filtered to
 * its own bandwidth, and decimated *before* any
 * demodulator sees it.
 *
 * [tuneOffsetHz] is the frequency, relative to the
 * dongle's center, where the wanted signal sits — it
 * doubles as the user's fine-tuning control and as a
 * way to slide off the DC/LO spike that these tuners
 * always show dead center.
 */
class ChannelFilter(
  private val inputRateHz: Int,
  val outputRateHz: Int,
  cutoffHz: Double,
  tuneOffsetHz: Double = 0.0,
  taps: Int = 63
) {
  private val totalDecim =
    (inputRateHz / outputRateHz).coerceAtLeast(1)
  private val coarseDecim =
    (totalDecim / 2).coerceAtLeast(1)
  private val fineDecim =
    (totalDecim / coarseDecim).coerceAtLeast(1)
  private val midRateHz = inputRateHz / coarseDecim

  private val fir =
    designLowPass(taps, cutoffHz, midRateHz.toDouble())
  private val nTaps = fir.size
  private val ringI = DoubleArray(nTaps)
  private val ringQ = DoubleArray(nTaps)
  private var ringPos = 0

  // Phase-continuous mixer (numerically controlled
  // oscillator). The tuning follows a trajectory
  // "offset + rate·t" in *sample time*: the frequency
  // moves every STEP input samples (67 µs at 960 kS/s),
  // not once per USB block, and the phase is never
  // reset. A new command only bends the trajectory: the
  // difference is absorbed with a GLIDE_SEC time
  // constant, so there are no frequency steps either.
  private class Aim(
    val offsetHz: Double, val rateHzPerSec: Double
  )

  @Volatile private var aim = Aim(tuneOffsetHz, 0.0)
  private var appliedAim = aim
  private var targetOffsetHz = tuneOffsetHz
  private var targetRate = 0.0
  private var aimAgeSec = 0.0
  private var currentOffsetHz = tuneOffsetHz
  private var stepCount = 0
  private var phaseInc =
    -2.0 * PI * tuneOffsetHz / inputRateHz
  private var incCos = cos(phaseInc)
  private var incSin = sin(phaseInc)
  private var oscCos = 1.0
  private var oscSin = 0.0
  private var oscAge = 0
  private var phaseAcc = 0.0

  /**
   * Slide the channel to a new offset (Hz from the
   * dongle centre) with no click and no state loss.
   * [rateHzPerSec] is how fast that offset is changing
   * (Doppler rate): the mixer keeps moving at that rate
   * until the next command, for at most MAX_COAST_SEC.
   */
  fun setTuneOffset(
    offsetHz: Double, rateHzPerSec: Double = 0.0
  ) {
    aim = Aim(offsetHz, rateHzPerSec)
  }

  /**
   * Frequency (Hz from the dongle centre) the mixer is
   * using right now.
   */
  val mixerOffsetHz: Double get() = currentOffsetHz

  private fun stepMixer() {
    val a = aim
    if (a !== appliedAim) {
      appliedAim = a
      targetOffsetHz = a.offsetHz
      targetRate = a.rateHzPerSec
      aimAgeSec = 0.0
      // A retune (first aim, another signal) is not a
      // correction: go there at once, same phase.
      if (
        kotlin.math.abs(
          a.offsetHz - currentOffsetHz
        ) > SNAP_HZ
      ) currentOffsetHz = a.offsetHz
    }
    val dt = STEP.toDouble() / inputRateHz
    val move = if (
      aimAgeSec < MAX_COAST_SEC
    ) targetRate * dt else 0.0
    aimAgeSec += dt
    targetOffsetHz += move
    currentOffsetHz += move
    val err = targetOffsetHz - currentOffsetHz
    currentOffsetHz += if (
      kotlin.math.abs(err) < 0.01
    ) err else err * (dt / GLIDE_SEC).coerceAtMost(1.0)
    val wanted =
      -2.0 * PI * currentOffsetHz / inputRateHz
    if (wanted != phaseInc) {
      phaseInc = wanted
      incCos = cos(phaseInc)
      incSin = sin(phaseInc)
    }
  }
```

### ChannelFilter.kt, parte 2 de 2

```kotlin
  /**
   * Group delay of the whole (linear phase) chain, in
   * seconds.
   */
  val groupDelaySec: Double get() = (
    2 * coarseDecim - 1
  ) / 2.0 / inputRateHz + (nTaps - 1) / 2.0 / midRateHz

  /**
   * Gain (dB, 0 = unity) of the whole filter chain for
   * a signal [freqHz] away from the channel centre.
   */
  fun responseDb(freqHz: Double): Double {
    fun magnitude(
      h: DoubleArray, rate: Double
    ): Double {
      var re = 0.0
      var im = 0.0
      var sum = 0.0
      for (n in h.indices) {
        val w = 2.0 * PI * freqHz * n / rate
        re += h[n] * cos(w)
        im -= h[n] * sin(w)
        sum += h[n]
      }
      return sqrt(re * re + im * im) / sum
    }
    val m = magnitude(
      tri, inputRateHz.toDouble()
    ) * magnitude(fir, midRateHz.toDouble())
    return 20.0 * kotlin.math.log10(
      m.coerceAtLeast(1e-9)
    )
  }

  /**
   * Largest offset (Hz) up to which the chain stays
   * within [dropDb] of unity: the real flat width of
   * the I/Q.
   */
  fun flatEdgeHz(dropDb: Double = 1.0): Double {
    var f = 0.0
    while (
      f + 50.0 < outputRateHz / 2.0 &&
        kotlin.math.abs(responseDb(f + 50.0)) <= dropDb
    ) f += 50.0
    return f
  }

  // Order-2 sinc (triangular) coarse decimator: ~2x the
  // alias rejection of a plain boxcar average.
  private val triLen = 2 * coarseDecim
  private val tri = DoubleArray(triLen) { j ->
    minOf(j + 1, triLen - j).toDouble() / (
      coarseDecim.toDouble() * coarseDecim
    )
  }
  private var accAi = 0.0
  private var accAq = 0.0
  private var accBi = 0.0
  private var accBq = 0.0
  private var coarseCount = 0
  private var fineCount = 0

  // Slow one-pole DC tracker, to kill the residual
  // centre spike when tuned near 0 offset.
  private var dcI = 0.0
  private var dcQ = 0.0

  private var outI = DoubleArray(512)
  private var outQ = DoubleArray(512)

  /**
   * Mean channel magnitude of the last processed block
   * (0..1), for squelch / signal meter.
   */
  var lastMagnitude: Float = 0f
    private set

  @Synchronized
  fun process(iqBytes: ByteArray): IqBlock {
    val pairs = iqBytes.size / 2
    val maxOut = pairs / totalDecim + 2
    if (outI.size < maxOut) {
      outI = DoubleArray(maxOut)
      outQ = DoubleArray(maxOut)
    }
    var n = 0
    var magSum = 0.0

    for (idx in 0 until pairs) {
      if (stepCount == 0) stepMixer()
      if (++stepCount == STEP) stepCount = 0

      // RTL-SDR bytes are centred on 127.4, not 128:
      // subtracting 128 leaves a fake DC carrier (~-48
      // dBFS) that FM captures and CW hears as a
      // constant tone.
      val rawI =
        BYTE_TO_FLOAT[iqBytes[2 * idx].toInt() and 0xff]
      val rawQ = BYTE_TO_FLOAT[
        iqBytes[2 * idx + 1].toInt() and 0xff
      ]

      val mi = rawI * oscCos - rawQ * oscSin
      val mq = rawI * oscSin + rawQ * oscCos
      val nc = oscCos * incCos - oscSin * incSin
      val ns = oscSin * incCos + oscCos * incSin
      oscCos = nc
      oscSin = ns
      phaseAcc += phaseInc
      // re-seed from exact phase to stop rounding drift
      if (++oscAge >= 4096) {
        oscAge = 0
        phaseAcc %= (2 * PI)
        oscCos = cos(phaseAcc)
        oscSin = sin(phaseAcc)
      }

      val k = coarseCount
      accAi += mi * tri[k]
      accAq += mq * tri[k]
      accBi += mi * tri[k + coarseDecim]
      accBq += mq * tri[k + coarseDecim]
      if (++coarseCount < coarseDecim) continue
      coarseCount = 0
      val ci = accBi
      val cq = accBq
      accBi = accAi
      accBq = accAq
      accAi = 0.0
      accAq = 0.0

      ringI[ringPos] = ci
      ringQ[ringPos] = cq
      ringPos =
        if (ringPos == nTaps - 1) 0 else ringPos + 1

      if (++fineCount < fineDecim) continue
      fineCount = 0

      var accI = 0.0
      var accQ = 0.0
      var p =
        if (ringPos == 0) nTaps - 1 else ringPos - 1
      for (t in 0 until nTaps) {
        val h = fir[t]
        accI += h * ringI[p]
        accQ += h * ringQ[p]
        p = if (p == 0) nTaps - 1 else p - 1
      }

      // Only needed when the channel overlaps the
      // dongle's own centre spike; with offset tuning
      // it must stay off, or it would also erase an
      // unmodulated carrier sitting on the channel.
      val nearCentre =
        kotlin.math.abs(currentOffsetHz) < 10_000.0
      val fi: Double
      val fq: Double
      if (nearCentre) {
        dcI += 0.0005 * (accI - dcI)
        dcQ += 0.0005 * (accQ - dcQ)
        fi = accI - dcI
        fq = accQ - dcQ
      } else {
        dcI = 0.0; dcQ = 0.0
        fi = accI
        fq = accQ
      }

      if (n < maxOut) {
        outI[n] = fi
        outQ[n] = fq
        magSum += sqrt(fi * fi + fq * fq)
        n++
      }
    }

    lastMagnitude =
      if (n > 0) (magSum / n).toFloat() else 0f
    return IqBlock(outI, outQ, n)
  }
}

private const val STEP = 64
private const val GLIDE_SEC = 0.05
private const val MAX_COAST_SEC = 2.5
private const val SNAP_HZ = 5_000.0

private val BYTE_TO_FLOAT =
  DoubleArray(256) { (it - 127.4) / 128.0 }
```

## Biquad.kt

Capítulo 8. El filtro de segundo orden.

Ruta: `core/…/radio/sensors/demod/Biquad.kt`

```kotlin
package com.hj8mec.radio.sensors.demod

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

/**
 * Second-order IIR section (transposed direct form II),
 * with the standard RBJ cookbook designs. Cheap enough
 * to run per audio sample, which is where the
 * voice-band shaping happens.
 */
class Biquad(
  private val b0: Double,
  private val b1: Double,
  private val b2: Double,
  private val a1: Double,
  private val a2: Double
) {
  private var z1 = 0.0
  private var z2 = 0.0

  fun process(x: Double): Double {
    val y = b0 * x + z1
    z1 = b1 * x - a1 * y + z2
    z2 = b2 * x - a2 * y
    return y
  }

  fun reset() {
    z1 = 0.0
    z2 = 0.0
  }

  companion object {
    fun lowPass(
      freqHz: Double,
      sampleRateHz: Double,
      q: Double = 0.707
    ): Biquad {
      val w0 = 2 * PI * freqHz / sampleRateHz
      val c = cos(w0)
      val alpha = sin(w0) / (2 * q)
      val a0 = 1 + alpha
      return Biquad(
        b0 = ((1 - c) / 2) / a0,
        b1 = (1 - c) / a0,
        b2 = ((1 - c) / 2) / a0,
        a1 = (-2 * c) / a0,
        a2 = (1 - alpha) / a0
      )
    }

    fun highPass(
      freqHz: Double,
      sampleRateHz: Double,
      q: Double = 0.707
    ): Biquad {
      val w0 = 2 * PI * freqHz / sampleRateHz
      val c = cos(w0)
      val alpha = sin(w0) / (2 * q)
      val a0 = 1 + alpha
      return Biquad(
        b0 = ((1 + c) / 2) / a0,
        b1 = (-(1 + c)) / a0,
        b2 = ((1 + c) / 2) / a0,
        a1 = (-2 * c) / a0,
        a2 = (1 - alpha) / a0
      )
    }

    /**
     * Narrow band-reject — for killing a persistent
     * tone/heterodyne whistle by ear. [q] controls
     * notch width; higher q = narrower notch, less
     * collateral damage to voice.
     */
    fun notch(
      freqHz: Double,
      sampleRateHz: Double,
      q: Double = 8.0
    ): Biquad {
      val w0 = 2 * PI * freqHz / sampleRateHz
      val c = cos(w0)
      val alpha = sin(w0) / (2 * q)
      val a0 = 1 + alpha
      return Biquad(
        b0 = 1.0 / a0,
        b1 = (-2 * c) / a0,
        b2 = 1.0 / a0,
        a1 = (-2 * c) / a0,
        a2 = (1 - alpha) / a0
      )
    }
  }
}
```

## FmDemodulator.kt

Capítulo 8. Frecuencia modulada.

Ruta: `core/…/radio/sensors/demod/FmDemodulator.kt`

```kotlin
package com.hj8mec.radio.sensors.demod

import kotlin.math.PI
import kotlin.math.atan2

/**
 * FM discriminator operating on channel-filtered
 * complex baseband (see [ChannelFilter]) — it must run
 * *after* filtering, never on the raw wideband capture,
 * or it just captures whatever is loudest across the
 * whole span.
 *
 * Output scaling comes from the expected peak deviation
 * rather than a guessed constant: a discriminator
 * sample swings ±(2π·deviation/fs) radians at full
 * modulation, so that maps to full-scale audio.
 * [audioDecim] lets wideband FM discriminate at a high
 * rate and still emit audio at the player's rate.
 */
class FmDemodulator(
  inputRateHz: Int,
  deviationHz: Double,
  private val audioDecim: Int = 1
) {
  private val fullScalePhase =
    2.0 * PI * deviationHz / inputRateHz

  private var lastI = 0.0
  private var lastQ = 0.0
  private var accum = 0.0
  private var accumCount = 0

  fun process(block: IqBlock, out: ShortArray): Int {
    var n = 0
    for (idx in 0 until block.length) {
      val i = block.i[idx]
      val q = block.q[idx]

      // angle(x[n] · conj(x[n-1])) — instantaneous
      // frequency between consecutive samples
      val re = i * lastI + q * lastQ
      val im = q * lastI - i * lastQ
      lastI = i
      lastQ = q
      if (re == 0.0 && im == 0.0) continue
      val phase = atan2(im, re)

      accum += phase
      if (++accumCount < audioDecim) continue
      val avg = accum / accumCount
      accum = 0.0
      accumCount = 0

      val sample =
        (avg / fullScalePhase * Short.MAX_VALUE)
        .toInt()
        .coerceIn(
          Short.MIN_VALUE.toInt(),
          Short.MAX_VALUE.toInt()
        )
      if (n < out.size) out[n++] = sample.toShort()
    }
    return n
  }
}
```

## AmDemodulator.kt

Capítulo 8. Amplitud modulada.

Ruta: `core/…/radio/sensors/demod/AmDemodulator.kt`

```kotlin
package com.hj8mec.radio.sensors.demod

import kotlin.math.sqrt

/**
 * AM envelope detector on channel-filtered complex
 * baseband: |I+jQ| with a slow one-pole DC tracker to
 * strip the carrier, leaving the modulation.
 */
class AmDemodulator(private val gain: Float = 4.0f) {

  private var carrier = 0.0

  fun process(block: IqBlock, out: ShortArray): Int {
    var n = 0
    for (idx in 0 until block.length) {
      val i = block.i[idx]
      val q = block.q[idx]
      val envelope = sqrt(i * i + q * q)

      carrier += 0.002 * (envelope - carrier)
      val audio = envelope - carrier

      val sample = (audio * Short.MAX_VALUE * gain)
        .toInt()
        .coerceIn(
          Short.MIN_VALUE.toInt(),
          Short.MAX_VALUE.toInt()
        )
      if (n < out.size) out[n++] = sample.toShort()
    }
    return n
  }
}
```

## SidebandDemodulator.kt

Capítulo 8. Banda lateral.

Ruta: `core/…/radio/sensors/demod/SidebandDemodulator.kt`

```kotlin
package com.hj8mec.radio.sensors.demod

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

/**
 * USB / LSB / CW by complex bandpass filtering.
 *
 * The channel filter hands us complex baseband centred
 * on the (suppressed) carrier, so one sideband sits at
 * positive frequencies and the other at negative ones.
 * Passing only the wanted side with a *complex*
 * (asymmetric) bandpass and then taking the real part
 * gives the audio directly — content at +1 kHz becomes
 * a 1 kHz tone. That asymmetry is the whole trick of
 * SSB; a real/symmetric filter cannot separate the
 * sidebands.
 *
 * Coefficients are a real low-pass prototype of half
 * the passband width, frequency-shifted to the
 * sideband's centre: h[n] = h_lp[n]·e^(j2πfc·n/fs),
 * with fc negative for LSB. CW is the same path with a
 * narrow passband around an audible pitch.
 */
class SidebandDemodulator(
  sampleRateHz: Int,
  lowHz: Double,
  highHz: Double,
  upperSideband: Boolean,
  private val gain: Float = 6.0f,
  taps: Int = 127
) {
  private val hRe: DoubleArray
  private val hIm: DoubleArray
  private val nTaps: Int

  private val ringI: DoubleArray
  private val ringQ: DoubleArray
  private var ringPos = 0

  init {
    val halfWidth = (highHz - lowHz) / 2.0
    val centre = (highHz + lowHz) / 2.0 * (
      if (upperSideband) 1.0 else -1.0
    )
    val proto = designLowPass(
      taps, halfWidth, sampleRateHz.toDouble()
    )
    nTaps = proto.size
    hRe = DoubleArray(nTaps)
    hIm = DoubleArray(nTaps)
    for (n in 0 until nTaps) {
      val ang = 2.0 * PI * centre * n / sampleRateHz
      hRe[n] = proto[n] * cos(ang)
      hIm[n] = proto[n] * sin(ang)
    }
    ringI = DoubleArray(nTaps)
    ringQ = DoubleArray(nTaps)
  }

  fun process(block: IqBlock, out: ShortArray): Int {
    var n = 0
    for (idx in 0 until block.length) {
      ringI[ringPos] = block.i[idx]
      ringQ[ringPos] = block.q[idx]
      ringPos =
        if (ringPos == nTaps - 1) 0 else ringPos + 1

      // Only the real part of the complex convolution
      // is needed — that is the audio.
      var acc = 0.0
      var p =
        if (ringPos == 0) nTaps - 1 else ringPos - 1
      for (t in 0 until nTaps) {
        acc += hRe[t] * ringI[p] - hIm[t] * ringQ[p]
        p = if (p == 0) nTaps - 1 else p - 1
      }

      val sample = (acc * Short.MAX_VALUE * gain)
        .toInt()
        .coerceIn(
          Short.MIN_VALUE.toInt(),
          Short.MAX_VALUE.toInt()
        )
      if (n < out.size) out[n++] = sample.toShort()
    }
    return n
  }
}
```

## AnalogDemodulator.kt

Capítulo 8. El director de la cadena analógica.

Ruta: `core/…/radio/sensors/demod/AnalogDemodulator.kt`

### AnalogDemodulator.kt, parte 1 de 4

```kotlin
package com.hj8mec.radio.sensors.demod

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.log10
import kotlin.math.sin

/**
 * Channel filter widths, for narrow and wide
 * amateur-satellite signals.
 */
enum class ChannelBandwidth(
  val label: String, val cutoffHz: Double
) {
  NARROW("ESTRECHO 6k", 6_000.0),
  NORMAL("NORMAL 8k", 8_000.0),
  WIDE("ANCHO 12k", 12_000.0)
}

/**
 * Single entry point for turning raw I/Q into audio:
 * channel-filters the wanted signal out of the wideband
 * capture, demodulates it in the selected [DemodMode],
 * then runs the voice-band audio chain
 * ([AudioProcessor]).
 *
 * Changing mode, bandwidth or fine tuning rebuilds the
 * chain, so no stale filter or discriminator state
 * leaks between settings.
 */
class AnalogDemodulator(
  private val sampleRateHz: Int = 1_024_000,
  val audioRateHz: Int = 32_000,
  /**
   * Peak FM deviation mapped to full-scale audio. Raise
   * it (e.g. 10 kHz) so data signals never clip.
   */
  private val fmDeviationHz: Double = 5_000.0,
  /**
   * Radio profile of a data satellite: when above 0,
   * the channel filter (and with it the recorded I/Q)
   * has this cut-off in every narrow mode, independent
   * of the audio mode.
   */
  private val iqCutoffHz: Double = 0.0,
  /**
   * CW with the channel centred on the carrier: only
   * the copy that feeds the CW chain is moved up by
   * this many Hz (the audible pitch). Leave 0 when the
   * tuning already includes the pitch.
   */
  private val cwShiftHz: Double = 0.0
) {
  var mode: DemodMode = DemodMode.NFM
    private set

  var bandwidth: ChannelBandwidth =
    ChannelBandwidth.NORMAL
    private set

  /**
   * Where the wanted signal sits relative to the
   * dongle's centre frequency (user fine tuning).
   */
  var tuneOffsetHz: Double = 0.0
    private set

  /**
   * Squelch threshold, 0f = fully open. For FM this is
   * compared against the demodulated high-band noise
   * (low noise = carrier present); for AM/SSB against
   * channel level.
   */
  var squelch: Float = 0f

  /**
   * Mean channel magnitude of the last block, 0..1 —
   * drives the level meter.
   */
  var signalLevel: Float = 0f
    private set

  /**
   * Rough channel level in dB relative to full scale,
   * for display and scanning.
   */
  val signalDb: Float
    get() = if (signalLevel <= 0f) -90f else (
      20.0 * log10(signalLevel.toDouble())
    ).toFloat()

  /**
   * High-band noise after demodulation — the FM squelch
   * discriminant (lower = better signal).
   */
  var noiseLevel: Float = 1f
    private set

  var squelchOpen: Boolean = true
    private set

  val audio = AudioProcessor(audioRateHz)

  /**
   * When true, [rawAudio] holds the pre-filter audio of
   * the last [process] call.
   */
  var captureRaw: Boolean = false
  var rawAudio: ShortArray? = null
    private set

  /**
   * When true, [baseband] holds the Doppler-corrected
   * complex baseband of the last block (interleaved
   * I/Q, 16-bit).
   */
  var captureBaseband: Boolean = false
  var baseband: ShortArray? = null
    private set

  private var channel: ChannelFilter? = null
  private var gmsk: Gmsk9k6Decoder? = null

  // Fine (about 6 Hz bins) spectrum of the
  // Doppler-corrected channel for the "fine waterfall".
  private var fine: FineSpectrum? = null

  /**
   * Half-width (Hz) of the fine spectrum: 3 kHz for CW,
   * the channel width otherwise. 0 when not available.
   */
  val fineSpanHz: Double
    get() = if (fine == null) 0.0 else if (
      mode == DemodMode.CW
    ) 3_000.0 else 10_000.0
```

### AnalogDemodulator.kt, parte 2 de 4

```kotlin
  /**
   * Where the expected signal sits across the fine
   * spectrum, 0..1 (CW pitch is 700 Hz off the channel
   * centre).
   */
  val fineMarkerFraction: Float
    get() = if (mode == DemodMode.CW) (
      0.5 + 700.0 / (2 * fineSpanHz)
    ).toFloat() else 0.5f

  /**
   * Newest finished fine-spectrum row (0..1 values),
   * once.
   */
  fun takeFineRow(): FloatArray? = fine?.takeRow()

  /**
   * True when the 9k6 packet decoder is running on the
   * channel signal.
   */
  val hasFrameDecoder: Boolean get() = gmsk != null
  /**
   * Symbol rate of the running packet decoder, 0 when
   * none.
   */
  var decoderBaud = 0
    private set
  val framesDecoded: Int get() =
    gmsk?.framesDecoded ?: 0

  /**
   * Runs the GMSK/GFSK AX.25 decoder (9k6 by default,
   * 4k8 or 2k4 too) on the channel signal; [sink] gets
   * each CRC-checked frame.
   */
  fun enableFrameDecoder(
    baud: Int = 9_600, sink: (ByteArray) -> Unit
  ) = enableFrameDecoder(baud, 0.0, sink)

  /**
   * [prefilterHz] above 0 adds a second decoder front
   * end behind a low-pass of that cut-off (see
   * [Gmsk9k6Decoder]).
   */
  fun enableFrameDecoder(
    baud: Int,
    prefilterHz: Double,
    sink: (ByteArray) -> Unit
  ) {
    gmsk = if (
      baud > 0 && audioRateHz % baud == 0
    ) Gmsk9k6Decoder(
      audioRateHz, baud, prefilterHz, sink
    ) else null
    decoderBaud = if (gmsk != null) baud else 0
  }
  private var cw: CwDemodulator? = null

  /**
   * CW carrier tracker readouts (null outside CW mode).
   */
  val cwOffsetHz: Double? get() = cw?.offsetHz
  val cwSnrDb: Double? get() = cw?.snrDb
  val cwLocked: Boolean get() = cw?.tracking == true

  /**
   * True when the carrier is followed only through the
   * long-integration detector (no single frame shows
   * it).
   */
  val cwAssisted: Boolean get() = cw?.assisted == true

  /**
   * True when the long-integration detector sees a
   * faint steady line (advisory: it does not retune the
   * audio).
   */
  val cwWeakLocked: Boolean get() =
    cw?.weakLocked == true

  /**
   * Offset from the nominal pitch (Hz) of the weak
   * candidate line.
   */
  val cwWeakOffsetHz: Double get() =
    cw?.weakOffsetHz ?: 0.0

  /**
   * Average C/N0 (dB-Hz) of the integrated weak line, 0
   * when none.
   */
  val cwIntegratedCn0Db: Double get() =
    cw?.integratedCn0Db ?: 0.0

  /**
   * Baseband slope (Hz/s) a stationary ground carrier
   * has in the Doppler-corrected channel (= -dD/dt of
   * the applied Doppler). The CW tracker uses it to
   * tell ground carriers from the satellite, which
   * stays put.
   */
  var stationarySlopeHzS: Double = 0.0
    set(value) {
      field = value; cw?.stationarySlopeHzS = value
    }

  /**
   * Cut-off of the channel low-pass in use (what limits
   * the recorded baseband).
   */
  val channelCutoffHz: Double
    get() = if (
      iqCutoffHz > 0.0 && mode != DemodMode.WFM
    ) iqCutoffHz else when (mode) {
      DemodMode.CW -> 12_000.0
      DemodMode.USB, DemodMode.LSB -> 5_000.0
      DemodMode.WFM -> 100_000.0
      else -> bandwidth.cutoffHz
    }

  /**
   * Half-width (Hz) up to which the recorded I/Q is
   * flat within 1 dB, computed from the filter in use.
   */
  val iqFlatHz: Double get() =
    channel?.flatEdgeHz(1.0) ?: 0.0

  /**
   * Group delay (s) of the channel filter that produces
   * the recordings.
   */
  val channelDelaySec: Double get() =
    channel?.groupDelaySec ?: 0.0
```

### AnalogDemodulator.kt, parte 3 de 4

```kotlin
  /**
   * Channel gain (dB) at [freqHz] from the centre of
   * the recorded I/Q.
   */
  fun channelResponseDb(freqHz: Double): Double =
    channel?.responseDb(freqHz) ?: -200.0

  private var shiftPhase = 0.0
  private var shiftI = DoubleArray(0)
  private var shiftQ = DoubleArray(0)

  private fun shifted(block: IqBlock): IqBlock {
    if (shiftI.size < block.length) {
      shiftI = DoubleArray(block.length);
      shiftQ = DoubleArray(block.length)
    }
    val inc = 2.0 * PI * cwShiftHz / audioRateHz
    for (k in 0 until block.length) {
      val c = cos(shiftPhase)
      val s = sin(shiftPhase)
      shiftI[k] = block.i[k] * c - block.q[k] * s
      shiftQ[k] = block.i[k] * s + block.q[k] * c
      shiftPhase += inc
      if (shiftPhase > 2.0 * PI) shiftPhase -= 2.0 * PI
    }
    return IqBlock(shiftI, shiftQ, block.length)
  }

  private var cwDecoder: CwDecoder? = null
  private val cwBuffer = StringBuilder()

  /**
   * Morse text decoded so far in this CW session (only
   * printed while a steady, keyed carrier is tracked).
   */
  val cwText: String get() =
    synchronized(cwBuffer) { cwBuffer.toString() }
  val cwWpm: Double get() = cwDecoder?.wpm ?: 0.0
  private var fm: FmDemodulator? = null
  private var am: AmDemodulator? = null
  private var sideband: SidebandDemodulator? = null
  private var audioBuf = ShortArray(4096)

  private val usesNoiseSquelch: Boolean
    get() =
      mode == DemodMode.NFM || mode == DemodMode.WFM

  init {
    rebuild()
  }

  @Synchronized
  fun setMode(newMode: DemodMode) {
    if (newMode == mode) return
    mode = newMode
    rebuild()
  }

  @Synchronized
  fun setBandwidth(newBandwidth: ChannelBandwidth) {
    if (newBandwidth == bandwidth) return
    bandwidth = newBandwidth
    rebuild()
  }

  /**
   * [rateHzPerSec]: how fast the offset is changing
   * (Doppler rate); the mixer follows it sample by
   * sample.
   */
  fun setTuneOffset(
    offsetHz: Double, rateHzPerSec: Double = 0.0
  ) {
    tuneOffsetHz = offsetHz
    // Glide: only the mixer phase step changes;
    // filters, discriminator and AGC keep their state.
    channel?.setTuneOffset(offsetHz, rateHzPerSec)
  }

  private fun rebuild() {
    fm = null
    am = null
    sideband = null
    cw = null
    cwDecoder = null
    audio.reset()
    fine = if (mode == DemodMode.WFM) null
    else FineSpectrum(
      audioRateHz,
      if (mode == DemodMode.CW) 3_000.0 else 10_000.0
    )
    audio.agcMaxGain =
      if (mode == DemodMode.CW) 400.0 else 12.0
    audio.agcRelease =
      if (mode == DemodMode.CW) 0.00006 else 0.0008

    when (mode) {
      DemodMode.NFM -> {
        channel = ChannelFilter(
          sampleRateHz,
          audioRateHz,
          channelCutoffHz,
          tuneOffsetHz,
          taps = 95
        )
        fm = FmDemodulator(
          audioRateHz, deviationHz = fmDeviationHz
        )
      }
      DemodMode.WFM -> {
        // Wideband FM needs the whole ~200 kHz channel
        // intact, so it discriminates at a high
        // intermediate rate and decimates to audio
        // afterwards.
        channel = ChannelFilter(
          sampleRateHz, outputRateHz =
            256_000, cutoffHz = 100_000.0,
          tuneOffsetHz = tuneOffsetHz, taps = 31
        )
        fm = FmDemodulator(
          256_000,
          deviationHz = 75_000.0,
          audioDecim = 256_000 / audioRateHz
        )
      }
      DemodMode.AM -> {
        channel = ChannelFilter(
          sampleRateHz,
          audioRateHz,
          channelCutoffHz,
          tuneOffsetHz,
          taps = 95
        )
        am = AmDemodulator()
      }
      DemodMode.USB -> {
        channel = ChannelFilter(
          sampleRateHz,
          audioRateHz,
          channelCutoffHz,
          tuneOffsetHz,
          taps = 95
        )
        sideband = SidebandDemodulator(
          audioRateHz,
          300.0,
          2_800.0,
          upperSideband = true
        )
      }
      DemodMode.LSB -> {
        channel = ChannelFilter(
          sampleRateHz,
          audioRateHz,
          channelCutoffHz,
          tuneOffsetHz,
          taps = 95
        )
        sideband = SidebandDemodulator(
          audioRateHz,
          300.0,
          2_800.0,
          upperSideband = false
        )
      }
      DemodMode.CW -> {
        // Channel wide enough to find a drifting
        // carrier; the CW filter itself is much
        // narrower. At least 12 kHz cut-off so the
        // recorded baseband (and a 9k6 packet decoder
        // on the same carrier) still sees the whole
        // GFSK signal; a data profile (KOSTKA) widens
        // it further with iqCutoffHz.
        channel = ChannelFilter(
          sampleRateHz,
          audioRateHz,
          channelCutoffHz,
          tuneOffsetHz,
          taps = 95
        )
        val demod = CwDemodulator(
          audioRateHz, toneHz = 700.0,
          bandwidthHz = when (bandwidth) {
            ChannelBandwidth.NARROW -> 250.0
            ChannelBandwidth.NORMAL -> 400.0
            ChannelBandwidth.WIDE -> 700.0
          }
        )
        val decoder = CwDecoder(audioRateHz) { text ->
          synchronized(cwBuffer) {
            cwBuffer.append(text);
            if (cwBuffer.length > 4000) cwBuffer.delete(
              0, 1000
            )
          }
        }
        demod.envelopeSink = {
          decoder.feed(it, demod.tracking)
        }
        demod.stationarySlopeHzS = stationarySlopeHzS
        cw = demod
        cwDecoder = decoder
      }
    }
  }
```

### AnalogDemodulator.kt, parte 4 de 4

```kotlin
  @Synchronized
  fun process(iqBytes: ByteArray): ShortArray {
    val ch = channel ?: return ShortArray(0)
    val block = ch.process(iqBytes)
    signalLevel = ch.lastMagnitude
    gmsk?.process(block)
    // What the CW chain and the fine waterfall look at:
    // moved to the audible pitch when the I/Q is
    // centred.
    val view = if (
      mode == DemodMode.CW && cwShiftHz != 0.0
    ) shifted(block) else block
    fine?.feed(view)

    if (audioBuf.size < block.length + 8) audioBuf =
      ShortArray(block.length + 8)
    val produced = when (mode) {
      DemodMode.NFM, DemodMode.WFM -> fm!!.process(
        block, audioBuf
      )
      DemodMode.AM -> am!!.process(block, audioBuf)
      DemodMode.USB, DemodMode.LSB -> sideband!!
        .process(block, audioBuf)
      DemodMode.CW -> cw!!.process(view, audioBuf)
    }

    baseband = if (captureBaseband) {
      val out = ShortArray(block.length * 2)
      for (k in 0 until block.length) {
        out[2 * k] =
          (block.i[k] * BASEBAND_GAIN * 32767.0)
          .toInt().coerceIn(-32768, 32767).toShort()
        out[2 * k + 1] =
          (block.q[k] * BASEBAND_GAIN * 32767.0)
          .toInt().coerceIn(-32768, 32767).toShort()
      }
      out
    } else null

    // Untouched demodulator output (no
    // band-pass/AGC/squelch) — what external decoders
    // want.
    rawAudio = if (captureRaw) audioBuf.copyOf(
      produced
    ) else null

    // Always demodulate + measure, even while muted, so
    // the squelch and the scanner keep seeing the
    // channel instead of freezing on the last value.
    audio.process(audioBuf, produced)
    noiseLevel = audio.noise

    squelchOpen = when {
      squelch <= 0f -> true
      usesNoiseSquelch -> noiseLevel < squelch
      else -> signalLevel >= squelch * 0.2f
    }
    if (!squelchOpen) return ShortArray(0)

    return audioBuf.copyOf(produced)
  }
}

/**
 * Fixed (never automatic) gain of the recorded I/Q.
 * Channel samples are tiny (noise ~ -45 dBFS); scale
 * them up so 16-bit storage keeps the detail.
 */
// 18 since 1.19 (was 24): a few hundred samples per
// pass touched the 16-bit limit. pass.json carries it
// as receiver.iq_gain.
const val BASEBAND_GAIN = 18.0
```

## AudioProcessor.kt

Capítulo 8. Limpieza del audio para el oído.

Ruta: `core/…/radio/sensors/demod/AudioProcessor.kt`

```kotlin
package com.hj8mec.radio.sensors.demod

import kotlin.math.abs
import kotlin.math.sqrt

/**
 * Post-demodulation audio chain, aimed at weak
 * satellite voice heard through an antenna wired
 * straight into the SDR (no physical filtering at all —
 * it all has to happen here):
 *
 * - **Voice band-pass (300–3000 Hz)**: everything
 * outside the voice band is hiss. Cutting it is the
 * single biggest intelligibility win on a marginal
 * signal.
 * - **Notch filter**: a persistent single-tone
 * heterodyne/whistle (common with adjacent-channel
 * carriers or a slightly-off tuning) is more
 * distracting than broadband noise; a narrow reject
 * filter at the offending pitch removes it without
 * touching the rest of the band.
 * - **Noise-adaptive ducking**: instead of a hard
 * squelch (all-or-nothing), audio is smoothly
 * attenuated in proportion to the measured hiss level,
 * so a marginal signal stays audible without blasting
 * pure static the instant the carrier dips.
 * - **AGC**: satellite voice varies wildly between
 * stations; a slow AGC keeps it listenable without
 * riding the volume control.
 */
class AudioProcessor(private val sampleRateHz: Int) {

  private val hp =
    Biquad.highPass(300.0, sampleRateHz.toDouble())
  private val lp1 =
    Biquad.lowPass(3000.0, sampleRateHz.toDouble())
  private val lp2 =
    Biquad.lowPass(3000.0, sampleRateHz.toDouble())

  // Noise-squelch detector: energy well above the voice
  // band is almost pure noise.
  private val noiseHp1 =
    Biquad.highPass(6000.0, sampleRateHz.toDouble())
  private val noiseHp2 =
    Biquad.highPass(6000.0, sampleRateHz.toDouble())

  private var notch: Biquad? = null

  private var agcEnvelope = 0.0
  private var noiseLevel = 1.0
  private var duckGain = 1.0

  var bandPassEnabled = true
  var agcEnabled = true

  /**
   * Highest AGC gain. Weak narrow-band signals (CW)
   * leave the demodulator at -40 dBFS or lower; the old
   * fixed 12x cap left a KOSTKA pass at -20 dBFS rms
   * with all the quiet parts inaudible.
   */
  var agcMaxGain = 12.0
  var agcRelease = 0.0008
  var agcTarget = 0.25

  /**
   * Duck audio as hiss rises instead of hard-muting; 0
   * disables (matches old hard-squelch feel).
   */
  var noiseReductionStrength = 0.6f

  var notchFreqHz: Double = 1000.0
    set(value) {
      field = value
      if (notchEnabled) rebuildNotch()
    }

  var notchEnabled: Boolean = false
    set(value) {
      field = value
      if (value) rebuildNotch() else notch = null
    }

  private fun rebuildNotch() {
    notch =
      Biquad.notch(notchFreqHz, sampleRateHz.toDouble())
  }

  /**
   * Smoothed high-band noise level, 0 (quiet carrier)
   * .. ~1 (open squelch hiss).
   */
  val noise: Float
    get() = noiseLevel.toFloat()

  /**
   * Filters [samples] in place over [count] entries and
   * updates the noise estimate. Returns the RMS of the
   * processed audio.
   */
  fun process(samples: ShortArray, count: Int): Float {
    var noiseSum = 0.0
    var rmsSum = 0.0

    for (i in 0 until count) {
      var v = samples[i] / 32768.0

      // Noise estimate is taken pre-filtering, where
      // the hiss still exists.
      val n = noiseHp2.process(noiseHp1.process(v))
      noiseSum += n * n

      if (bandPassEnabled) {
        v = lp2.process(lp1.process(hp.process(v)))
      }
      notch?.let { v = it.process(v) }

      if (agcEnabled) {
        val a = abs(v)
        // Fast attack, slow release, so a sudden
        // transmission doesn't blast the listener.
        agcEnvelope += (
          if (a > agcEnvelope) 0.02 else agcRelease
        ) * (a - agcEnvelope)
        if (agcEnvelope > 1e-4) {
          v *= (agcTarget / agcEnvelope).coerceIn(
            0.2, agcMaxGain
          )
        }
      }

      if (noiseReductionStrength > 0f) {
        // Above ~0.15 normalized hiss there's rarely
        // anything worth hearing underneath; below
        // that, duck proportionally rather than
        // snapping to silent.
        val targetGain = (
          1.0 - (
            n.let {
              abs(it)
            } * 6.0 * noiseReductionStrength
          )
        ).coerceIn(0.05, 1.0)
        duckGain += (
          if (targetGain < duckGain) 0.05 else 0.002
        ) * (targetGain - duckGain)
        v *= duckGain
      }

      rmsSum += v * v
      samples[i] = (v * 32767.0).toInt()
        .coerceIn(-32768, 32767).toShort()
    }

    if (count > 0) {
      val noiseRms = sqrt(noiseSum / count)
      noiseLevel += 0.25 * (noiseRms - noiseLevel)
      return sqrt(rmsSum / count).toFloat()
    }
    return 0f
  }

  fun reset() {
    hp.reset(); lp1.reset(); lp2.reset()
    noiseHp1.reset(); noiseHp2.reset()
    notch?.reset()
    agcEnvelope = 0.0
    noiseLevel = 1.0
    duckGain = 1.0
  }
}
```

---

[← Anterior](05-nucleo-mensajeros-audio-y-sentidos.md) · [Índice](../README.md) · [Siguiente →](07-nucleo-telegrafia.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
