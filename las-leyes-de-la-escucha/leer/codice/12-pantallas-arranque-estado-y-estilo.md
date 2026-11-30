[← Anterior](11-nucleo-la-memoria-honrada.md) · [Índice](../README.md) · [Siguiente →](13-pantallas-componentes.md)

# Códice, tomo XII. Pantallas: arranque, estado y estilo

Comienza el módulo de la aplicación.

## MainActivity.kt

Capítulo 1. La puerta de entrada.

Ruta: `app/…/radio/MainActivity.kt`

```kotlin
package com.hj8mec.radio

import android.Manifest
import android.content.pm.PackageManager
import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract
  .ActivityResultContracts
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.core.content.ContextCompat
import androidx.lifecycle.viewmodel.compose.viewModel
import com.hj8mec.radio.ui.RadioRadarApp
import com.hj8mec.radio.ui.theme.RadioTheme
import com.hj8mec.radio.viewmodel.TrackerViewModel

class MainActivity : ComponentActivity() {

  private var locationGranted = mutableStateOf(false)
  private var micGranted = mutableStateOf(false)

  private val locationPermissionLauncher =
    registerForActivityResult(
    ActivityResultContracts.RequestMultiplePermissions()
  ) { results ->
    locationGranted.value = results.values.any { it }
  }

  private val micPermissionLauncher =
    registerForActivityResult(
    ActivityResultContracts.RequestPermission()
  ) { granted ->
    micGranted.value = granted
  }

  override fun onCreate(savedInstanceState: Bundle?) {
    super.onCreate(savedInstanceState)
    CoreIdentity.set(
      appName = "HJ8MEC Radio", decoderPrefix = "HJ8MEC"
    )
    // The screen stays on while the app is in the
    // foreground (aiming, tracking and recording
    // passes).
    window.addFlags(
      WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON
    )

    locationGranted.value = hasLocationPermission()
    micGranted.value = hasMicPermission()
    if (!locationGranted.value) {
      locationPermissionLauncher.launch(
        arrayOf(
          Manifest.permission.ACCESS_FINE_LOCATION,
          Manifest.permission.ACCESS_COARSE_LOCATION
        )
      )
    }

    setContent {
      RadioTheme {
        val viewModel: TrackerViewModel = viewModel()
        val locGranted by locationGranted
        val micGrantedState by micGranted
        RadioRadarApp(
          viewModel = viewModel,
          locationGranted = locGranted,
          micGranted = micGrantedState,
          onRequestPermission = {
            locationPermissionLauncher.launch(
              arrayOf(
                Manifest.permission
                  .ACCESS_FINE_LOCATION,
                Manifest.permission
                  .ACCESS_COARSE_LOCATION
              )
            )
          },
          onRequestMicPermission = {
            micPermissionLauncher.launch(
              Manifest.permission.RECORD_AUDIO
            )
          }
        )
      }
    }
  }

  private fun hasLocationPermission(): Boolean {
    val fine = ContextCompat.checkSelfPermission(
      this, Manifest.permission.ACCESS_FINE_LOCATION
    ) == PackageManager.PERMISSION_GRANTED
    val coarse = ContextCompat.checkSelfPermission(
      this, Manifest.permission.ACCESS_COARSE_LOCATION
    ) == PackageManager.PERMISSION_GRANTED
    // Approximate-only ("aproximada") location is
    // enough to get a NETWORK_PROVIDER fix.
    return fine || coarse
  }

  private fun hasMicPermission(): Boolean =
    ContextCompat.checkSelfPermission(
    this, Manifest.permission.RECORD_AUDIO
  ) == PackageManager.PERMISSION_GRANTED
}
```

## RadioRadarApp.kt

Capítulo 6. El marco y la navegación.

Ruta: `app/…/radio/ui/RadioRadarApp.kt`

```kotlin
package com.hj8mec.radio.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Podcasts
import androidx.compose.material.icons.filled.Radar
import androidx.compose.material3.Badge
import androidx.compose.material3.BadgedBox
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3
  .NavigationBarItemDefaults
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable
  .rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.layout
import com.hj8mec.radio.ui.screens.RadarScreen
import com.hj8mec.radio.ui.screens.RadioHubScreen
import com.hj8mec.radio.ui.screens.RadioRequest
import com.hj8mec.radio.ui.theme.AccentContainer
import com.hj8mec.radio.ui.theme.AppBg
import com.hj8mec.radio.ui.theme.CardBg
import com.hj8mec.radio.ui.theme.Danger
import com.hj8mec.radio.ui.theme.TextMuted
import com.hj8mec.radio.ui.theme.TextPrimary
import com.hj8mec.radio.viewmodel.TrackerViewModel

private enum class Tab { RADAR, RADIO }

/**
 * Composes the content but neither draws it nor lets it
 * receive touches while [visible] is false.
 */
private fun Modifier.shownWhen(
  visible: Boolean
): Modifier = layout { measurable, constraints ->
  val placeable = measurable.measure(constraints)
  layout(placeable.width, placeable.height) {
    if (visible) placeable.place(0, 0)
  }
}

@Composable
fun RadioRadarApp(
  viewModel: TrackerViewModel,
  locationGranted: Boolean,
  micGranted: Boolean,
  onRequestPermission: () -> Unit,
  onRequestMicPermission: () -> Unit
) {
  var tab by rememberSaveable {
    mutableStateOf(Tab.RADAR)
  }
  // Once opened, Radio stays alive behind the radar so
  // a reception or recording is not cut by looking at
  // the sky.
  var radioOpened by rememberSaveable {
    mutableStateOf(false)
  }
  var radioBusy by remember { mutableStateOf(false) }
  var request by remember {
    mutableStateOf<RadioRequest?>(null)
  }
  val uiState by viewModel.uiState.collectAsState()

  // Orbital elements do not depend on the location
  // permission: load them right away.
  LaunchedEffect(Unit) { viewModel.start() }
  LaunchedEffect(locationGranted) {
    if (locationGranted) viewModel.startSensors()
  }
  LaunchedEffect(tab) {
    if (tab == Tab.RADIO) radioOpened = true
  }

  val itemColors = NavigationBarItemDefaults.colors(
    selectedIconColor = TextPrimary,
    selectedTextColor = TextPrimary,
    indicatorColor = AccentContainer,
    unselectedIconColor = TextMuted,
    unselectedTextColor = TextMuted
  )

  Scaffold(
    containerColor = AppBg,
    bottomBar = {
      NavigationBar(containerColor = CardBg) {
        NavigationBarItem(
          selected = tab == Tab.RADAR,
          onClick = { tab = Tab.RADAR },
          icon = {
            Icon(
              Icons.Filled.Radar,
              contentDescription = null
            )
          },
          label = {
            Text(
              "Radar",
              style =
                MaterialTheme.typography.labelLarge
            )
          },
          colors = itemColors
        )
        NavigationBarItem(
          selected = tab == Tab.RADIO,
          onClick = { tab = Tab.RADIO },
          icon = {
            BadgedBox(
              badge = {
                if (radioBusy) Badge(
                  containerColor = Danger
                )
              }
            ) {
              Icon(
                Icons.Filled.Podcasts,
                contentDescription = if (
                  radioBusy
                ) "Radio activa" else null
              )
            }
          },
          label = {
            Text(
              "Radio",
              style =
                MaterialTheme.typography.labelLarge
            )
          },
          colors = itemColors
        )
      }
    }
  ) { padding ->
    // Registered before the screens, so their own back
    // handlers win; otherwise back returns to the radar
    // instead of closing the app in the middle of a
    // recording.
    BackHandler(enabled = tab == Tab.RADIO) {
      tab = Tab.RADAR
    }
    Box(
      modifier = Modifier.fillMaxSize().padding(padding)
    ) {
      if (radioOpened || tab == Tab.RADIO) {
        Box(
          modifier = Modifier.fillMaxSize()
            .shownWhen(tab == Tab.RADIO)
        ) {
          RadioHubScreen(
            uiState = uiState,
            micGranted = micGranted,
            onRequestMicPermission =
              onRequestMicPermission,
            active = tab == Tab.RADIO,
            request = request,
            onRequestHandled = { request = null },
            onBusyChange = { radioBusy = it }
          )
        }
      }
      if (tab == Tab.RADAR) {
        RadarScreen(
          uiState = uiState,
          locationGranted = locationGranted,
          onRequestPermission = onRequestPermission,
          onSelectSatellite = {
            viewModel.selectSatellite(it)
          },
          onOpenInRadio = { link ->
            request =
              RadioRequest(link.dest, link.targetId)
            tab = Tab.RADIO
          }
        )
      }
    }
  }
}
```

## TrackerViewModel.kt

Capítulo 6. El estado compartido del seguimiento.

Ruta: `app/…/radio/viewmodel/TrackerViewModel.kt`

### TrackerViewModel.kt, parte 1 de 2

```kotlin
package com.hj8mec.radio.viewmodel

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.hj8mec.radio.data.RadioCatalog
import com.hj8mec.radio.satellite.ManualTleFallbacks
import com.hj8mec.radio.satellite.PassPredictor
import com.hj8mec.radio.satellite.PassWindow
import com.hj8mec.radio.satellite.SatelliteTracker
import com.hj8mec.radio.satellite.TleRepository
import com.hj8mec.radio.satellite.model.SatelliteTrack
import com.hj8mec.radio.satellite.model.TleRecord
import com.hj8mec.radio.sensors.DeviceAttitude
import com.hj8mec.radio.sensors.GeoFix
import com.hj8mec.radio.sensors.LocationTracker
import com.hj8mec.radio.sensors.OrientationTracker
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.launchIn
import kotlinx.coroutines.flow.onEach
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.util.Date
import kotlin.math.roundToInt

enum class LoadState { LOADING, READY, ERROR }

data class TrackerUiState(
  val loadState: LoadState = LoadState.LOADING,
  /**
   * True while only saved orbital elements are
   * available (no network).
   */
  val offline: Boolean = false,
  val geoFix: GeoFix? = null,
  val attitude: DeviceAttitude =
    DeviceAttitude(0f, 0f, 0f, 0f),
  val tracks: List<SatelliteTrack> = emptyList(),
  /**
   * The pass in progress or the next one within
   * [PASS_HOURS] h, by NORAD number.
   */
  val nextPasses: Map<Int, PassWindow> = emptyMap(),
  val passesReady: Boolean = false,
  val selectedNoradId: Int? = null
) {
  val selectedTrack: SatelliteTrack?
    get() = tracks.firstOrNull {
      it.tle.noradId == selectedNoradId
    }
}

const val PASS_HOURS = 12

private const val PASS_REFRESH_MS = 10 * 60_000L

class TrackerViewModel(
  application: Application
) : AndroidViewModel(application) {

  private val locationTracker =
    LocationTracker(application)
  private val orientationTracker =
    OrientationTracker(application)
  private val tleRepository = TleRepository(application)
  private val satelliteTracker = SatelliteTracker()

  private val _uiState =
    MutableStateFlow(TrackerUiState())
  val uiState: StateFlow<TrackerUiState> =
    _uiState.asStateFlow()

  private var tles: List<TleRecord> = emptyList()
  private var started = false
  private var sensorsStarted = false
  private var passJob: Job? = null

  fun startSensors() {
    if (sensorsStarted) return
    sensorsStarted = true
    locationTracker.fixes()
      .onEach { fix ->
        _uiState.update { it.copy(geoFix = fix) }
      }
      .launchIn(viewModelScope)

    orientationTracker.attitude()
      .onEach { attitude ->
        _uiState.update { it.copy(attitude = attitude) }
      }
      .launchIn(viewModelScope)
  }

  /**
   * Loads the orbital elements of the radio satellites
   * and starts following them. Safe to call twice.
   */
  fun start() {
    if (started) return
    started = true
    viewModelScope.launch { loadElements() }
    viewModelScope.launch { trackLoop() }
    viewModelScope.launch { passLoop() }
  }

  fun selectSatellite(noradId: Int?) {
    _uiState.update {
      it.copy(selectedNoradId = noradId)
    }
  }

  private fun usable(
    records: List<TleRecord>
  ): List<TleRecord> {
    val map =
      records.associateBy { it.noradId }.toMutableMap()
    ManualTleFallbacks.byNoradId.forEach { (id, tle) ->
      if (id !in map) map[id] = tle
    }
    return RadioCatalog.trackableIds.mapNotNull {
      map[it]
    }
  }

  private fun publish(records: List<TleRecord>) {
    tles = records
    _uiState.update {
      it.copy(loadState = LoadState.READY)
    }
    passJob?.cancel()
    passJob = viewModelScope.launch { computePasses() }
  }
```

### TrackerViewModel.kt, parte 2 de 2

```kotlin
  private suspend fun loadElements() {
    // Saved copies first, so the radar is there at once
    // even with no internet.
    val cached = withContext(Dispatchers.IO) {
      tleRepository.readSpecialCache()
    }
    if (cached.isNotEmpty()) publish(usable(cached))
    while (true) {
      val fetched = runCatching {
        tleRepository.fetchByCatalogIds(
          RadioCatalog.trackableIds
        )
      }.getOrDefault(emptyList())
      val offline = fetched.isEmpty() ||
        tleRepository.lastFreshCount == 0
      if (fetched.isNotEmpty()) publish(usable(fetched))
      _uiState.update {
        it.copy(
          offline = offline,
          loadState = if (
            tles.isEmpty()
          ) LoadState.ERROR else LoadState.READY
        )
      }
      // Refresh every 6 h; retry every minute while
      // offline.
      delay(if (offline) 60_000L else 6 * 3_600_000L)
    }
  }

  private suspend fun trackLoop() {
    while (true) {
      val fix = _uiState.value.geoFix
      if (fix != null && tles.isNotEmpty()) {
        val tracks = satelliteTracker.track(
          tles = tles,
          observerLatDeg = fix.latDeg,
          observerLonDeg = fix.lonDeg,
          observerAltMeters = fix.altMeters
        ).sortedByDescending { it.elevationDeg }
        _uiState.update { it.copy(tracks = tracks) }
      }
      delay(2000)
    }
  }

  /**
   * Recomputes the pass list when the observer appears
   * or moves, and every few minutes.
   */
  private suspend fun passLoop() {
    var lastKey: Pair<Int, Int>? = null
    var lastAt = 0L
    while (true) {
      val fix = _uiState.value.geoFix
      if (fix != null && tles.isNotEmpty()) {
        val key = (fix.latDeg * 10)
          .roundToInt() to (fix.lonDeg * 10)
          .roundToInt()
        val now = System.currentTimeMillis()
        if (
          key != lastKey ||
            now - lastAt >= PASS_REFRESH_MS
        ) {
          lastKey = key
          lastAt = now
          passJob?.cancel()
          passJob =
            viewModelScope.launch { computePasses() }
        }
      }
      delay(5000)
    }
  }

  private suspend fun computePasses() {
    val fix = _uiState.value.geoFix ?: return
    val now = Date()
    val out = HashMap<Int, PassWindow>()
    for (tle in tles) {
      PassPredictor.passes(
        tle,
        fix.latDeg,
        fix.lonDeg,
        fix.altMeters,
        now,
        lookBackMin = 25,
        hours = PASS_HOURS
      )
        .firstOrNull { it.los.time > now.time }
        ?.let { out[tle.noradId] = it }
    }
    _uiState.update {
      it.copy(nextPasses = out, passesReady = true)
    }
  }
}
```

## Color.kt

Capítulo 6. Los colores.

Ruta: `app/…/radio/ui/theme/Color.kt`

```kotlin
package com.hj8mec.radio.ui.theme

import androidx.compose.ui.graphics.Color

// Backgrounds: deep slate blue, easier on the eyes than
// pure black and still dark enough for night passes.
val AppBg = Color(0xFF0E1420)
val CardBg = Color(0xFF18202E)
val CardBgHigh = Color(0xFF222C3D)
val Outline = Color(0xFF2E3A4F)

// Main colour: "good / on / go".
val Accent = Color(0xFF52D6A4)
val AccentContainer = Color(0xFF1A4B3F)
val ScopeFill = Color(0xFF10302A)

// Supporting colours, each with one meaning.
// section titles and secondary actions
val Heading = Color(0xFFA9B6FC)
val Info = Color(0xFF5CC8F5)      // information, aiming
val Warning = Color(0xFFFBBF50)
val Danger = Color(0xFFF9707A)    // recording, errors
val Violet = Color(0xFFC3A1F5)

val TextPrimary = Color(0xFFEDF1F8)
val TextSecondary = Color(0xFFB9C5D8)
val TextMuted = Color(0xFF93A2BA)
```

## Theme.kt

Capítulo 6. El tema.

Ruta: `app/…/radio/ui/theme/Theme.kt`

```kotlin
package com.hj8mec.radio.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable

private val RadioColorScheme = darkColorScheme(
  primary = Accent,
  onPrimary = AppBg,
  secondary = Heading,
  onSecondary = AppBg,
  secondaryContainer = AccentContainer,
  onSecondaryContainer = TextPrimary,
  tertiary = Warning,
  background = AppBg,
  onBackground = TextPrimary,
  surface = CardBg,
  onSurface = TextPrimary,
  surfaceVariant = CardBgHigh,
  onSurfaceVariant = TextSecondary,
  error = Danger,
  outline = Outline
)

@Composable
fun RadioTheme(content: @Composable () -> Unit) {
  MaterialTheme(
    colorScheme = RadioColorScheme,
    typography = RadioTypography,
    content = content
  )
}
```

## Type.kt

Capítulo 6. La tipografía.

Ruta: `app/…/radio/ui/theme/Type.kt`

```kotlin
package com.hj8mec.radio.ui.theme

import androidx.compose.material3.Typography
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

// The system sans-serif, a size up from the defaults:
// readable at arm's length while holding an antenna.
private fun style(
  size: Int,
  line: Int,
  weight: FontWeight = FontWeight.Normal
) =
  TextStyle(
    fontFamily = FontFamily.SansSerif,
    fontWeight = weight,
    fontSize = size.sp,
    lineHeight = line.sp
  )

val RadioTypography = Typography(
  headlineLarge = style(28, 34, FontWeight.Bold),
  headlineMedium = style(24, 30, FontWeight.Bold),
  headlineSmall = style(22, 28, FontWeight.Bold),
  titleLarge = style(20, 26, FontWeight.Bold),
  titleMedium = style(17, 23, FontWeight.SemiBold),
  titleSmall = style(15, 21, FontWeight.SemiBold),
  bodyLarge = style(16, 23),
  bodyMedium = style(15, 21),
  bodySmall = style(14, 20),
  labelLarge = style(14, 20, FontWeight.SemiBold),
  labelMedium = style(13, 19, FontWeight.Medium),
  labelSmall = style(13, 18)
)
```

---

[← Anterior](11-nucleo-la-memoria-honrada.md) · [Índice](../README.md) · [Siguiente →](13-pantallas-componentes.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
