[← Anterior](12-pantallas-arranque-estado-y-estilo.md) · [Índice](../README.md) · [Siguiente →](14-pantallas-entrada-y-radar.md)

# Códice, tomo XIII. Pantallas: componentes

Las piezas visuales reutilizables.

## CompassDial.kt

Capítulo 6. La brújula.

Ruta: `app/…/radio/ui/components/CompassDial.kt`

```kotlin
package com.hj8mec.radio.ui.components

import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core
  .infiniteRepeatable
import androidx.compose.animation.core
  .rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures
  .detectTapGestures
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope
  .drawIntoCanvas
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.hj8mec.radio.satellite.model.SatelliteTrack
import com.hj8mec.radio.ui.theme.Accent
import com.hj8mec.radio.ui.theme.Danger
import com.hj8mec.radio.ui.theme.Info
import com.hj8mec.radio.ui.theme.Outline
import com.hj8mec.radio.ui.theme.ScopeFill
import com.hj8mec.radio.ui.theme.TextMuted
import com.hj8mec.radio.ui.theme.TextPrimary
import com.hj8mec.radio.ui.theme.Warning
import kotlin.math.cos
import kotlin.math.min
import kotlin.math.sin

/**
 * With more satellites than this above the horizon,
 * only the selected one is named on the dial.
 */
private const val MAX_LABELS = 8

/**
 * Sky radar that turns with the phone: the top of the
 * screen is where you are facing, the centre is
 * straight up and the edge is the horizon. Tap near a
 * dot to select that satellite.
 */
@Composable
fun CompassDial(
  deviceHeadingDeg: Float,
  tracks: List<SatelliteTrack>,
  selectedNoradId: Int?,
  onSelect: (Int) -> Unit,
  modifier: Modifier = Modifier,
  nameOf: (SatelliteTrack) -> String = {
    it.tle.name.trim()
  }
) {
  val sweepTransition =
    rememberInfiniteTransition(label = "radar-sweep")
  val sweepAngle by sweepTransition.animateFloat(
    initialValue = 0f,
    targetValue = 360f,
    animationSpec = infiniteRepeatable(
      tween(
        durationMillis = 6000, easing = LinearEasing
      )
    ),
    label = "sweep-angle"
  )

  fun project(
    track: SatelliteTrack,
    width: Float,
    height: Float,
    radius: Float,
    heading: Float
  ): Offset {
    val elevFrac = (1f - (track.elevationDeg / 90.0))
      .coerceIn(0.0, 1.0).toFloat()
    val angle = Math.toRadians(
      (track.azimuthDeg - heading - 90).toDouble()
    )
    return Offset(
      width / 2f + (
        radius * elevFrac * cos(angle)
      ).toFloat(),
      height / 2f + (
        radius * elevFrac * sin(angle)
      ).toFloat()
    )
  }

  val currentTracks by rememberUpdatedState(tracks)
  val currentHeading by rememberUpdatedState(
    deviceHeadingDeg
  )
  val currentOnSelect by rememberUpdatedState(onSelect)

  Canvas(
    modifier = modifier
      .fillMaxWidth()
      .aspectRatio(1f)
      .pointerInput(Unit) {
        detectTapGestures { tap ->
          val w = size.width.toFloat()
          val h = size.height.toFloat()
          val radius = min(w, h) / 2f - 22.dp.toPx()
          val nearest =
            currentTracks.filter { it.isAboveHorizon }
            .map {
              it to (
                project(
                  it, w, h, radius, currentHeading
                ) - tap
              ).getDistance()
            }
            .minByOrNull { it.second }
          if (
            nearest != null &&
              nearest.second <= 40.dp.toPx()
          ) currentOnSelect(nearest.first.tle.noradId)
        }
      }
  ) {
    val radius =
      min(size.width, size.height) / 2f - 22.dp.toPx()
    val center =
      Offset(size.width / 2f, size.height / 2f)
    fun polar(bearing: Double, r: Float): Offset {
      val a = Math.toRadians(
        bearing - deviceHeadingDeg - 90.0
      )
      return Offset(
        center.x + (r * cos(a)).toFloat(),
        center.y + (r * sin(a)).toFloat()
      )
    }

    drawCircle(
      brush = Brush.radialGradient(
        listOf(
          ScopeFill, ScopeFill.copy(alpha = 0.35f)
        ),
        center = center,
        radius = radius
      ),
      radius = radius, center = center
    )
    rotate(degrees = sweepAngle, pivot = center) {
      drawCircle(
        brush = Brush.sweepGradient(
          0f to Accent
            .copy(alpha = 0.18f), 0.12f to Accent
            .copy(alpha = 0f), 1f to Accent
            .copy(alpha = 0f),
          center = center
        ),
        radius = radius, center = center
      )
    }

    // Elevation rings: horizon, 30° and 60°.
    listOf(2f / 3f, 1f / 3f).forEach {
      drawCircle(
        Accent.copy(alpha = 0.22f),
        radius = radius * it,
        center = center,
        style = Stroke(1.dp.toPx())
      )
    }
    drawCircle(
      Accent.copy(alpha = 0.7f),
      radius = radius,
      center = center,
      style = Stroke(1.5.dp.toPx())
    )
    listOf(0.0, 90.0).forEach {
      drawLine(
        Outline,
        polar(it, radius),
        polar(it + 180.0, radius),
        strokeWidth = 1.dp.toPx()
      )
    }
    for (bearing in 0 until 360 step 15) {
      val len = if (bearing % 45 == 0) 9.dp
        .toPx() else 4.dp.toPx()
      drawLine(
        Accent.copy(alpha = 0.6f), polar(
          bearing.toDouble(), radius - len
        ), polar(bearing.toDouble(), radius),
        strokeWidth = 1.5.dp.toPx()
      )
    }

    val paint = android.graphics.Paint().apply {
      isAntiAlias = true
      textAlign = android.graphics.Paint.Align.CENTER
      typeface = android.graphics.Typeface.DEFAULT_BOLD
    }
    drawIntoCanvas { canvas ->
      paint.textSize = 15.sp.toPx()
      listOf(
        "N" to 0.0,
        "E" to 90.0,
        "S" to 180.0,
        "O" to 270.0
      ).forEach { (label, bearing) ->
        val p = polar(bearing, radius + 12.dp.toPx())
        paint.color = (
          if (label == "N") Danger else TextMuted
        ).toArgb()
        canvas.nativeCanvas.drawText(
          label, p.x, p.y + 5.dp.toPx(), paint
        )
      }
    }

    val above = tracks.filter { it.isAboveHorizon }
    above.sortedBy { it.tle.noradId == selectedNoradId }
      .forEach { track ->
      val point = project(
        track,
        size.width,
        size.height,
        radius,
        deviceHeadingDeg
      )
      val isSelected =
        track.tle.noradId == selectedNoradId
      val color = if (isSelected) Warning else Info
      val core =
        if (isSelected) 8.dp.toPx() else 6.dp.toPx()
      drawCircle(
        color.copy(alpha = 0.22f),
        radius = core * 2f,
        center = point
      )
      drawCircle(color, radius = core, center = point)
      if (isSelected) drawCircle(
        color,
        radius = core * 2.4f,
        center = point,
        style = Stroke(1.5.dp.toPx())
      )
      if (isSelected || above.size <= MAX_LABELS) {
        drawIntoCanvas { canvas ->
          paint.textSize = 11.sp.toPx()
          paint.color = (
            if (isSelected) Warning else TextPrimary
          ).toArgb()
          canvas.nativeCanvas.drawText(
            nameOf(track).substringBefore(" (")
              .take(14),
            point.x.coerceIn(
              42.dp.toPx(), size.width - 42.dp.toPx()
            ),
            point.y - core - 7.dp.toPx(),
            paint
          )
        }
      }
    }

    // Where the phone is pointing: always the top of
    // the dial.
    val tip =
      Offset(center.x, center.y - radius + 2.dp.toPx())
    drawPath(
      Path().apply {
        moveTo(tip.x, tip.y)
        lineTo(
          tip.x - 8.dp.toPx(), tip.y - 16.dp.toPx()
        )
        lineTo(
          tip.x + 8.dp.toPx(), tip.y - 16.dp.toPx()
        )
        close()
      },
      Accent
    )
    drawCircle(
      Accent, radius = 4.dp.toPx(), center = center
    )
  }
}
```

## SatRadarPanel.kt

Capítulo 6. El radar del cielo.

Ruta: `app/…/radio/ui/components/SatRadarPanel.kt`

### SatRadarPanel.kt, parte 1 de 4

```kotlin
package com.hj8mec.radio.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape
  .RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.text.TextMeasurer
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.hj8mec.radio.satellite.GeoPoint
import com.hj8mec.radio.satellite.PassPredictor
import com.hj8mec.radio.satellite.PassView
import com.hj8mec.radio.satellite.SkyPoint
import com.hj8mec.radio.satellite.model.SatelliteTrack
import com.hj8mec.radio.satellite.model.TleRecord
import com.hj8mec.radio.sensors.GeoFix
import com.hj8mec.radio.ui.theme.Warning
import com.hj8mec.radio.ui.theme.Danger
import com.hj8mec.radio.ui.theme.Heading
import com.hj8mec.radio.ui.theme.Accent
import com.hj8mec.radio.ui.theme.ScopeFill
import com.hj8mec.radio.ui.theme.AccentContainer
import com.hj8mec.radio.ui.theme.CardBg
import com.hj8mec.radio.ui.theme.Info
import com.hj8mec.radio.ui.theme.TextMuted
import kotlinx.coroutines.delay
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.math.acos
import kotlin.math.cos
import kotlin.math.min
import kotlin.math.sin

private val CARDINALS =
  arrayOf("N", "NE", "E", "SE", "S", "SO", "O", "NO")

private fun cardinal(deg: Float): String = CARDINALS[
  (
    ((deg % 360f + 360f) % 360f + 22.5f) / 45f
  ).toInt() % 8
]

private fun DrawScope.radarLabel(
  m: TextMeasurer,
  text: String,
  at: Offset,
  color: Color,
  sizeSp: Int
) {
  val l = m.measure(
    text,
    TextStyle(
      color = color,
      fontSize = sizeSp.sp,
      fontWeight = FontWeight.Bold
    )
  )
  drawText(
    l,
    topLeft = Offset(
      at.x - l.size.width / 2f,
      at.y - l.size.height / 2f
    )
  )
}

/**
 * The pass in progress or the next one, with its sky
 * path; recomputed when the pass is over.
 */
@Composable
fun rememberPassView(
  tle: TleRecord?, fix: GeoFix?
): PassView? {
  var view by remember {
    mutableStateOf<PassView?>(null)
  }
  val key = tle?.noradId
  val latKey = fix?.let { Math.round(it.latDeg * 100) }
  val lonKey = fix?.let { Math.round(it.lonDeg * 100) }
  LaunchedEffect(key, latKey, lonKey) {
    view = null
    if (
      tle == null || fix == null
    ) return@LaunchedEffect
    while (true) {
      val cur = view
      if (
        cur == null ||
          cur.window.los.time < System
            .currentTimeMillis()
      ) {
        view = PassPredictor.nextPassView(
          tle, fix.latDeg, fix.lonDeg, fix.altMeters
        )
      }
      delay(10_000)
    }
  }
  return view
}
```

### SatRadarPanel.kt, parte 2 de 4

```kotlin
@Composable
private fun rememberGroundTrack(
  tle: TleRecord?
): List<GeoPoint> {
  var track by remember {
    mutableStateOf(emptyList<GeoPoint>())
  }
  LaunchedEffect(tle?.noradId) {
    if (tle == null) {
      track = emptyList(); return@LaunchedEffect
    }
    while (true) {
      track = PassPredictor.groundTrack(tle)
      delay(60_000)
    }
  }
  return track
}

/**
 * Satellite tracking view: countdown to rise/set, a
 * rotating sky radar with the whole pass drawn on it
 * (RADAR tab), a world grid with the ground track (MAPA
 * tab), live azimuth/elevation, and plain-language
 * "turn / tilt" guidance with an optional fine-aim
 * sight.
 */
@Composable
fun SatRadarPanel(
  track: SatelliteTrack?,
  headingDeg: Float,
  pitchDeg: Float,
  fix: GeoFix?,
  modifier: Modifier = Modifier,
  minGoodElevationDeg: Double = 35.0,
  unavailableMessage: String? = null
) {
  val tle = track?.tle
  val passView = rememberPassView(tle, fix)
  var now by remember {
    mutableLongStateOf(System.currentTimeMillis())
  }
  LaunchedEffect(Unit) {
    while (true) {
      now = System.currentTimeMillis(); delay(1000)
    }
  }
  var tab by remember { mutableStateOf(0) }
  var northUp by remember { mutableStateOf(false) }
  var fineAim by remember { mutableStateOf(false) }

  Column(
    modifier = modifier,
    horizontalAlignment = Alignment.CenterHorizontally
  ) {
    if (track == null) {
      Text(
        unavailableMessage
          ?:
            "Sin elementos orbitales para este " +
              "satélite: no hay radar ni seguimiento. " +
              "Se puede sintonizar y grabar igual.",
        color = Warning, style =
          MaterialTheme.typography.labelSmall
      )
      return@Column
    }

    CountdownCard(
      passView, now, track, minGoodElevationDeg
    )
    Spacer(Modifier.height(8.dp))

    Row(modifier = Modifier.fillMaxWidth()) {
      TabButton(
        "◎ Cielo", tab == 0, Modifier.weight(1f)
      ) { tab = 0 }
      TabButton(
        "▦ Mapa", tab == 1, Modifier.weight(1f)
      ) { tab = 1 }
    }
    Spacer(Modifier.height(8.dp))

    if (tab == 0) {
      SkyRadar(
        headingDeg = headingDeg, satAz =
          track.azimuthDeg, satEl = track.elevationDeg,
        path = passView?.path ?: emptyList(), northUp =
          northUp,
        onToggleNorthUp = { northUp = !northUp }
      )
    } else {
      GroundMap(
        track = track,
        groundTrack = rememberGroundTrack(tle),
        fix = fix
      )
    }

    Spacer(Modifier.height(10.dp))
    val up = track.elevationDeg >= 0.0
    Row(
      modifier = Modifier.fillMaxWidth(),
      horizontalArrangement = Arrangement.SpaceEvenly
    ) {
      Column(
        horizontalAlignment =
          Alignment.CenterHorizontally
      ) {
        Text(
          "Acimut",
          color = TextMuted,
          style = MaterialTheme.typography.labelSmall
        )
        Text(
          "%.0f°".format(Locale.US, track.azimuthDeg),
          color = Color.White,
          fontFamily = FontFamily.Monospace,
          fontWeight = FontWeight.Bold,
          fontSize = 30.sp
        )
      }
      Column(
        horizontalAlignment =
          Alignment.CenterHorizontally
      ) {
        Text(
          "Elevación",
          color = TextMuted,
          style = MaterialTheme.typography.labelSmall
        )
        Text(
          (if (up) "▲ " else "▼ ") + "%.1f°".format(
            Locale.US, track.elevationDeg
          ),
          color = if (
            up
          ) Accent else Danger, fontFamily = FontFamily
            .Monospace, fontWeight =
              FontWeight.Bold, fontSize = 30.sp
        )
        if (!up) Text(
          "bajo el horizonte",
          color = Danger,
          style = MaterialTheme.typography.labelSmall
        )
      }
    }

    // Plain-language guidance, also shown without the
    // fine sight.
    val azDelta = run {
      var d =
        (track.azimuthDeg.toFloat() - headingDeg) % 360f
      if (d > 180f) d -= 360f
      if (d < -180f) d += 360f
      d
    }
    val elDelta = track.elevationDeg
      .toFloat() - pitchDeg.coerceIn(-90f, 90f)
    val ok = kotlin.math.abs(azDelta) <= 5f &&
      kotlin.math.abs(elDelta) <= 5f
    Spacer(Modifier.height(6.dp))
    Text(
      if (ok) "✓ Antena alineada"
      else
        "Gira ${if (azDelta > 0) "▶" else "◀"} ${
          "%.0f".format(
            Locale.US, kotlin.math.abs(azDelta)
          )
        }" +
          "°   ·   Inclina " +
          "${if (elDelta > 0) "▲" else "▼"} ${
          "%.0f".format(
            Locale.US, kotlin.math.abs(elDelta)
          )
        }" +
          "°",
      color = if (
        ok
      ) Accent else Warning, style = MaterialTheme
        .typography.titleSmall, fontWeight =
          FontWeight.Bold
    )

    Spacer(Modifier.height(8.dp))
    ConsoleChip(
      if (
        fineAim
      ) "Mira de precisión ▲"
        else "Mira de precisión ▼",
      selected = fineAim,
      accent = Info
    ) { fineAim = !fineAim }
    if (fineAim) {
      Spacer(Modifier.height(8.dp))
      AimIndicator(
        trail = passView?.path ?: emptyList(),
        targetAzimuthDeg = track
          .azimuthDeg, targetElevationDeg =
            track.elevationDeg,
        deviceHeadingDeg =
          headingDeg, devicePitchDeg = pitchDeg,
        modifier = Modifier.fillMaxWidth()
      )
    }
  }
}
```

### SatRadarPanel.kt, parte 3 de 4

```kotlin
@Composable
private fun TabButton(
  text: String,
  selected: Boolean,
  modifier: Modifier,
  onClick: () -> Unit
) {
  Column(
    modifier = modifier.clickable(onClick = onClick),
    horizontalAlignment = Alignment.CenterHorizontally
  ) {
    Text(
      text, color = if (
        selected
      ) Info else TextMuted, fontWeight =
        FontWeight.Bold,
      style = MaterialTheme.typography
        .labelLarge, modifier =
          Modifier.padding(vertical = 10.dp)
    )
    Box(
      Modifier.fillMaxWidth().height(3.dp)
        .background(
          if (selected) Info else Color.Transparent
        )
    )
  }
}

@Composable
private fun CountdownCard(
  view: PassView?,
  now: Long,
  track: SatelliteTrack,
  minGood: Double
) {
  val w = view?.window
  val inPass =
    w != null && now >= w.aos.time && now <= w.los.time
  val (title, target) = when {
    w == null -> "Buscando el próximo paso…" to null
    inPass -> "Se pone en" to w.los.time
    else -> "Sale en" to w.aos.time
  }
  Column(
    modifier = Modifier
      .fillMaxWidth()
      .background(CardBg, RoundedCornerShape(10.dp))
      .border(
        BorderStroke(1.dp, Info.copy(alpha = 0.4f)),
        RoundedCornerShape(10.dp)
      )
      .padding(vertical = 10.dp, horizontal = 12.dp),
    horizontalAlignment = Alignment.CenterHorizontally
  ) {
    Text(
      title,
      color = Info,
      style = MaterialTheme.typography.labelMedium,
      fontWeight = FontWeight.Bold
    )
    val secs = if (target != null) (
      (target - now) / 1000
    ).coerceAtLeast(0) else null
    Text(
      if (
        secs == null
      ) "--" else "%dh %02dm %02ds".format(
        secs / 3600, (secs % 3600) / 60, secs % 60
      ),
      color = Color.White, fontFamily = FontFamily
        .Monospace, fontWeight =
          FontWeight.Bold, fontSize = 34.sp
    )
    if (w != null) {
      val fmt = SimpleDateFormat("HH:mm", Locale.US)
      val good = w.maxElevationDeg >= minGood
      Text(
        "Sale ${fmt.format(Date(w.aos.time))} · " +
          "pico ${fmt.format(Date(w.maxTime.time))} " +
          "(%.0f°) · se pone " +
          "${fmt.format(Date(w.los.time))}"
          .format(Locale.US, w.maxElevationDeg),
        color = TextMuted, style = MaterialTheme
          .typography.labelSmall, textAlign =
            TextAlign.Center
      )
      Text(
        if (
          good
        ) "✓ Buen paso (más de ${minGood.toInt()}°)"
          else
            "Paso bajo (menos de ${minGood.toInt()}" +
              "°)",
        color = if (
          good
        ) Accent else Warning, style = MaterialTheme
          .typography.labelSmall, fontWeight =
            FontWeight.Bold
      )
    }
  }
}

/**
 * Heading-up sky radar: the compass turns with the
 * phone, so "up" on screen is where you are facing. The
 * green arc is the satellite's whole pass, the white
 * dot is where it is now, and the grey wedge points at
 * its azimuth — turn until the wedge points straight
 * up.
 */
@Composable
fun SkyRadar(
  headingDeg: Float,
  satAz: Double,
  satEl: Double,
  path: List<SkyPoint>,
  northUp: Boolean,
  onToggleNorthUp: () -> Unit,
  modifier: Modifier = Modifier
) {
  val measurer = rememberTextMeasurer()
  val rot = if (northUp) 0f else -headingDeg
  Box(
    modifier =
      modifier.fillMaxWidth(0.86f).aspectRatio(1f),
    contentAlignment = Alignment.Center
  ) {
    Canvas(
      modifier = Modifier.fillMaxWidth().aspectRatio(1f)
    ) {
      val c = Offset(size.width / 2f, size.height / 2f)
      val r = min(size.width, size.height) / 2f * 0.92f
      fun pt(azDeg: Float, elDeg: Float): Offset {
        val rr =
          (90f - elDeg.coerceIn(0f, 90f)) / 90f * r
        val a = Math.toRadians((azDeg + rot).toDouble())
        return Offset(
          c.x + (rr * sin(a)).toFloat(),
          c.y - (rr * cos(a)).toFloat()
        )
      }

      drawCircle(
        ScopeFill.copy(alpha = 0.6f),
        radius = r,
        center = c
      )
      drawCircle(
        AccentContainer.copy(alpha = 0.9f),
        radius = r,
        center = c,
        style = Stroke(width = 3f)
      )
      drawCircle(
        AccentContainer.copy(alpha = 0.5f),
        radius = r * 2f / 3f,
        center = c,
        style = Stroke(width = 1.5f)
      )
      drawCircle(
        AccentContainer.copy(alpha = 0.5f),
        radius = r / 3f,
        center = c,
        style = Stroke(width = 1.5f)
      )

      // Ticks every 30° and compass letters, all
      // rotating with the heading.
      for (a in 0 until 360 step 30) {
        val th = Math.toRadians((a + rot).toDouble())
        val s = sin(th).toFloat();
        val co = cos(th).toFloat()
        val major = a % 90 == 0
        drawLine(
          if (a == 0) Danger else AccentContainer,
          Offset(
            c.x + s * r * (if (major) 0.93f else 0.96f),
            c.y - co * r * (if (major) 0.93f else 0.96f)
          ),
          Offset(
            c.x + s * r, c.y - co * r
          ), strokeWidth = if (major) 4f else 2f
        )
      }
      listOf(
        "N" to 0f, "E" to 90f, "S" to 180f, "O" to 270f
      ).forEach { (t, a) ->
        val th = Math.toRadians((a + rot).toDouble())
        radarLabel(measurer, t, Offset(
          c.x + (sin(th) * r * 0.82f).toFloat(),
          c.y - (cos(th) * r * 0.82f).toFloat()
        ),
          if (t == "N") Danger else Info, 16)
      }

      // Azimuth wedge toward the satellite.
      val tip = pt(satAz.toFloat(), 0f)
      val ang = Math.toRadians((satAz + rot).toDouble())
      val nx = cos(ang).toFloat();
      val ny = sin(ang).toFloat()
      val wedge = Path().apply {
        moveTo(tip.x, tip.y)
        lineTo(c.x + nx * 16f, c.y + ny * 16f)
        lineTo(c.x - nx * 16f, c.y - ny * 16f)
        close()
      }
      drawPath(
        wedge, Color(0xFF9FB4C7).copy(alpha = 0.45f)
      )

      // Whole pass arc.
      if (path.size >= 2) {
        val arc = Path()
        path.forEachIndexed { i, p ->
          val o = pt(
            p.azimuthDeg.toFloat(),
            p.elevationDeg.toFloat()
          )
          if (i == 0) arc.moveTo(o.x, o.y) else arc
            .lineTo(o.x, o.y)
        }
        drawPath(
          arc,
          Color(0xFF55E08A),
          style =
            Stroke(width = 7f, cap = StrokeCap.Round)
        )
        val a =
          pt(path.first().azimuthDeg.toFloat(), 0f)
        val l = pt(path.last().azimuthDeg.toFloat(), 0f)
        drawCircle(
          Color(0xFF8CF5B0), radius = 9f, center = a
        )
        drawCircle(
          Color(0xFF8CF5B0), radius = 9f, center = l
        )
        radarLabel(
          measurer,
          "AOS",
          Offset(a.x, a.y - 20f),
          Color(0xFF8CF5B0),
          10
        )
        radarLabel(
          measurer,
          "LOS",
          Offset(l.x, l.y - 20f),
          Color(0xFF8CF5B0),
          10
        )
      }

      // The satellite now (only when it is above the
      // horizon).
      if (satEl >= 0.0) {
        val sp = pt(satAz.toFloat(), satEl.toFloat())
        drawCircle(
          Color.White.copy(alpha = 0.3f),
          radius = 22f,
          center = sp
        )
        drawCircle(
          Color.White, radius = 11f, center = sp
        )
        drawCircle(CardBg, radius = 4f, center = sp)
      }

      // You, in the middle.
      drawCircle(CardBg, radius = 10f, center = c)
      drawCircle(Info, radius = 7f, center = c)

      // Marker for where the phone faces (top edge when
      // heading-up).
      val face =
        Math.toRadians((headingDeg + rot).toDouble())
      rotate(
        degrees = Math.toDegrees(face).toFloat(),
        pivot = c
      ) {
        val m = Path().apply {
          moveTo(c.x, c.y - r - 12f)
          lineTo(c.x - 12f, c.y - r + 8f)
          lineTo(c.x + 12f, c.y - r + 8f)
          close()
        }
        drawPath(m, Heading)
      }
    }
    Text(
      if (northUp) "🔒" else "🔓", fontSize = 22.sp,
      modifier = Modifier.align(Alignment.TopEnd)
        .clickable(onClick = onToggleNorthUp)
        .padding(6.dp)
    )
    Text(
      "${
          ((headingDeg % 360f + 360f) % 360f).toInt()
        }" +
        "° ${cardinal(headingDeg)}",
      color = Info, fontWeight = FontWeight
        .Bold, fontFamily =
          FontFamily.Monospace, fontSize = 20.sp,
      modifier = Modifier
        .align(Alignment.BottomCenter)
        .background(
          CardBg.copy(alpha = 0.85f),
          RoundedCornerShape(12.dp)
        )
        .padding(horizontal = 14.dp, vertical = 4.dp)
    )
    Text(
      if (
        northUp
      ) "Norte arriba" else "Gira con tu celular",
        color =
        TextMuted, fontSize = 9.sp,
      modifier =
        Modifier.align(Alignment.TopStart).padding(6.dp)
    )
  }
}
```

### SatRadarPanel.kt, parte 4 de 4

```kotlin
/**
 * World grid with the ground track, the satellite's
 * footprint and your position.
 */
@Composable
private fun GroundMap(
  track: SatelliteTrack,
  groundTrack: List<GeoPoint>,
  fix: GeoFix?
) {
  val measurer = rememberTextMeasurer()
  Canvas(
    modifier = Modifier
      .fillMaxWidth()
      .aspectRatio(2f)
      .background(
        ScopeFill.copy(alpha = 0.55f),
        RoundedCornerShape(6.dp)
      )
  ) {
    fun x(lon: Double) =
      ((lon + 180.0) / 360.0 * size.width).toFloat()
    fun y(lat: Double) =
      ((90.0 - lat) / 180.0 * size.height).toFloat()
    for (lon in -180..180 step 30) drawLine(
      AccentContainer.copy(alpha = 0.4f),
      Offset(x(lon.toDouble()), 0f),
      Offset(x(lon.toDouble()), size.height),
      strokeWidth = 1f
    )
    for (lat in -90..90 step 30) drawLine(
      AccentContainer.copy(
        alpha = if (lat == 0) 0.8f else 0.4f
      ), Offset(0f, y(lat.toDouble())), Offset(
        size.width, y(lat.toDouble())
      ),
      strokeWidth = if (lat == 0) 2f else 1f
    )
    radarLabel(
      measurer,
      "rejilla 30° — sin costas",
      Offset(size.width / 2f, size.height - 10f),
      TextMuted,
      9
    )

    // Ground track, broken where it wraps across the
    // date line.
    val path = Path()
    var prev: GeoPoint? = null
    groundTrack.forEach { g ->
      val p = prev
      if (
        p == null ||
          kotlin.math.abs(g.lonDeg - p.lonDeg) > 180.0
      ) path.moveTo(x(g.lonDeg), y(g.latDeg))
      else path.lineTo(x(g.lonDeg), y(g.latDeg))
      prev = g
    }
    drawPath(
      path,
      Color(0xFF55E08A),
      style = Stroke(width = 4f)
    )

    // Footprint: the circle of ground that sees the
    // satellite above the horizon.
    val footDeg = Math.toDegrees(
      acos(
        6371.0 / (
          6371.0 + track.altitudeKm.coerceAtLeast(1.0)
        )
      )
    )
    val sx = x(track.footprintLonDeg);
    val sy = y(track.footprintLatDeg)
    drawCircle(
      Info.copy(alpha = 0.18f),
      radius = (footDeg / 360.0 * size.width).toFloat(),
      center = Offset(sx, sy)
    )
    drawCircle(
      Info.copy(alpha = 0.7f),
      radius = (footDeg / 360.0 * size.width).toFloat(),
      center = Offset(sx, sy),
      style = Stroke(width = 2f)
    )
    drawCircle(
      Color.White, radius = 9f, center = Offset(sx, sy)
    )
    drawCircle(
      CardBg, radius = 3f, center = Offset(sx, sy)
    )

    if (fix != null) {
      val ox = x(fix.lonDeg); val oy = y(fix.latDeg)
      drawCircle(
        Heading, radius = 8f, center = Offset(ox, oy)
      )
      radarLabel(
        measurer,
        "TÚ",
        Offset(ox, oy - 16f),
        Heading,
        10
      )
    }
  }
}
```

## AimIndicator.kt

Capítulo 6. La guía de apuntado. Ver en el capítulo 6 el signo de la inclinación.

Ruta: `app/…/radio/ui/components/AimIndicator.kt`

### AimIndicator.kt, parte 1 de 4

```kotlin
package com.hj8mec.radio.ui.components

import androidx.compose.animation.core
  .animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape
  .RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.text.TextMeasurer
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.hj8mec.radio.satellite.PassPredictor
import com.hj8mec.radio.satellite.SkyPoint
import com.hj8mec.radio.satellite.model.TleRecord
import com.hj8mec.radio.ui.theme.Warning
import com.hj8mec.radio.ui.theme.Danger
import com.hj8mec.radio.ui.theme.Heading
import com.hj8mec.radio.ui.theme.Accent
import com.hj8mec.radio.ui.theme.ScopeFill
import com.hj8mec.radio.ui.theme.AccentContainer
import com.hj8mec.radio.ui.theme.CardBg
import com.hj8mec.radio.ui.theme.Info
import com.hj8mec.radio.ui.theme.TextMuted
import kotlinx.coroutines.delay
import java.util.Locale
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.min
import kotlin.math.sin

/**
 * Aim is "locked" when both angles are within this many
 * degrees — generous on purpose for a hand-held
 * antenna.
 */
private const val LOCK_TOLERANCE_DEG = 5f

/**
 * Half-width of the sighting view, in degrees: the
 * satellite shows on screen while it is this close to
 * where you point.
 */
private const val VIEW_HALF_RANGE_DEG = 45f

/**
 * Normalizes an angle difference (target - current) to
 * the -180..180 range.
 */
private fun angleDelta(
  target: Float, current: Float
): Float {
  var d = (target - current) % 360f
  if (d > 180f) d -= 360f
  if (d < -180f) d += 360f
  return d
}

/**
 * Predicted sky path of [tle] for the next [minutes]
 * minutes, refreshed every 15 s, for the aim display's
 * "where is it going" trail. Returns an empty list when
 * there is no target or no fix.
 */
@Composable
fun rememberSkyTrail(
  tle: TleRecord?,
  latDeg: Double?,
  lonDeg: Double?,
  altMeters: Double?,
  minutes: Int = 8
): List<SkyPoint> {
  var trail by remember {
    mutableStateOf(emptyList<SkyPoint>())
  }
  val key = tle?.noradId
  val latKey = latDeg?.let { Math.round(it * 100) }
  val lonKey = lonDeg?.let { Math.round(it * 100) }
  LaunchedEffect(key, latKey, lonKey) {
    if (
      tle == null || latDeg == null || lonDeg == null ||
        altMeters == null
    ) {
      trail = emptyList()
      return@LaunchedEffect
    }
    while (true) {
      trail = PassPredictor.skyTrail(
        tle,
        latDeg,
        lonDeg,
        altMeters,
        minutes = minutes
      )
      delay(15_000)
    }
  }
  return trail
}
```

### AimIndicator.kt, parte 2 de 4

```kotlin
/**
 * Antenna-aiming helper, built like a gun-sight: the
 * crosshair in the middle is where the phone (and the
 * antenna in line with it) points right now, and the
 * satellite is a dot that moves around it — move the
 * phone toward the dot until the dot sits inside the
 * centre ring. Big "turn right 12° / tilt up 8°" cards
 * say the same in words, and a sky map underneath shows
 * the satellite, its path for the next minutes, and
 * where you are pointing.
 */
@Composable
fun AimIndicator(
  targetAzimuthDeg: Double,
  targetElevationDeg: Double,
  deviceHeadingDeg: Float,
  devicePitchDeg: Float,
  modifier: Modifier = Modifier,
  trail: List<SkyPoint> = emptyList()
) {
  val azDelta = angleDelta(
    targetAzimuthDeg.toFloat(), deviceHeadingDeg
  )
  // Sighting convention: hold the phone vertically, top
  // edge pointed at the target; pitch 0 = level with
  // the horizon, pitch +90 = pointed straight up at
  // zenith.
  val pitch = devicePitchDeg.coerceIn(-90f, 90f)
  val elDelta = targetElevationDeg.toFloat() - pitch
  val azLocked = abs(azDelta) <= LOCK_TOLERANCE_DEG
  val elLocked = abs(elDelta) <= LOCK_TOLERANCE_DEG
  val locked = azLocked && elLocked
  val belowHorizon = targetElevationDeg < 0.0

  // Compass/tilt sensors jitter; a short animation
  // keeps the dot readable.
  val azShown by animateFloatAsState(
    azDelta, tween(140), label = "azDelta"
  )
  val elShown by animateFloatAsState(
    elDelta, tween(140), label = "elDelta"
  )
  val measurer = rememberTextMeasurer()

  Column(
    modifier = modifier,
    horizontalAlignment = Alignment.CenterHorizontally
  ) {
    Text(
      when {
        belowHorizon -> "Bajo el horizonte: aún no sale"
        locked -> "✓ Antena alineada"
        else -> "Mueve el celular hacia el punto"
      },
      color = when { belowHorizon ->
        TextMuted; locked -> Accent; else -> Warning
      },
      style = MaterialTheme.typography.titleMedium,
      fontWeight = FontWeight.Bold
    )
    Spacer(Modifier.height(8.dp))

    // ---- Gun-sight ------------
    Canvas(
      modifier =
        Modifier.fillMaxWidth(0.92f).aspectRatio(1f)
    ) {
      val radius =
        min(size.width, size.height) / 2f * 0.94f
      val center =
        Offset(size.width / 2f, size.height / 2f)
      val pxPerDeg = radius / VIEW_HALF_RANGE_DEG
      val accent = if (locked) Accent else Warning

      drawCircle(
        color = ScopeFill.copy(alpha = 0.55f),
        radius = radius,
        center = center
      )
      // Range rings: 15°, 30°, 45°, plus the lock zone
      listOf(15f, 30f, 45f).forEach {
        drawCircle(
          AccentContainer.copy(alpha = 0.55f),
          radius = it * pxPerDeg,
          center = center,
          style =
            Stroke(width = if (it == 45f) 3f else 1.5f)
        )
      }
      drawCircle(
        color = (if (locked) Accent else Heading).copy(
          alpha = 0.22f
        ),
        radius =
          LOCK_TOLERANCE_DEG * pxPerDeg, center = center
      )
      drawCircle(
        color = if (locked) Accent else Heading,
        radius = LOCK_TOLERANCE_DEG * pxPerDeg, center =
          center, style = Stroke(width = 4f)
      )
      // Crosshair
      val tick = LOCK_TOLERANCE_DEG * pxPerDeg * 0.6f
      drawLine(
        AccentContainer,
        Offset(center.x - radius, center.y),
        Offset(center.x - tick, center.y),
        strokeWidth = 2f
      )
      drawLine(
        AccentContainer,
        Offset(center.x + tick, center.y),
        Offset(center.x + radius, center.y),
        strokeWidth = 2f
      )
      drawLine(
        AccentContainer,
        Offset(center.x, center.y - radius),
        Offset(center.x, center.y - tick),
        strokeWidth = 2f
      )
      drawLine(
        AccentContainer,
        Offset(center.x, center.y + tick),
        Offset(center.x, center.y + radius),
        strokeWidth = 2f
      )

      fun toScreen(da: Float, de: Float) = Offset(
        center.x + da * pxPerDeg,
        center.y - de * pxPerDeg
      )

      // Where the satellite is heading: dashed path in
      // the same coordinates.
      if (trail.size >= 2) {
        val clip =
          Path().apply { addOval(Rect(center, radius)) }
        clipPath(clip) {
          val path = Path()
          trail.forEachIndexed { i, p ->
            val o = toScreen(
              angleDelta(
                p.azimuthDeg.toFloat(), deviceHeadingDeg
              ),
              p.elevationDeg.toFloat() - pitch
            )
            if (i == 0) path.moveTo(o.x, o.y) else path
              .lineTo(o.x, o.y)
          }
          drawPath(
            path, color = Info.copy(alpha = 0.8f),
            style = Stroke(
              width = 4f,
              pathEffect = PathEffect.dashPathEffect(
                floatArrayOf(14f, 12f)
              )
            )
          )
          trail.forEachIndexed { i, p ->
            if (i % 3 == 2) {
              val o = toScreen(
                angleDelta(
                  p.azimuthDeg.toFloat(),
                  deviceHeadingDeg
                ),
                p.elevationDeg.toFloat() - pitch
              )
              drawCircle(
                Info.copy(alpha = 0.7f),
                radius = 4f,
                center = o
              )
            }
          }
        }
      }

      // The satellite itself — pinned to the rim with
      // an arrow when it is outside the view.
      val raw = toScreen(azShown, elShown)
      val dx = raw.x - center.x
      val dy = raw.y - center.y
      val dist = hypot(dx, dy)
      val maxDist = radius - 22f
      val outside = dist > maxDist
      val pos = if (outside) Offset(
        center.x + dx / dist * maxDist,
        center.y + dy / dist * maxDist
      ) else raw
      val dotColor =
        if (belowHorizon) TextMuted else accent
      drawCircle(
        dotColor.copy(alpha = 0.25f),
        radius = 26f,
        center = pos
      )
      drawCircle(dotColor, radius = 13f, center = pos)
      drawCircle(CardBg, radius = 5f, center = pos)
      if (outside) {
        // Arrowhead just beyond the dot, pointing the
        // way to turn.
        val angle = Math
          .toDegrees(
            atan2(dy.toDouble(), dx.toDouble())
          )
          .toFloat() + 90f
        rotate(degrees = angle, pivot = pos) {
          val a = Path().apply {
            moveTo(pos.x, pos.y - 40f)
            lineTo(pos.x - 14f, pos.y - 18f)
            lineTo(pos.x + 14f, pos.y - 18f)
            close()
          }
          drawPath(a, dotColor)
        }
      }
      label(
        measurer,
        "SAT",
        Offset(pos.x, pos.y + 34f),
        dotColor,
        11
      )
      label(
        measurer,
        "arriba",
        Offset(center.x, center.y - radius + 14f),
        TextMuted,
        10
      )
      label(
        measurer,
        "abajo",
        Offset(center.x, center.y + radius - 14f),
        TextMuted,
        10
      )
    }
```

### AimIndicator.kt, parte 3 de 4

```kotlin
    Spacer(Modifier.height(8.dp))

    // ---- Plain-language instructions ------------
    Row(
      horizontalArrangement =
        Arrangement.spacedBy(8.dp),
      modifier = Modifier.fillMaxWidth()
    ) {
      InstructionCard(
        title = "Giro (acimut)",
        big = if (azLocked) "✓" else if (
          azDelta > 0
        ) "▶ ${"%.0f".format(Locale.US, azDelta)}°"
          else
            "◀ ${"%.0f".format(Locale.US, -azDelta)}" +
              "°",
        small = if (azLocked) "correcto" else if (
          azDelta > 0
        ) "gira a la derecha"
          else "gira a la izquierda",
        ok = azLocked,
        modifier = Modifier.weight(1f)
      )
      InstructionCard(
        title = "Inclinación",
        big = if (elLocked) "✓" else if (
          elDelta > 0
        ) "▲ ${"%.0f".format(Locale.US, elDelta)}°"
          else
            "▼ ${"%.0f".format(Locale.US, -elDelta)}" +
              "°",
        small = if (elLocked) "correcta" else if (
          elDelta > 0
        ) "sube el borde superior"
          else "baja el borde superior",
        ok = elLocked,
        modifier = Modifier.weight(1f)
      )
    }
    Spacer(Modifier.height(4.dp))
    Text(
      "Satélite: azimut ${
          "%.0f".format(Locale.US, targetAzimuthDeg)
        }" +
        "° · elevación ${
          "%.0f".format(Locale.US, targetElevationDeg)
        }" +
        "°   |   " +
        "Tú: rumbo ${
            "%.0f".format(
              Locale.US,
              (deviceHeadingDeg + 360f) % 360f
            )
          }" +
          "° · inclinación " +
          "${"%.0f".format(Locale.US, pitch)}°",
      color = TextMuted, style = MaterialTheme
        .typography.labelSmall, textAlign =
          TextAlign.Center
    )

    // ---- Sky map ------------
    Spacer(Modifier.height(14.dp))
    Text(
      "Mapa del cielo (norte arriba)",
      color = Heading,
      style = MaterialTheme.typography.labelSmall,
      fontWeight = FontWeight.Bold
    )
    Spacer(Modifier.height(4.dp))
    Canvas(
      modifier =
        Modifier.fillMaxWidth(0.72f).aspectRatio(1f)
    ) {
      val r = min(size.width, size.height) / 2f * 0.84f
      val c = Offset(size.width / 2f, size.height / 2f)
      fun sky(azDeg: Float, elDeg: Float): Offset {
        val rr =
          (90f - elDeg.coerceIn(0f, 90f)) / 90f * r
        val a = Math.toRadians(azDeg.toDouble())
        return Offset(
          c.x + (rr * sin(a)).toFloat(),
          c.y - (rr * cos(a)).toFloat()
        )
      }
      drawCircle(
        ScopeFill.copy(alpha = 0.55f),
        radius = r,
        center = c
      )
      drawCircle(
        AccentContainer.copy(alpha = 0.8f),
        radius = r,
        center = c,
        style = Stroke(width = 3f)
      )
      drawCircle(
        AccentContainer.copy(alpha = 0.45f),
        radius = r * 2f / 3f,
        center = c,
        style = Stroke(width = 1.5f)
      )
      drawCircle(
        AccentContainer.copy(alpha = 0.45f),
        radius = r / 3f,
        center = c,
        style = Stroke(width = 1.5f)
      )
      drawLine(
        AccentContainer.copy(alpha = 0.4f),
        Offset(c.x - r, c.y),
        Offset(c.x + r, c.y),
        strokeWidth = 1.5f
      )
      drawLine(
        AccentContainer.copy(alpha = 0.4f),
        Offset(c.x, c.y - r),
        Offset(c.x, c.y + r),
        strokeWidth = 1.5f
      )
      label(
        measurer,
        "N",
        Offset(c.x, c.y - r - 14f),
        Danger,
        13
      )
      label(
        measurer,
        "S",
        Offset(c.x, c.y + r + 14f),
        TextMuted,
        13
      )
      label(
        measurer,
        "E",
        Offset(c.x + r + 14f, c.y),
        TextMuted,
        13
      )
      label(
        measurer,
        "O",
        Offset(c.x - r - 14f, c.y),
        TextMuted,
        13
      )
      label(
        measurer,
        "30°",
        Offset(c.x + r / 3f * 2f + 2f, c.y - 9f),
        TextMuted,
        9
      )
      label(
        measurer,
        "60°",
        Offset(c.x + r / 3f + 2f, c.y - 9f),
        TextMuted,
        9
      )

      val satPos = sky(
        targetAzimuthDeg.toFloat(),
        targetElevationDeg.toFloat()
      )
      val aim =
        sky(deviceHeadingDeg, pitch.coerceAtLeast(0f))

      if (trail.size >= 2) {
        val path = Path()
        trail.forEachIndexed { i, p ->
          val o = sky(
            p.azimuthDeg.toFloat(),
            p.elevationDeg.toFloat()
          )
          if (i == 0) path.moveTo(o.x, o.y) else path
            .lineTo(o.x, o.y)
        }
        drawPath(
          path,
          Info.copy(alpha = 0.85f),
          style = Stroke(
            width = 4f,
            pathEffect = PathEffect.dashPathEffect(
              floatArrayOf(12f, 10f)
            )
          )
        )
      }
      // Thin guide from where you point to the
      // satellite.
      drawLine(
        Warning.copy(alpha = 0.5f),
        aim,
        satPos,
        strokeWidth = 2f
      )
      // Where the phone points: ring with cross.
      val pointColor = if (locked) Accent else Heading
      drawCircle(
        pointColor,
        radius = 12f,
        center = aim,
        style = Stroke(width = 4f)
      )
      drawLine(
        pointColor,
        Offset(aim.x - 18f, aim.y),
        Offset(aim.x + 18f, aim.y),
        strokeWidth = 3f
      )
      drawLine(
        pointColor,
        Offset(aim.x, aim.y - 18f),
        Offset(aim.x, aim.y + 18f),
        strokeWidth = 3f
      )
      // Satellite
      val satColor = if (
        belowHorizon
      ) TextMuted else if (locked) Accent else Warning
      drawCircle(
        satColor.copy(alpha = 0.3f),
        radius = 20f,
        center = satPos
      )
      drawCircle(
        satColor, radius = 10f, center = satPos
      )
      label(
        measurer,
        "SAT",
        Offset(satPos.x, satPos.y - 24f),
        satColor,
        11
      )
    }
    Spacer(Modifier.height(4.dp))
    Row(
      horizontalArrangement =
        Arrangement.spacedBy(14.dp)
    ) {
      Legend("● SATÉLITE", Warning)
      Legend("⊕ Hacia donde apuntas", Heading)
      Legend("┄ SU RUTA", Info)
    }
    Spacer(Modifier.height(6.dp))
    Text(
      "Sostén el celular en vertical, con el " +
        "borde superior apuntando al cielo como si " +
        "miraras a través de él. Aleja metales y el " +
        "imán de la antena del celular: falsean la " +
        "brújula.",
      color = TextMuted, style = MaterialTheme
        .typography.labelSmall, textAlign =
          TextAlign.Center
    )
  }
}
```

### AimIndicator.kt, parte 4 de 4

```kotlin
@Composable
private fun Legend(text: String, color: Color) {
  Text(
    text,
    color = color,
    style = MaterialTheme.typography.labelSmall
  )
}

@Composable
private fun InstructionCard(
  title: String,
  big: String,
  small: String,
  ok: Boolean,
  modifier: Modifier = Modifier
) {
  val color = if (ok) Accent else Warning
  Column(
    modifier = modifier
      .background(CardBg, RoundedCornerShape(8.dp))
      .border(
        BorderStroke(
          if (ok) 2.dp else 1.dp,
          color.copy(alpha = if (ok) 0.9f else 0.5f)
        ),
        RoundedCornerShape(8.dp)
      )
      .padding(horizontal = 8.dp, vertical = 8.dp),
    horizontalAlignment = Alignment.CenterHorizontally
  ) {
    Text(
      title,
      color = TextMuted,
      style = MaterialTheme.typography.labelSmall
    )
    Text(
      big,
      color = color,
      style = MaterialTheme.typography.headlineSmall,
      fontWeight = FontWeight.Bold
    )
    Text(
      small,
      color = color,
      style = MaterialTheme.typography.labelSmall,
      textAlign = TextAlign.Center
    )
  }
}

/** Draws [text] centred on [at]. */
private fun DrawScope.label(
  measurer: TextMeasurer,
  text: String,
  at: Offset,
  color: Color,
  sizeSp: Int
) {
  val layout = measurer.measure(
    text,
    TextStyle(
      color = color,
      fontSize = sizeSp.sp,
      fontWeight = FontWeight.Bold
    )
  )
  drawText(
    layout,
    topLeft = Offset(
      at.x - layout.size.width / 2f,
      at.y - layout.size.height / 2f
    )
  )
}
```

## Waterfall.kt

Capítulo 6. La cascada.

Ruta: `app/…/radio/ui/components/Waterfall.kt`

### Waterfall.kt, parte 1 de 3

```kotlin
package com.hj8mec.radio.ui.components

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import com.hj8mec.radio.ui.theme.Warning
import com.hj8mec.radio.ui.theme.Danger
import com.hj8mec.radio.ui.theme.Accent
import com.hj8mec.radio.ui.theme.ScopeFill
import com.hj8mec.radio.ui.theme.AccentContainer
import com.hj8mec.radio.ui.theme.AppBg
import com.hj8mec.radio.ui.theme.TextMuted

private const val WATERFALL_BINS = 256
private const val WATERFALL_ROWS = 160

/**
 * Signal-strength colours. Noise stays black-blue; what
 * rises above it goes blue, cyan, green, yellow, red
 * and white. Cold background and warm signals, so a
 * weak trace is visible and "nothing there" looks like
 * nothing.
 */
private val RAMP = listOf(
  0.00f to Color(0xFF010208),
  0.14f to Color(0xFF05102A),
  0.25f to Color(0xFF0C388C),
  0.40f to Color(0xFF0096D2),
  0.54f to Color(0xFF1FD05A),
  0.70f to Color(0xFFF0E614),
  0.86f to Color(0xFFF5461E),
  1.00f to Color(0xFFFFFFFF)
)

fun waterfallRampColor(v: Float): Color {
  val c = v.coerceIn(0f, 1f)
  val hi =
    RAMP.indexOfFirst { it.first >= c }.coerceAtLeast(1)
  val (a, from) = RAMP[hi - 1]
  val (b, to) = RAMP[hi]
  return lerpColor(from, to, (c - a) / (b - a))
}

private fun rampColorInt(v: Float): Int =
  waterfallRampColor(v).toArgbInt()

private fun lerpColor(
  a: Color, b: Color, t: Float
): Color {
  val tt = t.coerceIn(0f, 1f)
  return Color(
    red = a.red + (b.red - a.red) * tt,
    green = a.green + (b.green - a.green) * tt,
    blue = a.blue + (b.blue - a.blue) * tt
  )
}

private fun Color.toArgbInt(): Int =
  android.graphics.Color.argb(
  255, (red * 255).toInt()
    .coerceIn(0, 255), (green * 255).toInt()
    .coerceIn(0, 255), (blue * 255).toInt()
    .coerceIn(0, 255)
)

/**
 * Scrolling audio-spectrum waterfall, SDR-style:
 * [pushSpectrum] adds one new row at the top and shifts
 * everything else down. Purely a visual aid for finding
 * activity by ear+eye — this reads the microphone, not
 * raw RF.
 *
 * Pixels are kept in a plain IntArray and blitted with
 * setPixels each frame; rows are shifted with
 * System.arraycopy, which is overlap-safe (unlike
 * Canvas.drawBitmap onto its own backing bitmap, which
 * is not).
 */
class WaterfallState {
  private val pixels =
    IntArray(WATERFALL_BINS * WATERFALL_ROWS)
  val bitmap: android.graphics.Bitmap =
    android.graphics.Bitmap.createBitmap(
    WATERFALL_BINS, WATERFALL_ROWS, android.graphics
      .Bitmap.Config.ARGB_8888
  )
  var version by mutableIntStateOf(0)
    private set

  /**
   * The newest row (one value per pixel), for the
   * spectrum trace.
   */
  val latest = FloatArray(WATERFALL_BINS)
  private val recent =
    Array(10) { FloatArray(WATERFALL_BINS) }
  private var rows = 0

  fun pushSpectrum(spectrum: FloatArray) {
    if (spectrum.isEmpty()) return
    System.arraycopy(
      pixels,
      0,
      pixels,
      WATERFALL_BINS,
      WATERFALL_BINS * (WATERFALL_ROWS - 1)
    )
    // Every input bin lands in some pixel (the
    // strongest wins), whatever the two sizes are.
    for (x in 0 until WATERFALL_BINS) {
      val start = x * spectrum.size / WATERFALL_BINS
      val end = (
        (x + 1) * spectrum.size / WATERFALL_BINS
      ).coerceAtLeast(start + 1)
      var max = 0f
      for (
        i in start until end.coerceAtMost(spectrum.size)
      ) if (spectrum[i] > max) max = spectrum[i]
      latest[x] = max
      pixels[x] = rampColorInt(max)
    }
    latest.copyInto(recent[rows++ % recent.size])

    bitmap.setPixels(
      pixels,
      0,
      WATERFALL_BINS,
      0,
      0,
      WATERFALL_BINS,
      WATERFALL_ROWS
    )
    version++
  }
```

### Waterfall.kt, parte 2 de 3

```kotlin
  /**
   * Forget what is on screen (another satellite or
   * frequency).
   */
  fun clear() {
    pixels.fill(rampColorInt(0f))
    latest.fill(0f)
    recent.forEach { it.fill(0f) }
    bitmap.setPixels(
      pixels,
      0,
      WATERFALL_BINS,
      0,
      0,
      WATERFALL_BINS,
      WATERFALL_ROWS
    )
    version++
  }

  /**
   * Highest value of the last rows between two
   * horizontal positions (0..1).
   */
  fun peakBetween(from: Float, to: Float): Float {
    val a = (from * WATERFALL_BINS).toInt()
      .coerceIn(0, WATERFALL_BINS - 1)
    val b = (to * WATERFALL_BINS).toInt()
      .coerceIn(a, WATERFALL_BINS - 1)
    var max = 0f
    for (row in recent) for (x in a..b) if (
      row[x] > max
    ) max = row[x]
    return max
  }
}

@Composable
fun rememberWaterfallState(): WaterfallState =
  remember { WaterfallState() }

/**
 * Spectrum trace over a scrolling waterfall.
 * [markerFraction], when given, marks where the
 * receiver is listening (0f = left edge, 1f = right
 * edge) with short ticks at the edges, so the marker
 * never covers the signal itself.
 */
@Composable
fun Waterfall(
  state: WaterfallState,
  modifier: Modifier = Modifier,
  markerFraction: Float? = null,
  showTrace: Boolean = false
) {
  // read to force recomposition whenever a new row is
  // pushed
  val version = state.version

  Column(modifier = modifier.fillMaxWidth()) {
    if (showTrace) {
      Canvas(
        modifier = Modifier.fillMaxWidth().height(64.dp)
      ) {
        if (version < 0) return@Canvas
        drawRect(color = Color(0xFF010208))
        drawFrequencyGrid(size)
        fun yOf(v: Float) =
          size.height * (1f - v.coerceIn(0f, 1f))
        // Noise floor and +10 dB: whatever stays below
        // the upper line is hard to call a signal.
        for (
          (db, alpha) in listOf(
            0.0 to 0.55f, 10.0 to 0.30f
          )
        ) {
          val y = yOf(
            com.hj8mec.radio.sensors.WaterfallScale
              .value(db)
          )
          drawLine(
            color = Color.White.copy(alpha = alpha),
            start = Offset(0f, y),
            end = Offset(size.width, y),
            strokeWidth = 1f
          )
        }
        val step = size.width / (state.latest.size - 1)
        val path = androidx.compose.ui.graphics.Path()
        state.latest.forEachIndexed { x, v ->
          if (x == 0) path.moveTo(0f, yOf(v)) else path
            .lineTo(x * step, yOf(v))
        }
        drawPath(
          path,
          color = Color(0xFF4FE3FF),
          style = androidx.compose.ui.graphics.drawscope
            .Stroke(width = 1.5f)
        )
        if (markerFraction != null) drawMarker(
          markerFraction, size
        )
      }
    }
    Canvas(
      modifier = Modifier.fillMaxWidth().height(200.dp)
    ) {
      if (version < 0) return@Canvas
      drawWaterfallBitmap(state, size)
      drawFrequencyGrid(size)
      if (markerFraction != null) drawMarker(
        markerFraction, size
      )
    }
  }
}

private fun DrawScope.drawMarker(
  fraction: Float, dstSize: Size
) {
  val x = dstSize.width * fraction.coerceIn(0f, 1f)
  val tick =
    9.dp.toPx().coerceAtMost(dstSize.height / 4)
  for (
    (from, to) in listOf(
      0f to tick,
      dstSize.height - tick to dstSize.height
    )
  ) {
    drawLine(
      color = Warning,
      start = Offset(x, from),
      end = Offset(x, to),
      strokeWidth = 4f
    )
  }
}
```

### Waterfall.kt, parte 3 de 3

```kotlin
private fun DrawScope.drawWaterfallBitmap(
  state: WaterfallState, dstSize: Size
) {
  drawImage(
    image = state.bitmap.asImageBitmap(),
    dstOffset = IntOffset.Zero,
    dstSize = IntSize(
      dstSize.width.toInt(), dstSize.height.toInt()
    )
  )
}

/**
 * Faint vertical gridlines at quarter-width, like an
 * oscilloscope graticule.
 */
private fun DrawScope.drawFrequencyGrid(dstSize: Size) {
  listOf(0.25f, 0.5f, 0.75f).forEach { frac ->
    val x = dstSize.width * frac
    drawLine(
      color = AccentContainer.copy(alpha = 0.35f),
      start = Offset(x, 0f),
      end = Offset(x, dstSize.height),
      strokeWidth = 1f
    )
  }
}

/**
 * Legend for the waterfall color ramp: a horizontal
 * gradient bar with dB reference labels, matching
 * [waterfallRampColor] exactly so it stays truthful to
 * what's actually drawn (this isn't a decorative
 * approximation).
 */
@Composable
fun WaterfallColorScale(modifier: Modifier = Modifier) {
  val stops = remember {
    (0..20)
      .map { i ->
        i / 20f to waterfallRampColor(i / 20f)
      }
      .toTypedArray()
  }
  Column(modifier = modifier) {
    Canvas(
      modifier = Modifier.fillMaxWidth().height(14.dp)
    ) {
      drawRect(
        brush =
          Brush.horizontalGradient(colorStops = stops)
      )
    }
    Row(
      modifier = Modifier.fillMaxWidth(),
      horizontalArrangement = Arrangement.SpaceBetween
    ) {
      Text(
        "RUIDO",
        color = TextMuted,
        style = MaterialTheme.typography.labelSmall
      )
      Text(
        "+14 dB",
        color = TextMuted,
        style = MaterialTheme.typography.labelSmall
      )
      Text(
        "+29 dB o más",
        color = TextMuted,
        style = MaterialTheme.typography.labelSmall
      )
    }
  }
}
```

## Panels.kt

Capítulo 6. Paneles comunes.

Ruta: `app/…/radio/ui/components/Panels.kt`

### Panels.kt, parte 1 de 2

```kotlin
package com.hj8mec.radio.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape
  .RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.hj8mec.radio.ui.theme.Heading
import com.hj8mec.radio.ui.theme.Accent
import com.hj8mec.radio.ui.theme.CardBg
import com.hj8mec.radio.ui.theme.TextMuted
import com.hj8mec.radio.ui.theme.TextSecondary
import com.hj8mec.radio.ui.theme.Outline
import com.hj8mec.radio.ui.theme.TextPrimary
import com.hj8mec.radio.ui.theme.AccentContainer

/** Heading that starts a block of controls or data. */
@Composable
fun SectionLabel(
  text: String, modifier: Modifier = Modifier
) {
  Text(
    text,
    color = Heading,
    style = MaterialTheme.typography.titleSmall,
    modifier =
      modifier.padding(top = 18.dp, bottom = 8.dp)
  )
}

/**
 * A rounded card with an optional accent edge — the one
 * container every screen groups content in.
 */
@Composable
fun Panel(
  modifier: Modifier = Modifier,
  accent: Color = Outline,
  content: @Composable ColumnScope.() -> Unit
) {
  Column(
    modifier = modifier
      .fillMaxWidth()
      .background(CardBg, RoundedCornerShape(18.dp))
      .border(
        BorderStroke(
          1.dp,
          accent.copy(
            alpha = if (accent == Outline) 1f else 0.45f
          )
        ),
        RoundedCornerShape(18.dp)
      )
      .padding(14.dp),
    content = content
  )
}

/**
 * Title and one line of explanation at the top of a
 * screen.
 */
@Composable
fun ScreenHeader(title: String, subtitle: String) {
  Column(
    modifier =
      Modifier.fillMaxWidth().padding(bottom = 6.dp)
  ) {
    Text(
      title,
      color = TextPrimary,
      style = MaterialTheme.typography.headlineSmall
    )
    Text(
      subtitle,
      color = TextMuted,
      style = MaterialTheme.typography.bodySmall
    )
  }
}

/** Rounded frame for waterfalls and other graphics. */
@Composable
fun ScreenCard(
  modifier: Modifier = Modifier,
  content: @Composable () -> Unit
) {
  Box(
    modifier = modifier
      .clip(RoundedCornerShape(14.dp))
      .border(
        BorderStroke(1.dp, Outline),
        RoundedCornerShape(14.dp)
      )
  ) { content() }
}

/**
 * Two or more equal-width options in one rounded bar.
 */
@Composable
fun Segmented(
  options: List<String>,
  selectedIndex: Int,
  modifier: Modifier = Modifier,
  onSelect: (Int) -> Unit
) {
  Row(
    modifier = modifier
      .fillMaxWidth()
      .background(CardBg, RoundedCornerShape(16.dp))
      .padding(4.dp)
  ) {
    options.forEachIndexed { i, text ->
      val on = i == selectedIndex
      Column(
        modifier = Modifier
          .weight(1f)
          .clip(RoundedCornerShape(12.dp))
          .background(
            if (
              on
            ) AccentContainer else Color.Transparent
          )
          .clickable { onSelect(i) }
          .padding(vertical = 12.dp, horizontal = 2.dp),
        horizontalAlignment =
          Alignment.CenterHorizontally
      ) {
        Text(
          text, color =
            if (on) TextPrimary else TextMuted,
          // Five or more options only fit a phone in
          // the smaller size.
          style = if (
            options.size > 4
          ) MaterialTheme.typography
            .labelMedium else MaterialTheme.typography
              .labelLarge,
          maxLines = 1, overflow = TextOverflow.Ellipsis
        )
      }
    }
  }
}
```

### Panels.kt, parte 2 de 2

```kotlin
/**
 * Filled pill used for status words (ACTIVO, VISIBLE,
 * EN VIVO…).
 */
@Composable
fun StatusPill(
  text: String, color: Color, filled: Boolean = false
) {
  Text(
    text,
    color = if (filled) CardBg else color,
    style = MaterialTheme.typography.labelSmall,
    fontWeight = FontWeight.Bold,
    modifier = Modifier
      .background(
        if (filled) color else color.copy(
          alpha = 0.12f
        ),
        RoundedCornerShape(10.dp)
      )
      .border(
        BorderStroke(1.dp, color.copy(alpha = 0.7f)),
        RoundedCornerShape(10.dp)
      )
      .padding(horizontal = 8.dp, vertical = 2.dp)
  )
}

/**
 * Label on the left, value on the right — for
 * frequency/mode/antenna sheets.
 */
@Composable
fun KeyValueRow(
  key: String, value: String, valueColor: Color = Accent
) {
  Row(
    modifier =
      Modifier.fillMaxWidth().padding(vertical = 2.dp),
    horizontalArrangement = Arrangement.SpaceBetween,
    verticalAlignment = Alignment.Top
  ) {
    Text(
      key,
      color = TextMuted,
      style = MaterialTheme.typography.labelSmall
    )
    Spacer(Modifier.width(12.dp))
    Text(
      value,
      color = valueColor,
      style = MaterialTheme.typography.labelSmall,
      fontWeight = FontWeight.Bold,
      textAlign =
        androidx.compose.ui.text.style.TextAlign.End,
      modifier = Modifier.weight(1f)
    )
  }
}

@Composable
fun MutedNote(
  text: String, modifier: Modifier = Modifier
) {
  Text(
    text,
    color = TextSecondary.copy(alpha = 0.8f),
    style = MaterialTheme.typography.labelSmall,
    modifier = modifier
  )
}

@Composable
fun VSpace(dp: Int) = Spacer(Modifier.height(dp.dp))
```

## ConsoleChip.kt

Capítulo 6. Botones de opción.

Ruta: `app/…/radio/ui/components/ConsoleChip.kt`

```kotlin
package com.hj8mec.radio.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.defaultMinSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape
  .RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import com.hj8mec.radio.ui.theme.Accent
import com.hj8mec.radio.ui.theme.AppBg
import com.hj8mec.radio.ui.theme.CardBgHigh

/**
 * A rounded toggle / action chip, tall enough to hit
 * with a thumb.
 */
@Composable
fun ConsoleChip(
  label: String,
  selected: Boolean,
  accent: Color = Accent,
  onClick: () -> Unit
) {
  val shape = RoundedCornerShape(22.dp)
  Box(
    modifier = Modifier
      .padding(vertical = 2.dp)
      .clip(shape)
      .background(if (selected) accent else CardBgHigh)
      .border(
        1.dp,
        accent.copy(
          alpha = if (selected) 1f else 0.45f
        ),
        shape
      )
      .clickable(onClick = onClick)
      .defaultMinSize(minHeight = 42.dp)
      .padding(horizontal = 16.dp, vertical = 9.dp),
    contentAlignment = Alignment.Center
  ) {
    Text(
      label,
      color = if (selected) AppBg else accent,
      style = MaterialTheme.typography.labelLarge
    )
  }
}
```

## TelemetryPanel.kt

Capítulo 6. El panel de datos.

Ruta: `app/…/radio/ui/components/TelemetryPanel.kt`

```kotlin
package com.hj8mec.radio.ui.components

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape
  .RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.hj8mec.radio.ui.theme.Warning
import com.hj8mec.radio.ui.theme.Heading
import com.hj8mec.radio.ui.theme.Accent
import com.hj8mec.radio.ui.theme.AccentContainer
import com.hj8mec.radio.ui.theme.CardBg
import com.hj8mec.radio.ui.theme.TextMuted

/**
 * One labeled telemetry readout line: "UPLINK 292-317
 * MHz".
 */
data class TelemetryRow(
  val label: String,
  val value: String,
  val accent: Color? = null
)

/**
 * A clear, HUD-style telemetry block — not raw prose, a
 * labeled readout — used to surface frequency data
 * alongside live tracking so the operator can read it
 * at a glance while aiming.
 */
@Composable
fun TelemetryPanel(
  title: String,
  rows: List<TelemetryRow>,
  modifier: Modifier = Modifier,
  footnote: String? = null
) {
  Card(
    colors =
      CardDefaults.cardColors(containerColor = CardBg),
    shape = RoundedCornerShape(16.dp),
    modifier = modifier
  ) {
    Column(modifier = Modifier.padding(12.dp)) {
      Text(
        title,
        color = Heading,
        style = MaterialTheme.typography.titleSmall
      )
      Spacer(Modifier.height(6.dp))
      rows.forEach { row ->
        Row(
          modifier = Modifier.fillMaxWidth()
            .padding(vertical = 2.dp),
          horizontalArrangement =
            Arrangement.SpaceBetween
        ) {
          Text(
            row.label,
            color = TextMuted,
            style = MaterialTheme.typography.labelSmall
          )
          Text(
            row.value,
            color = row.accent ?: Accent,
            style = MaterialTheme.typography.bodyMedium,
            fontWeight = FontWeight.Bold
          )
        }
        androidx.compose.material3.Divider(
          color = AccentContainer.copy(alpha = 0.25f)
        )
      }
      if (footnote != null) {
        Spacer(Modifier.height(4.dp))
        Text(
          footnote,
          color = TextMuted,
          style = MaterialTheme.typography.labelSmall
        )
      }
    }
  }
}
```

---

[← Anterior](12-pantallas-arranque-estado-y-estilo.md) · [Índice](../README.md) · [Siguiente →](14-pantallas-entrada-y-radar.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
