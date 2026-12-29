[← Anterior](09-capitulo-9-el-fantasma-estadistico.md) · [Índice](README.md) · [Siguiente →](11-capitulo-11-leer-bajo-el-umbral.md)

# Capítulo 10: La baliza que hablaba en bits

> **Aviso de licencia.** `radiopases/kostka.py`, que se muestra en el capítulo 10 y en el Códice, incluye nombres, orden y tipos de campos de telemetría derivados de satnogs-decoders (Libre Space Foundation y colaboradores), reescritos en Python. Esas partes están bajo la licencia AGPL-3.0, no solo GPL. Origen: <https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders>. Texto: <https://www.gnu.org/licenses/agpl-3.0.html>.

## Escena 1: Un satélite, dos voces

El expediente de la mañana tenía un nombre propio: **KOSTKA**, un satélite pequeño de formato cúbico. Hablaba de dos maneras.

- Una baliza en **morse**, con unos pocos datos de salud.
- Telemetría en **paquetes digitales** a 9600 baudios.

—Dos voces del mismo testigo —dijo Vantor—. Escribirás un intérprete para cada una. Y una promesa que los gobierne.

NILO la leyó en la cabecera del módulo.

**Código real** · `radiopases/kostka.py`

```python
"""KOSTKA (OK0KST, NORAD 69935): baliza CW y telemetria
AX.25 G3RUH 9600 Bd.

Referencias de formato: cubesat.cz/telemetry-beacons
y la definicion publica kostka.ksy de
satnogs-decoders (campos CSV). El decodificador de
9600 Bd es propio (numpy): no depende de
gr_satellites. Nada se inventa: una trama solo
cuenta con CRC correcto e indicativos legibles, y
solo se atribuye a KOSTKA si aparece OK0KST en sus
direcciones."""
import datetime as dt, re
import numpy as np
from scipy.signal import (butter, sosfiltfilt, stft,
    firwin, fftconvolve, resample_poly)
from .cw import MORSE

NORAD = 69935
INDICATIVO = "OK0KST"
BAUD = 9600
FS = 48000
```

«Nada se inventa: una trama solo cuenta con comprobación correcta e indicativos legibles, y solo se atribuye a KOSTKA si aparece su indicativo en las direcciones».

Son tres puertas en serie: **integridad**, **forma** y **atribución**.

**Código real** · `radiopases/kostka.py`

```python
def es_kostka(norad, nombre=""):
    return int(norad or 0) == NORAD or "KOSTKA" in str(
        nombre or "").upper()
```

## Escena 2: El morse que se desvanece

**Código real** · `radiopases/kostka.py`

```python
def _tonos(x, fs, fmin=250, fmax=3000):
    """Tramos (t0, t1, f) donde hay un tono estrecho
    manipulado: pico por cuadro que se repite en la
    misma frecuencia."""
    f, t, Z = stft(x, fs, nperseg=4096,
        noverlap=4096 - 1024, padded=False)
    b = (f >= fmin) & (f <= fmax)
    f = f[b]
    P = np.abs(Z[b]) ** 2 + 1e-20
    # quita lineas fijas del equipo
    P = P / np.median(P, 1, keepdims=True)
    # quita cambios de nivel de banda ancha
    P = P / np.median(P, 0, keepdims=True)
    pico = P.argmax(0)
    fp = f[pico]
    fuerte = P[pico, np.arange(P.shape[1])] > 14.0
    paso = t[1] - t[0]
    w = int(round(6.0 / paso))
    cand = []
    for i0 in range(0, max(1, len(t) - w // 2), w // 3):
        sel = np.arange(i0, min(i0 + w, len(t)))
        s = sel[fuerte[sel]]
        if len(s) < 12:
            continue
        med = np.median(fp[s])
        cerca = s[np.abs(fp[s] - med) < 35]
        if len(cerca) >= 12 and len(cerca) >= 0.6 * len(
            s):
            cand.append([float(t[cerca[0]]),
                  float(t[cerca[-1]]),
                  float(np.median(fp[cerca]))])
    out = []
    for a, bb, fr in cand:
        if out and a <= out[-1][1] + 3.0 and abs(fr
            - out[-1][2]) < 45:
            out[-1][1] = max(out[-1][1], bb)
        else:
            out.append([a, bb, fr])
    return out
```

El satélite gira, y su señal crece y se apaga. El módulo `cw.py` no bastaba; KOSTKA tiene su propia cadena.

`_tonos` repite el blanqueo del capítulo 6, aquí dividiendo, y busca tramos donde el pico dominante **se queda quieto**: en ventanas de 6 s, al menos 12 cuadros fuertes y el 60 % de ellos a menos de 35 Hz de la mediana.

**Código real** · `radiopases/kostka.py`

```python
def _envolvente(x, fs, t0, t1, f0, bw=45.0):
    a = max(0, int(t0 * fs))
    b = min(len(x), int(t1 * fs))
    s = x[a:b]
    z = s * np.exp(-2j * np.pi * f0 * np.arange(len(s))
        / fs)
    z = sosfiltfilt(butter(4, bw, fs=fs, output="sos"), z)
    h = int(DT * fs)
    return a / fs, np.abs(z)[::h]
```

### La matemática de la envolvente compleja

Multiplicar por una exponencial compleja de frecuencia `f0` **traslada** el tono a cero:

```text
 z(t) = s(t) * exp(-2*pi*i * f0 * t)
```

Después, un filtro paso bajo estrecho deja solo lo que quedó cerca de cero. El módulo de `z` es la envolvente. Es otra forma de lo que en `cw.py` hacían el paso banda y Hilbert.

**Código real** · `radiopases/kostka.py`

```python
def _tramos(on):
    d = np.diff(np.r_[0, on.astype(np.int8), 0])
    return list(zip(np.flatnonzero(d == 1),
          np.flatnonzero(d == -1)))


def _marcas(e, k=0.5):
    """Marcas [(i0, i1)] con umbral local (la señal se
    desvanece) e histeresis. k = altura del umbral
    entre ruido y señal."""
    n = len(e)
    w = int(2.5 / DT)
    ruido = np.percentile(e, 30)
    alto = np.array([np.percentile(e[max(0,
                i - w // 2):i + w // 2],
            92) for i in range(0, n, 20)])
    alto = np.interp(np.arange(n), np.arange(0, n, 20),
        alto)
    th = np.maximum(ruido + k * (alto - ruido),
        ruido * 3.0)
    on = e > th
    flojo = e > np.maximum(0.65 * th, ruido * 2.5)
    # histeresis: lo que toca el umbral se mantiene
    # mientras siga alto
    for a, b in _tramos(flojo):
        i = np.flatnonzero(on[a:b])
        if len(i):
            on[a + i[0]:a + i[-1] + 1] = True
    # huecos de menos de 20 ms: parpadeo del
    # desvanecimiento
    for a, b in _tramos(~on):
        if b - a < 4:
            on[a:b] = True
    return [(a, b) for a,
        b in _tramos(on)
        if (b - a) * DT >= 0.03], th, ruido
```

Tres ideas contra el desvanecimiento:

1. **Umbral local.** El nivel alto se mide en ventanas de 2,5 s. Cuando la señal baja, el umbral baja con ella.
2. **Histéresis.** Hay dos umbrales. Se **entra** con el alto y se **permanece** mientras no se caiga del bajo. Evita que una marca se parta al temblar.
3. **Cerrar parpadeos.** Los huecos menores de 20 ms se rellenan.

**Experimento** · un umbral frente a dos

```python
import numpy as np
e = np.array([0, 2, 6, 4.5, 6, 4.2, 6, 2, 0,
              0, 4.5, 4.4, 0])

def tramos(on):
    d = np.diff(np.r_[0, on.astype(int), 0])
    return list(zip(
        np.flatnonzero(d == 1).tolist(),
        np.flatnonzero(d == -1).tolist()))

alto, bajo = 5.0, 3.5
print("un umbral :", tramos(e > alto))

on = e > alto
for a, b in tramos(e > bajo):
    i = np.flatnonzero(on[a:b])
    if len(i):
        on[a + i[0]:a + i[-1] + 1] = True
print("histeresis:", tramos(on))
```

Salida:

```text
un umbral : [(2, 3), (4, 5), (6, 7)]
histeresis: [(2, 7)]
```

Con un umbral, la señal temblorosa se parte en tres. Con histéresis es una sola marca. El bulto final, que nunca tocó el umbral alto, no cuenta.

**Código real** · `radiopases/kostka.py`

```python
def _leer_marcas(ms):
    """ms: [(t0, dur)]. Devuelve lista de letras [{c,
    sim, t0, t1, hueco}] y la unidad estimada (s)."""
    dur = np.array([d for _, d in ms])
    gaps = np.array([ms[i + 1][0] - ms[i][0] - ms[i][1]
          for i in range(len(ms) - 1)])
    corto = dur[dur < 0.11]; hueco = gaps[gaps < 0.12]
    if len(corto) < 2 or len(hueco) < 3:
        return [], None
    # el umbral acorta marcas y alarga huecos por igual
    unidad = float((np.median(corto) + np.median(hueco))
        / 2)
    letras = []; sim = ""; ini = ms[0][0]; antes = 99.0
    for i, (t, d) in enumerate(ms):
        if not sim:
            ini = t
        sim += "." if d < 2.0 * unidad else "-"
        g = gaps[i] if i < len(gaps) else 99.0
        if g > 2.0 * unidad:
            letras.append({"c": MORSE.get(sim,
                    "=" if sim == "-...-" else "?"),
                  "sim": sim, "t0": ini, "t1": t + d,
                  "hueco": antes})
            sim = ""; antes = g
    return letras, unidad


def _texto(letras, unidad):
    s = ""
    for k, l in enumerate(letras):
        if k and l["hueco"] > 5.0 * unidad:
            s += " "
        s += "=" if l["sim"] == "-...-" else l["c"]
    return s
```

La unidad se estima aquí de **otra** manera: promedia la mediana de las marcas cortas y la de los huecos cortos. El comentario explica la astucia: un umbral mal puesto **acorta las marcas y alarga los huecos** en la misma cantidad. Al promediar, el error se cancela.

El texto `-...-` se escribe como `=`, un separador usado en morse.

### Interpretar el mensaje

**Código real** · `radiopases/kostka.py`

```python
def interpretar_cw(texto):
    """Interpreta 'DE OK0KST = U<min>R<n>T<c>P<c> AR'.
    Acepta mensajes parciales; solo da un campo si
    sus digitos son limpios."""
    s = re.sub(r"\s+", "", texto.upper())
    r = {"indicativo": INDICATIVO
        if re.search(r"[O0]K0KS|K0KST", s) else None,
        "campos": {}, "completo": False}
    for clave, patron in (("uptime_min",
          r"U(\d{2,8})(?=R)"),
        ("reinicios", r"R(\d{1,5})(?=T)"),
        ("temp_mcu_c", r"T(-?\d{1,3})(?=P)"),
        ("temp_pa_c", r"P(-?\d{1,3})(?=[A-Z=]|$)")):
        m = re.search(patron, s)
        if m:
            r["campos"][clave] = int(m.group(1))
    # la 'U' (..-) se lee A, S o E si el desvanecimiento
    # le come un trozo
    if "uptime_min" not in r["campos"]:
        m = re.search(r"=[A-Z?]{1,2}?(\d{4,8})(?=R\d)", s)
        if m:
            r["campos"]["uptime_min"] = int(m.group(1))
            r["u_inferida"] = True
    # sin '=': solo con 6 o mas digitos seguidos de R<n>T
    if "uptime_min" not in r["campos"]:
        m = re.search(r"(\d{6,8})(?=R\d{1,3}T)", s)
        if m:
            r["campos"]["uptime_min"] = int(m.group(1))
            r["u_inferida"] = True
    r["completo"] = bool(r["indicativo"]
        and len(r["campos"]) == 4)
    return r
```

La baliza tiene un formato conocido:

```text
 DE OK0KST = U<min> R<n> T<c> P<c> AR
```

Minutos encendido, reinicios y dos temperaturas.

Cada campo se busca por separado, con una **anticipación** `(?=R)` que exige lo que debe venir detrás. Un mensaje a medias entrega los campos limpios y calla los demás. El indicativo tolera que el cero se lea como la letra O.

Cuando la `U` se perdió, hay dos intentos de recuperarla por el contexto, y el resultado queda marcado con `u_inferida`. La inferencia **se declara**.

## Escena 3: El parlamento de las lecturas

**Código real** · `radiopases/kostka.py`

```python
def _recuperar_debiles(e, ms_idx, th, ruido, unidad):
    """Busca puntos desvanecidos dentro de los huecos:
    energia sostenida >=25 ms muy por encima del
    ruido, con separacion de elemento (~1 unidad)
    respecto a la marca vecina. Devuelve las marcas
    añadidas. Es una INFERENCIA y se rotula asi."""
    u = unidad / DT; nuevas = []
    for k in range(len(ms_idx) - 1):
        a = ms_idx[k][1]; b = ms_idx[k + 1][0]
        if b - a < 2.6 * u:
            continue
        zona = e[a + int(0.5 * u):b - int(0.5 * u)]
        if len(zona) < int(0.7 * u):
            continue
        nivel = max(2.0 * ruido, 0.45 * th[a])
        for i0, i1 in _tramos(zona > nivel):
            if 0.45 * u <= i1 - i0 <= 1.6 * u:
                nuevas.append((a + int(0.5 * u) + i0,
                      a + int(0.5 * u) + i1))
    return nuevas
```

Esta función busca puntos **desvanecidos** dentro de huecos demasiado largos: energía sostenida, muy por encima del ruido, con la duración de un punto. Su docstring lo dice sin rodeos: es una **inferencia** y se rotula así.

**Código real** · `radiopases/kostka.py`

```python
AJUSTES = [(bw, k) for bw in (35.0, 45.0, 60.0,
      80.0) for k in (0.25, 0.32, 0.4, 0.5)]
```

**Código real** · `radiopases/kostka.py`

```python
def _lectura(x, fs, t0, t1, f0, bw, k):
    ini, e = _envolvente(x, fs, t0 - 8, t1 + 8, f0, bw)
    if len(e) < 200:
        return None
    idx, th, ruido = _marcas(e, k)
    if len(idx) < 15:
        return None
    a_ms = lambda lista: [(ini + a * DT, (b - a) * DT)
        for a, b in lista]
    letras, unidad = _leer_marcas(a_ms(idx))
    if not letras or not (0.035 <= unidad <= 0.13):
        return None
    literal = _texto(letras, unidad)
    dur = np.array([(b - a) * DT for a, b in idx])
    regular = float((((dur > .5 * unidad)
            & (dur < 1.6 * unidad))
          | ((dur > 2.2 * unidad) & (dur < 4.0 * unidad)))
        .mean())
    ls = [c for c in literal if c not in " ?="]
    if regular < 0.7 or len(set(ls)) < 4 or sum(c
        in "ETIN" for c in ls) > 0.6 * max(len(ls), 1):
        return None
    debiles = _recuperar_debiles(e, idx, th, ruido,
        unidad)
    texto_rec = None
    if debiles:
        l2, _ = _leer_marcas(a_ms(sorted(idx + debiles)))
        texto_rec = _texto(l2, unidad)
    return {"literal": literal, "recuperado": texto_rec,
        "unidad": unidad, "marcas": len(idx),
        "t0": a_ms(idx)[0][0],
        "t1": ini + idx[-1][1] * DT,
        "puntos": [round(ini + a * DT, 2) for a,
          _ in debiles]}
```

Cada **ajuste** combina un ancho de filtro y una altura de umbral: 4 por 4, dieciséis lecturas. Cada una se descarta si sus duraciones son irregulares o si parece ruido de letras cortas.

**Código real** · `radiopases/kostka.py`

```python
def decodificar_cw(x, fs=FS):
    """Transmisiones CW de KOSTKA. Se leen con varios
    filtros y umbrales; cada campo se decide por
    mayoria y se informa en cuantas lecturas
    aparece. 'literales' cuenta las lecturas SIN
    recuperar puntos desvanecidos."""
    res = []
    for t0, t1, f0 in _tonos(x, fs):
        lecturas = [r for r in (_lectura(x, fs, t0, t1,
                f0, bw, k) for bw, k in AJUSTES) if r]
        if not lecturas:
            continue
        votos = {}; indic = 0; u_limpia = False
        for r in lecturas:
            lit = interpretar_cw(r["literal"])
            rec = interpretar_cw(r["recuperado"]) if r[
                "recuperado"] else {"campos": {},
                "indicativo": None}
            indic += bool(lit["indicativo"]
                or rec["indicativo"])
            u_limpia |= any("uptime_min" in d["campos"]
                and not d.get("u_inferida") for d in (lit,
                  rec) if d.get("campos"))
            for clave in set(lit["campos"]) | set(
                rec["campos"]):
                for val in {lit["campos"].get(clave),
                    rec["campos"].get(clave)} - {None}:
                    v = votos.setdefault(clave,
                        {}).setdefault(val, [0, 0])
                    v[0] += 1
                    v[1] += lit["campos"].get(
                        clave) == val
        campos, detalle = {}, {}
        for clave, vs in votos.items():
            orden = sorted(vs.items(),
                key=lambda kv: (-kv[1][0], -kv[1][1]))
            val, (n, nlit) = orden[0]
            seguro = n >= 2 and (len(orden) == 1
                or n >= 2 * orden[1][1][0])
            detalle[clave] = {"valor": val, "lecturas": n,
                "literales": nlit, "de": len(lecturas),
                "firme": bool(seguro),
                "otros": {str(a): b[0] for a,
                  b in orden[1:4]}}
            if seguro:
                campos[clave] = val
        if not indic and len(campos) < 2:
            continue
        calidad = lambda r: (
            len(interpretar_cw(r["literal"])["campos"]),
            -r["literal"].count("?"),
            bool(interpretar_cw(r["literal"])[
                "indicativo"]), r["marcas"])
        m = max(lecturas, key=calidad)
        res.append({"t0": round(m["t0"], 1),
              "t1": round(m["t1"], 1),
              "tono_hz": round(f0),
              "wpm": round(1.2 / m["unidad"], 1),
              "marcas": m["marcas"],
              "texto_literal": m["literal"],
              "texto_recuperado": m["recuperado"],
              "puntos_recuperados": m["puntos"],
              "lecturas": len(lecturas),
              "textos": sorted({r["literal"]
                  for r in lecturas}),
              "indicativo": INDICATIVO if indic else None,
              "campos": campos, "detalle": detalle,
              "u_inferida": "uptime_min" in campos
              and not u_limpia,
              "completo": bool(indic)
              and len(campos) == 4})
    return res
```

### La votación

Para cada campo se cuenta cuántas lecturas propusieron cada valor, y cuántas de ellas **sin** recuperar puntos. Se ordena por votos. El valor es **firme** si:

- Aparece al menos 2 veces, y
- No hay otro, o el ganador **duplica** al segundo.

Solo los firmes pasan a `campos`. Los demás quedan en `detalle`, con sus alternativas a la vista.

—Dieciséis testigos de acuerdo —celebró NILO.

—¿Cuántas grabaciones tienes?

—Una.

—¿Son entonces dieciséis testigos independientes?

NILO tardó en contestar.

—No. Es **el mismo testigo** interrogado de dieciséis formas. El voto me protege de un ajuste desafortunado. No me protege de un error que esté en la grabación misma.

—Dilo así siempre.

**Experimento** · la regla del voto firme

```python
def decidir(votos):
    orden = sorted(votos.items(),
                   key=lambda kv: -kv[1])
    val, n = orden[0]
    firme = n >= 2 and (
        len(orden) == 1 or n >= 2 * orden[1][1])
    return val, "firme" if firme else "dudoso"

for v in ({1520: 9}, {1520: 9, 1528: 3},
          {1520: 5, 1528: 4}, {1520: 1}):
    print(v, "->", *decidir(v))
```

Salida:

```text
{1520: 9} -> 1520 firme
{1520: 9, 1528: 3} -> 1520 firme
{1520: 5, 1528: 4} -> 1520 dudoso
{1520: 1} -> 1520 dudoso
```

Es una maqueta de la regla, sin el desempate por lecturas literales.

**Código real** · `radiopases/kostka.py`

```python
def decodificar_cw_completo(x, fs=FS):
    """Tono estable (con Doppler corregido) y, si no
    sale nada, tono que deriva (sintonia sin
    Doppler): cwglide lo fija a 700 Hz."""
    res = decodificar_cw(x, fs)
    if res or fs != FS:
        return res
    from . import cwglide
    for g in cwglide.buscar(x):
        tt, ff = g["_traza"]
        a = max(0.0, g["t0"] - 2)
        b = min(len(x) / fs, g["t1"] + 2)
        y = cwglide.bajar_tono(x, (tt, ff), a, b)
        # margen de ruido para estimar el umbral
        sil = np.random.default_rng(0).normal(0, 0.01,
            8 * fs)
        for r in decodificar_cw(np.r_[sil, y, sil], fs):
            r.update({"t0": round(a + r["t0"] - 8, 1),
                  "t1": round(a + r["t1"] - 8, 1),
                  "puntos_recuperados": [],
                  "deriva": True})
            res.append(r)
    return res


def arranque_estimado(utc_msg, uptime_min):
    return utc_msg - dt.timedelta(minutes=int(uptime_min))
```

Si el tono es estable, basta. Si no sale nada, se usa `cwglide` para enderezarlo y se añade **ruido artificial** muy débil antes y después, para que el umbral tenga de qué medir el silencio. En esas lecturas se desactivan los puntos recuperados y se marca `deriva`.

`arranque_estimado` resta los minutos encendido a la hora del mensaje: una estimación de cuándo se reinició el satélite.

## Escena 4: La segunda voz

Ahora, los bits. El protocolo es **AX.25**, enviado a 9600 baudios con un esquema de radioaficionados llamado **G3RUH**. Hay que deshacer varias capas en orden:

```text
 radio -> discriminador -> bits en bruto
   -> descrambler -> NRZI -> banderas
   -> quitar relleno -> bytes -> CRC
   -> direcciones -> texto
```

### Capa 1: la bandera y el relleno

Cada trama empieza y termina con la **bandera** `01111110`: seis unos seguidos.

—¿Y si los datos contienen seis unos?

Se evita con **relleno de bits**: el emisor inserta un cero después de cada cinco unos seguidos. Dentro de los datos nunca aparecen seis. El receptor quita esos ceros.

### Capa 2: la comprobación CRC

**Código real** · `radiopases/kostka.py`

```python
_TABLA = []
for _i in range(256):
    _c = _i
    for _ in range(8):
        _c = (_c >> 1) ^ 0x8408 if _c & 1 else _c >> 1
    _TABLA.append(_c)


def crc16_x25(datos):
    c = 0xFFFF
    for b in datos:
        c = (c >> 8) ^ _TABLA[(c ^ b) & 0xFF]
    return c ^ 0xFFFF
```

Un **CRC** trata los datos como un polinomio con coeficientes 0 y 1, y calcula el **resto** de dividirlo entre un polinomio fijo. En esa aritmética, sumar es la operación XOR.

El valor `0x8408` es el polinomio CRC-16 de CCITT escrito **al revés**, porque AX.25 envía primero el bit menos significativo.

La tabla es una optimización clásica: el efecto de procesar 8 bits depende solo de un byte, y hay 256 posibles. Se **precalculan** una vez. Después, cada byte cuesta una consulta en lugar de 8 vueltas. Memoria a cambio de tiempo.

**Experimento** · el valor de referencia del CRC

```python
from radiopases.kostka import crc16_x25

print(hex(crc16_x25(b"123456789")))

d = bytearray(b"MENSAJE DE PRUEBA")
c = crc16_x25(d)
d[3] ^= 0x01            # un solo bit
print(crc16_x25(d) != c)
```

Salida:

```text
0x906e
True
```

`0x906e` es el valor de comprobación publicado para esta variante, llamada CRC-16/X.25. Un solo bit cambiado altera el resultado.

**Código real** · `radiopases/kostka.py`

```python
def _indicativo(c7):
    if any(v & 1 for v in c7[:6]):
        return None
    s = "".join(chr(v >> 1) for v in c7[:6]).rstrip()
    if not re.fullmatch(r"[A-Z0-9]{2,6}", s):
        return None
    ssid = (c7[6] >> 1) & 0x0F
    return s + (f"-{ssid}" if ssid else "")


def parsear_ax25(b):
    """Trama sin CRC -> dict {destino, origen, via,
    control, pid, info} o None si las direcciones no
    son legibles."""
    if len(b) < 16:
        return None
    dirs = []; i = 0
    while i + 7 <= len(b) and len(dirs) < 10:
        c = _indicativo(b[i:i + 7])
        if not c:
            return None
        usado = bool(b[i + 6] & 0x80)
        fin = b[i + 6] & 1
        i += 7
        dirs.append((c, usado))
        if fin:
            break
    else:
        return None
    if len(dirs) < 2 or i >= len(b):
        return None
    ctl = b[i]; i += 1; pid = None
    if (ctl & 0x13) in (0x03, 0x13) or not ctl & 1:
        if i < len(b):
            pid = b[i]; i += 1
    return {"destino": dirs[0][0], "origen": dirs[1][0],
        "via": [d + ("*" if u else "") for d,
          u in dirs[2:]], "control": ctl, "pid": pid,
        "info": bytes(b[i:])}
```

Cada dirección ocupa 7 bytes: 6 caracteres desplazados y uno con el **SSID**, un número de 0 a 15, y banderas. El bit más bajo del séptimo byte indica **la última** dirección.

El bucle `while` tiene un `else`. En Python, el `else` de un bucle se ejecuta cuando la condición se agota **sin** haber hecho `break`. Aquí significa: «nunca encontré la marca de última dirección», y la trama se rechaza.

**Código real** · `radiopases/kostka.py`

```python
def _tramas_en_bits(bits):
    """bits ya descifrados (0/1). Busca banderas 0x7E,
    quita bits de relleno y devuelve [(pos_bit,
    bytes_sin_crc)] con CRC valido."""
    if len(bits) < 200:
        return []
    v = np.packbits  # alias
    bandera = np.array([0, 1, 1, 1, 1, 1, 1, 0], np.int8)
    m = np.ones(len(bits) - 7, bool)
    for k in range(8):
        m &= bits[k:len(bits) - 7 + k] == bandera[k]
    pos = np.flatnonzero(m); out = []
    for p, q in zip(pos[:-1], pos[1:]):
        n = q - (p + 8)
        if not (144 <= n <= 3400):
            continue
        s = bits[p + 8:q].tobytes()
        if b"\x01" * 7 in s:
            continue
        s = s.replace(b"\x01\x01\x01\x01\x01\x00",
            b"\x01\x01\x01\x01\x01")
        if len(s) % 8:
            continue
        datos = v(np.frombuffer(s, np.uint8),
            bitorder="little").tobytes()
        if crc16_x25(datos[:-2]) == datos[-2] | (
            datos[-1] << 8):
            out.append((int(p), datos[:-2]))
    return out
```

El orden es: localizar todas las banderas con una comparación vectorizada; para cada par vecino, descartar longitudes imposibles y secuencias de siete unos, quitar el relleno, exigir múltiplo de 8 bits, empaquetar y comprobar el CRC.

Los bits se tratan como bytes que valen 0 o 1, de modo que quitar el relleno es un `replace` de cadenas de bytes, rápido porque está programado en C.

La línea `v = np.packbits` crea un alias que solo acorta el nombre.

### Capa 3: NRZI y descrambler

**Código real** · `radiopases/kostka.py`

```python
def _descifrar(niveles):
    """niveles recibidos 0/1 -> descrambler G3RUH (1 +
    x^12 + x^17) -> NRZI (cambio = 0)."""
    d = niveles.copy()
    d[12:] ^= niveles[:-12]
    d[17:] ^= niveles[:-17]
    b = np.ones_like(d); b[1:] = (d[1:] == d[:-1])
    return b
```

**NRZI** codifica la información en los **cambios**: aquí, un cambio de nivel es un 0 y mantenerlo es un 1. Así no importa si la señal llega invertida.

El **aleatorizador** G3RUH mezcla los bits para que no haya largos tramos iguales, que arruinarían la sincronización. El receptor lo deshace:

```text
 d[n] = r[n] XOR r[n-12] XOR r[n-17]
```

Es **autosincronizante**: solo usa los bits **recibidos**, sin clave ni punto de partida. El precio: un bit erróneo contamina tres.

## Escena 5: De la onda al bit

**Código real** · `radiopases/kostka.py`

```python
def _blanda(disc, fs):
    """Discriminador -> señal sin continua (desfase de
    frecuencia / deriva Doppler residual)."""
    w = int(fs * 0.012) | 1
    c = np.cumsum(np.r_[0.0, disc])
    media = (c[w:] - c[:-w]) / w
    media = np.r_[np.full(w // 2, media[0]), media,
        np.full(len(disc) - len(media) - w // 2,
          media[-1])]
    return disc - media
```

El **discriminador** mide la frecuencia de la señal FM. Un error de sintonía o el Doppler residual aparecen como un desplazamiento constante. Restar la media móvil de 12 ms lo quita. Se calcula con suma acumulada, como en el capítulo 7.

**Código real** · `radiopases/kostka.py`

```python
def _muestrear(y, fs, corte):
    """Filtro adaptado y decision de simbolos en 10
    fases y 3 relojes. Genera los niveles 0/1 de
    cada combinacion."""
    h = firwin(int(fs / BAUD * 8) | 1, corte, fs=fs)
    s = fftconvolve(y, h, "same")
    paso = fs / BAUD
    for ppm in (0, -60, 60):
        p = paso * (1 + ppm * 1e-6)
        for fase in range(10):
            t = np.arange(fase * paso / 10, len(s) - 2, p)
            i = t.astype(np.int64); a = t - i
            yield (s[i] * (1 - a) + s[i + 1]
                * a > 0).view(np.uint8).copy()
```

A 48 000 muestras y 9600 baudios hay **cinco muestras por bit**. Pero no se sabe dónde empieza cada bit, ni si los relojes coinciden.

La solución es probar: 10 desfases y 3 velocidades de reloj, con una diferencia de ±60 partes por millón. Para tomar un valor entre dos muestras, se **interpola**. La función usa `yield`: es un **generador**, que entrega una combinación a la vez sin guardar las treinta en memoria.

**Código real** · `radiopases/kostka.py`

```python
def decodificar_g3ruh(senal, fs, es_iq, bloque_s=20.0,
    progreso=None):
    """senal: IQ complejo (es_iq) o audio del
    discriminador FM sin filtro de voz. Devuelve
    tramas unicas con CRC valido."""
    n = len(senal)
    paso = int(bloque_s * fs)
    solape = int(1.5 * fs)
    halladas = []
    cortes_canal = (7500.0, 10000.0) if es_iq else (None,)
    for a in range(0, max(1, n - solape), paso):
        tramo = senal[a:a + paso + solape]
        if progreso:
            progreso(min(1.0, a / max(n, 1)))
        if len(tramo) < fs:
            continue
        for canal in cortes_canal:
            if es_iq:
                z = np.asarray(tramo, np.complex128)
                if canal < fs / 2 * 0.95:
                    z = fftconvolve(z,
                        firwin(129, canal, fs=fs), "same")
                disc = np.r_[0.0,
                    np.angle(z[1:] * np.conj(z[:-1]))]
            else:
                disc = np.asarray(tramo, np.float64)
            y = _blanda(disc, fs)
            for corte in (4800.0, 6000.0):
                for niv in _muestrear(y, fs, corte):
                    for p, datos in _tramas_en_bits(
                        _descifrar(niv).view(np.int8)):
                        halladas.append((a / fs + p
                              / BAUD, datos))
    halladas.sort(key=lambda t: t[0]); unicas = []
    for t, d in halladas:
        previa = next((u for u in unicas
              if u["datos"] == d
              and abs(u["t"] - t) < 1.0), None)
        if previa:
            previa["veces"] += 1
        else:
            unicas.append({"t": t, "datos": d,
                  "veces": 1})
    return unicas
```

Se procesa en **bloques** de 20 s que se **solapan** 1,5 s, para que ninguna trama quede cortada en una frontera sin aparecer entera en algún bloque.

Con IQ, el discriminador es el ángulo entre muestras consecutivas:

```text
 disc[n] = angulo( z[n] * conjugado(z[n-1]) )
```

Se prueban 2 filtros de canal, 2 filtros de bits y 30 muestreos: 120 intentos por bloque. La misma trama se halla muchas veces; las copias cercanas en el tiempo se unen y se cuentan en `veces`.

—Ciento veinte billetes de lotería por bloque —dijo NILO—. Por eso el CRC solo no basta.

**Código real** · `radiopases/kostka.py`

```python
def clasificar_tramas(unicas, mi_indicativo=""):
    """Separa: kostka (OK0KST en las direcciones),
    otras (AX.25 legible) y descartadas (CRC por
    azar: sin direcciones)."""
    kos, otras, descartadas = [], [], 0
    for u in unicas:
        ax = parsear_ax25(u["datos"])
        if not ax:
            descartadas += 1; continue
        calls = [ax["destino"],
            ax["origen"]] + [v.rstrip("*")
            for v in ax["via"]]
        base = [c.split("-")[0] for c in calls]
        f = {"t": round(u["t"], 2),
            "destino": ax["destino"],
            "origen": ax["origen"], "via": ax["via"],
            "pid": ax["pid"], "control": ax["control"],
            "bytes": len(u["datos"]), "veces": u["veces"],
            "hex": u["datos"].hex(),
            "info_texto": ax["info"].decode("utf-8",
              "replace").rstrip("\x00\r\n")}
        if INDICATIVO in base:
            es_digi = any(v.rstrip("*").split("-")[
                  0] == INDICATIVO for v in ax["via"])
            f[
                "tipo"
              ] = "digipeater" if es_digi else "baliza"
            f["usa_mi_indicativo"] = bool(
                mi_indicativo
              ) and mi_indicativo.upper() in base
            if not es_digi:
                f["telemetria"] = parsear_telemetria(
                    f["info_texto"])
            kos.append(f)
        else:
            otras.append(f)
    return kos, otras, descartadas
```

Aquí está la tercera puerta. Las tramas se reparten en: **de KOSTKA**, **otras** legibles y **descartadas**, que pasaron el CRC pero no tienen direcciones. Incluso el número de descartadas se informa.

## Escena 6: El banco de pruebas

—No tienes una grabación de KOSTKA a mano —dijo Vantor—. ¿Cómo sabes que tus siete capas encajan?

—Construiré el emisor. Cada capa al revés.

**Experimento** · un emisor completo y el control

```python
import numpy as np
from radiopases import kostka as k

def direccion(ind, ultima=False):
    b = [ord(c) << 1 for c in ind.ljust(6)]
    return bytes(b + [0x60 | int(ultima)])

d = (direccion("CQ") +
     direccion("N0CALL", True) +
     b"\x03\xf0" + b"PRUEBA DEL LIBRO")
c = k.crc16_x25(d)
d += bytes([c & 255, c >> 8])

bits = np.unpackbits(np.frombuffer(d, np.uint8),
                     bitorder="little")
relleno, unos = [], 0
for bit in bits:
    relleno.append(int(bit))
    unos = unos + 1 if bit else 0
    if unos == 5:
        relleno.append(0); unos = 0
F = [0, 1, 1, 1, 1, 1, 1, 0]
todo = F * 40 + relleno + F * 40

nivel, nrzi = 0, []
for bit in todo:
    if bit == 0:
        nivel ^= 1
    nrzi.append(nivel)
sal = []
for n, v in enumerate(nrzi):       # scrambler
    a = sal[n - 12] if n >= 12 else 0
    b = sal[n - 17] if n >= 17 else 0
    sal.append(v ^ a ^ b)

onda = np.repeat(np.array(sal) * 2.0 - 1, 5)
rng = np.random.default_rng(2)
hueco = np.zeros(48000)
x = np.r_[hueco, onda, hueco]
x += rng.standard_normal(len(x)) * 0.3

u = k.decodificar_g3ruh(x, 48000, es_iq=False)
kos, otras, malas = k.clasificar_tramas(u)
for f in otras:
    print(f["origen"], ">", f["destino"])
    print(f["info_texto"])
    print("halladas", f["veces"], "veces")
print("atribuidas a KOSTKA:", len(kos))

ruido = rng.standard_normal(48000 * 10)
u = k.decodificar_g3ruh(ruido, 48000, False)
_, otras, malas = k.clasificar_tramas(u)
print("ruido -> legibles:", len(otras),
      "| solo CRC por azar:", malas)
```

Salida:

```text
N0CALL > CQ
PRUEBA DEL LIBRO
halladas 37 veces
atribuidas a KOSTKA: 0
ruido -> legibles: 0 | solo CRC por azar: 0
```

La trama sale intacta. Como su remitente no es KOSTKA, **no se le atribuye**: queda entre las «otras».

La señal del banco es ideal: forma rectangular, relojes perfectos y sin radio de por medio. Al principio del proyecto, este decodificador solo se había probado así, con señales sintéticas. Una prueba sintética demuestra coherencia entre emisor y receptor **escritos por quien entiende lo mismo**. Si ambos comparten un malentendido, la prueba pasa igual.

## Escena 7: La telemetría

**Código real** · `radiopases/kostka.py`

```python
def _c(nombre, etiqueta, unidad="", escala=1.0):
    return (nombre, etiqueta, unidad, escala)


_T = 0.01
```

El contenido de las tramas es texto separado por comas. Cada clase de mensaje tiene sus campos. El módulo describe cada uno con una **tupla**: nombre, etiqueta, unidad y escala.

**Código real** · `radiopases/kostka.py`

```python
_MRG = [_c("id", "Tipo"),
    _c("uptime", "Encendido desde el último arranque",
      "s"), _c("uptime_tot", "Encendido total", "s"),
    _c("reset_cnt", "Reinicios"),
    _c("rf_reset_cnt", "Reinicios del radio"),
    _c("temp_mcu", "Temperatura MCU", "°C", _T),
    _c("temp_rf", "Temperatura radio", "°C", _T),
    _c("temp_pa", "Temperatura amplificador", "°C", _T),
    _c("digi_cnt", "Mensajes repetidos (digipeater)"),
    _c("last_digi", "Último usuario del digipeater"),
    _c("rx_cnt", "Paquetes recibidos"),
    _c("tx_cnt", "Paquetes transmitidos"),
    _c("rssi", "RSSI instantáneo", "dBm"),
    _c("rssi_dcd", "RSSI en el preámbulo", "dBm")]
_OBC = [_c("sys_stat", "Estado del sistema"),
    _c("opmode", "Modo de operación"),
    _c("cpu", "Uso de CPU", "%"),
    _c("uptime", "Encendido desde el arranque", "s"),
    _c("uptime_tot", "Encendido total", "s"),
    _c("unix_time", "Hora Unix a bordo", "s"),
    _c("last_err", "Último error / causa de reinicio")]
_EPS = [_c("uptime", "Encendido desde el reinicio", "s"),
    _c("uptime_tot", "Encendido total", "s"),
    _c("reset_cnt", "Reinicios"),
    _c("temp_board", "Temperatura placa EPS", "°C"),
    _c("temp_bat", "Temperatura batería", "°C"),
    _c("bat_charge", "Carga de batería", "%"),
    _c("bat_in", "Corriente de entrada batería", "mA"),
    _c("bat_out", "Corriente de salida batería", "mA"),
    _c("unreg", "Bus sin regular", "mV")] + [_c(f"ch{i}",
      f"Corriente canal {i}", "mA") for i in range(1, 7)]
_SOL_N = [f"temp_{a}" for a in ("xp", "xn", "yp", "yn",
      "zp")] + [f"volt_{a}" for a in ("xp", "xn", "yp",
      "yn", "zp")]
```

Es **programación guiada por datos**: en lugar de escribir código para cada campo, se escribe una tabla y un solo bucle que la interpreta. Añadir un campo es añadir una línea.

**Código real** · `radiopases/kostka.py`

```python
def _num(v):
    try:
        return int(v)
    except ValueError:
        try:
            return float(v)
        except ValueError:
            return v


def parsear_telemetria(texto):
    """Devuelve {tipo,
    campos:[{nombre,etiqueta,unidad,valor,crudo}],
    aviso}. Si el CSV no encaja, entrega los campos
    crudos."""
    p = [v.strip() for v
        in texto.strip().rstrip("\x00").split(",")]
    pref = p[0] if p else ""
    tipo, defs, cuerpo = None, None, p
    if pref == "OBC":
        tipo, cuerpo = "Computador de a bordo (OBC)", p[
            1:]
        defs = _OBC + [_c("temp_mcu", "Temperatura MCU",
              "°C", _T),
            _c("temp_ext", "Temperatura de placa", "°C",
              _T), _c("reset_cnt", "Reinicios")]
    elif pref == "EPS":
        tipo, cuerpo = "Sistema de energía (EPS)", p[1:]
        defs = _EPS + [_c("gnd_wdt",
              "Temporizador de vigilancia de tierra")]
    elif pref == "SOL":
        tipo, cuerpo = "Paneles solares (SOL)", p[1:]
        defs = [_c(n, ("Temperatura " if n[0] == "t"
                else "Voltaje ") + n[-2:].upper(),
              "°C" if n[0] == "t" else "V",
              0.01 if n[0] == "t" else 0.00001)
            for n in _SOL_N]
    elif pref == "MRG" or (pref == "U" and len(p) == 14):
        tipo, defs = "Transceptor UHF", _MRG
    elif pref in ("ATR", "IMU"):
        tipo, cuerpo = f"Baliza {pref}", p[1:]; defs = []
    elif len(p) == 9:
        tipo = ("Computador de a bordo (OBC, formato "
            "antiguo)")
        defs = _OBC + [_c("temp_mcu", "Temperatura MCU",
              "°C"), _c("temp_ext",
              "Temperatura de placa", "°C")]
    elif len(p) == 15:
        tipo, defs = (
            "Sistema de energía (EPS, formato antiguo)",
            _EPS)
    elif len(p) == 10:
        tipo = "Paneles solares (SOL, formato antiguo)"
        defs = [_c(n, ("Temperatura " if n[0] == "t"
                else "Voltaje ") + n[-2:].upper(),
              "°C" if n[0] == "t" else "V")
            for n in _SOL_N]
    if tipo is None:
        return {"tipo": "Mensaje de texto", "campos": [],
            "aviso": ""}
    aviso = ("" if not defs or len(cuerpo) == len(defs)
        else f"Se esperaban {len(defs)} campos y "
        f"llegaron {len(cuerpo)}: revisa el texto "
        f"original.")
    campos = []
    for k, v in enumerate(cuerpo):
        nombre, etiqueta, unidad, escala = defs[
            k] if k < len(defs) else (f"campo_{k + 1}",
            f"Campo {k + 1}", "", 1.0)
        val = _num(v)
        if isinstance(val, (int, float)):
            if nombre in ("rssi", "rssi_dcd"):
                val = val / 2 - 134
            elif escala != 1.0:
                val = round(val * escala, 2)
        campos.append({"nombre": nombre,
              "etiqueta": etiqueta, "unidad": unidad,
              "valor": val, "crudo": v})
    return {"tipo": tipo, "campos": campos,
        "aviso": aviso}
```

`_num` prueba entero, luego decimal, y si no, deja el texto.

`parsear_telemetria` identifica el tipo por el prefijo y, en mensajes sin prefijo reconocible, por la **cantidad** de campos. Esto último es una heurística: otro mensaje con el mismo número de comas se interpretaría igual.

Cada campo conserva `valor`, ya convertido, y `crudo`, tal como llegó. Si faltan o sobran campos, hay un aviso. La señal de radio recibida, `rssi`, se convierte con `valor / 2 - 134`, la fórmula del formato del satélite.

## Bitácora del capítulo

- Integridad, forma y atribución son tres preguntas distintas.
- La histéresis evita que una señal temblorosa se fragmente.
- Votar entre ajustes no crea evidencia nueva.
- Una inferencia debe llevar etiqueta.
- El relleno de bits reserva un patrón para las fronteras.
- Una tabla precalculada cambia memoria por tiempo.
- Un código autosincronizante no necesita clave, pero propaga errores.
- Un generador produce los casos uno a uno.
- Probar con tu propio emisor no prueba que hayas entendido el protocolo.

### Ejercicios del aprendiz

1. Aplica el relleno a la secuencia `111111111111`.
2. ¿Por qué NRZI resiste que se inviertan los niveles?

Primera: `11111011111011`. Segunda: invertir todos los niveles no cambia **dónde** hay cambios.

## Epílogo del capítulo

La grabación real de aquel pase era mucho peor que la del banco. El decodificador no devolvió una sola trama.

—Sé que algo sonó ahí —dijo NILO—. Pero ninguna suma de verificación sale correcta. Un bit mal basta para perderlo todo.

—Entonces la pregunta cambia. Ya no es «¿qué dice cada bit?».

—¿Cuál es?

—«De todos los mensajes posibles, ¿cuál explica **mejor** lo que recibiste? ¿Y cuánto mejor que el segundo?».

---

[← Anterior](09-capitulo-9-el-fantasma-estadistico.md) · [Índice](README.md) · [Siguiente →](11-capitulo-11-leer-bajo-el-umbral.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
