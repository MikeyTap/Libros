[← Anterior](01-planos-de-construccion.md) · [Índice](../README.md) · [Siguiente →](03-nucleo-el-reloj-de-los-cielos.md)

# Códice, tomo II. Núcleo: identidad y censo de los cielos

Lo primero que el motor sabe: cómo se llama y qué hay en el cielo.

## CoreIdentity.kt

Capítulos 1 y 13. El nombre que la aplicación entrega al núcleo.

Ruta: `core/…/radio/CoreIdentity.kt`

```kotlin
package com.hj8mec.radio

/**
 * The only thing the core module needs to know about
 * the app: the name it writes into pass reports and
 * exports. MainActivity sets it once, first thing.
 */
object CoreIdentity {
  /**
   * Full app name, as written in report.txt and in the
   * shareable summary.
   */
  @Volatile
  var appName: String = "HJ8MEC"

  /**
   * Short prefix of the decoder names recorded in
   * pass.json (`decoders[].decoder_name`).
   */
  @Volatile
  var decoderPrefix: String = "HJ8MEC"

  fun set(appName: String, decoderPrefix: String) {
    this.appName = appName
    this.decoderPrefix = decoderPrefix
  }
}
```

## RadioCatalog.kt

Capítulo 2. El censo unificado de satélites y sus enlaces a cada puesto.

Ruta: `core/…/radio/data/RadioCatalog.kt`

```kotlin
package com.hj8mec.radio.data

import kotlin.math.roundToInt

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

/** The Radio screen that receives a given frequency. */
enum class RadioDest(val label: String) {
  AUTO("Automático"),
  SSTV("SSTV"),
  REPEATER("Repetidores"),
  METEOR("Meteor")
}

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

data class RadioTarget(
  val noradId: Int,
  val name: String,
  val links: List<RadioLink>
) {
  val tags: List<RadioTag> get() = links.map { it.tag }
    .distinct().sortedBy { it.ordinal }
}

/**
 * Every trackable satellite of the three radio
 * catalogues, one entry per NORAD number. This is what
 * the radar follows: the same objects the Radio screens
 * can tune, nothing else.
 */
object RadioCatalog {

  val targets: List<RadioTarget> by lazy { build() }

  val byNoradId: Map<Int, RadioTarget> by lazy {
    targets.associateBy { it.noradId }
  }

  val trackableIds: List<Int> get() =
    targets.map { it.noradId }

  private fun build(): List<RadioTarget> {
    val names = LinkedHashMap<Int, String>()
    val links =
      LinkedHashMap<Int, MutableList<RadioLink>>()

    fun add(
      noradId: Int, name: String, link: RadioLink
    ) {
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

  private fun tagOf(kind: SignalKind): RadioTag =
    when (kind) {
    SignalKind.CW -> RadioTag.CW
    SignalKind.TELEMETRY -> RadioTag.DATA
    SignalKind.MUSIC -> RadioTag.MUSIC
    SignalKind.SSTV -> RadioTag.IMAGE
    SignalKind.SSB -> RadioTag.SSB
    SignalKind.FM -> RadioTag.FM
  }
}
```

## SpecialSatelliteData.kt

Capítulo 2. Satélites del modo automático, con sus señales y perfiles.

Ruta: `core/…/radio/data/SpecialSatelliteData.kt`

### SpecialSatelliteData.kt, parte 1 de 2

```kotlin
package com.hj8mec.radio.data

import com.hj8mec.radio.sensors.demod.DemodMode
import com.hj8mec.radio.sensors.sstv.SstvMode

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
```

### SpecialSatelliteData.kt, parte 2 de 2

```kotlin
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

/**
 * Satellite catalogue: CW, music, telemetry and SSTV
 * (status checked against AMSAT, SatNOGS and Libre
 * Space, cut-off 2026-11-08). NORAD numbers were each
 * checked against CelesTrak by name; satellites
 * CelesTrak does not carry (UNNE-1B, JAMX01) keep a
 * null id rather than a guessed one.
 */
object SpecialSatelliteData {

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

  val satellites: List<SpecialSatellite> = listOf(
    SpecialSatellite(
      "CO-128", "CO-128 (MARMOTSat)", 69912, "Canadá",
      "Primer OSCAR canadiense (Univ. de " +
        "Victoria, lanzado 7 jul 2026). Digipeater " +
        "VHF, balizas CW en VHF y 10 m, vídeo " +
        "DVB-S2 y sondeo ionosférico. La baliza más " +
        "fácil de toda la guía.",
      listOf(
        cw(
          145.875,
          "CW 2 W con texto \"CQ DE VA7UVS CO-128…" +
            "\" en lugar de telemetría.",
          SignalStatus.ACTIVE,
          CIRC_MOXON
        )
      )
    ),
    SpecialSatellite(
      "FO-126", "FO-126 (OrigamiSat-2)", 68795, "Japón",
      "CubeSat japonés de 2026: la baliza CW " +
        "alterna con paquetes AFSK 1200.",
      listOf(
        cw(
          437.505,
          "CW alterna con AFSK 1200.",
          SignalStatus.ACTIVE
        ),
        tel(
          437.505,
          "AFSK 1200 AX.25",
          "Tono 1700 Hz. Decodifica con Direwolf " +
            "o UZ7HO SoundModem.",
          SignalStatus.ACTIVE
        )
      )
    ),
    SpecialSatellite(
      "CAS-2T", "CAS-2T & KS-1Q", 41847, "China",
      "Baliza de telemetría en CW a 14 baudios.",
      listOf(
        cw(
          435.710,
          "CW de telemetría (14 baudios).",
          SignalStatus.ACTIVE
        )
      )
    ),
    SpecialSatellite(
      "FO-29", "FO-29 (JAS-2)", 24278, "Japón",
      "Transpondedor lineal. Su baliza sirve para " +
        "practicar la corrección Doppler. Luz solar " +
        "total hasta ~mediados de noviembre.",
      listOf(
        cw(
          435.795,
          "Baliza del transpondedor.",
          SignalStatus.ACTIVE
        ),
        ssb(
          435.850,
          "Transpondedor lineal inverso: bajada " +
            "435.800–435.900 MHz (subida " +
            "145.900–146.000 LSB). Por horario.",
          SignalStatus.ACTIVE
        )
      )
    ),
    SpecialSatellite(
      "RS-44", "RS-44 (DOSAAF-85)", 44909, "Rusia",
      "Transpondedor lineal de órbita alta: pasos " +
        "largos, baliza muy estable.",
      listOf(
        cw(
          435.605,
          "Baliza del transpondedor lineal.",
          SignalStatus.ACTIVE
        ),
        ssb(
          435.640,
          "Transpondedor lineal inverso: bajada " +
            "435.610–435.670 MHz (subida " +
            "145.935–145.995 LSB).",
          SignalStatus.ACTIVE
        )
      )
    ),
    SpecialSatellite(
      "LASARSAT", "LASARsat (OK0LSR)", 62391, "Chequia",
      "Lanzado 21 dic 2024; primera misión checa " +
        "liderada por estudiantes de secundaria. " +
        "Prueba láseres de alta potencia para " +
        "gestionar tráfico y basura espacial. " +
        "Órbita 485–497 km, inclinación 45°.",
      listOf(
        cw(
          436.925,
          "CW + telemetría GFSK 9k6 (no " +
            "decodificable con radio de mano).",
          SignalStatus.ACTIVE
        )
      )
    ),
    SpecialSatellite(
      "KOSTKA", "KOSTKA (OK0KST)", 69935, "Chequia",
      "Primer satélite checo hecho solo por " +
        "estudiantes (YSpace, Brno). Lanzado 7 jul " +
        "2026. Digipeater, CW y SSDV. Observado por " +
        "SatNOGS el 27 oct 2026. " +
        "El equipo indica un desfase de 500 Hz en " +
          "el transmisor sin decir el signo: la app " +
          "no lo suma; el ajuste fino queda en 0 " +
          "hasta que lo midas.",
      listOf(
        cw(
          436.870,
          "CW 20 WPM cada 2 min (salvo cuando " +
            "operan desde su estación): DE OK0KST = " +
            "U..R..T..P.. AR (U minutos encendido, " +
            "R reinicios, T °C micro, P °C " +
            "amplificador).",
          SignalStatus.ACTIVE
        ),
        tel(
          436.870,
          "GFSK 9k6 AX.25",
          "Una baliza de texto CSV cada 30 s: " +
            "G3RUH, desviación 2400 Hz, preámbulo " +
            "de 100 bytes. Campos en " +
            "cubesat.cz/telemetry-beacons. El WAV " +
            "de banda base I/Q sirve para " +
            "gr-satellites (AX.25 G3RUH).",
          SignalStatus.ACTIVE
        )
      ),
      radioProfile = RadioProfile(
        "KOSTKA / 9k6",
        436.870,
        9_600,
        2_400,
        iqCutoffHz = 15_000.0,
        decoderPrefilterHz = 7_000.0
      )
    ),
    SpecialSatellite(
      "UNNE-1B", "UNNE-1B (HADES-E2)", 101101,
        "AMSAT-EA",
      "Lanzado en octubre de 2026. Su número de " +
        "catálogo (101101) no cabe en un TLE " +
        "clásico: CelesTrak solo lo publica en " +
        "JSON/OMM y la app lo convierte para " +
        "seguirlo.",
      listOf(
        cw(
          436.888,
          "CW + FSK 200 + CODEC2.",
          SignalStatus.RECENT
        ),
        tel(
          436.888,
          "FSK 200 bps",
          "Paquetes de telemetría; decodificador " +
            "de AMSAT-EA.",
          SignalStatus.RECENT
        )
      )
    ),
    SpecialSatellite(
      "UMKA-1", "UmKA-1 (RS40S)", 57172,
        "Rusia — Escuela n.º 29 de Podolsk",
      "School Space Telescope. Canción de cuna " +
        "del oso polar del dibujo animado Umka, " +
        "dibujos infantiles por SSTV, y CW a " +
        "petición. Todo en banda de aficionado.",
      listOf(
        cw(
          437.625,
          "CW \"RS40S UMKA1 RS40S\", activado a " +
            "petición o en eventos.",
          SignalStatus.SPORADIC
        ),
        music(
          437.625,
          "Canción de cuna del oso polar",
          "Melodía entre ráfagas de telemetría GMSK.",
          SignalStatus.SPORADIC
        ),
        sstv(
          437.625,
          "Robot 36",
          "Dibujos escolares.",
          SignalStatus.ACTIVE,
          decoder = SstvMode.ROBOT36
        )
      )
    ),
    SpecialSatellite(
      "TO-108", "TO-108 (CAS-6)", 44879, "China",
      "Transpondedor intermitente: muchas veces " +
        "solo se oye la portadora.",
      listOf(
        cw(
          145.910,
          "Solo portadora.",
          SignalStatus.LISTED,
          CIRC_MOXON
        )
      )
    ),
    SpecialSatellite(
      "LO-19", "LO-19 (LUSAT)", 20442, "Argentina",
      "Satélite argentino de 1990; históricamente " +
        "CW o portadora de 900 mW. Escúchalo como " +
        "reto, sin garantía.",
      listOf(
        cw(
          437.125,
          "CW o portadora de 900 mW.",
          SignalStatus.UNCERTAIN
        )
      )
    ),
    SpecialSatellite(
      "UO-11", "UO-11 (UoSAT-2)", 14781, "Reino Unido",
      "Lanzado en 1984. Manda texto ASCII, no " +
        "tramas AX.25: el TNC APRS no lo entiende. " +
        "Sus sensores llevan años sin datos reales: " +
        "es un trofeo histórico más que una fuente " +
        "de información.",
      listOf(
        tel(
          145.826,
          "AFSK 1200 ASCII",
          "Texto ASCII en FM. Graba el audio y " +
            "pásalo por un decodificador AFSK " +
            "genérico.",
          SignalStatus.ACTIVE,
          CIRC
        )
      )
    ),
    SpecialSatellite(
      "AO-73", "AO-73 (FUNcube-1)", 39444,
        "Reino Unido",
      "Telemetría BPSK 1200 que se envía al Data " +
        "Warehouse de FUNcube con el FUNcube " +
        "Dashboard.",
      listOf(
        // A carrier slightly below a USB receiver on
        // the nominal frequency is lost by its audio.
        // Tuning 2 kHz lower puts it near +1.5 kHz,
        // inside both the audio and the flat part of
        // the I/Q.
        tel(
          145.935,
          "BPSK 1200",
          "USB sintonizado 2 kHz abajo (offset_hz " +
            "-2000) para que la señal caiga dentro " +
            "del audio. La app no la decodifica: " +
            "usa el I/Q en el PC o FUNcube " +
            "Dashboard.",
          SignalStatus.ACTIVE,
          CIRC_MOXON,
          ReceiveProfile.USB_AUDIO
        )
          .copy(defaultOffsetHz = -2_000f),
        ssb(
          145.960,
          "Transpondedor lineal: bajada " +
            "145.950–145.970 MHz (subida " +
            "435.130–435.150 LSB). Solo en eclipse; " +
            "la frecuencia deriva.",
          SignalStatus.SPORADIC
        )
      )
    ),
    SpecialSatellite(
      "OTP-2", "OTP-2", 63235,
        "EE. UU. — Rogue Space Systems",
      "Banco de pruebas con 4 cámaras. Órbita " +
        "heliosíncrona 97,4°. Toca el tema de " +
        "Kerbal Space Program entre ráfagas. " +
        "Comparte frecuencia con Replicator-2: " +
        "identifícalo por la melodía. Doppler ≈ ±9 " +
        "kHz.",
      listOf(
        music(
          400.500,
          "Tema de Kerbal Space Program",
          "GFSK 4k8 AX.25 + música (−3,5 kHz de " +
            "deriva).",
          SignalStatus.ACTIVE
        )
      )
    ),
    SpecialSatellite(
      "REPLICATOR-2", "Replicator-2", 69927,
        "Polonia — Orbital Matter",
      "Lanzado 7 jul 2026. GFSK 9k6 solo en UHF. " +
        "Baliza \"Crazy Frog\" simplificada cada 3 " +
        "minutos.",
      listOf(
        music(
          400.500,
          "\"Crazy Frog\" cada 3 min",
          "Comparte frecuencia con OTP-2.",
          SignalStatus.ACTIVE
        )
      )
    ),
    SpecialSatellite(
      "TMICROSAT-1", "T.MicroSat-1 (TRON 1)", 66766,
        "Taiwán — Tron Future Tech",
      "CubeSat 8U que demuestra comunicaciones de " +
        "banda ancha en banda Ka. Balizas GFSK 9k6 " +
        "cada 60 s.",
      listOf(
        music(
          401.025,
          "\"Oda a la alegría\"",
          "Entre las balizas de telemetría.",
          SignalStatus.ACTIVE
        ),
        tel(
          401.025,
          "GFSK 9k6 G3RUH AX.25",
          "Baliza de telemetría cada ~60 s " +
            "(SatNOGS: GFSK 9600, G3RUH, AX.25). La " +
            "app la decodifica con el decodificador " +
            "de paquetes 9k6 (CRC verificado).",
          SignalStatus.ACTIVE
        )
      ),
      // Bursts can sit several kHz below the centre, so
      // the signal reached -11 kHz while the 12k
      // channel was flat only to 10.9 kHz. Same wide,
      // centred channel as KOSTKA (not yet tried on a
      // real pass).
      radioProfile = RadioProfile(
        "T.MicroSat-1 / 9k6",
        401.025,
        9_600,
        2_400,
        iqCutoffHz = 15_000.0,
        decoderPrefilterHz = 7_000.0
      )
    ),
    SpecialSatellite(
      "OPTISAT", "OPTISAT", 68418,
        "Grecia — Planetek Hellas",
      "CubeSat 6U.",
      listOf(
        music(
          400.3575,
          "\"Oda a la alegría\"",
          "Entre ráfagas de datos.",
          SignalStatus.ACTIVE
        ),
        tel(
          400.360,
          "GMSK 4k8",
          "Telemetría según SatNOGS (GMSK 4800 " +
            "baudios, sin datos decodificados en " +
            "los últimos 30 días). La app la " +
            "decodifica con el decodificador de " +
            "paquetes a 4k8 (AX.25/HDLC con CRC " +
            "verificado, con o sin scrambler " +
            "G3RUH); si la trama no es AX.25 solo " +
            "queda el I/Q de banda base.",
          SignalStatus.UNCERTAIN
        )
      )
    ),
    SpecialSatellite(
      "OOTB", "Out of the Box", 68428,
        "SpaceLocker / EnduroSat",
      "Satélite de 20 kg.",
      listOf(
        music(
          402.360,
          "\"Oda a la alegría\"",
          "Entre ráfagas de datos.",
          SignalStatus.ACTIVE
        ),
        tel(
          402.360,
          "GMSK 9k6",
          "Ráfagas muy cortas (0,1-0,3 s) cada ~1 " +
            "min; la app las decodifica con el " +
            "decodificador de paquetes 9k6 (CRC " +
            "verificado).",
          SignalStatus.ACTIVE
        )
      )
    ),
    SpecialSatellite(
      "TMICROSAT-2", "T.MicroSat-2", 68433,
        "Taiwán — Tron Future Tech",
      "Hermano del T.MicroSat-1; comparte frecuencia.",
      listOf(
        music(
          401.025,
          "\"Oda a la alegría\"",
          "Figura en las listas de AMSAT sin " +
            "reporte esa semana.",
          SignalStatus.LISTED
        )
      )
    ),
    SpecialSatellite(
      "BALKAN-1", "BALKAN-1", 62611, "—",
      "Listado por AMSAT, sin reporte reciente.",
      listOf(
        music(
          401.360,
          "\"Oda a la alegría\"",
          "",
          SignalStatus.LISTED
        )
      )
    ),
    SpecialSatellite(
      "EMISAR", "EMISAR", 68427, "—",
      "Listado por AMSAT, sin reporte reciente.",
      listOf(
        music(
          401.334,
          "\"Oda a la alegría\"",
          "",
          SignalStatus.LISTED
        )
      )
    ),
    SpecialSatellite(
      "FLAMINGO-1", "Flamingo-1", 67391, "—",
      "Listado por AMSAT, sin reporte reciente.",
      listOf(
        music(
          401.050,
          "\"Oda a la alegría\"",
          "",
          SignalStatus.LISTED
        )
      )
    ),
    SpecialSatellite(
      "ISS", "ISS (ARISS)", 25544, "Internacional",
      "Imágenes SSTV solo durante eventos ARISS " +
        "anunciados.",
      listOf(
        sstv(
          145.800,
          "PD120",
          "Eventos ARISS.",
          SignalStatus.ACTIVE,
          CIRC,
          SstvMode.PD120
        ),
        tel(
          145.825,
          "APRS AFSK 1200 AX.25",
          "Digipeater APRS de la ISS (FM). " +
            "Decodifica con Direwolf o UZ7HO " +
            "SoundModem.",
          SignalStatus.ACTIVE,
          CIRC
        ),
        fm(
          437.800,
          "Repetidor FM de la tripulación: subida " +
            "145.990 MHz (67 Hz). Solo cuando está " +
            "activado.",
          SignalStatus.SPORADIC
        )
      )
    ),
    SpecialSatellite(
      "RS95S", "RS95S (QMR-KWT-2)", 67291, "Kuwait",
      "También repetidor FM en pruebas.",
      listOf(
        sstv(
          436.950,
          "Robot 36",
          "",
          SignalStatus.ACTIVE,
          decoder = SstvMode.ROBOT36
        )
      )
    ),
    SpecialSatellite(
      "HC1PX", "HC1PX (Galápagos)", 67279, "Ecuador",
      "Satélite ecuatoriano.",
      listOf(
        sstv(
          437.050,
          "Robot 36",
          "",
          SignalStatus.ACTIVE,
          decoder = SstvMode.ROBOT36
        )
      )
    ),
    SpecialSatellite(
      "RS90S", "Luka-1 / Luča-1 (RS90S)", 67287,
        "Montenegro",
      "CubeSat 1U lanzado el 28 dic 2025. Mide " +
        "radiación cósmica y toma imágenes a ~600 " +
        "km. Su SSTV solo sale en campañas; la " +
        "última fue el 9–10 oct 2026.",
      listOf(
        sstv(
          437.180,
          "Robot 36",
          "Solo en campañas (p. ej. 13 nov 2026, " +
            "Día de la Cultura de Montenegro).",
          SignalStatus.ACTIVE,
          decoder = SstvMode.ROBOT36
        ),
        tel(
          437.180,
          "FSK 2k4 USP",
          "Según los metadatos de gr-satellites " +
            "(Luca/RS90S): FSK 2400 baudios con " +
            "trama USP, NO AX.25. El decodificador " +
            "de paquetes de la app (AX.25/HDLC) no " +
            "entiende USP: graba el I/Q de banda " +
            "base y decodifica con gr-satellites. " +
            "No se conoce baliza CW ni musical.",
          SignalStatus.UNCERTAIN
        )
      )
    ),
    SpecialSatellite(
      "RS38S", "RS38S (VIZARD-meteo)", 57189, "Rusia",
      "", listOf(
        sstv(
          437.825,
          "Robot 36",
          "",
          SignalStatus.ACTIVE,
          decoder = SstvMode.ROBOT36
        )
      )
    ),
    SpecialSatellite(
      "RS18S", "RS18S (SakhaCube)", 67290,
        "Rusia — Yakutia",
      "", listOf(
        sstv(
          437.350,
          "Robot 36",
          "",
          SignalStatus.ACTIVE,
          decoder = SstvMode.ROBOT36
        )
      )
    ),
    SpecialSatellite(
      "RS57S", "RS57S (Monitor-4)", 57182, "Rusia",
      "", listOf(
        sstv(
          436.080,
          "Robot 36",
          "",
          SignalStatus.ACTIVE,
          decoder = SstvMode.ROBOT36
        )
      )
    ),
    SpecialSatellite(
      "RS58S", "RS58S (Monitor-3)", 57180, "Rusia",
      "", listOf(
        sstv(
          435.290,
          "Robot 36",
          "",
          SignalStatus.ACTIVE,
          decoder = SstvMode.ROBOT36
        )
      )
    ),
    SpecialSatellite(
      "JAMX01", "JAMX01 (Jing'an Dream Star)", 100470,
        "China",
      "Número de catálogo 100470 (solo JSON/OMM " +
        "en CelesTrak): la app convierte los " +
        "elementos para seguirlo.",
      listOf(
        sstv(
          435.175,
          "Robot 36",
          "",
          SignalStatus.ACTIVE,
          decoder = SstvMode.ROBOT36
        )
      )
    ),
    SpecialSatellite(
      "IO-86", "IO-86 (LAPAN-A2)", 40931, "Indonesia",
      "Órbita casi ecuatorial (≈6°): en latitudes " +
        "bajas pasa varias veces seguidas. También " +
        "es repetidor FM. Seguimiento con un TLE " +
        "fijo de mayo 2025: la posición es " +
        "aproximada.",
      listOf(
        sstv(
          435.880,
          "PD50",
          "El decodificador de la app aún no " +
            "soporta PD50: se graba el audio.",
          SignalStatus.LISTED
        ),
        fm(
          435.880,
          "Repetidor FM: subida 145.880 MHz (tono " +
            "88.5 Hz). Se activa por horario.",
          SignalStatus.SPORADIC
        )
      )
    ),
    SpecialSatellite(
      "RS27S", "RS27S (UTMN-2)", 57203, "Rusia — UTMN",
      "", listOf(
        sstv(
          436.125,
          "Robot 36",
          "",
          SignalStatus.LISTED,
          decoder = SstvMode.ROBOT36
        )
      )
    ),
    SpecialSatellite(
      "SONATE-2", "SONATE-2", 59112, "Alemania",
      "Transmite según calendario.",
      listOf(
        sstv(
          145.880,
          "Martin M1",
          "El decodificador de la app aún no " +
            "soporta Martin M1: se graba el audio.",
          SignalStatus.LISTED,
          CIRC
        )
      )
    ),
    SpecialSatellite(
      "SO-50", "SO-50 (SaudiSat-1C)", 27607,
        "Arabia Saudita",
      "Repetidor FM clásico. Hay que armarlo con " +
        "un tono de 74.4 Hz durante 2 s y después " +
        "queda 10 min encendido. Subida 145.850 MHz " +
        "(67 Hz).",
      listOf(
        fm(
          436.795,
          "Repetidor FM: subida 145.850 MHz (67 " +
            "Hz); armar con 74.4 Hz / 2 s.",
          SignalStatus.ACTIVE
        )
      )
    ),
    SpecialSatellite(
      "AO-123", "AO-123 (ASRTU-1)", 61781,
        "China — ASRTU",
      "Repetidor FM V/U (subida 145.850 MHz, 67 " +
        "Hz) e imágenes SSDV en UHF; también tiene " +
        "un enlace de imágenes en 10 GHz que este " +
        "receptor no cubre. Estado dudoso: AMSAT lo " +
        "anunció como servicio continuo pero hubo " +
        "reportes de inactividad.",
      listOf(
        fm(
          435.400,
          "Repetidor FM: subida 145.850 MHz (67 Hz).",
          SignalStatus.UNCERTAIN
        ),
        tel(
          436.210,
          "SSDV 9k6 BPSK",
          "Imágenes SSDV. Graba el audio y " +
            "decodifica con gr-satellites.",
          SignalStatus.UNCERTAIN
        )
      )
    ),
    SpecialSatellite(
      "SO-127", "SO-127 (HADES-SA / SpinnyONE)", 68446,
        "España — AMSAT-EA",
      "Lanzado el 30 mar 2026 (Transporter-16). " +
        "Telemetría, imágenes SSDV, voz CODEC2 y " +
        "BBS. Alterna 800 y 200 bps cada 30 días. " +
        "Subida 145.875 MHz (FSK 200 bps).",
      listOf(
        tel(
          436.875,
          "FSK 200–1600 bps",
          "Telemetría, SSDV y CODEC2. Graba el " +
            "audio y decodifica con gr-satellites.",
          SignalStatus.ACTIVE
        )
      )
    ),
    SpecialSatellite(
      "ITUPSAT1", "ITUpSAT1", 35935, "Turquía — ITU",
      "Picosatélite de 2009. Baliza CW de 0,1 W " +
        "con identificación y telemetría simple " +
        "cada 2 min; el mismo canal lleva GFSK " +
        "19200 bps. Sin reportes recientes " +
        "verificados.",
      listOf(
        cw(
          437.325,
          "CW 0,1 W: indicativo TA1KS y " +
            "telemetría simple cada 2 min.",
          SignalStatus.UNCERTAIN
        ),
        tel(
          437.325,
          "GFSK 19200 bps",
          "Mismo canal que la baliza CW (1 W).",
          SignalStatus.UNCERTAIN
        )
      )
    )
  )

  val byId: Map<String, SpecialSatellite> =
    satellites.associateBy { it.id }
  val trackableIds: List<Int> =
    satellites.mapNotNull { it.noradId }.distinct()
}
```

## RepeaterSatelliteData.kt

Capítulo 2. Satélites con repetidor de voz.

Ruta: `core/…/radio/data/RepeaterSatelliteData.kt`

```kotlin
package com.hj8mec.radio.data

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

object RepeaterSatelliteData {
  val satellites = listOf(
    RepeaterSatellite(
      id = "SO-50",
      name = "SO-50 (SaudiSat-1C)",
      noradId = 27607,
      uplinkMHz = 145.850,
      uplinkToneHz = 67.0,
      downlinkMHz = 436.795,
      downlinkBand = "UHF",
      notes =
        "El repetidor FM más popular para " +
          "empezar. Tras un tono de 74.4 Hz de " +
        "\"despertador\" queda activo 10 minutos; " +
          "el downlink UHF no necesita tono para " +
        "escuchar, solo el uplink VHF lo necesita " +
          "(67.0 Hz) para transmitir."
    ),
    RepeaterSatellite(
      id = "AO-123",
      name = "AO-123 (ASRTU-1)",
      noradId = 61781,
      uplinkMHz = 145.850,
      uplinkToneHz = 67.0,
      downlinkMHz = 435.400,
      downlinkBand = "UHF",
      notes =
        "Satélite universitario chino-ruso " +
          "(Harbin Institute of Technology / Amur " +
        "State University), repetidor FM V/U " +
          "puesto en servicio continuo en 2025."
    ),
    RepeaterSatellite(
      id = "IO-86",
      name = "IO-86 (LAPAN-A2)",
      // CelesTrak has no orbital elements for 40931
      // (checked CATNR, GROUP=amateur, GROUP=active —
      // none carry it, even though its SATCAT entry
      // shows it as operational, not decayed). The app
      // now falls back to a hand-verified TLE for this
      // one satellite (see ManualTleFallbacks) so
      // tracking still works, just less precisely over
      // time.
      noradId = 40931,
      uplinkMHz = 145.880,
      uplinkToneHz = 88.5,
      downlinkMHz = 435.880,
      downlinkBand = "UHF",
      notes =
        "Microsatélite indonesio (LAPAN/ORARI), " +
          "operativo y muy activo los fines de " +
        "semana. Tono de uplink poco común (88.5 " +
          "Hz, no el 67.0 Hz habitual) — no afecta " +
        "a la recepción, solo a transmitir. " +
          "Seguimiento con un TLE fijo de mayo 2025 " +
        "(CelesTrak no publica uno vigente para " +
          "este satélite) — la posición es " +
        "aproximada, no exacta, y se degrada con " +
          "el tiempo."
    ),
    RepeaterSatellite(
      id = "ISS-FM",
      name = "ISS (ZARYA) — Repetidor FM",
      noradId = 25544,
      uplinkMHz = 145.990,
      uplinkToneHz = 67.0,
      downlinkMHz = 437.800,
      downlinkBand = "UHF",
      notes =
        "Repetidor FM cruzado de la ISS " +
          "(independiente de los eventos SSTV). " +
          "Suele " +
        "estar disponible fuera de los horarios " +
          "en que la tripulación usa la radio para " +
        "otras cosas — comprueba actividad " +
          "reciente antes de una pasada."
    )
  )
}
```

## SstvSatelliteData.kt

Capítulo 2. Satélites que envían imágenes.

Ruta: `core/…/radio/data/SstvSatelliteData.kt`

```kotlin
package com.hj8mec.radio.data

import com.hj8mec.radio.sensors.sstv.SstvMode

/**
 * How a satellite's imagery is coded on the air. Only
 * [ImageFormat.SSTV] is something this app's decoder
 * ([com.hj8mec.radio.sensors.sstv.SstvDecoder]) can
 * turn into a picture live — LRPT and SSDV are digital
 * protocols (QPSK/GFSK symbol streams, Reed-Solomon
 * FEC, JPEG) that need a different decoder entirely.
 */
enum class ImageFormat { SSTV, LRPT, SSDV }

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

object SstvSatelliteData {

  /** ISS NORAD catalog ID — well-known, unambiguous. */
  private const val ISS_NORAD_ID = 25544

  val satellites: List<SstvSatellite> = listOf(
    SstvSatellite(
      id = "ISS-VHF",
      name = "ISS (ZARYA) — VHF",
      noradId = ISS_NORAD_ID,
      freqMHz = 145.800,
      band = "VHF",
      format = ImageFormat.SSTV,
      mode = SstvMode.PD120,
      status = "ACTIVA — eventos ARISS periódicos",
      notes =
        "Frecuencia clásica de SSTV de la ISS en " +
          "2 m, normalmente en modo PD120 " +
        "(a veces Robot 36). Calendario de " +
          "eventos: " +
          "ariss.org/upcoming-sstv-events.html"
    ),
    SstvSatellite(
      id = "ISS-UHF",
      name = "ISS (ZARYA) — UHF",
      noradId = ISS_NORAD_ID,
      freqMHz = 437.550,
      band = "UHF",
      format = ImageFormat.SSTV,
      mode = SstvMode.ROBOT36,
      status =
        "ACTIVA — usada en eventos ARISS recientes",
      notes =
        "Downlink de 70 cm usado en eventos SSTV " +
          "recientes de la ISS, en modo Robot 36 " +
        "(~2 min entre imágenes)."
    ),
    SstvSatellite(
      id = "ARISSAT-1",
      name = "ARISSat-1 / KEDR (histórico)",
      noradId = null,
      freqMHz = 145.950,
      band = "VHF",
      format = ImageFormat.SSTV,
      mode = null,
      status = "INACTIVA — reentró en 2011",
      notes =
        "CubeSat desplegado desde la ISS en 2011, " +
          "transmitía SSTV en modo PD180 junto " +
        "con telemetría e identificación por voz. " +
          "Incluido solo como referencia histórica; " +
        "ya no transmite y no tiene TLE cargado."
    ),

    // --- CubeSats universitarios rusos (programa
    // educativo Space-π) ---
    SstvSatellite(
      id = "UMKA-1",
      name = "UmKA-1 (RS40S) — Space-π / Podolsk",
      noradId = 57172,
      freqMHz = 437.625,
      band = "UHF",
      format = ImageFormat.SSTV,
      mode = SstvMode.ROBOT36,
      status = "EVENTOS OCASIONALES — proyecto Space-π",
      notes =
        "CubeSat ruso (Sputnix / Liceo Podolsk " +
          "N°29) que transmite dibujos infantiles " +
        "y fotos de la cámara astronómica de a " +
          "bordo en SSTV Robot 36 durante eventos " +
        "programados; el resto del tiempo " +
          "transmite solo telemetría."
    ),
    SstvSatellite(
      id = "LOBACHEVSKY",
      name =
        "Lobachevsky (RS83S) — Univ. Nizhni Nóvgorod",
      noradId = 67282,
      freqMHz = 435.500,
      band = "UHF",
      format = ImageFormat.SSDV,
      mode = null,
      status = "ACTIVA — lanzado dic. 2025",
      notes =
        "CubeSat 16U del programa Space-π. Sus " +
          "imágenes van por un repetidor digital " +
        "GFSK 9k6 (SSDV sobre paquetes AX.25/KISS " +
          "con corrección de errores), no por tono " +
        "SSTV analógico — el decodificador de " +
          "esta pantalla no aplica. Para recibirlas " +
          "hace " +
        "falta un decodificador SSDV/GFSK aparte; " +
          "aquí sirve para seguimiento y Doppler, o " +
        "para grabar IQ crudo desde ESCUCHA y " +
          "procesarlo con software externo."
    ),

    // --- Satélites meteorológicos rusos Meteor-M (LRPT
    // digital, no SSTV) --- Solo los que transmiten
    // (ver MeteorSatellites). El N2-2 se retiró: su
    // LRPT dejó de funcionar.
    SstvSatellite(
      id = "METEOR-M2-4",
      name = "Meteor-M N°2-4",
      noradId = 59051,
      freqMHz = 137.900,
      band = "VHF",
      format = ImageFormat.LRPT,
      mode = null,
      status =
        "ACTIVO — el más recomendado para " +
          "recepción hoy",
      notes =
        "Imágenes de la Tierra por LRPT digital " +
          "(OQPSK, 72 000 símbolos/s, unos 110 kHz " +
          "de " +
        "ancho). Frecuencia de respaldo 137,100 " +
          "MHz. No es SSTV."
    ),
    SstvSatellite(
      id = "METEOR-M2-3",
      name = "Meteor-M N°2-3",
      noradId = 57166,
      freqMHz = 137.900,
      band = "VHF",
      format = ImageFormat.LRPT,
      mode = null,
      status = "ACTIVO con limitaciones",
      notes =
        "Imágenes de la Tierra por LRPT digital " +
          "(OQPSK, 72 000 símbolos/s, unos 110 kHz " +
          "de " +
        "ancho). Hay reportes de señal más débil " +
          "que la del N°2-4. No es SSTV."
    ),
    SstvSatellite(
      id = "QMR-KWT-2",
      name = "RS95S (QMR-KWT-2 · Moon of Kuwait)",
      noradId = 67291,
      freqMHz = 436.950,
      band = "UHF",
      format = ImageFormat.SSTV,
      mode = SstvMode.ROBOT36,
      status =
        "ACTIVO — también repetidor FM en pruebas",
      notes =
        "CubeSat 1U con cámara que transmite " +
          "imágenes SSTV Robot 36."
    )
  ) + listOf(
    robot36(
      "HC1PX",
      "HC1PX (Galápagos, Ecuador)",
      67279,
      437.050,
      "ACTIVO",
      "Satélite ecuatoriano."
    ),
    robot36(
      "RS90S",
      "RS90S (Luca, Montenegro)",
      67287,
      437.180,
      "ACTIVO — solo en campañas",
      "La última campaña fue el 9–10 oct 2026."
    ),
    robot36(
      "RS38S",
      "RS38S (VIZARD-meteo)",
      57189,
      437.825,
      "ACTIVO",
      "Robot 36."
    ),
    robot36(
      "RS18S",
      "RS18S (SakhaCube)",
      67290,
      437.350,
      "ACTIVO",
      "Robot 36."
    ),
    robot36(
      "RS57S",
      "RS57S (Monitor-4)",
      57182,
      436.080,
      "ACTIVO",
      "Robot 36."
    ),
    robot36(
      "RS58S",
      "RS58S (Monitor-3)",
      57180,
      435.290,
      "ACTIVO",
      "Robot 36."
    ),
    robot36(
      "RS27S",
      "RS27S (UTMN-2)",
      57203,
      436.125,
      "LISTADO — sin reporte reciente",
      "Robot 36."
    ),
    robot36(
      "JAMX01",
      "JAMX01",
      100470,
      435.175,
      "ACTIVO",
      "Número de catálogo 100470 (solo JSON/OMM " +
        "en CelesTrak): la app convierte los " +
        "elementos para seguirlo."
    )
  )

  /**
   * Satellites the app can actually track (known NORAD
   * ID) — these get Doppler correction.
   */
  val trackable =
    satellites.filter { it.noradId != null }
}
```

## MeteorSatellites.kt

Capítulo 7. Los Meteor que se ofrecen y la fecha en que se comprobaron.

Ruta: `core/…/radio/data/MeteorSatellites.kt`

```kotlin
package com.hj8mec.radio.data

/**
 * A Meteor-M satellite whose LRPT pictures can be
 * received today.
 */
data class MeteorSatellite(
  /** Same id as its entry in [SstvSatelliteData]. */
  val id: String,
  val name: String,
  val noradId: Int,
  /**
   * Usual downlink first, then the ones it has also
   * used. The operator changes them without notice.
   */
  val frequenciesMHz: List<Double>,
  val notes: String
)

/**
 * Only satellites reported as transmitting LRPT when
 * the list was checked, 30 November 2026, all at 72
 * ksym/s with APIDs 64, 65 and 67. Meteor-M N2-2 is
 * left out: its LRPT stopped working.
 */
object MeteorSatellites {
  const val CHECKED_ON = "30-11-2026"

  val active: List<MeteorSatellite> = listOf(
    MeteorSatellite(
      id = "METEOR-M2-4",
      name = "Meteor-M N2-4",
      noradId = 59051,
      frequenciesMHz = listOf(137.900, 137.100),
      notes =
        "El más nuevo y el más recomendable. " +
          "Envía los canales 1, 2 y 4 (APID 64, 65 " +
          "y 67)."
    ),
    MeteorSatellite(
      id = "METEOR-M2-3",
      name = "Meteor-M N2-3",
      noradId = 57166,
      frequenciesMHz = listOf(137.900, 137.100),
      notes =
        "Activo con limitaciones; hay reportes de " +
          "que llega más débil que el N2-4. " +
        "Envía los canales 1, 2 y 4 (APID 64, 65 y 67)."
    )
  )
}
```

---

[← Anterior](01-planos-de-construccion.md) · [Índice](../README.md) · [Siguiente →](03-nucleo-el-reloj-de-los-cielos.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
