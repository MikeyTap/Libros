[← Anterior](09-el-impostor-mas-ruidoso.md) · [Índice](README.md) · [Siguiente →](11-las-imagenes-dos-casos-dificiles.md)

# Capítulo 10. Bits que prueban su inocencia

La doctora Valcárcel reprodujo una grabación. Teseo escuchó siseo, siseo y, de pronto, un zumbido que duró apenas dos décimas de segundo.

—¿Qué has oído?

—Un roce. Podría ser cualquier cosa.

—Eran decenas de bytes de telemetría de un satélite del tamaño de una caja de leche. El comentario del decodificador lo explica: estos satélites envían ráfagas de una a tres décimas de segundo, más o menos una vez por minuto. Pasadas por el audio de FM son un zumbido débil enterrado en siseo.

—Por eso una pasada «perfecta» puede sonar a puro ruido.

—Y por eso los bits no se escuchan: se **recuperan** y se **comprueban**.

## Escena 1: La cadena del emisor

—Antes de deshacer algo, hay que saber cómo se hizo. El satélite construye su señal por capas. Dicta las que conozcas.

Teseo las dedujo con ayuda.

```text
bytes del mensaje (formato AX.25)
   │ añadir 2 bytes de CRC
   ▼
trama HDLC: banderas y bits de relleno
   │
   ▼
NRZI: un 0 cambia el nivel; un 1 lo mantiene
   │
   ▼
aleatorizador G3RUH (a veces no)
   │
   ▼
GMSK: cada nivel mueve la frecuencia
```

—El receptor recorre la escalera hacia abajo y la deshace de abajo arriba.

### GMSK en una frase

**GMSK** es una modulación de frecuencia con dos niveles, con las transiciones redondeadas por un filtro **gaussiano**. A 9600 baudios, la frecuencia se desvía unos ±2400 Hz.

—Dos niveles de frecuencia —dijo Teseo—. Entonces un discriminador de FM me entrega directamente una onda que sube y baja con los bits.

—Con 48 000 muestras por segundo, ¿cuántas tienes por bit?

```text
48 000 / 9 600 = 5 muestras por bit
```

## Escena 2: El enigma de dónde cortar

—Tienes la onda. Para saber cada bit hay que mirarla en el momento justo. ¿Cuándo empieza el primer bit?

—No lo sé. Mi reloj y el del satélite no se han presentado.

—Lo habitual en un receptor continuo es un **lazo de recuperación de reloj**, que va ajustando su fase mientras escucha. ¿Qué problema tiene con una ráfaga de dos décimas de segundo?

—Que cuando consiga engancharse, la ráfaga habrá terminado.

—¿Entonces?

Teseo pensó. Solo había cinco muestras por bit.

—Las fases posibles son apenas cinco. No tengo que adivinar cuál es la buena: las pruebo **todas a la vez**.

> **Axioma del arquitecto.** Cuando las hipótesis son pocas y comprobables, no elijas: prueba todas y deja que la prueba decida.

—Hay otra incertidumbre. No sabes si el satélite usa aleatorizador, ni si el receptor ve la polaridad invertida. Se probaron tres variantes: aleatorizado, aleatorizado invertido y NRZI sin aleatorizar.

```text
5 fases × 3 variantes = 15 lectores en paralelo
```

—Y al final —preguntó Teseo—, ¿cómo sé cuál acertó?

—Eso lo decide un juez que no admite opiniones. Lo conocerás en la Escena 6. Primero, el decodificador.

```kotlin
class Gmsk9k6Decoder(
  private val sampleRateHz: Int,
  private val baud: Int,
  private val prefilterHz: Double,
  private val onFrame: (ByteArray) -> Unit
) {
  constructor(
    sampleRateHz: Int = 48_000,
    baud: Int = 9_600,
    onFrame: (ByteArray) -> Unit
  ) :
    this(sampleRateHz, baud, 0.0, onFrame)

  private val sps = sampleRateHz / baud

  // Time constants were tuned at 5 samples per bit (9k6
  // at 48 kS/s); keep them constant in bits at other
  // rates.
  private val dcSpan = 240.0 * sps / 5.0
  private val peakDecay = 0.0015 * 5.0 / sps
  private val fronts: List<Front>

  /**
   * Frames decoded since creation (after de-duplication
   * across the parallel decoders).
   */
  var framesDecoded = 0
    private set

  /**
   * Recently reported frames: content hash -> sample
   * number.
   */
  private val recent = LinkedHashMap<Int, Long>()
```

```kotlin
init {
  require(sampleRateHz % baud == 0) {
    "sample rate must be a multiple of the baud rate"
  }
  fronts = if (prefilterHz > 0.0) listOf(
    Front(0.0), Front(prefilterHz)
  ) else listOf(Front(0.0))
}

fun process(block: IqBlock) {
  for (k in 0 until block.length) {
    val i = block.i[k]
    val q = block.q[k]
    for (f in fronts) f.iq(i, q)
  }
}

/**
 * One FM-discriminator sample (radians per sample).
 * Also lets recorded FM audio be re-decoded offline.
 */
fun processFreq(yIn: Double) = fronts[0].freq(yIn)
```

### Dos puertas de entrada

`process` recibe la banda base del canal. `processFreq` recibe directamente muestras de un discriminador, lo que permite volver a decodificar audio de FM grabado.

La clase tiene dos constructores. El **secundario** llama al principal con `this(...)` y pone `prefilterHz` en cero. `require` lanza un error si la tasa no es múltiplo de los baudios.

### Dos frentes

Si hay `prefilterHz`, se crean **dos** frentes: uno ve el canal tal cual y otro con un pasa bajos delante. Sirve cuando el canal grabado es mucho más ancho que la señal. Ambos entregan sus tramas a la misma función, que descarta duplicados.

—¿Por qué no usar solo el filtrado?

—Porque el filtro ayuda cuando la señal está centrada y estorba cuando está desplazada hacia el borde. No sabes de antemano cuál es el caso.

## Escena 3: Del ángulo al bit

```kotlin
fun iq(inI: Double, inQ: Double) {
  var i = inI
  var q = inQ
  if (fir != null) {
    ringI[ringPos] = inI
    ringQ[ringPos] = inQ
    ringPos =
      if (ringPos == fir.size - 1) 0 else ringPos + 1
    i = 0.0
    q = 0.0
    var p =
      if (ringPos == 0) fir.size - 1 else ringPos - 1
    for (t in fir.indices) {
      i += fir[t] * ringI[p]
      q += fir[t] * ringQ[p]
      p = if (p == 0) fir.size - 1 else p - 1
    }
  }
  freq(
    atan2(q * lastI - i * lastQ, i * lastI + q * lastQ)
  )
  lastI = i
  lastQ = q
}
```
```kotlin
fun freq(yIn: Double) {
  val y = yIn.coerceIn(-1.2, 1.2)
  // Residual carrier offset (Doppler error, transmitter
  // drift) shows up as DC after the discriminator.
  dc += (y - dc) / dcSpan

  val ph = (n % sps).toInt()
  for (p in 0 until sps) acc[p] += y
  // Symbol for phase p completes when (n - p) mod sps
  // == sps-1
  // phase whose window ends now
  val done = (ph + 1) % sps
  val raw = acc[done] / sps
  acc[done] = 0.0
  // Peak-detector midpoint: robust when the bit stream
  // is unbalanced (plain NRZI flags are 7/8 ones),
  // where the one-pole average would drift away from
  // the true slicing level.
  hi = if (raw > hi) raw else hi - peakDecay
  lo = if (raw < lo) raw else lo + peakDecay
  if (hi < lo) { val m = (hi + lo) / 2; hi = m; lo = m }
  val mid = (hi + lo) / 2
  for (c in chains) if (c.phase == done) c.feed(
    if (c.flavour == 2) raw - mid else raw - dc
  )
  n++
}
```

El discriminador es el del capítulo 8: el ángulo entre una muestra y la anterior. Después vienen tres tratamientos.

### Recortar los chispazos

`coerceIn(-1.2, 1.2)` limita la frecuencia a ±1,2 radianes por muestra. En el ruido, el discriminador produce saltos enormes; recortarlos evita que arrastren a los promedios.

```text
1,2 rad por muestra a 48 000
= 1,2 × 48 000 / (2π) ≈ 9 167 Hz
```

### Quitar el desplazamiento

—Si la portadora llega desviada, ¿qué hace el discriminador?

—Suma una constante a toda la onda. La señal ya no oscila alrededor de cero.

```text
dc ← dc + (y − dc) / 240
```

Un promedio lento estima esa constante y se resta. Con 240 muestras, su constante de tiempo es de 5 ms, o 48 bits.

### Integrar el símbolo

Para cada una de las cinco fases hay un acumulador. Cada muestra se suma a los cinco; en cada instante **una** fase completa su ventana de cinco muestras, entrega su promedio y vuelve a cero.

—Es el mismo truco de los dos acumuladores del triángulo —dijo Teseo—, con cinco.

Promediar el símbolo entero es un **filtro adaptado** elemental: reúne toda la energía del bit antes de decidir.

### El umbral por picos

—Mira el segundo estimador, `hi` y `lo`. Siguen los máximos y mínimos y dejan que se acerquen lentamente. El umbral es el punto medio.

—¿Para qué otro, si ya tengo `dc`?

—Lo dice el comentario. En NRZI sin aleatorizar, las banderas son siete octavos de unos. La señal pasa casi todo el tiempo en un nivel. ¿Dónde acabaría un promedio?

—Cerca de ese nivel, no en el centro.

—Y cortaría mal. El punto medio entre extremos no depende de cuánto dure cada nivel. Por eso la variante sin aleatorizar usa `raw - mid`, y las aleatorizadas, que están equilibradas, usan `raw - dc`.

### Constantes que se miden en bits

```kotlin
// Time constants were tuned at 5 samples per bit (9k6
// at 48 kS/s); keep them constant in bits at other
// rates.
private val dcSpan = 240.0 * sps / 5.0
private val peakDecay = 0.0015 * 5.0 / sps
```

Los ajustes se afinaron a 5 muestras por bit. Para que sigan significando lo mismo a 4800 o 2400 baudios, se escalan con las muestras por bit. La constante de continua sigue siendo de 48 bits.

## Escena 4: Deshacer las capas

Cada lector recibe una decisión por símbolo y recorre las tres capas.

```kotlin
fun feed(soft: Double) {
  var line = if (soft > 0) 1 else 0
  if (flavour == 1) line = line xor 1
  val bit: Int
  if (flavour == 2) {
    bit = line
  } else {
    bit = line xor ((reg shr 11) and 1) xor (
      (reg shr 16) and 1
    )
    reg = ((reg shl 1) or line) and 0x1ffff
  }
  // NRZI: no transition = 1
  val data = if (bit == prevBit) 1 else 0
  prevBit = bit
  hdlc(data)
}
```

### El aleatorizador G3RUH

—Un tren largo de bits iguales no tiene transiciones, y el receptor pierde la referencia. El aleatorizador mezcla los bits con su propio pasado para que parezcan aleatorios. El polinomio es `1 + x^12 + x^17`.

```text
para descifrar:
bit = recibido
      XOR (el recibido hace 12 bits)
      XOR (el recibido hace 17 bits)
```

`XOR` devuelve 1 si sus dos entradas son distintas. El registro `reg` guarda los últimos 17 bits **recibidos**: `reg shr 11` es el de hace 12, y `reg shr 16` el de hace 17. La máscara `0x1ffff` conserva exactamente 17 bits.

—Se descifra usando solo lo recibido —observó Teseo—. No necesito saber en qué estado estaba el emisor.

—Se llama **autosincronizante**. Pasados 17 bits, el registro está bien, venga de donde venga. El precio: cada bit recibido mal produce **tres** errores, uno al entrar y dos más cuando pasa por las posiciones 12 y 17.

### NRZI

```text
si el nivel NO cambió → bit 1
si el nivel cambió    → bit 0
```

El dato está en el **cambio**, no en el valor. Una consecuencia: si toda la señal llega invertida, los cambios siguen en los mismos sitios.

## Escena 5: El enigma del lector gemelo

La doctora sonrió.

—Acabas de decir una cosa importante. Aplícala a las tres variantes.

Teseo la aplicó a la tercera, sin aleatorizador: si invierto la línea, NRZI no lo nota. Por eso basta una variante. Luego miró la segunda, «aleatorizado e invertido», y se quedó quieto.

—Sigue.

—El lector invertido recibe cada bit al revés. Calcula:

```text
bit_inv = (r XOR 1)
          XOR (r12 XOR 1)
          XOR (r17 XOR 1)
```

—En cuanto el registro está lleno de bits invertidos, hay **tres** inversiones. Tres es impar. El resultado es el del otro lector, **invertido**.

—¿Y después?

—Después viene NRZI, que solo mira cambios. Dos secuencias complementarias tienen los cambios en los mismos sitios.

Levantó la vista.

—La variante 1 entrega **exactamente los mismos datos** que la variante 0.

—Desde el primer bit.

—No. Al principio el registro tiene ceros que nadie invirtió. Pero pasados 17 bits son idénticas para siempre.

La doctora le pidió que no confiara solo en el álgebra. Un programa de comprobación pasó 200 secuencias aleatorias de 20 000 símbolos por las dos variantes: la última diferencia apareció, como muy tarde, en el bit de índice 17.

—¿Qué consecuencias tiene?

- En cada frente, 5 de los 15 lectores repiten el trabajo de otros 5.
- Un tercio del procesamiento de esos lectores es redundante.
- No se pierde ninguna trama ni se inventa ninguna: los duplicados se descartan.
- La prueba `decodesInvertedPolarity` pasaría igual con la variante 1 eliminada.

—Y hay una ironía —añadió—. El otro decodificador del proyecto, el que revisa las grabaciones, tiene un comentario que dice *Polarity does not matter*: la polaridad no importa. La lección estaba aprendida en un archivo y no en el otro.

> **Nota del arquitecto.** Hallazgo hecho al escribir este libro. Quitar la variante 1 sería una mejora segura de rendimiento, que debe acompañarse de las pruebas existentes. El código del Códice la conserva.

> **Axioma del arquitecto.** Antes de probar todas las hipótesis, comprueba que de verdad son distintas.

## Escena 6: El juez

### HDLC: dónde empieza una trama

—Los bits ya están limpios, pero forman un río. ¿Dónde empieza un mensaje?

El protocolo **HDLC** usa una marca especial, la **bandera**:

```text
0 1 1 1 1 1 1 0
```

Seis unos seguidos entre dos ceros.

—¿Y si el mensaje contiene seis unos?

—El emisor lo impide con el **relleno de bits**: tras cinco unos seguidos de datos inserta un cero. El receptor lo quita.

—Entonces la regla es contar unos y mirar qué hay al llegar un cero.

```text
llega un 0 después de...
6 unos  → es una bandera
5 unos  → es un cero de relleno: tirar
menos   → es un dato
7 o más unos seguidos → abortar la trama
```

```kotlin
private fun hdlc(b: Int) {
  if (b == 1) {
    ones++
    if (ones > 6) { // abort
      cur.clear(); inFrame = false; ones = 0
      return
    }
    if (inFrame) cur.add(true)
    return
  }
  // b == 0
  when (ones) {
    6 -> { // flag
      if (inFrame && cur.size >= 8 * 17 + 1) finish()
      cur.clear()
      inFrame = true
    }
    5 -> { /* stuffed zero, drop */ }
    else -> if (inFrame) cur.add(false)
  }
  ones = 0
  // KOSTKA's team gives no frame length, so leave room
  // for long text frames.
  if (cur.size > 8 * MAX_FRAME_BYTES) {
    cur.clear(); inFrame = false
  }
}
```

Es una **máquina de estados** diminuta: un contador de unos y una marca de «estoy dentro de una trama».

### El CRC: la prueba de integridad

```kotlin
private fun finish() {
  // cur ends with the closing flag's leading 0 and its
  // six 1s were added before detection.
  val bitCount = cur.size - 7
  if (bitCount < 8 * 17 || bitCount % 8 != 0) return
  val bytes = ByteArray(bitCount / 8)
  for (i in bytes.indices) {
    var v = 0
    for (k in 0 until 8) if (cur[i * 8 + k]) v =
      v or (1 shl k)
    bytes[i] = v.toByte()
  }
  val fcs = (
    bytes[bytes.size - 2].toInt() and 0xff
  ) or ((bytes[bytes.size - 1].toInt() and 0xff) shl 8)
  if (crc16X25(bytes, bytes.size - 2) == fcs) emit(
    bytes.copyOf(bytes.size - 2), n
  )
}
```
```kotlin
fun crc16X25(
  data: ByteArray, len: Int = data.size
): Int {
  var crc = 0xffff
  for (idx in 0 until len) {
    crc = crc xor (data[idx].toInt() and 0xff)
    for (k in 0 until 8) crc = if (crc and 1 != 0) (
      crc ushr 1
    ) xor 0x8408 else crc ushr 1
  }
  return crc xor 0xffff
}
```

Al cerrar la trama, hay que descontar los 7 bits de la bandera final que ya habían entrado: un cero y seis unos. El resto debe ser un número entero de bytes. Los bytes se montan con **el bit menos significativo primero**.

El **CRC** trata el mensaje como un número binario enorme y calcula el resto de una división especial, bit a bit, con las reglas del `XOR`. La variante X-25:

- empieza en `0xFFFF`;
- usa el polinomio escrito al revés, `0x8408`;
- invierte el resultado al final;
- se transmite con el byte bajo primero.

Si un solo bit cambia, el resto cambia. Y detecta todas las ráfagas de error de hasta 16 bits.

—Es el juez —dijo Teseo—. Los quince lectores proponen; solo pasa la trama cuyo CRC coincide.

### El duplicado

Varios lectores con fases vecinas suelen acertar la misma ráfaga.

```kotlin
private fun emit(frame: ByteArray, at: Long) {
  val h = frame.contentHashCode()
  val seen = recent[h]
  if (
    seen != null &&
      kotlin.math.abs(at - seen) < sampleRateHz * 3L
  ) return
  recent.remove(h)
  recent[h] = at
  if (recent.size > 16) recent.remove(
    recent.keys.first()
  )
  framesDecoded++
  onFrame(frame)
}
```

Se recuerda la **huella** del contenido y el número de muestra. Si la misma huella apareció hace menos de 3 segundos, se calla. Un `LinkedHashMap` conserva el orden de inserción, así que cuando hay más de 16 huellas se borra la más antigua.

—Un satélite puede repetir el mismo mensaje cada minuto —señaló Teseo.

—Y pasados 3 segundos vuelve a contar, como debe.

## Escena 7: La segunda declaración

—Ahora el expediente incómodo. Una trama supera el CRC. ¿Es verdadera?

—Con 16 bits, ruido puro la supera una de cada 65 536 veces.

—¿Cuántas candidatas se prueban en una pasada?

—Depende del ruido: cada vez que aparece una bandera falsa seguida de otra, hay una candidata. Y aparecen en quince lectores a la vez.

—No sé darte el número exacto. Sé que no es despreciable, y por eso hay un **segundo testigo**, que mira algo independiente del CRC: el **contenido**.

### AX.25: la dirección delata

Una trama AX.25 comienza con indicativos: primero el destino y después el origen. Cada uno ocupa 7 bytes:

- 6 caracteres ASCII **desplazados un bit a la izquierda**, así que su bit bajo es 0;
- un byte final con el número secundario, el **SSID**, y en su bit bajo la marca de «último».

```kotlin
/**
 * AX.25 address field: the callsigns (destination
 * first) and its length in bytes, or null if not
 * legible.
 */
private fun addresses(
  frame: ByteArray
): Pair<List<String>, Int>? {
  var i = 0
  val calls = ArrayList<String>()
  while (i + 7 <= frame.size && calls.size < 10) {
    // Callsign characters are ASCII shifted left one
    // bit: A-Z, 0-9, padded with spaces.
    if (
      (0 until 6).any {
        frame[i + it].toInt() and 1 != 0
      }
    ) return null
    val call = (0 until 6)
      .map {
        (
          (frame[i + it].toInt() and 0xff) shr 1
        ).toChar()
      }
      .joinToString("").trimEnd(' ')
    // A space inside is allowed (T.MicroSat-1 really
    // sends "TRON 1"); a leading one is not.
    if (
      call.isEmpty() || call[0] == ' ' ||
        call.any {
          it !in 'A'..'Z' && it !in '0'..'9' &&
            it != ' '
        }
    ) return null
    val ssid = (frame[i + 6].toInt() shr 1) and 0x0f
    calls.add(if (ssid != 0) "$call-$ssid" else call)
    i += 7
    if (frame[i - 1].toInt() and 1 == 1) return if (
      calls.size >= 2
    ) calls to i else null
  }
  return null
}

private fun printableShare(bytes: ByteArray): Double {
```

La función se niega ante cualquier irregularidad y exige al menos dos direcciones.

> *A space inside is allowed (T.MicroSat-1 really sends "TRON 1"); a leading one is not.*

—Un satélite real envía un indicativo con un espacio en medio —tradujo Teseo—. La primera regla debía de ser demasiado estricta.

—Las reglas de coherencia se escriben con ejemplos reales delante, o rechazan la verdad.

¿Qué probabilidad tiene el azar de superar esa puerta? Cada byte de indicativo necesita su bit bajo en cero y, además, uno de los 37 caracteres permitidos entre 128.

```text
por byte:      0,5 × 37 / 128 ≈ 0,145
por 12 bytes:  0,145^12 ≈ 8 × 10⁻¹¹
```

—Multiplicada por la probabilidad del CRC, es prácticamente nula.

> **Nota del arquitecto.** La cuenta supone bytes aleatorios e independientes; ignora la marca de último, que la reduce aún más. Ignora también los pocos casos con espacios.

### Coherente o legible

```kotlin
/**
 * Second check on top of the CRC (a 16-bit CRC can pass
 * by chance when thousands of noise candidates are
 * tried): the frame must carry a legible AX.25 address
 * field or be readable CSV text.
 */
fun isCoherent(frame: ByteArray): Boolean =
  addresses(frame) != null ||
    (
      printableShare(frame) >= 0.9 &&
        frame.count { it == ','.code.toByte() } >= 2
    )
```

```kotlin
/**
 * Human readable summary: AX.25 callsigns when the
 * frame has them, then the text, or hex when binary.
 */
fun describe(frame: ByteArray): String {
  val sb = StringBuilder()
  val a = addresses(frame)
  var payloadStart = 0
  if (a != null) {
    val (calls, length) = a
    sb.append(calls[1]).append('>').append(calls[0])
    if (calls.size > 2) sb.append(" via ")
      .append(calls.drop(2).joinToString(","))
    sb.append(" | ")
    payloadStart = length
    // UI frame: control 0x03 + protocol id
    if (
      frame.size >= length + 2 &&
        frame[length] == 0x03.toByte()
    ) payloadStart = length + 2
  }
  val payload = frame.copyOfRange(
    minOf(payloadStart, frame.size), frame.size
  )
  if (printableShare(payload) >= 0.9) {
    sb.append(
      String(payload, Charsets.US_ASCII).replace(
        Regex("[\\r\\n\\t]+"), " "
      )
    )
  } else {
    sb.append(
      payload.take(32)
        .joinToString("") { "%02x".format(it) }
    )
    if (payload.size > 32) sb.append("…")
  }
  sb.append("  (").append(frame.size).append(" B)")
  return sb.toString()
}
```

La segunda vía de coherencia es para satélites que envían texto sin cabecera AX.25: al menos el 90 % de caracteres imprimibles y dos comas, el aspecto de una línea de datos separados por comas.

`describe` compone un resumen: origen, flecha, destino, repetidores y la carga, como texto si es legible o en hexadecimal si no.

> **Axioma del arquitecto.** Dos pruebas que fallan por motivos distintos valen mucho más que una prueba el doble de estricta.

## Escena 8: Las pruebas del juez

El archivo de pruebas construye un **transmisor completo**: dirección AX.25, CRC, relleno de bits, NRZI, aleatorizador, y modulación con ruido y desviación de portadora. Después exige recuperar los bytes exactos. Cubre:

- 9600 con portadora a −2500 Hz;
- 4800 y 2400 baudios;
- polaridad invertida y NRZI sin aleatorizar;
- dos tramas distintas con más ruido;
- los nombres de los indicativos en el resumen;
- y **veinte segundos de puro ruido, que no deben producir nada**.

La última clase del archivo recorre la **cadena entera**: genera bytes como los del dongle a 960 000 muestras por segundo, con el oscilador a 192 kHz, y exige que la trama salga al final del filtro, el discriminador y el decodificador.

—Esa prueba es valiosa —dijo la doctora— porque las piezas pueden aprobar cada una por separado y fallar juntas.

Hay una limitación honrada que debes anotar: el transmisor de las pruebas lo escribió el mismo proyecto. Si ambos compartieran un malentendido sobre el formato, las pruebas no lo verían. La confirmación independiente solo llega con tramas de un satélite real, comparadas con otro decodificador.

## Escena 9: El expediente de la ráfaga desplazada

La doctora abrió una carpeta distinta.

—Segunda parte del caso. El decodificador en vivo tiene que decidir cada bit al instante. El comentario del segundo decodificador cuenta su límite: puede **no obtener nada** cuando la portadora está a varios kilohercios del centro de la banda base.

—Pero hay un estimador de continua.

—Con un promedio de 48 bits, que tiene que converger dentro de una ráfaga corta, y con un discriminador que ve un canal ancho lleno de ruido. No hace falta que adivines cuál pesa más. Pregúntate otra cosa: cuando el paso ha terminado, ¿qué tienes que no tenías en vivo?

Teseo enumeró.

- Toda la grabación: puedo mirar el **futuro** de cada muestra.
- Tiempo: nadie espera.
- Todas las ráfagas juntas, para medir la desviación con calma.

—Con eso se escribe **PacketReview**, una segunda mirada.

```kotlin
object PacketReview {

  val DECODER_NAME: String get() =
    "${
        com.hj8mec.radio.CoreIdentity.decoderPrefix
      }" +
      " packet review (GMSK block decoder)"
  const val DECODER_VERSION = "1"
  // Short enough that a phone holds every preparation
  // of a block in memory (about 50 MB).
  private const val BLOCK_SEC = 10.0
  private const val OVERLAP_SEC = 1.5

  /**
   * Channel low-pass cut-offs (Hz) at 9600 baud; scaled
   * with the baud rate.
   */
  private val CHANNEL_CUTS_9K6 =
    doubleArrayOf(6_000.0, 7_500.0, 10_000.0)
  private val MATCHED_CUTS_9K6 =
    doubleArrayOf(4_800.0, 6_000.0)
  private val CLOCK_PPM =
    doubleArrayOf(0.0, -60.0, 60.0)
  private const val PHASES = 10
```

Nombre, versión y parámetros quedan escritos en el expediente de cada paso. Una trama encontrada por esta vía se sabe **cómo** se encontró.

`IqSource` es una `fun interface`: una interfaz de un solo método, que se puede implementar con una lambda. El revisor no sabe si las muestras vienen de un archivo o de la memoria. Así las pruebas le entregan señales sintéticas.

```kotlin
class Frame(
  val timeSec: Double,
  val data: ByteArray,
  var seen: Int = 1
)
```

```kotlin
class Result(
  val frames: List<Frame>,
  /**
   * Carrier offset estimated from the bursts, Hz from
   * the centre of the I/Q; null when no burst stood
   * out.
   */
  val detectedOffsetHz: Double?,
  val burstCandidates: Int,
  val offsetsTriedHz: List<Double>,
  val channelCutsHz: List<Double>,
  val secondsProcessed: Double,
  /**
   * Frames that passed the CRC but had no coherent
   * content (not counted).
   */
  val incoherent: Int
)
```

### La función principal

```kotlin
fun run(
  source: IqSource,
  totalSamples: Long,
  sampleRateHz: Int = 48_000,
  baud: Int = 9_600,
  threads: Int = (
    Runtime.getRuntime().availableProcessors() - 1
  ).coerceIn(1, 4),
  cancelled: () -> Boolean = { false },
  progress: (Double) -> Unit = {}
): Result {
  val block = (BLOCK_SEC * sampleRateHz).toInt()
  val size =
    block + (OVERLAP_SEC * sampleRateHz).toInt()
  val i = FloatArray(size)
  val q = FloatArray(size)
  val scale = baud / 9_600.0
  val starts = ArrayList<Long>()
  var a = 0L
  while (a < totalSamples) {
    if (totalSamples - a >= sampleRateHz) starts.add(a)
    a += block
  }

  // Pass 1: where is the carrier?
  val estimator = CarrierEstimator(sampleRateHz, baud)
  for ((n, s) in starts.withIndex()) {
    if (cancelled()) break
    val got = source.read(s, i, q, size)
    // The overlap belongs to the next block as far as
    // the bursts are concerned.
    estimator.feed(i, q, got, s, minOf(got, block))
    progress(0.15 * (n + 1) / starts.size)
  }
  val estimate = estimator.result()
  val offsets = ArrayList<Double>()
  offsets.add(0.0)
  if (estimate.offsetHz != null) {
    val f = estimate.offsetHz
    for (
      o in doubleArrayOf(
        f, f + 120.0 * scale, f - 130.0 * scale
      )
    ) if (
      offsets.none { abs(it - o) < 40.0 * scale }
    ) offsets.add(o)
  }
  val cuts = CHANNEL_CUTS_9K6.map { it * scale }
    .filter { it < sampleRateHz * 0.475 }

  // Pass 2: every preparation on every block.
  val found = ArrayList<Frame>()
  var incoherent = 0
  var processed = 0L
  val pool = Executors.newFixedThreadPool(threads)
  try {
    for ((n, s) in starts.withIndex()) {
      if (cancelled()) break
      val got = source.read(s, i, q, size)
      val tasks =
        ArrayList<Callable<List<Pair<Int,
          ByteArray>>>>()
      for (f0 in offsets) {
        val mi = FloatArray(got)
        val mq = FloatArray(got)
        mix(i, q, got, f0, sampleRateHz, mi, mq)
        for (cut in cuts) tasks.add(
          Callable {
            decodePreparation(
              mi, mq, cut, sampleRateHz, baud
            )
          }
        )
      }
      val here = ArrayList<Frame>()
      for (future in pool.invokeAll(tasks)) {
        for ((at, data) in future.get()) here.add(
          Frame(
            (s + at).toDouble() / sampleRateHz, data
          )
        )
      }
      here.sortBy { it.timeSec }
      for (f in here) {
        if (!Gmsk9k6Decoder.isCoherent(f.data)) {
          incoherent++; continue
        }
        val same = found.lastOrNull {
          abs(it.timeSec - f.timeSec) < 1.0 &&
            it.data.contentEquals(f.data)
        }
        if (same != null) same.seen++ else found.add(f)
      }
      processed = maxOf(processed, s + got)
      progress(0.15 + 0.85 * (n + 1) / starts.size)
    }
  } finally {
    pool.shutdownNow()
  }
  found.sortBy { it.timeSec }
  return Result(
    found,
    estimate.offsetHz,
    estimate.candidates,
    offsets,
    cuts,
    processed.toDouble() / sampleRateHz,
    incoherent
  )
}
```

### Leer a trozos con solapamiento

La grabación se procesa en bloques de 10 segundos que se alargan 1,5 segundos sobre el siguiente.

—Una ráfaga partida por la frontera aparece entera en el bloque anterior —dijo Teseo.

—Y puede aparecer también en el siguiente. Por eso se comparan las tramas: mismo contenido y menos de un segundo de diferencia es la misma, y se anota cuántas veces se **vio**.

El tamaño del bloque no es casual: el comentario dice que permite tener todas las preparaciones de un bloque en memoria, unos 50 MB.

### Dos pasadas

1. **Medir** dónde está la portadora, usando toda la grabación.
2. **Decodificar** cada bloque de muchas maneras.

La señal **sin corregir** está siempre entre las opciones. Si el estimador se equivoca, no se pierde lo que ya se podía leer.

> **Axioma del arquitecto.** Una mejora que sustituye puede empeorar algún caso. Una mejora que se **suma** a lo anterior no pierde lo que ya funcionaba.

### Paralelismo

`Executors.newFixedThreadPool` crea un grupo fijo de hilos: uno menos que los núcleos, entre 1 y 4, para dejar aire al resto del teléfono. Cada preparación es un `Callable`, e `invokeAll` espera a todas.

—Las tareas no comparten datos que modifiquen —observó Teseo—. Cada una crea sus propios arreglos.

—Por eso no hay un solo cerrojo. El `finally` apaga el grupo aunque algo falle. Y `cancelled` y `progress`, dos funciones recibidas como parámetros, permiten interrumpir y mostrar el avance sin que el revisor sepa nada de la pantalla.

```text
hasta 4 desvíos × 3 filtros = 12 preparaciones
cada una: 2 filtros adaptados × 3 relojes
          × 10 fases = 60 lectores
total:    hasta 720 lectores por bloque
(el decodificador en vivo usa 15 por frente)
```

### El filtro que viaja en el tiempo

```kotlin
private fun mix(
  i: FloatArray,
  q: FloatArray,
  n: Int,
  f0: Double,
  rate: Int,
  outI: FloatArray,
  outQ: FloatArray
) {
  if (f0 == 0.0) {
    i.copyInto(outI, 0, 0, n)
    q.copyInto(outQ, 0, 0, n)
    return
  }
  val inc = -2.0 * PI * f0 / rate
  val stepC = cos(inc)
  val stepS = sin(inc)
  var c = 1.0
  var s = 0.0
  for (k in 0 until n) {
    if (k and 1023 == 0) {
      c = cos(inc * k); s = sin(inc * k)
    }
    outI[k] = (i[k] * c - q[k] * s).toFloat()
    outQ[k] = (i[k] * s + q[k] * c).toFloat()
    val nc = c * stepC - s * stepS
    s = c * stepS + s * stepC
    c = nc
  }
}
```

```kotlin
/**
 * Zero-delay FIR (odd length): same length as the
 * input, edges padded with zeros.
 */
internal fun fir(
  x: FloatArray, h: FloatArray, n: Int = x.size
): FloatArray {
  val out = FloatArray(n)
  val half = h.size / 2
  for (k in 0 until n) {
    val from = maxOf(0, k + half - (n - 1))
    val to = minOf(h.size - 1, k + half)
    var acc = 0f
    var t = from
    var x0 = k + half - from
    while (t <= to) {
      acc += h[t] * x[x0]
      t++
      x0--
    }
    out[k] = acc
  }
  return out
}
```

La función `fir` tiene **retardo cero**: cada salida usa muestras anteriores **y posteriores**, a partes iguales. En vivo es imposible; con la grabación es gratis. La salida queda alineada con la entrada.

`mix` es el oscilador recursivo del capítulo 8, vuelto a sembrar cada 1024 muestras. `k and 1023 == 0` comprueba con una operación de bits si `k` es múltiplo de 1024.

### Una preparación

```kotlin
private fun taps(
  count: Int, cutoffHz: Double, rate: Int
): FloatArray {
  val d =
    designLowPass(count, cutoffHz, rate.toDouble())
  return FloatArray(d.size) { d[it].toFloat() }
}
```

```kotlin
private fun decodePreparation(
  i: FloatArray,
  q: FloatArray,
  channelCut: Double,
  rate: Int,
  baud: Int
): List<Pair<Int, ByteArray>> {
  val n = i.size
  if (n < rate / 10) return emptyList()
  val channel = taps(129, channelCut, rate)
  val ci = fir(i, channel)
  val cq = fir(q, channel)
  // FM discriminator
  val disc = FloatArray(n)
  for (k in 1 until n) {
    disc[k] = atan2(
      cq[k] * ci[k - 1] - ci[k] * cq[k - 1],
      ci[k] * ci[k - 1] + cq[k] * cq[k - 1]
    )
  }
  // Residual offset and drift: remove a centred 12 ms
  // moving average.
  val w =
    ((rate * 0.012).toInt() or 1).coerceAtMost(n or 1)
  val y = FloatArray(n)
  var sum = 0.0
  for (k in 0 until minOf(w, n)) sum += disc[k]
  val half = w / 2
  for (k in 0 until n) {
    val left = (k - half).coerceIn(0, maxOf(0, n - w))
    if (k - half > 0 && k - half <= n - w) sum +=
      disc[left + w - 1] - disc[left - 1]
    y[k] = (disc[k] - sum / minOf(w, n)).toFloat()
  }
  val scale = baud / 9_600.0
  val matchedLength =
    (rate.toDouble() / baud * 8).toInt() or 1
  val found = ArrayList<Pair<Int, ByteArray>>()
  val step = rate.toDouble() / baud
  val hdlc = HdlcScanner()
  for (matched in MATCHED_CUTS_9K6) {
    val s =
      fir(y, taps(matchedLength, matched * scale, rate))
    for (ppm in CLOCK_PPM) {
      val p = step * (1 + ppm * 1e-6)
      for (phase in 0 until PHASES) {
        var t = phase * step / PHASES
        var reg = 0
        var previous = 0
        hdlc.reset()
        while (t < n - 2) {
          val at = t.toInt()
          val frac = (t - at).toFloat()
          val level = if (
            s[at] * (1 - frac) + s[at + 1] * frac > 0f
          ) 1 else 0
          // G3RUH descrambler 1 + x^12 + x^17, then
          // NRZI (a change is a 0). Polarity does not
          // matter.
          val bit = level xor ((reg shr 11) and 1) xor (
            (reg shr 16) and 1
          )
          reg = ((reg shl 1) or level) and 0x1ffff
          val data = if (bit == previous) 1 else 0
          previous = bit
          hdlc.feed(data)?.let { found.add(at to it) }
          t += p
        }
      }
    }
  }
  return found
}
```

Compáralo con el decodificador en vivo:

- **Filtro de canal** de 129 tomas, con tres cortes posibles.
- **Continua:** se resta una media móvil **centrada** de 12 ms. No hay que esperar a que converja, y sigue la deriva dentro de la ráfaga.
- **Filtro adaptado:** un pasa bajos en lugar de la suma de cinco muestras, con dos cortes.
- **Reloj:** el paso entre símbolos puede ser algo mayor o menor, ±60 partes por millón.
- **Fase:** diez posiciones por símbolo en vez de cinco. Como caen entre muestras, se **interpola** en línea recta.
- **Una sola polaridad:** la lección del gemelo.

La media móvil se calcula con una **suma deslizante**: en cada paso entra una muestra y sale otra. Cuesta lo mismo sea la ventana de 12 o de 1200 ms.

### El lector de tramas, otra vez

```kotlin
/**
 * Finds 0x7E flags, removes stuffed zeros and returns a
 * frame (without CRC) when its CRC-16/X-25 is right.
 */
private class HdlcScanner {
  private val buf = ByteArray(MAX_BITS + 16)
  private var count = 0
  private var ones = 0
  private var inFrame = false

  fun reset() { count = 0; ones = 0; inFrame = false }

  fun feed(b: Int): ByteArray? {
    if (b == 1) {
      ones++
      if (ones > 6) { inFrame = false; count = 0 }
      else if (inFrame) push(1)
      return null
    }
    var out: ByteArray? = null
    when (ones) {
      6 -> {
        if (inFrame) out = finish()
        inFrame = true
        count = 0
      }
      5 -> Unit // stuffed zero
      else -> if (inFrame) push(0)
    }
    ones = 0
    return out
  }

  private fun push(v: Int) {
    if (count >= buf.size) {
      inFrame = false; count = 0; return
    }
    buf[count++] = v.toByte()
  }

  private fun finish(): ByteArray? {
    // the closing flag's leading 0 and its six 1s
    val bits = count - 7
    if (bits < 144 || bits % 8 != 0) return null
    val bytes = ByteArray(bits / 8)
    for (i in bytes.indices) {
      var v = 0
      for (k in 0 until 8) v =
        v or (buf[i * 8 + k].toInt() shl k)
      bytes[i] = v.toByte()
    }
    val fcs = (
      bytes[bytes.size - 2].toInt() and 0xff
    ) or (
      (bytes[bytes.size - 1].toInt() and 0xff) shl 8
    )
    return if (
      Gmsk9k6Decoder.crc16X25(
        bytes, bytes.size - 2
      ) == fcs
    ) bytes.copyOf(bytes.size - 2) else null
  }

  companion object {
    private const val MAX_BITS = 8 * 1_026 + 8
  }
}
```

Es la misma máquina de estados, escrita de nuevo con un arreglo de bytes de tamaño fijo en lugar de una lista de booleanos. Va más deprisa y no pide memoria.

—Dos implementaciones de lo mismo —dijo Teseo.

—Y ya no coinciden del todo. La de en vivo admite tramas desde 136 bits; esta, desde 144.

```text
trama AX.25 mínima con identificador:
14 (direcciones) + 1 (control) + 1 (PID)
+ 2 (CRC) = 18 bytes = 144 bits
```

—La diferencia es un solo byte en el límite inferior. En la práctica apenas importa, y la coherencia filtra después. Pero es el tipo de divergencia que crece. Un único lector de HDLC compartido sería mejor.

## Escena 10: Elevar al cuadrado para ver la portadora

—Queda la joya del expediente. ¿Cómo mides la frecuencia central de una señal que **salta** entre dos frecuencias y no tiene portadora visible?

Teseo no encontró respuesta.

—Eleva la señal compleja al cuadrado. ¿Qué le pasa a un número de ángulo φ?

```text
(e^(jφ))² = e^(j2φ)
```

—El ángulo se duplica. Se duplican la frecuencia central y la desviación.

—En esta modulación, la relación entre la desviación y los baudios es tal que, al duplicarla, aparecen **dos rayas finas** y definidas.

```text
rayas en: 2 × desvío − baudios/2
          2 × desvío + baudios/2

a 9600 baudios, separadas 9600 Hz
```

«Desvío» es aquí lo que se busca: cuánto está corrida la portadora respecto del centro. De una señal que parecía una mancha salen dos agujas, y el punto medio entre ellas, dividido entre dos, es la respuesta.

### Exigir las dos agujas

Para cada desvío posible, entre −6000 y +6000 Hz, la puntuación es la **media geométrica** de las potencias en los dos lugares donde deberían estar las rayas:

```text
puntuación = √(inferior × superior) / suelo
```

—¿Por qué un producto y no una suma?

Teseo imaginó una portadora fuerte y solitaria, una interferencia.

—Con la suma, una sola raya enorme daría una puntuación alta. Con el producto, si en el otro lugar solo hay ruido, el resultado se queda pequeño.

—El impostor solo tiene una aguja. Otra propiedad que no puede falsificar con facilidad.

```kotlin
/**
 * Carrier offset of GMSK bursts from the squared
 * signal: squaring a h=0.5 FSK signal produces two
 * lines at 2*offset -+ baud/2. In short windows, every
 * offset is scored by the geometric mean of the two
 * lines over the window's median power; the satellite
 * offset is the median over the ten best bursts.
 */
class CarrierEstimator(
  private val sampleRateHz: Int,
  private val baud: Int,
  private val maxOffsetHz: Double = 6_000.0
) {

  class Estimate(
    val offsetHz: Double?, val candidates: Int
  )

  private class Hit(
    val score: Double,
    val timeSec: Double,
    val offsetHz: Double
  )

  private val hits = ArrayList<Hit>()
  private val window = (0.16 * sampleRateHz).toInt()
  private val hop = (0.02 * sampleRateHz).toInt()
  private val nfft = nextPow2(window) * 2
  private val hann = DoubleArray(window) {
    0.5 - 0.5 * cos(2.0 * PI * it / (window - 1))
  }

  /**
   * [i]/[q]: [count] samples starting at sample
   * [start]; windows are taken only up to [useful].
   */
  fun feed(
    i: FloatArray,
    q: FloatArray,
    count: Int,
    start: Long,
    useful: Int = count
  ) {
    if (count < window) return
    // Low-pass (what is further away is not this
    // signal), then limit impulses to 3x the median
    // amplitude.
    val lp = designLowPass(
      127,
      minOf(
        9_500.0 * baud / 9_600.0 + 1_000.0,
        sampleRateHz * 0.45
      ),
      sampleRateHz.toDouble()
    )
    val h = FloatArray(lp.size) { lp[it].toFloat() }
    val fi = PacketReview.fir(i, h, count)
    val fq = PacketReview.fir(q, h, count)
    val amp = FloatArray(count) {
      sqrt(fi[it] * fi[it] + fq[it] * fq[it])
    }
    val sample = FloatArray((count + 15) / 16) {
      amp[it * 16]
    }.also { it.sort() }
    val limit = 3f * sample[sample.size / 2]
    if (limit <= 0f) return
    val sqI = FloatArray(count)
    val sqQ = FloatArray(count)
    for (k in 0 until count) {
      val g = if (amp[k] > limit) limit / amp[k] else 1f
      val a = fi[k] * g / limit
      val b = fq[k] * g / limit
      sqI[k] = a * a - b * b
      sqQ[k] = 2f * a * b
    }
    val binHz = sampleRateHz.toDouble() / nfft
    val lineBins = (baud / 2.0 / binHz).roundToInt()
    val reach = (2.0 * maxOffsetHz / binHz).toInt()
    val re = DoubleArray(nfft)
    val im = DoubleArray(nfft)
    val power = DoubleArray(nfft)
    val med = DoubleArray(nfft / 8)
    var at = 0
    while (at < useful && at + window <= count) {
      re.fill(0.0)
      im.fill(0.0)
      for (k in 0 until window) {
        re[k] = sqI[at + k] * hann[k];
        im[k] = sqQ[at + k] * hann[k]
      }
      FFT.transform(re, im)
      for (k in 0 until nfft) power[k] =
        re[k] * re[k] + im[k] * im[k]
      for (k in med.indices) med[k] = power[k * 8]
      med.sort()
      val floor = med[med.size / 2].coerceAtLeast(1e-30)
      var best = 0.0
      var bestBin = 0
      for (b in -reach..reach) {
        val lo = power[(b - lineBins + 2 * nfft) % nfft]
        val up = power[(b + lineBins + 2 * nfft) % nfft]
        val v = lo * up
        if (v > best) { best = v; bestBin = b }
      }
      val score = sqrt(best) / floor
      if (score >= THRESHOLD) hits.add(
        Hit(
          score,
          (start + at).toDouble() / sampleRateHz,
          bestBin * binHz / 2.0
        )
      )
      at += hop
    }
  }

  fun result(): Estimate {
    val chosen = ArrayList<Hit>()
    for (h in hits.sortedByDescending { it.score }) {
      if (
        chosen.none {
          abs(it.timeSec - h.timeSec) <= 0.3
        }
      ) chosen.add(h)
      if (chosen.size >= MAX_CANDIDATES) break
    }
    if (chosen.isEmpty()) return Estimate(null, 0)
    val top =
      chosen.take(10).map { it.offsetHz }.sorted()
    val median = if (top.size % 2 == 1) top[
      top.size / 2
    ] else (
      top[top.size / 2 - 1] + top[top.size / 2]
    ) / 2.0
    // One or two lucky windows of noise are not a
    // measurement.
    return Estimate(
      if (
        chosen.size >= MIN_CANDIDATES
      ) median else null,
      chosen.size
    )
  }

  companion object {
    private const val THRESHOLD = 70.0
    private const val MAX_CANDIDATES = 60
    private const val MIN_CANDIDATES = 3
    private fun nextPow2(n: Int): Int {
      var v = 1; while (v < n) v *= 2; return v
    }
  }
}
```

### Los detalles que hacen robusta la medida

1. Un filtro previo quita lo que está demasiado lejos para ser la señal.
2. Un **limitador** recorta lo que supere tres veces la amplitud mediana. Al elevar al cuadrado, un chispazo se haría enorme.
3. Ventanas de 160 ms que avanzan de 20 en 20, para atrapar ráfagas cortas.
4. Solo cuentan las ventanas con puntuación de 70 o más.
5. De ellas se eligen las mejores que estén separadas más de 0,3 segundos, hasta 60, para no contar la misma ráfaga muchas veces.
6. El resultado es la **mediana** de las diez mejores.
7. Con menos de 3 candidatas, la respuesta es `null`: *una o dos ventanas afortunadas de ruido no son una medición*.

### Medir no es sintonizar

El comentario del revisor termina con una frase importante: el desvío estimado **se informa, nunca se suma a la sintonía** del receptor.

—Si el programa corrigiera solo la sintonía con una medida equivocada —dijo Teseo—, las pasadas siguientes empezarían mal sin que nadie lo supiera.

## Escena 11: El otro medidor

El archivo contiene un tercer personaje. Algunos satélites envían telemetría en **BPSK** a 1200 baudios. La aplicación no la decodifica, pero sí localiza dónde está en la grabación, para avisar si quedó fuera de la banda que un programa externo podría oír.

```kotlin
/**
 * Where a BPSK 1200 downlink (FUNcube / AO-73) sits in
 * the recorded I/Q. Same method as the PC analyser:
 * first find the 500 Hz slot whose matched-filtered
 * envelope shows the 1200 baud clock line, then measure
 * the line of the squared signal (2 x carrier) in 4 s
 * windows and fit a straight, slowly drifting track
 * that ignores other carriers. It only measures the
 * position (for the "outside the audio passband"
 * warning): it decodes nothing and is not proof that
 * the satellite was received.
 */
object BpskCarrier {

  class Estimate(
    /** Carrier at [timeSec], Hz from the I/Q centre. */
    val hz: Double,
    val driftHzPerSec: Double,
    val timeSec: Double,
    /**
     * Seconds of the recording covered by windows that
     * agree with the track.
     */
    val fromSec: Double,
    val toSec: Double,
    val windows: Int
  )

  private const val INPUT = 48_000
  private const val RATE = 9_600
  private const val DECIM = INPUT / RATE

  private class Point(
    val t: Double, val hz: Double, val q: Double
  )

  fun estimate(
    source: PacketReview.IqSource,
    totalSamples: Long,
    sampleRateHz: Int = INPUT,
    cancelled: () -> Boolean = { false }
  ): Estimate? {
    if (sampleRateHz != INPUT) return null
    // At most 20 minutes (a pass is shorter); the
    // working copy is 9600 sps.
    val n = totalSamples.coerceAtMost(INPUT * 1_200L)
    val outN = (n / DECIM).toInt()
    if (outN < RATE * 30) return null
    val yi = FloatArray(outN)
    val yq = FloatArray(outN)
    val channel = designLowPass(
      201, 2_400.0, INPUT.toDouble()
    ).let { d ->
      FloatArray(d.size) { d[it].toFloat() }
    }
    val rrc = rrc(0.5, RATE / 1_200, 8)

    // 1. Which slot holds a 1200 baud signal?
    var bestSlot = 0.0
    var bestScore = 0.0
    var bestTop = DoubleArray(0)
    var slot = -3_000.0
    while (slot <= 3_000.0) {
      if (cancelled()) return null
      toBaseband(source, n, slot, channel, yi, yq)
      val fi = PacketReview.fir(yi, rrc)
      val fq = PacketReview.fir(yq, rrc)
      val scores = ArrayList<Double>()
      var a = 0
      while (a + 8 * RATE <= outN) {
        scores.add(clockLine(fi, fq, a, 8 * RATE))
        a += 8 * RATE
      }
      scores.sortDescending()
      val top = scores.take(8).toDoubleArray()
      val sum = top.sum()
      if (sum > bestScore) {
        bestScore = sum; bestSlot = slot; bestTop = top
      }
      slot += 500.0
    }
    if (
      bestTop.isEmpty() ||
        bestTop.sorted()[bestTop.size / 2] < 6.0
    ) return null

    // 2. The carrier track.
    toBaseband(source, n, bestSlot, channel, yi, yq)
    val nfft = 1 shl 17
    val re = DoubleArray(nfft)
    val im = DoubleArray(nfft)
    val mag = DoubleArray(nfft)
    val med = DoubleArray(nfft / 16)
    val window = 4 * RATE
    val binHz = RATE.toDouble() / nfft
    val reach = (1_100.0 / binHz).toInt()
    val points = ArrayList<Point>()
    var a = 0
    while (a + window <= outN) {
      if (cancelled()) return null
      re.fill(0.0)
      im.fill(0.0)
      for (k in 0 until window) {
        val w =
          0.5 - 0.5 * cos(2.0 * PI * k / (window - 1))
        re[k] = (
          yi[a + k] * yi[a + k] - yq[a + k] * yq[a + k]
        ) * w
        im[k] = 2.0 * yi[a + k] * yq[a + k] * w
      }
      FFT.transform(re, im)
      for (k in 0 until nfft) mag[k] =
        sqrt(re[k] * re[k] + im[k] * im[k])
      for (k in med.indices) med[k] = mag[k * 16]
      med.sort()
      val floor = med[med.size / 2].coerceAtLeast(1e-30)
      var best = 0.0
      var bin = 0
      for (b in -reach..reach) {
        val v = mag[(b + nfft) % nfft]
        if (v > best) { best = v; bin = b }
      }
      if (best / floor > 8.0) points.add(
        Point(
          (a + window / 2.0) / RATE,
          bestSlot + bin * binHz / 2.0,
          best / floor
        )
      )
      a += window / 2
    }
    // Robust line: the pair of points whose line
    // gathers the most weight (drift below 3 Hz/s).
    var bestWeight = 0.0
    var inliers: List<Point> = emptyList()
    val strongest =
      points.sortedByDescending { it.q }.take(120)
    for (x in strongest.indices) {
      for (z in x + 1 until strongest.size) {
        val p = strongest[x]
        val r = strongest[z]
        if (abs(p.t - r.t) < 6.0) continue
        val slope = (r.hz - p.hz) / (r.t - p.t)
        if (abs(slope) >= 3.0) continue
        var weight = 0.0
        for (o in strongest) if (
          abs(o.hz - p.hz - slope * (o.t - p.t)) < 8.0
        ) weight += o.q
        if (weight > bestWeight) {
          bestWeight = weight
          inliers = strongest.filter {
            abs(
              it.hz - p.hz - slope * (it.t - p.t)
            ) < 8.0
          }
        }
      }
    }
    if (inliers.size < 4) return null
    val sw = inliers.sumOf { it.q }
    val mt = inliers.sumOf { it.q * it.t } / sw
    val mf = inliers.sumOf { it.q * it.hz } / sw
    val variance =
      inliers.sumOf { it.q * (it.t - mt) * (it.t - mt) }
    val slope = if (variance > 0) inliers.sumOf {
      it.q * (it.t - mt) * (it.hz - mf)
    } / variance else 0.0
    val from = inliers.minOf { it.t }
    val to = inliers.maxOf { it.t }
    val middle = (from + to) / 2.0
    return Estimate(
      mf + slope * (middle - mt),
      slope,
      middle,
      from,
      to,
      inliers.size
    )
  }

  /**
   * Mixes [f0] to zero, low-passes and keeps every
   * fifth sample, reading the recording one second at a
   * time.
   */
  private fun toBaseband(
    source: PacketReview.IqSource,
    n: Long,
    f0: Double,
    h: FloatArray,
    outI: FloatArray,
    outQ: FloatArray
  ) {
    val chunk = INPUT
    val half = h.size / 2
    val size = chunk + h.size
    val ri = FloatArray(size)
    val rq = FloatArray(size)
    val mi = FloatArray(size)
    val mq = FloatArray(size)
    val inc = -2.0 * PI * f0 / INPUT
    var first = 0
    while (first < outI.size) {
      val count =
        minOf(chunk / DECIM, outI.size - first)
      val from = (
        first.toLong() * DECIM - half
      ).coerceAtLeast(0L)
      val got = source.read(
        from,
        ri,
        rq,
        minOf(size.toLong(), n - from).toInt()
      )
      for (k in 0 until got) {
        val phase = inc * ((from + k) % (INPUT * 10L))
        val c = cos(phase)
        val s = sin(phase)
        mi[k] = (ri[k] * c - rq[k] * s).toFloat()
        mq[k] = (ri[k] * s + rq[k] * c).toFloat()
      }
      for (k in 0 until count) {
        val centre =
          ((first + k).toLong() * DECIM - from).toInt()
        var a = 0f
        var b = 0f
        for (t in h.indices) {
          val x = centre + half - t
          if (x >= 0 && x < got) {
            a += h[t] * mi[x]; b += h[t] * mq[x]
          }
        }
        outI[first + k] = a
        outQ[first + k] = b
      }
      first += count
    }
  }

  /**
   * Strength of the symbol-clock line (1194..1210 Hz)
   * of |y|^2 over the median between 900 and 1500 Hz.
   */
  private fun clockLine(
    i: FloatArray, q: FloatArray, from: Int, length: Int
  ): Double {
    val nfft = 1 shl 17
    val re = DoubleArray(nfft)
    val im = DoubleArray(nfft)
    var mean = 0.0
    for (k in 0 until length) {
      val p = (
        i[from + k] * i[from + k] + q[from + k] * q[
          from + k
        ]
      ).toDouble()
      re[k] = p
      mean += p
    }
    mean /= length
    for (k in 0 until length) re[k] = (re[k] - mean) * (
      0.5 - 0.5 * cos(2.0 * PI * k / (length - 1))
    )
    FFT.transform(re, im)
    val binHz = RATE.toDouble() / nfft
    fun mag(k: Int) =
      sqrt(re[k] * re[k] + im[k] * im[k])
    val low = (900 / binHz).toInt()
    val around = DoubleArray(
      ((1_500 - 900) / binHz).toInt()
    ) { mag(low + it) }
    around.sort()
    var best = 0.0
    for (
      k in (1_194 / binHz).toInt()..(1_210 / binHz)
        .toInt()
    ) best = maxOf(best, mag(k))
    return best / (around[around.size / 2] + 1e-12)
  }

  private fun rrc(
    alpha: Double, sps: Int, span: Int
  ): FloatArray {
    val h = DoubleArray(2 * span * sps + 1) { n ->
      val t = (n - span * sps).toDouble() / sps
      when {
        t == 0.0 -> 1 - alpha + 4 * alpha / PI
        abs(
          abs(t) - 1 / (4 * alpha)
        ) < 1e-9 -> alpha / sqrt(2.0) * (
          (1 + 2 / PI) * sin(PI / 4 / alpha) + (
            1 - 2 / PI
          ) * cos(PI / 4 / alpha)
        )
        else -> (
          sin(
            PI * t * (1 - alpha)
          ) + 4 * alpha * t * cos(PI * t * (1 + alpha))
        ) / (
          PI * t * (
            1 - (4 * alpha * t) * (4 * alpha * t)
          )
        )
      }
    }
    val energy = sqrt(h.sumOf { it * it })
    return FloatArray(h.size) {
      (h[it] / energy).toFloat()
    }
  }
}
```

El comentario es tajante: **solo mide la posición**. No decodifica nada y **no es prueba de que el satélite se haya recibido**.

### Cómo trabaja

Primero busca **dónde** hay una señal de 1200 baudios. Prueba franjas cada 500 Hz entre −3000 y +3000. En cada una calcula la potencia de la envolvente filtrada y busca una raya cerca de 1200 Hz: el latido del **reloj de símbolos**.

El filtro usado es un **coseno alzado en raíz** (`rrc`), la pareja estándar del filtro del emisor en muchas señales digitales.

Después mide la portadora elevando al cuadrado, en ventanas de 4 segundos. En BPSK, el cuadrado elimina los saltos de fase y deja una raya en el **doble** de la frecuencia de portadora; por eso el resultado se divide entre dos.

### Una recta entre mentirosos

De los puntos medidos, algunos son de otras señales. Un ajuste por mínimos cuadrados se dejaría arrastrar. La función usa una idea emparentada con **RANSAC**:

1. Toma las 120 mejores medidas.
2. Para cada **pareja** separada más de 6 segundos, traza su recta, si deriva menos de 3 Hz/s.
3. Suma el peso de las medidas que caen a menos de 8 Hz de esa recta.
4. Gana la recta que reúne más apoyo.
5. Con sus partidarias, y solo con ellas, hace el ajuste ponderado final.

—No se pregunta cuál es la recta media —dijo Teseo—, sino qué recta explica a más testigos. Los demás no votan.

—Y como solo hay 120 puntos, se pueden probar **todas** las parejas, sin azar. El resultado es el mismo cada vez.

La media ponderada centra los tiempos antes de ajustar, otro cuidado de acondicionamiento numérico. Con menos de 4 partidarias, no hay respuesta.

## Escena 12: Las pruebas de la segunda mirada

La prueba del revisor reproduce el caso de un satélite real en forma sintética: doce ráfagas de 9600 a −4170 Hz del centro. Exige medir el desvío con un error menor de 150 Hz y recuperar al menos 10 de las 12 tramas, con los bytes exactos.

Y hay una prueba especialmente ingeniosa.

—Toma la grabación y la **invierte en el tiempo**. ¿Qué queda?

Teseo pensó.

—La misma energía, en las mismas frecuencias, con las mismas ráfagas. Un medidor de potencia no notaría diferencia. Pero los bits están al revés: no hay ninguna trama válida.

—Es un **control negativo** casi perfecto: se parece en todo a la señal salvo en lo único que importa. El revisor debe devolver cero tramas. Después se le dan 60 segundos de ruido: cero tramas y ningún desvío medido.

> **Axioma del arquitecto.** El mejor control negativo es el que engañaría a un detector superficial.

## Lo aprendido

### Protocolos

- Una señal digital se construye por capas y se deshace en orden inverso.
- El aleatorizador autosincronizante se descifra solo con lo recibido, y multiplica por tres los errores.
- NRZI codifica en los cambios.
- HDLC delimita con banderas y relleno de bits.
- Un CRC de 16 bits es fuerte, pero no infalible ante muchas candidatas.

### Algoritmos

- Probar todas las fases evita depender de un lazo de reloj.
- Con la grabación entera: filtros de retardo cero, medias centradas y dos pasadas.
- El cuadrado de la señal revela la frecuencia central.
- La media geométrica exige las dos rayas.
- Buscar la recta con más apoyo resiste a los valores ajenos.

### Hallazgos

- Un tercio de los lectores en vivo son redundantes.
- Los dos lectores HDLC difieren en un byte en su límite inferior.

## Ejercicios para la próxima guardia

1. ¿Cuántas muestras por bit hay a 2400 baudios con 48 000 muestras por segundo? ¿Cuántos lectores crea un frente?
2. Descifra el relleno: tras la bandera llega `1111101`. ¿Qué datos entrega HDLC?
3. Un bit recibido mal en una señal aleatorizada, ¿cuántos errores produce antes de NRZI?
4. Con rayas en −12 960 y −3 360 Hz en el espectro del cuadrado, ¿cuál es el desvío de la portadora?
5. ¿Por qué invertir el tiempo no sería un buen control para un detector que solo midiera potencia?

## Respuestas

1. 20 muestras; 20 fases × 3 = 60 lectores.
2. `111111`: los cinco unos, se descarta el cero de relleno y llega un uno más. Son seis unos.
3. Tres.
4. El punto medio es −8 160; dividido entre 2, −4 080 Hz. La separación es 9 600, como debe.
5. Porque la potencia no cambia: el detector respondería lo mismo, y el control no distinguiría nada.

## En el próximo capítulo

La doctora Valcárcel dejó sobre la mesa dos expedientes. Uno no tenía sello. El otro tenía uno antiguo, tachado.

—El primero trata de fotografías que llegan como silbidos. El segundo, de imágenes digitales de un satélite meteorológico.

—¿Y funcionan?

—En el primero, la cadena se rompe en un punto concreto y vas a encontrarlo tú. El segundo hubo que reabrirlo entero. **Capítulo 11: Las imágenes: dos casos difíciles**.

---

[← Anterior](09-el-impostor-mas-ruidoso.md) · [Índice](README.md) · [Siguiente →](11-las-imagenes-dos-casos-dificiles.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
