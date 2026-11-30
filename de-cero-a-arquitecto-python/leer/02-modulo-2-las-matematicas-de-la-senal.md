[← Anterior](01-modulo-1-las-herramientas-y-python.md) · [Índice](README.md) · [Siguiente →](03-modulo-3-el-tiempo-y-la-orbita.md)

# Módulo 2: Las matemáticas de la señal

## 2.1 El sonido como números

### Concepto intuitivo

Grabar es tomar muchas fotos del voltaje, a intervalos iguales. Cada foto es un número. La lista completa de números es el audio.

### Fundamento

La **frecuencia de muestreo** `fs` dice cuántas muestras hay por segundo. La app trabaja a 48 000. El instante de la muestra `n` es `t = n / fs`.

El **límite de Nyquist** es `fs / 2`: solo se representan bien frecuencias menores. Una mayor se disfraza de otra más baja; ese error se llama **aliasing**.

### Esquema

```text
 voltaje
   |    o o
   |  o     o
   +-o-------o---------o---> tiempo
   |           o     o
   |             o o
     |-| = 1/fs segundos
```

### Código Python

```python
import numpy as np            # numeros

FS = 48000                    # muestras/s

def tono(hz, seg, fs=FS):
    """Una senoide pura."""
    t = np.arange(int(fs*seg)) / fs  # reloj
    return np.sin(2*np.pi*hz*t)      # onda

x = tono(1000, 0.001)         # 1 ms
print("muestras:", len(x))
for n in range(0, 13, 3):     # algunas
    print(n, f"{x[n]:+.3f}")
```

### Traza

```text
muestras: 48
0 +0.000
3 +0.383
6 +0.707
9 +0.924
12 +1.000
```

A 1000 Hz un ciclo dura 1 ms, o sea 48 muestras. En la muestra 12, un cuarto de ciclo, la onda llega a su máximo.

### Reto

Muestrea a 8000 un tono de 7000 Hz y compáralo con uno de 1000 Hz. ¿Qué observas?

### Solución

```python
a = tono(7000, 0.002, fs=8000)  # alto
b = tono(1000, 0.002, fs=8000)  # bajo
# son iguales pero invertidos
print(np.allclose(a, -b))
```

Salida:

```text
True
```

Con esos números no hay forma de distinguirlos. Por eso se filtra **antes** de bajar la frecuencia de muestreo.

## 2.2 NumPy: operar en bloque

### Concepto intuitivo

En lugar de sumar número por número, NumPy aplica una operación a toda la fila de una vez.

### Fundamento

Un **arreglo** de NumPy guarda números del mismo tipo, juntos en memoria. Las operaciones se ejecutan en código compilado. Esto se llama **vectorizar**.

Una comparación produce un arreglo de verdaderos y falsos. Sirve como **máscara** para elegir elementos.

### Esquema

```text
 x          [ 1  -4   3  -2 ]
 abs(x)     [ 1   4   3   2 ]
 abs(x) > 2 [ F   V   V   F ]
 x[mascara] [    -4   3     ]
```

### Código Python

```python
import numpy as np

x = np.array([0.1, -0.9995, 0.5, 1.0])

print("abs    ", np.abs(x))      # todo
alto = np.abs(x) > 0.999         # mascara
print("mascara", alto)
print("cuantas", int(alto.sum()))  # V = 1
print("elegidas", x[alto])
print("diff   ", np.diff([2, 5, 11]))
```

### Traza

```text
abs     [0.1    0.9995 0.5    1.    ]
mascara [False  True False  True]
cuantas 2
elegidas [-0.9995  1.    ]
diff    [3 6]
```

Contar las muestras que tocan el máximo revela una grabación **recortada**. La app lo hace en `audio.niveles`. `np.diff` resta cada elemento del siguiente.

### Reto

Sin bucles, marca dónde la señal cruza de negativo a positivo.

### Solución

```python
y = np.array([-2, -1, 1, 2, -3, 4])
neg = y < 0                    # signos
# antes negativo y ahora no
cruce = neg[:-1] & ~neg[1:]
print(np.flatnonzero(cruce) + 1)
```

Salida:

```text
[2 5]
```

## 2.3 Decibelios, pico y RMS

### Concepto intuitivo

Entre una señal débil y una fuerte hay diferencias enormes. El decibelio comprime esa escala: cuenta **multiplicaciones** como si fueran sumas.

### Fundamento

Para amplitudes: `dB = 20 * log10(a / ref)`. Para potencias: `10 * log10(p / ref)`. En audio digital la referencia es el máximo, 1.0, y se escribe **dBFS**. Todo queda en cero o por debajo.

El **RMS** es la raíz del promedio de los cuadrados. Mide la fuerza sostenida, no un instante.

### Esquema

```text
 amplitud   1.0    0.5    0.1    0.01
             |      |      |      |
 dBFS        0     -6     -20    -40
```

### Código Python

```python
import numpy as np

def dbfs(a):
    return 20*np.log10(a + 1e-12)  # sin log 0

def niveles(x):
    pico = np.abs(x).max()          # maximo
    rms = np.sqrt(np.mean(x*x))     # sostenido
    return (round(float(dbfs(pico)), 1),
            round(float(dbfs(rms)), 1))

t = np.arange(48000) / 48000        # 1 s
for amp in (1.0, 0.5, 0.1):         # tres
    x = amp*np.sin(2*np.pi*440*t)
    print(amp, niveles(x))
```

### Traza

```text
1.0 (0.0, -3.0)
0.5 (-6.0, -9.0)
0.1 (-20.0, -23.0)
```

En una senoide el RMS queda 3 dB bajo el pico. El `1e-12` evita el logaritmo de cero. La app informa estos valores de cada grabación.

### Reto

¿Cuántas veces más potencia son 3 dB? ¿Y 10 dB?

### Solución

```python
for db in (3, 10, 20):           # casos
    veces = 10 ** (db / 10)      # inversa
    print(db, "dB ->", round(veces, 1))
```

Salida:

```text
3 dB -> 2.0
10 dB -> 10.0
20 dB -> 100.0
```

## 2.4 Frecuencias escondidas: la FFT

### Concepto intuitivo

Un acorde suena como una sola cosa, pero está hecho de notas. La **transformada de Fourier** las separa.

### Fundamento

Compara la señal con senos y cosenos de muchas frecuencias y mide el parecido. La **FFT** es la forma rápida de hacerlo.

Con `N` muestras, las casillas quedan separadas `fs / N` hertzios. Más tiempo de señal da más detalle en frecuencia. La **ventana** de Hann suaviza los bordes para que una frecuencia no se derrame sobre las vecinas.

### Esquema

```text
 en el tiempo        en frecuencia
 ~^v^~^v^~      |        |
  (mezcla)  --> |        |      |
                +--------+------+---> Hz
                       500    1500
```

### Código Python

```python
import numpy as np
FS = 8000
t = np.arange(FS) / FS               # 1 s
x = (np.sin(2*np.pi*500*t)           # fuerte
     + 0.3*np.sin(2*np.pi*1500*t))   # debil

X = np.fft.rfft(x*np.hanning(len(x)))
mag = np.abs(X)                      # tamano
f = np.fft.rfftfreq(len(x), 1/FS)    # eje Hz

mag = mag / mag.max()                # a 1.0
for k in np.flatnonzero(mag > 0.2):  # picos
    if mag[k-1] <= mag[k] > mag[k+1]:
        print(f"{f[k]:6.0f} Hz {mag[k]:.2f}")
```

### Traza

```text
   500 Hz 1.00
  1500 Hz 0.30
```

Los dos tonos aparecen con su proporción: el segundo mide 0,3 del primero.

### Reto

Con `fs = 48000` y ventanas de 8192 muestras, ¿cuántos hertzios separan dos casillas y cuánto dura la ventana?

### Solución

```python
N, fs = 8192, 48000            # datos
print(round(fs / N, 2), "Hz")  # detalle
print(round(N / fs, 3), "s")   # duracion
```

Salida:

```text
5.86 Hz
0.171 s
```

Son los números del buscador de tonos de `cw.detectar`: buen detalle en frecuencia a cambio de poco detalle en el tiempo.

## 2.5 El espectrograma

### Concepto intuitivo

Una sola FFT dice qué frecuencias hubo, pero no cuándo. Si cortas el audio en trozos y haces una FFT de cada uno, obtienes un mapa de frecuencia contra tiempo.

### Fundamento

Cada trozo se llama **cuadro**. El **salto** es cuánto avanzas entre cuadros; si es menor que el cuadro, se solapan. Existe un compromiso: cuadro largo, buena frecuencia; cuadro corto, buen tiempo.

### Esquema

```text
 audio  [-------------------------]
 cuadro [-----]
           [-----]      cada uno -> FFT
              [-----]
 Hz ^   ##
    |        ####
    |  ..          ##
    +------------------> tiempo
```

### Código Python

```python
import numpy as np
FS = 8000

def pico_por_cuadro(x, n=1024, salto=1024):
    """Frecuencia dominante de cada cuadro."""
    f = np.fft.rfftfreq(n, 1/FS)    # eje
    w = np.hanning(n)               # ventana
    out = []
    for a in range(0, len(x)-n+1, salto):
        mag = np.abs(np.fft.rfft(x[a:a+n]*w))
        out.append(f[mag.argmax()])  # el mayor
    return np.array(out)

t = np.arange(1024*2) / FS          # trozo
x = np.concatenate([np.sin(2*np.pi*h*t)
                    for h in (500, 750, 1000)])
for k, hz in enumerate(pico_por_cuadro(x)):
    print(f"cuadro {k}: {hz:6.1f} Hz")
```

### Traza

```text
cuadro 0:  500.0 Hz
cuadro 1:  500.0 Hz
cuadro 2:  750.0 Hz
cuadro 3:  750.0 Hz
cuadro 4: 1000.0 Hz
cuadro 5: 1000.0 Hz
```

Esta idea es la base de casi todos los buscadores de la app: CW, melodías y portadoras empiezan en un espectrograma.

### Reto

Usa un salto de la mitad del cuadro. ¿Cuántos cuadros salen?

### Solución

```python
r = pico_por_cuadro(x, salto=512)  # solapa
print(len(r), "cuadros")           # mas
```

Salida:

```text
11 cuadros
```

## 2.6 Filtros: dejar pasar lo útil

### Concepto intuitivo

Un filtro es un colador de frecuencias. Un **paso banda** deja pasar una franja y apaga el resto.

### Fundamento

La app usa filtros **Butterworth**, de respuesta plana dentro de la banda. El **orden** controla lo empinado del borde.

`sosfiltfilt` filtra hacia delante y hacia atrás. Así la señal no se retrasa: las marcas de tiempo siguen en su sitio. Esto solo se puede hacer con una grabación completa, no en directo.

### Esquema

```text
 ganancia
  1 |        +--------+
    |       /          \
    |      /            \
  0 +-----+--------------+------> Hz
        1000            2600
```

### Código Python

```python
import numpy as np
from scipy.signal import butter, sosfiltfilt
FS = 48000

# banda del audio de una imagen SSTV
SOS = butter(6, [1000, 2600], btype="band",
             fs=FS, output="sos")

def amplitud_tras_filtrar(hz):
    t = np.arange(FS) / FS          # 1 s
    y = sosfiltfilt(SOS, np.sin(2*np.pi*hz*t))
    return np.abs(y[4800:-4800]).max()

for hz in (300, 1000, 1900, 2600, 6000):
    a = amplitud_tras_filtrar(hz)   # salida
    barra = "#" * int(round(a*20))  # dibujo
    print(f"{hz:5} {a:.2f} {barra}")
```

### Traza

```text
  300 0.00 
 1000 0.50 ##########
 1900 1.00 ####################
 2600 0.50 ##########
 6000 0.00 
```

En los bordes la amplitud queda cerca de la mitad, porque el filtro pasa dos veces. Se recortan los extremos porque ahí el filtro todavía se acomoda.

### Reto

Crea un filtro estrecho de más o menos 18 Hz alrededor de 700 Hz y prueba 700 y 775 Hz.

### Solución

```python
CW = butter(4, [682, 718], "band",  # 700+-18
            fs=FS, output="sos")
t = np.arange(FS) / FS              # tiempo
for hz in (700, 775):               # dos
    y = sosfiltfilt(CW, np.sin(2*np.pi*hz*t))
    print(hz, round(np.abs(y[9600:-9600]
                           ).max(), 3))
```

Salida:

```text
700 1.0
775 0.0
```

La app usa justo esa idea: filtra el tono morse y mide el ruido a 75 Hz de distancia (`cw.compuerta`).

## 2.7 Envolvente y número complejo

### Concepto intuitivo

Un pitido que se enciende y apaga es una onda rápida dentro de un contorno lento. Ese contorno es la **envolvente**.

### Fundamento

Un número complejo `a + bj` es un punto en un plano: tiene **tamaño** y **ángulo**. La **transformada de Hilbert** crea la parte que falta y convierte la señal en una flecha que gira.

El tamaño de la flecha es la envolvente. Su ángulo es la **fase**.

### Esquema

```text
     parte imaginaria
          ^     /  <- flecha
          |    / tamano = envolvente
          |   /
          |  / ) angulo = fase
          +-------------> parte real
```

### Código Python

```python
import numpy as np
from scipy.signal import hilbert
FS = 8000
t = np.arange(FS) / FS            # 1 s
llave = ((t % 0.5) < 0.25)        # on/off
x = llave * np.sin(2*np.pi*600*t) # pitidos

env = np.abs(hilbert(x))          # contorno

for seg in (0.10, 0.35, 0.60, 0.85):
    i = int(seg*FS)               # muestra
    v = env[i-80:i+80].mean()     # 20 ms
    print(f"{seg:.2f} s  {v:.2f}",
          "ON" if v > 0.5 else "off")
```

### Traza

```text
0.10 s  1.00 ON
0.35 s  0.00 off
0.60 s  1.00 ON
0.85 s  0.00 off
```

Con la envolvente ya no importa la onda de 600 Hz: solo si está encendida. Ahí empieza el decodificador de morse.

### Reto

Muestra tamaño y ángulo, en grados, del complejo `3 + 4j`.

### Solución

```python
z = 3 + 4j                          # punto
print(abs(z))                       # tamano
print(round(float(np.degrees(
    np.angle(z))), 1))              # angulo
```

Salida:

```text
5.0
53.1
```

## 2.8 IQ: la señal completa del SDR

### Concepto intuitivo

Un receptor SDR puede entregar dos señales a la vez, **I** y **Q**. Juntas forman una flecha compleja que gira. El sentido del giro dice si la señal está por encima o por debajo del centro.

### Fundamento

Cada muestra es `z = I + jQ`. Multiplicar por una flecha que gira, `exp(-2πj·f·t)`, **desplaza** todas las frecuencias en `-f`. Esto se llama **mezclar** y sirve para sintonizar por software.

El audio de un radio FM ya perdió información. Por eso los satélites de datos de la app exigen el archivo IQ.

### Esquema

```text
   antes                  despues de mezclar
        |       |                 |
 -------+-------|----     --------|--------
        0     +2000               0
              senal             senal
```

### Código Python

```python
import numpy as np
FS = 48000
n = 4800                           # 0,1 s
t = np.arange(n) / FS

def donde(z):
    """Frecuencia con signo del pico."""
    mag = np.abs(np.fft.fft(z))     # fuerza
    f = np.fft.fftfreq(len(z), 1/FS)
    return float(f[mag.argmax()])   # pico

z = np.exp(2j*np.pi*(-3000)*t)     # abajo
print("llega en ", donde(z))

lo = np.exp(-2j*np.pi*(-3000)*t)   # mezcla
print("centrada ", donde(z*lo))

real = z.real                      # solo I
print("solo I   ", abs(donde(real)))
```

### Traza

```text
llega en  -3000.0
centrada  0.0
solo I    3000.0
```

Con una sola de las dos partes no se sabe si estaba en +3000 o en −3000. Con I y Q sí.

### Reto

Desplaza la señal original para que quede en +700 Hz, el tono cómodo para oír morse.

### Solución

```python
delta = 700 - (-3000)           # salto
w = np.exp(2j*np.pi*delta*t)    # giro
print(donde(z*w))               # destino
```

Salida:

```text
700.0
```

## 2.9 Escuchar FM: la frecuencia instantánea

### Concepto intuitivo

En FM el mensaje viaja en la velocidad de giro de la flecha. Para recuperarlo, mide cuánto gira entre una muestra y la siguiente.

### Fundamento

Si `z[n]` es la muestra actual, el ángulo de `z[n] * conj(z[n-1])` es el giro en un paso. En hertzios: `f = giro * fs / (2π)`.

Este **discriminador** de dos líneas está en el decodificador de 9600 baudios de la app (`kostka.decodificar_g3ruh`) y, con ponderación por potencia, en `sstv.frecuencia_instantanea`.

### Esquema

```text
 muestra n-1      muestra n
     \               |
      \      -->     |     giro = angulo
       o             o     entre flechas
 giro grande = frecuencia alta
```

### Código Python

```python
import numpy as np
FS = 48000

def discriminador(z):
    giro = np.angle(z[1:]*np.conj(z[:-1]))
    return giro * FS / (2*np.pi)    # en Hz

# mensaje: tres frecuencias seguidas
msg = np.repeat([1200.0, 1500.0, 2300.0], 480)
fase = 2*np.pi*np.cumsum(msg)/FS    # integrar
z = np.exp(1j*fase)                 # FM

f = discriminador(z)                # recupera
for k in range(3):                  # tramos
    print(round(float(np.median(
        f[k*480:(k+1)*480-1]))), "Hz")
```

### Traza

```text
1200 Hz
1500 Hz
2300 Hz
```

Modular fue **acumular** la frecuencia para obtener fase. Demodular es la operación inversa: **restar** fases vecinas.

### Reto

Cuando la señal casi desaparece, el discriminador suelta valores disparatados. Simula veinte chasquidos y compara la mediana con el promedio.

### Solución

```python
d = discriminador(z)[:479].copy()  # 1200
d[::24] = 20000                    # saltos
print("mediana ", round(float(
    np.median(d))))                # robusta
print("promedio", round(float(
    d.mean())))                    # fragil
```

Salida:

```text
mediana  1200
promedio 1985
```

La mediana ignora unos pocos valores extremos; el promedio se deja arrastrar. No es mejor en todos los casos: depende del tipo de ruido. La app, por su parte, pondera por potencia para dar menos voz a los instantes dudosos.

---

[← Anterior](01-modulo-1-las-herramientas-y-python.md) · [Índice](README.md) · [Siguiente →](03-modulo-3-el-tiempo-y-la-orbita.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
