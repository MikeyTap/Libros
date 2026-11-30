[← Anterior](../18-capitulo-18-el-plano-y-las-cicatrices.md) · [Índice](../README.md) · [Siguiente →](02-orbita-y-senales-analogicas.md)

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

---

[← Anterior](../18-capitulo-18-el-plano-y-las-cicatrices.md) · [Índice](../README.md) · [Siguiente →](02-orbita-y-senales-analogicas.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
