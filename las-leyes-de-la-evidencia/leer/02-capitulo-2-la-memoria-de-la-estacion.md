[← Anterior](01-capitulo-1-la-puerta-que-debia-abrirse.md) · [Índice](README.md) · [Siguiente →](03-capitulo-3-el-reloj-y-el-cofre.md)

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

---

[← Anterior](01-capitulo-1-la-puerta-que-debia-abrirse.md) · [Índice](README.md) · [Siguiente →](03-capitulo-3-el-reloj-y-el-cofre.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
