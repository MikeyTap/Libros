# Las Leyes de la Escucha

*HJ8MEC Radio, de la primera variable a la arquitectura.*

<img src="portada.jpg" alt="Portada de Las Leyes de la Escucha" width="260">

[Catálogo](../README.md) · [Descargar EPUB](descargas/Las-Leyes-de-la-Escucha.epub) · [Descargar Markdown](descargas/Las-Leyes-de-la-Escucha.md) · [Leer en la web](leer/README.md)

> **Antes de leer.** La idea de este libro es del autor (HJ8MEC); el libro se realizó con inteligencia artificial (Claude, de Anthropic). Puede contener errores: léelo con cuidado, comprueba lo que vayas a usar y prueba el código antes de confiar en él.

## Qué es

Un libro técnico escrito como relato. En la Estación Heliópolis, la doctora Irene Valcárcel enseña a Teseo, una inteligencia lógica, a entender pieza por pieza **HJ8MEC Radio**: una aplicación Android que recibe satélites con un receptor RTL-SDR conectado por USB. La aplicación solo escucha; no transmite.

La estación y los personajes son ficción. El código y los problemas técnicos vienen del desarrollo de la aplicación.

- 13 capítulos en cuatro actos, con unas 58 000 palabras sin contar los bloques de código.
- Cada capítulo cierra con un repaso, ejercicios y respuestas.
- Un **Códice Final** en 17 tomos con los 83 archivos Kotlin de la aplicación, además de sus archivos de construcción, manifiestos y recursos de texto.

## Enfoque

- **La trama es el código.** Cada problema se presenta como un enigma: primero los síntomas, después las hipótesis y por último la deducción.
- **De cero a experto.** Empieza por qué es una variable y llega a la corrección de errores Reed-Solomon.
- **Honradez como regla.** La estación se rige por tres leyes; la primera dice que no se afirmará haber recibido lo que no se ha comprobado. El libro aplica la misma regla a su propio programa.

## Para qué sirve

- Aprender Kotlin y Android con un programa completo, en lugar de ejemplos sueltos.
- Entender cómo se pasa de las muestras de un receptor a un sonido, un texto en Morse, un paquete de datos o una imagen.
- Estudiar predicción de pases y corrección Doppler.
- Aprender a comprobar un programa: pruebas, testigos independientes y límites de cada evidencia.

## Por qué

Para apoyar a la comunidad con material en español y de libre distribución. Muchos textos enseñan la teoría de las señales y otros enseñan a programar; este intenta unir ambas cosas sobre un caso concreto, sin esconder los errores. En él, un fallo es parte de la lección: se cuenta, por ejemplo, cómo una prueba automática aprobaba un decodificador que no podía funcionar con un satélite, porque la prueba compartía su error.

## Cómo está construido

### El recorrido

**Acto I: Los cimientos**

1. [La estación sorda](leer/01-la-estacion-sorda.md): propósito, entorno, valores, tipos y sintaxis.
2. [El censo de los cielos](leer/02-el-censo-de-los-cielos.md): clases de datos, listas y mapas.
3. [La puerta de cobre](leer/03-la-puerta-de-cobre.md): bits, registros y diálogo con el receptor por USB.

**Acto II: El motor lógico**

4. [Tres mensajeros y dos colas](leer/04-tres-mensajeros-y-dos-colas.md): hilos, colas, audio, grabación y transformada de Fourier.
5. [El reloj de los cielos](leer/05-el-reloj-de-los-cielos.md): órbitas, pases, posición y orientación.
6. [El estado y sus reflejos](leer/06-el-estado-y-sus-reflejos.md): corrutinas, Compose y radar.
7. [Los cinco puestos de escucha](leer/07-los-cinco-puestos-de-escucha.md): máquinas de estado y flujos de uso.

**Acto III: Los algoritmos y las leyes**

8. [Separar una voz de la multitud](leer/08-separar-una-voz-de-la-multitud.md): números complejos, filtros y demodulación.
9. [El impostor más ruidoso](leer/09-el-impostor-mas-ruidoso.md): seguimiento de portadora, estadística y Morse.
10. [Bits que prueban su inocencia](leer/10-bits-que-prueban-su-inocencia.md): GMSK, AX.25 y CRC.
11. [Las imágenes: dos casos difíciles](leer/11-las-imagenes-dos-casos-dificiles.md): SSTV, SSDV, LRPT de Meteor-M, Viterbi y Reed-Solomon.

**Acto IV: La arquitectura completa**

12. [La memoria honrada](leer/12-la-memoria-honrada.md): archivos, privacidad, integridad y análisis posterior.
13. [La ciudad entera](leer/13-la-ciudad-entera.md): módulos, patrones, pruebas, seguridad y licencia.

**[Códice Final](leer/codice/00-presentacion.md):** el código, por tomos.

### El método

- Los fragmentos de código no se copiaron a mano: un programa los toma de los archivos del proyecto al ensamblar el libro.
- Las líneas se partieron para pantallas estrechas. Una copia del proyecto partida con la misma herramienta se compiló y superó sus 107 pruebas automáticas del núcleo el 30 de noviembre de 2026.
- El libro se escribió con la ayuda de un asistente de inteligencia artificial, Claude, de Anthropic, a partir del código del proyecto.

## Estado: qué está demostrado y qué no

- Las 107 pruebas comprueban los comportamientos que recorren. No prueban la interfaz ni el receptor conectado a un teléfono.
- La detección automática de **SSTV** tiene un defecto: no reconoce la cabecera estándar. El capítulo 11 lo analiza.
- La recepción de imágenes **Meteor-M** funciona con una señal simulada; en la fecha de esta edición **no se había probado con un pase real**.
- El capítulo 13 reúne los demás asuntos abiertos.
- Las listas de satélites y sus estados son una fotografía de la fecha de la edición, y cambian con el tiempo.

El texto puede contener errores. Si encuentras uno, mira [cómo avisar](../CONTRIBUIR.md).

## Cómo leerlo

- **En un lector electrónico:** copia el EPUB. Se diseñó para pantallas pequeñas de tinta electrónica: código que se ajusta al ancho y archivos internos pequeños. Todavía no se ha probado en un lector físico, y el EPUB no se ha pasado por el validador oficial `epubcheck`.
- **En el navegador:** entra en [Leer en la web](leer/README.md).
- **Para estudiar:** antes de leer cada solución, intenta deducirla. Haz los ejercicios antes de mirar las respuestas.
- **No hace falta** leer el Códice de corrido: úsalo como consulta.

El libro enseña con el código de la aplicación; esta colección no es una distribución de la aplicación lista para compilar.

## Licencia

- **Texto y portada:** © 2026 HJ8MEC, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es).
- **Código:** GPL-3.0-or-later.
- **Terceros:** cada pieza conserva sus avisos.

Cómo citar:

> *Las Leyes de la Escucha*, de HJ8MEC (2026). Licencia CC BY-SA 4.0. https://github.com/MikeyTap/Libros

Condiciones completas en [LICENCIA.md](../LICENCIA.md).
