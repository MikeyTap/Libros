[← Anterior](07-los-cinco-puestos-de-escucha.md) · [Índice](README.md) · [Siguiente →](09-el-impostor-mas-ruidoso.md)

# Capítulo 8. Separar una voz de la multitud

El auditorio de Heliópolis tenía una acústica cruel. La doctora Valcárcel había pedido a cincuenta autómatas de servicio que hablaran a la vez, cada uno sobre un asunto distinto. Teseo, en el centro, debía repetir lo que decía uno de ellos.

—No puedo —confesó después de un minuto—. Oigo a todos.

—Los oyes a todos con el mismo interés. Tu receptor hace lo mismo cuando mira de golpe toda la captura del dongle. Dentro de una ventana de un millón de hercios, la voz que buscas ocupa unos pocos miles.

Pidió silencio a los autómatas.

—Hoy aprenderás a ignorar. Es la mitad del oficio de escuchar.

## Escena 1: El enigma del siseo universal

—Primer expediente. Un receptor demodula directamente la captura completa. Señal buena, antena buena. Por el altavoz solo sale siseo. ¿Por qué?

Teseo pensó en el ruido.

—El ruido está repartido por toda la ventana. Si la capto entera, entra todo. Si solo captara el canal, entraría una fracción.

—Cuantifícalo. Compara una ventana de 2 048 000 Hz con un canal de 16 000 Hz.

El ruido uniforme aporta una potencia proporcional al ancho que se deja pasar.

```text
exceso de ruido = 10 × log10(2 048 000 / 16 000)
                = 10 × log10(128)
                ≈ 21 dB
```

—Más de veinte decibelios regalados al enemigo. Ciento veintiocho veces más ruido del necesario.

—Y con FM hay algo peor —añadió la doctora—. Un discriminador de FM no promedia las emisoras: **captura** la más fuerte que tenga delante. Si en la ventana hay una emisora potente, la tuya desaparece.

> **Axioma del arquitecto.** Filtra y reduce **antes** de demodular. Lo que dejas pasar a la etapa siguiente ya no se puede quitar después.

La cadena completa quedó dibujada así.

```text
bytes del dongle (I,Q de 8 bits)
   │
   ▼ ChannelFilter
   │  1. convertir a números
   │  2. mezclar: llevar el canal a 0 Hz
   │  3. filtrar y diezmar
   ▼
banda base estrecha (48 000 o 32 000 pares/s)
   │
   ▼ demodulador: FM, AM, banda lateral o CW
   ▼
audio de 16 bits
   │
   ▼ AudioProcessor: voz, muesca, ganancia, ruido
   ▼
altavoz o archivo
```

## Escena 2: Diseñar un filtro

—Un **filtro pasa bajos** deja pasar las frecuencias bajas y atenúa las altas. ¿Cómo construirías uno con aritmética?

—Promediando muestras vecinas. Las variaciones rápidas se cancelan.

—Eso es un filtro **FIR**, de respuesta finita al impulso. Cada salida es una suma ponderada de las últimas N entradas.

```text
y[n] = h[0]·x[n] + h[1]·x[n−1] + ... + h[N−1]·x[n−N+1]
```

Los números `h` se llaman **coeficientes** o **tomas** (*taps*). Todo el carácter del filtro está en ellos. La operación se llama **convolución**.

### La función ideal y sus dos enmiendas

El filtro pasa bajos perfecto tiene por coeficientes una función llamada **sinc**:

```text
fc = frecuencia de corte / frecuencia de muestreo

h[k] = sen(2π·fc·k) / (π·k)      si k ≠ 0
h[0] = 2·fc
```

—Tiene un problema —dijo la doctora—: se extiende hasta el infinito por ambos lados.

—Habrá que recortarla.

—Si la cortas de golpe, el filtro deja ondulaciones. La enmienda es multiplicar por una **ventana** que baje suavemente hacia los extremos. Aquí se usa la de **Hamming**.

```text
w[n] = 0,54 − 0,46 · cos(2π·n / (N−1))
```

La segunda enmienda: dividir todos los coeficientes entre su suma. Así una señal constante sale con el mismo valor con que entró. A eso se le llama **ganancia unidad en continua**.

```kotlin
/**
 * Windowed-sinc (Hamming) low-pass prototype,
 * DC-normalized to unity gain.
 */
internal fun designLowPass(
  taps: Int, cutoffHz: Double, sampleRateHz: Double
): DoubleArray {
  val m = taps - 1
  val fc =
    (cutoffHz / sampleRateHz).coerceIn(0.0002, 0.49)
  val h = DoubleArray(taps)
  for (n in 0 until taps) {
    val k = n - m / 2.0
    val sinc = if (k == 0.0) 2 * fc else sin(
      2 * PI * fc * k
    ) / (PI * k)
    val w = 0.54 - 0.46 * cos(2 * PI * n / m)
    h[n] = sinc * w
  }
  val sum = h.sum()
  if (sum != 0.0) for (n in h.indices) h[n] /= sum
  return h
}
```

### Lectura línea a línea

- `m = taps − 1`; el centro del filtro está en `m / 2`. La variable `k` mide la distancia al centro.
- `coerceIn(0.0002, 0.49)` mantiene el corte dentro de un rango válido. Por encima de 0,5 no tiene sentido: es el límite de Nyquist.
- El caso `k == 0.0` evita dividir entre cero.
- `internal` significa visible solo dentro del módulo `core`.

### Cuántas tomas hacen falta

Más tomas dan una transición más abrupta y cuestan más cálculo. Para una ventana de Hamming, una regla útil es:

```text
ancho de transición ≈ 3,3 × fs / N
95 tomas a 96 000 Hz: 3,3 × 96000 / 95 ≈ 3,3 kHz
```

No hay filtros verticales. Entre «pasa» y «no pasa» siempre hay una rampa.

> **Nota del arquitecto.** La regla del 3,3 es una aproximación de los libros de texto, no una función de la aplicación. Los números exactos de este filtro vienen en la Escena 5.

## Escena 3: El oscilador que nunca salta

—Antes de filtrar hay que **mover** el canal. El filtro pasa bajos está centrado en cero, y tu señal está a −192 kHz.

—Se desplaza multiplicando.

—Por una exponencial compleja. Cada muestra es un número complejo `I + jQ`. Multiplicarla por un número de módulo 1 la **gira**. Si el giro avanza a ritmo constante, toda la señal cambia de frecuencia.

```text
φ[n+1] = φ[n] − 2π · f_canal / fs
salida = (I + jQ) · (cos φ + j sen φ)

parte real:       I·cos φ − Q·sen φ
parte imaginaria: I·sen φ + Q·cos φ
```

Con `f_canal = −192 000`, la mezcla suma 192 000 Hz y la señal aterriza en cero. Esto es un **NCO**, un oscilador controlado numéricamente.

### El problema de la trigonometría

—Calcular un seno y un coseno para cada una de 960 000 muestras por segundo es caro. ¿Se te ocurre un atajo?

—Si ya tengo el giro de la muestra anterior, puedo girarlo un paso más. Es otra multiplicación compleja, sin senos.

```text
osc[n+1] = osc[n] · paso
paso = (cos Δφ, sen Δφ)      calculado una sola vez
```

—Cuatro multiplicaciones y dos sumas. Pero cada operación en coma flotante redondea un poco. Después de millones de giros, el módulo ya no vale exactamente 1. La solución del código: cada 4096 muestras se **vuelve a sembrar** el oscilador con la fase exacta, que se lleva aparte en `phaseAcc`.

### El expediente del Doppler que hacía clic

—Segundo expediente —dijo la doctora—. La frecuencia del satélite cambia sin parar. Una versión sencilla reconstruye el mezclador cada vez que hay una corrección nueva. ¿Qué ocurre?

Teseo imaginó el oscilador.

—Al reconstruirlo, la fase vuelve a cero. La onda de salida salta de golpe.

—Un salto de fase es un clic en el oído. Y para quien mida frecuencia o fase, es un error grave. Además, el filtro perdería su memoria.

—Entonces la fase no se reinicia nunca. Solo cambia la **velocidad** de giro.

—Y aún hay un refinamiento. Si la corrección llega cada 100 ms y la frecuencia cambia solo en esos instantes, tienes una escalera. ¿Cómo la conviertes en una rampa?

—Enviando, junto a la frecuencia, **su pendiente**. Entre dos órdenes, el mezclador sigue moviéndose solo.

```kotlin
// Phase-continuous mixer (numerically controlled
// oscillator). The tuning follows a trajectory "offset
// + rate·t" in *sample time*: the frequency moves every
// STEP input samples (67 µs at 960 kS/s), not once per
// USB block, and the phase is never reset. A new
// command only bends the trajectory: the difference is
// absorbed with a GLIDE_SEC time constant, so there are
// no frequency steps either.
private class Aim(
  val offsetHz: Double, val rateHzPerSec: Double
)

@Volatile private var aim = Aim(tuneOffsetHz, 0.0)
private var appliedAim = aim
private var targetOffsetHz = tuneOffsetHz
private var targetRate = 0.0
private var aimAgeSec = 0.0
private var currentOffsetHz = tuneOffsetHz
private var stepCount = 0
private var phaseInc =
  -2.0 * PI * tuneOffsetHz / inputRateHz
private var incCos = cos(phaseInc)
private var incSin = sin(phaseInc)
private var oscCos = 1.0
private var oscSin = 0.0
private var oscAge = 0
private var phaseAcc = 0.0
```

```kotlin
/**
 * Slide the channel to a new offset (Hz from the dongle
 * centre) with no click and no state loss.
 * [rateHzPerSec] is how fast that offset is changing
 * (Doppler rate): the mixer keeps moving at that rate
 * until the next command, for at most MAX_COAST_SEC.
 */
fun setTuneOffset(
  offsetHz: Double, rateHzPerSec: Double = 0.0
) {
  aim = Aim(offsetHz, rateHzPerSec)
}
```
```kotlin
private fun stepMixer() {
  val a = aim
  if (a !== appliedAim) {
    appliedAim = a
    targetOffsetHz = a.offsetHz
    targetRate = a.rateHzPerSec
    aimAgeSec = 0.0
    // A retune (first aim, another signal) is not a
    // correction: go there at once, same phase.
    if (
      kotlin.math.abs(
        a.offsetHz - currentOffsetHz
      ) > SNAP_HZ
    ) currentOffsetHz = a.offsetHz
  }
  val dt = STEP.toDouble() / inputRateHz
  val move = if (
    aimAgeSec < MAX_COAST_SEC
  ) targetRate * dt else 0.0
  aimAgeSec += dt
  targetOffsetHz += move
  currentOffsetHz += move
  val err = targetOffsetHz - currentOffsetHz
  currentOffsetHz += if (
    kotlin.math.abs(err) < 0.01
  ) err else err * (dt / GLIDE_SEC).coerceAtMost(1.0)
  val wanted = -2.0 * PI * currentOffsetHz / inputRateHz
  if (wanted != phaseInc) {
    phaseInc = wanted
    incCos = cos(phaseInc)
    incSin = sin(phaseInc)
  }
}
```
```kotlin
private const val STEP = 64
private const val GLIDE_SEC = 0.05
private const val MAX_COAST_SEC = 2.5
private const val SNAP_HZ = 5_000.0
```

### Las cuatro constantes

- **STEP = 64.** La frecuencia del mezclador se actualiza cada 64 muestras de entrada. A 960 000 por segundo son 67 microsegundos.
- **GLIDE_SEC = 0,05.** Si la orden nueva difiere de la trayectoria actual, la diferencia se absorbe poco a poco, con una constante de tiempo de 50 ms.
- **MAX_COAST_SEC = 2,5.** Si dejan de llegar órdenes, el mezclador sigue la última pendiente 2,5 segundos como máximo. Después se queda quieto.
- **SNAP_HZ = 5000.** Un cambio de más de 5 kHz no es una corrección, sino una sintonía nueva: se salta allí de inmediato, conservando la fase.

—¿Por qué un tope al movimiento en solitario?

—Porque una pendiente vieja deja de ser cierta. Si la interfaz se detiene, el mezclador no debe alejarse sin fin.

### Cómo se hablan dos hilos

La orden la da el hilo principal; la obedece el de procesamiento. Los dos valores viajan en un objeto `Aim` **inmutable**, guardado en una variable `@Volatile`.

—Es la misma idea de la referencia atómica del capítulo 7 —dijo Teseo—. El lector ve la pareja vieja o la nueva, nunca una mezcla.

—Y observa cómo sabe `stepMixer` que hay una orden nueva: compara con `!==`, **identidad** de objetos, no igualdad de contenido. Una orden repetida con los mismos números sigue siendo una orden nueva, y reinicia el reloj del tope.

> **Axioma del arquitecto.** Para pasar varios valores que deben ir juntos entre hilos, empaquétalos en un objeto que nadie modifique.

## Escena 4: Diezmar en dos pasos

—Ahora el canal está en cero. Hay que filtrarlo y bajar de 960 000 a 48 000 muestras por segundo. A eso se le llama **diezmar**.

—Puedo filtrar a 960 000 y quedarme con una de cada veinte muestras.

—Calcula el coste con un filtro estrecho a 960 000.

Para una transición de 3,3 kHz a esa tasa harían falta unas 960 tomas.

```text
una etapa:  960 tomas × 48 000 salidas ≈ 46 millones
dos etapas:  95 tomas × 48 000 salidas ≈  4,6 millones
             (más el diezmado grueso, muy barato)
```

Las cifras cuentan multiplicaciones por segundo y por rama, I o Q.

—Diez veces menos. Primero una etapa tosca y barata baja la tasa; después el filtro fino trabaja despacio.

### El reparto

```kotlin
class ChannelFilter(
  private val inputRateHz: Int,
  val outputRateHz: Int,
  cutoffHz: Double,
  tuneOffsetHz: Double = 0.0,
  taps: Int = 63
) {
  private val totalDecim =
    (inputRateHz / outputRateHz).coerceAtLeast(1)
  private val coarseDecim =
    (totalDecim / 2).coerceAtLeast(1)
  private val fineDecim =
    (totalDecim / coarseDecim).coerceAtLeast(1)
  private val midRateHz = inputRateHz / coarseDecim

  private val fir =
    designLowPass(taps, cutoffHz, midRateHz.toDouble())
  private val nTaps = fir.size
  private val ringI = DoubleArray(nTaps)
  private val ringQ = DoubleArray(nTaps)
  private var ringPos = 0
```

Para la captura automática:

```text
diezmado total   = 960 000 / 48 000 = 20
diezmado grueso  = 20 / 2 = 10
diezmado fino    = 20 / 10 = 2
tasa intermedia  = 960 000 / 10 = 96 000
```

### El peligro del plegado

—Si bajas a 96 000 sin cuidado, lo que esté cerca de 96 kHz **se pliega** y aparece cerca de cero, encima de tu canal. Es el **alias** del capítulo 1.

La etapa gruesa es, pues, un filtro además de un reductor. Su perfil es **triangular**: pondera poco los bordes de cada grupo y mucho el centro. El comentario dice que rechaza el plegado aproximadamente el doble, en decibelios, que un simple promedio.

```kotlin
// Order-2 sinc (triangular) coarse decimator: ~2x the
// alias rejection of a plain boxcar average.
private val triLen = 2 * coarseDecim
private val tri = DoubleArray(triLen) { j ->
  minOf(j + 1, triLen - j).toDouble() / (
    coarseDecim.toDouble() * coarseDecim
  )
}
private var accAi = 0.0
private var accAq = 0.0
private var accBi = 0.0
private var accBq = 0.0
private var coarseCount = 0
private var fineCount = 0
```

### Un triángulo calculado con dos acumuladores

El triángulo mide `2 × D` muestras, donde D es el diezmado grueso, pero sale un resultado cada D. Es decir, las ventanas se **solapan** a la mitad. En lugar de guardar las muestras y repasarlas, el código mantiene dos sumas en marcha:

- `accB` termina la ventana actual: ya recibió la mitad ascendente y ahora recibe la descendente.
- `accA` empieza la siguiente: recibe la mitad ascendente.

Al completar D muestras, se entrega `accB`, `accA` pasa a ser `accB`, y `accA` vuelve a cero. Cada muestra se toca dos veces, sin ningún búfer.

### El filtro fino y el búfer circular

El filtro fino necesita las últimas 95 muestras. En vez de desplazar todo un arreglo con cada llegada, usa un **búfer circular**: escribe en la posición `ringPos` y la avanza; al llegar al final, vuelve a cero.

Y solo calcula la suma de 95 productos cuando va a salir una muestra, una de cada dos. Calcular las que se van a tirar sería trabajo perdido. Esa es la esencia de un filtro **diezmador** eficiente.

### El proceso completo

Ya puedes leer la función entera.

```kotlin
@Synchronized
fun process(iqBytes: ByteArray): IqBlock {
  val pairs = iqBytes.size / 2
  val maxOut = pairs / totalDecim + 2
  if (outI.size < maxOut) {
    outI = DoubleArray(maxOut)
    outQ = DoubleArray(maxOut)
  }
  var n = 0
  var magSum = 0.0

  for (idx in 0 until pairs) {
    if (stepCount == 0) stepMixer()
    if (++stepCount == STEP) stepCount = 0

    // RTL-SDR bytes are centred on 127.4, not 128:
    // subtracting 128 leaves a fake DC carrier (~-48
    // dBFS) that FM captures and CW hears as a constant
    // tone.
    val rawI =
      BYTE_TO_FLOAT[iqBytes[2 * idx].toInt() and 0xff]
    val rawQ = BYTE_TO_FLOAT[
      iqBytes[2 * idx + 1].toInt() and 0xff
    ]

    val mi = rawI * oscCos - rawQ * oscSin
    val mq = rawI * oscSin + rawQ * oscCos
    val nc = oscCos * incCos - oscSin * incSin
    val ns = oscSin * incCos + oscCos * incSin
    oscCos = nc
    oscSin = ns
    phaseAcc += phaseInc
    // re-seed from exact phase to stop rounding drift
    if (++oscAge >= 4096) {
      oscAge = 0
      phaseAcc %= (2 * PI)
      oscCos = cos(phaseAcc)
      oscSin = sin(phaseAcc)
    }

    val k = coarseCount
    accAi += mi * tri[k]
    accAq += mq * tri[k]
    accBi += mi * tri[k + coarseDecim]
    accBq += mq * tri[k + coarseDecim]
    if (++coarseCount < coarseDecim) continue
    coarseCount = 0
    val ci = accBi
    val cq = accBq
    accBi = accAi
    accBq = accAq
    accAi = 0.0
    accAq = 0.0

    ringI[ringPos] = ci
    ringQ[ringPos] = cq
    ringPos =
      if (ringPos == nTaps - 1) 0 else ringPos + 1

    if (++fineCount < fineDecim) continue
    fineCount = 0

    var accI = 0.0
    var accQ = 0.0
    var p = if (ringPos == 0) nTaps - 1 else ringPos - 1
    for (t in 0 until nTaps) {
      val h = fir[t]
      accI += h * ringI[p]
      accQ += h * ringQ[p]
      p = if (p == 0) nTaps - 1 else p - 1
    }

    // Only needed when the channel overlaps the
    // dongle's own centre spike; with offset tuning it
    // must stay off, or it would also erase an
    // unmodulated carrier sitting on the channel.
    val nearCentre =
      kotlin.math.abs(currentOffsetHz) < 10_000.0
    val fi: Double
    val fq: Double
    if (nearCentre) {
      dcI += 0.0005 * (accI - dcI)
      dcQ += 0.0005 * (accQ - dcQ)
      fi = accI - dcI
      fq = accQ - dcQ
    } else {
      dcI = 0.0; dcQ = 0.0
      fi = accI
      fq = accQ
    }

    if (n < maxOut) {
      outI[n] = fi
      outQ[n] = fq
      magSum += sqrt(fi * fi + fq * fq)
      n++
    }
  }

  lastMagnitude =
    if (n > 0) (magSum / n).toFloat() else 0f
  return IqBlock(outI, outQ, n)
}
```

Observa además:

- `if (outI.size < maxOut)`: los arreglos de salida solo se vuelven a crear si se quedan cortos. En el bucle más caliente de la aplicación no se pide memoria nueva en cada bloque, lo que ahorra trabajo al recolector de basura.
- `IqBlock` lleva un campo `length`, porque el arreglo puede ser más grande que el contenido válido.
- `BYTE_TO_FLOAT` es la **tabla** de 256 entradas del capítulo 1, centrada en 127,4.
- `@Synchronized` impide que dos hilos procesen a la vez con la misma memoria.
- `lastMagnitude` es el promedio de `√(I² + Q²)`; de él salen el medidor de señal y un tipo de silenciador.

```kotlin
/**
 * A block of complex baseband samples; only the first
 * [length] entries are valid.
 */
class IqBlock(
  val i: DoubleArray,
  val q: DoubleArray,
  val length: Int
)
```
```kotlin
private val BYTE_TO_FLOAT =
  DoubleArray(256) { (it - 127.4) / 128.0 }
```

### El filtro de continua, solo cuando conviene

Si el canal está a menos de 10 kHz del centro del dongle, el pico de continua cae dentro, y se activa un seguidor lento que lo resta:

```text
media ← media + 0,0005 × (x − media)
salida = x − media
```

Es un filtro pasa altos de un solo polo. A 48 000 muestras por segundo, su corte ronda los 4 Hz:

```text
fc ≈ 0,0005 × 48 000 / (2π) ≈ 3,8 Hz
```

Lejos del centro se apaga. El comentario explica por qué: encendido, borraría también una **portadora sin modulación** colocada justo en el canal, que es precisamente lo que busca quien sigue una baliza.

## Escena 5: El examen del filtro

—Un filtro no se juzga por la intención —dijo la doctora—, sino por su **respuesta en frecuencia**: cuánto deja pasar de cada tono.

La propia clase sabe calcularla.

```kotlin
/**
 * Gain (dB, 0 = unity) of the whole filter chain for a
 * signal [freqHz] away from the channel centre.
 */
fun responseDb(freqHz: Double): Double {
  fun magnitude(h: DoubleArray, rate: Double): Double {
    var re = 0.0
    var im = 0.0
    var sum = 0.0
    for (n in h.indices) {
      val w = 2.0 * PI * freqHz * n / rate
      re += h[n] * cos(w)
      im -= h[n] * sin(w)
      sum += h[n]
    }
    return sqrt(re * re + im * im) / sum
  }
  val m = magnitude(
    tri, inputRateHz.toDouble()
  ) * magnitude(fir, midRateHz.toDouble())
  return 20.0 * kotlin.math.log10(m.coerceAtLeast(1e-9))
}
```

```kotlin
/**
 * Largest offset (Hz) up to which the chain stays
 * within [dropDb] of unity: the real flat width of the
 * I/Q.
 */
fun flatEdgeHz(dropDb: Double = 1.0): Double {
  var f = 0.0
  while (
    f + 50.0 < outputRateHz / 2.0 &&
      kotlin.math.abs(responseDb(f + 50.0)) <= dropDb
  ) f += 50.0
  return f
}
```
```kotlin
/**
 * Group delay of the whole (linear phase) chain, in
 * seconds.
 */
val groupDelaySec: Double get() = (
  2 * coarseDecim - 1
) / 2.0 / inputRateHz + (nTaps - 1) / 2.0 / midRateHz
```

La respuesta en una frecuencia se obtiene sumando los coeficientes, cada uno girado según esa frecuencia. Es la transformada de Fourier evaluada en un solo punto. `flatEdgeHz` avanza de 50 en 50 Hz mientras la respuesta no se aparte más de 1 dB. Ese número acompaña a cada grabación, para que quien la analice sepa hasta dónde es fiable.

### Los números del canal de 8 kHz

Evaluamos esta cadena, 960 kS/s, corte de 8 kHz y 95 tomas, con un programa aparte que reproduce las mismas fórmulas. Valores relativos al centro:

- 5 000 Hz: −0,06 dB.
- 7 000 Hz: −0,9 dB. Es el último paso dentro de 1 dB.
- 8 000 Hz: −6 dB.
- 10 000 Hz: −53 dB.
- 20 000 Hz: −69 dB.
- 60 000 Hz: −90 dB.

—El «corte» no es el punto donde la señal desaparece —observó Teseo—. Es donde ya cayó 6 dB. Lo plano termina antes, y lo rechazado empieza después.

### Retardo de grupo

Un filtro de coeficientes simétricos tiene **fase lineal**: retrasa todas las frecuencias lo mismo, sin deformar la señal. Ese retraso se calcula con la longitud de cada etapa.

```text
etapa gruesa: (2·10 − 1) / 2 / 960 000 ≈ 0,010 ms
etapa fina:   (95 − 1) / 2 / 96 000    ≈ 0,490 ms
total                                  ≈ 0,500 ms
```

Medio milisegundo. La aplicación lo descuenta al fechar las muestras grabadas.

### El enigma del decibelio escondido

La doctora puso sobre la mesa el comentario de `designLowPass`: «normalizado a ganancia unidad». Y el de `responseDb`: «0 = unidad».

—Dos declaraciones de ganancia unidad. Comprueba la etapa gruesa. Suma sus coeficientes con D = 10.

Teseo leyó la fórmula: `minOf(j + 1, triLen - j) / (D × D)`, para `j` de 0 a 19.

```text
pesos: 1,2,3,...,9,10, 10,9,...,3,2,1
suma de pesos = 2 × (1 + 2 + ... + 10) = 110
dividida entre D² = 100
ganancia = 1,10
```

—No es 1. Es 1,10.

—¿De dónde viene el error?

Teseo dibujó triángulos pequeños.

—Dividir entre D² es correcto para un triángulo con **un solo** vértice: 1, 2, ..., D, ..., 2, 1. Ese tiene 2D − 1 pesos y suma D². El del código tiene 2D pesos y **dos** vértices. Su suma es D × (D + 1).

```text
ganancia de la etapa gruesa = (D + 1) / D
D = 10 (automático, 960k a 48k):      1,10  → +0,8 dB
D = 16 (escucha, 1024k a 32k):        1,06  → +0,5 dB
D = 2  (FM ancha, 1024k a 256k):      1,50  → +3,5 dB
D = 6  (Meteor, 960k a 160k):         1,17  → +1,3 dB
```

—¿Y por qué `responseDb` no lo delató?

Teseo miró la última línea de `magnitude`.

—Divide el resultado entre la **suma de los propios coeficientes**. Normaliza justo lo que habría que medir. Por construcción, en cero hercios siempre responde 0 dB.

—El examinador corrige el examen con las respuestas del alumno. ¿Y las pruebas?

La prueba del canal exige, para un tono de amplitud 0,5, una salida entre 0,45 y 0,55.

```text
amplitud tras la tabla: 0,5 × 127 / 128 ≈ 0,496
por la ganancia 1,10:   ≈ 0,546
límite de la prueba:    0,55
```

—Pasa por cuatro milésimas.

### ¿Cuánto importa?

—No exageres el hallazgo. Clasifícalo.

- La forma del filtro no cambia: lo plano sigue plano y lo rechazado sigue rechazado.
- Un discriminador de FM ignora la amplitud. La voz suena igual.
- El medidor de señal marca de más: 0,8 dB en el puesto automático.
- La banda base grabada es un 10 % mayor de lo que indica su ganancia declarada.

—La corrección es dividir entre `D × (D + 1)`. Pero cambiaría las lecturas y la amplitud de las grabaciones nuevas respecto de las antiguas. Quien compare niveles entre versiones debe saberlo, y el expediente tendría que anotarlo.

> **Nota del arquitecto.** Hallazgo hecho al escribir este libro, por cálculo y con un programa que repite las fórmulas. El código del Códice sigue sin corregir.

> **Axioma del arquitecto.** Una comprobación que se normaliza con lo que comprueba no puede fallar. Mide contra una referencia externa.

## Escena 6: Las pruebas del canal

—A pesar de ese detalle, el filtro tiene exámenes que valen. Resumidos:

1. Un tono a −192 kHz, con el canal sintonizado allí, sale a plena amplitud.
2. Un tono 60 kHz más allá sale por debajo de 0,01.
3. Tras un cambio de 500 Hz sin reconstruir nada, el tono sigue saliendo entero.

—Cada una responde a una pregunta del usuario: ¿oigo lo mío?, ¿dejo fuera lo ajeno?, ¿sobrevivo al Doppler?

## Escena 7: Sacar la voz de la FM

—Tienes un canal limpio. ¿Dónde está la voz en una señal de FM?

—En la frecuencia instantánea. La amplitud no dice nada.

—¿Y qué es la frecuencia?

—La velocidad con que cambia la fase.

—Entonces mide cuánto **gira** el número complejo entre una muestra y la siguiente.

### El truco del conjugado

Restar dos ángulos calculados por separado tiene un problema: al pasar de +179° a −179°, la resta da un salto de 358°. Hay un camino mejor.

```text
d = x[n] · conjugado(x[n−1])

al multiplicar complejos, los ángulos se suman
el conjugado tiene el ángulo cambiado de signo
→ ángulo(d) = fase[n] − fase[n−1]

parte real: i·i_ant + q·q_ant
parte imag: q·i_ant − i·q_ant
fase = atan2(imag, real)
```

`atan2` devuelve siempre un valor entre −π y +π. La diferencia sale bien sin parches.

```kotlin
package com.hj8mec.radio.sensors.demod

import kotlin.math.PI
import kotlin.math.atan2

/**
 * FM discriminator operating on channel-filtered
 * complex baseband (see [ChannelFilter]) — it must run
 * *after* filtering, never on the raw wideband capture,
 * or it just captures whatever is loudest across the
 * whole span.
 *
 * Output scaling comes from the expected peak deviation
 * rather than a guessed constant: a discriminator
 * sample swings ±(2π·deviation/fs) radians at full
 * modulation, so that maps to full-scale audio.
 * [audioDecim] lets wideband FM discriminate at a high
 * rate and still emit audio at the player's rate.
 */
class FmDemodulator(
  inputRateHz: Int,
  deviationHz: Double,
  private val audioDecim: Int = 1
) {
  private val fullScalePhase =
    2.0 * PI * deviationHz / inputRateHz

  private var lastI = 0.0
  private var lastQ = 0.0
  private var accum = 0.0
  private var accumCount = 0

  fun process(block: IqBlock, out: ShortArray): Int {
    var n = 0
    for (idx in 0 until block.length) {
      val i = block.i[idx]
      val q = block.q[idx]

      // angle(x[n] · conj(x[n-1])) — instantaneous
      // frequency between consecutive samples
      val re = i * lastI + q * lastQ
      val im = q * lastI - i * lastQ
      lastI = i
      lastQ = q
      if (re == 0.0 && im == 0.0) continue
      val phase = atan2(im, re)

      accum += phase
      if (++accumCount < audioDecim) continue
      val avg = accum / accumCount
      accum = 0.0
      accumCount = 0

      val sample =
        (avg / fullScalePhase * Short.MAX_VALUE)
        .toInt()
        .coerceIn(
          Short.MIN_VALUE.toInt(),
          Short.MAX_VALUE.toInt()
        )
      if (n < out.size) out[n++] = sample.toShort()
    }
    return n
  }
}
```

### La escala

¿Cuánto vale la fase en la desviación máxima?

```text
fase por muestra = 2π × frecuencia / fs
escala completa  = 2π × desviación / fs
```

Con `fs = 48 000` y una desviación de 10 000 Hz, la escala completa es 1,31 radianes. Un tono con 3 000 Hz de desviación llega al 30 % del máximo, y eso es justo lo que comprueba una prueba del proyecto.

### El valor que no puede recortar

—El puesto automático usa 24 000 Hz de desviación para datos. Calcula la escala completa a 48 000.

```text
2π × 24 000 / 48 000 = π
```

Teseo levantó la vista.

—La escala completa es exactamente π. Y `atan2` no puede devolver más de π. Con esos dos números, el recorte es **imposible**.

—No es casualidad: 24 000 es la mitad de la tasa, la mayor frecuencia que se puede representar. Se sacrifica volumen a cambio de no destruir nunca una ráfaga de datos.

### FM ancha

La FM de radiodifusión ocupa unos 200 kHz. No cabe en un canal de 48 000 muestras por segundo. La cadena la discrimina a 256 000 y después promedia grupos de `audioDecim` fases hasta la tasa de audio.

—Ese divisor es entero —dijo la doctora—. ¿Qué pasa con audio a 32 000? ¿Y a 48 000?

```text
256 000 / 32 000 = 8      exacto
256 000 / 48 000 = 5,33   se queda en 5 → 51 200
```

—Con 48 000 saldrían más muestras de las que el altavoz consume.

—La pantalla que usa FM ancha es la escucha libre, a 32 000, donde la cuenta es exacta. En el catálogo no hay satélites con ese modo. Es una trampa **dormida**: aparecería si alguien usara FM ancha en el puesto de 48 000.

## Escena 8: AM, el sobre

—En amplitud modulada, la voz es la **envolvente**: la distancia del número complejo al origen.

```text
envolvente = √(I² + Q²)
```

—Y la portadora es el valor medio de esa distancia. Hay que restarlo.

```kotlin
package com.hj8mec.radio.sensors.demod

import kotlin.math.sqrt

/**
 * AM envelope detector on channel-filtered complex
 * baseband: |I+jQ| with a slow one-pole DC tracker to
 * strip the carrier, leaving the modulation.
 */
class AmDemodulator(private val gain: Float = 4.0f) {

  private var carrier = 0.0

  fun process(block: IqBlock, out: ShortArray): Int {
    var n = 0
    for (idx in 0 until block.length) {
      val i = block.i[idx]
      val q = block.q[idx]
      val envelope = sqrt(i * i + q * q)

      carrier += 0.002 * (envelope - carrier)
      val audio = envelope - carrier

      val sample = (audio * Short.MAX_VALUE * gain)
        .toInt()
        .coerceIn(
          Short.MIN_VALUE.toInt(),
          Short.MAX_VALUE.toInt()
        )
      if (n < out.size) out[n++] = sample.toShort()
    }
    return n
  }
}
```

La variable `carrier` es un promedio lento: se acerca a la envolvente un 0,2 % en cada muestra. Es el mismo filtro de un polo de antes, con otro coeficiente. A 48 000 muestras por segundo, su corte está cerca de 15 Hz: sigue los desvanecimientos de la portadora y no toca la voz.

La envolvente tiene una virtud: no le importa la frecuencia exacta ni la fase. Un error de sintonía pequeño no cambia el tono de la voz.

## Escena 9: La banda lateral, o el arte de la asimetría

—En **banda lateral única** no hay portadora. Solo se transmite un lado del espectro. En banda base, la superior queda en frecuencias **positivas** y la inferior en **negativas**.

—Frecuencias negativas.

—Con señales reales no tendrían sentido: +1000 y −1000 Hz serían indistinguibles. Con muestras complejas sí se distinguen: una gira en un sentido y la otra en el contrario.

—Para quedarme con la banda superior necesito un filtro que deje pasar +1000 y rechace −1000.

—Un filtro con coeficientes reales trata igual a los dos. Es **simétrico** por fuerza.

—Entonces los coeficientes deben ser **complejos**.

### Mover un filtro

La receta es la misma que movió la señal, aplicada ahora a los coeficientes. Se diseña un pasa bajos con la **mitad** del ancho deseado y se desplaza al centro de la banda.

```text
ancho a pasar:   300 a 2800 Hz
mitad del ancho: (2800 − 300) / 2 = 1250 Hz
centro:          (2800 + 300) / 2 = 1550 Hz
(para la banda inferior, centro = −1550)

h[n] = h_pb[n] · e^(j·2π·centro·n / fs)
```

—Un pasa bajos de ±1250 Hz, corrido 1550, cubre de +300 a +2800. Y nada del lado negativo.

```kotlin
package com.hj8mec.radio.sensors.demod

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

/**
 * USB / LSB / CW by complex bandpass filtering.
 *
 * The channel filter hands us complex baseband centred
 * on the (suppressed) carrier, so one sideband sits at
 * positive frequencies and the other at negative ones.
 * Passing only the wanted side with a *complex*
 * (asymmetric) bandpass and then taking the real part
 * gives the audio directly — content at +1 kHz becomes
 * a 1 kHz tone. That asymmetry is the whole trick of
 * SSB; a real/symmetric filter cannot separate the
 * sidebands.
 *
 * Coefficients are a real low-pass prototype of half
 * the passband width, frequency-shifted to the
 * sideband's centre: h[n] = h_lp[n]·e^(j2πfc·n/fs),
 * with fc negative for LSB. CW is the same path with a
 * narrow passband around an audible pitch.
 */
class SidebandDemodulator(
  sampleRateHz: Int,
  lowHz: Double,
  highHz: Double,
  upperSideband: Boolean,
  private val gain: Float = 6.0f,
  taps: Int = 127
) {
  private val hRe: DoubleArray
  private val hIm: DoubleArray
  private val nTaps: Int

  private val ringI: DoubleArray
  private val ringQ: DoubleArray
  private var ringPos = 0

  init {
    val halfWidth = (highHz - lowHz) / 2.0
    val centre = (highHz + lowHz) / 2.0 * (
      if (upperSideband) 1.0 else -1.0
    )
    val proto = designLowPass(
      taps, halfWidth, sampleRateHz.toDouble()
    )
    nTaps = proto.size
    hRe = DoubleArray(nTaps)
    hIm = DoubleArray(nTaps)
    for (n in 0 until nTaps) {
      val ang = 2.0 * PI * centre * n / sampleRateHz
      hRe[n] = proto[n] * cos(ang)
      hIm[n] = proto[n] * sin(ang)
    }
    ringI = DoubleArray(nTaps)
    ringQ = DoubleArray(nTaps)
  }

  fun process(block: IqBlock, out: ShortArray): Int {
    var n = 0
    for (idx in 0 until block.length) {
      ringI[ringPos] = block.i[idx]
      ringQ[ringPos] = block.q[idx]
      ringPos =
        if (ringPos == nTaps - 1) 0 else ringPos + 1

      // Only the real part of the complex convolution
      // is needed — that is the audio.
      var acc = 0.0
      var p =
        if (ringPos == 0) nTaps - 1 else ringPos - 1
      for (t in 0 until nTaps) {
        acc += hRe[t] * ringI[p] - hIm[t] * ringQ[p]
        p = if (p == 0) nTaps - 1 else p - 1
      }

      val sample = (acc * Short.MAX_VALUE * gain)
        .toInt()
        .coerceIn(
          Short.MIN_VALUE.toInt(),
          Short.MAX_VALUE.toInt()
        )
      if (n < out.size) out[n++] = sample.toShort()
    }
    return n
  }
}
```

### Solo la parte real

El audio es la parte real del resultado. Al multiplicar `(hr + j·hi)` por `(i + j·q)`, esa parte es:

```text
real = hr·i − hi·q
```

El código no calcula la parte imaginaria. Se ahorra la mitad del trabajo.

### El examen

Con el mismo programa de comprobación, para 127 tomas:

- A 1 000 y 1 550 Hz: 0 dB. El centro de la voz pasa entero.
- A 300 y 2 800 Hz: −6 dB, los bordes.
- La banda contraria a −300 Hz: −56 dB a 32 000 muestras por segundo, −46 dB a 48 000.
- A −1 000 Hz: más de 60 dB de rechazo en los dos casos.

—A 32 000 rechaza mejor cerca del centro —observó Teseo—. Las mismas 127 tomas abarcan más tiempo, y la rampa es más estrecha en hercios.

El modo **CW** tiene su propio demodulador, mucho más complejo. Es el protagonista del capítulo 9.

## Escena 10: El director de la cadena

La clase `AnalogDemodulator` reúne las piezas tras una sola puerta: entran bytes y sale audio.

> **Nota del arquitecto.** Ese diseño se llama patrón **fachada**. Las pantallas no saben cuántas etapas hay detrás.

### Parámetros y anchos de canal

```kotlin
/**
 * Channel filter widths, for narrow and wide
 * amateur-satellite signals.
 */
enum class ChannelBandwidth(
  val label: String, val cutoffHz: Double
) {
  NARROW("ESTRECHO 6k", 6_000.0),
  NORMAL("NORMAL 8k", 8_000.0),
  WIDE("ANCHO 12k", 12_000.0)
}
```
```kotlin
class AnalogDemodulator(
  private val sampleRateHz: Int = 1_024_000,
  val audioRateHz: Int = 32_000,
  /**
   * Peak FM deviation mapped to full-scale audio. Raise
   * it (e.g. 10 kHz) so data signals never clip.
   */
  private val fmDeviationHz: Double = 5_000.0,
  /**
   * Radio profile of a data satellite: when above 0,
   * the channel filter (and with it the recorded I/Q)
   * has this cut-off in every narrow mode, independent
   * of the audio mode.
   */
  private val iqCutoffHz: Double = 0.0,
  /**
   * CW with the channel centred on the carrier: only
   * the copy that feeds the CW chain is moved up by
   * this many Hz (the audible pitch). Leave 0 when the
   * tuning already includes the pitch.
   */
  private val cwShiftHz: Double = 0.0
```

### Lo que muestra hacia fuera

```kotlin
var mode: DemodMode = DemodMode.NFM
  private set

var bandwidth: ChannelBandwidth =
  ChannelBandwidth.NORMAL
  private set

/**
 * Where the wanted signal sits relative to the dongle's
 * centre frequency (user fine tuning).
 */
var tuneOffsetHz: Double = 0.0
  private set

/**
 * Squelch threshold, 0f = fully open. For FM this is
 * compared against the demodulated high-band noise (low
 * noise = carrier present); for AM/SSB against channel
 * level.
 */
var squelch: Float = 0f

/**
 * Mean channel magnitude of the last block, 0..1 —
 * drives the level meter.
 */
var signalLevel: Float = 0f
  private set

/**
 * Rough channel level in dB relative to full scale, for
 * display and scanning.
 */
val signalDb: Float
  get() = if (signalLevel <= 0f) -90f else (
    20.0 * log10(signalLevel.toDouble())
  ).toFloat()

/**
 * High-band noise after demodulation — the FM squelch
 * discriminant (lower = better signal).
 */
var noiseLevel: Float = 1f
  private set

var squelchOpen: Boolean = true
  private set

val audio = AudioProcessor(audioRateHz)

/**
 * When true, [rawAudio] holds the pre-filter audio of
 * the last [process] call.
 */
var captureRaw: Boolean = false
var rawAudio: ShortArray? = null
  private set

/**
 * When true, [baseband] holds the Doppler-corrected
 * complex baseband of the last block (interleaved I/Q,
 * 16-bit).
 */
var captureBaseband: Boolean = false
var baseband: ShortArray? = null
```

Muchas propiedades son `var` con `private set`: cualquiera puede leerlas, solo la clase escribe. `signalDb` es una propiedad **calculada**, sin memoria propia:

```text
dBFS = 20 × log10(magnitud media)
```

Y si la magnitud es cero devuelve −90, un suelo arbitrario que evita el logaritmo de cero.

### Tres salidas de la misma señal

- **`baseband`**: I y Q a 16 bits, ya corregidos de Doppler. Sirve para volver a demodular de otra forma.
- **`rawAudio`**: la salida del demodulador sin ningún retoque. Es lo que quieren los decodificadores externos.
- **El valor devuelto**: audio limpio, para el oído.

Las dos primeras solo se calculan si alguien las pide, con `captureBaseband` y `captureRaw`.

La banda base se multiplica por una ganancia **fija**, `BASEBAND_GAIN = 18`. Las muestras del canal son diminutas y, sin amplificarlas, guardarlas en 16 bits perdería detalle. El comentario del código cuenta que antes valía 24 y unos cientos de muestras por paso tocaban el límite.

```kotlin
/**
 * Fixed (never automatic) gain of the recorded I/Q.
 * Channel samples are tiny (noise ~ -45 dBFS); scale
 * them up so 16-bit storage keeps the detail.
 */
// 18 since 1.19 (was 24): a few hundred samples per
// pass touched the 16-bit limit. pass.json carries it
// as receiver.iq_gain.
const val BASEBAND_GAIN = 18.0
```

—¿Por qué fija y no automática? —preguntó la doctora.

—Porque con ganancia automática no podría comparar niveles dentro de la grabación. Un desvanecimiento quedaría borrado.

### Construir la cadena

```kotlin
/**
 * Cut-off of the channel low-pass in use (what limits
 * the recorded baseband).
 */
val channelCutoffHz: Double
  get() = if (
    iqCutoffHz > 0.0 && mode != DemodMode.WFM
  ) iqCutoffHz else when (mode) {
    DemodMode.CW -> 12_000.0
    DemodMode.USB, DemodMode.LSB -> 5_000.0
    DemodMode.WFM -> 100_000.0
    else -> bandwidth.cutoffHz
  }
```
```kotlin
private fun rebuild() {
  fm = null
  am = null
  sideband = null
  cw = null
  cwDecoder = null
  audio.reset()
  fine = if (mode == DemodMode.WFM) null
  else FineSpectrum(
    audioRateHz,
    if (mode == DemodMode.CW) 3_000.0 else 10_000.0
  )
  audio.agcMaxGain =
    if (mode == DemodMode.CW) 400.0 else 12.0
  audio.agcRelease =
    if (mode == DemodMode.CW) 0.00006 else 0.0008

  when (mode) {
    DemodMode.NFM -> {
      channel = ChannelFilter(
        sampleRateHz,
        audioRateHz,
        channelCutoffHz,
        tuneOffsetHz,
        taps = 95
      )
      fm = FmDemodulator(
        audioRateHz, deviationHz = fmDeviationHz
      )
    }
    DemodMode.WFM -> {
      // Wideband FM needs the whole ~200 kHz channel
      // intact, so it discriminates at a high
      // intermediate rate and decimates to audio
      // afterwards.
      channel = ChannelFilter(
        sampleRateHz, outputRateHz =
          256_000, cutoffHz = 100_000.0,
        tuneOffsetHz = tuneOffsetHz, taps = 31
      )
      fm = FmDemodulator(
        256_000,
        deviationHz = 75_000.0,
        audioDecim = 256_000 / audioRateHz
      )
    }
    DemodMode.AM -> {
      channel = ChannelFilter(
        sampleRateHz,
        audioRateHz,
        channelCutoffHz,
        tuneOffsetHz,
        taps = 95
      )
      am = AmDemodulator()
    }
    DemodMode.USB -> {
      channel = ChannelFilter(
        sampleRateHz,
        audioRateHz,
        channelCutoffHz,
        tuneOffsetHz,
        taps = 95
      )
      sideband = SidebandDemodulator(
        audioRateHz,
        300.0,
        2_800.0,
        upperSideband = true
      )
    }
    DemodMode.LSB -> {
      channel = ChannelFilter(
        sampleRateHz,
        audioRateHz,
        channelCutoffHz,
        tuneOffsetHz,
        taps = 95
      )
      sideband = SidebandDemodulator(
        audioRateHz,
        300.0,
        2_800.0,
        upperSideband = false
      )
    }
    DemodMode.CW -> {
      // Channel wide enough to find a drifting carrier;
      // the CW filter itself is much narrower. At least
      // 12 kHz cut-off so the recorded baseband (and a
      // 9k6 packet decoder on the same carrier) still
      // sees the whole GFSK signal; a data profile
      // (KOSTKA) widens it further with iqCutoffHz.
      channel = ChannelFilter(
        sampleRateHz,
        audioRateHz,
        channelCutoffHz,
        tuneOffsetHz,
        taps = 95
      )
      val demod = CwDemodulator(
        audioRateHz, toneHz = 700.0,
        bandwidthHz = when (bandwidth) {
          ChannelBandwidth.NARROW -> 250.0
          ChannelBandwidth.NORMAL -> 400.0
          ChannelBandwidth.WIDE -> 700.0
        }
      )
      val decoder = CwDecoder(audioRateHz) { text ->
        synchronized(cwBuffer) {
          cwBuffer.append(text);
          if (cwBuffer.length > 4000) cwBuffer.delete(
            0, 1000
          )
        }
      }
      demod.envelopeSink = {
        decoder.feed(it, demod.tracking)
      }
      demod.stationarySlopeHzS = stationarySlopeHzS
      cw = demod
      cwDecoder = decoder
    }
  }
}
```

`when` crea el filtro y el demodulador que corresponden a cada modo. Cada modo tiene su receta:

- **NFM y AM:** el corte lo elige el usuario, 6, 8 o 12 kHz.
- **WFM:** canal de 100 kHz a 256 000, filtro de 31 tomas.
- **USB y LSB:** canal de 5 kHz y después el filtro asimétrico.
- **CW:** canal de 12 kHz, para encontrar una portadora que se mueve y para que la grabación conserve una señal de datos en la misma frecuencia. En este modo, el selector de ancho elige el filtro de escucha: 250, 400 o 700 Hz.
- Si el satélite tiene **perfil de radio**, `iqCutoffHz` fija el ancho de la grabación con independencia del modo de audio.

Al reconstruir se borra el estado de la cadena de audio, para que la memoria de un modo no contamine al siguiente.

```kotlin
@Synchronized
fun setMode(newMode: DemodMode) {
  if (newMode == mode) return
  mode = newMode
  rebuild()
}
```

```kotlin
@Synchronized
fun setBandwidth(newBandwidth: ChannelBandwidth) {
  if (newBandwidth == bandwidth) return
  bandwidth = newBandwidth
  rebuild()
}
```

```kotlin
/**
 * [rateHzPerSec]: how fast the offset is changing
 * (Doppler rate); the mixer follows it sample by
 * sample.
 */
fun setTuneOffset(
  offsetHz: Double, rateHzPerSec: Double = 0.0
) {
  tuneOffsetHz = offsetHz
  // Glide: only the mixer phase step changes; filters,
  // discriminator and AGC keep their state.
  channel?.setTuneOffset(offsetHz, rateHzPerSec)
}
```

> **Nota del arquitecto.** El comentario de cabecera de la clase dice que cambiar de modo, ancho **o sintonía fina** reconstruye la cadena. Para la sintonía ya no es cierto: `setTuneOffset` solo mueve el mezclador, como explica su propio comentario. Otra frase que se quedó atrás cuando el código mejoró.

### Procesar un bloque

```kotlin
@Synchronized
fun process(iqBytes: ByteArray): ShortArray {
  val ch = channel ?: return ShortArray(0)
  val block = ch.process(iqBytes)
  signalLevel = ch.lastMagnitude
  gmsk?.process(block)
  // What the CW chain and the fine waterfall look at:
  // moved to the audible pitch when the I/Q is centred.
  val view = if (
    mode == DemodMode.CW && cwShiftHz != 0.0
  ) shifted(block) else block
  fine?.feed(view)

  if (audioBuf.size < block.length + 8) audioBuf =
    ShortArray(block.length + 8)
  val produced = when (mode) {
    DemodMode.NFM, DemodMode.WFM -> fm!!.process(
      block, audioBuf
    )
    DemodMode.AM -> am!!.process(block, audioBuf)
    DemodMode.USB, DemodMode.LSB -> sideband!!.process(
      block, audioBuf
    )
    DemodMode.CW -> cw!!.process(view, audioBuf)
  }

  baseband = if (captureBaseband) {
    val out = ShortArray(block.length * 2)
    for (k in 0 until block.length) {
      out[2 * k] =
        (block.i[k] * BASEBAND_GAIN * 32767.0)
        .toInt().coerceIn(-32768, 32767).toShort()
      out[2 * k + 1] =
        (block.q[k] * BASEBAND_GAIN * 32767.0)
        .toInt().coerceIn(-32768, 32767).toShort()
    }
    out
  } else null

  // Untouched demodulator output (no
  // band-pass/AGC/squelch) — what external decoders
  // want.
  rawAudio =
    if (captureRaw) audioBuf.copyOf(produced) else null

  // Always demodulate + measure, even while muted, so
  // the squelch and the scanner keep seeing the channel
  // instead of freezing on the last value.
  audio.process(audioBuf, produced)
  noiseLevel = audio.noise

  squelchOpen = when {
    squelch <= 0f -> true
    usesNoiseSquelch -> noiseLevel < squelch
    else -> signalLevel >= squelch * 0.2f
  }
  if (!squelchOpen) return ShortArray(0)

  return audioBuf.copyOf(produced)
}
```

El orden importa:

1. Filtrar el canal.
2. Entregar la banda base al decodificador de paquetes, si existe.
3. En CW con canal centrado, crear una copia desplazada al tono audible.
4. Demodular.
5. Guardar las copias para grabación.
6. Limpiar el audio y medir el ruido.
7. Decidir el silenciador.

El comentario de la medición dice: se demodula y se mide **siempre**, aunque no se escuche, para que el silenciador y los indicadores no se queden congelados.

```kotlin
private fun shifted(block: IqBlock): IqBlock {
  if (shiftI.size < block.length) {
    shiftI = DoubleArray(block.length);
    shiftQ = DoubleArray(block.length)
  }
  val inc = 2.0 * PI * cwShiftHz / audioRateHz
  for (k in 0 until block.length) {
    val c = cos(shiftPhase)
    val s = sin(shiftPhase)
    shiftI[k] = block.i[k] * c - block.q[k] * s
    shiftQ[k] = block.i[k] * s + block.q[k] * c
    shiftPhase += inc
    if (shiftPhase > 2.0 * PI) shiftPhase -= 2.0 * PI
  }
  return IqBlock(shiftI, shiftQ, block.length)
}
```
```kotlin
/**
 * Runs the GMSK/GFSK AX.25 decoder (9k6 by default, 4k8
 * or 2k4 too) on the channel signal; [sink] gets each
 * CRC-checked frame.
 */
fun enableFrameDecoder(
  baud: Int = 9_600, sink: (ByteArray) -> Unit
) = enableFrameDecoder(baud, 0.0, sink)
```

`enableFrameDecoder` está dos veces: es **sobrecarga**, el mismo nombre con distintos parámetros. La condición `audioRateHz % baud == 0` exige un número entero de muestras por símbolo: 48 000 sirve para 9 600, 4 800 y 2 400; 32 000 no sirve para 9 600.

Las demás propiedades de la clase, que exponen lecturas del seguidor de telegrafía y del espectro fino, son puertas de paso hacia los componentes del capítulo 9. El archivo completo está en el Códice.

### Dos silenciadores

```kotlin
squelchOpen = when {
  squelch <= 0f -> true
  usesNoiseSquelch -> noiseLevel < squelch
  else -> signalLevel >= squelch * 0.2f
}
if (!squelchOpen) return ShortArray(0)
```

—¿Por qué dos criterios distintos?

Teseo recordó cómo suena una FM sin portadora: un siseo fuerte.

—En FM, sin señal, el discriminador mide el giro de puro ruido y produce mucho siseo agudo. Al llegar una portadora, el siseo **baja**. Así que abro cuando el ruido es menor que el umbral. En AM y banda lateral, sin señal el canal casi no tiene energía; abro cuando la magnitud **sube**.

### El expediente de las grabaciones que encogen

—Observa la última línea. Con el silenciador cerrado, ¿qué devuelve?

—Un arreglo vacío. No silencio: **nada**.

—Sigue ese arreglo hasta una grabación.

Las pantallas solo escriben el audio si no está vacío.

—Los tramos silenciados **no se escriben**. El archivo no contiene un silencio en ese lugar: salta de una transmisión a la siguiente. Una grabación de diez minutos con el silenciador activo podría durar dos.

—¿Y en el expediente del puesto automático?

—`rawAudio` se copia antes del silenciador, así que el audio crudo conserva toda la duración. El audio limpio no. Si el silenciador se cierra, los dos archivos del mismo paso dejan de tener la misma duración y de estar alineados en el tiempo.

—Con el silenciador en cero, que es su valor inicial, no pasa nada. Si alguien quiere conservar la línea de tiempo, la grabación debería escribir ceros durante los tramos cerrados.

> **Nota del arquitecto.** Deducido leyendo el código; no se ha probado con una grabación en un teléfono.

## Escena 11: Pulir la voz

El último eslabón trabaja solo con audio. El comentario de la clase plantea el escenario: voz débil de un satélite y una antena conectada directamente al receptor, sin filtros físicos.

### Filtros que recuerdan su salida

Para el audio se usan filtros **IIR**, de respuesta infinita: cada salida depende de entradas **y de salidas anteriores**. Esa realimentación consigue filtros marcados con muy pocas operaciones. El precio: no tienen fase lineal y, mal diseñados, pueden volverse inestables.

El bloque elemental es el **biquad**, de segundo orden.

```text
y    = b0·x + z1
z1   = b1·x − a1·y + z2
z2   = b2·x − a2·y
```

Cinco coeficientes y dos números de memoria, `z1` y `z2`. Esa ordenación se llama **forma directa II transpuesta**, y se comporta bien con la aritmética de coma flotante.

```kotlin
package com.hj8mec.radio.sensors.demod

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

/**
 * Second-order IIR section (transposed direct form II),
 * with the standard RBJ cookbook designs. Cheap enough
 * to run per audio sample, which is where the
 * voice-band shaping happens.
 */
class Biquad(
  private val b0: Double,
  private val b1: Double,
  private val b2: Double,
  private val a1: Double,
  private val a2: Double
) {
  private var z1 = 0.0
  private var z2 = 0.0

  fun process(x: Double): Double {
    val y = b0 * x + z1
    z1 = b1 * x - a1 * y + z2
    z2 = b2 * x - a2 * y
    return y
  }

  fun reset() {
    z1 = 0.0
    z2 = 0.0
  }

  companion object {
    fun lowPass(
      freqHz: Double,
      sampleRateHz: Double,
      q: Double = 0.707
    ): Biquad {
      val w0 = 2 * PI * freqHz / sampleRateHz
      val c = cos(w0)
      val alpha = sin(w0) / (2 * q)
      val a0 = 1 + alpha
      return Biquad(
        b0 = ((1 - c) / 2) / a0,
        b1 = (1 - c) / a0,
        b2 = ((1 - c) / 2) / a0,
        a1 = (-2 * c) / a0,
        a2 = (1 - alpha) / a0
      )
    }

    fun highPass(
      freqHz: Double,
      sampleRateHz: Double,
      q: Double = 0.707
    ): Biquad {
      val w0 = 2 * PI * freqHz / sampleRateHz
      val c = cos(w0)
      val alpha = sin(w0) / (2 * q)
      val a0 = 1 + alpha
      return Biquad(
        b0 = ((1 + c) / 2) / a0,
        b1 = (-(1 + c)) / a0,
        b2 = ((1 + c) / 2) / a0,
        a1 = (-2 * c) / a0,
        a2 = (1 - alpha) / a0
      )
    }

    /**
     * Narrow band-reject — for killing a persistent
     * tone/heterodyne whistle by ear. [q] controls
     * notch width; higher q = narrower notch, less
     * collateral damage to voice.
     */
    fun notch(
      freqHz: Double,
      sampleRateHz: Double,
      q: Double = 8.0
    ): Biquad {
      val w0 = 2 * PI * freqHz / sampleRateHz
      val c = cos(w0)
      val alpha = sin(w0) / (2 * q)
      val a0 = 1 + alpha
      return Biquad(
        b0 = 1.0 / a0,
        b1 = (-2 * c) / a0,
        b2 = 1.0 / a0,
        a1 = (-2 * c) / a0,
        a2 = (1 - alpha) / a0
      )
    }
  }
}
```

### Las tres recetas

Las funciones del `companion object` usan las fórmulas de un recetario clásico de audio, el de Robert Bristow-Johnson:

```text
w0    = 2π · frecuencia / fs
alpha = sen(w0) / (2 · Q)
```

- **Pasa bajos** y **pasa altos**, con `Q = 0,707`: la respuesta más plana posible sin pico en el borde.
- **Muesca** (*notch*), con `Q = 8`: elimina una franja estrecha. Cuanto mayor es Q, más estrecha.

Son **funciones fábrica**: construyen un objeto ya configurado, con nombres que dicen lo que hace.

### La cadena de audio

```kotlin
package com.hj8mec.radio.sensors.demod

import kotlin.math.abs
import kotlin.math.sqrt

/**
 * Post-demodulation audio chain, aimed at weak
 * satellite voice heard through an antenna wired
 * straight into the SDR (no physical filtering at all —
 * it all has to happen here):
 *
 * - **Voice band-pass (300–3000 Hz)**: everything
 * outside the voice band is hiss. Cutting it is the
 * single biggest intelligibility win on a marginal
 * signal.
 * - **Notch filter**: a persistent single-tone
 * heterodyne/whistle (common with adjacent-channel
 * carriers or a slightly-off tuning) is more
 * distracting than broadband noise; a narrow reject
 * filter at the offending pitch removes it without
 * touching the rest of the band.
 * - **Noise-adaptive ducking**: instead of a hard
 * squelch (all-or-nothing), audio is smoothly
 * attenuated in proportion to the measured hiss level,
 * so a marginal signal stays audible without blasting
 * pure static the instant the carrier dips.
 * - **AGC**: satellite voice varies wildly between
 * stations; a slow AGC keeps it listenable without
 * riding the volume control.
 */
class AudioProcessor(private val sampleRateHz: Int) {

  private val hp =
    Biquad.highPass(300.0, sampleRateHz.toDouble())
  private val lp1 =
    Biquad.lowPass(3000.0, sampleRateHz.toDouble())
  private val lp2 =
    Biquad.lowPass(3000.0, sampleRateHz.toDouble())

  // Noise-squelch detector: energy well above the voice
  // band is almost pure noise.
  private val noiseHp1 =
    Biquad.highPass(6000.0, sampleRateHz.toDouble())
  private val noiseHp2 =
    Biquad.highPass(6000.0, sampleRateHz.toDouble())

  private var notch: Biquad? = null

  private var agcEnvelope = 0.0
  private var noiseLevel = 1.0
  private var duckGain = 1.0

  var bandPassEnabled = true
  var agcEnabled = true

  /**
   * Highest AGC gain. Weak narrow-band signals (CW)
   * leave the demodulator at -40 dBFS or lower; the old
   * fixed 12x cap left a KOSTKA pass at -20 dBFS rms
   * with all the quiet parts inaudible.
   */
  var agcMaxGain = 12.0
  var agcRelease = 0.0008
  var agcTarget = 0.25

  /**
   * Duck audio as hiss rises instead of hard-muting; 0
   * disables (matches old hard-squelch feel).
   */
  var noiseReductionStrength = 0.6f

  var notchFreqHz: Double = 1000.0
    set(value) {
      field = value
      if (notchEnabled) rebuildNotch()
    }

  var notchEnabled: Boolean = false
    set(value) {
      field = value
      if (value) rebuildNotch() else notch = null
    }

  private fun rebuildNotch() {
    notch =
      Biquad.notch(notchFreqHz, sampleRateHz.toDouble())
  }

  /**
   * Smoothed high-band noise level, 0 (quiet carrier)
   * .. ~1 (open squelch hiss).
   */
  val noise: Float
    get() = noiseLevel.toFloat()

  /**
   * Filters [samples] in place over [count] entries and
   * updates the noise estimate. Returns the RMS of the
   * processed audio.
   */
  fun process(samples: ShortArray, count: Int): Float {
    var noiseSum = 0.0
    var rmsSum = 0.0

    for (i in 0 until count) {
      var v = samples[i] / 32768.0

      // Noise estimate is taken pre-filtering, where
      // the hiss still exists.
      val n = noiseHp2.process(noiseHp1.process(v))
      noiseSum += n * n

      if (bandPassEnabled) {
        v = lp2.process(lp1.process(hp.process(v)))
      }
      notch?.let { v = it.process(v) }

      if (agcEnabled) {
        val a = abs(v)
        // Fast attack, slow release, so a sudden
        // transmission doesn't blast the listener.
        agcEnvelope += (
          if (a > agcEnvelope) 0.02 else agcRelease
        ) * (a - agcEnvelope)
        if (agcEnvelope > 1e-4) {
          v *= (agcTarget / agcEnvelope).coerceIn(
            0.2, agcMaxGain
          )
        }
      }

      if (noiseReductionStrength > 0f) {
        // Above ~0.15 normalized hiss there's rarely
        // anything worth hearing underneath; below
        // that, duck proportionally rather than
        // snapping to silent.
        val targetGain = (
          1.0 - (
            n.let {
              abs(it)
            } * 6.0 * noiseReductionStrength
          )
        ).coerceIn(0.05, 1.0)
        duckGain += (
          if (targetGain < duckGain) 0.05 else 0.002
        ) * (targetGain - duckGain)
        v *= duckGain
      }

      rmsSum += v * v
      samples[i] = (v * 32767.0).toInt()
        .coerceIn(-32768, 32767).toShort()
    }

    if (count > 0) {
      val noiseRms = sqrt(noiseSum / count)
      noiseLevel += 0.25 * (noiseRms - noiseLevel)
      return sqrt(rmsSum / count).toFloat()
    }
    return 0f
  }

  fun reset() {
    hp.reset(); lp1.reset(); lp2.reset()
    noiseHp1.reset(); noiseHp2.reset()
    notch?.reset()
    agcEnvelope = 0.0
    noiseLevel = 1.0
    duckGain = 1.0
  }
}
```

Los pasos, en orden, para cada muestra:

1. **Escalar** a un número entre −1 y 1.
2. **Medir el ruido** por encima de 6 kHz, con dos pasa altos en cascada, **antes** de filtrar. En esa zona no hay voz: casi todo es siseo.
3. **Banda de voz:** pasa altos a 300 Hz y dos pasa bajos a 3 000 Hz. Dos biquads seguidos dan una pendiente de cuarto orden. En 3 000 Hz, cada uno resta 3 dB y juntos restan 6.
4. **Muesca**, si está activa, para un silbido persistente.
5. **Control automático de ganancia.**
6. **Atenuación según el ruido.**
7. **Recortar** a 16 bits.

### El control de ganancia

La clase sigue la **envolvente** del audio con dos velocidades: sube deprisa (`0,02`) y baja despacio (`0,0008`).

```text
ganancia = objetivo / envolvente
limitada entre 0,2 y el máximo
```

—¿Por qué el ataque es rápido y la recuperación lenta?

—Si llega de repente una voz fuerte, hay que bajar la ganancia antes de que aturda. Si la voz hace una pausa, no conviene subirla enseguida, porque se amplificaría el ruido.

Las constantes de tiempo se calculan igual que antes:

```text
a 48 000 muestras por segundo
ataque:       1 / 0,02    = 50 muestras   ≈ 1 ms
recuperación: 1 / 0,0008  = 1250          ≈ 26 ms
en CW:        1 / 0,00006 ≈ 16 667        ≈ 0,35 s
```

El comentario de la clase llama «lento» a este control. En voz son unas decenas de milisegundos; lo verdaderamente lento es el ajuste de telegrafía.

El máximo es 12 normalmente y **400** en CW. El comentario da el motivo con una medida: con el tope de 12, una pasada de telegrafía débil quedaba a −20 dBFS de media, con las partes flojas inaudibles.

La condición `agcEnvelope > 1e-4` impide amplificar un silencio casi perfecto hasta convertirlo en un rugido.

### Atenuar en vez de cortar

En lugar de todo o nada, el audio se rebaja en proporción al siseo, con una ganancia que baja más deprisa de lo que sube. El suelo es 0,05: nunca se apaga del todo. Así una señal que va y viene sigue siendo audible.

### Propiedades que reaccionan

`notchFreqHz` y `notchEnabled` usan un `set` propio. La palabra `field` es el almacén de la propiedad. Al cambiar el valor, el filtro se reconstruye.

### El expediente del botón que funciona por casualidad

—La pantalla de escucha libre tiene botones que cambian `bandPassEnabled` y `notchEnabled` directamente —dijo la doctora—. ¿Cómo sabe Compose que debe redibujar el botón?

Teseo miró las declaraciones.

—No lo sabe. Son variables ordinarias, no estado de Compose.

—Pero el botón cambia de aspecto al pulsarlo mientras se recibe.

—Porque la misma pantalla lee valores que sí son estado, como el nivel de señal, y esos cambian con cada bloque. Al redibujarse por ellos, vuelve a leer también el botón.

—Funciona **de prestado**. El día que alguien aísle el medidor en un componente propio, como se hizo con la línea de la cascada, los botones podrían dejar de actualizarse. La forma sólida es que la pantalla guarde su propio estado y lo copie al procesador con un efecto, como ya hace con el modo y el ancho.

> **Nota del arquitecto.** Es una deducción sobre el modelo de redibujado del capítulo 6. No se ha reproducido en un teléfono.

## Lo aprendido

### Señal

- Filtrar y diezmar antes de demodular ahorra decibelios y evita la captura por emisoras ajenas.
- Un filtro FIR es una suma ponderada. Sinc, ventana y normalización dan un pasa bajos.
- La FM se obtiene del ángulo de `x[n]` por el conjugado de `x[n−1]`.
- La banda lateral necesita coeficientes complejos.
- Un biquad hace con cinco coeficientes lo que a un FIR le costaría muchas tomas.

### Programación

- Un oscilador recursivo se vuelve a sembrar para que no derive.
- La fase continua evita clics y errores.
- Los búferes circulares y reutilizados ahorran trabajo en el bucle caliente.
- Un objeto inmutable lleva juntos varios valores entre hilos.

### Hallazgos de este capítulo

- La etapa gruesa tiene ganancia `(D + 1) / D`, y `responseDb` la oculta.
- Con el silenciador activo, las grabaciones limpias pierden los huecos.
- Algunos botones de audio se actualizan sin ser estado de Compose.

## Ejercicios para la próxima guardia

1. ¿Cuántos decibelios de ruido de más deja pasar un canal de 100 kHz frente a uno de 16 kHz?
2. ¿Qué fase por muestra produce a 48 000 un tono de FM desviado 4 000 Hz? ¿Qué fracción de la escala es con 10 000 Hz de desviación máxima?
3. Escribe los pesos del triángulo para D = 3 y calcula la ganancia.
4. Para recibir la banda inferior entre 300 y 2 800 Hz, ¿cuál es el centro del filtro?
5. ¿Admite el decodificador de paquetes 4 800 baudios con audio a 32 000?

## Respuestas

1. `10 × log10(100 / 16)` ≈ 8 dB.
2. `2π × 4000 / 48000` ≈ 0,52 radianes. Es el 40 %.
3. 1, 2, 3, 3, 2, 1. Suman 12; entre 9 da 1,33, es decir, 4/3.
4. −1 550 Hz.
5. No: 32 000 entre 4 800 no es entero.

## En el próximo capítulo

La doctora encendió de nuevo a un solo autómata. Este no hablaba: silbaba una nota fija, y de vez en cuando la cortaba.

—Telegrafía —reconoció Teseo—. La señal más sencilla que existe.

—La más sencilla de enviar. Ahora enciendo otro, que silba otra nota, más fuerte, sin cortarla nunca. Tu receptor tiene que elegir.

—Elegirá la más fuerte.

—Y se equivocará. **Capítulo 9: El impostor más ruidoso**.

---

[← Anterior](07-los-cinco-puestos-de-escucha.md) · [Índice](README.md) · [Siguiente →](09-el-impostor-mas-ruidoso.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
