[← Anterior](00-antes-de-empezar.md) · [Índice](README.md) · [Siguiente →](02-modulo-2-las-matematicas-de-la-senal.md)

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

---

[← Anterior](00-antes-de-empezar.md) · [Índice](README.md) · [Siguiente →](02-modulo-2-las-matematicas-de-la-senal.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
