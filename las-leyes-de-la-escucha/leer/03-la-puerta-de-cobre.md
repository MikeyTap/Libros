[← Anterior](02-el-censo-de-los-cielos.md) · [Índice](README.md) · [Siguiente →](04-tres-mensajeros-y-dos-colas.md)

# Capítulo 3. La puerta de cobre

## Escena 1: El aparato mudo

El receptor estaba conectado. Una pequeña luz indicaba que tenía corriente. En la consola no aparecía nada.

—Está encendido y no entrega datos —dijo Teseo—. ¿Está averiado?

—¿Le has pedido algo?

—No.

—Un aparato USB no habla por iniciativa propia. El teléfono es el **anfitrión**: es él quien inicia cada conversación.

Valcárcel dibujó tres cajas dentro del receptor:

1. Un **sintonizador** (el chip R828D), que elige una porción del espectro y la baja a una frecuencia manejable.
2. Un **demodulador** (el chip RTL2832U), que convierte esa señal en números, la filtra y la remuestrea.
3. Un **puente USB**, dentro del mismo RTL2832U, que envía los números al teléfono.

—El teléfono solo puede tocar el segundo y el tercero. ¿Cómo le habla al primero?

—¿A través del segundo?

—Exacto. El RTL2832U tiene un puente **I2C**, un bus sencillo de dos hilos que une chips dentro de un circuito. Hablaremos con el sintonizador por medio de un intermediario.

> **Nota de origen.** El controlador que vas a estudiar está portado a Kotlin desde `librtlsdr` (proyecto osmocom `rtl-sdr`), con cambios de la rama de RTL-SDR Blog. Copyright (C) 2012-2014 Steve Markgraf; 2012 Dimitri Stolnikov; y, en el sintonizador, 2013 Mauro Carvalho Chehab y Steve Markgraf. Licencia GPL, versión 2 o posterior. Ese trabajo es la razón por la que esta aplicación se publica bajo GPL.

## Escena 2: Encontrar la puerta

### Identificar el aparato

Todo dispositivo USB declara un **identificador de fabricante** y un **identificador de producto**.

```kotlin
/**
 * A publicly-documented SDR dongle chipset, identified
 * by USB vendor/product ID.
 */
data class KnownSdr(
  val vendorId: Int,
  val productId: Int,
  val label: String
)
```

```kotlin
/**
 * Known SDR USB IDs — extend this list as needed for
 * other dongles.
 */
val KNOWN_SDR_DEVICES = listOf(
  KnownSdr(0x0bda, 0x2832, "RTL-SDR (RTL2832U)"),
  KnownSdr(
    0x0bda, 0x2838, "RTL-SDR (RTL2832U, rebranded)"
  ),
  KnownSdr(0x1d19, 0x1101, "RTL-SDR (Onda/rebranded)"),
  KnownSdr(
    0x0ccd, 0x00b3, "RTL-SDR (Terratec Cinergy)"
  ),
  KnownSdr(0x1d50, 0x6089, "HackRF One"),
  KnownSdr(0x1d50, 0x60a1, "Airspy"),
  KnownSdr(0x1df7, 0x3010, "SDRplay RSP1")
)
```

Los números con `0x` están en hexadecimal.

—La lista incluye HackRF, Airspy y SDRplay —observó Teseo—. ¿La aplicación los maneja?

—Léelo con la Primera Ley. Reconocer no es manejar. El controlador está escrito para una sola combinación: RTL2832U con sintonizador R828D, la del RTL-SDR Blog V4. Los otros aparecen en la lista, pero abrirlos fallará.

### El estado de la conexión

```kotlin
data class SdrConnectionState(
  val connected: Boolean = false,
  val deviceName: String? = null,
  val chipsetLabel: String? = null,
  val vendorId: Int? = null,
  val productId: Int? = null,
  val permissionGranted: Boolean = false
)
```

Todos sus campos tienen un valor por defecto. Escribir `SdrConnectionState()` produce el estado «no hay nada conectado».

```kotlin
private fun matchKnown(device: UsbDevice): KnownSdr? =
  KNOWN_SDR_DEVICES.firstOrNull {
    it.vendorId == device.vendorId &&
      it.productId == device.productId
  }
```

```kotlin
private fun currentState(): SdrConnectionState {
  val device = usbManager.deviceList.values
    .firstOrNull { matchKnown(it) != null }
    ?: return SdrConnectionState()
  val known = matchKnown(device)
  return SdrConnectionState(
    connected = true,
    deviceName = device.deviceName,
    chipsetLabel = known?.label,
    vendorId = device.vendorId,
    productId = device.productId,
    permissionGranted = usbManager.hasPermission(device)
  )
}
```

`firstOrNull` devuelve el primer elemento que cumple la condición, o `null`.

### Un flujo de noticias

El receptor puede conectarse o desconectarse en cualquier momento. Preguntar sin parar sería un desperdicio. Es mejor **recibir avisos**.

```kotlin
/**
 * Emits the current SDR connection state and updates on
 * USB attach/detach/permission events.
 */
fun state(): Flow<SdrConnectionState> = callbackFlow {
  trySend(currentState())

  val receiver = object : BroadcastReceiver() {
    override fun onReceive(
      ctx: Context?, intent: Intent?
    ) {
      trySend(currentState())
    }
  }

  val filter = IntentFilter().apply {
    addAction(UsbManager.ACTION_USB_DEVICE_ATTACHED)
    addAction(UsbManager.ACTION_USB_DEVICE_DETACHED)
    addAction(usbPermissionAction)
  }

  if (
    Build.VERSION.SDK_INT >= Build.VERSION_CODES
      .TIRAMISU
  ) {
    context.registerReceiver(
      receiver, filter, Context.RECEIVER_NOT_EXPORTED
    )
  } else {
    @Suppress("UnspecifiedRegisterReceiverFlag")
    context.registerReceiver(receiver, filter)
  }

  awaitClose {
    runCatching { context.unregisterReceiver(receiver) }
  }
}
```

Aquí aparece un concepto central: el **`Flow`**. Es una secuencia de valores que llegan a lo largo del tiempo. Quien lo **recolecta** recibe cada valor cuando se produce.

`callbackFlow` sirve de adaptador entre el mundo de los avisos de Android y el mundo de los flujos:

1. `trySend(currentState())` envía el estado inicial.
2. Se crea un **receptor de difusión**, un objeto al que Android llama cuando ocurre un suceso.
3. El filtro indica qué sucesos interesan: conexión, desconexión y respuesta al permiso.
4. `awaitClose` mantiene el flujo vivo. Cuando nadie lo escucha, ejecuta su bloque y anula el registro.

—¿Y si se olvidara anular el registro?

—Android seguiría llamando a un objeto que ya no sirve, y ese objeto retendría memoria. Es una **fuga**. Todo recurso que se abre necesita un lugar donde cerrarse.

La condición sobre `Build.VERSION.SDK_INT` elige la forma de registro según la versión de Android. `RECEIVER_NOT_EXPORTED` indica que otras aplicaciones no pueden enviarle mensajes.

### Pedir permiso

```kotlin
/**
 * Prompts the user for permission to access the
 * currently-detected SDR device, if any.
 */
fun requestPermission() {
  val device = usbManager.deviceList.values
    .firstOrNull { matchKnown(it) != null }
    ?: return
  val flags = if (
    Build.VERSION.SDK_INT >= Build.VERSION_CODES.S
  ) PendingIntent.FLAG_MUTABLE else 0
  val pendingIntent = PendingIntent.getBroadcast(
    context, 0, Intent(usbPermissionAction).setPackage(
      context.packageName
    ), flags
  )
  usbManager.requestPermission(device, pendingIntent)
}
```

Un `PendingIntent` es un mensaje preparado que se entrega a Android para que lo envíe después en nombre de la aplicación. `setPackage` lo dirige solo a ella. La acción se construye con el nombre del paquete, para que sea propia:

```kotlin
/**
 * Private to this app: built from its own package name.
 */
private val usbPermissionAction =
  "${context.packageName}.USB_PERMISSION"
```

El símbolo `${...}` dentro de una cadena es una **plantilla**: inserta el valor de una expresión.

### Abrir

```kotlin
/**
 * Opens the detected SDR (permission must already be
 * granted), claims its bulk-IN endpoint, and hands back
 * a driver ready to be initialized. Returns null if
 * there's no matching device, no permission, or no
 * usable interface/endpoint.
 */
fun openRtlSdr(): RtlSdrDevice? {
  val device = usbManager.deviceList.values
    .firstOrNull { matchKnown(it) != null }
    ?: return null
  if (!usbManager.hasPermission(device)) return null
  if (device.interfaceCount == 0) return null

  val usbInterface = device.getInterface(0)
  var bulkIn: UsbEndpoint? = null
  for (i in 0 until usbInterface.endpointCount) {
    val ep = usbInterface.getEndpoint(i)
    if (
      ep.direction == UsbConstants.USB_DIR_IN &&
        ep.type == UsbConstants.USB_ENDPOINT_XFER_BULK
    ) {
      bulkIn = ep
      break
    }
  }
  if (bulkIn == null) return null

  val connection =
    usbManager.openDevice(device) ?: return null
  val isBlogV4 = (
    device.manufacturerName ?: ""
  ).contains("RTLSDRBlog", ignoreCase = true) &&
    (device.productName ?: "").contains(
      "V4", ignoreCase = true
    )

  return RtlSdrDevice(
    connection, usbInterface, bulkIn, isBlogV4
  )
}
```

La función es una cadena de **guardas**. Cada condición que falla devuelve `null` de inmediato:

1. ¿Hay un aparato conocido?
2. ¿Hay permiso?
3. ¿Tiene alguna interfaz?
4. ¿Tiene un **extremo** de entrada de tipo *bulk*?
5. ¿Se puede abrir?

Un **extremo** (*endpoint*) es un canal de datos. Los de tipo **bulk** transportan grandes cantidades con comprobación de errores. Por ahí llegarán las muestras.

El bucle `for (i in 0 until n)` recorre de 0 a n−1. `break` lo interrumpe.

Por último se lee el nombre del fabricante y del producto para saber si es un Blog V4, que lleva un circuito adicional para onda corta.

El comentario de la clase afirma que todavía no se decodifican muestras. La función `openRtlSdr` demuestra lo contrario. Otro comentario que envejeció.

## Escena 3: El idioma de los registros

—Un **registro** —explicó la doctora— es una pequeña casilla de memoria dentro de un chip. Escribir en ella cambia su comportamiento. No hay funciones llamadas «sintonizar». Hay casillas.

### Dos clases de transferencia

- **De control:** mensajes cortos para configurar.
- **Bulk:** el torrente de muestras.

Una transferencia de control lleva, entre otros datos, dos números llamados `wValue` e `wIndex`. El RTL2832U los usa para saber **a qué casilla** va el mensaje.

```kotlin
/**
 * USB block indices, straight from the RTL2832U vendor
 * protocol (librtlsdr `enum blocks`).
 */
object Rtl2832Block {
  const val DEMODB = 0
  const val USBB = 1
  const val SYSB = 2
  const val TUNB = 3
  const val ROMB = 4
  const val IRB = 5
  const val IICB = 6
}
```

```kotlin
/**
 * SYS block register addresses (librtlsdr `enum
 * sys_reg`) — full 16-bit values, passed straight
 * through as wValue exactly like rtlsdr_write_reg(dev,
 * SYSB, DEMOD_CTL, ...) does.
 */
object SysRegFull {
  const val DEMOD_CTL = 0x3000
  const val GPO = 0x3001
  const val GPD = 0x3004
  const val GPOE = 0x3003
  const val DEMOD_CTL_1 = 0x300b
}
```

```kotlin
object UsbReg {
  const val USB_SYSCTL = 0x2000
  const val USB_EPA_MAXPKT = 0x2158
  const val USB_EPA_CTL = 0x2148
}
```

Los bloques son las regiones del chip. Observa el estilo: un `object` con constantes crea un espacio de nombres. `Rtl2832Block.IICB` dice mucho más que el número 6.

### Las operaciones básicas

```kotlin
fun readArray(
  block: Int, addr: Int, len: Int
): ByteArray {
  val buf = ByteArray(len)
  val index = block shl 8
  connection.controlTransfer(
    ctrlIn, 0, addr, index, buf, len, timeoutMs
  )
  return buf
}
```

```kotlin
/**
 * Returns the number of bytes transferred, or a
 * negative value on failure.
 */
fun writeArray(
  block: Int, addr: Int, data: ByteArray
): Int {
  val index = (block shl 8) or 0x10
  return connection.controlTransfer(
    ctrlOut, 0, addr, index, data, data.size, timeoutMs
  )
}
```

`block shl 8` desplaza el número de bloque ocho bits a la izquierda. `or 0x10` enciende el bit que significa «escritura».

```text
bloque IICB = 6          0000 0110
6 shl 8                  0000 0110 0000 0000
or 0x10                  0000 0110 0001 0000
                              = 0x0610
```

Con un solo número se envían dos informaciones: **a dónde** y **qué operación**. Empaquetar campos dentro de los bits de un entero es el pan de cada día en un controlador.

### El orden de los bytes

—Un registro de 16 bits ocupa dos bytes. ¿Cuál va primero?

```kotlin
fun readReg(block: Int, addr: Int, len: Int): Int {
  val data = readArray(block, addr, len)
  return if (len >= 2) (
    (data[1].toInt() and 0xff) shl 8
  ) or (data[0].toInt() and 0xff) else (
    data[0].toInt() and 0xff
  )
}
```

```kotlin
fun writeReg(
  block: Int, addr: Int, value: Int, len: Int
) {
  val data = ByteArray(2)
  if (len == 1) {
    data[0] = (value and 0xff).toByte()
  } else {
    data[0] = ((value shr 8) and 0xff).toByte()
  }
  data[1] = (value and 0xff).toByte()
  val index = (block shl 8) or 0x10
  connection.controlTransfer(
    ctrlOut, 0, addr, index, data, len, timeoutMs
  )
}
```

—Al **leer** —descubrió Teseo—, el byte 1 es el alto y el byte 0 el bajo. Al **escribir** dos bytes, se envía primero el alto. Los órdenes son opuestos.

—Y es deliberado: se ha conservado la codificación exacta de `librtlsdr`, un controlador que funciona con este chip. El orden «alto primero» se llama *big-endian*; el contrario, *little-endian*. En un controlador no se «corrige» una rareza sin tener el aparato delante.

Fíjate en `writeReg` con `len == 1`: ambos bytes reciben el valor bajo, pero solo se transmite uno.

### El demodulador

```kotlin
fun demodReadReg(page: Int, addr: Int, len: Int): Int {
  val a = (addr shl 8) or 0x20
  val buf = ByteArray(len.coerceAtLeast(2))
  connection.controlTransfer(
    ctrlIn, 0, a, page, buf, len, timeoutMs
  )
  return if (len >= 2) (
    (buf[1].toInt() and 0xff) shl 8
  ) or (buf[0].toInt() and 0xff) else (
    buf[0].toInt() and 0xff
  )
}
```

```kotlin
fun demodWriteReg(
  page: Int, addr: Int, value: Int, len: Int
) {
  val a = (addr shl 8) or 0x20
  val index = 0x10 or page
  val data = ByteArray(2)
  if (len == 1) {
    data[0] = (value and 0xff).toByte()
  } else {
    data[0] = ((value shr 8) and 0xff).toByte()
  }
  data[1] = (value and 0xff).toByte()
  connection.controlTransfer(
    ctrlOut, 0, a, index, data, len, timeoutMs
  )
  // librtlsdr always follows a demod write with this
  // read; some dongles need it to latch.
  demodReadReg(0x0a, 0x01, 1)
}
```

Los registros del demodulador se organizan en **páginas**. La dirección se codifica como `(addr shl 8) or 0x20`.

La última línea de la escritura es curiosa: después de escribir, **lee** otro registro y descarta el resultado.

—Parece inútil —dijo Teseo.

—El comentario explica que el controlador de referencia hace siempre esa lectura y que algunos aparatos la necesitan para fijar el valor. Es conocimiento obtenido a fuerza de experiencia. Quien la borrara por «limpieza» introduciría un fallo que quizá solo apareciera en ciertos aparatos.

> **Axioma del arquitecto.** Antes de quitar una línea que parece sobrar, averigua quién la puso y por qué.

### El puente I2C

```kotlin
fun setI2cRepeater(on: Boolean) {
  demodWriteReg(1, 0x01, if (on) 0x18 else 0x10, 1)
}
```

```kotlin
fun i2cWriteReg(i2cAddr: Int, reg: Int, value: Int) {
  writeArray(
    Rtl2832Block.IICB,
    i2cAddr,
    byteArrayOf(reg.toByte(), value.toByte())
  )
}
```

```kotlin
fun i2cReadReg(i2cAddr: Int, reg: Int): Int {
  writeArray(
    Rtl2832Block.IICB,
    i2cAddr,
    byteArrayOf(reg.toByte())
  )
  return readArray(Rtl2832Block.IICB, i2cAddr, 1)[
    0
  ].toInt() and 0xff
}
```

```kotlin
fun i2cWrite(i2cAddr: Int, buf: ByteArray): Int =
  writeArray(Rtl2832Block.IICB, i2cAddr, buf)
```

```kotlin
fun i2cRead(i2cAddr: Int, len: Int): ByteArray {
  return readArray(Rtl2832Block.IICB, i2cAddr, len)
}
```

El **repetidor I2C** es una compuerta. Se abre para hablar con el sintonizador y se cierra al terminar. Para leer un registro por I2C se hacen dos pasos: escribir el número del registro y después leer.

### Las patillas

Un **GPIO** es una patilla del chip que el programa puede poner en alto o en bajo.

```kotlin
fun setGpioOutput(gpio: Int) {
  val bit = 1 shl gpio
  val d = readReg(Rtl2832Block.SYSB, SysRegFull.GPD, 1)
  writeReg(
    Rtl2832Block.SYSB,
    SysRegFull.GPD,
    d and bit.inv(),
    1
  )
  val oe =
    readReg(Rtl2832Block.SYSB, SysRegFull.GPOE, 1)
  writeReg(
    Rtl2832Block.SYSB, SysRegFull.GPOE, oe or bit, 1
  )
}
```

```kotlin
fun setGpioBit(gpio: Int, on: Boolean) {
  val bit = 1 shl gpio
  val r = readReg(Rtl2832Block.SYSB, SysRegFull.GPO, 1)
  writeReg(
    Rtl2832Block.SYSB,
    SysRegFull.GPO,
    if (on) (r or bit) else (r and bit.inv()),
    1
  )
}
```

```kotlin
fun setBiasTeeGpio(gpio: Int, on: Boolean) {
  setGpioOutput(gpio)
  setGpioBit(gpio, on)
}
```

Estas funciones muestran la maniobra más común con registros: **leer, modificar, escribir**.

```text
bit    = 1 shl 5          0010 0000
encender:  r or bit       pone ese bit a 1
apagar:    r and bit.inv()   lo pone a 0
```

`inv()` invierte todos los bits. Los demás bits del registro se conservan.

El nombre `setBiasTeeGpio` merece cuidado. Un *bias tee* es un circuito que envía alimentación por el cable de antena. La función sirve para manejar una patilla cualquiera con ese fin. En el código que verás se llama con la patilla 5, para conmutar el circuito de onda corta del Blog V4. Ninguna pantalla de la aplicación activa la alimentación de antena.

## Escena 4: Despertar al receptor

```kotlin
class RtlSdrDevice(
  private val connection: UsbDeviceConnection,
  private val usbInterface: UsbInterface,
  private val bulkEndpoint: UsbEndpoint,
  private val isBlogV4: Boolean
) {
  private val io = UsbControlIo(connection)
  private var tuner: R82xxTuner? = null
```

El constructor recibe la conexión, la interfaz, el extremo y un indicador. Esos objetos llegan **de fuera**: la clase no los busca. Esto se llama **inyección de dependencias** en su forma más sencilla.

### La secuencia de apertura

```kotlin
/**
 * RTL-SDR Blog V4 keeps the RTL2832U's default 28.8MHz
 * crystal (that's what enables its built-in HF
 * upconverter); a bare R828D dongle would use 16MHz
 * here instead.
 */
private val xtalHz = 28_800_000

var sampleRateHz: Int = 2_048_000
  private set
```

La expresión `private set` permite que cualquiera **lea** la frecuencia de muestreo y que solo la clase la **cambie**.

```kotlin
/**
 * Claims the interface and brings the chip up. Returns
 * false if no R828D tuner answers.
 */
fun open(): Boolean {
  if (
    !connection.claimInterface(usbInterface, true)
  ) return false

  io.writeReg(
    Rtl2832Block.USBB, UsbReg.USB_SYSCTL, 0x09, 1
  )
  initBaseband()

  io.setI2cRepeater(true)
  val found = R82xxTuner.probeR828d(io)
  if (!found) {
    io.setI2cRepeater(false)
    return false
  }

  io.demodWriteReg(1, 0xb1, 0x1a, 1) // disable Zero-IF
  // in-phase ADC input only
  io.demodWriteReg(0, 0x08, 0x4d, 1)
  setIfFreq(R82XX_IF_FREQ)
  // enable spectrum inversion
  io.demodWriteReg(1, 0x15, 0x01, 1)

  val t =
    R82xxTuner(io, R828D_I2C_ADDR, xtalHz, isBlogV4)
  tunerInitOk = t.init()
  tuner = t

  io.setI2cRepeater(false)
  return true
}
```

El orden es estricto:

1. Reclamar la interfaz USB, para usarla en exclusiva.
2. Preparar la banda base del demodulador.
3. Abrir el puente I2C y **sondear** el sintonizador.
4. Si no responde, cerrar el puente y devolver `false`.
5. Configurar el demodulador para trabajar con una **frecuencia intermedia**.
6. Inicializar el sintonizador.
7. Cerrar el puente.

Una **frecuencia intermedia** (FI) es una frecuencia fija y más baja a la que el sintonizador traslada lo que recibe. El demodulador debe saber cuál es para completar el traslado hasta cero.

Dos indicadores informan del estado:

```kotlin
/**
 * False when the tuner rejected its init sequence or
 * never locked — surfaced in the UI so a dead-quiet
 * waterfall can be told apart from a genuinely empty
 * band.
 */
var tunerInitOk: Boolean = false
  private set

/**
 * Whether the tuner's PLL reported lock on the last
 * tuning attempt.
 */
val pllLocked: Boolean
  get() = tuner?.hasLock ?: false
```

El comentario explica su utilidad: distinguir una cascada muda porque el sintonizador falló de una banda realmente vacía.

—La Primera Ley otra vez.

—Un silencio sin explicación invita a inventar una.

```kotlin
private fun initBaseband() {
  io.writeReg(
    Rtl2832Block.USBB, UsbReg.USB_SYSCTL, 0x09, 1
  )
  io.writeReg(
    Rtl2832Block.USBB, UsbReg.USB_EPA_MAXPKT, 0x0002, 2
  )
  io.writeReg(
    Rtl2832Block.USBB, UsbReg.USB_EPA_CTL, 0x1002, 2
  )

  io.writeReg(
    Rtl2832Block.SYSB, SysRegFull.DEMOD_CTL_1, 0x22, 1
  )
  io.writeReg(
    Rtl2832Block.SYSB, SysRegFull.DEMOD_CTL, 0xe8, 1
  )

  io.demodWriteReg(1, 0x01, 0x14, 1) // soft reset on
  io.demodWriteReg(1, 0x01, 0x10, 1) // soft reset off

  io.demodWriteReg(1, 0x15, 0x00, 1)
  io.demodWriteReg(1, 0x16, 0x0000, 2)
  for (i in 0 until 6) io.demodWriteReg(
    1, 0x16 + i, 0x00, 1
  )

  setFir()

  // SDR mode, DAGC off
  io.demodWriteReg(0, 0x19, 0x05, 1)
  io.demodWriteReg(1, 0x93, 0xf0, 1)
  io.demodWriteReg(1, 0x94, 0x0f, 1)
  io.demodWriteReg(1, 0x11, 0x00, 1)
  io.demodWriteReg(1, 0x04, 0x00, 1)
  io.demodWriteReg(0, 0x61, 0x60, 1)
  io.demodWriteReg(0, 0x06, 0x80, 1)
  // zero-IF/DC/IQ estimation enabled (overwritten again
  // post-tuner-probe)
  io.demodWriteReg(1, 0xb1, 0x1b, 1)
  io.demodWriteReg(0, 0x0d, 0x83, 1)
}
```

No intentes memorizar estos números. Son la receta del controlador de referencia: reiniciar, borrar, cargar un filtro, activar el modo SDR.

### El filtro empaquetado

—Hay veinte registros para dieciséis coeficientes —dijo Teseo—. No encaja.

```kotlin
private val FIR_DEFAULT = intArrayOf(
  -54, -36, -41, -40, -32, -14, 14, 53, 101, 156, 215,
  273, 327, 372, 404, 421
)
```

```kotlin
private fun setFir() {
  val fir = IntArray(20)
  for (i in 0 until 8) fir[i] = FIR_DEFAULT[i] and 0xff
  var i = 0
  while (i < 8) {
    val v0 = FIR_DEFAULT[8 + i]
    val v1 = FIR_DEFAULT[8 + i + 1]
    val base = 8 + i * 3 / 2
    fir[base] = (v0 shr 4) and 0xff
    fir[base + 1] =
      ((v0 shl 4) or ((v1 shr 8) and 0x0f)) and 0xff
    fir[base + 2] = v1 and 0xff
    i += 2
  }
  for (idx in fir.indices) io.demodWriteReg(
    1, 0x1c + idx, fir[idx], 1
  )
}
```

Un filtro **FIR** calcula cada salida como una suma ponderada de las últimas entradas. Los pesos son los **coeficientes**. El capítulo 8 lo explica a fondo. Aquí importa su empaquetado:

- Los 8 primeros caben en 8 bits: ocupan 8 bytes.
- Los 8 últimos necesitan 12 bits: 8 × 12 = 96 bits = 12 bytes.
- Total: 20 bytes.

Cada **dos** números de 12 bits se guardan en **tres** bytes:

```text
v0 = aaaaaaaa aaaa     (12 bits)
v1 = bbbb bbbbbbbb     (12 bits)

byte 0 = los 8 bits altos de v0
byte 1 = 4 bajos de v0 | 4 altos de v1
byte 2 = los 8 bits bajos de v1
```

Un ejemplo: el primer coeficiente, −54, se guarda como `0xCA`, que es 202. Es el **complemento a dos**: 256 − 54 = 202.

## Escena 5: La aritmética de las frecuencias

—El chip no entiende «960 000 muestras por segundo» —dijo Valcárcel—. Quiere una **razón** en formato de punto fijo.

### Punto fijo

Un número en **punto fijo** es un entero que se interpreta como dividido por una potencia de dos. Con 22 bits fraccionarios, el número real *x* se guarda como *x* · 2²².

```kotlin
fun setSampleRate(rateHz: Int) {
  var rsampRatio =
    ((xtalHz.toLong() shl 22) / rateHz).toInt()
  rsampRatio = rsampRatio and 0x0ffffffc
  io.demodWriteReg(
    1, 0x9f, (rsampRatio shr 16) and 0xffff, 2
  )
  io.demodWriteReg(1, 0xa1, rsampRatio and 0xffff, 2)
  // freq correction = 0 ppm
  io.demodWriteReg(1, 0x3f, 0, 1)
  io.demodWriteReg(1, 0x3e, 0, 1)
  io.demodWriteReg(1, 0x01, 0x14, 1) // soft reset on
  io.demodWriteReg(1, 0x01, 0x10, 1) // soft reset off
  sampleRateHz = rateHz
  // Match the tuner's IF filter and IF frequency to the
  // new rate (what librtlsdr does on every rate
  // change).
  tuner?.let { t ->
    io.setI2cRepeater(true)
    val ifHz = t.setBandwidth(rateHz)
    io.setI2cRepeater(false)
    setIfFreq(ifHz)
  }
}
```

Calculemos para el modo Automático:

```text
cristal   = 28 800 000 Hz
muestreo  =    960 000 Hz
razón     = 28 800 000 / 960 000 = 30

30 × 2²² = 125 829 120 = 0x07800000
```

Luego se aplica la máscara `0x0ffffffc`, que pone a cero los dos bits más bajos y recorta los más altos. El resultado se escribe en dos registros de 16 bits.

`xtalHz.toLong() shl 22` convierte a `Long` **antes** de desplazar.

—¿Por qué antes?

Teseo multiplicó.

—28 800 000 × 4 194 304 es mucho mayor que el máximo de un `Int`. Se desbordaría.

—Y lo haría en silencio. Sin excepción, sin aviso: solo un número equivocado.

### La frecuencia intermedia

```kotlin
private fun setIfFreq(freqHz: Int) {
  val ifFreq =
    (-1L * ((freqHz.toLong() shl 22) / xtalHz)).toInt()
  io.demodWriteReg(1, 0x19, (ifFreq shr 16) and 0x3f, 1)
  io.demodWriteReg(1, 0x1a, (ifFreq shr 8) and 0xff, 1)
  io.demodWriteReg(1, 0x1b, ifFreq and 0xff, 1)
}
```

La fórmula es:

```text
registro = − (FI × 2²²) / cristal
```

Para una FI de 1,7 MHz el resultado es −247 580. Se reparte en tres bytes. El primero se recorta a seis bits con `and 0x3f`: el campo tiene 22 bits en total.

### Sintonizar

```kotlin
fun setCenterFrequency(freqHz: Long): Boolean {
  val t = tuner ?: return false
  io.setI2cRepeater(true)
  val ok = t.setFrequency(freqHz)
  io.setI2cRepeater(false)
  return ok
}
```

```kotlin
/**
 * [tenthDb] is ignored when [manual] is false (tuner's
 * own AGC loops take over instead).
 */
fun setGain(manual: Boolean, tenthDb: Int) {
  val t = tuner ?: return
  io.setI2cRepeater(true)
  t.setGain(manual, tenthDb)
  io.setI2cRepeater(false)
}
```

```kotlin
/**
 * RTL2832U digital AGC (separate from the tuner's own
 * gain control).
 */
fun setAgcMode(on: Boolean) {
  io.demodWriteReg(0, 0x19, if (on) 0x25 else 0x05, 1)
}
```

El patrón se repite: abrir el puente, actuar, cerrar el puente.

`val t = tuner ?: return false` copia la propiedad a una variable local. A partir de esa línea, el compilador sabe que `t` no es nulo.

La **ganancia** se expresa en décimas de decibelio: 496 significa 49,6 dB. El **AGC** es el control automático de ganancia: el aparato decide cuánto amplificar. La aplicación puede usar el control manual para que los niveles no cambien por sí solos durante un pase.

```kotlin
companion object {
  /**
   * Supported R82xx gain steps in tenths of a dB, as
   * published by librtlsdr.
   */
  val GAIN_VALUES_TENTH_DB = intArrayOf(
    0, 9, 14, 27, 37, 77, 87, 125, 144, 157, 166, 197,
      207, 229, 254,
    280, 297, 328, 338, 364, 372, 386, 402, 421, 434,
      439, 445, 480, 496
```

Un **`companion object`** contiene lo que pertenece a la clase y no a cada objeto.

## Escena 6: El enigma del ruido

Valcárcel apagó las luces auxiliares.

—Ahora un caso difícil. El receptor se abre. Todas las funciones terminan. Llegan muestras. Pero en la pantalla solo hay ruido de banda ancha: ninguna emisora, ninguna señal. ¿Hipótesis?

—Antena desconectada. Frecuencia equivocada. Ganancia nula.

—Comprobadas las tres.

—Entonces... el sintonizador no está haciendo lo que creemos.

—¿Cómo se configura al principio?

Teseo buscó la inicialización.

—Con una tabla de 27 valores escritos en registros consecutivos.

—¿En un solo mensaje?

—Sería lo natural.

—El puente I2C hacia este sintonizador solo admite mensajes **cortos**: ocho bytes como máximo, uno para el número de registro y siete de datos.

```kotlin
/**
 * Writes consecutive registers, split into chunks of at
 * most [MAX_I2C_DATA_BYTES].
 *
 * The chunking is not optional: the RTL2832U's I2C
 * bridge to this tuner only accepts short messages
 * (librtlsdr caps them at 8 bytes total, i.e. address +
 * 7 data), so sending the 27-byte init table in one
 * transaction silently fails and leaves the tuner
 * unconfigured — which looks exactly like "the radio
 * receives nothing but broadband noise".
 */
private fun writeRaw(
  startReg: Int, values: IntArray
): Boolean {
  var ok = true
  var pos = 0
  var reg = startReg
  while (pos < values.size) {
    val size =
      minOf(MAX_I2C_DATA_BYTES, values.size - pos)
    val buf = ByteArray(size + 1)
    buf[0] = reg.toByte()
    for (i in 0 until size) buf[i + 1] =
      values[pos + i].toByte()
    if (io.i2cWrite(i2cAddr, buf) != buf.size) ok =
      false
    reg += size
    pos += size
  }
  val off = startReg - REG_SHADOW_START
  for (i in values.indices) {
    val idx = off + i
    if (idx in 0 until NUM_REGS) regs[idx] =
      values[i] and 0xff
  }
  return ok
}
```

El comentario describe el síntoma con precisión: un envío de 27 bytes falla **en silencio** y deja el sintonizador sin configurar, lo que se manifiesta como «el receptor no recibe más que ruido».

La solución es **trocear**:

```text
27 datos en trozos de 7:  7 + 7 + 7 + 6
4 mensajes de             8 + 8 + 8 + 7 bytes
```

`minOf` toma el menor de dos valores, de modo que el último trozo no se salga de la tabla. Además, la función comprueba que cada transferencia haya enviado **todos** los bytes, y devuelve `false` si alguna no lo hizo.

> **Axioma del arquitecto.** Una operación que puede fallar en silencio necesita que alguien compruebe su resultado.

### La copia en sombra

—Quiero cambiar solo dos bits de un registro del sintonizador. ¿Qué hago?

—Leer, modificar y escribir.

—Leer este chip es incómodo. ¿Hay otra forma?

—Recordar lo último que escribí.

```kotlin
// shadow copy of chip registers, indexed from
// REG_SHADOW_START
private val regs = IntArray(NUM_REGS)
// last selected band/input (HF/VHF/UHF), -1 = unset
private var input = -1
```

```kotlin
private fun writeReg(reg: Int, value: Int) =
  writeRaw(reg, intArrayOf(value))
```

```kotlin
private fun writeRegMask(
  reg: Int, value: Int, mask: Int
) {
  val idx = reg - REG_SHADOW_START
  val cur =
    if (idx in 0 until NUM_REGS) regs[idx] else 0
  val newVal = (cur and mask.inv()) or (value and mask)
  writeReg(reg, newVal)
}
```

`regs` es una **copia en sombra**: un reflejo en memoria de los registros. `writeRegMask` combina el valor guardado con el nuevo:

```text
nuevo = (actual and NO máscara)
        or (valor and máscara)
```

La máscara señala qué bits cambian. Los demás permanecen.

—¿Y si la escritura falla? La sombra se actualiza igualmente.

La doctora tardó en responder.

—Es cierto. `writeRaw` guarda los valores en la sombra aunque la transferencia haya fallado. La función informa del fallo, pero no todos los que la llaman miran el resultado. Anótalo como una limitación.

### Leer al revés

```kotlin
private val BITREV_LUT = intArrayOf(
  0x0, 0x8, 0x4, 0xc, 0x2, 0xa, 0x6, 0xe, 0x1, 0x9, 0x5,
  0xd, 0x3, 0xb, 0x7, 0xf
)
private fun bitRev(b: Int): Int = (
  BITREV_LUT[b and 0xf] shl 4
) or BITREV_LUT[(b shr 4) and 0xf]
```

```kotlin
/**
 * Reads [len] bytes starting at [reg], bit-reversed per
 * the chip's read quirk.
 */
private fun readChip(reg: Int, len: Int): IntArray {
  io.i2cWrite(i2cAddr, byteArrayOf(reg.toByte()))
  val raw = io.i2cRead(i2cAddr, len)
  return IntArray(len) {
    bitRev(raw[it].toInt() and 0xff)
  }
}
```

Al leer, este chip entrega los bits de cada byte **en orden inverso**. En lugar de invertirlos uno por uno, se usa una tabla de 16 entradas: se invierte cada mitad de cuatro bits y se intercambian las mitades.

```text
byte        1001 0110
mitad baja  0110 → invertida 0110
mitad alta  1001 → invertida 1001
resultado   0110 1001
```

Es la segunda tabla de consulta que encuentras en el libro.

### ¿Hay alguien ahí?

```kotlin
/**
 * Probes the I2C bus for an R828D at [R828D_I2C_ADDR];
 * returns true if found.
 */
fun probeR828d(io: UsbControlIo): Boolean =
  io.i2cReadReg(
    R828D_I2C_ADDR, R82XX_CHECK_ADDR
  ) == R82XX_CHECK_VAL
```

El registro 0 de este sintonizador contiene un valor conocido, `0x69`. Si al leer la dirección I2C del R828D llega ese valor, el chip está presente. Es un **santo y seña**. Esta lectura usa `i2cReadReg`, que no invierte los bits.

## Escena 7: El oscilador que persigue una frecuencia

### Las constantes

```kotlin
const val R828D_I2C_ADDR = 0x74
const val R820T_I2C_ADDR = 0x34
private const val R82XX_CHECK_ADDR = 0x00
private const val R82XX_CHECK_VAL = 0x69
const val R82XX_IF_FREQ = 3570000

private const val NUM_REGS = 30
private const val REG_SHADOW_START = 5

/**
 * librtlsdr's `max_i2c_msg_len` is 8 (register byte +
 * this many data bytes).
 */
private const val MAX_I2C_DATA_BYTES = 7

private const val HF = 1
private const val VHF = 2
private const val UHF = 3
```

### Tablas según la banda

El sintonizador tiene filtros de entrada que deben ajustarse a la frecuencia. La tabla `FREQ_RANGES` dice qué valores usar a partir de cada umbral en MHz.

```kotlin
private data class FreqRange(
  val freqMHz: Int,
  val openD: Int,
  val rfMuxPloy: Int,
  val tfC: Int,
  val xtalCap20p: Int,
  val xtalCap10p: Int,
  val xtalCap0p: Int
)
```

```kotlin
private fun freqRangeFor(freqHz: Long): FreqRange {
  val freqMHz = (freqHz / 1_000_000).toInt()
  var chosen = FREQ_RANGES[0]
  for (r in FREQ_RANGES) {
    if (freqMHz < r.freqMHz) break
    chosen = r
  }
  return chosen
}
```

```kotlin
private fun setMux(freqHz: Long) {
  val range = freqRangeFor(freqHz)
  writeRegMask(0x17, range.openD, 0x08)
  writeRegMask(0x1a, range.rfMuxPloy, 0xc3)
  writeReg(0x1b, range.tfC)
  // xtal_cap_sel is fixed to XTAL_HIGH_CAP_0P (matches
  // r82xx_init's skip of xtal_check)
  writeRegMask(0x10, range.xtalCap0p, 0x0b)
  writeRegMask(0x08, 0x00, 0x3f)
  writeRegMask(0x09, 0x00, 0x3f)
}
```

`freqRangeFor` recorre la tabla, que está ordenada, y se queda con la última fila cuyo umbral no supera la frecuencia. Es una **búsqueda lineal**. Con 21 filas, una búsqueda binaria no aportaría nada apreciable.

La tabla completa aparece en el Códice Final.

### El PLL

Un **PLL**, o lazo de enganche de fase, es un circuito que obliga a un oscilador a seguir un múltiplo exacto de una frecuencia de referencia.

El oscilador interno de este chip, el **VCO**, solo trabaja entre 1,77 y 3,54 GHz. Para obtener una frecuencia menor, se divide su salida.

```kotlin
private fun setPll(freqHz: Long): Boolean {
  val vcoMin = 1_770_000L // kHz
  val vcoMax = vcoMin * 2
  val freqKhz = (freqHz + 500) / 1000
  val pllRef = xtalHz.toLong()

  writeRegMask(0x1a, 0x00, 0x0c)

  val regsWindow = IntArray(7) { i ->
    regs.getOrElse(0x10 - REG_SHADOW_START + i) { 0 }
  }
  // refdiv2 = 0
  regsWindow[0] = regsWindow[0] and 0x10.inv()
  // RTL-SDR Blog modification: VCO current at maximum
  regsWindow[2] = 0x06

  var mixDiv = 2
  var divNum = 0
  while (mixDiv <= 64) {
    if (
      freqKhz * mixDiv >= vcoMin &&
        freqKhz * mixDiv < vcoMax
    ) {
      var divBuf = mixDiv
      while (divBuf > 2) {
        divBuf = divBuf shr 1
        divNum++
      }
      break
    }
    mixDiv = mixDiv shl 1
  }

  val data = readChip(0x00, 5)
  // R828D (and Blog V4L) use 1; plain R820T uses 2 — we
  // only target R828D here
  val vcoPowerRef = 1
  val vcoFineTune = (data[4] shr 4) and 0x03
  if (vcoFineTune > vcoPowerRef) divNum -= 1
  else if (vcoFineTune < vcoPowerRef) divNum += 1

  regsWindow[0] = (regsWindow[0] and 0xe0.inv()) or (
    (divNum shl 5) and 0xe0
  )

  val vcoFreq = freqHz * mixDiv
  val vcoDiv =
    (pllRef + 65536L * vcoFreq) / (2 * pllRef)
  val nint = (vcoDiv / 65536L).toInt()
  val sdm = (vcoDiv % 65536L).toInt()

  if (nint > (128 / vcoPowerRef) - 1) {
    return false // frequency out of range for the PLL
  }

  val ni = (nint - 13) / 4
  val si = nint - 4 * ni - 13
  regsWindow[4] = (ni + (si shl 6)) and 0xff

  regsWindow[2] = (regsWindow[2] and 0x08.inv()) or (
    if (sdm == 0) 0x08 else 0x00
  )
  regsWindow[5] = sdm and 0xff
  regsWindow[6] = (sdm shr 8) and 0xff

  writeRaw(0x10, regsWindow)

  var locked = false
  for (attempt in 0 until 2) {
    val d = readChip(0x00, 3)
    if (d[2] and 0x40 != 0) { locked = true; break }
    // didn't lock: max VCO current
    if (attempt == 0) writeRegMask(0x12, 0x06, 0xff)
  }

  hasLock = locked
  // pll autotune = 8kHz
  if (locked) writeRegMask(0x1a, 0x08, 0x08)
  return locked
}
```

Sigamos el cálculo con un caso concreto: escuchar KOSTKA en el modo Automático.

**Paso 1. La frecuencia del oscilador.**

```text
frecuencia buscada       436,870 000 MHz
+ desfase de centro        0,192 000 MHz
= centro del receptor    437,062 000 MHz
+ frecuencia intermedia    1,700 000 MHz
= oscilador local        438,762 000 MHz
```

**Paso 2. El divisor.** Se busca la primera potencia de dos que lleve el producto al intervalo del VCO.

```text
× 2 =   877,524 MHz   fuera
× 4 = 1 755,048 MHz   fuera
× 8 = 3 510,096 MHz   dentro
```

**Paso 3. La razón.** El PLL produce un múltiplo del doble del cristal, 57,6 MHz:

```text
3 510,096 / 57,6 = 60,9391...
```

La parte entera, `nint`, es 60. La parte fraccionaria se expresa en 65 536 avos: `sdm` = 61 549.

**Paso 4. La codificación.** El chip no guarda 60 directamente:

```text
ni = (60 − 13) / 4  = 11
si = 60 − 4×11 − 13 = 3
registro = ni + (si shl 6) = 203
```

**Paso 5. El enganche.** Se lee un bit de estado. Si no está encendido, se sube la corriente del VCO y se vuelve a mirar.

### El error que queda

—¿La frecuencia obtenida es exacta? —preguntó la doctora.

—`sdm` es entero. Habrá un redondeo.

—Cuantifícalo.

```text
paso = 57 600 000 / 65 536 / 8
     ≈ 109,9 Hz

obtenida   438 761 975,1 Hz
pedida     438 762 000,0 Hz
error             − 24,9 Hz
```

—El sintonizador no puede ponerse en cualquier frecuencia. En este caso, avanza a saltos de unos 110 Hz.

—¿Importa?

—Para FM, nada. Para un filtro de CW de pocas decenas de hercios, sí es visible. Por eso la aplicación no confía en que la portadora esté exactamente donde la calculó: la **busca**. Además, el cristal del receptor tiene su propio error, que suele ser mayor. Ese cálculo es teórico, sobre la fórmula del código; no es una medición del aparato.

`(vcoDiv ...)` suma `pllRef` antes de dividir entre `2 * pllRef`. Es la forma de **redondear al más cercano** usando solo enteros: sumar la mitad del divisor antes de dividir.

## Escena 8: Calibrar, escoger el ancho y sintonizar

```kotlin
/**
 * Filter calibration + fixed IF/gain/loop-through setup
 * — the non-DVB-specific parts of
 * r82xx_set_tv_standard(), run once during init().
 */
private fun calibrateAndConfigure(): Boolean {
  for (i in regs.indices) regs[i] = 0
  // seeds the shadow cache too
  if (!writeRaw(0x05, INIT_ARRAY)) return false

  writeRegMask(0x0c, 0x00, 0x0f)
  writeRegMask(0x13, 49 /* VER_NUM */, 0x3f)
  writeRegMask(0x1d, 0x00, 0x38)

  var filCalCode = 0
  for (attempt in 0 until 2) {
    writeRegMask(0x0b, 0x6b, 0x60) // hp_cor
    writeRegMask(0x0f, 0x04, 0x04) // cali clk on
    // xtal cap 0pF for PLL
    writeRegMask(0x10, 0x00, 0x03)

    if (!setPll(56_000_000L)) return false

    writeRegMask(0x0b, 0x10, 0x10) // start trigger
    writeRegMask(0x0b, 0x00, 0x10) // stop trigger
    writeRegMask(0x0f, 0x00, 0x04) // cali clk off

    val data = readChip(0x00, 5)
    filCalCode = data[4] and 0x0f
    if (filCalCode != 0 && filCalCode != 0x0f) break
  }
  if (filCalCode == 0x0f) filCalCode = 0

  // filt_q | cal code
  writeRegMask(0x0a, 0x10 or filCalCode, 0x1f)
  writeRegMask(0x0b, 0x6b, 0xef) // hp_cor
  writeRegMask(0x07, 0x00, 0x80) // img_r negative
  writeRegMask(0x06, 0x10, 0x30) // filt_gain
  // channel filter extension
  writeRegMask(0x1e, 0x60, 0x60)
  writeRegMask(0x05, 0x01, 0x80) // loop through on
  // loop through attenuation
  writeRegMask(0x1f, 0x00, 0x80)
  // filter extension widest off
  writeRegMask(0x0f, 0x00, 0x80)
  // RF poly filter current
  writeRegMask(0x19, 0x60, 0x60)
  return true
}
```

Primero se escribe la tabla inicial. Después se calibra un filtro: se sintoniza una frecuencia de referencia, 56 MHz, se dispara la calibración y se lee el código resultante. Si el código no es válido, se intenta una vez más.

```kotlin
/**
 * r82xx_sysfreq_sel()'s "default"
 * (non-special-frequency DVB-T) branch — fixed
 * constants, since we don't do DVB-T channel-dependent
 * tuning here.
 */
private fun sysFreqSelect() {
  val mixerTop = 0x24
  val lnaTop = 0xe5
  val lnaVthL = 0x53
  val mixerVthL = 0x75
  val cpCur = 0x38
  // RTL-SDR Blog hack: PLL drop-out 2.0 V
  val divBufCur = 0xa0
  val lnaDischarge = 14
  val filterCur = 0x40

  writeRegMask(0x1d, lnaTop, 0xc7)
  writeRegMask(0x1c, mixerTop, 0xf8)
  writeReg(0x0d, lnaVthL)
  writeReg(0x0e, mixerVthL)
  input = 0
  writeRegMask(0x05, 0x00, 0x60)
  writeRegMask(0x06, 0x00, 0x08)
  writeRegMask(0x11, cpCur, 0x38)
  writeRegMask(0x17, divBufCur, 0x30)
  writeRegMask(0x0a, filterCur, 0x60)

  // Digital-TV-style LNA setup (matches r82xx_init's
  // TUNER_DIGITAL_TV path)
  writeRegMask(0x1d, 0, 0x38)
  writeRegMask(0x1c, 0, 0x04)
  writeRegMask(0x06, 0, 0x40)
  writeRegMask(0x1a, 0x30, 0x30)
  writeRegMask(0x1d, 0x18, 0x38)
  writeRegMask(0x1c, mixerTop, 0x04)
  writeRegMask(0x1e, lnaDischarge, 0x1f)
  writeRegMask(0x1a, 0x20, 0x30)
}
```

```kotlin
/**
 * Returns false if the tuner did not accept its
 * initialization / never locked its PLL.
 */
fun init(): Boolean {
  if (!calibrateAndConfigure()) return false
  sysFreqSelect()
  return true
}
```

Son constantes del controlador de referencia, para un modo concreto de amplificación. Los nombres de las variables locales explican a qué parte del chip corresponden.

### El ancho de banda

```kotlin
/**
 * Sets the tuner's IF filter to match the sample rate
 * (r82xx_set_bandwidth). Without it the tuner kept its
 * 6 MHz filter at 3.57 MHz IF while sampling 0.96 MHz,
 * so the ADC saw far more out-of-band energy than
 * needed. Returns the IF the RTL2832 must be told to
 * expect.
 */
fun setBandwidth(bwHz: Int): Int {
  val plan = bandwidthPlan(bwHz)
  writeRegMask(0x0a, plan.reg0a, 0x10)
  writeRegMask(0x0b, plan.reg0b, 0xef)
  intFreq = plan.intFreq
  return intFreq
}
```

```kotlin
internal class BandwidthPlan(
  val reg0a: Int, val reg0b: Int, val intFreq: Int
)
```

```kotlin
/**
 * Port of r82xx_set_bandwidth() from the RTL-SDR Blog
 * fork of librtlsdr.
 */
internal fun bandwidthPlan(bwIn: Int): BandwidthPlan {
  var bw = bwIn
  if (bw > 7_000_000) return BandwidthPlan(
    0x10, 0x0b, 4_570_000
  )
  if (bw > 6_000_000) return BandwidthPlan(
    0x10, 0x2a, 4_570_000
  )
  if (
    bw > IF_LOW_PASS_BW[0] + FILT_HP_BW1 + FILT_HP_BW2
  ) return BandwidthPlan(0x10, 0x6b, 3_570_000)

  var reg0b = 0x80
  var intFreq = 2_300_000
  var realBw = 0
  if (bw > IF_LOW_PASS_BW[0] + FILT_HP_BW1) {
    bw -= FILT_HP_BW2
    intFreq += FILT_HP_BW2
    realBw += FILT_HP_BW2
  } else {
    reg0b = reg0b or 0x20
  }
  if (bw > IF_LOW_PASS_BW[0]) {
    bw -= FILT_HP_BW1
    intFreq += FILT_HP_BW1
    realBw += FILT_HP_BW1
  } else {
    reg0b = reg0b or 0x40
  }
  var i = 0
  while (i < IF_LOW_PASS_BW.size) {
    if (bw > IF_LOW_PASS_BW[i]) break
    i++
  }
  i = (i - 1).coerceAtLeast(0)
  reg0b = reg0b or (15 - i)
  realBw += IF_LOW_PASS_BW[i]
  intFreq -= realBw / 2
  return BandwidthPlan(0x00, reg0b, intFreq)
}
```

El comentario de `setBandwidth` relata un defecto corregido: el sintonizador conservaba un filtro de 6 MHz mientras se muestreaba a 0,96 MHz. El convertidor recibía mucha más energía ajena de la necesaria.

Para 960 000 muestras por segundo, la función elige:

```text
registro 0x0b      0xEB
filtro paso bajo   1,2 MHz
FI                 1,7 MHz
```

De ahí sale el 1,7 MHz del cálculo anterior. Por eso `setSampleRate` vuelve a programar la FI del demodulador: **si cambia el filtro, cambia la FI**, y los dos chips deben estar de acuerdo.

`bandwidthPlan` es una **función pura**: recibe un ancho y devuelve un plan. No toca el aparato. La marca `internal` la hace visible dentro de su módulo, incluidas las pruebas.

—Es la parte del controlador que se puede probar sin receptor —dijo Teseo.

—Porque alguien tuvo el cuidado de separar **decidir** de **ejecutar**.

### La sintonía completa

```kotlin
/**
 * Sets the RF center frequency (pre-IF-offset — caller
 * adds the demod's IF).
 */
fun setFrequency(freqHz: Long): Boolean {
  val upconverted = if (
    isBlogV4 && freqHz < 28_800_000L
  ) freqHz + 28_800_000L else freqHz
  val loFreq = upconverted + intFreq

  setMux(loFreq)
  if (!setPll(loFreq)) return false

  if (isBlogV4) {
    val mhz = upconverted / 1_000_000.0
    val openD = if (upconverted <= 2_200_000L ||
      (upconverted in 85_000_000L..112_000_000L) ||
      (upconverted in 172_000_000L..242_000_000L)
    ) 0x00 else 0x08
    writeRegMask(0x17, openD, 0x08)

    val band = when {
      upconverted <= 28_800_000L -> HF
      upconverted < 250_000_000L -> VHF
      else -> UHF
    }

    if (band == HF) {
      writeRegMask(0x1a, 0x40, 0xc3)
      writeReg(0x1b, 0x00)
    }

    if (band != input) {
      input = band
      val cable2In = if (band == HF) 0x08 else 0x00
      writeRegMask(0x06, cable2In, 0x08)
      // upconverter switch, active-low per reference
      io.setBiasTeeGpio(5, cable2In == 0)
      val cable1In = if (band == VHF) 0x40 else 0x00
      writeRegMask(0x05, cable1In, 0x40)
      val airIn = if (band == UHF) 0x00 else 0x20
      writeRegMask(0x05, airIn, 0x20)
    }
  }
  return true
}
```

`when` sin argumento se usa como una escalera de condiciones: se ejecuta la primera que se cumpla.

El Blog V4 añade 28,8 MHz por debajo de esa frecuencia, porque un circuito **elevador** sube la onda corta. Y solo reconfigura las entradas cuando **cambia** de banda, recordando la anterior en `input`.

### La ganancia

```kotlin
/**
 * Manual-gain mode, tenths of dB (matches librtlsdr's
 * r82xx gain table semantics).
 */
fun setGain(manual: Boolean, tenthDb: Int) {
  if (manual) {
    writeRegMask(0x05, 0x10, 0x10) // LNA auto off
    writeRegMask(0x07, 0x00, 0x10) // Mixer auto off
    readChip(0x00, 4)
    // fixed VGA gain ~16.3dB
    writeRegMask(0x0c, 0x08, 0x9f)

    var total = 0
    var lnaIdx = 0
    var mixIdx = 0
    for (i in 0 until 15) {
      if (total >= tenthDb) break
      lnaIdx++
      total += LNA_GAIN_STEPS[lnaIdx]
      if (total >= tenthDb) break
      mixIdx++
      total += MIXER_GAIN_STEPS[mixIdx]
    }
    writeRegMask(0x05, lnaIdx, 0x0f)
    writeRegMask(0x07, mixIdx, 0x0f)
  } else {
    writeRegMask(0x05, 0x00, 0x10)
    writeRegMask(0x07, 0x10, 0x10)
    // fixed VGA gain ~26.5dB
    writeRegMask(0x0c, 0x0b, 0x9f)
  }
}
```

```kotlin
fun standby() {
  writeReg(0x06, 0xb1)
  writeReg(0x05, 0xa0)
  writeReg(0x07, 0x3a)
  writeReg(0x08, 0x40)
  writeReg(0x09, 0xc0)
  writeReg(0x0a, 0x36)
  writeReg(0x0c, 0x35)
  writeReg(0x0f, 0x68)
  writeReg(0x11, 0x03)
  writeReg(0x17, 0xf4)
  writeReg(0x19, 0x0c)
}
```

El sintonizador amplifica en dos etapas: **LNA** y **mezclador**. Cada una tiene su tabla de incrementos. El bucle sube alternadamente una y otra, sumando decibelios, hasta alcanzar lo pedido. Es un algoritmo **voraz**: avanza paso a paso y no vuelve atrás.

## Escena 9: El torrente

—El receptor está sintonizado. Empiezan a llegar muestras. Su memoria interna es diminuta. ¿Qué ocurre si tardas en recogerlas?

—Se llena y se pierden.

—Imagina un solo cubo bajo un grifo. Mientras vacías el cubo, ¿quién recoge el agua?

—Nadie. Necesito más cubos.

```kotlin
private fun resetUsbBuffer() {
  io.writeReg(
    Rtl2832Block.USBB, UsbReg.USB_EPA_CTL, 0x1002, 2
  )
  io.writeReg(
    Rtl2832Block.USBB, UsbReg.USB_EPA_CTL, 0x0000, 2
  )
}
```

```kotlin
/**
 * Blocking streaming loop for a dedicated thread: keeps
 * [queued] bulk transfers in flight so the dongle's
 * tiny FIFO is never left without a buffer to fill (a
 * single synchronous read leaves gaps while the app
 * copies the data, and every gap is lost I/Q). Falls
 * back to plain reads if the platform refuses queued
 * requests.
 */
fun streamBlocks(
  chunkSize: Int = 32768,
  queued: Int = 12,
  running: () -> Boolean,
  onBlock: (ByteArray) -> Unit
) {
  resetUsbBuffer()
  val requests =
    ArrayList<android.hardware.usb.UsbRequest>()
  val buffers = ArrayList<java.nio.ByteBuffer>()
  var async = true
  try {
    for (k in 0 until queued) {
      val r = android.hardware.usb.UsbRequest()
      if (!r.initialize(connection, bulkEndpoint)) {
        async = false; break
      }
      val b = java.nio.ByteBuffer.allocate(chunkSize)
      r.clientData = k
      requests.add(r); buffers.add(b)
    }
    if (async && requests.isNotEmpty()) {
      for (k in requests.indices) if (
        !requests[k].queue(buffers[k])
      ) { async = false; break }
    } else async = false

    if (async) {
      while (running()) {
        val done = connection.requestWait() ?: break
        val k = (done.clientData as? Int) ?: break
        val b = buffers[k]
        val data = ByteArray(chunkSize)
        System.arraycopy(
          b.array(), 0, data, 0, chunkSize
        )
        b.clear()
        if (!running()) break
        onBlock(data)
        if (!done.queue(b)) break
      }
    } else {
      val buf = ByteArray(chunkSize)
      while (running()) {
        val n = connection.bulkTransfer(
          bulkEndpoint, buf, buf.size, 1000
        )
        if (n > 0) onBlock(buf.copyOf(n))
      }
    }
  } finally {
    for (r in requests) runCatching { r.cancel() }
    for (r in requests) runCatching { r.close() }
  }
}
```

### Varios pedidos en vuelo

En lugar de pedir un bloque, esperar y pedir otro, se dejan **12 pedidos en cola**. Cuando uno se completa, se copia, se vuelve a encolar y se entrega.

```text
cola:   [1][2][3][4][5][6] ... [12]
         ▲ se llena
al terminar:
  1. copiar el bloque
  2. volver a encolar el búfer
  3. (en este código: entregar antes
      de reencolar)
```

Mira el código con atención: el orden real es copiar, limpiar el búfer, **entregar** con `onBlock` y después reencolar. Mientras se ejecuta `onBlock`, quedan once pedidos esperando.

—Entonces `onBlock` debe ser muy rápido.

—Debe serlo en promedio. Once bloques de 17 milisegundos son unos 188 milisegundos de margen.

A 960 000 parejas por segundo, los 12 bloques suman unos 205 milisegundos de radio.

### El plan alternativo

Si no se pueden usar pedidos encolados, la variable `async` queda en `false` y se recurre a lecturas simples con `bulkTransfer`. Funciona, con más riesgo de huecos.

El bloque `finally` se ejecuta **siempre**, termine bien o mal. Allí se cancelan y se cierran los pedidos.

### Una pregunta sin respuesta

En el camino asíncrono, el código copia siempre `chunkSize` bytes completos. No consulta cuántos llegaron realmente en esa transferencia. Con un flujo continuo, lo normal es que cada pedido se llene. Si una transferencia terminara corta, la cola del bloque contendría datos anteriores. No se ha comprobado en un aparato que esto ocurra. Queda anotado como duda, no como defecto.

### El hilo dedicado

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

`samples` ofrece el torrente como un `Flow`:

- Crea un **hilo propio** con prioridad máxima para leer USB.
- `AtomicBoolean` es una bandera que dos hilos pueden usar sin problemas.
- `join(1500)` espera hasta 1,5 segundos a que el hilo termine.
- `buffer(64, DROP_OLDEST)` coloca una cola de 64 bloques.

—¿Qué hace `DROP_OLDEST`? —preguntó Valcárcel.

—Si el consumidor se retrasa y la cola se llena, descarta lo **más viejo**.

—¿Preferirías detener la lectura?

—No. Detendría el USB y los huecos serían invisibles.

—Aquí se elige perder bloques antiguos antes que asfixiar al receptor. Pero fíjate: esta cola **no avisa** de lo que descarta. El motor del modo Automático, que verás en el capítulo siguiente, sí lleva la cuenta. Para la Tercera Ley, esa diferencia es decisiva.

### Cerrar

```kotlin
fun close() {
  runCatching {
    io.setI2cRepeater(true)
    tuner?.standby()
    io.setI2cRepeater(false)
    // power off demod/ADC
    io.writeReg(
      Rtl2832Block.SYSB, SysRegFull.DEMOD_CTL, 0x20, 1
    )
  }
  runCatching {
    connection.releaseInterface(usbInterface)
  }
  runCatching { connection.close() }
}
```

Cada paso va protegido con `runCatching`, que captura cualquier excepción. Si el aparato se ha desenchufado, la primera operación fallará, pero **las siguientes deben intentarse igualmente**.

## Lo aprendido

### Hardware

- El teléfono habla con el demodulador; este hace de puente hacia el sintonizador.
- Configurar un chip es escribir en registros.
- Un PLL fija la frecuencia a saltos.

### Matemáticas

- Punto fijo: guardar *x* como *x* · 2ⁿ.
- Complemento a dos.
- Redondeo entero: sumar medio divisor.

### Bits

- `shl` y `shr` desplazan.
- `and` filtra, `or` enciende, `inv` invierte.
- Leer, modificar y escribir con máscara.

### Ingeniería

- Cada recurso abierto necesita su cierre.
- Separar decidir de ejecutar permite probar.
- Un búfer necesita una política para cuando se llena.

## Ejercicios para la próxima guardia

1. ¿Qué valor escribe `setSampleRate` para 1 024 000 muestras por segundo, antes de la máscara?
2. ¿Cuántos mensajes I2C harían falta para escribir 16 registros consecutivos?
3. Un registro vale `0x6c`. Se aplica `writeRegMask` con valor `0x10` y máscara `0x30`. ¿Qué queda?
4. Con divisor 16, ¿cuál es el paso del PLL?
5. ¿Por qué `bandwidthPlan` se puede probar sin receptor y `setBandwidth` no tan fácilmente?

## Respuestas

1. 28 800 000 / 1 024 000 = 28,125. Multiplicado por 4 194 304 da 117 964 800.
2. Tres: 7 + 7 + 2 datos.
3. `0x6c` es 0110 1100. Al borrar los bits de `0x30` queda 0100 1100. Al añadir `0x10` queda 0101 1100, es decir `0x5c`.
4. 57 600 000 / 65 536 / 16 ≈ 54,9 Hz.
5. La primera solo calcula. La segunda escribe registros: necesita un objeto que simule o conecte el aparato.

## En el próximo capítulo

—Ya tienes el torrente —dijo Valcárcel—. Casi dos millones de bytes por segundo. Tienes que demodularlo, reproducirlo, grabarlo y dibujarlo. Si cualquiera de esas tareas se atasca, ¿qué pasa?

Teseo vio de inmediato el problema.

—Si las hago una tras otra, la más lenta frena a la lectura.

—Entonces necesitarás **varios trabajadores** y una manera de que se entreguen el trabajo sin pisarse. En el **Capítulo 4: Tres mensajeros y dos colas**.

---

[← Anterior](02-el-censo-de-los-cielos.md) · [Índice](README.md) · [Siguiente →](04-tres-mensajeros-y-dos-colas.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
