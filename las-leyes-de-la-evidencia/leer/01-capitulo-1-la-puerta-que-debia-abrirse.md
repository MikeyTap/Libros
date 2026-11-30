[← Anterior](00-indice-general.md) · [Índice](README.md) · [Siguiente →](02-capitulo-2-la-memoria-de-la-estacion.md)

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

---

[← Anterior](00-indice-general.md) · [Índice](README.md) · [Siguiente →](02-capitulo-2-la-memoria-de-la-estacion.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
