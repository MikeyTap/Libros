[← Anterior](14-pantallas-entrada-y-radar.md) · [Índice](../README.md) · [Siguiente →](16-pantallas-escucha-libre.md)

# Códice, tomo XV. Pantallas: el modo automático

La pantalla más extensa de la ciudad.

## AutoSatScreen.kt

Capítulo 7. Esperar, sintonizar, grabar y revisar.

Ruta: `app/…/radio/ui/screens/AutoSatScreen.kt`

### AutoSatScreen.kt, parte 1 de 14

```kotlin
package com.hj8mec.radio.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape
  .RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Slider
import androidx.compose.material3.SliderDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.hj8mec.radio.data.SignalKind
import com.hj8mec.radio.data.SignalStatus
import com.hj8mec.radio.data.SpecialSatellite
import com.hj8mec.radio.data.SpecialSatelliteData
import com.hj8mec.radio.data.SpecialSignal
import kotlin.math.abs
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.TextButton
import androidx.compose.runtime.rememberCoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import com.hj8mec.radio.logging.PassInfo
import com.hj8mec.radio.logging.PassFormat
import com.hj8mec.radio.logging.PassSession
import com.hj8mec.radio.logging.PassSignalInfo
import com.hj8mec.radio.logging.PassStore
import com.hj8mec.radio.logging.TimelinePoint
import com.hj8mec.radio.logging.SessionEvent
import com.hj8mec.radio.logging.SessionLogger
import com.hj8mec.radio.satellite.ManualTleFallbacks
import com.hj8mec.radio.satellite.DopplerAim
import com.hj8mec.radio.satellite.DopplerPredictor
import com.hj8mec.radio.satellite.PassPredictor
import com.hj8mec.radio.satellite.PassWindow
import com.hj8mec.radio.satellite.SatelliteTracker
import com.hj8mec.radio.satellite.TleRepository
import com.hj8mec.radio.satellite.model.SatelliteTrack
import com.hj8mec.radio.satellite.model.TleRecord
import com.hj8mec.radio.sensors.GeoFix
import com.hj8mec.radio.sensors.LiveAudioPlayer
import com.hj8mec.radio.sensors.UsbSdrManager
import com.hj8mec.radio.sensors.WavRecorder
import com.hj8mec.radio.sensors.demod.AnalogDemodulator
import com.hj8mec.radio.sensors.demod.ChannelBandwidth
import com.hj8mec.radio.sensors.rtlsdr.RtlSdrDevice
import com.hj8mec.radio.sensors.sstv.Doppler
import com.hj8mec.radio.ui.components.SatRadarPanel
import androidx.compose.ui.unit.sp
import com.hj8mec.radio.ui.components.ConsoleChip
import com.hj8mec.radio.ui.components.ScreenHeader
import com.hj8mec.radio.ui.components.Segmented
import com.hj8mec.radio.ui.components.KeyValueRow
import com.hj8mec.radio.ui.components.MutedNote
import com.hj8mec.radio.ui.components.Panel
import com.hj8mec.radio.ui.components.SectionLabel
import com.hj8mec.radio.ui.components.StatusPill
import com.hj8mec.radio.ui.theme.Warning
import com.hj8mec.radio.ui.theme.Danger
import com.hj8mec.radio.ui.theme.Heading
import com.hj8mec.radio.ui.theme.Accent
import com.hj8mec.radio.ui.theme.AccentContainer
import com.hj8mec.radio.ui.theme.CardBg
import com.hj8mec.radio.ui.theme.Info
import com.hj8mec.radio.ui.theme.Violet
import com.hj8mec.radio.ui.theme.AppBg
import com.hj8mec.radio.ui.theme.TextMuted
import com.hj8mec.radio.viewmodel.TrackerUiState
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

// 960 kS/s ÷ 20 = exactly 48 kHz audio, so the WAV is
// 48 kHz mono with no resampling.
private const val AUTO_SDR_RATE = 960_000

/**
 * Offset tuning: the dongle is tuned this far BELOW the
 * wanted signal, so the RTL2832/R828D DC spike and LO
 * leakage sit outside the channel instead of on top of
 * it (SatHunter uses 0.2 x sample rate).
 */
private const val AUTO_LO_OFFSET_HZ = 192_000.0
private const val AUTO_AUDIO_RATE = 48_000
/**
 * Only passes whose peak elevation reaches this are
 * listed and recorded.
 */
private const val MIN_PASS_ELEVATION_DEG = 35.0
private const val AUTO_START_ELEVATION_DEG = 3.0
private const val AUTO_STOP_ELEVATION_DEG = 0.0

private fun kindName(kind: SignalKind): String =
  when (kind) {
  SignalKind.CW -> "CW"
  SignalKind.TELEMETRY -> "Datos"
  SignalKind.MUSIC -> "Música"
  SignalKind.SSTV -> "SSTV"
  SignalKind.SSB -> "SSB"
  SignalKind.FM -> "Voz FM"
}
```

### AutoSatScreen.kt, parte 2 de 14

```kotlin
private fun kindColor(kind: SignalKind): Color =
  when (kind) {
  SignalKind.CW -> Warning
  SignalKind.TELEMETRY -> Info
  SignalKind.MUSIC -> Violet
  SignalKind.SSTV -> Accent
  SignalKind.SSB -> Heading
  SignalKind.FM -> Color(0xFF64B5F6)
}

private fun statusColor(status: SignalStatus): Color =
  when (status) {
  SignalStatus.ACTIVE -> Accent
  SignalStatus.RECENT -> Info
  SignalStatus.SPORADIC -> Warning
  SignalStatus.LISTED -> TextMuted
  SignalStatus.UNCERTAIN -> TextMuted
}

private const val MIN_FREE_TO_START_BYTES =
  300L * 1024 * 1024
private const val MIN_FREE_TO_CONTINUE_BYTES =
  150L * 1024 * 1024

private fun autoAudioDir(
  context: android.content.Context
) = PassStore.rootDir(context)

private fun appVersionName(
  context: android.content.Context
): String =
  runCatching {
    context.packageManager.getPackageInfo(
      context.packageName, 0
    ).versionName
  }.getOrNull()
    ?: "?"

/**
 * How far the strongest thing near the channel (+-15
 * kHz, last second) rises over the noise floor. A
 * composable of its own so that only this line is
 * redrawn with every waterfall row.
 */
@Composable
private fun ChannelExcessLine(
  state: com.hj8mec.radio.ui.components.WaterfallState,
  channelAt: Float
) {
  state.version // redraw with every row
  val excess =
    com.hj8mec.radio.sensors.WaterfallScale.dbOverFloor(
    state.peakBetween(
      channelAt - 15_000f / AUTO_SDR_RATE,
      channelAt + 15_000f / AUTO_SDR_RATE
    )
  )
  Text(
    if (
      excess >= 7.0
    )
      "▲ En tu canal algo sobresale +%.0f dB del " +
        "ruido (puede ser el satélite o una " +
        "interferencia)"
      .format(Locale.US, excess)
    else
      "· en tu canal no sobresale nada del ruido " +
        "(señales muy débiles pueden no verse aquí)",
    color = if (
      excess >= 7.0
    ) Accent else TextMuted, style = MaterialTheme
      .typography.labelSmall, fontWeight =
        FontWeight.Bold
  )
}

/**
 * Hands-off reception of the "special satellites"
 * catalogue (CW beacons, telemetry, music, SSTV). Pick
 * a satellite — or let AUTO pick whichever one is
 * overhead — and the app tracks it, waits for the pass,
 * powers the SDR on with the right demodulator for that
 * signal type, follows the Doppler shift, records the
 * audio, and shuts down when the satellite sets.
 */
@OptIn(
  androidx.compose.foundation.layout
    .ExperimentalLayoutApi::class
)
@Composable
fun AutoSatScreen(
  uiState: TrackerUiState,
  onOpenSstv: (noradId: Int?, freqMHz: Double) -> Unit,
  active: Boolean = true,
  openSatelliteId: String? = null,
  onSatelliteOpened: () -> Unit = {},
  onActiveChange: (Boolean) -> Unit = {}
) {
  val context = LocalContext.current
  val usbSdrManager =
    remember { UsbSdrManager(context) }
  val sessionLogger =
    remember { SessionLogger(context) }

  var selected by remember {
    mutableStateOf(
      SpecialSatelliteData.satellites.first()
    )
  }
  var signalIndex by remember { mutableStateOf(0) }
  var filter by remember {
    mutableStateOf<SignalKind?>(null)
  }
  var onlyActive by remember { mutableStateOf(false) }

  var tles by remember {
    mutableStateOf(mapOf<Int, TleRecord>())
  }
  var tleLoading by remember { mutableStateOf(true) }
  var tleOffline by remember { mutableStateOf(false) }
  var tracks by remember {
    mutableStateOf(mapOf<Int, SatelliteTrack>())
  }
  var nextAos by remember {
    mutableStateOf(mapOf<Int, Date?>())
  }
  var plan by remember {
    mutableStateOf(mapOf<Int, List<PassWindow>>())
  }
  var planReady by remember { mutableStateOf(false) }
  var onlyGood by remember { mutableStateOf(false) }
  var detailOpen by remember { mutableStateOf(false) }
  var showRecorded by remember { mutableStateOf(false) }
```

### AutoSatScreen.kt, parte 3 de 14

```kotlin
  var autoMode by remember { mutableStateOf(false) }
  var autoPick by remember { mutableStateOf(true) }
  var recordPass by remember { mutableStateOf(true) }
  var autoStarted by remember { mutableStateOf(false) }
  var autoRetryAt by remember { mutableStateOf(0L) }

  var sdrDevice by remember {
    mutableStateOf<RtlSdrDevice?>(null)
  }
  var isRunning by remember { mutableStateOf(false) }
  var sdrError by remember {
    mutableStateOf<String?>(null)
  }
  var demod by remember {
    mutableStateOf<AnalogDemodulator?>(null)
  }
  var player by remember {
    mutableStateOf<LiveAudioPlayer?>(null)
  }
  var pass by remember {
    mutableStateOf<PassSession?>(null)
  }
  val engineRef = remember {
    arrayOfNulls<com.hj8mec.radio.sensors
      .SdrStreamEngine>(1)
  }
  var droppedBlocks by remember { mutableStateOf(0L) }
  var frameCount by remember { mutableStateOf(0) }
  var lastFrameText by remember { mutableStateOf("") }
  var ssdvPackets by remember { mutableStateOf(0) }
  var ssdvPictures by remember { mutableStateOf(0) }
  val refreshLater =
    remember { arrayOfNulls<() -> Unit>(1) }
  val waterfallState = com.hj8mec.radio.ui.components
    .rememberWaterfallState()
  val specRef = remember { arrayOfNulls<FloatArray>(1) }
  val fineState = com.hj8mec.radio.ui.components
    .rememberWaterfallState()
  val lastSpecMs = remember { LongArray(1) }
  var lastPointMs by remember { mutableStateOf(0L) }
  val scope = rememberCoroutineScope()
  val prefs = remember {
    context.getSharedPreferences(
      "hj8mec_pass",
      android.content.Context.MODE_PRIVATE
    )
  }
  // The last GPS fix is remembered, so radar and
  // tracking still work when the phone has no fix right
  // now.
  val savedFix = remember {
    runCatching {
      val p = (
        prefs.getString("last_fix", null) ?: ""
      ).split(",")
      GeoFix(
        p[0].toDouble(),
        p[1].toDouble(),
        p[2].toDouble(),
        -1f
      )
    }.getOrNull()
  }
  val effFix: GeoFix? = uiState.geoFix ?: savedFix
  val fixIsSaved =
    uiState.geoFix == null && savedFix != null
  val fixKeyLat =
    effFix?.let { Math.round(it.latDeg * 50) }
  val fixKeyLon =
    effFix?.let { Math.round(it.lonDeg * 50) }
  LaunchedEffect(fixKeyLat, fixKeyLon) {
    uiState.geoFix?.let {
      prefs.edit()
        .putString(
          "last_fix",
          "${it.latDeg},${it.lonDeg},${it.altMeters}"
        )
        .apply()
    }
  }
  var callsign by remember {
    mutableStateOf(
      prefs.getString("callsign", "") ?: ""
    )
  }
  var antennaText by remember {
    mutableStateOf(prefs.getString("antenna", "") ?: "")
  }
  var recordIq by remember {
    mutableStateOf(prefs.getBoolean("record_iq", false))
  }
  var editingPass by remember {
    mutableStateOf<PassStore.Entry?>(null)
  }
  var deletingPass by remember {
    mutableStateOf<PassStore.Entry?>(null)
  }
  var audioOn by remember { mutableStateOf(true) }
  var dopplerOn by remember { mutableStateOf(true) }
  var manualOffsetHz by remember {
    mutableFloatStateOf(0f)
  }
  // Dongle clock error (ppm). A few ppm is 1-2 kHz on
  // 70 cm; positive = signals appear above where they
  // should.
  var sdrPpm by remember {
    mutableFloatStateOf(prefs.getFloat("sdr_ppm", 0f))
  }
  // ADC health, refreshed about once a second from the
  // raw I/Q bytes: share of samples stuck at 0/255 and
  // level.
  var adcClipPct by remember { mutableFloatStateOf(0f) }
  var adcRmsDbfs by remember {
    mutableFloatStateOf(-90f)
  }
  // count, clipped, sum of squares, last update ms
  val adcAcc = remember { DoubleArray(4) }
  fun corrKey(
    sat: SpecialSatellite, sig: SpecialSignal
  ) = "freqcorr_${sat.id}_${sig.kind.name}"
  var gainIndex by remember {
    mutableStateOf(
      RtlSdrDevice.GAIN_VALUES_TENTH_DB.size - 1
    )
  }
  var squelchLevel by remember {
    mutableFloatStateOf(0f)
  }
  var signalDb by remember { mutableFloatStateOf(-90f) }
  var showAdvanced by remember { mutableStateOf(false) }
  var passes by remember {
    mutableStateOf<List<PassStore.Entry>>(emptyList())
  }
```

### AutoSatScreen.kt, parte 4 de 14

```kotlin
  val signal: SpecialSignal = selected.signals[
    signalIndex.coerceIn(0, selected.signals.lastIndex)
  ]
  val selectedTrack: SatelliteTrack? =
    selected.noradId?.let { tracks[it] }
  val dopplerHz: Double = selectedTrack
    ?.let {
      Doppler.shiftHz(
        signal.freqMHz * 1_000_000.0, it.rangeRateKmSec
      )
    }
      ?: 0.0

  fun liveSignal(): SpecialSignal = selected.signals[
    signalIndex.coerceIn(0, selected.signals.lastIndex)
  ]
  fun liveTrack(): SatelliteTrack? =
    selected.noradId?.let { tracks[it] }
  // The tuner's Doppler does not use the 2 s look-angle
  // refresh of the screen: it propagates the orbit
  // itself every 100 ms (shift now and its slope), and
  // the mixer interpolates sample by sample between
  // those. The full-precision station position is used
  // only here; reports carry a four-character locator.
  val liveFix = androidx.compose.runtime
    .rememberUpdatedState(effFix)
  val dopplerRef = remember {
    java.util.concurrent.atomic
      .AtomicReference<DopplerAim?>(null)
  }
  val predictorRef = remember {
    arrayOfNulls<Pair<String, DopplerPredictor>>(1)
  }
  // checked at (ms) -> phone minus network time
  val clockRef =
    remember { arrayOfNulls<Pair<Long, Long?>>(1) }
  fun clockErrorMs(): Long? {
    val now = System.currentTimeMillis()
    clockRef[0]?.let {
      if (now - it.first in 0..30_000) return it.second
    }
    val error =
      if (android.os.Build.VERSION.SDK_INT >= 33) {
      runCatching {
        System
          .currentTimeMillis() - android.os.SystemClock
          .currentNetworkTimeClock().millis()
      }.getOrNull()
    } else null
    clockRef[0] = now to error
    return error
  }
  /**
   * Main thread only (the orbit propagator is not
   * thread safe); other threads read [dopplerRef].
   */
  fun updateDoppler() {
    val s = liveSignal()
    val tle = selected.noradId?.let { tles[it] }
    val fix = liveFix.value
    if (tle == null || fix == null) {
      dopplerRef.set(null)
      return
    }
    val key =
      "${tle.line1}|${tle.line2}|${fix.latDeg}," +
        "${fix.lonDeg},${fix.altMeters}"
    val aim = runCatching {
      val predictor = predictorRef[0]?.takeIf {
        it.first == key
      }?.second
        ?: DopplerPredictor(
          tle, fix.latDeg, fix.lonDeg, fix.altMeters
        ).also { predictorRef[0] = key to it }
      predictor.aim(
        s.freqMHz * 1_000_000.0,
        System.currentTimeMillis() - (
          clockErrorMs() ?: 0L
        )
      )
    }.getOrNull()
    dopplerRef.set(aim)
  }
  /**
   * With a radio profile the channel is centred on the
   * signal itself; otherwise it sits a CW pitch below
   * it.
   */
  fun channelPitchHz(s: SpecialSignal): Double = if (
    selected.profileFor(s) != null
  ) 0.0 else s.profile.bfoOffsetHz
  fun liveTuneOffset(): Double {
    val s = liveSignal()
    return (
      if (dopplerOn) dopplerRef.get()?.shiftHz
        ?: 0.0 else 0.0
    ) + channelPitchHz(
      s
    ) + manualOffsetHz + sdrPpm * s
      .freqMHz - AUTO_LO_OFFSET_HZ
  }
  fun liveDopplerRate(): Double =
    if (dopplerOn) dopplerRef.get()?.rateHzPerSec
    ?: 0.0 else 0.0

  /**
   * The pass of [noradId] in progress right now, if it
   * is one that reaches the minimum peak elevation.
   */
  fun goodPassNow(noradId: Int?): PassWindow? {
    if (noradId == null) return null
    val now = System.currentTimeMillis()
    return plan[noradId]?.firstOrNull {
      it.maxElevationDeg >= MIN_PASS_ELEVATION_DEG &&
        now >= it.aos.time && now <= it.los.time
    }
  }
  fun upcomingGood(noradId: Int?): PassWindow? {
    if (noradId == null) return null
    val now = System.currentTimeMillis()
    return plan[noradId]?.firstOrNull {
      it.maxElevationDeg >= MIN_PASS_ELEVATION_DEG &&
        it.los.time > now
    }
  }

  fun refreshPasses() {
    scope.launch {
      passes = withContext(Dispatchers.IO) {
        PassStore.list(context)
      }
    }
  }
  refreshLater[0] = { refreshPasses() }
```

### AutoSatScreen.kt, parte 5 de 14

```kotlin
  val reviewing by com.hj8mec.radio.logging.PassAnalyzer
    .progress.collectAsState()
  LaunchedEffect(reviewing.keys) {
    refreshLater[0]?.invoke()
  }
  var sharingPass by remember {
    mutableStateOf<PassStore.Entry?>(null)
  }

  /**
   * Writes the pass files and then, when it applies,
   * looks at the recorded I/Q again in the background.
   */
  fun finishPass(
    s: PassSession,
    points: List<com.hj8mec.radio.logging
      .TimelinePoint>,
    end: Long
  ) {
    s.writeMetadata(points, end)
    if (
      com.hj8mec.radio.logging.PassAnalyzer.canAnalyze(
        s.info
      )
    ) com.hj8mec.radio.logging.PassAnalyzer.enqueue(
      s.dir
    )
  }

  fun closeRecorder() {
    val s = pass ?: return
    pass = null
    demod?.captureRaw = false
    demod?.captureBaseband = false
    s.cwText = demod?.cwText ?: ""
    val points = s.closeStreams()
    val end = System.currentTimeMillis()
    sessionLogger.log(
      SessionEvent(
        type = "fin_grabacion_auto",
        fileName = s.info.passId
      )
    )
    scope.launch {
      withContext(Dispatchers.IO) {
        runCatching { finishPass(s, points, end) }
      }
      refreshPasses()
    }
  }

  fun openRecorder() {
    if (pass != null) return
    val root = autoAudioDir(context).apply { mkdirs() }
    if (root.usableSpace < MIN_FREE_TO_START_BYTES) {
      sdrError =
        "Poco espacio libre (" +
          "${root.usableSpace / 1_048_576} MB): no " +
          "se grabará el paso. Libera espacio."
      recordPass = false
      return
    }
    val sig = liveSignal()
    val now = System.currentTimeMillis()
    val safeId =
      selected.id.replace(Regex("[^A-Za-z0-9-]"), "")
    val passId =
      "${PassFormat.passIdStamp(now)}_${safeId}_" +
        "${sig.kind.name}"
    val dir = File(root, passId).apply { mkdirs() }
    val fix = effFix
    val tle = selected.noradId?.let { tles[it] }
    val info = PassInfo(
      passId = passId, satelliteId =
        selected.id, satelliteName = selected.name,
      noradId =
        selected.noradId, origin = selected.origin,
      signals = selected.signals.map {
        PassSignalInfo(
          it.kind.name, it.format, it.detail
        )
      },
      captured = PassSignalInfo(
        sig.kind.name, sig.format, sig.detail
      ),
      // The 6k/8k/12k chips are the channel width only
      // in FM and AM (in CW they select the listening
      // filter).
      freqMHz = sig.freqMHz, receiveMode =
        sig.profile.demod.label + (demod?.takeIf {
        selected.profileFor(sig) == null &&
          (
            it.mode == com.hj8mec.radio.sensors.demod
              .DemodMode.NFM ||
              it.mode == com.hj8mec.radio.sensors.demod
                .DemodMode.AM
          )
      }?.bandwidth?.let { " " + it.label } ?: ""),
      gainDb = RtlSdrDevice.GAIN_VALUES_TENTH_DB[
        gainIndex
      ] / 10.0, squelch = squelchLevel,
      dopplerCorrection = dopplerOn, manualOffsetHz =
        manualOffsetHz.toDouble(),
      callsign = callsign
        .ifBlank { "N0CALL" }, antenna = antennaText
        .ifBlank { sig.antenna },
      // Privacy: only the four-character grid square
      // goes into the pass files.
      locator = fix?.let {
        PassFormat.coarseLocator(it.latDeg, it.lonDeg)
      },
      tleName = tle?.name, tleLine1 =
        tle?.line1, tleLine2 = tle?.line2,
      appVersion = appVersionName(context),
      sdrSampleRateHz = AUTO_SDR_RATE, audioRateHz =
        AUTO_AUDIO_RATE, iqRecorded = recordIq,
      channelBandwidthHz =
        demod?.channelCutoffHz ?: 0.0,
      sdrPpm = sdrPpm.toDouble(),
      profileLabel =
        selected.profileFor(sig)?.label ?: "",
      // 0.0 - 0.0 stays +0.0 (a plain minus wrote "-0")
      basebandCarrierHz = 0.0 - channelPitchHz(sig),
      iqGain =
        com.hj8mec.radio.sensors.demod.BASEBAND_GAIN,
      decoderBaud = demod?.decoderBaud ?: 0,
      noDecoderFor = if (
        sig.kind == SignalKind.TELEMETRY &&
          (demod?.decoderBaud ?: 0) == 0
      ) sig.format else "",
      iqFlatHz = demod?.iqFlatHz ?: 0.0,
      dongleCentreHz = (sig.freqMHz * 1_000_000)
        .toLong() + AUTO_LO_OFFSET_HZ.toLong(),
      clockErrorMs = clockErrorMs()
    )
    val session = runCatching {
      PassSession(dir, info, now)
    }.getOrNull()
    if (session == null) {
      sdrError = "No se pudo crear la carpeta del paso"
      return
    }
    pass = session
    lastPointMs = 0L
    demod?.captureRaw = true
    demod?.captureBaseband = true
    sessionLogger.log(
      SessionEvent(
        type = "inicio_grabacion_auto",
        fileName = passId,
        freqMHz = sig.freqMHz,
        note = selected.name
      )
    )
  }
```

### AutoSatScreen.kt, parte 6 de 14

```kotlin
  fun stopSdr() {
    isRunning = false
    autoStarted = false
    engineRef[0]?.stop()
    engineRef[0] = null
    com.hj8mec.radio.logging.PassAnalyzer.receiverBusy =
      false
    closeRecorder()
    sdrDevice?.close()
    sdrDevice = null
    player?.release()
    player = null
    demod = null
    sessionLogger.log(
      SessionEvent(
        type = "fin_recepcion_auto",
        freqMHz = liveSignal().freqMHz,
        note = selected.name
      )
    )
  }

  /**
   * Runs on the DSP thread for every block: meter,
   * recording, timeline. Audio is played by the audio
   * thread.
   */
  fun handleBlock(
    bytes: ByteArray,
    pcm: ShortArray,
    d: AnalogDemodulator,
    arrivalNanos: Long
  ) {
    signalDb = d.signalDb
    val tNow = System.currentTimeMillis()
    if (tNow - lastSpecMs[0] >= 100) {
      lastSpecMs[0] = tNow
      specRef[
        0
      ] = com.hj8mec.radio.sensors.RfScopeEngine
        .spectrum(bytes, fftSize = 1024, maxFrames = 16)
    }
    // ADC health: 8-bit samples stuck at 0 or 255 mean
    // the front end is overloaded (too much gain or a
    // strong out-of-band signal) and every
    // intermodulation product lands in the channel.
    var clipped = 0
    run {
      var sq = 0.0
      for (b in bytes) {
        val v = b.toInt() and 0xFF
        if (v == 0 || v == 255) clipped++
        val x = v - 127.5
        sq += x * x
      }
      adcAcc[0] = adcAcc[0] + bytes.size.toDouble();
      adcAcc[1] = adcAcc[1] + clipped.toDouble();
      adcAcc[2] = adcAcc[2] + sq
      if (tNow - adcAcc[3] >= 1000) {
        if (adcAcc[0] > 0) {
          adcClipPct =
            (100.0 * adcAcc[1] / adcAcc[0]).toFloat()
          adcRmsDbfs = (
            20.0 * Math.log10(
              Math.sqrt(
                adcAcc[2] / adcAcc[0]
              ) / 127.5 + 1e-9
            )
          ).toFloat()
        }
        adcAcc[0] = 0.0; adcAcc[1] = 0.0;
        adcAcc[2] = 0.0; adcAcc[3] = tNow.toDouble()
      }
    }
    val s = pass ?: return
    if (d.baseband != null) s.stampBlock(
      bytes.size / 2,
      arrivalNanos,
      System.currentTimeMillis(),
      System.nanoTime(),
      d.channelDelaySec
    )
    engineRef[0]?.let {
      s.countSdrBlock(
        bytes.size,
        clipped,
        it.receivedBlocks,
        it.droppedBlocks,
        arrivalNanos
      )
    }
    val raw = d.rawAudio ?: ShortArray(0)
    s.writeAudio(raw, pcm)
    d.baseband?.let { s.writeBaseband(it) }
    s.writeIq(bytes)
    val now = System.currentTimeMillis()
    if (now - lastPointMs >= 1000) {
      lastPointMs = now
      val tr = liveTrack()
      val sg = liveSignal()
      s.addPoint(
        TimelinePoint(
          utcMs = now,
          elevationDeg = tr?.elevationDeg, azimuthDeg =
            tr?.azimuthDeg, rangeKm = tr?.rangeKm,
          dopplerHz = dopplerRef.get()?.shiftHz
            ?: tr?.let {
              Doppler.shiftHz(
                sg.freqMHz * 1_000_000.0,
                it.rangeRateKmSec
              )
            },
          levelDbfs = d.signalDb,
          appliedDopplerHz = if (
            dopplerOn
          ) dopplerRef.get()?.shiftHz else null,
          offsetHz = manualOffsetHz.toDouble(),
          gainDb = RtlSdrDevice.GAIN_VALUES_TENTH_DB[
            gainIndex
          ] / 10.0,
          droppedBlocks = s.droppedSinceStart,
          cwLocked = if (
            d.mode == com.hj8mec.radio.sensors.demod
              .DemodMode.CW
          ) d.cwLocked else null,
          cwResidualHz = if (
            d.mode == com.hj8mec.radio.sensors.demod
              .DemodMode.CW
          ) d.cwOffsetHz else null,
          cwSnrDb = if (
            d.mode == com.hj8mec.radio.sensors.demod
              .DemodMode.CW
          ) d.cwSnrDb else null,
          cwWeakCandidateHz = if (
            d.mode == com.hj8mec.radio.sensors.demod
              .DemodMode.CW &&
              d.cwWeakLocked
          ) d.cwWeakOffsetHz else null,
          cwWeakCn0Db = if (
            d.mode == com.hj8mec.radio.sensors.demod
              .DemodMode.CW &&
              d.cwWeakLocked
          ) d.cwIntegratedCn0Db else null,
          cwAssisted = if (
            d.mode == com.hj8mec.radio.sensors.demod
              .DemodMode.CW
          ) d.cwAssisted else null,
          cwCarrierHz = if (
            d.mode == com.hj8mec.radio.sensors.demod
              .DemodMode.CW
          ) d.cwOffsetHz?.plus(700.0) else null,
          adcClipPct = adcClipPct.toDouble(),
          adcRmsDbfs = adcRmsDbfs.toDouble()
        )
      )
      if (
        s.dir.usableSpace < MIN_FREE_TO_CONTINUE_BYTES
      ) {
        sdrError =
          "Espacio casi agotado: grabación del " +
            "paso detenida (se conserva lo grabado)."
        recordPass = false
      }
    }
  }
```

### AutoSatScreen.kt, parte 7 de 14

```kotlin
  /** DSP thread: a 9k6 packet passed its CRC. */
  fun handleFrame(frame: ByteArray) {
    val text = com.hj8mec.radio.sensors.demod
      .Gmsk9k6Decoder.describe(frame)
    // A packet counts only when the CRC is right AND
    // the content makes sense (a 16-bit CRC can pass by
    // chance).
    val coherent = com.hj8mec.radio.sensors.demod
      .Gmsk9k6Decoder.isCoherent(frame)
    val hex =
      frame.joinToString("") { "%02x".format(it) }
    if (coherent) {
      pass?.notePacket(hex)
      frameCount += 1
      lastFrameText = text
    }
    pass?.writeFrame(
      System.currentTimeMillis(), text, hex, coherent
    )
    pass?.let { ps ->
      val got = ps.feedSsdv(frame)
      if (got > 0) {
        ssdvPackets = ps.ssdvPackets
        ssdvPictures = ps.ssdvImages
      }
    }
    sessionLogger.log(
      SessionEvent(
        type = "trama_9k6",
        freqMHz = liveSignal().freqMHz,
        note = text
      )
    )
  }

  fun startSdr(byAuto: Boolean): Boolean {
    sdrError = null
    val signal = liveSignal()
    val dev = usbSdrManager.openRtlSdr()
    if (dev == null) {
      sdrError =
        "No se pudo abrir el SDR (¿dongle " +
          "conectado y permiso concedido?)"
      autoRetryAt = System.currentTimeMillis() + 30_000
      return false
    }
    if (!dev.open()) {
      sdrError =
        "El dispositivo no respondió como " +
          "RTL2832U/R828D"
      dev.close()
      autoRetryAt = System.currentTimeMillis() + 30_000
      return false
    }
    dev.setSampleRate(AUTO_SDR_RATE)
    val tuned = dev.setCenterFrequency(
      (signal.freqMHz * 1_000_000)
        .toLong() + AUTO_LO_OFFSET_HZ.toLong()
    )
    if (
      !tuned || !dev.pllLocked
    ) sdrError =
      "Aviso: el sintonizador no confirmó el " +
        "enganche del PLL en esta frecuencia; la " +
        "recepción puede ser débil."
    dev.setAgcMode(false)
    dev.setGain(
      true, RtlSdrDevice.GAIN_VALUES_TENTH_DB[gainIndex]
    )
    sdrDevice = dev
    val dataLike =
      signal.kind == SignalKind.TELEMETRY ||
      signal.kind == SignalKind.MUSIC
    frameCount = 0
    ssdvPackets = 0
    ssdvPictures = 0
    lastFrameText = ""
    // Data signals: wide channel for 9k6 GMSK, and a
    // deviation scale that leaves headroom (the old 10
    // kHz scale clipped 11% of the noise, hiding every
    // burst in the raw audio).
    val radio = selected.profileFor(signal)
    val prefilterHz = radio?.decoderPrefilterHz ?: 0.0
    demod = AnalogDemodulator(
      sampleRateHz =
        AUTO_SDR_RATE, audioRateHz =
          AUTO_AUDIO_RATE, fmDeviationHz =
            if (dataLike) 24_000.0 else 10_000.0,
      iqCutoffHz = radio?.iqCutoffHz ?: 0.0,
      cwShiftHz = if (
        radio != null &&
          signal.profile.demod == com.hj8mec.radio
            .sensors.demod.DemodMode.CW
      ) -signal.profile.bfoOffsetHz else 0.0
    ).apply {
      setMode(signal.profile.demod)
      setBandwidth(
        if (
          dataLike
        ) ChannelBandwidth.WIDE else ChannelBandwidth
          .NORMAL
      )
      // The packet decoder only runs where it can work
      // (FSK/GFSK/GMSK 2k4, 4k8, 9k6): running it on
      // AFSK or BPSK and reporting "0 packets" would
      // say something that was never tried.
      val sameFreqBaud = selected.signals.firstOrNull {
        it.kind == SignalKind.TELEMETRY &&
          kotlin.math.abs(
            it.freqMHz - signal.freqMHz
          ) < 0.002
      }?.fskDecoderBaud
      if (
        dataLike &&
          signal.profile.demod == com.hj8mec.radio
            .sensors.demod.DemodMode.NFM
      ) {
        // Music beacons share the telemetry signal's
        // rate; between tunes they send 9k6 when
        // nothing else is listed.
        val rate = if (
          signal.kind == SignalKind.TELEMETRY
        ) signal.fskDecoderBaud else sameFreqBaud
          ?: signal.fskDecoderBaud ?: 9_600
        if (rate != null) enableFrameDecoder(
          rate, prefilterHz
        ) { handleFrame(it) }
      }
      // KOSTKA-style satellites send CW and 9k6 GFSK
      // telemetry on the same carrier: decode both from
      // one channel.
      if (
        signal.profile.demod == com.hj8mec.radio.sensors
          .demod.DemodMode.CW &&
          sameFreqBaud != null
      ) enableFrameDecoder(sameFreqBaud, prefilterHz) {
        handleFrame(it)
      }
      updateDoppler()
      setTuneOffset(liveTuneOffset(), liveDopplerRate())
      squelch = squelchLevel
    }
    player = LiveAudioPlayer(AUTO_AUDIO_RATE)
    waterfallState.clear()
    fineState.clear()
    specRef[0] = null
    autoStarted = byAuto
    com.hj8mec.radio.logging.PassAnalyzer.receiverBusy =
      true
    isRunning = true
    droppedBlocks = 0L
    engineRef[0] =
      com.hj8mec.radio.sensors.SdrStreamEngine(
      device = dev, demod = demod!!, player = player,
      audioEnabled = { audioOn },
      onBlock = { bytes, pcm, d, arrived ->
        handleBlock(bytes, pcm, d, arrived)
      }
    ).also { it.start() }
    if (recordPass) openRecorder()
    sessionLogger.log(
      SessionEvent(
        type = "inicio_recepcion_auto", freqMHz =
          signal.freqMHz,
        mode = signal.profile.demod.label, note =
          selected.name,
        gainDb = RtlSdrDevice.GAIN_VALUES_TENTH_DB[
          gainIndex
        ] / 10.0
      )
    )
    return true
  }
```

### AutoSatScreen.kt, parte 8 de 14

```kotlin
  fun select(
    sat: SpecialSatellite, kind: SignalKind? = filter
  ) {
    if (isRunning) return
    selected = sat
    val idx = if (
      kind != null
    ) sat.signals.indexOfFirst {
      it.kind == kind
    } else 0
    signalIndex = if (idx >= 0) idx else 0
    val chosen = sat.signals[
      signalIndex.coerceIn(0, sat.signals.lastIndex)
    ]
    manualOffsetHz = prefs.getFloat(
      corrKey(sat, chosen), chosen.defaultOffsetHz
    )
  }

  /**
   * Pick another signal of the same satellite; if the
   * SDR is running it is retuned by restarting it.
   */
  fun chooseSignal(i: Int) {
    if (i == signalIndex) return
    val wasRunning = isRunning
    val byAuto = autoStarted
    if (wasRunning) stopSdr()
    signalIndex = i
    val chosen = selected.signals[
      i.coerceIn(0, selected.signals.lastIndex)
    ]
    manualOffsetHz = prefs.getFloat(
      corrKey(selected, chosen), chosen.defaultOffsetHz
    )
    if (wasRunning) startSdr(byAuto)
  }

  fun openSat(sat: SpecialSatellite) {
    showRecorded = false
    if (isRunning && sat.id != selected.id) {
      sdrError =
        "Hay una recepción en curso con " +
          "${selected.name}. Deténla (en su " +
          "pantalla) para cambiar de satélite."
      return
    }
    select(sat)
    detailOpen = true
  }

  androidx.activity.compose.BackHandler(
    enabled = active && detailOpen
  ) { detailOpen = false }

  val busy = isRunning || autoMode
  LaunchedEffect(busy) { onActiveChange(busy) }

  LaunchedEffect(openSatelliteId) {
    val id = openSatelliteId ?: return@LaunchedEffect
    SpecialSatelliteData.satellites
      .firstOrNull { it.id == id }?.let { openSat(it) }
    onSatelliteOpened()
  }

  LaunchedEffect(Unit) { refreshPasses() }

  LaunchedEffect(Unit) {
    val repo = TleRepository(context)
    fun build(
      list: List<TleRecord>
    ): Map<Int, TleRecord> {
      val map =
        list.associateBy { it.noradId }.toMutableMap()
      ManualTleFallbacks.byNoradId.forEach {
        (id, tle) ->
        if (id !in map) map[id] = tle
      }
      return map
    }
    // Saved copies first, so the radar is there at once
    // even with no internet.
    val cached = withContext(Dispatchers.IO) {
      repo.readSpecialCache()
    }
    if (cached.isNotEmpty()) {
      tles = build(cached); tleLoading = false
    }
    while (true) {
      val fetched = runCatching {
        repo.fetchByCatalogIds(
          SpecialSatelliteData.trackableIds
        )
      }.getOrDefault(emptyList())
      tles = build(fetched)
      tleLoading = false
      tleOffline = repo.lastFreshCount == 0
      // Refresh every 6 h normally; retry every minute
      // while offline.
      kotlinx.coroutines.delay(
        if (tleOffline) 60_000L else 6 * 3_600_000L
      )
    }
  }

  LaunchedEffect(tles, fixKeyLat, fixKeyLon) {
    val fix = effFix
    if (
      fix == null || tles.isEmpty()
    ) return@LaunchedEffect
    val tracker = SatelliteTracker()
    val list = tles.values.toList()
    while (true) {
      tracks = tracker
        .track(
          list, fix.latDeg, fix.lonDeg, fix.altMeters
        )
        .associateBy { it.tle.noradId }
      kotlinx.coroutines.delay(2000)
    }
  }

  LaunchedEffect(tles, fixKeyLat, fixKeyLon) {
    val fix = effFix
    if (
      fix == null || tles.isEmpty()
    ) return@LaunchedEffect
    while (true) {
      val computed =
        mutableMapOf<Int, List<PassWindow>>()
      for ((id, tle) in tles) {
        computed[id] = PassPredictor.passes(
          tle, fix.latDeg, fix.lonDeg, fix.altMeters
        )
          .filter {
            it.maxElevationDeg >= MIN_PASS_ELEVATION_DEG
          }
      }
      plan = computed
      planReady = true
      kotlinx.coroutines.delay(600_000)
    }
  }
```

### AutoSatScreen.kt, parte 9 de 14

```kotlin
  // Next qualifying rise per satellite (null while a
  // qualifying pass is under way).
  LaunchedEffect(plan) {
    while (true) {
      val now = System.currentTimeMillis()
      nextAos = plan.mapValues { (_, list) ->
        list.firstOrNull { it.aos.time > now }?.aos
      }
      kotlinx.coroutines.delay(15_000)
    }
  }

  // Follow the Doppler shift (and any manual fine tune)
  // while receiving.
  LaunchedEffect(isRunning) {
    while (isRunning) {
      updateDoppler()
      demod?.setTuneOffset(
        liveTuneOffset(), liveDopplerRate()
      )
      // A stationary ground carrier drifts through the
      // corrected channel at -dD/dt; tell the CW
      // tracker.
      demod?.stationarySlopeHzS = -liveDopplerRate()
      kotlinx.coroutines.delay(100)
    }
  }
  LaunchedEffect(squelchLevel) {
    demod?.squelch = squelchLevel
  }
  LaunchedEffect(gainIndex) {
    sdrDevice?.setGain(
      true, RtlSdrDevice.GAIN_VALUES_TENTH_DB[gainIndex]
    )
  }
  LaunchedEffect(recordPass, isRunning) {
    if (!isRunning) return@LaunchedEffect
    if (recordPass) openRecorder() else closeRecorder()
  }

  // The automation: choose a satellite, start at rise,
  // stop at set.
  LaunchedEffect(tracks, autoMode) {
    if (!autoMode) return@LaunchedEffect
    if (!isRunning && autoPick) {
      val best = SpecialSatelliteData.satellites
        .filter { sat ->
          sat.noradId != null &&
            (filter == null || sat.has(filter!!))
        }
        .filter { sat ->
          !onlyActive ||
            sat.bestStatus.rank <= SignalStatus.RECENT
              .rank
        }
        .filter { sat ->
          goodPassNow(sat.noradId) != null
        }
        .mapNotNull { sat ->
          tracks[sat.noradId]?.let {
            sat to it.elevationDeg
          }
        }
        .filter {
          it.second >= AUTO_START_ELEVATION_DEG
        }
        .maxByOrNull { it.second }
      if (
        best != null && best.first.id != selected.id
      ) select(best.first)
    }
    val el = liveTrack()?.elevationDeg
    if (!isRunning && el != null &&
      el >= AUTO_START_ELEVATION_DEG &&
      goodPassNow(selected.noradId) != null &&
      System.currentTimeMillis() >= autoRetryAt
    ) {
      startSdr(byAuto = true)
    }
    if (
      isRunning && autoStarted &&
        (el == null || el < AUTO_STOP_ELEVATION_DEG)
    ) stopSdr()
  }

  // Light UI refresh of the drop counter (the engine
  // itself runs on its own threads).
  LaunchedEffect(isRunning) {
    while (isRunning) {
      droppedBlocks = engineRef[0]?.droppedBlocks ?: 0L
      repeat(10) {
        specRef[0]?.let {
          waterfallState.pushSpectrum(it);
          specRef[0] = null
        }
        demod?.takeFineRow()
          ?.let { fineState.pushSpectrum(it) }
        kotlinx.coroutines.delay(100)
      }
    }
  }

  DisposableEffect(Unit) {
    onDispose {
      engineRef[0]?.stop()
      engineRef[0] = null
      com.hj8mec.radio.logging.PassAnalyzer
        .receiverBusy = false
      pass?.let { s ->
        val pts = s.closeStreams()
        Thread {
          runCatching {
            finishPass(
              s, pts, System.currentTimeMillis()
            )
          }
        }.start()
      }
      sdrDevice?.close()
      player?.release()
    }
  }

  val visibleNow = SpecialSatelliteData.satellites
    .filter { sat ->
      !onlyGood || !planReady ||
        goodPassNow(sat.noradId) != null
    }
    .mapNotNull { sat ->
      sat.noradId?.let { id ->
        tracks[id]?.takeIf { it.elevationDeg > 0.0 }
          ?.let { sat to it }
      }
    }
    .sortedByDescending { it.second.elevationDeg }
```

### AutoSatScreen.kt, parte 10 de 14

```kotlin
  val listed = SpecialSatelliteData.satellites
    .filter { filter == null || it.has(filter!!) }
    .filter {
      !onlyActive ||
        it.bestStatus.rank <= SignalStatus.RECENT.rank
    }
    .filter {
      !onlyGood || !planReady ||
        upcomingGood(it.noradId) != null ||
        it.id == selected.id
    }
    .sortedWith(
      compareBy<SpecialSatellite>(
        { sat ->
          if (
            (
              sat.noradId?.let {
                tracks[it]?.elevationDeg
              }
                ?: -1.0
            ) > 0.0
          ) 0 else 1
        },
        { sat ->
          sat.noradId?.let { nextAos[it]?.time }
            ?: Long.MAX_VALUE
        },
        { sat -> sat.bestStatus.rank }
      )
    )

  val listScroll = rememberScrollState()
  val detailScroll = remember(selected.id, detailOpen) {
    androidx.compose.foundation.ScrollState(0)
  }

  Column(
    modifier = Modifier
      .fillMaxSize()
      .background(AppBg)
      // The list and each satellite keep their own
      // place: a satellite always opens at the top.
      .verticalScroll(
        if (detailOpen) detailScroll else listScroll
      )
      .padding(horizontal = 16.dp, vertical = 12.dp),
    horizontalAlignment = Alignment.CenterHorizontally
  ) {
    if (!detailOpen) {
      ScreenHeader(
        "Recepción automática",
        "CW, datos, música y SSTV con Doppler y " +
          "grabación"
      )
      Spacer(Modifier.height(6.dp))
      Segmented(
        options = listOf(
          "Satélites", "Pases grabados (${passes.size})"
        ),
        selectedIndex = if (showRecorded) 1 else 0
      ) { showRecorded = it == 1 }
  // Banner: a reception is running — jump straight back
  // to its tracking screen.
  if (isRunning) {
    Spacer(Modifier.height(10.dp))
    Panel(
      accent = Danger,
      modifier =
        Modifier.clickable { detailOpen = true }
    ) {
      Text(
        (
          if (
            pass != null
          ) "● Grabando " else "● Recibiendo "
        ) + selected.name,
        color = Danger, fontWeight = FontWeight
          .Bold, style =
            MaterialTheme.typography.labelLarge
      )
      MutedNote(
        "Toca para abrir radar, seguimiento y " +
          "controles."
      )
    }
  }

      if (!showRecorded) {
  // ---- Modo automático ------------
  SectionLabel(
    "Modo automático", Modifier.fillMaxWidth()
  )
  Panel(accent = if (autoMode) Heading else Accent) {
    Text(
      when {
        isRunning -> "● En curso"
        autoMode ->
          "◌ Automático: esperando un pase de más " +
            "de ${MIN_PASS_ELEVATION_DEG.toInt()}°"
        else -> "○ Automático apagado"
      },
      color = if (isRunning) Danger else if (
        autoMode
      ) Heading else TextMuted,
      fontWeight = FontWeight.Bold, style =
        MaterialTheme.typography.labelMedium
    )
    sdrError?.let {
      Text(
        it,
        color = Danger,
        style = MaterialTheme.typography.labelSmall
      )
    }
    Spacer(Modifier.height(8.dp))
    androidx.compose.foundation.layout.FlowRow(
      horizontalArrangement =
        Arrangement.spacedBy(8.dp),
      verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
      ConsoleChip(
        if (
          autoMode
        ) "Automático: sí" else "Automático: no",
        selected = autoMode
      ) { autoMode = !autoMode }
      ConsoleChip(
        if (
          autoPick
        ) "Elige el satélite" else "Satélite fijo",
        selected = autoPick,
        accent = Heading
      ) { autoPick = !autoPick }
      ConsoleChip(
        if (
          recordPass
        ) "Grabar paso ✓" else "Sin grabar",
        selected = recordPass,
        accent = Danger
      ) { recordPass = !recordPass }
    }
    Spacer(Modifier.height(8.dp))
    Button(
      onClick = {
        filter = null; onlyActive = false;
        onlyGood = false
        autoPick = true; recordPass = true;
        autoMode = true
      },
      modifier = Modifier.fillMaxWidth(),
      colors = ButtonDefaults.buttonColors(
        containerColor = Heading, contentColor = AppBg
      )
    ) {
      Text(
        "⏺ Grabar solo los mejores pases (>" +
          "${MIN_PASS_ELEVATION_DEG.toInt()}°)",
        fontWeight = FontWeight.Bold
      )
    }
    Spacer(Modifier.height(4.dp))
    MutedNote(
      "El modo automático solo atiende pases cuyo " +
        "punto más alto supera " +
        "${MIN_PASS_ELEVATION_DEG.toInt()}°. " +
        "Empieza al pasar " +
        "${AUTO_START_ELEVATION_DEG.toInt()}°, " +
        "sigue el Doppler, graba WAV 48 kHz mono " +
        "sin filtros y apaga al ponerse. Toca un " +
        "satélite de la lista para ver su radar y " +
        "controlar el SDR a mano."
    )
  }
      // ---- 1. Qué hay ahora sobre el horizonte
      // ------------
      SectionLabel(
        "Sobre tu horizonte ahora",
        Modifier.fillMaxWidth()
      )
      Panel(accent = Accent) {
        if (effFix == null) {
          MutedNote(
            "Esperando ubicación GPS para " +
              "calcular pasos y Doppler… (activa la " +
              "ubicación del teléfono)"
          )
        } else if (tleLoading) {
          MutedNote(
            "Descargando elementos orbitales de ${
                SpecialSatelliteData.trackableIds.size
              }" +
              " satélites…"
          )
        } else if (visibleNow.isEmpty()) {
          MutedNote(
            "Ningún satélite del catálogo está " +
              "sobre el horizonte. Activa el modo " +
              "automático y la app escuchará el " +
              "próximo que salga."
          )
        } else {
          visibleNow.take(4).forEach { (sat, tr) ->
            Row(
              modifier = Modifier.fillMaxWidth()
                .clickable { openSat(sat) }
                .padding(vertical = 4.dp),
              verticalAlignment =
                Alignment.CenterVertically
            ) {
              StatusPill(
                "▲ %.0f°".format(
                  Locale.US, tr.elevationDeg
                ),
                Accent,
                filled = true
              )
              Spacer(Modifier.width(10.dp))
              Text(
                sat.name,
                color = Accent,
                fontWeight = FontWeight.Bold,
                style =
                  MaterialTheme.typography.bodySmall,
                modifier = Modifier.weight(1f)
              )
              sat.signals.map { it.kind }.distinct()
                .forEach {
                Text(
                  kindName(it),
                  color = kindColor(it),
                  style =
                    MaterialTheme.typography.labelSmall,
                  modifier =
                    Modifier.padding(start = 6.dp)
                )
              }
            }
          }
        }
      }

      // ---- 2. Filtros ------------
      SectionLabel("Satélites", Modifier.fillMaxWidth())
      androidx.compose.foundation.layout.FlowRow(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement =
          Arrangement.spacedBy(8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
      ) {
        ConsoleChip(
          "Todos", selected = filter == null
        ) { filter = null }
        SignalKind.values().forEach { kind ->
          ConsoleChip(
            kindName(kind),
            selected = filter == kind,
            accent = kindColor(kind)
          ) { filter = kind }
        }
        ConsoleChip(
          if (
            onlyActive
          ) "Solo activos ✓" else "Solo activos",
          selected = onlyActive,
          accent = Heading
        ) { onlyActive = !onlyActive }
        ConsoleChip(
          if (
            onlyGood
          )
            "Solo pases >" +
              "${MIN_PASS_ELEVATION_DEG.toInt()}° ✓"
            else
              "Solo pases >" +
                "${MIN_PASS_ELEVATION_DEG.toInt()}°",
          selected = onlyGood,
          accent = Danger
        ) { onlyGood = !onlyGood }
      }
      Spacer(Modifier.height(8.dp))

      listed.forEach { sat ->
        val isSel = sat.id == selected.id
        val tr = sat.noradId?.let { tracks[it] }
        val aos = sat.noradId?.let { nextAos[it] }
        Row(
          modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 3.dp)
            .background(
              if (isSel) AccentContainer.copy(
                alpha = 0.22f
              ) else CardBg,
              RoundedCornerShape(6.dp)
            )
            .border(
              BorderStroke(
                if (isSel) 1.5.dp else 1.dp,
                (if (isSel) Accent else Heading).copy(
                  alpha = if (isSel) 0.9f else 0.3f
                )
              ),
              RoundedCornerShape(6.dp)
            )
            .clickable { openSat(sat) }
            .padding(
              horizontal = 12.dp, vertical = 10.dp
            ),
          verticalAlignment = Alignment.CenterVertically
        ) {
          Column(Modifier.weight(1f)) {
            Text(
              sat.name,
              color = if (
                isSel
              ) Accent else Color.White.copy(
                alpha = 0.9f
              ),
              fontWeight = FontWeight.Bold,
              style =
                MaterialTheme.typography.bodyMedium
            )
            Row(
              horizontalArrangement =
                Arrangement.spacedBy(6.dp),
              verticalAlignment =
                Alignment.CenterVertically
            ) {
              sat.signals.forEach { s ->
                Text(
                  "${kindName(s.kind)} ${
                      "%.3f".format(
                        Locale.US, s.freqMHz
                      )
                    }",
                  color = kindColor(s.kind),
                  style =
                    MaterialTheme.typography.labelSmall
                )
              }
            }
          }
          Column(horizontalAlignment = Alignment.End) {
            when {
              tr != null &&
                tr.elevationDeg > 0.0 -> StatusPill(
                  "▲ %.0f°".format(
                    Locale.US, tr.elevationDeg
                  ),
                  Accent,
                  filled = true
                )
              sat.noradId == null -> Text(
                "Sin órbita",
                color = TextMuted,
                style =
                  MaterialTheme.typography.labelSmall
              )
              aos != null -> Text(
                formatEta(aos) + (
                  upcomingGood(sat.noradId)?.let {
                    " · máx %.0f°".format(
                      Locale.US, it.maxElevationDeg
                    )
                  }
                    ?: ""
                ),
                color = Heading, style =
                  MaterialTheme.typography.labelSmall
              )
              else -> Text(
                "—",
                color = TextMuted,
                style =
                  MaterialTheme.typography.labelSmall
              )
            }
            Spacer(Modifier.height(4.dp))
            StatusPill(
              sat.bestStatus.label,
              statusColor(sat.bestStatus)
            )
          }
        }
      }
```

### AutoSatScreen.kt, parte 11 de 14

```kotlin
      } else {
      // ---- 5. Grabaciones ------------
      Spacer(Modifier.height(12.dp))
      Panel(accent = Heading) {
        Text(
          "📁 ${
              friendlyStoragePath(autoAudioDir(context))
            }",
          color = TextMuted,
          style = MaterialTheme.typography.labelSmall
        )
        MutedNote(
          "Cada paso es una carpeta con audio " +
            "crudo (para decodificar), audio " +
            "limpio, línea de tiempo, pass.json, " +
            "report.txt y opcionalmente IQ. El " +
            "índice pases.csv se actualiza solo."
        )
        Spacer(Modifier.height(8.dp))
        Button(
          onClick = {
            scope.launch {
              val csv = withContext(Dispatchers.IO) {
                PassStore.rebuildIndex(
                  autoAudioDir(context)
                )
                File(autoAudioDir(context), "pases.csv")
              }
              if (csv.exists()) shareFile(
                context, csv, "text/csv"
              )
            }
          },
          enabled = passes.isNotEmpty(),
          modifier = Modifier.fillMaxWidth(),
          colors = ButtonDefaults.buttonColors(
            containerColor = AccentContainer,
            contentColor = Accent
          )
        ) {
          Text(
            "↗ Compartir índice pases.csv (privado)",
            fontWeight = FontWeight.Bold
          )
        }

        if (passes.isEmpty()) {
          Spacer(Modifier.height(6.dp))
          MutedNote(
            "Aún no hay pases. Pulsa «Grabar solo " +
              "los mejores pases» o activa «Grabar " +
              "paso» y escucha un satélite."
          )
        }
        passes.forEach { entry ->
          val d = entry.data
          val sizeMb = remember(
            entry.dir.name, passes
          ) { entry.totalBytes / 1_048_576.0 }
          Spacer(Modifier.height(10.dp))
          Row(
            verticalAlignment =
              Alignment.CenterVertically
          ) {
            Column(Modifier.weight(1f)) {
              Text(
                (
                  d?.info?.satelliteName
                    ?: entry.dir.name
                ) + (
                  d?.info?.let {
                    " · ${it.captured.kind} ${
                        "%.3f".format(
                          Locale.US, it.freqMHz
                        )
                      }"
                  }
                    ?: ""
                ),
                color = Accent, style = MaterialTheme
                  .typography.labelMedium, fontWeight =
                    FontWeight.Bold
              )
              if (d != null) {
                Text(
                  "${
                      PassFormat
                        .isoUtc(d.summary.startMs)
                        .replace('T', ' ')
                        .removeSuffix("Z")
                    }" +
                    " UTC · " +
                    "${d.summary.durationSec / 60}m" +
                    "${d.summary.durationSec % 60}s" +
                    (
                      d.summary.maxElevationDeg?.let {
                        " · máx %.0f°".format(
                          Locale.US, it
                        )
                      }
                        ?: ""
                    ) +
                    " · %.1f MB".format(
                      Locale.US, sizeMb
                    ) + if (
                      d.info.iqRecorded
                    ) " · IQ" else "",
                  color = TextMuted, style =
                    MaterialTheme.typography.labelSmall
                )
                if (d.decodedMessage.isNotBlank()) {
                  Text(
                    "✉ ${d.decodedMessage.take(60)}",
                    color = Info,
                    style = MaterialTheme.typography
                      .labelSmall
                  )
                }
                val sentence = PassFormat
                  .packetSentence(d.info, d.findings)
                if (sentence.isNotBlank()) {
                  Text(
                    sentence,
                    color = if (
                      d.findings.distinctPackets > 0
                    ) Accent else TextMuted,
                    style = MaterialTheme.typography
                      .labelSmall
                  )
                }
                d.findings.detectedOffsetHz?.let {
                  Text(
                    "Ráfagas a %+.0f Hz del " +
                      "centro del I/Q (estimado)"
                      .format(Locale.US, it),
                    color = Info,
                    style = MaterialTheme.typography
                      .labelSmall
                  )
                }
                d.findings.bpsk?.let {
                  val outside = d.info.receiveMode
                    .startsWith("USB") &&
                    it.outsideUsbAudio
                  Text(
                    "BPSK 1200: portadora a %+.0f Hz"
                      .format(Locale.US, it.carrierHz) +
                      if (
                        outside
                      )
                        " — ⚠ fuera del audio útil " +
                          "(300-2800 Hz): el audio no " +
                          "la contiene completa; usa " +
                          "el I/Q"
                        else " (dentro del audio)",
                    color = if (
                      outside
                    ) Warning else Info, style =
                      MaterialTheme.typography
                      .labelSmall
                  )
                }
                val percent = reviewing[entry.dir.name]
                if (percent != null) {
                  Text(
                    "⏳ Analizando el I/Q grabado… " +
                      "$percent% (deja la app " +
                      "abierta)",
                    color = Heading,
                    style = MaterialTheme.typography
                      .labelSmall
                  )
                } else if (
                  pass?.dir != entry.dir &&
                    com.hj8mec.radio.logging
                      .PassAnalyzer.canAnalyze(d.info)
                ) {
                  ConsoleChip(
                    if (
                      d.findings.reviewState == "done"
                    ) "↻ Analizar de nuevo"
                      else "🔍 Analizar I/Q",
                    selected = false, accent = Info
                  ) {
                    com.hj8mec.radio.logging
                      .PassAnalyzer.enqueue(entry.dir)
                  }
                }
              } else {
                Text(
                  "Paso incompleto (sin " +
                    "pass.json) · %.1f MB"
                    .format(Locale.US, sizeMb),
                  color = Warning,
                  style =
                    MaterialTheme.typography.labelSmall
                )
              }
            }
            Button(
              onClick = { editingPass = entry },
              enabled = d != null,
              colors = ButtonDefaults.buttonColors(
                containerColor = AccentContainer,
                contentColor = Accent
              )
            ) { Text("✎") }
            Spacer(Modifier.width(4.dp))
            Button(
              enabled = pass?.dir != entry.dir &&
                !reviewing.containsKey(entry.dir.name),
              onClick = { sharingPass = entry },
              colors = ButtonDefaults.buttonColors(
                containerColor = AccentContainer,
                contentColor = Accent
              )
            ) { Text("↗") }
            Spacer(Modifier.width(4.dp))
            Button(
              onClick = { deletingPass = entry },
              enabled = pass?.dir != entry.dir &&
                !reviewing.containsKey(entry.dir.name),
              colors = ButtonDefaults.buttonColors(
                containerColor = Danger,
                contentColor = AppBg
              )
            ) { Text("✕") }
          }
        }
      }
      }
    } else {
  // ---- Pantalla de seguimiento: radar + SDR
  // ------------
  Row(
    modifier = Modifier.fillMaxWidth(),
    verticalAlignment = Alignment.CenterVertically
  ) {
    Text(
      "←", color = Accent, fontSize =
        30.sp, fontWeight = FontWeight.Bold,
      modifier = Modifier
        .clickable { detailOpen = false }
        .padding(end = 14.dp, top = 2.dp, bottom = 2.dp)
    )
    Column(Modifier.weight(1f)) {
      Text(
        selected.name,
        color = Accent,
        fontWeight = FontWeight.Bold,
        style = MaterialTheme.typography.titleLarge
      )
      Text(
        selected.origin,
        color = TextMuted,
        style = MaterialTheme.typography.labelSmall
      )
    }
    when {
      isRunning &&
        pass != null -> StatusPill(
          "● Grabando", Danger, filled = true
        )
      isRunning -> StatusPill(
        "● Recibiendo", Accent, filled = true
      )
      autoMode -> StatusPill("Automático", Heading)
      else -> StatusPill("Detenido", TextMuted)
    }
  }
  Spacer(Modifier.height(10.dp))
  // ---- Qué señal captura ------------
  Panel(accent = kindColor(signal.kind)) {
    Text(
      if (
        selected.signals.size > 1
      )
        "Este satélite emite " +
          "${selected.signals.size} señales: elige " +
          "cuál capturar"
        else "Señal de este satélite",
      color = TextMuted, style =
        MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(6.dp))
    androidx.compose.foundation.layout.FlowRow(
      horizontalArrangement =
        Arrangement.spacedBy(8.dp),
      verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
      selected.signals.forEachIndexed { i, s ->
        ConsoleChip(
          "${kindName(s.kind)} · " +
            "${"%.3f".format(Locale.US, s.freqMHz)}",
          selected = i == signalIndex,
          accent = kindColor(s.kind)
        ) {
          chooseSignal(i)
        }
      }
    }
    Spacer(Modifier.height(8.dp))
    Text(
      (
        if (
          isRunning
        ) "● Capturando: " else "Se capturará: "
      ) + "${kindName(signal.kind)} — ${signal.format}",
      color = if (isRunning) Danger else kindColor(
        signal.kind
      ),
      fontWeight = FontWeight.Bold, style =
        MaterialTheme.typography.labelLarge
    )
    Text(
      "%.4f MHz · %s".format(
        Locale.US, signal.freqMHz, signal.profile.label
      ) +
        (
          if (
            signal.detail.isNotBlank()
          ) " · ${signal.detail}" else ""
        ),
      color = TextMuted, style =
        MaterialTheme.typography.labelSmall
    )
    if (isRunning) MutedNote(
      "Al elegir otra señal con la recepción en " +
        "marcha, se cierra este paso y se abre uno " +
        "nuevo ya sintonizado a la otra frecuencia."
    )
  }
  Spacer(Modifier.height(10.dp))
  SatRadarPanel(
    track = selectedTrack,
    headingDeg = uiState.attitude.azimuthDeg,
    pitchDeg = uiState.attitude.pitchDeg,
    fix = effFix,
    minGoodElevationDeg = MIN_PASS_ELEVATION_DEG,
    unavailableMessage = when {
      selected
        .noradId ==
          null ->
            "Este satélite no tiene elementos " +
              "orbitales publicados: no hay radar, " +
              "pero se puede sintonizar y grabar " +
              "igual."
      effFix ==
        null ->
          "Sin ubicación: esperando el GPS del " +
            "teléfono (actívalo y sal a cielo " +
            "abierto). En cuanto llegue aparece el " +
            "radar."
      tleLoading ->
        "Descargando elementos orbitales… el " +
          "radar aparece en unos segundos."
      tles[
        selected.noradId
      ] ==
        null ->
          "No hay elementos orbitales guardados " +
            "para ${selected.name} y no se pudieron " +
            "descargar. Conéctate a internet una " +
            "vez; después quedan guardados para " +
            "usarlos sin conexión."
      else -> "Calculando la posición del satélite…"
    }
  )
  if (fixIsSaved) MutedNote(
    "Usando tu última ubicación guardada (no hay " +
      "fijación GPS ahora)."
  )
  if (tleOffline && !tleLoading) MutedNote(
    "Sin internet: se usan los elementos " +
      "orbitales guardados. Pueden tener unos días " +
      "de antigüedad."
  )
      // ---- 4. Receptor automático ------------
      SectionLabel(
        "Recepción y grabación (SDR)",
        Modifier.fillMaxWidth()
      )
      Panel(
        accent = if (isRunning) Danger else Accent
      ) {
        val state = when {
          isRunning &&
            pass !=
              null ->
                "● Recibiendo y grabando el paso" to
                Danger
          isRunning -> "● Recibiendo" to Accent
          autoMode &&
            selectedTrack !=
              null ->
                "◌ Esperando el paso · ${
                    formatEta(
                      selected.noradId?.let {
                        nextAos[it]
                      }
                    )
                  }" to
                Heading
          autoMode ->
            "◌ Automático: buscando satélite" to
            Heading
          else -> "○ Detenido" to TextMuted
        }
        Text(
          state.first,
          color = state.second,
          fontWeight = FontWeight.Bold,
          style = MaterialTheme.typography.labelMedium
        )
        if (
          isRunning && demod?.hasFrameDecoder != true &&
            liveSignal().kind == SignalKind.TELEMETRY
        ) {
          Text(
            "Sin decodificador para " +
              "${liveSignal().format}: la app solo " +
              "graba. Usa el I/Q o el audio en el " +
              "PC.",
            color = Warning, style = MaterialTheme
              .typography.labelMedium, fontWeight =
                FontWeight.Bold
          )
        }
        if (
          isRunning && demod?.hasFrameDecoder == true
        ) {
          Text(
            "Paquetes ${demod?.decoderBaud} " +
              "baudios en vivo (CRC correcto y " +
              "contenido coherente): $frameCount",
            color = if (
              frameCount > 0
            ) Accent else Warning, style = MaterialTheme
              .typography.labelMedium, fontWeight =
                FontWeight.Bold
          )
          if (ssdvPackets > 0) {
            Text(
              "SSDV: $ssdvPackets paquetes · " +
                "$ssdvPictures imagen(es) — se " +
                "guardan como JPEG en la carpeta " +
                "del paso",
              color = Accent, style = MaterialTheme
                .typography.labelMedium, fontWeight =
                  FontWeight.Bold
            )
          }
          if (lastFrameText.isNotBlank()) Text(
            lastFrameText,
            color = Color.White.copy(alpha = 0.85f),
            style = MaterialTheme.typography.labelSmall
          )
          else MutedNote(
            "Esperando una ráfaga (0,1 a 0,3 s " +
              "cada cierto tiempo). Un 0 aquí no " +
              "demuestra que no haya señal: al " +
              "cerrar el paso se analiza otra vez " +
              "el I/Q grabado, corrigiendo el " +
              "desfase de la portadora."
          )
        }
        if (isRunning) {
          demod
            ?.takeIf {
              it.mode == com.hj8mec.radio.sensors.demod
                .DemodMode.CW
            }
            ?.let { d ->
            val off = d.cwOffsetHz
            val morse = d.cwText
            if (morse.isNotBlank()) {
              Text(
                "Morse (~%.0f wpm): %s".format(
                  Locale.US,
                  d.cwWpm,
                  morse.takeLast(160)
                ),
                color = Color.White,
                style =
                  MaterialTheme.typography.labelMedium
              )
            }
            Text(
              if (
                d.cwLocked && d.cwAssisted &&
                  off != null
              )
                "CW ◉ Portadora seguida (señal " +
                  "débil, integración larga)  %+.0f Hz"
                .format(Locale.US, off)
              else if (
                d.cwLocked && off != null
              )
                "CW ● Portadora enganchada  %+.0f " +
                  "Hz · %.0f dB sobre el ruido"
                .format(
                  Locale.US, off, d.cwSnrDb ?: 0.0
                )
              else "CW ○ buscando portadora…  (%.0f dB)"
                .format(Locale.US, d.cwSnrDb ?: 0.0),
              color = if (
                d.cwLocked
              ) Accent else Warning, style =
                MaterialTheme.typography
                .labelMedium, fontWeight = FontWeight
                .Bold
            )
            if (!d.cwLocked && d.cwWeakLocked) {
              Text(
                "◐ línea débil estable a %+.0f Hz " +
                  "del tono · ~%.0f dB-Hz " +
                  "(candidata: puede ser el " +
                  "satélite o una portadora de " +
                  "tierra)"
                  .format(
                    Locale.US,
                    d.cwWeakOffsetHz,
                    d.cwIntegratedCn0Db
                  ),
                color = Info, style =
                  MaterialTheme.typography.labelSmall
              )
            }
          }
          if (adcClipPct >= 0.5f) {
            Text(
              "⚠ ADC saturado %.1f%% de las " +
                "muestras (nivel %.0f dBFS): baja " +
                "la ganancia en Ajustes; si no, el " +
                "ruido de intermodulación tapa las " +
                "señales débiles."
                .format(
                  Locale.US, adcClipPct, adcRmsDbfs
                ),
              color = Danger, style = MaterialTheme
                .typography.labelSmall, fontWeight =
                  FontWeight.Bold
            )
          }
          Text(
            "Nivel de canal %.0f dBFS%s".format(
              Locale.US,
              signalDb,
              if (
                droppedBlocks > 0
              ) "  ·  bloques perdidos: $droppedBlocks"
                else ""
            ),
            color = TextMuted,
            style = MaterialTheme.typography.labelSmall
          )
        }
        selected.profileFor(signal)?.let { radio ->
          MutedNote(
            "Perfil ${radio.label}: el I/Q se " +
              "graba con el canal a ±%.0f kHz (-6 " +
              "dB) en cualquier modo de audio, "
              .format(
                Locale.US, radio.iqCutoffHz / 1000.0
              ) +
              "centrado en la frecuencia nominal " +
                "+ Doppler + offset_hz (%+.0f Hz). " +
                "Deja offset_hz en 0 hasta medir el " +
                "desfase real."
                .format(Locale.US, manualOffsetHz)
          )
        }
        if (isRunning) {
          Spacer(Modifier.height(6.dp))
          val channelAt = (
            0.5 - AUTO_LO_OFFSET_HZ / AUTO_SDR_RATE
          ).toFloat()
          ChannelExcessLine(waterfallState, channelAt)
          com.hj8mec.radio.ui.components.Waterfall(
            state = waterfallState,
            markerFraction = channelAt,
            showTrace = true
          )
          com.hj8mec.radio.ui.components
            .WaterfallColorScale(
              Modifier.fillMaxWidth()
            )
          MutedNote(
            "960 kHz. Fondo negro-azul = ruido; " +
              "celeste/verde = algo débil; " +
              "amarillo/rojo = señal fuerte. " +
              "Arriba, el espectro " +
              "(líneas: ruido y +10 dB). Las " +
                "marcas ámbar señalan tu canal; la " +
                "raya del centro es del propio " +
                "dongle."
          )
          demod?.takeIf { it.fineSpanHz > 0.0 }
            ?.let { d ->
            Spacer(Modifier.height(8.dp))
            SectionLabel(
              "Cascada fina  ±%.0f kHz  (canal ya " +
                "sin Doppler)"
                .format(
                  Locale.US, d.fineSpanHz / 1000.0
                )
            )
            com.hj8mec.radio.ui.components.Waterfall(
              state = fineState,
              markerFraction = d.fineMarkerFraction,
              showTrace = true
            )
            MutedNote(
              "Unos 80 s de historia. El satélite " +
                "es una línea VERTICAL en la marca " +
                "ámbar (a veces cortada: es CW). " +
                "Las curvas que cruzan inclinadas " +
                  "son portadoras de tierra: el " +
                  "Doppler las arrastra, no son el " +
                  "satélite. " +
                "Una ráfaga de datos es una " +
                  "mancha corta y ancha."
            )
          }
        }
        sdrError?.let {
          Text(
            it,
            color = Danger,
            style = MaterialTheme.typography.labelSmall
          )
        }
```

### AutoSatScreen.kt, parte 12 de 14

```kotlin
        if (isRunning && pass != null) {
          Spacer(Modifier.height(10.dp))
          SectionLabel(
            "¿Oíste algo? Márcalo (hora UTC)"
          )
          androidx.compose.foundation.layout.FlowRow(
            horizontalArrangement =
              Arrangement.spacedBy(8.dp),
            verticalArrangement =
              Arrangement.spacedBy(8.dp)
          ) {
            listOf(
              "Oí CW" to "heard CW",
              "Oí datos" to "heard telemetry",
              "Oí música" to "heard music"
            ).forEach { (text, label) ->
              ConsoleChip(
                text, selected = false, accent = Info
              ) {
                pass?.addMarker(label)
                android.widget.Toast
                  .makeText(
                    context,
                    "Marcado: $text",
                    android.widget.Toast.LENGTH_SHORT
                  )
                  .show()
              }
            }
          }
        }

        Spacer(Modifier.height(10.dp))
        ConsoleChip(
          if (
            recordPass
          ) "Grabar paso ✓" else "Sin grabar",
          selected = recordPass,
          accent = Danger
        ) { recordPass = !recordPass }
        Spacer(Modifier.height(10.dp))
        Button(
          onClick = {
            if (isRunning) stopSdr() else startSdr(
              byAuto = false
            )
          },
          modifier = Modifier.fillMaxWidth(),
          colors = ButtonDefaults.buttonColors(
            containerColor = if (
              isRunning
            ) Danger else AccentContainer,
            contentColor =
              if (isRunning) AppBg else Accent
          )
        ) {
          Text(
            if (
              isRunning
            ) "■ Detener" else "▶ Escuchar ahora",
            fontWeight = FontWeight.Bold
          )
        }

        Spacer(Modifier.height(10.dp))
        androidx.compose.foundation.layout.FlowRow(
          horizontalArrangement =
            Arrangement.spacedBy(8.dp),
          verticalArrangement =
            Arrangement.spacedBy(8.dp)
        ) {
          ConsoleChip(
            if (
              audioOn
            ) "Audio activado" else "Audio apagado",
            selected = audioOn
          ) { audioOn = !audioOn }
          ConsoleChip(
            if (
              dopplerOn
            ) "Doppler automático"
              else "Doppler apagado",
            selected = dopplerOn,
            accent = Heading
          ) { dopplerOn = !dopplerOn }
          ConsoleChip(
            if (
              showAdvanced
            ) "Ajustes ▲" else "Ajustes ▼",
            selected = showAdvanced,
            accent = Info
          ) { showAdvanced = !showAdvanced }
        }

        if (showAdvanced) {
          SectionLabel(
            "Ajuste fino de frecuencia  " +
              "(offset_hz %+.0f)"
              .format(Locale.US, manualOffsetHz)
          )
          Row(
            horizontalArrangement =
              Arrangement.spacedBy(8.dp)
          ) {
            ConsoleChip("−1k", selected = false) {
              manualOffsetHz -= 1000f
            }
            ConsoleChip("−100", selected = false) {
              manualOffsetHz -= 100f
            }
            ConsoleChip(
              "0", selected = manualOffsetHz == 0f
            ) { manualOffsetHz = 0f }
            ConsoleChip("+100", selected = false) {
              manualOffsetHz += 100f
            }
            ConsoleChip("+1k", selected = false) {
              manualOffsetHz += 1000f
            }
          }
          Row(
            horizontalArrangement =
              Arrangement.spacedBy(8.dp)
          ) {
            ConsoleChip(
              "Guardar corrección",
              selected = false,
              accent = Heading
            ) {
              prefs.edit()
                .putFloat(
                  corrKey(selected, signal),
                  manualOffsetHz
                )
                .apply()
            }
            val cwNow = demod?.takeIf {
              it.mode == com.hj8mec.radio.sensors.demod
                .DemodMode.CW &&
                it.cwLocked
            }
            if (cwNow != null) ConsoleChip(
              "Aprender del CW %+.0f".format(
                Locale.US, cwNow.cwOffsetHz ?: 0.0
              ),
              selected = false,
              accent = Info
            ) {
              manualOffsetHz +=
                (cwNow.cwOffsetHz ?: 0.0).toFloat()
              prefs.edit()
                .putFloat(
                  corrKey(selected, signal),
                  manualOffsetHz
                )
                .apply()
            }
          }
          MutedNote(
            "Cada transmisor suele salir unos " +
              "cientos de Hz a un par de kHz de su " +
              "frecuencia nominal, siempre igual. " +
              "Guarda la corrección una vez y se " +
              "recuerda para esta señal."
          )
          SectionLabel(
            "Corrección ppm del dongle  (%+.1f " +
              "ppm ≈ %+.0f Hz)"
              .format(
                Locale.US,
                sdrPpm,
                sdrPpm * signal.freqMHz
              )
          )
          Slider(
            value = sdrPpm,
            onValueChange = {
              sdrPpm = (Math.round(it * 10f) / 10f);
              prefs.edit().putFloat("sdr_ppm", sdrPpm)
                .apply()
            },
            valueRange = -5f..5f,
            colors = SliderDefaults.colors(
              thumbColor = Heading,
              activeTrackColor = Heading,
              inactiveTrackColor = AccentContainer
            )
          )
          MutedNote(
            "Error del reloj del dongle. Solo " +
              "cámbialo si todas las señales salen " +
              "corridas por igual; la corrección " +
              "por satélite de arriba cubre el " +
              "resto."
          )
          SectionLabel(
            "Ganancia  (%.1f dB)".format(
              Locale.US,
              RtlSdrDevice.GAIN_VALUES_TENTH_DB[
                gainIndex
              ] / 10.0
            )
          )
          Slider(
            value = gainIndex.toFloat(),
            onValueChange = {
              gainIndex = it.toInt()
                .coerceIn(
                  0,
                  RtlSdrDevice.GAIN_VALUES_TENTH_DB
                    .size - 1
                )
            },
            valueRange = 0f..(
              RtlSdrDevice.GAIN_VALUES_TENTH_DB.size - 1
            ).toFloat(),
            colors = SliderDefaults.colors(
              thumbColor = Accent,
              activeTrackColor = Accent,
              inactiveTrackColor = AccentContainer
            )
          )
          SectionLabel(
            if (
              squelchLevel <= 0f
            ) "Silenciador  (abierto)"
              else "Silenciador  (activo)"
          )
          Slider(
            value = squelchLevel,
            onValueChange = { squelchLevel = it },
            valueRange = 0f..0.5f,
            colors = SliderDefaults.colors(
              thumbColor = Accent,
              activeTrackColor = Accent,
              inactiveTrackColor = AccentContainer
            )
          )
          MutedNote(
            "Para CW, música y telemetría deja el " +
              "silenciador abierto. Ganancia al " +
              "máximo salvo que el audio sature."
          )

          SectionLabel(
            "Datos de tu estación (van en el " +
              "informe de cada paso)"
          )
          OutlinedTextField(
            value = callsign,
            onValueChange = {
              callsign = it.uppercase().take(12);
              prefs.edit()
                .putString("callsign", callsign).apply()
            },
            label = { Text("Indicativo") }, singleLine =
              true, modifier = Modifier.fillMaxWidth()
          )
          Spacer(Modifier.height(6.dp))
          OutlinedTextField(
            value = antennaText,
            onValueChange = {
              antennaText = it.take(80);
              prefs.edit()
                .putString("antenna", antennaText)
                .apply()
            },
            label = {
              Text(
                "Antena (ej. Moxon 145 MHz, " +
                  "V-dipolo 137 MHz)"
              )
            }, modifier = Modifier.fillMaxWidth()
          )
          Spacer(Modifier.height(8.dp))
          ConsoleChip(
            if (
              recordIq
            ) "Grabar I/Q crudo ✓ (≈2 MB/s)"
              else "Grabar I/Q crudo",
            selected = recordIq, accent = Warning
          ) {
            recordIq = !recordIq;
            prefs.edit()
              .putBoolean("record_iq", recordIq).apply()
          }
          MutedNote(
            "El IQ crudo (≈120 MB por minuto) " +
              "sirve para decodificadores de " +
              "telemetría GMSK/GFSK/SSDV. Un paso " +
              "de 10 min ocupa ≈1,2 GB. Se aplica " +
              "al siguiente paso."
          )
        }
      }
```

### AutoSatScreen.kt, parte 13 de 14

```kotlin
      // ---- 3. Satélite seleccionado ------------
      SectionLabel(
        "Señal y frecuencia", Modifier.fillMaxWidth()
      )
      Panel(accent = kindColor(signal.kind)) {
        Row(
          verticalAlignment = Alignment.CenterVertically
        ) {
          Text(
            selected.name,
            color = Accent,
            fontWeight = FontWeight.Bold,
            style =
              MaterialTheme.typography.titleMedium,
            modifier = Modifier.weight(1f)
          )
          StatusPill(
            signal.status.label,
            statusColor(signal.status)
          )
        }
        Text(
          selected.origin,
          color = TextMuted,
          style = MaterialTheme.typography.labelSmall
        )
        if (selected.notes.isNotBlank()) {
          Spacer(Modifier.height(6.dp))
          MutedNote(selected.notes)
        }

        Spacer(Modifier.height(10.dp))
        KeyValueRow(
          "Frecuencia",
          "%.4f MHz (%s)".format(
            Locale.US, signal.freqMHz, signal.band
          ),
          kindColor(signal.kind)
        )
        KeyValueRow("Señal", signal.format)
        if (signal.detail.isNotBlank()) KeyValueRow(
          "Detalle",
          signal.detail,
          Color.White.copy(alpha = 0.85f)
        )
        KeyValueRow("Receptor", signal.profile.label)
        KeyValueRow("Antena", signal.antenna)

        Spacer(Modifier.height(8.dp))
        if (selectedTrack != null) {
          KeyValueRow(
            "Doppler",
            "%+.0f Hz".format(Locale.US, dopplerHz),
            Heading
          )
        } else if (selected.noradId == null) {
          Text(
            "⚠ CelesTrak no publica elementos " +
              "orbitales para este satélite: se " +
              "sintoniza y se graba, pero sin " +
              "seguimiento ni Doppler automático. " +
              "Usa el ajuste fino para centrar la " +
              "señal.",
            color = Warning, style =
              MaterialTheme.typography.labelSmall
          )
        }

        signal.sstvMode?.let { _ ->
          Spacer(Modifier.height(10.dp))
          Button(
            onClick = {
              onOpenSstv(
                selected.noradId, liveSignal().freqMHz
              )
            },
            modifier = Modifier.fillMaxWidth(),
            colors = ButtonDefaults.buttonColors(
              containerColor = AccentContainer,
              contentColor = Accent
            )
          ) {
            Text(
              "🖼 Abrir decodificador SSTV",
              fontWeight = FontWeight.Bold
            )
          }
        }
      }

    }
    Spacer(Modifier.height(24.dp))
  }

  editingPass?.let { entry ->
    val data = entry.data
    if (data == null) {
      editingPass = null
    } else {
      var msg by remember(entry.dir.name) {
        mutableStateOf(data.decodedMessage)
      }
      var notes by remember(entry.dir.name) {
        mutableStateOf(data.notes)
      }
      AlertDialog(
        onDismissRequest = { editingPass = null },
        title = { Text("Datos del paso") },
        text = {
          Column {
            Text(
              data.info.satelliteName,
              fontWeight = FontWeight.Bold
            )
            Spacer(Modifier.height(8.dp))
            OutlinedTextField(
              value = msg, onValueChange = { msg = it },
              label = {
                Text(
                  "Mensaje / telemetría decodificada"
                )
              }, modifier = Modifier.fillMaxWidth()
            )
            Spacer(Modifier.height(8.dp))
            OutlinedTextField(
              value =
                notes, onValueChange = { notes = it },
              label = {
                Text("Notas (calidad, clima, antena…)")
              }, modifier = Modifier.fillMaxWidth()
            )
          }
        },
        confirmButton = {
          TextButton(onClick = {
            scope.launch {
              withContext(Dispatchers.IO) {
                PassStore.updateNotes(
                  entry.dir, msg, notes
                )
              }
              editingPass = null
              refreshPasses()
            }
          }) { Text("Guardar") }
        },
        dismissButton = {
          TextButton(onClick = { editingPass = null }) {
            Text("Cancelar")
          }
        }
      )
    }
  }
```

### AutoSatScreen.kt, parte 14 de 14

```kotlin
  sharingPass?.let { entry ->
    fun export(withAudio: Boolean) {
      sharingPass = null
      scope.launch {
        val zip = withContext(Dispatchers.IO) {
          runCatching {
            PassStore.shareExport(
              context, entry.dir, withAudio
            )
          }.getOrNull()
        }
        if (zip != null) shareFile(
          context, zip, "application/zip"
        ) else sdrError =
          "No se pudo crear el archivo para compartir"
      }
    }
    AlertDialog(
      onDismissRequest = { sharingPass = null },
      title = { Text("Compartir el paso") },
      text = {
        Column {
          Text(
            "Para publicar: satélite, fecha, " +
              "frecuencia, modo, equipo, antena y " +
              "locator de 4 caracteres. Sin " +
              "elevación, azimut, distancia, " +
              "Doppler, TLE ni horas."
          )
          Spacer(Modifier.height(6.dp))
          Text(
            "Ojo: el audio y el I/Q conservan los " +
              "efectos del paso, y los paquetes del " +
              "satélite pueden llevar su posición."
          )
          Spacer(Modifier.height(10.dp))
          Button(
            onClick = { export(false) },
            modifier = Modifier.fillMaxWidth()
          ) {
            Text("Exportar para compartir (resumen)")
          }
          Button(
            onClick = { export(true) },
            modifier = Modifier.fillMaxWidth()
          ) { Text("Resumen + audio") }
          Spacer(Modifier.height(6.dp))
          Button(
            onClick = {
              sharingPass = null
              scope.launch {
                val zips = withContext(Dispatchers.IO) {
                  runCatching {
                    PassStore.zipParts(
                      context, entry.dir
                    )
                  }.getOrNull()
                }
                if (!zips.isNullOrEmpty()) shareFiles(
                  context, zips, "application/zip"
                ) else sdrError =
                  "No se pudo crear el ZIP"
              }
            },
            modifier = Modifier.fillMaxWidth(),
            colors = ButtonDefaults.buttonColors(
              containerColor = Warning,
              contentColor = AppBg
            )
          ) {
            Text(
              "🔒 ZIP completo · privado (solo para ti)",
              fontWeight = FontWeight.Bold
            )
          }
        }
      },
      confirmButton = {},
      dismissButton = {
        TextButton(onClick = { sharingPass = null }) {
          Text("Cancelar")
        }
      }
    )
  }

  deletingPass?.let { entry ->
    AlertDialog(
      onDismissRequest = { deletingPass = null },
      title = { Text("¿Borrar este paso?") },
      text = {
        Text(
          "Se borrarán definitivamente el audio, " +
            "el IQ y los datos de ${
              entry.data?.info?.satelliteName
                ?: entry.dir.name
            }" +
            ". No se puede deshacer."
        )
      },
      confirmButton = {
        TextButton(onClick = {
          scope.launch {
            withContext(Dispatchers.IO) {
              entry.dir.deleteRecursively()
              PassStore.rebuildIndex(
                autoAudioDir(context)
              )
            }
            deletingPass = null
            refreshPasses()
          }
        }) { Text("Borrar") }
      },
      dismissButton = {
        TextButton(onClick = { deletingPass = null }) {
          Text("Cancelar")
        }
      }
    )
  }
}
```

---

[← Anterior](14-pantallas-entrada-y-radar.md) · [Índice](../README.md) · [Siguiente →](16-pantallas-escucha-libre.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
