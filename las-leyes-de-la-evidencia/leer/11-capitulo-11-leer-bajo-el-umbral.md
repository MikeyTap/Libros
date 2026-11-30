[← Anterior](10-capitulo-10-la-baliza-que-hablaba-en-bits.md) · [Índice](README.md) · [Siguiente →](12-capitulo-12-la-portadora-invisible.md)

# Capítulo 11: Leer bajo el umbral

## Escena 1: La tentación

La grabación contenía ráfagas que se oían como un suspiro áspero. El decodificador del capítulo 10 devolvía cero tramas. Bajo cierto nivel de señal, decidir bit por bit se equivoca alguna vez en cada trama, y una sola vez basta.

—Puedo usar lo que ya sé —propuso NILO—. El remitente, el destinatario, el formato. Hay mensajes mucho más probables que otros.

—Puedes. Es la parte más poderosa y más peligrosa de este libro. Cuanto más sabes de la respuesta, más fácil es **fabricarla**.

El módulo empieza con una advertencia.

**Código real** · `radiopases/kostka_debil.py`

```python
"""KOSTKA con señal debil: lectura de balizas 9600 Bd
AX.25 G3RUH que el decodificador normal no puede
sacar.

Pasos: 1) quitar interferencias fijas en tierra (usa
el Doppler del TLE), 2) buscar rafagas GMSK 9600, 3)
buscar de forma coherente la cabecera conocida CQ <-
OK0KST, 4) decodificar por secuencias (haz) usando
el scrambler G3RUH como codigo, la preferencia por
texto CSV y seguimiento de fase.

IMPORTANTE: el FCS se calcula dentro de la busqueda,
asi que NO sirve como comprobacion. Estas lecturas
nunca se presentan como tramas con CRC correcto. El
respaldo es: formato de baliza, acuerdo entre
configuraciones, indicativo falso como control y, si
hay dos balizas U, que sus contadores avancen igual
que el tiempo de la grabacion."""
```

La suma de comprobación, FCS, se **calcula dentro de la búsqueda**. Ya no puede servir como juez, porque forma parte del acusado.

### Los ajustes a la vista

**Código real** · `radiopases/kostka_debil.py`

```python
import re
from collections import Counter
import numpy as np
from scipy import fft as sfft
from scipy.ndimage import median_filter
from scipy.signal import (firwin, fftconvolve,
    resample_poly, stft, istft)
from scipy.special import erf
from . import kostka as K

FS = 48000; BAUD = 9600; UP = 4; SPS = FS * UP // BAUD
PER = 2 ** 17 - 1; NFFT = 1 << 17
MAX_CANDIDATAS = 14
# puntaje del detector GMSK (el ruido real llego a ~78:
# aqui solo se preselecciona)
UMBRAL_RAFAGA = 75
# en ruido la cabecera da 16-21
UMBRAL_CABECERA = 35
# el indicativo verdadero debe ganar al falso por este
# factor
MARGEN_FALSO = 1.15
INDICATIVO_FALSO = "OK9ZZZ"
# zona de busqueda de la cabecera alrededor del centro de
# rafaga detectado (s)
VENTANA = (0.09, 0.075)
PREFIJOS = re.compile(
    r"^(U,\d{3,},\d{3,},\d|(OBC|EPS|SOL),-?\d+,-?\d+)")
# (ganancia de fase, ganancia de frecuencia, ajuste de
# frecuencia Hz, filtro)
CONFIGS = [(0.015, 0.0001, 0.0, 0),
    (0.03, 0.0004, 0.0, 0), (0.0, 0.0, 0.0, 0),
    (0.03, 0.0004, 1.5, 1), (0.015, 0.0001, -1.5, 1)]

ALFA = "0123456789,ABCDEFGHIJKLMNOPQRSTUVWXYZ- .\r\n"
_PRIOR = np.log(np.r_[np.full(10, 0.070), [0.22],
      np.full(29, 0.08 / 29), 0.0015,
      0.0015]).astype(np.float32)
_CODES = np.array([ord(c) for c in ALFA], np.int64)
_cache = {}
```

Cada constante tiene nombre y, varias, un comentario con la medida que la justifica. `_PRIOR` guarda, como logaritmos, qué tan probable se supone cada carácter: los dígitos y la coma mucho más que las letras, porque la telemetría es una lista de números.

**Experimento** · con el FCS calculado, todo cuadra

```python
from radiopases.kostka import crc16_x25

for texto in (b"U,111111,222222,3",
              b"U,999999,000000,7",
              b"ESTO ES MENTIRA"):
    c = crc16_x25(texto)
    trama = texto + bytes([c & 255, c >> 8])
    ok = (crc16_x25(trama[:-2]) ==
          trama[-2] | trama[-1] << 8)
    print(texto.decode(), "| CRC correcto:", ok)
```

Salida:

```text
U,111111,222222,3 | CRC correcto: True
U,999999,000000,7 | CRC correcto: True
ESTO ES MENTIRA | CRC correcto: True
```

Tres textos inventados, tres comprobaciones perfectas. Un CRC solo prueba algo cuando **viaja desde el emisor** y tú no lo has elegido.

## Escena 2: El plan en cuatro actos

1. Quitar interferencias fijas en tierra.
2. Encontrar las ráfagas.
3. Localizar dentro de cada una la cabecera conocida.
4. Decodificar el resto como una **secuencia**.

### Los bloques de construcción

**Código real** · `radiopases/kostka_debil.py`

```python
def _pulso():
    """pulso principal de Laurent para GMSK h=0.5,
    BT=0.5"""
    L = 3; t = np.arange(0, L * SPS + 1) / SPS
    sig = np.sqrt(np.log(2)) / (2 * np.pi * 0.5)
    g = 0.5 * (erf((t - L / 2 + 0.5) / (np.sqrt(2) * sig))
        - erf((t - L / 2 - 0.5) / (np.sqrt(2) * sig)))
    q = np.cumsum(g) / SPS; q = 0.5 * q / q[-1]
    s = np.sin(np.r_[np.pi * q[:-1],
          np.pi / 2 - np.pi * q])
    n = (L + 1) * SPS; c = np.ones(n)
    for i in range(L):
        c *= s[i * SPS:i * SPS + n]
    return c / np.sqrt((c ** 2).sum())


def _secuencia():
    """secuencia m del scrambler x^17+x^12+1 (+-1) y su
    FFT"""
    if "M" not in _cache:
        m = np.zeros(PER, np.uint8); m[0] = 1
        for n in range(17, PER):
            m[n] = m[n - 12] ^ m[n - 17]
        M = 1.0 - 2.0 * m
        _cache["M"] = (M,
            sfft.fft(np.r_[M,
                M[:1]].astype(np.complex64)), _pulso())
    return _cache["M"]
```

La modulación se llama **GMSK**: los bits cambian suavemente la frecuencia. `_pulso` calcula la forma que mejor representa un símbolo, el pulso principal de la **descomposición de Laurent**, que permite tratar una GMSK casi como una suma de pulsos lineales. Correlacionar con la forma esperada es un **filtro adaptado**: el que saca el mayor partido frente al ruido blanco.

`_secuencia` genera la salida **libre** del aleatorizador: sin datos, sigue produciendo una secuencia que se repite cada 2 elevado a 17, menos 1: **131 071** bits. Se llama **secuencia de longitud máxima**, o secuencia m. Se calcula una vez y se guarda en caché.

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- AX.25
def _dir(call, byte_final):
    return bytes(ord(c) << 1
        for c in call.ljust(6)) + bytes([byte_final])


def bytes_cabecera(src="OK0KST", dst="CQ"):
    return _dir(dst, 0x60) + _dir(src, 0x61) + b"\x03\xf0"


def _bits(datos, banderas):
    out = []; unos = 0
    for b in datos:
        for i in range(8):
            v = (b >> i) & 1
            out.append(v)
            unos = unos + 1 if v else 0
            if unos == 5:
                out.append(0); unos = 0
    return [0, 1, 1, 1, 1, 1, 1, 0] * banderas + out


def _canal(bits):
    """bits -> NRZI -> scrambler desde estado cero ->
    producto acumulado MSK (+-1)"""
    lv = 1; s = []
    for n, b in enumerate(bits):
        if not b:
            lv ^= 1
        s.append(lv ^ (s[n - 12] if n >= 12
              else 0) ^ (s[n - 17] if n >= 17 else 0))
    return np.cumprod(2.0 * np.array(s) - 1.0)
```

Estas cuatro son el **emisor** del capítulo 10 convertido en herramienta: construyen exactamente cómo se vería una cabecera conocida al salir del satélite. `np.cumprod` acumula los signos, porque en esta modulación cada bit **gira** la fase respecto a la anterior.

## Escena 3: Limpiar el entorno

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- 1) limpieza de interferencia fija en tierra
def limpiar(z, fd, umbral=2.0):
    """z con Doppler ya corregido; fd = correccion
    aplicada (Hz) por muestra. Se deshace, se
    atenuan lineas persistentes y se rehace."""
    e = np.exp(1j * 2 * np.pi * np.cumsum(fd)
        / FS).astype(np.complex64)
    N = 8192
    _, _, Z = stft(z * e, FS, nperseg=N,
        noverlap=N * 3 // 4, return_onesided=False)
    P = (np.abs(Z) ** 2).astype(np.float32)
    paso = max(1, int(12 * FS / (N // 4)) // 2)
    G = np.ones_like(P)
    for a in range(0, P.shape[1], paso):
        med = np.median(P[:,
              max(0, a - paso // 2):a + paso + paso // 2],
            1)
        fondo = median_filter(med, size=121, mode="wrap")
        mal = 10 * np.log10(med / (fondo + 1e-20)
            + 1e-9) > umbral
        mal = mal | np.roll(mal, 1) | np.roll(mal, -1)
        G[mal, a:a + paso] = (fondo[mal]
            / (med[mal] + 1e-20))[:, None] * 0.25
    _, y = istft(Z * np.sqrt(np.clip(G, 0, 1)), FS,
        nperseg=N, noverlap=N * 3 // 4,
        input_onesided=False)
    return (y[:len(z)].astype(np.complex64)
        * np.conj(e)).astype(np.complex64)
```

### La idea: dos sistemas que se mueven distinto

La señal grabada se corrige por Doppler para dejar quieto al satélite. Una interferencia de tierra, que no se movía, queda entonces **moviéndose**.

La función **deshace** la corrección. Ahora el satélite se mueve y la interferencia está quieta. Las líneas persistentes en ventanas de unos 12 s se atenúan. Después se **rehace** la corrección.

Un cambio de marco de referencia convierte un problema difícil en uno fácil.

## Escena 4: Encontrar ráfagas

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- 2) detector de rafagas GMSK 9600
def detectar_rafagas(z, ventana=0.16, salto=0.02):
    """GMSK h=0.5: z^2 tiene dos lineas separadas 9600
    Hz. Devuelve [(t, puntaje, desfase_hz)] de mayor
    a menor."""
    zc = fftconvolve(z, firwin(255, 8500, fs=FS), "same")
    a = np.abs(zc)
    m = zc / (a + 1e-9) * np.minimum(a, 3 * np.median(a))
    s = (m * m).astype(np.complex64)
    n = int(ventana * FS)
    h = int(salto * FS)
    nf = 32768
    win = np.hanning(n).astype(np.float32)
    df = FS / nf
    off = int(round(4800 / df))
    rng = int(4000 / df)
    ks = np.arange(-rng, rng + 1)
    idx = np.arange(0, len(s) - n, h)
    tt, sc, fo = [], [], []
    for c0 in range(0, len(idx), 256):
        blk = idx[c0:c0 + 256]
        S = np.abs(sfft.fft(np.stack([s[i:i + n] * win
                  for i in blk]), nf, axis=1,
              workers=-1)) ** 2
        S /= np.median(S, 1, keepdims=True)
        v = np.sqrt(S[:, (ks - off) % nf] * S[:,
              (ks + off) % nf])
        j = v.argmax(1)
        tt += list(blk / FS + ventana / 2)
        sc += list(v[np.arange(len(blk)), j])
        fo += list(ks[j] * df / 2)
    out = []
    for i in np.argsort(-np.array(sc)):
        if sc[i] < UMBRAL_RAFAGA or len(
            out) >= MAX_CANDIDATAS:
            break
        if all(abs(tt[i] - r[0]) > 1.0 for r in out):
            out.append((float(tt[i]), float(sc[i]),
                  float(fo[i])))
    return out
```

### La matemática del cuadrado

En esta modulación, con índice 0,5, elevar la señal al **cuadrado** hace aparecer dos líneas espectrales separadas justo 9600 Hz. El ruido no produce esa pareja.

La función busca, para cada desplazamiento posible, la **media geométrica** de las dos líneas:

```text
 v = raiz( S[d - 4800] * S[d + 4800] )
```

Solo es grande si están **las dos**. El desplazamiento ganador, dividido entre 2 por el efecto del cuadrado, estima el error de frecuencia.

Antes se **recorta** la amplitud a 3 veces la mediana, para que un chasquido no domine.

El comentario del umbral es de una franqueza ejemplar: 75, cuando el ruido real llegó a cerca de 78. **No separa.** Solo preselecciona hasta 14 candidatas para pruebas más caras.

## Escena 5: La llave de 131 071 posiciones

—Conoces la cabecera —dijo Vantor—. ¿Puedes buscarla tal cual?

—No. El aleatorizador la mezcla según su estado anterior, que ignoro. Hay 131 071 estados.

—¿Los pruebas uno por uno, en cada posición?

—Sería lentísimo.

### La propiedad que lo salva

El aleatorizador es **lineal**. Su salida es la suma de dos partes: lo que produce la cabecera partiendo de cero, y lo que produciría el estado desconocido **sin datos**. La segunda es la secuencia m, desplazada una cantidad `k` desconocida.

En la señal modulada, esa suma se convierte en un **producto** por una versión desplazada de la secuencia m:

```text
 recibido[n] = plantilla[n] * M[(n + k) % P] + ruido
```

Hallar `k` es entonces buscar un desplazamiento dentro de una secuencia periódica. Eso es una **correlación circular**, y la FFT la calcula para **todos** los desplazamientos a la vez.

```text
 coste directo  ~  P * L
 con la FFT     ~  P * log2(P)
```

**Experimento** · hallar el estado oculto con la FFT

```python
import numpy as np
from radiopases import kostka_debil as d

M, FM, _ = d._secuencia()
P = d.PER
print("periodo:", P,
      "| suma de la secuencia:", int(M.sum()))

plant = d._canal(
    d._bits(d.bytes_cabecera("N0CALL"), 24))
L = len(plant)
k_real = 98765
rng = np.random.default_rng(1)
y = plant * M[(np.arange(L) + k_real) % P]
y = y + rng.standard_normal(L) * 2.0

malos = np.mean(np.sign(y) !=
    plant * M[(np.arange(L) + k_real) % P])
print(f"largo {L} | signos erroneos: "
      f"{malos:.0%}")

W = np.zeros(1 << 17)
W[:L] = y * plant
corr = np.fft.ifft(
    np.conj(np.fft.fft(W)) * FM)[:P]
v = np.abs(corr) ** 2 / np.sum(y ** 2)
orden = np.sort(v)
print("k hallado:", int(v.argmax()),
      "| real:", k_real)
print("pico:", round(float(orden[-1])),
      "| segundo:", round(float(orden[-2])))
```

Salida:

```text
periodo: 131071 | suma de la secuencia: -1
largo 320 | signos erroneos: 28%
k hallado: 98765 | real: 98765
pico: 83 | segundo: 31
```

Con más de uno de cada cuatro signos equivocados, la correlación señala el estado correcto entre 131 071.

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- 3) cabecera coherente
def _simbolos(z, t0, t1, fo, fase):
    _, _, c0 = _secuencia()
    a = max(0, int(t0 * FS))
    b = min(len(z), int(t1 * FS))
    s = z[a:b] * np.exp(-2j * np.pi * fo * np.arange(a,
          b) / FS)
    y = fftconvolve(resample_poly(s, UP, 1), c0[::-1],
        "full")[len(c0) - 1:]
    return y[fase::SPS]


def buscar_cabecera(z, t0, t1, fo, plantilla,
    fases=range(0, 20, 5), pols=(1, -1), bloque=32):
    """Maximo de |correlacion|^2 normalizada sobre
    posicion, fase de reloj, polaridad y los 131071
    estados del scrambler."""
    M, FM, _ = _secuencia()
    Ap = _canal(plantilla).astype(np.float32)
    L = len(Ap)
    mejor = None
    for fase in fases:
        y = _simbolos(z, t0, t1, fo, fase)
        npos = len(y) - L
        if npos <= 0:
            continue
        pw = np.convolve(np.abs(y) ** 2, np.ones(L),
            "valid")[:npos] + 1e-20
        for pol in pols:
            r = (y * (-1j
                  * pol) ** (
                  np.arange(len(y)) % 4)).astype(
                np.complex64)
            for c in range(0, npos, bloque):
                pos = np.arange(c, min(c + bloque, npos))
                W = np.stack([r[p:p + L] * Ap
                      for p in pos])
                FW = sfft.fft(np.conj(W), NFFT, axis=1,
                    workers=-1)
                corr = sfft.ifft(np.conj(FW)
                    * FM[None, :], axis=1, workers=-1,
                    overwrite_x=True)[:, :PER]
                v = np.abs(corr) ** 2 / pw[pos][:, None]
                i = np.unravel_index(v.argmax(), v.shape)
                if mejor is None or v[i] > mejor[
                    "puntaje"]:
                    mejor = {"puntaje": float(v[i]),
                        "p": int(pos[i[0]]),
                        "k": int(i[1]), "fase": fase,
                        "pol": pol, "fo": fo, "t0": t0}
    return mejor
```

La función real repite esta búsqueda sobre varias posiciones de inicio, cuatro fases de reloj y las dos polaridades. Trabaja en bloques de 32 posiciones para aprovechar el cálculo vectorizado y varios núcleos, con `workers=-1`.

El factor `(-1j * pol) ** (n % 4)` **desgira** la fase que la modulación avanza un cuarto de vuelta por bit.

Cuantas más combinaciones se prueban, **más alto** llega el máximo por azar. El comentario recuerda que en ruido la cabecera puntúa entre 16 y 21; el umbral es 35.

**Código real** · `radiopases/kostka_debil.py`

```python
def _preparar(z, e, plantilla, ddf=0.0):
    """Ajusta fase y frecuencia con la cabecera y
    devuelve la señal normalizada y el estado
    inicial del decodificador."""
    M, _, _ = _secuencia()
    L = len(plantilla); p = e["p"]
    y = _simbolos(z, e["t0"],
        e["t0"] + (p + L) / BAUD + 0.20, e["fo"],
        e["fase"])
    r = y * (-1j * e["pol"]) ** (np.arange(len(y)) % 4)
    a = _canal(plantilla) * M[(np.arange(L)
          + e["k"]) % PER]
    n = np.arange(L)
    seg = r[p:p + L]
    fr = np.arange(-25, 25.01, 0.25)
    df = fr[int(np.argmax(
            [abs(np.sum(seg * a * np.exp(-2j * np.pi * f
                * n / BAUD))) for f in fr]))] + ddf
    c = np.sum(seg * a * np.exp(-2j * np.pi * df * n
          / BAUD))
    A = abs(c) / L
    rr = r * np.exp(-1j * (np.angle(c) + 2 * np.pi * df
          * (np.arange(len(r)) - p) / BAUD))
    ruido = max(np.mean(np.abs(rr[p:p + L] - A * a) ** 2),
        1e-20)
    s = np.r_[0, ((a[1:] * a[:-1]) > 0).astype(np.int64)]
    nr = s[17:] ^ s[5:-12] ^ s[:-17]
    hist = 0
    for i in range(17):
        hist |= int(s[L - 1 - i]) << i
    unos = 0
    for b in plantilla[::-1]:
        if not b:
            break
        unos += 1
    return {"y": (rr / A).astype(np.complex64),
        "s2": float(ruido / A ** 2), "ini": p + L,
        "hist": hist, "lv": int(nr[-1]),
        "a": float(a[-1]), "unos": unos,
        "esn0_db": float(10 * np.log10(A ** 2 / ruido))}
```

Con la cabecera hallada, ya hay una **referencia conocida**. Se mide la frecuencia residual probando de −25 a 25 Hz, la fase, la amplitud y el nivel de ruido. Además se reconstruye el **estado** interno con que el decodificador debe continuar: el registro del aleatorizador, el nivel, y cuántos unos seguidos quedaron al final.

## Escena 6: El haz

—Ahora el contenido. ¿Cuántos mensajes de 40 caracteres hay?

—Con 42 caracteres posibles, 42 elevado a 40.

—No terminarías nunca. ¿Y si decides carácter por carácter, quedándote siempre con el mejor?

NILO recordó el destello que engañaba a la elección voraz.

—Un error temprano sería irreversible. Guardaré los **mejores miles**.

### La búsqueda en haz

1. Cada **camino** es un texto parcial con su estado.
2. Se extiende cada camino con los 42 caracteres posibles.
3. Se puntúa cada extensión contra la señal.
4. Se conservan las 3500 mejores.
5. Se repite.

A diferencia de Viterbi, no garantiza hallar el óptimo: lo que se poda se pierde. A cambio, el coste queda acotado.

### La matemática de la puntuación

Para cada bit transmitido se calcula una evidencia `x`, positiva si la señal apoya lo que ese camino predice:

```text
 puntos += log( 2 / (1 + exp(-x)) )
```

Es el **logaritmo de la verosimilitud** comparada con lanzar una moneda. Los logaritmos convierten productos de probabilidades en sumas y evitan números que se desvanecen. A cada carácter se le suma además su probabilidad previa.

Esta es la **decisión blanda**: un bit dudoso casi no pesa; uno claro pesa mucho. Decidir cada bit antes de tiempo tiraría esa información.

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- 4) decodificador por secuencias
def _paso(S, y, s2, g1, g2, bits, mask):
    """avanza un bit de datos (con relleno HDLC) en los
    caminos marcados; cada camino sigue su propia
    fase"""
    hist, lv, a, unos, pos, met, ph, nu = S

    def uno(bv, m):
        nonlocal hist, lv, a, pos, met, ph, nu
        lv = np.where(m, lv ^ (1 - bv), lv)
        s = lv ^ ((hist >> 11) & 1) ^ ((hist >> 16) & 1)
        hist = np.where(m, ((hist << 1) | s) & 0x1FFFF,
            hist)
        a = np.where(m, a * (2 * s - 1),
            a).astype(np.float32)
        v = y[np.minimum(pos,
              len(y) - 1)] * (np.cos(ph) - 1j
            * np.sin(ph))
        x = (4 / s2) * v.real * a
        inc = np.where(pos < len(y),
            0.6931 - np.logaddexp(0, -x), -0.7)
        met = np.where(m, met + inc,
            met).astype(np.float32)
        if g1:
            err = np.clip(v.imag * a, -1.2,
                1.2) * np.tanh(np.abs(x) / 2)
            nu = np.where(m, nu + g2 * err,
                nu).astype(np.float32)
            ph = np.where(m, ph + g1 * err + nu,
                ph).astype(np.float32)
        pos = np.where(m, pos + 1, pos)

    uno(bits, mask)
    unos = np.where(mask, np.where(bits == 1, unos + 1,
          0), unos)
    relleno = mask & (unos == 5)
    if relleno.any():
        uno(np.zeros_like(lv), relleno)
        unos = np.where(relleno, 0, unos)
    return (hist, lv, a, unos, pos, met, ph, nu)
```

`_paso` avanza **un bit** en miles de caminos a la vez, con arreglos paralelos: historial, nivel, signo, unos seguidos, posición, puntos, fase y frecuencia. `np.where(máscara, nuevo, viejo)` actualiza solo los que corresponden: así los caminos que necesitan un bit de **relleno** avanzan un paso extra.

Cada camino lleva su **propio seguimiento de fase**: un lazo que corrige fase y frecuencia según su propia hipótesis. El camino correcto se sincroniza mejor.

**Código real** · `radiopases/kostka_debil.py`

```python
def decodificar_secuencia(pre, hdr, g1=0.015, g2=0.0001,
    ancho=3500, maxlen=130, final=1200):
    """Devuelve (metrica, texto) del mejor camino que
    termina en FCS+banderas."""
    y = pre["y"]; s2 = pre["s2"]
    i64 = lambda v: np.array([v], np.int64)
    f32 = lambda v: np.array([v], np.float32)
    S = (i64(pre["hist"]), i64(pre["lv"]), f32(pre["a"]),
        i64(pre["unos"]), i64(pre["ini"]), f32(0), f32(0),
        f32(0))
    texto = np.zeros((1, 0), np.int8)
    na = len(_CODES)
    mejor = (-np.inf, "")
    for n in range(maxlen):
        B = len(S[0])
        T = tuple(np.repeat(v, na) for v in S)
        ch = np.tile(_CODES, B)
        idx = np.tile(np.arange(na), B)
        todos = np.ones(B * na, bool)
        for i in range(8):
            T = _paso(T, y, s2, g1, g2, (ch >> i) & 1,
                todos)
        met = T[5] + _PRIOR[idx]; k = min(ancho, len(met))
        sel = np.argpartition(-met, k - 1)[:k]
        sel = sel[np.argsort(-met[sel])]
        S = tuple(v[sel] for v in T)
        S = S[:5] + (met[sel],) + S[6:]
        texto = np.concatenate([texto[sel // na],
              idx[sel][:, None].astype(np.int8)], 1)
        # intento de cierre: FCS calculado + banderas
        if n >= 1:
            m = min(final, len(sel))
            cad = ["".join(ALFA[j] for j in texto[q])
                for q in range(m)]
            fcs = np.array(
                [K.crc16_x25(hdr + c.encode("ascii"))
                  for c in cad], np.int64)
            F = tuple(v[:m].copy() for v in S)
            todo = np.ones(m, bool)
            for i in range(16):
                F = _paso(F, y, s2, g1, g2,
                    (fcs >> i) & 1, todo)
            hist, lv, a, _, pos, mt, ph, nu = F
            for _ in range(2):
                for b in (0, 1, 1, 1, 1, 1, 1, 0):
                    lv = lv ^ (1 - b)
                    s = lv ^ ((hist >> 11)
                        & 1) ^ ((hist >> 16) & 1)
                    hist = ((hist << 1) | s) & 0x1FFFF
                    a = a * (2 * s - 1)
                    v = y[np.minimum(pos,
                          len(y) - 1)] * (np.cos(ph) - 1j
                        * np.sin(ph))
                    x = (4 / s2) * v.real * a
                    mt = mt + np.where(pos < len(y),
                        0.6931 - np.logaddexp(0, -x),
                        -0.7)
                    pos = pos + 1
                    ph = ph + nu
            j = int(np.argmax(mt))
            if mt[j] - 4.0 > mejor[0]:
                mejor = (float(mt[j] - 4.0), cad[j])
        if n > 30 and S[5][0] < mejor[0] - 25:
            break
    return mejor
```

No se sabe dónde termina el mensaje. Tras cada carácter, el programa **intenta cerrar**: calcula el FCS del texto, lo añade junto con dos banderas y mide qué tal encaja con la señal. Un cierre que coincida con lo recibido suma puntos; los demás los pierden. Aquí está la razón de la advertencia: el FCS ayuda a **puntuar**, así que ya no verifica.

La búsqueda termina cuando el mejor camino abierto cae muy por debajo del mejor cierre.

## Escena 7: El juicio

—Tu decodificador **siempre** devuelve un texto —dijo Vantor—. Incluso con ruido. Ahora construye el tribunal que lo juzgue.

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- acuerdo y reglas de aceptacion
def acordar(textos, total=None):
    """Campo a campo: valor mayoritario mientras al
    menos 3 de 5 lecturas coincidan. La confianza
    nunca sube hacia el final. En balizas U: campos
    0-8 'firme' solo con 4 o mas votos; 9-10 como
    mucho 'probable'; despues 'dudoso'. Los otros
    tipos no se han probado con señal real: como
    mucho 'probable'."""
    total = total or len(textos)
    partes = [t.split(",") for t in textos]
    if not partes:
        return []
    tipo = Counter(p[0] for p in partes).most_common(1)[
        0][0]
    out = []; nivel = 0; vivos = partes
    for i in range(20):
        votos = Counter(p[i].strip("\r\n") for p in vivos
            if len(p) > i)
        if not votos:
            break
        valor, n = votos.most_common(1)[0]
        if n < max(2,
            int(np.ceil(0.6 * total))) or not valor:
            break
        # en la baliza U el resto son enteros
        if tipo == "U" and i not in (0,
            9) and not re.fullmatch(r"-?\d+", valor):
            break
        este = 0 if n >= int(np.ceil(0.8 * total)) else 1
        if tipo == "U":
            este = max(este,
                0 if i <= 8 else 1 if i <= 10 else 2)
        else:
            este = max(este, 1)
        nivel = max(nivel, este)
        out.append({"indice": i, "valor": valor,
              "votos": n, "de": total,
              "confianza": ("firme", "probable",
                "dudoso")[nivel]})
        vivos = [p for p in vivos if len(p) > i
            and p[i].strip("\r\n") == valor]
    return out


def coherencia_contadores(rafagas, tolerancia=2.0):
    """Entre balizas U, el contador total debe avanzar
    lo mismo que el tiempo de la grabacion. Devuelve
    lista de comparaciones."""
    us = [r for r in rafagas if r["tipo"] == "U"
        and len(r["campos"]) >= 3]
    out = []
    for a, b in zip(us, us[1:]):
        try:
            d = int(b["campos"][2]["valor"]) - int(
                a["campos"][2]["valor"])
        except ValueError:
            continue
        dt_ = b["t"] - a["t"]
        out.append({"entre": [round(a["t"], 1),
                round(b["t"], 1)], "contador_s": d,
              "grabacion_s": round(dt_, 2),
              "coincide": bool(
                abs(d - dt_) <= tolerancia)})
    return out
```

`acordar` avanza campo por campo entre las lecturas de **distintas configuraciones**. Solo sigue mientras al menos el 60 % coincidan. La confianza **nunca sube** hacia el final: en un decodificador secuencial, lo que viene después depende de lo anterior. En balizas de tipo U, los campos posteriores nunca llegan a «firme».

La coherencia de contadores es la prueba más bella del módulo. Si dos balizas traen un contador de segundos, la diferencia entre ambos debe igualar el tiempo que pasó **en la grabación**. Es un testigo que la búsqueda de cada baliza no usó.

**Experimento** · lecturas que se contradicen

```python
from radiopases.kostka_debil import acordar

lecturas = [
    "U,111111,222222,3,0,2150,2201",
    "U,111111,222222,3,0,2150,2209",
    "U,111111,222222,3,0,2150,8817",
    "U,111111,222222,3,0,7730,1000",
    "U,111111,222227,3,1,2150,2201"]
for c in acordar(lecturas):
    print(f"campo {c['indice']}: "
          f"{c['valor']:7} {c['votos']}/"
          f"{c['de']} {c['confianza']}")
```

Salida:

```text
campo 0: U       5/5 firme
campo 1: 111111  5/5 firme
campo 2: 222222  4/5 firme
campo 3: 3       4/5 firme
campo 4: 0       4/5 firme
campo 5: 2150    3/5 probable
```

Las lecturas del experimento son inventadas. Observa dónde se **detiene** la lista.

**Código real** · `radiopases/kostka_debil.py`

```python
# --------------------------------------------------------
# -------- programa principal
def buscar(z, fd=None, log=print,
    progreso=lambda p: None):
    """z = IQ complejo a 48 kS/s centrado en el
    satelite. fd = Doppler corregido por muestra
    (Hz) o None si no se corrigio. Devuelve
    {rafagas:[...], descartadas:int, candidatas:int,
    coherencia:[...], limpieza:bool}."""
    z = np.asarray(z).astype(np.complex64)
    z = z / (np.sqrt(np.mean(np.abs(z) ** 2)) + 1e-12)
    if fd is not None:
        log("KOSTKA señal débil: atenuando "
            "interferencias fijas en tierra…")
        zl = limpiar(z, fd)
    else:
        zl = z
    progreso(0.04)
    cand = detectar_rafagas(zl)
    log(f"KOSTKA señal débil: {len(cand)} ráfaga(s) "
        f"candidata(s) de 9600 Bd")
    progreso(0.08)
    entradas = [zl.astype(np.complex128), None]
    pl = _bits(bytes_cabecera(), 24)
    pl_falsa = _bits(bytes_cabecera(INDICATIVO_FALSO), 24)
    hdr = bytes_cabecera()
    rafagas, descartadas = [], 0
    for num, (T, punt, fo) in enumerate(sorted(cand)):
        base = 0.08 + 0.92 * num / max(1, len(cand))
        tramo = 0.92 / max(1, len(cand))
        progreso(base)
        if T < 0.2 or T * FS > len(z) - int(0.4 * FS):
            continue
        e = buscar_cabecera(entradas[0], T - VENTANA[0],
            T + VENTANA[1], fo, pl)
        if not e or e["puntaje"] < UMBRAL_CABECERA:
            descartadas += 1
            continue
        if entradas[1] is None:
            entradas[1] = fftconvolve(entradas[0],
                firwin(255, 6500, fs=FS), "same")
        lecturas = []
        for i, (g1, g2, ddf,
            filtro) in enumerate(CONFIGS):
            pre = _preparar(entradas[filtro], e, pl, ddf)
            lecturas.append(decodificar_secuencia(pre,
                  hdr, g1, g2)[1])
            progreso(base + tramo * (0.3 + 0.6 * (i + 1)
                  / len(CONFIGS)))
            # si las dos primeras lecturas no tienen forma
            # de baliza, no merece seguir
            if i == 1 and not any(PREFIJOS.match(t)
                for t in lecturas):
                break
        buenas = [t for t in lecturas
            if PREFIJOS.match(t)]
        campos = acordar(buenas,
            len(CONFIGS)) if len(buenas) >= 3 else []
        if len(campos) < 3:
            descartadas += 1
            continue
        ef = buscar_cabecera(entradas[0], T - VENTANA[0],
            T + VENTANA[1], fo, pl_falsa)
        falso = ef["puntaje"] if ef else 0.0
        if e["puntaje"] < MARGEN_FALSO * falso:
            log(f"KOSTKA señal débil: ráfaga {T:.1f} s "
                f"descartada (el indicativo falso "
                f"puntúa {falso:.0f} frente a "
                f"{e['puntaje']:.0f})")
            descartadas += 1
            continue
        t_cab = e["t0"] + (e["p"] * SPS + e["fase"]) / (FS
            * UP)
        r = {"t": float(t_cab),
            "tipo": campos[0]["valor"], "campos": campos,
            "texto": ",".join(c["valor"] for c in campos),
            "puntaje_cabecera": round(e["puntaje"], 1),
            "puntaje_indicativo_falso": round(falso, 1),
            "puntaje_rafaga": round(punt),
            "lecturas": lecturas}
        rafagas.append(r)
        log(f"KOSTKA señal débil: ráfaga {t_cab:.1f} s "
            f"-> {r['texto']}  (sin CRC verificado)")
    progreso(1.0)
    return {"rafagas": rafagas, "candidatas": len(cand),
        "descartadas": descartadas,
        "coherencia": coherencia_contadores(rafagas),
        "limpieza": fd is not None}
```

El programa principal encadena los **controles**:

1. La cabecera debe superar su umbral.
2. Se prueban 5 configuraciones. Si las dos primeras no tienen forma de baliza, se abandona.
3. Al menos 3 lecturas deben cumplir el formato.
4. Deben acordarse al menos 3 campos.
5. **El indicativo falso:** se repite la búsqueda de cabecera con `OK9ZZZ`, un indicativo falso. El verdadero debe puntuar al menos 1,15 veces más.

—¿Por qué un indicativo falso? —preguntó Vantor.

—Es un control. Misma señal, misma búsqueda, misma libertad. Si la mentira encaja casi igual que la verdad, la coincidencia no distingue nada.

Estos controles reducen el riesgo. No lo eliminan, y ni los acuerdos entre configuraciones son independientes: comparten la grabación y las mismas suposiciones.

> **Bitácora.** Lo que usas para buscar ya no sirve para confirmar. Confirma con algo que la búsqueda no haya tocado.

## Escena 8: El pase completo

`kostka_pase.py` une las piezas y prepara un informe.

**Código real** · `radiopases/kostka_pase.py`

```python
NOMBRES = {"uptime_min": ("U", "Tiempo total encendido",
      "min"), "reinicios": ("R", "Reinicios del radio",
      ""), "temp_mcu_c": ("T",
      "Temperatura del microcontrolador", "°C"),
    "temp_pa_c": ("P", "Temperatura del amplificador",
      "°C")}
EN = {"uptime_min": "total uptime (min)",
    "reinicios": "radio resets",
    "temp_mcu_c": "MCU temperature (degC)",
    "temp_pa_c": "PA temperature (degC)"}
```

**Código real** · `radiopases/kostka_pase.py`

```python
def leer_iq(ruta):
    """(fs, IQ complejo) de un WAV estereo I=izquierda
    Q=derecha, o None."""
    try:
        fs, q = wavfile.read(str(ruta), mmap=True)
    except Exception:
        return None
    if q.ndim != 2 or q.shape[1] != 2 or fs < 38400:
        return None
    return fs, q[:, 0].astype(np.float32) + 1j * q[:,
        1].astype(np.float32)


def ancho_iq(fs, z):
    """Semiancho (Hz) hasta donde el IQ conserva su
    ruido de fondo. Detecta un filtro de canal
    estrecho."""
    n = min(len(z), int(fs * 60)); ini = (len(z) - n) // 2
    f, p = welch(np.asarray(z[ini:ini + n]), fs,
        nperseg=4096, return_onesided=False,
        average="median")
    o = np.argsort(f)
    f = f[o]
    p = 10 * np.log10(p[o] + 1e-20)
    ref = np.median(p[(np.abs(f) > 1000)
          & (np.abs(f) < 3500)])
    anchos = []
    for signo in (1, -1):
        m = signo * f > 1000
        fa = np.abs(f[m])
        pa = p[m]
        orden = np.argsort(fa)
        fa, pa = fa[orden], pa[orden]
        suave = np.convolve(pa, np.ones(9) / 9, "same")
        cae = np.flatnonzero((suave < ref - 10)
            & (fa > 2000))
        anchos.append(float(fa[cae[0]]) if len(cae)
            else fs / 2)
    return min(anchos)


def doppler_por_muestra(tle, utc0, n, fs, f_hz, perfil):
    """Doppler (Hz, positivo = se recibe por encima)
    muestra a muestra, calculado con el TLE."""
    import ephem
    from . import sat
    o, _, _ = sat.observador(perfil)
    s = ephem.readtle(*tle)
    ts = np.arange(0, n / fs + 2.0, 1.0)
    fd = []
    for k in ts:
        o.date = utc0 + dt.timedelta(seconds=float(k))
        s.compute(o)
        fd.append(-s.range_velocity / 299792458 * f_hz)
    return np.interp(np.arange(n) / fs, ts, fd)


def senal_debil(fs, z, utc0, tle, perfil, rx, f_hz, log,
    progreso):
    """Prepara el IQ (48 kS/s, centrado en el satelite)
    y lanza el decodificador de señal debil."""
    if fs != 48000:
        z = resample_poly(np.asarray(z), 48000, fs)
        fs = 48000
    z = np.asarray(z).astype(np.complex64); fd = None
    corregido = (rx or {}).get("doppler_correction")
    if corregido is not None and tle:
        fd = doppler_por_muestra(tle, utc0, len(z), fs,
            f_hz, perfil)
        # IQ sin corregir: se corrige aqui
        if not corregido:
            z = (z * np.exp(-2j * np.pi * np.cumsum(fd)
                  / fs)).astype(np.complex64)
    return kostka_debil.buscar(z, fd, log=log,
        progreso=progreso)
```

`leer_iq` interpreta un WAV de dos canales como números complejos: izquierda I, derecha Q. `mmap=True` evita leer de golpe todo el archivo.

`ancho_iq` responde una pregunta práctica: ¿la grabación se hizo con un filtro demasiado estrecho? Mide el espectro con el método de **Welch**, promediando muchos tramos, y busca dónde el ruido cae 10 dB. Si es menos de ±7 kHz, avisa y dice cómo grabar la próxima vez.

`senal_debil` deja el IQ en 48 000 muestras y centrado. Lee un campo del `_pass.json` para saber si el grabador ya había corregido el Doppler: corregir dos veces sería tan malo como no corregir.

**Código real** · `radiopases/kostka_pase.py`

```python
def campos_debil(r):
    """Une cada campo leido con su nombre, unidad y
    escala segun la documentacion de KOSTKA."""
    tipo = r["tipo"]
    claves = [c["valor"] for c in r["campos"]]
    if tipo == "U":
        claves = (claves + ["?"] * 14)[:14]
    base = kostka.parsear_telemetria(",".join(claves))
    por_indice = base["campos"] if tipo == "U" else [
        None] + base["campos"]
    out = []
    for c in r["campos"]:
        d = por_indice[c["indice"]] if c["indice"] < len(
            por_indice) else None
        out.append({**c,
              "etiqueta": d["etiqueta"] if d
              else ("Tipo" if c["indice"] == 0
                else f"Campo {c['indice'] + 1}"),
              "unidad": d["unidad"] if d else "",
              "mostrado": d["valor"] if d
              else c["valor"]})
    return out


def analizar(x, ruta_iq, utc0, tle, perfil, carpeta_res,
    log=print, progreso=lambda p: None, rx=None,
    f_hz=436.87e6, debil_on=True,
    progreso_debil=lambda p: None):
    from . import sat
    avisos = []
    iso = lambda t: t.isoformat(timespec="seconds")
    mensajes = kostka.decodificar_cw_completo(x)
    for k, m in enumerate(mensajes, 1):
        u = utc0 + dt.timedelta(seconds=m["t0"])
        elev, _, _ = sat.en_instante(tle, u, perfil)
        m.update({"n": k, "utc": iso(u),
              "elev": round(elev)})
        if "uptime_min" in m["campos"]:
            m["arranque_estimado_utc"] = iso(
                kostka.arranque_estimado(u,
                  m["campos"]["uptime_min"]))
        a = max(0, int((m["t0"] - 1) * 48000))
        b = min(len(x), int((m["t1"] + 1) * 48000))
        if not m.get("deriva"):
            y = sosfiltfilt(butter(4,
                  [m["tono_hz"] - 80, m["tono_hz"] + 80],
                  "band", fs=48000, output="sos"), x[a:b])
            y = np.clip(y / (np.percentile(np.abs(y),
                    99.7) + 1e-12) * 0.85, -0.95, 0.95)
            w = carpeta_res / f"kostka_cw_{k}.wav"
            cw.guardar_wav(y, w)
            m["audio"] = str(w.resolve().relative_to(
                  C.DATOS.resolve())).replace("\\", "/")
        log(f"KOSTKA CW #{k}: "
            f"{m['t0']:.0f}-{m['t1']:.0f} s, "
            f"{m['wpm']} ppm, datos "
            f"{m['campos'] or 'ninguno'}")
    progreso(0.3)

    iq = leer_iq(ruta_iq) if ruta_iq else None
    ancho = None
    if iq:
        fs, z = iq
        ancho = ancho_iq(fs, z)
        fuente = "IQ de banda base"
        if ancho < 7000:
            avisos.append(f"Tu IQ está filtrado: ya cae "
                f"10 dB a ±{ancho / 1000:.1f} kHz. La "
                f"telemetría de 9600 baudios necesita "
                f"al menos ±7 kHz (se recomienda un "
                f"receptor de 20 kHz en total): "
                "con esta grabación es muy difícil o "
                "imposible decodificarla. En el "
                "próximo pase no uses el modo CW 8k.")
        senal, es_iq = z, True
    else:
        fs, senal, es_iq, fuente = (48000, x, False,
            "audio")
        avisos.append("No hay archivo IQ. La telemetría "
            "de 9600 baudios solo puede salir de un "
            "audio de discriminador FM sin filtro de "
            "voz ni de-énfasis; " "con audio en modo "
            "CW/USB o de un radio portátil lo normal "
            "es que no salga. Carga el ZIP completo de "
            "la captura SDR (incluye el IQ).")
    log(f"KOSTKA 9600 Bd: buscando tramas AX.25 G3RUH "
        f"en el {fuente}…")
    unicas = kostka.decodificar_g3ruh(senal, fs, es_iq,
        progreso=lambda p: progreso(0.3 + 0.7 * p))
    tramas, otras, azar = kostka.clasificar_tramas(unicas,
        perfil.get("indicativo", ""))
    for f in tramas + otras:
        f["utc"] = iso(utc0
            + dt.timedelta(seconds=f["t"]))
    log(f"KOSTKA 9600 Bd: {len(tramas)} trama(s) de "
        f"OK0KST, {len(otras)} de otras estaciones, "
        f"{azar} coincidencia(s) de CRC sin indicativo "
        f"(descartadas)")
    baliza = [f for f in tramas if f["tipo"] == "baliza"]
    digi = [f for f in tramas
        if f["tipo"] == "digipeater"]

    debil = None
    if debil_on and iq and not baliza and ancho >= 7000:
        log("KOSTKA: el decodificador normal no sacó "
            "balizas; empieza la lectura de señal "
            "débil (puede tardar entre 5 y 15 minutos)")
        try:
            debil = senal_debil(iq[0], iq[1], utc0, tle,
                perfil, rx, f_hz, log, progreso_debil)
            for r in debil["rafagas"]:
                u = utc0 + dt.timedelta(seconds=r["t"])
                r["utc"] = iso(u)
                r["campos"] = campos_debil(r)
                r["elev"] = round(sat.en_instante(tle, u,
                      perfil)[0])
            log(f"KOSTKA señal débil: "
                f"{len(debil['rafagas'])} baliza(s) "
                f"leída(s) sin CRC verificado, "
                f"{debil['descartadas']} candidata(s) "
                f"descartada(s)")
        except Exception as e:
            log(f"KOSTKA señal débil: error "
                f"{type(e).__name__}: {e}")
            avisos.append(f"La lectura de señal débil "
                f"falló ({type(e).__name__}).")
    return {"debil": debil, "cw": mensajes,
        "tramas": tramas, "otras_tramas": otras,
        "crc_descartadas": azar, "fuente_9k6": fuente,
        "iq_semiancho_hz": None if ancho is None
        else round(ancho), "avisos": avisos,
        "qsl_paquetes": bool(baliza or digi),
        "n_balizas": len(baliza), "n_digi": len(digi)}
```

`analizar` sigue una **escalada**: primero la baliza CW; después el decodificador normal; la lectura débil solo si no salió ninguna baliza y la grabación tiene anchura suficiente. Lo caro y delicado se usa **al final**. Antes de empezar, avisa de que puede tardar entre 5 y 15 minutos.

**Código real** · `radiopases/kostka_pase.py`

```python
def veredicto(k):
    if k["tramas"]:
        return (f"KOSTKA: TRAMA AX.25 DECODIFICADA "
            f"({len(k['tramas'])})")
    if (k.get("debil") or {}).get("rafagas"):
        return (f"KOSTKA: TELEMETRÍA 9600 RECUPERADA "
            f"SIN CRC ({len(k['debil']['rafagas'])} "
            f"baliza(s), por confirmar)")
    if k["cw"]:
        n = max(len(m["campos"]) for m in k["cw"])
        return (f"KOSTKA: BALIZA CW "
            f"{'DECODIFICADA' if n == 4 else 'PARCIAL'}"
            f" ({n}/4 datos)")
    return None


def resumen_md(k):
    L = ["", "## KOSTKA"]
    for m in k["cw"]:
        L.append(f"- CW #{m['n']} · {m['utc'][11:19]} "
            f"UTC · elevación {m['elev']}° · "
            f"{m['wpm']} ppm")
        L.append(f"  - lectura de ejemplo: "
            f"`{m['texto_literal']}`")
        for c, v in _ordenados(m):
            L.append(f"  - {NOMBRES[c][0]} · "
                f"{NOMBRES[c][1]}: **"
                f"{f'{v} {NOMBRES[c][2]}'.strip()}** — "
                f"{_confianza(m, c)}")
        if m.get("arranque_estimado_utc"):
            L.append(f"  - encendido total contado "
                f"hacia atrás: "
                f"{m['arranque_estimado_utc'].replace(
                    'T', ' ')}"
                f" UTC (no descuenta apagados)")
    if not k["cw"]:
        L.append("- CW: no se reconoció la baliza")
    L.append(f"- Telemetría 9600 Bd "
        f"({k['fuente_9k6']}): {k['n_balizas']} baliza("
        f"s), {k['n_digi']} por digipeater")
    for f in k["tramas"]:
        L.append(f"  - {f['utc'][11:19]} UTC · "
            f"{f['tipo']} · {f['origen']}>"
            f"{f['destino']} · `{f['info_texto']}`")
        for c in (f.get("telemetria") or {}).get("campos",
            []):
            L.append(f"    - {c['etiqueta']}: "
                f"{c['valor']} {c['unidad']}")
    L += resumen_debil(k)
    L += [f"- ⚠ {a}" for a in k["avisos"]]
    return L


def resumen_debil(k):
    d = k.get("debil")
    if not d:
        return []
    if not d["rafagas"]:
        return [f"- Señal débil: {d['candidatas']} "
            f"ráfaga(s) candidata(s), ninguna se pudo "
            f"leer"]
    L = ["", "### Lectura de señal débil (SIN CRC "
        "verificado, por confirmar)"]
    for r in d["rafagas"]:
        L.append(f"- {r['utc'][11:19]} UTC · elevación "
            f"{r.get('elev', '?')}° · cabecera "
            f"{r['puntaje_cabecera']} (indicativo "
            f"falso {r['puntaje_indicativo_falso']})")
        L.append(f"  - `{r['texto']}`")
        for c in r["campos"]:
            L.append(f"    - {c['etiqueta']}: "
                f"{c['mostrado']} {c['unidad']} — "
                f"{c['confianza']} ({c['votos']}/"
                f"{c['de']} lecturas)")
    for c in d["coherencia"]:
        L.append(f"- Contadores: avanzan "
            f"{c['contador_s']} s y en tu grabación "
            f"pasaron {c['grabacion_s']} s -> "
            f"{'COINCIDE' if c['coincide']
                else 'NO coincide'}"
          )
    L.append("- El FCS se calcula dentro de la "
        "búsqueda: no demuestra que la lectura sea "
        "correcta.")
    return L


def _ordenados(m):
    return [(c, m["campos"][c]) for c in NOMBRES
        if c in m["campos"]]


def _confianza(m, c):
    d = m["detalle"][c]
    t = (f"coincide en {d['lecturas']} de {d['de']} "
        f"lecturas")
    if not d["literales"]:
        t += ("; SOLO al recuperar un punto desvanecido "
            "(dudoso)")
    if c == "uptime_min" and m.get("u_inferida"):
        t += ("; la letra U no se leyó limpia (se "
            "infiere por el formato)")
    return t
```

El veredicto tiene **grados** con palabras distintas: trama decodificada; telemetría recuperada **sin CRC**, por confirmar; baliza CW completa o parcial. `_confianza` traduce el detalle de la votación a una frase, e incluye la advertencia si un dato **solo** apareció al recuperar un punto desvanecido.

**Código real** · `radiopases/kostka_pase.py`

```python
def _kiss(tramas):
    out = bytearray()
    for f in tramas:
        d = bytes.fromhex(f["hex"]).replace(b"\xdb",
            b"\xdb\xdd").replace(b"\xc0", b"\xdb\xdc")
        out += b"\xc0\x00" + d + b"\xc0"
    return bytes(out)
```

### El formato KISS

**KISS** es un formato sencillo para guardar tramas. Cada una se encierra entre bytes `C0`. Si un `C0` aparece **dentro** de los datos, se sustituye por el par `DB DC`; y un `DB` por `DB DD`.

El **orden importa**: primero se escapa `DB`.

**Experimento** · el orden de los escapes

```python
def kiss(d, bien=True):
    pasos = [(b"\xdb", b"\xdb\xdd"),
             (b"\xc0", b"\xdb\xdc")]
    if not bien:
        pasos.reverse()
    for a, b in pasos:
        d = d.replace(a, b)
    return d.hex(" ")

dato = bytes([0x41, 0xC0, 0x42])
print("correcto :", kiss(dato))
print("al reves :", kiss(dato, False))
```

Salida:

```text
correcto : 41 db dc 42
al reves : 41 db dd dc 42
```

Al revés, el `DB` que acaba de crearse se vuelve a escapar y el dato se corrompe.

**Código real** · `radiopases/kostka_pase.py`

```python
def crear_reporte(res, destino):
    """Carpeta (y ZIP) con el borrador del correo en
    ingles y los datos. Solo locator de 4
    caracteres."""
    k = res.get("kostka")
    dr = ((k or {}).get("debil")
        or {}).get("rafagas") or []
    if not k or not (k["cw"] or k["tramas"] or dr):
        return None
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    for viejo in destino.iterdir():
        if viejo.is_file():
            viejo.unlink()
    perfil = C.cargar_perfil()
    call = perfil.get("indicativo", "")
    grid = C.grid_publico(perfil)
    e = res["estacion"]
    firma = (perfil.get("nombre") or "[your name]")
    ini = res["inicio_utc"][:19].replace("T", " ")
    if k["qsl_paquetes"]:
        asunto = (f"KOSTKA AX.25 reception report - "
            f"{call} - {ini[:10]}")
        intro = (f"I decoded {k['n_balizas']} beacon "
            f"frame(s) and {k['n_digi']} digipeated "
            f"frame(s), each with a valid CRC-16, and "
            f"I am glad to send them to you. "
            "If you issue QSL cards for packet "
            "reception, I would be happy to receive "
            "one.")
    elif dr:
        asunto = (f"KOSTKA 9k6 reception report (no "
            f"verified CRC) - {call} - {ini[:10]}")
        intro = ("I would like to share a partial "
            "reception of your 9k6 beacon. The signal "
            "was too weak for a standard decoder, so I "
            "used a soft-decision " "sequence decoder. I "
            "do NOT have a frame with an independently "
            "verified CRC: please check the values "
            "below against your logs. " "If you issue "
            "QSL cards and this kind of reception "
            "qualifies, I would be very happy to "
            "receive one.")
    else:
        asunto = (f"KOSTKA CW reception report - {call} "
            f"- {ini[:10]}")
        intro = ("I would like to share a reception of "
            "your CW beacon. I did not decode any "
            "AX.25 packet in this recording, so this "
            "is a CW report only.")
    L = [f"SUBJECT: {asunto}", "", "Dear KOSTKA team,",
        "", intro, "", f"Station: {call}, locator {grid}",
        f"Radio: {e.get('radio', '')}   Antenna: "
        f"{e.get('antena', '')}", f"Recording start: "
        f"{ini} UTC   Frequency: {res['freq_mhz']:.3f} "
        f"MHz", ""]
    for m in k["cw"]:
        L.append(f"CW beacon at {m['utc'][11:19]} UTC "
            f"(elevation about {m['elev']} deg, about "
            f"{round(m['wpm'])} WPM):")
        for c, v in _ordenados(m):
            d = m["detalle"][c]
            nota = (f"agreed in {d['lecturas']} of "
                f"{d['de']} decoder settings")
            if not d["literales"]:
                nota += ("; ONLY after recovering a "
                    "faded dot - please treat as "
                    "uncertain")
            if c == "uptime_min" and m.get("u_inferida"):
                nota += ("; the letter U was not copied "
                    "cleanly, inferred from your format")
            L.append(f"  - {EN[c]}: {v}  ({nota})")
    if k["cw"]:
        L += ["", "Method: my own software reads the "
            "audio with several filter and threshold "
            "settings and takes the majority value, "
            "using the published beacon format. It is "
            "not a blind copy."]
    if k["tramas"]:
        L += ["", "AX.25 frames (details in frames.csv "
            "and frames.kss, KISS format):"]
        L += [f"  - {f['utc'].replace('T', ' ')} UTC  "
            f"{f['origen']}>{f['destino']}"
            f"{(' via ' + ','.join(f['via'])) if f['via']
                else ''}"
            f"  {f['info_texto'][:90]}"
            for f in k["tramas"][:40]]
    if dr:
        L += ["", "9k6 beacons recovered by soft "
            "decision (no verified CRC; doubtful "
            "fields omitted):"]
        for r in dr:
            L.append(f"  - {r['utc'].replace('T', ' ')} "
                f"UTC (elevation about "
                f"{r.get('elev', '?')} deg): "
                + ",".join(c["valor"] for c in r["campos"]
                  if c["confianza"] != "dudoso"))
            prob = [str(c["indice"] + 1)
                for c in r["campos"]
                if c["confianza"] == "probable"]
            if prob:
                L.append(f"    (less certain CSV "
                    f"positions: {', '.join(prob)})")
        for c in k["debil"]["coherencia"]:
            if c["coincide"]:
                L.append(f"  The uptime counters "
                    f"advance by {c['contador_s']} s; "
                    f"the bursts are "
                    f"{c['grabacion_s']:.1f} s apart "
                    f"in my recording.")
        L.append("  The FCS is computed inside the "
            "decoder search, so it is not evidence by "
            "itself.")
    L += ["", "I can also send the audio or IQ recording "
        "if it is useful.", "", "73,",
        f"{firma} - {call}"]
    (destino / "email_draft_EN.txt").write_text(
        "\n".join(L) + "\n", encoding="utf-8")
    if k["cw"]:
        with open(destino / "cw_beacon.csv", "w",
            newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["utc", "field", "value",
                  "agreeing_settings", "total_settings",
                  "settings_without_recovery",
                  "example_copy"])
            for m in k["cw"]:
                for c, v in m["campos"].items():
                    d = m["detalle"][c]
                    w.writerow([C.celda_csv(x)
                          for x in (m["utc"], EN[c], v,
                            d["lecturas"], d["de"],
                            d["literales"],
                            m["texto_literal"])])
    if dr:
        with open(destino
            / "weak_signal_fields_NO_CRC.csv", "w",
            newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["utc", "position", "field_raw",
                  "confidence", "agreeing_readings",
                  "total_readings", "crc_verified"])
            for r in dr:
                for c in r["campos"]:
                    w.writerow([r["utc"], c["indice"] + 1,
                          C.celda_csv(c["valor"]),
                          {"firme": "high",
                            "probable": "medium",
                            "dudoso": "low"}[
                            c["confianza"]], c["votos"],
                          c["de"], "no"])
    if k["tramas"]:
        with open(destino / "frames.csv", "w", newline="",
            encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["utc", "type", "source",
                  "destination", "via", "info_text",
                  "hex_without_crc"])
            for f in k["tramas"]:
                w.writerow([C.celda_csv(x)
                      for x in (f["utc"], f["tipo"],
                        f["origen"], f["destino"],
                        " ".join(f["via"]),
                        f["info_texto"], f["hex"])])
        (destino / "frames.kss").write_bytes(
            _kiss(k["tramas"]))
    estado = ("SI: hay paquetes AX.25 verificados (CRC "
        "correcto e indicativo OK0KST). Puedes pedir "
        "la QSL de paquetes." if k["qsl_paquetes"]
        else "POR CONFIRMAR: hay lecturas de señal debil "
        "SIN CRC verificado. El borrador lo dice "
        "claramente y deja que el equipo decida; no "
        "las presentes como paquetes verificados." if dr
        else "TODAVIA NO: no hay paquetes AX.25 ni uso "
        "del digipeater en esta grabacion. El borrador "
        "es solo un reporte de CW y no pide esa QSL.")
    es = ["REPORTE PARA KOSTKA - LEEME", "",
        f"¿Cumple para la QSL de paquetes? {estado}", "",
        "Nada se ha enviado. Pasos:", "1. Revisa email_dr"
        "aft_EN.txt y compara los datos con tu audio.",
        "2. Envialo tu al contacto oficial del equipo: "
        "pega el texto y adjunta los CSV (y frames.kss "
        "si existe).", "3. SatNOGS: para aportar como "
        "estacion necesitas crear tu cuenta y tu "
        "propia estacion (https://wiki.satnogs.org/Main"
        "_Page); la app no lo hace por ti ni sube "
        "datos.", "", "Avisos de esta grabacion:"] + [
        f"- {a}" for a in k["avisos"]]
    (destino / "LEEME_ES.txt").write_text("\n".join(es)
        + "\n", encoding="utf-8")
    with zipfile.ZipFile(destino / f"reporte_KOSTKA_"
        f"{call}_{res['inicio_utc'][:10]}.zip", "w",
        zipfile.ZIP_DEFLATED) as zf:
        for f in destino.iterdir():
            if f.suffix in (".csv",
                ".kss") or f.name == "email_draft_EN.txt":
                zf.write(f, f.name)
    return destino
```

El informe para el equipo del satélite cambia **de asunto y de texto** según la clase de evidencia:

- Con paquetes verificados, lo dice.
- Con lectura débil, escribe en inglés que **no** tiene una trama con CRC verificado independientemente, y omite los campos dudosos.
- Con solo morse, aclara que es un informe de CW.

La función **no envía nada**. Escribe un borrador, archivos de datos con la columna `crc_verified` en «no» cuando corresponde, un ZIP y unas instrucciones. Solo usa el locator de 4 caracteres. Antes de escribir, borra los archivos sueltos de esa carpeta de reporte, para que no se mezclen versiones: no guardes allí nada tuyo.

## Bitácora del capítulo

- El conocimiento previo da sensibilidad y facilita el autoengaño.
- Un CRC elegido por el receptor no verifica nada.
- Cambiar de marco de referencia separa lo fijo de lo móvil.
- La linealidad convierte un estado oculto en un desplazamiento.
- La FFT calcula todas las correlaciones circulares a la vez.
- La búsqueda en haz acota el coste y puede perder la respuesta.
- La decisión blanda conserva cuánta duda tiene cada bit.
- Un control con una hipótesis falsa mide cuánto vale tu coincidencia.
- La clase de evidencia debe verse en cada texto que salga.

### Ejercicios del aprendiz

1. ¿Por qué un haz de ancho 1 equivale a la elección voraz?
2. Propón un testigo independiente para confirmar una lectura débil.

Primera: solo sobrevive el mejor camino en cada paso. Segunda: por ejemplo, la misma trama recibida por **otra estación**, o los registros del propio equipo del satélite. Ninguno de los dos pasa por tu decodificador.

## Epílogo del capítulo

—He llegado lo más abajo que sé llegar en el ruido —dijo NILO—, a costa de tener que desconfiar de mí mismo en cada paso.

—El siguiente satélite se lo pone difícil de otra manera —dijo Vantor—. No te falta potencia. Te falta saber **dónde** está. Su portadora ni siquiera aparece en el espectro.

---

[← Anterior](10-capitulo-10-la-baliza-que-hablaba-en-bits.md) · [Índice](README.md) · [Siguiente →](12-capitulo-12-la-portadora-invisible.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
