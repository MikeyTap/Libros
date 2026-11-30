[← Anterior](02-modulo-2-las-matematicas-de-la-senal.md) · [Índice](README.md) · [Siguiente →](04-modulo-4-algoritmos-para-lo-que-se-oye.md)

# Módulo 3: El tiempo y la órbita

## 3.1 La hora: una sola referencia

### Concepto intuitivo

Para saber dónde estaba el satélite necesitas saber **cuándo** grabaste. Un error de hora es un error de posición.

### Fundamento

**UTC** es el reloj común. La hora local es UTC más un desfase. La regla de la app: **calcular todo en UTC** y convertir solo para mostrar.

El módulo `datetime` representa instantes; `timedelta` representa duraciones. Sumarlos respeta cambios de día y de mes.

### Esquema

```text
 escrito en local --(- desfase)--> UTC
                                    |
                               calculos
                                    |
 mostrado en local <--(+ desfase)---+
```

### Código Python

```python
import datetime as dt

DESFASE_H = -3                  # ejemplo

def a_utc(local):
    return local - dt.timedelta(
        hours=DESFASE_H)        # inversa

ini = dt.datetime(2030, 12, 31, 22, 30, 0)
utc = a_utc(ini)                # convierte
fin = utc + dt.timedelta(seconds=600)

print("local", ini)
print("UTC  ", utc)             # otro ano
print("fin  ", fin.isoformat())
print((fin - utc).total_seconds(), "s")
```

### Traza

```text
local 2030-12-31 22:30:00
UTC   2031-01-01 01:30:00
fin   2031-01-01T01:40:00
600.0 s
```

Cambió el día, el mes y el año. Hacerlo a mano habría sido una fuente segura de errores.

### Reto

Un grabador entrega milisegundos desde 1970. Conviértelos a fecha.

### Solución

```python
ms = 1_924_990_200_250             # dato
t = dt.datetime(1970, 1, 1) + \
    dt.timedelta(milliseconds=ms)  # suma
print(t)                           # fraccion
```

Salida:

```text
2030-12-31 23:30:00.250000
```

## 3.2 La hora escondida en el nombre

### Concepto intuitivo

Muchas grabadoras escriben la fecha en el nombre del archivo. Una **expresión regular** describe esa forma para encontrarla.

### Fundamento

En una expresión regular, `\d{4}` son cuatro dígitos, los paréntesis **capturan** un trozo y `?` hace algo opcional.

Hay una trampa que nos pasó: un nombre terminado en `Z` indica UTC. Si se lee como hora local, la órbita se calcula para otro momento. Se corrigió en el parche v4.

### Esquema

```text
 pase_2030-03-05_14-07-09Z.wav
      \__/ \/ \/ \/ \/ \/|
      anio  m  d  h  m  s +-- es UTC
```

### Código Python

```python
import re, datetime as dt

NOMBRE = re.compile(
    r"(20\d{2})-?(\d{2})-?(\d{2})"  # fecha
    r"[T_ -]?(\d{2})-?(\d{2})-?(\d{2})"
    r"(Z)?")                        # UTC?

def leer_nombre(texto):
    m = NOMBRE.search(texto)        # busca
    if not m:
        return None                 # no hay
    partes = map(int, m.groups()[:6])
    try:
        t = dt.datetime(*partes)    # valida
    except ValueError:
        return None                 # mes 13
    return t, m.group(7) == "Z"

for n in ["pase_2030-03-05_14-07-09Z.wav",
          "20300305_140709.m4a",
          "audio_20301305_000000.wav",
          "grabacion.wav"]:
    r = leer_nombre(n)              # prueba
    print(n[:22])
    print("  ->", r and (str(r[0]), r[1]))
```

### Traza

```text
pase_2030-03-05_14-07-
  -> ('2030-03-05 14:07:09', True)
20300305_140709.m4a
  -> ('2030-03-05 14:07:09', False)
audio_20301305_000000.
  -> None
grabacion.wav
  -> None
```

El tercer nombre tiene el mes 13: la expresión coincide, pero `datetime` lo rechaza. La forma no basta; hay que validar el significado. La versión de la app, `audio.leer_nombre`, acepta además `UTC` y `+00:00`.

### Reto

Acepta también la `z` minúscula.

### Solución

```python
flex = re.compile(NOMBRE.pattern,   # igual
                  re.IGNORECASE)    # +flag
m = flex.search("20300305_140709z") # prueba
print(m.group(7))                   # hallada
```

Salida:

```text
z
```

## 3.3 Prioridad entre fuentes

### Concepto intuitivo

A veces hay varias horas y no coinciden. Hay que decidir de antemano en cuál confiar más.

### Fundamento

El orden de la app es: lo que escribe la persona, el archivo `pass.json` del grabador, el nombre y los metadatos. Si no hay nada, **el análisis se detiene**. Inventar una hora daría una órbita falsa con apariencia de verdadera.

El `pass.json` trae segundos enteros y, a veces, un dato con milisegundos. El fino solo se acepta si **concuerda** con el grueso, porque es un archivo externo.

### Esquema

```text
 manual -> pass.json -> nombre -> metadato
   |           |           |          |
   +-----------+---- primero ---------+
                   que exista
 ninguno --> DETENER (no inventar)
```

### Código Python

```python
def elegir_hora(fuentes):
    """fuentes: pares (nombre, hora)."""
    for nombre, hora in fuentes:   # en orden
        if hora is not None:
            return hora, nombre    # gana
    raise ValueError("hora desconocida")

def afinar(gruesa, fina, margen=1.0):
    """Usa la fina solo si concuerda."""
    if fina is not None:
        if abs(fina - gruesa) <= margen:
            return fina            # fiable
    return gruesa                  # ignora

print(elegir_hora([("manual", None),
                   ("pass.json", 120.0),
                   ("nombre", 125.0)]))
print(afinar(120.0, 120.25))
print(afinar(120.0, 380.0))    # lejos: no
```

### Traza

```text
(120.0, 'pass.json')
120.25
120.0
```

Aquí las horas son segundos para simplificar. En la app esta lógica está en `audio.hora_inicio` y `audio.inicio_de_pase`.

### Reto

Haz que, si no hay ninguna fuente, el programa muestre el motivo sin romperse.

### Solución

```python
try:                              # protege
    elegir_hora([("nombre", None)])
except ValueError as e:           # esperado
    print("Detenido:", e)         # motivo
```

Salida:

```text
Detenido: hora desconocida
```

## 3.4 El TLE: la órbita en dos líneas

### Concepto intuitivo

Un **TLE** resume la órbita de un satélite en dos líneas de 69 caracteres, válidas alrededor de una fecha llamada **época**.

### Fundamento

Cada dato ocupa columnas fijas, así que se leen con **rebanadas**: `texto[a:b]` toma desde `a` hasta antes de `b`.

El último carácter de cada línea es una **suma de control**: se suman los dígitos, cada signo menos vale 1, y se toma el resto entre 10. Detecta errores de copia. No demuestra que la órbita sea correcta.

### Esquema

```text
 1 NNNNNU ......  AADDD.DDDDDDDD ... C
 ^ ^                ^  ^             ^
 |  numero NORAD    |  dia del anio  |
 linea              anio      control
```

### Código Python

```python
def suma_control(linea):
    total = 0
    for c in linea[:68]:           # sin ultimo
        if c in "0123456789":
            total += int(c)        # digito
        elif c == "-":
            total += 1             # signo
    return total % 10              # resto

# linea inventada, solo para practicar
base = ("1 99999U 30001A   30064.50000000"
        "  .00001000  00000-0  12345-4 0"
        "  999").ljust(68)
l1 = base + str(suma_control(base))

print("largo  ", len(l1))
print("NORAD  ", l1[2:7])          # columnas
print("anio   ", l1[18:20])
print("dia    ", l1[20:32])
print("control", l1[68])
mala = l1.replace("30001A", "30002A")
print("alterada ok?",             # prueba
      suma_control(mala) == int(mala[68]))
```

### Traza

```text
largo   69
NORAD   99999
anio    30
dia     064.50000000
control 7
alterada ok? False
```

Cambiar un solo dígito rompió el control. La app exige además el número NORAD correcto y que la altura calculada sea razonable (`sat.tle_valido`).

### Reto

Convierte el año y el día del año en una fecha.

### Solución

```python
import datetime as dt

def epoca(l1):
    anio = 2000 + int(l1[18:20])  # siglo
    dia = float(l1[20:32])        # 1 = 1 ene
    return dt.datetime(anio, 1, 1) + \
        dt.timedelta(days=dia - 1)

print(epoca(l1))                  # fecha
```

Salida:

```text
2030-03-05 12:00:00
```

## 3.5 Elegir los mejores datos

### Concepto intuitivo

Tienes dos TLE del mismo satélite. ¿Cuál usas? El que describe una fecha más cercana a tu grabación.

### Fundamento

La órbita cambia poco a poco por el roce del aire y otras fuerzas. El error crece con la distancia a la época. `min` con una función `key` elige el elemento de menor distancia.

Esto nació de un fallo real. En una prueba, la app usó sus datos guardados e ignoró el TLE más cercano que venía con la grabación. La diferencia con el GPS pasó de menos de 1 km a más de 20 km. Se corrigió en el parche v7.1.

### Esquema

```text
 --[TLE A]-----------------[grabacion]-[B]-->
       |<---- lejos ------------>|     |
                                  cerca: B
```

### Código Python

```python
import datetime as dt

def elegir(candidatos, cuando):
    """candidatos: pares (fuente, epoca)."""
    if not candidatos:
        return None                  # nada
    return min(candidatos, key=lambda c:
               abs(cuando - c[1]))   # cercano

cuando = dt.datetime(2030, 3, 10, 12)
opciones = [
    ("cache", dt.datetime(2030, 3, 4)),
    ("pass.json", dt.datetime(2030, 3, 11)),
]
fuente, ep = elegir(opciones, cuando)
edad = (cuando - ep).total_seconds()/86400
print(fuente, round(edad, 1), "dias")  # ok
```

### Traza

```text
pass.json -0.5 dias
```

La edad sale negativa porque esa época es **posterior** a la grabación. Por eso se compara el valor absoluto.

### Reto

Avisa cuando la distancia supere los 3 días.

### Solución

```python
for f, e in opciones:               # cada
    d = abs(cuando - e).days        # enteros
    print(f, "AVISO" if d > 3 else "ok")
```

Salida:

```text
cache AVISO
pass.json ok
```

## 3.6 Del locator a coordenadas

### Concepto intuitivo

Los radioaficionados describen un lugar con un **locator** Maidenhead: letras y números que dividen el mundo en rectángulos cada vez menores.

### Fundamento

El primer par de letras divide en campos de 20° de longitud por 10° de latitud. El par de dígitos divide cada campo en cuadros de 2° por 1°. Es un sistema de numeración **mixto**.

Con cuatro caracteres se toma el centro del cuadro. Cuantos menos caracteres compartes, menos dices dónde estás. Hacia fuera, la app usa solo cuatro.

### Esquema

```text
   J    J    0    0
   |    |    |    |
  lon  lat  lon  lat
  x20  x10  x2   x1   (grados)
```

### Código Python

```python
def a_latlon(g):
    """Centro de un locator de 4."""
    g = g.upper()
    lon = -180 + (ord(g[0])-65)*20  # campo
    lat = -90 + (ord(g[1])-65)*10
    lon += int(g[2])*2              # cuadro
    lat += int(g[3])
    return lat + 0.5, lon + 1       # centro

def publico(g):
    return g[:4].upper()            # recorta

for g in ("JJ00", "AA00", "RR99"):
    print(g, a_latlon(g))

print(publico("jj00aa"))
```

### Traza

```text
JJ00 (0.5, 1)
AA00 (-89.5, -179)
RR99 (89.5, 179)
JJ00
```

`ord` da el código de una letra; la `A` es 65. `JJ00` es el perfil de fábrica de la app: un punto en el océano, no la casa de nadie.

### Reto

Haz la operación inversa para cuatro caracteres.

### Solución

```python
def a_grid(lat, lon):
    x, y = lon + 180, lat + 90    # positivos
    return (chr(65 + int(x//20))  # campos
            + chr(65 + int(y//10))
            + str(int(x % 20//2)) # cuadros
            + str(int(y % 10//1)))

print(a_grid(0.5, 1.0))           # vuelta
```

Salida:

```text
JJ00
```

## 3.7 Dónde está el satélite

### Concepto intuitivo

Con el TLE, tu posición y la hora, se calcula hacia dónde mirar: **azimut** (rumbo) y **elevación** (altura sobre el horizonte).

### Fundamento

La mecánica la resuelve **PyEphem**. Tú creas un observador y un satélite y llamas a `compute`. PyEphem devuelve ángulos en radianes.

Elevación negativa significa bajo el horizonte. Si el satélite nunca subió, el veredicto es «sin señal posible», diga lo que diga el audio.

### Esquema

```text
                 * satelite
               / |
     distancia/  |
             /   |
            / ) elevacion
   --------O------------- horizonte
        observador
```

### Código Python

```python
import ephem, math, datetime as dt

def control(l):                     # suma
    return str(sum(int(c) if c.isdigit()
               else c == "-" for c in l) % 10)

# misma idea: lineas inventadas
a = ("1 99999U 30001A   30064.50000000"
     "  .00001000  00000-0  12345-4 0"
     "  999").ljust(68)
b = ("2 99999  51.6000 100.0000 0005000"
     "  90.0000 270.0000 15.50000000"  # mas
     "   10").ljust(68)
sat = ephem.readtle("DEMO", a + control(a),
                    b + control(b))

obs = ephem.Observer()              # tu sitio
obs.lat, obs.lon = "0.5", "1.0"     # JJ00
obs.elevation = 0
ini = dt.datetime(2030, 3, 5, 12)

obs.date = ini
p = obs.next_pass(sat)              # proximo
while math.degrees(p[3]) < 30:      # bajo
    obs.date = p[4] + ephem.minute  # otro
    p = obs.next_pass(sat)
tca = p[2].datetime()               # cima
for m in (-4, -2, 0, 2, 4):         # minutos
    obs.date = tca + dt.timedelta(minutes=m)
    sat.compute(obs)
    print(f"{m:+d} min",
          f"el {math.degrees(sat.alt):6.1f}",
          f"{sat.range/1000:6.0f} km")  # lejos
```

### Traza

```text
-4 min el    6.3   1766 km
-2 min el   21.8    968 km
+0 min el   66.0    454 km
+2 min el   21.6    968 km
+4 min el    6.1   1766 km
```

La órbita es inventada, así que el pase no es de ningún satélite real. La forma sí es típica: la elevación sube y baja mientras la distancia baja y sube. La app hace esta tabla en `sat.tabla_orbita`.

### Reto

Busca, segundo a segundo, el instante de menor distancia alrededor de la cima.

### Solución

```python
def distancia(seg):                  # km
    obs.date = tca + dt.timedelta(
        seconds=seg)                 # hora
    sat.compute(obs)
    return sat.range / 1000

s = min(range(-60, 61), key=distancia)
print(abs(s) <= 5)                   # cerca
```

Salida:

```text
True
```

La menor distancia ocurre casi en la cima. Fíjate en lo que eso implica: una hora exacta junto a una distancia mínima dice mucho sobre dónde está quien observa.

## 3.8 El efecto Doppler

### Concepto intuitivo

Una sirena suena más aguda al acercarse y más grave al alejarse. Con la radio de un satélite ocurre lo mismo.

### Fundamento

La fórmula es `doppler = -v / c * f`, donde `v` es la velocidad radial (positiva si se aleja), `c` la velocidad de la luz y `f` la frecuencia transmitida.

El desfase respecto a tu sintonía es `f + doppler - f_sintonizada`. Positivo significa que la señal llega por encima.

### Esquema

```text
 desfase
  +kHz |####
       |    ###
     0 +-------##----------> tiempo
       |          ###
  -kHz |             ####
        se acerca  |  se aleja
```

### Código Python

```python
C = 299_792_458                  # m/s

def doppler(v_radial, f_hz):
    return -v_radial / C * f_hz  # Hz

for banda in (145.8e6, 437.0e6):
    print(f"{banda/1e6} MHz")
    for v in (-7000, -3000, 0, 3000, 7000):
        d = doppler(v, banda)    # corrido
        print(f"  {v:+6} m/s "
              f"{d/1000:+6.2f} kHz")
```

### Traza

```text
145.8 MHz
   -7000 m/s  +3.40 kHz
   -3000 m/s  +1.46 kHz
      +0 m/s  +0.00 kHz
   +3000 m/s  -1.46 kHz
   +7000 m/s  -3.40 kHz
437.0 MHz
   -7000 m/s +10.20 kHz
   -3000 m/s  +4.37 kHz
      +0 m/s  +0.00 kHz
   +3000 m/s  -4.37 kHz
   +7000 m/s -10.20 kHz
```

En UHF el corrimiento es tres veces mayor que en VHF. Un radio FM de mano no lo sigue solo: se cambia de memoria durante el pase o se aprovecha la ventana en que el desfase es pequeño.

### Reto

Encuentra a qué velocidades radiales el desfase queda dentro de ±5 kHz en 437 MHz.

### Solución

```python
limite = 5000 * C / 437.0e6    # despejar
print(round(limite), "m/s")    # a ambos lados
```

Salida:

```text
3430 m/s
```

La app calcula esa ventana de sintonía en `fm_ventanas.ventana_sintonia`.

---

[← Anterior](02-modulo-2-las-matematicas-de-la-senal.md) · [Índice](README.md) · [Siguiente →](04-modulo-4-algoritmos-para-lo-que-se-oye.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
