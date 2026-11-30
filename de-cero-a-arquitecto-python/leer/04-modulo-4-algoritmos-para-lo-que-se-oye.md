[← Anterior](03-modulo-3-el-tiempo-y-la-orbita.md) · [Índice](README.md) · [Siguiente →](05-modulo-5-algoritmos-para-los-bits.md)

# Módulo 4: Algoritmos para lo que se oye

## 4.1 Morse: una tabla y dos duraciones

### Concepto intuitivo

El morse es un tono que se enciende y se apaga. Las marcas cortas son puntos, las largas son rayas y los silencios separan letras y palabras.

### Fundamento

Todo se mide en **unidades**. Punto: 1. Raya: 3. Silencio dentro de una letra: 1. Entre letras: 3. Entre palabras: 7.

Un diccionario traduce el patrón a letra. En la práctica las duraciones no son exactas, así que se decide con **umbrales** intermedios.

### Esquema

```text
 letra A:   punto  hueco  raya
            ##     __     ######
 unidades    1      1       3
```

### Código Python

```python
MORSE = {".": "E", "-": "T", "..": "I",
         ".-": "A", "-.": "N", "...": "S",
         "---": "O", "-.-": "K",
         "-..": "D", "..-": "U"}
# diccionario al reves: letra -> patron
INVERSA = {v: k for k, v in MORSE.items()}

def a_marcas(texto, u=0.06):
    """Pares (inicio, duracion)."""
    t, marcas = 0.0, []
    for palabra in texto.split():
        for letra in palabra:    # letras
            for s in INVERSA[letra]:
                d = u if s == "." else 3*u
                marcas.append((t, d))
                t += d + u       # hueco 1
            t += 2*u             # total 3
        t += 4*u                 # total 7
    return marcas

for t, d in a_marcas("SOS"):
    print(f"{t:4.2f}  {d:4.2f}")
```

### Traza

```text
0.00  0.06
0.12  0.06
0.24  0.06
0.48  0.18
0.72  0.18
0.96  0.18
1.32  0.06
1.44  0.06
1.56  0.06
```

Tres marcas cortas, tres largas y tres cortas. Fabricar la señal primero te da un caso de prueba con respuesta conocida.

### Reto

Calcula la velocidad en palabras por minuto si la unidad dura 0,06 s. La regla es `1.2 / unidad`.

### Solución

```python
u = 0.06                       # segundos
print(round(1.2 / u), "ppm")   # velocidad
```

Salida:

```text
20 ppm
```

## 4.2 Encendido o apagado

### Concepto intuitivo

La envolvente sube y baja. Para convertirla en marcas hay que trazar una raya: arriba es encendido.

### Fundamento

Con un solo umbral, el ruido hace parpadear la decisión. La **histéresis** usa dos: para encender hay que superar el alto; para apagar hay que caer bajo el bajo. Es lo que hace un termostato.

La app usa un umbral **local**, porque la señal se desvanece, y rellena huecos muy cortos.

### Esquema

```text
 nivel      /\_/\
 alto  ----/-----\-------- enciende
 bajo  ---/-------\------- apaga
         /         \___
 estado  000111111110000
```

### Código Python

```python
def un_umbral(env, th):
    return [v > th for v in env]

def histeresis(env, alto, bajo):
    estado, out = False, []
    for v in env:
        if not estado and v > alto:
            estado = True        # enciende
        elif estado and v < bajo:
            estado = False       # apaga
        out.append(estado)
    return out

def dibuja(b):                   # texto
    return "".join(
        "#" if x else "." for x in b)

env = [1, 2, 6, 4, 6, 4, 7, 6, 2, 1, 5, 1]
print(dibuja(un_umbral(env, 5)))
print(dibuja(histeresis(env, 5, 3)))
```

### Traza

```text
..#.#.##....
..######....
```

Con un solo umbral, una marca se rompe en pedazos. Con histéresis queda entera. El pico aislado del final no supera el umbral alto.

### Reto

Convierte la lista de estados en marcas `(inicio, largo)`.

### Solución

```python
def tramos(b):
    out, ini = [], None
    for i, x in enumerate(b + [False]):
        if x and ini is None:
            ini = i                  # sube
        elif not x and ini is not None:
            out.append((ini, i-ini)) # baja
            ini = None
    return out

print(tramos(histeresis(env, 5, 3)))
```

Salida:

```text
[(2, 6)]
```

Añadir un `False` al final garantiza que la última marca se cierre.

## 4.3 De las marcas al texto

### Concepto intuitivo

No sabemos a qué velocidad transmiten. Hay que **aprender la unidad** de la propia señal.

### Fundamento

La **mediana** de las marcas cortas es una buena unidad, y resiste valores raros. Después, una marca menor de 1,8 unidades es punto. Un hueco mayor de 2,2 separa letras y mayor de 5,5 separa palabras. Son los cortes de `cw.leer_morse`.

Un lector siempre produce algún texto, incluso con ruido. Por eso la app calcula una **confianza** y castiga los textos hechos casi solo de E, T e I, que es lo que suele salir del ruido.

### Esquema

```text
 duraciones -> unidad (mediana corta)
                  |
        d < 1.8u ?  punto : raya
        hueco > 2.2u ? fin de letra
        hueco > 5.5u ? fin de palabra
```

### Código Python

```python
import numpy as np

MORSE = {".": "E", "-": "T", "...": "S",
         "---": "O", ".-": "A", "..": "I",
         "-.": "N", "-.-": "K"}

def leer(marcas):
    dur = np.array([d for _, d in marcas])
    cortas = dur[dur <= np.percentile(dur, 60)]
    u = float(np.median(cortas))     # aprende
    texto, letra = "", ""
    for i, (t, d) in enumerate(marcas):
        letra += "." if d/u < 1.8 else "-"
        sig = (marcas[i+1][0] - (t+d))/u \
            if i+1 < len(marcas) else 99  # fin
        if sig > 2.2:                # letra
            texto += MORSE.get(letra, "?")
            letra = ""
            if 5.5 < sig < 99:       # palabra
                texto += " "
    return texto, round(u, 3)

def senal(patron, u):
    """patron: letras separadas por /"""
    t, out = 0.0, []
    for letra in patron.split("/"):
        for s in letra:       # cada signo
            d = u if s == "." else 3*u
            out.append((t, d)); t += d + u
        t += 2*u                     # letras
    return out

limpia = senal(".../---/...", 0.08)
rng = np.random.default_rng(7)       # azar
sucia = [(t, d*rng.uniform(.8, 1.2))
         for t, d in limpia]         # +-20 %
print(leer(limpia))
print(leer(sucia)[0])
```

### Traza

```text
('SOS', 0.08)
SOS
```

El lector aprendió la unidad sin que se la dijéramos y toleró un 20 % de variación en las marcas.

### Reto

Escribe una medida de sospecha: la fracción de letras que son E, T o I.

### Solución

```python
def sospecha(texto):
    ls = [c for c in texto if c not in " ?"]
    # fraccion de letras tipicas del ruido
    return sum(c in "ETI" for c in ls) / max(
        len(ls), 1)               # sin 0

for s in ("SOS", "EITEET"):       # dos casos
    print(s, round(sospecha(s), 2))
```

Salida:

```text
SOS 0.0
EITEET 1.0
```

Toda lectura automática de morse en la app es **tentativa**. Se confirma de oído.

## 4.4 Decidir por votación

### Concepto intuitivo

Cuando una señal débil se lee con ajustes distintos, cada lectura falla en un sitio diferente. Lo que se repite merece más confianza.

### Fundamento

La app lee la baliza de KOSTKA con 16 combinaciones: 4 anchos de filtro y 4 umbrales. Cada campo se acepta si tiene **2 votos o más** y **el doble** que el segundo. Si no, no se informa.

Las lecturas comparten la misma grabación, así que no son testigos independientes. La votación mide **estabilidad**, no verdad.

### Esquema

```text
 audio --> filtro 1 + umbral a --> "T=18"
       --> filtro 1 + umbral b --> "T=18"
       --> filtro 2 + umbral a --> "T=13"
                  ...
             votos: 18 gana si
             votos >= 2 y >= 2 x segundo
```

### Código Python

```python
from collections import Counter

def votar(lecturas):
    c = Counter(v for v in lecturas
                if v is not None)    # validas
    if not c:
        return None, "sin lecturas"
    orden = c.most_common()          # ranking
    valor, n = orden[0]
    segundo = (orden[1][1]
               if len(orden) > 1 else 0)
    detalle = f"{n} de {len(lecturas)}"
    if n >= 2 and n >= 2*segundo:
        return valor, detalle        # firme
    return None, "dudoso " + detalle

print(votar([18, 18, 18, 13, None, 18]))
print(votar([18, 13, 18, 13, 13, 18]))
print(votar([7, None, None]))
print(votar([None, None]))
```

### Traza

```text
(18, '4 de 6')
(None, 'dudoso 3 de 6')
(None, 'dudoso 1 de 3')
(None, 'sin lecturas')
```

El segundo caso empata y no se informa nada. Decir «no lo sé» es una respuesta válida de un algoritmo.

### Reto

Genera las 16 combinaciones de ajustes con una comprensión doble.

### Solución

```python
AJUSTES = [(bw, k)
           for bw in (35, 45, 60, 80)  # Hz
           for k in (.25, .32, .4, .5)]
print(len(AJUSTES), AJUSTES[:2])       # 4x4
```

Salida:

```text
16 [(35, 0.25), (35, 0.32)]
```

Es la misma lista `AJUSTES` de `kostka.py`.

## 4.5 Un tono que se mueve: Viterbi

### Concepto intuitivo

Si el radio no sigue el Doppler, el tono morse se desliza por el audio. Hay que seguir su rastro en el espectrograma sin saltar a cada chispazo de ruido.

### Fundamento

Elegir el máximo de cada instante salta con el ruido. El **algoritmo de Viterbi** busca la **trayectoria completa** con mayor puntaje: suma energía y cobra una multa por cada salto de frecuencia.

Es **programación dinámica**: para cada casilla guarda solo el mejor camino que llega a ella y de dónde vino. Al final recorre las huellas hacia atrás.

### Esquema

```text
 frecuencia
   4  .  .  .  .  9 <- chispazo falso
   3  .  .  .  5  .
   2  .  .  5  .  .   camino elegido:
   1  .  5  .  .  .   sube de a uno
   0  5  .  .  .  .
      0  1  2  3  4  tiempo
```

### Código Python

```python
def viterbi(E, salto=1, multa=1.0):
    """E[t][f] = energia. Devuelve ruta."""
    nf = len(E[0])
    mejor = list(E[0])           # puntaje
    huellas = []
    for fila in E[1:]:
        nuevo, atras = [], []
        for f in range(nf):
            vec = range(max(0, f-salto),
                        min(nf, f+salto+1))
            g = max(vec, key=lambda j:  # cerca
                    mejor[j] - multa*abs(f-j))
            nuevo.append(fila[f] + mejor[g]
                         - multa*abs(f-g))
            atras.append(g)      # huella
        mejor = nuevo
        huellas.append(atras)
    f = max(range(nf), key=mejor.__getitem__)
    ruta = [f]
    for atras in reversed(huellas):  # atras
        f = atras[f]             # retrocede
        ruta.append(f)
    return ruta[::-1]

# tono que sube, con un chispazo en t=2
E = [[0]*6 for _ in range(6)]
for t in range(6):
    E[t][t] = 5                  # senal
E[2][5] = 9                      # ruido

print("maximo:", [max(range(6),
      key=fila.__getitem__) for fila in E])
print("ruta  :", viterbi(E))
```

### Traza

```text
maximo: [0, 1, 5, 3, 4, 5]
ruta  : [0, 1, 2, 3, 4, 5]
```

El máximo por instante cayó en la trampa. La ruta no pudo saltar tres casillas en un paso, así que ignoró el chispazo.

### Reto

¿Qué pasa si permites saltos grandes y sin multa?

### Solución

```python
# sin restricciones vuelve a ser el maximo
print(viterbi(E, salto=5, multa=0.0))
```

Salida:

```text
[0, 1, 5, 3, 4, 5]
```

La restricción **es** el conocimiento: un satélite cambia de frecuencia poco a poco. La app aplica esta idea en `cwglide.py`.

## 4.6 SSTV: plegar el tiempo

### Concepto intuitivo

Una imagen SSTV llega línea por línea. Cada línea empieza con un pulso. Si el pulso se repite cada 150 ms, superponer todos los periodos lo hace sobresalir.

### Fundamento

El modo **Robot 36** usa 240 líneas de 150 ms. El pulso de sincronismo es un tono de 1200 Hz.

**Plegar** es calcular la fase `t % P` de cada instante y promediar por fase. El pulso real cae siempre en la misma casilla; el ruido se reparte. Se mide cuánto sobresale el pico con un **puntaje z**: pico menos media, dividido por la desviación.

### Esquema

```text
 periodo 1  ..#.......
 periodo 2  ......#...   ruido: al azar
 periodo 3  ..#.......
 periodo 4  ..#.......
            ----------
 suma       ..^....... <- sincronismo
```

### Código Python

```python
import numpy as np
rng = np.random.default_rng(3)
FS, P = 1000, 0.150            # simulado

def plegar(marcas, periodo, celdas=30):
    t = np.arange(len(marcas)) / FS
    fase = ((t % periodo)/periodo
            * celdas).astype(int)
    suma = np.bincount(fase, weights=marcas,
                       minlength=celdas)
    veces = np.bincount(fase,
                        minlength=celdas)  # n
    perfil = suma / np.maximum(veces, 1)
    z = (perfil.max()-perfil.mean()) \
        / (perfil.std() + 1e-9)
    return float(z), int(perfil.argmax())

ruido = (rng.random(6000) < 0.10) * 1.0
senal = ruido.copy()
for k in range(40):            # 40 lineas
    a = 60 + k*150             # desfase
    senal[a:a+9] = 1           # 9 ms

for nombre, m in (("ruido", ruido),
                  ("senal", senal)):
    z, celda = plegar(m, P)
    print(nombre, round(z, 1), celda)
z, _ = plegar(senal, 0.1530)   # periodo mal
print("mal P", round(z, 1))
```

### Traza

```text
ruido 2.7 17
senal 4.3 12
mal P 1.5
```

Con el periodo correcto el pico es evidente. Con un error del 2 % los pulsos se desparraman y el pico se hunde. Por eso `sstv.py` prueba varios periodos y se queda con el mejor.

### Reto

Busca el periodo correcto probando de 148 a 152 ms en pasos de 0,5.

### Solución

```python
periodos = [p/1000 for p in
            np.arange(148, 152.1, 0.5)]
mejor = max(periodos,           # el de
            key=lambda p: plegar(senal, p)[0])
print(round(mejor*1000, 1), "ms")
```

Salida:

```text
150.0 ms
```

El umbral de la app se fijó comparando el puntaje del ruido con el de señales SSTV. Los puntajes de este ejemplo no son comparables con los de la app.

## 4.7 SSTV: del tono al color

### Concepto intuitivo

Dentro de cada línea, el brillo viaja como frecuencia: tono grave es oscuro, tono agudo es claro. El color llega separado del brillo.

### Fundamento

1500 Hz es negro y 2300 Hz es blanco: la conversión es una **regla de tres** con recorte.

La imagen usa luminancia `Y` y dos diferencias de color, `R−Y` y `B−Y`. Robot 36 envía una sola de ellas en cada línea y se toma la otra de la vecina.

### Esquema

```text
 Hz    1500 -------- 1900 -------- 2300
 nivel    0 -------- 127.5 ------- 255
        negro        gris        blanco
```

### Código Python

```python
def recortar(v):
    return int(round(min(255, max(0, v))))

def nivel(hz):
    return min(255.0, max(
        0.0, (hz - 1500) / 800 * 255))

def rgb(y, ry, by):
    cr, cb = ry - 128, by - 128   # centrar
    r = y + 1.402*cr
    g = y - 0.344*cb - 0.714*cr
    b = y + 1.772*cb
    return tuple(map(recortar, (r, g, b)))

for hz in (1400, 1500, 1900, 2300):
    print(hz, "Hz ->", round(nivel(hz)))

print(rgb(128, 128, 128))         # gris
print(rgb(100, 200, 128))         # rojizo
```

### Traza

```text
1400 Hz -> 0
1500 Hz -> 0
1900 Hz -> 128
2300 Hz -> 255
(128, 128, 128)
(201, 49, 100)
```

Con las dos diferencias en 128, que es su cero, queda gris. Son los coeficientes que aplica `sstv.decodificar_tramo`.

### Reto

Escribe una función que reduzca 12 frecuencias a 3 puntos de imagen promediando por tramos.

### Solución

```python
import numpy as np
fi = np.array([1500]*4 + [1900]*4
              + [2300]*4)        # linea
puntos = fi.reshape(3, 4).mean(axis=1)
print([round(nivel(f)) for f in puntos])
```

Salida:

```text
[0, 128, 255]
```

La app conserva siempre una imagen **original**. Las versiones reparadas o mejoradas rellenan datos y sirven para mirar, no como prueba.

## 4.8 Melodías: de frecuencias a notas

### Concepto intuitivo

Algunos satélites transmiten una melodía. Para reconocerla hay que pasar de «frecuencia en cada instante» a «lista de notas».

### Fundamento

La música es **logarítmica**: subir una octava es doblar la frecuencia. La distancia en semitonos es `12 * log2(f2 / f1)`.

Una **nota** es un tramo con casi la misma altura que dura lo suficiente. Las notas cercanas en el tiempo forman un **grupo**. Recorrer la lista una vez basta para ambos pasos.

### Esquema

```text
 Hz  |       ____
     |  ____      ____
     | /              ____
     +-----------------------> tiempo
       nota1 nota2 nota3 nota4
       |------ un grupo -----|
```

### Código Python

```python
import math

NOMBRES = ["DO", "DO#", "RE", "RE#", "MI",
           "FA", "FA#", "SOL", "SOL#",
           "LA", "LA#", "SI"]

def nombre(hz):
    n = round(12*math.log2(hz/440)) + 57
    return NOMBRES[n % 12] + str(n // 12)

def notas(cuadros, paso=0.1, minimo=0.2):
    out, i = [], 0
    while i < len(cuadros):
        j = i                        # extiende
        while (j+1 < len(cuadros) and abs(
               12*math.log2(cuadros[j+1]
                    / cuadros[i])) < .5):
            j += 1
        dur = (j-i+1) * paso         # largo
        if dur >= minimo - 1e-9:     # dura
            out.append((nombre(cuadros[i]),
                        round(dur, 1)))
        i = j + 1
    return out

pista = ([494]*4 + [495]*1 + [523]*3
         + [900] + [587]*5)          # pico
for n in notas(pista):
    print(n)
```

### Traza

```text
('SI4', 0.5)
('DO5', 0.3)
('RE5', 0.5)
```

El valor suelto de 900 Hz duró demasiado poco y se descartó. La medida es relativa a la primera frecuencia de la nota, así que las pequeñas variaciones se absorben.

### Reto

Separa en grupos las notas con comienzo en 0, 0,5, 1,1, 6,0 y 6,4 segundos, con silencio máximo de 2 s.

### Solución

```python
def agrupar(inicios, hueco=2.0):
    grupos = [[inicios[0]]]         # abre
    for t in inicios[1:]:           # resto
        if t - grupos[-1][-1] > hueco:
            grupos.append([])       # nuevo
        grupos[-1].append(t)
    return grupos

print(agrupar([0, .5, 1.1, 6.0, 6.4]))
```

Salida:

```text
[[0, 0.5, 1.1], [6.0, 6.4]]
```

## 4.9 Rechazar falsas melodías

### Concepto intuitivo

Encontrar candidatos es fácil. Lo difícil es descartar los que **se parecen** a lo buscado y son otra cosa.

### Fundamento

Cada regla nació de un impostor real: una portadora que deriva, un barrido por corrección Doppler, un tono que parpadea y los escalones de un software que corrige cada 2 segundos. La app llegó a anunciar tres melodías que eran esos escalones.

La aritmética **modular** los delata: si muchas notas empiezan en la misma fase de un ciclo de 2 s, es una máquina.

### Esquema

```text
 candidato
   |-- recorre < 4.5 semitonos?  fuera
   |-- casi siempre sube o baja? fuera
   |-- una altura domina (60%)?  fuera
   |-- inicios cada 2 s justos?  fuera
   v
 melodia
```

### Código Python

```python
import math

def artefacto(notas):
    """notas: pares (inicio_s, hz)."""
    hz = [h for _, h in notas]
    n = len(hz)
    if 12*math.log2(max(hz)/min(hz)) < 4.5:  #1
        return "rango pequeno"
    pasos = [1 if b > a else -1
             for a, b in zip(hz, hz[1:])
             if a != b]
    if len(pasos) >= 3 and \
            abs(sum(pasos)) >= .8*len(pasos):
        return "barrido"
    # regla 3: una altura domina
    if n >= 6 and max(map(hz.count, hz)) \
            >= 0.6*n:
        return "una sola altura"
    fases = [t % 2.0 for t, _ in notas]
    if n >= 8 and max(sum(abs(f-g) < .1
        for g in fases) for f in fases) >= 5:
        return "escalones"
    return "parece melodia"    # paso todo

def prueba(hzs, cada):
    return artefacto(
        [(i*cada, h)
         for i, h in enumerate(hzs)])

print(prueba([700, 705, 710, 712], .4))
print(prueba([500, 560, 640, 720, 800], .4))
print(prueba([400]*5 + [600, 400], .37))
print(prueba([400, 600, 450, 650]*2, 2.0))
print(prueba([494, 494, 523, 587, 587,  # ok
              523, 494, 440], .37))
```

### Traza

```text
rango pequeno
barrido
una sola altura
escalones
parece melodia
```

El último ejemplo sube y baja con varias alturas y un ritmo sin relación con los 2 s. Esta versión simplifica la regla de las fases; la completa es `melodia._artefacto`.

### Reto

Una escala que solo sube se rechaza. ¿Qué precio tiene esa regla?

### Solución

```python
escala = [392, 440, 494, 523, 587]  # real
print(prueba(escala, 0.4))          # falla
```

Salida:

```text
barrido
```

Una melodía real que solo suba se perdería. Todo filtro cambia **falsos positivos** por **falsos negativos**. Elegir cuál duele menos es una decisión de diseño.

---

[← Anterior](03-modulo-3-el-tiempo-y-la-orbita.md) · [Índice](README.md) · [Siguiente →](05-modulo-5-algoritmos-para-los-bits.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
