[← Anterior](11-las-imagenes-dos-casos-dificiles.md) · [Índice](README.md) · [Siguiente →](13-la-ciudad-entera.md)

# Capítulo 12. La memoria honrada

El archivo de la estación Heliópolis era la única sala sin ventanas. La doctora Valcárcel encendió una sola lámpara.

—Una pasada dura unos minutos —dijo—. Después el satélite se va. ¿Qué queda?

—Lo que hayamos escrito.

—Entonces dime qué escribirías.

—El audio.

—Imagina que dentro de un año alguien repara la cabecera SSTV del capítulo anterior y abre tu audio. Te pregunta de qué satélite es, a qué hora empezó, qué ganancia había, si se corrigió el Doppler, si se perdieron bloques y con qué versión del programa se grabó.

Teseo calló.

—Un archivo sin esas respuestas es un objeto encontrado en la playa. Hoy aprenderás a guardar **pruebas**.

> **Axioma del arquitecto.** Una grabación sin su historia no se puede volver a juzgar.

Es la **tercera Ley** convertida en código.

## Escena 1: El inventario

—Antes de escribir una sola línea de grabación, el programa define **qué es** una pasada. Son clases de datos del archivo `PassLog.kt`.

### Un punto por segundo

```kotlin
/**
 * One-per-second sample of where the satellite was and
 * how strong the channel was.
 */
data class TimelinePoint(
  val utcMs: Long,
  val elevationDeg: Double?,
  val azimuthDeg: Double?,
  val rangeKm: Double?,
  val dopplerHz: Double?,
  val levelDbfs: Float,
  /**
   * Doppler shift the software tuner was applying at
   * this moment (null when Doppler was off / no orbit).
   */
  val appliedDopplerHz: Double? = null,
  /**
   * CW only: true while the carrier tracker is locked
   * to a steady line.
   */
  val cwLocked: Boolean? = null,
  /**
   * CW only: carrier position relative to the nominal
   * pitch, i.e. the residual tuning error the tracker
   * found.
   */
  val cwResidualHz: Double? = null,
  /**
   * CW only: strength of the tracked line over the
   * noise (dB).
   */
  val cwSnrDb: Double? = null,
  /**
   * CW only: offset (Hz from the nominal pitch) of a
   * weak steady line found by the long-integration
   * detector (advisory).
   */
  val cwWeakCandidateHz: Double? = null,
  /**
   * CW only: estimated average C/N0 (dB-Hz) of that
   * weak line.
   */
  val cwWeakCn0Db: Double? = null,
  /**
   * CW only: the carrier is followed through the
   * long-integration detector alone (no single frame
   * shows it).
   */
  val cwAssisted: Boolean? = null,
  /**
   * CW only: where the narrow filter sat in the channel
   * (Hz; 700 = nominal pitch). The carrier curve of the
   * pass.
   */
  val cwCarrierHz: Double? = null,
  /**
   * Share (%) of raw 8-bit I/Q samples stuck at 0/255
   * during the last second: front-end overload.
   */
  val adcClipPct: Double? = null,
  /**
   * Raw I/Q level (dBFS of the 8-bit ADC) during the
   * last second.
   */
  val adcRmsDbfs: Double? = null,
  /**
   * The user's frequency offset (Hz) and the tuner gain
   * in force at this moment.
   */
  val offsetHz: Double? = null,
  val gainDb: Double? = null,
  /**
   * I/Q blocks the app had to drop since the recording
   * started (each one is a gap in the files).
   */
  val droppedBlocks: Long? = null
)
```

Es la foto de un segundo: dónde estaba el satélite, cuánto Doppler se aplicaba, qué hacía el rastreador de telegrafía, cuánto saturaba el conversor y cuántos bloques se habían perdido.

—Casi todos los campos terminan en `?` —observó Teseo.

—¿Por qué?

—Porque pueden no existir. Sin elementos orbitales no hay elevación. Fuera de telegrafía no hay enganche.

—Y `null` no es lo mismo que cero. Una elevación de cero grados es un satélite en el horizonte. Una elevación `null` es «no lo sé».

### Lo que pudo dañar la grabación

```kotlin
/**
 * What may have damaged the recording, counted while it
 * ran.
 */
data class CaptureQuality(
  /**
   * Complex samples written/processed during the
   * recording.
   */
  val sdrSamples: Long,
  /** 8-bit I or Q values stuck at 0/255. */
  val saturatedValues: Long,
  val droppedBlocks: Long,
  val droppedSamples: Long,
  /**
   * Seconds of signal that never reached the app over
   * USB (estimate, about +-0.2 s); null if unknown.
   */
  val usbDeficitSec: Double?,
  val basebandSamples: Long,
  /** Baseband I/Q pairs that hit the 16-bit limit. */
  val basebandClipped: Long,
  /**
   * Monotonic seconds between the first and the last
   * USB block of the recording, and the samples that
   * arrived in it.
   */
  val monotonicSpanSec: Double? = null,
  val arrivedSamples: Long = 0L
) {
  val saturatedPct: Double get() = if (
    sdrSamples > 0
  ) 100.0 * saturatedValues / (
    2.0 * sdrSamples
  ) else 0.0
  val basebandClippedPct: Double get() = if (
    basebandSamples > 0
  ) 100.0 * basebandClipped / basebandSamples else 0.0
}
```

`saturatedPct` y `basebandClippedPct` no se guardan: se **calculan** al pedirlos, a partir de los contadores. Se guardan los hechos y se derivan las conclusiones. Observa que ambas protegen la división entre cero.

La saturación se divide entre `2.0 * sdrSamples` porque cada muestra compleja tiene dos valores.

### Todo lo sabido antes de empezar

```kotlin
data class PassSignalInfo(
  val kind: String,
  val format: String,
  val detail: String
)
```

```kotlin
/**
 * Everything known about a pass before it starts — the
 * "who/what/how it was received" half.
 */
data class PassInfo(
  val passId: String,
  val satelliteId: String,
  val satelliteName: String,
  val noradId: Int?,
  val origin: String,
  val signals: List<PassSignalInfo>,
  /**
   * The one signal this pass actually captured (the
   * others are just what the satellite can send).
   */
  val captured: PassSignalInfo,
  val freqMHz: Double,
  val receiveMode: String,
  val gainDb: Double,
  val squelch: Float,
  val dopplerCorrection: Boolean,
  val manualOffsetHz: Double,
  val callsign: String,
  val antenna: String,
  /**
   * Four-character grid square, the only station
   * position that leaves the app (see
   * [PassFormat.coarseLocator]).
   */
  val locator: String?,
  val tleName: String?,
  val tleLine1: String?,
  val tleLine2: String?,
  val appVersion: String,
  val sdrSampleRateHz: Int,
  val audioRateHz: Int,
  val iqRecorded: Boolean,
  /**
   * Low-pass cut-off of the channel filter that
   * produced the recorded baseband (Hz).
   */
  val channelBandwidthHz: Double = 0.0,
  /**
   * PPM correction the app applied to the dongle clock
   * error.
   */
  val sdrPpm: Double = 0.0,
  /**
   * Radio profile in use ("KOSTKA / 9k6"), blank when
   * none.
   */
  val profileLabel: String = "",
  /**
   * Where nominal + Doppler + offset sits in the
   * recorded I/Q, in Hz from its centre (the CW pitch,
   * or 0).
   */
  val basebandCarrierHz: Double = 0.0,
  /**
   * Half-width (Hz) up to which the recorded I/Q is
   * flat within 1 dB; 0 when unknown.
   */
  val iqFlatHz: Double = 0.0,
  /** Frequency the dongle itself was tuned to (Hz). */
  val dongleCentreHz: Long = 0L,
  /**
   * Phone clock minus network time (ms), null when the
   * phone could not tell. The Doppler uses network
   * time.
   */
  val clockErrorMs: Long? = null,
  /**
   * Fixed gain of the recorded I/Q: sample = channel
   * value x iqGain x 32767. 24 before 1.19.
   */
  val iqGain: Double = 24.0,
  /**
   * Symbol rate of the FSK/GMSK packet decoder that ran
   * on this pass; 0 when none ran.
   */
  val decoderBaud: Int = 0,
  /**
   * The selected signal's format when the app has no
   * decoder for it ("BPSK 1200"), else blank.
   */
  val noDecoderFor: String = ""
)
```

—Es una lista larga.

—Léela como las preguntas de un colega desconfiado. `freqMHz`, `gainDb`, `dopplerCorrection`, los elementos orbitales exactos que se usaron, `sdrPpm`, `iqGain`, `appVersion`. Y fíjate en `captured`.

El comentario precisa algo importante: un satélite puede ofrecer varias señales, pero cada pasada captura **una**: la que se había sintonizado. Las demás son solo lo que el satélite puede enviar.

`iqGain` tiene una historia: antes de la versión 1.19 la ganancia era 24. Sin ese campo, una grabación antigua se leería con la escala equivocada.

### El resumen, los archivos y los hallazgos

```kotlin
data class PassSummary(
  val startMs: Long,
  val endMs: Long,
  val maxElevationDeg: Double?,
  val maxElevationUtcMs: Long?,
  val aosElevationDeg: Double?,
  val aosAzimuthDeg: Double?,
  val losElevationDeg: Double?,
  val losAzimuthDeg: Double?,
  val minDopplerHz: Double?,
  val maxDopplerHz: Double?,
  val meanLevelDbfs: Double?,
  val maxLevelDbfs: Double?,
  /** Fastest change of the applied Doppler (Hz/s). */
  val maxDopplerRateHzS: Double? = null,
  val quality: CaptureQuality? = null,
  /**
   * UTC (ms) of sample 0 of the WAV files, from the USB
   * arrival times; null when unknown.
   */
  val firstSampleMs: Long? = null,
  /**
   * True when [firstSampleMs] was moved to network time
   * with clockErrorMs; false = phone clock.
   */
  val firstSampleOnNetworkTime: Boolean = false
) {
  val durationSec: Long get() =
    ((endMs - startMs) / 1000).coerceAtLeast(0)
}
```

```kotlin
data class PassFile(
  val name: String,
  val bytes: Long,
  val sha256: String,
  val role: String
)
```

```kotlin
/** One decoder that looked at the pass. */
data class DecoderRun(
  val name: String,
  val version: String,
  /**
   * "iq-live" (while receiving) or "iq-recorded"
   * (review of the saved baseband).
   */
  val input: String,
  val filters: String,
  val offsetsHz: List<Double>,
  val secondsProcessed: Double,
  val frames: Int
)
```
```kotlin
/**
 * Position of a BPSK carrier in the recorded I/Q
 * (measurement only, nothing is decoded).
 */
data class BpskMeasurement(
  val carrierHz: Double,
  val driftHzPerSec: Double,
  val atSec: Double,
  val windows: Int
) {
  /**
   * The 1.2 kbaud sidebands only survive the sideband
   * audio when the carrier is well inside it.
   */
  val outsideUsbAudio: Boolean get() =
    carrierHz < 300.0 || carrierHz > 2_800.0
}
```

```kotlin
/**
 * Everything about packets and signals the app measured
 * or decoded; the review after the pass completes it.
 */
data class SignalFindings(
  /**
   * Contents (hex) of the coherent, CRC-valid packets
   * of the live decoder, without repeats.
   */
  val liveHex: List<String> = emptyList(),
  /**
   * Contents (hex) found by the review of the recorded
   * I/Q.
   */
  val reviewHex: List<String> = emptyList(),
  /** "", "pending", "done" or "failed". */
  val reviewState: String = "",
  /**
   * Carrier offset estimated from the bursts, Hz from
   * the I/Q centre. Reported only, never added to the
   * tuning.
   */
  val detectedOffsetHz: Double? = null,
  val decoders: List<DecoderRun> = emptyList(),
  val bpsk: BpskMeasurement? = null
) {
  val distinctPackets: Int get() =
    (liveHex + reviewHex).toHashSet().size
}
```

```kotlin
data class PassRecordData(
  val info: PassInfo,
  val summary: PassSummary,
  val files: List<PassFile>,
  val decodedMessage: String,
  val notes: String,
  /**
   * What the app itself verified during the pass (as
   * opposed to the catalogue's expected signals).
   */
  val detection: String = "",
  /**
   * Operator markers: UTC time + label ("heard CW"
   * ...).
   */
  val markers: List<Pair<Long, String>> = emptyList(),
  val findings: SignalFindings = SignalFindings(),
  /**
   * The part of [detection] that does not depend on
   * packets (CW tracking, overload, markers ...).
   */
  val detectionOther: String = ""
)
```

Cada `PassFile` lleva su **SHA-256**. Cada `DecoderRun` dice qué decodificador miró la grabación, con qué filtros, en qué desplazamientos y durante cuántos segundos. Así, «cero paquetes» queda unido a **quién** buscó y **cómo**.

`SignalFindings` separa `liveHex`, lo hallado en vivo, de `reviewHex`, lo hallado al repasar. `distinctPackets` suma ambas listas y las convierte en un conjunto: un paquete visto por las dos cuenta **una** vez.

## Escena 2: El enigma de la hora cero

—Primer enigma del archivo. ¿En qué instante exacto ocurrió la primera muestra de la grabación?

—Cuando pulsé grabar, miro el reloj.

—El dato llega por USB en **bloques**. Cuando un bloque llega, ¿cuándo ocurrió su primera muestra?

—Antes. Al menos lo que dura el bloque.

—Y a veces mucho más, porque el sistema puede entregarlo con retraso. Sabes cuántas muestras han llegado en total y a qué ritmo se toman.

Teseo escribió.

```text
origen estimado = llegada − muestras / ritmo
```

—Cada bloque te da una estimación distinta, según el retraso que sufriera. ¿Haces la media?

—La media es lo habitual.

—¿Puede un bloque llegar **antes** de que existan sus muestras?

—No. —Teseo se detuvo—. Los retrasos solo pueden ser **positivos**. Todas las estimaciones son el origen verdadero más un error que nunca es negativo.

—¿Cuál está más cerca de la verdad?

—La **más temprana**. El **mínimo**, no la media.

```kotlin
/**
 * Called with every block that goes into the files,
 * before it is counted. [arrivalNanos] is the monotonic
 * time the USB transfer completed; [wallMs]/[nowNanos]
 * tie the monotonic clock to the phone clock;
 * [delaySec] is the group delay of the channel filter.
 */
@Synchronized
fun stampBlock(
  blockSamples: Int,
  arrivalNanos: Long,
  wallMs: Long,
  nowNanos: Long,
  delaySec: Double
) {
  if (closed) return
  if (anchorNanos == 0L) {
    anchorWallMs = wallMs; anchorNanos = nowNanos;
    filterDelaySec = delaySec
  }
  arrivedSincefirst += blockSamples
  // The block is complete when it arrives: its
  // first-sample time is no later than arrival -
  // samples so far. Late deliveries only make that
  // later, so the earliest value of the first 10 s is
  // the best one.
  if (arrivedSincefirst <= 10L * info.sdrSampleRateHz) {
    originNanos = minOf(
      originNanos,
      arrivalNanos - (
        arrivedSincefirst * 1_000_000_000.0 / info
          .sdrSampleRateHz
      ).toLong()
    )
  }
}
```

```kotlin
/**
 * Phone-clock UTC (ms) of sample 0 of the recordings,
 * or null before the first stamped block.
 */
@Synchronized
fun firstSamplePhoneMs(): Long? =
  if (originNanos == Long.MAX_VALUE) null
  else anchorWallMs + Math.round(
    (
      originNanos - anchorNanos
    ) / 1e6 - filterDelaySec * 1000.0
  )
```

Solo se usan los primeros 10 segundos. Más allá, la diferencia entre el reloj del receptor y el del teléfono empezaría a contar.

### Dos relojes

—Veo dos relojes: `arrivalNanos` y `wallMs`.

- El reloj **monótono** solo avanza. Sirve para medir intervalos, pero no sabe qué hora es.
- El reloj **de pared** sabe la hora, pero el sistema lo puede ajustar y hacerlo saltar.

—Se mide con el monótono y se ancla **una vez** al de pared: `anchorWallMs` y `anchorNanos`.

Además se resta el **retardo de grupo** del filtro: lo que el filtro tarda en dejar salir lo que entra. El comentario del informe declara lo que no se midió: la latencia del receptor y del USB, de pocos milisegundos.

### El testigo

```kotlin
@Test
fun firstSampleTimeIgnoresLateDeliveries() {
  val dir = File(
    System.getProperty("java.io.tmpdir"),
    "hj8mec_first_sample"
  ).apply { deleteRecursively(); mkdirs() }
  val session =
    PassSession(dir, info, startMs = 1_000_000L)
  val block = 16_384
  val blockNanos = block * 1_000_000_000L / 960_000
  // monotonic time of the first sample
  val t0 = 5_000_000_000L
  for (k in 1..200) {
    // most blocks are delivered late
    val late =
      if (k % 3 == 0) 1_000_000L else 40_000_000L
    val arrival = t0 + k * blockNanos + late
    // The phone clock reads 1_000_500 ms when the
    // monotonic clock reads t0 + 500 ms.
    session.stampBlock(
      block,
      arrival,
      wallMs = 1_000_500L,
      nowNanos = t0 + 500_000_000L,
      delaySec = 0.0
    )
  }
  assertEquals(
    1_000_001.0,
    session.firstSamplePhoneMs()!!.toDouble(),
    2.0
  )
  session.closeStreams()
  dir.deleteRecursively()
}
```

La prueba fabrica 200 bloques. La mayoría llega 40 ms tarde y uno de cada tres solo 1 ms tarde. El resultado debe quedar a 1 ms del origen verdadero, más o menos 2. Una media habría errado por decenas de milisegundos.

> **Axioma del arquitecto.** Antes de promediar, pregunta qué forma tiene el error.

## Escena 3: Una sesión en curso

`PassSession` es la pasada **mientras ocurre**. Posee los archivos abiertos.

```kotlin
/**
 * A pass in progress: owns the open recordings and the
 * per-second timeline.
 */
class PassSession(
  val dir: File,
  val info: PassInfo,
  val startMs: Long = System.currentTimeMillis()
) {

  private val rawWav = WavRecorder(
    File(dir, "${info.passId}_audio_raw.wav"),
    info.audioRateHz
  )
  private val cleanWav = WavRecorder(
    File(dir, "${info.passId}_audio_clean.wav"),
    info.audioRateHz
  )
  // Doppler-corrected complex baseband (stereo: I left,
  // Q right), readable by SDR#, SDR++, GNU Radio,
  // gr-satellites.
  private val basebandName =
    "${info.passId}_baseband_" +
      "${info.audioRateHz / 1000}k_IQ.wav"
  private val basebandWav = WavRecorder(
    File(dir, basebandName),
    info.audioRateHz,
    channels = 2
  )
  private val iqFileName =
    "${info.passId}_iq_" +
      "${(info.freqMHz * 1_000_000).toLong()}Hz_" +
      "${info.sdrSampleRateHz}sps.cu8"
  private val iqOut: OutputStream? =
    if (info.iqRecorded) BufferedOutputStream(
      FileOutputStream(File(dir, iqFileName)), 1 shl 16
    ) else null
  private val timeline = ArrayList<TimelinePoint>()

  private var sdrSamples = 0L
  private var saturatedValues = 0L
  private var basebandPairs = 0L
  private var basebandClipped = 0L
  private var droppedAtStart = -1L
  private var droppedNow = 0L
  private var receivedAtStart = 0L
  private var receivedNow = 0L
  private var firstNanos = 0L
  private var lastNanos = 0L
  private var samplesPerBlock = 0
  private var blocksSeen = 0
  private var arrivedSincefirst = 0L
  private var originNanos = Long.MAX_VALUE
  private var anchorWallMs = 0L
  private var anchorNanos = 0L
  private var filterDelaySec = 0.0
  private val liveHex = LinkedHashSet<String>()
```

Se escriben a la vez:

- **audio sin tratar**, la entrada del decodificador;
- **audio limpio**, para escuchar;
- **banda base** de dos canales, I a la izquierda y Q a la derecha, que abren los programas de PC;
- **I/Q crudo**, solo si se pidió.

El `?` de `iqOut` expresa que ese archivo puede no existir, y cada uso posterior lo respeta con `iqOut?.write`.

### La pérdida invisible

```kotlin
/**
 * Called for every raw I/Q block: [saturated] 8-bit
 * values at the rails, and the engine's running totals
 * of blocks received over USB and dropped, read
 * together with the monotonic clock [nanos].
 */
@Synchronized
fun countSdrBlock(
  blockBytes: Int,
  saturated: Int,
  receivedTotal: Long,
  droppedTotal: Long,
  nanos: Long
) {
  if (closed) return
  samplesPerBlock = blockBytes / 2
  sdrSamples += samplesPerBlock
  saturatedValues += saturated
  if (droppedAtStart < 0) {
    droppedAtStart = droppedTotal
    receivedAtStart = receivedTotal
    firstNanos = nanos
  }
  droppedNow = droppedTotal
  receivedNow = receivedTotal
  lastNanos = nanos
}
```

```kotlin
@Synchronized
fun quality(): CaptureQuality? {
  if (sdrSamples == 0L) return null
  val elapsed = (lastNanos - firstNanos) / 1e9
  val arrived = (
    receivedNow - receivedAtStart
  ) * samplesPerBlock.toDouble() / info.sdrSampleRateHz
  // Too short a recording makes the estimate
  // meaningless.
  val deficit = if (elapsed > 20.0) (
    elapsed - arrived
  ).coerceAtLeast(0.0) else null
  val dropped = droppedSinceStart
  return CaptureQuality(
    sdrSamples, saturatedValues, dropped, dropped *
      samplesPerBlock, deficit, basebandPairs,
        basebandClipped,
    monotonicSpanSec = if (
      elapsed > 0
    ) elapsed else null, arrivedSamples = (
      receivedNow - receivedAtStart
    ) * samplesPerBlock.toLong()
  )
}
```

Hay dos clases de pérdida. Los **bloques descartados** los cuenta la propia aplicación. El **déficit de USB** es lo que nunca llegó. Se deduce comparando:

```text
déficit = tiempo transcurrido
          − muestras llegadas / ritmo
```

Con grabaciones de 20 segundos o menos se devuelve `null`: el error de la estimación sería comparable a lo medido.

### El escritor de WAV

Un archivo WAV es una cabecera de 44 bytes seguida de muestras. La cabecera dice **cuántos** bytes de sonido hay.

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

—Al empezar escribe 44 ceros —dijo Teseo—. La cabecera verdadera la escribe `close()`, al final. Claro: antes no sabe el tamaño.

`ByteBuffer` con `LITTLE_ENDIAN` ordena los bytes como exige el formato, y `putIntLE` hace lo mismo a mano con desplazamientos de bits.

### El enigma del apagón

—Imagina —dijo la doctora apagando la lámpara— que a mitad de la pasada el sistema mata la aplicación. ¿Qué hay en el disco?

Teseo habló a oscuras.

- Los WAV tienen sus muestras, pero la cabecera son **ceros**. Un programa corriente no los abrirá.
- `pass.json` y el informe **no existen**: se escriben al final.
- La línea de tiempo estaba en **memoria**. Se ha perdido.
- El archivo de paquetes **sí** se conserva: `writeFrame` fuerza la escritura tras cada línea con `flush`.

La lámpara volvió a encenderse.

—¿Se podrían salvar los WAV?

—Sí. El formato es conocido y los datos empiezan en el byte 44. Habría que escribir una cabecera a partir del tamaño del archivo. Pero hoy no veo código que lo haga.

—Un diseño más resistente reescribiría la cabecera cada cierto tiempo y escribiría la línea de tiempo y una primera ficha desde el comienzo.

> **Nota del arquitecto.** Es una deducción de la lectura del código. No se ha provocado un corte para comprobarlo.

### El que llega tarde

```kotlin
@Synchronized
fun writeAudio(raw: ShortArray, clean: ShortArray) {
  if (closed) return
  if (raw.isNotEmpty()) rawWav.write(raw, raw.size)
  if (clean.isNotEmpty()) cleanWav.write(
    clean, clean.size
  )
}
```

```kotlin
@Synchronized
fun writeBaseband(interleavedIq: ShortArray) {
  if (closed || interleavedIq.isEmpty()) return
  basebandPairs += interleavedIq.size / 2
  var k = 0
  while (k + 1 < interleavedIq.size) {
    val i = interleavedIq[k].toInt()
    val q = interleavedIq[k + 1].toInt()
    if (
      i >= 32767 || i <= -32768 || q >= 32767 ||
        q <= -32768
    ) basebandClipped++
    k += 2
  }
  basebandWav.write(interleavedIq, interleavedIq.size)
}
```
```kotlin
@Synchronized
fun writeIq(bytes: ByteArray) {
  if (!closed) runCatching { iqOut?.write(bytes) }
}
```

```kotlin
@Synchronized
fun closeStreams(): List<TimelinePoint> {
  if (closed) return timeline.toList()
  if (ssdvDirty.isNotEmpty()) writeSsdvFiles()
  closed = true
  runCatching { rawWav.close() }
  runCatching { cleanWav.close() }
  runCatching { basebandWav.close() }
  runCatching { framesOut?.close() }
  runCatching { iqOut?.flush(); iqOut?.close() }
  return timeline.toList()
}
```

—Aquí está lo prometido —dijo la doctora—. Un hilo procesa bloques y otro, el de la pantalla, puede pulsar «detener» en cualquier instante.

`@Synchronized` garantiza que solo un hilo esté dentro de los métodos marcados de **esa** sesión. Cada escritura pregunta primero `if (closed) return`. Cerrar y escribir no pueden entremezclarse, y una escritura rezagada no toca archivos cerrados.

—`closeStreams` devuelve `timeline.toList()`.

—¿Una copia?

—Una copia. —Teseo recordó el expediente de la primera cadena LRPT—. Quien la reciba tiene su propia lista. Esta vez no hay alias.

`closeStreams` puede llamarse dos veces sin daño. Esa propiedad se llama **idempotencia**. Y antes de cerrar vuelca las imágenes SSDV pendientes.

`writeBaseband` cuenta de paso las muestras que tocan el límite de 16 bits.

### Paquetes e imágenes

```kotlin
/**
 * Operator note ("heard CW", "heard telemetry"): ends
 * up in timeline.csv, pass.json and the report.
 */
@Synchronized
fun addMarker(
  label: String,
  utcMs: Long = System.currentTimeMillis()
) { markers.add(utcMs to label) }
```

```kotlin
/** A coherent, CRC-valid packet of the live decoder. */
@Synchronized
fun notePacket(hex: String) {
  if (!closed) liveHex.add(hex)
}
```

```kotlin
/**
 * Appends one CRC-checked packet (UTC time, readable
 * summary, complete hex) to the pass's frames file.
 */
@Synchronized
fun writeFrame(
  utcMs: Long,
  summary: String,
  hex: String,
  coherent: Boolean = true
) {
  if (closed) return
  runCatching {
    if (
      framesOut == null
    ) framesOut = java.io.BufferedWriter(
      java.io.FileWriter(File(dir, framesName), true)
    )
    val doubt = if (
      coherent
    ) ""
      else
        "CRC ONLY, content not coherent (do not " +
          "count as received) | "
    framesOut?.write(
      PassFormat.isoUtc(
        utcMs
      ) + " | " + doubt + summary + " | " + hex + "\n"
    )
    framesOut?.flush()
    if (coherent) frameCount++ else suspectFrameCount++
  }
}
```

Un paquete que supera el CRC pero cuyo contenido no es coherente se escribe **igualmente**, con un aviso delante: `CRC ONLY ... do not count as received`. Se conserva la prueba sin darle un crédito que no tiene. Primera y tercera Ley en cuatro líneas.

`addMarker` deja que el operador anote «oí telegrafía». Es una observación humana, y se guarda como tal.

```kotlin
private val ssdv =
  com.hj8mec.radio.sensors.ssdv.SsdvAssembler()
private val ssdvDirty = LinkedHashMap<com.hj8mec.radio
  .sensors.ssdv.SsdvAssembler.Image, Long>()
private var ssdvWrittenAt = 0L

/**
 * SSDV packets accepted so far / pictures started (for
 * the UI).
 */
val ssdvPackets: Int get() = ssdv.packetsAccepted
val ssdvImages: Int get() = ssdv.allImages().size

private fun ssdvFile(
  img: com.hj8mec.radio.sensors.ssdv.SsdvAssembler.Image
) =
  File(
    dir,
    "${info.passId}_ssdv_${
        img.label.replace(Regex("[^A-Za-z0-9-]"), "_")
      }" +
      ".jpg"
  )

/**
 * Feeds a CRC-checked radio frame to the SSDV reader.
 * When it held SSDV packets the affected pictures are
 * rebuilt as JPEG (lost parts grey) in the pass folder,
 * at most every 4 s while packets keep arriving.
 * Returns how many new SSDV packets the frame
 * contributed.
 */
@Synchronized
fun feedSsdv(frame: ByteArray): Int {
  if (closed) return 0
  val before = ssdv.packetsAccepted
  for (img in ssdv.feed(frame)) ssdvDirty[img] =
    System.currentTimeMillis()
  val now = System.currentTimeMillis()
  if (
    ssdvDirty.isNotEmpty() &&
      now - ssdvWrittenAt > 4_000
  ) writeSsdvFiles()
  return ssdv.packetsAccepted - before
}

private fun writeSsdvFiles() {
  for (img in ssdvDirty.keys.toList()) {
    runCatching {
      ssdv.jpeg(img)
        ?.let { ssdvFile(img).writeBytes(it) }
    }
  }
  ssdvDirty.clear()
  ssdvWrittenAt = System.currentTimeMillis()
}

/** Names of the SSDV pictures written so far. */
fun ssdvFileNames(): List<String> = ssdv.allImages()
  .map { ssdvFile(it).name }
  .filter { File(dir, it).exists() }
```

Las imágenes se reescriben como mucho cada 4 segundos. Reconstruir un JPEG por cada paquete sería trabajo repetido.

## Escena 4: El acta

Cerrados los archivos, se redacta el acta. La función avisa en su comentario: calcula huellas y debe llamarse **fuera del hilo de la pantalla**.

```kotlin
/**
 * Hashes the files and writes timeline.csv, pass.json
 * and report.txt. Call off the main thread.
 */
fun writeMetadata(
  points: List<TimelinePoint>,
  endMs: Long = System.currentTimeMillis()
): PassRecordData {
  val csv = File(dir, "${info.passId}_timeline.csv")
  csv.writeText(buildString {
    appendLine(
      "utc,elevation_deg,azimuth_deg,range_km,dopp" +
        "ler_hz,level_dbfs,applied_doppler_hz,cw_loc" +
        "ked,cw_residual_hz,cw_snr_db,cw_weak_offset" +
        "_hz,cw_weak_cn0_dbhz,cw_assisted,cw_carrier" +
        "_hz,adc_clip_pct,adc_rms_dbfs,offset_hz,gai" +
        "n_db,dropped_blocks,marker"
    )
    val mk = synchronized(this@PassSession) {
      markers.toList()
    }
    var mi = 0
    points.forEach {
      val labels = ArrayList<String>()
      while (mi < mk.size && mk[mi].first <= it.utcMs) {
        labels.add(mk[mi].second); mi++
      }
      appendLine(listOf(
        PassFormat.isoUtc(it.utcMs),
        it.elevationDeg?.let { v ->
          "%.2f".format(Locale.US, v)
        }
          ?: "",
        it.azimuthDeg?.let { v ->
          "%.2f".format(Locale.US, v)
        }
          ?: "",
        it.rangeKm?.let { v ->
          "%.1f".format(Locale.US, v)
        }
          ?: "",
        it.dopplerHz?.let { v ->
          "%.0f".format(Locale.US, v)
        }
          ?: "",
        "%.1f".format(Locale.US, it.levelDbfs),
        it.appliedDopplerHz?.let { v ->
          "%.0f".format(Locale.US, v)
        }
          ?: "",
        it.cwLocked?.let { v -> if (v) "1" else "0" }
          ?: "",
        it.cwResidualHz?.let { v ->
          "%.0f".format(Locale.US, v)
        }
          ?: "",
        it.cwSnrDb?.let { v ->
          "%.1f".format(Locale.US, v)
        }
          ?: "",
        it.cwWeakCandidateHz?.let { v ->
          "%.0f".format(Locale.US, v)
        }
          ?: "",
        it.cwWeakCn0Db?.let { v ->
          "%.1f".format(Locale.US, v)
        }
          ?: "",
        it.cwAssisted?.let { v -> if (v) "1" else "0" }
          ?: "",
        it.cwCarrierHz?.let { v ->
          "%.0f".format(Locale.US, v)
        }
          ?: "",
        it.adcClipPct?.let { v ->
          "%.2f".format(Locale.US, v)
        }
          ?: "",
        it.adcRmsDbfs?.let { v ->
          "%.1f".format(Locale.US, v)
        }
          ?: "",
        it.offsetHz?.let { v ->
          "%.0f".format(Locale.US, v)
        }
          ?: "",
        it.gainDb?.let { v ->
          "%.1f".format(Locale.US, v)
        }
          ?: "",
        it.droppedBlocks?.toString() ?: "",
        PassFormat.csvEscape(labels.joinToString(";"))
      ).joinToString(","))
    }
  })

  if (cwText.isNotBlank()) runCatching {
    File(dir, cwName).writeText(
      "Decoded Morse (automatic, may contain " +
        "errors):\n" +
        cwText
        .trim() + "\n"
    )
  }
  val tracked =
    points.filter { it.elevationDeg != null }
  val peak = tracked.maxByOrNull { it.elevationDeg!! }
  val dopplers = points.mapNotNull { it.dopplerHz }
  val levels = points.map { it.levelDbfs.toDouble() }
  val summary = PassSummary(
    startMs = startMs, endMs = endMs,
    maxElevationDeg = peak
      ?.elevationDeg, maxElevationUtcMs = peak?.utcMs,
    aosElevationDeg = tracked
      .firstOrNull()?.elevationDeg, aosAzimuthDeg =
        tracked
      .firstOrNull()?.azimuthDeg,
    losElevationDeg = tracked
      .lastOrNull()?.elevationDeg, losAzimuthDeg =
        tracked
      .lastOrNull()?.azimuthDeg,
    minDopplerHz = dopplers.minOrNull(), maxDopplerHz =
      dopplers.maxOrNull(),
    meanLevelDbfs = levels.takeIf { it.isNotEmpty() }
      ?.average(), maxLevelDbfs = levels.maxOrNull(),
    maxDopplerRateHzS =
      points.zipWithNext().mapNotNull { (a, b) ->
      val from = a.appliedDopplerHz
      val to = b.appliedDopplerHz
      val dt = (b.utcMs - a.utcMs) / 1000.0
      if (
        from == null || to == null || dt !in 0.5..3.0
      ) null else kotlin.math.abs(to - from) / dt
    }.maxOrNull(),
    quality = quality(),
    firstSampleMs = firstSamplePhoneMs()?.let {
      it - (info.clockErrorMs ?: 0L)
    },
    firstSampleOnNetworkTime = info.clockErrorMs != null
  )

  val files = buildList {
    add(
      describe(
        "${info.passId}_audio_raw.wav",
        "decoder input: demodulated audio, no " +
          "filters/AGC/squelch"
      )
    )
    add(
      describe(
        "${info.passId}_audio_clean.wav",
        "listening copy: filtered + AGC"
      )
    )
    add(
      describe(
        basebandName,
        "complex baseband IQ, Doppler-corrected, " +
          "16-bit stereo (I/Q) - input for " +
          "gr-satellites / SDR++ / GFSK-GMSK " +
          "decoders"
      )
    )
    if (info.iqRecorded) add(
      describe(
        iqFileName,
        "raw IQ cu8 for GMSK/GFSK/SSDV decoders"
      )
    )
    if (File(dir, framesName).exists()) add(
      describe(
        framesName,
        "decoded 9k6 AX.25/HDLC packets (CRC-16 " +
          "verified), one per line with full hex"
      )
    )
    for (n in ssdvFileNames()) add(
      describe(
        n,
        "SSDV picture rebuilt from CRC-valid " +
          "packets (lost parts grey; no " +
          "Reed-Solomon repair)"
      )
    )
    if (File(dir, cwName).exists()) add(
      describe(
        cwName,
        "Morse text decoded automatically from " +
          "the CW beacon (errors likely on weak " +
          "signal)"
      )
    )
    add(
      describe(
        "${info.passId}_timeline.csv",
        "elevation/azimuth/Doppler/level, 1 " +
          "sample per second"
      )
    )
  }
  val lockedSec = points.count { it.cwLocked == true }
  val cwPoints = points.count { it.cwLocked != null }
  val detection = buildList {
    val assistedSec =
      points.count { it.cwAssisted == true }
    if (cwPoints > 0) add(
      if (
        lockedSec > 0
      )
        "CW carrier tracked for $lockedSec s of " +
          "$cwPoints s" +
        (
          if (
            assistedSec > 0
          )
            " ($assistedSec s followed through the " +
              "long-integration detector)"
            else ""
        ) else "no steady CW carrier found"
    )
    val weakSec =
      points.count { it.cwWeakCandidateHz != null }
    if (weakSec > 0) {
      val best =
        points.mapNotNull { it.cwWeakCn0Db }.maxOrNull()
        ?: 0.0
      add(
        "weak steady line seen for $weakSec s " +
          "(peak ~%.0f dB-Hz; may be a ground " +
          "carrier, see timeline cw_weak_offset_hz)"
          .format(Locale.US, best)
      )
    }
    val clipMax =
      points.mapNotNull { it.adcClipPct }.maxOrNull()
    if (clipMax != null && clipMax >= 0.5) add(
      "ADC OVERLOAD up to %.1f%% of samples " +
        "(lower the gain)"
        .format(Locale.US, clipMax)
    )
    if (suspectFrameCount > 0) add(
      "$suspectFrameCount candidate(s) with CRC " +
        "but incoherent content (not counted)"
    )
    if (
      info.satelliteId == "KOSTKA"
    ) com.hj8mec.radio.sensors.demod.KostkaBeacon
      .parse(cwText)
      ?.let {
        add(
          "CW telemetry as decoded (unverified): " +
            "${it.summary()}"
        )
      }
    if (ssdv.packetsAccepted > 0) add(
      "${ssdv.packetsAccepted} SSDV packet(s) in " +
        "${ssdv.allImages().size} picture(s)"
    )
    if (cwText.isNotBlank()) add(
      "Morse text decoded (${cwText.trim().length}" +
        " chars)"
    )
    if (markers.isNotEmpty()) add(
      "${markers.size} operator marker(s)"
    )
  }.joinToString("; ")
  val needsReview = info.decoderBaud > 0 ||
    info.noDecoderFor.contains("BPSK 1200")
  val live = synchronized(this) { liveHex.toList() }
  val findings = SignalFindings(
    liveHex = live,
    reviewState = if (needsReview) "pending" else "",
    decoders = if (info.decoderBaud > 0) listOf(
      DecoderRun(
        "${
            com.hj8mec.radio.CoreIdentity.decoderPrefix
          }" +
          " live GMSK/FSK ${info.decoderBaud}",
          info
          .appVersion, "iq-live",
        "channel +-%.1f kHz".format(
          Locale.US, info.channelBandwidthHz / 1000.0
        ), listOf(0.0),
        (
          summary.quality?.basebandSamples ?: 0L
        ).toDouble() / info.audioRateHz, live.size
      )
    ) else emptyList()
  )
  val data = PassRecordData(
    info, summary, files,
    decodedMessage = when {
      frameCount > 0 ->
        "$frameCount packet(s) decoded with valid " +
          "CRC - see ${framesName}"
      cwText.isNotBlank() -> "CW: " + cwText.trim()
        .take(200)
      else -> ""
    },
    notes = "", detection = PassFormat.detectionText(
      detection, info, findings
    ),
    markers = synchronized(this) {
      markers.toList()
    }, findings = findings, detectionOther = detection
  )
  PassStore.writeRecord(dir, data)
  return data
}
```

```kotlin
private fun describe(
  name: String, role: String
): PassFile {
  val f = File(dir, name)
  return PassFile(
    name, f.length(), PassStore.sha256(f), role
  )
}
```

Hace cinco cosas.

1. Escribe `timeline.csv`, una fila por segundo, con los marcadores intercalados.
2. Calcula el resumen: elevación máxima, extremos de Doppler y su ritmo máximo.
3. Describe cada archivo con su tamaño, huella y **función**.
4. Redacta qué **detectó** la aplicación.
5. Crea la ficha y la guarda.

`zipWithNext` forma parejas de puntos consecutivos: es la derivada del Doppler. Solo acepta intervalos de 0,5 a 3 segundos, para que un hueco no invente un salto.

—La lista de detecciones está escrita con mucho cuidado —dijo Teseo—. «Telemetría de telegrafía tal como se decodificó (**sin verificar**)». «Línea débil estable... **puede ser una portadora terrestre**». «Candidatos con CRC pero incoherentes (**no contados**)».

—Y si no hay nada que decir, dice que no se halló una portadora estable. No rellena el vacío.

Hay un detalle pequeño en el bucle del CSV: un marcador solo se escribe en la primera fila cuya hora sea igual o posterior. Uno puesto **después del último punto** no aparecerá en el CSV, aunque sí en la ficha y el informe.

### La huella

```kotlin
fun sha256(file: File): String = runCatching {
  val md = MessageDigest.getInstance("SHA-256")
  file.inputStream().use { input ->
    val buf = ByteArray(1 shl 16)
    while (true) {
      val r = input.read(buf); if (r <= 0) break;
      md.update(buf, 0, r)
    }
  }
  md.digest().joinToString("") { "%02x".format(it) }
}.getOrDefault("")
```

Una **función resumen** convierte cualquier archivo en 256 bits. Cambiar un solo bit cambia la huella por completo, y fabricar otro archivo con la misma es inviable en la práctica.

—Se lee en trozos de 64 KiB —observó Teseo.

—Para no cargar en memoria un archivo de cientos de megabytes. `use` cierra el flujo pase lo que pase.

La huella permite demostrar que el archivo que analizas es **el mismo** que se grabó. No demuestra quién lo grabó ni cuándo: no es una firma. Si falla la lectura, la función devuelve una cadena vacía, que quien la use debe interpretar como «sin huella».

### El formato de ida y vuelta

La ficha se guarda como **JSON** con `toJson` y se lee con `fromJson`. Las dos están completas en el Códice. Dos detalles merecen estudio.

El primero:

```kotlin
private fun nul(v: Any?): Any =
    v ?: JSONObject.NULL
```

En esta biblioteca, guardar un `null` de Kotlin **elimina** la clave. `JSONObject.NULL` la conserva con valor nulo. Quien lea el archivo verá que el campo existe y se desconoce.

El segundo es la lectura de archivos antiguos.

```kotlin
// Files written before 1.18 carried coordinates: keep
// only the four-character square from them.
locator = st.str("locator")?.take(4)
  ?: st.dbl("lat")
    ?.let { lat ->
      st.dbl("lon")
        ?.let { lon ->
          PassFormat.coarseLocator(lat, lon)
        }
    },
tleName = tle.str("name"), tleLine1 =
  tle.str("line1"), tleLine2 = tle.str("line2"),
```

Las versiones antiguas guardaban coordenadas. Al leerlas, el programa las convierte en una cuadrícula de **cuatro** caracteres y no conserva nada más. Cuando se vuelve a escribir la ficha, por ejemplo al editar las notas, las coordenadas ya no están.

`optString` y `optDouble` dan un valor por defecto si la clave falta. Eso es **compatibilidad hacia atrás**, y la clave `schema` permite distinguir versiones del formato.

> **Axioma del arquitecto.** Un formato guardado es un contrato con el futuro y con los programas de otros.

Si alguna herramienta externa lee estos archivos, renombrar una clave la rompe. Por eso, cuando se quiso dar mejor nombre a `captured_signal`, se **añadió** `selected_signal` y se mantuvo el antiguo.

## Escena 5: La palabra exacta

La doctora puso sobre la mesa dos frases.

```text
A. «No se recibió ningún paquete»
B. «El decodificador no obtuvo paquetes»
```

—¿Cuál puede escribir el programa?

—La B. La A habla del cielo. La B habla de nosotros.

```kotlin
const val NOT_DECODED_NOTE =
  "El decodificador de la app no obtuvo paquetes. " +
    "Esto no demuestra que no hubiera señal. " +
    "Conserva el IQ para analizarlo en el PC"
```

```kotlin
fun isoUtcMs(ms: Long): String =
  SimpleDateFormat(
    "yyyy-MM-dd'T'HH:mm:ss.SSS'Z'", Locale.US
  )
    .apply { timeZone = TimeZone.getTimeZone("UTC") }
    .format(Date(ms))
```
```kotlin
/**
 * What can honestly be said about packets: how many
 * were verified, or why there is nothing to say.
 */
fun packetSentence(
  i: PassInfo, f: SignalFindings
): String {
  val n = f.distinctPackets
  val review = when (f.reviewState) {
    "pending" ->
      "; review of the recorded I/Q still pending"
    "failed" -> "; review of the recorded I/Q failed"
    "done" ->
      "; live: ${f.liveHex.toHashSet().size}, " +
        "review of the recorded I/Q: " +
        "${f.reviewHex.toHashSet().size}"
    else -> ""
  }
  return when {
    n > 0 ->
      "$n radio packet(s) with valid CRC and " +
        "coherent content (distinct contents$review)"
    i
      .decoderBaud > 0 ->
        "0 radio packet(s) with valid CRC and " +
          "coherent content$review. " +
          "$NOT_DECODED_NOTE"
    i.noDecoderFor
      .isNotBlank() ->
        "sin decodificador para ${i.noDecoderFor} " +
          "(the app has no decoder for this mode; " +
          "this says nothing about reception)"
    else -> ""
  }
}
```

```kotlin
fun detectionText(
  other: String, i: PassInfo, f: SignalFindings
): String =
  listOf(other, packetSentence(i, f))
    .filter { it.isNotBlank() }.joinToString("; ")
```

`packetSentence` distingue casos que parecen iguales:

- hubo paquetes: cuántos **distintos**, y quién los halló;
- había decodificador y obtuvo cero: lo dice y añade que **no demuestra** que no hubiera señal;
- no hay decodificador para ese modo: lo dice, y añade que eso no informa sobre la recepción.

La prueba `zeroPacketsSaysWhatItDoesNotProve` vigila esas frases. Es una prueba sobre **la honradez de un texto**.

### El informe

```kotlin
/**
 * Plain-text observation report meant to be
 * pasted/attached when writing to a satellite team.
 */
fun report(d: PassRecordData): String {
  val i = d.info
  val s = d.summary
  val sb = StringBuilder()
  sb.appendLine(
    "SATELLITE OBSERVATION REPORT / REPORTE DE " +
      "OBSERVACIÓN"
  )
  sb.appendLine(
    "=============================================" +
      "========"
  )
  sb.appendLine(
    "PRIVADO / PRIVATE: elevation, azimuth, " +
      "range, Doppler, TLE and times can locate the " +
      "station better than the grid square."
  )
  sb.appendLine(
    "            Para publicar usa «Exportar para " +
      "compartir»."
  )
  sb.appendLine(
    "Satellite : ${i.satelliteName}" + (
      i.noradId?.let { "  (NORAD $it)" } ?: ""
    )
  )
  sb.appendLine("Operator  : ${i.origin}")
  sb.appendLine(
    "Frequency : %.4f MHz (nominal)".format(
      Locale.US, i.freqMHz
    )
  )
  sb.appendLine(
    "SELECTED  : ${i.captured.kind} — " +
      "${i.captured.format} on %.4f MHz (" +
      "${i.receiveMode}); this is what the receiver " +
      "was set to, not proof of reception"
      .format(Locale.US, i.freqMHz)
  )
  sb.appendLine(
    "DETECTED  : " + d.detection.ifBlank {
      "nothing verified by the app (no carrier " +
        "lock, no valid packet)"
    }
  )
  i.signals.forEach {
    val mark = if (
      it.kind == i.captured.kind &&
        it.format == i.captured.format
    ) "▶ " else "  "
    sb.appendLine(
      "Signal   $mark: ${it.kind} — ${it.format}" + if (
        it.detail.isNotBlank()
      ) " — ${it.detail}" else ""
    )
  }
  sb.appendLine()
  sb.appendLine("Station   : ${i.callsign}")
  if (i.locator != null) sb.appendLine(
    "Locator   : ${i.locator.take(4)}"
  )
  sb.appendLine("Antenna   : ${i.antenna}")
  sb
    .appendLine(
      "Receiver  : RTL-SDR (RTL2832U + R828D), " +
        "${i.receiveMode}, gain %.1f dB, squelch %s"
    .format(
    Locale.US, i.gainDb, if (
      i.squelch <= 0f
    ) "open" else "%.2f".format(Locale.US, i.squelch)))
  if (i.profileLabel.isNotBlank()) sb.appendLine(
    "Profile   : ${i.profileLabel}"
  )
  sb.appendLine("Doppler   : " + (
    if (
      i.dopplerCorrection
    )
      "applied in software (the dongle is not " +
        "retuned during the pass)"
      else "NOT applied in this pass"
  ) +
    "; sign: positive = received above nominal " +
      "(satellite approaching)")
  sb.appendLine(
    "offset_hz : %+.0f Hz added to nominal + " +
      "Doppler at the start (changes are in " +
      "timeline.csv); dongle ppm correction %+.1f"
      .format(Locale.US, i.manualOffsetHz, i.sdrPpm)
  )
  if (i.dongleCentreHz > 0) sb.appendLine(
    "Tuning    : dongle centre ${i.dongleCentreHz} Hz"
  )
  sb.appendLine("Clock     : " + (i.clockErrorMs?.let {
    "phone clock minus network time was %+d ms; " +
      "used for the Doppler and for " +
      "first_sample_utc. start_utc, end_utc and " +
      "timeline.csv are the phone clock, NOT " +
      "corrected"
      .format(Locale.US, it)
  }
    ?:
      "phone clock (network time not available to " +
        "check it)"))
  sb.appendLine()
  sb.appendLine("Start UTC : ${isoUtc(s.startMs)}")
  s.firstSampleMs?.let {
    sb.appendLine(
      "1st sample: ${isoUtcMs(it)} (${
          if (
            s.firstSampleOnNetworkTime
          ) "network" else "phone"
        }" +
        " time) = sample 0 of the WAV files;"
    )
    sb.appendLine(
      "            USB block arrival minus the " +
        "samples received so far (earliest of the " +
        "first 10 s) and the filter delay; " +
        "dongle/USB latency (a few ms) not measured"
    )
  }
  sb.appendLine("End UTC   : ${isoUtc(s.endMs)}")
  sb.appendLine(
    "Duration  : ${s.durationSec / 60} min " +
      "${s.durationSec % 60} s"
  )
  if (s.maxElevationDeg != null) {
    sb.appendLine(
      "Max elev. : %.1f deg at %s".format(
        Locale.US,
        s.maxElevationDeg,
        s.maxElevationUtcMs?.let { isoUtc(it) } ?: "?"
      )
    )
    sb
      .appendLine(
        "AOS / LOS : el %s / %s deg, az %s / %s deg"
      .format(
      Locale.US, n(s.aosElevationDeg), n(
        s.losElevationDeg
      ), n(s.aosAzimuthDeg, 0), n(s.losAzimuthDeg, 0)))
  } else {
    sb.appendLine(
      "Tracking  : not available (no orbital " +
        "elements for this satellite)"
    )
  }
  if (
    s.minDopplerHz != null && s.maxDopplerHz != null
  ) {
    sb.appendLine("Doppler Hz: %+.0f … %+.0f"
      .format(
        Locale.US, s.minDopplerHz, s.maxDopplerHz
      ) +
      (
        s.maxDopplerRateHzS?.let {
          ", fastest change %.0f Hz/s".format(
            Locale.US, it
          )
        }
          ?: ""
      ))
  }
  s.quality?.let { q ->
    sb
      .appendLine(
        "Saturation: %.3f%% of ADC values at the " +
          "rails; recorded baseband clipped %.3f%%"
      .format(
        Locale.US, q.saturatedPct, q.basebandClippedPct
      ) +
      (
        if (
          q.saturatedPct >= 0.1
        ) "  ** lower the gain **" else ""
      ))
    sb
      .appendLine(
        "Lost      : ${q.droppedBlocks} block(s) " +
          "dropped by the app (${q.droppedSamples} " +
          "samples)" +
      (
        q.usbDeficitSec?.let {
          "; missing over USB about %.1f s (+-0.2 s)"
            .format(Locale.US, it)
        }
          ?: ""
      ))
  }
  if (s.meanLevelDbfs != null) {
    sb.appendLine(
      "Level     : mean %.1f dBFS, peak %.1f dBFS " +
        "(channel level, not calibrated)"
        .format(
          Locale.US,
          s.meanLevelDbfs,
          s.maxLevelDbfs ?: s.meanLevelDbfs
        )
    )
  }
  if (i.tleLine1 != null && i.tleLine2 != null) {
    sb.appendLine()
    sb.appendLine("TLE used  :")
    sb.appendLine("${i.tleName ?: i.satelliteName}")
    sb.appendLine(i.tleLine1)
    sb.appendLine(i.tleLine2)
  }
  val fd = d.findings
  if (
    fd.decoders.isNotEmpty() ||
      fd.detectedOffsetHz != null || fd.bpsk != null
  ) sb.appendLine()
  fd.decoders.forEach {
    sb
      .appendLine(
        "Decoder   : ${it.name} v${it.version}, " +
          "input ${it.input}, filters ${it.filters}, " +
          "offsets " +
      it.offsetsHz.joinToString(" ") { o ->
        "%+.0f".format(Locale.US, o)
      } +
      " Hz, %.0f s processed, %d packet(s)".format(
        Locale.US, it.secondsProcessed, it.frames
      ))
  }
  fd.detectedOffsetHz?.let {
    sb.appendLine(
      "Offset    : bursts sit at %+.0f Hz from " +
        "the I/Q centre (estimate; reported only, " +
        "not added to the tuning)"
        .format(Locale.US, it)
    )
  }
  fd.bpsk?.let {
    sb
      .appendLine(
        "BPSK 1200 : carrier %+.0f Hz from the I/Q " +
          "centre, drift %+.2f Hz/s (%d windows, " +
          "around second %.0f). Position only, " +
          "nothing decoded"
      .format(
      Locale.US, it.carrierHz, it.driftHzPerSec, it
        .windows, it.atSec))
    if (
      i.receiveMode.startsWith("USB") &&
        it.outsideUsbAudio
    ) sb.appendLine(
      "            AVISO: la portadora queda " +
        "fuera del audio útil (300-2800 Hz): usa el " +
        "IQ o cambia offset_hz"
    )
  }
  sb.appendLine()
  sb.appendLine("Files:")
  d.files.forEach {
    sb.appendLine(
      "  ${it.name}  (${it.role}, ${
          "%.1f".format(
            Locale.US, it.bytes / 1_048_576.0
          )
        }" +
        " MB)  sha256=${it.sha256}"
    )
  }
  if (d.decodedMessage.isNotBlank()) {
    sb.appendLine()
    sb.appendLine("Decoded message / telemetry:")
    sb.appendLine(d.decodedMessage)
  }
  if (d.notes.isNotBlank()) {
    sb.appendLine()
    sb.appendLine("Notes:")
    sb.appendLine(d.notes)
  }
  sb.appendLine()
  sb.appendLine(
    "Recorded with " +
      "${com.hj8mec.radio.CoreIdentity.appName} " +
      "${i.appVersion}."
  )
  sb.appendLine("I/Q recordings:")
  iqDescriptions(i, d.files.map { it.name }).forEach {
    sb.appendLine("  $it")
  }
  i.tleLine1?.let { l1 ->
    tleEpochMs(l1)?.let { ep ->
      sb.appendLine(
        "TLE epoch : ${isoUtc(ep)} (%.1f h before " +
          "the pass start)"
          .format(
            Locale.US, (s.startMs - ep) / 3_600_000.0
          )
      )
    }
  }
  if (d.markers.isNotEmpty()) {
    sb.appendLine("Operator markers:")
    d.markers.forEach {
      sb.appendLine(
        "  ${isoUtc(it.first)}  ${it.second}"
      )
    }
  }
  return sb.toString()
}
```

El informe es largo porque está pensado para quien tenga que creer o refutar la observación. Fíjate en tres líneas.

- `SELECTED`: a qué estaba sintonizado el receptor, y que eso **no prueba** la recepción.
- `DETECTED`: solo lo que la aplicación verificó.
- La línea del reloj: qué horas están corregidas y cuáles **no**.

`buildString` y `appendLine` componen el texto sin crear una cadena nueva en cada suma. Todos los números se formatean con `Locale.US`, para que el separador decimal sea siempre un punto, sin importar el idioma del teléfono.

```kotlin
/**
 * One line per I/Q file of the pass, saying exactly
 * what is in it.
 */
fun iqDescriptions(
  i: PassInfo, fileNames: List<String>
): List<String> {
  val out = ArrayList<String>()
  fileNames.filter { it.contains("_baseband_") }
    .forEach { name ->
    out
      .add(
        "$name: WAV 16-bit stereo, ${i.audioRateHz} " +
          "sps, I = left, Q = right, " +
      (
        if (
          i.dopplerCorrection
        ) "Doppler-corrected"
          else "NOT Doppler-corrected"
      ) +
      "; nominal+Doppler+offset sits at %+.0f Hz " +
        "from the centre"
        .format(Locale.US, i.basebandCarrierHz) +
      (
        if (
          i.basebandCarrierHz != 0.0
        )
          " (CW pitch of the app, not a transmitter " +
            "offset)"
          else ""
      ) +
      "; channel low-pass -6 dB at +-%.1f kHz".format(
        Locale.US, i.channelBandwidthHz / 1000.0
      ) +
      (
        if (
          i.iqFlatHz > 0
        ) ", flat within 1 dB to +-%.2f kHz".format(
          Locale.US, i.iqFlatHz / 1000.0
        ) else ""
      ) +
      "; fixed gain %.0f, no AGC/squelch/noise " +
        "reduction/notch/normalisation"
        .format(Locale.US, i.iqGain))
  }
  fileNames.filter { it.endsWith(".cu8") }
    .forEach { name ->
    out
      .add(
        "$name: raw cu8 (unsigned 8-bit I/Q), " +
          "${i.sdrSampleRateHz} sps, NOT " +
          "Doppler-corrected; " +
      "the nominal frequency sits 192 kHz below " +
        "the centre")
  }
  return out
}
```

Una línea por archivo I/Q, que dice exactamente qué contiene: canales, ritmo, si lleva Doppler, dónde queda la frecuencia nominal, filtro y ganancia.

## Escena 6: El enigma de la ubicación

—Ahora la **segunda Ley** —dijo la doctora—. Quieres compartir con un amigo que recibiste un satélite. ¿Qué le envías?

—El informe. Pero quito las coordenadas.

—El informe no tiene coordenadas. Lee su aviso.

Teseo leyó la línea marcada `PRIVADO / PRIVATE`.

—Dice que la elevación, el acimut, la distancia, el Doppler, los elementos orbitales y las horas pueden situar la estación **mejor** que la cuadrícula.

—Razónalo.

Teseo pensó en el capítulo 5.

—Con los elementos orbitales y una hora se sabe dónde estaba el satélite. Si además publico a qué elevación y acimut lo veía, trazo una línea desde él hasta mí. Con varios instantes, la posición queda determinada.

—¿Y solo con las horas?

—La hora en que apareció y la hora en que se ocultó ya limitan desde dónde se le podía ver.

—¿Y solo con la curva del Doppler?

—El instante en que cruza cero es el de máxima cercanía, y su pendiente depende de la distancia. También habla de dónde estoy.

> **Axioma del arquitecto.** Borrar el dato secreto no basta. Hay que preguntar desde qué otros datos se puede reconstruir.

—¿Qué dejarías, entonces?

La respuesta del programa es una lista corta, construida **desde cero**.

```kotlin
/**
 * The only text meant to leave the station: date
 * without time, no elevation, azimuth, range, Doppler,
 * TLE or timeline (together with the pass times they
 * locate the station far better than the grid square).
 */
fun shareSummary(d: PassRecordData): String {
  val i = d.info
  return buildString {
    appendLine(
      "${com.hj8mec.radio.CoreIdentity.appName} - " +
        "resumen para compartir"
    )
    appendLine(
      "Satellite : ${i.satelliteName}" + (
        i.noradId?.let { "  (NORAD $it)" } ?: ""
      )
    )
    appendLine(
      "Date (UTC): " +
        "${isoUtc(d.summary.startMs).take(10)}"
    )
    appendLine(
      "Frequency : %.4f MHz".format(
        Locale.US, i.freqMHz
      )
    )
    appendLine(
      "Mode      : ${i.captured.kind} — " +
        "${i.captured.format} (" +
        "${i.receiveMode.substringBefore(' ')})"
    )
    appendLine(
      "Equipment : RTL-SDR (RTL2832U + R828D), " +
        "${com.hj8mec.radio.CoreIdentity.appName} " +
        "${i.appVersion}"
    )
    if (i.antenna.isNotBlank()) appendLine(
      "Antenna   : ${i.antenna}"
    )
    i.locator?.let {
      appendLine("Locator   : ${it.take(4)}")
    }
    val n = d.findings.distinctPackets
    if (n > 0) appendLine(
      "Verified  : $n distinct packet(s) with " +
        "valid CRC and coherent content"
    )
  }
}
```

—No parte del informe para tachar cosas —notó Teseo—. Parte de una página en blanco y **añade** lo permitido.

—Esa es la diferencia entre una **lista de permitidos** y una lista de prohibidos. Si mañana se añade un campo nuevo a la pasada, con una lista de prohibidos se filtraría sin que nadie lo notara. Con la de permitidos, no sale hasta que alguien decida incluirlo.

La fecha se recorta con `take(10)`: día, sin hora.

### La cuadrícula

El **localizador Maidenhead** divide el mundo en rectángulos con letras y cifras. Cada par de caracteres afina más.

```kotlin
/**
 * Six-character Maidenhead grid square. Only its first
 * four characters ever leave the app.
 */
fun maidenhead(latDeg: Double, lonDeg: Double): String {
  val lon = (lonDeg + 180.0).coerceIn(0.0, 359.999999)
  val lat = (latDeg + 90.0).coerceIn(0.0, 179.999999)
  val sb = StringBuilder()
  sb.append('A' + floor(lon / 20.0).toInt())
  sb.append('A' + floor(lat / 10.0).toInt())
  sb.append('0' + floor((lon % 20.0) / 2.0).toInt())
  sb.append('0' + floor(lat % 10.0).toInt())
  sb.append(
    'a' + floor(((lon % 2.0) / 2.0) * 24.0).toInt()
  )
  sb.append('a' + floor((lat % 1.0) * 24.0).toInt())
  return sb.toString()
}
```

```kotlin
/**
 * The station position as published in reports and
 * files: four characters (about 220 x 110 km).
 */
fun coarseLocator(
  latDeg: Double, lonDeg: Double
): String = maidenhead(latDeg, lonDeg).take(4)
```

Se suman 180 y 90 grados para que todo sea positivo. Se divide en 18 campos de 20° por 10°, luego en 10 por 10 y luego en 24 por 24. Sumar un número a `'A'` o a `'0'` da la letra o cifra que le sigue.

Solo se comparten **cuatro** caracteres, un rectángulo de unos 2° por 1°. Y observa que `take(4)` aparece al crear el texto, al guardar el JSON y al leerlo, aunque el dato ya debería venir recortado. Eso es **defensa en profundidad**.

### La exportación

```kotlin
/**
 * Export meant for publishing: a short summary
 * ([PassFormat.shareSummary]) and, only when asked, the
 * listening audio. File names carry the date but not
 * the time.
 */
fun shareExport(
  context: Context, dir: File, withAudio: Boolean
): File? {
  val data = readRecord(dir) ?: return null
  val exportDir =
    File(rootDir(context), "_export").apply { mkdirs() }
  exportDir.listFiles()?.forEach { it.delete() }
  val day =
    PassFormat.passIdStamp(data.summary.startMs).take(8)
  val base =
    "${day}_${
        data.info.satelliteId.replace(
          Regex("[^A-Za-z0-9-]"), ""
        )
      }"
  val out = File(exportDir, "${base}_compartir.zip")
  ZipOutputStream(
    BufferedOutputStream(FileOutputStream(out))
  ).use { zos ->
    zos.setLevel(1)
    // fixed: no file times either
    fun entry(name: String) =
      ZipEntry(name).apply { time = 315_532_800_000L }
    zos.putNextEntry(entry("${base}_resumen.txt"))
    zos.write(
      PassFormat.shareSummary(data)
        .toByteArray(Charsets.UTF_8)
    )
    zos.closeEntry()
    val audio =
      File(dir, "${data.info.passId}_audio_clean.wav")
    if (withAudio && audio.exists()) {
      zos.putNextEntry(entry("${base}_audio.wav"))
      audio.inputStream().use { it.copyTo(zos) }
      zos.closeEntry()
    }
  }
  return out
}
```

—El nombre del archivo lleva el día, no la hora. Y las entradas del ZIP reciben una fecha **fija**.

—¿Por qué?

—Porque un ZIP guarda la fecha de cada archivo. Sería la hora de la pasada, escondida en los **metadatos**.

—Exacto. El audio solo se incluye si lo pides, y se usa el limpio. La función borra antes las exportaciones anteriores, para que no se envíe por error una vieja.

### El testigo de la privacidad

```kotlin
@Test
fun sharedSummaryHasNothingThatLocatesTheStation() {
  val text = PassFormat.shareSummary(record)
  assertTrue(text.contains("2026-01-01"))
  assertTrue(
    text,
    Regex("""Locator   : JJ00\r?\n""").containsMatchIn(
      text
    )
  )
  for (
    word in listOf(
      "elev",
      "azim",
      "range",
      "Doppler",
      "TLE",
      "1 66766U",
      "47.3",
      "9123",
      "T12:",
      ":02:",
      "N0CALL",
      "private note"
    )
  ) {
    assertFalse(
      "'$word' must not be shared:\n$text",
      text.contains(word, ignoreCase = true)
    )
  }
}
```

La prueba construye una pasada con valores reconocibles y exige que el texto compartido **no contenga** ninguno: ni elevación, ni TLE, ni horas, ni indicativo, ni notas.

> **Nota del arquitecto.** La prueba revisa el **texto**. El audio opcional no se analiza. El sonido lleva información: dura lo que duró la grabación y, en un modo sin corrección de Doppler, el tono podría variar con la pasada. No se ha medido cuánto revela. Antes de publicar audio, piénsalo.

La prueba usa datos inventados: indicativo `N0CALL` y cuadrícula `JJ00`. Los datos de prueba también se publican, así que no deben ser los tuyos.

## Escena 7: El archivero

```kotlin
fun writeRecord(dir: File, data: PassRecordData) {
  File(dir, "${data.info.passId}_pass.json").writeText(
    toJson(data).toString(2)
  )
  File(dir, "${data.info.passId}_report.txt").writeText(
    PassFormat.report(data)
  )
  rebuildIndex(dir.parentFile ?: return)
}
```

```kotlin
class Entry(val dir: File, val data: PassRecordData?) {
  val totalBytes: Long get() = dir.walkTopDown()
    .filter { it.isFile }.sumOf { it.length() }
}
```

```kotlin
fun list(context: Context): List<Entry> =
  (
    rootDir(context).listFiles { f ->
      f.isDirectory && !f.name.startsWith("_")
    }
      ?: emptyArray()
  )
    .sortedByDescending { it.name }
    .map { dir -> Entry(dir, readRecord(dir)) }
```
```kotlin
fun readRecord(dir: File): PassRecordData? {
  val json = dir
    .listFiles { f -> f.name.endsWith("_pass.json") }
    ?.firstOrNull()
    ?: return null
  return runCatching {
    fromJson(JSONObject(json.readText()))
  }.getOrNull()
}
```

```kotlin
fun updateNotes(
  dir: File, decodedMessage: String, notes: String
) {
  val data = readRecord(dir) ?: return
  writeRecord(
    dir,
    data.copy(
      decodedMessage = decodedMessage.trim(),
      notes = notes.trim()
    )
  )
}
```

```kotlin
fun rebuildIndex(root: File) {
  val rows = (
    root.listFiles { f ->
      f.isDirectory && !f.name.startsWith("_")
    }
      ?: emptyArray()
  )
    .sortedBy { it.name }
    .mapNotNull { dir ->
      readRecord(dir)?.let {
        PassFormat.indexRow(it, dir.name)
      }
    }
  runCatching {
    File(root, "pases.csv").writeText(
      (
        listOf(PassFormat.INDEX_HEADER) + rows
      ).joinToString("\n") + "\n"
    )
  }
}
```

`PassStore` es un `object`: una sola instancia que sabe dónde viven las carpetas, cómo leerlas y cómo mantener `pases.csv`, un índice de todas.

El índice se **reconstruye entero** desde las fichas cada vez. Es menos eficiente que añadir una línea, pero no puede quedar desacompasado: la fuente de verdad son las fichas. Las carpetas que empiezan por `_` se ignoran, porque son de exportación.

```kotlin
fun csvEscape(s: String): String =
  if (
    s.any { it == ',' || it == '"' || it == '\n' }
  ) "\"" + s.replace("\"", "\"\"") + "\"" else s
```

```kotlin
fun indexRow(
  d: PassRecordData, folder: String
): String {
  val i = d.info
  val s = d.summary
  val totalMb = d.files.sumOf { it.bytes } / 1_048_576.0
  return listOf(
    i.passId, isoUtc(s.startMs), isoUtc(
      s.endMs
    ), s.durationSec.toString(),
    csvEscape(i.satelliteName), i.noradId?.toString()
      ?: "", "%.4f".format(Locale.US, i.freqMHz),
    csvEscape(
      i.captured.kind + " " + i.captured.format
    ), csvEscape(
      i.signals.joinToString("+") { it.kind }
    ), i.receiveMode,
    n(s.maxElevationDeg), n(s.minDopplerHz, 0), n(
      s.maxDopplerHz, 0
    ), n(s.meanLevelDbfs),
    if (
      i.iqRecorded
    ) "baseband+raw" else "baseband", "%.1f".format(
      Locale.US, totalMb
    ),
    csvEscape(d.decodedMessage), csvEscape(
      d.notes
    ), csvEscape(folder)
  ).joinToString(",")
}
```

En un CSV, un campo con comas, comillas o saltos de línea va entre comillas, y sus comillas se duplican. La prueba mete una coma en el mensaje y comprueba que no aparece una columna de más.

### Partir para que llegue

```kotlin
/**
 * Splits a pass into independent zips so that a cut
 * transfer only costs one part. Single archives of
 * 100-170 MB can arrive cut short (no central
 * directory, the last file half missing). Parts: 1 data
 * (report, json, timeline, text, pictures), 2 audio, 3
 * baseband IQ, 4 raw IQ when it was recorded. Each part
 * is usable on its own.
 */
fun zipParts(context: Context, dir: File): List<File> {
  val exportDir =
    File(rootDir(context), "_export").apply { mkdirs() }
  exportDir.listFiles()?.forEach { it.delete() }
  val files =
    dir.listFiles()?.filter { it.isFile } ?: emptyList()
  fun part(name: String, sel: List<File>): File? {
    if (sel.isEmpty()) return null
    val out = File(exportDir, "${dir.name}_$name.zip")
    ZipOutputStream(
      BufferedOutputStream(FileOutputStream(out))
    ).use { zos ->
      zos.setLevel(1)
      sel.sortedBy { it.length() }.forEach { f ->
        zos.putNextEntry(ZipEntry(f.name))
        f.inputStream().use { it.copyTo(zos) }
        zos.closeEntry()
      }
    }
    return out
  }
  val audio =
    files.filter { it.name.contains("_audio_") }
  val baseband =
    files.filter { it.name.contains("baseband") }
  val rawIq = files.filter {
    it.name.endsWith(".cu8") || it.name.contains("_iq.")
  }
  val rest = files - audio.toSet() - baseband
    .toSet() - rawIq.toSet()
  return listOfNotNull(
    part("1_datos", rest),
    part("2_audio", audio),
    part("3_baseband", baseband),
    part("4_iq_crudo", rawIq)
  )
}
```

```kotlin
/**
 * Bundles a pass folder into one .zip (audio, IQ,
 * timeline, json, report) ready to send.
 */
fun zip(context: Context, dir: File): File {
  val exportDir =
    File(rootDir(context), "_export").apply { mkdirs() }
  exportDir.listFiles()?.forEach { it.delete() }
  val out = File(exportDir, "${dir.name}.zip")
  ZipOutputStream(
    BufferedOutputStream(FileOutputStream(out))
  ).use { zos ->
    zos.setLevel(1)
    // Small text files first: if a transfer of this big
    // archive is cut short, the metadata (pass.json,
    // report, timeline) is still readable.
    dir.listFiles()?.filter { it.isFile }
      ?.sortedBy { it.length() }?.forEach { f ->
      zos.putNextEntry(ZipEntry(f.name))
      f.inputStream().use { it.copyTo(zos) }
      zos.closeEntry()
    }
  }
  return out
}
```

El comentario cuenta el problema que lo motivó: archivos enormes que llegaban **cortados**. Un ZIP guarda su índice **al final**, así que un archivo truncado pierde su directorio.

La solución reparte la pasada en hasta cuatro partes, cada una útil por sí sola. Y dentro de cada ZIP los archivos pequeños van **primero**: si algo se corta, la ficha y el informe tienen más posibilidades de haber llegado.

`setLevel(1)` comprime lo mínimo: audio e I/Q se comprimen mal, y no compensa gastar tiempo.

Estos paquetes completos son **privados**: contienen todo lo que puede situar la estación.

## Escena 8: El revisor de guardia

Al terminar, algunas pasadas se examinan otra vez, con calma. Es el repaso del capítulo 10, y alguien tiene que organizarlo.

```kotlin
package com.hj8mec.radio.logging

import com.hj8mec.radio.sensors.demod.BpskCarrier
import com.hj8mec.radio.sensors.demod.Gmsk9k6Decoder
import com.hj8mec.radio.sensors.demod.PacketReview
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import java.io.File
import java.io.RandomAccessFile
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.Locale
import java.util.concurrent.Executors

/**
 * The recorded 16-bit stereo baseband of a pass as an
 * [PacketReview.IqSource] in channel units.
 */
class BasebandWavSource(
  file: File, private val gain: Double
) : PacketReview.IqSource, AutoCloseable {
  private val raf = RandomAccessFile(file, "r")
  val totalSamples: Long =
    ((raf.length() - 44) / 4).coerceAtLeast(0)

  override fun read(
    start: Long,
    i: FloatArray,
    q: FloatArray,
    count: Int
  ): Int {
    val n = minOf(count.toLong(), totalSamples - start)
      .toInt().coerceAtLeast(0)
    if (n == 0) return 0
    val raw = ByteArray(n * 4)
    raf.seek(44 + start * 4)
    raf.readFully(raw)
    val s = ByteBuffer.wrap(raw)
      .order(ByteOrder.LITTLE_ENDIAN).asShortBuffer()
    val scale = (1.0 / (32767.0 * gain)).toFloat()
    for (k in 0 until n) {
      i[k] = s.get(2 * k) * scale
      q[k] = s.get(2 * k + 1) * scale
    }
    return n
  }

  override fun close() = raf.close()
}

/**
 * Runs the review of a finished pass in the background
 * (one at a time, so leaving the screen does not stop
 * it): the packet review for FSK/GMSK passes and the
 * carrier position for BPSK 1200 passes. The result is
 * written back into the pass folder (pass.json,
 * report.txt and a frames file).
 */
object PassAnalyzer {

  private val worker = Executors
    .newSingleThreadExecutor { r ->
      Thread(r, "pass-review").apply {
        priority = Thread.MIN_PRIORITY + 1
      }
    }
  private val state =
    MutableStateFlow<Map<String, Int>>(emptyMap())

  /**
   * pass id -> progress 0..100 for the passes waiting
   * or being analysed.
   */
  val progress: StateFlow<Map<String, Int>> = state

  /**
   * Set while the SDR is receiving: the review then
   * uses a single low-priority thread so no I/Q block
   * is lost.
   */
  @Volatile var receiverBusy = false

  /**
   * Symbol rate the review should use for this pass, 0
   * when packet review does not apply.
   */
  fun reviewBaud(info: PassInfo): Int {
    if (info.decoderBaud > 0) return info.decoderBaud
    if (info.noDecoderFor.isNotBlank()) return 0
    val format = info.captured.format
    if (
      format.contains("BPSK") || format.contains("USP")
    ) return 0
    val named =
      Regex("""\b(?:GFSK|GMSK|FSK) (9k6|4k8|2k4)\b""")
      .find(format)?.groupValues?.get(1)
    if (named != null) return (
      named[0] - '0'
    ) * 1_000 + (named[2] - '0') * 100
    // Music beacons: the packets between the tunes are
    // 9k6 unless the pass says otherwise.
    return if (
      info.captured.kind == "MUSIC"
    ) 9_600 else 0
  }

  private fun wantsBpsk(info: PassInfo) =
    info.captured.format.contains("BPSK 1200")

  fun canAnalyze(info: PassInfo): Boolean =
    reviewBaud(info) > 0 || wantsBpsk(info)

  fun enqueue(dir: File) {
    val key = dir.name
    if (state.value.containsKey(key)) return
    state.update { it + (key to 0) }
    worker.execute {
      try {
        analyze(dir) { p ->
          state.update {
            it + (
              key to (p * 100).toInt().coerceIn(0, 99)
            )
          }
        }
      } catch (t: Throwable) {
        // Includes OutOfMemoryError: the recording
        // stays untouched and can be analysed again or
        // on the PC.
        runCatching {
          PassStore.readRecord(dir)
            ?.let { d ->
              store(
                dir,
                d,
                d.findings.copy(reviewState = "failed")
              )
            }
        }
      } finally {
        state.update { it - key }
      }
    }
  }

  /**
   * Synchronous review of one pass folder; also used by
   * the tests.
   */
  fun analyze(
    dir: File, progress: (Double) -> Unit = {}
  ) {
    val before = PassStore.readRecord(dir) ?: return
    val info = before.info
    val baseband = dir
      .listFiles { f ->
        f.name.contains("_baseband_") &&
          f.name.endsWith(".wav")
      }
      ?.firstOrNull()
      ?: return
    val baud = reviewBaud(info)
    var reviewHex = emptyList<String>()
    var offset: Double? = null
    var run: DecoderRun? = null
    var bpsk: BpskMeasurement? = null
    val framesFile =
      File(dir, "${info.passId}_frames_review.txt")
    BasebandWavSource(
      baseband, info.iqGain
    ).use { source ->
      if (baud > 0 && info.audioRateHz % baud == 0) {
        val threads = if (receiverBusy) 1 else (
          Runtime.getRuntime().availableProcessors() - 1
        ).coerceIn(1, 3)
        val r = PacketReview.run(
          source,
          source.totalSamples,
          info.audioRateHz,
          baud,
          threads = threads,
          progress = progress
        )
        reviewHex = r.frames
          .map { f ->
            f.data.joinToString("") {
              "%02x".format(it)
            }
          }
          .distinct()
        offset = r.detectedOffsetHz
        run = DecoderRun(
          PacketReview
            .DECODER_NAME + " $baud", PacketReview
            .DECODER_VERSION, "iq-recorded",
          r.channelCutsHz.joinToString("/") {
            "%.1f".format(Locale.US, it / 1000.0)
          } + " kHz",
          r.offsetsTriedHz, r
            .secondsProcessed, reviewHex.size
        )
        if (r.frames.isNotEmpty()) {
          val first = before.summary.firstSampleMs
            ?: before.summary.startMs
          framesFile.writeText(r.frames
            .joinToString("") { f ->
            PassFormat
              .isoUtcMs(
                first + Math.round(f.timeSec * 1000.0)
              ) + " | +%.2f s | "
              .format(Locale.US, f.timeSec) +
              Gmsk9k6Decoder
                .describe(f.data) + " | " + f.data
                .joinToString("") {
                  "%02x".format(it)
                } + "\n"
          })
        } else {
          framesFile.delete()
        }
      }
      if (wantsBpsk(info)) {
        bpsk = BpskCarrier.estimate(
          source, source.totalSamples, info.audioRateHz
        )
          ?.let {
            BpskMeasurement(
              it.hz,
              it.driftHzPerSec,
              it.timeSec,
              it.windows
            )
          }
      }
    }
    // Re-read: the operator may have edited notes while
    // this ran. A deleted pass stays deleted.
    val now = PassStore.readRecord(dir) ?: return
    val findings = now.findings.copy(
      reviewHex = reviewHex, reviewState =
        "done", detectedOffsetHz = offset,
      decoders = now.findings.decoders.filter {
        it.input != "iq-recorded"
      } + listOfNotNull(run), bpsk = bpsk
    )
    store(
      dir,
      now,
      findings,
      framesFile.takeIf { it.exists() }
    )
  }

  private fun store(
    dir: File,
    data: PassRecordData,
    findings: SignalFindings,
    framesFile: File? = null
  ) {
    var files = data.files
    if (framesFile != null) {
      files = files.filter {
        it.name != framesFile.name
      } + PassFile(
        framesFile.name, framesFile.length(), PassStore
          .sha256(framesFile),
        "packets found by the review of the " +
          "recorded I/Q (CRC-16 and content " +
          "checked), time = position in the " +
          "recording"
      )
    } else if (findings.reviewState == "done") {
      files = files.filter {
        !it.name.endsWith("_frames_review.txt")
      }
    }
    // Passes from before 1.19 have the packet sentence
    // inside the old detection text: drop it before
    // rebuilding.
    val other = data.detectionOther.split("; ")
      .filter {
        !it.contains(
          "radio packet(s) with valid CRC"
        ) &&
          !it.contains("sin decodificador")
      }
      .joinToString("; ")
    var info = data.info.let {
      if (
        it.decoderBaud == 0 && reviewBaud(it) > 0
      ) it.copy(decoderBaud = reviewBaud(it)) else it
    }
    if (
      wantsBpsk(info) && info.noDecoderFor.isBlank()
    ) info =
      info.copy(noDecoderFor = info.captured.format)
    val count = findings.distinctPackets
    val message = if (
      count > 0 &&
        (
          data.decodedMessage.isBlank() ||
            data.decodedMessage.contains(
              "packet(s) decoded"
            )
        )
    )
      "$count packet(s) decoded with valid CRC - " +
        "see the frames file(s)"
        else data
        .decodedMessage
    PassStore.writeRecord(
      dir, data.copy(
        info = info, files = files, findings =
          findings, detectionOther = other,
        detection = PassFormat.detectionText(
          other, info, findings
        ), decodedMessage = message
      )
    )
  }
}
```

### La fuente de muestras

`BasebandWavSource` cumple la interfaz `IqSource`. El repaso no sabe que las muestras vienen de un WAV: solo sabe pedir un trozo. `RandomAccessFile` permite saltar a cualquier posición.

```text
posición = 44 + muestra × 4
(dos canales de 2 bytes)
```

La escala divide entre `32767 × iqGain`, y devuelve los valores a las unidades originales. Por eso hacía falta guardar `iqGain`.

### Una cola de un solo carril

`newSingleThreadExecutor` crea **un** hilo con una cola: las revisiones se hacen una tras otra, con prioridad baja. El comentario explica la ventaja: salir de la pantalla no la detiene.

El progreso se publica en un `StateFlow`, un valor observable. La interfaz lo recoge y se redibuja sola. `state.update` modifica el mapa de forma segura entre hilos.

Mientras el receptor trabaja, `receiverBusy` reduce el repaso a un hilo. La prioridad es no perder señal **nueva**.

La función `reviewBaud` usa una **expresión regular** para sacar la velocidad de textos como «GMSK 4k8». La cuenta `(named[0] - '0') * 1000` resta caracteres para obtener la cifra.

### Fallar sin destruir

—Atrapa `Throwable` —dijo Teseo—, no solo `Exception`.

—Incluye quedarse sin memoria. En ese caso anota `failed` y deja la grabación intacta. Y `finally` quita la pasada de la lista, haya salido bien o mal.

Antes de guardar los resultados, la función **vuelve a leer** la ficha, porque el operador pudo editar las notas mientras tanto. Si la pasada se borró, no la resucita.

Queda un margen muy pequeño: si las notas se guardan entre esa lectura y la escritura, una de las dos versiones pisa a la otra. Es una deducción; no se ha observado.

## Escena 9: El diario

Además de las fichas por pasada, hay un diario de la sesión.

```kotlin
package com.hj8mec.radio.logging

import android.content.Context
import org.json.JSONObject
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.TimeZone

/**
 * One logged moment: a tuning change, a recording, a
 * capture, or a scanner hit.
 */
data class SessionEvent(
  val type: String,
  val freqMHz: Double? = null,
  val mode: String? = null,
  val bandwidthHz: Double? = null,
  val gainDb: Double? = null,
  val squelch: Float? = null,
  val signalDb: Float? = null,
  val noiseLevel: Float? = null,
  val fileName: String? = null,
  val note: String? = null
)

/**
 * Appends one JSON object per line (JSONL) to a
 * per-session log — chosen over a binary format because
 * this is meant to be *studied*: greppable, diffable,
 * and readable in any text editor or loaded a line at a
 * time into a notebook/spreadsheet for a signal
 * investigation, while still being fully structured
 * (unlike a free-text log).
 *
 * A new file starts each time [SessionLogger] is
 * constructed (i.e. once per app session), named with
 * the start time so multiple sessions never collide or
 * interleave.
 */
class SessionLogger(context: Context) {

  private val isoFormat = SimpleDateFormat(
    "yyyy-MM-dd'T'HH:mm:ss.SSS'Z'", Locale.US
  ).apply {
    timeZone = TimeZone.getTimeZone("UTC")
  }

  val file: File = run {
    val dir = File(
      context.getExternalFilesDir(null), "sesiones"
    ).apply { mkdirs() }
    val name =
      "SESION_${
          SimpleDateFormat(
            "yyyyMMdd_HHmmss", Locale.US
          ).format(Date())
        }" +
        ".jsonl"
    File(dir, name)
  }

  var entryCount: Int = 0
    private set

  fun log(event: SessionEvent) {
    val now = System.currentTimeMillis()
    val json = JSONObject().apply {
      put("ts_ms", now)
      put("iso", isoFormat.format(Date(now)))
      put("tipo", event.type)
      event.freqMHz?.let { put("freq_mhz", it) }
      event.mode?.let { put("modo", it) }
      event.bandwidthHz?.let { put("ancho_hz", it) }
      event.gainDb?.let { put("ganancia_db", it) }
      event.squelch?.let { put("squelch", it) }
      event.signalDb?.let { put("nivel_dbfs", it) }
      event.noiseLevel?.let { put("ruido", it) }
      event.fileName?.let { put("archivo", it) }
      event.note?.let { put("nota", it) }
    }
    runCatching {
      file.appendText(json.toString() + "\n")
      entryCount++
    }
  }

  companion object {
    fun listSessions(context: Context): List<File> {
      val dir = File(
        context.getExternalFilesDir(null), "sesiones"
      )
      return dir
        .listFiles { f -> f.extension == "jsonl" }
        ?.sortedByDescending { it.lastModified() }
        ?: emptyList()
    }
  }
}
```

El formato es **JSONL**: un objeto JSON por línea. Se puede ir añadiendo sin reescribir el archivo, y si la última línea queda a medias, las anteriores siguen siendo válidas.

—Es el formato opuesto a la ficha —comparó Teseo—. La ficha se escribe entera al final. El diario crece hecho a hecho.

—Cada uno para su tarea. ¿Qué habría sobrevivido al apagón?

—El diario, hasta el último suceso escrito.

`event.freqMHz?.let { put(...) }` solo escribe los campos que existen. La hora interior va en UTC; el **nombre** del archivo, en cambio, usa la hora local del teléfono. Es una incoherencia menor que conviene recordar al ordenar archivos.

## Escena 10: Lo que sale de la estación

—Queda una puerta —dijo la doctora—. La única por la que una grabación puede salir hacia una máquina ajena por decisión del programa: el análisis con un modelo de lenguaje.

### La llave

Para usar el servicio hace falta una **clave de API**, un secreto personal.

```kotlin
package com.hj8mec.radio.sensors.ai

import android.content.Context
import androidx.security.crypto
  .EncryptedSharedPreferences
import androidx.security.crypto.MasterKeys

private const val PREFS_NAME = "secure_ai_prefs"
private const val KEY_GEMINI = "gemini_api_key"

/**
 * Stores the user's Gemini API key encrypted at rest
 * (Android Keystore-backed), never in plain text.
 */
class ApiKeyStore(context: Context) {

  private val prefs = run {
    val masterKeyAlias =
      MasterKeys.getOrCreate(MasterKeys.AES256_GCM_SPEC)
    EncryptedSharedPreferences.create(
      PREFS_NAME,
      masterKeyAlias,
      context,
      EncryptedSharedPreferences.PrefKeyEncryptionScheme
        .AES256_SIV,
      EncryptedSharedPreferences
        .PrefValueEncryptionScheme
        .AES256_GCM
    )
  }

  fun getGeminiKey(): String? = prefs
    .getString(KEY_GEMINI, null)
    ?.takeIf { it.isNotBlank() }

  fun setGeminiKey(key: String) {
    prefs.edit().putString(KEY_GEMINI, key.trim())
      .apply()
  }

  fun clearGeminiKey() {
    prefs.edit().remove(KEY_GEMINI).apply()
  }
}
```

`EncryptedSharedPreferences` guarda pares de clave y valor **cifrados**. La llave maestra vive en el **Android Keystore**, un almacén del sistema pensado para que las llaves no se puedan extraer.

—¿De qué protege?

—De alguien que lea los archivos de la aplicación.

—¿Y de un teléfono completamente comprometido, o de la propia aplicación?

—No. La aplicación puede descifrarla, y tiene que poder, para usarla.

La clave **no** está escrita en el código. La pone cada usuario. Un secreto dentro de un programa publicado no es un secreto.

Según nuestro recuerdo, la biblioteca de preferencias cifradas ha quedado marcada como obsoleta por sus autores. No se ha contrastado aquí; conviene revisarlo al actualizar dependencias.

### El mensajero

```kotlin
package com.hj8mec.radio.sensors.ai

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.util.Base64
import java.util.concurrent.TimeUnit

private const val ENDPOINT =
  "https://generativelanguage.googleapis.com/v1bet" +
    "a/interactions"
private const val MODEL = "gemini-3.7-flash"

/**
 * Thin wrapper around Gemini's Interactions API for
 * *offline analysis* of a recording or screenshot — NOT
 * a live audio filter. Gemini is a multimodal language
 * model: it can listen to a clip and
 * describe/transcribe what it hears (useful when noise
 * makes a word hard to make out by ear), or look at a
 * waterfall capture and describe what it shows. It
 * cannot return a cleaned-up audio file — the real-time
 * noise reduction is the signal-processing chain in
 * [com.hj8mec.radio.sensors.demod.AudioProcessor], not
 * this.
 */
class GeminiClient(private val apiKey: String) {

  private val http = OkHttpClient.Builder()
    .connectTimeout(20, TimeUnit.SECONDS)
    .readTimeout(60, TimeUnit.SECONDS)
    .build()

  suspend fun analyzeAudio(
    file: File, prompt: String
  ): Result<String> =
    analyze(
      file,
      mimeType = "audio/wav",
      partType = "audio",
      prompt = prompt
    )

  suspend fun analyzeImage(
    file: File, prompt: String
  ): Result<String> =
    analyze(
      file,
      mimeType = "image/png",
      partType = "image",
      prompt = prompt
    )

  private suspend fun analyze(
    file: File,
    mimeType: String,
    partType: String,
    prompt: String
  ): Result<String> =
    withContext(Dispatchers.IO) {
      runCatching {
        val bytes = file.readBytes()
        require(bytes.size <= 18 * 1024 * 1024) {
          "Archivo demasiado grande para enviar " +
            "inline (máx ~18 MB)"
        }
        val b64 =
          Base64.getEncoder().encodeToString(bytes)

        val body = JSONObject().apply {
          put("model", MODEL)
          put(
            "input",
            JSONArray().apply {
              put(
                JSONObject().apply {
                  put("type", "text");
                  put("text", prompt)
                }
              )
              put(
                JSONObject().apply {
                  put("type", partType)
                  put("data", b64)
                  put("mime_type", mimeType)
                }
              )
            }
          )
        }

        val request = Request.Builder()
          .url(ENDPOINT)
          .addHeader("x-goog-api-key", apiKey)
          .addHeader("Content-Type", "application/json")
          .post(
            body.toString()
              .toRequestBody(
                "application/json".toMediaType()
              )
          )
          .build()

        http.newCall(request).execute()
          .use { response ->
          val text = response.body?.string().orEmpty()
          if (!response.isSuccessful) {
            error(
              "Gemini API ${response.code}: " +
                "${text.take(300)}"
            )
          }
          extractOutputText(text)
            ?: error(
              "Respuesta sin texto: ${text.take(300)}"
            )
        }
      }
    }

  private fun extractOutputText(raw: String): String? {
    val json =
      runCatching { JSONObject(raw) }.getOrNull()
      ?: return null
    json.optString("output_text", "")
      .takeIf { it.isNotBlank() }?.let { return it }
    // Fallback for the classic generateContent-style
    // shape, in case the account/API version differs.
    return runCatching {
      json.getJSONArray("candidates")
        .getJSONObject(0)
        .getJSONObject("content")
        .getJSONArray("parts")
        .getJSONObject(0)
        .getString("text")
    }.getOrNull()
  }
}
```

Los pasos:

1. Leer el archivo y exigir que no pase de unos 18 MB.
2. Convertirlo a **Base64**, que representa bytes con texto.
3. Construir un JSON con la pregunta y el archivo.
4. Enviarlo por **HTTPS**, con la clave en una cabecera, no en la dirección.
5. Extraer el texto de la respuesta.

`suspend` y `withContext(Dispatchers.IO)` llevan la espera a hilos de entrada y salida. `Result` envuelve el éxito o el fallo sin que una excepción escape. `require` comprueba una condición y lanza un error claro si no se cumple.

La clase prueba dos formas de respuesta, por si cambia el servicio.

> **Nota del arquitecto.** En este libro no se ha comprobado que la dirección, el nombre del modelo o el formato de la petición sigan vigentes. Los servicios externos cambian.

### Tres verdades sobre esta puerta

**Primera.** El comentario de la clase lo aclara: no es un filtro de audio. El modelo describe; no devuelve un sonido limpio.

**Segunda.** Su respuesta es una **opinión**. Puede describir con seguridad palabras que no existen en un audio ruidoso. Nunca cuenta como paquete verificado.

**Tercera.** El archivo **sale del teléfono** hacia un tercero. Solo ocurre si has puesto una clave y pulsas el botón. Pero, una vez enviado, se rige por las condiciones de ese servicio.

—¿Qué viaja? —preguntó la doctora.

—El archivo y una pregunta fija, escrita en la pantalla. No veo que se envíen la ubicación ni la ficha.

—Eso es lo que muestra el código. El archivo, sin embargo, contiene lo que se grabó. Escúchalo o míralo antes.

El diario guarda los primeros 500 caracteres de cada respuesta.

## Lo aprendido

### El archivo

- Una pasada guarda señal, contexto, calidad y hallazgos.
- `null` significa «desconocido», no cero.
- El mejor estimador depende de la forma del error: con retrasos siempre positivos, el mínimo.
- Una huella SHA-256 identifica un archivo; no es una firma.
- Un formato guardado es un contrato.

### Privacidad

- Se comparte con una lista de permitidos.
- Los datos indirectos también localizan.
- Los metadatos de un ZIP también hablan.
- Los datos de prueba deben ser inventados.
- Lo que se envía a un tercero deja de estar bajo tu control.

### Robustez

- `@Synchronized` y una marca de cerrado protegen de los rezagados.
- Lo que solo se escribe al final se pierde en un apagón.
- Cada formato de archivo resiste de forma distinta un corte.

## Ejercicios para la próxima guardia

1. Tres bloques dan como origen estimado 12, 3 y 45 ms. ¿Cuál es la mejor estimación y por qué?
2. ¿Cuánto ocupa en 8 minutos una banda base de dos canales de 16 bits a 48 000 muestras por segundo?
3. Alguien propone crear el resumen compartible borrando del informe las líneas con «elev» y «TLE». Da dos razones en contra.
4. ¿Por qué no basta el SHA-256 para demostrar la fecha de una grabación?
5. Diseña un cambio para que un apagón deje los WAV legibles.

## Respuestas

1. 3 ms. Los errores solo suman retraso, así que el menor es el más próximo al valor real.
2. 48 000 × 4 × 480 = 92 160 000 bytes, unos 88 MiB.
3. Quedarían otras pistas, como el Doppler y las horas, y cualquier campo nuevo se filtraría sin aviso.
4. La huella solo depende del contenido. Cualquiera puede calcularla en cualquier momento.
5. Por ejemplo: reescribir la cabecera con el tamaño actual cada pocos segundos y volver al final del archivo, dentro de los métodos sincronizados.

## En el próximo capítulo

Teseo cerró el último cajón.

—Ya he visto todas las piezas.

—Las has visto una a una. —La doctora desplegó un plano que cubría la mesa entera—. Ahora quiero que veas por qué están donde están. Qué puede depender de qué. Qué comprueban las pruebas y qué no. Quién puede usar este programa y con qué condiciones.

En lo alto del plano había dos rectángulos y una sola flecha entre ellos.

—**Capítulo 13: La ciudad entera**.

---

[← Anterior](11-las-imagenes-dos-casos-dificiles.md) · [Índice](README.md) · [Siguiente →](13-la-ciudad-entera.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
