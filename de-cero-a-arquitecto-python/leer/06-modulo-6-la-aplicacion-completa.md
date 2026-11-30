[← Anterior](05-modulo-5-algoritmos-para-los-bits.md) · [Índice](README.md) · [Siguiente →](07-modulo-7-como-la-construimos.md)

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

---

[← Anterior](05-modulo-5-algoritmos-para-los-bits.md) · [Índice](README.md) · [Siguiente →](07-modulo-7-como-la-construimos.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
