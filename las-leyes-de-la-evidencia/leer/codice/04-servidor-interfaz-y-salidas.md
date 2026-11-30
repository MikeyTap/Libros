[← Anterior](03-decodificadores-digitales.md) · [Índice](../README.md)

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

---

[← Anterior](03-decodificadores-digitales.md) · [Índice](../README.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
