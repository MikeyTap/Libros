[← Anterior](16-pantallas-escucha-libre.md) · [Índice](../README.md) · [Siguiente →](99-colofon.md)

# Códice, tomo XVII. Pantallas: imágenes y repetidores

Los tres puestos restantes.

## SstvScreen.kt

Capítulo 7. El puesto de SSTV.

Ruta: `app/…/radio/ui/screens/SstvScreen.kt`

### SstvScreen.kt, parte 1 de 5

```kotlin
package com.hj8mec.radio.ui.screens

import android.graphics.Bitmap
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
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
import com.hj8mec.radio.data.ImageFormat
import com.hj8mec.radio.data.SstvSatellite
import com.hj8mec.radio.data.SstvSatelliteData
import com.hj8mec.radio.logging.SessionEvent
import com.hj8mec.radio.logging.SessionLogger
import com.hj8mec.radio.satellite.PassPredictor
import com.hj8mec.radio.satellite.SatelliteTracker
import com.hj8mec.radio.satellite.TleRepository
import com.hj8mec.radio.satellite.model.SatelliteTrack
import com.hj8mec.radio.satellite.model.TleRecord
import com.hj8mec.radio.sensors.LiveAudioPlayer
import com.hj8mec.radio.sensors.UsbSdrManager
import com.hj8mec.radio.sensors.WavRecorder
import com.hj8mec.radio.sensors.ai.ApiKeyStore
import com.hj8mec.radio.sensors.ai.GeminiClient
import com.hj8mec.radio.sensors.demod.AnalogDemodulator
import com.hj8mec.radio.sensors.demod.ChannelBandwidth
import com.hj8mec.radio.sensors.demod.DemodMode
import com.hj8mec.radio.sensors.rtlsdr.RtlSdrDevice
import com.hj8mec.radio.sensors.sstv.Doppler
import com.hj8mec.radio.sensors.sstv.SstvDecoder
import com.hj8mec.radio.sensors.sstv.SstvDecoderState
import com.hj8mec.radio.ui.components.ConsoleChip
import com.hj8mec.radio.ui.components.ScreenCard
import com.hj8mec.radio.ui.components.TelemetryPanel
import com.hj8mec.radio.ui.components.TelemetryRow
import com.hj8mec.radio.ui.theme.Warning
import com.hj8mec.radio.ui.theme.Danger
import com.hj8mec.radio.ui.theme.Heading
import com.hj8mec.radio.ui.theme.Accent
import com.hj8mec.radio.ui.theme.AccentContainer
import com.hj8mec.radio.ui.theme.CardBg
import com.hj8mec.radio.ui.theme.AppBg
import com.hj8mec.radio.ui.theme.TextMuted
import com.hj8mec.radio.viewmodel.TrackerUiState
import kotlinx.coroutines.launch
import java.io.File
import java.text.SimpleDateFormat
import java.util.Locale

private const val SSTV_SDR_SAMPLE_RATE = 1_024_000
private const val SSTV_AUDIO_RATE = 32_000
private val sstvSatellites = SstvSatelliteData
  .satellites.filter { it.format != ImageFormat.LRPT }

/**
 * SSTV (slow-scan television) reception: tunes a known
 * SSTV satellite, follows it with automatic Doppler
 * correction (from live SGP4 range-rate), and decodes
 * Robot 36 / PD120 images out of the demodulated FM
 * audio in real time. Currently the ISS is the only
 * satellite here with a trusted NORAD ID to track — it
 * is also the by far most active SSTV source, running
 * scheduled ARISS events on both bands: 145.800 MHz
 * (VHF, usually PD120) and 437.550 MHz (UHF, Robot 36).
 */
@OptIn(
  androidx.compose.foundation.layout
    .ExperimentalLayoutApi::class
)
@Composable
fun SstvScreen(
  uiState: TrackerUiState,
  initialSatelliteId: String? = null,
  onActiveChange: (Boolean) -> Unit = {}
) {
  val context = LocalContext.current
  val usbSdrManager =
    remember { UsbSdrManager(context) }
  val sessionLogger =
    remember { SessionLogger(context) }
  val apiKeyStore = remember { ApiKeyStore(context) }
  val coroutineScope = rememberCoroutineScope()

  var selectedSat by remember(initialSatelliteId) {
    mutableStateOf(
      sstvSatellites.firstOrNull {
        it.id == initialSatelliteId
      }
        ?: sstvSatellites.first()
    )
  }
  var tleCache by remember {
    mutableStateOf(mapOf<Int, TleRecord>())
  }
  var track by remember {
    mutableStateOf<SatelliteTrack?>(null)
  }
  var dopplerHz by remember { mutableStateOf(0.0) }
  var nextAos by remember {
    mutableStateOf<java.util.Date?>(null)
  }
```

### SstvScreen.kt, parte 2 de 5

```kotlin
  var sdrDevice by remember {
    mutableStateOf<RtlSdrDevice?>(null)
  }
  var isRunning by remember { mutableStateOf(false) }
  var sdrError by remember {
    mutableStateOf<String?>(null)
  }
  var analogDemod by remember {
    mutableStateOf<AnalogDemodulator?>(null)
  }
  var audioPlayer by remember {
    mutableStateOf<LiveAudioPlayer?>(null)
  }
  var sstvDecoder by remember {
    mutableStateOf<SstvDecoder?>(null)
  }
  var decoderState by remember {
    mutableStateOf<SstvDecoderState>(
      SstvDecoderState.SearchingVis
    )
  }
  var audioEnabled by remember { mutableStateOf(false) }
  var dopplerEnabled by remember {
    mutableStateOf(true)
  }

  var savedImages by remember {
    mutableStateOf(
      sstvImagesDir(context).listPngFiles()
    )
  }
  var aiResults by remember {
    mutableStateOf(mapOf<String, String>())
  }
  var aiAnalyzing by remember {
    mutableStateOf<String?>(null)
  }

  fun stopSdr() {
    isRunning = false
    sdrDevice?.close()
    sdrDevice = null
    audioPlayer?.release()
    audioPlayer = null
    analogDemod = null
    sstvDecoder = null
    decoderState = SstvDecoderState.SearchingVis
  }

  fun saveCompletedImage(
    state: SstvDecoderState.Complete
  ) {
    val bmp = Bitmap.createBitmap(
      state.pixels,
      state.width,
      state.height,
      Bitmap.Config.ARGB_8888
    )
    val dir = sstvImagesDir(context).apply { mkdirs() }
    val name =
      "SSTV_${state.mode.label.replace(" ", "")}_" +
      "${
          SimpleDateFormat(
            "yyyyMMdd_HHmmss", Locale.US
          ).format(java.util.Date())
        }" +
        ".png"
    val file = File(dir, name)
    runCatching {
      file.outputStream()
        .use { out ->
          bmp.compress(
            Bitmap.CompressFormat.PNG, 100, out
          )
        }
    }
    savedImages = sstvImagesDir(context).listPngFiles()
    sessionLogger.log(
      SessionEvent(
        type = "imagen_sstv_completa",
        fileName = name,
        mode = state.mode.label,
        freqMHz = selectedSat.freqMHz,
        note =
          "${selectedSat.name} · ${state.width}x" +
            "${state.height}"
      )
    )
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
    dev.setSampleRate(SSTV_SDR_SAMPLE_RATE)
    val freqHz =
      (selectedSat.freqMHz * 1_000_000).toLong()
    dev.setCenterFrequency(freqHz)
    dev.setAgcMode(false)
    dev.setGain(
      true,
      RtlSdrDevice.GAIN_VALUES_TENTH_DB[
        RtlSdrDevice.GAIN_VALUES_TENTH_DB.size - 6
      ]
    )
    sdrDevice = dev
    analogDemod = AnalogDemodulator(
      sampleRateHz = SSTV_SDR_SAMPLE_RATE,
      audioRateHz = SSTV_AUDIO_RATE
    ).apply {
      setMode(DemodMode.NFM)
      setBandwidth(ChannelBandwidth.WIDE)
      // Tone-frequency decoding needs the raw
      // discriminator output, not voice shaping.
      audio.bandPassEnabled = false
      audio.agcEnabled = false
      audio.notchEnabled = false
      audio.noiseReductionStrength = 0f
    }
    audioPlayer = LiveAudioPlayer(SSTV_AUDIO_RATE)
    sstvDecoder = SstvDecoder(SSTV_AUDIO_RATE)
    decoderState = SstvDecoderState.SearchingVis
    isRunning = true
    sessionLogger.log(
      SessionEvent(
        type = "inicio_recepcion_sstv", freqMHz =
          selectedSat.freqMHz,
        note =
          "${selectedSat.name} (" +
            "${selectedSat.mode?.label ?: "?"})"
      )
    )
  }
```

### SstvScreen.kt, parte 3 de 5

```kotlin
  fun analyzeWithAi(file: File) {
    val key = apiKeyStore.getGeminiKey() ?: return
    aiAnalyzing = file.name
    coroutineScope.launch {
      val result = GeminiClient(key).analyzeImage(
        file,
        "Describe esta imagen SSTV recibida de un " +
          "satélite (probablemente la ISS). " +
          "Indica qué muestra, calidad de " +
            "recepción aparente, y cualquier texto " +
            "legible. Responde en español, breve."
      )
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

  // Fetch the TLE for whichever trackable satellite is
  // selected.
  LaunchedEffect(selectedSat.noradId) {
    val id =
      selectedSat.noradId ?: return@LaunchedEffect
    if (tleCache.containsKey(id)) return@LaunchedEffect
    runCatching {
      TleRepository(context)
        .fetchByCatalogIds(listOf(id)).firstOrNull()
    }
      .onSuccess { tle ->
        if (tle != null) tleCache =
          tleCache + (id to tle)
      }
  }

  // Live tracking + Doppler, ~1/s.
  LaunchedEffect(
    tleCache, uiState.geoFix, selectedSat
  ) {
    val tle = selectedSat.noradId?.let { tleCache[it] }
    val fix = uiState.geoFix
    if (tle == null || fix == null) {
      track = null
      return@LaunchedEffect
    }
    val tracker = SatelliteTracker()
    while (true) {
      val t = tracker
        .track(
          listOf(tle),
          fix.latDeg,
          fix.lonDeg,
          fix.altMeters
        )
        .firstOrNull()
      track = t
      if (t != null) {
        dopplerHz = Doppler.shiftHz(
          selectedSat.freqMHz * 1_000_000.0,
          t.rangeRateKmSec
        )
        if (dopplerEnabled && isRunning) {
          analogDemod?.setTuneOffset(dopplerHz)
        }
      }
      kotlinx.coroutines.delay(1000)
    }
  }

  // Next-pass ETA: most of these satellites spend most
  // of the day below the horizon, so "cuándo" matters
  // as much as "dónde" for actually catching one.
  // Recomputed once a minute (a 12h forward SGP4 scan
  // isn't free) rather than continuously.
  LaunchedEffect(
    tleCache, uiState.geoFix, selectedSat
  ) {
    val tle = selectedSat.noradId?.let { tleCache[it] }
    val fix = uiState.geoFix
    if (tle == null || fix == null) {
      nextAos = null
      return@LaunchedEffect
    }
    while (true) {
      nextAos =
        if ((track?.elevationDeg ?: -1.0) > 0.0) {
        null
      } else {
        PassPredictor.nextAos(
          tle, fix.latDeg, fix.lonDeg, fix.altMeters
        )
      }
      kotlinx.coroutines.delay(60_000)
    }
  }

  LaunchedEffect(isRunning, sdrDevice) {
    val dev = sdrDevice
    if (isRunning && dev != null) {
      var lastUiUpdateAt = 0L
      dev.samples(chunkSize = 32768).collect { bytes ->
        val demod = analogDemod ?: return@collect
        val decoder = sstvDecoder ?: return@collect
        val pcm = demod.process(bytes)
        if (pcm.isEmpty()) return@collect
        if (audioEnabled) audioPlayer?.write(pcm)
        decoder.process(pcm, pcm.size)
        val s = decoder.state
        if (s is SstvDecoderState.Complete) {
          decoderState = s
          saveCompletedImage(s)
          decoder.resetForNextImage()
        } else {
          // Rebuilding a up-to-640x480 bitmap on every
          // ~32ms audio chunk would be wasted work —
          // the picture only needs to visibly redraw a
          // few times a second.
          val now = System.currentTimeMillis()
          if (now - lastUiUpdateAt >= 250) {
            lastUiUpdateAt = now
            decoderState = s
          }
        }
      }
    }
  }
```

### SstvScreen.kt, parte 4 de 5

```kotlin
  val busy = isRunning
  LaunchedEffect(busy) { onActiveChange(busy) }

  DisposableEffect(Unit) {
    onDispose {
      sdrDevice?.close()
      audioPlayer?.release()
    }
  }

  Column(
    modifier = Modifier
      .fillMaxSize()
      .background(AppBg)
      .verticalScroll(rememberScrollState())
      .padding(16.dp),
    horizontalAlignment = Alignment.CenterHorizontally
  ) {
    com.hj8mec.radio.ui.components.ScreenHeader(
      "Imágenes", "SSTV de satélites"
    )
    Spacer(Modifier.height(16.dp))

    Text(
      "Satélite",
      color = Heading,
      style = MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(6.dp))
    androidx.compose.foundation.layout.FlowRow(
      horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
      sstvSatellites.forEach { sat ->
        ConsoleChip(
          sat.id,
          selected = selectedSat.id == sat.id,
          accent = if (
            sat.noradId != null
          ) Accent else TextMuted
        ) {
          if (!isRunning) selectedSat = sat
        }
      }
    }
    Spacer(Modifier.height(10.dp))

    Card(
      colors = CardDefaults.cardColors(
        containerColor = CardBg
      ),
      modifier = Modifier.fillMaxWidth()
    ) {
      Column(Modifier.padding(12.dp)) {
        Text(
          selectedSat.name,
          color = Accent,
          fontWeight = FontWeight.Bold,
          style = MaterialTheme.typography.bodyLarge
        )
        Text(
          "${
              "%.3f".format(
                Locale.US, selectedSat.freqMHz
              )
            }" +
            " MHz · ${selectedSat.band} · " +
            (
              selectedSat.mode?.label ?: "modo variable"
            ),
          color = Warning,
          style = MaterialTheme.typography.labelSmall
        )
        Text(
          selectedSat.status,
          color = TextMuted,
          style = MaterialTheme.typography.labelSmall
        )
        Spacer(Modifier.height(4.dp))
        Text(
          selectedSat.notes,
          color = TextMuted,
          style = MaterialTheme.typography.labelSmall
        )
        if (selectedSat.noradId == null) {
          Spacer(Modifier.height(4.dp))
          Text(
            "⚠ Sin TLE de confianza — solo " +
              "referencia, sin seguimiento ni " +
              "corrección Doppler automáticos.",
            color = Warning,
            style = MaterialTheme.typography.labelSmall
          )
        }
        if (selectedSat.format != ImageFormat.SSTV) {
          Spacer(Modifier.height(4.dp))
          Text(
            "⚠ Formato SSDV digital — el " +
              "decodificador de esta pantalla no lo " +
              "entiende, solo SSTV analógico.",
            color = Warning,
            style = MaterialTheme.typography.labelSmall
          )
        }
      }
    }

    if (selectedSat.noradId != null) {
      Spacer(Modifier.height(10.dp))
      val t = track
      val aboveHorizon = (t?.elevationDeg ?: -1.0) > 0
      TelemetryPanel(
        title = "Seguimiento en vivo",
        rows = buildList {
          add(
            TelemetryRow(
              "Elevación",
              if (t != null) "%.1f°".format(
                Locale.US, t.elevationDeg
              ) else "—",
              if (aboveHorizon) Accent else TextMuted
            )
          )
          add(
            TelemetryRow(
              "Acimut",
              if (t != null) "%.1f°".format(
                Locale.US, t.azimuthDeg
              ) else "—"
            )
          )
          add(
            TelemetryRow(
              "En rango",
              if (
                aboveHorizon
              ) "Sí, sobre el horizonte" else "No",
              if (aboveHorizon) Accent else Danger
            )
          )
          if (aboveHorizon) {
            add(
              TelemetryRow(
                "Corrección Doppler",
                "%+.0f Hz".format(Locale.US, dopplerHz),
                Heading
              )
            )
          } else {
            add(
              TelemetryRow(
                "Próximo paso",
                formatEta(nextAos),
                Heading
              )
            )
          }
        },
        modifier = Modifier.fillMaxWidth()
      )

      Spacer(Modifier.height(10.dp))
      com.hj8mec.radio.ui.components.SatRadarPanel(
        track = t,
        headingDeg = uiState.attitude.azimuthDeg,
        pitchDeg = uiState.attitude.pitchDeg,
        fix = uiState.geoFix,
        unavailableMessage = if (
          uiState.geoFix == null
        )
          "Esperando ubicación GPS para mostrar el " +
            "radar…"
          else
            "Descargando o calculando los elementos " +
              "orbitales de ${selectedSat.name}…"
      )
    }

    Spacer(Modifier.height(14.dp))
    if (selectedSat.format == ImageFormat.SSDV) {
      Card(
        colors = CardDefaults.cardColors(
          containerColor = CardBg
        ),
        modifier = Modifier.fillMaxWidth()
      ) {
        Column(Modifier.padding(12.dp)) {
          Text(
            "Este satélite no transmite SSTV " +
              "analógico ni LRPT, así que aquí no " +
              "hay nada que decodificar.",
            color = TextMuted,
            style = MaterialTheme.typography.labelSmall
          )
          Spacer(Modifier.height(4.dp))
          Text(
            "Para capturarlo: ve a ESCUCHA → SDR " +
              "USB, sintoniza ${
                "%.3f".format(
                  Locale.US, selectedSat.freqMHz
                )
              }" +
              " MHz " +
              "y usa «Grabar I/Q»; luego procesa " +
                "el archivo .cu8 con un " +
                "decodificador SSDV/GFSK externo.",
            color = TextMuted,
            style = MaterialTheme.typography.labelSmall
          )
        }
      }
    } else {
      if (sdrError != null) {
        Text(
          sdrError!!,
          color = Danger,
          style = MaterialTheme.typography.labelSmall
        )
        Spacer(Modifier.height(8.dp))
      }
      Button(
        onClick = {
          if (isRunning) stopSdr() else startSdr()
        },
        modifier = Modifier.fillMaxWidth(),
        colors = ButtonDefaults.buttonColors(
          containerColor =
            if (isRunning) Danger else AccentContainer,
          contentColor =
            if (isRunning) AppBg else Accent
        )
      ) {
        Text(
          if (
            isRunning
          ) "■ Detener recepción"
            else "▶ Iniciar recepción SSTV",
          fontWeight = FontWeight.Bold
        )
      }
    }
```

### SstvScreen.kt, parte 5 de 5

```kotlin
    if (isRunning) {
      Spacer(Modifier.height(8.dp))
      Row(
        horizontalArrangement =
          Arrangement.spacedBy(8.dp)
      ) {
        ConsoleChip(
          if (
            audioEnabled
          ) "Audio activado" else "Audio apagado",
          selected = audioEnabled
        ) { audioEnabled = !audioEnabled }
        ConsoleChip(
          if (
            dopplerEnabled
          ) "Doppler automático" else "Doppler apagado",
          selected = dopplerEnabled,
          accent = Heading
        ) { dopplerEnabled = !dopplerEnabled }
      }

      Spacer(Modifier.height(14.dp))
      Text(
        "Decodificador SSTV",
        color = Heading,
        style = MaterialTheme.typography.labelSmall
      )
      Spacer(Modifier.height(6.dp))
      val state = decoderState
      Text(
        when (state) {
          is SstvDecoderState
            .SearchingVis -> "Buscando encabezado VIS…"
          is SstvDecoderState
            .Decoding ->
              "Decodificando ${state.mode.label} " +
                "— ${(state.progress * 100).toInt()}" +
                "%"
          is SstvDecoderState
            .Complete ->
              "Imagen completa (" +
                "${state.mode.label}) — guardada"
        },
        color = Accent,
        style = MaterialTheme.typography.bodyMedium
      )
      Spacer(Modifier.height(8.dp))

      val (pixels, w, h) = when (state) {
        is SstvDecoderState.Decoding -> Triple(
          state.pixels, state.width, state.height
        )
        is SstvDecoderState.Complete -> Triple(
          state.pixels, state.width, state.height
        )
        else -> Triple(IntArray(320 * 240), 320, 240)
      }
      val bmp =
        remember(pixels.contentHashCode(), w, h) {
        runCatching {
          Bitmap.createBitmap(
            pixels, w, h, Bitmap.Config.ARGB_8888
          )
        }.getOrNull()
      }
      ScreenCard(modifier = Modifier.fillMaxWidth()) {
        if (bmp != null) {
          Image(
            bitmap = bmp.asImageBitmap(),
            contentDescription =
              "Imagen SSTV en recepción",
            modifier = Modifier.fillMaxWidth()
              .aspectRatio(w.toFloat() / h.toFloat())
          )
        }
      }
    }

    if (savedImages.isNotEmpty()) {
      Spacer(Modifier.height(18.dp))
      Text(
        "Imágenes SSTV recibidas",
        color = Heading,
        style = MaterialTheme.typography.labelSmall
      )
      Spacer(Modifier.height(6.dp))
      Column(Modifier.fillMaxWidth()) {
        savedImages.forEach { file ->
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
            Column(Modifier.padding(12.dp)) {
              Row(
                verticalAlignment =
                  Alignment.CenterVertically
              ) {
                if (thumb != null) {
                  Image(
                    bitmap = thumb.asImageBitmap(),
                    contentDescription = null,
                    modifier = Modifier.height(56.dp)
                  )
                  Spacer(Modifier.width(10.dp))
                }
                Column(Modifier.weight(1f)) {
                  Text(
                    file.name,
                    color = Accent,
                    style = MaterialTheme.typography
                      .bodyMedium
                  )
                }
                Button(
                  onClick = { analyzeWithAi(file) },
                  enabled = aiAnalyzing != file.name &&
                    apiKeyStore.getGeminiKey() != null,
                  colors = ButtonDefaults.buttonColors(
                    containerColor = Heading,
                    contentColor = AppBg
                  )
                ) {
                  Text(
                    if (
                      aiAnalyzing == file.name
                    ) "…" else "🤖 IA"
                  )
                }
              }
              aiResults[file.name]?.let {
                Spacer(Modifier.height(6.dp))
                Text(
                  it,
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

    Spacer(Modifier.height(24.dp))
  }
}

private fun sstvImagesDir(
  context: android.content.Context
): File =
  File(context.getExternalFilesDir(null), "sstv")

private fun File.listPngFiles(): List<File> =
  listFiles { f ->
    f.extension == "png"
  }?.sortedByDescending { it.lastModified() }
    ?: emptyList()
```

## MeteorScreen.kt

Capítulo 7. El puesto de los Meteor.

Ruta: `app/…/radio/ui/screens/MeteorScreen.kt`

### MeteorScreen.kt, parte 1 de 8

```kotlin
package com.hj8mec.radio.ui.screens

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout
  .ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3
  .LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.hj8mec.radio.data.MeteorSatellite
import com.hj8mec.radio.data.MeteorSatellites
import com.hj8mec.radio.logging.SessionEvent
import com.hj8mec.radio.logging.SessionLogger
import com.hj8mec.radio.satellite.DopplerPredictor
import com.hj8mec.radio.satellite.PassPredictor
import com.hj8mec.radio.satellite.PassWindow
import com.hj8mec.radio.satellite.SatelliteTracker
import com.hj8mec.radio.satellite.TleRepository
import com.hj8mec.radio.satellite.model.SatelliteTrack
import com.hj8mec.radio.satellite.model.TleRecord
import com.hj8mec.radio.sensors.UsbSdrManager
import com.hj8mec.radio.sensors.meteor.BasebandFile
import com.hj8mec.radio.sensors.meteor.LrptStage
import com.hj8mec.radio.sensors.meteor.LrptStatus
import com.hj8mec.radio.sensors.meteor.MeteorCapture
import com.hj8mec.radio.sensors.meteor.MeteorPicture
import com.hj8mec.radio.sensors.meteor.MsuMrImage
import com.hj8mec.radio.sensors.rtlsdr.RtlSdrDevice
import com.hj8mec.radio.ui.components.ConsoleChip
import com.hj8mec.radio.ui.components.ScreenCard
import com.hj8mec.radio.ui.components.TelemetryPanel
import com.hj8mec.radio.ui.components.TelemetryRow
import com.hj8mec.radio.ui.theme.Accent
import com.hj8mec.radio.ui.theme.AccentContainer
import com.hj8mec.radio.ui.theme.AppBg
import com.hj8mec.radio.ui.theme.CardBg
import com.hj8mec.radio.ui.theme.Danger
import com.hj8mec.radio.ui.theme.Heading
import com.hj8mec.radio.ui.theme.TextMuted
import com.hj8mec.radio.ui.theme.Warning
import com.hj8mec.radio.viewmodel.TrackerUiState
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * Tuner gains offered for reception, in tenths of a dB.
 */
private val METEOR_GAINS =
  intArrayOf(328, 402, 445, 496)
// the "channel" that stands for the colour picture
private const val COLOUR = 0

/**
 * The pictures of one reception or of one decoded
 * recording.
 */
private data class Pictures(
  val image: MsuMrImage, val name: String
)

private data class PassInfo(
  val window: PassWindow, val northbound: Boolean
)

/**
 * Meteor-M LRPT: next passes of the two satellites that
 * are transmitting, live reception with the picture
 * forming on screen, I/Q recording and decoding of
 * those recordings afterwards.
 */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun MeteorScreen(
  uiState: TrackerUiState,
  initialSatelliteId: String? = null,
  onActiveChange: (Boolean) -> Unit = {}
) {
  val context = LocalContext.current
  val scope = rememberCoroutineScope()
  val usbSdrManager =
    remember { UsbSdrManager(context) }
  val sessionLogger =
    remember { SessionLogger(context) }
```

### MeteorScreen.kt, parte 2 de 8

```kotlin
  var satellite by remember {
    mutableStateOf(
      MeteorSatellites.active.firstOrNull {
        it.id == initialSatelliteId
      }
        ?: MeteorSatellites.active.first()
    )
  }
  var frequency by remember(satellite) {
    mutableStateOf(satellite.frequenciesMHz.first())
  }
  var gain by remember { mutableStateOf(402) }
  var recordIq by remember { mutableStateOf(true) }

  var tles by remember {
    mutableStateOf(mapOf<Int, TleRecord>())
  }
  var tleAsked by remember { mutableStateOf(false) }
  var track by remember {
    mutableStateOf<SatelliteTrack?>(null)
  }
  var passes by remember {
    mutableStateOf<List<PassInfo>>(emptyList())
  }
  var dopplerHz by remember {
    mutableStateOf<Double?>(null)
  }

  var capture by remember {
    mutableStateOf<MeteorCapture?>(null)
  }
  var stopping by remember { mutableStateOf(false) }
  var error by remember {
    mutableStateOf<String?>(null)
  }
  var status by remember {
    mutableStateOf<LrptStatus?>(null)
  }
  var spectrum by remember {
    mutableStateOf(FloatArray(0))
  }
  var constellation by remember {
    mutableStateOf(FloatArray(0))
  }
  var health by remember { mutableStateOf("") }

  var pictures by remember {
    mutableStateOf<Pictures?>(null)
  }
  var channel by remember { mutableStateOf(COLOUR) }
  var flip by remember { mutableStateOf(false) }
  var preview by remember {
    mutableStateOf<Bitmap?>(null)
  }
  var revision by remember { mutableStateOf(0) }

  var decodingFile by remember {
    mutableStateOf<File?>(null)
  }
  var decodingProgress by remember {
    mutableStateOf(0f)
  }
  var cancelDecoding by remember {
    mutableStateOf(false)
  }

  var savedImages by remember {
    mutableStateOf(listFiles(imagesDir(context), "png"))
  }
  var recordings by remember {
    mutableStateOf(
      listFiles(recordingsDir(context), "wav")
    )
  }
  var toDelete by remember {
    mutableStateOf<File?>(null)
  }

  fun refreshFiles() {
    savedImages = listFiles(imagesDir(context), "png")
    recordings =
      listFiles(recordingsDir(context), "wav")
  }

  fun start() {
    error = null
    val dev = usbSdrManager.openRtlSdr()
    if (dev == null) {
      usbSdrManager.requestPermission()
      error =
        "No se pudo abrir el SDR. Conéctalo por " +
          "OTG, acepta el permiso USB si aparece y " +
          "vuelve a pulsar."
      return
    }
    if (!dev.open()) {
      error =
        "El dispositivo no respondió como " +
          "RTL2832U con sintonizador R828D."
      dev.close()
      return
    }
    val stamp = SimpleDateFormat(
      "yyyyMMdd_HHmmss", Locale.US
    ).format(Date())
    val name = "${satellite.id}_$stamp"
    val file = if (recordIq) {
      File(
        recordingsDir(context).apply { mkdirs() },
        "${name}_${Math.round(frequency * 1000)}" +
          "kHz_160ksps.wav"
      )
    } else null
    val started = MeteorCapture(
      dev, Math.round(frequency * 1_000_000), gain, file
    )
    try {
      started.start()
    } catch (e: Exception) {
      error =
        "No se pudo iniciar la recepción: ${e.message}"
      dev.close()
      return
    }
    // A satellite going north is received upside down.
    passes
      .firstOrNull {
        it.window.los.time > System.currentTimeMillis()
      }
      ?.let { flip = it.northbound }
    channel = COLOUR
    preview = null
    status = null
    spectrum = FloatArray(0)
    constellation = FloatArray(0)
    pictures = Pictures(started.receiver.image, name)
    capture = started
    sessionLogger.log(
      SessionEvent(
        type = "inicio_recepcion_meteor",
        freqMHz = frequency,
        note = satellite.name
      )
    )
  }
```

### MeteorScreen.kt, parte 3 de 8

```kotlin
  fun stop() {
    val running = capture ?: return
    val shown = pictures
    stopping = true
    scope.launch {
      withContext(Dispatchers.IO) {
        running.stop()
        if (shown != null) savePictures(
          context, shown, flip
        )
      }
      status = running.receiver.status
      capture = null
      stopping = false
      refreshFiles()
      val end = running.receiver.status
      sessionLogger.log(
        SessionEvent(
          type =
            "fin_recepcion_meteor", freqMHz = frequency,
          note =
            "${satellite.name} · ${end.framesGood}" +
              " tramas · ${end.lines} líneas"
        )
      )
    }
  }

  fun decodeRecording(file: File) {
    decodingFile = file
    decodingProgress = 0f
    cancelDecoding = false
    error = null
    status = null
    preview = null
    pictures = null
    channel = COLOUR
    scope.launch {
      val name =
        file.nameWithoutExtension + "_redecodificada"
      try {
        val receiver =
          withContext(Dispatchers.Default) {
          var shownRevision = 0
          BasebandFile.decode(file) { done, receiver ->
            decodingProgress = done.toFloat()
            status = receiver.status
            if (
              receiver.image.revision != shownRevision
            ) {
              shownRevision = receiver.image.revision
              pictures = Pictures(receiver.image, name)
            }
            isActive && !cancelDecoding
          }
        }
        status = receiver.status
        if (receiver.status.segments > 0) {
          pictures = Pictures(receiver.image, name)
          withContext(Dispatchers.IO) {
            savePictures(
              context,
              Pictures(receiver.image, name),
              flip
            )
          }
        } else {
          error = "La grabación no dio ninguna imagen."
        }
      } catch (
        e: kotlinx.coroutines.CancellationException
      ) {
        throw e
      } catch (e: Exception) {
        error = "No se pudo decodificar: ${e.message}"
      }
      decodingFile = null
      refreshFiles()
    }
  }

  // Orbital elements of both satellites.
  LaunchedEffect(Unit) {
    runCatching {
      TleRepository(context).fetchByCatalogIds(
        MeteorSatellites.active.map { it.noradId }
      )
    }
      .onSuccess { list ->
        tles = list.associateBy { it.noradId }
      }
    tleAsked = true
  }

  val tle = tles[satellite.noradId]
  val fix = uiState.geoFix

  LaunchedEffect(tle, fix, satellite) {
    track = null
    if (
      tle == null || fix == null
    ) return@LaunchedEffect
    val tracker = SatelliteTracker()
    while (true) {
      track = tracker
        .track(
          listOf(tle),
          fix.latDeg,
          fix.lonDeg,
          fix.altMeters
        )
        .firstOrNull()
      delay(1000)
    }
  }

  LaunchedEffect(tle, fix, satellite) {
    passes = emptyList()
    if (
      tle == null || fix == null
    ) return@LaunchedEffect
    while (true) {
      passes = PassPredictor.passes(
        tle,
        fix.latDeg,
        fix.lonDeg,
        fix.altMeters,
        hours = 36
      )
        .filter {
          it.los.time > System.currentTimeMillis()
        }
        .take(5)
        .map { window ->
          val ground = PassPredictor.groundTrack(
            tle,
            from = window.maxTime,
            minutes = 2,
            stepSec = 60
          )
          PassInfo(
            window,
            ground.size > 1 &&
              ground.last().latDeg > ground
                .first().latDeg
          )
        }
      delay(120_000)
    }
  }
```

### MeteorScreen.kt, parte 4 de 8

```kotlin
  // Doppler from the orbit, once a second. Without it
  // the demodulator still searches a few kHz.
  LaunchedEffect(capture, tle, fix) {
    val running = capture
    dopplerHz = null
    if (
      running == null || tle == null || fix == null
    ) return@LaunchedEffect
    val predictor = DopplerPredictor(
      tle, fix.latDeg, fix.lonDeg, fix.altMeters
    )
    while (true) {
      val aim = withContext(Dispatchers.Default) {
        predictor.aim(
          frequency * 1_000_000,
          System.currentTimeMillis()
        )
      }
      running.setDoppler(aim.shiftHz, aim.rateHzPerSec)
      dopplerHz = aim.shiftHz
      delay(1000)
    }
  }

  // Screen refresh while receiving, and a copy of the
  // pictures every half minute.
  LaunchedEffect(capture) {
    val running = capture ?: return@LaunchedEffect
    var ticks = 0
    var savedRevision = 0
    while (true) {
      delay(500)
      status = running.receiver.status
      spectrum = running.spectrum
      constellation = running.receiver.constellation()
      health = buildString {
        if (running.streamLost) append(
          "El SDR dejó de entregar datos (¿cable " +
            "OTG?). Detén y vuelve a iniciar. "
        )
        running.recordingError?.let {
          append("La grabación se detuvo: $it. ")
        }
        if (running.droppedBlocks > 0) append(
          "El teléfono perdió " +
            "${running.droppedBlocks} bloques: " +
            "cierra otras apps. "
        )
        if (running.recordedBytes > 0) append(
          "Grabados " +
            "${running.recordedBytes / 1_000_000} " +
            "MB."
        )
      }
      val shown = pictures
      if (
        ++ticks % 60 == 0 && shown != null &&
          shown.image.revision != savedRevision
      ) {
        savedRevision = shown.image.revision
        withContext(Dispatchers.IO) {
          savePictures(context, shown, flip)
        }
        savedImages =
          listFiles(imagesDir(context), "png")
      }
    }
  }

  // The preview is redrawn when there is something new,
  // a few seconds apart at most.
  LaunchedEffect(pictures) {
    val shown = pictures ?: return@LaunchedEffect
    while (true) {
      revision = shown.image.revision
      delay(2500)
    }
  }
  LaunchedEffect(pictures, revision, channel, flip) {
    val shown = pictures ?: return@LaunchedEffect
    preview = withContext(Dispatchers.Default) {
      renderPreview(shown.image, channel, flip)
    }
  }

  val busy = capture != null || decodingFile != null
  LaunchedEffect(busy) { onActiveChange(busy) }

  val latestCapture by rememberUpdatedState(capture)
  val latestPictures by rememberUpdatedState(pictures)
  val latestFlip by rememberUpdatedState(flip)
  DisposableEffect(Unit) {
    onDispose {
      val running = latestCapture
      val shown = latestPictures
      val turned = latestFlip
      cancelDecoding = true
      if (running != null) {
        // Leaving the screen: close the recording and
        // keep the pictures, off the UI thread.
        Thread {
          running.stop()
          if (shown != null) savePictures(
            context.applicationContext, shown, turned
          )
        }.start()
      }
    }
  }

  Column(
    modifier = Modifier.fillMaxSize().background(AppBg)
      .verticalScroll(rememberScrollState())
      .padding(16.dp)
  ) {
    com.hj8mec.radio.ui.components.ScreenHeader(
      "Meteor-M",
      "Imágenes de la Tierra por LRPT, 137 MHz"
    )
    Spacer(Modifier.height(10.dp))

    FlowRow(
      horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
      MeteorSatellites.active.forEach { sat ->
        ConsoleChip(
          sat.name, selected = sat.id == satellite.id
        ) { if (!busy) satellite = sat }
      }
    }
    Spacer(Modifier.height(8.dp))
    SatelliteCard(satellite)

    Spacer(Modifier.height(10.dp))
    PassesCard(
      passes,
      hasFix = fix != null,
      hasTle = tle != null,
      tleAsked = tleAsked
    )

    val now = track
    if (now != null && now.elevationDeg > 0) {
      Spacer(Modifier.height(10.dp))
      TelemetryPanel(
        title = "Sobre el horizonte",
        rows = buildList {
          add(
            TelemetryRow(
              "Elevación",
              "%.1f°".format(
                Locale.US, now.elevationDeg
              ),
              Accent
            )
          )
          add(
            TelemetryRow(
              "Acimut",
              "%.1f°".format(Locale.US, now.azimuthDeg)
            )
          )
          dopplerHz?.let {
            add(
              TelemetryRow(
                "Doppler aplicado",
                "%+.0f Hz".format(Locale.US, it),
                Heading
              )
            )
          }
        },
        modifier = Modifier.fillMaxWidth()
      )
    }

    Spacer(Modifier.height(14.dp))
    Text(
      "Frecuencia",
      color = Heading,
      style = MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(6.dp))
    FlowRow(
      horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
      satellite.frequenciesMHz
        .forEachIndexed { index, mhz ->
        val label = "%.3f MHz".format(
          Locale.US, mhz
        ) + if (
          index == 0
        ) " (habitual)" else " (respaldo)"
        ConsoleChip(
          label, selected = frequency == mhz
        ) { if (!busy) frequency = mhz }
      }
    }
    Spacer(Modifier.height(8.dp))
    Text(
      "Ganancia del SDR",
      color = Heading,
      style = MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(6.dp))
    FlowRow(
      horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
      METEOR_GAINS.forEach { value ->
        ConsoleChip(
          "%.1f dB".format(Locale.US, value / 10.0),
          selected = gain == value
        ) { if (!busy) gain = value }
      }
    }
    Spacer(Modifier.height(8.dp))
    ConsoleChip(
      if (
        recordIq
      ) "Grabar I/Q: sí" else "Grabar I/Q: no",
      selected = recordIq,
      accent = Heading
    ) {
      if (!busy) recordIq = !recordIq
    }
    if (recordIq) {
      val free = remember(recordings, busy) {
        (
          context.getExternalFilesDir(null)?.usableSpace
            ?: 0L
        ) / 1_000_000
      }
      Text(
        "Unos ${
            MeteorCapture.BYTES_PER_MINUTE / 1_000_000
          }" +
          " MB por minuto (un pase de 12 minutos, " +
          "unos ${
              MeteorCapture
                .BYTES_PER_MINUTE * 12 / 1_000_000
            }" +
            " MB). Libres: $free MB. " +
          "Con la grabación puedes volver a " +
            "decodificar el pase aquí o en SatDump.",
        color = TextMuted, style =
          MaterialTheme.typography.labelSmall
      )
    }
```

### MeteorScreen.kt, parte 5 de 8

```kotlin
    Spacer(Modifier.height(12.dp))
    error?.let {
      Text(
        it,
        color = Danger,
        style = MaterialTheme.typography.labelSmall
      )
      Spacer(Modifier.height(8.dp))
    }
    Button(
      onClick = {
        if (capture != null) stop() else start()
      },
      enabled = !stopping && decodingFile == null,
      modifier = Modifier.fillMaxWidth(),
      colors = ButtonDefaults.buttonColors(
        containerColor = if (
          capture != null
        ) Danger else AccentContainer,
        contentColor =
          if (capture != null) AppBg else Accent
      )
    ) {
      Text(
        when {
          stopping -> "Cerrando y guardando…"
          capture != null -> "■ Detener y guardar"
          else -> "▶ Capturar imagen"
        },
        fontWeight = FontWeight.Bold
      )
    }

    decodingFile?.let { file ->
      Spacer(Modifier.height(10.dp))
      Text(
        "Decodificando ${file.name}",
        color = Heading,
        style = MaterialTheme.typography.labelSmall
      )
      LinearProgressIndicator(
        progress = { decodingProgress },
        modifier = Modifier.fillMaxWidth()
      )
      TextButton(onClick = { cancelDecoding = true }) {
        Text("Cancelar")
      }
    }

    status?.let {
      Spacer(Modifier.height(12.dp))
      ReceptionCard(it)
    }
    if (capture != null) {
      if (health.isNotEmpty()) {
        Spacer(Modifier.height(6.dp))
        Text(
          health,
          color = Warning,
          style = MaterialTheme.typography.labelSmall
        )
      }
      Spacer(Modifier.height(8.dp))
      Row(
        horizontalArrangement =
          Arrangement.spacedBy(8.dp)
      ) {
        ScreenCard(Modifier.weight(1f)) {
          SpectrumPlot(spectrum)
        }
        ScreenCard { ConstellationPlot(constellation) }
      }
      Text(
        "Izquierda: la señal es una meseta ancha " +
          "en el centro, no una línea. Derecha: " +
          "cuatro " +
          "grupos de puntos separados significan " +
            "buena señal.",
        color = TextMuted, style =
          MaterialTheme.typography.labelSmall
      )
    }

    val shown = pictures
    if (shown != null && (status?.segments ?: 0) > 0) {
      Spacer(Modifier.height(14.dp))
      Text(
        "Imagen",
        color = Heading,
        style = MaterialTheme.typography.labelSmall
      )
      Spacer(Modifier.height(6.dp))
      FlowRow(
        horizontalArrangement =
          Arrangement.spacedBy(8.dp)
      ) {
        if (shown.image.colourChannels() != null) {
          ConsoleChip(
            "Color falso", selected = channel == COLOUR
          ) { channel = COLOUR }
        }
        shown.image.apids.forEach { apid ->
          ConsoleChip(
            "APID $apid", selected = channel == apid
          ) { channel = apid }
        }
        ConsoleChip(
          "Girar 180°",
          selected = flip,
          accent = Heading
        ) { flip = !flip }
      }
      if (channel != COLOUR) {
        Text(
          MsuMrImage.channelName(channel),
          color = TextMuted,
          style = MaterialTheme.typography.labelSmall
        )
      }
      preview?.let { bmp ->
        Spacer(Modifier.height(6.dp))
        ScreenCard(Modifier.fillMaxWidth()) {
          Image(
            bitmap = bmp.asImageBitmap(),
            contentDescription =
              "Imagen Meteor en recepción",
            contentScale = ContentScale.FillWidth,
            modifier = Modifier.fillMaxWidth()
              .aspectRatio(
                bmp.width.toFloat() / bmp.height
              )
          )
        }
      }
      if (capture == null && decodingFile == null) {
        Spacer(Modifier.height(6.dp))
        Button(
          onClick = {
            scope.launch {
              withContext(Dispatchers.IO) {
                savePictures(context, shown, flip)
              }
              refreshFiles()
            }
          },
          modifier = Modifier.fillMaxWidth(),
          colors = ButtonDefaults.buttonColors(
            containerColor = Heading,
            contentColor = AppBg
          )
        ) {
          Text(
            "Volver a guardar (con el giro actual)",
            fontWeight = FontWeight.Bold
          )
        }
      }
    }

    Spacer(Modifier.height(14.dp))
    AntennaCard()

    if (savedImages.isNotEmpty()) {
      Spacer(Modifier.height(18.dp))
      Text(
        "Imágenes guardadas (PNG a resolución " +
          "completa)",
        color = Heading,
        style = MaterialTheme.typography.labelSmall
      )
      savedImages.forEach { file ->
        FileCard(file, thumbnail = true) {
          TextButton(
            onClick = {
              shareFile(context, file, "image/png")
            }
          ) { Text("Compartir") }
          TextButton(
            onClick = { toDelete = file },
            enabled = !busy
          ) { Text("Borrar", color = Danger) }
        }
      }
    }

    if (recordings.isNotEmpty()) {
      Spacer(Modifier.height(18.dp))
      Text(
        "Grabaciones I/Q",
        color = Heading,
        style = MaterialTheme.typography.labelSmall
      )
      Text(
        friendlyStoragePath(recordingsDir(context)),
        color = TextMuted,
        style = MaterialTheme.typography.labelSmall
      )
      recordings.forEach { file ->
        FileCard(file, thumbnail = false) {
          TextButton(
            onClick = { decodeRecording(file) },
            enabled = !busy
          ) { Text("Decodificar") }
          TextButton(
            onClick = {
              shareFile(context, file, "audio/wav")
            },
            enabled = !busy
          ) { Text("Compartir") }
          TextButton(
            onClick = { toDelete = file },
            enabled = !busy
          ) { Text("Borrar", color = Danger) }
        }
      }
    }
    Spacer(Modifier.height(24.dp))
  }
```

### MeteorScreen.kt, parte 6 de 8

```kotlin
  toDelete?.let { file ->
    AlertDialog(
      onDismissRequest = { toDelete = null },
      title = { Text("¿Borrar el archivo?") },
      text = {
        Text("${file.name}\n\nNo se puede recuperar.")
      },
      confirmButton = {
        TextButton(
          onClick = {
            file.delete(); toDelete = null;
            refreshFiles()
          }
        ) { Text("Borrar") }
      },
      dismissButton = {
        TextButton(onClick = { toDelete = null }) {
          Text("Conservar")
        }
      }
    )
  }
}

@Composable
private fun InfoCard(content: @Composable () -> Unit) {
  Card(
    colors =
      CardDefaults.cardColors(containerColor = CardBg),
    modifier = Modifier.fillMaxWidth()
  ) {
    Column(Modifier.padding(12.dp)) { content() }
  }
}

@Composable
private fun SatelliteCard(satellite: MeteorSatellite) {
  InfoCard {
    Text(
      satellite.name,
      color = Accent,
      fontWeight = FontWeight.Bold,
      style = MaterialTheme.typography.bodyLarge
    )
    Text(
      "NORAD ${satellite.noradId} · LRPT OQPSK · " +
        "72 000 símbolos/s",
      color = Warning, style =
        MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(4.dp))
    Text(
      satellite.notes,
      color = TextMuted,
      style = MaterialTheme.typography.labelSmall
    )
    Text(
      "Estado comprobado el " +
        "${MeteorSatellites.CHECKED_ON}. El " +
        "operador cambia frecuencia y canales sin " +
        "avisar.",
      color = TextMuted, style =
        MaterialTheme.typography.labelSmall
    )
  }
}

@Composable
private fun PassesCard(
  passes: List<PassInfo>,
  hasFix: Boolean,
  hasTle: Boolean,
  tleAsked: Boolean
) {
  InfoCard {
    Text(
      "Próximos pases (hora local)",
      color = Heading,
      style = MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(4.dp))
    val format = remember {
      SimpleDateFormat("EEE d · HH:mm", Locale("es"))
    }
    val hour =
      remember { SimpleDateFormat("HH:mm", Locale.US) }
    when {
      !hasTle && tleAsked -> Text(
        "Sin elementos orbitales: conecta a " +
          "internet y vuelve a abrir esta pantalla.",
        color = Warning, style =
          MaterialTheme.typography.labelSmall
      )
      !hasFix -> Text(
        "Esperando la ubicación…",
        color = TextMuted,
        style = MaterialTheme.typography.labelSmall
      )
      passes.isEmpty() -> Text(
        "Calculando…",
        color = TextMuted,
        style = MaterialTheme.typography.labelSmall
      )
      else -> passes.forEach { pass ->
        val elevation = pass.window.maxElevationDeg
        val quality = when {
          elevation >= 40 -> "muy bueno"
          elevation >= 20 -> "bueno"
          else -> "bajo"
        }
        Text(
          "${format.format(pass.window.aos)}–" +
            "${hour.format(pass.window.los)} · máx. " +
            "%.0f° ($quality) · "
            .format(Locale.US, elevation) +
            if (
              pass.northbound
            ) "hacia el norte" else "hacia el sur",
          color =
            if (elevation >= 20) Accent else TextMuted,
          style = MaterialTheme.typography.bodySmall
        )
      }
    }
  }
}

@Composable
private fun ReceptionCard(status: LrptStatus) {
  InfoCard {
    Text(
      status.stage.label,
      color = if (
        status.stage == LrptStage.IMAGE
      ) Accent else Warning,
      fontWeight = FontWeight.Bold, style =
        MaterialTheme.typography.bodyLarge
    )
    Spacer(Modifier.height(4.dp))
    LinearProgressIndicator(
      progress = {
        ((status.snrDb - 2.0) / 12.0).toFloat()
          .coerceIn(0f, 1f)
      },
      modifier = Modifier.fillMaxWidth().height(8.dp),
      color = if (status.snrDb >= 5) Accent else Warning
    )
    Text(
      "Señal/ruido %.1f dB (solo ruido ≈ 2,4; en " +
        "simulación basta con ≈ 4,5) · portadora " +
        "%+.0f Hz"
        .format(
          Locale.US, status.snrDb, status.carrierHz
        ),
      color = TextMuted, style =
        MaterialTheme.typography.labelSmall
    )
    Text(
      "Tramas buenas ${status.framesGood} · " +
        "perdidas ${status.framesBad} · bytes " +
        "corregidos ${status.correctedBytes}",
      color = TextMuted, style =
        MaterialTheme.typography.labelSmall
    )
    Text(
      "Líneas ${status.lines * 8} · canales ${
          if (
            status.apids.isEmpty()
          ) "—" else status.apids.joinToString(", ")
        }",
      color = TextMuted, style =
        MaterialTheme.typography.labelSmall
    )
  }
}
```

### MeteorScreen.kt, parte 7 de 8

```kotlin
@Composable
private fun SpectrumPlot(spectrum: FloatArray) {
  Canvas(
    Modifier.fillMaxWidth().height(120.dp).padding(4.dp)
  ) {
    if (spectrum.isEmpty()) return@Canvas
    val sorted = spectrum.sortedArray()
    val floor = sorted[sorted.size / 10] - 3f
    val span = maxOf(25f, sorted.last() - floor)
    val path = Path()
    spectrum.forEachIndexed { index, db ->
      val x = size.width * index / (spectrum.size - 1)
      val y = size.height * (
        1f - ((db - floor) / span).coerceIn(0f, 1f)
      )
      if (index == 0) path.moveTo(x, y) else path
        .lineTo(x, y)
    }
    drawPath(path, Accent, style = Stroke(width = 1.5f))
    drawLine(
      TextMuted.copy(alpha = 0.4f),
      Offset(size.width / 2, 0f),
      Offset(size.width / 2, size.height)
    )
  }
}

@Composable
private fun ConstellationPlot(points: FloatArray) {
  Canvas(Modifier.size(128.dp).padding(4.dp)) {
    val centre = Offset(size.width / 2, size.height / 2)
    drawLine(
      TextMuted.copy(alpha = 0.4f),
      Offset(0f, centre.y),
      Offset(size.width, centre.y)
    )
    drawLine(
      TextMuted.copy(alpha = 0.4f),
      Offset(centre.x, 0f),
      Offset(centre.x, size.height)
    )
    val scale = size.width / 4.4f
    var k = 0
    while (k + 1 < points.size) {
      drawCircle(
        Accent,
        radius = 2f,
        center = Offset(
          centre.x + points[k] * scale,
          centre.y - points[k + 1] * scale
        )
      )
      k += 2
    }
  }
}

@Composable
private fun AntennaCard() {
  InfoCard {
    Text(
      "Para que salga la imagen",
      color = Heading,
      style = MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(4.dp))
    Text(
      "• Antena para 137 MHz: un dipolo en V es " +
        "suficiente (dos varillas de unos 53 cm, " +
        "abiertas 120°, " +
        "horizontales y con la V orientada en la " +
          "línea norte–sur) o una QFH. La antena de " +
          "2 m o de 70 cm " +
        "rinde mucho peor.\n" +
        "• Al aire libre, con cielo despejado " +
          "hacia el pase y lejos del cargador y de " +
          "equipos que hagan ruido.\n" +
        "• Elige pases de 20° o más. Empieza " +
          "antes de que el satélite salga.\n" +
        "• Deja la app en primer plano durante " +
          "todo el pase.\n" +
        "• Esta recepción es nueva: se probó con " +
          "señal simulada, todavía no con un pase " +
          "real. Deja " +
        "«Grabar I/Q» activado.",
      color = TextMuted, style =
        MaterialTheme.typography.labelSmall
    )
  }
}

@Composable
private fun FileCard(
  file: File,
  thumbnail: Boolean,
  actions: @Composable () -> Unit
) {
  Card(
    colors =
      CardDefaults.cardColors(containerColor = CardBg),
    modifier =
      Modifier.fillMaxWidth().padding(vertical = 4.dp)
  ) {
    Column(Modifier.padding(10.dp)) {
      Row {
        if (thumbnail) {
          val thumb =
            remember(file, file.lastModified()) {
            runCatching {
              BitmapFactory.decodeFile(
                file.absolutePath,
                BitmapFactory.Options()
                  .apply { inSampleSize = 16 }
              )
            }.getOrNull()
          }
          if (thumb != null) {
            Image(
              bitmap = thumb.asImageBitmap(),
              contentDescription = null,
              modifier = Modifier.size(64.dp)
            )
            Spacer(Modifier.width(10.dp))
          }
        }
        Column(Modifier.weight(1f)) {
          Text(
            file.name,
            color = Accent,
            style = MaterialTheme.typography.bodySmall
          )
          Text(
            "%.1f MB".format(
              Locale.US, file.length() / 1_000_000.0
            ),
            color = TextMuted, style =
              MaterialTheme.typography.labelSmall
          )
        }
      }
      Row { actions() }
    }
  }
}
```

### MeteorScreen.kt, parte 8 de 8

```kotlin
private fun imagesDir(context: Context): File =
  File(context.getExternalFilesDir(null), "meteor")

private fun recordingsDir(context: Context): File =
  File(context.getExternalFilesDir(null), "meteor_iq")

private fun listFiles(
  dir: File, extension: String
): List<File> =
  dir.listFiles { f -> f.extension == extension }
    ?.sortedByDescending { it.lastModified() }
    ?: emptyList()

private fun render(
  image: MsuMrImage, channel: Int, flip: Boolean
): MeteorPicture? =
  if (channel == COLOUR) image.renderColour(flip)
    ?: image.apids.firstOrNull()
      ?.let { image.render(it, flip) }
  else image.render(channel, flip)

/**
 * Half size: a whole pass is taller than the largest
 * picture a phone can draw.
 */
private fun renderPreview(
  image: MsuMrImage, channel: Int, flip: Boolean
): Bitmap? = runCatching {
  val picture =
    render(image, channel, flip) ?: return null
  val full = Bitmap.createBitmap(
    picture.argb,
    picture.width,
    picture.height,
    Bitmap.Config.ARGB_8888
  )
  Bitmap.createScaledBitmap(
    full,
    picture.width / 2,
    maxOf(1, picture.height / 2),
    true
  )
}.getOrNull()

/**
 * One PNG per channel plus the colour one, over the
 * files of the same reception.
 */
@Synchronized
private fun savePictures(
  context: Context, pictures: Pictures, flip: Boolean
) {
  if (pictures.image.segments == 0) return
  val dir = imagesDir(context).apply { mkdirs() }
  fun save(picture: MeteorPicture?, suffix: String) {
    if (picture == null) return
    runCatching {
      val bitmap = Bitmap.createBitmap(
        picture.argb,
        picture.width,
        picture.height,
        Bitmap.Config.ARGB_8888
      )
      File(dir, "${pictures.name}_$suffix.png")
        .outputStream()
        .use {
          bitmap.compress(
            Bitmap.CompressFormat.PNG, 100, it
          )
        }
      bitmap.recycle()
    }
  }
  save(pictures.image.renderColour(flip), "color")
  pictures.image.apids.forEach {
    save(pictures.image.render(it, flip), "APID$it")
  }
}
```

## RepeaterScreen.kt

Capítulo 7. Repetidores de voz.

Ruta: `app/…/radio/ui/screens/RepeaterScreen.kt`

### RepeaterScreen.kt, parte 1 de 4

```kotlin
package com.hj8mec.radio.ui.screens

import androidx.compose.foundation.background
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
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.hj8mec.radio.data.RepeaterSatellite
import com.hj8mec.radio.data.RepeaterSatelliteData
import com.hj8mec.radio.logging.SessionEvent
import com.hj8mec.radio.logging.SessionLogger
import com.hj8mec.radio.satellite.ManualTleFallbacks
import com.hj8mec.radio.satellite.PassPredictor
import com.hj8mec.radio.satellite.SatelliteTracker
import com.hj8mec.radio.satellite.TleRepository
import com.hj8mec.radio.satellite.model.SatelliteTrack
import com.hj8mec.radio.satellite.model.TleRecord
import com.hj8mec.radio.sensors.LiveAudioPlayer
import com.hj8mec.radio.sensors.UsbSdrManager
import com.hj8mec.radio.sensors.WavRecorder
import com.hj8mec.radio.sensors.ai.ApiKeyStore
import com.hj8mec.radio.sensors.ai.GeminiClient
import com.hj8mec.radio.sensors.demod.AnalogDemodulator
import com.hj8mec.radio.sensors.demod.ChannelBandwidth
import com.hj8mec.radio.sensors.demod.DemodMode
import com.hj8mec.radio.sensors.rtlsdr.RtlSdrDevice
import com.hj8mec.radio.sensors.sstv.Doppler
import com.hj8mec.radio.ui.components.AimIndicator
import com.hj8mec.radio.ui.components.ConsoleChip
import com.hj8mec.radio.ui.theme.Warning
import com.hj8mec.radio.ui.theme.Danger
import com.hj8mec.radio.ui.theme.Heading
import com.hj8mec.radio.ui.theme.Accent
import com.hj8mec.radio.ui.theme.AccentContainer
import com.hj8mec.radio.ui.theme.CardBg
import com.hj8mec.radio.ui.theme.AppBg
import com.hj8mec.radio.ui.theme.TextMuted
import com.hj8mec.radio.viewmodel.TrackerUiState
import kotlinx.coroutines.launch
import java.io.File
import java.text.SimpleDateFormat
import java.util.Locale

private const val REPEATER_SDR_SAMPLE_RATE = 1_024_000
private const val REPEATER_AUDIO_RATE = 32_000

/**
 * FM repeater satellites (SO-50, AO-123, PO-101, the
 * ISS's crew-radio repeater): live SGP4 tracking with a
 * compact aim indicator to physically point the antenna
 * while listening, downlink tuned with continuous
 * automatic Doppler correction, and audio
 * capture/recording so a pass can be reviewed afterward
 * instead of only heard live.
 */
@OptIn(
  androidx.compose.foundation.layout
    .ExperimentalLayoutApi::class
)
@Composable
fun RepeaterScreen(
  uiState: TrackerUiState,
  initialSatelliteId: String? = null,
  onActiveChange: (Boolean) -> Unit = {}
) {
  val context = LocalContext.current
  val usbSdrManager =
    remember { UsbSdrManager(context) }
  val sessionLogger =
    remember { SessionLogger(context) }
  val apiKeyStore = remember { ApiKeyStore(context) }
  val coroutineScope = rememberCoroutineScope()

  var selectedSat by remember {
    mutableStateOf(
      RepeaterSatelliteData.satellites.firstOrNull {
        it.id == initialSatelliteId
      }
        ?: RepeaterSatelliteData.satellites.first()
    )
  }
  var tleCache by remember {
    mutableStateOf(mapOf<Int, TleRecord>())
  }
  var track by remember {
    mutableStateOf<SatelliteTrack?>(null)
  }
  var dopplerHz by remember { mutableStateOf(0.0) }
  var nextAos by remember {
    mutableStateOf<java.util.Date?>(null)
  }

  var sdrDevice by remember {
    mutableStateOf<RtlSdrDevice?>(null)
  }
  var isRunning by remember { mutableStateOf(false) }
  var sdrError by remember {
    mutableStateOf<String?>(null)
  }
  var analogDemod by remember {
    mutableStateOf<AnalogDemodulator?>(null)
  }
  var audioPlayer by remember {
    mutableStateOf<LiveAudioPlayer?>(null)
  }
  var audioEnabled by remember { mutableStateOf(true) }
  var dopplerEnabled by remember {
    mutableStateOf(true)
  }
  var signalDb by remember { mutableStateOf(-90f) }
  var squelchOpen by remember { mutableStateOf(true) }
  // Starts fully open (0 = always passes audio through)
  // so pressing "audio on" always lets you hear
  // *something* — SDR hiss included — as a sanity check
  // that the pipeline is alive, same default as
  // ESCUCHA. A closed squelch on pure noise is correct
  // behavior, but silence with no visible squelch
  // control looked exactly like broken audio.
  var squelchLevel by remember {
    mutableFloatStateOf(0f)
  }
  // These are LEO downlinks with no ground preamp —
  // starting at max gain gets the most out of a weak,
  // Doppler-shifted signal. RepeaterScreen previously
  // hardcoded a mid gain with no way to raise it, which
  // left users stuck hearing only noise floor with no
  // way to fix it from the UI.
  var manualGain by remember { mutableStateOf(true) }
  var gainIndex by remember {
    mutableStateOf(
      RtlSdrDevice.GAIN_VALUES_TENTH_DB.size - 1
    )
  }
```

### RepeaterScreen.kt, parte 2 de 4

```kotlin
  var wavRecorder by remember {
    mutableStateOf<WavRecorder?>(null)
  }
  var isRecording by remember { mutableStateOf(false) }
  var recordings by remember {
    mutableStateOf(
      repeaterAudioDir(context).listWavFiles()
    )
  }
  var aiResults by remember {
    mutableStateOf(mapOf<String, String>())
  }
  var aiAnalyzing by remember {
    mutableStateOf<String?>(null)
  }

  fun stopSdr() {
    isRunning = false
    if (isRecording) {
      runCatching { wavRecorder?.close() }
      wavRecorder = null
      isRecording = false
      recordings =
        repeaterAudioDir(context).listWavFiles()
    }
    sdrDevice?.close()
    sdrDevice = null
    audioPlayer?.release()
    audioPlayer = null
    analogDemod = null
    sessionLogger.log(
      SessionEvent(
        type = "fin_recepcion_repetidor",
        freqMHz = selectedSat.downlinkMHz
      )
    )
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
    dev.setSampleRate(REPEATER_SDR_SAMPLE_RATE)
    dev.setCenterFrequency(
      (selectedSat.downlinkMHz * 1_000_000).toLong()
    )
    dev.setAgcMode(!manualGain)
    dev.setGain(
      manualGain,
      RtlSdrDevice.GAIN_VALUES_TENTH_DB[gainIndex]
    )
    sdrDevice = dev
    analogDemod = AnalogDemodulator(
      sampleRateHz = REPEATER_SDR_SAMPLE_RATE,
      audioRateHz = REPEATER_AUDIO_RATE
    ).apply {
      setMode(DemodMode.NFM)
      setBandwidth(ChannelBandwidth.NORMAL)
      squelch = squelchLevel
    }
    audioPlayer = LiveAudioPlayer(REPEATER_AUDIO_RATE)
    isRunning = true
    sessionLogger.log(
      SessionEvent(
        type = "inicio_recepcion_repetidor", freqMHz =
          selectedSat.downlinkMHz,
        note = selectedSat.name,
        gainDb = if (
          manualGain
        ) RtlSdrDevice.GAIN_VALUES_TENTH_DB[
          gainIndex
        ] / 10.0 else null
      )
    )
  }

  fun toggleRecording() {
    if (isRecording) {
      isRecording = false
      runCatching { wavRecorder?.close() }
      wavRecorder = null
      recordings =
        repeaterAudioDir(context).listWavFiles()
      sessionLogger.log(
        SessionEvent(type = "fin_grabacion_repetidor")
      )
    } else {
      val dir =
        repeaterAudioDir(context).apply { mkdirs() }
      val name =
        "${selectedSat.id}_${
            SimpleDateFormat(
              "yyyyMMdd_HHmmss", Locale.US
            ).format(java.util.Date())
          }" +
          ".wav"
      wavRecorder = WavRecorder(
        File(dir, name), REPEATER_AUDIO_RATE
      )
      isRecording = true
      sessionLogger.log(
        SessionEvent(
          type = "inicio_grabacion_repetidor",
          fileName = name,
          freqMHz = selectedSat.downlinkMHz,
          note = selectedSat.name
        )
      )
    }
  }

  fun analyzeWithAi(file: File) {
    val key = apiKeyStore.getGeminiKey() ?: return
    aiAnalyzing = file.name
    coroutineScope.launch {
      val result = GeminiClient(key).analyzeAudio(
        file,
        "Transcribe y describe brevemente lo que " +
          "se escucha en esta grabación de un " +
          "repetidor FM satelital de " +
          "radioaficionados. Responde en español."
      )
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
```

### RepeaterScreen.kt, parte 3 de 4

```kotlin
  LaunchedEffect(selectedSat.noradId) {
    val id =
      selectedSat.noradId ?: return@LaunchedEffect
    if (tleCache.containsKey(id)) return@LaunchedEffect
    runCatching {
      TleRepository(context)
        .fetchByCatalogIds(listOf(id)).firstOrNull()
    }
      .onSuccess { tle ->
        val resolved =
          tle ?: ManualTleFallbacks.byNoradId[id]
        if (resolved != null) tleCache =
          tleCache + (id to resolved)
      }
      .onFailure {
        ManualTleFallbacks.byNoradId[id]?.let {
          fallback ->
          tleCache = tleCache + (id to fallback)
        }
      }
  }

  LaunchedEffect(
    tleCache, uiState.geoFix, selectedSat
  ) {
    val tle = selectedSat.noradId?.let { tleCache[it] }
    val fix = uiState.geoFix
    if (tle == null || fix == null) {
      track = null
      return@LaunchedEffect
    }
    val tracker = SatelliteTracker()
    while (true) {
      val t = tracker
        .track(
          listOf(tle),
          fix.latDeg,
          fix.lonDeg,
          fix.altMeters
        )
        .firstOrNull()
      track = t
      if (t != null) {
        dopplerHz = Doppler.shiftHz(
          selectedSat.downlinkMHz * 1_000_000.0,
          t.rangeRateKmSec
        )
        if (
          dopplerEnabled && isRunning
        ) analogDemod?.setTuneOffset(dopplerHz)
      }
      kotlinx.coroutines.delay(1000)
    }
  }

  // Next-pass ETA — these satellites are below the
  // horizon most of the day, so "cuándo" matters as
  // much as "dónde". Recomputed once a minute, not
  // continuously.
  LaunchedEffect(
    tleCache, uiState.geoFix, selectedSat
  ) {
    val tle = selectedSat.noradId?.let { tleCache[it] }
    val fix = uiState.geoFix
    if (tle == null || fix == null) {
      nextAos = null
      return@LaunchedEffect
    }
    while (true) {
      nextAos =
        if ((track?.elevationDeg ?: -1.0) > 0.0) {
        null
      } else {
        PassPredictor.nextAos(
          tle, fix.latDeg, fix.lonDeg, fix.altMeters
        )
      }
      kotlinx.coroutines.delay(60_000)
    }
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

  LaunchedEffect(isRunning, sdrDevice) {
    val dev = sdrDevice
    if (isRunning && dev != null) {
      dev.samples(chunkSize = 32768).collect { bytes ->
        val demod = analogDemod ?: return@collect
        val pcm = demod.process(bytes)
        signalDb = demod.signalDb
        squelchOpen = demod.squelchOpen
        if (pcm.isEmpty()) return@collect
        if (audioEnabled) audioPlayer?.write(pcm)
        if (isRecording) wavRecorder?.write(
          pcm, pcm.size
        )
      }
    }
  }

  LaunchedEffect(isRunning) {
    onActiveChange(isRunning)
  }

  DisposableEffect(Unit) {
    onDispose {
      runCatching { wavRecorder?.close() }
      sdrDevice?.close()
      audioPlayer?.release()
    }
  }

  Column(
    modifier = Modifier
      .fillMaxSize()
      .background(AppBg)
      .verticalScroll(rememberScrollState())
      .padding(16.dp),
    horizontalAlignment = Alignment.CenterHorizontally
  ) {
    com.hj8mec.radio.ui.components.ScreenHeader(
      "Repetidores",
      "Voz FM por satélite con Doppler automático"
    )
    Spacer(Modifier.height(16.dp))

    Text(
      "Satélite",
      color = Heading,
      style = MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.height(6.dp))
    androidx.compose.foundation.layout.FlowRow(
      horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
      RepeaterSatelliteData.satellites.forEach { sat ->
        ConsoleChip(
          sat.id, selected = selectedSat.id == sat.id
        ) {
          if (!isRunning) selectedSat = sat
        }
      }
    }
    Spacer(Modifier.height(10.dp))

    Card(
      colors = CardDefaults.cardColors(
        containerColor = CardBg
      ),
      modifier = Modifier.fillMaxWidth()
    ) {
      Column(Modifier.padding(12.dp)) {
        Text(
          selectedSat.name,
          color = Accent,
          fontWeight = FontWeight.Bold,
          style = MaterialTheme.typography.bodyLarge
        )
        Text(
          "↓ ${
              "%.3f".format(
                Locale.US, selectedSat.downlinkMHz
              )
            }" +
            " MHz (${selectedSat.downlinkBand}) · " +
            "↑ ${
                "%.3f".format(
                  Locale.US, selectedSat.uplinkMHz
                )
              }" +
              " MHz (${
                "%.1f".format(
                  Locale.US, selectedSat.uplinkToneHz
                )
              }" +
              " Hz)",
          color = Warning,
          style = MaterialTheme.typography.labelSmall
        )
        Spacer(Modifier.height(4.dp))
        Text(
          selectedSat.notes,
          color = TextMuted,
          style = MaterialTheme.typography.labelSmall
        )
      }
    }

    val t = track
    if (selectedSat.noradId != null) {
      Spacer(Modifier.height(14.dp))
      com.hj8mec.radio.ui.components.SatRadarPanel(
        track = t,
        headingDeg = uiState.attitude.azimuthDeg,
        pitchDeg = uiState.attitude.pitchDeg,
        fix = uiState.geoFix,
        unavailableMessage = if (
          uiState.geoFix == null
        )
          "Esperando ubicación GPS para mostrar el " +
            "radar…"
          else
            "Descargando o calculando los elementos " +
              "orbitales de ${selectedSat.name}…"
      )
      if (t != null && t.elevationDeg > 0) {
        Spacer(Modifier.height(6.dp))
        Text(
          "Corrección Doppler %+.0f Hz".format(
            Locale.US, dopplerHz
          ),
          color = Heading,
          style = MaterialTheme.typography.labelMedium,
          fontWeight = FontWeight.Bold
        )
      }
    } else if (selectedSat.noradId == null) {
      Spacer(Modifier.height(8.dp))
      Text(
        "⚠ Sin seguimiento ni Doppler automático " +
          "— CelesTrak no publica elementos " +
          "orbitales " +
          "vigentes para este satélite. La " +
            "sintonía y el audio no dependen de " +
            "esto.",
        color = Warning,
        style = MaterialTheme.typography.labelSmall
      )
    }
```

### RepeaterScreen.kt, parte 4 de 4

```kotlin
    Spacer(Modifier.height(14.dp))
    if (sdrError != null) {
      Text(
        sdrError!!,
        color = Danger,
        style = MaterialTheme.typography.labelSmall
      )
      Spacer(Modifier.height(8.dp))
    }
    Button(
      onClick = {
        if (isRunning) stopSdr() else startSdr()
      },
      modifier = Modifier.fillMaxWidth(),
      colors = ButtonDefaults.buttonColors(
        containerColor =
          if (isRunning) Danger else AccentContainer,
        contentColor = if (isRunning) AppBg else Accent
      )
    ) {
      Text(
        if (
          isRunning
        ) "■ Detener recepción"
          else "▶ Iniciar recepción",
        fontWeight = FontWeight.Bold
      )
    }

    if (isRunning) {
      Spacer(Modifier.height(8.dp))
      Row(
        horizontalArrangement =
          Arrangement.spacedBy(8.dp)
      ) {
        ConsoleChip(
          if (
            audioEnabled
          ) "Audio activado" else "Audio apagado",
          selected = audioEnabled
        ) { audioEnabled = !audioEnabled }
        ConsoleChip(
          if (
            dopplerEnabled
          ) "Doppler automático" else "Doppler apagado",
          selected = dopplerEnabled,
          accent = Heading
        ) { dopplerEnabled = !dopplerEnabled }
      }

      Spacer(Modifier.height(10.dp))
      Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween
      ) {
        Text(
          "Ganancia",
          color = TextMuted,
          style = MaterialTheme.typography.labelSmall
        )
        Text(
          if (manualGain) "%.1f dB".format(
            Locale.US,
            RtlSdrDevice.GAIN_VALUES_TENTH_DB[
              gainIndex
            ] / 10.0
          ) else "Automática",
          color = Accent,
          style = MaterialTheme.typography.labelSmall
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
        ConsoleChip("Manual", selected = manualGain) {
          manualGain = true
        }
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
            RtlSdrDevice.GAIN_VALUES_TENTH_DB.size - 1
          ).toFloat(),
          colors = androidx.compose.material3
            .SliderDefaults.colors(
            thumbColor = Accent,
            activeTrackColor = Accent,
            inactiveTrackColor = AccentContainer
          )
        )
      }
      Text(
        "Estos downlinks LEO llegan débiles y sin " +
          "preamplificador — sube al máximo salvo " +
          "que " +
          "el audio suene distorsionado/saturado " +
            "(señal terrestre fuerte cerca " +
            "desbordando el sintonizador).",
        color = TextMuted,
        style = MaterialTheme.typography.labelSmall
      )

      Spacer(Modifier.height(10.dp))
      Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween
      ) {
        Text(
          "Silenciador (squelch)",
          color = TextMuted,
          style = MaterialTheme.typography.labelSmall
        )
        Text(
          if (squelchLevel <= 0f) "Abierto" else if (
            squelchOpen
          ) "Activo: pasa audio"
            else "Activo: silenciando",
          color = if (
            squelchLevel <= 0f
          ) TextMuted else if (
            squelchOpen
          ) Accent else Warning,
          style = MaterialTheme.typography.labelSmall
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
      Button(
        onClick = {
          analogDemod?.let {
            squelchLevel = (
              it.noiseLevel * 1.15f
            ).coerceIn(0.02f, 0.5f)
          }
        },
        modifier = Modifier.fillMaxWidth(),
        colors = ButtonDefaults.buttonColors(
          containerColor = CardBg,
          contentColor = Heading
        )
      ) {
        Text(
          "⚙ Silenciador automático (usa el ruido " +
            "actual)",
          style = MaterialTheme.typography.labelSmall
        )
      }
      Text(
        "Apunta la antena lejos del satélite (o " +
          "espera a que esté bajo el horizonte) y " +
          "pulsa esto: mide el " +
          "ruido de fondo actual y deja pasar " +
            "solo señal por encima de ese nivel. En " +
            "0 (abierto) siempre " +
          "se oye algo — incluido el ruido del " +
            "SDR — como confirmación de que la " +
            "recepción está viva.",
        color = TextMuted,
        style = MaterialTheme.typography.labelSmall
      )

      Spacer(Modifier.height(6.dp))
      Text(
        "Nivel de canal: %.0f dBFS".format(
          Locale.US, signalDb
        ),
        color = TextMuted,
        style = MaterialTheme.typography.labelSmall
      )

      Spacer(Modifier.height(10.dp))
      Button(
        onClick = { toggleRecording() },
        modifier = Modifier.fillMaxWidth(),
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
          ) "■ Detener grabación" else "● Grabar audio",
          fontWeight = FontWeight.Bold
        )
      }
    }

    if (recordings.isNotEmpty()) {
      Spacer(Modifier.height(18.dp))
      Text(
        "Grabaciones de repetidores",
        color = Heading,
        style = MaterialTheme.typography.labelSmall
      )
      Spacer(Modifier.height(4.dp))
      recordings.firstOrNull()?.parentFile?.let {
        Text(
          "📁 ${friendlyStoragePath(it)}",
          color = TextMuted,
          style = MaterialTheme.typography.labelSmall
        )
      }
      Spacer(Modifier.height(6.dp))
      val fmt = remember {
        SimpleDateFormat(
          "dd/MM HH:mm:ss", Locale.getDefault()
        )
      }
      Column(Modifier.fillMaxWidth()) {
        recordings.forEach { file ->
          Card(
            colors = CardDefaults.cardColors(
              containerColor = CardBg
            ),
            shape = RoundedCornerShape(4.dp),
            modifier = Modifier.fillMaxWidth()
              .padding(vertical = 4.dp)
          ) {
            Column(Modifier.padding(12.dp)) {
              Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement =
                  Arrangement.SpaceBetween,
                verticalAlignment =
                  Alignment.CenterVertically
              ) {
                Column(Modifier.weight(1f)) {
                  Text(
                    file.name,
                    color = Accent,
                    style = MaterialTheme.typography
                      .bodyMedium
                  )
                  Text(
                    "${
                        fmt.format(file.lastModified())
                      }" +
                      " · ${file.length() / 1024} KB",
                    color = TextMuted,
                    style = MaterialTheme.typography
                      .labelSmall
                  )
                }
                Button(
                  onClick = { analyzeWithAi(file) },
                  enabled = aiAnalyzing != file.name &&
                    apiKeyStore.getGeminiKey() != null,
                  colors = ButtonDefaults.buttonColors(
                    containerColor = Heading,
                    contentColor = AppBg
                  )
                ) {
                  Text(
                    if (
                      aiAnalyzing == file.name
                    ) "…" else "🤖 IA"
                  )
                }
                Spacer(Modifier.width(6.dp))
                Button(
                  onClick = {
                    shareFile(
                      context, file, "audio/wav"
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
                  onClick = {
                    file.delete();
                    recordings = repeaterAudioDir(
                      context
                    ).listWavFiles()
                  },
                  colors = ButtonDefaults.buttonColors(
                    containerColor = Danger,
                    contentColor = AppBg
                  )
                ) {
                  Text("✕")
                }
              }
              aiResults[file.name]?.let {
                Spacer(Modifier.height(6.dp))
                Text(
                  it,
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

    Spacer(Modifier.height(24.dp))
  }
}

private fun repeaterAudioDir(
  context: android.content.Context
): File =
  File(
    context.getExternalFilesDir(null),
    "repetidores_audio"
  )

private fun File.listWavFiles(): List<File> =
  listFiles { f ->
    f.extension == "wav"
  }?.sortedByDescending { it.lastModified() }
    ?: emptyList()
```

---

[← Anterior](16-pantallas-escucha-libre.md) · [Índice](../README.md) · [Siguiente →](99-colofon.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
