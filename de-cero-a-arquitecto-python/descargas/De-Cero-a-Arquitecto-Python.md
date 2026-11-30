# De Cero a Arquitecto

## Cómo leer este libro

Este libro enseña Python construyendo una aplicación real: **RadioPases**. Es una app local que analiza grabaciones de satélites de radioaficionado y dice qué se recibió y con cuánta certeza.

Vas a ver las herramientas, las matemáticas, la lógica, los algoritmos y el orden en que se construyó, con sus errores incluidos.

Cada sección técnica tiene seis partes: concepto intuitivo, fundamento, esquema, código Python comentado, traza y reto con solución.

### Qué es real y qué es didáctico

El código del libro es una **versión corta** de las ideas de la app. Cabe en una pantalla pequeña y se entiende solo. La app real es más larga porque prueba muchas variantes y protege más casos.

Cada traza es la salida que produjo Python al ejecutar ese código. Los programas se ejecutaron al armar el libro. Cuando una sección dice «en la app», nombra el archivo y la función donde vive la versión completa.

Las señales de los ejemplos son **sintéticas**: las fabrica el propio código. Así conoces la respuesta correcta y puedes comprobar tu algoritmo. Una señal real es mucho más sucia.

### Cómo ejecutar los ejemplos

Dentro de una sección, el código de la solución continúa el programa principal. Copia ambos en un mismo archivo, en ese orden. Cada sección empieza de cero: no depende de las anteriores.

Ejecútalos con el Python de radioconda, dentro de una **carpeta nueva y vacía**: algunos crean archivos y carpetas de práctica, y uno borra su propia carpeta de demostración.

Para copiar y pegar usa una computadora. El lector sirve para estudiar; la computadora, para experimentar.

### El orden de los módulos

- 1: las herramientas y Python desde cero.
- 2: las matemáticas de una señal.
- 3: el tiempo y la órbita.
- 4: algoritmos para lo que se oye.
- 5: algoritmos para los bits.
- 6: la aplicación completa.
- 7: cómo la construimos, paso a paso.

Si ya programas, hojea el módulo 1 y entra por el 2.

# Módulo 1: Las herramientas y Python

## 1.1 El problema que resolvimos

### Concepto intuitivo

Un satélite pasa sobre ti durante unos minutos. Grabas lo que sale del receptor. Después quedan preguntas: ¿se oyó el satélite?, ¿qué transmitió?, ¿puedo demostrarlo?

Responder a mano exige varios programas y mucha paciencia. RadioPases junta esos pasos: subes una grabación y recibes un veredicto, con las figuras, los audios y los datos.

### Fundamento

Toda aplicación se puede describir como **entrada, proceso y salida**. Entrada: la grabación, el satélite y la frecuencia. Proceso: órbita y búsqueda de señales. Salida: veredicto y evidencia.

La regla más importante no es técnica: **no afirmar más de lo que se puede demostrar**. Esa regla decidió nombres, colores, avisos y pruebas.

### Esquema

```text
 ENTRADA           PROCESO            SALIDA
 +----------+   +-------------+   +----------+
 | grabacion|   | orbita      |   | veredicto|
 | satelite |-->| decodificar |-->| figuras  |
 | sintonia |   | comprobar   |   | informe  |
 +----------+   +-------------+   +----------+
```

### Código Python

```python
# Una captura descrita como diccionario
captura = {
    "satelite": "ISS",        # quien pasaba
    "mhz": 145.8,           # que se sintonizo
    "duracion_s": 600,        # diez minutos
}

# Recorre cada dato y lo muestra
for clave, valor in captura.items():
    print(f"{clave:11} {valor}")  # alineado
```

### Traza

```text
satelite    ISS
mhz         145.8
duracion_s  600
```

`print` muestra texto. La `f` antes de las comillas permite meter variables entre llaves. El `:11` reserva once columnas.

### Reto

Añade el dato `modo` con el valor `"SSTV"` y muestra cuántos datos tiene la captura.

### Solución

```python
captura["modo"] = "SSTV"   # clave nueva
print(len(captura))        # cuenta claves
```

Salida:

```text
4
```

## 1.2 La caja de herramientas

### Concepto intuitivo

Nadie construye todo desde cero. Elegimos herramientas que ya resuelven problemas difíciles y escribimos solo lo que las une y lo que faltaba.

### Fundamento

El lenguaje es **Python**. Lo instalamos con **radioconda**, una distribución para radio que trae Python y muchas bibliotecas ya compatibles entre sí.

- **NumPy**: operaciones sobre millones de números a la vez.
- **SciPy**: filtros, transformadas y señales.
- **PyEphem**: dónde está un satélite.
- **Matplotlib**: gráficas y espectrogramas.
- **Pillow**: imágenes y fichas.

Programas externos, que Python ejecuta:

- **FFmpeg**: lee casi cualquier audio, filtra y crea video.
- **GNU Radio** y **gr-satellites**: decodificadores de satélites.
- **Edge** o **Chrome**: convierten un informe HTML en PDF.

Datos y web:

- **SatNOGS DB**: lista pública de satélites, transmisores y órbitas.
- **HTML, CSS y JavaScript** sin librerías: la interfaz.
- **Git** y **GitHub**: historial y copia del código.

También usamos un **asistente de inteligencia artificial** para escribir y revisar código. Lo explico en el módulo 7, junto con los controles que hicieron falta.

### Esquema

```text
 +------------------------------------+
 | Navegador: HTML + CSS + JavaScript |
 +------------------------------------+
 | Python: servidor y algoritmos      |
 +----------+-----------+-------------+
 | NumPy    | PyEphem   | Matplotlib  |
 | SciPy    |           | Pillow      |
 +----------+-----------+-------------+
 | FFmpeg   | gr-satellites | Edge    |
 +----------+---------------+---------+
```

### Código Python

```python
import importlib  # importa por nombre

# bibliotecas que necesita la app
NECESARIAS = ["numpy", "scipy", "ephem",
              "matplotlib", "PIL"]

# prueba una por una
for nombre in NECESARIAS:
    try:
        importlib.import_module(nombre)
        estado = "ok"           # se importo
    except ImportError:
        estado = "FALTA"        # no esta
    print(f"{nombre:12} {estado}")
```

### Traza

```text
numpy        ok
scipy        ok
ephem        ok
matplotlib   ok
PIL          ok
```

Esa es la salida del equipo donde se armó el libro. En otro equipo puede aparecer `FALTA`, y ya sabrías qué instalar.

### Reto

Haz que el programa avise al final cuántas faltan, usando una lista por comprensión.

### Solución

```python
from importlib.util import find_spec  # busca

faltan = [n for n in NECESARIAS    # recorre
          if find_spec(n) is None]  # no esta
print("faltan:", len(faltan))      # total
```

Salida:

```text
faltan: 0
```

## 1.3 Instalar y ejecutar

### Concepto intuitivo

Un programa que solo funciona cuando lo arranca su autor no está terminado. Por eso la app se abre con doble clic en un archivo.

### Fundamento

En Windows, `INICIAR.bat` busca el Python de radioconda y ejecuta `run.py`. Ese archivo llama a la función `server.main`, que arranca un servidor en tu propio equipo y abre el navegador.

La dirección `127.0.0.1` significa «esta misma computadora». Nadie de la red puede entrar. La app solo se ha probado en Windows.

Para ver qué Python estás usando, pregunta al propio Python:

```text
python -c "import sys; print(sys.executable)"
```

### Esquema

```text
 doble clic
     |
     v
 INICIAR.bat --> busca radioconda
     |
     v
 run.py ------> server.main()
     |
     v
 navegador ---> http://127.0.0.1:8765
```

### Código Python

```python
from pathlib import Path  # rutas portables

def primera_que_exista(rutas):
    """Devuelve la primera ruta real."""
    for r in rutas:              # en orden
        if Path(r).exists():     # esta ahi?
            return r             # sale ya
    return None                  # ninguna

# preparamos un archivo de mentira
Path("motor.txt").write_text("hola")
candidatas = ["no_esta.txt", "motor.txt"]
print(primera_que_exista(candidatas))
print(primera_que_exista(["x.txt"]))
```

### Traza

```text
motor.txt
None
```

La app usa esta idea en `config._buscar`: primero pregunta al sistema y luego revisa las carpetas habituales de radioconda para hallar FFmpeg y gr_satellites.

### Reto

Escribe la función en una sola línea con `next`.

### Solución

```python
def primera(rutas):          # misma idea
    # next toma el primero que cumple
    return next((r for r in rutas
                 if Path(r).exists()), None)

print(primera(candidatas))   # prueba
```

Salida:

```text
motor.txt
```

## 1.4 Variables, tipos y unidades

### Concepto intuitivo

Una variable es una etiqueta puesta sobre un valor. El nombre debe decir qué es y, si es una medida, en qué unidad está.

### Fundamento

Los tipos básicos son `int` (entero), `float` (decimal), `str` (texto), `bool` (verdadero o falso) y `None` (nada).

En la app los nombres llevan la unidad: `dur_s` en segundos, `f_sat_hz` en hertzios, `dist_km` en kilómetros. Confundir kHz con Hz es un error de mil veces que Python no detecta.

### Esquema

```text
  nombre          valor        tipo
  mhz      --->   145.8        float
  fs       --->   48000        int
  nombre   --->   "ISS"        str
  visible  --->   True         bool
  tramas   --->   None         NoneType
```

### Código Python

```python
mhz = 145.8                  # decimal
fs = 48000                   # entero
dur_s = 600                  # segundos

hz = mhz * 1_000_000         # a hertzios
muestras = fs * dur_s        # cuantas hay
mb = muestras * 2 / 1e6      # 2 bytes c/u

print(f"{hz:.0f} Hz")        # sin decimales
print(f"{muestras:,} muestras")
print(f"{mb:.1f} MB")
print(type(mhz).__name__, type(fs).__name__)
```

### Traza

```text
145800000 Hz
28,800,000 muestras
57.6 MB
float int
```

Diez minutos de audio son casi veintinueve millones de números. Por eso, desde el módulo 2, usaremos NumPy.

### Reto

Un IQ guarda dos números de 2 bytes por muestra. ¿Cuántos MB ocupan esos mismos diez minutos?

### Solución

```python
mb_iq = muestras * 2 * 2 / 1e6  # I y Q
print(f"{mb_iq:.1f} MB")        # el doble
```

Salida:

```text
115.2 MB
```

## 1.5 Listas y diccionarios

### Concepto intuitivo

Una lista es una fila ordenada. Un diccionario es una agenda: buscas por nombre y no por posición.

### Fundamento

La lista usa índices desde cero. El diccionario relaciona una **clave** con un **valor**. Casi todos los resultados de la app son diccionarios dentro de listas, porque así se convierten directo a JSON.

Una **comprensión** crea una lista en una línea: qué quiero, de dónde sale y qué condición cumple.

### Esquema

```text
 pases = [  {..},   {..},   {..}  ]
 indice      0       1       2
             |
             v
         { "sat" : "ISS",
           "ok"  : True  }
```

### Código Python

```python
pases = [                       # lista de
    {"sat": "A", "tramas": 0},  # diccionarios
    {"sat": "B", "tramas": 12},
    {"sat": "C", "tramas": 3},
]

# solo los que dieron resultado
utiles = [p for p in pases if p["tramas"]]

# ordena de mayor a menor
utiles.sort(key=lambda p: -p["tramas"])

for puesto, p in enumerate(utiles, 1):
    print(puesto, p["sat"], p["tramas"])

total = sum(p["tramas"] for p in pases)
print("total", total)
```

### Traza

```text
1 B 12
2 C 3
total 15
```

El `0` cuenta como falso, así que `if p["tramas"]` descarta el pase vacío. `lambda` es una función pequeña sin nombre.

### Reto

Crea un diccionario que relacione cada satélite con su número de tramas.

### Solución

```python
por_sat = {p["sat"]: p["tramas"]  # par
           for p in pases}        # origen
print(por_sat)                    # agenda
```

Salida:

```text
{'A': 0, 'B': 12, 'C': 3}
```

## 1.6 Decisiones y repeticiones

### Concepto intuitivo

Un programa decide con `if` y repite con `for` o `while`. La lógica de la app es, en gran parte, una lista ordenada de preguntas.

### Fundamento

Las condiciones se combinan con `and`, `or` y `not`. En una cadena `if / elif / else` gana **la primera** que se cumple. Por eso el orden es parte de la lógica: lo más seguro va arriba.

### Esquema

```text
 tramas con CRC? --si--> "TELEMETRIA"
      | no
      v
 imagen?         --si--> "IMAGEN"
      | no
      v
 tono?           --si--> "INDICIOS"
      | no
      v
 "SIN RESULTADOS"
```

### Código Python

```python
def veredicto(tramas, imagen, tono):
    if tramas > 0:             # prueba fuerte
        return "TELEMETRIA"
    elif imagen:               # visible
        return "IMAGEN"
    elif tono:                 # solo pista
        return "INDICIOS"
    return "SIN RESULTADOS"    # nada

casos = [(3, False, True),
         (0, True, True),
         (0, False, True),
         (0, False, False)]

for c in casos:                # cada caso
    print(c, veredicto(*c))    # * reparte
```

### Traza

```text
(3, False, True) TELEMETRIA
(0, True, True) IMAGEN
(0, False, True) INDICIOS
(0, False, False) SIN RESULTADOS
```

Devolver con `return` termina la función. El primer caso tiene tramas y tono, pero solo informa lo más fuerte.

### Reto

Reescribe la decisión como una tabla de reglas: una lista de pares condición y texto.

### Solución

```python
def con_tabla(t, i, o):          # datos
    reglas = [(t > 0, "TELEMETRIA"),
              (i, "IMAGEN"),
              (o, "INDICIOS")]   # en orden
    # primer texto con condicion cierta
    return next((s for c, s in reglas if c),
                "SIN RESULTADOS")

# ambas versiones deben coincidir
print(all(veredicto(*c) == con_tabla(*c)
          for c in casos))
```

Salida:

```text
True
```

## 1.7 Funciones

### Concepto intuitivo

Una función es una receta con nombre. Recibe ingredientes, hace una sola cosa y entrega un resultado.

### Fundamento

Una buena función se puede probar aislada: con la misma entrada da la misma salida. Los **valores por defecto** permiten ajustar sin obligar a escribir todo.

La *docstring*, el texto entre triples comillas, explica qué hace. En la app, muchas explican también **por qué** existe cada regla.

### Esquema

```text
            +-------------------+
 x, k=2 --->| def escalar(x, k) |---> x*k
            +-------------------+
  entrada      una sola tarea       salida
```

### Código Python

```python
def semitonos(f_a, f_b):
    """Distancia musical entre dos tonos."""
    import math                  # logaritmo
    return 12 * math.log2(f_b / f_a)

def es_amplio(notas, minimo=4.5):
    """Recorre suficientes semitonos?"""
    r = semitonos(min(notas), max(notas))
    return r >= minimo, round(r, 1)

print(es_amplio([392, 440, 523]))
print(es_amplio([700, 705, 712]))
print(es_amplio([700, 705, 712], 0.2))
```

### Traza

```text
(True, 5.0)
(False, 0.3)
(True, 0.3)
```

La función devuelve dos valores a la vez: una **tupla**. La app usa el umbral de 4,5 semitonos para no llamar melodía a un tono que solo deriva (`melodia._artefacto`).

### Reto

Escribe `octavas(f_a, f_b)` reutilizando `semitonos`.

### Solución

```python
def octavas(f_a, f_b):             # reusa
    return semitonos(f_a, f_b) / 12

print(octavas(440, 1760))          # prueba
```

Salida:

```text
2.0
```

## 1.8 Archivos, rutas y JSON

### Concepto intuitivo

Lo que vive en memoria se pierde al cerrar. Un archivo permanece. JSON es una forma de escribir diccionarios y listas como texto.

### Fundamento

RadioPases **no usa base de datos**. Cada captura es una carpeta y su resultado es un archivo `resultado.json`. Se puede leer, copiar y borrar con el explorador de archivos.

`pathlib.Path` une rutas con el signo `/` y funciona igual en cualquier sistema. Indicar `utf-8` evita acentos rotos.

### Esquema

```text
 datos/
   capturas/
     2030-01-01_1200_ISS/
       resultado.json   <- la verdad
       resumen.md
       figuras...
   perfil.json
```

### Código Python

```python
import json                   # texto <-> datos
from pathlib import Path

carpeta = Path("capturas") / "demo"
carpeta.mkdir(parents=True,     # crea todo
              exist_ok=True)    # sin quejarse

res = {"satelite": "ISS", "tramas": 0,
       "avisos": ["sin senal"]}

destino = carpeta / "resultado.json"
destino.write_text(json.dumps(res),
                   encoding="utf-8")

leido = json.loads(destino.read_text(
    encoding="utf-8"))
print(destino.as_posix())
print(leido["avisos"][0])
print(leido == res)             # ida y vuelta
```

### Traza

```text
capturas/demo/resultado.json
sin senal
True
```

### Reto

Reemplaza el archivo de forma segura: escribe en uno temporal y renómbralo encima. Si el programa se corta, el original sigue entero.

### Solución

```python
import os                          # sistema

temp = carpeta / "resultado.parte"  # borrador
temp.write_text('{"tramas": 1}',
                encoding="utf-8")
os.replace(temp, destino)          # un paso
print(destino.read_text())         # nuevo
```

Salida:

```text
{"tramas": 1}
```

La app usa este truco al guardar las notas de una captura.

## 1.9 Errores que no tumban todo

### Concepto intuitivo

Algo va a fallar: un archivo raro, la red, un programa ausente. La pregunta es qué debe seguir funcionando.

### Fundamento

`raise` lanza un error con un mensaje. `try / except` lo atrapa. En la app, varias etapas **opcionales** están protegidas: si fallan, se anota en el registro y el análisis continúa.

Atrapar no es callar. Un error escondido se confunde con «no había señal». Es un límite conocido de la decodificación genérica de la app: un fallo del programa externo se ve igual que cero tramas.

### Esquema

```text
 etapa A  --ok-->  etapa B (opcional) --+
                      |  falla          |
                      v                 v
                  anota aviso ----> etapa C
```

### Código Python

```python
def melodias(audio):
    if not audio:                   # vacio
        raise ValueError("sin audio")
    return len(audio)

def espectro(audio):
    return "figura creada"          # simple

def analizar(audio):
    res = {"avisos": []}            # reporte
    try:
        res["melodias"] = melodias(audio)
    except ValueError as e:         # esperado
        res["avisos"].append(str(e))
    res["figura"] = espectro(audio)
    return res

for audio in ([1, 2, 3], []):      # 2 casos
    for k, v in analizar(audio).items():
        print(k, "=", v)           # por clave
    print("-" * 20)                # separa
```

### Traza

```text
avisos = []
melodias = 3
figura = figura creada
--------------------
avisos = ['sin audio']
figura = figura creada
--------------------
```

Atrapamos `ValueError` y no cualquier cosa. Si hubiera un error de programación distinto, queremos verlo.

### Reto

Haz una función `etapa(res, nombre, fn, dato)` que proteja cualquier paso.

### Solución

```python
def etapa(res, nombre, fn, dato):
    try:                        # intenta
        res[nombre] = fn(dato)
    except Exception as e:      # registra
        res["avisos"].append(
            f"{nombre}: {e}")

r = {"avisos": []}              # vacio
etapa(r, "melodias", melodias, [])
print(r)                        # aviso claro
```

Salida:

```text
{'avisos': ['melodias: sin audio']}
```

## 1.10 Módulos y paquetes

### Concepto intuitivo

Cuando un archivo crece demasiado, se parte por responsabilidades. Cada parte tiene un nombre que dice qué hace.

### Fundamento

Un **módulo** es un archivo `.py`. Un **paquete** es una carpeta de módulos. La app es el paquete `radiopases`.

- `server.py`: la web local.
- `analyze.py`: dirige el análisis.
- `config.py`: rutas y perfil.
- `audio.py` y `sat.py`: sonido y órbita.
- `sstv.py`, `cw.py`, `cwglide.py`: lo que se oye.
- `melodia.py` y `fm_ventanas.py`: tonos y FM.
- `kostka.py`, `funcube.py`, `tmicrosat.py`: bits.
- `informe.py`, `publish.py`: salidas.

`import` trae un módulo. El bloque `if __name__ == "__main__":` corre solo cuando ejecutas ese archivo directamente.

### Esquema

```text
 proyecto/
   run.py              arranque
   radiopases/         paquete
     __init__.py
     analyze.py ---> importa sstv, cw, sat
     sstv.py
   web/                interfaz
```

### Código Python

```python
from pathlib import Path
import sys

paq = Path("miradio")           # carpeta
paq.mkdir(exist_ok=True)
(paq / "__init__.py").write_text("")
(paq / "db.py").write_text(  # modulo nuevo
    "import math\n"
    "def a_db(x):\n"
    "    return 20*math.log10(x)\n")

sys.path.insert(0, ".")         # donde buscar
from miradio import db          # importa

print(db.a_db(10))
print(db.a_db(0.5))
print(db.__name__)
```

### Traza

```text
20.0
-6.020599913279624
miradio.db
```

### Reto

Importa solo la función con otro nombre y úsala.

### Solución

```python
from miradio.db import a_db as dbv  # alias

print(round(dbv(1.0), 1))     # unidad = 0
```

Salida:

```text
0.0
```

Con el módulo 1 ya tienes el vocabulario. Falta lo que hace especial a este proyecto: tratar el sonido como números.

# Módulo 2: Las matemáticas de la señal

## 2.1 El sonido como números

### Concepto intuitivo

Grabar es tomar muchas fotos del voltaje, a intervalos iguales. Cada foto es un número. La lista completa de números es el audio.

### Fundamento

La **frecuencia de muestreo** `fs` dice cuántas muestras hay por segundo. La app trabaja a 48 000. El instante de la muestra `n` es `t = n / fs`.

El **límite de Nyquist** es `fs / 2`: solo se representan bien frecuencias menores. Una mayor se disfraza de otra más baja; ese error se llama **aliasing**.

### Esquema

```text
 voltaje
   |    o o
   |  o     o
   +-o-------o---------o---> tiempo
   |           o     o
   |             o o
     |-| = 1/fs segundos
```

### Código Python

```python
import numpy as np            # numeros

FS = 48000                    # muestras/s

def tono(hz, seg, fs=FS):
    """Una senoide pura."""
    t = np.arange(int(fs*seg)) / fs  # reloj
    return np.sin(2*np.pi*hz*t)      # onda

x = tono(1000, 0.001)         # 1 ms
print("muestras:", len(x))
for n in range(0, 13, 3):     # algunas
    print(n, f"{x[n]:+.3f}")
```

### Traza

```text
muestras: 48
0 +0.000
3 +0.383
6 +0.707
9 +0.924
12 +1.000
```

A 1000 Hz un ciclo dura 1 ms, o sea 48 muestras. En la muestra 12, un cuarto de ciclo, la onda llega a su máximo.

### Reto

Muestrea a 8000 un tono de 7000 Hz y compáralo con uno de 1000 Hz. ¿Qué observas?

### Solución

```python
a = tono(7000, 0.002, fs=8000)  # alto
b = tono(1000, 0.002, fs=8000)  # bajo
# son iguales pero invertidos
print(np.allclose(a, -b))
```

Salida:

```text
True
```

Con esos números no hay forma de distinguirlos. Por eso se filtra **antes** de bajar la frecuencia de muestreo.

## 2.2 NumPy: operar en bloque

### Concepto intuitivo

En lugar de sumar número por número, NumPy aplica una operación a toda la fila de una vez.

### Fundamento

Un **arreglo** de NumPy guarda números del mismo tipo, juntos en memoria. Las operaciones se ejecutan en código compilado. Esto se llama **vectorizar**.

Una comparación produce un arreglo de verdaderos y falsos. Sirve como **máscara** para elegir elementos.

### Esquema

```text
 x          [ 1  -4   3  -2 ]
 abs(x)     [ 1   4   3   2 ]
 abs(x) > 2 [ F   V   V   F ]
 x[mascara] [    -4   3     ]
```

### Código Python

```python
import numpy as np

x = np.array([0.1, -0.9995, 0.5, 1.0])

print("abs    ", np.abs(x))      # todo
alto = np.abs(x) > 0.999         # mascara
print("mascara", alto)
print("cuantas", int(alto.sum()))  # V = 1
print("elegidas", x[alto])
print("diff   ", np.diff([2, 5, 11]))
```

### Traza

```text
abs     [0.1    0.9995 0.5    1.    ]
mascara [False  True False  True]
cuantas 2
elegidas [-0.9995  1.    ]
diff    [3 6]
```

Contar las muestras que tocan el máximo revela una grabación **recortada**. La app lo hace en `audio.niveles`. `np.diff` resta cada elemento del siguiente.

### Reto

Sin bucles, marca dónde la señal cruza de negativo a positivo.

### Solución

```python
y = np.array([-2, -1, 1, 2, -3, 4])
neg = y < 0                    # signos
# antes negativo y ahora no
cruce = neg[:-1] & ~neg[1:]
print(np.flatnonzero(cruce) + 1)
```

Salida:

```text
[2 5]
```

## 2.3 Decibelios, pico y RMS

### Concepto intuitivo

Entre una señal débil y una fuerte hay diferencias enormes. El decibelio comprime esa escala: cuenta **multiplicaciones** como si fueran sumas.

### Fundamento

Para amplitudes: `dB = 20 * log10(a / ref)`. Para potencias: `10 * log10(p / ref)`. En audio digital la referencia es el máximo, 1.0, y se escribe **dBFS**. Todo queda en cero o por debajo.

El **RMS** es la raíz del promedio de los cuadrados. Mide la fuerza sostenida, no un instante.

### Esquema

```text
 amplitud   1.0    0.5    0.1    0.01
             |      |      |      |
 dBFS        0     -6     -20    -40
```

### Código Python

```python
import numpy as np

def dbfs(a):
    return 20*np.log10(a + 1e-12)  # sin log 0

def niveles(x):
    pico = np.abs(x).max()          # maximo
    rms = np.sqrt(np.mean(x*x))     # sostenido
    return (round(float(dbfs(pico)), 1),
            round(float(dbfs(rms)), 1))

t = np.arange(48000) / 48000        # 1 s
for amp in (1.0, 0.5, 0.1):         # tres
    x = amp*np.sin(2*np.pi*440*t)
    print(amp, niveles(x))
```

### Traza

```text
1.0 (0.0, -3.0)
0.5 (-6.0, -9.0)
0.1 (-20.0, -23.0)
```

En una senoide el RMS queda 3 dB bajo el pico. El `1e-12` evita el logaritmo de cero. La app informa estos valores de cada grabación.

### Reto

¿Cuántas veces más potencia son 3 dB? ¿Y 10 dB?

### Solución

```python
for db in (3, 10, 20):           # casos
    veces = 10 ** (db / 10)      # inversa
    print(db, "dB ->", round(veces, 1))
```

Salida:

```text
3 dB -> 2.0
10 dB -> 10.0
20 dB -> 100.0
```

## 2.4 Frecuencias escondidas: la FFT

### Concepto intuitivo

Un acorde suena como una sola cosa, pero está hecho de notas. La **transformada de Fourier** las separa.

### Fundamento

Compara la señal con senos y cosenos de muchas frecuencias y mide el parecido. La **FFT** es la forma rápida de hacerlo.

Con `N` muestras, las casillas quedan separadas `fs / N` hertzios. Más tiempo de señal da más detalle en frecuencia. La **ventana** de Hann suaviza los bordes para que una frecuencia no se derrame sobre las vecinas.

### Esquema

```text
 en el tiempo        en frecuencia
 ~^v^~^v^~      |        |
  (mezcla)  --> |        |      |
                +--------+------+---> Hz
                       500    1500
```

### Código Python

```python
import numpy as np
FS = 8000
t = np.arange(FS) / FS               # 1 s
x = (np.sin(2*np.pi*500*t)           # fuerte
     + 0.3*np.sin(2*np.pi*1500*t))   # debil

X = np.fft.rfft(x*np.hanning(len(x)))
mag = np.abs(X)                      # tamano
f = np.fft.rfftfreq(len(x), 1/FS)    # eje Hz

mag = mag / mag.max()                # a 1.0
for k in np.flatnonzero(mag > 0.2):  # picos
    if mag[k-1] <= mag[k] > mag[k+1]:
        print(f"{f[k]:6.0f} Hz {mag[k]:.2f}")
```

### Traza

```text
   500 Hz 1.00
  1500 Hz 0.30
```

Los dos tonos aparecen con su proporción: el segundo mide 0,3 del primero.

### Reto

Con `fs = 48000` y ventanas de 8192 muestras, ¿cuántos hertzios separan dos casillas y cuánto dura la ventana?

### Solución

```python
N, fs = 8192, 48000            # datos
print(round(fs / N, 2), "Hz")  # detalle
print(round(N / fs, 3), "s")   # duracion
```

Salida:

```text
5.86 Hz
0.171 s
```

Son los números del buscador de tonos de `cw.detectar`: buen detalle en frecuencia a cambio de poco detalle en el tiempo.

## 2.5 El espectrograma

### Concepto intuitivo

Una sola FFT dice qué frecuencias hubo, pero no cuándo. Si cortas el audio en trozos y haces una FFT de cada uno, obtienes un mapa de frecuencia contra tiempo.

### Fundamento

Cada trozo se llama **cuadro**. El **salto** es cuánto avanzas entre cuadros; si es menor que el cuadro, se solapan. Existe un compromiso: cuadro largo, buena frecuencia; cuadro corto, buen tiempo.

### Esquema

```text
 audio  [-------------------------]
 cuadro [-----]
           [-----]      cada uno -> FFT
              [-----]
 Hz ^   ##
    |        ####
    |  ..          ##
    +------------------> tiempo
```

### Código Python

```python
import numpy as np
FS = 8000

def pico_por_cuadro(x, n=1024, salto=1024):
    """Frecuencia dominante de cada cuadro."""
    f = np.fft.rfftfreq(n, 1/FS)    # eje
    w = np.hanning(n)               # ventana
    out = []
    for a in range(0, len(x)-n+1, salto):
        mag = np.abs(np.fft.rfft(x[a:a+n]*w))
        out.append(f[mag.argmax()])  # el mayor
    return np.array(out)

t = np.arange(1024*2) / FS          # trozo
x = np.concatenate([np.sin(2*np.pi*h*t)
                    for h in (500, 750, 1000)])
for k, hz in enumerate(pico_por_cuadro(x)):
    print(f"cuadro {k}: {hz:6.1f} Hz")
```

### Traza

```text
cuadro 0:  500.0 Hz
cuadro 1:  500.0 Hz
cuadro 2:  750.0 Hz
cuadro 3:  750.0 Hz
cuadro 4: 1000.0 Hz
cuadro 5: 1000.0 Hz
```

Esta idea es la base de casi todos los buscadores de la app: CW, melodías y portadoras empiezan en un espectrograma.

### Reto

Usa un salto de la mitad del cuadro. ¿Cuántos cuadros salen?

### Solución

```python
r = pico_por_cuadro(x, salto=512)  # solapa
print(len(r), "cuadros")           # mas
```

Salida:

```text
11 cuadros
```

## 2.6 Filtros: dejar pasar lo útil

### Concepto intuitivo

Un filtro es un colador de frecuencias. Un **paso banda** deja pasar una franja y apaga el resto.

### Fundamento

La app usa filtros **Butterworth**, de respuesta plana dentro de la banda. El **orden** controla lo empinado del borde.

`sosfiltfilt` filtra hacia delante y hacia atrás. Así la señal no se retrasa: las marcas de tiempo siguen en su sitio. Esto solo se puede hacer con una grabación completa, no en directo.

### Esquema

```text
 ganancia
  1 |        +--------+
    |       /          \
    |      /            \
  0 +-----+--------------+------> Hz
        1000            2600
```

### Código Python

```python
import numpy as np
from scipy.signal import butter, sosfiltfilt
FS = 48000

# banda del audio de una imagen SSTV
SOS = butter(6, [1000, 2600], btype="band",
             fs=FS, output="sos")

def amplitud_tras_filtrar(hz):
    t = np.arange(FS) / FS          # 1 s
    y = sosfiltfilt(SOS, np.sin(2*np.pi*hz*t))
    return np.abs(y[4800:-4800]).max()

for hz in (300, 1000, 1900, 2600, 6000):
    a = amplitud_tras_filtrar(hz)   # salida
    barra = "#" * int(round(a*20))  # dibujo
    print(f"{hz:5} {a:.2f} {barra}")
```

### Traza

```text
  300 0.00 
 1000 0.50 ##########
 1900 1.00 ####################
 2600 0.50 ##########
 6000 0.00 
```

En los bordes la amplitud queda cerca de la mitad, porque el filtro pasa dos veces. Se recortan los extremos porque ahí el filtro todavía se acomoda.

### Reto

Crea un filtro estrecho de más o menos 18 Hz alrededor de 700 Hz y prueba 700 y 775 Hz.

### Solución

```python
CW = butter(4, [682, 718], "band",  # 700+-18
            fs=FS, output="sos")
t = np.arange(FS) / FS              # tiempo
for hz in (700, 775):               # dos
    y = sosfiltfilt(CW, np.sin(2*np.pi*hz*t))
    print(hz, round(np.abs(y[9600:-9600]
                           ).max(), 3))
```

Salida:

```text
700 1.0
775 0.0
```

La app usa justo esa idea: filtra el tono morse y mide el ruido a 75 Hz de distancia (`cw.compuerta`).

## 2.7 Envolvente y número complejo

### Concepto intuitivo

Un pitido que se enciende y apaga es una onda rápida dentro de un contorno lento. Ese contorno es la **envolvente**.

### Fundamento

Un número complejo `a + bj` es un punto en un plano: tiene **tamaño** y **ángulo**. La **transformada de Hilbert** crea la parte que falta y convierte la señal en una flecha que gira.

El tamaño de la flecha es la envolvente. Su ángulo es la **fase**.

### Esquema

```text
     parte imaginaria
          ^     /  <- flecha
          |    / tamano = envolvente
          |   /
          |  / ) angulo = fase
          +-------------> parte real
```

### Código Python

```python
import numpy as np
from scipy.signal import hilbert
FS = 8000
t = np.arange(FS) / FS            # 1 s
llave = ((t % 0.5) < 0.25)        # on/off
x = llave * np.sin(2*np.pi*600*t) # pitidos

env = np.abs(hilbert(x))          # contorno

for seg in (0.10, 0.35, 0.60, 0.85):
    i = int(seg*FS)               # muestra
    v = env[i-80:i+80].mean()     # 20 ms
    print(f"{seg:.2f} s  {v:.2f}",
          "ON" if v > 0.5 else "off")
```

### Traza

```text
0.10 s  1.00 ON
0.35 s  0.00 off
0.60 s  1.00 ON
0.85 s  0.00 off
```

Con la envolvente ya no importa la onda de 600 Hz: solo si está encendida. Ahí empieza el decodificador de morse.

### Reto

Muestra tamaño y ángulo, en grados, del complejo `3 + 4j`.

### Solución

```python
z = 3 + 4j                          # punto
print(abs(z))                       # tamano
print(round(float(np.degrees(
    np.angle(z))), 1))              # angulo
```

Salida:

```text
5.0
53.1
```

## 2.8 IQ: la señal completa del SDR

### Concepto intuitivo

Un receptor SDR puede entregar dos señales a la vez, **I** y **Q**. Juntas forman una flecha compleja que gira. El sentido del giro dice si la señal está por encima o por debajo del centro.

### Fundamento

Cada muestra es `z = I + jQ`. Multiplicar por una flecha que gira, `exp(-2πj·f·t)`, **desplaza** todas las frecuencias en `-f`. Esto se llama **mezclar** y sirve para sintonizar por software.

El audio de un radio FM ya perdió información. Por eso los satélites de datos de la app exigen el archivo IQ.

### Esquema

```text
   antes                  despues de mezclar
        |       |                 |
 -------+-------|----     --------|--------
        0     +2000               0
              senal             senal
```

### Código Python

```python
import numpy as np
FS = 48000
n = 4800                           # 0,1 s
t = np.arange(n) / FS

def donde(z):
    """Frecuencia con signo del pico."""
    mag = np.abs(np.fft.fft(z))     # fuerza
    f = np.fft.fftfreq(len(z), 1/FS)
    return float(f[mag.argmax()])   # pico

z = np.exp(2j*np.pi*(-3000)*t)     # abajo
print("llega en ", donde(z))

lo = np.exp(-2j*np.pi*(-3000)*t)   # mezcla
print("centrada ", donde(z*lo))

real = z.real                      # solo I
print("solo I   ", abs(donde(real)))
```

### Traza

```text
llega en  -3000.0
centrada  0.0
solo I    3000.0
```

Con una sola de las dos partes no se sabe si estaba en +3000 o en −3000. Con I y Q sí.

### Reto

Desplaza la señal original para que quede en +700 Hz, el tono cómodo para oír morse.

### Solución

```python
delta = 700 - (-3000)           # salto
w = np.exp(2j*np.pi*delta*t)    # giro
print(donde(z*w))               # destino
```

Salida:

```text
700.0
```

## 2.9 Escuchar FM: la frecuencia instantánea

### Concepto intuitivo

En FM el mensaje viaja en la velocidad de giro de la flecha. Para recuperarlo, mide cuánto gira entre una muestra y la siguiente.

### Fundamento

Si `z[n]` es la muestra actual, el ángulo de `z[n] * conj(z[n-1])` es el giro en un paso. En hertzios: `f = giro * fs / (2π)`.

Este **discriminador** de dos líneas está en el decodificador de 9600 baudios de la app (`kostka.decodificar_g3ruh`) y, con ponderación por potencia, en `sstv.frecuencia_instantanea`.

### Esquema

```text
 muestra n-1      muestra n
     \               |
      \      -->     |     giro = angulo
       o             o     entre flechas
 giro grande = frecuencia alta
```

### Código Python

```python
import numpy as np
FS = 48000

def discriminador(z):
    giro = np.angle(z[1:]*np.conj(z[:-1]))
    return giro * FS / (2*np.pi)    # en Hz

# mensaje: tres frecuencias seguidas
msg = np.repeat([1200.0, 1500.0, 2300.0], 480)
fase = 2*np.pi*np.cumsum(msg)/FS    # integrar
z = np.exp(1j*fase)                 # FM

f = discriminador(z)                # recupera
for k in range(3):                  # tramos
    print(round(float(np.median(
        f[k*480:(k+1)*480-1]))), "Hz")
```

### Traza

```text
1200 Hz
1500 Hz
2300 Hz
```

Modular fue **acumular** la frecuencia para obtener fase. Demodular es la operación inversa: **restar** fases vecinas.

### Reto

Cuando la señal casi desaparece, el discriminador suelta valores disparatados. Simula veinte chasquidos y compara la mediana con el promedio.

### Solución

```python
d = discriminador(z)[:479].copy()  # 1200
d[::24] = 20000                    # saltos
print("mediana ", round(float(
    np.median(d))))                # robusta
print("promedio", round(float(
    d.mean())))                    # fragil
```

Salida:

```text
mediana  1200
promedio 1985
```

La mediana ignora unos pocos valores extremos; el promedio se deja arrastrar. No es mejor en todos los casos: depende del tipo de ruido. La app, por su parte, pondera por potencia para dar menos voz a los instantes dudosos.

# Módulo 3: El tiempo y la órbita

## 3.1 La hora: una sola referencia

### Concepto intuitivo

Para saber dónde estaba el satélite necesitas saber **cuándo** grabaste. Un error de hora es un error de posición.

### Fundamento

**UTC** es el reloj común. La hora local es UTC más un desfase. La regla de la app: **calcular todo en UTC** y convertir solo para mostrar.

El módulo `datetime` representa instantes; `timedelta` representa duraciones. Sumarlos respeta cambios de día y de mes.

### Esquema

```text
 escrito en local --(- desfase)--> UTC
                                    |
                               calculos
                                    |
 mostrado en local <--(+ desfase)---+
```

### Código Python

```python
import datetime as dt

DESFASE_H = -3                  # ejemplo

def a_utc(local):
    return local - dt.timedelta(
        hours=DESFASE_H)        # inversa

ini = dt.datetime(2030, 12, 31, 22, 30, 0)
utc = a_utc(ini)                # convierte
fin = utc + dt.timedelta(seconds=600)

print("local", ini)
print("UTC  ", utc)             # otro ano
print("fin  ", fin.isoformat())
print((fin - utc).total_seconds(), "s")
```

### Traza

```text
local 2030-12-31 22:30:00
UTC   2031-01-01 01:30:00
fin   2031-01-01T01:40:00
600.0 s
```

Cambió el día, el mes y el año. Hacerlo a mano habría sido una fuente segura de errores.

### Reto

Un grabador entrega milisegundos desde 1970. Conviértelos a fecha.

### Solución

```python
ms = 1_924_990_200_250             # dato
t = dt.datetime(1970, 1, 1) + \
    dt.timedelta(milliseconds=ms)  # suma
print(t)                           # fraccion
```

Salida:

```text
2030-12-31 23:30:00.250000
```

## 3.2 La hora escondida en el nombre

### Concepto intuitivo

Muchas grabadoras escriben la fecha en el nombre del archivo. Una **expresión regular** describe esa forma para encontrarla.

### Fundamento

En una expresión regular, `\d{4}` son cuatro dígitos, los paréntesis **capturan** un trozo y `?` hace algo opcional.

Hay una trampa que nos pasó: un nombre terminado en `Z` indica UTC. Si se lee como hora local, la órbita se calcula para otro momento. Se corrigió en el parche v4.

### Esquema

```text
 pase_2030-03-05_14-07-09Z.wav
      \__/ \/ \/ \/ \/ \/|
      anio  m  d  h  m  s +-- es UTC
```

### Código Python

```python
import re, datetime as dt

NOMBRE = re.compile(
    r"(20\d{2})-?(\d{2})-?(\d{2})"  # fecha
    r"[T_ -]?(\d{2})-?(\d{2})-?(\d{2})"
    r"(Z)?")                        # UTC?

def leer_nombre(texto):
    m = NOMBRE.search(texto)        # busca
    if not m:
        return None                 # no hay
    partes = map(int, m.groups()[:6])
    try:
        t = dt.datetime(*partes)    # valida
    except ValueError:
        return None                 # mes 13
    return t, m.group(7) == "Z"

for n in ["pase_2030-03-05_14-07-09Z.wav",
          "20300305_140709.m4a",
          "audio_20301305_000000.wav",
          "grabacion.wav"]:
    r = leer_nombre(n)              # prueba
    print(n[:22])
    print("  ->", r and (str(r[0]), r[1]))
```

### Traza

```text
pase_2030-03-05_14-07-
  -> ('2030-03-05 14:07:09', True)
20300305_140709.m4a
  -> ('2030-03-05 14:07:09', False)
audio_20301305_000000.
  -> None
grabacion.wav
  -> None
```

El tercer nombre tiene el mes 13: la expresión coincide, pero `datetime` lo rechaza. La forma no basta; hay que validar el significado. La versión de la app, `audio.leer_nombre`, acepta además `UTC` y `+00:00`.

### Reto

Acepta también la `z` minúscula.

### Solución

```python
flex = re.compile(NOMBRE.pattern,   # igual
                  re.IGNORECASE)    # +flag
m = flex.search("20300305_140709z") # prueba
print(m.group(7))                   # hallada
```

Salida:

```text
z
```

## 3.3 Prioridad entre fuentes

### Concepto intuitivo

A veces hay varias horas y no coinciden. Hay que decidir de antemano en cuál confiar más.

### Fundamento

El orden de la app es: lo que escribe la persona, el archivo `pass.json` del grabador, el nombre y los metadatos. Si no hay nada, **el análisis se detiene**. Inventar una hora daría una órbita falsa con apariencia de verdadera.

El `pass.json` trae segundos enteros y, a veces, un dato con milisegundos. El fino solo se acepta si **concuerda** con el grueso, porque es un archivo externo.

### Esquema

```text
 manual -> pass.json -> nombre -> metadato
   |           |           |          |
   +-----------+---- primero ---------+
                   que exista
 ninguno --> DETENER (no inventar)
```

### Código Python

```python
def elegir_hora(fuentes):
    """fuentes: pares (nombre, hora)."""
    for nombre, hora in fuentes:   # en orden
        if hora is not None:
            return hora, nombre    # gana
    raise ValueError("hora desconocida")

def afinar(gruesa, fina, margen=1.0):
    """Usa la fina solo si concuerda."""
    if fina is not None:
        if abs(fina - gruesa) <= margen:
            return fina            # fiable
    return gruesa                  # ignora

print(elegir_hora([("manual", None),
                   ("pass.json", 120.0),
                   ("nombre", 125.0)]))
print(afinar(120.0, 120.25))
print(afinar(120.0, 380.0))    # lejos: no
```

### Traza

```text
(120.0, 'pass.json')
120.25
120.0
```

Aquí las horas son segundos para simplificar. En la app esta lógica está en `audio.hora_inicio` y `audio.inicio_de_pase`.

### Reto

Haz que, si no hay ninguna fuente, el programa muestre el motivo sin romperse.

### Solución

```python
try:                              # protege
    elegir_hora([("nombre", None)])
except ValueError as e:           # esperado
    print("Detenido:", e)         # motivo
```

Salida:

```text
Detenido: hora desconocida
```

## 3.4 El TLE: la órbita en dos líneas

### Concepto intuitivo

Un **TLE** resume la órbita de un satélite en dos líneas de 69 caracteres, válidas alrededor de una fecha llamada **época**.

### Fundamento

Cada dato ocupa columnas fijas, así que se leen con **rebanadas**: `texto[a:b]` toma desde `a` hasta antes de `b`.

El último carácter de cada línea es una **suma de control**: se suman los dígitos, cada signo menos vale 1, y se toma el resto entre 10. Detecta errores de copia. No demuestra que la órbita sea correcta.

### Esquema

```text
 1 NNNNNU ......  AADDD.DDDDDDDD ... C
 ^ ^                ^  ^             ^
 |  numero NORAD    |  dia del anio  |
 linea              anio      control
```

### Código Python

```python
def suma_control(linea):
    total = 0
    for c in linea[:68]:           # sin ultimo
        if c in "0123456789":
            total += int(c)        # digito
        elif c == "-":
            total += 1             # signo
    return total % 10              # resto

# linea inventada, solo para practicar
base = ("1 99999U 30001A   30064.50000000"
        "  .00001000  00000-0  12345-4 0"
        "  999").ljust(68)
l1 = base + str(suma_control(base))

print("largo  ", len(l1))
print("NORAD  ", l1[2:7])          # columnas
print("anio   ", l1[18:20])
print("dia    ", l1[20:32])
print("control", l1[68])
mala = l1.replace("30001A", "30002A")
print("alterada ok?",             # prueba
      suma_control(mala) == int(mala[68]))
```

### Traza

```text
largo   69
NORAD   99999
anio    30
dia     064.50000000
control 7
alterada ok? False
```

Cambiar un solo dígito rompió el control. La app exige además el número NORAD correcto y que la altura calculada sea razonable (`sat.tle_valido`).

### Reto

Convierte el año y el día del año en una fecha.

### Solución

```python
import datetime as dt

def epoca(l1):
    anio = 2000 + int(l1[18:20])  # siglo
    dia = float(l1[20:32])        # 1 = 1 ene
    return dt.datetime(anio, 1, 1) + \
        dt.timedelta(days=dia - 1)

print(epoca(l1))                  # fecha
```

Salida:

```text
2030-03-05 12:00:00
```

## 3.5 Elegir los mejores datos

### Concepto intuitivo

Tienes dos TLE del mismo satélite. ¿Cuál usas? El que describe una fecha más cercana a tu grabación.

### Fundamento

La órbita cambia poco a poco por el roce del aire y otras fuerzas. El error crece con la distancia a la época. `min` con una función `key` elige el elemento de menor distancia.

Esto nació de un fallo real. En una prueba, la app usó sus datos guardados e ignoró el TLE más cercano que venía con la grabación. La diferencia con el GPS pasó de menos de 1 km a más de 20 km. Se corrigió en el parche v7.1.

### Esquema

```text
 --[TLE A]-----------------[grabacion]-[B]-->
       |<---- lejos ------------>|     |
                                  cerca: B
```

### Código Python

```python
import datetime as dt

def elegir(candidatos, cuando):
    """candidatos: pares (fuente, epoca)."""
    if not candidatos:
        return None                  # nada
    return min(candidatos, key=lambda c:
               abs(cuando - c[1]))   # cercano

cuando = dt.datetime(2030, 3, 10, 12)
opciones = [
    ("cache", dt.datetime(2030, 3, 4)),
    ("pass.json", dt.datetime(2030, 3, 11)),
]
fuente, ep = elegir(opciones, cuando)
edad = (cuando - ep).total_seconds()/86400
print(fuente, round(edad, 1), "dias")  # ok
```

### Traza

```text
pass.json -0.5 dias
```

La edad sale negativa porque esa época es **posterior** a la grabación. Por eso se compara el valor absoluto.

### Reto

Avisa cuando la distancia supere los 3 días.

### Solución

```python
for f, e in opciones:               # cada
    d = abs(cuando - e).days        # enteros
    print(f, "AVISO" if d > 3 else "ok")
```

Salida:

```text
cache AVISO
pass.json ok
```

## 3.6 Del locator a coordenadas

### Concepto intuitivo

Los radioaficionados describen un lugar con un **locator** Maidenhead: letras y números que dividen el mundo en rectángulos cada vez menores.

### Fundamento

El primer par de letras divide en campos de 20° de longitud por 10° de latitud. El par de dígitos divide cada campo en cuadros de 2° por 1°. Es un sistema de numeración **mixto**.

Con cuatro caracteres se toma el centro del cuadro. Cuantos menos caracteres compartes, menos dices dónde estás. Hacia fuera, la app usa solo cuatro.

### Esquema

```text
   J    J    0    0
   |    |    |    |
  lon  lat  lon  lat
  x20  x10  x2   x1   (grados)
```

### Código Python

```python
def a_latlon(g):
    """Centro de un locator de 4."""
    g = g.upper()
    lon = -180 + (ord(g[0])-65)*20  # campo
    lat = -90 + (ord(g[1])-65)*10
    lon += int(g[2])*2              # cuadro
    lat += int(g[3])
    return lat + 0.5, lon + 1       # centro

def publico(g):
    return g[:4].upper()            # recorta

for g in ("JJ00", "AA00", "RR99"):
    print(g, a_latlon(g))

print(publico("jj00aa"))
```

### Traza

```text
JJ00 (0.5, 1)
AA00 (-89.5, -179)
RR99 (89.5, 179)
JJ00
```

`ord` da el código de una letra; la `A` es 65. `JJ00` es el perfil de fábrica de la app: un punto en el océano, no la casa de nadie.

### Reto

Haz la operación inversa para cuatro caracteres.

### Solución

```python
def a_grid(lat, lon):
    x, y = lon + 180, lat + 90    # positivos
    return (chr(65 + int(x//20))  # campos
            + chr(65 + int(y//10))
            + str(int(x % 20//2)) # cuadros
            + str(int(y % 10//1)))

print(a_grid(0.5, 1.0))           # vuelta
```

Salida:

```text
JJ00
```

## 3.7 Dónde está el satélite

### Concepto intuitivo

Con el TLE, tu posición y la hora, se calcula hacia dónde mirar: **azimut** (rumbo) y **elevación** (altura sobre el horizonte).

### Fundamento

La mecánica la resuelve **PyEphem**. Tú creas un observador y un satélite y llamas a `compute`. PyEphem devuelve ángulos en radianes.

Elevación negativa significa bajo el horizonte. Si el satélite nunca subió, el veredicto es «sin señal posible», diga lo que diga el audio.

### Esquema

```text
                 * satelite
               / |
     distancia/  |
             /   |
            / ) elevacion
   --------O------------- horizonte
        observador
```

### Código Python

```python
import ephem, math, datetime as dt

def control(l):                     # suma
    return str(sum(int(c) if c.isdigit()
               else c == "-" for c in l) % 10)

# misma idea: lineas inventadas
a = ("1 99999U 30001A   30064.50000000"
     "  .00001000  00000-0  12345-4 0"
     "  999").ljust(68)
b = ("2 99999  51.6000 100.0000 0005000"
     "  90.0000 270.0000 15.50000000"  # mas
     "   10").ljust(68)
sat = ephem.readtle("DEMO", a + control(a),
                    b + control(b))

obs = ephem.Observer()              # tu sitio
obs.lat, obs.lon = "0.5", "1.0"     # JJ00
obs.elevation = 0
ini = dt.datetime(2030, 3, 5, 12)

obs.date = ini
p = obs.next_pass(sat)              # proximo
while math.degrees(p[3]) < 30:      # bajo
    obs.date = p[4] + ephem.minute  # otro
    p = obs.next_pass(sat)
tca = p[2].datetime()               # cima
for m in (-4, -2, 0, 2, 4):         # minutos
    obs.date = tca + dt.timedelta(minutes=m)
    sat.compute(obs)
    print(f"{m:+d} min",
          f"el {math.degrees(sat.alt):6.1f}",
          f"{sat.range/1000:6.0f} km")  # lejos
```

### Traza

```text
-4 min el    6.3   1766 km
-2 min el   21.8    968 km
+0 min el   66.0    454 km
+2 min el   21.6    968 km
+4 min el    6.1   1766 km
```

La órbita es inventada, así que el pase no es de ningún satélite real. La forma sí es típica: la elevación sube y baja mientras la distancia baja y sube. La app hace esta tabla en `sat.tabla_orbita`.

### Reto

Busca, segundo a segundo, el instante de menor distancia alrededor de la cima.

### Solución

```python
def distancia(seg):                  # km
    obs.date = tca + dt.timedelta(
        seconds=seg)                 # hora
    sat.compute(obs)
    return sat.range / 1000

s = min(range(-60, 61), key=distancia)
print(abs(s) <= 5)                   # cerca
```

Salida:

```text
True
```

La menor distancia ocurre casi en la cima. Fíjate en lo que eso implica: una hora exacta junto a una distancia mínima dice mucho sobre dónde está quien observa.

## 3.8 El efecto Doppler

### Concepto intuitivo

Una sirena suena más aguda al acercarse y más grave al alejarse. Con la radio de un satélite ocurre lo mismo.

### Fundamento

La fórmula es `doppler = -v / c * f`, donde `v` es la velocidad radial (positiva si se aleja), `c` la velocidad de la luz y `f` la frecuencia transmitida.

El desfase respecto a tu sintonía es `f + doppler - f_sintonizada`. Positivo significa que la señal llega por encima.

### Esquema

```text
 desfase
  +kHz |####
       |    ###
     0 +-------##----------> tiempo
       |          ###
  -kHz |             ####
        se acerca  |  se aleja
```

### Código Python

```python
C = 299_792_458                  # m/s

def doppler(v_radial, f_hz):
    return -v_radial / C * f_hz  # Hz

for banda in (145.8e6, 437.0e6):
    print(f"{banda/1e6} MHz")
    for v in (-7000, -3000, 0, 3000, 7000):
        d = doppler(v, banda)    # corrido
        print(f"  {v:+6} m/s "
              f"{d/1000:+6.2f} kHz")
```

### Traza

```text
145.8 MHz
   -7000 m/s  +3.40 kHz
   -3000 m/s  +1.46 kHz
      +0 m/s  +0.00 kHz
   +3000 m/s  -1.46 kHz
   +7000 m/s  -3.40 kHz
437.0 MHz
   -7000 m/s +10.20 kHz
   -3000 m/s  +4.37 kHz
      +0 m/s  +0.00 kHz
   +3000 m/s  -4.37 kHz
   +7000 m/s -10.20 kHz
```

En UHF el corrimiento es tres veces mayor que en VHF. Un radio FM de mano no lo sigue solo: se cambia de memoria durante el pase o se aprovecha la ventana en que el desfase es pequeño.

### Reto

Encuentra a qué velocidades radiales el desfase queda dentro de ±5 kHz en 437 MHz.

### Solución

```python
limite = 5000 * C / 437.0e6    # despejar
print(round(limite), "m/s")    # a ambos lados
```

Salida:

```text
3430 m/s
```

La app calcula esa ventana de sintonía en `fm_ventanas.ventana_sintonia`.

# Módulo 4: Algoritmos para lo que se oye

## 4.1 Morse: una tabla y dos duraciones

### Concepto intuitivo

El morse es un tono que se enciende y se apaga. Las marcas cortas son puntos, las largas son rayas y los silencios separan letras y palabras.

### Fundamento

Todo se mide en **unidades**. Punto: 1. Raya: 3. Silencio dentro de una letra: 1. Entre letras: 3. Entre palabras: 7.

Un diccionario traduce el patrón a letra. En la práctica las duraciones no son exactas, así que se decide con **umbrales** intermedios.

### Esquema

```text
 letra A:   punto  hueco  raya
            ##     __     ######
 unidades    1      1       3
```

### Código Python

```python
MORSE = {".": "E", "-": "T", "..": "I",
         ".-": "A", "-.": "N", "...": "S",
         "---": "O", "-.-": "K",
         "-..": "D", "..-": "U"}
# diccionario al reves: letra -> patron
INVERSA = {v: k for k, v in MORSE.items()}

def a_marcas(texto, u=0.06):
    """Pares (inicio, duracion)."""
    t, marcas = 0.0, []
    for palabra in texto.split():
        for letra in palabra:    # letras
            for s in INVERSA[letra]:
                d = u if s == "." else 3*u
                marcas.append((t, d))
                t += d + u       # hueco 1
            t += 2*u             # total 3
        t += 4*u                 # total 7
    return marcas

for t, d in a_marcas("SOS"):
    print(f"{t:4.2f}  {d:4.2f}")
```

### Traza

```text
0.00  0.06
0.12  0.06
0.24  0.06
0.48  0.18
0.72  0.18
0.96  0.18
1.32  0.06
1.44  0.06
1.56  0.06
```

Tres marcas cortas, tres largas y tres cortas. Fabricar la señal primero te da un caso de prueba con respuesta conocida.

### Reto

Calcula la velocidad en palabras por minuto si la unidad dura 0,06 s. La regla es `1.2 / unidad`.

### Solución

```python
u = 0.06                       # segundos
print(round(1.2 / u), "ppm")   # velocidad
```

Salida:

```text
20 ppm
```

## 4.2 Encendido o apagado

### Concepto intuitivo

La envolvente sube y baja. Para convertirla en marcas hay que trazar una raya: arriba es encendido.

### Fundamento

Con un solo umbral, el ruido hace parpadear la decisión. La **histéresis** usa dos: para encender hay que superar el alto; para apagar hay que caer bajo el bajo. Es lo que hace un termostato.

La app usa un umbral **local**, porque la señal se desvanece, y rellena huecos muy cortos.

### Esquema

```text
 nivel      /\_/\
 alto  ----/-----\-------- enciende
 bajo  ---/-------\------- apaga
         /         \___
 estado  000111111110000
```

### Código Python

```python
def un_umbral(env, th):
    return [v > th for v in env]

def histeresis(env, alto, bajo):
    estado, out = False, []
    for v in env:
        if not estado and v > alto:
            estado = True        # enciende
        elif estado and v < bajo:
            estado = False       # apaga
        out.append(estado)
    return out

def dibuja(b):                   # texto
    return "".join(
        "#" if x else "." for x in b)

env = [1, 2, 6, 4, 6, 4, 7, 6, 2, 1, 5, 1]
print(dibuja(un_umbral(env, 5)))
print(dibuja(histeresis(env, 5, 3)))
```

### Traza

```text
..#.#.##....
..######....
```

Con un solo umbral, una marca se rompe en pedazos. Con histéresis queda entera. El pico aislado del final no supera el umbral alto.

### Reto

Convierte la lista de estados en marcas `(inicio, largo)`.

### Solución

```python
def tramos(b):
    out, ini = [], None
    for i, x in enumerate(b + [False]):
        if x and ini is None:
            ini = i                  # sube
        elif not x and ini is not None:
            out.append((ini, i-ini)) # baja
            ini = None
    return out

print(tramos(histeresis(env, 5, 3)))
```

Salida:

```text
[(2, 6)]
```

Añadir un `False` al final garantiza que la última marca se cierre.

## 4.3 De las marcas al texto

### Concepto intuitivo

No sabemos a qué velocidad transmiten. Hay que **aprender la unidad** de la propia señal.

### Fundamento

La **mediana** de las marcas cortas es una buena unidad, y resiste valores raros. Después, una marca menor de 1,8 unidades es punto. Un hueco mayor de 2,2 separa letras y mayor de 5,5 separa palabras. Son los cortes de `cw.leer_morse`.

Un lector siempre produce algún texto, incluso con ruido. Por eso la app calcula una **confianza** y castiga los textos hechos casi solo de E, T e I, que es lo que suele salir del ruido.

### Esquema

```text
 duraciones -> unidad (mediana corta)
                  |
        d < 1.8u ?  punto : raya
        hueco > 2.2u ? fin de letra
        hueco > 5.5u ? fin de palabra
```

### Código Python

```python
import numpy as np

MORSE = {".": "E", "-": "T", "...": "S",
         "---": "O", ".-": "A", "..": "I",
         "-.": "N", "-.-": "K"}

def leer(marcas):
    dur = np.array([d for _, d in marcas])
    cortas = dur[dur <= np.percentile(dur, 60)]
    u = float(np.median(cortas))     # aprende
    texto, letra = "", ""
    for i, (t, d) in enumerate(marcas):
        letra += "." if d/u < 1.8 else "-"
        sig = (marcas[i+1][0] - (t+d))/u \
            if i+1 < len(marcas) else 99  # fin
        if sig > 2.2:                # letra
            texto += MORSE.get(letra, "?")
            letra = ""
            if 5.5 < sig < 99:       # palabra
                texto += " "
    return texto, round(u, 3)

def senal(patron, u):
    """patron: letras separadas por /"""
    t, out = 0.0, []
    for letra in patron.split("/"):
        for s in letra:       # cada signo
            d = u if s == "." else 3*u
            out.append((t, d)); t += d + u
        t += 2*u                     # letras
    return out

limpia = senal(".../---/...", 0.08)
rng = np.random.default_rng(7)       # azar
sucia = [(t, d*rng.uniform(.8, 1.2))
         for t, d in limpia]         # +-20 %
print(leer(limpia))
print(leer(sucia)[0])
```

### Traza

```text
('SOS', 0.08)
SOS
```

El lector aprendió la unidad sin que se la dijéramos y toleró un 20 % de variación en las marcas.

### Reto

Escribe una medida de sospecha: la fracción de letras que son E, T o I.

### Solución

```python
def sospecha(texto):
    ls = [c for c in texto if c not in " ?"]
    # fraccion de letras tipicas del ruido
    return sum(c in "ETI" for c in ls) / max(
        len(ls), 1)               # sin 0

for s in ("SOS", "EITEET"):       # dos casos
    print(s, round(sospecha(s), 2))
```

Salida:

```text
SOS 0.0
EITEET 1.0
```

Toda lectura automática de morse en la app es **tentativa**. Se confirma de oído.

## 4.4 Decidir por votación

### Concepto intuitivo

Cuando una señal débil se lee con ajustes distintos, cada lectura falla en un sitio diferente. Lo que se repite merece más confianza.

### Fundamento

La app lee la baliza de KOSTKA con 16 combinaciones: 4 anchos de filtro y 4 umbrales. Cada campo se acepta si tiene **2 votos o más** y **el doble** que el segundo. Si no, no se informa.

Las lecturas comparten la misma grabación, así que no son testigos independientes. La votación mide **estabilidad**, no verdad.

### Esquema

```text
 audio --> filtro 1 + umbral a --> "T=18"
       --> filtro 1 + umbral b --> "T=18"
       --> filtro 2 + umbral a --> "T=13"
                  ...
             votos: 18 gana si
             votos >= 2 y >= 2 x segundo
```

### Código Python

```python
from collections import Counter

def votar(lecturas):
    c = Counter(v for v in lecturas
                if v is not None)    # validas
    if not c:
        return None, "sin lecturas"
    orden = c.most_common()          # ranking
    valor, n = orden[0]
    segundo = (orden[1][1]
               if len(orden) > 1 else 0)
    detalle = f"{n} de {len(lecturas)}"
    if n >= 2 and n >= 2*segundo:
        return valor, detalle        # firme
    return None, "dudoso " + detalle

print(votar([18, 18, 18, 13, None, 18]))
print(votar([18, 13, 18, 13, 13, 18]))
print(votar([7, None, None]))
print(votar([None, None]))
```

### Traza

```text
(18, '4 de 6')
(None, 'dudoso 3 de 6')
(None, 'dudoso 1 de 3')
(None, 'sin lecturas')
```

El segundo caso empata y no se informa nada. Decir «no lo sé» es una respuesta válida de un algoritmo.

### Reto

Genera las 16 combinaciones de ajustes con una comprensión doble.

### Solución

```python
AJUSTES = [(bw, k)
           for bw in (35, 45, 60, 80)  # Hz
           for k in (.25, .32, .4, .5)]
print(len(AJUSTES), AJUSTES[:2])       # 4x4
```

Salida:

```text
16 [(35, 0.25), (35, 0.32)]
```

Es la misma lista `AJUSTES` de `kostka.py`.

## 4.5 Un tono que se mueve: Viterbi

### Concepto intuitivo

Si el radio no sigue el Doppler, el tono morse se desliza por el audio. Hay que seguir su rastro en el espectrograma sin saltar a cada chispazo de ruido.

### Fundamento

Elegir el máximo de cada instante salta con el ruido. El **algoritmo de Viterbi** busca la **trayectoria completa** con mayor puntaje: suma energía y cobra una multa por cada salto de frecuencia.

Es **programación dinámica**: para cada casilla guarda solo el mejor camino que llega a ella y de dónde vino. Al final recorre las huellas hacia atrás.

### Esquema

```text
 frecuencia
   4  .  .  .  .  9 <- chispazo falso
   3  .  .  .  5  .
   2  .  .  5  .  .   camino elegido:
   1  .  5  .  .  .   sube de a uno
   0  5  .  .  .  .
      0  1  2  3  4  tiempo
```

### Código Python

```python
def viterbi(E, salto=1, multa=1.0):
    """E[t][f] = energia. Devuelve ruta."""
    nf = len(E[0])
    mejor = list(E[0])           # puntaje
    huellas = []
    for fila in E[1:]:
        nuevo, atras = [], []
        for f in range(nf):
            vec = range(max(0, f-salto),
                        min(nf, f+salto+1))
            g = max(vec, key=lambda j:  # cerca
                    mejor[j] - multa*abs(f-j))
            nuevo.append(fila[f] + mejor[g]
                         - multa*abs(f-g))
            atras.append(g)      # huella
        mejor = nuevo
        huellas.append(atras)
    f = max(range(nf), key=mejor.__getitem__)
    ruta = [f]
    for atras in reversed(huellas):  # atras
        f = atras[f]             # retrocede
        ruta.append(f)
    return ruta[::-1]

# tono que sube, con un chispazo en t=2
E = [[0]*6 for _ in range(6)]
for t in range(6):
    E[t][t] = 5                  # senal
E[2][5] = 9                      # ruido

print("maximo:", [max(range(6),
      key=fila.__getitem__) for fila in E])
print("ruta  :", viterbi(E))
```

### Traza

```text
maximo: [0, 1, 5, 3, 4, 5]
ruta  : [0, 1, 2, 3, 4, 5]
```

El máximo por instante cayó en la trampa. La ruta no pudo saltar tres casillas en un paso, así que ignoró el chispazo.

### Reto

¿Qué pasa si permites saltos grandes y sin multa?

### Solución

```python
# sin restricciones vuelve a ser el maximo
print(viterbi(E, salto=5, multa=0.0))
```

Salida:

```text
[0, 1, 5, 3, 4, 5]
```

La restricción **es** el conocimiento: un satélite cambia de frecuencia poco a poco. La app aplica esta idea en `cwglide.py`.

## 4.6 SSTV: plegar el tiempo

### Concepto intuitivo

Una imagen SSTV llega línea por línea. Cada línea empieza con un pulso. Si el pulso se repite cada 150 ms, superponer todos los periodos lo hace sobresalir.

### Fundamento

El modo **Robot 36** usa 240 líneas de 150 ms. El pulso de sincronismo es un tono de 1200 Hz.

**Plegar** es calcular la fase `t % P` de cada instante y promediar por fase. El pulso real cae siempre en la misma casilla; el ruido se reparte. Se mide cuánto sobresale el pico con un **puntaje z**: pico menos media, dividido por la desviación.

### Esquema

```text
 periodo 1  ..#.......
 periodo 2  ......#...   ruido: al azar
 periodo 3  ..#.......
 periodo 4  ..#.......
            ----------
 suma       ..^....... <- sincronismo
```

### Código Python

```python
import numpy as np
rng = np.random.default_rng(3)
FS, P = 1000, 0.150            # simulado

def plegar(marcas, periodo, celdas=30):
    t = np.arange(len(marcas)) / FS
    fase = ((t % periodo)/periodo
            * celdas).astype(int)
    suma = np.bincount(fase, weights=marcas,
                       minlength=celdas)
    veces = np.bincount(fase,
                        minlength=celdas)  # n
    perfil = suma / np.maximum(veces, 1)
    z = (perfil.max()-perfil.mean()) \
        / (perfil.std() + 1e-9)
    return float(z), int(perfil.argmax())

ruido = (rng.random(6000) < 0.10) * 1.0
senal = ruido.copy()
for k in range(40):            # 40 lineas
    a = 60 + k*150             # desfase
    senal[a:a+9] = 1           # 9 ms

for nombre, m in (("ruido", ruido),
                  ("senal", senal)):
    z, celda = plegar(m, P)
    print(nombre, round(z, 1), celda)
z, _ = plegar(senal, 0.1530)   # periodo mal
print("mal P", round(z, 1))
```

### Traza

```text
ruido 2.7 17
senal 4.3 12
mal P 1.5
```

Con el periodo correcto el pico es evidente. Con un error del 2 % los pulsos se desparraman y el pico se hunde. Por eso `sstv.py` prueba varios periodos y se queda con el mejor.

### Reto

Busca el periodo correcto probando de 148 a 152 ms en pasos de 0,5.

### Solución

```python
periodos = [p/1000 for p in
            np.arange(148, 152.1, 0.5)]
mejor = max(periodos,           # el de
            key=lambda p: plegar(senal, p)[0])
print(round(mejor*1000, 1), "ms")
```

Salida:

```text
150.0 ms
```

El umbral de la app se fijó comparando el puntaje del ruido con el de señales SSTV. Los puntajes de este ejemplo no son comparables con los de la app.

## 4.7 SSTV: del tono al color

### Concepto intuitivo

Dentro de cada línea, el brillo viaja como frecuencia: tono grave es oscuro, tono agudo es claro. El color llega separado del brillo.

### Fundamento

1500 Hz es negro y 2300 Hz es blanco: la conversión es una **regla de tres** con recorte.

La imagen usa luminancia `Y` y dos diferencias de color, `R−Y` y `B−Y`. Robot 36 envía una sola de ellas en cada línea y se toma la otra de la vecina.

### Esquema

```text
 Hz    1500 -------- 1900 -------- 2300
 nivel    0 -------- 127.5 ------- 255
        negro        gris        blanco
```

### Código Python

```python
def recortar(v):
    return int(round(min(255, max(0, v))))

def nivel(hz):
    return min(255.0, max(
        0.0, (hz - 1500) / 800 * 255))

def rgb(y, ry, by):
    cr, cb = ry - 128, by - 128   # centrar
    r = y + 1.402*cr
    g = y - 0.344*cb - 0.714*cr
    b = y + 1.772*cb
    return tuple(map(recortar, (r, g, b)))

for hz in (1400, 1500, 1900, 2300):
    print(hz, "Hz ->", round(nivel(hz)))

print(rgb(128, 128, 128))         # gris
print(rgb(100, 200, 128))         # rojizo
```

### Traza

```text
1400 Hz -> 0
1500 Hz -> 0
1900 Hz -> 128
2300 Hz -> 255
(128, 128, 128)
(201, 49, 100)
```

Con las dos diferencias en 128, que es su cero, queda gris. Son los coeficientes que aplica `sstv.decodificar_tramo`.

### Reto

Escribe una función que reduzca 12 frecuencias a 3 puntos de imagen promediando por tramos.

### Solución

```python
import numpy as np
fi = np.array([1500]*4 + [1900]*4
              + [2300]*4)        # linea
puntos = fi.reshape(3, 4).mean(axis=1)
print([round(nivel(f)) for f in puntos])
```

Salida:

```text
[0, 128, 255]
```

La app conserva siempre una imagen **original**. Las versiones reparadas o mejoradas rellenan datos y sirven para mirar, no como prueba.

## 4.8 Melodías: de frecuencias a notas

### Concepto intuitivo

Algunos satélites transmiten una melodía. Para reconocerla hay que pasar de «frecuencia en cada instante» a «lista de notas».

### Fundamento

La música es **logarítmica**: subir una octava es doblar la frecuencia. La distancia en semitonos es `12 * log2(f2 / f1)`.

Una **nota** es un tramo con casi la misma altura que dura lo suficiente. Las notas cercanas en el tiempo forman un **grupo**. Recorrer la lista una vez basta para ambos pasos.

### Esquema

```text
 Hz  |       ____
     |  ____      ____
     | /              ____
     +-----------------------> tiempo
       nota1 nota2 nota3 nota4
       |------ un grupo -----|
```

### Código Python

```python
import math

NOMBRES = ["DO", "DO#", "RE", "RE#", "MI",
           "FA", "FA#", "SOL", "SOL#",
           "LA", "LA#", "SI"]

def nombre(hz):
    n = round(12*math.log2(hz/440)) + 57
    return NOMBRES[n % 12] + str(n // 12)

def notas(cuadros, paso=0.1, minimo=0.2):
    out, i = [], 0
    while i < len(cuadros):
        j = i                        # extiende
        while (j+1 < len(cuadros) and abs(
               12*math.log2(cuadros[j+1]
                    / cuadros[i])) < .5):
            j += 1
        dur = (j-i+1) * paso         # largo
        if dur >= minimo - 1e-9:     # dura
            out.append((nombre(cuadros[i]),
                        round(dur, 1)))
        i = j + 1
    return out

pista = ([494]*4 + [495]*1 + [523]*3
         + [900] + [587]*5)          # pico
for n in notas(pista):
    print(n)
```

### Traza

```text
('SI4', 0.5)
('DO5', 0.3)
('RE5', 0.5)
```

El valor suelto de 900 Hz duró demasiado poco y se descartó. La medida es relativa a la primera frecuencia de la nota, así que las pequeñas variaciones se absorben.

### Reto

Separa en grupos las notas con comienzo en 0, 0,5, 1,1, 6,0 y 6,4 segundos, con silencio máximo de 2 s.

### Solución

```python
def agrupar(inicios, hueco=2.0):
    grupos = [[inicios[0]]]         # abre
    for t in inicios[1:]:           # resto
        if t - grupos[-1][-1] > hueco:
            grupos.append([])       # nuevo
        grupos[-1].append(t)
    return grupos

print(agrupar([0, .5, 1.1, 6.0, 6.4]))
```

Salida:

```text
[[0, 0.5, 1.1], [6.0, 6.4]]
```

## 4.9 Rechazar falsas melodías

### Concepto intuitivo

Encontrar candidatos es fácil. Lo difícil es descartar los que **se parecen** a lo buscado y son otra cosa.

### Fundamento

Cada regla nació de un impostor real: una portadora que deriva, un barrido por corrección Doppler, un tono que parpadea y los escalones de un software que corrige cada 2 segundos. La app llegó a anunciar tres melodías que eran esos escalones.

La aritmética **modular** los delata: si muchas notas empiezan en la misma fase de un ciclo de 2 s, es una máquina.

### Esquema

```text
 candidato
   |-- recorre < 4.5 semitonos?  fuera
   |-- casi siempre sube o baja? fuera
   |-- una altura domina (60%)?  fuera
   |-- inicios cada 2 s justos?  fuera
   v
 melodia
```

### Código Python

```python
import math

def artefacto(notas):
    """notas: pares (inicio_s, hz)."""
    hz = [h for _, h in notas]
    n = len(hz)
    if 12*math.log2(max(hz)/min(hz)) < 4.5:  #1
        return "rango pequeno"
    pasos = [1 if b > a else -1
             for a, b in zip(hz, hz[1:])
             if a != b]
    if len(pasos) >= 3 and \
            abs(sum(pasos)) >= .8*len(pasos):
        return "barrido"
    # regla 3: una altura domina
    if n >= 6 and max(map(hz.count, hz)) \
            >= 0.6*n:
        return "una sola altura"
    fases = [t % 2.0 for t, _ in notas]
    if n >= 8 and max(sum(abs(f-g) < .1
        for g in fases) for f in fases) >= 5:
        return "escalones"
    return "parece melodia"    # paso todo

def prueba(hzs, cada):
    return artefacto(
        [(i*cada, h)
         for i, h in enumerate(hzs)])

print(prueba([700, 705, 710, 712], .4))
print(prueba([500, 560, 640, 720, 800], .4))
print(prueba([400]*5 + [600, 400], .37))
print(prueba([400, 600, 450, 650]*2, 2.0))
print(prueba([494, 494, 523, 587, 587,  # ok
              523, 494, 440], .37))
```

### Traza

```text
rango pequeno
barrido
una sola altura
escalones
parece melodia
```

El último ejemplo sube y baja con varias alturas y un ritmo sin relación con los 2 s. Esta versión simplifica la regla de las fases; la completa es `melodia._artefacto`.

### Reto

Una escala que solo sube se rechaza. ¿Qué precio tiene esa regla?

### Solución

```python
escala = [392, 440, 494, 523, 587]  # real
print(prueba(escala, 0.4))          # falla
```

Salida:

```text
barrido
```

Una melodía real que solo suba se perdería. Todo filtro cambia **falsos positivos** por **falsos negativos**. Elegir cuál duele menos es una decisión de diseño.

# Módulo 5: Algoritmos para los bits

## 5.1 De la onda a los bits

### Concepto intuitivo

Una radio digital envía dos estados. Tras demodular queda una señal que sube y baja. Hay que mirarla **en el momento justo** de cada símbolo.

### Fundamento

La telemetría de varios satélites va a 9600 baudios. A 48 000 muestras por segundo hay **5 muestras por símbolo**. No sabemos cuál es el mejor instante ni la velocidad exacta del reloj remoto.

La solución de la app es simple y robusta: **probar** varias fases y pequeños errores de reloj. El control de errores dirá cuál acertó.

### Esquema

```text
 muestras  |||||||||||||||||||||||||
 simbolos  [ 1 ][ 0 ][ 0 ][ 1 ][ 1 ]
 fase mala ^    ^    ^    ^    ^  bordes
 fase buena  ^    ^    ^    ^    ^ centro
```

### Código Python

```python
import numpy as np
rng = np.random.default_rng(5)
SPS = 5                          # por simbolo

bits = rng.integers(0, 2, 400)
onda = np.repeat(bits*2.0 - 1, SPS)
# canal: suaviza y mete ruido
onda = np.convolve(onda, np.ones(5)/5,
                   "same")
onda += rng.normal(0, 0.25, len(onda))

def muestrear(y, fase):
    return (y[fase::SPS] > 0).astype(int)

for fase in range(SPS):          # las 5
    r = muestrear(onda, fase)
    n = min(len(r), len(bits))
    mal = int((r[:n] != bits[:n]).sum())
    print(f"fase {fase}: {mal:3} errores")
```

### Traza

```text
fase 0:  40 errores
fase 1:   1 errores
fase 2:   0 errores
fase 3:   1 errores
fase 4:  43 errores
```

La fase del centro tiene muchos menos errores que las de los bordes. En una señal real no conoces los bits enviados: por eso se necesita una comprobación al final.

### Reto

La app prueba 10 fases, 3 relojes, 2 filtros de canal y 2 filtros de salida. ¿Cuántas variantes son?

### Solución

```python
from itertools import product
v = list(product(range(10),         # fases
                 (0, -60, 60),      # ppm
                 (7500, 10000),     # canal
                 (4800, 6000)))     # salida
print(len(v))                       # total
```

Salida:

```text
120
```

Esas 120 variantes por bloque están en `kostka.decodificar_g3ruh`.

## 5.2 NRZI: el dato está en el cambio

### Concepto intuitivo

En vez de decir «alto es 1», NRZI dice: **si el nivel cambia, es 0; si se mantiene, es 1**.

### Fundamento

Así no importa si el receptor invierte la señal, porque los cambios siguen siendo cambios. Decodificar es comparar cada nivel con el anterior.

La operación **XOR** (`^`) da 1 cuando dos bits son distintos. Es la protagonista de este módulo.

### Esquema

```text
 dato    1   0   0   1   1   0
 nivel 1 1   0   1   1   1   0
           | cambia cambia  |
           mantiene -> 1    cambia -> 0
```

### Código Python

```python
def nrzi_codificar(bits, nivel=1):
    out = []
    for b in bits:
        if b == 0:
            nivel ^= 1           # cambia
        out.append(nivel)
    return out

def nrzi_decodificar(niveles, previo=1):
    out = []
    for n in niveles:
        out.append(int(n == previo))  # igual=1
        previo = n
    return out

d = [1, 0, 0, 1, 1, 0]
n = nrzi_codificar(d)
inv = [x ^ 1 for x in n]         # al reves
print("dato    ", d)
print("niveles ", n)
print("normal  ", nrzi_decodificar(n))
print("invertido",
      nrzi_decodificar(inv, previo=0))
```

### Traza

```text
dato     [1, 0, 0, 1, 1, 0]
niveles  [1, 0, 1, 1, 1, 0]
normal   [1, 0, 0, 1, 1, 0]
invertido [1, 0, 0, 1, 1, 0]
```

La señal invertida da el mismo mensaje, con tal de invertir también el nivel de partida.

### Reto

¿Qué pasa si recibes un solo nivel equivocado?

### Solución

```python
malo = n.copy()                 # copia
malo[2] ^= 1                    # un error
r = nrzi_decodificar(malo)      # lee
print([i for i in range(len(d)) # donde
       if r[i] != d[i]])        # difiere
```

Salida:

```text
[2, 3]
```

Un error de canal se convierte en dos bits erróneos: el comparado y el siguiente.

## 5.3 El scrambler G3RUH

### Concepto intuitivo

Muchos ceros o unos seguidos confunden al receptor. El **scrambler** revuelve los bits para que parezcan aleatorios. El receptor los ordena de nuevo.

### Fundamento

Al enviar: `s[n] = d[n] XOR s[n-12] XOR s[n-17]`. Al recibir: `d[n] = r[n] XOR r[n-12] XOR r[n-17]`.

Funciona porque `a XOR b XOR b = a`. El receptor usa **lo que recibió**, así que se sincroniza solo después de 17 bits. A cambio, un error se multiplica por tres.

### Esquema

```text
 recibido r[n]
   |
   +--> [ retardo 12 ] --+
   |                     v
   +--> [ retardo 17 ] -XOR--> d[n]
   +---------------------^
```

### Código Python

```python
import numpy as np

def revolver(d):
    s = []
    for n, b in enumerate(d):
        a = s[n-12] if n >= 12 else 0
        c = s[n-17] if n >= 17 else 0
        s.append(b ^ a ^ c)    # realimenta
    return np.array(s, np.int8)

def ordenar(r):
    d = r.copy()               # vectorizado
    d[12:] ^= r[:-12]
    d[17:] ^= r[:-17]
    return d

datos = np.zeros(60, np.int8)  # aburrido
datos[0] = 1
s = revolver(datos.tolist())
print("unos enviados:", int(s.sum()))
print("recupera:",
      bool((ordenar(s) == datos).all()))

r = s.copy(); r[20] ^= 1       # un error
mal = np.flatnonzero(ordenar(r) != datos)
print("bits danados:", mal.tolist())
```

### Traza

```text
unos enviados: 10
recupera: True
bits danados: [20, 32, 37]
```

Un solo error aparece en las posiciones 20, 32 y 37: la original y sus dos ecos, a 12 y 17 bits. `ordenar` es casi idéntica a la primera mitad de `kostka._descifrar`.

### Reto

Demuestra con código que el receptor se recupera solo: empieza a escuchar en la mitad.

### Solución

```python
tarde = ordenar(s[25:])        # sin inicio
# despues de 17 bits coincide
print(bool((tarde[17:]
            == datos[25+17:]).all()))
```

Salida:

```text
True
```

## 5.4 Banderas y bits de relleno

### Concepto intuitivo

¿Dónde empieza y termina un mensaje en un río de bits? Con una **bandera** especial. Para que los datos no la imiten, se les inserta un bit extra.

### Fundamento

La bandera es `01111110`. Regla del emisor: **tras cinco unos seguidos, insertar un cero**. Así los datos nunca tienen seis unos. El receptor quita ese cero.

Es una pequeña **máquina de estados**: el único dato que recuerda es cuántos unos lleva.

### Esquema

```text
 datos     1 1 1 1 1 1 0
 enviado   1 1 1 1 1 0 1 0
                     ^ relleno
 bandera   0 1 1 1 1 1 1 0  (6 unos)
```

### Código Python

```python
BANDERA = "01111110"

def rellenar(bits):
    out, unos = "", 0
    for b in bits:
        out += b
        unos = unos + 1 if b == "1" else 0
        if unos == 5:
            out += "0"          # relleno
            unos = 0
    return out

def quitar(bits):
    return bits.replace("111110", "11111")

def enmarcar(bits):
    return BANDERA + rellenar(bits) + BANDERA

def extraer(rio):
    partes = rio.split(BANDERA)
    return [quitar(p) for p in partes[1:-1]
            if p]

msg = "1111111000111110"
rio = "0101" + enmarcar(msg) + "0011"
print("relleno:", rellenar(msg))
print("seis unos dentro?",
      "111111" in rellenar(msg))
print("recupera:", extraer(rio) == [msg])
```

### Traza

```text
relleno: 111110110001111100
seis unos dentro? False
recupera: True
```

Esta versión usa texto para verse clara. La app trabaja con arreglos de bytes y además rechaza tramos con siete unos o longitudes imposibles (`kostka._tramas_en_bits`).

### Reto

¿Cuántos bits extra añade el relleno a cien unos seguidos?

### Solución

```python
largo = len(rellenar("1" * 100))  # peor caso
print(largo - 100, "bits extra")  # sobrecosto
```

Salida:

```text
20 bits extra
```

## 5.5 El CRC: la huella del mensaje

### Concepto intuitivo

Antes de enviar, se calcula un número a partir de todos los bytes y se añade al final. El receptor lo recalcula. Si no coincide, algo llegó mal.

### Fundamento

El **CRC** trata el mensaje como un polinomio y calcula el resto de una división binaria. Con XOR y desplazamientos basta. AX.25 usa **CRC-16/X.25**: polinomio reflejado `0x8408`, valor inicial `0xFFFF` e inversión final.

Con 16 bits, un mensaje basura pasa con probabilidad de 1 en 65 536.

### Esquema

```text
 mensaje ----> CRC ----> [mensaje][crc]
                              |
 receptor: CRC(mensaje) == crc recibido ?
                 si: coherente
                 no: descartar
```

### Código Python

```python
def crc16_x25(datos):
    crc = 0xFFFF                  # inicio
    for byte in datos:
        crc ^= byte
        for _ in range(8):
            if crc & 1:           # sale un 1
                crc = (crc >> 1) ^ 0x8408
            else:
                crc >>= 1
    return crc ^ 0xFFFF           # invertir

# valor de prueba conocido del estandar
print(hex(crc16_x25(b"123456789")))

msg = b"HOLA SATELITE"
c = crc16_x25(msg)
fallos = 0
for i in range(len(msg)*8):       # cada bit
    m = bytearray(msg)
    m[i//8] ^= 1 << (i % 8)       # voltea
    fallos += crc16_x25(bytes(m)) == c
print("errores no vistos:", fallos)
```

### Traza

```text
0x906e
errores no vistos: 0
```

El primer valor, `0x906e`, es el de comprobación publicado para este CRC. Detectó todos los errores de un bit. Compara siempre tu implementación con un vector conocido.

### Reto

Si pruebas 100 000 candidatos al azar, ¿cuántos CRC válidos esperas por pura casualidad?

### Solución

```python
intentos = 100_000             # variantes
print(round(intentos / 65536, 2),
      "aciertos por azar")     # esperado
```

Salida:

```text
1.53 aciertos por azar
```

Es la lección más importante del proyecto. Quien prueba muchas variantes **fabrica** aciertos. Por eso hacen falta segundas barreras.

## 5.6 Las direcciones AX.25

### Concepto intuitivo

Una trama dice quién la envía y para quién. Leer direcciones con sentido es una segunda prueba de que no es basura.

### Fundamento

Cada dirección ocupa 7 bytes: 6 caracteres **desplazados un bit** a la izquierda y un byte final. Ese último byte lleva un número de estación, el **SSID**, y una marca de «última dirección».

La app exige que los indicativos tengan caracteres legales. Una trama con CRC correcto y direcciones ilegibles se cuenta como **descartada**.

### Esquema

```text
 | destino 7 | origen 7 | 0x03 | 0xF0 |
 | informacion ...            | crc 2 |

 byte final:  e r r s s s s f
              ssid ---^     ^ ultima?
```

### Código Python

```python
import re

def codificar(call, ssid=0, ultima=False):
    letras = call.ljust(6)
    cuerpo = bytes(ord(c) << 1
                   for c in letras)
    fin = 0x60 | (ssid << 1) | int(ultima)
    return cuerpo + bytes([fin])

def leer(b):
    call = "".join(chr(x >> 1)
                   for x in b[:6]).strip()
    if not re.fullmatch(r"[A-Z0-9]{1,6}",
                        call):
        return None              # ilegible
    ssid = (b[6] >> 1) & 0x0F
    return f"{call}-{ssid}" if ssid else call

trama = (codificar("CQ") +
         codificar("N0CALL", 7, True) +
         bytes([0x03, 0xF0]) + b"hola")

print("destino", leer(trama[0:7]))
print("origen ", leer(trama[7:14]))
print("info   ", trama[16:])
print("basura ", leer(bytes(
    [200, 3, 90, 7, 41, 9, 0])))
```

### Traza

```text
destino CQ
origen  N0CALL-7
info    b'hola'
basura  None
```

`N0CALL` es un indicativo de relleno, el que trae la app antes de configurarla.

### Reto

Reúne las piezas: acepta una trama solo si tiene CRC válido **y** dos direcciones legibles.

### Solución

```python
def crc(d):                      # de 5.5
    c = 0xFFFF
    for x in d:
        c ^= x
        for _ in range(8):       # 8 bits
            c = (c >> 1) ^ (0x8408
                            if c & 1 else 0)
    return c ^ 0xFFFF

def aceptar(f):
    cuerpo, fcs = f[:-2], f[-2:]
    return (crc(cuerpo) ==
            int.from_bytes(fcs, "little")
            and bool(leer(cuerpo[:7]))
            and bool(leer(cuerpo[7:14])))

buena = trama + crc(trama).to_bytes(
    2, "little")                 # byte bajo
print(aceptar(buena),            # ok
      aceptar(buena[:-1] + b"?"))
```

Salida:

```text
True False
```

## 5.7 La cadena completa

### Concepto intuitivo

Cada paso anterior es un eslabón. Juntos transforman una onda ruidosa en un mensaje verificado.

### Fundamento

El orden del receptor es el inverso del emisor: muestrear, deshacer el scrambler, deshacer NRZI, buscar banderas, quitar relleno, armar bytes y comprobar el CRC. Los bytes van con el **bit menos significativo primero**.

Probar el viaje de ida y vuelta con tus propias funciones es útil, pero tiene un punto ciego: si ambas comparten un error, pasa la prueba. Por eso conviene comparar con un programa independiente.

### Esquema

```text
 emisor:  bytes+crc > relleno > banderas
            > NRZI > scrambler > onda
 receptor: onda > muestreo > descramble
            > NRZI > banderas > relleno
            > bytes > CRC ?
```

### Código Python

```python
import numpy as np

def crc(d):
    c = 0xFFFF
    for x in d:
        c ^= x
        for _ in range(8):
            c = (c >> 1) ^ (0x8408
                            if c & 1 else 0)
    return c ^ 0xFFFF           # fin CRC

def emitir(msg):
    todo = msg + crc(msg).to_bytes(2, "little")
    bits = "".join(f"{b:08b}"[::-1]
                   for b in todo)    # LSB
    r, unos = "", 0
    for b in bits:                   # relleno
        r += b
        unos = unos + 1 if b == "1" else 0
        if unos == 5:
            r += "0"; unos = 0
    rio = "01111110"*8 + r + "01111110"*8
    nivel, s = 1, []
    for b in rio:                    # NRZI
        nivel ^= (b == "0")
        a = s[-12] if len(s) >= 12 else 0
        c = s[-17] if len(s) >= 17 else 0
        s.append(nivel ^ a ^ c)      # mezcla
    return np.array(s, np.int8)

def recibir(r):
    d = r.copy()
    d[12:] ^= r[:-12]; d[17:] ^= r[:-17]
    bits = "1" + "".join(
        "1" if x == y else "0"
        for x, y in zip(d[1:], d[:-1]))
    for p in bits.split("01111110"):
        p = p.replace("111110", "11111")  # -0
        if len(p) < 24 or len(p) % 8:
            continue                 # raro
        b = bytes(int(p[i:i+8][::-1], 2)
                  for i in range(0, len(p), 8))
        if crc(b[:-2]) == int.from_bytes(
                b[-2:], "little"):
            return b[:-2]            # valida

msg = b"TELEMETRIA: T=21,V=4100"
aire = emitir(msg)
print("bits en el aire:", len(aire))
print("recibido:", recibir(aire))
print("invertido:", recibir(1 - aire))
roto = aire.copy(); roto[150] ^= 1
print("con 1 error:", recibir(roto))
```

### Traza

```text
bits en el aire: 329
recibido: b'TELEMETRIA: T=21,V=4100'
invertido: b'TELEMETRIA: T=21,V=4100'
con 1 error: None
```

La señal invertida se lee igual. Con un solo bit equivocado no hay mensaje: un CRC detecta, **no corrige**.

### Reto

Escribe un control negativo: pasa 300 secuencias aleatorias de 2000 bits y cuenta cuántas «tramas» salen.

### Solución

```python
rng = np.random.default_rng(11)   # semilla
falsas = sum(
    recibir(rng.integers(0, 2, 2000)
            .astype(np.int8)) is not None
    for _ in range(300))          # ruido
print("tramas inventadas:", falsas)
```

Salida:

```text
tramas inventadas: 0
```

## 5.8 Telemetría: dar nombre a los números

### Concepto intuitivo

Muchas balizas envían texto separado por comas. Cada posición tiene un significado y, a veces, un factor de escala.

### Fundamento

Se describe el formato como una **tabla de datos**: nombre, unidad y escala. El código recorre la tabla. Para soportar otro formato cambias la tabla, no la lógica.

Si el número de campos no coincide, la app avisa y conserva el valor crudo. No hay que forzar datos en columnas equivocadas.

### Esquema

```text
 "U,3600,2150"      tabla del formato
   |   |    |       ("tipo",   "",  None)
   |   |    +-----> ("temp",  "C",  0.01)
   |   +----------> ("uptime","s",  None)
   +--------------> ("tipo",   "",  None)
```

### Código Python

```python
FORMATO = [("tipo", "", None),
           ("uptime", "s", None),
           ("temp", "C", 0.01),
           ("bateria", "V", 0.001)]

def numero(v):
    try:
        return int(v)
    except ValueError:
        return v                   # crudo

def parsear(texto):
    vals = texto.split(",")
    aviso = (len(vals) != len(FORMATO))
    campos = []
    for (nom, uni, esc), v in zip(FORMATO,
                                  vals):
        x = numero(v)
        if esc and isinstance(x, int):  # num
            x = round(x * esc, 3)  # escala
        campos.append((nom, x, uni))
    return campos, aviso

for t in ("U,3600,2150,4100",
          "U,3600,21?0"):
    campos, aviso = parsear(t)
    for c in campos:
        print(*c)
    print("formato raro:", aviso)
```

### Traza

```text
tipo U 
uptime 3600 s
temp 21.5 C
bateria 4.1 V
formato raro: False
tipo U 
uptime 3600 s
temp 21?0 C
formato raro: True
```

El formato y las escalas de este ejemplo son inventados. En la app, las definiciones siguen la documentación pública del satélite.

### Reto

Convierte un valor RSSI crudo con `valor / 2 - 134`.

### Solución

```python
def rssi_dbm(v):             # formula
    return v / 2 - 134

print(rssi_dbm(40), "dBm")   # ejemplo
```

Salida:

```text
-114.0 dBm
```

## 5.9 Buscar lo que ya conoces: correlación

### Concepto intuitivo

Si sabes cómo empieza un mensaje, puedes deslizar ese patrón sobre la señal y ver dónde encaja mejor, aunque el ruido sea fuerte.

### Fundamento

La **correlación** multiplica punto a punto y suma. Da un valor grande cuando las dos señales se parecen. Un patrón de `N` símbolos reúne energía de `N` mediciones, y esa suma es lo que vence al ruido.

La app lo usa para hallar la cabecera conocida de una trama débil. Como la cabecera la pone el programa, **encontrarla no prueba nada** por sí solo.

### Esquema

```text
 senal    ~~~~~~~~[patron oculto]~~~~~~
 patron   [patron] ->  ->  ->
 puntaje  ______________/\______________
                        ^ aqui
```

### Código Python

```python
import numpy as np
rng = np.random.default_rng(4)

patron = rng.choice([-1.0, 1.0], 128)
senal = rng.normal(0, 2.0, 2000)  # ruido 2x
senal[700:828] += patron          # oculto

c = np.correlate(senal, patron, "valid")
k = int(c.argmax())
resto = np.delete(c, range(k-5, k+6))
print("posicion:", k)
print("pico    :", round(float(c[k])))
print("2do     :", round(float(resto.max())))

solo = rng.normal(0, 2.0, 2000)   # control
cc = np.correlate(solo, patron, "valid")
print("sin senal, max:",
      round(float(cc.max())))
```

### Traza

```text
posicion: 700
pico    : 125
2do     : 69
sin senal, max: 73
```

Las muestras de ruido son mayores que el patrón y aun así el pico aparece en su sitio. El control sin señal muestra hasta dónde llega el azar. El umbral debe quedar por encima.

### Reto

Repite con un patrón de solo 16 símbolos, tomado del anterior.

### Solución

```python
corto = patron[:16]               # menos
c2 = np.correlate(senal, corto, "valid")
print(int(c2.argmax()) == 700,    # acierta?
      round(float(c2[700])),      # en sitio
      round(float(c2.max())))     # maximo
```

Salida:

```text
False 21 29
```

Con pocos símbolos, el ruido produce puntajes tan altos como el patrón real. En una prueba del proyecto, un puntaje débil casi no separaba una cabecera correcta de una errónea. Esos indicativos eran ruido y no se citaron.

## 5.10 Búsqueda en haz

### Concepto intuitivo

Con señal muy débil no se puede decidir bit por bit. Se construyen muchos mensajes posibles en paralelo y solo sobreviven los más probables.

### Fundamento

Una búsqueda completa crece sin límite: con 16 símbolos y 20 posiciones hay más de 10 elevado a 24 textos. La **búsqueda en haz** conserva solo los `K` mejores tras cada paso.

Cada candidato suma dos puntajes: cuánto explica la señal y cuán **plausible** es el texto. Cuidado: una preferencia fuerte puede escribir lo que tú esperabas.

### Esquema

```text
 paso 1     paso 2       paso 3
  "1" 0.9 -> "12" 1.7 -> "12," 2.5  quedan
  "7" 0.6 -> "72" 1.4    ...        los K
  "x" 0.1    (podado)               mejores
```

### Código Python

```python
import numpy as np
rng = np.random.default_rng(18)
ALFA = "0123456789,ABCDE"
CODIGO = {c: np.array(
    [1.0 if i >> k & 1 else -1.0
     for k in range(4)])
    for i, c in enumerate(ALFA)}

real = "21,305,7,98"
ruido = 0.65
rx = [CODIGO[c] + rng.normal(0, ruido, 4)
      for c in real]

def haz(rx, k=50, gusto=0.0):
    caminos = [(0.0, "")]
    for trozo in rx:
        nuevos = []
        for p, texto in caminos:
            for c in ALFA:           # extiende
                d = trozo - CODIGO[c]
                q = p - float(d @ d) \
                    / (2*ruido**2)
                if c in "0123456789,":
                    q += gusto       # es CSV
                nuevos.append((q, texto + c))
        nuevos.sort(reverse=True)
        caminos = nuevos[:k]         # poda
    return caminos[0][1]

def aciertos(t):
    return sum(a == b for a, b in zip(t, real))

for g in (0.0, 1.5):
    t = haz(rx, gusto=g)
    print(f"gusto {g}: {t}",
          f"{aciertos(t)}/{len(real)}")
```

### Traza

```text
gusto 0.0: 21A305,7,A8 9/11
gusto 1.5: 21,305,7,98 11/11
```

Aquí la preferencia corrige dos letras que el ruido había colado. Elegí este ruido de ejemplo para que el efecto se vea: no siempre ayuda. Además cada símbolo es independiente, así que el haz equivale a decidir uno por uno. En la app, el scrambler **encadena** los bits y por eso el haz es necesario.

### Reto

¿Qué escribe con una preferencia exagerada si le das puro ruido?

### Solución

```python
nada = [rng.normal(0, ruido, 4)    # sin senal
        for _ in range(11)]
print(haz(nada, gusto=20))         # forzado
```

Salida:

```text
20501,87282
```

De la nada sale un texto con forma de CSV. Por eso la lectura débil de KOSTKA se presenta como **por confirmar**. Se exige acuerdo entre configuraciones y ventaja sobre un indicativo falso. Allí el CRC se calcula dentro de la búsqueda, así que no verifica nada.

## 5.11 AO-73: elevar al cuadrado

### Concepto intuitivo

En BPSK, cada bit invierte la fase. La portadora salta todo el tiempo y no se ve. Un truco la hace aparecer: multiplicar la señal por sí misma.

### Fundamento

Los datos valen `+1` o `-1`, y su cuadrado siempre es `+1`. Al elevar la señal compleja al cuadrado, los datos **desaparecen** y queda una línea al **doble** de la frecuencia.

AO-73 envía 1200 símbolos por segundo con un corrector de errores potente. La app usa el corrector de gr-satellites y escribió su propio demodulador para entregarle más variantes.

### Esquema

```text
 z      = datos(+1/-1) x portadora(f)
 z*z    =   (+1)       x portadora(2f)

 espectro de z      espectro de z*z
   __/~~~~\__              |
   ancho, sin pico    ____ |____ pico en 2f
```

### Código Python

```python
import numpy as np
rng = np.random.default_rng(8)
FS, BAUD = 9600, 1200

bits = rng.choice([-1, 1], 1200)  # 1 s
datos = np.repeat(bits, FS//BAUD)
t = np.arange(len(datos)) / FS
f0 = 437.0                        # corrida
z = datos*np.exp(2j*np.pi*f0*t)
z += (rng.normal(0, .5, len(z))
      + 1j*rng.normal(0, .5, len(z)))

def pico(s):
    mag = np.abs(np.fft.fft(s))
    f = np.fft.fftfreq(len(s), 1/FS)
    k = mag.argmax()
    return (float(f[k]),
            mag[k] / np.median(mag))

for nom, s in (("z", z), ("z*z", z*z)):
    f, r = pico(s)
    print(f"{nom:4}{f:8.0f} Hz  {r:5.1f}x")
print("portadora:", pico(z*z)[0] / 2)
```

### Traza

```text
z        489 Hz   11.8x
z*z      874 Hz   74.2x
portadora: 437.0
```

La columna `x` dice cuánto sobresale el pico sobre el fondo. En `z*z` es mucho más claro y está en el doble de la portadora.

### Reto

Quita la portadora estimada y recupera los bits con el signo.

### Solución

```python
fe = pico(z*z)[0] / 2           # estimada
base = z*np.exp(-2j*np.pi*fe*t)
rx = np.sign(base.real.reshape(
    -1, 8).sum(axis=1))         # integra
mal = min((rx != bits).sum(),   # normal
          (rx != -bits).sum())  # invertida
print("errores:", int(mal))
```

Salida:

```text
errores: 0
```

El cuadrado pierde el signo, así que la señal puede quedar invertida. Además, la grabación real mostró un reloj de unos 1202,5 símbolos por segundo en vez de 1200. Por eso la app **mide** el reloj.

## 5.12 Rectas que ignoran impostores: RANSAC

### Concepto intuitivo

La portadora se mueve en línea casi recta, pero algunas mediciones agarran otra señal. Un ajuste normal se tuerce por culpa de ellas.

### Fundamento

**RANSAC** repite: elige dos puntos al azar, traza la recta y cuenta cuántos puntos quedan cerca. Gana la recta con más apoyo. Después se ajusta solo con esos puntos.

La app añade conocimiento físico: descarta rectas con una deriva imposible.

### Esquema

```text
 Hz |  x                  x  <- impostor
    |  o  o
    |        o  o
    |              o  o    o: apoyan
    |     x              o
    +--------------------------> t
```

### Código Python

```python
import numpy as np
rng = np.random.default_rng(6)

t = np.arange(0, 60, 2.0)
f = 900 - 1.5*t + rng.normal(0, 2, len(t))
f[::5] += rng.uniform(150, 400,
                      len(f[::5]))  # impostor

def ransac(t, f, vueltas=300, cerca=6):
    mejor = None
    for _ in range(vueltas):
        i, j = rng.choice(len(t), 2,
                          replace=False)
        m = (f[j]-f[i]) / (t[j]-t[i])
        if abs(m) > 3:               # fisica
            continue
        ok = np.abs(f - (f[i]
             + m*(t-t[i]))) < cerca
        if mejor is None or \
                ok.sum() > mejor.sum():
            mejor = ok
    return np.polyfit(t[mejor], f[mejor], 1)

m, b = np.polyfit(t, f, 1)
print(f"normal  {m:+.2f} Hz/s  {b:.0f}")
m, b = ransac(t, f)
print(f"ransac  {m:+.2f} Hz/s  {b:.0f}")
print("verdad  -1.50 Hz/s  900")
```

### Traza

```text
normal  -2.37 Hz/s  985
ransac  -1.51 Hz/s  901
verdad  -1.50 Hz/s  900
```

El ajuste normal se desvía por los impostores. RANSAC recupera casi la recta verdadera.

### Reto

¿Qué probabilidad hay de que un par al azar sea limpio si el 80 % de los puntos son buenos?

### Solución

```python
p = 0.8 * 0.8                    # dos buenos
print(round(p, 2))
# probabilidad de fallar 20 veces seguidas
print(f"{(1 - p)**20:.1e}")
```

Salida:

```text
0.64
1.3e-09
```

## 5.13 Comprobar con la física: GPS

### Concepto intuitivo

Algunas balizas de T.MicroSat incluyen la posición que mide el propio satélite. Compararla con la órbita calculada es una comprobación **desde fuera** del decodificador.

### Fundamento

La posición viene en coordenadas **ECEF**: `X, Y, Z` en metros desde el centro de la Tierra. La distancia entre dos puntos es la raíz de la suma de cuadrados.

La app guarda la **diferencia** en kilómetros y no la posición, porque la posición del satélite en el instante de recepción ayuda a ubicar la estación. La interpretación de esos campos es propia; el operador no la ha confirmado.

### Esquema

```text
 GPS de la trama      orbita (TLE + hora)
      (X,Y,Z)              (x,y,z)
         \                   /
          +--- distancia ---+
                  |
         pequena: coherente
         grande : descartar
```

### Código Python

```python
import math

def distancia_km(a, b):
    return math.dist(a, b) / 1000   # metros

def evaluar(gps, orbita, limite=50):
    d = distancia_km(gps, orbita)
    if d >= limite:
        return None                 # no usar
    return round(d, 2)              # solo esto

orbita = (6_871_000.0, 0.0, 0.0)    # ficticia
bueno = (6_871_600.0, 700.0, 0.0)
malo = (6_871_000.0, 90_000.0, 0.0)
print(evaluar(bueno, orbita), "km")
print(evaluar(malo, orbita))
v = 7.6                             # km/s
print("1 s de error:", v, "km")
```

### Traza

```text
0.92 km
None
1 s de error: 7.6 km
```

Un satélite bajo avanza varios kilómetros por segundo. Un reloj atrasado un segundo ya produce una diferencia de ese tamaño, aunque todo lo demás esté bien.

### Reto

Si la diferencia es de 15 km y se debiera solo al reloj, ¿cuántos segundos serían?

### Solución

```python
print(round(15 / v, 1), "s")   # despeje
```

Salida:

```text
2.0 s
```

Es una hipótesis, no un diagnóstico: un TLE viejo produce el mismo síntoma.

# Módulo 6: La aplicación completa

## 6.1 Arquitectura por capas

### Concepto intuitivo

La aplicación es como un taller: una ventanilla recibe el pedido, un jefe lo reparte, los especialistas trabajan y alguien arma el informe.

### Fundamento

Las capas de RadioPases son:

- Interfaz: la página en el navegador.
- Servidor: `server.py`.
- Director: `analyze.py`.
- Especialistas: un módulo por señal.
- Base: configuración, audio, entrada y órbita.
- Salidas: informe, correo y publicaciones.

La regla útil es la **dirección de las llamadas**: los especialistas no saben que existe una web. Así se pueden probar solos.

### Esquema

```text
 navegador
    | JSON por HTTP
 server.py ------------------+
    |                        |
 analyze.py            informe, publish
    |
 sstv  cw  melodia  kostka  funcube
    |
 config   audio   entrada   sat
```

### Código Python

```python
LLAMA = {                      # quien usa a
    "web": ["server"],
    "server": ["analyze", "informe"],
    "analyze": ["sstv", "cw", "sat"],
    "informe": ["config"],
    "sstv": [], "cw": [],
    "sat": ["config"], "config": [],
}

def alcanza(origen, destino, vistos=None):
    """Hay camino de origen a destino?"""
    vistos = vistos or set()
    for m in LLAMA[origen]:        # vecinos
        if m == destino:
            return True        # coincide
        if m not in vistos:
            vistos.add(m)          # marca
            if alcanza(m, destino, vistos):
                return True        # coincide
    return False

# un ciclo seria una mala senal
ciclos = [m for m in LLAMA if alcanza(m, m)]
print("ciclos:", ciclos)
print("web llega a config?",
      alcanza("web", "config"))
print("sstv conoce server?",
      alcanza("sstv", "server"))
```

### Traza

```text
ciclos: []
web llega a config? True
sstv conoce server? False
```

Esto es un recorrido en profundidad sobre un **grafo**. El diccionario del ejemplo es una versión reducida del mapa real.

### Reto

Lista qué módulos dependen directamente de `config`.

### Solución

```python
usan = sorted(m for m, v in LLAMA.items()
              if "config" in v)   # directos
print(usan)                       # lista
```

Salida:

```text
['informe', 'sat']
```

## 6.2 El director y el veredicto

### Concepto intuitivo

Una función dirige el análisis completo. No decodifica nada: decide qué etapas corren, en qué orden y qué se concluye.

### Fundamento

`analyze.analizar` prepara la hora y la órbita, crea la carpeta, ejecuta buscadores según el satélite, hace figuras y elige el veredicto.

El veredicto es la **primera** regla que se cumple, ordenada de la evidencia más fuerte a la más débil. La primera de todas es física: si el satélite nunca estuvo sobre el horizonte, no hay señal posible.

### Esquema

```text
 1 nunca sobre el horizonte
 2 tramas verificadas
 3 lectura especifica del satelite
 4 imagen
 5 melodia
 6 CW tentativo
 7 indicios / portadora
 8 sin resultados
 (mas arriba gana)
```

### Código Python

```python
REGLAS = [
 (lambda r: r["elev_max"] <= 0,
  "SIN SENAL POSIBLE"),
 (lambda r: r.get("tramas"),
  "TELEMETRIA DECODIFICADA"),
 (lambda r: r.get("imagen"),
  "SSTV RECIBIDA"),
 (lambda r: r.get("melodia"),    # 4a
  "MELODIA RECIBIDA"),
 (lambda r: r.get("cw"),
  "CW (lectura tentativa)"),
 (lambda r: True,
  "SIN RESULTADOS"),
]

def veredicto(r):
    return next(texto
                for cumple, texto in REGLAS
                if cumple(r))   # la primera

for caso in (
    {"elev_max": -3, "imagen": True},
    {"elev_max": 40, "cw": "DE X",
     "melodia": True},
    {"elev_max": 12}):
    print(veredicto(caso))
```

### Traza

```text
SIN SENAL POSIBLE
MELODIA RECIBIDA
SIN RESULTADOS
```

El primer caso es notable: aunque «hay imagen», el satélite no estaba. Esa imagen no puede venir de él. La lista real de la app tiene más reglas.

### Reto

La interfaz de la app pinta de verde todo veredicto que contenga la palabra `TRAMA`. Encuentra el problema.

### Solución

```python
v = "POSIBLE TRAMA DIGITAL: revisar"
verde = "TRAMA" in v          # regla simple
print("verde:", verde)        # engana
```

Salida:

```text
verde: True
```

Un resultado dudoso sale en verde. Es un fallo conocido y **sin corregir** en la versión 7.4. Mejor que buscar palabras es guardar un campo con el nivel de confianza.

## 6.3 Usar programas externos

### Concepto intuitivo

Python puede pedir a otro programa que haga un trabajo y leer lo que responde.

### Fundamento

`subprocess.run` recibe una **lista** de argumentos. Cada elemento llega intacto, así que un nombre con espacios no se rompe ni se interpreta como una orden.

Hay que revisar el **código de salida**: cero suele significar éxito. La app lo hace con FFmpeg. En la decodificación digital genérica no lo hace, y por eso un fallo de gr_satellites parece «cero tramas».

### Esquema

```text
 Python --- lista de argumentos ---> programa
 Python <--- stdout, stderr, codigo -+

 codigo 0  -> leer resultado
 codigo !=0 -> avisar el error
```

### Código Python

```python
import subprocess, sys

def correr(codigo, *args):
    r = subprocess.run(
        [sys.executable, "-c", codigo, *args],
        capture_output=True, text=True)
    if r.returncode:              # fallo
        ultima = r.stderr.strip() \
            .splitlines()[-1]
        raise RuntimeError(ultima[:40])
    return r.stdout.strip()

eco = "import sys; print(sys.argv[1])"
print(correr(eco, "mi pase & dir.wav"))

try:                              # protege
    correr("raise ValueError('roto')")
except RuntimeError as e:
    print("aviso:", e)
```

### Traza

```text
mi pase & dir.wav
aviso: ValueError: roto
```

El `&` llegó como texto. Con una sola cadena y `shell=True`, el sistema lo habría tomado como una orden.

### Reto

Añade un tiempo máximo y captura el caso en que se excede.

### Solución

```python
try:                              # protege
    subprocess.run(
        [sys.executable, "-c",    # lento
         "import time; time.sleep(9)"],
        timeout=1)                # limite
except subprocess.TimeoutExpired:
    print("tardo demasiado")      # aviso
```

Salida:

```text
tardo demasiado
```

## 6.4 Controles de ruido

### Concepto intuitivo

Si tu método «encuentra» mensajes donde no puede haberlos, no puedes creerle cuando los encuentra donde sí.

### Fundamento

Fue nuestra primera gran lección. Con gr_satellites aparecieron paquetes cortos que parecían datos. Aparecían a un ritmo parecido **sobre ruido puro**. Hubo que retractarse.

Un buen control conserva lo irrelevante y destruye el mensaje. La app crea audios con el **mismo espectro y fases al azar**. En los decodificadores propios se usó además la grabación **invertida en el tiempo**.

### Esquema

```text
 audio real ----> decodificador --> N reales
 audio sin
 mensaje -------> el mismo -------> N control

 N control parecido a N real: no hay prueba
 N control = 0 y N real > 0 : buena senal
```

### Código Python

```python
import numpy as np
rng = np.random.default_rng(1)

def fases_al_azar(x):
    X = np.fft.rfft(x)
    ph = np.exp(2j*np.pi*rng.random(len(X)))
    ph[0] = ph[-1] = 1           # reales
    return np.fft.irfft(X*ph, len(x))

x = np.zeros(4096)
x[1000:1100] = 1.0               # un mensaje
y = fases_al_azar(x)

mx = np.abs(np.fft.rfft(x))      # tamanos
my = np.abs(np.fft.rfft(y))
print("mismo espectro:",
      bool(np.allclose(mx, my)))

def concentracion(s):
    e = np.convolve(s*s, np.ones(100),
                    "valid")     # 100 m.
    return round(float(e.max()/(s*s).sum()), 2)

print("real   ", concentracion(x))
print("control", concentracion(y))
```

### Traza

```text
mismo espectro: True
real    1.0
control 0.19
```

El control tiene las mismas frecuencias con la misma fuerza, pero el mensaje quedó esparcido por todo el tiempo.

### Reto

Escribe la regla que decide si hay evidencia: más tramas reales que en cualquier control.

### Solución

```python
def hay_evidencia(real, controles):
    # exige superar a todos y ser > 0
    return real > max(controles, default=0)

print(hay_evidencia(5, [6, 4]),   # no
      hay_evidencia(12, [0, 0]))  # si
```

Salida:

```text
False True
```

Esta regla es mínima, no una prueba estadística. En la app, los controles se **muestran**, pero no descartan tramas solos: la persona debe compararlos.

## 6.5 Un servidor web local

### Concepto intuitivo

La interfaz es una página, pero el trabajo pesado está en Python. Un pequeño servidor en tu computadora los conecta.

### Fundamento

Un **servidor HTTP** espera peticiones y responde. Una **ruta** como `/api/perfil` dice qué se pide. **GET** consulta y **POST** envía datos. La respuesta usa **JSON**.

La app usa solo la biblioteca estándar: `ThreadingHTTPServer`, que atiende cada petición en un hilo. No hay framework web.

### Esquema

```text
 navegador                 Python
    | GET /api/perfil         |
    |------------------------>|
    |      200 + JSON         |
    |<------------------------|
      todo en 127.0.0.1
```

### Código Python

```python
import json, threading, urllib.request
from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer)

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        ok = self.path == "/api/perfil"
        obj = ({"indicativo": "N0CALL"} if ok
               else {"error": "no existe"})
        b = json.dumps(obj).encode()
        self.send_response(200 if ok else 404)
        self.send_header("Content-Length",  # n
                         str(len(b)))
        self.end_headers()
        self.wfile.write(b)      # cuerpo
    def log_message(self, *a):   # silencio
        pass

srv = ThreadingHTTPServer(
    ("127.0.0.1", 0), H)         # 0 = libre
threading.Thread(target=srv.serve_forever,
                 daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_port}"
abrir = urllib.request.build_opener(
    urllib.request.ProxyHandler({}))

def pedir(ruta):
    try:
        with abrir.open(URL + ruta) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

print(*pedir("/api/perfil"))
print(*pedir("/api/otra"))
```

### Traza

```text
200 {"indicativo": "N0CALL"}
404 {"error": "no existe"}
```

El puerto `0` pide al sistema uno libre. La app usa el 8765 y, si está ocupado, prueba otros. Hay un fallo conocido sin corregir en Windows: una segunda copia puede tomar el mismo puerto sin error, y su enlace responde que falta la clave.

### Reto

Cierra el servidor correctamente.

### Solución

```python
srv.shutdown()          # deja de atender
srv.server_close()      # libera el puerto
print("cerrado")        # confirma
```

Salida:

```text
cerrado
```

## 6.6 Quién puede entrar

### Concepto intuitivo

«Solo en mi computadora» no basta. Una página web abierta en tu navegador, u otro programa, podrían intentar usar la app.

### Fundamento

La app tiene dos barreras. Primera: comprobar las cabeceras `Host` y `Origin`, para rechazar páginas ajenas. Segunda: una **clave de sesión** aleatoria, nueva en cada arranque. Llega en el enlace y se guarda en una cookie.

Las claves se comparan con `secrets.compare_digest`, que no revela por el tiempo de respuesta cuántos caracteres acertaste. La clave no protege contra programas que ya corren con tu usuario.

### Esquema

```text
 peticion
   | Host y Origin locales?  no --> 403
   v si
   | cookie con la clave?    no --> 401
   v si
 atender
```

### Código Python

```python
import secrets
from urllib.parse import urlparse

CLAVE = secrets.token_urlsafe(32)
PUERTO = 8765

def es_local(h):
    host = h.get("Host", "")
    origen = h.get("Origin")
    return (host.split(":")[0] in
            ("127.0.0.1", "localhost")
            and (not origen or
                 urlparse(origen).netloc
                 == host))     # coincide

def autorizado(h):
    for trozo in h.get("Cookie", "") \
            .split(";"):
        n, _, v = trozo.strip().partition("=")
        if n == f"rp_clave_{PUERTO}" and \
                secrets.compare_digest(
                v.encode(), CLAVE.encode()):
            return True        # coincide
    return False

def decidir(h):
    if not es_local(h):
        return 403
    return 200 if autorizado(h) else 401

yo = {"Host": "127.0.0.1:8765"}
con = dict(yo, Cookie=f"rp_clave_8765={CLAVE}")
print("sin clave  ", decidir(yo))
print("con clave  ", decidir(con))
print("otra pagina", decidir(
    dict(con, Origin="http://malo.example")))
print("clave falsa", decidir(
    # una clave inventada
    dict(yo, Cookie="rp_clave_8765=abc")))
```

### Traza

```text
sin clave   401
con clave   200
otra pagina 403
clave falsa 401
```

El ataque con otra página se rechaza aunque lleve la cookie correcta. Esta protección llegó con la versión 7.2, tras revisar el código y probar que otro programa local podía usar toda la API.

### Reto

Genera dos claves y verifica que son distintas y largas.

### Solución

```python
a, b = (secrets.token_urlsafe(32)  # azar
        for _ in range(2))         # dos
print(a != b, len(a))              # bien
```

Salida:

```text
True 43
```

## 6.7 Archivos que vienen de fuera

### Concepto intuitivo

Un archivo que no creaste es una carta de un desconocido. Su nombre, su tamaño y su contenido pueden mentir.

### Fundamento

La app recibe ZIP. Un ZIP puede traer rutas como `../../algo` para escribir fuera de su carpeta, o declarar un tamaño enorme. La defensa es una **lista de lo permitido**: solo `.wav` y `_pass.json`, nombres sin carpetas y limpios, y un tope de tamaño.

También se valida cualquier identificador que llegue por la web antes de usarlo como carpeta. En la revisión se comprobó que sin esa validación se podía escribir fuera de las capturas.

### Esquema

```text
 entrada del ZIP
   "../../x.wav" --> quitar carpetas
                 --> limpiar caracteres
                 --> extension permitida?
                 --> tamano bajo el tope?
                 --> escribir dentro
```

### Código Python

```python
import io, re, zipfile

TOPE = 1000                      # bytes

def nombre_seguro(n):
    n = n.replace("\\", "/").split("/")[-1]
    n = re.sub(r"[^A-Za-z0-9._-]", "_", n)
    n = n.lstrip(".")
    ok = n.lower().endswith(
        (".wav", "_pass.json"))
    return n if ok else None

mem = io.BytesIO()               # ZIP en RAM
with zipfile.ZipFile(mem, "w") as z:
    for n in ("pase_audio.wav",
              "../../ataque.wav",
              "programa.exe",
              "pase_pass.json"):
        z.writestr(n, "x" * 10)

with zipfile.ZipFile(mem) as z:
    total = sum(i.file_size
                for i in z.infolist())
    if total > TOPE:
        raise ValueError("demasiado grande")
    for i in z.infolist():
        print(i.filename[:18].ljust(18), "->",
              nombre_seguro(i.filename))  # ok
```

### Traza

```text
pase_audio.wav     -> pase_audio.wav
../../ataque.wav   -> ataque.wav
programa.exe       -> None
pase_pass.json     -> pase_pass.json
```

La ruta maliciosa quedó reducida a un nombre dentro de la carpeta. El ejecutable se descartó.

### Reto

Valida que un identificador sea el nombre de una carpeta y no una ruta.

### Solución

```python
def id_valido(s):
    return (s not in ("", ".", "..") and
            not any(c in s      # sin rutas
                    for c in "/\\:\0"))

for s in ("2030_ISS", "..", "a/b"):
    print(repr(s), id_valido(s))
```

Salida:

```text
'2030_ISS' True
'..' False
'a/b' False
```

La app además comprueba que la carpeta resuelta cuelgue directamente de las capturas (`config.carpeta_captura`).

## 6.8 Trabajos largos con hilos

### Concepto intuitivo

Un análisis puede tardar minutos. La web no puede quedarse esperando. Se entrega un número de pedido y se pregunta cada cierto tiempo.

### Fundamento

Un **hilo** ejecuta una función mientras el servidor sigue atendiendo. Cada trabajo es un diccionario con estado, progreso y registro. Un **candado** (`Lock`) evita que dos hilos cambien a la vez la colección.

El navegador consulta cada 0,9 s. Los trabajos viven en memoria: si cierras la app, se pierden. No hay botón para cancelar.

### Esquema

```text
 POST analizar --> crea hilo, devuelve id
                      |
 GET trabajo/id  <----+  "corriendo 40%"
 GET trabajo/id  <----+  "corriendo 85%"
 GET trabajo/id  <----+  "listo" + datos
```

### Código Python

```python
import threading, uuid

TRABAJOS, CANDADO = {}, threading.Lock()

def lanzar(fn):
    tid = uuid.uuid4().hex[:10]
    est = {"estado": "corriendo",
           "progreso": 0.0, "res": None}
    with CANDADO:                # exclusivo
        TRABAJOS[tid] = est
    def run():
        try:
            est["res"] = fn(
                lambda p: est.update(
                    progreso=p))
            est["estado"] = "listo"
        except Exception as e:  # fallo
            est.update(estado="error",
                       res=str(e))
    h = threading.Thread(target=run)
    h.start()
    return tid, h

def analisis(avisar):
    for p in (0.25, 0.6, 0.85):  # etapas
        avisar(p)
    return "SIN RESULTADOS"

def roto(avisar):
    raise ValueError("audio danado")

for fn in (analisis, roto):
    tid, hilo = lanzar(fn)
    hilo.join()                  # esperar
    e = TRABAJOS[tid]
    print(e["estado"], e["progreso"],
          e["res"])
```

### Traza

```text
listo 0.85 SIN RESULTADOS
error 0.0 audio danado
```

El error quedó guardado en el trabajo y no tumbó el servidor. El `join` es solo para el ejemplo: el servidor real no espera.

### Reto

Conserva solo los últimos 2 trabajos terminados.

### Solución

```python
for _ in range(4):              # cuatro
    lanzar(analisis)[1].join()  # terminan

with CANDADO:
    hechos = [k for k, v in TRABAJOS.items()
              if v["estado"] != "corriendo"]
    for k in hechos[:-2]:       # viejos
        del TRABAJOS[k]
print(len(TRABAJOS))            # quedan
```

Salida:

```text
2
```

## 6.9 La interfaz: HTML y JavaScript

### Concepto intuitivo

La página pide datos a Python y los pinta. HTML da la estructura, CSS el estilo y JavaScript el comportamiento.

### Fundamento

`fetch` hace la petición y `await` espera la respuesta. La interfaz son tres archivos sin librerías ni compilación: `index.html`, `style.css` y `app.js`.

Todo texto que venga de un archivo o de internet se **escapa** antes de insertarse como HTML. Si no, un nombre con etiquetas se ejecutaría como código. Se llama **XSS**.

### Esquema

```text
 app.js
   fetch("/api/...") --> JSON
   texto --> esc() --> innerHTML
   cada 900 ms: progreso del trabajo
```

### Código Python

```python
import html

def tarjeta(nombre):
    seguro = html.escape(nombre)   # clave
    return f"<h3>{seguro}</h3>"

print(tarjeta("ISS"))
mal = '<img src=x onerror=robar()>'
print("sin escapar:")
print(" ", mal[:30])
print("escapado:")
r = tarjeta(mal)
print(" ", r[:30])
print(" ", r[30:60])          # resto
print("queda etiqueta img?", "<img" in r)
```

### Traza

```text
<h3>ISS</h3>
sin escapar:
  <img src=x onerror=robar()>
escapado:
  <h3>&lt;img src=x onerror=roba
  r()&gt;</h3>
queda etiqueta img? False
```

Escapado, el navegador muestra los símbolos como texto. Estas pocas líneas de JavaScript hacen la consulta repetida; no se ejecutan en este libro:

```text
async function seguir(id) {
  const r = await fetch(
    "/api/trabajo/" + id);
  const t = await r.json();
  pintar(t.progreso);
  if (t.estado === "corriendo")
    setTimeout(() => seguir(id), 900);
}
```

En la app real, si una consulta de progreso falla, la interfaz deja de consultar sin avisar. El análisis puede seguir en el servidor.

### Reto

Acepta un enlace externo solo si empieza por `http://` o `https://`.

### Solución

```python
def enlace_ok(u):               # filtro
    return u.startswith(
        ("http://", "https://"))

print(enlace_ok("https://a.example"),
      enlace_ok("javascript:alert(1)"))
```

Salida:

```text
True False
```

## 6.10 Salidas: informes, CSV y privacidad

### Concepto intuitivo

Los resultados salen de tu computadora en informes, hojas de cálculo e imágenes. En ese momento pueden causar daño o revelar más de lo que quieres.

### Fundamento

Una celda CSV que empieza con `=`, `+`, `-` o `@` puede ser tomada como **fórmula**. La app le antepone un apóstrofo, salvo que sea un número.

El informe PDF se crea como HTML y lo convierte Edge o Chrome. El correo es solo un **borrador**: la app nunca envía nada. Las imágenes se componen con Pillow.

### Esquema

```text
 resultado.json
    +--> informe.html --> PDF
    +--> tablas CSV (celdas neutralizadas)
    +--> borrador.eml (no se envia)
    +--> imagenes y video para compartir
```

### Código Python

```python
def celda(v):
    if isinstance(v, str) and v[:1] in (
            "=", "+", "-", "@", "\t", "\r"):
        try:
            float(v)              # numero
        except ValueError:
            return "'" + v        # texto
    return v

for v in ('=HYPERLINK("x")', "-12.5",
          "@orden", "ISS", 42):
    print(repr(v).ljust(18), repr(celda(v)))
```

### Traza

```text
'=HYPERLINK("x")'  '\'=HYPERLINK("x")'
'-12.5'            '-12.5'
'@orden'           "'@orden"
'ISS'              'ISS'
42                 42
```

El número negativo se respeta y las fórmulas quedan como texto. Es la lógica de `config.celda_csv`.

### La privacidad no es solo el nombre

La app recorta el locator a cuatro caracteres. Pero **no todas las salidas siguen la misma regla**: publicaciones, ficha y espectrograma muestran hora y elevación, y algunas distancia o ciudad.

Una órbita pública, una hora exacta y una elevación casi vertical permiten estimar desde dónde recibiste. Revisa cada salida antes de compartirla. No publiques grabaciones, datos del pase ni archivos con el GPS del satélite.

### Reto

Quita de un resultado los campos sensibles antes de compartirlo. ¿Lista de prohibidos o de permitidos?

### Solución

```python
PERMITIDOS = {"satelite", "veredicto"}

r = {"satelite": "ISS", "veredicto": "X",
     "elev": 80, "hora": "..."}
# solo sale lo autorizado de antemano
print({k: v for k, v in r.items()
       if k in PERMITIDOS})
```

Salida:

```text
{'satelite': 'ISS', 'veredicto': 'X'}
```

Con una lista de permitidos, un campo nuevo queda **fuera** por defecto. Con una de prohibidos se filtraría sin que lo notes.

## 6.11 Salir a internet con cuidado

### Concepto intuitivo

La app trabaja en tu equipo y sale a la red en pocos casos. Cada salida debe ser conocida y limitada.

### Fundamento

Descarga los datos de SatNOGS cuando faltan o tienen más de 3 días, y guarda una **caché**. Sin conexión usa la copia anterior.

El buscador de contactos visita la web de un operador. Un buscador así puede ser engañado para visitar direcciones **de tu red interna**; el ataque se llama **SSRF**. La defensa: resolver el nombre, exigir una IP pública y conectarse **a esa misma IP**.

### Esquema

```text
 URL --> protocolo permitido? puerto?
     --> resolver nombre -> IP
     --> IP publica?  no: rechazar
     --> conectar a ESA IP (sin resolver
         otra vez) con limite de tamano
```

### Código Python

```python
import ipaddress
from urllib.parse import urlparse

def url_aceptable(url, ip_resuelta):
    u = urlparse(url)
    if u.scheme not in ("http", "https"):
        return "protocolo"
    if u.port not in (None, 80, 443):
        return "puerto"
    if not ipaddress.ip_address(
            ip_resuelta).is_global:  # lan
        return "ip no publica"
    return "ok"

for url, ip in [
    ("https://operador.example", "8.8.8.8"),
    ("file:///secreto", "8.8.8.8"),
    ("http://x.example:22", "8.8.8.8"),
    ("http://x.example", "127.0.0.1"),
    ("http://x.example", "192.168.1.1")]:
    print(ip.ljust(12),
          url_aceptable(url, ip))  # ver
```

### Traza

```text
8.8.8.8      ok
8.8.8.8      protocolo
8.8.8.8      puerto
127.0.0.1    ip no publica
192.168.1.1  ip no publica
```

Aquí la IP se entrega como dato para no usar la red. En la app, la dirección comprobada es la misma a la que se conecta, sin proxy. La lógica vive en `contactos.py`.

### Reto

Decide si la caché debe renovarse, dada su edad en segundos.

### Solución

```python
def renovar(existe, edad_s):
    # falta o tiene mas de 3 dias
    return not existe or edad_s > 3*86400

print(renovar(True, 3600),        # fresca
      renovar(True, 4*86400))     # vieja
```

Salida:

```text
False True
```

# Módulo 7: Cómo la construimos

## 7.1 Primero un guion, luego una app

### Concepto intuitivo

La aplicación no nació completa. Nació de preguntas concretas sobre grabaciones concretas, contestadas con programas pequeños.

### Fundamento

Las primeras herramientas fueron **guiones sueltos**: uno analizaba una captura con órbita, espectrograma y gr_satellites. Otro decodificaba una imagen SSTV de la estación espacial. Esa imagen fue la primera recepción verificada: se podía **ver**.

La grabación venía de un radio FM de mano. Ese audio está recortado en frecuencia, así que las señales de 9600 baudios no se podían leer. Más tarde, con un receptor SDR y archivos IQ, sí fue posible trabajar con ellas.

Este libro no reconstruye la primera versión de la app línea por línea. El relato detallado empieza en el parche v2.

### Esquema

```text
 pregunta -> guion rapido -> respuesta
                |
        se repite 3 veces
                v
        funcion en un modulo
                v
        boton en la aplicacion
```

### Código Python

```python
# la primera forma de casi todo: un guion
grabaciones = {"a.wav": [0, 1, 0, 9, 9, 9],
               "b.wav": [0, 0, 1, 0, 1, 0]}

def hay_algo(muestras, umbral=5):
    """Pregunta concreta, respuesta simple."""
    return max(muestras) > umbral

for nombre, datos in grabaciones.items():
    print(nombre, hay_algo(datos))
```

### Traza

```text
a.wav True
b.wav False
```

Es un código ingenuo, y sirve para empezar: un chasquido bastaría para engañarlo. Cada engaño descubierto se convirtió en una regla.

### Reto

Mejora la prueba para exigir tres valores altos seguidos.

### Solución

```python
def sostenido(m, umbral=5, n=3):
    racha = 0                    # seguidos
    for v in m:                  # recorre
        racha = racha + 1 if v > umbral else 0
        if racha >= n:           # basta
            return True
    return False

print([sostenido(d) for d in
       (grabaciones["a.wav"], [9, 0, 9, 9])])
```

Salida:

```text
[True, False]
```

## 7.2 La historia por versiones

### Concepto intuitivo

Cada versión respondió a algo que falló o faltaba al usar la app con grabaciones reales.

### Fundamento

- **Antes**: guiones y la retractación del falso positivo.
- **v2**: ficha con imagen, un video por pase, CW con deriva e instalador.
- **v3**: melodías débiles, ventana de sintonía y portadoras FM; se filtraron falsas melodías.
- **v4**: pitidos que ocultaban una melodía, horas con `Z` y locator público.
- **v5**: CW de KOSTKA por votación, decodificador 9600 probado con señales sintéticas, carga de ZIP.
- **v6**: lectura de señal débil.
- **v7**: AO-73, T.MicroSat-1, PDF, contactos y borrador de correo.
- **v7.1**: elegir el TLE más cercano.
- **v7.2**: correcciones de seguridad.
- **v7.3**: fracción de segundo en la hora.
- **v7.4**: T.MicroSat-2 y melodía desde el IQ.

Fíjate en el patrón: usar, encontrar un fallo, entenderlo, corregirlo y probar. Las versiones de este relato se hicieron en noviembre de 2026.

### Esquema

```text
 usar con datos reales
        |
        v
   algo no cuadra --> investigar a mano
        ^                   |
        |                   v
   probar  <---------  llevar a la app
```

### Código Python

```python
versiones = ["7.3", "7", "7.10", "2",
             "7.2", "7.4", "7.1"]

def clave(v):
    """'7.10' -> (7, 10)"""
    return tuple(int(p) for p in v.split("."))

print("como texto:")
print(" ", " ".join(sorted(versiones)))
print("como numeros:")
print(" ", " ".join(
    sorted(versiones, key=clave)))
print(clave("7.10") > clave("7.4"))
```

### Traza

```text
como texto:
  2 7 7.1 7.10 7.2 7.3 7.4
como numeros:
  2 7 7.1 7.2 7.3 7.4 7.10
True
```

Ordenar versiones como texto coloca `7.10` antes de `7.2`. Hay que comparar los números. La `7.10` es inventada, para mostrar el efecto.

### Reto

Dada la versión instalada, lista las que faltan.

### Solución

```python
instalada = "7"                 # actual
faltan = [v for v in sorted(versiones,
          key=clave)            # en orden
          if clave(v) > clave(instalada)]
print(faltan)                   # nuevas
```

Salida:

```text
['7.1', '7.2', '7.3', '7.4', '7.10']
```

## 7.3 Casos reales que cambiaron el código

### Concepto intuitivo

Los mejores requisitos salieron de resultados que no cuadraban: la app decía una cosa y los oídos o los datos decían otra.

### Fundamento

- La persona oía una baliza y la app decía «indicios». El tono **se movía** y el buscador solo veía tonos fijos. Nació el seguimiento con Viterbi.
- La app anunció melodías que eran **escalones del Doppler**. Nació la regla de los 2 segundos.
- En una grabación de AO-73 la señal **no estaba** en el audio, solo en el IQ.
- Para T.MicroSat-1 y AO-73, análisis hechos a mano sacaron tramas cuando la app daba cero. Después se llevaron a módulos.
- Una vez la app dijo «sin resultados» y otra app del celular tenía paquetes guardados. De ahí salió la versión 7.4.

Moraleja: **un resultado vacío no demuestra que no haya señal**. Solo que ese método no la encontró.

### Esquema

```text
 sintoma             causa
 ------------------  --------------------
 "indicios"          tono que se mueve
 falsas melodias     software del Doppler
 audio vacio         senal solo en IQ
 0 tramas            metodo insuficiente
```

### Código Python

```python
def detector_fijo(pista, f0=700, tol=20):
    """Fraccion de cuadros cerca de f0."""
    cerca = sum(abs(f - f0) <= tol
                for f in pista)
    return cerca / len(pista)   # 0 a 1

def detector_rampa(pista, tol=20):
    """Fraccion que sigue una recta."""
    paso = ((pista[-1]-pista[0])
            / (len(pista)-1))
    cerca = sum(
        abs(f - (pista[0] + i*paso)) <= tol
        for i, f in enumerate(pista))
    return cerca / len(pista)  # fraccion

quieto = [700, 702, 699, 701, 700, 700]
movil = [700, 765, 830, 895, 960, 1025]
for nombre, p in (("quieto", quieto),
                  ("movil", movil)):
    print(f"{nombre:7}",
          f"fijo {detector_fijo(p):.2f}",
          f"rampa {detector_rampa(p):.2f}")
```

### Traza

```text
quieto  fijo 1.00 rampa 1.00
movil   fijo 0.17 rampa 1.00
```

El detector fijo no ve el tono móvil. El que **modela** el movimiento sí.

### Reto

¿Qué reporte es honesto cuando todo da cero?

### Solución

```python
def reporte(n, metodos):
    if n:                        # hallo algo
        return f"{n} tramas"
    return ("no halladas con: "  # preciso
            + ", ".join(metodos))

print(reporte(0, ["normal", "coherente"]))
```

Salida:

```text
no halladas con: normal, coherente
```

## 7.4 Pruebas: saber la respuesta antes

### Concepto intuitivo

Una prueba compara lo que el programa hace con lo que **debe** hacer. Para eso necesitas casos cuya respuesta conozcas.

### Fundamento

Usamos varios niveles:

- Señales **sintéticas** con respuesta conocida.
- **Controles** que no deben dar nada.
- Comparación con un programa **independiente**.
- Grabaciones reales y repetición tras cada cambio (**regresión**).

El proyecto **no tiene una batería automática** de pruebas dentro del código. Las comprobaciones se hicieron con guiones aparte. Es una deuda pendiente. Además, varios decodificadores se probaron con **una sola grabación** real.

Una señal sintética hecha con las mismas ideas que el receptor puede ocultar un error compartido.

### Esquema

```text
 entrada conocida --> funcion --> salida
                                    |
 salida esperada -------------> comparar
                                    |
                         igual: pasa
                         distinta: falla
```

### Código Python

```python
def mediana(v):
    o = sorted(v)
    m = len(o) // 2
    return o[m]                # con un error

CASOS = [([3, 1, 2], 2),
         ([5], 5),
         ([1, 2, 3, 4], 2.5)]

def probar(fn):
    fallos = 0
    for entrada, esperado in CASOS:
        r = fn(entrada)
        if r != esperado:
            fallos += 1
            print("falla", entrada, r)
    print(len(CASOS), "casos,",   # resumen
          fallos, "fallos")

probar(mediana)
```

### Traza

```text
falla [1, 2, 3, 4] 3
3 casos, 1 fallos
```

Los casos de tamaño impar pasaban. El error solo aparece con una cantidad **par**. Elige casos en los bordes: vacío, uno, par, impar, valores extremos.

### Reto

Corrige la función y vuelve a probar.

### Solución

```python
def mediana_ok(v):
    o = sorted(v); n = len(o)    # ordena
    # promedia los dos centrales
    return (o[(n-1)//2] + o[n//2]) / 2

probar(mediana_ok)               # todo pasa
```

Salida:

```text
3 casos, 0 fallos
```

## 7.5 Entregar sin romper: el instalador

### Concepto intuitivo

La app que se usa está en una carpeta y la de desarrollo en otra. Hace falta una forma segura de pasar los cambios.

### Fundamento

Cada entrega fue un **parche acumulativo** con un instalador. Antes de copiar, guarda un **respaldo** de lo que reemplaza. No toca la carpeta `datos`, donde están las grabaciones y resultados.

Los instaladores se probaron sobre una **copia** del código antes de usarlos. Comparar huellas **SHA-256** permite confirmar que dos archivos son idénticos. Esas huellas también destaparon una falsa detección: era una copia exacta de un audio de otro satélite puesta en la carpeta equivocada.

### Esquema

```text
 parche/archivos ----+
                     v
 app instalada --> respaldo --> copiar
        |                          |
        +-- datos/  (no se toca)   v
                              comparar huellas
```

### Código Python

```python
import hashlib, shutil
from pathlib import Path

def huella(p):
    return hashlib.sha256(
        p.read_bytes()).hexdigest()

def instalar(parche, app, respaldo):
    n = 0
    for nuevo in parche.rglob("*.py"):
        rel = nuevo.relative_to(parche)
        viejo = app / rel
        if viejo.exists():       # guardar
            copia = respaldo / rel
            copia.parent.mkdir(
                parents=True, exist_ok=True)
            shutil.copy2(viejo, copia)
        viejo.parent.mkdir(parents=True,
                           exist_ok=True)
        shutil.copy2(nuevo, viejo)
        # la copia debe ser identica
        assert huella(viejo) == huella(nuevo)
        n += 1
    return n

raiz = Path("demo_parche")       # zona segura
shutil.rmtree(raiz, ignore_errors=True)
for ruta, texto in {
        "parche/radio/a.py": "V = 2\n",
        "app/radio/a.py": "V = 1\n",
        "app/datos/nota.txt": "mia\n"}.items():
    p = raiz / ruta
    p.parent.mkdir(parents=True,
                   exist_ok=True)  # carpeta
    p.write_text(texto)

print("copiados:", instalar(
    raiz/"parche", raiz/"app", raiz/"resp"))
for r in ("app/radio/a.py",
          "resp/radio/a.py",
          "app/datos/nota.txt"):
    print(r, "=", (raiz/r).read_text().strip())
```

### Traza

```text
copiados: 1
app/radio/a.py = V = 2
resp/radio/a.py = V = 1
app/datos/nota.txt = mia
```

El archivo nuevo quedó instalado, el anterior respaldado y los datos intactos. El ejemplo borra solo su propia carpeta de demostración. Revisa siempre qué ruta vas a borrar.

### Reto

Escribe la función que restaura el respaldo.

### Solución

```python
def restaurar(respaldo, app):
    for viejo in respaldo.rglob("*.py"):
        destino = app / viejo.relative_to(
            respaldo)            # su sitio
        shutil.copy2(viejo, destino)

restaurar(raiz/"resp", raiz/"app")
print((raiz/"app/radio/a.py"
       ).read_text().strip())    # volvio
```

Salida:

```text
V = 1
```

## 7.6 Documentación que se comprueba sola

### Concepto intuitivo

La documentación envejece. Si el código cambia y el texto no, el texto miente.

### Fundamento

El proyecto tiene un **wiki** que se genera desde archivos fuente. Un verificador comprueba que las funciones citadas existan, que ciertos umbrales sigan en el código, que las rutas de la API coincidan y que no se cuele un locator largo.

No demuestra que cada explicación sea correcta. Los diagramas hubo que **mirarlos**, porque no detecta etiquetas encimadas.

Este libro se armó con la misma idea: un guion ejecutó cada ejemplo y pegó su salida.

### Esquema

```text
 fuente.md --> generador --> HTML y MD
     |
     +--> verificador <-- codigo real
              |
          lista de fallos
```

### Código Python

```python
import re, types

app = types.SimpleNamespace(    # codigo
    crc16=len, leer_nombre=len)

doc = """La app usa `app.crc16` y
`app.leer_nombre`. Ver `app.borrada`."""

def citas_rotas(texto, modulo):
    nombres = re.findall(r"`app\.(\w+)`",
                         texto)
    return [n for n in nombres
            if not hasattr(modulo, n)]

print("rotas:", citas_rotas(doc, app))
```

### Traza

```text
rotas: ['borrada']
```

El texto cita una función que ya no existe. El programa lo detecta en un instante.

### Reto

Extrae de un texto las líneas de más de 30 caracteres.

### Solución

```python
texto = "corta\n" + "x" * 40    # prueba
largas = [i for i, l in enumerate(
    texto.splitlines(), 1)      # numeradas
    if len(l) > 30]             # exceden
print(largas)                   # cuales
```

Salida:

```text
[2]
```

Una regla de ancho así vigiló este libro para la pantalla pequeña.

## 7.7 Publicar el código

### Concepto intuitivo

Publicar es distinto de guardar. Lo que subes puede copiarse, así que primero se limpia.

### Fundamento

**Git** guarda versiones como una historia de **commits**. **GitHub** aloja una copia. Se preparó una **copia limpia** aparte: solo la app y el wiki, con un perfil de fábrica neutro (`N0CALL`, `JJ00`).

Quedaron fuera datos personales, grabaciones y notas privadas. El archivo `.gitignore` excluye la carpeta de datos. Ojo: `.gitignore` no borra lo que ya está en la historia.

La licencia es **GPL 3 o posterior**: se puede usar, estudiar, modificar y compartir; las obras derivadas distribuidas deben seguir siendo libres. El proyecto añade un término de atribución, descrito en su archivo `NOTICE`.

### Esquema

```text
 carpeta de trabajo
      | copiar solo lo necesario
      v
 copia limpia --> revisar --> commit --> subir
                    |
             buscar datos personales
```

### Código Python

```python
import re

PATRONES = {
    "correo": r"[\w.]+@[\w-]+\.\w+",
    "locator largo":
        r"\b[A-R]{2}\d{2}[a-x]{2}\b",
    "ruta de usuario": r"Users[\\/]\w+",
}

def revisar(texto):
    return [(n, m.group())
            for n, p in PATRONES.items()
            for m in re.finditer(p, texto)]

malo = ("escribe a ana@correo.example\n"
        "grid JJ00aa\n"
        r"C:\Users\ana\datos")
for h in revisar(malo):
    print(h)
print(revisar("indicativo N0CALL, JJ00"))
```

### Traza

```text
('correo', 'ana@correo.example')
('locator largo', 'JJ00aa')
('ruta de usuario', 'Users\\ana')
[]
```

Los datos son de ejemplo. Un buscador así ayuda, pero no entiende el contexto: una foto o una combinación de hora y elevación se le escapan. La revisión final es humana.

### Reto

Decide si un archivo debe excluirse según su ruta.

### Solución

```python
def excluir(ruta):
    return (ruta.startswith("datos/")
            or ruta.endswith(
                (".wav", "_pass.json")))

for r in ("datos/perfil.json",   # privado
          "radiopases/sat.py"):  # codigo
    print(r, excluir(r))
```

Salida:

```text
datos/perfil.json True
radiopases/sat.py False
```

## 7.8 Construir con un asistente de IA

### Concepto intuitivo

La app se desarrolló con asistencia de inteligencia artificial. Un asistente escribe y analiza muy rápido. La responsabilidad de comprobar no desaparece.

### Fundamento

La forma de trabajo fue conversar: la persona traía una grabación o un problema, el asistente investigaba, escribía código y probaba, y la persona usaba la app y decidía.

Hubo errores del asistente. El más claro: dar por datos de satélite unos paquetes que también salían del ruido. Tuvo que retractarse y desde entonces se exigen controles.

Hábitos que funcionaron:

- Pedir **evidencia**, no solo una conclusión.
- Exigir controles negativos.
- Decir qué **no** se probó.
- Guardar notas de decisiones y límites.
- Respaldar antes de instalar.
- Revisar antes de publicar o enviar.

### Esquema

```text
 persona: problema y criterio
    |            ^
    v            | evidencia y limites
 asistente: investigar, escribir, probar
    |
    v
 persona: usar, escuchar, decidir
```

### Código Python

```python
def puede_afirmar(r):
    """Que tan lejos puedo llegar?"""
    if r.get("verificado_externo"):
        return "confirmado"
    if r.get("crc") and \
            r.get("controles") == 0:
        return "verificado por protocolo"
    if r.get("visible"):        # a la vista
        return "se puede juzgar"
    return "tentativo"

for caso in ({"crc": True, "controles": 0},
             {"crc": True, "controles": 4},
             {"visible": True}, {}):
    print(puede_afirmar(caso))
```

### Traza

```text
verificado por protocolo
tentativo
se puede juzgar
tentativo
```

El segundo caso tiene CRC, pero el control también produjo tramas, así que no sube de nivel. Es una simplificación para pensar, no una función de la app. Un CRC correcto no prueba quién transmitió ni cuándo.

### Reto

¿En qué nivel queda una lectura en la que el CRC se calcula dentro de la búsqueda?

### Solución

```python
# ese CRC no se recibio: no cuenta
print(puede_afirmar({"crc": False}))
```

Salida:

```text
tentativo
```

## 7.9 Lo que queda por hacer

### Concepto intuitivo

Un proyecto honesto sabe decir qué le falta. Esa lista es el mejor lugar para seguir aprendiendo.

### Fundamento

Pendientes conocidos en la versión 7.4:

- El veredicto «posible trama» sale en verde.
- La decodificación genérica no revisa si gr_satellites falló.
- Una segunda copia puede compartir puerto en Windows.
- Las publicaciones tienen frases fijas y datos que pueden ubicarte.
- No hay batería automática de pruebas.
- Solo se probó en Windows.
- Los trabajos no se pueden cancelar.

No hace falta arreglarlo todo a la vez. Ordena por **daño** posible y por **esfuerzo**.

### Esquema

```text
 dano
 alto  | hacer ya      | planear
 bajo  | si sobra rato | quiza nunca
       +---------------+------------
         poco esfuerzo   mucho
```

### Código Python

```python
# puntajes de ejemplo: (dano, esfuerzo) 1-5
TAREAS = {
    "veredicto en verde": (4, 1),
    "codigo de salida": (4, 1),
    "puerto compartido": (2, 2),
    "pruebas automaticas": (4, 4),
    "cancelar trabajos": (2, 3),
}

orden = sorted(
    TAREAS.items(),
    key=lambda t: -t[1][0] / t[1][1])

for i, (nombre, (d, e)) in enumerate(orden, 1):
    print(i, f"{nombre:20}", round(d/e, 2))
```

### Traza

```text
1 veredicto en verde   4.0
2 codigo de salida     4.0
3 puerto compartido    1.0
4 pruebas automaticas  1.0
5 cancelar trabajos    0.67
```

Los puntajes son una opinión para el ejercicio. Lo útil es hacer explícito el criterio, para poder discutirlo.

### Reto

Escribe la primera prueba del proyecto: una función que verifique el CRC con su vector conocido.

### Solución

```python
def crc16(d):
    c = 0xFFFF                     # inicio
    for x in d:
        c ^= x
        for _ in range(8):         # bits
            c = (c >> 1) ^ (0x8408
                            if c & 1 else 0)
    return c ^ 0xFFFF              # final

def test_crc():
    assert crc16(b"123456789") == 0x906E

test_crc()
print("test_crc: pasa")
```

Salida:

```text
test_crc: pasa
```

Guárdala en un archivo `test_crc.py`. Con la herramienta `pytest`, que se instala aparte, bastará con ejecutar `pytest`.

## 7.10 Tu proyecto final

### Concepto intuitivo

Se aprende construyendo. Haz tu propia versión pequeña, paso a paso, y comprueba cada paso antes de seguir.

### Fundamento

Un orden posible, de menor a mayor dificultad:

- 1: leer un WAV y mostrar duración, pico y RMS.
- 2: dibujar su espectrograma.
- 3: leer la hora del nombre del archivo.
- 4: calcular la elevación con un TLE.
- 5: detectar y leer un tono morse sintético.
- 6: guardar el resultado en JSON.
- 7: decidir un veredicto con reglas.
- 8: mostrarlo en una página local.

En cada paso: caso conocido, control negativo y una nota de límites.

### Esquema

```text
 [WAV]->[niveles]->[espectro]->[detector]
                                   |
 [pagina] <- [JSON] <- [veredicto]-+
```

### Código Python

```python
import wave, json
import numpy as np

# 1. fabricar un WAV de prueba
t = np.arange(8000) / 8000
x = 0.5 * np.sin(2*np.pi*600*t)
with wave.open("prueba.wav", "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)            # 16 bits
    w.setframerate(8000)
    w.writeframes(
        (x*32767).astype("<i2").tobytes())

# 2. leerlo y analizarlo
with wave.open("prueba.wav") as w:
    fs = w.getframerate()
    y = np.frombuffer(w.readframes(
        w.getnframes()), "<i2") / 32767

mag = np.abs(np.fft.rfft(y))
res = {
    "duracion_s": len(y) / fs,
    "pico": round(float(np.abs(y).max()), 2),
    "tono_hz": float(
        np.fft.rfftfreq(len(y), 1/fs)
        [mag.argmax()]),
}  # fin de la tabla
res["veredicto"] = ("INDICIOS"
    if mag.max() > 20*np.median(mag)
    else "SIN RESULTADOS")
print(json.dumps(res, indent=1))
```

### Traza

```text
{
 "duracion_s": 1.0,
 "pico": 0.5,
 "tono_hz": 600.0,
 "veredicto": "INDICIOS"
}
```

Con una veintena de líneas ya tienes entrada, proceso y salida. Fíjate en el veredicto: un tono es solo un **indicio**.

### Reto

Haz el control negativo: pasa ruido por la misma regla.

### Solución

```python
rng = np.random.default_rng(0)  # semilla
r = np.abs(np.fft.rfft(
    rng.normal(0, 0.2, 8000)))  # ruido
print("INDICIOS" if r.max() >
      20*np.median(r)           # regla
      else "SIN RESULTADOS")
```

Salida:

```text
SIN RESULTADOS
```

## Epílogo: de cero a arquitecto

Empezaste con un `print` y terminaste con una aplicación: señales, órbitas, bits, un servidor y la forma de entregarlo.

Ser arquitecto no es saber todas las funciones. Es decidir **cómo se divide** un problema, **qué se puede demostrar** y **qué pasa cuando algo falla**.

Quédate con tres preguntas para cualquier programa que construyas:

- ¿Cómo sé que funciona?
- ¿Cómo sé que no se está inventando el resultado?
- ¿Qué revela y qué rompe si me equivoco?

El resto es práctica. Abre tu editor y fabrica tu primera señal.

# Licencia y créditos

«De Cero a Arquitecto: Python» — Python, matemáticas y algoritmos construyendo RadioPases. Publicado por MikeyTap en https://github.com/MikeyTap/Libros (2026).

El texto, los esquemas y las portadas se comparten con la licencia Creative Commons Atribución-CompartirIgual 4.0 Internacional (CC BY-SA 4.0). Puedes copiarlo, redistribuirlo, traducirlo y adaptarlo, incluso con fines comerciales, si citas la fuente, indicas los cambios y compartes tu versión con la misma licencia. Resumen: https://creativecommons.org/licenses/by-sa/4.0/deed.es — Texto legal: https://creativecommons.org/licenses/by-sa/4.0/legalcode.es

El código y el pseudocódigo se distribuyen bajo la Licencia Pública General de GNU, versión 3 o posterior (GPL-3.0-or-later): https://www.gnu.org/licenses/gpl-3.0.html. El código de RadioPases lleva una atribución de origen que debes conservar; está en https://github.com/MikeyTap/Libros/blob/main/LICENCIA.md.

Se elaboró con asistencia de inteligencia artificial. La licencia se aplica en la medida en que la ley reconozca derechos sobre cada parte.

Los nombres de satélites, programas, productos y entidades pertenecen a sus titulares. Mencionarlos no implica relación ni respaldo.

Se ofrece tal cual, SIN NINGUNA GARANTÍA. Puede contener errores. Si crees que algo vulnera tus derechos o está mal, abre un aviso en https://github.com/MikeyTap/Libros/issues.
