[← Anterior](04-modulo-4-algoritmos-para-lo-que-se-oye.md) · [Índice](README.md) · [Siguiente →](06-modulo-6-la-aplicacion-completa.md)

# Módulo 5: Algoritmos para los bits

## 5.1 De la onda a los bits

### Concepto intuitivo

Una radio digital envía dos estados. Tras demodular queda una señal que sube y baja. Hay que mirarla **en el momento justo** de cada símbolo.

### Fundamento

La telemetría de varios satélites va a 9600 baudios. A 48 000 muestras por segundo hay **5 muestras por símbolo**. No sabemos cuál es el mejor instante ni la velocidad exacta del reloj remoto.

La solución de la app es simple y robusta: **probar** varias fases y pequeños errores de reloj. El control de errores dirá cuál acertó.

### Esquema

```text
 muestras  |||||||||||||||||||||||||
 simbolos  [ 1 ][ 0 ][ 0 ][ 1 ][ 1 ]
 fase mala ^    ^    ^    ^    ^  bordes
 fase buena  ^    ^    ^    ^    ^ centro
```

### Código Python

```python
import numpy as np
rng = np.random.default_rng(5)
SPS = 5                          # por simbolo

bits = rng.integers(0, 2, 400)
onda = np.repeat(bits*2.0 - 1, SPS)
# canal: suaviza y mete ruido
onda = np.convolve(onda, np.ones(5)/5,
                   "same")
onda += rng.normal(0, 0.25, len(onda))

def muestrear(y, fase):
    return (y[fase::SPS] > 0).astype(int)

for fase in range(SPS):          # las 5
    r = muestrear(onda, fase)
    n = min(len(r), len(bits))
    mal = int((r[:n] != bits[:n]).sum())
    print(f"fase {fase}: {mal:3} errores")
```

### Traza

```text
fase 0:  40 errores
fase 1:   1 errores
fase 2:   0 errores
fase 3:   1 errores
fase 4:  43 errores
```

La fase del centro tiene muchos menos errores que las de los bordes. En una señal real no conoces los bits enviados: por eso se necesita una comprobación al final.

### Reto

La app prueba 10 fases, 3 relojes, 2 filtros de canal y 2 filtros de salida. ¿Cuántas variantes son?

### Solución

```python
from itertools import product
v = list(product(range(10),         # fases
                 (0, -60, 60),      # ppm
                 (7500, 10000),     # canal
                 (4800, 6000)))     # salida
print(len(v))                       # total
```

Salida:

```text
120
```

Esas 120 variantes por bloque están en `kostka.decodificar_g3ruh`.

## 5.2 NRZI: el dato está en el cambio

### Concepto intuitivo

En vez de decir «alto es 1», NRZI dice: **si el nivel cambia, es 0; si se mantiene, es 1**.

### Fundamento

Así no importa si el receptor invierte la señal, porque los cambios siguen siendo cambios. Decodificar es comparar cada nivel con el anterior.

La operación **XOR** (`^`) da 1 cuando dos bits son distintos. Es la protagonista de este módulo.

### Esquema

```text
 dato    1   0   0   1   1   0
 nivel 1 1   0   1   1   1   0
           | cambia cambia  |
           mantiene -> 1    cambia -> 0
```

### Código Python

```python
def nrzi_codificar(bits, nivel=1):
    out = []
    for b in bits:
        if b == 0:
            nivel ^= 1           # cambia
        out.append(nivel)
    return out

def nrzi_decodificar(niveles, previo=1):
    out = []
    for n in niveles:
        out.append(int(n == previo))  # igual=1
        previo = n
    return out

d = [1, 0, 0, 1, 1, 0]
n = nrzi_codificar(d)
inv = [x ^ 1 for x in n]         # al reves
print("dato    ", d)
print("niveles ", n)
print("normal  ", nrzi_decodificar(n))
print("invertido",
      nrzi_decodificar(inv, previo=0))
```

### Traza

```text
dato     [1, 0, 0, 1, 1, 0]
niveles  [1, 0, 1, 1, 1, 0]
normal   [1, 0, 0, 1, 1, 0]
invertido [1, 0, 0, 1, 1, 0]
```

La señal invertida da el mismo mensaje, con tal de invertir también el nivel de partida.

### Reto

¿Qué pasa si recibes un solo nivel equivocado?

### Solución

```python
malo = n.copy()                 # copia
malo[2] ^= 1                    # un error
r = nrzi_decodificar(malo)      # lee
print([i for i in range(len(d)) # donde
       if r[i] != d[i]])        # difiere
```

Salida:

```text
[2, 3]
```

Un error de canal se convierte en dos bits erróneos: el comparado y el siguiente.

## 5.3 El scrambler G3RUH

### Concepto intuitivo

Muchos ceros o unos seguidos confunden al receptor. El **scrambler** revuelve los bits para que parezcan aleatorios. El receptor los ordena de nuevo.

### Fundamento

Al enviar: `s[n] = d[n] XOR s[n-12] XOR s[n-17]`. Al recibir: `d[n] = r[n] XOR r[n-12] XOR r[n-17]`.

Funciona porque `a XOR b XOR b = a`. El receptor usa **lo que recibió**, así que se sincroniza solo después de 17 bits. A cambio, un error se multiplica por tres.

### Esquema

```text
 recibido r[n]
   |
   +--> [ retardo 12 ] --+
   |                     v
   +--> [ retardo 17 ] -XOR--> d[n]
   +---------------------^
```

### Código Python

```python
import numpy as np

def revolver(d):
    s = []
    for n, b in enumerate(d):
        a = s[n-12] if n >= 12 else 0
        c = s[n-17] if n >= 17 else 0
        s.append(b ^ a ^ c)    # realimenta
    return np.array(s, np.int8)

def ordenar(r):
    d = r.copy()               # vectorizado
    d[12:] ^= r[:-12]
    d[17:] ^= r[:-17]
    return d

datos = np.zeros(60, np.int8)  # aburrido
datos[0] = 1
s = revolver(datos.tolist())
print("unos enviados:", int(s.sum()))
print("recupera:",
      bool((ordenar(s) == datos).all()))

r = s.copy(); r[20] ^= 1       # un error
mal = np.flatnonzero(ordenar(r) != datos)
print("bits danados:", mal.tolist())
```

### Traza

```text
unos enviados: 10
recupera: True
bits danados: [20, 32, 37]
```

Un solo error aparece en las posiciones 20, 32 y 37: la original y sus dos ecos, a 12 y 17 bits. `ordenar` es casi idéntica a la primera mitad de `kostka._descifrar`.

### Reto

Demuestra con código que el receptor se recupera solo: empieza a escuchar en la mitad.

### Solución

```python
tarde = ordenar(s[25:])        # sin inicio
# despues de 17 bits coincide
print(bool((tarde[17:]
            == datos[25+17:]).all()))
```

Salida:

```text
True
```

## 5.4 Banderas y bits de relleno

### Concepto intuitivo

¿Dónde empieza y termina un mensaje en un río de bits? Con una **bandera** especial. Para que los datos no la imiten, se les inserta un bit extra.

### Fundamento

La bandera es `01111110`. Regla del emisor: **tras cinco unos seguidos, insertar un cero**. Así los datos nunca tienen seis unos. El receptor quita ese cero.

Es una pequeña **máquina de estados**: el único dato que recuerda es cuántos unos lleva.

### Esquema

```text
 datos     1 1 1 1 1 1 0
 enviado   1 1 1 1 1 0 1 0
                     ^ relleno
 bandera   0 1 1 1 1 1 1 0  (6 unos)
```

### Código Python

```python
BANDERA = "01111110"

def rellenar(bits):
    out, unos = "", 0
    for b in bits:
        out += b
        unos = unos + 1 if b == "1" else 0
        if unos == 5:
            out += "0"          # relleno
            unos = 0
    return out

def quitar(bits):
    return bits.replace("111110", "11111")

def enmarcar(bits):
    return BANDERA + rellenar(bits) + BANDERA

def extraer(rio):
    partes = rio.split(BANDERA)
    return [quitar(p) for p in partes[1:-1]
            if p]

msg = "1111111000111110"
rio = "0101" + enmarcar(msg) + "0011"
print("relleno:", rellenar(msg))
print("seis unos dentro?",
      "111111" in rellenar(msg))
print("recupera:", extraer(rio) == [msg])
```

### Traza

```text
relleno: 111110110001111100
seis unos dentro? False
recupera: True
```

Esta versión usa texto para verse clara. La app trabaja con arreglos de bytes y además rechaza tramos con siete unos o longitudes imposibles (`kostka._tramas_en_bits`).

### Reto

¿Cuántos bits extra añade el relleno a cien unos seguidos?

### Solución

```python
largo = len(rellenar("1" * 100))  # peor caso
print(largo - 100, "bits extra")  # sobrecosto
```

Salida:

```text
20 bits extra
```

## 5.5 El CRC: la huella del mensaje

### Concepto intuitivo

Antes de enviar, se calcula un número a partir de todos los bytes y se añade al final. El receptor lo recalcula. Si no coincide, algo llegó mal.

### Fundamento

El **CRC** trata el mensaje como un polinomio y calcula el resto de una división binaria. Con XOR y desplazamientos basta. AX.25 usa **CRC-16/X.25**: polinomio reflejado `0x8408`, valor inicial `0xFFFF` e inversión final.

Con 16 bits, un mensaje basura pasa con probabilidad de 1 en 65 536.

### Esquema

```text
 mensaje ----> CRC ----> [mensaje][crc]
                              |
 receptor: CRC(mensaje) == crc recibido ?
                 si: coherente
                 no: descartar
```

### Código Python

```python
def crc16_x25(datos):
    crc = 0xFFFF                  # inicio
    for byte in datos:
        crc ^= byte
        for _ in range(8):
            if crc & 1:           # sale un 1
                crc = (crc >> 1) ^ 0x8408
            else:
                crc >>= 1
    return crc ^ 0xFFFF           # invertir

# valor de prueba conocido del estandar
print(hex(crc16_x25(b"123456789")))

msg = b"HOLA SATELITE"
c = crc16_x25(msg)
fallos = 0
for i in range(len(msg)*8):       # cada bit
    m = bytearray(msg)
    m[i//8] ^= 1 << (i % 8)       # voltea
    fallos += crc16_x25(bytes(m)) == c
print("errores no vistos:", fallos)
```

### Traza

```text
0x906e
errores no vistos: 0
```

El primer valor, `0x906e`, es el de comprobación publicado para este CRC. Detectó todos los errores de un bit. Compara siempre tu implementación con un vector conocido.

### Reto

Si pruebas 100 000 candidatos al azar, ¿cuántos CRC válidos esperas por pura casualidad?

### Solución

```python
intentos = 100_000             # variantes
print(round(intentos / 65536, 2),
      "aciertos por azar")     # esperado
```

Salida:

```text
1.53 aciertos por azar
```

Es la lección más importante del proyecto. Quien prueba muchas variantes **fabrica** aciertos. Por eso hacen falta segundas barreras.

## 5.6 Las direcciones AX.25

### Concepto intuitivo

Una trama dice quién la envía y para quién. Leer direcciones con sentido es una segunda prueba de que no es basura.

### Fundamento

Cada dirección ocupa 7 bytes: 6 caracteres **desplazados un bit** a la izquierda y un byte final. Ese último byte lleva un número de estación, el **SSID**, y una marca de «última dirección».

La app exige que los indicativos tengan caracteres legales. Una trama con CRC correcto y direcciones ilegibles se cuenta como **descartada**.

### Esquema

```text
 | destino 7 | origen 7 | 0x03 | 0xF0 |
 | informacion ...            | crc 2 |

 byte final:  e r r s s s s f
              ssid ---^     ^ ultima?
```

### Código Python

```python
import re

def codificar(call, ssid=0, ultima=False):
    letras = call.ljust(6)
    cuerpo = bytes(ord(c) << 1
                   for c in letras)
    fin = 0x60 | (ssid << 1) | int(ultima)
    return cuerpo + bytes([fin])

def leer(b):
    call = "".join(chr(x >> 1)
                   for x in b[:6]).strip()
    if not re.fullmatch(r"[A-Z0-9]{1,6}",
                        call):
        return None              # ilegible
    ssid = (b[6] >> 1) & 0x0F
    return f"{call}-{ssid}" if ssid else call

trama = (codificar("CQ") +
         codificar("N0CALL", 7, True) +
         bytes([0x03, 0xF0]) + b"hola")

print("destino", leer(trama[0:7]))
print("origen ", leer(trama[7:14]))
print("info   ", trama[16:])
print("basura ", leer(bytes(
    [200, 3, 90, 7, 41, 9, 0])))
```

### Traza

```text
destino CQ
origen  N0CALL-7
info    b'hola'
basura  None
```

`N0CALL` es un indicativo de relleno, el que trae la app antes de configurarla.

### Reto

Reúne las piezas: acepta una trama solo si tiene CRC válido **y** dos direcciones legibles.

### Solución

```python
def crc(d):                      # de 5.5
    c = 0xFFFF
    for x in d:
        c ^= x
        for _ in range(8):       # 8 bits
            c = (c >> 1) ^ (0x8408
                            if c & 1 else 0)
    return c ^ 0xFFFF

def aceptar(f):
    cuerpo, fcs = f[:-2], f[-2:]
    return (crc(cuerpo) ==
            int.from_bytes(fcs, "little")
            and bool(leer(cuerpo[:7]))
            and bool(leer(cuerpo[7:14])))

buena = trama + crc(trama).to_bytes(
    2, "little")                 # byte bajo
print(aceptar(buena),            # ok
      aceptar(buena[:-1] + b"?"))
```

Salida:

```text
True False
```

## 5.7 La cadena completa

### Concepto intuitivo

Cada paso anterior es un eslabón. Juntos transforman una onda ruidosa en un mensaje verificado.

### Fundamento

El orden del receptor es el inverso del emisor: muestrear, deshacer el scrambler, deshacer NRZI, buscar banderas, quitar relleno, armar bytes y comprobar el CRC. Los bytes van con el **bit menos significativo primero**.

Probar el viaje de ida y vuelta con tus propias funciones es útil, pero tiene un punto ciego: si ambas comparten un error, pasa la prueba. Por eso conviene comparar con un programa independiente.

### Esquema

```text
 emisor:  bytes+crc > relleno > banderas
            > NRZI > scrambler > onda
 receptor: onda > muestreo > descramble
            > NRZI > banderas > relleno
            > bytes > CRC ?
```

### Código Python

```python
import numpy as np

def crc(d):
    c = 0xFFFF
    for x in d:
        c ^= x
        for _ in range(8):
            c = (c >> 1) ^ (0x8408
                            if c & 1 else 0)
    return c ^ 0xFFFF           # fin CRC

def emitir(msg):
    todo = msg + crc(msg).to_bytes(2, "little")
    bits = "".join(f"{b:08b}"[::-1]
                   for b in todo)    # LSB
    r, unos = "", 0
    for b in bits:                   # relleno
        r += b
        unos = unos + 1 if b == "1" else 0
        if unos == 5:
            r += "0"; unos = 0
    rio = "01111110"*8 + r + "01111110"*8
    nivel, s = 1, []
    for b in rio:                    # NRZI
        nivel ^= (b == "0")
        a = s[-12] if len(s) >= 12 else 0
        c = s[-17] if len(s) >= 17 else 0
        s.append(nivel ^ a ^ c)      # mezcla
    return np.array(s, np.int8)

def recibir(r):
    d = r.copy()
    d[12:] ^= r[:-12]; d[17:] ^= r[:-17]
    bits = "1" + "".join(
        "1" if x == y else "0"
        for x, y in zip(d[1:], d[:-1]))
    for p in bits.split("01111110"):
        p = p.replace("111110", "11111")  # -0
        if len(p) < 24 or len(p) % 8:
            continue                 # raro
        b = bytes(int(p[i:i+8][::-1], 2)
                  for i in range(0, len(p), 8))
        if crc(b[:-2]) == int.from_bytes(
                b[-2:], "little"):
            return b[:-2]            # valida

msg = b"TELEMETRIA: T=21,V=4100"
aire = emitir(msg)
print("bits en el aire:", len(aire))
print("recibido:", recibir(aire))
print("invertido:", recibir(1 - aire))
roto = aire.copy(); roto[150] ^= 1
print("con 1 error:", recibir(roto))
```

### Traza

```text
bits en el aire: 329
recibido: b'TELEMETRIA: T=21,V=4100'
invertido: b'TELEMETRIA: T=21,V=4100'
con 1 error: None
```

La señal invertida se lee igual. Con un solo bit equivocado no hay mensaje: un CRC detecta, **no corrige**.

### Reto

Escribe un control negativo: pasa 300 secuencias aleatorias de 2000 bits y cuenta cuántas «tramas» salen.

### Solución

```python
rng = np.random.default_rng(11)   # semilla
falsas = sum(
    recibir(rng.integers(0, 2, 2000)
            .astype(np.int8)) is not None
    for _ in range(300))          # ruido
print("tramas inventadas:", falsas)
```

Salida:

```text
tramas inventadas: 0
```

## 5.8 Telemetría: dar nombre a los números

### Concepto intuitivo

Muchas balizas envían texto separado por comas. Cada posición tiene un significado y, a veces, un factor de escala.

### Fundamento

Se describe el formato como una **tabla de datos**: nombre, unidad y escala. El código recorre la tabla. Para soportar otro formato cambias la tabla, no la lógica.

Si el número de campos no coincide, la app avisa y conserva el valor crudo. No hay que forzar datos en columnas equivocadas.

### Esquema

```text
 "U,3600,2150"      tabla del formato
   |   |    |       ("tipo",   "",  None)
   |   |    +-----> ("temp",  "C",  0.01)
   |   +----------> ("uptime","s",  None)
   +--------------> ("tipo",   "",  None)
```

### Código Python

```python
FORMATO = [("tipo", "", None),
           ("uptime", "s", None),
           ("temp", "C", 0.01),
           ("bateria", "V", 0.001)]

def numero(v):
    try:
        return int(v)
    except ValueError:
        return v                   # crudo

def parsear(texto):
    vals = texto.split(",")
    aviso = (len(vals) != len(FORMATO))
    campos = []
    for (nom, uni, esc), v in zip(FORMATO,
                                  vals):
        x = numero(v)
        if esc and isinstance(x, int):  # num
            x = round(x * esc, 3)  # escala
        campos.append((nom, x, uni))
    return campos, aviso

for t in ("U,3600,2150,4100",
          "U,3600,21?0"):
    campos, aviso = parsear(t)
    for c in campos:
        print(*c)
    print("formato raro:", aviso)
```

### Traza

```text
tipo U 
uptime 3600 s
temp 21.5 C
bateria 4.1 V
formato raro: False
tipo U 
uptime 3600 s
temp 21?0 C
formato raro: True
```

El formato y las escalas de este ejemplo son inventados. En la app, las definiciones siguen la documentación pública del satélite.

### Reto

Convierte un valor RSSI crudo con `valor / 2 - 134`.

### Solución

```python
def rssi_dbm(v):             # formula
    return v / 2 - 134

print(rssi_dbm(40), "dBm")   # ejemplo
```

Salida:

```text
-114.0 dBm
```

## 5.9 Buscar lo que ya conoces: correlación

### Concepto intuitivo

Si sabes cómo empieza un mensaje, puedes deslizar ese patrón sobre la señal y ver dónde encaja mejor, aunque el ruido sea fuerte.

### Fundamento

La **correlación** multiplica punto a punto y suma. Da un valor grande cuando las dos señales se parecen. Un patrón de `N` símbolos reúne energía de `N` mediciones, y esa suma es lo que vence al ruido.

La app lo usa para hallar la cabecera conocida de una trama débil. Como la cabecera la pone el programa, **encontrarla no prueba nada** por sí solo.

### Esquema

```text
 senal    ~~~~~~~~[patron oculto]~~~~~~
 patron   [patron] ->  ->  ->
 puntaje  ______________/\______________
                        ^ aqui
```

### Código Python

```python
import numpy as np
rng = np.random.default_rng(4)

patron = rng.choice([-1.0, 1.0], 128)
senal = rng.normal(0, 2.0, 2000)  # ruido 2x
senal[700:828] += patron          # oculto

c = np.correlate(senal, patron, "valid")
k = int(c.argmax())
resto = np.delete(c, range(k-5, k+6))
print("posicion:", k)
print("pico    :", round(float(c[k])))
print("2do     :", round(float(resto.max())))

solo = rng.normal(0, 2.0, 2000)   # control
cc = np.correlate(solo, patron, "valid")
print("sin senal, max:",
      round(float(cc.max())))
```

### Traza

```text
posicion: 700
pico    : 125
2do     : 69
sin senal, max: 73
```

Las muestras de ruido son mayores que el patrón y aun así el pico aparece en su sitio. El control sin señal muestra hasta dónde llega el azar. El umbral debe quedar por encima.

### Reto

Repite con un patrón de solo 16 símbolos, tomado del anterior.

### Solución

```python
corto = patron[:16]               # menos
c2 = np.correlate(senal, corto, "valid")
print(int(c2.argmax()) == 700,    # acierta?
      round(float(c2[700])),      # en sitio
      round(float(c2.max())))     # maximo
```

Salida:

```text
False 21 29
```

Con pocos símbolos, el ruido produce puntajes tan altos como el patrón real. En una prueba del proyecto, un puntaje débil casi no separaba una cabecera correcta de una errónea. Esos indicativos eran ruido y no se citaron.

## 5.10 Búsqueda en haz

### Concepto intuitivo

Con señal muy débil no se puede decidir bit por bit. Se construyen muchos mensajes posibles en paralelo y solo sobreviven los más probables.

### Fundamento

Una búsqueda completa crece sin límite: con 16 símbolos y 20 posiciones hay más de 10 elevado a 24 textos. La **búsqueda en haz** conserva solo los `K` mejores tras cada paso.

Cada candidato suma dos puntajes: cuánto explica la señal y cuán **plausible** es el texto. Cuidado: una preferencia fuerte puede escribir lo que tú esperabas.

### Esquema

```text
 paso 1     paso 2       paso 3
  "1" 0.9 -> "12" 1.7 -> "12," 2.5  quedan
  "7" 0.6 -> "72" 1.4    ...        los K
  "x" 0.1    (podado)               mejores
```

### Código Python

```python
import numpy as np
rng = np.random.default_rng(18)
ALFA = "0123456789,ABCDE"
CODIGO = {c: np.array(
    [1.0 if i >> k & 1 else -1.0
     for k in range(4)])
    for i, c in enumerate(ALFA)}

real = "21,305,7,98"
ruido = 0.65
rx = [CODIGO[c] + rng.normal(0, ruido, 4)
      for c in real]

def haz(rx, k=50, gusto=0.0):
    caminos = [(0.0, "")]
    for trozo in rx:
        nuevos = []
        for p, texto in caminos:
            for c in ALFA:           # extiende
                d = trozo - CODIGO[c]
                q = p - float(d @ d) \
                    / (2*ruido**2)
                if c in "0123456789,":
                    q += gusto       # es CSV
                nuevos.append((q, texto + c))
        nuevos.sort(reverse=True)
        caminos = nuevos[:k]         # poda
    return caminos[0][1]

def aciertos(t):
    return sum(a == b for a, b in zip(t, real))

for g in (0.0, 1.5):
    t = haz(rx, gusto=g)
    print(f"gusto {g}: {t}",
          f"{aciertos(t)}/{len(real)}")
```

### Traza

```text
gusto 0.0: 21A305,7,A8 9/11
gusto 1.5: 21,305,7,98 11/11
```

Aquí la preferencia corrige dos letras que el ruido había colado. Elegí este ruido de ejemplo para que el efecto se vea: no siempre ayuda. Además cada símbolo es independiente, así que el haz equivale a decidir uno por uno. En la app, el scrambler **encadena** los bits y por eso el haz es necesario.

### Reto

¿Qué escribe con una preferencia exagerada si le das puro ruido?

### Solución

```python
nada = [rng.normal(0, ruido, 4)    # sin senal
        for _ in range(11)]
print(haz(nada, gusto=20))         # forzado
```

Salida:

```text
20501,87282
```

De la nada sale un texto con forma de CSV. Por eso la lectura débil de KOSTKA se presenta como **por confirmar**. Se exige acuerdo entre configuraciones y ventaja sobre un indicativo falso. Allí el CRC se calcula dentro de la búsqueda, así que no verifica nada.

## 5.11 AO-73: elevar al cuadrado

### Concepto intuitivo

En BPSK, cada bit invierte la fase. La portadora salta todo el tiempo y no se ve. Un truco la hace aparecer: multiplicar la señal por sí misma.

### Fundamento

Los datos valen `+1` o `-1`, y su cuadrado siempre es `+1`. Al elevar la señal compleja al cuadrado, los datos **desaparecen** y queda una línea al **doble** de la frecuencia.

AO-73 envía 1200 símbolos por segundo con un corrector de errores potente. La app usa el corrector de gr-satellites y escribió su propio demodulador para entregarle más variantes.

### Esquema

```text
 z      = datos(+1/-1) x portadora(f)
 z*z    =   (+1)       x portadora(2f)

 espectro de z      espectro de z*z
   __/~~~~\__              |
   ancho, sin pico    ____ |____ pico en 2f
```

### Código Python

```python
import numpy as np
rng = np.random.default_rng(8)
FS, BAUD = 9600, 1200

bits = rng.choice([-1, 1], 1200)  # 1 s
datos = np.repeat(bits, FS//BAUD)
t = np.arange(len(datos)) / FS
f0 = 437.0                        # corrida
z = datos*np.exp(2j*np.pi*f0*t)
z += (rng.normal(0, .5, len(z))
      + 1j*rng.normal(0, .5, len(z)))

def pico(s):
    mag = np.abs(np.fft.fft(s))
    f = np.fft.fftfreq(len(s), 1/FS)
    k = mag.argmax()
    return (float(f[k]),
            mag[k] / np.median(mag))

for nom, s in (("z", z), ("z*z", z*z)):
    f, r = pico(s)
    print(f"{nom:4}{f:8.0f} Hz  {r:5.1f}x")
print("portadora:", pico(z*z)[0] / 2)
```

### Traza

```text
z        489 Hz   11.8x
z*z      874 Hz   74.2x
portadora: 437.0
```

La columna `x` dice cuánto sobresale el pico sobre el fondo. En `z*z` es mucho más claro y está en el doble de la portadora.

### Reto

Quita la portadora estimada y recupera los bits con el signo.

### Solución

```python
fe = pico(z*z)[0] / 2           # estimada
base = z*np.exp(-2j*np.pi*fe*t)
rx = np.sign(base.real.reshape(
    -1, 8).sum(axis=1))         # integra
mal = min((rx != bits).sum(),   # normal
          (rx != -bits).sum())  # invertida
print("errores:", int(mal))
```

Salida:

```text
errores: 0
```

El cuadrado pierde el signo, así que la señal puede quedar invertida. Además, la grabación real mostró un reloj de unos 1202,5 símbolos por segundo en vez de 1200. Por eso la app **mide** el reloj.

## 5.12 Rectas que ignoran impostores: RANSAC

### Concepto intuitivo

La portadora se mueve en línea casi recta, pero algunas mediciones agarran otra señal. Un ajuste normal se tuerce por culpa de ellas.

### Fundamento

**RANSAC** repite: elige dos puntos al azar, traza la recta y cuenta cuántos puntos quedan cerca. Gana la recta con más apoyo. Después se ajusta solo con esos puntos.

La app añade conocimiento físico: descarta rectas con una deriva imposible.

### Esquema

```text
 Hz |  x                  x  <- impostor
    |  o  o
    |        o  o
    |              o  o    o: apoyan
    |     x              o
    +--------------------------> t
```

### Código Python

```python
import numpy as np
rng = np.random.default_rng(6)

t = np.arange(0, 60, 2.0)
f = 900 - 1.5*t + rng.normal(0, 2, len(t))
f[::5] += rng.uniform(150, 400,
                      len(f[::5]))  # impostor

def ransac(t, f, vueltas=300, cerca=6):
    mejor = None
    for _ in range(vueltas):
        i, j = rng.choice(len(t), 2,
                          replace=False)
        m = (f[j]-f[i]) / (t[j]-t[i])
        if abs(m) > 3:               # fisica
            continue
        ok = np.abs(f - (f[i]
             + m*(t-t[i]))) < cerca
        if mejor is None or \
                ok.sum() > mejor.sum():
            mejor = ok
    return np.polyfit(t[mejor], f[mejor], 1)

m, b = np.polyfit(t, f, 1)
print(f"normal  {m:+.2f} Hz/s  {b:.0f}")
m, b = ransac(t, f)
print(f"ransac  {m:+.2f} Hz/s  {b:.0f}")
print("verdad  -1.50 Hz/s  900")
```

### Traza

```text
normal  -2.37 Hz/s  985
ransac  -1.51 Hz/s  901
verdad  -1.50 Hz/s  900
```

El ajuste normal se desvía por los impostores. RANSAC recupera casi la recta verdadera.

### Reto

¿Qué probabilidad hay de que un par al azar sea limpio si el 80 % de los puntos son buenos?

### Solución

```python
p = 0.8 * 0.8                    # dos buenos
print(round(p, 2))
# probabilidad de fallar 20 veces seguidas
print(f"{(1 - p)**20:.1e}")
```

Salida:

```text
0.64
1.3e-09
```

## 5.13 Comprobar con la física: GPS

### Concepto intuitivo

Algunas balizas de T.MicroSat incluyen la posición que mide el propio satélite. Compararla con la órbita calculada es una comprobación **desde fuera** del decodificador.

### Fundamento

La posición viene en coordenadas **ECEF**: `X, Y, Z` en metros desde el centro de la Tierra. La distancia entre dos puntos es la raíz de la suma de cuadrados.

La app guarda la **diferencia** en kilómetros y no la posición, porque la posición del satélite en el instante de recepción ayuda a ubicar la estación. La interpretación de esos campos es propia; el operador no la ha confirmado.

### Esquema

```text
 GPS de la trama      orbita (TLE + hora)
      (X,Y,Z)              (x,y,z)
         \                   /
          +--- distancia ---+
                  |
         pequena: coherente
         grande : descartar
```

### Código Python

```python
import math

def distancia_km(a, b):
    return math.dist(a, b) / 1000   # metros

def evaluar(gps, orbita, limite=50):
    d = distancia_km(gps, orbita)
    if d >= limite:
        return None                 # no usar
    return round(d, 2)              # solo esto

orbita = (6_871_000.0, 0.0, 0.0)    # ficticia
bueno = (6_871_600.0, 700.0, 0.0)
malo = (6_871_000.0, 90_000.0, 0.0)
print(evaluar(bueno, orbita), "km")
print(evaluar(malo, orbita))
v = 7.6                             # km/s
print("1 s de error:", v, "km")
```

### Traza

```text
0.92 km
None
1 s de error: 7.6 km
```

Un satélite bajo avanza varios kilómetros por segundo. Un reloj atrasado un segundo ya produce una diferencia de ese tamaño, aunque todo lo demás esté bien.

### Reto

Si la diferencia es de 15 km y se debiera solo al reloj, ¿cuántos segundos serían?

### Solución

```python
print(round(15 / v, 1), "s")   # despeje
```

Salida:

```text
2.0 s
```

Es una hipótesis, no un diagnóstico: un TLE viejo produce el mismo síntoma.

---

[← Anterior](04-modulo-4-algoritmos-para-lo-que-se-oye.md) · [Índice](README.md) · [Siguiente →](06-modulo-6-la-aplicacion-completa.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
