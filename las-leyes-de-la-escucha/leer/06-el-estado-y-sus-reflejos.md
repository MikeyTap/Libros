[← Anterior](05-el-reloj-de-los-cielos.md) · [Índice](README.md) · [Siguiente →](07-los-cinco-puestos-de-escucha.md)

# Capítulo 6. El estado y sus reflejos

## Escena 1: Dos verdades en la misma pantalla

En la consola, un rótulo decía «Satélite visible». Tres centímetros más abajo, otro decía «bajo el horizonte».

—Los dos no pueden ser ciertos —dijo Teseo.

—Y sin embargo ahí están. ¿Cómo se llega a eso?

—Un trozo de código actualizó el primero y olvidó el segundo.

—Cuando cada dato nuevo exige recordar **qué partes de la pantalla** hay que tocar, tarde o temprano se olvida una. ¿Qué pasaría si nadie tocara la pantalla?

—No cambiaría.

—A menos que la pantalla fuera una **consecuencia** de los datos.

### La interfaz como función

La idea central de Jetpack Compose cabe en una línea:

```text
pantalla = f(estado)
```

No se ordena «cambia este texto». Se describe qué debe verse para un estado dado. Cuando el estado cambia, Compose vuelve a ejecutar las descripciones afectadas. Eso se llama **recomposición**.

—Si ambos rótulos se calculan del mismo número —dedujo Teseo—, no pueden contradecirse.

—Siempre que haya **una sola fuente de verdad**.

## Escena 2: El estado en una sola pieza

```kotlin
enum class LoadState { LOADING, READY, ERROR }
```

```kotlin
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
```

Toda la información de órbitas y sensores que la pantalla necesita vive en **un solo objeto inmutable**.

- Todos sus campos son `val`.
- Todos tienen un valor inicial razonable.
- `selectedTrack` no se guarda: se **calcula** a partir de la lista y del número elegido.

—¿Por qué no guardar también el satélite seleccionado completo?

—Se quedaría anticuado cuando llegaran posiciones nuevas.

—Exacto. **No almacenes lo que puedas derivar.**

### El `ViewModel`

Android puede destruir y recrear una pantalla, por ejemplo al girar el teléfono. Un **`ViewModel`** sobrevive a esas recreaciones.

```kotlin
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
```

Observa la pareja:

- `_uiState`, **privado** y modificable.
- `uiState`, **público** y de solo lectura.

Solo el `ViewModel` puede cambiar el estado. La interfaz solo puede observarlo. El guion bajo es una convención para el gemelo privado.

Un **`StateFlow`** es un flujo que siempre tiene un valor actual. Quien empieza a observarlo recibe ese valor y, después, los cambios.

### Cambiar sin modificar

```kotlin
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
```

`_uiState.update { it.copy(geoFix = fix) }` hace esto:

1. Lee el estado actual.
2. Crea una **copia** con un campo distinto.
3. La instala de forma **atómica**. Si otro cambió el estado entretanto, repite la operación sobre el valor nuevo.

—La posición y la brújula llegan por separado. Sin esa atomicidad, una podría pisar a la otra.

La cadena `.onEach { }.launchIn(viewModelScope)` se lee: por cada valor haz esto, y mantén la recolección viva mientras viva el `ViewModel`.

La bandera `sensorsStarted` impide registrar los sensores dos veces. Una operación que puede llamarse muchas veces sin efectos repetidos se llama **idempotente**.

## Escena 3: Las corrutinas

—Un hilo cuesta memoria —dijo la doctora—. Y la mayor parte del tiempo, el código que descarga o espera no hace nada. ¿Tiene sentido tener un hilo dormido?

Una **corrutina** es una tarea que puede **suspenderse** y reanudarse después. Mientras está suspendida, no ocupa un hilo.

- `suspend fun`: función que puede suspenderse.
- `delay(ms)`: espera sin bloquear.
- `launch`: inicia una corrutina.
- **Ámbito** (*scope*): quien posee las corrutinas. Cuando el ámbito se cancela, sus corrutinas también.

`viewModelScope` se cancela cuando el `ViewModel` desaparece. A esa organización se la llama **concurrencia estructurada**.

### Los tres bucles

```kotlin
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
```

```kotlin
fun selectSatellite(noradId: Int?) {
  _uiState.update { it.copy(selectedNoradId = noradId) }
}
```

Se lanzan tres corrutinas independientes, cada una con su ritmo.

**El primero: los elementos orbitales.**

```kotlin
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
```

```kotlin
private fun publish(records: List<TleRecord>) {
  tles = records
  _uiState.update {
    it.copy(loadState = LoadState.READY)
  }
  passJob?.cancel()
  passJob = viewModelScope.launch { computePasses() }
}
```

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
```

—¿Por qué publica la caché antes de descargar? —preguntó Valcárcel.

—Para que el radar aparezca al instante, incluso sin red.

Es la estrategia **primero lo guardado, luego lo fresco**. Después, un bucle sin fin:

```text
sin conexión  →  reintenta en 1 minuto
con conexión  →  refresca en 6 horas
```

`usable` añade los TLE manuales **solo si no hay otro**, y deja los satélites en el orden del catálogo.

—Un `while (true)` me parece peligroso.

—Dentro hay un `delay`, que se puede **cancelar**. Cuando el ámbito se cancela, `delay` lanza una excepción especial y el bucle termina.

Pero hay una sutileza. `runCatching` captura **todas** las excepciones, también la de cancelación. Usado alrededor de una función `suspend`, como aquí, puede tragarse esa señal. En este bucle, el `delay` posterior volvería a lanzarla y el bucle acabaría igualmente. En otro contexto, el efecto podría ser un trabajo que se niega a morir. La práctica recomendable es volver a lanzar la excepción de cancelación.

**El segundo: las posiciones.**

```kotlin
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
```

Cada 2 segundos, si hay posición y TLE, calcula todos los satélites y los ordena de **mayor a menor elevación**.

**El tercero: los pases.**

```kotlin
/**
 * Recomputes the pass list when the observer appears or
 * moves, and every few minutes.
 */
private suspend fun passLoop() {
  var lastKey: Pair<Int, Int>? = null
  var lastAt = 0L
  while (true) {
    val fix = _uiState.value.geoFix
    if (fix != null && tles.isNotEmpty()) {
      val key = (fix.latDeg * 10)
        .roundToInt() to (fix.lonDeg * 10).roundToInt()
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
```

```kotlin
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
```

Calcular pases es caro. Se recalculan solo si:

- el observador cambió de celda, o
- pasaron 10 minutos.

La **celda** se obtiene redondeando latitud y longitud multiplicadas por 10: una cuadrícula de 0,1°, unos 11 km. Los pequeños temblores del GPS no provocan trabajo.

Antes de lanzar un cálculo nuevo, se **cancela** el anterior. Solo importa el más reciente.

```text
coste aproximado por satélite
  (12 h + 25 min) / 30 s ≈ 1 490
con unas decenas de satélites:
  decenas de miles de evaluaciones
```

`delay(5000)` marca el ritmo del tercer bucle.

> **Axioma del arquitecto.** Cada dato tiene su ritmo. No obligues a lo lento a seguir el paso de lo rápido.

## Escena 4: Describir una pantalla

### Una función componible

Una función marcada con **`@Composable`** describe un trozo de interfaz. No devuelve un objeto «botón»: al ejecutarse, **emite** la descripción.

```kotlin
private enum class Tab { RADAR, RADIO }
```

```kotlin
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
```

```kotlin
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

### Cuatro clases de memoria

- `remember { }`: recuerda un valor entre recomposiciones.
- `rememberSaveable { }`: además, sobrevive a la recreación de la pantalla.
- `mutableStateOf(x)`: valor observable; al cambiar, recompone a quien lo leyó.
- `collectAsState()`: convierte un flujo en estado de Compose.

Sin `remember`, cada recomposición reiniciaría la variable.

### Los efectos

—Una función componible puede ejecutarse muchas veces. ¿Qué pasaría si dentro pusieras una descarga?

—Se descargaría una y otra vez.

**`LaunchedEffect(clave)`** lanza una corrutina cuando el elemento aparece, y la **reinicia solo si cambia la clave**.

- `LaunchedEffect(Unit)`: una vez, porque `Unit` nunca cambia.
- `LaunchedEffect(locationGranted)`: cuando cambia el permiso.
- `LaunchedEffect(tab)`: cuando cambia la pestaña.

### El enigma de la pestaña que corta la grabación

—Estás grabando un pase. Quieres mirar el radar diez segundos. Cambias de pestaña. En el diseño más simple, ¿qué ocurre?

—La pantalla de radio deja de componerse. Sus efectos se cancelan.

—Y la grabación se corta. ¿Qué harías?

La solución es `shownWhen`: un **modificador** propio que **mide** el contenido pero, si no debe verse, **no lo coloca**. Sigue compuesto, con su estado y sus efectos vivos, sin dibujarse ni recibir toques.

Un **modificador** es la forma que tiene Compose de ajustar un elemento: tamaño, relleno, color, gestos. Se encadenan, y **el orden importa**.

La insignia roja sobre el icono de Radio avisa de que hay actividad aunque estés en otra pestaña.

`BackHandler` hace que el botón «atrás» regrese al radar en vez de cerrar la aplicación en mitad de una grabación.

> **Límite declarado.** Esto protege contra cambios de pestaña dentro de la aplicación. No es un servicio en segundo plano: si el sistema cierra la aplicación, la recepción termina.

### El estado sube, los eventos bajan

`RadarScreen` no cambia nada por su cuenta. Recibe `uiState` y funciones como `onSelectSatellite`. Este patrón se llama **flujo de datos unidireccional**:

```text
      ViewModel
       │     ▲
estado │     │ eventos
       ▼     │
       Pantalla
```

Es la frase que dijiste en el capítulo 1: el dato baja y el aviso sube.

## Escena 5: El guardián del único receptor

—Hay un solo receptor. Cinco puestos quieren usarlo. ¿Qué regla impones?

—Solo uno puede estar vivo.

```kotlin
private enum class RadioMode(val label: String) {
  AUTO("Auto"),
  LISTEN("Escucha"),
  SSTV("SSTV"),
  METEOR("Meteor"),
  REPEATER("Repetidor")
}
```

```kotlin
/**
 * "Open this on that screen", coming from the radar.
 * [targetId] is the id in the destination's catalogue.
 */
data class RadioRequest(
  val dest: RadioDest, val targetId: String?
)
```

```kotlin
private data class Destination(
  val mode: RadioMode, val targetId: String?
)
```

```kotlin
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

`when (mode)` **compone una sola** de las cinco pantallas. Las otras no existen.

Eso obliga a una precaución: cambiar de puesto detiene lo que hubiera. Por eso:

1. Cada pantalla informa si está **ocupada**.
2. Si se pide un cambio que interrumpe, el destino queda **pendiente**.
3. Un diálogo pide confirmación.

`go` decide **si hay que preguntar**. `apply` **ejecuta** el cambio. Separarlos permite que el diálogo llame a `apply` sin repetir la lógica.

La excepción está escrita en un comentario: dentro del puesto Automático, elegir otro satélite no interrumpe nada, porque esa pantalla protege su propia recepción.

### Reconstruir a propósito

`key(generation) { ... }` es un truco con intención. Cuando cambia el número, Compose **descarta** la pantalla anterior y crea una nueva, con su estado inicial. Así una pantalla recibe un satélite preseleccionado distinto.

`return@LaunchedEffect` sale solo del efecto si no hay petición.

`pending?.let { d -> AlertDialog(...) }` muestra el diálogo **solo si hay** un destino pendiente. No hay ninguna orden de «abrir» o «cerrar»: el diálogo existe mientras el estado lo diga.

## Escena 6: El radar

```kotlin
/**
 * Passes that peak above this are marked as good ones
 * (the same limit the automatic mode uses).
 */
private const val GOOD_PASS_DEG = 35.0
```

```kotlin
private fun tagColor(tag: RadioTag): Color =
  when (tag) {
  RadioTag.FM -> Info
  RadioTag.CW -> Warning
  RadioTag.DATA -> Heading
  RadioTag.IMAGE -> Accent
  RadioTag.SSB -> Violet
  RadioTag.MUSIC -> Danger
}
```

```kotlin
private fun waitText(millis: Long): String {
  val min = (millis / 60_000L).coerceAtLeast(0)
  return if (min >= 60) "en %d h %02d min".format(
    min / 60, min % 60
  ) else "en $min min"
}
```

```kotlin
private fun clock(date: Date): String =
  SimpleDateFormat("HH:mm", Locale.US).format(date)
```

```kotlin
private fun passText(pass: PassWindow): String =
  "${clock(pass.aos)} a ${clock(pass.los)} · " +
    "máximo %.0f°"
    .format(Locale.US, pass.maxElevationDeg) +
    if (
      pass.maxElevationDeg >= GOOD_PASS_DEG
    ) " · buen paso" else ""
```

Un **buen pase** es el que alcanza 35° o más de elevación: el satélite sube lo bastante para quedar lejos de obstáculos y a menor distancia.

`tagColor` es otro `when` exhaustivo: si aparece una etiqueta nueva, habrá que elegirle color.

`"en %d h %02d min".format(...)` usa un formato: `%02d` es un entero de al menos dos cifras, relleno con ceros.

```kotlin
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

### Derivar en lugar de guardar

Fíjate en estas variables:

- `shown`: las trayectorias que pasan el filtro.
- `above`: de esas, las que están sobre el horizonte.
- `upcoming`: los próximos pases, ordenados por hora.

Ninguna es estado. Se **recalculan** en cada recomposición a partir de `uiState`, `filter` y `now`.

—¿No es derroche recalcularlas?

—Son listas de decenas de elementos. La claridad vale más. Si fueran miles, habría que recordar el resultado.

### El reloj

La variable `now` se actualiza cada 5 segundos mediante un efecto. Sin ella, el texto «en 12 min» no avanzaría: el tiempo no es un estado observable. Hay que **convertirlo** en uno.

### Dos posiciones de desplazamiento

La lista y la ficha de detalle guardan su desplazamiento por separado. `remember(selectedId)` crea uno nuevo cuando cambia la selección: la ficha empieza arriba, y al cerrarla vuelves a donde estabas en la lista.

### Un lienzo de estados vacíos

La pantalla tiene un mensaje distinto para cada situación: sin permiso, sin posición, sin datos, calculando, lista vacía. Cada uno dice **qué pasa** y, cuando se puede, **qué hacer**.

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
```

```kotlin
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
```

El rótulo de estado usa un `when` sin argumento, evaluado **en orden**: primero los problemas más graves. La declaración `val (label, color) = ...` **desestructura** un par en dos nombres. `"Sin permiso" to Warning` crea ese par.

```kotlin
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
```

```kotlin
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

Desde la ficha, cada frecuencia tiene un botón que abre el puesto correcto con la ficha correcta. Es el `targetId` que construimos en el capítulo 2, llegando a su destino.

## Escena 7: La caja de piezas

—Una aplicación coherente repite sus formas —dijo Valcárcel—. Si copias el código de una tarjeta en veinte sitios, ¿qué pasa el día que cambies el borde?

—Habrá veinte lugares y olvidaré uno.

```kotlin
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
```

```kotlin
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
```

`Panel` recibe su contenido como **parámetro**: `content: @Composable ColumnScope.() -> Unit`. Es una función componible que se ejecutará **dentro de una columna**. Por eso puedes escribir:

```text
Panel {
    Text("uno")
    Text("dos")
}
```

A esta técnica se la llama **ranura** (*slot*).

El tipo `ColumnScope.() -> Unit` es una **lambda con receptor**: dentro de ella están disponibles las funciones propias de una columna.

```kotlin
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
```

```kotlin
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
```

```kotlin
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

`forEachIndexed` entrega cada elemento con su posición. `weight(1f)` reparte el ancho en partes iguales. Con más de cuatro opciones se usa una letra más pequeña: los cinco puestos deben caber en la fila.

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
```

```kotlin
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
```

```kotlin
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
```

```kotlin
@Composable
fun VSpace(dp: Int) = Spacer(Modifier.height(dp.dp))
```

```kotlin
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

La altura mínima de 42 puntos tiene una razón escrita en su comentario: poder acertar con el pulgar.

### El panel de telemetría

```kotlin
/**
 * One labeled telemetry readout line: "UPLINK 292-317
 * MHz".
 */
data class TelemetryRow(
  val label: String,
  val value: String,
  val accent: Color? = null
)
```

```kotlin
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

Recibe **datos** (`rows`) y se ocupa de la forma. `row.accent ?: Accent` permite un color propio por fila, con uno por defecto.

## Escena 8: Los colores y las letras

```kotlin
// Backgrounds: deep slate blue, easier on the eyes than
// pure black and still dark enough for night passes.
val AppBg = Color(0xFF0E1420)
```

```kotlin
val CardBg = Color(0xFF18202E)
```

```kotlin
val CardBgHigh = Color(0xFF222C3D)
```

```kotlin
val Outline = Color(0xFF2E3A4F)
```

```kotlin
// Main colour: "good / on / go".
val Accent = Color(0xFF52D6A4)
```

```kotlin
val AccentContainer = Color(0xFF1A4B3F)
```

```kotlin
val ScopeFill = Color(0xFF10302A)
```

```kotlin
// Supporting colours, each with one meaning.
// section titles and secondary actions
val Heading = Color(0xFFA9B6FC)
```

```kotlin
val Info = Color(0xFF5CC8F5)      // information, aiming
```

```kotlin
val Warning = Color(0xFFFBBF50)
```

```kotlin
val Danger = Color(0xFFF9707A)    // recording, errors
```

```kotlin
val Violet = Color(0xFFC3A1F5)
```

```kotlin
val TextPrimary = Color(0xFFEDF1F8)
```

```kotlin
val TextSecondary = Color(0xFFB9C5D8)
```

```kotlin
val TextMuted = Color(0xFF93A2BA)
```

`0xFF0E1420` codifica cuatro bytes: opacidad, rojo, verde y azul.

El comentario fija una regla: **cada color de apoyo tiene un solo significado**. El rojo es grabación o error. El ámbar es advertencia.

```kotlin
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
```

```kotlin
@Composable
fun RadioTheme(content: @Composable () -> Unit) {
  MaterialTheme(
    colorScheme = RadioColorScheme,
    typography = RadioTypography,
    content = content
  )
}
```

```kotlin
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
```

```kotlin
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

El tema se declara una vez y envuelve toda la aplicación. Los tamaños son algo mayores que los habituales, para leerlos con el brazo extendido mientras se sostiene una antena.

La unidad `sp` escala con la preferencia de tamaño de letra de la persona. La unidad `dp` se adapta a la densidad de la pantalla.

## Escena 9: El cielo en un círculo

—Debes dibujar la bóveda del cielo en un disco plano —dijo Valcárcel—. ¿Dónde pones el cénit?

—En el centro.

—¿Y el horizonte?

—En el borde.

### La proyección

```text
r = R · (1 − elevación / 90)

ángulo en pantalla
  = azimut − rumbo del teléfono − 90°

x = cx + r · cos(ángulo)
y = cy + r · sin(ángulo)
```

Se restan 90° porque, en las funciones trigonométricas, el ángulo cero apunta a la **derecha**, y queremos que apunte **arriba**. En una pantalla, la coordenada *y* crece **hacia abajo**; por eso los ángulos avanzan en sentido horario, como en una brújula.

Un ejemplo: azimut 135°, rumbo 90°, elevación 30°.

```text
r      = R × 2/3
ángulo = 135 − 90 − 90 = −45°
x = cx + 0,47 R
y = cy − 0,47 R     (arriba, derecha)
```

Restar el rumbo hace que la parte de arriba del disco sea **hacia donde miras**.

```kotlin
/**
 * With more satellites than this above the horizon,
 * only the selected one is named on the dial.
 */
private const val MAX_LABELS = 8
```

```kotlin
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

Piezas notables:

- Una **animación infinita** gira el barrido cada 6 segundos.
- `Canvas` ofrece funciones para dibujar círculos, líneas y trazados.
- Al tocar, se busca el satélite **más cercano** y se acepta solo si está a 40 dp o menos.
- El seleccionado se dibuja **el último**, para que quede encima. Al ordenar por un `Boolean`, `false` va antes que `true`.
- Con más de 8 satélites, solo se rotula el elegido.

### El enigma del toque que mira al pasado

—`pointerInput(Unit)` instala el detector de toques **una vez**, porque su clave no cambia. Dentro, el código usa la lista de satélites. ¿Qué lista ve?

Teseo vio la trampa.

—La que existía cuando se instaló. La primera.

—Tocarías un punto en su posición actual y el detector lo buscaría en la antigua. La solución es:

```kotlin
val currentTracks by rememberUpdatedState(tracks)
val currentHeading by rememberUpdatedState(
  deviceHeadingDeg
)
val currentOnSelect by rememberUpdatedState(onSelect)
```

**`rememberUpdatedState`** crea una caja que siempre contiene el último valor. El detector, instalado una vez, lee la caja en el momento del toque.

> **Axioma del arquitecto.** Una lambda de larga vida recuerda el mundo en que nació. Si necesita el presente, dale una ventana.

### El panel de seguimiento

```kotlin
private val CARDINALS =
  arrayOf("N", "NE", "E", "SE", "S", "SO", "O", "NO")
```

```kotlin
private fun cardinal(deg: Float): String = CARDINALS[
  (
    ((deg % 360f + 360f) % 360f + 22.5f) / 45f
  ).toInt() % 8
]
```

```kotlin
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
```

```kotlin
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
```

`cardinal` convierte grados en uno de ocho rumbos:

```text
índice = ((grados + 22,5) / 45) mod 8

350° → (372,5 / 45) = 8 → 8 mod 8 = N
 80° → (102,5 / 45) = 2 → E
```

Sumar medio sector, 22,5°, centra cada nombre en su dirección.

`rememberPassView` es una función componible que **devuelve un valor**: encapsula un estado, un efecto y su política de actualización. Las claves redondean la posición a centésimas de grado para no reiniciar el efecto con cada temblor del GPS. Cada 10 segundos comprueba si el pase terminó.

```kotlin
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

### La diferencia entre dos ángulos

—Estás mirando a 350° y el satélite está a 10°. ¿Cuánto giras?

—10 − 350 = −340°.

—¿Girarías 340° a la izquierda?

—No. 20° a la derecha.

```text
d = (objetivo − actual) mod 360
si d >  180:  d = d − 360
si d < −180:  d = d + 360

(10 − 350) = −340
−340 < −180  →  +20
```

El resultado queda entre −180 y 180: el **giro más corto**. Este cálculo aparece dentro de `SatRadarPanel` y, de nuevo, como función `angleDelta` en el indicador de puntería. Es otra duplicación: una sola función probada sería mejor.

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
```

```kotlin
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
```

```kotlin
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

Es la misma proyección, escrita de otra forma: con `sin` para *x* y `cos` restado para *y* no hace falta restar 90°. El botón del candado fija el **norte arriba**.

### El mapa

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

La proyección más simple posible:

```text
x = (longitud + 180) / 360 · ancho
y = (90 − latitud)  / 180 · alto
```

El mapa es una rejilla **sin costas**, y lo dice en pantalla.

La trayectoria se **corta** cuando la longitud salta más de 180°: de lo contrario, una línea cruzaría todo el mapa al pasar por el meridiano 180.

La **huella** es la zona desde la que el satélite se ve sobre el horizonte. Su radio angular sale de un triángulo rectángulo:

```text
          R
cos θ = ─────
        R + h

R = 6371 km, h = altura
h = 640 km  →  θ ≈ 24,7°
```

En el mapa se dibuja como un círculo. En una Tierra esférica proyectada así, la forma real se deforma, sobre todo lejos del ecuador. Es una aproximación visual.

## Escena 10: La antena que apuntaba al suelo

Teseo se detuvo ante el indicador de puntería.

—Es una mira. El centro es adonde apunto y el punto es el satélite. Muevo el teléfono hasta que coincidan.

```kotlin
/**
 * Aim is "locked" when both angles are within this many
 * degrees — generous on purpose for a hand-held
 * antenna.
 */
private const val LOCK_TOLERANCE_DEG = 5f
```

```kotlin
/**
 * Half-width of the sighting view, in degrees: the
 * satellite shows on screen while it is this close to
 * where you point.
 */
private const val VIEW_HALF_RANGE_DEG = 45f
```

```kotlin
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
```

```kotlin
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

La mira abarca 45° a cada lado. «Alineada» significa menos de 5° de error en cada eje, un margen amplio para una antena sostenida a mano.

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

La función es larga, pero tiene cuatro bloques: calcular las diferencias, dibujar la mira, dar instrucciones en palabras y dibujar un mapa del cielo con el norte arriba.

`animateFloatAsState` suaviza el temblor de los sensores. Cuando el satélite cae fuera de la mira, el punto se **pega al borde** con una flecha:

```text
si distancia > máxima:
    pos = centro
        + (dx, dy) / distancia × máxima
```

Dividir un vector entre su longitud da su **dirección**. Multiplicarlo por el máximo lo coloca en el borde.

```kotlin
@Composable
private fun Legend(text: String, color: Color) {
  Text(
    text,
    color = color,
    style = MaterialTheme.typography.labelSmall
  )
}
```

```kotlin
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
```

```kotlin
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

### El enigma

Valcárcel tomó el teléfono y lo sostuvo ante Teseo.

—Lee la suposición escrita en el código.

—«Pitch 0 es nivelado con el horizonte; pitch +90, apuntando al cénit».

—¿De dónde viene ese número?

Teseo siguió el rastro. El indicador recibe `devicePitchDeg`. Viene de `attitude.pitchDeg`. Lo produce `OrientationTracker`, que toma el segundo valor de `getOrientation` y lo convierte a grados.

—¿Lo invierte en alguna parte?

—No.

—Entonces consulta qué promete Android.

La documentación de `getOrientation` dice que, con el teléfono boca arriba y el borde inferior hacia la persona, **inclinar el borde superior hacia el suelo** produce un pitch **positivo**.

Teseo tardó en hablar.

—Al revés de lo que supone la mira. Si levanto el borde superior, el pitch es negativo.

—Haz la prueba en papel. Un satélite a 40° de elevación. Apuntas el borde superior **exactamente** hacia él.

```text
pitch según Android      = −40°
diferencia que calcula
  la mira: 40 − (−40)    =  80°
mensaje                  "sube 80°"

¿Cuándo diría "alineada"?
  cuando pitch = +40°, es decir,
  con el borde superior 40°
  por DEBAJO del horizonte
```

—La mira guiaría la antena hacia el suelo.

—Según la documentación y el código, sí. Ahora aplica la Primera Ley. ¿Qué **no** has comprobado?

—No lo he probado en un teléfono.

—Así se escribe: **defecto deducido, pendiente de confirmar en el aparato**. La prueba es sencilla. Abrir la mira, levantar el borde superior del teléfono y observar el valor «Tú: inclinación». Si disminuye al subir, el defecto existe.

—¿Cómo se corregiría?

—Cambiando el signo **en un solo lugar**, el que traduce el dato de Android al convenio de la aplicación, y revisando todos los usos. El rumbo y la proyección del disco no dependen de este valor. La guía de giro, tampoco. La elevación, sí: la frase «Inclina» del panel de seguimiento y la mira.

—¿Por qué no lo detectó ninguna prueba?

—Vive en la interfaz, y la interfaz no tiene pruebas ni se ha visto en un aparato. Si el cálculo de la diferencia fuera una función pura en el núcleo, con el convenio escrito en un caso de prueba, quien la escribiera habría tenido que preguntarse el signo.

> **Axioma del arquitecto.** Un convenio de signos no está definido porque lo diga un comentario, sino porque se ha comprobado contra la fuente que produce el dato.

## Escena 11: La cascada en la pantalla

```kotlin
private const val WATERFALL_BINS = 256
```

```kotlin
private const val WATERFALL_ROWS = 160
```

```kotlin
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
```

```kotlin
fun waterfallRampColor(v: Float): Color {
  val c = v.coerceIn(0f, 1f)
  val hi =
    RAMP.indexOfFirst { it.first >= c }.coerceAtLeast(1)
  val (a, from) = RAMP[hi - 1]
  val (b, to) = RAMP[hi]
  return lerpColor(from, to, (c - a) / (b - a))
}
```

```kotlin
private fun rampColorInt(v: Float): Int =
  waterfallRampColor(v).toArgbInt()
```

```kotlin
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
```

```kotlin
private fun Color.toArgbInt(): Int =
  android.graphics.Color.argb(
  255, (red * 255).toInt()
    .coerceIn(0, 255), (green * 255).toInt()
    .coerceIn(0, 255), (blue * 255).toInt()
    .coerceIn(0, 255)
)
```

La **rampa** tiene ocho paradas: de casi negro a blanco, pasando por azul, cian, verde, amarillo y rojo. Entre dos paradas se **interpola linealmente**:

```text
color = a + (b − a) · t,    t entre 0 y 1
```

Fondo frío y señales cálidas: así, «no hay nada» **parece** nada.

```kotlin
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
```

La cascada es una matriz de 256 × 160 píxeles guardada en un solo vector.

- Para desplazar todo una fila hacia abajo, `System.arraycopy` copia en bloque. Es seguro aunque origen y destino se solapen.
- Si llegan más valores que píxeles, cada píxel toma el **máximo** de su grupo.
- `recent` guarda las 10 últimas filas en un **búfer circular**: `rows++ % 10` recorre las posiciones una y otra vez.

El mapa de bits se modifica **en su sitio**: Compose no puede notar ese cambio. Por eso existe `version`, un contador observable que aumenta con cada fila.

```kotlin
@Composable
fun rememberWaterfallState(): WaterfallState =
  remember { WaterfallState() }
```

```kotlin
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
```

La línea `val version = state.version` **lee** el estado para que Compose redibuje cuando cambie. La condición `if (version < 0)` nunca se cumple: sirve para que el dibujo también lea la variable.

Sobre la traza hay dos líneas de referencia: el suelo de ruido y 10 dB por encima. El comentario lo resume: lo que no supera la superior cuesta llamarlo señal.

```kotlin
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
```

```kotlin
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
```

```kotlin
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

Las marcas de sintonía van solo en los bordes, para no tapar la señal.

La clase `WaterfallState` conserva un comentario que dice que lee el micrófono. También se usa para la radiofrecuencia.

### Una etiqueta casi exacta

La leyenda afirma coincidir exactamente con la rampa. Los colores, sí. Comprueba los números:

```text
centro de la barra:  v = 0,50
dB = (0,50 − 0,10) × 32 = 12,8 dB
extremo:             v = 1,00
dB = 28,8 dB
```

El extremo, «+29 dB», es correcto. El rótulo central dice «+14 dB» donde la escala marca unos 13. Es un error pequeño y fácil de corregir calculando el texto con `dbOverFloor`.

## Lo aprendido

### Arquitectura de interfaz

- `pantalla = f(estado)`.
- Una sola fuente de verdad; lo derivado no se guarda.
- Estado hacia abajo, eventos hacia arriba.

### Herramientas

- `StateFlow`, `ViewModel`, `copy`.
- Corrutinas, ámbitos y cancelación.
- `remember`, `LaunchedEffect`, `rememberUpdatedState`, `key`.
- Ranuras y modificadores propios.

### Geometría

- Proyección polar del cielo.
- Diferencia angular más corta.
- Interpolación lineal.
- Radio de la huella.

### Oficio

- Comprueba los convenios de signo contra la fuente.

## Ejercicios para la próxima guardia

1. Rumbo 200°, satélite a 20° de azimut. ¿Cuánto hay que girar según `angleDelta`?
2. ¿Dónde se dibuja un satélite a 90° de elevación?
3. ¿Qué devuelve `cardinal(200f)`?
4. ¿Qué pasaría en `RadarScreen` si `now` fuera una variable normal, sin `mutableStateOf`?
5. Escribe en palabras una prueba que habría revelado el defecto de la mira.

## Respuestas

1. 20 − 200 = −180. No es menor que −180, así que queda en −180: media vuelta, hacia cualquier lado.
2. En el centro: el radio es cero.
3. `S`. (200 + 22,5) / 45 = 4,9; la parte entera es 4.
4. Compose no sabría que cambió. Además, sin `remember` se reiniciaría en cada recomposición.
5. «Con el vector del borde superior apuntando 40° **sobre** el horizonte, la elevación que usa la mira debe valer +40». La prueba debe partir de los datos tal como los entrega el sensor.

## En el próximo capítulo

—Conoces las piezas —dijo la doctora—. Ahora entra en la sala de mandos. Allí una sola persona debe esperar un satélite, sintonizarlo, seguirlo, grabarlo y cerrar el expediente mientras sostiene una antena.

—Necesitará que el programa decida muchas cosas solo.

—Y que diga la verdad sobre cada una. **Capítulo 7: Los cinco puestos de escucha**.

---

[← Anterior](05-el-reloj-de-los-cielos.md) · [Índice](README.md) · [Siguiente →](07-los-cinco-puestos-de-escucha.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
