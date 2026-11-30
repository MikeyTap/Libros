[← Anterior](01-la-estacion-sorda.md) · [Índice](README.md) · [Siguiente →](03-la-puerta-de-cobre.md)

# Capítulo 2. El censo de los cielos

## Escena 1: El pájaro contado dos veces

La proyección ocupaba toda la pared. Eran tres listas de satélites, escritas en momentos distintos y con propósitos distintos.

—Esta es la del puesto Automático —dijo Valcárcel—. Esta, la de repetidores. Y esta, la de imágenes. La Estación Espacial Internacional aparece en las tres. ¿Cuántas veces debe dibujarla el radar?

—Una.

—¿Cómo sabes que las tres entradas hablan del mismo objeto?

Teseo comparó los nombres: `ISS (ARISS)`, `ISS (ZARYA) — Repetidor FM`, `ISS (ZARYA) — VHF`.

—Por el nombre no puedo. Son tres textos distintos.

—Un nombre es para las personas. Para la máquina necesitas una identidad que no dependa de la redacción.

—El número de catálogo **NORAD**. Los tres dicen 25544.

—Ahí está tu clave. Pero antes de unir las listas, aprende cómo está hecha cada ficha.

## Escena 2: La ficha de un satélite

### La clase de datos

—Quiero guardar de un satélite su nombre, su origen, unas notas y las señales que emite. ¿Usarías cuatro listas paralelas?

—Sería frágil. Si borro un elemento de una y olvido las otras, las fichas se desalinean.

—Entonces junta lo que pertenece junto.

Una **clase** es un plano. Una **data class** es una clase cuyo oficio principal es transportar datos. Al declararla, Kotlin escribe por ti varias funciones: comparar por contenido (`equals` y `hashCode`), mostrar el contenido (`toString`) y copiar cambiando algún campo (`copy`).

Empecemos por los tres vocabularios que usa la ficha. Primero, **qué** se oye:

```kotlin
/**
 * What a satellite is sending on one frequency. Drives
 * how the app configures the receiver.
 */
enum class SignalKind(val label: String) {
  CW("BALIZA CW"),
  TELEMETRY("TELEMETRÍA"),
  MUSIC("MÚSICA"),
  SSTV("SSTV"),
  /**
   * Linear (analogue) transponder, heard as voice/CW in
   * upper sideband.
   */
  SSB("SSB TRANSPONDEDOR"),
  /** FM voice repeater. */
  FM("FM VOZ")
}
```

Después, **cuán vigente** es la información:

```kotlin
/**
 * Freshness of a signal, from the AMSAT status page /
 * SatNOGS (cut-off 2026-11-08).
 */
enum class SignalStatus(
  val label: String, val rank: Int
) {
  ACTIVE("ACTIVO", 0),
  RECENT("ACTIVO*", 1),
  SPORADIC("ESPORÁDICO", 2),
  LISTED("LISTADO", 3),
  UNCERTAIN("INCIERTO", 4)
}
```

Cada valor lleva dos propiedades: el texto y un `rank`. El número no mide la potencia de la señal. Ordena la confianza en que esté activa: 0 es la mejor.

—La fecha de corte está escrita en el comentario —señaló Teseo.

—Y es importante. Un catálogo de satélites es una fotografía. Los satélites fallan, cambian de modo y reentran en la atmósfera. «ACTIVO» significa «activo según las fuentes consultadas hasta esa fecha».

—La Primera Ley.

—Aplicada al tiempo.

### El tercer vocabulario: cómo escuchar

```kotlin
/**
 * How the SDR chain must be set up to hear a signal, so
 * the user never picks a demodulator. CW beacons are
 * heard as a tone: the channel is parked [bfoOffsetHz]
 * below the carrier so it lands inside the CW audio
 * filter. Everything else is plain audio the user
 * records/decodes.
 */
enum class ReceiveProfile(
  val demod: DemodMode,
  val bfoOffsetHz: Double,
  val label: String
) {
  CW_BEACON(DemodMode.CW, -700.0, "CW · tono 700 Hz"),
  FM_AUDIO(DemodMode.NFM, 0.0, "FM estrecha"),
  USB_AUDIO(DemodMode.USB, 0.0, "USB")
}
```

Aquí la enumeración carga tres propiedades: el demodulador, un desplazamiento y un rótulo. La persona nunca elige un demodulador: elige una señal, y la señal trae su receta.

—¿Por qué la baliza CW tiene un desplazamiento de −700 Hz?

—Porque una baliza CW es una portadora que se enciende y se apaga. Si la sintonizas exactamente en el centro, ¿a qué frecuencia suena?

—A cero hercios. No suena.

—Así que se aparta el canal 700 Hz **por debajo** de la portadora. La portadora queda 700 Hz por encima y se oye como un tono agudo y cómodo. Ese desplazamiento se llama a menudo **BFO**, del inglés *oscilador de batido*.

### La señal

```kotlin
data class SpecialSignal(
  val kind: SignalKind,
  val freqMHz: Double,
  val format: String,
  val detail: String,
  val status: SignalStatus,
  val antenna: String,
  val profile: ReceiveProfile,
  /**
   * Set only when this app's own SSTV decoder can turn
   * the audio into a picture.
   */
  val sstvMode: SstvMode? = null,
  /**
   * offset_hz used until the user saves a correction of
   * their own for this signal.
   */
  val defaultOffsetHz: Float = 0f
) {
  val band: String get() =
    if (freqMHz < 300.0) "VHF" else "UHF"

  /**
   * Symbol rate of the app's packet decoder
   * (FSK/GFSK/GMSK carrying AX.25/HDLC) when it applies
   * to this signal, null otherwise (AFSK 1200, BPSK,
   * USP, other rates: the app cannot decode those).
   */
  val fskDecoderBaud: Int?
    get() = if (
      format.contains("USP") || format.contains("BPSK")
    ) null
    else Regex(
      """\b(?:GFSK|GMSK|FSK) (9k6|4k8|2k4)\b"""
    )
      .find(format)?.groupValues?.get(1)
      ?.let {
        (it[0] - '0') * 1_000 + (it[2] - '0') * 100
      }

  /**
   * Symbol rate named in [format] ("GMSK 4k8" -> 4800,
   * "FSK 2k4" -> 2400), or 9600 when it names none.
   */
  val packetBaud: Int
    get() = Regex("""(\d+)k(\d)""").find(format)
      ?.let {
        it.groupValues[1]
          .toInt() * 1000 + it.groupValues[2]
          .toInt() * 100
      }
      ?.takeIf { it in setOf(2_400, 4_800, 9_600) }
        ?: 9_600
}
```

Una **ficha de señal** reúne lo necesario para una sola bajada. Observa los dos últimos parámetros:

- `sstvMode: SstvMode? = null`
- `defaultOffsetHz: Float = 0f`

El `= null` y el `= 0f` son **valores por defecto**. Quien crea una señal puede omitirlos.

Dentro de las llaves hay tres **propiedades calculadas**. No ocupan memoria como un campo: se calculan cada vez que se leen, mediante `get()`.

- `band` clasifica la frecuencia. El umbral de 300 MHz separa VHF de UHF.
- `fskDecoderBaud` contesta si el decodificador de paquetes puede intentarlo, y a qué velocidad.
- `packetBaud` extrae la velocidad escrita en el formato.

### Leer un texto con una expresión regular

—`format` es un texto libre, como `"GFSK 9k6 G3RUH AX.25"`. ¿Cómo obtienes de ahí el número 9600?

—Podría buscar la subcadena `9k6`.

—¿Y para `4k8`? ¿Y `2k4`? Describe el **patrón**, no cada caso.

Una **expresión regular** describe familias de textos. La primera de la ficha se lee así:

1. `\b` es una frontera de palabra.
2. `(?:GFSK|GMSK|FSK)` exige una de esas tres siglas, sin guardarla.
3. Un espacio.
4. `(9k6|4k8|2k4)` exige una de esas velocidades y **la guarda**: es el grupo 1.
5. `\b` cierra la palabra.

Las comillas triples `"""..."""` crean una **cadena cruda**, donde la barra invertida no necesita duplicarse.

La conversión es un pequeño truco aritmético. En el texto `"4k8"`:

```text
it[0] = '4'     it[2] = '8'
'4' - '0' = 4   '8' - '0' = 8

4 × 1000 + 8 × 100 = 4800
```

Restar dos caracteres en Kotlin da la distancia entre sus códigos. Como los dígitos son consecutivos, `'4' - '0'` vale 4.

—¿Y la cadena de signos `?.`? —preguntó Teseo—. `find(format)?.groupValues?.get(1)?.let { ... }`.

—Es una tubería que se corta limpiamente. Si no hay coincidencia, `find` devuelve `null`, y todo lo que sigue se salta. `let` ejecuta su bloque con el valor, solo si hay valor.

Antes de buscar, `fskDecoderBaud` descarta dos casos: los formatos que dicen `USP` o `BPSK`. El primero usa otro tipo de trama; el segundo, otra modulación. El decodificador de la aplicación no los entiende. Prefiere devolver «no» a fingir que lo intenta.

En `packetBaud`, la función `takeIf` conserva el valor solo si cumple una condición. Si no aparece ninguna velocidad admitida, `?: 9_600` pone la más común.

### El satélite

```kotlin
data class SpecialSatellite(
  val id: String,
  val name: String,
  /**
   * Null = no orbital elements found in CelesTrak:
   * tuning works, tracking/Doppler don't.
   */
  val noradId: Int?,
  val origin: String,
  val notes: String,
  val signals: List<SpecialSignal>,
  /**
   * Set when the satellite's data needs its own receive
   * settings instead of the audio-mode ones.
   */
  val radioProfile: RadioProfile? = null
) {
  val bestStatus: SignalStatus get() =
    signals.minBy { it.status.rank }.status
  fun has(kind: SignalKind) =
    signals.any { it.kind == kind }

  /**
   * The profile that applies to [signal]: the one of
   * this satellite when the signal is on its data
   * frequency.
   */
  fun profileFor(signal: SpecialSignal): RadioProfile? =
    radioProfile?.takeIf {
      kotlin.math.abs(
        it.freqMHz - signal.freqMHz
      ) < 0.002
    }
}
```

Dos funciones merecen atención:

- `bestStatus` toma, entre todas sus señales, la de menor `rank`.
- `has(kind)` pregunta si alguna señal es de cierta clase.

—¿Qué pasa con `bestStatus` si la lista de señales está vacía? —preguntó la doctora.

Teseo pensó.

—`minBy` no tiene ningún elemento que devolver. Lanzaría una excepción.

—Correcto. El diseño supone que todo satélite del catálogo tiene al menos una señal. Hoy se cumple. El tipo `List` no lo garantiza.

`profileFor` aplica un perfil especial solo si la señal está a menos de 0,002 MHz, es decir 2 kHz, de la frecuencia del perfil. Se usa `abs(a - b) < tolerancia` en lugar de `a == b`, porque comparar decimales por igualdad exacta es arriesgado.

```kotlin
/**
 * Receive settings for a CW + packet satellite. The
 * recorded I/Q no longer depends on the audio mode: the
 * channel filter uses [iqCutoffHz], the I/Q is centred
 * on the nominal frequency (plus Doppler and the user's
 * offset, never plus the CW pitch) and the packet
 * decoder gets its own narrower path.
 */
data class RadioProfile(
  val label: String,
  val freqMHz: Double,
  val baud: Int,
  val deviationHz: Int,
  /**
   * Cut-off (-6 dB) of the channel filter; the I/Q
   * stays flat to roughly 1.2 kHz less than this.
   */
  val iqCutoffHz: Double,
  /**
   * Low-pass in front of the second packet-decoder
   * path.
   */
  val decoderPrefilterHz: Double
)
```

Un `RadioProfile` existe porque dos satélites del catálogo necesitaban un canal distinto del habitual. La señal podía llegar varios kilohercios fuera del centro y el canal estrecho la mutilaba. El capítulo 8 explica los filtros que usan estos números.

> **Axioma del arquitecto.** Los casos especiales merecen un nombre y un lugar. Un caso especial escondido en un `if` sin explicación es una trampa para el siguiente lector.

## Escena 3: Las fábricas de fichas

—El catálogo tiene decenas de satélites —dijo Teseo—. Escribir cada señal con todos sus campos sería muy repetitivo.

—Y donde hay repetición, hay errores al copiar. Mira las pequeñas fábricas.

```kotlin
private const val MOXON = "Moxon"
private const val CIRC = "Circular"
private const val CIRC_MOXON = "Circular / Moxon"

private fun cw(
  freq: Double,
  detail: String,
  status: SignalStatus,
  antenna: String = MOXON
) = SpecialSignal(
  SignalKind
    .CW, freq, "CW", detail, status, antenna,
      ReceiveProfile
    .CW_BEACON
)

private fun tel(
  freq: Double, format: String, detail: String,
    status: SignalStatus, antenna: String =
    MOXON,
  profile: ReceiveProfile = ReceiveProfile.FM_AUDIO
) = SpecialSignal(
  SignalKind
    .TELEMETRY, freq, format, detail, status, antenna,
      profile
)

private fun music(
  freq: Double,
  tune: String,
  detail: String,
  status: SignalStatus
) = SpecialSignal(
  SignalKind
    .MUSIC, freq, tune, detail, status, MOXON,
      ReceiveProfile
    .FM_AUDIO
)

private fun ssb(
  freq: Double,
  detail: String,
  status: SignalStatus,
  antenna: String = CIRC_MOXON
) = SpecialSignal(
  SignalKind
    .SSB, freq, "SSB (USB)", detail, status, antenna,
      ReceiveProfile
    .USB_AUDIO
)

private fun fm(
  freq: Double,
  detail: String,
  status: SignalStatus,
  antenna: String = CIRC_MOXON
) = SpecialSignal(
  SignalKind
    .FM, freq, "FM voz", detail, status, antenna,
      ReceiveProfile
    .FM_AUDIO
)

private fun sstv(
  freq: Double,
  mode: String,
  detail: String,
  status: SignalStatus,
  antenna: String = MOXON,
  decoder: SstvMode? = null
) =
  SpecialSignal(
    SignalKind
      .SSTV, freq, mode, detail, status, antenna,
        ReceiveProfile
      .FM_AUDIO, sstvMode = decoder
  )
```

Cada función privada fija lo que no cambia y pide lo que sí. `cw(...)` siempre produce una señal de clase `CW`, con formato `"CW"` y el perfil de baliza.

Cuando el cuerpo de una función es una sola expresión, se usa `=` en lugar de llaves. Los parámetros con valor por defecto, como `antenna: String = MOXON`, evitan repetir la antena habitual.

Las constantes `MOXON`, `CIRC` y `CIRC_MOXON` nombran tres tipos de antena recomendada. Escribir el nombre una vez evita que una errata cree una cuarta antena imaginaria.

Así queda una entrada del catálogo:

```kotlin
  "CO-128", "CO-128 (MARMOTSat)", 69912, "Canadá",
  "Primer OSCAR canadiense (Univ. de Victoria, " +
    "lanzado 7 jul 2026). Digipeater VHF, balizas " +
    "CW en VHF y 10 m, vídeo DVB-S2 y sondeo " +
    "ionosférico. La baliza más fácil de toda la " +
    "guía.",
  listOf(
    cw(
      145.875,
      "CW 2 W con texto \"CQ DE VA7UVS CO-128…\" " +
        "en lugar de telemetría.",
      SignalStatus.ACTIVE,
      CIRC_MOXON
    )
  )
),
```

La lista completa se declara con `listOf(...)`, que crea una lista de **solo lectura**. El catálogo especial contiene 38 satélites. Aparecen íntegros en el Códice Final.

### `copy`: cambiar una sola cosa

Una señal necesitaba un desplazamiento inicial distinto:

```kotlin
// A carrier slightly below a USB receiver on the
// nominal frequency is lost by its audio. Tuning 2 kHz
// lower puts it near +1.5 kHz, inside both the audio
// and the flat part of the I/Q.
tel(
  145.935,
  "BPSK 1200",
  "USB sintonizado 2 kHz abajo (offset_hz -2000) " +
    "para que la señal caiga dentro del audio. La " +
    "app no la decodifica: usa el I/Q en el PC o " +
    "FUNcube Dashboard.",
  SignalStatus.ACTIVE,
  CIRC_MOXON,
  ReceiveProfile.USB_AUDIO
)
  .copy(defaultOffsetHz = -2_000f),
```

El comentario cuenta el motivo: una portadora que llega algo por debajo de un receptor de banda lateral sintonizado en la frecuencia nominal no aparece en el audio. Sintonizando 2 kHz más abajo, la señal cae dentro del audio.

`.copy(defaultOffsetHz = -2_000f)` crea una ficha **nueva**, igual a la anterior salvo en ese campo. La original no se modifica.

—Una observación terminó convertida en un valor por defecto.

—Sí. Y observa su modestia: es el punto de partida hasta que la persona guarde su propia corrección.

### Un comentario que envejeció

Valcárcel mostró el comentario que precede al catálogo:

```text
NORAD numbers were each checked against
CelesTrak by name; satellites CelesTrak does
not carry (UNNE-1B, JAMX01) keep a null id
rather than a guessed one.
```

—Dice que UNNE-1B y JAMX01 conservan el identificador vacío. Búscalos.

Teseo recorrió las entradas.

—UNNE-1B tiene 101101. JAMX01 tiene 100470.

—¿Quién miente?

—El comentario. El código es lo que se ejecuta.

—Más exactamente: el comentario quedó atrás cuando el código mejoró. La aplicación aprendió a convertir los elementos orbitales de esos objetos, como veremos en el capítulo 5, y alguien actualizó los datos sin actualizar la frase.

> **Axioma del arquitecto.** El compilador revisa el código. Nadie revisa los comentarios, salvo quien decide hacerlo.

### Dos índices al final

```kotlin
val byId: Map<String, SpecialSatellite> =
  satellites.associateBy { it.id }
val trackableIds: List<Int> =
  satellites.mapNotNull { it.noradId }.distinct()
```

- `associateBy { it.id }` construye un **mapa**: de cada identificador a su satélite. Buscar en un mapa cuesta, en promedio, O(1). Recorrer una lista cuesta O(n).
- `mapNotNull { it.noradId }` extrae los números y descarta los ausentes.
- `distinct()` elimina repetidos.

## Escena 4: Los otros dos censos

### Repetidores

Un **repetidor** de satélite recibe en una frecuencia, la de **subida**, y retransmite en otra, la de **bajada**.

```kotlin
/**
 * A satellite carrying an FM voice repeater (V/U or U/V
 * "transponder"): receive on the downlink, transmit on
 * the uplink through a CTCSS tone that opens the bird's
 * squelch. This app is receive-only, but the
 * uplink/tone are kept here for reference since they
 * matter for a full QSO. NORAD IDs corroborated across
 * n2yo/SatNOGS/KeepTrack for antenna pointing and
 * Doppler.
 *
 * [noradId] is nullable: a satellite can be confirmed
 * operational (not decayed) yet still have no
 * live-trackable entry here, if CelesTrak — the only
 * TLE source this app queries — doesn't currently
 * publish orbital elements for that specific catalog
 * number. Tuning/listening still works fine without a
 * TLE; only the automatic tracking/Doppler display
 * needs one.
 */
data class RepeaterSatellite(
  val id: String,
  val name: String,
  val noradId: Int?,
  val uplinkMHz: Double,
  val uplinkToneHz: Double,
  val downlinkMHz: Double,
  val downlinkBand: String,
  val notes: String
)
```

—La aplicación no transmite —objetó Teseo—. ¿Por qué guarda la frecuencia de subida y un tono?

—Como referencia para la persona. El **tono** es una señal grave, de unas decenas de hercios, que muchos repetidores exigen en la subida para abrirse. Guardarlo no hace que la aplicación pueda transmitir.

El catálogo tiene cuatro entradas. Esta es una, escrita con **argumentos con nombre**:

```kotlin
id = "AO-123",
name = "AO-123 (ASRTU-1)",
noradId = 61781,
uplinkMHz = 145.850,
uplinkToneHz = 67.0,
downlinkMHz = 435.400,
downlinkBand = "UHF",
notes =
  "Satélite universitario chino-ruso (Harbin " +
    "Institute of Technology / Amur " +
  "State University), repetidor FM V/U puesto en " +
    "servicio continuo en 2025."
```

Con ocho campos, muchos del mismo tipo, los nombres evitan intercambiar la subida con la bajada. El compilador no podría detectarlo: ambas son `Double`.

### Imágenes

```kotlin
/**
 * How a satellite's imagery is coded on the air. Only
 * [ImageFormat.SSTV] is something this app's decoder
 * ([com.hj8mec.radio.sensors.sstv.SstvDecoder]) can
 * turn into a picture live — LRPT and SSDV are digital
 * protocols (QPSK/GFSK symbol streams, Reed-Solomon
 * FEC, JPEG) that need a different decoder entirely.
 */
enum class ImageFormat { SSTV, LRPT, SSDV }
```

Tres formas de enviar una fotografía:

- **SSTV:** la imagen viaja como tonos de audio, línea por línea.
- **LRPT:** una transmisión digital usada por satélites meteorológicos Meteor. La recibe el puesto Meteor.
- **SSDV:** una imagen JPEG troceada en paquetes digitales.

```kotlin
/**
 * A satellite known to transmit pictures over
 * amateur/weather bands, researched from
 * ARISS/AMSAT/SatNOGS sources (see notes). [noradId] is
 * only set when the exact NORAD catalog number is
 * corroborated by multiple independent trackers —
 * entries without one are informational
 * (frequency/format reference) and can still be tuned
 * manually, but the app will not attempt to track or
 * Doppler-correct them since a wrong TLE match would
 * point the antenna at the wrong target.
 */
data class SstvSatellite(
  val id: String,
  val name: String,
  val noradId: Int?,
  val freqMHz: Double,
  val band: String,
  val format: ImageFormat,
  val mode: SstvMode?,
  val status: String,
  val notes: String
)
```

Ocho satélites comparten banda, formato y modo. Para ellos hay una fábrica:

```kotlin
private fun robot36(
  id: String,
  name: String,
  norad: Int?,
  freq: Double,
  status: String,
  notes: String
) =
  SstvSatellite(
    id,
    name,
    norad,
    freq,
    "UHF",
    ImageFormat.SSTV,
    SstvMode.ROBOT36,
    status,
    notes
  )
```

Está declarada fuera de cualquier clase: es una **función de nivel superior**. La palabra `private` la limita a su archivo.

El catálogo une dos listas con el operador `+`: ocho fichas detalladas y las ocho de la fábrica. Al final:

```kotlin
/**
 * Satellites the app can actually track (known NORAD
 * ID) — these get Doppler correction.
 */
val trackable = satellites.filter { it.noradId != null }
```

### La nota que se puso al día

—Las notas de los Meteor dicen ahora qué se recibe —observó Teseo—: OQPSK, 72 000 símbolos por segundo. Y que no es SSTV.

—Cada ficha apunta al puesto que sabe tratarla. No siempre fue así. En la versión anterior, las notas de los Meteor decían una cosa y la aplicación hacía otra. Al rehacer la recepción se revisaron las dos a la vez, y se retiró de la lista al N2-2, que ya no transmite LRPT.

> **Nota del arquitecto.** Un texto que describe al programa es parte del programa. Si no se revisa con él, envejece en silencio.

## Escena 5: La unificación

—Ya conoces las tres listas. Ahora quiero **una**, sin duplicados, con todas las bajadas de cada satélite. ¿Qué necesitas?

Teseo habló despacio.

—Una entrada por número NORAD. Dentro, una lista de enlaces. Cada enlace dice qué se oye, en qué frecuencia y qué pantalla lo recibe.

—Escríbelo como tipos.

```kotlin
/**
 * What can be heard from a satellite, as the radar
 * shows and filters it.
 */
enum class RadioTag(val label: String) {
  FM("Voz FM"),
  CW("CW"),
  DATA("Datos"),
  IMAGE("Imágenes"),
  SSB("SSB"),
  MUSIC("Música")
}
```

```kotlin
/** The Radio screen that receives a given frequency. */
enum class RadioDest(val label: String) {
  AUTO("Automático"),
  SSTV("SSTV"),
  REPEATER("Repetidores"),
  METEOR("Meteor")
}
```

```kotlin
/**
 * One downlink of a satellite, with where to open it
 * ([targetId] is the id inside that screen's
 * catalogue).
 */
data class RadioLink(
  val tag: RadioTag,
  val freqMHz: Double,
  val mode: String,
  val dest: RadioDest,
  val targetId: String
)
```

```kotlin
data class RadioTarget(
  val noradId: Int,
  val name: String,
  val links: List<RadioLink>
) {
  val tags: List<RadioTag> get() = links.map { it.tag }
    .distinct().sortedBy { it.ordinal }
}
```

`targetId` es el identificador de la ficha **dentro** del catálogo de destino. Así, al tocar un satélite en el radar, la pantalla correcta sabe qué ficha abrir.

La propiedad `tags` hace tres cosas en una cadena:

```text
links
  .map       de cada enlace, su etiqueta
  .distinct  sin repetidas
  .sortedBy  en el orden de la enumeración
```

`ordinal` es la posición de un valor dentro de su enumeración, empezando en cero.

### El objeto que construye el censo

```kotlin
object RadioCatalog {

  val targets: List<RadioTarget> by lazy { build() }

  val byNoradId: Map<Int, RadioTarget> by lazy {
    targets.associateBy { it.noradId }
  }

  val trackableIds: List<Int> get() =
    targets.map { it.noradId }
```

**`by lazy { build() }`** significa: no construyas la lista ahora. Constrúyela la primera vez que alguien la pida y guarda el resultado. Las siguientes lecturas devuelven lo guardado.

### La función `build`

```kotlin
private fun build(): List<RadioTarget> {
  val names = LinkedHashMap<Int, String>()
  val links =
    LinkedHashMap<Int, MutableList<RadioLink>>()

  fun add(noradId: Int, name: String, link: RadioLink) {
    names.putIfAbsent(noradId, name)
    val list =
      links.getOrPut(noradId) { mutableListOf() }
    // The same downlink listed in two catalogues for
    // the same screen is shown once.
    val duplicate = list.any {
      it.tag == link.tag && it.dest == link.dest &&
        (it.freqMHz * 1000)
          .roundToInt() == (link.freqMHz * 1000)
          .roundToInt()
    }
    if (!duplicate) list.add(link)
  }

  SpecialSatelliteData.satellites.forEach { sat ->
    val id = sat.noradId ?: return@forEach
    sat.signals.forEach { s ->
      add(
        id,
        sat.name,
        RadioLink(
          tagOf(s.kind),
          s.freqMHz,
          s.format,
          RadioDest.AUTO,
          sat.id
        )
      )
    }
  }
  RepeaterSatelliteData.satellites.forEach { sat ->
    val id = sat.noradId ?: return@forEach
    add(
      id,
      sat.name,
      RadioLink(
        RadioTag.FM,
        sat.downlinkMHz,
        "Repetidor FM",
        RadioDest.REPEATER,
        sat.id
      )
    )
  }
  SstvSatelliteData.trackable.forEach { sat ->
    val id = sat.noradId ?: return@forEach
    val dest = if (
      sat.format == ImageFormat.LRPT
    ) RadioDest.METEOR else RadioDest.SSTV
    add(
      id,
      sat.name,
      RadioLink(
        RadioTag.IMAGE,
        sat.freqMHz,
        sat.mode?.label ?: sat.format.name,
        dest,
        sat.id
      )
    )
  }

  return links.map { (id, list) ->
    RadioTarget(id, names.getValue(id), list)
  }
}
```

Analicemos las piezas.

**Dos mapas.** `names` guarda el nombre de cada número. `links`, su lista de enlaces. Son `LinkedHashMap`: mapas que además **recuerdan el orden de inserción**. El radar mostrará los satélites en un orden estable.

**Una función dentro de otra.** `add` es una **función local**. Solo existe dentro de `build` y puede usar sus variables. Tiene tres tareas:

1. `putIfAbsent` guarda el nombre solo si no había uno. El primer catálogo que aparece pone el nombre.
2. `getOrPut` obtiene la lista del satélite o crea una vacía.
3. Añade el enlace si no está repetido.

**¿Qué es repetido?** Misma etiqueta, misma pantalla de destino y misma frecuencia redondeada al kilohercio:

```text
(freqMHz × 1000).roundToInt()

436.795 MHz  →  436795
435.880 MHz  →  435880
```

Redondear a un entero evita comparar decimales que difieren en la última cifra binaria.

**Tres recorridos.** El orden de los tres `forEach` es una decisión: primero el catálogo especial, luego los repetidores y por último las imágenes.

**`return@forEach`.** Dentro de una lambda, un `return` sin etiqueta intentaría salir de la función que la contiene. La etiqueta `@forEach` significa «termina solo esta vuelta».

—El enlace repetido solo se descarta si coincide también el destino —observó Teseo—. Si el catálogo especial y el de repetidores listan el mismo FM, uno apunta a Automático y otro a Repetidores.

—Entonces se muestran los dos. ¿Es un error?

—No. Son dos formas distintas de recibirlo.

### La traducción de vocabularios

La función `tagOf`, que viste en el capítulo 1, traduce el vocabulario del catálogo especial al del radar. `SignalKind.TELEMETRY` se convierte en `RadioTag.DATA`.

—¿Por qué dos enumeraciones tan parecidas?

—Porque responden preguntas distintas. Una describe **la señal** según un catálogo. La otra, **el filtro** que verá la persona. Hoy casi coinciden. Mañana podrían separarse.

## Escena 6: El precio de buscar

Valcárcel cerró la proyección.

—Hablemos de costes. Llama *n* al número de enlaces que se añaden y *k* al número de enlaces que ya tiene un satélite.

### Notación O

La **notación O** describe cómo crece el trabajo cuando crecen los datos. Ignora constantes y se fija en la tendencia.

- O(1): el trabajo no crece.
- O(n): crece en proporción.
- O(n²): al doblar los datos, se cuadruplica.

En `build`:

- Localizar el satélite en el mapa: O(1) en promedio.
- Buscar un duplicado con `any`: O(k).
- En total: O(n · k).

—Con *k* muy pequeño, de unos pocos enlaces, es prácticamente lineal.

—¿Convendría un conjunto para detectar duplicados en O(1)?

Teseo lo pensó.

—Sería más rápido en teoría. Pero con tres o cuatro elementos no habría diferencia perceptible, y el código sería más largo. Además se construye una sola vez.

—Esa es una respuesta de arquitecto. La complejidad importa cuando *n* importa.

## Lo aprendido

### Lenguaje

- `data class` agrupa datos y aporta `copy` y comparación por contenido.
- Los parámetros admiten valores por defecto y nombres.
- Una propiedad con `get()` se calcula al leerse.
- `by lazy` aplaza un cálculo y lo guarda.
- `listOf`, `map`, `mapNotNull`, `any`, `distinct`, `sortedBy` y `associateBy` operan sobre colecciones.
- `?.let`, `takeIf` y `?:` encadenan operaciones que pueden no dar resultado.

### Estructuras de datos

- Lista: orden y recorrido.
- Mapa: búsqueda por clave.
- `LinkedHashMap`: mapa con orden de inserción.

### Oficio

- La identidad no debe depender de un texto para humanos.
- Un catálogo tiene fecha.
- Los comentarios envejecen.

## Ejercicios para la próxima guardia

1. ¿Qué devuelve `packetBaud` para el formato `"FSK 200–1600 bps"`?
2. ¿Qué devuelve `fskDecoderBaud` para `"SSDV 9k6 BPSK"`?
3. Dos enlaces tienen igual etiqueta y destino, con 437.625 y 437.6252 MHz. ¿Se consideran duplicados?
4. ¿Qué cambiaría si `names.putIfAbsent` fuera `names[noradId] = name`?
5. ¿Por qué `targets` usa `by lazy` y `trackableIds` usa `get()`?

## Respuestas

1. 9600. El formato no contiene el patrón de dígito, `k` y dígito, y se aplica el valor por defecto. Que devuelva un número no significa que esa señal sea decodificable.
2. `null`. El formato contiene `BPSK` y se descarta antes de buscar.
3. Sí. Multiplicados por 1000 y redondeados, ambos dan 437625.
4. El nombre sería el del **último** catálogo recorrido que incluya el satélite.
5. `targets` cuesta construirla y conviene guardarla. `trackableIds` vuelve a extraer los números en cada lectura; es barato, pero crea una lista nueva cada vez.

## En el próximo capítulo

—Ya sabes qué hay en el cielo y dónde sintonizarlo —dijo Valcárcel. Tomó el receptor y lo dejó en la palma metálica de Teseo—. Ahora pídele que sintonice.

—¿En qué idioma se le pide?

—No entiende Kotlin. No entiende frecuencias. Entiende bytes escritos en registros, y casi ningún manual le dice cuáles.

—Entonces, ¿cómo lo sabemos?

—Porque otros lo averiguaron antes y compartieron lo que descubrieron. En el **Capítulo 3: La puerta de cobre**.

---

[← Anterior](01-la-estacion-sorda.md) · [Índice](README.md) · [Siguiente →](03-la-puerta-de-cobre.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
