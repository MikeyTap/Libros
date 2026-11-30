[← Anterior](11-capitulo-11-leer-bajo-el-umbral.md) · [Índice](README.md) · [Siguiente →](13-capitulo-13-el-testigo-del-cielo.md)

# Capítulo 12: La portadora invisible

## Escena 1: Una señal sin faro

El nuevo expediente decía **AO-73**, también llamado FUNcube-1, un satélite educativo.

—No veo la portadora —dijo NILO—. Solo una mancha ancha.

—No la verás. No está.

Su modulación es **BPSK**: cada símbolo es la misma onda, o la misma onda **invertida**. Como ambas aparecen más o menos por igual, en promedio se cancelan. La frecuencia central queda sin línea propia.

—¿Cómo hallo algo que se anula?

—Haz que deje de anularse.

### Dos caminos

**Código real** · `radiopases/funcube.py`

```python
"""AO-73 / FUNcube-1 (BPSK 1200, AO-40 FEC): tramas
verificadas por Reed-Solomon, telemetria, mensaje e
historia de orbita.

Dos caminos: gr_satellites tal cual (referencia) y
un demodulador propio que mide la portadora y el
reloj de simbolos reales de la grabacion y entrega
los simbolos al MISMO bloque Viterbi + Reed-Solomon
de gr_satellites."""
```

El módulo tiene un diseño de **doble testigo**:

1. gr_satellites tal cual, como referencia.
2. Un demodulador propio, que mide la señal real y entrega sus símbolos al **mismo** corrector de errores de gr_satellites.

Los dos comparten la etapa final. No son independientes del todo. Lo son en la parte que mide la señal y recupera los símbolos.

**Código real** · `radiopases/funcube.py`

```python
import argparse, csv, datetime as dt, math, subprocess, \
    sys
from pathlib import Path
import numpy as np
from scipy.signal import firwin, fftconvolve
from scipy import fft as sfft
from . import config as C

NORAD = 39444
FS = 9600
SYMS = 1200.0
```

**Código real** · `radiopases/funcube.py`

```python
def es_funcube(norad, nombre=""):
    return int(norad or 0) == NORAD or "FUNCUBE-1" in (
        nombre or "").upper() or "AO-73" in (nombre
        or "").upper()


def _rrc(alfa, sps=8, span=10):
    t = np.arange(-span * sps, span * sps + 1) / sps
    with np.errstate(all="ignore"):
        h = (np.sin(np.pi * t * (1 - alfa)) + 4 * alfa * t
            * np.cos(np.pi * t * (1 + alfa))) / (np.pi * t
            * (1 - (4 * alfa * t) ** 2))
    h[t == 0] = 1 - alfa + 4 * alfa / np.pi
    m = np.isclose(np.abs(t), 1 / (4 * alfa))
    h[m] = alfa / np.sqrt(2) * ((1 + 2 / np.pi)
        * np.sin(np.pi / 4 / alfa) + (1 - 2 / np.pi)
        * np.cos(np.pi / 4 / alfa))
    return h / np.sqrt(np.sum(h ** 2))


def _a9600(z48, f0):
    s = z48 * np.exp(-2j * np.pi * f0
        * np.arange(len(z48)) / 48000)
    s = fftconvolve(s, firwin(401, 2400, fs=48000),
        "same")[::5]
    return s / (np.sqrt(np.mean(np.abs(s) ** 2)) + 1e-12)
```

`_rrc` es el filtro de **coseno alzado en raíz**. La idea: el emisor y el receptor aplican cada uno la «raíz» de un filtro que, completo, hace que cada símbolo no estorbe a sus vecinos en el instante de la decisión. El parámetro `alfa` regula su anchura. Las dos máscaras resuelven los puntos donde la fórmula daría cero entre cero, usando su **límite**.

`_a9600` centra la señal, filtra y se queda con una de cada 5 muestras: de 48 000 a 9600, ocho por símbolo. Filtrar **antes** de descartar evita que las frecuencias altas se disfracen de bajas, el **aliasing**.

## Escena 2: Hacer visible lo invisible

### La matemática del cuadrado

En BPSK, la señal es la portadora multiplicada por `+1` o `-1`. Al **elevar al cuadrado**:

```text
 (+1)² = 1        (-1)² = 1
```

El dato desaparece. Queda una línea limpia en el **doble** del desplazamiento de la portadora. Por eso en el código la frecuencia hallada se divide entre 2.

Y hay un segundo truco: en el **módulo al cuadrado**, el ritmo de los cambios de símbolo deja una línea en la frecuencia del **reloj**.

**Experimento** · la portadora aparece al cuadrado

```python
import numpy as np

FS = 9600
rng = np.random.default_rng(3)
bits = rng.choice([-1.0, 1.0], 4800)
s = np.repeat(bits, 8)
t = np.arange(len(s)) / FS
z = s * np.exp(2j * np.pi * 137.0 * t)
z += 0.5 * (rng.standard_normal(len(s))
            + 1j * rng.standard_normal(len(s)))

f = np.fft.fftfreq(1 << 18, 1 / FS)
for nombre, y in (("tal cual ", z),
                  ("cuadrado ", z ** 2)):
    S = np.abs(np.fft.fft(y, 1 << 18))
    m = np.abs(f) < 1100
    j = S[m].argmax()
    q = S[m][j] / np.median(S[m])
    print(f"{nombre} pico en {f[m][j]:7.1f} Hz"
          f"  contraste {q:6.1f}")
print("portadora real: 137.0 Hz")
```

Salida:

```text
tal cual  pico en   101.1 Hz  contraste    6.0
cuadrado  pico en   274.0 Hz  contraste  146.5
portadora real: 137.0 Hz
```

En la señal tal cual, el pico más alto no señala la portadora. En el cuadrado aparece una línea nítida cerca del **doble** de 137.

**Código real** · `radiopases/funcube.py`

```python
def _reloj_de(seg):
    """frecuencia y fuerza de la linea de reloj de
    simbolos en |y|^2"""
    p = np.abs(seg) ** 2; n = 1 << 19
    S = np.abs(sfft.rfft((p - p.mean())
          * np.hanning(len(p)), n))
    f = np.arange(len(S)) * FS / n
    m = (f > 1194) & (f < 1210)
    ref = np.median(S[(f > 900) & (f < 1500)])
    j = int(S[m].argmax())
    return float(f[m][j]), float(S[m][j] / (ref + 1e-12))


def medir(z48, log=print):
    """Busca la senal BPSK1200: devuelve portadora(t) =
    a + b*t (Hz), reloj(t) = r0 + pend*(t - tc), y
    el tramo util en s."""
    mejor = None
    for c in range(-3000, 3001, 500):
        y = fftconvolve(_a9600(z48, c), _rrc(0.5), "same")
        v = []
        for a in range(0, len(y) // FS - 8, 8):
            v.append((a + 4,
                ) + _reloj_de(y[a * FS:(a + 8) * FS]))
        fuertes = sorted((r for r in v),
            key=lambda r: -r[2])[:8]
        punt = sum(r[2] for r in fuertes)
        if mejor is None or punt > mejor[0]:
            mejor = (punt, c, fuertes)
    _, c, fuertes = mejor
    if np.median([r[2] for r in fuertes]) < 6.0:
        return None
    y = _a9600(z48, c); pts = []
    zonas = sorted({int(r[0]) - 4 for r in fuertes})
    a0, a1 = max(0, min(zonas) - 60), min(len(y) // FS,
        max(zonas) + 70)
    for a in range(a0, max(a0 + 1, a1 - 4), 2):
        s = y[a * FS:(a + 4) * FS]
        if len(s) < 4 * FS:
            continue
        S = np.abs(sfft.fft((s ** 2) * np.hanning(len(s)),
              1 << 18))
        f = np.fft.fftfreq(1 << 18, 1 / FS)
        m = np.abs(f) < 1100
        j = int(S[m].argmax())
        q = S[m][j] / np.median(S[m])
        if q > 8:
            pts.append((a + 2.0, c + f[m][j] / 2, q))
    if len(pts) < 4:
        return None
    P = np.array(pts)
    rng = np.random.default_rng(1)
    top = None
    # recta robusta (RANSAC): ignora portadoras ajenas
    for _ in range(600):
        i, j = rng.choice(len(P), 2, replace=False)
        if abs(P[i, 0] - P[j, 0]) < 6:
            continue
        b = (P[j, 1] - P[i, 1]) / (P[j, 0] - P[i, 0])
        a = P[i, 1] - b * P[i, 0]
        ok = np.abs(P[:, 1] - a - b * P[:, 0]) < 8
        val = P[ok, 2].sum()
        if abs(b) < 3 and (top is None or val > top[0]):
            top = (val, ok)
    if top is None or top[1].sum() < 4:
        return None
    ok = top[1]
    b, a = np.polyfit(P[ok, 0], P[ok, 1], 1,
        w=np.sqrt(P[ok, 2]))
    t0, t1 = P[ok, 0].min(), P[ok, 0].max()
    z = _derotar(z48, a, b, t0, t1)
    y = fftconvolve(z, _rrc(0.5), "same"); rel = []
    for s0 in range(int(t0), int(t1) - 8, 8):
        f, q = _reloj_de(y[s0 * FS:(s0 + 10) * FS])
        if q > 8:
            rel.append((s0 + 5.0, f, q))
    if len(rel) < 2:
        return None
    R = np.array(rel)
    med = np.median(R[:, 1])
    R = R[np.abs(R[:, 1] - med) < 0.4]
    pend, r_tc = np.polyfit(R[:, 0] - (t0 + t1) / 2,
        R[:, 1], 1, w=np.sqrt(R[:,
            2])) if len(R) > 2 else (0.0, med)
    m = {"a": float(a), "b": float(b), "t0": float(t0),
        "t1": float(t1), "tc": float((t0 + t1) / 2),
        "r0": float(r_tc),
        "pend": float(np.clip(pend, -0.01, 0.01))}
    log(f"AO-73: portadora "
        f"{m['a'] + m['b'] * m['tc']:+.0f} Hz (deriva "
        f"{m['b']:+.2f} Hz/s), reloj {m['r0']:.2f} "
        f"baudios, señal util {t0:.0f}-{t1:.0f} s")
    return m
```

`medir` trabaja en cuatro pasos:

1. **Barrido grueso:** prueba centros cada 500 Hz y puntúa por la fuerza de la línea de reloj. Si ni los mejores tramos la muestran con fuerza, devuelve `None`.
2. **Puntos de portadora:** cada 2 s estima la frecuencia con el cuadrado.
3. **Ajuste de una recta** a esos puntos, robusto.
4. **Reloj:** tras quitar la portadora, mide los baudios a lo largo del tiempo y ajusta otra recta.

## Escena 3: Los puntos que mienten

Entre los puntos de portadora había algunos disparatados: otras emisiones que, por un momento, dominaban.

—Ajusta una recta por mínimos cuadrados —propuso Vantor.

NILO lo hizo. La recta se fue a ningún lado.

### RANSAC: consenso por muestreo

Los **mínimos cuadrados** castigan el cuadrado del error, así que un solo punto lejano tira con enorme fuerza. **RANSAC** razona al revés:

1. Elige **dos puntos** al azar.
2. Traza su recta.
3. Cuenta cuántos puntos quedan cerca.
4. Repite cientos de veces.
5. Quédate con la recta de más apoyo y ajusta **solo** con sus aliados.

En la aplicación: 600 intentos, margen de 8 Hz, apoyo medido por la calidad de los puntos, y una restricción física: la deriva debe ser menor de 3 Hz por segundo.

**Experimento** · una recta entre impostores

```python
import numpy as np

rng = np.random.default_rng(8)
t = np.arange(0, 120, 3.0)
f = 400 - 1.2 * t + rng.normal(0, 1.5, len(t))
malos = rng.choice(len(t), 12, replace=False)
f[malos] = rng.uniform(-900, 900, 12)

b, a = np.polyfit(t, f, 1)
print(f"minimos cuadrados: {a:7.1f} "
      f"{b:+6.2f} Hz/s")

mejor = None
for _ in range(600):
    i, j = rng.choice(len(t), 2, replace=False)
    b = (f[j] - f[i]) / (t[j] - t[i])
    a = f[i] - b * t[i]
    ok = np.abs(f - a - b * t) < 8
    if mejor is None or ok.sum() > mejor.sum():
        mejor = ok
b, a = np.polyfit(t[mejor], f[mejor], 1)
print(f"RANSAC:            {a:7.1f} "
      f"{b:+6.2f} Hz/s")
print(f"verdad:              400.0  -1.20 Hz/s")
print("puntos aliados:", int(mejor.sum()),
      "de", len(t))
```

Salida:

```text
minimos cuadrados:   240.4  -1.27 Hz/s
RANSAC:              400.5  -1.21 Hz/s
verdad:              400.0  -1.20 Hz/s
puntos aliados: 28 de 40
```

La semilla fija, en el código real y aquí, hace que el resultado sea **reproducible**.

**Código real** · `radiopases/funcube.py`

```python
def _derotar(z48, a, b, t0, t1):
    base = a + b * (t0 + t1) / 2
    z = _a9600(z48, base)
    t = np.arange(len(z)) / FS
    res = a + b * np.clip(t, t0 - 12, t1 + 12) - base
    return z * np.exp(-2j * np.pi * np.cumsum(res) / FS)


def _remuestrear(y, r0, pend, tc, a_s, z_s):
    """8 muestras exactas por simbolo para el reloj
    medido"""
    t = np.arange(len(y)) / FS
    sim = r0 * t + pend * ((t - tc) ** 2 - tc ** 2) / 2
    k = np.arange(int(sim[int(a_s * FS)] * 8),
        int(sim[min(int(z_s * FS), len(y) - 1)] * 8)) / 8
    pos = np.interp(k, sim, t) * FS
    i = np.clip(pos.astype(int) - 1, 0, len(y) - 4)
    u = pos - i - 1
    p0, p1, p2, p3 = y[i], y[i + 1], y[i + 2], y[i + 3]
    yk = p1 + 0.5 * u * (p2 - p0 + u
        * (2 * p0 - 5 * p1 + 4 * p2 - p3 + u
          * (3 * (p1 - p2) + p3 - p0)))
    return yk, pos / FS
```

`_derotar` quita la portadora que cambia con el tiempo, integrando su frecuencia como hiciste en el capítulo 6. Fuera del tramo medido, con un margen, congela el valor en lugar de extrapolar sin límite.

### El reloj que no marca 1200

El nominal es 1200 baudios. El programa **mide** el valor de cada grabación y su cambio. En una grabación del proyecto, el reloj medido fue de 1202,5. El código no necesita saber por qué difiere: lo mide.

—¿Importa un 0,2 %?

—Calcula cuánto se desplaza en cien segundos.

—Son 250 símbolos. Sin corregirlo, estaría leyendo cualquier cosa.

`_remuestrear` cuenta cuántos símbolos han pasado en cada instante, una función `sim(t)` con un término cuadrático, y **la invierte** para saber en qué instante tomar cada octavo de símbolo. El valor entre muestras se calcula con una **interpolación cúbica** de cuatro puntos.

## Escena 4: Muchas maneras de escuchar

**Código real** · `radiopases/funcube.py`

```python
def _blandos(y, fase, modo, w):
    d = y[fase::8]
    if modo == "dif":
        s = np.real(d[1:] * np.conj(d[:-1]))
        s /= np.sqrt(fftconvolve(s ** 2,
              np.ones(512) / 512, "same") + 1e-12)
        return np.clip(s, -4, 4)
    q = fftconvolve(d ** 2, np.hanning(w), "same")
    b = np.real(d * np.exp(-0.5j
          * np.unwrap(np.angle(q))))
    b /= np.sqrt(fftconvolve(b ** 2, np.ones(512) / 512,
          "same") + 1e-12)
    return np.clip(np.sign(b[1:] * b[:-1])
        * np.minimum(np.abs(b[1:]), np.abs(b[:-1])), -4,
        4)
```

Hay dos maneras de decidir:

- **Diferencial:** compara cada símbolo con el anterior. No necesita conocer la fase exacta; paga con algo más de ruido.
- **Coherente:** estima la fase con el cuadrado suavizado en una ventana de ancho `w`, la quita y después compara.

Devuelve **valores blandos**, recortados entre −4 y 4: signo y confianza.

**Código real** · `radiopases/funcube.py`

```python
def _fec(soft, umbral=22):
    """[(trama, errores corregidos)] que acepta
    Reed-Solomon (bloque de gr-satellites)"""
    import pmt
    from gnuradio import gr, blocks
    from satellites.components.deframers.\
        ao40_fec_deframer import ao40_fec_deframer
    tb = gr.top_block()
    src = blocks.vector_source_f(
        soft.astype(np.float32).tolist())
    d = ao40_fec_deframer(syncword_threshold=umbral,
        options=argparse.Namespace(
          syncword_threshold=umbral))
    dbg = blocks.message_debug()
    tb.connect(src, d)
    tb.msg_connect((d, "out"), (dbg, "store"))
    tb.start()
    tb.wait()
    out = []
    for i in range(dbg.num_messages()):
        m = dbg.get_message(i)
        meta = pmt.to_python(pmt.car(m)) or {}
        out.append((bytes(pmt.u8vector_elements(
                  pmt.cdr(m))),
              int(meta.get("rs_errors", -1))))
    return out
```

### El corrector de errores

La telemetría viaja protegida por **FEC**, corrección de errores hacia delante. El emisor añade redundancia para que el receptor **repare** sin pedir repetición. El esquema, llamado AO-40, combina:

- Un **código convolucional**, que se decodifica con Viterbi, el mismo algoritmo que siguió el tono fugitivo.
- Un código **Reed-Solomon**, que corrige bytes erróneos y avisa cuando hay demasiados.
- **Entrelazado**, que dispersa las ráfagas de errores.

Las tres importaciones están **dentro** de la función. Así el resto de RadioPases funciona aunque GNU Radio no esté instalado; es una **importación diferida**.

El bloque se conecta como un grafo: una fuente de números, el desentramador y un recolector de mensajes.

**Código real** · `radiopases/funcube.py`

```python
def decodificar_propio(z48, m, log=print,
    progreso=lambda p: None):
    z = _derotar(z48, m["a"], m["b"], m["t0"], m["t1"])
    a_s, z_s = max(0.0, m["t0"] - 45), min(len(z) / FS
        - 1, m["t1"] + 45)
    relojes = [(0.0, 0.0), (0.0, -0.0015), (0.06, 0.0),
        (-0.06, 0.0), (0.12, -0.0015), (-0.14, 0.0)]
    modos = (("dif", 0), ("coh", 65), ("coh", 129),
        ("coh", 257), ("coh", 33))
    total = 3 * len(relojes) * len(modos); n = 0; U = {}
    for alfa in (0.5, 0.35, 0.8):
        y0 = fftconvolve(z, _rrc(alfa), "same")
        for dr, dp in relojes:
            y, _ = _remuestrear(y0, m["r0"] + dr,
                m["pend"] + dp, m["tc"], a_s, z_s)
            for modo, w in modos:
                for fase in range(8):
                    for trama, err in _fec(_blandos(y,
                          fase, modo, w)):
                        u = U.setdefault(trama,
                            {"rs": 99, "variantes": 0})
                        u["rs"] = min(u["rs"], err)
                        u["variantes"] += 1
                n += 1; progreso(n / total)
        log(f"AO-73: {len(U)} trama(s) distintas con "
            f"Reed-Solomon tras {n}/{total} variantes")
    return U
```

El producto de 3 filtros, 6 ajustes de reloj y 5 modos da **90 variantes**; cada una se prueba en 8 fases. Son 720 pasadas por el corrector.

—Setecientos veinte billetes —advirtió Vantor.

—Pero aquí el premio es mucho más difícil. Reed-Solomon con su redundancia rechaza casi cualquier basura. No es un control de 16 bits.

Para cada trama se guardan el menor número de bytes corregidos y en cuántas variantes apareció.

**Código real** · `radiopases/funcube.py`

```python
def decodificar_grsat(ruta_iq, f_off, carpeta, log=print):
    if not C.GRSAT:
        return None
    script = Path(C.GRSAT).with_suffix(".py")
    cmd = ([sys.executable, str(script)]
        if script.exists() else [C.GRSAT]) + ["AO-73",
        "--wavfile", str(ruta_iq), "--samp_rate", "48000",
        "--iq", "--f_offset", f"{f_off:.0f}",
        "--syncword_threshold", "12", "--kiss_out",
        str(carpeta / "grsat_AO73.kss")]
    k = carpeta / "grsat_AO73.kss"
    if k.exists():
        k.unlink()
    try:
        r = subprocess.run(cmd, capture_output=True,
            text=True, errors="replace", timeout=900,
            env=C.entorno_gr())
    except Exception as e:
        log(f"AO-73: gr_satellites no pudo ejecutarse "
            f"({e})")
        return None
    if r.returncode:
        log(f"AO-73: gr_satellites terminó con error: "
            f"{r.stderr[-300:]}")
        return None
    datos = k.read_bytes() if k.exists() else b""
    # tipo 9 = marca de tiempo
    tramas = (b[1:].replace(b"\xdb\xdc",
          b"\xc0").replace(b"\xdb\xdd",
          b"\xdb") for b in datos.split(b"\xc0")
        if len(b) > 1 and b[0] == 0)
    return {t for t in tramas if len(t) == 256}
```

El segundo testigo. Esta función **sí** comprueba el código de salida, pone un **límite de tiempo** de 900 s y borra el archivo anterior para no leer resultados viejos. Compáralo con `digital.py`.

Devuelve `None` si no pudo ejecutarse y un **conjunto vacío** si corrió y no halló nada. La diferencia que faltaba en el capítulo 9, aquí está.

## Escena 5: De bytes a significado

**Código real** · `radiopases/funcube.py`

```python
CAMPOS = [("Batería", "eps.batteryvoltage", 1000, "V", 3),
    ("Temperatura de batería", "eps.batterytemp", 1, "°C",
      0), ("Corriente total de paneles",
      "eps.photocurrent", 1, "mA", 0),
    ("Corriente del sistema", "eps.systemcurrent", 1,
      "mA", 0), ("Línea de 5 V", "bob.5voltage", 1000,
      "V", 3), ("Línea de 3,3 V", "bob.3v3voltage", 1000,
      "V", 3), ("Panel X+", "bob.paneltempX+", 1, "°C",
      1), ("Panel X-", "bob.paneltempX-", 1, "°C", 1),
    ("Panel Y+", "bob.paneltempY+", 1, "°C", 1),
    ("Panel Y-", "bob.paneltempY-", 1, "°C", 1),
    ("Temperatura del radio", "rf.temp", 1, "°C", 1),
    ("Potencia directa del transmisor", "pa.fwdpwr", 1,
      "mW", 0), ("Potencia reflejada", "pa.revpwr", 1,
      "mW", 0), ("Corriente de la placa amplificadora",
      "pa.boardcurr", 1, "mA", 0),
    ("Reinicios acumulados", "eps.rebootcount", 1, "", 0),
    ("Errores de software", "eps.softwareerrors", 1, "",
      0)]
EN = ["Battery voltage", "Battery temperature",
    "Total solar panel current", "System current",
    "5 V rail", "3.3 V rail", "Panel X+", "Panel X-",
    "Panel Y+", "Panel Y-", "RF board temperature",
    "TX forward power", "TX reverse power",
    "PA board current", "Reboot count", "Software errors"]
```

**Código real** · `radiopases/funcube.py`

```python
def _tipo(n):
    return f"WO{n + 1}" if n < 12 else {12: "HR1",
        16: "HR2", 20: "HR3"}.get(n,
        "FM%d" % (n - 12 - sum(n > h for h in (12, 16,
              20)) + 1))


def telemetria(tramas):
    from satellites.telemetry.funcube import Frame
    filas = []
    for t in tramas:
        # solo el modelo de vuelo FUNcube-1
        if t[0] >> 6 != 2:
            continue
        p = Frame.parse(t); rt = {}
        for grupo, c in p.realtime.items():
            if hasattr(c, "items"):
                for k, v in c.items():
                    if not k.startswith(
                        "_") and isinstance(v,
                        (int, float)):
                        rt[f"{grupo}.{k}"] = v
        filas.append({"tipo": _tipo(t[0] & 63),
              "n": t[0] & 63, "rt": rt,
              "seq": int(p.realtime.sw.seqnumber),
              "eclipse": bool(p.realtime.sw.eclipse),
              "modo_seguro": bool(p.realtime.sw.safemode),
              "bytes": t})
    return filas


def mensajes(filas):
    out = []
    for f in filas:
        if f["tipo"].startswith("FM"):
            s = f["bytes"][56:].split(b"\0")[0]
            if len(s) >= 8 and all(32 <= c < 127
                for c in s):
                out.append({"trama": f["tipo"],
                      "texto": s.decode("ascii")})
    return out


def resumen_campos(filas):
    out = []
    for (nombre, clave, div, unidad,
        dec), en in zip(CAMPOS, EN):
        v = [f["rt"][clave] / div for f in filas
            if clave in f["rt"]]
        if v:
            a, b = (f"{min(v):.{dec}f}",
                f"{max(v):.{dec}f}")
            out.append({"nombre": nombre, "en": en,
                  "valor": a if a == b else f"{a} a {b}",
                  "valor_en": a if a == b
                  else f"{a} to {b}", "unidad": unidad})
    return out
```

El primer byte identifica al satélite en sus dos bits altos, con `>> 6`, y el tipo de trama en los seis bajos, con `& 63`. Son **operaciones de bits**: desplazar y enmascarar.

El significado de cada byte no lo inventa RadioPases: usa las definiciones de telemetría que trae gr_satellites. La tabla `CAMPOS` elige cuáles mostrar, con divisor, unidad y decimales: otra vez, datos en lugar de código.

`resumen_campos` da el **rango** de cada magnitud entre todas las tramas, en español y en inglés.

## Escena 6: La memoria del satélite

Las tramas traen también una **historia** de la órbita: un registro por minuto, repartido en trozos.

**Código real** · `radiopases/funcube.py`

```python
def historia(filas, tle, utc_rx, carpeta, log=print):
    """Une trozos Whole Orbit consecutivos de un mismo
    ciclo y compara la sombra medida con la
    calculada."""
    from satellites.telemetry.funcube import WholeOrbitFC1
    wo = {}
    for f in filas:
        if f["n"] < 12:
            wo.setdefault(f["seq"],
                {})[f["n"]] = f["bytes"][56:256]
    mejor = []
    for seq, trozos in wo.items():
        ks = sorted(trozos); corrida = []
        for k in ks:
            corrida = corrida + [
                k] if corrida and k == corrida[
                -1] + 1 else [k]
            if len(corrida) > len(mejor):
                mejor = [(k2) for k2 in corrida]; sq = seq
    if len(mejor) < 2:
        return None
    datos = b"".join(wo[sq][k] for k in mejor)
    base = 200 * mejor[0]
    r0 = -(-base // 23); r1 = (base + len(datos)) // 23
    R = [WholeOrbitFC1.parse(datos[23 * r - base:23 * r
            - base + 23]) for r in range(r0, r1)]
    col = {k: [float(x[k]) for x in R]
        for k in ("tempblackpanel", "tempsilverpanel",
          "batteryvoltage", "photocurrent")}
    h = {"registros": len(R),
        "trozos": [k + 1 for k in mejor],
        "primer_registro": r0,
        "rangos": {k: [min(v), max(v)] for k,
          v in col.items()}}
    sombra = np.array([c < 20
          for c in col["photocurrent"]])
    h["minutos_sombra"] = int(sombra.sum())
    try:
        import ephem
        s = ephem.readtle(*tle); res = []
        ultimo = r0 + len(R) - 1
        # si son los mas recientes, el registro 103 es de
        # ahora
        centro = -(103 - ultimo)
        for d in range(centro - 6, centro + 7):
            pred = []
            for i in range(len(R)):
                s.compute(utc_rx + dt.timedelta(minutes=d
                      - (len(R) - 1 - i)))
                pred.append(bool(s.eclipsed))
            res.append((
                  int((np.array(pred) == sombra).sum()),
                  -abs(d - centro), d))
        n, _, d = max(res)
        h.update({"coinciden": n,
              "ultimo_registro_utc": (utc_rx
                + dt.timedelta(minutes=d)).isoformat(
                timespec="seconds"),
              "con_sombra": bool(sombra.any()
                and not sombra.all())})
    except Exception as e:
        log(f"AO-73: no se comparó la sombra ({e})")
    ruta = carpeta / "AO73_historia_orbita.csv"
    with open(ruta, "w", newline="",
        encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        nombres = [k for k in R[0].keys()
            if not k.startswith("_")]
        w.writerow(["registro"] + nombres)
        for i, x in enumerate(R):
            w.writerow([r0 + i] + [list(x[k])
                  if k == "photovoltage"
                  else round(float(x[k]),
                    2) for k in nombres])
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(3, 1, figsize=(9, 7.5),
        sharex=True)
    m = np.arange(len(R))
    ax[0].plot(m, col["tempblackpanel"],
        label="panel negro")
    ax[0].plot(m, col["tempsilverpanel"],
        label="panel plateado")
    ax[0].set_ylabel("°C")
    ax[0].legend()
    ax[1].plot(m, np.array(col["batteryvoltage"]) / 1000,
        color="tab:green")
    ax[1].set_ylabel("batería (V)")
    ax[2].plot(m, col["photocurrent"], color="tab:orange")
    ax[2].set_ylabel("paneles (mA)")
    ax[2].set_xlabel("minutos de historia")
    for q in ax:
        q.fill_between(m, 0, 1, where=sombra,
            transform=q.get_xaxis_transform(), alpha=.15,
            color="k")
        q.grid(alpha=.3)
    plt.tight_layout()
    fig.savefig(carpeta / "AO73_historia_orbita.png",
        dpi=90)
    plt.close(fig)
    h["csv"] = ruta
    h["figura"] = carpeta / "AO73_historia_orbita.png"
    return h
```

### Reconstruir un rompecabezas

1. Agrupa los trozos por número de secuencia.
2. Busca la **racha más larga** de trozos consecutivos.
3. Los une. Cada registro mide 23 bytes y cada trozo 200: un registro puede quedar partido entre dos.
4. Calcula el primer registro **completo**.

La expresión `-(-base // 23)` es la **división redondeando hacia arriba**. `//` redondea hacia abajo; negando dos veces se invierte el sentido.

**Experimento** · redondear hacia arriba con enteros

```python
for base in (0, 200, 400, 460):
    r0 = -(-base // 23)
    print(f"base {base:3}: registro {r0:2} "
          f"empieza en el byte {23 * r0}")
```

Salida:

```text
base   0: registro  0 empieza en el byte 0
base 200: registro  9 empieza en el byte 207
base 400: registro 18 empieza en el byte 414
base 460: registro 20 empieza en el byte 460
```

### La sombra como testigo

Cuando la corriente de los paneles baja de 20 mA, el programa considera que el satélite está en **sombra**. Aparte, con el TLE, calcula cuándo debía estar eclipsado. Desplaza la comparación minuto a minuto, entre −6 y +6, y se queda con el desfase que más coincide, informando **cuántos** registros coinciden.

—Es una coherencia entre dos fuentes independientes —dijo NILO.

—¿Totalmente?

—La telemetría y la órbita sí lo son. Pero al elegir el mejor de trece desfases, ajusto un parámetro. El acuerdo apoya la hora; no es una prueba por sí solo. Y el punto de partida supone que, si son los datos más recientes, el último registro es de ahora.

**Código real** · `radiopases/funcube.py`

```python
def analizar(ruta_iq, utc0, tle, carpeta, log=print,
    progreso=lambda p: None):
    from .kostka_pase import leer_iq
    out = {"n_tramas": 0, "avisos": [], "tramas": [],
        "mensajes": [], "campos": []}
    iq = leer_iq(ruta_iq) if ruta_iq else None
    if not iq or iq[0] != 48000:
        out["avisos"].append("AO-73 necesita el IQ "
            "(baseband) a 48000 muestras/s de la "
            "captura SDR: carga también el ZIP de "
            "baseband.")
        return out
    try:
        import gnuradio, satellites  # noqa: F401
    except Exception:
        out["avisos"].append("No encontré GNU Radio / "
            "gr-satellites en este Python. Abre la app "
            "con INICIAR.bat (radioconda).")
        return out
    carpeta.mkdir(exist_ok=True)
    z = iq[1].astype(np.complex128)
    z /= np.sqrt(np.mean(np.abs(z) ** 2)) + 1e-12
    progreso(0.02)
    m = medir(z, log)
    if not m:
        out["avisos"].append("No se encontró una señal "
            "BPSK de 1200 baudios en esta grabación.")
        return out
    out["medida"] = {"portadora_hz": round(m["a"] + m["b"]
          * m["tc"]), "deriva_hz_s": round(m["b"], 2),
        "reloj_baudios": round(m["r0"], 2)}
    progreso(0.1)
    gs = decodificar_grsat(ruta_iq,
        m["a"] + m["b"] * m["tc"], carpeta, log)
    if gs is None:
        out["avisos"].append("gr_satellites no se "
            "ejecutó: no hay confirmación con un "
            "segundo programa.")
    else:
        log(f"AO-73: gr_satellites sacó {len(gs)} "
            f"trama(s)")
    progreso(0.2)
    U = decodificar_propio(z, m, log,
        lambda p: progreso(0.2 + 0.78 * p))
    for t in (gs or set()):
        U.setdefault(t, {"rs": -1, "variantes": 0})
    filas = telemetria(sorted(U,
          key=lambda t: (U[t].get("rs", 0), t)))
    filas.sort(key=lambda f: (f["seq"], f["n"]))
    out["n_tramas"] = len(filas)
    out["n_grsat"] = None if gs is None else sum(
        f["bytes"] in gs for f in filas)
    out["mensajes"] = mensajes(filas)
    out["campos"] = resumen_campos(filas)
    out["eclipse"] = any(f["eclipse"] for f in filas)
    out["modo_seguro"] = any(f["modo_seguro"]
        for f in filas)
    out["tramas"] = [{"tipo": f["tipo"],
          "secuencia": f["seq"],
          "grsat": bool(gs and f["bytes"] in gs),
          "hex": f["bytes"].hex()} for f in filas]
    if filas:
        ruta = carpeta / "AO73_tramas.csv"
        with open(ruta, "w", newline="",
            encoding="utf-8-sig") as fh:
            claves = sorted(filas[0]["rt"])
            w = csv.writer(fh)
            w.writerow(["tipo", "secuencia",
                  "tambien_gr_satellites"] + claves
                + ["trama_hex"])
            for f in filas:
                w.writerow([f["tipo"], f["seq"],
                      "si" if gs and f["bytes"] in gs
                      else "no"] + [round(f["rt"].get(k,
                          0), 2) for k in claves]
                    + [f["bytes"].hex()])
        kss = carpeta / "AO73_tramas.kss"
        kss.write_bytes(b"".join(b"\xc0\x00"
              + f["bytes"].replace(b"\xdb",
                b"\xdb\xdd").replace(b"\xc0",
                b"\xdb\xdc") + b"\xc0" for f in filas))
        out["archivos"] = {"csv": ruta, "kiss": kss}
        try:
            h = historia(filas, tle,
                utc0 + dt.timedelta(seconds=m["tc"]),
                carpeta, log)
            if h:
                out["archivos"]["historia_csv"] = h.pop(
                    "csv")
                out["archivos"]["historia_png"] = h.pop(
                    "figura")
                out["historia"] = h
        except Exception as e:
            log(f"AO-73: historia de órbita: error {e}")
    progreso(1.0)
    return out
```

La función principal es un buen ejemplo de **guardas**: si falta el IQ, si no está GNU Radio o si no se encuentra la señal, devuelve el mismo diccionario con un **aviso** que explica qué pasó. Después mide, consulta a los dos testigos, une sus tramas y escribe CSV, KISS y la historia.

`U.setdefault(t, ...)` añade las tramas que solo halló gr_satellites. En el resultado, cada trama indica si **también** la sacó él. `n_grsat` vale `None` si no se ejecutó, distinto de cero.

## Bitácora del capítulo

- Un cuadrado puede borrar los datos y revelar la portadora.
- Filtra antes de reducir la frecuencia de muestreo.
- Los mínimos cuadrados obedecen a los puntos lejanos.
- RANSAC busca consenso y después ajusta.
- El reloj se mide, no se supone.
- La redundancia permite corregir, y negarse a corregir.
- «No se ejecutó» y «no halló nada» merecen valores distintos.
- Dos caminos que comparten una etapa son independientes solo antes de ella.

### Ejercicios del aprendiz

1. ¿Cuántas rectas distintas pueden formarse con 40 puntos?
2. Si el 70 % de los puntos son buenos, ¿qué probabilidad hay de que dos elegidos al azar lo sean?

Primera: 780. Segunda: aproximadamente 0,7 al cuadrado, 0,49. Con 600 intentos, es casi imposible no acertar muchas veces.

## Epílogo del capítulo

—Este satélite me dio un corrector de errores generoso —dijo NILO.

—El siguiente no. Solo un control de 16 bits y ráfagas cortas. Pero trae algo extraordinario en el equipaje: dice **dónde está**. Por primera vez, el cielo podrá declarar a tu favor o en tu contra.

---

[← Anterior](11-capitulo-11-leer-bajo-el-umbral.md) · [Índice](README.md) · [Siguiente →](13-capitulo-13-el-testigo-del-cielo.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
