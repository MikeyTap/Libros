[← Anterior](15-pantallas-el-modo-automatico.md) · [Índice](../README.md) · [Siguiente →](17-pantallas-imagenes-y-repetidores.md)

# Códice, tomo XVI. Pantallas: escucha libre

La consola con todos los mandos.

## ListenScreen.kt

Capítulo 7. Radio libre y analizador de audio.

Ruta: `app/…/radio/ui/screens/ListenScreen.kt`

### ListenScreen.kt, parte 1 de 11

```kotlin
package com.hj8mec.radio.ui.screens

import android.media.MediaPlayer
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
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
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.launch
import com.hj8mec.radio.logging.SessionEvent
import com.hj8mec.radio.logging.SessionLogger
import com.hj8mec.radio.sensors.AudioScopeEngine
import com.hj8mec.radio.sensors.LiveAudioPlayer
import com.hj8mec.radio.sensors.RfScopeEngine
import com.hj8mec.radio.sensors.SdrConnectionState
import com.hj8mec.radio.sensors.UsbSdrManager
import com.hj8mec.radio.sensors.WavRecorder
import com.hj8mec.radio.sensors.ai.ApiKeyStore
import com.hj8mec.radio.sensors.ai.GeminiClient
import com.hj8mec.radio.sensors.demod.AnalogDemodulator
import com.hj8mec.radio.sensors.demod.ChannelBandwidth
import com.hj8mec.radio.sensors.demod.DemodMode
import com.hj8mec.radio.sensors.rtlsdr.RtlSdrDevice
import com.hj8mec.radio.ui.components.AimIndicator
import com.hj8mec.radio.ui.components.ConsoleChip
import com.hj8mec.radio.ui.components.TelemetryPanel
import com.hj8mec.radio.ui.components.TelemetryRow
import com.hj8mec.radio.ui.components.ScreenHeader
import com.hj8mec.radio.ui.components.ScreenCard
import com.hj8mec.radio.ui.components.Waterfall
import com.hj8mec.radio.ui.components
  .WaterfallColorScale
import com.hj8mec.radio.ui.components
  .rememberWaterfallState
import com.hj8mec.radio.ui.theme.Warning
import com.hj8mec.radio.ui.theme.Danger
import com.hj8mec.radio.ui.theme.Heading
import com.hj8mec.radio.ui.theme.Accent
import com.hj8mec.radio.ui.theme.AccentContainer
import com.hj8mec.radio.ui.theme.CardBg
import com.hj8mec.radio.ui.theme.AppBg
import com.hj8mec.radio.ui.theme.TextMuted
import com.hj8mec.radio.viewmodel.TrackerUiState
import java.io.File
import java.io.RandomAccessFile
import java.text.SimpleDateFormat
import java.util.Locale

private enum class RfSource { MIC, USB_SDR }

/**
 * 1.024 Msps rather than the dongle's 2.048 max: the
 * whole DSP chain (mix, decimate, filter, demodulate)
 * runs in Kotlin on the phone's CPU, and audio dropouts
 * hurt more than a narrower spectrum view. Still gives
 * a 1 MHz window to tune around in.
 */
private const val SDR_SAMPLE_RATE = 1_024_000

/**
 * Operational "lock" screen for one target: a minimal
 * aiming readout plus frequency telemetry, and an
 * SDR-style waterfall — either fed by the phone
 * microphone (audio analyzer, works today) or by a
 * USB-C SDR dongle once detected (real RF; IQ streaming
 * driver is a follow-up stage, hardware detection and
 * permission handling work now).
 */
@OptIn(
  androidx.compose.foundation.layout
    .ExperimentalLayoutApi::class
)
@Composable
fun ListenScreen(
  uiState: TrackerUiState,
  micGranted: Boolean,
  onRequestMicPermission: () -> Unit,
  onActiveChange: (Boolean) -> Unit = {},
  active: Boolean = true
) {
  val context = LocalContext.current
  val engine = remember { AudioScopeEngine(context) }
  val waterfallState = rememberWaterfallState()
  val usbSdrManager =
    remember { UsbSdrManager(context) }

  var rfSource by remember {
    mutableStateOf(RfSource.MIC)
  }
  var sdrState by remember {
    mutableStateOf(SdrConnectionState())
  }

  LaunchedEffect(Unit) {
    usbSdrManager.state().collect { sdrState = it }
  }

  var isRecording by remember { mutableStateOf(false) }
  var recordings by remember {
    mutableStateOf(engine.listRecordings())
  }
  var captures by remember {
    mutableStateOf(engine.listCaptures())
  }
  var levelNorm by remember { mutableFloatStateOf(0f) }
  var captureFlash by remember { mutableStateOf(false) }
```

### ListenScreen.kt, parte 2 de 11

```kotlin
  var playingFile by remember {
    mutableStateOf<File?>(null)
  }
  var mediaPlayer by remember {
    mutableStateOf<MediaPlayer?>(null)
  }

  DisposableEffect(Unit) {
    onDispose {
      mediaPlayer?.release()
      if (isRecording) engine.stopRecording()
    }
  }

  LaunchedEffect(captureFlash) {
    if (captureFlash) {
      kotlinx.coroutines.delay(350)
      captureFlash = false
    }
  }

  val micInUse = micGranted && (active || isRecording)
  LaunchedEffect(micInUse) {
    if (micInUse) {
      engine.spectra().collect { spectrum ->
        waterfallState.pushSpectrum(spectrum)
        levelNorm = spectrum.average().toFloat()
      }
    }
  }

  fun toggleRecording() {
    if (isRecording) {
      engine.stopRecording()
      isRecording = false
      recordings = engine.listRecordings()
    } else {
      engine.startRecording()
      isRecording = true
    }
  }

  fun playOrStop(file: File) {
    if (playingFile == file) {
      mediaPlayer?.release()
      mediaPlayer = null
      playingFile = null
      return
    }
    mediaPlayer?.release()
    val mp = MediaPlayer()
    runCatching {
      mp.setDataSource(file.absolutePath)
      mp.setOnCompletionListener { playingFile = null }
      mp.prepare()
      mp.start()
      mediaPlayer = mp
      playingFile = file
    }
  }

  var sdrDevice by remember {
    mutableStateOf<RtlSdrDevice?>(null)
  }
  var isSdrRunning by remember { mutableStateOf(false) }
  var sdrError by remember {
    mutableStateOf<String?>(null)
  }
  var sdrFreqMhzText by remember {
    mutableStateOf("100.0")
  }
  var sdrIqFile by remember {
    mutableStateOf<RandomAccessFile?>(null)
  }
  var sdrIqBytesWritten by remember {
    mutableStateOf(0L)
  }
  var isSdrRecording by remember {
    mutableStateOf(false)
  }
  var sdrRecordings by remember {
    mutableStateOf(
      iqRecordingsDir(context).listIqFiles()
    )
  }

  var audioEnabled by remember { mutableStateOf(true) }
  var demodMode by remember {
    mutableStateOf(DemodMode.NFM)
  }
  var analogDemod by remember {
    mutableStateOf<AnalogDemodulator?>(null)
  }
  var audioPlayer by remember {
    mutableStateOf<LiveAudioPlayer?>(null)
  }
  var tuneOffsetKhz by remember {
    mutableFloatStateOf(0f)
  }
  var manualGain by remember { mutableStateOf(true) }
  var gainIndex by remember {
    mutableStateOf(
      RtlSdrDevice.GAIN_VALUES_TENTH_DB.size - 6
    )
  }
  var squelchLevel by remember {
    mutableFloatStateOf(0f)
  }
  var signalDb by remember { mutableFloatStateOf(-90f) }
  var squelchOpen by remember { mutableStateOf(true) }
  var tunerStatus by remember {
    mutableStateOf<String?>(null)
  }
  var bandwidth by remember {
    mutableStateOf(ChannelBandwidth.NORMAL)
  }
  var noiseLevel by remember { mutableFloatStateOf(1f) }

  // Un archivo JSONL por sesión de app: ata la
  // telemetría (frecuencia, modo, señal, ruido) a los
  // nombres de los archivos de audio/IQ/capturas para
  // poder reconstruir una investigación.
  val sessionLogger =
    remember { SessionLogger(context) }

  val apiKeyStore = remember { ApiKeyStore(context) }
  var geminiApiKey by remember {
    mutableStateOf(apiKeyStore.getGeminiKey() ?: "")
  }
  var apiKeyInput by remember {
    mutableStateOf(geminiApiKey)
  }
  var aiEnabled by remember {
    mutableStateOf(geminiApiKey.isNotBlank())
  }
  // nombre del archivo en análisis
  var aiAnalyzing by remember {
    mutableStateOf<String?>(null)
  }
  // nombre archivo -> respuesta
  var aiResults by remember {
    mutableStateOf(mapOf<String, String>())
  }
  val coroutineScope = rememberCoroutineScope()
```

### ListenScreen.kt, parte 3 de 11

```kotlin
  var sdrAudioWav by remember {
    mutableStateOf<WavRecorder?>(null)
  }
  var isSdrAudioRecording by remember {
    mutableStateOf(false)
  }
  var sdrAudioFileName by remember {
    mutableStateOf<String?>(null)
  }
  var sdrAudioRecordings by remember {
    mutableStateOf(
      audioRecordingsDir(context).listWavFiles()
    )
  }

  fun analyzeWithAi(file: File, isAudio: Boolean) {
    if (!aiEnabled || geminiApiKey.isBlank()) return
    aiAnalyzing = file.name
    coroutineScope.launch {
      val client = GeminiClient(geminiApiKey)
      val prompt = if (isAudio)
        "Eres un asistente de análisis de señales " +
          "de radio de satélites de aficionados. " +
          "Transcribe y describe lo que se escucha " +
          "en este audio grabado desde un SDR, " +
          "incluyendo voz débil bajo el ruido si es " +
          "posible distinguirla. Responde en " +
          "español, de forma breve y técnica."
      else
        "Eres un asistente de análisis de señales " +
          "de radio de satélites de aficionados. " +
          "Describe lo que muestra esta captura de " +
          "cascada/espectro (patrones, portadoras, " +
          "ruido, posibles transmisiones). Responde " +
          "en español, de forma breve y técnica."
      val result = if (isAudio) client
        .analyzeAudio(file, prompt) else client
        .analyzeImage(file, prompt)
      result.onSuccess { text ->
        aiResults = aiResults + (file.name to text)
        sessionLogger.log(
          SessionEvent(
            type = "analisis_ia",
            fileName = file.name,
            note = text.take(500)
          )
        )
      }.onFailure { err ->
        aiResults = aiResults + (
          file.name to "⚠ Error: ${err.message}"
        )
      }
      aiAnalyzing = null
    }
  }

  fun captureSnapshot() {
    val file = engine.saveWaterfallSnapshot(
      waterfallState.bitmap
    )
    captures = engine.listCaptures()
    captureFlash = true
    sessionLogger.log(
      SessionEvent(
        type = "captura_pantalla",
        fileName = file.name,
        freqMHz = if (
          rfSource == RfSource.USB_SDR
        ) sdrFreqMhzText.toDoubleOrNull() else null,
        mode = if (
          rfSource == RfSource.USB_SDR
        ) demodMode.label else null
      )
    )
  }

  fun stopSdr() {
    sessionLogger.log(
      SessionEvent(
        type = "fin_recepcion",
        freqMHz = sdrFreqMhzText.toDoubleOrNull()
      )
    )
    isSdrRunning = false
    isSdrRecording = false
    runCatching { sdrIqFile?.close() }
    sdrIqFile = null
    if (isSdrAudioRecording) {
      runCatching { sdrAudioWav?.close() }
      sdrAudioWav = null
      isSdrAudioRecording = false
      sdrAudioRecordings =
        audioRecordingsDir(context).listWavFiles()
    }
    sdrDevice?.close()
    sdrDevice = null
    audioPlayer?.release()
    audioPlayer = null
    analogDemod = null
  }

  fun startSdr() {
    sdrError = null
    val dev = usbSdrManager.openRtlSdr()
    if (dev == null) {
      sdrError =
        "No se pudo abrir el dispositivo " +
          "(¿permiso concedido?)"
      return
    }
    if (!dev.open()) {
      sdrError =
        "El dispositivo no respondió como " +
          "RTL2832U/R828D esperado"
      dev.close()
      return
    }
    dev.setSampleRate(SDR_SAMPLE_RATE)
    val freqHz = (
      (
        sdrFreqMhzText.toDoubleOrNull() ?: 100.0
      ) * 1_000_000
    ).toLong()
    if (!dev.setCenterFrequency(freqHz)) {
      sdrError = "No se pudo sintonizar esa frecuencia"
    }
    dev.setAgcMode(!manualGain)
    dev.setGain(
      manualGain,
      RtlSdrDevice.GAIN_VALUES_TENTH_DB[gainIndex]
    )
    tunerStatus = when {
      !dev
        .tunerInitOk ->
          "El sintonizador no arrancó: revisa el " +
            "cable o adaptador OTG"
      !dev
        .pllLocked ->
          "El sintonizador no engancha en esa " +
            "frecuencia"
      else -> null
    }
    sdrDevice = dev
    analogDemod = AnalogDemodulator(
      sampleRateHz = SDR_SAMPLE_RATE,
      audioRateHz = 32_000
    ).apply {
      setMode(demodMode)
      setBandwidth(bandwidth)
      setTuneOffset(tuneOffsetKhz.toDouble() * 1000.0)
      squelch = squelchLevel
    }
    audioPlayer = LiveAudioPlayer(32_000)
    isSdrRunning = true
    sessionLogger.log(
      SessionEvent(
        type = "inicio_recepcion",
        freqMHz = freqHz / 1_000_000.0,
        mode = demodMode.label,
        bandwidthHz = bandwidth.cutoffHz,
        gainDb = if (
          manualGain
        ) RtlSdrDevice.GAIN_VALUES_TENTH_DB[
          gainIndex
        ] / 10.0 else null,
        squelch = squelchLevel
      )
    )
  }
```

### ListenScreen.kt, parte 4 de 11

```kotlin
  fun toggleSdrRecording() {
    if (isSdrRecording) {
      isSdrRecording = false
      runCatching { sdrIqFile?.close() }
      sdrIqFile = null
      sdrRecordings =
        iqRecordingsDir(context).listIqFiles()
      sessionLogger.log(
        SessionEvent(type = "fin_grabacion_iq")
      )
    } else {
      val dir =
        iqRecordingsDir(context).apply { mkdirs() }
      val name =
        "IQ_${
            SimpleDateFormat(
              "yyyyMMdd_HHmmss", Locale.US
            ).format(java.util.Date())
          }" +
          "_1024k.cu8"
      sdrIqFile =
        RandomAccessFile(File(dir, name), "rw")
      sdrIqBytesWritten = 0L
      isSdrRecording = true
      sessionLogger.log(
        SessionEvent(
          type = "inicio_grabacion_iq",
          fileName = name,
          freqMHz = sdrFreqMhzText.toDoubleOrNull()
        )
      )
    }
  }

  fun toggleSdrAudioRecording() {
    if (isSdrAudioRecording) {
      isSdrAudioRecording = false
      runCatching { sdrAudioWav?.close() }
      sdrAudioWav = null
      sdrAudioRecordings =
        audioRecordingsDir(context).listWavFiles()
      sessionLogger.log(
        SessionEvent(
          type = "fin_grabacion_audio",
          fileName = sdrAudioFileName
        )
      )
    } else {
      val dir =
        audioRecordingsDir(context).apply { mkdirs() }
      val name =
        "AUDIO_${
            SimpleDateFormat(
              "yyyyMMdd_HHmmss", Locale.US
            ).format(java.util.Date())
          }" +
          ".wav"
      sdrAudioWav = WavRecorder(File(dir, name), 32_000)
      sdrAudioFileName = name
      isSdrAudioRecording = true
      sessionLogger.log(
        SessionEvent(
          type = "inicio_grabacion_audio",
          fileName = name,
          freqMHz = sdrFreqMhzText.toDoubleOrNull(),
          mode = demodMode.label
        )
      )
    }
  }

  LaunchedEffect(isSdrRunning, sdrDevice) {
    val dev = sdrDevice
    if (isSdrRunning && dev != null) {
      var lastSpectrumAt = 0L
      dev.samples(chunkSize = 32768).collect { bytes ->
        if (isSdrRecording) {
          runCatching { sdrIqFile?.write(bytes) }
          sdrIqBytesWritten += bytes.size
        }

        val demod = analogDemod
        if (demod != null) {
          val pcm = demod.process(bytes)
          if (
            audioEnabled && pcm.isNotEmpty()
          ) audioPlayer?.write(pcm)
          if (
            isSdrAudioRecording && pcm.isNotEmpty()
          ) sdrAudioWav?.write(pcm, pcm.size)
          signalDb = demod.signalDb
          squelchOpen = demod.squelchOpen
          noiseLevel = demod.noiseLevel
          levelNorm =
            (demod.signalLevel * 6f).coerceIn(0f, 1f)
        }

        // Audio must keep up in real time, so the
        // waterfall FFT is throttled rather than run on
        // every 8 ms block (that was ~2000
        // FFTs/second).
        val now = System.currentTimeMillis()
        if (now - lastSpectrumAt >= 80) {
          lastSpectrumAt = now
          waterfallState.pushSpectrum(
            RfScopeEngine.spectrum(
              bytes, fftSize = 1024, maxFrames = 4
            )
          )
        }
      }
    }
  }

  LaunchedEffect(demodMode) {
    analogDemod?.setMode(demodMode)
  }
  LaunchedEffect(bandwidth) {
    analogDemod?.setBandwidth(bandwidth)
  }
  LaunchedEffect(tuneOffsetKhz) {
    analogDemod?.setTuneOffset(
      tuneOffsetKhz.toDouble() * 1000.0
    )
  }
  LaunchedEffect(squelchLevel) {
    analogDemod?.squelch = squelchLevel
  }

  LaunchedEffect(manualGain, gainIndex) {
    sdrDevice?.let {
      it.setAgcMode(!manualGain)
      it.setGain(
        manualGain,
        RtlSdrDevice.GAIN_VALUES_TENTH_DB[gainIndex]
      )
    }
  }
```

### ListenScreen.kt, parte 5 de 11

```kotlin
  DisposableEffect(Unit) {
    onDispose {
      runCatching { sdrIqFile?.close() }
      runCatching { sdrAudioWav?.close() }
      sdrDevice?.close()
      audioPlayer?.release()
    }
  }

  val selected = uiState.selectedTrack

  val busy = isSdrRunning || isRecording
  LaunchedEffect(busy) { onActiveChange(busy) }

  Box(modifier = Modifier.fillMaxSize()) {
    Column(
      modifier = Modifier
        .fillMaxSize()
        .background(AppBg)
        .verticalScroll(rememberScrollState())
        .padding(16.dp),
      horizontalAlignment = Alignment.CenterHorizontally
    ) {
      ScreenHeader(
        "Escucha libre",
        "Sintoniza cualquier frecuencia con el " +
          "SDR o analiza el audio del micrófono"
      )

      if (selected != null) {
        Spacer(Modifier.height(16.dp))
        Text(
          selected.tle.name.trim(),
          color = Warning,
          style = MaterialTheme.typography.titleMedium,
          fontWeight = FontWeight.Bold
        )
        Spacer(Modifier.height(8.dp))
        val skyTrail = com.hj8mec.radio.ui.components
          .rememberSkyTrail(
            selected.tle,
            uiState.geoFix?.latDeg,
            uiState.geoFix?.lonDeg,
            uiState.geoFix?.altMeters
          )
        AimIndicator(
          trail = skyTrail,
          targetAzimuthDeg = selected.azimuthDeg,
          targetElevationDeg = selected.elevationDeg,
          deviceHeadingDeg =
            uiState.attitude.azimuthDeg,
          devicePitchDeg = uiState.attitude.pitchDeg,
          modifier = Modifier.fillMaxWidth()
        )
      }

      Spacer(Modifier.height(20.dp))
      Row(
        horizontalArrangement =
          Arrangement.spacedBy(8.dp)
      ) {
        ConsoleChip(
          "Micrófono",
          selected = rfSource == RfSource.MIC
        ) { rfSource = RfSource.MIC }
        ConsoleChip(
          "SDR USB",
          selected = rfSource == RfSource.USB_SDR,
          accent = Heading
        ) { rfSource = RfSource.USB_SDR }
      }
      Spacer(Modifier.height(12.dp))

      if (rfSource == RfSource.USB_SDR) {
        SdrStatusPanel(
          state = sdrState,
          onRequestPermission = {
            usbSdrManager.requestPermission()
          }
        )

        Spacer(Modifier.height(12.dp))
        androidx.compose.material3.OutlinedTextField(
          value = sdrFreqMhzText,
          onValueChange = { sdrFreqMhzText = it },
          modifier = Modifier.fillMaxWidth(),
          label = {
            Text(
              "Frecuencia central (MHz)",
              color = TextMuted
            )
          },
          singleLine = true,
          enabled = !isSdrRunning,
          colors = androidx.compose.material3
            .OutlinedTextFieldDefaults.colors(
            focusedTextColor = Accent,
            unfocusedTextColor = Accent,
            focusedBorderColor = Accent,
            unfocusedBorderColor = AccentContainer,
            cursorColor = Accent
          )
        )
        Spacer(Modifier.height(8.dp))

        if (sdrError != null) {
          Text(
            sdrError!!,
            color = Danger,
            style = MaterialTheme.typography.labelSmall
          )
          Spacer(Modifier.height(8.dp))
        }
        if (isSdrRunning && tunerStatus != null) {
          Text(
            "⚠ ${tunerStatus!!}",
            color = Warning,
            style = MaterialTheme.typography.labelSmall
          )
          Spacer(Modifier.height(8.dp))
        }

        Button(
          onClick = {
            if (isSdrRunning) stopSdr() else startSdr()
          },
          modifier = Modifier.fillMaxWidth(),
          enabled = sdrState.connected &&
            sdrState.permissionGranted,
          colors = ButtonDefaults.buttonColors(
            containerColor = if (
              isSdrRunning
            ) Danger else AccentContainer,
            contentColor =
              if (isSdrRunning) AppBg else Accent
          )
        ) {
          Text(
            if (
              isSdrRunning
            ) "■ Detener recepción"
              else "▶ Iniciar recepción",
            fontWeight = FontWeight.Bold
          )
        }

        if (isSdrRunning) {
          Spacer(Modifier.height(8.dp))
          Button(
            onClick = { audioEnabled = !audioEnabled },
            modifier = Modifier.fillMaxWidth(),
            colors = ButtonDefaults.buttonColors(
              containerColor =
                if (audioEnabled) Heading else CardBg,
              contentColor =
                if (audioEnabled) AppBg else Heading
            )
          ) {
            Text(
              if (
                audioEnabled
              ) "🔊 Audio activado (toca para silenciar)"
                else "🔇 Audio silenciado",
              fontWeight = FontWeight.Bold
            )
          }

          Spacer(Modifier.height(8.dp))
          Text(
            "Modo de demodulación",
            color = TextMuted,
            style = MaterialTheme.typography.labelSmall
          )
          Spacer(Modifier.height(4.dp))
          androidx.compose.foundation.layout.FlowRow(
            horizontalArrangement =
              Arrangement.spacedBy(8.dp)
          ) {
            DemodMode.values().forEach { m ->
              ConsoleChip(
                m.label, selected = demodMode == m
              ) { demodMode = m }
            }
          }

          Spacer(Modifier.height(10.dp))
          Text(
            "Ancho de canal",
            color = TextMuted,
            style = MaterialTheme.typography.labelSmall
          )
          Spacer(Modifier.height(4.dp))
          androidx.compose.foundation.layout.FlowRow(
            horizontalArrangement =
              Arrangement.spacedBy(8.dp)
          ) {
            ChannelBandwidth.values().forEach { bw ->
              ConsoleChip(
                bw.label, selected = bandwidth == bw
              ) { bandwidth = bw }
            }
          }

          Spacer(Modifier.height(14.dp))
          val centerMhz =
            sdrFreqMhzText.toDoubleOrNull() ?: 0.0
          Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement =
              Arrangement.SpaceBetween
          ) {
            Text(
              "Sintonía fina",
              color = TextMuted,
              style =
                MaterialTheme.typography.labelSmall
            )
            Text(
              "%+.1f kHz → %.4f MHz".format(
                Locale.US,
                tuneOffsetKhz,
                centerMhz + tuneOffsetKhz / 1000.0
              ),
              color = Warning,
              style =
                MaterialTheme.typography.labelSmall
            )
          }
          androidx.compose.material3.Slider(
            value = tuneOffsetKhz,
            onValueChange = { tuneOffsetKhz = it },
            valueRange = -450f..450f,
            colors = androidx.compose.material3
              .SliderDefaults.colors(
              thumbColor = Warning,
              activeTrackColor = Heading,
              inactiveTrackColor = AccentContainer
            )
          )
          Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement =
              Arrangement.spacedBy(8.dp)
          ) {
            ConsoleChip(
              "Centro", selected = tuneOffsetKhz == 0f
            ) { tuneOffsetKhz = 0f }
            ConsoleChip("-100k", selected = false) {
              tuneOffsetKhz = -100f
            }
            ConsoleChip("+100k", selected = false) {
              tuneOffsetKhz = 100f
            }
          }

          Spacer(Modifier.height(14.dp))
          Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement =
              Arrangement.SpaceBetween
          ) {
            Text(
              "Ganancia",
              color = TextMuted,
              style =
                MaterialTheme.typography.labelSmall
            )
            Text(
              if (manualGain) "%.1f dB".format(
                Locale.US,
                RtlSdrDevice.GAIN_VALUES_TENTH_DB[
                  gainIndex
                ] / 10.0
              ) else "Automática",
              color = Accent,
              style =
                MaterialTheme.typography.labelSmall
            )
          }
          Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement =
              Arrangement.spacedBy(8.dp)
          ) {
            ConsoleChip(
              "Automática", selected = !manualGain
            ) { manualGain = false }
            ConsoleChip(
              "Manual", selected = manualGain
            ) { manualGain = true }
          }
          if (manualGain) {
            androidx.compose.material3.Slider(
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
                RtlSdrDevice.GAIN_VALUES_TENTH_DB
                  .size - 1
              ).toFloat(),
              colors = androidx.compose.material3
                .SliderDefaults.colors(
                thumbColor = Accent,
                activeTrackColor = Accent,
                inactiveTrackColor = AccentContainer
              )
            )
          }
```

### ListenScreen.kt, parte 6 de 11

```kotlin
          Spacer(Modifier.height(6.dp))
          Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement =
              Arrangement.SpaceBetween
          ) {
            Text(
              "Silenciador (squelch)",
              color = TextMuted,
              style =
                MaterialTheme.typography.labelSmall
            )
            Text(
              if (
                squelchLevel <= 0f
              ) "Abierto" else if (
                squelchOpen
              ) "Activo: pasa audio"
                else "Activo: silenciando",
              color = if (
                squelchLevel <= 0f
              ) TextMuted else if (
                squelchOpen
              ) Accent else Warning,
              style =
                MaterialTheme.typography.labelSmall
            )
          }
          androidx.compose.material3.Slider(
            value = squelchLevel,
            onValueChange = { squelchLevel = it },
            valueRange = 0f..0.5f,
            colors = androidx.compose.material3
              .SliderDefaults.colors(
              thumbColor = Accent,
              activeTrackColor = Accent,
              inactiveTrackColor = AccentContainer
            )
          )
          Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement =
              Arrangement.SpaceBetween
          ) {
            Text(
              "Nivel de canal: %.0f dBFS".format(
                Locale.US, signalDb
              ),
              color = TextMuted,
              style =
                MaterialTheme.typography.labelSmall
            )
            Text(
              "Ruido: %.2f".format(
                Locale.US, noiseLevel
              ),
              color = if (
                noiseLevel < 0.05f
              ) Accent else TextMuted,
              style =
                MaterialTheme.typography.labelSmall
            )
          }
          Text(
            if (
              demodMode == DemodMode.NFM ||
                demodMode == DemodMode.WFM
            )
              "En FM el silenciador usa el ruido: " +
                "si «Ruido» baja, hay portadora."
            else
              "En AM/SSB el squelch usa el nivel de " +
                "canal.",
            color = TextMuted,
            style = MaterialTheme.typography.labelSmall
          )

          Spacer(Modifier.height(10.dp))
          androidx.compose.foundation.layout.FlowRow(
            horizontalArrangement =
              Arrangement.spacedBy(8.dp)
          ) {
            ConsoleChip(
              if (
                analogDemod?.audio
                  ?.bandPassEnabled != false
              ) "Filtro de voz activado"
                else "Filtro de voz apagado",
              selected = analogDemod?.audio
                ?.bandPassEnabled != false
            ) {
              analogDemod?.audio?.let {
                it.bandPassEnabled = !it.bandPassEnabled
              }
            }
            ConsoleChip(
              if (
                analogDemod?.audio?.agcEnabled != false
              ) "AGC activado" else "AGC apagado",
              selected =
                analogDemod?.audio?.agcEnabled != false
            ) {
              analogDemod?.audio?.let {
                it.agcEnabled = !it.agcEnabled
              }
            }
          }

          Spacer(Modifier.height(10.dp))
          Text(
            "Filtro notch (quita un silbido fijo)",
            color = TextMuted,
            style = MaterialTheme.typography.labelSmall
          )
          Spacer(Modifier.height(4.dp))
          Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement =
              Arrangement.spacedBy(8.dp)
          ) {
            ConsoleChip(
              if (
                analogDemod?.audio?.notchEnabled == true
              ) "Notch activado" else "Notch apagado",
              selected =
                analogDemod?.audio?.notchEnabled == true
            ) {
              analogDemod?.audio?.let {
                it.notchEnabled = !it.notchEnabled
              }
            }
            Text(
              "%.0f Hz".format(
                Locale.US,
                analogDemod?.audio?.notchFreqHz
                  ?: 1000.0
              ),
              color = Warning,
              style =
                MaterialTheme.typography.labelSmall,
              modifier = Modifier.padding(top = 10.dp)
            )
          }
          if (
            analogDemod?.audio?.notchEnabled == true
          ) {
            androidx.compose.material3.Slider(
              value = (
                analogDemod?.audio?.notchFreqHz
                  ?: 1000.0
              ).toFloat(),
              onValueChange = {
                analogDemod?.audio?.notchFreqHz =
                  it.toDouble()
              },
              valueRange = 300f..3000f,
              colors = androidx.compose.material3
                .SliderDefaults.colors(
                thumbColor = Warning,
                activeTrackColor = Heading,
                inactiveTrackColor = AccentContainer
              )
            )
          }

          Spacer(Modifier.height(8.dp))
          Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement =
              Arrangement.SpaceBetween
          ) {
            Text(
              "Reducción de ruido",
              color = TextMuted,
              style =
                MaterialTheme.typography.labelSmall
            )
            Text(
              "%.0f%%".format(
                Locale.US,
                (
                  analogDemod?.audio
                    ?.noiseReductionStrength
                    ?: 0f
                ) * 100
              ),
              color = Accent,
              style =
                MaterialTheme.typography.labelSmall
            )
          }
          androidx.compose.material3.Slider(
            value =
              analogDemod?.audio?.noiseReductionStrength
              ?: 0.6f,
            onValueChange = {
              analogDemod?.audio
                ?.noiseReductionStrength = it
            },
            valueRange = 0f..1f,
            colors = androidx.compose.material3
              .SliderDefaults.colors(
              thumbColor = Accent,
              activeTrackColor = Accent,
              inactiveTrackColor = AccentContainer
            )
          )
          Text(
            "Atenúa el audio en proporción al " +
              "ruido detectado en vez de cortarlo " +
              "de golpe — ayuda a sostener señales " +
              "débiles sin silencios bruscos. No " +
              "reemplaza un filtro físico, pero " +
              "ayuda al no tener ninguno antes del " +
              "SDR.",
            color = TextMuted,
            style = MaterialTheme.typography.labelSmall
          )

          Spacer(Modifier.height(16.dp))
          Text(
            "Cascada RF (SDR USB)",
            color = Heading,
            style = MaterialTheme.typography.labelSmall
          )
          Spacer(Modifier.height(8.dp))
          ScreenCard(
            modifier = Modifier.fillMaxWidth()
          ) {
            Box {
              Waterfall(
                state = waterfallState,
                modifier = Modifier.fillMaxWidth(),
                markerFraction = 0.5f + (
                  tuneOffsetKhz * 1000f
                ) / SDR_SAMPLE_RATE
              )
              if (captureFlash) {
                Box(
                  modifier = Modifier.fillMaxWidth()
                    .height(200.dp)
                    .background(
                      Accent.copy(alpha = 0.35f)
                    )
                )
              }
            }
          }
          Spacer(Modifier.height(4.dp))
          Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement =
              Arrangement.SpaceBetween
          ) {
            Text(
              "%.3f MHz".format(
                Locale.US, centerMhz - 0.512
              ),
              color = TextMuted,
              style =
                MaterialTheme.typography.labelSmall
            )
            Text(
              "1.024 Msps",
              color = TextMuted,
              style =
                MaterialTheme.typography.labelSmall
            )
            Text(
              "%.3f MHz".format(
                Locale.US, centerMhz + 0.512
              ),
              color = TextMuted,
              style =
                MaterialTheme.typography.labelSmall
            )
          }
          Spacer(Modifier.height(10.dp))
          WaterfallColorScale(
            modifier = Modifier.fillMaxWidth()
          )

          Spacer(Modifier.height(12.dp))
          LevelMeter(levelNorm)

          Spacer(Modifier.height(16.dp))
          Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement =
              Arrangement.spacedBy(8.dp)
          ) {
            Button(
              onClick = { toggleSdrRecording() },
              modifier = Modifier.weight(1f),
              colors = ButtonDefaults.buttonColors(
                containerColor = if (
                  isSdrRecording
                ) Danger else AccentContainer,
                contentColor =
                  if (isSdrRecording) AppBg else Accent
              )
            ) {
              Text(
                if (
                  isSdrRecording
                ) "■ Detener I/Q" else "● Grabar I/Q",
                fontWeight = FontWeight.Bold
              )
            }
            Button(
              onClick = { captureSnapshot() },
              modifier = Modifier.weight(1f),
              colors = ButtonDefaults.buttonColors(
                containerColor = Heading,
                contentColor = AppBg
              )
            ) {
              Text(
                "📷 Capturar",
                fontWeight = FontWeight.Bold
              )
            }
          }
          Spacer(Modifier.height(8.dp))
          Button(
            onClick = { toggleSdrAudioRecording() },
            modifier = Modifier.fillMaxWidth(),
            colors = ButtonDefaults.buttonColors(
              containerColor = if (
                isSdrAudioRecording
              ) Danger else AccentContainer,
              contentColor = if (
                isSdrAudioRecording
              ) AppBg else Accent
            )
          ) {
            Text(
              if (
                isSdrAudioRecording
              ) "■ Detener audio (.wav)"
                else "● Grabar audio (.wav)",
              fontWeight = FontWeight.Bold
            )
          }
          if (isSdrRecording || isSdrAudioRecording) {
            Spacer(Modifier.height(4.dp))
            if (isSdrRecording) {
              Text(
                "Grabando IQ crudo (.cu8, 8-bit " +
                  "sin firmar) · " +
                  "${sdrIqBytesWritten / 1024} KB",
                color = TextMuted,
                style =
                  MaterialTheme.typography.labelSmall
              )
            }
            if (isSdrAudioRecording) {
              Text(
                "Grabando audio demodulado (.wav) " +
                  "— este archivo sí lo puede " +
                  "analizar la IA.",
                color = TextMuted,
                style =
                  MaterialTheme.typography.labelSmall
              )
            }
          }
```

### ListenScreen.kt, parte 7 de 11

```kotlin
          Spacer(Modifier.height(18.dp))
          GeminiPanel(
            apiKeyInput = apiKeyInput,
            onApiKeyInputChange = { apiKeyInput = it },
            aiEnabled = aiEnabled,
            hasKey = geminiApiKey.isNotBlank(),
            onSaveKey = {
              apiKeyStore.setGeminiKey(apiKeyInput)
              geminiApiKey = apiKeyInput
              aiEnabled = geminiApiKey.isNotBlank()
            },
            onClearKey = {
              apiKeyStore.clearGeminiKey()
              geminiApiKey = ""
              apiKeyInput = ""
              aiEnabled = false
            },
            onToggleEnabled = {
              aiEnabled =
                it && geminiApiKey.isNotBlank()
            }
          )

          if (sdrAudioRecordings.isNotEmpty()) {
            Spacer(Modifier.height(16.dp))
            Text(
              "Grabaciones de audio (.wav)",
              color = Heading,
              style =
                MaterialTheme.typography.labelSmall
            )
            Spacer(Modifier.height(6.dp))
            AnalyzableFileList(
              files = sdrAudioRecordings,
              mimeType = "audio/wav",
              aiEnabled =
                aiEnabled && geminiApiKey.isNotBlank(),
              analyzingFile = aiAnalyzing,
              results = aiResults,
              onDelete = { file ->
                file.delete()
                sdrAudioRecordings = audioRecordingsDir(
                  context
                ).listWavFiles()
              },
              onAnalyze = { file ->
                analyzeWithAi(file, isAudio = true)
              }
            )
          }

          if (sdrRecordings.isNotEmpty()) {
            Spacer(Modifier.height(16.dp))
            Text(
              "Grabaciones I/Q (crudas, la IA no " +
                "las analiza)",
              color = Heading,
              style =
                MaterialTheme.typography.labelSmall
            )
            Spacer(Modifier.height(6.dp))
            IqRecordingsList(
              files = sdrRecordings,
              onDelete = { file ->
                file.delete()
                sdrRecordings =
                  iqRecordingsDir(context).listIqFiles()
              }
            )
          }

          if (captures.isNotEmpty()) {
            Spacer(Modifier.height(16.dp))
            Text(
              "Capturas guardadas",
              color = Heading,
              style =
                MaterialTheme.typography.labelSmall
            )
            Spacer(Modifier.height(6.dp))
            AnalyzableFileList(
              files = captures,
              mimeType = "image/png",
              aiEnabled =
                aiEnabled && geminiApiKey.isNotBlank(),
              analyzingFile = aiAnalyzing,
              results = aiResults,
              onDelete = { file ->
                file.delete()
                captures = engine.listCaptures()
              },
              onAnalyze = { file ->
                analyzeWithAi(file, isAudio = false)
              }
            )
          }

        }
      } else {

      Text(
        "Cascada de audio (micrófono)",
        color = Heading,
        style = MaterialTheme.typography.labelSmall
      )
      Text(
        "No es RF directa: acerca la salida de " +
          "audio de tu radio/receptor al micrófono " +
          "para verla aquí.",
        color = TextMuted,
        style = MaterialTheme.typography.labelSmall
      )
      Spacer(Modifier.height(8.dp))

      if (!micGranted) {
        Spacer(Modifier.height(8.dp))
        Text(
          "Falta el permiso del micrófono",
          color = Warning,
          style = MaterialTheme.typography.bodyMedium
        )
        Spacer(Modifier.height(8.dp))
        Button(onClick = onRequestMicPermission) {
          Text("Activar micrófono")
        }
      } else {
        ScreenCard(modifier = Modifier.fillMaxWidth()) {
          Box {
            Waterfall(
              state = waterfallState,
              modifier = Modifier.fillMaxWidth()
            )
            if (captureFlash) {
              Box(
                modifier = Modifier.fillMaxWidth()
                  .height(200.dp)
                  .background(
                    Accent.copy(alpha = 0.35f)
                  )
              )
            }
          }
        }
        Spacer(Modifier.height(4.dp))
        Row(
          modifier = Modifier.fillMaxWidth(),
          horizontalArrangement =
            Arrangement.SpaceBetween
        ) {
          Text(
            "0 Hz",
            color = TextMuted,
            style = MaterialTheme.typography.labelSmall
          )
          Text(
            "Espectro de audio",
            color = TextMuted,
            style = MaterialTheme.typography.labelSmall
          )
          Text(
            "~22 kHz",
            color = TextMuted,
            style = MaterialTheme.typography.labelSmall
          )
        }
        Spacer(Modifier.height(10.dp))
        WaterfallColorScale(
          modifier = Modifier.fillMaxWidth()
        )

        Spacer(Modifier.height(12.dp))
        LevelMeter(levelNorm)

        Spacer(Modifier.height(16.dp))
        Row(
          modifier = Modifier.fillMaxWidth(),
          horizontalArrangement =
            Arrangement.spacedBy(8.dp)
        ) {
          Button(
            onClick = { toggleRecording() },
            modifier = Modifier.weight(1f),
            colors = ButtonDefaults.buttonColors(
              containerColor = if (
                isRecording
              ) Danger else AccentContainer,
              contentColor =
                if (isRecording) AppBg else Accent
            )
          ) {
            Text(
              if (
                isRecording
              ) "■ Detener" else "● Grabar",
              fontWeight = FontWeight.Bold
            )
          }
          Button(
            onClick = { captureSnapshot() },
            modifier = Modifier.weight(1f),
            colors = ButtonDefaults.buttonColors(
              containerColor = Heading,
              contentColor = AppBg
            )
          ) {
            Text(
              "📷 Capturar", fontWeight = FontWeight.Bold
            )
          }
        }

        if (recordings.isNotEmpty()) {
          Spacer(Modifier.height(16.dp))
          Text(
            "Grabaciones",
            color = Heading,
            style = MaterialTheme.typography.labelSmall
          )
          Spacer(Modifier.height(6.dp))
          RecordingsList(
            recordings = recordings,
            playingFile = playingFile,
            onPlayToggle = { playOrStop(it) },
            onDelete = { file ->
              if (playingFile == file) {
                mediaPlayer?.release();
                mediaPlayer = null; playingFile = null
              }
              file.delete()
              recordings = engine.listRecordings()
            }
          )
        }

        if (captures.isNotEmpty()) {
          Spacer(Modifier.height(16.dp))
          Text(
            "Capturas guardadas",
            color = Heading,
            style = MaterialTheme.typography.labelSmall
          )
          Spacer(Modifier.height(6.dp))
          CapturesList(
            captures = captures,
            onDelete = { file ->
              file.delete()
              captures = engine.listCaptures()
            }
          )
        }
      }
      } // end rfSource == MIC branch
    }
  }
}
```

### ListenScreen.kt, parte 8 de 11

```kotlin
@Composable
private fun SdrStatusPanel(
  state: SdrConnectionState,
  onRequestPermission: () -> Unit
) {
  Column(modifier = Modifier.fillMaxWidth()) {
    Text(
      "SDR por USB-C",
      color = Heading,
      style = MaterialTheme.typography.labelSmall
    )
    Text(
      "Driver RTL2832U + R828D (RTL-SDR Blog V4) " +
        "— recepción de RF real por USB-C/OTG.",
      color = TextMuted,
      style = MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(10.dp))

    TelemetryPanel(
      title = "Estado del dispositivo",
      rows = listOf(
        TelemetryRow(
          "Conexión",
          if (
            state.connected
          ) "SDR detectado" else "No detectado",
          if (state.connected) Accent else Danger
        ),
        TelemetryRow("Chip", state.chipsetLabel ?: "—"),
        TelemetryRow(
          "VID:PID",
          if (
            state.vendorId != null
          ) "0x%04X:0x%04X".format(
            state.vendorId, state.productId
          ) else "—"
        ),
        TelemetryRow(
          "Permiso USB",
          if (
            state.permissionGranted
          ) "Concedido" else "Pendiente",
          if (
            state.permissionGranted
          ) Accent else Warning
        )
      ),
      modifier = Modifier.fillMaxWidth()
    )

    if (state.connected && !state.permissionGranted) {
      Spacer(Modifier.height(8.dp))
      Button(
        onClick = onRequestPermission,
        modifier = Modifier.fillMaxWidth()
      ) {
        Text("Dar permiso USB")
      }
    }

    if (!state.connected) {
      Spacer(Modifier.height(12.dp))
      Text(
        "Conecta tu SDR por el adaptador " +
          "USB-C/OTG. Dongles reconocidos: RTL-SDR, " +
          "HackRF One, Airspy, SDRplay RSP1.",
        color = TextMuted,
        style = MaterialTheme.typography.labelSmall
      )
    }
  }
}

@Composable
private fun LevelMeter(level: Float) {
  Column(modifier = Modifier.fillMaxWidth()) {
    Text(
      "Nivel de entrada",
      color = TextMuted,
      style = MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(4.dp))
    Box(
      modifier = Modifier
        .fillMaxWidth()
        .height(10.dp)
        .background(CardBg)
    ) {
      Box(
        modifier = Modifier
          .fillMaxWidth(level.coerceIn(0f, 1f))
          .height(10.dp)
          .background(
            if (level > 0.8f) Danger else if (
              level > 0.5f
            ) Warning else Accent
          )
      )
    }
  }
}

@Composable
private fun CapturesList(
  captures: List<File>,
  onDelete: (File) -> Unit
) {
  val context = LocalContext.current
  val fmt = remember {
    SimpleDateFormat(
      "dd/MM HH:mm:ss", Locale.getDefault()
    )
  }

  fun openCapture(file: File) {
    runCatching {
      val uri = androidx.core.content.FileProvider
        .getUriForFile(
        context, "${context.packageName}.fileprovider",
          file
      )
      val intent = android.content
        .Intent(android.content.Intent.ACTION_VIEW)
        .apply {
        setDataAndType(uri, "image/png")
        addFlags(
          android.content.Intent
            .FLAG_GRANT_READ_URI_PERMISSION
        )
        addFlags(
          android.content.Intent.FLAG_ACTIVITY_NEW_TASK
        )
      }
      context.startActivity(intent)
    }
  }
```

### ListenScreen.kt, parte 9 de 11

```kotlin
  Column(modifier = Modifier.fillMaxWidth()) {
    captures.forEach { file ->
      val thumb = remember(file) {
        runCatching {
          android.graphics.BitmapFactory.decodeFile(
            file.absolutePath
          )
        }.getOrNull()
      }
      Card(
        colors = CardDefaults.cardColors(
          containerColor = CardBg
        ),
        shape = RoundedCornerShape(4.dp),
        modifier = Modifier.fillMaxWidth()
          .padding(vertical = 4.dp)
      ) {
        Row(
          modifier =
            Modifier.fillMaxWidth().padding(12.dp),
          horizontalArrangement =
            Arrangement.SpaceBetween,
          verticalAlignment = Alignment.CenterVertically
        ) {
          if (thumb != null) {
            androidx.compose.foundation.Image(
              bitmap = thumb.asImageBitmap(),
              contentDescription = null,
              modifier = Modifier
                .height(48.dp)
                .width(48.dp)
                .background(AppBg)
            )
            Spacer(Modifier.width(10.dp))
          }
          Column(modifier = Modifier.weight(1f)) {
            Text(
              file.name,
              color = Accent,
              style =
                MaterialTheme.typography.bodyMedium
            )
            Text(
              "${fmt.format(file.lastModified())} " +
                "· ${file.length() / 1024} KB",
              color = TextMuted,
              style =
                MaterialTheme.typography.labelSmall
            )
          }
          Button(
            onClick = { openCapture(file) },
            colors = ButtonDefaults.buttonColors(
              containerColor = Heading,
              contentColor = AppBg
            )
          ) {
            Text("VER")
          }
          Spacer(Modifier.width(6.dp))
          Button(
            onClick = { onDelete(file) },
            colors = ButtonDefaults.buttonColors(
              containerColor = Danger,
              contentColor = AppBg
            )
          ) {
            Text("✕")
          }
        }
      }
    }
  }
}

@Composable
private fun RecordingsList(
  recordings: List<File>,
  playingFile: File?,
  onPlayToggle: (File) -> Unit,
  onDelete: (File) -> Unit
) {
  val context = LocalContext.current
  val fmt = remember {
    SimpleDateFormat(
      "dd/MM HH:mm:ss", Locale.getDefault()
    )
  }
  recordings.firstOrNull()?.parentFile?.let {
    Text(
      "📁 ${friendlyStoragePath(it)}",
      color = TextMuted,
      style = MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(4.dp))
  }
  Column(modifier = Modifier.fillMaxWidth()) {
    recordings.forEach { file ->
      val isPlaying = file == playingFile
      Card(
        colors = CardDefaults.cardColors(
          containerColor = CardBg
        ),
        shape = RoundedCornerShape(4.dp),
        modifier = Modifier.fillMaxWidth()
          .padding(vertical = 4.dp)
      ) {
        Row(
          modifier =
            Modifier.fillMaxWidth().padding(12.dp),
          horizontalArrangement =
            Arrangement.SpaceBetween,
          verticalAlignment = Alignment.CenterVertically
        ) {
          Column(modifier = Modifier.weight(1f)) {
            Text(
              file.name,
              color = Accent,
              style =
                MaterialTheme.typography.bodyMedium
            )
            Text(
              "${fmt.format(file.lastModified())} " +
                "· ${file.length() / 1024} KB",
              color = TextMuted,
              style =
                MaterialTheme.typography.labelSmall
            )
          }
          Button(
            onClick = { onPlayToggle(file) },
            colors = ButtonDefaults.buttonColors(
              containerColor = if (
                isPlaying
              ) Warning else AccentContainer,
              contentColor = AppBg
            )
          ) {
            Text(if (isPlaying) "■" else "▶")
          }
          Spacer(Modifier.width(6.dp))
          Button(
            onClick = {
              shareFile(context, file, "audio/wav")
            },
            colors = ButtonDefaults.buttonColors(
              containerColor = AccentContainer,
              contentColor = Accent
            )
          ) {
            Text("↗")
          }
          Spacer(Modifier.width(6.dp))
          Button(
            onClick = { onDelete(file) },
            colors = ButtonDefaults.buttonColors(
              containerColor = Danger,
              contentColor = AppBg
            )
          ) {
            Text("✕")
          }
        }
      }
    }
  }
}
```

### ListenScreen.kt, parte 10 de 11

```kotlin
@Composable
private fun IqRecordingsList(
  files: List<File>,
  onDelete: (File) -> Unit
) {
  val context = LocalContext.current
  val fmt = remember {
    SimpleDateFormat(
      "dd/MM HH:mm:ss", Locale.getDefault()
    )
  }
  files.firstOrNull()?.parentFile?.let {
    Text(
      "📁 ${friendlyStoragePath(it)}",
      color = TextMuted,
      style = MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(4.dp))
  }
  Column(modifier = Modifier.fillMaxWidth()) {
    files.forEach { file ->
      Card(
        colors = CardDefaults.cardColors(
          containerColor = CardBg
        ),
        shape = RoundedCornerShape(4.dp),
        modifier = Modifier.fillMaxWidth()
          .padding(vertical = 4.dp)
      ) {
        Row(
          modifier =
            Modifier.fillMaxWidth().padding(12.dp),
          horizontalArrangement =
            Arrangement.SpaceBetween,
          verticalAlignment = Alignment.CenterVertically
        ) {
          Column(modifier = Modifier.weight(1f)) {
            Text(
              file.name,
              color = Accent,
              style =
                MaterialTheme.typography.bodyMedium
            )
            Text(
              "${fmt.format(file.lastModified())} " +
                "· ${file.length() / 1024} KB",
              color = TextMuted,
              style =
                MaterialTheme.typography.labelSmall
            )
          }
          Button(
            onClick = {
              shareFile(
                context,
                file,
                "application/octet-stream"
              )
            },
            colors = ButtonDefaults.buttonColors(
              containerColor = AccentContainer,
              contentColor = Accent
            )
          ) {
            Text("↗")
          }
          Spacer(Modifier.width(6.dp))
          Button(
            onClick = { onDelete(file) },
            colors = ButtonDefaults.buttonColors(
              containerColor = Danger,
              contentColor = AppBg
            )
          ) {
            Text("✕")
          }
        }
      }
    }
  }
}

@Composable
private fun GeminiPanel(
  apiKeyInput: String,
  onApiKeyInputChange: (String) -> Unit,
  aiEnabled: Boolean,
  hasKey: Boolean,
  onSaveKey: () -> Unit,
  onClearKey: () -> Unit,
  onToggleEnabled: (Boolean) -> Unit
) {
  Column(modifier = Modifier.fillMaxWidth()) {
    Text(
      "Análisis con IA (Gemini): solo grabaciones",
      color = Heading,
      style = MaterialTheme.typography.labelSmall
    )
    Text(
      "Gemini no filtra el audio en tiempo real: " +
        "analiza después un .wav o una captura ya " +
        "guardada y ayuda a describir/transcribir " +
        "lo que hay, incluida voz débil bajo el " +
        "ruido. El filtrado en vivo lo hacen los " +
        "filtros de esta pantalla (notch, reducción " +
        "de ruido, AGC).",
      color = TextMuted,
      style = MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(8.dp))
    androidx.compose.material3.OutlinedTextField(
      value = apiKeyInput,
      onValueChange = onApiKeyInputChange,
      modifier = Modifier.fillMaxWidth(),
      label = {
        Text("API key de Gemini", color = TextMuted)
      },
      singleLine = true,
      visualTransformation = androidx.compose.ui.text
        .input.PasswordVisualTransformation(),
      colors = androidx.compose.material3
        .OutlinedTextFieldDefaults.colors(
        focusedTextColor = Accent,
        unfocusedTextColor = Accent,
        focusedBorderColor = Accent,
        unfocusedBorderColor = AccentContainer,
        cursorColor = Accent
      )
    )
    Spacer(Modifier.height(6.dp))
    Row(
      modifier = Modifier.fillMaxWidth(),
      horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
      Button(
        onClick = onSaveKey,
        modifier = Modifier.weight(1f),
        enabled = apiKeyInput.isNotBlank(),
        colors = ButtonDefaults.buttonColors(
          containerColor = AccentContainer,
          contentColor = Accent
        )
      ) {
        Text("Guardar clave")
      }
      if (hasKey) {
        Button(
          onClick = onClearKey,
          modifier = Modifier.weight(1f),
          colors = ButtonDefaults.buttonColors(
            containerColor = CardBg,
            contentColor = Danger
          )
        ) {
          Text("Borrar clave")
        }
      }
    }
    Spacer(Modifier.height(6.dp))
    ConsoleChip(
      if (aiEnabled) "IA ACTIVA" else "IA DESACTIVADA",
      selected = aiEnabled,
      accent = Heading
    ) { onToggleEnabled(!aiEnabled) }
    if (!hasKey) {
      Spacer(Modifier.height(4.dp))
      Text(
        "Guarda una clave para poder activar la IA.",
        color = TextMuted,
        style = MaterialTheme.typography.labelSmall
      )
    }
  }
}
```

### ListenScreen.kt, parte 11 de 11

```kotlin
@Composable
private fun AnalyzableFileList(
  files: List<File>,
  mimeType: String,
  aiEnabled: Boolean,
  analyzingFile: String?,
  results: Map<String, String>,
  onDelete: (File) -> Unit,
  onAnalyze: (File) -> Unit
) {
  val context = LocalContext.current
  val fmt = remember {
    SimpleDateFormat(
      "dd/MM HH:mm:ss", Locale.getDefault()
    )
  }
  files.firstOrNull()?.parentFile?.let {
    Text(
      "📁 ${friendlyStoragePath(it)}",
      color = TextMuted,
      style = MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(4.dp))
  }
  Column(modifier = Modifier.fillMaxWidth()) {
    files.forEach { file ->
      val result = results[file.name]
      val analyzing = analyzingFile == file.name
      Card(
        colors = CardDefaults.cardColors(
          containerColor = CardBg
        ),
        shape = RoundedCornerShape(4.dp),
        modifier = Modifier.fillMaxWidth()
          .padding(vertical = 4.dp)
      ) {
        Column(
          modifier =
            Modifier.fillMaxWidth().padding(12.dp)
        ) {
          Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement =
              Arrangement.SpaceBetween,
            verticalAlignment =
              Alignment.CenterVertically
          ) {
            Column(modifier = Modifier.weight(1f)) {
              Text(
                file.name,
                color = Accent,
                style =
                  MaterialTheme.typography.bodyMedium
              )
              Text(
                "${
                    fmt.format(file.lastModified())
                  }" +
                  " · ${file.length() / 1024} KB",
                color = TextMuted,
                style =
                  MaterialTheme.typography.labelSmall
              )
            }
            if (aiEnabled) {
              Button(
                onClick = { onAnalyze(file) },
                enabled = !analyzing,
                colors = ButtonDefaults.buttonColors(
                  containerColor = Heading,
                  contentColor = AppBg
                )
              ) {
                Text(if (analyzing) "…" else "🤖 IA")
              }
              Spacer(Modifier.width(6.dp))
            }
            Button(
              onClick = {
                shareFile(context, file, mimeType)
              },
              colors = ButtonDefaults.buttonColors(
                containerColor = AccentContainer,
                contentColor = Accent
              )
            ) {
              Text("↗")
            }
            Spacer(Modifier.width(6.dp))
            Button(
              onClick = { onDelete(file) },
              colors = ButtonDefaults.buttonColors(
                containerColor = Danger,
                contentColor = AppBg
              )
            ) {
              Text("✕")
            }
          }
          if (result != null) {
            Spacer(Modifier.height(6.dp))
            Text(
              result,
              color = Warning,
              style =
                MaterialTheme.typography.labelSmall
            )
          }
        }
      }
    }
  }
}

private fun iqRecordingsDir(
  context: android.content.Context
): File =
  File(
    context.getExternalFilesDir(null), "grabaciones_iq"
  )

private fun File.listIqFiles(): List<File> =
  listFiles { f ->
    f.extension == "cu8"
  }?.sortedByDescending { it.lastModified() }
    ?: emptyList()

private fun audioRecordingsDir(
  context: android.content.Context
): File =
  File(
    context.getExternalFilesDir(null),
    "grabaciones_audio"
  )

private fun File.listWavFiles(): List<File> =
  listFiles { f ->
    f.extension == "wav"
  }?.sortedByDescending { it.lastModified() }
    ?: emptyList()
```

---

[← Anterior](15-pantallas-el-modo-automatico.md) · [Índice](../README.md) · [Siguiente →](17-pantallas-imagenes-y-repetidores.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
