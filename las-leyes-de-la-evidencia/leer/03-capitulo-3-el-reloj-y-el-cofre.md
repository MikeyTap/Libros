[← Anterior](02-capitulo-2-la-memoria-de-la-estacion.md) · [Índice](README.md) · [Siguiente →](04-capitulo-4-el-mapa-del-cielo.md)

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

---

[← Anterior](02-capitulo-2-la-memoria-de-la-estacion.md) · [Índice](README.md) · [Siguiente →](04-capitulo-4-el-mapa-del-cielo.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
