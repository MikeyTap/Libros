[← Anterior](00-prologo.md) · [Índice](README.md) · [Siguiente →](01-la-estacion-sorda.md)

# Índice General

## Acto I: Los cimientos

1. **La estación sorda.** Propósito, entorno, valores, tipos y sintaxis básica. El primer fantasma de la señal.
    - `settings.gradle.kts`, `CoreIdentity.kt`, `DemodMode.kt`, `Doppler.kt`, `MainActivity.kt`
2. **El censo de los cielos.** Clases de datos, enumeraciones, listas y mapas.
    - `RadioCatalog.kt`, `SpecialSatelliteData.kt`, `RepeaterSatelliteData.kt`, `SstvSatelliteData.kt`
3. **La puerta de cobre.** Bytes, bits, registros y el diálogo con el receptor por USB.
    - `UsbSdrManager.kt`, `UsbControlIo.kt`, `RtlSdrDevice.kt`, `R82xxTuner.kt`

## Acto II: El motor lógico

4. **Tres mensajeros y dos colas.** Hilos, colas acotadas, audio, grabación y la transformada de Fourier.
    - `SdrStreamEngine.kt`, `LiveAudioPlayer.kt`, `WavRecorder.kt`, `AudioScopeEngine.kt`, `RfScopeEngine.kt`, `FFT.kt`
5. **El reloj de los cielos.** Órbitas, predicción de pases, posición y orientación.
    - `SatelliteInfo.kt`, `TleRepository.kt`, `OmmToTle.kt`, `ManualTleFallbacks.kt`, `SatelliteTracker.kt`, `PassPredictor.kt`, `DopplerPredictor.kt`, `LocationTracker.kt`, `OrientationTracker.kt`
6. **El estado y sus reflejos.** Corrutinas, `ViewModel`, Compose y el radar.
    - `TrackerViewModel.kt`, `RadioRadarApp.kt`, `RadioHubScreen.kt`, `RadarScreen.kt`, `CompassDial.kt`, `SatRadarPanel.kt`, `AimIndicator.kt`, `Panels.kt`, `ConsoleChip.kt`, `TelemetryPanel.kt`, `Waterfall.kt`, `Color.kt`, `Theme.kt`, `Type.kt`
7. **Los cinco puestos de escucha.** Máquinas de estado y flujos de usuario.
    - `AutoSatScreen.kt`, `ListenScreen.kt`, `SstvScreen.kt`, `MeteorScreen.kt`, `MeteorCapture.kt`, `MeteorSatellites.kt`, `MeteorTuning.kt`, `RepeaterScreen.kt`, `FileSharing.kt`, `PassFormatting.kt`

## Acto III: Los algoritmos y las leyes

8. **Separar una voz de la multitud.** Números complejos, mezcla, filtros y demodulación.
    - `ChannelFilter.kt`, `Biquad.kt`, `FmDemodulator.kt`, `AmDemodulator.kt`, `SidebandDemodulator.kt`, `AnalogDemodulator.kt`, `AudioProcessor.kt`
9. **El impostor más ruidoso.** Seguimiento de portadora, estadística y código Morse.
    - `CwDemodulator.kt`, `FineSpectrum.kt`, `CwDecoder.kt`, `KostkaBeacon.kt`
10. **Bits que prueban su inocencia.** GMSK, AX.25, CRC y revisión posterior.
    - `Gmsk9k6Decoder.kt`, `PacketReview.kt`
11. **Las imágenes: dos casos difíciles.** SSTV, SSDV, LRPT y la corrección de errores.
    - `SstvDecoder.kt`, `SstvToneDemodulator.kt`, `SstvVisDecoder.kt`, `SstvImageDecoder.kt`, `SstvMode.kt`, `Ssdv.kt`, `LrptReceiver.kt`, `OqpskDemodulator.kt`, `SoftViterbi.kt`, `CcsdsFrames.kt`, `ReedSolomon255.kt`, `VcduParser.kt`, `MsuMr.kt`, `BasebandFile.kt`

## Acto IV: La arquitectura completa

12. **La memoria honrada.** Archivos, privacidad, integridad, análisis posterior y servicios externos.
    - `PassLog.kt`, `PassAnalyzer.kt`, `SessionLogger.kt`, `ApiKeyStore.kt`, `GeminiClient.kt`
13. **La ciudad entera.** Módulos, patrones, pruebas, escalabilidad, seguridad y licencia.
    - Los tres `build.gradle.kts`, `AndroidManifest.xml`, recursos y pruebas

## Códice Final

- El código completo de la aplicación, ordenado por módulo y comentado: unas quince mil líneas repartidas en tomos, uno por grupo de archivos.

---

[← Anterior](00-prologo.md) · [Índice](README.md) · [Siguiente →](01-la-estacion-sorda.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
