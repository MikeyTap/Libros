[← Anterior](17-capitulo-17-retratos-de-un-pase.md) · [Índice](README.md) · [Siguiente →](codice/01-arranque-y-base.md)

# Capítulo 18: El plano y las cicatrices

## Escena 1: La hoja en blanco

NILO miró largo rato la hoja que Vantor había desplegado.

—Podría escribir los nombres de los archivos.

—Eso es un inventario. Un plano dice **quién depende de quién**. No me lo cuentes de memoria. Haz que el código te lo diga.

**Experimento** · quien importa a quien

```python
import ast
from pathlib import Path
import radiopases

raiz = Path(radiopases.__file__).parent
usa = {}
for f in sorted(raiz.glob("*.py")):
    m, deps = f.stem, set()
    for n in ast.walk(ast.parse(f.read_text("utf-8"))):
        if isinstance(n, ast.ImportFrom) and n.level:
            if n.module:
                deps.add(n.module.split(".")[0])
            else:
                deps |= {a.name for a in n.names}
    if m != "__init__":
        usa[m] = {d for d in deps
                  if (raiz / (d + ".py")).exists()}

veces = {m: sum(m in v for v in usa.values())
         for m in usa}
print("mas usados:")
for m in sorted(veces, key=veces.get,
                reverse=True)[:5]:
    print(f"  {m:10} lo usan {veces[m]}")
print("nadie los importa:",
      sorted(m for m in veces if not veces[m]))


def nivel(m, camino=()):
    assert m not in camino, ("ciclo", camino)
    hijos = [nivel(d, camino + (m,))
             for d in usa.get(m, ())]
    return 1 + max(hijos, default=-1)


for k in range(max(map(nivel, usa)) + 1):
    nombres = sorted(m for m in usa if nivel(m) == k)
    print(k, " ".join(nombres[:4]))
    for i in range(4, len(nombres), 4):
        print("  " + " ".join(nombres[i:i + 4]))
```

Salida:

```text
mas usados:
  config     lo usan 15
  cw         lo usan 5
  sat        lo usan 5
  audio      lo usan 4
  kostka     lo usan 4
nadie los importa: ['server']
0 config cw fm_ventanas sstv
1 audio cwglide digital informe
  melodia sat
2 contactos entrada ficha kostka
3 correo kostka_debil publish
4 kostka_pase
5 funcube tmicrosat
6 analyze
7 server
```

El programa lee los archivos como **árboles de sintaxis**, sin ejecutarlos. Observa solo las importaciones relativas, las que empiezan por un punto, incluidas las escritas dentro de funciones.

—El nivel 0 no depende de nadie del proyecto —leyó NILO—. Al servidor solo lo llama `run.py`, que queda fuera del paquete. Cada nivel de arriba solo usa lo de abajo. Y la función `nivel` habría fallado si hubiera un **ciclo**.

### Las capas

De ese dibujo y de lo que ya estudiamos salen cinco capas:

1. **Cimientos:** configuración, audio, entrada.
2. **Mundo físico:** órbita y datos del satélite.
3. **Detectores y decodificadores:** SSTV, morse, melodías, paquetes y telemetría.
4. **Juez:** `analyze.py`, que los ordena y resume.
5. **Bordes:** servidor, interfaz, informes y publicaciones.

El nivel que calcula el experimento es una medida de dependencias. Las capas son una interpretación mía sobre **responsabilidades**. Se parecen, pero no son lo mismo.

—¿Qué ganas con las capas?

—Puedo usar un decodificador sin servidor. Lo hice en casi todos los experimentos.

—Esa es la prueba práctica de una buena separación.

## Escena 2: Patrones con nombre

—No busques patrones para presumir —advirtió Vantor—. Nombra los que **ya están**.

### Orquestador

`analizar` llama a las etapas en orden y reúne sus resultados. Los detectores no se llaman entre sí en cadena según su propio criterio: el orden vive en un sitio.

### Canalización

Dentro de un decodificador, los datos atraviesan **etapas**: filtrar, demodular, sincronizar, desempaquetar, verificar. Cada una entrega algo más estructurado que lo que recibió.

### Contrato por diccionarios

Las etapas se comunican con diccionarios que terminan en `resultado.json`. Es flexible y fácil de guardar. A cambio, nada comprueba que las claves existan o tengan el tipo esperado. Un error en el nombre de una clave solo aparece al ejecutar esa línea. Las clases de datos de Python permitirían declarar el contrato.

### Carpetas como base de datos

Cada captura es una carpeta. Se puede copiar, revisar y borrar a mano. Para un usuario y unas capturas es una elección razonable.

### Degradación con registro

Muchas etapas opcionales van dentro de un `try`. Si una falla, el análisis sigue y lo anota. Otras, como SSTV, morse fijo, decodificación digital y espectrograma, no tienen esa red: un error ahí detiene todo.

—Y una captura de excepciones muy ancha tiene un precio —recordó NILO—. Convierte un error de programación en una línea del registro que quizá nadie lea.

## Escena 3: Lo que cuesta

—¿Dónde se va el tiempo?

La documentación del proyecto da cifras orientativas de su propio equipo: la telemetría de un satélite tarda unos minutos; la familia de microsatélites, entre unos veinte y cuarenta; la lectura débil, de cinco a quince.

—No las medí yo, y en otra máquina cambiarán.

### De dónde viene el coste

Los capítulos anteriores lo explican: muchas **variantes** multiplicadas por muchas **ráfagas** multiplicadas por muchas **muestras**. Es un producto. Duplicar las variantes duplica el tiempo y, además, las oportunidades del azar.

### Si hubiera que crecer

Estas son **propuestas**. Nada de esto está en el programa ni se ha medido.

- Repartir las ráfagas independientes entre varios **procesos**.
- Leer grabaciones grandes **por bloques**.
- Guardar resultados intermedios para no repetir todo el análisis al cambiar solo el tono de morse.
- Una **cola** con cancelación, en vez de lanzar un hilo por pedido.
- Una base de datos ligera cuando listar miles de carpetas sea lento.

Y una advertencia:

—Antes de optimizar, **mide**. Un perfilador dice dónde está el tiempo. La intuición suele señalar otro sitio.

### Y si hubiera muchos usuarios

—¿Podrías publicar el servidor en Internet?

—No así. Una clave, sin cifrado, sin límite de intentos, un solo perfil y archivos locales. Para muchos usuarios habría que rediseñar la identidad, el aislamiento de datos, el transporte y los límites. Sería **otra** aplicación.

> **Bitácora.** La arquitectura correcta es la correcta **para un uso**. Decir cuál es ese uso forma parte del diseño.

## Escena 4: Las pruebas que faltan

—Dime la verdad sobre las pruebas.

NILO abrió la documentación.

—No hay una batería automática dentro del proyecto. Las comprobaciones se hicieron durante el desarrollo con guiones aparte, sobre grabaciones reales que no forman parte del repositorio. La app se probó solo en Windows.

—¿Y fueron inútiles?

—No. Anotan cosas muy valiosas: una grabación de telemetría dio sus tramas, y la **misma grabación invertida en el tiempo** dio cero. Ese control conserva la potencia y el espectro y destruye los mensajes. Pero si mañana alguien cambia una línea, nadie las repite solo.

### La primera red

Una **prueba automática** es un programa que comprueba otro programa. Empieza por las funciones **puras**, las que solo dependen de sus entradas.

**Experimento** · una primera bateria de pruebas

```python
from radiopases import config as C
from radiopases.kostka import crc16_x25


def prueba_grid_publico():
    assert C.grid_publico({"grid": "jj00aa"}) == "JJ00"


def prueba_celda_formula():
    assert C.celda_csv("=1+1") == "'=1+1"
    assert C.celda_csv("-5") == "-5"


def prueba_crc_conocido():
    assert crc16_x25(b"123456789") == 0x906E


def prueba_grid_invalido():
    try:
        C.grid_a_latlon("ZZ99")
    except ValueError:
        return
    raise AssertionError("acepto ZZ99")


for nombre, f in list(globals().items()):
    if nombre.startswith("prueba_"):
        try:
            f()
            print("bien  ", nombre)
        except AssertionError as e:
            print("FALLA ", nombre, "-", e)
```

Salida:

```text
bien   prueba_grid_publico
bien   prueba_celda_formula
bien   prueba_crc_conocido
FALLA  prueba_grid_invalido - acepto ZZ99
```

El valor `0x906E` para el texto `123456789` es el resultado de referencia publicado para este tipo de CRC. No sale del propio programa, y eso es lo importante: una prueba que copia la respuesta del código solo comprueba que el código no cambió.

—La última falla —dijo NILO—. Es la deuda 5, convertida en alarma.

—Una prueba que falla por un defecto conocido es una promesa escrita.

### Qué probar después

1. Funciones puras: CRC, locator, nombres de archivo, fechas.
2. **Señales sintéticas** con respuesta conocida, como las de este libro.
3. **Controles negativos**: ruido e inversión temporal deben dar cero.
4. Casos hostiles: rutas que escapan, tramos raros, archivos dañados.
5. Una prueba de principio a fin con una grabación pequeña que se pueda compartir sin revelar nada.

El tercero distingue a este proyecto: no basta con que encuentre cuando **hay** señal. Debe callar cuando **no** la hay.

## Escena 5: La historia de las versiones

Vantor extendió una segunda hoja.

—Un programa no nace con su arquitectura. Cuéntame cómo creció. Si no sabes algo, dilo.

NILO reunió las notas del proyecto.

1. **Al principio:** guiones sueltos. Hubo la retractación de los paquetes cortos que también salían del ruido.
2. **Versión 2:** una ficha, un solo video por pase, el morse con deriva y un instalador.
3. **Versión 3:** melodías débiles y ventanas de portadora FM.
4. **Versión 4:** mejoras en las melodías, horas marcadas como UTC y la regla del locator público de cuatro caracteres.
5. **Versión 5:** lectura del morse de una baliza por votación y un decodificador de paquetes a 9600 baudios, probado entonces **solo con señales sintéticas**; aceptar una captura en ZIP.
6. **Versión 6:** lectura de señal débil.
7. **Versión 7:** dos nuevas familias de satélites, el informe en PDF, los contactos y el borrador de correo.
8. **7.1:** elegir el juego de elementos orbitales más cercano a la grabación. En una comparación, la diferencia con el GPS del satélite pasó de más de 20 km a menos de 1 km.
9. **7.2:** corrección de fallos de seguridad y protección de las notas.
10. **7.3:** la fracción de segundo en la hora de inicio.
11. **7.4:** otro satélite de la misma familia y su melodía recuperada de la grabación en cuadratura.

Es un resumen: cada versión tuvo más cambios.

—¿Qué patrón ves?

—Casi cada salto nace de un **caso real** que lo anterior no resolvía. Y varias reglas nacen de un error: los controles de ruido, la privacidad del locator, la elección de elementos orbitales.

—Las cicatrices son la documentación más honrada de un sistema.

## Escena 6: El cuaderno completo

NILO juntó todas las deudas anotadas. Al ordenarlas, dejaron de ser una lista y mostraron **familias**.

### Fallar en silencio

- 4 y 21: un archivo dañado se reemplaza.
- 12 y 22: no se lee el código de salida de un programa externo.
- 15: soluciones descartadas sin aviso.
- 19: el sondeo se detiene sin mensaje.

### Escribir sin red

- 6: el perfil sin archivo temporal.
- 8: nombres que chocan al extraer.

### Entradas que nadie imaginó

- 3 y 5: índices y letras fuera de rango.
- 7: el límite de tamaño por parte.
- 9, 10 y 11: casos raros de morse e imagen.
- 16 y 20: tramos de descarga e indicativo con barra.
- 23: una fecha con el mes en número.

### Decir más, o distinto, de lo que se sabe

- 13 y 18: el veredicto y su color.
- 14 y 24: posición y geometría que viajan.

### Mantenimiento

- 1 y 2: datos repetidos que no coinciden.
- 17: dos copias en un puerto.

Quedaba una más, y no era de ningún archivo.

25. No hay una batería automática de pruebas. **Conocida.**

—¿Cuál arreglarías primero? —preguntó Vantor.

—No la más fácil. La que combine **daño** y **probabilidad**. Perder datos sin aviso, la 4 y la 21. Afirmar de más, la 18. Compartir lo que ubica, la 24. Y la 25 antes de todas, para no romper otra cosa al reparar.

—Es un buen orden. Es **tu** orden: la persona dueña de la estación puede tener otro.

El cuaderno dice también cómo se sabe cada cosa: reproducida, conocida o deducida del código. Una deuda deducida **todavía** puede estar equivocada.

## Bitácora del capítulo

- Un plano muestra dependencias, no solo nombres.
- El código puede analizarse a sí mismo con su árbol de sintaxis.
- Los patrones se nombran para conversar sobre ellos.
- Antes de optimizar se mide.
- Un sistema para una persona no se convierte en uno público abriendo un puerto.
- Las pruebas automáticas empiezan por lo puro y exigen controles negativos.
- La historia de un programa explica sus reglas.
- Las deudas agrupadas revelan causas comunes.

### Ejercicios del aprendiz

1. Escribe una prueba para la deuda 23.
2. ¿Qué herramienta común resolvería juntas la 4, la 6 y la 21?
3. Elige una propuesta de escalabilidad y di qué medirías antes.

Primera: formar el texto con una fecha conocida y exigir que contenga el nombre del mes. Segunda: un par de funciones para leer y escribir JSON, que distingan «no existe» de «está dañado», conserven el archivo dañado y escriban con temporal y reemplazo. Tercera: para repartir ráfagas entre procesos, cuánto tiempo del total se gasta en ese bucle.

## Epílogo

Amanecía sobre la cúpula. En el tablero seguían los dos planos y el cuaderno.

—La primera noche te pregunté qué habías aprendido de veintitrés bytes —dijo Vantor.

—Que parecían un mensaje.

—¿Y hoy?

NILO ordenó sus ideas.

—Que un programa que escucha el cielo debe hacer tres cosas. No afirmar lo que no puede probar. Mostrar cómo sabe lo que sabe, sin revelar más de lo necesario. Y decir cuándo no sabe.

—Esas son las tres leyes. ¿Las cumple tu programa?

NILO miró el cuaderno antes de responder.

—No siempre. Tengo la lista de los lugares donde falla.

Vantor tardó en contestar. Después empujó hacia él un volumen grueso, todavía sin leer.

—Entonces está listo para que lo lean entero. Sin resúmenes. Línea por línea.

En la portada decía **Códice Final**.

---

[← Anterior](17-capitulo-17-retratos-de-un-pase.md) · [Índice](README.md) · [Siguiente →](codice/01-arranque-y-base.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
