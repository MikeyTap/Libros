[← Anterior](04-nucleo-la-puerta-de-cobre.md) · [Índice](../README.md) · [Siguiente →](06-nucleo-filtrar-y-demodular.md)

# Códice, tomo V. Núcleo: mensajeros, audio y sentidos

Captura, audio, grabación, espectro y sensores del teléfono.

## SdrStreamEngine.kt

Capítulo 4. Lee el USB sin que el procesado lo frene.

Ruta: `core/…/radio/sensors/SdrStreamEngine.kt`

```kotlin
package com.hj8mec.radio.sensors

import com.hj8mec.radio.sensors.demod.AnalogDemodulator
import com.hj8mec.radio.sensors.rtlsdr.RtlSdrDevice
import java.util.concurrent.ArrayBlockingQueue
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicLong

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

  fun start() {
    if (running) return
    running = true

    usbThread = Thread({
      runCatching {
        device.streamBlocks(
          running = { running }
        ) { block ->
          received.incrementAndGet()
          val arrived =
            Arrived(block, System.nanoTime())
          if (!iqQueue.offer(arrived)) {
            // DSP is behind: discard the oldest, keep
            // the stream current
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
    usbThread = null; dspThread = null;
    audioThread = null
    iqQueue.clear(); audioQueue.clear()
  }
}
```

## LiveAudioPlayer.kt

Capítulo 4. Reproduce el audio demodulado.

Ruta: `core/…/radio/sensors/LiveAudioPlayer.kt`

```kotlin
package com.hj8mec.radio.sensors

import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack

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

## WavRecorder.kt

Capítulos 4 y 12. Escribe archivos WAV.

Ruta: `core/…/radio/sensors/WavRecorder.kt`

```kotlin
package com.hj8mec.radio.sensors

import java.io.File
import java.io.RandomAccessFile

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

## AudioScopeEngine.kt

Capítulo 4. Analiza y graba el micrófono.

Ruta: `core/…/radio/sensors/AudioScopeEngine.kt`

### AudioScopeEngine.kt, parte 1 de 2

```kotlin
package com.hj8mec.radio.sensors

import android.annotation.SuppressLint
import android.content.Context
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.channels.awaitClose
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.callbackFlow
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import java.io.File
import java.io.RandomAccessFile
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.math.cos
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.sqrt

private const val SAMPLE_RATE = 44100
private const val FFT_SIZE = 1024

/**
 * Turns the device's microphone input into a live audio
 * spectrum (for a waterfall display) and can optionally
 * record the same PCM stream to a WAV file. This is an
 * AUDIO analyzer, not an RF receiver — it visualizes
 * whatever reaches the mic, typically a radio's
 * headphone/speaker output held near the phone, not the
 * UHF signal itself.
 */
class AudioScopeEngine(private val context: Context) {

  @Volatile private var recordingOut:
    RandomAccessFile? =
    null
  @Volatile private var recordingBytes: Long = 0L
  @Volatile private var recordingFile: File? = null

  val isRecording: Boolean
    get() = recordingOut != null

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
        0.5 - 0.5 * cos(
          2 * Math.PI * i / (FFT_SIZE - 1)
        )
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
          for (i in 0 until read) byteBuf.putShort(
            pcm[i]
          )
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
          // cold-to-warm; this keeps the quiet
          // microphone background dark.
          mags[i] = (
            ((db + 70.0) / 70.0).coerceIn(
              0.0, 1.0
            ) * 0.75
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

### AudioScopeEngine.kt, parte 2 de 2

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

  fun listRecordings(): List<File> {
    val dir = File(
      context.getExternalFilesDir(null), "grabaciones"
    )
    return dir.listFiles { f -> f.extension == "wav" }
      ?.sortedByDescending { it.lastModified() }
      ?: emptyList()
  }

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

  fun listCaptures(): List<File> {
    val dir = File(
      context.getExternalFilesDir(null), "capturas"
    )
    return dir.listFiles { f -> f.extension == "png" }
      ?.sortedByDescending { it.lastModified() }
      ?: emptyList()
  }

  private fun writeWavHeader(
    out: RandomAccessFile, pcmBytes: Long
  ) {
    val channels = 1
    val bitsPerSample = 16
    val byteRate =
      SAMPLE_RATE * channels * bitsPerSample / 8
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
    putIntLE(4, (36 + pcmBytes).toInt())
    putStr(8, "WAVE")
    putStr(12, "fmt ")
    putIntLE(16, 16)
    putShortLE(20, 1) // PCM
    putShortLE(22, channels)
    putIntLE(24, SAMPLE_RATE)
    putIntLE(28, byteRate)
    putShortLE(32, channels * bitsPerSample / 8)
    putShortLE(34, bitsPerSample)
    putStr(36, "data")
    putIntLE(40, pcmBytes.toInt())
    out.seek(0)
    out.write(header)
  }
}
```

## RfScopeEngine.kt

Capítulo 4. El espectro de radiofrecuencia y la escala de la cascada.

Ruta: `core/…/radio/sensors/RfScopeEngine.kt`

```kotlin
package com.hj8mec.radio.sensors

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.log10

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

## FFT.kt

Capítulo 4. La transformada rápida de Fourier.

Ruta: `core/…/radio/sensors/FFT.kt`

```kotlin
package com.hj8mec.radio.sensors

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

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

## LocationTracker.kt

Capítulo 5. La posición del teléfono.

Ruta: `core/…/radio/sensors/LocationTracker.kt`

```kotlin
package com.hj8mec.radio.sensors

import android.annotation.SuppressLint
import android.content.Context
import android.location.Location
import android.location.LocationListener
import android.location.LocationManager
import android.os.Bundle
import kotlinx.coroutines.channels.awaitClose
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.callbackFlow

data class GeoFix(
  val latDeg: Double,
  val lonDeg: Double,
  val altMeters: Double,
  val accuracyMeters: Float
)

/**
 * Wraps the platform LocationManager (GPS + network) —
 * no Play Services dependency so it keeps working on
 * rugged/offline field devices.
 */
class LocationTracker(private val context: Context) {

  @SuppressLint("MissingPermission")
  fun fixes(): Flow<GeoFix> = callbackFlow {
    val manager = context.getSystemService(
      Context.LOCATION_SERVICE
    ) as LocationManager

    val listener = object : LocationListener {
      override fun onLocationChanged(
        location: Location
      ) {
        trySend(
          GeoFix(
            latDeg = location.latitude,
            lonDeg = location.longitude,
            altMeters = if (
              location.hasAltitude()
            ) location.altitude else 0.0,
            accuracyMeters = if (
              location.hasAccuracy()
            ) location.accuracy else -1f
          )
        )
      }

      @Deprecated("Deprecated in Java")
      override fun onStatusChanged(
        provider: String?, status: Int, extras: Bundle?
      ) {}
      override fun onProviderEnabled(
        provider: String
      ) {}
      override fun onProviderDisabled(
        provider: String
      ) {}
    }

    val providers = listOf(
      LocationManager.GPS_PROVIDER,
      LocationManager.NETWORK_PROVIDER
    )
      .filter { manager.isProviderEnabled(it) }

    providers.forEach { provider ->
      manager.requestLocationUpdates(
        provider, 2000L, 1f, listener
      )
      manager.getLastKnownLocation(provider)
        ?.let { listener.onLocationChanged(it) }
    }

    awaitClose { manager.removeUpdates(listener) }
  }
}
```

## OrientationTracker.kt

Capítulo 5. Hacia dónde apunta el teléfono.

Ruta: `core/…/radio/sensors/OrientationTracker.kt`

```kotlin
package com.hj8mec.radio.sensors

import android.content.Context
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import kotlinx.coroutines.channels.awaitClose
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.callbackFlow

data class DeviceAttitude(
  // compass heading, 0 = true-ish North (magnetic,
  // uncorrected)
  val azimuthDeg: Float,
  val pitchDeg: Float,
  val rollDeg: Float,
  // instantaneous gyroscope magnitude, for a
  // "stabilizing" HUD cue
  val angularRateDegPerSec: Float
)

/**
 * Fuses the rotation-vector sensor (accelerometer +
 * magnetometer + gyroscope) for a stable compass
 * heading, and reads the raw gyroscope separately to
 * drive the HUD's angular-rate indicator.
 */
class OrientationTracker(private val context: Context) {

  fun attitude(): Flow<DeviceAttitude> = callbackFlow {
    val sensorManager = context.getSystemService(
      Context.SENSOR_SERVICE
    ) as SensorManager
    val rotationSensor = sensorManager.getDefaultSensor(
      Sensor.TYPE_ROTATION_VECTOR
    )
    val gyroSensor = sensorManager.getDefaultSensor(
      Sensor.TYPE_GYROSCOPE
    )
    val accelSensor = sensorManager.getDefaultSensor(
      Sensor.TYPE_ACCELEROMETER
    )
    val magSensor = sensorManager.getDefaultSensor(
      Sensor.TYPE_MAGNETIC_FIELD
    )

    val rotationMatrix = FloatArray(9)
    val orientationValues = FloatArray(3)
    var lastAccel: FloatArray? = null
    var lastMag: FloatArray? = null
    var angularRate = 0f

    fun emit(
      azimuthRad: Float, pitchRad: Float, rollRad: Float
    ) {
      trySend(
        DeviceAttitude(
          azimuthDeg = (
            (
              Math.toDegrees(
                azimuthRad.toDouble()
              ) + 360
            ) % 360
          ).toFloat(),
          pitchDeg = Math.toDegrees(pitchRad.toDouble())
            .toFloat(),
          rollDeg = Math.toDegrees(rollRad.toDouble())
            .toFloat(),
          angularRateDegPerSec = angularRate
        )
      )
    }

    val listener = object : SensorEventListener {
      override fun onSensorChanged(event: SensorEvent) {
        when (event.sensor.type) {
          Sensor.TYPE_ROTATION_VECTOR -> {
            SensorManager.getRotationMatrixFromVector(
              rotationMatrix, event.values
            )
            SensorManager.getOrientation(
              rotationMatrix, orientationValues
            )
            emit(
              orientationValues[0],
              orientationValues[1],
              orientationValues[2]
            )
          }
          Sensor.TYPE_GYROSCOPE -> {
            val x = event.values[0];
            val y = event.values[1];
            val z = event.values[2]
            angularRate = Math.toDegrees(
              kotlin.math.sqrt(
                (x * x + y * y + z * z).toDouble()
              )
            ).toFloat()
          }
          Sensor.TYPE_ACCELEROMETER -> {
            if (rotationSensor == null) {
              lastAccel = event.values.clone()
            }
          }
          Sensor.TYPE_MAGNETIC_FIELD -> {
            if (rotationSensor == null) {
              lastMag = event.values.clone()
            }
          }
        }

        // Fallback path for devices without a
        // rotation-vector sensor.
        if (rotationSensor == null) {
          val accel = lastAccel
          val mag = lastMag
          if (accel != null && mag != null) {
            val r = FloatArray(9)
            if (
              SensorManager.getRotationMatrix(
                r, null, accel, mag
              )
            ) {
              SensorManager.getOrientation(
                r, orientationValues
              )
              emit(
                orientationValues[0],
                orientationValues[1],
                orientationValues[2]
              )
            }
          }
        }
      }

      override fun onAccuracyChanged(
        sensor: Sensor?, accuracy: Int
      ) {}
    }

    rotationSensor?.let {
      sensorManager.registerListener(
        listener, it, SensorManager.SENSOR_DELAY_GAME
      )
    }
    gyroSensor?.let {
      sensorManager.registerListener(
        listener, it, SensorManager.SENSOR_DELAY_GAME
      )
    }
    if (rotationSensor == null) {
      accelSensor?.let {
        sensorManager.registerListener(
          listener, it, SensorManager.SENSOR_DELAY_GAME
        )
      }
      magSensor?.let {
        sensorManager.registerListener(
          listener, it, SensorManager.SENSOR_DELAY_GAME
        )
      }
    }

    awaitClose {
      sensorManager.unregisterListener(listener)
    }
  }
}
```

---

[← Anterior](04-nucleo-la-puerta-de-cobre.md) · [Índice](../README.md) · [Siguiente →](06-nucleo-filtrar-y-demodular.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
