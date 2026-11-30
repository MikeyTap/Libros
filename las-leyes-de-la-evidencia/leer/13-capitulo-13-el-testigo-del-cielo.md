[← Anterior](12-capitulo-12-la-portadora-invisible.md) · [Índice](README.md) · [Siguiente →](14-capitulo-14-la-puerta-y-la-llave.md)

# Capítulo 13: El testigo del cielo

## Escena 1: Dos gemelos

Los expedientes eran dos: **T.MicroSat-1** y **T.MicroSat-2**, llamados también TRON 1 y TRON 2. Enviaban paquetes AX.25 a 9600 baudios, y el segundo, además, una melodía.

**Código real** · `radiopases/tmicrosat.py`

```python
"""T.MicroSat-1 (TRON 1) y T.MicroSat-2 (TRON 2), GFSK
9600 G3RUH AX.25: tramas con CRC en dos niveles.

1. Decodificador normal con varias preparaciones de
la senal. 2. Demodulador coherente: usa la cabecera
conocida TRON n > TRONGS para sincronizar; el resto
de bits sale SOLO de la senal y el CRC se comprueba
al final. No se invierten ni corrigen simbolos. Si
las balizas traen el bloque GPS #BESTXYZA, se
compara con la orbita; la posicion NO se guarda en
los resultados."""
```

La docstring fija las reglas antes que el código. Conviene leer la del segundo nivel dos veces: la cabecera conocida sirve para **sincronizar**; el resto sale **solo** de la señal; el CRC se comprueba **al final**; no se invierten ni se corrigen símbolos.

—Es la lección del capítulo 11 al revés —dijo NILO—. Allí el CRC entraba en la búsqueda. Aquí se queda fuera, como juez.

**Código real** · `radiopases/tmicrosat.py`

```python
import csv, datetime as dt, re, struct
import numpy as np
from scipy.signal import firwin, fftconvolve
from scipy import fft as sfft
from . import (config as C, kostka as K,
    kostka_debil as D, kostka_pase as KP)

NORADS = (66766, 98515)
FS = 48000
# TRON 1 -> TRONGS, UI, sin capa 3
HDR = bytes.fromhex("a8a49e9c8ea6e0a8a49e9c4062e103f0")
# TRON 1 / TRON 2 -> TRONGS
HDRS = {1: HDR,
    2: bytes.fromhex("a8a49e9c8ea6e0a8a49e9c4064e103f0")}
NORADS_2 = (68433,)
MAX_CANDIDATAS = 60
# T.MicroSat-2 manda trenes de 20 paquetes: mas rafagas
# por pase
MAX_CANDIDATAS_2 = 100
UMBRAL = 70
```

La cabecera está escrita en hexadecimal. Cada dirección es un indicativo desplazado un bit.

**Experimento** · descifrar la cabecera a mano

```python
from radiopases.tmicrosat import HDRS, _dirs
from radiopases.kostka import parsear_ax25

for n, h in HDRS.items():
    origen, destino = _dirs(h)
    print(n, repr(origen), "->", repr(destino))

trama = HDRS[1] + b"hola"
print("parsear_ax25:", parsear_ax25(trama))
```

Salida:

```text
1 'TRON 1' -> 'TRONGS'
2 'TRON 2' -> 'TRONGS'
parsear_ax25: None
```

—El origen contiene un **espacio** —observó NILO—. El intérprete de direcciones del capítulo 10 solo admite letras y dígitos, así que rechazaría estas tramas. Por eso este módulo trae el suyo, `_dirs`.

—¿Y por qué no relajar el intérprete?

—Porque allí la exigencia es un filtro contra el azar. Aquí la identificación es más fuerte: la cabecera completa, de 16 bytes, forma parte de lo que el CRC comprueba.

**Código real** · `radiopases/tmicrosat.py`

```python
def modelo(norad, nombre=""):
    """1 o 2 si es T.MicroSat-1 o T.MicroSat-2 (por
    NORAD o por nombre); None si no."""
    n = int(norad or 0)
    if n in NORADS:
        return 1
    if n in NORADS_2:
        return 2
    m = re.search(r"T\.?\s*MICRO\s*SAT-?\s*([12])\b",
        nombre or "", re.I)
    return int(m.group(1)) if m else None
```

El modelo se decide por número NORAD o, si no, por el nombre, con una expresión regular flexible. `NORADS_2` tiene un solo elemento y necesita la coma: `(68433,)` es una tupla; sin la coma sería un número entre paréntesis.

## Escena 2: Detectar

**Código real** · `radiopases/tmicrosat.py`

```python
def detector(z, ventana=0.16, salto=0.02, max_desf=4500):
    zc = fftconvolve(z, firwin(255, 9500, fs=FS), "same")
    am = np.abs(zc)
    s = (zc / (am + 1e-9) * np.minimum(am,
          3 * np.median(am))) ** 2
    s = s.astype(np.complex64)
    n = int(ventana * FS)
    h = int(salto * FS)
    nf = 32768
    win = np.hanning(n).astype(np.float32)
    df = FS / nf
    off = int(round(4800 / df))
    rng = int(2 * max_desf / df)
    ks = np.arange(-rng, rng + 1)
    idx = np.arange(0, len(s) - n, h)
    tt, sc, fo = [], [], []
    for c in range(0, len(idx), 256):
        blk = idx[c:c + 256]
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
    return np.array(tt), np.array(sc), np.array(fo)


def _dirs(d):
    def llamada(c):
        return bytes(x >> 1
            for x in c[:6]).decode("ascii",
            "replace").rstrip()
    return llamada(d[7:14]), llamada(d[:7])
```

`detector` es primo del de KOSTKA: cuadrado de la señal y las dos líneas separadas 9600 Hz. Devuelve tres arreglos paralelos: instante, puntuación y desfase.

—Veo código casi repetido entre los dos módulos —dijo NILO.

—Es **duplicación**. Su coste: una corrección en uno puede olvidarse en el otro. Su ventaja aquí: ajustar uno no altera resultados ya comprobados del otro. Anótalo como una decisión que merece revisarse, no como una virtud.

## Escena 3: El demodulador coherente

**Código real** · `radiopases/tmicrosat.py`

```python
def _demodular(pre, g1, g2, nmax=1400):
    y = pre["y"][pre["ini"]:pre["ini"] + nmax]
    a = np.empty(len(y)); ph = nu = 0.0
    for i, v in enumerate(y):
        w = v * complex(np.cos(ph), -np.sin(ph))
        d = 1.0 if w.real > 0 else -1.0
        a[i] = d
        e = max(-1.2, min(1.2, w.imag * d))
        nu += g2 * e
        ph += g1 * e + nu
    return a
```

Es un bucle pequeño y hermoso, un **lazo de seguimiento de fase**:

1. Gira la muestra según la fase estimada.
2. Decide el símbolo por el signo de la parte real.
3. Si la decisión fuera correcta, la parte imaginaria **mide el error** de fase.
4. Corrige: `g1` ajusta la fase y `g2` ajusta la frecuencia.

El error se limita a 1,2 para que un golpe de ruido no desvíe demasiado el lazo.

Es un **control proporcional e integral**: `g2` acumula el error y aprende la frecuencia residual.

**Experimento** · un lazo que persigue la fase

```python
import numpy as np

rng = np.random.default_rng(2)
n = 1400
d = rng.choice([-1.0, 1.0], n)
fase = 0.4 + 0.03 * np.arange(n)
y = d * np.exp(1j * fase)
y += 0.2 * (rng.standard_normal(n)
            + 1j * rng.standard_normal(n))

def seguir(g1, g2):
    ph = nu = 0.0
    a = np.empty(n)
    for i, v in enumerate(y):
        w = v * np.exp(-1j * ph)
        a[i] = 1.0 if w.real > 0 else -1.0
        e = max(-1.2, min(1.2, w.imag * a[i]))
        nu += g2 * e
        ph += g1 * e + nu
    return a

for g1, g2 in ((0.0, 0.0), (0.02, 0.0),
               (0.05, 0.001)):
    mal = np.mean(seguir(g1, g2) != d)
    mal = min(mal, 1 - mal)
    print(f"g1={g1:<5} g2={g2:<6}"
          f" errores {mal:6.1%}")
```

Salida:

```text
g1=0.0   g2=0.0    errores  48.0%
g1=0.02  g2=0.0    errores  49.3%
g1=0.05  g2=0.001  errores   0.0%
```

Sin lazo, la fase gira y las decisiones fallan en masa. Con solo la corrección de fase, el lazo no alcanza un giro tan rápido y fracasa igual. Al añadir la corrección de frecuencia, **aprende** el giro y deja de equivocarse. `min(mal, 1 - mal)` tolera que el lazo haya enganchado la señal invertida.

**Código real** · `radiopases/tmicrosat.py`

```python
def _a_trama(pre, a, hdr=HDR):
    """simbolos -> descifrado -> NRZI -> sin relleno ->
    bytes hasta la bandera; datos solo si el CRC es
    correcto"""
    if len(a) < 40:
        return None
    s = (a * np.r_[pre["a"], a[:-1]] > 0).astype(np.int8)
    previos = np.array([(pre["hist"] >> i) & 1
          for i in range(16, -1, -1)], np.int8)
    t = np.r_[previos, s]
    nr = t[17:] ^ t[5:-12] ^ t[:-17]
    bits = (nr == np.r_[pre["lv"],
          nr[:-1]]).astype(np.int8)
    unos = pre["unos"]; out = []
    for b in bits:
        if b:
            unos += 1; out.append(1)
            if unos >= 6:
                break
        else:
            if unos != 5:
                out.append(0)
            unos = 0
    else:
        return None
    cuerpo = out[:-7]
    if len(cuerpo) < 24 or len(cuerpo) % 8:
        return None
    datos = hdr + np.packbits(np.array(cuerpo, np.uint8),
        bitorder="little").tobytes()
    if K.crc16_x25(datos[:-2]) == datos[-2] | (
        datos[-1] << 8):
        return datos[:-2]
    return None
```

Reconoces cada capa del capítulo 10: descrambler, NRZI, relleno, bandera, empaquetado y CRC. Dos detalles:

- Se **continúa** desde el estado que dejó la cabecera.
- El `else` del `for`: si nunca aparecieron seis unos seguidos, no se encontró el final y se devuelve `None`.

Solo hay una salida con datos: la del CRC correcto.

**Código real** · `radiopases/tmicrosat.py`

```python
def candidata(T, f, trozos, t_ini, pols=(1, -1), hdr=HDR):
    """una rafaga: trozo de senal (±1 s) en sus 4
    preparaciones -> (puntaje de cabecera,
    polaridad, {trama: coincidencias})"""
    pl = D._bits(hdr, 24); rel = T - t_ini
    e = D.buscar_cabecera(trozos["limpio"], rel - 0.11,
        rel + 0.08, f, pl, pols=pols)
    tramas = {}
    if e and e["puntaje"] >= 35:
        for nom in ("limpio", "original", "limpio_lp",
            "original_lp"):
            for dfase in (0, -2, 2, -4, 4):
                e2 = dict(e,
                    fase=(e["fase"] + dfase) % 20)
                for ddf in (0.0, -2.0, 2.0):
                    pre = D._preparar(trozos[nom], e2, pl,
                        ddf)
                    for g in ((0.02, 0.0002),
                        (0.05, 0.001), (0.01, 0.00003),
                        (0.0, 0.0)):
                        d = _a_trama(pre,
                            _demodular(pre, *g), hdr)
                        if d is not None:
                            tramas[d] = tramas.get(d,
                                0) + 1
            if tramas and max(tramas.values()) >= 8:
                break
    return (e or {}).get("puntaje",
        0.0), (e or {}).get("pol", 0), tramas
```

Si la cabecera puntúa 35 o más, se prueban 4 preparaciones de la señal, 5 fases, 3 ajustes de frecuencia y 4 pares de ganancias: hasta **240 intentos** por ráfaga. Se cuenta **en cuántos** aparece cada trama; al llegar a 8 coincidencias, se deja de buscar.

—Otra vez la lotería. Haz la cuenta —pidió Vantor.

—Con 60 ráfagas son 14 400 intentos como máximo. Con un CRC de 16 bits, aunque **todos** fueran basura independiente y llegaran al CRC, esperaría 0,22 aciertos falsos. Muchos ni llegan, porque no terminan en bandera ni dan bytes completos. Y los intentos sobre una misma ráfaga no son independientes.

—¿Entonces?

—El riesgo es pequeño, no nulo. Por eso se guarda el número de coincidencias, y una trama que solo sale por este camino y menos de 5 veces se marca como **débil**.

La cuenta usa el máximo de ráfagas del primer modelo; el segundo admite 100.

## Escena 4: La declaración del satélite

Algunas de estas balizas contienen un bloque de un receptor **GPS** de a bordo: la posición y la velocidad del propio satélite.

—Piensa en lo que significa —dijo Vantor.

—Si decodifico una posición y coincide con la que predice el TLE... el azar no puede haber fabricado eso. Tendría que acertar una posición en el espacio, en el instante correcto.

**Código real** · `radiopases/tmicrosat.py`

```python
def _registros(tramas):
    """une los registros numerados de las balizas (id,
    0, banderas, largo, datos) en orden de llegada"""
    R = []; abierto = None
    for t, d in tramas:
        p = d[16:]; i = 7
        if p[1:4] != b"\x11\x01\x33" or p[
            5:7] != b"\x05\x01":
            continue
        while i + 4 <= len(p):
            rid, _, _, L = p[i:i + 4]
            if L == 0:
                break
            data = p[i + 4:i + 4 + L]
            if abierto and abierto[
                "id"] == rid and abierto[
                "falta"] == L and t - abierto["t"] < 3:
                abierto["d"] += data
                abierto["falta"] -= len(data)
                abierto["t"] = t
            else:
                abierto = {"id": rid,
                    "d": bytearray(data),
                    "falta": L - len(data), "t": t}
                R.append(abierto)
            i += 4 + len(data)
    return R
```

Los datos largos vienen **partidos** en varias tramas, en registros numerados. La función los reensambla: si llega un trozo con el mismo identificador, la longitud que faltaba y a menos de 3 s, lo une al abierto. Es una pequeña **máquina de estados**.

La primera guarda descarta las tramas cuyo comienzo no tiene los bytes esperados.

**Código real** · `radiopases/tmicrosat.py`

```python
def gps(tramas, tle):
    """Compara las soluciones BESTXYZ completas con la
    orbita. Devuelve solo diferencias, nunca la
    posicion."""
    import ephem
    sat = ephem.readtle(*tle); out = []

    def calc(t):
        sat.compute(t)
        la, lo, h = float(sat.sublat), float(
            sat.sublong), sat.elevation
        ra, e2 = 6378137.0, 0.00669437999014
        N = ra / np.sqrt(1 - e2 * np.sin(la) ** 2)
        return np.array([(N + h) * np.cos(la)
              * np.cos(lo),
              (N + h) * np.cos(la) * np.sin(lo),
              (N * (1 - e2) + h) * np.sin(la)])
    for r in _registros(tramas):
        b = bytes(r["d"]); k = b.find(b"#BESTXYZA")
        if k < 0 or len(b) < k + 143:
            continue
        semana = struct.unpack_from("<H", b, k + 46)[0]
        sow = struct.unpack_from("<f", b, k + 50)[0]
        pos = np.array(struct.unpack_from("<3d", b,
              k + 75))
        vel = np.array(struct.unpack_from("<3d", b,
              k + 119))
        if not (2000 < semana < 4000 and 0 <= sow < 604800
            and np.all(np.isfinite(pos))
            and 6.6e6 < np.linalg.norm(pos) < 7.6e6):
            continue
        t = dt.datetime(1980, 1,
            6) + dt.timedelta(weeks=semana,
            seconds=float(sow) - 18)
        dif = float(np.linalg.norm(pos - calc(t)) / 1000)
        if dif < 50:
            out.append({
                  "utc": t.isoformat(
                    timespec="milliseconds"),
                  "diferencia_km": round(dif, 2),
                  "rapidez_m_s": round(
                    float(np.linalg.norm(vel)))})
    return out
```

### La matemática de la comparación

El TLE predice **latitud, longitud y altura**. El GPS entrega coordenadas **cartesianas** con origen en el centro de la Tierra, llamadas ECEF. Hay que convertir. La Tierra es un elipsoide achatado:

```text
 N = a / raiz(1 - e² * sen²(lat))
 x = (N + h) * cos(lat) * cos(lon)
 y = (N + h) * cos(lat) * sen(lon)
 z = (N * (1 - e²) + h) * sen(lat)
```

`a` es el radio ecuatorial, 6 378 137 m, y `e²` mide el achatamiento: son los valores del modelo **WGS-84**. Después, la distancia es la longitud del vector diferencia.

### La matemática del reloj GPS

El GPS cuenta **semanas** desde el 6 de enero de 1980 y segundos dentro de la semana. Su escala no añade segundos intercalares. Por eso se restan **18 segundos** para obtener la hora universal. Ese 18 está escrito en el código: si se decretara otro segundo intercalar, habría que cambiarlo.

`struct.unpack_from` lee números binarios en una posición: `<H` es un entero de 2 bytes, `<f` un real de 4, `<3d` tres reales de 8, todos con el byte menos significativo primero.

Antes de comparar hay una **batería de cordura**: semana razonable, segundos dentro de una semana, números finitos y una distancia al centro de la Tierra propia de una órbita baja.

La comparación solo se conserva si difiere menos de 50 km. Esto tiene una consecuencia: una solución que difiriera más **no aparece** como discrepancia, simplemente desaparece. La lista vacía puede significar «no había GPS» o «no coincidió».

## Escena 5: Lo que no se guarda

La función devuelve la hora, la **diferencia** en kilómetros y la rapidez. No devuelve la posición.

—¿La aplicación no guarda entonces la posición del satélite?

NILO miró el final de `analizar`.

—No la guarda **decodificada**. Pero guarda cada trama completa en hexadecimal, en el resultado y en los archivos CSV y KISS. Y la posición está dentro de esos bytes.

—Segunda Ley.

—Quien comparta las tramas crudas comparte lo que contienen. La frase de la docstring es cierta para los campos interpretados; no para los datos en bruto.

## Escena 6: La melodía desde la banda base

**Código real** · `radiopases/tmicrosat.py`

```python
def audio_del_iq(ruta_iq, desf):
    """Audio FM demodulado del IQ, centrado en el
    satelite y con filtro estrecho (sirve para la
    melodia). Solo demodula y filtra: no sintetiza
    nada. Devuelve float en [-1, 1] a 48 kS/s, o
    None."""
    iq = KP.leer_iq(ruta_iq) if ruta_iq else None
    if not iq or iq[0] != FS:
        return None
    z = iq[1].astype(np.complex64)
    x = z * np.exp(-2j * np.pi * desf * np.arange(len(z))
        / FS).astype(np.complex64)
    x = fftconvolve(x, firwin(511, 3600,
          fs=FS).astype(np.float32), "same")
    am = np.abs(x)
    d = np.angle(x[1:] * np.conj(x[:-1])).astype(
        np.float32) * FS / (2 * np.pi)
    d = np.r_[d, d[-1:]]
    # atenua los chasquidos cuando casi no hay senal
    d *= np.minimum(am / (np.median(am) + 1e-12), 1.0)
    y = fftconvolve(d, firwin(1023, 1400,
          fs=FS).astype(np.float32), "same")
    return np.clip(y / (np.percentile(np.abs(y),
            99.7) + 1e-9) * 0.8, -0.95, 0.95)
```

El grabador centra su audio en la frecuencia que sintonizó, que no es exactamente la del satélite. Aquí el programa demodula el IQ **centrado** en la señal medida:

1. Traslada la frecuencia.
2. Filtra el canal.
3. Discrimina: el ángulo entre muestras consecutivas.
4. Atenúa donde la amplitud es débil, para reducir chasquidos.
5. Filtra a 1400 Hz y normaliza.

Con ese audio trabaja `detectar_iq`, del capítulo 8. La docstring repite la promesa: solo demodula y filtra.

## Escena 7: El análisis completo

**Código real** · `radiopases/tmicrosat.py`

```python
def analizar(ruta_iq, utc0, tle, perfil, f_hz, carpeta,
    rx=None, log=print, progreso=lambda p: None, num=1):
    nom = f"T.MicroSat-{num}"
    hdr = HDRS[num]
    maximo = (MAX_CANDIDATAS if num == 1
        else MAX_CANDIDATAS_2)
    out = {"modelo": num, "nombre": nom, "n_tramas": 0,
        "n_normal": 0, "n_coherente": 0, "avisos": [],
        "tramas": [], "gps": [], "desfase_hz": None}
    iq = KP.leer_iq(ruta_iq) if ruta_iq else None
    if not iq or iq[0] != FS:
        out["avisos"].append(f"{nom} necesita el IQ "
            f"(baseband) a 48000 muestras/s: carga "
            f"también el ZIP de baseband.")
        return out
    carpeta.mkdir(exist_ok=True)
    z = iq[1].astype(np.complex128)
    z /= np.sqrt(np.mean(np.abs(z) ** 2)) + 1e-12
    if KP.ancho_iq(FS, z) < 7000:
        out["avisos"].append("El IQ conserva menos de "
            "±7 kHz: graba en modo ancho (12 kHz).")
    n = np.arange(len(z))
    log(f"{nom}: limpiando interferencias fijas")
    progreso(0.03)
    fd = KP.doppler_por_muestra(tle, utc0, len(z), FS,
        f_hz, perfil)
    zl = D.limpiar(z.astype(np.complex64),
        fd).astype(np.complex128)
    t, sc, fo = detector(zl.astype(np.complex64))
    progreso(0.1)
    sel = []
    for i in np.argsort(-sc):
        if sc[i] < UMBRAL or len(sel) >= maximo:
            break
        if all(abs(t[i] - t[j]) > 0.3 for j in sel):
            sel.append(i)
    if not sel:
        out["avisos"].append(
            "No se detectaron ráfagas de 9600 baudios.")
        return out
    desf = float(np.median([fo[i] for i in sel[:10]]))
    out["desfase_hz"] = round(desf, 1)
    log(f"{nom}: {len(sel)} ráfagas candidatas, desfase "
        f"del satélite {desf:+.0f} Hz")
    # (t, datos, origen, coincidencias)
    halladas = []
    pasos = 0
    for base in (z, zl):
        for f0 in (desf, desf + 120, desf - 130):
            s = base * np.exp(-2j * np.pi * f0 * n / FS)
            for corte in (None, 6000, 7500):
                x = s if corte is None else fftconvolve(s,
                    firwin(255, corte, fs=FS), "same")
                for u in K.decodificar_g3ruh(x, FS, True):
                    if u["datos"].startswith(hdr):
                        halladas.append((u["t"],
                              u["datos"], "normal", 1))
                pasos += 1
                progreso(0.1 + 0.35 * pasos / 18)
    log(f"{nom}: decodificador normal, "
        f"{len({h[1] for h in halladas})} trama(s) "
        f"distintas")
    vistos_normal = {h[1] for h in halladas}
    mez = np.exp(2j * np.pi * -desf * n / FS)
    h_lp = firwin(255, 6000, fs=FS)
    senales = {"original": z, "limpio": zl}
    for nom in ("original", "limpio"):
        senales[nom + "_lp"] = fftconvolve(senales[nom]
            * mez, h_lp, "same") * np.conj(mez)
    pols = (1, -1); votos = []
    # las mas fuertes primero
    for hechos, i in enumerate(sorted(sel,
          key=lambda i: -sc[i]), 1):
        a = max(0, int((t[i] - 1.0) * FS))
        b = min(len(z), int((t[i] + 1.2) * FS))
        _, pol, tramas = candidata(float(t[i]),
            float(fo[i]),
            {k: v[a:b] for k, v in senales.items()},
            a / FS, pols, hdr)
        for d, c in tramas.items():
            halladas.append((float(t[i]), d, "coherente",
                  c))
        # la polaridad es la misma en toda la grabacion:
        # tras 3 aciertos se fija
        if tramas and len(pols) == 2:
            votos.append(pol)
            if len(votos) >= 3 and len(set(votos)) == 1:
                pols = (pol,)
        progreso(0.45 + 0.53 * hechos / len(sel))
        if hechos % 10 == 0:
            log(f"{nom}: demodulador coherente "
                f"{hechos}/{len(sel)} ráfagas, "
                f"{len({h[1] for h in halladas})} trama"
                f"(s) distintas")
    unicas = []
    for th, d, origen, c in sorted(halladas,
        key=lambda r: r[0]):
        u = next((u for u in unicas if u["d"] == d
              and abs(u["t"] - th) < 1.2), None)
        if not u:
            u = {"t": th, "d": d, "normal": 0,
                "coherente": 0}
            unicas.append(u)
        u[origen] += c
        if origen == "coherente":
            u["t"] = th
    out["n_tramas"] = len(unicas)
    out["n_normal"] = sum(u["normal"] > 0 for u in unicas)
    out["n_coherente"] = len(unicas) - out["n_normal"]
    local = dt.timedelta(
        hours=float(perfil["utc_offset_h"]))
    for u in unicas:
        o, dst = _dirs(u["d"])
        uc = utc0 + dt.timedelta(seconds=u["t"])
        out["tramas"].append(
            {"utc": uc.isoformat(timespec="milliseconds"),
              "local": (uc + local).strftime("%H:%M:%S"),
              "origen": o, "destino": dst,
              "bytes": len(u["d"]),
              "metodo": "normal" if u["normal"]
              else "coherente",
              "coincidencias": u["normal"]
              or u["coherente"],
              "debil": not u["normal"]
              and u["coherente"] < 5,
              "hex": u["d"].hex()})
    textos = sorted({m.decode() for u in unicas
          for m in re.findall(rb"#BESTXYZA|COM1",
            u["d"][16:])})
    out["textos"] = textos
    try:
        out["gps"] = gps([(u["t"],
                u["d"]) for u in unicas], tle)
    except Exception as e:
        log(f"{nom}: no se comparó el GPS ({e})")
    if unicas:
        ruta = carpeta / f"TMicroSat{num}_tramas.csv"
        with open(ruta, "w", newline="",
            encoding="utf-8-sig") as fh:
            w = csv.DictWriter(fh, list(out["tramas"][0]))
            w.writeheader()
            w.writerows({k: C.celda_csv(v) for k,
                  v in t.items()} for t in out["tramas"])
        kss = carpeta / f"TMicroSat{num}_tramas.kss"
        kss.write_bytes(b"".join(b"\xc0\x00"
              + u["d"].replace(b"\xdb",
                b"\xdb\xdd").replace(b"\xc0",
                b"\xdb\xdc") + b"\xc0" for u in unicas))
        out["archivos"] = {"csv": ruta, "kiss": kss}
    log(f"{nom}: {out['n_tramas']} trama(s) con CRC "
        f"({out['n_normal']} normal, "
        f"{out['n_coherente']} solo coherente)")
    progreso(1.0)
    return out
```

La función es la estrategia completa en dos niveles:

1. **Preparar:** leer el IQ, avisar si es estrecho, limpiar interferencias.
2. **Seleccionar** ráfagas fuertes separadas más de 0,3 s.
3. **Estimar el desfase** del satélite con la mediana de las diez más fuertes.
4. **Nivel uno:** el decodificador normal sobre 2 señales, 3 frecuencias y 3 filtros: 18 pasadas.
5. **Nivel dos:** el demodulador coherente en cada ráfaga, de la más fuerte a la más débil.
6. **Unir** repeticiones.
7. **Declarar** cuántas salieron de cada método.

Hay una optimización que **aprende**: la polaridad es la misma en toda la grabación. Tras 3 aciertos que coinciden, deja de probar la otra, y reduce a la mitad la búsqueda de la cabecera. Empezar por las ráfagas fuertes hace que ese aprendizaje llegue pronto y sea más fiable.

Si una trama salió por el decodificador normal, se declara «normal» aunque el coherente también la encontrara: se informa el camino que necesita **menos ayuda** de conocimiento previo para sincronizar.

—En las notas del proyecto —dijo NILO—, un pase de T.MicroSat-1 dio 28 tramas con CRC y la posición del GPS fue comparada con la órbita. En un pase de T.MicroSat-2 salieron 26 tramas y la melodía, extraída del IQ.

—¿Y cómo se llegó a que la comparación fuera buena?

—Eligiendo el TLE más cercano a la fecha, como en el capítulo 4. Antes, la diferencia superaba los 20 km. Después, bajó de 1 km.

—El testigo del cielo no solo confirmó una recepción. **Encontró un defecto** en el programa.

## Epílogo del Acto III

Vantor borró la pizarra y dibujó una escalera.

```text
 mas fuerte  coincidencia con GPS y orbita
             correccion Reed-Solomon
             CRC recibido + direcciones
             CRC recibido solo
             lectura sin CRC, con controles
             tono o ritmo reconocible
 mas debil   "me parece que oigo algo"
```

—No es una escala exacta —advirtió—. Cada peldaño depende de cuántos intentos hiciste.

NILO la contempló largo rato.

—En el Acto III aprendí a decidir **qué** es verdad. Ahora tendré que enseñárselo a una persona.

—Y protegerlo. Hasta hoy tu programa solo hablaba consigo mismo. Mañana abrirá una puerta de red. Y en cuanto hay una puerta, alguien más puede llamar.

## Bitácora del capítulo

- Lo conocido puede usarse para sincronizar sin contaminar la comprobación.
- Un lazo de fase corrige con el error de sus propias decisiones.
- Contar coincidencias permite distinguir hallazgos sólidos de frágiles.
- Una fuente de verdad externa vale más que mil acuerdos internos.
- Un filtro que descarta discrepancias grandes también las esconde.
- «No guardo el dato» debe valer también para los bytes en bruto.
- Aprender durante el proceso puede ahorrar mucho cálculo.

### Cuaderno de deudas

14. La posición GPS del satélite, que no se guarda interpretada, viaja dentro de las tramas en hexadecimal. **Deducido del código.**
15. Las soluciones GPS que difieren 50 km o más se omiten sin aviso. **Deducido del código.**

### Ejercicios del aprendiz

1. ¿Cuántos segundos tiene una semana, y por qué `sow` debe ser menor?
2. ¿Por qué 10 000 coincidencias de la misma ráfaga no valen como 10 000 pruebas?

Primera: 604 800; es el contador de segundos **dentro** de la semana. Segunda: todas parten de la misma señal; comparten sus errores.

---

[← Anterior](12-capitulo-12-la-portadora-invisible.md) · [Índice](README.md) · [Siguiente →](14-capitulo-14-la-puerta-y-la-llave.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
