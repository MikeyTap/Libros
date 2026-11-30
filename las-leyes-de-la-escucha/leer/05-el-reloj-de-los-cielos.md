[← Anterior](04-tres-mensajeros-y-dos-colas.md) · [Índice](README.md) · [Siguiente →](06-el-estado-y-sus-reflejos.md)

# Capítulo 5. El reloj de los cielos

## Escena 1: Dos líneas que contienen una órbita

La doctora escribió en la pizarra tres renglones:

```text
LAPAN-A2 (IO-86)
1 40931U 15052B   25151.18580175  .00001241
  00000-0  78118-4 0  9996
2 40931   6.0006  24.0987 0012733 338.8432
   21.1169 14.78805930523159
```

—Cada línea numerada es en realidad **una sola** de 69 caracteres; aquí están partidas. ¿Qué es esto?

—Un nombre y muchos números.

—Es una órbita. Se llama **TLE**, *juego de dos líneas de elementos*. Con él se puede calcular dónde estará un satélite.

### Los seis números de una órbita

De la segunda línea se leen, en orden:

- **Inclinación**, 6,0006°: cuánto se inclina el plano de la órbita respecto al ecuador.
- **Ascensión recta del nodo**, 24,0987°: hacia dónde está girado ese plano.
- **Excentricidad**, 0012733: se lee 0,0012733. Casi un círculo.
- **Argumento del perigeo**, 338,8432°: dónde está el punto más bajo.
- **Anomalía media**, 21,1169°: en qué punto de la órbita iba el satélite.
- **Movimiento medio**, 14,78805930: vueltas por día.

La primera línea aporta la **época**: el instante para el que esos números eran correctos. `25151.18580175` significa año 2025, día 151 y una fracción del día.

### Lo que se deduce

—Con 14,788 vueltas por día, ¿cuánto dura una?

```text
1440 min / 14,788 059 ≈ 97,4 min
```

—¿Y la altura?

La tercera ley de Kepler relaciona el periodo con el tamaño de la órbita:

```text
a = ( μ / n² )^(1/3)

μ = 398 600,4 km³/s²  (Tierra)
n = 14,788 059 × 2π / 86 400
  ≈ 0,001 075 4 rad/s

a ≈ 7 011 km  desde el centro
radio terrestre ≈ 6 371 km
altura media ≈ 640 km
```

La aplicación **no** hace esta cuenta. Se la muestro para que veas que los números tienen significado físico. El cálculo real es más complejo.

### SGP4

La Tierra no es una esfera perfecta, la atmósfera frena y otros cuerpos tiran del satélite. El modelo que acompaña a los TLE y corrige esos efectos se llama **SGP4**. Para órbitas muy altas existe su variante **SDP4**.

La aplicación no lo implementa. Usa la biblioteca **predict4java**, una versión en Java del programa PREDICT.

—¿No quería que aprendiera los algoritmos?

—Quiero que aprendas también a **no** escribir algunos. SGP4 está especificado con precisión y es fácil equivocarse en un signo. Usar una biblioteca probada es una decisión de ingeniería. Lo que debes dominar es **qué entra y qué sale**.

- Entra: un TLE, la posición del observador y un instante.
- Sale: **azimut**, **elevación**, **distancia** y **velocidad radial**, entre otros.

El **azimut** es la dirección en el horizonte, de 0° (norte) a 360°. La **elevación** es la altura sobre el horizonte: 0° al ras, 90° en el cénit. Elevación negativa significa que el satélite está oculto por la Tierra.

> **Axioma del arquitecto.** Un TLE envejece. Cuanto más lejos de su época, peor es la predicción.

## Escena 2: Los modelos

```kotlin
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
```

```kotlin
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

### El número que no cabe

—El campo del número de catálogo en un TLE tiene cinco caracteres. ¿Qué pasa cuando los satélites superan 99 999?

—No caben seis cifras.

—Se inventaron dos salidas. Una es **Alpha-5**: la primera cifra se reemplaza por una letra.

```text
A = 10   B = 11   ...   (sin I ni O)

A0948  →  10 × 10 000 + 948  = 100 948
```

La cadena `ALPHA5` omite la I y la O porque se confunden con el 1 y el 0. La posición de la letra en la cadena, más 10, da las decenas de millar.

`noradId` es una propiedad calculada. Si el registro trae un `catalogOverride`, lo usa; si no, lee las columnas 3 a 7 de la primera línea. `substring(2, 7)` toma los índices 2 a 6: el segundo número no se incluye.

`toIntOrNull()?.let { return it }` se lee: si el texto es un número, devuélvelo ya.

## Escena 3: Fabricar un TLE

—La otra salida es abandonar el formato de dos líneas. CelesTrak publica los objetos nuevos como JSON, en formato **OMM**. Tu biblioteca solo entiende TLE. ¿Qué haces?

—Convierto uno en otro. Contienen los mismos datos.

```kotlin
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
```

```kotlin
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

### La época

El OMM da una fecha como `2026-11-09T23:05:42.740736`. El TLE quiere el año con dos cifras y el **día del año con decimales**.

```text
día = día del año
    + segundos del día / 86 400
```

`epoch.nano / 1e9` añade las fracciones de segundo.

### Las columnas

Un TLE es un formato de **columnas fijas**: cada dato ocupa posiciones exactas. `String.format` con `%8.4f` produce un número de ocho caracteres con cuatro decimales. `%07d` rellena con ceros hasta siete cifras.

—Se usa `Locale.US` —notó Teseo.

—Si el teléfono está en un idioma que escribe los decimales con coma, `String.format` podría generar `6,0006`. El TLE quedaría corrupto solo en algunos teléfonos.

> **Axioma del arquitecto.** Un texto que leerá una máquina no debe depender del idioma del usuario.

### La notación compacta

`expField` escribe números muy pequeños en ocho caracteres. `0.0010017` se convierte en ` 10017-2`, que se lee 0,10017 × 10⁻².

```text
v   = 0,001 001 7
exp = parte entera de log10(v) + 1
    = −3 + 1 = −2
mantisa = v / 10^exp × 100 000
        = 10 017
```

Si el redondeo hace que la mantisa llegue a 100 000, ya no cabe en cinco cifras. Por eso se divide entre 10 y se suma uno al exponente. Es un **caso límite** que solo aparece con ciertos valores.

### La suma de control

La última cifra de cada línea es una **suma de control**: la suma de todos los dígitos, contando cada signo menos como 1, módulo 10.

```text
"-12 a"  →  1 (el −) + 1 + 2 = 4
4 mod 10 = 4
```

`sumOf` recorre los caracteres y suma lo que devuelve el bloque. Las letras, los espacios y los puntos valen 0. La resta `c - '0'` ya la conoces.

Una suma de control detecta muchos errores de transcripción, pero no todos: intercambiar dos dígitos no la cambia.

## Escena 4: Traer las noticias

—Los TLE caducan. Hay que descargarlos. Y habrá ocasiones en que no tengas internet. ¿Qué diseñas?

—Descargo cuando puedo y guardo una copia.

—¿Y si la descarga de hoy trae solo la mitad de los satélites?

Teseo lo meditó.

—No debo borrar lo que tenía de la otra mitad.

```kotlin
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
```

`OkHttpClient` es el cliente de red, con plazos de 10 segundos. Sin plazos, una red mala dejaría la operación colgada.

Hay dos archivos de caché en el almacenamiento **privado** de la aplicación.

### La caché

```kotlin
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
```

```kotlin
private fun writeSpecialCache(
  records: Collection<TleRecord>
) {
  runCatching {
    specialCache.writeText(
      records.joinToString("\n") {
        "#${it.noradId}\n${it.name}\n${it.line1}\n" +
          "${it.line2}"
      }
    )
  }
}
```

Cada satélite ocupa cuatro líneas:

```text
#25544
nombre
1 ...
2 ...
```

La lectura avanza de cuatro en cuatro. Si algo no encaja, avanza **una** línea y vuelve a intentarlo. Así un archivo parcialmente dañado no arruina todo. Se llama **resincronización**.

### Tres fuentes y una red de seguridad

```kotlin
/**
 * Downloads the TLEs (a few in parallel), keeps the
 * last good copy of any satellite that fails this time,
 * and saves the lot to disk. Offline, it simply returns
 * the saved copies.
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
              "https://celestrak.org/NORAD/element" +
                "s/gp.php?CATNR=$id&FORMAT=tle"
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

La estrategia:

1. Una sola petición **masiva** a SatNOGS DB.
2. Para los que falten, en paralelo: CelesTrak por número; si el número supera 99 999, CelesTrak en JSON; y por último SatNOGS individual.
3. Se mezcla lo nuevo con la caché.
4. Se devuelve lo nuevo y, si falta, lo guardado.

La línea final es la clave:

```text
ids.mapNotNull { fresh[it] ?: cached[it] }
```

Para cada número pedido: el dato fresco; si no hay, el guardado; si tampoco, nada.

`(cached + fresh)` une dos mapas. Cuando una clave está en ambos, **gana el de la derecha**: el nuevo.

### Corrutinas en paralelo

`suspend` marca una función que puede **pausarse** sin bloquear el hilo. `withContext(Dispatchers.IO)` la ejecuta en hilos pensados para esperar red y disco.

`async` lanza una tarea que producirá un resultado. `awaitAll` espera a todas.

El **semáforo** con 6 permisos limita las peticiones simultáneas:

```text
gate.withPermit { ... }

  tomar un permiso (o esperar)
  hacer la petición
  devolver el permiso
```

—¿Por qué limitar, si en paralelo es más rápido?

—Para no abrumar al servidor ni a la red del teléfono. El comentario añade que CelesTrak rechaza descargas repetidas en un plazo de unas dos horas.

### Las rarezas de los datos reales

```kotlin
/**
 * Second source: SatNOGS DB serves the same Space-Track
 * elements without rate limiting.
 */
private fun fetchSatnogs(id: Int): TleRecord? {
  val query = satnogsAliases[id] ?: id
  val request = Request.Builder()
    .url(
      "https://db.satnogs.org/api/tle/?norad_cat_i" +
        "d=$query&format=json"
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
```

```kotlin
/**
 * Real catalogue number -> temporary number SatNOGS
 * uses for the same object.
 */
private val satnogsAliases = mapOf(66766 to 98515)
```

```kotlin
private fun satnogsRecord(
  o: org.json.JSONObject, id: Int
): TleRecord? {
  val name =
    o.getString("tle0").removePrefix("0 ").trim()
  var l1 = o.getString("tle1").trim()
  var l2 = o.getString("tle2").trim()
  if (l1.length < 69 || l2.length < 69) return null
  // Numbers above 99999 come as Alpha-5 ("A1101"); SGP4
  // wants digits, the real id travels in
  // catalogOverride.
  if (!l1.substring(2, 7).trim().all { it.isDigit() }) {
    val body =
      l1.substring(0, 2) + "99999" + l1.substring(7, 68)
    l1 = body + OmmToTle.checksum(body)
  }
  if (!l2.substring(2, 7).trim().all { it.isDigit() }) {
    val body =
      l2.substring(0, 2) + "99999" + l2.substring(7, 68)
    l2 = body + OmmToTle.checksum(body)
  }
  return TleRecord(name, l1, l2, catalogOverride = id)
}
```

```kotlin
/**
 * One request for the whole SatNOGS DB set (what
 * SatHunter does) instead of one per satellite.
 */
private fun fetchSatnogsBulk(
  wanted: Set<Int>
): Map<Int, TleRecord> {
  val request = Request.Builder()
    .url("https://db.satnogs.org/api/tle/?format=json")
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
      // temporary 98xxx number (T.MicroSat-1 is 98515)
      // while the element set itself carries the real
      // catalogue number (66766): match on both.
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
```

El mundo real no es ordenado:

- SatNOGS registra algunos objetos nuevos con un número **provisional**. T.MicroSat-1 figura como 98515, aunque sus elementos llevan el número real, 66766. Por eso se compara con ambos.
- Los números largos llegan en Alpha-5. La biblioteca quiere dígitos, así que se escribe el número ficticio 99999, **se recalcula la suma de control** y el número real viaja aparte.

—Si no recalculara la suma —dijo Teseo—, la línea modificada tendría una suma incorrecta.

La respuesta de una red se usa dentro de `use`, que la cierra siempre. `continue` salta a la siguiente vuelta del bucle.

```kotlin
/**
 * Objects numbered above 99999 only exist as JSON/OMM
 * on CelesTrak; rebuild a TLE from it.
 */
private fun fetchOmm(id: Int): TleRecord? {
  val request = Request.Builder()
    .url(
      "https://celestrak.org/NORAD/elements/gp.php" +
        "?CATNR=$id&FORMAT=json"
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
        name = o.getString("OBJECT_NAME"), objectId = o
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

`getDouble` exige que el campo exista. `optInt` y `optDouble` admiten un valor por defecto. La diferencia expresa qué datos son **imprescindibles**.

```kotlin
/**
 * Whole CelesTrak groups plus individual catalogue
 * numbers, merged. If nothing at all can be downloaded,
 * returns the last merged list saved on disk.
 */
suspend fun loadConstellation(
  groups: List<String>, ids: List<Int>
): List<TleRecord> = withContext(Dispatchers.IO) {
  val fromGroups = groups.flatMap { group ->
    runCatching {
      fetchAndParse(
        "https://celestrak.org/NORAD/elements/gp.p" +
          "hp?GROUP=$group&FORMAT=tle"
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
```

```kotlin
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
```

```kotlin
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
```

`distinctBy` conserva la primera aparición de cada número.

### Privacidad de estas peticiones

—La Segunda Ley —dijo Valcárcel—. ¿Qué sale del teléfono en estas descargas?

Teseo revisó las direcciones.

—Los números de los satélites o la petición de toda la lista. La posición del observador no aparece.

—Los cálculos de posición se hacen dentro del aparato. Como en cualquier conexión, el servidor sí ve desde qué dirección de red se le pide.

### El último recurso

```kotlin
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

Un satélite no tenía elementos publicados en CelesTrak. Se escribió un TLE a mano, con una época de mayo de 2025. El comentario advierte que la precisión **se degrada** con el tiempo, y las notas del catálogo se lo dicen a la persona. A más de un año de su época, no hay que fiarse de sus horarios.

## Escena 5: Mirar al cielo

```kotlin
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

Para cada TLE:

1. Se construye el propagador.
2. Se pide la posición para el instante.
3. Se convierten radianes a grados.
4. Se normaliza el azimut a 0-360.

```text
(azimut + 360) % 360

  −90  →  270 % 360  =  270
  450  →  810 % 360  =   90
```

`mapNotNull` junto con `runCatching { }.getOrNull()` significa: si un satélite falla, se omite **ese** y los demás siguen. Un TLE defectuoso no deja la pantalla vacía.

`Dispatchers.Default` es el grupo de hilos para **cálculo**.

Los nombres `footprintLatDeg` y `footprintLonDeg` se rellenan con la latitud y longitud del punto bajo el satélite.

### El Doppler en el tiempo

```kotlin
/**
 * Doppler shift and how fast it is changing at one
 * instant.
 */
data class DopplerAim(
  val shiftHz: Double, val rateHzPerSec: Double
)
```

```kotlin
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

Aquí vuelve la función pura del capítulo 1. `DopplerPredictor` la combina con la órbita.

La pendiente se calcula así:

```text
ritmo = Δf(t + 1 s) − Δf(t)    [Hz/s]
```

Es una **diferencia finita**: una aproximación numérica de la derivada. No hace falta una fórmula de la derivada si puedes evaluar la función dos veces.

—¿Para qué quiero el ritmo?

—La pantalla actualiza el satélite cada dos segundos. El receptor procesa un bloque cada 17 milisegundos. Si solo conoce la frecuencia, tiene que dar **saltos**. Con la frecuencia y su ritmo puede **deslizarse** entre una actualización y la siguiente. El capítulo 8 muestra cómo.

El comentario advierte que la clase **no es segura entre hilos**: hay que usarla desde uno solo.

## Escena 6: Predecir el futuro

—¿Cuándo volverá el satélite? —preguntó Valcárcel.

—¿La biblioteca tiene una función que lo diga?

—Supón que solo sabes calcular la elevación en un instante.

—Entonces pruebo instantes sucesivos y busco cuándo la elevación pasa de negativa a positiva.

—¿Cada cuánto?

—Cada segundo.

—24 horas son 86 400 evaluaciones por satélite. Con decenas de satélites, millones.

—Primero a pasos grandes, y luego afino donde haga falta.

Esa es la idea: **barrido grueso y refinamiento**.

### Los tipos del resultado

```kotlin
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
```

```kotlin
/**
 * A point of a satellite's path across the sky, as seen
 * from the observer.
 */
data class SkyPoint(
  val azimuthDeg: Double, val elevationDeg: Double
)
```

```kotlin
/**
 * A pass plus its sky path (AOS → LOS) for drawing on
 * the radar.
 */
data class PassView(
  val window: PassWindow, val path: List<SkyPoint>
)
```

```kotlin
/** Sub-satellite point. */
data class GeoPoint(
  val latDeg: Double, val lonDeg: Double
)
```

- **AOS:** adquisición de la señal, cuando el satélite sale.
- **LOS:** pérdida de la señal, cuando se oculta.

El comentario largo que describe la búsqueda del próximo AOS quedó colocado sobre `PassWindow`, aunque habla de otra función. Es lo que ocurre cuando se insertan declaraciones entre un comentario y su dueño.

### Todos los pases

```kotlin
/**
 * Every pass between [lookBackMin] minutes ago (so a
 * pass already in progress still reports its true peak)
 * and [hours] ahead. 30 s steps, then the peak is
 * refined at 1 s.
 */
suspend fun passes(
  tle: TleRecord,
  observerLatDeg: Double,
  observerLonDeg: Double,
  observerAltMeters: Double,
  from: Date = Date(),
  lookBackMin: Int = 25,
  hours: Int = 24
): List<PassWindow> = withContext(Dispatchers.Default) {
  runCatching {
    val sat = SatelliteFactory.createSatellite(
      TLE(arrayOf(tle.name, tle.line1, tle.line2))
    )
    val ground = GroundStationPosition(
      observerLatDeg, observerLonDeg, observerAltMeters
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
```

El algoritmo es una **máquina de dos estados**: dentro o fuera de un pase.

```text
            elevación > 0
  FUERA ─────────────────────► DENTRO
    ▲       (anota AOS)           │
    └─────────────────────────────┘
            elevación ≤ 0
        (cierra y guarda el pase)
```

1. Empieza 25 minutos **antes** de ahora. Así un pase en curso conserva su verdadero inicio y su punto más alto.
2. Avanza cada 30 segundos.
3. Recuerda la elevación máxima y cuándo ocurrió.
4. Al cerrar un pase, `finish` vuelve a explorar ±30 s alrededor del máximo, de segundo en segundo.

```text
24 h a pasos de 30 s = 2 880
más unas 61 por cada pase
```

—¿Con qué precisión salen los instantes?

—El máximo, a un segundo. AOS y LOS... Se toman del barrido de 30 segundos. Pueden desviarse hasta 30.

—AOS es el primer instante **muestreado** con elevación positiva: llega tarde. LOS es el primero sin elevación positiva: también tarde.

—¿Y un pase que dure menos de 30 segundos?

—Podría caer entre dos muestras y no verse. Solo ocurriría con pases que apenas asoman por el horizonte, que no sirven para recibir.

—Eso se llama conocer los **límites de tu algoritmo**.

`fun el(t: Long)` y `fun finish(...)` son funciones locales. La segunda usa las variables del bucle.

`coerceAtLeast` y `coerceAtMost` recortan un valor para que no se salga de un intervalo.

### La trayectoria en el cielo

```kotlin
/**
 * The pass in progress or the next one (any elevation)
 * within 24 h, with its sky path.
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
```

Para dibujar el arco, se muestrea cada 10 segundos entre AOS y LOS. El último punto se fuerza a elevación cero.

`?: return null` y `firstOrNull { it.los.time > from.time }` eligen el primer pase que aún no ha terminado.

### La huella en el suelo

```kotlin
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
          GroundStationPosition(0.0, 0.0, 0.0), Date(t)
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

Calcula por dónde pasará el punto bajo el satélite en los próximos 100 minutos, cada 40 segundos. La posición del observador no influye en ese punto, y por eso se usa una estación ficticia en latitud y longitud cero. La longitud mayor de 180° se convierte en negativa.

### La estela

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
      observerLatDeg, observerLonDeg, observerAltMeters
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
          (Math.toDegrees(pos.azimuth) + 360.0) % 360.0,
          el
        )
      )
      t += stepSec * 1000L
    }
    out as List<SkyPoint>
  }.getOrDefault(emptyList())
}
```

`break` corta en cuanto el satélite se pone, siempre que ya se hubiera recogido algún punto.

La expresión `out as List<GeoPoint>` o `as List<SkyPoint>` le dice al compilador que trate la lista como de solo lectura.

### El próximo amanecer

```kotlin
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
      observerLatDeg, observerLonDeg, observerAltMeters
    )

    // Coarse scan at 60s steps (fine enough for a "next
    // pass" ETA, cheap enough to run for up to 12
    // simulated hours in one shot), then refine the
    // crossing to the minute.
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
```

Pasos gruesos de un minuto. Al detectar el cruce, se repasa ese minuto cada 2 segundos.

La notación `return@runCatching` devuelve un valor desde el bloque de `runCatching`.

### Una alternativa

—Hay un método que afina el cruce con menos evaluaciones —dijo la doctora—. ¿Cuál?

—La **bisección**: partir el intervalo por la mitad y quedarme con la mitad donde cambia el signo.

```text
intervalo de 30 s, precisión 1 s

lineal:     hasta 30 evaluaciones
bisección:  5   (30 / 2⁵ < 1)
```

—Con una operación logarítmica podrías refinar AOS y LOS casi sin coste. El código actual no lo hace. Es una mejora posible y fácil de probar.

## Escena 7: ¿Dónde estoy?

—Todos los cálculos necesitan al observador.

### La posición

```kotlin
data class GeoFix(
  val latDeg: Double,
  val lonDeg: Double,
  val altMeters: Double,
  val accuracyMeters: Float
)
```

```kotlin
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

La aplicación usa el `LocationManager` de Android, sin depender de servicios de Google.

- Pide posiciones por **GPS** y por **red**, si están activos.
- Con un mínimo de 2000 ms y 1 metro entre avisos.
- Envía además la **última posición conocida**, para no esperar.
- Si no hay altitud, usa 0.

`object : LocationListener { ... }` crea un objeto anónimo que cumple una **interfaz**: un contrato con las funciones que el sistema espera.

`@SuppressLint("MissingPermission")` calla la advertencia del analizador. No concede permisos: la aplicación debe haberlos obtenido antes, como hace `MainActivity`.

—Una posición exacta —dijo Teseo—. La Segunda Ley.

—Para calcular se usa completa, dentro del teléfono. Lo que se **comparte** es otra cosa, y lo veremos en el capítulo 12.

### La orientación

Para apuntar la antena, la aplicación necesita saber hacia dónde mira el teléfono.

```kotlin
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
```

```kotlin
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

Tres conceptos:

- **Sensor de vector de rotación:** Android combina acelerómetro, magnetómetro y giroscopio y entrega una orientación estable. Esa combinación se llama **fusión de sensores**.
- **Matriz de rotación:** nueve números que describen cómo está girado el aparato. De ella se extraen azimut, cabeceo y alabeo.
- **Plan alternativo:** si el sensor combinado no existe, se calcula la matriz con la gravedad y el campo magnético.

La velocidad angular es el **módulo** del vector del giroscopio:

```text
ω = √(x² + y² + z²)   [rad/s]
```

y se convierte a grados por segundo.

`event.values.clone()` copia el vector, porque Android puede reutilizar el original.

### El norte que no es el norte

—Lee el comentario del azimut.

—Dice que el norte es magnético y sin corregir.

—El norte que señala una brújula y el norte geográfico difieren en un ángulo, la **declinación magnética**, que depende del lugar. La órbita se calcula respecto al norte geográfico. La brújula mide respecto al magnético. En algunos lugares la diferencia es de pocos grados y en otros, de muchos.

—¿Y se puede corregir?

—Android ofrece una clase para estimar la declinación a partir de la posición. El código de este módulo no la usa. Además, los imanes y el metal cercanos perturban el sensor. Con una antena de haz ancho, unos grados importan poco. Con una muy directiva, importarían.

## Lo aprendido

### Astronomía práctica

- Un TLE describe una órbita en una época.
- SGP4 la propaga; azimut y elevación dicen dónde mirar.
- Un pase va de AOS a LOS.

### Algoritmos

- Barrido grueso y refinamiento.
- Máquina de dos estados.
- Bisección.
- Diferencia finita.
- Suma de control.

### Lenguaje

- `suspend`, `withContext`, `async`, `awaitAll`.
- Semáforo para limitar concurrencia.
- `use` para cerrar recursos.

## Ejercicios para la próxima guardia

1. ¿Qué número es `B1101` en Alpha-5?
2. Un satélite da 15,2 vueltas por día. ¿Cuánto dura su periodo?
3. ¿Cómo escribe `expField` el valor 0,000 25?
4. ¿Cuántas evaluaciones necesita la bisección para acotar un cruce de 60 s con precisión de 1 s?
5. La descarga falla por completo y la caché tiene 20 satélites. ¿Qué devuelve `fetchByCatalogIds` si pides esos 20 y 3 más?

## Respuestas

1. B vale 11: 11 × 10 000 + 1101 = 111 101.
2. 1440 / 15,2 ≈ 94,7 minutos.
3. 0,25 × 10⁻³: ` 25000-3`, con un espacio delante en lugar del signo.
4. Seis, porque 60 / 2⁶ es menor que 1.
5. Los 20 guardados. Los 3 que no están en ningún sitio se omiten.

## En el próximo capítulo

—Tienes datos que cambian cada segundo —dijo Valcárcel—: posición, orientación, satélites, señal. Y una pantalla que debe mostrarlos todos sin contradecirse. ¿Quién se encarga de redibujar?

—El código que cambia un dato debería actualizar la pantalla.

—Así empieza el desorden. Mañana te enseñaré a no dar esa orden nunca. **Capítulo 6: El estado y sus reflejos**.

---

[← Anterior](04-tres-mensajeros-y-dos-colas.md) · [Índice](README.md) · [Siguiente →](06-el-estado-y-sus-reflejos.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
