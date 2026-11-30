[← Anterior](10-nucleo-las-imagenes-de-meteor-m.md) · [Índice](../README.md) · [Siguiente →](12-pantallas-arranque-estado-y-estilo.md)

# Códice, tomo XI. Núcleo: la memoria honrada

Registro de pases, repaso, diario y servicio externo opcional.

## PassLog.kt

Capítulo 12. El modelo, la sesión, el informe y el archivero.

Ruta: `core/…/radio/logging/PassLog.kt`

### PassLog.kt, parte 1 de 12

```kotlin
package com.hj8mec.radio.logging

import android.content.Context
import com.hj8mec.radio.sensors.WavRecorder
import org.json.JSONArray
import org.json.JSONObject
import java.io.BufferedOutputStream
import java.io.File
import java.io.FileOutputStream
import java.io.OutputStream
import java.security.MessageDigest
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.TimeZone
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream
import kotlin.math.floor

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

### PassLog.kt, parte 2 de 12

```kotlin
data class PassSignalInfo(
  val kind: String,
  val format: String,
  val detail: String
)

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

data class PassFile(
  val name: String,
  val bytes: Long,
  val sha256: String,
  val role: String
)
```

### PassLog.kt, parte 3 de 12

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

object PassFormat {

  const val NOT_DECODED_NOTE =
    "El decodificador de la app no obtuvo " +
      "paquetes. Esto no demuestra que no hubiera " +
      "señal. Conserva el IQ para analizarlo en el " +
      "PC"

  fun isoUtcMs(ms: Long): String =
    SimpleDateFormat(
      "yyyy-MM-dd'T'HH:mm:ss.SSS'Z'", Locale.US
    )
      .apply { timeZone = TimeZone.getTimeZone("UTC") }
      .format(Date(ms))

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
          "coherent content (distinct contents" +
          "$review)"
      i
        .decoderBaud > 0 ->
          "0 radio packet(s) with valid CRC and " +
            "coherent content$review. " +
            "$NOT_DECODED_NOTE"
      i.noDecoderFor
        .isNotBlank() ->
          "sin decodificador para " +
            "${i.noDecoderFor} (the app has no " +
            "decoder for this mode; this says " +
            "nothing about reception)"
      else -> ""
    }
  }
```

### PassLog.kt, parte 4 de 12

```kotlin
  fun detectionText(
    other: String, i: PassInfo, f: SignalFindings
  ): String =
    listOf(other, packetSentence(i, f))
      .filter { it.isNotBlank() }.joinToString("; ")

  /**
   * The only text meant to leave the station: date
   * without time, no elevation, azimuth, range,
   * Doppler, TLE or timeline (together with the pass
   * times they locate the station far better than the
   * grid square).
   */
  fun shareSummary(d: PassRecordData): String {
    val i = d.info
    return buildString {
      appendLine(
        "${com.hj8mec.radio.CoreIdentity.appName} " +
          "- resumen para compartir"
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

  fun isoUtc(ms: Long): String =
    SimpleDateFormat(
      "yyyy-MM-dd'T'HH:mm:ss'Z'", Locale.US
    )
      .apply { timeZone = TimeZone.getTimeZone("UTC") }
      .format(Date(ms))

  fun passIdStamp(ms: Long): String =
    SimpleDateFormat("yyyyMMdd_HHmmss'Z'", Locale.US)
      .apply { timeZone = TimeZone.getTimeZone("UTC") }
      .format(Date(ms))

  /**
   * Six-character Maidenhead grid square. Only its
   * first four characters ever leave the app.
   */
  fun maidenhead(
    latDeg: Double, lonDeg: Double
  ): String {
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

  /**
   * The station position as published in reports and
   * files: four characters (about 220 x 110 km).
   */
  fun coarseLocator(
    latDeg: Double, lonDeg: Double
  ): String = maidenhead(latDeg, lonDeg).take(4)

  /**
   * Epoch of a TLE line 1 (columns 19–32,
   * YYDDD.DDDDDDDD) in UTC milliseconds.
   */
  fun tleEpochMs(line1: String): Long? = runCatching {
    val yy = line1.substring(18, 20).trim().toInt()
    val day = line1.substring(20, 32).trim().toDouble()
    val year = if (yy < 57) 2000 + yy else 1900 + yy
    val cal = java.util.Calendar
      .getInstance(TimeZone.getTimeZone("UTC")).apply {
      clear();
      set(year, java.util.Calendar.JANUARY, 1, 0, 0, 0)
    }
    cal.timeInMillis + (
      (day - 1.0) * 86_400_000.0
    ).toLong()
  }.getOrNull()

  fun csvEscape(s: String): String =
    if (
      s.any { it == ',' || it == '"' || it == '\n' }
    ) "\"" + s.replace("\"", "\"\"") + "\"" else s

  private fun n(v: Double?, digits: Int = 1) = if (
    v == null
  ) "" else "%.${digits}f".format(Locale.US, v)

  val INDEX_HEADER =
    "pass_id,start_utc,end_utc,duration_s,satellit" +
      "e,norad,freq_mhz,captured_signal,signal_kinds" +
      ",mode," +
    "max_elevation_deg,min_doppler_hz,max_doppler_" +
      "hz,mean_level_dbfs,iq_recorded,total_mb,decod" +
      "ed_message,notes,folder"
```

### PassLog.kt, parte 5 de 12

```kotlin
  fun indexRow(
    d: PassRecordData, folder: String
  ): String {
    val i = d.info
    val s = d.summary
    val totalMb =
      d.files.sumOf { it.bytes } / 1_048_576.0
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
      "===========================================" +
        "=========="
    )
    sb.appendLine(
      "PRIVADO / PRIVATE: elevation, azimuth, " +
        "range, Doppler, TLE and times can locate " +
        "the station better than the grid square."
    )
    sb.appendLine(
      "            Para publicar usa «Exportar " +
        "para compartir»."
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
        "${i.receiveMode}); this is what the " +
        "receiver was set to, not proof of reception"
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
        "Signal   $mark: ${it.kind} — ${it.format}" +
          if (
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
      ) "open" else "%.2f".format(
        Locale.US, i.squelch
      )))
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
    sb.appendLine("Clock     : " + (i.clockErrorMs
      ?.let {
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
          "dongle/USB latency (a few ms) not " +
          "measured"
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
          "AOS / LOS : el %s / %s deg, az %s / %s " +
            "deg"
        .format(
        Locale.US, n(s.aosElevationDeg), n(
          s.losElevationDeg
        ), n(s.aosAzimuthDeg, 0), n(
          s.losAzimuthDeg, 0
        )))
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
          Locale.US,
          q.saturatedPct,
          q.basebandClippedPct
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
        "Level     : mean %.1f dBFS, peak %.1f " +
          "dBFS (channel level, not calibrated)"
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
            "input ${it.input}, filters ${it.filters}" +
            ", offsets " +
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
          "BPSK 1200 : carrier %+.0f Hz from the " +
            "I/Q centre, drift %+.2f Hz/s (%d " +
            "windows, around second %.0f). Position " +
            "only, nothing decoded"
        .format(
        Locale.US, it.carrierHz, it.driftHzPerSec, it
          .windows, it.atSec))
      if (
        i.receiveMode.startsWith("USB") &&
          it.outsideUsbAudio
      ) sb.appendLine(
        "            AVISO: la portadora queda " +
          "fuera del audio útil (300-2800 Hz): usa " +
          "el IQ o cambia offset_hz"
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
          "TLE epoch : ${isoUtc(ep)} (%.1f h " +
            "before the pass start)"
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

### PassLog.kt, parte 6 de 12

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
          "$name: WAV 16-bit stereo, " +
            "${i.audioRateHz} sps, I = left, Q = " +
            "right, " +
        (
          if (
            i.dopplerCorrection
          ) "Doppler-corrected"
            else "NOT Doppler-corrected"
        ) +
        "; nominal+Doppler+offset sits at %+.0f " +
          "Hz from the centre"
          .format(Locale.US, i.basebandCarrierHz) +
        (
          if (
            i.basebandCarrierHz != 0.0
          )
            " (CW pitch of the app, not a " +
              "transmitter offset)"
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
}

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

  /**
   * Called with every block that goes into the files,
   * before it is counted. [arrivalNanos] is the
   * monotonic time the USB transfer completed;
   * [wallMs]/[nowNanos] tie the monotonic clock to the
   * phone clock; [delaySec] is the group delay of the
   * channel filter.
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
    if (
      arrivedSincefirst <= 10L * info.sdrSampleRateHz
    ) {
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

### PassLog.kt, parte 7 de 12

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

  /**
   * A coherent, CRC-valid packet of the live decoder.
   */
  @Synchronized
  fun notePacket(hex: String) {
    if (!closed) liveHex.add(hex)
  }

  /**
   * Packets that passed the CRC but carry neither a
   * legible AX.25 address nor CSV text.
   */
  var suspectFrameCount = 0
    private set

  /**
   * Blocks the app dropped since this recording
   * started.
   */
  val droppedSinceStart: Long @Synchronized get() = if (
    droppedAtStart < 0
  ) 0L else droppedNow - droppedAtStart

  /**
   * Called for every raw I/Q block: [saturated] 8-bit
   * values at the rails, and the engine's running
   * totals of blocks received over USB and dropped,
   * read together with the monotonic clock [nanos].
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

  @Synchronized
  fun quality(): CaptureQuality? {
    if (sdrSamples == 0L) return null
    val elapsed = (lastNanos - firstNanos) / 1e9
    val arrived = (
      receivedNow - receivedAtStart
    ) * samplesPerBlock.toDouble() / info
      .sdrSampleRateHz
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
  private val markers = ArrayList<Pair<Long, String>>()
  private var closed = false

  /**
   * Operator note ("heard CW", "heard telemetry"): ends
   * up in timeline.csv, pass.json and the report.
   */
  @Synchronized
  fun addMarker(
    label: String,
    utcMs: Long = System.currentTimeMillis()
  ) { markers.add(utcMs to label) }
  private val framesName = "${info.passId}_frames.txt"
  private val cwName = "${info.passId}_cw.txt"

  /**
   * Morse text decoded during the pass (set by the
   * caller before [writeMetadata]).
   */
  @Volatile var cwText: String = ""
  private var framesOut: java.io.Writer? = null
  var frameCount = 0
    private set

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
      if (
        coherent
      ) frameCount++ else suspectFrameCount++
    }
  }
```

### PassLog.kt, parte 8 de 12

```kotlin
  private val ssdv =
    com.hj8mec.radio.sensors.ssdv.SsdvAssembler()
  private val ssdvDirty = LinkedHashMap<com.hj8mec.radio
    .sensors.ssdv.SsdvAssembler.Image, Long>()
  private var ssdvWrittenAt = 0L

  /**
   * SSDV packets accepted so far / pictures started
   * (for the UI).
   */
  val ssdvPackets: Int get() = ssdv.packetsAccepted
  val ssdvImages: Int get() = ssdv.allImages().size

  private fun ssdvFile(
    img: com.hj8mec.radio.sensors.ssdv.SsdvAssembler
      .Image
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
   * rebuilt as JPEG (lost parts grey) in the pass
   * folder, at most every 4 s while packets keep
   * arriving. Returns how many new SSDV packets the
   * frame contributed.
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

  @Synchronized
  fun addPoint(p: TimelinePoint) {
    if (!closed) timeline.add(p)
  }

  @Synchronized
  fun writeAudio(raw: ShortArray, clean: ShortArray) {
    if (closed) return
    if (raw.isNotEmpty()) rawWav.write(raw, raw.size)
    if (clean.isNotEmpty()) cleanWav.write(
      clean, clean.size
    )
  }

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

  @Synchronized
  fun writeIq(bytes: ByteArray) {
    if (!closed) runCatching { iqOut?.write(bytes) }
  }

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
        "utc,elevation_deg,azimuth_deg,range_km,do" +
          "ppler_hz,level_dbfs,applied_doppler_hz,cw" +
          "_locked,cw_residual_hz,cw_snr_db,cw_weak_" +
          "offset_hz,cw_weak_cn0_dbhz,cw_assisted,cw" +
          "_carrier_hz,adc_clip_pct,adc_rms_dbfs,off" +
          "set_hz,gain_db,dropped_blocks,marker"
      )
      val mk = synchronized(this@PassSession) {
        markers.toList()
      }
      var mi = 0
      points.forEach {
        val labels = ArrayList<String>()
        while (
          mi < mk.size && mk[mi].first <= it.utcMs
        ) { labels.add(mk[mi].second); mi++ }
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
          it.cwAssisted?.let { v ->
            if (v) "1" else "0"
          }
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
      minDopplerHz = dopplers
        .minOrNull(), maxDopplerHz = dopplers
        .maxOrNull(),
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
      firstSampleOnNetworkTime =
        info.clockErrorMs != null
    )
```

### PassLog.kt, parte 9 de 12

```kotlin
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
          "complex baseband IQ, " +
            "Doppler-corrected, 16-bit stereo (I/Q) " +
            "- input for gr-satellites / SDR++ / " +
            "GFSK-GMSK decoders"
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
              " ($assistedSec s followed through " +
                "the long-integration detector)"
              else ""
          ) else "no steady CW carrier found"
      )
      val weakSec =
        points.count { it.cwWeakCandidateHz != null }
      if (weakSec > 0) {
        val best = points.mapNotNull { it.cwWeakCn0Db }
          .maxOrNull()
          ?: 0.0
        add(
          "weak steady line seen for $weakSec s " +
            "(peak ~%.0f dB-Hz; may be a ground " +
            "carrier, see timeline " +
            "cw_weak_offset_hz)"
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
            "CW telemetry as decoded " +
              "(unverified): ${it.summary()}"
          )
        }
      if (ssdv.packetsAccepted > 0) add(
        "${ssdv.packetsAccepted} SSDV packet(s) " +
          "in ${ssdv.allImages().size} picture(s)"
      )
      if (cwText.isNotBlank()) add(
        "Morse text decoded (" +
          "${cwText.trim().length} chars)"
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
              com.hj8mec.radio.CoreIdentity
                .decoderPrefix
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
          "$frameCount packet(s) decoded with " +
            "valid CRC - see ${framesName}"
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

### PassLog.kt, parte 10 de 12

```kotlin
  private fun describe(
    name: String, role: String
  ): PassFile {
    val f = File(dir, name)
    return PassFile(
      name, f.length(), PassStore.sha256(f), role
    )
  }
}

/**
 * Reads, updates, exports and indexes the pass folders
 * under auto_audio/.
 */
object PassStore {

  fun rootDir(context: Context) = File(
    context.getExternalFilesDir(null), "auto_audio"
  )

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

  private fun JSONObject.dbl(k: String): Double? =
    if (isNull(k) || !has(k)) null else getDouble(k)
  private fun JSONObject.lng(k: String): Long? =
    if (isNull(k) || !has(k)) null else getLong(k)
  private fun JSONObject.str(k: String): String? =
    if (isNull(k) || !has(k)) null else getString(k)
  private fun nul(v: Any?): Any = v ?: JSONObject.NULL

  fun toJson(d: PassRecordData): JSONObject {
    val i = d.info
    val s = d.summary
    return JSONObject().apply {
      put("schema", 1)
      put("pass_id", i.passId)
      put("satellite", JSONObject().apply {
        put("id", i.satelliteId);
        put("name", i.satelliteName);
        put("norad", nul(i.noradId));
        put("operator", i.origin)
      })
      put("signals", JSONArray().apply {
        i.signals.forEach {
          put(
            JSONObject().apply {
              put("kind", it.kind);
              put("format", it.format);
              put("detail", it.detail)
            }
          )
        }
      })
      put(
        "captured_signal",
        JSONObject().apply {
          put("kind", i.captured.kind);
          put("format", i.captured.format);
          put("detail", i.captured.detail)
        }
      )
      // Same content as captured_signal under the name
      // it will keep in schema 2 ("captured" suggested
      // it was received).
      put(
        "selected_signal",
        JSONObject().apply {
          put("kind", i.captured.kind);
          put("format", i.captured.format);
          put("detail", i.captured.detail)
        }
      )
      put("frequency_mhz", i.freqMHz)
      put("receiver", JSONObject().apply {
        put("mode", i.receiveMode);
        put("gain_db", i.gainDb);
        put("squelch", i.squelch.toDouble())
        put("doppler_correction", i.dopplerCorrection);
        put("manual_offset_hz", i.manualOffsetHz)
        put("sdr_sample_rate_hz", i.sdrSampleRateHz);
        put("audio_rate_hz", i.audioRateHz)
        // iq_recorded: an I/Q file exists (the baseband
        // WAV always does); raw_iq_recorded: the 960
        // kS/s cu8 backup too.
        put("iq_recorded", true);
        put("raw_iq_recorded", i.iqRecorded)
        put("baseband_recorded", true);
        put(
          "channel_bandwidth_hz", i.channelBandwidthHz
        )
        put(
          "channel_filter",
          "low-pass, -6 dB at +- channel_bandwidth_hz"
        );
        put("iq_flat_1db_hz", i.iqFlatHz)
        put("offset_hz", i.manualOffsetHz);
        put("profile", i.profileLabel);
        put("baseband_carrier_hz", i.basebandCarrierHz)
        put(
          "nominal_hz",
          Math.round(i.freqMHz * 1_000_000.0)
        );
        put("dongle_centre_hz", i.dongleCentreHz)
        put("clock_error_ms", nul(i.clockErrorMs))
        put("dongle_lo_offset_hz", 192000);
        put("sdr_ppm", i.sdrPpm)
        put("iq_gain", i.iqGain);
        put("decoder_baud", i.decoderBaud);
        put("no_decoder_for", i.noDecoderFor)
      })
      put("station", JSONObject().apply {
        put("callsign", i.callsign);
        put("antenna", i.antenna)
        put("locator", nul(i.locator?.take(4)))
      })
      put("tle", JSONObject().apply {
        put("name", nul(i.tleName));
        put("line1", nul(i.tleLine1));
        put("line2", nul(i.tleLine2))
        put(
          "epoch_utc",
          nul(
            i.tleLine1
              ?.let { PassFormat.tleEpochMs(it) }
              ?.let { PassFormat.isoUtc(it) }
          )
        )
        put(
          "age_hours_at_start",
          nul(
            i.tleLine1
              ?.let { PassFormat.tleEpochMs(it) }
              ?.let { (s.startMs - it) / 3_600_000.0 }
          )
        )
      })
      put("summary", JSONObject().apply {
        put("start_ms", s.startMs);
        put("end_ms", s.endMs)
        put("start_utc", PassFormat.isoUtc(s.startMs));
        put("end_utc", PassFormat.isoUtc(s.endMs))
        put("duration_s", s.durationSec)
        put("first_sample_ms", nul(s.firstSampleMs))
        put(
          "first_sample_utc",
          nul(
            s.firstSampleMs?.let {
              PassFormat.isoUtcMs(it)
            }
          )
        )
        put(
          "first_sample_clock",
          if (
            s.firstSampleMs == null
          ) JSONObject.NULL else if (
            s.firstSampleOnNetworkTime
          ) "network" else "phone"
        )
        put(
          "max_elevation_deg", nul(s.maxElevationDeg)
        );
        put(
          "max_elevation_ms", nul(s.maxElevationUtcMs)
        )
        put(
          "aos_elevation_deg", nul(s.aosElevationDeg)
        );
        put("aos_azimuth_deg", nul(s.aosAzimuthDeg))
        put(
          "los_elevation_deg", nul(s.losElevationDeg)
        );
        put("los_azimuth_deg", nul(s.losAzimuthDeg))
        put("min_doppler_hz", nul(s.minDopplerHz));
        put("max_doppler_hz", nul(s.maxDopplerHz))
        put("mean_level_dbfs", nul(s.meanLevelDbfs));
        put("max_level_dbfs", nul(s.maxLevelDbfs))
        put(
          "max_doppler_rate_hz_s",
          nul(s.maxDopplerRateHzS)
        )
        put(
          "doppler_sign",
          "positive = received above nominal " +
            "(satellite approaching)"
        )
      })
      s.quality?.let { q ->
        put("capture_quality", JSONObject().apply {
          put("sdr_samples", q.sdrSamples);
          put("saturated_values", q.saturatedValues);
          put("saturated_pct", q.saturatedPct)
          put("dropped_blocks", q.droppedBlocks);
          put("dropped_samples", q.droppedSamples)
          put(
            "usb_deficit_s_estimate",
            nul(q.usbDeficitSec)
          )
          put("baseband_samples", q.basebandSamples);
          put("baseband_clipped", q.basebandClipped)
          put(
            "baseband_clipped_pct", q.basebandClippedPct
          )
          put(
            "monotonic_span_s", nul(q.monotonicSpanSec)
          );
          put("arrived_samples", q.arrivedSamples)
        })
      }
      put(
        "iq_files",
        JSONArray().apply {
          PassFormat
            .iqDescriptions(i, d.files.map { it.name })
            .forEach { put(it) }
        }
      )
      put("files", JSONArray().apply {
        d.files.forEach {
          put(
            JSONObject().apply {
              put("name", it.name);
              put("bytes", it.bytes);
              put("sha256", it.sha256);
              put("role", it.role)
            }
          )
        }
      })
      put("detected", d.detection)
      put("detected_other", d.detectionOther)
      val fd = d.findings
      put(
        "detected_offset_hz", nul(fd.detectedOffsetHz)
      )
      put("packet_review", fd.reviewState)
      put(
        "packets_live_hex",
        JSONArray().apply {
          fd.liveHex.forEach { put(it) }
        }
      )
      put(
        "packets_review_hex",
        JSONArray().apply {
          fd.reviewHex.forEach { put(it) }
        }
      )
      put("decoders", JSONArray().apply {
        fd.decoders.forEach { r ->
          put(JSONObject().apply {
            put("decoder_name", r.name);
            put("decoder_version", r.version);
            put("input", r.input);
            put("filters", r.filters)
            put(
              "offsets_hz",
              JSONArray().apply {
                r.offsetsHz.forEach { put(it) }
              }
            )
            put(
              "seconds_processed", r.secondsProcessed
            );
            put("packets", r.frames)
          })
        }
      })
      fd.bpsk?.let { b ->
        put("bpsk_carrier", JSONObject().apply {
          put("carrier_hz", b.carrierHz);
          put("drift_hz_s", b.driftHzPerSec);
          put("at_s", b.atSec);
          put("windows", b.windows)
        })
      }
      put(
        "markers",
        JSONArray().apply {
          d.markers.forEach {
            put(
              JSONObject().apply {
                put("utc", PassFormat.isoUtc(it.first));
                put("ms", it.first);
                put("label", it.second)
              }
            )
          }
        }
      )
      put("decoded_message", d.decodedMessage)
      put("notes", d.notes)
      put("app_version", i.appVersion)
    }
  }
```

### PassLog.kt, parte 11 de 12

```kotlin
  fun fromJson(j: JSONObject): PassRecordData {
    val sat = j.getJSONObject("satellite")
    val rx = j.getJSONObject("receiver")
    val st = j.getJSONObject("station")
    val tle = j.getJSONObject("tle")
    val sm = j.getJSONObject("summary")
    val sigs = j.getJSONArray("signals")
    val fl = j.getJSONArray("files")
    val info = PassInfo(
      passId = j.getString("pass_id"), satelliteId = sat
        .getString("id"), satelliteName = sat
        .getString("name"),
      noradId = sat.lng("norad")?.toInt(), origin =
        sat.getString("operator"),
      signals = (0 until sigs.length()).map {
        sigs.getJSONObject(it)
          .let { o ->
            PassSignalInfo(
              o.getString("kind"),
              o.getString("format"),
              o.getString("detail")
            )
          }
      },
      captured = j.optJSONObject("captured_signal")
        ?.let { o ->
          PassSignalInfo(
            o.getString("kind"),
            o.getString("format"),
            o.optString("detail", "")
          )
        }
        ?: sigs.optJSONObject(0)
          ?.let { o ->
            PassSignalInfo(
              o.getString("kind"),
              o.getString("format"),
              o.getString("detail")
            )
          }
        ?: PassSignalInfo("?", "?", ""),
      freqMHz = j
        .getDouble("frequency_mhz"), receiveMode = rx
        .getString("mode"), gainDb = rx
        .getDouble("gain_db"),
      squelch = rx.getDouble("squelch")
        .toFloat(), dopplerCorrection = rx
        .getBoolean("doppler_correction"),
      manualOffsetHz = rx
        .getDouble("manual_offset_hz"), callsign = st
        .getString("callsign"), antenna = st
        .getString("antenna"),
      // Files written before 1.18 carried coordinates:
      // keep only the four-character square from them.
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
      appVersion = j
        .optString("app_version", ""), sdrSampleRateHz =
          rx
        .getInt("sdr_sample_rate_hz"),
      audioRateHz = rx.getInt("audio_rate_hz"),
      iqRecorded = if (rx.has("raw_iq_recorded")) rx
        .getBoolean("raw_iq_recorded") else rx
        .getBoolean("iq_recorded"),
      profileLabel = rx.optString("profile", ""),
      basebandCarrierHz = if (
        rx.has("baseband_carrier_hz")
      ) rx.getDouble("baseband_carrier_hz")
        else if (
          rx.getString("mode").startsWith("CW")
        ) 700.0 else 0.0,
      iqFlatHz = rx
        .optDouble(
          "iq_flat_1db_hz", 0.0
        ), dongleCentreHz = rx
        .optLong("dongle_centre_hz", 0L),
      clockErrorMs = rx.lng("clock_error_ms"),
      channelBandwidthHz =
        rx.optDouble("channel_bandwidth_hz", 0.0),
      sdrPpm = rx.optDouble("sdr_ppm", 0.0),
      iqGain = rx.optDouble("iq_gain", 24.0),
      // Passes recorded before 1.19 can still be
      // reviewed: they ran the packet decoder on every
      // FM data signal.
      decoderBaud = if (
        rx.has("decoder_baud")
      ) rx.getInt("decoder_baud") else 0,
      noDecoderFor = rx.optString("no_decoder_for", "")
    )
    val summary = PassSummary(
      sm.getLong("start_ms"), sm.getLong("end_ms"), sm
        .dbl("max_elevation_deg"), sm
        .lng("max_elevation_ms"),
      sm.dbl("aos_elevation_deg"), sm
        .dbl("aos_azimuth_deg"), sm
        .dbl("los_elevation_deg"), sm
        .dbl("los_azimuth_deg"),
      sm.dbl("min_doppler_hz"), sm
        .dbl("max_doppler_hz"), sm
        .dbl("mean_level_dbfs"), sm
        .dbl("max_level_dbfs"),
      sm.dbl("max_doppler_rate_hz_s"),
      j.optJSONObject("capture_quality")?.let { o ->
        CaptureQuality(
          o.getLong("sdr_samples"), o
            .getLong("saturated_values"), o
            .getLong("dropped_blocks"), o
            .getLong("dropped_samples"),
          o.dbl("usb_deficit_s_estimate"), o
            .getLong("baseband_samples"), o
            .getLong("baseband_clipped"),
          o.dbl("monotonic_span_s"), o
            .optLong("arrived_samples", 0L)
        )
      },
      firstSampleMs = sm.lng("first_sample_ms"),
      firstSampleOnNetworkTime = sm.optString(
        "first_sample_clock", ""
      ) == "network"
    )
    val files = (0 until fl.length()).map {
      fl.getJSONObject(it)
        .let { o ->
          PassFile(
            o.getString("name"),
            o.getLong("bytes"),
            o.getString("sha256"),
            o.getString("role")
          )
        }
    }
    val mk = j.optJSONArray("markers")
    val markers = if (mk == null) emptyList() else (
      0 until mk.length()
    ).map {
      mk.getJSONObject(it)
        .let { o ->
          o.optLong("ms") to o.optString("label")
        }
    }
    fun strings(key: String): List<String> = j
      .optJSONArray(key)
      ?.let { a ->
        (0 until a.length()).map { a.getString(it) }
      }
      ?: emptyList()
    val runs = j.optJSONArray("decoders")?.let { a ->
      (0 until a.length()).map { a.getJSONObject(it) }
        .map { o ->
        val off = o.getJSONArray("offsets_hz")
        DecoderRun(
          o.getString("decoder_name"), o
            .getString("decoder_version"), o
            .getString("input"), o.getString("filters"),
          (0 until off.length())
            .map { off.getDouble(it) }, o
            .getDouble("seconds_processed"), o
            .getInt("packets")
        )
      }
    } ?: emptyList()
    val findings = SignalFindings(
      strings("packets_live_hex"), strings(
        "packets_review_hex"
      ), j.optString("packet_review", ""),
      j.dbl("detected_offset_hz"), runs,
      j.optJSONObject("bpsk_carrier")
        ?.let {
          BpskMeasurement(
            it.getDouble("carrier_hz"),
            it.getDouble("drift_hz_s"),
            it.getDouble("at_s"),
            it.getInt("windows")
          )
        }
    )
    return PassRecordData(
      info, summary, files, j
        .optString("decoded_message", ""), j
        .optString("notes", ""), j
        .optString("detected", ""), markers,
      findings, j.optString(
        "detected_other", j.optString("detected", "")
      )
    )
  }
```

### PassLog.kt, parte 12 de 12

```kotlin
  fun writeRecord(dir: File, data: PassRecordData) {
    File(
      dir, "${data.info.passId}_pass.json"
    ).writeText(toJson(data).toString(2))
    File(
      dir, "${data.info.passId}_report.txt"
    ).writeText(PassFormat.report(data))
    rebuildIndex(dir.parentFile ?: return)
  }

  class Entry(
    val dir: File, val data: PassRecordData?
  ) {
    val totalBytes: Long get() = dir.walkTopDown()
      .filter { it.isFile }.sumOf { it.length() }
  }

  fun list(context: Context): List<Entry> =
    (
      rootDir(context).listFiles { f ->
        f.isDirectory && !f.name.startsWith("_")
      }
        ?: emptyArray()
    )
      .sortedByDescending { it.name }
      .map { dir -> Entry(dir, readRecord(dir)) }

  fun readRecord(dir: File): PassRecordData? {
    val json = dir
      .listFiles { f -> f.name.endsWith("_pass.json") }
      ?.firstOrNull()
      ?: return null
    return runCatching {
      fromJson(JSONObject(json.readText()))
    }.getOrNull()
  }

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

  /**
   * Splits a pass into independent zips so that a cut
   * transfer only costs one part. Single archives of
   * 100-170 MB can arrive cut short (no central
   * directory, the last file half missing). Parts: 1
   * data (report, json, timeline, text, pictures), 2
   * audio, 3 baseband IQ, 4 raw IQ when it was
   * recorded. Each part is usable on its own.
   */
  fun zipParts(
    context: Context, dir: File
  ): List<File> {
    val exportDir = File(
      rootDir(context), "_export"
    ).apply { mkdirs() }
    exportDir.listFiles()?.forEach { it.delete() }
    val files = dir.listFiles()?.filter { it.isFile }
      ?: emptyList()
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
      it.name.endsWith(".cu8") ||
        it.name.contains("_iq.")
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

  /**
   * Export meant for publishing: a short summary
   * ([PassFormat.shareSummary]) and, only when asked,
   * the listening audio. File names carry the date but
   * not the time.
   */
  fun shareExport(
    context: Context, dir: File, withAudio: Boolean
  ): File? {
    val data = readRecord(dir) ?: return null
    val exportDir = File(
      rootDir(context), "_export"
    ).apply { mkdirs() }
    exportDir.listFiles()?.forEach { it.delete() }
    val day = PassFormat
      .passIdStamp(data.summary.startMs).take(8)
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

  /**
   * Bundles a pass folder into one .zip (audio, IQ,
   * timeline, json, report) ready to send.
   */
  fun zip(context: Context, dir: File): File {
    val exportDir = File(
      rootDir(context), "_export"
    ).apply { mkdirs() }
    exportDir.listFiles()?.forEach { it.delete() }
    val out = File(exportDir, "${dir.name}.zip")
    ZipOutputStream(
      BufferedOutputStream(FileOutputStream(out))
    ).use { zos ->
      zos.setLevel(1)
      // Small text files first: if a transfer of this
      // big archive is cut short, the metadata
      // (pass.json, report, timeline) is still
      // readable.
      dir.listFiles()?.filter { it.isFile }
        ?.sortedBy { it.length() }?.forEach { f ->
        zos.putNextEntry(ZipEntry(f.name))
        f.inputStream().use { it.copyTo(zos) }
        zos.closeEntry()
      }
    }
    return out
  }
}
```

## PassAnalyzer.kt

Capítulo 12. El revisor en segundo plano.

Ruta: `core/…/radio/logging/PassAnalyzer.kt`

### PassAnalyzer.kt, parte 1 de 2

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
```

### PassAnalyzer.kt, parte 2 de 2

```kotlin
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

## SessionLogger.kt

Capítulo 12. El diario de la sesión.

Ruta: `core/…/radio/logging/SessionLogger.kt`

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

## ApiKeyStore.kt

Capítulo 12. La clave del usuario, cifrada.

Ruta: `core/…/radio/sensors/ai/ApiKeyStore.kt`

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

## GeminiClient.kt

Capítulo 12. El análisis externo a petición.

Ruta: `core/…/radio/sensors/ai/GeminiClient.kt`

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

---

[← Anterior](10-nucleo-las-imagenes-de-meteor-m.md) · [Índice](../README.md) · [Siguiente →](12-pantallas-arranque-estado-y-estilo.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
