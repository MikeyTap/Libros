# Licencia

Estos libros son de libre distribución. Contienen dos clases de obra, cada una con la licencia pensada para ella, y algo de material de otras personas.

Este documento explica las condiciones en lenguaje corriente. Manda el **texto legal** de cada licencia. No es un consejo legal.

## 1. Texto de los libros: CC BY-SA 4.0

Salvo indicación en contrario, el texto, los ejercicios, las portadas y la documentación de este repositorio son © 2026 HJ8MEC y se publican bajo la licencia **Creative Commons Atribución-CompartirIgual 4.0 Internacional**.

- Resumen en español: https://creativecommons.org/licenses/by-sa/4.0/deed.es
- Texto legal: https://creativecommons.org/licenses/by-sa/4.0/legalcode.es

Identificador SPDX: `CC-BY-SA-4.0`.

**Puedes**

- copiar y redistribuir el material en cualquier medio o formato;
- traducirlo, adaptarlo y construir sobre él;
- usarlo en clases, talleres, clubes y publicaciones, incluso con fines comerciales.

**Siempre que**

- **cites la autoría:** HJ8MEC, el título, un enlace a la licencia y, cuando sea posible, a este repositorio;
- **indiques si hiciste cambios**, sin dar a entender que el autor los respalda;
- **compartas igual:** tus adaptaciones llevan la misma licencia o una declarada compatible;
- **no añadas restricciones** legales ni técnicas que quiten a otros estas libertades.

Ejemplo de atribución para una adaptación:

> Basado en *Las Leyes de la Escucha*, de HJ8MEC (2026), https://github.com/MikeyTap/Libros, bajo CC BY-SA 4.0. Cambios: traducción al portugués.

## 2. Código citado en los libros: GPL-3.0-or-later

Todo el código, tanto los fragmentos de los capítulos como el Códice, se publica bajo la **GNU General Public License, versión 3 o posterior**. Texto completo: [LICENCIAS/GPL-3.0.txt](LICENCIAS/GPL-3.0.txt).

La licencia Creative Commons **no** se aplica al código. Si reutilizas código en un programa que distribuyes, cumple la GPL: entre otras cosas, ofrece el código fuente de tu obra bajo la misma licencia y conserva los avisos.

Se entrega **sin ninguna garantía**.

### Programas de las antenas

Los programas de `antenas/yagi-5-perfil/` vienen de RadioPases y son GPL-3.0-or-later, con la misma atribución de origen de abajo.

### Código de RadioPases

Los libros *De Cero a Arquitecto: Python* y *Las Leyes de la Evidencia* muestran código
de **RadioPases**, también como imagen en sus EPUB. Es GPL-3.0-or-later con un término
adicional (sección 7, letra b, de la GPL versión 3). Quien redistribuya ese código, o una
obra basada en él, debe conservar esta atribución de origen:

> Basado en RadioPases, proyecto original de HJ8MEC.

Las versiones modificadas deben indicar además que fueron modificadas, y la fecha.

## 3. Material de otras personas

Nada de lo anterior cambia los derechos de sus autores.

### satnogs-decoders (AGPL-3.0)

En *Las Leyes de la Evidencia*, `radiopases/kostka.py` (capítulo 10 y Códice) incluye nombres, orden y tipos de campos de
telemetría derivados de [satnogs-decoders](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders), de Libre Space Foundation y colaboradores, reescritos en Python. Esas
partes están bajo la **GNU Affero General Public License, versión 3**: [texto completo](LICENCIAS/AGPL-3.0-satnogs-decoders.txt).
La GPL versión 3 permite combinarlas (sección 13), pero siguen bajo la AGPL: si ofreces una versión modificada como
servicio en red, tienes que ofrecer su código a quienes lo usen.

### librtlsdr

El controlador del receptor es un porte a Kotlin de [librtlsdr](https://github.com/osmocom/rtl-sdr), GPL versión 2 **o posterior**.

- `R82xxTuner.kt`: de `tuner_r82xx.c`, con cambios de la variante RTL-SDR Blog para la V4. Copyright (C) 2013 Mauro Carvalho Chehab y Steve Markgraf; basado en el controlador `r820t.c` del núcleo Linux.
- `RtlSdrDevice.kt` y `UsbControlIo.kt`: de `librtlsdr.c`. Copyright (C) 2012-2014 Steve Markgraf; Copyright (C) 2012 Dimitri Stolnikov.

### Recepción de Meteor-M

El diseño del demodulador OQPSK sigue de cerca el de [meteor_demod](https://github.com/dbdexter-dev/meteor_demod), y el formato de tramas e imagen se estableció leyendo [meteor_decode](https://github.com/dbdexter-dev/meteor_decode) y [SatDump](https://github.com/SatDump/SatDump) (GPL v3). Los dos primeros usan la licencia MIT; su aviso está en [LICENCIAS/MIT-meteor_demod-meteor_decode.txt](LICENCIAS/MIT-meteor_demod-meteor_decode.txt).

### Referencias consultadas, sin copiar su código

- [gr-satellites](https://github.com/daniestevez/gr-satellites): parámetros publicados de los satélites.
- [fsphil/ssdv](https://github.com/fsphil/ssdv): el formato SSDV; la implementación es propia.
- [SkyRoof](https://github.com/VE3NEA/SkyRoof), de VE3NEA, y SatHunter: ideas de diseño.
- [CelesTrak](https://celestrak.org) y [SatNOGS DB](https://db.satnogs.org): elementos orbitales y estado de satélites; AMSAT y Libre Space, para contrastar el catálogo.

Las bibliotecas que usa la aplicación, como predict4java, OkHttp, Kotlin y AndroidX, no se incluyen aquí y tienen sus propias licencias.

### Libros sobre RadioPases

RadioPases usa o consulta, sin que se incluyan aquí: GNU Radio y gr-satellites;
cubesat.cz/telemetry-beacons (formato de la telemetría de KOSTKA);
SatNOGS DB; Python, NumPy, SciPy, Matplotlib, Pillow, PyEphem, FFmpeg y radioconda.
Las direcciones de correo de equipos de satélites que aparecen en el código son los
contactos que la aplicación usa para enviar reportes; úsalas solo para eso.

### Nombres y marcas

Los nombres de productos, proyectos, satélites, organizaciones y marcas pertenecen a sus propietarios. Mencionarlos sirve para identificarlos y no implica relación ni respaldo.

## 4. Ficción y estilo

La Estación Heliópolis y sus personajes son ficción creada para el libro. El estilo rinde homenaje a la ciencia ficción clásica, sin usar personajes ni textos de obras ajenas.

En *Las Leyes de la Evidencia*, la Estación Meridiana, la doctora Irene Vantor y NILO
son ficción creada para el libro.

Los libros se elaboraron con asistencia de inteligencia artificial. Las licencias se
aplican en la medida en que la ley reconozca derechos sobre cada parte. No se hizo una
búsqueda automática de coincidencias con otras obras.

## 5. Si crees que algo infringe tus derechos

Abre una incidencia en este repositorio explicando qué pasaje es y de qué obra procede. Se revisará para corregir la atribución o retirar el material.
