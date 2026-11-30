[← Anterior](05-capitulo-5-el-juez-y-sus-veredictos.md) · [Índice](README.md) · [Siguiente →](07-capitulo-7-la-imagen-escondida-en-el-ruido.md)

# Capítulo 6: Puntos, rayas y un tono fugitivo

## Escena 1: El idioma del silencio

—¿Cuántos símbolos tiene el código Morse? —preguntó Vantor.

—Dos. Punto y raya.

—Falso por defecto. Escucha otra vez.

NILO escuchó. Entre las marcas había silencios de duraciones distintas.

—El silencio también habla. Separa marcas, letras y palabras.

### La gramática del tiempo

La unidad es la duración de un punto. En la norma:

- Punto: 1 unidad. Raya: 3.
- Silencio dentro de una letra: 1.
- Entre letras: 3.
- Entre palabras: 7.

La velocidad se expresa en **palabras por minuto**. Con la palabra patrón `PARIS`, que dura 50 unidades, la unidad en segundos es `1,2 / ppm`. De ahí sale la expresión `1.2 / punto` que verás en el código.

—Nada es absoluto —dedujo NILO—. Un punto lento puede durar más que una raya rápida. Primero debo medir la unidad de **este** emisor.

## Escena 2: El diccionario

**Código real** · `radiopases/cw.py`

```python
import wave
import numpy as np
from scipy.signal import (butter, hilbert, sosfiltfilt,
    spectrogram)

FS = 48000
MORSE = {".-": "A", "-...": "B", "-.-.": "C", "-..": "D",
    ".": "E", "..-.": "F", "--.": "G", "....": "H",
    "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P",
    "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z", "-----": "0", ".----": "1",
    "..---": "2", "...--": "3", "....-": "4",
    ".....": "5", "-....": "6", "--...": "7",
    "---..": "8", "----.": "9", "/": "/", "-..-.": "/",
    "..--..": "?"}
```

`MORSE` es un diccionario que va del dibujo a la letra. Decodificar una letra es una consulta.

`MORSE.get(letra, "?")` da `?` cuando la combinación no existe. El programa no inventa una letra parecida: declara que no sabe. La barra aparece con dos claves; la segunda, `-..-.`, es el signo estándar.

## Escena 3: Encontrar el tono

—Antes de leer hay que encontrar —dijo Vantor—. ¿Qué distingue una baliza morse de un zumbido del equipo?

—El zumbido está siempre. La baliza se enciende y se apaga.

**Código real** · `radiopases/cw.py`

```python
def detectar(x, fmin=300, fmax=3200, umbral=16.0,
    min_seg=15.0):
    """Busca un tono que aparece a rafagas. Devuelve
    lista de {freq, razon, duty, t0, t1}. Los ruidos
    de banda ancha y las lineas fijas del equipo
    (siempre encendidas) no cuentan: se exige que el
    tono se destaque solo a ratos."""
    if len(x) < FS * 8:
        return []
    f, t, S = spectrogram(x, FS, nperseg=8192,
        noverlap=6144, mode="psd")
    b = (f >= fmin) & (f <= fmax)
    f = f[b]
    S = S[b].T + 1e-20
    med = np.median(S, 0); p99 = np.percentile(S, 99, 0)
    r = p99 / med
    # contraste local: el pico debe superar a sus vecinos
    k = 12
    vec = np.array([np.median(np.r_[r[max(0, i - k):max(0,
                i - 2)], r[i + 3:i + k + 1]]) if i > 2
          else np.median(r[3:k]) for i in range(len(r))])
    puntaje = r / np.maximum(vec, 1e-9)
    out = []
    for i in np.argsort(-puntaje)[:6]:
        if r[i] < umbral or puntaje[i] < 2.0:
            continue
        if any(abs(f[i] - o["freq"]) < 60 for o in out):
            continue
        # la rafaga debe estar encendida solo una parte
        # del tiempo (no portadora continua)
        on = S[:, i] > med[i] * 8
        duty = float(on.mean())
        if not (0.01 <= duty <= 0.7):
            continue
        # afinar frecuencia
        fi = int(np.argmax(S[:,
                max(0, i - 2):i + 3].sum(0))) + max(0,
            i - 2)
        out.append({"freq": float(round(f[fi], 1)),
              "razon": float(round(r[i], 1)),
              "duty": round(duty, 3)})
    return out[:3]
```

### La idea estadística

Para cada frecuencia, la función compara dos estadísticos de su historia:

- La **mediana**: el nivel habitual.
- El **percentil 99**: el nivel en sus momentos más fuertes.

Un tono a ráfagas tiene un percentil alto y una mediana baja. Una línea siempre encendida tiene ambos altos, y su cociente se queda pequeño.

Después viene el **contraste local**: ese cociente se divide entre el de las frecuencias vecinas, dejando un hueco alrededor. Así un golpe de ruido de banda ancha, que sube todo a la vez, no destaca.

Por último, el **ciclo de trabajo**, o `duty`: la fracción del tiempo encendido debe estar entre el 1 % y el 70 %.

La ventana de 8192 muestras da una resolución cercana a 6 Hz. Se paga con menos detalle temporal, que aquí no importa: solo se busca **dónde** está el tono.

## Escena 4: Limpiar sin inventar

**Código real** · `radiopases/cw.py`

```python
def envolvente(x, f0, ancho=18, ms=10):
    y = sosfiltfilt(butter(4, [f0 - ancho, f0 + ancho],
          "band", fs=FS, output="sos"), x)
    h = int(FS * 0.022)
    e = np.convolve(np.abs(hilbert(y)), np.ones(h) / h,
        "same")
    return y, e


def _refer(x, f0, desp):
    s = sosfiltfilt(butter(4,
          [f0 + desp - 15, f0 + desp + 15], "band", fs=FS,
          output="sos"), x)
    h = int(FS * 0.022)
    return np.convolve(np.abs(hilbert(s)), np.ones(h) / h,
        "same")
```

### Concepto clave: la envolvente

Tres operaciones en cadena:

1. Un **filtro paso banda** deja solo lo cercano al tono. `butter` diseña un filtro Butterworth; `sosfiltfilt` lo aplica hacia delante y hacia atrás, lo que anula el retraso.
2. La **transformada de Hilbert** construye la señal analítica. Su módulo es la amplitud instantánea.
3. Una media móvil de 22 ms la suaviza.

La envolvente es una curva que dice **cuánto** suena el tono en cada instante, sin la oscilación.

`sos` significa «secciones de segundo orden»: una forma numéricamente estable de representar filtros.

**Código real** · `radiopases/cw.py`

```python
def compuerta(x, f0, k=1.6):
    """Filtro estrecho + compuerta de ruido. Conserva
    la senal real (no sintetiza). Devuelve (audio,
    puerta, d, umbral)."""
    y, e = envolvente(x, f0)
    ruido = (_refer(x, f0, 75) + _refer(x, f0, -75)) / 2
    d = np.clip(e - ruido, 0, None)
    th = k * np.percentile(d, 90) * 0.6
    h = int(FS * 0.006)
    g = np.clip((d - th) / (th * 0.8 + 1e-12), 0, 1)
    g = np.convolve(g, np.ones(h) / h, "same")
    out = y * g
    pico = np.percentile(np.abs(out), 99.9)
    out = np.clip(out * 0.9 / (pico + 1e-12), -0.95, 0.95)
    return out, g, d, th
```

### La matemática: usar a los vecinos como testigos

¿Cuánto ruido habría en la frecuencia del tono si no hubiera tono? No puede medirse directamente. Se **estima** con dos frecuencias vecinas, 75 Hz arriba y abajo. A su promedio se le resta de la envolvente.

Un crujido ancho aparece en las tres y se cancela. Un tono solo aparece en el centro y sobrevive.

La **compuerta** es un volumen automático: 0 bajo el umbral, 1 claramente por encima, y una rampa entre ambos. La rampa y el suavizado evitan chasquidos.

El comentario de la función es una promesa: conserva la señal real, **no sintetiza**. El audio limpio es el recibido, atenuado donde no había tono. Un tono generado por el programa sonaría precioso y no probaría nada.

**Código real** · `radiopases/cw.py`

```python
def guardar_wav(audio, ruta):
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes((audio * 32767).astype(
              "<i2").tobytes())
```

`wave` escribe un WAV: un canal, 2 bytes por muestra. La señal entre −1 y 1 se escala a enteros de 16 bits. `with` cierra el archivo aunque haya un error.

## Escena 5: De la compuerta a las letras

**Código real** · `radiopases/cw.py`

```python
def marcas(g, d, th, fs_env=FS):
    """Marcas (inicio_s, duracion_s) a partir de la
    compuerta."""
    on = g > 0.5; res = []; i = 0; n = len(on)
    paso = 100; sub = on[::fs_env // paso]
    while i < len(sub):
        if sub[i]:
            j = i
            while j < len(sub) and sub[j]:
                j += 1
            if (j - i) >= 5:                    # >= 50 ms
                res.append((i / paso, (j - i) / paso))
            i = j
        else:
            i += 1
    return res
```

La compuerta se **submuestrea** a 100 puntos por segundo: de 480 en 480 muestras. Para marcas de decenas de milisegundos sobra, y el bucle de Python recorre 480 veces menos datos.

El recorrido con dos índices, `i` y `j`, agrupa tramos seguidos encendidos. Aunque hay un `while` dentro de otro, cada posición se visita una vez: el coste es **lineal**. Las marcas de menos de 50 ms se descartan.

**Código real** · `radiopases/cw.py`

```python
def leer_morse(ms):
    """Lectura TENTATIVA: agrupa las marcas en puntos y
    rayas. Devuelve dict con texto, wpm y confianza."""
    if len(ms) < 6:
        return {"texto": "", "wpm": None,
            "confianza": 0.0, "marcas": len(ms),
            "puntos_ms": None}
    dur = np.array([d for _, d in ms])
    cortas = dur[dur <= np.percentile(dur, 60)]
    punto = float(np.median(cortas)) if len(
        cortas) else float(np.median(dur))
    punto = min(max(punto, 0.06), 0.25)
    texto = []; letra = ""; claras = 0
    for i, (t, d) in enumerate(ms):
        r = d / punto
        if r < 1.8:
            letra += "."; claras += abs(r - 1) < 0.5
        else:
            letra += "-"; claras += abs(r - 3) < 0.9
        gap = (ms[i + 1][0]
            - (t + d)) / punto if i + 1 < len(ms) else 99
        if gap > 2.2:
            texto.append(MORSE.get(letra, "?"))
            letra = ""
            if gap > 5.5:
                texto.append(" ")
    letras = "".join(texto).strip()
    reconocidas = sum(c not in "? "
        for c in letras) / max(len([c for c in letras
            if c != " "]), 1)
    ls = [c for c in letras if c not in " ?"]
    # el ruido da casi solo E, T, I
    comunes = sum(c in "ETI" for c in ls) / max(len(ls),
        1)
    diversidad = min(1.0, len(set(ls)) / max(len(ls),
          1) * 1.6) * (1.0 if comunes < 0.4 else 0.4)
    conf = float(claras / len(ms)
        * reconocidas) * diversidad
    return {"texto": letras, "wpm": round(1.2 / punto, 1),
        "confianza": round(conf, 2), "marcas": len(ms),
        "puntos_ms": round(punto * 1000)}
```

### Análisis: estimar la unidad

1. Toma el 60 % más corto de las marcas. Allí deberían estar los puntos.
2. Su **mediana** es la unidad.
3. La encierra entre 60 y 250 ms, el intervalo razonable para esta lectura.
4. Una marca menor que 1,8 unidades es punto; si no, raya.
5. Un silencio mayor que 2,2 unidades cierra la letra; mayor que 5,5, la palabra.

Los umbrales 1,8, 2,2 y 5,5 quedan entre los valores ideales 1, 3 y 7: dejan margen a una señal irregular.

### La confianza y la trampa de la E

El comentario más sabio del archivo dice que el ruido da casi solo E, T e I.

—¿Por qué? —preguntó Vantor.

—La E es un punto. La T, una raya. La I, dos puntos. Son las letras más cortas: cualquier chasquido aislado es una de ellas.

Por eso la confianza multiplica tres cosas:

- La fracción de marcas con duración **clara**.
- La fracción de letras **reconocidas**.
- La **diversidad**, castigada si E, T e I son el 40 % o más.

Al **multiplicar**, un solo factor malo hunde el total. Es la lógica de «todo debe cumplirse».

La confianza es un indicador **heurístico** entre 0 y 1. No es la probabilidad de que el texto sea correcto.

Vantor propuso tres pruebas: un mensaje escrito sin error alguno, el mismo con el pulso un poco tembloroso, y puro azar. Antes de mirar, apuesta cuál se leerá mejor.

**Experimento** · marcas perfectas, temblorosas y al azar

```python
import numpy as np
from radiopases.cw import MORSE, leer_morse

INV = {v: k for k, v in MORSE.items()}
rng = np.random.default_rng(3)

def marcas_de(texto, u=0.1, temblor=0.0):
    t, res = 0.0, []
    for palabra in texto.split():
        for letra in palabra:
            for s in INV[letra]:
                d = u if s == "." else 3 * u
                d *= 1 + temblor * rng.normal()
                res.append((t, d))
                t += d + u
            t += 2 * u
        t += 4 * u
    return res

def ver(nombre, m):
    r = leer_morse(m)
    print(nombre)
    print("  texto    :", r["texto"])
    print("  punto ms :", r["puntos_ms"],
          " confianza:", r["confianza"])

texto = "CQ DE N0CALL"
signos = "".join(INV[c] for c in texto
                 if c != " ")
print("rayas:", signos.count("-"),
      "de", len(signos))
ver("exactas", marcas_de(texto))
ver("con temblor del 3 %",
    marcas_de(texto, temblor=0.03))

t, azar = 0.0, []
for _ in range(30):
    t += rng.exponential(0.5)
    d = float(rng.uniform(0.05, 0.12))
    azar.append((t, d)); t += d
ver("azar", azar)
```

Salida:

```text
rayas: 17 de 33
exactas
  texto    : ?H?
  punto ms : 250  confianza: 0.17
con temblor del 3 %
  texto    : CQ DE N0CALL
  punto ms : 100  confianza: 1.0
azar
  texto    : EIEI E E S EIE E E E E E EI E E E EE I
  punto ms : 73  confianza: 0.07
```

NILO releyó la primera línea dos veces. El mensaje **perfecto** se había leído mal y el tembloroso, bien.

—Explícalo —pidió Vantor—. No lo atribuyas a la mala suerte.

La deducción tiene tres pasos:

1. `cortas` reúne las duraciones menores **o iguales** que el percentil 60.
2. Aquí las rayas son más de la mitad. El percentil 60 vale exactamente lo que dura una raya. Como todas las rayas son idénticas, el «o igual» las admite **todas**.
3. `cortas` es entonces la lista completa, y su mediana es una raya. La unidad sale tres veces mayor y se recorta al tope de 250 ms.

Con una variación pequeña ya no hay empates. `cortas` contiene solo el 60 % inferior y su mediana cae cerca del percentil 30, que aquí es un punto.

—Entonces en el mundo real no ocurre.

—¿Eso lo has demostrado?

—No. He demostrado que ocurre con duraciones idénticas y que una variación aleatoria lo evitó en esta muestra. Una grabación medida a 100 puntos por segundo **redondea** las duraciones, y el redondeo fabrica empates. No sé con qué frecuencia afecta a señales reales.

El azar, por su parte, produjo una larga procesión de letras cortas y una confianza ínfima.

`N0CALL` es el indicativo de relleno.

**Código real** · `radiopases/cw.py`

```python
def analizar(x, f0):
    audio, g, d, th = compuerta(x, f0)
    ms = marcas(g, d, th)
    r = leer_morse(ms)
    r.update({"freq": f0,
          "apertura_pct": round(float((g > 0.5).mean()
              * 100), 1),
          "lista_marcas": [(round(a, 2), round(b, 2))
            for a, b in ms][:400]})
    return audio, r


def buscar(x, forzar_freq=None):
    """Detecta candidatos y los puntua con la
    regularidad del manipulado (marcas de 50-600 ms,
    una mayoria de puntos). Devuelve [(puntaje,
    audio_limpio, resultado)] ordenado. Con
    forzar_freq analiza solo esa frecuencia."""
    cands = [{"freq": float(forzar_freq), "razon": 0,
          "duty": 0}] if forzar_freq else detectar(x)
    out = []
    for c in cands:
        a, r = analizar(x, c["freq"])
        ms = r["lista_marcas"]
        if len(ms) < (6 if forzar_freq else 8):
            continue
        dur = np.array([d for _, d in ms])
        plaus = float(((dur >= 0.05)
              & (dur <= 0.6)).mean())
        gaps = np.array([ms[i + 1][0]
              - (ms[i][0] + ms[i][1])
              for i in range(len(ms) - 1)]) if len(
            ms) > 1 else np.array([1.0])
        # en morse real hay muchos huecos de 1 unidad
        cortos = float((gaps < 0.35).mean())
        puntaje = len(ms) * plaus * (0.3 + cortos) * (0.3
            + r["confianza"])
        r.update({"razon": c["razon"], "duty": c["duty"],
              "plausibles": round(plaus, 2),
              "huecos_cortos": round(cortos, 2),
              "puntaje": round(puntaje, 1)})
        out.append((puntaje, a, r))
    out.sort(key=lambda t: -t[0])
    return out
```

`buscar` puntúa cada candidato por cantidad de marcas, plausibilidad de sus duraciones, abundancia de silencios cortos y confianza. Los `0.3` sumados evitan que un solo factor en cero anule el orden entre candidatos.

Devuelve **tuplas** ordenadas de mayor a menor. Con `forzar_freq`, la persona dice dónde mirar y se exigen menos marcas. Es información extra legítima, pero también una puerta al deseo de encontrar: por eso en el orquestador ese resultado sigue siendo tentativo.

## Escena 6: El tono fugitivo

La señal del altavoz resbalaba. `cw.py` no la veía.

—¿Por qué? —preguntó Vantor.

—Porque busca energía acumulada en **una** frecuencia. Esta se reparte entre muchas.

El satélite se mueve y su Doppler cambia. Si el receptor no lo corrige, el tono en el audio se desliza. En el espectrograma ya no es una línea horizontal: es una **rampa**.

**Código real** · `radiopases/cwglide.py`

```python
import numpy as np
from scipy.signal import (stft, butter, sosfiltfilt,
    hilbert)
from .cw import MORSE, FS

# 23 Hz por bin, 10 ms por cuadro
NPERSEG, HOP = 2048, 480
DT = HOP / FS
FMIN, FMAX = 350, 2800
```

**Código real** · `radiopases/cwglide.py`

```python
def _stft(x):
    f, t, Z = stft(x, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP, padded=False)
    b = (f >= FMIN - 150) & (f <= FMAX + 150)
    return f[b], t, np.abs(Z[b])


def _blanquear(A, f):
    """Log-espectro menos su fondo por frecuencia
    (lineas fijas del equipo) y por cuadro; fuera de
    FMIN..FMAX vale 0."""
    L = np.log(A + 1e-9)
    L = L - np.median(L, 1, keepdims=True)
    L = L - np.median(L, 0, keepdims=True)
    L = np.clip(L, 0, None)
    L[(f < FMIN) | (f > FMAX)] = 0
    return L
```

### La matemática del blanqueo

Se trabaja con el **logaritmo** de la magnitud. Así dividir entre un fondo equivale a restar.

1. A cada **frecuencia** se le resta su mediana en el tiempo. Desaparecen las líneas fijas.
2. A cada **instante** se le resta su mediana entre frecuencias. Desaparecen los golpes de banda ancha.
3. Los negativos se recortan a cero.

Quedan solo las cosas que destacan **en su frecuencia y en su momento**. Es el mismo principio de los vecinos, en dos dimensiones.

## Escena 7: Buscar rectas

**Código real** · `radiopases/cwglide.py`

```python
def _rampas(L, f, i0, i1, pend=np.arange(-150, 151, 5)):
    """Mejor recta (f0, pendiente Hz/s) en la ventana
    por suma de energia blanqueada. Devuelve (z,
    f_ini, pendiente)."""
    seg = L[:, i0:i1]
    nb, n = seg.shape
    df = f[1] - f[0]
    tt = np.arange(n) * DT
    fr = np.arange(nb)
    mejor = (-1e9, 0, 0); pun = []
    for s in pend:
        idx = fr[:, None] + np.round(s * tt[None, :]
            / df).astype(int)
        ok = (idx >= 0) & (idx < nb)
        v = np.where(ok, seg[np.clip(idx, 0, nb - 1),
              np.arange(n)[None, :]], 0).sum(1) / n
        v = np.where(ok.mean(1) >= 0.9, v, 0)
        j = int(v.argmax()); pun.append(v[j])
        if v[j] > mejor[0]: mejor = (v[j], j, s)
    pun = np.array(pun)
    z = (mejor[0] - np.median(pun)) / (
        np.median(np.abs(pun - np.median(pun))) * 1.4826
        + 1e-9)
    return float(z), float(f[mejor[1]]), float(mejor[2])
```

—¿Cómo sumarías la energía de un tono que se mueve?

—Si conociera su trayectoria, sumaría a lo largo de ella.

—No la conoces. Pruébalas.

La función prueba todas las pendientes de −150 a +150 Hz por segundo, de 5 en 5, y todas las frecuencias iniciales. Para cada recta suma la energía blanqueada. La recta que coincide con el tono acumula energía en cada paso; las demás solo ruido.

Es la idea de la **transformada de Hough**: que cada recta posible reúna sus votos.

El coste es pendientes por frecuencias por instantes. La indexación de NumPy calcula todas las frecuencias iniciales a la vez, y el bucle de Python queda solo sobre las 61 pendientes.

La puntuación `z` compara el mejor resultado con el resto:

```text
 z = (mejor - mediana) / (1,4826 * MAD)
```

La **MAD** es la mediana de las desviaciones respecto a la mediana. El factor 1,4826 la hace comparable con la desviación típica en datos de distribución normal. Se usa porque los propios picos no la inflan.

## Escena 8: Seguir la cresta

Una recta es una aproximación. El tono real se curva y tiembla.

**Código real** · `radiopases/cwglide.py`

```python
def _cresta_en_banda(L, f, i0, i1, f_ini, pend,
    ancho=90.0, paso=2, pen=0.2):
    """Viterbi de la cresta dentro de +-ancho Hz de la
    recta hallada."""
    n = i1 - i0
    tt = np.arange(n) * DT
    centro = f_ini + pend * tt
    k = np.arange(len(f))
    mask = np.abs(f[:, None] - centro[None, :]) <= ancho
    S = np.where(mask, L[:, i0:i1], -1e3)
    nb = len(f)
    C = np.empty_like(S)
    P = np.zeros(S.shape, np.int32)
    C[:, 0] = S[:, 0]
    for i in range(1, n):
        best = np.full(nb, -1e18); arg = k.copy()
        for d in range(-paso, paso + 1):
            sh = np.roll(C[:, i - 1], d)
            if d > 0: sh[:d] = -1e18
            if d < 0: sh[d:] = -1e18
            sh = sh - pen * abs(d)
            m = sh > best
            best = np.where(m, sh, best)
            arg = np.where(m, k - d, arg)
        C[:, i] = best + S[:, i]; P[:, i] = arg
    j = int(C[:, -1].argmax())
    path = np.empty(n, np.int32)
    path[-1] = j
    for i in range(n - 1, 0, -1):
        j = P[j, i]; path[i - 1] = j
    return path
```

### El algoritmo de Viterbi

Se busca el camino, un punto de frecuencia por instante, que **maximice** la energía total sin dar saltos grandes.

Probar todos los caminos es imposible: con `F` frecuencias y `n` instantes hay del orden de `F^n`.

La **programación dinámica** observa que el mejor camino que llega a un punto se construye sobre el mejor camino que llegaba a uno de sus vecinos:

```text
 mejor[f][i] = energia[f][i] +
     max sobre d en {-2..2} de
         mejor[f-d][i-1] - 0,2 * |d|
```

1. **Avance:** llena la tabla y apunta de dónde vino cada máximo, en `P`.
2. **Retroceso:** desde el mejor final, sigue las anotaciones hacia atrás.

El coste cae a `F × n × 5`. La **penalización** por moverse hace que el camino prefiera la suavidad.

**Experimento** · voraz contra Viterbi

```python
import numpy as np

# filas: frecuencia, columnas: tiempo
E = np.array([[5, 5, 0, 0, 0],
              [0, 0, 5, 0, 0],
              [0, 0, 0, 5, 5],
              [0, 0, 0, 0, 0],
              [0, 0, 9, 0, 0]], float)
F, n = E.shape

voraz = E.argmax(0)
print("voraz  ", voraz.tolist())

C = E.copy()
P = np.zeros((F, n), int)
for i in range(1, n):
    for f in range(F):
        op = [(C[g, i-1] - 0.2 * abs(f - g), g)
              for g in range(F)
              if abs(f - g) <= 1]
        v, P[f, i] = max(op)
        C[f, i] = E[f, i] + v
f = int(C[:, -1].argmax())
camino = [f]
for i in range(n - 1, 0, -1):
    f = int(P[f, i]); camino.append(f)
print("viterbi", camino[::-1])
```

Salida:

```text
voraz   [0, 0, 4, 2, 2]
viterbi [0, 0, 1, 2, 2]
```

La elección **voraz** salta hacia el destello aislado. Viterbi lo ignora porque mira el camino completo. Aquí el salto máximo es 1; en la aplicación es 2.

## Escena 9: Leer la cresta

**Código real** · `radiopases/cwglide.py`

```python
def _env_db(A, path, i0):
    e = np.array([A[max(p - 1, 0):p + 2, i0 + i].max()
          for i, p in enumerate(path)])
    return 20 * np.log10((e + 1e-12)
        / (np.median(e) + 1e-12))


def _leer(e_db):
    """Umbral entre nivel bajo y alto -> marcas ->
    puntos/rayas -> texto. Devuelve (texto,
    marcas[(t0,dur)], wpm)."""
    e = np.convolve(e_db, np.ones(3) / 3, "same")
    lo, hi = np.percentile(e, 25), np.percentile(e, 90)
    on = e > (lo + hi) / 2
    runs = []; s = on[0]; n = 0; a = 0
    for i, v in enumerate(on):
        if v == s: n += 1
        else:
            runs.append((s, n * DT, a * DT))
            a = i
            s = v
            n = 1
    runs.append((s, n * DT, a * DT))
    marcas = [(a, d) for s_, d,
        a in runs if s_ and d >= 0.03]
    if len(marcas) < 6:
        return "", marcas, None
    dur = np.array([d for _, d in marcas])
    punto = float(np.median(dur[dur <= np.percentile(dur,
              60)]))
    punto = min(max(punto, 0.04), 0.25)
    txt = ""; cur = ""
    for s_, d, a in runs:
        if d < 0.03: continue
        if s_: cur += "." if d < 2.0 * punto else "-"
        elif d >= 2.0 * punto:
            if cur: txt += MORSE.get(cur, "?"); cur = ""
            if d > 4.3 * punto: txt += " "
    if cur: txt += MORSE.get(cur, "?")
    return txt.strip(), marcas, round(1.2 / punto, 1)
```

La envolvente se mide **sobre el camino**: en cada instante, el máximo entre el punto y sus dos vecinos, en decibelios respecto a su mediana. El umbral se sitúa a medio camino entre el percentil 25 y el 90.

`runs` es una **codificación por longitud de racha**: convierte una secuencia de encendido y apagado en pares de estado y duración.

**Código real** · `radiopases/cwglide.py`

```python
def _manipulado(marcas, e_db):
    """Morse real: muchas marcas de 40-600 ms, el tono
    sube del ruido y esta encendido solo parte del
    tiempo."""
    if len(marcas) < 12: return False
    d = np.array([m[1] for m in marcas])
    ok = float(((d >= 0.04) & (d <= 0.6)).mean())
    lo, hi = np.percentile(e_db, 25), np.percentile(e_db,
        90)
    duty = float((e_db > (lo + hi) / 2).mean())
    return ok > 0.8 and (hi
        - lo) > 12 and 0.15 < duty < 0.75
```

Este es el filtro de realidad. Un candidato debe tener al menos 12 marcas, más del 80 % con duración creíble, un contraste de más de 12 dB y estar encendido entre el 15 % y el 75 % del tiempo.

—¿Por qué tantas condiciones?

—Porque Viterbi **siempre** devuelve un camino. También sobre ruido puro. Y el camino que mejor pasa por el ruido está hecho de sus picos más altos.

—Guarda esa frase. Un optimizador no sabe si hay algo que encontrar.

**Código real** · `radiopases/cwglide.py`

```python
def buscar(x, ventana=10.0, paso_s=5.0, z_min=2.5,
    mov_min=40.0):
    """Lista de balizas CW cuyo tono deriva:
    {t0,t1,texto,marcas,wpm,f_ini,f_fin,\
contraste_db,_traza}.
    Si el tono es fijo, lo cubre cw.py."""
    if len(x) < FS * 10: return []
    f, t, A = _stft(x)
    L = _blanquear(A, f)
    n = A.shape[1]
    w = int(ventana / DT)
    st = int(paso_s / DT)
    hits = []
    for i0 in range(0, max(n - w // 2, 1), st):
        i1 = min(i0 + w, n)
        if i1 - i0 < w // 2: break
        z, f0, s = _rampas(L, f, i0, i1)
        if z < z_min or abs(s) * (i1 - i0) * DT < mov_min:
            continue
        path = _cresta_en_banda(L, f, i0, i1, f0, s)
        e = _env_db(A, path, i0)
        txt, marcas, wpm = _leer(e)
        if _manipulado(marcas, e): hits.append((i0, i1))
    res = []; g = []
    for h in hits:
        if g and h[0] <= g[-1][1]:
            g.append((g[-1][0], max(g[-1][1], h[1])))
        else: g.append(h)
    # fusionar ventanas contiguas
    fus = []
    for a, b in g:
        if fus and a <= fus[-1][1]:
            fus[-1] = (fus[-1][0], max(fus[-1][1], b))
        else: fus.append((a, b))
    w5 = int(5.0 / DT)
    for a, b in fus:
        # el tono puede reajustarse (cambio de sintonia):
        # se ajusta una recta cada 5 s y se pega la
        # envolvente de todos los tramos
        e_all = []; traza_t = []; traza_f = []; cont = []
        for i0 in range(a, b, w5):
            i1 = min(i0 + w5, n)
            if i1 - i0 < w5 // 2: break
            z, f0, s = _rampas(L, f, i0, i1)
            path = _cresta_en_banda(L, f, i0, i1, f0, s)
            e = _env_db(A, path, i0)
            e_all.append(e)
            traza_t.append(t[i0:i1])
            traza_f.append(f[path])
            cont.append(float(np.percentile(e,
                    90) - np.percentile(e, 25)))
        e_all = np.concatenate(e_all)
        tt = np.concatenate(traza_t)
        ff = np.concatenate(traza_f)
        txt, marcas, wpm = _leer(e_all)
        ls = [c for c in txt if c not in " ?"]
        # el ruido solo da E, T, I, N: se exige variedad
        # de letras y un contraste claro en algun tramo
        if max(cont) < 12 or len(set(ls)) < 5 or sum(c
            in "ETIN" for c in ls) > 0.65 * max(len(ls),
            1):
            continue
        res.append({"t0": round(float(t[a]), 1),
              "t1": round(float(tt[-1]), 1), "texto": txt,
              "marcas": len(marcas), "wpm": wpm,
              "f_ini": round(float(ff[:5].mean())),
              "f_fin": round(float(ff[-5:].mean())),
              "contraste_db": round(float(max(cont)), 1),
              "_traza": (tt, ff)})
    return res
```

La búsqueda tiene dos pasadas. La primera examina ventanas de 10 s que avanzan de 5 en 5 y anota las prometedoras. Las que se tocan se **fusionan**: el clásico problema de unir intervalos, que se resuelve recorriéndolos en orden.

La segunda pasada ajusta una recta cada 5 s, porque la sintonía puede cambiar, y pega las envolventes antes de leer.

El último filtro es lingüístico: al menos 5 letras distintas y no más del 65 % de E, T, I o N.

**Código real** · `radiopases/cwglide.py`

```python
def bajar_tono(x, traza, t0, t1, f_fijo=700.0,
    ancho=60.0):
    """Mezcla el tono que deriva hasta f_fijo (solo
    cambio de frecuencia) y lo filtra. Devuelve
    audio float mono en [-1,1]."""
    tt, ff = traza
    a = int(t0 * FS)
    b = int(t1 * FS)
    ts = np.arange(a, b) / FS
    fi = np.interp(ts, tt, ff)
    h = int(0.3 * FS)
    fi = np.convolve(np.pad(fi, h, mode="edge"),
        np.ones(h) / h, "same")[h:-h]
    ph = 2 * np.pi * np.cumsum(fi - f_fijo) / FS
    y = np.real(hilbert(x[a:b]) * np.exp(-1j * ph))
    y = sosfiltfilt(butter(4,
          [f_fijo - ancho, f_fijo + ancho], "band", fs=FS,
          output="sos"), y)
    return y / (np.percentile(np.abs(y),
          99.9) + 1e-12) * 0.9
```

### La matemática de enderezar un tono

Se quiere que la frecuencia variable `f(t)` pase a una fija, sin cambiar nada más.

1. La señal analítica `z(t)` representa el audio como un número complejo que gira.
2. La **fase** es la integral de la frecuencia. En digital, una suma acumulada: `cumsum`.
3. Multiplicar por `exp(-j * fase)` resta esa frecuencia.

Es un **mezclador** de frecuencia variable. El audio resultante se puede escuchar a 700 Hz.

## Escena 10: Prueba y contraprueba

Vantor pidió dos grabaciones. En una, NILO escribió morse sobre un tono que caía, dentro de ruido. La otra era solo ruido.

**Experimento** · el tono fugitivo y el control

```python
import numpy as np
from radiopases import cwglide
from radiopases.cw import MORSE, FS

INV = {v: k for k, v in MORSE.items()}
u, llave = 0.08, []
texto = "THE SATELLITE IS HERE PARIS"
for palabra in texto.split():
    for letra in palabra:
        for s in INV[letra]:
            llave += [1] * (1 if s == "."
                            else 3) + [0]
        llave += [0, 0]
    llave += [0] * 4
env = np.repeat(llave, int(u * FS)).astype(float)
env = np.r_[np.zeros(FS * 2), env,
            np.zeros(FS * 2)]
t = np.arange(len(env)) / FS
f = 1800 - 25 * t                # cae 25 Hz/s
fase = 2 * np.pi * np.cumsum(f) / FS
rng = np.random.default_rng(5)
ruido = rng.standard_normal(len(t)) * 0.2
x = env * 0.5 * np.sin(fase) + ruido

for nombre, s in (("senal", x),
                  ("solo ruido", ruido)):
    res = cwglide.buscar(s)
    print(nombre, "->", len(res), "hallazgo(s)")
    for g in res:
        print("  texto:", g["texto"])
        print("  tono:", g["f_ini"], "a",
              g["f_fin"], "Hz")
```

Salida:

```text
senal -> 1 hallazgo(s)
  texto: THE SATELLITE IS HERE PARIS
  tono: 1744 a 1388 Hz
solo ruido -> 0 hallazgo(s)
```

La señal es **sintética** y mucho más limpia que muchas reales. Además, el texto se eligió: con `CQ CQ DE N0CALL TEST`, donde las rayas pasan de la mitad, el mismo montaje no entregó ningún hallazgo, y con otros mensajes la lectura salió incompleta. `_leer` calcula la unidad del mismo modo que `leer_morse`. El control con ruido es una sola muestra: sirve para detectar un buscador que siempre encuentra, no para medir con qué frecuencia se equivoca.

> **Bitácora.** Todo detector necesita ver dos mundos: uno con la señal y otro sin ella.

## Bitácora del capítulo

- En morse, los silencios son parte del código.
- La mediana describe lo habitual; un percentil alto, los mejores momentos.
- Las frecuencias vecinas estiman el ruido que no puede medirse.
- Limpiar no es sintetizar.
- El ruido «escribe» letras cortas.
- Sumar sobre muchas rectas concentra una señal que se mueve.
- La programación dinámica evita recalcular caminos.
- Un optimizador siempre entrega algo.

### Cuaderno de deudas

9. La estimación de la duración del punto puede tomar una raya cuando las rayas son mayoría y hay duraciones empatadas. **Reproducido** con marcas sintéticas. Una alternativa a estudiar es separar las duraciones en dos grupos en vez de usar un percentil fijo.

### Ejercicios del aprendiz

1. ¿Cuánto dura un punto a 12 palabras por minuto?
2. ¿Por qué sube la confianza al exigir variedad de letras?

Primera: 0,1 s. Segunda: porque la monotonía de letras cortas es la huella típica del ruido; descartarla elimina muchas lecturas falsas.

## Epílogo del capítulo

—He leído letras que se escondían moviéndose —dijo NILO.

—Ahora leerás algo que se esconde de otra manera. —Vantor puso un chirrido regular, como un metrónomo de grillo—. Dentro hay una fotografía.

---

[← Anterior](05-capitulo-5-el-juez-y-sus-veredictos.md) · [Índice](README.md) · [Siguiente →](07-capitulo-7-la-imagen-escondida-en-el-ruido.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
