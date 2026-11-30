[← Anterior](07-capitulo-7-la-imagen-escondida-en-el-ruido.md) · [Índice](README.md) · [Siguiente →](09-capitulo-9-el-fantasma-estadistico.md)

# Capítulo 8: El canto y sus impostores

## Escena 1: La caja de música

Algunos satélites transmiten, como baliza, una secuencia de notas.

—Define melodía de manera que una máquina pueda aplicarlo —pidió Vantor.

—Sonidos de distinta altura.

—Una sirena cumple eso.

—Sonidos **estables**, de distinta altura, uno tras otro.

—Un transmisor digital que salta entre dos tonos también.

NILO tardó en aceptar lo que venía: definir lo que se busca sería la parte corta. La larga sería describir todo lo que se le parece.

## Escena 2: Los picos

**Código real** · `radiopases/melodia.py`

```python
"""Melodias de baliza (secuencias de notas cortas, p.
ej. Replicator-2): deteccion, recorte, limpieza y
espectrograma. No sintetiza nada: solo filtra, resta
ruido y amplifica el audio recibido."""
import subprocess, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.ndimage import (uniform_filter,
    uniform_filter1d, median_filter)
from scipy.signal import stft, istft, butter, sosfiltfilt
from . import config as C

FS = 48000
FMIN, FMAX = 280, 2600
# 85 ms de ventana, 10,7 ms de paso
```

**Código real** · `radiopases/melodia.py`

```python
def _picos(x):
    """Por cuadro: frecuencia del pico mas prominente
    en FMIN..FMAX y su prominencia (dB sobre la
    mediana local)."""
    f, t, Z = stft(x, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP, padded=False)
    P = np.abs(Z) ** 2 + 1e-18
    b = (f >= FMIN) & (f <= FMAX)
    fb = f[b]
    Pb = 10 * np.log10(P[b])
    # ~ +-1,3 kHz... (61 bins * 11,7 Hz = 715 Hz)
    fondo = median_filter(Pb, size=(61, 1))
    prom = Pb - fondo; k = prom.argmax(0)
    return t, fb[k], prom[k, np.arange(len(t))]
```

La **STFT**, transformada de Fourier de tiempo corto, es la base del espectrograma. Con 4096 muestras, cada casilla mide unos 11,7 Hz y la ventana 85 ms.

En cada instante se busca el pico más **prominente**: no el más fuerte, sino el que más sobresale de su fondo local. El fondo se estima con un filtro de mediana a lo largo de la frecuencia, de 61 casillas, unos 715 Hz. Un tono estrecho casi no altera esa mediana; una joroba ancha de ruido sí.

La indexación `prom[k, np.arange(len(t))]` toma, en cada columna, la fila ganadora. Es una selección **sin bucle**.

## Escena 3: De picos a notas

**Código real** · `radiopases/melodia.py`

```python
def detectar(x, umbral_db=14.0, min_nota=0.10, hueco=2.0,
    min_notas=4, min_alturas=3, relajar=True):
    """Melodias de baliza. Primero con el umbral
    normal; si no hay ninguna, repite con un umbral
    mas bajo (senal debil o al borde del filtro del
    radio) pero con 6 notas minimo. Siempre descarta
    barridos, escalones periodicos y tonos con una
    sola altura."""
    out = _detectar(x, umbral_db, min_nota, hueco,
        min_notas, min_alturas)
    for m in out:
        m["sensibilidad"] = "normal"
    if not out and relajar:
        out = _detectar(x, 10.0, min_nota, hueco, 6,
            min_alturas)
        for m in out:
            m["sensibilidad"] = "alta (senal debil)"
    return out
```

Dos intentos: primero estricto; si no hay nada, uno más sensible, con un umbral de 10 dB en lugar de 14, pero exigiendo **más notas**.

—Fíjate en el intercambio —dijo Vantor—. ¿Qué se relaja y qué se endurece?

—Cada nota puede ser más débil, y se pide una coincidencia más larga.

—Así se baja una barrera sin quedarse sin barreras. Y el resultado queda **etiquetado** como de sensibilidad alta.

**Código real** · `radiopases/melodia.py`

```python
def _detectar(x, umbral_db, min_nota, hueco, min_notas,
    min_alturas):
    """Devuelve [{t0,t1,notas:[(t0,t1,hz)], alturas}]
    ordenadas en el tiempo."""
    t, hz, prom = _picos(x); fuerte = prom > umbral_db
    notas = []; i = 0; n = len(t)
    while i < n:
        if not fuerte[i]:
            i += 1; continue
        j = i
        # misma altura (< ~3 %)
        while j + 1 < n and fuerte[j + 1] and abs(
            np.log2(hz[j + 1] / hz[i])) < 0.05:
            j += 1
        dur = t[j] - t[i] + HOP / FS
        # tonos fijos > 2,5 s son portadoras/equipo, no
        # notas
        if min_nota <= dur <= 2.5:
            notas.append((float(t[i]),
                  float(t[j] + HOP / FS),
                  float(np.median(hz[i:j + 1]))))
        i = j + 1
    grupos = []; cur = []
    for nt in notas:
        if cur and nt[0] - cur[-1][1] > hueco:
            grupos.append(cur); cur = []
        cur.append(nt)
    if cur:
        grupos.append(cur)
    out = []
    for g in grupos:
        # pitidos agudos sueltos (restos de otra senal) no
        # deben tumbar una melodia
        bajas = [n_ for n_ in g if n_[2] <= 1300]
        # si los agudos son pocos se descartan; si son
        # muchos (voz, datos, SSTV) el grupo se rechaza
        if len(bajas) >= 0.75 * len(g) and bajas:
            g = bajas
        alturas = len({int(round(12 * np.log2(h / 440.0)))
              for _, _, h in g})
        dur_n = [b - a for a, b, _ in g]
        ritmo = sum(dur_n) / max(g[-1][1] - g[0][0], 1e-6)
        # una melodia de baliza: notas sostenidas (>= 0,2
        # s), poco silencio entre ellas y graves/medias
        # (voz, SSTV y datos dan notas cortas, dispersas o
        # agudas)
        if (len(g) >= min_notas and alturas >= min_alturas
            and np.median(dur_n) >= 0.2 and ritmo >= 0.5
            and max(h for *_, h in g) <= 1300
            and not _artefacto(g)):
            out.append({"t0": round(g[0][0], 2),
                  "t1": round(g[-1][1], 2),
                  "n_notas": len(g), "alturas": alturas,
                  "notas": [(round(a, 2), round(b, 2),
                      round(h)) for a, b, h in g]})
    return out
```

### Análisis del proceso

**Paso 1, formar notas.** Se agrupan cuadros seguidos cuya frecuencia no se aparte más de un 3 % de la primera. La condición usa logaritmo en base 2 porque el oído y la música miden proporciones. Se guardan las de 0,1 a 2,5 s; un tono más largo es una portadora.

**Paso 2, formar grupos.** Un silencio de más de 2 s separa dos grupos.

**Paso 3, juzgar cada grupo.**

### La matemática de los semitonos

Cada octava duplica la frecuencia y tiene 12 semitonos:

```text
 semitonos = 12 * log2(f / 440)
```

Redondeado, identifica la nota. El conjunto `{...}` elimina repetidas, y su tamaño es el número de **alturas distintas**.

Para ser aceptado, un grupo necesita:

- Al menos 4 notas y 3 alturas.
- Duración mediana de nota de 0,2 s o más.
- Que las notas llenen al menos la mitad del tiempo total.
- Ninguna por encima de 1300 Hz.
- No ser un **artefacto**.

El comentario explica contra quién va cada criterio: la voz, las imágenes y los datos dan notas cortas, dispersas o agudas.

Antes hay un indulto: si al menos tres de cada cuatro notas son graves, los pocos pitidos agudos se quitan en lugar de rechazar todo.

## Escena 4: El retrato de los impostores

**Código real** · `radiopases/melodia.py`

```python
def _artefacto(g):
    """True si el grupo de notas NO es una melodia:
    barrido monotono (tono que sube o baja, p. ej.
    una portadora fija vista a traves de la
    correccion Doppler), escalones periodicos
    (Doppler por software cada 2 s) o una sola
    altura dominante (portadora con parpadeo)."""
    hz = [h for *_, h in g]; n = len(hz)
    # una melodia recorre al menos ~4-5 semitonos; una
    # portadora con deriva no
    if 12 * np.log2(max(hz) / min(hz)) < 4.5:
        return True
    pasos = [np.sign(hz[i + 1] - hz[i])
        for i in range(n - 1) if hz[i + 1] != hz[i]]
    if len(pasos) >= 3 and abs(sum(pasos)) >= 0.8 * len(
        pasos):
        return True
    if n >= 6 and max(hz.count(h)
        for h in set(hz)) >= 0.6 * n:
        return True
    ini = np.array([a for a, _, _ in g])
    cuentas = np.histogram(np.mod(ini, 2.0), bins=20,
        range=(0, 2.0))[0]
    cuentas = np.r_[cuentas, cuentas[:1]]
    juntas = max(cuentas[i] + cuentas[i + 1]
        for i in range(20))
    # varias notas que empiezan siempre en la misma fase
    # de un ciclo de 2 s
    if n >= 8 and juntas >= 5 and juntas >= 0.15 * n:
        return True
    return False
```

Cada condición es un impostor con nombre:

1. **El rango estrecho.** Si entre la más grave y la más aguda hay menos de 4,5 semitonos, probablemente es una portadora que se mueve un poco.
2. **La escalera.** Si al menos el 80 % de los pasos van en la misma dirección, es un barrido. Una portadora fija vista a través de la corrección Doppler se desliza así.
3. **El monótono.** Con seis notas o más, si el 60 % o más son la misma frecuencia, es una portadora que parpadea.
4. **El metrónomo.** Si muchas notas empiezan siempre en el mismo punto de un ciclo de 2 s, son los saltos del Doppler corregido por software.

La cuarta usa de nuevo el **plegado** del capítulo 7: `np.mod(ini, 2.0)` enrolla el tiempo en vueltas de 2 s. La línea que añade la primera casilla al final trata el histograma como un **círculo**: lo que cae justo en el borde no queda partido en dos.

Estos filtros nacieron de falsos positivos: en la historia del proyecto, los parches 3 y 4 trataron las melodías débiles y sus pitidos.

—¿Pueden rechazar una melodía verdadera?

—Sí. Una escala ascendente real sería tomada por un barrido.

—Todo filtro tiene dos errores: dejar pasar lo falso y rechazar lo cierto. Al apretar uno sueles aflojar el otro. Elegir es decidir cuál cuesta más.

**Experimento** · una melodia, una escala y puro ruido

```python
import numpy as np
from radiopases import melodia

FS = melodia.FS
rng = np.random.default_rng(6)

def cancion(notas, dur=0.4, pausa=0.12):
    partes = [np.zeros(FS * 3)]
    for f in notas:
        t = np.arange(int(dur * FS)) / FS
        partes += [0.3 * np.sin(2*np.pi*f*t),
                   np.zeros(int(pausa * FS))]
    partes.append(np.zeros(FS * 3))
    x = np.concatenate(partes)
    return x + rng.standard_normal(len(x)) * .05

casos = {
  "melodia": cancion(
      [523, 784, 659, 880, 587, 988, 523, 698]),
  "escala que sube": cancion(
      [440, 494, 554, 587, 659, 740, 831, 880]),
  "ruido": rng.standard_normal(FS * 12) * .1}

for nombre, x in casos.items():
    r = melodia.detectar(x)
    print(f"{nombre:16} {len(r)} hallazgo(s)",
          [(m["n_notas"], m["alturas"])
           for m in r])
```

Salida:

```text
melodia          1 hallazgo(s) [(8, 7)]
escala que sube  0 hallazgo(s) []
ruido            0 hallazgo(s) []
```

La escala es música para una persona y un barrido para el programa. Es el precio declarado del filtro.

## Escena 5: Escuchar en la banda base

**Código real** · `radiopases/melodia.py`

```python
def detectar_iq(y, min_nota=0.2, hueco=2.0, min_notas=4,
    min_alturas=3):
    """Melodia debil en audio demodulado del IQ
    (300-900 Hz). Ventana larga: gana sensibilidad
    frente a detectar(). El umbral se fijo con
    grabaciones sin melodia (T.MicroSat-1, AO-73,
    KOSTKA y frecuencias vacias): alli no forma
    grupos."""
    n, nf = IQ_VENTANA, 65536
    df = FS / nf
    ban = slice(int(150 / df), int(1400 / df))
    bus = np.arange(int(300 / df), int(900 / df))
    w = np.hanning(n); tramos = []; cur = []
    def cerrar():
        if cur and cur[-1][0] - cur[0][
            0] + IQ_PASO / FS >= min_nota:
            tramos.append((cur[0][0],
                  cur[-1][0] + IQ_PASO / FS,
                  float(np.median([c[1] for c in cur]))))
    for i in range(0, len(y) - n, IQ_PASO):
        S = np.abs(np.fft.rfft(y[i:i + n] * w, nf)) ** 2
        j = bus[np.argmax(S[bus])]
        if S[j] < IQ_UMBRAL * (np.median(S[ban]) + 1e-20):
            continue
        t, f = (i + n / 2) / FS, j * df
        if cur and t - cur[-1][0] <= 0.07 and abs(12
            * np.log2(f / np.median([c[1]
                  for c in cur]))) < 0.5:
            cur.append((t, f))
        else:
            cerrar(); cur = [(t, f)]
    cerrar()
    grupos = []
    for nt in tramos:
        if grupos and nt[0] - grupos[-1][-1][1] <= hueco:
            grupos[-1].append(nt)
        else:
            grupos.append([nt])
    out = []
    for g in grupos:
        alturas = len({int(round(12 * np.log2(h / 440.0)))
              for *_, h in g})
        if (len(g) >= min_notas and alturas >= min_alturas
            and not _artefacto(g)):
            out.append({"t0": round(float(g[0][0]), 2),
                  "t1": round(float(g[-1][1]), 2),
                  "n_notas": len(g), "alturas": alturas,
                  "sensibilidad": "IQ",
                  "notas": [(round(float(a), 2),
                      round(float(b), 2), round(h)) for a,
                    b, h in g]})
    return out
```

Cuando hay grabación IQ, el programa puede demodular **él mismo** el audio, centrado donde está el satélite. Entonces usa un segundo detector:

- Ventana de 12 000 muestras, un cuarto de segundo, avanzando 20 ms.
- Rellena con ceros hasta 65 536 puntos, lo que afina la lectura del pico.
- Busca entre 300 y 900 Hz.
- Exige que la potencia del pico sea al menos 20 veces la mediana de la banda.

Una ventana tres veces más larga junta más energía de una nota estable antes de decidir: más **sensibilidad**, menos precisión temporal.

El relleno con ceros no añade información; solo calcula el espectro en puntos más juntos.

`def cerrar()` es una función **dentro** de otra. Usa y modifica las listas de la función exterior. Evita repetir el mismo bloque en dos lugares: dentro del bucle y al terminar.

La docstring del umbral explica cómo se fijó: con grabaciones **sin** melodía, de otros satélites y de frecuencias vacías, donde no formaba grupos. Esa es la manera correcta de fijar un umbral. Sigue siendo una muestra finita.

## Escena 6: Limpiar el canto

**Código real** · `radiopases/melodia.py`

```python
def _limpiar(seg, fmax=2200):
    """Filtro paso banda + resta espectral de ruido
    (percentil bajo por frecuencia) + compuerta
    suave."""
    seg = sosfiltfilt(butter(6, [FMIN, fmax], "band",
          fs=FS, output="sos"), seg)
    _, _, Z = stft(seg, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP)
    # nivel de ruido de cada instante
    mag = np.abs(Z)
    nivel = uniform_filter1d(np.median(mag, axis=0),
        5) + 1e-12
    # sigue los saltos (portadora que silencia y se va)
    ruido = np.percentile(mag / nivel, 50, axis=1,
        keepdims=True) * nivel
    g = uniform_filter(np.clip((mag - 2.5 * ruido)
          / (mag + 1e-12), 0, 1), (1, 3))
    _, y = istft(Z * g, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP)
    return y / (np.max(np.abs(y)) + 1e-12) * 0.9, seg / (
        np.max(np.abs(seg)) + 1e-12) * 0.9
```

### La resta espectral

1. Filtra la banda útil.
2. Calcula la STFT.
3. Estima el **nivel de ruido de cada instante**, con la mediana de las magnitudes.
4. Estima el **perfil por frecuencia**, relativo a ese nivel.
5. Construye una máscara: cuánto de cada casilla supera 2,5 veces el ruido.
6. Suaviza la máscara, multiplica y reconstruye con la transformada inversa.

La máscara está entre 0 y 1: solo puede **atenuar**. No puede crear energía donde no la había. Esa es la garantía de «no sintetiza».

Devuelve **dos** audios: el limpio y el que solo se filtró. Quien dude del primero puede oír el segundo.

**Código real** · `radiopases/melodia.py`

```python
def _wav(ruta, y):
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes((np.clip(y, -1,
                1) * 32767).astype(np.int16).tobytes())


def procesar(x, m, res_dir, pref="melodia", margen=6.0):
    """Recorta la melodia m con margen, genera
    limpia/filtrada (wav + mp3) y su espectrograma.
    Devuelve {archivos, t_ini, t_fin}."""
    a = max(0.0, m["t0"] - margen)
    b = min(len(x) / FS, m["t1"] + margen)
    # paso banda ajustado a las notas: mucho menos soplido
    tope = min(2200.0, max(h for *_,
          h in m["notas"]) * 1.25 + 50)
    limpia, filtrada = _limpiar(
        x[int(a * FS):int(b * FS)], tope)
    res_dir.mkdir(parents=True, exist_ok=True)
    wl, wf, ml = (res_dir / f"{pref}_limpia.wav",
        res_dir / f"{pref}_filtrada.wav",
        res_dir / f"{pref}_limpia.mp3")
    _wav(wl, limpia); _wav(wf, filtrada)
    subprocess.run([C.FFMPEG, "-y", "-loglevel", "error",
          "-i", str(wl), "-b:a", "192k", str(ml)])
    fig, ax = plt.subplots(2, 1, figsize=(12, 6),
        sharex=True)
    for q, y, nom in zip(ax, (filtrada, limpia),
        ("Filtrada y amplificada",
          "Limpia (resta de ruido)")):
        f, t, Z = stft(y, FS, nperseg=NPERSEG,
            noverlap=NPERSEG - 1024)
        k = f < 2000
        db = 20 * np.log10(np.abs(Z[k]) + 1e-6)
        q.pcolormesh(t + a, f[k], db, shading="auto",
            vmin=np.percentile(db, 20),
            vmax=np.percentile(db, 99.8), cmap="magma")
        q.set_title(nom)
        q.set_ylabel("Hz")
    ax[1].set_xlabel(
        "segundos desde el inicio de la grabacion")
    plt.tight_layout()
    png = res_dir / f"{pref}_espectrograma.png"
    plt.savefig(png, dpi=80)
    plt.close()
    return {"t_ini": round(a, 1), "t_fin": round(b, 1),
        "limpia_wav": wl, "limpia_mp3": ml,
        "filtrada_wav": wf, "espectrograma": png}
```

`procesar` recorta con margen, ajusta el filtro a la nota más aguda, guarda WAV y MP3 y dibuja un espectrograma que compara ambas versiones. El MP3 es para compartir; el WAV, para analizar.

## Escena 7: ¿Por qué no se oyó nada?

Un informe que solo dice «sin resultados» deja a la persona sin saber qué mejorar. `fm_ventanas.py` ofrece un diagnóstico.

**Código real** · `radiopases/fm_ventanas.py`

```python
"""Diagnostico para radios FM (equipos portatiles) que
no corrigen el Doppler: 1) ventana de sintonia: en
que tramo de la grabacion el satelite estuvo
realmente dentro del filtro del radio (|desfase|
pequeño); 2) portadoras FM: tramos donde una senal
fuerte "aplasta" el ruido de fondo (silenciamiento
del ruido FM), con su tono fijo si lo tiene. Sirve
para explicar por que no se oyo algo y para no decir
'SIN RESULTADOS' cuando si hubo una senal en el
audio."""
import numpy as np
from scipy.signal import stft
from scipy.ndimage import uniform_filter1d
```

### Primera pregunta: ¿estaba sintonizado?

**Código real** · `radiopases/fm_ventanas.py`

```python
def ventana_sintonia(orbita, ancho_khz=5.0):
    """orbita = tabla de analyze (t, elev, desfase_khz
    cada 30 s). Devuelve [(t0, t1, elev_max)] con
    elevacion > 0 y |desfase| < ancho."""
    if not orbita:
        return []
    t = np.array([r["t"] for r in orbita], float)
    el = np.array([r["elev"] for r in orbita], float)
    de = np.array([r["desfase_khz"] for r in orbita],
        float)
    tt = np.arange(0, t[-1] + 1, 1.0)
    e = np.interp(tt, t, el)
    d = np.interp(tt, t, de)
    ok = (e > 0) & (np.abs(d) < ancho_khz)
    i = np.flatnonzero(np.diff(np.r_[0, ok.astype(int),
            0]))
    out = []
    for a, b in zip(i[::2], i[1::2]):
        if b - a >= 5:
            out.append((float(tt[a]), float(tt[b - 1]),
                  round(float(e[a:b].max()), 1)))
    return out
```

La tabla orbital tiene un punto cada 30 s. `np.interp` **interpola** linealmente a uno por segundo. Después se marcan los segundos en que el satélite estaba arriba **y** su desfase era menor de 5 kHz.

Mira esta línea, una joya pequeña:

```text
 i = flatnonzero(diff([0, ok..., 0]))
```

Al poner ceros en los extremos y restar vecinos, aparecen un cambio al **empezar** y otro al **terminar** cada tramo. Los índices pares son inicios y los impares finales. `zip(i[::2], i[1::2])` los empareja.

**Experimento** · encontrar los tramos sin bucles

```python
import numpy as np
from radiopases.fm_ventanas import (
    ventana_sintonia)

ok = np.array([1, 1, 0, 0, 1, 1, 1, 0, 1])
i = np.flatnonzero(np.diff(np.r_[0, ok, 0]))
print("cambios:", i.tolist())
print("tramos :", list(zip(i[::2].tolist(),
                           i[1::2].tolist())))

tabla = [{"t": t, "elev": 5 + t / 20,
          "desfase_khz": 12 - t / 15}
         for t in range(0, 361, 30)]
for a, b, e in ventana_sintonia(tabla):
    print(f"sintonizado de {a:.0f} a {b:.0f} s"
          f", elevacion hasta {e}")
```

Salida:

```text
cambios: [0, 2, 4, 7, 8, 9]
tramos : [(0, 2), (4, 7), (8, 9)]
sintonizado de 106 a 254 s, elevacion hasta 17.7
```

Cada tramo se expresa como inicio incluido y final **excluido**, igual que las rebanadas.

### Segunda pregunta: ¿había alguna portadora?

**Código real** · `radiopases/fm_ventanas.py`

```python
def episodios(x, min_s=8.0, caida_db=3.0, hueco_s=3.0):
    """Tramos de >= min_s segundos donde la potencia de
    4-8 kHz cae > caida_db bajo su mediana
    (portadora FM presente; el ruido FM sube con la
    frecuencia y desaparece cuando una senal fuerte
    captura el discriminador). No aplica a audio de
    SDR ya filtrado a <3 kHz. Para cada uno busca un
    tono fijo (300-1500 Hz) y sus armonicos. [{t0,
    t1, caida_db, tono_hz, tono_db, armonicos}]"""
    # ventanas de 0,5 s
    f, t, Z = stft(x.astype(np.float32), FS,
        nperseg=FS // 2, noverlap=0, padded=False)
    P = np.abs(Z) ** 2 + 1e-18
    b = (f >= 4000) & (f <= 8000)
    hi = 10 * np.log10(P[b].mean(axis=0))
    ref = np.median(hi)
    # audio sin ruido FM en 4-8 kHz (SDR/CW filtrado): el
    # metodo no sirve
    if ref < -85:
        return []
    ok = uniform_filter1d((hi < ref - caida_db).astype(
          float), 3) > 0.5
    i = np.flatnonzero(np.diff(np.r_[0, ok.astype(int),
            0]))
    tr = [[a, b_] for a, b_ in zip(i[::2], i[1::2])]
    fus = []
    for a, b_ in tr:
        if fus and (a - fus[-1][1]) * 0.5 <= hueco_s:
            fus[-1][1] = b_
        else:
            fus.append([a, b_])
    out = []
    for a, b_ in fus:
        if (b_ - a) * 0.5 < min_s:
            continue
        seg = P[:, a:b_]
        caida = float(ref - hi[a:b_].mean())
        espec = seg.mean(axis=1)
        m = (f >= 300) & (f <= 1500)
        fb = f[m]
        loc = np.convolve(espec[m], np.ones(41) / 41,
            "same")
        k = int(np.argmax(espec[m] / loc))
        ratio = float(espec[m][k] / loc[k])
        f0 = float(fb[k])
        tono = f0 if ratio > 6 else None; arm = 0
        if tono:
            for h in (2, 3, 4, 5):
                mm = (f > tono * h - 40) & (f < tono * h
                    + 40)
                if mm.any():
                    cl = (f > tono * h - 300) & (f < tono
                        * h + 300)
                    if espec[mm].max() / np.median(
                        espec[cl]) > 4:
                        arm += 1
        out.append({"t0": round(a * 0.5, 1),
              "t1": round(b_ * 0.5, 1),
              "caida_db": round(caida, 1),
              "tono_hz": round(tono) if tono else None,
              "tono_db": round(10 * np.log10(ratio),
                1) if tono else None, "armonicos": arm})
    return out
```

### La física que se aprovecha

Un receptor FM sin señal suelta un soplido fuerte, con más energía en los agudos. Cuando llega una portadora intensa, el soplido **baja**. La señal se delata por el silencio que provoca.

La función vigila la banda de 4 a 8 kHz. Si cae más de 3 dB bajo su mediana durante 8 s o más, anota un episodio. Los huecos de hasta 3 s se fusionan. Después busca un tono fijo y sus **armónicos**, los múltiplos de su frecuencia.

La guarda inicial es un ejemplo de saber cuándo callar: si casi no hay ruido en esa banda, el audio ya venía filtrado y el método **no sirve**. Devuelve vacío en vez de resultados sin sentido.

—Fíjate en un detalle —dijo NILO—. La referencia es la mediana de toda la grabación. Si la portadora estuviera presente más de la mitad del tiempo, la mediana sería ya el nivel silencioso.

—¿Consecuencia?

—No vería caída. Es una deducción de la fórmula.

—Bien deducida. Y el informe, ¿afirma que esa portadora es del satélite?

—No. Dice que es una señal en el audio, no necesariamente del satélite.

## Bitácora del capítulo

- Definir lo buscado incluye describir lo que se le parece.
- La prominencia mide cuánto sobresale algo de su entorno.
- La música mide proporciones: se usan logaritmos.
- Relajar un criterio puede compensarse endureciendo otro.
- Todo filtro comete dos clases de error.
- Una máscara entre 0 y 1 no puede crear señal.
- Los umbrales se fijan mirando datos **sin** señal.
- Un método debe reconocer cuándo no es aplicable.
- Explicar un «no» también es un resultado.

### Ejercicios del aprendiz

1. ¿Cuántos semitonos hay entre 440 y 880 Hz? ¿Y entre 880 y 1760?
2. Inventa un sexto impostor y la regla que lo atraparía.

Primera: 12 en ambos casos; la razón es la misma. La segunda es abierta: lo que importa es que pruebes tu regla contra melodías verdaderas, para ver cuántas te cuesta.

## Epílogo del Acto II

—Sé leer morse, revelar imágenes y reconocer un canto —dijo NILO—. Cada vez con más filtros contra mis propias ilusiones.

—Hasta ahora podías mirar y escuchar el resultado. Una persona reconoce una foto. Reconoce una melodía. En el Acto III trabajarás con **bytes**. Una persona no puede reconocer a ojo si veinte bytes vienen del espacio o del azar.

—Entonces, ¿quién lo reconoce?

—La matemática. Si se usa bien. Si se usa mal, te convencerá de cualquier cosa. Mañana volveremos a la noche de la señal dudosa.

---

[← Anterior](07-capitulo-7-la-imagen-escondida-en-el-ruido.md) · [Índice](README.md) · [Siguiente →](09-capitulo-9-el-fantasma-estadistico.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
