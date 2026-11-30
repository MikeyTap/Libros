[← Anterior](08-separar-una-voz-de-la-multitud.md) · [Índice](README.md) · [Siguiente →](10-bits-que-prueban-su-inocencia.md)

# Capítulo 9. El impostor más ruidoso

La doctora Valcárcel trajo al laboratorio un expediente más grueso que los anteriores.

—Este caso no se resolvió a la primera —advirtió—. Ni a la segunda. La receptora decía «enganchado», el indicador era verde, el tono sonaba limpio. Y durante buena parte de la pasada, lo que escuchaba **no era el satélite**.

—¿Era ruido?

—Peor. Era una señal verdadera, constante y fuerte. Solo que venía de la tierra.

## Escena 1: La señal más sencilla

La telegrafía, **CW** por *continuous wave*, es una portadora que se enciende y se apaga. Un punto dura una unidad; una raya, tres. El ritmo lo es todo.

—Toda su energía se concentra en unas decenas de hercios —dijo la doctora—. ¿Qué ventaja da eso?

Teseo recordó el capítulo anterior.

—Se puede filtrar muy estrecho. Y cuanto más estrecho el filtro, menos ruido entra.

—Por eso la telegrafía llega donde la voz no puede. ¿Y qué desventaja?

—Con un filtro estrecho, si me equivoco de frecuencia por poco, no oigo nada.

—Ese es el nudo. Para filtrar estrecho hay que saber **exactamente** dónde está la portadora, y la portadora del satélite no se está quieta: queda un resto de Doppler, el error del cristal del dongle y la deriva del transmisor.

### La cadena de escucha

El demodulador de CW hace tres cosas con cada muestra:

1. Lleva la portadora estimada, `carrierHz`, a cero.
2. Filtra estrecho I y Q.
3. Vuelve a subir la señal a un tono fijo de 700 Hz, para el oído.

—Fíjate en la consecuencia —dijo ella—. Aunque la portadora derive de 600 a 800 Hz, el oído siempre percibe 700.

```kotlin
fun process(block: IqBlock, out: ShortArray): Int {
  var n = 0
  for (idx in 0 until block.length) {
    val i0 = block.i[idx]
    val q0 = block.q[idx]

    ringI[ringPos] = i0
    ringQ[ringPos] = q0
    ringPos = (ringPos + 1) % fftSize
    if (++sinceFrame >= hop) {
      sinceFrame = 0; analyse()
    }

    // carrier -> 0 Hz
    val c = cos(mixPhase)
    val s = sin(mixPhase)
    mixPhase -= 2 * PI * carrierHz / sampleRateHz
    if (mixPhase < -2 * PI) mixPhase += 2 * PI
    val mi = i0 * c - q0 * s
    val mq = i0 * s + q0 * c
    var zi = mi
    var zq = mq
    for (st in 0 until stages) {
      zi = lpI[st].process(zi)
      zq = lpQ[st].process(zq)
    }
    var di = mi
    var dq = mq
    for (st in 0 until decStages) {
      di = decI[st].process(di);
      dq = decQ[st].process(dq)
    }
    val decEnv = Math.sqrt(di * di + dq * dq)
    decodeEnvelope = decEnv
    val env = Math.sqrt(zi * zi + zq * zq)
    lastEnvelope = env
    // 0 Hz -> steady pitch
    val ct = cos(tonePhase)
    val st2 = sin(tonePhase)
    tonePhase += 2 * PI * toneHz / sampleRateHz
    if (tonePhase > 2 * PI) tonePhase -= 2 * PI
    val v = zi * ct - zq * st2

    val sample = (v * Short.MAX_VALUE * gain).toInt()
      .coerceIn(
        Short.MIN_VALUE.toInt(), Short.MAX_VALUE.toInt()
      )
    if (n < out.size) out[n++] = sample.toShort()
    envelopeSink?.invoke(decEnv)
  }
  return n
}
```

—El paso 1 usa `carrierHz`, que otro mecanismo ajusta continuamente. Todo lo demás de la clase existe para calcular ese número.

—Bien visto. Este archivo ronda las setecientas líneas, y casi todas responden una sola pregunta: **¿dónde está el satélite?**

### Filtros en cascada

```kotlin
private val stages = 3
private val lpI: Array<Biquad>
private val lpQ: Array<Biquad>

init {
  // N identical 2nd-order sections: -3 dB point moves
  // to fc * (2^(1/N)-1)^(1/4)
  val stageFc = (bandwidthHz / 2.0) / Math.pow(
    Math.pow(2.0, 1.0 / stages) - 1.0, 0.25
  )
  lpI = Array(stages) {
    Biquad.lowPass(stageFc, sampleRateHz.toDouble())
  }
  lpQ = Array(stages) {
    Biquad.lowPass(stageFc, sampleRateHz.toDouble())
  }
}

// Narrow chain for the Morse decoder only. In field
// tests a 15 wpm beacon needs ~25 Hz of bandwidth, but
// the listening filter is 400 Hz wide, which puts 10-12
// dB more noise on the keying envelope and turned every
// character of the weaker half of the pass into
// garbage. The audio keeps its wide filter.
private val decStages = 3
private val decI: Array<Biquad>
private val decQ: Array<Biquad>

init {
  val fc = (DECODE_BW_HZ / 2.0) / Math.pow(
    Math.pow(2.0, 1.0 / decStages) - 1.0, 0.25
  )
  decI = Array(decStages) {
    Biquad.lowPass(fc, sampleRateHz.toDouble())
  }
  decQ = Array(decStages) {
    Biquad.lowPass(fc, sampleRateHz.toDouble())
  }
}

// --- carrier tracker ------------
```

Se encadenan tres secciones biquad iguales para obtener una caída más abrupta. Pero encadenar filtros estrecha el conjunto: si cada uno pierde 3 dB en su corte, tres juntos pierden 9 en ese punto. La fórmula del comentario compensa:

```text
fc de cada etapa = (ancho / 2) / (2^(1/N) − 1)^(1/4)

N = 3 → el divisor vale ≈ 0,714
ancho 400 Hz → cada etapa a 280 Hz
ancho  28 Hz → cada etapa a 19,6 Hz
```

Así los tres juntos pierden exactamente 3 dB a medio ancho del centro.

### El enigma de los caracteres basura

Hay **dos** juegos de filtros. Teseo preguntó por qué.

—Hubo una grabación de una baliza a 15 palabras por minuto —contó la doctora—. El audio se oía razonablemente, y sin embargo el decodificador de Morse imprimía basura en toda la mitad débil de la pasada. El filtro de escucha medía 400 Hz. ¿Qué velocidad de información tiene una señal de 15 palabras por minuto?

```text
duración del punto = 1200 / ppm en milisegundos
15 ppm → 80 ms → unos 12 cambios por segundo
```

—Muy lenta. Necesita unas pocas decenas de hercios.

—¿Cuánto ruido sobra entonces?

```text
10 × log10(400 / 28) ≈ 11,5 dB
```

—Más de once decibelios de ruido de más sobre la envolvente que el decodificador observa.

La solución fue separar caminos: el **oído** conserva 400 Hz, que son cómodos y tolerantes; el **decodificador** recibe su propia copia a 28 Hz.

> **Axioma del arquitecto.** Dos consumidores con necesidades distintas merecen dos caminos distintos.

—Pero un filtro de 28 Hz —observó Teseo— deja fuera la señal con un error de apenas 14.

—Exacto. Desde ese día, la precisión del seguidor dejó de ser un lujo.

## Escena 2: El expediente del impostor

La doctora expuso los hechos tal como los resume el comentario de la clase, a partir de pruebas de campo.

- La baliza buscada emite una ráfaga de unos 20 segundos cada tres minutos, aproximadamente, a 24 palabras por minuto.
- Llega con 34 a 39 dB-Hz, a ±150 Hz del tono previsto, y deriva 2 o 3 Hz por segundo.
- La corrección Doppler arrastra **toda** señal fija en tierra a través del canal, como una línea que barre entre 20 y 100 Hz por segundo.
- Algunas de esas señales de tierra son unos 20 dB más fuertes que el satélite.

—La primera versión se enganchaba a **la línea más fuerte**. Dicta tu veredicto.

Teseo no tardó.

—Elegirá siempre al impostor. Y no solo mientras barre. Con esa regla no hay forma de encontrar **nunca** al satélite si hay una interferencia fuerte al lado.

### ¿Qué es un dB-Hz?

—Antes de seguir, esa unidad. La potencia del ruido depende del ancho del filtro, así que decir «20 dB sobre el ruido» no significa nada sin decir en qué ancho. **C/N0** es la potencia de la portadora comparada con la del ruido en **un hercio**.

```text
SNR en un ancho B = C/N0 − 10 × log10(B)

34 dB-Hz en 28 Hz:  34 − 14,5 = 19,5 dB
34 dB-Hz en 400 Hz: 34 − 26   =  8 dB
```

### El arma del detective

—¿Qué distingue al impostor del satélite, además de la fuerza?

Teseo dibujó la banda. El programa corrige el Doppler moviendo el mezclador.

—Una señal que el satélite emite, corregida, se queda casi **quieta**. Una señal que ya estaba quieta en tierra, al restarle un Doppler que no tiene, se **mueve**. Y se mueve exactamente a la velocidad contraria a la corrección.

—Si el programa aplica un Doppler que cambia a `dD/dt`, ¿qué pendiente tiene el impostor?

```text
pendiente del impostor = −dD/dt
```

—Y ese número lo conozco **de antemano**, porque yo mismo aplico la corrección. No tengo que adivinar nada.

```kotlin
private fun isGroundSlope(slope: Double): Boolean {
  val st = stationarySlopeHzS
  return abs(st) > GROUND_SLOPE_MIN &&
    abs(slope - st) < GROUND_SLOPE_TOL
}
```

```kotlin
/**
 * Tighter version for the integrator, whose slope
 * estimate is much finer than a 3.5 s track's.
 */
private fun isGroundSlopeFine(slope: Double): Boolean {
  val st = stationarySlopeHzS
  return abs(st) > INTEG_GROUND_MIN &&
    abs(slope - st) < INTEG_GROUND_TOL
}
```

Es la variable `stationarySlopeHzS` que el puesto automático actualiza diez veces por segundo.

La función solo se atreve a acusar cuando la pendiente de tierra supera 5 Hz/s, y admite 2 Hz/s de tolerancia.

—¿Y si la pendiente es menor?

—Entonces tierra y satélite se parecen demasiado para distinguirlos. Ocurre cuando el Doppler cambia despacio: cerca de la salida y la puesta del satélite, o en pasos bajos.

—Anota también el otro caso. Con la corrección Doppler apagada, la pendiente vale cero y el detector no puede acusar a nadie.

## Escena 3: Seguir a muchos sospechosos a la vez

—El segundo error de la versión antigua fue seguir a un solo sospechoso. Ahora se abre una ficha para cada línea que aparece.

La señal se corta en tramas de 4096 muestras que avanzan de 2048 en 2048.

```text
ventana:     4096 / 48 000 ≈ 85 ms
paso:        2048 / 48 000 ≈ 42,7 ms
ancho de bin: 48 000 / 4096 ≈ 11,72 Hz
```

Cada trama pasa por la ventana de Hann y la FFT del capítulo 4. Después viene el método policial, en cinco pasos.

### Paso 1: medir el ruido sin que las señales estorben

```kotlin
// Noise reference: median power of +-2.8 kHz around the
// carrier.
val refLo = (-2800.0 / binHz).toInt()
val refHi = (2800.0 / binHz).toInt()
val ref = DoubleArray(refHi - refLo + 1)
for (k in ref.indices) ref[k] =
  power(re, im, (refLo + k + fftSize) % fftSize)
ref.sort()
val median = ref[ref.size / 2].coerceAtLeast(1e-30)
```

El nivel de ruido es la **mediana** de la potencia en una franja de ±2,8 kHz. La mediana ignora a las pocas líneas fuertes; una media se dejaría arrastrar por ellas. Es la misma idea que arregló la cascada saturada.

> **Nota del arquitecto.** El comentario dice «alrededor de la portadora». El código toma la franja alrededor de **cero hercios**. Como la portadora ronda los 700 Hz, queda dentro igualmente.

### Paso 2: encontrar picos y afinarlos

```kotlin
// All local maxima in the search window that clear the
// prominence threshold.
val lo = toneHz - searchHz
val count = (2 * searchHz / binHz).toInt() + 1
val b0 = (lo / binHz).toInt()
val peaks = ArrayList<DoubleArray>() // [freq, prom]
for (k in 0 until count) {
  val b = (b0 + k + fftSize) % fftSize
  val p = power(re, im, b)
  val pl = power(re, im, (b - 1 + fftSize) % fftSize)
  val pr = power(re, im, (b + 1) % fftSize)
  if (p < pl || p < pr) continue
  val prom = 10.0 * log10(p / median)
  if (prom < PROM_DB) continue
  val lm = Math.log(pl + 1e-30)
  val l0 = Math.log(p + 1e-30)
  val lr = Math.log(pr + 1e-30)
  val denom = lm - 2 * l0 + lr
  val off = if (denom != 0.0) (
    0.5 * (lm - lr) / denom
  ).coerceIn(-0.5, 0.5) else 0.0
  peaks.add(doubleArrayOf((b0 + k + off) * binHz, prom))
}
peaks.sortByDescending { it[1] }
```

Un pico es un bin mayor que sus dos vecinos que sobresale al menos 9 dB.

—Pero un bin mide casi 12 Hz —dijo Teseo—. Demasiado grueso para un filtro de 28.

—Mira las tres líneas con `Math.log`.

### La parábola de tres puntos

Si se toma el logaritmo de las potencias del pico y de sus dos vecinos, los tres puntos caen aproximadamente sobre una parábola. Su vértice indica la frecuencia con precisión **menor que un bin**.

```text
desvío = 0,5 × (izq − der) / (izq − 2·centro + der)
```

El resultado se limita entre −0,5 y +0,5: el vértice no puede estar más lejos que medio bin del mayor.

Un ejemplo. Si en logaritmos los tres valen 2, 5 y 4:

```text
desvío = 0,5 × (2 − 4) / (2 − 10 + 4)
       = 0,5 × (−2) / (−4)
       = +0,25 bin ≈ +2,9 Hz
```

El vértice se inclina hacia el vecino más alto.

### Paso 3: asignar cada pico a su ficha

```kotlin
private class Track(var freq: Double, val born: Long) {
  var lastHit = born
  var prom = 0.0
  val times = ArrayList<Double>()
  val freqs = ArrayList<Double>()
  val hitFrames = ArrayList<Long>()
  val proms = ArrayList<Double>()
  fun slope(): Double {
    val n = times.size
    if (n < 4) return 0.0
    val mx = times.sum() / n
    val my = freqs.sum() / n
    var num = 0.0
    var den = 0.0
    for (k in 0 until n) {
      num += (times[k] - mx) * (freqs[k] - my);
      den += (times[k] - mx) * (times[k] - mx)
    }
    return if (den > 1e-9) num / den else 0.0
  }
  fun predicted(nowSec: Double): Double {
    if (times.size < 6) return freq
    return freq + slope().coerceIn(-120.0, 120.0) * (
      nowSec - times.last()
    )
  }
}
```
```kotlin
// Associate peaks with tracks (strongest peak first),
// start new tracks for the rest.
val claimed = HashSet<Track>()
for (pk in peaks.take(10)) {
  var best: Track? = null
  var bestD = ASSOC_HZ
  for (t in tracks) {
    if (t in claimed) continue
    val d = abs(t.predicted(nowSec) - pk[0])
    if (d < bestD) { bestD = d; best = t }
  }
  val t = best
    ?: Track(pk[0], frameNo).also {
      if (tracks.size < 24) tracks.add(
        it
      ) else return@also
    }
  if (t !in tracks) continue
  claimed.add(t)
  t.freq = pk[0]
  t.prom = pk[1]
  t.lastHit = frameNo
  t.times.add(nowSec); t.freqs.add(pk[0]);
  t.hitFrames.add(frameNo); t.proms.add(pk[1])
  while (
    t.times.size > 0 &&
      nowSec - t.times[0] > TRACK_WINDOW_SEC
  ) {
    t.times.removeAt(0); t.freqs.removeAt(0);
    t.hitFrames.removeAt(0); t.proms.removeAt(0)
  }
}
tracks.removeAll {
  (frameNo - it.lastHit) * frameSec > MISS_DROP_SEC &&
    it !== lockedTrack
}
```

Cada ficha guarda los últimos 3,5 segundos de tiempos, frecuencias y prominencias. Su método `slope` ajusta una recta por **mínimos cuadrados**:

```text
pendiente = Σ (t − t̄)(f − f̄)
            ─────────────────
              Σ (t − t̄)²
```

Es la recta que minimiza la suma de los errores al cuadrado. `predicted` usa esa pendiente para adivinar dónde debería aparecer la línea ahora. Un pico se asigna a la ficha cuya predicción esté más cerca, a menos de 25 Hz.

—Se atiende primero el pico más fuerte —señaló Teseo—, y cada ficha solo puede reclamar uno por trama.

—Es una asignación **voraz**: no garantiza la mejor combinación global, pero es barata y suficiente aquí. Hay un tope de 24 fichas, y una ficha sin noticias durante 3 segundos se archiva, salvo la que esté enganchada.

### Paso 4: el juicio

```kotlin
// Decide whether a track is "the satellite".
val window = (TRACK_WINDOW_SEC / frameSec).toInt()
fun qualifies(t: Track): Boolean {
  if (
    (frameNo - t.born) * frameSec < LOCK_AFTER_SEC
  ) return false
  if (
    t.hitFrames.size < MIN_HIT_FRACTION * window
  ) return false
  // Noise alone throws up 9-11 dB bins now and then; a
  // real carrier shows a clearly stronger frame.
  if (
    (t.proms.maxOrNull() ?: 0.0) < QUALIFY_PROM_DB
  ) return false
  // A ground carrier drifts through the
  // Doppler-corrected channel at exactly -dD/dt; the
  // satellite does not.
  if (isGroundSlope(t.slope())) return false
  return abs(t.slope()) < MAX_SLOPE_HZ_S
```

Para declarar a una ficha «el satélite», debe cumplir **todo** esto:

1. Tener al menos 4 segundos de antigüedad.
2. Haber aparecido en un 20 % de las tramas de la ventana. La telegrafía está apagada buena parte del tiempo; no se le puede exigir presencia continua.
3. Haber mostrado al menos una trama con 15 dB. El ruido solo produce de vez en cuando picos de 9 a 11.
4. No barrer a la pendiente de tierra.
5. Derivar menos de 12 Hz por segundo.

—Entre las que aprueban, gana la más fuerte —dijo Teseo—. Pero ahora «la más fuerte» compite solo contra inocentes.

> **Axioma del arquitecto.** Primero descarta con propiedades que el impostor no puede falsificar. Después elige entre los que quedan.

### La puerta de salida y el cambio de ficha

```kotlin
val lt = lockedTrack
if (lt != null) {
  val gone = (
    frameNo - lt.lastHit
  ) * frameSec > RELEASE_AFTER_SEC
  val sweeping = abs(lt.slope()) > 2.5 * MAX_SLOPE_HZ_S
  if (gone || sweeping) {
    lockedTrack = null; locked = false;
    tracks.remove(lt)
  }
}
// A strong keyed carrier throws key-click sidebands
// that also qualify. If a clearly stronger steady line
// sits right next to the held one, the held one was a
// sideband (or noise): move over.
val held = lockedTrack
if (held != null) {
  val heldPeak = held.proms.maxOrNull() ?: 0.0
  val stronger = tracks.filter {
    it !== held && qualifies(it) &&
      abs(it.freq - held.freq) <= SWITCH_NEAR_HZ
  }
    .maxByOrNull { it.proms.maxOrNull() ?: 0.0 }
  if (
    stronger != null &&
      (
        stronger.proms.maxOrNull() ?: 0.0
      ) > heldPeak + SWITCH_MARGIN_DB
  ) {
    lockedTrack = stronger
    carrierHz = stronger.freq
    driftHzS = 0.0
    histT.clear(); histF.clear(); histW.clear();
    fit = null; outOfModel = 0
  }
}
if (lockedTrack == null) {
  val cand = tracks.filter { qualifies(it) }
    .maxByOrNull { it.proms.maxOrNull() ?: 0.0 }
  if (cand != null) {
    lockedTrack = cand; locked = true;
    carrierHz = cand.freq
    driftHzS = cand.slope().coerceIn(-3.0, 3.0)
```

La ficha enganchada se suelta si desaparece 4 segundos o si empieza a barrer a más de 30 Hz/s.

El segundo bloque resuelve un caso curioso. Una portadora fuerte que se enciende y se apaga produce a sus lados **chasquidos de manipulación**, líneas débiles que también pueden aprobar el examen. Si junto a la línea enganchada, a menos de 80 Hz, hay otra estable al menos 6 dB más fuerte, el seguidor se muda. La enganchada era una sombra.

—Seis decibelios de margen —dijo Teseo— evitan que dos líneas parecidas se turnen sin fin.

—Otra vez la histéresis.

## Escena 4: Mover el filtro con suavidad

—Ya sabes qué ficha es. ¿Copias su frecuencia en `carrierHz`?

—Cada trama.

—Una trama cortada por el principio o el final de un punto tiene el pico ensanchado y desplazado. El comentario habla de saltos de ±25 Hz en una portadora que se enciende, se apaga y se desvanece. Con un filtro de 28.

—Entonces el filtro se saldría de la línea una y otra vez.

### Nivel uno: el filtro alfa-beta

El primer método mantiene dos estados, posición y velocidad. En cada trama **predice** y después **corrige** un poco:

```text
predicción:  portadora += deriva × dt
error:       e = medida − portadora
corrección:  portadora += α × e          α = 0,10
             deriva    += β × e / dt     β = 0,0005
```

—Confía sobre todo en su predicción —dijo la doctora—. La medida solo la empuja un 10 %.

Es pariente del filtro de Kalman, pero con las ganancias fijas en lugar de calculadas.

Además:

- Solo se usan tramas que llegan a menos de 6 dB del máximo de la ficha.
- Un error mayor de 45 Hz es sospechoso: se aplica solo un 2 %.
- La deriva se limita a ±3 Hz/s.

### Nivel dos: el modelo de toda la pasada

—El desvío del satélite respecto del tono previsto —continuó— dibuja una curva suave a lo largo de la pasada. El comentario da un ejemplo: 609, luego 504, luego 574 Hz en 400 segundos. ¿Qué curva sencilla pasa por tres puntos así?

—Una parábola.

—Con muchos puntos medidos, ¿cómo eliges **la mejor** parábola?

### Mínimos cuadrados ponderados

Se busca `f = c0 + c1·u + c2·u²` que minimice la suma de los errores al cuadrado, cada uno multiplicado por un peso. La condición de mínimo conduce a un sistema de tres ecuaciones, las **ecuaciones normales**:

```text
S_j = Σ w · u^j           para j de 0 a 4
B_j = Σ w · f · u^j       para j de 0 a 2

│S0 S1 S2│   │c0│   │B0│
│S1 S2 S3│ · │c1│ = │B1│
│S2 S3 S4│   │c2│   │B2│
```

—¿Y por qué `u` y no el tiempo?

—Si usara segundos desde el arranque, `t⁴` sería un número gigantesco junto a unos. La aritmética perdería precisión. `u` es el tiempo relativo a ahora, dividido entre 100: queda entre −1,5 y 0.

Eso se llama **acondicionar** el problema.

```kotlin
private fun refit(now: Double) {
  val n = histT.size
  if (
    n < FIT_MIN_POINTS ||
      histT.last() - histT.first() < FIT_MIN_SPAN_SEC
  ) { fit = null; return }
  var keep = BooleanArray(n) { true }
  var coef: DoubleArray? = null
  for (pass in 0 until 2) {
    val s = DoubleArray(5)
    val b = DoubleArray(3)
    var kept = 0
    for (k in 0 until n) {
      if (!keep[k]) continue
      kept++
      val u = (histT[k] - now) / FIT_TIME_SCALE
      val w = histW[k]
      var p = 1.0
      for (j in 0..4) {
        s[j] += w * p;
        if (j < 3) b[j] += w * histF[k] * p; p *= u
      }
    }
    if (kept < FIT_MIN_POINTS) { fit = null; return }
    coef = solve3(s, b) ?: run { fit = null; return }
    if (pass == 0) {
      val res = DoubleArray(n) { k ->
        val u = (histT[k] - now) / FIT_TIME_SCALE
        histF[k] - (
          coef!![0] + coef!![1] * u + coef!![2] * u * u
        )
      }
      val sorted = res.indices.filter { keep[it] }
        .map { abs(res[it]) }.sorted()
      val mad = 1.4826 * sorted[sorted.size / 2]
      val lim = maxOf(3.0 * mad, FIT_MIN_REJECT_HZ)
      keep = BooleanArray(n) { abs(res[it]) <= lim }
    }
  }
  fit = coef
  fitT0 = now
}
```
```kotlin
private fun solve3(
  s: DoubleArray, b: DoubleArray
): DoubleArray? {
  val m = arrayOf(
    doubleArrayOf(s[0], s[1], s[2], b[0]),
    doubleArrayOf(s[1], s[2], s[3], b[1]),
    doubleArrayOf(s[2], s[3], s[4], b[2])
  )
  for (c in 0 until 3) {
    var piv = c
    for (r in c + 1 until 3) if (
      abs(m[r][c]) > abs(m[piv][c])
    ) piv = r
    if (abs(m[piv][c]) < 1e-9) return null
    val tmp = m[c]; m[c] = m[piv]; m[piv] = tmp
    for (r in 0 until 3) if (r != c) {
      val f = m[r][c] / m[c][c]
      for (k in c..3) m[r][k] -= f * m[c][k]
    }
  }
  return doubleArrayOf(
    m[0][3] / m[0][0],
    m[1][3] / m[1][1],
    m[2][3] / m[2][2]
  )
}
```

### Rechazar a los mentirosos

`refit` ajusta **dos veces**:

1. Ajusta con todos los puntos.
2. Calcula los residuos, la distancia de cada punto a la curva.
3. Estima la dispersión con la mediana de sus valores absolutos, multiplicada por 1,4826, que la hace comparable a una desviación típica.
4. Descarta lo que pase de tres veces esa dispersión, con un mínimo de 10 Hz.
5. Vuelve a ajustar.

—Un solo punto muy equivocado puede torcer una parábola —dijo Teseo—, porque los errores se elevan al cuadrado.

—Y la mediana no se deja torcer por él. Por eso se mide la dispersión con ella.

`solve3` resuelve el sistema por eliminación de **Gauss-Jordan** con **pivoteo parcial**: en cada columna elige como pivote el número de mayor valor absoluto. Si ni ese alcanza `1e-9`, el sistema es degenerado y devuelve `null`.

### Alimentar y obedecer

```kotlin
private fun feedModel(
  t: Double, f: Double, weight: Double
) {
  val model = fitAt(t)
  if (model != null) {
    if (abs(f - model) > FIT_GATE_HZ) {
      // A different line, or the offset really jumped
      // (user changed the tuning): forget the old curve
      // if it persists.
      if (++outOfModel > FIT_RESET_HITS) {
        histT.clear(); histF.clear(); histW.clear();
        fit = null; outOfModel = 0
      }
      return
    }
    outOfModel = 0
  }
  if (t - lastHistSec < FIT_MIN_SPACING_SEC) return
  lastHistSec = t
  histT.add(t); histF.add(f); histW.add(weight)
  while (
    histT.isNotEmpty() && t - histT[0] > FIT_HISTORY_SEC
  ) {
    histT.removeAt(0); histF.removeAt(0);
    histW.removeAt(0)
  }
  refit(t)
}
```

```kotlin
/**
 * Pulls the carrier along the fitted curve; false while
 * there is not enough history for a fit.
 */
private fun steerToModel(
  nowSec: Double, dt: Double
): Boolean {
  val f = fitAt(nowSec) ?: return false
  driftHzS = fitSlopeAt(nowSec).coerceIn(
    -MAX_DRIFT_HZ_S, MAX_DRIFT_HZ_S
  )
  carrierHz += driftHzS * dt
  carrierHz += FIT_PULL * (f - carrierHz)
  return true
}
```

`feedModel` es un portero:

- Un punto a más de 30 Hz de la curva se rechaza.
- Si llegan más de 80 rechazos seguidos, la curva se da por muerta y se olvida: la señal es otra, o alguien cambió la sintonía.
- Como mínimo medio segundo entre puntos, y solo 150 segundos de historia.
- No hay curva con menos de 14 puntos o menos de 25 segundos.

Los puntos del seguidor normal entran con un peso igual a su prominencia en decibelios, y solo si llegan a 17 dB. Los del detector débil, que verás enseguida, entran con peso 1. Las medidas claras pesan, por tanto, unas veinte veces más.

`steerToModel` no salta a la curva: sigue su pendiente y se acerca un 5 % por trama.

### Una duda que merece una prueba

Teseo leyó `feedModel` dos veces.

—La historia solo se recorta **cuando entra un punto nuevo**. Y solo se borra tras 80 rechazos. Supongamos que hay una curva ajustada, la señal desaparece varios minutos y después se engancha otra línea lejos de la curva, entre 15 y 17 dB.

—Sigue.

—Aprueba el examen, porque basta una trama de 15. Pero ninguna de sus tramas llega a 17, así que nunca alimenta al modelo, ni siquiera para ser rechazada. Y `steerToModel` devuelve verdadero mientras exista una curva. El filtro se iría hacia la prolongación de una parábola vieja, y no hacia la línea enganchada.

La doctora no respondió enseguida.

—Es un razonamiento correcto sobre las líneas que has leído. No sé si el caso se da en la práctica: exige una combinación concreta, y no lo hemos reproducido.

—¿Cómo lo comprobaría?

—Con una prueba sintética: una portadora fuerte en parábola, un silencio largo y una portadora entre 15 y 17 dB en otro sitio. Mide dónde termina `carrierHz`. Si el defecto existe, el remedio natural es caducar la curva cuando su último punto sea demasiado viejo.

> **Nota del arquitecto.** Duda surgida al escribir este capítulo. No está confirmada ni corregida.

## Escena 5: La señal que ninguna trama ve

—Siguiente expediente —dijo la doctora—. En unas pasadas reales hubo balizas tan débiles que el seguidor no las veía nunca. El comentario calcula que necesita una línea unos 15 dB sobre el ruido en **un** bin de una trama.

—Si no está en ninguna trama, no está.

—¿Seguro? Mira trescientas tramas a la vez.

### Por qué sumar ayuda

En un bin con solo ruido, la potencia de cada trama es aleatoria y muy irregular. Una portadora débil suma siempre un poco **en el mismo sitio**. Al promediar muchas tramas:

- el promedio del ruido se vuelve **liso**: sus fluctuaciones disminuyen aproximadamente con la raíz cuadrada del número de tramas independientes;
- el pequeño exceso de la portadora permanece.

```text
360 tramas × 42,7 ms ≈ 15,4 s
```

—Como las tramas se solapan, no son del todo independientes. Aun así, las fluctuaciones bajan varias veces, y una línea que no se distinguía en ninguna fila aparece con claridad.

—Pero si la portadora deriva, en 15 segundos cambia de bin.

—¿Y entonces?

—Hay que sumar **inclinado**. Para cada pendiente posible, desplazo cada fila antes de sumarla.

```text
para cada pendiente s de −5 a +5 Hz/s, paso 0,5:
   para cada fila de antigüedad k:
      desplazar  s × k × 42,7 ms / 11,72 Hz  bins
      sumar
```

—Veintiuna sumas, una por pendiente. En la correcta, la energía cae toda en un punto.

Es una **búsqueda en rejilla**, la misma idea que sirve para encontrar rectas en una imagen.

### Preparar las filas

Cada trama se guarda **normalizada**, de modo que el ruido tenga media 1.

```kotlin
// Keep this frame's normalised power (noise mean = 1)
// for the integrator. For exponentially distributed
// noise power the median is ln2 times the mean.
run {
  val row = rowRing[rowCount % INTEG_ROWS]
  val inv = (1.0 / (median / LN2)).toFloat()
  for (bi in 0 until integBins) row[bi] = power(
    re, im, (integLoBin + bi + fftSize) % fftSize
  ).toFloat() * inv
  rowCount++
  if (rowCount % INTEG_EVAL_FRAMES == 0) evalIntegrator(
    nowSec
  )
```

—¿Por qué se divide la mediana entre `LN2`?

—La potencia del ruido sigue una distribución **exponencial**. En ella, la mediana vale `ln 2` ≈ 0,693 veces la media. Dividir la mediana entre ese número recupera la media sin que las señales fuertes la contaminen.

El búfer `rowRing` es **circular**: la fila nueva sustituye a la más antigua.

### El examen estadístico

```kotlin
/**
 * Sums the last [INTEG_ROWS] frames along straight
 * drift lines (slopes -5..+5 Hz/s) and looks for a
 * narrow line standing out of the noise. Keeps the best
 * candidate, requires it to repeat before locking and
 * releases only after [WEAK_RELEASE_SEC] without it.
 */
private fun evalIntegrator(nowSec: Double) {
  val m = minOf(rowCount, INTEG_ROWS)
  if (m < INTEG_MIN_ROWS) return
  val lo = marginBins + 1
  val hi = integBins - marginBins - 2
  val w = weak
  // Where the held line should be now, as a bin (for
  // the hold test).
  val holdBin = if (w != null) Math
    .round(
      (w.freq + w.slope * (nowSec - w.measSec)) / binW
    )
    .toInt() - integLoBin else -1

  val acc = FloatArray(integBins)
  val sm = FloatArray(integBins)
  val tmp = FloatArray(hi - lo + 1)
  var bestZ = 0.0; var bestBin = -1;
  var bestSlope = 0.0; var bestExcess = 0.0
  var bestSm: FloatArray? = null; var bestMedian = 0.0
  var holdZ = 0.0; var holdB = -1; var holdSlope = 0.0;
  var holdExcess = 0.0

  var s = -INTEG_MAX_SLOPE
  while (s <= INTEG_MAX_SLOPE + 1e-9) {
    java.util.Arrays.fill(acc, 0f)
    for (k in 0 until m) {
      val row = rowRing[(rowCount - 1 - k) % INTEG_ROWS]
      val shift =
        Math.round(s * k * frameSec / binW).toInt()
      for (
        b in marginBins until integBins - marginBins
      ) acc[b] += row[b - shift]
    }
    val inv = 1f / (3f * m)
    for (b in lo..hi) sm[b] =
      (acc[b - 1] + acc[b] + acc[b + 1]) * inv
    for (b in lo..hi) tmp[b - lo] = sm[b]
    tmp.sort()
    val med = tmp[tmp.size / 2].toDouble()
    for (b in lo..hi) tmp[b - lo] =
      abs(sm[b] - med.toFloat())
    tmp.sort()
    val sigma = maxOf(1.4826 * tmp[tmp.size / 2], 1e-4)

    val ground = isGroundSlopeFine(s)
    for (b in lo..hi) {
      val z = (sm[b] - med) / sigma
      if (
        !ground && z > bestZ &&
          abs(s) <= INTEG_MAX_SLOPE
      ) {
        bestZ = z; bestBin = b; bestSlope = s;
        bestExcess = sm[b] - med; bestMedian = med
        bestSm = sm.copyOf()
      }
      // The held line must keep its own drift: a hold
      // on a ground carrier ends once its slope matches
      // -dD/dt.
      if (holdBin >= 0 &&
        abs(b - holdBin) <= HOLD_BINS && z > holdZ &&
        !ground &&
        abs(s - (w?.slope ?: s)) <= HOLD_SLOPE_TOL) {
        holdZ = z; holdB = b; holdSlope = s;
        holdExcess = sm[b] - med
      }
    }
    s += INTEG_SLOPE_STEP
  }

  if (w != null) {
    // A better, different line (clearly stronger and
    // away from the held one) replaces it.
    val betterElsewhere = bestBin >= 0 &&
      bestZ >= INTEG_Z_ACQ &&
      bestExcess >= INTEG_MIN_EXCESS &&
      bestZ > 1.5 * maxOf(holdZ, 1.0) &&
        abs(
          (integLoBin + bestBin) * binW - (
            w.freq + w.slope * (nowSec - w.measSec)
          )
        ) > 40.0
    if (isGroundSlopeFine(w.slope) || betterElsewhere) {
      weak = null; pending = null; pendingHits = 0;
      return
    }
    if (holdB >= 0 && holdZ >= INTEG_Z_HOLD) {
      w.freq =
        0.5 * w.freq + 0.5 * (integLoBin + holdB) * binW
      w.slope = 0.5 * w.slope + 0.5 * holdSlope
      w.measSec = nowSec
      w.excess = holdExcess
      w.lastConfirmSec = nowSec
    } else if (
      nowSec - w.lastConfirmSec > WEAK_RELEASE_SEC
    ) {
      weak = null
    }
    return
  }

  // Acquisition: strong enough, a narrow line (not a
  // plateau left by a smeared sweeper) and seen
  // repeatedly.
  var ok = bestBin >= 0 && bestZ >= INTEG_Z_ACQ &&
    bestExcess >= INTEG_MIN_EXCESS
  if (ok) {
    val sb = bestSm!!
    val side = maxOf(
      sb[maxOf(bestBin - NARROW_BINS, lo)],
      sb[minOf(bestBin + NARROW_BINS, hi)]
    ).toDouble()
    ok = (sb[bestBin] - side) >= 0.5 * (
      sb[bestBin] - bestMedian
    )
  }
  if (!ok) {
    if (pending != null && ++pendingMisses > 2) {
      pending = null; pendingHits = 0; pendingMisses = 0
    }
    return
  }
  val f = (integLoBin + bestBin) * binW
  val p = pending
  if (p != null) {
    val expect = p.freq + p.slope * (nowSec - p.measSec)
    if (abs(expect - f) <= PENDING_TOL_HZ) {
      pendingHits++
      pendingMisses = 0
    } else { pendingHits = 1; pendingMisses = 0 }
  } else { pendingHits = 1; pendingMisses = 0 }
  pending = Weak(f, bestSlope, nowSec, bestExcess)
  if (pendingHits >= INTEG_CONFIRMS) {
    weak = Weak(f, bestSlope, nowSec, bestExcess)
    pending = null; pendingHits = 0; pendingMisses = 0
  }
}
```

La función es larga. Léela como un tribunal con cuatro salas.

**Sala 1: puntuar.** Para cada pendiente, suma las filas, suaviza sobre tres bins y calcula para cada bin una **puntuación z**:

```text
z = (valor − mediana) / σ
σ = 1,4826 × mediana de |valor − mediana|
```

`z` dice cuántas dispersiones típicas sobresale un bin. Es otra vez la mediana como juez que no se deja sobornar.

**Sala 2: mantener.** Si ya había una línea, solo se la busca cerca de donde debería estar, a ±3 bins, y con una pendiente parecida. Basta `z ≥ 6`. Se suelta tras 10 segundos sin confirmación, o enseguida si aparece otra claramente mejor.

**Sala 3: adquirir.** Una línea nueva debe cumplir:

- `z ≥ 9`;
- un exceso mínimo de 0,40, para no engancharse a un accidente estadístico en un canal muy silencioso;
- ser **estrecha**: sobresalir claramente respecto de los bins situados a 6 de distancia. Un barrido emborronado forma una meseta;
- no tener pendiente de tierra.

**Sala 4: repetir.** Tres detecciones coherentes seguidas, a menos de 15 Hz de lo esperado.

—¿De dónde salen el 9 y el 6?

El comentario lo dice: de grabaciones de **puro ruido**, donde el máximo de toda la búsqueda queda entre 5 y 7, y de portadoras sintéticas inyectadas en ellas.

> **Axioma del arquitecto.** Un umbral se elige midiendo lo que produce la nada. Quien busca entre miles de casillas encontrará «algo» alto por puro azar.

### Del exceso a los dB-Hz

La constante `CN0_PER_EXCESS_HZ = 35,2` parece mágica. Teseo la reconstruyó.

```text
con ventana de Hann, en el bin del pico:
  exceso = C/N0 × N / (1,5 × fs)
  N / (1,5 × fs) = 4096 / 72 000 ≈ 0,0569

al promediar 3 bins de Hann
(pesos de potencia 0,25 · 1 · 0,25):
  factor medio = 1,5 / 3 = 0,5

exceso suavizado ≈ 0,0284 × C/N0
C/N0 ≈ exceso × 35,2
```

—Coincide —dijo, satisfecho.

—Una constante así debe llevar siempre su derivación o su origen. El código deja una línea de pista; ahora tienes la cuenta entera.

La estimación es un promedio **que incluye los silencios** de la manipulación.

### Aconsejar o gobernar

—¿Qué hace el programa con esa línea débil? —preguntó la doctora—. ¿Mueve el filtro hacia ella de inmediato?

El código distingue dos grados.

- **Candidata débil** (`weakLocked`): hay una línea. Se **informa**.
- **Enganche asistido** (`assisted`): la candidata tiene al menos 3 segundos de vida y deriva como mucho 1,5 Hz/s. Solo entonces **gobierna** el filtro.

El comentario conserva las dos lecciones que dieron origen a la regla. En una pasada real de un satélite, el detector débil lo situó con ±25 Hz durante 131 segundos sin ninguna línea falsa, mientras el seguidor por tramas solo lo sostuvo 231 de 402 segundos. Y en una prueba de campo siguió brevemente una línea de ruido que derivaba a −3,5 Hz/s mientras el satélite estaba quieto en otra parte.

> **Nota del arquitecto.** En la grabación de otra pasada, la de CAS-2T, el análisis no encontró el satélite en el I/Q. Aquella grabación sirvió para algo igualmente valioso: demostró que el detector también encuentra portadoras de tierra verdaderas. Por eso la pantalla dice «candidata» y no «satélite».

## Escena 6: Cuando la señal se calla

La telegrafía calla a menudo, y la señal se desvanece. El final del análisis decide qué hacer sin ella.

```kotlin
carrierHz = carrierHz.coerceIn(
  toneHz - INTEG_SEARCH_HZ, toneHz + INTEG_SEARCH_HZ
)
if (locked || assisted) lastTrackSec = nowSec
else if (nowSec - lastTrackSec < HOLDOVER_SEC) {
  // Holdover: the satellite's offset is a smooth curve,
  // so keep coasting along it for a while instead of
  // snapping back to the nominal pitch (the filter is
  // then already in the right place when the line
  // returns).
  if (!steerToModel(nowSec, dt)) carrierHz +=
    driftHzS * dt
} else {
  // drift back to the nominal pitch
  carrierHz += 0.03 * (toneHz - carrierHz)
  driftHzS *= 0.9
```

Hay tres situaciones:

1. **Hay enganche:** se recuerda el momento.
2. **Hace menos de 25 segundos que lo hubo:** se **navega por estima**. Sigue la curva o la última deriva.
3. **Hace más:** vuelve poco a poco al tono nominal de 700 Hz.

—El navegante sin estrellas sigue con su rumbo y su velocidad —dijo la doctora—. Durante un rato. Después reconoce que no sabe dónde está.

La portadora además nunca puede salir de 700 ± 600 Hz. El margen de ±600 se explica en las constantes: un error de 1 ppm del dongle ya son 435 Hz a 435 MHz.

### Todas las constantes

```kotlin
/**
 * Bandwidth of the decoder's own filter: about 1.7 x
 * the dot rate of a 15 wpm beacon, still fine up to ~25
 * wpm.
 */
const val DECODE_BW_HZ = 28.0
const val TRACK_ALPHA = 0.10
const val TRACK_BETA = 0.0005
const val SWITCH_NEAR_HZ = 80.0
const val SWITCH_MARGIN_DB = 6.0
const val FULL_FRAME_DB = 6.0
const val TRACK_GATE_HZ = 45.0
const val MAX_DRIFT_HZ_S = 8.0
const val ASSIST_AFTER_SEC = 3.0
const val ASSIST_ALPHA = 0.08
// only clearly visible frames feed the carrier model
const val HIST_PROM_DB = 17.0
const val FIT_HISTORY_SEC = 150.0
const val FIT_MIN_SPACING_SEC = 0.5
const val FIT_MIN_POINTS = 14
const val FIT_MIN_SPAN_SEC = 25.0
const val FIT_TIME_SCALE = 100.0
const val FIT_GATE_HZ = 30.0
const val FIT_RESET_HITS = 80
const val FIT_MIN_REJECT_HZ = 10.0
const val FIT_PULL = 0.05
const val ASSIST_GATE_HZ = 35.0
const val ASSIST_MAX_SLOPE = 1.5
const val ASSIST_BETA = 0.0015
const val HOLDOVER_SEC = 25.0
const val PROM_DB = 9.0
const val QUALIFY_PROM_DB = 15.0
const val ASSOC_HZ = 25.0
const val TRACK_WINDOW_SEC = 3.5
const val MISS_DROP_SEC = 3.0
const val MIN_HIT_FRACTION = 0.2
const val MAX_SLOPE_HZ_S = 12.0
const val LOCK_AFTER_SEC = 4.0
const val RELEASE_AFTER_SEC = 4.0

// Weak-carrier integrator
// +-600 Hz around the pitch (a 1 ppm dongle error alone
// is +-435 Hz at 435 MHz)
const val INTEG_SEARCH_HZ = 600.0
// below this -dD/dt a ground carrier cannot be told
// from the satellite
const val INTEG_GROUND_MIN = 1.5
const val INTEG_GROUND_TOL = 1.0
const val HOLD_SLOPE_TOL = 1.5
// room for the drift shear at the window edges
const val INTEG_MARGIN_HZ = 150.0
// ~15 s of 42.7 ms frames
const val INTEG_ROWS = 360
// start evaluating after ~5 s
const val INTEG_MIN_ROWS = 120
const val INTEG_EVAL_FRAMES = 12        // every ~0.5 s
const val INTEG_MAX_SLOPE = 5.0         // Hz/s
const val INTEG_SLOPE_STEP = 0.5
// noise alone peaks at z 5-7 over the whole search
const val INTEG_Z_ACQ = 9.0
const val INTEG_Z_HOLD = 6.0
// avoids locking on a statistical blip in a very quiet
// channel
const val INTEG_MIN_EXCESS = 0.40
// consecutive consistent detections (~1.5 s)
const val INTEG_CONFIRMS = 3
const val PENDING_TOL_HZ = 15.0
const val HOLD_BINS = 3
const val NARROW_BINS = 6
const val WEAK_RELEASE_SEC = 10.0
const val GROUND_SLOPE_MIN = 5.0
const val GROUND_SLOPE_TOL = 2.0
private const val LN2 = 0.6931471805599453
// 3-bin average of a carrier's excess -> average C/N0
// in Hz (Hann bins: peak bin power = C/N0 * N/(1.5
// fs)).
const val CN0_PER_EXCESS_HZ = 35.2
```

—Son muchas —dijo Teseo.

—Cada una es una decisión. Al menos tienen nombre y están juntas. El riesgo es otro: ajustadas con unas pocas grabaciones, pueden estar demasiado adaptadas a ellas. Por eso las pruebas usan señales sintéticas con ruido, y por eso conviene seguir guardando pasadas nuevas para comprobarlas.

## Escena 7: Las pruebas del impostor

El archivo `CwDemodulatorTest.kt` fabrica señales con un generador de números aleatorios de semilla fija, de modo que cada ejecución ve el mismo ruido. Comprueba:

1. Una portadora a 850 Hz se engancha, y la salida suena a 700.
2. Una que deriva 5 Hz/s durante 40 segundos no se pierde.
3. Una de 18 dB-Hz no la ve el seguidor por tramas, pero sí el integrador.
4. Esa misma línea se sigue con enganche asistido, y el puro ruido no.
5. Con una portadora manipulada, débil y en parábola, el error medio del filtro queda por debajo de 12 Hz.
6. El puro ruido no produce enganche.

—Las pruebas 4 y 6 son tan importantes como las demás —señaló Teseo—. Comprueban que **no** se encuentra lo que no existe.

—Un detector que siempre encuentra algo aprueba todas las pruebas positivas. Es inútil.

## Escena 8: Leer el Morse

El envolvente estrecho llega a un segundo especialista, que no sabe nada de frecuencias. Solo mide **cuánto duran** los encendidos y los apagados.

```kotlin
class CwDecoder(
  private val sampleRateHz: Int,
  private val onText: (String) -> Unit
) {
  private val frameLen = sampleRateHz / FRAMES_PER_SEC
  private val frameMs = 1000.0 / FRAMES_PER_SEC
  private var acc = 0.0
  private var accN = 0

  private val ring = DoubleArray(6 * FRAMES_PER_SEC)
  private var ringPos = 0
  private var ringCount = 0
  private var sinceStats = 0
  private var lo = 0.0
  private var hi = 0.0
  private var s1 = 0.0
  private var s2 = 0.0

  private var on = false
  private var run = 0
  private var dotMs = 60.0
  private val pending = StringBuilder()
  private var spaceEmitted = true
```

### Reducir y suavizar

El envolvente llega a 48 000 valores por segundo. El decodificador los promedia en **200 tramas por segundo**, una cada 5 ms, y las suaviza con las dos anteriores. Un punto de 80 ms ocupa 16 tramas: resolución de sobra.

```kotlin
fun feed(envelope: Double, gate: Boolean) {
  acc += envelope
  if (++accN < frameLen) return
  val e = acc / accN
  acc = 0.0
  accN = 0
  frame(e, gate)
}
```

```kotlin
private fun frame(e: Double, gate: Boolean) {
  val sm = (e + s1 + s2) / 3.0
  s2 = s1
  s1 = e
  ring[ringPos] = sm
  ringPos = (ringPos + 1) % ring.size
  if (ringCount < ring.size) ringCount++
  if (
    ++sinceStats >= 40 && ringCount >= FRAMES_PER_SEC
  ) {
    sinceStats = 0
    val a = ring.copyOf(ringCount)
    a.sort()
    lo = a[(ringCount * 0.20).toInt()]
    hi = a[
      (ringCount * 0.90).toInt()
        .coerceAtMost(ringCount - 1)
    ]
  }

  val span = hi - lo
  val usable =
    gate && lo > 0.0 && hi > MIN_KEY_RATIO * lo
  val onThr = lo + 0.55 * span
  val offThr = lo + 0.35 * span
  val next = if (!usable) false else if (
    on
  ) sm > offThr else sm > onThr

  if (next == on) {
    run++
    if (!on) spaceTick()
  } else {
    if (on) markEnded() else spaceTick()
    on = next
    run = 1
  }
}
```

### Un umbral que se adapta

—¿Qué nivel separa «encendido» de «apagado»?

—Depende de la fuerza de la señal, que cambia.

Cada 0,2 segundos se ordenan los últimos 6 segundos de envolvente y se toman dos **percentiles**:

- `lo`, el percentil 20: el nivel del ruido con la llave arriba;
- `hi`, el percentil 90: el nivel con la llave abajo.

```text
umbral para encender = lo + 0,55 × (hi − lo)
umbral para apagar   = lo + 0,35 × (hi − lo)
```

Dos umbrales distintos: **histéresis**, por tercera vez en este libro.

Y una compuerta: si `hi` no llega a 3,6 veces `lo`, no se imprime nada. El comentario explica que el ruido solo ya da una proporción cercana a 1,6. Tampoco se imprime sin enganche de portadora: sin él, la envolvente es ruido.

> **Axioma del arquitecto.** Un decodificador que habla cuando no hay señal enseña a su usuario a no creerle nunca.

### De duraciones a letras

```kotlin
private fun markEnded() {
  val ms = run * frameMs
  if (ms < maxOf(22.0, 0.4 * dotMs)) return // glitch
  val dash = ms > 2.0 * dotMs
  pending.append(if (dash) '-' else '.')
  dotMs = (
    0.7 * dotMs + 0.3 * (if (dash) ms / 3.0 else ms)
  ).coerceIn(30.0, 150.0)
  spaceEmitted = false
  if (pending.length > 7) flushChar()
}
```

```kotlin
private fun spaceTick() {
  val ms = run * frameMs
  if (
    pending.isNotEmpty() && ms > 2.2 * dotMs
  ) flushChar()
  if (
    !spaceEmitted && pending.isEmpty() &&
      ms > 5.0 * dotMs
  ) {
    emit(" ")
    spaceEmitted = true
  }
}
```
```kotlin
private fun flushChar() {
  val c = MORSE[pending.toString()] ?: '?'
  pending.clear()
  emit(c.toString())
}
```

```kotlin
private fun emit(s: String) {
  text.append(s)
  if (text.length > 4000) text.delete(0, 1000)
  onText(s)
}
```

```kotlin
/**
 * Estimated keying speed in words per minute (PARIS).
 */
val wpm: Double get() = 1200.0 / dotMs
```

Las reglas, en unidades de la duración del punto:

- Un encendido más corto que 22 ms, o que 0,4 puntos, es un chispazo y se ignora.
- Si dura más de 2 puntos es **raya**; si no, **punto**.
- Un silencio de más de 2,2 puntos cierra la **letra**.
- Uno de más de 5 puntos añade un **espacio**.

En el Morse ideal las pausas son de 1, 3 y 7 unidades. Los umbrales, 2,2 y 5, caen entre ellas con margen.

### Aprender la velocidad

Nadie le dice al decodificador la velocidad. La aprende con un promedio que se actualiza tras cada marca:

```text
punto ← 0,7 × punto + 0,3 × observado
(de una raya se observa duración / 3)
limitado entre 30 y 150 ms
```

Esos límites equivalen a entre 40 y 8 palabras por minuto. La fórmula `1200 / punto` usa la palabra de referencia **PARIS**, que mide 50 unidades.

### La tabla

La tabla `MORSE` es un `Map<String, Char>`: de una cadena de puntos y rayas a su carácter. `MORSE[clave] ?: '?'` devuelve un signo de interrogación si la secuencia no existe.

—No adivina la letra más parecida —observó Teseo.

—Muestra que no entendió. Una secuencia de más de 7 símbolos se cierra por fuerza: no hay carácter tan largo en la tabla.

```kotlin
companion object {
  const val FRAMES_PER_SEC = 200
  /**
   * key-down level vs noise floor needed before
   * anything is printed (noise alone sits near 1.6).
   */
  const val MIN_KEY_RATIO = 3.6

  val MORSE: Map<String, Char> = mapOf(
    ".-" to 'A', "-..." to 'B', "-.-." to 'C', "-.." to
      'D', "." to 'E', "..-." to 'F',
    "--." to 'G', "...." to 'H', ".." to 'I', ".---" to
      'J', "-.-" to 'K', ".-.." to 'L',
    "--" to 'M', "-." to 'N', "---" to 'O', ".--." to
      'P', "--.-" to 'Q', ".-." to 'R',
    "..." to 'S', "-" to 'T', "..-" to 'U', "...-" to
      'V', ".--" to 'W', "-..-" to 'X',
    "-.--" to 'Y', "--.." to 'Z',
    "-----" to '0', ".----" to '1', "..---" to
      '2', "...--" to '3', "....-" to '4',
    "....." to '5', "-...." to '6', "--..." to
      '7', "---.." to '8', "----." to '9',
    ".-.-.-" to '.', "--..--" to ',', "..--.." to
      '?', "-..-." to '/', "-...-" to '=',
```

La prueba del decodificador genera el Morse de una llamada, lo desplaza a 780 Hz, le añade deriva y ruido, lo pasa por el seguidor **y** por el decodificador, y exige que el indicativo de la baliza aparezca en el texto. Es una prueba **de extremo a extremo**.

### La baliza que habla en números

Algunos satélites envían su estado en telegrafía con un formato conocido.

```kotlin
package com.hj8mec.radio.sensors.demod

/**
 * KOSTKA's CW beacon: "DE OK0KST = U<n>R<n>T<n>P<n>
 * AR". U = total minutes powered, R = radio resets, T =
 * microcontroller °C, P = power-amplifier °C.
 *
 * Only a complete group closed by AR is read, so a
 * half-decoded number is never reported. The team has
 * not said how negative temperatures are sent, so a
 * temperature is kept as the characters received and
 * gets a numeric value only when it is a plain
 * (optionally "-" prefixed) number.
 */
object KostkaBeacon {

  data class Reading(
    val uptimeMin: Long,
    val radioResets: Int,
    val mcuTemp: String,
    val paTemp: String
  ) {
    val mcuTempC: Int? get() = mcuTemp.toIntOrNull()
    val paTempC: Int? get() = paTemp.toIntOrNull()
    fun summary(): String =
      "uptime $uptimeMin min, radio resets " +
        "$radioResets, MCU $mcuTemp °C, PA $paTemp " +
        "°C"
  }

  // "AR" arrives either as two letters or, sent as the
  // prosign, as '+'.
  private val PATTERN = Regex(
      """U ?(\d{1,9}) ?R ?(\d{1,6}) ?T""" +
      """ ?([-A-Z]?\d{1,3}) ?P ?([-A-Z]?\d{1,3})""" +
      """ ?(?:AR|\+)"""
  )

  /** The latest complete beacon in [text], or null. */
  fun parse(text: String): Reading? = PATTERN
    .findAll(text).lastOrNull()?.destructured
    ?.let { (u, r, t, p) ->
    Reading(u.toLong(), r.toInt(), t, p)
  }
}
```

La **expresión regular** describe el patrón: una `U` y su número, una `R`, una `T`, una `P` y el cierre. Los paréntesis capturan cada valor y `destructured` los reparte en `u`, `r`, `t` y `p`.

Dos decisiones prudentes:

- Solo se lee un grupo **completo**, cerrado por `AR`. Un número a medias nunca se presenta como dato.
- No se sabe cómo envía el satélite las temperaturas negativas. Así que la temperatura se conserva **como texto**, y solo se convierte a número cuando es un número claro.

—`toIntOrNull` otra vez —dijo Teseo—. Cuando no se sabe, `null`.

## Escena 9: La cascada que muestra la prueba

—Todo detective quiere ver la escena del crimen. La cascada ancha abarca 960 kHz, con casi 940 Hz por bin. ¿Se vería una baliza de unas decenas de hercios?

—Quedaría diluida en un solo bin junto a mucho ruido.

La **cascada fina** mira solo el canal ya corregido, con bins de unos 6 Hz.

```text
48 000 / 8192 ≈ 5,86 Hz por bin
```

En ella, dice el comentario, el satélite aparece como una línea casi **vertical** en su marca, y cada portadora de tierra como una **curva** que cruza. Es la misma prueba que usa el detector, puesta ante los ojos del operador.

```kotlin
package com.hj8mec.radio.sensors.demod

import com.hj8mec.radio.sensors.FFT
import java.util.concurrent.atomic.AtomicReference
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.log10

/**
 * Narrow, high-resolution spectrum of the
 * Doppler-corrected channel, for the "fine waterfall".
 *
 * The wide waterfall covers 960 kHz with ~940 Hz per
 * bin, which can never show a CW beacon (a few tens of
 * Hz wide). This one looks at +-[spanHz] of the channel
 * after the software Doppler tuner with ~6 Hz bins, so:
 * - the satellite shows as a steady vertical line at
 * its pitch marker,
 * - every stationary ground carrier shows as a curve
 * sweeping across (its slope is -dD/dt), which is how a
 * weak recording has to be examined. Averaging a few
 * frames per row and taking the maximum of the bins
 * that fall in one pixel keeps narrow lines visible
 * (SkyRoof's idea of heavily oversampled spectra: far
 * better narrowband sensitivity than a coarse FFT).
 *
 * Rows are 0..1 values ready for
 * [com.hj8mec.radio.ui.components.WaterfallState.
 * pushSpectrum], on the same
 * [com.hj8mec.radio.sensors.WaterfallScale] as the wide
 * waterfall.
 */
class FineSpectrum(
  private val sampleRateHz: Int,
  private val spanHz: Double,
  private val columns: Int = 160
) {
  private val n = 8192
  private val win = DoubleArray(n) {
    0.5 - 0.5 * cos(2 * PI * it / (n - 1))
  }
  private val ringI = DoubleArray(n)
  private val ringQ = DoubleArray(n)
  private var pos = 0
  private var since = 0
  private val hop = n / 2
  private val binHz = sampleRateHz.toDouble() / n
  private val half = (spanHz / binHz).toInt()
  private val acc = DoubleArray(2 * half)
  private var accCount = 0
  private val out = AtomicReference<FloatArray?>(null)

  fun feed(block: IqBlock) {
    for (k in 0 until block.length) {
      ringI[pos] = block.i[k]
      ringQ[pos] = block.q[k]
      pos = (pos + 1) % n
      if (++since >= hop) { since = 0; frame() }
    }
  }

  private fun frame() {
    val re = DoubleArray(n)
    val im = DoubleArray(n)
    for (k in 0 until n) {
      val idx = (pos + k) % n
      re[k] = ringI[idx] * win[k]
      im[k] = ringQ[idx] * win[k]
    }
    FFT.transform(re, im)
    // bins -half until half around DC
    for (b in -half until half) {
      val idx = (b + n) % n
      acc[b + half] +=
        re[idx] * re[idx] + im[idx] * im[idx]
    }
    accCount++
    if (accCount < FRAMES_PER_ROW) return
    // One row: noise reference = median, then max-pool
    // into pixel columns.
    val sorted = acc.copyOf().also { it.sort() }
    val median = (
      sorted[sorted.size / 2] / accCount
    ).coerceAtLeast(1e-30)
    val row = FloatArray(columns)
    val per = acc.size.toDouble() / columns
    for (c in 0 until columns) {
      val from = (c * per).toInt()
      val to = ((c + 1) * per).toInt()
        .coerceAtMost(acc.size).coerceAtLeast(from + 1)
      var mx = 0.0
      for (i in from until to) if (acc[i] > mx) mx =
        acc[i]
      val relDb = 10.0 * log10(
        mx / accCount / median + 1e-12
      ) - MAX_POOL_BIAS_DB
      row[
        c
      ] = com.hj8mec.radio.sensors.WaterfallScale.value(
        relDb
      )
    }
    java.util.Arrays.fill(acc, 0.0)
    accCount = 0
    out.set(row)
  }

  /**
   * The newest finished row, once; null when none is
   * ready.
   */
  fun takeRow(): FloatArray? = out.getAndSet(null)

  companion object {
    // ~0.5 s per row at 48 kS/s
    const val FRAMES_PER_ROW = 3
    // max of ~13 noise bins sits this far above their
    // median
    private const val MAX_POOL_BIAS_DB = 5.0
  }
}
```

### Elegir el máximo

Cada fila tiene 160 columnas, y hay muchos más bins. Para cada columna se toma el **máximo** de sus bins, no la media: una línea estrecha no se diluye.

El precio es que el máximo de varios valores de ruido queda sistemáticamente por encima de la mediana. Por eso se resta una corrección fija, `MAX_POOL_BIAS_DB = 5`.

### Dos comentarios bajo el microscopio

—Comprueba la constante `FRAMES_PER_ROW` —pidió la doctora—. El comentario dice que una fila dura unos 0,5 segundos.

```text
una trama nueva cada 4096 muestras (hop = n / 2)
3 tramas × 4096 / 48 000 = 0,256 s
```

—Es un cuarto de segundo, la mitad de lo anunciado.

—Ahora el sesgo. El comentario habla del máximo de unos 13 bins.

```text
en CW (±3 kHz):    1024 bins / 160 = 6,4 por columna
resto (±10 kHz):   3412 bins / 160 ≈ 21 por columna
```

—Ninguno de los dos es 13.

Una simulación con puro ruido gaussiano, que repite la ventana, las tres tramas y las columnas, da para la mediana de los máximos unos **2,7 dB** en el caso de CW y **4,0 dB** en el de ±10 kHz.

—La constante resta 5. El fondo de la cascada fina queda, según esta simulación, unos 2 dB más oscuro que el nominal en CW y 1 dB en los otros modos.

—Es solo apariencia: no afecta a ningún decodificador. Pero una señal muy débil se ve un poco menos. Una corrección calculada a partir del número real de bins por columna sería más fiel.

> **Nota del arquitecto.** Cifras obtenidas con un programa de comprobación aparte, no medidas en la aplicación.

## Escena 10: Lo que costó

La doctora cerró el expediente.

—Resume el progreso. No las líneas de código: las **ideas**.

Teseo las enumeró.

1. «La más fuerte» no significa «la correcta». Se descarta por física: la pendiente de tierra.
2. No basta un sospechoso. Se siguen muchos.
3. Escuchar y decodificar piden filtros distintos.
4. Un filtro estrecho exige estimar bien: suavizado primero, un modelo de toda la pasada después.
5. Lo invisible en una trama puede verse en trescientas, sumando según la deriva.
6. Una detección débil se informa antes de dejar que gobierne.
7. Todo detector debe probarse contra la nada.

—Y falta una —dijo ella—. La que no está en el código.

—Guardar el I/Q de cada pasada.

—Cada mejora de esta lista se comprobó repitiendo grabaciones reales y señales sintéticas. Sin la grabación, solo quedaría la opinión de que «ayer no funcionó».

> **Axioma del arquitecto.** Lo que no puedes repetir, no puedes arreglar con certeza.

## Lo aprendido

### Matemáticas

- Mediana y desviación absoluta como medidas robustas.
- Interpolación parabólica para afinar un pico.
- Mínimos cuadrados: recta, parábola ponderada y ecuaciones normales.
- Eliminación de Gauss-Jordan con pivoteo.
- Integración de potencia a lo largo de rectas de deriva.
- Puntuación z y umbrales medidos con ruido.

### Ingeniería

- Seguimiento de múltiples hipótesis.
- Filtro alfa-beta y navegación por estima.
- Histéresis en el enganche, el cambio y la manipulación.
- Separar lo que se aconseja de lo que gobierna.

### Pendientes

- Posible curva antigua que gobierne un enganche nuevo y flojo, sin confirmar.
- Dos comentarios inexactos en la cascada fina.

## Ejercicios para la próxima guardia

1. Un Doppler aplicado cambia a −60 Hz/s. ¿Qué pendiente tiene en el canal una portadora de tierra?
2. Con logaritmos 3, 6 y 3 en tres bins, ¿cuál es el desvío? ¿Y con 3, 6 y 6?
3. ¿A cuántos dB sobre el ruido queda una señal de 24 dB-Hz en un filtro de 28 Hz?
4. ¿Cuántos milisegundos dura el punto a 20 palabras por minuto? ¿Y a partir de qué duración se considera raya una marca?
5. ¿Qué devuelve `KostkaBeacon.parse` si la recepción se corta antes del `AR`?

## Respuestas

1. +60 Hz/s.
2. Cero. Con 3, 6, 6: `0,5 × (3 − 6) / (3 − 12 + 6)` = +0,5 de bin.
3. `24 − 14,5` ≈ 9,5 dB.
4. 60 ms. Raya si pasa de 120 ms.
5. `null`: solo se aceptan grupos completos.

## En el próximo capítulo

—En telegrafía —dijo la doctora—, si el decodificador se equivoca en una letra, un humano suele darse cuenta. Imagina ahora 9600 símbolos por segundo, que nadie puede oír.

—¿Cómo sabría el programa que no está inventando?

—Esa es la mejor pregunta que has hecho. La señal trae consigo la forma de comprobarla. **Capítulo 10: Bits que prueban su inocencia**.

---

[← Anterior](08-separar-una-voz-de-la-multitud.md) · [Índice](README.md) · [Siguiente →](10-bits-que-prueban-su-inocencia.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
