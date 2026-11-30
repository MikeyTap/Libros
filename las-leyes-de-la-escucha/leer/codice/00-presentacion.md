[← Anterior](../13-la-ciudad-entera.md) · [Índice](../README.md) · [Siguiente →](01-planos-de-construccion.md)

# Códice Final

> Aquí está la ciudad entera, calle por calle, sin resumir.

## Cómo está ordenado

El Códice contiene los **83 archivos Kotlin** de la aplicación, versión 2.1.0, además de los archivos de construcción, los manifiestos y los recursos de texto. Está dividido en 17 tomos.

- **Tomo I.** Planos de construcción
- **Tomo II.** Núcleo: identidad y censo de los cielos
- **Tomo III.** Núcleo: el reloj de los cielos
- **Tomo IV.** Núcleo: la puerta de cobre
- **Tomo V.** Núcleo: mensajeros, audio y sentidos
- **Tomo VI.** Núcleo: filtrar y demodular
- **Tomo VII.** Núcleo: telegrafía
- **Tomo VIII.** Núcleo: paquetes
- **Tomo IX.** Núcleo: imágenes SSTV y SSDV
- **Tomo X.** Núcleo: las imágenes de Meteor-M
- **Tomo XI.** Núcleo: la memoria honrada
- **Tomo XII.** Pantallas: arranque, estado y estilo
- **Tomo XIII.** Pantallas: componentes
- **Tomo XIV.** Pantallas: entrada y radar
- **Tomo XV.** Pantallas: el modo automático
- **Tomo XVI.** Pantallas: escucha libre
- **Tomo XVII.** Pantallas: imágenes y repetidores

## Advertencias para el lector

- Es el código **tal como está**. Los defectos descritos en el libro no se han corregido.
- Las líneas largas están partidas para pantallas estrechas y la sangría es de 2 espacios. Algunos textos largos se muestran como la unión de varios trozos con `+`.
- La copia partida del código Kotlin se compiló y superó las 107 pruebas. La copia no cambia el programa.
- Dos comentarios que citaban la fecha de una grabación se han reformulado.
- La cabecera de licencia de cada archivo, mostrada al comienzo del libro, no se repite. Los avisos de origen y de copyright de terceros se conservan.
- Los comentarios del código están en su idioma original. Alguno ha quedado desactualizado; cuando un comentario y el código discrepen, manda el código.
- No se incluyen las pruebas automáticas ni los dibujos vectoriales del icono.
- Los archivos de construcción y XML se muestran para leerlos. Para compilar hace falta el proyecto completo.
- Los archivos muy largos se presentan en partes, cortadas en líneas en blanco. Una parte puede comenzar dentro de una clase o de una función.

## Licencia

HJ8MEC Radio es un proyecto original de **HJ8MEC**. Copyright (C) 2026 HJ8MEC. Es software libre: puedes redistribuirlo y modificarlo bajo los términos de la GNU General Public License, versión 3 o, a tu elección, cualquier versión posterior. Se distribuye **sin ninguna garantía**.

El controlador del receptor es un porte a Kotlin de `librtlsdr`, publicado bajo GPL versión 2 o posterior.

- `R82xxTuner.kt`: de `tuner_r82xx.c`, con cambios de la variante RTL-SDR Blog para la V4. Copyright (C) 2013 Mauro Carvalho Chehab y Steve Markgraf; basado en el controlador `r820t.c` del núcleo Linux.
- `RtlSdrDevice.kt` y `UsbControlIo.kt`: de `librtlsdr.c`. Copyright (C) 2012-2014 Steve Markgraf; Copyright (C) 2012 Dimitri Stolnikov.

---

[← Anterior](../13-la-ciudad-entera.md) · [Índice](../README.md) · [Siguiente →](01-planos-de-construccion.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
