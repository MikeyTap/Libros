[← Anterior](13-pantallas-componentes.md) · [Índice](../README.md) · [Siguiente →](15-pantallas-el-modo-automatico.md)

# Códice, tomo XIV. Pantallas: entrada y radar

La puerta de los puestos de escucha y las ayudas comunes.

## RadioHubScreen.kt

Capítulo 6. La puerta de los puestos.

Ruta: `app/…/radio/ui/screens/RadioHubScreen.kt`

### RadioHubScreen.kt, parte 1 de 2

```kotlin
package com.hj8mec.radio.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable
  .rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.hj8mec.radio.data.RadioDest
import com.hj8mec.radio.data.SstvSatelliteData
import com.hj8mec.radio.ui.components.Segmented
import com.hj8mec.radio.ui.theme.AppBg
import com.hj8mec.radio.viewmodel.TrackerUiState

private enum class RadioMode(val label: String) {
  AUTO("Auto"),
  LISTEN("Escucha"),
  SSTV("SSTV"),
  METEOR("Meteor"),
  REPEATER("Repetidor")
}

/**
 * "Open this on that screen", coming from the radar.
 * [targetId] is the id in the destination's catalogue.
 */
data class RadioRequest(
  val dest: RadioDest, val targetId: String?
)

private data class Destination(
  val mode: RadioMode, val targetId: String?
)

/**
 * Every screen that puts the SDR on the air. Each one
 * opens the dongle on its own, so only one is alive at
 * a time; leaving a screen that is receiving, recording
 * or waiting in automatic mode asks first.
 */
@Composable
fun RadioHubScreen(
  uiState: TrackerUiState,
  micGranted: Boolean,
  onRequestMicPermission: () -> Unit,
  active: Boolean,
  request: RadioRequest?,
  onRequestHandled: () -> Unit,
  onBusyChange: (Boolean) -> Unit
) {
  var mode by rememberSaveable {
    mutableStateOf(RadioMode.AUTO)
  }
  var busy by remember { mutableStateOf(false) }
  var pending by remember {
    mutableStateOf<Destination?>(null)
  }
  var sstvTarget by remember {
    mutableStateOf<String?>(null)
  }
  var repeaterTarget by remember {
    mutableStateOf<String?>(null)
  }
  var autoTarget by remember {
    mutableStateOf<String?>(null)
  }
  var meteorTarget by remember {
    mutableStateOf<String?>(null)
  }
  // Bumped to rebuild the SSTV / repeater screen with a
  // new preselected satellite.
  var generation by remember { mutableIntStateOf(0) }

  fun setBusy(value: Boolean) {
    busy = value
    onBusyChange(value)
  }

  fun apply(d: Destination) {
    val rebuilds = d.targetId != null &&
      (
        d.mode == RadioMode.SSTV ||
          d.mode == RadioMode.METEOR ||
          d.mode == RadioMode.REPEATER
      )
    if (d.mode != mode || rebuilds) setBusy(false)
    when (d.mode) {
      RadioMode.AUTO -> autoTarget = d.targetId
      RadioMode.SSTV -> if (d.targetId != null) {
        sstvTarget = d.targetId; generation++
      }
      RadioMode.REPEATER -> if (d.targetId != null) {
        repeaterTarget = d.targetId; generation++
      }
      RadioMode.METEOR -> if (d.targetId != null) {
        meteorTarget = d.targetId; generation++
      }
      RadioMode.LISTEN -> {}
    }
    mode = d.mode
  }

  fun go(d: Destination) {
    // Within "Automático" another satellite never stops
    // anything: that screen guards its own reception.
    val interrupts = d.mode != mode ||
      (d.targetId != null && d.mode != RadioMode.AUTO)
    if (busy && interrupts) pending = d else apply(d)
  }

  LaunchedEffect(request) {
    val r = request ?: return@LaunchedEffect
    val destination = when (r.dest) {
      RadioDest.AUTO -> RadioMode.AUTO
      RadioDest.SSTV -> RadioMode.SSTV
      RadioDest.REPEATER -> RadioMode.REPEATER
      RadioDest.METEOR -> RadioMode.METEOR
    }
    go(Destination(destination, r.targetId))
    onRequestHandled()
  }
```

### RadioHubScreen.kt, parte 2 de 2

```kotlin
  Column(
    modifier = Modifier.fillMaxSize().background(AppBg)
  ) {
    Segmented(
      options = RadioMode.values().map { it.label },
      selectedIndex = mode.ordinal,
      modifier = Modifier.padding(
        horizontal = 12.dp, vertical = 10.dp
      )
    ) { go(Destination(RadioMode.values()[it], null)) }

    Box(modifier = Modifier.weight(1f).fillMaxWidth()) {
      when (mode) {
        RadioMode.LISTEN -> ListenScreen(
          uiState = uiState,
          micGranted = micGranted,
          onRequestMicPermission =
            onRequestMicPermission,
          onActiveChange = { setBusy(it) },
          active = active
        )
        RadioMode.AUTO -> AutoSatScreen(
          uiState = uiState,
          onOpenSstv = { norad, freq ->
            val id =
              SstvSatelliteData.satellites.firstOrNull {
              it.noradId == norad &&
                kotlin.math.abs(
                  it.freqMHz - freq
                ) < 0.01
            }?.id
            go(Destination(RadioMode.SSTV, id))
          },
          active = active,
          openSatelliteId = autoTarget,
          onSatelliteOpened = { autoTarget = null },
          onActiveChange = { setBusy(it) }
        )
        RadioMode.SSTV -> key(generation) {
          SstvScreen(
            uiState = uiState,
            initialSatelliteId = sstvTarget,
            onActiveChange = { setBusy(it) }
          )
        }
        RadioMode.METEOR -> key(generation) {
          MeteorScreen(
            uiState = uiState,
            initialSatelliteId = meteorTarget,
            onActiveChange = { setBusy(it) }
          )
        }
        RadioMode.REPEATER -> key(generation) {
          RepeaterScreen(
            uiState = uiState,
            initialSatelliteId = repeaterTarget,
            onActiveChange = { setBusy(it) }
          )
        }
      }
    }
  }

  pending?.let { d ->
    AlertDialog(
      onDismissRequest = { pending = null },
      title = { Text("¿Detener «${mode.label}»?") },
      text = {
        Text(
          "Hay una recepción, una grabación o el " +
            "modo automático activo. Si cambias de " +
            "pantalla se detiene; " +
            "un paso que se esté grabando se " +
              "cierra y se guarda."
        )
      },
      confirmButton = {
        TextButton(
          onClick = { pending = null; apply(d) }
        ) { Text("Detener y cambiar") }
      },
      dismissButton = {
        TextButton(onClick = { pending = null }) {
          Text("Seguir aquí")
        }
      }
    )
  }
}
```

## RadarScreen.kt

Capítulo 6. La pantalla de radar.

Ruta: `app/…/radio/ui/screens/RadarScreen.kt`

### RadarScreen.kt, parte 1 de 3

```kotlin
package com.hj8mec.radio.ui.screens

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape
  .RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable
  .rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.hj8mec.radio.R
import com.hj8mec.radio.data.RadioCatalog
import com.hj8mec.radio.data.RadioLink
import com.hj8mec.radio.data.RadioTag
import com.hj8mec.radio.data.RadioTarget
import com.hj8mec.radio.satellite.PassWindow
import com.hj8mec.radio.ui.components.CompassDial
import com.hj8mec.radio.ui.components.ConsoleChip
import com.hj8mec.radio.ui.components.MutedNote
import com.hj8mec.radio.ui.components.Panel
import com.hj8mec.radio.ui.components.SatRadarPanel
import com.hj8mec.radio.ui.components.SectionLabel
import com.hj8mec.radio.ui.components.Segmented
import com.hj8mec.radio.ui.components.StatusPill
import com.hj8mec.radio.ui.theme.Accent
import com.hj8mec.radio.ui.theme.AppBg
import com.hj8mec.radio.ui.theme.Danger
import com.hj8mec.radio.ui.theme.Heading
import com.hj8mec.radio.ui.theme.Info
import com.hj8mec.radio.ui.theme.TextMuted
import com.hj8mec.radio.ui.theme.TextPrimary
import com.hj8mec.radio.ui.theme.Violet
import com.hj8mec.radio.ui.theme.Warning
import com.hj8mec.radio.viewmodel.LoadState
import com.hj8mec.radio.viewmodel.PASS_HOURS
import com.hj8mec.radio.viewmodel.TrackerUiState
import kotlinx.coroutines.delay
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * Passes that peak above this are marked as good ones
 * (the same limit the automatic mode uses).
 */
private const val GOOD_PASS_DEG = 35.0

private fun tagColor(tag: RadioTag): Color =
  when (tag) {
  RadioTag.FM -> Info
  RadioTag.CW -> Warning
  RadioTag.DATA -> Heading
  RadioTag.IMAGE -> Accent
  RadioTag.SSB -> Violet
  RadioTag.MUSIC -> Danger
}

private fun waitText(millis: Long): String {
  val min = (millis / 60_000L).coerceAtLeast(0)
  return if (min >= 60) "en %d h %02d min".format(
    min / 60, min % 60
  ) else "en $min min"
}

private fun clock(date: Date): String =
  SimpleDateFormat("HH:mm", Locale.US).format(date)

private fun passText(pass: PassWindow): String =
  "${clock(pass.aos)} a ${clock(pass.los)} · " +
    "máximo %.0f°"
    .format(Locale.US, pass.maxElevationDeg) +
    if (
      pass.maxElevationDeg >= GOOD_PASS_DEG
    ) " · buen paso" else ""

@Composable
fun RadarScreen(
  uiState: TrackerUiState,
  locationGranted: Boolean,
  onRequestPermission: () -> Unit,
  onSelectSatellite: (Int?) -> Unit,
  onOpenInRadio: (RadioLink) -> Unit
) {
  var filter by rememberSaveable {
    mutableStateOf<RadioTag?>(null)
  }
  var showUpcoming by rememberSaveable {
    mutableStateOf(false)
  }
  var now by remember {
    mutableLongStateOf(System.currentTimeMillis())
  }
  LaunchedEffect(Unit) {
    while (true) {
      now = System.currentTimeMillis()
      delay(5000)
    }
  }
```

### RadarScreen.kt, parte 2 de 3

```kotlin
  fun matches(noradId: Int) = filter == null ||
    RadioCatalog.byNoradId[noradId]?.tags?.contains(
      filter
    ) == true
  val shown =
    uiState.tracks.filter { matches(it.tle.noradId) }
  val above = shown.filter { it.isAboveHorizon }
  val upcoming = uiState.nextPasses.entries
    .filter {
      matches(it.key) && it.value.aos.time > now
    }
    .sortedBy { it.value.aos.time }

  val selectedId = uiState.selectedNoradId
  val selected =
    selectedId?.let { RadioCatalog.byNoradId[it] }
  BackHandler(enabled = selected != null) {
    onSelectSatellite(null)
  }

  // A new selection starts at the top of the page;
  // closing it returns to where the list was.
  val listScroll = rememberScrollState()
  val detailScroll = remember(selectedId) {
    androidx.compose.foundation.ScrollState(0)
  }

  Column(
    modifier = Modifier
      .fillMaxSize()
      .background(AppBg)
      .verticalScroll(
        if (
          selected != null
        ) detailScroll else listScroll
      )
      .padding(horizontal = 16.dp, vertical = 12.dp)
  ) {
    Header(uiState, locationGranted)

    if (!locationGranted) {
      Spacer(Modifier.height(16.dp))
      Panel(accent = Warning) {
        Text(
          "Falta el permiso de ubicación",
          color = TextPrimary,
          style = MaterialTheme.typography.titleMedium
        )
        MutedNote(
          "Se usa en el teléfono para calcular " +
            "hacia dónde está cada satélite y a qué " +
            "hora pasa."
        )
        Spacer(Modifier.height(10.dp))
        Button(
          onClick = onRequestPermission,
          modifier = Modifier.fillMaxWidth()
        ) { Text("Permitir ubicación") }
      }
    } else if (selected != null) {
      SatelliteDetail(
        uiState,
        selected,
        onClose = { onSelectSatellite(null) },
        onOpenInRadio = onOpenInRadio
      )
    } else {
      Spacer(Modifier.height(10.dp))
      Row(
        modifier = Modifier.fillMaxWidth()
          .horizontalScroll(rememberScrollState()),
        horizontalArrangement =
          Arrangement.spacedBy(8.dp)
      ) {
        ConsoleChip(
          "Todos", selected = filter == null
        ) { filter = null }
        RadioTag.values().forEach { tag ->
          ConsoleChip(
            tag.label,
            selected = filter == tag,
            accent = tagColor(tag)
          ) {
            filter = if (filter == tag) null else tag
          }
        }
      }

      Spacer(Modifier.height(8.dp))
      Panel {
        CompassDial(
          deviceHeadingDeg =
            uiState.attitude.azimuthDeg,
          tracks = shown,
          selectedNoradId = null,
          onSelect = { onSelectSatellite(it) },
          modifier = Modifier.fillMaxWidth(),
          nameOf = {
            RadioCatalog.byNoradId[it.tle.noradId]?.name
              ?: it.tle.name.trim()
          }
        )
        Text(
          "Apuntas a " +
            "${uiState.attitude.azimuthDeg.toInt()}" +
            "°  ·  centro = sobre tu cabeza, borde " +
            "= horizonte",
          color = TextMuted, style =
            MaterialTheme.typography.labelSmall,
          modifier =
            Modifier.align(Alignment.CenterHorizontally)
        )
      }

      Spacer(Modifier.height(14.dp))
      Segmented(
        options = listOf(
          "Ahora (${above.size})", "Próximos pasos"
        ),
        selectedIndex = if (showUpcoming) 1 else 0
      ) { showUpcoming = it == 1 }
      Spacer(Modifier.height(10.dp))

      if (uiState.geoFix == null) {
        MutedNote(
          "Esperando la ubicación del teléfono. " +
            "Actívala; a cielo abierto llega antes."
        )
      } else if (uiState.tracks.isEmpty()) {
        MutedNote(
          if (
            uiState.loadState == LoadState.ERROR
          )
            "No hay datos de órbitas. Conéctate a " +
              "internet una vez; después quedan " +
              "guardados."
          else "Calculando posiciones…"
        )
      } else if (!showUpcoming) {
        if (above.isEmpty()) {
          MutedNote(
            "Ningún satélite de este filtro está " +
              "sobre el horizonte ahora. Mira " +
              "«Próximos pasos»."
          )
        }
        above.forEach { track ->
          val target =
            RadioCatalog.byNoradId[track.tle.noradId]
          if (target != null) {
            val pass =
              uiState.nextPasses[target.noradId]
            SatelliteRow(
              target = target,
              detail = "Acimut %.0f°".format(
                Locale.US, track.azimuthDeg
              ) +
                (
                  pass?.let {
                    " · se pone ${clock(it.los)}"
                  }
                    ?: ""
                ),
              badge = "▲ %.0f°".format(
                Locale.US, track.elevationDeg
              ),
              badgeColor = Accent,
              filled = true
            ) { onSelectSatellite(target.noradId) }
          }
        }
      } else {
        if (!uiState.passesReady) MutedNote(
          "Calculando los pasos de las próximas " +
            "$PASS_HOURS horas…"
        )
        else if (upcoming.isEmpty()) MutedNote(
          "No hay pasos en las próximas " +
            "$PASS_HOURS horas para este filtro."
        )
        upcoming.take(25).forEach { (noradId, pass) ->
          val target = RadioCatalog.byNoradId[noradId]
          if (target != null) {
            SatelliteRow(
              target = target,
              detail = passText(pass),
              badge = waitText(pass.aos.time - now),
              badgeColor = if (
                pass.maxElevationDeg >= GOOD_PASS_DEG
              ) Accent else TextMuted,
              filled = false
            ) { onSelectSatellite(noradId) }
          }
        }
      }
    }
    Spacer(Modifier.height(20.dp))
  }
}
```

### RadarScreen.kt, parte 3 de 3

```kotlin
@Composable
private fun Header(
  uiState: TrackerUiState, locationGranted: Boolean
) {
  val (label, color) = when {
    !locationGranted -> "Sin permiso" to Warning
    uiState.loadState == LoadState
      .ERROR -> "Sin datos" to Danger
    uiState.loadState == LoadState
      .LOADING -> "Cargando" to Warning
    uiState.geoFix == null -> "Sin GPS" to Warning
    uiState.offline -> "Sin internet" to Warning
    else -> "En vivo" to Accent
  }
  Row(
    modifier = Modifier.fillMaxWidth(),
    verticalAlignment = Alignment.CenterVertically
  ) {
    Image(
      painter =
        painterResource(id = R.drawable.hj8mec_badge),
      contentDescription = "Insignia de HJ8MEC Radio",
      modifier = Modifier.size(46.dp).clip(CircleShape)
    )
    Spacer(Modifier.width(12.dp))
    Column(Modifier.weight(1f)) {
      Text(
        "Radar",
        color = TextPrimary,
        style = MaterialTheme.typography.headlineSmall
      )
      Text(
        "Proyecto de HJ8MEC · GPL v3",
        color = TextMuted,
        style = MaterialTheme.typography.bodySmall
      )
    }
    StatusPill(label, color)
  }
}

@Composable
private fun TagLine(target: RadioTarget) {
  Row(
    horizontalArrangement = Arrangement.spacedBy(10.dp)
  ) {
    target.tags.forEach {
      Text(
        it.label,
        color = tagColor(it),
        style = MaterialTheme.typography.labelSmall,
        maxLines = 1,
        overflow = TextOverflow.Ellipsis
      )
    }
  }
}

@Composable
private fun SatelliteRow(
  target: RadioTarget,
  detail: String,
  badge: String,
  badgeColor: Color,
  filled: Boolean,
  onClick: () -> Unit
) {
  Panel(
    modifier = Modifier.padding(bottom = 8.dp)
      .clip(RoundedCornerShape(18.dp))
      .clickable(onClick = onClick)
  ) {
    Row(
      verticalAlignment = Alignment.CenterVertically
    ) {
      Column(Modifier.weight(1f)) {
        Text(
          target.name,
          color = TextPrimary,
          style = MaterialTheme.typography.titleMedium
        )
        TagLine(target)
        Text(
          detail,
          color = TextMuted,
          style = MaterialTheme.typography.labelSmall
        )
      }
      Spacer(Modifier.width(8.dp))
      StatusPill(badge, badgeColor, filled = filled)
    }
  }
}

@Composable
private fun SatelliteDetail(
  uiState: TrackerUiState,
  target: RadioTarget,
  onClose: () -> Unit,
  onOpenInRadio: (RadioLink) -> Unit
) {
  Spacer(Modifier.height(12.dp))
  ConsoleChip("← Volver al radar", selected = false) {
    onClose()
  }
  Spacer(Modifier.height(10.dp))
  Text(
    target.name,
    color = TextPrimary,
    style = MaterialTheme.typography.headlineSmall,
    fontWeight = FontWeight.Bold
  )
  TagLine(target)

  SectionLabel(
    "Frecuencias: toca el botón para recibir"
  )
  target.links.forEach { link ->
    Panel(
      accent = tagColor(link.tag),
      modifier = Modifier.padding(bottom = 8.dp)
    ) {
      Row(
        verticalAlignment = Alignment.CenterVertically
      ) {
        Column(Modifier.weight(1f)) {
          Text(
            "%.3f MHz".format(
              Locale.US, link.freqMHz
            ), color = TextPrimary,
            style = MaterialTheme.typography
              .titleMedium, fontFamily =
                FontFamily.Monospace
          )
          Text(
            "${link.tag.label} · ${link.mode}",
            color = tagColor(link.tag),
            style = MaterialTheme.typography.labelSmall
          )
        }
        Spacer(Modifier.width(8.dp))
        ConsoleChip(
          "${link.dest.label} →", selected = false
        ) { onOpenInRadio(link) }
      }
    }
  }

  SectionLabel("Seguimiento")
  SatRadarPanel(
    track = uiState.selectedTrack,
    headingDeg = uiState.attitude.azimuthDeg,
    pitchDeg = uiState.attitude.pitchDeg,
    fix = uiState.geoFix,
    minGoodElevationDeg = GOOD_PASS_DEG,
    unavailableMessage = when {
      uiState
        .geoFix ==
          null -> "Esperando la ubicación del teléfono…"
      uiState.loadState == LoadState
        .LOADING -> "Descargando los datos de órbitas…"
      else ->
        "No hay datos de órbita guardados para " +
          "${target.name}. Conéctate a internet una " +
          "vez."
    }
  )
}
```

## FileSharing.kt

Capítulo 7. Compartir archivos.

Ruta: `app/…/radio/ui/screens/FileSharing.kt`

```kotlin
package com.hj8mec.radio.ui.screens

import android.content.Context
import android.content.Intent
import androidx.core.content.FileProvider
import java.io.File

/**
 * Opens the system share sheet for [file] (WhatsApp,
 * Telegram, email, Bluetooth, "save to Drive", etc.)
 * via a FileProvider content:// URI — no storage
 * permission needed, and it works the same way
 * regardless of which of the app's own folders the file
 * lives in.
 */
internal fun shareFile(
  context: Context, file: File, mimeType: String
) {
  runCatching {
    val uri = FileProvider.getUriForFile(
      context,
      "${context.packageName}.fileprovider",
      file
    )
    val intent = Intent(Intent.ACTION_SEND).apply {
      type = mimeType
      putExtra(Intent.EXTRA_STREAM, uri)
      addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
      addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    }
    context.startActivity(Intent
      .createChooser(intent, "Compartir ${file.name}")
      .apply {
      addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    })
  }
}

/**
 * Share several files in one go (each stays an
 * independent attachment).
 */
internal fun shareFiles(
  context: Context, files: List<File>, mimeType: String
) {
  if (files.size == 1) {
    shareFile(context, files[0], mimeType); return
  }
  runCatching {
    val uris = ArrayList(
      files.map {
        FileProvider.getUriForFile(
          context,
          "${context.packageName}.fileprovider",
          it
        )
      }
    )
    val intent =
      Intent(Intent.ACTION_SEND_MULTIPLE).apply {
      type = mimeType
      putParcelableArrayListExtra(
        Intent.EXTRA_STREAM, uris
      )
      addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
      addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    }
    context.startActivity(Intent
      .createChooser(
        intent, "Compartir ${files.size} archivos"
      )
      .apply {
      addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    })
  }
}

/**
 * Renders an app-external-files path as the folder a
 * user would actually see browsing storage with a file
 * manager, e.g. "Android/data/com.hj8mec.radio/files/
 * grabaciones_audio" — so "dónde quedó guardado" has a
 * real answer instead of just "you can share it".
 */
internal fun friendlyStoragePath(dir: File): String {
  val path = dir.path.replace('\\', '/')
  val marker = "/Android/data/"
  val idx = path.indexOf(marker)
  return if (idx >= 0) path.substring(idx + 1) else path
}
```

## PassFormatting.kt

Capítulo 7. Textos sobre los pases.

Ruta: `app/…/radio/ui/screens/PassFormatting.kt`

```kotlin
package com.hj8mec.radio.ui.screens

import java.util.Date

/**
 * Renders a predicted AOS time as a short countdown
 * ("en 12 min", "en 1 h 34 min") for the "next pass"
 * telemetry row — a satellite that's below the horizon
 * most of the day is easier to catch when the screen
 * says *when*, not just *where it isn't right now*.
 */
internal fun formatEta(aos: Date?): String {
  if (aos == null) return "calculando…"
  val seconds =
    (aos.time - System.currentTimeMillis()) / 1000
  if (seconds <= 0) return "ahora"
  val h = seconds / 3600
  val m = (seconds % 3600) / 60
  return when {
    h > 0 -> "en %d h %02d min".format(h, m)
    m > 0 -> "en %d min".format(m)
    else -> "en menos de 1 min"
  }
}
```

---

[← Anterior](13-pantallas-componentes.md) · [Índice](../README.md) · [Siguiente →](15-pantallas-el-modo-automatico.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
