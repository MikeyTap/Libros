[← Anterior](16-capitulo-16-lo-que-sale-de-la-estacion.md) · [Índice](README.md) · [Siguiente →](18-capitulo-18-el-plano-y-las-cicatrices.md)

# Capítulo 17: Retratos de un pase

## Escena 1: La tarjeta que convence

Vantor colocó sobre la mesa dos hojas. Una era un volcado de bytes. La otra, una tarjeta con letras doradas y una franja verde.

—¿Cuál te crees más?

—La segunda parece más seria.

—Dicen lo mismo. Una **parece** y la otra **es**. Hoy tu programa aprende a hacer retratos. Un retrato también puede favorecer demasiado.

### Dos módulos

`publish.py` arma **paquetes**: tarjeta, video, audio y texto, ordenados en carpetas. `ficha.py` dibuja una **imagen informativa** del satélite. Ninguno publica nada: dejan archivos listos.

## Escena 2: Dibujar con coordenadas

**Código real** · `radiopases/publish.py`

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

Matplotlib sirve para gráficas, pero también como mesa de diseño. La figura mide 10,8 × 13,5 pulgadas a 100 puntos por pulgada: **1080 × 1350** píxeles.

### Dos sistemas de coordenadas

En la figura de Matplotlib, las posiciones van de 0 a 1 y la `y` crece **hacia arriba**. En una imagen, se cuentan píxeles y la `y` crece **hacia abajo**. La función devuelve la **geometría** del panel ya traducida, porque el video tendrá que pegar cosas exactamente ahí:

```text
 y_top (pixeles) = alto_total - y_superior_figura
```

La línea `13.5 * 100 - e.y1` es esa traducción.

La tarjeta recibe además un parámetro `ok` que decide si la franja es verde o ámbar. Otra vez el color es una afirmación: aquí lo decide la **clase** de la imagen, no una búsqueda de palabras.

## Escena 3: Un video, fotograma a fotograma

**Código real** · `radiopases/publish.py`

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

### La tubería

La función arranca FFmpeg como otro proceso y le **escribe** por su entrada los píxeles crudos de cada fotograma. El `-` después de `-i` significa «lee de la entrada estándar». FFmpeg no sabe nada de la tarjeta: solo recibe bytes.

Cada fotograma pesa 1080 × 1350 × 3 = **4 374 000** bytes. A 12 por segundo, un minuto son más de 3 mil millones de bytes. Por eso se generan **uno a uno** y no se guardan.

`anim(t, card, blank)` es una función que se pasa como argumento. Dado un instante, devuelve la imagen. Así un solo codificador sirve para animaciones distintas: es el patrón **estrategia**.

**Código real** · `radiopases/publish.py`

```python
def anim(t, card, blank):
    pr = min(1, max(0, (t - t0) / (t1 - t0)))
    h = int(g["h"] * pr)
    f = blank.copy()
    if h > 0:
        f.paste(card.crop((g["x0"], g["y_top"],
                g["x0"] + g["w"], g["y_top"] + h)),
            (g["x0"], g["y_top"]))
    return f
```

Esta animación **revela** la imagen de arriba abajo entre los segundos 6 y 42.

—¿Cuándo llegó cada línea de esa imagen? —preguntó Vantor.

—El revelado no sigue los tiempos reales de las líneas. Usa un intervalo fijo. Es una **animación**, no una reproducción de la recepción.

### La pregunta que ya conoces

—Mira el final de `_video`. `p.wait()` devuelve el código de salida. ¿Quién lo lee?

Para responder, NILO sustituyó FFmpeg por un impostor que se traga los fotogramas y **fracasa** al final.

**Experimento** · un codificador que fracasa callado

```python
import io, tempfile
from pathlib import Path
from PIL import Image
from radiopases import publish as P


class Impostor:
    def __init__(self, *a, **k):
        self.stdin = io.BytesIO()

    def wait(self):
        return 1  # fallo


P.subprocess.Popen = Impostor
d = Path(tempfile.mkdtemp())
Image.new("RGB", (1080, 1350)).save(d / "t.png")
geo = {"x0": 0, "y_top": 0, "w": 10, "h": 10}
salida = d / "v.mp4"
r = P._video(d / "t.png", geo, "audio.wav", salida,
             1, 2, lambda t, card, blank: card)
print("la funcion devolvio:", r)
print("existe el video?:", salida.exists())
```

Salida:

```text
la funcion devolvio: None
existe el video?: False
```

—No hubo error —dijo NILO—. La función termina como si todo hubiera ido bien. El paquete se anunciaría como listo.

—Sé preciso con el alcance.

—Con un impostor que acepta toda la entrada. Si FFmpeg muriera **al principio**, quizá la escritura en la tubería fallara y el error sí apareciera. Ese caso no lo probé. Lo que está en el código es que el código de salida **no se consulta**.

—La deuda 12, con otro programa.

## Escena 4: Huellas digitales

**Código real** · `radiopases/publish.py`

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

**SHA-256** convierte cualquier archivo en una huella de 256 bits. Cambiar un solo bit produce una huella totalmente distinta, y nadie conoce una forma práctica de fabricar dos archivos con la misma.

**Experimento** · una letra cambia toda la huella

```python
import hashlib

a = b"U=1234 R=2 T=21 P=19"
b = b"U=1234 R=2 T=21 P=18"
for x in (a, b):
    print(hashlib.sha256(x).hexdigest()[:40])
ha, hb = (int(hashlib.sha256(x).hexdigest(), 16)
          for x in (a, b))
print("bits distintos:", bin(ha ^ hb).count("1"),
      "de 256")
```

Salida:

```text
aa8e348811a725475d6c53fec78316120e673d52
bd2d3fc39e1ba1bbaf40e18ce0a4ad5d0208b479
bits distintos: 131 de 256
```

—Esto demuestra que no inventé nada —dijo NILO.

—Demuestra **mucho menos**. Demuestra que un archivo no cambió **desde que se calculó la huella**. No dice cuándo se grabó, ni dónde, ni si el contenido era auténtico entonces. Y la lista de huellas viaja en el mismo paquete: quien cambie un archivo puede recalcularla. Sirve como prueba cuando la huella queda registrada **en otra parte**.

## Escena 5: Los cuatro paquetes

### Imagen

**Código real** · `radiopases/publish.py`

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

Es una función larga y lineal: validar, preparar carpetas, dibujar, animar, escribir textos, guardar datos y sellar. La comprensión de lista que crea carpetas se usa solo por su **efecto**; un `for` normal diría mejor la intención.

**Código real** · `radiopases/publish.py`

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

Cada destino tiene su propio texto. El de la agencia que reúne imágenes de la estación espacial pide una imagen **limpia**, sin adornos, y un formulario. El informe para la comunidad va en dos idiomas.

—Lee ese formulario con los ojos del capítulo 16.

—Lleva nombre, correo, altitud, elevación y distancia. Es más de lo que el informe revela. El formulario lo exige en parte, pero la persona debe saberlo antes de enviarlo.

### Morse fijo, melodía y deriva

**Código real** · `radiopases/publish.py`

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

**Código real** · `radiopases/publish.py`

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

**Código real** · `radiopases/publish.py`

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

### Frases hechas

—Compara los textos con lo que cada captura puede demostrar.

NILO hizo la lista:

- El texto del morse fijo afirma **siempre** que la señal es débil y que el mensaje no se leyó.
- La tarjeta de morse con deriva dice **siempre** «recibida con radio de mano».
- Si la lectura contiene un indicativo concreto, escrito en el código, el texto lo anuncia.

Son frases fijas que pueden no corresponder a tu captura. La documentación del proyecto lo advierte y pide revisarlas. Los archivos de texto terminan además con un recordatorio: «ANTES DE PUBLICAR…».

—Y hay un detalle más pequeño en la melodía. Fíjate en el formato de la fecha.

**Experimento** · la fecha de la melodia

```python
import datetime as dt

lm = dt.datetime(2026, 1, 15, 8, 30)
print(f"El {lm:%d de %m de %Y} a las {lm:%H:%M}")
```

Salida:

```text
El 15 de 01 de 2026 a las 08:30
```

—`%m` es el **número** del mes. La frase se lee «15 de 01 de 2026». Quien la escribió esperaba el nombre.

—`%B` da el nombre, pero depende de la configuración regional. ¿Qué harías?

—Una tupla propia con los doce nombres. Es corta y no depende del sistema.

## Escena 6: Un solo video para todo el pase

**Código real** · `radiopases/publish.py`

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

### Elegir con presupuesto

Cada hallazgo se convierte en una **escena**, un diccionario con las mismas claves: título, explicación, audio y qué dibujar. Al tener todas la misma forma, el codificador no necesita saber de qué tipo es cada una.

Hay un **presupuesto** doble: cuántas escenas de cada clase y un total de unos 88 segundos. Se añaden en orden de interés hasta que no cabe la siguiente. Es un algoritmo **voraz**: toma en orden y no reconsidera.

El diccionario `cache` dentro de `original` evita leer la grabación varias veces. La función `norm` ajusta el volumen usando el percentil 99,7 en lugar del máximo, para que un chasquido aislado no apague todo lo demás.

No hay escenas de telemetría. Una captura que solo tenga tramas de un satélite de datos no produce video.

**Código real** · `radiopases/publish.py`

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

La envolvente que dibuja las barras usa la **transformada de Hilbert**, la misma herramienta de los capítulos de morse, suavizada con una media móvil de 10 milisegundos. El umbral es relativo: la mitad del camino entre el percentil 30 y el 92.

## Escena 7: La ficha

**Código real** · `radiopases/ficha.py`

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

### Kepler en tres líneas

El TLE da `n`, las **vueltas por día**. La tercera ley de Kepler relaciona el tiempo de una órbita con su tamaño:

```text
 a = ( mu / w^2 ) ^ (1/3)

 mu = gravedad de la Tierra, 398600.4418
 w  = n * 2*pi / 86400   (radianes por segundo)
 a  = radio medio de la orbita, en km
```

Restando el radio de la Tierra queda la **altura** aproximada.

**Experimento** · la altura sale de las vueltas

```python
import math
from radiopases.ficha import orbita

for n in (15.5, 14.8, 1.0027):
    l1 = ("1 99999U 26001A   26001.50000000"
          "  .00000000  00000-0  00000-0 0  0000")
    l2 = ("2 99999  97.5000 100.0000 0010000"
          f"  90.0000 270.0000 {n:11.8f}000010")
    o = orbita(["EJEMPLO", l1, l2])
    print(f"{n:7} vueltas/dia -> "
          f"{o['alt_km']:7.0f} km, "
          f"{o['periodo_min']:6.1f} min")
```

Salida:

```text
   15.5 vueltas/dia ->     417 km,   92.9 min
   14.8 vueltas/dia ->     629 km,   97.3 min
 1.0027 vueltas/dia ->   35787 km, 1436.1 min
```

Los tres juegos de elementos son **inventados**. El último, de una vuelta diaria aproximada, cae cerca de los 35 786 km de la órbita geoestacionaria. Es una buena comprobación de que la fórmula está bien montada.

—¿Por qué leer el TLE cortando columnas? —preguntó NILO.

—Porque su formato es de **ancho fijo**, heredado de las tarjetas perforadas. Cada dato vive en columnas concretas.

La regla `yy < 57` convierte el año de dos cifras: de 57 en adelante es el siglo XX, porque el primer satélite se lanzó en 1957.

**Código real** · `radiopases/ficha.py`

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

Si no hay fotografía o conexión, la ficha lo **dice** en el hueco. `_recibido` enumera solo lo que de verdad salió del audio, marca las lecturas dudosas y pinta en ámbar lo no verificado.

Tiene dos límites. Devuelve como mucho **cinco** filas, sin avisar de las que sobren. Y no incluye los resultados de dos familias de satélites de datos; en esas capturas muestra el veredicto.

La ficha toma la órbita de las **referencias** de la aplicación, que pueden ser distintas de las elegidas para el análisis. Los tiempos del pase sí vienen del análisis.

## Escena 8: Lo que un retrato delata

—Haz el examen de privacidad —ordenó Vantor.

—El informe dice «pase alto». La ficha muestra salida, culminación con su elevación exacta, puesta y Doppler. Varias tarjetas muestran hora y elevación. La del paquete de imagen añade la distancia.

—¿Es coherente con el capítulo 16?

—No. Dos partes del mismo programa siguen reglas distintas. El locator sí se corta a cuatro caracteres en ambas. Pero la órbita es pública, y una hora exacta con una elevación casi vertical o una distancia mínima acota mucho el lugar.

La documentación del proyecto lo dice abiertamente y pide revisar antes de compartir. Los textos del código no lo recuerdan en ese punto.

> **Bitácora.** La privacidad de un sistema es la de su salida **más indiscreta**.

## Bitácora del capítulo

- Cada sistema de coordenadas necesita su traducción.
- Una tubería permite crear videos sin guardar los fotogramas.
- Pasar la animación como función separa el qué del cómo.
- Una huella prueba que algo no cambió, no que fuera cierto.
- Una plantilla afirma cosas aunque nadie las haya comprobado.
- La tercera ley de Kepler convierte vueltas en altura.
- La regla de privacidad debe valer en **todas** las salidas.

### Cuaderno de deudas

22. El video no comprueba el código de salida de FFmpeg. **Reproducida con un impostor.**
23. El texto de la melodía escribe el mes como número. **Reproducida.**
24. Publicaciones y ficha muestran hora y elevación, y algunas distancia o altitud, sin la prudencia del informe. **Conocida.**

### Ejercicios del aprendiz

1. ¿Cuántos bytes crudos genera un video de 20 segundos a 25 fotogramas de 1080 × 1350?
2. Escribe la comprobación que falta tras `p.wait()`.
3. Si das la huella SHA-256 a un amigo hoy, ¿qué puede comprobar mañana?

Primera: 4 374 000 × 500 = 2 187 000 000 bytes. Segunda: si el resultado de `wait` no es cero, lanzar un error con un mensaje claro. Tercera: que el archivo que recibe es idéntico al que existía cuando le diste la huella; nada más.

## Epílogo del capítulo

NILO había recorrido el último archivo.

—Ya vi todas las piezas.

—Has visto ladrillos y habitaciones —dijo Vantor, desplegando una hoja grande y en blanco—. ¿Podrías ahora dibujar la casa? Y quiero que el plano incluya las grietas.

---

[← Anterior](16-capitulo-16-lo-que-sale-de-la-estacion.md) · [Índice](README.md) · [Siguiente →](18-capitulo-18-el-plano-y-las-cicatrices.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
