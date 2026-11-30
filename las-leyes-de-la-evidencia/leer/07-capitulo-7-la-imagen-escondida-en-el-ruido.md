[← Anterior](06-capitulo-6-puntos-rayas-y-un-tono-fugitivo.md) · [Índice](README.md) · [Siguiente →](08-capitulo-8-el-canto-y-sus-impostores.md)

# Capítulo 7: La imagen escondida en el ruido

## Escena 1: Una fotografía que suena

El chirrido duraba treinta y seis segundos. Después callaba.

—Dices que hay una fotografía —protestó NILO—. Yo recibo un solo número cada vez. Una foto tiene dos dimensiones.

—Cuando lees un libro, ¿cuántas letras miras a la vez?

—Una tras otra. Los saltos de línea reconstruyen la página.

—Pues busca los saltos de línea.

**SSTV**, televisión de barrido lento, envía una imagen **por líneas**, convirtiendo el brillo en tono. La Estación Espacial Internacional la ha usado en eventos educativos. RadioPases entiende un modo llamado **Robot 36**.

### La anatomía de una línea

**Código real** · `radiopases/sstv.py`

```python
"""Deteccion y decodificacion automatica de imagenes
SSTV Robot 36 (ISS / ARISS) desde el audio de un
radio FM.

Robot 36: 240 lineas de 150 ms. Cada linea:
sincronismo 9 ms a 1200 Hz, porche 3 ms a 1500 Hz,
luminancia 88 ms (1500 Hz = negro, 2300 Hz =
blanco), separador 4,5 ms (1500 Hz en lineas pares,
2300 Hz en impares), porche 1,5 ms a 1900 Hz y croma
44 ms (R-Y en pares, B-Y en impares)."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter
from scipy.signal import butter, hilbert, sosfiltfilt

FS = 48000
T_SYNC, T_PORCH, T_Y, T_SEP, T_PORCH2, T_C = (0.009,
    0.003, 0.088, 0.0045, 0.0015, 0.044)
```

Cada línea dura 150 ms:

1. **Sincronismo:** 9 ms a 1200 Hz.
2. **Porche:** 3 ms a 1500 Hz.
3. **Luminancia:** 88 ms. 1500 Hz es negro y 2300 Hz blanco.
4. **Separador:** 4,5 ms; su tono dice qué color viene.
5. **Segundo porche:** 1,5 ms.
6. **Croma:** 44 ms de información de color.

La suma da exactamente 150 ms. Por 240 líneas, 36 segundos.

El tono de sincronismo, 1200 Hz, está **por debajo** de cualquier tono de imagen. Es una señal que no puede confundirse con el contenido.

**Código real** · `radiopases/sstv.py`

```python
LINEAS, P_NOM = 240, 0.150
_SOS = butter(6, [1000, 2600], btype="band", fs=FS,
    output="sos")
```

El filtro se diseña **una vez**, al importar, y se reutiliza.

## Escena 2: Leer la frecuencia instante a instante

**Código real** · `radiopases/sstv.py`

```python
def frecuencia_instantanea(x):
    s = sosfiltfilt(_SOS, x)
    z = hilbert(s)
    amp2 = np.abs(z[1:]) ** 2
    fi = np.diff(np.unwrap(np.angle(z))) * FS / (2
        * np.pi)
    k = np.ones(24)
    return np.convolve(fi * amp2, k,
        "same") / (np.convolve(amp2, k, "same") + 1e-20)
```

### La matemática de la frecuencia instantánea

1. La transformada de Hilbert crea la señal analítica `z`, un número complejo que gira.
2. `np.angle` da su ángulo, la **fase**. `unwrap` deshace los saltos de una vuelta completa.
3. La **frecuencia es la velocidad de giro**:

```text
 f = (cambio de fase) / (2 * pi) * FS
```

La última línea hace un **promedio ponderado por potencia**, sobre 24 muestras, medio milisegundo:

```text
 f_suave = suma(f * A²) / suma(A²)
```

Cuando la amplitud cae casi a cero, la fase se vuelve loca. Al ponderar por la potencia, esos instantes dudosos casi no votan.

## Escena 3: Encontrar el latido

**Código real** · `radiopases/sstv.py`

```python
def _indicador(fi):
    ind = (fi < 1350).astype("f8"); n = int(T_SYNC * FS)
    return np.convolve(ind, np.ones(n) / n, "same")
```

Se crea una señal de ceros y unos: ¿está la frecuencia por debajo de 1350 Hz? Luego se suaviza con una ventana igual a la duración del sincronismo.

—Con ruido —dijo NILO— esa señal vale uno muchas veces. No puedo distinguir un pulso verdadero.

—Uno solo, no. Pero tienes doscientos cuarenta, y sabes cada cuánto llegan.

### El plegado de fase

**Código real** · `radiopases/sstv.py`

```python
def _plegar(ind, periodos, celdas=600):
    t = np.arange(len(ind)) / FS
    mejor = (-1.0, P_NOM, 0, None)
    for P in periodos:
        fase = ((t % P) / P * celdas).astype(int)
        perfil = np.bincount(fase, weights=ind,
            minlength=celdas) / np.maximum(
            np.bincount(fase, minlength=celdas), 1)
        z = (perfil.max() - perfil.mean()) / (perfil.std()
            + 1e-9)
        if z > mejor[0]:
            mejor = (z, P, int(perfil.argmax()), perfil)
    return mejor
```

Imagina que enrollas la grabación en un cilindro cuya circunferencia mide 150 ms. Cada vuelta es una línea. Si hay un pulso periódico, cae **siempre en el mismo lado** del cilindro y se acumula. El ruido cae en cualquier parte y se reparte.

- `t % P` es el resto: en qué punto de la vuelta está cada instante.
- Eso se convierte en una de 600 **celdas**, de 0,25 ms cada una.
- `np.bincount` suma por celda; dividido entre la cuenta, da el promedio.
- La puntuación `z` mide cuánto sobresale la celda mayor.

Esta técnica se llama **plegado de época** y la usan los astrónomos con los púlsares.

Se prueban varios periodos porque los relojes del emisor y del grabador no son idénticos. Una diferencia pequeña, acumulada en cientos de vueltas, esparce el pico.

**Experimento** · promediar con periodo bueno y malo

```python
import numpy as np

rng = np.random.default_rng(2)
fs, P = 1000, 0.150
t = np.arange(36 * fs) / fs
pulso = ((t % P) < 0.009).astype(float)
x = 0.5 * pulso + rng.standard_normal(len(t))
x = np.convolve(x, np.ones(9) / 9, "same")

for periodo in (0.150, 0.1503, 0.152, 0.170):
    celda = ((t % periodo) / periodo * 150
             ).astype(int)
    perfil = (np.bincount(celda, x, 150)
              / np.bincount(celda, minlength=150))
    z = (perfil.max() - perfil.mean())
    z /= perfil.std()
    print(f"periodo {periodo * 1000:6.1f} ms"
          f"  z = {z:.1f}")
```

Salida:

```text
periodo  150.0 ms  z = 4.5
periodo  150.3 ms  z = 2.1
periodo  152.0 ms  z = 2.2
periodo  170.0 ms  z = 2.2
```

En cada muestra, el pulso era la mitad de la desviación del ruido. Igual que la aplicación, el programa suaviza con una ventana del ancho del pulso y luego pliega. Compara la puntuación del periodo correcto con las demás.

**Código real** · `radiopases/sstv.py`

```python
def ventanas_z(x, ventana=12.0, paso=3.0, progreso=None):
    """Puntuacion de 'huella Robot 36' por ventana:
    [(t0, t1, z)]. El ruido da z<3.8; SSTV da
    4.4-4.9."""
    n = len(x) / FS; pts = []; t = 0.0
    periodos = np.linspace(P_NOM - 0.00045,
        P_NOM + 0.00045, 7)
    while t + 4 <= n:
        a = int(t * FS)
        b = min(len(x), int((t + ventana) * FS))
        if b - a < 4 * FS:
            break
        fi = frecuencia_instantanea(x[a:b])
        z = _plegar(_indicador(fi), periodos)[0]
        pts.append((t, t + (b - a) / FS, float(z)))
        if progreso:
            progreso(t / n)
        t += paso
    return pts


def detectar(x, ventana=12.0, paso=4.0, umbral=4.2,
    progreso=None):
    """Tramos con la huella del sincronismo de Robot 36
    (pulso de 1200 Hz cada 150 ms). Devuelve [(t0,
    t1, z_max)]."""
    segs = []; actual = None
    for t0, t1, z in ventanas_z(x, ventana, paso,
        progreso):
        if z >= umbral:
            if actual and t0 <= actual[1] + 0.01:
                actual[1] = t1
                actual[2] = max(actual[2], z)
            else:
                actual = [t0, t1, z]; segs.append(actual)
    return [(a, b, c) for a, b, c in segs]
```

La detección recorre ventanas de 12 s y fusiona las que superan el umbral y se tocan. El comentario del código anota lo medido durante su ajuste: el ruido quedaba por debajo de 3,8 y SSTV entre 4,4 y 4,9; el umbral 4,2 vive en medio. Son cifras de las pruebas del autor, no una ley.

Un detalle de lectura: `segs.append(actual)` guarda la **misma lista** que luego se modifica. Al alargar `actual`, cambia el elemento guardado. Es el `b = a` del capítulo 1, usado a propósito. Por eso el final convierte cada una en tupla.

## Escena 4: Revelar la imagen

**Código real** · `radiopases/sstv.py`

```python
def _muestrear(fi, ta, tb, n):
    bordes = np.linspace(ta, tb, n + 1) * FS
    c = np.concatenate(([0.0], np.cumsum(fi)))
    i0 = np.clip(bordes[:-1].astype(int), 0, len(fi))
    i1 = np.clip(np.maximum(bordes[1:].astype(int),
          i0 + 1), 0, len(fi))
    return (c[i1] - c[i0]) / np.maximum(i1 - i0, 1)


def _a_nivel(f):
    return np.clip((f - 1500) / 800 * 255, 0, 255)


def _calidad_lineas(fi, t_sync, P):
    n = int((len(fi) / FS - t_sync) / P)
    q = np.zeros(max(n, 0))
    for k in range(n):
        ts = t_sync + k * P
        if ts < 0:
            continue
        s = fi[int(ts * FS):int((ts + T_SYNC) * FS)]
        q[k] = np.mean(s < 1350) if len(s) else 0
    return q
```

### Dos ideas elegantes

`_muestrear` divide un intervalo en `n` tramos y calcula el promedio de cada uno. Usa una **suma acumulada**:

```text
 suma de a hasta b = C[b] - C[a]
```

Con `C` calculada una vez, cada promedio cuesta dos lecturas, sin importar el tamaño del tramo.

`_a_nivel` es una **interpolación lineal**: 1500 Hz da 0 y 2300 Hz da 255.

`_calidad_lineas` pregunta, para cada línea, qué fracción de su sincronismo estuvo realmente abajo. Cada línea recibe una nota entre 0 y 1.

**Código real** · `radiopases/sstv.py`

```python
def decodificar_tramo(x, t0, t1, relleno=1.5):
    """Decodifica UNA imagen cuyo final cae dentro de
    [t0, t1] (segundos del audio). Devuelve dict o
    None."""
    a0 = max(0.0, t0 - relleno)
    a1 = min(len(x) / FS, t1 + relleno)
    xs = x[int(a0 * FS):int(a1 * FS)]
    fi = frecuencia_instantanea(xs)
    z, P, celda, perfil = _plegar(_indicador(fi),
        np.linspace(P_NOM - 0.0004, P_NOM + 0.0004, 81))
    t_sync = (celda + 0.5) / 600 * P - T_SYNC / 2
    q = _calidad_lineas(fi, t_sync, P)
    if len(q) < 20:
        return None
    qs = np.convolve(q, np.ones(5) / 5, "same")
    buenas = np.flatnonzero(qs > 0.4)
    if len(buenas) < 12:
        return None
    n_ult = int(buenas[-1])
    n_pri = max(0, n_ult - LINEAS + 1)
    n_ult = min(n_ult, len(q) - 2)
    Y = np.zeros((LINEAS, 320))
    Cc = np.zeros((LINEAS, 160))
    sep = np.zeros(LINEAS)
    cal = np.zeros(LINEAS)
    for j in range(LINEAS):
        n = n_ult - (LINEAS - 1) + j
        ts = t_sync + n * P
        if n < 0 or ts < 0 or ts + P > len(fi) / FS:
            continue
        Y[j] = _muestrear(fi, ts + T_SYNC + T_PORCH,
            ts + T_SYNC + T_PORCH + T_Y, 320)
        t1_ = ts + T_SYNC + T_PORCH + T_Y
        i0 = int((t1_ + 0.0008) * FS)
        sep[j] = np.median(
            fi[i0:max(int((t1_ + T_SEP - 0.0008) * FS),
                i0 + 1)])
        Cc[j] = _muestrear(fi, t1_ + T_SEP + T_PORCH2,
            t1_ + T_SEP + T_PORCH2 + T_C, 160)
        cal[j] = q[n]
    idx = np.arange(LINEAS)
    score0 = np.sum(cal * (sep - 1900)
        * np.where(idx % 2 == 0, -1, 1))
    par0 = 0 if score0 >= 0 else 1
    Yn = _a_nivel(Y)
    Cn = _a_nivel(Cc)
    rgb = np.zeros((LINEAS, 320, 3))
    for k in range(LINEAS):
        es_ry = (k - par0) % 2 == 0
        otro = k + 1 if k + 1 < LINEAS else k - 1
        ry, by = (Cn[k],
            Cn[otro]) if es_ry else (Cn[otro], Cn[k])
        cr = np.repeat(ry, 2) - 128
        cb = np.repeat(by, 2) - 128
        rgb[k, :, 0] = Yn[k] + 1.402 * cr
        rgb[k, :, 1] = Yn[k] - 0.344 * cb - 0.714 * cr
        rgb[k, :, 2] = Yn[k] + 1.772 * cb
    rgb = np.clip(rgb, 0, 255).astype("u1")
    gris = np.clip(Yn, 0, 255).astype("u1")
    t_fin = a0 + t_sync + (n_ult + 1) * P
    return {"rgb": rgb, "gris": gris, "calidad": cal,
        "periodo_ms": P * 1000, "z": float(z),
        "t_inicio": t_fin - LINEAS * P, "t_fin": t_fin,
        "lineas_ok": int((cal > 0.6).sum()),
        "lineas_parciales": int(((cal > 0.3)
            & (cal <= 0.6)).sum())}
```

La reconstrucción, por pasos:

1. Recorta el tramo con un margen.
2. Ajusta el periodo con 81 candidatos, mucho más finos que en la detección. Primero rápido y grueso, luego fino.
3. La celda del pico fija la **fase**: dónde empieza cada línea.
4. Busca la **última** línea buena y cuenta 240 hacia atrás.
5. Muestrea 320 puntos de brillo y 160 de color.
6. Decide la paridad.
7. Combina y convierte a color.

### ¿Cuál línea es par?

Las líneas pares llevan el color rojo y las impares el azul. Si empiezas a contar en la línea equivocada, los colores se **intercambian**.

El separador lo dice: 1500 Hz en pares y 2300 Hz en impares. Pero cada medida es ruidosa. Así que **votan las 240**:

```text
 voto = calidad * (tono - 1900) * (+1 o -1)
```

1900 es el punto medio. El signo alterna según la paridad supuesta. La calidad hace que las líneas buenas pesen más. El signo de la suma decide.

### La matemática del color

El brillo `Y` y dos diferencias de color:

```text
 R = Y + 1,402 * cr
 G = Y - 0,344 * cb - 0,714 * cr
 B = Y + 1,772 * cb
```

donde `cr` y `cb` se miden desde el centro, 128. El ojo distingue mejor el detalle en el brillo que en el color. Por eso Robot 36 envía brillo en todas las líneas con 320 puntos, y de cada color la mitad de líneas y de puntos. `np.repeat` duplica la croma en horizontal, y cada línea **toma prestada** de su vecina la componente que le falta.

La función entrega **una** imagen. Si un tramo detectado contuviera dos seguidas, sin pausa que las separe, solo se reconstruiría la que termina al final. Es una consecuencia del diseño que conviene conocer.

## Escena 5: Reparar sin mentir

**Código real** · `radiopases/sstv.py`

```python
def reparar(rgb, calidad, umbral=0.6, maximo=14):
    """Rellena las lineas con mal sincronismo
    interpolando entre las vecinas buenas (solo para
    publicar)."""
    out = rgb.astype("f4")
    buenas = np.flatnonzero(calidad >= umbral)
    n = 0
    for l in np.flatnonzero(calidad < umbral):
        a = buenas[buenas < l]; b = buenas[buenas > l]
        if len(a) and len(b) and b[0] - a[-1] <= maximo:
            w = (l - a[-1]) / (b[0] - a[-1])
            out[l] = (1 - w) * rgb[a[-1]] + w * rgb[b[0]]
            n += 1
    return out.clip(0, 255).astype("u1"), n
```

—Interpolar una línea perdida es inventar —acusó NILO.

—Es estimar. La pregunta es si lo dices.

La reparación tiene límites a la vista:

- Solo líneas con nota baja.
- Solo si hay líneas buenas **arriba y abajo**.
- Solo si el hueco mide 14 o menos.
- Devuelve **cuántas** reparó.

El peso `w` mezcla las dos vecinas según la distancia. La docstring dice «solo para publicar»: la medida de calidad se toma sobre la imagen sin reparar.

**Código real** · `radiopases/sstv.py`

```python
def mejorar_color(rgb_rep):
    """Mediana en la luminancia y suavizado de la croma
    (el color de SSTV llega con mas ruido que el
    brillo)."""
    im = Image.fromarray(
        np.array(Image.fromarray(rgb_rep).resize((960,
              720), Image.NEAREST))).convert("YCbCr")
    a = np.array(im).astype("f4")
    a[..., 0] = median_filter(a[..., 0], size=(3, 3))
    for c in (1, 2):
        a[..., c] = gaussian_filter(median_filter(a[...,
                c], size=(9, 5)), (2, 1.5))
    a[..., 0] = np.clip((a[..., 0] - 12) * 1.08, 0, 255)
    return np.array(Image.fromarray(a.clip(0,
            255).astype("u1"), "YCbCr").convert("RGB"))


def mejorar_gris(gris):
    g = np.array(Image.fromarray(gris).resize((960, 720),
          Image.NEAREST)).astype("f4")
    b = gaussian_filter(median_filter(g, size=(3, 9)),
        (3, 2.0))
    lo, hi = np.percentile(b, 3), np.percentile(b, 99.7)
    return (np.clip((b - lo) / (hi - lo + 1e-6), 0,
          1) * 255).astype("u1")
```

El **filtro de mediana** sustituye cada punto por la mediana de su entorno. Elimina motas aisladas conservando bordes mejor que un promedio. La **gaussiana** suaviza. La croma recibe un filtrado más fuerte que el brillo, porque llega con más ruido y el ojo tolera mejor su borrosidad.

**Código real** · `radiopases/sstv.py`

```python
def guardar_imagenes(res, carpeta, prefijo):
    """Escribe PNG: original 640x480 (para ARISS),
    color grande, gris, reparada, mejorada. Devuelve
    rutas y metricas."""
    carpeta.mkdir(parents=True, exist_ok=True)
    rgb, cal = res["rgb"], res["calidad"]
    big = lambda a: Image.fromarray(a).resize((960, 720),
        Image.NEAREST)
    rep, nrep = reparar(rgb, cal)
    pct = res["lineas_ok"] / LINEAS
    f = {"original_640": carpeta
        / f"{prefijo}_original_640x480.png",
        "color": carpeta / f"{prefijo}_color.png",
        "gris": carpeta / f"{prefijo}_gris.png",
        "reparada_640": carpeta
        / f"{prefijo}_reparada_640x480.png",
        "mejorada_640": carpeta
        / f"{prefijo}_mejorada_640x480.png"}
    Image.fromarray(rgb).resize((640, 480),
        Image.LANCZOS).save(f["original_640"])
    big(rgb).save(f["color"])
    big(res["gris"]).save(f["gris"])
    Image.fromarray(rep).resize((640, 480),
        Image.LANCZOS).save(f["reparada_640"])
    if pct >= 0.5:
        Image.fromarray(mejorar_color(rep)).resize((640,
              480), Image.LANCZOS).save(f["mejorada_640"])
        f["publicar"] = f["mejorada_640"]
    # senal debil: el color es ruido; se publica en blanco
    # y negro filtrado
    else:
        Image.fromarray(mejorar_gris(res["gris"])).resize(
            (640, 480), Image.LANCZOS).save(
            f["mejorada_640"])
        f["publicar"] = f["mejorada_640"]
    np.save(carpeta / f"{prefijo}_calidad.npy", cal)
    return {k: str(v) for k, v in f.items()}, nrep


def clasificar(pct):
    if pct >= 0.85: return "casi completa"
    if pct >= 0.5: return "parcial"
    return "debil"
```

Se guardan **varias versiones**: la original sin retocar, una grande, una en gris, la reparada y la mejorada. La evidencia nunca se sustituye por su versión bonita.

Cuando menos de la mitad de las líneas son buenas, la imagen para publicar sale en **blanco y negro**: el comentario dice por qué, el color sería ruido.

`np.save` conserva la nota de cada línea. Con ella, otra persona puede auditar qué partes eran sólidas.

## Escena 6: El experimento completo

—No me creo un decodificador que solo he leído —dijo Vantor—. Fabrica una transmisión con una imagen que conozcas. Luego pídele que la recupere.

NILO escribió el emisor: barras verticales de brillo, sin color, y encima un poco de ruido.

**Experimento** · un emisor de juguete y la app

```python
import numpy as np
from radiopases import sstv

FS = sstv.FS
BARRAS = np.repeat(
    np.array([20, 70, 120, 170, 220, 120, 70,
              20]), 40).astype(float)

def hz(nivel):
    return 1500 + nivel / 255 * 800

partes = []          # (frecuencia, segundos)
for k in range(240):
    sep = 1500 if k % 2 == 0 else 2300
    partes += [(1200, .009), (1500, .003)]
    partes += [(hz(v), .088 / 320)
               for v in BARRAS]
    partes += [(sep, .0045), (1900, .0015),
               (hz(128), .044)]
fines = np.cumsum([d for _, d in partes])
t = np.arange(int(fines[-1] * FS)) / FS
frec = np.array([f for f, _ in partes])[
    np.searchsorted(fines, t, side="right")
    .clip(0, len(partes) - 1)]
senal = 0.5 * np.sin(
    2 * np.pi * np.cumsum(frec) / FS)

rng = np.random.default_rng(4)
hueco = np.zeros(FS * 6)
x = np.r_[hueco, senal, hueco]
x = x + rng.standard_normal(len(x)) * 0.08
tramos = sstv.detectar(x)
print("tramos con huella:", len(tramos))
r = sstv.decodificar_tramo(
    x, tramos[0][0], tramos[0][1])
print("lineas claras:", r["lineas_ok"], "/ 240")
print(f"periodo: {r['periodo_ms']:.2f} ms")
print(f"inicio: {r['t_inicio']:.2f} s")
real = BARRAS[20::40]
leido = r["gris"][:, 20::40].mean(0)
print("enviado", real.astype(int).tolist())
print("leido  ", leido.round().astype(int)
      .tolist())

ruido = rng.standard_normal(FS * 48) * 0.3
print("control de ruido:",
      len(sstv.detectar(ruido)), "tramos")
```

Salida:

```text
tramos con huella: 1
lineas claras: 239 / 240
periodo: 150.00 ms
inicio: 6.15 s
enviado [20, 70, 120, 170, 220, 120, 70, 20]
leido   [20, 69, 119, 169, 219, 120, 70, 20]
control de ruido: 0 tramos
```

Los niveles leídos coinciden casi punto por punto con los enviados, y el control de ruido no produjo nada. Vantor, sin embargo, señaló otra línea.

—¿En qué segundo empezaste a transmitir?

—En el 6,00. La aplicación dice 6,15.

—La diferencia es de 150 milisegundos. ¿Te suena la cifra?

—Es exactamente **una línea**.

NILO siguió el rastro. La imagen terminaba en el segundo 42,0. Las dos últimas líneas verdaderas tenían nota 0,98; las tres siguientes, ya de puro ruido, notas pequeñas pero no nulas. El código suaviza las notas de **cinco en cinco** y llama buena a la media mayor que 0,4. Para la primera línea que sigue al final, la ventana contiene dos líneas excelentes y tres de ruido. Dos excelentes aportan unos 0,39; basta una pizca más para cruzar el umbral.

El decodificador tomó esa línea de ruido como la última y contó 240 hacia atrás. Por eso la imagen **pierde su primera línea** y gana una falsa al final: 239 de 240 claras. En una variante del experimento con muy poco ruido, el corrimiento fue de dos líneas.

Una corrección posible, que **no está** en la versión 7.4, sería usar el suavizado para localizar el final y después retroceder hasta la última línea cuya nota **sin suavizar** supere el umbral.

Este emisor es **ideal**: relojes perfectos, sin desvanecimientos ni Doppler. Demuestra que las piezas encajan. No dice cómo se comportará con una señal débil de verdad.

## Bitácora del capítulo

- Una imagen puede viajar como una secuencia, si hay marcas de línea.
- La frecuencia es la velocidad de giro de la fase.
- Ponderar por potencia silencia los instantes dudosos.
- Plegar por el periodo suma lo periódico y reparte el ruido.
- Una suma acumulada da promedios de cualquier tramo al instante.
- Cuando un voto es débil, que voten todos, con pesos.
- Estimar es legítimo si se declara y se limita.
- Un decodificador se prueba con una entrada de respuesta conocida y con ruido.

### Cuaderno de deudas

10. El final de una imagen SSTV puede situarse una línea o dos más tarde de lo real, con lo que se pierden las primeras. **Reproducido** con una transmisión sintética. No se ha medido en grabaciones reales.
11. Si un tramo contiene dos imágenes seguidas, solo se reconstruye la que termina al final. **Deducido del código.**

### Ejercicios del aprendiz

1. ¿Cuántos segundos dura una imagen Robot 36 completa?
2. Si el periodo estimado tuviera un error de 0,05 ms, ¿cuánto se desplazaría la última línea respecto a la primera?

Primera: 240 × 0,150 = 36 s. Segunda: 239 × 0,05 = unos 12 ms, más que todo el sincronismo. Por eso se ajusta el periodo con tanta finura.

## Epílogo del capítulo

La siguiente grabación traía algo que ningún reglamento describía: una serie de notas, como una caja de música.

—Una melodía —dijo NILO—. No hay sincronismo, ni diccionario, ni suma de control.

—¿Y cómo sabrás que no la estás imaginando?

—Tendré que saber describir a todos sus **impostores**.

---

[← Anterior](06-capitulo-6-puntos-rayas-y-un-tono-fugitivo.md) · [Índice](README.md) · [Siguiente →](08-capitulo-8-el-canto-y-sus-impostores.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
