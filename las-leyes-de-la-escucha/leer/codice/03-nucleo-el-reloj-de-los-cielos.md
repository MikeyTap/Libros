[← Anterior](02-nucleo-identidad-y-censo-de-los-cielos.md) · [Índice](../README.md) · [Siguiente →](04-nucleo-la-puerta-de-cobre.md)

# Códice, tomo III. Núcleo: el reloj de los cielos

Elementos orbitales, pases y Doppler.

## SatelliteInfo.kt

Capítulo 5. Los tipos de datos orbitales.

Ruta: `core/…/radio/satellite/model/SatelliteInfo.kt`

```kotlin
package com.hj8mec.radio.satellite.model

/**
 * A satellite as loaded from a CelesTrak TLE record.
 */
data class TleRecord(
  val name: String,
  val line1: String,
  val line2: String,
  /**
   * Real catalogue number when it does not fit the
   * 5-digit TLE field (see OmmToTle).
   */
  val catalogOverride: Int? = null
) {
  val noradId: Int
    get() = catalogOverride
      ?: parseCatalogNumber(line1.substring(2, 7))

  private companion object {
    private const val ALPHA5 =
      "ABCDEFGHJKLMNPQRSTUVWXYZ"

    /**
     * Plain digits, or "Alpha-5" (A0948 = 100948) for
     * numbers beyond 99999.
     */
    fun parseCatalogNumber(field: String): Int {
      val t = field.trim()
      t.toIntOrNull()?.let { return it }
      val idx = ALPHA5.indexOf(
        t.firstOrNull()?.uppercaseChar() ?: return -1
      )
      val rest = t.drop(1).toIntOrNull() ?: return -1
      return if (idx < 0) -1 else (
        10 + idx
      ) * 10_000 + rest
    }
  }
}

/**
 * Instantaneous look-angle solution for one satellite,
 * as seen from the observer.
 */
data class SatelliteTrack(
  val tle: TleRecord,
  val azimuthDeg: Double,
  val elevationDeg: Double,
  val rangeKm: Double,
  val isAboveHorizon: Boolean,
  val footprintLatDeg: Double,
  val footprintLonDeg: Double,
  val altitudeKm: Double,
  /**
   * Line-of-sight speed in km/s, predict4java
   * convention: positive = receding, negative =
   * approaching. Drives Doppler correction — see
   * [com.hj8mec.radio.sensors.sstv.Doppler].
   */
  val rangeRateKmSec: Double = 0.0
)
```

## TleRepository.kt

Capítulo 5. Descarga y conserva los elementos orbitales.

Ruta: `core/…/radio/satellite/TleRepository.kt`

### TleRepository.kt, parte 1 de 3

```kotlin
package com.hj8mec.radio.satellite

import android.content.Context
import com.hj8mec.radio.satellite.model.TleRecord
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.sync.withPermit
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import java.io.File
import java.util.concurrent.TimeUnit

/**
 * Fetches TLEs from CelesTrak and caches them to disk
 * so the app still shows the last-known constellation
 * when offline in the field.
 */
class TleRepository(private val context: Context) {

  private val client = OkHttpClient.Builder()
    .connectTimeout(10, TimeUnit.SECONDS)
    .readTimeout(10, TimeUnit.SECONDS)
    .build()

  private val cacheFile =
    File(context.filesDir, "tle_cache.txt")

  private val specialCache =
    File(context.filesDir, "special_tle_cache.txt")

  /**
   * How many satellites of the last [fetchByCatalogIds]
   * call came from the network (0 = offline, cache
   * only).
   */
  @Volatile
  var lastFreshCount: Int = 0
    private set

  /**
   * TLEs saved by the last successful download, so
   * tracking works in the field without internet.
   */
  fun readSpecialCache(): List<TleRecord> {
    if (!specialCache.exists()) return emptyList()
    val lines = runCatching {
      specialCache.readLines()
    }.getOrDefault(emptyList())
    val out = ArrayList<TleRecord>()
    var i = 0
    while (i + 3 < lines.size) {
      val id = lines[i].removePrefix("#").toIntOrNull()
      if (
        lines[i].startsWith("#") && id != null &&
          lines[i + 2].startsWith("1 ") &&
          lines[i + 3].startsWith("2 ")
      ) {
        out.add(
          TleRecord(
            lines[i + 1],
            lines[i + 2],
            lines[i + 3],
            catalogOverride = id
          )
        )
        i += 4
      } else i++
    }
    return out
  }

  private fun writeSpecialCache(
    records: Collection<TleRecord>
  ) {
    runCatching {
      specialCache.writeText(
        records.joinToString("\n") {
          "#${it.noradId}\n${it.name}\n${it.line1}" +
            "\n${it.line2}"
        }
      )
    }
  }

  /**
   * Downloads the TLEs (a few in parallel), keeps the
   * last good copy of any satellite that fails this
   * time, and saves the lot to disk. Offline, it simply
   * returns the saved copies.
   */
  suspend fun fetchByCatalogIds(
    ids: List<Int>
  ): List<TleRecord> = withContext(Dispatchers.IO) {
    val gate = kotlinx.coroutines.sync.Semaphore(6)
    val bulk = runCatching {
      fetchSatnogsBulk(ids.toSet())
    }.getOrDefault(emptyMap())
    val missing = ids.filter { it !in bulk }
    val single: Map<Int, TleRecord> =
      kotlinx.coroutines.coroutineScope {
      missing.map { id ->
        async {
          gate.withPermit {
            // CelesTrak first; it refuses repeat
            // downloads within ~2 h and is sometimes
            // unreachable, so SatNOGS DB is the second
            // source.
            val tle = runCatching {
              val url =
                "https://celestrak.org/NORAD/eleme" +
                  "nts/gp.php?CATNR=$id&FORMAT=tle"
              fetchAndParse(url).firstOrNull()
            }.getOrNull()
              ?: (
                if (id > 99_999) runCatching {
                  fetchOmm(id)
                }.getOrNull() else null
              )
              ?: runCatching {
                fetchSatnogs(id)
              }.getOrNull()
            tle?.let {
              id to it.copy(catalogOverride = id)
            }
          }
        }
      }.awaitAll().filterNotNull().toMap()
    }
    val fresh: Map<Int, TleRecord> = bulk + single
    lastFreshCount = fresh.size
    val cached =
      readSpecialCache().associateBy { it.noradId }
    if (fresh.isNotEmpty()) writeSpecialCache(
      (cached + fresh).values
    )
    ids.mapNotNull { fresh[it] ?: cached[it] }
  }
```

### TleRepository.kt, parte 2 de 3

```kotlin
  /**
   * Second source: SatNOGS DB serves the same
   * Space-Track elements without rate limiting.
   */
  private fun fetchSatnogs(id: Int): TleRecord? {
    val query = satnogsAliases[id] ?: id
    val request = Request.Builder()
      .url(
        "https://db.satnogs.org/api/tle/?norad_cat" +
          "_id=$query&format=json"
      )
      .build()
    client.newCall(request).execute().use { response ->
      if (!response.isSuccessful) return null
      val arr = org.json.JSONArray(
        response.body?.string() ?: return null
      )
      if (arr.length() == 0) return null
      return satnogsRecord(arr.getJSONObject(0), id)
    }
  }

  /**
   * Real catalogue number -> temporary number SatNOGS
   * uses for the same object.
   */
  private val satnogsAliases = mapOf(66766 to 98515)

  private fun satnogsRecord(
    o: org.json.JSONObject, id: Int
  ): TleRecord? {
    val name =
      o.getString("tle0").removePrefix("0 ").trim()
    var l1 = o.getString("tle1").trim()
    var l2 = o.getString("tle2").trim()
    if (l1.length < 69 || l2.length < 69) return null
    // Numbers above 99999 come as Alpha-5 ("A1101");
    // SGP4 wants digits, the real id travels in
    // catalogOverride.
    if (
      !l1.substring(2, 7).trim().all { it.isDigit() }
    ) {
      val body = l1.substring(0, 2) + "99999" + l1
        .substring(7, 68)
      l1 = body + OmmToTle.checksum(body)
    }
    if (
      !l2.substring(2, 7).trim().all { it.isDigit() }
    ) {
      val body = l2.substring(0, 2) + "99999" + l2
        .substring(7, 68)
      l2 = body + OmmToTle.checksum(body)
    }
    return TleRecord(name, l1, l2, catalogOverride = id)
  }

  /**
   * One request for the whole SatNOGS DB set (what
   * SatHunter does) instead of one per satellite.
   */
  private fun fetchSatnogsBulk(
    wanted: Set<Int>
  ): Map<Int, TleRecord> {
    val request = Request.Builder()
      .url(
        "https://db.satnogs.org/api/tle/?format=json"
      )
      .build()
    val out = HashMap<Int, TleRecord>()
    client.newCall(request).execute().use { response ->
      if (!response.isSuccessful) return out
      val arr = org.json.JSONArray(
        response.body?.string() ?: return out
      )
      for (k in 0 until arr.length()) {
        val o = arr.getJSONObject(k)
        // SatNOGS files some new objects under a
        // temporary 98xxx number (T.MicroSat-1 is
        // 98515) while the element set itself carries
        // the real catalogue number (66766): match on
        // both.
        val listed = o.optInt("norad_cat_id", -1)
        val inLine = o.optString("tle1")
          .takeIf { it.length >= 7 }?.substring(2, 7)
          ?.trim()?.toIntOrNull()
          ?: -1
        val id = when {
          listed in wanted -> listed
          inLine in wanted -> inLine
          else -> continue
        }
        if (id in out) continue
        satnogsRecord(o, id)?.let { out[id] = it }
      }
    }
    return out
  }

  /**
   * Objects numbered above 99999 only exist as JSON/OMM
   * on CelesTrak; rebuild a TLE from it.
   */
  private fun fetchOmm(id: Int): TleRecord? {
    val request = Request.Builder()
      .url(
        "https://celestrak.org/NORAD/elements/gp.p" +
          "hp?CATNR=$id&FORMAT=json"
      )
      .build()
    client.newCall(request).execute().use { response ->
      if (!response.isSuccessful) return null
      val arr = org.json.JSONArray(
        response.body?.string() ?: return null
      )
      if (arr.length() == 0) return null
      val o = arr.getJSONObject(0)
      return OmmToTle.build(
        OmmElements(
          name = o
            .getString("OBJECT_NAME"), objectId = o
            .getString("OBJECT_ID"), epochIso = o
            .getString("EPOCH"),
          meanMotion = o
            .getDouble("MEAN_MOTION"), eccentricity = o
            .getDouble("ECCENTRICITY"),
          inclinationDeg = o
            .getDouble("INCLINATION"), raanDeg = o
            .getDouble("RA_OF_ASC_NODE"),
          argPerigeeDeg = o
            .getDouble(
              "ARG_OF_PERICENTER"
            ), meanAnomalyDeg = o
            .getDouble("MEAN_ANOMALY"),
          noradCatId = o
            .getInt("NORAD_CAT_ID"), elementSetNo = o
            .optInt("ELEMENT_SET_NO", 999),
          revAtEpoch = o
            .optInt("REV_AT_EPOCH", 0), bstar = o
            .optDouble("BSTAR", 0.0),
          meanMotionDot = o
            .optDouble(
              "MEAN_MOTION_DOT", 0.0
            ), meanMotionDdot = o
            .optDouble("MEAN_MOTION_DDOT", 0.0)
        )
      )
    }
  }
```

### TleRepository.kt, parte 3 de 3

```kotlin
  /**
   * Whole CelesTrak groups plus individual catalogue
   * numbers, merged. If nothing at all can be
   * downloaded, returns the last merged list saved on
   * disk.
   */
  suspend fun loadConstellation(
    groups: List<String>, ids: List<Int>
  ): List<TleRecord> = withContext(Dispatchers.IO) {
    val fromGroups = groups.flatMap { group ->
      runCatching {
        fetchAndParse(
          "https://celestrak.org/NORAD/elements/gp" +
            ".php?GROUP=$group&FORMAT=tle"
        )
      }.getOrDefault(emptyList())
    }
    val fromIds = runCatching {
      fetchByCatalogIds(ids)
    }.getOrDefault(emptyList())

    val merged =
      (fromGroups + fromIds).distinctBy { it.noradId }
    if (merged.isNotEmpty()) {
      runCatching {
        cacheFile.writeText(
          merged.joinToString("\n") {
            "${it.name}\n${it.line1}\n${it.line2}"
          }
        )
      }
      merged
    } else if (cacheFile.exists()) {
      parseTleText(cacheFile.readText())
    } else {
      emptyList()
    }
  }

  private fun fetchAndParse(
    url: String
  ): List<TleRecord> {
    val request = Request.Builder().url(url).build()
    client.newCall(request).execute().use { response ->
      if (!response.isSuccessful) return emptyList()
      val body =
        response.body?.string() ?: return emptyList()
      return parseTleText(body)
    }
  }

  private fun parseTleText(
    text: String
  ): List<TleRecord> {
    val lines = text.lines().map { it.trimEnd() }
      .filter { it.isNotBlank() }
    val records = mutableListOf<TleRecord>()
    var i = 0
    while (i + 2 < lines.size) {
      val name = lines[i].trim()
      val l1 = lines[i + 1]
      val l2 = lines[i + 2]
      if (l1.startsWith("1 ") && l2.startsWith("2 ")) {
        records.add(TleRecord(name, l1, l2))
        i += 3
      } else {
        i += 1
      }
    }
    return records
  }
}
```

## OmmToTle.kt

Capítulo 5. Convierte el formato OMM en dos líneas TLE.

Ruta: `core/…/radio/satellite/OmmToTle.kt`

```kotlin
package com.hj8mec.radio.satellite

import com.hj8mec.radio.satellite.model.TleRecord
import java.time.LocalDateTime
import java.util.Locale
import kotlin.math.abs
import kotlin.math.floor
import kotlin.math.log10
import kotlin.math.pow
import kotlin.math.roundToInt

/**
 * Orbital elements as CelesTrak publishes them in its
 * JSON/OMM format.
 */
data class OmmElements(
  val name: String,
  /** International designator as "2026-227CP". */
  val objectId: String,
  /** UTC epoch as "2026-11-09T23:05:42.740736". */
  val epochIso: String,
  val meanMotion: Double,
  val eccentricity: Double,
  val inclinationDeg: Double,
  val raanDeg: Double,
  val argPerigeeDeg: Double,
  val meanAnomalyDeg: Double,
  val noradCatId: Int,
  val elementSetNo: Int,
  val revAtEpoch: Int,
  val bstar: Double,
  val meanMotionDot: Double,
  val meanMotionDdot: Double
)

/**
 * Newly catalogued objects (numbers above 99999, e.g.
 * UNNE-1B = 101101) cannot be written in the classic
 * 5-digit TLE format, so CelesTrak only serves them as
 * JSON/OMM. SGP4 needs the same numbers either way, so
 * this rebuilds an ordinary TLE from them. Line 1/2
 * carry the placeholder 99999; the real catalogue
 * number travels in [TleRecord.catalogOverride].
 */
object OmmToTle {

  private const val PLACEHOLDER = 99999

  fun build(e: OmmElements): TleRecord {
    val epoch = LocalDateTime.parse(e.epochIso)
    val dayFraction = epoch.dayOfYear + (
      epoch.toLocalTime()
        .toSecondOfDay() + epoch.nano / 1e9
    ) / 86_400.0
    val intl = e.objectId.replace("-", "")
      .let {
        if (it.length >= 2) it.substring(2) else it
      }

    val line1Body = String.format(
      Locale
        .US, "1 %05dU %-8s %02d%012.8f %s %s %s 0 %4d",
      PLACEHOLDER, intl, epoch.year % 100, dayFraction,
      ndotField(e.meanMotionDot), expField(
        e.meanMotionDdot
      ), expField(e.bstar), e.elementSetNo % 10000
    )
    val line2Body = String.format(
      Locale
        .US,
          "2 %05d %8.4f %8.4f %07d %8.4f %8.4f " +
            "%11.8f%5d",
      PLACEHOLDER, e.inclinationDeg, e.raanDeg, (
        e.eccentricity * 1e7
      ).roundToInt(),
      e.argPerigeeDeg, e.meanAnomalyDeg, e.meanMotion, e
        .revAtEpoch % 100000
    )
    return TleRecord(
      e.name,
      line1Body + checksum(line1Body),
      line2Body + checksum(line2Body),
      catalogOverride = e.noradCatId
    )
  }

  /**
   * Sum of digits, each '-' counting 1, modulo 10 — the
   * last column of a TLE line.
   */
  fun checksum(line: String): Int = line.sumOf { c ->
    when {
      c.isDigit() -> c - '0'
      c == '-' -> 1
      else -> 0
    }
  } % 10

  private fun ndotField(v: Double): String {
    val body = String.format(Locale.US, "%.8f", abs(v))
      .removePrefix("0")
    return (if (v < 0) "-" else " ") + body
  }

  /**
   * "±NNNNN±E" — mantissa with an implied leading
   * decimal point, e.g. 0.0010017 → " 10017-2".
   */
  private fun expField(v: Double): String {
    if (v == 0.0) return " 00000-0"
    val a = abs(v)
    var exp = floor(log10(a)).toInt() + 1
    var mant = (a / 10.0.pow(exp) * 1e5).roundToInt()
    if (mant >= 100_000) { mant /= 10; exp++ }
    return (if (v < 0) "-" else " ") + String.format(
      Locale.US, "%05d", mant
    ) + (if (exp < 0) "-" else "+") + abs(exp)
  }
}
```

## ManualTleFallbacks.kt

Capítulo 5. Elementos de respaldo.

Ruta: `core/…/radio/satellite/ManualTleFallbacks.kt`

```kotlin
package com.hj8mec.radio.satellite

import com.hj8mec.radio.satellite.model.TleRecord

/**
 * Hand-entered TLEs for satellites CelesTrak doesn't
 * currently publish orbital elements for (checked
 * directly: neither CATNR lookup nor the amateur/active
 * GROUP feeds carry them), so this app can still
 * compute an *approximate* position instead of giving
 * up on tracking entirely. Each entry is
 * checksum-verified against both TLE lines before use
 * here — but a TLE's accuracy decays the further past
 * its epoch SGP4 has to extrapolate, so pass timing and
 * angles from these will drift more than a satellite
 * tracked from a freshly-updated source.
 * Re-verify/replace the epoch periodically if precision
 * matters.
 */
object ManualTleFallbacks {

  // IO-86 (LAPAN-A2), NORAD 40931 — epoch 2025-05-31
  // (day 151.186 of 2025), from a third-party element
  // source (fg8oj.com); both lines' checksums verified.
  private val io86 = TleRecord(
    name = "LAPAN-A2 (IO-86)",
    line1 =
      "1 40931U 15052B   25151.18580175  " +
        ".00001241  00000-0  78118-4 0  9996",
    line2 =
      "2 40931   6.0006  24.0987 0012733 338.8432 " +
        " 21.1169 14.78805930523159"
  )

  val byNoradId: Map<Int, TleRecord> =
    mapOf(40931 to io86)
}
```

## SatelliteTracker.kt

Capítulo 5. Dónde está un satélite ahora.

Ruta: `core/…/radio/satellite/SatelliteTracker.kt`

```kotlin
package com.hj8mec.radio.satellite

import com.hj8mec.radio.satellite.model.SatelliteTrack
import com.hj8mec.radio.satellite.model.TleRecord
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import uk.me.g4dpz.satellite.GroundStationPosition
import uk.me.g4dpz.satellite.SatelliteFactory
import java.util.Date

/**
 * Thin wrapper around predict4java's SGP4/SDP4
 * propagator: given the observer's GPS fix and a set of
 * TLEs, computes current look angles
 * (azimuth/elevation/range) for every tracked
 * satellite.
 */
class SatelliteTracker {

  suspend fun track(
    tles: List<TleRecord>,
    observerLatDeg: Double,
    observerLonDeg: Double,
    observerAltMeters: Double,
    at: Date = Date()
  ): List<SatelliteTrack> =
    withContext(Dispatchers.Default) {
    val ground = GroundStationPosition(
      observerLatDeg, observerLonDeg, observerAltMeters
    )

    tles.mapNotNull { tle ->
      runCatching {
        val satellite =
          SatelliteFactory.createSatellite(
          uk.me.g4dpz.satellite.TLE(
            arrayOf(tle.name, tle.line1, tle.line2)
          )
        )
        val pos = satellite.getPosition(ground, at)
        val azimuthDeg = Math.toDegrees(pos.azimuth)
        val elevationDeg = Math.toDegrees(pos.elevation)
        SatelliteTrack(
          tle = tle,
          azimuthDeg = (azimuthDeg + 360.0) % 360.0,
          elevationDeg = elevationDeg,
          rangeKm = pos.range,
          isAboveHorizon = elevationDeg > 0.0,
          footprintLatDeg =
            Math.toDegrees(pos.latitude),
          footprintLonDeg =
            Math.toDegrees(pos.longitude),
          altitudeKm = pos.altitude,
          rangeRateKmSec = pos.rangeRate
        )
      }.getOrNull()
    }
  }
}
```

## PassPredictor.kt

Capítulo 5. Cuándo volverá a pasar.

Ruta: `core/…/radio/satellite/PassPredictor.kt`

### PassPredictor.kt, parte 1 de 2

```kotlin
package com.hj8mec.radio.satellite

import com.hj8mec.radio.satellite.model.TleRecord
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import uk.me.g4dpz.satellite.GroundStationPosition
import uk.me.g4dpz.satellite.SatelliteFactory
import uk.me.g4dpz.satellite.TLE
import java.util.Date

/**
 * Finds the next Acquisition-Of-Signal (AOS) time for a
 * LEO satellite — when it will next rise above the
 * horizon — by stepping SGP4 forward rather than
 * solving for it analytically. A satellite already
 * above the horizon has no "next AOS" in the usual
 * sense (it's already visible), so this only makes
 * sense to call when the current elevation is negative.
 */
/**
 * One horizon-to-horizon pass: rise, set, and the
 * highest point reached.
 */
data class PassWindow(
  val aos: Date,
  val los: Date,
  val maxElevationDeg: Double,
  val maxTime: Date
)

/**
 * A point of a satellite's path across the sky, as seen
 * from the observer.
 */
data class SkyPoint(
  val azimuthDeg: Double, val elevationDeg: Double
)

/**
 * A pass plus its sky path (AOS → LOS) for drawing on
 * the radar.
 */
data class PassView(
  val window: PassWindow, val path: List<SkyPoint>
)

/** Sub-satellite point. */
data class GeoPoint(
  val latDeg: Double, val lonDeg: Double
)

object PassPredictor {

  /**
   * The pass in progress or the next one (any
   * elevation) within 24 h, with its sky path.
   */
  suspend fun nextPassView(
    tle: TleRecord,
    observerLatDeg: Double,
    observerLonDeg: Double,
    observerAltMeters: Double,
    from: Date = Date()
  ): PassView? {
    val w = passes(
      tle,
      observerLatDeg,
      observerLonDeg,
      observerAltMeters,
      from,
      lookBackMin = 25,
      hours = 24
    )
      .firstOrNull { it.los.time > from.time }
        ?: return null
    return withContext(Dispatchers.Default) {
      runCatching {
        val sat = SatelliteFactory.createSatellite(
          TLE(arrayOf(tle.name, tle.line1, tle.line2))
        )
        val ground = GroundStationPosition(
          observerLatDeg,
          observerLonDeg,
          observerAltMeters
        )
        val pts = ArrayList<SkyPoint>()
        var t = w.aos.time
        while (t < w.los.time) {
          val pos = sat.getPosition(ground, Date(t))
          pts.add(
            SkyPoint(
              (
                Math.toDegrees(pos.azimuth) + 360.0
              ) % 360.0,
              Math.toDegrees(pos.elevation)
                .coerceAtLeast(0.0)
            )
          )
          t += 10_000L
        }
        val last = sat.getPosition(ground, w.los)
        pts.add(
          SkyPoint(
            (
              Math.toDegrees(last.azimuth) + 360.0
            ) % 360.0,
            0.0
          )
        )
        PassView(w, pts)
      }.getOrNull()
    }
  }

  /**
   * Sub-satellite points for the next [minutes] minutes
   * (one orbit ≈ 90–100 min).
   */
  suspend fun groundTrack(
    tle: TleRecord,
    from: Date = Date(),
    minutes: Int = 100,
    stepSec: Int = 40
  ): List<GeoPoint> =
    withContext(Dispatchers.Default) {
      runCatching {
        val sat = SatelliteFactory.createSatellite(
          TLE(arrayOf(tle.name, tle.line1, tle.line2))
        )
        val out = ArrayList<GeoPoint>()
        var t = from.time
        val end = from.time + minutes * 60_000L
        while (t <= end) {
          val pos = sat.getPosition(
            GroundStationPosition(0.0, 0.0, 0.0),
            Date(t)
          )
          var lon = Math.toDegrees(pos.longitude)
          if (lon > 180.0) lon -= 360.0
          out.add(
            GeoPoint(Math.toDegrees(pos.latitude), lon)
          )
          t += stepSec * 1000L
        }
        out as List<GeoPoint>
      }.getOrDefault(emptyList())
    }
```

### PassPredictor.kt, parte 2 de 2

```kotlin
  /**
   * Sky positions every [stepSec] s for the next
   * [minutes] min, stopping when the satellite sets.
   */
  suspend fun skyTrail(
    tle: TleRecord,
    observerLatDeg: Double,
    observerLonDeg: Double,
    observerAltMeters: Double,
    from: Date = Date(),
    minutes: Int = 8,
    stepSec: Int = 20
  ): List<SkyPoint> = withContext(Dispatchers.Default) {
    runCatching {
      val sat = SatelliteFactory.createSatellite(
        TLE(arrayOf(tle.name, tle.line1, tle.line2))
      )
      val ground = GroundStationPosition(
        observerLatDeg,
        observerLonDeg,
        observerAltMeters
      )
      val out = ArrayList<SkyPoint>()
      var t = from.time
      val end = from.time + minutes * 60_000L
      while (t <= end) {
        val pos = sat.getPosition(ground, Date(t))
        val el = Math.toDegrees(pos.elevation)
        if (el < 0.0 && out.isNotEmpty()) break
        if (el >= 0.0) out.add(
          SkyPoint(
            (
              Math.toDegrees(pos.azimuth) + 360.0
            ) % 360.0,
            el
          )
        )
        t += stepSec * 1000L
      }
      out as List<SkyPoint>
    }.getOrDefault(emptyList())
  }


  /**
   * Every pass between [lookBackMin] minutes ago (so a
   * pass already in progress still reports its true
   * peak) and [hours] ahead. 30 s steps, then the peak
   * is refined at 1 s.
   */
  suspend fun passes(
    tle: TleRecord,
    observerLatDeg: Double,
    observerLonDeg: Double,
    observerAltMeters: Double,
    from: Date = Date(),
    lookBackMin: Int = 25,
    hours: Int = 24
  ): List<PassWindow> =
    withContext(Dispatchers.Default) {
    runCatching {
      val sat = SatelliteFactory.createSatellite(
        TLE(arrayOf(tle.name, tle.line1, tle.line2))
      )
      val ground = GroundStationPosition(
        observerLatDeg,
        observerLonDeg,
        observerAltMeters
      )
      fun el(t: Long) = Math.toDegrees(
        sat.getPosition(ground, Date(t)).elevation
      )

      val step = 30_000L
      val start = from.time - lookBackMin * 60_000L
      val end = from.time + hours * 3_600_000L
      val out = ArrayList<PassWindow>()
      var inPass = false
      var aos = 0L
      var maxEl = -90.0
      var maxT = 0L

      fun finish(los: Long) {
        var bestEl = maxEl
        var bestT = maxT
        var t = (maxT - step).coerceAtLeast(aos)
        while (t <= (maxT + step).coerceAtMost(los)) {
          val e = el(t)
          if (e > bestEl) { bestEl = e; bestT = t }
          t += 1_000L
        }
        out.add(
          PassWindow(
            Date(aos), Date(los), bestEl, Date(bestT)
          )
        )
      }

      var t = start
      while (t <= end) {
        val e = el(t)
        if (e > 0.0) {
          if (!inPass) {
            inPass = true; aos = t; maxEl = e; maxT = t
          }
          else if (e > maxEl) { maxEl = e; maxT = t }
        } else if (inPass) {
          inPass = false
          finish(t)
        }
        t += step
      }
      if (inPass) finish(end)
      out
    }.getOrDefault(emptyList())
  }


  suspend fun nextAos(
    tle: TleRecord,
    observerLatDeg: Double,
    observerLonDeg: Double,
    observerAltMeters: Double,
    from: Date = Date(),
    maxSearchHours: Int = 12
  ): Date? = withContext(Dispatchers.Default) {
    runCatching {
      val satellite = SatelliteFactory.createSatellite(
        TLE(arrayOf(tle.name, tle.line1, tle.line2))
      )
      val ground = GroundStationPosition(
        observerLatDeg,
        observerLonDeg,
        observerAltMeters
      )

      // Coarse scan at 60s steps (fine enough for a
      // "next pass" ETA, cheap enough to run for up to
      // 12 simulated hours in one shot), then refine
      // the crossing to the minute.
      val coarseStepMs = 60_000L
      var t = from.time
      val endT = from.time + maxSearchHours * 3_600_000L
      var lastElevation = Math.toDegrees(
        satellite.getPosition(ground, Date(t)).elevation
      )

      while (t < endT) {
        val nextT = t + coarseStepMs
        val elevation = Math.toDegrees(
          satellite.getPosition(
            ground, Date(nextT)
          ).elevation
        )
        if (lastElevation <= 0.0 && elevation > 0.0) {
          // Refine within this one-minute window in 2s
          // steps.
          var fineT = t
          while (fineT < nextT) {
            val fineElevation = Math.toDegrees(
              satellite.getPosition(
                ground, Date(fineT)
              ).elevation
            )
            if (
              fineElevation > 0.0
            ) return@runCatching Date(fineT)
            fineT += 2_000L
          }
          return@runCatching Date(nextT)
        }
        lastElevation = elevation
        t = nextT
      }
      null
    }.getOrNull()
  }
}
```

## DopplerPredictor.kt

Capítulo 5. El desplazamiento de frecuencia esperado.

Ruta: `core/…/radio/satellite/DopplerPredictor.kt`

```kotlin
package com.hj8mec.radio.satellite

import com.hj8mec.radio.satellite.model.TleRecord
import com.hj8mec.radio.sensors.sstv.Doppler
import uk.me.g4dpz.satellite.GroundStationPosition
import uk.me.g4dpz.satellite.SatelliteFactory
import uk.me.g4dpz.satellite.TLE
import java.util.Date

/**
 * Doppler shift and how fast it is changing at one
 * instant.
 */
data class DopplerAim(
  val shiftHz: Double, val rateHzPerSec: Double
)

/**
 * Propagates one satellite for one station at any
 * instant, so the receiver does not depend on the
 * 2-second look-angle refresh of the screen. The
 * station position given here is used only for this
 * calculation. Not thread safe: use it from a single
 * thread.
 */
class DopplerPredictor(
  tle: TleRecord,
  latDeg: Double,
  lonDeg: Double,
  altMeters: Double
) {
  private val satellite = SatelliteFactory
    .createSatellite(
      TLE(arrayOf(tle.name, tle.line1, tle.line2))
    )
  private val ground =
    GroundStationPosition(latDeg, lonDeg, altMeters)

  /**
   * Shift (Hz, positive = received above the nominal
   * frequency) of a [freqHz] transmitter at [timeMs]
   * UTC.
   */
  fun shiftHz(freqHz: Double, timeMs: Long): Double =
    Doppler.shiftHz(
      freqHz,
      satellite.getPosition(
        ground, Date(timeMs)
      ).rangeRate
    )

  /** Range in km at [timeMs]. */
  fun rangeKm(timeMs: Long): Double =
    satellite.getPosition(ground, Date(timeMs)).range

  /** Shift now and its slope over the next second. */
  fun aim(freqHz: Double, timeMs: Long): DopplerAim {
    val now = shiftHz(freqHz, timeMs)
    return DopplerAim(
      now, shiftHz(freqHz, timeMs + 1_000L) - now
    )
  }
}
```

---

[← Anterior](02-nucleo-identidad-y-censo-de-los-cielos.md) · [Índice](../README.md) · [Siguiente →](04-nucleo-la-puerta-de-cobre.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
