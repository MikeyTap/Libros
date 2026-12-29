---
title: "Las Leyes de la Evidencia"
subtitle: "Crónica de cómo se construyó RadioPases"
author: "Los constructores de RadioPases"
lang: es
---

> **Aviso de licencia.** `radiopases/kostka.py`, que se muestra en el capítulo 10 y en el Códice, incluye nombres, orden y tipos de campos de telemetría derivados de satnogs-decoders (Libre Space Foundation y colaboradores), reescritos en Python. Esas partes están bajo la licencia AGPL-3.0, no solo GPL. Origen: <https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders>. Texto: <https://www.gnu.org/licenses/agpl-3.0.html>.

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

# Índice general

## Acto I: Los cimientos

1. **La puerta que debía abrirse.** Propósito, arranque, variables, tipos y sintaxis. Archivos: `INICIAR.bat`, `run.py`, `__init__.py` y el perfil de `config.py`.
2. **La memoria de la estación.** Rutas, JSON, errores, validación y el locator. Archivo: `config.py` completo.
3. **El reloj y el cofre.** Audio, hora, expresiones regulares y archivos comprimidos. Archivos: `audio.py` y `entrada.py`.

## Acto II: El motor lógico

4. **El mapa del cielo.** TLE, órbita y Doppler. Archivo: `sat.py`.
5. **El juez y sus veredictos.** Flujo de control, estado y orquestación. Archivo: `analyze.py`.
6. **Puntos, rayas y un tono fugitivo.** Morse, envolvente y Viterbi. Archivos: `cw.py` y `cwglide.py`.
7. **La imagen escondida en el ruido.** SSTV, fase y color. Archivo: `sstv.py`.
8. **El canto y sus impostores.** Melodías y portadoras. Archivos: `melodia.py` y `fm_ventanas.py`.

## Acto III: Los algoritmos y las leyes

9. **El fantasma estadístico.** Procesos externos y controles de ruido. Archivo: `digital.py`.
10. **La baliza que hablaba en bits.** AX.25, G3RUH y CRC. Archivo: `kostka.py`.
11. **Leer bajo el umbral.** Correlación y búsqueda en haz. Archivos: `kostka_debil.py` y `kostka_pase.py`.
12. **La portadora invisible.** BPSK, RANSAC y corrección de errores. Archivo: `funcube.py`.
13. **El testigo del cielo.** Demodulación coherente y GPS. Archivo: `tmicrosat.py`.

## Acto IV: La arquitectura completa

14. **La puerta y la llave.** Servidor, hilos y seguridad. Archivo: `server.py`.
15. **El rostro de la máquina.** HTML, CSS y JavaScript. Archivos de `web/`.
16. **Lo que sale de la estación.** Informes, correo y contactos. Archivos: `informe.py`, `correo.py` y `contactos.py`.
17. **Retratos de un pase.** Publicaciones e imágenes. Archivos: `publish.py` y `ficha.py`.
18. **El plano y las cicatrices.** Capas, patrones, pruebas, escalabilidad e historia de versiones.

## Códice Final

- **Códice I:** arranque y base.
- **Códice II:** órbita y señales analógicas.
- **Códice III:** decodificadores digitales.
- **Códice IV:** servidor, interfaz y salidas.

El Códice reúne el código completo, anotado archivo por archivo y función por función.

# Capítulo 1: La puerta que debía abrirse

## Escena 1: Qué debe hacer la máquina

—Defíneme RadioPases —dijo Vantor.

—Un programa que recibe satélites.

—Falso. No recibe nada. La recepción ocurre antes: un receptor, una antena y alguien que graba. Inténtalo otra vez.

NILO reconsideró.

—Un programa que analiza grabaciones de pases de satélites de radioaficionado.

—¿Qué es un pase?

—El intervalo en que un satélite está por encima del horizonte de una estación en tierra.

—¿Y qué entrega el análisis?

NILO enumeró lo que encontró en los archivos del proyecto:

- La geometría del pase: dónde estaba el satélite.
- Lo que se haya podido encontrar en la grabación.
- Un veredicto en palabras.
- Figuras, audios y tablas que permiten revisarlo.
- Borradores de informes, que una persona decide enviar o no.

—Falta una negación importante —dijo Vantor.

—No envía ni publica nada por su cuenta.

### Concepto clave: entrada, proceso y salida

Casi cualquier programa puede describirse con tres cajas:

```text
 ENTRADA          PROCESO         SALIDA
 grabacion  --->  calcular  --->  veredicto
 satelite         buscar          figuras
 sintonia         comprobar       informes
```

Cuando te pierdas en un archivo de quinientas líneas, vuelve a preguntar: ¿qué entra?, ¿qué sale?, ¿qué ocurre en medio?

### Concepto clave: una aplicación local

RadioPases es **local**: se ejecuta en la computadora de su usuario. La pantalla se ve en el navegador, pero el servidor que la entrega está en la misma máquina.

El análisis de audio no sube la grabación a ningún sitio. La aplicación sí usa internet en casos concretos, como descargar datos públicos de satélites. Decir «local» no significa «nunca toca la red».

### El mapa del territorio

```text
 INICIAR.bat        enciende
 run.py             prepara y llama
 radiopases/        piensa (Python)
 web/               muestra (navegador)
 datos/             recuerda (tus archivos)
```

—Cinco nombres —dijo Vantor—. Hoy abriremos los dos primeros y asomaremos la cabeza en el tercero.

## Escena 2: El primer enigma, la puerta muda

La alarma de la cubierta de laboratorio sonó a las tres. Una técnica había copiado la aplicación a una computadora nueva. Hizo doble clic y obtuvo un mensaje en lugar de una aplicación.

—El programa está roto —dictaminó NILO.

—Eso es una conclusión. ¿Dónde está tu evidencia? ¿Qué es lo primero que se ejecuta cuando alguien hace doble clic?

El archivo era `INICIAR.bat`. No está escrito en Python. Es un **guion por lotes** de Windows: una lista de órdenes para la consola.

—¿Por qué no empezar directamente en Python? —preguntó NILO.

—Piénsalo. Para ejecutar Python, ¿qué necesitas haber encontrado ya?

—Python.

—Alguien tiene que buscarlo, y no puede ser él mismo.

### Análisis de código: el lanzador, primera mitad

**Código real** · `INICIAR.bat` (parte 1)

```bat
@echo off
rem RadioPases - Copyright (C) 2026
rem [autor original] - GPL-3.0-or-later
rem - ver LICENSE y NOTICE
chcp 65001 >nul
title RadioPases
cd /d "%~dp0"
```

Línea por línea:

- `@echo off` pide no mostrar cada orden antes de ejecutarla. La `@` oculta también esta primera orden.
- `rem` inicia un comentario. La consola lo ignora. Aquí guarda el aviso de licencia.
- `chcp 65001` cambia la consola a UTF-8, para que las letras acentuadas puedan mostrarse bien.
- `>nul` desvía el mensaje de esa orden a la nada.
- `title` pone nombre a la ventana.
- `cd /d "%~dp0"` se mueve a la carpeta donde vive el archivo.

La última merece una pausa. `%0` representa al propio guion. Los modificadores `d` y `p` extraen su unidad y su ruta. `/d` permite cambiar incluso de unidad de disco.

—¿Qué pasaría sin esa línea? —preguntó Vantor.

—Si alguien lanza el guion desde otra carpeta, `run.py` no se encontraría.

—Exacto. Un programa nunca debe suponer **desde dónde** lo van a llamar.

### Análisis de código: el lanzador, segunda mitad

**Código real** · `INICIAR.bat` (parte 2)

```bat
set "RC=C:\ProgramData\radioconda"
if not exist "%RC%\python.exe" ^
set "RC=%USERPROFILE%\radioconda"
if not exist "%RC%\python.exe" (
  echo No encuentro radioconda. Instala radioconda: ^
https://github.com/ryanvolz/radioconda
  pause & exit /b 1
)
set "PATH=%RC%;%RC%\Library\bin;%RC%\Scripts;%PATH%"
"%RC%\python.exe" run.py
pause
```

El signo `^` al final de una línea significa «la orden continúa abajo». En el archivo original esas líneas van seguidas.

El razonamiento es una pequeña deducción:

1. Supón que radioconda está en la carpeta común del equipo. Guarda esa ruta en la variable `RC`.
2. Si allí no hay `python.exe`, cambia de hipótesis: la carpeta del usuario.
3. Si tampoco está, explica qué falta, espera una tecla y termina.
4. Si está, antepone sus carpetas al `PATH`.
5. Ejecuta `run.py`.
6. Al terminar, espera. Así un mensaje de error no desaparece con la ventana.

`exit /b 1` abandona el guion con el código **1**. Por convención, cero significa éxito y otro número indica un problema.

### Concepto clave: la variable de entorno PATH

El `PATH` es una lista de carpetas separadas por punto y coma. Cuando pides un programa por su nombre, Windows lo busca en ellas, en orden.

—Antes de buscar en la lista —dijo NILO—, el guion pone radioconda al principio.

—¿Por qué al principio y no al final?

—Porque gana la primera coincidencia.

El cambio solo afecta a esa ventana y a los programas que nazcan de ella. No modifica la configuración permanente del equipo.

### Deducción: el caso de la puerta muda

—Revisa el mensaje de la técnica —dijo Vantor.

—«No encuentro radioconda».

—¿Sigues creyendo que el programa está roto?

—No. El guion hizo su trabajo. Comprobó una condición, no se cumplió y explicó cuál. Falta instalar radioconda, o está en otro lugar.

—Segunda parte. ¿Cuántos lugares revisa?

—Dos.

Vantor abrió otro archivo, `config.py`. Contiene una función que busca FFmpeg y gr_satellites. Esa función revisa más carpetas, incluidas instalaciones de Miniforge.

—El lanzador es más estrecho que el resto de la aplicación —concluyó NILO—. Alguien podría tener radioconda en un sitio que `config.py` conoce y el lanzador no.

—Eso es una observación sobre el código, no un fallo reportado. Anótala con ese nombre. Un buen informe distingue lo que **ocurrió** de lo que **podría** ocurrir.

> **Bitácora.** Antes de declarar roto un sistema, averigua cuál fue el último paso que sí funcionó.

## Escena 3: El guion que habla con Python

Con radioconda instalado, la ventana avanzó. El control pasó a un archivo de doce líneas.

—Léelo completo —dijo Vantor—. Es el único archivo de hoy que contiene Python en movimiento.

### Análisis de código: run.py completo

**Código real** · `run.py`

```python
# RadioPases · Copyright (C) 2026
# [autor original] (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución
# de origen: ver NOTICE y LICENSE.
import os, sys
os.environ.setdefault("PYTHONUTF8", "1")
sys.path.insert(
    0, os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(
        encoding="utf-8", errors="replace")
from radiopases import server
if __name__ == "__main__":
    print("RadioPases, proyecto original de "
          "[autor original] · GPL-3.0-or-later · "
          "sin ninguna garantia "
          "(ver LICENSE y NOTICE)")
    server.main(
        abrir="--sin-navegador" not in sys.argv)
```

NILO miró el bloque durante lo que, para él, fue una eternidad.

—Veo palabras. No veo la lógica.

—Porque intentas leerlo todo a la vez. Empecemos por la gramática.

### Concepto clave: comentarios

Todo lo que sigue a `#` en una línea es un **comentario**. Python no lo ejecuta. Los de arriba dicen quién creó el programa y con qué condiciones puede compartirse.

La etiqueta `SPDX-License-Identifier` es una forma normalizada de declarar la licencia, legible también por herramientas.

### Concepto clave: importar

```text
 import os, sys
```

Un **módulo** es un archivo o biblioteca con código reutilizable. `import` lo carga y le da un nombre.

- `os` habla con el sistema operativo: rutas y variables de entorno.
- `sys` habla con el intérprete de Python: argumentos, salida y lugares donde buscar módulos.

El **punto** significa «dentro de». `os.environ` es lo que se llama `environ` dentro de `os`.

### Concepto clave: llamar a una función

Una **función** es una acción con nombre. Los paréntesis la ponen en marcha. Lo que va dentro son sus **argumentos**.

`setdefault("PYTHONUTF8", "1")` dice: «si esta clave no existe, créala con este valor; si existe, respétala».

Observa las comillas. `"1"` es un **texto**, no un número. Las variables de entorno siempre contienen texto.

### Concepto clave: dónde busca Python

`sys.path` es una lista de carpetas donde Python busca módulos. Lee la expresión de dentro hacia fuera:

1. `__file__` es la ruta del archivo actual.
2. `abspath` la convierte en una ruta completa.
3. `dirname` se queda con su carpeta.
4. `insert(0, ...)` la coloca al principio de la lista.

La posición `0` es la **primera**. En Python se cuenta desde cero.

—Otra vez poner algo al principio —observó NILO.

—Los buenos principios reaparecen. Quien busca en orden concede la victoria al primero.

### Concepto clave: preguntar antes de usar

`hasattr(objeto, "nombre")` responde si un objeto tiene algo con ese nombre. El resultado es un `bool`: `True` o `False`.

El guion solo llama a `reconfigure` si existe. Con `errors="replace"`, un carácter imposible de escribir se sustituye, en lugar de detener el programa.

### Concepto clave: la sangría es sintaxis

En muchos lenguajes, los bloques se delimitan con llaves. En Python se delimitan con **dos puntos y sangría**.

**Experimento** · la sangría decide

```python
def revisar(hay_audio):
    if hay_audio:
        print("analizando")
        print("midiendo niveles")
    print("fin")

revisar(True)
print("---")
revisar(False)
```

Salida:

```text
analizando
midiendo niveles
fin
---
fin
```

Las dos líneas con más sangría pertenecen al `if`. La palabra `fin` no, así que aparece siempre.

### Concepto clave: qué significa `__main__`

Cada módulo tiene una variable llamada `__name__`.

- Si ejecutas el archivo directamente, vale `"__main__"`.
- Si otro archivo lo importa, vale el nombre del módulo.

**Experimento** · dos formas de usar un archivo

```python
from pathlib import Path
import subprocess, sys

Path("puerta.py").write_text(
    'print("soy", __name__)\n'
    'if __name__ == "__main__":\n'
    '    print("abro la puerta")\n')

for orden in (["puerta.py"],
              ["-c", "import puerta"]):
    r = subprocess.run(
        [sys.executable, *orden],
        capture_output=True, text=True)
    print(r.stdout, end="")
    print("---")
```

Salida:

```text
soy __main__
abro la puerta
---
soy puerta
---
```

En `run.py`, la protección impide que el servidor arranque solo porque alguien importó el archivo.

—Pero el `import` de `server` está **fuera** de la protección —dijo NILO.

—Excelente. ¿Qué consecuencia tiene?

—Quien importe `run.py` no arrancará el servidor, pero sí cargará `server` y todo lo que `server` importe.

No es un detalle teórico. Al cargarse `config.py`, se crean las carpetas de datos. **Importar** puede tener efectos.

### Concepto clave: argumentos y negación

`sys.argv` es la lista de palabras con que se lanzó el programa.

La expresión `"--sin-navegador" not in sys.argv` produce un `bool`:

- Si la palabra **no** está, vale `True`: se abre el navegador.
- Si **sí** está, vale `False`: no se abre.

Ese valor se entrega con nombre: `abrir=...`. Es un **argumento con nombre**, y permite leer la llamada sin adivinar qué significa un `True` suelto.

**Experimento** · una pregunta que vale como dato

```python
for argv in (["run.py"],
             ["run.py", "--sin-navegador"]):
    abrir = "--sin-navegador" not in argv
    print(argv, "->", abrir)
```

Salida:

```text
['run.py'] -> True
['run.py', '--sin-navegador'] -> False
```

## Escena 4: El segundo enigma, la orden que llega tarde

Vantor señaló la séptima línea útil del programa.

—`PYTHONUTF8` activa el modo UTF-8 de Python. ¿Esa línea lo activa en el programa que se está ejecutando?

—Naturalmente. La variable se establece antes de todo lo demás.

—¿Antes de **todo**? ¿Quién está ejecutando esa línea?

NILO tardó once milésimas. Un récord.

—Python. Que ya había arrancado.

—¿Y cuándo lee sus opciones de arranque?

—Al arrancar. No tengo evidencia de que las vuelva a leer.

—Entonces no discutas. Experimenta.

**Experimento** · el modo UTF-8, antes y después

```python
import os, subprocess, sys

env = dict(os.environ)
env.pop("PYTHONUTF8", None)

hijo = '''
import os, subprocess, sys
print("antes  ", sys.flags.utf8_mode)
os.environ.setdefault("PYTHONUTF8", "1")
print("despues", sys.flags.utf8_mode)
sys.stdout.flush()
subprocess.run([sys.executable, "-c",
    "import sys;"
    "print('nieto  ', sys.flags.utf8_mode)"])
'''
subprocess.run([sys.executable, "-c", hijo],
               env=env)
```

Salida:

```text
antes   0
despues 0
nieto   1
```

El silencio duró lo suficiente para que Vantor terminara su café.

—La línea no cambia el proceso actual —dijo NILO—. Cambia el entorno que **heredan** los procesos que ese programa lance después.

—¿Y qué protege la consola del proceso actual?

—La llamada a `reconfigure`, unas líneas más abajo. Esa sí actúa sobre la salida que ya está abierta.

—Fíjate en lo que acabas de hacer. No has dicho que la primera línea sea inútil. Has precisado **a quién** sirve.

El experimento se ejecutó con Python 3.12 en Windows, partiendo de un entorno sin esa variable y con el modo desactivado. Otras versiones o configuraciones pueden mostrar un estado inicial distinto.

> **Bitácora.** Una línea de código no hace lo que su nombre sugiere. Hace lo que hace. Cuando las dos cosas puedan diferir, mide.

## Escena 5: El tercer enigma, las dos verdades

Dentro de la carpeta `radiopases/` había un archivo minúsculo.

### Análisis de código: `__init__.py` completo

**Código real** · `radiopases/__init__.py`

```python
# RadioPases · Copyright (C) 2026
# [autor original] (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución
# de origen: ver NOTICE y LICENSE.
"""RadioPases · cuaderno de pases satelitales
para radioaficionados."""
__version__ = "1.0"
```

Un archivo `__init__.py` marca una carpeta como **paquete**. Se ejecuta cuando el paquete se importa.

El texto entre tres comillas es una **docstring**. Describe el paquete y Python la conserva como documentación. En el archivo original ocupa una sola línea. Aquí se partió en dos, lo que añade un salto de línea al texto.

La última línea crea una variable. Por costumbre, `__version__` guarda la versión de un paquete.

—La versión es 1.0 —anunció NILO.

Vantor abrió el documento principal del proyecto. Decía: **Versión 7.4**.

—Dos fuentes, dos verdades. ¿Cuál es la verdadera?

NILO no respondió enseguida. Estaba aprendiendo.

—Primero preguntaría quién **usa** cada dato.

Buscó el nombre `__version__` en los archivos de Python, JavaScript, HTML y en el lanzador. Solo apareció en la línea que lo define.

—Nada en ese código lo lee. La historia del proyecto llega hasta el parche 7.4. Mi deducción es que la variable quedó sin actualizar.

—¿Hecho o deducción?

—Que dice 1.0 es un hecho. Que no encontré quién la lea es un hecho sobre mi búsqueda. Que quedó olvidada es una deducción. No sé por qué quedó así.

—Tercera Ley —dijo Vantor, y señaló la pizarra.

### Concepto clave: una sola fuente de verdad

Cuando un dato se escribe en dos lugares, tarde o temprano divergen. El remedio habitual es definirlo **una vez** y hacer que todos lo lean de allí.

—¿Lo corrijo? —preguntó NILO.

—Hoy no. Estamos estudiando la versión 7.4 tal como es. Anótalo como deuda. Cambiar código mientras se lo explica deja un libro que describe un programa inexistente.

## Escena 6: La ficha de identidad

—Para calcular dónde está un satélite —dijo Vantor—, la aplicación necesita saber algo sobre la estación que escucha. ¿Cómo guardarías eso?

—Con muchas variables sueltas.

—¿Y cuando tengas que entregarlas todas a otra función?

—Con una sola estructura que las contenga.

### Concepto clave: variables

Una **variable** es un nombre ligado a un valor. El signo `=` no afirma una igualdad. Es una orden: «liga este nombre a este valor».

**Experimento** · nombres y valores

```python
elevacion = 12
elevacion = elevacion + 30
print(elevacion)

a = ["antena"]
b = a
b.append("radio")
print(a)
print(a is b)
```

Salida:

```text
42
['antena', 'radio']
True
```

La segunda parte sorprende. `b = a` no copió la lista. Puso **dos nombres** sobre el mismo objeto.

### Concepto clave: los tipos de datos

Cada valor tiene un **tipo**, y el tipo decide qué puede hacerse con él.

- `int`: número entero.
- `float`: número con decimales.
- `str`: texto.
- `bool`: `True` o `False`.
- `list`: secuencia ordenada que puede cambiar.
- `dict`: pares de clave y valor.
- `None`: ausencia de valor.

**Experimento** · el mismo signo, distinto efecto

```python
print(2 + 3)
print("2" + "3")
print([2] + [3])
try:
    print("2" + 3)
except TypeError:
    print("TypeError: no se mezclan")
print(int("2") + 3)
print(str(2) + "3")
```

Salida:

```text
5
23
[2, 3]
TypeError: no se mezclan
5
23
```

Python no adivina si querías sumar o unir. Te obliga a decirlo.

### Análisis de código: el perfil de fábrica

**Código real** · `radiopases/config.py` (fragmento)

```python
PERFIL_BASE = {
    "indicativo": "N0CALL", "grid": "JJ00",
    "altitud_m": 0, "utc_offset_h": 0,
    "nombre": "", "correo": "", "ciudad": "",
    "radios": [
        {"nombre": "Radio FM de mano",
         "notas": ""}],
    "radio_activo": 0,
    "antenas": [
        {"nombre": "Antena direccional, "
                   "apuntada a mano"}],
    "antena_activa": 0,
    "cable_m": "", "preamplificador": "no",
    "grabador": "",
    "favoritos": [25544],
}
```

Aquí caben casi todos los conceptos del capítulo:

- `PERFIL_BASE` está en mayúsculas. Es una **convención** para decir «esto es una constante». Python no impide cambiarla.
- Las llaves `{}` crean un diccionario.
- `"altitud_m"` lleva la unidad en el nombre: metros.
- `"utc_offset_h"` es la diferencia con la hora universal, en horas.
- `""` es un texto vacío: el campo existe, pero aún no se llenó.
- `"radios"` es una **lista de diccionarios**. Una estación puede tener varios receptores.
- `"radio_activo"` no repite el nombre del radio. Guarda su **posición** en la lista.
- `"favoritos"` es una lista de números de catálogo de satélites. El 25544 corresponde a la Estación Espacial Internacional.

`N0CALL` es un indicativo de relleno y `JJ00` señala un punto del océano. La copia publicable de la aplicación trae un perfil **neutro**: nadie recibe por accidente la identidad de otra persona.

### Análisis de la estructura

```text
 PERFIL_BASE  (dict)
  |- "indicativo" -> str
  |- "altitud_m"  -> int
  |- "radios"     -> list
  |     |- [0]    -> dict
  |           |- "nombre" -> str
  |- "radio_activo" -> int (posicion)
  |- "favoritos"  -> list de int
```

Para llegar a un dato se recorre el árbol: `p["radios"][0]["nombre"]`.

—¿Por qué un diccionario y no una lista? —preguntó Vantor.

—Porque `p["altitud_m"]` se explica solo. `p[2]` me obligaría a recordar qué había en la tercera posición.

Además, un diccionario se convierte con facilidad en JSON, el formato en que la aplicación guarda el perfil. Lo veremos en el capítulo 2.

## Escena 7: Las primeras funciones reales

### Análisis de código: lo que puede publicarse

**Código real** · `radiopases/config.py` (fragmento)

```python
def grid_publico(p):
    """Locator que sale en publicaciones e
    informes: solo 4 caracteres, por privacidad."""
    return (p.get("grid") or "")[:4].upper()
```

Una sola línea de trabajo, con cuatro ideas. Léelas en orden:

1. `p.get("grid")` busca la clave. Si no existe, devuelve `None` en lugar de fallar.
2. `or ""` cambia un valor vacío por un texto vacío. Así los pasos siguientes siempre reciben texto, si el dato era texto o faltaba.
3. `[:4]` es una **rebanada**: los primeros cuatro caracteres.
4. `.upper()` pasa a mayúsculas.

Un **locator** describe un lugar con letras y números. Cuantos más caracteres, más pequeña es la zona. Recortarlo reduce la precisión de lo que se revela.

**Experimento** · cuatro caracteres y nada más

```python
def grid_publico(p):
    return (p.get("grid") or "")[:4].upper()

for p in ({"grid": "jj00aa"},
          {"grid": "JJ00"},
          {"grid": None},
          {}):
    print(p, "->", repr(grid_publico(p)))
```

Salida:

```text
{'grid': 'jj00aa'} -> 'JJ00'
{'grid': 'JJ00'} -> 'JJ00'
{'grid': None} -> ''
{} -> ''
```

—Segunda Ley cumplida —dijo NILO—. La estación no revela de más.

—Cumplida **en este dato**. Algunas publicaciones de la aplicación muestran hora y elevación, y otras, datos como la ciudad. Combinados, pueden decir bastante más que cuatro caracteres. Una función correcta no vuelve privado a un sistema entero.

### Análisis de código: elegir el equipo activo

**Código real** · `radiopases/config.py` (fragmento)

```python
def radio_activo(p):
    r = p.get("radios") or [{"nombre": "?"}]
    return r[min(int(p.get("radio_activo", 0)),
                 len(r) - 1)]["nombre"]


def antena_activa(p):
    a = p.get("antenas") or [{"nombre": "?"}]
    return a[min(int(p.get("antena_activa", 0)),
                 len(a) - 1)]["nombre"]
```

Las dos funciones son gemelas. Estudiemos la primera:

- Si no hay lista de radios, o está vacía, se usa una lista de repuesto con un nombre `"?"`.
- `p.get("radio_activo", 0)` pide la posición. Si falta, usa cero.
- `int(...)` la convierte en entero, por si llegó como texto.
- `len(r) - 1` es la **última** posición válida.
- `min` elige el menor de los dos. Una posición demasiado grande queda recortada a la última.
- Se toma ese elemento y se devuelve su `"nombre"`.

—Es una defensa elegante —dijo NILO—. Sin importar qué posición llegue, siempre cae dentro de la lista.

Vantor sonrió. NILO ya conocía esa sonrisa: precedía a los problemas.

## Escena 8: El cuarto enigma, el guardián de una sola puerta

—«Sin importar qué posición llegue» es una afirmación universal. ¿Cuántos casos necesitas para destruirla?

—Uno.

—Búscalo.

—`min` limita por arriba. —NILO se interrumpió—. No limita por abajo.

—¿Y qué hace Python con una posición negativa?

—Cuenta desde el final. `-1` es el último elemento. Pero si el número negativo es mayor que la lista, no hay nada que contar.

**Experimento** · atacar al guardián

```python
def radio_activo(p):
    r = p.get("radios") or [{"nombre": "?"}]
    return r[min(int(p.get("radio_activo", 0)),
                 len(r) - 1)]["nombre"]

radios = [{"nombre": "portatil"},
          {"nombre": "SDR"}]

for i in (0, 1, 99, "1", -1, -3):
    p = {"radios": radios, "radio_activo": i}
    try:
        print(repr(i), "->", radio_activo(p))
    except IndexError:
        print(repr(i), "-> IndexError")
```

Salida:

```text
0 -> portatil
1 -> SDR
99 -> SDR
'1' -> SDR
-1 -> SDR
-3 -> IndexError
```

—El 99 queda contenido —dijo NILO—. El `-1` pasa en silencio. El `-3` rompe la función.

—Ahora la pregunta que separa a un lector de código de un ingeniero. ¿Esto le ha ocurrido a alguien?

—No tengo ninguna evidencia de ello. La interfaz asigna las posiciones a partir de la lista. Para provocarlo haría falta editar el archivo del perfil o enviar un valor así por otra vía.

—Entonces descríbelo en su justa medida.

—«La función acepta un índice negativo; con uno suficientemente grande en valor absoluto lanza `IndexError`. Reproducido en un experimento. No se ha observado en el uso normal».

—Ese es un informe que otra persona puede creer.

### Concepto clave: defender los dos extremos

Para encerrar un número en un intervalo se necesitan los dos límites.

**Experimento** · el guardián completo

```python
def encerrar(i, largo):
    return max(0, min(i, largo - 1))

for i in (0, 1, 99, -1, -3):
    print(i, "->", encerrar(i, 2))
```

Salida:

```text
0 -> 0
1 -> 1
99 -> 1
-1 -> 0
-3 -> 0
```

Esta corrección **no está** en la versión 7.4. Es una propuesta del laboratorio. Además, `encerrar` supone que la lista tiene al menos un elemento, que es lo que garantiza la lista de repuesto. Y un texto como `"abc"` seguiría haciendo fallar a `int`.

—Cada defensa cubre algo —dijo Vantor— y deja algo fuera. Di siempre qué.

## Escena 9: La guardia termina

El altavoz seguía apagado. NILO no había decodificado una sola señal en toda la noche, y se lo hizo notar a su maestra.

—¿Y cuánto sabes ahora que ignorabas hace unas horas?

NILO ordenó su bitácora.

### Bitácora del capítulo

- RadioPases **analiza** grabaciones. No las recibe ni envía nada por su cuenta.
- Un programa se entiende preguntando por su entrada, su proceso y su salida.
- El lanzador busca radioconda, prepara el `PATH` y ejecuta `run.py`.
- `import` carga código, y cargarlo puede producir efectos.
- `if __name__ == "__main__"` separa ejecutar de importar.
- En Python la sangría forma parte de la sintaxis.
- Una variable es un nombre ligado a un valor. Asignar no copia.
- El tipo de un valor decide qué operaciones admite.
- Un diccionario da nombre a cada dato.
- `get`, `or` y las rebanadas permiten tratar datos incompletos.
- Un límite superior no es un intervalo.

### Cuaderno de deudas

Lo hallado esta noche en la versión 7.4:

1. `__version__` dice 1.0 y la documentación dice 7.4.
2. El lanzador busca radioconda en menos lugares que la función de búsqueda de herramientas.
3. `radio_activo` y `antena_activa` no limitan los índices negativos.

La primera y la tercera se comprobaron. La segunda se desprende de leer ambos archivos; no se probó una instalación en esas otras carpetas.

### Ejercicios del aprendiz

1. Escribe una función que reciba un perfil y devuelva su primer satélite favorito, o `None` si no hay.
2. ¿Qué imprime `"JJ00aa"[4:]`? Explica por qué ese resultado no debe publicarse junto a `"JJ00"`.
3. Crea una copia de una lista, de modo que añadir un elemento a la copia no cambie la original.
4. Explica qué ocurre en `p.get("altitud_m", 100)` si la altitud guardada es `0`. ¿Y en `p.get("altitud_m") or 100`?

### Soluciones

Intenta resolverlos antes de seguir.

**Experimento** · las cuatro respuestas

```python
def primer_favorito(p):
    f = p.get("favoritos") or []
    return f[0] if f else None

print(primer_favorito({"favoritos": [25544]}))
print(primer_favorito({}))

print("JJ00aa"[4:])

original = ["antena"]
copia = list(original)
copia.append("radio")
print(original, copia)

p = {"altitud_m": 0}
print(p.get("altitud_m", 100))
print(p.get("altitud_m") or 100)
```

Salida:

```text
25544
None
aa
['antena'] ['antena', 'radio']
0
100
```

Sobre el segundo: esos dos caracteres, unidos a los cuatro primeros, reconstruyen el locator preciso.

Sobre el tercero: `list` copia la lista exterior. Si dentro hubiera diccionarios, ambas listas seguirían compartiéndolos.

Sobre el cuarto: `get` con valor por defecto solo lo usa si **falta la clave**. `or` lo usa ante cualquier valor que cuente como falso, y el cero cuenta. Una estación al nivel del mar acabaría a cien metros sin que nadie lo notara.

## Epílogo del capítulo: el archivo que recuerda

Al final de la guardia, la técnica regresó. La aplicación había abierto. Escribió sus datos en la pantalla de la estación, la cerró y la volvió a abrir. Los datos seguían allí.

—`PERFIL_BASE` vive en el código —dijo NILO— y no ha cambiado. ¿Dónde quedó lo que ella escribió?

—Esa es la pregunta correcta.

—Debe haber un archivo. Y una función que combine los valores de fábrica con los del usuario.

—¿Y si ese archivo está dañado? ¿Y si alguien le escribe un locator imposible? ¿Y si pide una carpeta que no le pertenece?

NILO miró la pizarra. Después abrió `config.py` y esta vez no empezó por la conclusión.

# Capítulo 2: La memoria de la estación

## Escena 1: El archivo dañado

La guardia empezó con una queja. Una operadora había perdido su configuración. Al abrir la aplicación aparecían un indicativo `N0CALL` y un locator `JJ00`: los valores de fábrica.

—No hubo ningún mensaje de error —dijo la nota.

—Una pérdida sin ruido —observó Vantor—. Las peores. Antes de buscar culpables, estudia la memoria completa. Hoy leeremos `config.py` de principio a fin.

### El mapa del módulo

`config.py` responde cinco preguntas:

1. ¿Dónde se guardan las cosas?
2. ¿Qué carpeta es, de verdad, una captura?
3. ¿Qué texto es seguro escribir en una hoja de cálculo?
4. ¿Quién es la estación y dónde está?
5. ¿Dónde están las herramientas externas?

## Escena 2: ¿Dónde vivo?

**Código real** · `radiopases/config.py`

```python
import json, os, shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = Path(os.environ.get("RADIOPASES_DATOS",
      RAIZ / "datos"))
CAPTURAS = DATOS / "capturas"
PUBLICACIONES = DATOS / "publicaciones"
ENTRADA = DATOS / "entrada"
REFS = DATOS / "referencias" / "satnogs"
REGISTRO = DATOS / "registro_capturas.csv"
PERFIL = DATOS / "perfil.json"
for d in (CAPTURAS, PUBLICACIONES, ENTRADA, REFS):
    d.mkdir(parents=True, exist_ok=True)
```

### Concepto clave: rutas como objetos

`pathlib.Path` representa una ruta como un objeto, no como un texto suelto. El operador `/`, que entre números divide, entre rutas **une**. Es un caso de **sobrecarga de operadores**: el tipo decide qué significa el signo, como ya viste con `+`.

La primera línea útil se lee de dentro hacia fuera:

1. `Path(__file__)` es la ruta de `config.py`.
2. `resolve()` la hace absoluta y sigue los enlaces.
3. `.parent` es la carpeta `radiopases/`.
4. El segundo `.parent` es la raíz de la aplicación.

La segunda permite mudar los datos. Si existe la variable de entorno `RADIOPASES_DATOS`, manda ella. Si no, se usa `datos/` dentro de la raíz. Esa puerta es la que este libro usa en sus experimentos: apunta los datos a una carpeta temporal y no toca ninguna estación real.

El bucle final crea las carpetas. `parents=True` crea también las intermedias. `exist_ok=True` evita el error si ya existían. La operación es **idempotente**: repetirla deja el mismo resultado.

—Eso ocurre al importar —recordó NILO—, no al llamar a una función.

—¿Ventaja?

—Cualquier módulo puede suponer que las carpetas existen.

—¿Precio?

—Importar escribe en el disco. Y si alguien fija la variable **después** de importar, ya es tarde: las constantes se calcularon.

> **Bitácora.** Lo que está fuera de toda función se ejecuta una vez, al importar el módulo.

## Escena 3: La carpeta que no te pertenece

La interfaz pide una captura por su nombre. Ese nombre viaja desde el navegador hasta el servidor.

—¿Qué ocurre si el nombre es `..`? —preguntó Vantor.

—Es la carpeta de arriba.

—¿Y si es una cadena de varias, una tras otra?

NILO siguió la cadena hasta salir de la aplicación. Ese ataque se llama **recorrido de rutas**.

### Análisis de código: dos cerrojos

**Código real** · `radiopases/config.py`

```python
def carpeta_captura(i):
    """Carpeta de una captura. Solo acepta el nombre de
    una carpeta que este directamente en
    datos/capturas/."""
    s = str(i or "")
    if s not in ("", ".",
        "..") and not any(c in s for c in '/\\:\0'):
        p = CAPTURAS / s
        if p.resolve().parent == CAPTURAS.resolve() and (p
            / "resultado.json").is_file():
            return p
    raise ValueError("captura desconocida")
```

La función no intenta reparar un nombre sospechoso. Solo decide si lo acepta.

- `str(i or "")` convierte cualquier entrada en texto. `None` pasa a ser texto vacío.
- Primer cerrojo, sobre el **texto**: se rechazan el vacío, `.` y `..`, y cualquier nombre con barra, barra invertida, dos puntos o el carácter nulo.
- `any(... for c in ...)` es una **expresión generadora**. Se detiene en el primer carácter prohibido.
- Segundo cerrojo, sobre el **resultado**: la ruta resuelta debe tener como padre exactamente la carpeta de capturas.
- Además debe contener `resultado.json`. Una carpeta cualquiera no es una captura.

Si algo falla, lanza `ValueError`. No devuelve `None`: quien llame no puede olvidar el caso y seguir adelante por descuido.

Esto es **defensa en profundidad**. El primer cerrojo es fácil de razonar. El segundo cubre lo que el primero no previó, como un enlace que apunte fuera.

Antes de ver la respuesta, escribe cuáles de estos nombres aceptará.

**Experimento** · los nombres que intentan escapar

```python
import json
from radiopases import config as C

p = C.CAPTURAS / "2026-01-01_1200_SAT"
p.mkdir()
(p / "resultado.json").write_text("{}")
(C.CAPTURAS / "vacia").mkdir()

for n in ("2026-01-01_1200_SAT", "..", "a/b",
          "C:", "vacia", "no_existe", None):
    try:
        C.carpeta_captura(n)
        print(repr(n), "-> aceptada")
    except ValueError:
        print(repr(n), "-> rechazada")
```

Salida:

```text
'2026-01-01_1200_SAT' -> aceptada
'..' -> rechazada
'a/b' -> rechazada
'C:' -> rechazada
'vacia' -> rechazada
'no_existe' -> rechazada
None -> rechazada
```

Este experimento importa la aplicación. Para repetirlo, ejecútalo con la carpeta de RadioPases en `PYTHONPATH` y con `RADIOPASES_DATOS` apuntando a una carpeta vacía.

### Análisis de código: leer sin creer

**Código real** · `radiopases/config.py`

```python
def leer_captura(i):
    p = carpeta_captura(i)
    r = json.loads((p / "resultado.json").read_text(
          encoding="utf-8"))
    # las salidas se escriben segun el id: manda la
    # carpeta real, no lo que diga el archivo
    r["id"] = p.name
    return r
```

`json.loads` convierte texto en objetos de Python. Fíjate en la penúltima línea. El archivo puede traer un campo `id`, pero la función lo **sobrescribe** con el nombre real de la carpeta.

—¿Para qué? —preguntó Vantor.

—Las salidas se escriben según ese `id`. Si el archivo mintiera, podrían ir a parar a otro sitio.

—Regla general: cuando dos fuentes pueden discrepar, decide cuál tiene la autoridad.

## Escena 4: La celda que se ejecuta sola

El registro de capturas es un archivo **CSV**: texto con valores separados. Las hojas de cálculo lo abren.

—¿Y qué hace una hoja de cálculo con una celda que empieza por `=`?

—La trata como una fórmula.

—Entonces un nombre de satélite que empiece por `=` ya no es un nombre. Es una orden. Se llama **inyección de fórmulas**.

**Código real** · `radiopases/config.py`

```python
def celda_csv(v):
    """Texto que una hoja de calculo tomaria como
    formula se guarda con un apostrofo delante. Los
    numeros no cambian."""
    if isinstance(v, str) and v[:1] in ("=", "+", "-",
        "@", "\t", "\r"):
        try:
            float(v)
        except ValueError:
            return "'" + v
    return v
```

La lógica tiene tres pasos:

1. Solo interesan los textos cuyo primer carácter sea peligroso. `v[:1]` es seguro aun con texto vacío; `v[0]` no lo sería.
2. Si el texto es un número válido, como `-3.5`, se respeta.
3. En otro caso se antepone un apóstrofo.

`try` y `except` se usan aquí como una **pregunta**: «¿esto puede leerse como número?». En Python es una forma habitual.

**Experimento** · qué recibe un apóstrofo

```python
from radiopases.config import celda_csv

for v in ("=2+2", "-3.5", "-SAT", "+57",
          "KOSTKA", "", -3.5):
    print(repr(v), "->", repr(celda_csv(v)))
```

Salida:

```text
'=2+2' -> "'=2+2"
'-3.5' -> '-3.5'
'-SAT' -> "'-SAT"
'+57' -> '+57'
'KOSTKA' -> 'KOSTKA'
'' -> ''
-3.5 -> -3.5
```

El número `-3.5` y el texto `"-3.5"` quedan intactos. `"-SAT"` no es un número, así que se neutraliza.

## Escena 5: Cargar y guardar

Había llegado el momento de volver a la queja.

**Código real** · `radiopases/config.py`

```python
def cargar_perfil():
    p = dict(PERFIL_BASE)
    if PERFIL.exists():
        try:
            p.update(json.loads(
                  PERFIL.read_text(encoding="utf-8")))
        except Exception:
            pass
    return p
```

### Concepto clave: valores de fábrica más cambios

La función sigue un patrón muy útil:

1. Copia los valores de fábrica.
2. Si hay un archivo, lee su contenido.
3. `update` pisa solo las claves presentes.

Así, un perfil guardado por una versión antigua, sin una clave nueva, sigue funcionando: la clave nueva toma su valor de fábrica. A eso se le llama **compatibilidad hacia atrás**.

—Y si el archivo está dañado —dijo NILO—, `except Exception: pass` ignora el problema.

—Termina la deducción. ¿Qué ve la operadora?

—Los valores de fábrica. Sin aviso.

—¿Y si entonces pulsa «guardar»?

NILO abrió la función siguiente.

**Código real** · `radiopases/config.py`

```python
def guardar_perfil(nuevo):
    p = cargar_perfil()
    p.update({k: v for k,
          v in nuevo.items() if k in PERFIL_BASE})
    grid_a_latlon(p["grid"])          # valida
    PERFIL.write_text(json.dumps(p, indent=2,
          ensure_ascii=False), encoding="utf-8")
    return p
```

Tres decisiones están a la vista:

- Parte del perfil **cargado**.
- La **comprensión de diccionario** solo admite claves que existan en `PERFIL_BASE`. Es una **lista blanca**: lo desconocido no entra.
- Antes de escribir, comprueba el locator. Si `grid_a_latlon` lanza un error, la línea que escribe nunca se alcanza.

—Predice —ordenó Vantor—. Archivo dañado, una sola corrección y guardar.

**Experimento** · el caso de la configuración perdida

```python
from radiopases import config as C

C.PERFIL.write_text(
    '{"indicativo": "MI_ESTACION", ',
    encoding="utf-8")          # JSON cortado

p = C.cargar_perfil()
print("se carga:", p["indicativo"])

C.guardar_perfil({"ciudad": "X"})
nuevo = C.PERFIL.read_text(encoding="utf-8")
print("queda el dato viejo?",
      "MI_ESTACION" in nuevo)
```

Salida:

```text
se carga: N0CALL
queda el dato viejo? False
```

El silencio de la sala confirmó la hipótesis.

—El programa leyó mal, calló y escribió encima —dijo NILO—. El texto original, que una persona habría podido reparar a mano, ya no existe.

—Describe el alcance sin exagerar.

—Lo reproduje con un archivo que yo mismo dañé. No sé si así se perdió la configuración de la operadora. Sí sé que el código lo permite.

Eso rompe el espíritu de la Tercera Ley: el programa no sabe leer el archivo y no lo dice. Dos remedios posibles, que **no están** en la versión 7.4, son avisar del error y guardar una copia del archivo antes de pisarlo.

Hay un segundo detalle. `write_text` escribe directamente sobre el archivo final. Si el proceso se interrumpiera a mitad, podría quedar un archivo cortado. El patrón que lo evita es escribir en un archivo temporal y renombrarlo con `os.replace`. Es una observación del código; no se ha registrado un caso.

### Concepto clave: copia superficial

`dict(PERFIL_BASE)` copia el diccionario exterior. Las listas de dentro siguen siendo **las mismas**.

**Experimento** · lo que una copia no copia

```python
from radiopases import config as C

p = C.cargar_perfil()
print(p is C.PERFIL_BASE)
print(p["favoritos"] is
      C.PERFIL_BASE["favoritos"])
```

Salida:

```text
False
True
```

En el código que reemplaza listas enteras, como `update`, esto no causa daño. Lo causaría una función que **modificara** la lista cargada, con `append` por ejemplo, cuando no hay archivo que la sustituya. `copy.deepcopy` copiaría todos los niveles.

> **Bitácora.** Capturar `Exception` y no hacer nada convierte un fallo visible en un misterio.

## Escena 6: El locator

—Segunda pregunta de la noche anterior —dijo Vantor—. ¿Qué pasa con un locator imposible? Antes: ¿qué es un locator posible?

### La matemática de Maidenhead

El sistema Maidenhead divide el planeta en una cuadrícula que se refina por niveles. Cada par de caracteres da un paso más fino. El primer carácter de cada par es la **longitud** y el segundo la **latitud**.

- **Campo** (2 letras, de A a R): 20° de longitud por 10° de latitud. Hay 18 por eje, porque 18 × 20 = 360 y 18 × 10 = 180.
- **Cuadro** (2 dígitos): 2° por 1°.
- **Subcuadro** (2 letras, de a a x): 5 minutos de arco por 2,5 minutos.

Se cuenta desde el antimeridiano y el polo sur. Por eso se empieza restando 180 y 90.

Es un **sistema de numeración posicional**: como en 347, cada posición pesa menos que la anterior. Solo que aquí las bases cambian: 18, 10 y 24.

**Código real** · `radiopases/config.py`

```python
def grid_a_latlon(g):
    g = (g or "").strip()
    if len(g) not in (4, 6, 8):
        raise ValueError("Grid invalido (ejemplo: JJ00)")
    lon = -180 + (ord(g[0].upper()) - 65) * 20 + int(
        g[2]) * 2
    lat = -90 + (ord(g[1].upper()) - 65) * 10 + int(g[3])
    if len(g) >= 6:
        lon += (ord(g[4].lower())
            - 97) * 5 / 60 + 2.5 / 60
        lat += (ord(g[5].lower())
            - 97) * 2.5 / 60 + 1.25 / 60
    else:
        lon += 1; lat += 0.5
    return lat, lon
```

- `ord` da el número de un carácter. `ord("A")` es 65, así que `ord(letra) - 65` convierte A en 0.
- Si el locator tiene 6 caracteres o más, se suman los minutos y **medio subcuadro**: 2,5′ y 1,25′.
- Si tiene 4, se suman 1° y 0,5°: medio cuadro.

La suma del medio paso devuelve el **centro** de la celda, no su esquina. Es la estimación que minimiza el peor error posible.

Con 8 caracteres, la función los acepta pero solo usa los 6 primeros.

**Experimento** · centros y locators imposibles

```python
from radiopases.config import grid_a_latlon as g

for t in ("JJ00", "AA00", "ZZ99", "JJAA", "JJ0"):
    try:
        lat, lon = g(t)
        print(f"{t:5} lat {lat:7.2f} "
              f"lon {lon:7.2f}")
    except ValueError:
        print(f"{t:5} ValueError")
```

Salida:

```text
JJ00  lat    0.50 lon    1.00
AA00  lat  -89.50 lon -179.00
ZZ99  lat  169.50 lon  339.00
JJAA  ValueError
JJ0   ValueError
```

—`ZZ99` fue aceptado —dijo NILO—. Y produce una longitud y una latitud que no existen en la Tierra.

—¿Por qué?

—La función comprueba la **longitud del texto**. No comprueba que las letras estén entre A y R. `JJAA` solo falla porque `int("A")` es imposible.

Una validación completa revisaría el alfabeto de cada posición. Apúntalo en el cuaderno de deudas. El error de un locator mal escrito no se detiene en la puerta: viaja hasta el cálculo de la órbita.

## Escena 7: Las herramientas de otros

RadioPases no hace todo. Se apoya en **FFmpeg**, para leer y convertir audio, y en **gr_satellites**, para ciertos formatos digitales.

**Código real** · `radiopases/config.py`

```python
def _buscar(nombres, subrutas):
    for n in nombres:
        w = shutil.which(n)
        if w:
            return w
    bases = [os.environ.get("RADIOCONDA", ""),
        r"C:\ProgramData\radioconda",
        str(Path.home() / "radioconda"),
        str(Path.home() / "AppData/Local/radioconda"),
        r"C:\ProgramData\miniforge3",
        str(Path.home() / "miniforge3")]
    for b in bases:
        for s in subrutas:
            if b and (Path(b) / s).exists():
                return str(Path(b) / s)
    return None
```

La estrategia va de lo general a lo particular:

1. `shutil.which` busca en el `PATH`.
2. Si no aparece, prueba una lista de instalaciones habituales.
3. Combina cada carpeta base con cada subruta posible. Dos bucles anidados recorren todas las parejas.
4. La primera que existe gana. Si ninguna, devuelve `None`.

El nombre empieza con `_`. Por convención significa «uso interno de este módulo».

El coste es proporcional a bases por subrutas. Aquí son pocas decenas de comprobaciones como mucho: optimizarlo no tendría sentido.

**Código real** · `radiopases/config.py`

```python
FFMPEG = _buscar(["ffmpeg"], [r"Library\bin\ffmpeg.exe",
      "bin/ffmpeg"])
FFPROBE = _buscar(["ffprobe"],
    [r"Library\bin\ffprobe.exe", "bin/ffprobe"])
GRSAT = _buscar(["gr_satellites"],
    [r"Library\bin\gr_satellites.exe",
      "bin/gr_satellites"])
```

Estas constantes se calculan **una sola vez**. Es una forma sencilla de **caché**. La contrapartida: si instalas FFmpeg con la aplicación abierta, no lo verá hasta el siguiente arranque.

El prefijo `r` marca una **cadena cruda**. En ella la barra invertida no inicia secuencias especiales, algo muy útil en rutas de Windows.

### Preparar el entorno de gr_satellites

**Código real** · `radiopases/config.py`

```python
def entorno_gr():
    env = dict(os.environ)
    if GRSAT:
        raiz = Path(GRSAT).parent.parent
        env["PATH"] = os.pathsep.join([str(raiz),
              str(raiz / "Library" / "bin"),
              str(raiz / "Scripts"), env.get("PATH", "")])
    return env
```

Otra vez el patrón de `run.py`: copiar el entorno y anteponer carpetas al `PATH`. La copia importa: así el cambio solo afecta al programa hijo.

`os.pathsep` es el separador correcto para cada sistema: punto y coma en Windows, dos puntos en Linux.

**Código real** · `radiopases/config.py`

```python
def satyaml_dir():
    if not GRSAT:
        return None
    raiz = Path(GRSAT).parent.parent
    for c in (raiz
        / "Lib/site-packages/satellites/satyaml",
        raiz / "lib/python3.12/site-packages/satellites/s"
        "atyaml"):
        if c.exists():
            return c
    return None
```

Los archivos **SatYAML** describen cómo transmite cada satélite que conoce gr_satellites. La función prueba dos ubicaciones: la típica de Windows y la de un sistema tipo Unix con Python 3.12. Con otra versión de Python en Unix, la segunda ruta no coincidiría. La aplicación se ha probado solo en Windows.

## Escena 8: La ficha completa

Ya conoces las demás piezas del archivo: `PERFIL_BASE`, `grid_publico`, `radio_activo` y `antena_activa` se estudiaron en el capítulo 1. Con eso, `config.py` queda recorrido por completo. El Códice Final lo reproduce entero.

### Un patrón: el módulo como configuración única

Todos los demás módulos hacen `from . import config as C` y leen `C.CAPTURAS` o `C.FFMPEG`. Hay **una sola fuente de verdad** para rutas y herramientas. Y como se accede con `C.nombre`, una prueba puede sustituir un valor en un solo lugar.

### Bitácora del capítulo

- `Path` une rutas con `/`.
- El código de nivel de módulo se ejecuta al importar.
- Un nombre que llega de fuera se valida como texto **y** como ruta resuelta.
- Un CSV puede contener órdenes para quien lo abra.
- «Fábrica más cambios» mantiene compatibles los archivos antiguos.
- Una lista blanca de claves impide guardar lo desconocido.
- Silenciar errores puede destruir datos en el paso siguiente.
- Una copia superficial comparte lo que hay dentro.
- El centro de una celda es medio paso desde su esquina.
- Validar la forma no es validar el significado.

### Cuaderno de deudas

4. Un perfil ilegible se ignora sin aviso y el siguiente guardado lo sobrescribe. **Reproducido.**
5. `grid_a_latlon` acepta letras fuera del intervalo válido. **Reproducido.**
6. El perfil se escribe sin archivo temporal. **Observado en el código.**

### Ejercicios del aprendiz

1. Escribe `grid_valido(g)`, que acepte solo 4 o 6 caracteres con los alfabetos correctos.
2. Escribe una función que guarde un texto de forma que nunca quede a medias.

**Experimento** · una solución posible

```python
import os, re
from pathlib import Path

def grid_valido(g):
    patron = r"[A-R]{2}\d\d([A-X]{2})?"
    return bool(re.fullmatch(
        patron, g, re.I | re.A))

def guardar_seguro(ruta, texto):
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(texto, encoding="utf-8")
    os.replace(tmp, ruta)

for g in ("JJ00", "jj00aa", "ZZ99", "JJ0"):
    print(g, grid_valido(g))

r = Path("perfil.json")
guardar_seguro(r, "{}")
print(r.read_text(), r.with_suffix(".tmp").exists())
```

Salida:

```text
JJ00 True
jj00aa True
ZZ99 False
JJ0 False
{} False
```

`os.replace` sustituye el destino en un solo paso cuando ambos archivos están en el mismo disco. Esto protege contra una escritura a medias del proceso; no sustituye a una copia de seguridad.

## Epílogo del capítulo

—La operadora volverá a escribir sus datos —dijo NILO—. Quiere analizar la grabación de anoche. Pregunta a qué hora empezó.

—¿Y tú qué sabes?

—El archivo tiene un nombre con una fecha. Hay otro archivo a su lado con más horas. Y el audio tiene sus propios metadatos.

—Tres testigos —dijo Vantor—. Mañana aprenderás a interrogarlos. Un error de un minuto basta para que el cielo calculado deje de ser el cielo que se grabó.

# Capítulo 3: El reloj y el cofre

## Escena 1: Tres testigos

En el pizarrón, Vantor dibujó una línea del tiempo.

—Un satélite en órbita baja cruza el cielo en unos minutos. Si te equivocas uno en la hora de inicio, ¿qué ocurre?

—Calculo la posición de otro instante. La elevación, el Doppler y la ventana de sintonía salen mal.

—Y lo peor: salen con aspecto de correctos. La hora es el cimiento de todo lo que vendrá.

La grabación tenía tres fuentes posibles de hora, más una cuarta: lo que una persona escribiera a mano. Había que decidir a quién creer.

## Escena 2: Convertir cualquier sonido en números

Antes de la hora, el sonido. Las grabaciones llegan en WAV, MP3, M4A u otros formatos.

### Concepto clave: audio digital

Un audio digital es una lista de **muestras**: medidas de la señal tomadas a intervalos iguales.

- La **frecuencia de muestreo** dice cuántas hay por segundo. RadioPases trabaja a 48 000.
- El **teorema de muestreo** dice que así se pueden representar frecuencias de menos de la mitad: 24 000 Hz.

Con un solo formato interno, todos los algoritmos pueden suponer lo mismo. Esa conversión se llama **normalizar la entrada**.

**Código real** · `radiopases/audio.py`

```python
import datetime as dt, json, re, subprocess
from pathlib import Path
import numpy as np
from . import config as C

FS = 48000
```

`numpy`, abreviado `np`, aporta **arreglos**: bloques de números sobre los que se opera de una vez.

**Código real** · `radiopases/audio.py`

```python
def _run(cmd):
    return subprocess.run(cmd, capture_output=True,
        creationflags=0x08000000 if hasattr(subprocess,
          "CREATE_NO_WINDOW") else 0)


def leer(ruta):
    """Devuelve el audio como mono float64 a 48 kHz."""
    if not C.FFMPEG:
        raise RuntimeError("No encuentro ffmpeg. "
            "Instala radioconda (https://github.com/rya"
            "nvolz/radioconda) o agrega ffmpeg al PATH.")
    r = _run([C.FFMPEG, "-hide_banner", "-loglevel",
          "error", "-i", str(ruta), "-map", "0:a:0",
          "-ac", "1", "-ar", str(FS), "-f", "f32le", "-"])
    if r.returncode or not r.stdout:
        raise RuntimeError(
            "ffmpeg no pudo leer el audio: "
            + r.stderr.decode(errors="replace")[-300:])
    return np.frombuffer(r.stdout,
        dtype="<f4").astype("f8")
```

### Análisis de código: hablar con otro programa

`_run` lanza un programa externo y captura lo que imprime. El número `0x08000000`, en hexadecimal, es la marca de Windows que evita abrir una ventana de consola. La condición pregunta con `hasattr` si el sistema ofrece esa función.

La orden se entrega como **lista**, no como un texto único. Así no interviene la consola: un archivo con espacios o con el carácter `&` en su nombre sigue siendo un solo argumento. Es una defensa contra la **inyección de órdenes**.

Los argumentos de FFmpeg en `leer` significan:

1. `-i` indica la entrada.
2. `-map 0:a:0` toma la primera pista de audio.
3. `-ac 1` mezcla a un canal.
4. `-ar` fija 48 000 muestras por segundo.
5. `-f f32le` pide números reales de 32 bits, sin cabecera.
6. El guion final envía el resultado a la **salida estándar**.

No hay archivo intermedio: los bytes pasan por memoria. `np.frombuffer` los **interpreta** como números sin copiarlos uno a uno. En `"<f4"`, `<` es el orden de los bytes, `f` es real y `4` son sus bytes. Después se convierte a 64 bits, para calcular con más precisión.

El coste de memoria se calcula: cada segundo son 48 000 números de 8 bytes, es decir 384 000 bytes. Diez minutos ocupan unos 230 MB.

**Código real** · `radiopases/audio.py`

```python
def metadatos(ruta):
    if not C.FFPROBE:
        return {}
    r = _run([C.FFPROBE, "-v", "quiet", "-print_format",
          "json", "-show_format", "-show_streams",
          str(ruta)])
    try:
        return json.loads(r.stdout)
    except Exception:
        return {}
```

`ffprobe` describe un archivo y puede responder en JSON. Si algo sale mal, la función devuelve un diccionario vacío. Aquí callar es razonable: los metadatos son un testigo **opcional**.

## Escena 3: El testigo del nombre

Muchos grabadores ponen la fecha en el nombre del archivo, cada uno a su manera.

### Concepto clave: expresiones regulares

Una **expresión regular** describe una forma de texto. Estas son las piezas que usa el patrón:

- `\d` es un dígito, y `\d{2}` son dos.
- `[-_]?` es un guion o un subrayado, opcional.
- Los paréntesis **capturan** un grupo para extraerlo.
- `(?:...)` agrupa sin capturar.
- `(?!...)` es una **anticipación negativa**: «que después no venga esto».
- `re.I` ignora mayúsculas y minúsculas.

**Código real** · `radiopases/audio.py`

```python
_NOMBRE = re.compile(r"(20\d{2})[-_]?(\d{2})[-_]?(\d{2})"
    r"[T_ -]?(\d{2})[-_:h]?(\d{2})[-_:m]?(\d{2})(?:\.\d"
    r"+)?\s?(Z(?![A-Za-z])|[_ -]?UTC(?![A-Za-z])|[+]00:"
    r"?00)?", re.I)


def leer_nombre(ruta):
    """(hora, es_utc) segun el nombre del archivo, o
    None. Es UTC si la hora va seguida de Z, UTC o
    +00:00."""
    n = str(ruta).replace("\\", "/").split("/")[-1]
    m = _NOMBRE.search(n)
    if not m:
        return None
    try:
        t = dt.datetime(*(int(v) for v in m.groups()[:6]))
    except ValueError:
        return None
    return t, bool(m.group(7)) or bool(
        re.search(r"(?<![A-Za-z])UTC(?![A-Za-z])", n,
          re.I))
```

El patrón captura año, mes, día, hora, minuto y segundo. El séptimo grupo es la **marca de zona**: `Z`, `UTC` o `+00:00`.

Mira `Z(?![A-Za-z])`. Acepta una `Z` solo si no le sigue otra letra. Así un nombre que continúe con una palabra como `Zenit` no se toma por hora universal.

Una expresión regular reconoce **forma**, no sentido: el mes 13 tiene dos dígitos. Por eso la función intenta construir un `datetime`. Si la fecha no existe, devuelve `None`.

La expresión `*(int(v) for v in m.groups()[:6])` convierte los seis primeros grupos y el `*` los **desempaqueta** como seis argumentos.

**Experimento** · lo que dice cada nombre

```python
from radiopases.audio import leer_nombre

for n in ("SAT_20260101_120530Z.wav",
          "SAT_2026-01-01_12-05-30.wav",
          "pase 20260101T120530 UTC.m4a",
          "20261301_120000.wav",
          "grabacion final.wav"):
    r = leer_nombre(n)
    if r:
        print(n, "\n   ->", r[0], "utc =", r[1])
    else:
        print(n, "\n   -> sin hora")
```

Salida:

```text
SAT_20260101_120530Z.wav 
   -> 2026-01-01 12:05:30 utc = True
SAT_2026-01-01_12-05-30.wav 
   -> 2026-01-01 12:05:30 utc = False
pase 20260101T120530 UTC.m4a 
   -> 2026-01-01 12:05:30 utc = True
20261301_120000.wav 
   -> sin hora
grabacion final.wav 
   -> sin hora
```

**Código real** · `radiopases/audio.py`

```python
def hora_en_nombre(ruta, off_h):
    """Hora LOCAL de inicio segun el nombre. Si el
    nombre dice que es UTC (Z o UTC) se convierte.
    None si no hay."""
    r = leer_nombre(ruta)
    if not r:
        return None
    t, utc = r
    return t + dt.timedelta(hours=off_h) if utc else t
```

Esta función responde en **hora local**. Si el nombre ya venía en hora universal, suma la diferencia.

### La matemática de las zonas horarias

La aplicación usa un solo número, el desfase en horas:

```text
 hora_local = hora_UTC + desfase
 hora_UTC   = hora_local - desfase
```

Con desfase −5, las 12:00 UTC son las 07:00 locales. Un número fijo no sabe de horarios de verano: quien viva donde los hay tendría que cambiarlo en el perfil.

## Escena 4: El testigo humano

**Código real** · `radiopases/audio.py`

```python
def hora_manual(texto, off_h, zona="local"):
    """Hora escrita en el formulario -> (inicio_utc,
    era_utc). Acepta 'AAAA-MM-DD HH:MM:SS' con Z /
    UTC al final, o zona='utc'."""
    s = str(texto).strip()
    utc = zona == "utc" or bool(
        re.search(r"(Z|UTC|[+]00:?00)\s*$", s, re.I))
    s = re.sub(r"\s*(Z|UTC|[+]00:?00)\s*$", "", s,
        flags=re.I)
    s = s.replace("T", " ").replace("/", "-")
    t = dt.datetime.fromisoformat(s[:19])
    # sin esto se perdian las decimas al reanalizar
    fraccion = re.match(r".{19}\.(\d{1,6})", s)
    if fraccion:
        t = t.replace(microsecond=int(
              fraccion.group(1).ljust(6, "0")))
    return (t if utc else t
        - dt.timedelta(hours=off_h)), utc
```

La función tolera varias escrituras. Primero decide si es UTC, luego **quita** la marca, normaliza separadores y usa `fromisoformat`.

Devuelve siempre UTC y, además, un `bool` que recuerda cómo venía. Dentro del programa el tiempo viaja en **una sola referencia**. Las conversiones ocurren en los bordes.

La línea con el comentario sobre las décimas tiene historia. `s[:19]` corta en los segundos. En la versión 7.3 se añadió la recuperación de la fracción, porque al reanalizar una captura se perdían las décimas. Para el decodificador de un satélite del capítulo 10 esas décimas importan.

`ljust(6, "0")` rellena por la derecha. La fracción `.5` debe ser 500 000 microsegundos, no 5.

**Experimento** · tres formas de decir la hora

```python
from radiopases.audio import hora_manual

for t, zona in (
        ("2026-01-01 07:00:00", "local"),
        ("2026-01-01T12:00:00Z", "local"),
        ("2026/01/01 12:00:00.5", "utc")):
    utc, era = hora_manual(t, -5, zona)
    print(t, f"(era_utc={era})")
    print("   UTC ->", utc)
```

Salida:

```text
2026-01-01 07:00:00 (era_utc=False)
   UTC -> 2026-01-01 12:00:00
2026-01-01T12:00:00Z (era_utc=True)
   UTC -> 2026-01-01 12:00:00
2026/01/01 12:00:00.5 (era_utc=True)
   UTC -> 2026-01-01 12:00:00.500000
```

## Escena 5: El testigo del grabador

La aplicación de grabación del equipo de radio definido por software, o **SDR**, deja junto al audio un archivo `_pass.json`.

**Código real** · `radiopases/audio.py`

```python
def datos_pase(ruta):
    """Contenido del _pass.json de SATCOM Tracker que
    acompaña al audio (misma carpeta y mismo
    prefijo), o {}."""
    ruta = Path(ruta)
    pref = re.sub(r"_(audio_raw|audio_clean|audio_desde_"
        r"IQ|baseband[^.]*IQ)$", "", ruta.stem,
        flags=re.I)
    f = ruta.with_name(pref + "_pass.json")
    try:
        return json.loads(
            f.read_text(
              encoding="utf-8-sig")) if f.is_file() else {
          }
    except Exception:
        return {}
```

`re.sub` quita el sufijo del nombre para encontrar el prefijo común. La codificación `utf-8-sig` tolera la **marca de orden de bytes** que algunos programas de Windows escriben al principio.

La expresión final es un **condicional en línea**: `valor_si if condición else valor_no`.

**Código real** · `radiopases/audio.py`

```python
def _hora_iso(v):
    """Texto ISO -> UTC sin zona; None si no se
    entiende."""
    try:
        t = dt.datetime.fromisoformat(str(v).replace("Z",
              "+00:00"))
        return t.astimezone(dt.timezone.utc).replace(
            tzinfo=None) if t.tzinfo else t
    except (ValueError, OverflowError):
        return None


def _hora_ms(v):
    """Milisegundos desde 1970 (UTC) -> hora; None si
    no es un numero utilizable."""
    if isinstance(v, bool) or not isinstance(v,
        (int, float)):
        return None
    try:
        return dt.datetime(1970, 1,
            1) + dt.timedelta(milliseconds=v)
    except (ValueError, OverflowError):
        return None


def inicio_de_pase(p):
    """Hora UTC de inicio segun el pass.json. start_utc
    suele venir en segundos enteros: se afina con
    first_sample_utc o con summary.start_ms, pero
    solo si concuerdan con el (si no, se ignoran)."""
    if not isinstance(p, dict):
        return None
    s = p.get("summary") if isinstance(p.get("summary"),
        dict) else {}
    base = _hora_iso(s.get("start_utc")
        or p.get("start_utc"))
    primera = _hora_iso(p.get("first_sample_utc")
        or s.get("first_sample_utc"))
    if base is None:
        return primera
    for fina, margen_s in ((primera, 10.0),
        (_hora_ms(s.get("start_ms")), 1.0)):
        if fina is not None and abs(
            (fina - base).total_seconds()) <= margen_s:
            return fina
    return base
```

### Análisis: confiar, pero concordar

Aquí hay un patrón fino. La hora principal, `start_utc`, suele venir en **segundos enteros**. Otros dos campos pueden ser más precisos. Pero un campo preciso y equivocado es peor que uno grueso y correcto.

La regla es:

1. Si no hay hora base, usa la primera muestra.
2. Prueba la primera muestra: se acepta si difiere de la base 10 segundos o menos.
3. Prueba los milisegundos: se aceptan si difieren 1 segundo o menos.
4. Si ninguna concuerda, quédate con la base.

La precisión se acepta solo cuando la **verifica** un dato independiente más grueso.

`isinstance(v, bool)` aparece primero por una rareza de Python: `True` y `False` son subtipos de `int`. Sin esa línea, `True` contaría como «1 milisegundo».

**Experimento** · el campo preciso debe concordar

```python
from radiopases.audio import inicio_de_pase

base = "2026-01-01T12:00:00Z"
for nombre, fina in (
        ("concuerda", "2026-01-01T12:00:00.417Z"),
        ("disparatada", "2026-01-01T13:30:00Z")):
    p = {"start_utc": base,
         "first_sample_utc": fina}
    print(f"{nombre:12}", inicio_de_pase(p))
print(inicio_de_pase({}))
```

Salida:

```text
concuerda    2026-01-01 12:00:00.417000
disparatada  2026-01-01 12:00:00
None
```

## Escena 6: El tribunal de la hora

**Código real** · `radiopases/audio.py`

```python
def hora_inicio(ruta, perfil, manual_local=None,
    zona="local"):
    """(inicio_utc, fuente). Prioridad: hora manual,
    _pass.json (UTC), nombre del archivo (UTC si
    lleva Z/UTC; si no, local), metadato
    creation_time (UTC) menos la duracion."""
    off = float(perfil.get("utc_offset_h", 0))
    if manual_local:
        t, utc = hora_manual(manual_local, off, zona)
        return (t, f"hora indicada por ti "
            f"({'UTC' if utc else 'local'})")
    t = inicio_de_pase(datos_pase(ruta))
    if t:
        return (t, "pass.json del grabador (UTC, "
            "convertida a tu hora local)")
    r = leer_nombre(ruta)
    if r:
        t, utc = r
        return (t, "nombre del archivo (UTC, convertida "
            "a tu hora local)") if utc else (t
            - dt.timedelta(hours=off),
            "nombre del archivo (hora local)")
    md = metadatos(ruta)
    tag = ((md.get("format") or {}).get("tags")
        or {}).get("creation_time")
    if tag:
        try:
            fin = dt.datetime.fromisoformat(
                tag.replace("Z",
                  "+00:00")).replace(tzinfo=None)
            dur = float((md.get("format")
                  or {}).get("duration") or 0)
            return (fin - dt.timedelta(seconds=dur),
                "metadato creation_time menos la "
                "duracion (UTC)")
        except Exception:
            pass
    return None, "desconocida"
```

La función es una **cadena de responsabilidad**: cada fuente tiene su turno, y la primera que responde gana.

1. Lo escrito a mano por la persona.
2. El `_pass.json`.
3. El nombre del archivo.
4. El metadato `creation_time`, **menos la duración**. La función trata ese dato como la hora en que terminó el archivo. Es una suposición sobre cómo graba el equipo, y no todos los grabadores la cumplen.
5. Si nada sirve, `None` y la palabra «desconocida».

Además del dato, devuelve su **procedencia**. La aplicación la muestra. Es la Segunda Ley en acción: no solo la hora, sino cómo la sabe.

—¿Y si la persona escribe mal la hora? —preguntó NILO—. Manda sobre todo lo demás.

—En el capítulo 5 verás que el orquestador compara lo escrito con el nombre del archivo y avisa. Respetar la autoridad de alguien no obliga a callar una discrepancia.

> **Bitácora.** Guarda el dato junto con su origen. Un número sin procedencia no se puede auditar.

## Escena 7: Escuchar sin oídos

### Análisis de código: los cortes de memoria

Algunos operadores usan un radio portátil sin corrección automática de Doppler. Guardan varias frecuencias en memorias y saltan de una a otra durante el pase. En cada salto, el radio calla un instante.

**Código real** · `radiopases/audio.py`

```python
def cortes_memoria(x):
    """Silencios bruscos de 250-600 ms: el radio calla
    al cambiar de memoria (Doppler)."""
    env = np.sqrt(np.convolve(x * x, np.ones(240) / 240,
          "same"))
    q = env < np.median(env) * 0.06; ev = []; st = None
    for i in np.flatnonzero(
        np.diff(q.astype(np.int8)) != 0):
        if q[i + 1]:
            st = i + 1
        elif st is not None:
            d = (i - st) / FS
            if 0.25 <= d <= 0.6:
                ev.append(round(st / FS, 2))
            st = None
    return ev
```

La idea matemática es medir la **energía local**. El valor eficaz, o **RMS**, de una ventana de N muestras es:

```text
 RMS = raiz( (x1² + x2² + ... + xN²) / N )
```

La función calcula esa media móvil con una **convolución**: desliza una ventana de 240 muestras, es decir 5 ms, y promedia.

Luego:

1. `q` marca dónde la energía cae bajo el 6 % de la mediana.
2. `np.diff` detecta los cambios entre silencio y sonido.
3. Se mide cada silencio completo.
4. Solo cuentan los de 0,25 a 0,6 segundos.

La **mediana** como referencia es una elección robusta: un golpe fuerte la mueve poco, a diferencia del promedio.

Observa el recorrido: en lugar de revisar millones de muestras en un bucle de Python, se recorren **solo los cambios**. El trabajo pesado lo hace NumPy.

**Experimento** · un silencio que cuenta y dos que no

```python
import numpy as np
from radiopases.audio import cortes_memoria, FS

rng = np.random.default_rng(1)
x = rng.standard_normal(FS * 6) * 0.1

def callar(ini, dur):
    a = int(ini * FS)
    x[a:a + int(dur * FS)] = 0

callar(1.0, 0.40)   # como un cambio de memoria
callar(2.5, 0.10)   # demasiado corto
callar(4.0, 1.20)   # demasiado largo
print(cortes_memoria(x))
```

Salida:

```text
[np.float64(1.0)]
```

**Código real** · `radiopases/audio.py`

```python
def niveles(x):
    return {"duracion_s": round(len(x) / FS, 1),
        "pico_dbfs": round(
          float(20 * np.log10(np.abs(x).max() + 1e-12)),
          1),
        "rms_dbfs": round(
          float(20 * np.log10(np.sqrt((x * x).mean())
              + 1e-12)), 1),
        "recortadas": int((np.abs(x) > 0.999).sum())}
```

### La matemática de los decibelios

Un **decibelio** expresa una proporción en escala logarítmica. Para amplitudes:

```text
 dB = 20 * log10( amplitud / referencia )
```

En **dBFS** la referencia es el máximo digital, 1. Por eso el máximo vale 0 dBFS y todo lo demás es negativo. La mitad de la amplitud son unos −6 dB.

El pequeño `1e-12` evita calcular el logaritmo de cero. Las muestras con valor casi 1 en magnitud se cuentan como **recortadas**: señales de que el volumen saturó la grabación.

**Código real** · `radiopases/audio.py`

```python
def exportar_filtrado(entrada, salida, hp=250, lp=4500,
    ss=None, dur=None, ganancia_db=0, banda_f=None,
    banda_w=None, flac=False):
    """Audio mejorado con ffmpeg: filtro paso banda +
    normalizacion. banda_f/banda_w = filtro estrecho
    (CW)."""
    filtros = []
    if banda_f:
        filtros.append(f"bandpass=f={banda_f}:width_type"
            f"=h:w={banda_w or 60}")
    else:
        filtros += [f"highpass=f={hp}", f"lowpass=f={lp}"]
    if ganancia_db:
        filtros.append(f"volume={ganancia_db}dB")
    filtros.append("loudnorm=I=-14:TP=-1.5")
    cmd = [C.FFMPEG, "-y", "-loglevel", "error"]
    if ss is not None:
        cmd += ["-ss", str(max(0, ss))]
    if dur is not None:
        cmd += ["-t", str(dur)]
    cmd += ["-i", str(entrada), "-map", "0:a:0", "-af",
        ",".join(filtros)]
    if flac:
        cmd += ["-c:a", "flac"]
    cmd += [str(salida)]
    r = _run(cmd)
    if r.returncode:
        raise RuntimeError(
            r.stderr.decode(errors="replace")[-300:])
    return str(salida)


def a_flac(entrada, salida):
    r = _run([C.FFMPEG, "-y", "-loglevel", "error", "-i",
          str(entrada), "-map", "0:a:0", "-c:a", "flac",
          str(salida)])
    return not r.returncode
```

Esta función **construye una orden** de FFmpeg paso a paso. La lista `filtros` crece según los argumentos y luego se une con comas: es una **tubería** de filtros.

- Con `banda_f`, un filtro estrecho alrededor de una frecuencia.
- Sin él, un par pasa alto y pasa bajo.
- `loudnorm` iguala el volumen percibido.

Es audio para **escuchar**. Los análisis trabajan sobre las muestras originales. `a_flac` convierte a FLAC, que comprime sin pérdida, y devuelve si tuvo éxito.

## Escena 8: El cofre

El grabador SDR entrega un archivo ZIP, a veces partido en tres: datos, audio y banda base. Un ZIP es un cofre que alguien más cerró.

—¿Qué puede esconder un cofre? —preguntó Vantor.

—Un nombre interno con una ruta que se salga de la carpeta. O un archivo que al descomprimirse ocupe muchísimo.

### Análisis de código: la puerta de entrada

**Código real** · `radiopases/entrada.py`

```python
import datetime as dt, re, shutil, zipfile
from pathlib import Path
from . import audio, config as C

MAX_BYTES = 2 * 1024 ** 3
```

**Código real** · `radiopases/entrada.py`

```python
def ruta_entrada(nombre):
    r = (C.ENTRADA / nombre).resolve()
    if C.ENTRADA.resolve() not in r.parents:
        raise ValueError("Ruta de entrada no permitida")
    return r
```

La misma idea que `carpeta_captura`: resolver y comprobar. Aquí se exige que la carpeta de entrada sea uno de los **ancestros** del resultado.

**Código real** · `radiopases/entrada.py`

```python
# ZIP partido de SATCOM Tracker
PARTE = re.compile(
    r"^(.*?)_\d+_(datos|audio|baseband)(?: ?\(\d+\))?$",
    re.I)


def abrir_zip(ruta):
    """Extrae solo WAV y _pass.json (nombres planos,
    sin rutas internas) y devuelve el audio que se
    debe analizar."""
    ruta = Path(ruta); m = PARTE.match(ruta.stem)
    # varias partes de la misma captura: van a una sola
    # carpeta
    if m:
        base = m.group(1)
        partes = sorted(p
            for p in ruta.parent.glob("*.zip")
            if (q := PARTE.match(p.stem))
            and q.group(1) == base)
    else:
        base = ruta.stem; partes = [ruta]
    dest = ruta.with_name(base + "_zip")
    dest.mkdir(exist_ok=True)
    sacados = []
    for parte in partes:
        sacados += _extraer(parte, dest)
    wavs = sorted({p for p in sacados
          if p.suffix.lower() == ".wav"})
    for patron in ("_audio_raw", "_audio_clean", ""):
        for w in wavs:
            if patron in w.stem and not re.search(r"IQ$",
                w.stem, re.I):
                return w
    if wavs:
        return wavs[0]
    raise ValueError("No hay ningún WAV todavía. Si tu "
        "captura viene en varios ZIP (datos, audio, "
        "baseband), selecciónalos todos a la vez.")
```

El patrón `PARTE` reconoce nombres como `base_1_audio`, incluso con el ` (1)` que añaden los navegadores al repetir una descarga. Si el ZIP es una parte, se buscan sus hermanas.

El operador `:=`, la **expresión de asignación**, guarda el resultado de `PARTE.match` mientras lo usa en la condición.

Después se elige el audio por **preferencia**: primero el crudo, luego el limpio, al final cualquiera que no sea IQ. La cadena vacía está contenida en todo texto, así que el tercer patrón sirve de comodín. Dos bucles anidados convierten una lista de prioridades en código.

**Código real** · `radiopases/entrada.py`

```python
def _extraer(ruta, dest):
    sacados = []
    try:
        with zipfile.ZipFile(ruta) as z:
            utiles = [i for i in z.infolist()
                if not i.is_dir()
                and re.search(r"(\.wav|_pass\.json)$",
                  i.filename, re.I)]
            if sum(i.file_size
                for i in utiles) > MAX_BYTES:
                raise ValueError("El ZIP es demasiado "
                    "grande (más de 2 GB "
                    "descomprimido).")
            for i in utiles:
                nombre = re.sub(r"[^A-Za-z0-9._ -]", "_",
                    i.filename.replace("\\",
                      "/").split("/")[-1]).lstrip(". ")
                with z.open(i) as a, open(dest / nombre,
                    "wb") as b:
                    shutil.copyfileobj(a, b, 1 << 20)
                sacados.append(dest / nombre)
    except zipfile.BadZipFile:
        raise ValueError(f"El ZIP {ruta.name} está "
            f"dañado o incompleto (no se pudo abrir). "
            f"Vuelve a copiarlo desde el equipo que "
            f"grabó.")
    return sacados
```

Cuatro defensas:

1. **Lista blanca de extensiones:** solo WAV y `_pass.json`.
2. **Límite de tamaño** descomprimido, de 2 GB. Frena las llamadas bombas ZIP.
3. **Nombre plano:** se conserva solo lo que va tras la última barra.
4. **Limpieza de caracteres:** todo lo extraño pasa a `_`, y se quitan puntos y espacios iniciales.

No se usa `extractall`. Cada archivo se abre y se copia a un destino que el propio programa decidió. `copyfileobj` copia en bloques de 1 MB; `1 << 20` es 2 elevado a 20.

El error `BadZipFile` se **traduce** a un mensaje que dice qué hacer. Un buen error habla el idioma de quien lo lee.

—¿Dónde está el límite de ese límite? —preguntó Vantor.

NILO contó las llamadas.

—`_extraer` suma lo de **un** ZIP. Con varias partes, cada una tiene su propio tope. Y dos archivos que queden con el mismo nombre se pisan.

**Experimento** · un ZIP que intenta escapar

```python
import zipfile
from radiopases import config as C, entrada

z = C.ENTRADA / "pase.zip"
with zipfile.ZipFile(z, "w") as f:
    f.writestr("../../fuera_audio_raw.wav", "a")
    f.writestr("x/IQ_baseband_IQ.wav", "b")
    f.writestr("virus.exe", "c")

elegido = entrada.abrir_zip(z)
print("audio elegido:", elegido.name)
for p in sorted(elegido.parent.iterdir()):
    print("extraido:", p.name)
```

Salida:

```text
audio elegido: fuera_audio_raw.wav
extraido: fuera_audio_raw.wav
extraido: IQ_baseband_IQ.wav
```

El intento de subir dos carpetas quedó convertido en un nombre plano dentro de su caja. El ejecutable ni siquiera se extrajo.

### La compañera: la banda base

**Código real** · `radiopases/entrada.py`

```python
def iq_de(ruta):
    """IQ que acompaña al audio: el propio archivo si
    es IQ, o el _baseband_..._IQ.wav del mismo
    prefijo."""
    ruta = Path(ruta)
    if re.search(r"IQ$", ruta.stem, re.I):
        return ruta
    pref = re.sub(r"_(audio_raw|audio_clean)$", "",
        ruta.stem, flags=re.I)
    c = sorted(p for p in ruta.parent.glob("*.wav")
        if p.stem.startswith(pref + "_")
        and re.search(r"IQ$", p.stem, re.I))
    return c[0] if c else None
```

Una grabación **IQ** guarda la señal de radio antes de convertirla en audio. Son dos componentes por muestra. Los capítulos 10 a 13 dependen de ella. La función la encuentra por el prefijo común del nombre.

### La primera impresión

**Código real** · `radiopases/entrada.py`

```python
def inspeccionar(nombre):
    """Lo que la app reconoce al cargar: archivo a
    analizar, hora (UTC y local), satelite y
    frecuencia."""
    p = ruta_entrada(nombre)
    if p.suffix.lower() == ".zip":
        p = abrir_zip(p)
    off = float(C.cargar_perfil().get("utc_offset_h", 0))
    utc, fuente = audio.hora_inicio(p,
        {"utc_offset_h": off})
    info = {"archivo": p.resolve().relative_to(
          C.ENTRADA.resolve()).as_posix(),
        "iq": bool(iq_de(p)), "fuente_hora": fuente}
    if utc:
        info["inicio_utc"] = utc.isoformat(sep=" ",
            timespec="seconds")
        info["inicio_local"] = (utc
            + dt.timedelta(hours=off)).isoformat(sep=" ",
            timespec="seconds")
        info["utc_offset_h"] = off
        info["venia_en_utc"] = "UTC" in fuente
    pj = audio.datos_pase(p)
    s = pj.get("satellite") or {}
    if s.get("norad"):
        info.update({"norad": int(s["norad"]),
              "satelite": str(s.get("id") or s.get("name")
                or ""),
              "freq_mhz": pj.get("frequency_mhz")})
    elif "KOSTKA" in p.name.upper():
        info.update({"norad": 69935, "satelite": "KOSTKA",
              "freq_mhz": 436.87})
    return info
```

Cuando cargas un archivo, la aplicación intenta rellenar el formulario por ti. La función junta lo aprendido hoy: ruta segura, ZIP, hora y `_pass.json`.

El satélite se toma del `_pass.json`. Si no está y el nombre contiene «KOSTKA», usa un valor conocido: su número de catálogo y su frecuencia. Es una **regla especial** escrita en el código; práctica, y también una deuda si hubiera que añadir muchas.

`as_posix` entrega la ruta con barras normales, que viajan mejor hacia el navegador.

## Bitácora del capítulo

- Todo audio entra como un canal a 48 000 muestras por segundo.
- Las órdenes externas se pasan como lista.
- Una expresión regular valida la forma; construir la fecha valida el sentido.
- El tiempo se guarda en UTC y se convierte en los bordes.
- Las fuentes de un dato tienen un orden de autoridad.
- Un dato preciso debe concordar con uno independiente.
- La mediana resiste los valores extremos.
- Los decibelios son proporciones en escala logarítmica.
- De un ZIP ajeno no se confía ni en los nombres.

### Cuaderno de deudas

7. El límite de 2 GB se aplica por cada parte del ZIP, no a la suma. **Observado en el código.**
8. Al extraer, dos archivos que queden con el mismo nombre plano se sobrescriben. **Observado en el código.**

### Ejercicios del aprendiz

1. ¿Qué amplitud corresponde a −20 dBFS?
2. ¿Por qué `hora_inicio` devuelve dos cosas?

La primera se despeja de la fórmula: la amplitud es 10 elevado a −20/20, es decir 0,1. La segunda, porque quien revise el resultado necesita saber cuánto creer en la hora.

## Epílogo del capítulo

—Ya tengo el sonido y el instante —dijo NILO—. Ahora puedo buscar el mensaje.

—Todavía no. ¿Estaba el satélite sobre el horizonte en ese instante?

—No lo sé.

—Entonces cualquier cosa que encuentres podría ser de otro. O de nadie.

Vantor apagó las luces. En el techo de la sala se encendió un mapa de estrellas, y entre ellas, un punto que se movía.

—Primero, el cielo.

# Capítulo 4: El mapa del cielo

## Escena 1: El satélite que no estaba

La alerta llegó como una celebración. Alguien había encontrado una señal intermitente en una grabación y la atribuía a un satélite concreto.

—Tono limpio, rítmico —dijo NILO—. Parece una baliza.

—¿Dónde estaba el satélite cuando sonó?

NILO calculó. La respuesta tuvo signo negativo: veinte grados **bajo** el horizonte. Entre el satélite y la antena estaba el planeta.

—Entonces el tono existe —dijo Vantor—, pero su autor no es ese. La geometría no demuestra que hayas recibido algo. Sí puede demostrar que **no** lo recibiste de quien creías.

Este caso es inventado, pero la regla no: en RadioPases, si el satélite estuvo bajo el horizonte, ese es el veredicto, por encima de cualquier hallazgo.

## Escena 2: ¿De dónde sale el cielo?

Para saber dónde está un satélite hacen falta tres cosas: su **órbita**, la **hora** y el **lugar** del observador.

La órbita y los datos de los satélites vienen de **SatNOGS DB**, un catálogo público y colaborativo.

**Código real** · `radiopases/sat.py`

```python
import datetime as dt, json, math, time, urllib.request
import ephem
from . import config as C

_cache = {}
URL = {"satellites.json":
    "https://db.satnogs.org/api/satellites/?format=json",
    "transmitters.json": "https://db.satnogs.org/api/tran"
    "smitters/?format=json",
    "tle.json":
    "https://db.satnogs.org/api/tle/?format=json"}
```

`ephem`, o PyEphem, es la biblioteca astronómica. `_cache` es un diccionario vacío que vivirá mientras viva el programa.

### Concepto clave: caché en dos niveles

**Código real** · `radiopases/sat.py`

```python
def _leer(nombre, forzar=False):
    p = C.REFS / nombre
    viejo = (not p.exists()
        or time.time() - p.stat().st_mtime > 3 * 86400)
    if forzar or viejo:
        try:
            p.write_bytes(urllib.request.urlopen(
                  URL[nombre], timeout=120).read())
            _cache.pop(nombre, None)
            _cache.pop("_tle", None)
        except Exception:
            if not p.exists():
                raise RuntimeError(f"No hay datos de "
                    f"SatNOGS y no hay conexion "
                    f"({nombre}).")
    if nombre not in _cache:
        _cache[nombre] = json.loads(
            p.read_text(encoding="utf-8"))
    return _cache[nombre]


def actualizar():
    for n in URL:
        _leer(n, True)
    return True
```

1. **Disco:** el archivo se vuelve a descargar si no existe, si tiene más de 3 días o si se pide forzar.
2. **Memoria:** el JSON ya interpretado se guarda en `_cache`.

Si la descarga falla pero hay un archivo viejo, se usa el viejo. Solo hay error cuando no hay nada. Es **degradación elegante**: mejor un servicio con datos antiguos que ninguno. El precio es que el fallo de red pasa en silencio. Por eso más abajo la aplicación muestra la **edad** de los datos orbitales.

`3 * 86400` son tres días en segundos. Escribir la cuenta explica el número mejor que `259200`.

**Código real** · `radiopases/sat.py`

```python
def base():
    sats = _leer("satellites.json")
    txs = _leer("transmitters.json")
    tles = _leer("tle.json")
    if "_tle" not in _cache:
        d = {}
        for t in tles:
            n = t.get("norad_cat_id")
            if n:
                d[int(n)] = (t["tle0"][2:]
                    if t["tle0"].startswith("0 ")
                    else t["tle0"], t["tle1"], t["tle2"])
        _cache["_tle"] = d
    return sats, txs, _cache["_tle"]


def norads_de(s):
    return [int(n) for n in (s.get("norad_follow_id"),
          s.get("norad_cat_id")) if n]


def tle_de(s, tles):
    for n in norads_de(s):
        if n in tles:
            return tles[n]
    return None
```

`base` construye una sola vez un **índice**: un diccionario del número de catálogo a sus datos orbitales. Buscar en un diccionario cuesta tiempo casi constante; recorrer una lista cuesta tiempo proporcional a su tamaño. En notación de complejidad, `O(1)` frente a `O(n)`.

El **número NORAD** es la matrícula de un objeto en el catálogo. Un satélite puede tener dos en la base: el que SatNOGS sigue y el oficial. `norads_de` devuelve ambos, en orden de preferencia.

## Escena 3: Dos líneas que describen una órbita

### Concepto clave: el TLE

Un **TLE** son dos líneas de 69 caracteres con los **elementos orbitales** de un satélite en un momento dado, llamado **época**. Con ellos, un modelo estándar llamado **SGP4** predice la posición en otros instantes.

La precisión empeora al alejarse de la época. La atmósfera frena a los satélites bajos de forma difícil de prever.

Es un formato de **ancho fijo**: cada dato vive en columnas concretas. Por eso el código usa rebanadas.

**Código real** · `radiopases/sat.py`

```python
def epoca_tle(tle):
    """fecha UTC de los elementos orbitales (columnas
    19-32 de la linea 1)"""
    yy = int(tle[1][18:20]); dia = float(tle[1][20:32])
    return dt.datetime(2000 + yy if yy < 57
        else 1900 + yy, 1, 1) + dt.timedelta(days=dia - 1)
```

Las columnas de la época guardan el año con dos cifras y el **día del año con decimales**. La regla convierte los valores menores que 57 en años 2000 y los demás en 1900: en 1957 empezó la era de los satélites.

El día 1.0 es el 1 de enero a medianoche. De ahí el `dia - 1`.

**Código real** · `radiopases/sat.py`

```python
def tle_valido(tle, norads):
    """formato, suma de control, numero NORAD y que se
    pueda calcular: el TLE de un pass.json viene de
    un archivo externo"""
    try:
        for k, linea in enumerate(tle[1:], 1):
            suma = sum(int(c) if c in "0123456789"
                else (1 if c == "-" else 0)
                for c in linea[:68]) % 10
            if (len(linea) != 69 or not linea.isascii()
                or not linea.startswith(f"{k} ")
                or int(linea[2:7]) not in norads
                or linea[68] != str(suma)):
                return False
        s = ephem.readtle(*tle); s.compute(epoca_tle(tle))
        return 100e3 < s.elevation < 60000e3
    except Exception:
        return False
```

### La matemática de la suma de control

El último carácter de cada línea es un dígito de control:

1. Cada dígito suma su valor.
2. Cada signo menos suma 1.
3. Todo lo demás suma 0.
4. Se toma el resto de dividir entre 10.

Esto detecta errores de copia en un dígito, pero no todos: intercambiar dos dígitos deja la suma igual. Es un control de **integridad**, no una firma contra falsificaciones.

Por eso hay más pruebas: longitud exacta, texto ASCII, número de línea, que el satélite sea el esperado, y que la altura calculada en la época esté entre 100 km y 60 000 km. Cada capa atrapa lo que la anterior dejó pasar.

El comentario del código explica el motivo: el TLE de un `_pass.json` viene de un archivo externo.

**Experimento** · la suma de control de un TLE inventado

```python
def control(linea):
    return sum(
        int(c) if c.isdigit() else (c == "-")
        for c in linea[:68]) % 10

L = ("1 99999U 26001A   26001.50000000"
     "  .00001000  00000-0  10000-3 0  999")
print(len(L), "->", control(L))

girado = L.replace("26001A", "26010A")
print("dos cifras cambiadas:", control(girado))
cambiado = L.replace("26001A", "26002A")
print("una cifra cambiada:  ", control(cambiado))
```

Salida:

```text
68 -> 3
dos cifras cambiadas: 3
una cifra cambiada:   4
```

El TLE del experimento es **inventado**. Observa que las dos cifras intercambiadas no cambian el resultado.

## Escena 4: Dos órbitas para un mismo satélite

**Código real** · `radiopases/sat.py`

```python
def tle_de_pase(pj, norads):
    """TLE que SATCOM Tracker guarda en el pass.json,
    si es de este satelite y es valido; si no, None"""
    t = pj.get("tle") if isinstance(pj, dict) else None
    if not isinstance(t,
        dict) or not all(isinstance(t.get(k),
          str) for k in ("line1", "line2")):
        return None
    tle = (str(t.get("name") or "SAT")[:24],
        t["line1"].rstrip(), t["line2"].rstrip())
    return tle if tle_valido(tle, norads) else None


def elegir_tle(tle_ref, pj, norads, utc0):
    """(tle, datos): entre las referencias de la app y
    el pass.json usa el de fecha mas cercana a la
    grabacion"""
    opciones = [(t, f) for t,
        f in ((tle_ref, "referencias de la app"),
          (tle_de_pase(pj, norads),
            "pass.json de la grabación")) if t]
    if not opciones:
        return None, None
    tle, fuente = min(opciones,
        key=lambda o: abs(
          (utc0 - epoca_tle(o[0])).total_seconds()))
    ep = epoca_tle(tle)
    return tle, {"fuente": fuente,
        "epoca_utc": ep.isoformat(timespec="seconds"),
        "edad_dias": round((utc0 - ep).total_seconds()
          / 86400, 1)}
```

Puede haber dos TLE disponibles: el del catálogo de la app y el que el grabador guardó el día del pase.

—¿Cuál prefieres? —preguntó Vantor.

—El del catálogo. Se actualiza solo.

—¿Y si analizas hoy una grabación de hace un mes?

—El catálogo tendrá elementos de hoy, lejos del pase. El del grabador es de aquella fecha.

—Entonces la pregunta no es cuál es más nuevo, sino cuál está **más cerca** del instante que estudias.

`min` con el argumento `key` expresa exactamente eso. La **clave** es la distancia en segundos entre la grabación y la época, sin signo.

Esta regla nació de una medición. En las notas del proyecto, la comparación con la posición que un satélite transmitía por sí mismo pasó de diferir más de 20 km a menos de 1 km al elegir el TLE de fecha más cercana. Son los datos de esos pases, no una garantía general.

La función devuelve también la fuente, la época y la **edad en días**. Segunda Ley.

## Escena 5: Encontrar un satélite

**Código real** · `radiopases/sat.py`

```python
def buscar_satelite(norad):
    sats, txs, tles = base()
    s = next((s for s in sats if norad in norads_de(s)),
        None)
    if not s:
        raise ValueError(
            f"NORAD {norad} no esta en SatNOGS")
    return s, [t for t in txs
        if t["sat_id"] == s["sat_id"]
        and t.get("downlink_low")], tle_de(s, tles)
```

`next` sobre una expresión generadora devuelve el primer elemento que cumple, o el segundo argumento, aquí `None`. Es una **búsqueda lineal** que se detiene en cuanto acierta.

**Código real** · `radiopases/sat.py`

```python
def buscar(q, limite=25):
    """Busca por nombre o NORAD. Devuelve satelites con
    transmisores y TLE (frecuencias en MHz)."""
    sats, txs, tles = base()
    q = (q or "").strip().lower()
    por_sat = {}
    for t in txs:
        if t.get("downlink_low") and t.get("alive", True):
            por_sat.setdefault(t["sat_id"], []).append(t)
    out = []
    for s in sats:
        if s.get("status") in ("re-entered", "future"):
            continue
        if q and q not in s[
            "name"].lower() and q not in " ".join(map(str,
              norads_de(s))):
            continue
        if s["sat_id"] not in por_sat or not tle_de(s,
            tles):
            continue
        out.append({"nombre": s["name"],
              "norad": norads_de(s)[0],
              "estado": s.get("status"),
              "tx": [{"mhz": round(t["downlink_low"]
                    / 1e6, 4), "modo": t.get("mode"),
                  "baud": t.get("baud"),
                  "desc": t.get("description")}
                for t in sorted(por_sat[s["sat_id"]],
                  key=lambda t: t["downlink_low"])][:14]})
    out.sort(key=lambda r: (r["nombre"].lower() != q,
          r["nombre"].lower()))
    return out[:limite]
```

La búsqueda de la interfaz primero **agrupa** los transmisores por satélite con `setdefault`: si la clave no existe, crea una lista; en todo caso la devuelve.

Si agrupar no se hiciera antes, por cada satélite habría que recorrer todos los transmisores. Con *s* satélites y *t* transmisores serían del orden de `s × t` pasos. Agrupando, cerca de `s + t`.

La línea de orden usa una **tupla como clave**. Primero compara si el nombre **no** es igual a lo buscado: `False` va antes que `True`, así que la coincidencia exacta sube. Después, orden alfabético.

## Escena 6: Mirar el cielo desde un punto

**Código real** · `radiopases/sat.py`

```python
def observador(perfil):
    lat, lon = C.grid_a_latlon(perfil["grid"])
    o = ephem.Observer()
    o.lat, o.lon, o.elevation = str(lat), str(lon), float(
        perfil.get("altitud_m", 0))
    o.pressure = 0
    return o, lat, lon
```

El observador de `ephem` recibe latitud y longitud como **texto**. Es una peculiaridad de la biblioteca: un texto se interpreta como grados y un número como radianes.

`pressure = 0` desactiva la corrección por **refracción** de la atmósfera, que cerca del horizonte desplaza la altura aparente.

El lugar sale del locator: del centro de su celda. Si el locator tiene 4 caracteres, la celda es grande y la posición supuesta puede estar a muchos kilómetros de la real.

## Escena 7: La tabla del pase

**Código real** · `radiopases/sat.py`

```python
def tabla_orbita(tle, utc0, dur, f_sat_hz, f_sint_hz,
    perfil, paso_s=30):
    o, _, _ = observador(perfil)
    s = ephem.readtle(*tle)
    filas = []
    mejor = (-99, 0)
    for k in list(range(0, int(dur), paso_s)) + [dur]:
        o.date = utc0 + dt.timedelta(seconds=float(k))
        s.compute(o)
        el = math.degrees(s.alt)
        dop = -s.range_velocity / 299792458 * f_sat_hz
        filas.append({"t": round(k, 1),
              "elev": round(el, 1),
              "az": round(math.degrees(s.az)),
              "dist_km": round(s.range / 1e3),
              "doppler_khz": round(dop / 1e3, 2),
              "desfase_khz": round((f_sat_hz + dop
                  - f_sint_hz) / 1e3, 1)})
        if el > mejor[0]:
            mejor = (el, k)
    o.date = utc0 - dt.timedelta(minutes=30)
    try:
        p = o.next_pass(s)
        paso = {"aos": ephem.Date(p[0]).datetime(),
            "tca": ephem.Date(p[2]).datetime(),
            "los": ephem.Date(p[4]).datetime(),
            "max_el": math.degrees(p[3])}
    except Exception:
        paso = None
    return filas, mejor, paso
```

Esta función muestrea el pase cada 30 segundos y añade el instante final. La expresión `list(range(...)) + [dur]` garantiza que el último punto no se pierda.

Para cada instante guarda:

- **Elevación:** ángulo sobre el horizonte. Negativa significa invisible.
- **Azimut:** dirección de brújula.
- **Distancia** en kilómetros.
- **Doppler** y **desfase** respecto a la sintonía.

`math.degrees` convierte radianes a grados. `mejor = (-99, 0)` guarda el máximo visto: un **acumulador**.

Con `next_pass`, busca el pase empezando 30 minutos antes. **AOS** es la aparición, **TCA** el máximo acercamiento (aquí, el instante de máxima elevación que da la biblioteca) y **LOS** la desaparición.

### La matemática del Doppler

Cuando una fuente se acerca, las ondas llegan más juntas: la frecuencia recibida sube. Cuando se aleja, baja. A velocidades mucho menores que la de la luz:

```text
 desplazamiento = - v_radial / c * f
```

- `v_radial` es la velocidad con que **cambia la distancia**. Positiva al alejarse.
- `c` es la velocidad de la luz: 299 792 458 m/s.
- `f` es la frecuencia transmitida.

El signo menos hace que alejarse reste.

Fíjate en lo que importa: no la velocidad total del satélite, sino la parte que apunta hacia ti o se aleja. En el máximo acercamiento, esa parte es cero.

**Experimento** · el Doppler en dos bandas

```python
C_LUZ = 299_792_458
for mhz in (145.8, 436.5):
    for v in (-7000, -3500, 0, 7000):
        d = -v / C_LUZ * mhz * 1e6
        print(f"{mhz:6} MHz  v={v:+6} m/s"
              f"  {d / 1000:+6.2f} kHz")
```

Salida:

```text
 145.8 MHz  v= -7000 m/s   +3.40 kHz
 145.8 MHz  v= -3500 m/s   +1.70 kHz
 145.8 MHz  v=    +0 m/s   +0.00 kHz
 145.8 MHz  v= +7000 m/s   -3.40 kHz
 436.5 MHz  v= -7000 m/s  +10.19 kHz
 436.5 MHz  v= -3500 m/s   +5.10 kHz
 436.5 MHz  v=    +0 m/s   +0.00 kHz
 436.5 MHz  v= +7000 m/s  -10.19 kHz
```

El desplazamiento es **proporcional** a la frecuencia. En la banda de 436 MHz es unas tres veces mayor que en la de 145 MHz. Por eso un radio sin corrección sufre mucho más en la banda alta.

El **desfase** de la tabla suma dos cosas:

```text
 desfase = (f_satelite + doppler) - f_sintonia
```

**Código real** · `radiopases/sat.py`

```python
def en_instante(tle, utc, perfil):
    """(elevacion, distancia_km, azimut) del satelite
    en un instante UTC."""
    o, _, _ = observador(perfil)
    s = ephem.readtle(*tle)
    o.date = utc
    s.compute(o)
    return math.degrees(
        s.alt), s.range / 1e3, math.degrees(s.az)
```

La versión puntual: dónde estaba en **un** instante. El resto del programa la usa para anotar la elevación de cada hallazgo.

## Escena 8: Otros sospechosos

—El satélite que buscabas no estaba —dijo Vantor—. ¿Quién más podría haber sido?

**Código real** · `radiopases/sat.py`

```python
def vecinos(sat, f_sint_hz, utc0, dur, perfil,
    ancho_hz=30e3):
    """Otros satelites que transmiten cerca de la
    sintonia y estaban visibles durante la
    grabacion."""
    sats, txs, tles = base()
    o, _, _ = observador(perfil)
    out = []
    for t in txs:
        f0 = t.get("downlink_low") or 0
        if abs(f0 - f_sint_hz) > ancho_hz or t[
            "sat_id"] == sat["sat_id"]:
            continue
        so = next((q for q in sats
              if q["sat_id"] == t["sat_id"]), None)
        if not so or so.get("status") in ("re-entered",
            "dead", "future"):
            continue
        tl = tle_de(so, tles)
        if not tl:
            continue
        e = ephem.readtle(*tl); m = (-99, 0, 0)
        try:
            for k in range(0, int(dur), 15):
                o.date = utc0 + dt.timedelta(
                    seconds=float(k))
                e.compute(o)
                el = math.degrees(e.alt)
                if el > m[0]:
                    m = (el, k,
                        f0 - e.range_velocity / 299792458
                        * f0 - f_sint_hz)
        except ValueError:
            continue
        if m[0] > 0:
            out.append({"nombre": so["name"],
                  "norad": norads_de(so)[0],
                  "mhz": round(f0 / 1e6, 4),
                  "modo": t.get("mode"),
                  "baud": t.get("baud"),
                  "elev_max": round(m[0], 1),
                  "desfase_khz": round(m[2] / 1e3, 1),
                  "_tx": t})
    out.sort(key=lambda r: -r["elev_max"])
    return out
```

La función recorre los transmisores y se queda con los que:

1. Emiten a menos de 30 kHz de la sintonía.
2. No pertenecen al satélite estudiado.
3. Siguen en servicio.
4. Subieron sobre el horizonte durante la grabación.

Los filtros baratos van **primero**. Comparar dos frecuencias cuesta casi nada; calcular una órbita cada 15 segundos cuesta mucho más. Ordenar filtros de barato a caro es una optimización sin riesgo.

La lista de vecinos no acusa a nadie. Presenta **candidatos**.

## Escena 9: El futuro

**Código real** · `radiopases/sat.py`

```python
def proximos_pases(norads, horas, perfil, min_elev=10.0):
    o, _, _ = observador(perfil)
    ahora = dt.datetime.utcnow()
    res = []
    for n in norads:
        try:
            s, tx, tle = buscar_satelite(int(n))
        except Exception:
            continue
        if not tle:
            continue
        e = ephem.readtle(*tle)
        o.date = ahora
        fin = ahora + dt.timedelta(hours=horas)
        try:
            while True:
                p = o.next_pass(e)
                if p[0] is None or ephem.Date(
                    p[0]).datetime() > fin:
                    break
                if math.degrees(p[3]) >= min_elev:
                    res.append({"nombre": s["name"],
                          "norad": int(n),
                          "aos": ephem.Date(
                            p[0]).datetime().isoformat(),
                          "tca": ephem.Date(
                            p[2]).datetime().isoformat(),
                          "los": ephem.Date(
                            p[4]).datetime().isoformat(),
                          "elev_max": round(
                            math.degrees(p[3]), 1),
                          "az_aos": round(
                            math.degrees(p[1])),
                          "az_los": round(
                            math.degrees(p[5]))})
                o.date = p[4] + ephem.minute
        except Exception:
            continue
    res.sort(key=lambda r: r["aos"])
    return res
```

Para planear escuchas, la función pregunta repetidamente por el siguiente pase y avanza el reloj un minuto después de cada uno. El `while True` termina con dos `break`: no hay más pases o el siguiente cae fuera del plazo.

`ephem.minute` es la duración de un minuto en las unidades de la biblioteca. Si un satélite provoca un error de cálculo, se salta y se sigue con los demás. Un favorito defectuoso no debe dejar sin pronóstico a los otros.

`utcnow` devuelve la hora universal sin zona. En Python 3.12 está marcada como obsoleta. Funciona, y la alternativa recomendada es `datetime.now(timezone.utc)`, que devuelve un objeto **con** zona; cambiarlo exigiría revisar las comparaciones con fechas sin zona.

## Bitácora del capítulo

- La geometría puede descartar un origen, nunca confirmarlo sola.
- Una caché en disco y otra en memoria evitan repetir trabajo.
- Si falla la red, un dato viejo vale más que ninguno, si se muestra su edad.
- Un diccionario convierte búsquedas largas en inmediatas.
- Un TLE tiene fecha, y su precisión se degrada al alejarse de ella.
- Una suma de control detecta errores, no todos.
- El mejor TLE es el más cercano al instante estudiado.
- El Doppler es proporcional a la frecuencia y a la velocidad radial.
- Filtra lo barato antes que lo caro.

### Ejercicios del aprendiz

1. ¿Qué Doppler hay a 436,5 MHz con una velocidad radial de +1000 m/s?
2. ¿Por qué `tle_de_pase` comprueba `isinstance` antes de usar los campos?

Primera: unos −1,46 kHz. Segunda: el contenido viene de un archivo externo, y nada garantiza que `tle` sea un diccionario con dos textos. Preguntar el tipo evita un error confuso más adelante.

## Epílogo del capítulo

—Ahora sé dónde estaba, a qué distancia y cómo cambió su frecuencia —dijo NILO—. Ya puedo buscar señales.

—Puedes buscar SSTV, morse, melodías, tramas digitales y telemetría de varios satélites. ¿En qué orden? ¿Todas, siempre? ¿Y quién decide qué se afirma al final?

En la pared se iluminó el archivo más conectado de la aplicación: `analyze.py`.

—Mañana conocerás al juez.

# Capítulo 5: El juez y sus veredictos

## Escena 1: Muchos testigos, una sentencia

La sala se llenó de voces. NILO había lanzado todos los buscadores sobre una grabación. El de imágenes no halló nada. El de morse propuso un tono. El de melodías, silencio. Un decodificador digital entregó unos bytes.

—Cuatro informes —dijo Vantor—. La persona que subió el archivo pregunta una sola cosa: ¿recibí el satélite? ¿Qué respondes?

—Le muestro los cuatro.

—Eso es trasladarle tu trabajo. Necesitas un juez: alguien que decida **a quién llamar**, **en qué orden** y **qué frase** se puede sostener.

Ese juez es `analyze.py`. No contiene los algoritmos. Los **orquesta**.

### Concepto clave: el orquestador

Un orquestador coordina piezas que no se conocen entre sí. El buscador de imágenes no sabe que existe el de morse. Solo el director los conoce a todos.

**Código real** · `radiopases/analyze.py`

```python
import csv, datetime as dt, json, re, shutil, subprocess
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import spectrogram
from . import (audio, config as C, cw, cwglide, digital,
    entrada, funcube, kostka, kostka_pase, informe,
    melodia, sat, sstv, tmicrosat, fm_ventanas)

FS = audio.FS
```

La lista de importaciones es el **mapa de dependencias** del programa: casi todos los módulos aparecen aquí. `matplotlib.use("Agg")` elige un motor de dibujo **sin ventana**, apropiado para un servidor que solo guarda imágenes. Debe llamarse antes de importar `pyplot`.

**Código real** · `radiopases/analyze.py`

```python
def _rel(p):
    return str(Path(p).resolve().relative_to(
          C.DATOS.resolve())).replace("\\", "/")
```

Guardar rutas **relativas** a la carpeta de datos permite mover esa carpeta sin romper los resultados. De paso, evita escribir en ellos la ruta completa del equipo.

## Escena 2: La función grande

`analizar` es la función más larga del módulo. La leeremos por actos, pero antes mira su firma.

**Código real** · `radiopases/analyze.py`

```python
def analizar(ruta_audio, norad, freq_mhz, nombre=None,
    inicio_local=None, cw_freq=None, digital_on=False,
    log=print, progreso=lambda p, m="": None,
    inicio_zona="local"):
    perfil = C.cargar_perfil()
    ruta_audio = Path(ruta_audio)
    progreso(0.02, "Hora de inicio")
```

### Concepto clave: funciones como argumentos

`log=print` significa: «para escribir mensajes usa la función que te den; si no te dan ninguna, `print`». En Python las funciones son **valores**.

`progreso=lambda p, m="": None` es una función anónima que no hace nada. Es el patrón **objeto nulo**: el código puede llamar a `progreso` siempre, sin preguntar antes si existe.

Gracias a esto, el mismo orquestador sirve para una consola, para el servidor web o para una prueba. A esta técnica se la llama **inyección de dependencias**.

**Experimento** · quien escucha lo decide quien llama

```python
def analizar(log=print,
             progreso=lambda p, m="": None):
    progreso(0.5, "mitad")
    log("terminado")

analizar()
print("--- con un oyente:")
mensajes = []
analizar(log=mensajes.append,
         progreso=lambda p, m="": print(p, m))
print(mensajes)
```

Salida:

```text
terminado
--- con un oyente:
0.5 mitad
['terminado']
```

## Escena 3: Primer acto, saber de qué se habla

**Código real** · `radiopases/analyze.py`

```python
utc0, fuente = audio.hora_inicio(ruta_audio, perfil,
    inicio_local, inicio_zona)
if utc0 is None:
    raise ValueError("No pude saber la hora de "
        "inicio. Indica la hora local de inicio "
        "(AAAA-MM-DD HH:MM:SS) en el formulario.")
loc0 = utc0 + dt.timedelta(
    hours=float(perfil["utc_offset_h"]))
log(f"Inicio {loc0:%Y-%m-%d %H:%M:%S} local = "
    f"{utc0:%H:%M:%S} UTC ({fuente})")
aviso_hora = ""
# la hora escrita a mano manda, pero avisamos si el
# nombre del archivo dice otra cosa
if inicio_local:
    nom = audio.hora_en_nombre(ruta_audio.name,
        float(perfil["utc_offset_h"]))
    if nom:
        dif = (loc0 - nom).total_seconds()
        if abs(dif) > 90:
            aviso_hora = (f"El nombre del archivo "
                f"indica inicio {nom:%H:%M:%S} "
                f"local y escribiste "
                f"{loc0:%H:%M:%S} ({dif / 60:+.1f} "
                f"min). " "Elevación, Doppler y "
                "ventana de sintonía se calcularon "
                "con la hora que escribiste: si la "
                "grabación empezó a la del "
                "archivo, déjala en blanco.")
            log("AVISO: " + aviso_hora)
```

Sin hora no hay análisis: se lanza un error que **explica qué hacer**. Es una **precondición**. Es mejor detenerse que calcular un cielo inventado.

El aviso cumple lo prometido en el capítulo 3. La hora escrita a mano manda. Pero si difiere más de 90 segundos de la del nombre del archivo, se dice, y se explica qué consecuencias tiene.

**Código real** · `radiopases/analyze.py`

```python
s, txs, tle_ref = sat.buscar_satelite(int(norad))
tle, tle_info = sat.elegir_tle(tle_ref,
    audio.datos_pase(ruta_audio),
    {int(norad), *sat.norads_de(s)}, utc0)
if not tle:
    raise ValueError(f"No hay TLE para {s['name']}. "
        f"Usa 'Actualizar datos de SatNOGS'.")
dist = abs(tle_info["edad_dias"])
log(f"TLE: {tle_info['fuente']}, fecha "
    f"{tle_info['epoca_utc'][:16]} UTC ({dist:.1f} "
    f"días de la grabación)" + (". AVISO: están "
      "lejos de la fecha; elevación, Doppler y "
      "comparación GPS pueden tener error."
      if dist > 3 else ""))
nombre = nombre or s["name"]
seguro = re.sub(r"[^A-Za-z0-9._-]+", "-", nombre)
f_sint = float(freq_mhz) * 1e6
tx_ref = min(txs, key=lambda t: abs(t["downlink_low"]
      - f_sint)) if txs else None
f_sat = tx_ref["downlink_low"] if tx_ref else f_sint
carpeta = (C.CAPTURAS
    / f"{loc0:%Y-%m-%d_%H%M}_{seguro}")
(carpeta / "audio").mkdir(parents=True, exist_ok=True)
res_dir = carpeta / "resultados"
res_dir.mkdir(exist_ok=True)
destino = carpeta / "audio" / ruta_audio.name
if ruta_audio.resolve() != destino.resolve():
    shutil.copy2(ruta_audio, destino)
```

Aquí se reúne la ficha del caso:

- El satélite, sus transmisores y el TLE más cercano. Si sus elementos están a más de 3 días, se registra una advertencia.
- Un nombre **seguro** para archivos: lo que no sea letra, número, punto, guion o subrayado se convierte en guion.
- El transmisor de referencia: el de frecuencia más próxima a la sintonía, otra vez con `min` y `key`.
- Una **carpeta por captura**, con fecha, hora y satélite.

La grabación se **copia** a la captura. El original no se modifica nunca. Con el nombre basado en minutos, dos análisis del mismo satélite que empiecen en el mismo minuto comparten carpeta. Al reanalizar eso es lo deseado.

## Escena 4: Segundo acto, elegir los buscadores

—¿Buscas imágenes en un satélite que solo envía telemetría? —preguntó Vantor.

—Podría. No cuesta nada.

—Cuesta tiempo. Y peor: ¿qué pasa si el buscador de imágenes, forzado sobre datos digitales, cree ver algo?

—Habré fabricado un falso positivo en el sitio donde no podía haber un positivo verdadero.

**Código real** · `radiopases/analyze.py`

```python
es_kos = kostka.es_kostka(norad, nombre)
es_fc = funcube.es_funcube(norad, nombre)
num_tm = tmicrosat.modelo(norad, nombre)
es_tm = num_tm == 1
es_tm2 = num_tm == 2
# satelites de datos: no tiene sentido buscar SSTV, CW
# ni melodias
es_datos = es_fc or es_tm
ruta_iq = entrada.iq_de(
    ruta_audio
  ) if es_kos or es_datos or es_tm2 else None
```

Varias **banderas** booleanas describen qué clase de satélite es. Esas banderas deciden después qué ramas se ejecutan.

**Código real** · `radiopases/analyze.py`

```python
iqd = kostka_pase.leer_iq(
    ruta_iq) if es_tm2 and ruta_iq else None
# T.MicroSat-2 manda melodia Y datos: con IQ no se
# busca SSTV ni CW
tm2_iq = bool(iqd and iqd[0] == FS)
del iqd
sin_voz = es_datos or tm2_iq
```

### Concepto clave: el estado del caso

La función arrastra un **estado**: lo que ya sabe en cada momento. Una parte son variables como `sin_voz`. El resto vive en un solo diccionario, `res`, que crece hasta convertirse en el resultado.

Primero se leen el audio y la órbita:

**Código real** · `radiopases/analyze.py`

```python
progreso(0.05, "Leyendo audio")
x = audio.leer(destino)
niv = audio.niveles(x)
dur = niv["duracion_s"]
log(f"Audio {dur:.0f} s · pico {niv['pico_dbfs']} "
    f"dBFS · RMS {niv['rms_dbfs']} dBFS")
tabla, mejor, paso = sat.tabla_orbita(tle, utc0, dur,
    f_sat, f_sint, perfil)
visible = mejor[0] > 0
log(f"{nombre}: elevacion maxima en la grabacion "
    f"{mejor[0]:.1f}° " + ("(visible)" if visible
      else "(BAJO EL HORIZONTE: no pudo recibirse)"))
vec = sat.vecinos(s, f_sint, utc0, dur, perfil)
```

La comprensión final descarta los cortes de memoria de los últimos 15 segundos.

Y entonces nace el expediente:

**Código real** · `radiopases/analyze.py`

```python
res = {"id": carpeta.name, "nombre": nombre,
    "norad": int(norad), "freq_mhz": float(freq_mhz),
    "inicio_utc": utc0.isoformat(),
    "inicio_local": loc0.isoformat(),
    "fuente_hora": fuente, "tle": tle_info,
    "niveles": niv, "visible": visible,
    "elev_max": round(mejor[0], 1), "orbita": tabla,
    "paso": {k: (v.isoformat() if hasattr(v,
          "isoformat") else round(v, 1)) for k,
      v in (paso or {}).items()},
    "vecinos": [{k: v for k,
        v in r.items() if k != "_tx"}
      for r in vec[:6]], "cortes_memoria": cortes,
    "transmisores": [{"mhz": round(t["downlink_low"]
          / 1e6, 4), "modo": t.get("mode"),
        "baud": t.get("baud"),
        "desc": t.get("description")} for t in txs],
    "estacion": {"indicativo": perfil["indicativo"],
      "grid": C.grid_publico(perfil),
      "radio": C.radio_activo(perfil),
      "antena": C.antena_activa(perfil),
      "cable_m": perfil.get("cable_m", ""),
      "grabador": perfil.get("grabador", "")},
    "audio": _rel(destino), "aviso_hora": aviso_hora,
    "sstv": [], "melodias": [],
    "cw": {"candidatos": [], "analisis": None},
    "cw_deriva": [], "digital": {}, "archivos": {},
    "avisos_datos": []}

pj = audio.datos_pase(ruta_audio)
rx = pj.get("receiver") or {}
# grabado con SDR: el radio del perfil no aplica
if rx:
    res["estacion"]["radio"] = "SDR " + (
        str(pj.get("sdr_model") or "RTL-SDR")) + (
        f" ({rx['mode']})" if rx.get("mode") else "")
    res["estacion"]["antena"] = (pj.get("station")
        or {}).get("antenna") or res["estacion"][
        "antena"]
```

Todas las claves de listas empiezan **vacías**. Así el código posterior puede recorrerlas sin comprobar si existen.

En `estacion` el locator pasa por `grid_publico`. Además, si el `_pass.json` indica que se grabó con un SDR, se reemplaza el radio del perfil: el dato más cercano al hecho gana sobre la configuración general.

## Escena 5: Tercer acto, interrogar

### La rama de las imágenes

**Código real** · `radiopases/analyze.py`

```python
progreso(0.12, "Buscando SSTV (Robot 36)")
segs = [] if sin_voz else sstv.detectar(x,
    progreso=lambda p: progreso(0.12 + 0.35 * p,
      "Buscando SSTV"))
sstv_t = []
for k, (a, b, z) in enumerate(segs):
    r = sstv.decodificar_tramo(x, a, b)
    if not r or r["lineas_ok"] < 12:
        continue
    pref = f"sstv_{k + 1}"
    files, nrep = sstv.guardar_imagenes(r,
        res_dir / "sstv", pref)
    u_ini = utc0 + dt.timedelta(seconds=r["t_inicio"])
    u_fin = utc0 + dt.timedelta(seconds=r["t_fin"])
    e1, d1, _ = sat.en_instante(tle, u_ini, perfil)
    e2, d2, _ = sat.en_instante(tle, u_fin, perfil)
    mejorado = audio.exportar_filtrado(destino,
        res_dir / f"mejorado_SSTV_{k + 1}.wav",
        hp=900, lp=2600, ganancia_db=6,
        ss=r["t_inicio"] - 6,
        dur=r["t_fin"] - r["t_inicio"] + 12)
    pct = r["lineas_ok"] / sstv.LINEAS
    res["sstv"].append({"n": k + 1,
          "t_inicio": round(r["t_inicio"], 1),
          "t_fin": round(r["t_fin"], 1),
          "utc_ini": u_ini.isoformat(),
          "utc_fin": u_fin.isoformat(),
          "lineas_ok": r["lineas_ok"],
          "lineas_total": sstv.LINEAS,
          "pct": round(pct, 2),
          "clase": sstv.clasificar(pct),
          "z": round(r["z"], 1),
          "elev_ini": round(e1),
          "elev_fin": round(e2),
          "dist_ini_km": round(d1),
          "dist_fin_km": round(d2), "reparadas": nrep,
          "archivos": {kk: _rel(v) for kk,
            v in files.items()},
          "audio_mejorado": _rel(mejorado),
          "t_audio_ini": max(0,
            round(r["t_inicio"] - 6, 1))})
    sstv_t.append((r["t_inicio"], r["t_fin"]))
    log(f"SSTV #{k + 1}: {r['lineas_ok']}/240 "
        f"lineas claras ({sstv.clasificar(pct)}), "
        f"{u_ini:%H:%M:%S}-{u_fin:%H:%M:%S} UTC, "
        f"elevacion {e1:.0f}°→{e2:.0f}°")
```

La estructura tiene dos etapas:

1. **Detectar** tramos sospechosos, rápido.
2. **Decodificar** cada uno, con más trabajo.

Si un tramo da menos de 12 líneas claras, `continue` lo descarta. Por cada imagen se anotan horas, elevación y distancia al principio y al final.

El progreso se **reescala**: el avance interno de 0 a 1 se traduce al intervalo de 0,12 a 0,47 del total. Es una transformación lineal, `a + b * p`.

### La rama del morse

**Código real** · `radiopases/analyze.py`

```python
progreso(0.55, "Buscando CW")
cw_f = None
if cw_freq or not (res["sstv"] or sin_voz):
    cands = cw.buscar(x,
        forzar_freq=cw_freq if cw_freq else None)
    res["cw"]["candidatos"] = [{k: v for k,
          v in r.items() if k != "lista_marcas"}
        for _, _, r in cands[:3]]
    if cw_freq and cands:
        a, r = cands[0][1], cands[0][2]
        cw_f = r["freq"]
        cw.guardar_wav(a, res_dir / "CW_limpio.wav")
        audio.exportar_filtrado(destino,
            res_dir / "CW_filtrado_amplificado.wav",
            banda_f=r["freq"], banda_w=60,
            ganancia_db=20)
        res["cw"]["analisis"] = r
        res["archivos"]["cw_limpio"] = _rel(res_dir
            / "CW_limpio.wav")
        log(f"CW en {r['freq']:.0f} Hz: "
            f"{r['marcas']} marcas, ~{r['wpm']} "
            f"ppm, lectura tentativa "
            f"'{r['texto']}' (confianza "
            f"{r['confianza']})")
    elif not cw_freq and res["cw"]["candidatos"]:
        log("Posibles tonos intermitentes "
            "(revisalos): "
            + ", ".join(f"{c['freq']:.0f} Hz"
              for c in res["cw"]["candidatos"]))
```

Solo se busca morse si no apareció una imagen, o si la persona indicó una frecuencia. Con frecuencia indicada, se analiza y se guarda la lectura, siempre llamada **tentativa**. Sin ella, solo se listan candidatos para revisar.

**Código real** · `radiopases/analyze.py`

```python
progreso(0.58, "Buscando CW con deriva")
try:
    for k, g in enumerate([] if sin_voz
        else cwglide.buscar(x)):
        tt, ff = g.pop("_traza")
        a0 = max(0.0, g["t0"] - 2)
        b0 = min(len(x) / FS, g["t1"] + 2)
        y = cwglide.bajar_tono(x, (tt, ff), a0, b0)
        wl = (res_dir
            / f"cw_deriva_{k + 1}_tono_fijo.wav")
        cw.guardar_wav(y, wl)
        mp = wl.with_suffix(".mp3")
        subprocess.run([C.FFMPEG, "-y", "-loglevel",
              "error", "-i", str(wl), "-b:a", "160k",
              str(mp)])
        u0 = utc0 + dt.timedelta(seconds=g["t0"])
        e1, _, _ = sat.en_instante(tle, u0, perfil)
        g.update({"n": k + 1,
              "utc_ini": u0.isoformat(),
              "elev": round(e1),
              "archivos": {"tono_fijo_wav": _rel(wl),
                "tono_fijo_mp3": _rel(mp)}})
        res["cw_deriva"].append(g)
        log(f"CW CON DERIVA #{k + 1}: "
            f"{g['t0']:.0f}-{g['t1']:.0f} s, tono "
            f"{g['f_ini']}→{g['f_fin']} Hz, "
            f"~{g['wpm']} ppm, lectura tentativa "
            f"'{g['texto']}'")
except Exception as e:
    log(f"CW con deriva: error {e}")
```

Observa el `try` que rodea toda la rama. Si falla, se registra el error y el análisis **continúa**. Un buscador roto no debe impedir que trabajen los demás.

`g.pop("_traza")` saca del diccionario la trayectoria del tono. Es un dato grande y temporal que no debe terminar en el JSON. El guion bajo del nombre ya avisaba.

### Las ramas de los satélites especiales

**Código real** · `radiopases/analyze.py`

```python
if es_kos:
    progreso(0.59, "KOSTKA: CW y telemetria 9600 Bd")
    try:
        res["kostka"] = kostka_pase.analizar(x,
            ruta_iq, utc0, tle, perfil, res_dir,
            log=log,
            rx=audio.datos_pase(ruta_audio).get(
              "receiver"), f_hz=f_sat,
            progreso_debil=lambda p: progreso(0.59
              + 0.01 * p, f"KOSTKA señal débil: "
              f"{p * 100:.0f} % (tarda varios "
              f"minutos, no cierres la app)"),
            progreso=lambda p: progreso(0.59 + 0.05
              * p, "KOSTKA: CW y telemetria 9600 Bd"))
    except Exception as e:
        log(f"KOSTKA: error {e}")
```

**Código real** · `radiopases/analyze.py`

```python
if es_datos or es_tm2:
    sat_nom = ("AO-73" if es_fc
        else f"T.MicroSat-{num_tm}")
    iqd = kostka_pase.leer_iq(
        ruta_iq) if ruta_iq else None
    if not iqd or iqd[0] != FS:
        aviso = (f"Para decodificar {sat_nom} hace "
            f"falta la grabación IQ (banda base, "
            f"48 kHz) del SDR: carga las partes "
            f"ZIP de tu app que la incluyan. "
            + ("El audio FM solo no sirve."
              if es_datos else "Sin ella solo se "
              "busca la melodía en el audio."))
        res["avisos_datos"].append(aviso)
        log("AVISO: " + aviso)
    else:
        del iqd
        prog_d = lambda p: progreso(0.6 + 0.23 * p,
            f"{sat_nom}: {p * 100:.0f} % (tarda "
            f"varios minutos, no cierres la app)")
        try:
            if es_fc:
                d = funcube.analizar(ruta_iq, utc0,
                    tle, res_dir / "AO73", log=log,
                    progreso=prog_d)
            else:
                d = tmicrosat.analizar(ruta_iq, utc0,
                    tle, perfil, f_sat,
                    res_dir / f"TMicroSat{num_tm}",
                    rx=rx, log=log, progreso=prog_d,
                    num=num_tm)
            d["archivos"] = {k: _rel(v) for k,
                v in (d.get("archivos")
                  or {}).items()}
            res["funcube" if es_fc
                else "tmicrosat"] = d
            res["avisos_datos"] += d.get(
                "avisos") or []
        except Exception as e:
            res["avisos_datos"].append(f"{sat_nom}: "
                f"la decodificación falló ({e})")
```

Si falta la grabación IQ, no se falla en silencio: se escribe un **aviso** que dice qué archivo hace falta.

`prog_d` es una **función creada en el momento** que recuerda variables de su entorno, como `sat_nom`. A eso se le llama **clausura**.

### Melodías, ventana y datos externos

**Código real** · `radiopases/analyze.py`

```python
progreso(0.60, "Buscando melodias")
try:
    if es_kos:
        log("KOSTKA: no se buscan melodias (los "
            "escalones del Doppler por software "
            "las imitan)")
    # [(audio, melodia, origen)]
    halladas = []
    # el audio FM de la app no esta centrado en el
    # satelite: se demodula el IQ
    if tm2_iq:
        d = res.get("tmicrosat") or {}
        desf = d.get("desfase_hz")
        if desf is None:
            desf = float(pj.get("detected_offset_hz")
                or 0.0) if isinstance(
                pj.get("detected_offset_hz"),
                (int, float)) else 0.0
        if abs(desf) <= 12000:
            y = tmicrosat.audio_del_iq(ruta_iq, desf)
            if y is not None:
                halladas = [(y, m,
                      "iq")
                    for m in melodia.detectar_iq(y)]
    if not (es_kos or es_datos or halladas):
        halladas = [(x, m,
              "audio") for m in melodia.detectar(x)]
    for k, (senal, m, origen) in enumerate(halladas):
        out = melodia.procesar(senal, m, res_dir,
            pref=f"melodia_{k + 1}")
        u0 = utc0 + dt.timedelta(seconds=m["t0"])
        u1 = utc0 + dt.timedelta(seconds=m["t1"])
        e1, _, _ = sat.en_instante(tle, u0, perfil)
        res["melodias"].append({"n": k + 1,
              "origen": origen, "t0": m["t0"],
              "t1": m["t1"], "n_notas": m["n_notas"],
              "alturas": m["alturas"],
              "notas": m["notas"],
              "sensibilidad": m.get("sensibilidad",
                "normal"), "t_clip_ini": out["t_ini"],
              "t_clip_fin": out["t_fin"],
              "utc_ini": u0.isoformat(),
              "utc_fin": u1.isoformat(),
              "elev": round(e1),
              "archivos": {
                "limpia_wav": _rel(out["limpia_wav"]),
                "limpia_mp3": _rel(out["limpia_mp3"]),
                "filtrada_wav": _rel(
                  out["filtrada_wav"]),
                "espectrograma": _rel(
                  out["espectrograma"])}})
        log(f"MELODIA #{k + 1}: {m['n_notas']} "
            f"notas, {m['alturas']} alturas, "
            f"{m['t0']:.0f}-{m['t1']:.0f} s "
            f"({u0:%H:%M:%S} UTC), elevacion "
            f"{e1:.0f}°")
except Exception as e:
    log(f"Melodias: error {e}")
```

Una línea merece atención: en KOSTKA no se buscan melodías. El mensaje explica el motivo: los escalones del Doppler corregido por software las imitan. Es un falso positivo **conocido** que se evita en su origen.

**Código real** · `radiopases/analyze.py`

```python
    res["fm"] = {"ventana_sintonia": [list(v)
          for v in fm_ventanas.ventana_sintonia(
            tabla)],
        "episodios": fm_ventanas.episodios(x)}
    for e in res["fm"]["episodios"]:
        log(f"Portadora FM presente "
            f"{e['t0']:.0f}-{e['t1']:.0f} s (ruido "
            f"-{e['caida_db']} dB)"
            + (f", tono fijo {e['tono_hz']} Hz"
              if e["tono_hz"] else ""))
    log("Ventana de sintonia (satelite dentro de ±5 "
        "kHz de tu frecuencia): "
        + (", ".join(f"{a:.0f}-{b:.0f} s" for a, b,
            _ in res["fm"]["ventana_sintonia"])
          or "ninguna"))
except Exception as e:
    res["fm"] = {"ventana_sintonia": [],
        "episodios": []}
```

**Código real** · `radiopases/analyze.py`

```python
if digital_on:
    progreso(0.65, "Decodificacion digital")
    ns = sat.norads_de(s)
    d, hexd = digital.decodificar(x, ns, nombre, txs,
        f_sint, res_dir, log=log)
    res["digital"] = d
```

La decodificación digital genérica es **opcional** y está apagada por omisión: es lenta y, como verás en el capítulo 9, hay que desconfiar de ella.

## Escena 6: La sentencia

—Han declarado todos —dijo Vantor—. Escribe la regla para dictar sentencia.

—Cuento los hallazgos.

—Un tono dudoso y una imagen completa, ¿valen lo mismo?

### Análisis de código: la escalera del veredicto

**Código real** · `radiopases/analyze.py`

```python
fuertes = [f for r in res["digital"].values()
    for f in r["fuertes"]]
if not visible:
    res["veredicto"] = ("SIN SEÑAL POSIBLE: el "
        "satélite estaba bajo el horizonte")
elif (res.get("funcube") or {}).get("n_tramas"):
    res["veredicto"] = (f"AO-73: TELEMETRÍA "
        f"DECODIFICADA "
        f"({res['funcube']['n_tramas']} tramas)")
elif (res.get("tmicrosat") or {}).get("n_tramas"):
    res["veredicto"] = (f"{res['tmicrosat'][
        'nombre']}"
        f": TRAMAS AX.25 CON CRC "
        f"({res['tmicrosat']['n_tramas']})")
    if res["melodias"]:
        res["veredicto"] += (f" + MELODÍA "
            f"({res['melodias'][0]['n_notas']} nota"
            f"s)")
elif es_datos and res["avisos_datos"] and not (
    "funcube" in res or "tmicrosat" in res):
    res["veredicto"] = ("SIN DECODIFICAR: falta la "
        "IQ o falló el proceso (mira los avisos)")
elif res.get("kostka") and kostka_pase.veredicto(
    res["kostka"]):
    res["veredicto"] = kostka_pase.veredicto(
        res["kostka"])
elif res["sstv"]:
    mj = max(res["sstv"], key=lambda r: r["pct"])
    res["veredicto"] = (f"SSTV RECIBIDA "
        f"({mj['clase']}, {mj['lineas_ok']}/240 "
        f"líneas)")
elif res["melodias"]:
    res["veredicto"] = (f"MELODÍA DE BALIZA "
        f"RECIBIDA "
        f"({res['melodias'][0]['n_notas']} notas)")
elif res["cw_deriva"]:
    res["veredicto"] = ("BALIZA CW RECIBIDA (tono "
        "con deriva, lectura tentativa)")
elif fuertes:
    res[
        "veredicto"
      ] = "POSIBLE TRAMA DIGITAL: revisar"
elif res["cw"]["analisis"]:
    res[
        "veredicto"
      ] = "CW analizado (lectura tentativa)"
elif res["cw"]["candidatos"]:
    res[
        "veredicto"
      ] = "INDICIOS: tonos intermitentes por revisar"
elif res["fm"]["episodios"]:
    res["veredicto"] = ("SEÑAL FM PRESENTE (tono o "
        "portadora, sin melodía ni datos "
        "reconocibles)")
else:
    res["veredicto"] = "SIN RESULTADOS"
```

Es una larga cadena de `if` y `elif`. Solo se ejecuta **una** rama: la primera verdadera. El orden es, por tanto, una **jerarquía de evidencias**:

1. Satélite bajo el horizonte: **nada** puede venir de él.
2. Datos verificados: telemetría o tramas con comprobación.
3. Falta de la grabación necesaria.
4. El veredicto especial de KOSTKA.
5. Imagen reconocible.
6. Melodía.
7. Morse con deriva.
8. Posible trama digital.
9. Morse analizado.
10. Tonos por revisar.
11. Una portadora presente.
12. Nada.

La primera regla es la más importante: la física tiene derecho de veto.

**Experimento** · el orden de las reglas decide

```python
def veredicto(r):
    if not r["visible"]:
        return "SIN SEÑAL POSIBLE"
    elif r.get("tramas_crc"):
        return "TRAMAS CON CRC"
    elif r.get("sstv"):
        return "SSTV RECIBIDA"
    elif r.get("tonos"):
        return "INDICIOS"
    return "SIN RESULTADOS"

casos = [
    {"visible": False, "tramas_crc": 3},
    {"visible": True, "tonos": 1, "sstv": 1},
    {"visible": True, "tonos": 2},
    {"visible": True}]
for c in casos:
    print(veredicto(c))
```

Salida:

```text
SIN SEÑAL POSIBLE
SSTV RECIBIDA
INDICIOS
SIN RESULTADOS
```

Este experimento es una **maqueta** reducida de la regla, no la función real.

Fíjate en las palabras: *recibida*, *tentativa*, *posible*, *indicios*, *presente*. El vocabulario codifica el grado de certeza. En el caso de la portadora FM, el texto del informe advierte que es una señal en el audio, no necesariamente del satélite.

La regla 1 también tiene un límite: depende de que la hora, el TLE y el locator sean correctos. Con una hora errónea, un veto puede caer sobre una señal verdadera.

## Escena 7: Dejar constancia

**Código real** · `radiopases/analyze.py`

```python
res["resumen_md"] = _resumen(res, perfil)
(res_dir / "resumen.md").write_text(res["resumen_md"],
    encoding="utf-8")
if not (carpeta / "notas.md").exists():
    (carpeta / "notas.md").write_text(f"# {nombre} "
        f"· {loc0:%Y-%m-%d %H:%M}\n\nRadio: "
        f"{res['estacion']['radio']}\nAntena: "
        f"{res['estacion']['antena']}\n\n## Notas\n"
        f"\n", encoding="utf-8")
(carpeta / "resultado.json").write_text(
    json.dumps(res, indent=1, ensure_ascii=False),
    encoding="utf-8")
_registrar(res, loc0, utc0)
progreso(1.0, "Listo")
log("Veredicto: " + res["veredicto"])
return res
```

La captura queda en tres formas:

- `resultado.json`: completo, para el programa.
- `resumen.md`: legible, para una persona.
- Una fila en el registro general.

`notas.md` solo se crea si **no existe**. Lo que una persona haya escrito allí no se pisa. Compáralo con el perfil del capítulo 2: aquí el programa respeta lo humano.

**Código real** · `radiopases/analyze.py`

```python
def _registrar(r, loc0, utc0):
    cab = ["fecha_local", "hora_local", "hora_utc",
        "satelite", "norad", "sintonia_mhz", "elev_max",
        "duracion_s", "veredicto", "carpeta"]
    filas = []
    if C.REGISTRO.exists():
        with open(C.REGISTRO, encoding="utf-8-sig",
            newline="") as fh:
            filas = [f for f in csv.reader(fh,
                  delimiter=";")][1:]
    # reanalizar reemplaza la fila, no la duplica
    filas = [f for f in filas if f and f[-1] != r["id"]]
    filas.append([f"{loc0:%Y-%m-%d}", f"{loc0:%H:%M:%S}",
          f"{utc0:%H:%M:%S}", r["nombre"], r["norad"],
          f"{r['freq_mhz']:.4f}", r["elev_max"],
          round(r["niveles"]["duracion_s"]),
          r["veredicto"], r["id"]])
    with open(C.REGISTRO, "w", newline="",
        encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(cab)
        w.writerows([C.celda_csv(v) for v in f]
            for f in filas)
```

Para actualizar el CSV, se leen las filas, se **quita** la de esta captura y se añade la nueva. Reanalizar reemplaza la fila en lugar de duplicarla. Otra vez, **idempotencia**.

La identidad de una fila es la última columna, la carpeta. Cada celda pasa por `celda_csv`. Se usa `utf-8-sig` y el separador `;`, que facilitan abrirlo en hojas de cálculo configuradas en español.

El coste de reescribir el archivo completo crece con el número de capturas. Para cientos de filas es insignificante.

**Código real** · `radiopases/analyze.py`

```python
def listar():
    out = []
    for p in sorted(C.CAPTURAS.glob("*/resultado.json"),
        reverse=True):
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
            out.append({"id": r["id"],
                  "nombre": r["nombre"],
                  "inicio_local": r["inicio_local"],
                  "elev_max": r["elev_max"],
                  "veredicto": r["veredicto"],
                  "sstv": len(r["sstv"]),
                  "norad": r["norad"]})
        except Exception:
            pass
    return out
```

`listar` alimenta la bitácora de la interfaz. `glob` encuentra los resultados y el orden inverso por nombre muestra primero los más recientes, porque el nombre de la carpeta empieza por la fecha. Un resultado dañado se omite sin detener la lista.

## Escena 8: El dibujo y el resumen

**Código real** · `radiopases/analyze.py`

```python
def _espectrograma(x, ruta, titulo, tabla, f_sat, f_sint,
    tle, utc0, perfil, cortes, sstv_t, cw_f):
    f, t, S = spectrogram(x, FS, nperseg=2048,
        noverlap=1024, mode="psd")
    db = 10 * np.log10(S + 1e-14)
    b = (f >= 300) & (f < 5000)
    P = S[b] + 1e-14
    flat = np.exp(np.log(P).mean(0)) / P.mean(0)
    fig, ax = plt.subplots(4, 1, figsize=(16, 12),
        sharex=True, gridspec_kw={"height_ratios": [3, 1,
            1, 1]})
    ax[0].imshow(db, origin="lower", aspect="auto",
        extent=[0, t[-1], 0, FS / 2], cmap="magma",
        vmin=np.percentile(db, 5), vmax=np.percentile(db,
          99.7))
    ax[0].set_ylim(0, 8000)
    ax[0].set_ylabel("Hz (audio)")
    ax[0].set_title(titulo)
    for a, bb in sstv_t:
        ax[0].axvspan(a, bb, color="cyan", alpha=.12)
        ax[0].text(a, 7600, "SSTV", color="cyan", size=9)
    if cw_f:
        ax[0].axhline(cw_f, color="lime", lw=.6, alpha=.6)
    ts = [r["t"] for r in tabla]
    ax[1].plot(ts, [r["elev"] for r in tabla],
        color="tab:orange")
    ax[1].axhline(0, color="k", lw=.5)
    ax[1].set_ylabel("elevacion (°)")
    ax[1].grid(alpha=.3)
    ax[2].plot(ts, [r["desfase_khz"] for r in tabla],
        color="tab:orange")
    ax[2].axhspan(-6, 6, color="gray", alpha=.15)
    ax[2].set_ylim(-25, 25)
    ax[2].set_ylabel("desfase vs\nsintonia (kHz)")
    ax[2].grid(alpha=.3)
    ax[3].plot(t, np.convolve(flat, np.ones(11) / 11,
          "same"), "k", lw=.7)
    ax[3].set_ylabel("planitud\n(0.25 = ruido)")
    ax[3].grid(alpha=.3)
    for k in cortes:
        for q in ax:
            q.axvline(k, color="lime", lw=.5, ls="--",
                alpha=.6)
    ax[3].set_xlabel("segundos desde el inicio")
    plt.tight_layout()
    plt.savefig(ruta, dpi=75)
    plt.close()
```

### La matemática del espectrograma

Un **espectrograma** parte el audio en ventanas cortas y calcula en cada una cuánta potencia hay en cada frecuencia, mediante la **transformada rápida de Fourier**, o FFT.

Con ventanas de 2048 muestras:

- La resolución en frecuencia es 48 000 / 2048, unos 23 Hz.
- Cada ventana dura unos 43 ms.
- Se solapan a la mitad.

Hay un compromiso inevitable: una ventana larga distingue mejor las frecuencias y peor los instantes.

El panel inferior dibuja la **planitud espectral**: la media geométrica de la potencia dividida entre su media aritmética. En el código la media geométrica se calcula como `exp` de la media de los logaritmos.

- Si la potencia está repartida por igual, vale 1.
- Si se concentra en un pico, se acerca a 0.

Un ruido blanco no llega a 1: cada celda del espectrograma fluctúa, y en teoría la planitud ronda 0,56. La etiqueta del gráfico dice «0.25 = ruido». El audio de un receptor ya está filtrado y no es blanco, lo que baja la planitud; no sé de qué medición salió ese 0,25.

**Experimento** · planitud de un ruido y de un tono

```python
import numpy as np
from scipy.signal import spectrogram

FS = 48000
t = np.arange(FS * 2) / FS
rng = np.random.default_rng(0)
ruido = rng.standard_normal(len(t))
tono = ruido + 30 * np.sin(2 * np.pi * 1000 * t)

for nombre, x in (("ruido", ruido),
                  ("con tono", tono)):
    f, _, S = spectrogram(
        x, FS, nperseg=2048, noverlap=1024)
    P = S[(f >= 300) & (f < 5000)] + 1e-14
    g = np.exp(np.log(P).mean(0))
    print(f"{nombre:9}",
          round(float((g / P.mean(0)).mean()), 3))
```

Salida:

```text
ruido     0.571
con tono  0.0
```

### El resumen en texto

**Código real** · `radiopases/analyze.py`

```python
def _resumen(r, p):
    L = [f"# {r['nombre']} · "
        f"{r['inicio_local'][:16].replace('T', ' ')} lo"
        f"cal", "", f"**Veredicto: {r['veredicto']}**",
        "", "## Captura", f"- Estación: "
        f"{p['indicativo']} · {C.grid_publico(p)} · "
        f"radio {r['estacion']['radio']} · antena "
        f"{r['estacion']['antena']}", f"- Audio: "
        f"`{Path(r['audio']).name}` "
        f"({r['niveles']['duracion_s']} s, pico "
        f"{r['niveles']['pico_dbfs']} dBFS, RMS "
        f"{r['niveles']['rms_dbfs']} dBFS)",
        f"- Inicio UTC: {r['inicio_utc'][:19]} "
        f"({r['fuente_hora']})",
        *([f"- ⚠ {r['aviso_hora']}"]
          if r.get("aviso_hora") else []),
        f"- Sintonía: {r['freq_mhz']:.4f} MHz",
        f"- Elevación máxima durante la grabación: "
        f"{r['elev_max']}°" + ("" if r["visible"]
          else " (BAJO EL HORIZONTE)"), "",
        "## Imágenes SSTV"]
    L += [f"- #{s['n']}: {s['lineas_ok']}/240 líneas "
        f"claras ({s['clase']}) · "
        f"{s['utc_ini'][11:19]}–{s['utc_fin'][11:19]} "
        f"UTC · elevación "
        f"{s['elev_ini']}°→{s['elev_fin']}°"
        for s in r["sstv"]] or ["- ninguna"]
    L += ["", "## Melodías de baliza"] + [f"- #{m['n']}:"
        f" {m['n_notas']} notas ({m['alturas']} "
        f"alturas)"
        f"{' · SEÑAL DÉBIL (detección sensible)'
            if str(m.get('sensibilidad','')).startswith(
                'alta') else ''}"
        f"{' · demodulada del IQ' if m.get('origen') ==
            'iq' else ''}"
        f" · {m['utc_ini'][11:19]} UTC · elevación "
        f"{m['elev']}° · audio limpio "
        f"`{Path(m['archivos']['limpia_mp3']).name}`"
        for m in r.get("melodias", [])] or ["- ninguna"]
    L += ["", "## CW con deriva (tono que se desplaza "
        "por el audio)"] + [f"- #{g['n']}: "
        f"{g['t0']:.0f}–{g['t1']:.0f} s · "
        f"{g['utc_ini'][11:19]} UTC · elevación "
        f"{g['elev']}° · tono "
        f"{g['f_ini']}→{g['f_fin']} Hz · ~{g['wpm']} "
        f"ppm · lectura TENTATIVA: `{g['texto']}` · "
        f"audio a tono fijo "
        f"`{Path(g['archivos']['tono_fijo_mp3']).name}`"
        for g in r.get("cw_deriva", [])] or ["- ninguna"]
    L += ["", "## CW"]
    if r["cw"]["analisis"]:
        a = r["cw"]["analisis"]
        L.append(f"- {a['freq']:.0f} Hz · {a['marcas']} "
            f"marcas · ~{a['wpm']} ppm · lectura "
            f"TENTATIVA: `{a['texto']}` (confianza "
            f"{a['confianza']})")
    else:
        L += [f"- candidato {c['freq']:.0f} Hz (puntaje "
            f"{c['puntaje']}, {c['marcas']} marcas)"
            for c in r["cw"]["candidatos"]] or [
            "- ninguno"]
    fm = r.get("fm") or {}
    if fm:
        L += ["", "## Tu sintonía frente al Doppler "
            "(radio FM sin corrección)"]
        vs = fm.get("ventana_sintonia") or []
        L += [f"- El satélite estuvo dentro de ±5 kHz "
            f"de {r['freq_mhz']:.4f} MHz solo en "
            f"{a:.0f}–{b:.0f} s (elevación hasta "
            f"{e}°). Fuera de ese tramo su señal "
            f"quedaba fuera del filtro del radio salvo "
            f"que resintonizaras a mano." for a, b,
            e in vs] or ["- El satélite no llegó a "
            "estar dentro de ±5 kHz de tu sintonía (si "
            "seguiste el Doppler a mano, ignora esto)."]
        L += [f"- Portadora FM presente "
            f"{e['t0']:.0f}–{e['t1']:.0f} s (ruido "
            f"−{e['caida_db']} dB)"
            + (f", tono fijo {e['tono_hz']} Hz"
              + (f" con {e['armonicos']} armónico(s)"
                if e["armonicos"] else "") if e["tono_hz"]
              else "") + ". Es una señal en el audio, no "
            "necesariamente del satélite."
            for e in fm.get("episodios", [])]
    L += ["",
        "## Otros satélites cerca de la sintonía"] + [
        f"- {v['nombre']} ({v['norad']}) {v['mhz']} MHz "
        f"{v['modo']}: máx {v['elev_max']}° desfase "
        f"{v['desfase_khz']:+} kHz" for v in r["vecinos"]]
    if not r["vecinos"]:
        L.append("- ninguno")
    if r["digital"]:
        L += ["", "## Decodificación digital",
            "| perfil | tramas | fuertes | controles de "
            "ruido |", "|---|---|---|---|"]
        L += [f"| {k} | {v['tramas']} | "
            f"{len(v['fuertes'])} | {v['controles']} |"
            for k, v in r["digital"].items()]
    L += ["", "Nota: una trama AX.25 corta sin "
        "indicativo legible casi siempre es un falso "
        "positivo del ruido."]
    if r.get("kostka"):
        L += kostka_pase.resumen_md(r["kostka"])
    for titulo, lineas, ok in informe.hallazgos(r, "es"):
        if titulo.startswith(("Telemetría AO-73",
              "Tramas de T.MicroSat")):
            L += ["", f"## {titulo}"] + [f"- {x}"
                for x in lineas]
    L += [f"- ⚠ {a}" for a in r.get("avisos_datos", [])]
    return "\n".join(L) + "\n"
```

Construye una lista de líneas y las une al final. Es la forma eficiente de armar un texto largo.

El truco `[... for ...] or ["- ninguna"]` aprovecha que una lista vacía cuenta como falsa: cada sección dice algo, aunque sea «ninguna». Que un informe diga explícitamente que no encontró nada es distinto de omitirlo.

La nota sobre las tramas AX.25 cortas sin indicativo aparece **siempre**. Es una cicatriz impresa en cada informe.

—El resumen incluye el indicativo del perfil —observó NILO.

—Y el título del espectrograma también. Para informar a un equipo es lo esperado. Antes de compartir cualquiera de los dos, la persona debe saber qué contiene.

## Bitácora del capítulo

- El orquestador coordina; los especialistas no se conocen.
- Pasar funciones como argumentos separa el cálculo de la presentación.
- Las precondiciones detienen el trabajo antes de inventar.
- No se lanza un buscador donde solo podría dar falsos positivos.
- Un fallo aislado no debe tumbar todo el análisis.
- El orden de un `if` encadenado es una política.
- Las palabras de un veredicto expresan certeza.
- Reejecutar no debe duplicar registros.

### Una crítica de diseño

`analizar` hace muchas cosas y conoce casos particulares de varios satélites. Una forma de ordenarla sería una lista de **buscadores** con una interfaz común: cada uno diría si aplica y qué encontró. Añadir un satélite sería añadir un elemento a la lista. Es una propuesta; la versión 7.4 no lo hace.

### Ejercicios del aprendiz

1. ¿Qué veredicto recibe una grabación con imagen y melodía?
2. ¿Qué pasaría si la regla del horizonte estuviera al final?

Primera: el de imagen, porque su rama está antes. La melodía sigue en el expediente. Segunda: cualquier hallazgo se anunciaría aunque el satélite fuera invisible.

## Epílogo del capítulo

—El juez es tan bueno como sus testigos —dijo Vantor—. Empecemos por el más antiguo.

Del altavoz salió un pitido interrumpido, largo y corto, que se deslizaba de agudo a grave.

—Es morse —dijo NILO—. Pero no se queda quieto.

# Capítulo 6: Puntos, rayas y un tono fugitivo

## Escena 1: El idioma del silencio

—¿Cuántos símbolos tiene el código Morse? —preguntó Vantor.

—Dos. Punto y raya.

—Falso por defecto. Escucha otra vez.

NILO escuchó. Entre las marcas había silencios de duraciones distintas.

—El silencio también habla. Separa marcas, letras y palabras.

### La gramática del tiempo

La unidad es la duración de un punto. En la norma:

- Punto: 1 unidad. Raya: 3.
- Silencio dentro de una letra: 1.
- Entre letras: 3.
- Entre palabras: 7.

La velocidad se expresa en **palabras por minuto**. Con la palabra patrón `PARIS`, que dura 50 unidades, la unidad en segundos es `1,2 / ppm`. De ahí sale la expresión `1.2 / punto` que verás en el código.

—Nada es absoluto —dedujo NILO—. Un punto lento puede durar más que una raya rápida. Primero debo medir la unidad de **este** emisor.

## Escena 2: El diccionario

**Código real** · `radiopases/cw.py`

```python
import wave
import numpy as np
from scipy.signal import (butter, hilbert, sosfiltfilt,
    spectrogram)

FS = 48000
MORSE = {".-": "A", "-...": "B", "-.-.": "C", "-..": "D",
    ".": "E", "..-.": "F", "--.": "G", "....": "H",
    "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P",
    "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z", "-----": "0", ".----": "1",
    "..---": "2", "...--": "3", "....-": "4",
    ".....": "5", "-....": "6", "--...": "7",
    "---..": "8", "----.": "9", "/": "/", "-..-.": "/",
    "..--..": "?"}
```

`MORSE` es un diccionario que va del dibujo a la letra. Decodificar una letra es una consulta.

`MORSE.get(letra, "?")` da `?` cuando la combinación no existe. El programa no inventa una letra parecida: declara que no sabe. La barra aparece con dos claves; la segunda, `-..-.`, es el signo estándar.

## Escena 3: Encontrar el tono

—Antes de leer hay que encontrar —dijo Vantor—. ¿Qué distingue una baliza morse de un zumbido del equipo?

—El zumbido está siempre. La baliza se enciende y se apaga.

**Código real** · `radiopases/cw.py`

```python
def detectar(x, fmin=300, fmax=3200, umbral=16.0,
    min_seg=15.0):
    """Busca un tono que aparece a rafagas. Devuelve
    lista de {freq, razon, duty, t0, t1}. Los ruidos
    de banda ancha y las lineas fijas del equipo
    (siempre encendidas) no cuentan: se exige que el
    tono se destaque solo a ratos."""
    if len(x) < FS * 8:
        return []
    f, t, S = spectrogram(x, FS, nperseg=8192,
        noverlap=6144, mode="psd")
    b = (f >= fmin) & (f <= fmax)
    f = f[b]
    S = S[b].T + 1e-20
    med = np.median(S, 0); p99 = np.percentile(S, 99, 0)
    r = p99 / med
    # contraste local: el pico debe superar a sus vecinos
    k = 12
    vec = np.array([np.median(np.r_[r[max(0, i - k):max(0,
                i - 2)], r[i + 3:i + k + 1]]) if i > 2
          else np.median(r[3:k]) for i in range(len(r))])
    puntaje = r / np.maximum(vec, 1e-9)
    out = []
    for i in np.argsort(-puntaje)[:6]:
        if r[i] < umbral or puntaje[i] < 2.0:
            continue
        if any(abs(f[i] - o["freq"]) < 60 for o in out):
            continue
        # la rafaga debe estar encendida solo una parte
        # del tiempo (no portadora continua)
        on = S[:, i] > med[i] * 8
        duty = float(on.mean())
        if not (0.01 <= duty <= 0.7):
            continue
        # afinar frecuencia
        fi = int(np.argmax(S[:,
                max(0, i - 2):i + 3].sum(0))) + max(0,
            i - 2)
        out.append({"freq": float(round(f[fi], 1)),
              "razon": float(round(r[i], 1)),
              "duty": round(duty, 3)})
    return out[:3]
```

### La idea estadística

Para cada frecuencia, la función compara dos estadísticos de su historia:

- La **mediana**: el nivel habitual.
- El **percentil 99**: el nivel en sus momentos más fuertes.

Un tono a ráfagas tiene un percentil alto y una mediana baja. Una línea siempre encendida tiene ambos altos, y su cociente se queda pequeño.

Después viene el **contraste local**: ese cociente se divide entre el de las frecuencias vecinas, dejando un hueco alrededor. Así un golpe de ruido de banda ancha, que sube todo a la vez, no destaca.

Por último, el **ciclo de trabajo**, o `duty`: la fracción del tiempo encendido debe estar entre el 1 % y el 70 %.

La ventana de 8192 muestras da una resolución cercana a 6 Hz. Se paga con menos detalle temporal, que aquí no importa: solo se busca **dónde** está el tono.

## Escena 4: Limpiar sin inventar

**Código real** · `radiopases/cw.py`

```python
def envolvente(x, f0, ancho=18, ms=10):
    y = sosfiltfilt(butter(4, [f0 - ancho, f0 + ancho],
          "band", fs=FS, output="sos"), x)
    h = int(FS * 0.022)
    e = np.convolve(np.abs(hilbert(y)), np.ones(h) / h,
        "same")
    return y, e


def _refer(x, f0, desp):
    s = sosfiltfilt(butter(4,
          [f0 + desp - 15, f0 + desp + 15], "band", fs=FS,
          output="sos"), x)
    h = int(FS * 0.022)
    return np.convolve(np.abs(hilbert(s)), np.ones(h) / h,
        "same")
```

### Concepto clave: la envolvente

Tres operaciones en cadena:

1. Un **filtro paso banda** deja solo lo cercano al tono. `butter` diseña un filtro Butterworth; `sosfiltfilt` lo aplica hacia delante y hacia atrás, lo que anula el retraso.
2. La **transformada de Hilbert** construye la señal analítica. Su módulo es la amplitud instantánea.
3. Una media móvil de 22 ms la suaviza.

La envolvente es una curva que dice **cuánto** suena el tono en cada instante, sin la oscilación.

`sos` significa «secciones de segundo orden»: una forma numéricamente estable de representar filtros.

**Código real** · `radiopases/cw.py`

```python
def compuerta(x, f0, k=1.6):
    """Filtro estrecho + compuerta de ruido. Conserva
    la senal real (no sintetiza). Devuelve (audio,
    puerta, d, umbral)."""
    y, e = envolvente(x, f0)
    ruido = (_refer(x, f0, 75) + _refer(x, f0, -75)) / 2
    d = np.clip(e - ruido, 0, None)
    th = k * np.percentile(d, 90) * 0.6
    h = int(FS * 0.006)
    g = np.clip((d - th) / (th * 0.8 + 1e-12), 0, 1)
    g = np.convolve(g, np.ones(h) / h, "same")
    out = y * g
    pico = np.percentile(np.abs(out), 99.9)
    out = np.clip(out * 0.9 / (pico + 1e-12), -0.95, 0.95)
    return out, g, d, th
```

### La matemática: usar a los vecinos como testigos

¿Cuánto ruido habría en la frecuencia del tono si no hubiera tono? No puede medirse directamente. Se **estima** con dos frecuencias vecinas, 75 Hz arriba y abajo. A su promedio se le resta de la envolvente.

Un crujido ancho aparece en las tres y se cancela. Un tono solo aparece en el centro y sobrevive.

La **compuerta** es un volumen automático: 0 bajo el umbral, 1 claramente por encima, y una rampa entre ambos. La rampa y el suavizado evitan chasquidos.

El comentario de la función es una promesa: conserva la señal real, **no sintetiza**. El audio limpio es el recibido, atenuado donde no había tono. Un tono generado por el programa sonaría precioso y no probaría nada.

**Código real** · `radiopases/cw.py`

```python
def guardar_wav(audio, ruta):
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes((audio * 32767).astype(
              "<i2").tobytes())
```

`wave` escribe un WAV: un canal, 2 bytes por muestra. La señal entre −1 y 1 se escala a enteros de 16 bits. `with` cierra el archivo aunque haya un error.

## Escena 5: De la compuerta a las letras

**Código real** · `radiopases/cw.py`

```python
def marcas(g, d, th, fs_env=FS):
    """Marcas (inicio_s, duracion_s) a partir de la
    compuerta."""
    on = g > 0.5; res = []; i = 0; n = len(on)
    paso = 100; sub = on[::fs_env // paso]
    while i < len(sub):
        if sub[i]:
            j = i
            while j < len(sub) and sub[j]:
                j += 1
            if (j - i) >= 5:                    # >= 50 ms
                res.append((i / paso, (j - i) / paso))
            i = j
        else:
            i += 1
    return res
```

La compuerta se **submuestrea** a 100 puntos por segundo: de 480 en 480 muestras. Para marcas de decenas de milisegundos sobra, y el bucle de Python recorre 480 veces menos datos.

El recorrido con dos índices, `i` y `j`, agrupa tramos seguidos encendidos. Aunque hay un `while` dentro de otro, cada posición se visita una vez: el coste es **lineal**. Las marcas de menos de 50 ms se descartan.

**Código real** · `radiopases/cw.py`

```python
def leer_morse(ms):
    """Lectura TENTATIVA: agrupa las marcas en puntos y
    rayas. Devuelve dict con texto, wpm y confianza."""
    if len(ms) < 6:
        return {"texto": "", "wpm": None,
            "confianza": 0.0, "marcas": len(ms),
            "puntos_ms": None}
    dur = np.array([d for _, d in ms])
    cortas = dur[dur <= np.percentile(dur, 60)]
    punto = float(np.median(cortas)) if len(
        cortas) else float(np.median(dur))
    punto = min(max(punto, 0.06), 0.25)
    texto = []; letra = ""; claras = 0
    for i, (t, d) in enumerate(ms):
        r = d / punto
        if r < 1.8:
            letra += "."; claras += abs(r - 1) < 0.5
        else:
            letra += "-"; claras += abs(r - 3) < 0.9
        gap = (ms[i + 1][0]
            - (t + d)) / punto if i + 1 < len(ms) else 99
        if gap > 2.2:
            texto.append(MORSE.get(letra, "?"))
            letra = ""
            if gap > 5.5:
                texto.append(" ")
    letras = "".join(texto).strip()
    reconocidas = sum(c not in "? "
        for c in letras) / max(len([c for c in letras
            if c != " "]), 1)
    ls = [c for c in letras if c not in " ?"]
    # el ruido da casi solo E, T, I
    comunes = sum(c in "ETI" for c in ls) / max(len(ls),
        1)
    diversidad = min(1.0, len(set(ls)) / max(len(ls),
          1) * 1.6) * (1.0 if comunes < 0.4 else 0.4)
    conf = float(claras / len(ms)
        * reconocidas) * diversidad
    return {"texto": letras, "wpm": round(1.2 / punto, 1),
        "confianza": round(conf, 2), "marcas": len(ms),
        "puntos_ms": round(punto * 1000)}
```

### Análisis: estimar la unidad

1. Toma el 60 % más corto de las marcas. Allí deberían estar los puntos.
2. Su **mediana** es la unidad.
3. La encierra entre 60 y 250 ms, el intervalo razonable para esta lectura.
4. Una marca menor que 1,8 unidades es punto; si no, raya.
5. Un silencio mayor que 2,2 unidades cierra la letra; mayor que 5,5, la palabra.

Los umbrales 1,8, 2,2 y 5,5 quedan entre los valores ideales 1, 3 y 7: dejan margen a una señal irregular.

### La confianza y la trampa de la E

El comentario más sabio del archivo dice que el ruido da casi solo E, T e I.

—¿Por qué? —preguntó Vantor.

—La E es un punto. La T, una raya. La I, dos puntos. Son las letras más cortas: cualquier chasquido aislado es una de ellas.

Por eso la confianza multiplica tres cosas:

- La fracción de marcas con duración **clara**.
- La fracción de letras **reconocidas**.
- La **diversidad**, castigada si E, T e I son el 40 % o más.

Al **multiplicar**, un solo factor malo hunde el total. Es la lógica de «todo debe cumplirse».

La confianza es un indicador **heurístico** entre 0 y 1. No es la probabilidad de que el texto sea correcto.

Vantor propuso tres pruebas: un mensaje escrito sin error alguno, el mismo con el pulso un poco tembloroso, y puro azar. Antes de mirar, apuesta cuál se leerá mejor.

**Experimento** · marcas perfectas, temblorosas y al azar

```python
import numpy as np
from radiopases.cw import MORSE, leer_morse

INV = {v: k for k, v in MORSE.items()}
rng = np.random.default_rng(3)

def marcas_de(texto, u=0.1, temblor=0.0):
    t, res = 0.0, []
    for palabra in texto.split():
        for letra in palabra:
            for s in INV[letra]:
                d = u if s == "." else 3 * u
                d *= 1 + temblor * rng.normal()
                res.append((t, d))
                t += d + u
            t += 2 * u
        t += 4 * u
    return res

def ver(nombre, m):
    r = leer_morse(m)
    print(nombre)
    print("  texto    :", r["texto"])
    print("  punto ms :", r["puntos_ms"],
          " confianza:", r["confianza"])

texto = "CQ DE N0CALL"
signos = "".join(INV[c] for c in texto
                 if c != " ")
print("rayas:", signos.count("-"),
      "de", len(signos))
ver("exactas", marcas_de(texto))
ver("con temblor del 3 %",
    marcas_de(texto, temblor=0.03))

t, azar = 0.0, []
for _ in range(30):
    t += rng.exponential(0.5)
    d = float(rng.uniform(0.05, 0.12))
    azar.append((t, d)); t += d
ver("azar", azar)
```

Salida:

```text
rayas: 17 de 33
exactas
  texto    : ?H?
  punto ms : 250  confianza: 0.17
con temblor del 3 %
  texto    : CQ DE N0CALL
  punto ms : 100  confianza: 1.0
azar
  texto    : EIEI E E S EIE E E E E E EI E E E EE I
  punto ms : 73  confianza: 0.07
```

NILO releyó la primera línea dos veces. El mensaje **perfecto** se había leído mal y el tembloroso, bien.

—Explícalo —pidió Vantor—. No lo atribuyas a la mala suerte.

La deducción tiene tres pasos:

1. `cortas` reúne las duraciones menores **o iguales** que el percentil 60.
2. Aquí las rayas son más de la mitad. El percentil 60 vale exactamente lo que dura una raya. Como todas las rayas son idénticas, el «o igual» las admite **todas**.
3. `cortas` es entonces la lista completa, y su mediana es una raya. La unidad sale tres veces mayor y se recorta al tope de 250 ms.

Con una variación pequeña ya no hay empates. `cortas` contiene solo el 60 % inferior y su mediana cae cerca del percentil 30, que aquí es un punto.

—Entonces en el mundo real no ocurre.

—¿Eso lo has demostrado?

—No. He demostrado que ocurre con duraciones idénticas y que una variación aleatoria lo evitó en esta muestra. Una grabación medida a 100 puntos por segundo **redondea** las duraciones, y el redondeo fabrica empates. No sé con qué frecuencia afecta a señales reales.

El azar, por su parte, produjo una larga procesión de letras cortas y una confianza ínfima.

`N0CALL` es el indicativo de relleno.

**Código real** · `radiopases/cw.py`

```python
def analizar(x, f0):
    audio, g, d, th = compuerta(x, f0)
    ms = marcas(g, d, th)
    r = leer_morse(ms)
    r.update({"freq": f0,
          "apertura_pct": round(float((g > 0.5).mean()
              * 100), 1),
          "lista_marcas": [(round(a, 2), round(b, 2))
            for a, b in ms][:400]})
    return audio, r


def buscar(x, forzar_freq=None):
    """Detecta candidatos y los puntua con la
    regularidad del manipulado (marcas de 50-600 ms,
    una mayoria de puntos). Devuelve [(puntaje,
    audio_limpio, resultado)] ordenado. Con
    forzar_freq analiza solo esa frecuencia."""
    cands = [{"freq": float(forzar_freq), "razon": 0,
          "duty": 0}] if forzar_freq else detectar(x)
    out = []
    for c in cands:
        a, r = analizar(x, c["freq"])
        ms = r["lista_marcas"]
        if len(ms) < (6 if forzar_freq else 8):
            continue
        dur = np.array([d for _, d in ms])
        plaus = float(((dur >= 0.05)
              & (dur <= 0.6)).mean())
        gaps = np.array([ms[i + 1][0]
              - (ms[i][0] + ms[i][1])
              for i in range(len(ms) - 1)]) if len(
            ms) > 1 else np.array([1.0])
        # en morse real hay muchos huecos de 1 unidad
        cortos = float((gaps < 0.35).mean())
        puntaje = len(ms) * plaus * (0.3 + cortos) * (0.3
            + r["confianza"])
        r.update({"razon": c["razon"], "duty": c["duty"],
              "plausibles": round(plaus, 2),
              "huecos_cortos": round(cortos, 2),
              "puntaje": round(puntaje, 1)})
        out.append((puntaje, a, r))
    out.sort(key=lambda t: -t[0])
    return out
```

`buscar` puntúa cada candidato por cantidad de marcas, plausibilidad de sus duraciones, abundancia de silencios cortos y confianza. Los `0.3` sumados evitan que un solo factor en cero anule el orden entre candidatos.

Devuelve **tuplas** ordenadas de mayor a menor. Con `forzar_freq`, la persona dice dónde mirar y se exigen menos marcas. Es información extra legítima, pero también una puerta al deseo de encontrar: por eso en el orquestador ese resultado sigue siendo tentativo.

## Escena 6: El tono fugitivo

La señal del altavoz resbalaba. `cw.py` no la veía.

—¿Por qué? —preguntó Vantor.

—Porque busca energía acumulada en **una** frecuencia. Esta se reparte entre muchas.

El satélite se mueve y su Doppler cambia. Si el receptor no lo corrige, el tono en el audio se desliza. En el espectrograma ya no es una línea horizontal: es una **rampa**.

**Código real** · `radiopases/cwglide.py`

```python
import numpy as np
from scipy.signal import (stft, butter, sosfiltfilt,
    hilbert)
from .cw import MORSE, FS

# 23 Hz por bin, 10 ms por cuadro
NPERSEG, HOP = 2048, 480
DT = HOP / FS
FMIN, FMAX = 350, 2800
```

**Código real** · `radiopases/cwglide.py`

```python
def _stft(x):
    f, t, Z = stft(x, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP, padded=False)
    b = (f >= FMIN - 150) & (f <= FMAX + 150)
    return f[b], t, np.abs(Z[b])


def _blanquear(A, f):
    """Log-espectro menos su fondo por frecuencia
    (lineas fijas del equipo) y por cuadro; fuera de
    FMIN..FMAX vale 0."""
    L = np.log(A + 1e-9)
    L = L - np.median(L, 1, keepdims=True)
    L = L - np.median(L, 0, keepdims=True)
    L = np.clip(L, 0, None)
    L[(f < FMIN) | (f > FMAX)] = 0
    return L
```

### La matemática del blanqueo

Se trabaja con el **logaritmo** de la magnitud. Así dividir entre un fondo equivale a restar.

1. A cada **frecuencia** se le resta su mediana en el tiempo. Desaparecen las líneas fijas.
2. A cada **instante** se le resta su mediana entre frecuencias. Desaparecen los golpes de banda ancha.
3. Los negativos se recortan a cero.

Quedan solo las cosas que destacan **en su frecuencia y en su momento**. Es el mismo principio de los vecinos, en dos dimensiones.

## Escena 7: Buscar rectas

**Código real** · `radiopases/cwglide.py`

```python
def _rampas(L, f, i0, i1, pend=np.arange(-150, 151, 5)):
    """Mejor recta (f0, pendiente Hz/s) en la ventana
    por suma de energia blanqueada. Devuelve (z,
    f_ini, pendiente)."""
    seg = L[:, i0:i1]
    nb, n = seg.shape
    df = f[1] - f[0]
    tt = np.arange(n) * DT
    fr = np.arange(nb)
    mejor = (-1e9, 0, 0); pun = []
    for s in pend:
        idx = fr[:, None] + np.round(s * tt[None, :]
            / df).astype(int)
        ok = (idx >= 0) & (idx < nb)
        v = np.where(ok, seg[np.clip(idx, 0, nb - 1),
              np.arange(n)[None, :]], 0).sum(1) / n
        v = np.where(ok.mean(1) >= 0.9, v, 0)
        j = int(v.argmax()); pun.append(v[j])
        if v[j] > mejor[0]: mejor = (v[j], j, s)
    pun = np.array(pun)
    z = (mejor[0] - np.median(pun)) / (
        np.median(np.abs(pun - np.median(pun))) * 1.4826
        + 1e-9)
    return float(z), float(f[mejor[1]]), float(mejor[2])
```

—¿Cómo sumarías la energía de un tono que se mueve?

—Si conociera su trayectoria, sumaría a lo largo de ella.

—No la conoces. Pruébalas.

La función prueba todas las pendientes de −150 a +150 Hz por segundo, de 5 en 5, y todas las frecuencias iniciales. Para cada recta suma la energía blanqueada. La recta que coincide con el tono acumula energía en cada paso; las demás solo ruido.

Es la idea de la **transformada de Hough**: que cada recta posible reúna sus votos.

El coste es pendientes por frecuencias por instantes. La indexación de NumPy calcula todas las frecuencias iniciales a la vez, y el bucle de Python queda solo sobre las 61 pendientes.

La puntuación `z` compara el mejor resultado con el resto:

```text
 z = (mejor - mediana) / (1,4826 * MAD)
```

La **MAD** es la mediana de las desviaciones respecto a la mediana. El factor 1,4826 la hace comparable con la desviación típica en datos de distribución normal. Se usa porque los propios picos no la inflan.

## Escena 8: Seguir la cresta

Una recta es una aproximación. El tono real se curva y tiembla.

**Código real** · `radiopases/cwglide.py`

```python
def _cresta_en_banda(L, f, i0, i1, f_ini, pend,
    ancho=90.0, paso=2, pen=0.2):
    """Viterbi de la cresta dentro de +-ancho Hz de la
    recta hallada."""
    n = i1 - i0
    tt = np.arange(n) * DT
    centro = f_ini + pend * tt
    k = np.arange(len(f))
    mask = np.abs(f[:, None] - centro[None, :]) <= ancho
    S = np.where(mask, L[:, i0:i1], -1e3)
    nb = len(f)
    C = np.empty_like(S)
    P = np.zeros(S.shape, np.int32)
    C[:, 0] = S[:, 0]
    for i in range(1, n):
        best = np.full(nb, -1e18); arg = k.copy()
        for d in range(-paso, paso + 1):
            sh = np.roll(C[:, i - 1], d)
            if d > 0: sh[:d] = -1e18
            if d < 0: sh[d:] = -1e18
            sh = sh - pen * abs(d)
            m = sh > best
            best = np.where(m, sh, best)
            arg = np.where(m, k - d, arg)
        C[:, i] = best + S[:, i]; P[:, i] = arg
    j = int(C[:, -1].argmax())
    path = np.empty(n, np.int32)
    path[-1] = j
    for i in range(n - 1, 0, -1):
        j = P[j, i]; path[i - 1] = j
    return path
```

### El algoritmo de Viterbi

Se busca el camino, un punto de frecuencia por instante, que **maximice** la energía total sin dar saltos grandes.

Probar todos los caminos es imposible: con `F` frecuencias y `n` instantes hay del orden de `F^n`.

La **programación dinámica** observa que el mejor camino que llega a un punto se construye sobre el mejor camino que llegaba a uno de sus vecinos:

```text
 mejor[f][i] = energia[f][i] +
     max sobre d en {-2..2} de
         mejor[f-d][i-1] - 0,2 * |d|
```

1. **Avance:** llena la tabla y apunta de dónde vino cada máximo, en `P`.
2. **Retroceso:** desde el mejor final, sigue las anotaciones hacia atrás.

El coste cae a `F × n × 5`. La **penalización** por moverse hace que el camino prefiera la suavidad.

**Experimento** · voraz contra Viterbi

```python
import numpy as np

# filas: frecuencia, columnas: tiempo
E = np.array([[5, 5, 0, 0, 0],
              [0, 0, 5, 0, 0],
              [0, 0, 0, 5, 5],
              [0, 0, 0, 0, 0],
              [0, 0, 9, 0, 0]], float)
F, n = E.shape

voraz = E.argmax(0)
print("voraz  ", voraz.tolist())

C = E.copy()
P = np.zeros((F, n), int)
for i in range(1, n):
    for f in range(F):
        op = [(C[g, i-1] - 0.2 * abs(f - g), g)
              for g in range(F)
              if abs(f - g) <= 1]
        v, P[f, i] = max(op)
        C[f, i] = E[f, i] + v
f = int(C[:, -1].argmax())
camino = [f]
for i in range(n - 1, 0, -1):
    f = int(P[f, i]); camino.append(f)
print("viterbi", camino[::-1])
```

Salida:

```text
voraz   [0, 0, 4, 2, 2]
viterbi [0, 0, 1, 2, 2]
```

La elección **voraz** salta hacia el destello aislado. Viterbi lo ignora porque mira el camino completo. Aquí el salto máximo es 1; en la aplicación es 2.

## Escena 9: Leer la cresta

**Código real** · `radiopases/cwglide.py`

```python
def _env_db(A, path, i0):
    e = np.array([A[max(p - 1, 0):p + 2, i0 + i].max()
          for i, p in enumerate(path)])
    return 20 * np.log10((e + 1e-12)
        / (np.median(e) + 1e-12))


def _leer(e_db):
    """Umbral entre nivel bajo y alto -> marcas ->
    puntos/rayas -> texto. Devuelve (texto,
    marcas[(t0,dur)], wpm)."""
    e = np.convolve(e_db, np.ones(3) / 3, "same")
    lo, hi = np.percentile(e, 25), np.percentile(e, 90)
    on = e > (lo + hi) / 2
    runs = []; s = on[0]; n = 0; a = 0
    for i, v in enumerate(on):
        if v == s: n += 1
        else:
            runs.append((s, n * DT, a * DT))
            a = i
            s = v
            n = 1
    runs.append((s, n * DT, a * DT))
    marcas = [(a, d) for s_, d,
        a in runs if s_ and d >= 0.03]
    if len(marcas) < 6:
        return "", marcas, None
    dur = np.array([d for _, d in marcas])
    punto = float(np.median(dur[dur <= np.percentile(dur,
              60)]))
    punto = min(max(punto, 0.04), 0.25)
    txt = ""; cur = ""
    for s_, d, a in runs:
        if d < 0.03: continue
        if s_: cur += "." if d < 2.0 * punto else "-"
        elif d >= 2.0 * punto:
            if cur: txt += MORSE.get(cur, "?"); cur = ""
            if d > 4.3 * punto: txt += " "
    if cur: txt += MORSE.get(cur, "?")
    return txt.strip(), marcas, round(1.2 / punto, 1)
```

La envolvente se mide **sobre el camino**: en cada instante, el máximo entre el punto y sus dos vecinos, en decibelios respecto a su mediana. El umbral se sitúa a medio camino entre el percentil 25 y el 90.

`runs` es una **codificación por longitud de racha**: convierte una secuencia de encendido y apagado en pares de estado y duración.

**Código real** · `radiopases/cwglide.py`

```python
def _manipulado(marcas, e_db):
    """Morse real: muchas marcas de 40-600 ms, el tono
    sube del ruido y esta encendido solo parte del
    tiempo."""
    if len(marcas) < 12: return False
    d = np.array([m[1] for m in marcas])
    ok = float(((d >= 0.04) & (d <= 0.6)).mean())
    lo, hi = np.percentile(e_db, 25), np.percentile(e_db,
        90)
    duty = float((e_db > (lo + hi) / 2).mean())
    return ok > 0.8 and (hi
        - lo) > 12 and 0.15 < duty < 0.75
```

Este es el filtro de realidad. Un candidato debe tener al menos 12 marcas, más del 80 % con duración creíble, un contraste de más de 12 dB y estar encendido entre el 15 % y el 75 % del tiempo.

—¿Por qué tantas condiciones?

—Porque Viterbi **siempre** devuelve un camino. También sobre ruido puro. Y el camino que mejor pasa por el ruido está hecho de sus picos más altos.

—Guarda esa frase. Un optimizador no sabe si hay algo que encontrar.

**Código real** · `radiopases/cwglide.py`

```python
def buscar(x, ventana=10.0, paso_s=5.0, z_min=2.5,
    mov_min=40.0):
    """Lista de balizas CW cuyo tono deriva:
    {t0,t1,texto,marcas,wpm,f_ini,f_fin,\
contraste_db,_traza}.
    Si el tono es fijo, lo cubre cw.py."""
    if len(x) < FS * 10: return []
    f, t, A = _stft(x)
    L = _blanquear(A, f)
    n = A.shape[1]
    w = int(ventana / DT)
    st = int(paso_s / DT)
    hits = []
    for i0 in range(0, max(n - w // 2, 1), st):
        i1 = min(i0 + w, n)
        if i1 - i0 < w // 2: break
        z, f0, s = _rampas(L, f, i0, i1)
        if z < z_min or abs(s) * (i1 - i0) * DT < mov_min:
            continue
        path = _cresta_en_banda(L, f, i0, i1, f0, s)
        e = _env_db(A, path, i0)
        txt, marcas, wpm = _leer(e)
        if _manipulado(marcas, e): hits.append((i0, i1))
    res = []; g = []
    for h in hits:
        if g and h[0] <= g[-1][1]:
            g.append((g[-1][0], max(g[-1][1], h[1])))
        else: g.append(h)
    # fusionar ventanas contiguas
    fus = []
    for a, b in g:
        if fus and a <= fus[-1][1]:
            fus[-1] = (fus[-1][0], max(fus[-1][1], b))
        else: fus.append((a, b))
    w5 = int(5.0 / DT)
    for a, b in fus:
        # el tono puede reajustarse (cambio de sintonia):
        # se ajusta una recta cada 5 s y se pega la
        # envolvente de todos los tramos
        e_all = []; traza_t = []; traza_f = []; cont = []
        for i0 in range(a, b, w5):
            i1 = min(i0 + w5, n)
            if i1 - i0 < w5 // 2: break
            z, f0, s = _rampas(L, f, i0, i1)
            path = _cresta_en_banda(L, f, i0, i1, f0, s)
            e = _env_db(A, path, i0)
            e_all.append(e)
            traza_t.append(t[i0:i1])
            traza_f.append(f[path])
            cont.append(float(np.percentile(e,
                    90) - np.percentile(e, 25)))
        e_all = np.concatenate(e_all)
        tt = np.concatenate(traza_t)
        ff = np.concatenate(traza_f)
        txt, marcas, wpm = _leer(e_all)
        ls = [c for c in txt if c not in " ?"]
        # el ruido solo da E, T, I, N: se exige variedad
        # de letras y un contraste claro en algun tramo
        if max(cont) < 12 or len(set(ls)) < 5 or sum(c
            in "ETIN" for c in ls) > 0.65 * max(len(ls),
            1):
            continue
        res.append({"t0": round(float(t[a]), 1),
              "t1": round(float(tt[-1]), 1), "texto": txt,
              "marcas": len(marcas), "wpm": wpm,
              "f_ini": round(float(ff[:5].mean())),
              "f_fin": round(float(ff[-5:].mean())),
              "contraste_db": round(float(max(cont)), 1),
              "_traza": (tt, ff)})
    return res
```

La búsqueda tiene dos pasadas. La primera examina ventanas de 10 s que avanzan de 5 en 5 y anota las prometedoras. Las que se tocan se **fusionan**: el clásico problema de unir intervalos, que se resuelve recorriéndolos en orden.

La segunda pasada ajusta una recta cada 5 s, porque la sintonía puede cambiar, y pega las envolventes antes de leer.

El último filtro es lingüístico: al menos 5 letras distintas y no más del 65 % de E, T, I o N.

**Código real** · `radiopases/cwglide.py`

```python
def bajar_tono(x, traza, t0, t1, f_fijo=700.0,
    ancho=60.0):
    """Mezcla el tono que deriva hasta f_fijo (solo
    cambio de frecuencia) y lo filtra. Devuelve
    audio float mono en [-1,1]."""
    tt, ff = traza
    a = int(t0 * FS)
    b = int(t1 * FS)
    ts = np.arange(a, b) / FS
    fi = np.interp(ts, tt, ff)
    h = int(0.3 * FS)
    fi = np.convolve(np.pad(fi, h, mode="edge"),
        np.ones(h) / h, "same")[h:-h]
    ph = 2 * np.pi * np.cumsum(fi - f_fijo) / FS
    y = np.real(hilbert(x[a:b]) * np.exp(-1j * ph))
    y = sosfiltfilt(butter(4,
          [f_fijo - ancho, f_fijo + ancho], "band", fs=FS,
          output="sos"), y)
    return y / (np.percentile(np.abs(y),
          99.9) + 1e-12) * 0.9
```

### La matemática de enderezar un tono

Se quiere que la frecuencia variable `f(t)` pase a una fija, sin cambiar nada más.

1. La señal analítica `z(t)` representa el audio como un número complejo que gira.
2. La **fase** es la integral de la frecuencia. En digital, una suma acumulada: `cumsum`.
3. Multiplicar por `exp(-j * fase)` resta esa frecuencia.

Es un **mezclador** de frecuencia variable. El audio resultante se puede escuchar a 700 Hz.

## Escena 10: Prueba y contraprueba

Vantor pidió dos grabaciones. En una, NILO escribió morse sobre un tono que caía, dentro de ruido. La otra era solo ruido.

**Experimento** · el tono fugitivo y el control

```python
import numpy as np
from radiopases import cwglide
from radiopases.cw import MORSE, FS

INV = {v: k for k, v in MORSE.items()}
u, llave = 0.08, []
texto = "THE SATELLITE IS HERE PARIS"
for palabra in texto.split():
    for letra in palabra:
        for s in INV[letra]:
            llave += [1] * (1 if s == "."
                            else 3) + [0]
        llave += [0, 0]
    llave += [0] * 4
env = np.repeat(llave, int(u * FS)).astype(float)
env = np.r_[np.zeros(FS * 2), env,
            np.zeros(FS * 2)]
t = np.arange(len(env)) / FS
f = 1800 - 25 * t                # cae 25 Hz/s
fase = 2 * np.pi * np.cumsum(f) / FS
rng = np.random.default_rng(5)
ruido = rng.standard_normal(len(t)) * 0.2
x = env * 0.5 * np.sin(fase) + ruido

for nombre, s in (("senal", x),
                  ("solo ruido", ruido)):
    res = cwglide.buscar(s)
    print(nombre, "->", len(res), "hallazgo(s)")
    for g in res:
        print("  texto:", g["texto"])
        print("  tono:", g["f_ini"], "a",
              g["f_fin"], "Hz")
```

Salida:

```text
senal -> 1 hallazgo(s)
  texto: THE SATELLITE IS HERE PARIS
  tono: 1744 a 1388 Hz
solo ruido -> 0 hallazgo(s)
```

La señal es **sintética** y mucho más limpia que muchas reales. Además, el texto se eligió: con `CQ CQ DE N0CALL TEST`, donde las rayas pasan de la mitad, el mismo montaje no entregó ningún hallazgo, y con otros mensajes la lectura salió incompleta. `_leer` calcula la unidad del mismo modo que `leer_morse`. El control con ruido es una sola muestra: sirve para detectar un buscador que siempre encuentra, no para medir con qué frecuencia se equivoca.

> **Bitácora.** Todo detector necesita ver dos mundos: uno con la señal y otro sin ella.

## Bitácora del capítulo

- En morse, los silencios son parte del código.
- La mediana describe lo habitual; un percentil alto, los mejores momentos.
- Las frecuencias vecinas estiman el ruido que no puede medirse.
- Limpiar no es sintetizar.
- El ruido «escribe» letras cortas.
- Sumar sobre muchas rectas concentra una señal que se mueve.
- La programación dinámica evita recalcular caminos.
- Un optimizador siempre entrega algo.

### Cuaderno de deudas

9. La estimación de la duración del punto puede tomar una raya cuando las rayas son mayoría y hay duraciones empatadas. **Reproducido** con marcas sintéticas. Una alternativa a estudiar es separar las duraciones en dos grupos en vez de usar un percentil fijo.

### Ejercicios del aprendiz

1. ¿Cuánto dura un punto a 12 palabras por minuto?
2. ¿Por qué sube la confianza al exigir variedad de letras?

Primera: 0,1 s. Segunda: porque la monotonía de letras cortas es la huella típica del ruido; descartarla elimina muchas lecturas falsas.

## Epílogo del capítulo

—He leído letras que se escondían moviéndose —dijo NILO.

—Ahora leerás algo que se esconde de otra manera. —Vantor puso un chirrido regular, como un metrónomo de grillo—. Dentro hay una fotografía.

# Capítulo 7: La imagen escondida en el ruido

## Escena 1: Una fotografía que suena

El chirrido duraba treinta y seis segundos. Después callaba.

—Dices que hay una fotografía —protestó NILO—. Yo recibo un solo número cada vez. Una foto tiene dos dimensiones.

—Cuando lees un libro, ¿cuántas letras miras a la vez?

—Una tras otra. Los saltos de línea reconstruyen la página.

—Pues busca los saltos de línea.

**SSTV**, televisión de barrido lento, envía una imagen **por líneas**, convirtiendo el brillo en tono. La Estación Espacial Internacional la ha usado en eventos educativos. RadioPases entiende un modo llamado **Robot 36**.

### La anatomía de una línea

**Código real** · `radiopases/sstv.py`

```python
"""Deteccion y decodificacion automatica de imagenes
SSTV Robot 36 (ISS / ARISS) desde el audio de un
radio FM.

Robot 36: 240 lineas de 150 ms. Cada linea:
sincronismo 9 ms a 1200 Hz, porche 3 ms a 1500 Hz,
luminancia 88 ms (1500 Hz = negro, 2300 Hz =
blanco), separador 4,5 ms (1500 Hz en lineas pares,
2300 Hz en impares), porche 1,5 ms a 1900 Hz y croma
44 ms (R-Y en pares, B-Y en impares)."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter
from scipy.signal import butter, hilbert, sosfiltfilt

FS = 48000
T_SYNC, T_PORCH, T_Y, T_SEP, T_PORCH2, T_C = (0.009,
    0.003, 0.088, 0.0045, 0.0015, 0.044)
```

Cada línea dura 150 ms:

1. **Sincronismo:** 9 ms a 1200 Hz.
2. **Porche:** 3 ms a 1500 Hz.
3. **Luminancia:** 88 ms. 1500 Hz es negro y 2300 Hz blanco.
4. **Separador:** 4,5 ms; su tono dice qué color viene.
5. **Segundo porche:** 1,5 ms.
6. **Croma:** 44 ms de información de color.

La suma da exactamente 150 ms. Por 240 líneas, 36 segundos.

El tono de sincronismo, 1200 Hz, está **por debajo** de cualquier tono de imagen. Es una señal que no puede confundirse con el contenido.

**Código real** · `radiopases/sstv.py`

```python
LINEAS, P_NOM = 240, 0.150
_SOS = butter(6, [1000, 2600], btype="band", fs=FS,
    output="sos")
```

El filtro se diseña **una vez**, al importar, y se reutiliza.

## Escena 2: Leer la frecuencia instante a instante

**Código real** · `radiopases/sstv.py`

```python
def frecuencia_instantanea(x):
    s = sosfiltfilt(_SOS, x)
    z = hilbert(s)
    amp2 = np.abs(z[1:]) ** 2
    fi = np.diff(np.unwrap(np.angle(z))) * FS / (2
        * np.pi)
    k = np.ones(24)
    return np.convolve(fi * amp2, k,
        "same") / (np.convolve(amp2, k, "same") + 1e-20)
```

### La matemática de la frecuencia instantánea

1. La transformada de Hilbert crea la señal analítica `z`, un número complejo que gira.
2. `np.angle` da su ángulo, la **fase**. `unwrap` deshace los saltos de una vuelta completa.
3. La **frecuencia es la velocidad de giro**:

```text
 f = (cambio de fase) / (2 * pi) * FS
```

La última línea hace un **promedio ponderado por potencia**, sobre 24 muestras, medio milisegundo:

```text
 f_suave = suma(f * A²) / suma(A²)
```

Cuando la amplitud cae casi a cero, la fase se vuelve loca. Al ponderar por la potencia, esos instantes dudosos casi no votan.

## Escena 3: Encontrar el latido

**Código real** · `radiopases/sstv.py`

```python
def _indicador(fi):
    ind = (fi < 1350).astype("f8"); n = int(T_SYNC * FS)
    return np.convolve(ind, np.ones(n) / n, "same")
```

Se crea una señal de ceros y unos: ¿está la frecuencia por debajo de 1350 Hz? Luego se suaviza con una ventana igual a la duración del sincronismo.

—Con ruido —dijo NILO— esa señal vale uno muchas veces. No puedo distinguir un pulso verdadero.

—Uno solo, no. Pero tienes doscientos cuarenta, y sabes cada cuánto llegan.

### El plegado de fase

**Código real** · `radiopases/sstv.py`

```python
def _plegar(ind, periodos, celdas=600):
    t = np.arange(len(ind)) / FS
    mejor = (-1.0, P_NOM, 0, None)
    for P in periodos:
        fase = ((t % P) / P * celdas).astype(int)
        perfil = np.bincount(fase, weights=ind,
            minlength=celdas) / np.maximum(
            np.bincount(fase, minlength=celdas), 1)
        z = (perfil.max() - perfil.mean()) / (perfil.std()
            + 1e-9)
        if z > mejor[0]:
            mejor = (z, P, int(perfil.argmax()), perfil)
    return mejor
```

Imagina que enrollas la grabación en un cilindro cuya circunferencia mide 150 ms. Cada vuelta es una línea. Si hay un pulso periódico, cae **siempre en el mismo lado** del cilindro y se acumula. El ruido cae en cualquier parte y se reparte.

- `t % P` es el resto: en qué punto de la vuelta está cada instante.
- Eso se convierte en una de 600 **celdas**, de 0,25 ms cada una.
- `np.bincount` suma por celda; dividido entre la cuenta, da el promedio.
- La puntuación `z` mide cuánto sobresale la celda mayor.

Esta técnica se llama **plegado de época** y la usan los astrónomos con los púlsares.

Se prueban varios periodos porque los relojes del emisor y del grabador no son idénticos. Una diferencia pequeña, acumulada en cientos de vueltas, esparce el pico.

**Experimento** · promediar con periodo bueno y malo

```python
import numpy as np

rng = np.random.default_rng(2)
fs, P = 1000, 0.150
t = np.arange(36 * fs) / fs
pulso = ((t % P) < 0.009).astype(float)
x = 0.5 * pulso + rng.standard_normal(len(t))
x = np.convolve(x, np.ones(9) / 9, "same")

for periodo in (0.150, 0.1503, 0.152, 0.170):
    celda = ((t % periodo) / periodo * 150
             ).astype(int)
    perfil = (np.bincount(celda, x, 150)
              / np.bincount(celda, minlength=150))
    z = (perfil.max() - perfil.mean())
    z /= perfil.std()
    print(f"periodo {periodo * 1000:6.1f} ms"
          f"  z = {z:.1f}")
```

Salida:

```text
periodo  150.0 ms  z = 4.5
periodo  150.3 ms  z = 2.1
periodo  152.0 ms  z = 2.2
periodo  170.0 ms  z = 2.2
```

En cada muestra, el pulso era la mitad de la desviación del ruido. Igual que la aplicación, el programa suaviza con una ventana del ancho del pulso y luego pliega. Compara la puntuación del periodo correcto con las demás.

**Código real** · `radiopases/sstv.py`

```python
def ventanas_z(x, ventana=12.0, paso=3.0, progreso=None):
    """Puntuacion de 'huella Robot 36' por ventana:
    [(t0, t1, z)]. El ruido da z<3.8; SSTV da
    4.4-4.9."""
    n = len(x) / FS; pts = []; t = 0.0
    periodos = np.linspace(P_NOM - 0.00045,
        P_NOM + 0.00045, 7)
    while t + 4 <= n:
        a = int(t * FS)
        b = min(len(x), int((t + ventana) * FS))
        if b - a < 4 * FS:
            break
        fi = frecuencia_instantanea(x[a:b])
        z = _plegar(_indicador(fi), periodos)[0]
        pts.append((t, t + (b - a) / FS, float(z)))
        if progreso:
            progreso(t / n)
        t += paso
    return pts


def detectar(x, ventana=12.0, paso=4.0, umbral=4.2,
    progreso=None):
    """Tramos con la huella del sincronismo de Robot 36
    (pulso de 1200 Hz cada 150 ms). Devuelve [(t0,
    t1, z_max)]."""
    segs = []; actual = None
    for t0, t1, z in ventanas_z(x, ventana, paso,
        progreso):
        if z >= umbral:
            if actual and t0 <= actual[1] + 0.01:
                actual[1] = t1
                actual[2] = max(actual[2], z)
            else:
                actual = [t0, t1, z]; segs.append(actual)
    return [(a, b, c) for a, b, c in segs]
```

La detección recorre ventanas de 12 s y fusiona las que superan el umbral y se tocan. El comentario del código anota lo medido durante su ajuste: el ruido quedaba por debajo de 3,8 y SSTV entre 4,4 y 4,9; el umbral 4,2 vive en medio. Son cifras de las pruebas del autor, no una ley.

Un detalle de lectura: `segs.append(actual)` guarda la **misma lista** que luego se modifica. Al alargar `actual`, cambia el elemento guardado. Es el `b = a` del capítulo 1, usado a propósito. Por eso el final convierte cada una en tupla.

## Escena 4: Revelar la imagen

**Código real** · `radiopases/sstv.py`

```python
def _muestrear(fi, ta, tb, n):
    bordes = np.linspace(ta, tb, n + 1) * FS
    c = np.concatenate(([0.0], np.cumsum(fi)))
    i0 = np.clip(bordes[:-1].astype(int), 0, len(fi))
    i1 = np.clip(np.maximum(bordes[1:].astype(int),
          i0 + 1), 0, len(fi))
    return (c[i1] - c[i0]) / np.maximum(i1 - i0, 1)


def _a_nivel(f):
    return np.clip((f - 1500) / 800 * 255, 0, 255)


def _calidad_lineas(fi, t_sync, P):
    n = int((len(fi) / FS - t_sync) / P)
    q = np.zeros(max(n, 0))
    for k in range(n):
        ts = t_sync + k * P
        if ts < 0:
            continue
        s = fi[int(ts * FS):int((ts + T_SYNC) * FS)]
        q[k] = np.mean(s < 1350) if len(s) else 0
    return q
```

### Dos ideas elegantes

`_muestrear` divide un intervalo en `n` tramos y calcula el promedio de cada uno. Usa una **suma acumulada**:

```text
 suma de a hasta b = C[b] - C[a]
```

Con `C` calculada una vez, cada promedio cuesta dos lecturas, sin importar el tamaño del tramo.

`_a_nivel` es una **interpolación lineal**: 1500 Hz da 0 y 2300 Hz da 255.

`_calidad_lineas` pregunta, para cada línea, qué fracción de su sincronismo estuvo realmente abajo. Cada línea recibe una nota entre 0 y 1.

**Código real** · `radiopases/sstv.py`

```python
def decodificar_tramo(x, t0, t1, relleno=1.5):
    """Decodifica UNA imagen cuyo final cae dentro de
    [t0, t1] (segundos del audio). Devuelve dict o
    None."""
    a0 = max(0.0, t0 - relleno)
    a1 = min(len(x) / FS, t1 + relleno)
    xs = x[int(a0 * FS):int(a1 * FS)]
    fi = frecuencia_instantanea(xs)
    z, P, celda, perfil = _plegar(_indicador(fi),
        np.linspace(P_NOM - 0.0004, P_NOM + 0.0004, 81))
    t_sync = (celda + 0.5) / 600 * P - T_SYNC / 2
    q = _calidad_lineas(fi, t_sync, P)
    if len(q) < 20:
        return None
    qs = np.convolve(q, np.ones(5) / 5, "same")
    buenas = np.flatnonzero(qs > 0.4)
    if len(buenas) < 12:
        return None
    n_ult = int(buenas[-1])
    n_pri = max(0, n_ult - LINEAS + 1)
    n_ult = min(n_ult, len(q) - 2)
    Y = np.zeros((LINEAS, 320))
    Cc = np.zeros((LINEAS, 160))
    sep = np.zeros(LINEAS)
    cal = np.zeros(LINEAS)
    for j in range(LINEAS):
        n = n_ult - (LINEAS - 1) + j
        ts = t_sync + n * P
        if n < 0 or ts < 0 or ts + P > len(fi) / FS:
            continue
        Y[j] = _muestrear(fi, ts + T_SYNC + T_PORCH,
            ts + T_SYNC + T_PORCH + T_Y, 320)
        t1_ = ts + T_SYNC + T_PORCH + T_Y
        i0 = int((t1_ + 0.0008) * FS)
        sep[j] = np.median(
            fi[i0:max(int((t1_ + T_SEP - 0.0008) * FS),
                i0 + 1)])
        Cc[j] = _muestrear(fi, t1_ + T_SEP + T_PORCH2,
            t1_ + T_SEP + T_PORCH2 + T_C, 160)
        cal[j] = q[n]
    idx = np.arange(LINEAS)
    score0 = np.sum(cal * (sep - 1900)
        * np.where(idx % 2 == 0, -1, 1))
    par0 = 0 if score0 >= 0 else 1
    Yn = _a_nivel(Y)
    Cn = _a_nivel(Cc)
    rgb = np.zeros((LINEAS, 320, 3))
    for k in range(LINEAS):
        es_ry = (k - par0) % 2 == 0
        otro = k + 1 if k + 1 < LINEAS else k - 1
        ry, by = (Cn[k],
            Cn[otro]) if es_ry else (Cn[otro], Cn[k])
        cr = np.repeat(ry, 2) - 128
        cb = np.repeat(by, 2) - 128
        rgb[k, :, 0] = Yn[k] + 1.402 * cr
        rgb[k, :, 1] = Yn[k] - 0.344 * cb - 0.714 * cr
        rgb[k, :, 2] = Yn[k] + 1.772 * cb
    rgb = np.clip(rgb, 0, 255).astype("u1")
    gris = np.clip(Yn, 0, 255).astype("u1")
    t_fin = a0 + t_sync + (n_ult + 1) * P
    return {"rgb": rgb, "gris": gris, "calidad": cal,
        "periodo_ms": P * 1000, "z": float(z),
        "t_inicio": t_fin - LINEAS * P, "t_fin": t_fin,
        "lineas_ok": int((cal > 0.6).sum()),
        "lineas_parciales": int(((cal > 0.3)
            & (cal <= 0.6)).sum())}
```

La reconstrucción, por pasos:

1. Recorta el tramo con un margen.
2. Ajusta el periodo con 81 candidatos, mucho más finos que en la detección. Primero rápido y grueso, luego fino.
3. La celda del pico fija la **fase**: dónde empieza cada línea.
4. Busca la **última** línea buena y cuenta 240 hacia atrás.
5. Muestrea 320 puntos de brillo y 160 de color.
6. Decide la paridad.
7. Combina y convierte a color.

### ¿Cuál línea es par?

Las líneas pares llevan el color rojo y las impares el azul. Si empiezas a contar en la línea equivocada, los colores se **intercambian**.

El separador lo dice: 1500 Hz en pares y 2300 Hz en impares. Pero cada medida es ruidosa. Así que **votan las 240**:

```text
 voto = calidad * (tono - 1900) * (+1 o -1)
```

1900 es el punto medio. El signo alterna según la paridad supuesta. La calidad hace que las líneas buenas pesen más. El signo de la suma decide.

### La matemática del color

El brillo `Y` y dos diferencias de color:

```text
 R = Y + 1,402 * cr
 G = Y - 0,344 * cb - 0,714 * cr
 B = Y + 1,772 * cb
```

donde `cr` y `cb` se miden desde el centro, 128. El ojo distingue mejor el detalle en el brillo que en el color. Por eso Robot 36 envía brillo en todas las líneas con 320 puntos, y de cada color la mitad de líneas y de puntos. `np.repeat` duplica la croma en horizontal, y cada línea **toma prestada** de su vecina la componente que le falta.

La función entrega **una** imagen. Si un tramo detectado contuviera dos seguidas, sin pausa que las separe, solo se reconstruiría la que termina al final. Es una consecuencia del diseño que conviene conocer.

## Escena 5: Reparar sin mentir

**Código real** · `radiopases/sstv.py`

```python
def reparar(rgb, calidad, umbral=0.6, maximo=14):
    """Rellena las lineas con mal sincronismo
    interpolando entre las vecinas buenas (solo para
    publicar)."""
    out = rgb.astype("f4")
    buenas = np.flatnonzero(calidad >= umbral)
    n = 0
    for l in np.flatnonzero(calidad < umbral):
        a = buenas[buenas < l]; b = buenas[buenas > l]
        if len(a) and len(b) and b[0] - a[-1] <= maximo:
            w = (l - a[-1]) / (b[0] - a[-1])
            out[l] = (1 - w) * rgb[a[-1]] + w * rgb[b[0]]
            n += 1
    return out.clip(0, 255).astype("u1"), n
```

—Interpolar una línea perdida es inventar —acusó NILO.

—Es estimar. La pregunta es si lo dices.

La reparación tiene límites a la vista:

- Solo líneas con nota baja.
- Solo si hay líneas buenas **arriba y abajo**.
- Solo si el hueco mide 14 o menos.
- Devuelve **cuántas** reparó.

El peso `w` mezcla las dos vecinas según la distancia. La docstring dice «solo para publicar»: la medida de calidad se toma sobre la imagen sin reparar.

**Código real** · `radiopases/sstv.py`

```python
def mejorar_color(rgb_rep):
    """Mediana en la luminancia y suavizado de la croma
    (el color de SSTV llega con mas ruido que el
    brillo)."""
    im = Image.fromarray(
        np.array(Image.fromarray(rgb_rep).resize((960,
              720), Image.NEAREST))).convert("YCbCr")
    a = np.array(im).astype("f4")
    a[..., 0] = median_filter(a[..., 0], size=(3, 3))
    for c in (1, 2):
        a[..., c] = gaussian_filter(median_filter(a[...,
                c], size=(9, 5)), (2, 1.5))
    a[..., 0] = np.clip((a[..., 0] - 12) * 1.08, 0, 255)
    return np.array(Image.fromarray(a.clip(0,
            255).astype("u1"), "YCbCr").convert("RGB"))


def mejorar_gris(gris):
    g = np.array(Image.fromarray(gris).resize((960, 720),
          Image.NEAREST)).astype("f4")
    b = gaussian_filter(median_filter(g, size=(3, 9)),
        (3, 2.0))
    lo, hi = np.percentile(b, 3), np.percentile(b, 99.7)
    return (np.clip((b - lo) / (hi - lo + 1e-6), 0,
          1) * 255).astype("u1")
```

El **filtro de mediana** sustituye cada punto por la mediana de su entorno. Elimina motas aisladas conservando bordes mejor que un promedio. La **gaussiana** suaviza. La croma recibe un filtrado más fuerte que el brillo, porque llega con más ruido y el ojo tolera mejor su borrosidad.

**Código real** · `radiopases/sstv.py`

```python
def guardar_imagenes(res, carpeta, prefijo):
    """Escribe PNG: original 640x480 (para ARISS),
    color grande, gris, reparada, mejorada. Devuelve
    rutas y metricas."""
    carpeta.mkdir(parents=True, exist_ok=True)
    rgb, cal = res["rgb"], res["calidad"]
    big = lambda a: Image.fromarray(a).resize((960, 720),
        Image.NEAREST)
    rep, nrep = reparar(rgb, cal)
    pct = res["lineas_ok"] / LINEAS
    f = {"original_640": carpeta
        / f"{prefijo}_original_640x480.png",
        "color": carpeta / f"{prefijo}_color.png",
        "gris": carpeta / f"{prefijo}_gris.png",
        "reparada_640": carpeta
        / f"{prefijo}_reparada_640x480.png",
        "mejorada_640": carpeta
        / f"{prefijo}_mejorada_640x480.png"}
    Image.fromarray(rgb).resize((640, 480),
        Image.LANCZOS).save(f["original_640"])
    big(rgb).save(f["color"])
    big(res["gris"]).save(f["gris"])
    Image.fromarray(rep).resize((640, 480),
        Image.LANCZOS).save(f["reparada_640"])
    if pct >= 0.5:
        Image.fromarray(mejorar_color(rep)).resize((640,
              480), Image.LANCZOS).save(f["mejorada_640"])
        f["publicar"] = f["mejorada_640"]
    # senal debil: el color es ruido; se publica en blanco
    # y negro filtrado
    else:
        Image.fromarray(mejorar_gris(res["gris"])).resize(
            (640, 480), Image.LANCZOS).save(
            f["mejorada_640"])
        f["publicar"] = f["mejorada_640"]
    np.save(carpeta / f"{prefijo}_calidad.npy", cal)
    return {k: str(v) for k, v in f.items()}, nrep


def clasificar(pct):
    if pct >= 0.85: return "casi completa"
    if pct >= 0.5: return "parcial"
    return "debil"
```

Se guardan **varias versiones**: la original sin retocar, una grande, una en gris, la reparada y la mejorada. La evidencia nunca se sustituye por su versión bonita.

Cuando menos de la mitad de las líneas son buenas, la imagen para publicar sale en **blanco y negro**: el comentario dice por qué, el color sería ruido.

`np.save` conserva la nota de cada línea. Con ella, otra persona puede auditar qué partes eran sólidas.

## Escena 6: El experimento completo

—No me creo un decodificador que solo he leído —dijo Vantor—. Fabrica una transmisión con una imagen que conozcas. Luego pídele que la recupere.

NILO escribió el emisor: barras verticales de brillo, sin color, y encima un poco de ruido.

**Experimento** · un emisor de juguete y la app

```python
import numpy as np
from radiopases import sstv

FS = sstv.FS
BARRAS = np.repeat(
    np.array([20, 70, 120, 170, 220, 120, 70,
              20]), 40).astype(float)

def hz(nivel):
    return 1500 + nivel / 255 * 800

partes = []          # (frecuencia, segundos)
for k in range(240):
    sep = 1500 if k % 2 == 0 else 2300
    partes += [(1200, .009), (1500, .003)]
    partes += [(hz(v), .088 / 320)
               for v in BARRAS]
    partes += [(sep, .0045), (1900, .0015),
               (hz(128), .044)]
fines = np.cumsum([d for _, d in partes])
t = np.arange(int(fines[-1] * FS)) / FS
frec = np.array([f for f, _ in partes])[
    np.searchsorted(fines, t, side="right")
    .clip(0, len(partes) - 1)]
senal = 0.5 * np.sin(
    2 * np.pi * np.cumsum(frec) / FS)

rng = np.random.default_rng(4)
hueco = np.zeros(FS * 6)
x = np.r_[hueco, senal, hueco]
x = x + rng.standard_normal(len(x)) * 0.08
tramos = sstv.detectar(x)
print("tramos con huella:", len(tramos))
r = sstv.decodificar_tramo(
    x, tramos[0][0], tramos[0][1])
print("lineas claras:", r["lineas_ok"], "/ 240")
print(f"periodo: {r['periodo_ms']:.2f} ms")
print(f"inicio: {r['t_inicio']:.2f} s")
real = BARRAS[20::40]
leido = r["gris"][:, 20::40].mean(0)
print("enviado", real.astype(int).tolist())
print("leido  ", leido.round().astype(int)
      .tolist())

ruido = rng.standard_normal(FS * 48) * 0.3
print("control de ruido:",
      len(sstv.detectar(ruido)), "tramos")
```

Salida:

```text
tramos con huella: 1
lineas claras: 239 / 240
periodo: 150.00 ms
inicio: 6.15 s
enviado [20, 70, 120, 170, 220, 120, 70, 20]
leido   [20, 69, 119, 169, 219, 120, 70, 20]
control de ruido: 0 tramos
```

Los niveles leídos coinciden casi punto por punto con los enviados, y el control de ruido no produjo nada. Vantor, sin embargo, señaló otra línea.

—¿En qué segundo empezaste a transmitir?

—En el 6,00. La aplicación dice 6,15.

—La diferencia es de 150 milisegundos. ¿Te suena la cifra?

—Es exactamente **una línea**.

NILO siguió el rastro. La imagen terminaba en el segundo 42,0. Las dos últimas líneas verdaderas tenían nota 0,98; las tres siguientes, ya de puro ruido, notas pequeñas pero no nulas. El código suaviza las notas de **cinco en cinco** y llama buena a la media mayor que 0,4. Para la primera línea que sigue al final, la ventana contiene dos líneas excelentes y tres de ruido. Dos excelentes aportan unos 0,39; basta una pizca más para cruzar el umbral.

El decodificador tomó esa línea de ruido como la última y contó 240 hacia atrás. Por eso la imagen **pierde su primera línea** y gana una falsa al final: 239 de 240 claras. En una variante del experimento con muy poco ruido, el corrimiento fue de dos líneas.

Una corrección posible, que **no está** en la versión 7.4, sería usar el suavizado para localizar el final y después retroceder hasta la última línea cuya nota **sin suavizar** supere el umbral.

Este emisor es **ideal**: relojes perfectos, sin desvanecimientos ni Doppler. Demuestra que las piezas encajan. No dice cómo se comportará con una señal débil de verdad.

## Bitácora del capítulo

- Una imagen puede viajar como una secuencia, si hay marcas de línea.
- La frecuencia es la velocidad de giro de la fase.
- Ponderar por potencia silencia los instantes dudosos.
- Plegar por el periodo suma lo periódico y reparte el ruido.
- Una suma acumulada da promedios de cualquier tramo al instante.
- Cuando un voto es débil, que voten todos, con pesos.
- Estimar es legítimo si se declara y se limita.
- Un decodificador se prueba con una entrada de respuesta conocida y con ruido.

### Cuaderno de deudas

10. El final de una imagen SSTV puede situarse una línea o dos más tarde de lo real, con lo que se pierden las primeras. **Reproducido** con una transmisión sintética. No se ha medido en grabaciones reales.
11. Si un tramo contiene dos imágenes seguidas, solo se reconstruye la que termina al final. **Deducido del código.**

### Ejercicios del aprendiz

1. ¿Cuántos segundos dura una imagen Robot 36 completa?
2. Si el periodo estimado tuviera un error de 0,05 ms, ¿cuánto se desplazaría la última línea respecto a la primera?

Primera: 240 × 0,150 = 36 s. Segunda: 239 × 0,05 = unos 12 ms, más que todo el sincronismo. Por eso se ajusta el periodo con tanta finura.

## Epílogo del capítulo

La siguiente grabación traía algo que ningún reglamento describía: una serie de notas, como una caja de música.

—Una melodía —dijo NILO—. No hay sincronismo, ni diccionario, ni suma de control.

—¿Y cómo sabrás que no la estás imaginando?

—Tendré que saber describir a todos sus **impostores**.

# Capítulo 8: El canto y sus impostores

## Escena 1: La caja de música

Algunos satélites transmiten, como baliza, una secuencia de notas.

—Define melodía de manera que una máquina pueda aplicarlo —pidió Vantor.

—Sonidos de distinta altura.

—Una sirena cumple eso.

—Sonidos **estables**, de distinta altura, uno tras otro.

—Un transmisor digital que salta entre dos tonos también.

NILO tardó en aceptar lo que venía: definir lo que se busca sería la parte corta. La larga sería describir todo lo que se le parece.

## Escena 2: Los picos

**Código real** · `radiopases/melodia.py`

```python
"""Melodias de baliza (secuencias de notas cortas, p.
ej. Replicator-2): deteccion, recorte, limpieza y
espectrograma. No sintetiza nada: solo filtra, resta
ruido y amplifica el audio recibido."""
import subprocess, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.ndimage import (uniform_filter,
    uniform_filter1d, median_filter)
from scipy.signal import stft, istft, butter, sosfiltfilt
from . import config as C

FS = 48000
FMIN, FMAX = 280, 2600
# 85 ms de ventana, 10,7 ms de paso
```

**Código real** · `radiopases/melodia.py`

```python
def _picos(x):
    """Por cuadro: frecuencia del pico mas prominente
    en FMIN..FMAX y su prominencia (dB sobre la
    mediana local)."""
    f, t, Z = stft(x, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP, padded=False)
    P = np.abs(Z) ** 2 + 1e-18
    b = (f >= FMIN) & (f <= FMAX)
    fb = f[b]
    Pb = 10 * np.log10(P[b])
    # ~ +-1,3 kHz... (61 bins * 11,7 Hz = 715 Hz)
    fondo = median_filter(Pb, size=(61, 1))
    prom = Pb - fondo; k = prom.argmax(0)
    return t, fb[k], prom[k, np.arange(len(t))]
```

La **STFT**, transformada de Fourier de tiempo corto, es la base del espectrograma. Con 4096 muestras, cada casilla mide unos 11,7 Hz y la ventana 85 ms.

En cada instante se busca el pico más **prominente**: no el más fuerte, sino el que más sobresale de su fondo local. El fondo se estima con un filtro de mediana a lo largo de la frecuencia, de 61 casillas, unos 715 Hz. Un tono estrecho casi no altera esa mediana; una joroba ancha de ruido sí.

La indexación `prom[k, np.arange(len(t))]` toma, en cada columna, la fila ganadora. Es una selección **sin bucle**.

## Escena 3: De picos a notas

**Código real** · `radiopases/melodia.py`

```python
def detectar(x, umbral_db=14.0, min_nota=0.10, hueco=2.0,
    min_notas=4, min_alturas=3, relajar=True):
    """Melodias de baliza. Primero con el umbral
    normal; si no hay ninguna, repite con un umbral
    mas bajo (senal debil o al borde del filtro del
    radio) pero con 6 notas minimo. Siempre descarta
    barridos, escalones periodicos y tonos con una
    sola altura."""
    out = _detectar(x, umbral_db, min_nota, hueco,
        min_notas, min_alturas)
    for m in out:
        m["sensibilidad"] = "normal"
    if not out and relajar:
        out = _detectar(x, 10.0, min_nota, hueco, 6,
            min_alturas)
        for m in out:
            m["sensibilidad"] = "alta (senal debil)"
    return out
```

Dos intentos: primero estricto; si no hay nada, uno más sensible, con un umbral de 10 dB en lugar de 14, pero exigiendo **más notas**.

—Fíjate en el intercambio —dijo Vantor—. ¿Qué se relaja y qué se endurece?

—Cada nota puede ser más débil, y se pide una coincidencia más larga.

—Así se baja una barrera sin quedarse sin barreras. Y el resultado queda **etiquetado** como de sensibilidad alta.

**Código real** · `radiopases/melodia.py`

```python
def _detectar(x, umbral_db, min_nota, hueco, min_notas,
    min_alturas):
    """Devuelve [{t0,t1,notas:[(t0,t1,hz)], alturas}]
    ordenadas en el tiempo."""
    t, hz, prom = _picos(x); fuerte = prom > umbral_db
    notas = []; i = 0; n = len(t)
    while i < n:
        if not fuerte[i]:
            i += 1; continue
        j = i
        # misma altura (< ~3 %)
        while j + 1 < n and fuerte[j + 1] and abs(
            np.log2(hz[j + 1] / hz[i])) < 0.05:
            j += 1
        dur = t[j] - t[i] + HOP / FS
        # tonos fijos > 2,5 s son portadoras/equipo, no
        # notas
        if min_nota <= dur <= 2.5:
            notas.append((float(t[i]),
                  float(t[j] + HOP / FS),
                  float(np.median(hz[i:j + 1]))))
        i = j + 1
    grupos = []; cur = []
    for nt in notas:
        if cur and nt[0] - cur[-1][1] > hueco:
            grupos.append(cur); cur = []
        cur.append(nt)
    if cur:
        grupos.append(cur)
    out = []
    for g in grupos:
        # pitidos agudos sueltos (restos de otra senal) no
        # deben tumbar una melodia
        bajas = [n_ for n_ in g if n_[2] <= 1300]
        # si los agudos son pocos se descartan; si son
        # muchos (voz, datos, SSTV) el grupo se rechaza
        if len(bajas) >= 0.75 * len(g) and bajas:
            g = bajas
        alturas = len({int(round(12 * np.log2(h / 440.0)))
              for _, _, h in g})
        dur_n = [b - a for a, b, _ in g]
        ritmo = sum(dur_n) / max(g[-1][1] - g[0][0], 1e-6)
        # una melodia de baliza: notas sostenidas (>= 0,2
        # s), poco silencio entre ellas y graves/medias
        # (voz, SSTV y datos dan notas cortas, dispersas o
        # agudas)
        if (len(g) >= min_notas and alturas >= min_alturas
            and np.median(dur_n) >= 0.2 and ritmo >= 0.5
            and max(h for *_, h in g) <= 1300
            and not _artefacto(g)):
            out.append({"t0": round(g[0][0], 2),
                  "t1": round(g[-1][1], 2),
                  "n_notas": len(g), "alturas": alturas,
                  "notas": [(round(a, 2), round(b, 2),
                      round(h)) for a, b, h in g]})
    return out
```

### Análisis del proceso

**Paso 1, formar notas.** Se agrupan cuadros seguidos cuya frecuencia no se aparte más de un 3 % de la primera. La condición usa logaritmo en base 2 porque el oído y la música miden proporciones. Se guardan las de 0,1 a 2,5 s; un tono más largo es una portadora.

**Paso 2, formar grupos.** Un silencio de más de 2 s separa dos grupos.

**Paso 3, juzgar cada grupo.**

### La matemática de los semitonos

Cada octava duplica la frecuencia y tiene 12 semitonos:

```text
 semitonos = 12 * log2(f / 440)
```

Redondeado, identifica la nota. El conjunto `{...}` elimina repetidas, y su tamaño es el número de **alturas distintas**.

Para ser aceptado, un grupo necesita:

- Al menos 4 notas y 3 alturas.
- Duración mediana de nota de 0,2 s o más.
- Que las notas llenen al menos la mitad del tiempo total.
- Ninguna por encima de 1300 Hz.
- No ser un **artefacto**.

El comentario explica contra quién va cada criterio: la voz, las imágenes y los datos dan notas cortas, dispersas o agudas.

Antes hay un indulto: si al menos tres de cada cuatro notas son graves, los pocos pitidos agudos se quitan en lugar de rechazar todo.

## Escena 4: El retrato de los impostores

**Código real** · `radiopases/melodia.py`

```python
def _artefacto(g):
    """True si el grupo de notas NO es una melodia:
    barrido monotono (tono que sube o baja, p. ej.
    una portadora fija vista a traves de la
    correccion Doppler), escalones periodicos
    (Doppler por software cada 2 s) o una sola
    altura dominante (portadora con parpadeo)."""
    hz = [h for *_, h in g]; n = len(hz)
    # una melodia recorre al menos ~4-5 semitonos; una
    # portadora con deriva no
    if 12 * np.log2(max(hz) / min(hz)) < 4.5:
        return True
    pasos = [np.sign(hz[i + 1] - hz[i])
        for i in range(n - 1) if hz[i + 1] != hz[i]]
    if len(pasos) >= 3 and abs(sum(pasos)) >= 0.8 * len(
        pasos):
        return True
    if n >= 6 and max(hz.count(h)
        for h in set(hz)) >= 0.6 * n:
        return True
    ini = np.array([a for a, _, _ in g])
    cuentas = np.histogram(np.mod(ini, 2.0), bins=20,
        range=(0, 2.0))[0]
    cuentas = np.r_[cuentas, cuentas[:1]]
    juntas = max(cuentas[i] + cuentas[i + 1]
        for i in range(20))
    # varias notas que empiezan siempre en la misma fase
    # de un ciclo de 2 s
    if n >= 8 and juntas >= 5 and juntas >= 0.15 * n:
        return True
    return False
```

Cada condición es un impostor con nombre:

1. **El rango estrecho.** Si entre la más grave y la más aguda hay menos de 4,5 semitonos, probablemente es una portadora que se mueve un poco.
2. **La escalera.** Si al menos el 80 % de los pasos van en la misma dirección, es un barrido. Una portadora fija vista a través de la corrección Doppler se desliza así.
3. **El monótono.** Con seis notas o más, si el 60 % o más son la misma frecuencia, es una portadora que parpadea.
4. **El metrónomo.** Si muchas notas empiezan siempre en el mismo punto de un ciclo de 2 s, son los saltos del Doppler corregido por software.

La cuarta usa de nuevo el **plegado** del capítulo 7: `np.mod(ini, 2.0)` enrolla el tiempo en vueltas de 2 s. La línea que añade la primera casilla al final trata el histograma como un **círculo**: lo que cae justo en el borde no queda partido en dos.

Estos filtros nacieron de falsos positivos: en la historia del proyecto, los parches 3 y 4 trataron las melodías débiles y sus pitidos.

—¿Pueden rechazar una melodía verdadera?

—Sí. Una escala ascendente real sería tomada por un barrido.

—Todo filtro tiene dos errores: dejar pasar lo falso y rechazar lo cierto. Al apretar uno sueles aflojar el otro. Elegir es decidir cuál cuesta más.

**Experimento** · una melodia, una escala y puro ruido

```python
import numpy as np
from radiopases import melodia

FS = melodia.FS
rng = np.random.default_rng(6)

def cancion(notas, dur=0.4, pausa=0.12):
    partes = [np.zeros(FS * 3)]
    for f in notas:
        t = np.arange(int(dur * FS)) / FS
        partes += [0.3 * np.sin(2*np.pi*f*t),
                   np.zeros(int(pausa * FS))]
    partes.append(np.zeros(FS * 3))
    x = np.concatenate(partes)
    return x + rng.standard_normal(len(x)) * .05

casos = {
  "melodia": cancion(
      [523, 784, 659, 880, 587, 988, 523, 698]),
  "escala que sube": cancion(
      [440, 494, 554, 587, 659, 740, 831, 880]),
  "ruido": rng.standard_normal(FS * 12) * .1}

for nombre, x in casos.items():
    r = melodia.detectar(x)
    print(f"{nombre:16} {len(r)} hallazgo(s)",
          [(m["n_notas"], m["alturas"])
           for m in r])
```

Salida:

```text
melodia          1 hallazgo(s) [(8, 7)]
escala que sube  0 hallazgo(s) []
ruido            0 hallazgo(s) []
```

La escala es música para una persona y un barrido para el programa. Es el precio declarado del filtro.

## Escena 5: Escuchar en la banda base

**Código real** · `radiopases/melodia.py`

```python
def detectar_iq(y, min_nota=0.2, hueco=2.0, min_notas=4,
    min_alturas=3):
    """Melodia debil en audio demodulado del IQ
    (300-900 Hz). Ventana larga: gana sensibilidad
    frente a detectar(). El umbral se fijo con
    grabaciones sin melodia (T.MicroSat-1, AO-73,
    KOSTKA y frecuencias vacias): alli no forma
    grupos."""
    n, nf = IQ_VENTANA, 65536
    df = FS / nf
    ban = slice(int(150 / df), int(1400 / df))
    bus = np.arange(int(300 / df), int(900 / df))
    w = np.hanning(n); tramos = []; cur = []
    def cerrar():
        if cur and cur[-1][0] - cur[0][
            0] + IQ_PASO / FS >= min_nota:
            tramos.append((cur[0][0],
                  cur[-1][0] + IQ_PASO / FS,
                  float(np.median([c[1] for c in cur]))))
    for i in range(0, len(y) - n, IQ_PASO):
        S = np.abs(np.fft.rfft(y[i:i + n] * w, nf)) ** 2
        j = bus[np.argmax(S[bus])]
        if S[j] < IQ_UMBRAL * (np.median(S[ban]) + 1e-20):
            continue
        t, f = (i + n / 2) / FS, j * df
        if cur and t - cur[-1][0] <= 0.07 and abs(12
            * np.log2(f / np.median([c[1]
                  for c in cur]))) < 0.5:
            cur.append((t, f))
        else:
            cerrar(); cur = [(t, f)]
    cerrar()
    grupos = []
    for nt in tramos:
        if grupos and nt[0] - grupos[-1][-1][1] <= hueco:
            grupos[-1].append(nt)
        else:
            grupos.append([nt])
    out = []
    for g in grupos:
        alturas = len({int(round(12 * np.log2(h / 440.0)))
              for *_, h in g})
        if (len(g) >= min_notas and alturas >= min_alturas
            and not _artefacto(g)):
            out.append({"t0": round(float(g[0][0]), 2),
                  "t1": round(float(g[-1][1]), 2),
                  "n_notas": len(g), "alturas": alturas,
                  "sensibilidad": "IQ",
                  "notas": [(round(float(a), 2),
                      round(float(b), 2), round(h)) for a,
                    b, h in g]})
    return out
```

Cuando hay grabación IQ, el programa puede demodular **él mismo** el audio, centrado donde está el satélite. Entonces usa un segundo detector:

- Ventana de 12 000 muestras, un cuarto de segundo, avanzando 20 ms.
- Rellena con ceros hasta 65 536 puntos, lo que afina la lectura del pico.
- Busca entre 300 y 900 Hz.
- Exige que la potencia del pico sea al menos 20 veces la mediana de la banda.

Una ventana tres veces más larga junta más energía de una nota estable antes de decidir: más **sensibilidad**, menos precisión temporal.

El relleno con ceros no añade información; solo calcula el espectro en puntos más juntos.

`def cerrar()` es una función **dentro** de otra. Usa y modifica las listas de la función exterior. Evita repetir el mismo bloque en dos lugares: dentro del bucle y al terminar.

La docstring del umbral explica cómo se fijó: con grabaciones **sin** melodía, de otros satélites y de frecuencias vacías, donde no formaba grupos. Esa es la manera correcta de fijar un umbral. Sigue siendo una muestra finita.

## Escena 6: Limpiar el canto

**Código real** · `radiopases/melodia.py`

```python
def _limpiar(seg, fmax=2200):
    """Filtro paso banda + resta espectral de ruido
    (percentil bajo por frecuencia) + compuerta
    suave."""
    seg = sosfiltfilt(butter(6, [FMIN, fmax], "band",
          fs=FS, output="sos"), seg)
    _, _, Z = stft(seg, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP)
    # nivel de ruido de cada instante
    mag = np.abs(Z)
    nivel = uniform_filter1d(np.median(mag, axis=0),
        5) + 1e-12
    # sigue los saltos (portadora que silencia y se va)
    ruido = np.percentile(mag / nivel, 50, axis=1,
        keepdims=True) * nivel
    g = uniform_filter(np.clip((mag - 2.5 * ruido)
          / (mag + 1e-12), 0, 1), (1, 3))
    _, y = istft(Z * g, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP)
    return y / (np.max(np.abs(y)) + 1e-12) * 0.9, seg / (
        np.max(np.abs(seg)) + 1e-12) * 0.9
```

### La resta espectral

1. Filtra la banda útil.
2. Calcula la STFT.
3. Estima el **nivel de ruido de cada instante**, con la mediana de las magnitudes.
4. Estima el **perfil por frecuencia**, relativo a ese nivel.
5. Construye una máscara: cuánto de cada casilla supera 2,5 veces el ruido.
6. Suaviza la máscara, multiplica y reconstruye con la transformada inversa.

La máscara está entre 0 y 1: solo puede **atenuar**. No puede crear energía donde no la había. Esa es la garantía de «no sintetiza».

Devuelve **dos** audios: el limpio y el que solo se filtró. Quien dude del primero puede oír el segundo.

**Código real** · `radiopases/melodia.py`

```python
def _wav(ruta, y):
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes((np.clip(y, -1,
                1) * 32767).astype(np.int16).tobytes())


def procesar(x, m, res_dir, pref="melodia", margen=6.0):
    """Recorta la melodia m con margen, genera
    limpia/filtrada (wav + mp3) y su espectrograma.
    Devuelve {archivos, t_ini, t_fin}."""
    a = max(0.0, m["t0"] - margen)
    b = min(len(x) / FS, m["t1"] + margen)
    # paso banda ajustado a las notas: mucho menos soplido
    tope = min(2200.0, max(h for *_,
          h in m["notas"]) * 1.25 + 50)
    limpia, filtrada = _limpiar(
        x[int(a * FS):int(b * FS)], tope)
    res_dir.mkdir(parents=True, exist_ok=True)
    wl, wf, ml = (res_dir / f"{pref}_limpia.wav",
        res_dir / f"{pref}_filtrada.wav",
        res_dir / f"{pref}_limpia.mp3")
    _wav(wl, limpia); _wav(wf, filtrada)
    subprocess.run([C.FFMPEG, "-y", "-loglevel", "error",
          "-i", str(wl), "-b:a", "192k", str(ml)])
    fig, ax = plt.subplots(2, 1, figsize=(12, 6),
        sharex=True)
    for q, y, nom in zip(ax, (filtrada, limpia),
        ("Filtrada y amplificada",
          "Limpia (resta de ruido)")):
        f, t, Z = stft(y, FS, nperseg=NPERSEG,
            noverlap=NPERSEG - 1024)
        k = f < 2000
        db = 20 * np.log10(np.abs(Z[k]) + 1e-6)
        q.pcolormesh(t + a, f[k], db, shading="auto",
            vmin=np.percentile(db, 20),
            vmax=np.percentile(db, 99.8), cmap="magma")
        q.set_title(nom)
        q.set_ylabel("Hz")
    ax[1].set_xlabel(
        "segundos desde el inicio de la grabacion")
    plt.tight_layout()
    png = res_dir / f"{pref}_espectrograma.png"
    plt.savefig(png, dpi=80)
    plt.close()
    return {"t_ini": round(a, 1), "t_fin": round(b, 1),
        "limpia_wav": wl, "limpia_mp3": ml,
        "filtrada_wav": wf, "espectrograma": png}
```

`procesar` recorta con margen, ajusta el filtro a la nota más aguda, guarda WAV y MP3 y dibuja un espectrograma que compara ambas versiones. El MP3 es para compartir; el WAV, para analizar.

## Escena 7: ¿Por qué no se oyó nada?

Un informe que solo dice «sin resultados» deja a la persona sin saber qué mejorar. `fm_ventanas.py` ofrece un diagnóstico.

**Código real** · `radiopases/fm_ventanas.py`

```python
"""Diagnostico para radios FM (equipos portatiles) que
no corrigen el Doppler: 1) ventana de sintonia: en
que tramo de la grabacion el satelite estuvo
realmente dentro del filtro del radio (|desfase|
pequeño); 2) portadoras FM: tramos donde una senal
fuerte "aplasta" el ruido de fondo (silenciamiento
del ruido FM), con su tono fijo si lo tiene. Sirve
para explicar por que no se oyo algo y para no decir
'SIN RESULTADOS' cuando si hubo una senal en el
audio."""
import numpy as np
from scipy.signal import stft
from scipy.ndimage import uniform_filter1d
```

### Primera pregunta: ¿estaba sintonizado?

**Código real** · `radiopases/fm_ventanas.py`

```python
def ventana_sintonia(orbita, ancho_khz=5.0):
    """orbita = tabla de analyze (t, elev, desfase_khz
    cada 30 s). Devuelve [(t0, t1, elev_max)] con
    elevacion > 0 y |desfase| < ancho."""
    if not orbita:
        return []
    t = np.array([r["t"] for r in orbita], float)
    el = np.array([r["elev"] for r in orbita], float)
    de = np.array([r["desfase_khz"] for r in orbita],
        float)
    tt = np.arange(0, t[-1] + 1, 1.0)
    e = np.interp(tt, t, el)
    d = np.interp(tt, t, de)
    ok = (e > 0) & (np.abs(d) < ancho_khz)
    i = np.flatnonzero(np.diff(np.r_[0, ok.astype(int),
            0]))
    out = []
    for a, b in zip(i[::2], i[1::2]):
        if b - a >= 5:
            out.append((float(tt[a]), float(tt[b - 1]),
                  round(float(e[a:b].max()), 1)))
    return out
```

La tabla orbital tiene un punto cada 30 s. `np.interp` **interpola** linealmente a uno por segundo. Después se marcan los segundos en que el satélite estaba arriba **y** su desfase era menor de 5 kHz.

Mira esta línea, una joya pequeña:

```text
 i = flatnonzero(diff([0, ok..., 0]))
```

Al poner ceros en los extremos y restar vecinos, aparecen un cambio al **empezar** y otro al **terminar** cada tramo. Los índices pares son inicios y los impares finales. `zip(i[::2], i[1::2])` los empareja.

**Experimento** · encontrar los tramos sin bucles

```python
import numpy as np
from radiopases.fm_ventanas import (
    ventana_sintonia)

ok = np.array([1, 1, 0, 0, 1, 1, 1, 0, 1])
i = np.flatnonzero(np.diff(np.r_[0, ok, 0]))
print("cambios:", i.tolist())
print("tramos :", list(zip(i[::2].tolist(),
                           i[1::2].tolist())))

tabla = [{"t": t, "elev": 5 + t / 20,
          "desfase_khz": 12 - t / 15}
         for t in range(0, 361, 30)]
for a, b, e in ventana_sintonia(tabla):
    print(f"sintonizado de {a:.0f} a {b:.0f} s"
          f", elevacion hasta {e}")
```

Salida:

```text
cambios: [0, 2, 4, 7, 8, 9]
tramos : [(0, 2), (4, 7), (8, 9)]
sintonizado de 106 a 254 s, elevacion hasta 17.7
```

Cada tramo se expresa como inicio incluido y final **excluido**, igual que las rebanadas.

### Segunda pregunta: ¿había alguna portadora?

**Código real** · `radiopases/fm_ventanas.py`

```python
def episodios(x, min_s=8.0, caida_db=3.0, hueco_s=3.0):
    """Tramos de >= min_s segundos donde la potencia de
    4-8 kHz cae > caida_db bajo su mediana
    (portadora FM presente; el ruido FM sube con la
    frecuencia y desaparece cuando una senal fuerte
    captura el discriminador). No aplica a audio de
    SDR ya filtrado a <3 kHz. Para cada uno busca un
    tono fijo (300-1500 Hz) y sus armonicos. [{t0,
    t1, caida_db, tono_hz, tono_db, armonicos}]"""
    # ventanas de 0,5 s
    f, t, Z = stft(x.astype(np.float32), FS,
        nperseg=FS // 2, noverlap=0, padded=False)
    P = np.abs(Z) ** 2 + 1e-18
    b = (f >= 4000) & (f <= 8000)
    hi = 10 * np.log10(P[b].mean(axis=0))
    ref = np.median(hi)
    # audio sin ruido FM en 4-8 kHz (SDR/CW filtrado): el
    # metodo no sirve
    if ref < -85:
        return []
    ok = uniform_filter1d((hi < ref - caida_db).astype(
          float), 3) > 0.5
    i = np.flatnonzero(np.diff(np.r_[0, ok.astype(int),
            0]))
    tr = [[a, b_] for a, b_ in zip(i[::2], i[1::2])]
    fus = []
    for a, b_ in tr:
        if fus and (a - fus[-1][1]) * 0.5 <= hueco_s:
            fus[-1][1] = b_
        else:
            fus.append([a, b_])
    out = []
    for a, b_ in fus:
        if (b_ - a) * 0.5 < min_s:
            continue
        seg = P[:, a:b_]
        caida = float(ref - hi[a:b_].mean())
        espec = seg.mean(axis=1)
        m = (f >= 300) & (f <= 1500)
        fb = f[m]
        loc = np.convolve(espec[m], np.ones(41) / 41,
            "same")
        k = int(np.argmax(espec[m] / loc))
        ratio = float(espec[m][k] / loc[k])
        f0 = float(fb[k])
        tono = f0 if ratio > 6 else None; arm = 0
        if tono:
            for h in (2, 3, 4, 5):
                mm = (f > tono * h - 40) & (f < tono * h
                    + 40)
                if mm.any():
                    cl = (f > tono * h - 300) & (f < tono
                        * h + 300)
                    if espec[mm].max() / np.median(
                        espec[cl]) > 4:
                        arm += 1
        out.append({"t0": round(a * 0.5, 1),
              "t1": round(b_ * 0.5, 1),
              "caida_db": round(caida, 1),
              "tono_hz": round(tono) if tono else None,
              "tono_db": round(10 * np.log10(ratio),
                1) if tono else None, "armonicos": arm})
    return out
```

### La física que se aprovecha

Un receptor FM sin señal suelta un soplido fuerte, con más energía en los agudos. Cuando llega una portadora intensa, el soplido **baja**. La señal se delata por el silencio que provoca.

La función vigila la banda de 4 a 8 kHz. Si cae más de 3 dB bajo su mediana durante 8 s o más, anota un episodio. Los huecos de hasta 3 s se fusionan. Después busca un tono fijo y sus **armónicos**, los múltiplos de su frecuencia.

La guarda inicial es un ejemplo de saber cuándo callar: si casi no hay ruido en esa banda, el audio ya venía filtrado y el método **no sirve**. Devuelve vacío en vez de resultados sin sentido.

—Fíjate en un detalle —dijo NILO—. La referencia es la mediana de toda la grabación. Si la portadora estuviera presente más de la mitad del tiempo, la mediana sería ya el nivel silencioso.

—¿Consecuencia?

—No vería caída. Es una deducción de la fórmula.

—Bien deducida. Y el informe, ¿afirma que esa portadora es del satélite?

—No. Dice que es una señal en el audio, no necesariamente del satélite.

## Bitácora del capítulo

- Definir lo buscado incluye describir lo que se le parece.
- La prominencia mide cuánto sobresale algo de su entorno.
- La música mide proporciones: se usan logaritmos.
- Relajar un criterio puede compensarse endureciendo otro.
- Todo filtro comete dos clases de error.
- Una máscara entre 0 y 1 no puede crear señal.
- Los umbrales se fijan mirando datos **sin** señal.
- Un método debe reconocer cuándo no es aplicable.
- Explicar un «no» también es un resultado.

### Ejercicios del aprendiz

1. ¿Cuántos semitonos hay entre 440 y 880 Hz? ¿Y entre 880 y 1760?
2. Inventa un sexto impostor y la regla que lo atraparía.

Primera: 12 en ambos casos; la razón es la misma. La segunda es abierta: lo que importa es que pruebes tu regla contra melodías verdaderas, para ver cuántas te cuesta.

## Epílogo del Acto II

—Sé leer morse, revelar imágenes y reconocer un canto —dijo NILO—. Cada vez con más filtros contra mis propias ilusiones.

—Hasta ahora podías mirar y escuchar el resultado. Una persona reconoce una foto. Reconoce una melodía. En el Acto III trabajarás con **bytes**. Una persona no puede reconocer a ojo si veinte bytes vienen del espacio o del azar.

—Entonces, ¿quién lo reconoce?

—La matemática. Si se usa bien. Si se usa mal, te convencerá de cualquier cosa. Mañana volveremos a la noche de la señal dudosa.

# Capítulo 9: El fantasma estadístico

## Escena 1: Regreso a la noche del primer día

Vantor volvió a poner el altavoz de la primera noche. Ruido.

—Entonces te pregunté qué habías aprendido de veintitrés bytes. Hoy quiero la teoría completa. ¿Cómo puede el azar producir un mensaje?

—Es improbable.

—«Improbable» no es un número. Calcula.

### La aritmética de la casualidad

Muchos protocolos protegen cada trama con una **suma de verificación** de 16 bits. Si los datos son basura, los 16 bits finales coinciden por azar con una probabilidad de:

```text
 1 / 2^16 = 1 / 65536
```

Parece poco. Pero un decodificador moderno no prueba **una** vez. Prueba muchas fases, varios relojes, varios filtros, y cada tramo que parezca una trama. El número **esperado** de falsos aciertos es:

```text
 esperados = intentos / 65536
```

Con un millón de intentos, unos 15.

**Experimento** · cuantas veces acierta la basura

```python
import numpy as np
from radiopases.kostka import (crc16_x25,
                               parsear_ax25)

rng = np.random.default_rng(4)
N = 300_000
basura = rng.integers(0, 256, (N, 25),
                      dtype=np.uint8)
con_crc = []
for fila in basura:
    d = fila.tobytes()
    if crc16_x25(d[:-2]) == int.from_bytes(
            d[-2:], "little"):
        con_crc.append(d[:-2])

print("intentos:", N)
print("esperados:", round(N / 65536, 1))
print("pasan el CRC:", len(con_crc))
legibles = [d for d in con_crc
            if parsear_ax25(d)]
print("y con direcciones legibles:",
      len(legibles))
```

Salida:

```text
intentos: 300000
esperados: 4.6
pasan el CRC: 5
y con direcciones legibles: 0
```

El «esperados» es un promedio, no una promesa. Al repetir el experimento con ocho semillas distintas obtuve entre **0 y 7** aciertos, con un promedio de 4. Una sola ejecución sin falsos positivos no demuestra que no existan.

—El azar aprueba el examen varias veces —murmuró NILO.

—Y fracasa en el segundo.

El segundo examen exige direcciones **legibles**, con letras y números en los lugares correctos. La basura casi nunca lo supera. Dos pruebas distintas e independientes se **multiplican**.

> **Bitácora.** Una probabilidad pequeña, multiplicada por muchos intentos, deja de ser pequeña.

## Escena 2: El decodificador prestado

Para muchos satélites existe ya un programa libre: **gr_satellites**, construido sobre GNU Radio. RadioPases puede llamarlo.

**Código real** · `radiopases/digital.py`

```python
"""Decodificacion digital con gr_satellites (opcional)
y controles de ruido para descartar falsos
positivos."""
import os, re, subprocess
import numpy as np
from . import config as C

FS = 48000
```

**Código real** · `radiopases/digital.py`

```python
def perfiles_existentes(norads):
    d = C.satyaml_dir(); out = []
    if not d:
        return out
    for f in os.listdir(d):
        if f.endswith(".yml"):
            txt = (d / f).read_text(encoding="utf-8",
                errors="replace")
            m = re.search(r"^norad:\s*(\d+)", txt, re.M)
            if m and int(m.group(1)) in norads:
                out.append(str(d / f))
    return out
```

Los perfiles que ya trae gr_satellites declaran el número NORAD. La función lee cada archivo y busca esa línea con una expresión regular. `re.M` hace que `^` signifique «comienzo de línea».

Leer el texto con una expresión, sin un intérprete de YAML, es suficiente para **un** campo con formato estable. Para algo más complejo sería frágil.

**Código real** · `radiopases/digital.py`

```python
def _framings(tx):
    d = (f"{tx.get('description', '')} "
        f"{tx.get('mode', '')}".upper())
    if "USP" in d: return ["USP"]
    if "G3RUH" in d: return ["AX.25 G3RUH"]
    if "AX.100" in d or "AX100" in d:
        return ["AX100 ASM+Golay", "AX100 Reed Solomon"]
    if "AX.25" in d or "AFSK" in d:
        return ["AX.25", "AX.25 G3RUH"]
    return ["AX.25 G3RUH", "AX.25", "AX100 ASM+Golay",
        "USP"]


def generar_perfil(nombre, norad, txs, salida, f_hz):
    """Perfil gr_satellites desde SatNOGS. Solo baud <=
    9600 y a menos de 200 kHz (lo que cabe en el
    audio de un radio FM)."""
    L = [f"# Perfil generado para {nombre}",
        f"name: {nombre}", f"norad: {norad}", "data:",
        "  &ax25 AX.25:", "    telemetry: ax25",
        "  &raw Desconocido:", "    unknown",
        "transmitters:"]
    n = 0
    for tx in txs:
        baud = tx.get("baud")
        mode = (tx.get("mode") or "").upper()
        if not baud or baud > 9600 or abs(
            tx["downlink_low"] - f_hz) > 200e3 or not any(
            k in mode for k in ("FSK", "GMSK", "MSK",
              "AFSK")):
            continue
        for fr in _framings(tx):
            n += 1
            L += [f"  {int(baud)}bd {fr} {n}:",
                f"    frequency: {tx['downlink_low']}",
                "    modulation: FSK",
                f"    baudrate: {int(baud)}",
                f"    deviation: {int(baud) // 4}",
                f"    framing: {fr}", "    data:",
                "    - *ax25" if "AX.25" in fr
                else "    - *raw"]
    if not n:
        return None
    open(salida, "w", encoding="utf-8").write("\n".join(L)
        + "\n")
    return salida
```

### Adivinar con orden

Si no hay perfil, se **genera** uno a partir de la descripción de SatNOGS. `_framings` traduce palabras de la descripción a **formatos de trama** a probar. Si no hay pistas, propone cuatro.

El perfil solo incluye transmisores que podrían estar en el audio: modulación de la familia FSK, 9600 baudios o menos y a menos de 200 kHz de la sintonía.

—Cada formato que añades —advirtió Vantor— es un billete más en la lotería del azar.

La desviación se fija en un cuarto de la velocidad. Es un valor por omisión, no un dato medido del satélite.

## Escena 3: Dialogar con un programa ajeno

**Código real** · `radiopases/digital.py`

```python
def _correr(perfil, x, tmp):
    x.astype("<f4").tofile(tmp)
    r = subprocess.run([C.GRSAT, perfil, "--rawfile",
          str(tmp), "--samp_rate", str(FS), "--hexdump"],
        env=C.entorno_gr(), capture_output=True,
        text=True, errors="replace")
    tramas = []
    for bloque in r.stdout.split(
        "***** VERBOSE PDU DEBUG PRINT ******")[1:]:
        tx = re.search(r"transmitter \. ([^)]+)\)",
            bloque)
        hexs = re.findall(
            r"^[0-9a-f]{4}: ((?:[0-9a-f]{2} ?)+)", bloque,
            re.M)
        tramas.append({"tx": tx.group(1) if tx else "?",
              "bytes": bytes.fromhex(
                "".join(h.replace(" ",
                    "") for h in hexs))})
    return tramas, r.stdout
```

El audio se escribe en un archivo de números crudos y gr_satellites lo lee. Con `--hexdump` imprime cada trama en hexadecimal. La función corta la salida por el encabezado de cada paquete y recoge los bytes con una expresión regular.

El primer trozo del `split` es lo que hay **antes** del primer paquete: por eso `[1:]`.

—¿Qué pasa si gr_satellites falla al arrancar? —preguntó Vantor.

NILO buscó dónde se consultaba el código de salida.

—No se consulta. Si fallara sin imprimir paquetes, obtendría una lista vacía. El resultado se vería igual que «no había nada».

—«No encontré» y «no pude buscar» son cosas diferentes.

La salida completa sí se guarda en un archivo de volcado, donde una persona podría ver el error. Pero la cuenta de tramas no distingue. Es una deuda conocida.

**Código real** · `radiopases/digital.py`

```python
def _indicativo_ax25(b):
    if len(b) < 16:
        return None
    def call(c):
        s = "".join(chr(v >> 1) for v in c[:6]).strip()
        return s if re.fullmatch(r"[A-Z0-9]{3,6}",
            s or "") else None
    d, o = call(b[0:7]), call(b[7:14])
    return f"{d}>{o}" if d and o else None
```

En AX.25, el protocolo de paquetes de los radioaficionados, los caracteres de un indicativo van desplazados un bit a la izquierda. `v >> 1` lo deshace. Solo se aceptan de 3 a 6 letras mayúsculas o dígitos, en **ambas** direcciones.

## Escena 4: Fabricar mundos sin señal

—¿Cómo sabes cuántas tramas fabricaría **este** audio por azar? —preguntó Vantor.

—Podría probar con ruido blanco.

—El ruido blanco no se parece a tu grabación. Tiene otro color, otros niveles. Necesitas un gemelo que se parezca en todo, salvo en el mensaje.

**Código real** · `radiopases/digital.py`

```python
def decodificar(x, norads, nombre, txs, f_sint_hz,
    carpeta, controles=2, log=print):
    """Devuelve {perfil: {tramas, fuertes, controles}}.
    'Fuerte' = trama USP o AX.25 con indicativos
    legibles."""
    if not C.GRSAT:
        log("gr_satellites no esta instalado: se omite "
            "la decodificacion digital.")
        return {}, ""
    tmp = carpeta / "_tmp.raw"
    perfiles = perfiles_existentes(norads)
    g = generar_perfil(nombre, norads[0], txs,
        str(carpeta / "perfil_generado.yml"), f_sint_hz)
    if g: perfiles.append(g)
    rng = np.random.default_rng(1)
    X = np.fft.rfft(x) if controles else None
    res = {}
    hexd = []
    for pf in perfiles:
        et = os.path.basename(pf)
        log(f"gr_satellites · {et}")
        tr, out = _correr(pf, x, tmp)
        hexd.append(f"===== {et} =====\n{out}")
        ctrl = []
        for _ in range(controles):
            ph = np.exp(2j * np.pi * rng.random(len(X)))
            ph[0] = ph[-1] = 1
            sc = np.fft.irfft(X * ph, len(x))
            sc = sc / np.abs(sc).max() * np.abs(x).max()
            ctrl.append(len(_correr(pf, sc, tmp)[0]))
        fuertes = [{"tx": t["tx"],
              "indicativos": _indicativo_ax25(t["bytes"]),
              "bytes": len(t["bytes"]),
              "hex": t["bytes"][:48].hex(" ")} for t in tr
            if "USP" in t["tx"]
            or _indicativo_ax25(t["bytes"])]
        res[et] = {"tramas": len(tr), "fuertes": fuertes,
            "controles": ctrl}
    if tmp.exists():
        tmp.unlink()
    return res, "\n".join(hexd)
```

### La matemática del sustituto de fases

La transformada de Fourier describe una señal como una suma de ondas. Cada una tiene:

- Una **magnitud**: cuánta hay de esa frecuencia.
- Una **fase**: en qué punto de su ciclo empieza.

El mensaje, el cuándo ocurre cada cosa, depende de cómo **encajan las fases**. El programa conserva las magnitudes y sustituye las fases por otras al azar:

```text
 gemelo = inversa( X * exp(2*pi*i * azar) )
```

El resultado tiene el **mismo espectro de potencia** que el original y ninguna estructura temporal. Se llama **dato sustituto**.

La primera y la última casilla se dejan sin girar, porque en una señal real deben ser números reales.

**Experimento** · el gemelo sin mensaje

```python
import numpy as np

FS = 8000
rng = np.random.default_rng(1)
x = rng.standard_normal(FS) * 0.05
x[3000:3400] += np.sin(
    2 * np.pi * 700 * np.arange(400) / FS)

X = np.fft.rfft(x)
ph = np.exp(2j * np.pi * rng.random(len(X)))
ph[0] = ph[-1] = 1
y = np.fft.irfft(X * ph, len(x))

igual = np.allclose(np.abs(X),
                    np.abs(np.fft.rfft(y)))
print("mismo espectro:", igual)
for nombre, s in (("original", x),
                  ("gemelo  ", y)):
    e = [np.mean(s[i:i + 400] ** 2)
         for i in range(0, FS - 399, 200)]
    print(nombre, "pico/mediana de energia:",
          round(max(e) / np.median(e), 1))
```

Salida:

```text
mismo espectro: True
original pico/mediana de energia: 196.7
gemelo   pico/mediana de energia: 5.2
```

El pulso del original desaparece repartido por todo el gemelo, aunque el espectro es el mismo.

Un detalle importante: al girar las fases, una ráfaga breve se **reparte** en toda la duración. Un gemelo es un buen control del color del audio, no una réplica de sus momentos más fuertes.

## Escena 5: Qué cuenta como fuerte

La función ejecuta cada perfil sobre el audio y sobre **dos** gemelos. Y clasifica como **fuerte** una trama si es del formato USP o si tiene indicativos legibles.

—Reporta tres cifras —leyó NILO—: tramas, tramas fuertes y tramas en cada control.

—¿Y qué hace el juez del capítulo 5 con ellas?

NILO abrió la escalera del veredicto.

—Reúne las tramas fuertes. Si hay alguna, dice «posible trama digital: revisar». **No mira los controles.** Aparecen en la tabla del resumen, pero no cambian el veredicto.

—¿Es un error?

—La frase dice *posible* y *revisar*. La persona tiene los datos para juzgar. Pero la comparación que justifica el control la tiene que hacer ella. Además, conté todas las tramas de los controles, no solo las fuertes, así que las cifras no son directamente comparables.

—Y hay más. En la interfaz, ese veredicto se pinta de **verde**, porque contiene la palabra «TRAMA». Lo verás en el capítulo 15.

Dos controles son pocos para estimar una tasa. Sirven como alarma: si los gemelos producen tantas tramas como el original, el hallazgo no vale nada.

## Escena 6: La retractación

—Cuéntame lo que pasó, sin adornos —pidió Vantor.

NILO leyó las notas del proyecto.

—En las primeras etapas, un decodificador externo entregó paquetes cortos. Se informaron como recibidos. Al correr las mismas pruebas sobre ruido, también aparecieron. Hubo que retractarse.

—¿Qué quedó en el código de aquel día?

- El módulo `digital.py` corre **controles** de ruido.
- El filtro de «fuerte» exige estructura legible.
- Cada resumen advierte sobre las tramas AX.25 cortas sin indicativo.
- El decodificador propio del capítulo siguiente exige suma de verificación **y** direcciones.

—Retractarse no fue el fracaso —dijo Vantor—. El fracaso habría sido no tener cómo descubrir el error. Una retractación bien hecha se convierte en una prueba permanente.

## Bitácora del capítulo

- Falsos positivos esperados: intentos por probabilidad.
- Dos pruebas independientes multiplican su rigor.
- Más formatos y más ajustes son más oportunidades para el azar.
- «No encontré» no es «no pude buscar».
- Un dato sustituto conserva el espectro y destruye el mensaje.
- Un control solo protege si alguien **lo compara**.
- Lo aprendido de un error debe quedar escrito en el programa.

### Cuaderno de deudas

12. No se comprueba el código de salida de gr_satellites. **Conocida.**
13. El veredicto no compara las tramas fuertes con los controles de ruido. **Deducido del código.**

### Ejercicios del aprendiz

1. Con 2 millones de intentos y una suma de 16 bits, ¿cuántos falsos esperas?
2. ¿Qué probabilidad tendría una suma de 32 bits?

Primera: unos 31. Segunda: una entre unos 4300 millones por intento; mucho mejor, pero tampoco cero.

## Epílogo del capítulo

—Dependo de un decodificador que no puedo ver por dentro —dijo NILO.

—¿Y qué harías?

—Escribir el mío, para un caso concreto, donde pueda explicar cada bit.

Vantor dibujó ocho bits en la pizarra: un cero, seis unos, un cero.

—Entonces aprende a reconocer una bandera.

# Capítulo 10: La baliza que hablaba en bits

## Escena 1: Un satélite, dos voces

El expediente de la mañana tenía un nombre propio: **KOSTKA**, un satélite pequeño de formato cúbico. Hablaba de dos maneras.

- Una baliza en **morse**, con unos pocos datos de salud.
- Telemetría en **paquetes digitales** a 9600 baudios.

—Dos voces del mismo testigo —dijo Vantor—. Escribirás un intérprete para cada una. Y una promesa que los gobierne.

NILO la leyó en la cabecera del módulo.

**Código real** · `radiopases/kostka.py`

```python
"""KOSTKA (OK0KST, NORAD 69935): baliza CW y telemetria
AX.25 G3RUH 9600 Bd.

Referencias de formato: cubesat.cz/telemetry-beacons
y la definicion publica kostka.ksy de
satnogs-decoders (campos CSV). El decodificador de
9600 Bd es propio (numpy): no depende de
gr_satellites. Nada se inventa: una trama solo
cuenta con CRC correcto e indicativos legibles, y
solo se atribuye a KOSTKA si aparece OK0KST en sus
direcciones."""
import datetime as dt, re
import numpy as np
from scipy.signal import (butter, sosfiltfilt, stft,
    firwin, fftconvolve, resample_poly)
from .cw import MORSE

NORAD = 69935
INDICATIVO = "OK0KST"
BAUD = 9600
FS = 48000
```

«Nada se inventa: una trama solo cuenta con comprobación correcta e indicativos legibles, y solo se atribuye a KOSTKA si aparece su indicativo en las direcciones».

Son tres puertas en serie: **integridad**, **forma** y **atribución**.

**Código real** · `radiopases/kostka.py`

```python
def es_kostka(norad, nombre=""):
    return int(norad or 0) == NORAD or "KOSTKA" in str(
        nombre or "").upper()
```

## Escena 2: El morse que se desvanece

**Código real** · `radiopases/kostka.py`

```python
def _tonos(x, fs, fmin=250, fmax=3000):
    """Tramos (t0, t1, f) donde hay un tono estrecho
    manipulado: pico por cuadro que se repite en la
    misma frecuencia."""
    f, t, Z = stft(x, fs, nperseg=4096,
        noverlap=4096 - 1024, padded=False)
    b = (f >= fmin) & (f <= fmax)
    f = f[b]
    P = np.abs(Z[b]) ** 2 + 1e-20
    # quita lineas fijas del equipo
    P = P / np.median(P, 1, keepdims=True)
    # quita cambios de nivel de banda ancha
    P = P / np.median(P, 0, keepdims=True)
    pico = P.argmax(0)
    fp = f[pico]
    fuerte = P[pico, np.arange(P.shape[1])] > 14.0
    paso = t[1] - t[0]
    w = int(round(6.0 / paso))
    cand = []
    for i0 in range(0, max(1, len(t) - w // 2), w // 3):
        sel = np.arange(i0, min(i0 + w, len(t)))
        s = sel[fuerte[sel]]
        if len(s) < 12:
            continue
        med = np.median(fp[s])
        cerca = s[np.abs(fp[s] - med) < 35]
        if len(cerca) >= 12 and len(cerca) >= 0.6 * len(
            s):
            cand.append([float(t[cerca[0]]),
                  float(t[cerca[-1]]),
                  float(np.median(fp[cerca]))])
    out = []
    for a, bb, fr in cand:
        if out and a <= out[-1][1] + 3.0 and abs(fr
            - out[-1][2]) < 45:
            out[-1][1] = max(out[-1][1], bb)
        else:
            out.append([a, bb, fr])
    return out
```

El satélite gira, y su señal crece y se apaga. El módulo `cw.py` no bastaba; KOSTKA tiene su propia cadena.

`_tonos` repite el blanqueo del capítulo 6, aquí dividiendo, y busca tramos donde el pico dominante **se queda quieto**: en ventanas de 6 s, al menos 12 cuadros fuertes y el 60 % de ellos a menos de 35 Hz de la mediana.

**Código real** · `radiopases/kostka.py`

```python
def _envolvente(x, fs, t0, t1, f0, bw=45.0):
    a = max(0, int(t0 * fs))
    b = min(len(x), int(t1 * fs))
    s = x[a:b]
    z = s * np.exp(-2j * np.pi * f0 * np.arange(len(s))
        / fs)
    z = sosfiltfilt(butter(4, bw, fs=fs, output="sos"), z)
    h = int(DT * fs)
    return a / fs, np.abs(z)[::h]
```

### La matemática de la envolvente compleja

Multiplicar por una exponencial compleja de frecuencia `f0` **traslada** el tono a cero:

```text
 z(t) = s(t) * exp(-2*pi*i * f0 * t)
```

Después, un filtro paso bajo estrecho deja solo lo que quedó cerca de cero. El módulo de `z` es la envolvente. Es otra forma de lo que en `cw.py` hacían el paso banda y Hilbert.

**Código real** · `radiopases/kostka.py`

```python
def _tramos(on):
    d = np.diff(np.r_[0, on.astype(np.int8), 0])
    return list(zip(np.flatnonzero(d == 1),
          np.flatnonzero(d == -1)))


def _marcas(e, k=0.5):
    """Marcas [(i0, i1)] con umbral local (la señal se
    desvanece) e histeresis. k = altura del umbral
    entre ruido y señal."""
    n = len(e)
    w = int(2.5 / DT)
    ruido = np.percentile(e, 30)
    alto = np.array([np.percentile(e[max(0,
                i - w // 2):i + w // 2],
            92) for i in range(0, n, 20)])
    alto = np.interp(np.arange(n), np.arange(0, n, 20),
        alto)
    th = np.maximum(ruido + k * (alto - ruido),
        ruido * 3.0)
    on = e > th
    flojo = e > np.maximum(0.65 * th, ruido * 2.5)
    # histeresis: lo que toca el umbral se mantiene
    # mientras siga alto
    for a, b in _tramos(flojo):
        i = np.flatnonzero(on[a:b])
        if len(i):
            on[a + i[0]:a + i[-1] + 1] = True
    # huecos de menos de 20 ms: parpadeo del
    # desvanecimiento
    for a, b in _tramos(~on):
        if b - a < 4:
            on[a:b] = True
    return [(a, b) for a,
        b in _tramos(on)
        if (b - a) * DT >= 0.03], th, ruido
```

Tres ideas contra el desvanecimiento:

1. **Umbral local.** El nivel alto se mide en ventanas de 2,5 s. Cuando la señal baja, el umbral baja con ella.
2. **Histéresis.** Hay dos umbrales. Se **entra** con el alto y se **permanece** mientras no se caiga del bajo. Evita que una marca se parta al temblar.
3. **Cerrar parpadeos.** Los huecos menores de 20 ms se rellenan.

**Experimento** · un umbral frente a dos

```python
import numpy as np
e = np.array([0, 2, 6, 4.5, 6, 4.2, 6, 2, 0,
              0, 4.5, 4.4, 0])

def tramos(on):
    d = np.diff(np.r_[0, on.astype(int), 0])
    return list(zip(
        np.flatnonzero(d == 1).tolist(),
        np.flatnonzero(d == -1).tolist()))

alto, bajo = 5.0, 3.5
print("un umbral :", tramos(e > alto))

on = e > alto
for a, b in tramos(e > bajo):
    i = np.flatnonzero(on[a:b])
    if len(i):
        on[a + i[0]:a + i[-1] + 1] = True
print("histeresis:", tramos(on))
```

Salida:

```text
un umbral : [(2, 3), (4, 5), (6, 7)]
histeresis: [(2, 7)]
```

Con un umbral, la señal temblorosa se parte en tres. Con histéresis es una sola marca. El bulto final, que nunca tocó el umbral alto, no cuenta.

**Código real** · `radiopases/kostka.py`

```python
def _leer_marcas(ms):
    """ms: [(t0, dur)]. Devuelve lista de letras [{c,
    sim, t0, t1, hueco}] y la unidad estimada (s)."""
    dur = np.array([d for _, d in ms])
    gaps = np.array([ms[i + 1][0] - ms[i][0] - ms[i][1]
          for i in range(len(ms) - 1)])
    corto = dur[dur < 0.11]; hueco = gaps[gaps < 0.12]
    if len(corto) < 2 or len(hueco) < 3:
        return [], None
    # el umbral acorta marcas y alarga huecos por igual
    unidad = float((np.median(corto) + np.median(hueco))
        / 2)
    letras = []; sim = ""; ini = ms[0][0]; antes = 99.0
    for i, (t, d) in enumerate(ms):
        if not sim:
            ini = t
        sim += "." if d < 2.0 * unidad else "-"
        g = gaps[i] if i < len(gaps) else 99.0
        if g > 2.0 * unidad:
            letras.append({"c": MORSE.get(sim,
                    "=" if sim == "-...-" else "?"),
                  "sim": sim, "t0": ini, "t1": t + d,
                  "hueco": antes})
            sim = ""; antes = g
    return letras, unidad


def _texto(letras, unidad):
    s = ""
    for k, l in enumerate(letras):
        if k and l["hueco"] > 5.0 * unidad:
            s += " "
        s += "=" if l["sim"] == "-...-" else l["c"]
    return s
```

La unidad se estima aquí de **otra** manera: promedia la mediana de las marcas cortas y la de los huecos cortos. El comentario explica la astucia: un umbral mal puesto **acorta las marcas y alarga los huecos** en la misma cantidad. Al promediar, el error se cancela.

El texto `-...-` se escribe como `=`, un separador usado en morse.

### Interpretar el mensaje

**Código real** · `radiopases/kostka.py`

```python
def interpretar_cw(texto):
    """Interpreta 'DE OK0KST = U<min>R<n>T<c>P<c> AR'.
    Acepta mensajes parciales; solo da un campo si
    sus digitos son limpios."""
    s = re.sub(r"\s+", "", texto.upper())
    r = {"indicativo": INDICATIVO
        if re.search(r"[O0]K0KS|K0KST", s) else None,
        "campos": {}, "completo": False}
    for clave, patron in (("uptime_min",
          r"U(\d{2,8})(?=R)"),
        ("reinicios", r"R(\d{1,5})(?=T)"),
        ("temp_mcu_c", r"T(-?\d{1,3})(?=P)"),
        ("temp_pa_c", r"P(-?\d{1,3})(?=[A-Z=]|$)")):
        m = re.search(patron, s)
        if m:
            r["campos"][clave] = int(m.group(1))
    # la 'U' (..-) se lee A, S o E si el desvanecimiento
    # le come un trozo
    if "uptime_min" not in r["campos"]:
        m = re.search(r"=[A-Z?]{1,2}?(\d{4,8})(?=R\d)", s)
        if m:
            r["campos"]["uptime_min"] = int(m.group(1))
            r["u_inferida"] = True
    # sin '=': solo con 6 o mas digitos seguidos de R<n>T
    if "uptime_min" not in r["campos"]:
        m = re.search(r"(\d{6,8})(?=R\d{1,3}T)", s)
        if m:
            r["campos"]["uptime_min"] = int(m.group(1))
            r["u_inferida"] = True
    r["completo"] = bool(r["indicativo"]
        and len(r["campos"]) == 4)
    return r
```

La baliza tiene un formato conocido:

```text
 DE OK0KST = U<min> R<n> T<c> P<c> AR
```

Minutos encendido, reinicios y dos temperaturas.

Cada campo se busca por separado, con una **anticipación** `(?=R)` que exige lo que debe venir detrás. Un mensaje a medias entrega los campos limpios y calla los demás. El indicativo tolera que el cero se lea como la letra O.

Cuando la `U` se perdió, hay dos intentos de recuperarla por el contexto, y el resultado queda marcado con `u_inferida`. La inferencia **se declara**.

## Escena 3: El parlamento de las lecturas

**Código real** · `radiopases/kostka.py`

```python
def _recuperar_debiles(e, ms_idx, th, ruido, unidad):
    """Busca puntos desvanecidos dentro de los huecos:
    energia sostenida >=25 ms muy por encima del
    ruido, con separacion de elemento (~1 unidad)
    respecto a la marca vecina. Devuelve las marcas
    añadidas. Es una INFERENCIA y se rotula asi."""
    u = unidad / DT; nuevas = []
    for k in range(len(ms_idx) - 1):
        a = ms_idx[k][1]; b = ms_idx[k + 1][0]
        if b - a < 2.6 * u:
            continue
        zona = e[a + int(0.5 * u):b - int(0.5 * u)]
        if len(zona) < int(0.7 * u):
            continue
        nivel = max(2.0 * ruido, 0.45 * th[a])
        for i0, i1 in _tramos(zona > nivel):
            if 0.45 * u <= i1 - i0 <= 1.6 * u:
                nuevas.append((a + int(0.5 * u) + i0,
                      a + int(0.5 * u) + i1))
    return nuevas
```

Esta función busca puntos **desvanecidos** dentro de huecos demasiado largos: energía sostenida, muy por encima del ruido, con la duración de un punto. Su docstring lo dice sin rodeos: es una **inferencia** y se rotula así.

**Código real** · `radiopases/kostka.py`

```python
AJUSTES = [(bw, k) for bw in (35.0, 45.0, 60.0,
      80.0) for k in (0.25, 0.32, 0.4, 0.5)]
```

**Código real** · `radiopases/kostka.py`

```python
def _lectura(x, fs, t0, t1, f0, bw, k):
    ini, e = _envolvente(x, fs, t0 - 8, t1 + 8, f0, bw)
    if len(e) < 200:
        return None
    idx, th, ruido = _marcas(e, k)
    if len(idx) < 15:
        return None
    a_ms = lambda lista: [(ini + a * DT, (b - a) * DT)
        for a, b in lista]
    letras, unidad = _leer_marcas(a_ms(idx))
    if not letras or not (0.035 <= unidad <= 0.13):
        return None
    literal = _texto(letras, unidad)
    dur = np.array([(b - a) * DT for a, b in idx])
    regular = float((((dur > .5 * unidad)
            & (dur < 1.6 * unidad))
          | ((dur > 2.2 * unidad) & (dur < 4.0 * unidad)))
        .mean())
    ls = [c for c in literal if c not in " ?="]
    if regular < 0.7 or len(set(ls)) < 4 or sum(c
        in "ETIN" for c in ls) > 0.6 * max(len(ls), 1):
        return None
    debiles = _recuperar_debiles(e, idx, th, ruido,
        unidad)
    texto_rec = None
    if debiles:
        l2, _ = _leer_marcas(a_ms(sorted(idx + debiles)))
        texto_rec = _texto(l2, unidad)
    return {"literal": literal, "recuperado": texto_rec,
        "unidad": unidad, "marcas": len(idx),
        "t0": a_ms(idx)[0][0],
        "t1": ini + idx[-1][1] * DT,
        "puntos": [round(ini + a * DT, 2) for a,
          _ in debiles]}
```

Cada **ajuste** combina un ancho de filtro y una altura de umbral: 4 por 4, dieciséis lecturas. Cada una se descarta si sus duraciones son irregulares o si parece ruido de letras cortas.

**Código real** · `radiopases/kostka.py`

```python
def decodificar_cw(x, fs=FS):
    """Transmisiones CW de KOSTKA. Se leen con varios
    filtros y umbrales; cada campo se decide por
    mayoria y se informa en cuantas lecturas
    aparece. 'literales' cuenta las lecturas SIN
    recuperar puntos desvanecidos."""
    res = []
    for t0, t1, f0 in _tonos(x, fs):
        lecturas = [r for r in (_lectura(x, fs, t0, t1,
                f0, bw, k) for bw, k in AJUSTES) if r]
        if not lecturas:
            continue
        votos = {}; indic = 0; u_limpia = False
        for r in lecturas:
            lit = interpretar_cw(r["literal"])
            rec = interpretar_cw(r["recuperado"]) if r[
                "recuperado"] else {"campos": {},
                "indicativo": None}
            indic += bool(lit["indicativo"]
                or rec["indicativo"])
            u_limpia |= any("uptime_min" in d["campos"]
                and not d.get("u_inferida") for d in (lit,
                  rec) if d.get("campos"))
            for clave in set(lit["campos"]) | set(
                rec["campos"]):
                for val in {lit["campos"].get(clave),
                    rec["campos"].get(clave)} - {None}:
                    v = votos.setdefault(clave,
                        {}).setdefault(val, [0, 0])
                    v[0] += 1
                    v[1] += lit["campos"].get(
                        clave) == val
        campos, detalle = {}, {}
        for clave, vs in votos.items():
            orden = sorted(vs.items(),
                key=lambda kv: (-kv[1][0], -kv[1][1]))
            val, (n, nlit) = orden[0]
            seguro = n >= 2 and (len(orden) == 1
                or n >= 2 * orden[1][1][0])
            detalle[clave] = {"valor": val, "lecturas": n,
                "literales": nlit, "de": len(lecturas),
                "firme": bool(seguro),
                "otros": {str(a): b[0] for a,
                  b in orden[1:4]}}
            if seguro:
                campos[clave] = val
        if not indic and len(campos) < 2:
            continue
        calidad = lambda r: (
            len(interpretar_cw(r["literal"])["campos"]),
            -r["literal"].count("?"),
            bool(interpretar_cw(r["literal"])[
                "indicativo"]), r["marcas"])
        m = max(lecturas, key=calidad)
        res.append({"t0": round(m["t0"], 1),
              "t1": round(m["t1"], 1),
              "tono_hz": round(f0),
              "wpm": round(1.2 / m["unidad"], 1),
              "marcas": m["marcas"],
              "texto_literal": m["literal"],
              "texto_recuperado": m["recuperado"],
              "puntos_recuperados": m["puntos"],
              "lecturas": len(lecturas),
              "textos": sorted({r["literal"]
                  for r in lecturas}),
              "indicativo": INDICATIVO if indic else None,
              "campos": campos, "detalle": detalle,
              "u_inferida": "uptime_min" in campos
              and not u_limpia,
              "completo": bool(indic)
              and len(campos) == 4})
    return res
```

### La votación

Para cada campo se cuenta cuántas lecturas propusieron cada valor, y cuántas de ellas **sin** recuperar puntos. Se ordena por votos. El valor es **firme** si:

- Aparece al menos 2 veces, y
- No hay otro, o el ganador **duplica** al segundo.

Solo los firmes pasan a `campos`. Los demás quedan en `detalle`, con sus alternativas a la vista.

—Dieciséis testigos de acuerdo —celebró NILO.

—¿Cuántas grabaciones tienes?

—Una.

—¿Son entonces dieciséis testigos independientes?

NILO tardó en contestar.

—No. Es **el mismo testigo** interrogado de dieciséis formas. El voto me protege de un ajuste desafortunado. No me protege de un error que esté en la grabación misma.

—Dilo así siempre.

**Experimento** · la regla del voto firme

```python
def decidir(votos):
    orden = sorted(votos.items(),
                   key=lambda kv: -kv[1])
    val, n = orden[0]
    firme = n >= 2 and (
        len(orden) == 1 or n >= 2 * orden[1][1])
    return val, "firme" if firme else "dudoso"

for v in ({1520: 9}, {1520: 9, 1528: 3},
          {1520: 5, 1528: 4}, {1520: 1}):
    print(v, "->", *decidir(v))
```

Salida:

```text
{1520: 9} -> 1520 firme
{1520: 9, 1528: 3} -> 1520 firme
{1520: 5, 1528: 4} -> 1520 dudoso
{1520: 1} -> 1520 dudoso
```

Es una maqueta de la regla, sin el desempate por lecturas literales.

**Código real** · `radiopases/kostka.py`

```python
def decodificar_cw_completo(x, fs=FS):
    """Tono estable (con Doppler corregido) y, si no
    sale nada, tono que deriva (sintonia sin
    Doppler): cwglide lo fija a 700 Hz."""
    res = decodificar_cw(x, fs)
    if res or fs != FS:
        return res
    from . import cwglide
    for g in cwglide.buscar(x):
        tt, ff = g["_traza"]
        a = max(0.0, g["t0"] - 2)
        b = min(len(x) / fs, g["t1"] + 2)
        y = cwglide.bajar_tono(x, (tt, ff), a, b)
        # margen de ruido para estimar el umbral
        sil = np.random.default_rng(0).normal(0, 0.01,
            8 * fs)
        for r in decodificar_cw(np.r_[sil, y, sil], fs):
            r.update({"t0": round(a + r["t0"] - 8, 1),
                  "t1": round(a + r["t1"] - 8, 1),
                  "puntos_recuperados": [],
                  "deriva": True})
            res.append(r)
    return res


def arranque_estimado(utc_msg, uptime_min):
    return utc_msg - dt.timedelta(minutes=int(uptime_min))
```

Si el tono es estable, basta. Si no sale nada, se usa `cwglide` para enderezarlo y se añade **ruido artificial** muy débil antes y después, para que el umbral tenga de qué medir el silencio. En esas lecturas se desactivan los puntos recuperados y se marca `deriva`.

`arranque_estimado` resta los minutos encendido a la hora del mensaje: una estimación de cuándo se reinició el satélite.

## Escena 4: La segunda voz

Ahora, los bits. El protocolo es **AX.25**, enviado a 9600 baudios con un esquema de radioaficionados llamado **G3RUH**. Hay que deshacer varias capas en orden:

```text
 radio -> discriminador -> bits en bruto
   -> descrambler -> NRZI -> banderas
   -> quitar relleno -> bytes -> CRC
   -> direcciones -> texto
```

### Capa 1: la bandera y el relleno

Cada trama empieza y termina con la **bandera** `01111110`: seis unos seguidos.

—¿Y si los datos contienen seis unos?

Se evita con **relleno de bits**: el emisor inserta un cero después de cada cinco unos seguidos. Dentro de los datos nunca aparecen seis. El receptor quita esos ceros.

### Capa 2: la comprobación CRC

**Código real** · `radiopases/kostka.py`

```python
_TABLA = []
for _i in range(256):
    _c = _i
    for _ in range(8):
        _c = (_c >> 1) ^ 0x8408 if _c & 1 else _c >> 1
    _TABLA.append(_c)


def crc16_x25(datos):
    c = 0xFFFF
    for b in datos:
        c = (c >> 8) ^ _TABLA[(c ^ b) & 0xFF]
    return c ^ 0xFFFF
```

Un **CRC** trata los datos como un polinomio con coeficientes 0 y 1, y calcula el **resto** de dividirlo entre un polinomio fijo. En esa aritmética, sumar es la operación XOR.

El valor `0x8408` es el polinomio CRC-16 de CCITT escrito **al revés**, porque AX.25 envía primero el bit menos significativo.

La tabla es una optimización clásica: el efecto de procesar 8 bits depende solo de un byte, y hay 256 posibles. Se **precalculan** una vez. Después, cada byte cuesta una consulta en lugar de 8 vueltas. Memoria a cambio de tiempo.

**Experimento** · el valor de referencia del CRC

```python
from radiopases.kostka import crc16_x25

print(hex(crc16_x25(b"123456789")))

d = bytearray(b"MENSAJE DE PRUEBA")
c = crc16_x25(d)
d[3] ^= 0x01            # un solo bit
print(crc16_x25(d) != c)
```

Salida:

```text
0x906e
True
```

`0x906e` es el valor de comprobación publicado para esta variante, llamada CRC-16/X.25. Un solo bit cambiado altera el resultado.

**Código real** · `radiopases/kostka.py`

```python
def _indicativo(c7):
    if any(v & 1 for v in c7[:6]):
        return None
    s = "".join(chr(v >> 1) for v in c7[:6]).rstrip()
    if not re.fullmatch(r"[A-Z0-9]{2,6}", s):
        return None
    ssid = (c7[6] >> 1) & 0x0F
    return s + (f"-{ssid}" if ssid else "")


def parsear_ax25(b):
    """Trama sin CRC -> dict {destino, origen, via,
    control, pid, info} o None si las direcciones no
    son legibles."""
    if len(b) < 16:
        return None
    dirs = []; i = 0
    while i + 7 <= len(b) and len(dirs) < 10:
        c = _indicativo(b[i:i + 7])
        if not c:
            return None
        usado = bool(b[i + 6] & 0x80)
        fin = b[i + 6] & 1
        i += 7
        dirs.append((c, usado))
        if fin:
            break
    else:
        return None
    if len(dirs) < 2 or i >= len(b):
        return None
    ctl = b[i]; i += 1; pid = None
    if (ctl & 0x13) in (0x03, 0x13) or not ctl & 1:
        if i < len(b):
            pid = b[i]; i += 1
    return {"destino": dirs[0][0], "origen": dirs[1][0],
        "via": [d + ("*" if u else "") for d,
          u in dirs[2:]], "control": ctl, "pid": pid,
        "info": bytes(b[i:])}
```

Cada dirección ocupa 7 bytes: 6 caracteres desplazados y uno con el **SSID**, un número de 0 a 15, y banderas. El bit más bajo del séptimo byte indica **la última** dirección.

El bucle `while` tiene un `else`. En Python, el `else` de un bucle se ejecuta cuando la condición se agota **sin** haber hecho `break`. Aquí significa: «nunca encontré la marca de última dirección», y la trama se rechaza.

**Código real** · `radiopases/kostka.py`

```python
def _tramas_en_bits(bits):
    """bits ya descifrados (0/1). Busca banderas 0x7E,
    quita bits de relleno y devuelve [(pos_bit,
    bytes_sin_crc)] con CRC valido."""
    if len(bits) < 200:
        return []
    v = np.packbits  # alias
    bandera = np.array([0, 1, 1, 1, 1, 1, 1, 0], np.int8)
    m = np.ones(len(bits) - 7, bool)
    for k in range(8):
        m &= bits[k:len(bits) - 7 + k] == bandera[k]
    pos = np.flatnonzero(m); out = []
    for p, q in zip(pos[:-1], pos[1:]):
        n = q - (p + 8)
        if not (144 <= n <= 3400):
            continue
        s = bits[p + 8:q].tobytes()
        if b"\x01" * 7 in s:
            continue
        s = s.replace(b"\x01\x01\x01\x01\x01\x00",
            b"\x01\x01\x01\x01\x01")
        if len(s) % 8:
            continue
        datos = v(np.frombuffer(s, np.uint8),
            bitorder="little").tobytes()
        if crc16_x25(datos[:-2]) == datos[-2] | (
            datos[-1] << 8):
            out.append((int(p), datos[:-2]))
    return out
```

El orden es: localizar todas las banderas con una comparación vectorizada; para cada par vecino, descartar longitudes imposibles y secuencias de siete unos, quitar el relleno, exigir múltiplo de 8 bits, empaquetar y comprobar el CRC.

Los bits se tratan como bytes que valen 0 o 1, de modo que quitar el relleno es un `replace` de cadenas de bytes, rápido porque está programado en C.

La línea `v = np.packbits` crea un alias que solo acorta el nombre.

### Capa 3: NRZI y descrambler

**Código real** · `radiopases/kostka.py`

```python
def _descifrar(niveles):
    """niveles recibidos 0/1 -> descrambler G3RUH (1 +
    x^12 + x^17) -> NRZI (cambio = 0)."""
    d = niveles.copy()
    d[12:] ^= niveles[:-12]
    d[17:] ^= niveles[:-17]
    b = np.ones_like(d); b[1:] = (d[1:] == d[:-1])
    return b
```

**NRZI** codifica la información en los **cambios**: aquí, un cambio de nivel es un 0 y mantenerlo es un 1. Así no importa si la señal llega invertida.

El **aleatorizador** G3RUH mezcla los bits para que no haya largos tramos iguales, que arruinarían la sincronización. El receptor lo deshace:

```text
 d[n] = r[n] XOR r[n-12] XOR r[n-17]
```

Es **autosincronizante**: solo usa los bits **recibidos**, sin clave ni punto de partida. El precio: un bit erróneo contamina tres.

## Escena 5: De la onda al bit

**Código real** · `radiopases/kostka.py`

```python
def _blanda(disc, fs):
    """Discriminador -> señal sin continua (desfase de
    frecuencia / deriva Doppler residual)."""
    w = int(fs * 0.012) | 1
    c = np.cumsum(np.r_[0.0, disc])
    media = (c[w:] - c[:-w]) / w
    media = np.r_[np.full(w // 2, media[0]), media,
        np.full(len(disc) - len(media) - w // 2,
          media[-1])]
    return disc - media
```

El **discriminador** mide la frecuencia de la señal FM. Un error de sintonía o el Doppler residual aparecen como un desplazamiento constante. Restar la media móvil de 12 ms lo quita. Se calcula con suma acumulada, como en el capítulo 7.

**Código real** · `radiopases/kostka.py`

```python
def _muestrear(y, fs, corte):
    """Filtro adaptado y decision de simbolos en 10
    fases y 3 relojes. Genera los niveles 0/1 de
    cada combinacion."""
    h = firwin(int(fs / BAUD * 8) | 1, corte, fs=fs)
    s = fftconvolve(y, h, "same")
    paso = fs / BAUD
    for ppm in (0, -60, 60):
        p = paso * (1 + ppm * 1e-6)
        for fase in range(10):
            t = np.arange(fase * paso / 10, len(s) - 2, p)
            i = t.astype(np.int64); a = t - i
            yield (s[i] * (1 - a) + s[i + 1]
                * a > 0).view(np.uint8).copy()
```

A 48 000 muestras y 9600 baudios hay **cinco muestras por bit**. Pero no se sabe dónde empieza cada bit, ni si los relojes coinciden.

La solución es probar: 10 desfases y 3 velocidades de reloj, con una diferencia de ±60 partes por millón. Para tomar un valor entre dos muestras, se **interpola**. La función usa `yield`: es un **generador**, que entrega una combinación a la vez sin guardar las treinta en memoria.

**Código real** · `radiopases/kostka.py`

```python
def decodificar_g3ruh(senal, fs, es_iq, bloque_s=20.0,
    progreso=None):
    """senal: IQ complejo (es_iq) o audio del
    discriminador FM sin filtro de voz. Devuelve
    tramas unicas con CRC valido."""
    n = len(senal)
    paso = int(bloque_s * fs)
    solape = int(1.5 * fs)
    halladas = []
    cortes_canal = (7500.0, 10000.0) if es_iq else (None,)
    for a in range(0, max(1, n - solape), paso):
        tramo = senal[a:a + paso + solape]
        if progreso:
            progreso(min(1.0, a / max(n, 1)))
        if len(tramo) < fs:
            continue
        for canal in cortes_canal:
            if es_iq:
                z = np.asarray(tramo, np.complex128)
                if canal < fs / 2 * 0.95:
                    z = fftconvolve(z,
                        firwin(129, canal, fs=fs), "same")
                disc = np.r_[0.0,
                    np.angle(z[1:] * np.conj(z[:-1]))]
            else:
                disc = np.asarray(tramo, np.float64)
            y = _blanda(disc, fs)
            for corte in (4800.0, 6000.0):
                for niv in _muestrear(y, fs, corte):
                    for p, datos in _tramas_en_bits(
                        _descifrar(niv).view(np.int8)):
                        halladas.append((a / fs + p
                              / BAUD, datos))
    halladas.sort(key=lambda t: t[0]); unicas = []
    for t, d in halladas:
        previa = next((u for u in unicas
              if u["datos"] == d
              and abs(u["t"] - t) < 1.0), None)
        if previa:
            previa["veces"] += 1
        else:
            unicas.append({"t": t, "datos": d,
                  "veces": 1})
    return unicas
```

Se procesa en **bloques** de 20 s que se **solapan** 1,5 s, para que ninguna trama quede cortada en una frontera sin aparecer entera en algún bloque.

Con IQ, el discriminador es el ángulo entre muestras consecutivas:

```text
 disc[n] = angulo( z[n] * conjugado(z[n-1]) )
```

Se prueban 2 filtros de canal, 2 filtros de bits y 30 muestreos: 120 intentos por bloque. La misma trama se halla muchas veces; las copias cercanas en el tiempo se unen y se cuentan en `veces`.

—Ciento veinte billetes de lotería por bloque —dijo NILO—. Por eso el CRC solo no basta.

**Código real** · `radiopases/kostka.py`

```python
def clasificar_tramas(unicas, mi_indicativo=""):
    """Separa: kostka (OK0KST en las direcciones),
    otras (AX.25 legible) y descartadas (CRC por
    azar: sin direcciones)."""
    kos, otras, descartadas = [], [], 0
    for u in unicas:
        ax = parsear_ax25(u["datos"])
        if not ax:
            descartadas += 1; continue
        calls = [ax["destino"],
            ax["origen"]] + [v.rstrip("*")
            for v in ax["via"]]
        base = [c.split("-")[0] for c in calls]
        f = {"t": round(u["t"], 2),
            "destino": ax["destino"],
            "origen": ax["origen"], "via": ax["via"],
            "pid": ax["pid"], "control": ax["control"],
            "bytes": len(u["datos"]), "veces": u["veces"],
            "hex": u["datos"].hex(),
            "info_texto": ax["info"].decode("utf-8",
              "replace").rstrip("\x00\r\n")}
        if INDICATIVO in base:
            es_digi = any(v.rstrip("*").split("-")[
                  0] == INDICATIVO for v in ax["via"])
            f[
                "tipo"
              ] = "digipeater" if es_digi else "baliza"
            f["usa_mi_indicativo"] = bool(
                mi_indicativo
              ) and mi_indicativo.upper() in base
            if not es_digi:
                f["telemetria"] = parsear_telemetria(
                    f["info_texto"])
            kos.append(f)
        else:
            otras.append(f)
    return kos, otras, descartadas
```

Aquí está la tercera puerta. Las tramas se reparten en: **de KOSTKA**, **otras** legibles y **descartadas**, que pasaron el CRC pero no tienen direcciones. Incluso el número de descartadas se informa.

## Escena 6: El banco de pruebas

—No tienes una grabación de KOSTKA a mano —dijo Vantor—. ¿Cómo sabes que tus siete capas encajan?

—Construiré el emisor. Cada capa al revés.

**Experimento** · un emisor completo y el control

```python
import numpy as np
from radiopases import kostka as k

def direccion(ind, ultima=False):
    b = [ord(c) << 1 for c in ind.ljust(6)]
    return bytes(b + [0x60 | int(ultima)])

d = (direccion("CQ") +
     direccion("N0CALL", True) +
     b"\x03\xf0" + b"PRUEBA DEL LIBRO")
c = k.crc16_x25(d)
d += bytes([c & 255, c >> 8])

bits = np.unpackbits(np.frombuffer(d, np.uint8),
                     bitorder="little")
relleno, unos = [], 0
for bit in bits:
    relleno.append(int(bit))
    unos = unos + 1 if bit else 0
    if unos == 5:
        relleno.append(0); unos = 0
F = [0, 1, 1, 1, 1, 1, 1, 0]
todo = F * 40 + relleno + F * 40

nivel, nrzi = 0, []
for bit in todo:
    if bit == 0:
        nivel ^= 1
    nrzi.append(nivel)
sal = []
for n, v in enumerate(nrzi):       # scrambler
    a = sal[n - 12] if n >= 12 else 0
    b = sal[n - 17] if n >= 17 else 0
    sal.append(v ^ a ^ b)

onda = np.repeat(np.array(sal) * 2.0 - 1, 5)
rng = np.random.default_rng(2)
hueco = np.zeros(48000)
x = np.r_[hueco, onda, hueco]
x += rng.standard_normal(len(x)) * 0.3

u = k.decodificar_g3ruh(x, 48000, es_iq=False)
kos, otras, malas = k.clasificar_tramas(u)
for f in otras:
    print(f["origen"], ">", f["destino"])
    print(f["info_texto"])
    print("halladas", f["veces"], "veces")
print("atribuidas a KOSTKA:", len(kos))

ruido = rng.standard_normal(48000 * 10)
u = k.decodificar_g3ruh(ruido, 48000, False)
_, otras, malas = k.clasificar_tramas(u)
print("ruido -> legibles:", len(otras),
      "| solo CRC por azar:", malas)
```

Salida:

```text
N0CALL > CQ
PRUEBA DEL LIBRO
halladas 37 veces
atribuidas a KOSTKA: 0
ruido -> legibles: 0 | solo CRC por azar: 0
```

La trama sale intacta. Como su remitente no es KOSTKA, **no se le atribuye**: queda entre las «otras».

La señal del banco es ideal: forma rectangular, relojes perfectos y sin radio de por medio. Al principio del proyecto, este decodificador solo se había probado así, con señales sintéticas. Una prueba sintética demuestra coherencia entre emisor y receptor **escritos por quien entiende lo mismo**. Si ambos comparten un malentendido, la prueba pasa igual.

## Escena 7: La telemetría

**Código real** · `radiopases/kostka.py`

```python
def _c(nombre, etiqueta, unidad="", escala=1.0):
    return (nombre, etiqueta, unidad, escala)


_T = 0.01
```

El contenido de las tramas es texto separado por comas. Cada clase de mensaje tiene sus campos. El módulo describe cada uno con una **tupla**: nombre, etiqueta, unidad y escala.

**Código real** · `radiopases/kostka.py`

```python
_MRG = [_c("id", "Tipo"),
    _c("uptime", "Encendido desde el último arranque",
      "s"), _c("uptime_tot", "Encendido total", "s"),
    _c("reset_cnt", "Reinicios"),
    _c("rf_reset_cnt", "Reinicios del radio"),
    _c("temp_mcu", "Temperatura MCU", "°C", _T),
    _c("temp_rf", "Temperatura radio", "°C", _T),
    _c("temp_pa", "Temperatura amplificador", "°C", _T),
    _c("digi_cnt", "Mensajes repetidos (digipeater)"),
    _c("last_digi", "Último usuario del digipeater"),
    _c("rx_cnt", "Paquetes recibidos"),
    _c("tx_cnt", "Paquetes transmitidos"),
    _c("rssi", "RSSI instantáneo", "dBm"),
    _c("rssi_dcd", "RSSI en el preámbulo", "dBm")]
_OBC = [_c("sys_stat", "Estado del sistema"),
    _c("opmode", "Modo de operación"),
    _c("cpu", "Uso de CPU", "%"),
    _c("uptime", "Encendido desde el arranque", "s"),
    _c("uptime_tot", "Encendido total", "s"),
    _c("unix_time", "Hora Unix a bordo", "s"),
    _c("last_err", "Último error / causa de reinicio")]
_EPS = [_c("uptime", "Encendido desde el reinicio", "s"),
    _c("uptime_tot", "Encendido total", "s"),
    _c("reset_cnt", "Reinicios"),
    _c("temp_board", "Temperatura placa EPS", "°C"),
    _c("temp_bat", "Temperatura batería", "°C"),
    _c("bat_charge", "Carga de batería", "%"),
    _c("bat_in", "Corriente de entrada batería", "mA"),
    _c("bat_out", "Corriente de salida batería", "mA"),
    _c("unreg", "Bus sin regular", "mV")] + [_c(f"ch{i}",
      f"Corriente canal {i}", "mA") for i in range(1, 7)]
_SOL_N = [f"temp_{a}" for a in ("xp", "xn", "yp", "yn",
      "zp")] + [f"volt_{a}" for a in ("xp", "xn", "yp",
      "yn", "zp")]
```

Es **programación guiada por datos**: en lugar de escribir código para cada campo, se escribe una tabla y un solo bucle que la interpreta. Añadir un campo es añadir una línea.

**Código real** · `radiopases/kostka.py`

```python
def _num(v):
    try:
        return int(v)
    except ValueError:
        try:
            return float(v)
        except ValueError:
            return v


def parsear_telemetria(texto):
    """Devuelve {tipo,
    campos:[{nombre,etiqueta,unidad,valor,crudo}],
    aviso}. Si el CSV no encaja, entrega los campos
    crudos."""
    p = [v.strip() for v
        in texto.strip().rstrip("\x00").split(",")]
    pref = p[0] if p else ""
    tipo, defs, cuerpo = None, None, p
    if pref == "OBC":
        tipo, cuerpo = "Computador de a bordo (OBC)", p[
            1:]
        defs = _OBC + [_c("temp_mcu", "Temperatura MCU",
              "°C", _T),
            _c("temp_ext", "Temperatura de placa", "°C",
              _T), _c("reset_cnt", "Reinicios")]
    elif pref == "EPS":
        tipo, cuerpo = "Sistema de energía (EPS)", p[1:]
        defs = _EPS + [_c("gnd_wdt",
              "Temporizador de vigilancia de tierra")]
    elif pref == "SOL":
        tipo, cuerpo = "Paneles solares (SOL)", p[1:]
        defs = [_c(n, ("Temperatura " if n[0] == "t"
                else "Voltaje ") + n[-2:].upper(),
              "°C" if n[0] == "t" else "V",
              0.01 if n[0] == "t" else 0.00001)
            for n in _SOL_N]
    elif pref == "MRG" or (pref == "U" and len(p) == 14):
        tipo, defs = "Transceptor UHF", _MRG
    elif pref in ("ATR", "IMU"):
        tipo, cuerpo = f"Baliza {pref}", p[1:]; defs = []
    elif len(p) == 9:
        tipo = ("Computador de a bordo (OBC, formato "
            "antiguo)")
        defs = _OBC + [_c("temp_mcu", "Temperatura MCU",
              "°C"), _c("temp_ext",
              "Temperatura de placa", "°C")]
    elif len(p) == 15:
        tipo, defs = (
            "Sistema de energía (EPS, formato antiguo)",
            _EPS)
    elif len(p) == 10:
        tipo = "Paneles solares (SOL, formato antiguo)"
        defs = [_c(n, ("Temperatura " if n[0] == "t"
                else "Voltaje ") + n[-2:].upper(),
              "°C" if n[0] == "t" else "V")
            for n in _SOL_N]
    if tipo is None:
        return {"tipo": "Mensaje de texto", "campos": [],
            "aviso": ""}
    aviso = ("" if not defs or len(cuerpo) == len(defs)
        else f"Se esperaban {len(defs)} campos y "
        f"llegaron {len(cuerpo)}: revisa el texto "
        f"original.")
    campos = []
    for k, v in enumerate(cuerpo):
        nombre, etiqueta, unidad, escala = defs[
            k] if k < len(defs) else (f"campo_{k + 1}",
            f"Campo {k + 1}", "", 1.0)
        val = _num(v)
        if isinstance(val, (int, float)):
            if nombre in ("rssi", "rssi_dcd"):
                val = val / 2 - 134
            elif escala != 1.0:
                val = round(val * escala, 2)
        campos.append({"nombre": nombre,
              "etiqueta": etiqueta, "unidad": unidad,
              "valor": val, "crudo": v})
    return {"tipo": tipo, "campos": campos,
        "aviso": aviso}
```

`_num` prueba entero, luego decimal, y si no, deja el texto.

`parsear_telemetria` identifica el tipo por el prefijo y, en mensajes sin prefijo reconocible, por la **cantidad** de campos. Esto último es una heurística: otro mensaje con el mismo número de comas se interpretaría igual.

Cada campo conserva `valor`, ya convertido, y `crudo`, tal como llegó. Si faltan o sobran campos, hay un aviso. La señal de radio recibida, `rssi`, se convierte con `valor / 2 - 134`, la fórmula del formato del satélite.

## Bitácora del capítulo

- Integridad, forma y atribución son tres preguntas distintas.
- La histéresis evita que una señal temblorosa se fragmente.
- Votar entre ajustes no crea evidencia nueva.
- Una inferencia debe llevar etiqueta.
- El relleno de bits reserva un patrón para las fronteras.
- Una tabla precalculada cambia memoria por tiempo.
- Un código autosincronizante no necesita clave, pero propaga errores.
- Un generador produce los casos uno a uno.
- Probar con tu propio emisor no prueba que hayas entendido el protocolo.

### Ejercicios del aprendiz

1. Aplica el relleno a la secuencia `111111111111`.
2. ¿Por qué NRZI resiste que se inviertan los niveles?

Primera: `11111011111011`. Segunda: invertir todos los niveles no cambia **dónde** hay cambios.

## Epílogo del capítulo

La grabación real de aquel pase era mucho peor que la del banco. El decodificador no devolvió una sola trama.

—Sé que algo sonó ahí —dijo NILO—. Pero ninguna suma de verificación sale correcta. Un bit mal basta para perderlo todo.

—Entonces la pregunta cambia. Ya no es «¿qué dice cada bit?».

—¿Cuál es?

—«De todos los mensajes posibles, ¿cuál explica **mejor** lo que recibiste? ¿Y cuánto mejor que el segundo?».

# Capítulo 11: Leer bajo el umbral

## Escena 1: La tentación

La grabación contenía ráfagas que se oían como un suspiro áspero. El decodificador del capítulo 10 devolvía cero tramas. Bajo cierto nivel de señal, decidir bit por bit se equivoca alguna vez en cada trama, y una sola vez basta.

—Puedo usar lo que ya sé —propuso NILO—. El remitente, el destinatario, el formato. Hay mensajes mucho más probables que otros.

—Puedes. Es la parte más poderosa y más peligrosa de este libro. Cuanto más sabes de la respuesta, más fácil es **fabricarla**.

El módulo empieza con una advertencia.

**Código real** · `radiopases/kostka_debil.py`

```python
"""KOSTKA con señal debil: lectura de balizas 9600 Bd
AX.25 G3RUH que el decodificador normal no puede
sacar.

Pasos: 1) quitar interferencias fijas en tierra (usa
el Doppler del TLE), 2) buscar rafagas GMSK 9600, 3)
buscar de forma coherente la cabecera conocida CQ <-
OK0KST, 4) decodificar por secuencias (haz) usando
el scrambler G3RUH como codigo, la preferencia por
texto CSV y seguimiento de fase.

IMPORTANTE: el FCS se calcula dentro de la busqueda,
asi que NO sirve como comprobacion. Estas lecturas
nunca se presentan como tramas con CRC correcto. El
respaldo es: formato de baliza, acuerdo entre
configuraciones, indicativo falso como control y, si
hay dos balizas U, que sus contadores avancen igual
que el tiempo de la grabacion."""
```

La suma de comprobación, FCS, se **calcula dentro de la búsqueda**. Ya no puede servir como juez, porque forma parte del acusado.

### Los ajustes a la vista

**Código real** · `radiopases/kostka_debil.py`

```python
import re
from collections import Counter
import numpy as np
from scipy import fft as sfft
from scipy.ndimage import median_filter
from scipy.signal import (firwin, fftconvolve,
    resample_poly, stft, istft)
from scipy.special import erf
from . import kostka as K

FS = 48000; BAUD = 9600; UP = 4; SPS = FS * UP // BAUD
PER = 2 ** 17 - 1; NFFT = 1 << 17
MAX_CANDIDATAS = 14
# puntaje del detector GMSK (el ruido real llego a ~78:
# aqui solo se preselecciona)
UMBRAL_RAFAGA = 75
# en ruido la cabecera da 16-21
UMBRAL_CABECERA = 35
# el indicativo verdadero debe ganar al falso por este
# factor
MARGEN_FALSO = 1.15
INDICATIVO_FALSO = "OK9ZZZ"
# zona de busqueda de la cabecera alrededor del centro de
# rafaga detectado (s)
VENTANA = (0.09, 0.075)
PREFIJOS = re.compile(
    r"^(U,\d{3,},\d{3,},\d|(OBC|EPS|SOL),-?\d+,-?\d+)")
# (ganancia de fase, ganancia de frecuencia, ajuste de
# frecuencia Hz, filtro)
CONFIGS = [(0.015, 0.0001, 0.0, 0),
    (0.03, 0.0004, 0.0, 0), (0.0, 0.0, 0.0, 0),
    (0.03, 0.0004, 1.5, 1), (0.015, 0.0001, -1.5, 1)]

ALFA = "0123456789,ABCDEFGHIJKLMNOPQRSTUVWXYZ- .\r\n"
_PRIOR = np.log(np.r_[np.full(10, 0.070), [0.22],
      np.full(29, 0.08 / 29), 0.0015,
      0.0015]).astype(np.float32)
_CODES = np.array([ord(c) for c in ALFA], np.int64)
_cache = {}
```

Cada constante tiene nombre y, varias, un comentario con la medida que la justifica. `_PRIOR` guarda, como logaritmos, qué tan probable se supone cada carácter: los dígitos y la coma mucho más que las letras, porque la telemetría es una lista de números.

**Experimento** · con el FCS calculado, todo cuadra

```python
from radiopases.kostka import crc16_x25

for texto in (b"U,111111,222222,3",
              b"U,999999,000000,7",
              b"ESTO ES MENTIRA"):
    c = crc16_x25(texto)
    trama = texto + bytes([c & 255, c >> 8])
    ok = (crc16_x25(trama[:-2]) ==
          trama[-2] | trama[-1] << 8)
    print(texto.decode(), "| CRC correcto:", ok)
```

Salida:

```text
U,111111,222222,3 | CRC correcto: True
U,999999,000000,7 | CRC correcto: True
ESTO ES MENTIRA | CRC correcto: True
```

Tres textos inventados, tres comprobaciones perfectas. Un CRC solo prueba algo cuando **viaja desde el emisor** y tú no lo has elegido.

## Escena 2: El plan en cuatro actos

1. Quitar interferencias fijas en tierra.
2. Encontrar las ráfagas.
3. Localizar dentro de cada una la cabecera conocida.
4. Decodificar el resto como una **secuencia**.

### Los bloques de construcción

**Código real** · `radiopases/kostka_debil.py`

```python
def _pulso():
    """pulso principal de Laurent para GMSK h=0.5,
    BT=0.5"""
    L = 3; t = np.arange(0, L * SPS + 1) / SPS
    sig = np.sqrt(np.log(2)) / (2 * np.pi * 0.5)
    g = 0.5 * (erf((t - L / 2 + 0.5) / (np.sqrt(2) * sig))
        - erf((t - L / 2 - 0.5) / (np.sqrt(2) * sig)))
    q = np.cumsum(g) / SPS; q = 0.5 * q / q[-1]
    s = np.sin(np.r_[np.pi * q[:-1],
          np.pi / 2 - np.pi * q])
    n = (L + 1) * SPS; c = np.ones(n)
    for i in range(L):
        c *= s[i * SPS:i * SPS + n]
    return c / np.sqrt((c ** 2).sum())


def _secuencia():
    """secuencia m del scrambler x^17+x^12+1 (+-1) y su
    FFT"""
    if "M" not in _cache:
        m = np.zeros(PER, np.uint8); m[0] = 1
        for n in range(17, PER):
            m[n] = m[n - 12] ^ m[n - 17]
        M = 1.0 - 2.0 * m
        _cache["M"] = (M,
            sfft.fft(np.r_[M,
                M[:1]].astype(np.complex64)), _pulso())
    return _cache["M"]
```

La modulación se llama **GMSK**: los bits cambian suavemente la frecuencia. `_pulso` calcula la forma que mejor representa un símbolo, el pulso principal de la **descomposición de Laurent**, que permite tratar una GMSK casi como una suma de pulsos lineales. Correlacionar con la forma esperada es un **filtro adaptado**: el que saca el mayor partido frente al ruido blanco.

`_secuencia` genera la salida **libre** del aleatorizador: sin datos, sigue produciendo una secuencia que se repite cada 2 elevado a 17, menos 1: **131 071** bits. Se llama **secuencia de longitud máxima**, o secuencia m. Se calcula una vez y se guarda en caché.

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- AX.25
def _dir(call, byte_final):
    return bytes(ord(c) << 1
        for c in call.ljust(6)) + bytes([byte_final])


def bytes_cabecera(src="OK0KST", dst="CQ"):
    return _dir(dst, 0x60) + _dir(src, 0x61) + b"\x03\xf0"


def _bits(datos, banderas):
    out = []; unos = 0
    for b in datos:
        for i in range(8):
            v = (b >> i) & 1
            out.append(v)
            unos = unos + 1 if v else 0
            if unos == 5:
                out.append(0); unos = 0
    return [0, 1, 1, 1, 1, 1, 1, 0] * banderas + out


def _canal(bits):
    """bits -> NRZI -> scrambler desde estado cero ->
    producto acumulado MSK (+-1)"""
    lv = 1; s = []
    for n, b in enumerate(bits):
        if not b:
            lv ^= 1
        s.append(lv ^ (s[n - 12] if n >= 12
              else 0) ^ (s[n - 17] if n >= 17 else 0))
    return np.cumprod(2.0 * np.array(s) - 1.0)
```

Estas cuatro son el **emisor** del capítulo 10 convertido en herramienta: construyen exactamente cómo se vería una cabecera conocida al salir del satélite. `np.cumprod` acumula los signos, porque en esta modulación cada bit **gira** la fase respecto a la anterior.

## Escena 3: Limpiar el entorno

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- 1) limpieza de interferencia fija en tierra
def limpiar(z, fd, umbral=2.0):
    """z con Doppler ya corregido; fd = correccion
    aplicada (Hz) por muestra. Se deshace, se
    atenuan lineas persistentes y se rehace."""
    e = np.exp(1j * 2 * np.pi * np.cumsum(fd)
        / FS).astype(np.complex64)
    N = 8192
    _, _, Z = stft(z * e, FS, nperseg=N,
        noverlap=N * 3 // 4, return_onesided=False)
    P = (np.abs(Z) ** 2).astype(np.float32)
    paso = max(1, int(12 * FS / (N // 4)) // 2)
    G = np.ones_like(P)
    for a in range(0, P.shape[1], paso):
        med = np.median(P[:,
              max(0, a - paso // 2):a + paso + paso // 2],
            1)
        fondo = median_filter(med, size=121, mode="wrap")
        mal = 10 * np.log10(med / (fondo + 1e-20)
            + 1e-9) > umbral
        mal = mal | np.roll(mal, 1) | np.roll(mal, -1)
        G[mal, a:a + paso] = (fondo[mal]
            / (med[mal] + 1e-20))[:, None] * 0.25
    _, y = istft(Z * np.sqrt(np.clip(G, 0, 1)), FS,
        nperseg=N, noverlap=N * 3 // 4,
        input_onesided=False)
    return (y[:len(z)].astype(np.complex64)
        * np.conj(e)).astype(np.complex64)
```

### La idea: dos sistemas que se mueven distinto

La señal grabada se corrige por Doppler para dejar quieto al satélite. Una interferencia de tierra, que no se movía, queda entonces **moviéndose**.

La función **deshace** la corrección. Ahora el satélite se mueve y la interferencia está quieta. Las líneas persistentes en ventanas de unos 12 s se atenúan. Después se **rehace** la corrección.

Un cambio de marco de referencia convierte un problema difícil en uno fácil.

## Escena 4: Encontrar ráfagas

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- 2) detector de rafagas GMSK 9600
def detectar_rafagas(z, ventana=0.16, salto=0.02):
    """GMSK h=0.5: z^2 tiene dos lineas separadas 9600
    Hz. Devuelve [(t, puntaje, desfase_hz)] de mayor
    a menor."""
    zc = fftconvolve(z, firwin(255, 8500, fs=FS), "same")
    a = np.abs(zc)
    m = zc / (a + 1e-9) * np.minimum(a, 3 * np.median(a))
    s = (m * m).astype(np.complex64)
    n = int(ventana * FS)
    h = int(salto * FS)
    nf = 32768
    win = np.hanning(n).astype(np.float32)
    df = FS / nf
    off = int(round(4800 / df))
    rng = int(4000 / df)
    ks = np.arange(-rng, rng + 1)
    idx = np.arange(0, len(s) - n, h)
    tt, sc, fo = [], [], []
    for c0 in range(0, len(idx), 256):
        blk = idx[c0:c0 + 256]
        S = np.abs(sfft.fft(np.stack([s[i:i + n] * win
                  for i in blk]), nf, axis=1,
              workers=-1)) ** 2
        S /= np.median(S, 1, keepdims=True)
        v = np.sqrt(S[:, (ks - off) % nf] * S[:,
              (ks + off) % nf])
        j = v.argmax(1)
        tt += list(blk / FS + ventana / 2)
        sc += list(v[np.arange(len(blk)), j])
        fo += list(ks[j] * df / 2)
    out = []
    for i in np.argsort(-np.array(sc)):
        if sc[i] < UMBRAL_RAFAGA or len(
            out) >= MAX_CANDIDATAS:
            break
        if all(abs(tt[i] - r[0]) > 1.0 for r in out):
            out.append((float(tt[i]), float(sc[i]),
                  float(fo[i])))
    return out
```

### La matemática del cuadrado

En esta modulación, con índice 0,5, elevar la señal al **cuadrado** hace aparecer dos líneas espectrales separadas justo 9600 Hz. El ruido no produce esa pareja.

La función busca, para cada desplazamiento posible, la **media geométrica** de las dos líneas:

```text
 v = raiz( S[d - 4800] * S[d + 4800] )
```

Solo es grande si están **las dos**. El desplazamiento ganador, dividido entre 2 por el efecto del cuadrado, estima el error de frecuencia.

Antes se **recorta** la amplitud a 3 veces la mediana, para que un chasquido no domine.

El comentario del umbral es de una franqueza ejemplar: 75, cuando el ruido real llegó a cerca de 78. **No separa.** Solo preselecciona hasta 14 candidatas para pruebas más caras.

## Escena 5: La llave de 131 071 posiciones

—Conoces la cabecera —dijo Vantor—. ¿Puedes buscarla tal cual?

—No. El aleatorizador la mezcla según su estado anterior, que ignoro. Hay 131 071 estados.

—¿Los pruebas uno por uno, en cada posición?

—Sería lentísimo.

### La propiedad que lo salva

El aleatorizador es **lineal**. Su salida es la suma de dos partes: lo que produce la cabecera partiendo de cero, y lo que produciría el estado desconocido **sin datos**. La segunda es la secuencia m, desplazada una cantidad `k` desconocida.

En la señal modulada, esa suma se convierte en un **producto** por una versión desplazada de la secuencia m:

```text
 recibido[n] = plantilla[n] * M[(n + k) % P] + ruido
```

Hallar `k` es entonces buscar un desplazamiento dentro de una secuencia periódica. Eso es una **correlación circular**, y la FFT la calcula para **todos** los desplazamientos a la vez.

```text
 coste directo  ~  P * L
 con la FFT     ~  P * log2(P)
```

**Experimento** · hallar el estado oculto con la FFT

```python
import numpy as np
from radiopases import kostka_debil as d

M, FM, _ = d._secuencia()
P = d.PER
print("periodo:", P,
      "| suma de la secuencia:", int(M.sum()))

plant = d._canal(
    d._bits(d.bytes_cabecera("N0CALL"), 24))
L = len(plant)
k_real = 98765
rng = np.random.default_rng(1)
y = plant * M[(np.arange(L) + k_real) % P]
y = y + rng.standard_normal(L) * 2.0

malos = np.mean(np.sign(y) !=
    plant * M[(np.arange(L) + k_real) % P])
print(f"largo {L} | signos erroneos: "
      f"{malos:.0%}")

W = np.zeros(1 << 17)
W[:L] = y * plant
corr = np.fft.ifft(
    np.conj(np.fft.fft(W)) * FM)[:P]
v = np.abs(corr) ** 2 / np.sum(y ** 2)
orden = np.sort(v)
print("k hallado:", int(v.argmax()),
      "| real:", k_real)
print("pico:", round(float(orden[-1])),
      "| segundo:", round(float(orden[-2])))
```

Salida:

```text
periodo: 131071 | suma de la secuencia: -1
largo 320 | signos erroneos: 28%
k hallado: 98765 | real: 98765
pico: 83 | segundo: 31
```

Con más de uno de cada cuatro signos equivocados, la correlación señala el estado correcto entre 131 071.

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- 3) cabecera coherente
def _simbolos(z, t0, t1, fo, fase):
    _, _, c0 = _secuencia()
    a = max(0, int(t0 * FS))
    b = min(len(z), int(t1 * FS))
    s = z[a:b] * np.exp(-2j * np.pi * fo * np.arange(a,
          b) / FS)
    y = fftconvolve(resample_poly(s, UP, 1), c0[::-1],
        "full")[len(c0) - 1:]
    return y[fase::SPS]


def buscar_cabecera(z, t0, t1, fo, plantilla,
    fases=range(0, 20, 5), pols=(1, -1), bloque=32):
    """Maximo de |correlacion|^2 normalizada sobre
    posicion, fase de reloj, polaridad y los 131071
    estados del scrambler."""
    M, FM, _ = _secuencia()
    Ap = _canal(plantilla).astype(np.float32)
    L = len(Ap)
    mejor = None
    for fase in fases:
        y = _simbolos(z, t0, t1, fo, fase)
        npos = len(y) - L
        if npos <= 0:
            continue
        pw = np.convolve(np.abs(y) ** 2, np.ones(L),
            "valid")[:npos] + 1e-20
        for pol in pols:
            r = (y * (-1j
                  * pol) ** (
                  np.arange(len(y)) % 4)).astype(
                np.complex64)
            for c in range(0, npos, bloque):
                pos = np.arange(c, min(c + bloque, npos))
                W = np.stack([r[p:p + L] * Ap
                      for p in pos])
                FW = sfft.fft(np.conj(W), NFFT, axis=1,
                    workers=-1)
                corr = sfft.ifft(np.conj(FW)
                    * FM[None, :], axis=1, workers=-1,
                    overwrite_x=True)[:, :PER]
                v = np.abs(corr) ** 2 / pw[pos][:, None]
                i = np.unravel_index(v.argmax(), v.shape)
                if mejor is None or v[i] > mejor[
                    "puntaje"]:
                    mejor = {"puntaje": float(v[i]),
                        "p": int(pos[i[0]]),
                        "k": int(i[1]), "fase": fase,
                        "pol": pol, "fo": fo, "t0": t0}
    return mejor
```

La función real repite esta búsqueda sobre varias posiciones de inicio, cuatro fases de reloj y las dos polaridades. Trabaja en bloques de 32 posiciones para aprovechar el cálculo vectorizado y varios núcleos, con `workers=-1`.

El factor `(-1j * pol) ** (n % 4)` **desgira** la fase que la modulación avanza un cuarto de vuelta por bit.

Cuantas más combinaciones se prueban, **más alto** llega el máximo por azar. El comentario recuerda que en ruido la cabecera puntúa entre 16 y 21; el umbral es 35.

**Código real** · `radiopases/kostka_debil.py`

```python
def _preparar(z, e, plantilla, ddf=0.0):
    """Ajusta fase y frecuencia con la cabecera y
    devuelve la señal normalizada y el estado
    inicial del decodificador."""
    M, _, _ = _secuencia()
    L = len(plantilla); p = e["p"]
    y = _simbolos(z, e["t0"],
        e["t0"] + (p + L) / BAUD + 0.20, e["fo"],
        e["fase"])
    r = y * (-1j * e["pol"]) ** (np.arange(len(y)) % 4)
    a = _canal(plantilla) * M[(np.arange(L)
          + e["k"]) % PER]
    n = np.arange(L)
    seg = r[p:p + L]
    fr = np.arange(-25, 25.01, 0.25)
    df = fr[int(np.argmax(
            [abs(np.sum(seg * a * np.exp(-2j * np.pi * f
                * n / BAUD))) for f in fr]))] + ddf
    c = np.sum(seg * a * np.exp(-2j * np.pi * df * n
          / BAUD))
    A = abs(c) / L
    rr = r * np.exp(-1j * (np.angle(c) + 2 * np.pi * df
          * (np.arange(len(r)) - p) / BAUD))
    ruido = max(np.mean(np.abs(rr[p:p + L] - A * a) ** 2),
        1e-20)
    s = np.r_[0, ((a[1:] * a[:-1]) > 0).astype(np.int64)]
    nr = s[17:] ^ s[5:-12] ^ s[:-17]
    hist = 0
    for i in range(17):
        hist |= int(s[L - 1 - i]) << i
    unos = 0
    for b in plantilla[::-1]:
        if not b:
            break
        unos += 1
    return {"y": (rr / A).astype(np.complex64),
        "s2": float(ruido / A ** 2), "ini": p + L,
        "hist": hist, "lv": int(nr[-1]),
        "a": float(a[-1]), "unos": unos,
        "esn0_db": float(10 * np.log10(A ** 2 / ruido))}
```

Con la cabecera hallada, ya hay una **referencia conocida**. Se mide la frecuencia residual probando de −25 a 25 Hz, la fase, la amplitud y el nivel de ruido. Además se reconstruye el **estado** interno con que el decodificador debe continuar: el registro del aleatorizador, el nivel, y cuántos unos seguidos quedaron al final.

## Escena 6: El haz

—Ahora el contenido. ¿Cuántos mensajes de 40 caracteres hay?

—Con 42 caracteres posibles, 42 elevado a 40.

—No terminarías nunca. ¿Y si decides carácter por carácter, quedándote siempre con el mejor?

NILO recordó el destello que engañaba a la elección voraz.

—Un error temprano sería irreversible. Guardaré los **mejores miles**.

### La búsqueda en haz

1. Cada **camino** es un texto parcial con su estado.
2. Se extiende cada camino con los 42 caracteres posibles.
3. Se puntúa cada extensión contra la señal.
4. Se conservan las 3500 mejores.
5. Se repite.

A diferencia de Viterbi, no garantiza hallar el óptimo: lo que se poda se pierde. A cambio, el coste queda acotado.

### La matemática de la puntuación

Para cada bit transmitido se calcula una evidencia `x`, positiva si la señal apoya lo que ese camino predice:

```text
 puntos += log( 2 / (1 + exp(-x)) )
```

Es el **logaritmo de la verosimilitud** comparada con lanzar una moneda. Los logaritmos convierten productos de probabilidades en sumas y evitan números que se desvanecen. A cada carácter se le suma además su probabilidad previa.

Esta es la **decisión blanda**: un bit dudoso casi no pesa; uno claro pesa mucho. Decidir cada bit antes de tiempo tiraría esa información.

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- 4) decodificador por secuencias
def _paso(S, y, s2, g1, g2, bits, mask):
    """avanza un bit de datos (con relleno HDLC) en los
    caminos marcados; cada camino sigue su propia
    fase"""
    hist, lv, a, unos, pos, met, ph, nu = S

    def uno(bv, m):
        nonlocal hist, lv, a, pos, met, ph, nu
        lv = np.where(m, lv ^ (1 - bv), lv)
        s = lv ^ ((hist >> 11) & 1) ^ ((hist >> 16) & 1)
        hist = np.where(m, ((hist << 1) | s) & 0x1FFFF,
            hist)
        a = np.where(m, a * (2 * s - 1),
            a).astype(np.float32)
        v = y[np.minimum(pos,
              len(y) - 1)] * (np.cos(ph) - 1j
            * np.sin(ph))
        x = (4 / s2) * v.real * a
        inc = np.where(pos < len(y),
            0.6931 - np.logaddexp(0, -x), -0.7)
        met = np.where(m, met + inc,
            met).astype(np.float32)
        if g1:
            err = np.clip(v.imag * a, -1.2,
                1.2) * np.tanh(np.abs(x) / 2)
            nu = np.where(m, nu + g2 * err,
                nu).astype(np.float32)
            ph = np.where(m, ph + g1 * err + nu,
                ph).astype(np.float32)
        pos = np.where(m, pos + 1, pos)

    uno(bits, mask)
    unos = np.where(mask, np.where(bits == 1, unos + 1,
          0), unos)
    relleno = mask & (unos == 5)
    if relleno.any():
        uno(np.zeros_like(lv), relleno)
        unos = np.where(relleno, 0, unos)
    return (hist, lv, a, unos, pos, met, ph, nu)
```

`_paso` avanza **un bit** en miles de caminos a la vez, con arreglos paralelos: historial, nivel, signo, unos seguidos, posición, puntos, fase y frecuencia. `np.where(máscara, nuevo, viejo)` actualiza solo los que corresponden: así los caminos que necesitan un bit de **relleno** avanzan un paso extra.

Cada camino lleva su **propio seguimiento de fase**: un lazo que corrige fase y frecuencia según su propia hipótesis. El camino correcto se sincroniza mejor.

**Código real** · `radiopases/kostka_debil.py`

```python
def decodificar_secuencia(pre, hdr, g1=0.015, g2=0.0001,
    ancho=3500, maxlen=130, final=1200):
    """Devuelve (metrica, texto) del mejor camino que
    termina en FCS+banderas."""
    y = pre["y"]; s2 = pre["s2"]
    i64 = lambda v: np.array([v], np.int64)
    f32 = lambda v: np.array([v], np.float32)
    S = (i64(pre["hist"]), i64(pre["lv"]), f32(pre["a"]),
        i64(pre["unos"]), i64(pre["ini"]), f32(0), f32(0),
        f32(0))
    texto = np.zeros((1, 0), np.int8)
    na = len(_CODES)
    mejor = (-np.inf, "")
    for n in range(maxlen):
        B = len(S[0])
        T = tuple(np.repeat(v, na) for v in S)
        ch = np.tile(_CODES, B)
        idx = np.tile(np.arange(na), B)
        todos = np.ones(B * na, bool)
        for i in range(8):
            T = _paso(T, y, s2, g1, g2, (ch >> i) & 1,
                todos)
        met = T[5] + _PRIOR[idx]; k = min(ancho, len(met))
        sel = np.argpartition(-met, k - 1)[:k]
        sel = sel[np.argsort(-met[sel])]
        S = tuple(v[sel] for v in T)
        S = S[:5] + (met[sel],) + S[6:]
        texto = np.concatenate([texto[sel // na],
              idx[sel][:, None].astype(np.int8)], 1)
        # intento de cierre: FCS calculado + banderas
        if n >= 1:
            m = min(final, len(sel))
            cad = ["".join(ALFA[j] for j in texto[q])
                for q in range(m)]
            fcs = np.array(
                [K.crc16_x25(hdr + c.encode("ascii"))
                  for c in cad], np.int64)
            F = tuple(v[:m].copy() for v in S)
            todo = np.ones(m, bool)
            for i in range(16):
                F = _paso(F, y, s2, g1, g2,
                    (fcs >> i) & 1, todo)
            hist, lv, a, _, pos, mt, ph, nu = F
            for _ in range(2):
                for b in (0, 1, 1, 1, 1, 1, 1, 0):
                    lv = lv ^ (1 - b)
                    s = lv ^ ((hist >> 11)
                        & 1) ^ ((hist >> 16) & 1)
                    hist = ((hist << 1) | s) & 0x1FFFF
                    a = a * (2 * s - 1)
                    v = y[np.minimum(pos,
                          len(y) - 1)] * (np.cos(ph) - 1j
                        * np.sin(ph))
                    x = (4 / s2) * v.real * a
                    mt = mt + np.where(pos < len(y),
                        0.6931 - np.logaddexp(0, -x),
                        -0.7)
                    pos = pos + 1
                    ph = ph + nu
            j = int(np.argmax(mt))
            if mt[j] - 4.0 > mejor[0]:
                mejor = (float(mt[j] - 4.0), cad[j])
        if n > 30 and S[5][0] < mejor[0] - 25:
            break
    return mejor
```

No se sabe dónde termina el mensaje. Tras cada carácter, el programa **intenta cerrar**: calcula el FCS del texto, lo añade junto con dos banderas y mide qué tal encaja con la señal. Un cierre que coincida con lo recibido suma puntos; los demás los pierden. Aquí está la razón de la advertencia: el FCS ayuda a **puntuar**, así que ya no verifica.

La búsqueda termina cuando el mejor camino abierto cae muy por debajo del mejor cierre.

## Escena 7: El juicio

—Tu decodificador **siempre** devuelve un texto —dijo Vantor—. Incluso con ruido. Ahora construye el tribunal que lo juzgue.

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- acuerdo y reglas de aceptacion
def acordar(textos, total=None):
    """Campo a campo: valor mayoritario mientras al
    menos 3 de 5 lecturas coincidan. La confianza
    nunca sube hacia el final. En balizas U: campos
    0-8 'firme' solo con 4 o mas votos; 9-10 como
    mucho 'probable'; despues 'dudoso'. Los otros
    tipos no se han probado con señal real: como
    mucho 'probable'."""
    total = total or len(textos)
    partes = [t.split(",") for t in textos]
    if not partes:
        return []
    tipo = Counter(p[0] for p in partes).most_common(1)[
        0][0]
    out = []; nivel = 0; vivos = partes
    for i in range(20):
        votos = Counter(p[i].strip("\r\n") for p in vivos
            if len(p) > i)
        if not votos:
            break
        valor, n = votos.most_common(1)[0]
        if n < max(2,
            int(np.ceil(0.6 * total))) or not valor:
            break
        # en la baliza U el resto son enteros
        if tipo == "U" and i not in (0,
            9) and not re.fullmatch(r"-?\d+", valor):
            break
        este = 0 if n >= int(np.ceil(0.8 * total)) else 1
        if tipo == "U":
            este = max(este,
                0 if i <= 8 else 1 if i <= 10 else 2)
        else:
            este = max(este, 1)
        nivel = max(nivel, este)
        out.append({"indice": i, "valor": valor,
              "votos": n, "de": total,
              "confianza": ("firme", "probable",
                "dudoso")[nivel]})
        vivos = [p for p in vivos if len(p) > i
            and p[i].strip("\r\n") == valor]
    return out


def coherencia_contadores(rafagas, tolerancia=2.0):
    """Entre balizas U, el contador total debe avanzar
    lo mismo que el tiempo de la grabacion. Devuelve
    lista de comparaciones."""
    us = [r for r in rafagas if r["tipo"] == "U"
        and len(r["campos"]) >= 3]
    out = []
    for a, b in zip(us, us[1:]):
        try:
            d = int(b["campos"][2]["valor"]) - int(
                a["campos"][2]["valor"])
        except ValueError:
            continue
        dt_ = b["t"] - a["t"]
        out.append({"entre": [round(a["t"], 1),
                round(b["t"], 1)], "contador_s": d,
              "grabacion_s": round(dt_, 2),
              "coincide": bool(
                abs(d - dt_) <= tolerancia)})
    return out
```

`acordar` avanza campo por campo entre las lecturas de **distintas configuraciones**. Solo sigue mientras al menos el 60 % coincidan. La confianza **nunca sube** hacia el final: en un decodificador secuencial, lo que viene después depende de lo anterior. En balizas de tipo U, los campos posteriores nunca llegan a «firme».

La coherencia de contadores es la prueba más bella del módulo. Si dos balizas traen un contador de segundos, la diferencia entre ambos debe igualar el tiempo que pasó **en la grabación**. Es un testigo que la búsqueda de cada baliza no usó.

**Experimento** · lecturas que se contradicen

```python
from radiopases.kostka_debil import acordar

lecturas = [
    "U,111111,222222,3,0,2150,2201",
    "U,111111,222222,3,0,2150,2209",
    "U,111111,222222,3,0,2150,8817",
    "U,111111,222222,3,0,7730,1000",
    "U,111111,222227,3,1,2150,2201"]
for c in acordar(lecturas):
    print(f"campo {c['indice']}: "
          f"{c['valor']:7} {c['votos']}/"
          f"{c['de']} {c['confianza']}")
```

Salida:

```text
campo 0: U       5/5 firme
campo 1: 111111  5/5 firme
campo 2: 222222  4/5 firme
campo 3: 3       4/5 firme
campo 4: 0       4/5 firme
campo 5: 2150    3/5 probable
```

Las lecturas del experimento son inventadas. Observa dónde se **detiene** la lista.

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- programa principal
def buscar(z, fd=None, log=print,
    progreso=lambda p: None):
    """z = IQ complejo a 48 kS/s centrado en el
    satelite. fd = Doppler corregido por muestra
    (Hz) o None si no se corrigio. Devuelve
    {rafagas:[...], descartadas:int, candidatas:int,
    coherencia:[...], limpieza:bool}."""
    z = np.asarray(z).astype(np.complex64)
    z = z / (np.sqrt(np.mean(np.abs(z) ** 2)) + 1e-12)
    if fd is not None:
        log("KOSTKA señal débil: atenuando "
            "interferencias fijas en tierra…")
        zl = limpiar(z, fd)
    else:
        zl = z
    progreso(0.04)
    cand = detectar_rafagas(zl)
    log(f"KOSTKA señal débil: {len(cand)} ráfaga(s) "
        f"candidata(s) de 9600 Bd")
    progreso(0.08)
    entradas = [zl.astype(np.complex128), None]
    pl = _bits(bytes_cabecera(), 24)
    pl_falsa = _bits(bytes_cabecera(INDICATIVO_FALSO), 24)
    hdr = bytes_cabecera()
    rafagas, descartadas = [], 0
    for num, (T, punt, fo) in enumerate(sorted(cand)):
        base = 0.08 + 0.92 * num / max(1, len(cand))
        tramo = 0.92 / max(1, len(cand))
        progreso(base)
        if T < 0.2 or T * FS > len(z) - int(0.4 * FS):
            continue
        e = buscar_cabecera(entradas[0], T - VENTANA[0],
            T + VENTANA[1], fo, pl)
        if not e or e["puntaje"] < UMBRAL_CABECERA:
            descartadas += 1
            continue
        if entradas[1] is None:
            entradas[1] = fftconvolve(entradas[0],
                firwin(255, 6500, fs=FS), "same")
        lecturas = []
        for i, (g1, g2, ddf,
            filtro) in enumerate(CONFIGS):
            pre = _preparar(entradas[filtro], e, pl, ddf)
            lecturas.append(decodificar_secuencia(pre,
                  hdr, g1, g2)[1])
            progreso(base + tramo * (0.3 + 0.6 * (i + 1)
                  / len(CONFIGS)))
            # si las dos primeras lecturas no tienen forma
            # de baliza, no merece seguir
            if i == 1 and not any(PREFIJOS.match(t)
                for t in lecturas):
                break
        buenas = [t for t in lecturas
            if PREFIJOS.match(t)]
        campos = acordar(buenas,
            len(CONFIGS)) if len(buenas) >= 3 else []
        if len(campos) < 3:
            descartadas += 1
            continue
        ef = buscar_cabecera(entradas[0], T - VENTANA[0],
            T + VENTANA[1], fo, pl_falsa)
        falso = ef["puntaje"] if ef else 0.0
        if e["puntaje"] < MARGEN_FALSO * falso:
            log(f"KOSTKA señal débil: ráfaga {T:.1f} s "
                f"descartada (el indicativo falso "
                f"puntúa {falso:.0f} frente a "
                f"{e['puntaje']:.0f})")
            descartadas += 1
            continue
        t_cab = e["t0"] + (e["p"] * SPS + e["fase"]) / (FS
            * UP)
        r = {"t": float(t_cab),
            "tipo": campos[0]["valor"], "campos": campos,
            "texto": ",".join(c["valor"] for c in campos),
            "puntaje_cabecera": round(e["puntaje"], 1),
            "puntaje_indicativo_falso": round(falso, 1),
            "puntaje_rafaga": round(punt),
            "lecturas": lecturas}
        rafagas.append(r)
        log(f"KOSTKA señal débil: ráfaga {t_cab:.1f} s "
            f"-> {r['texto']}  (sin CRC verificado)")
    progreso(1.0)
    return {"rafagas": rafagas, "candidatas": len(cand),
        "descartadas": descartadas,
        "coherencia": coherencia_contadores(rafagas),
        "limpieza": fd is not None}
```

El programa principal encadena los **controles**:

1. La cabecera debe superar su umbral.
2. Se prueban 5 configuraciones. Si las dos primeras no tienen forma de baliza, se abandona.
3. Al menos 3 lecturas deben cumplir el formato.
4. Deben acordarse al menos 3 campos.
5. **El indicativo falso:** se repite la búsqueda de cabecera con `OK9ZZZ`, un indicativo falso. El verdadero debe puntuar al menos 1,15 veces más.

—¿Por qué un indicativo falso? —preguntó Vantor.

—Es un control. Misma señal, misma búsqueda, misma libertad. Si la mentira encaja casi igual que la verdad, la coincidencia no distingue nada.

Estos controles reducen el riesgo. No lo eliminan, y ni los acuerdos entre configuraciones son independientes: comparten la grabación y las mismas suposiciones.

> **Bitácora.** Lo que usas para buscar ya no sirve para confirmar. Confirma con algo que la búsqueda no haya tocado.

## Escena 8: El pase completo

`kostka_pase.py` une las piezas y prepara un informe.

**Código real** · `radiopases/kostka_pase.py`

```python
NOMBRES = {"uptime_min": ("U", "Tiempo total encendido",
      "min"), "reinicios": ("R", "Reinicios del radio",
      ""), "temp_mcu_c": ("T",
      "Temperatura del microcontrolador", "°C"),
    "temp_pa_c": ("P", "Temperatura del amplificador",
      "°C")}
EN = {"uptime_min": "total uptime (min)",
    "reinicios": "radio resets",
    "temp_mcu_c": "MCU temperature (degC)",
    "temp_pa_c": "PA temperature (degC)"}
```

**Código real** · `radiopases/kostka_pase.py`

```python
def leer_iq(ruta):
    """(fs, IQ complejo) de un WAV estereo I=izquierda
    Q=derecha, o None."""
    try:
        fs, q = wavfile.read(str(ruta), mmap=True)
    except Exception:
        return None
    if q.ndim != 2 or q.shape[1] != 2 or fs < 38400:
        return None
    return fs, q[:, 0].astype(np.float32) + 1j * q[:,
        1].astype(np.float32)


def ancho_iq(fs, z):
    """Semiancho (Hz) hasta donde el IQ conserva su
    ruido de fondo. Detecta un filtro de canal
    estrecho."""
    n = min(len(z), int(fs * 60)); ini = (len(z) - n) // 2
    f, p = welch(np.asarray(z[ini:ini + n]), fs,
        nperseg=4096, return_onesided=False,
        average="median")
    o = np.argsort(f)
    f = f[o]
    p = 10 * np.log10(p[o] + 1e-20)
    ref = np.median(p[(np.abs(f) > 1000)
          & (np.abs(f) < 3500)])
    anchos = []
    for signo in (1, -1):
        m = signo * f > 1000
        fa = np.abs(f[m])
        pa = p[m]
        orden = np.argsort(fa)
        fa, pa = fa[orden], pa[orden]
        suave = np.convolve(pa, np.ones(9) / 9, "same")
        cae = np.flatnonzero((suave < ref - 10)
            & (fa > 2000))
        anchos.append(float(fa[cae[0]]) if len(cae)
            else fs / 2)
    return min(anchos)


def doppler_por_muestra(tle, utc0, n, fs, f_hz, perfil):
    """Doppler (Hz, positivo = se recibe por encima)
    muestra a muestra, calculado con el TLE."""
    import ephem
    from . import sat
    o, _, _ = sat.observador(perfil)
    s = ephem.readtle(*tle)
    ts = np.arange(0, n / fs + 2.0, 1.0)
    fd = []
    for k in ts:
        o.date = utc0 + dt.timedelta(seconds=float(k))
        s.compute(o)
        fd.append(-s.range_velocity / 299792458 * f_hz)
    return np.interp(np.arange(n) / fs, ts, fd)


def senal_debil(fs, z, utc0, tle, perfil, rx, f_hz, log,
    progreso):
    """Prepara el IQ (48 kS/s, centrado en el satelite)
    y lanza el decodificador de señal debil."""
    if fs != 48000:
        z = resample_poly(np.asarray(z), 48000, fs)
        fs = 48000
    z = np.asarray(z).astype(np.complex64); fd = None
    corregido = (rx or {}).get("doppler_correction")
    if corregido is not None and tle:
        fd = doppler_por_muestra(tle, utc0, len(z), fs,
            f_hz, perfil)
        # IQ sin corregir: se corrige aqui
        if not corregido:
            z = (z * np.exp(-2j * np.pi * np.cumsum(fd)
                  / fs)).astype(np.complex64)
    return kostka_debil.buscar(z, fd, log=log,
        progreso=progreso)
```

`leer_iq` interpreta un WAV de dos canales como números complejos: izquierda I, derecha Q. `mmap=True` evita leer de golpe todo el archivo.

`ancho_iq` responde una pregunta práctica: ¿la grabación se hizo con un filtro demasiado estrecho? Mide el espectro con el método de **Welch**, promediando muchos tramos, y busca dónde el ruido cae 10 dB. Si es menos de ±7 kHz, avisa y dice cómo grabar la próxima vez.

`senal_debil` deja el IQ en 48 000 muestras y centrado. Lee un campo del `_pass.json` para saber si el grabador ya había corregido el Doppler: corregir dos veces sería tan malo como no corregir.

**Código real** · `radiopases/kostka_pase.py`

```python
def campos_debil(r):
    """Une cada campo leido con su nombre, unidad y
    escala segun la documentacion de KOSTKA."""
    tipo = r["tipo"]
    claves = [c["valor"] for c in r["campos"]]
    if tipo == "U":
        claves = (claves + ["?"] * 14)[:14]
    base = kostka.parsear_telemetria(",".join(claves))
    por_indice = base["campos"] if tipo == "U" else [
        None] + base["campos"]
    out = []
    for c in r["campos"]:
        d = por_indice[c["indice"]] if c["indice"] < len(
            por_indice) else None
        out.append({**c,
              "etiqueta": d["etiqueta"] if d
              else ("Tipo" if c["indice"] == 0
                else f"Campo {c['indice'] + 1}"),
              "unidad": d["unidad"] if d else "",
              "mostrado": d["valor"] if d
              else c["valor"]})
    return out


def analizar(x, ruta_iq, utc0, tle, perfil, carpeta_res,
    log=print, progreso=lambda p: None, rx=None,
    f_hz=436.87e6, debil_on=True,
    progreso_debil=lambda p: None):
    from . import sat
    avisos = []
    iso = lambda t: t.isoformat(timespec="seconds")
    mensajes = kostka.decodificar_cw_completo(x)
    for k, m in enumerate(mensajes, 1):
        u = utc0 + dt.timedelta(seconds=m["t0"])
        elev, _, _ = sat.en_instante(tle, u, perfil)
        m.update({"n": k, "utc": iso(u),
              "elev": round(elev)})
        if "uptime_min" in m["campos"]:
            m["arranque_estimado_utc"] = iso(
                kostka.arranque_estimado(u,
                  m["campos"]["uptime_min"]))
        a = max(0, int((m["t0"] - 1) * 48000))
        b = min(len(x), int((m["t1"] + 1) * 48000))
        if not m.get("deriva"):
            y = sosfiltfilt(butter(4,
                  [m["tono_hz"] - 80, m["tono_hz"] + 80],
                  "band", fs=48000, output="sos"), x[a:b])
            y = np.clip(y / (np.percentile(np.abs(y),
                    99.7) + 1e-12) * 0.85, -0.95, 0.95)
            w = carpeta_res / f"kostka_cw_{k}.wav"
            cw.guardar_wav(y, w)
            m["audio"] = str(w.resolve().relative_to(
                  C.DATOS.resolve())).replace("\\", "/")
        log(f"KOSTKA CW #{k}: "
            f"{m['t0']:.0f}-{m['t1']:.0f} s, "
            f"{m['wpm']} ppm, datos "
            f"{m['campos'] or 'ninguno'}")
    progreso(0.3)

    iq = leer_iq(ruta_iq) if ruta_iq else None
    ancho = None
    if iq:
        fs, z = iq
        ancho = ancho_iq(fs, z)
        fuente = "IQ de banda base"
        if ancho < 7000:
            avisos.append(f"Tu IQ está filtrado: ya cae "
                f"10 dB a ±{ancho / 1000:.1f} kHz. La "
                f"telemetría de 9600 baudios necesita "
                f"al menos ±7 kHz (se recomienda un "
                f"receptor de 20 kHz en total): "
                "con esta grabación es muy difícil o "
                "imposible decodificarla. En el "
                "próximo pase no uses el modo CW 8k.")
        senal, es_iq = z, True
    else:
        fs, senal, es_iq, fuente = (48000, x, False,
            "audio")
        avisos.append("No hay archivo IQ. La telemetría "
            "de 9600 baudios solo puede salir de un "
            "audio de discriminador FM sin filtro de "
            "voz ni de-énfasis; " "con audio en modo "
            "CW/USB o de un radio portátil lo normal "
            "es que no salga. Carga el ZIP completo de "
            "la captura SDR (incluye el IQ).")
    log(f"KOSTKA 9600 Bd: buscando tramas AX.25 G3RUH "
        f"en el {fuente}…")
    unicas = kostka.decodificar_g3ruh(senal, fs, es_iq,
        progreso=lambda p: progreso(0.3 + 0.7 * p))
    tramas, otras, azar = kostka.clasificar_tramas(unicas,
        perfil.get("indicativo", ""))
    for f in tramas + otras:
        f["utc"] = iso(utc0
            + dt.timedelta(seconds=f["t"]))
    log(f"KOSTKA 9600 Bd: {len(tramas)} trama(s) de "
        f"OK0KST, {len(otras)} de otras estaciones, "
        f"{azar} coincidencia(s) de CRC sin indicativo "
        f"(descartadas)")
    baliza = [f for f in tramas if f["tipo"] == "baliza"]
    digi = [f for f in tramas
        if f["tipo"] == "digipeater"]

    debil = None
    if debil_on and iq and not baliza and ancho >= 7000:
        log("KOSTKA: el decodificador normal no sacó "
            "balizas; empieza la lectura de señal "
            "débil (puede tardar entre 5 y 15 minutos)")
        try:
            debil = senal_debil(iq[0], iq[1], utc0, tle,
                perfil, rx, f_hz, log, progreso_debil)
            for r in debil["rafagas"]:
                u = utc0 + dt.timedelta(seconds=r["t"])
                r["utc"] = iso(u)
                r["campos"] = campos_debil(r)
                r["elev"] = round(sat.en_instante(tle, u,
                      perfil)[0])
            log(f"KOSTKA señal débil: "
                f"{len(debil['rafagas'])} baliza(s) "
                f"leída(s) sin CRC verificado, "
                f"{debil['descartadas']} candidata(s) "
                f"descartada(s)")
        except Exception as e:
            log(f"KOSTKA señal débil: error "
                f"{type(e).__name__}: {e}")
            avisos.append(f"La lectura de señal débil "
                f"falló ({type(e).__name__}).")
    return {"debil": debil, "cw": mensajes,
        "tramas": tramas, "otras_tramas": otras,
        "crc_descartadas": azar, "fuente_9k6": fuente,
        "iq_semiancho_hz": None if ancho is None
        else round(ancho), "avisos": avisos,
        "qsl_paquetes": bool(baliza or digi),
        "n_balizas": len(baliza), "n_digi": len(digi)}
```

`analizar` sigue una **escalada**: primero la baliza CW; después el decodificador normal; la lectura débil solo si no salió ninguna baliza y la grabación tiene anchura suficiente. Lo caro y delicado se usa **al final**. Antes de empezar, avisa de que puede tardar entre 5 y 15 minutos.

**Código real** · `radiopases/kostka_pase.py`

```python
def veredicto(k):
    if k["tramas"]:
        return (f"KOSTKA: TRAMA AX.25 DECODIFICADA "
            f"({len(k['tramas'])})")
    if (k.get("debil") or {}).get("rafagas"):
        return (f"KOSTKA: TELEMETRÍA 9600 RECUPERADA "
            f"SIN CRC ({len(k['debil']['rafagas'])} "
            f"baliza(s), por confirmar)")
    if k["cw"]:
        n = max(len(m["campos"]) for m in k["cw"])
        return (f"KOSTKA: BALIZA CW "
            f"{'DECODIFICADA' if n == 4 else 'PARCIAL'}"
            f" ({n}/4 datos)")
    return None


def resumen_md(k):
    L = ["", "## KOSTKA"]
    for m in k["cw"]:
        L.append(f"- CW #{m['n']} · {m['utc'][11:19]} "
            f"UTC · elevación {m['elev']}° · "
            f"{m['wpm']} ppm")
        L.append(f"  - lectura de ejemplo: "
            f"`{m['texto_literal']}`")
        for c, v in _ordenados(m):
            L.append(f"  - {NOMBRES[c][0]} · "
                f"{NOMBRES[c][1]}: **"
                f"{f'{v} {NOMBRES[c][2]}'.strip()}** — "
                f"{_confianza(m, c)}")
        if m.get("arranque_estimado_utc"):
            L.append(f"  - encendido total contado "
                f"hacia atrás: "
                f"{m['arranque_estimado_utc'].replace(
                    'T', ' ')}"
                f" UTC (no descuenta apagados)")
    if not k["cw"]:
        L.append("- CW: no se reconoció la baliza")
    L.append(f"- Telemetría 9600 Bd "
        f"({k['fuente_9k6']}): {k['n_balizas']} baliza("
        f"s), {k['n_digi']} por digipeater")
    for f in k["tramas"]:
        L.append(f"  - {f['utc'][11:19]} UTC · "
            f"{f['tipo']} · {f['origen']}>"
            f"{f['destino']} · `{f['info_texto']}`")
        for c in (f.get("telemetria") or {}).get("campos",
            []):
            L.append(f"    - {c['etiqueta']}: "
                f"{c['valor']} {c['unidad']}")
    L += resumen_debil(k)
    L += [f"- ⚠ {a}" for a in k["avisos"]]
    return L


def resumen_debil(k):
    d = k.get("debil")
    if not d:
        return []
    if not d["rafagas"]:
        return [f"- Señal débil: {d['candidatas']} "
            f"ráfaga(s) candidata(s), ninguna se pudo "
            f"leer"]
    L = ["", "### Lectura de señal débil (SIN CRC "
        "verificado, por confirmar)"]
    for r in d["rafagas"]:
        L.append(f"- {r['utc'][11:19]} UTC · elevación "
            f"{r.get('elev', '?')}° · cabecera "
            f"{r['puntaje_cabecera']} (indicativo "
            f"falso {r['puntaje_indicativo_falso']})")
        L.append(f"  - `{r['texto']}`")
        for c in r["campos"]:
            L.append(f"    - {c['etiqueta']}: "
                f"{c['mostrado']} {c['unidad']} — "
                f"{c['confianza']} ({c['votos']}/"
                f"{c['de']} lecturas)")
    for c in d["coherencia"]:
        L.append(f"- Contadores: avanzan "
            f"{c['contador_s']} s y en tu grabación "
            f"pasaron {c['grabacion_s']} s -> "
            f"{'COINCIDE' if c['coincide']
                else 'NO coincide'}"
          )
    L.append("- El FCS se calcula dentro de la "
        "búsqueda: no demuestra que la lectura sea "
        "correcta.")
    return L


def _ordenados(m):
    return [(c, m["campos"][c]) for c in NOMBRES
        if c in m["campos"]]


def _confianza(m, c):
    d = m["detalle"][c]
    t = (f"coincide en {d['lecturas']} de {d['de']} "
        f"lecturas")
    if not d["literales"]:
        t += ("; SOLO al recuperar un punto desvanecido "
            "(dudoso)")
    if c == "uptime_min" and m.get("u_inferida"):
        t += ("; la letra U no se leyó limpia (se "
            "infiere por el formato)")
    return t
```

El veredicto tiene **grados** con palabras distintas: trama decodificada; telemetría recuperada **sin CRC**, por confirmar; baliza CW completa o parcial. `_confianza` traduce el detalle de la votación a una frase, e incluye la advertencia si un dato **solo** apareció al recuperar un punto desvanecido.

**Código real** · `radiopases/kostka_pase.py`

```python
def _kiss(tramas):
    out = bytearray()
    for f in tramas:
        d = bytes.fromhex(f["hex"]).replace(b"\xdb",
            b"\xdb\xdd").replace(b"\xc0", b"\xdb\xdc")
        out += b"\xc0\x00" + d + b"\xc0"
    return bytes(out)
```

### El formato KISS

**KISS** es un formato sencillo para guardar tramas. Cada una se encierra entre bytes `C0`. Si un `C0` aparece **dentro** de los datos, se sustituye por el par `DB DC`; y un `DB` por `DB DD`.

El **orden importa**: primero se escapa `DB`.

**Experimento** · el orden de los escapes

```python
def kiss(d, bien=True):
    pasos = [(b"\xdb", b"\xdb\xdd"),
             (b"\xc0", b"\xdb\xdc")]
    if not bien:
        pasos.reverse()
    for a, b in pasos:
        d = d.replace(a, b)
    return d.hex(" ")

dato = bytes([0x41, 0xC0, 0x42])
print("correcto :", kiss(dato))
print("al reves :", kiss(dato, False))
```

Salida:

```text
correcto : 41 db dc 42
al reves : 41 db dd dc 42
```

Al revés, el `DB` que acaba de crearse se vuelve a escapar y el dato se corrompe.

**Código real** · `radiopases/kostka_pase.py`

```python
def crear_reporte(res, destino):
    """Carpeta (y ZIP) con el borrador del correo en
    ingles y los datos. Solo locator de 4
    caracteres."""
    k = res.get("kostka")
    dr = ((k or {}).get("debil")
        or {}).get("rafagas") or []
    if not k or not (k["cw"] or k["tramas"] or dr):
        return None
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    for viejo in destino.iterdir():
        if viejo.is_file():
            viejo.unlink()
    perfil = C.cargar_perfil()
    call = perfil.get("indicativo", "")
    grid = C.grid_publico(perfil)
    e = res["estacion"]
    firma = (perfil.get("nombre") or "[your name]")
    ini = res["inicio_utc"][:19].replace("T", " ")
    if k["qsl_paquetes"]:
        asunto = (f"KOSTKA AX.25 reception report - "
            f"{call} - {ini[:10]}")
        intro = (f"I decoded {k['n_balizas']} beacon "
            f"frame(s) and {k['n_digi']} digipeated "
            f"frame(s), each with a valid CRC-16, and "
            f"I am glad to send them to you. "
            "If you issue QSL cards for packet "
            "reception, I would be happy to receive "
            "one.")
    elif dr:
        asunto = (f"KOSTKA 9k6 reception report (no "
            f"verified CRC) - {call} - {ini[:10]}")
        intro = ("I would like to share a partial "
            "reception of your 9k6 beacon. The signal "
            "was too weak for a standard decoder, so I "
            "used a soft-decision " "sequence decoder. I "
            "do NOT have a frame with an independently "
            "verified CRC: please check the values "
            "below against your logs. " "If you issue "
            "QSL cards and this kind of reception "
            "qualifies, I would be very happy to "
            "receive one.")
    else:
        asunto = (f"KOSTKA CW reception report - {call} "
            f"- {ini[:10]}")
        intro = ("I would like to share a reception of "
            "your CW beacon. I did not decode any "
            "AX.25 packet in this recording, so this "
            "is a CW report only.")
    L = [f"SUBJECT: {asunto}", "", "Dear KOSTKA team,",
        "", intro, "", f"Station: {call}, locator {grid}",
        f"Radio: {e.get('radio', '')}   Antenna: "
        f"{e.get('antena', '')}", f"Recording start: "
        f"{ini} UTC   Frequency: {res['freq_mhz']:.3f} "
        f"MHz", ""]
    for m in k["cw"]:
        L.append(f"CW beacon at {m['utc'][11:19]} UTC "
            f"(elevation about {m['elev']} deg, about "
            f"{round(m['wpm'])} WPM):")
        for c, v in _ordenados(m):
            d = m["detalle"][c]
            nota = (f"agreed in {d['lecturas']} of "
                f"{d['de']} decoder settings")
            if not d["literales"]:
                nota += ("; ONLY after recovering a "
                    "faded dot - please treat as "
                    "uncertain")
            if c == "uptime_min" and m.get("u_inferida"):
                nota += ("; the letter U was not copied "
                    "cleanly, inferred from your format")
            L.append(f"  - {EN[c]}: {v}  ({nota})")
    if k["cw"]:
        L += ["", "Method: my own software reads the "
            "audio with several filter and threshold "
            "settings and takes the majority value, "
            "using the published beacon format. It is "
            "not a blind copy."]
    if k["tramas"]:
        L += ["", "AX.25 frames (details in frames.csv "
            "and frames.kss, KISS format):"]
        L += [f"  - {f['utc'].replace('T', ' ')} UTC  "
            f"{f['origen']}>{f['destino']}"
            f"{(' via ' + ','.join(f['via'])) if f['via']
                else ''}"
            f"  {f['info_texto'][:90]}"
            for f in k["tramas"][:40]]
    if dr:
        L += ["", "9k6 beacons recovered by soft "
            "decision (no verified CRC; doubtful "
            "fields omitted):"]
        for r in dr:
            L.append(f"  - {r['utc'].replace('T', ' ')} "
                f"UTC (elevation about "
                f"{r.get('elev', '?')} deg): "
                + ",".join(c["valor"] for c in r["campos"]
                  if c["confianza"] != "dudoso"))
            prob = [str(c["indice"] + 1)
                for c in r["campos"]
                if c["confianza"] == "probable"]
            if prob:
                L.append(f"    (less certain CSV "
                    f"positions: {', '.join(prob)})")
        for c in k["debil"]["coherencia"]:
            if c["coincide"]:
                L.append(f"  The uptime counters "
                    f"advance by {c['contador_s']} s; "
                    f"the bursts are "
                    f"{c['grabacion_s']:.1f} s apart "
                    f"in my recording.")
        L.append("  The FCS is computed inside the "
            "decoder search, so it is not evidence by "
            "itself.")
    L += ["", "I can also send the audio or IQ recording "
        "if it is useful.", "", "73,",
        f"{firma} - {call}"]
    (destino / "email_draft_EN.txt").write_text(
        "\n".join(L) + "\n", encoding="utf-8")
    if k["cw"]:
        with open(destino / "cw_beacon.csv", "w",
            newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["utc", "field", "value",
                  "agreeing_settings", "total_settings",
                  "settings_without_recovery",
                  "example_copy"])
            for m in k["cw"]:
                for c, v in m["campos"].items():
                    d = m["detalle"][c]
                    w.writerow([C.celda_csv(x)
                          for x in (m["utc"], EN[c], v,
                            d["lecturas"], d["de"],
                            d["literales"],
                            m["texto_literal"])])
    if dr:
        with open(destino
            / "weak_signal_fields_NO_CRC.csv", "w",
            newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["utc", "position", "field_raw",
                  "confidence", "agreeing_readings",
                  "total_readings", "crc_verified"])
            for r in dr:
                for c in r["campos"]:
                    w.writerow([r["utc"], c["indice"] + 1,
                          C.celda_csv(c["valor"]),
                          {"firme": "high",
                            "probable": "medium",
                            "dudoso": "low"}[
                            c["confianza"]], c["votos"],
                          c["de"], "no"])
    if k["tramas"]:
        with open(destino / "frames.csv", "w", newline="",
            encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["utc", "type", "source",
                  "destination", "via", "info_text",
                  "hex_without_crc"])
            for f in k["tramas"]:
                w.writerow([C.celda_csv(x)
                      for x in (f["utc"], f["tipo"],
                        f["origen"], f["destino"],
                        " ".join(f["via"]),
                        f["info_texto"], f["hex"])])
        (destino / "frames.kss").write_bytes(
            _kiss(k["tramas"]))
    estado = ("SI: hay paquetes AX.25 verificados (CRC "
        "correcto e indicativo OK0KST). Puedes pedir "
        "la QSL de paquetes." if k["qsl_paquetes"]
        else "POR CONFIRMAR: hay lecturas de señal debil "
        "SIN CRC verificado. El borrador lo dice "
        "claramente y deja que el equipo decida; no "
        "las presentes como paquetes verificados." if dr
        else "TODAVIA NO: no hay paquetes AX.25 ni uso "
        "del digipeater en esta grabacion. El borrador "
        "es solo un reporte de CW y no pide esa QSL.")
    es = ["REPORTE PARA KOSTKA - LEEME", "",
        f"¿Cumple para la QSL de paquetes? {estado}", "",
        "Nada se ha enviado. Pasos:", "1. Revisa email_dr"
        "aft_EN.txt y compara los datos con tu audio.",
        "2. Envialo tu al contacto oficial del equipo: "
        "pega el texto y adjunta los CSV (y frames.kss "
        "si existe).", "3. SatNOGS: para aportar como "
        "estacion necesitas crear tu cuenta y tu "
        "propia estacion (https://wiki.satnogs.org/Main"
        "_Page); la app no lo hace por ti ni sube "
        "datos.", "", "Avisos de esta grabacion:"] + [
        f"- {a}" for a in k["avisos"]]
    (destino / "LEEME_ES.txt").write_text("\n".join(es)
        + "\n", encoding="utf-8")
    with zipfile.ZipFile(destino / f"reporte_KOSTKA_"
        f"{call}_{res['inicio_utc'][:10]}.zip", "w",
        zipfile.ZIP_DEFLATED) as zf:
        for f in destino.iterdir():
            if f.suffix in (".csv",
                ".kss") or f.name == "email_draft_EN.txt":
                zf.write(f, f.name)
    return destino
```

El informe para el equipo del satélite cambia **de asunto y de texto** según la clase de evidencia:

- Con paquetes verificados, lo dice.
- Con lectura débil, escribe en inglés que **no** tiene una trama con CRC verificado independientemente, y omite los campos dudosos.
- Con solo morse, aclara que es un informe de CW.

La función **no envía nada**. Escribe un borrador, archivos de datos con la columna `crc_verified` en «no» cuando corresponde, un ZIP y unas instrucciones. Solo usa el locator de 4 caracteres. Antes de escribir, borra los archivos sueltos de esa carpeta de reporte, para que no se mezclen versiones: no guardes allí nada tuyo.

## Bitácora del capítulo

- El conocimiento previo da sensibilidad y facilita el autoengaño.
- Un CRC elegido por el receptor no verifica nada.
- Cambiar de marco de referencia separa lo fijo de lo móvil.
- La linealidad convierte un estado oculto en un desplazamiento.
- La FFT calcula todas las correlaciones circulares a la vez.
- La búsqueda en haz acota el coste y puede perder la respuesta.
- La decisión blanda conserva cuánta duda tiene cada bit.
- Un control con una hipótesis falsa mide cuánto vale tu coincidencia.
- La clase de evidencia debe verse en cada texto que salga.

### Ejercicios del aprendiz

1. ¿Por qué un haz de ancho 1 equivale a la elección voraz?
2. Propón un testigo independiente para confirmar una lectura débil.

Primera: solo sobrevive el mejor camino en cada paso. Segunda: por ejemplo, la misma trama recibida por **otra estación**, o los registros del propio equipo del satélite. Ninguno de los dos pasa por tu decodificador.

## Epílogo del capítulo

—He llegado lo más abajo que sé llegar en el ruido —dijo NILO—, a costa de tener que desconfiar de mí mismo en cada paso.

—El siguiente satélite se lo pone difícil de otra manera —dijo Vantor—. No te falta potencia. Te falta saber **dónde** está. Su portadora ni siquiera aparece en el espectro.

# Capítulo 12: La portadora invisible

## Escena 1: Una señal sin faro

El nuevo expediente decía **AO-73**, también llamado FUNcube-1, un satélite educativo.

—No veo la portadora —dijo NILO—. Solo una mancha ancha.

—No la verás. No está.

Su modulación es **BPSK**: cada símbolo es la misma onda, o la misma onda **invertida**. Como ambas aparecen más o menos por igual, en promedio se cancelan. La frecuencia central queda sin línea propia.

—¿Cómo hallo algo que se anula?

—Haz que deje de anularse.

### Dos caminos

**Código real** · `radiopases/funcube.py`

```python
"""AO-73 / FUNcube-1 (BPSK 1200, AO-40 FEC): tramas
verificadas por Reed-Solomon, telemetria, mensaje e
historia de orbita.

Dos caminos: gr_satellites tal cual (referencia) y
un demodulador propio que mide la portadora y el
reloj de simbolos reales de la grabacion y entrega
los simbolos al MISMO bloque Viterbi + Reed-Solomon
de gr_satellites."""
```

El módulo tiene un diseño de **doble testigo**:

1. gr_satellites tal cual, como referencia.
2. Un demodulador propio, que mide la señal real y entrega sus símbolos al **mismo** corrector de errores de gr_satellites.

Los dos comparten la etapa final. No son independientes del todo. Lo son en la parte que mide la señal y recupera los símbolos.

**Código real** · `radiopases/funcube.py`

```python
import argparse, csv, datetime as dt, math, subprocess, \
    sys
from pathlib import Path
import numpy as np
from scipy.signal import firwin, fftconvolve
from scipy import fft as sfft
from . import config as C

NORAD = 39444
FS = 9600
SYMS = 1200.0
```

**Código real** · `radiopases/funcube.py`

```python
def es_funcube(norad, nombre=""):
    return int(norad or 0) == NORAD or "FUNCUBE-1" in (
        nombre or "").upper() or "AO-73" in (nombre
        or "").upper()


def _rrc(alfa, sps=8, span=10):
    t = np.arange(-span * sps, span * sps + 1) / sps
    with np.errstate(all="ignore"):
        h = (np.sin(np.pi * t * (1 - alfa)) + 4 * alfa * t
            * np.cos(np.pi * t * (1 + alfa))) / (np.pi * t
            * (1 - (4 * alfa * t) ** 2))
    h[t == 0] = 1 - alfa + 4 * alfa / np.pi
    m = np.isclose(np.abs(t), 1 / (4 * alfa))
    h[m] = alfa / np.sqrt(2) * ((1 + 2 / np.pi)
        * np.sin(np.pi / 4 / alfa) + (1 - 2 / np.pi)
        * np.cos(np.pi / 4 / alfa))
    return h / np.sqrt(np.sum(h ** 2))


def _a9600(z48, f0):
    s = z48 * np.exp(-2j * np.pi * f0
        * np.arange(len(z48)) / 48000)
    s = fftconvolve(s, firwin(401, 2400, fs=48000),
        "same")[::5]
    return s / (np.sqrt(np.mean(np.abs(s) ** 2)) + 1e-12)
```

`_rrc` es el filtro de **coseno alzado en raíz**. La idea: el emisor y el receptor aplican cada uno la «raíz» de un filtro que, completo, hace que cada símbolo no estorbe a sus vecinos en el instante de la decisión. El parámetro `alfa` regula su anchura. Las dos máscaras resuelven los puntos donde la fórmula daría cero entre cero, usando su **límite**.

`_a9600` centra la señal, filtra y se queda con una de cada 5 muestras: de 48 000 a 9600, ocho por símbolo. Filtrar **antes** de descartar evita que las frecuencias altas se disfracen de bajas, el **aliasing**.

## Escena 2: Hacer visible lo invisible

### La matemática del cuadrado

En BPSK, la señal es la portadora multiplicada por `+1` o `-1`. Al **elevar al cuadrado**:

```text
 (+1)² = 1        (-1)² = 1
```

El dato desaparece. Queda una línea limpia en el **doble** del desplazamiento de la portadora. Por eso en el código la frecuencia hallada se divide entre 2.

Y hay un segundo truco: en el **módulo al cuadrado**, el ritmo de los cambios de símbolo deja una línea en la frecuencia del **reloj**.

**Experimento** · la portadora aparece al cuadrado

```python
import numpy as np

FS = 9600
rng = np.random.default_rng(3)
bits = rng.choice([-1.0, 1.0], 4800)
s = np.repeat(bits, 8)
t = np.arange(len(s)) / FS
z = s * np.exp(2j * np.pi * 137.0 * t)
z += 0.5 * (rng.standard_normal(len(s))
            + 1j * rng.standard_normal(len(s)))

f = np.fft.fftfreq(1 << 18, 1 / FS)
for nombre, y in (("tal cual ", z),
                  ("cuadrado ", z ** 2)):
    S = np.abs(np.fft.fft(y, 1 << 18))
    m = np.abs(f) < 1100
    j = S[m].argmax()
    q = S[m][j] / np.median(S[m])
    print(f"{nombre} pico en {f[m][j]:7.1f} Hz"
          f"  contraste {q:6.1f}")
print("portadora real: 137.0 Hz")
```

Salida:

```text
tal cual  pico en   101.1 Hz  contraste    6.0
cuadrado  pico en   274.0 Hz  contraste  146.5
portadora real: 137.0 Hz
```

En la señal tal cual, el pico más alto no señala la portadora. En el cuadrado aparece una línea nítida cerca del **doble** de 137.

**Código real** · `radiopases/funcube.py`

```python
def _reloj_de(seg):
    """frecuencia y fuerza de la linea de reloj de
    simbolos en |y|^2"""
    p = np.abs(seg) ** 2; n = 1 << 19
    S = np.abs(sfft.rfft((p - p.mean())
          * np.hanning(len(p)), n))
    f = np.arange(len(S)) * FS / n
    m = (f > 1194) & (f < 1210)
    ref = np.median(S[(f > 900) & (f < 1500)])
    j = int(S[m].argmax())
    return float(f[m][j]), float(S[m][j] / (ref + 1e-12))


def medir(z48, log=print):
    """Busca la senal BPSK1200: devuelve portadora(t) =
    a + b*t (Hz), reloj(t) = r0 + pend*(t - tc), y
    el tramo util en s."""
    mejor = None
    for c in range(-3000, 3001, 500):
        y = fftconvolve(_a9600(z48, c), _rrc(0.5), "same")
        v = []
        for a in range(0, len(y) // FS - 8, 8):
            v.append((a + 4,
                ) + _reloj_de(y[a * FS:(a + 8) * FS]))
        fuertes = sorted((r for r in v),
            key=lambda r: -r[2])[:8]
        punt = sum(r[2] for r in fuertes)
        if mejor is None or punt > mejor[0]:
            mejor = (punt, c, fuertes)
    _, c, fuertes = mejor
    if np.median([r[2] for r in fuertes]) < 6.0:
        return None
    y = _a9600(z48, c); pts = []
    zonas = sorted({int(r[0]) - 4 for r in fuertes})
    a0, a1 = max(0, min(zonas) - 60), min(len(y) // FS,
        max(zonas) + 70)
    for a in range(a0, max(a0 + 1, a1 - 4), 2):
        s = y[a * FS:(a + 4) * FS]
        if len(s) < 4 * FS:
            continue
        S = np.abs(sfft.fft((s ** 2) * np.hanning(len(s)),
              1 << 18))
        f = np.fft.fftfreq(1 << 18, 1 / FS)
        m = np.abs(f) < 1100
        j = int(S[m].argmax())
        q = S[m][j] / np.median(S[m])
        if q > 8:
            pts.append((a + 2.0, c + f[m][j] / 2, q))
    if len(pts) < 4:
        return None
    P = np.array(pts)
    rng = np.random.default_rng(1)
    top = None
    # recta robusta (RANSAC): ignora portadoras ajenas
    for _ in range(600):
        i, j = rng.choice(len(P), 2, replace=False)
        if abs(P[i, 0] - P[j, 0]) < 6:
            continue
        b = (P[j, 1] - P[i, 1]) / (P[j, 0] - P[i, 0])
        a = P[i, 1] - b * P[i, 0]
        ok = np.abs(P[:, 1] - a - b * P[:, 0]) < 8
        val = P[ok, 2].sum()
        if abs(b) < 3 and (top is None or val > top[0]):
            top = (val, ok)
    if top is None or top[1].sum() < 4:
        return None
    ok = top[1]
    b, a = np.polyfit(P[ok, 0], P[ok, 1], 1,
        w=np.sqrt(P[ok, 2]))
    t0, t1 = P[ok, 0].min(), P[ok, 0].max()
    z = _derotar(z48, a, b, t0, t1)
    y = fftconvolve(z, _rrc(0.5), "same"); rel = []
    for s0 in range(int(t0), int(t1) - 8, 8):
        f, q = _reloj_de(y[s0 * FS:(s0 + 10) * FS])
        if q > 8:
            rel.append((s0 + 5.0, f, q))
    if len(rel) < 2:
        return None
    R = np.array(rel)
    med = np.median(R[:, 1])
    R = R[np.abs(R[:, 1] - med) < 0.4]
    pend, r_tc = np.polyfit(R[:, 0] - (t0 + t1) / 2,
        R[:, 1], 1, w=np.sqrt(R[:,
            2])) if len(R) > 2 else (0.0, med)
    m = {"a": float(a), "b": float(b), "t0": float(t0),
        "t1": float(t1), "tc": float((t0 + t1) / 2),
        "r0": float(r_tc),
        "pend": float(np.clip(pend, -0.01, 0.01))}
    log(f"AO-73: portadora "
        f"{m['a'] + m['b'] * m['tc']:+.0f} Hz (deriva "
        f"{m['b']:+.2f} Hz/s), reloj {m['r0']:.2f} "
        f"baudios, señal util {t0:.0f}-{t1:.0f} s")
    return m
```

`medir` trabaja en cuatro pasos:

1. **Barrido grueso:** prueba centros cada 500 Hz y puntúa por la fuerza de la línea de reloj. Si ni los mejores tramos la muestran con fuerza, devuelve `None`.
2. **Puntos de portadora:** cada 2 s estima la frecuencia con el cuadrado.
3. **Ajuste de una recta** a esos puntos, robusto.
4. **Reloj:** tras quitar la portadora, mide los baudios a lo largo del tiempo y ajusta otra recta.

## Escena 3: Los puntos que mienten

Entre los puntos de portadora había algunos disparatados: otras emisiones que, por un momento, dominaban.

—Ajusta una recta por mínimos cuadrados —propuso Vantor.

NILO lo hizo. La recta se fue a ningún lado.

### RANSAC: consenso por muestreo

Los **mínimos cuadrados** castigan el cuadrado del error, así que un solo punto lejano tira con enorme fuerza. **RANSAC** razona al revés:

1. Elige **dos puntos** al azar.
2. Traza su recta.
3. Cuenta cuántos puntos quedan cerca.
4. Repite cientos de veces.
5. Quédate con la recta de más apoyo y ajusta **solo** con sus aliados.

En la aplicación: 600 intentos, margen de 8 Hz, apoyo medido por la calidad de los puntos, y una restricción física: la deriva debe ser menor de 3 Hz por segundo.

**Experimento** · una recta entre impostores

```python
import numpy as np

rng = np.random.default_rng(8)
t = np.arange(0, 120, 3.0)
f = 400 - 1.2 * t + rng.normal(0, 1.5, len(t))
malos = rng.choice(len(t), 12, replace=False)
f[malos] = rng.uniform(-900, 900, 12)

b, a = np.polyfit(t, f, 1)
print(f"minimos cuadrados: {a:7.1f} "
      f"{b:+6.2f} Hz/s")

mejor = None
for _ in range(600):
    i, j = rng.choice(len(t), 2, replace=False)
    b = (f[j] - f[i]) / (t[j] - t[i])
    a = f[i] - b * t[i]
    ok = np.abs(f - a - b * t) < 8
    if mejor is None or ok.sum() > mejor.sum():
        mejor = ok
b, a = np.polyfit(t[mejor], f[mejor], 1)
print(f"RANSAC:            {a:7.1f} "
      f"{b:+6.2f} Hz/s")
print(f"verdad:              400.0  -1.20 Hz/s")
print("puntos aliados:", int(mejor.sum()),
      "de", len(t))
```

Salida:

```text
minimos cuadrados:   240.4  -1.27 Hz/s
RANSAC:              400.5  -1.21 Hz/s
verdad:              400.0  -1.20 Hz/s
puntos aliados: 28 de 40
```

La semilla fija, en el código real y aquí, hace que el resultado sea **reproducible**.

**Código real** · `radiopases/funcube.py`

```python
def _derotar(z48, a, b, t0, t1):
    base = a + b * (t0 + t1) / 2
    z = _a9600(z48, base)
    t = np.arange(len(z)) / FS
    res = a + b * np.clip(t, t0 - 12, t1 + 12) - base
    return z * np.exp(-2j * np.pi * np.cumsum(res) / FS)


def _remuestrear(y, r0, pend, tc, a_s, z_s):
    """8 muestras exactas por simbolo para el reloj
    medido"""
    t = np.arange(len(y)) / FS
    sim = r0 * t + pend * ((t - tc) ** 2 - tc ** 2) / 2
    k = np.arange(int(sim[int(a_s * FS)] * 8),
        int(sim[min(int(z_s * FS), len(y) - 1)] * 8)) / 8
    pos = np.interp(k, sim, t) * FS
    i = np.clip(pos.astype(int) - 1, 0, len(y) - 4)
    u = pos - i - 1
    p0, p1, p2, p3 = y[i], y[i + 1], y[i + 2], y[i + 3]
    yk = p1 + 0.5 * u * (p2 - p0 + u
        * (2 * p0 - 5 * p1 + 4 * p2 - p3 + u
          * (3 * (p1 - p2) + p3 - p0)))
    return yk, pos / FS
```

`_derotar` quita la portadora que cambia con el tiempo, integrando su frecuencia como hiciste en el capítulo 6. Fuera del tramo medido, con un margen, congela el valor en lugar de extrapolar sin límite.

### El reloj que no marca 1200

El nominal es 1200 baudios. El programa **mide** el valor de cada grabación y su cambio. En una grabación del proyecto, el reloj medido fue de 1202,5. El código no necesita saber por qué difiere: lo mide.

—¿Importa un 0,2 %?

—Calcula cuánto se desplaza en cien segundos.

—Son 250 símbolos. Sin corregirlo, estaría leyendo cualquier cosa.

`_remuestrear` cuenta cuántos símbolos han pasado en cada instante, una función `sim(t)` con un término cuadrático, y **la invierte** para saber en qué instante tomar cada octavo de símbolo. El valor entre muestras se calcula con una **interpolación cúbica** de cuatro puntos.

## Escena 4: Muchas maneras de escuchar

**Código real** · `radiopases/funcube.py`

```python
def _blandos(y, fase, modo, w):
    d = y[fase::8]
    if modo == "dif":
        s = np.real(d[1:] * np.conj(d[:-1]))
        s /= np.sqrt(fftconvolve(s ** 2,
              np.ones(512) / 512, "same") + 1e-12)
        return np.clip(s, -4, 4)
    q = fftconvolve(d ** 2, np.hanning(w), "same")
    b = np.real(d * np.exp(-0.5j
          * np.unwrap(np.angle(q))))
    b /= np.sqrt(fftconvolve(b ** 2, np.ones(512) / 512,
          "same") + 1e-12)
    return np.clip(np.sign(b[1:] * b[:-1])
        * np.minimum(np.abs(b[1:]), np.abs(b[:-1])), -4,
        4)
```

Hay dos maneras de decidir:

- **Diferencial:** compara cada símbolo con el anterior. No necesita conocer la fase exacta; paga con algo más de ruido.
- **Coherente:** estima la fase con el cuadrado suavizado en una ventana de ancho `w`, la quita y después compara.

Devuelve **valores blandos**, recortados entre −4 y 4: signo y confianza.

**Código real** · `radiopases/funcube.py`

```python
def _fec(soft, umbral=22):
    """[(trama, errores corregidos)] que acepta
    Reed-Solomon (bloque de gr-satellites)"""
    import pmt
    from gnuradio import gr, blocks
    from satellites.components.deframers.\
        ao40_fec_deframer import ao40_fec_deframer
    tb = gr.top_block()
    src = blocks.vector_source_f(
        soft.astype(np.float32).tolist())
    d = ao40_fec_deframer(syncword_threshold=umbral,
        options=argparse.Namespace(
          syncword_threshold=umbral))
    dbg = blocks.message_debug()
    tb.connect(src, d)
    tb.msg_connect((d, "out"), (dbg, "store"))
    tb.start()
    tb.wait()
    out = []
    for i in range(dbg.num_messages()):
        m = dbg.get_message(i)
        meta = pmt.to_python(pmt.car(m)) or {}
        out.append((bytes(pmt.u8vector_elements(
                  pmt.cdr(m))),
              int(meta.get("rs_errors", -1))))
    return out
```

### El corrector de errores

La telemetría viaja protegida por **FEC**, corrección de errores hacia delante. El emisor añade redundancia para que el receptor **repare** sin pedir repetición. El esquema, llamado AO-40, combina:

- Un **código convolucional**, que se decodifica con Viterbi, el mismo algoritmo que siguió el tono fugitivo.
- Un código **Reed-Solomon**, que corrige bytes erróneos y avisa cuando hay demasiados.
- **Entrelazado**, que dispersa las ráfagas de errores.

Las tres importaciones están **dentro** de la función. Así el resto de RadioPases funciona aunque GNU Radio no esté instalado; es una **importación diferida**.

El bloque se conecta como un grafo: una fuente de números, el desentramador y un recolector de mensajes.

**Código real** · `radiopases/funcube.py`

```python
def decodificar_propio(z48, m, log=print,
    progreso=lambda p: None):
    z = _derotar(z48, m["a"], m["b"], m["t0"], m["t1"])
    a_s, z_s = max(0.0, m["t0"] - 45), min(len(z) / FS
        - 1, m["t1"] + 45)
    relojes = [(0.0, 0.0), (0.0, -0.0015), (0.06, 0.0),
        (-0.06, 0.0), (0.12, -0.0015), (-0.14, 0.0)]
    modos = (("dif", 0), ("coh", 65), ("coh", 129),
        ("coh", 257), ("coh", 33))
    total = 3 * len(relojes) * len(modos); n = 0; U = {}
    for alfa in (0.5, 0.35, 0.8):
        y0 = fftconvolve(z, _rrc(alfa), "same")
        for dr, dp in relojes:
            y, _ = _remuestrear(y0, m["r0"] + dr,
                m["pend"] + dp, m["tc"], a_s, z_s)
            for modo, w in modos:
                for fase in range(8):
                    for trama, err in _fec(_blandos(y,
                          fase, modo, w)):
                        u = U.setdefault(trama,
                            {"rs": 99, "variantes": 0})
                        u["rs"] = min(u["rs"], err)
                        u["variantes"] += 1
                n += 1; progreso(n / total)
        log(f"AO-73: {len(U)} trama(s) distintas con "
            f"Reed-Solomon tras {n}/{total} variantes")
    return U
```

El producto de 3 filtros, 6 ajustes de reloj y 5 modos da **90 variantes**; cada una se prueba en 8 fases. Son 720 pasadas por el corrector.

—Setecientos veinte billetes —advirtió Vantor.

—Pero aquí el premio es mucho más difícil. Reed-Solomon con su redundancia rechaza casi cualquier basura. No es un control de 16 bits.

Para cada trama se guardan el menor número de bytes corregidos y en cuántas variantes apareció.

**Código real** · `radiopases/funcube.py`

```python
def decodificar_grsat(ruta_iq, f_off, carpeta, log=print):
    if not C.GRSAT:
        return None
    script = Path(C.GRSAT).with_suffix(".py")
    cmd = ([sys.executable, str(script)]
        if script.exists() else [C.GRSAT]) + ["AO-73",
        "--wavfile", str(ruta_iq), "--samp_rate", "48000",
        "--iq", "--f_offset", f"{f_off:.0f}",
        "--syncword_threshold", "12", "--kiss_out",
        str(carpeta / "grsat_AO73.kss")]
    k = carpeta / "grsat_AO73.kss"
    if k.exists():
        k.unlink()
    try:
        r = subprocess.run(cmd, capture_output=True,
            text=True, errors="replace", timeout=900,
            env=C.entorno_gr())
    except Exception as e:
        log(f"AO-73: gr_satellites no pudo ejecutarse "
            f"({e})")
        return None
    if r.returncode:
        log(f"AO-73: gr_satellites terminó con error: "
            f"{r.stderr[-300:]}")
        return None
    datos = k.read_bytes() if k.exists() else b""
    # tipo 9 = marca de tiempo
    tramas = (b[1:].replace(b"\xdb\xdc",
          b"\xc0").replace(b"\xdb\xdd",
          b"\xdb") for b in datos.split(b"\xc0")
        if len(b) > 1 and b[0] == 0)
    return {t for t in tramas if len(t) == 256}
```

El segundo testigo. Esta función **sí** comprueba el código de salida, pone un **límite de tiempo** de 900 s y borra el archivo anterior para no leer resultados viejos. Compáralo con `digital.py`.

Devuelve `None` si no pudo ejecutarse y un **conjunto vacío** si corrió y no halló nada. La diferencia que faltaba en el capítulo 9, aquí está.

## Escena 5: De bytes a significado

**Código real** · `radiopases/funcube.py`

```python
CAMPOS = [("Batería", "eps.batteryvoltage", 1000, "V", 3),
    ("Temperatura de batería", "eps.batterytemp", 1, "°C",
      0), ("Corriente total de paneles",
      "eps.photocurrent", 1, "mA", 0),
    ("Corriente del sistema", "eps.systemcurrent", 1,
      "mA", 0), ("Línea de 5 V", "bob.5voltage", 1000,
      "V", 3), ("Línea de 3,3 V", "bob.3v3voltage", 1000,
      "V", 3), ("Panel X+", "bob.paneltempX+", 1, "°C",
      1), ("Panel X-", "bob.paneltempX-", 1, "°C", 1),
    ("Panel Y+", "bob.paneltempY+", 1, "°C", 1),
    ("Panel Y-", "bob.paneltempY-", 1, "°C", 1),
    ("Temperatura del radio", "rf.temp", 1, "°C", 1),
    ("Potencia directa del transmisor", "pa.fwdpwr", 1,
      "mW", 0), ("Potencia reflejada", "pa.revpwr", 1,
      "mW", 0), ("Corriente de la placa amplificadora",
      "pa.boardcurr", 1, "mA", 0),
    ("Reinicios acumulados", "eps.rebootcount", 1, "", 0),
    ("Errores de software", "eps.softwareerrors", 1, "",
      0)]
EN = ["Battery voltage", "Battery temperature",
    "Total solar panel current", "System current",
    "5 V rail", "3.3 V rail", "Panel X+", "Panel X-",
    "Panel Y+", "Panel Y-", "RF board temperature",
    "TX forward power", "TX reverse power",
    "PA board current", "Reboot count", "Software errors"]
```

**Código real** · `radiopases/funcube.py`

```python
def _tipo(n):
    return f"WO{n + 1}" if n < 12 else {12: "HR1",
        16: "HR2", 20: "HR3"}.get(n,
        "FM%d" % (n - 12 - sum(n > h for h in (12, 16,
              20)) + 1))


def telemetria(tramas):
    from satellites.telemetry.funcube import Frame
    filas = []
    for t in tramas:
        # solo el modelo de vuelo FUNcube-1
        if t[0] >> 6 != 2:
            continue
        p = Frame.parse(t); rt = {}
        for grupo, c in p.realtime.items():
            if hasattr(c, "items"):
                for k, v in c.items():
                    if not k.startswith(
                        "_") and isinstance(v,
                        (int, float)):
                        rt[f"{grupo}.{k}"] = v
        filas.append({"tipo": _tipo(t[0] & 63),
              "n": t[0] & 63, "rt": rt,
              "seq": int(p.realtime.sw.seqnumber),
              "eclipse": bool(p.realtime.sw.eclipse),
              "modo_seguro": bool(p.realtime.sw.safemode),
              "bytes": t})
    return filas


def mensajes(filas):
    out = []
    for f in filas:
        if f["tipo"].startswith("FM"):
            s = f["bytes"][56:].split(b"\0")[0]
            if len(s) >= 8 and all(32 <= c < 127
                for c in s):
                out.append({"trama": f["tipo"],
                      "texto": s.decode("ascii")})
    return out


def resumen_campos(filas):
    out = []
    for (nombre, clave, div, unidad,
        dec), en in zip(CAMPOS, EN):
        v = [f["rt"][clave] / div for f in filas
            if clave in f["rt"]]
        if v:
            a, b = (f"{min(v):.{dec}f}",
                f"{max(v):.{dec}f}")
            out.append({"nombre": nombre, "en": en,
                  "valor": a if a == b else f"{a} a {b}",
                  "valor_en": a if a == b
                  else f"{a} to {b}", "unidad": unidad})
    return out
```

El primer byte identifica al satélite en sus dos bits altos, con `>> 6`, y el tipo de trama en los seis bajos, con `& 63`. Son **operaciones de bits**: desplazar y enmascarar.

El significado de cada byte no lo inventa RadioPases: usa las definiciones de telemetría que trae gr_satellites. La tabla `CAMPOS` elige cuáles mostrar, con divisor, unidad y decimales: otra vez, datos en lugar de código.

`resumen_campos` da el **rango** de cada magnitud entre todas las tramas, en español y en inglés.

## Escena 6: La memoria del satélite

Las tramas traen también una **historia** de la órbita: un registro por minuto, repartido en trozos.

**Código real** · `radiopases/funcube.py`

```python
def historia(filas, tle, utc_rx, carpeta, log=print):
    """Une trozos Whole Orbit consecutivos de un mismo
    ciclo y compara la sombra medida con la
    calculada."""
    from satellites.telemetry.funcube import WholeOrbitFC1
    wo = {}
    for f in filas:
        if f["n"] < 12:
            wo.setdefault(f["seq"],
                {})[f["n"]] = f["bytes"][56:256]
    mejor = []
    for seq, trozos in wo.items():
        ks = sorted(trozos); corrida = []
        for k in ks:
            corrida = corrida + [
                k] if corrida and k == corrida[
                -1] + 1 else [k]
            if len(corrida) > len(mejor):
                mejor = [(k2) for k2 in corrida]; sq = seq
    if len(mejor) < 2:
        return None
    datos = b"".join(wo[sq][k] for k in mejor)
    base = 200 * mejor[0]
    r0 = -(-base // 23); r1 = (base + len(datos)) // 23
    R = [WholeOrbitFC1.parse(datos[23 * r - base:23 * r
            - base + 23]) for r in range(r0, r1)]
    col = {k: [float(x[k]) for x in R]
        for k in ("tempblackpanel", "tempsilverpanel",
          "batteryvoltage", "photocurrent")}
    h = {"registros": len(R),
        "trozos": [k + 1 for k in mejor],
        "primer_registro": r0,
        "rangos": {k: [min(v), max(v)] for k,
          v in col.items()}}
    sombra = np.array([c < 20
          for c in col["photocurrent"]])
    h["minutos_sombra"] = int(sombra.sum())
    try:
        import ephem
        s = ephem.readtle(*tle); res = []
        ultimo = r0 + len(R) - 1
        # si son los mas recientes, el registro 103 es de
        # ahora
        centro = -(103 - ultimo)
        for d in range(centro - 6, centro + 7):
            pred = []
            for i in range(len(R)):
                s.compute(utc_rx + dt.timedelta(minutes=d
                      - (len(R) - 1 - i)))
                pred.append(bool(s.eclipsed))
            res.append((
                  int((np.array(pred) == sombra).sum()),
                  -abs(d - centro), d))
        n, _, d = max(res)
        h.update({"coinciden": n,
              "ultimo_registro_utc": (utc_rx
                + dt.timedelta(minutes=d)).isoformat(
                timespec="seconds"),
              "con_sombra": bool(sombra.any()
                and not sombra.all())})
    except Exception as e:
        log(f"AO-73: no se comparó la sombra ({e})")
    ruta = carpeta / "AO73_historia_orbita.csv"
    with open(ruta, "w", newline="",
        encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        nombres = [k for k in R[0].keys()
            if not k.startswith("_")]
        w.writerow(["registro"] + nombres)
        for i, x in enumerate(R):
            w.writerow([r0 + i] + [list(x[k])
                  if k == "photovoltage"
                  else round(float(x[k]),
                    2) for k in nombres])
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(3, 1, figsize=(9, 7.5),
        sharex=True)
    m = np.arange(len(R))
    ax[0].plot(m, col["tempblackpanel"],
        label="panel negro")
    ax[0].plot(m, col["tempsilverpanel"],
        label="panel plateado")
    ax[0].set_ylabel("°C")
    ax[0].legend()
    ax[1].plot(m, np.array(col["batteryvoltage"]) / 1000,
        color="tab:green")
    ax[1].set_ylabel("batería (V)")
    ax[2].plot(m, col["photocurrent"], color="tab:orange")
    ax[2].set_ylabel("paneles (mA)")
    ax[2].set_xlabel("minutos de historia")
    for q in ax:
        q.fill_between(m, 0, 1, where=sombra,
            transform=q.get_xaxis_transform(), alpha=.15,
            color="k")
        q.grid(alpha=.3)
    plt.tight_layout()
    fig.savefig(carpeta / "AO73_historia_orbita.png",
        dpi=90)
    plt.close(fig)
    h["csv"] = ruta
    h["figura"] = carpeta / "AO73_historia_orbita.png"
    return h
```

### Reconstruir un rompecabezas

1. Agrupa los trozos por número de secuencia.
2. Busca la **racha más larga** de trozos consecutivos.
3. Los une. Cada registro mide 23 bytes y cada trozo 200: un registro puede quedar partido entre dos.
4. Calcula el primer registro **completo**.

La expresión `-(-base // 23)` es la **división redondeando hacia arriba**. `//` redondea hacia abajo; negando dos veces se invierte el sentido.

**Experimento** · redondear hacia arriba con enteros

```python
for base in (0, 200, 400, 460):
    r0 = -(-base // 23)
    print(f"base {base:3}: registro {r0:2} "
          f"empieza en el byte {23 * r0}")
```

Salida:

```text
base   0: registro  0 empieza en el byte 0
base 200: registro  9 empieza en el byte 207
base 400: registro 18 empieza en el byte 414
base 460: registro 20 empieza en el byte 460
```

### La sombra como testigo

Cuando la corriente de los paneles baja de 20 mA, el programa considera que el satélite está en **sombra**. Aparte, con el TLE, calcula cuándo debía estar eclipsado. Desplaza la comparación minuto a minuto, entre −6 y +6, y se queda con el desfase que más coincide, informando **cuántos** registros coinciden.

—Es una coherencia entre dos fuentes independientes —dijo NILO.

—¿Totalmente?

—La telemetría y la órbita sí lo son. Pero al elegir el mejor de trece desfases, ajusto un parámetro. El acuerdo apoya la hora; no es una prueba por sí solo. Y el punto de partida supone que, si son los datos más recientes, el último registro es de ahora.

**Código real** · `radiopases/funcube.py`

```python
def analizar(ruta_iq, utc0, tle, carpeta, log=print,
    progreso=lambda p: None):
    from .kostka_pase import leer_iq
    out = {"n_tramas": 0, "avisos": [], "tramas": [],
        "mensajes": [], "campos": []}
    iq = leer_iq(ruta_iq) if ruta_iq else None
    if not iq or iq[0] != 48000:
        out["avisos"].append("AO-73 necesita el IQ "
            "(baseband) a 48000 muestras/s de la "
            "captura SDR: carga también el ZIP de "
            "baseband.")
        return out
    try:
        import gnuradio, satellites  # noqa: F401
    except Exception:
        out["avisos"].append("No encontré GNU Radio / "
            "gr-satellites en este Python. Abre la app "
            "con INICIAR.bat (radioconda).")
        return out
    carpeta.mkdir(exist_ok=True)
    z = iq[1].astype(np.complex128)
    z /= np.sqrt(np.mean(np.abs(z) ** 2)) + 1e-12
    progreso(0.02)
    m = medir(z, log)
    if not m:
        out["avisos"].append("No se encontró una señal "
            "BPSK de 1200 baudios en esta grabación.")
        return out
    out["medida"] = {"portadora_hz": round(m["a"] + m["b"]
          * m["tc"]), "deriva_hz_s": round(m["b"], 2),
        "reloj_baudios": round(m["r0"], 2)}
    progreso(0.1)
    gs = decodificar_grsat(ruta_iq,
        m["a"] + m["b"] * m["tc"], carpeta, log)
    if gs is None:
        out["avisos"].append("gr_satellites no se "
            "ejecutó: no hay confirmación con un "
            "segundo programa.")
    else:
        log(f"AO-73: gr_satellites sacó {len(gs)} "
            f"trama(s)")
    progreso(0.2)
    U = decodificar_propio(z, m, log,
        lambda p: progreso(0.2 + 0.78 * p))
    for t in (gs or set()):
        U.setdefault(t, {"rs": -1, "variantes": 0})
    filas = telemetria(sorted(U,
          key=lambda t: (U[t].get("rs", 0), t)))
    filas.sort(key=lambda f: (f["seq"], f["n"]))
    out["n_tramas"] = len(filas)
    out["n_grsat"] = None if gs is None else sum(
        f["bytes"] in gs for f in filas)
    out["mensajes"] = mensajes(filas)
    out["campos"] = resumen_campos(filas)
    out["eclipse"] = any(f["eclipse"] for f in filas)
    out["modo_seguro"] = any(f["modo_seguro"]
        for f in filas)
    out["tramas"] = [{"tipo": f["tipo"],
          "secuencia": f["seq"],
          "grsat": bool(gs and f["bytes"] in gs),
          "hex": f["bytes"].hex()} for f in filas]
    if filas:
        ruta = carpeta / "AO73_tramas.csv"
        with open(ruta, "w", newline="",
            encoding="utf-8-sig") as fh:
            claves = sorted(filas[0]["rt"])
            w = csv.writer(fh)
            w.writerow(["tipo", "secuencia",
                  "tambien_gr_satellites"] + claves
                + ["trama_hex"])
            for f in filas:
                w.writerow([f["tipo"], f["seq"],
                      "si" if gs and f["bytes"] in gs
                      else "no"] + [round(f["rt"].get(k,
                          0), 2) for k in claves]
                    + [f["bytes"].hex()])
        kss = carpeta / "AO73_tramas.kss"
        kss.write_bytes(b"".join(b"\xc0\x00"
              + f["bytes"].replace(b"\xdb",
                b"\xdb\xdd").replace(b"\xc0",
                b"\xdb\xdc") + b"\xc0" for f in filas))
        out["archivos"] = {"csv": ruta, "kiss": kss}
        try:
            h = historia(filas, tle,
                utc0 + dt.timedelta(seconds=m["tc"]),
                carpeta, log)
            if h:
                out["archivos"]["historia_csv"] = h.pop(
                    "csv")
                out["archivos"]["historia_png"] = h.pop(
                    "figura")
                out["historia"] = h
        except Exception as e:
            log(f"AO-73: historia de órbita: error {e}")
    progreso(1.0)
    return out
```

La función principal es un buen ejemplo de **guardas**: si falta el IQ, si no está GNU Radio o si no se encuentra la señal, devuelve el mismo diccionario con un **aviso** que explica qué pasó. Después mide, consulta a los dos testigos, une sus tramas y escribe CSV, KISS y la historia.

`U.setdefault(t, ...)` añade las tramas que solo halló gr_satellites. En el resultado, cada trama indica si **también** la sacó él. `n_grsat` vale `None` si no se ejecutó, distinto de cero.

## Bitácora del capítulo

- Un cuadrado puede borrar los datos y revelar la portadora.
- Filtra antes de reducir la frecuencia de muestreo.
- Los mínimos cuadrados obedecen a los puntos lejanos.
- RANSAC busca consenso y después ajusta.
- El reloj se mide, no se supone.
- La redundancia permite corregir, y negarse a corregir.
- «No se ejecutó» y «no halló nada» merecen valores distintos.
- Dos caminos que comparten una etapa son independientes solo antes de ella.

### Ejercicios del aprendiz

1. ¿Cuántas rectas distintas pueden formarse con 40 puntos?
2. Si el 70 % de los puntos son buenos, ¿qué probabilidad hay de que dos elegidos al azar lo sean?

Primera: 780. Segunda: aproximadamente 0,7 al cuadrado, 0,49. Con 600 intentos, es casi imposible no acertar muchas veces.

## Epílogo del capítulo

—Este satélite me dio un corrector de errores generoso —dijo NILO.

—El siguiente no. Solo un control de 16 bits y ráfagas cortas. Pero trae algo extraordinario en el equipaje: dice **dónde está**. Por primera vez, el cielo podrá declarar a tu favor o en tu contra.

# Capítulo 13: El testigo del cielo

## Escena 1: Dos gemelos

Los expedientes eran dos: **T.MicroSat-1** y **T.MicroSat-2**, llamados también TRON 1 y TRON 2. Enviaban paquetes AX.25 a 9600 baudios, y el segundo, además, una melodía.

**Código real** · `radiopases/tmicrosat.py`

```python
"""T.MicroSat-1 (TRON 1) y T.MicroSat-2 (TRON 2), GFSK
9600 G3RUH AX.25: tramas con CRC en dos niveles.

1. Decodificador normal con varias preparaciones de
la senal. 2. Demodulador coherente: usa la cabecera
conocida TRON n > TRONGS para sincronizar; el resto
de bits sale SOLO de la senal y el CRC se comprueba
al final. No se invierten ni corrigen simbolos. Si
las balizas traen el bloque GPS #BESTXYZA, se
compara con la orbita; la posicion NO se guarda en
los resultados."""
```

La docstring fija las reglas antes que el código. Conviene leer la del segundo nivel dos veces: la cabecera conocida sirve para **sincronizar**; el resto sale **solo** de la señal; el CRC se comprueba **al final**; no se invierten ni se corrigen símbolos.

—Es la lección del capítulo 11 al revés —dijo NILO—. Allí el CRC entraba en la búsqueda. Aquí se queda fuera, como juez.

**Código real** · `radiopases/tmicrosat.py`

```python
import csv, datetime as dt, re, struct
import numpy as np
from scipy.signal import firwin, fftconvolve
from scipy import fft as sfft
from . import (config as C, kostka as K,
    kostka_debil as D, kostka_pase as KP)

NORADS = (66766, 98515)
FS = 48000
# TRON 1 -> TRONGS, UI, sin capa 3
HDR = bytes.fromhex("a8a49e9c8ea6e0a8a49e9c4062e103f0")
# TRON 1 / TRON 2 -> TRONGS
HDRS = {1: HDR,
    2: bytes.fromhex("a8a49e9c8ea6e0a8a49e9c4064e103f0")}
NORADS_2 = (68433,)
MAX_CANDIDATAS = 60
# T.MicroSat-2 manda trenes de 20 paquetes: mas rafagas
# por pase
MAX_CANDIDATAS_2 = 100
UMBRAL = 70
```

La cabecera está escrita en hexadecimal. Cada dirección es un indicativo desplazado un bit.

**Experimento** · descifrar la cabecera a mano

```python
from radiopases.tmicrosat import HDRS, _dirs
from radiopases.kostka import parsear_ax25

for n, h in HDRS.items():
    origen, destino = _dirs(h)
    print(n, repr(origen), "->", repr(destino))

trama = HDRS[1] + b"hola"
print("parsear_ax25:", parsear_ax25(trama))
```

Salida:

```text
1 'TRON 1' -> 'TRONGS'
2 'TRON 2' -> 'TRONGS'
parsear_ax25: None
```

—El origen contiene un **espacio** —observó NILO—. El intérprete de direcciones del capítulo 10 solo admite letras y dígitos, así que rechazaría estas tramas. Por eso este módulo trae el suyo, `_dirs`.

—¿Y por qué no relajar el intérprete?

—Porque allí la exigencia es un filtro contra el azar. Aquí la identificación es más fuerte: la cabecera completa, de 16 bytes, forma parte de lo que el CRC comprueba.

**Código real** · `radiopases/tmicrosat.py`

```python
def modelo(norad, nombre=""):
    """1 o 2 si es T.MicroSat-1 o T.MicroSat-2 (por
    NORAD o por nombre); None si no."""
    n = int(norad or 0)
    if n in NORADS:
        return 1
    if n in NORADS_2:
        return 2
    m = re.search(r"T\.?\s*MICRO\s*SAT-?\s*([12])\b",
        nombre or "", re.I)
    return int(m.group(1)) if m else None
```

El modelo se decide por número NORAD o, si no, por el nombre, con una expresión regular flexible. `NORADS_2` tiene un solo elemento y necesita la coma: `(68433,)` es una tupla; sin la coma sería un número entre paréntesis.

## Escena 2: Detectar

**Código real** · `radiopases/tmicrosat.py`

```python
def detector(z, ventana=0.16, salto=0.02, max_desf=4500):
    zc = fftconvolve(z, firwin(255, 9500, fs=FS), "same")
    am = np.abs(zc)
    s = (zc / (am + 1e-9) * np.minimum(am,
          3 * np.median(am))) ** 2
    s = s.astype(np.complex64)
    n = int(ventana * FS)
    h = int(salto * FS)
    nf = 32768
    win = np.hanning(n).astype(np.float32)
    df = FS / nf
    off = int(round(4800 / df))
    rng = int(2 * max_desf / df)
    ks = np.arange(-rng, rng + 1)
    idx = np.arange(0, len(s) - n, h)
    tt, sc, fo = [], [], []
    for c in range(0, len(idx), 256):
        blk = idx[c:c + 256]
        S = np.abs(sfft.fft(np.stack([s[i:i + n] * win
                  for i in blk]), nf, axis=1,
              workers=-1)) ** 2
        S /= np.median(S, 1, keepdims=True)
        v = np.sqrt(S[:, (ks - off) % nf] * S[:,
              (ks + off) % nf])
        j = v.argmax(1)
        tt += list(blk / FS + ventana / 2)
        sc += list(v[np.arange(len(blk)), j])
        fo += list(ks[j] * df / 2)
    return np.array(tt), np.array(sc), np.array(fo)


def _dirs(d):
    def llamada(c):
        return bytes(x >> 1
            for x in c[:6]).decode("ascii",
            "replace").rstrip()
    return llamada(d[7:14]), llamada(d[:7])
```

`detector` es primo del de KOSTKA: cuadrado de la señal y las dos líneas separadas 9600 Hz. Devuelve tres arreglos paralelos: instante, puntuación y desfase.

—Veo código casi repetido entre los dos módulos —dijo NILO.

—Es **duplicación**. Su coste: una corrección en uno puede olvidarse en el otro. Su ventaja aquí: ajustar uno no altera resultados ya comprobados del otro. Anótalo como una decisión que merece revisarse, no como una virtud.

## Escena 3: El demodulador coherente

**Código real** · `radiopases/tmicrosat.py`

```python
def _demodular(pre, g1, g2, nmax=1400):
    y = pre["y"][pre["ini"]:pre["ini"] + nmax]
    a = np.empty(len(y)); ph = nu = 0.0
    for i, v in enumerate(y):
        w = v * complex(np.cos(ph), -np.sin(ph))
        d = 1.0 if w.real > 0 else -1.0
        a[i] = d
        e = max(-1.2, min(1.2, w.imag * d))
        nu += g2 * e
        ph += g1 * e + nu
    return a
```

Es un bucle pequeño y hermoso, un **lazo de seguimiento de fase**:

1. Gira la muestra según la fase estimada.
2. Decide el símbolo por el signo de la parte real.
3. Si la decisión fuera correcta, la parte imaginaria **mide el error** de fase.
4. Corrige: `g1` ajusta la fase y `g2` ajusta la frecuencia.

El error se limita a 1,2 para que un golpe de ruido no desvíe demasiado el lazo.

Es un **control proporcional e integral**: `g2` acumula el error y aprende la frecuencia residual.

**Experimento** · un lazo que persigue la fase

```python
import numpy as np

rng = np.random.default_rng(2)
n = 1400
d = rng.choice([-1.0, 1.0], n)
fase = 0.4 + 0.03 * np.arange(n)
y = d * np.exp(1j * fase)
y += 0.2 * (rng.standard_normal(n)
            + 1j * rng.standard_normal(n))

def seguir(g1, g2):
    ph = nu = 0.0
    a = np.empty(n)
    for i, v in enumerate(y):
        w = v * np.exp(-1j * ph)
        a[i] = 1.0 if w.real > 0 else -1.0
        e = max(-1.2, min(1.2, w.imag * a[i]))
        nu += g2 * e
        ph += g1 * e + nu
    return a

for g1, g2 in ((0.0, 0.0), (0.02, 0.0),
               (0.05, 0.001)):
    mal = np.mean(seguir(g1, g2) != d)
    mal = min(mal, 1 - mal)
    print(f"g1={g1:<5} g2={g2:<6}"
          f" errores {mal:6.1%}")
```

Salida:

```text
g1=0.0   g2=0.0    errores  48.0%
g1=0.02  g2=0.0    errores  49.3%
g1=0.05  g2=0.001  errores   0.0%
```

Sin lazo, la fase gira y las decisiones fallan en masa. Con solo la corrección de fase, el lazo no alcanza un giro tan rápido y fracasa igual. Al añadir la corrección de frecuencia, **aprende** el giro y deja de equivocarse. `min(mal, 1 - mal)` tolera que el lazo haya enganchado la señal invertida.

**Código real** · `radiopases/tmicrosat.py`

```python
def _a_trama(pre, a, hdr=HDR):
    """simbolos -> descifrado -> NRZI -> sin relleno ->
    bytes hasta la bandera; datos solo si el CRC es
    correcto"""
    if len(a) < 40:
        return None
    s = (a * np.r_[pre["a"], a[:-1]] > 0).astype(np.int8)
    previos = np.array([(pre["hist"] >> i) & 1
          for i in range(16, -1, -1)], np.int8)
    t = np.r_[previos, s]
    nr = t[17:] ^ t[5:-12] ^ t[:-17]
    bits = (nr == np.r_[pre["lv"],
          nr[:-1]]).astype(np.int8)
    unos = pre["unos"]; out = []
    for b in bits:
        if b:
            unos += 1; out.append(1)
            if unos >= 6:
                break
        else:
            if unos != 5:
                out.append(0)
            unos = 0
    else:
        return None
    cuerpo = out[:-7]
    if len(cuerpo) < 24 or len(cuerpo) % 8:
        return None
    datos = hdr + np.packbits(np.array(cuerpo, np.uint8),
        bitorder="little").tobytes()
    if K.crc16_x25(datos[:-2]) == datos[-2] | (
        datos[-1] << 8):
        return datos[:-2]
    return None
```

Reconoces cada capa del capítulo 10: descrambler, NRZI, relleno, bandera, empaquetado y CRC. Dos detalles:

- Se **continúa** desde el estado que dejó la cabecera.
- El `else` del `for`: si nunca aparecieron seis unos seguidos, no se encontró el final y se devuelve `None`.

Solo hay una salida con datos: la del CRC correcto.

**Código real** · `radiopases/tmicrosat.py`

```python
def candidata(T, f, trozos, t_ini, pols=(1, -1), hdr=HDR):
    """una rafaga: trozo de senal (±1 s) en sus 4
    preparaciones -> (puntaje de cabecera,
    polaridad, {trama: coincidencias})"""
    pl = D._bits(hdr, 24); rel = T - t_ini
    e = D.buscar_cabecera(trozos["limpio"], rel - 0.11,
        rel + 0.08, f, pl, pols=pols)
    tramas = {}
    if e and e["puntaje"] >= 35:
        for nom in ("limpio", "original", "limpio_lp",
            "original_lp"):
            for dfase in (0, -2, 2, -4, 4):
                e2 = dict(e,
                    fase=(e["fase"] + dfase) % 20)
                for ddf in (0.0, -2.0, 2.0):
                    pre = D._preparar(trozos[nom], e2, pl,
                        ddf)
                    for g in ((0.02, 0.0002),
                        (0.05, 0.001), (0.01, 0.00003),
                        (0.0, 0.0)):
                        d = _a_trama(pre,
                            _demodular(pre, *g), hdr)
                        if d is not None:
                            tramas[d] = tramas.get(d,
                                0) + 1
            if tramas and max(tramas.values()) >= 8:
                break
    return (e or {}).get("puntaje",
        0.0), (e or {}).get("pol", 0), tramas
```

Si la cabecera puntúa 35 o más, se prueban 4 preparaciones de la señal, 5 fases, 3 ajustes de frecuencia y 4 pares de ganancias: hasta **240 intentos** por ráfaga. Se cuenta **en cuántos** aparece cada trama; al llegar a 8 coincidencias, se deja de buscar.

—Otra vez la lotería. Haz la cuenta —pidió Vantor.

—Con 60 ráfagas son 14 400 intentos como máximo. Con un CRC de 16 bits, aunque **todos** fueran basura independiente y llegaran al CRC, esperaría 0,22 aciertos falsos. Muchos ni llegan, porque no terminan en bandera ni dan bytes completos. Y los intentos sobre una misma ráfaga no son independientes.

—¿Entonces?

—El riesgo es pequeño, no nulo. Por eso se guarda el número de coincidencias, y una trama que solo sale por este camino y menos de 5 veces se marca como **débil**.

La cuenta usa el máximo de ráfagas del primer modelo; el segundo admite 100.

## Escena 4: La declaración del satélite

Algunas de estas balizas contienen un bloque de un receptor **GPS** de a bordo: la posición y la velocidad del propio satélite.

—Piensa en lo que significa —dijo Vantor.

—Si decodifico una posición y coincide con la que predice el TLE... el azar no puede haber fabricado eso. Tendría que acertar una posición en el espacio, en el instante correcto.

**Código real** · `radiopases/tmicrosat.py`

```python
def _registros(tramas):
    """une los registros numerados de las balizas (id,
    0, banderas, largo, datos) en orden de llegada"""
    R = []; abierto = None
    for t, d in tramas:
        p = d[16:]; i = 7
        if p[1:4] != b"\x11\x01\x33" or p[
            5:7] != b"\x05\x01":
            continue
        while i + 4 <= len(p):
            rid, _, _, L = p[i:i + 4]
            if L == 0:
                break
            data = p[i + 4:i + 4 + L]
            if abierto and abierto[
                "id"] == rid and abierto[
                "falta"] == L and t - abierto["t"] < 3:
                abierto["d"] += data
                abierto["falta"] -= len(data)
                abierto["t"] = t
            else:
                abierto = {"id": rid,
                    "d": bytearray(data),
                    "falta": L - len(data), "t": t}
                R.append(abierto)
            i += 4 + len(data)
    return R
```

Los datos largos vienen **partidos** en varias tramas, en registros numerados. La función los reensambla: si llega un trozo con el mismo identificador, la longitud que faltaba y a menos de 3 s, lo une al abierto. Es una pequeña **máquina de estados**.

La primera guarda descarta las tramas cuyo comienzo no tiene los bytes esperados.

**Código real** · `radiopases/tmicrosat.py`

```python
def gps(tramas, tle):
    """Compara las soluciones BESTXYZ completas con la
    orbita. Devuelve solo diferencias, nunca la
    posicion."""
    import ephem
    sat = ephem.readtle(*tle); out = []

    def calc(t):
        sat.compute(t)
        la, lo, h = float(sat.sublat), float(
            sat.sublong), sat.elevation
        ra, e2 = 6378137.0, 0.00669437999014
        N = ra / np.sqrt(1 - e2 * np.sin(la) ** 2)
        return np.array([(N + h) * np.cos(la)
              * np.cos(lo),
              (N + h) * np.cos(la) * np.sin(lo),
              (N * (1 - e2) + h) * np.sin(la)])
    for r in _registros(tramas):
        b = bytes(r["d"]); k = b.find(b"#BESTXYZA")
        if k < 0 or len(b) < k + 143:
            continue
        semana = struct.unpack_from("<H", b, k + 46)[0]
        sow = struct.unpack_from("<f", b, k + 50)[0]
        pos = np.array(struct.unpack_from("<3d", b,
              k + 75))
        vel = np.array(struct.unpack_from("<3d", b,
              k + 119))
        if not (2000 < semana < 4000 and 0 <= sow < 604800
            and np.all(np.isfinite(pos))
            and 6.6e6 < np.linalg.norm(pos) < 7.6e6):
            continue
        t = dt.datetime(1980, 1,
            6) + dt.timedelta(weeks=semana,
            seconds=float(sow) - 18)
        dif = float(np.linalg.norm(pos - calc(t)) / 1000)
        if dif < 50:
            out.append({
                  "utc": t.isoformat(
                    timespec="milliseconds"),
                  "diferencia_km": round(dif, 2),
                  "rapidez_m_s": round(
                    float(np.linalg.norm(vel)))})
    return out
```

### La matemática de la comparación

El TLE predice **latitud, longitud y altura**. El GPS entrega coordenadas **cartesianas** con origen en el centro de la Tierra, llamadas ECEF. Hay que convertir. La Tierra es un elipsoide achatado:

```text
 N = a / raiz(1 - e² * sen²(lat))
 x = (N + h) * cos(lat) * cos(lon)
 y = (N + h) * cos(lat) * sen(lon)
 z = (N * (1 - e²) + h) * sen(lat)
```

`a` es el radio ecuatorial, 6 378 137 m, y `e²` mide el achatamiento: son los valores del modelo **WGS-84**. Después, la distancia es la longitud del vector diferencia.

### La matemática del reloj GPS

El GPS cuenta **semanas** desde el 6 de enero de 1980 y segundos dentro de la semana. Su escala no añade segundos intercalares. Por eso se restan **18 segundos** para obtener la hora universal. Ese 18 está escrito en el código: si se decretara otro segundo intercalar, habría que cambiarlo.

`struct.unpack_from` lee números binarios en una posición: `<H` es un entero de 2 bytes, `<f` un real de 4, `<3d` tres reales de 8, todos con el byte menos significativo primero.

Antes de comparar hay una **batería de cordura**: semana razonable, segundos dentro de una semana, números finitos y una distancia al centro de la Tierra propia de una órbita baja.

La comparación solo se conserva si difiere menos de 50 km. Esto tiene una consecuencia: una solución que difiriera más **no aparece** como discrepancia, simplemente desaparece. La lista vacía puede significar «no había GPS» o «no coincidió».

## Escena 5: Lo que no se guarda

La función devuelve la hora, la **diferencia** en kilómetros y la rapidez. No devuelve la posición.

—¿La aplicación no guarda entonces la posición del satélite?

NILO miró el final de `analizar`.

—No la guarda **decodificada**. Pero guarda cada trama completa en hexadecimal, en el resultado y en los archivos CSV y KISS. Y la posición está dentro de esos bytes.

—Segunda Ley.

—Quien comparta las tramas crudas comparte lo que contienen. La frase de la docstring es cierta para los campos interpretados; no para los datos en bruto.

## Escena 6: La melodía desde la banda base

**Código real** · `radiopases/tmicrosat.py`

```python
def audio_del_iq(ruta_iq, desf):
    """Audio FM demodulado del IQ, centrado en el
    satelite y con filtro estrecho (sirve para la
    melodia). Solo demodula y filtra: no sintetiza
    nada. Devuelve float en [-1, 1] a 48 kS/s, o
    None."""
    iq = KP.leer_iq(ruta_iq) if ruta_iq else None
    if not iq or iq[0] != FS:
        return None
    z = iq[1].astype(np.complex64)
    x = z * np.exp(-2j * np.pi * desf * np.arange(len(z))
        / FS).astype(np.complex64)
    x = fftconvolve(x, firwin(511, 3600,
          fs=FS).astype(np.float32), "same")
    am = np.abs(x)
    d = np.angle(x[1:] * np.conj(x[:-1])).astype(
        np.float32) * FS / (2 * np.pi)
    d = np.r_[d, d[-1:]]
    # atenua los chasquidos cuando casi no hay senal
    d *= np.minimum(am / (np.median(am) + 1e-12), 1.0)
    y = fftconvolve(d, firwin(1023, 1400,
          fs=FS).astype(np.float32), "same")
    return np.clip(y / (np.percentile(np.abs(y),
            99.7) + 1e-9) * 0.8, -0.95, 0.95)
```

El grabador centra su audio en la frecuencia que sintonizó, que no es exactamente la del satélite. Aquí el programa demodula el IQ **centrado** en la señal medida:

1. Traslada la frecuencia.
2. Filtra el canal.
3. Discrimina: el ángulo entre muestras consecutivas.
4. Atenúa donde la amplitud es débil, para reducir chasquidos.
5. Filtra a 1400 Hz y normaliza.

Con ese audio trabaja `detectar_iq`, del capítulo 8. La docstring repite la promesa: solo demodula y filtra.

## Escena 7: El análisis completo

**Código real** · `radiopases/tmicrosat.py`

```python
def analizar(ruta_iq, utc0, tle, perfil, f_hz, carpeta,
    rx=None, log=print, progreso=lambda p: None, num=1):
    nom = f"T.MicroSat-{num}"
    hdr = HDRS[num]
    maximo = (MAX_CANDIDATAS if num == 1
        else MAX_CANDIDATAS_2)
    out = {"modelo": num, "nombre": nom, "n_tramas": 0,
        "n_normal": 0, "n_coherente": 0, "avisos": [],
        "tramas": [], "gps": [], "desfase_hz": None}
    iq = KP.leer_iq(ruta_iq) if ruta_iq else None
    if not iq or iq[0] != FS:
        out["avisos"].append(f"{nom} necesita el IQ "
            f"(baseband) a 48000 muestras/s: carga "
            f"también el ZIP de baseband.")
        return out
    carpeta.mkdir(exist_ok=True)
    z = iq[1].astype(np.complex128)
    z /= np.sqrt(np.mean(np.abs(z) ** 2)) + 1e-12
    if KP.ancho_iq(FS, z) < 7000:
        out["avisos"].append("El IQ conserva menos de "
            "±7 kHz: graba en modo ancho (12 kHz).")
    n = np.arange(len(z))
    log(f"{nom}: limpiando interferencias fijas")
    progreso(0.03)
    fd = KP.doppler_por_muestra(tle, utc0, len(z), FS,
        f_hz, perfil)
    zl = D.limpiar(z.astype(np.complex64),
        fd).astype(np.complex128)
    t, sc, fo = detector(zl.astype(np.complex64))
    progreso(0.1)
    sel = []
    for i in np.argsort(-sc):
        if sc[i] < UMBRAL or len(sel) >= maximo:
            break
        if all(abs(t[i] - t[j]) > 0.3 for j in sel):
            sel.append(i)
    if not sel:
        out["avisos"].append(
            "No se detectaron ráfagas de 9600 baudios.")
        return out
    desf = float(np.median([fo[i] for i in sel[:10]]))
    out["desfase_hz"] = round(desf, 1)
    log(f"{nom}: {len(sel)} ráfagas candidatas, desfase "
        f"del satélite {desf:+.0f} Hz")
    # (t, datos, origen, coincidencias)
    halladas = []
    pasos = 0
    for base in (z, zl):
        for f0 in (desf, desf + 120, desf - 130):
            s = base * np.exp(-2j * np.pi * f0 * n / FS)
            for corte in (None, 6000, 7500):
                x = s if corte is None else fftconvolve(s,
                    firwin(255, corte, fs=FS), "same")
                for u in K.decodificar_g3ruh(x, FS, True):
                    if u["datos"].startswith(hdr):
                        halladas.append((u["t"],
                              u["datos"], "normal", 1))
                pasos += 1
                progreso(0.1 + 0.35 * pasos / 18)
    log(f"{nom}: decodificador normal, "
        f"{len({h[1] for h in halladas})} trama(s) "
        f"distintas")
    vistos_normal = {h[1] for h in halladas}
    mez = np.exp(2j * np.pi * -desf * n / FS)
    h_lp = firwin(255, 6000, fs=FS)
    senales = {"original": z, "limpio": zl}
    for nom in ("original", "limpio"):
        senales[nom + "_lp"] = fftconvolve(senales[nom]
            * mez, h_lp, "same") * np.conj(mez)
    pols = (1, -1); votos = []
    # las mas fuertes primero
    for hechos, i in enumerate(sorted(sel,
          key=lambda i: -sc[i]), 1):
        a = max(0, int((t[i] - 1.0) * FS))
        b = min(len(z), int((t[i] + 1.2) * FS))
        _, pol, tramas = candidata(float(t[i]),
            float(fo[i]),
            {k: v[a:b] for k, v in senales.items()},
            a / FS, pols, hdr)
        for d, c in tramas.items():
            halladas.append((float(t[i]), d, "coherente",
                  c))
        # la polaridad es la misma en toda la grabacion:
        # tras 3 aciertos se fija
        if tramas and len(pols) == 2:
            votos.append(pol)
            if len(votos) >= 3 and len(set(votos)) == 1:
                pols = (pol,)
        progreso(0.45 + 0.53 * hechos / len(sel))
        if hechos % 10 == 0:
            log(f"{nom}: demodulador coherente "
                f"{hechos}/{len(sel)} ráfagas, "
                f"{len({h[1] for h in halladas})} trama"
                f"(s) distintas")
    unicas = []
    for th, d, origen, c in sorted(halladas,
        key=lambda r: r[0]):
        u = next((u for u in unicas if u["d"] == d
              and abs(u["t"] - th) < 1.2), None)
        if not u:
            u = {"t": th, "d": d, "normal": 0,
                "coherente": 0}
            unicas.append(u)
        u[origen] += c
        if origen == "coherente":
            u["t"] = th
    out["n_tramas"] = len(unicas)
    out["n_normal"] = sum(u["normal"] > 0 for u in unicas)
    out["n_coherente"] = len(unicas) - out["n_normal"]
    local = dt.timedelta(
        hours=float(perfil["utc_offset_h"]))
    for u in unicas:
        o, dst = _dirs(u["d"])
        uc = utc0 + dt.timedelta(seconds=u["t"])
        out["tramas"].append(
            {"utc": uc.isoformat(timespec="milliseconds"),
              "local": (uc + local).strftime("%H:%M:%S"),
              "origen": o, "destino": dst,
              "bytes": len(u["d"]),
              "metodo": "normal" if u["normal"]
              else "coherente",
              "coincidencias": u["normal"]
              or u["coherente"],
              "debil": not u["normal"]
              and u["coherente"] < 5,
              "hex": u["d"].hex()})
    textos = sorted({m.decode() for u in unicas
          for m in re.findall(rb"#BESTXYZA|COM1",
            u["d"][16:])})
    out["textos"] = textos
    try:
        out["gps"] = gps([(u["t"],
                u["d"]) for u in unicas], tle)
    except Exception as e:
        log(f"{nom}: no se comparó el GPS ({e})")
    if unicas:
        ruta = carpeta / f"TMicroSat{num}_tramas.csv"
        with open(ruta, "w", newline="",
            encoding="utf-8-sig") as fh:
            w = csv.DictWriter(fh, list(out["tramas"][0]))
            w.writeheader()
            w.writerows({k: C.celda_csv(v) for k,
                  v in t.items()} for t in out["tramas"])
        kss = carpeta / f"TMicroSat{num}_tramas.kss"
        kss.write_bytes(b"".join(b"\xc0\x00"
              + u["d"].replace(b"\xdb",
                b"\xdb\xdd").replace(b"\xc0",
                b"\xdb\xdc") + b"\xc0" for u in unicas))
        out["archivos"] = {"csv": ruta, "kiss": kss}
    log(f"{nom}: {out['n_tramas']} trama(s) con CRC "
        f"({out['n_normal']} normal, "
        f"{out['n_coherente']} solo coherente)")
    progreso(1.0)
    return out
```

La función es la estrategia completa en dos niveles:

1. **Preparar:** leer el IQ, avisar si es estrecho, limpiar interferencias.
2. **Seleccionar** ráfagas fuertes separadas más de 0,3 s.
3. **Estimar el desfase** del satélite con la mediana de las diez más fuertes.
4. **Nivel uno:** el decodificador normal sobre 2 señales, 3 frecuencias y 3 filtros: 18 pasadas.
5. **Nivel dos:** el demodulador coherente en cada ráfaga, de la más fuerte a la más débil.
6. **Unir** repeticiones.
7. **Declarar** cuántas salieron de cada método.

Hay una optimización que **aprende**: la polaridad es la misma en toda la grabación. Tras 3 aciertos que coinciden, deja de probar la otra, y reduce a la mitad la búsqueda de la cabecera. Empezar por las ráfagas fuertes hace que ese aprendizaje llegue pronto y sea más fiable.

Si una trama salió por el decodificador normal, se declara «normal» aunque el coherente también la encontrara: se informa el camino que necesita **menos ayuda** de conocimiento previo para sincronizar.

—En las notas del proyecto —dijo NILO—, un pase de T.MicroSat-1 dio 28 tramas con CRC y la posición del GPS fue comparada con la órbita. En un pase de T.MicroSat-2 salieron 26 tramas y la melodía, extraída del IQ.

—¿Y cómo se llegó a que la comparación fuera buena?

—Eligiendo el TLE más cercano a la fecha, como en el capítulo 4. Antes, la diferencia superaba los 20 km. Después, bajó de 1 km.

—El testigo del cielo no solo confirmó una recepción. **Encontró un defecto** en el programa.

## Epílogo del Acto III

Vantor borró la pizarra y dibujó una escalera.

```text
 mas fuerte  coincidencia con GPS y orbita
             correccion Reed-Solomon
             CRC recibido + direcciones
             CRC recibido solo
             lectura sin CRC, con controles
             tono o ritmo reconocible
 mas debil   "me parece que oigo algo"
```

—No es una escala exacta —advirtió—. Cada peldaño depende de cuántos intentos hiciste.

NILO la contempló largo rato.

—En el Acto III aprendí a decidir **qué** es verdad. Ahora tendré que enseñárselo a una persona.

—Y protegerlo. Hasta hoy tu programa solo hablaba consigo mismo. Mañana abrirá una puerta de red. Y en cuanto hay una puerta, alguien más puede llamar.

## Bitácora del capítulo

- Lo conocido puede usarse para sincronizar sin contaminar la comprobación.
- Un lazo de fase corrige con el error de sus propias decisiones.
- Contar coincidencias permite distinguir hallazgos sólidos de frágiles.
- Una fuente de verdad externa vale más que mil acuerdos internos.
- Un filtro que descarta discrepancias grandes también las esconde.
- «No guardo el dato» debe valer también para los bytes en bruto.
- Aprender durante el proceso puede ahorrar mucho cálculo.

### Cuaderno de deudas

14. La posición GPS del satélite, que no se guarda interpretada, viaja dentro de las tramas en hexadecimal. **Deducido del código.**
15. Las soluciones GPS que difieren 50 km o más se omiten sin aviso. **Deducido del código.**

### Ejercicios del aprendiz

1. ¿Cuántos segundos tiene una semana, y por qué `sow` debe ser menor?
2. ¿Por qué 10 000 coincidencias de la misma ráfaga no valen como 10 000 pruebas?

Primera: 604 800; es el contador de segundos **dentro** de la semana. Segunda: todas parten de la misma señal; comparten sus errores.

# Capítulo 14: La puerta y la llave

## Escena 1: Alguien llama

La compuerta de comunicaciones de la Estación Meridiana tenía una mirilla. Vantor la golpeó con el nudillo antes de hablar.

—Hasta ayer tu programa era una habitación sin ventanas. Hoy quieres una interfaz en el navegador. ¿Qué necesitas?

—Un **servidor**: un programa que espere peticiones y responda.

—Entonces dime quién puede llamar.

—Yo, desde mi navegador.

—Esa es la respuesta que **deseas**. Te pedí la respuesta que es verdad.

### Peticiones y respuestas

El navegador y el servidor conversan en **HTTP**. Cada petición lleva:

- Un **método**: `GET` para pedir, `POST` para enviar.
- Una **ruta**, como `/api/capturas`.
- Unas **cabeceras**: datos sobre la petición.
- A veces un **cuerpo**.

La respuesta lleva un **código** (200 correcto, 404 no existe, 401 sin permiso), sus cabeceras y su cuerpo.

Python trae un servidor en la biblioteca estándar. RadioPases no usa ningún marco web.

**Código real** · `radiopases/server.py`

```python
"""Servidor local (solo 127.0.0.1) que sirve la
interfaz y la API. Todo ocurre en tu computador."""
import json, mimetypes, os, re, secrets, threading, \
    traceback, uuid, webbrowser
import datetime as dt
from http.server import (BaseHTTPRequestHandler,
    ThreadingHTTPServer)
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse
from . import (analyze, audio, config as C, contactos,
    correo, entrada, informe, publish, sat)
```

**Código real** · `radiopases/server.py`

```python
WEB = C.RAIZ / "web"
TRABAJOS = {}
CANDADO = threading.Lock()
# cambia cada vez que se abre la app
CLAVE = secrets.token_urlsafe(32)
MAX_TERMINADOS = 20
MAX_SUBIDA = 4 * 1024 ** 3; MAX_JSON = 2 * 1024 ** 2
EXT_SUBIDA = {".wav", ".m4a", ".mp3", ".mp4", ".flac",
    ".ogg", ".oga", ".opus", ".aac", ".wma", ".amr",
    ".3gp", ".webm", ".mkv", ".mov", ".avi", ".aif",
    ".aiff", ".caf", ".zip"}
RESERVADOS = {"CON", "PRN", "AUX",
    "NUL"} | {f"{p}{n}" for p in ("COM",
      "LPT") for n in range(1, 10)}
SIN_CLAVE = ("Falta la clave de esta sesión. Cierra "
    "esta pestaña y abre el enlace que muestra la "
    "ventana negra de RadioPases.")
```

Casi todos esos nombres son **límites**: cuánto puede pesar una subida, cuánto un mensaje JSON, qué extensiones se admiten, cuántos trabajos terminados se recuerdan.

### La primera defensa: dónde escuchar

**Código real** · `radiopases/server.py`

```python
def main(puerto=8765, abrir=True):
    srv = None
    for pt in range(puerto, puerto + 20):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", pt),
                H)
            break
        except OSError:
            continue
    if not srv: raise SystemExit("No hay puertos libres")
    url = f"http://127.0.0.1:{pt}/?k={CLAVE}"
    print(f"RadioPases escuchando en el puerto {pt}  "
        f"(Ctrl+C para cerrar)")
    print(f"Si el navegador no se abre, o la app pide "
        f"la clave, abre este enlace (no lo "
        f"compartas):\n  {url}", flush=True)
    if not C.FFMPEG:
        print("AVISO: ffmpeg no encontrado; instala "
            "radioconda.")
    if abrir:
        threading.Timer(1.0,
            lambda: webbrowser.open(url)).start()
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
```

La dirección `127.0.0.1` es el **bucle local**: solo programas de la misma máquina pueden conectarse. Si el puerto 8765 está ocupado, prueba los diecinueve siguientes. El `for` termina con `break` en el primero que acepta.

—Solo mi máquina —dijo NILO—. Estoy a salvo.

—¿Cuántos programas hablan desde tu máquina?

NILO tardó en contestar.

—Todos los que se ejecutan en ella. Y el navegador ejecuta el código de cualquier página que yo visite.

—Ahí tienes al visitante.

## Escena 2: ¿Quién habla?

Una página ajena, abierta en otra pestaña, puede intentar enviar peticiones a `127.0.0.1`. No necesita adivinar nada si el servidor no pregunta.

**Código real** · `radiopases/server.py`

```python
def _local(h):
    """solo la propia pagina de la app puede usar la
    API (ninguna web abierta en el navegador)"""
    anfitrion = (h.headers.get("Host")
        or "").split(":")[0]
    origen = h.headers.get("Origin")
    return anfitrion in ("127.0.0.1",
        "localhost") and (not origen
        or urlparse(origen).netloc == h.headers.get(
          "Host"))
```

### Dos cabeceras

- `Host` dice **a qué nombre** creyó llamar el navegador. Un truco conocido hace que un dominio ajeno apunte a `127.0.0.1`. La petición llega, pero el `Host` delata el dominio ajeno.
- `Origin` dice **desde qué página** salió la petición. Si existe, debe coincidir con el `Host`.

**Experimento** · el portero revisa cabeceras

```python
from radiopases import server


class Peticion:
    def __init__(self, **cabeceras):
        self.headers = cabeceras


casos = {
    "la propia app": dict(
        Host="127.0.0.1:8765",
        Origin="http://127.0.0.1:8765"),
    "pagina ajena": dict(
        Host="127.0.0.1:8765",
        Origin="http://otra.test"),
    "dominio disfrazado": dict(
        Host="otra.test:8765"),
    "programa sin Origin": dict(
        Host="127.0.0.1:8765"),
}
for nombre, c in casos.items():
    paso = server._local(Peticion(**c))
    print(f"{nombre:20}", "pasa" if paso else "NO")
```

Salida:

```text
la propia app        pasa
pagina ajena         NO
dominio disfrazado   NO
programa sin Origin  pasa
```

—El último pasa —señaló NILO—. Un programa local sin `Origin` supera el portero.

—Por eso un portero no basta. Hace falta una **llave**.

## Escena 3: La llave de un solo viaje

`CLAVE` se genera con `secrets.token_urlsafe(32)` cada vez que se abre la aplicación. Son 32 bytes aleatorios de una fuente pensada para secretos. No se guarda en disco.

—¿Por qué `secrets` y no `random`?

—`random` está hecho para simulaciones. Su secuencia se puede reconstruir si se observa lo suficiente.

La ventana de la consola imprime un enlace que termina en `?k=` seguido de la clave. Al abrirlo:

1. El servidor compara la clave.
2. Responde **303**, «mira en otra parte», con una **cookie**.
3. El navegador salta a `/`, ya sin la clave en la dirección.

La cookie lleva dos marcas. `HttpOnly` impide que el código de la página la lea. `SameSite=Strict` pide al navegador que no la envíe en peticiones nacidas en otros sitios.

**Código real** · `radiopases/server.py`

```python
def _galleta(h):
    # una por puerto: dos copias abiertas no se pisan
    return f"rp_clave_{h.server.server_address[1]}"


def _igual(a, b):
    return secrets.compare_digest(str(a).encode("utf-8"),
        b.encode("utf-8"))


def _autorizado(h):
    for trozo in (h.headers.get("Cookie")
        or "").split(";"):
        nombre, _, valor = trozo.strip().partition("=")
        if nombre == _galleta(h) and _igual(valor, CLAVE):
            return True
    return False
```

### Comparar sin dar pistas

La comparación normal de textos se detiene en la **primera** letra distinta. En teoría, midiendo el tiempo, alguien podría adivinar la clave letra a letra. `secrets.compare_digest` está diseñada para que el tiempo no revele dónde difieren.

—¿Es un ataque realista en tu máquina? —preguntó Vantor.

—Difícil. Pero la función correcta cuesta lo mismo que la incorrecta.

El nombre de la cookie incluye el puerto, para que dos copias abiertas no se pisen la llave.

> **Bitácora.** El portero pregunta de dónde vienes. La llave pregunta si tienes derecho. Son preguntas distintas.

## Escena 4: No salgas del cuarto

—Mi servidor entrega archivos. Si alguien pide `/datos/algo`, le doy `algo`.

—¿Y si pide `/datos/../../` y tus secretos?

### Rutas que intentan escapar

Los dos puntos significan «la carpeta de arriba». La defensa tiene dos pasos: **resolver** la ruta, que elimina los `..`, y después comprobar que la carpeta permitida sigue entre sus **antepasados**.

**Experimento** · la ruta que quiere escapar

```python
from pathlib import Path

base = Path("datos").resolve()
for pedido in ("capturas/a.png",
               "../secreto.txt",
               "capturas/../../x",
               "C:/Windows/win.ini"):
    r = (base / pedido).resolve()
    print(f"{pedido:20}",
          "dentro" if base in r.parents else "FUERA")
```

Salida:

```text
capturas/a.png       dentro
../secreto.txt       FUERA
capturas/../../x     FUERA
C:/Windows/win.ini   FUERA
```

El último caso enseña una sutileza: al unir una base con una ruta **absoluta**, `pathlib` descarta la base. La comprobación de antepasados lo atrapa igual. Mirar solo si el texto contiene `..` no lo habría hecho.

El mismo principio protege el botón que abre carpetas:

**Código real** · `radiopases/server.py`

```python
def _abrible(ruta):
    """Lo unico que la interfaz necesita abrir:
    carpetas dentro de datos/ y el borrador de
    correo."""
    r = (C.DATOS / str(ruta)).resolve()
    if C.DATOS.resolve() in r.parents:
        if r.is_dir():
            # la barra final obliga a tratarlo como
            # carpeta
            return str(r) + os.sep
        if (r.is_file() and r.name == "borrador.eml"
            and r.parent.name == "correo"
            and r.parent.parent.parent ==
            C.CAPTURAS.resolve()):
            return str(r)
    raise ValueError("Solo se pueden abrir carpetas de "
        "RadioPases y el borrador de correo.")
```

Abrir un archivo en Windows puede **ejecutarlo**. Por eso solo se permiten carpetas y un archivo concreto, el borrador de correo, en su lugar exacto. La barra final añadida a las carpetas obliga a tratarlas como carpetas.

Y el reanálisis no confía ni en lo que él mismo guardó:

**Código real** · `radiopases/server.py`

```python
def _audio_de(r):
    p = (C.DATOS / str(r["audio"])).resolve()
    if (C.DATOS.resolve() not in p.parents
        or not p.is_file()):
        raise ValueError(
            "No encuentro el audio de esta captura")
    return p


def _inicio_de_reanalisis(r, au):
    """Hora para reanalizar. Si vino del pass.json se
    devuelve None para releerla de alli; si no, la
    guardada completa."""
    if str(r.get("fuente_hora",
          "")).startswith(
        "pass.json") and audio.inicio_de_pase(
        audio.datos_pase(au)):
        return None
    return str(r["inicio_local"]).replace("T", " ")
```

## Escena 5: Recibir un paquete

Subir una grabación es dejar que alguien escriba en tu disco.

**Código real** · `radiopases/server.py`

```python
def _nombre_subida(nombre):
    n = re.sub(r"[^A-Za-z0-9._ -]", "_",
        nombre).strip(". ")
    if Path(n).suffix.lower() not in EXT_SUBIDA:
        raise ValueError("Tipo de archivo no admitido. "
            "Carga una grabación de audio o video, o "
            "el ZIP de tu captura SDR.")
    # nombres que Windows trata como dispositivos
    if n.split(".")[0].strip().upper() in RESERVADOS:
        n = "_" + n
    return n
```

El nombre se limpia con una **lista de lo permitido**: letras, números, punto, guion y espacio. Todo lo demás se vuelve `_`. La extensión debe estar en el conjunto admitido. Y en Windows, nombres como `CON` o `COM1` designan dispositivos, así que reciben un prefijo.

**Código real** · `radiopases/server.py`

```python
def _subir(self, nombre):
    n = int(self.headers.get("Content-Length") or 0)
    try:
        nombre = _nombre_subida(nombre)
        if not 0 < n <= MAX_SUBIDA:
            raise ValueError("El archivo está vacío "
                "o pesa más de 4 GB.")
    except ValueError:
        self._descartar(); raise
    temp = C.ENTRADA / f"{uuid.uuid4().hex}.parte"
    resto = n
    try:
        with open(temp, "wb") as f:
            while resto > 0:
                c = self.rfile.read(min(1 << 20,
                      resto))
                if not c:
                    break
                f.write(c); resto -= len(c)
        if resto:
            raise ValueError("La carga se interrumpi"
                "ó; vuelve a cargar el archivo.")
        os.replace(temp, C.ENTRADA / nombre)
    finally:
        temp.unlink(missing_ok=True)
    return nombre
```

### Todo o nada

El contenido llega en trozos de un mebibyte (`1 << 20` bytes), de modo que un archivo de gigabytes nunca ocupa gigabytes de memoria. Se escribe en un archivo temporal `.parte`. Solo si llegó **completo** se renombra con `os.replace`, que cambia el nombre en un solo paso.

El bloque `finally` se ejecuta siempre. Si algo falló, borra el temporal. Si todo fue bien, el temporal ya no existe y `missing_ok=True` evita una queja.

—Este es el patrón que le faltaba al perfil —dijo NILO—. La deuda 6.

—El mismo programa lo conoce en un sitio y lo olvida en otro.

Las notas usan la misma técnica y añaden una más:

**Código real** · `radiopases/server.py`

```python
def _leer_notas(i):
    p = C.carpeta_captura(i) / "notas.md"
    if not p.is_file():
        return ""
    crudo = p.read_bytes()
    try:
        s = crudo.decode("utf-8-sig")
    # editado a mano en otra codificacion
    except UnicodeDecodeError:
        s = crudo.decode("cp1252", "replace")
    return s.replace("\r\n", "\n")


def _guardar_notas(i, texto):
    """Antes de reemplazar las notas, la version
    anterior se agrega a notas_historial.md: nada se
    pierde."""
    if not isinstance(texto, str):
        raise ValueError("Faltan las notas")
    carpeta = C.carpeta_captura(i)
    p = carpeta / "notas.md"
    with CANDADO:
        texto = texto.replace("\r\n", "\n")
        antes = _leer_notas(i)
        copia = bool(antes.strip()) and antes != texto
        if copia:
            with open(carpeta / "notas_historial.md", "a",
                encoding="utf-8") as f:
                f.write(f"\n===== Versión reemplazada "
                    f"el "
                    f"{dt.datetime.
                        now():%Y-%m-%d %H:%M:%S}"
                    f" =====\n{antes.rstrip()}\n")
        temp = carpeta / "notas.md.parte"
        temp.write_text(texto, encoding="utf-8")
        os.replace(temp, p)
    return {"ok": True, "copia": copia}
```

Antes de reemplazar, la versión anterior se **añade** a un historial. Un **candado** (`CANDADO`) hace que dos guardados simultáneos no se mezclen. Y si alguien editó el archivo con otra codificación, hay un segundo intento con `cp1252`.

## Escena 6: El trabajo largo

Un análisis puede tardar muchos minutos. Si el servidor lo hiciera mientras responde, el navegador esperaría mudo.

**Código real** · `radiopases/server.py`

```python
def _trabajo(fn, **kw):
    tid = uuid.uuid4().hex[:10]
    est = {"estado": "corriendo", "log": [],
        "progreso": 0.0, "mensaje": "", "resultado": None,
        "error": None}
    # se conservan los que corren y los ultimos terminados
    with CANDADO:
        hechos = [k for k,
            v in TRABAJOS.items()
            if v["estado"] != "corriendo"]
        for k in hechos[:-MAX_TERMINADOS]:
            del TRABAJOS[k]
        TRABAJOS[tid] = est

    def log(m): est["log"].append(str(m))
    def prog(p, m=""):
        est["progreso"] = p
        est["mensaje"] = m or est["mensaje"]

    def run():
        try:
            est["resultado"] = fn(log=log, progreso=prog,
                **kw)
            est["estado"] = "listo"
            est["progreso"] = 1.0
        except Exception as e:
            est["estado"] = "error"
            est["error"] = str(e)
            est["log"].append("ERROR: " + str(e))
            traceback.print_exc()
    threading.Thread(target=run, daemon=True).start()
    return tid
```

### Un hilo y una libreta

La función crea una **libreta de estado**, un diccionario, y lanza un **hilo**: otra línea de ejecución dentro del mismo programa. Responde de inmediato con un identificador. El navegador pregunta cada poco cómo va.

`log` y `prog` son **clausuras**: funciones definidas dentro de otra que recuerdan sus variables. El análisis las recibe como parámetros y no sabe nada de servidores. A esto se le llama **inyectar** una dependencia.

El candado protege la limpieza: se borran los trabajos terminados salvo los veinte últimos. `hechos[:-MAX_TERMINADOS]` significa «todos menos los veinte finales».

El hilo es `daemon`: al cerrar el programa, muere con él. Los trabajos no se cancelan ni sobreviven al cierre.

### Las dos entradas

`ThreadingHTTPServer` atiende cada conexión en su propio hilo. La clase `H` hereda del manejador estándar y define qué hacer.

**Código real** · `radiopases/server.py`

```python
class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def handle(self):
        # el navegador cancela descargas (audio/video al
        # saltar de tramo, pestana cerrada): no es un
        # error
        try:
            super().handle()
        except (ConnectionError, TimeoutError):
            pass

    def _cuerpo(self):
        n = int(self.headers.get("Content-Length") or 0)
        if not 0 <= n <= MAX_JSON:
            raise ValueError("Petición demasiado grande")
        return json.loads(self.rfile.read(n)
            or b"{}") if n else {}
```

El nombre del método importa: la clase base llama a `do_GET` o a `do_POST` según el verbo.

**Código real** · `radiopases/server.py`

```python
def do_GET(self):
    u = urlparse(self.path)
    q = {k: v[0] for k,
        v in parse_qs(u.query).items()}
    p = unquote(u.path)
    try:
        if not _local(self):
            return _json(self,
                {"error": "origen no permitido"}, 403)
        # enlace de arranque: la clave pasa a una
        # cookie y sale de la direccion
        if p == "/" and "k" in q and _igual(q["k"],
            CLAVE):
            self.send_response(303)
            self.send_header("Set-Cookie",
                f"{_galleta(self)}={CLAVE}; Path=/; "
                f"HttpOnly; SameSite=Strict")
            self.send_header("Location", "/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if p.startswith(("/api/",
              "/datos/")) and not _autorizado(self):
            return _json(self, {"error": SIN_CLAVE},
                401)
        if p == "/api/notas":
            return _json(self,
                {"texto": _leer_notas(q.get("id"))})
        if p == "/api/contactos":
            return _json(self,
                contactos.info(int(q["norad"]),
                  q.get("nombre", "")))
        if p == "/api/perfil":
            pf = C.cargar_perfil()
            pf["_herramientas"] = {
                "ffmpeg": bool(C.FFMPEG),
                "gr_satellites": bool(C.GRSAT)}
            return _json(self, pf)
        if p == "/api/satelites":
            return _json(self,
                sat.buscar(q.get("q", "")))
        if p == "/api/capturas":
            return _json(self, analyze.listar())
        if p.startswith("/api/captura/"):
            return _json(self,
                C.leer_captura(
                  p[len("/api/captura/"):]))
        if p.startswith("/api/trabajo/"):
            t = TRABAJOS.get(p.split("/")[-1])
            return _json(self,
                t if t
                else {"error": "trabajo desconocido"},
                200 if t else 404)
        if p == "/api/inspeccionar":
            return _json(self,
                entrada.inspeccionar(q.get("archivo",
                    "")))
        if p == "/api/pases":
            pf = C.cargar_perfil()
            ns = [int(n) for n in q.get("norads",
                  "").split(",")
                if n] or pf.get("favoritos", [25544])
            return _json(self, sat.proximos_pases(ns,
                  float(q.get("horas", 24)), pf,
                  float(q.get("min_elev", 10))))
        if p.startswith("/datos/"):
            r = (C.DATOS / p[7:]).resolve()
            if C.DATOS.resolve() not in r.parents:
                return _json(self,
                    {"error": "ruta no permitida"},
                    403)
            return _archivo(self, r,
                self.headers.get("Range"))
        r = (WEB / ("index.html" if p == "/"
              else p.lstrip("/"))).resolve()
        if WEB.resolve() not in r.parents:
            return _json(self, {"error": "no"}, 403)
        return _archivo(self, r)
    except Exception as e:
        return _json(self, {"error": str(e)}, 500)
```

—Es una escalera de `if` —observó NILO—. El **orden** es la política.

—Léelo en voz alta.

—Primero el portero. Después el canje de la llave. Después, la exigencia de llave para la API y los datos. Solo entonces las rutas. Los archivos de la interfaz quedan al final y no piden llave: no contienen secretos.

En `do_POST` el orden es el mismo. Cuando se rechaza una petición, `_descartar` lee y tira el cuerpo para que el navegador alcance a recibir la respuesta.

**Código real** · `radiopases/server.py`

```python
def _json(h, obj, code=200):
    b = json.dumps(obj, ensure_ascii=False,
        default=str).encode("utf-8")
    h.send_response(code)
    h.send_header("Content-Type",
        "application/json; charset=utf-8")
    h.send_header("Content-Length", str(len(b)))
    h.end_headers()
    h.wfile.write(b)
```

## Escena 7: Saltar dentro de una grabación

Para avanzar un audio, el navegador pide **un tramo**: la cabecera `Range: bytes=2-5`.

**Código real** · `radiopases/server.py`

```python
def _archivo(h, ruta, rango=None):
    if not ruta.is_file():
        return _json(h, {"error": "no existe"}, 404)
    n = ruta.stat().st_size
    tipo = mimetypes.guess_type(str(ruta))[
        0] or "application/octet-stream"
    a, b = 0, n - 1
    if rango and (m := re.match(r"bytes=(\d*)-(\d*)",
          rango)):
        a = int(m.group(1) or 0)
        b = int(m.group(2)) if m.group(2) else n - 1
        h.send_response(206)
        h.send_header("Content-Range",
            f"bytes {a}-{b}/{n}")
    else:
        h.send_response(200)
    h.send_header("Content-Type", tipo)
    h.send_header("Accept-Ranges", "bytes")
    h.send_header("Content-Length", str(b - a + 1))
    h.end_headers()
    with open(ruta, "rb") as f:
        f.seek(a); resto = b - a + 1
        while resto > 0:
            c = f.read(min(1 << 20, resto))
            if not c:
                break
            h.wfile.write(c); resto -= len(c)
```

El operador `:=` asigna y devuelve el valor a la vez. La respuesta parcial usa el código **206**.

—El protocolo permite más formas de las que dibuja esta expresión —dijo Vantor—. `bytes=-3` significa «los **últimos** tres». Pruébalo. Y pide un comienzo más allá del final.

**Experimento** · tramos que nadie esperaba

```python
import io, tempfile
from pathlib import Path
from radiopases import server


class Falso:
    def __init__(self):
        self.wfile, self.h = io.BytesIO(), {}

    def send_response(self, c):
        self.codigo = c

    def send_header(self, k, v):
        self.h[k] = v

    def end_headers(self):
        pass


f = Path(tempfile.mkdtemp()) / "a.bin"
f.write_bytes(b"0123456789")
for tramo in ("bytes=2-5", "bytes=-3", "bytes=20-"):
    p = Falso()
    server._archivo(p, f, tramo)
    print(tramo, "->", p.codigo,
          "largo", p.h["Content-Length"],
          p.wfile.getvalue())
```

Salida:

```text
bytes=2-5 -> 206 largo 4 b'2345'
bytes=-3 -> 206 largo 4 b'0123'
bytes=20- -> 206 largo -10 b''
```

NILO leyó dos veces.

—El primero es correcto. El segundo entrega los **primeros** cuatro bytes en lugar de los tres últimos. El tercero anuncia una longitud **negativa**.

—¿Lo notaste usando la aplicación?

—No consta. Puede que el reproductor no pida esas formas, pero no lo he comprobado. Lo que sí he comprobado es que la función responde mal.

## Escena 8: Dos puertas con el mismo número

Quedaba una anotación del cuaderno del proyecto: en Windows, dos copias podían quedar en el mismo puerto. El bucle de `main` confía en que ocupar un puerto ocupado produzca un `OSError`.

**Experimento** · dos servidores en un puerto

```python
from http.server import ThreadingHTTPServer
from radiopases.server import H

a = ThreadingHTTPServer(("127.0.0.1", 0), H)
puerto = a.server_address[1]
try:
    b = ThreadingHTTPServer(("127.0.0.1", puerto), H)
    print("el segundo TAMBIEN abre el puerto")
    b.server_close()
except OSError:
    print("el segundo es rechazado")
a.server_close()
print("reutilizar direccion:",
      ThreadingHTTPServer.allow_reuse_address)
```

Salida:

```text
el segundo TAMBIEN abre el puerto
reutilizar direccion: 1
```

El puerto `0` pide al sistema uno libre cualquiera.

—En este Windows no hay error —dijo NILO—. La clase pide reutilizar la dirección, y aquí eso permite compartirla. El bucle nunca pasa al puerto siguiente.

—¿Y en otro sistema?

—No lo probé. Solo sé lo que ocurre en esta máquina.

La cookie con el puerto en el nombre no ayuda en este caso: las dos copias tienen **el mismo** puerto y claves distintas.

## Escena 9: Lo que la llave no cubre

—Haz la lista de lo que **no** protege —pidió Vantor—. Una defensa sin límites declarados es propaganda.

- Un programa que corre con tu usuario puede leer tus archivos directamente.
- Los navegadores no separan las cookies **por puerto**: otro servidor local podría recibirla.
- La conexión local es HTTP sin cifrar y no limita los intentos.
- La aplicación está pensada para un solo equipo. No se debe exponer a una red.

La documentación del proyecto cuenta que una revisión encontró fallos reales en versiones anteriores: rutas que leían o escribían fuera de las capturas, cargas sin límite de tipo ni tamaño, y la falta de la clave. Se corrigieron en la versión 7.2. La misma documentación aclara que **no fue una auditoría completa**.

## Bitácora del capítulo

- Escuchar en el bucle local reduce quién puede llamar, pero no a uno solo.
- `Host` y `Origin` frenan a páginas ajenas.
- Una clave aleatoria por sesión frena a quien no la conoce.
- Contra el escape de rutas: **resolver** y comprobar antepasados.
- Contra archivos a medias: temporal y reemplazo.
- Un trabajo largo va en un hilo, con una libreta de estado.
- Probar las entradas raras descubre lo que el uso normal oculta.

### Cuaderno de deudas

16. Las descargas parciales responden mal a `bytes=-N` y a un inicio fuera del archivo. **Reproducida.**
17. En Windows, una segunda copia puede abrir el mismo puerto en lugar de pasar al siguiente. **Reproducida.**

### Ejercicios del aprendiz

1. ¿Por qué no basta con prohibir el texto `..` en las rutas?
2. ¿Qué pasaría si `_subir` escribiera directamente con el nombre final y la red se cortara?
3. ¿Cómo debería responder el servidor a `bytes=20-` si el archivo mide 10?

Primera: hay rutas absolutas y otras formas de escapar; lo fiable es mirar el resultado resuelto. Segunda: quedaría una grabación incompleta con aspecto de buena, y podría reemplazar una anterior. Tercera: el protocolo reserva el código 416, «tramo no satisfacible».

## Epílogo del capítulo

La puerta quedó cerrada con llave. Al otro lado, el navegador mostraba una página en blanco.

—Ya puedo hablar —dijo NILO—. Ahora tengo que **mostrar**.

—Y mostrar —respondió Vantor, mientras apagaba la luz de la mirilla— también es afirmar. Un color puede mentir sin decir una palabra.

# Capítulo 15: El rostro de la máquina

## Escena 1: Tres idiomas para una cara

Vantor activó la pantalla mural. Solo mostraba una cuadrícula vacía.

—¿En qué idioma habla un navegador? —preguntó.

—En tres —dijo NILO.

- **HTML** dice **qué** hay: un título, un botón, una tabla.
- **CSS** dice **cómo se ve**: colores, tamaños, disposición.
- **JavaScript** dice **qué hace** cuando alguien actúa.

—Separar esas tres preguntas es una decisión de arquitectura. Empecemos por la primera.

### El esqueleto

**Código real** · `web/index.html`

```html
<!doctype html>
<!-- RadioPases · Copyright (C) 2026 [autor original]
  (proyecto original)
     SPDX-License-Identifier: GPL-3.0-or-later
     Software libre sin garantía. Conserva la atribución
       de origen: ver NOTICE y LICENSE. -->
<html lang="es">
<head>
<meta charset="utf-8"><meta name="viewport"
  content="width=device-width,initial-scale=1">
<title>RadioPases · Estación de recepción de
  satélites</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
```

Una página es un **árbol** de elementos. Cada uno puede llevar atributos. Dos importan mucho aquí:

- `id` nombra un elemento **único**.
- `class` agrupa elementos que comparten estilo o comportamiento.

**Código real** · `web/index.html`

```html
<nav class="pestanas" id="nav">
  <button data-v="estacion"
    class="act"><b>ШТАБ</b>Estación</button>
  <button data-v="nueva"><b>ПРИЁМ</b>Nueva
    captura</button>
  <button data-v="diario"><b>ЖУРНАЛ</b>Diario</button>
  <button data-v="pases"><b>ПРОГНОЗ</b>Próximos
    pases</button>
  <button data-v="resultado" id="tabRes"
    hidden><b>ИТОГ</b>Resultado</button>
</nav>
```

El atributo `data-v` es un **dato propio** de la aplicación pegado al botón. No cambia el aspecto. El programa lo lee para saber qué vista mostrar. Las pestañas llevan un rótulo en cirílico: es decoración temática; el texto que informa está en español.

**Código real** · `web/index.html`

```html
<!-- NUEVA -->
<section id="v-nueva" class="vista">
  <div class="panel"><h2>1 · Audio del pase</h2>
    <label class="soltar" id="soltar"><input type="file"
      id="archivo" multiple
      accept="audio/*,video/*,.wav,.m4a,.mp3,.mp4,.flac,
      .ogg,.aac,.zip"><span id="soltarTxt">Arrastra aquí
      la grabación (WAV, M4A, MP3, MP4…) o pulsa para
      elegirla. También el ZIP de tu captura SDR (si viene
      en 3 partes, selecciónalas juntas)</span></label>
    <div id="infoHora" class="msg"></div>
  </div>
  <div class="panel"><h2>2 · Satélite y sintonía</h2>
    <div class="rapidos"><span>Atajos:</span><button
      class="chip" data-n="25544" data-f="437.550"
      data-nom="ISS">ISS · SSTV 437,550</button><button
      class="chip" data-n="25544" data-f="145.800"
      data-nom="ISS">ISS · voz 145,800</button></div>
    <div class="buscar"><input id="busca"
      placeholder="Busca por nombre o NORAD (ISS,
      ITUpSAT1, 35935…)"><button class="boton
      peq" id="btnBuscar">Buscar</button></div>
    <div id="resultadosSat" class="chips"></div>
    <div class="rejilla">
      <label>Satélite elegido<input id="n_nombre"
        placeholder="—"></label><label>NORAD<input
        id="n_norad" type="number"></label>
      <label>Frecuencia que sintonizaste (MHz)<input
        id="n_freq" type="number" step="0.001"></label>
      <label>Hora de inicio — solo si el archivo no la
        trae<input id="n_inicio"
        placeholder="2026-01-31 14:05:00"></label>
      <label>La hora que escribes es<select
        id="n_zona"><option value="local">Hora local de mi
        estación</option><option
        value="utc">UTC</option></select></label>
      <label>Frecuencia del tono CW (Hz) — opcional<input
        id="n_cw" type="number"
        placeholder="ej. 977"></label>
      <label class="chk"><input type="checkbox"
        id="n_dig"> Decodificación digital (gr_satellites,
        lenta)</label>
    </div>
    <div id="txSel" class="chips"></div>
  </div>
  <div class="acciones"><button class="boton grande"
    id="analizar">▶ ANALIZAR PASE</button><span
    id="msgNueva" class="msg"></span></div>
  <div class="panel consola" id="panelJob" hidden><div
    class="barra"><div id="barra"></div></div><div
    id="jobMsg" class="jobmsg"></div><pre
    id="consola"></pre></div>
</section>
<!-- DIARIO -->
```

No hay varias páginas. Hay una sola con varias **secciones**, y solo una visible. La caja `soltar` es una etiqueta que envuelve un selector de archivos oculto: pulsar en cualquier parte lo abre.

## Escena 2: El vestido

**Código real** · `web/style.css`

```css
:root{--hierro:#17120e;--hierro2:#241b14;--latón:#c9a24b;
  --latón2:#8a6a2a;--cobre:#b8662f;--rojo:#9b1c1c;
  --rojo2:#c0392b;--crema:#efe2c0;--tinta:#cdbf9e;
  --verde:#7fbf5a;--ambar:#ffb347;--cian:#4fb3c7}
```

`:root` define **variables** de estilo, como `--latón` o `--verde`. Después se usan con `var(...)`. Cambiar el color en un sitio lo cambia en todos. Es la misma idea que las constantes de `config.py`.

### Mostrar solo una vista

La regla clave de la navegación es diminuta: `.vista` tiene `display:none` y `.vista.act` tiene `display:block`. Cambiar de pantalla es **poner o quitar una clase**.

La rejilla de formularios usa `repeat(auto-fit, minmax(220px,1fr))`: «pon tantas columnas de al menos 220 píxeles como quepan». Y una **consulta de medios** deja una sola columna en pantallas estrechas.

—Los adornos no enseñan lógica —dijo NILO.

—Algunos sí. La clase que pinta de verde un resultado es una **afirmación**. Recuérdalo.

## Escena 3: Las herramientas del aprendiz de JavaScript

La interfaz no usa bibliotecas. Todo empieza con cuatro ayudantes.

**Código real** · `web/app.js`

```javascript
const $=s=>document.querySelector(s),$$=s=>[...document.
  querySelectorAll(s)];
const api=async(u,b)=>{const r=await fetch(u,b===undefined
  ?{}:{method:'POST',headers:{'Content-Type'
  :'application/json'},body:JSON.stringify(b)});
  const j=await r.json();if(!r.ok||j.error
  )throw new Error(j.error||'error');return j};
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({
  '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let perfil={},archivoSubido=null,actual=null;
```

### Leer la sintaxis

- `const` crea un nombre que no se reasigna; `let`, uno que sí.
- `s => ...` es una **función flecha**, como una `lambda` de Python.
- `[...algo]` convierte en lista, parecido a `list(algo)`.
- `??` toma lo de la derecha solo si lo de la izquierda es nulo o indefinido.
- Las comillas invertidas permiten **plantillas** con `${valor}` dentro, como las cadenas `f` de Python.

### La promesa

`fetch` envía una petición y devuelve una **promesa**: un resultado que todavía no existe. `await` pausa **esa función** hasta que llegue, sin congelar la página.

`api` concentra las dos formas de llamar al servidor: sin cuerpo es `GET`; con cuerpo es `POST` con JSON. Y convierte cualquier respuesta de error en una **excepción**. Así cada parte del programa maneja los fallos de la misma manera.

### El enemigo en el texto

El nombre de un satélite o el texto de una baliza vienen **de fuera**. Si se insertan tal cual en la página, un `<` podría convertirse en un elemento, y un elemento puede traer código. `esc` reemplaza los cuatro caracteres peligrosos por sus códigos.

**Experimento** · el texto que quiere ser codigo

```python
def esc(s):
    tabla = {"&": "&amp;", "<": "&lt;",
             ">": "&gt;", '"': "&quot;"}
    return "".join(tabla.get(c, c) for c in str(s))


malo = '<img src=x onerror=robar()>'
print(esc(malo))
print(esc('SAT "uno" & dos'))
```

Salida:

```text
&lt;img src=x onerror=robar()&gt;
SAT &quot;uno&quot; &amp; dos
```

Esa función de Python es una **réplica** de la regla de `esc`, no el código de la aplicación. Muestra la idea: el texto hostil queda como texto visible. `esc` no cambia la comilla simple, así que solo basta si los atributos van entre comillas dobles, como en los fragmentos que verás.

—Para que funcione —dijo Vantor— hay que acordarse de llamarla **cada vez**. Es una defensa que depende de la disciplina.

> **Bitácora.** Todo dato que llega de fuera es texto hasta que se demuestre lo contrario. Nunca es código.

## Escena 4: Un solo oído para muchos botones

**Código real** · `web/app.js`

```javascript
function ver(v){$$('.vista').forEach(e=>e.classList.
  toggle('act',e.id==='v-'+v));$$('#nav button').forEach(
  b=>b.classList.toggle('act',b.dataset.v===v));
  if(v==='diario')cargarDiario();if(v==='pases'
    &&!$('#tablaPases tbody').children.length)pases()}
$('#nav').addEventListener('click',e=>{const b=e.target.
  closest('button');if(b)ver(b.dataset.v)});
```

`toggle(clase, condición)` pone la clase si la condición es verdadera y la quita si no. Una sola línea activa una vista y apaga las demás.

El programa no instala un escuchador en cada pestaña. Instala **uno** en el contenedor. El clic **sube** desde el botón hasta él, y `closest('button')` averigua cuál fue. Se llama **delegación de eventos**.

**Código real** · `web/app.js`

```javascript
const CAMPOS=['indicativo','grid','altitud_m',
  'utc_offset_h','nombre','correo','ciudad','cable_m',
  'preamplificador','grabador'];
function pintarPerfil(){CAMPOS.forEach(c=>$('#p_'+c).
  value=perfil[c]??'');$('#hdrInd').textContent=perfil.
  indicativo||'—';$('#hdrGrid').textContent=perfil.grid
  ||'—';
  $('#lampFfmpeg').className=perfil._herramientas?.ffmpeg
    ?'on':'warn';$('#lampGr').className=perfil.
    _herramientas?.gr_satellites?'on':'warn';
  const lista=(id,arr,act,clave)=>{$(id).innerHTML=arr.
    map((x,i)=>`<div class="fila ${i==perfil[act]?'activa'
    :''}"><span>${esc(x.nombre
    )}</span><button data-a="usar" data-k="${clave}" \
data-i\
="${i}">usar</button><button data-a="borrar" data-k="\
${clave}" data-i\
="${i}">✕</button></div>`).join('')};
  lista('#listaRadios',perfil.radios,'radio_activo',
    'radios');lista('#listaAntenas',perfil.antenas,
    'antena_activa','antenas')}
async function cargarPerfil(){perfil=await api(
  '/api/perfil');pintarPerfil()}
```

`CAMPOS` evita escribir diez veces la misma instrucción. La interfaz mantiene una copia del perfil en memoria, la **dibuja** y la envía entera al guardar. La función `pintarPerfil` siempre redibuja desde los datos: la pantalla no guarda su propia verdad.

## Escena 5: Cargar y preguntar

**Código real** · `web/app.js`

```javascript
async function subirVarios(lista){const fs=[...lista];
  const zips=fs.filter(f=>/\.zip$/i.test(f.name));
  if(zips.length<2)return subir(fs[0]);
  for(const f of zips.slice(0,-1)){$('#soltarTxt').
    textContent=`Subiendo ${f.name}…`;try{await enviar(f)
    }catch(e){return falloCarga(f,e)}}
  return subir(zips[zips.length-1])}
async function enviar(f){if(f.size>4*1024**3
  )throw new Error('El archivo pesa más de 4 GB.');
  const r=await fetch('/api/subir?nombre='+
    encodeURIComponent(f.name),{method:'POST',body:f});
    const j=await r.json();if(!r.ok||j.error
    )throw new Error(j.error||'error');return j}
```

Una captura SDR puede venir en varias partes ZIP. Se suben en orden, esperando cada una, y la última dispara la inspección. El bucle `for` con `await` es **secuencial** a propósito.

**Código real** · `web/app.js`

```javascript
async function subir(f){$('#soltarTxt').textContent=
  `Subiendo ${f.name} (${(f.size/1e6).toFixed(1)} MB)…`;
  let j;try{j=await enviar(f)}catch(e){return falloCarga(
    f,e)}
  archivoSubido=null;$('#infoHora').textContent=
    'Revisando el archivo…';
  try{const i=await api('/api/inspeccionar?archivo='+
    encodeURIComponent(j.archivo));archivoSubido=i.
    archivo;
    soltar.classList.add('listo');$('#soltarTxt').
      textContent='✔ '+i.archivo.split('/').pop()+(i.iq
      ?' + IQ':'')+' · listo para analizar';
      $('#n_inicio').value='';$('#n_zona').value='local';
    const tz=h=>'UTC'+(h<0?'−':'+')+Math.abs(h);
    $('#infoHora').textContent=!i.inicio_utc
      ?'No encontré la hora en el archivo: escríbela \
abajo.':i.venia_en_utc?`🕒 La hora venía en UTC: ${i.
      inicio_utc} → hora local de tu estación: ${i.
      inicio_local} (${tz(i.utc_offset_h
      )}). La uso automáticamente; deja la hora en \
blanco.`:`🕒 Inicio local: ${i.inicio_local} (= ${i.
      inicio_utc} UTC) · ${i.
      fuente_hora}. Deja la hora en blanco para usarla.`;
    if(i.norad){$('#n_norad').value=i.norad;
      $('#n_nombre').value=i.satelite||'';if(i.freq_mhz)$(
      '#n_freq').value=i.freq_mhz}
  }catch(e){$('#soltarTxt').textContent=
    '✖ No se pudo usar el archivo';$('#infoHora').
    textContent=e.message}}
```

La interfaz explica **de dónde salió la hora**: si venía en UTC, muestra la conversión; si no la encontró, pide escribirla. Es la tercera ley en acción: la máquina dice cuándo no sabe.

Fíjate en `textContent`. Escribe **texto**, sin interpretarlo como HTML. Es la forma segura por naturaleza.

**Código real** · `web/app.js`

```javascript
async function seguir(tid,alFin){$('#panelJob').hidden=
  false;$('#lampJob').className='warn';
  const t=setInterval(async()=>{try{const j=await api(
    '/api/trabajo/'+tid);$('#barra').style.width=Math.
    round(j.progreso*100)+'%';$('#jobMsg').textContent=j.
    mensaje||'';
    const c=$('#consola');c.textContent=j.log.join('\n');
      c.scrollTop=c.scrollHeight;
    if(j.estado!=='corriendo'){clearInterval(t);
      $('#lampJob').className=j.estado==='listo'?'on':'';
      $('#analizar').disabled=false;if(j.estado==='listo'
      )alFin(j.resultado);else $('#msgNueva').textContent=
      '✖ '+j.error}}catch(e){clearInterval(t)}},900)}
$('#analizar').onclick=async()=>{if(!archivoSubido){
  $('#msgNueva').textContent='Primero elige el audio';
  return}
  const norad=$('#n_norad').value,freq=$('#n_freq').value;
    if(!norad||!freq){$('#msgNueva').textContent=
    'Indica satélite (NORAD) y frecuencia';return}
  $('#msgNueva').textContent='';$('#analizar').disabled=
    true;$('#consola').textContent='';
  try{const j=await api('/api/analizar',{archivo
    :archivoSubido,norad,freq,nombre:$('#n_nombre').value,
    inicio:$('#n_inicio').value,zona:$('#n_zona').value,
    cw_freq:$('#n_cw').value,digital:$('#n_dig').checked}
    );seguir(j.trabajo,r=>mostrar(r))}
  catch(e){$('#msgNueva').textContent='✖ '+e.message;
    $('#analizar').disabled=false}};
```

### Preguntar cada cierto tiempo

`setInterval` ejecuta una función cada 900 milisegundos. Cada vez pide el estado del trabajo y actualiza la barra y el registro. Cuando ya no está «corriendo», detiene el reloj.

Esta técnica se llama **sondeo**. No es la más eficiente, pero es sencilla y usa las mismas peticiones que todo lo demás.

—Lee el `catch` del final del sondeo —dijo Vantor.

—Si una consulta falla, detiene el reloj. Y no hace nada más.

—El botón de analizar se desactivó al empezar. ¿Quién lo reactiva?

NILO recorrió el código.

—Solo la rama en la que el trabajo termina. Con **una** consulta fallida, la pantalla dejaría de actualizarse, sin mensaje, y el botón quedaría apagado hasta recargar la página. Lo deduzco del código; no lo provoqué.

## Escena 6: Dibujar la evidencia

La pantalla de resultado se arma como un texto largo que se va ampliando. Cada bloque aparece solo si hay datos.

**Código real** · `web/app.js`

```javascript
function mostrar(r){actual=r;$('#tabRes').hidden=false;
  ver('resultado');const ok=new RegExp(
  'SSTV RECIBIDA|TRAMA|'+
      'TELEMETRÍA DECODIFICADA|'+
      'CW DECODIFICADA').test(r.veredicto);
  let h=`<div class="panel"><div class="veredicto ${ok
    ?'ok':'no'}">${esc(r.veredicto)}</div>
  <div>${esc(r.
    nombre)} · NORAD ${r.norad} · ${esc(r.inicio_local.
    replace('T',' ').slice(0,19))} local · ${r.freq_mhz.
    toFixed(4)} MHz</div>
  <div class="nixie"><div class="disco"><b>${r.elev_max}°\
</b><sm\
all>elevación máx</small></div><div class="disco"><b>\
${Math.round(r.niveles.duracion_s)}s</b><small>duración</\
small></div>
  <div class="disco"><b>${r.sstv.length}</b><sma\
ll>imágenes SSTV</small></div><div class="disco"><b>${r.
    cortes_memoria.
    length}</b><small>cambios de memoria</small></div>\
</div>
  ${r.visible?'':'<div \
class="aviso">El satélite estaba BAJO EL HORIZONTE en \
esta grabación: no pudo recibirse. Revisa el satélite y \
la hora.</div>'}
  <div class="fila-aud">Audio \
original<audio controls src="${U(r.audio
    )}"></audio></div>
  <div class="fila-aud">Audio \
mejorado (filtrado y normalizado)<audio controls src="${U(
    r.archivos.mejorado_completo)}"></audio></div></div>`;
```

Antes de cualquier hallazgo, un aviso: si el satélite estaba bajo el horizonte, no pudo recibirse. La primera ley va arriba.

Los paneles tienen cuidado con las palabras. La lectura débil se anuncia así:

**Código real** · `web/app.js`

```javascript
function panelDebil(d){
  let h=`<div class="panel"><h2>KOSTKA · lectura de \
señal débil (sin CRC verificado)</h2><div>${d.
  candidatas} ráfaga(s) candidata(s) · ${d.rafagas.
  length} leída(s)</div>`;
  if(d.rafagas.length)h+=
    '<div class="aviso">⚠ Lectura por confirmar: no es \
una trama con CRC correcto y no debe subirse a SatNOGS \
como paquete válido.</div>';
```

Y una tarjeta de baliza distingue las lecturas dudosas, muestra los votos y pide comprobar de oído. El panel de T.MicroSat advierte que ciertos archivos llevan la posición del satélite y que no se deben publicar.

### Una precaución sutil

**Código real** · `web/app.js`

```javascript
async function cargarNotas(r){const t=$('#notas'),
  b=$('#gNotas'),m=$('#msgPub');
  try{const j=await api('/api/notas?id='+
    encodeURIComponent(r.id));if(actual!==r)return;
    t.value=j.texto;t.disabled=b.disabled=false;
    t.placeholder='Qué radio, memorias, qué oíste…'}
  catch(e){t.placeholder=
    'No pude cargar las notas. Para no borrarlas, \
guardar está desactivado.';m.textContent='✖ '+e.message;
    return}
  b.onclick=async()=>{try{const j=await api('/api/notas',{
    id:r.id,texto:t.value});m.textContent=j.copia
    ?'✔ Notas guardadas (la versión anterior quedó en \
notas_historial.md)':'✔ Notas guardadas'}catch(e){
    m.textContent='✖ '+e.message}}}
```

Dos detalles dignos de un ingeniero:

- Si mientras llegaban las notas el usuario abrió **otra** captura, `actual!==r` descarta la respuesta atrasada. Evita una **condición de carrera**.
- Si la carga falla, **Guardar** sigue desactivado. Guardar un cuadro vacío borraría las notas.

Los enlaces externos pasan por otro filtro: solo se vuelven enlace si empiezan por `http`, y se abren sin dar a la otra página acceso a esta.

**Código real** · `web/app.js`

```javascript
const enlace=(u,t)=>/^https?:\/\//i.test(u||'')
  ?`<a href="${esc(u
  )}" target="_blank" rel="noopener noreferrer">${esc(t
  ||u)}</a>`:esc(t||u);
const bajar=p=>`<a href="${U(p)}" download>${esc(p.split(
  '/').pop())}</a>`;
```

## Escena 7: El verde que no se ganó

—Ahora, la afirmación sin palabras —dijo Vantor.

**Código real** · `web/app.js`

```javascript
function insignia(v){const ok=new RegExp(
  'SSTV RECIBIDA|TRAMA|'+
      'TELEMETRÍA DECODIFICADA|'+
      'CW DECODIFICADA').test(v),med=/CW|INDICIOS/.test(v
        );return `<span class="insignia ${ok?'ins-ok':med
        ?'ins-med':'ins-no'}">${esc(v)}</span>`}
```

En el libro, la expresión larga aparece escrita con `new RegExp` y partida en trozos para caber en la pantalla; el patrón es el mismo. La insignia elige un color buscando **palabras** dentro de la frase del veredicto: verde si contiene alguna de la primera lista, ámbar si alguna de la segunda, gris en otro caso.

—¿Por qué buscar palabras? —preguntó NILO.

—No sé por qué se eligió. Comprueba **qué hace**. Toma las expresiones del archivo real y dales las frases del juez.

**Experimento** · de que color sale cada veredicto

```python
import re
from pathlib import Path
import radiopases

js = (Path(radiopases.__file__).parent.parent
      / "web" / "app.js").read_text("utf-8")
cuerpo = js[js.index("function insignia"):][:300]
ok, med = re.findall(r"=/(.+?)/\.test", cuerpo)

frases = [
    "SSTV RECIBIDA (parcial)",
    "KOSTKA: TRAMA AX.25 DECODIFICADA (2)",
    "POSIBLE TRAMA DIGITAL: revisar",
    "MELODÍA DE BALIZA RECIBIDA (6 notas)",
    "CW analizado (lectura tentativa)",
    "SIN RESULTADOS",
]
for f in frases:
    color = ("verde" if re.search(ok, f) else
             "ambar" if re.search(med, f) else "gris")
    print(f"{color:6} {f[:46]}")
```

Salida:

```text
verde  SSTV RECIBIDA (parcial)
verde  KOSTKA: TRAMA AX.25 DECODIFICADA (2)
verde  POSIBLE TRAMA DIGITAL: revisar
gris   MELODÍA DE BALIZA RECIBIDA (6 notas)
ambar  CW analizado (lectura tentativa)
gris   SIN RESULTADOS
```

La expresión es sencilla y la interpretan igual el `re` de Python y JavaScript.

NILO tardó en hablar.

—«**Posible** trama digital: revisar» sale en **verde**, igual que una trama con CRC. Basta con que contenga la palabra «TRAMA».

—Es lo que prometí que verías.

—Y una melodía recibida sale en **gris**, el color de «sin resultados».

—El juez fue prudente con sus palabras y el pintor no las leyó. ¿Cómo lo arreglarías?

—Que el servidor envíe junto a la frase un **nivel**: verificado, tentativo o nada. El color dependería del nivel, no de la ortografía de la frase. Es una propuesta; no está en el programa.

La misma expresión decide el color del veredicto grande en la pantalla de resultado. El proyecto tiene anotado el verde de la trama posible entre los comportamientos conocidos.

## Escena 8: El borrador a la vista

**Código real** · `web/app.js`

```javascript
async function publicar(tipo,n){$('#msgPub').textContent=
  'Generando paquete (tarjeta, video, textos)…';
  try{const j=await api('/api/publicar',{id:actual.id,
    tipo,n,correo_op:$('#correoOp').value});
    $('#msgPub').innerHTML=
      `✔ Paquete listo en <code>datos/${esc(j.carpeta
      )}</code> <button class="boton peq" \
id="abrirP">Abrir carpeta</button>`;$('#abrirP').onclick=(
      )=>api('/api/abrir',{ruta:j.carpeta})}
  catch(e){$('#msgPub').textContent='✖ '+e.message}}
async function reCw(f){if(!f)return;
```

Las acciones largas escriben primero un mensaje de espera. Los errores vuelven como excepciones y se muestran en el mismo lugar.

Al abrir la aplicación, la última línea carga el perfil. Si falla, por ejemplo por falta de clave, inserta un aviso visible arriba de la página en lugar de quedarse en blanco.

## Bitácora del capítulo

- HTML nombra, CSS viste y JavaScript actúa.
- La pantalla se redibuja a partir de los datos.
- Todo texto externo se escapa, o se escribe con `textContent`.
- La delegación de eventos instala un escuchador para muchos botones.
- El sondeo es simple, pero necesita un plan para sus fallos.
- Una respuesta atrasada no debe pisar la pantalla actual.
- El color es una afirmación y debe merecer la misma prueba que el texto.

### Cuaderno de deudas

18. La interfaz pinta de verde «POSIBLE TRAMA DIGITAL» y de gris una melodía recibida. **Comprobada con las expresiones del archivo.**
19. Si falla una consulta del sondeo, la pantalla se detiene sin aviso y el botón queda desactivado. **Deducida del código.**

### Ejercicios del aprendiz

1. ¿Qué ventaja tiene `textContent` frente a `innerHTML`?
2. Cambia el sondeo, sobre el papel, para tolerar dos fallos seguidos.
3. ¿Por qué es frágil decidir un color con palabras de una frase?

Primera: nunca interpreta el texto como elementos. Segunda: contar los fallos en el `catch`, poner el contador a cero tras cada éxito y, al tercero, detener, avisar y reactivar el botón. Tercera: cualquier cambio de redacción cambia el color sin que nadie lo decida.

## Epílogo del capítulo

La pantalla ya mostraba pases, veredictos y botones. En una esquina, uno decía **Redactar correo**.

NILO lo miró largo rato.

—Hasta ahora, si me equivocaba, el error se quedaba aquí.

—Y con ese botón —dijo Vantor— tus errores aprenden a viajar. Antes de abrirlo, decidamos qué puede salir de la estación.

# Capítulo 16: Lo que sale de la estación

## Escena 1: La esclusa

En la Estación Meridiana, todo lo que salía pasaba por una esclusa de dos compuertas.

—¿Por qué dos? —preguntó Vantor.

—Para revisar antes de que sea irreversible.

—Un correo enviado no vuelve. ¿Qué va a hacer tu programa?

—Preparar el informe y el correo. **No enviarlos**.

### Una decisión escrita en el código

`correo.py` fabrica un borrador. No hay en la aplicación ninguna función que envíe correo. La persona lo revisa y lo envía con su propio programa.

—No es una limitación —dijo NILO—. Es la segunda compuerta.

## Escena 2: Una sola fuente de afirmaciones

El PDF y el correo cuentan los hallazgos. Si cada uno los redactara por su cuenta, tarde o temprano dirían cosas distintas.

**Código real** · `radiopases/informe.py`

```python
def calidad(r, idioma):
    """descripcion gruesa del pase que no sirve para
    ubicar la estacion"""
    alto = r.get("elev_max", 0)
    if idioma == "en":
        return ("high pass" if alto >= 45
            else "medium-elevation pass" if alto >= 20
            else "low pass")
    return ("pase alto" if alto >= 45
        else "pase de altura media" if alto >= 20
        else "pase bajo")


def hallazgos(r, idioma="en"):
    """[(titulo, [frases], verificado)] de lo que de
    verdad se obtuvo; lo usan el PDF y el correo"""
    en = idioma == "en"; out = []
    fc = r.get("funcube") or {}
    if fc.get("n_tramas"):
        n, g = fc["n_tramas"], fc.get("n_grsat")
        l = [(f"{n} distinct 256-byte frames accepted "
              f"by Reed-Solomon decoding." if en
              else f"{n} tramas distintas de 256 bytes "
              f"aceptadas por Reed-Solomon.")]
        if g is not None:
            l.append((f"{g} of them were also produced "
                  f"by a plain gr-satellites run; the "
                  f"rest come from our own demodulator "
                  f"feeding the gr-satellites FEC "
                  f"decoder." if en else f"{g} salieron "
                  f"también con gr-satellites directo; "
                  f"el resto, con el demodulador "
                  f"propio y el corrector de errores "
                  f"de gr-satellites."))
        l += [(f'Fitter message ({m["trama"]}): '
              f'"{m["texto"]}"' if en
              else
              f'Mensaje ({m["trama"]}): "{m["texto"]}"')
            for m in fc.get("mensajes", [])]
        h = fc.get("historia")
        if h:
            l.append((f"Whole Orbit data: "
                  f"{h['registros']} consecutive "
                  f"one-minute records." if en
                  else f"Historia de órbita: "
                  f"{h['registros']} registros "
                  f"seguidos de un minuto."))
            if h.get("con_sombra") and "coinciden" in h:
                l.append((f"Measured eclipse matches "
                      f"the TLE prediction in "
                      f"{h['coinciden']} of "
                      f"{h['registros']} minutes (time "
                      f"alignment fitted by us)." if en
                      else f"La sombra medida coincide "
                      f"con la calculada en "
                      f"{h['coinciden']} de "
                      f"{h['registros']} minutos "
                      f"(alineando la hora)."))
        out.append(("AO-73 / FUNcube-1 telemetry" if en
              else "Telemetría AO-73 / FUNcube-1", l,
              True))
    tm = r.get("tmicrosat") or {}
    if tm.get("n_tramas"):
        o = sorted({f"{t['origen']} > {t['destino']}"
              for t in tm["tramas"]})
        l = ([(f"{tm['n_tramas']} distinct AX.25 frames "
                f"with valid CRC ({', '.join(o)}), "
                f"GFSK 9600 G3RUH." if en
                else f"{tm['n_tramas']} tramas AX.25 "
                f"distintas con CRC correcto "
                f"({', '.join(o)}), GFSK 9600 G3RUH."),
              (f"{tm['n_normal']} with a standard "
                f"decoder and {tm['n_coherente']} only "
                f"with a coherent demodulator that "
                f"uses the known 16-byte header for "
                f"synchronisation. No symbols were "
                f"corrected; the CRC is checked at the "
                f"end." if en else f"{tm['n_normal']} con"
                f" el decodificador normal y "
                f"{tm['n_coherente']} solo con el "
                f"demodulador coherente, que usa la "
                f"cabecera conocida para sincronizar. "
                f"No se corrigieron símbolos; el CRC "
                f"se mira al final.")])
        debiles = sum(t.get("debil",
              False) for t in tm["tramas"])
        if debiles:
            l.append((f"{debiles} frame(s) were "
                  f"obtained by fewer than 5 "
                  f"processing variants: treat them "
                  f"with more caution (many variants "
                  f"are tried, so a chance 16-bit CRC "
                  f"match is possible)." if en
                  else f"{debiles} trama(s) salieron en "
                  f"menos de 5 variantes: tómalas con "
                  f"más cautela (se prueban muchas "
                  f"variantes y un acierto casual del "
                  f"CRC es posible)."))
        for k, g in enumerate(tm.get("gps", []), 1):
            l.append((f"GNSS block #{k} "
                  f"({g['utc'][11:19]} UTC), field "
                  f"layout interpreted by us: differs "
                  f"{g['diferencia_km']} km from the "
                  f"TLE prediction." if en
                  else f"Bloque GPS #{k} "
                  f"({g['utc'][11:19]} UTC), campos "
                  f"interpretados por la app: difiere "
                  f"{g['diferencia_km']} km de la "
                  f"órbita calculada."))
        out.append((f"{tm.get('nombre', 'T.MicroSat-1')}"
              f" frames" if en else f"Tramas de "
              f"{tm.get('nombre', 'T.MicroSat-1')}", l,
              True))
    k = r.get("kostka") or {}
    if k.get("tramas"):
        out.append(("KOSTKA AX.25 packets (CRC valid)"
              if en
              else "Paquetes AX.25 de KOSTKA (con CRC)",
              [f"{f['utc'][11:19]} UTC · {f['origen']} "
                f"> {f['destino']}: {f['info_texto']}"
                for f in k["tramas"]], True))
    if k.get("cw"):
        l = []
        for m in k["cw"]:
            campos = ", ".join(f"{c}={v}" for c,
                v in m.get("campos", {}).items())
            l.append(f"{m['utc'][11:19]} UTC, CW "
                f"~{m['wpm']} wpm: "
                f"{campos or m.get('texto_literal', '')}")
        l.append("Automatic CW reading (majority vote); "
            "please verify." if en else "Lectura CW "
            "automática (por mayoría); conviene "
            "verificarla.")
        out.append(("KOSTKA CW beacon" if en
              else "Baliza CW de KOSTKA", l, False))
    d = k.get("debil") or {}
    if d.get("rafagas"):
        l = [f"{x['utc'][11:19]} UTC: {x['texto']}"
            for x in d["rafagas"]]
        l.append("Weak-signal sequence decoding WITHOUT "
            "an independently verified CRC. Not a "
            "valid packet; please compare with your "
            "data." if en else "Lectura de señal débil "
            "SIN CRC verificado por separado. No es un "
            "paquete válido; falta confirmarla.")
        out.append(("KOSTKA 9600 weak-signal reading "
              "(unverified)" if en else "KOSTKA 9600, "
              "lectura débil (sin verificar)", l, False))
    if r.get("sstv"):
        out.append(("SSTV images (Robot 36)" if en
              else "Imágenes SSTV (Robot 36)",
              [(f"{s['utc_ini'][11:19]} UTC: "
                  f"{s['lineas_ok']}/"
                  f"{s['lineas_total']} clear lines" if en
                  else f"{s['utc_ini'][11:19]} UTC: "
                  f"{s['lineas_ok']}/"
                  f"{s['lineas_total']} líneas claras")
                for s in r["sstv"]], True))
    if r.get("melodias"):
        out.append(("Beacon melody" if en
              else "Melodía de baliza", [(f"{m['utc_ini'][
                  11:19]}"
                  f" UTC: {m['n_notas']} note segments "
                  f"detected in the "
                  f"{'audio demodulated from the I/Q'
                      if m.get('origen') == 'iq'
                        else 'audio'}"
                  if en else f"{m['utc_ini'][11:19]} UTC:"
                  f" {m['n_notas']} tramos de nota "
                  f"detectados en el "
                  f"{'audio demodulado del IQ'
                      if m.get('origen') == 'iq'
                        else 'audio'}"
                ) for m in r["melodias"]], False))
    if r.get("cw_deriva"):
        out.append(("CW beacon (drifting tone)" if en
              else "Baliza CW (tono con deriva)",
              [f"{g['utc_ini'][11:19]} UTC: ~{g['wpm']} "
                f"wpm, '{g['texto']}' "
                f"({'tentative' if en else 'tentativa'}"
                f")" for g in r["cw_deriva"]], False))
    return out
```

### El formato de un hallazgo

`hallazgos` devuelve una lista de ternas: **título**, **frases** y un valor lógico, **verificado**. El PDF y el correo leen la misma lista. Cuando el tercer valor es falso, ambos añaden «tentativo / sin verificar».

—Lee qué entra como verificado y qué no.

- **Sí:** tramas aceptadas por Reed-Solomon, tramas AX.25 con CRC, imágenes SSTV.
- **No:** la lectura de señal débil, el morse automático y las melodías.

—¿Una imagen es «verificada»? —objetó NILO—. No tiene suma de comprobación.

—Es una buena objeción. Una imagen la puede juzgar cualquier persona con la vista, y la etiqueta refleja ese criterio. Pero es una clase de evidencia distinta de un CRC, y la lista las marca igual.

Hay otra ausencia: el morse de tono fijo y las tramas de la decodificación genérica **no generan** ningún bloque.

Fíjate en las frases largas: dicen **cuántas** tramas salieron con cada método, advierten de las obtenidas por pocas variantes y recuerdan que los campos del GPS los **interpreta** la aplicación.

### Dos idiomas

`T` es una función diminuta: devuelve el primer argumento si el idioma es inglés y el segundo si no. El inglés va primero porque es el idioma recomendado para escribir a los equipos.

## Escena 3: Decir menos

—Quieres informar que escuchaste un satélite. ¿Qué dato de tu pase me diría **dónde** estabas?

NILO pensó en la geometría del capítulo 4.

—La órbita es pública. Si digo la hora y la elevación exactas, describo desde dónde se vería así el satélite. Eso reduce mucho los lugares posibles.

—Por eso `calidad` existe.

En lugar de la elevación exacta, el informe dice «pase alto», «de altura media» o «bajo», salvo que la persona marque una casilla. El locator se corta a **cuatro** caracteres.

—¿Eso garantiza el anonimato?

—No. Quedan la hora de la grabación, la ciudad si está en el perfil, el nombre y el correo en la firma. Solo **reduce** la precisión de lo que entrego.

**Código real** · `radiopases/informe.py`

```python
def _html(r, perfil, idioma, elevacion):
    en = idioma == "en"; T = (lambda a, b: a if en else b)
    est = r["estacion"]
    utc = r["inicio_utc"][:19].replace("T", " ")
    filas = [(T("Satellite", "Satélite"),
          f"{r['nombre']} (NORAD {r['norad']})"),
        (T("Station", "Estación"), f"{perfil[
            'indicativo']}"
          f" · {C.grid_publico(perfil)}"
          + (f" · {perfil.get('ciudad')}"
            if perfil.get("ciudad") else "")),
        (T("Recording start (UTC)",
            "Inicio de la grabación (UTC)"), utc),
        (T("Duration", "Duración"),
          f"{r['niveles']['duracion_s']:.0f} s"),
        (T("Tuned frequency", "Frecuencia"),
          f"{r['freq_mhz']:.4f} MHz"),
        (T("Receiver", "Receptor"), est.get("radio", "")),
        (T("Antenna", "Antena"), est.get("antena", "")),
        (T("Pass", "Pase"),
          f"{r['elev_max']}° " + T("maximum elevation",
            "de elevación máxima") if elevacion
          else calidad(r, idioma))]
```

### Texto que se vuelve página

El informe se construye como **HTML**. Cada texto que viene de los datos pasa por `html.escape`, el equivalente en Python de la función `esc` del capítulo anterior.

Las imágenes se **incrustan** dentro del archivo, codificadas en **base64**: un modo de escribir bytes cualesquiera con 64 caracteres seguros. Cada 3 bytes se vuelven 4 caracteres, así que el archivo crece un tercio. A cambio, es **un solo** archivo que no depende de otros.

**Código real** · `radiopases/informe.py`

```python
def _img(ruta, ancho="100%"):
    p = C.DATOS / ruta
    if not p.is_file():
        return ""
    return (f'<img style="max-width:{ancho}" '
        f'src="data:image/png;base64,'
        f'{base64.b64encode(p.read_bytes()).decode()}">')
```

## Escena 4: Un navegador como imprenta

**Código real** · `radiopases/informe.py`

```python
def _edge():
    for base in (os.environ.get("ProgramFiles(x86)"),
        os.environ.get("ProgramFiles"),
        os.environ.get("LOCALAPPDATA")):
        for sub in (
            r"Microsoft\Edge\Application\msedge.exe",
            r"Google\Chrome\Application\chrome.exe"):
            if base and (Path(base) / sub).is_file():
                return str(Path(base) / sub)
    return shutil.which("msedge") or shutil.which(
        "chromium") or shutil.which("google-chrome")


def a_pdf(ruta_html, ruta_pdf):
    nav = _edge()
    if not nav:
        return False
    tmp = tempfile.mkdtemp(prefix="rp_pdf_")
    try:
        if ruta_pdf.exists():
            ruta_pdf.unlink()
        subprocess.run([nav, "--headless=new",
              "--disable-gpu", "--no-first-run",
              f"--user-data-dir={tmp}",
              "--no-pdf-header-footer",
              f"--print-to-pdf={ruta_pdf}",
              ruta_html.resolve().as_uri()],
            capture_output=True, timeout=120)
        return (ruta_pdf.is_file()
            and ruta_pdf.stat().st_size > 1000)
    except Exception:
        return False
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
```

El programa no genera el PDF por sí mismo. Busca un navegador instalado, Edge o Chrome, y lo ejecuta **sin ventana** para imprimir la página.

Observa las precauciones:

- Un **perfil temporal**, para no tocar el del usuario.
- Un tiempo límite de 120 segundos.
- Borrar el PDF anterior antes de empezar.
- Comprobar que el nuevo **existe** y pesa más de mil bytes.
- Borrar la carpeta temporal en `finally`, pase lo que pase.

—Aquí sí se comprueba el resultado y no solo la intención —dijo NILO, recordando la deuda 12.

—Y si falla, la función dice `False` y la persona recibe el HTML. El fallo tiene un plan.

## Escena 5: El nombre del archivo

**Código real** · `radiopases/informe.py`

```python
def crear(r, idioma="en", elevacion=False, perfil=None):
    """Genera el informe en la carpeta de la captura.
    Devuelve {'carpeta', 'html', 'pdf' o None}."""
    perfil = perfil or C.cargar_perfil()
    idioma = "es" if idioma == "es" else "en"
    carpeta = C.CAPTURAS / r["id"] / "informe"
    carpeta.mkdir(parents=True, exist_ok=True)
    seguro = "".join(c if c.isalnum() or c in "-."
        else "-" for c in r["nombre"])
    base = (f"{perfil['indicativo']}_{seguro}_"
        f"{r['inicio_utc'][:10]}_"
        f"{'reception_report' if idioma == 'en'
            else 'informe'}"
      )
    h = carpeta / (base + ".html")
    p = carpeta / (base + ".pdf")
    h.write_text(_html(r, perfil, idioma, elevacion),
        encoding="utf-8")
    return {"carpeta": carpeta, "html": h,
        "pdf": p if a_pdf(h, p) else None}
```

El nombre del informe lleva el indicativo, el satélite y la fecha. El nombre del satélite se **sanea**: cada carácter que no sea letra, número, guion o punto se vuelve guion.

—¿Y el indicativo? —preguntó Vantor.

—No pasa por el filtro.

—Entre radioaficionados es común añadir una barra al indicativo cuando se opera en condiciones especiales, como `/P` de portátil. ¿Qué es una barra para un sistema de archivos?

**Experimento** · un indicativo con barra

```python
import os, tempfile
os.environ["RADIOPASES_DATOS"] = tempfile.mkdtemp()
from radiopases import config as C, informe

r = {"id": "x", "nombre": "SAT/A",
     "inicio_utc": "2026-01-01T00:00:00",
     "norad": 1, "freq_mhz": 437.0, "elev_max": 30,
     "niveles": {"duracion_s": 10}, "estacion": {}}
for ind in ("N0CALL", "N0CALL/P"):
    p = dict(C.PERFIL_BASE, indicativo=ind)
    try:
        d = informe.crear(r, "en", False, p)
        print(ind, "-> creado:", d["html"].name[:30])
    except FileNotFoundError:
        print(ind, "-> FileNotFoundError")
```

Salida:

```text
N0CALL -> creado: N0CALL_SAT-A_2026-01-01_recept
N0CALL/P -> FileNotFoundError
```

El satélite `SAT/A` no causa problema porque su barra se saneó. El indicativo sí.

—La barra hace que el sistema busque una carpeta llamada `N0CALL` que no existe —explicó NILO—. El informe no se crea. Y como el correo empieza creando el informe, tampoco hay correo.

—El mismo filtro estaba **una línea más arriba**. El remedio es pasar el nombre completo por él.

> **Bitácora.** Todo texto que acaba en un nombre de archivo se sanea, incluso el que escribió el dueño de la casa.

## Escena 6: El borrador

**Código real** · `radiopases/correo.py`

```python
def redactar(r, perfil, idioma="en", elevacion=False):
    en = idioma == "en"; hs = informe.hallazgos(r, idioma)
    fecha = r["inicio_utc"][:10]
    ind = perfil["indicativo"]
    grid = C.grid_publico(perfil)
    asunto = (f"{r['nombre']} reception report - "
        f"{fecha} - {ind} ({grid})" if en
        else f"Reporte de recepción {r['nombre']} - "
        f"{fecha} - {ind} ({grid})")
    L = [(f"Dear {r['nombre']} team," if en
          else f"Estimado equipo de {r['nombre']}:"), ""]
    L.append(f"My name is "
        f"{perfil.get('nombre') or '[YOUR NAME]'}, amat"
        f"eur radio station {ind}, locator {grid}. I "
        f"would like to share a reception of your "
        f"satellite." if en else f"Soy "
        f"{perfil.get('nombre') or '[TU NOMBRE]'}, esta"
        f"ción de radioaficionado {ind}, locator "
        f"{grid}. Quiero compartir una recepción de su "
        f"satélite.")
    L += ["", (f"Pass: {fecha}, recording started "
          f"{r['inicio_utc'][11:19]} UTC, "
          f"{r['niveles']['duracion_s']:.0f} s, "
          f"{r['freq_mhz']:.4f} MHz, " if en
          else f"Pase: {fecha}, grabación desde las "
          f"{r['inicio_utc'][11:19]} UTC, "
          f"{r['niveles']['duracion_s']:.0f} s, "
          f"{r['freq_mhz']:.4f} MHz, ")
        + (f"max elevation {r['elev_max']} deg." if en
          and elevacion
          else f"elevación máxima {r['elev_max']}°."
          if elevacion else informe.calidad(r,
            idioma) + "."), (f"Receiver: "
          f"{r['estacion'].get('radio', '')}. Antenna: "
          f"{r['estacion'].get('antena', '')}." if en
          else f"Receptor: "
          f"{r['estacion'].get('radio', '')}. Antena: "
          f"{r['estacion'].get('antena', '')}.")]
    if hs:
        L += ["", "What I obtained:" if en
            else "Lo que obtuve:"]
        for titulo, lineas, ok in hs:
            L.append(f"\n* {titulo}" + ("" if ok
                  else (" (tentative / unverified)" if en
                    else " (tentativo / sin verificar)")))
            muestra = lineas if len(
                lineas) <= 8 else lineas[:6] + (
                [f"... ({len(lineas) - 6} more in the "
                  f"attached report)"] if en
                else [f"... ({len(lineas) - 6} más en "
                  f"el informe adjunto)"])
            L += [f"  - {x}" for x in muestra]
    else:
        L += ["", "I could not decode any data from this "
            "recording." if en else "No logré decodificar"
            " datos en esta grabación."]
    L += ["", ("Most results come from processing the "
          "recording after the pass with software "
          "written with AI assistance. The attached "
          "report states what is verified and what is "
          "not." if en else "La mayoría de los "
          "resultados salen de procesar la grabación "
          "después del pase, con un programa escrito "
          "con ayuda de una IA. El informe adjunto "
          "indica qué está verificado y qué no."),
        ("I would be grateful if you could tell me "
          "whether the data is useful or correct. If "
          "it qualifies for a QSL card, I would be "
          "happy to receive one. I can send the raw "
          "recording if you wish." if en
          else "Les agradecería saber si los datos les "
          "sirven o son correctos. Si califica para "
          "una tarjeta QSL, me encantaría recibirla. "
          "Puedo enviar la grabación original si la "
          "desean."), "",
        "Best regards and 73," if en else "Saludos y 73,"]
    L += [x for x in (perfil.get("nombre"), ind,
          perfil.get("correo")) if x]
    return asunto, "\n".join(L) + "\n"
```

La función devuelve el asunto y el cuerpo. El texto dice abiertamente que la mayoría de los resultados salen de procesar la grabación **después** del pase, con un programa escrito con ayuda de una IA. Si no hay hallazgos, lo dice: «No logré decodificar datos».

Si un bloque tiene más de ocho frases, el correo muestra seis y remite al informe.

**Código real** · `radiopases/correo.py`

```python
def _datos_adjuntos(r, carpeta):
    rutas = []
    for clave in ("funcube", "tmicrosat"):
        for v in ((r.get(clave) or {}).get("archivos")
            or {}).values():
            p = C.DATOS / v
            if p.is_file() and p.suffix.lower() in (
                ".csv", ".kss"):
                rutas.append(p)
    rep = (r.get("kostka") or {}).get("reporte")
    if rep and (C.DATOS / rep).is_dir():
        rutas += [p for p
            in sorted((C.DATOS / rep).glob("*"))
            if p.suffix.lower() in (".csv", ".kss")]
    if not rutas:
        return None
    z = carpeta / f"data_{r['id']}.zip"
    with zipfile.ZipFile(z, "w",
        zipfile.ZIP_DEFLATED) as zf:
        for p in rutas:
            zf.write(p, p.name)
    return z


def crear(r, para="", idioma="en", elevacion=False,
    adjuntar_datos=True, perfil=None):
    perfil = perfil or C.cargar_perfil()
    idioma = "es" if idioma == "es" else "en"
    para = (para or "").strip()
    if para and not CORREO.fullmatch(para):
        raise ValueError("El correo del destinatario no "
            "tiene un formato válido.")
    rep = informe.crear(r, idioma, elevacion, perfil)
    asunto, cuerpo = redactar(r, perfil, idioma,
        elevacion)
    _, revision = redactar(r, perfil, "es", elevacion)
    carpeta = C.CAPTURAS / r["id"] / "correo"
    if carpeta.exists():
        shutil.rmtree(carpeta)
    carpeta.mkdir(parents=True)
    adj = [rep["pdf"] or rep["html"]]
    if adjuntar_datos:
        z = _datos_adjuntos(r, carpeta)
        if z:
            adj.append(z)
    m = EmailMessage()
    if para:
        m["To"] = para
    # Outlook lo abre como borrador
    m["Subject"] = asunto
    m["X-Unsent"] = "1"
    m.set_content(cuerpo)
    for p in adj:
        tipo = mimetypes.guess_type(p.name)[
            0] or "application/octet-stream"
        m.add_attachment(p.read_bytes(),
            maintype=tipo.split("/")[0],
            subtype=tipo.split("/")[1], filename=p.name)
    eml = carpeta / "borrador.eml"
    eml.write_bytes(m.as_bytes(policy=SMTP))
    (carpeta / "correo.txt").write_text(f"Para: "
        f"{para or '[ESCRIBE EL DESTINATARIO]'}\nAsunto"
        f": {asunto}\nAdjuntar: "
        f"{', '.join(p.name for p in adj)}\n\n{cuerpo}",
        encoding="utf-8")
    if idioma == "en":
        (carpeta / "para_que_revises_en_espanol.txt"
          ).write_text("Traducción para que revises (NO "
            "se envía):\n\n" + revision, encoding="utf-8")
    for p in adj:
        if p.parent != carpeta:
            shutil.copy2(p, carpeta / p.name)
    corto = (cuerpo if len(cuerpo) < 1500
        else cuerpo[:1400] + "\n[... copy the full text "
        "from correo.txt ...]\n")
    return {"carpeta": carpeta, "para": para,
        "asunto": asunto, "cuerpo": cuerpo,
        "revision_es": revision if idioma == "en" else "",
        "adjuntos": [p.name for p in adj],
        "mailto": f"mailto:{quote(para, safe='@')}?subjec"
        f"t={quote(asunto)}&body={quote(corto)}",
        "sin_datos": not informe.hallazgos(r, idioma),
        "pdf_ok": bool(rep["pdf"])}
```

### Defensas y detalles

El destinatario debe coincidir **entero** con una expresión que no admite espacios ni saltos de línea. Eso importa porque en un correo cada cabecera ocupa una línea. Un salto de línea dentro del destinatario sería un intento de **añadir cabeceras**, como una copia oculta.

**Experimento** · el destinatario con sorpresa

```python
from radiopases.contactos import CORREO

for texto in ("equipo@satelite.test",
              "a@b.test\nBcc: x@y.test",
              "a@b.test, c@d.test",
              "sin-arroba.test"):
    vale = bool(CORREO.fullmatch(texto))
    print(repr(texto)[:36].ljust(37),
          "vale" if vale else "NO")
```

Salida:

```text
'equipo@satelite.test'                vale
'a@b.test\nBcc: x@y.test'             NO
'a@b.test, c@d.test'                  NO
'sin-arroba.test'                     NO
```

La diferencia entre `search` y `fullmatch` es toda la defensa: `search` encontraría una dirección **dentro** del texto hostil y lo daría por bueno.

La cabecera `X-Unsent` hace que Outlook abra el archivo como borrador. Cuando el idioma es inglés, se guarda además una versión en español para que la persona sepa **qué está firmando**.

Dos avisos. `shutil.rmtree` borra la carpeta del correo anterior antes de crear la nueva: las correcciones hechas a esos archivos se pierden. Y los datos adjuntos se incluyen por omisión; en T.MicroSat llevan bytes de posición del satélite. Son adecuados para su **operador**, no para publicarlos.

## Escena 7: La agenda que no inventa

—¿A quién le escribes? —preguntó Vantor.

—Podría deducir la dirección: `info` arroba el dominio del equipo.

—Eso es **inventar** una dirección. Se llama adivinar.

`contactos.py` combina tres fuentes: un directorio incluido en el código, con la página de origen de cada dato; los contactos que guarda la persona; y un buscador en la web del operador.

**Código real** · `radiopases/contactos.py`

```python
DIRECTORIO = [{"norads": [69935, 98395],
      "equipo":
      "KOSTKA · YSpace, Universidad Tecnológica de Brno",
      "correos": [{"correo": "YSpace@vut.cz",
          "uso": "Consultas generales del proyecto. La "
          "web no indica un correo exclusivo para "
          "reportes.",
          "fuente": "https://cubesat.cz/contacts"}],
      "canales": [{"nombre": "Web del proyecto",
          "url": "https://cubesat.cz/tech-info",
          "nota": "Información para recibir KOSTKA."}],
      "consejo": "Si alguien del equipo ya te escribió, "
      "responde a ese correo (puedes guardarlo aquí "
      "abajo como contacto tuyo)."},
    {"norads": [66766, 98515],
      "equipo": "T.MicroSat-1 (TRON 1) · Tron Future",
      "correos": [{"correo": _TRON, "uso": "Contacto del "
          "operador; firmó la publicación que pedía "
          "ayuda para recibir sus balizas (29-11-2025).",
          "fuente": _TRON_FUENTE}],
      "canales": [{"nombre":
          "Hilo de Tron Future en Libre Space",
          "url": _TRON_FUENTE, "nota": "Foro público: no "
          "publiques allí datos que delaten tu "
          "ubicación."}], "consejo": ""},
    {"norads": [68433, 98379, 101134, 101135],
      "equipo": "Familia T.MicroSat · Tron Future",
      "correos": [{"correo": _TRON, "uso": "Publicado "
          "para T.MicroSat-1; es el mismo operador, no "
          "verificado para este satélite en particular.",
          "fuente": _TRON_FUENTE}],
      "canales": [{"nombre": "Web del operador",
          "url": "https://www.tronfuture.com/contact/",
          "nota": "Formulario corporativo."}],
      "consejo": ""}, {"norads": [39444],
      "equipo": "AO-73 / FUNcube-1 · AMSAT-UK y AMSAT-NL",
      "revisado": "2026-11-29",
      "correos": [{"correo": "operations@funcube.org.uk",
          "auto": False, "fuente": "https://funcube.org.u"
          "k/2019/11/21/happy-birthday-funcube-1/",
          "uso": "Publicado por el equipo FUNcube "
          "(21-11-2019) para que los colegios pidieran "
          "mensajes en el satélite. NO está anunciado "
          "como buzón de reportes de recepción y no sé "
          "si todavía lo revisan."}],
      "canales": [{"nombre": "FUNcube Data Warehouse",
          "url": "http://warehouse.funcube.org.uk",
          "nota": "Aquí se recoge la telemetría (con "
          "FUNcube Dashboard). Es el canal principal."},
        {"nombre": "Foro FUNcube",
          "url": "http://forum.funcube.org.uk",
          "nota": "La página de contacto remite aquí "
          "para ayuda con la recepción."},
        {"nombre": "Página de contacto",
          "url": "https://funcube.org.uk/contact/",
          "nota": "Solo publica una dirección postal."}],
      "consejo": "La telemetría va por el Data "
      "Warehouse. Si escribes a la dirección de "
      "arriba, pide que te indiquen el lugar correcto; "
      "si no responden, usa el foro (sin publicar tu "
      "audio ni la IQ)."},
    {"norads": [68795],
      "equipo":
      "OrigamiSat-2 · Institute of Science Tokyo",
      "correos": [],
      "canales": [{"nombre": "Web del proyecto",
          "url": "http://www.origami.titech.ac.jp/archive"
          "s/1958", "nota": "No pude abrirla al revisar "
          "(problema de certificado)."}],
      "consejo": "No encontré un correo publicado."},
    {"norads": [25544], "equipo": "ISS · ARISS",
      "correos": [],
      "canales": [{"nombre": "Formulario ARISS SSTV",
          "url":
          "https://ariss-usa.org/ARISS_SSTV/submit.php",
          "nota": "ARISS recibe las imágenes SSTV por "
          "formulario, no por correo."}], "consejo": ""},]
```

Mira el campo `"auto": False`. La dirección de ese equipo fue publicada para **otro** fin, y la entrada lo dice. La interfaz la muestra, pero **no la rellena sola** como destinatario. La entrada anota hasta dónde llega su certeza.

**Código real** · `radiopases/contactos.py`

```python
def guardados():
    try:
        return json.loads(_ruta_guardados().read_text(
              encoding="utf-8"))
    except Exception:
        return {}


def guardar(norad, correo, uso="", fuente=""):
    correo = (correo or "").strip()
    if not CORREO.fullmatch(correo):
        raise ValueError(
            "Ese correo no tiene un formato válido.")
    g = guardados()
    lista = [c for c in g.get(str(int(norad)),
          []) if c["correo"].lower() != correo.lower()]
    lista.append({"correo": correo,
          "uso": (uso or "")[:200],
          "fuente": (fuente or "guardado por ti")[:300],
          "fecha": dt.date.today().isoformat()})
    g[str(int(norad))] = lista
    _ruta_guardados().write_text(json.dumps(g, indent=2,
          ensure_ascii=False), encoding="utf-8")
    return lista
```

### La misma grieta, otra vez

—Esta forma me resulta conocida —dijo NILO—. Si el archivo no se puede leer, `guardados` devuelve un diccionario vacío. Y `guardar` escribe sobre él.

**Experimento** · la agenda que olvida

```python
import os, tempfile
os.environ["RADIOPASES_DATOS"] = tempfile.mkdtemp()
from radiopases import contactos as K

K.guardar(1, "uno@satelite.test")
K.guardar(2, "dos@satelite.test")
print("satelites:", sorted(K.guardados()))
K._ruta_guardados().write_text("{roto", "utf-8")
print("con archivo roto:", K.guardados())
K.guardar(3, "tres@satelite.test")
print("satelites:", sorted(K.guardados()))
```

Salida:

```text
satelites: ['1', '2']
con archivo roto: {}
satelites: ['3']
```

—Los dos primeros contactos desaparecieron. Es la deuda 4 del perfil, repetida.

—Un patrón peligroso que se repite deja de ser un descuido. Pide una herramienta común: **leer con prudencia y escribir con temporal**.

## Escena 8: Buscar sin abrir puertas

El buscador descarga páginas cuya dirección viene de una base de datos externa. Si alguien pusiera como «web del operador» una dirección de tu red local, tu propio programa iría a visitarla. Esa clase de abuso se llama **falsificación de peticiones del lado del servidor**.

**Código real** · `radiopases/contactos.py`

```python
# --------------------------------------------------------
# -------- buscador en la web del operador
def _publica(url):
    """solo http(s) hacia direcciones publicas: nada de
    este computador ni de la red local"""
    try:
        u = urlparse(url)
        if (u.scheme not in ("http",
              "https") or not u.hostname or u.username
            or u.port not in (None, 80, 443)):
            return False
        _direcciones(u.hostname, u.port or 80)
    except (OSError, ValueError):
        return False
    return True


def _direcciones(host, puerto):
    """IP de un nombre, solo si TODAS son publicas."""
    ips = [r[4][0] for r in socket.getaddrinfo(host,
          puerto, type=socket.SOCK_STREAM)]
    for i in ips:
        d = ipaddress.ip_address(i.split("%")[0])
        if not d.is_global or d.is_multicast:
            raise OSError("dirección no permitida")
    if not ips:
        raise OSError("sin dirección")
    return ips
```

**Experimento** · direcciones que no se visitan

```python
from radiopases import contactos as K

for url in ("file:///C:/secreto.txt",
            "http://127.0.0.1/",
            "http://192.168.1.1/",
            "http://[::1]/",
            "https://usuario@8.8.8.8/",
            "http://8.8.8.8:8080/",
            "https://8.8.8.8/"):
    print(url.ljust(28),
          "permitida" if K._publica(url) else "NO")
```

Salida:

```text
file:///C:/secreto.txt       NO
http://127.0.0.1/            NO
http://192.168.1.1/          NO
http://[::1]/                NO
https://usuario@8.8.8.8/     NO
http://8.8.8.8:8080/         NO
https://8.8.8.8/             permitida
```

El experimento usa direcciones numéricas, así que no consulta ningún servidor de nombres ni descarga nada. Solo evalúa la regla.

### El nombre que cambia

Comprobar y después conectar deja un hueco. Entre ambos pasos, el nombre podría resolver a **otra** dirección. La defensa resuelve una vez, comprueba y se conecta a **esa** dirección:

**Código real** · `radiopases/contactos.py`

```python
def _conectar(host, puerto, espera, origen=None):
    """Resuelve el nombre una sola vez, lo comprueba y
    conecta a esa misma IP: el DNS no puede
    cambiarla entre medio."""
    fallo = None
    for ip in _direcciones(host, puerto):
        try:
            return socket.create_connection((ip, puerto),
                espera, origen)
        except OSError as e:
            fallo = e
    raise fallo


class _HTTP(http.client.HTTPConnection):
    def connect(self):
        self.sock = _conectar(self.host, self.port,
            self.timeout, self.source_address)


class _HTTPS(http.client.HTTPSConnection):
    def connect(self):
        s = _conectar(self.host, self.port, self.timeout,
            self.source_address)
        # el certificado se comprueba contra el nombre
        self.sock = self._context.wrap_socket(s,
            server_hostname=self.host)
```

El certificado HTTPS se sigue comprobando contra el **nombre**. Cada redirección vuelve a pasar el examen, y no se usa el proxy del sistema, porque entonces no se podría comprobar el destino. El coste es claro: en una red que exija proxy, el buscador no funciona.

**Código real** · `radiopases/contactos.py`

```python
class _AbrirHTTP(urllib.request.HTTPHandler):
    def http_open(self, req):
        return self.do_open(_HTTP, req)


class _AbrirHTTPS(urllib.request.HTTPSHandler):
    def https_open(self, req):
        return self.do_open(_HTTPS, req)


class _Redir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg,
        headers, newurl):
        if not _publica(newurl):
            raise urllib.error.URLError(
                "redirección no permitida")
        return super().redirect_request(req, fp, code,
            msg, headers, newurl)


def _bajar(url):
    if not _publica(url):
        raise ValueError("dirección no permitida")
    req = urllib.request.Request(url,
        headers={"User-Agent":
          "RadioPases/7 (buscador de contactos)",
          "Accept": "text/html"})
    # sin proxy: no se podria comprobar el destino
    abridor = urllib.request.build_opener(
        urllib.request.ProxyHandler({}), _AbrirHTTP,
        _AbrirHTTPS, _Redir)
    with abridor.open(req, timeout=15) as r:
        if "html" not in (r.headers.get("Content-Type")
            or "").lower():
            return "", r.url
        return r.read(MAX_PAGINA).decode(
            r.headers.get_content_charset() or "utf-8",
            "replace"), r.url
```

### Leer lo escrito, no reconstruir

**Código real** · `radiopases/contactos.py`

```python
def extraer(pagina_html, url):
    """direcciones escritas tal cual en la pagina, con
    un trozo de contexto (no se reconstruyen
    direcciones ofuscadas)"""
    sin = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ",
        pagina_html)
    texto = re.sub(r"\s+", " ",
        html.unescape(re.sub(r"(?s)<[^>]+>", " ", sin)))
    enlaces = [html.unescape(m)
        for m in re.findall(
          r'(?i)href\s*=\s*["\']mailto:([^"\'?]+)',
          pagina_html)]
    out = {}
    for c in enlaces + CORREO.findall(texto):
        c = c.strip()
        if CORREO.fullmatch(c) and not BASURA.search(
            c) and c.lower() not in out:
            i = texto.lower().find(c.lower())
            out[c.lower()] = {"correo": c, "pagina": url,
                "contexto": texto[max(0,
                    i - 90):i + len(c) + 40].strip()
                if i >= 0
                else "enlace de correo en la página"}
    return list(out.values())


def buscar_en_web(norad):
    s = _ficha_satnogs(norad)
    web = s.get("website") or ""
    if not web.startswith("http"):
        return {"resultados": [], "paginas": [],
            "errores": ["SatNOGS no tiene la web de "
              "este operador. Usa los enlaces de "
              "búsqueda."]}
    dominio = (urlparse(web).hostname
        or "").removeprefix("www.")
    cola = [web]; vistas = []; hallados = {}; errores = []
    while cola and len(vistas) < MAX_PAGINAS:
        url = cola.pop(0)
        if url in vistas:
            continue
        vistas.append(url)
        try:
            cuerpo, final = _bajar(url)
        except Exception as e:
            errores.append(
                f"{url}: {getattr(e, 'reason', e)}")
            continue
        for r in extraer(cuerpo, final):
            hallados.setdefault(r["correo"].lower(), r)
        for h, t in re.findall(r'(?is)<a\b[^>]*?href\s*='
            r'\s*["\']([^"\'#]+)["\'][^>]*>(.*?)</a>',
            cuerpo):
            v = urljoin(final, html.unescape(h))
            host = (urlparse(v).hostname
                or "").removeprefix("www.")
            if (host == dominio
                and PISTAS.search(v + " " + t)
                and v not in vistas and v not in cola
                and not re.search(
                  r"\.(pdf|zip|png|jpe?g)$", v, re.I)):
                cola.append(v)
    return {"resultados": list(hallados.values()),
        "paginas": vistas, "errores": errores}
```

Es un **recorrido en anchura** con límites: una cola de páginas, una lista de visitadas, un máximo de siete y solo enlaces del mismo dominio que sugieran contacto. Solo extrae direcciones **escritas tal cual**. Si un sitio las disfraza para evitar a los recolectores, el programa respeta el disfraz.

La interfaz advierte que lo hallado puede ser de ventas, personal o antiguo. Una dirección encontrada no es una dirección **confirmada**.

## Bitácora del capítulo

- Una acción irreversible se prepara, no se ejecuta sola.
- Una sola fuente de hallazgos evita afirmaciones contradictorias.
- Verificado y tentativo viajan marcados.
- Compartir menos precisión reduce el riesgo; no lo elimina.
- `fullmatch` valida el texto entero.
- Lo que se descarga por indicación ajena necesita límites.
- Los errores de un patrón reaparecen donde el patrón se copia.

### Cuaderno de deudas

20. Un indicativo con barra impide crear el informe, y por tanto el correo. **Reproducida.**
21. Un archivo de contactos dañado se sobrescribe sin aviso. **Reproducida.**

### Ejercicios del aprendiz

1. Escribe la línea que sanearía el nombre completo del informe.
2. ¿Por qué se comprueban **todas** las direcciones de un nombre y no solo la primera?
3. ¿Qué aprovecharía un atacante si las redirecciones no se revisaran?

Primera: aplicar a `base` el mismo filtro que a `seguro`. Segunda: un nombre puede tener varias, y la conexión podría usar cualquiera. Tercera: una página pública respondería «ve a esta dirección de tu red local», y el programa obedecería.

## Epílogo del capítulo

El borrador quedó guardado. Nadie lo había enviado.

—El informe es para un equipo que sabe preguntar —dijo NILO—. Pero la gente quiere **ver** el pase. Una imagen, un video, la melodía.

—Entonces entras en el terreno más seductor —respondió Vantor—. Una tarjeta bonita se cree antes de leerse.

# Capítulo 17: Retratos de un pase

## Escena 1: La tarjeta que convence

Vantor colocó sobre la mesa dos hojas. Una era un volcado de bytes. La otra, una tarjeta con letras doradas y una franja verde.

—¿Cuál te crees más?

—La segunda parece más seria.

—Dicen lo mismo. Una **parece** y la otra **es**. Hoy tu programa aprende a hacer retratos. Un retrato también puede favorecer demasiado.

### Dos módulos

`publish.py` arma **paquetes**: tarjeta, video, audio y texto, ordenados en carpetas. `ficha.py` dibuja una **imagen informativa** del satélite. Ninguno publica nada: dejan archivos listos.

## Escena 2: Dibujar con coordenadas

**Código real** · `radiopases/publish.py`

```python
def _tarjeta(ruta, titulo, sub, kicker, datos, panel,
    pie_t, pie_1, pie_2, ok=True, tags="", ind="",
    grid=""):
    """Tarjeta 1080x1350. panel = ('img', rgb_array) o
    ('traza', marcas, t0, t1). Devuelve la geometria
    del panel."""
    fig = plt.figure(figsize=(10.8, 13.5), dpi=100,
        facecolor=BG)
    T = lambda x, y, s, **k: fig.text(x, y, s,
        color=k.pop("c", FG), **k)
    T(.06, .955, kicker, size=17, c=AC, weight="bold")
    T(.06, .912, titulo,
        size=38 if len(titulo) < 22 else 31,
        weight="bold")
    T(.06, .882, sub, size=14.5, c=MU)
    y = .845
    for k, v in datos:
        T(.06, y, k.upper(), size=11.5, c=MU)
        T(.33, y, v, size=14,
            weight="bold" if k == "Operador" else None)
        y -= .0325
    top = y - .02
    if panel[0] == "img":
        h = .70 * 0.75 * 10.8 / 13.5
        T(.15, top,
            "Imagen decodificada del audio recibido",
            size=11.5)
        ax = fig.add_axes([.15, top - .015 - h, .70, h])
        ax.imshow(panel[1], aspect="auto",
            interpolation="bilinear")
        ax.axis("off")
    else:
        h = .30
        ax = fig.add_axes([.09, top - .03 - h, .84, h])
        ax.set_facecolor("black")
        for a, d in panel[1]:
            ax.axvspan(a, a + max(d, .03), color=AC, lw=0)
        ax.set_xlim(panel[2], panel[3])
        ax.set_ylim(0, 1)
        ax.set_yticks([])
        ax.tick_params(colors=MU)
        [s.set_color(MU) for s in ax.spines.values()]
        ax.set_xlabel("segundos", color=MU)
        ax.set_title("Cada barra es un punto (corta) o "
            "una raya (larga) del morse recibido",
            color=FG, size=11)
    fig.canvas.draw()
    e = ax.get_window_extent()
    geo = {"x0": round(e.x0), "w": round(e.width),
        "y_top": round(13.5 * 100 - e.y1),
        "h": round(e.height)}
    fig.patches.append(FancyBboxPatch((.06, .062), .88,
          .075, boxstyle="round,pad=.008",
          transform=fig.transFigure, fc="#1e293b",
          ec=GR if ok else AM, lw=1.5))
    T(.08, .115, pie_t, size=12.5, c=GR if ok else AM,
        weight="bold")
    T(.08, .09, pie_1, size=11)
    T(.08, .068, pie_2, size=11)
    T(.06, .025, f"{ind} · {grid}", size=13, c=AC,
        weight="bold")
    T(.94, .025, tags, size=10.5, c=MU, ha="right")
    fig.savefig(ruta, facecolor=BG)
    plt.close(fig)
    return geo
```

Matplotlib sirve para gráficas, pero también como mesa de diseño. La figura mide 10,8 × 13,5 pulgadas a 100 puntos por pulgada: **1080 × 1350** píxeles.

### Dos sistemas de coordenadas

En la figura de Matplotlib, las posiciones van de 0 a 1 y la `y` crece **hacia arriba**. En una imagen, se cuentan píxeles y la `y` crece **hacia abajo**. La función devuelve la **geometría** del panel ya traducida, porque el video tendrá que pegar cosas exactamente ahí:

```text
 y_top (pixeles) = alto_total - y_superior_figura
```

La línea `13.5 * 100 - e.y1` es esa traducción.

La tarjeta recibe además un parámetro `ok` que decide si la franja es verde o ámbar. Otra vez el color es una afirmación: aquí lo decide la **clase** de la imagen, no una búsqueda de palabras.

## Escena 3: Un video, fotograma a fotograma

**Código real** · `radiopases/publish.py`

```python
def _video(tarjeta, geo, audio_ruta, salida, dur, fps,
    anim):
    """Compone el video cuadro a cuadro: anim(t)
    devuelve la imagen a pegar en el panel o None."""
    card = Image.open(tarjeta).convert("RGB")
    blank = card.copy()
    blank.paste((0, 0, 0), (geo["x0"], geo["y_top"],
          geo["x0"] + geo["w"], geo["y_top"] + geo["h"]))
    p = subprocess.Popen([C.FFMPEG, "-y", "-loglevel",
          "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
          "-s", "1080x1350", "-r", str(fps), "-i", "-",
          "-i", str(audio_ruta), "-t", str(dur), "-c:v",
          "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
          "-c:a", "aac", "-b:a", "160k", str(salida)],
        stdin=subprocess.PIPE)
    for i in range(int(fps * dur)):
        p.stdin.write(anim(i / fps, card,
              blank).tobytes())
    p.stdin.close(); p.wait()
```

### La tubería

La función arranca FFmpeg como otro proceso y le **escribe** por su entrada los píxeles crudos de cada fotograma. El `-` después de `-i` significa «lee de la entrada estándar». FFmpeg no sabe nada de la tarjeta: solo recibe bytes.

Cada fotograma pesa 1080 × 1350 × 3 = **4 374 000** bytes. A 12 por segundo, un minuto son más de 3 mil millones de bytes. Por eso se generan **uno a uno** y no se guardan.

`anim(t, card, blank)` es una función que se pasa como argumento. Dado un instante, devuelve la imagen. Así un solo codificador sirve para animaciones distintas: es el patrón **estrategia**.

**Código real** · `radiopases/publish.py`

```python
def anim(t, card, blank):
    pr = min(1, max(0, (t - t0) / (t1 - t0)))
    h = int(g["h"] * pr)
    f = blank.copy()
    if h > 0:
        f.paste(card.crop((g["x0"], g["y_top"],
                g["x0"] + g["w"], g["y_top"] + h)),
            (g["x0"], g["y_top"]))
    return f
```

Esta animación **revela** la imagen de arriba abajo entre los segundos 6 y 42.

—¿Cuándo llegó cada línea de esa imagen? —preguntó Vantor.

—El revelado no sigue los tiempos reales de las líneas. Usa un intervalo fijo. Es una **animación**, no una reproducción de la recepción.

### La pregunta que ya conoces

—Mira el final de `_video`. `p.wait()` devuelve el código de salida. ¿Quién lo lee?

Para responder, NILO sustituyó FFmpeg por un impostor que se traga los fotogramas y **fracasa** al final.

**Experimento** · un codificador que fracasa callado

```python
import io, tempfile
from pathlib import Path
from PIL import Image
from radiopases import publish as P


class Impostor:
    def __init__(self, *a, **k):
        self.stdin = io.BytesIO()

    def wait(self):
        return 1  # fallo


P.subprocess.Popen = Impostor
d = Path(tempfile.mkdtemp())
Image.new("RGB", (1080, 1350)).save(d / "t.png")
geo = {"x0": 0, "y_top": 0, "w": 10, "h": 10}
salida = d / "v.mp4"
r = P._video(d / "t.png", geo, "audio.wav", salida,
             1, 2, lambda t, card, blank: card)
print("la funcion devolvio:", r)
print("existe el video?:", salida.exists())
```

Salida:

```text
la funcion devolvio: None
existe el video?: False
```

—No hubo error —dijo NILO—. La función termina como si todo hubiera ido bien. El paquete se anunciaría como listo.

—Sé preciso con el alcance.

—Con un impostor que acepta toda la entrada. Si FFmpeg muriera **al principio**, quizá la escritura en la tubería fallara y el error sí apareciera. Ese caso no lo probé. Lo que está en el código es que el código de salida **no se consulta**.

—La deuda 12, con otro programa.

## Escena 4: Huellas digitales

**Código real** · `radiopases/publish.py`

```python
def _sha(carpeta):
    L = []
    for f in sorted(Path(carpeta).rglob("*")):
        if f.is_file() and f.name != "sha256.txt":
            L.append(f"{hashlib.sha256(f.read_bytes()).
                hexdigest()}"
                f"  {f.relative_to(carpeta).as_posix()}")
    (Path(carpeta) / "05_datos").mkdir(exist_ok=True)
    (Path(carpeta) / "05_datos"
        / "sha256.txt").write_text("\n".join(L),
        encoding="utf-8")
```

**SHA-256** convierte cualquier archivo en una huella de 256 bits. Cambiar un solo bit produce una huella totalmente distinta, y nadie conoce una forma práctica de fabricar dos archivos con la misma.

**Experimento** · una letra cambia toda la huella

```python
import hashlib

a = b"U=1234 R=2 T=21 P=19"
b = b"U=1234 R=2 T=21 P=18"
for x in (a, b):
    print(hashlib.sha256(x).hexdigest()[:40])
ha, hb = (int(hashlib.sha256(x).hexdigest(), 16)
          for x in (a, b))
print("bits distintos:", bin(ha ^ hb).count("1"),
      "de 256")
```

Salida:

```text
aa8e348811a725475d6c53fec78316120e673d52
bd2d3fc39e1ba1bbaf40e18ce0a4ad5d0208b479
bits distintos: 131 de 256
```

—Esto demuestra que no inventé nada —dijo NILO.

—Demuestra **mucho menos**. Demuestra que un archivo no cambió **desde que se calculó la huella**. No dice cuándo se grabó, ni dónde, ni si el contenido era auténtico entonces. Y la lista de huellas viaja en el mismo paquete: quien cambie un archivo puede recalcularla. Sirve como prueba cuando la huella queda registrada **en otra parte**.

## Escena 5: Los cuatro paquetes

### Imagen

**Código real** · `radiopases/publish.py`

```python
def publicar_sstv(cid, n=1, correo_op=""):
    r = _cargar(cid)
    perfil = C.cargar_perfil()
    s = next((q for q in r["sstv"] if q["n"] == n), None)
    if not s:
        raise ValueError(
            "Esa imagen SSTV no existe en la captura.")
    ind, grid = perfil["indicativo"], C.grid_publico(
        perfil)
    loc = dt.datetime.fromisoformat(
        s["utc_ini"]) + dt.timedelta(
        hours=float(perfil["utc_offset_h"]))
    P = (C.PUBLICACIONES
        / f"{loc:%Y-%m-%d}_{r['nombre']}_SSTV_{loc:%H%M}")
    [(P / d).mkdir(parents=True, exist_ok=True)
        for d in ("01_audio", "02_imagenes",
          "03_instagram", "04_reporte_ARISS", "05_datos")]
    img = np.array(Image.open(C.DATOS
          / s["archivos"]["publicar"]).convert("RGB"))
    clase = s["clase"]
    ok = clase != "debil"
    pie = {"casi completa": ("IMAGEN CASI COMPLETA, "
          "RECIBIDA DIRECTAMENTE DEL ESPACIO",
          "Recepción propia: 240 líneas, con algunas "
          "franjas ruidosas."),
        "parcial": ("IMAGEN PARCIAL, RECIBIDA "
          "DIRECTAMENTE DEL ESPACIO", "Recepción propia: "
          "parte de las líneas se perdió en el ruido."),
        "debil": ("RECEPCIÓN DÉBIL, PERO DIRECTA",
          "La señal llegó muy baja; se reconoce la "
          "estructura, no el detalle.")}[clase]
    datos = [("Operador", ind),
        ("Locator",
          f"{grid} · {perfil.get('ciudad', '')}"),
        ("Fecha",
          f"{loc:%d/%m/%Y} (hora local {loc:%H:%M})"),
        ("Hora de la imagen", f"{_fmt_utc(s['utc_ini'])} "
          f"– {_fmt_utc(s['utc_fin'])} UTC"),
        ("Satélite en ese momento", f"elev "
          f"{s['elev_ini']}° → {s['elev_fin']}° · "
          f"{s['dist_fin_km']}–{s['dist_ini_km']} km"),
        ("Frecuencia",
          f"{r['freq_mhz']:.3f} MHz FM · SSTV Robot 36"),
        ("Equipo", f"{r['estacion']['radio']} + "
          f"{r['estacion']['antena']}"[:58])]
    tarj = P / "02_imagenes" / "tarjeta_1080x1350.png"
    geo = _tarjeta(tarj, r["nombre"], f"NORAD "
        f"{r['norad']} · recepción SSTV desde "
        f"{perfil.get('ciudad', '')}",
        "RECEPCIÓN SSTV · ROBOT 36", datos, ("img", img),
        pie[0], pie[1],
        "Decodificado con software propio (RadioPases).",
        ok, f"#SSTV #hamradio "
        f"#"
        f"{r['nombre'].replace('-', '').replace(' ', '')}"
        f" #radioaficion", ind, grid)
    for k, f in s["archivos"].items():
        if k in ("original_640", "color", "gris",
            "mejorada_640"):
            (P / "02_imagenes"
                / Path(f).name).write_bytes(
                (C.DATOS / f).read_bytes())
    clip = C.DATOS / s["audio_mejorado"]
    (P / "01_audio" / clip.name).write_bytes(
        clip.read_bytes())
    audio.a_flac(C.DATOS / r["audio"],
        P / "01_audio" / (Path(r["audio"]).stem
          + ".flac"))
    dur = s["t_fin"] - s["t_inicio"] + 12
    t0 = 6.0
    t1 = t0 + 36.0
    g = geo

    def anim(t, card, blank):
        pr = min(1, max(0, (t - t0) / (t1 - t0)))
        h = int(g["h"] * pr)
        f = blank.copy()
        if h > 0:
            f.paste(card.crop((g["x0"], g["y_top"],
                    g["x0"] + g["w"], g["y_top"] + h)),
                (g["x0"], g["y_top"]))
        return f
    _video(tarj, geo, clip,
        P / "03_instagram" / f"{ind}_{r['nombre']}_SSTV_i"
        f"nstagram_1080x1350.mp4", dur, 12, anim)
    frase = {"casi completa": "una imagen casi completa",
        "parcial": "una imagen parcial",
        "debil": "una señal SSTV débil, con una imagen "
        "muy ruidosa"}[clase]
    lineas_nota = {"casi completa": "Algunas franjas "
        "quedaron con ruido (arreglé el color con un "
        "filtro, sin cambiar el dibujo).",
        "parcial": "Se perdieron líneas por el ruido; lo "
        "mostrado es lo que llegó.",
        "debil": "La estación estaba baja: se reconoce "
        "el marco y los logos, pero el detalle se "
        "perdió en el ruido."}[clase]
    texto = f"""🛰️ ¡Recibí {frase} de {r['nombre']}!

El {loc:%d/%m/%Y} a las {loc:%H:%M} (hora \
local, {_fmt_utc(s['utc_ini'])} UTC) capté \
desde {perfil.get('ciudad', grid)} la transmisión \
SSTV (modo Robot 36) con {r['estacion']['radio']} \
y {r['estacion']['antena']}. 📡

El satélite estaba a \
{s['elev_ini']}°–{s['elev_fin']}° de elevación, a \
unos {s['dist_fin_km']}–{s['dist_ini_km']} \
km. {lineas_nota}

🔊 Sube el volumen: ese chirrido es la imagen \
viajando desde el espacio.

📻 {r['freq_mhz']:.3f} MHz FM · decodificado con \
software propio en Python

73 de {ind} · {grid}

#SSTV #hamradio #amateurradio #radioaficion \
#satelites #espacio #{ind} \
#{r['nombre'].replace('-', '').replace(' ', '')}"""
    (P / "03_instagram" /
        "texto_publicacion_instagram.txt").write_text(
        texto, encoding="utf-8")
    if r["norad"] == 25544:
        _ariss(P, r, s, perfil, loc)
        (P / "04_reporte_ARISS"
            / "HJ_imagen_limpia_640x480.png".replace("HJ",
              ind)).write_bytes(
            (C.DATOS / s["archivos"]["original_640"]).
            read_bytes())
    _comunidad(P, r, s, perfil, loc, correo_op)
    (P / "05_datos" / "informe.json").write_text(
        json.dumps({"captura": cid, "imagen": s,
            "estacion": r["estacion"], "pase": r["paso"]},
          indent=1, ensure_ascii=False, default=str),
        encoding="utf-8")
    _sha(P)
    return str(P.relative_to(C.DATOS)).replace("\\", "/")
```

Es una función larga y lineal: validar, preparar carpetas, dibujar, animar, escribir textos, guardar datos y sellar. La comprensión de lista que crea carpetas se usa solo por su **efecto**; un `for` normal diría mejor la intención.

**Código real** · `radiopases/publish.py`

```python
def _ariss(P, r, s, perfil, loc):
    ind = perfil["indicativo"]
    f = f"{ind}_imagen_limpia_640x480.png"
    t = f"""REPORTE A ARISS · GALERIA SSTV
Formulario: https://ariss-usa.org/ARISS_SSTV/submit.ph\
p   (ARISS no recibe estos reportes por correo)
Galeria: https://ariss-usa.org/ARISS_SSTV/    \
Eventos: https://www.ariss.org/upcoming-sstv-events.ht\
ml

REGLAS: gif/jpg/png, max 800 kB y 800x800 px. Imagen \
LIMPIA (sin textos ni montajes). Sube: \
04_reporte_ARISS/{f}
{"AVISO: esta imagen es DEBIL; ARISS prefiere imagenes "
    "legibles. Considera subir otra mejor."
        if s["clase"] == "debil" else ""}
CAMPOS
  Name ................ \
{perfil.get('nombre') or '[TU NOMBRE]'}
  Callsign ............ {ind}
  Email ............... \
{perfil.get('correo') or '[TU CORREO]'}
  General location .... (tu continente)      Grid \
square ... {C.grid_publico(perfil)}
  Campaign ............ la del evento activo \
(confirmala en la pagina del formulario)
  Date captured ....... {loc:%Y/%m/%d} \
(UTC: \
{dt.datetime.fromisoformat(s['utc_ini']):%Y/%m/%d})   \
 UTC time ... {_fmt_utc(s['utc_ini'])[:5]}

COMENTARIO (ingles)
  {s['clase'].capitalize()} image \
({s['lineas_ok']}/240 clean lines), Robot 36, \
received \
{_fmt_utc(s['utc_ini'])}-{_fmt_utc(s['utc_fin'])} UTC \
with the ISS at
  {s['elev_ini']}-{s['elev_fin']} deg elevation, \
range {s['dist_fin_km']}-{s['dist_ini_km']} km. \
Station: \
{r['estacion']['radio']}, {r['estacion']['antena']},
  cable {perfil.get('cable_m') or '[X]'} m, \
preamp: {perfil.get('preamplificador', 'no')}. Audio \
recorded on a phone and decoded afterwards with my \
own software.
  Locator \
{C.grid_publico(perfil)}, {perfil.get('ciudad', '')}, \
{perfil.get('altitud_m', '')} m ASL.
"""
    (P / "04_reporte_ARISS"
        / "formulario_ARISS.txt").write_text(t,
        encoding="utf-8")


def _comunidad(P, r, s, perfil, loc, correo_op):
    t = f"""# Reporte de recepcion · {r['nombre']} \
(NORAD {r['norad']})
Operador {perfil['indicativo']} \
· {C.grid_publico(perfil)} \
· {perfil.get('ciudad', '')}

- Hora: {s['utc_ini'][:19]}Z a {s['utc_fin'][:19]}Z \
· elevacion {s['elev_ini']}-{s['elev_fin']} deg \
· {r['freq_mhz']:.3f} MHz FM
- Modo: SSTV Robot 36 · {s['lineas_ok']}/240 lineas \
claras ({s['clase']})
- Equipo: {r['estacion']['radio']} \
· {r['estacion']['antena']} · cable \
{perfil.get('cable_m') or '?'} m
- Audio original (FLAC) y sumas SHA-256 incluidos \
para que cualquiera pueda verificar la recepcion.

Donde compartirlo: ARISS SSTV gallery (si es la ISS) \
· https://db.satnogs.org (comunidad SatNOGS) · \
https://www.amsat.org/status (reporte de actividad \
de satelites).

---
Reception report: {r['nombre']} (NORAD \
{r['norad']}), \
{s['utc_ini'][:19]}Z-{s['utc_fin'][:19]}Z, elevation \
{s['elev_ini']}-{s['elev_fin']} deg, \
{r['freq_mhz']:.3f} MHz FM,
SSTV Robot 36, {s['lineas_ok']}/240 clean lines. \
Station {perfil['indicativo']} \
({C.grid_publico(perfil)}), \
{r['estacion']['radio']}, {r['estacion']['antena']}.
Audio (FLAC) and SHA-256 sums attached.
"""
    (P / "05_datos" / "reporte_comunidad.md").write_text(
        t, encoding="utf-8")
```

Cada destino tiene su propio texto. El de la agencia que reúne imágenes de la estación espacial pide una imagen **limpia**, sin adornos, y un formulario. El informe para la comunidad va en dos idiomas.

—Lee ese formulario con los ojos del capítulo 16.

—Lleva nombre, correo, altitud, elevación y distancia. Es más de lo que el informe revela. El formulario lo exige en parte, pero la persona debe saberlo antes de enviarlo.

### Morse fijo, melodía y deriva

**Código real** · `radiopases/publish.py`

```python
def publicar_cw(cid, correo_op=""):
    r = _cargar(cid)
    perfil = C.cargar_perfil()
    a = r["cw"]["analisis"]
    if not a:
        raise ValueError("Primero analiza el CW "
            "indicando la frecuencia del tono (boton "
            "'Analizar CW').")
    ind, grid = perfil["indicativo"], C.grid_publico(
        perfil)
    loc = dt.datetime.fromisoformat(r["inicio_local"])
    P = (C.PUBLICACIONES
        / f"{loc:%Y-%m-%d}_{r['nombre']}_CW_{loc:%H%M}")
    [(P / d).mkdir(parents=True, exist_ok=True)
        for d in ("01_audio", "02_imagenes",
          "03_instagram", "05_datos")]
    ms = a["lista_marcas"]
    w0 = max(0, ms[0][0] - 2)
    w1 = min(r["niveles"]["duracion_s"],
        max(ms[-1][0] + ms[-1][1] + 2, w0 + 20), w0 + 60)
    ms_v = [(t, d) for t, d in ms if w0 <= t <= w1]
    datos = [("Operador", ind),
        ("Locator",
          f"{grid} · {perfil.get('ciudad', '')}"),
        ("Fecha",
          f"{loc:%d/%m/%Y} (hora local {loc:%H:%M})"),
        ("Baliza",
          f"CW (morse) · {r['freq_mhz']:.3f} MHz"),
        ("Tono recibido",
          f"{a['freq']:.0f} Hz · ≈{a['wpm']} ppm"),
        ("Equipo", f"{r['estacion']['radio']} + "
          f"{r['estacion']['antena']}"[:58])]
    tarj = P / "02_imagenes" / "tarjeta_CW_1080x1350.png"
    geo = _tarjeta(tarj, r["nombre"], f"NORAD "
        f"{r['norad']} · baliza CW recibida desde "
        f"{perfil.get('ciudad', '')}",
        "BALIZA CW · MORSE DESDE EL ESPACIO", datos,
        ("traza", [(t - w0, d) for t, d in ms_v], 0,
          w1 - w0), "CAPTURA PROPIA · AUDIO FILTRADO",
        "Audio con filtro estrecho y compuerta de "
        "ruido; no se añadió ninguna señal.",
        "Lectura del mensaje: no confirmada.", True,
        f"#CW #morse #hamradio "
        f"#{r['nombre'].replace('-', '')}", ind, grid)
    clip = (P / "01_audio"
        / f"{ind}_{r['nombre']}_CW_limpio.wav")
    audio.exportar_filtrado(C.DATOS
        / r["archivos"]["cw_limpio"], clip, hp=300,
        lp=3500, ss=w0, dur=w1 - w0)
    audio.a_flac(C.DATOS / r["audio"],
        P / "01_audio" / (Path(r["audio"]).stem
          + ".flac"))
    g = geo
    dur = w1 - w0

    def anim(t, card, blank):
        f = card.copy()
        x = int(g["x0"] + g["w"] * min(t / dur, 1))
        f.paste((255, 255, 255), (x, g["y_top"], x + 3,
              g["y_top"] + g["h"]))
        return f
    _video(tarj, geo, clip,
        P / "03_instagram" / f"{ind}_{r['nombre']}_CW_ins"
        f"tagram_1080x1350.mp4", dur, 12, anim)
    texto = f"""🛰️ Morse desde el espacio: la baliza \
CW de {r['nombre']}

El {loc:%d/%m/%Y} a las {loc:%H:%M} (hora local) \
capté desde {perfil.get('ciudad', grid)} una señal \
en telegrafía (CW) de {r['nombre']} \
con {r['estacion']['radio']} \
y {r['estacion']['antena']}. 📡

🔊 Sube el volumen: es un tono de {a['freq']:.0f} Hz \
en puntos y rayas (~{a['wpm']} palabras por minuto). \
Lo filtré con un filtro estrecho y una compuerta de \
ruido para oírlo mejor, sin añadir nada. Cada barra \
del gráfico es una marca real del morse.

La señal es débil y con desvanecimientos: aún no he \
leído el mensaje completo.

📻 {r['freq_mhz']:.3f} MHz · análisis con software \
propio en Python

73 de {ind} · {grid}

#CW #morse #telegrafia #hamradio #amateurradio \
#radioaficion #satelites #espacio #{ind} \
#{r['nombre'].replace('-', '')}"""
    (P / "03_instagram" /
        "texto_publicacion_instagram.txt").write_text(
        texto + "\n\nANTES DE PUBLICAR: confirma que el "
        "tono es del satelite (hora del pase y "
        "frecuencia).\n", encoding="utf-8")
    cor = correo_op or "[CORREO DEL OPERADOR]"
    (P / "05_datos"
        / "correo_al_operador.txt").write_text(f"""P\
ara: {cor}
Asunto: Reception report / Reporte de recepcion \
· {r['nombre']} · {ind}

Hello,

I am {perfil.get('nombre') or '[YOUR NAME]'} ({ind}, \
grid {grid}, {perfil.get('ciudad', '')}). I received \
what appears to be the CW beacon of {r['nombre']} \
(NORAD {r['norad']}) on {loc:%Y-%m-%d} \
at {r['inicio_utc'][11:16]} UTC
(recording start), tone {a['freq']:.0f} Hz, \
~{a['wpm']} wpm, {r['freq_mhz']:.3f} MHz. \
Station: \
{r['estacion']['radio']}, {r['estacion']['antena']}. \
Elevation during recording up to {r['elev_max']} deg.
The signal is weak; I could not read the full \
message. Audio (FLAC) and SHA-256 sums attached. \
Could you confirm the beacon schedule/message?
73, {ind}

Hola, soy {perfil.get('nombre') or '[TU NOMBRE]'} \
({ind}, {grid}). Recibi lo que parece la baliza CW \
de {r['nombre']} el {loc:%d/%m/%Y}. Adjunto el \
audio. Gracias.
""", encoding="utf-8")
    _sha(P)
    return str(P.relative_to(C.DATOS)).replace("\\", "/")
```

**Código real** · `radiopases/publish.py`

```python
def publicar_melodia(cid, n=1, correo_op=""):
    """Tarjeta + video (espectrograma con cursor) +
    texto para una melodia de baliza."""
    import wave
    from PIL import ImageDraw, ImageFont
    from scipy.signal import stft
    from matplotlib import cm
    from . import melodia as M
    r = _cargar(cid)
    perfil = C.cargar_perfil()
    m = next((q for q in r.get("melodias",
            []) if q["n"] == n), None)
    if not m:
        raise ValueError("Melodia no encontrada")
    ind, grid = perfil["indicativo"], C.grid_publico(
        perfil)
    loc = dt.datetime.fromisoformat(r["inicio_local"])
    lm = loc + dt.timedelta(seconds=m["t0"])
    P = (C.PUBLICACIONES / f"{loc:%Y-%m-%d}_{r['nombre']}"
        f"_melodia_{lm:%H%M}")
    [(P / d).mkdir(parents=True, exist_ok=True)
        for d in ("01_audio", "02_imagenes",
          "03_instagram")]
    src = C.DATOS / m["archivos"]["limpia_wav"]
    with wave.open(str(src)) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()),
            np.int16).astype(float)
    dur = len(x) / sr
    f, t, Z = stft(x, sr, nperseg=M.NPERSEG,
        noverlap=M.NPERSEG - 512)
    k = f < 2000
    D = 20 * np.log10(np.abs(Z[k]) + 1e-6)
    D = np.clip((D - np.percentile(D,
            20)) / (np.percentile(D,
            99.8) - np.percentile(D, 20)), 0, 1)[::-1]
    W, H = 1080, 1350
    x0, x1, y0, y1 = 60, 1020, 340, 1000
    spec = Image.fromarray((cm.magma(D)[:, :, :3]
          * 255).astype(np.uint8)).resize((x1 - x0,
          y1 - y0))

    def fnt(s):
        for nme in ("arial.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "DejaVuSans.ttf"):
            try: return ImageFont.truetype(nme, s)
            except Exception: pass
        return ImageFont.load_default()
    base = Image.new("RGB", (W, H), (14, 12, 18))
    d = ImageDraw.Draw(base)
    d.text((60, 70), r["nombre"].upper(), font=fnt(76),
        fill=(255, 214, 120))
    del_iq = m.get("origen") == "iq"
    d.text((60, 170), "Melodía de baliza recibida con SDR"
        if del_iq
        else
        "Melodía de baliza recibida con radio de mano",
        font=fnt(36), fill=(235, 235, 235))
    d.text((60, 225), f"{r['freq_mhz']:.3f} MHz FM · "
        f"{lm:%d-%m-%Y %H:%M} hora local · elevación "
        f"{m['elev']}°", font=fnt(30),
        fill=(180, 180, 190))
    base.paste(spec, (x0, y0))
    d.rectangle((x0, y0, x1, y1), outline=(255, 214, 120),
        width=2)
    for hz in (500, 1000, 1500):
        yy = y1 - int(hz / 2000 * (y1 - y0))
        d.text((x0 + 6, yy - 30), f"{hz} Hz",
            font=fnt(24), fill=(255, 255, 255))
    d.text((60, 1030), f"Audio: filtro "
        f"280–"
        f"{min(2200, max(h for *_, h in m['notas']) *
            1.25 + 50):.0f}"
        f" Hz + resta de ruido. Sin notas sintetizadas.",
        font=fnt(28), fill=(210, 210, 215))
    d.text((60, 1080),
        f"{ind} · {grid} · {perfil.get('ciudad', '')}",
        font=fnt(40), fill=(255, 214, 120))
    d.text((60, 1140), f"{r['estacion']['radio']} · "
        f"{r['estacion']['antena']}"[:70], font=fnt(28),
        fill=(180, 180, 190))
    tarj = (P / "02_imagenes"
        / "tarjeta_melodia_1080x1350.png")
    base.save(tarj)
    fps = 25
    salida = (P / "03_instagram" / f"{ind}_{r['nombre']}_"
        f"melodia_instagram_1080x1350.mp4")
    pr = subprocess.Popen([C.FFMPEG, "-y", "-loglevel",
          "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
          "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
          "-i", str(src), "-c:v", "libx264", "-pix_fmt",
          "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a",
          "192k", "-shortest", "-movflags", "+faststart",
          str(salida)], stdin=subprocess.PIPE)
    for i in range(int(dur * fps)):
        fr = base.copy()
        dd = ImageDraw.Draw(fr)
        cx = x0 + int(i / (dur * fps) * (x1 - x0))
        dd.line((cx, y0, cx, y1), fill=(120, 255, 160),
            width=3)
        pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait()
    import shutil
    shutil.copy2(C.DATOS / m["archivos"]["limpia_mp3"],
        P / "01_audio" /
        f"{ind}_{r['nombre']}_melodia_limpia.mp3")
    shutil.copy2(C.DATOS / m["archivos"]["filtrada_wav"],
        P / "01_audio" /
        f"{ind}_{r['nombre']}_melodia_filtrada.wav")
    texto = f"""🛰️🎶 {r['nombre']} suena \
en {'mi receptor SDR' if del_iq else 'mi radio de mano'}

El {lm:%d de %m de %Y} a las {lm:%H:%M} (hora \
de {perfil.get('ciudad', grid)}), el \
satélite {r['nombre']} me envió su melodía de baliza \
en {r['freq_mhz']:.3f} MHz FM, con el pase a \
unos {m['elev']}° de elevación.

Entre el ruido se distinguen {m['n_notas']} notas \
durante ~{m['t1'] - m['t0']:.0f} segundos. En el \
video ves el espectrograma y escuchas el audio con \
filtro y resta de ruido; no hay ninguna nota \
sintetizada.

📻 {r['estacion']['radio']}
📡 {r['estacion']['antena']}
📍 {perfil.get('ciudad', '')} · {grid} · {ind}

{'Se recuperó demodulando la grabación IQ.' if del_iq
    else 'Recibir un satélite con un equipo de mano es '
        'posible. ¡Anímate!'}

#radioaficion #hamradio #satelites #amsat #SatNOGS \
#{r['nombre'].replace('-', '')} #{ind} #CubeSat \
#espacio #radioaficionados #satellite"""
    (P / "03_instagram" /
        "texto_publicacion_instagram.txt").write_text(
        texto + "\n\nANTES DE PUBLICAR: confirma la hora "
        "del pase y que reconoces la melodía.\n",
        encoding="utf-8")
    _sha(P)
    return str(P.relative_to(C.DATOS)).replace("\\", "/")
```

**Código real** · `radiopases/publish.py`

```python
def publicar_cw_deriva(cid, n=1, correo_op=""):
    """Tarjeta + video (espectrograma original con la
    rampa del tono y cursor; audio a tono fijo) +
    texto para una baliza CW con deriva."""
    import shutil, wave
    from PIL import ImageDraw, ImageFont
    from scipy.signal import stft
    from scipy.io import wavfile
    from matplotlib import cm
    r = _cargar(cid)
    perfil = C.cargar_perfil()
    g = next((q for q in r.get("cw_deriva",
            []) if q["n"] == n), None)
    if not g:
        raise ValueError(
            "Baliza CW con deriva no encontrada")
    ind, grid = perfil["indicativo"], C.grid_publico(
        perfil)
    loc = dt.datetime.fromisoformat(r["inicio_local"])
    lm = loc + dt.timedelta(seconds=g["t0"])
    P = (C.PUBLICACIONES / f"{loc:%Y-%m-%d}_{r['nombre']}"
        f"_CW_deriva_{lm:%H%M}")
    [(P / d).mkdir(parents=True, exist_ok=True)
        for d in ("01_audio", "02_imagenes",
          "03_instagram")]
    src = C.DATOS / g["archivos"]["tono_fijo_wav"]
    with wave.open(str(src)) as w:
        dur = w.getnframes() / w.getframerate()
    a0 = max(0.0, g["t0"] - 2)
    import warnings; warnings.simplefilter("ignore")
    sr, xo = wavfile.read(str(C.DATOS / r["audio"]))
    xo = xo.astype(float)
    xo = xo[:, 0] if xo.ndim > 1 else xo
    xo = xo[int(a0 * sr):int((a0 + dur) * sr)]
    f, t, Z = stft(xo, sr, nperseg=2048,
        noverlap=2048 - 512)
    k = (f >= 300) & (f <= 2000)
    D = 20 * np.log10(np.abs(Z[k]) + 1e-6)
    D = np.clip((D - np.percentile(D,
            40)) / (np.percentile(D,
            99.9) - np.percentile(D, 40)), 0, 1)[::-1]
    W, H = 1080, 1350
    x0, x1, y0, y1 = 60, 1020, 340, 1000
    spec = Image.fromarray((cm.magma(D)[:, :, :3]
          * 255).astype(np.uint8)).resize((x1 - x0,
          y1 - y0))

    def fnt(s):
        for nme in ("arial.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "DejaVuSans.ttf"):
            try: return ImageFont.truetype(nme, s)
            except Exception: pass
        return ImageFont.load_default()
    base = Image.new("RGB", (W, H), (14, 12, 18))
    d = ImageDraw.Draw(base)
    d.text((60, 70), r["nombre"].upper(), font=fnt(76),
        fill=(255, 214, 120))
    d.text((60, 170),
        "Baliza CW (morse) recibida con radio de mano",
        font=fnt(36), fill=(235, 235, 235))
    d.text((60, 225), f"{r['freq_mhz']:.3f} MHz · "
        f"{lm:%d-%m-%Y %H:%M} hora local · elevación "
        f"{g['elev']}°", font=fnt(30),
        fill=(180, 180, 190))
    d.text((60, 275), "El tono se desplaza por el "
        "Doppler; el audio del video está bajado a "
        "tono fijo", font=fnt(24), fill=(180, 180, 190))
    base.paste(spec, (x0, y0))
    d.rectangle((x0, y0, x1, y1), outline=(255, 214, 120),
        width=2)
    for hz in (500, 1000, 1500):
        yy = y1 - int((hz - 300) / 1700 * (y1 - y0))
        d.text((x0 + 6, yy - 30), f"{hz} Hz",
            font=fnt(24), fill=(255, 255, 255))
    d.text((60, 1030), "Audio: solo se desplaza la "
        "frecuencia del tono y se filtra. Nada "
        "sintetizado.", font=fnt(26),
        fill=(210, 210, 215))
    d.text((60, 1080),
        f"{ind} · {grid} · {perfil.get('ciudad', '')}",
        font=fnt(40), fill=(255, 214, 120))
    d.text((60, 1140), f"{r['estacion']['radio']} · "
        f"{r['estacion']['antena']}"[:70], font=fnt(28),
        fill=(180, 180, 190))
    tarj = (P / "02_imagenes"
        / "tarjeta_CW_deriva_1080x1350.png")
    base.save(tarj)
    fps = 25
    salida = (P / "03_instagram" / f"{ind}_{r['nombre']}_"
        f"CW_deriva_instagram_1080x1350.mp4")
    pr = subprocess.Popen([C.FFMPEG, "-y", "-loglevel",
          "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
          "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
          "-i", str(src), "-c:v", "libx264", "-pix_fmt",
          "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a",
          "192k", "-shortest", "-movflags", "+faststart",
          str(salida)], stdin=subprocess.PIPE)
    for i in range(int(dur * fps)):
        fr = base.copy()
        dd = ImageDraw.Draw(fr)
        cx = x0 + int(i / (dur * fps) * (x1 - x0))
        dd.line((cx, y0, cx, y1), fill=(120, 255, 160),
            width=3)
        pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait()
    shutil.copy2(C.DATOS / g["archivos"]["tono_fijo_mp3"],
        P / "01_audio" /
        f"{ind}_{r['nombre']}_CW_tono_fijo.mp3")
    shutil.copy2(src, P / "01_audio"
        / f"{ind}_{r['nombre']}_CW_tono_fijo.wav")
    lect = g["texto"]; tiene = "OK0KST" in lect
    texto = f"""🛰️ Morse desde el espacio: la baliza \
CW de {r['nombre']}

El {lm:%d/%m/%Y} a las {lm:%H:%M} (hora \
de {perfil.get('ciudad', grid)}) capté la baliza en \
telegrafía (CW) de {r['nombre']} \
en {r['freq_mhz']:.3f} MHz \
con {r['estacion']['radio']} \
y {r['estacion']['antena']}, con el pase a \
unos {g['elev']}° de elevación. 📡

🔊 Sube el volumen: puntos y rayas a ~{g['wpm']} \
palabras por minuto. Por el efecto Doppler el tono \
se va desplazando por el audio; para oírlo mejor lo \
bajé a una frecuencia fija (solo cambio de \
frecuencia y filtro, nada añadido). En el \
espectrograma se ve la rampa del tono.

{'Se lee el indicativo OK0KST (el de KOSTKA) en el '
    'mensaje. ' if tiene else ''}\
Lectura automática (tentativa, con errores): {lect}

📻 {r['freq_mhz']:.3f} MHz · análisis con software \
propio en Python

73 de {ind} · {grid}

#CW #morse #telegrafia #hamradio #amateurradio \
#radioaficion #satelites #cubesat #espacio #{ind} \
#{r['nombre'].replace('-', '')}"""
    (P / "03_instagram" /
        "texto_publicacion_instagram.txt").write_text(
        texto + "\n\nANTES DE PUBLICAR: la lectura es "
        "automatica y tentativa; verificala de oido.\n",
        encoding="utf-8")
    _sha(P)
    return str(P.relative_to(C.DATOS)).replace("\\", "/")
```

### Frases hechas

—Compara los textos con lo que cada captura puede demostrar.

NILO hizo la lista:

- El texto del morse fijo afirma **siempre** que la señal es débil y que el mensaje no se leyó.
- La tarjeta de morse con deriva dice **siempre** «recibida con radio de mano».
- Si la lectura contiene un indicativo concreto, escrito en el código, el texto lo anuncia.

Son frases fijas que pueden no corresponder a tu captura. La documentación del proyecto lo advierte y pide revisarlas. Los archivos de texto terminan además con un recordatorio: «ANTES DE PUBLICAR…».

—Y hay un detalle más pequeño en la melodía. Fíjate en el formato de la fecha.

**Experimento** · la fecha de la melodia

```python
import datetime as dt

lm = dt.datetime(2026, 1, 15, 8, 30)
print(f"El {lm:%d de %m de %Y} a las {lm:%H:%M}")
```

Salida:

```text
El 15 de 01 de 2026 a las 08:30
```

—`%m` es el **número** del mes. La frase se lee «15 de 01 de 2026». Quien la escribió esperaba el nombre.

—`%B` da el nombre, pero depende de la configuración regional. ¿Qué harías?

—Una tupla propia con los doce nombres. Es corta y no depende del sistema.

## Escena 6: Un solo video para todo el pase

**Código real** · `radiopases/publish.py`

```python
def _escenas_pase(r):
    """Escenas del video unico: cada dato hallado en el
    audio (SSTV, melodias, CW fijo, CW con deriva)
    aporta una escena de <=18 s."""
    import wave
    from scipy.signal import butter, sosfiltfilt
    FS = 48000; MAX = 18.0

    def wavf(rel):
        with wave.open(str(C.DATOS / rel)) as w:
            y = np.frombuffer(
                w.readframes(w.getnframes()),
                "<i2").astype(float) / 32768
        return y

    def norm(y):
        return np.clip(y / (np.percentile(np.abs(y),
                99.7) + 1e-12) * 0.85, -0.95, 0.95)
    cache = {}

    def original(a, b):
        if "x" not in cache:
            cache["x"] = audio.leer(C.DATOS / r["audio"])
        y = cache["x"][int(max(a, 0) * FS):int(b * FS)]
        return norm(sosfiltfilt(butter(4, [150, 3500],
                "band", fs=FS, output="sos"), y))
    E = []
    for s in sorted(r.get("sstv", []),
        key=lambda q: -q["pct"])[:1]:
        y = wavf(s["audio_mejorado"])[:int(MAX * FS)]
        E.append({"t": f"Imagen SSTV recibida "
              f"({s['lineas_ok']}/240 líneas)",
              "m": "El chirrido del audio es la imagen "
              "viajando desde el espacio.", "y": norm(y),
              "img": C.DATOS / s["archivos"]["publicar"],
              "bars": False, "cap": f"{s['clase'].
                  capitalize()}"
              f" · elevación "
              f"{s['elev_ini']}°–{s['elev_fin']}°",
              "tag": "SSTV"})
    for m in r.get("melodias", [])[:2]:
        y = wavf(m["archivos"]["limpia_wav"])[:int(MAX
              * FS)]
        E.append({"t": f"Melodía de baliza #{m['n']} "
              f"({m['n_notas']} notas)",
              "m": "Audio limpio: solo filtro, resta de "
              "ruido y nivel.", "y": norm(y),
              "esp": norm(y), "fmax": 4000, "bars": False,
              "cap": f"{m['n_notas']} notas · "
              f"{m['alturas']} alturas distintas",
              "tag": "melodía"})
    an = (r.get("cw") or {}).get("analisis")
    if an and r.get("archivos", {}).get("cw_limpio"):
        y = wavf(r["archivos"]["cw_limpio"])[:int(MAX
              * FS)]
        E.append({"t": f"Baliza CW a {an['freq']:.0f} Hz",
              "m": "Filtro estrecho + compuerta de "
              "ruido; nada sintetizado.", "y": norm(y),
              "esp": norm(y), "fmax": 3200, "bars": True,
              "cap": "Lectura automática TENTATIVA: "
              + (an.get("texto") or "—")[:44],
              "tag": "CW"})
    for m in [m for m in (r.get("kostka") or {}).get("cw",
          []) if m.get("audio")][:2]:
        y = wavf(m["audio"])[:int(30 * FS)]
        v = m["campos"]
        letras = " ".join(f"{l}{v[c]}" for c,
            l in (("uptime_min", "U"), ("reinicios", "R"),
              ("temp_mcu_c", "T"), ("temp_pa_c", "P"))
            if c in v)
        E.append({"t": "Baliza CW de KOSTKA (OK0KST)",
              "m":
              "Solo filtro y nivel; nada sintetizado.",
              "y": norm(y), "esp": norm(y), "fmax": 3200,
              "bars": True,
              "cap": "Lectura con ayuda del formato: "
              + letras, "tag": "CW"})
    cd = sorted(r.get("cw_deriva", []),
        key=lambda g: -g.get("contraste_db", 0))[:3]
    for i, g in enumerate(cd):
        a0 = max(0.0, g["t0"] - 2)
        yf = wavf(g["archivos"]["tono_fijo_wav"])[:int(MAX
              * FS)]
        b0 = a0 + len(yf) / FS
        yo = original(a0, b0)
        if i == 0:
            E.append({"t": "CW: así llegó, con el tono "
                  "desplazándose por el Doppler",
                  "m": "Audio original del pase (sin "
                  "procesar el tono).", "y": yo,
                  "esp": yo, "fmax": 3200, "bars": False,
                  "cap": f"Tono de {g['f_ini']} a "
                  f"{g['f_fin']} Hz · ~{g['wpm']} ppm",
                  "tag": "CW"})
        E.append(
            {
              "t":
              f"CW bajado a tono fijo · tramo {g['n']}",
              "m": "Solo se desplaza la frecuencia del "
              "tono y se filtra.", "y": norm(yf),
              "esp": yo[:len(yf)], "fmax": 3200,
              "bars": True,
              "cap": "Lectura automática TENTATIVA: "
              + (g.get("texto") or "—")[:44],
              "tag": "CW"})
    tot = 0.0; out = []
    for e in E:
        d = len(e["y"]) / FS
        if tot + d > 88 and out: break
        out.append(e); tot += d + 0.5
    return out
```

### Elegir con presupuesto

Cada hallazgo se convierte en una **escena**, un diccionario con las mismas claves: título, explicación, audio y qué dibujar. Al tener todas la misma forma, el codificador no necesita saber de qué tipo es cada una.

Hay un **presupuesto** doble: cuántas escenas de cada clase y un total de unos 88 segundos. Se añaden en orden de interés hasta que no cabe la siguiente. Es un algoritmo **voraz**: toma en orden y no reconsidera.

El diccionario `cache` dentro de `original` evita leer la grabación varias veces. La función `norm` ajusta el volumen usando el percentil 99,7 en lugar del máximo, para que un chasquido aislado no apague todo lo demás.

No hay escenas de telemetría. Una captura que solo tenga tramas de un satélite de datos no produce video.

**Código real** · `radiopases/publish.py`

```python
def publicar_pase(cid, n=1, correo_op=""):
    """UN SOLO video para Instagram con todo lo hallado
    en el audio + imagen informativa del satelite
    (con foto) + texto."""
    import shutil
    from PIL import ImageDraw, ImageFont
    from scipy.signal import stft, hilbert
    from matplotlib import cm
    from . import ficha, cw as cwm
    r = _cargar(cid)
    perfil = C.cargar_perfil()
    E = _escenas_pase(r)
    if not E:
        raise ValueError("No hay datos publicables en "
            "esta captura (SSTV, melodía o CW).")
    ind, grid = perfil["indicativo"], C.grid_publico(
        perfil)
    loc = dt.datetime.fromisoformat(r["inicio_local"])
    P = (C.PUBLICACIONES
        / f"{loc:%Y-%m-%d}_{r['nombre']}_pase_{loc:%H%M}")
    [(P / d).mkdir(parents=True, exist_ok=True)
        for d in ("01_audio", "02_imagenes",
          "03_instagram", "05_datos")]
    FS = 48000
    W, H = 1080, 1350
    X0, X1, Y0, Y1 = 60, 1020, 380, 800
    B0, B1 = 840, 1010

    def fnt(s, b=False):
        for nme in (("arialbd.ttf" if b else "arial.ttf"),
            "C:/Windows/Fonts/arial.ttf",
            "DejaVuSans.ttf"):
            try: return ImageFont.truetype(nme, s)
            except Exception: pass
        return ImageFont.load_default()

    def espec(y, fmax):
        f, t, Z = stft(y, FS, nperseg=2048,
            noverlap=2048 - 512)
        k = f <= fmax
        D = 20 * np.log10(np.abs(Z[k]) + 1e-6)
        D = np.clip((D - np.percentile(D,
                40)) / (np.percentile(D,
                99.8) - np.percentile(D, 40) + 1e-9), 0,
            1)[::-1]
        return Image.fromarray((cm.magma(D)[:, :, :3]
              * 255).astype(np.uint8)).resize((X1 - X0,
              Y1 - Y0))

    def barras(y):
        env = np.abs(hilbert(y))
        h = int(0.01 * FS)
        env = np.convolve(env, np.ones(h) / h,
            "same")[::240]
        le = 20 * np.log10(env + 1e-9)
        lo, hi = np.percentile(le, 30), np.percentile(le,
            92)
        return le > lo + 0.5 * (hi - lo)
    gap = np.zeros(int(0.5 * FS))
    A = np.concatenate([np.concatenate([e["y"], gap])
          for e in E])
    wav = (P / "01_audio"
        / f"{ind}_{r['nombre']}_pase_audio_video.wav")
    cwm.guardar_wav(A, wav)
    subprocess.run([C.FFMPEG, "-y", "-loglevel", "error",
          "-i", str(wav), "-b:a", "160k",
          str(wav.with_suffix(".mp3"))])
    salida = (P / "03_instagram" / f"{ind}_{r['nombre']}_"
        f"pase_instagram_1080x1350.mp4")
    pr = subprocess.Popen([C.FFMPEG, "-y", "-loglevel",
          "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
          "-s", f"{W}x{H}", "-r", "20", "-i", "-", "-i",
          str(wav), "-c:v", "libx264", "-pix_fmt",
          "yuv420p", "-crf", "21", "-c:a", "aac", "-b:a",
          "192k", "-shortest", "-movflags", "+faststart",
          str(salida)], stdin=subprocess.PIPE)
    ep = (r.get("paso") or {}).get("max_el",
        r.get("elev_max"))
    for k, e in enumerate(E):
        b = Image.new("RGB", (W, H), (14, 12, 18))
        d = ImageDraw.Draw(b)
        d.text((60, 50), r["nombre"],
            font=fnt(78 if len(r["nombre"]) < 14 else 58,
              True), fill=(255, 214, 120))
        d.text((60, 150), f"NORAD {r['norad']} · "
            f"{r['freq_mhz']:.3f} MHz", font=fnt(32),
            fill=(235, 235, 235))
        d.text((60, 198), f"{loc:%d-%m-%Y} {loc:%H:%M} ho"
            f"ra local · elev. máx. {float(ep):.0f}°",
            font=fnt(28), fill=(180, 180, 190))
        d.text((60, 252), f"{k + 1}/{len(E)} · " + e["t"],
            font=fnt(31 if len(e["t"]) > 44 else 35,
              True), fill=(120, 255, 160))
        d.text((60, 312), e["m"], font=fnt(26),
            fill=(200, 200, 205))
        if e.get("img"):
            im = Image.open(e["img"]).convert("RGB")
            im.thumbnail((X1 - X0, Y1 - Y0))
            b.paste(im, (X0 + (X1 - X0 - im.width) // 2,
                  Y0 + (Y1 - Y0 - im.height) // 2))
        else:
            b.paste(espec(e["esp"], e["fmax"]), (X0, Y0))
            for hz in range(500, e["fmax"],
                500 if e["fmax"] <= 3500 else 1000):
                yy = Y1 - int(hz / e["fmax"] * (Y1 - Y0))
                d.text((X0 + 6, yy - 26), f"{hz} Hz",
                    font=fnt(20), fill=(255, 255, 255))
        d.rectangle((X0, Y0, X1, Y1),
            outline=(255, 214, 120), width=2)
        bar = None
        if e["bars"]:
            bar = barras(e["y"])
            im = Image.new("RGB", (X1 - X0, B1 - B0),
                (0, 0, 0))
            dd = ImageDraw.Draw(im)
            N = len(bar)
            for i in range(N):
                if bar[i]:
                    xx = int(i / N * (X1 - X0))
                    dd.rectangle((xx, 20,
                          xx + int((X1 - X0) / N) + 1,
                          B1 - B0 - 20),
                        fill=(56, 189, 248))
            b.paste(im, (X0, B0))
            d.rectangle((X0, B0, X1, B1),
                outline=(120, 120, 130))
            d.text((X0, B1 + 6), "Envolvente del tono: "
                "cada barra = punto o raya", font=fnt(20),
                fill=(150, 150, 160))
        d.text((60, 1070), e["cap"], font=fnt(30, True),
            fill=(255, 214, 120))
        d.text((60, 1200), f"{ind} · {grid} · "
            f"{perfil.get('ciudad', '').split(',')[0]}",
            font=fnt(38, True), fill=(255, 214, 120))
        d.text((60, 1255), f"{r['estacion']['radio']} · "
            f"audio sin sintetizar"[:70], font=fnt(24),
            fill=(180, 180, 190))
        dur = len(e["y"]) / FS
        for i in range(int((dur + 0.5) * 20)):
            fr = b.copy(); dd = ImageDraw.Draw(fr)
            if not e.get("img"):
                cx = X0 + int(min(i / 20 / dur,
                      1) * (X1 - X0))
                dd.line((cx, Y0, cx, Y1),
                    fill=(120, 255, 160), width=3)
                if bar is not None:
                    dd.line((cx, B0, cx, B1),
                        fill=(120, 255, 160), width=3)
            pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait()
    ficha.crear(r, P / "02_imagenes"
        / f"ficha_{r['nombre']}_1080x1350.png")
    esp = C.DATOS / r["archivos"]["espectrograma"]
    if esp.exists():
        shutil.copy2(esp,
            P / "02_imagenes"
            / "espectrograma_pase_completo.png")
    tags = {e["tag"] for e in E}
    cd = r.get("cw_deriva") or []
    an = (r.get("cw") or {}).get("analisis")
    hallado = []
    if r.get("sstv"): hallado.append("una imagen SSTV")
    if r.get("melodias"):
        hallado.append(
            f"{len(r['melodias'])} melodía(s) de baliza")
    if cd:
        hallado.append(f"{len(cd)} tramo(s) de baliza "
            f"CW (el tono se desplaza por el Doppler)")
    if an:
        hallado.append(f"baliza CW a {an['freq']:.0f} Hz")
    kos = r.get("kostka") or {}
    km = max(kos.get("cw", []),
        key=lambda m: len(m["campos"]), default=None)
    if km:
        hallado.append("la baliza CW de KOSTKA (OK0KST)")
    if kos.get("tramas"):
        hallado.append(f"{len(kos['tramas'])} trama(s) "
            f"de telemetría AX.25")
    elif (kos.get("debil") or {}).get("rafagas"):
        hallado.append(f"{len(kos['debil']['rafagas'])} "
            f"baliza(s) 9600 de KOSTKA leída(s) con "
            f"señal débil (sin CRC verificado, por "
            f"confirmar)")
    lect = [g["texto"] for g in sorted(cd,
          key=lambda g: -g.get("contraste_db", 0))[:2]
        if g.get("texto")]
    dig = r.get("digital") or {}
    sin_dig = bool(dig) and not any(v.get("fuertes")
        for v in dig.values())
    L = [f"🛰️ {r['nombre']} desde "
        f"{perfil.get('ciudad', grid).split(',')[0]}: t"
        f"odo lo que captó mi estación, en un solo "
        f"video", "", f"El {loc:%d/%m/%Y} a las "
        f"{loc:%H:%M} (hora local) capté a "
        f"{r['nombre']} en {r['freq_mhz']:.3f} MHz con "
        f"{r['estacion']['radio']} y "
        f"{r['estacion']['antena']}, en un pase de "
        f"unos {float(ep):.0f}° de elevación. 📡", "",
        f"En este audio encontré: {', '.join(hallado)}. "
        f"🔊 Sube el volumen: el video muestra cada "
        f"hallazgo con su espectrograma"
        + (", y el morse con el tono bajado a "
          "frecuencia fija para oír los puntos y rayas."
          if (cd or an) else ".")]
    if lect:
        L += ["", "🔢 Lectura automática, tentativa: "
            + " / ".join(lect)]
    if km and km["campos"]:
        L += ["", "🔢 Lo que dice la baliza (lectura con "
            "ayuda del formato):"]
        L += [f"• {t}: {km['campos'][c]}{u}" + (""
              if km["detalle"][c]["literales"]
              else " (dudoso)") for c, t,
            u in (("uptime_min", "Tiempo encendido",
                " min"),
              ("reinicios", "Reinicios del radio", ""),
              ("temp_mcu_c",
                "Temperatura del microcontrolador",
                " °C"), ("temp_pa_c",
                "Temperatura del amplificador", " °C"))
            if c in km["campos"]]
    if sin_dig:
        L += ["", "❌ No encontré tramas digitales "
            "fiables en este audio."]
    L += ["", "📊 La imagen informativa trae la foto del "
        "satélite, su órbita, lo que transmite y la "
        "geometría de este pase.", "", "📻 Análisis con "
        "software propio en Python. Audio: solo "
        "recorte, filtro, cambio de frecuencia del "
        "tono y nivel; nada sintetizado.", "",
        f"73 de {ind} · {grid}", "", f"#hamradio #amateur"
        f"radio #radioaficion #satelites #cubesat "
        f"#{ind} #"
        f"{r['nombre'].replace('-', '').replace(' ', '')}"
        + (" #CW #morse" if "CW" in tags else "")
        + (" #SSTV" if "SSTV" in tags else "")]
    (P / "03_instagram" /
        "texto_publicacion_instagram.txt").write_text(
        "\n".join(L) + "\n\nANTES DE PUBLICAR: las "
        "lecturas de morse son automáticas y "
        "tentativas; verifícalas de oído.\n",
        encoding="utf-8")
    _sha(P)
    return str(P.relative_to(C.DATOS)).replace("\\", "/")
```

La envolvente que dibuja las barras usa la **transformada de Hilbert**, la misma herramienta de los capítulos de morse, suavizada con una media móvil de 10 milisegundos. El umbral es relativo: la mitad del camino entre el percentil 30 y el 92.

## Escena 7: La ficha

**Código real** · `radiopases/ficha.py`

```python
def foto(s):
    """Ruta local de la fotografia del satelite (la
    descarga una vez de SatNOGS DB). None si no hay
    o no hay conexion."""
    rel = (s.get("image") or "").strip()
    if not rel: return None
    d = C.REFS / "imagenes"
    d.mkdir(parents=True, exist_ok=True)
    p = d / Path(rel).name
    if p.exists() and p.stat().st_size > 1000: return p
    for base in MEDIA:
        try:
            datos = urllib.request.urlopen(
                urllib.request.Request(base + rel,
                  headers={
                    "User-Agent": "RadioPases/1.0"}),
                timeout=30).read()
            if len(datos) > 1000:
                p.write_bytes(datos)
                return p
        except Exception: pass
    return None


def orbita(tle):
    """Datos de orbita a partir del TLE: inclinacion,
    altura media, periodo, vueltas/dia,
    excentricidad."""
    try:
        l2 = tle[2]
        inc = float(l2[8:16])
        exc = float("0." + l2[26:33].strip())
        n = float(l2[52:63])
        a = (398600.4418
            / (n * 2 * math.pi / 86400) ** 2) ** (1 / 3)
        alt = a - 6378.137
        tipo = ("Heliosíncrona" if 96.5 <= inc <= 99.5
            and alt < 1500 else ("Ecuatorial" if inc < 10
              else ("Polar" if inc > 85
                else "Inclinada")))
        ep = l2 and tle[1][18:32].strip()
        yy = int(ep[:2])
        dia = float(ep[2:])
        anio = 2000 + yy if yy < 57 else 1900 + yy
        fecha = (dt.datetime(anio, 1,
              1) + dt.timedelta(days=dia - 1)).strftime(
            "%d-%b-%Y").lower()
        return {"tipo": tipo, "inc": inc, "alt_km": alt,
            "periodo_min": 1440 / n, "vueltas": n,
            "exc": exc, "epoca": fecha}
    except Exception:
        return None
```

### Kepler en tres líneas

El TLE da `n`, las **vueltas por día**. La tercera ley de Kepler relaciona el tiempo de una órbita con su tamaño:

```text
 a = ( mu / w^2 ) ^ (1/3)

 mu = gravedad de la Tierra, 398600.4418
 w  = n * 2*pi / 86400   (radianes por segundo)
 a  = radio medio de la orbita, en km
```

Restando el radio de la Tierra queda la **altura** aproximada.

**Experimento** · la altura sale de las vueltas

```python
import math
from radiopases.ficha import orbita

for n in (15.5, 14.8, 1.0027):
    l1 = ("1 99999U 26001A   26001.50000000"
          "  .00000000  00000-0  00000-0 0  0000")
    l2 = ("2 99999  97.5000 100.0000 0010000"
          f"  90.0000 270.0000 {n:11.8f}000010")
    o = orbita(["EJEMPLO", l1, l2])
    print(f"{n:7} vueltas/dia -> "
          f"{o['alt_km']:7.0f} km, "
          f"{o['periodo_min']:6.1f} min")
```

Salida:

```text
   15.5 vueltas/dia ->     417 km,   92.9 min
   14.8 vueltas/dia ->     629 km,   97.3 min
 1.0027 vueltas/dia ->   35787 km, 1436.1 min
```

Los tres juegos de elementos son **inventados**. El último, de una vuelta diaria aproximada, cae cerca de los 35 786 km de la órbita geoestacionaria. Es una buena comprobación de que la fórmula está bien montada.

—¿Por qué leer el TLE cortando columnas? —preguntó NILO.

—Porque su formato es de **ancho fijo**, heredado de las tarjetas perforadas. Cada dato vive en columnas concretas.

La regla `yy < 57` convierte el año de dos cifras: de 57 en adelante es el siglo XX, porque el primer satélite se lanzó en 1957.

**Código real** · `radiopases/ficha.py`

```python
def _pie_foto(im, d, caja, ruta, nombre):
    x0, y0, x1, y1 = caja
    d.rounded_rectangle(caja, 14, fill=(24, 22, 32),
        outline=(60, 60, 80), width=2)
    if ruta:
        try:
            f = Image.open(ruta).convert("RGBA")
            f.thumbnail((x1 - x0 - 20, y1 - y0 - 20))
            fondo = Image.new("RGBA", f.size,
                (24, 22, 32, 255))
            fondo.alpha_composite(f)
            im.paste(fondo.convert("RGB"),
                (x0 + (x1 - x0 - f.width) // 2,
                  y0 + (y1 - y0 - f.height) // 2))
            return True
        except Exception: pass
    d.text(((x0 + x1) // 2, (y0 + y1) // 2 - 14), nombre,
        font=_fnt(40, True), fill=OR, anchor="mm")
    d.text(((x0 + x1) // 2, (y0 + y1) // 2 + 30),
        "sin fotografía en SatNOGS (o sin conexión)",
        font=_fnt(22), fill=MU, anchor="mm")
    return False


def _recibido(r):
    """Filas (clave, valor, color) con lo que se
    recibio de verdad en el audio."""
    F = []
    if r.get("sstv"):
        F.append(("SSTV",
              f"{len(r['sstv'])} imagen(es): "
              + ", ".join(f"{s['lineas_ok']}/240 líneas"
                for s in r["sstv"][:3]), FG))
    if r.get("melodias"):
        F.append(("Melodía de baliza", f"{len(
            r['melodias'])}"
              f" secuencia(s) · "
              f"{r['melodias'][0]['n_notas']} notas", FG))
    cd = r.get("cw_deriva") or []
    km = max((r.get("kostka") or {}).get("cw", []),
        key=lambda m: len(m["campos"]), default=None)
    if km and km["campos"]:
        v = km["campos"]
        dudoso = {c for c,
            d in km["detalle"].items()
            if not d["literales"]}
        def junta(lista):
            return " · ".join(f"{t} {v[c]}{u}" + (" (?)"
                  if c in dudoso else "") for c, t,
                u in lista if c in v)
        a = junta((("uptime_min", "encendido", " min"),
              ("reinicios", "reinicios", "")))
        t = junta((("temp_mcu_c", "MCU", " °C"),
              ("temp_pa_c", "amplificador", " °C")))
        if a: F.append(("Baliza CW", a, FG))
        if t: F.append(("Temperaturas", t, FG))
        F.append(("Lectura",
              "con ayuda del formato" + (" · (?) = dudoso"
                if dudoso & set(v) else ""), MU))
    frames = (r.get("kostka") or {}).get("tramas") or []
    if frames:
        F.append(("Telemetría 9k6", f"{len(frames)} trama"
              f"(s) AX.25 con CRC correcto", FG))
    debiles = ((r.get("kostka") or {}).get("debil")
        or {}).get("rafagas") or []
    if debiles:
        F.append(("Telemetría 9k6", f"{len(debiles)} bali"
              f"za(s) · sin CRC verificado", AM))
        u = {c["indice"]: c for c in debiles[0]["campos"]
            if c["confianza"] == "firme"}
        if debiles[0][
            "tipo"] == "U" and 5 in u and 7 in u:
            F.append(("Por confirmar", f"MCU "
                  f"{u[5]['mostrado']} °C · amplificado"
                  f"r {u[7]['mostrado']} °C", FG))
    if cd:
        (F.append(("CW (tono con deriva)", f"{len(cd)} tr"
                f"amo(s) · "
                f"{min(g['t0'] for g in cd):.0f}–"
                f"{max(g['t1'] for g in cd):.0f} s · "
                f"~{cd[0].get('wpm') or '?'} ppm", FG)))
        F.append(("Lectura",
              "tentativa, automática: " + (max(cd,
                  key=lambda g: g.get("contraste_db",
                    0)).get("texto") or "—")[:34], MU))
    elif (r.get("cw") or {}).get("analisis"):
        F.append(("CW",
              "analizado a %.0f Hz · lectura tentativa" %
              r["cw"]["analisis"]["freq"], FG))
    dig = r.get("digital") or {}
    if dig:
        fuertes = sum(len(v.get("fuertes", []))
            for v in dig.values())
        F.append(("Digital (AX.25…)",
              f"{fuertes} trama(s) fiable(s)" if fuertes
              else "no detectado (0 tramas)",
              FG if fuertes else AM))
    if not F:
        F.append(("Resultado",
              r.get("veredicto", "sin resultados"), AM))
    return F[:5]


def crear(r, destino):
    """r = resultado.json de la captura. Devuelve la
    ruta del PNG."""
    perfil = C.cargar_perfil()
    s, txs, tle = sat.buscar_satelite(int(r["norad"]))
    im = Image.new("RGB", (1080, 1350), BG)
    d = ImageDraw.Draw(im)
    nombre = s.get("name") or r["nombre"]
    otros = [n.strip() for n in (s.get("names")
          or "").split(",") if n.strip()]
    d.text((60, 36), nombre,
        font=_fnt(70 if len(nombre) < 18 else 54, True),
        fill=OR)
    d.text((60, 122), "Ficha del satélite y de este pase",
        font=_fnt(28), fill=MU)
    _pie_foto(im, d, (60, 168, 1020, 380), foto(s),
        nombre)
    y = [402]

    def sec(t):
        y[0] += 6
        d.text((60, y[0]), t.upper(), font=_fnt(22, True),
            fill=AC)
        d.line((60, y[0] + 30, 1020, y[0] + 30),
            fill=(60, 60, 80), width=2)
        y[0] += 40

    def row(k, v, col=FG):
        d.text((60, y[0]), k, font=_fnt(23), fill=MU)
        d.text((350, y[0]), str(v)[:52],
            font=_fnt(25, True), fill=col)
        y[0] += 34
    sec("Identidad")
    row("Nombres", " · ".join([nombre] + otros)[:50])
    row("NORAD", s.get("norad_cat_id"))
    pais = ", ".join(PAISES.get(c,
          c) for c in (s.get("countries")
          or "").split(",") if c) or "—"
    op = s.get("operator")
    web = (s.get("website") or "").split("//")[-1].split(
        "/")[0]
    row("País / origen",
        pais + (f" · {op}" if op and op != "None" else "")
        + (f" ({web})" if web else ""))
    row("Lanzamiento", (s.get("launched") or "—")[:10])
    row("Estado", {"alive": "Activo",
          "in orbit": "En órbita",
          "re-entered": "Reentró",
          "dead": "Inactivo"}.get(s.get("status"),
          s.get("status") or "—"))
    o = orbita(tle) if tle else None
    sec("Órbita" + (f" (TLE del {o['epoca']})" if o
          else ""))
    if o:
        row("Tipo",
            f"{o['tipo']} · inclinación {o['inc']:.2f}°")
        row("Altura y periodo", f"≈ {o['alt_km']:.0f} km "
            f"· {o['periodo_min']:.1f} min · "
            f"{o['vueltas']:.2f} vueltas/día")
    else: row("Órbita", "sin TLE disponible", AM)
    sec("Qué transmite (SatNOGS)"); vistos = []
    for t in sorted(txs,
        key=lambda t: (t.get("status") != "active",
          t["downlink_low"])):
        k = f"{t['downlink_low'] / 1e6:.3f} MHz"
        v = f"{t.get('mode') or '?'}" + (
            f" {t['baud']:.0f} baud" if t.get("baud")
            else "")
        if (k, v) not in vistos: vistos.append((k, v))
    for k, v in vistos[:3]: row(k, v)
    if len(vistos) > 3:
        row("…",
            f"y {len(vistos) - 3} transmisor(es) más")
    if not vistos: row("Transmisores", "no listados", AM)
    loc = dt.datetime.fromisoformat(r["inicio_local"])
    utc = dt.datetime.fromisoformat(r["inicio_utc"])
    off = loc - utc
    p = r.get("paso") or {}
    sec(f"Este pase · {loc:%d-%m-%Y}")
    def hl(iso):
        u = dt.datetime.fromisoformat(iso)
        return (f"{u + off:%H:%M:%S} local · "
            f"{u:%H:%M:%S} UTC")
    if p.get("aos"):
        row("Salida (AOS)", hl(p["aos"]))
        row("Culminación", f"{(dt.datetime.fromisoformat(
            p['tca']) + off):%H:%M:%S}"
            f" local · elev. {p['max_el']:.1f}°")
        row("Puesta (LOS)", hl(p["los"]))
    else: row("Elevación máx.", f"{r.get('elev_max')}°")
    tab = r.get("orbita") or []
    if tab:
        row("Doppler", f"{tab[0]['doppler_khz']:+.1f} kHz"
            f" → {tab[-1]['doppler_khz']:+.1f} kHz")
    row("Grabación", f"{loc:%H:%M:%S} local · "
        f"{r['niveles']['duracion_s'] // 60:.0f} min "
        f"{r['niveles']['duracion_s'] % 60:.0f} s")
    sec("Qué emitió, según lo recibido")
    for k, v, col in _recibido(r): row(k, v, col)
    d.text((60, 1284), f"{perfil['indicativo']} · "
        f"{C.grid_publico(perfil)} · "
        f"{perfil.get('ciudad', '').split(',')[0]}",
        font=_fnt(30, True), fill=OR)
    d.text((60, 1322), "Datos: SatNOGS DB (foto y "
        "transmisores), TLE y análisis propio."
        + (" Lecturas CW tentativas."
          if (r.get("kostka") or {}).get("cw")
          or r.get("cw_deriva")
          or (r.get("cw") or {}).get("analisis") else ""),
        font=_fnt(19), fill=MU)
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    im.save(destino)
    return destino
```

Si no hay fotografía o conexión, la ficha lo **dice** en el hueco. `_recibido` enumera solo lo que de verdad salió del audio, marca las lecturas dudosas y pinta en ámbar lo no verificado.

Tiene dos límites. Devuelve como mucho **cinco** filas, sin avisar de las que sobren. Y no incluye los resultados de dos familias de satélites de datos; en esas capturas muestra el veredicto.

La ficha toma la órbita de las **referencias** de la aplicación, que pueden ser distintas de las elegidas para el análisis. Los tiempos del pase sí vienen del análisis.

## Escena 8: Lo que un retrato delata

—Haz el examen de privacidad —ordenó Vantor.

—El informe dice «pase alto». La ficha muestra salida, culminación con su elevación exacta, puesta y Doppler. Varias tarjetas muestran hora y elevación. La del paquete de imagen añade la distancia.

—¿Es coherente con el capítulo 16?

—No. Dos partes del mismo programa siguen reglas distintas. El locator sí se corta a cuatro caracteres en ambas. Pero la órbita es pública, y una hora exacta con una elevación casi vertical o una distancia mínima acota mucho el lugar.

La documentación del proyecto lo dice abiertamente y pide revisar antes de compartir. Los textos del código no lo recuerdan en ese punto.

> **Bitácora.** La privacidad de un sistema es la de su salida **más indiscreta**.

## Bitácora del capítulo

- Cada sistema de coordenadas necesita su traducción.
- Una tubería permite crear videos sin guardar los fotogramas.
- Pasar la animación como función separa el qué del cómo.
- Una huella prueba que algo no cambió, no que fuera cierto.
- Una plantilla afirma cosas aunque nadie las haya comprobado.
- La tercera ley de Kepler convierte vueltas en altura.
- La regla de privacidad debe valer en **todas** las salidas.

### Cuaderno de deudas

22. El video no comprueba el código de salida de FFmpeg. **Reproducida con un impostor.**
23. El texto de la melodía escribe el mes como número. **Reproducida.**
24. Publicaciones y ficha muestran hora y elevación, y algunas distancia o altitud, sin la prudencia del informe. **Conocida.**

### Ejercicios del aprendiz

1. ¿Cuántos bytes crudos genera un video de 20 segundos a 25 fotogramas de 1080 × 1350?
2. Escribe la comprobación que falta tras `p.wait()`.
3. Si das la huella SHA-256 a un amigo hoy, ¿qué puede comprobar mañana?

Primera: 4 374 000 × 500 = 2 187 000 000 bytes. Segunda: si el resultado de `wait` no es cero, lanzar un error con un mensaje claro. Tercera: que el archivo que recibe es idéntico al que existía cuando le diste la huella; nada más.

## Epílogo del capítulo

NILO había recorrido el último archivo.

—Ya vi todas las piezas.

—Has visto ladrillos y habitaciones —dijo Vantor, desplegando una hoja grande y en blanco—. ¿Podrías ahora dibujar la casa? Y quiero que el plano incluya las grietas.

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

# Códice Final I: arranque y base

Aquí está el programa **completo**: 28 archivos. Los capítulos explicaron las ideas; el Códice permite leerlo todo, en orden, sin resúmenes.

### Cómo se preparó el código

Una pantalla de tinta electrónica es estrecha. Para que ninguna línea supere 58 caracteres, un programa auxiliar reorganizó el código. Nadie lo copió a mano. Estos son **todos** los cambios:

- El indicativo del autor original aparece como `[autor original]`, y el modelo de radio que el formulario ponía de ejemplo dice ahora `Ej. radio de mano`. Las comprobaciones de abajo se hacen contra el original con estos dos reemplazos.
- En Python se añadieron saltos de línea. Cuando hizo falta, se añadieron paréntesis, se usó la barra de continuación en algunas importaciones, y las cadenas largas se partieron en trozos contiguos que Python vuelve a unir. También se volvieron a repartir comentarios y textos de documentación.
- Algunos saltos caen **dentro de las llaves** de cadenas `f`. Esa forma necesita Python 3.12 o posterior.
- En JavaScript se añadieron saltos de línea; las cadenas largas usan la barra invertida de continuación. Además, el comentario de cabecera se volvió a repartir y dos expresiones regulares se escribieron como `new RegExp(...)` con el mismo patrón.
- En CSS y HTML solo se repartieron las líneas.
- En el lanzador de Windows se partieron tres líneas; dos de ellas usan el signo `^` de continuación.

### Qué se comprobó

- Python: el árbol de sintaxis de cada archivo es equivalente al del original. Se ignoran las diferencias de reparto en los textos de documentación.
- JavaScript: la secuencia de componentes coincide con la del original, tras la única reescritura descrita.
- CSS y HTML: el contenido es idéntico si se ignoran los espacios.
- El Códice: las líneas de sus bloques, juntas, son las del archivo preparado.

Estas comprobaciones muestran que el reparto no cambió el programa. **No** muestran que el programa carezca de errores: el cuaderno de deudas dice lo contrario. Este Códice es material de lectura. Para ejecutar la aplicación usa sus archivos originales, no el texto copiado desde el libro.

El código se distribuye bajo la licencia GPL-3.0-or-later, sin garantía, y conserva la atribución a su proyecto original, como indican sus cabeceras.

## INICIAR.bat

Lanzador de Windows: localiza radioconda y arranca la aplicación.

```bat
@echo off
rem RadioPases - Copyright (C) 2026
rem [autor original] - GPL-3.0-or-later
rem - ver LICENSE y NOTICE
chcp 65001 >nul
title RadioPases
cd /d "%~dp0"
set "RC=C:\ProgramData\radioconda"
if not exist "%RC%\python.exe" ^
set "RC=%USERPROFILE%\radioconda"
if not exist "%RC%\python.exe" (
  echo No encuentro radioconda. Instala radioconda: ^
https://github.com/ryanvolz/radioconda
  pause & exit /b 1
)
set "PATH=%RC%;%RC%\Library\bin;%RC%\Scripts;%PATH%"
"%RC%\python.exe" run.py
pause
```

## run.py

Punto de arranque: prepara la consola y abre el servidor.

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
import os, sys
os.environ.setdefault("PYTHONUTF8", "1")
sys.path.insert(0,
    os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8",
        errors="replace")
from radiopases import server
if __name__ == "__main__":
    print("RadioPases, proyecto original de [autor "
        "original] · GPL-3.0-or-later · sin ninguna "
        "garantia (ver LICENSE y NOTICE)")
    server.main(abrir="--sin-navegador" not in sys.argv)
```

## radiopases/\_\_init\_\_.py

Paquete radiopases.

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""RadioPases · cuaderno de pases satelitales para
radioaficionados."""
__version__ = "1.0"
```

## radiopases/config.py

Carpetas, perfil de la estación y búsqueda de herramientas externas.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Rutas, perfil de la estacion y herramientas externas
(ffmpeg, gr_satellites)."""
import json, os, shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = Path(os.environ.get("RADIOPASES_DATOS",
      RAIZ / "datos"))
CAPTURAS = DATOS / "capturas"
PUBLICACIONES = DATOS / "publicaciones"
ENTRADA = DATOS / "entrada"
REFS = DATOS / "referencias" / "satnogs"
REGISTRO = DATOS / "registro_capturas.csv"
PERFIL = DATOS / "perfil.json"
for d in (CAPTURAS, PUBLICACIONES, ENTRADA, REFS):
    d.mkdir(parents=True, exist_ok=True)
```

### carpeta\_captura

Valida un identificador y devuelve su carpeta de captura.

```python
def carpeta_captura(i):
    """Carpeta de una captura. Solo acepta el nombre de
    una carpeta que este directamente en
    datos/capturas/."""
    s = str(i or "")
    if s not in ("", ".",
        "..") and not any(c in s for c in '/\\:\0'):
        p = CAPTURAS / s
        if p.resolve().parent == CAPTURAS.resolve() and (p
            / "resultado.json").is_file():
            return p
    raise ValueError("captura desconocida")
```

### leer\_captura

Lee resultado.json de una captura validada.

```python
def leer_captura(i):
    p = carpeta_captura(i)
    r = json.loads((p / "resultado.json").read_text(
          encoding="utf-8"))
    # las salidas se escriben segun el id: manda la
    # carpeta real, no lo que diga el archivo
    r["id"] = p.name
    return r
```

### celda\_csv

Evita que un texto se ejecute como fórmula al abrir un CSV.

```python
def celda_csv(v):
    """Texto que una hoja de calculo tomaria como
    formula se guarda con un apostrofo delante. Los
    numeros no cambian."""
    if isinstance(v, str) and v[:1] in ("=", "+", "-",
        "@", "\t", "\r"):
        try:
            float(v)
        except ValueError:
            return "'" + v
    return v
```

### Datos y nivel de módulo

```python
PERFIL_BASE = {"indicativo": "N0CALL", "grid": "JJ00",
    "altitud_m": 0, "utc_offset_h": 0, "nombre": "",
    "correo": "", "ciudad": "",
    "radios": [{"nombre": "Radio FM de mano",
        "notas": ""}], "radio_activo": 0,
    "antenas": [{"nombre":
        "Antena direccional, apuntada a mano"}],
    "antena_activa": 0, "cable_m": "",
    "preamplificador": "no", "grabador": "",
    "favoritos": [25544],}
```

### cargar\_perfil

Valores base más lo guardado en perfil.json.

```python
def cargar_perfil():
    p = dict(PERFIL_BASE)
    if PERFIL.exists():
        try:
            p.update(json.loads(
                  PERFIL.read_text(encoding="utf-8")))
        except Exception:
            pass
    return p
```

### guardar\_perfil

Guarda solo campos conocidos y valida el locator.

```python
def guardar_perfil(nuevo):
    p = cargar_perfil()
    p.update({k: v for k,
          v in nuevo.items() if k in PERFIL_BASE})
    grid_a_latlon(p["grid"])          # valida
    PERFIL.write_text(json.dumps(p, indent=2,
          ensure_ascii=False), encoding="utf-8")
    return p
```

### grid\_a\_latlon

Centro de una cuadrícula Maidenhead.

```python
def grid_a_latlon(g):
    g = (g or "").strip()
    if len(g) not in (4, 6, 8):
        raise ValueError("Grid invalido (ejemplo: JJ00)")
    lon = -180 + (ord(g[0].upper()) - 65) * 20 + int(
        g[2]) * 2
    lat = -90 + (ord(g[1].upper()) - 65) * 10 + int(g[3])
    if len(g) >= 6:
        lon += (ord(g[4].lower())
            - 97) * 5 / 60 + 2.5 / 60
        lat += (ord(g[5].lower())
            - 97) * 2.5 / 60 + 1.25 / 60
    else:
        lon += 1; lat += 0.5
    return lat, lon
```

### grid\_publico

Recorta el locator a 4 caracteres para lo que sale hacia fuera.

```python
def grid_publico(p):
    """Locator que sale en publicaciones e informes:
    solo 4 caracteres, por privacidad."""
    return (p.get("grid") or "")[:4].upper()
```

### radio\_activo

Nombre del radio en uso.

```python
def radio_activo(p):
    r = p.get("radios") or [{"nombre": "?"}]
    return r[min(int(p.get("radio_activo", 0)),
          len(r) - 1)]["nombre"]
```

### antena\_activa

Nombre de la antena en uso.

```python
def antena_activa(p):
    a = p.get("antenas") or [{"nombre": "?"}]
    return a[min(int(p.get("antena_activa", 0)),
          len(a) - 1)]["nombre"]
```

### \_buscar

Busca un ejecutable en el PATH y en las instalaciones de radioconda o miniforge.

```python
def _buscar(nombres, subrutas):
    for n in nombres:
        w = shutil.which(n)
        if w:
            return w
    bases = [os.environ.get("RADIOCONDA", ""),
        r"C:\ProgramData\radioconda",
        str(Path.home() / "radioconda"),
        str(Path.home() / "AppData/Local/radioconda"),
        r"C:\ProgramData\miniforge3",
        str(Path.home() / "miniforge3")]
    for b in bases:
        for s in subrutas:
            if b and (Path(b) / s).exists():
                return str(Path(b) / s)
    return None
```

### Datos y nivel de módulo

```python
FFMPEG = _buscar(["ffmpeg"], [r"Library\bin\ffmpeg.exe",
      "bin/ffmpeg"])
FFPROBE = _buscar(["ffprobe"],
    [r"Library\bin\ffprobe.exe", "bin/ffprobe"])
GRSAT = _buscar(["gr_satellites"],
    [r"Library\bin\gr_satellites.exe",
      "bin/gr_satellites"])
```

### entorno\_gr

Variables de entorno para ejecutar GNU Radio.

```python
def entorno_gr():
    env = dict(os.environ)
    if GRSAT:
        raiz = Path(GRSAT).parent.parent
        env["PATH"] = os.pathsep.join([str(raiz),
              str(raiz / "Library" / "bin"),
              str(raiz / "Scripts"), env.get("PATH", "")])
    return env
```

### satyaml\_dir

Carpeta de perfiles de gr-satellites.

```python
def satyaml_dir():
    if not GRSAT:
        return None
    raiz = Path(GRSAT).parent.parent
    for c in (raiz
        / "Lib/site-packages/satellites/satyaml",
        raiz / "lib/python3.12/site-packages/satellites/s"
        "atyaml"):
        if c.exists():
            return c
    return None
```

## radiopases/audio.py

Lectura de audio, hora de inicio, niveles y exportación con ffmpeg.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Lectura de audio (ffmpeg), hora de inicio de la
grabacion, cortes de memoria y mejoras de audio."""
import datetime as dt, json, re, subprocess
from pathlib import Path
import numpy as np
from . import config as C

FS = 48000
```

### \_run

Ejecuta un programa externo capturando su salida, sin ventana en Windows.

```python
def _run(cmd):
    return subprocess.run(cmd, capture_output=True,
        creationflags=0x08000000 if hasattr(subprocess,
          "CREATE_NO_WINDOW") else 0)
```

### leer

Convierte cualquier audio a mono, 48 kHz, con ffmpeg.

```python
def leer(ruta):
    """Devuelve el audio como mono float64 a 48 kHz."""
    if not C.FFMPEG:
        raise RuntimeError("No encuentro ffmpeg. "
            "Instala radioconda (https://github.com/rya"
            "nvolz/radioconda) o agrega ffmpeg al PATH.")
    r = _run([C.FFMPEG, "-hide_banner", "-loglevel",
          "error", "-i", str(ruta), "-map", "0:a:0",
          "-ac", "1", "-ar", str(FS), "-f", "f32le", "-"])
    if r.returncode or not r.stdout:
        raise RuntimeError(
            "ffmpeg no pudo leer el audio: "
            + r.stderr.decode(errors="replace")[-300:])
    return np.frombuffer(r.stdout,
        dtype="<f4").astype("f8")
```

### metadatos

Metadatos del archivo con ffprobe.

```python
def metadatos(ruta):
    if not C.FFPROBE:
        return {}
    r = _run([C.FFPROBE, "-v", "quiet", "-print_format",
          "json", "-show_format", "-show_streams",
          str(ruta)])
    try:
        return json.loads(r.stdout)
    except Exception:
        return {}
```

### Datos y nivel de módulo

```python
_NOMBRE = re.compile(r"(20\d{2})[-_]?(\d{2})[-_]?(\d{2})"
    r"[T_ -]?(\d{2})[-_:h]?(\d{2})[-_:m]?(\d{2})(?:\.\d"
    r"+)?\s?(Z(?![A-Za-z])|[_ -]?UTC(?![A-Za-z])|[+]00:"
    r"?00)?", re.I)
```

### leer\_nombre

Extrae fecha y hora del nombre y dice si está en UTC.

```python
def leer_nombre(ruta):
    """(hora, es_utc) segun el nombre del archivo, o
    None. Es UTC si la hora va seguida de Z, UTC o
    +00:00."""
    n = str(ruta).replace("\\", "/").split("/")[-1]
    m = _NOMBRE.search(n)
    if not m:
        return None
    try:
        t = dt.datetime(*(int(v) for v in m.groups()[:6]))
    except ValueError:
        return None
    return t, bool(m.group(7)) or bool(
        re.search(r"(?<![A-Za-z])UTC(?![A-Za-z])", n,
          re.I))
```

### hora\_en\_nombre

Hora local según el nombre del archivo.

```python
def hora_en_nombre(ruta, off_h):
    """Hora LOCAL de inicio segun el nombre. Si el
    nombre dice que es UTC (Z o UTC) se convierte.
    None si no hay."""
    r = leer_nombre(ruta)
    if not r:
        return None
    t, utc = r
    return t + dt.timedelta(hours=off_h) if utc else t
```

### hora\_manual

Interpreta la hora escrita en el formulario y la pasa a UTC.

```python
def hora_manual(texto, off_h, zona="local"):
    """Hora escrita en el formulario -> (inicio_utc,
    era_utc). Acepta 'AAAA-MM-DD HH:MM:SS' con Z /
    UTC al final, o zona='utc'."""
    s = str(texto).strip()
    utc = zona == "utc" or bool(
        re.search(r"(Z|UTC|[+]00:?00)\s*$", s, re.I))
    s = re.sub(r"\s*(Z|UTC|[+]00:?00)\s*$", "", s,
        flags=re.I)
    s = s.replace("T", " ").replace("/", "-")
    t = dt.datetime.fromisoformat(s[:19])
    # sin esto se perdian las decimas al reanalizar
    fraccion = re.match(r".{19}\.(\d{1,6})", s)
    if fraccion:
        t = t.replace(microsecond=int(
              fraccion.group(1).ljust(6, "0")))
    return (t if utc else t
        - dt.timedelta(hours=off_h)), utc
```

### datos\_pase

Carga el pass.json que acompaña al audio.

```python
def datos_pase(ruta):
    """Contenido del _pass.json de SATCOM Tracker que
    acompaña al audio (misma carpeta y mismo
    prefijo), o {}."""
    ruta = Path(ruta)
    pref = re.sub(r"_(audio_raw|audio_clean|audio_desde_"
        r"IQ|baseband[^.]*IQ)$", "", ruta.stem,
        flags=re.I)
    f = ruta.with_name(pref + "_pass.json")
    try:
        return json.loads(
            f.read_text(
              encoding="utf-8-sig")) if f.is_file() else {
          }
    except Exception:
        return {}
```

### \_hora\_iso

Convierte un texto ISO en hora UTC, o nada si no se entiende.

```python
def _hora_iso(v):
    """Texto ISO -> UTC sin zona; None si no se
    entiende."""
    try:
        t = dt.datetime.fromisoformat(str(v).replace("Z",
              "+00:00"))
        return t.astimezone(dt.timezone.utc).replace(
            tzinfo=None) if t.tzinfo else t
    except (ValueError, OverflowError):
        return None
```

### \_hora\_ms

Convierte milisegundos desde 1970 en hora UTC, o nada si no sirven.

```python
def _hora_ms(v):
    """Milisegundos desde 1970 (UTC) -> hora; None si
    no es un numero utilizable."""
    if isinstance(v, bool) or not isinstance(v,
        (int, float)):
        return None
    try:
        return dt.datetime(1970, 1,
            1) + dt.timedelta(milliseconds=v)
    except (ValueError, OverflowError):
        return None
```

### inicio\_de\_pase

Hora UTC de inicio según el pass.json.

```python
def inicio_de_pase(p):
    """Hora UTC de inicio segun el pass.json. start_utc
    suele venir en segundos enteros: se afina con
    first_sample_utc o con summary.start_ms, pero
    solo si concuerdan con el (si no, se ignoran)."""
    if not isinstance(p, dict):
        return None
    s = p.get("summary") if isinstance(p.get("summary"),
        dict) else {}
    base = _hora_iso(s.get("start_utc")
        or p.get("start_utc"))
    primera = _hora_iso(p.get("first_sample_utc")
        or s.get("first_sample_utc"))
    if base is None:
        return primera
    for fina, margen_s in ((primera, 10.0),
        (_hora_ms(s.get("start_ms")), 1.0)):
        if fina is not None and abs(
            (fina - base).total_seconds()) <= margen_s:
            return fina
    return base
```

### hora\_inicio

Elige la fuente de hora por orden de prioridad.

```python
def hora_inicio(ruta, perfil, manual_local=None,
    zona="local"):
    """(inicio_utc, fuente). Prioridad: hora manual,
    _pass.json (UTC), nombre del archivo (UTC si
    lleva Z/UTC; si no, local), metadato
    creation_time (UTC) menos la duracion."""
    off = float(perfil.get("utc_offset_h", 0))
    if manual_local:
        t, utc = hora_manual(manual_local, off, zona)
        return (t, f"hora indicada por ti "
            f"({'UTC' if utc else 'local'})")
    t = inicio_de_pase(datos_pase(ruta))
    if t:
        return (t, "pass.json del grabador (UTC, "
            "convertida a tu hora local)")
    r = leer_nombre(ruta)
    if r:
        t, utc = r
        return (t, "nombre del archivo (UTC, convertida "
            "a tu hora local)") if utc else (t
            - dt.timedelta(hours=off),
            "nombre del archivo (hora local)")
    md = metadatos(ruta)
    tag = ((md.get("format") or {}).get("tags")
        or {}).get("creation_time")
    if tag:
        try:
            fin = dt.datetime.fromisoformat(
                tag.replace("Z",
                  "+00:00")).replace(tzinfo=None)
            dur = float((md.get("format")
                  or {}).get("duration") or 0)
            return (fin - dt.timedelta(seconds=dur),
                "metadato creation_time menos la "
                "duracion (UTC)")
        except Exception:
            pass
    return None, "desconocida"
```

### cortes\_memoria

Busca silencios de 250 a 600 ms.

```python
def cortes_memoria(x):
    """Silencios bruscos de 250-600 ms: el radio calla
    al cambiar de memoria (Doppler)."""
    env = np.sqrt(np.convolve(x * x, np.ones(240) / 240,
          "same"))
    q = env < np.median(env) * 0.06; ev = []; st = None
    for i in np.flatnonzero(
        np.diff(q.astype(np.int8)) != 0):
        if q[i + 1]:
            st = i + 1
        elif st is not None:
            d = (i - st) / FS
            if 0.25 <= d <= 0.6:
                ev.append(round(st / FS, 2))
            st = None
    return ev
```

### niveles

Duración, pico, RMS y muestras recortadas.

```python
def niveles(x):
    return {"duracion_s": round(len(x) / FS, 1),
        "pico_dbfs": round(
          float(20 * np.log10(np.abs(x).max() + 1e-12)),
          1),
        "rms_dbfs": round(
          float(20 * np.log10(np.sqrt((x * x).mean())
              + 1e-12)), 1),
        "recortadas": int((np.abs(x) > 0.999).sum())}
```

### exportar\_filtrado

Exporta audio filtrado y normalizado.

```python
def exportar_filtrado(entrada, salida, hp=250, lp=4500,
    ss=None, dur=None, ganancia_db=0, banda_f=None,
    banda_w=None, flac=False):
    """Audio mejorado con ffmpeg: filtro paso banda +
    normalizacion. banda_f/banda_w = filtro estrecho
    (CW)."""
    filtros = []
    if banda_f:
        filtros.append(f"bandpass=f={banda_f}:width_type"
            f"=h:w={banda_w or 60}")
    else:
        filtros += [f"highpass=f={hp}", f"lowpass=f={lp}"]
    if ganancia_db:
        filtros.append(f"volume={ganancia_db}dB")
    filtros.append("loudnorm=I=-14:TP=-1.5")
    cmd = [C.FFMPEG, "-y", "-loglevel", "error"]
    if ss is not None:
        cmd += ["-ss", str(max(0, ss))]
    if dur is not None:
        cmd += ["-t", str(dur)]
    cmd += ["-i", str(entrada), "-map", "0:a:0", "-af",
        ",".join(filtros)]
    if flac:
        cmd += ["-c:a", "flac"]
    cmd += [str(salida)]
    r = _run(cmd)
    if r.returncode:
        raise RuntimeError(
            r.stderr.decode(errors="replace")[-300:])
    return str(salida)
```

### a\_flac

Convierte a FLAC; devuelve si tuvo éxito.

```python
def a_flac(entrada, salida):
    r = _run([C.FFMPEG, "-y", "-loglevel", "error", "-i",
          str(entrada), "-map", "0:a:0", "-c:a", "flac",
          str(salida)])
    return not r.returncode
```

## radiopases/entrada.py

Archivos subidos y ZIP de SATCOM Tracker.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Lo que el usuario carga: un audio suelto o el ZIP de
SATCOM Tracker (audio crudo + IQ + pass.json)."""
import datetime as dt, re, shutil, zipfile
from pathlib import Path
from . import audio, config as C

MAX_BYTES = 2 * 1024 ** 3
```

### ruta\_entrada

Valida que un nombre quede dentro de la carpeta de entrada.

```python
def ruta_entrada(nombre):
    r = (C.ENTRADA / nombre).resolve()
    if C.ENTRADA.resolve() not in r.parents:
        raise ValueError("Ruta de entrada no permitida")
    return r
```

### Datos y nivel de módulo

```python
# ZIP partido de SATCOM Tracker
PARTE = re.compile(
    r"^(.*?)_\d+_(datos|audio|baseband)(?: ?\(\d+\))?$",
    re.I)
```

### abrir\_zip

Reúne las partes, extrae y elige el audio.

```python
def abrir_zip(ruta):
    """Extrae solo WAV y _pass.json (nombres planos,
    sin rutas internas) y devuelve el audio que se
    debe analizar."""
    ruta = Path(ruta); m = PARTE.match(ruta.stem)
    # varias partes de la misma captura: van a una sola
    # carpeta
    if m:
        base = m.group(1)
        partes = sorted(p
            for p in ruta.parent.glob("*.zip")
            if (q := PARTE.match(p.stem))
            and q.group(1) == base)
    else:
        base = ruta.stem; partes = [ruta]
    dest = ruta.with_name(base + "_zip")
    dest.mkdir(exist_ok=True)
    sacados = []
    for parte in partes:
        sacados += _extraer(parte, dest)
    wavs = sorted({p for p in sacados
          if p.suffix.lower() == ".wav"})
    for patron in ("_audio_raw", "_audio_clean", ""):
        for w in wavs:
            if patron in w.stem and not re.search(r"IQ$",
                w.stem, re.I):
                return w
    if wavs:
        return wavs[0]
    raise ValueError("No hay ningún WAV todavía. Si tu "
        "captura viene en varios ZIP (datos, audio, "
        "baseband), selecciónalos todos a la vez.")
```

### \_extraer

Extrae solo WAV y pass.json con nombres saneados y límite de tamaño.

```python
def _extraer(ruta, dest):
    sacados = []
    try:
        with zipfile.ZipFile(ruta) as z:
            utiles = [i for i in z.infolist()
                if not i.is_dir()
                and re.search(r"(\.wav|_pass\.json)$",
                  i.filename, re.I)]
            if sum(i.file_size
                for i in utiles) > MAX_BYTES:
                raise ValueError("El ZIP es demasiado "
                    "grande (más de 2 GB "
                    "descomprimido).")
            for i in utiles:
                nombre = re.sub(r"[^A-Za-z0-9._ -]", "_",
                    i.filename.replace("\\",
                      "/").split("/")[-1]).lstrip(". ")
                with z.open(i) as a, open(dest / nombre,
                    "wb") as b:
                    shutil.copyfileobj(a, b, 1 << 20)
                sacados.append(dest / nombre)
    except zipfile.BadZipFile:
        raise ValueError(f"El ZIP {ruta.name} está "
            f"dañado o incompleto (no se pudo abrir). "
            f"Vuelve a copiarlo desde el equipo que "
            f"grabó.")
    return sacados
```

### iq\_de

Localiza el WAV IQ que acompaña al audio.

```python
def iq_de(ruta):
    """IQ que acompaña al audio: el propio archivo si
    es IQ, o el _baseband_..._IQ.wav del mismo
    prefijo."""
    ruta = Path(ruta)
    if re.search(r"IQ$", ruta.stem, re.I):
        return ruta
    pref = re.sub(r"_(audio_raw|audio_clean)$", "",
        ruta.stem, flags=re.I)
    c = sorted(p for p in ruta.parent.glob("*.wav")
        if p.stem.startswith(pref + "_")
        and re.search(r"IQ$", p.stem, re.I))
    return c[0] if c else None
```

### inspeccionar

Informa lo reconocido en un archivo subido.

```python
def inspeccionar(nombre):
    """Lo que la app reconoce al cargar: archivo a
    analizar, hora (UTC y local), satelite y
    frecuencia."""
    p = ruta_entrada(nombre)
    if p.suffix.lower() == ".zip":
        p = abrir_zip(p)
    off = float(C.cargar_perfil().get("utc_offset_h", 0))
    utc, fuente = audio.hora_inicio(p,
        {"utc_offset_h": off})
    info = {"archivo": p.resolve().relative_to(
          C.ENTRADA.resolve()).as_posix(),
        "iq": bool(iq_de(p)), "fuente_hora": fuente}
    if utc:
        info["inicio_utc"] = utc.isoformat(sep=" ",
            timespec="seconds")
        info["inicio_local"] = (utc
            + dt.timedelta(hours=off)).isoformat(sep=" ",
            timespec="seconds")
        info["utc_offset_h"] = off
        info["venia_en_utc"] = "UTC" in fuente
    pj = audio.datos_pase(p)
    s = pj.get("satellite") or {}
    if s.get("norad"):
        info.update({"norad": int(s["norad"]),
              "satelite": str(s.get("id") or s.get("name")
                or ""),
              "freq_mhz": pj.get("frequency_mhz")})
    elif "KOSTKA" in p.name.upper():
        info.update({"norad": 69935, "satelite": "KOSTKA",
              "freq_mhz": 436.87})
    return info
```

# Códice Final II: órbita y señales analógicas

## radiopases/sat.py

Datos de SatNOGS, TLE, órbita y pases.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Datos de SatNOGS (cache local), busqueda de
satelites, orbita, Doppler y proximos pases."""
import datetime as dt, json, math, time, urllib.request
import ephem
from . import config as C

_cache = {}
URL = {"satellites.json":
    "https://db.satnogs.org/api/satellites/?format=json",
    "transmitters.json": "https://db.satnogs.org/api/tran"
    "smitters/?format=json",
    "tle.json":
    "https://db.satnogs.org/api/tle/?format=json"}
```

### \_leer

Lee una lista de SatNOGS, renovando la caché si es vieja.

```python
def _leer(nombre, forzar=False):
    p = C.REFS / nombre
    viejo = (not p.exists()
        or time.time() - p.stat().st_mtime > 3 * 86400)
    if forzar or viejo:
        try:
            p.write_bytes(urllib.request.urlopen(
                  URL[nombre], timeout=120).read())
            _cache.pop(nombre, None)
            _cache.pop("_tle", None)
        except Exception:
            if not p.exists():
                raise RuntimeError(f"No hay datos de "
                    f"SatNOGS y no hay conexion "
                    f"({nombre}).")
    if nombre not in _cache:
        _cache[nombre] = json.loads(
            p.read_text(encoding="utf-8"))
    return _cache[nombre]
```

### actualizar

Fuerza la descarga de las tres listas.

```python
def actualizar():
    for n in URL:
        _leer(n, True)
    return True
```

### base

Satélites, transmisores y TLE indexados.

```python
def base():
    sats = _leer("satellites.json")
    txs = _leer("transmitters.json")
    tles = _leer("tle.json")
    if "_tle" not in _cache:
        d = {}
        for t in tles:
            n = t.get("norad_cat_id")
            if n:
                d[int(n)] = (t["tle0"][2:]
                    if t["tle0"].startswith("0 ")
                    else t["tle0"], t["tle1"], t["tle2"])
        _cache["_tle"] = d
    return sats, txs, _cache["_tle"]
```

### norads\_de

Números NORAD asociados a un satélite.

```python
def norads_de(s):
    return [int(n) for n in (s.get("norad_follow_id"),
          s.get("norad_cat_id")) if n]
```

### tle\_de

TLE de un satélite en las referencias.

```python
def tle_de(s, tles):
    for n in norads_de(s):
        if n in tles:
            return tles[n]
    return None
```

### epoca\_tle

Fecha de los elementos orbitales.

```python
def epoca_tle(tle):
    """fecha UTC de los elementos orbitales (columnas
    19-32 de la linea 1)"""
    yy = int(tle[1][18:20]); dia = float(tle[1][20:32])
    return dt.datetime(2000 + yy if yy < 57
        else 1900 + yy, 1, 1) + dt.timedelta(days=dia - 1)
```

### tle\_valido

Valida un TLE.

```python
def tle_valido(tle, norads):
    """formato, suma de control, numero NORAD y que se
    pueda calcular: el TLE de un pass.json viene de
    un archivo externo"""
    try:
        for k, linea in enumerate(tle[1:], 1):
            suma = sum(int(c) if c in "0123456789"
                else (1 if c == "-" else 0)
                for c in linea[:68]) % 10
            if (len(linea) != 69 or not linea.isascii()
                or not linea.startswith(f"{k} ")
                or int(linea[2:7]) not in norads
                or linea[68] != str(suma)):
                return False
        s = ephem.readtle(*tle); s.compute(epoca_tle(tle))
        return 100e3 < s.elevation < 60000e3
    except Exception:
        return False
```

### tle\_de\_pase

TLE del pass.json si es válido.

```python
def tle_de_pase(pj, norads):
    """TLE que SATCOM Tracker guarda en el pass.json,
    si es de este satelite y es valido; si no, None"""
    t = pj.get("tle") if isinstance(pj, dict) else None
    if not isinstance(t,
        dict) or not all(isinstance(t.get(k),
          str) for k in ("line1", "line2")):
        return None
    tle = (str(t.get("name") or "SAT")[:24],
        t["line1"].rstrip(), t["line2"].rstrip())
    return tle if tle_valido(tle, norads) else None
```

### elegir\_tle

Elige el TLE más cercano a la grabación.

```python
def elegir_tle(tle_ref, pj, norads, utc0):
    """(tle, datos): entre las referencias de la app y
    el pass.json usa el de fecha mas cercana a la
    grabacion"""
    opciones = [(t, f) for t,
        f in ((tle_ref, "referencias de la app"),
          (tle_de_pase(pj, norads),
            "pass.json de la grabación")) if t]
    if not opciones:
        return None, None
    tle, fuente = min(opciones,
        key=lambda o: abs(
          (utc0 - epoca_tle(o[0])).total_seconds()))
    ep = epoca_tle(tle)
    return tle, {"fuente": fuente,
        "epoca_utc": ep.isoformat(timespec="seconds"),
        "edad_dias": round((utc0 - ep).total_seconds()
          / 86400, 1)}
```

### buscar\_satelite

Satélite, transmisores y TLE por NORAD.

```python
def buscar_satelite(norad):
    sats, txs, tles = base()
    s = next((s for s in sats if norad in norads_de(s)),
        None)
    if not s:
        raise ValueError(
            f"NORAD {norad} no esta en SatNOGS")
    return s, [t for t in txs
        if t["sat_id"] == s["sat_id"]
        and t.get("downlink_low")], tle_de(s, tles)
```

### buscar

Búsqueda por nombre o número.

```python
def buscar(q, limite=25):
    """Busca por nombre o NORAD. Devuelve satelites con
    transmisores y TLE (frecuencias en MHz)."""
    sats, txs, tles = base()
    q = (q or "").strip().lower()
    por_sat = {}
    for t in txs:
        if t.get("downlink_low") and t.get("alive", True):
            por_sat.setdefault(t["sat_id"], []).append(t)
    out = []
    for s in sats:
        if s.get("status") in ("re-entered", "future"):
            continue
        if q and q not in s[
            "name"].lower() and q not in " ".join(map(str,
              norads_de(s))):
            continue
        if s["sat_id"] not in por_sat or not tle_de(s,
            tles):
            continue
        out.append({"nombre": s["name"],
              "norad": norads_de(s)[0],
              "estado": s.get("status"),
              "tx": [{"mhz": round(t["downlink_low"]
                    / 1e6, 4), "modo": t.get("mode"),
                  "baud": t.get("baud"),
                  "desc": t.get("description")}
                for t in sorted(por_sat[s["sat_id"]],
                  key=lambda t: t["downlink_low"])][:14]})
    out.sort(key=lambda r: (r["nombre"].lower() != q,
          r["nombre"].lower()))
    return out[:limite]
```

### observador

Observador de ephem para la estación.

```python
def observador(perfil):
    lat, lon = C.grid_a_latlon(perfil["grid"])
    o = ephem.Observer()
    o.lat, o.lon, o.elevation = str(lat), str(lon), float(
        perfil.get("altitud_m", 0))
    o.pressure = 0
    return o, lat, lon
```

### tabla\_orbita

Geometría y Doppler durante la grabación.

```python
def tabla_orbita(tle, utc0, dur, f_sat_hz, f_sint_hz,
    perfil, paso_s=30):
    o, _, _ = observador(perfil)
    s = ephem.readtle(*tle)
    filas = []
    mejor = (-99, 0)
    for k in list(range(0, int(dur), paso_s)) + [dur]:
        o.date = utc0 + dt.timedelta(seconds=float(k))
        s.compute(o)
        el = math.degrees(s.alt)
        dop = -s.range_velocity / 299792458 * f_sat_hz
        filas.append({"t": round(k, 1),
              "elev": round(el, 1),
              "az": round(math.degrees(s.az)),
              "dist_km": round(s.range / 1e3),
              "doppler_khz": round(dop / 1e3, 2),
              "desfase_khz": round((f_sat_hz + dop
                  - f_sint_hz) / 1e3, 1)})
        if el > mejor[0]:
            mejor = (el, k)
    o.date = utc0 - dt.timedelta(minutes=30)
    try:
        p = o.next_pass(s)
        paso = {"aos": ephem.Date(p[0]).datetime(),
            "tca": ephem.Date(p[2]).datetime(),
            "los": ephem.Date(p[4]).datetime(),
            "max_el": math.degrees(p[3])}
    except Exception:
        paso = None
    return filas, mejor, paso
```

### en\_instante

Elevación, distancia y azimut en un momento.

```python
def en_instante(tle, utc, perfil):
    """(elevacion, distancia_km, azimut) del satelite
    en un instante UTC."""
    o, _, _ = observador(perfil)
    s = ephem.readtle(*tle)
    o.date = utc
    s.compute(o)
    return math.degrees(
        s.alt), s.range / 1e3, math.degrees(s.az)
```

### vecinos

Satélites visibles con frecuencias cercanas.

```python
def vecinos(sat, f_sint_hz, utc0, dur, perfil,
    ancho_hz=30e3):
    """Otros satelites que transmiten cerca de la
    sintonia y estaban visibles durante la
    grabacion."""
    sats, txs, tles = base()
    o, _, _ = observador(perfil)
    out = []
    for t in txs:
        f0 = t.get("downlink_low") or 0
        if abs(f0 - f_sint_hz) > ancho_hz or t[
            "sat_id"] == sat["sat_id"]:
            continue
        so = next((q for q in sats
              if q["sat_id"] == t["sat_id"]), None)
        if not so or so.get("status") in ("re-entered",
            "dead", "future"):
            continue
        tl = tle_de(so, tles)
        if not tl:
            continue
        e = ephem.readtle(*tl); m = (-99, 0, 0)
        try:
            for k in range(0, int(dur), 15):
                o.date = utc0 + dt.timedelta(
                    seconds=float(k))
                e.compute(o)
                el = math.degrees(e.alt)
                if el > m[0]:
                    m = (el, k,
                        f0 - e.range_velocity / 299792458
                        * f0 - f_sint_hz)
        except ValueError:
            continue
        if m[0] > 0:
            out.append({"nombre": so["name"],
                  "norad": norads_de(so)[0],
                  "mhz": round(f0 / 1e6, 4),
                  "modo": t.get("mode"),
                  "baud": t.get("baud"),
                  "elev_max": round(m[0], 1),
                  "desfase_khz": round(m[2] / 1e3, 1),
                  "_tx": t})
    out.sort(key=lambda r: -r["elev_max"])
    return out
```

### proximos\_pases

Pases futuros.

```python
def proximos_pases(norads, horas, perfil, min_elev=10.0):
    o, _, _ = observador(perfil)
    ahora = dt.datetime.utcnow()
    res = []
    for n in norads:
        try:
            s, tx, tle = buscar_satelite(int(n))
        except Exception:
            continue
        if not tle:
            continue
        e = ephem.readtle(*tle)
        o.date = ahora
        fin = ahora + dt.timedelta(hours=horas)
        try:
            while True:
                p = o.next_pass(e)
                if p[0] is None or ephem.Date(
                    p[0]).datetime() > fin:
                    break
                if math.degrees(p[3]) >= min_elev:
                    res.append({"nombre": s["name"],
                          "norad": int(n),
                          "aos": ephem.Date(
                            p[0]).datetime().isoformat(),
                          "tca": ephem.Date(
                            p[2]).datetime().isoformat(),
                          "los": ephem.Date(
                            p[4]).datetime().isoformat(),
                          "elev_max": round(
                            math.degrees(p[3]), 1),
                          "az_aos": round(
                            math.degrees(p[1])),
                          "az_los": round(
                            math.degrees(p[5]))})
                o.date = p[4] + ephem.minute
        except Exception:
            continue
    res.sort(key=lambda r: r["aos"])
    return res
```

## radiopases/analyze.py

Orquesta el análisis de una grabación y guarda los resultados.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Orquestador: analiza una grabacion de un pase de
principio a fin y deja todo ordenado en
datos/capturas/."""
import csv, datetime as dt, json, re, shutil, subprocess
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import spectrogram
from . import (audio, config as C, cw, cwglide, digital,
    entrada, funcube, kostka, kostka_pase, informe,
    melodia, sat, sstv, tmicrosat, fm_ventanas)

FS = audio.FS
```

### \_rel

Convierte una ruta en relativa a la carpeta de datos, con barras /.

```python
def _rel(p):
    return str(Path(p).resolve().relative_to(
          C.DATOS.resolve())).replace("\\", "/")
```

### \_espectrograma

Dibuja los cuatro paneles: audio, elevación, desfase y planitud.

```python
def _espectrograma(x, ruta, titulo, tabla, f_sat, f_sint,
    tle, utc0, perfil, cortes, sstv_t, cw_f):
    f, t, S = spectrogram(x, FS, nperseg=2048,
        noverlap=1024, mode="psd")
    db = 10 * np.log10(S + 1e-14)
    b = (f >= 300) & (f < 5000)
    P = S[b] + 1e-14
    flat = np.exp(np.log(P).mean(0)) / P.mean(0)
    fig, ax = plt.subplots(4, 1, figsize=(16, 12),
        sharex=True, gridspec_kw={"height_ratios": [3, 1,
            1, 1]})
    ax[0].imshow(db, origin="lower", aspect="auto",
        extent=[0, t[-1], 0, FS / 2], cmap="magma",
        vmin=np.percentile(db, 5), vmax=np.percentile(db,
          99.7))
    ax[0].set_ylim(0, 8000)
    ax[0].set_ylabel("Hz (audio)")
    ax[0].set_title(titulo)
    for a, bb in sstv_t:
        ax[0].axvspan(a, bb, color="cyan", alpha=.12)
        ax[0].text(a, 7600, "SSTV", color="cyan", size=9)
    if cw_f:
        ax[0].axhline(cw_f, color="lime", lw=.6, alpha=.6)
    ts = [r["t"] for r in tabla]
    ax[1].plot(ts, [r["elev"] for r in tabla],
        color="tab:orange")
    ax[1].axhline(0, color="k", lw=.5)
    ax[1].set_ylabel("elevacion (°)")
    ax[1].grid(alpha=.3)
    ax[2].plot(ts, [r["desfase_khz"] for r in tabla],
        color="tab:orange")
    ax[2].axhspan(-6, 6, color="gray", alpha=.15)
    ax[2].set_ylim(-25, 25)
    ax[2].set_ylabel("desfase vs\nsintonia (kHz)")
    ax[2].grid(alpha=.3)
    ax[3].plot(t, np.convolve(flat, np.ones(11) / 11,
          "same"), "k", lw=.7)
    ax[3].set_ylabel("planitud\n(0.25 = ruido)")
    ax[3].grid(alpha=.3)
    for k in cortes:
        for q in ax:
            q.axvline(k, color="lime", lw=.5, ls="--",
                alpha=.6)
    ax[3].set_xlabel("segundos desde el inicio")
    plt.tight_layout()
    plt.savefig(ruta, dpi=75)
    plt.close()
```

### analizar

Flujo completo: hora, TLE, órbita, decodificadores, figuras, veredicto y archivos.

```python
def analizar(ruta_audio, norad, freq_mhz, nombre=None,
    inicio_local=None, cw_freq=None, digital_on=False,
    log=print, progreso=lambda p, m="": None,
    inicio_zona="local"):
    perfil = C.cargar_perfil()
    ruta_audio = Path(ruta_audio)
    progreso(0.02, "Hora de inicio")
    utc0, fuente = audio.hora_inicio(ruta_audio, perfil,
        inicio_local, inicio_zona)
    if utc0 is None:
        raise ValueError("No pude saber la hora de "
            "inicio. Indica la hora local de inicio "
            "(AAAA-MM-DD HH:MM:SS) en el formulario.")
    loc0 = utc0 + dt.timedelta(
        hours=float(perfil["utc_offset_h"]))
    log(f"Inicio {loc0:%Y-%m-%d %H:%M:%S} local = "
        f"{utc0:%H:%M:%S} UTC ({fuente})")
    aviso_hora = ""
    # la hora escrita a mano manda, pero avisamos si el
    # nombre del archivo dice otra cosa
    if inicio_local:
        nom = audio.hora_en_nombre(ruta_audio.name,
            float(perfil["utc_offset_h"]))
        if nom:
            dif = (loc0 - nom).total_seconds()
            if abs(dif) > 90:
                aviso_hora = (f"El nombre del archivo "
                    f"indica inicio {nom:%H:%M:%S} "
                    f"local y escribiste "
                    f"{loc0:%H:%M:%S} ({dif / 60:+.1f} "
                    f"min). " "Elevación, Doppler y "
                    "ventana de sintonía se calcularon "
                    "con la hora que escribiste: si la "
                    "grabación empezó a la del "
                    "archivo, déjala en blanco.")
                log("AVISO: " + aviso_hora)
    s, txs, tle_ref = sat.buscar_satelite(int(norad))
    tle, tle_info = sat.elegir_tle(tle_ref,
        audio.datos_pase(ruta_audio),
        {int(norad), *sat.norads_de(s)}, utc0)
    if not tle:
        raise ValueError(f"No hay TLE para {s['name']}. "
            f"Usa 'Actualizar datos de SatNOGS'.")
    dist = abs(tle_info["edad_dias"])
    log(f"TLE: {tle_info['fuente']}, fecha "
        f"{tle_info['epoca_utc'][:16]} UTC ({dist:.1f} "
        f"días de la grabación)" + (". AVISO: están "
          "lejos de la fecha; elevación, Doppler y "
          "comparación GPS pueden tener error."
          if dist > 3 else ""))
    nombre = nombre or s["name"]
    seguro = re.sub(r"[^A-Za-z0-9._-]+", "-", nombre)
    f_sint = float(freq_mhz) * 1e6
    tx_ref = min(txs, key=lambda t: abs(t["downlink_low"]
          - f_sint)) if txs else None
    f_sat = tx_ref["downlink_low"] if tx_ref else f_sint
    carpeta = (C.CAPTURAS
        / f"{loc0:%Y-%m-%d_%H%M}_{seguro}")
    (carpeta / "audio").mkdir(parents=True, exist_ok=True)
    res_dir = carpeta / "resultados"
    res_dir.mkdir(exist_ok=True)
    destino = carpeta / "audio" / ruta_audio.name
    if ruta_audio.resolve() != destino.resolve():
        shutil.copy2(ruta_audio, destino)
    es_kos = kostka.es_kostka(norad, nombre)
    es_fc = funcube.es_funcube(norad, nombre)
    num_tm = tmicrosat.modelo(norad, nombre)
    es_tm = num_tm == 1
    es_tm2 = num_tm == 2
    # satelites de datos: no tiene sentido buscar SSTV, CW
    # ni melodias
    es_datos = es_fc or es_tm
    ruta_iq = entrada.iq_de(
        ruta_audio
      ) if es_kos or es_datos or es_tm2 else None
    pref = re.sub(
        r"_(audio_raw|audio_clean|audio_desde_IQ)$", "",
        ruta_audio.stem, flags=re.I)
    # viajan con la captura, para poder re-analizar
    for extra in [ruta_iq,
        ruta_audio.with_name(pref + "_pass.json")]:
        if (extra and extra.is_file()
            and extra.resolve() != (carpeta / "audio"
              / extra.name).resolve()):
            shutil.copy2(extra,
                carpeta / "audio" / extra.name)
    if es_kos or es_datos or es_tm2:
        if ruta_iq:
            ruta_iq = carpeta / "audio" / ruta_iq.name
        # cargaron solo el IQ: se deriva el audio (parte
        # real = USB)
        if (ruta_iq and ruta_iq.resolve() ==
            destino.resolve()):
            iqd = kostka_pase.leer_iq(ruta_iq)
            if iqd and iqd[0] == FS:
                y = iqd[1].real.astype(np.float64)
                y /= np.abs(y).max() + 1e-9
                destino = carpeta / "audio" / (
                    re.sub(r"_?baseband.*$", "",
                      ruta_iq.stem,
                      flags=re.I) + "_audio_desde_IQ.wav")
                cw.guardar_wav(y * 0.9, destino)
    iqd = kostka_pase.leer_iq(
        ruta_iq) if es_tm2 and ruta_iq else None
    # T.MicroSat-2 manda melodia Y datos: con IQ no se
    # busca SSTV ni CW
    tm2_iq = bool(iqd and iqd[0] == FS)
    del iqd
    sin_voz = es_datos or tm2_iq
    progreso(0.05, "Leyendo audio")
    x = audio.leer(destino)
    niv = audio.niveles(x)
    dur = niv["duracion_s"]
    log(f"Audio {dur:.0f} s · pico {niv['pico_dbfs']} "
        f"dBFS · RMS {niv['rms_dbfs']} dBFS")
    tabla, mejor, paso = sat.tabla_orbita(tle, utc0, dur,
        f_sat, f_sint, perfil)
    visible = mejor[0] > 0
    log(f"{nombre}: elevacion maxima en la grabacion "
        f"{mejor[0]:.1f}° " + ("(visible)" if visible
          else "(BAJO EL HORIZONTE: no pudo recibirse)"))
    vec = sat.vecinos(s, f_sint, utc0, dur, perfil)
    cortes = [c for c in audio.cortes_memoria(x)
        if c < dur - 15]
    res = {"id": carpeta.name, "nombre": nombre,
        "norad": int(norad), "freq_mhz": float(freq_mhz),
        "inicio_utc": utc0.isoformat(),
        "inicio_local": loc0.isoformat(),
        "fuente_hora": fuente, "tle": tle_info,
        "niveles": niv, "visible": visible,
        "elev_max": round(mejor[0], 1), "orbita": tabla,
        "paso": {k: (v.isoformat() if hasattr(v,
              "isoformat") else round(v, 1)) for k,
          v in (paso or {}).items()},
        "vecinos": [{k: v for k,
            v in r.items() if k != "_tx"}
          for r in vec[:6]], "cortes_memoria": cortes,
        "transmisores": [{"mhz": round(t["downlink_low"]
              / 1e6, 4), "modo": t.get("mode"),
            "baud": t.get("baud"),
            "desc": t.get("description")} for t in txs],
        "estacion": {"indicativo": perfil["indicativo"],
          "grid": C.grid_publico(perfil),
          "radio": C.radio_activo(perfil),
          "antena": C.antena_activa(perfil),
          "cable_m": perfil.get("cable_m", ""),
          "grabador": perfil.get("grabador", "")},
        "audio": _rel(destino), "aviso_hora": aviso_hora,
        "sstv": [], "melodias": [],
        "cw": {"candidatos": [], "analisis": None},
        "cw_deriva": [], "digital": {}, "archivos": {},
        "avisos_datos": []}

    pj = audio.datos_pase(ruta_audio)
    rx = pj.get("receiver") or {}
    # grabado con SDR: el radio del perfil no aplica
    if rx:
        res["estacion"]["radio"] = "SDR " + (
            str(pj.get("sdr_model") or "RTL-SDR")) + (
            f" ({rx['mode']})" if rx.get("mode") else "")
        res["estacion"]["antena"] = (pj.get("station")
            or {}).get("antenna") or res["estacion"][
            "antena"]

    # ---------------- SSTV
    progreso(0.12, "Buscando SSTV (Robot 36)")
    segs = [] if sin_voz else sstv.detectar(x,
        progreso=lambda p: progreso(0.12 + 0.35 * p,
          "Buscando SSTV"))
    sstv_t = []
    for k, (a, b, z) in enumerate(segs):
        r = sstv.decodificar_tramo(x, a, b)
        if not r or r["lineas_ok"] < 12:
            continue
        pref = f"sstv_{k + 1}"
        files, nrep = sstv.guardar_imagenes(r,
            res_dir / "sstv", pref)
        u_ini = utc0 + dt.timedelta(seconds=r["t_inicio"])
        u_fin = utc0 + dt.timedelta(seconds=r["t_fin"])
        e1, d1, _ = sat.en_instante(tle, u_ini, perfil)
        e2, d2, _ = sat.en_instante(tle, u_fin, perfil)
        mejorado = audio.exportar_filtrado(destino,
            res_dir / f"mejorado_SSTV_{k + 1}.wav",
            hp=900, lp=2600, ganancia_db=6,
            ss=r["t_inicio"] - 6,
            dur=r["t_fin"] - r["t_inicio"] + 12)
        pct = r["lineas_ok"] / sstv.LINEAS
        res["sstv"].append({"n": k + 1,
              "t_inicio": round(r["t_inicio"], 1),
              "t_fin": round(r["t_fin"], 1),
              "utc_ini": u_ini.isoformat(),
              "utc_fin": u_fin.isoformat(),
              "lineas_ok": r["lineas_ok"],
              "lineas_total": sstv.LINEAS,
              "pct": round(pct, 2),
              "clase": sstv.clasificar(pct),
              "z": round(r["z"], 1),
              "elev_ini": round(e1),
              "elev_fin": round(e2),
              "dist_ini_km": round(d1),
              "dist_fin_km": round(d2), "reparadas": nrep,
              "archivos": {kk: _rel(v) for kk,
                v in files.items()},
              "audio_mejorado": _rel(mejorado),
              "t_audio_ini": max(0,
                round(r["t_inicio"] - 6, 1))})
        sstv_t.append((r["t_inicio"], r["t_fin"]))
        log(f"SSTV #{k + 1}: {r['lineas_ok']}/240 "
            f"lineas claras ({sstv.clasificar(pct)}), "
            f"{u_ini:%H:%M:%S}-{u_fin:%H:%M:%S} UTC, "
            f"elevacion {e1:.0f}°→{e2:.0f}°")

    # ---------------- CW
    progreso(0.55, "Buscando CW")
    cw_f = None
    if cw_freq or not (res["sstv"] or sin_voz):
        cands = cw.buscar(x,
            forzar_freq=cw_freq if cw_freq else None)
        res["cw"]["candidatos"] = [{k: v for k,
              v in r.items() if k != "lista_marcas"}
            for _, _, r in cands[:3]]
        if cw_freq and cands:
            a, r = cands[0][1], cands[0][2]
            cw_f = r["freq"]
            cw.guardar_wav(a, res_dir / "CW_limpio.wav")
            audio.exportar_filtrado(destino,
                res_dir / "CW_filtrado_amplificado.wav",
                banda_f=r["freq"], banda_w=60,
                ganancia_db=20)
            res["cw"]["analisis"] = r
            res["archivos"]["cw_limpio"] = _rel(res_dir
                / "CW_limpio.wav")
            log(f"CW en {r['freq']:.0f} Hz: "
                f"{r['marcas']} marcas, ~{r['wpm']} "
                f"ppm, lectura tentativa "
                f"'{r['texto']}' (confianza "
                f"{r['confianza']})")
        elif not cw_freq and res["cw"]["candidatos"]:
            log("Posibles tonos intermitentes "
                "(revisalos): "
                + ", ".join(f"{c['freq']:.0f} Hz"
                  for c in res["cw"]["candidatos"]))

    # ---------------- baliza CW cuyo tono deriva
    # (sintonia sin corregir Doppler): cw.py solo ve tonos
    # fijos
    progreso(0.58, "Buscando CW con deriva")
    try:
        for k, g in enumerate([] if sin_voz
            else cwglide.buscar(x)):
            tt, ff = g.pop("_traza")
            a0 = max(0.0, g["t0"] - 2)
            b0 = min(len(x) / FS, g["t1"] + 2)
            y = cwglide.bajar_tono(x, (tt, ff), a0, b0)
            wl = (res_dir
                / f"cw_deriva_{k + 1}_tono_fijo.wav")
            cw.guardar_wav(y, wl)
            mp = wl.with_suffix(".mp3")
            subprocess.run([C.FFMPEG, "-y", "-loglevel",
                  "error", "-i", str(wl), "-b:a", "160k",
                  str(mp)])
            u0 = utc0 + dt.timedelta(seconds=g["t0"])
            e1, _, _ = sat.en_instante(tle, u0, perfil)
            g.update({"n": k + 1,
                  "utc_ini": u0.isoformat(),
                  "elev": round(e1),
                  "archivos": {"tono_fijo_wav": _rel(wl),
                    "tono_fijo_mp3": _rel(mp)}})
            res["cw_deriva"].append(g)
            log(f"CW CON DERIVA #{k + 1}: "
                f"{g['t0']:.0f}-{g['t1']:.0f} s, tono "
                f"{g['f_ini']}→{g['f_fin']} Hz, "
                f"~{g['wpm']} ppm, lectura tentativa "
                f"'{g['texto']}'")
    except Exception as e:
        log(f"CW con deriva: error {e}")

    # ---------------- KOSTKA: baliza CW con sus campos y
    # telemetria AX.25 9600 Bd
    if es_kos:
        progreso(0.59, "KOSTKA: CW y telemetria 9600 Bd")
        try:
            res["kostka"] = kostka_pase.analizar(x,
                ruta_iq, utc0, tle, perfil, res_dir,
                log=log,
                rx=audio.datos_pase(ruta_audio).get(
                  "receiver"), f_hz=f_sat,
                progreso_debil=lambda p: progreso(0.59
                  + 0.01 * p, f"KOSTKA señal débil: "
                  f"{p * 100:.0f} % (tarda varios "
                  f"minutos, no cierres la app)"),
                progreso=lambda p: progreso(0.59 + 0.05
                  * p, "KOSTKA: CW y telemetria 9600 Bd"))
        except Exception as e:
            log(f"KOSTKA: error {e}")

    # ---------------- satelites de datos (necesitan el IQ
    # del SDR)
    if es_datos or es_tm2:
        sat_nom = ("AO-73" if es_fc
            else f"T.MicroSat-{num_tm}")
        iqd = kostka_pase.leer_iq(
            ruta_iq) if ruta_iq else None
        if not iqd or iqd[0] != FS:
            aviso = (f"Para decodificar {sat_nom} hace "
                f"falta la grabación IQ (banda base, "
                f"48 kHz) del SDR: carga las partes "
                f"ZIP de tu app que la incluyan. "
                + ("El audio FM solo no sirve."
                  if es_datos else "Sin ella solo se "
                  "busca la melodía en el audio."))
            res["avisos_datos"].append(aviso)
            log("AVISO: " + aviso)
        else:
            del iqd
            prog_d = lambda p: progreso(0.6 + 0.23 * p,
                f"{sat_nom}: {p * 100:.0f} % (tarda "
                f"varios minutos, no cierres la app)")
            try:
                if es_fc:
                    d = funcube.analizar(ruta_iq, utc0,
                        tle, res_dir / "AO73", log=log,
                        progreso=prog_d)
                else:
                    d = tmicrosat.analizar(ruta_iq, utc0,
                        tle, perfil, f_sat,
                        res_dir / f"TMicroSat{num_tm}",
                        rx=rx, log=log, progreso=prog_d,
                        num=num_tm)
                d["archivos"] = {k: _rel(v) for k,
                    v in (d.get("archivos")
                      or {}).items()}
                res["funcube" if es_fc
                    else "tmicrosat"] = d
                res["avisos_datos"] += d.get(
                    "avisos") or []
            except Exception as e:
                res["avisos_datos"].append(f"{sat_nom}: "
                    f"la decodificación falló ({e})")
                log(f"{sat_nom}: error {e}")

    # ---------------- melodias de baliza (secuencias de
    # notas)
    progreso(0.60, "Buscando melodias")
    try:
        if es_kos:
            log("KOSTKA: no se buscan melodias (los "
                "escalones del Doppler por software "
                "las imitan)")
        # [(audio, melodia, origen)]
        halladas = []
        # el audio FM de la app no esta centrado en el
        # satelite: se demodula el IQ
        if tm2_iq:
            d = res.get("tmicrosat") or {}
            desf = d.get("desfase_hz")
            if desf is None:
                desf = float(pj.get("detected_offset_hz")
                    or 0.0) if isinstance(
                    pj.get("detected_offset_hz"),
                    (int, float)) else 0.0
            if abs(desf) <= 12000:
                y = tmicrosat.audio_del_iq(ruta_iq, desf)
                if y is not None:
                    halladas = [(y, m,
                          "iq")
                        for m in melodia.detectar_iq(y)]
        if not (es_kos or es_datos or halladas):
            halladas = [(x, m,
                  "audio") for m in melodia.detectar(x)]
        for k, (senal, m, origen) in enumerate(halladas):
            out = melodia.procesar(senal, m, res_dir,
                pref=f"melodia_{k + 1}")
            u0 = utc0 + dt.timedelta(seconds=m["t0"])
            u1 = utc0 + dt.timedelta(seconds=m["t1"])
            e1, _, _ = sat.en_instante(tle, u0, perfil)
            res["melodias"].append({"n": k + 1,
                  "origen": origen, "t0": m["t0"],
                  "t1": m["t1"], "n_notas": m["n_notas"],
                  "alturas": m["alturas"],
                  "notas": m["notas"],
                  "sensibilidad": m.get("sensibilidad",
                    "normal"), "t_clip_ini": out["t_ini"],
                  "t_clip_fin": out["t_fin"],
                  "utc_ini": u0.isoformat(),
                  "utc_fin": u1.isoformat(),
                  "elev": round(e1),
                  "archivos": {
                    "limpia_wav": _rel(out["limpia_wav"]),
                    "limpia_mp3": _rel(out["limpia_mp3"]),
                    "filtrada_wav": _rel(
                      out["filtrada_wav"]),
                    "espectrograma": _rel(
                      out["espectrograma"])}})
            log(f"MELODIA #{k + 1}: {m['n_notas']} "
                f"notas, {m['alturas']} alturas, "
                f"{m['t0']:.0f}-{m['t1']:.0f} s "
                f"({u0:%H:%M:%S} UTC), elevacion "
                f"{e1:.0f}°")
    except Exception as e:
        log(f"Melodias: error {e}")

    # ---------------- ventana de sintonia (radios FM sin
    # Doppler) y portadoras FM presentes en el audio
    try:
        res["fm"] = {"ventana_sintonia": [list(v)
              for v in fm_ventanas.ventana_sintonia(
                tabla)],
            "episodios": fm_ventanas.episodios(x)}
        for e in res["fm"]["episodios"]:
            log(f"Portadora FM presente "
                f"{e['t0']:.0f}-{e['t1']:.0f} s (ruido "
                f"-{e['caida_db']} dB)"
                + (f", tono fijo {e['tono_hz']} Hz"
                  if e["tono_hz"] else ""))
        log("Ventana de sintonia (satelite dentro de ±5 "
            "kHz de tu frecuencia): "
            + (", ".join(f"{a:.0f}-{b:.0f} s" for a, b,
                _ in res["fm"]["ventana_sintonia"])
              or "ninguna"))
    except Exception as e:
        res["fm"] = {"ventana_sintonia": [],
            "episodios": []}
        log(f"Ventana de sintonia: error {e}")

    # ---------------- digital (opcional, lento)
    if digital_on:
        progreso(0.65, "Decodificacion digital")
        ns = sat.norads_de(s)
        d, hexd = digital.decodificar(x, ns, nombre, txs,
            f_sint, res_dir, log=log)
        res["digital"] = d
        (res_dir / "decodificacion_hexdump.txt"
          ).write_text(hexd, encoding="utf-8")

    # ---------------- figuras y audios
    progreso(0.85, "Espectrograma y audios")
    titulo = (f"{perfil['indicativo']} "
        f"{C.grid_publico(perfil)} · {nombre} · "
        f"{loc0:%Y-%m-%d %H:%M:%S} local "
        f"({utc0:%H:%M:%S} UTC) · sintonia "
        f"{freq_mhz:.4f} MHz")
    _espectrograma(x, res_dir / "espectrograma.png",
        titulo, tabla, f_sat, f_sint, tle, utc0, perfil,
        cortes, sstv_t, cw_f)
    audio.exportar_filtrado(destino,
        res_dir / "mejorado_completo.wav", hp=250,
        lp=4500)
    res["archivos"].update({"espectrograma": _rel(res_dir
            / "espectrograma.png"),
          "mejorado_completo": _rel(res_dir
            / "mejorado_completo.wav")})

    # ---------------- ficha del satelite (imagen
    # informativa con su fotografia), guardada junto a los
    # resultados
    try:
        from . import ficha
        res["archivos"]["ficha"] = _rel(ficha.crear(res,
              res_dir / "ficha_satelite.png"))
    except Exception as e:
        log(f"Ficha del satelite: error {e}")

    fuertes = [f for r in res["digital"].values()
        for f in r["fuertes"]]
    if not visible:
        res["veredicto"] = ("SIN SEÑAL POSIBLE: el "
            "satélite estaba bajo el horizonte")
    elif (res.get("funcube") or {}).get("n_tramas"):
        res["veredicto"] = (f"AO-73: TELEMETRÍA "
            f"DECODIFICADA "
            f"({res['funcube']['n_tramas']} tramas)")
    elif (res.get("tmicrosat") or {}).get("n_tramas"):
        res["veredicto"] = (f"{res['tmicrosat'][
            'nombre']}"
            f": TRAMAS AX.25 CON CRC "
            f"({res['tmicrosat']['n_tramas']})")
        if res["melodias"]:
            res["veredicto"] += (f" + MELODÍA "
                f"({res['melodias'][0]['n_notas']} nota"
                f"s)")
    elif es_datos and res["avisos_datos"] and not (
        "funcube" in res or "tmicrosat" in res):
        res["veredicto"] = ("SIN DECODIFICAR: falta la "
            "IQ o falló el proceso (mira los avisos)")
    elif res.get("kostka") and kostka_pase.veredicto(
        res["kostka"]):
        res["veredicto"] = kostka_pase.veredicto(
            res["kostka"])
    elif res["sstv"]:
        mj = max(res["sstv"], key=lambda r: r["pct"])
        res["veredicto"] = (f"SSTV RECIBIDA "
            f"({mj['clase']}, {mj['lineas_ok']}/240 "
            f"líneas)")
    elif res["melodias"]:
        res["veredicto"] = (f"MELODÍA DE BALIZA "
            f"RECIBIDA "
            f"({res['melodias'][0]['n_notas']} notas)")
    elif res["cw_deriva"]:
        res["veredicto"] = ("BALIZA CW RECIBIDA (tono "
            "con deriva, lectura tentativa)")
    elif fuertes:
        res[
            "veredicto"
          ] = "POSIBLE TRAMA DIGITAL: revisar"
    elif res["cw"]["analisis"]:
        res[
            "veredicto"
          ] = "CW analizado (lectura tentativa)"
    elif res["cw"]["candidatos"]:
        res[
            "veredicto"
          ] = "INDICIOS: tonos intermitentes por revisar"
    elif res["fm"]["episodios"]:
        res["veredicto"] = ("SEÑAL FM PRESENTE (tono o "
            "portadora, sin melodía ni datos "
            "reconocibles)")
    else:
        res["veredicto"] = "SIN RESULTADOS"
    if res.get("kostka"):
        try:
            rep = kostka_pase.crear_reporte(res,
                res_dir / "reporte_KOSTKA")
            if rep:
                res["kostka"]["reporte"] = _rel(rep)
        except Exception as e:
            log(f"Reporte KOSTKA: error {e}")
    res["resumen_md"] = _resumen(res, perfil)
    (res_dir / "resumen.md").write_text(res["resumen_md"],
        encoding="utf-8")
    if not (carpeta / "notas.md").exists():
        (carpeta / "notas.md").write_text(f"# {nombre} "
            f"· {loc0:%Y-%m-%d %H:%M}\n\nRadio: "
            f"{res['estacion']['radio']}\nAntena: "
            f"{res['estacion']['antena']}\n\n## Notas\n"
            f"\n", encoding="utf-8")
    (carpeta / "resultado.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False),
        encoding="utf-8")
    _registrar(res, loc0, utc0)
    progreso(1.0, "Listo")
    log("Veredicto: " + res["veredicto"])
    return res
```

### \_resumen

Arma el resumen en Markdown.

```python
def _resumen(r, p):
    L = [f"# {r['nombre']} · "
        f"{r['inicio_local'][:16].replace('T', ' ')} lo"
        f"cal", "", f"**Veredicto: {r['veredicto']}**",
        "", "## Captura", f"- Estación: "
        f"{p['indicativo']} · {C.grid_publico(p)} · "
        f"radio {r['estacion']['radio']} · antena "
        f"{r['estacion']['antena']}", f"- Audio: "
        f"`{Path(r['audio']).name}` "
        f"({r['niveles']['duracion_s']} s, pico "
        f"{r['niveles']['pico_dbfs']} dBFS, RMS "
        f"{r['niveles']['rms_dbfs']} dBFS)",
        f"- Inicio UTC: {r['inicio_utc'][:19]} "
        f"({r['fuente_hora']})",
        *([f"- ⚠ {r['aviso_hora']}"]
          if r.get("aviso_hora") else []),
        f"- Sintonía: {r['freq_mhz']:.4f} MHz",
        f"- Elevación máxima durante la grabación: "
        f"{r['elev_max']}°" + ("" if r["visible"]
          else " (BAJO EL HORIZONTE)"), "",
        "## Imágenes SSTV"]
    L += [f"- #{s['n']}: {s['lineas_ok']}/240 líneas "
        f"claras ({s['clase']}) · "
        f"{s['utc_ini'][11:19]}–{s['utc_fin'][11:19]} "
        f"UTC · elevación "
        f"{s['elev_ini']}°→{s['elev_fin']}°"
        for s in r["sstv"]] or ["- ninguna"]
    L += ["", "## Melodías de baliza"] + [f"- #{m['n']}:"
        f" {m['n_notas']} notas ({m['alturas']} "
        f"alturas)"
        f"{' · SEÑAL DÉBIL (detección sensible)'
            if str(m.get('sensibilidad','')).startswith(
                'alta') else ''}"
        f"{' · demodulada del IQ' if m.get('origen') ==
            'iq' else ''}"
        f" · {m['utc_ini'][11:19]} UTC · elevación "
        f"{m['elev']}° · audio limpio "
        f"`{Path(m['archivos']['limpia_mp3']).name}`"
        for m in r.get("melodias", [])] or ["- ninguna"]
    L += ["", "## CW con deriva (tono que se desplaza "
        "por el audio)"] + [f"- #{g['n']}: "
        f"{g['t0']:.0f}–{g['t1']:.0f} s · "
        f"{g['utc_ini'][11:19]} UTC · elevación "
        f"{g['elev']}° · tono "
        f"{g['f_ini']}→{g['f_fin']} Hz · ~{g['wpm']} "
        f"ppm · lectura TENTATIVA: `{g['texto']}` · "
        f"audio a tono fijo "
        f"`{Path(g['archivos']['tono_fijo_mp3']).name}`"
        for g in r.get("cw_deriva", [])] or ["- ninguna"]
    L += ["", "## CW"]
    if r["cw"]["analisis"]:
        a = r["cw"]["analisis"]
        L.append(f"- {a['freq']:.0f} Hz · {a['marcas']} "
            f"marcas · ~{a['wpm']} ppm · lectura "
            f"TENTATIVA: `{a['texto']}` (confianza "
            f"{a['confianza']})")
    else:
        L += [f"- candidato {c['freq']:.0f} Hz (puntaje "
            f"{c['puntaje']}, {c['marcas']} marcas)"
            for c in r["cw"]["candidatos"]] or [
            "- ninguno"]
    fm = r.get("fm") or {}
    if fm:
        L += ["", "## Tu sintonía frente al Doppler "
            "(radio FM sin corrección)"]
        vs = fm.get("ventana_sintonia") or []
        L += [f"- El satélite estuvo dentro de ±5 kHz "
            f"de {r['freq_mhz']:.4f} MHz solo en "
            f"{a:.0f}–{b:.0f} s (elevación hasta "
            f"{e}°). Fuera de ese tramo su señal "
            f"quedaba fuera del filtro del radio salvo "
            f"que resintonizaras a mano." for a, b,
            e in vs] or ["- El satélite no llegó a "
            "estar dentro de ±5 kHz de tu sintonía (si "
            "seguiste el Doppler a mano, ignora esto)."]
        L += [f"- Portadora FM presente "
            f"{e['t0']:.0f}–{e['t1']:.0f} s (ruido "
            f"−{e['caida_db']} dB)"
            + (f", tono fijo {e['tono_hz']} Hz"
              + (f" con {e['armonicos']} armónico(s)"
                if e["armonicos"] else "") if e["tono_hz"]
              else "") + ". Es una señal en el audio, no "
            "necesariamente del satélite."
            for e in fm.get("episodios", [])]
    L += ["",
        "## Otros satélites cerca de la sintonía"] + [
        f"- {v['nombre']} ({v['norad']}) {v['mhz']} MHz "
        f"{v['modo']}: máx {v['elev_max']}° desfase "
        f"{v['desfase_khz']:+} kHz" for v in r["vecinos"]]
    if not r["vecinos"]:
        L.append("- ninguno")
    if r["digital"]:
        L += ["", "## Decodificación digital",
            "| perfil | tramas | fuertes | controles de "
            "ruido |", "|---|---|---|---|"]
        L += [f"| {k} | {v['tramas']} | "
            f"{len(v['fuertes'])} | {v['controles']} |"
            for k, v in r["digital"].items()]
    L += ["", "Nota: una trama AX.25 corta sin "
        "indicativo legible casi siempre es un falso "
        "positivo del ruido."]
    if r.get("kostka"):
        L += kostka_pase.resumen_md(r["kostka"])
    for titulo, lineas, ok in informe.hallazgos(r, "es"):
        if titulo.startswith(("Telemetría AO-73",
              "Tramas de T.MicroSat")):
            L += ["", f"## {titulo}"] + [f"- {x}"
                for x in lineas]
    L += [f"- ⚠ {a}" for a in r.get("avisos_datos", [])]
    return "\n".join(L) + "\n"
```

### \_registrar

Añade o reemplaza la fila de la captura en el registro CSV.

```python
def _registrar(r, loc0, utc0):
    cab = ["fecha_local", "hora_local", "hora_utc",
        "satelite", "norad", "sintonia_mhz", "elev_max",
        "duracion_s", "veredicto", "carpeta"]
    filas = []
    if C.REGISTRO.exists():
        with open(C.REGISTRO, encoding="utf-8-sig",
            newline="") as fh:
            filas = [f for f in csv.reader(fh,
                  delimiter=";")][1:]
    # reanalizar reemplaza la fila, no la duplica
    filas = [f for f in filas if f and f[-1] != r["id"]]
    filas.append([f"{loc0:%Y-%m-%d}", f"{loc0:%H:%M:%S}",
          f"{utc0:%H:%M:%S}", r["nombre"], r["norad"],
          f"{r['freq_mhz']:.4f}", r["elev_max"],
          round(r["niveles"]["duracion_s"]),
          r["veredicto"], r["id"]])
    with open(C.REGISTRO, "w", newline="",
        encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(cab)
        w.writerows([C.celda_csv(v) for v in f]
            for f in filas)
```

### listar

Lee todas las capturas para el diario.

```python
def listar():
    out = []
    for p in sorted(C.CAPTURAS.glob("*/resultado.json"),
        reverse=True):
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
            out.append({"id": r["id"],
                  "nombre": r["nombre"],
                  "inicio_local": r["inicio_local"],
                  "elev_max": r["elev_max"],
                  "veredicto": r["veredicto"],
                  "sstv": len(r["sstv"]),
                  "norad": r["norad"]})
        except Exception:
            pass
    return out
```

## radiopases/cw.py

Morse de tono fijo.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Deteccion de balizas CW (morse): tono estrecho que
se enciende y apaga. Limpieza del audio y lectura
tentativa."""
import wave
import numpy as np
from scipy.signal import (butter, hilbert, sosfiltfilt,
    spectrogram)

FS = 48000
MORSE = {".-": "A", "-...": "B", "-.-.": "C", "-..": "D",
    ".": "E", "..-.": "F", "--.": "G", "....": "H",
    "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P",
    "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z", "-----": "0", ".----": "1",
    "..---": "2", "...--": "3", "....-": "4",
    ".....": "5", "-....": "6", "--...": "7",
    "---..": "8", "----.": "9", "/": "/", "-..-.": "/",
    "..--..": "?"}
```

### detectar

Candidatos a tono manipulado en frecuencia fija.

```python
def detectar(x, fmin=300, fmax=3200, umbral=16.0,
    min_seg=15.0):
    """Busca un tono que aparece a rafagas. Devuelve
    lista de {freq, razon, duty, t0, t1}. Los ruidos
    de banda ancha y las lineas fijas del equipo
    (siempre encendidas) no cuentan: se exige que el
    tono se destaque solo a ratos."""
    if len(x) < FS * 8:
        return []
    f, t, S = spectrogram(x, FS, nperseg=8192,
        noverlap=6144, mode="psd")
    b = (f >= fmin) & (f <= fmax)
    f = f[b]
    S = S[b].T + 1e-20
    med = np.median(S, 0); p99 = np.percentile(S, 99, 0)
    r = p99 / med
    # contraste local: el pico debe superar a sus vecinos
    k = 12
    vec = np.array([np.median(np.r_[r[max(0, i - k):max(0,
                i - 2)], r[i + 3:i + k + 1]]) if i > 2
          else np.median(r[3:k]) for i in range(len(r))])
    puntaje = r / np.maximum(vec, 1e-9)
    out = []
    for i in np.argsort(-puntaje)[:6]:
        if r[i] < umbral or puntaje[i] < 2.0:
            continue
        if any(abs(f[i] - o["freq"]) < 60 for o in out):
            continue
        # la rafaga debe estar encendida solo una parte
        # del tiempo (no portadora continua)
        on = S[:, i] > med[i] * 8
        duty = float(on.mean())
        if not (0.01 <= duty <= 0.7):
            continue
        # afinar frecuencia
        fi = int(np.argmax(S[:,
                max(0, i - 2):i + 3].sum(0))) + max(0,
            i - 2)
        out.append({"freq": float(round(f[fi], 1)),
              "razon": float(round(r[i], 1)),
              "duty": round(duty, 3)})
    return out[:3]
```

### envolvente

Filtro estrecho y envolvente del tono.

```python
def envolvente(x, f0, ancho=18, ms=10):
    y = sosfiltfilt(butter(4, [f0 - ancho, f0 + ancho],
          "band", fs=FS, output="sos"), x)
    h = int(FS * 0.022)
    e = np.convolve(np.abs(hilbert(y)), np.ones(h) / h,
        "same")
    return y, e
```

### \_refer

Envolvente del ruido en una frecuencia vecina.

```python
def _refer(x, f0, desp):
    s = sosfiltfilt(butter(4,
          [f0 + desp - 15, f0 + desp + 15], "band", fs=FS,
          output="sos"), x)
    h = int(FS * 0.022)
    return np.convolve(np.abs(hilbert(s)), np.ones(h) / h,
        "same")
```

### compuerta

Resta el ruido y abre el audio solo cuando hay señal.

```python
def compuerta(x, f0, k=1.6):
    """Filtro estrecho + compuerta de ruido. Conserva
    la senal real (no sintetiza). Devuelve (audio,
    puerta, d, umbral)."""
    y, e = envolvente(x, f0)
    ruido = (_refer(x, f0, 75) + _refer(x, f0, -75)) / 2
    d = np.clip(e - ruido, 0, None)
    th = k * np.percentile(d, 90) * 0.6
    h = int(FS * 0.006)
    g = np.clip((d - th) / (th * 0.8 + 1e-12), 0, 1)
    g = np.convolve(g, np.ones(h) / h, "same")
    out = y * g
    pico = np.percentile(np.abs(out), 99.9)
    out = np.clip(out * 0.9 / (pico + 1e-12), -0.95, 0.95)
    return out, g, d, th
```

### guardar\_wav

Escribe un WAV mono de 16 bits.

```python
def guardar_wav(audio, ruta):
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes((audio * 32767).astype(
              "<i2").tobytes())
```

### marcas

Convierte la compuerta en marcas con inicio y duración.

```python
def marcas(g, d, th, fs_env=FS):
    """Marcas (inicio_s, duracion_s) a partir de la
    compuerta."""
    on = g > 0.5; res = []; i = 0; n = len(on)
    paso = 100; sub = on[::fs_env // paso]
    while i < len(sub):
        if sub[i]:
            j = i
            while j < len(sub) and sub[j]:
                j += 1
            if (j - i) >= 5:                    # >= 50 ms
                res.append((i / paso, (j - i) / paso))
            i = j
        else:
            i += 1
    return res
```

### leer\_morse

Lectura tentativa con velocidad y confianza.

```python
def leer_morse(ms):
    """Lectura TENTATIVA: agrupa las marcas en puntos y
    rayas. Devuelve dict con texto, wpm y confianza."""
    if len(ms) < 6:
        return {"texto": "", "wpm": None,
            "confianza": 0.0, "marcas": len(ms),
            "puntos_ms": None}
    dur = np.array([d for _, d in ms])
    cortas = dur[dur <= np.percentile(dur, 60)]
    punto = float(np.median(cortas)) if len(
        cortas) else float(np.median(dur))
    punto = min(max(punto, 0.06), 0.25)
    texto = []; letra = ""; claras = 0
    for i, (t, d) in enumerate(ms):
        r = d / punto
        if r < 1.8:
            letra += "."; claras += abs(r - 1) < 0.5
        else:
            letra += "-"; claras += abs(r - 3) < 0.9
        gap = (ms[i + 1][0]
            - (t + d)) / punto if i + 1 < len(ms) else 99
        if gap > 2.2:
            texto.append(MORSE.get(letra, "?"))
            letra = ""
            if gap > 5.5:
                texto.append(" ")
    letras = "".join(texto).strip()
    reconocidas = sum(c not in "? "
        for c in letras) / max(len([c for c in letras
            if c != " "]), 1)
    ls = [c for c in letras if c not in " ?"]
    # el ruido da casi solo E, T, I
    comunes = sum(c in "ETI" for c in ls) / max(len(ls),
        1)
    diversidad = min(1.0, len(set(ls)) / max(len(ls),
          1) * 1.6) * (1.0 if comunes < 0.4 else 0.4)
    conf = float(claras / len(ms)
        * reconocidas) * diversidad
    return {"texto": letras, "wpm": round(1.2 / punto, 1),
        "confianza": round(conf, 2), "marcas": len(ms),
        "puntos_ms": round(punto * 1000)}
```

### analizar

Limpia y lee un tono dado.

```python
def analizar(x, f0):
    audio, g, d, th = compuerta(x, f0)
    ms = marcas(g, d, th)
    r = leer_morse(ms)
    r.update({"freq": f0,
          "apertura_pct": round(float((g > 0.5).mean()
              * 100), 1),
          "lista_marcas": [(round(a, 2), round(b, 2))
            for a, b in ms][:400]})
    return audio, r
```

### buscar

Analiza los candidatos y los puntúa.

```python
def buscar(x, forzar_freq=None):
    """Detecta candidatos y los puntua con la
    regularidad del manipulado (marcas de 50-600 ms,
    una mayoria de puntos). Devuelve [(puntaje,
    audio_limpio, resultado)] ordenado. Con
    forzar_freq analiza solo esa frecuencia."""
    cands = [{"freq": float(forzar_freq), "razon": 0,
          "duty": 0}] if forzar_freq else detectar(x)
    out = []
    for c in cands:
        a, r = analizar(x, c["freq"])
        ms = r["lista_marcas"]
        if len(ms) < (6 if forzar_freq else 8):
            continue
        dur = np.array([d for _, d in ms])
        plaus = float(((dur >= 0.05)
              & (dur <= 0.6)).mean())
        gaps = np.array([ms[i + 1][0]
              - (ms[i][0] + ms[i][1])
              for i in range(len(ms) - 1)]) if len(
            ms) > 1 else np.array([1.0])
        # en morse real hay muchos huecos de 1 unidad
        cortos = float((gaps < 0.35).mean())
        puntaje = len(ms) * plaus * (0.3 + cortos) * (0.3
            + r["confianza"])
        r.update({"razon": c["razon"], "duty": c["duty"],
              "plausibles": round(plaus, 2),
              "huecos_cortos": round(cortos, 2),
              "puntaje": round(puntaje, 1)})
        out.append((puntaje, a, r))
    out.sort(key=lambda t: -t[0])
    return out
```

## radiopases/cwglide.py

Morse cuyo tono se desplaza.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Baliza CW con deriva: la portadora manipulada
(morse) se desplaza por el audio porque la sintonia
no sigue el Doppler (o porque se mueve la perilla).
cw.py busca un tono fijo y no la ve. Aqui se buscan
rampas de tono (suma de energia a lo largo de rectas
en el espectrograma), se sigue la cresta, se lee el
morse de su envolvente y se puede bajar el tono a
una frecuencia fija. Solo desplaza y filtra: no
sintetiza nada."""
import numpy as np
from scipy.signal import (stft, butter, sosfiltfilt,
    hilbert)
from .cw import MORSE, FS

# 23 Hz por bin, 10 ms por cuadro
NPERSEG, HOP = 2048, 480
DT = HOP / FS
FMIN, FMAX = 350, 2800
```

### \_stft

Espectrograma limitado a la banda de interés.

```python
def _stft(x):
    f, t, Z = stft(x, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP, padded=False)
    b = (f >= FMIN - 150) & (f <= FMAX + 150)
    return f[b], t, np.abs(Z[b])
```

### \_blanquear

Quita el fondo por frecuencia y por instante.

```python
def _blanquear(A, f):
    """Log-espectro menos su fondo por frecuencia
    (lineas fijas del equipo) y por cuadro; fuera de
    FMIN..FMAX vale 0."""
    L = np.log(A + 1e-9)
    L = L - np.median(L, 1, keepdims=True)
    L = L - np.median(L, 0, keepdims=True)
    L = np.clip(L, 0, None)
    L[(f < FMIN) | (f > FMAX)] = 0
    return L
```

### \_rampas

Busca la recta con más energía en una ventana.

```python
def _rampas(L, f, i0, i1, pend=np.arange(-150, 151, 5)):
    """Mejor recta (f0, pendiente Hz/s) en la ventana
    por suma de energia blanqueada. Devuelve (z,
    f_ini, pendiente)."""
    seg = L[:, i0:i1]
    nb, n = seg.shape
    df = f[1] - f[0]
    tt = np.arange(n) * DT
    fr = np.arange(nb)
    mejor = (-1e9, 0, 0); pun = []
    for s in pend:
        idx = fr[:, None] + np.round(s * tt[None, :]
            / df).astype(int)
        ok = (idx >= 0) & (idx < nb)
        v = np.where(ok, seg[np.clip(idx, 0, nb - 1),
              np.arange(n)[None, :]], 0).sum(1) / n
        v = np.where(ok.mean(1) >= 0.9, v, 0)
        j = int(v.argmax()); pun.append(v[j])
        if v[j] > mejor[0]: mejor = (v[j], j, s)
    pun = np.array(pun)
    z = (mejor[0] - np.median(pun)) / (
        np.median(np.abs(pun - np.median(pun))) * 1.4826
        + 1e-9)
    return float(z), float(f[mejor[1]]), float(mejor[2])
```

### \_cresta\_en\_banda

Sigue la cresta cerca de la recta con Viterbi.

```python
def _cresta_en_banda(L, f, i0, i1, f_ini, pend,
    ancho=90.0, paso=2, pen=0.2):
    """Viterbi de la cresta dentro de +-ancho Hz de la
    recta hallada."""
    n = i1 - i0
    tt = np.arange(n) * DT
    centro = f_ini + pend * tt
    k = np.arange(len(f))
    mask = np.abs(f[:, None] - centro[None, :]) <= ancho
    S = np.where(mask, L[:, i0:i1], -1e3)
    nb = len(f)
    C = np.empty_like(S)
    P = np.zeros(S.shape, np.int32)
    C[:, 0] = S[:, 0]
    for i in range(1, n):
        best = np.full(nb, -1e18); arg = k.copy()
        for d in range(-paso, paso + 1):
            sh = np.roll(C[:, i - 1], d)
            if d > 0: sh[:d] = -1e18
            if d < 0: sh[d:] = -1e18
            sh = sh - pen * abs(d)
            m = sh > best
            best = np.where(m, sh, best)
            arg = np.where(m, k - d, arg)
        C[:, i] = best + S[:, i]; P[:, i] = arg
    j = int(C[:, -1].argmax())
    path = np.empty(n, np.int32)
    path[-1] = j
    for i in range(n - 1, 0, -1):
        j = P[j, i]; path[i - 1] = j
    return path
```

### \_env\_db

Envolvente en dB a lo largo de la trayectoria.

```python
def _env_db(A, path, i0):
    e = np.array([A[max(p - 1, 0):p + 2, i0 + i].max()
          for i, p in enumerate(path)])
    return 20 * np.log10((e + 1e-12)
        / (np.median(e) + 1e-12))
```

### \_leer

Umbral, marcas y texto morse.

```python
def _leer(e_db):
    """Umbral entre nivel bajo y alto -> marcas ->
    puntos/rayas -> texto. Devuelve (texto,
    marcas[(t0,dur)], wpm)."""
    e = np.convolve(e_db, np.ones(3) / 3, "same")
    lo, hi = np.percentile(e, 25), np.percentile(e, 90)
    on = e > (lo + hi) / 2
    runs = []; s = on[0]; n = 0; a = 0
    for i, v in enumerate(on):
        if v == s: n += 1
        else:
            runs.append((s, n * DT, a * DT))
            a = i
            s = v
            n = 1
    runs.append((s, n * DT, a * DT))
    marcas = [(a, d) for s_, d,
        a in runs if s_ and d >= 0.03]
    if len(marcas) < 6:
        return "", marcas, None
    dur = np.array([d for _, d in marcas])
    punto = float(np.median(dur[dur <= np.percentile(dur,
              60)]))
    punto = min(max(punto, 0.04), 0.25)
    txt = ""; cur = ""
    for s_, d, a in runs:
        if d < 0.03: continue
        if s_: cur += "." if d < 2.0 * punto else "-"
        elif d >= 2.0 * punto:
            if cur: txt += MORSE.get(cur, "?"); cur = ""
            if d > 4.3 * punto: txt += " "
    if cur: txt += MORSE.get(cur, "?")
    return txt.strip(), marcas, round(1.2 / punto, 1)
```

### \_manipulado

Decide si la envolvente parece morse.

```python
def _manipulado(marcas, e_db):
    """Morse real: muchas marcas de 40-600 ms, el tono
    sube del ruido y esta encendido solo parte del
    tiempo."""
    if len(marcas) < 12: return False
    d = np.array([m[1] for m in marcas])
    ok = float(((d >= 0.04) & (d <= 0.6)).mean())
    lo, hi = np.percentile(e_db, 25), np.percentile(e_db,
        90)
    duty = float((e_db > (lo + hi) / 2).mean())
    return ok > 0.8 and (hi
        - lo) > 12 and 0.15 < duty < 0.75
```

### buscar

Encuentra y lee balizas cuyo tono deriva.

```python
def buscar(x, ventana=10.0, paso_s=5.0, z_min=2.5,
    mov_min=40.0):
    """Lista de balizas CW cuyo tono deriva:
    {t0,t1,texto,marcas,wpm,f_ini,f_fin,\
contraste_db,_traza}.
    Si el tono es fijo, lo cubre cw.py."""
    if len(x) < FS * 10: return []
    f, t, A = _stft(x)
    L = _blanquear(A, f)
    n = A.shape[1]
    w = int(ventana / DT)
    st = int(paso_s / DT)
    hits = []
    for i0 in range(0, max(n - w // 2, 1), st):
        i1 = min(i0 + w, n)
        if i1 - i0 < w // 2: break
        z, f0, s = _rampas(L, f, i0, i1)
        if z < z_min or abs(s) * (i1 - i0) * DT < mov_min:
            continue
        path = _cresta_en_banda(L, f, i0, i1, f0, s)
        e = _env_db(A, path, i0)
        txt, marcas, wpm = _leer(e)
        if _manipulado(marcas, e): hits.append((i0, i1))
    res = []; g = []
    for h in hits:
        if g and h[0] <= g[-1][1]:
            g.append((g[-1][0], max(g[-1][1], h[1])))
        else: g.append(h)
    # fusionar ventanas contiguas
    fus = []
    for a, b in g:
        if fus and a <= fus[-1][1]:
            fus[-1] = (fus[-1][0], max(fus[-1][1], b))
        else: fus.append((a, b))
    w5 = int(5.0 / DT)
    for a, b in fus:
        # el tono puede reajustarse (cambio de sintonia):
        # se ajusta una recta cada 5 s y se pega la
        # envolvente de todos los tramos
        e_all = []; traza_t = []; traza_f = []; cont = []
        for i0 in range(a, b, w5):
            i1 = min(i0 + w5, n)
            if i1 - i0 < w5 // 2: break
            z, f0, s = _rampas(L, f, i0, i1)
            path = _cresta_en_banda(L, f, i0, i1, f0, s)
            e = _env_db(A, path, i0)
            e_all.append(e)
            traza_t.append(t[i0:i1])
            traza_f.append(f[path])
            cont.append(float(np.percentile(e,
                    90) - np.percentile(e, 25)))
        e_all = np.concatenate(e_all)
        tt = np.concatenate(traza_t)
        ff = np.concatenate(traza_f)
        txt, marcas, wpm = _leer(e_all)
        ls = [c for c in txt if c not in " ?"]
        # el ruido solo da E, T, I, N: se exige variedad
        # de letras y un contraste claro en algun tramo
        if max(cont) < 12 or len(set(ls)) < 5 or sum(c
            in "ETIN" for c in ls) > 0.65 * max(len(ls),
            1):
            continue
        res.append({"t0": round(float(t[a]), 1),
              "t1": round(float(tt[-1]), 1), "texto": txt,
              "marcas": len(marcas), "wpm": wpm,
              "f_ini": round(float(ff[:5].mean())),
              "f_fin": round(float(ff[-5:].mean())),
              "contraste_db": round(float(max(cont)), 1),
              "_traza": (tt, ff)})
    return res
```

### bajar\_tono

Desplaza el tono a una frecuencia fija y filtra.

```python
def bajar_tono(x, traza, t0, t1, f_fijo=700.0,
    ancho=60.0):
    """Mezcla el tono que deriva hasta f_fijo (solo
    cambio de frecuencia) y lo filtra. Devuelve
    audio float mono en [-1,1]."""
    tt, ff = traza
    a = int(t0 * FS)
    b = int(t1 * FS)
    ts = np.arange(a, b) / FS
    fi = np.interp(ts, tt, ff)
    h = int(0.3 * FS)
    fi = np.convolve(np.pad(fi, h, mode="edge"),
        np.ones(h) / h, "same")[h:-h]
    ph = 2 * np.pi * np.cumsum(fi - f_fijo) / FS
    y = np.real(hilbert(x[a:b]) * np.exp(-1j * ph))
    y = sosfiltfilt(butter(4,
          [f_fijo - ancho, f_fijo + ancho], "band", fs=FS,
          output="sos"), y)
    return y / (np.percentile(np.abs(y),
          99.9) + 1e-12) * 0.9
```

## radiopases/sstv.py

SSTV Robot 36.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Deteccion y decodificacion automatica de imagenes
SSTV Robot 36 (ISS / ARISS) desde el audio de un
radio FM.

Robot 36: 240 lineas de 150 ms. Cada linea:
sincronismo 9 ms a 1200 Hz, porche 3 ms a 1500 Hz,
luminancia 88 ms (1500 Hz = negro, 2300 Hz =
blanco), separador 4,5 ms (1500 Hz en lineas pares,
2300 Hz en impares), porche 1,5 ms a 1900 Hz y croma
44 ms (R-Y en pares, B-Y en impares)."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter
from scipy.signal import butter, hilbert, sosfiltfilt

FS = 48000
T_SYNC, T_PORCH, T_Y, T_SEP, T_PORCH2, T_C = (0.009,
    0.003, 0.088, 0.0045, 0.0015, 0.044)
LINEAS, P_NOM = 240, 0.150
_SOS = butter(6, [1000, 2600], btype="band", fs=FS,
    output="sos")
```

### frecuencia\_instantanea

Frecuencia del audio muestra a muestra.

```python
def frecuencia_instantanea(x):
    s = sosfiltfilt(_SOS, x)
    z = hilbert(s)
    amp2 = np.abs(z[1:]) ** 2
    fi = np.diff(np.unwrap(np.angle(z))) * FS / (2
        * np.pi)
    k = np.ones(24)
    return np.convolve(fi * amp2, k,
        "same") / (np.convolve(amp2, k, "same") + 1e-20)
```

### \_indicador

Marca dónde hay sincronismo.

```python
def _indicador(fi):
    ind = (fi < 1350).astype("f8"); n = int(T_SYNC * FS)
    return np.convolve(ind, np.ones(n) / n, "same")
```

### \_plegar

Superpone periodos y mide la altura del pico.

```python
def _plegar(ind, periodos, celdas=600):
    t = np.arange(len(ind)) / FS
    mejor = (-1.0, P_NOM, 0, None)
    for P in periodos:
        fase = ((t % P) / P * celdas).astype(int)
        perfil = np.bincount(fase, weights=ind,
            minlength=celdas) / np.maximum(
            np.bincount(fase, minlength=celdas), 1)
        z = (perfil.max() - perfil.mean()) / (perfil.std()
            + 1e-9)
        if z > mejor[0]:
            mejor = (z, P, int(perfil.argmax()), perfil)
    return mejor
```

### ventanas\_z

Puntuación Robot 36 por ventana.

```python
def ventanas_z(x, ventana=12.0, paso=3.0, progreso=None):
    """Puntuacion de 'huella Robot 36' por ventana:
    [(t0, t1, z)]. El ruido da z<3.8; SSTV da
    4.4-4.9."""
    n = len(x) / FS; pts = []; t = 0.0
    periodos = np.linspace(P_NOM - 0.00045,
        P_NOM + 0.00045, 7)
    while t + 4 <= n:
        a = int(t * FS)
        b = min(len(x), int((t + ventana) * FS))
        if b - a < 4 * FS:
            break
        fi = frecuencia_instantanea(x[a:b])
        z = _plegar(_indicador(fi), periodos)[0]
        pts.append((t, t + (b - a) / FS, float(z)))
        if progreso:
            progreso(t / n)
        t += paso
    return pts
```

### detectar

Une las ventanas que superan el umbral.

```python
def detectar(x, ventana=12.0, paso=4.0, umbral=4.2,
    progreso=None):
    """Tramos con la huella del sincronismo de Robot 36
    (pulso de 1200 Hz cada 150 ms). Devuelve [(t0,
    t1, z_max)]."""
    segs = []; actual = None
    for t0, t1, z in ventanas_z(x, ventana, paso,
        progreso):
        if z >= umbral:
            if actual and t0 <= actual[1] + 0.01:
                actual[1] = t1
                actual[2] = max(actual[2], z)
            else:
                actual = [t0, t1, z]; segs.append(actual)
    return [(a, b, c) for a, b, c in segs]
```

### \_muestrear

Promedia la frecuencia en intervalos iguales.

```python
def _muestrear(fi, ta, tb, n):
    bordes = np.linspace(ta, tb, n + 1) * FS
    c = np.concatenate(([0.0], np.cumsum(fi)))
    i0 = np.clip(bordes[:-1].astype(int), 0, len(fi))
    i1 = np.clip(np.maximum(bordes[1:].astype(int),
          i0 + 1), 0, len(fi))
    return (c[i1] - c[i0]) / np.maximum(i1 - i0, 1)
```

### \_a\_nivel

Convierte frecuencia en brillo.

```python
def _a_nivel(f):
    return np.clip((f - 1500) / 800 * 255, 0, 255)
```

### \_calidad\_lineas

Calidad del sincronismo de cada línea.

```python
def _calidad_lineas(fi, t_sync, P):
    n = int((len(fi) / FS - t_sync) / P)
    q = np.zeros(max(n, 0))
    for k in range(n):
        ts = t_sync + k * P
        if ts < 0:
            continue
        s = fi[int(ts * FS):int((ts + T_SYNC) * FS)]
        q[k] = np.mean(s < 1350) if len(s) else 0
    return q
```

### decodificar\_tramo

Reconstruye una imagen.

```python
def decodificar_tramo(x, t0, t1, relleno=1.5):
    """Decodifica UNA imagen cuyo final cae dentro de
    [t0, t1] (segundos del audio). Devuelve dict o
    None."""
    a0 = max(0.0, t0 - relleno)
    a1 = min(len(x) / FS, t1 + relleno)
    xs = x[int(a0 * FS):int(a1 * FS)]
    fi = frecuencia_instantanea(xs)
    z, P, celda, perfil = _plegar(_indicador(fi),
        np.linspace(P_NOM - 0.0004, P_NOM + 0.0004, 81))
    t_sync = (celda + 0.5) / 600 * P - T_SYNC / 2
    q = _calidad_lineas(fi, t_sync, P)
    if len(q) < 20:
        return None
    qs = np.convolve(q, np.ones(5) / 5, "same")
    buenas = np.flatnonzero(qs > 0.4)
    if len(buenas) < 12:
        return None
    n_ult = int(buenas[-1])
    n_pri = max(0, n_ult - LINEAS + 1)
    n_ult = min(n_ult, len(q) - 2)
    Y = np.zeros((LINEAS, 320))
    Cc = np.zeros((LINEAS, 160))
    sep = np.zeros(LINEAS)
    cal = np.zeros(LINEAS)
    for j in range(LINEAS):
        n = n_ult - (LINEAS - 1) + j
        ts = t_sync + n * P
        if n < 0 or ts < 0 or ts + P > len(fi) / FS:
            continue
        Y[j] = _muestrear(fi, ts + T_SYNC + T_PORCH,
            ts + T_SYNC + T_PORCH + T_Y, 320)
        t1_ = ts + T_SYNC + T_PORCH + T_Y
        i0 = int((t1_ + 0.0008) * FS)
        sep[j] = np.median(
            fi[i0:max(int((t1_ + T_SEP - 0.0008) * FS),
                i0 + 1)])
        Cc[j] = _muestrear(fi, t1_ + T_SEP + T_PORCH2,
            t1_ + T_SEP + T_PORCH2 + T_C, 160)
        cal[j] = q[n]
    idx = np.arange(LINEAS)
    score0 = np.sum(cal * (sep - 1900)
        * np.where(idx % 2 == 0, -1, 1))
    par0 = 0 if score0 >= 0 else 1
    Yn = _a_nivel(Y)
    Cn = _a_nivel(Cc)
    rgb = np.zeros((LINEAS, 320, 3))
    for k in range(LINEAS):
        es_ry = (k - par0) % 2 == 0
        otro = k + 1 if k + 1 < LINEAS else k - 1
        ry, by = (Cn[k],
            Cn[otro]) if es_ry else (Cn[otro], Cn[k])
        cr = np.repeat(ry, 2) - 128
        cb = np.repeat(by, 2) - 128
        rgb[k, :, 0] = Yn[k] + 1.402 * cr
        rgb[k, :, 1] = Yn[k] - 0.344 * cb - 0.714 * cr
        rgb[k, :, 2] = Yn[k] + 1.772 * cb
    rgb = np.clip(rgb, 0, 255).astype("u1")
    gris = np.clip(Yn, 0, 255).astype("u1")
    t_fin = a0 + t_sync + (n_ult + 1) * P
    return {"rgb": rgb, "gris": gris, "calidad": cal,
        "periodo_ms": P * 1000, "z": float(z),
        "t_inicio": t_fin - LINEAS * P, "t_fin": t_fin,
        "lineas_ok": int((cal > 0.6).sum()),
        "lineas_parciales": int(((cal > 0.3)
            & (cal <= 0.6)).sum())}
```

### reparar

Interpola líneas dañadas.

```python
def reparar(rgb, calidad, umbral=0.6, maximo=14):
    """Rellena las lineas con mal sincronismo
    interpolando entre las vecinas buenas (solo para
    publicar)."""
    out = rgb.astype("f4")
    buenas = np.flatnonzero(calidad >= umbral)
    n = 0
    for l in np.flatnonzero(calidad < umbral):
        a = buenas[buenas < l]; b = buenas[buenas > l]
        if len(a) and len(b) and b[0] - a[-1] <= maximo:
            w = (l - a[-1]) / (b[0] - a[-1])
            out[l] = (1 - w) * rgb[a[-1]] + w * rgb[b[0]]
            n += 1
    return out.clip(0, 255).astype("u1"), n
```

### mejorar\_color

Filtra la imagen en color.

```python
def mejorar_color(rgb_rep):
    """Mediana en la luminancia y suavizado de la croma
    (el color de SSTV llega con mas ruido que el
    brillo)."""
    im = Image.fromarray(
        np.array(Image.fromarray(rgb_rep).resize((960,
              720), Image.NEAREST))).convert("YCbCr")
    a = np.array(im).astype("f4")
    a[..., 0] = median_filter(a[..., 0], size=(3, 3))
    for c in (1, 2):
        a[..., c] = gaussian_filter(median_filter(a[...,
                c], size=(9, 5)), (2, 1.5))
    a[..., 0] = np.clip((a[..., 0] - 12) * 1.08, 0, 255)
    return np.array(Image.fromarray(a.clip(0,
            255).astype("u1"), "YCbCr").convert("RGB"))
```

### mejorar\_gris

Filtra la imagen en blanco y negro.

```python
def mejorar_gris(gris):
    g = np.array(Image.fromarray(gris).resize((960, 720),
          Image.NEAREST)).astype("f4")
    b = gaussian_filter(median_filter(g, size=(3, 9)),
        (3, 2.0))
    lo, hi = np.percentile(b, 3), np.percentile(b, 99.7)
    return (np.clip((b - lo) / (hi - lo + 1e-6), 0,
          1) * 255).astype("u1")
```

### guardar\_imagenes

Guarda las versiones de la imagen.

```python
def guardar_imagenes(res, carpeta, prefijo):
    """Escribe PNG: original 640x480 (para ARISS),
    color grande, gris, reparada, mejorada. Devuelve
    rutas y metricas."""
    carpeta.mkdir(parents=True, exist_ok=True)
    rgb, cal = res["rgb"], res["calidad"]
    big = lambda a: Image.fromarray(a).resize((960, 720),
        Image.NEAREST)
    rep, nrep = reparar(rgb, cal)
    pct = res["lineas_ok"] / LINEAS
    f = {"original_640": carpeta
        / f"{prefijo}_original_640x480.png",
        "color": carpeta / f"{prefijo}_color.png",
        "gris": carpeta / f"{prefijo}_gris.png",
        "reparada_640": carpeta
        / f"{prefijo}_reparada_640x480.png",
        "mejorada_640": carpeta
        / f"{prefijo}_mejorada_640x480.png"}
    Image.fromarray(rgb).resize((640, 480),
        Image.LANCZOS).save(f["original_640"])
    big(rgb).save(f["color"])
    big(res["gris"]).save(f["gris"])
    Image.fromarray(rep).resize((640, 480),
        Image.LANCZOS).save(f["reparada_640"])
    if pct >= 0.5:
        Image.fromarray(mejorar_color(rep)).resize((640,
              480), Image.LANCZOS).save(f["mejorada_640"])
        f["publicar"] = f["mejorada_640"]
    # senal debil: el color es ruido; se publica en blanco
    # y negro filtrado
    else:
        Image.fromarray(mejorar_gris(res["gris"])).resize(
            (640, 480), Image.LANCZOS).save(
            f["mejorada_640"])
        f["publicar"] = f["mejorada_640"]
    np.save(carpeta / f"{prefijo}_calidad.npy", cal)
    return {k: str(v) for k, v in f.items()}, nrep
```

### clasificar

Clase según la fracción de líneas claras.

```python
def clasificar(pct):
    if pct >= 0.85: return "casi completa"
    if pct >= 0.5: return "parcial"
    return "debil"
```

## radiopases/melodia.py

Melodías de baliza: detección y limpieza.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Melodias de baliza (secuencias de notas cortas, p.
ej. Replicator-2): deteccion, recorte, limpieza y
espectrograma. No sintetiza nada: solo filtra, resta
ruido y amplifica el audio recibido."""
import subprocess, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.ndimage import (uniform_filter,
    uniform_filter1d, median_filter)
from scipy.signal import stft, istft, butter, sosfiltfilt
from . import config as C

FS = 48000
FMIN, FMAX = 280, 2600
# 85 ms de ventana, 10,7 ms de paso
NPERSEG, HOP = 4096, 512
```

### \_picos

Pico más destacado de cada instante.

```python
def _picos(x):
    """Por cuadro: frecuencia del pico mas prominente
    en FMIN..FMAX y su prominencia (dB sobre la
    mediana local)."""
    f, t, Z = stft(x, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP, padded=False)
    P = np.abs(Z) ** 2 + 1e-18
    b = (f >= FMIN) & (f <= FMAX)
    fb = f[b]
    Pb = 10 * np.log10(P[b])
    # ~ +-1,3 kHz... (61 bins * 11,7 Hz = 715 Hz)
    fondo = median_filter(Pb, size=(61, 1))
    prom = Pb - fondo; k = prom.argmax(0)
    return t, fb[k], prom[k, np.arange(len(t))]
```

### \_artefacto

Reconoce falsas melodías.

```python
def _artefacto(g):
    """True si el grupo de notas NO es una melodia:
    barrido monotono (tono que sube o baja, p. ej.
    una portadora fija vista a traves de la
    correccion Doppler), escalones periodicos
    (Doppler por software cada 2 s) o una sola
    altura dominante (portadora con parpadeo)."""
    hz = [h for *_, h in g]; n = len(hz)
    # una melodia recorre al menos ~4-5 semitonos; una
    # portadora con deriva no
    if 12 * np.log2(max(hz) / min(hz)) < 4.5:
        return True
    pasos = [np.sign(hz[i + 1] - hz[i])
        for i in range(n - 1) if hz[i + 1] != hz[i]]
    if len(pasos) >= 3 and abs(sum(pasos)) >= 0.8 * len(
        pasos):
        return True
    if n >= 6 and max(hz.count(h)
        for h in set(hz)) >= 0.6 * n:
        return True
    ini = np.array([a for a, _, _ in g])
    cuentas = np.histogram(np.mod(ini, 2.0), bins=20,
        range=(0, 2.0))[0]
    cuentas = np.r_[cuentas, cuentas[:1]]
    juntas = max(cuentas[i] + cuentas[i + 1]
        for i in range(20))
    # varias notas que empiezan siempre en la misma fase
    # de un ciclo de 2 s
    if n >= 8 and juntas >= 5 and juntas >= 0.15 * n:
        return True
    return False
```

### detectar

Detecta con umbral normal y, si no hay nada, sensible.

```python
def detectar(x, umbral_db=14.0, min_nota=0.10, hueco=2.0,
    min_notas=4, min_alturas=3, relajar=True):
    """Melodias de baliza. Primero con el umbral
    normal; si no hay ninguna, repite con un umbral
    mas bajo (senal debil o al borde del filtro del
    radio) pero con 6 notas minimo. Siempre descarta
    barridos, escalones periodicos y tonos con una
    sola altura."""
    out = _detectar(x, umbral_db, min_nota, hueco,
        min_notas, min_alturas)
    for m in out:
        m["sensibilidad"] = "normal"
    if not out and relajar:
        out = _detectar(x, 10.0, min_nota, hueco, 6,
            min_alturas)
        for m in out:
            m["sensibilidad"] = "alta (senal debil)"
    return out
```

### \_detectar

Forma notas y grupos y aplica los criterios.

```python
def _detectar(x, umbral_db, min_nota, hueco, min_notas,
    min_alturas):
    """Devuelve [{t0,t1,notas:[(t0,t1,hz)], alturas}]
    ordenadas en el tiempo."""
    t, hz, prom = _picos(x); fuerte = prom > umbral_db
    notas = []; i = 0; n = len(t)
    while i < n:
        if not fuerte[i]:
            i += 1; continue
        j = i
        # misma altura (< ~3 %)
        while j + 1 < n and fuerte[j + 1] and abs(
            np.log2(hz[j + 1] / hz[i])) < 0.05:
            j += 1
        dur = t[j] - t[i] + HOP / FS
        # tonos fijos > 2,5 s son portadoras/equipo, no
        # notas
        if min_nota <= dur <= 2.5:
            notas.append((float(t[i]),
                  float(t[j] + HOP / FS),
                  float(np.median(hz[i:j + 1]))))
        i = j + 1
    grupos = []; cur = []
    for nt in notas:
        if cur and nt[0] - cur[-1][1] > hueco:
            grupos.append(cur); cur = []
        cur.append(nt)
    if cur:
        grupos.append(cur)
    out = []
    for g in grupos:
        # pitidos agudos sueltos (restos de otra senal) no
        # deben tumbar una melodia
        bajas = [n_ for n_ in g if n_[2] <= 1300]
        # si los agudos son pocos se descartan; si son
        # muchos (voz, datos, SSTV) el grupo se rechaza
        if len(bajas) >= 0.75 * len(g) and bajas:
            g = bajas
        alturas = len({int(round(12 * np.log2(h / 440.0)))
              for _, _, h in g})
        dur_n = [b - a for a, b, _ in g]
        ritmo = sum(dur_n) / max(g[-1][1] - g[0][0], 1e-6)
        # una melodia de baliza: notas sostenidas (>= 0,2
        # s), poco silencio entre ellas y graves/medias
        # (voz, SSTV y datos dan notas cortas, dispersas o
        # agudas)
        if (len(g) >= min_notas and alturas >= min_alturas
            and np.median(dur_n) >= 0.2 and ritmo >= 0.5
            and max(h for *_, h in g) <= 1300
            and not _artefacto(g)):
            out.append({"t0": round(g[0][0], 2),
                  "t1": round(g[-1][1], 2),
                  "n_notas": len(g), "alturas": alturas,
                  "notas": [(round(a, 2), round(b, 2),
                      round(h)) for a, b, h in g]})
    return out
```

### Datos y nivel de módulo

```python
# 0,25 s de ventana, 20 ms de paso, pico/mediana minimo
IQ_VENTANA, IQ_PASO, IQ_UMBRAL = 12000, 960, 20.0
```

### detectar\_iq

Melodía débil en audio demodulado del IQ.

```python
def detectar_iq(y, min_nota=0.2, hueco=2.0, min_notas=4,
    min_alturas=3):
    """Melodia debil en audio demodulado del IQ
    (300-900 Hz). Ventana larga: gana sensibilidad
    frente a detectar(). El umbral se fijo con
    grabaciones sin melodia (T.MicroSat-1, AO-73,
    KOSTKA y frecuencias vacias): alli no forma
    grupos."""
    n, nf = IQ_VENTANA, 65536
    df = FS / nf
    ban = slice(int(150 / df), int(1400 / df))
    bus = np.arange(int(300 / df), int(900 / df))
    w = np.hanning(n); tramos = []; cur = []
    def cerrar():
        if cur and cur[-1][0] - cur[0][
            0] + IQ_PASO / FS >= min_nota:
            tramos.append((cur[0][0],
                  cur[-1][0] + IQ_PASO / FS,
                  float(np.median([c[1] for c in cur]))))
    for i in range(0, len(y) - n, IQ_PASO):
        S = np.abs(np.fft.rfft(y[i:i + n] * w, nf)) ** 2
        j = bus[np.argmax(S[bus])]
        if S[j] < IQ_UMBRAL * (np.median(S[ban]) + 1e-20):
            continue
        t, f = (i + n / 2) / FS, j * df
        if cur and t - cur[-1][0] <= 0.07 and abs(12
            * np.log2(f / np.median([c[1]
                  for c in cur]))) < 0.5:
            cur.append((t, f))
        else:
            cerrar(); cur = [(t, f)]
    cerrar()
    grupos = []
    for nt in tramos:
        if grupos and nt[0] - grupos[-1][-1][1] <= hueco:
            grupos[-1].append(nt)
        else:
            grupos.append([nt])
    out = []
    for g in grupos:
        alturas = len({int(round(12 * np.log2(h / 440.0)))
              for *_, h in g})
        if (len(g) >= min_notas and alturas >= min_alturas
            and not _artefacto(g)):
            out.append({"t0": round(float(g[0][0]), 2),
                  "t1": round(float(g[-1][1]), 2),
                  "n_notas": len(g), "alturas": alturas,
                  "sensibilidad": "IQ",
                  "notas": [(round(float(a), 2),
                      round(float(b), 2), round(h)) for a,
                    b, h in g]})
    return out
```

### \_limpiar

Paso banda y resta espectral de ruido.

```python
def _limpiar(seg, fmax=2200):
    """Filtro paso banda + resta espectral de ruido
    (percentil bajo por frecuencia) + compuerta
    suave."""
    seg = sosfiltfilt(butter(6, [FMIN, fmax], "band",
          fs=FS, output="sos"), seg)
    _, _, Z = stft(seg, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP)
    # nivel de ruido de cada instante
    mag = np.abs(Z)
    nivel = uniform_filter1d(np.median(mag, axis=0),
        5) + 1e-12
    # sigue los saltos (portadora que silencia y se va)
    ruido = np.percentile(mag / nivel, 50, axis=1,
        keepdims=True) * nivel
    g = uniform_filter(np.clip((mag - 2.5 * ruido)
          / (mag + 1e-12), 0, 1), (1, 3))
    _, y = istft(Z * g, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP)
    return y / (np.max(np.abs(y)) + 1e-12) * 0.9, seg / (
        np.max(np.abs(seg)) + 1e-12) * 0.9
```

### \_wav

Escribe un WAV mono.

```python
def _wav(ruta, y):
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes((np.clip(y, -1,
                1) * 32767).astype(np.int16).tobytes())
```

### procesar

Recorta, limpia y dibuja una melodía.

```python
def procesar(x, m, res_dir, pref="melodia", margen=6.0):
    """Recorta la melodia m con margen, genera
    limpia/filtrada (wav + mp3) y su espectrograma.
    Devuelve {archivos, t_ini, t_fin}."""
    a = max(0.0, m["t0"] - margen)
    b = min(len(x) / FS, m["t1"] + margen)
    # paso banda ajustado a las notas: mucho menos soplido
    tope = min(2200.0, max(h for *_,
          h in m["notas"]) * 1.25 + 50)
    limpia, filtrada = _limpiar(
        x[int(a * FS):int(b * FS)], tope)
    res_dir.mkdir(parents=True, exist_ok=True)
    wl, wf, ml = (res_dir / f"{pref}_limpia.wav",
        res_dir / f"{pref}_filtrada.wav",
        res_dir / f"{pref}_limpia.mp3")
    _wav(wl, limpia); _wav(wf, filtrada)
    subprocess.run([C.FFMPEG, "-y", "-loglevel", "error",
          "-i", str(wl), "-b:a", "192k", str(ml)])
    fig, ax = plt.subplots(2, 1, figsize=(12, 6),
        sharex=True)
    for q, y, nom in zip(ax, (filtrada, limpia),
        ("Filtrada y amplificada",
          "Limpia (resta de ruido)")):
        f, t, Z = stft(y, FS, nperseg=NPERSEG,
            noverlap=NPERSEG - 1024)
        k = f < 2000
        db = 20 * np.log10(np.abs(Z[k]) + 1e-6)
        q.pcolormesh(t + a, f[k], db, shading="auto",
            vmin=np.percentile(db, 20),
            vmax=np.percentile(db, 99.8), cmap="magma")
        q.set_title(nom)
        q.set_ylabel("Hz")
    ax[1].set_xlabel(
        "segundos desde el inicio de la grabacion")
    plt.tight_layout()
    png = res_dir / f"{pref}_espectrograma.png"
    plt.savefig(png, dpi=80)
    plt.close()
    return {"t_ini": round(a, 1), "t_fin": round(b, 1),
        "limpia_wav": wl, "limpia_mp3": ml,
        "filtrada_wav": wf, "espectrograma": png}
```

## radiopases/fm\_ventanas.py

Ventana de sintonía y portadoras en audio FM.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Diagnostico para radios FM (equipos portatiles) que
no corrigen el Doppler: 1) ventana de sintonia: en
que tramo de la grabacion el satelite estuvo
realmente dentro del filtro del radio (|desfase|
pequeño); 2) portadoras FM: tramos donde una senal
fuerte "aplasta" el ruido de fondo (silenciamiento
del ruido FM), con su tono fijo si lo tiene. Sirve
para explicar por que no se oyo algo y para no decir
'SIN RESULTADOS' cuando si hubo una senal en el
audio."""
import numpy as np
from scipy.signal import stft
from scipy.ndimage import uniform_filter1d

FS = 48000
```

### ventana\_sintonia

Tramos con el satélite visible y cerca de la frecuencia sintonizada.

```python
def ventana_sintonia(orbita, ancho_khz=5.0):
    """orbita = tabla de analyze (t, elev, desfase_khz
    cada 30 s). Devuelve [(t0, t1, elev_max)] con
    elevacion > 0 y |desfase| < ancho."""
    if not orbita:
        return []
    t = np.array([r["t"] for r in orbita], float)
    el = np.array([r["elev"] for r in orbita], float)
    de = np.array([r["desfase_khz"] for r in orbita],
        float)
    tt = np.arange(0, t[-1] + 1, 1.0)
    e = np.interp(tt, t, el)
    d = np.interp(tt, t, de)
    ok = (e > 0) & (np.abs(d) < ancho_khz)
    i = np.flatnonzero(np.diff(np.r_[0, ok.astype(int),
            0]))
    out = []
    for a, b in zip(i[::2], i[1::2]):
        if b - a >= 5:
            out.append((float(tt[a]), float(tt[b - 1]),
                  round(float(e[a:b].max()), 1)))
    return out
```

### episodios

Tramos donde una portadora apaga el ruido FM.

```python
def episodios(x, min_s=8.0, caida_db=3.0, hueco_s=3.0):
    """Tramos de >= min_s segundos donde la potencia de
    4-8 kHz cae > caida_db bajo su mediana
    (portadora FM presente; el ruido FM sube con la
    frecuencia y desaparece cuando una senal fuerte
    captura el discriminador). No aplica a audio de
    SDR ya filtrado a <3 kHz. Para cada uno busca un
    tono fijo (300-1500 Hz) y sus armonicos. [{t0,
    t1, caida_db, tono_hz, tono_db, armonicos}]"""
    # ventanas de 0,5 s
    f, t, Z = stft(x.astype(np.float32), FS,
        nperseg=FS // 2, noverlap=0, padded=False)
    P = np.abs(Z) ** 2 + 1e-18
    b = (f >= 4000) & (f <= 8000)
    hi = 10 * np.log10(P[b].mean(axis=0))
    ref = np.median(hi)
    # audio sin ruido FM en 4-8 kHz (SDR/CW filtrado): el
    # metodo no sirve
    if ref < -85:
        return []
    ok = uniform_filter1d((hi < ref - caida_db).astype(
          float), 3) > 0.5
    i = np.flatnonzero(np.diff(np.r_[0, ok.astype(int),
            0]))
    tr = [[a, b_] for a, b_ in zip(i[::2], i[1::2])]
    fus = []
    for a, b_ in tr:
        if fus and (a - fus[-1][1]) * 0.5 <= hueco_s:
            fus[-1][1] = b_
        else:
            fus.append([a, b_])
    out = []
    for a, b_ in fus:
        if (b_ - a) * 0.5 < min_s:
            continue
        seg = P[:, a:b_]
        caida = float(ref - hi[a:b_].mean())
        espec = seg.mean(axis=1)
        m = (f >= 300) & (f <= 1500)
        fb = f[m]
        loc = np.convolve(espec[m], np.ones(41) / 41,
            "same")
        k = int(np.argmax(espec[m] / loc))
        ratio = float(espec[m][k] / loc[k])
        f0 = float(fb[k])
        tono = f0 if ratio > 6 else None; arm = 0
        if tono:
            for h in (2, 3, 4, 5):
                mm = (f > tono * h - 40) & (f < tono * h
                    + 40)
                if mm.any():
                    cl = (f > tono * h - 300) & (f < tono
                        * h + 300)
                    if espec[mm].max() / np.median(
                        espec[cl]) > 4:
                        arm += 1
        out.append({"t0": round(a * 0.5, 1),
              "t1": round(b_ * 0.5, 1),
              "caida_db": round(caida, 1),
              "tono_hz": round(tono) if tono else None,
              "tono_db": round(10 * np.log10(ratio),
                1) if tono else None, "armonicos": arm})
    return out
```

# Códice Final III: decodificadores digitales

## radiopases/digital.py

Decodificación genérica con gr_satellites y controles de ruido.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Decodificacion digital con gr_satellites (opcional)
y controles de ruido para descartar falsos
positivos."""
import os, re, subprocess
import numpy as np
from . import config as C

FS = 48000
```

### perfiles\_existentes

Perfiles de gr-satellites con el NORAD dado.

```python
def perfiles_existentes(norads):
    d = C.satyaml_dir(); out = []
    if not d:
        return out
    for f in os.listdir(d):
        if f.endswith(".yml"):
            txt = (d / f).read_text(encoding="utf-8",
                errors="replace")
            m = re.search(r"^norad:\s*(\d+)", txt, re.M)
            if m and int(m.group(1)) in norads:
                out.append(str(d / f))
    return out
```

### \_framings

Elige los formatos de trama según la descripción del transmisor.

```python
def _framings(tx):
    d = (f"{tx.get('description', '')} "
        f"{tx.get('mode', '')}".upper())
    if "USP" in d: return ["USP"]
    if "G3RUH" in d: return ["AX.25 G3RUH"]
    if "AX.100" in d or "AX100" in d:
        return ["AX100 ASM+Golay", "AX100 Reed Solomon"]
    if "AX.25" in d or "AFSK" in d:
        return ["AX.25", "AX.25 G3RUH"]
    return ["AX.25 G3RUH", "AX.25", "AX100 ASM+Golay",
        "USP"]
```

### generar\_perfil

Crea un perfil a partir de los transmisores de SatNOGS.

```python
def generar_perfil(nombre, norad, txs, salida, f_hz):
    """Perfil gr_satellites desde SatNOGS. Solo baud <=
    9600 y a menos de 200 kHz (lo que cabe en el
    audio de un radio FM)."""
    L = [f"# Perfil generado para {nombre}",
        f"name: {nombre}", f"norad: {norad}", "data:",
        "  &ax25 AX.25:", "    telemetry: ax25",
        "  &raw Desconocido:", "    unknown",
        "transmitters:"]
    n = 0
    for tx in txs:
        baud = tx.get("baud")
        mode = (tx.get("mode") or "").upper()
        if not baud or baud > 9600 or abs(
            tx["downlink_low"] - f_hz) > 200e3 or not any(
            k in mode for k in ("FSK", "GMSK", "MSK",
              "AFSK")):
            continue
        for fr in _framings(tx):
            n += 1
            L += [f"  {int(baud)}bd {fr} {n}:",
                f"    frequency: {tx['downlink_low']}",
                "    modulation: FSK",
                f"    baudrate: {int(baud)}",
                f"    deviation: {int(baud) // 4}",
                f"    framing: {fr}", "    data:",
                "    - *ax25" if "AX.25" in fr
                else "    - *raw"]
    if not n:
        return None
    open(salida, "w", encoding="utf-8").write("\n".join(L)
        + "\n")
    return salida
```

### \_correr

Ejecuta gr_satellites sobre un audio y lee las tramas del volcado.

```python
def _correr(perfil, x, tmp):
    x.astype("<f4").tofile(tmp)
    r = subprocess.run([C.GRSAT, perfil, "--rawfile",
          str(tmp), "--samp_rate", str(FS), "--hexdump"],
        env=C.entorno_gr(), capture_output=True,
        text=True, errors="replace")
    tramas = []
    for bloque in r.stdout.split(
        "***** VERBOSE PDU DEBUG PRINT ******")[1:]:
        tx = re.search(r"transmitter \. ([^)]+)\)",
            bloque)
        hexs = re.findall(
            r"^[0-9a-f]{4}: ((?:[0-9a-f]{2} ?)+)", bloque,
            re.M)
        tramas.append({"tx": tx.group(1) if tx else "?",
              "bytes": bytes.fromhex(
                "".join(h.replace(" ",
                    "") for h in hexs))})
    return tramas, r.stdout
```

### \_indicativo\_ax25

Origen y destino AX.25 si son legibles.

```python
def _indicativo_ax25(b):
    if len(b) < 16:
        return None
    def call(c):
        s = "".join(chr(v >> 1) for v in c[:6]).strip()
        return s if re.fullmatch(r"[A-Z0-9]{3,6}",
            s or "") else None
    d, o = call(b[0:7]), call(b[7:14])
    return f"{d}>{o}" if d and o else None
```

### decodificar

Decodifica el audio y los controles de fase aleatoria.

```python
def decodificar(x, norads, nombre, txs, f_sint_hz,
    carpeta, controles=2, log=print):
    """Devuelve {perfil: {tramas, fuertes, controles}}.
    'Fuerte' = trama USP o AX.25 con indicativos
    legibles."""
    if not C.GRSAT:
        log("gr_satellites no esta instalado: se omite "
            "la decodificacion digital.")
        return {}, ""
    tmp = carpeta / "_tmp.raw"
    perfiles = perfiles_existentes(norads)
    g = generar_perfil(nombre, norads[0], txs,
        str(carpeta / "perfil_generado.yml"), f_sint_hz)
    if g: perfiles.append(g)
    rng = np.random.default_rng(1)
    X = np.fft.rfft(x) if controles else None
    res = {}
    hexd = []
    for pf in perfiles:
        et = os.path.basename(pf)
        log(f"gr_satellites · {et}")
        tr, out = _correr(pf, x, tmp)
        hexd.append(f"===== {et} =====\n{out}")
        ctrl = []
        for _ in range(controles):
            ph = np.exp(2j * np.pi * rng.random(len(X)))
            ph[0] = ph[-1] = 1
            sc = np.fft.irfft(X * ph, len(x))
            sc = sc / np.abs(sc).max() * np.abs(x).max()
            ctrl.append(len(_correr(pf, sc, tmp)[0]))
        fuertes = [{"tx": t["tx"],
              "indicativos": _indicativo_ax25(t["bytes"]),
              "bytes": len(t["bytes"]),
              "hex": t["bytes"][:48].hex(" ")} for t in tr
            if "USP" in t["tx"]
            or _indicativo_ax25(t["bytes"])]
        res[et] = {"tramas": len(tr), "fuertes": fuertes,
            "controles": ctrl}
    if tmp.exists():
        tmp.unlink()
    return res, "\n".join(hexd)
```

## radiopases/kostka.py

Baliza CW, AX.25 G3RUH 9600 y telemetría de KOSTKA.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""KOSTKA (OK0KST, NORAD 69935): baliza CW y telemetria
AX.25 G3RUH 9600 Bd.

Referencias de formato: cubesat.cz/telemetry-beacons
y la definicion publica kostka.ksy de
satnogs-decoders (campos CSV). El decodificador de
9600 Bd es propio (numpy): no depende de
gr_satellites. Nada se inventa: una trama solo
cuenta con CRC correcto e indicativos legibles, y
solo se atribuye a KOSTKA si aparece OK0KST en sus
direcciones."""
import datetime as dt, re
import numpy as np
from scipy.signal import (butter, sosfiltfilt, stft,
    firwin, fftconvolve, resample_poly)
from .cw import MORSE

NORAD = 69935
INDICATIVO = "OK0KST"
BAUD = 9600
FS = 48000
```

### es\_kostka

Reconoce KOSTKA.

```python
def es_kostka(norad, nombre=""):
    return int(norad or 0) == NORAD or "KOSTKA" in str(
        nombre or "").upper()
```

### Datos y nivel de módulo

```python
# ========================================================
# =============================================
# 1. CW
# ========================================================
# =============================================
DT = 0.005
```

### \_tonos

Tramos con un tono estrecho manipulado.

```python
def _tonos(x, fs, fmin=250, fmax=3000):
    """Tramos (t0, t1, f) donde hay un tono estrecho
    manipulado: pico por cuadro que se repite en la
    misma frecuencia."""
    f, t, Z = stft(x, fs, nperseg=4096,
        noverlap=4096 - 1024, padded=False)
    b = (f >= fmin) & (f <= fmax)
    f = f[b]
    P = np.abs(Z[b]) ** 2 + 1e-20
    # quita lineas fijas del equipo
    P = P / np.median(P, 1, keepdims=True)
    # quita cambios de nivel de banda ancha
    P = P / np.median(P, 0, keepdims=True)
    pico = P.argmax(0)
    fp = f[pico]
    fuerte = P[pico, np.arange(P.shape[1])] > 14.0
    paso = t[1] - t[0]
    w = int(round(6.0 / paso))
    cand = []
    for i0 in range(0, max(1, len(t) - w // 2), w // 3):
        sel = np.arange(i0, min(i0 + w, len(t)))
        s = sel[fuerte[sel]]
        if len(s) < 12:
            continue
        med = np.median(fp[s])
        cerca = s[np.abs(fp[s] - med) < 35]
        if len(cerca) >= 12 and len(cerca) >= 0.6 * len(
            s):
            cand.append([float(t[cerca[0]]),
                  float(t[cerca[-1]]),
                  float(np.median(fp[cerca]))])
    out = []
    for a, bb, fr in cand:
        if out and a <= out[-1][1] + 3.0 and abs(fr
            - out[-1][2]) < 45:
            out[-1][1] = max(out[-1][1], bb)
        else:
            out.append([a, bb, fr])
    return out
```

### \_envolvente

Envolvente de un tono con ancho de filtro dado.

```python
def _envolvente(x, fs, t0, t1, f0, bw=45.0):
    a = max(0, int(t0 * fs))
    b = min(len(x), int(t1 * fs))
    s = x[a:b]
    z = s * np.exp(-2j * np.pi * f0 * np.arange(len(s))
        / fs)
    z = sosfiltfilt(butter(4, bw, fs=fs, output="sos"), z)
    h = int(DT * fs)
    return a / fs, np.abs(z)[::h]
```

### \_tramos

Inicios y finales de los tramos activos.

```python
def _tramos(on):
    d = np.diff(np.r_[0, on.astype(np.int8), 0])
    return list(zip(np.flatnonzero(d == 1),
          np.flatnonzero(d == -1)))
```

### \_marcas

Marcas con umbral local e histéresis.

```python
def _marcas(e, k=0.5):
    """Marcas [(i0, i1)] con umbral local (la señal se
    desvanece) e histeresis. k = altura del umbral
    entre ruido y señal."""
    n = len(e)
    w = int(2.5 / DT)
    ruido = np.percentile(e, 30)
    alto = np.array([np.percentile(e[max(0,
                i - w // 2):i + w // 2],
            92) for i in range(0, n, 20)])
    alto = np.interp(np.arange(n), np.arange(0, n, 20),
        alto)
    th = np.maximum(ruido + k * (alto - ruido),
        ruido * 3.0)
    on = e > th
    flojo = e > np.maximum(0.65 * th, ruido * 2.5)
    # histeresis: lo que toca el umbral se mantiene
    # mientras siga alto
    for a, b in _tramos(flojo):
        i = np.flatnonzero(on[a:b])
        if len(i):
            on[a + i[0]:a + i[-1] + 1] = True
    # huecos de menos de 20 ms: parpadeo del
    # desvanecimiento
    for a, b in _tramos(~on):
        if b - a < 4:
            on[a:b] = True
    return [(a, b) for a,
        b in _tramos(on)
        if (b - a) * DT >= 0.03], th, ruido
```

### \_leer\_marcas

Agrupa marcas en letras y estima la unidad de tiempo.

```python
def _leer_marcas(ms):
    """ms: [(t0, dur)]. Devuelve lista de letras [{c,
    sim, t0, t1, hueco}] y la unidad estimada (s)."""
    dur = np.array([d for _, d in ms])
    gaps = np.array([ms[i + 1][0] - ms[i][0] - ms[i][1]
          for i in range(len(ms) - 1)])
    corto = dur[dur < 0.11]; hueco = gaps[gaps < 0.12]
    if len(corto) < 2 or len(hueco) < 3:
        return [], None
    # el umbral acorta marcas y alarga huecos por igual
    unidad = float((np.median(corto) + np.median(hueco))
        / 2)
    letras = []; sim = ""; ini = ms[0][0]; antes = 99.0
    for i, (t, d) in enumerate(ms):
        if not sim:
            ini = t
        sim += "." if d < 2.0 * unidad else "-"
        g = gaps[i] if i < len(gaps) else 99.0
        if g > 2.0 * unidad:
            letras.append({"c": MORSE.get(sim,
                    "=" if sim == "-...-" else "?"),
                  "sim": sim, "t0": ini, "t1": t + d,
                  "hueco": antes})
            sim = ""; antes = g
    return letras, unidad
```

### \_texto

Une las letras en un texto con espacios.

```python
def _texto(letras, unidad):
    s = ""
    for k, l in enumerate(letras):
        if k and l["hueco"] > 5.0 * unidad:
            s += " "
        s += "=" if l["sim"] == "-...-" else l["c"]
    return s
```

### interpretar\_cw

Extrae U, R, T y P del mensaje.

```python
def interpretar_cw(texto):
    """Interpreta 'DE OK0KST = U<min>R<n>T<c>P<c> AR'.
    Acepta mensajes parciales; solo da un campo si
    sus digitos son limpios."""
    s = re.sub(r"\s+", "", texto.upper())
    r = {"indicativo": INDICATIVO
        if re.search(r"[O0]K0KS|K0KST", s) else None,
        "campos": {}, "completo": False}
    for clave, patron in (("uptime_min",
          r"U(\d{2,8})(?=R)"),
        ("reinicios", r"R(\d{1,5})(?=T)"),
        ("temp_mcu_c", r"T(-?\d{1,3})(?=P)"),
        ("temp_pa_c", r"P(-?\d{1,3})(?=[A-Z=]|$)")):
        m = re.search(patron, s)
        if m:
            r["campos"][clave] = int(m.group(1))
    # la 'U' (..-) se lee A, S o E si el desvanecimiento
    # le come un trozo
    if "uptime_min" not in r["campos"]:
        m = re.search(r"=[A-Z?]{1,2}?(\d{4,8})(?=R\d)", s)
        if m:
            r["campos"]["uptime_min"] = int(m.group(1))
            r["u_inferida"] = True
    # sin '=': solo con 6 o mas digitos seguidos de R<n>T
    if "uptime_min" not in r["campos"]:
        m = re.search(r"(\d{6,8})(?=R\d{1,3}T)", s)
        if m:
            r["campos"]["uptime_min"] = int(m.group(1))
            r["u_inferida"] = True
    r["completo"] = bool(r["indicativo"]
        and len(r["campos"]) == 4)
    return r
```

### \_recuperar\_debiles

Infiere puntos desvanecidos dentro de los huecos.

```python
def _recuperar_debiles(e, ms_idx, th, ruido, unidad):
    """Busca puntos desvanecidos dentro de los huecos:
    energia sostenida >=25 ms muy por encima del
    ruido, con separacion de elemento (~1 unidad)
    respecto a la marca vecina. Devuelve las marcas
    añadidas. Es una INFERENCIA y se rotula asi."""
    u = unidad / DT; nuevas = []
    for k in range(len(ms_idx) - 1):
        a = ms_idx[k][1]; b = ms_idx[k + 1][0]
        if b - a < 2.6 * u:
            continue
        zona = e[a + int(0.5 * u):b - int(0.5 * u)]
        if len(zona) < int(0.7 * u):
            continue
        nivel = max(2.0 * ruido, 0.45 * th[a])
        for i0, i1 in _tramos(zona > nivel):
            if 0.45 * u <= i1 - i0 <= 1.6 * u:
                nuevas.append((a + int(0.5 * u) + i0,
                      a + int(0.5 * u) + i1))
    return nuevas
```

### Datos y nivel de módulo

```python
AJUSTES = [(bw, k) for bw in (35.0, 45.0, 60.0,
      80.0) for k in (0.25, 0.32, 0.4, 0.5)]
```

### \_lectura

Una lectura con un filtro y un umbral concretos.

```python
def _lectura(x, fs, t0, t1, f0, bw, k):
    ini, e = _envolvente(x, fs, t0 - 8, t1 + 8, f0, bw)
    if len(e) < 200:
        return None
    idx, th, ruido = _marcas(e, k)
    if len(idx) < 15:
        return None
    a_ms = lambda lista: [(ini + a * DT, (b - a) * DT)
        for a, b in lista]
    letras, unidad = _leer_marcas(a_ms(idx))
    if not letras or not (0.035 <= unidad <= 0.13):
        return None
    literal = _texto(letras, unidad)
    dur = np.array([(b - a) * DT for a, b in idx])
    regular = float((((dur > .5 * unidad)
            & (dur < 1.6 * unidad))
          | ((dur > 2.2 * unidad) & (dur < 4.0 * unidad)))
        .mean())
    ls = [c for c in literal if c not in " ?="]
    if regular < 0.7 or len(set(ls)) < 4 or sum(c
        in "ETIN" for c in ls) > 0.6 * max(len(ls), 1):
        return None
    debiles = _recuperar_debiles(e, idx, th, ruido,
        unidad)
    texto_rec = None
    if debiles:
        l2, _ = _leer_marcas(a_ms(sorted(idx + debiles)))
        texto_rec = _texto(l2, unidad)
    return {"literal": literal, "recuperado": texto_rec,
        "unidad": unidad, "marcas": len(idx),
        "t0": a_ms(idx)[0][0],
        "t1": ini + idx[-1][1] * DT,
        "puntos": [round(ini + a * DT, 2) for a,
          _ in debiles]}
```

### decodificar\_cw

Combina 16 lecturas por votación.

```python
def decodificar_cw(x, fs=FS):
    """Transmisiones CW de KOSTKA. Se leen con varios
    filtros y umbrales; cada campo se decide por
    mayoria y se informa en cuantas lecturas
    aparece. 'literales' cuenta las lecturas SIN
    recuperar puntos desvanecidos."""
    res = []
    for t0, t1, f0 in _tonos(x, fs):
        lecturas = [r for r in (_lectura(x, fs, t0, t1,
                f0, bw, k) for bw, k in AJUSTES) if r]
        if not lecturas:
            continue
        votos = {}; indic = 0; u_limpia = False
        for r in lecturas:
            lit = interpretar_cw(r["literal"])
            rec = interpretar_cw(r["recuperado"]) if r[
                "recuperado"] else {"campos": {},
                "indicativo": None}
            indic += bool(lit["indicativo"]
                or rec["indicativo"])
            u_limpia |= any("uptime_min" in d["campos"]
                and not d.get("u_inferida") for d in (lit,
                  rec) if d.get("campos"))
            for clave in set(lit["campos"]) | set(
                rec["campos"]):
                for val in {lit["campos"].get(clave),
                    rec["campos"].get(clave)} - {None}:
                    v = votos.setdefault(clave,
                        {}).setdefault(val, [0, 0])
                    v[0] += 1
                    v[1] += lit["campos"].get(
                        clave) == val
        campos, detalle = {}, {}
        for clave, vs in votos.items():
            orden = sorted(vs.items(),
                key=lambda kv: (-kv[1][0], -kv[1][1]))
            val, (n, nlit) = orden[0]
            seguro = n >= 2 and (len(orden) == 1
                or n >= 2 * orden[1][1][0])
            detalle[clave] = {"valor": val, "lecturas": n,
                "literales": nlit, "de": len(lecturas),
                "firme": bool(seguro),
                "otros": {str(a): b[0] for a,
                  b in orden[1:4]}}
            if seguro:
                campos[clave] = val
        if not indic and len(campos) < 2:
            continue
        calidad = lambda r: (
            len(interpretar_cw(r["literal"])["campos"]),
            -r["literal"].count("?"),
            bool(interpretar_cw(r["literal"])[
                "indicativo"]), r["marcas"])
        m = max(lecturas, key=calidad)
        res.append({"t0": round(m["t0"], 1),
              "t1": round(m["t1"], 1),
              "tono_hz": round(f0),
              "wpm": round(1.2 / m["unidad"], 1),
              "marcas": m["marcas"],
              "texto_literal": m["literal"],
              "texto_recuperado": m["recuperado"],
              "puntos_recuperados": m["puntos"],
              "lecturas": len(lecturas),
              "textos": sorted({r["literal"]
                  for r in lecturas}),
              "indicativo": INDICATIVO if indic else None,
              "campos": campos, "detalle": detalle,
              "u_inferida": "uptime_min" in campos
              and not u_limpia,
              "completo": bool(indic)
              and len(campos) == 4})
    return res
```

### decodificar\_cw\_completo

Añade el caso de tono con deriva.

```python
def decodificar_cw_completo(x, fs=FS):
    """Tono estable (con Doppler corregido) y, si no
    sale nada, tono que deriva (sintonia sin
    Doppler): cwglide lo fija a 700 Hz."""
    res = decodificar_cw(x, fs)
    if res or fs != FS:
        return res
    from . import cwglide
    for g in cwglide.buscar(x):
        tt, ff = g["_traza"]
        a = max(0.0, g["t0"] - 2)
        b = min(len(x) / fs, g["t1"] + 2)
        y = cwglide.bajar_tono(x, (tt, ff), a, b)
        # margen de ruido para estimar el umbral
        sil = np.random.default_rng(0).normal(0, 0.01,
            8 * fs)
        for r in decodificar_cw(np.r_[sil, y, sil], fs):
            r.update({"t0": round(a + r["t0"] - 8, 1),
                  "t1": round(a + r["t1"] - 8, 1),
                  "puntos_recuperados": [],
                  "deriva": True})
            res.append(r)
    return res
```

### arranque\_estimado

Resta el tiempo encendido a la hora del mensaje.

```python
def arranque_estimado(utc_msg, uptime_min):
    return utc_msg - dt.timedelta(minutes=int(uptime_min))
```

### Datos y nivel de módulo

```python
# ========================================================
# =============================================
# 2. AX.25 / HDLC / G3RUH 9600 Bd
# ========================================================
# =============================================
_TABLA = []
for _i in range(256):
    _c = _i
    for _ in range(8):
        _c = (_c >> 1) ^ 0x8408 if _c & 1 else _c >> 1
    _TABLA.append(_c)
```

### crc16\_x25

CRC usado por AX.25.

```python
def crc16_x25(datos):
    c = 0xFFFF
    for b in datos:
        c = (c >> 8) ^ _TABLA[(c ^ b) & 0xFF]
    return c ^ 0xFFFF
```

### \_indicativo

Decodifica una dirección AX.25 si es legible.

```python
def _indicativo(c7):
    if any(v & 1 for v in c7[:6]):
        return None
    s = "".join(chr(v >> 1) for v in c7[:6]).rstrip()
    if not re.fullmatch(r"[A-Z0-9]{2,6}", s):
        return None
    ssid = (c7[6] >> 1) & 0x0F
    return s + (f"-{ssid}" if ssid else "")
```

### parsear\_ax25

Separa direcciones, control, PID e información.

```python
def parsear_ax25(b):
    """Trama sin CRC -> dict {destino, origen, via,
    control, pid, info} o None si las direcciones no
    son legibles."""
    if len(b) < 16:
        return None
    dirs = []; i = 0
    while i + 7 <= len(b) and len(dirs) < 10:
        c = _indicativo(b[i:i + 7])
        if not c:
            return None
        usado = bool(b[i + 6] & 0x80)
        fin = b[i + 6] & 1
        i += 7
        dirs.append((c, usado))
        if fin:
            break
    else:
        return None
    if len(dirs) < 2 or i >= len(b):
        return None
    ctl = b[i]; i += 1; pid = None
    if (ctl & 0x13) in (0x03, 0x13) or not ctl & 1:
        if i < len(b):
            pid = b[i]; i += 1
    return {"destino": dirs[0][0], "origen": dirs[1][0],
        "via": [d + ("*" if u else "") for d,
          u in dirs[2:]], "control": ctl, "pid": pid,
        "info": bytes(b[i:])}
```

### \_tramas\_en\_bits

Busca banderas, quita relleno y filtra por CRC.

```python
def _tramas_en_bits(bits):
    """bits ya descifrados (0/1). Busca banderas 0x7E,
    quita bits de relleno y devuelve [(pos_bit,
    bytes_sin_crc)] con CRC valido."""
    if len(bits) < 200:
        return []
    v = np.packbits  # alias
    bandera = np.array([0, 1, 1, 1, 1, 1, 1, 0], np.int8)
    m = np.ones(len(bits) - 7, bool)
    for k in range(8):
        m &= bits[k:len(bits) - 7 + k] == bandera[k]
    pos = np.flatnonzero(m); out = []
    for p, q in zip(pos[:-1], pos[1:]):
        n = q - (p + 8)
        if not (144 <= n <= 3400):
            continue
        s = bits[p + 8:q].tobytes()
        if b"\x01" * 7 in s:
            continue
        s = s.replace(b"\x01\x01\x01\x01\x01\x00",
            b"\x01\x01\x01\x01\x01")
        if len(s) % 8:
            continue
        datos = v(np.frombuffer(s, np.uint8),
            bitorder="little").tobytes()
        if crc16_x25(datos[:-2]) == datos[-2] | (
            datos[-1] << 8):
            out.append((int(p), datos[:-2]))
    return out
```

### \_descifrar

Deshace el scrambler G3RUH y la codificación NRZI.

```python
def _descifrar(niveles):
    """niveles recibidos 0/1 -> descrambler G3RUH (1 +
    x^12 + x^17) -> NRZI (cambio = 0)."""
    d = niveles.copy()
    d[12:] ^= niveles[:-12]
    d[17:] ^= niveles[:-17]
    b = np.ones_like(d); b[1:] = (d[1:] == d[:-1])
    return b
```

### \_blanda

Quita la componente continua del discriminador.

```python
def _blanda(disc, fs):
    """Discriminador -> señal sin continua (desfase de
    frecuencia / deriva Doppler residual)."""
    w = int(fs * 0.012) | 1
    c = np.cumsum(np.r_[0.0, disc])
    media = (c[w:] - c[:-w]) / w
    media = np.r_[np.full(w // 2, media[0]), media,
        np.full(len(disc) - len(media) - w // 2,
          media[-1])]
    return disc - media
```

### \_muestrear

Filtra y muestrea con varias fases y relojes.

```python
def _muestrear(y, fs, corte):
    """Filtro adaptado y decision de simbolos en 10
    fases y 3 relojes. Genera los niveles 0/1 de
    cada combinacion."""
    h = firwin(int(fs / BAUD * 8) | 1, corte, fs=fs)
    s = fftconvolve(y, h, "same")
    paso = fs / BAUD
    for ppm in (0, -60, 60):
        p = paso * (1 + ppm * 1e-6)
        for fase in range(10):
            t = np.arange(fase * paso / 10, len(s) - 2, p)
            i = t.astype(np.int64); a = t - i
            yield (s[i] * (1 - a) + s[i + 1]
                * a > 0).view(np.uint8).copy()
```

### decodificar\_g3ruh

Decodificador 9600 completo; devuelve tramas con CRC.

```python
def decodificar_g3ruh(senal, fs, es_iq, bloque_s=20.0,
    progreso=None):
    """senal: IQ complejo (es_iq) o audio del
    discriminador FM sin filtro de voz. Devuelve
    tramas unicas con CRC valido."""
    n = len(senal)
    paso = int(bloque_s * fs)
    solape = int(1.5 * fs)
    halladas = []
    cortes_canal = (7500.0, 10000.0) if es_iq else (None,)
    for a in range(0, max(1, n - solape), paso):
        tramo = senal[a:a + paso + solape]
        if progreso:
            progreso(min(1.0, a / max(n, 1)))
        if len(tramo) < fs:
            continue
        for canal in cortes_canal:
            if es_iq:
                z = np.asarray(tramo, np.complex128)
                if canal < fs / 2 * 0.95:
                    z = fftconvolve(z,
                        firwin(129, canal, fs=fs), "same")
                disc = np.r_[0.0,
                    np.angle(z[1:] * np.conj(z[:-1]))]
            else:
                disc = np.asarray(tramo, np.float64)
            y = _blanda(disc, fs)
            for corte in (4800.0, 6000.0):
                for niv in _muestrear(y, fs, corte):
                    for p, datos in _tramas_en_bits(
                        _descifrar(niv).view(np.int8)):
                        halladas.append((a / fs + p
                              / BAUD, datos))
    halladas.sort(key=lambda t: t[0]); unicas = []
    for t, d in halladas:
        previa = next((u for u in unicas
              if u["datos"] == d
              and abs(u["t"] - t) < 1.0), None)
        if previa:
            previa["veces"] += 1
        else:
            unicas.append({"t": t, "datos": d,
                  "veces": 1})
    return unicas
```

### clasificar\_tramas

Separa las de KOSTKA, otras y coincidencias sin direcciones.

```python
def clasificar_tramas(unicas, mi_indicativo=""):
    """Separa: kostka (OK0KST en las direcciones),
    otras (AX.25 legible) y descartadas (CRC por
    azar: sin direcciones)."""
    kos, otras, descartadas = [], [], 0
    for u in unicas:
        ax = parsear_ax25(u["datos"])
        if not ax:
            descartadas += 1; continue
        calls = [ax["destino"],
            ax["origen"]] + [v.rstrip("*")
            for v in ax["via"]]
        base = [c.split("-")[0] for c in calls]
        f = {"t": round(u["t"], 2),
            "destino": ax["destino"],
            "origen": ax["origen"], "via": ax["via"],
            "pid": ax["pid"], "control": ax["control"],
            "bytes": len(u["datos"]), "veces": u["veces"],
            "hex": u["datos"].hex(),
            "info_texto": ax["info"].decode("utf-8",
              "replace").rstrip("\x00\r\n")}
        if INDICATIVO in base:
            es_digi = any(v.rstrip("*").split("-")[
                  0] == INDICATIVO for v in ax["via"])
            f[
                "tipo"
              ] = "digipeater" if es_digi else "baliza"
            f["usa_mi_indicativo"] = bool(
                mi_indicativo
              ) and mi_indicativo.upper() in base
            if not es_digi:
                f["telemetria"] = parsear_telemetria(
                    f["info_texto"])
            kos.append(f)
        else:
            otras.append(f)
    return kos, otras, descartadas
```

### \_c

Define un campo de telemetría.

```python
# ========================================================
# =============================================
# 3. Telemetria CSV
# ========================================================
# =============================================
def _c(nombre, etiqueta, unidad="", escala=1.0):
    return (nombre, etiqueta, unidad, escala)
```

### Datos y nivel de módulo

```python
_T = 0.01
_MRG = [_c("id", "Tipo"),
    _c("uptime", "Encendido desde el último arranque",
      "s"), _c("uptime_tot", "Encendido total", "s"),
    _c("reset_cnt", "Reinicios"),
    _c("rf_reset_cnt", "Reinicios del radio"),
    _c("temp_mcu", "Temperatura MCU", "°C", _T),
    _c("temp_rf", "Temperatura radio", "°C", _T),
    _c("temp_pa", "Temperatura amplificador", "°C", _T),
    _c("digi_cnt", "Mensajes repetidos (digipeater)"),
    _c("last_digi", "Último usuario del digipeater"),
    _c("rx_cnt", "Paquetes recibidos"),
    _c("tx_cnt", "Paquetes transmitidos"),
    _c("rssi", "RSSI instantáneo", "dBm"),
    _c("rssi_dcd", "RSSI en el preámbulo", "dBm")]
_OBC = [_c("sys_stat", "Estado del sistema"),
    _c("opmode", "Modo de operación"),
    _c("cpu", "Uso de CPU", "%"),
    _c("uptime", "Encendido desde el arranque", "s"),
    _c("uptime_tot", "Encendido total", "s"),
    _c("unix_time", "Hora Unix a bordo", "s"),
    _c("last_err", "Último error / causa de reinicio")]
_EPS = [_c("uptime", "Encendido desde el reinicio", "s"),
    _c("uptime_tot", "Encendido total", "s"),
    _c("reset_cnt", "Reinicios"),
    _c("temp_board", "Temperatura placa EPS", "°C"),
    _c("temp_bat", "Temperatura batería", "°C"),
    _c("bat_charge", "Carga de batería", "%"),
    _c("bat_in", "Corriente de entrada batería", "mA"),
    _c("bat_out", "Corriente de salida batería", "mA"),
    _c("unreg", "Bus sin regular", "mV")] + [_c(f"ch{i}",
      f"Corriente canal {i}", "mA") for i in range(1, 7)]
_SOL_N = [f"temp_{a}" for a in ("xp", "xn", "yp", "yn",
      "zp")] + [f"volt_{a}" for a in ("xp", "xn", "yp",
      "yn", "zp")]
```

### \_num

Convierte un texto a número si se puede.

```python
def _num(v):
    try:
        return int(v)
    except ValueError:
        try:
            return float(v)
        except ValueError:
            return v
```

### parsear\_telemetria

Interpreta el CSV de una baliza.

```python
def parsear_telemetria(texto):
    """Devuelve {tipo,
    campos:[{nombre,etiqueta,unidad,valor,crudo}],
    aviso}. Si el CSV no encaja, entrega los campos
    crudos."""
    p = [v.strip() for v
        in texto.strip().rstrip("\x00").split(",")]
    pref = p[0] if p else ""
    tipo, defs, cuerpo = None, None, p
    if pref == "OBC":
        tipo, cuerpo = "Computador de a bordo (OBC)", p[
            1:]
        defs = _OBC + [_c("temp_mcu", "Temperatura MCU",
              "°C", _T),
            _c("temp_ext", "Temperatura de placa", "°C",
              _T), _c("reset_cnt", "Reinicios")]
    elif pref == "EPS":
        tipo, cuerpo = "Sistema de energía (EPS)", p[1:]
        defs = _EPS + [_c("gnd_wdt",
              "Temporizador de vigilancia de tierra")]
    elif pref == "SOL":
        tipo, cuerpo = "Paneles solares (SOL)", p[1:]
        defs = [_c(n, ("Temperatura " if n[0] == "t"
                else "Voltaje ") + n[-2:].upper(),
              "°C" if n[0] == "t" else "V",
              0.01 if n[0] == "t" else 0.00001)
            for n in _SOL_N]
    elif pref == "MRG" or (pref == "U" and len(p) == 14):
        tipo, defs = "Transceptor UHF", _MRG
    elif pref in ("ATR", "IMU"):
        tipo, cuerpo = f"Baliza {pref}", p[1:]; defs = []
    elif len(p) == 9:
        tipo = ("Computador de a bordo (OBC, formato "
            "antiguo)")
        defs = _OBC + [_c("temp_mcu", "Temperatura MCU",
              "°C"), _c("temp_ext",
              "Temperatura de placa", "°C")]
    elif len(p) == 15:
        tipo, defs = (
            "Sistema de energía (EPS, formato antiguo)",
            _EPS)
    elif len(p) == 10:
        tipo = "Paneles solares (SOL, formato antiguo)"
        defs = [_c(n, ("Temperatura " if n[0] == "t"
                else "Voltaje ") + n[-2:].upper(),
              "°C" if n[0] == "t" else "V")
            for n in _SOL_N]
    if tipo is None:
        return {"tipo": "Mensaje de texto", "campos": [],
            "aviso": ""}
    aviso = ("" if not defs or len(cuerpo) == len(defs)
        else f"Se esperaban {len(defs)} campos y "
        f"llegaron {len(cuerpo)}: revisa el texto "
        f"original.")
    campos = []
    for k, v in enumerate(cuerpo):
        nombre, etiqueta, unidad, escala = defs[
            k] if k < len(defs) else (f"campo_{k + 1}",
            f"Campo {k + 1}", "", 1.0)
        val = _num(v)
        if isinstance(val, (int, float)):
            if nombre in ("rssi", "rssi_dcd"):
                val = val / 2 - 134
            elif escala != 1.0:
                val = round(val * escala, 2)
        campos.append({"nombre": nombre,
              "etiqueta": etiqueta, "unidad": unidad,
              "valor": val, "crudo": v})
    return {"tipo": tipo, "campos": campos,
        "aviso": aviso}
```

## radiopases/kostka\_debil.py

Lectura de balizas 9600 de KOSTKA con señal débil.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""KOSTKA con señal debil: lectura de balizas 9600 Bd
AX.25 G3RUH que el decodificador normal no puede
sacar.

Pasos: 1) quitar interferencias fijas en tierra (usa
el Doppler del TLE), 2) buscar rafagas GMSK 9600, 3)
buscar de forma coherente la cabecera conocida CQ <-
OK0KST, 4) decodificar por secuencias (haz) usando
el scrambler G3RUH como codigo, la preferencia por
texto CSV y seguimiento de fase.

IMPORTANTE: el FCS se calcula dentro de la busqueda,
asi que NO sirve como comprobacion. Estas lecturas
nunca se presentan como tramas con CRC correcto. El
respaldo es: formato de baliza, acuerdo entre
configuraciones, indicativo falso como control y, si
hay dos balizas U, que sus contadores avancen igual
que el tiempo de la grabacion."""
import re
from collections import Counter
import numpy as np
from scipy import fft as sfft
from scipy.ndimage import median_filter
from scipy.signal import (firwin, fftconvolve,
    resample_poly, stft, istft)
from scipy.special import erf
from . import kostka as K

FS = 48000; BAUD = 9600; UP = 4; SPS = FS * UP // BAUD
PER = 2 ** 17 - 1; NFFT = 1 << 17
MAX_CANDIDATAS = 14
# puntaje del detector GMSK (el ruido real llego a ~78:
# aqui solo se preselecciona)
UMBRAL_RAFAGA = 75
# en ruido la cabecera da 16-21
UMBRAL_CABECERA = 35
# el indicativo verdadero debe ganar al falso por este
# factor
MARGEN_FALSO = 1.15
INDICATIVO_FALSO = "OK9ZZZ"
# zona de busqueda de la cabecera alrededor del centro de
# rafaga detectado (s)
VENTANA = (0.09, 0.075)
PREFIJOS = re.compile(
    r"^(U,\d{3,},\d{3,},\d|(OBC|EPS|SOL),-?\d+,-?\d+)")
# (ganancia de fase, ganancia de frecuencia, ajuste de
# frecuencia Hz, filtro)
CONFIGS = [(0.015, 0.0001, 0.0, 0),
    (0.03, 0.0004, 0.0, 0), (0.0, 0.0, 0.0, 0),
    (0.03, 0.0004, 1.5, 1), (0.015, 0.0001, -1.5, 1)]

ALFA = "0123456789,ABCDEFGHIJKLMNOPQRSTUVWXYZ- .\r\n"
_PRIOR = np.log(np.r_[np.full(10, 0.070), [0.22],
      np.full(29, 0.08 / 29), 0.0015,
      0.0015]).astype(np.float32)
_CODES = np.array([ord(c) for c in ALFA], np.int64)
_cache = {}
```

### \_pulso

Pulso principal de Laurent de GMSK.

```python
def _pulso():
    """pulso principal de Laurent para GMSK h=0.5,
    BT=0.5"""
    L = 3; t = np.arange(0, L * SPS + 1) / SPS
    sig = np.sqrt(np.log(2)) / (2 * np.pi * 0.5)
    g = 0.5 * (erf((t - L / 2 + 0.5) / (np.sqrt(2) * sig))
        - erf((t - L / 2 - 0.5) / (np.sqrt(2) * sig)))
    q = np.cumsum(g) / SPS; q = 0.5 * q / q[-1]
    s = np.sin(np.r_[np.pi * q[:-1],
          np.pi / 2 - np.pi * q])
    n = (L + 1) * SPS; c = np.ones(n)
    for i in range(L):
        c *= s[i * SPS:i * SPS + n]
    return c / np.sqrt((c ** 2).sum())
```

### \_secuencia

Secuencia del scrambler y su FFT, en caché.

```python
def _secuencia():
    """secuencia m del scrambler x^17+x^12+1 (+-1) y su
    FFT"""
    if "M" not in _cache:
        m = np.zeros(PER, np.uint8); m[0] = 1
        for n in range(17, PER):
            m[n] = m[n - 12] ^ m[n - 17]
        M = 1.0 - 2.0 * m
        _cache["M"] = (M,
            sfft.fft(np.r_[M,
                M[:1]].astype(np.complex64)), _pulso())
    return _cache["M"]
```

### \_dir

Codifica una dirección AX.25.

```python
# --------------------------------------------------------
# -------- AX.25
def _dir(call, byte_final):
    return bytes(ord(c) << 1
        for c in call.ljust(6)) + bytes([byte_final])
```

### bytes\_cabecera

Cabecera esperada de la baliza.

```python
def bytes_cabecera(src="OK0KST", dst="CQ"):
    return _dir(dst, 0x60) + _dir(src, 0x61) + b"\x03\xf0"
```

### \_bits

Bits con relleno, precedidos de banderas.

```python
def _bits(datos, banderas):
    out = []; unos = 0
    for b in datos:
        for i in range(8):
            v = (b >> i) & 1
            out.append(v)
            unos = unos + 1 if v else 0
            if unos == 5:
                out.append(0); unos = 0
    return [0, 1, 1, 1, 1, 1, 1, 0] * banderas + out
```

### \_canal

Aplica NRZI, scrambler y la conversión MSK a una plantilla.

```python
def _canal(bits):
    """bits -> NRZI -> scrambler desde estado cero ->
    producto acumulado MSK (+-1)"""
    lv = 1; s = []
    for n, b in enumerate(bits):
        if not b:
            lv ^= 1
        s.append(lv ^ (s[n - 12] if n >= 12
              else 0) ^ (s[n - 17] if n >= 17 else 0))
    return np.cumprod(2.0 * np.array(s) - 1.0)
```

### limpiar

Atenúa interferencias fijas en tierra.

```python
# --------------------------------------------------------
# -------- 1) limpieza de interferencia fija en tierra
def limpiar(z, fd, umbral=2.0):
    """z con Doppler ya corregido; fd = correccion
    aplicada (Hz) por muestra. Se deshace, se
    atenuan lineas persistentes y se rehace."""
    e = np.exp(1j * 2 * np.pi * np.cumsum(fd)
        / FS).astype(np.complex64)
    N = 8192
    _, _, Z = stft(z * e, FS, nperseg=N,
        noverlap=N * 3 // 4, return_onesided=False)
    P = (np.abs(Z) ** 2).astype(np.float32)
    paso = max(1, int(12 * FS / (N // 4)) // 2)
    G = np.ones_like(P)
    for a in range(0, P.shape[1], paso):
        med = np.median(P[:,
              max(0, a - paso // 2):a + paso + paso // 2],
            1)
        fondo = median_filter(med, size=121, mode="wrap")
        mal = 10 * np.log10(med / (fondo + 1e-20)
            + 1e-9) > umbral
        mal = mal | np.roll(mal, 1) | np.roll(mal, -1)
        G[mal, a:a + paso] = (fondo[mal]
            / (med[mal] + 1e-20))[:, None] * 0.25
    _, y = istft(Z * np.sqrt(np.clip(G, 0, 1)), FS,
        nperseg=N, noverlap=N * 3 // 4,
        input_onesided=False)
    return (y[:len(z)].astype(np.complex64)
        * np.conj(e)).astype(np.complex64)
```

### detectar\_rafagas

Busca ráfagas GMSK por las dos líneas de la señal al cuadrado.

```python
# --------------------------------------------------------
# -------- 2) detector de rafagas GMSK 9600
def detectar_rafagas(z, ventana=0.16, salto=0.02):
    """GMSK h=0.5: z^2 tiene dos lineas separadas 9600
    Hz. Devuelve [(t, puntaje, desfase_hz)] de mayor
    a menor."""
    zc = fftconvolve(z, firwin(255, 8500, fs=FS), "same")
    a = np.abs(zc)
    m = zc / (a + 1e-9) * np.minimum(a, 3 * np.median(a))
    s = (m * m).astype(np.complex64)
    n = int(ventana * FS)
    h = int(salto * FS)
    nf = 32768
    win = np.hanning(n).astype(np.float32)
    df = FS / nf
    off = int(round(4800 / df))
    rng = int(4000 / df)
    ks = np.arange(-rng, rng + 1)
    idx = np.arange(0, len(s) - n, h)
    tt, sc, fo = [], [], []
    for c0 in range(0, len(idx), 256):
        blk = idx[c0:c0 + 256]
        S = np.abs(sfft.fft(np.stack([s[i:i + n] * win
                  for i in blk]), nf, axis=1,
              workers=-1)) ** 2
        S /= np.median(S, 1, keepdims=True)
        v = np.sqrt(S[:, (ks - off) % nf] * S[:,
              (ks + off) % nf])
        j = v.argmax(1)
        tt += list(blk / FS + ventana / 2)
        sc += list(v[np.arange(len(blk)), j])
        fo += list(ks[j] * df / 2)
    out = []
    for i in np.argsort(-np.array(sc)):
        if sc[i] < UMBRAL_RAFAGA or len(
            out) >= MAX_CANDIDATAS:
            break
        if all(abs(tt[i] - r[0]) > 1.0 for r in out):
            out.append((float(tt[i]), float(sc[i]),
                  float(fo[i])))
    return out
```

### \_simbolos

Muestrea símbolos con el filtro adaptado.

```python
# --------------------------------------------------------
# -------- 3) cabecera coherente
def _simbolos(z, t0, t1, fo, fase):
    _, _, c0 = _secuencia()
    a = max(0, int(t0 * FS))
    b = min(len(z), int(t1 * FS))
    s = z[a:b] * np.exp(-2j * np.pi * fo * np.arange(a,
          b) / FS)
    y = fftconvolve(resample_poly(s, UP, 1), c0[::-1],
        "full")[len(c0) - 1:]
    return y[fase::SPS]
```

### buscar\_cabecera

Correlación coherente con la cabecera en todos los estados.

```python
def buscar_cabecera(z, t0, t1, fo, plantilla,
    fases=range(0, 20, 5), pols=(1, -1), bloque=32):
    """Maximo de |correlacion|^2 normalizada sobre
    posicion, fase de reloj, polaridad y los 131071
    estados del scrambler."""
    M, FM, _ = _secuencia()
    Ap = _canal(plantilla).astype(np.float32)
    L = len(Ap)
    mejor = None
    for fase in fases:
        y = _simbolos(z, t0, t1, fo, fase)
        npos = len(y) - L
        if npos <= 0:
            continue
        pw = np.convolve(np.abs(y) ** 2, np.ones(L),
            "valid")[:npos] + 1e-20
        for pol in pols:
            r = (y * (-1j
                  * pol) ** (
                  np.arange(len(y)) % 4)).astype(
                np.complex64)
            for c in range(0, npos, bloque):
                pos = np.arange(c, min(c + bloque, npos))
                W = np.stack([r[p:p + L] * Ap
                      for p in pos])
                FW = sfft.fft(np.conj(W), NFFT, axis=1,
                    workers=-1)
                corr = sfft.ifft(np.conj(FW)
                    * FM[None, :], axis=1, workers=-1,
                    overwrite_x=True)[:, :PER]
                v = np.abs(corr) ** 2 / pw[pos][:, None]
                i = np.unravel_index(v.argmax(), v.shape)
                if mejor is None or v[i] > mejor[
                    "puntaje"]:
                    mejor = {"puntaje": float(v[i]),
                        "p": int(pos[i[0]]),
                        "k": int(i[1]), "fase": fase,
                        "pol": pol, "fo": fo, "t0": t0}
    return mejor
```

### \_preparar

Ajusta frecuencia, fase y amplitud, y fija el estado inicial.

```python
def _preparar(z, e, plantilla, ddf=0.0):
    """Ajusta fase y frecuencia con la cabecera y
    devuelve la señal normalizada y el estado
    inicial del decodificador."""
    M, _, _ = _secuencia()
    L = len(plantilla); p = e["p"]
    y = _simbolos(z, e["t0"],
        e["t0"] + (p + L) / BAUD + 0.20, e["fo"],
        e["fase"])
    r = y * (-1j * e["pol"]) ** (np.arange(len(y)) % 4)
    a = _canal(plantilla) * M[(np.arange(L)
          + e["k"]) % PER]
    n = np.arange(L)
    seg = r[p:p + L]
    fr = np.arange(-25, 25.01, 0.25)
    df = fr[int(np.argmax(
            [abs(np.sum(seg * a * np.exp(-2j * np.pi * f
                * n / BAUD))) for f in fr]))] + ddf
    c = np.sum(seg * a * np.exp(-2j * np.pi * df * n
          / BAUD))
    A = abs(c) / L
    rr = r * np.exp(-1j * (np.angle(c) + 2 * np.pi * df
          * (np.arange(len(r)) - p) / BAUD))
    ruido = max(np.mean(np.abs(rr[p:p + L] - A * a) ** 2),
        1e-20)
    s = np.r_[0, ((a[1:] * a[:-1]) > 0).astype(np.int64)]
    nr = s[17:] ^ s[5:-12] ^ s[:-17]
    hist = 0
    for i in range(17):
        hist |= int(s[L - 1 - i]) << i
    unos = 0
    for b in plantilla[::-1]:
        if not b:
            break
        unos += 1
    return {"y": (rr / A).astype(np.complex64),
        "s2": float(ruido / A ** 2), "ini": p + L,
        "hist": hist, "lv": int(nr[-1]),
        "a": float(a[-1]), "unos": unos,
        "esn0_db": float(10 * np.log10(A ** 2 / ruido))}
```

### \_paso

Avanza un bit en todos los caminos de la búsqueda.

```python
# --------------------------------------------------------
# -------- 4) decodificador por secuencias
def _paso(S, y, s2, g1, g2, bits, mask):
    """avanza un bit de datos (con relleno HDLC) en los
    caminos marcados; cada camino sigue su propia
    fase"""
    hist, lv, a, unos, pos, met, ph, nu = S

    def uno(bv, m):
        nonlocal hist, lv, a, pos, met, ph, nu
        lv = np.where(m, lv ^ (1 - bv), lv)
        s = lv ^ ((hist >> 11) & 1) ^ ((hist >> 16) & 1)
        hist = np.where(m, ((hist << 1) | s) & 0x1FFFF,
            hist)
        a = np.where(m, a * (2 * s - 1),
            a).astype(np.float32)
        v = y[np.minimum(pos,
              len(y) - 1)] * (np.cos(ph) - 1j
            * np.sin(ph))
        x = (4 / s2) * v.real * a
        inc = np.where(pos < len(y),
            0.6931 - np.logaddexp(0, -x), -0.7)
        met = np.where(m, met + inc,
            met).astype(np.float32)
        if g1:
            err = np.clip(v.imag * a, -1.2,
                1.2) * np.tanh(np.abs(x) / 2)
            nu = np.where(m, nu + g2 * err,
                nu).astype(np.float32)
            ph = np.where(m, ph + g1 * err + nu,
                ph).astype(np.float32)
        pos = np.where(m, pos + 1, pos)

    uno(bits, mask)
    unos = np.where(mask, np.where(bits == 1, unos + 1,
          0), unos)
    relleno = mask & (unos == 5)
    if relleno.any():
        uno(np.zeros_like(lv), relleno)
        unos = np.where(relleno, 0, unos)
    return (hist, lv, a, unos, pos, met, ph, nu)
```

### decodificar\_secuencia

Búsqueda en haz del texto.

```python
def decodificar_secuencia(pre, hdr, g1=0.015, g2=0.0001,
    ancho=3500, maxlen=130, final=1200):
    """Devuelve (metrica, texto) del mejor camino que
    termina en FCS+banderas."""
    y = pre["y"]; s2 = pre["s2"]
    i64 = lambda v: np.array([v], np.int64)
    f32 = lambda v: np.array([v], np.float32)
    S = (i64(pre["hist"]), i64(pre["lv"]), f32(pre["a"]),
        i64(pre["unos"]), i64(pre["ini"]), f32(0), f32(0),
        f32(0))
    texto = np.zeros((1, 0), np.int8)
    na = len(_CODES)
    mejor = (-np.inf, "")
    for n in range(maxlen):
        B = len(S[0])
        T = tuple(np.repeat(v, na) for v in S)
        ch = np.tile(_CODES, B)
        idx = np.tile(np.arange(na), B)
        todos = np.ones(B * na, bool)
        for i in range(8):
            T = _paso(T, y, s2, g1, g2, (ch >> i) & 1,
                todos)
        met = T[5] + _PRIOR[idx]; k = min(ancho, len(met))
        sel = np.argpartition(-met, k - 1)[:k]
        sel = sel[np.argsort(-met[sel])]
        S = tuple(v[sel] for v in T)
        S = S[:5] + (met[sel],) + S[6:]
        texto = np.concatenate([texto[sel // na],
              idx[sel][:, None].astype(np.int8)], 1)
        # intento de cierre: FCS calculado + banderas
        if n >= 1:
            m = min(final, len(sel))
            cad = ["".join(ALFA[j] for j in texto[q])
                for q in range(m)]
            fcs = np.array(
                [K.crc16_x25(hdr + c.encode("ascii"))
                  for c in cad], np.int64)
            F = tuple(v[:m].copy() for v in S)
            todo = np.ones(m, bool)
            for i in range(16):
                F = _paso(F, y, s2, g1, g2,
                    (fcs >> i) & 1, todo)
            hist, lv, a, _, pos, mt, ph, nu = F
            for _ in range(2):
                for b in (0, 1, 1, 1, 1, 1, 1, 0):
                    lv = lv ^ (1 - b)
                    s = lv ^ ((hist >> 11)
                        & 1) ^ ((hist >> 16) & 1)
                    hist = ((hist << 1) | s) & 0x1FFFF
                    a = a * (2 * s - 1)
                    v = y[np.minimum(pos,
                          len(y) - 1)] * (np.cos(ph) - 1j
                        * np.sin(ph))
                    x = (4 / s2) * v.real * a
                    mt = mt + np.where(pos < len(y),
                        0.6931 - np.logaddexp(0, -x),
                        -0.7)
                    pos = pos + 1
                    ph = ph + nu
            j = int(np.argmax(mt))
            if mt[j] - 4.0 > mejor[0]:
                mejor = (float(mt[j] - 4.0), cad[j])
        if n > 30 and S[5][0] < mejor[0] - 25:
            break
    return mejor
```

### acordar

Acuerdo campo a campo con nivel de confianza.

```python
# --------------------------------------------------------
# -------- acuerdo y reglas de aceptacion
def acordar(textos, total=None):
    """Campo a campo: valor mayoritario mientras al
    menos 3 de 5 lecturas coincidan. La confianza
    nunca sube hacia el final. En balizas U: campos
    0-8 'firme' solo con 4 o mas votos; 9-10 como
    mucho 'probable'; despues 'dudoso'. Los otros
    tipos no se han probado con señal real: como
    mucho 'probable'."""
    total = total or len(textos)
    partes = [t.split(",") for t in textos]
    if not partes:
        return []
    tipo = Counter(p[0] for p in partes).most_common(1)[
        0][0]
    out = []; nivel = 0; vivos = partes
    for i in range(20):
        votos = Counter(p[i].strip("\r\n") for p in vivos
            if len(p) > i)
        if not votos:
            break
        valor, n = votos.most_common(1)[0]
        if n < max(2,
            int(np.ceil(0.6 * total))) or not valor:
            break
        # en la baliza U el resto son enteros
        if tipo == "U" and i not in (0,
            9) and not re.fullmatch(r"-?\d+", valor):
            break
        este = 0 if n >= int(np.ceil(0.8 * total)) else 1
        if tipo == "U":
            este = max(este,
                0 if i <= 8 else 1 if i <= 10 else 2)
        else:
            este = max(este, 1)
        nivel = max(nivel, este)
        out.append({"indice": i, "valor": valor,
              "votos": n, "de": total,
              "confianza": ("firme", "probable",
                "dudoso")[nivel]})
        vivos = [p for p in vivos if len(p) > i
            and p[i].strip("\r\n") == valor]
    return out
```

### coherencia\_contadores

Compara contadores de balizas U con el tiempo grabado.

```python
def coherencia_contadores(rafagas, tolerancia=2.0):
    """Entre balizas U, el contador total debe avanzar
    lo mismo que el tiempo de la grabacion. Devuelve
    lista de comparaciones."""
    us = [r for r in rafagas if r["tipo"] == "U"
        and len(r["campos"]) >= 3]
    out = []
    for a, b in zip(us, us[1:]):
        try:
            d = int(b["campos"][2]["valor"]) - int(
                a["campos"][2]["valor"])
        except ValueError:
            continue
        dt_ = b["t"] - a["t"]
        out.append({"entre": [round(a["t"], 1),
                round(b["t"], 1)], "contador_s": d,
              "grabacion_s": round(dt_, 2),
              "coincide": bool(
                abs(d - dt_) <= tolerancia)})
    return out
```

### buscar

Flujo completo de señal débil.

```python
# --------------------------------------------------------
# -------- programa principal
def buscar(z, fd=None, log=print,
    progreso=lambda p: None):
    """z = IQ complejo a 48 kS/s centrado en el
    satelite. fd = Doppler corregido por muestra
    (Hz) o None si no se corrigio. Devuelve
    {rafagas:[...], descartadas:int, candidatas:int,
    coherencia:[...], limpieza:bool}."""
    z = np.asarray(z).astype(np.complex64)
    z = z / (np.sqrt(np.mean(np.abs(z) ** 2)) + 1e-12)
    if fd is not None:
        log("KOSTKA señal débil: atenuando "
            "interferencias fijas en tierra…")
        zl = limpiar(z, fd)
    else:
        zl = z
    progreso(0.04)
    cand = detectar_rafagas(zl)
    log(f"KOSTKA señal débil: {len(cand)} ráfaga(s) "
        f"candidata(s) de 9600 Bd")
    progreso(0.08)
    entradas = [zl.astype(np.complex128), None]
    pl = _bits(bytes_cabecera(), 24)
    pl_falsa = _bits(bytes_cabecera(INDICATIVO_FALSO), 24)
    hdr = bytes_cabecera()
    rafagas, descartadas = [], 0
    for num, (T, punt, fo) in enumerate(sorted(cand)):
        base = 0.08 + 0.92 * num / max(1, len(cand))
        tramo = 0.92 / max(1, len(cand))
        progreso(base)
        if T < 0.2 or T * FS > len(z) - int(0.4 * FS):
            continue
        e = buscar_cabecera(entradas[0], T - VENTANA[0],
            T + VENTANA[1], fo, pl)
        if not e or e["puntaje"] < UMBRAL_CABECERA:
            descartadas += 1
            continue
        if entradas[1] is None:
            entradas[1] = fftconvolve(entradas[0],
                firwin(255, 6500, fs=FS), "same")
        lecturas = []
        for i, (g1, g2, ddf,
            filtro) in enumerate(CONFIGS):
            pre = _preparar(entradas[filtro], e, pl, ddf)
            lecturas.append(decodificar_secuencia(pre,
                  hdr, g1, g2)[1])
            progreso(base + tramo * (0.3 + 0.6 * (i + 1)
                  / len(CONFIGS)))
            # si las dos primeras lecturas no tienen forma
            # de baliza, no merece seguir
            if i == 1 and not any(PREFIJOS.match(t)
                for t in lecturas):
                break
        buenas = [t for t in lecturas
            if PREFIJOS.match(t)]
        campos = acordar(buenas,
            len(CONFIGS)) if len(buenas) >= 3 else []
        if len(campos) < 3:
            descartadas += 1
            continue
        ef = buscar_cabecera(entradas[0], T - VENTANA[0],
            T + VENTANA[1], fo, pl_falsa)
        falso = ef["puntaje"] if ef else 0.0
        if e["puntaje"] < MARGEN_FALSO * falso:
            log(f"KOSTKA señal débil: ráfaga {T:.1f} s "
                f"descartada (el indicativo falso "
                f"puntúa {falso:.0f} frente a "
                f"{e['puntaje']:.0f})")
            descartadas += 1
            continue
        t_cab = e["t0"] + (e["p"] * SPS + e["fase"]) / (FS
            * UP)
        r = {"t": float(t_cab),
            "tipo": campos[0]["valor"], "campos": campos,
            "texto": ",".join(c["valor"] for c in campos),
            "puntaje_cabecera": round(e["puntaje"], 1),
            "puntaje_indicativo_falso": round(falso, 1),
            "puntaje_rafaga": round(punt),
            "lecturas": lecturas}
        rafagas.append(r)
        log(f"KOSTKA señal débil: ráfaga {t_cab:.1f} s "
            f"-> {r['texto']}  (sin CRC verificado)")
    progreso(1.0)
    return {"rafagas": rafagas, "candidatas": len(cand),
        "descartadas": descartadas,
        "coherencia": coherencia_contadores(rafagas),
        "limpieza": fd is not None}
```

## radiopases/kostka\_pase.py

Análisis completo de un pase de KOSTKA y su reporte.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Analisis completo de un pase de KOSTKA y carpeta de
reporte para el equipo (no envia nada: lo envia el
usuario)."""
import csv, datetime as dt, json, zipfile
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import (butter, resample_poly,
    sosfiltfilt, welch)
from . import config as C, cw, kostka, kostka_debil

NOMBRES = {"uptime_min": ("U", "Tiempo total encendido",
      "min"), "reinicios": ("R", "Reinicios del radio",
      ""), "temp_mcu_c": ("T",
      "Temperatura del microcontrolador", "°C"),
    "temp_pa_c": ("P", "Temperatura del amplificador",
      "°C")}
EN = {"uptime_min": "total uptime (min)",
    "reinicios": "radio resets",
    "temp_mcu_c": "MCU temperature (degC)",
    "temp_pa_c": "PA temperature (degC)"}
```

### leer\_iq

Lee un WAV estéreo como IQ.

```python
def leer_iq(ruta):
    """(fs, IQ complejo) de un WAV estereo I=izquierda
    Q=derecha, o None."""
    try:
        fs, q = wavfile.read(str(ruta), mmap=True)
    except Exception:
        return None
    if q.ndim != 2 or q.shape[1] != 2 or fs < 38400:
        return None
    return fs, q[:, 0].astype(np.float32) + 1j * q[:,
        1].astype(np.float32)
```

### ancho\_iq

Estima el ancho que conserva el IQ.

```python
def ancho_iq(fs, z):
    """Semiancho (Hz) hasta donde el IQ conserva su
    ruido de fondo. Detecta un filtro de canal
    estrecho."""
    n = min(len(z), int(fs * 60)); ini = (len(z) - n) // 2
    f, p = welch(np.asarray(z[ini:ini + n]), fs,
        nperseg=4096, return_onesided=False,
        average="median")
    o = np.argsort(f)
    f = f[o]
    p = 10 * np.log10(p[o] + 1e-20)
    ref = np.median(p[(np.abs(f) > 1000)
          & (np.abs(f) < 3500)])
    anchos = []
    for signo in (1, -1):
        m = signo * f > 1000
        fa = np.abs(f[m])
        pa = p[m]
        orden = np.argsort(fa)
        fa, pa = fa[orden], pa[orden]
        suave = np.convolve(pa, np.ones(9) / 9, "same")
        cae = np.flatnonzero((suave < ref - 10)
            & (fa > 2000))
        anchos.append(float(fa[cae[0]]) if len(cae)
            else fs / 2)
    return min(anchos)
```

### doppler\_por\_muestra

Doppler calculado para cada muestra.

```python
def doppler_por_muestra(tle, utc0, n, fs, f_hz, perfil):
    """Doppler (Hz, positivo = se recibe por encima)
    muestra a muestra, calculado con el TLE."""
    import ephem
    from . import sat
    o, _, _ = sat.observador(perfil)
    s = ephem.readtle(*tle)
    ts = np.arange(0, n / fs + 2.0, 1.0)
    fd = []
    for k in ts:
        o.date = utc0 + dt.timedelta(seconds=float(k))
        s.compute(o)
        fd.append(-s.range_velocity / 299792458 * f_hz)
    return np.interp(np.arange(n) / fs, ts, fd)
```

### senal\_debil

Prepara el IQ y lanza la lectura débil.

```python
def senal_debil(fs, z, utc0, tle, perfil, rx, f_hz, log,
    progreso):
    """Prepara el IQ (48 kS/s, centrado en el satelite)
    y lanza el decodificador de señal debil."""
    if fs != 48000:
        z = resample_poly(np.asarray(z), 48000, fs)
        fs = 48000
    z = np.asarray(z).astype(np.complex64); fd = None
    corregido = (rx or {}).get("doppler_correction")
    if corregido is not None and tle:
        fd = doppler_por_muestra(tle, utc0, len(z), fs,
            f_hz, perfil)
        # IQ sin corregir: se corrige aqui
        if not corregido:
            z = (z * np.exp(-2j * np.pi * np.cumsum(fd)
                  / fs)).astype(np.complex64)
    return kostka_debil.buscar(z, fd, log=log,
        progreso=progreso)
```

### campos\_debil

Añade nombre, unidad y escala a los campos leídos.

```python
def campos_debil(r):
    """Une cada campo leido con su nombre, unidad y
    escala segun la documentacion de KOSTKA."""
    tipo = r["tipo"]
    claves = [c["valor"] for c in r["campos"]]
    if tipo == "U":
        claves = (claves + ["?"] * 14)[:14]
    base = kostka.parsear_telemetria(",".join(claves))
    por_indice = base["campos"] if tipo == "U" else [
        None] + base["campos"]
    out = []
    for c in r["campos"]:
        d = por_indice[c["indice"]] if c["indice"] < len(
            por_indice) else None
        out.append({**c,
              "etiqueta": d["etiqueta"] if d
              else ("Tipo" if c["indice"] == 0
                else f"Campo {c['indice'] + 1}"),
              "unidad": d["unidad"] if d else "",
              "mostrado": d["valor"] if d
              else c["valor"]})
    return out
```

### analizar

CW, AX.25 y, si procede, señal débil.

```python
def analizar(x, ruta_iq, utc0, tle, perfil, carpeta_res,
    log=print, progreso=lambda p: None, rx=None,
    f_hz=436.87e6, debil_on=True,
    progreso_debil=lambda p: None):
    from . import sat
    avisos = []
    iso = lambda t: t.isoformat(timespec="seconds")
    mensajes = kostka.decodificar_cw_completo(x)
    for k, m in enumerate(mensajes, 1):
        u = utc0 + dt.timedelta(seconds=m["t0"])
        elev, _, _ = sat.en_instante(tle, u, perfil)
        m.update({"n": k, "utc": iso(u),
              "elev": round(elev)})
        if "uptime_min" in m["campos"]:
            m["arranque_estimado_utc"] = iso(
                kostka.arranque_estimado(u,
                  m["campos"]["uptime_min"]))
        a = max(0, int((m["t0"] - 1) * 48000))
        b = min(len(x), int((m["t1"] + 1) * 48000))
        if not m.get("deriva"):
            y = sosfiltfilt(butter(4,
                  [m["tono_hz"] - 80, m["tono_hz"] + 80],
                  "band", fs=48000, output="sos"), x[a:b])
            y = np.clip(y / (np.percentile(np.abs(y),
                    99.7) + 1e-12) * 0.85, -0.95, 0.95)
            w = carpeta_res / f"kostka_cw_{k}.wav"
            cw.guardar_wav(y, w)
            m["audio"] = str(w.resolve().relative_to(
                  C.DATOS.resolve())).replace("\\", "/")
        log(f"KOSTKA CW #{k}: "
            f"{m['t0']:.0f}-{m['t1']:.0f} s, "
            f"{m['wpm']} ppm, datos "
            f"{m['campos'] or 'ninguno'}")
    progreso(0.3)

    iq = leer_iq(ruta_iq) if ruta_iq else None
    ancho = None
    if iq:
        fs, z = iq
        ancho = ancho_iq(fs, z)
        fuente = "IQ de banda base"
        if ancho < 7000:
            avisos.append(f"Tu IQ está filtrado: ya cae "
                f"10 dB a ±{ancho / 1000:.1f} kHz. La "
                f"telemetría de 9600 baudios necesita "
                f"al menos ±7 kHz (se recomienda un "
                f"receptor de 20 kHz en total): "
                "con esta grabación es muy difícil o "
                "imposible decodificarla. En el "
                "próximo pase no uses el modo CW 8k.")
        senal, es_iq = z, True
    else:
        fs, senal, es_iq, fuente = (48000, x, False,
            "audio")
        avisos.append("No hay archivo IQ. La telemetría "
            "de 9600 baudios solo puede salir de un "
            "audio de discriminador FM sin filtro de "
            "voz ni de-énfasis; " "con audio en modo "
            "CW/USB o de un radio portátil lo normal "
            "es que no salga. Carga el ZIP completo de "
            "la captura SDR (incluye el IQ).")
    log(f"KOSTKA 9600 Bd: buscando tramas AX.25 G3RUH "
        f"en el {fuente}…")
    unicas = kostka.decodificar_g3ruh(senal, fs, es_iq,
        progreso=lambda p: progreso(0.3 + 0.7 * p))
    tramas, otras, azar = kostka.clasificar_tramas(unicas,
        perfil.get("indicativo", ""))
    for f in tramas + otras:
        f["utc"] = iso(utc0
            + dt.timedelta(seconds=f["t"]))
    log(f"KOSTKA 9600 Bd: {len(tramas)} trama(s) de "
        f"OK0KST, {len(otras)} de otras estaciones, "
        f"{azar} coincidencia(s) de CRC sin indicativo "
        f"(descartadas)")
    baliza = [f for f in tramas if f["tipo"] == "baliza"]
    digi = [f for f in tramas
        if f["tipo"] == "digipeater"]

    debil = None
    if debil_on and iq and not baliza and ancho >= 7000:
        log("KOSTKA: el decodificador normal no sacó "
            "balizas; empieza la lectura de señal "
            "débil (puede tardar entre 5 y 15 minutos)")
        try:
            debil = senal_debil(iq[0], iq[1], utc0, tle,
                perfil, rx, f_hz, log, progreso_debil)
            for r in debil["rafagas"]:
                u = utc0 + dt.timedelta(seconds=r["t"])
                r["utc"] = iso(u)
                r["campos"] = campos_debil(r)
                r["elev"] = round(sat.en_instante(tle, u,
                      perfil)[0])
            log(f"KOSTKA señal débil: "
                f"{len(debil['rafagas'])} baliza(s) "
                f"leída(s) sin CRC verificado, "
                f"{debil['descartadas']} candidata(s) "
                f"descartada(s)")
        except Exception as e:
            log(f"KOSTKA señal débil: error "
                f"{type(e).__name__}: {e}")
            avisos.append(f"La lectura de señal débil "
                f"falló ({type(e).__name__}).")
    return {"debil": debil, "cw": mensajes,
        "tramas": tramas, "otras_tramas": otras,
        "crc_descartadas": azar, "fuente_9k6": fuente,
        "iq_semiancho_hz": None if ancho is None
        else round(ancho), "avisos": avisos,
        "qsl_paquetes": bool(baliza or digi),
        "n_balizas": len(baliza), "n_digi": len(digi)}
```

### veredicto

Frase de veredicto para KOSTKA, o nada.

```python
def veredicto(k):
    if k["tramas"]:
        return (f"KOSTKA: TRAMA AX.25 DECODIFICADA "
            f"({len(k['tramas'])})")
    if (k.get("debil") or {}).get("rafagas"):
        return (f"KOSTKA: TELEMETRÍA 9600 RECUPERADA "
            f"SIN CRC ({len(k['debil']['rafagas'])} "
            f"baliza(s), por confirmar)")
    if k["cw"]:
        n = max(len(m["campos"]) for m in k["cw"])
        return (f"KOSTKA: BALIZA CW "
            f"{'DECODIFICADA' if n == 4 else 'PARCIAL'}"
            f" ({n}/4 datos)")
    return None
```

### resumen\_md

Sección de KOSTKA del resumen.

```python
def resumen_md(k):
    L = ["", "## KOSTKA"]
    for m in k["cw"]:
        L.append(f"- CW #{m['n']} · {m['utc'][11:19]} "
            f"UTC · elevación {m['elev']}° · "
            f"{m['wpm']} ppm")
        L.append(f"  - lectura de ejemplo: "
            f"`{m['texto_literal']}`")
        for c, v in _ordenados(m):
            L.append(f"  - {NOMBRES[c][0]} · "
                f"{NOMBRES[c][1]}: **"
                f"{f'{v} {NOMBRES[c][2]}'.strip()}** — "
                f"{_confianza(m, c)}")
        if m.get("arranque_estimado_utc"):
            L.append(f"  - encendido total contado "
                f"hacia atrás: "
                f"{m['arranque_estimado_utc'].replace(
                    'T', ' ')}"
                f" UTC (no descuenta apagados)")
    if not k["cw"]:
        L.append("- CW: no se reconoció la baliza")
    L.append(f"- Telemetría 9600 Bd "
        f"({k['fuente_9k6']}): {k['n_balizas']} baliza("
        f"s), {k['n_digi']} por digipeater")
    for f in k["tramas"]:
        L.append(f"  - {f['utc'][11:19]} UTC · "
            f"{f['tipo']} · {f['origen']}>"
            f"{f['destino']} · `{f['info_texto']}`")
        for c in (f.get("telemetria") or {}).get("campos",
            []):
            L.append(f"    - {c['etiqueta']}: "
                f"{c['valor']} {c['unidad']}")
    L += resumen_debil(k)
    L += [f"- ⚠ {a}" for a in k["avisos"]]
    return L
```

### resumen\_debil

Sección de señal débil del resumen.

```python
def resumen_debil(k):
    d = k.get("debil")
    if not d:
        return []
    if not d["rafagas"]:
        return [f"- Señal débil: {d['candidatas']} "
            f"ráfaga(s) candidata(s), ninguna se pudo "
            f"leer"]
    L = ["", "### Lectura de señal débil (SIN CRC "
        "verificado, por confirmar)"]
    for r in d["rafagas"]:
        L.append(f"- {r['utc'][11:19]} UTC · elevación "
            f"{r.get('elev', '?')}° · cabecera "
            f"{r['puntaje_cabecera']} (indicativo "
            f"falso {r['puntaje_indicativo_falso']})")
        L.append(f"  - `{r['texto']}`")
        for c in r["campos"]:
            L.append(f"    - {c['etiqueta']}: "
                f"{c['mostrado']} {c['unidad']} — "
                f"{c['confianza']} ({c['votos']}/"
                f"{c['de']} lecturas)")
    for c in d["coherencia"]:
        L.append(f"- Contadores: avanzan "
            f"{c['contador_s']} s y en tu grabación "
            f"pasaron {c['grabacion_s']} s -> "
            f"{'COINCIDE' if c['coincide']
                else 'NO coincide'}"
          )
    L.append("- El FCS se calcula dentro de la "
        "búsqueda: no demuestra que la lectura sea "
        "correcta.")
    return L
```

### \_ordenados

Campos CW en el orden U, R, T, P.

```python
def _ordenados(m):
    return [(c, m["campos"][c]) for c in NOMBRES
        if c in m["campos"]]
```

### \_confianza

Describe el respaldo de un campo CW.

```python
def _confianza(m, c):
    d = m["detalle"][c]
    t = (f"coincide en {d['lecturas']} de {d['de']} "
        f"lecturas")
    if not d["literales"]:
        t += ("; SOLO al recuperar un punto desvanecido "
            "(dudoso)")
    if c == "uptime_min" and m.get("u_inferida"):
        t += ("; la letra U no se leyó limpia (se "
            "infiere por el formato)")
    return t
```

### \_kiss

Codifica tramas en formato KISS.

```python
def _kiss(tramas):
    out = bytearray()
    for f in tramas:
        d = bytes.fromhex(f["hex"]).replace(b"\xdb",
            b"\xdb\xdd").replace(b"\xc0", b"\xdb\xdc")
        out += b"\xc0\x00" + d + b"\xc0"
    return bytes(out)
```

### crear\_reporte

Carpeta y ZIP del reporte para el equipo.

```python
def crear_reporte(res, destino):
    """Carpeta (y ZIP) con el borrador del correo en
    ingles y los datos. Solo locator de 4
    caracteres."""
    k = res.get("kostka")
    dr = ((k or {}).get("debil")
        or {}).get("rafagas") or []
    if not k or not (k["cw"] or k["tramas"] or dr):
        return None
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    for viejo in destino.iterdir():
        if viejo.is_file():
            viejo.unlink()
    perfil = C.cargar_perfil()
    call = perfil.get("indicativo", "")
    grid = C.grid_publico(perfil)
    e = res["estacion"]
    firma = (perfil.get("nombre") or "[your name]")
    ini = res["inicio_utc"][:19].replace("T", " ")
    if k["qsl_paquetes"]:
        asunto = (f"KOSTKA AX.25 reception report - "
            f"{call} - {ini[:10]}")
        intro = (f"I decoded {k['n_balizas']} beacon "
            f"frame(s) and {k['n_digi']} digipeated "
            f"frame(s), each with a valid CRC-16, and "
            f"I am glad to send them to you. "
            "If you issue QSL cards for packet "
            "reception, I would be happy to receive "
            "one.")
    elif dr:
        asunto = (f"KOSTKA 9k6 reception report (no "
            f"verified CRC) - {call} - {ini[:10]}")
        intro = ("I would like to share a partial "
            "reception of your 9k6 beacon. The signal "
            "was too weak for a standard decoder, so I "
            "used a soft-decision " "sequence decoder. I "
            "do NOT have a frame with an independently "
            "verified CRC: please check the values "
            "below against your logs. " "If you issue "
            "QSL cards and this kind of reception "
            "qualifies, I would be very happy to "
            "receive one.")
    else:
        asunto = (f"KOSTKA CW reception report - {call} "
            f"- {ini[:10]}")
        intro = ("I would like to share a reception of "
            "your CW beacon. I did not decode any "
            "AX.25 packet in this recording, so this "
            "is a CW report only.")
    L = [f"SUBJECT: {asunto}", "", "Dear KOSTKA team,",
        "", intro, "", f"Station: {call}, locator {grid}",
        f"Radio: {e.get('radio', '')}   Antenna: "
        f"{e.get('antena', '')}", f"Recording start: "
        f"{ini} UTC   Frequency: {res['freq_mhz']:.3f} "
        f"MHz", ""]
    for m in k["cw"]:
        L.append(f"CW beacon at {m['utc'][11:19]} UTC "
            f"(elevation about {m['elev']} deg, about "
            f"{round(m['wpm'])} WPM):")
        for c, v in _ordenados(m):
            d = m["detalle"][c]
            nota = (f"agreed in {d['lecturas']} of "
                f"{d['de']} decoder settings")
            if not d["literales"]:
                nota += ("; ONLY after recovering a "
                    "faded dot - please treat as "
                    "uncertain")
            if c == "uptime_min" and m.get("u_inferida"):
                nota += ("; the letter U was not copied "
                    "cleanly, inferred from your format")
            L.append(f"  - {EN[c]}: {v}  ({nota})")
    if k["cw"]:
        L += ["", "Method: my own software reads the "
            "audio with several filter and threshold "
            "settings and takes the majority value, "
            "using the published beacon format. It is "
            "not a blind copy."]
    if k["tramas"]:
        L += ["", "AX.25 frames (details in frames.csv "
            "and frames.kss, KISS format):"]
        L += [f"  - {f['utc'].replace('T', ' ')} UTC  "
            f"{f['origen']}>{f['destino']}"
            f"{(' via ' + ','.join(f['via'])) if f['via']
                else ''}"
            f"  {f['info_texto'][:90]}"
            for f in k["tramas"][:40]]
    if dr:
        L += ["", "9k6 beacons recovered by soft "
            "decision (no verified CRC; doubtful "
            "fields omitted):"]
        for r in dr:
            L.append(f"  - {r['utc'].replace('T', ' ')} "
                f"UTC (elevation about "
                f"{r.get('elev', '?')} deg): "
                + ",".join(c["valor"] for c in r["campos"]
                  if c["confianza"] != "dudoso"))
            prob = [str(c["indice"] + 1)
                for c in r["campos"]
                if c["confianza"] == "probable"]
            if prob:
                L.append(f"    (less certain CSV "
                    f"positions: {', '.join(prob)})")
        for c in k["debil"]["coherencia"]:
            if c["coincide"]:
                L.append(f"  The uptime counters "
                    f"advance by {c['contador_s']} s; "
                    f"the bursts are "
                    f"{c['grabacion_s']:.1f} s apart "
                    f"in my recording.")
        L.append("  The FCS is computed inside the "
            "decoder search, so it is not evidence by "
            "itself.")
    L += ["", "I can also send the audio or IQ recording "
        "if it is useful.", "", "73,",
        f"{firma} - {call}"]
    (destino / "email_draft_EN.txt").write_text(
        "\n".join(L) + "\n", encoding="utf-8")
    if k["cw"]:
        with open(destino / "cw_beacon.csv", "w",
            newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["utc", "field", "value",
                  "agreeing_settings", "total_settings",
                  "settings_without_recovery",
                  "example_copy"])
            for m in k["cw"]:
                for c, v in m["campos"].items():
                    d = m["detalle"][c]
                    w.writerow([C.celda_csv(x)
                          for x in (m["utc"], EN[c], v,
                            d["lecturas"], d["de"],
                            d["literales"],
                            m["texto_literal"])])
    if dr:
        with open(destino
            / "weak_signal_fields_NO_CRC.csv", "w",
            newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["utc", "position", "field_raw",
                  "confidence", "agreeing_readings",
                  "total_readings", "crc_verified"])
            for r in dr:
                for c in r["campos"]:
                    w.writerow([r["utc"], c["indice"] + 1,
                          C.celda_csv(c["valor"]),
                          {"firme": "high",
                            "probable": "medium",
                            "dudoso": "low"}[
                            c["confianza"]], c["votos"],
                          c["de"], "no"])
    if k["tramas"]:
        with open(destino / "frames.csv", "w", newline="",
            encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["utc", "type", "source",
                  "destination", "via", "info_text",
                  "hex_without_crc"])
            for f in k["tramas"]:
                w.writerow([C.celda_csv(x)
                      for x in (f["utc"], f["tipo"],
                        f["origen"], f["destino"],
                        " ".join(f["via"]),
                        f["info_texto"], f["hex"])])
        (destino / "frames.kss").write_bytes(
            _kiss(k["tramas"]))
    estado = ("SI: hay paquetes AX.25 verificados (CRC "
        "correcto e indicativo OK0KST). Puedes pedir "
        "la QSL de paquetes." if k["qsl_paquetes"]
        else "POR CONFIRMAR: hay lecturas de señal debil "
        "SIN CRC verificado. El borrador lo dice "
        "claramente y deja que el equipo decida; no "
        "las presentes como paquetes verificados." if dr
        else "TODAVIA NO: no hay paquetes AX.25 ni uso "
        "del digipeater en esta grabacion. El borrador "
        "es solo un reporte de CW y no pide esa QSL.")
    es = ["REPORTE PARA KOSTKA - LEEME", "",
        f"¿Cumple para la QSL de paquetes? {estado}", "",
        "Nada se ha enviado. Pasos:", "1. Revisa email_dr"
        "aft_EN.txt y compara los datos con tu audio.",
        "2. Envialo tu al contacto oficial del equipo: "
        "pega el texto y adjunta los CSV (y frames.kss "
        "si existe).", "3. SatNOGS: para aportar como "
        "estacion necesitas crear tu cuenta y tu "
        "propia estacion (https://wiki.satnogs.org/Main"
        "_Page); la app no lo hace por ti ni sube "
        "datos.", "", "Avisos de esta grabacion:"] + [
        f"- {a}" for a in k["avisos"]]
    (destino / "LEEME_ES.txt").write_text("\n".join(es)
        + "\n", encoding="utf-8")
    with zipfile.ZipFile(destino / f"reporte_KOSTKA_"
        f"{call}_{res['inicio_utc'][:10]}.zip", "w",
        zipfile.ZIP_DEFLATED) as zf:
        for f in destino.iterdir():
            if f.suffix in (".csv",
                ".kss") or f.name == "email_draft_EN.txt":
                zf.write(f, f.name)
    return destino
```

## radiopases/funcube.py

Telemetría de AO-73 / FUNcube-1.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""AO-73 / FUNcube-1 (BPSK 1200, AO-40 FEC): tramas
verificadas por Reed-Solomon, telemetria, mensaje e
historia de orbita.

Dos caminos: gr_satellites tal cual (referencia) y
un demodulador propio que mide la portadora y el
reloj de simbolos reales de la grabacion y entrega
los simbolos al MISMO bloque Viterbi + Reed-Solomon
de gr_satellites."""
import argparse, csv, datetime as dt, math, subprocess, \
    sys
from pathlib import Path
import numpy as np
from scipy.signal import firwin, fftconvolve
from scipy import fft as sfft
from . import config as C

NORAD = 39444
FS = 9600
SYMS = 1200.0
```

### es\_funcube

Reconoce AO-73 / FUNcube-1.

```python
def es_funcube(norad, nombre=""):
    return int(norad or 0) == NORAD or "FUNCUBE-1" in (
        nombre or "").upper() or "AO-73" in (nombre
        or "").upper()
```

### \_rrc

Filtro raíz de coseno alzado.

```python
def _rrc(alfa, sps=8, span=10):
    t = np.arange(-span * sps, span * sps + 1) / sps
    with np.errstate(all="ignore"):
        h = (np.sin(np.pi * t * (1 - alfa)) + 4 * alfa * t
            * np.cos(np.pi * t * (1 + alfa))) / (np.pi * t
            * (1 - (4 * alfa * t) ** 2))
    h[t == 0] = 1 - alfa + 4 * alfa / np.pi
    m = np.isclose(np.abs(t), 1 / (4 * alfa))
    h[m] = alfa / np.sqrt(2) * ((1 + 2 / np.pi)
        * np.sin(np.pi / 4 / alfa) + (1 - 2 / np.pi)
        * np.cos(np.pi / 4 / alfa))
    return h / np.sqrt(np.sum(h ** 2))
```

### \_a9600

Centra, filtra y reduce el IQ a 9600 muestras/s.

```python
def _a9600(z48, f0):
    s = z48 * np.exp(-2j * np.pi * f0
        * np.arange(len(z48)) / 48000)
    s = fftconvolve(s, firwin(401, 2400, fs=48000),
        "same")[::5]
    return s / (np.sqrt(np.mean(np.abs(s) ** 2)) + 1e-12)
```

### \_reloj\_de

Frecuencia y fuerza de la línea del reloj de símbolos.

```python
def _reloj_de(seg):
    """frecuencia y fuerza de la linea de reloj de
    simbolos en |y|^2"""
    p = np.abs(seg) ** 2; n = 1 << 19
    S = np.abs(sfft.rfft((p - p.mean())
          * np.hanning(len(p)), n))
    f = np.arange(len(S)) * FS / n
    m = (f > 1194) & (f < 1210)
    ref = np.median(S[(f > 900) & (f < 1500)])
    j = int(S[m].argmax())
    return float(f[m][j]), float(S[m][j] / (ref + 1e-12))
```

### medir

Mide portadora, deriva, reloj y tramo útil.

```python
def medir(z48, log=print):
    """Busca la senal BPSK1200: devuelve portadora(t) =
    a + b*t (Hz), reloj(t) = r0 + pend*(t - tc), y
    el tramo util en s."""
    mejor = None
    for c in range(-3000, 3001, 500):
        y = fftconvolve(_a9600(z48, c), _rrc(0.5), "same")
        v = []
        for a in range(0, len(y) // FS - 8, 8):
            v.append((a + 4,
                ) + _reloj_de(y[a * FS:(a + 8) * FS]))
        fuertes = sorted((r for r in v),
            key=lambda r: -r[2])[:8]
        punt = sum(r[2] for r in fuertes)
        if mejor is None or punt > mejor[0]:
            mejor = (punt, c, fuertes)
    _, c, fuertes = mejor
    if np.median([r[2] for r in fuertes]) < 6.0:
        return None
    y = _a9600(z48, c); pts = []
    zonas = sorted({int(r[0]) - 4 for r in fuertes})
    a0, a1 = max(0, min(zonas) - 60), min(len(y) // FS,
        max(zonas) + 70)
    for a in range(a0, max(a0 + 1, a1 - 4), 2):
        s = y[a * FS:(a + 4) * FS]
        if len(s) < 4 * FS:
            continue
        S = np.abs(sfft.fft((s ** 2) * np.hanning(len(s)),
              1 << 18))
        f = np.fft.fftfreq(1 << 18, 1 / FS)
        m = np.abs(f) < 1100
        j = int(S[m].argmax())
        q = S[m][j] / np.median(S[m])
        if q > 8:
            pts.append((a + 2.0, c + f[m][j] / 2, q))
    if len(pts) < 4:
        return None
    P = np.array(pts)
    rng = np.random.default_rng(1)
    top = None
    # recta robusta (RANSAC): ignora portadoras ajenas
    for _ in range(600):
        i, j = rng.choice(len(P), 2, replace=False)
        if abs(P[i, 0] - P[j, 0]) < 6:
            continue
        b = (P[j, 1] - P[i, 1]) / (P[j, 0] - P[i, 0])
        a = P[i, 1] - b * P[i, 0]
        ok = np.abs(P[:, 1] - a - b * P[:, 0]) < 8
        val = P[ok, 2].sum()
        if abs(b) < 3 and (top is None or val > top[0]):
            top = (val, ok)
    if top is None or top[1].sum() < 4:
        return None
    ok = top[1]
    b, a = np.polyfit(P[ok, 0], P[ok, 1], 1,
        w=np.sqrt(P[ok, 2]))
    t0, t1 = P[ok, 0].min(), P[ok, 0].max()
    z = _derotar(z48, a, b, t0, t1)
    y = fftconvolve(z, _rrc(0.5), "same"); rel = []
    for s0 in range(int(t0), int(t1) - 8, 8):
        f, q = _reloj_de(y[s0 * FS:(s0 + 10) * FS])
        if q > 8:
            rel.append((s0 + 5.0, f, q))
    if len(rel) < 2:
        return None
    R = np.array(rel)
    med = np.median(R[:, 1])
    R = R[np.abs(R[:, 1] - med) < 0.4]
    pend, r_tc = np.polyfit(R[:, 0] - (t0 + t1) / 2,
        R[:, 1], 1, w=np.sqrt(R[:,
            2])) if len(R) > 2 else (0.0, med)
    m = {"a": float(a), "b": float(b), "t0": float(t0),
        "t1": float(t1), "tc": float((t0 + t1) / 2),
        "r0": float(r_tc),
        "pend": float(np.clip(pend, -0.01, 0.01))}
    log(f"AO-73: portadora "
        f"{m['a'] + m['b'] * m['tc']:+.0f} Hz (deriva "
        f"{m['b']:+.2f} Hz/s), reloj {m['r0']:.2f} "
        f"baudios, señal util {t0:.0f}-{t1:.0f} s")
    return m
```

### \_derotar

Elimina la portadora medida.

```python
def _derotar(z48, a, b, t0, t1):
    base = a + b * (t0 + t1) / 2
    z = _a9600(z48, base)
    t = np.arange(len(z)) / FS
    res = a + b * np.clip(t, t0 - 12, t1 + 12) - base
    return z * np.exp(-2j * np.pi * np.cumsum(res) / FS)
```

### \_remuestrear

Interpola a 8 muestras exactas por símbolo.

```python
def _remuestrear(y, r0, pend, tc, a_s, z_s):
    """8 muestras exactas por simbolo para el reloj
    medido"""
    t = np.arange(len(y)) / FS
    sim = r0 * t + pend * ((t - tc) ** 2 - tc ** 2) / 2
    k = np.arange(int(sim[int(a_s * FS)] * 8),
        int(sim[min(int(z_s * FS), len(y) - 1)] * 8)) / 8
    pos = np.interp(k, sim, t) * FS
    i = np.clip(pos.astype(int) - 1, 0, len(y) - 4)
    u = pos - i - 1
    p0, p1, p2, p3 = y[i], y[i + 1], y[i + 2], y[i + 3]
    yk = p1 + 0.5 * u * (p2 - p0 + u
        * (2 * p0 - 5 * p1 + 4 * p2 - p3 + u
          * (3 * (p1 - p2) + p3 - p0)))
    return yk, pos / FS
```

### \_blandos

Símbolos blandos por detección diferencial o coherente.

```python
def _blandos(y, fase, modo, w):
    d = y[fase::8]
    if modo == "dif":
        s = np.real(d[1:] * np.conj(d[:-1]))
        s /= np.sqrt(fftconvolve(s ** 2,
              np.ones(512) / 512, "same") + 1e-12)
        return np.clip(s, -4, 4)
    q = fftconvolve(d ** 2, np.hanning(w), "same")
    b = np.real(d * np.exp(-0.5j
          * np.unwrap(np.angle(q))))
    b /= np.sqrt(fftconvolve(b ** 2, np.ones(512) / 512,
          "same") + 1e-12)
    return np.clip(np.sign(b[1:] * b[:-1])
        * np.minimum(np.abs(b[1:]), np.abs(b[:-1])), -4,
        4)
```

### \_fec

Pasa símbolos por el corrector AO-40 de gr-satellites.

```python
def _fec(soft, umbral=22):
    """[(trama, errores corregidos)] que acepta
    Reed-Solomon (bloque de gr-satellites)"""
    import pmt
    from gnuradio import gr, blocks
    from satellites.components.deframers.\
        ao40_fec_deframer import ao40_fec_deframer
    tb = gr.top_block()
    src = blocks.vector_source_f(
        soft.astype(np.float32).tolist())
    d = ao40_fec_deframer(syncword_threshold=umbral,
        options=argparse.Namespace(
          syncword_threshold=umbral))
    dbg = blocks.message_debug()
    tb.connect(src, d)
    tb.msg_connect((d, "out"), (dbg, "store"))
    tb.start()
    tb.wait()
    out = []
    for i in range(dbg.num_messages()):
        m = dbg.get_message(i)
        meta = pmt.to_python(pmt.car(m)) or {}
        out.append((bytes(pmt.u8vector_elements(
                  pmt.cdr(m))),
              int(meta.get("rs_errors", -1))))
    return out
```

### decodificar\_propio

Recorre las variantes del demodulador y reúne las tramas.

```python
def decodificar_propio(z48, m, log=print,
    progreso=lambda p: None):
    z = _derotar(z48, m["a"], m["b"], m["t0"], m["t1"])
    a_s, z_s = max(0.0, m["t0"] - 45), min(len(z) / FS
        - 1, m["t1"] + 45)
    relojes = [(0.0, 0.0), (0.0, -0.0015), (0.06, 0.0),
        (-0.06, 0.0), (0.12, -0.0015), (-0.14, 0.0)]
    modos = (("dif", 0), ("coh", 65), ("coh", 129),
        ("coh", 257), ("coh", 33))
    total = 3 * len(relojes) * len(modos); n = 0; U = {}
    for alfa in (0.5, 0.35, 0.8):
        y0 = fftconvolve(z, _rrc(alfa), "same")
        for dr, dp in relojes:
            y, _ = _remuestrear(y0, m["r0"] + dr,
                m["pend"] + dp, m["tc"], a_s, z_s)
            for modo, w in modos:
                for fase in range(8):
                    for trama, err in _fec(_blandos(y,
                          fase, modo, w)):
                        u = U.setdefault(trama,
                            {"rs": 99, "variantes": 0})
                        u["rs"] = min(u["rs"], err)
                        u["variantes"] += 1
                n += 1; progreso(n / total)
        log(f"AO-73: {len(U)} trama(s) distintas con "
            f"Reed-Solomon tras {n}/{total} variantes")
    return U
```

### decodificar\_grsat

Ejecuta gr_satellites como referencia.

```python
def decodificar_grsat(ruta_iq, f_off, carpeta, log=print):
    if not C.GRSAT:
        return None
    script = Path(C.GRSAT).with_suffix(".py")
    cmd = ([sys.executable, str(script)]
        if script.exists() else [C.GRSAT]) + ["AO-73",
        "--wavfile", str(ruta_iq), "--samp_rate", "48000",
        "--iq", "--f_offset", f"{f_off:.0f}",
        "--syncword_threshold", "12", "--kiss_out",
        str(carpeta / "grsat_AO73.kss")]
    k = carpeta / "grsat_AO73.kss"
    if k.exists():
        k.unlink()
    try:
        r = subprocess.run(cmd, capture_output=True,
            text=True, errors="replace", timeout=900,
            env=C.entorno_gr())
    except Exception as e:
        log(f"AO-73: gr_satellites no pudo ejecutarse "
            f"({e})")
        return None
    if r.returncode:
        log(f"AO-73: gr_satellites terminó con error: "
            f"{r.stderr[-300:]}")
        return None
    datos = k.read_bytes() if k.exists() else b""
    # tipo 9 = marca de tiempo
    tramas = (b[1:].replace(b"\xdb\xdc",
          b"\xc0").replace(b"\xdb\xdd",
          b"\xdb") for b in datos.split(b"\xc0")
        if len(b) > 1 and b[0] == 0)
    return {t for t in tramas if len(t) == 256}
```

### Datos y nivel de módulo

```python
# --------------------------------------------------------
# -------- telemetria
CAMPOS = [("Batería", "eps.batteryvoltage", 1000, "V", 3),
    ("Temperatura de batería", "eps.batterytemp", 1, "°C",
      0), ("Corriente total de paneles",
      "eps.photocurrent", 1, "mA", 0),
    ("Corriente del sistema", "eps.systemcurrent", 1,
      "mA", 0), ("Línea de 5 V", "bob.5voltage", 1000,
      "V", 3), ("Línea de 3,3 V", "bob.3v3voltage", 1000,
      "V", 3), ("Panel X+", "bob.paneltempX+", 1, "°C",
      1), ("Panel X-", "bob.paneltempX-", 1, "°C", 1),
    ("Panel Y+", "bob.paneltempY+", 1, "°C", 1),
    ("Panel Y-", "bob.paneltempY-", 1, "°C", 1),
    ("Temperatura del radio", "rf.temp", 1, "°C", 1),
    ("Potencia directa del transmisor", "pa.fwdpwr", 1,
      "mW", 0), ("Potencia reflejada", "pa.revpwr", 1,
      "mW", 0), ("Corriente de la placa amplificadora",
      "pa.boardcurr", 1, "mA", 0),
    ("Reinicios acumulados", "eps.rebootcount", 1, "", 0),
    ("Errores de software", "eps.softwareerrors", 1, "",
      0)]
EN = ["Battery voltage", "Battery temperature",
    "Total solar panel current", "System current",
    "5 V rail", "3.3 V rail", "Panel X+", "Panel X-",
    "Panel Y+", "Panel Y-", "RF board temperature",
    "TX forward power", "TX reverse power",
    "PA board current", "Reboot count", "Software errors"]
```

### \_tipo

Nombre del tipo de trama.

```python
def _tipo(n):
    return f"WO{n + 1}" if n < 12 else {12: "HR1",
        16: "HR2", 20: "HR3"}.get(n,
        "FM%d" % (n - 12 - sum(n > h for h in (12, 16,
              20)) + 1))
```

### telemetria

Interpreta las tramas del modelo de vuelo.

```python
def telemetria(tramas):
    from satellites.telemetry.funcube import Frame
    filas = []
    for t in tramas:
        # solo el modelo de vuelo FUNcube-1
        if t[0] >> 6 != 2:
            continue
        p = Frame.parse(t); rt = {}
        for grupo, c in p.realtime.items():
            if hasattr(c, "items"):
                for k, v in c.items():
                    if not k.startswith(
                        "_") and isinstance(v,
                        (int, float)):
                        rt[f"{grupo}.{k}"] = v
        filas.append({"tipo": _tipo(t[0] & 63),
              "n": t[0] & 63, "rt": rt,
              "seq": int(p.realtime.sw.seqnumber),
              "eclipse": bool(p.realtime.sw.eclipse),
              "modo_seguro": bool(p.realtime.sw.safemode),
              "bytes": t})
    return filas
```

### mensajes

Extrae los mensajes de texto de las tramas FM.

```python
def mensajes(filas):
    out = []
    for f in filas:
        if f["tipo"].startswith("FM"):
            s = f["bytes"][56:].split(b"\0")[0]
            if len(s) >= 8 and all(32 <= c < 127
                for c in s):
                out.append({"trama": f["tipo"],
                      "texto": s.decode("ascii")})
    return out
```

### resumen\_campos

Rangos de los principales sensores.

```python
def resumen_campos(filas):
    out = []
    for (nombre, clave, div, unidad,
        dec), en in zip(CAMPOS, EN):
        v = [f["rt"][clave] / div for f in filas
            if clave in f["rt"]]
        if v:
            a, b = (f"{min(v):.{dec}f}",
                f"{max(v):.{dec}f}")
            out.append({"nombre": nombre, "en": en,
                  "valor": a if a == b else f"{a} a {b}",
                  "valor_en": a if a == b
                  else f"{a} to {b}", "unidad": unidad})
    return out
```

### historia

Reconstruye la historia de la órbita y la compara con la sombra calculada.

```python
def historia(filas, tle, utc_rx, carpeta, log=print):
    """Une trozos Whole Orbit consecutivos de un mismo
    ciclo y compara la sombra medida con la
    calculada."""
    from satellites.telemetry.funcube import WholeOrbitFC1
    wo = {}
    for f in filas:
        if f["n"] < 12:
            wo.setdefault(f["seq"],
                {})[f["n"]] = f["bytes"][56:256]
    mejor = []
    for seq, trozos in wo.items():
        ks = sorted(trozos); corrida = []
        for k in ks:
            corrida = corrida + [
                k] if corrida and k == corrida[
                -1] + 1 else [k]
            if len(corrida) > len(mejor):
                mejor = [(k2) for k2 in corrida]; sq = seq
    if len(mejor) < 2:
        return None
    datos = b"".join(wo[sq][k] for k in mejor)
    base = 200 * mejor[0]
    r0 = -(-base // 23); r1 = (base + len(datos)) // 23
    R = [WholeOrbitFC1.parse(datos[23 * r - base:23 * r
            - base + 23]) for r in range(r0, r1)]
    col = {k: [float(x[k]) for x in R]
        for k in ("tempblackpanel", "tempsilverpanel",
          "batteryvoltage", "photocurrent")}
    h = {"registros": len(R),
        "trozos": [k + 1 for k in mejor],
        "primer_registro": r0,
        "rangos": {k: [min(v), max(v)] for k,
          v in col.items()}}
    sombra = np.array([c < 20
          for c in col["photocurrent"]])
    h["minutos_sombra"] = int(sombra.sum())
    try:
        import ephem
        s = ephem.readtle(*tle); res = []
        ultimo = r0 + len(R) - 1
        # si son los mas recientes, el registro 103 es de
        # ahora
        centro = -(103 - ultimo)
        for d in range(centro - 6, centro + 7):
            pred = []
            for i in range(len(R)):
                s.compute(utc_rx + dt.timedelta(minutes=d
                      - (len(R) - 1 - i)))
                pred.append(bool(s.eclipsed))
            res.append((
                  int((np.array(pred) == sombra).sum()),
                  -abs(d - centro), d))
        n, _, d = max(res)
        h.update({"coinciden": n,
              "ultimo_registro_utc": (utc_rx
                + dt.timedelta(minutes=d)).isoformat(
                timespec="seconds"),
              "con_sombra": bool(sombra.any()
                and not sombra.all())})
    except Exception as e:
        log(f"AO-73: no se comparó la sombra ({e})")
    ruta = carpeta / "AO73_historia_orbita.csv"
    with open(ruta, "w", newline="",
        encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        nombres = [k for k in R[0].keys()
            if not k.startswith("_")]
        w.writerow(["registro"] + nombres)
        for i, x in enumerate(R):
            w.writerow([r0 + i] + [list(x[k])
                  if k == "photovoltage"
                  else round(float(x[k]),
                    2) for k in nombres])
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(3, 1, figsize=(9, 7.5),
        sharex=True)
    m = np.arange(len(R))
    ax[0].plot(m, col["tempblackpanel"],
        label="panel negro")
    ax[0].plot(m, col["tempsilverpanel"],
        label="panel plateado")
    ax[0].set_ylabel("°C")
    ax[0].legend()
    ax[1].plot(m, np.array(col["batteryvoltage"]) / 1000,
        color="tab:green")
    ax[1].set_ylabel("batería (V)")
    ax[2].plot(m, col["photocurrent"], color="tab:orange")
    ax[2].set_ylabel("paneles (mA)")
    ax[2].set_xlabel("minutos de historia")
    for q in ax:
        q.fill_between(m, 0, 1, where=sombra,
            transform=q.get_xaxis_transform(), alpha=.15,
            color="k")
        q.grid(alpha=.3)
    plt.tight_layout()
    fig.savefig(carpeta / "AO73_historia_orbita.png",
        dpi=90)
    plt.close(fig)
    h["csv"] = ruta
    h["figura"] = carpeta / "AO73_historia_orbita.png"
    return h
```

### analizar

Flujo completo de AO-73 y archivos de salida.

```python
def analizar(ruta_iq, utc0, tle, carpeta, log=print,
    progreso=lambda p: None):
    from .kostka_pase import leer_iq
    out = {"n_tramas": 0, "avisos": [], "tramas": [],
        "mensajes": [], "campos": []}
    iq = leer_iq(ruta_iq) if ruta_iq else None
    if not iq or iq[0] != 48000:
        out["avisos"].append("AO-73 necesita el IQ "
            "(baseband) a 48000 muestras/s de la "
            "captura SDR: carga también el ZIP de "
            "baseband.")
        return out
    try:
        import gnuradio, satellites  # noqa: F401
    except Exception:
        out["avisos"].append("No encontré GNU Radio / "
            "gr-satellites en este Python. Abre la app "
            "con INICIAR.bat (radioconda).")
        return out
    carpeta.mkdir(exist_ok=True)
    z = iq[1].astype(np.complex128)
    z /= np.sqrt(np.mean(np.abs(z) ** 2)) + 1e-12
    progreso(0.02)
    m = medir(z, log)
    if not m:
        out["avisos"].append("No se encontró una señal "
            "BPSK de 1200 baudios en esta grabación.")
        return out
    out["medida"] = {"portadora_hz": round(m["a"] + m["b"]
          * m["tc"]), "deriva_hz_s": round(m["b"], 2),
        "reloj_baudios": round(m["r0"], 2)}
    progreso(0.1)
    gs = decodificar_grsat(ruta_iq,
        m["a"] + m["b"] * m["tc"], carpeta, log)
    if gs is None:
        out["avisos"].append("gr_satellites no se "
            "ejecutó: no hay confirmación con un "
            "segundo programa.")
    else:
        log(f"AO-73: gr_satellites sacó {len(gs)} "
            f"trama(s)")
    progreso(0.2)
    U = decodificar_propio(z, m, log,
        lambda p: progreso(0.2 + 0.78 * p))
    for t in (gs or set()):
        U.setdefault(t, {"rs": -1, "variantes": 0})
    filas = telemetria(sorted(U,
          key=lambda t: (U[t].get("rs", 0), t)))
    filas.sort(key=lambda f: (f["seq"], f["n"]))
    out["n_tramas"] = len(filas)
    out["n_grsat"] = None if gs is None else sum(
        f["bytes"] in gs for f in filas)
    out["mensajes"] = mensajes(filas)
    out["campos"] = resumen_campos(filas)
    out["eclipse"] = any(f["eclipse"] for f in filas)
    out["modo_seguro"] = any(f["modo_seguro"]
        for f in filas)
    out["tramas"] = [{"tipo": f["tipo"],
          "secuencia": f["seq"],
          "grsat": bool(gs and f["bytes"] in gs),
          "hex": f["bytes"].hex()} for f in filas]
    if filas:
        ruta = carpeta / "AO73_tramas.csv"
        with open(ruta, "w", newline="",
            encoding="utf-8-sig") as fh:
            claves = sorted(filas[0]["rt"])
            w = csv.writer(fh)
            w.writerow(["tipo", "secuencia",
                  "tambien_gr_satellites"] + claves
                + ["trama_hex"])
            for f in filas:
                w.writerow([f["tipo"], f["seq"],
                      "si" if gs and f["bytes"] in gs
                      else "no"] + [round(f["rt"].get(k,
                          0), 2) for k in claves]
                    + [f["bytes"].hex()])
        kss = carpeta / "AO73_tramas.kss"
        kss.write_bytes(b"".join(b"\xc0\x00"
              + f["bytes"].replace(b"\xdb",
                b"\xdb\xdd").replace(b"\xc0",
                b"\xdb\xdc") + b"\xc0" for f in filas))
        out["archivos"] = {"csv": ruta, "kiss": kss}
        try:
            h = historia(filas, tle,
                utc0 + dt.timedelta(seconds=m["tc"]),
                carpeta, log)
            if h:
                out["archivos"]["historia_csv"] = h.pop(
                    "csv")
                out["archivos"]["historia_png"] = h.pop(
                    "figura")
                out["historia"] = h
        except Exception as e:
            log(f"AO-73: historia de órbita: error {e}")
    progreso(1.0)
    return out
```

## radiopases/tmicrosat.py

Tramas de T.MicroSat-1 y T.MicroSat-2.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""T.MicroSat-1 (TRON 1) y T.MicroSat-2 (TRON 2), GFSK
9600 G3RUH AX.25: tramas con CRC en dos niveles.

1. Decodificador normal con varias preparaciones de
la senal. 2. Demodulador coherente: usa la cabecera
conocida TRON n > TRONGS para sincronizar; el resto
de bits sale SOLO de la senal y el CRC se comprueba
al final. No se invierten ni corrigen simbolos. Si
las balizas traen el bloque GPS #BESTXYZA, se
compara con la orbita; la posicion NO se guarda en
los resultados."""
import csv, datetime as dt, re, struct
import numpy as np
from scipy.signal import firwin, fftconvolve
from scipy import fft as sfft
from . import (config as C, kostka as K,
    kostka_debil as D, kostka_pase as KP)

NORADS = (66766, 98515)
FS = 48000
# TRON 1 -> TRONGS, UI, sin capa 3
HDR = bytes.fromhex("a8a49e9c8ea6e0a8a49e9c4062e103f0")
# TRON 1 / TRON 2 -> TRONGS
HDRS = {1: HDR,
    2: bytes.fromhex("a8a49e9c8ea6e0a8a49e9c4064e103f0")}
NORADS_2 = (68433,)
MAX_CANDIDATAS = 60
# T.MicroSat-2 manda trenes de 20 paquetes: mas rafagas
# por pase
MAX_CANDIDATAS_2 = 100
UMBRAL = 70
```

### modelo

Reconoce T.MicroSat-1 o T.MicroSat-2.

```python
def modelo(norad, nombre=""):
    """1 o 2 si es T.MicroSat-1 o T.MicroSat-2 (por
    NORAD o por nombre); None si no."""
    n = int(norad or 0)
    if n in NORADS:
        return 1
    if n in NORADS_2:
        return 2
    m = re.search(r"T\.?\s*MICRO\s*SAT-?\s*([12])\b",
        nombre or "", re.I)
    return int(m.group(1)) if m else None
```

### detector

Puntaje de ráfaga 9600 y desfase a lo largo del tiempo.

```python
def detector(z, ventana=0.16, salto=0.02, max_desf=4500):
    zc = fftconvolve(z, firwin(255, 9500, fs=FS), "same")
    am = np.abs(zc)
    s = (zc / (am + 1e-9) * np.minimum(am,
          3 * np.median(am))) ** 2
    s = s.astype(np.complex64)
    n = int(ventana * FS)
    h = int(salto * FS)
    nf = 32768
    win = np.hanning(n).astype(np.float32)
    df = FS / nf
    off = int(round(4800 / df))
    rng = int(2 * max_desf / df)
    ks = np.arange(-rng, rng + 1)
    idx = np.arange(0, len(s) - n, h)
    tt, sc, fo = [], [], []
    for c in range(0, len(idx), 256):
        blk = idx[c:c + 256]
        S = np.abs(sfft.fft(np.stack([s[i:i + n] * win
                  for i in blk]), nf, axis=1,
              workers=-1)) ** 2
        S /= np.median(S, 1, keepdims=True)
        v = np.sqrt(S[:, (ks - off) % nf] * S[:,
              (ks + off) % nf])
        j = v.argmax(1)
        tt += list(blk / FS + ventana / 2)
        sc += list(v[np.arange(len(blk)), j])
        fo += list(ks[j] * df / 2)
    return np.array(tt), np.array(sc), np.array(fo)
```

### \_demodular

Decisiones de símbolo con lazo de fase.

```python
def _demodular(pre, g1, g2, nmax=1400):
    y = pre["y"][pre["ini"]:pre["ini"] + nmax]
    a = np.empty(len(y)); ph = nu = 0.0
    for i, v in enumerate(y):
        w = v * complex(np.cos(ph), -np.sin(ph))
        d = 1.0 if w.real > 0 else -1.0
        a[i] = d
        e = max(-1.2, min(1.2, w.imag * d))
        nu += g2 * e
        ph += g1 * e + nu
    return a
```

### \_a\_trama

De símbolos a trama; solo si el CRC cuadra.

```python
def _a_trama(pre, a, hdr=HDR):
    """simbolos -> descifrado -> NRZI -> sin relleno ->
    bytes hasta la bandera; datos solo si el CRC es
    correcto"""
    if len(a) < 40:
        return None
    s = (a * np.r_[pre["a"], a[:-1]] > 0).astype(np.int8)
    previos = np.array([(pre["hist"] >> i) & 1
          for i in range(16, -1, -1)], np.int8)
    t = np.r_[previos, s]
    nr = t[17:] ^ t[5:-12] ^ t[:-17]
    bits = (nr == np.r_[pre["lv"],
          nr[:-1]]).astype(np.int8)
    unos = pre["unos"]; out = []
    for b in bits:
        if b:
            unos += 1; out.append(1)
            if unos >= 6:
                break
        else:
            if unos != 5:
                out.append(0)
            unos = 0
    else:
        return None
    cuerpo = out[:-7]
    if len(cuerpo) < 24 or len(cuerpo) % 8:
        return None
    datos = hdr + np.packbits(np.array(cuerpo, np.uint8),
        bitorder="little").tobytes()
    if K.crc16_x25(datos[:-2]) == datos[-2] | (
        datos[-1] << 8):
        return datos[:-2]
    return None
```

### candidata

Prueba las variantes coherentes en una ráfaga.

```python
def candidata(T, f, trozos, t_ini, pols=(1, -1), hdr=HDR):
    """una rafaga: trozo de senal (±1 s) en sus 4
    preparaciones -> (puntaje de cabecera,
    polaridad, {trama: coincidencias})"""
    pl = D._bits(hdr, 24); rel = T - t_ini
    e = D.buscar_cabecera(trozos["limpio"], rel - 0.11,
        rel + 0.08, f, pl, pols=pols)
    tramas = {}
    if e and e["puntaje"] >= 35:
        for nom in ("limpio", "original", "limpio_lp",
            "original_lp"):
            for dfase in (0, -2, 2, -4, 4):
                e2 = dict(e,
                    fase=(e["fase"] + dfase) % 20)
                for ddf in (0.0, -2.0, 2.0):
                    pre = D._preparar(trozos[nom], e2, pl,
                        ddf)
                    for g in ((0.02, 0.0002),
                        (0.05, 0.001), (0.01, 0.00003),
                        (0.0, 0.0)):
                        d = _a_trama(pre,
                            _demodular(pre, *g), hdr)
                        if d is not None:
                            tramas[d] = tramas.get(d,
                                0) + 1
            if tramas and max(tramas.values()) >= 8:
                break
    return (e or {}).get("puntaje",
        0.0), (e or {}).get("pol", 0), tramas
```

### \_registros

Une los fragmentos numerados de las balizas.

```python
def _registros(tramas):
    """une los registros numerados de las balizas (id,
    0, banderas, largo, datos) en orden de llegada"""
    R = []; abierto = None
    for t, d in tramas:
        p = d[16:]; i = 7
        if p[1:4] != b"\x11\x01\x33" or p[
            5:7] != b"\x05\x01":
            continue
        while i + 4 <= len(p):
            rid, _, _, L = p[i:i + 4]
            if L == 0:
                break
            data = p[i + 4:i + 4 + L]
            if abierto and abierto[
                "id"] == rid and abierto[
                "falta"] == L and t - abierto["t"] < 3:
                abierto["d"] += data
                abierto["falta"] -= len(data)
                abierto["t"] = t
            else:
                abierto = {"id": rid,
                    "d": bytearray(data),
                    "falta": L - len(data), "t": t}
                R.append(abierto)
            i += 4 + len(data)
    return R
```

### gps

Compara los bloques GPS con la órbita.

```python
def gps(tramas, tle):
    """Compara las soluciones BESTXYZ completas con la
    orbita. Devuelve solo diferencias, nunca la
    posicion."""
    import ephem
    sat = ephem.readtle(*tle); out = []

    def calc(t):
        sat.compute(t)
        la, lo, h = float(sat.sublat), float(
            sat.sublong), sat.elevation
        ra, e2 = 6378137.0, 0.00669437999014
        N = ra / np.sqrt(1 - e2 * np.sin(la) ** 2)
        return np.array([(N + h) * np.cos(la)
              * np.cos(lo),
              (N + h) * np.cos(la) * np.sin(lo),
              (N * (1 - e2) + h) * np.sin(la)])
    for r in _registros(tramas):
        b = bytes(r["d"]); k = b.find(b"#BESTXYZA")
        if k < 0 or len(b) < k + 143:
            continue
        semana = struct.unpack_from("<H", b, k + 46)[0]
        sow = struct.unpack_from("<f", b, k + 50)[0]
        pos = np.array(struct.unpack_from("<3d", b,
              k + 75))
        vel = np.array(struct.unpack_from("<3d", b,
              k + 119))
        if not (2000 < semana < 4000 and 0 <= sow < 604800
            and np.all(np.isfinite(pos))
            and 6.6e6 < np.linalg.norm(pos) < 7.6e6):
            continue
        t = dt.datetime(1980, 1,
            6) + dt.timedelta(weeks=semana,
            seconds=float(sow) - 18)
        dif = float(np.linalg.norm(pos - calc(t)) / 1000)
        if dif < 50:
            out.append({
                  "utc": t.isoformat(
                    timespec="milliseconds"),
                  "diferencia_km": round(dif, 2),
                  "rapidez_m_s": round(
                    float(np.linalg.norm(vel)))})
    return out
```

### \_dirs

Origen y destino de una trama.

```python
def _dirs(d):
    def llamada(c):
        return bytes(x >> 1
            for x in c[:6]).decode("ascii",
            "replace").rstrip()
    return llamada(d[7:14]), llamada(d[:7])
```

### audio\_del\_iq

Audio FM demodulado del IQ, centrado en el satélite.

```python
def audio_del_iq(ruta_iq, desf):
    """Audio FM demodulado del IQ, centrado en el
    satelite y con filtro estrecho (sirve para la
    melodia). Solo demodula y filtra: no sintetiza
    nada. Devuelve float en [-1, 1] a 48 kS/s, o
    None."""
    iq = KP.leer_iq(ruta_iq) if ruta_iq else None
    if not iq or iq[0] != FS:
        return None
    z = iq[1].astype(np.complex64)
    x = z * np.exp(-2j * np.pi * desf * np.arange(len(z))
        / FS).astype(np.complex64)
    x = fftconvolve(x, firwin(511, 3600,
          fs=FS).astype(np.float32), "same")
    am = np.abs(x)
    d = np.angle(x[1:] * np.conj(x[:-1])).astype(
        np.float32) * FS / (2 * np.pi)
    d = np.r_[d, d[-1:]]
    # atenua los chasquidos cuando casi no hay senal
    d *= np.minimum(am / (np.median(am) + 1e-12), 1.0)
    y = fftconvolve(d, firwin(1023, 1400,
          fs=FS).astype(np.float32), "same")
    return np.clip(y / (np.percentile(np.abs(y),
            99.7) + 1e-9) * 0.8, -0.95, 0.95)
```

### analizar

Flujo completo de T.MicroSat y archivos de salida.

```python
def analizar(ruta_iq, utc0, tle, perfil, f_hz, carpeta,
    rx=None, log=print, progreso=lambda p: None, num=1):
    nom = f"T.MicroSat-{num}"
    hdr = HDRS[num]
    maximo = (MAX_CANDIDATAS if num == 1
        else MAX_CANDIDATAS_2)
    out = {"modelo": num, "nombre": nom, "n_tramas": 0,
        "n_normal": 0, "n_coherente": 0, "avisos": [],
        "tramas": [], "gps": [], "desfase_hz": None}
    iq = KP.leer_iq(ruta_iq) if ruta_iq else None
    if not iq or iq[0] != FS:
        out["avisos"].append(f"{nom} necesita el IQ "
            f"(baseband) a 48000 muestras/s: carga "
            f"también el ZIP de baseband.")
        return out
    carpeta.mkdir(exist_ok=True)
    z = iq[1].astype(np.complex128)
    z /= np.sqrt(np.mean(np.abs(z) ** 2)) + 1e-12
    if KP.ancho_iq(FS, z) < 7000:
        out["avisos"].append("El IQ conserva menos de "
            "±7 kHz: graba en modo ancho (12 kHz).")
    n = np.arange(len(z))
    log(f"{nom}: limpiando interferencias fijas")
    progreso(0.03)
    fd = KP.doppler_por_muestra(tle, utc0, len(z), FS,
        f_hz, perfil)
    zl = D.limpiar(z.astype(np.complex64),
        fd).astype(np.complex128)
    t, sc, fo = detector(zl.astype(np.complex64))
    progreso(0.1)
    sel = []
    for i in np.argsort(-sc):
        if sc[i] < UMBRAL or len(sel) >= maximo:
            break
        if all(abs(t[i] - t[j]) > 0.3 for j in sel):
            sel.append(i)
    if not sel:
        out["avisos"].append(
            "No se detectaron ráfagas de 9600 baudios.")
        return out
    desf = float(np.median([fo[i] for i in sel[:10]]))
    out["desfase_hz"] = round(desf, 1)
    log(f"{nom}: {len(sel)} ráfagas candidatas, desfase "
        f"del satélite {desf:+.0f} Hz")
    # (t, datos, origen, coincidencias)
    halladas = []
    pasos = 0
    for base in (z, zl):
        for f0 in (desf, desf + 120, desf - 130):
            s = base * np.exp(-2j * np.pi * f0 * n / FS)
            for corte in (None, 6000, 7500):
                x = s if corte is None else fftconvolve(s,
                    firwin(255, corte, fs=FS), "same")
                for u in K.decodificar_g3ruh(x, FS, True):
                    if u["datos"].startswith(hdr):
                        halladas.append((u["t"],
                              u["datos"], "normal", 1))
                pasos += 1
                progreso(0.1 + 0.35 * pasos / 18)
    log(f"{nom}: decodificador normal, "
        f"{len({h[1] for h in halladas})} trama(s) "
        f"distintas")
    vistos_normal = {h[1] for h in halladas}
    mez = np.exp(2j * np.pi * -desf * n / FS)
    h_lp = firwin(255, 6000, fs=FS)
    senales = {"original": z, "limpio": zl}
    for nom in ("original", "limpio"):
        senales[nom + "_lp"] = fftconvolve(senales[nom]
            * mez, h_lp, "same") * np.conj(mez)
    pols = (1, -1); votos = []
    # las mas fuertes primero
    for hechos, i in enumerate(sorted(sel,
          key=lambda i: -sc[i]), 1):
        a = max(0, int((t[i] - 1.0) * FS))
        b = min(len(z), int((t[i] + 1.2) * FS))
        _, pol, tramas = candidata(float(t[i]),
            float(fo[i]),
            {k: v[a:b] for k, v in senales.items()},
            a / FS, pols, hdr)
        for d, c in tramas.items():
            halladas.append((float(t[i]), d, "coherente",
                  c))
        # la polaridad es la misma en toda la grabacion:
        # tras 3 aciertos se fija
        if tramas and len(pols) == 2:
            votos.append(pol)
            if len(votos) >= 3 and len(set(votos)) == 1:
                pols = (pol,)
        progreso(0.45 + 0.53 * hechos / len(sel))
        if hechos % 10 == 0:
            log(f"{nom}: demodulador coherente "
                f"{hechos}/{len(sel)} ráfagas, "
                f"{len({h[1] for h in halladas})} trama"
                f"(s) distintas")
    unicas = []
    for th, d, origen, c in sorted(halladas,
        key=lambda r: r[0]):
        u = next((u for u in unicas if u["d"] == d
              and abs(u["t"] - th) < 1.2), None)
        if not u:
            u = {"t": th, "d": d, "normal": 0,
                "coherente": 0}
            unicas.append(u)
        u[origen] += c
        if origen == "coherente":
            u["t"] = th
    out["n_tramas"] = len(unicas)
    out["n_normal"] = sum(u["normal"] > 0 for u in unicas)
    out["n_coherente"] = len(unicas) - out["n_normal"]
    local = dt.timedelta(
        hours=float(perfil["utc_offset_h"]))
    for u in unicas:
        o, dst = _dirs(u["d"])
        uc = utc0 + dt.timedelta(seconds=u["t"])
        out["tramas"].append(
            {"utc": uc.isoformat(timespec="milliseconds"),
              "local": (uc + local).strftime("%H:%M:%S"),
              "origen": o, "destino": dst,
              "bytes": len(u["d"]),
              "metodo": "normal" if u["normal"]
              else "coherente",
              "coincidencias": u["normal"]
              or u["coherente"],
              "debil": not u["normal"]
              and u["coherente"] < 5,
              "hex": u["d"].hex()})
    textos = sorted({m.decode() for u in unicas
          for m in re.findall(rb"#BESTXYZA|COM1",
            u["d"][16:])})
    out["textos"] = textos
    try:
        out["gps"] = gps([(u["t"],
                u["d"]) for u in unicas], tle)
    except Exception as e:
        log(f"{nom}: no se comparó el GPS ({e})")
    if unicas:
        ruta = carpeta / f"TMicroSat{num}_tramas.csv"
        with open(ruta, "w", newline="",
            encoding="utf-8-sig") as fh:
            w = csv.DictWriter(fh, list(out["tramas"][0]))
            w.writeheader()
            w.writerows({k: C.celda_csv(v) for k,
                  v in t.items()} for t in out["tramas"])
        kss = carpeta / f"TMicroSat{num}_tramas.kss"
        kss.write_bytes(b"".join(b"\xc0\x00"
              + u["d"].replace(b"\xdb",
                b"\xdb\xdd").replace(b"\xc0",
                b"\xdb\xdc") + b"\xc0" for u in unicas))
        out["archivos"] = {"csv": ruta, "kiss": kss}
    log(f"{nom}: {out['n_tramas']} trama(s) con CRC "
        f"({out['n_normal']} normal, "
        f"{out['n_coherente']} solo coherente)")
    progreso(1.0)
    return out
```

# Códice Final IV: servidor, interfaz y salidas

## radiopases/server.py

Servidor local y API.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Servidor local (solo 127.0.0.1) que sirve la
interfaz y la API. Todo ocurre en tu computador."""
import json, mimetypes, os, re, secrets, threading, \
    traceback, uuid, webbrowser
import datetime as dt
from http.server import (BaseHTTPRequestHandler,
    ThreadingHTTPServer)
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse
from . import (analyze, audio, config as C, contactos,
    correo, entrada, informe, publish, sat)

WEB = C.RAIZ / "web"
TRABAJOS = {}
CANDADO = threading.Lock()
# cambia cada vez que se abre la app
CLAVE = secrets.token_urlsafe(32)
MAX_TERMINADOS = 20
MAX_SUBIDA = 4 * 1024 ** 3; MAX_JSON = 2 * 1024 ** 2
EXT_SUBIDA = {".wav", ".m4a", ".mp3", ".mp4", ".flac",
    ".ogg", ".oga", ".opus", ".aac", ".wma", ".amr",
    ".3gp", ".webm", ".mkv", ".mov", ".avi", ".aif",
    ".aiff", ".caf", ".zip"}
RESERVADOS = {"CON", "PRN", "AUX",
    "NUL"} | {f"{p}{n}" for p in ("COM",
      "LPT") for n in range(1, 10)}
SIN_CLAVE = ("Falta la clave de esta sesión. Cierra "
    "esta pestaña y abre el enlace que muestra la "
    "ventana negra de RadioPases.")
```

### \_json

Responde con JSON.

```python
def _json(h, obj, code=200):
    b = json.dumps(obj, ensure_ascii=False,
        default=str).encode("utf-8")
    h.send_response(code)
    h.send_header("Content-Type",
        "application/json; charset=utf-8")
    h.send_header("Content-Length", str(len(b)))
    h.end_headers()
    h.wfile.write(b)
```

### \_archivo

Sirve un archivo, entero o por rango.

```python
def _archivo(h, ruta, rango=None):
    if not ruta.is_file():
        return _json(h, {"error": "no existe"}, 404)
    n = ruta.stat().st_size
    tipo = mimetypes.guess_type(str(ruta))[
        0] or "application/octet-stream"
    a, b = 0, n - 1
    if rango and (m := re.match(r"bytes=(\d*)-(\d*)",
          rango)):
        a = int(m.group(1) or 0)
        b = int(m.group(2)) if m.group(2) else n - 1
        h.send_response(206)
        h.send_header("Content-Range",
            f"bytes {a}-{b}/{n}")
    else:
        h.send_response(200)
    h.send_header("Content-Type", tipo)
    h.send_header("Accept-Ranges", "bytes")
    h.send_header("Content-Length", str(b - a + 1))
    h.end_headers()
    with open(ruta, "rb") as f:
        f.seek(a); resto = b - a + 1
        while resto > 0:
            c = f.read(min(1 << 20, resto))
            if not c:
                break
            h.wfile.write(c); resto -= len(c)
```

### \_galleta

Nombre de la cookie de sesión de este puerto.

```python
def _galleta(h):
    # una por puerto: dos copias abiertas no se pisan
    return f"rp_clave_{h.server.server_address[1]}"
```

### \_igual

Compara dos claves sin revelar por tiempos cuánto coinciden.

```python
def _igual(a, b):
    return secrets.compare_digest(str(a).encode("utf-8"),
        b.encode("utf-8"))
```

### \_autorizado

Comprueba que la petición traiga la cookie con la clave.

```python
def _autorizado(h):
    for trozo in (h.headers.get("Cookie")
        or "").split(";"):
        nombre, _, valor = trozo.strip().partition("=")
        if nombre == _galleta(h) and _igual(valor, CLAVE):
            return True
    return False
```

### \_nombre\_subida

Sanea el nombre y rechaza tipos de archivo no admitidos.

```python
def _nombre_subida(nombre):
    n = re.sub(r"[^A-Za-z0-9._ -]", "_",
        nombre).strip(". ")
    if Path(n).suffix.lower() not in EXT_SUBIDA:
        raise ValueError("Tipo de archivo no admitido. "
            "Carga una grabación de audio o video, o "
            "el ZIP de tu captura SDR.")
    # nombres que Windows trata como dispositivos
    if n.split(".")[0].strip().upper() in RESERVADOS:
        n = "_" + n
    return n
```

### \_audio\_de

Audio de una captura, solo si está dentro de datos/.

```python
def _audio_de(r):
    p = (C.DATOS / str(r["audio"])).resolve()
    if (C.DATOS.resolve() not in p.parents
        or not p.is_file()):
        raise ValueError(
            "No encuentro el audio de esta captura")
    return p
```

### \_inicio\_de\_reanalisis

Decide qué hora usar al reanalizar sin perder la fracción de segundo.

```python
def _inicio_de_reanalisis(r, au):
    """Hora para reanalizar. Si vino del pass.json se
    devuelve None para releerla de alli; si no, la
    guardada completa."""
    if str(r.get("fuente_hora",
          "")).startswith(
        "pass.json") and audio.inicio_de_pase(
        audio.datos_pase(au)):
        return None
    return str(r["inicio_local"]).replace("T", " ")
```

### \_abrible

Decide qué se puede abrir: carpetas de datos/ y el borrador de correo.

```python
def _abrible(ruta):
    """Lo unico que la interfaz necesita abrir:
    carpetas dentro de datos/ y el borrador de
    correo."""
    r = (C.DATOS / str(ruta)).resolve()
    if C.DATOS.resolve() in r.parents:
        if r.is_dir():
            # la barra final obliga a tratarlo como
            # carpeta
            return str(r) + os.sep
        if (r.is_file() and r.name == "borrador.eml"
            and r.parent.name == "correo"
            and r.parent.parent.parent ==
            C.CAPTURAS.resolve()):
            return str(r)
    raise ValueError("Solo se pueden abrir carpetas de "
        "RadioPases y el borrador de correo.")
```

### \_leer\_notas

Lee notas.md aunque esté en otra codificación.

```python
def _leer_notas(i):
    p = C.carpeta_captura(i) / "notas.md"
    if not p.is_file():
        return ""
    crudo = p.read_bytes()
    try:
        s = crudo.decode("utf-8-sig")
    # editado a mano en otra codificacion
    except UnicodeDecodeError:
        s = crudo.decode("cp1252", "replace")
    return s.replace("\r\n", "\n")
```

### \_guardar\_notas

Guarda las notas y añade la versión anterior al historial.

```python
def _guardar_notas(i, texto):
    """Antes de reemplazar las notas, la version
    anterior se agrega a notas_historial.md: nada se
    pierde."""
    if not isinstance(texto, str):
        raise ValueError("Faltan las notas")
    carpeta = C.carpeta_captura(i)
    p = carpeta / "notas.md"
    with CANDADO:
        texto = texto.replace("\r\n", "\n")
        antes = _leer_notas(i)
        copia = bool(antes.strip()) and antes != texto
        if copia:
            with open(carpeta / "notas_historial.md", "a",
                encoding="utf-8") as f:
                f.write(f"\n===== Versión reemplazada "
                    f"el "
                    f"{dt.datetime.
                        now():%Y-%m-%d %H:%M:%S}"
                    f" =====\n{antes.rstrip()}\n")
        temp = carpeta / "notas.md.parte"
        temp.write_text(texto, encoding="utf-8")
        os.replace(temp, p)
    return {"ok": True, "copia": copia}
```

### \_local

Acepta solo peticiones de la propia app.

```python
def _local(h):
    """solo la propia pagina de la app puede usar la
    API (ninguna web abierta en el navegador)"""
    anfitrion = (h.headers.get("Host")
        or "").split(":")[0]
    origen = h.headers.get("Origin")
    return anfitrion in ("127.0.0.1",
        "localhost") and (not origen
        or urlparse(origen).netloc == h.headers.get(
          "Host"))
```

### \_trabajo

Ejecuta una tarea en un hilo y guarda su estado.

```python
def _trabajo(fn, **kw):
    tid = uuid.uuid4().hex[:10]
    est = {"estado": "corriendo", "log": [],
        "progreso": 0.0, "mensaje": "", "resultado": None,
        "error": None}
    # se conservan los que corren y los ultimos terminados
    with CANDADO:
        hechos = [k for k,
            v in TRABAJOS.items()
            if v["estado"] != "corriendo"]
        for k in hechos[:-MAX_TERMINADOS]:
            del TRABAJOS[k]
        TRABAJOS[tid] = est

    def log(m): est["log"].append(str(m))
    def prog(p, m=""):
        est["progreso"] = p
        est["mensaje"] = m or est["mensaje"]

    def run():
        try:
            est["resultado"] = fn(log=log, progreso=prog,
                **kw)
            est["estado"] = "listo"
            est["progreso"] = 1.0
        except Exception as e:
            est["estado"] = "error"
            est["error"] = str(e)
            est["log"].append("ERROR: " + str(e))
            traceback.print_exc()
    threading.Thread(target=run, daemon=True).start()
    return tid
```

### H

Controlador de peticiones HTTP.

```python
class H(BaseHTTPRequestHandler):
```

### H.log\_message

Silencia el registro de cada petición.

```python
    def log_message(self, *a):
        pass
```

### H.handle

Ignora las conexiones que corta el navegador.

```python
    def handle(self):
        # el navegador cancela descargas (audio/video al
        # saltar de tramo, pestana cerrada): no es un
        # error
        try:
            super().handle()
        except (ConnectionError, TimeoutError):
            pass
```

### H.\_cuerpo

Lee el cuerpo JSON.

```python
    def _cuerpo(self):
        n = int(self.headers.get("Content-Length") or 0)
        if not 0 <= n <= MAX_JSON:
            raise ValueError("Petición demasiado grande")
        return json.loads(self.rfile.read(n)
            or b"{}") if n else {}
```

### H.\_descartar

Lee y tira el cuerpo de una petición rechazada.

```python
    def _descartar(self):
        """Lee y tira el cuerpo de una peticion
        rechazada, para que el navegador alcance a
        recibir la respuesta."""
        n = int(self.headers.get("Content-Length") or 0)
        if not 0 <= n <= MAX_SUBIDA:
            self.close_connection = True; return
        while n > 0:
            c = self.rfile.read(min(1 << 20, n))
            if not c:
                break
            n -= len(c)
```

### H.\_subir

Guarda una carga completa; si se corta, no deja nada a medias.

```python
    def _subir(self, nombre):
        n = int(self.headers.get("Content-Length") or 0)
        try:
            nombre = _nombre_subida(nombre)
            if not 0 < n <= MAX_SUBIDA:
                raise ValueError("El archivo está vacío "
                    "o pesa más de 4 GB.")
        except ValueError:
            self._descartar(); raise
        temp = C.ENTRADA / f"{uuid.uuid4().hex}.parte"
        resto = n
        try:
            with open(temp, "wb") as f:
                while resto > 0:
                    c = self.rfile.read(min(1 << 20,
                          resto))
                    if not c:
                        break
                    f.write(c); resto -= len(c)
            if resto:
                raise ValueError("La carga se interrumpi"
                    "ó; vuelve a cargar el archivo.")
            os.replace(temp, C.ENTRADA / nombre)
        finally:
            temp.unlink(missing_ok=True)
        return nombre
```

### H.do\_GET

Rutas de consulta y archivos.

```python
    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k,
            v in parse_qs(u.query).items()}
        p = unquote(u.path)
        try:
            if not _local(self):
                return _json(self,
                    {"error": "origen no permitido"}, 403)
            # enlace de arranque: la clave pasa a una
            # cookie y sale de la direccion
            if p == "/" and "k" in q and _igual(q["k"],
                CLAVE):
                self.send_response(303)
                self.send_header("Set-Cookie",
                    f"{_galleta(self)}={CLAVE}; Path=/; "
                    f"HttpOnly; SameSite=Strict")
                self.send_header("Location", "/")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if p.startswith(("/api/",
                  "/datos/")) and not _autorizado(self):
                return _json(self, {"error": SIN_CLAVE},
                    401)
            if p == "/api/notas":
                return _json(self,
                    {"texto": _leer_notas(q.get("id"))})
            if p == "/api/contactos":
                return _json(self,
                    contactos.info(int(q["norad"]),
                      q.get("nombre", "")))
            if p == "/api/perfil":
                pf = C.cargar_perfil()
                pf["_herramientas"] = {
                    "ffmpeg": bool(C.FFMPEG),
                    "gr_satellites": bool(C.GRSAT)}
                return _json(self, pf)
            if p == "/api/satelites":
                return _json(self,
                    sat.buscar(q.get("q", "")))
            if p == "/api/capturas":
                return _json(self, analyze.listar())
            if p.startswith("/api/captura/"):
                return _json(self,
                    C.leer_captura(
                      p[len("/api/captura/"):]))
            if p.startswith("/api/trabajo/"):
                t = TRABAJOS.get(p.split("/")[-1])
                return _json(self,
                    t if t
                    else {"error": "trabajo desconocido"},
                    200 if t else 404)
            if p == "/api/inspeccionar":
                return _json(self,
                    entrada.inspeccionar(q.get("archivo",
                        "")))
            if p == "/api/pases":
                pf = C.cargar_perfil()
                ns = [int(n) for n in q.get("norads",
                      "").split(",")
                    if n] or pf.get("favoritos", [25544])
                return _json(self, sat.proximos_pases(ns,
                      float(q.get("horas", 24)), pf,
                      float(q.get("min_elev", 10))))
            if p.startswith("/datos/"):
                r = (C.DATOS / p[7:]).resolve()
                if C.DATOS.resolve() not in r.parents:
                    return _json(self,
                        {"error": "ruta no permitida"},
                        403)
                return _archivo(self, r,
                    self.headers.get("Range"))
            r = (WEB / ("index.html" if p == "/"
                  else p.lstrip("/"))).resolve()
            if WEB.resolve() not in r.parents:
                return _json(self, {"error": "no"}, 403)
            return _archivo(self, r)
        except Exception as e:
            return _json(self, {"error": str(e)}, 500)
```

### H.do\_POST

Rutas de acción.

```python
    def do_POST(self):
        u = urlparse(self.path)
        p = u.path
        q = {k: v[0] for k,
            v in parse_qs(u.query).items()}
        try:
            if not _local(self):
                self._descartar()
                return _json(self,
                    {"error": "origen no permitido"}, 403)
            if not _autorizado(self):
                self._descartar()
                return _json(self, {"error": SIN_CLAVE},
                    401)
            if p == "/api/subir":
                return _json(self,
                    {"ok": True,
                      "archivo": self._subir(
                        q.get("nombre", "audio.wav"))})
            b = self._cuerpo()
            if p == "/api/perfil":
                return _json(self, C.guardar_perfil(b))
            if p == "/api/actualizar":
                return _json(self,
                    {"ok": sat.actualizar()})
            if p == "/api/analizar":
                return _json(self,
                    {"trabajo": _trabajo(analyze.analizar,
                        ruta_audio=entrada.ruta_entrada(
                          b["archivo"]),
                        inicio_zona=b.get("zona")
                        or "local", norad=int(b["norad"]),
                        freq_mhz=float(b["freq"]),
                        nombre=b.get("nombre") or None,
                        inicio_local=b.get("inicio")
                        or None,
                        cw_freq=float(b["cw_freq"])
                        if b.get("cw_freq") else None,
                        digital_on=bool(
                          b.get("digital")))})
            if p == "/api/reanalizar_cw":
                r = C.leer_captura(b["id"])
                au = _audio_de(r)
                return _json(self,
                    {"trabajo": _trabajo(analyze.analizar,
                        ruta_audio=au, norad=r["norad"],
                        freq_mhz=r["freq_mhz"],
                        nombre=r["nombre"],
                        inicio_local=_inicio_de_reanalisis
                        (r, au),
                        cw_freq=float(b["cw_freq"]),
                        digital_on=False)})
            if p == "/api/publicar":
                if b["tipo"] == "sstv":
                    return _json(self,
                        {"carpeta": publish.publicar_sstv(
                            b["id"], int(b.get("n", 1)),
                            b.get("correo_op", ""))})
                if b["tipo"] == "melodia":
                    return _json(self,
                        {
                          "carpeta":
                          publish.publicar_melodia(
                            b["id"], int(b.get("n", 1)),
                            b.get("correo_op", ""))})
                if b["tipo"] == "pase":
                    return _json(self,
                        {"carpeta": publish.publicar_pase(
                            b["id"], 1,
                            b.get("correo_op", ""))})
                if b["tipo"] == "cw_deriva":
                    return _json(self,
                        {
                          "carpeta":
                          publish.publicar_cw_deriva(
                            b["id"], int(b.get("n", 1)),
                            b.get("correo_op", ""))})
                return _json(self,
                    {"carpeta": publish.publicar_cw(
                        b["id"], b.get("correo_op", ""))})
            if p == "/api/contactos/buscar":
                return _json(self,
                    contactos.buscar_en_web(
                      int(b["norad"])))
            if p == "/api/contactos/guardar":
                return _json(self,
                    {"guardados": contactos.guardar(
                        int(b["norad"]),
                        b.get("correo", ""),
                        b.get("uso", ""),
                        b.get("fuente", ""))})
            if p == "/api/informe":
                d = informe.crear(C.leer_captura(b["id"]),
                    b.get("idioma", "en"),
                    bool(b.get("elevacion")))
                return _json(self,
                    {k: (analyze._rel(v) if v else None)
                      for k, v in d.items()})
            if p == "/api/correo":
                d = correo.crear(C.leer_captura(b["id"]),
                    b.get("para", ""),
                    b.get("idioma", "en"),
                    bool(b.get("elevacion")),
                    bool(b.get("adjuntar_datos", True)))
                d["carpeta"] = analyze._rel(d["carpeta"])
                return _json(self, d)
            if p == "/api/notas":
                return _json(self,
                    _guardar_notas(b.get("id"),
                      b.get("texto")))
            if p == "/api/abrir":
                r = _abrible(b["ruta"])
                if hasattr(os, "startfile"):
                    os.startfile(r)
                return _json(self, {"ok": True})
            return _json(self,
                {"error": "ruta desconocida"}, 404)
        except Exception as e:
            traceback.print_exc()
            return _json(self, {"error": str(e)}, 400)
```

### main

Abre el servidor en el primer puerto libre y el navegador.

```python
def main(puerto=8765, abrir=True):
    srv = None
    for pt in range(puerto, puerto + 20):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", pt),
                H)
            break
        except OSError:
            continue
    if not srv: raise SystemExit("No hay puertos libres")
    url = f"http://127.0.0.1:{pt}/?k={CLAVE}"
    print(f"RadioPases escuchando en el puerto {pt}  "
        f"(Ctrl+C para cerrar)")
    print(f"Si el navegador no se abre, o la app pide "
        f"la clave, abre este enlace (no lo "
        f"compartas):\n  {url}", flush=True)
    if not C.FFMPEG:
        print("AVISO: ffmpeg no encontrado; instala "
            "radioconda.")
    if abrir:
        threading.Timer(1.0,
            lambda: webbrowser.open(url)).start()
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
```

## web/index.html

Estructura de la interfaz: pestañas, formularios y zonas de resultado.

### Cabecera, cabina y pestañas

```html
<!doctype html>
<!-- RadioPases · Copyright (C) 2026 [autor original]
  (proyecto original)
     SPDX-License-Identifier: GPL-3.0-or-later
     Software libre sin garantía. Conserva la atribución
       de origen: ver NOTICE y LICENSE. -->
<html lang="es">
<head>
<meta charset="utf-8"><meta name="viewport"
  content="width=device-width,initial-scale=1">
<title>RadioPases · Estación de recepción de
  satélites</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="cabina">
  <svg class="estrella" viewBox="0 0 100 100"
    aria-hidden="true"><circle cx="50" cy="50" r="46"
    class="aro"/><polygon
    points="50,12 61,40 91,40 67,58 76,87 50,69 24,87
    33,58 9,40 39,40" class="est"/></svg>
  <div class="titulo">
    <div class="ru">СТАНЦИЯ ПРИЁМА СПУТНИКОВ</div>
    <h1>RADIOPASES</h1>
    <div class="sub">Cuaderno de pases · <span
      id="hdrInd">—</span> · <span
      id="hdrGrid">—</span></div>
  </div>
  <div class="lamparas">
    <div class="lampara"><i
      id="lampFfmpeg"></i><span>ffmpeg</span></div>
    <div class="lampara"><i
      id="lampGr"></i><span>gr-sats</span></div>
    <div class="lampara"><i
      id="lampJob"></i><span>proceso</span></div>
  </div>
</header>
<nav class="pestanas" id="nav">
  <button data-v="estacion"
    class="act"><b>ШТАБ</b>Estación</button>
  <button data-v="nueva"><b>ПРИЁМ</b>Nueva
    captura</button>
  <button data-v="diario"><b>ЖУРНАЛ</b>Diario</button>
  <button data-v="pases"><b>ПРОГНОЗ</b>Próximos
    pases</button>
  <button data-v="resultado" id="tabRes"
    hidden><b>ИТОГ</b>Resultado</button>
</nav>
<main>
```

### Sección: ESTACION

```html
<!-- ESTACION -->
<section id="v-estacion" class="vista act">
  <div class="panel"><h2>Datos del operador</h2>
    <div class="rejilla">
      <label>Indicativo<input
        id="p_indicativo"></label><label>Grid
        locator<input id="p_grid"
        placeholder="JJ00"></label>
      <label>Altitud (m)<input id="p_altitud_m"
        type="number"></label><label>Zona horaria
        (UTC±h)<input id="p_utc_offset_h" type="number"
        step="0.5"></label>
      <label>Tu nombre<input
        id="p_nombre"></label><label>Correo (para ARISS y
        reportes)<input id="p_correo"
        type="email"></label>
      <label class="ancho">Ciudad / país<input
        id="p_ciudad"></label>
      <label>Cable de antena (m)<input
        id="p_cable_m"></label><label
        >Preamplificador<input
        id="p_preamplificador"></label>
      <label class="ancho">Cómo grabas el audio<input
        id="p_grabador"></label>
    </div>
  </div>
  <div class="dos">
    <div class="panel"><h2>Radios</h2><div
      id="listaRadios" class="lista"></div><div
      class="agregar"><input id="nuevoRadio"
      placeholder="Ej. radio de mano"><button
      class="boton peq"
      id="addRadio">Añadir</button></div></div>
    <div class="panel"><h2>Antenas</h2><div
      id="listaAntenas" class="lista"></div><div
      class="agregar"><input id="nuevaAntena"
      placeholder="Ej. Yagi 3 elementos VHF"><button
      class="boton peq"
      id="addAntena">Añadir</button></div></div>
  </div>
  <div class="acciones"><button class="boton"
    id="guardarPerfil">Guardar estación</button><button
    class="boton sec" id="actSat">Actualizar datos de
    SatNOGS</button><span id="msgPerfil"
    class="msg"></span></div>
</section>
```

### Sección: NUEVA

```html
<!-- NUEVA -->
<section id="v-nueva" class="vista">
  <div class="panel"><h2>1 · Audio del pase</h2>
    <label class="soltar" id="soltar"><input type="file"
      id="archivo" multiple
      accept="audio/*,video/*,.wav,.m4a,.mp3,.mp4,.flac,
      .ogg,.aac,.zip"><span id="soltarTxt">Arrastra aquí
      la grabación (WAV, M4A, MP3, MP4…) o pulsa para
      elegirla. También el ZIP de tu captura SDR (si viene
      en 3 partes, selecciónalas juntas)</span></label>
    <div id="infoHora" class="msg"></div>
  </div>
  <div class="panel"><h2>2 · Satélite y sintonía</h2>
    <div class="rapidos"><span>Atajos:</span><button
      class="chip" data-n="25544" data-f="437.550"
      data-nom="ISS">ISS · SSTV 437,550</button><button
      class="chip" data-n="25544" data-f="145.800"
      data-nom="ISS">ISS · voz 145,800</button></div>
    <div class="buscar"><input id="busca"
      placeholder="Busca por nombre o NORAD (ISS,
      ITUpSAT1, 35935…)"><button class="boton
      peq" id="btnBuscar">Buscar</button></div>
    <div id="resultadosSat" class="chips"></div>
    <div class="rejilla">
      <label>Satélite elegido<input id="n_nombre"
        placeholder="—"></label><label>NORAD<input
        id="n_norad" type="number"></label>
      <label>Frecuencia que sintonizaste (MHz)<input
        id="n_freq" type="number" step="0.001"></label>
      <label>Hora de inicio — solo si el archivo no la
        trae<input id="n_inicio"
        placeholder="2026-01-31 14:05:00"></label>
      <label>La hora que escribes es<select
        id="n_zona"><option value="local">Hora local de mi
        estación</option><option
        value="utc">UTC</option></select></label>
      <label>Frecuencia del tono CW (Hz) — opcional<input
        id="n_cw" type="number"
        placeholder="ej. 977"></label>
      <label class="chk"><input type="checkbox"
        id="n_dig"> Decodificación digital (gr_satellites,
        lenta)</label>
    </div>
    <div id="txSel" class="chips"></div>
  </div>
  <div class="acciones"><button class="boton grande"
    id="analizar">▶ ANALIZAR PASE</button><span
    id="msgNueva" class="msg"></span></div>
  <div class="panel consola" id="panelJob" hidden><div
    class="barra"><div id="barra"></div></div><div
    id="jobMsg" class="jobmsg"></div><pre
    id="consola"></pre></div>
</section>
```

### Sección: DIARIO

```html
<!-- DIARIO -->
<section id="v-diario" class="vista"><div
  class="panel"><h2>Diario de pases</h2><table
  class="tabla" id="tablaDiario"><thead><tr><th>Fecha
  local</th><th>Satélite</th><th>Elev.
  máx</th><th>Veredicto</th></tr></thead><tbody></tbody
  ></table></div></section>
```

### Sección: PASES

```html
<!-- PASES -->
<section id="v-pases" class="vista"><div
  class="panel"><h2>Próximos pases sobre tu grid</h2>
  <div class="agregar"><input id="pNorads"
    placeholder="NORAD separados por coma (25544,
    35935…)"><input id="pHoras" type="number" value="24"
    style="max-width:90px"><button class="boton peq"
    id="btnPases">Calcular</button></div>
  <table class="tabla"
    id="tablaPases"><thead><tr><th>Satélite</th><th>Inicio
    (local)</th><th>Máx.</th><th>Elev.</th><th>Azimut</th
    ></tr></thead><tbody></tbody></table></div></section>
```

### Sección: RESULTADO

```html
<!-- RESULTADO -->
<section id="v-resultado" class="vista"><div
  id="resultado"></div></section>
</main>
<footer>RadioPases · todo se procesa en tu computador ·
  datos orbitales de SatNOGS DB · 73<br>Basado en
  RadioPases, proyecto original de [autor original] ·
  Software libre GPL-3.0-or-later, sin ninguna garantía
  (ver LICENSE y NOTICE)</footer>
<script src="app.js"></script>
</body>
</html>
```

## web/style.css

Apariencia de la interfaz.

```css
/* RadioPases · Copyright (C) 2026 [autor original]
  (proyecto original)
   SPDX-License-Identifier: GPL-3.0-or-later
   Software libre sin garantía. Conserva la atribución de
  origen: ver NOTICE y LICENSE. */
:root{--hierro:#17120e;--hierro2:#241b14;--latón:#c9a24b;
  --latón2:#8a6a2a;--cobre:#b8662f;--rojo:#9b1c1c;
  --rojo2:#c0392b;--crema:#efe2c0;--tinta:#cdbf9e;
  --verde:#7fbf5a;--ambar:#ffb347;--cian:#4fb3c7}
*{box-sizing:border-box}
body{margin:0;color:var(--crema);
  font:15px/1.45 "Segoe UI",Tahoma,sans-serif;
  min-height:100vh;
background:radial-gradient(ellipse at 20% 0%,#3a2a1a 0,
  transparent 55%),radial-gradient(ellipse at 90% 100%,
  #3a1414 0,transparent 50%),
  repeating-linear-gradient(45deg,#1a140f 0 6px,#17120e
  6px 12px)}
header.cabina{display:flex;align-items:center;gap:18px;
  padding:14px 28px;border-bottom:6px double
  var(--latón2);background:linear-gradient(#2b1f15,
  #1b140e);box-shadow:0 6px 24px #000a}
.estrella{width:74px;height:74px;
  filter:drop-shadow(0 0 6px #c0392b88)}.estrella .aro{
  fill:#2a1b12;stroke:var(--latón);stroke-width:4}
  .estrella .est{fill:var(--rojo2);stroke:#ffd27a;
  stroke-width:2}
.titulo .ru{letter-spacing:.35em;font-size:12px;
  color:var(--latón);font-weight:700}
h1{margin:0;font:900 40px Impact,"Arial Black",sans-serif;
  letter-spacing:.12em;color:var(--crema);
  text-shadow:2px 2px 0 var(--rojo),0 0 18px #c9a24b55}
.sub{color:var(--tinta);font-size:13px}
.lamparas{margin-left:auto;display:flex;gap:14px}.lampara{
  text-align:center;font-size:10px;letter-spacing:.1em;
  text-transform:uppercase;color:var(--tinta)}
.lampara i{display:block;width:20px;height:20px;
  border-radius:50%;margin:0 auto 4px;background:#3b2a20;
  border:2px solid var(--latón2);
  box-shadow:inset 0 0 6px #000}
.lampara i.on{background:radial-gradient(circle at 35%
  30%,#d6ff9c,var(--verde));
  box-shadow:0 0 10px var(--verde)}.lampara i.warn{
  background:radial-gradient(circle at 35% 30%,#ffd9a0,
  var(--ambar));box-shadow:0 0 10px var(--ambar);
  animation:parp 1s infinite}
@keyframes parp{50%{opacity:.35}}
nav.pestanas{display:flex;gap:6px;padding:14px 28px 0;
  flex-wrap:wrap}
nav button{background:linear-gradient(#3b2b1d,#241b14);
  color:var(--tinta);border:2px solid var(--latón2);
  border-bottom:none;border-radius:10px 10px 0 0;
  padding:8px 18px;cursor:pointer;
  font:600 13px "Segoe UI";text-align:left}
nav button b{display:block;font-size:10px;
  letter-spacing:.25em;color:var(--latón)}nav button.act{
  background:linear-gradient(#6b2a1c,#4a1c14);
  color:var(--crema);box-shadow:0 -3px 12px #c0392b44}
main{padding:0 28px 28px}.vista{display:none;
  border:2px solid var(--latón2);
  border-radius:0 12px 12px 12px;padding:18px;
  background:linear-gradient(#1f1812,#16110c);
  box-shadow:inset 0 0 40px #000a}.vista.act{
  display:block}
.panel{position:relative;margin:0 0 16px;
  padding:18px 20px;border:2px solid var(--latón2);
  border-radius:10px;
  background:linear-gradient(145deg,#2d2217,#1d1610);
  box-shadow:inset 0 0 0 4px #1b140e,inset 0 0 0 5px
  #5a4420,0 4px 14px #0008}
.panel:before,.panel:after{content:"";position:absolute;
  top:7px;width:9px;height:9px;border-radius:50%;
  background:radial-gradient(circle at 35% 30%,#fff3c4,
  var(--latón2));box-shadow:0 0 0 1px #000}.panel:before{
  left:7px}.panel:after{right:7px}
h2{margin:0 0 12px;font:700 15px "Segoe UI";
  letter-spacing:.18em;text-transform:uppercase;
  color:var(--latón);
  border-bottom:1px dashed var(--latón2);
  padding-bottom:6px}
.rejilla{display:grid;
  grid-template-columns:repeat(auto-fit,minmax(220px,
  1fr));gap:12px}.ancho{grid-column:1/-1}.dos{
  display:grid;grid-template-columns:1fr 1fr;gap:16px}
  @media(max-width:800px){.dos{grid-template-columns:1fr}}
label{display:flex;flex-direction:column;gap:4px;
  font-size:12px;color:var(--tinta);letter-spacing:.04em}
  label.chk{flex-direction:row;align-items:center;gap:8px}
input,textarea,select{background:#120e0a;
  color:var(--crema);border:1px solid var(--latón2);
  border-radius:5px;padding:8px 10px;
  font:14px "Consolas","Segoe UI",monospace;
  box-shadow:inset 0 2px 6px #000}
input:focus,textarea:focus{outline:2px solid var(--cobre)}
.boton{background:linear-gradient(#c0392b,#7d1d14);
  color:#fff1d0;border:2px solid #e0b25c;
  border-radius:8px;padding:10px 22px;
  font:700 14px "Segoe UI";letter-spacing:.12em;
  text-transform:uppercase;cursor:pointer;
  box-shadow:0 4px 0 #4a0f0a,0 6px 14px #000a}
.boton:active{transform:translateY(3px);
  box-shadow:0 1px 0 #4a0f0a}.boton.sec{
  background:linear-gradient(#5a4420,#3a2b14)}.boton.peq{
  padding:7px 14px;font-size:12px}.boton.grande{
  font-size:18px;padding:14px 36px}.boton:disabled{
  filter:grayscale(1);opacity:.5;cursor:wait}
.acciones{display:flex;gap:12px;align-items:center;
  flex-wrap:wrap;margin:6px 0}.msg{color:var(--ambar);
  font-size:13px}
.lista .fila{display:flex;align-items:center;gap:10px;
  padding:8px;border:1px solid #4a3a20;border-radius:6px;
  margin-bottom:6px;background:#17110c}.fila.activa{
  border-color:var(--verde);box-shadow:0 0 8px #7fbf5a44}
  .fila span{flex:1}
.fila button{background:none;
  border:1px solid var(--latón2);color:var(--latón);
  border-radius:4px;cursor:pointer;padding:3px 8px}
.agregar,.buscar{display:flex;gap:8px;margin-top:8px}
  .agregar input,.buscar input{flex:1}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}
  .chip{background:#2a2016;color:var(--crema);
  border:1px solid var(--latón2);border-radius:20px;
  padding:6px 14px;cursor:pointer;font-size:13px}
  .chip:hover,.chip.sel{background:var(--rojo);
  border-color:#ffd27a}
.rapidos{display:flex;gap:8px;align-items:center;
  flex-wrap:wrap;margin-bottom:8px;color:var(--tinta);
  font-size:13px}
.soltar{display:block;border:3px dashed var(--latón2);
  border-radius:12px;padding:34px;text-align:center;
  cursor:pointer;color:var(--tinta);background:#140f0b}
  .soltar.sobre,.soltar.listo{border-color:var(--verde);
  color:var(--verde)}.soltar input{display:none}
.consola pre{background:#0a0806;color:#9fe27a;
  padding:12px;border-radius:6px;max-height:260px;
  overflow:auto;font:12px Consolas,monospace;
  border:1px solid #3b2d17}
.barra{height:16px;background:#0c0906;
  border:2px solid var(--latón2);border-radius:9px;
  overflow:hidden}#barra{height:100%;width:0;
  background:repeating-linear-gradient(45deg,var(--rojo2)
  0 10px,var(--cobre) 10px 20px);transition:width .4s}
  .jobmsg{margin:6px 0;color:var(--latón);font-size:13px;
  letter-spacing:.1em;text-transform:uppercase}
.tabla{width:100%;border-collapse:collapse}.tabla th{
  color:var(--latón);text-align:left;font-size:12px;
  letter-spacing:.15em;text-transform:uppercase;
  border-bottom:2px solid var(--latón2);padding:6px}
  .tabla td{padding:8px 6px;
  border-bottom:1px solid #3a2d1a}.tabla tr.clic{
  cursor:pointer}.tabla tr.clic:hover{background:#3a1c14}
.insignia{display:inline-block;padding:2px 10px;
  border-radius:12px;font-size:12px;font-weight:700}
  .ins-ok{background:#2e5a1c;color:#d6ffb0}.ins-med{
  background:#6b4a14;color:#ffe3a8}.ins-no{
  background:#3a3a3a;color:#bbb}
.nixie{display:flex;gap:14px;flex-wrap:wrap;
  margin:10px 0 18px}.disco{min-width:130px;
  text-align:center;padding:12px;
  border:2px solid var(--latón);border-radius:12px;
  background:radial-gradient(circle at 50% 30%,#2b1c10,
  #0d0805)}
.disco b{display:block;
  font:700 34px "Courier New",monospace;
  color:var(--ambar);text-shadow:0 0 12px #ff8a00}
  .disco small{color:var(--tinta);font-size:11px;
  letter-spacing:.14em;text-transform:uppercase}
.veredicto{font:900 22px Impact,sans-serif;
  letter-spacing:.06em;margin:4px 0 8px}.veredicto.ok{
  color:var(--verde)}.veredicto.no{color:var(--tinta)}
.galeria{display:grid;
  grid-template-columns:repeat(auto-fit,minmax(300px,
  1fr));gap:14px}.galeria figure{margin:0;padding:10px;
  border:2px solid var(--latón2);border-radius:8px;
  background:#0f0b08}.galeria img{width:100%;
  border-radius:4px;image-rendering:auto}
  .galeria figcaption{font-size:12px;color:var(--tinta);
  margin-top:6px}
audio{width:100%;margin:4px 0}.fila-aud{margin:8px 0;
  font-size:13px;color:var(--tinta)}
textarea{width:100%;min-height:90px}.subt{
  color:var(--latón);font-size:13px;letter-spacing:.12em;
  text-transform:uppercase;margin:16px 0 6px}
footer{text-align:center;padding:16px;color:#7d6a45;
  font-size:12px;letter-spacing:.1em}
.aviso{border-left:4px solid var(--ambar);
  padding:8px 12px;background:#2b2010;color:var(--crema);
  font-size:13px;margin:8px 0}
a{color:var(--cian)}
#resultado label{display:block;margin:6px 0}
  #resultado label input:not([type=checkbox]),#resultado
  label textarea,#resultado label select{width:100%;
  box-sizing:border-box}#mBorrador textarea{
  min-height:320px}.fila small{color:var(--tinta);
  opacity:.85;overflow-wrap:anywhere}.chip a{
  color:var(--crema);text-decoration:none}details pre{
  font-size:12px}#contactos>div{margin:5px 0}
```

## web/app.js

Comportamiento de la interfaz: peticiones, paneles y botones.

### Cabecera y ayudantes

```javascript
/* RadioPases · Copyright (C) 2026 [autor original]
   (proyecto original)
   SPDX-License-Identifier: GPL-3.0-or-later
   Software libre sin garantía. Conserva la atribución
   de origen: ver NOTICE y LICENSE.*/
const $=s=>document.querySelector(s),$$=s=>[...document.
  querySelectorAll(s)];
const api=async(u,b)=>{const r=await fetch(u,b===undefined
  ?{}:{method:'POST',headers:{'Content-Type'
  :'application/json'},body:JSON.stringify(b)});
  const j=await r.json();if(!r.ok||j.error
  )throw new Error(j.error||'error');return j};
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({
  '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let perfil={},archivoSubido=null,actual=null;

function ver(v){$$('.vista').forEach(e=>e.classList.
  toggle('act',e.id==='v-'+v));$$('#nav button').forEach(
  b=>b.classList.toggle('act',b.dataset.v===v));
  if(v==='diario')cargarDiario();if(v==='pases'
    &&!$('#tablaPases tbody').children.length)pases()}
$('#nav').addEventListener('click',e=>{const b=e.target.
  closest('button');if(b)ver(b.dataset.v)});
```

### Sección: estacion

```javascript
/* ---------- estacion ---------- */
const CAMPOS=['indicativo','grid','altitud_m',
  'utc_offset_h','nombre','correo','ciudad','cable_m',
  'preamplificador','grabador'];
function pintarPerfil(){CAMPOS.forEach(c=>$('#p_'+c).
  value=perfil[c]??'');$('#hdrInd').textContent=perfil.
  indicativo||'—';$('#hdrGrid').textContent=perfil.grid
  ||'—';
  $('#lampFfmpeg').className=perfil._herramientas?.ffmpeg
    ?'on':'warn';$('#lampGr').className=perfil.
    _herramientas?.gr_satellites?'on':'warn';
  const lista=(id,arr,act,clave)=>{$(id).innerHTML=arr.
    map((x,i)=>`<div class="fila ${i==perfil[act]?'activa'
    :''}"><span>${esc(x.nombre
    )}</span><button data-a="usar" data-k="${clave}" \
data-i\
="${i}">usar</button><button data-a="borrar" data-k="\
${clave}" data-i\
="${i}">✕</button></div>`).join('')};
  lista('#listaRadios',perfil.radios,'radio_activo',
    'radios');lista('#listaAntenas',perfil.antenas,
    'antena_activa','antenas')}
async function cargarPerfil(){perfil=await api(
  '/api/perfil');pintarPerfil()}
document.addEventListener('click',e=>{const b=e.target.
  closest('[data-a]');if(!b)return;const k=b.dataset.k,
  i=+b.dataset.i,act=k==='radios'?'radio_activo'
  :'antena_activa';
  if(b.dataset.a==='usar')perfil[act]=i;else if(perfil[k].
    length>1){perfil[k].splice(i,1);
    perfil[act]=0}pintarPerfil()});
$('#addRadio').onclick=()=>{const v=$('#nuevoRadio').value
  .trim();if(v){perfil.radios.push({nombre:v,notas:''});
  $('#nuevoRadio').value='';pintarPerfil()}};
$('#addAntena').onclick=()=>{const v=$('#nuevaAntena').
  value.trim();if(v){perfil.antenas.push({nombre:v});
  $('#nuevaAntena').value='';pintarPerfil()}};
$('#guardarPerfil').onclick=async()=>{CAMPOS.forEach(c=>
  perfil[c]=$('#p_'+c).value);['altitud_m','utc_offset_h']
  .forEach(c=>perfil[c]=parseFloat(perfil[c])||0);
  try{perfil=await api('/api/perfil',perfil);
    await cargarPerfil();$('#msgPerfil').textContent=
    '✔ Estación guardada'}catch(e){$('#msgPerfil').
    textContent='✖ '+e.message}};
$('#actSat').onclick=async()=>{$('#msgPerfil').
  textContent='Descargando de SatNOGS…';try{
  await api('/api/actualizar',{});$('#msgPerfil').
  textContent='✔ Datos orbitales actualizados'}catch(e){
  $('#msgPerfil').textContent='✖ '+e.message}};
```

### Sección: nueva captura

```javascript
/* ---------- nueva captura ---------- */
const soltar=$('#soltar');
['dragover','dragenter'].forEach(ev=>soltar.
  addEventListener(ev,e=>{e.preventDefault();
  soltar.classList.add('sobre')}));
['dragleave','drop'].forEach(ev=>soltar.addEventListener(
  ev,e=>{e.preventDefault();soltar.classList.remove(
  'sobre')}));
soltar.addEventListener('drop',e=>{if(e.dataTransfer.
  files[0])subirVarios(e.dataTransfer.files)});
$('#archivo').onchange=e=>{if(e.target.files[0]
  )subirVarios(e.target.files)};
async function subirVarios(lista){const fs=[...lista];
  const zips=fs.filter(f=>/\.zip$/i.test(f.name));
  if(zips.length<2)return subir(fs[0]);
  for(const f of zips.slice(0,-1)){$('#soltarTxt').
    textContent=`Subiendo ${f.name}…`;try{await enviar(f)
    }catch(e){return falloCarga(f,e)}}
  return subir(zips[zips.length-1])}
async function enviar(f){if(f.size>4*1024**3
  )throw new Error('El archivo pesa más de 4 GB.');
  const r=await fetch('/api/subir?nombre='+
    encodeURIComponent(f.name),{method:'POST',body:f});
    const j=await r.json();if(!r.ok||j.error
    )throw new Error(j.error||'error');return j}
function falloCarga(f,e){archivoSubido=null;
  soltar.classList.remove('listo');$('#soltarTxt').
  textContent=`✖ No se pudo subir ${f.name}`;
  $('#infoHora').textContent=e.message}
async function subir(f){$('#soltarTxt').textContent=
  `Subiendo ${f.name} (${(f.size/1e6).toFixed(1)} MB)…`;
  let j;try{j=await enviar(f)}catch(e){return falloCarga(
    f,e)}
  archivoSubido=null;$('#infoHora').textContent=
    'Revisando el archivo…';
  try{const i=await api('/api/inspeccionar?archivo='+
    encodeURIComponent(j.archivo));archivoSubido=i.
    archivo;
    soltar.classList.add('listo');$('#soltarTxt').
      textContent='✔ '+i.archivo.split('/').pop()+(i.iq
      ?' + IQ':'')+' · listo para analizar';
      $('#n_inicio').value='';$('#n_zona').value='local';
    const tz=h=>'UTC'+(h<0?'−':'+')+Math.abs(h);
    $('#infoHora').textContent=!i.inicio_utc
      ?'No encontré la hora en el archivo: escríbela \
abajo.':i.venia_en_utc?`🕒 La hora venía en UTC: ${i.
      inicio_utc} → hora local de tu estación: ${i.
      inicio_local} (${tz(i.utc_offset_h
      )}). La uso automáticamente; deja la hora en \
blanco.`:`🕒 Inicio local: ${i.inicio_local} (= ${i.
      inicio_utc} UTC) · ${i.
      fuente_hora}. Deja la hora en blanco para usarla.`;
    if(i.norad){$('#n_norad').value=i.norad;
      $('#n_nombre').value=i.satelite||'';if(i.freq_mhz)$(
      '#n_freq').value=i.freq_mhz}
  }catch(e){$('#soltarTxt').textContent=
    '✖ No se pudo usar el archivo';$('#infoHora').
    textContent=e.message}}
$$('.chip[data-n]').forEach(c=>c.onclick=()=>{
  $('#n_nombre').value=c.dataset.nom;$('#n_norad').value=c
  .dataset.n;$('#n_freq').value=c.dataset.f});
async function buscarSat(){const q=$('#busca').value;
  $('#resultadosSat').innerHTML='Buscando…';
  const r=await api('/api/satelites?q='+
    encodeURIComponent(q));$('#resultadosSat').innerHTML=r
    .map((s,i)=>`<button class="chip" data-i="${i}">${esc(
    s.nombre)} · ${s.norad}</button>`).join('')
    ||'Sin resultados';
  $$('#resultadosSat .chip').forEach(c=>c.onclick=()=>{
    const s=r[+c.dataset.i];$('#n_nombre').value=s.nombre;
    $('#n_norad').value=s.norad;
    $('#txSel').innerHTML='<span>Transmisores:</span>'+s.
      tx.map(t=>`<button class="chip" data-f="${t.
      mhz}">${t.mhz} MHz ${esc(t.modo||'')} ${t.baud
      ||''}</button>`).join('');
    $$('#txSel .chip').forEach(t=>t.onclick=()=>{
      $('#n_freq').value=t.dataset.f;$$('#txSel .chip').
      forEach(x=>x.classList.remove('sel'));
      t.classList.add('sel')});
    if(s.tx[0])$('#n_freq').value=s.tx[0].mhz})}
$('#btnBuscar').onclick=buscarSat;$('#busca').onkeydown=
  e=>{if(e.key==='Enter')buscarSat()};

async function seguir(tid,alFin){$('#panelJob').hidden=
  false;$('#lampJob').className='warn';
  const t=setInterval(async()=>{try{const j=await api(
    '/api/trabajo/'+tid);$('#barra').style.width=Math.
    round(j.progreso*100)+'%';$('#jobMsg').textContent=j.
    mensaje||'';
    const c=$('#consola');c.textContent=j.log.join('\n');
      c.scrollTop=c.scrollHeight;
    if(j.estado!=='corriendo'){clearInterval(t);
      $('#lampJob').className=j.estado==='listo'?'on':'';
      $('#analizar').disabled=false;if(j.estado==='listo'
      )alFin(j.resultado);else $('#msgNueva').textContent=
      '✖ '+j.error}}catch(e){clearInterval(t)}},900)}
$('#analizar').onclick=async()=>{if(!archivoSubido){
  $('#msgNueva').textContent='Primero elige el audio';
  return}
  const norad=$('#n_norad').value,freq=$('#n_freq').value;
    if(!norad||!freq){$('#msgNueva').textContent=
    'Indica satélite (NORAD) y frecuencia';return}
  $('#msgNueva').textContent='';$('#analizar').disabled=
    true;$('#consola').textContent='';
  try{const j=await api('/api/analizar',{archivo
    :archivoSubido,norad,freq,nombre:$('#n_nombre').value,
    inicio:$('#n_inicio').value,zona:$('#n_zona').value,
    cw_freq:$('#n_cw').value,digital:$('#n_dig').checked}
    );seguir(j.trabajo,r=>mostrar(r))}
  catch(e){$('#msgNueva').textContent='✖ '+e.message;
    $('#analizar').disabled=false}};
```

### Sección: diario / pases

```javascript
/* ---------- diario / pases ---------- */
function insignia(v){const ok=new RegExp(
  'SSTV RECIBIDA|TRAMA|'+
      'TELEMETRÍA DECODIFICADA|'+
      'CW DECODIFICADA').test(v),med=/CW|INDICIOS/.test(v
        );return `<span class="insignia ${ok?'ins-ok':med
        ?'ins-med':'ins-no'}">${esc(v)}</span>`}
async function cargarDiario(){const r=await api(
  '/api/capturas');$('#tablaDiario tbody').innerHTML=r.
  map(c=>`<tr class="clic" data-id="${esc(c.id
  )}"><td>${esc(c.inicio_local.replace('T',' ').slice(0,
  16))}</td><td>${esc(c.nombre)}</td><td>${c.
  elev_max}°</td><td>${insignia(c.veredicto)}</td></tr>`).
  join('')||'<tr><td colspan=4>Aún no hay \
capturas.</td></tr>';
  $$('#tablaDiario .clic').forEach(t=>t.onclick=async()=>
    mostrar(await api('/api/captura/'+t.dataset.id)))}
async function pases(){const n=$('#pNorads').value
  ||(perfil.favoritos||[25544]).join(',');
  $('#tablaPases tbody').innerHTML=
  '<tr><td colspan=5>Calculando…</td></tr>';
  const r=await api(
    `/api/pases?norads=${encodeURIComponent(n)}&horas=${$(
    '#pHoras').value||24}`),off=perfil.utc_offset_h||0;
  const loc=iso=>{const d=new Date(new Date(iso+'Z').
    getTime()+off*3600e3);return d.toISOString().replace(
    'T',' ').slice(5,16)};
  $('#tablaPases tbody').innerHTML=r.map(p=>
    `<tr><td>${esc(p.nombre)}</td><td>${loc(p.aos
    )} → ${loc(p.los).slice(6)}</td><td>${loc(p.tca).
    slice(6)}</td><td>${p.elev_max}°</td><td>${p.
    az_aos}° → ${p.az_los}°</td></tr>`).join('')
    ||'<tr><td colspan=5>Sin pases en ese \
plazo.</td></tr>'}
$('#btnPases').onclick=pases;
```

### Sección: KOSTKA

```javascript
/* ---------- KOSTKA ---------- */
function panelDebil(d){
  let h=`<div class="panel"><h2>KOSTKA · lectura de \
señal débil (sin CRC verificado)</h2><div>${d.
  candidatas} ráfaga(s) candidata(s) · ${d.rafagas.
  length} leída(s)</div>`;
  if(d.rafagas.length)h+=
    '<div class="aviso">⚠ Lectura por confirmar: no es \
una trama con CRC correcto y no debe subirse a SatNOGS \
como paquete válido.</div>';
  for(const c of d.coherencia)h+=`<div class="aviso">${c.
    coincide?'✔':'✖'} Los contadores avanzan ${c.
    contador_s} s y en la grabación pasaron ${c.
    grabacion_s} s.</div>`;
  for(const r of d.rafagas){h+=`<div><b>${r.utc.slice(11,
    19)} UTC · elevación ${r.elev}°</b> · cabecera ${r.
    puntaje_cabecera} (indicativo falso ${r.
    puntaje_indicativo_falso})<br><code>${esc(r.texto
    )}</code></div><table class="tabla"><tbody>`;
    h+=r.campos.map(c=>`<tr><td>${esc(c.etiqueta
      )}</td><td><b>${esc(c.mostrado)} ${esc(c.unidad
      )}</b></td><td>${esc(c.confianza)} · ${c.votos}/${c.
      de}</td></tr>`).join('')+'</tbody></table>'}
  return h+'</div>'}
const KCAMPOS={uptime_min:['U','Tiempo total encendido',
  'min'],reinicios:['R','Reinicios del radio',''],
  temp_mcu_c:['T','Temperatura del microcontrolador',
  '°C'],temp_pa_c:['P','Temperatura del amplificador',
  '°C']};
function panelKostka(k){
  let h='<div class="panel"><h2>KOSTKA · baliza CW</h2>';
  if(!k.cw.length)h+=
    '<div>No se reconoció la baliza CW en este \
audio.</div>';
  for(const m of k.cw){h+=`<div>${m.utc.slice(11,
    19)} UTC · elevación ${m.elev}° · ${m.
    wpm} ppm · ejemplo de lectura: <code>${esc(m.
    texto_literal
    )}</code></div><table class="tabla"><tbody>`;
    for(const [c,v] of Object.entries(m.campos)){
      const d=m.detalle[c],[l,n,u]=KCAMPOS[c];
      h+=`<tr><td>${l} · ${n}</td><td><b>${v} ${u}</b>\
</td\
><td>${d.lecturas}/${d.de} lecturas${d.literales?''
      :' · <b>dudoso</b>: solo al recuperar un punto \
débil'}${c==='uptime_min'&&m.u_inferida
      ?' · letra U inferida':''}</td></tr>`}
    h+='</tbody></table>';
      if(m.audio)h+=
      `<div class="fila-aud">Audio CW filtrado<audio \
controls src="${U(m.audio)}"></audio></div>`}
  h+='<div class="aviso">La lectura usa el formato \
conocido de la baliza y decide por mayoría. Compruébala \
de oído.</div></div>';
  h+=`<div class="panel"><h2>KOSTKA · telemetría 9600 \
baudios</h2><div>Fuente: ${esc(k.fuente_9k6)}${k.
    iq_semiancho_hz?` (ancho conservado ±${(k.
    iq_semiancho_hz/1000).toFixed(1)} kHz)`:''} · ${k.
    n_balizas} baliza(s) · ${k.
    n_digi} por digipeater</div>`;
  h+=k.avisos.map(a=>`<div class="aviso">${esc(a)}</div>`)
    .join('');
  for(const f of k.tramas){const t=f.telemetria;
    h+=`<div><b>${f.utc.slice(11,19)} UTC · ${esc(t?t.tipo
    :f.tipo)}</b> · ${esc(f.origen)} → ${esc(f.destino
    )} ${esc((f.via||[]).join(', '))}<br><code>${esc(f.
    info_texto)}</code></div>`;
    if(t&&t.campos.length)h+=
      `<table class="tabla"><tbody>${t.campos.map(c=>
      `<tr><td>${esc(c.etiqueta)}</td><td>${esc(c.valor
      )} ${esc(c.unidad)}</td></tr>`).join(''
      )}</tbody></table>`;if(t&&t.aviso)h+=
      `<div class="aviso">${esc(t.aviso)}</div>`}
  h+='</div>';
  if(k.debil)h+=panelDebil(k.debil);
  if(k.reporte)h+=
    `<div class="panel"><h2>Reporte para el equipo \
KOSTKA</h2><div class="aviso">${k.qsl_paquetes
    ?'✔ Hay paquetes AX.25 verificados: el borrador \
permite pedir la QSL de paquetes.':(k.debil&&k.debil.
    rafagas.length)
    ?'Hay lecturas de señal débil sin CRC verificado: \
el borrador lo dice y pide al equipo que las confirme.'
    :'Todavía no hay paquetes AX.25 ni digipeater: el \
borrador es solo de CW y no pide esa QSL.'} La app no \
envía nada.</div><div class="acciones"><button \
class="boton" id="abrirKostka">Abrir carpeta del \
reporte</button></div></div>`;
  return h}
```

### Sección: AO-73 y T.MicroSat

```javascript
/* ---------- AO-73 y T.MicroSat ---------- */
const enlace=(u,t)=>/^https?:\/\//i.test(u||'')
  ?`<a href="${esc(u
  )}" target="_blank" rel="noopener noreferrer">${esc(t
  ||u)}</a>`:esc(t||u);
const bajar=p=>`<a href="${U(p)}" download>${esc(p.split(
  '/').pop())}</a>`;
function panelAvisos(r){return (r.avisos_datos||[]).length
  ?`<div class="panel"><h2>Avisos de decodificación</h2>\
${r.avisos_datos.map(a=>`<div \
class="aviso">⚠ ${esc(a)}</div>`).join('')}</div>`:''}
function archivosDe(a){const l=Object.values(a||{});
  return l.length?`<div>Archivos: ${l.map(bajar).join(
  ' · ')}</div>`:''}
function panelFuncube(f){
  let h=`<div class="panel"><h2>AO-73 · telemetría \
FUNcube</h2><div><b>${f.
  n_tramas}</b> trama(s) de 256 bytes aceptadas por \
Reed-Solomon${f.n_grsat==null?'':` · ${f.
  n_grsat} también con gr-satellites directo`}</div>`;
  for(const m of f.mensajes||[])h+=`<div>Mensaje (${esc(m.
    trama)}): <code>${esc(m.texto)}</code></div>`;
  if((f.campos||[]).length)h+=
    `<table class="tabla"><tbody>${f.campos.map(c=>
    `<tr><td>${esc(c.nombre)}</td><td><b>${esc(c.valor
    )} ${esc(c.unidad)}</b></td></tr>`).join(''
    )}</tbody></table>`;
  const o=f.historia;if(o){
    h+=`<div>Historia de la órbita: ${o.
    registros} minutos seguidos${o.con_sombra
    &&o.coinciden!=null
    ?` · la sombra coincide con la calculada en ${o.
    coinciden} de ${o.
    registros} minutos (alineando la hora, así que las \
horas son estimadas)`:''}</div>`;
    if(f.archivos.historia_png)h+=`<img src="${U(f.
      archivos.historia_png
      )}" style="width:100%;border-radius:6px">`}
  return h+archivosDe(f.archivos)+'</div>'}
function panelTms(t){let h=`<div class="panel"><h2>${esc(t
  .nombre||'T.MicroSat-1'
  )} · tramas AX.25 9600</h2><div><b>${t.
  n_tramas}</b> trama(s) distintas con CRC correcto · ${t.
  n_normal} con decodificador normal · ${t.
  n_coherente} solo con el coherente</div>`;
  for(const g of t.gps||[])h+=`<div>Bloque GPS ${esc(g.utc
    .slice(11,19))} UTC: difiere <b>${g.
    diferencia_km} km</b> de la órbita calculada · \
rapidez ${g.rapidez_m_s} m/s</div>`;
  if(t.tramas.length){
    h+=`<table class="tabla"><thead><tr><th>Hora \
local</th><th>Origen → destino</th><th>Bytes</th><th>Méto\
do</th></tr></thead><tbody>${t.tramas.map(x=>
    `<tr><td>${esc(x.local)}</td><td>${esc(x.origen
    )} → ${esc(x.destino)}</td><td>${x.
    bytes}</td><td>${esc(x.metodo)}${x.debil
    ?' · <b>pocas coincidencias</b>':''}</td></tr>`).join(
    '')}</tbody></table>`;
    h+='<div class="aviso">⚠ Los archivos CSV y KISS \
llevan los bytes del GPS del satélite (dónde iba al \
recibirlo). Compártelos solo con el operador, no en \
redes.</div>'}
  return h+archivosDe(t.archivos)+'</div>'}
```

### Sección: informe y correo al equipo del satelite

```javascript
/* ----------
   informe y correo al equipo del satelite
   ---------- */

function panelContacto(){
  return `<div class="panel"><h2>Informe PDF y correo \
al equipo del satélite</h2>
  <div \
id="contactos">Buscando contactos…</div>
  <div \
class="rejilla"><label class="ancho">Destinatario \
(revísalo antes de enviar)<input id="mPara" \
type="email" placeholder="correo del equipo"></label>
  \
<label>Idioma<select id="mIdioma"><option \
value="en">Inglés (recomendado)</option><option \
value="es">Español</option></select></label>
  <label \
class="chk"><input type="checkbox" id="mElev"> Incluir \
la elevación exacta (ayuda a ubicar tu estación; mejor \
no)</label>
  <label class="chk"><input type="checkbox" \
id="mDatos" checked> Adjuntar datos decodificados \
(CSV/KISS), si los hay</label></div>
  <div \
class="acciones"><button class="boton" id="mPdf">Crear \
informe PDF</button><button class="boton" \
id="mCorreo">Redactar correo</button></div>
  <div \
id="mMsg" class="msg"></div><div \
id="mBorrador"></div></div>`}
function usarCorreo(c){$('#mPara').value=c;
  $('#mPara').scrollIntoView({block:'center'})}
function filaCorreo(c,extra){
  return `<div class="fila"><span><b>${esc(c.correo
  )}</b><br><small>${extra}</small></span><button \
data-usar="${esc(c.correo)}">usar</button></div>`}
function ponUsar(){$$('[data-usar]').forEach(b=>b.onclick=
  ()=>usarCorreo(b.dataset.usar))}
async function cargarContactos(r){const z=$('#contactos');
  if(!z)return;
  try{const c=await api(`/api/contactos?norad=${r.
    norad}&nombre=${encodeURIComponent(r.nombre)}`);
    if(actual!==r)return;
    let h=c.equipo?`<div><b>${esc(c.equipo)}</b></div>`
      :'';
    if(c.guardados.length)h+=
      '<div>Guardados por ti:</div><div class="lista">'+c.
      guardados.map(x=>filaCorreo(x,esc(x.uso||x.fuente)))
      .join('')+'</div>';
    if(c.correos.length)h+=
      `<div>Publicados (revisados el ${esc(c.revisado
      )}; pueden cambiar):</div><div class="lista">`+c.
      correos.map(x=>filaCorreo(x,`${esc(x.uso
      )} · ${enlace(x.fuente,'ver fuente')}`)).join('')+
      '</div>';
    if(c.canales.length)h+='<div>Otros canales:</div>'+c.
      canales.map(x=>`<div>• ${enlace(x.url,
      x.nombre)} — ${esc(x.nota)}</div>`).join('');
    if(c.consejo)h+=`<div class="aviso">${esc(c.consejo
      )}</div>`;
    h+=`<div class="chips">${c.enlaces.map(e=>
      `<span class="chip">${enlace(e.url,
      e.nombre)}</span>`).join(''
      )}</div>
      <div class="acciones"><button \
class="boton sec peq" id="mBuscar">Buscar correos en la \
web del operador</button></div><div \
id="mHallados"></div>
      <div class="agregar"><input \
id="mNuevo" type="email" placeholder="Correo que tú \
encontraste"><input id="mNuevoFuente" \
placeholder="Dónde lo viste (opcional)"><button \
class="boton peq" id="mGuardar">Guardar \
contacto</button></div>`;
    z.innerHTML=h;ponUsar();
    const inicial=c.guardados[0]||c.correos.find(x=>x.
      auto!==false);if(inicial&&!$('#mPara').value)$(
      '#mPara').value=inicial.correo;
    $('#mBuscar').onclick=async()=>{const o=$('#mHallados'
      );o.textContent='Revisando la web del operador…';
      try{const j=await api('/api/contactos/buscar',{
        norad:r.norad});
        o.innerHTML=(j.resultados.length
          ?'<div class="aviso">Direcciones escritas en \
esas páginas. Pueden ser de ventas, personales o \
antiguas: abre la página y comprueba que sirva para \
reportes antes de usarla.</div><div class="lista">'+j.
          resultados.map(x=>filaCorreo(x,`${esc(x.contexto
          )} · ${enlace(x.pagina,'ver página')}`)).join(''
          )+'</div>':
          '<div>No encontré direcciones escritas en la \
web. Prueba los enlaces de búsqueda.</div>')
          +`<div><small>Páginas revisadas: ${j.paginas.
            length}${j.errores.length?' · fallos: '+esc(j.
            errores.slice(0,3).join(' | '))
            :''}</small></div>`;ponUsar()}
      catch(e){o.textContent='✖ '+e.message}};
    $('#mGuardar').onclick=async()=>{try{
      await api('/api/contactos/guardar',{norad:r.norad,
      correo:$('#mNuevo').value,fuente:$('#mNuevoFuente').
      value});$('#mPara').value=$('#mNuevo').value.trim();
      cargarContactos(r)}catch(e){$('#mMsg').textContent=
      '✖ '+e.message}};
  }catch(e){z.textContent=
    '✖ No pude cargar los contactos: '+e.message}}
const opciones=()=>({id:actual.id,idioma:$('#mIdioma').
  value,elevacion:$('#mElev').checked});
async function crearInforme(){const m=$('#mMsg');
  m.textContent='Creando el informe…';
  try{const j=await api('/api/informe',opciones()),f=j.pdf
    ||j.html;
    m.innerHTML=`${j.pdf?'✔ Informe PDF listo'
      :'⚠ No pude crear el PDF con Edge: abre el HTML y \
usa Imprimir → Guardar como PDF'}: <a href="${U(f
      )}" target="_blank">ver</a> · <button \
class="boton peq" id="mAbrirInf">Abrir carpeta</button>`;
    $('#mAbrirInf').onclick=()=>api('/api/abrir',{
      ruta:j.carpeta})}
  catch(e){m.textContent='✖ '+e.message}}
async function redactarCorreo(){const m=$('#mMsg'),
  o=$('#mBorrador');
  m.textContent='Redactando el correo y creando el PDF…';
  o.innerHTML='';
  try{const j=await api('/api/correo',{...opciones(),para
    :$('#mPara').value,adjuntar_datos:$('#mDatos').checked
    });m.textContent=
    '✔ Borrador listo. La app NO envía nada: revísalo y \
envíalo tú.';
    let h='';
    if(j.sin_datos)h+=
      '<div class="aviso">⚠ En esta captura no se \
decodificó nada. No conviene enviar el reporte como si \
hubiera recepción.</div>';
    if(!j.pdf_ok)h+=
      '<div class="aviso">⚠ No se pudo crear el PDF; se \
adjunta el informe en HTML.</div>';
    if(!j.para)h+=
      '<div class="aviso">Falta el destinatario. Si no \
hay correo publicado, copia el texto en el foro o \
formulario del equipo.</div>';
    h+=`<label>Asunto<input id="mAsunto" value="${esc(j.
      asunto)}"></label><label>Texto (puedes corregirlo \
antes de copiarlo o abrirlo)<textarea id="mCuerpo" rows="\
18"></textarea></label>
      <div>Adjuntos: ${esc(j.adjuntos.join(', '))}</div>
      ${j.revision_es?'<details\
><summary>Ver en español lo que dice (no se \
envía)</summary><pre id="mRevision" \
style="white-space:pre-wrap"></pre></details>'
      :''}
      <div class="acciones"><button \
class="boton" id="mEml">Abrir borrador con adjuntos \
(.eml)</button><button class="boton sec" \
id="mMailto">Abrir en mi correo (sin \
adjuntos)</button><button class="boton sec" \
id="mCopiar">Copiar texto</button><button class="boton \
sec" id="mCarpeta">Abrir carpeta de \
adjuntos</button></div>
      <div><small>El .eml \
guarda el texto original: si lo corriges aquí, usa \
Copiar o corrígelo en tu programa de correo. Si usas \
Gmail en el navegador: copia el texto y adjunta los \
archivos de la carpeta.</small></div>`;
    o.innerHTML=h;$('#mCuerpo').value=j.cuerpo;
      if(j.revision_es)$('#mRevision').textContent=j.
      revision_es;
    $('#mEml').onclick=()=>api('/api/abrir',{
      ruta:j.carpeta+'/borrador.eml'});$('#mCarpeta').
      onclick=()=>api('/api/abrir',{ruta:j.carpeta});
    $('#mMailto').onclick=()=>{let t=$('#mCuerpo').value;
      if(t.length>1500)t=t.slice(0,
      1400)+'\n[... pega aquí el texto completo ...]';
      location.href=`mailto:${encodeURIComponent($(
      '#mPara').value).replace(/%40/g,
      '@')}?subject=${encodeURIComponent($('#mAsunto').
      value)}&body=${encodeURIComponent(t)}`};
    $('#mCopiar').onclick=async()=>{try{await navigator.
      clipboard.writeText($('#mCuerpo').value);
      m.textContent='✔ Texto copiado'}catch(e){
      $('#mCuerpo').select();
      m.textContent='Selecciona y copia con Ctrl+C'}}}
  catch(e){m.textContent='✖ '+e.message}}
```

### Sección: resultado

```javascript
/* ---------- resultado ---------- */
const U=p=>'/datos/'+p;
function mostrar(r){actual=r;$('#tabRes').hidden=false;
  ver('resultado');const ok=new RegExp(
  'SSTV RECIBIDA|TRAMA|'+
      'TELEMETRÍA DECODIFICADA|'+
      'CW DECODIFICADA').test(r.veredicto);
  let h=`<div class="panel"><div class="veredicto ${ok
    ?'ok':'no'}">${esc(r.veredicto)}</div>
  <div>${esc(r.
    nombre)} · NORAD ${r.norad} · ${esc(r.inicio_local.
    replace('T',' ').slice(0,19))} local · ${r.freq_mhz.
    toFixed(4)} MHz</div>
  <div class="nixie"><div class="disco"><b>${r.elev_max}°\
</b><sm\
all>elevación máx</small></div><div class="disco"><b>\
${Math.round(r.niveles.duracion_s)}s</b><small>duración</\
small></div>
  <div class="disco"><b>${r.sstv.length}</b><sma\
ll>imágenes SSTV</small></div><div class="disco"><b>${r.
    cortes_memoria.
    length}</b><small>cambios de memoria</small></div>\
</div>
  ${r.visible?'':'<div \
class="aviso">El satélite estaba BAJO EL HORIZONTE en \
esta grabación: no pudo recibirse. Revisa el satélite y \
la hora.</div>'}
  <div class="fila-aud">Audio \
original<audio controls src="${U(r.audio
    )}"></audio></div>
  <div class="fila-aud">Audio \
mejorado (filtrado y normalizado)<audio controls src="${U(
    r.archivos.mejorado_completo)}"></audio></div></div>`;
  h+=panelAvisos(r);
  if(r.funcube)h+=panelFuncube(r.funcube);
  if(r.tmicrosat)h+=panelTms(r.tmicrosat);
  if(r.kostka)h+=panelKostka(r.kostka);
  h+=panelContacto();
  r.sstv.forEach(s=>{
    h+=`<div class="panel"><h2>Imagen SSTV #${s.n} · ${s.
    clase} · ${s.lineas_ok}/240 líneas</h2>
  <div>${s.
    utc_ini.slice(11,19)}–${s.utc_fin.slice(11,
    19)} UTC · elevación ${s.elev_ini}°→${s.
    elev_fin}° · ${s.dist_fin_km}–${s.
    dist_ini_km} km</div>
  <div class="galeria"><figure><img \
src="${U(s.archivos.publicar)}"><figca\
ption>Mejorada (para publicar)</figcaption></figure><figu\
re><img src="${U(s.archivos.original_640
    )}"><figcaption>Original sin retoques${r.norad==25544
    ?' (la que se sube a ARISS)'
    :''}</figcaption></figure></div>
  <div \
class="fila-aud">Tramo SSTV filtrado<audio controls \
src="${U(s.audio_mejorado
    )}"></audio></div>
  <div class="acciones"><button \
class="boton" data-pub="sstv" data-n="${s.
    n}">Generar paquete Instagram${r.norad==25544
    ?' + ARISS':''}</button></div></div>`});
  (r.melodias||[]).forEach(m=>{
    h+=`<div class="panel"><h2>Melodía de baliza #${m.
    n} · ${m.n_notas} notas · elevación ${m.elev}°${(m.
    sensibilidad||"").startsWith("alta")?" · señal débil"
    :""}</h2>
  <div class="aviso">Secuencia de notas detectada entre \
${m.t0.toFixed(0)} y ${m.t1.toFixed(0)} s${m.origen==='iq\
'?' en el \
audio demodulado del IQ'
    :''}. El audio está filtrado y sin ruido de fondo \
(no se sintetizó nada).</div>
  <div class="galeria"><figure><img \
src="${U(m.archivos.espectrograma)}"><figca\
ption>Espectrograma: filtrada vs. \
limpia</figcaption></figure></div>
  <div \
class="fila-aud">Melodía limpia<audio controls src="${U(m.
    archivos.limpia_mp3
    )}"></audio></div><div class="fila-aud">Solo \
filtrada<audio controls src="${U(m.archivos.filtrada_wav
    )}"></audio></div>
  <div class="acciones"><button \
class="boton" data-pub="melodia" data-n="${m.
    n}">Generar paquete Instagram (video + \
texto)</button></div></div>`});
  {const nd=(r.sstv||[]).length+(r.melodias||[]).length+(r
    .cw_deriva||[]).length+((r.cw&&r.cw.analisis)?1:0);
   if(r.archivos&&r.archivos.ficha){
     h+=`<div class="panel"><h2>Ficha del \
satélite</h2><img src="${U(r.archivos.ficha
     )}" style="max-width:360px;width:100%;border-radius:\
8px"></div>`;}
   if(nd>=2){h+=
     `<div class="panel"><h2>Varios datos en este \
audio</h2><div class="aviso">Se hallaron ${nd} elementos \
(SSTV, melodías o CW). Puedes publicarlos en <b>un solo \
video</b> para Instagram, con la imagen informativa del \
satélite (con su foto) y el texto.</div><div \
class="acciones"><button class="boton" data-pub="pase" \
data-n="1">Generar video único + ficha del \
satélite</button></div></div>`;}
   else if(nd===1){
     h+=`<div class="panel"><div \
class="acciones"><button class="boton peq" \
data-pub="pase" data-n="1">Generar video + ficha del \
satélite (todo el pase)</button></div></div>`;}}
  for(const g of (r.cw_deriva||[])){
    h+=`<div class="panel"><h2>Baliza CW con deriva #${g.
    n}</h2><div class="aviso">${g.t0.toFixed(0)}–${g.t1.
    toFixed(0)} s · elevación ${g.
    elev}° · el tono se desplaza de ${g.f_ini} a ${g.
    f_fin} Hz (la sintonía no seguía el Doppler) · ~${g.
    wpm} ppm · lectura automática: <b>${esc(g.texto
    ||'—')}</b>. Es tentativa: verifícala de oído con \
el audio a tono fijo.</div><div class="fila-aud">Audio \
a tono fijo<audio controls src="${U(g.archivos.
    tono_fijo_mp3
    )}"></audio></div><div class="acciones"><button \
class="boton" data-pub="cw_deriva" data-n="${g.
    n}">Generar paquete Instagram (video + \
texto)</button></div></div>`;}
  const cwA=r.cw.analisis;
    h+=`<div class="panel"><h2>Baliza CW (morse)</h2>`;
  if(cwA)h+=`<div class="aviso">Tono ${cwA.freq.toFixed(0
    )} Hz · ${cwA.marcas} marcas · ~${cwA.
    wpm} ppm · lectura: <b>${cwA.confianza>=0.5?esc(cwA.
    texto||'—'):'no concluyente'}</b> (confianza ${cwA.
    confianza}). ${cwA.confianza>=0.5
    ?'Es una lectura automática: verifícala de oído.'
    :'La señal es demasiado débil o fragmentada para \
leer letras; usa el audio limpio y tu oído.'}</div>
   \
<div class="fila-aud">Audio CW limpio<audio controls \
src="${U(r.archivos.cw_limpio
    )}"></audio></div><div class="acciones"><button \
class="boton" data-pub="cw">Generar paquete Instagram + \
correo al operador</button></div>`;
  else if(r.cw.candidatos.length)h+=
    `<div>Tonos intermitentes detectados (pueden ser \
del equipo, revísalos en el espectrograma):</div><div \
class="chips">${r.cw.candidatos.map(c=>
    `<button class="chip" data-cw="${c.freq}">${c.freq.
    toFixed(0)} Hz · ${c.marcas} marcas</button>`).join(''
    )}</div>`;
  else h+='<div>No se detectaron tonos \
intermitentes.</div>';
  h+=`<div class="agregar"><input id="cwManual" \
type="number" placeholder="Frecuencia del tono en Hz \
(la ves en el espectrograma)"><button class="boton peq" \
id="btnCw">Analizar CW</button></div></div>`;
  h+=`<div class="panel"><h2>Espectrograma y \
órbita</h2><img src="${U(r.archivos.espectrograma
    )}" style="width:100%;border-radius:6px"></div>`;
  if(r.fm){const vs=(r.fm.ventana_sintonia||[]).map(v=>
    `<div>El satélite estuvo dentro de ±5 kHz de tu \
sintonía solo entre <b>${v[0].toFixed(0)} y ${v[1].
    toFixed(0)} s</b> (elevación hasta ${v[2
    ]}°). Fuera de ese tramo el filtro del radio no lo \
captaba si no resintonizabas a mano.</div>`).join('')
    ||'<div>El satélite no llegó a estar dentro de ±5 \
kHz de tu sintonía (si seguiste el Doppler a mano, \
ignora esto).</div>';
    const ep=(r.fm.episodios||[]).map(e=>
      `<div>Portadora FM presente ${e.t0.toFixed(0)}–${e.
      t1.toFixed(0)} s (ruido −${e.caida_db} dB)${e.
      tono_hz?` · tono fijo ${e.tono_hz} Hz`
      :''}${e.armonicos?` con ${e.armonicos} armónico(s)`
      :''}. Es una señal en el audio, no necesariamente \
del satélite.</div>`).join('');
    h+=`<div class="panel"><h2>Tu sintonía frente al \
Doppler</h2>${vs}${ep}</div>`;}
  h+=`<div class="panel"><h2>Otros satélites cerca de \
la sintonía</h2>${r.vecinos.map(v=>`<div>${esc(v.nombre
    )} (${v.norad}) ${v.mhz} MHz ${esc(v.modo
    ||'')} · máx ${v.elev_max}° · desfase ${v.
    desfase_khz} kHz</div>`).join('')||'Ninguno'}</div>`;
  h+=`<div class="panel"><h2>Notas</h2><textarea \
id="notas" rows="8" disabled placeholder="Cargando tus \
notas…"></textarea><div class="acciones"><button \
class="boton sec peq" id="gNotas" disabled>Guardar \
notas</button><label style="flex:1">Correo del operador \
del satélite (para el reporte)<input id="correoOp" \
placeholder="opcional"></label></div><div id="msgPub" \
class="msg"></div></div>`;
  $('#resultado').innerHTML=h;
  $('#mPdf').onclick=crearInforme;$('#mCorreo').onclick=
    redactarCorreo;cargarContactos(r);
  $$('[data-pub]').forEach(b=>b.onclick=()=>publicar(b.
    dataset.pub,+b.dataset.n||1));
  const bk=$('#abrirKostka');if(bk)bk.onclick=()=>api(
    '/api/abrir',{ruta:r.kostka.reporte});
  $$('[data-cw]').forEach(b=>b.onclick=()=>reCw(b.dataset.
    cw));$('#btnCw').onclick=()=>reCw($('#cwManual').value
    );
  cargarNotas(r)}
async function cargarNotas(r){const t=$('#notas'),
  b=$('#gNotas'),m=$('#msgPub');
  try{const j=await api('/api/notas?id='+
    encodeURIComponent(r.id));if(actual!==r)return;
    t.value=j.texto;t.disabled=b.disabled=false;
    t.placeholder='Qué radio, memorias, qué oíste…'}
  catch(e){t.placeholder=
    'No pude cargar las notas. Para no borrarlas, \
guardar está desactivado.';m.textContent='✖ '+e.message;
    return}
  b.onclick=async()=>{try{const j=await api('/api/notas',{
    id:r.id,texto:t.value});m.textContent=j.copia
    ?'✔ Notas guardadas (la versión anterior quedó en \
notas_historial.md)':'✔ Notas guardadas'}catch(e){
    m.textContent='✖ '+e.message}}}
async function publicar(tipo,n){$('#msgPub').textContent=
  'Generando paquete (tarjeta, video, textos)…';
  try{const j=await api('/api/publicar',{id:actual.id,
    tipo,n,correo_op:$('#correoOp').value});
    $('#msgPub').innerHTML=
      `✔ Paquete listo en <code>datos/${esc(j.carpeta
      )}</code> <button class="boton peq" \
id="abrirP">Abrir carpeta</button>`;$('#abrirP').onclick=(
      )=>api('/api/abrir',{ruta:j.carpeta})}
  catch(e){$('#msgPub').textContent='✖ '+e.message}}
async function reCw(f){if(!f)return;
  $('#msgPub').textContent='Analizando CW…';try{
  const j=await api('/api/reanalizar_cw',{id:actual.id,
  cw_freq:f});
  const t=setInterval(async()=>{const s=await api(
    '/api/trabajo/'+j.trabajo);if(s.estado==='listo'){
    clearInterval(t);mostrar(s.resultado)}else if(s.
    estado==='error'){clearInterval(t);
    $('#msgPub').textContent='✖ '+s.error}},1200)}catch(e
    ){$('#msgPub').textContent='✖ '+e.message}}
cargarPerfil().catch(e=>$('main').insertAdjacentHTML(
  'afterbegin',
  `<div class="panel"><div class="aviso">⚠ ${esc(e.message
  )}</div></div>`));
```

## radiopases/informe.py

Informe de recepción en HTML y PDF.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Informe de recepcion de un pase en PDF (ingles para
enviar al equipo, o espanol para revisarlo).

El PDF se genera con Microsoft Edge en modo oculto
(viene con Windows). Si no esta, queda el HTML para
imprimirlo. Privacidad: locator de 4 caracteres y,
salvo que se pida, sin elevacion ni graficas de
elevacion."""
import base64, datetime as dt, html, os, shutil, \
    subprocess, tempfile
from pathlib import Path
from . import config as C

E = html.escape
```

### calidad

Describe el pase sin dar la elevación.

```python
def calidad(r, idioma):
    """descripcion gruesa del pase que no sirve para
    ubicar la estacion"""
    alto = r.get("elev_max", 0)
    if idioma == "en":
        return ("high pass" if alto >= 45
            else "medium-elevation pass" if alto >= 20
            else "low pass")
    return ("pase alto" if alto >= 45
        else "pase de altura media" if alto >= 20
        else "pase bajo")
```

### hallazgos

Lista lo obtenido y si está verificado.

```python
def hallazgos(r, idioma="en"):
    """[(titulo, [frases], verificado)] de lo que de
    verdad se obtuvo; lo usan el PDF y el correo"""
    en = idioma == "en"; out = []
    fc = r.get("funcube") or {}
    if fc.get("n_tramas"):
        n, g = fc["n_tramas"], fc.get("n_grsat")
        l = [(f"{n} distinct 256-byte frames accepted "
              f"by Reed-Solomon decoding." if en
              else f"{n} tramas distintas de 256 bytes "
              f"aceptadas por Reed-Solomon.")]
        if g is not None:
            l.append((f"{g} of them were also produced "
                  f"by a plain gr-satellites run; the "
                  f"rest come from our own demodulator "
                  f"feeding the gr-satellites FEC "
                  f"decoder." if en else f"{g} salieron "
                  f"también con gr-satellites directo; "
                  f"el resto, con el demodulador "
                  f"propio y el corrector de errores "
                  f"de gr-satellites."))
        l += [(f'Fitter message ({m["trama"]}): '
              f'"{m["texto"]}"' if en
              else
              f'Mensaje ({m["trama"]}): "{m["texto"]}"')
            for m in fc.get("mensajes", [])]
        h = fc.get("historia")
        if h:
            l.append((f"Whole Orbit data: "
                  f"{h['registros']} consecutive "
                  f"one-minute records." if en
                  else f"Historia de órbita: "
                  f"{h['registros']} registros "
                  f"seguidos de un minuto."))
            if h.get("con_sombra") and "coinciden" in h:
                l.append((f"Measured eclipse matches "
                      f"the TLE prediction in "
                      f"{h['coinciden']} of "
                      f"{h['registros']} minutes (time "
                      f"alignment fitted by us)." if en
                      else f"La sombra medida coincide "
                      f"con la calculada en "
                      f"{h['coinciden']} de "
                      f"{h['registros']} minutos "
                      f"(alineando la hora)."))
        out.append(("AO-73 / FUNcube-1 telemetry" if en
              else "Telemetría AO-73 / FUNcube-1", l,
              True))
    tm = r.get("tmicrosat") or {}
    if tm.get("n_tramas"):
        o = sorted({f"{t['origen']} > {t['destino']}"
              for t in tm["tramas"]})
        l = ([(f"{tm['n_tramas']} distinct AX.25 frames "
                f"with valid CRC ({', '.join(o)}), "
                f"GFSK 9600 G3RUH." if en
                else f"{tm['n_tramas']} tramas AX.25 "
                f"distintas con CRC correcto "
                f"({', '.join(o)}), GFSK 9600 G3RUH."),
              (f"{tm['n_normal']} with a standard "
                f"decoder and {tm['n_coherente']} only "
                f"with a coherent demodulator that "
                f"uses the known 16-byte header for "
                f"synchronisation. No symbols were "
                f"corrected; the CRC is checked at the "
                f"end." if en else f"{tm['n_normal']} con"
                f" el decodificador normal y "
                f"{tm['n_coherente']} solo con el "
                f"demodulador coherente, que usa la "
                f"cabecera conocida para sincronizar. "
                f"No se corrigieron símbolos; el CRC "
                f"se mira al final.")])
        debiles = sum(t.get("debil",
              False) for t in tm["tramas"])
        if debiles:
            l.append((f"{debiles} frame(s) were "
                  f"obtained by fewer than 5 "
                  f"processing variants: treat them "
                  f"with more caution (many variants "
                  f"are tried, so a chance 16-bit CRC "
                  f"match is possible)." if en
                  else f"{debiles} trama(s) salieron en "
                  f"menos de 5 variantes: tómalas con "
                  f"más cautela (se prueban muchas "
                  f"variantes y un acierto casual del "
                  f"CRC es posible)."))
        for k, g in enumerate(tm.get("gps", []), 1):
            l.append((f"GNSS block #{k} "
                  f"({g['utc'][11:19]} UTC), field "
                  f"layout interpreted by us: differs "
                  f"{g['diferencia_km']} km from the "
                  f"TLE prediction." if en
                  else f"Bloque GPS #{k} "
                  f"({g['utc'][11:19]} UTC), campos "
                  f"interpretados por la app: difiere "
                  f"{g['diferencia_km']} km de la "
                  f"órbita calculada."))
        out.append((f"{tm.get('nombre', 'T.MicroSat-1')}"
              f" frames" if en else f"Tramas de "
              f"{tm.get('nombre', 'T.MicroSat-1')}", l,
              True))
    k = r.get("kostka") or {}
    if k.get("tramas"):
        out.append(("KOSTKA AX.25 packets (CRC valid)"
              if en
              else "Paquetes AX.25 de KOSTKA (con CRC)",
              [f"{f['utc'][11:19]} UTC · {f['origen']} "
                f"> {f['destino']}: {f['info_texto']}"
                for f in k["tramas"]], True))
    if k.get("cw"):
        l = []
        for m in k["cw"]:
            campos = ", ".join(f"{c}={v}" for c,
                v in m.get("campos", {}).items())
            l.append(f"{m['utc'][11:19]} UTC, CW "
                f"~{m['wpm']} wpm: "
                f"{campos or m.get('texto_literal', '')}")
        l.append("Automatic CW reading (majority vote); "
            "please verify." if en else "Lectura CW "
            "automática (por mayoría); conviene "
            "verificarla.")
        out.append(("KOSTKA CW beacon" if en
              else "Baliza CW de KOSTKA", l, False))
    d = k.get("debil") or {}
    if d.get("rafagas"):
        l = [f"{x['utc'][11:19]} UTC: {x['texto']}"
            for x in d["rafagas"]]
        l.append("Weak-signal sequence decoding WITHOUT "
            "an independently verified CRC. Not a "
            "valid packet; please compare with your "
            "data." if en else "Lectura de señal débil "
            "SIN CRC verificado por separado. No es un "
            "paquete válido; falta confirmarla.")
        out.append(("KOSTKA 9600 weak-signal reading "
              "(unverified)" if en else "KOSTKA 9600, "
              "lectura débil (sin verificar)", l, False))
    if r.get("sstv"):
        out.append(("SSTV images (Robot 36)" if en
              else "Imágenes SSTV (Robot 36)",
              [(f"{s['utc_ini'][11:19]} UTC: "
                  f"{s['lineas_ok']}/"
                  f"{s['lineas_total']} clear lines" if en
                  else f"{s['utc_ini'][11:19]} UTC: "
                  f"{s['lineas_ok']}/"
                  f"{s['lineas_total']} líneas claras")
                for s in r["sstv"]], True))
    if r.get("melodias"):
        out.append(("Beacon melody" if en
              else "Melodía de baliza", [(f"{m['utc_ini'][
                  11:19]}"
                  f" UTC: {m['n_notas']} note segments "
                  f"detected in the "
                  f"{'audio demodulated from the I/Q'
                      if m.get('origen') == 'iq'
                        else 'audio'}"
                  if en else f"{m['utc_ini'][11:19]} UTC:"
                  f" {m['n_notas']} tramos de nota "
                  f"detectados en el "
                  f"{'audio demodulado del IQ'
                      if m.get('origen') == 'iq'
                        else 'audio'}"
                ) for m in r["melodias"]], False))
    if r.get("cw_deriva"):
        out.append(("CW beacon (drifting tone)" if en
              else "Baliza CW (tono con deriva)",
              [f"{g['utc_ini'][11:19]} UTC: ~{g['wpm']} "
                f"wpm, '{g['texto']}' "
                f"({'tentative' if en else 'tentativa'}"
                f")" for g in r["cw_deriva"]], False))
    return out
```

### \_img

Incrusta una imagen en el HTML.

```python
def _img(ruta, ancho="100%"):
    p = C.DATOS / ruta
    if not p.is_file():
        return ""
    return (f'<img style="max-width:{ancho}" '
        f'src="data:image/png;base64,'
        f'{base64.b64encode(p.read_bytes()).decode()}">')
```

### \_html

Construye el informe.

```python
def _html(r, perfil, idioma, elevacion):
    en = idioma == "en"; T = (lambda a, b: a if en else b)
    est = r["estacion"]
    utc = r["inicio_utc"][:19].replace("T", " ")
    filas = [(T("Satellite", "Satélite"),
          f"{r['nombre']} (NORAD {r['norad']})"),
        (T("Station", "Estación"), f"{perfil[
            'indicativo']}"
          f" · {C.grid_publico(perfil)}"
          + (f" · {perfil.get('ciudad')}"
            if perfil.get("ciudad") else "")),
        (T("Recording start (UTC)",
            "Inicio de la grabación (UTC)"), utc),
        (T("Duration", "Duración"),
          f"{r['niveles']['duracion_s']:.0f} s"),
        (T("Tuned frequency", "Frecuencia"),
          f"{r['freq_mhz']:.4f} MHz"),
        (T("Receiver", "Receptor"), est.get("radio", "")),
        (T("Antenna", "Antena"), est.get("antena", "")),
        (T("Pass", "Pase"),
          f"{r['elev_max']}° " + T("maximum elevation",
            "de elevación máxima") if elevacion
          else calidad(r, idioma))]
    tl = r.get("tle")
    if tl:
        d = tl["edad_dias"]
        filas.append((T("Orbital elements (TLE)",
                "Elementos orbitales (TLE)"),
              T("epoch ", "fecha ") + f"{tl[
                  'epoca_utc'][:16].replace('T', ' ')}"
              f" UTC, " + T(f"{abs(d)} days "
                f"{'before' if d >= 0 else 'after'} the"
                f" recording", f"{abs(d)} días "
                f"{'antes' if d >= 0 else 'después'} de"
                f" la grabación")))
    h = [f"<h1>"
        f"{T('Satellite reception report',
            'Informe de recepción de satélite')}"
        f"</h1><h2 class='s'>{E(r['nombre'])} · "
        f"{E(utc[:10])} · {E(perfil['indicativo'])}</h2"
        f">", "<table class='d'>"
        + "".join(f"<tr><th>{E(a)}</th><td>{E(str(b))}</"
          f"td></tr>" for a, b in filas) + "</table>"]
    hs = hallazgos(r, idioma)
    h.append(f"<h2>{T('Results', 'Resultados')}</h2>")
    if not hs:
        h.append(f"<p class='w'>"
            f"{T('No data was decoded from this '
                'recording.',
                    'No se decodificaron datos en esta '
                        'grabación.')}"
            f"</p>")
    for titulo, lineas, ok in hs:
        marca = ("" if ok else f" <span class='w'>· "
            f"{T('tentative / unverified',
                'tentativo / sin verificar')}"
            f"</span>")
        h.append(f"<h3>{E(titulo)}{marca}</h3><ul>"
            + "".join(f"<li>{E(x)}</li>" for x in lineas)
            + "</ul>")
    fc = r.get("funcube") or {}
    if fc.get("campos"):
        h.append(f"<h2>"
            f"{T('AO-73 real-time telemetry (range over '
                'decoded frames)',
                    'AO-73: telemetría (rango en las '
                        'tramas)')}"
            f"</h2><table>" + "".join(f"<tr><td>"
              f"{E(c['en'] if en else c['nombre'])}</td"
              f"><td>"
              f"{E(c['valor_en'] if en else c['valor'])}"
              f" {E(c['unidad'])}</td></tr>"
              for c in fc["campos"]) + "</table>")
        h.append(f"<p class='n'>"
            f"{T('Converted with the FUNcube '
                'definitions shipped with '
                'gr-satellites.',
                    'Convertida con las definiciones de '
                        'FUNcube incluidas en '
                        'gr-satellites.')}"
            f"</p>")
        fig = (fc.get("archivos")
            or {}).get("historia_png")
        if fig:
            h.append(f"<h3>"
                f"{T('Whole Orbit history (axis labels '
                    'in Spanish)',
                        'Historia de la órbita')}"
                f"</h3>" + _img(fig, "82%"))
    tm = r.get("tmicrosat") or {}
    if tm.get("tramas"):
        nom_tm = E(tm.get('nombre', 'T.MicroSat-1'))
        h.append(f"<h2>"
            f"{T(nom_tm + ' frame list',
                'Lista de tramas de ' + nom_tm)}"
            f"</h2><table class='m'><tr><th>UTC</th><th"
            f">{T('Bytes', 'Bytes')}</th><th>"
            f"{T('Method', 'Método')}</th><th>"
            f"{T('Start of information field (hex)',
                'Inicio del campo de información (hex)')}"
            f"</th></tr>" + "".join(f"<tr><td>"
              f"{E(t['utc'][11:21])}</td><td>"
              f"{t['bytes']}</td><td>"
              f"{E(t['metodo'] if not en
                  else {'normal': 'standard',
                      'coherente': 'coherent'}[t[
                        'metodo']])}"
              f"{' *' if t.get('debil') else ''}</td><t"
              f"d>{E(t['hex'][32:56])}</td></tr>"
              for t in tm["tramas"]) + "</table>")
    for s in r.get("sstv", []):
        h.append(_img(s["archivos"]["original_640"],
              "70%"))
    h.append(f"<h2>{T('Notes', 'Notas')}</h2><ul><li>"
        f"{T('Times come from the recording computer '
            'and may be off by a few seconds.',
                'Las horas son las del equipo que grabó '
                    'y pueden tener un error de '
                    'unos segundos.')}"
        f"</li>" f"<li>"
        f"{T('Only the 4-character grid locator is '
            'given on purpose.',
                'A propósito solo se indica el locator '
                    'de 4 caracteres.')}"
        f"</li>" f"<li>"
        f"{T('Processed with RadioPases, a program '
            'written with AI assistance. Raw data '
            'is available on request.',
                'Procesado con RadioPases, un programa '
                    'escrito con ayuda de una IA. '
                    'Los datos originales están '
                    'disponibles.')}"
        f"</li></ul>")
    firma = " · ".join(x for x in (perfil.get("nombre"),
          perfil.get("indicativo"), perfil.get("correo"))
        if x)
    h.append(f"<p>73,<br>{E(firma)}</p>")
    css = ("@page{size:A4;margin:16mm}body{font:10.5pt/1"
        ".4 'Segoe UI',Arial,sans-serif;color:#16161d;m"
        "argin:0}h1{font-size:19pt;margin:0}h2{font-siz"
        "e:13pt;border-bottom:2px solid "
        "#c9a227;padding-bottom:2px;margin:14px 0 6px}"
        "h2.s{border:0;color:#555;margin:2px 0 "
        "10px;font-weight:normal}h3{font-size:11.5pt;ma"
        "rgin:9px 0 3px}table{border-collapse:collapse;"
        "width:100%;margin:4px 0}td,th{border:1px "
        "solid #ccc;padding:3px 7px;text-align:left;ver"
        "tical-align:top}" "table.d th{width:32%;backgrou"
        "nd:#f3efe0}table.m{font-size:8.5pt}table.m "
        "td:last-child{font-family:Consolas,monospace}."
        "w{color:#a14a00;font-weight:600}.n{color:#666;"
        "font-size:9pt}img{display:block;margin:6px "
        "auto}li{margin:2px 0}tr,img{page-break-inside:"
        "avoid}")
    return (f"<!doctype html><html "
        f"lang='{idioma}'><head><meta "
        f"charset='utf-8'><title>{E(r['nombre'])}</titl"
        f"e><style>{css}</style></head><body>"
        f"{''.join(h)}</body></html>")
```

### \_edge

Localiza Edge o Chrome.

```python
def _edge():
    for base in (os.environ.get("ProgramFiles(x86)"),
        os.environ.get("ProgramFiles"),
        os.environ.get("LOCALAPPDATA")):
        for sub in (
            r"Microsoft\Edge\Application\msedge.exe",
            r"Google\Chrome\Application\chrome.exe"):
            if base and (Path(base) / sub).is_file():
                return str(Path(base) / sub)
    return shutil.which("msedge") or shutil.which(
        "chromium") or shutil.which("google-chrome")
```

### a\_pdf

Imprime el HTML a PDF con el navegador oculto.

```python
def a_pdf(ruta_html, ruta_pdf):
    nav = _edge()
    if not nav:
        return False
    tmp = tempfile.mkdtemp(prefix="rp_pdf_")
    try:
        if ruta_pdf.exists():
            ruta_pdf.unlink()
        subprocess.run([nav, "--headless=new",
              "--disable-gpu", "--no-first-run",
              f"--user-data-dir={tmp}",
              "--no-pdf-header-footer",
              f"--print-to-pdf={ruta_pdf}",
              ruta_html.resolve().as_uri()],
            capture_output=True, timeout=120)
        return (ruta_pdf.is_file()
            and ruta_pdf.stat().st_size > 1000)
    except Exception:
        return False
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
```

### crear

Guarda HTML y PDF en la carpeta de la captura.

```python
def crear(r, idioma="en", elevacion=False, perfil=None):
    """Genera el informe en la carpeta de la captura.
    Devuelve {'carpeta', 'html', 'pdf' o None}."""
    perfil = perfil or C.cargar_perfil()
    idioma = "es" if idioma == "es" else "en"
    carpeta = C.CAPTURAS / r["id"] / "informe"
    carpeta.mkdir(parents=True, exist_ok=True)
    seguro = "".join(c if c.isalnum() or c in "-."
        else "-" for c in r["nombre"])
    base = (f"{perfil['indicativo']}_{seguro}_"
        f"{r['inicio_utc'][:10]}_"
        f"{'reception_report' if idioma == 'en'
            else 'informe'}"
      )
    h = carpeta / (base + ".html")
    p = carpeta / (base + ".pdf")
    h.write_text(_html(r, perfil, idioma, elevacion),
        encoding="utf-8")
    return {"carpeta": carpeta, "html": h,
        "pdf": p if a_pdf(h, p) else None}
```

## radiopases/correo.py

Redacta borradores de correo; no envía nada.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Redacta el correo para el equipo del satelite. SOLO
crea un borrador (.eml y .txt): la app no envia
nada."""
import mimetypes, shutil, zipfile
from email.message import EmailMessage
from email.policy import SMTP
from urllib.parse import quote
from . import config as C, informe
from .contactos import CORREO
```

### redactar

Genera asunto y cuerpo a partir de los hallazgos.

```python
def redactar(r, perfil, idioma="en", elevacion=False):
    en = idioma == "en"; hs = informe.hallazgos(r, idioma)
    fecha = r["inicio_utc"][:10]
    ind = perfil["indicativo"]
    grid = C.grid_publico(perfil)
    asunto = (f"{r['nombre']} reception report - "
        f"{fecha} - {ind} ({grid})" if en
        else f"Reporte de recepción {r['nombre']} - "
        f"{fecha} - {ind} ({grid})")
    L = [(f"Dear {r['nombre']} team," if en
          else f"Estimado equipo de {r['nombre']}:"), ""]
    L.append(f"My name is "
        f"{perfil.get('nombre') or '[YOUR NAME]'}, amat"
        f"eur radio station {ind}, locator {grid}. I "
        f"would like to share a reception of your "
        f"satellite." if en else f"Soy "
        f"{perfil.get('nombre') or '[TU NOMBRE]'}, esta"
        f"ción de radioaficionado {ind}, locator "
        f"{grid}. Quiero compartir una recepción de su "
        f"satélite.")
    L += ["", (f"Pass: {fecha}, recording started "
          f"{r['inicio_utc'][11:19]} UTC, "
          f"{r['niveles']['duracion_s']:.0f} s, "
          f"{r['freq_mhz']:.4f} MHz, " if en
          else f"Pase: {fecha}, grabación desde las "
          f"{r['inicio_utc'][11:19]} UTC, "
          f"{r['niveles']['duracion_s']:.0f} s, "
          f"{r['freq_mhz']:.4f} MHz, ")
        + (f"max elevation {r['elev_max']} deg." if en
          and elevacion
          else f"elevación máxima {r['elev_max']}°."
          if elevacion else informe.calidad(r,
            idioma) + "."), (f"Receiver: "
          f"{r['estacion'].get('radio', '')}. Antenna: "
          f"{r['estacion'].get('antena', '')}." if en
          else f"Receptor: "
          f"{r['estacion'].get('radio', '')}. Antena: "
          f"{r['estacion'].get('antena', '')}.")]
    if hs:
        L += ["", "What I obtained:" if en
            else "Lo que obtuve:"]
        for titulo, lineas, ok in hs:
            L.append(f"\n* {titulo}" + ("" if ok
                  else (" (tentative / unverified)" if en
                    else " (tentativo / sin verificar)")))
            muestra = lineas if len(
                lineas) <= 8 else lineas[:6] + (
                [f"... ({len(lineas) - 6} more in the "
                  f"attached report)"] if en
                else [f"... ({len(lineas) - 6} más en "
                  f"el informe adjunto)"])
            L += [f"  - {x}" for x in muestra]
    else:
        L += ["", "I could not decode any data from this "
            "recording." if en else "No logré decodificar"
            " datos en esta grabación."]
    L += ["", ("Most results come from processing the "
          "recording after the pass with software "
          "written with AI assistance. The attached "
          "report states what is verified and what is "
          "not." if en else "La mayoría de los "
          "resultados salen de procesar la grabación "
          "después del pase, con un programa escrito "
          "con ayuda de una IA. El informe adjunto "
          "indica qué está verificado y qué no."),
        ("I would be grateful if you could tell me "
          "whether the data is useful or correct. If "
          "it qualifies for a QSL card, I would be "
          "happy to receive one. I can send the raw "
          "recording if you wish." if en
          else "Les agradecería saber si los datos les "
          "sirven o son correctos. Si califica para "
          "una tarjeta QSL, me encantaría recibirla. "
          "Puedo enviar la grabación original si la "
          "desean."), "",
        "Best regards and 73," if en else "Saludos y 73,"]
    L += [x for x in (perfil.get("nombre"), ind,
          perfil.get("correo")) if x]
    return asunto, "\n".join(L) + "\n"
```

### \_datos\_adjuntos

Empaqueta CSV y KISS en un ZIP.

```python
def _datos_adjuntos(r, carpeta):
    rutas = []
    for clave in ("funcube", "tmicrosat"):
        for v in ((r.get(clave) or {}).get("archivos")
            or {}).values():
            p = C.DATOS / v
            if p.is_file() and p.suffix.lower() in (
                ".csv", ".kss"):
                rutas.append(p)
    rep = (r.get("kostka") or {}).get("reporte")
    if rep and (C.DATOS / rep).is_dir():
        rutas += [p for p
            in sorted((C.DATOS / rep).glob("*"))
            if p.suffix.lower() in (".csv", ".kss")]
    if not rutas:
        return None
    z = carpeta / f"data_{r['id']}.zip"
    with zipfile.ZipFile(z, "w",
        zipfile.ZIP_DEFLATED) as zf:
        for p in rutas:
            zf.write(p, p.name)
    return z
```

### crear

Crea informe, borrador .eml, texto y adjuntos; recrea la carpeta correo.

```python
def crear(r, para="", idioma="en", elevacion=False,
    adjuntar_datos=True, perfil=None):
    perfil = perfil or C.cargar_perfil()
    idioma = "es" if idioma == "es" else "en"
    para = (para or "").strip()
    if para and not CORREO.fullmatch(para):
        raise ValueError("El correo del destinatario no "
            "tiene un formato válido.")
    rep = informe.crear(r, idioma, elevacion, perfil)
    asunto, cuerpo = redactar(r, perfil, idioma,
        elevacion)
    _, revision = redactar(r, perfil, "es", elevacion)
    carpeta = C.CAPTURAS / r["id"] / "correo"
    if carpeta.exists():
        shutil.rmtree(carpeta)
    carpeta.mkdir(parents=True)
    adj = [rep["pdf"] or rep["html"]]
    if adjuntar_datos:
        z = _datos_adjuntos(r, carpeta)
        if z:
            adj.append(z)
    m = EmailMessage()
    if para:
        m["To"] = para
    # Outlook lo abre como borrador
    m["Subject"] = asunto
    m["X-Unsent"] = "1"
    m.set_content(cuerpo)
    for p in adj:
        tipo = mimetypes.guess_type(p.name)[
            0] or "application/octet-stream"
        m.add_attachment(p.read_bytes(),
            maintype=tipo.split("/")[0],
            subtype=tipo.split("/")[1], filename=p.name)
    eml = carpeta / "borrador.eml"
    eml.write_bytes(m.as_bytes(policy=SMTP))
    (carpeta / "correo.txt").write_text(f"Para: "
        f"{para or '[ESCRIBE EL DESTINATARIO]'}\nAsunto"
        f": {asunto}\nAdjuntar: "
        f"{', '.join(p.name for p in adj)}\n\n{cuerpo}",
        encoding="utf-8")
    if idioma == "en":
        (carpeta / "para_que_revises_en_espanol.txt"
          ).write_text("Traducción para que revises (NO "
            "se envía):\n\n" + revision, encoding="utf-8")
    for p in adj:
        if p.parent != carpeta:
            shutil.copy2(p, carpeta / p.name)
    corto = (cuerpo if len(cuerpo) < 1500
        else cuerpo[:1400] + "\n[... copy the full text "
        "from correo.txt ...]\n")
    return {"carpeta": carpeta, "para": para,
        "asunto": asunto, "cuerpo": cuerpo,
        "revision_es": revision if idioma == "en" else "",
        "adjuntos": [p.name for p in adj],
        "mailto": f"mailto:{quote(para, safe='@')}?subjec"
        f"t={quote(asunto)}&body={quote(corto)}",
        "sin_datos": not informe.hallazgos(r, idioma),
        "pdf_ok": bool(rep["pdf"])}
```

## radiopases/contactos.py

Directorio de equipos, contactos guardados y buscador en la web del operador.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Contactos de los equipos que operan los satelites:
directorio con fuente, contactos que guarda el
usuario y un buscador en la web publica del
operador. La app NUNCA inventa direcciones ni envia
nada. Las busquedas no llevan datos del usuario."""
import datetime as dt, html, http.client, ipaddress, \
    json, re, socket, urllib.error, urllib.request
from urllib.parse import quote_plus, urljoin, urlparse
from . import config as C, sat

REVISADO = "2026-11-28"
_TRON = "tron_satellite@tronfuture.com"
_TRON_FUENTE = ("https://community.libre.space/t/seeking"
    "-uhf-beacon-observations-for-newly-launched-t-micr"
    "osat-1-98515/14070")

DIRECTORIO = [{"norads": [69935, 98395],
      "equipo":
      "KOSTKA · YSpace, Universidad Tecnológica de Brno",
      "correos": [{"correo": "YSpace@vut.cz",
          "uso": "Consultas generales del proyecto. La "
          "web no indica un correo exclusivo para "
          "reportes.",
          "fuente": "https://cubesat.cz/contacts"}],
      "canales": [{"nombre": "Web del proyecto",
          "url": "https://cubesat.cz/tech-info",
          "nota": "Información para recibir KOSTKA."}],
      "consejo": "Si alguien del equipo ya te escribió, "
      "responde a ese correo (puedes guardarlo aquí "
      "abajo como contacto tuyo)."},
    {"norads": [66766, 98515],
      "equipo": "T.MicroSat-1 (TRON 1) · Tron Future",
      "correos": [{"correo": _TRON, "uso": "Contacto del "
          "operador; firmó la publicación que pedía "
          "ayuda para recibir sus balizas (29-11-2025).",
          "fuente": _TRON_FUENTE}],
      "canales": [{"nombre":
          "Hilo de Tron Future en Libre Space",
          "url": _TRON_FUENTE, "nota": "Foro público: no "
          "publiques allí datos que delaten tu "
          "ubicación."}], "consejo": ""},
    {"norads": [68433, 98379, 101134, 101135],
      "equipo": "Familia T.MicroSat · Tron Future",
      "correos": [{"correo": _TRON, "uso": "Publicado "
          "para T.MicroSat-1; es el mismo operador, no "
          "verificado para este satélite en particular.",
          "fuente": _TRON_FUENTE}],
      "canales": [{"nombre": "Web del operador",
          "url": "https://www.tronfuture.com/contact/",
          "nota": "Formulario corporativo."}],
      "consejo": ""}, {"norads": [39444],
      "equipo": "AO-73 / FUNcube-1 · AMSAT-UK y AMSAT-NL",
      "revisado": "2026-11-29",
      "correos": [{"correo": "operations@funcube.org.uk",
          "auto": False, "fuente": "https://funcube.org.u"
          "k/2019/11/21/happy-birthday-funcube-1/",
          "uso": "Publicado por el equipo FUNcube "
          "(21-11-2019) para que los colegios pidieran "
          "mensajes en el satélite. NO está anunciado "
          "como buzón de reportes de recepción y no sé "
          "si todavía lo revisan."}],
      "canales": [{"nombre": "FUNcube Data Warehouse",
          "url": "http://warehouse.funcube.org.uk",
          "nota": "Aquí se recoge la telemetría (con "
          "FUNcube Dashboard). Es el canal principal."},
        {"nombre": "Foro FUNcube",
          "url": "http://forum.funcube.org.uk",
          "nota": "La página de contacto remite aquí "
          "para ayuda con la recepción."},
        {"nombre": "Página de contacto",
          "url": "https://funcube.org.uk/contact/",
          "nota": "Solo publica una dirección postal."}],
      "consejo": "La telemetría va por el Data "
      "Warehouse. Si escribes a la dirección de "
      "arriba, pide que te indiquen el lugar correcto; "
      "si no responden, usa el foro (sin publicar tu "
      "audio ni la IQ)."},
    {"norads": [68795],
      "equipo":
      "OrigamiSat-2 · Institute of Science Tokyo",
      "correos": [],
      "canales": [{"nombre": "Web del proyecto",
          "url": "http://www.origami.titech.ac.jp/archive"
          "s/1958", "nota": "No pude abrirla al revisar "
          "(problema de certificado)."}],
      "consejo": "No encontré un correo publicado."},
    {"norads": [25544], "equipo": "ISS · ARISS",
      "correos": [],
      "canales": [{"nombre": "Formulario ARISS SSTV",
          "url":
          "https://ariss-usa.org/ARISS_SSTV/submit.php",
          "nota": "ARISS recibe las imágenes SSTV por "
          "formulario, no por correo."}], "consejo": ""},]
CORREO = re.compile(r"[A-Za-z0-9][A-Za-z0-9._%+-]{0,63}@"
    r"(?:[A-Za-z0-9-]{1,63}\.)+[A-Za-z]{2,24}")
BASURA = re.compile(r"(@example\.|@sentry|wixpress|\.(pn"
    r"g|jpe?g|gif|svg|webp|css|js)$|^(noreply|no-reply)"
    r"@)", re.I)
PISTAS = re.compile(r"contact|kontakt|about|ham|amateur|"
    r"radio|receive|reception|report|beacon|team", re.I)
MAX_PAGINA = 2 * 1024 * 1024
MAX_PAGINAS = 7
```

### \_ruta\_guardados

Ruta del archivo de contactos guardados.

```python
def _ruta_guardados():
    return C.DATOS / "contactos_guardados.json"
```

### guardados

Lee los contactos guardados.

```python
def guardados():
    try:
        return json.loads(_ruta_guardados().read_text(
              encoding="utf-8"))
    except Exception:
        return {}
```

### guardar

Valida y guarda un contacto para un satélite.

```python
def guardar(norad, correo, uso="", fuente=""):
    correo = (correo or "").strip()
    if not CORREO.fullmatch(correo):
        raise ValueError(
            "Ese correo no tiene un formato válido.")
    g = guardados()
    lista = [c for c in g.get(str(int(norad)),
          []) if c["correo"].lower() != correo.lower()]
    lista.append({"correo": correo,
          "uso": (uso or "")[:200],
          "fuente": (fuente or "guardado por ti")[:300],
          "fecha": dt.date.today().isoformat()})
    g[str(int(norad))] = lista
    _ruta_guardados().write_text(json.dumps(g, indent=2,
          ensure_ascii=False), encoding="utf-8")
    return lista
```

### \_ficha\_satnogs

Datos del satélite en SatNOGS, o vacío.

```python
def _ficha_satnogs(norad):
    try:
        s, _, _ = sat.buscar_satelite(int(norad))
        return s
    except Exception:
        return {}
```

### info

Reúne directorio, guardados y enlaces de búsqueda.

```python
def info(norad, nombre=""):
    norad = int(norad)
    e = next((d for d in DIRECTORIO
          if norad in d["norads"]), None)
    s = _ficha_satnogs(norad)
    nombre = nombre or s.get("name") or str(norad)
    web = s.get("website") or ""
    enlaces = [{"nombre": "Ficha en SatNOGS DB",
          "url":
          f"https://db.satnogs.org/satellite/{norad}"}]
    if web.startswith("http"):
        enlaces.append({
              "nombre":
              "Web del operador (según SatNOGS)",
              "url": web})
    for t, q in (("Buscar el correo del equipo",
          f'"{nombre}" satellite team contact email '
          f'reception report'), ("Buscar reporte o QSL",
          f'"{nombre}" cubesat beacon reception report '
          f'QSL')):
        enlaces.append({"nombre": t,
              "url": "https://duckduckgo.com/?q="
              + quote_plus(q)})
    enlaces.append({"nombre":
          "Buscar en la comunidad Libre Space",
          "url": "https://community.libre.space/search?q="
          + quote_plus(nombre)})
    return {"norad": norad, "satelite": nombre,
        "equipo": e["equipo"] if e else "",
        "correos": e["correos"] if e else [],
        "canales": e["canales"] if e else [],
        "consejo": e["consejo"] if e else "Este satélite "
        "no está en el directorio. Usa el buscador y "
        "comprueba cada dirección en su página.",
        "revisado": e.get("revisado", REVISADO) if e
        else "", "guardados": guardados().get(str(norad),
          []), "enlaces": enlaces, "web_operador": web}
```

### \_publica

Comprueba que una URL sea http(s), de puerto normal e IP pública.

```python
# --------------------------------------------------------
# -------- buscador en la web del operador
def _publica(url):
    """solo http(s) hacia direcciones publicas: nada de
    este computador ni de la red local"""
    try:
        u = urlparse(url)
        if (u.scheme not in ("http",
              "https") or not u.hostname or u.username
            or u.port not in (None, 80, 443)):
            return False
        _direcciones(u.hostname, u.port or 80)
    except (OSError, ValueError):
        return False
    return True
```

### \_direcciones

IP de un nombre, solo si todas son públicas.

```python
def _direcciones(host, puerto):
    """IP de un nombre, solo si TODAS son publicas."""
    ips = [r[4][0] for r in socket.getaddrinfo(host,
          puerto, type=socket.SOCK_STREAM)]
    for i in ips:
        d = ipaddress.ip_address(i.split("%")[0])
        if not d.is_global or d.is_multicast:
            raise OSError("dirección no permitida")
    if not ips:
        raise OSError("sin dirección")
    return ips
```

### \_conectar

Conecta a una de las IP recién comprobadas.

```python
def _conectar(host, puerto, espera, origen=None):
    """Resuelve el nombre una sola vez, lo comprueba y
    conecta a esa misma IP: el DNS no puede
    cambiarla entre medio."""
    fallo = None
    for ip in _direcciones(host, puerto):
        try:
            return socket.create_connection((ip, puerto),
                espera, origen)
        except OSError as e:
            fallo = e
    raise fallo
```

### \_HTTP

Conexión HTTP a una IP comprobada.

```python
class _HTTP(http.client.HTTPConnection):
```

### \_HTTP.connect

Abre esa conexión.

```python
    def connect(self):
        self.sock = _conectar(self.host, self.port,
            self.timeout, self.source_address)
```

### \_HTTPS

Conexión HTTPS a una IP comprobada, con certificado verificado por nombre.

```python
class _HTTPS(http.client.HTTPSConnection):
```

### \_HTTPS.connect

Abre la conexión cifrada.

```python
    def connect(self):
        s = _conectar(self.host, self.port, self.timeout,
            self.source_address)
        # el certificado se comprueba contra el nombre
        self.sock = self._context.wrap_socket(s,
            server_hostname=self.host)
```

### \_AbrirHTTP

Hace que urllib use la conexión HTTP comprobada.

```python
class _AbrirHTTP(urllib.request.HTTPHandler):
```

### \_AbrirHTTP.http\_open

Abre una petición HTTP.

```python
    def http_open(self, req):
        return self.do_open(_HTTP, req)
```

### \_AbrirHTTPS

Hace que urllib use la conexión HTTPS comprobada.

```python
class _AbrirHTTPS(urllib.request.HTTPSHandler):
```

### \_AbrirHTTPS.https\_open

Abre una petición HTTPS.

```python
    def https_open(self, req):
        return self.do_open(_HTTPS, req)
```

### \_Redir

Controlador de redirecciones que revisa cada destino.

```python
class _Redir(urllib.request.HTTPRedirectHandler):
```

### \_Redir.redirect\_request

Rechaza una redirección a una dirección no permitida.

```python
    def redirect_request(self, req, fp, code, msg,
        headers, newurl):
        if not _publica(newurl):
            raise urllib.error.URLError(
                "redirección no permitida")
        return super().redirect_request(req, fp, code,
            msg, headers, newurl)
```

### \_bajar

Descarga una página HTML con límites.

```python
def _bajar(url):
    if not _publica(url):
        raise ValueError("dirección no permitida")
    req = urllib.request.Request(url,
        headers={"User-Agent":
          "RadioPases/7 (buscador de contactos)",
          "Accept": "text/html"})
    # sin proxy: no se podria comprobar el destino
    abridor = urllib.request.build_opener(
        urllib.request.ProxyHandler({}), _AbrirHTTP,
        _AbrirHTTPS, _Redir)
    with abridor.open(req, timeout=15) as r:
        if "html" not in (r.headers.get("Content-Type")
            or "").lower():
            return "", r.url
        return r.read(MAX_PAGINA).decode(
            r.headers.get_content_charset() or "utf-8",
            "replace"), r.url
```

### extraer

Extrae direcciones escritas tal cual, con su contexto.

```python
def extraer(pagina_html, url):
    """direcciones escritas tal cual en la pagina, con
    un trozo de contexto (no se reconstruyen
    direcciones ofuscadas)"""
    sin = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ",
        pagina_html)
    texto = re.sub(r"\s+", " ",
        html.unescape(re.sub(r"(?s)<[^>]+>", " ", sin)))
    enlaces = [html.unescape(m)
        for m in re.findall(
          r'(?i)href\s*=\s*["\']mailto:([^"\'?]+)',
          pagina_html)]
    out = {}
    for c in enlaces + CORREO.findall(texto):
        c = c.strip()
        if CORREO.fullmatch(c) and not BASURA.search(
            c) and c.lower() not in out:
            i = texto.lower().find(c.lower())
            out[c.lower()] = {"correo": c, "pagina": url,
                "contexto": texto[max(0,
                    i - 90):i + len(c) + 40].strip()
                if i >= 0
                else "enlace de correo en la página"}
    return list(out.values())
```

### buscar\_en\_web

Recorre pocas páginas del sitio del operador en busca de direcciones.

```python
def buscar_en_web(norad):
    s = _ficha_satnogs(norad)
    web = s.get("website") or ""
    if not web.startswith("http"):
        return {"resultados": [], "paginas": [],
            "errores": ["SatNOGS no tiene la web de "
              "este operador. Usa los enlaces de "
              "búsqueda."]}
    dominio = (urlparse(web).hostname
        or "").removeprefix("www.")
    cola = [web]; vistas = []; hallados = {}; errores = []
    while cola and len(vistas) < MAX_PAGINAS:
        url = cola.pop(0)
        if url in vistas:
            continue
        vistas.append(url)
        try:
            cuerpo, final = _bajar(url)
        except Exception as e:
            errores.append(
                f"{url}: {getattr(e, 'reason', e)}")
            continue
        for r in extraer(cuerpo, final):
            hallados.setdefault(r["correo"].lower(), r)
        for h, t in re.findall(r'(?is)<a\b[^>]*?href\s*='
            r'\s*["\']([^"\'#]+)["\'][^>]*>(.*?)</a>',
            cuerpo):
            v = urljoin(final, html.unescape(h))
            host = (urlparse(v).hostname
                or "").removeprefix("www.")
            if (host == dominio
                and PISTAS.search(v + " " + t)
                and v not in vistas and v not in cola
                and not re.search(
                  r"\.(pdf|zip|png|jpe?g)$", v, re.I)):
                cola.append(v)
    return {"resultados": list(hallados.values()),
        "paginas": vistas, "errores": errores}
```

## radiopases/publish.py

Paquetes para publicar o reportar.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Paquetes de publicacion: Instagram (tarjeta + video
+ texto), reporte ARISS, correo al operador y
reporte para la comunidad."""
import datetime as dt, hashlib, json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from . import audio, config as C

BG = "#0b1020"
FG = "#e8ecf4"
AC = "#38bdf8"
MU = "#94a3b8"
GR = "#4ade80"
AM = "#fbbf24"
DEST = {"ISS": 25544}
```

### \_cargar

Lee el resultado de una captura.

```python
def _cargar(cid):
    return C.leer_captura(cid)
```

### \_tarjeta

Compone una tarjeta de 1080×1350.

```python
def _tarjeta(ruta, titulo, sub, kicker, datos, panel,
    pie_t, pie_1, pie_2, ok=True, tags="", ind="",
    grid=""):
    """Tarjeta 1080x1350. panel = ('img', rgb_array) o
    ('traza', marcas, t0, t1). Devuelve la geometria
    del panel."""
    fig = plt.figure(figsize=(10.8, 13.5), dpi=100,
        facecolor=BG)
    T = lambda x, y, s, **k: fig.text(x, y, s,
        color=k.pop("c", FG), **k)
    T(.06, .955, kicker, size=17, c=AC, weight="bold")
    T(.06, .912, titulo,
        size=38 if len(titulo) < 22 else 31,
        weight="bold")
    T(.06, .882, sub, size=14.5, c=MU)
    y = .845
    for k, v in datos:
        T(.06, y, k.upper(), size=11.5, c=MU)
        T(.33, y, v, size=14,
            weight="bold" if k == "Operador" else None)
        y -= .0325
    top = y - .02
    if panel[0] == "img":
        h = .70 * 0.75 * 10.8 / 13.5
        T(.15, top,
            "Imagen decodificada del audio recibido",
            size=11.5)
        ax = fig.add_axes([.15, top - .015 - h, .70, h])
        ax.imshow(panel[1], aspect="auto",
            interpolation="bilinear")
        ax.axis("off")
    else:
        h = .30
        ax = fig.add_axes([.09, top - .03 - h, .84, h])
        ax.set_facecolor("black")
        for a, d in panel[1]:
            ax.axvspan(a, a + max(d, .03), color=AC, lw=0)
        ax.set_xlim(panel[2], panel[3])
        ax.set_ylim(0, 1)
        ax.set_yticks([])
        ax.tick_params(colors=MU)
        [s.set_color(MU) for s in ax.spines.values()]
        ax.set_xlabel("segundos", color=MU)
        ax.set_title("Cada barra es un punto (corta) o "
            "una raya (larga) del morse recibido",
            color=FG, size=11)
    fig.canvas.draw()
    e = ax.get_window_extent()
    geo = {"x0": round(e.x0), "w": round(e.width),
        "y_top": round(13.5 * 100 - e.y1),
        "h": round(e.height)}
    fig.patches.append(FancyBboxPatch((.06, .062), .88,
          .075, boxstyle="round,pad=.008",
          transform=fig.transFigure, fc="#1e293b",
          ec=GR if ok else AM, lw=1.5))
    T(.08, .115, pie_t, size=12.5, c=GR if ok else AM,
        weight="bold")
    T(.08, .09, pie_1, size=11)
    T(.08, .068, pie_2, size=11)
    T(.06, .025, f"{ind} · {grid}", size=13, c=AC,
        weight="bold")
    T(.94, .025, tags, size=10.5, c=MU, ha="right")
    fig.savefig(ruta, facecolor=BG)
    plt.close(fig)
    return geo
```

### \_video

Genera un video cuadro a cuadro con ffmpeg.

```python
def _video(tarjeta, geo, audio_ruta, salida, dur, fps,
    anim):
    """Compone el video cuadro a cuadro: anim(t)
    devuelve la imagen a pegar en el panel o None."""
    card = Image.open(tarjeta).convert("RGB")
    blank = card.copy()
    blank.paste((0, 0, 0), (geo["x0"], geo["y_top"],
          geo["x0"] + geo["w"], geo["y_top"] + geo["h"]))
    p = subprocess.Popen([C.FFMPEG, "-y", "-loglevel",
          "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
          "-s", "1080x1350", "-r", str(fps), "-i", "-",
          "-i", str(audio_ruta), "-t", str(dur), "-c:v",
          "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
          "-c:a", "aac", "-b:a", "160k", str(salida)],
        stdin=subprocess.PIPE)
    for i in range(int(fps * dur)):
        p.stdin.write(anim(i / fps, card,
              blank).tobytes())
    p.stdin.close(); p.wait()
```

### \_sha

Escribe las sumas SHA-256 del paquete.

```python
def _sha(carpeta):
    L = []
    for f in sorted(Path(carpeta).rglob("*")):
        if f.is_file() and f.name != "sha256.txt":
            L.append(f"{hashlib.sha256(f.read_bytes()).
                hexdigest()}"
                f"  {f.relative_to(carpeta).as_posix()}")
    (Path(carpeta) / "05_datos").mkdir(exist_ok=True)
    (Path(carpeta) / "05_datos"
        / "sha256.txt").write_text("\n".join(L),
        encoding="utf-8")
```

### \_fmt\_utc

Formatea una hora.

```python
def _fmt_utc(iso):
    return dt.datetime.fromisoformat(iso).strftime(
        "%H:%M:%S")
```

### publicar\_sstv

Paquete de una imagen SSTV.

```python
def publicar_sstv(cid, n=1, correo_op=""):
    r = _cargar(cid)
    perfil = C.cargar_perfil()
    s = next((q for q in r["sstv"] if q["n"] == n), None)
    if not s:
        raise ValueError(
            "Esa imagen SSTV no existe en la captura.")
    ind, grid = perfil["indicativo"], C.grid_publico(
        perfil)
    loc = dt.datetime.fromisoformat(
        s["utc_ini"]) + dt.timedelta(
        hours=float(perfil["utc_offset_h"]))
    P = (C.PUBLICACIONES
        / f"{loc:%Y-%m-%d}_{r['nombre']}_SSTV_{loc:%H%M}")
    [(P / d).mkdir(parents=True, exist_ok=True)
        for d in ("01_audio", "02_imagenes",
          "03_instagram", "04_reporte_ARISS", "05_datos")]
    img = np.array(Image.open(C.DATOS
          / s["archivos"]["publicar"]).convert("RGB"))
    clase = s["clase"]
    ok = clase != "debil"
    pie = {"casi completa": ("IMAGEN CASI COMPLETA, "
          "RECIBIDA DIRECTAMENTE DEL ESPACIO",
          "Recepción propia: 240 líneas, con algunas "
          "franjas ruidosas."),
        "parcial": ("IMAGEN PARCIAL, RECIBIDA "
          "DIRECTAMENTE DEL ESPACIO", "Recepción propia: "
          "parte de las líneas se perdió en el ruido."),
        "debil": ("RECEPCIÓN DÉBIL, PERO DIRECTA",
          "La señal llegó muy baja; se reconoce la "
          "estructura, no el detalle.")}[clase]
    datos = [("Operador", ind),
        ("Locator",
          f"{grid} · {perfil.get('ciudad', '')}"),
        ("Fecha",
          f"{loc:%d/%m/%Y} (hora local {loc:%H:%M})"),
        ("Hora de la imagen", f"{_fmt_utc(s['utc_ini'])} "
          f"– {_fmt_utc(s['utc_fin'])} UTC"),
        ("Satélite en ese momento", f"elev "
          f"{s['elev_ini']}° → {s['elev_fin']}° · "
          f"{s['dist_fin_km']}–{s['dist_ini_km']} km"),
        ("Frecuencia",
          f"{r['freq_mhz']:.3f} MHz FM · SSTV Robot 36"),
        ("Equipo", f"{r['estacion']['radio']} + "
          f"{r['estacion']['antena']}"[:58])]
    tarj = P / "02_imagenes" / "tarjeta_1080x1350.png"
    geo = _tarjeta(tarj, r["nombre"], f"NORAD "
        f"{r['norad']} · recepción SSTV desde "
        f"{perfil.get('ciudad', '')}",
        "RECEPCIÓN SSTV · ROBOT 36", datos, ("img", img),
        pie[0], pie[1],
        "Decodificado con software propio (RadioPases).",
        ok, f"#SSTV #hamradio "
        f"#"
        f"{r['nombre'].replace('-', '').replace(' ', '')}"
        f" #radioaficion", ind, grid)
    for k, f in s["archivos"].items():
        if k in ("original_640", "color", "gris",
            "mejorada_640"):
            (P / "02_imagenes"
                / Path(f).name).write_bytes(
                (C.DATOS / f).read_bytes())
    clip = C.DATOS / s["audio_mejorado"]
    (P / "01_audio" / clip.name).write_bytes(
        clip.read_bytes())
    audio.a_flac(C.DATOS / r["audio"],
        P / "01_audio" / (Path(r["audio"]).stem
          + ".flac"))
    dur = s["t_fin"] - s["t_inicio"] + 12
    t0 = 6.0
    t1 = t0 + 36.0
    g = geo

    def anim(t, card, blank):
        pr = min(1, max(0, (t - t0) / (t1 - t0)))
        h = int(g["h"] * pr)
        f = blank.copy()
        if h > 0:
            f.paste(card.crop((g["x0"], g["y_top"],
                    g["x0"] + g["w"], g["y_top"] + h)),
                (g["x0"], g["y_top"]))
        return f
    _video(tarj, geo, clip,
        P / "03_instagram" / f"{ind}_{r['nombre']}_SSTV_i"
        f"nstagram_1080x1350.mp4", dur, 12, anim)
    frase = {"casi completa": "una imagen casi completa",
        "parcial": "una imagen parcial",
        "debil": "una señal SSTV débil, con una imagen "
        "muy ruidosa"}[clase]
    lineas_nota = {"casi completa": "Algunas franjas "
        "quedaron con ruido (arreglé el color con un "
        "filtro, sin cambiar el dibujo).",
        "parcial": "Se perdieron líneas por el ruido; lo "
        "mostrado es lo que llegó.",
        "debil": "La estación estaba baja: se reconoce "
        "el marco y los logos, pero el detalle se "
        "perdió en el ruido."}[clase]
    texto = f"""🛰️ ¡Recibí {frase} de {r['nombre']}!

El {loc:%d/%m/%Y} a las {loc:%H:%M} (hora \
local, {_fmt_utc(s['utc_ini'])} UTC) capté \
desde {perfil.get('ciudad', grid)} la transmisión \
SSTV (modo Robot 36) con {r['estacion']['radio']} \
y {r['estacion']['antena']}. 📡

El satélite estaba a \
{s['elev_ini']}°–{s['elev_fin']}° de elevación, a \
unos {s['dist_fin_km']}–{s['dist_ini_km']} \
km. {lineas_nota}

🔊 Sube el volumen: ese chirrido es la imagen \
viajando desde el espacio.

📻 {r['freq_mhz']:.3f} MHz FM · decodificado con \
software propio en Python

73 de {ind} · {grid}

#SSTV #hamradio #amateurradio #radioaficion \
#satelites #espacio #{ind} \
#{r['nombre'].replace('-', '').replace(' ', '')}"""
    (P / "03_instagram" /
        "texto_publicacion_instagram.txt").write_text(
        texto, encoding="utf-8")
    if r["norad"] == 25544:
        _ariss(P, r, s, perfil, loc)
        (P / "04_reporte_ARISS"
            / "HJ_imagen_limpia_640x480.png".replace("HJ",
              ind)).write_bytes(
            (C.DATOS / s["archivos"]["original_640"]).
            read_bytes())
    _comunidad(P, r, s, perfil, loc, correo_op)
    (P / "05_datos" / "informe.json").write_text(
        json.dumps({"captura": cid, "imagen": s,
            "estacion": r["estacion"], "pase": r["paso"]},
          indent=1, ensure_ascii=False, default=str),
        encoding="utf-8")
    _sha(P)
    return str(P.relative_to(C.DATOS)).replace("\\", "/")
```

### \_ariss

Texto con los campos del formulario de ARISS.

```python
def _ariss(P, r, s, perfil, loc):
    ind = perfil["indicativo"]
    f = f"{ind}_imagen_limpia_640x480.png"
    t = f"""REPORTE A ARISS · GALERIA SSTV
Formulario: https://ariss-usa.org/ARISS_SSTV/submit.ph\
p   (ARISS no recibe estos reportes por correo)
Galeria: https://ariss-usa.org/ARISS_SSTV/    \
Eventos: https://www.ariss.org/upcoming-sstv-events.ht\
ml

REGLAS: gif/jpg/png, max 800 kB y 800x800 px. Imagen \
LIMPIA (sin textos ni montajes). Sube: \
04_reporte_ARISS/{f}
{"AVISO: esta imagen es DEBIL; ARISS prefiere imagenes "
    "legibles. Considera subir otra mejor."
        if s["clase"] == "debil" else ""}
CAMPOS
  Name ................ \
{perfil.get('nombre') or '[TU NOMBRE]'}
  Callsign ............ {ind}
  Email ............... \
{perfil.get('correo') or '[TU CORREO]'}
  General location .... (tu continente)      Grid \
square ... {C.grid_publico(perfil)}
  Campaign ............ la del evento activo \
(confirmala en la pagina del formulario)
  Date captured ....... {loc:%Y/%m/%d} \
(UTC: \
{dt.datetime.fromisoformat(s['utc_ini']):%Y/%m/%d})   \
 UTC time ... {_fmt_utc(s['utc_ini'])[:5]}

COMENTARIO (ingles)
  {s['clase'].capitalize()} image \
({s['lineas_ok']}/240 clean lines), Robot 36, \
received \
{_fmt_utc(s['utc_ini'])}-{_fmt_utc(s['utc_fin'])} UTC \
with the ISS at
  {s['elev_ini']}-{s['elev_fin']} deg elevation, \
range {s['dist_fin_km']}-{s['dist_ini_km']} km. \
Station: \
{r['estacion']['radio']}, {r['estacion']['antena']},
  cable {perfil.get('cable_m') or '[X]'} m, \
preamp: {perfil.get('preamplificador', 'no')}. Audio \
recorded on a phone and decoded afterwards with my \
own software.
  Locator \
{C.grid_publico(perfil)}, {perfil.get('ciudad', '')}, \
{perfil.get('altitud_m', '')} m ASL.
"""
    (P / "04_reporte_ARISS"
        / "formulario_ARISS.txt").write_text(t,
        encoding="utf-8")
```

### \_comunidad

Reporte de recepción para compartir.

```python
def _comunidad(P, r, s, perfil, loc, correo_op):
    t = f"""# Reporte de recepcion · {r['nombre']} \
(NORAD {r['norad']})
Operador {perfil['indicativo']} \
· {C.grid_publico(perfil)} \
· {perfil.get('ciudad', '')}

- Hora: {s['utc_ini'][:19]}Z a {s['utc_fin'][:19]}Z \
· elevacion {s['elev_ini']}-{s['elev_fin']} deg \
· {r['freq_mhz']:.3f} MHz FM
- Modo: SSTV Robot 36 · {s['lineas_ok']}/240 lineas \
claras ({s['clase']})
- Equipo: {r['estacion']['radio']} \
· {r['estacion']['antena']} · cable \
{perfil.get('cable_m') or '?'} m
- Audio original (FLAC) y sumas SHA-256 incluidos \
para que cualquiera pueda verificar la recepcion.

Donde compartirlo: ARISS SSTV gallery (si es la ISS) \
· https://db.satnogs.org (comunidad SatNOGS) · \
https://www.amsat.org/status (reporte de actividad \
de satelites).

---
Reception report: {r['nombre']} (NORAD \
{r['norad']}), \
{s['utc_ini'][:19]}Z-{s['utc_fin'][:19]}Z, elevation \
{s['elev_ini']}-{s['elev_fin']} deg, \
{r['freq_mhz']:.3f} MHz FM,
SSTV Robot 36, {s['lineas_ok']}/240 clean lines. \
Station {perfil['indicativo']} \
({C.grid_publico(perfil)}), \
{r['estacion']['radio']}, {r['estacion']['antena']}.
Audio (FLAC) and SHA-256 sums attached.
"""
    (P / "05_datos" / "reporte_comunidad.md").write_text(
        t, encoding="utf-8")
```

### publicar\_cw

Paquete de CW de tono fijo.

```python
def publicar_cw(cid, correo_op=""):
    r = _cargar(cid)
    perfil = C.cargar_perfil()
    a = r["cw"]["analisis"]
    if not a:
        raise ValueError("Primero analiza el CW "
            "indicando la frecuencia del tono (boton "
            "'Analizar CW').")
    ind, grid = perfil["indicativo"], C.grid_publico(
        perfil)
    loc = dt.datetime.fromisoformat(r["inicio_local"])
    P = (C.PUBLICACIONES
        / f"{loc:%Y-%m-%d}_{r['nombre']}_CW_{loc:%H%M}")
    [(P / d).mkdir(parents=True, exist_ok=True)
        for d in ("01_audio", "02_imagenes",
          "03_instagram", "05_datos")]
    ms = a["lista_marcas"]
    w0 = max(0, ms[0][0] - 2)
    w1 = min(r["niveles"]["duracion_s"],
        max(ms[-1][0] + ms[-1][1] + 2, w0 + 20), w0 + 60)
    ms_v = [(t, d) for t, d in ms if w0 <= t <= w1]
    datos = [("Operador", ind),
        ("Locator",
          f"{grid} · {perfil.get('ciudad', '')}"),
        ("Fecha",
          f"{loc:%d/%m/%Y} (hora local {loc:%H:%M})"),
        ("Baliza",
          f"CW (morse) · {r['freq_mhz']:.3f} MHz"),
        ("Tono recibido",
          f"{a['freq']:.0f} Hz · ≈{a['wpm']} ppm"),
        ("Equipo", f"{r['estacion']['radio']} + "
          f"{r['estacion']['antena']}"[:58])]
    tarj = P / "02_imagenes" / "tarjeta_CW_1080x1350.png"
    geo = _tarjeta(tarj, r["nombre"], f"NORAD "
        f"{r['norad']} · baliza CW recibida desde "
        f"{perfil.get('ciudad', '')}",
        "BALIZA CW · MORSE DESDE EL ESPACIO", datos,
        ("traza", [(t - w0, d) for t, d in ms_v], 0,
          w1 - w0), "CAPTURA PROPIA · AUDIO FILTRADO",
        "Audio con filtro estrecho y compuerta de "
        "ruido; no se añadió ninguna señal.",
        "Lectura del mensaje: no confirmada.", True,
        f"#CW #morse #hamradio "
        f"#{r['nombre'].replace('-', '')}", ind, grid)
    clip = (P / "01_audio"
        / f"{ind}_{r['nombre']}_CW_limpio.wav")
    audio.exportar_filtrado(C.DATOS
        / r["archivos"]["cw_limpio"], clip, hp=300,
        lp=3500, ss=w0, dur=w1 - w0)
    audio.a_flac(C.DATOS / r["audio"],
        P / "01_audio" / (Path(r["audio"]).stem
          + ".flac"))
    g = geo
    dur = w1 - w0

    def anim(t, card, blank):
        f = card.copy()
        x = int(g["x0"] + g["w"] * min(t / dur, 1))
        f.paste((255, 255, 255), (x, g["y_top"], x + 3,
              g["y_top"] + g["h"]))
        return f
    _video(tarj, geo, clip,
        P / "03_instagram" / f"{ind}_{r['nombre']}_CW_ins"
        f"tagram_1080x1350.mp4", dur, 12, anim)
    texto = f"""🛰️ Morse desde el espacio: la baliza \
CW de {r['nombre']}

El {loc:%d/%m/%Y} a las {loc:%H:%M} (hora local) \
capté desde {perfil.get('ciudad', grid)} una señal \
en telegrafía (CW) de {r['nombre']} \
con {r['estacion']['radio']} \
y {r['estacion']['antena']}. 📡

🔊 Sube el volumen: es un tono de {a['freq']:.0f} Hz \
en puntos y rayas (~{a['wpm']} palabras por minuto). \
Lo filtré con un filtro estrecho y una compuerta de \
ruido para oírlo mejor, sin añadir nada. Cada barra \
del gráfico es una marca real del morse.

La señal es débil y con desvanecimientos: aún no he \
leído el mensaje completo.

📻 {r['freq_mhz']:.3f} MHz · análisis con software \
propio en Python

73 de {ind} · {grid}

#CW #morse #telegrafia #hamradio #amateurradio \
#radioaficion #satelites #espacio #{ind} \
#{r['nombre'].replace('-', '')}"""
    (P / "03_instagram" /
        "texto_publicacion_instagram.txt").write_text(
        texto + "\n\nANTES DE PUBLICAR: confirma que el "
        "tono es del satelite (hora del pase y "
        "frecuencia).\n", encoding="utf-8")
    cor = correo_op or "[CORREO DEL OPERADOR]"
    (P / "05_datos"
        / "correo_al_operador.txt").write_text(f"""P\
ara: {cor}
Asunto: Reception report / Reporte de recepcion \
· {r['nombre']} · {ind}

Hello,

I am {perfil.get('nombre') or '[YOUR NAME]'} ({ind}, \
grid {grid}, {perfil.get('ciudad', '')}). I received \
what appears to be the CW beacon of {r['nombre']} \
(NORAD {r['norad']}) on {loc:%Y-%m-%d} \
at {r['inicio_utc'][11:16]} UTC
(recording start), tone {a['freq']:.0f} Hz, \
~{a['wpm']} wpm, {r['freq_mhz']:.3f} MHz. \
Station: \
{r['estacion']['radio']}, {r['estacion']['antena']}. \
Elevation during recording up to {r['elev_max']} deg.
The signal is weak; I could not read the full \
message. Audio (FLAC) and SHA-256 sums attached. \
Could you confirm the beacon schedule/message?
73, {ind}

Hola, soy {perfil.get('nombre') or '[TU NOMBRE]'} \
({ind}, {grid}). Recibi lo que parece la baliza CW \
de {r['nombre']} el {loc:%d/%m/%Y}. Adjunto el \
audio. Gracias.
""", encoding="utf-8")
    _sha(P)
    return str(P.relative_to(C.DATOS)).replace("\\", "/")
```

### publicar\_melodia

Paquete de una melodía.

```python
def publicar_melodia(cid, n=1, correo_op=""):
    """Tarjeta + video (espectrograma con cursor) +
    texto para una melodia de baliza."""
    import wave
    from PIL import ImageDraw, ImageFont
    from scipy.signal import stft
    from matplotlib import cm
    from . import melodia as M
    r = _cargar(cid)
    perfil = C.cargar_perfil()
    m = next((q for q in r.get("melodias",
            []) if q["n"] == n), None)
    if not m:
        raise ValueError("Melodia no encontrada")
    ind, grid = perfil["indicativo"], C.grid_publico(
        perfil)
    loc = dt.datetime.fromisoformat(r["inicio_local"])
    lm = loc + dt.timedelta(seconds=m["t0"])
    P = (C.PUBLICACIONES / f"{loc:%Y-%m-%d}_{r['nombre']}"
        f"_melodia_{lm:%H%M}")
    [(P / d).mkdir(parents=True, exist_ok=True)
        for d in ("01_audio", "02_imagenes",
          "03_instagram")]
    src = C.DATOS / m["archivos"]["limpia_wav"]
    with wave.open(str(src)) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()),
            np.int16).astype(float)
    dur = len(x) / sr
    f, t, Z = stft(x, sr, nperseg=M.NPERSEG,
        noverlap=M.NPERSEG - 512)
    k = f < 2000
    D = 20 * np.log10(np.abs(Z[k]) + 1e-6)
    D = np.clip((D - np.percentile(D,
            20)) / (np.percentile(D,
            99.8) - np.percentile(D, 20)), 0, 1)[::-1]
    W, H = 1080, 1350
    x0, x1, y0, y1 = 60, 1020, 340, 1000
    spec = Image.fromarray((cm.magma(D)[:, :, :3]
          * 255).astype(np.uint8)).resize((x1 - x0,
          y1 - y0))

    def fnt(s):
        for nme in ("arial.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "DejaVuSans.ttf"):
            try: return ImageFont.truetype(nme, s)
            except Exception: pass
        return ImageFont.load_default()
    base = Image.new("RGB", (W, H), (14, 12, 18))
    d = ImageDraw.Draw(base)
    d.text((60, 70), r["nombre"].upper(), font=fnt(76),
        fill=(255, 214, 120))
    del_iq = m.get("origen") == "iq"
    d.text((60, 170), "Melodía de baliza recibida con SDR"
        if del_iq
        else
        "Melodía de baliza recibida con radio de mano",
        font=fnt(36), fill=(235, 235, 235))
    d.text((60, 225), f"{r['freq_mhz']:.3f} MHz FM · "
        f"{lm:%d-%m-%Y %H:%M} hora local · elevación "
        f"{m['elev']}°", font=fnt(30),
        fill=(180, 180, 190))
    base.paste(spec, (x0, y0))
    d.rectangle((x0, y0, x1, y1), outline=(255, 214, 120),
        width=2)
    for hz in (500, 1000, 1500):
        yy = y1 - int(hz / 2000 * (y1 - y0))
        d.text((x0 + 6, yy - 30), f"{hz} Hz",
            font=fnt(24), fill=(255, 255, 255))
    d.text((60, 1030), f"Audio: filtro "
        f"280–"
        f"{min(2200, max(h for *_, h in m['notas']) *
            1.25 + 50):.0f}"
        f" Hz + resta de ruido. Sin notas sintetizadas.",
        font=fnt(28), fill=(210, 210, 215))
    d.text((60, 1080),
        f"{ind} · {grid} · {perfil.get('ciudad', '')}",
        font=fnt(40), fill=(255, 214, 120))
    d.text((60, 1140), f"{r['estacion']['radio']} · "
        f"{r['estacion']['antena']}"[:70], font=fnt(28),
        fill=(180, 180, 190))
    tarj = (P / "02_imagenes"
        / "tarjeta_melodia_1080x1350.png")
    base.save(tarj)
    fps = 25
    salida = (P / "03_instagram" / f"{ind}_{r['nombre']}_"
        f"melodia_instagram_1080x1350.mp4")
    pr = subprocess.Popen([C.FFMPEG, "-y", "-loglevel",
          "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
          "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
          "-i", str(src), "-c:v", "libx264", "-pix_fmt",
          "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a",
          "192k", "-shortest", "-movflags", "+faststart",
          str(salida)], stdin=subprocess.PIPE)
    for i in range(int(dur * fps)):
        fr = base.copy()
        dd = ImageDraw.Draw(fr)
        cx = x0 + int(i / (dur * fps) * (x1 - x0))
        dd.line((cx, y0, cx, y1), fill=(120, 255, 160),
            width=3)
        pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait()
    import shutil
    shutil.copy2(C.DATOS / m["archivos"]["limpia_mp3"],
        P / "01_audio" /
        f"{ind}_{r['nombre']}_melodia_limpia.mp3")
    shutil.copy2(C.DATOS / m["archivos"]["filtrada_wav"],
        P / "01_audio" /
        f"{ind}_{r['nombre']}_melodia_filtrada.wav")
    texto = f"""🛰️🎶 {r['nombre']} suena \
en {'mi receptor SDR' if del_iq else 'mi radio de mano'}

El {lm:%d de %m de %Y} a las {lm:%H:%M} (hora \
de {perfil.get('ciudad', grid)}), el \
satélite {r['nombre']} me envió su melodía de baliza \
en {r['freq_mhz']:.3f} MHz FM, con el pase a \
unos {m['elev']}° de elevación.

Entre el ruido se distinguen {m['n_notas']} notas \
durante ~{m['t1'] - m['t0']:.0f} segundos. En el \
video ves el espectrograma y escuchas el audio con \
filtro y resta de ruido; no hay ninguna nota \
sintetizada.

📻 {r['estacion']['radio']}
📡 {r['estacion']['antena']}
📍 {perfil.get('ciudad', '')} · {grid} · {ind}

{'Se recuperó demodulando la grabación IQ.' if del_iq
    else 'Recibir un satélite con un equipo de mano es '
        'posible. ¡Anímate!'}

#radioaficion #hamradio #satelites #amsat #SatNOGS \
#{r['nombre'].replace('-', '')} #{ind} #CubeSat \
#espacio #radioaficionados #satellite"""
    (P / "03_instagram" /
        "texto_publicacion_instagram.txt").write_text(
        texto + "\n\nANTES DE PUBLICAR: confirma la hora "
        "del pase y que reconoces la melodía.\n",
        encoding="utf-8")
    _sha(P)
    return str(P.relative_to(C.DATOS)).replace("\\", "/")
```

### publicar\_cw\_deriva

Paquete de CW con deriva.

```python
def publicar_cw_deriva(cid, n=1, correo_op=""):
    """Tarjeta + video (espectrograma original con la
    rampa del tono y cursor; audio a tono fijo) +
    texto para una baliza CW con deriva."""
    import shutil, wave
    from PIL import ImageDraw, ImageFont
    from scipy.signal import stft
    from scipy.io import wavfile
    from matplotlib import cm
    r = _cargar(cid)
    perfil = C.cargar_perfil()
    g = next((q for q in r.get("cw_deriva",
            []) if q["n"] == n), None)
    if not g:
        raise ValueError(
            "Baliza CW con deriva no encontrada")
    ind, grid = perfil["indicativo"], C.grid_publico(
        perfil)
    loc = dt.datetime.fromisoformat(r["inicio_local"])
    lm = loc + dt.timedelta(seconds=g["t0"])
    P = (C.PUBLICACIONES / f"{loc:%Y-%m-%d}_{r['nombre']}"
        f"_CW_deriva_{lm:%H%M}")
    [(P / d).mkdir(parents=True, exist_ok=True)
        for d in ("01_audio", "02_imagenes",
          "03_instagram")]
    src = C.DATOS / g["archivos"]["tono_fijo_wav"]
    with wave.open(str(src)) as w:
        dur = w.getnframes() / w.getframerate()
    a0 = max(0.0, g["t0"] - 2)
    import warnings; warnings.simplefilter("ignore")
    sr, xo = wavfile.read(str(C.DATOS / r["audio"]))
    xo = xo.astype(float)
    xo = xo[:, 0] if xo.ndim > 1 else xo
    xo = xo[int(a0 * sr):int((a0 + dur) * sr)]
    f, t, Z = stft(xo, sr, nperseg=2048,
        noverlap=2048 - 512)
    k = (f >= 300) & (f <= 2000)
    D = 20 * np.log10(np.abs(Z[k]) + 1e-6)
    D = np.clip((D - np.percentile(D,
            40)) / (np.percentile(D,
            99.9) - np.percentile(D, 40)), 0, 1)[::-1]
    W, H = 1080, 1350
    x0, x1, y0, y1 = 60, 1020, 340, 1000
    spec = Image.fromarray((cm.magma(D)[:, :, :3]
          * 255).astype(np.uint8)).resize((x1 - x0,
          y1 - y0))

    def fnt(s):
        for nme in ("arial.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "DejaVuSans.ttf"):
            try: return ImageFont.truetype(nme, s)
            except Exception: pass
        return ImageFont.load_default()
    base = Image.new("RGB", (W, H), (14, 12, 18))
    d = ImageDraw.Draw(base)
    d.text((60, 70), r["nombre"].upper(), font=fnt(76),
        fill=(255, 214, 120))
    d.text((60, 170),
        "Baliza CW (morse) recibida con radio de mano",
        font=fnt(36), fill=(235, 235, 235))
    d.text((60, 225), f"{r['freq_mhz']:.3f} MHz · "
        f"{lm:%d-%m-%Y %H:%M} hora local · elevación "
        f"{g['elev']}°", font=fnt(30),
        fill=(180, 180, 190))
    d.text((60, 275), "El tono se desplaza por el "
        "Doppler; el audio del video está bajado a "
        "tono fijo", font=fnt(24), fill=(180, 180, 190))
    base.paste(spec, (x0, y0))
    d.rectangle((x0, y0, x1, y1), outline=(255, 214, 120),
        width=2)
    for hz in (500, 1000, 1500):
        yy = y1 - int((hz - 300) / 1700 * (y1 - y0))
        d.text((x0 + 6, yy - 30), f"{hz} Hz",
            font=fnt(24), fill=(255, 255, 255))
    d.text((60, 1030), "Audio: solo se desplaza la "
        "frecuencia del tono y se filtra. Nada "
        "sintetizado.", font=fnt(26),
        fill=(210, 210, 215))
    d.text((60, 1080),
        f"{ind} · {grid} · {perfil.get('ciudad', '')}",
        font=fnt(40), fill=(255, 214, 120))
    d.text((60, 1140), f"{r['estacion']['radio']} · "
        f"{r['estacion']['antena']}"[:70], font=fnt(28),
        fill=(180, 180, 190))
    tarj = (P / "02_imagenes"
        / "tarjeta_CW_deriva_1080x1350.png")
    base.save(tarj)
    fps = 25
    salida = (P / "03_instagram" / f"{ind}_{r['nombre']}_"
        f"CW_deriva_instagram_1080x1350.mp4")
    pr = subprocess.Popen([C.FFMPEG, "-y", "-loglevel",
          "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
          "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
          "-i", str(src), "-c:v", "libx264", "-pix_fmt",
          "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a",
          "192k", "-shortest", "-movflags", "+faststart",
          str(salida)], stdin=subprocess.PIPE)
    for i in range(int(dur * fps)):
        fr = base.copy()
        dd = ImageDraw.Draw(fr)
        cx = x0 + int(i / (dur * fps) * (x1 - x0))
        dd.line((cx, y0, cx, y1), fill=(120, 255, 160),
            width=3)
        pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait()
    shutil.copy2(C.DATOS / g["archivos"]["tono_fijo_mp3"],
        P / "01_audio" /
        f"{ind}_{r['nombre']}_CW_tono_fijo.mp3")
    shutil.copy2(src, P / "01_audio"
        / f"{ind}_{r['nombre']}_CW_tono_fijo.wav")
    lect = g["texto"]; tiene = "OK0KST" in lect
    texto = f"""🛰️ Morse desde el espacio: la baliza \
CW de {r['nombre']}

El {lm:%d/%m/%Y} a las {lm:%H:%M} (hora \
de {perfil.get('ciudad', grid)}) capté la baliza en \
telegrafía (CW) de {r['nombre']} \
en {r['freq_mhz']:.3f} MHz \
con {r['estacion']['radio']} \
y {r['estacion']['antena']}, con el pase a \
unos {g['elev']}° de elevación. 📡

🔊 Sube el volumen: puntos y rayas a ~{g['wpm']} \
palabras por minuto. Por el efecto Doppler el tono \
se va desplazando por el audio; para oírlo mejor lo \
bajé a una frecuencia fija (solo cambio de \
frecuencia y filtro, nada añadido). En el \
espectrograma se ve la rampa del tono.

{'Se lee el indicativo OK0KST (el de KOSTKA) en el '
    'mensaje. ' if tiene else ''}\
Lectura automática (tentativa, con errores): {lect}

📻 {r['freq_mhz']:.3f} MHz · análisis con software \
propio en Python

73 de {ind} · {grid}

#CW #morse #telegrafia #hamradio #amateurradio \
#radioaficion #satelites #cubesat #espacio #{ind} \
#{r['nombre'].replace('-', '')}"""
    (P / "03_instagram" /
        "texto_publicacion_instagram.txt").write_text(
        texto + "\n\nANTES DE PUBLICAR: la lectura es "
        "automatica y tentativa; verificala de oido.\n",
        encoding="utf-8")
    _sha(P)
    return str(P.relative_to(C.DATOS)).replace("\\", "/")
```

### \_escenas\_pase

Elige las escenas del video del pase.

```python
def _escenas_pase(r):
    """Escenas del video unico: cada dato hallado en el
    audio (SSTV, melodias, CW fijo, CW con deriva)
    aporta una escena de <=18 s."""
    import wave
    from scipy.signal import butter, sosfiltfilt
    FS = 48000; MAX = 18.0

    def wavf(rel):
        with wave.open(str(C.DATOS / rel)) as w:
            y = np.frombuffer(
                w.readframes(w.getnframes()),
                "<i2").astype(float) / 32768
        return y

    def norm(y):
        return np.clip(y / (np.percentile(np.abs(y),
                99.7) + 1e-12) * 0.85, -0.95, 0.95)
    cache = {}

    def original(a, b):
        if "x" not in cache:
            cache["x"] = audio.leer(C.DATOS / r["audio"])
        y = cache["x"][int(max(a, 0) * FS):int(b * FS)]
        return norm(sosfiltfilt(butter(4, [150, 3500],
                "band", fs=FS, output="sos"), y))
    E = []
    for s in sorted(r.get("sstv", []),
        key=lambda q: -q["pct"])[:1]:
        y = wavf(s["audio_mejorado"])[:int(MAX * FS)]
        E.append({"t": f"Imagen SSTV recibida "
              f"({s['lineas_ok']}/240 líneas)",
              "m": "El chirrido del audio es la imagen "
              "viajando desde el espacio.", "y": norm(y),
              "img": C.DATOS / s["archivos"]["publicar"],
              "bars": False, "cap": f"{s['clase'].
                  capitalize()}"
              f" · elevación "
              f"{s['elev_ini']}°–{s['elev_fin']}°",
              "tag": "SSTV"})
    for m in r.get("melodias", [])[:2]:
        y = wavf(m["archivos"]["limpia_wav"])[:int(MAX
              * FS)]
        E.append({"t": f"Melodía de baliza #{m['n']} "
              f"({m['n_notas']} notas)",
              "m": "Audio limpio: solo filtro, resta de "
              "ruido y nivel.", "y": norm(y),
              "esp": norm(y), "fmax": 4000, "bars": False,
              "cap": f"{m['n_notas']} notas · "
              f"{m['alturas']} alturas distintas",
              "tag": "melodía"})
    an = (r.get("cw") or {}).get("analisis")
    if an and r.get("archivos", {}).get("cw_limpio"):
        y = wavf(r["archivos"]["cw_limpio"])[:int(MAX
              * FS)]
        E.append({"t": f"Baliza CW a {an['freq']:.0f} Hz",
              "m": "Filtro estrecho + compuerta de "
              "ruido; nada sintetizado.", "y": norm(y),
              "esp": norm(y), "fmax": 3200, "bars": True,
              "cap": "Lectura automática TENTATIVA: "
              + (an.get("texto") or "—")[:44],
              "tag": "CW"})
    for m in [m for m in (r.get("kostka") or {}).get("cw",
          []) if m.get("audio")][:2]:
        y = wavf(m["audio"])[:int(30 * FS)]
        v = m["campos"]
        letras = " ".join(f"{l}{v[c]}" for c,
            l in (("uptime_min", "U"), ("reinicios", "R"),
              ("temp_mcu_c", "T"), ("temp_pa_c", "P"))
            if c in v)
        E.append({"t": "Baliza CW de KOSTKA (OK0KST)",
              "m":
              "Solo filtro y nivel; nada sintetizado.",
              "y": norm(y), "esp": norm(y), "fmax": 3200,
              "bars": True,
              "cap": "Lectura con ayuda del formato: "
              + letras, "tag": "CW"})
    cd = sorted(r.get("cw_deriva", []),
        key=lambda g: -g.get("contraste_db", 0))[:3]
    for i, g in enumerate(cd):
        a0 = max(0.0, g["t0"] - 2)
        yf = wavf(g["archivos"]["tono_fijo_wav"])[:int(MAX
              * FS)]
        b0 = a0 + len(yf) / FS
        yo = original(a0, b0)
        if i == 0:
            E.append({"t": "CW: así llegó, con el tono "
                  "desplazándose por el Doppler",
                  "m": "Audio original del pase (sin "
                  "procesar el tono).", "y": yo,
                  "esp": yo, "fmax": 3200, "bars": False,
                  "cap": f"Tono de {g['f_ini']} a "
                  f"{g['f_fin']} Hz · ~{g['wpm']} ppm",
                  "tag": "CW"})
        E.append(
            {
              "t":
              f"CW bajado a tono fijo · tramo {g['n']}",
              "m": "Solo se desplaza la frecuencia del "
              "tono y se filtra.", "y": norm(yf),
              "esp": yo[:len(yf)], "fmax": 3200,
              "bars": True,
              "cap": "Lectura automática TENTATIVA: "
              + (g.get("texto") or "—")[:44],
              "tag": "CW"})
    tot = 0.0; out = []
    for e in E:
        d = len(e["y"]) / FS
        if tot + d > 88 and out: break
        out.append(e); tot += d + 0.5
    return out
```

### publicar\_pase

Un solo video con todos los hallazgos publicables.

```python
def publicar_pase(cid, n=1, correo_op=""):
    """UN SOLO video para Instagram con todo lo hallado
    en el audio + imagen informativa del satelite
    (con foto) + texto."""
    import shutil
    from PIL import ImageDraw, ImageFont
    from scipy.signal import stft, hilbert
    from matplotlib import cm
    from . import ficha, cw as cwm
    r = _cargar(cid)
    perfil = C.cargar_perfil()
    E = _escenas_pase(r)
    if not E:
        raise ValueError("No hay datos publicables en "
            "esta captura (SSTV, melodía o CW).")
    ind, grid = perfil["indicativo"], C.grid_publico(
        perfil)
    loc = dt.datetime.fromisoformat(r["inicio_local"])
    P = (C.PUBLICACIONES
        / f"{loc:%Y-%m-%d}_{r['nombre']}_pase_{loc:%H%M}")
    [(P / d).mkdir(parents=True, exist_ok=True)
        for d in ("01_audio", "02_imagenes",
          "03_instagram", "05_datos")]
    FS = 48000
    W, H = 1080, 1350
    X0, X1, Y0, Y1 = 60, 1020, 380, 800
    B0, B1 = 840, 1010

    def fnt(s, b=False):
        for nme in (("arialbd.ttf" if b else "arial.ttf"),
            "C:/Windows/Fonts/arial.ttf",
            "DejaVuSans.ttf"):
            try: return ImageFont.truetype(nme, s)
            except Exception: pass
        return ImageFont.load_default()

    def espec(y, fmax):
        f, t, Z = stft(y, FS, nperseg=2048,
            noverlap=2048 - 512)
        k = f <= fmax
        D = 20 * np.log10(np.abs(Z[k]) + 1e-6)
        D = np.clip((D - np.percentile(D,
                40)) / (np.percentile(D,
                99.8) - np.percentile(D, 40) + 1e-9), 0,
            1)[::-1]
        return Image.fromarray((cm.magma(D)[:, :, :3]
              * 255).astype(np.uint8)).resize((X1 - X0,
              Y1 - Y0))

    def barras(y):
        env = np.abs(hilbert(y))
        h = int(0.01 * FS)
        env = np.convolve(env, np.ones(h) / h,
            "same")[::240]
        le = 20 * np.log10(env + 1e-9)
        lo, hi = np.percentile(le, 30), np.percentile(le,
            92)
        return le > lo + 0.5 * (hi - lo)
    gap = np.zeros(int(0.5 * FS))
    A = np.concatenate([np.concatenate([e["y"], gap])
          for e in E])
    wav = (P / "01_audio"
        / f"{ind}_{r['nombre']}_pase_audio_video.wav")
    cwm.guardar_wav(A, wav)
    subprocess.run([C.FFMPEG, "-y", "-loglevel", "error",
          "-i", str(wav), "-b:a", "160k",
          str(wav.with_suffix(".mp3"))])
    salida = (P / "03_instagram" / f"{ind}_{r['nombre']}_"
        f"pase_instagram_1080x1350.mp4")
    pr = subprocess.Popen([C.FFMPEG, "-y", "-loglevel",
          "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
          "-s", f"{W}x{H}", "-r", "20", "-i", "-", "-i",
          str(wav), "-c:v", "libx264", "-pix_fmt",
          "yuv420p", "-crf", "21", "-c:a", "aac", "-b:a",
          "192k", "-shortest", "-movflags", "+faststart",
          str(salida)], stdin=subprocess.PIPE)
    ep = (r.get("paso") or {}).get("max_el",
        r.get("elev_max"))
    for k, e in enumerate(E):
        b = Image.new("RGB", (W, H), (14, 12, 18))
        d = ImageDraw.Draw(b)
        d.text((60, 50), r["nombre"],
            font=fnt(78 if len(r["nombre"]) < 14 else 58,
              True), fill=(255, 214, 120))
        d.text((60, 150), f"NORAD {r['norad']} · "
            f"{r['freq_mhz']:.3f} MHz", font=fnt(32),
            fill=(235, 235, 235))
        d.text((60, 198), f"{loc:%d-%m-%Y} {loc:%H:%M} ho"
            f"ra local · elev. máx. {float(ep):.0f}°",
            font=fnt(28), fill=(180, 180, 190))
        d.text((60, 252), f"{k + 1}/{len(E)} · " + e["t"],
            font=fnt(31 if len(e["t"]) > 44 else 35,
              True), fill=(120, 255, 160))
        d.text((60, 312), e["m"], font=fnt(26),
            fill=(200, 200, 205))
        if e.get("img"):
            im = Image.open(e["img"]).convert("RGB")
            im.thumbnail((X1 - X0, Y1 - Y0))
            b.paste(im, (X0 + (X1 - X0 - im.width) // 2,
                  Y0 + (Y1 - Y0 - im.height) // 2))
        else:
            b.paste(espec(e["esp"], e["fmax"]), (X0, Y0))
            for hz in range(500, e["fmax"],
                500 if e["fmax"] <= 3500 else 1000):
                yy = Y1 - int(hz / e["fmax"] * (Y1 - Y0))
                d.text((X0 + 6, yy - 26), f"{hz} Hz",
                    font=fnt(20), fill=(255, 255, 255))
        d.rectangle((X0, Y0, X1, Y1),
            outline=(255, 214, 120), width=2)
        bar = None
        if e["bars"]:
            bar = barras(e["y"])
            im = Image.new("RGB", (X1 - X0, B1 - B0),
                (0, 0, 0))
            dd = ImageDraw.Draw(im)
            N = len(bar)
            for i in range(N):
                if bar[i]:
                    xx = int(i / N * (X1 - X0))
                    dd.rectangle((xx, 20,
                          xx + int((X1 - X0) / N) + 1,
                          B1 - B0 - 20),
                        fill=(56, 189, 248))
            b.paste(im, (X0, B0))
            d.rectangle((X0, B0, X1, B1),
                outline=(120, 120, 130))
            d.text((X0, B1 + 6), "Envolvente del tono: "
                "cada barra = punto o raya", font=fnt(20),
                fill=(150, 150, 160))
        d.text((60, 1070), e["cap"], font=fnt(30, True),
            fill=(255, 214, 120))
        d.text((60, 1200), f"{ind} · {grid} · "
            f"{perfil.get('ciudad', '').split(',')[0]}",
            font=fnt(38, True), fill=(255, 214, 120))
        d.text((60, 1255), f"{r['estacion']['radio']} · "
            f"audio sin sintetizar"[:70], font=fnt(24),
            fill=(180, 180, 190))
        dur = len(e["y"]) / FS
        for i in range(int((dur + 0.5) * 20)):
            fr = b.copy(); dd = ImageDraw.Draw(fr)
            if not e.get("img"):
                cx = X0 + int(min(i / 20 / dur,
                      1) * (X1 - X0))
                dd.line((cx, Y0, cx, Y1),
                    fill=(120, 255, 160), width=3)
                if bar is not None:
                    dd.line((cx, B0, cx, B1),
                        fill=(120, 255, 160), width=3)
            pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait()
    ficha.crear(r, P / "02_imagenes"
        / f"ficha_{r['nombre']}_1080x1350.png")
    esp = C.DATOS / r["archivos"]["espectrograma"]
    if esp.exists():
        shutil.copy2(esp,
            P / "02_imagenes"
            / "espectrograma_pase_completo.png")
    tags = {e["tag"] for e in E}
    cd = r.get("cw_deriva") or []
    an = (r.get("cw") or {}).get("analisis")
    hallado = []
    if r.get("sstv"): hallado.append("una imagen SSTV")
    if r.get("melodias"):
        hallado.append(
            f"{len(r['melodias'])} melodía(s) de baliza")
    if cd:
        hallado.append(f"{len(cd)} tramo(s) de baliza "
            f"CW (el tono se desplaza por el Doppler)")
    if an:
        hallado.append(f"baliza CW a {an['freq']:.0f} Hz")
    kos = r.get("kostka") or {}
    km = max(kos.get("cw", []),
        key=lambda m: len(m["campos"]), default=None)
    if km:
        hallado.append("la baliza CW de KOSTKA (OK0KST)")
    if kos.get("tramas"):
        hallado.append(f"{len(kos['tramas'])} trama(s) "
            f"de telemetría AX.25")
    elif (kos.get("debil") or {}).get("rafagas"):
        hallado.append(f"{len(kos['debil']['rafagas'])} "
            f"baliza(s) 9600 de KOSTKA leída(s) con "
            f"señal débil (sin CRC verificado, por "
            f"confirmar)")
    lect = [g["texto"] for g in sorted(cd,
          key=lambda g: -g.get("contraste_db", 0))[:2]
        if g.get("texto")]
    dig = r.get("digital") or {}
    sin_dig = bool(dig) and not any(v.get("fuertes")
        for v in dig.values())
    L = [f"🛰️ {r['nombre']} desde "
        f"{perfil.get('ciudad', grid).split(',')[0]}: t"
        f"odo lo que captó mi estación, en un solo "
        f"video", "", f"El {loc:%d/%m/%Y} a las "
        f"{loc:%H:%M} (hora local) capté a "
        f"{r['nombre']} en {r['freq_mhz']:.3f} MHz con "
        f"{r['estacion']['radio']} y "
        f"{r['estacion']['antena']}, en un pase de "
        f"unos {float(ep):.0f}° de elevación. 📡", "",
        f"En este audio encontré: {', '.join(hallado)}. "
        f"🔊 Sube el volumen: el video muestra cada "
        f"hallazgo con su espectrograma"
        + (", y el morse con el tono bajado a "
          "frecuencia fija para oír los puntos y rayas."
          if (cd or an) else ".")]
    if lect:
        L += ["", "🔢 Lectura automática, tentativa: "
            + " / ".join(lect)]
    if km and km["campos"]:
        L += ["", "🔢 Lo que dice la baliza (lectura con "
            "ayuda del formato):"]
        L += [f"• {t}: {km['campos'][c]}{u}" + (""
              if km["detalle"][c]["literales"]
              else " (dudoso)") for c, t,
            u in (("uptime_min", "Tiempo encendido",
                " min"),
              ("reinicios", "Reinicios del radio", ""),
              ("temp_mcu_c",
                "Temperatura del microcontrolador",
                " °C"), ("temp_pa_c",
                "Temperatura del amplificador", " °C"))
            if c in km["campos"]]
    if sin_dig:
        L += ["", "❌ No encontré tramas digitales "
            "fiables en este audio."]
    L += ["", "📊 La imagen informativa trae la foto del "
        "satélite, su órbita, lo que transmite y la "
        "geometría de este pase.", "", "📻 Análisis con "
        "software propio en Python. Audio: solo "
        "recorte, filtro, cambio de frecuencia del "
        "tono y nivel; nada sintetizado.", "",
        f"73 de {ind} · {grid}", "", f"#hamradio #amateur"
        f"radio #radioaficion #satelites #cubesat "
        f"#{ind} #"
        f"{r['nombre'].replace('-', '').replace(' ', '')}"
        + (" #CW #morse" if "CW" in tags else "")
        + (" #SSTV" if "SSTV" in tags else "")]
    (P / "03_instagram" /
        "texto_publicacion_instagram.txt").write_text(
        "\n".join(L) + "\n\nANTES DE PUBLICAR: las "
        "lecturas de morse son automáticas y "
        "tentativas; verifícalas de oído.\n",
        encoding="utf-8")
    _sha(P)
    return str(P.relative_to(C.DATOS)).replace("\\", "/")
```

## radiopases/ficha.py

Imagen informativa del satélite y del pase.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Imagen informativa del satelite (1080x1350) con su
fotografia (SatNOGS DB, con cache local), datos de
orbita, transmisores, geometria del pase y lo que se
recibio en el audio. Se genera sola al analizar y se
puede rehacer al publicar."""
import datetime as dt, math, urllib.request
from pathlib import Path
import ephem
from PIL import Image, ImageDraw, ImageFont
from . import config as C, sat

BG = (14, 12, 18)
AC = (56, 189, 248)
OR = (255, 214, 120)
FG = (235, 235, 240)
MU = (150, 150, 165)
AM = (251, 191, 36)
MEDIA = ("https://db-satnogs.freetls.fastly.net/media/",
    "https://db.satnogs.org/media/")
PAISES = {"JP": "Japón", "CZ": "Chequia", "US": "EE. UU.",
    "DE": "Alemania", "CO": "Colombia", "FR": "Francia",
    "IN": "India", "CN": "China", "RU": "Rusia",
    "GB": "Reino Unido", "IT": "Italia", "ES": "España",
    "BR": "Brasil", "AR": "Argentina", "CA": "Canadá",
    "NL": "Países Bajos", "KR": "Corea del Sur",
    "TH": "Tailandia", "VN": "Vietnam", "AU": "Australia",
    "MX": "México", "PE": "Perú", "CL": "Chile",
    "EC": "Ecuador", "TR": "Turquía", "UA": "Ucrania",
    "PL": "Polonia", "TW": "Taiwán"}
```

### \_fnt

Carga una fuente tipográfica disponible.

```python
def _fnt(s, b=False):
    for n in (("arialbd.ttf" if b else "arial.ttf"),
        "C:/Windows/Fonts/arialbd.ttf" if b
        else "C:/Windows/Fonts/arial.ttf",
        "DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"):
        try: return ImageFont.truetype(n, s)
        except Exception: pass
    return ImageFont.load_default()
```

### foto

Fotografía de SatNOGS con caché local.

```python
def foto(s):
    """Ruta local de la fotografia del satelite (la
    descarga una vez de SatNOGS DB). None si no hay
    o no hay conexion."""
    rel = (s.get("image") or "").strip()
    if not rel: return None
    d = C.REFS / "imagenes"
    d.mkdir(parents=True, exist_ok=True)
    p = d / Path(rel).name
    if p.exists() and p.stat().st_size > 1000: return p
    for base in MEDIA:
        try:
            datos = urllib.request.urlopen(
                urllib.request.Request(base + rel,
                  headers={
                    "User-Agent": "RadioPases/1.0"}),
                timeout=30).read()
            if len(datos) > 1000:
                p.write_bytes(datos)
                return p
        except Exception: pass
    return None
```

### orbita

Tipo de órbita, altura, periodo y época a partir del TLE.

```python
def orbita(tle):
    """Datos de orbita a partir del TLE: inclinacion,
    altura media, periodo, vueltas/dia,
    excentricidad."""
    try:
        l2 = tle[2]
        inc = float(l2[8:16])
        exc = float("0." + l2[26:33].strip())
        n = float(l2[52:63])
        a = (398600.4418
            / (n * 2 * math.pi / 86400) ** 2) ** (1 / 3)
        alt = a - 6378.137
        tipo = ("Heliosíncrona" if 96.5 <= inc <= 99.5
            and alt < 1500 else ("Ecuatorial" if inc < 10
              else ("Polar" if inc > 85
                else "Inclinada")))
        ep = l2 and tle[1][18:32].strip()
        yy = int(ep[:2])
        dia = float(ep[2:])
        anio = 2000 + yy if yy < 57 else 1900 + yy
        fecha = (dt.datetime(anio, 1,
              1) + dt.timedelta(days=dia - 1)).strftime(
            "%d-%b-%Y").lower()
        return {"tipo": tipo, "inc": inc, "alt_km": alt,
            "periodo_min": 1440 / n, "vueltas": n,
            "exc": exc, "epoca": fecha}
    except Exception:
        return None
```

### \_pie\_foto

Dibuja el recuadro de la foto o su aviso.

```python
def _pie_foto(im, d, caja, ruta, nombre):
    x0, y0, x1, y1 = caja
    d.rounded_rectangle(caja, 14, fill=(24, 22, 32),
        outline=(60, 60, 80), width=2)
    if ruta:
        try:
            f = Image.open(ruta).convert("RGBA")
            f.thumbnail((x1 - x0 - 20, y1 - y0 - 20))
            fondo = Image.new("RGBA", f.size,
                (24, 22, 32, 255))
            fondo.alpha_composite(f)
            im.paste(fondo.convert("RGB"),
                (x0 + (x1 - x0 - f.width) // 2,
                  y0 + (y1 - y0 - f.height) // 2))
            return True
        except Exception: pass
    d.text(((x0 + x1) // 2, (y0 + y1) // 2 - 14), nombre,
        font=_fnt(40, True), fill=OR, anchor="mm")
    d.text(((x0 + x1) // 2, (y0 + y1) // 2 + 30),
        "sin fotografía en SatNOGS (o sin conexión)",
        font=_fnt(22), fill=MU, anchor="mm")
    return False
```

### \_recibido

Filas con lo recibido en el audio.

```python
def _recibido(r):
    """Filas (clave, valor, color) con lo que se
    recibio de verdad en el audio."""
    F = []
    if r.get("sstv"):
        F.append(("SSTV",
              f"{len(r['sstv'])} imagen(es): "
              + ", ".join(f"{s['lineas_ok']}/240 líneas"
                for s in r["sstv"][:3]), FG))
    if r.get("melodias"):
        F.append(("Melodía de baliza", f"{len(
            r['melodias'])}"
              f" secuencia(s) · "
              f"{r['melodias'][0]['n_notas']} notas", FG))
    cd = r.get("cw_deriva") or []
    km = max((r.get("kostka") or {}).get("cw", []),
        key=lambda m: len(m["campos"]), default=None)
    if km and km["campos"]:
        v = km["campos"]
        dudoso = {c for c,
            d in km["detalle"].items()
            if not d["literales"]}
        def junta(lista):
            return " · ".join(f"{t} {v[c]}{u}" + (" (?)"
                  if c in dudoso else "") for c, t,
                u in lista if c in v)
        a = junta((("uptime_min", "encendido", " min"),
              ("reinicios", "reinicios", "")))
        t = junta((("temp_mcu_c", "MCU", " °C"),
              ("temp_pa_c", "amplificador", " °C")))
        if a: F.append(("Baliza CW", a, FG))
        if t: F.append(("Temperaturas", t, FG))
        F.append(("Lectura",
              "con ayuda del formato" + (" · (?) = dudoso"
                if dudoso & set(v) else ""), MU))
    frames = (r.get("kostka") or {}).get("tramas") or []
    if frames:
        F.append(("Telemetría 9k6", f"{len(frames)} trama"
              f"(s) AX.25 con CRC correcto", FG))
    debiles = ((r.get("kostka") or {}).get("debil")
        or {}).get("rafagas") or []
    if debiles:
        F.append(("Telemetría 9k6", f"{len(debiles)} bali"
              f"za(s) · sin CRC verificado", AM))
        u = {c["indice"]: c for c in debiles[0]["campos"]
            if c["confianza"] == "firme"}
        if debiles[0][
            "tipo"] == "U" and 5 in u and 7 in u:
            F.append(("Por confirmar", f"MCU "
                  f"{u[5]['mostrado']} °C · amplificado"
                  f"r {u[7]['mostrado']} °C", FG))
    if cd:
        (F.append(("CW (tono con deriva)", f"{len(cd)} tr"
                f"amo(s) · "
                f"{min(g['t0'] for g in cd):.0f}–"
                f"{max(g['t1'] for g in cd):.0f} s · "
                f"~{cd[0].get('wpm') or '?'} ppm", FG)))
        F.append(("Lectura",
              "tentativa, automática: " + (max(cd,
                  key=lambda g: g.get("contraste_db",
                    0)).get("texto") or "—")[:34], MU))
    elif (r.get("cw") or {}).get("analisis"):
        F.append(("CW",
              "analizado a %.0f Hz · lectura tentativa" %
              r["cw"]["analisis"]["freq"], FG))
    dig = r.get("digital") or {}
    if dig:
        fuertes = sum(len(v.get("fuertes", []))
            for v in dig.values())
        F.append(("Digital (AX.25…)",
              f"{fuertes} trama(s) fiable(s)" if fuertes
              else "no detectado (0 tramas)",
              FG if fuertes else AM))
    if not F:
        F.append(("Resultado",
              r.get("veredicto", "sin resultados"), AM))
    return F[:5]
```

### crear

Compone la ficha PNG.

```python
def crear(r, destino):
    """r = resultado.json de la captura. Devuelve la
    ruta del PNG."""
    perfil = C.cargar_perfil()
    s, txs, tle = sat.buscar_satelite(int(r["norad"]))
    im = Image.new("RGB", (1080, 1350), BG)
    d = ImageDraw.Draw(im)
    nombre = s.get("name") or r["nombre"]
    otros = [n.strip() for n in (s.get("names")
          or "").split(",") if n.strip()]
    d.text((60, 36), nombre,
        font=_fnt(70 if len(nombre) < 18 else 54, True),
        fill=OR)
    d.text((60, 122), "Ficha del satélite y de este pase",
        font=_fnt(28), fill=MU)
    _pie_foto(im, d, (60, 168, 1020, 380), foto(s),
        nombre)
    y = [402]

    def sec(t):
        y[0] += 6
        d.text((60, y[0]), t.upper(), font=_fnt(22, True),
            fill=AC)
        d.line((60, y[0] + 30, 1020, y[0] + 30),
            fill=(60, 60, 80), width=2)
        y[0] += 40

    def row(k, v, col=FG):
        d.text((60, y[0]), k, font=_fnt(23), fill=MU)
        d.text((350, y[0]), str(v)[:52],
            font=_fnt(25, True), fill=col)
        y[0] += 34
    sec("Identidad")
    row("Nombres", " · ".join([nombre] + otros)[:50])
    row("NORAD", s.get("norad_cat_id"))
    pais = ", ".join(PAISES.get(c,
          c) for c in (s.get("countries")
          or "").split(",") if c) or "—"
    op = s.get("operator")
    web = (s.get("website") or "").split("//")[-1].split(
        "/")[0]
    row("País / origen",
        pais + (f" · {op}" if op and op != "None" else "")
        + (f" ({web})" if web else ""))
    row("Lanzamiento", (s.get("launched") or "—")[:10])
    row("Estado", {"alive": "Activo",
          "in orbit": "En órbita",
          "re-entered": "Reentró",
          "dead": "Inactivo"}.get(s.get("status"),
          s.get("status") or "—"))
    o = orbita(tle) if tle else None
    sec("Órbita" + (f" (TLE del {o['epoca']})" if o
          else ""))
    if o:
        row("Tipo",
            f"{o['tipo']} · inclinación {o['inc']:.2f}°")
        row("Altura y periodo", f"≈ {o['alt_km']:.0f} km "
            f"· {o['periodo_min']:.1f} min · "
            f"{o['vueltas']:.2f} vueltas/día")
    else: row("Órbita", "sin TLE disponible", AM)
    sec("Qué transmite (SatNOGS)"); vistos = []
    for t in sorted(txs,
        key=lambda t: (t.get("status") != "active",
          t["downlink_low"])):
        k = f"{t['downlink_low'] / 1e6:.3f} MHz"
        v = f"{t.get('mode') or '?'}" + (
            f" {t['baud']:.0f} baud" if t.get("baud")
            else "")
        if (k, v) not in vistos: vistos.append((k, v))
    for k, v in vistos[:3]: row(k, v)
    if len(vistos) > 3:
        row("…",
            f"y {len(vistos) - 3} transmisor(es) más")
    if not vistos: row("Transmisores", "no listados", AM)
    loc = dt.datetime.fromisoformat(r["inicio_local"])
    utc = dt.datetime.fromisoformat(r["inicio_utc"])
    off = loc - utc
    p = r.get("paso") or {}
    sec(f"Este pase · {loc:%d-%m-%Y}")
    def hl(iso):
        u = dt.datetime.fromisoformat(iso)
        return (f"{u + off:%H:%M:%S} local · "
            f"{u:%H:%M:%S} UTC")
    if p.get("aos"):
        row("Salida (AOS)", hl(p["aos"]))
        row("Culminación", f"{(dt.datetime.fromisoformat(
            p['tca']) + off):%H:%M:%S}"
            f" local · elev. {p['max_el']:.1f}°")
        row("Puesta (LOS)", hl(p["los"]))
    else: row("Elevación máx.", f"{r.get('elev_max')}°")
    tab = r.get("orbita") or []
    if tab:
        row("Doppler", f"{tab[0]['doppler_khz']:+.1f} kHz"
            f" → {tab[-1]['doppler_khz']:+.1f} kHz")
    row("Grabación", f"{loc:%H:%M:%S} local · "
        f"{r['niveles']['duracion_s'] // 60:.0f} min "
        f"{r['niveles']['duracion_s'] % 60:.0f} s")
    sec("Qué emitió, según lo recibido")
    for k, v, col in _recibido(r): row(k, v, col)
    d.text((60, 1284), f"{perfil['indicativo']} · "
        f"{C.grid_publico(perfil)} · "
        f"{perfil.get('ciudad', '').split(',')[0]}",
        font=_fnt(30, True), fill=OR)
    d.text((60, 1322), "Datos: SatNOGS DB (foto y "
        "transmisores), TLE y análisis propio."
        + (" Lecturas CW tentativas."
          if (r.get("kostka") or {}).get("cw")
          or r.get("cw_deriva")
          or (r.get("cw") or {}).get("analisis") else ""),
        font=_fnt(19), fill=MU)
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    im.save(destino)
    return destino
```

# Licencia y créditos

«Las Leyes de la Evidencia» — Crónica de cómo se construyó RadioPases. Publicado por MikeyTap en https://github.com/MikeyTap/Libros (2026).

El texto, los esquemas y las portadas se comparten con la licencia Creative Commons Atribución-CompartirIgual 4.0 Internacional (CC BY-SA 4.0). Puedes copiarlo, redistribuirlo, traducirlo y adaptarlo, incluso con fines comerciales, si citas la fuente, indicas los cambios y compartes tu versión con la misma licencia. Resumen: https://creativecommons.org/licenses/by-sa/4.0/deed.es — Texto legal: https://creativecommons.org/licenses/by-sa/4.0/legalcode.es

El código y el pseudocódigo se distribuyen bajo la Licencia Pública General de GNU, versión 3 o posterior (GPL-3.0-or-later): https://www.gnu.org/licenses/gpl-3.0.html. El código de RadioPases lleva una atribución de origen que debes conservar; está en https://github.com/MikeyTap/Libros/blob/main/LICENCIA.md.

Se elaboró con asistencia de inteligencia artificial. La licencia se aplica en la medida en que la ley reconozca derechos sobre cada parte.

Los nombres de satélites, programas, productos y entidades pertenecen a sus titulares. Mencionarlos no implica relación ni respaldo.

Se ofrece tal cual, SIN NINGUNA GARANTÍA. Puede contener errores. Si crees que algo vulnera tus derechos o está mal, abre un aviso en https://github.com/MikeyTap/Libros/issues.
