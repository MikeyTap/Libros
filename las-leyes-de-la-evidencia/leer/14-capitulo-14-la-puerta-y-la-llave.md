[← Anterior](13-capitulo-13-el-testigo-del-cielo.md) · [Índice](README.md) · [Siguiente →](15-capitulo-15-el-rostro-de-la-maquina.md)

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

---

[← Anterior](13-capitulo-13-el-testigo-del-cielo.md) · [Índice](README.md) · [Siguiente →](15-capitulo-15-el-rostro-de-la-maquina.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
