[← Anterior](06-nucleo-filtrar-y-demodular.md) · [Índice](../README.md) · [Siguiente →](08-nucleo-paquetes.md)

# Códice, tomo VII. Núcleo: telegrafía

Encontrar una portadora, seguirla y leer el código Morse.

## CwDemodulator.kt

Capítulo 9. Seguimiento de la portadora.

Ruta: `core/…/radio/sensors/demod/CwDemodulator.kt`

### CwDemodulator.kt, parte 1 de 6

```kotlin
package com.hj8mec.radio.sensors.demod

import com.hj8mec.radio.sensors.FFT
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.log10
import kotlin.math.sin

/**
 * CW demodulator: narrow filter + a multi-hypothesis
 * carrier tracker that tells the satellite apart from
 * stationary carriers.
 *
 * Design facts, from field tests:
 * - A satellite beacon such as KOSTKA's is a ~20 s
 * burst of 24 wpm CW roughly every 3 minutes, 34-39
 * dB-Hz, sitting within +-150 Hz of the intended 700 Hz
 * pitch and drifting 2-3 Hz/s.
 * - The Doppler correction drags every *stationary*
 * carrier on the band (repeaters, hotspots, spurs; some
 * 20 dB stronger than the satellite) across the channel
 * as a line sweeping at -dD/dt, 20-100 Hz/s. The old
 * tracker locked onto the strongest line it saw, i.e.
 * onto them, and a "strongest line only" rule can never
 * find the weaker satellite that sits next to a strong
 * interferer.
 *
 * So every line in [toneHz +- searchHz] is followed as
 * its own track (frame-to-frame association with slope
 * prediction). A track becomes the carrier only when it
 * has been present for several seconds, is seen in a
 * good share of the frames (keyed CW is present about
 * half the time) and its slope is small. After lock the
 * carrier follows that track smoothly, so slow drift
 * and key-down chirp stay inside the narrow filter.
 */
class CwDemodulator(
  private val sampleRateHz: Int,
  private val toneHz: Double = 700.0,
  bandwidthHz: Double = 400.0,
  private val searchHz: Double = 300.0,
  private val gain: Float = 20f
) {
  private val stages = 3
  private val lpI: Array<Biquad>
  private val lpQ: Array<Biquad>

  init {
    // N identical 2nd-order sections: -3 dB point moves
    // to fc * (2^(1/N)-1)^(1/4)
    val stageFc = (bandwidthHz / 2.0) / Math.pow(
      Math.pow(2.0, 1.0 / stages) - 1.0, 0.25
    )
    lpI = Array(stages) {
      Biquad.lowPass(stageFc, sampleRateHz.toDouble())
    }
    lpQ = Array(stages) {
      Biquad.lowPass(stageFc, sampleRateHz.toDouble())
    }
  }

  // Narrow chain for the Morse decoder only. In field
  // tests a 15 wpm beacon needs ~25 Hz of bandwidth,
  // but the listening filter is 400 Hz wide, which puts
  // 10-12 dB more noise on the keying envelope and
  // turned every character of the weaker half of the
  // pass into garbage. The audio keeps its wide filter.
  private val decStages = 3
  private val decI: Array<Biquad>
  private val decQ: Array<Biquad>

  init {
    val fc = (DECODE_BW_HZ / 2.0) / Math.pow(
      Math.pow(2.0, 1.0 / decStages) - 1.0, 0.25
    )
    decI = Array(decStages) {
      Biquad.lowPass(fc, sampleRateHz.toDouble())
    }
    decQ = Array(decStages) {
      Biquad.lowPass(fc, sampleRateHz.toDouble())
    }
  }

  // --- carrier tracker ------------
  private val fftSize = 4096
  private val hop = 2048
  private val frameSec = hop.toDouble() / sampleRateHz
  private val win = DoubleArray(fftSize) {
    0.5 - 0.5 * cos(2 * PI * it / (fftSize - 1))
  }
  private val ringI = DoubleArray(fftSize)
  private val ringQ = DoubleArray(fftSize)
  private var ringPos = 0
  private var sinceFrame = 0
  private var frameNo = 0L

  private class Track(
    var freq: Double, val born: Long
  ) {
    var lastHit = born
    var prom = 0.0
    val times = ArrayList<Double>()
    val freqs = ArrayList<Double>()
    val hitFrames = ArrayList<Long>()
    val proms = ArrayList<Double>()
    fun slope(): Double {
      val n = times.size
      if (n < 4) return 0.0
      val mx = times.sum() / n
      val my = freqs.sum() / n
      var num = 0.0
      var den = 0.0
      for (k in 0 until n) {
        num += (times[k] - mx) * (freqs[k] - my);
        den += (times[k] - mx) * (times[k] - mx)
      }
      return if (den > 1e-9) num / den else 0.0
    }
    fun predicted(nowSec: Double): Double {
      if (times.size < 6) return freq
      return freq + slope().coerceIn(-120.0, 120.0) * (
        nowSec - times.last()
      )
    }
  }

  private val tracks = ArrayList<Track>()
  private var lockedTrack: Track? = null

  // --- weak-carrier integrator ------------ The
  // per-frame tracker needs a line ~15 dB over the
  // noise in ONE 11.7 Hz bin (about 26 dB-Hz while the
  // key is down). Faint beacons such as CAS-2T's
  // (barely visible even on SatNOGS waterfalls) never
  // get there. A steady carrier, however, adds up
  // coherently in power over seconds: averaging the
  // last ~15 s of spectra along every drift line from
  // -5 to +5 Hz/s lifts a ~15 dB-Hz carrier far out of
  // the noise (z > 10) while noise only gives z of 5-7.
  // Thresholds come from noise-only recordings and from
  // synthetic carriers injected into them.
  private val binW = sampleRateHz.toDouble() / fftSize
  private val marginBins =
    Math.ceil(INTEG_MARGIN_HZ / binW).toInt()
  private val centreBins =
    (2 * INTEG_SEARCH_HZ / binW).toInt() + 1
  private val integBins = centreBins + 2 * marginBins
  private val integLoBin = Math
    .floor((toneHz - INTEG_SEARCH_HZ) / binW)
    .toInt() - marginBins
  private val rowRing =
    Array(INTEG_ROWS) { FloatArray(integBins) }
  private var rowCount = 0
```

### CwDemodulator.kt, parte 2 de 6

```kotlin
  private class Weak(
    var freq: Double,
    var slope: Double,
    var measSec: Double,
    var excess: Double
  ) {
    var lastConfirmSec = measSec
    val bornSec = measSec
  }

  private var weak: Weak? = null
  private var pending: Weak? = null
  private var pendingHits = 0

  /**
   * Baseband slope (Hz/s) that a stationary ground
   * carrier shows right now: -dD/dt of the applied
   * Doppler.
   */
  @Volatile var stationarySlopeHzS: Double = 0.0

  /**
   * True while the carrier is held by the
   * long-integration detector (a weak line the
   * per-frame tracker cannot see).
   */
  @Volatile var weakLocked: Boolean = false
    private set

  /**
   * Estimated average carrier-to-noise-density of the
   * integrated line (dB-Hz, keying included); 0 when
   * none.
   */
  @Volatile var integratedCn0Db: Double = 0.0
    private set

  /**
   * Where the carrier currently is in the baseband
   * (Hz); starts at the nominal [toneHz].
   */
  @Volatile var carrierHz: Double = toneHz
    private set

  /**
   * Carrier minus nominal pitch: the tuning error the
   * tracker is compensating.
   */
  val offsetHz: Double get() = carrierHz - toneHz

  /**
   * Strength of the tracked (or strongest candidate)
   * line over the noise, in dB (0 when unknown).
   */
  @Volatile var snrDb: Double = 0.0
    private set

  /**
   * True once a steady line has been followed for
   * [LOCK_AFTER_SEC] seconds (until it has been gone
   * for [RELEASE_AFTER_SEC]).
   */
  @Volatile var locked: Boolean = false
    private set

  /**
   * True while the carrier is being followed on the
   * strength of the long-integration detector alone (no
   * single frame shows it 15 dB over the noise, which
   * is normal for a keyed beacon of 20-30 dB-Hz).
   */
  @Volatile var assisted: Boolean = false
    private set

  /**
   * The carrier is being followed, by either detector:
   * what the Morse decoder and the UI should treat as
   * "locked".
   */
  val tracking: Boolean get() = locked || assisted

  /**
   * Estimated drift of the carrier in the channel
   * (Hz/s) used to coast through key-up gaps and fades.
   */
  @Volatile var driftHzS: Double = 0.0
    private set

  /**
   * Narrow-band (about [DECODE_BW_HZ] Hz) envelope for
   * the Morse decoder.
   */
  @Volatile var decodeEnvelope: Double = 0.0
    private set

  /**
   * Narrow-filtered envelope of the latest sample, what
   * the Morse decoder watches.
   */
  @Volatile var lastEnvelope: Double = 0.0
    private set

  private var mixPhase = 0.0
  private var tonePhase = 0.0

  private fun power(
    re: DoubleArray, im: DoubleArray, b: Int
  ) = re[b] * re[b] + im[b] * im[b]

  private fun analyse() {
    frameNo++
    val nowSec = frameNo * frameSec
    val re = DoubleArray(fftSize)
    val im = DoubleArray(fftSize)
    for (k in 0 until fftSize) {
      val idx = (ringPos + k) % fftSize
      re[k] = ringI[idx] * win[k]
      im[k] = ringQ[idx] * win[k]
    }
    FFT.transform(re, im)
    val binHz = sampleRateHz.toDouble() / fftSize

    // Noise reference: median power of +-2.8 kHz around
    // the carrier.
    val refLo = (-2800.0 / binHz).toInt()
    val refHi = (2800.0 / binHz).toInt()
    val ref = DoubleArray(refHi - refLo + 1)
    for (k in ref.indices) ref[k] =
      power(re, im, (refLo + k + fftSize) % fftSize)
    ref.sort()
    val median = ref[ref.size / 2].coerceAtLeast(1e-30)

    // Keep this frame's normalised power (noise mean =
    // 1) for the integrator. For exponentially
    // distributed noise power the median is ln2 times
    // the mean.
    run {
      val row = rowRing[rowCount % INTEG_ROWS]
      val inv = (1.0 / (median / LN2)).toFloat()
      for (bi in 0 until integBins) row[bi] = power(
        re, im, (integLoBin + bi + fftSize) % fftSize
      ).toFloat() * inv
      rowCount++
      if (
        rowCount % INTEG_EVAL_FRAMES == 0
      ) evalIntegrator(nowSec)
    }

    // All local maxima in the search window that clear
    // the prominence threshold.
    val lo = toneHz - searchHz
    val count = (2 * searchHz / binHz).toInt() + 1
    val b0 = (lo / binHz).toInt()
    val peaks = ArrayList<DoubleArray>() // [freq, prom]
    for (k in 0 until count) {
      val b = (b0 + k + fftSize) % fftSize
      val p = power(re, im, b)
      val pl =
        power(re, im, (b - 1 + fftSize) % fftSize)
      val pr = power(re, im, (b + 1) % fftSize)
      if (p < pl || p < pr) continue
      val prom = 10.0 * log10(p / median)
      if (prom < PROM_DB) continue
      val lm = Math.log(pl + 1e-30)
      val l0 = Math.log(p + 1e-30)
      val lr = Math.log(pr + 1e-30)
      val denom = lm - 2 * l0 + lr
      val off = if (denom != 0.0) (
        0.5 * (lm - lr) / denom
      ).coerceIn(-0.5, 0.5) else 0.0
      peaks.add(
        doubleArrayOf((b0 + k + off) * binHz, prom)
      )
    }
    peaks.sortByDescending { it[1] }
    snrDb = peaks.firstOrNull()?.get(1) ?: 0.0

    // Associate peaks with tracks (strongest peak
    // first), start new tracks for the rest.
    val claimed = HashSet<Track>()
    for (pk in peaks.take(10)) {
      var best: Track? = null
      var bestD = ASSOC_HZ
      for (t in tracks) {
        if (t in claimed) continue
        val d = abs(t.predicted(nowSec) - pk[0])
        if (d < bestD) { bestD = d; best = t }
      }
      val t = best
        ?: Track(pk[0], frameNo).also {
          if (tracks.size < 24) tracks.add(
            it
          ) else return@also
        }
      if (t !in tracks) continue
      claimed.add(t)
      t.freq = pk[0]
      t.prom = pk[1]
      t.lastHit = frameNo
      t.times.add(nowSec); t.freqs.add(pk[0]);
      t.hitFrames.add(frameNo); t.proms.add(pk[1])
      while (
        t.times.size > 0 &&
          nowSec - t.times[0] > TRACK_WINDOW_SEC
      ) {
        t.times.removeAt(0); t.freqs.removeAt(0);
        t.hitFrames.removeAt(0); t.proms.removeAt(0)
      }
    }
    tracks.removeAll {
      (
        frameNo - it.lastHit
      ) * frameSec > MISS_DROP_SEC &&
        it !== lockedTrack
    }

    // Decide whether a track is "the satellite".
    val window = (TRACK_WINDOW_SEC / frameSec).toInt()
    fun qualifies(t: Track): Boolean {
      if (
        (frameNo - t.born) * frameSec < LOCK_AFTER_SEC
      ) return false
      if (
        t.hitFrames.size < MIN_HIT_FRACTION * window
      ) return false
      // Noise alone throws up 9-11 dB bins now and
      // then; a real carrier shows a clearly stronger
      // frame.
      if (
        (t.proms.maxOrNull() ?: 0.0) < QUALIFY_PROM_DB
      ) return false
      // A ground carrier drifts through the
      // Doppler-corrected channel at exactly -dD/dt;
      // the satellite does not.
      if (isGroundSlope(t.slope())) return false
      return abs(t.slope()) < MAX_SLOPE_HZ_S
    }
```

### CwDemodulator.kt, parte 3 de 6

```kotlin
    val lt = lockedTrack
    if (lt != null) {
      val gone = (
        frameNo - lt.lastHit
      ) * frameSec > RELEASE_AFTER_SEC
      val sweeping =
        abs(lt.slope()) > 2.5 * MAX_SLOPE_HZ_S
      if (gone || sweeping) {
        lockedTrack = null; locked = false;
        tracks.remove(lt)
      }
    }
    // A strong keyed carrier throws key-click sidebands
    // that also qualify. If a clearly stronger steady
    // line sits right next to the held one, the held
    // one was a sideband (or noise): move over.
    val held = lockedTrack
    if (held != null) {
      val heldPeak = held.proms.maxOrNull() ?: 0.0
      val stronger = tracks.filter {
        it !== held && qualifies(it) &&
          abs(it.freq - held.freq) <= SWITCH_NEAR_HZ
      }
        .maxByOrNull { it.proms.maxOrNull() ?: 0.0 }
      if (
        stronger != null &&
          (
            stronger.proms.maxOrNull() ?: 0.0
          ) > heldPeak + SWITCH_MARGIN_DB
      ) {
        lockedTrack = stronger
        carrierHz = stronger.freq
        driftHzS = 0.0
        histT.clear(); histF.clear(); histW.clear();
        fit = null; outOfModel = 0
      }
    }
    if (lockedTrack == null) {
      val cand = tracks.filter { qualifies(it) }
        .maxByOrNull { it.proms.maxOrNull() ?: 0.0 }
      if (cand != null) {
        lockedTrack = cand; locked = true;
        carrierHz = cand.freq
        driftHzS = cand.slope().coerceIn(-3.0, 3.0)
      }
    }

    val l = lockedTrack
    val w = weak
    val dt = frameSec
    if (l != null) {
      // the sharper per-frame lock takes over
      weak = null; pending = null; pendingHits = 0
      assisted = false
      // alpha-beta filter: the satellite's offset is a
      // smooth curve (about 0.3 Hz/s on CO-128), so
      // single-frame jitter of +-40 Hz on a faded,
      // keyed carrier must not move the narrow filter.
      // Outliers are ignored.
      val hit = l.lastHit == frameNo
      if (hit && l.prom >= HIST_PROM_DB) feedModel(
        nowSec, l.freq, l.prom
      )
      if (!steerToModel(nowSec, dt)) {
        carrierHz += driftHzS * dt
        // Only frames near the line's full strength: a
        // frame cut by a key edge has a smeared,
        // shifted peak.
        if (
          hit &&
            l.prom >= (
              l.proms.maxOrNull() ?: 0.0
            ) - FULL_FRAME_DB
        ) {
          val innov = l.freq - carrierHz
          if (abs(innov) <= TRACK_GATE_HZ) {
            carrierHz += TRACK_ALPHA * innov
            driftHzS = (
              driftHzS + TRACK_BETA * innov / dt
            ).coerceIn(-3.0, 3.0)
          } else carrierHz += 0.02 * innov
        }
      }
      snrDb = l.prom
      weakLocked = false
      integratedCn0Db = 0.0
    } else {
      locked = false
      weakLocked = w != null
      if (w != null) {
        val wf = w.freq + w.slope * (nowSec - w.measSec)
        weakOffsetHz = wf - toneHz
        integratedCn0Db = 10.0 * log10(
          maxOf(w.excess, 1e-3) * CN0_PER_EXCESS_HZ
        )
        // Assisted lock. On the real CO-128 pass this
        // detector found the satellite within +-25 Hz
        // for 131 s with no false line, while the
        // per-frame tracker held it for only 231 of 402
        // s. The CAS-2T pass (no satellite) showed that
        // it can also find genuine ground carriers, so
        // it must have been held for a few seconds, and
        // it never gets here while its drift equals the
        // ground-carrier drift (-dD/dt). A line
        // drifting faster than a satellite's own
        // residual (CO-128: 0.3 Hz/s, KOSTKA: 2-3 Hz/s)
        // is not trusted to steer the filter: in a
        // field test the integrator briefly followed a
        // -3.5 Hz/s noise line (-91 -> -153 Hz) while
        // the satellite sat still near -95 Hz.
        val steady =
          nowSec - w.bornSec >= ASSIST_AFTER_SEC &&
          abs(w.slope) <= ASSIST_MAX_SLOPE
        if (steady) {
          // no recent position to compare with
          val fresh =
            nowSec - lastTrackSec > HOLDOVER_SEC
          if (!assisted) {
            assisted = true;
            if (fresh) driftHzS = w.slope
          }
          if (
            w.lastConfirmSec == w.measSec &&
              w.measSec > lastWeakFed
          ) {
            lastWeakFed = w.measSec;
            feedModel(nowSec, wf, 1.0)
          }
          if (!steerToModel(nowSec, dt)) {
            carrierHz += driftHzS * dt
            val innov = wf - carrierHz
            // Once the carrier has been placed, a
            // measurement far from the smooth
            // prediction is a different line.
            if (fresh || abs(innov) <= ASSIST_GATE_HZ) {
              carrierHz += ASSIST_ALPHA * innov
              driftHzS = (
                driftHzS + ASSIST_BETA * innov / dt
              ).coerceIn(
                -ASSIST_MAX_SLOPE, ASSIST_MAX_SLOPE
              )
            } else carrierHz += 0.005 * innov
          }
          snrDb = 10.0 * log10(
            maxOf(w.excess, 1e-3) + 1.0
          ) * 2.0
        } else assisted = false
      } else {
        assisted = false
        integratedCn0Db = 0.0
      }
    }
    carrierHz = carrierHz.coerceIn(
      toneHz - INTEG_SEARCH_HZ, toneHz + INTEG_SEARCH_HZ
    )
    if (locked || assisted) lastTrackSec = nowSec
    else if (nowSec - lastTrackSec < HOLDOVER_SEC) {
      // Holdover: the satellite's offset is a smooth
      // curve, so keep coasting along it for a while
      // instead of snapping back to the nominal pitch
      // (the filter is then already in the right place
      // when the line returns).
      if (!steerToModel(nowSec, dt)) carrierHz +=
        driftHzS * dt
    } else {
      // drift back to the nominal pitch
      carrierHz += 0.03 * (toneHz - carrierHz)
      driftHzS *= 0.9
    }
  }
  private var lastTrackSec = -1e9
  private var lastWeakFed = -1.0
```

### CwDemodulator.kt, parte 4 de 6

```kotlin
  // --- pass-level carrier model ------------ The
  // satellite's offset from the nominal pitch is a
  // smooth curve (for example 609 -> 504 -> 574 Hz over
  // a 400 s pass, i.e. a parabola around closest
  // approach). A weighted quadratic fitted to the good
  // measurements of the last 150 s is far steadier than
  // any single 85 ms frame, which jittered +-25 Hz on a
  // keyed, fading carrier and kept pushing the 28 Hz
  // decoder filter off the line.
  private val histT = ArrayList<Double>()
  private val histF = ArrayList<Double>()
  private val histW = ArrayList<Double>()
  private var fit: DoubleArray? = null
  private var fitT0 = 0.0
  private var lastHistSec = -1e9
  private var outOfModel = 0

  private fun fitAt(t: Double): Double? {
    val c = fit ?: return null
    val u = (t - fitT0) / FIT_TIME_SCALE
    return c[0] + c[1] * u + c[2] * u * u
  }

  private fun fitSlopeAt(t: Double): Double {
    val c = fit ?: return 0.0
    val u = (t - fitT0) / FIT_TIME_SCALE
    return (c[1] + 2 * c[2] * u) / FIT_TIME_SCALE
  }

  private fun feedModel(
    t: Double, f: Double, weight: Double
  ) {
    val model = fitAt(t)
    if (model != null) {
      if (abs(f - model) > FIT_GATE_HZ) {
        // A different line, or the offset really jumped
        // (user changed the tuning): forget the old
        // curve if it persists.
        if (++outOfModel > FIT_RESET_HITS) {
          histT.clear(); histF.clear(); histW.clear();
          fit = null; outOfModel = 0
        }
        return
      }
      outOfModel = 0
    }
    if (t - lastHistSec < FIT_MIN_SPACING_SEC) return
    lastHistSec = t
    histT.add(t); histF.add(f); histW.add(weight)
    while (
      histT.isNotEmpty() &&
        t - histT[0] > FIT_HISTORY_SEC
    ) {
      histT.removeAt(0); histF.removeAt(0);
      histW.removeAt(0)
    }
    refit(t)
  }

  private fun refit(now: Double) {
    val n = histT.size
    if (
      n < FIT_MIN_POINTS ||
        histT.last() - histT.first() < FIT_MIN_SPAN_SEC
    ) { fit = null; return }
    var keep = BooleanArray(n) { true }
    var coef: DoubleArray? = null
    for (pass in 0 until 2) {
      val s = DoubleArray(5)
      val b = DoubleArray(3)
      var kept = 0
      for (k in 0 until n) {
        if (!keep[k]) continue
        kept++
        val u = (histT[k] - now) / FIT_TIME_SCALE
        val w = histW[k]
        var p = 1.0
        for (j in 0..4) {
          s[j] += w * p;
          if (j < 3) b[j] += w * histF[k] * p; p *= u
        }
      }
      if (kept < FIT_MIN_POINTS) { fit = null; return }
      coef = solve3(s, b) ?: run { fit = null; return }
      if (pass == 0) {
        val res = DoubleArray(n) { k ->
          val u = (histT[k] - now) / FIT_TIME_SCALE
          histF[k] - (
            coef!![0] + coef!![1] * u + coef!![
              2
            ] * u * u
          )
        }
        val sorted = res.indices.filter { keep[it] }
          .map { abs(res[it]) }.sorted()
        val mad = 1.4826 * sorted[sorted.size / 2]
        val lim = maxOf(3.0 * mad, FIT_MIN_REJECT_HZ)
        keep = BooleanArray(n) { abs(res[it]) <= lim }
      }
    }
    fit = coef
    fitT0 = now
  }

  private fun solve3(
    s: DoubleArray, b: DoubleArray
  ): DoubleArray? {
    val m = arrayOf(
      doubleArrayOf(s[0], s[1], s[2], b[0]),
      doubleArrayOf(s[1], s[2], s[3], b[1]),
      doubleArrayOf(s[2], s[3], s[4], b[2])
    )
    for (c in 0 until 3) {
      var piv = c
      for (r in c + 1 until 3) if (
        abs(m[r][c]) > abs(m[piv][c])
      ) piv = r
      if (abs(m[piv][c]) < 1e-9) return null
      val tmp = m[c]; m[c] = m[piv]; m[piv] = tmp
      for (r in 0 until 3) if (r != c) {
        val f = m[r][c] / m[c][c]
        for (k in c..3) m[r][k] -= f * m[c][k]
      }
    }
    return doubleArrayOf(
      m[0][3] / m[0][0],
      m[1][3] / m[1][1],
      m[2][3] / m[2][2]
    )
  }
```

### CwDemodulator.kt, parte 5 de 6

```kotlin
  /**
   * Pulls the carrier along the fitted curve; false
   * while there is not enough history for a fit.
   */
  private fun steerToModel(
    nowSec: Double, dt: Double
  ): Boolean {
    val f = fitAt(nowSec) ?: return false
    driftHzS = fitSlopeAt(nowSec).coerceIn(
      -MAX_DRIFT_HZ_S, MAX_DRIFT_HZ_S
    )
    carrierHz += driftHzS * dt
    carrierHz += FIT_PULL * (f - carrierHz)
    return true
  }

  /**
   * Offset from the nominal pitch of the weak candidate
   * line (Hz); meaningful while [weakLocked].
   */
  @Volatile var weakOffsetHz: Double = 0.0
    private set

  private fun isGroundSlope(slope: Double): Boolean {
    val st = stationarySlopeHzS
    return abs(st) > GROUND_SLOPE_MIN &&
      abs(slope - st) < GROUND_SLOPE_TOL
  }

  /**
   * Tighter version for the integrator, whose slope
   * estimate is much finer than a 3.5 s track's.
   */
  private fun isGroundSlopeFine(
    slope: Double
  ): Boolean {
    val st = stationarySlopeHzS
    return abs(st) > INTEG_GROUND_MIN &&
      abs(slope - st) < INTEG_GROUND_TOL
  }

  /**
   * Sums the last [INTEG_ROWS] frames along straight
   * drift lines (slopes -5..+5 Hz/s) and looks for a
   * narrow line standing out of the noise. Keeps the
   * best candidate, requires it to repeat before
   * locking and releases only after [WEAK_RELEASE_SEC]
   * without it.
   */
  private fun evalIntegrator(nowSec: Double) {
    val m = minOf(rowCount, INTEG_ROWS)
    if (m < INTEG_MIN_ROWS) return
    val lo = marginBins + 1
    val hi = integBins - marginBins - 2
    val w = weak
    // Where the held line should be now, as a bin (for
    // the hold test).
    val holdBin = if (w != null) Math
      .round(
        (w.freq + w.slope * (nowSec - w.measSec)) / binW
      )
      .toInt() - integLoBin else -1

    val acc = FloatArray(integBins)
    val sm = FloatArray(integBins)
    val tmp = FloatArray(hi - lo + 1)
    var bestZ = 0.0; var bestBin = -1;
    var bestSlope = 0.0; var bestExcess = 0.0
    var bestSm: FloatArray? = null; var bestMedian = 0.0
    var holdZ = 0.0; var holdB = -1;
    var holdSlope = 0.0; var holdExcess = 0.0

    var s = -INTEG_MAX_SLOPE
    while (s <= INTEG_MAX_SLOPE + 1e-9) {
      java.util.Arrays.fill(acc, 0f)
      for (k in 0 until m) {
        val row =
          rowRing[(rowCount - 1 - k) % INTEG_ROWS]
        val shift =
          Math.round(s * k * frameSec / binW).toInt()
        for (
          b in marginBins until integBins - marginBins
        ) acc[b] += row[b - shift]
      }
      val inv = 1f / (3f * m)
      for (b in lo..hi) sm[b] =
        (acc[b - 1] + acc[b] + acc[b + 1]) * inv
      for (b in lo..hi) tmp[b - lo] = sm[b]
      tmp.sort()
      val med = tmp[tmp.size / 2].toDouble()
      for (b in lo..hi) tmp[b - lo] =
        abs(sm[b] - med.toFloat())
      tmp.sort()
      val sigma =
        maxOf(1.4826 * tmp[tmp.size / 2], 1e-4)

      val ground = isGroundSlopeFine(s)
      for (b in lo..hi) {
        val z = (sm[b] - med) / sigma
        if (
          !ground && z > bestZ &&
            abs(s) <= INTEG_MAX_SLOPE
        ) {
          bestZ = z; bestBin = b; bestSlope = s;
          bestExcess = sm[b] - med; bestMedian = med
          bestSm = sm.copyOf()
        }
        // The held line must keep its own drift: a hold
        // on a ground carrier ends once its slope
        // matches -dD/dt.
        if (holdBin >= 0 &&
          abs(b - holdBin) <= HOLD_BINS && z > holdZ &&
          !ground &&
          abs(s - (w?.slope ?: s)) <= HOLD_SLOPE_TOL) {
          holdZ = z; holdB = b; holdSlope = s;
          holdExcess = sm[b] - med
        }
      }
      s += INTEG_SLOPE_STEP
    }

    if (w != null) {
      // A better, different line (clearly stronger and
      // away from the held one) replaces it.
      val betterElsewhere = bestBin >= 0 &&
        bestZ >= INTEG_Z_ACQ &&
        bestExcess >= INTEG_MIN_EXCESS &&
        bestZ > 1.5 * maxOf(holdZ, 1.0) &&
          abs(
            (integLoBin + bestBin) * binW - (
              w.freq + w.slope * (nowSec - w.measSec)
            )
          ) > 40.0
      if (
        isGroundSlopeFine(w.slope) || betterElsewhere
      ) {
        weak = null; pending = null; pendingHits = 0;
        return
      }
      if (holdB >= 0 && holdZ >= INTEG_Z_HOLD) {
        w.freq = 0.5 * w.freq + 0.5 * (
          integLoBin + holdB
        ) * binW
        w.slope = 0.5 * w.slope + 0.5 * holdSlope
        w.measSec = nowSec
        w.excess = holdExcess
        w.lastConfirmSec = nowSec
      } else if (
        nowSec - w.lastConfirmSec > WEAK_RELEASE_SEC
      ) {
        weak = null
      }
      return
    }

    // Acquisition: strong enough, a narrow line (not a
    // plateau left by a smeared sweeper) and seen
    // repeatedly.
    var ok = bestBin >= 0 && bestZ >= INTEG_Z_ACQ &&
      bestExcess >= INTEG_MIN_EXCESS
    if (ok) {
      val sb = bestSm!!
      val side = maxOf(
        sb[maxOf(bestBin - NARROW_BINS, lo)],
        sb[minOf(bestBin + NARROW_BINS, hi)]
      ).toDouble()
      ok = (sb[bestBin] - side) >= 0.5 * (
        sb[bestBin] - bestMedian
      )
    }
    if (!ok) {
      if (pending != null && ++pendingMisses > 2) {
        pending = null; pendingHits = 0;
        pendingMisses = 0
      }
      return
    }
    val f = (integLoBin + bestBin) * binW
    val p = pending
    if (p != null) {
      val expect =
        p.freq + p.slope * (nowSec - p.measSec)
      if (abs(expect - f) <= PENDING_TOL_HZ) {
        pendingHits++
        pendingMisses = 0
      } else { pendingHits = 1; pendingMisses = 0 }
    } else { pendingHits = 1; pendingMisses = 0 }
    pending = Weak(f, bestSlope, nowSec, bestExcess)
    if (pendingHits >= INTEG_CONFIRMS) {
      weak = Weak(f, bestSlope, nowSec, bestExcess)
      pending = null; pendingHits = 0; pendingMisses = 0
    }
  }
  private var pendingMisses = 0
```

### CwDemodulator.kt, parte 6 de 6

```kotlin
  fun process(block: IqBlock, out: ShortArray): Int {
    var n = 0
    for (idx in 0 until block.length) {
      val i0 = block.i[idx]
      val q0 = block.q[idx]

      ringI[ringPos] = i0
      ringQ[ringPos] = q0
      ringPos = (ringPos + 1) % fftSize
      if (++sinceFrame >= hop) {
        sinceFrame = 0; analyse()
      }

      // carrier -> 0 Hz
      val c = cos(mixPhase)
      val s = sin(mixPhase)
      mixPhase -= 2 * PI * carrierHz / sampleRateHz
      if (mixPhase < -2 * PI) mixPhase += 2 * PI
      val mi = i0 * c - q0 * s
      val mq = i0 * s + q0 * c
      var zi = mi
      var zq = mq
      for (st in 0 until stages) {
        zi = lpI[st].process(zi)
        zq = lpQ[st].process(zq)
      }
      var di = mi
      var dq = mq
      for (st in 0 until decStages) {
        di = decI[st].process(di);
        dq = decQ[st].process(dq)
      }
      val decEnv = Math.sqrt(di * di + dq * dq)
      decodeEnvelope = decEnv
      val env = Math.sqrt(zi * zi + zq * zq)
      lastEnvelope = env
      // 0 Hz -> steady pitch
      val ct = cos(tonePhase)
      val st2 = sin(tonePhase)
      tonePhase += 2 * PI * toneHz / sampleRateHz
      if (tonePhase > 2 * PI) tonePhase -= 2 * PI
      val v = zi * ct - zq * st2

      val sample = (v * Short.MAX_VALUE * gain).toInt()
        .coerceIn(
          Short.MIN_VALUE.toInt(),
          Short.MAX_VALUE.toInt()
        )
      if (n < out.size) out[n++] = sample.toShort()
      envelopeSink?.invoke(decEnv)
    }
    return n
  }

  /**
   * Receives the narrow-band envelope once per output
   * sample (used by the Morse decoder).
   */
  var envelopeSink: ((Double) -> Unit)? = null

  companion object {
    /**
     * Bandwidth of the decoder's own filter: about 1.7
     * x the dot rate of a 15 wpm beacon, still fine up
     * to ~25 wpm.
     */
    const val DECODE_BW_HZ = 28.0
    const val TRACK_ALPHA = 0.10
    const val TRACK_BETA = 0.0005
    const val SWITCH_NEAR_HZ = 80.0
    const val SWITCH_MARGIN_DB = 6.0
    const val FULL_FRAME_DB = 6.0
    const val TRACK_GATE_HZ = 45.0
    const val MAX_DRIFT_HZ_S = 8.0
    const val ASSIST_AFTER_SEC = 3.0
    const val ASSIST_ALPHA = 0.08
    // only clearly visible frames feed the carrier
    // model
    const val HIST_PROM_DB = 17.0
    const val FIT_HISTORY_SEC = 150.0
    const val FIT_MIN_SPACING_SEC = 0.5
    const val FIT_MIN_POINTS = 14
    const val FIT_MIN_SPAN_SEC = 25.0
    const val FIT_TIME_SCALE = 100.0
    const val FIT_GATE_HZ = 30.0
    const val FIT_RESET_HITS = 80
    const val FIT_MIN_REJECT_HZ = 10.0
    const val FIT_PULL = 0.05
    const val ASSIST_GATE_HZ = 35.0
    const val ASSIST_MAX_SLOPE = 1.5
    const val ASSIST_BETA = 0.0015
    const val HOLDOVER_SEC = 25.0
    const val PROM_DB = 9.0
    const val QUALIFY_PROM_DB = 15.0
    const val ASSOC_HZ = 25.0
    const val TRACK_WINDOW_SEC = 3.5
    const val MISS_DROP_SEC = 3.0
    const val MIN_HIT_FRACTION = 0.2
    const val MAX_SLOPE_HZ_S = 12.0
    const val LOCK_AFTER_SEC = 4.0
    const val RELEASE_AFTER_SEC = 4.0

    // Weak-carrier integrator
    // +-600 Hz around the pitch (a 1 ppm dongle error
    // alone is +-435 Hz at 435 MHz)
    const val INTEG_SEARCH_HZ = 600.0
    // below this -dD/dt a ground carrier cannot be told
    // from the satellite
    const val INTEG_GROUND_MIN = 1.5
    const val INTEG_GROUND_TOL = 1.0
    const val HOLD_SLOPE_TOL = 1.5
    // room for the drift shear at the window edges
    const val INTEG_MARGIN_HZ = 150.0
    // ~15 s of 42.7 ms frames
    const val INTEG_ROWS = 360
    // start evaluating after ~5 s
    const val INTEG_MIN_ROWS = 120
    // every ~0.5 s
    const val INTEG_EVAL_FRAMES = 12
    const val INTEG_MAX_SLOPE = 5.0         // Hz/s
    const val INTEG_SLOPE_STEP = 0.5
    // noise alone peaks at z 5-7 over the whole search
    const val INTEG_Z_ACQ = 9.0
    const val INTEG_Z_HOLD = 6.0
    // avoids locking on a statistical blip in a very
    // quiet channel
    const val INTEG_MIN_EXCESS = 0.40
    // consecutive consistent detections (~1.5 s)
    const val INTEG_CONFIRMS = 3
    const val PENDING_TOL_HZ = 15.0
    const val HOLD_BINS = 3
    const val NARROW_BINS = 6
    const val WEAK_RELEASE_SEC = 10.0
    const val GROUND_SLOPE_MIN = 5.0
    const val GROUND_SLOPE_TOL = 2.0
    private const val LN2 = 0.6931471805599453
    // 3-bin average of a carrier's excess -> average
    // C/N0 in Hz (Hann bins: peak bin power = C/N0 *
    // N/(1.5 fs)).
    const val CN0_PER_EXCESS_HZ = 35.2
  }
}
```

## FineSpectrum.kt

Capítulo 9. La cascada de alta resolución.

Ruta: `core/…/radio/sensors/demod/FineSpectrum.kt`

```kotlin
package com.hj8mec.radio.sensors.demod

import com.hj8mec.radio.sensors.FFT
import java.util.concurrent.atomic.AtomicReference
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.log10

/**
 * Narrow, high-resolution spectrum of the
 * Doppler-corrected channel, for the "fine waterfall".
 *
 * The wide waterfall covers 960 kHz with ~940 Hz per
 * bin, which can never show a CW beacon (a few tens of
 * Hz wide). This one looks at +-[spanHz] of the channel
 * after the software Doppler tuner with ~6 Hz bins, so:
 * - the satellite shows as a steady vertical line at
 * its pitch marker,
 * - every stationary ground carrier shows as a curve
 * sweeping across (its slope is -dD/dt), which is how a
 * weak recording has to be examined. Averaging a few
 * frames per row and taking the maximum of the bins
 * that fall in one pixel keeps narrow lines visible
 * (SkyRoof's idea of heavily oversampled spectra: far
 * better narrowband sensitivity than a coarse FFT).
 *
 * Rows are 0..1 values ready for
 * [com.hj8mec.radio.ui.components.WaterfallState.
 * pushSpectrum], on the same
 * [com.hj8mec.radio.sensors.WaterfallScale] as the wide
 * waterfall.
 */
class FineSpectrum(
  private val sampleRateHz: Int,
  private val spanHz: Double,
  private val columns: Int = 160
) {
  private val n = 8192
  private val win = DoubleArray(n) {
    0.5 - 0.5 * cos(2 * PI * it / (n - 1))
  }
  private val ringI = DoubleArray(n)
  private val ringQ = DoubleArray(n)
  private var pos = 0
  private var since = 0
  private val hop = n / 2
  private val binHz = sampleRateHz.toDouble() / n
  private val half = (spanHz / binHz).toInt()
  private val acc = DoubleArray(2 * half)
  private var accCount = 0
  private val out = AtomicReference<FloatArray?>(null)

  fun feed(block: IqBlock) {
    for (k in 0 until block.length) {
      ringI[pos] = block.i[k]
      ringQ[pos] = block.q[k]
      pos = (pos + 1) % n
      if (++since >= hop) { since = 0; frame() }
    }
  }

  private fun frame() {
    val re = DoubleArray(n)
    val im = DoubleArray(n)
    for (k in 0 until n) {
      val idx = (pos + k) % n
      re[k] = ringI[idx] * win[k]
      im[k] = ringQ[idx] * win[k]
    }
    FFT.transform(re, im)
    // bins -half until half around DC
    for (b in -half until half) {
      val idx = (b + n) % n
      acc[b + half] +=
        re[idx] * re[idx] + im[idx] * im[idx]
    }
    accCount++
    if (accCount < FRAMES_PER_ROW) return
    // One row: noise reference = median, then max-pool
    // into pixel columns.
    val sorted = acc.copyOf().also { it.sort() }
    val median = (
      sorted[sorted.size / 2] / accCount
    ).coerceAtLeast(1e-30)
    val row = FloatArray(columns)
    val per = acc.size.toDouble() / columns
    for (c in 0 until columns) {
      val from = (c * per).toInt()
      val to = ((c + 1) * per).toInt()
        .coerceAtMost(acc.size).coerceAtLeast(from + 1)
      var mx = 0.0
      for (i in from until to) if (acc[i] > mx) mx =
        acc[i]
      val relDb = 10.0 * log10(
        mx / accCount / median + 1e-12
      ) - MAX_POOL_BIAS_DB
      row[
        c
      ] = com.hj8mec.radio.sensors.WaterfallScale.value(
        relDb
      )
    }
    java.util.Arrays.fill(acc, 0.0)
    accCount = 0
    out.set(row)
  }

  /**
   * The newest finished row, once; null when none is
   * ready.
   */
  fun takeRow(): FloatArray? = out.getAndSet(null)

  companion object {
    // ~0.5 s per row at 48 kS/s
    const val FRAMES_PER_ROW = 3
    // max of ~13 noise bins sits this far above their
    // median
    private const val MAX_POOL_BIAS_DB = 5.0
  }
}
```

## CwDecoder.kt

Capítulo 9. De los pulsos a las letras.

Ruta: `core/…/radio/sensors/demod/CwDecoder.kt`

```kotlin
package com.hj8mec.radio.sensors.demod

/**
 * Adaptive Morse decoder working on the narrow-band
 * envelope of [CwDemodulator].
 *
 * The envelope is reduced to 200 frames/s and smoothed;
 * the on/off threshold sits between the noise floor
 * (20th percentile of the last 6 s) and the key-down
 * level (90th percentile) with hysteresis. The dot
 * length is learned from the keying itself (8-40 wpm),
 * so no speed setting is needed. Decoding only runs
 * while the caller says the carrier is locked, because
 * an unlocked tracker means the envelope is just noise
 * and would print garbage.
 */
class CwDecoder(
  private val sampleRateHz: Int,
  private val onText: (String) -> Unit
) {
  private val frameLen = sampleRateHz / FRAMES_PER_SEC
  private val frameMs = 1000.0 / FRAMES_PER_SEC
  private var acc = 0.0
  private var accN = 0

  private val ring = DoubleArray(6 * FRAMES_PER_SEC)
  private var ringPos = 0
  private var ringCount = 0
  private var sinceStats = 0
  private var lo = 0.0
  private var hi = 0.0
  private var s1 = 0.0
  private var s2 = 0.0

  private var on = false
  private var run = 0
  private var dotMs = 60.0
  private val pending = StringBuilder()
  private var spaceEmitted = true

  /** Everything decoded so far (capped). */
  val text = StringBuilder()

  fun feed(envelope: Double, gate: Boolean) {
    acc += envelope
    if (++accN < frameLen) return
    val e = acc / accN
    acc = 0.0
    accN = 0
    frame(e, gate)
  }

  private fun frame(e: Double, gate: Boolean) {
    val sm = (e + s1 + s2) / 3.0
    s2 = s1
    s1 = e
    ring[ringPos] = sm
    ringPos = (ringPos + 1) % ring.size
    if (ringCount < ring.size) ringCount++
    if (
      ++sinceStats >= 40 && ringCount >= FRAMES_PER_SEC
    ) {
      sinceStats = 0
      val a = ring.copyOf(ringCount)
      a.sort()
      lo = a[(ringCount * 0.20).toInt()]
      hi = a[
        (ringCount * 0.90).toInt()
          .coerceAtMost(ringCount - 1)
      ]
    }

    val span = hi - lo
    val usable =
      gate && lo > 0.0 && hi > MIN_KEY_RATIO * lo
    val onThr = lo + 0.55 * span
    val offThr = lo + 0.35 * span
    val next = if (!usable) false else if (
      on
    ) sm > offThr else sm > onThr

    if (next == on) {
      run++
      if (!on) spaceTick()
    } else {
      if (on) markEnded() else spaceTick()
      on = next
      run = 1
    }
  }

  private fun markEnded() {
    val ms = run * frameMs
    if (ms < maxOf(22.0, 0.4 * dotMs)) return // glitch
    val dash = ms > 2.0 * dotMs
    pending.append(if (dash) '-' else '.')
    dotMs = (
      0.7 * dotMs + 0.3 * (if (dash) ms / 3.0 else ms)
    ).coerceIn(30.0, 150.0)
    spaceEmitted = false
    if (pending.length > 7) flushChar()
  }

  private fun spaceTick() {
    val ms = run * frameMs
    if (
      pending.isNotEmpty() && ms > 2.2 * dotMs
    ) flushChar()
    if (
      !spaceEmitted && pending.isEmpty() &&
        ms > 5.0 * dotMs
    ) {
      emit(" ")
      spaceEmitted = true
    }
  }

  private fun flushChar() {
    val c = MORSE[pending.toString()] ?: '?'
    pending.clear()
    emit(c.toString())
  }

  private fun emit(s: String) {
    text.append(s)
    if (text.length > 4000) text.delete(0, 1000)
    onText(s)
  }

  /**
   * Estimated keying speed in words per minute (PARIS).
   */
  val wpm: Double get() = 1200.0 / dotMs

  companion object {
    const val FRAMES_PER_SEC = 200
    /**
     * key-down level vs noise floor needed before
     * anything is printed (noise alone sits near 1.6).
     */
    const val MIN_KEY_RATIO = 3.6

    val MORSE: Map<String, Char> = mapOf(
      ".-" to 'A', "-..." to 'B', "-.-." to
        'C', "-.." to 'D', "." to 'E', "..-." to 'F',
      "--." to 'G', "...." to 'H', ".." to
        'I', ".---" to 'J', "-.-" to 'K', ".-.." to 'L',
      "--" to 'M', "-." to 'N', "---" to 'O', ".--." to
        'P', "--.-" to 'Q', ".-." to 'R',
      "..." to 'S', "-" to 'T', "..-" to 'U', "...-" to
        'V', ".--" to 'W', "-..-" to 'X',
      "-.--" to 'Y', "--.." to 'Z',
      "-----" to '0', ".----" to '1', "..---" to
        '2', "...--" to '3', "....-" to '4',
      "....." to '5', "-...." to '6', "--..." to
        '7', "---.." to '8', "----." to '9',
      ".-.-.-" to '.', "--..--" to ',', "..--.." to
        '?', "-..-." to '/', "-...-" to '=',
      "-....-" to '-', ".-.-." to '+'
    )
  }
}
```

## KostkaBeacon.kt

Capítulo 9. La telemetría de la baliza KOSTKA.

Ruta: `core/…/radio/sensors/demod/KostkaBeacon.kt`

```kotlin
package com.hj8mec.radio.sensors.demod

/**
 * KOSTKA's CW beacon: "DE OK0KST = U<n>R<n>T<n>P<n>
 * AR". U = total minutes powered, R = radio resets, T =
 * microcontroller °C, P = power-amplifier °C.
 *
 * Only a complete group closed by AR is read, so a
 * half-decoded number is never reported. The team has
 * not said how negative temperatures are sent, so a
 * temperature is kept as the characters received and
 * gets a numeric value only when it is a plain
 * (optionally "-" prefixed) number.
 */
object KostkaBeacon {

  data class Reading(
    val uptimeMin: Long,
    val radioResets: Int,
    val mcuTemp: String,
    val paTemp: String
  ) {
    val mcuTempC: Int? get() = mcuTemp.toIntOrNull()
    val paTempC: Int? get() = paTemp.toIntOrNull()
    fun summary(): String =
      "uptime $uptimeMin min, radio resets " +
        "$radioResets, MCU $mcuTemp °C, PA $paTemp " +
        "°C"
  }

  // "AR" arrives either as two letters or, sent as the
  // prosign, as '+'.
  private val PATTERN = Regex(
      """U ?(\d{1,9}) ?R ?(\d{1,6}) ?T""" +
      """ ?([-A-Z]?\d{1,3}) ?P ?([-A-Z]?\d{1,3})""" +
      """ ?(?:AR|\+)"""
  )

  /** The latest complete beacon in [text], or null. */
  fun parse(text: String): Reading? = PATTERN
    .findAll(text).lastOrNull()?.destructured
    ?.let { (u, r, t, p) ->
    Reading(u.toLong(), r.toInt(), t, p)
  }
}
```

---

[← Anterior](06-nucleo-filtrar-y-demodular.md) · [Índice](../README.md) · [Siguiente →](08-nucleo-paquetes.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
