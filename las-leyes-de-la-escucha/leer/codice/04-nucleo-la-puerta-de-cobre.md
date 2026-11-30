[← Anterior](03-nucleo-el-reloj-de-los-cielos.md) · [Índice](../README.md) · [Siguiente →](05-nucleo-mensajeros-audio-y-sentidos.md)

# Códice, tomo IV. Núcleo: la puerta de cobre

El controlador del receptor. Los tres archivos de la carpeta rtlsdr derivan de librtlsdr y conservan sus avisos de origen.

## UsbSdrManager.kt

Capítulo 3. Encuentra el aparato y pide permiso.

Ruta: `core/…/radio/sensors/UsbSdrManager.kt`

### UsbSdrManager.kt, parte 1 de 2

```kotlin
package com.hj8mec.radio.sensors

import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.hardware.usb.UsbConstants
import android.hardware.usb.UsbDevice
import android.hardware.usb.UsbEndpoint
import android.hardware.usb.UsbManager
import android.os.Build
import com.hj8mec.radio.sensors.rtlsdr.RtlSdrDevice
import kotlinx.coroutines.channels.awaitClose
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.callbackFlow

/**
 * A publicly-documented SDR dongle chipset, identified
 * by USB vendor/product ID.
 */
data class KnownSdr(
  val vendorId: Int,
  val productId: Int,
  val label: String
)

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

data class SdrConnectionState(
  val connected: Boolean = false,
  val deviceName: String? = null,
  val chipsetLabel: String? = null,
  val vendorId: Int? = null,
  val productId: Int? = null,
  val permissionGranted: Boolean = false
)

/**
 * Watches for a known SDR dongle over USB-C/OTG and
 * requests access to it.
 *
 * This is device-detection and permission plumbing only
 * — it recognizes the hardware and gets the app
 * authorized to talk to it. It does NOT yet decode IQ
 * samples: that needs a real per-chipset USB protocol
 * driver (register programming for the RTL2832U/R820T
 * tuner, bulk-transfer streaming, etc.), which is the
 * next stage and needs to be tested against real
 * hardware.
 */
class UsbSdrManager(private val context: Context) {

  /**
   * Private to this app: built from its own package
   * name.
   */
  private val usbPermissionAction =
    "${context.packageName}.USB_PERMISSION"

  private val usbManager: UsbManager
    get() = context.getSystemService(
      Context.USB_SERVICE
    ) as UsbManager

  private fun matchKnown(device: UsbDevice): KnownSdr? =
    KNOWN_SDR_DEVICES.firstOrNull {
      it.vendorId == device.vendorId &&
        it.productId == device.productId
    }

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
      permissionGranted =
        usbManager.hasPermission(device)
    )
  }

  /**
   * Emits the current SDR connection state and updates
   * on USB attach/detach/permission events.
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
      runCatching {
        context.unregisterReceiver(receiver)
      }
    }
  }
```

### UsbSdrManager.kt, parte 2 de 2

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
      context, 0, Intent(
        usbPermissionAction
      ).setPackage(context.packageName), flags
    )
    usbManager.requestPermission(device, pendingIntent)
  }

  /**
   * Opens the detected SDR (permission must already be
   * granted), claims its bulk-IN endpoint, and hands
   * back a driver ready to be initialized. Returns null
   * if there's no matching device, no permission, or no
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
}
```

## UsbControlIo.kt

Capítulo 3. Transferencias de control hacia los registros.

Ruta: `core/…/radio/sensors/rtlsdr/UsbControlIo.kt`

### UsbControlIo.kt, parte 1 de 2

```kotlin
// Ported to Kotlin in 2026 from librtlsdr
// (https://github.com/osmocom/rtl-sdr),
// GPL-2.0-or-later: Copyright (C) 2012-2014 Steve
// Markgraf. Copyright (C) 2012 Dimitri Stolnikov.

package com.hj8mec.radio.sensors.rtlsdr

import android.hardware.usb.UsbConstants
import android.hardware.usb.UsbDeviceConnection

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

object UsbReg {
  const val USB_SYSCTL = 0x2000
  const val USB_EPA_MAXPKT = 0x2158
  const val USB_EPA_CTL = 0x2148
}

/**
 * Low-level USB control/bulk I/O for the RTL2832U,
 * ported register-for-register from librtlsdr's
 * rtlsdr_read_reg/write_reg/demod_read_reg/
 * demod_write_reg/i2c_* functions
 * (https://github.com/osmocom/rtl-sdr, GPLv2) so the
 * exact wValue/wIndex encoding matches a driver known
 * to work against this chip.
 */
class UsbControlIo(
  private val connection: UsbDeviceConnection
) {

  private val ctrlIn = UsbConstants
    .USB_TYPE_VENDOR or UsbConstants.USB_DIR_IN
  private val ctrlOut = UsbConstants
    .USB_TYPE_VENDOR or UsbConstants.USB_DIR_OUT
  private val timeoutMs = 300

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

  /**
   * Returns the number of bytes transferred, or a
   * negative value on failure.
   */
  fun writeArray(
    block: Int, addr: Int, data: ByteArray
  ): Int {
    val index = (block shl 8) or 0x10
    return connection.controlTransfer(
      ctrlOut,
      0,
      addr,
      index,
      data,
      data.size,
      timeoutMs
    )
  }

  fun readReg(block: Int, addr: Int, len: Int): Int {
    val data = readArray(block, addr, len)
    return if (len >= 2) (
      (data[1].toInt() and 0xff) shl 8
    ) or (data[0].toInt() and 0xff) else (
      data[0].toInt() and 0xff
    )
  }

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

  fun demodReadReg(
    page: Int, addr: Int, len: Int
  ): Int {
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

### UsbControlIo.kt, parte 2 de 2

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

  fun setI2cRepeater(on: Boolean) {
    demodWriteReg(1, 0x01, if (on) 0x18 else 0x10, 1)
  }

  fun i2cWriteReg(i2cAddr: Int, reg: Int, value: Int) {
    writeArray(
      Rtl2832Block.IICB,
      i2cAddr,
      byteArrayOf(reg.toByte(), value.toByte())
    )
  }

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

  fun i2cWrite(i2cAddr: Int, buf: ByteArray): Int =
    writeArray(Rtl2832Block.IICB, i2cAddr, buf)

  fun i2cRead(i2cAddr: Int, len: Int): ByteArray {
    return readArray(Rtl2832Block.IICB, i2cAddr, len)
  }

  fun setGpioOutput(gpio: Int) {
    val bit = 1 shl gpio
    val d =
      readReg(Rtl2832Block.SYSB, SysRegFull.GPD, 1)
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

  fun setGpioBit(gpio: Int, on: Boolean) {
    val bit = 1 shl gpio
    val r =
      readReg(Rtl2832Block.SYSB, SysRegFull.GPO, 1)
    writeReg(
      Rtl2832Block.SYSB,
      SysRegFull.GPO,
      if (on) (r or bit) else (r and bit.inv()),
      1
    )
  }

  fun setBiasTeeGpio(gpio: Int, on: Boolean) {
    setGpioOutput(gpio)
    setGpioBit(gpio, on)
  }
}
```

## RtlSdrDevice.kt

Capítulo 3. El demodulador RTL2832U.

Ruta: `core/…/radio/sensors/rtlsdr/RtlSdrDevice.kt`

### RtlSdrDevice.kt, parte 1 de 3

```kotlin
// Ported to Kotlin in 2026 from librtlsdr
// (https://github.com/osmocom/rtl-sdr),
// GPL-2.0-or-later: Copyright (C) 2012-2014 Steve
// Markgraf. Copyright (C) 2012 Dimitri Stolnikov.

package com.hj8mec.radio.sensors.rtlsdr

import android.hardware.usb.UsbDeviceConnection
import android.hardware.usb.UsbEndpoint
import android.hardware.usb.UsbInterface
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.channels.awaitClose
import kotlinx.coroutines.flow.buffer
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.isActive

private val FIR_DEFAULT = intArrayOf(
  -54, -36, -41, -40, -32, -14, 14, 53, 101, 156, 215,
  273, 327, 372, 404, 421
)

/**
 * RTL2832U + R828D device orchestration — demod
 * baseband init, tuner bring-up, frequency/gain
 * control, and the raw sample stream. Ported from
 * librtlsdr's rtlsdr_open/init_baseband/
 * set_center_freq/set_sample_rate (GPLv2,
 * https://github.com/osmocom/rtl-sdr), scoped to the
 * single chipset combination this app targets: RTL-SDR
 * Blog V4 (RTL2832U + R828D).
 *
 * This has been exercised against real hardware only
 * through this port's authoring process (verified with
 * the reference C driver on the same dongle) — expect
 * to iterate once it runs on-device, especially around
 * gain/AGC feel and any timing-sensitive steps.
 */
class RtlSdrDevice(
  private val connection: UsbDeviceConnection,
  private val usbInterface: UsbInterface,
  private val bulkEndpoint: UsbEndpoint,
  private val isBlogV4: Boolean
) {
  private val io = UsbControlIo(connection)
  private var tuner: R82xxTuner? = null

  /**
   * RTL-SDR Blog V4 keeps the RTL2832U's default
   * 28.8MHz crystal (that's what enables its built-in
   * HF upconverter); a bare R828D dongle would use
   * 16MHz here instead.
   */
  private val xtalHz = 28_800_000

  var sampleRateHz: Int = 2_048_000
    private set

  /**
   * Claims the interface and brings the chip up.
   * Returns false if no R828D tuner answers.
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

    // disable Zero-IF
    io.demodWriteReg(1, 0xb1, 0x1a, 1)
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

  private fun initBaseband() {
    io.writeReg(
      Rtl2832Block.USBB, UsbReg.USB_SYSCTL, 0x09, 1
    )
    io.writeReg(
      Rtl2832Block.USBB,
      UsbReg.USB_EPA_MAXPKT,
      0x0002,
      2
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
    // zero-IF/DC/IQ estimation enabled (overwritten
    // again post-tuner-probe)
    io.demodWriteReg(1, 0xb1, 0x1b, 1)
    io.demodWriteReg(0, 0x0d, 0x83, 1)
  }
```

### RtlSdrDevice.kt, parte 2 de 3

```kotlin
  private fun setFir() {
    val fir = IntArray(20)
    for (i in 0 until 8) fir[i] =
      FIR_DEFAULT[i] and 0xff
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

  private fun setIfFreq(freqHz: Int) {
    val ifFreq = (
      -1L * ((freqHz.toLong() shl 22) / xtalHz)
    ).toInt()
    io.demodWriteReg(
      1, 0x19, (ifFreq shr 16) and 0x3f, 1
    )
    io.demodWriteReg(
      1, 0x1a, (ifFreq shr 8) and 0xff, 1
    )
    io.demodWriteReg(1, 0x1b, ifFreq and 0xff, 1)
  }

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
    // Match the tuner's IF filter and IF frequency to
    // the new rate (what librtlsdr does on every rate
    // change).
    tuner?.let { t ->
      io.setI2cRepeater(true)
      val ifHz = t.setBandwidth(rateHz)
      io.setI2cRepeater(false)
      setIfFreq(ifHz)
    }
  }

  fun setCenterFrequency(freqHz: Long): Boolean {
    val t = tuner ?: return false
    io.setI2cRepeater(true)
    val ok = t.setFrequency(freqHz)
    io.setI2cRepeater(false)
    return ok
  }

  /**
   * [tenthDb] is ignored when [manual] is false
   * (tuner's own AGC loops take over instead).
   */
  fun setGain(manual: Boolean, tenthDb: Int) {
    val t = tuner ?: return
    io.setI2cRepeater(true)
    t.setGain(manual, tenthDb)
    io.setI2cRepeater(false)
  }

  /**
   * RTL2832U digital AGC (separate from the tuner's own
   * gain control).
   */
  fun setAgcMode(on: Boolean) {
    io.demodWriteReg(0, 0x19, if (on) 0x25 else 0x05, 1)
  }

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
    )
  }

  private fun resetUsbBuffer() {
    io.writeReg(
      Rtl2832Block.USBB, UsbReg.USB_EPA_CTL, 0x1002, 2
    )
    io.writeReg(
      Rtl2832Block.USBB, UsbReg.USB_EPA_CTL, 0x0000, 2
    )
  }

  /**
   * Raw interleaved unsigned 8-bit I/Q samples,
   * straight off the bulk endpoint.
   */
  fun samples(chunkSize: Int = 32768): Flow<ByteArray> =
    kotlinx.coroutines.flow.callbackFlow {
    // Dedicated reader thread with queued transfers;
    // the UI collector can be slow without starving the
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
    kotlinx.coroutines.channels.BufferOverflow
      .DROP_OLDEST
  )
```

### RtlSdrDevice.kt, parte 3 de 3

```kotlin
  /**
   * Blocking streaming loop for a dedicated thread:
   * keeps [queued] bulk transfers in flight so the
   * dongle's tiny FIFO is never left without a buffer
   * to fill (a single synchronous read leaves gaps
   * while the app copies the data, and every gap is
   * lost I/Q). Falls back to plain reads if the
   * platform refuses queued requests.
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
}
```

## R82xxTuner.kt

Capítulo 3. El sintonizador R828D.

Ruta: `core/…/radio/sensors/rtlsdr/R82xxTuner.kt`

### R82xxTuner.kt, parte 1 de 4

```kotlin
// Ported to Kotlin in 2026 from librtlsdr tuner_r82xx.c
// (https://github.com/osmocom/rtl-sdr),
// GPL-2.0-or-later, with changes from the RTL-SDR Blog
// fork. Copyright (C) 2013 Mauro Carvalho Chehab and
// Steve Markgraf.

package com.hj8mec.radio.sensors.rtlsdr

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

private data class FreqRange(
  val freqMHz: Int,
  val openD: Int,
  val rfMuxPloy: Int,
  val tfC: Int,
  val xtalCap20p: Int,
  val xtalCap10p: Int,
  val xtalCap0p: Int
)

/**
 * Straight port of librtlsdr's freq_ranges table
 * (tuner_r82xx.c), unit MHz for the threshold.
 */
private val FREQ_RANGES = listOf(
  FreqRange(0, 0x08, 0x02, 0xdf, 0x02, 0x01, 0x00),
  FreqRange(50, 0x08, 0x02, 0xbe, 0x02, 0x01, 0x00),
  FreqRange(55, 0x08, 0x02, 0x8b, 0x02, 0x01, 0x00),
  FreqRange(60, 0x08, 0x02, 0x7b, 0x02, 0x01, 0x00),
  FreqRange(65, 0x08, 0x02, 0x69, 0x02, 0x01, 0x00),
  FreqRange(70, 0x08, 0x02, 0x58, 0x02, 0x01, 0x00),
  FreqRange(75, 0x00, 0x02, 0x44, 0x02, 0x01, 0x00),
  FreqRange(80, 0x00, 0x02, 0x44, 0x02, 0x01, 0x00),
  FreqRange(90, 0x00, 0x02, 0x34, 0x01, 0x01, 0x00),
  FreqRange(100, 0x00, 0x02, 0x34, 0x01, 0x01, 0x00),
  FreqRange(110, 0x00, 0x02, 0x24, 0x01, 0x01, 0x00),
  FreqRange(120, 0x00, 0x02, 0x24, 0x01, 0x01, 0x00),
  FreqRange(140, 0x00, 0x02, 0x14, 0x01, 0x01, 0x00),
  FreqRange(180, 0x00, 0x02, 0x13, 0x00, 0x00, 0x00),
  FreqRange(220, 0x00, 0x02, 0x13, 0x00, 0x00, 0x00),
  FreqRange(250, 0x00, 0x02, 0x11, 0x00, 0x00, 0x00),
  FreqRange(280, 0x00, 0x02, 0x00, 0x00, 0x00, 0x00),
  FreqRange(310, 0x00, 0x41, 0x00, 0x00, 0x00, 0x00),
  FreqRange(450, 0x00, 0x41, 0x00, 0x00, 0x00, 0x00),
  FreqRange(588, 0x00, 0x40, 0x00, 0x00, 0x00, 0x00),
  FreqRange(650, 0x00, 0x40, 0x00, 0x00, 0x00, 0x00)
)

/**
 * Initial register values from REG_SHADOW_START (0x05)
 * onward; the rest default to 0.
 */
private val INIT_ARRAY = intArrayOf(
  0x83, 0x30, 0x75,
  0xc0, 0x40, 0xd6, 0x6c,
  0xf5, 0x63, 0x75, 0x68,
  0x6c, 0x83, 0x80, 0x00,
  0x0f, 0x00, 0xc0, 0x30,
  0x48, 0xcc, 0x60, 0x00,
  0x54, 0xae, 0x4a, 0xc0
)

private val BITREV_LUT = intArrayOf(
  0x0, 0x8, 0x4, 0xc, 0x2, 0xa, 0x6, 0xe, 0x1, 0x9, 0x5,
  0xd, 0x3, 0xb, 0x7, 0xf
)
private fun bitRev(b: Int): Int = (
  BITREV_LUT[b and 0xf] shl 4
) or BITREV_LUT[(b shr 4) and 0xf]

private val LNA_GAIN_STEPS = intArrayOf(
  0, 9, 13, 40, 38, 13, 31, 22, 26, 31, 26, 14, 19, 5,
  35, 13
)
private val MIXER_GAIN_STEPS = intArrayOf(
  0, 5, 10, 10, 19, 9, 10, 25, 17, 10, 8, 16, 13, 6, 3,
  -8
)

/**
 * Rafael Micro R820T/R828D tuner driver, ported
 * register-for-register from librtlsdr's tuner_r82xx.c
 * (GPLv2, https://github.com/osmocom/rtl-sdr),
 * including the RTL-SDR Blog V4 specific
 * HF-upconverter/notch/band-switch logic added by that
 * project's fork. Talks to the chip over the RTL2832U's
 * I2C bridge via [io] (repeater must be enabled by the
 * caller).
 */
class R82xxTuner(
  private val io: UsbControlIo,
  private val i2cAddr: Int,
  private val xtalHz: Int,
  private val isBlogV4: Boolean
) {
  // shadow copy of chip registers, indexed from
  // REG_SHADOW_START
  private val regs = IntArray(NUM_REGS)
  // last selected band/input (HF/VHF/UHF), -1 = unset
  private var input = -1

  /**
   * Tuner IF in Hz; [setBandwidth] moves it together
   * with the IF filter, exactly like librtlsdr.
   */
  var intFreq: Int = R82XX_IF_FREQ
    private set

  /**
   * Sets the tuner's IF filter to match the sample rate
   * (r82xx_set_bandwidth). Without it the tuner kept
   * its 6 MHz filter at 3.57 MHz IF while sampling 0.96
   * MHz, so the ADC saw far more out-of-band energy
   * than needed. Returns the IF the RTL2832 must be
   * told to expect.
   */
  fun setBandwidth(bwHz: Int): Int {
    val plan = bandwidthPlan(bwHz)
    writeRegMask(0x0a, plan.reg0a, 0x10)
    writeRegMask(0x0b, plan.reg0b, 0xef)
    intFreq = plan.intFreq
    return intFreq
  }
  var hasLock = false
    private set
```

### R82xxTuner.kt, parte 2 de 4

```kotlin
  /**
   * Writes consecutive registers, split into chunks of
   * at most [MAX_I2C_DATA_BYTES].
   *
   * The chunking is not optional: the RTL2832U's I2C
   * bridge to this tuner only accepts short messages
   * (librtlsdr caps them at 8 bytes total, i.e. address
   * + 7 data), so sending the 27-byte init table in one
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

  private fun writeReg(reg: Int, value: Int) =
    writeRaw(reg, intArrayOf(value))

  private fun writeRegMask(
    reg: Int, value: Int, mask: Int
  ) {
    val idx = reg - REG_SHADOW_START
    val cur =
      if (idx in 0 until NUM_REGS) regs[idx] else 0
    val newVal =
      (cur and mask.inv()) or (value and mask)
    writeReg(reg, newVal)
  }

  /**
   * Reads [len] bytes starting at [reg], bit-reversed
   * per the chip's read quirk.
   */
  private fun readChip(reg: Int, len: Int): IntArray {
    io.i2cWrite(i2cAddr, byteArrayOf(reg.toByte()))
    val raw = io.i2cRead(i2cAddr, len)
    return IntArray(len) {
      bitRev(raw[it].toInt() and 0xff)
    }
  }

  private fun freqRangeFor(freqHz: Long): FreqRange {
    val freqMHz = (freqHz / 1_000_000).toInt()
    var chosen = FREQ_RANGES[0]
    for (r in FREQ_RANGES) {
      if (freqMHz < r.freqMHz) break
      chosen = r
    }
    return chosen
  }

  private fun setMux(freqHz: Long) {
    val range = freqRangeFor(freqHz)
    writeRegMask(0x17, range.openD, 0x08)
    writeRegMask(0x1a, range.rfMuxPloy, 0xc3)
    writeReg(0x1b, range.tfC)
    // xtal_cap_sel is fixed to XTAL_HIGH_CAP_0P
    // (matches r82xx_init's skip of xtal_check)
    writeRegMask(0x10, range.xtalCap0p, 0x0b)
    writeRegMask(0x08, 0x00, 0x3f)
    writeRegMask(0x09, 0x00, 0x3f)
  }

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
    // R828D (and Blog V4L) use 1; plain R820T uses 2 —
    // we only target R828D here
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

### R82xxTuner.kt, parte 3 de 4

```kotlin
  /**
   * Filter calibration + fixed IF/gain/loop-through
   * setup — the non-DVB-specific parts of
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

  /**
   * r82xx_sysfreq_sel()'s "default"
   * (non-special-frequency DVB-T) branch — fixed
   * constants, since we don't do DVB-T
   * channel-dependent tuning here.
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

  /**
   * Returns false if the tuner did not accept its
   * initialization / never locked its PLL.
   */
  fun init(): Boolean {
    if (!calibrateAndConfigure()) return false
    sysFreqSelect()
    return true
  }

  /**
   * Sets the RF center frequency (pre-IF-offset —
   * caller adds the demod's IF).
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

### R82xxTuner.kt, parte 4 de 4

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

  companion object {
    /**
     * Probes the I2C bus for an R828D at
     * [R828D_I2C_ADDR]; returns true if found.
     */
    fun probeR828d(io: UsbControlIo): Boolean =
      io.i2cReadReg(
        R828D_I2C_ADDR, R82XX_CHECK_ADDR
      ) == R82XX_CHECK_VAL
  }
}

internal class BandwidthPlan(
  val reg0a: Int, val reg0b: Int, val intFreq: Int
)

private val IF_LOW_PASS_BW = intArrayOf(
  1_700_000,
  1_600_000,
  1_550_000,
  1_450_000,
  1_200_000,
  900_000,
  700_000,
  550_000,
  450_000,
  350_000
)
private const val FILT_HP_BW1 = 350_000
private const val FILT_HP_BW2 = 380_000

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

---

[← Anterior](03-nucleo-el-reloj-de-los-cielos.md) · [Índice](../README.md) · [Siguiente →](05-nucleo-mensajeros-audio-y-sentidos.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
