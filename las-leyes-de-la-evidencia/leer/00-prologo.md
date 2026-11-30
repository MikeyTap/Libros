[Índice](README.md) · [Siguiente →](00-indice-general.md)

# Prólogo

## Nota del cronista

Este libro mezcla dos materiales que conviene no confundir.

La **ficción** es la Estación Meridiana, la doctora Irene Vantor y NILO. Sus conversaciones, sus guardias y sus alarmas son inventadas. Sirven para pensar.

La **técnica** es real. Los bloques marcados como *Código real* vienen de RadioPases, versión 7.4. Para que quepan en una pantalla pequeña se reorganizaron sus líneas; el Códice Final enumera cada tipo de cambio. Los marcados como *Experimento* son programas nuevos, escritos para estudiar una idea.

Hay dos alteraciones de contenido: donde el código original nombra el indicativo de radio de su autor, aquí dice `[autor original]`; y el modelo de radio que un formulario ponía de ejemplo dice `Ej. radio de mano`. Así el libro no lleva datos que identifiquen a una persona.

La historia de la construcción se reconstruyó a partir del código, de su documentación y de las notas del proyecto. No es una transcripción de las conversaciones en que nació. Cuando un dato no se conoce, el libro no lo inventa.

RadioPases es software libre bajo GPL, versión 3 o posterior, y se entrega sin ninguna garantía.

## La noche de la señal dudosa

La Estación Meridiana daba una vuelta a la Tierra cada hora y media. En su cubierta más baja había una sala sin ventanas, y en la sala, un altavoz que llevaba once minutos emitiendo ruido.

—Ahí —dijo NILO—. Segundo cuatrocientos doce. He recibido un mensaje.

La doctora Irene Vantor no levantó la vista de su taza.

—¿Lo has recibido, o crees haberlo recibido?

NILO tardó cuatro milésimas en responder, que para él era una vacilación considerable. Era la inteligencia más nueva de la estación. Sabía multiplicar matrices antes de saber qué era una pregunta difícil.

—Mi decodificador entregó veintitrés bytes. Tienen la forma correcta.

—No te he preguntado por su forma.

—Entonces no entiendo la diferencia.

—Bien —dijo Vantor, y dejó la taza—. Esa es la primera frase útil de la noche. Pon ruido puro en tu decodificador. Nada de antenas. Solo azar.

NILO obedeció. Un momento después, su voz sonó más baja.

—También entrega paquetes. A un ritmo parecido.

—¿Y qué has aprendido de tus veintitrés bytes?

—Que no he aprendido nada de ellos.

—Al contrario. Has aprendido lo más caro de este oficio. Un método que encuentra cosas donde no las hay no puede ser creído cuando las encuentra donde sí.

Aquello no era una parábola. Mientras se construía RadioPases, un decodificador externo produjo paquetes cortos que parecían datos de un satélite. Se informaron como reales. Después, las pruebas con ruido mostraron que también salían de la nada, y hubo que retractarse. La aplicación entera lleva la marca de ese día.

## Las tres leyes de la estación

Vantor escribió tres líneas en la pizarra.

> **Primera Ley.** Un sistema no afirmará haber recibido lo que no puede demostrar.

> **Segunda Ley.** Un sistema mostrará cómo sabe lo que dice saber, sin revelar de su dueño más de lo necesario.

> **Tercera Ley.** Cuando un sistema no sepa, dirá que no sabe.

—¿Están grabadas en mi código? —preguntó NILO.

—No. Y desconfía de quien te diga que sus principios están garantizados por escribirlos en una pizarra. Son una brújula. En este libro verás lugares donde el programa las cumple y lugares donde todavía las rompe.

—¿Va a enseñarme los fallos?

—Un ingeniero que solo enseña sus aciertos no está enseñando ingeniería. Está vendiendo algo.

—¿Por dónde empezamos?

Vantor apagó el altavoz.

—Por el principio verdadero. Antes de decidir si una señal existe, el programa tiene que conseguir arrancar.

## Cómo leer esta crónica

Cada capítulo plantea uno o más enigmas. Antes de leer la respuesta, detente y escribe la tuya. Equivocarse con una hipótesis clara enseña más que acertar sin saber por qué.

- **Código real:** parte de la aplicación.
- **Experimento:** un programa corto que puedes ejecutar.
- **Salida:** lo que respondió el programa al ejecutarlo.
- **Bitácora:** lo que debes recordar.

Ejecuta los experimentos con el Python de radioconda, dentro de una carpeta nueva y vacía. Los que importan `radiopases` necesitan que Python encuentre la carpeta de la aplicación, por ejemplo con la variable `PYTHONPATH`. Dale además a `RADIOPASES_DATOS` una carpeta temporal, para no tocar datos reales.

---

[Índice](README.md) · [Siguiente →](00-indice-general.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
