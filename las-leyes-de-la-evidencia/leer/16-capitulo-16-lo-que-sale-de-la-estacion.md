[← Anterior](15-capitulo-15-el-rostro-de-la-maquina.md) · [Índice](README.md) · [Siguiente →](17-capitulo-17-retratos-de-un-pase.md)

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

---

[← Anterior](15-capitulo-15-el-rostro-de-la-maquina.md) · [Índice](README.md) · [Siguiente →](17-capitulo-17-retratos-de-un-pase.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
