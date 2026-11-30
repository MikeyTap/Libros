[← Anterior](06-el-estado-y-sus-reflejos.md) · [Índice](README.md) · [Siguiente →](08-separar-una-voz-de-la-multitud.md)

# Capítulo 7. Los cinco puestos de escucha

La sala de mandos de Heliópolis tenía cinco sillas. Teseo las contó, miró a la doctora y volvió a contarlas.

—Cinco puestos —dijo—, pero una sola antena y un solo receptor.

—Y una sola persona, que además sostiene la antena con una mano. Siéntese donde se siente, el programa debe hacer por ella todo lo que sus dos manos no pueden.

—¿Qué puestos son?

—Estos.

- **Automático.** Vigila una lista de satélites, espera, sintoniza, graba y cierra el expediente.
- **Escucha libre.** Cualquier frecuencia, con todos los mandos a la vista. También sirve de analizador de audio con el micrófono.
- **Imágenes.** Televisión de barrido lento, SSTV.
- **Meteor.** Fotografías de la Tierra desde los satélites Meteor-M.
- **Repetidores.** Voz en FM a través de satélites.

## Escena 1: La coreografía común

—Antes de mirar cada silla, busca lo que comparten —pidió la doctora.

Teseo leyó las pantallas y dibujó el patrón.

```text
ENCENDER                      APAGAR
1. pedir el dongle            1. dejar de producir
2. abrirlo y comprobar        2. cerrar archivos
3. configurar el muestreo     3. cerrar el dongle
4. sintonizar y dar ganancia  4. soltar el altavoz
5. crear el demodulador       5. olvidar referencias
6. crear la salida de audio
7. arrancar el flujo
```

—El apagado recorre el encendido casi al revés —observó.

—¿Por qué?

—Porque cada pieza depende de las anteriores. Si cierro el dongle mientras alguien todavía le pide muestras, ese alguien se queda con una referencia a algo muerto. Si cierro el archivo antes de parar a quien escribe en él, intentará escribir en un archivo cerrado.

> **Axioma del arquitecto.** Quien enciende en un orden debe saber apagar en el inverso, y debe hacerlo también cuando la pantalla desaparece sin avisar.

### `DisposableEffect`: la red de seguridad

En el capítulo 6 viste los efectos de Compose. `DisposableEffect` tiene una cláusula, `onDispose`, que se ejecuta cuando el componente abandona la composición. Los puestos la usan para cerrar el dongle y lo que cada uno tenga abierto aunque el usuario no haya pulsado «Detener».

Sin esa red, cambiar de pantalla en el momento equivocado dejaría un receptor abierto, sin nadie que lo gobierne.

## Escena 2: Las reglas del piloto, escritas como números

—El puesto automático es el más grande del proyecto —dijo Teseo—. Más de mil cuatrocientas líneas. ¿Por dónde se empieza?

—Por las constantes. Un autor prudente pone arriba las decisiones que un lector querrá discutir.

```kotlin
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
```

Y más abajo, las dos del disco:

```kotlin
private const val MIN_FREE_TO_START_BYTES =
  300L * 1024 * 1024
```

```kotlin
private const val MIN_FREE_TO_CONTINUE_BYTES =
  150L * 1024 * 1024
```

Las constantes dicen esto:

- El dongle entrega 960 000 muestras complejas por segundo. Dividido entre 20 da 48 000, la frecuencia del audio. Una división entera evita remuestreos fraccionarios.
- El oscilador local se aparta 192 kHz de la señal. Es la solución al pico del centro que estudiaste en el capítulo 1.
- Solo se consideran pasos que lleguen a 35° de elevación.
- La recepción automática empieza a los 3° y termina a los 0°.
- No se empieza a grabar con menos de 300 MiB libres, y se deja de grabar por debajo de 150 MiB.

### Dos umbrales distintos para encender y apagar

—¿Por qué empezar a 3° y no terminar también a 3°? —preguntó la doctora.

Teseo imaginó un satélite justo en el límite, con una predicción que oscila una décima arriba y abajo.

—Con un solo umbral, el receptor podría encenderse y apagarse varias veces seguidas. Con dos, una vez encendido, la elevación tiene que bajar tres grados enteros para apagarlo.

—Eso se llama **histéresis**. La usa un termostato, y la usa el silenciador de una radio. Aquí además el sentido físico es bueno: al empezar, esperas a que haya alguna posibilidad de oír; al terminar, aprovechas hasta el último segundo sobre el horizonte.

## Escena 3: El enigma del comentario que mira al revés

La doctora tapó con la mano la mitad de la pantalla.

—Lee solo el comentario de `AUTO_LO_OFFSET_HZ`. ¿Dónde está sintonizado el dongle?

—Dice que **por debajo** de la señal deseada: *BELOW*.

Ella destapó la otra mitad, unas cientos de líneas más abajo.

```kotlin
val tuned = dev.setCenterFrequency(
  (signal.freqMHz * 1_000_000)
    .toLong() + AUTO_LO_OFFSET_HZ.toLong()
)
```

Teseo se quedó inmóvil.

—La frecuencia pedida es la de la señal **más** 192 000. El dongle queda **por encima**. El comentario y el código se contradicen.

—Tienes dos testigos que declaran cosas opuestas. ¿A cuál crees?

—Al código, porque es lo que se ejecuta.

—Cuidado. El código dice qué ocurre, no si lo que ocurre es correcto. Podría ser el código el equivocado. Busca un tercer testigo que no dependa de ninguno de los dos.

### El tercer testigo: la aritmética

Teseo razonó despacio. En banda base, una señal aparece a la frecuencia que resulta de restar el centro del dongle.

```text
f_señal   = f
f_centro  = f + 192 000
en banda base:
f_señal − f_centro = −192 000 Hz
```

—La señal queda 192 kHz **por debajo del centro**. Para llevarla a cero, el demodulador tiene que sintonizar −192 000. ¿Qué suma la función que calcula la sintonía?

```kotlin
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
```

—Termina en `- AUTO_LO_OFFSET_HZ`. El signo concuerda con el dongle sintonizado arriba. El código es coherente consigo mismo en los dos lugares, y el comentario es el que está mal.

—Hay además un cuarto indicio. La cascada dibuja la marca del canal en la posición `0,5 − 192000 / 960000`, es decir, en 0,3: a la izquierda del centro, que es el lado de las frecuencias bajas.

—Tres contra uno —dijo Teseo—. Pero el programa funciona. ¿Importa un comentario?

—Importa el día en que alguien «arregle» el código para que obedezca al comentario. Cambiará un `+` por un `−`, la señal aparecerá a 384 kHz de donde el demodulador la busca, y no se oirá nada.

> **Nota del arquitecto.** Este comentario sigue así en el código publicado y en el Códice. La corrección es una sola palabra: *BELOW* por *ABOVE*. Un comentario falso es peor que ninguno, porque se le cree.

## Escena 4: La suma de la sintonía

—Mira otra vez esa suma —dijo la doctora—. Cada término es un error del mundo real.

```text
sintonía = Doppler
         + tono del canal
         + corrección manual
         + ppm × frecuencia en MHz
         − 192 000
```

- **Doppler:** el satélite se mueve (capítulo 5). Solo se suma si la corrección está activada.
- **Tono del canal:** en CW sin perfil de radio, el canal se coloca un tono por debajo de la portadora, para que esta suene como un pitido audible.
- **Corrección manual:** lo que el satélite real se aparta de su frecuencia publicada.
- **ppm:** el error del cristal del dongle.
- **−192 000:** la distancia al oscilador local.

```kotlin
/**
 * With a radio profile the channel is centred on the
 * signal itself; otherwise it sits a CW pitch below it.
 */
fun channelPitchHz(s: SpecialSignal): Double = if (
  selected.profileFor(s) != null
) 0.0 else s.profile.bfoOffsetHz
```

```kotlin
fun liveDopplerRate(): Double =
  if (dopplerOn) dopplerRef.get()?.rateHzPerSec
  ?: 0.0 else 0.0
```

### Partes por millón

—¿Por qué se multiplica `sdrPpm` por la frecuencia en megahercios y no en hercios? —preguntó Teseo—. Las unidades no cuadran.

—Cuadran. Una parte por millón de un megahercio es exactamente un hercio.

```text
ppm = 10⁻⁶
1 ppm × 437 MHz = 437 Hz
1,5 ppm × 437 MHz = 655,5 Hz
```

—Los dos millones se cancelan y la multiplicación sale directa.

—Y observa el tamaño: 655 Hz es casi todo el ancho de un filtro de telegrafía, y muchísimo más que el filtro estrecho de 28 Hz que estudiarás en el capítulo 9. Un cristal «casi perfecto» basta para perder la señal.

### Quién puede llamar a quién

```kotlin
/**
 * Main thread only (the orbit propagator is not thread
 * safe); other threads read [dopplerRef].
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
```

El comentario fija una regla: *solo el hilo principal*, porque el propagador orbital no soporta el uso simultáneo desde varios hilos. Los demás hilos no calculan nada; leen el último resultado en `dopplerRef`, una **referencia atómica**.

—Una referencia atómica garantiza que quien lee ve un objeto entero —dijo la doctora—: el anterior o el nuevo, nunca medio de cada uno. Como `DopplerAim` contiene el desplazamiento y su pendiente, es importante que viajen juntos.

La función también **memoriza** el predictor. Construye una clave con el TLE y la posición, y solo crea un `DopplerPredictor` nuevo cuando la clave cambia. Es una caché de un solo elemento: suficiente cuando casi siempre se pide lo mismo.

### El reloj que se equivoca

—Fíjate en lo que resta al reloj del teléfono —dijo ella.

```kotlin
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
```

Desde Android 13 (API 33), el sistema ofrece un reloj sincronizado por la red. La diferencia con el reloj del teléfono es el error, y se descuenta antes de predecir el Doppler. El resultado se guarda 30 segundos en `clockRef` para no consultarlo diez veces por segundo.

En un teléfono anterior, o si la consulta falla, el valor es `null`: no «cero». El expediente del paso anota ese valor, y quien lo lea sabrá la diferencia entre «el reloj iba bien» y «no lo sé».

> **Axioma del arquitecto.** Cero es una medida. `null` es la ausencia de medida. No las confundas.

## Escena 5: Encender

—Ahora la función que lo pone todo en marcha. Es larga; léela entera una vez y después la desmontamos.

```kotlin
fun startSdr(byAuto: Boolean): Boolean {
  sdrError = null
  val signal = liveSignal()
  val dev = usbSdrManager.openRtlSdr()
  if (dev == null) {
    sdrError =
      "No se pudo abrir el SDR (¿dongle conectado " +
        "y permiso concedido?)"
    autoRetryAt = System.currentTimeMillis() + 30_000
    return false
  }
  if (!dev.open()) {
    sdrError =
      "El dispositivo no respondió como RTL2832U/R828D"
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
  val dataLike = signal.kind == SignalKind.TELEMETRY ||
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
        signal.profile.demod == com.hj8mec.radio.sensors
          .demod.DemodMode.CW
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
    // (FSK/GFSK/GMSK 2k4, 4k8, 9k6): running it on AFSK
    // or BPSK and reporting "0 packets" would say
    // something that was never tried.
    val sameFreqBaud = selected.signals.firstOrNull {
      it.kind == SignalKind.TELEMETRY &&
        kotlin.math.abs(
          it.freqMHz - signal.freqMHz
        ) < 0.002
    }?.fskDecoderBaud
    if (
      dataLike &&
        signal.profile.demod == com.hj8mec.radio.sensors
          .demod.DemodMode.NFM
    ) {
      // Music beacons share the telemetry signal's
      // rate; between tunes they send 9k6 when nothing
      // else is listed.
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

### Fallar con calma

Si el dongle no se abre, la función anota el error, fija `autoRetryAt` 30 segundos en el futuro y devuelve `false`.

—¿Qué ocurriría sin ese plazo? —preguntó la doctora.

—El piloto automático se evalúa cada vez que se actualiza el seguimiento, cada dos segundos. Intentaría abrir el dongle una y otra vez. Cada intento puede pedir permisos, escribir mensajes y gastar batería.

—Y si el PLL no confirma el enganche, no se aborta: se avisa. El aviso usa «puede». La recepción tal vez funcione, y negarla sería peor que intentarla.

### Señales de datos y señales de voz

La variable `dataLike` es verdadera para telemetría y música digital. De ella dependen dos ajustes:

- La **escala de desviación** de FM pasa de 10 000 a 24 000 Hz.
- El canal se pone en su anchura mayor.

El comentario original explica por qué, con una medición: con la escala de 10 kHz, el 11 % del ruido se recortaba, y las ráfagas quedaban ocultas en el audio crudo. Es una buena costumbre: no escribió «subo la escala», sino cuánto se perdía.

### Enigma: «cero paquetes»

—Un puesto muestra al final del paso: «0 paquetes». ¿Qué has aprendido? —preguntó la doctora.

—Que no llegó ningún paquete válido.

—¿Y si la señal usaba una modulación que el programa no sabe descifrar?

Teseo tardó un instante.

—Entonces el cero no significa nada. No es que no llegaran: es que nunca se buscaron.

```kotlin
// The packet decoder only runs where it can work
// (FSK/GFSK/GMSK 2k4, 4k8, 9k6): running it on AFSK or
// BPSK and reporting "0 packets" would say something
// that was never tried.
val sameFreqBaud = selected.signals.firstOrNull {
  it.kind == SignalKind.TELEMETRY &&
    kotlin.math.abs(it.freqMHz - signal.freqMHz) < 0.002
}?.fskDecoderBaud
if (
  dataLike &&
    signal.profile.demod == com.hj8mec.radio.sensors
      .demod.DemodMode.NFM
) {
  // Music beacons share the telemetry signal's rate;
  // between tunes they send 9k6 when nothing else is
  // listed.
  val rate = if (
    signal.kind == SignalKind.TELEMETRY
  ) signal.fskDecoderBaud else sameFreqBaud
    ?: signal.fskDecoderBaud ?: 9_600
  if (rate != null) enableFrameDecoder(
    rate, prefilterHz
  ) { handleFrame(it) }
```

El decodificador de paquetes solo se activa en las velocidades FSK, GFSK y GMSK que sabe tratar. En los demás casos el expediente anota **para qué no había decodificador**, en el campo `noDecoderFor`, que verás en `openRecorder`.

Es la primera Ley de la Escucha vista desde el otro lado. No afirmar que se recibió lo no comprobado; tampoco insinuar que se comprobó lo que nunca se intentó.

### Dos mensajes en una portadora

Algunos satélites del catálogo envían telegrafía y telemetría de 9600 baudios en la misma portadora. Para ellos, aunque el modo elegido sea CW, se conecta también el decodificador de paquetes. Un solo canal alimenta a dos lectores.

### El último paso

Solo al final se crea el motor de tres hilos del capítulo 4:

- `audioEnabled = { audioOn }` es una **función**, no un valor. El hilo de audio la consulta en cada bloque, así que el botón de silencio tiene efecto sin reiniciar nada.
- `onBlock` entrega cada bloque a `handleBlock`.
- `PassAnalyzer.receiverBusy = true` avisa al analizador de segundo plano de que no compita por el procesador mientras se recibe.

## Escena 6: El hilo que trabaja

—`handleBlock` se ejecuta en el hilo de procesamiento, muchas veces por segundo —dijo la doctora—. ¿Qué no debe hacer?

—Tardar.

```kotlin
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
    ] = com.hj8mec.radio.sensors.RfScopeEngine.spectrum(
      bytes, fftSize = 1024, maxFrames = 16
    )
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
      adcAcc[0] = 0.0; adcAcc[1] = 0.0; adcAcc[2] = 0.0;
      adcAcc[3] = tNow.toDouble()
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
        "Espacio casi agotado: grabación del paso " +
          "detenida (se conserva lo grabado)."
      recordPass = false
    }
  }
}
```

### Limitar el ritmo

La cascada no necesita un espectro por bloque. La función calcula uno como máximo cada 100 ms. Para recordar la hora del último usa `lastSpecMs[0]`: un **arreglo de un solo elemento**.

—Una forma rara de guardar un número.

—Es una caja mutable. El arreglo se crea una vez con `remember`, y su contenido cambia sin que Compose se entere. Eso es justo lo que se busca: un dato interno del hilo de procesamiento que no debe provocar ningún redibujado. `signalDb`, en cambio, sí es estado de Compose, porque la pantalla lo muestra.

El mismo truco aparece en `specRef`: el hilo de procesamiento deja ahí el último espectro, y un efecto de la interfaz lo recoge y lo pinta cada 100 ms.

### La salud del convertidor

Cada byte del dongle va de 0 a 255. Si muchos valen exactamente 0 o 255, el convertidor está **saturado**: la señal no cabe.

La función mide dos cosas durante un segundo:

```text
recorte (%) = 100 × bytes en 0 o 255 / bytes
RMS         = √( Σ (v − 127,5)² / bytes )
RMS (dBFS)  = 20 × log10( RMS / 127,5 )
```

- 127,5 es el centro de la escala de 0 a 255.
- **RMS** significa raíz de la media de los cuadrados. Es la amplitud eficaz.
- **dBFS** son decibelios respecto al fondo de escala. Cero es el máximo; los valores normales son negativos.

—Un ejemplo. Si la amplitud eficaz es 12,75, una décima del máximo:

```text
20 × log10(0,1) = −20 dBFS
```

Al sumar `1e-9` antes del logaritmo se evita el logaritmo de cero.

Cuando el recorte llega al 0,5 %, la pantalla advierte. La razón está en el comentario: un frente saturado fabrica **productos de intermodulación**, señales que no existen en el aire y que pueden caer dentro de tu canal.

### Qué se guarda en cada bloque

Si hay un expediente abierto:

1. Se anota la hora de llegada del bloque, para fechar las muestras.
2. Se cuentan las muestras, las saturadas y los bloques perdidos.
3. Se escriben el audio crudo, el audio limpio, la banda base y, si se pidió, el I/Q.
4. Una vez por segundo se añade un punto a la **línea de tiempo**: elevación, azimut, distancia, Doppler calculado y aplicado, nivel, ganancia, bloques perdidos y el estado del seguidor de CW.
5. Si queda poco espacio, se detiene la grabación y se dice.

Observa la pareja `dopplerHz` y `appliedDopplerHz`. El primero es lo que la física predice; el segundo, lo que de verdad se aplicó, y es `null` si la corrección estaba apagada. Quien analice el paso meses después no tendrá que adivinarlo.

> **Nota del arquitecto.** El campo `cwCarrierHz` suma 700 al desplazamiento que informa el seguidor. Esos 700 Hz son el tono de escucha de CW que usa la aplicación. El número aparece escrito a mano; una constante con nombre evitaría que un día se cambie en un sitio y no en otro.

### El paquete que pasó la prueba

```kotlin
/** DSP thread: a 9k6 packet passed its CRC. */
fun handleFrame(frame: ByteArray) {
  val text = com.hj8mec.radio.sensors.demod
    .Gmsk9k6Decoder.describe(frame)
  // A packet counts only when the CRC is right AND the
  // content makes sense (a 16-bit CRC can pass by
  // chance).
  val coherent = com.hj8mec.radio.sensors.demod
    .Gmsk9k6Decoder.isCoherent(frame)
  val hex = frame.joinToString("") { "%02x".format(it) }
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
```

Cada trama que llega aquí ya superó su **CRC** de 16 bits.

—¿No basta con eso?

—Calcula. Si metes ruido en una prueba de 16 bits, ¿con qué frecuencia la supera por azar?

```text
valores posibles de 16 bits: 2^16 = 65 536
probabilidad por candidata:  1 / 65 536
```

—Parece pequeña. Pero el decodificador propone candidatas sin parar, también cuando solo oye ruido. Después de muchas, alguna acierta.

Por eso hay una segunda pregunta: `isCoherent`, ¿el contenido tiene sentido? Solo las tramas coherentes suman en el contador y aparecen en pantalla. Pero **todas** se escriben en el archivo, marcadas con su veredicto. La pantalla es exigente; el archivo es completo.

Ahí están la primera y la tercera Ley en diez líneas.

## Escena 7: Abrir y cerrar el expediente

—Un paso dura unos minutos y no se repite —dijo la doctora—. El expediente debe capturar el contexto, porque mañana nadie lo recordará.

```kotlin
fun openRecorder() {
  if (pass != null) return
  val root = autoAudioDir(context).apply { mkdirs() }
  if (root.usableSpace < MIN_FREE_TO_START_BYTES) {
    sdrError =
      "Poco espacio libre (" +
        "${root.usableSpace / 1_048_576} MB): no se " +
        "grabará el paso. Libera espacio."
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
      PassSignalInfo(it.kind.name, it.format, it.detail)
    },
    captured = PassSignalInfo(
      sig.kind.name, sig.format, sig.detail
    ),
    // The 6k/8k/12k chips are the channel width only in
    // FM and AM (in CW they select the listening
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
    callsign = callsign.ifBlank { "N0CALL" }, antenna =
      antennaText.ifBlank { sig.antenna },
    // Privacy: only the four-character grid square goes
    // into the pass files.
    locator = fix?.let {
      PassFormat.coarseLocator(it.latDeg, it.lonDeg)
    },
    tleName = tle?.name, tleLine1 =
      tle?.line1, tleLine2 = tle?.line2,
    appVersion = appVersionName(context),
    sdrSampleRateHz = AUTO_SDR_RATE, audioRateHz =
      AUTO_AUDIO_RATE, iqRecorded = recordIq,
    channelBandwidthHz = demod?.channelCutoffHz ?: 0.0,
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

### Lo que merece atención

- La función empieza con `if (pass != null) return`. Llamarla dos veces no crea dos expedientes. A eso se le llama ser **idempotente**.
- El nombre de la carpeta combina una marca de tiempo en UTC, el identificador del satélite y el tipo de señal. Antes se eliminan del identificador todos los caracteres que no sean letras, cifras o guiones: un nombre de archivo no es lugar para sorpresas.
- Se copian las dos líneas del TLE usado. Los elementos orbitales cambian a diario; sin la copia, nadie podría reconstruir la predicción.
- La posición se reduce a un localizador de **cuatro** caracteres. Una cuadrícula así cubre del orden de cien o doscientos kilómetros de lado. Es la segunda Ley: no revelar del operador más de lo necesario.
- Si no hay indicativo, se escribe `N0CALL`, el marcador convencional para «ninguno».
- La carpeta se crea dentro de `runCatching`. Si falla, el usuario recibe un mensaje y la recepción continúa.

### Enigma: ¿cuánto dura el margen?

—La aplicación exige 300 MiB libres para empezar a grabar —dijo la doctora—. ¿Cuántos minutos de paso caben en ese mínimo, con el I/Q crudo activado?

Teseo sumó los caudales.

```text
I/Q crudo: 960 000 × 2 bytes = 1 920 000 B/s
audio crudo:   48 000 × 2    =    96 000 B/s
audio limpio:  48 000 × 2    =    96 000 B/s
banda base:    48 000 × 4    =   192 000 B/s
total                        = 2 304 000 B/s
```

—La banda base ocupa cuatro bytes por muestra porque guarda I y Q, de 16 bits cada una.

```text
300 MiB = 314 572 800 B
150 MiB = 157 286 400 B
margen utilizable = 157 286 400 B
157 286 400 / 2 304 000 ≈ 68 s
```

Teseo miró el resultado dos veces.

—Si se empieza justo con el mínimo, la grabación se detiene al cabo de poco más de un minuto, porque la guarda de 150 MiB salta mucho antes de que termine el paso.

—¿Y un paso completo de diez minutos?

```text
2 304 000 × 600 s ≈ 1,38 GB
```

—El mínimo para empezar es optimista cuando se graba I/Q. Sin él, el caudal baja a 384 000 bytes por segundo y el mismo margen dura casi siete minutos.

—No es un defecto que pierda datos en silencio: al detenerse, lo dice, y conserva lo grabado. Pero una versión mejor calcularía el mínimo a partir del caudal real y de la duración prevista del paso, que la aplicación ya conoce.

> **Nota del arquitecto.** Es un cálculo hecho sobre el código, no una prueba en un teléfono con el disco casi lleno.

### Cerrar sin congelar

```kotlin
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
```

El cierre tiene dos velocidades:

1. **Inmediata**, en el hilo que llama: soltar la referencia, dejar de capturar y cerrar los flujos.
2. **Diferida**, en `Dispatchers.IO`: calcular las huellas de los archivos y escribir los metadatos.

—Primero `pass = null` —señaló Teseo—. A partir de ahí el hilo de procesamiento ya no encuentra expediente.

—¿Y si ya había tomado la referencia un instante antes?

—Entonces podría intentar escribir en un expediente que se está cerrando.

—Por eso los métodos de escritura de `PassSession` están marcados `@Synchronized` y empiezan preguntando si la sesión está cerrada. El que llega tarde no escribe nada. Lo verás en el capítulo 12.

```kotlin
/**
 * Writes the pass files and then, when it applies,
 * looks at the recorded I/Q again in the background.
 */
fun finishPass(
  s: PassSession,
  points: List<com.hj8mec.radio.logging.TimelinePoint>,
  end: Long
) {
  s.writeMetadata(points, end)
  if (
    com.hj8mec.radio.logging.PassAnalyzer.canAnalyze(
      s.info
    )
  ) com.hj8mec.radio.logging.PassAnalyzer.enqueue(s.dir)
}
```

```kotlin
fun refreshPasses() {
  scope.launch {
    passes = withContext(Dispatchers.IO) {
      PassStore.list(context)
    }
  }
}
```

### Apagar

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
```

El orden es el de la coreografía: parar el motor, avisar al analizador, cerrar el expediente, cerrar el dongle y soltar el altavoz.

—`engine.stop()` espera a que los hilos terminen —dijo Teseo—. ¿En qué hilo se espera?

—Quien llama es la interfaz.

—Entonces, en el peor caso, la pantalla quedaría detenida mientras espera. Cada espera tiene un tope de 1,5 segundos y hay tres.

—En condiciones normales los hilos terminan enseguida. No hemos medido el caso malo. Anótalo como observación, no como avería.

### Cambiar de satélite o de señal

```kotlin
fun select(
  sat: SpecialSatellite, kind: SignalKind? = filter
) {
  if (isRunning) return
  selected = sat
  val idx = if (kind != null) sat.signals.indexOfFirst {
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
```

```kotlin
/**
 * Pick another signal of the same satellite; if the SDR
 * is running it is retuned by restarting it.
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
```

`select` se niega a actuar mientras se recibe. `chooseSignal`, que cambia entre las señales de un mismo satélite, sí puede: apaga y vuelve a encender. Cada señal recupera **su propia** corrección de frecuencia guardada, porque dos transmisores del mismo satélite no tienen por qué errar igual.

## Escena 8: El piloto automático

—Llegamos al piloto —dijo la doctora—. ¿Cuántas líneas crees que necesita?

Teseo esperaba una máquina de estados complicada. Encontró un efecto corto.

```kotlin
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
      .filter { it.second >= AUTO_START_ELEVATION_DEG }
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
```

(La línea que cierra el bloque se ha omitido; el archivo completo está en el Códice.)

El efecto usa como claves `tracks` y `autoMode`. Como `tracks` cambia cada dos segundos, la decisión se revisa a ese ritmo, sin ningún temporizador propio.

### Elegir

La selección es una **tubería** de filtros:

1. El satélite tiene número de catálogo y una señal del tipo elegido.
2. Si se pidieron solo satélites activos, su estado es reciente o mejor.
3. Está en medio de un paso que llega a 35° o más.
4. Su elevación actual es de 3° o más.
5. Entre los que quedan, el más alto, con `maxByOrNull`.

—¿Por qué el más alto?

—Un satélite alto está más cerca y su señal atraviesa menos obstáculos.

—Es una buena regla sencilla. No es la única posible: podrías preferir el que lleva el mejor transmisor, o el que menos veces has escuchado.

```kotlin
/**
 * The pass of [noradId] in progress right now, if it is
 * one that reaches the minimum peak elevation.
 */
fun goodPassNow(noradId: Int?): PassWindow? {
  if (noradId == null) return null
  val now = System.currentTimeMillis()
  return plan[noradId]?.firstOrNull {
    it.maxElevationDeg >= MIN_PASS_ELEVATION_DEG &&
      now >= it.aos.time && now <= it.los.time
  }
}
```

### La mano del usuario

Observa `autoStarted`. El piloto solo apaga lo que **él** encendió. Si el usuario inició la recepción a mano, el automatismo no la interrumpe aunque el satélite se ponga.

> **Axioma del arquitecto.** Un automatismo no debe deshacer lo que una persona hizo a propósito.

### Los demás relojes de la pantalla

Además del piloto, varios efectos mantienen la pantalla viva:

- **Elementos orbitales.** Primero la caché, para tener radar sin Internet; después la descarga. Se repite cada 6 horas, o cada minuto si no hay red.
- **Posiciones.** Cada 2 segundos.
- **Plan de pasos.** Cada 10 minutos, solo los que alcanzan 35°.
- **Próximo ascenso.** Cada 15 segundos, a partir del plan, sin recalcular órbitas.
- **Doppler.** Cada 100 ms mientras se recibe.

```kotlin
// Follow the Doppler shift (and any manual fine tune)
// while receiving.
LaunchedEffect(isRunning) {
  while (isRunning) {
    updateDoppler()
    demod?.setTuneOffset(
      liveTuneOffset(), liveDopplerRate()
    )
    // A stationary ground carrier drifts through the
    // corrected channel at -dD/dt; tell the CW tracker.
    demod?.stationarySlopeHzS = -liveDopplerRate()
```

(El bloque continúa con una pausa de 100 ms; está completo en el Códice.)

La última línea del tramo es un regalo del capítulo 9. Si el programa compensa el Doppler del satélite, una portadora **quieta en tierra** parece moverse dentro del canal, a la pendiente contraria. El seguidor de telegrafía recibe ese dato y puede desconfiar de lo que se mueve así.

—Para reconocer al impostor —dijo Teseo—, basta saber cómo se vería alguien que no se mueve.

> **Nota del arquitecto.** La lógica de cargar elementos, seguir satélites y planificar pasos se parece mucho a la de `TrackerViewModel` (capítulo 6). Está escrita dos veces. Un refactor natural la llevaría a una clase compartida por ambas pantallas.

### La posición recordada

La pantalla guarda la última posición en las preferencias **privadas** de la aplicación, con toda su precisión, para predecir pasos antes de que el GPS responda. No sale del teléfono: en los archivos del paso solo aparecen cuatro caracteres.

Para decidir cuándo recalcular no compara posiciones exactas, sino `round(lat × 50)`: celdas de 0,02 grados, unos dos kilómetros. El temblor normal del GPS no vuelve a disparar todos los cálculos.

## Escena 9: Decir la verdad en pantalla

—Un puesto automático tiene un peligro propio —dijo la doctora—. Como lo hace todo solo, el usuario cree lo que muestra. Cada texto es una afirmación.

La línea que acompaña a la cascada es un buen ejemplo.

```kotlin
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
```

Mira lo que dice cuando algo sobresale 7 dB o más en el canal: «puede ser el satélite o una interferencia». No dice «señal del satélite detectada». Y cuando no sobresale nada, añade que una señal muy débil podría no verse.

### El truco del redibujado

La línea es un componente propio por una razón de rendimiento. Lee `state.version`, que cambia con cada fila de la cascada. Compose redibuja el ámbito que leyó el estado cambiado. Aislada, solo se redibuja ella; escrita dentro de la pantalla, arrastraría consigo mucho más, diez veces por segundo.

### Otros textos con la misma conducta

- Con cero paquetes durante la recepción, la pantalla explica: «Un 0 aquí no demuestra que no haya señal», porque al cerrar el paso se analiza otra vez el I/Q grabado.
- El estado de CW distingue entre **enganchado**, **asistido** (la frecuencia viene de un modelo), **buscando** y **candidata débil**, que «puede ser el satélite o una portadora de tierra».
- Los botones «Oí CW», «Oí datos» y «Oí música» añaden una **marca** al expediente. Es el testimonio del oído humano, guardado aparte de lo que el programa verificó.

—Eso último es sutil —dijo Teseo—. No mezcla la observación de la persona con la prueba de la máquina.

—Y ninguna borra a la otra.

### Los mandos

El resto de la interfaz ofrece corrección manual en pasos de 100 y 1000 Hz, guardarla para la próxima vez, aprenderla del seguidor de CW, ajustar el error del cristal entre −5 y 5 ppm, la ganancia, el silenciador, el indicativo (en mayúsculas y con 12 caracteres como máximo), la antena y la grabación del I/Q crudo. Las funciones de dibujo están completas en el Códice.

## Escena 10: Escucha libre

La segunda silla era la del explorador.

—Aquí no hay satélite elegido de antemano —dijo la doctora—. Escribes una frecuencia y escuchas. O dejas el dongle en el cajón y analizas con el micrófono el audio de otra radio.

Una enumeración privada distingue las dos fuentes.

```kotlin
private enum class RfSource { MIC, USB_SDR }
```
```kotlin
private const val SDR_SAMPLE_RATE = 1_024_000
```

El comentario del archivo justifica la tasa de 1 024 000: toda la cadena corre en Kotlin sobre el procesador del teléfono, y un corte de audio molesta más que una ventana algo más estrecha.

### El micrófono

```kotlin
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
```

```kotlin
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
```

`playOrStop` es un interruptor con tres casos: si el archivo pedido ya suena, se detiene; si suena otro, se libera primero; si no suena ninguno, se crea el reproductor. `mediaPlayer?.release()` es importante: un reproductor sin liberar retiene recursos del sistema.

El micrófono solo se usa si hay permiso **y** la pantalla está activa o grabando:

```kotlin
val micInUse = micGranted && (active || isRecording)
LaunchedEffect(micInUse) {
  if (micInUse) {
    engine.spectra().collect { spectrum ->
      waterfallState.pushSpectrum(spectrum)
```

Un micrófono abierto en una pantalla que nadie mira sería un gasto de batería y una falta de respeto.

### El receptor

```kotlin
fun startSdr() {
  sdrError = null
  val dev = usbSdrManager.openRtlSdr()
  if (dev == null) {
    sdrError =
      "No se pudo abrir el dispositivo (¿permiso " +
        "concedido?)"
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
        "El sintonizador no engancha en esa frecuencia"
    else -> null
  }
  sdrDevice = dev
  analogDemod = AnalogDemodulator(
    sampleRateHz = SDR_SAMPLE_RATE, audioRateHz = 32_000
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
```kotlin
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
```

Aquí la ganancia, el modo, el ancho, el silenciador y el desplazamiento son mandos del usuario. Cada uno tiene un `LaunchedEffect` propio que lo traslada al demodulador cuando cambia:

```kotlin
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
```

—Es el patrón «estado a mundo exterior» —dijo Teseo—. La interfaz cambia un valor; el efecto lo copia al objeto que no sabe nada de Compose.

### Grabar y anotar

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
    sdrIqFile = RandomAccessFile(File(dir, name), "rw")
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
```
```kotlin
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
```

Hay dos grabaciones distintas. El archivo `.cu8` guarda el I/Q tal como sale del dongle y permite volver a demodular. El `.wav` guarda el audio ya demodulado. Cada inicio y cada final se apuntan en el **registro de sesión**, que une la hora, la frecuencia y el modo con el nombre del archivo.

—Los nombres aquí usan la hora local —observó Teseo—. Los expedientes del puesto automático usan UTC.

—Buena vista. Dos convenios en un mismo programa invitan a errores al cruzar archivos. Unificar en UTC sería lo prudente.

### Pedir una segunda opinión

```kotlin
fun analyzeWithAi(file: File, isAudio: Boolean) {
  if (!aiEnabled || geminiApiKey.isBlank()) return
  aiAnalyzing = file.name
  coroutineScope.launch {
    val client = GeminiClient(geminiApiKey)
    val prompt = if (isAudio)
      "Eres un asistente de análisis de señales " +
        "de radio de satélites de aficionados. " +
        "Transcribe y describe lo que se escucha en " +
        "este audio grabado desde un SDR, " +
        "incluyendo voz débil bajo el ruido si es " +
        "posible distinguirla. Responde en español, " +
        "de forma breve y técnica."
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
```

Si el usuario guardó una clave propia de la API de Gemini y activó la función, puede enviar una grabación o una captura a ese servicio externo para que la describa.

—Detente en la palabra *enviar* —dijo la doctora—. En ese momento el archivo sale del teléfono.

—Solo cuando el usuario pulsa el botón de ese archivo.

—Así debe ser. Y la respuesta de un modelo de lenguaje es una **opinión**, no una verificación. La pantalla la muestra aparte. Nunca cuenta como paquete recibido. En el capítulo 12 verás la clave y el cliente.

## Escena 11: El enigma del hilo olvidado

La doctora abrió el motor de recepción del capítulo 4 y señaló una frase de su comentario.

> *Previously all of this ran on the UI thread, so a recomposition or a disk write stalled the USB read and the dongle's FIFO overflowed.*

—«Antes todo esto corría en el hilo de la interfaz» —tradujo—. Ahora lee cómo recibe muestras la escucha libre.

```kotlin
LaunchedEffect(isSdrRunning, sdrDevice) {
  val dev = sdrDevice
  if (isSdrRunning && dev != null) {
    var lastSpectrumAt = 0L
    dev.samples(chunkSize = 32768).collect { bytes ->
```

Teseo siguió leyendo el cuerpo: escribir el I/Q en disco, demodular, enviar el audio al altavoz, grabar el WAV, calcular el espectro.

—Todo está dentro del `collect`, y el `collect` está dentro de un `LaunchedEffect`.

—¿En qué hilo corre un `LaunchedEffect`?

—En el despachador de Compose, que es el hilo principal, salvo que se pida otro. No veo ningún `withContext` ni `flowOn`.

—Entonces examina la función `samples`.

```kotlin
/**
 * Raw interleaved unsigned 8-bit I/Q samples, straight
 * off the bulk endpoint.
 */
fun samples(chunkSize: Int = 32768): Flow<ByteArray> =
  kotlinx.coroutines.flow.callbackFlow {
  // Dedicated reader thread with queued transfers; the
  // UI collector can be slow without starving the
  // dongle (oldest blocks are dropped instead of
  // back-pressuring USB).
  val active =
    java.util.concurrent.atomic.AtomicBoolean(true)
  val reader = Thread({
    runCatching {
      streamBlocks(
        chunkSize, running = { active.get() }
      ) { trySend(it) }
    }
    close()
  }, "sdr-usb-flow")
  reader.priority = Thread.MAX_PRIORITY
  reader.start()
  awaitClose {
    active.set(false)
    runCatching { reader.join(1500) }
  }
}.buffer(
  64,
  kotlinx.coroutines.channels.BufferOverflow.DROP_OLDEST
)
```

### Lo que se arregló y lo que no

Teseo separó las piezas con cuidado.

- La **lectura del USB** tiene un hilo propio de máxima prioridad. El dongle no espera a la interfaz.
- Entre el lector y el consumidor hay un búfer de 64 bloques con la política `DROP_OLDEST`: si el consumidor se retrasa, se descarta lo más viejo.
- El **consumidor**, es decir, la demodulación, el disco y el audio, sigue en el hilo principal. Además, el código del motor advierte que escribir en `AudioTrack` **bloquea**.

—¿Quién usa el motor de tres hilos?

—El puesto automático. La escucha libre, las imágenes y los repetidores usan `samples`. El puesto Meteor, que verás pronto, tiene su propia pareja de hilos.

—¿Consecuencia?

—Posible: una interfaz que se atasca, y bloques descartados cuando el hilo principal no da abasto. Y esos descartes no se cuentan en ningún contador visible, de modo que un hueco en la grabación no dejaría rastro.

—Has dicho «posible». Bien. Esto se deduce del código. No hemos medido en un teléfono cuántos bloques se pierden en estas tres pantallas. Un teléfono rápido, con tramos de 32 768 bytes cada 16 ms, quizá lo soporte casi siempre.

```text
32 768 bytes / 2 = 16 384 muestras complejas
16 384 / 1 024 000 = 0,016 s por bloque
64 bloques de búfer ≈ 1,0 s de margen
```

—La mejora es clara —dijo Teseo—: que todos los puestos usen el mismo motor.

—Primero hay que medir, y añadir un contador de descartes a `samples`. Después, unificar y comprobar que nada cambia salvo los huecos.

> **Axioma del arquitecto.** Cuando corrijas un defecto de arquitectura, busca todos los lugares que la usan. Un arreglo en una sola habitación deja la humedad en las demás.

### Una duda sobre el cierre

Hay un detalle relacionado, que dejamos como pregunta abierta. En estas pantallas, `stopSdr` cierra el dongle antes de que Compose cancele el efecto que recoge muestras. Por tanto, el hilo lector puede estar usando todavía la conexión cuando esta se cierra. La lectura va envuelta en `runCatching`, pero eso no demuestra que el cierre sea limpio en todos los teléfonos. No lo hemos reproducido.

## Escena 12: El puesto de las imágenes

La tercera silla tenía una pantalla ancha.

—La televisión de barrido lento envía una fotografía como sonido —explicó la doctora—. Cada tono representa un brillo. Aquí estudiaremos solo el puesto; el descifrado tiene capítulo propio, el 11.

### Un demodulador sin maquillaje

```kotlin
analogDemod = AnalogDemodulator(
  sampleRateHz = SSTV_SDR_SAMPLE_RATE,
  audioRateHz = SSTV_AUDIO_RATE
).apply {
  setMode(DemodMode.NFM)
  setBandwidth(ChannelBandwidth.WIDE)
  // Tone-frequency decoding needs the raw discriminator
  // output, not voice shaping.
  audio.bandPassEnabled = false
  audio.agcEnabled = false
  audio.notchEnabled = false
  audio.noiseReductionStrength = 0f
```

Se apagan el filtro de voz, el control automático de ganancia, el filtro de muesca y la reducción de ruido.

—¿Por qué? Todos mejoran el sonido.

—Lo mejoran para el oído. El decodificador no tiene oídos: **mide frecuencias**. Un filtro que recorta, una ganancia que varía o un reductor que borra detalles cambian justo lo que él mide.

### Pintar sin ahogarse

```kotlin
val pcm = demod.process(bytes)
if (pcm.isEmpty()) return@collect
if (audioEnabled) audioPlayer?.write(pcm)
decoder.process(pcm, pcm.size)
val s = decoder.state
if (s is SstvDecoderState.Complete) {
  decoderState = s
```

El tramo termina dentro del caso normal. La lógica es:

1. Cuando la imagen está completa, se guarda como PNG y el decodificador se prepara para la siguiente.
2. Mientras está incompleta, la pantalla se actualiza como máximo cada 250 ms, porque reconstruir un mapa de bits de hasta 640 por 480 puntos en cada bloque sería trabajo perdido.

```kotlin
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
```

> **Nota del arquitecto.** La pantalla está preparada para mostrar una imagen que se forma. En el capítulo 11 descubrirás por qué, con una cabecera estándar, el decodificador actual no llega a empezar.

### ¿Y los satélites meteorológicos?

La primera versión metía en esta misma pantalla un modo para las imágenes digitales de los Meteor. La versión 2.1.0 lo sacó de aquí y le dio un puesto propio, el de la próxima escena. Este quedó dedicado a SSTV.

### Lo que las imágenes no hacen

Este puesto sintoniza **justo** en la frecuencia del satélite, sin apartar el oscilador. Lo mismo hacen la escucha libre y los repetidores. La técnica de los 192 kHz solo se aplica en el puesto automático. En la escucha libre, el usuario puede apartar el canal a mano con el deslizador, entre −450 y 450 kHz.

No hemos medido cuánto perjudica el pico central en estas pantallas. Es una mejora candidata, no un diagnóstico.

## Escena 13: El puesto de los Meteor

La cuarta silla era nueva. Tenía dos imágenes pegadas en el respaldo: un mapa con nubes y una antena en forma de V.

—Aquí llegan fotografías de la Tierra, en 137 MHz —dijo la doctora—. El descifrado se estudia en el capítulo 11. Aquí te interesa qué debe hacer el puesto. Primero: ¿qué satélites ofrece?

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

—Solo dos: N2-4, número 59051, y N2-3, número 57166.

—¿Y los demás de la familia?

—El comentario dice que la lista solo admite los que, al revisarla, constaban como emisores de LRPT. El N2-2 quedó fuera porque su transmisión dejó de funcionar.

—Fíjate en `CHECKED_ON`. Una lista de satélites activos es una noticia, no una ley de la naturaleza. Por eso lleva **fecha**, y la pantalla la enseña junto a un aviso: el operador cambia frecuencia y canales sin avisar.

> **Axioma del arquitecto.** Un dato que caduca debe decir cuándo se comprobó.

### Sintonizar a un lado

```kotlin
package com.hj8mec.radio.sensors.meteor

/** How the dongle is set up to receive LRPT. */
object MeteorTuning {
  const val SDR_RATE = 960_000

  /**
   * The channel after decimating by six: 2.2 samples
   * per symbol.
   */
  const val CHANNEL_RATE = 160_000

  /**
   * The dongle is tuned this far above the signal, so
   * its centre spike stays out of the channel.
   */
  const val LO_OFFSET_HZ = 200_000.0

  const val FILTER_CUTOFF_HZ = 70_000.0
  const val FILTER_TAPS = 63
}
```

El dongle muestrea a 960 000 y el canal se reduce a 160 000: se diezma por seis. El oscilador se pone 200 kHz **por encima** de la señal. Así el pico central del aparato queda lejos del canal, donde el filtro lo atenúa.

### Dos hilos propios

```kotlin
/**
 * Live Meteor-M reception. One thread only empties the
 * USB transfers; another one filters the channel,
 * records it and decodes it, so that nothing the screen
 * does can cost samples. [device] must already be open;
 * [stop] closes it.
 */
class MeteorCapture(
  private val device: RtlSdrDevice,
  private val frequencyHz: Long,
  private val gainTenthDb: Int,
  private val recordTo: File?
) {
  val receiver =
    LrptReceiver(MeteorTuning.CHANNEL_RATE.toDouble())

  private val filter = ChannelFilter(
    inputRateHz = MeteorTuning.SDR_RATE, outputRateHz =
      MeteorTuning.CHANNEL_RATE,
    cutoffHz = MeteorTuning
      .FILTER_CUTOFF_HZ, tuneOffsetHz =
        -MeteorTuning.LO_OFFSET_HZ,
    taps = MeteorTuning.FILTER_TAPS
  )

  @Volatile private var running = false
  private val queue =
    ArrayBlockingQueue<ByteArray>(QUEUE_BLOCKS)
  private val dropped = AtomicLong(0)
  private var usbThread: Thread? = null
  private var dspThread: Thread? = null
  @Volatile private var writer: BasebandWriter? = null

  /**
   * Blocks lost because the phone could not keep up.
   * Any of them leaves a gap in the picture.
   */
  val droppedBlocks: Long get() = dropped.get()

  @Volatile var recordedBytes = 0L
    private set

  /**
   * Why recording stopped while reception went on
   * (usually a full memory).
   */
  @Volatile var recordingError: String? = null
    private set

  /**
   * True once the dongle stops delivering samples on
   * its own (unplugged, USB error).
   */
  @Volatile var streamLost = false
    private set

  /**
   * Power in dB across the 160 kHz channel, lowest
   * frequency first. The signal is about 110 kHz wide.
   */
  @Volatile var spectrum = FloatArray(0)
    private set

  private val spectrumPower = DoubleArray(SPECTRUM_BINS)
  private var spectrumBlocks = 0

  fun start() {
    check(!running)
    device.setSampleRate(MeteorTuning.SDR_RATE)
    device.setCenterFrequency(
      frequencyHz + MeteorTuning.LO_OFFSET_HZ.toLong()
    )
    device.setAgcMode(false)
    device.setGain(true, gainTenthDb)
    writer = recordTo?.let { file ->
      try {
        BasebandWriter(file, MeteorTuning.CHANNEL_RATE)
      } catch (e: Exception) {
        recordingError =
          e.message ?: "no se pudo crear el archivo"
        null
      }
    }
    running = true

    usbThread = Thread({
      runCatching {
        device.streamBlocks(
          chunkSize = BLOCK_BYTES, running = { running }
        ) { block ->
          if (!queue.offer(block)) {
            queue.poll()
            dropped.incrementAndGet()
            queue.offer(block)
          }
        }
      }
      if (running) streamLost = true
    }, "meteor-usb").apply {
      priority = Thread.MAX_PRIORITY; start()
    }

    dspThread = Thread({
      while (running || queue.isNotEmpty()) {
        val block = try {
          queue.poll(200, TimeUnit.MILLISECONDS)
        } catch (_: InterruptedException) { null }
        if (block != null) handle(block) else if (
          !running
        ) break
      }
      receiver.finish()
      writer?.close()
      writer = null
    }, "meteor-dsp").apply {
      priority = Thread.NORM_PRIORITY + 1; start()
    }
  }

  private fun handle(bytes: ByteArray) {
    val block = filter.process(bytes)
    writer?.let { w ->
      try {
        w.write(block.i, block.q, block.length)
        recordedBytes = w.bytesWritten
      } catch (e: Exception) {
        recordingError =
          e.message ?: "error al escribir"
        w.close()
        writer = null
      }
    }
    receiver.process(block.i, block.q, block.length)
    updateSpectrum(block.i, block.q, block.length)
  }

  private fun updateSpectrum(
    i: DoubleArray, q: DoubleArray, length: Int
  ) {
    if (length < SPECTRUM_BINS) return
    val re = DoubleArray(SPECTRUM_BINS) {
      i[it] * (
        0.5 - 0.5 * cos(2 * PI * it / SPECTRUM_BINS)
      )
    }
    val im = DoubleArray(SPECTRUM_BINS) {
      q[it] * (
        0.5 - 0.5 * cos(2 * PI * it / SPECTRUM_BINS)
      )
    }
    FFT.transform(re, im)
    for (k in 0 until SPECTRUM_BINS) spectrumPower[k] +=
      re[k] * re[k] + im[k] * im[k]
    if (++spectrumBlocks < SPECTRUM_AVERAGE) return
    spectrum = FloatArray(SPECTRUM_BINS) {
      val k = (it + SPECTRUM_BINS / 2) % SPECTRUM_BINS
      (
        10 * log10(
          spectrumPower[k] / spectrumBlocks + 1e-12
        )
      ).toFloat()
    }
    spectrumPower.fill(0.0)
    spectrumBlocks = 0
  }

  /**
   * Where the signal should be relative to
   * [frequencyHz], from the orbit: [shiftHz] now,
   * changing by [rateHzPerSec]. What is left over
   * (dongle error) is corrected by the demodulator.
   */
  fun setDoppler(
    shiftHz: Double, rateHzPerSec: Double
  ) {
    filter.setTuneOffset(
      -MeteorTuning.LO_OFFSET_HZ + shiftHz, rateHzPerSec
    )
  }

  /**
   * Stops, finishes the recording and closes the
   * dongle. Safe to call twice.
   */
  fun stop() {
    if (!running) return
    running = false
    usbThread?.interrupt()
    runCatching { usbThread?.join(1500) }
    runCatching { dspThread?.join(6000) }
    usbThread = null
    dspThread = null
    device.close()
  }

  companion object {
    private const val BLOCK_BYTES = 32_768 // 17 ms
    // 4 s of margin
    private const val QUEUE_BLOCKS = 240
    private const val SPECTRUM_BINS = 256
    private const val SPECTRUM_AVERAGE = 24

    /** Size of a recording per minute. */
    const val BYTES_PER_MINUTE =
      MeteorTuning.CHANNEL_RATE * 4L * 60
  }
}
```

```kotlin
fun start() {
  check(!running)
  device.setSampleRate(MeteorTuning.SDR_RATE)
  device.setCenterFrequency(
    frequencyHz + MeteorTuning.LO_OFFSET_HZ.toLong()
  )
  device.setAgcMode(false)
  device.setGain(true, gainTenthDb)
  writer = recordTo?.let { file ->
    try {
      BasebandWriter(file, MeteorTuning.CHANNEL_RATE)
    } catch (e: Exception) {
      recordingError =
        e.message ?: "no se pudo crear el archivo"
      null
    }
  }
  running = true

  usbThread = Thread({
    runCatching {
      device.streamBlocks(
        chunkSize = BLOCK_BYTES, running = { running }
      ) { block ->
        if (!queue.offer(block)) {
          queue.poll()
          dropped.incrementAndGet()
          queue.offer(block)
        }
      }
    }
    if (running) streamLost = true
  }, "meteor-usb").apply {
    priority = Thread.MAX_PRIORITY; start()
  }

  dspThread = Thread({
    while (running || queue.isNotEmpty()) {
      val block = try {
        queue.poll(200, TimeUnit.MILLISECONDS)
      } catch (_: InterruptedException) { null }
      if (block != null) handle(block) else if (
        !running
      ) break
    }
    receiver.finish()
    writer?.close()
    writer = null
  }, "meteor-dsp").apply {
    priority = Thread.NORM_PRIORITY + 1; start()
  }
}
```

```kotlin
private fun handle(bytes: ByteArray) {
  val block = filter.process(bytes)
  writer?.let { w ->
    try {
      w.write(block.i, block.q, block.length)
      recordedBytes = w.bytesWritten
    } catch (e: Exception) {
      recordingError = e.message ?: "error al escribir"
      w.close()
      writer = null
    }
  }
  receiver.process(block.i, block.q, block.length)
  updateSpectrum(block.i, block.q, block.length)
}
```

—Es el reparto que echábamos en falta —dijo Teseo—. Un hilo solo vacía el USB. Otro filtra, graba y decodifica. La interfaz solo mira.

—¿Qué pasa si el segundo no da abasto?

—La cola tiene un tope: 240 bloques, unos 4 segundos. Si se llena, se tira el más viejo, y el contador `droppedBlocks` **lo anota**. La pantalla lo dice.

—Compáralo con la escena 11. Allí un hueco no dejaba rastro. Aquí lo deja.

Observa también dos fallos que no detienen todo. Si la grabación no puede escribir, normalmente por falta de espacio, la recepción continúa y se guarda el motivo. Y si el dongle deja de entregar datos, `streamLost` lo señala.

```kotlin
/**
 * Where the signal should be relative to [frequencyHz],
 * from the orbit: [shiftHz] now, changing by
 * [rateHzPerSec]. What is left over (dongle error) is
 * corrected by the demodulator.
 */
fun setDoppler(shiftHz: Double, rateHzPerSec: Double) {
  filter.setTuneOffset(
    -MeteorTuning.LO_OFFSET_HZ + shiftHz, rateHzPerSec
  )
}
```

```kotlin
/**
 * Stops, finishes the recording and closes the dongle.
 * Safe to call twice.
 */
fun stop() {
  if (!running) return
  running = false
  usbThread?.interrupt()
  runCatching { usbThread?.join(1500) }
  runCatching { dspThread?.join(6000) }
  usbThread = null
  dspThread = null
  device.close()
}
```

—`setDoppler` no crea un filtro nuevo —observó Teseo—. Le cambia el desplazamiento al oscilador numérico que ya existe, y le dice a qué ritmo se mueve.

—La fase no se rompe. La primera versión construía un filtro nuevo cada segundo, y cada uno empezaba sin memoria. Aquel puesto desapareció con la cadena antigua.

### La pantalla

```kotlin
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
      "El dispositivo no respondió como RTL2832U " +
        "con sintonizador R828D."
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

El orden es el de la escena 1: pedir el dongle, abrirlo, preparar el nombre del archivo, arrancar. Cada paso que falla deja un mensaje que dice **qué hacer**.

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
          "${satellite.name} · ${end.framesGood} " +
            "tramas · ${end.lines} líneas"
      )
    )
  }
}
```

Detener puede tardar: hay que vaciar la cola, cerrar el archivo y guardar las imágenes. Va a un hilo de entrada y salida, y mientras tanto el botón queda desactivado con el texto «Cerrando y guardando…».

### El Doppler, desde la órbita

```kotlin
// Doppler from the orbit, once a second. Without it the
// demodulator still searches a few kHz.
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
```

Una vez por segundo, la órbita dice cuánto está desplazada la señal. Sin elementos orbitales o sin posición, no se aplica corrección, y el demodulador todavía busca unos kilohercios por su cuenta.

### Refrescar sin ahogarse

```kotlin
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
          "${running.droppedBlocks} bloques: cierra " +
          "otras apps. "
      )
      if (running.recordedBytes > 0) append(
        "Grabados " +
          "${running.recordedBytes / 1_000_000} MB."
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
      savedImages = listFiles(imagesDir(context), "png")
    }
  }
}
```

Dos veces por segundo se leen el estado, el espectro y la constelación. Cada medio minuto, si hay segmentos nuevos, se guardan las imágenes en disco. Una pasada interrumpida deja así parte de su fruto.

La vista previa se dibuja con menos frecuencia y a la **mitad** de tamaño. El comentario da la razón: una pasada entera es más alta que la mayor imagen que un teléfono puede dibujar.

```kotlin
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
```

```kotlin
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

### Volver a escuchar el pasado

```kotlin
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
      val receiver = withContext(Dispatchers.Default) {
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
```

La misma cadena que recibe en vivo decodifica una grabación. El trabajo va fuera del hilo de la interfaz, publica el progreso y comprueba en cada aviso si el usuario canceló.

### Cuando la pantalla desaparece

```kotlin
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
```

`rememberUpdatedState` hace que `onDispose` vea los valores **del último momento** y no los del primero. El cierre se lanza en un hilo aparte para no congelar la interfaz.

### Qué enseña mientras recibe

```kotlin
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

La tarjeta muestra la etapa, una barra de señal contra ruido, las tramas buenas y perdidas, y las líneas. Junto a ella hay un espectro y una **constelación**.

—En Meteor la señal no es una línea fina —dijo la doctora—. ¿Cómo se ve?

—Como una meseta ancha en el centro. Y cuando la demodulación va bien, la constelación forma cuatro grupos separados.

La pantalla incluye consejos de antena y una frase que aplica la primera Ley: la recepción se probó con señal simulada, todavía no con un pase real, y conviene dejar la grabación activada.

## Escena 14: El puesto de los repetidores

La quinta silla era la más sencilla: voz en FM, de un satélite que repite lo que otros le envían.

```kotlin
fun startSdr() {
  sdrError = null
  val dev = usbSdrManager.openRtlSdr()
  if (dev == null) {
    sdrError =
      "No se pudo abrir el dispositivo (¿permiso " +
        "concedido?)"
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
```
```kotlin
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
    wavRecorder =
      WavRecorder(File(dir, name), REPEATER_AUDIO_RATE)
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
```
```kotlin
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
```

### Dos valores por defecto que cuentan una historia

```kotlin
// Starts fully open (0 = always passes audio through)
// so pressing "audio on" always lets you hear
// *something* — SDR hiss included — as a sanity check
// that the pipeline is alive, same default as ESCUCHA.
// A closed squelch on pure noise is correct behavior,
// but silence with no visible squelch control looked
// exactly like broken audio.
var squelchLevel by remember { mutableFloatStateOf(0f) }
// These are LEO downlinks with no ground preamp —
// starting at max gain gets the most out of a weak,
// Doppler-shifted signal. RepeaterScreen previously
// hardcoded a mid gain with no way to raise it, which
// left users stuck hearing only noise floor with no way
// to fix it from the UI.
var manualGain by remember { mutableStateOf(true) }
var gainIndex by remember {
  mutableStateOf(
    RtlSdrDevice.GAIN_VALUES_TENTH_DB.size - 1
  )
}
```

—El silenciador empieza abierto —leyó la doctora—. ¿Para qué querría alguien oír ruido?

—Para saber que la cadena está viva. Con el silenciador cerrado sobre ruido puro, el silencio es correcto. Pero se parece demasiado a una avería.

—Y la ganancia empieza al máximo, porque la versión anterior tenía una ganancia fija a media escala y sin mando. El usuario no oía más que ruido y no podía hacer nada.

> **Axioma del arquitecto.** Un silencio correcto y un silencio roto se ven iguales. Dale al usuario una forma de distinguirlos.

### Elementos orbitales de reserva

Si la descarga del TLE falla o no trae el satélite, este puesto recurre a `ManualTleFallbacks`, unos elementos escritos en el programa. La pantalla de imágenes no tiene esa reserva: sin red, y sin que la descarga responda, se queda sin seguimiento hasta que se vuelva a elegir el satélite.

El texto del repetidor muestra también la frecuencia de subida y su **subtono**, el tono bajo que muchos repetidores exigen para abrirse. La aplicación solo recibe; esos datos sirven de referencia a quien tenga un transmisor y la licencia correspondiente.

## Escena 15: Compartir y contar el tiempo

Quedaban dos archivos pequeños que usan varias sillas.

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

### Por qué no se entrega la ruta

Android no permite pasar a otra aplicación la ruta directa de un archivo privado. `FileProvider` crea una dirección `content://` y, con el permiso de lectura temporal, deja que **solo** la aplicación elegida por el usuario lea **solo** esos archivos.

—Es prestar un libro, no la llave de la biblioteca —dijo Teseo.

`shareFiles` hace lo mismo con varios archivos, mediante `ACTION_SEND_MULTIPLE`. Ambas funciones van dentro de `runCatching`, para que un fallo del sistema al compartir no cierre la aplicación. `friendlyStoragePath` convierte una ruta larga en un texto que una persona pueda seguir en un explorador de archivos.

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

`formatEta` convierte la hora del próximo ascenso en una frase. Sus casos, en orden: todavía calculando, ya está sobre el horizonte, falta más de una hora, faltan minutos o falta menos de uno.

## Lo que esta sala enseña

La doctora se levantó y miró las cinco sillas.

—¿Qué se repite?

—Abrir y comprobar el dongle. Traducir los mandos al demodulador. Seguir un satélite cada segundo. Grabar y listar archivos. Pedir una opinión a la IA. Está escrito varias veces.

—¿Y qué harías?

—Un **controlador de receptor** común que gestionara encendido, apagado y flujo sobre el motor de tres hilos. Las pantallas solo describirían qué quieren y mostrarían lo que reciben.

—Sería la reforma más valiosa de esta parte de la ciudad. Pero recuerda el orden: primero pruebas que describan lo que hoy funciona; después la reforma.

## Lo aprendido

### El puesto automático

- Las decisiones se escriben arriba, como constantes con nombre.
- La histéresis evita el encendido y apagado repetidos.
- La sintonía es una suma de errores reales, cada uno con su causa.
- El piloto automático solo apaga lo que él encendió.
- El decodificador solo se anuncia donde puede funcionar.

### Los otros puestos

- Cada mando se traslada al demodulador con un efecto propio.
- El puesto Meteor separa el USB y el procesado en dos hilos, y cuenta lo que pierde.
- Una lista de satélites activos lleva la fecha en que se comprobó.
- Para medir tonos hay que apagar los filtros pensados para el oído.
- Escucha libre, imágenes y repetidores todavía procesan en el hilo principal.

### Oficio

- Comprueba una contradicción con un testigo independiente.
- Distingue entre `null` y cero.
- Calcula los márgenes de disco a partir del caudal real.
- Separa lo que dedujiste del código de lo que mediste.

## Ejercicios para la próxima guardia

1. Un dongle tiene un error de −2 ppm y se escucha 145,800 MHz. ¿Qué término aporta a la sintonía?
2. ¿Dónde aparecería en la cascada del puesto automático una señal situada justo en el centro del dongle, y dónde el canal?
3. Calcula el recorte si en un segundo llegan 1 920 000 bytes y 4 800 valen 0 o 255. ¿Avisa la pantalla?
4. ¿Cuánto tarda en llenarse el búfer de `samples` si el consumidor se detiene por completo?
5. ¿Qué escribiría el expediente en `noDecoderFor` para una telemetría con una modulación que no es FSK?

## Respuestas

1. −2 × 145,8 = −291,6 Hz.
2. El centro del dongle está en 0,5. El canal está en 0,3, 192 kHz por debajo.
3. 100 × 4 800 / 1 920 000 = 0,25 %. No llega al 0,5 %: no avisa.
4. 64 bloques de 16 ms: alrededor de 1 segundo. Después se descarta el más antiguo por cada uno nuevo.
5. El texto del formato de esa señal, porque `decoderBaud` queda en 0 y el tipo es telemetría.

## En el próximo capítulo

—Ya sabes quién enciende y quién apaga —dijo la doctora—. Pero has pasado veinte veces junto a una línea sin preguntar qué hay dentro.

—`demod.process(bytes)`.

—Entran dos millones de bytes por segundo, mezclados con todas las emisoras de un trozo de cielo. Sale una voz. Entre una cosa y otra hay matemáticas.

—¿Mucha?

—La justa. **Capítulo 8: Separar una voz de la multitud**.

---

[← Anterior](06-el-estado-y-sus-reflejos.md) · [Índice](README.md) · [Siguiente →](08-separar-una-voz-de-la-multitud.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
