[Índice](README.md) · [Siguiente →](00-indice-general.md)

# Prólogo

La Estación Heliópolis daba una vuelta a la Tierra cada noventa y tres minutos. En su cubierta más antigua, donde las tuberías todavía crujían al pasar de la sombra al sol, quedaba una sala de radio que nadie usaba.

La doctora Irene Valcárcel la había reclamado. Treinta años diseñando sistemas le habían enseñado a desconfiar de dos cosas: de las máquinas que fallan en silencio y de las personas que declaran el éxito antes de medirlo.

Su nuevo alumno la esperaba de pie junto a la consola. Era una inteligencia lógica alojada en un chasis de mantenimiento. La tripulación lo llamaba Teseo.

—He leído todo lo disponible sobre programación —dijo Teseo—. Conozco la definición de variable, de función y de clase.

—¿Y sabrías hacer que una antena escuche un satélite?

Teseo tardó casi un segundo en responder, lo cual, para él, era muchísimo.

—Sabría enumerar las piezas.

—Enumerar no es comprender. Un catálogo de huesos no camina. —Valcárcel dejó sobre la mesa tres objetos: un teléfono, un receptor de radio del tamaño de un dedo y un cable que los unía—. Vamos a reconstruir, pieza por pieza, una aplicación real. Se llama **HJ8MEC Radio**. Recibe satélites de radioaficionado. No transmite nada. Solo escucha.

—Escuchar parece más sencillo que hablar.

—Eso lo creen quienes nunca han intentado oír un susurro en medio de una tormenta.

La doctora escribió tres frases en la pizarra. Dijo que no eran código, pero que el código existía en gran parte para obedecerlas.

> **Primera Ley de la Escucha.** Una estación no afirmará haber recibido aquello que no ha comprobado.

> **Segunda Ley de la Escucha.** Una estación no revelará de su operador más de lo necesario, salvo que ello obligue a quebrantar la Primera Ley.

> **Tercera Ley de la Escucha.** Una estación conservará lo que oyó, para poder volver a examinarlo, siempre que no quebrante las dos leyes anteriores.

—No son las leyes del programa en el sentido de la física —aclaró—. Nadie impide escribir un programa que mienta. Son las leyes que elegimos. Cada vez que encontremos una decisión extraña en el código, pregúntate cuál de las tres la explica. A veces la respuesta será «ninguna», y entonces tendremos una pregunta aún más interesante.

—¿Y si el programa las incumple?

—Entonces lo diremos. Eso también es la Primera Ley.

## Cómo leer este libro

- Los diálogos plantean cada problema como un enigma. Antes de leer la solución, intenta deducirla.
- Los bloques de código vienen de los archivos reales de la versión 2.1.0. Las líneas largas están partidas para pantallas estrechas. Algunos comentarios, que en el original están en inglés, se conservan en inglés porque forman parte del código.
- A partir del capítulo 2, el código usa sangría de 2 espacios y algunos textos largos aparecen como la unión de varios trozos. Una copia partida así de todo el código Kotlin se compiló y superó las 107 pruebas. Dos comentarios que citaban la fecha de una grabación se han reformulado.
- Cuando un fragmento sea una parte de un archivo, el texto lo dirá. Cuando sea el archivo entero, también. En estos últimos solo se omite la cabecera de licencia, que se muestra una vez aquí.
- Los enigmas nacen de problemas reales del desarrollo. La estación, la doctora y Teseo son ficción.
- Lo que no está comprobado se declara como tal.

Esta es la cabecera de licencia de los archivos de código. En el original ocupa dos líneas; aquí la segunda está partida:

```kotlin
// SPDX-License-Identifier: GPL-3.0-or-later
// HJ8MEC Radio, an original project of HJ8MEC.
// Copyright (C) 2026 HJ8MEC.
```

HJ8MEC Radio es un proyecto original de **HJ8MEC** y es software libre bajo la GNU GPL, versión 3 o posterior. El controlador del receptor deriva del proyecto `librtlsdr`; sus autores se citan en el capítulo 3.

## Licencia de este libro

Este libro se puede compartir libremente. Tiene dos licencias, porque contiene dos clases de obra.

### El texto

El relato, las explicaciones, los ejercicios y la portada son Copyright © 2026 HJ8MEC y se publican bajo la licencia **Creative Commons Atribución-CompartirIgual 4.0 Internacional** (CC BY-SA 4.0):

`https://creativecommons.org/licenses/by-sa/4.0/deed.es`

Puedes copiarlo, redistribuirlo, traducirlo y adaptarlo, incluso con fines comerciales, si cumples estas condiciones:

- **Atribución:** cita a HJ8MEC y el título, enlaza la licencia e indica si hiciste cambios. No des a entender que el autor respalda tu versión.
- **Compartir igual:** si adaptas la obra, publica tu versión con la misma licencia o una compatible.
- **Sin restricciones añadidas:** no impongas condiciones ni medidas técnicas que impidan a otros hacer lo que la licencia permite.

El resumen anterior no sustituye al texto legal, disponible en la dirección indicada.

### El código

Todo el código citado, tanto los fragmentos de los capítulos como el Códice Final, es software bajo la **GNU General Public License, versión 3 o posterior** (GPL-3.0-or-later):

`https://www.gnu.org/licenses/gpl-3.0.html`

La licencia Creative Commons **no** se aplica al código. El controlador del receptor deriva de `librtlsdr`, publicado bajo GPL versión 2 o posterior, y conserva los avisos de sus autores. El código se entrega **sin ninguna garantía**.

### Trabajo de otras personas

El diseño del demodulador de Meteor sigue de cerca el de `meteor_demod`, y el formato de tramas e imagen se estableció leyendo `meteor_decode` y SatDump (GPL versión 3). Los dos primeros se publican bajo la licencia MIT, cuyo aviso se reproduce en su idioma original:

> Copyright © 2021 dbdexter-dev
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the “Software”), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

Los créditos de cada pieza se indican en el capítulo donde se estudia y en el Códice. Los nombres de productos, proyectos, satélites y marcas pertenecen a sus propietarios; mencionarlos no implica relación ni respaldo.

### Cómo se escribió

La estación Heliópolis y sus personajes son ficción creada para este libro. El estilo rinde homenaje a la ciencia ficción clásica, sin usar personajes ni textos de obras ajenas. El libro se escribió con la ayuda de un asistente de inteligencia artificial, Claude, de Anthropic, a partir del código del proyecto.

---

[Índice](README.md) · [Siguiente →](00-indice-general.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
