[← Anterior](02-orbita-y-senales-analogicas.md) · [Índice](../README.md) · [Siguiente →](04-servidor-interfaz-y-salidas.md)

# Códice Final III: decodificadores digitales

## radiopases/digital.py

Decodificación genérica con gr_satellites y controles de ruido.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Decodificacion digital con gr_satellites (opcional)
y controles de ruido para descartar falsos
positivos."""
import os, re, subprocess
import numpy as np
from . import config as C

FS = 48000
```

### perfiles\_existentes

Perfiles de gr-satellites con el NORAD dado.

```python
def perfiles_existentes(norads):
    d = C.satyaml_dir(); out = []
    if not d:
        return out
    for f in os.listdir(d):
        if f.endswith(".yml"):
            txt = (d / f).read_text(encoding="utf-8",
                errors="replace")
            m = re.search(r"^norad:\s*(\d+)", txt, re.M)
            if m and int(m.group(1)) in norads:
                out.append(str(d / f))
    return out
```

### \_framings

Elige los formatos de trama según la descripción del transmisor.

```python
def _framings(tx):
    d = (f"{tx.get('description', '')} "
        f"{tx.get('mode', '')}".upper())
    if "USP" in d: return ["USP"]
    if "G3RUH" in d: return ["AX.25 G3RUH"]
    if "AX.100" in d or "AX100" in d:
        return ["AX100 ASM+Golay", "AX100 Reed Solomon"]
    if "AX.25" in d or "AFSK" in d:
        return ["AX.25", "AX.25 G3RUH"]
    return ["AX.25 G3RUH", "AX.25", "AX100 ASM+Golay",
        "USP"]
```

### generar\_perfil

Crea un perfil a partir de los transmisores de SatNOGS.

```python
def generar_perfil(nombre, norad, txs, salida, f_hz):
    """Perfil gr_satellites desde SatNOGS. Solo baud <=
    9600 y a menos de 200 kHz (lo que cabe en el
    audio de un radio FM)."""
    L = [f"# Perfil generado para {nombre}",
        f"name: {nombre}", f"norad: {norad}", "data:",
        "  &ax25 AX.25:", "    telemetry: ax25",
        "  &raw Desconocido:", "    unknown",
        "transmitters:"]
    n = 0
    for tx in txs:
        baud = tx.get("baud")
        mode = (tx.get("mode") or "").upper()
        if not baud or baud > 9600 or abs(
            tx["downlink_low"] - f_hz) > 200e3 or not any(
            k in mode for k in ("FSK", "GMSK", "MSK",
              "AFSK")):
            continue
        for fr in _framings(tx):
            n += 1
            L += [f"  {int(baud)}bd {fr} {n}:",
                f"    frequency: {tx['downlink_low']}",
                "    modulation: FSK",
                f"    baudrate: {int(baud)}",
                f"    deviation: {int(baud) // 4}",
                f"    framing: {fr}", "    data:",
                "    - *ax25" if "AX.25" in fr
                else "    - *raw"]
    if not n:
        return None
    open(salida, "w", encoding="utf-8").write("\n".join(L)
        + "\n")
    return salida
```

### \_correr

Ejecuta gr_satellites sobre un audio y lee las tramas del volcado.

```python
def _correr(perfil, x, tmp):
    x.astype("<f4").tofile(tmp)
    r = subprocess.run([C.GRSAT, perfil, "--rawfile",
          str(tmp), "--samp_rate", str(FS), "--hexdump"],
        env=C.entorno_gr(), capture_output=True,
        text=True, errors="replace")
    tramas = []
    for bloque in r.stdout.split(
        "***** VERBOSE PDU DEBUG PRINT ******")[1:]:
        tx = re.search(r"transmitter \. ([^)]+)\)",
            bloque)
        hexs = re.findall(
            r"^[0-9a-f]{4}: ((?:[0-9a-f]{2} ?)+)", bloque,
            re.M)
        tramas.append({"tx": tx.group(1) if tx else "?",
              "bytes": bytes.fromhex(
                "".join(h.replace(" ",
                    "") for h in hexs))})
    return tramas, r.stdout
```

### \_indicativo\_ax25

Origen y destino AX.25 si son legibles.

```python
def _indicativo_ax25(b):
    if len(b) < 16:
        return None
    def call(c):
        s = "".join(chr(v >> 1) for v in c[:6]).strip()
        return s if re.fullmatch(r"[A-Z0-9]{3,6}",
            s or "") else None
    d, o = call(b[0:7]), call(b[7:14])
    return f"{d}>{o}" if d and o else None
```

### decodificar

Decodifica el audio y los controles de fase aleatoria.

```python
def decodificar(x, norads, nombre, txs, f_sint_hz,
    carpeta, controles=2, log=print):
    """Devuelve {perfil: {tramas, fuertes, controles}}.
    'Fuerte' = trama USP o AX.25 con indicativos
    legibles."""
    if not C.GRSAT:
        log("gr_satellites no esta instalado: se omite "
            "la decodificacion digital.")
        return {}, ""
    tmp = carpeta / "_tmp.raw"
    perfiles = perfiles_existentes(norads)
    g = generar_perfil(nombre, norads[0], txs,
        str(carpeta / "perfil_generado.yml"), f_sint_hz)
    if g: perfiles.append(g)
    rng = np.random.default_rng(1)
    X = np.fft.rfft(x) if controles else None
    res = {}
    hexd = []
    for pf in perfiles:
        et = os.path.basename(pf)
        log(f"gr_satellites · {et}")
        tr, out = _correr(pf, x, tmp)
        hexd.append(f"===== {et} =====\n{out}")
        ctrl = []
        for _ in range(controles):
            ph = np.exp(2j * np.pi * rng.random(len(X)))
            ph[0] = ph[-1] = 1
            sc = np.fft.irfft(X * ph, len(x))
            sc = sc / np.abs(sc).max() * np.abs(x).max()
            ctrl.append(len(_correr(pf, sc, tmp)[0]))
        fuertes = [{"tx": t["tx"],
              "indicativos": _indicativo_ax25(t["bytes"]),
              "bytes": len(t["bytes"]),
              "hex": t["bytes"][:48].hex(" ")} for t in tr
            if "USP" in t["tx"]
            or _indicativo_ax25(t["bytes"])]
        res[et] = {"tramas": len(tr), "fuertes": fuertes,
            "controles": ctrl}
    if tmp.exists():
        tmp.unlink()
    return res, "\n".join(hexd)
```

## radiopases/kostka.py

> **Aviso de licencia.** `radiopases/kostka.py`, que se muestra en el capítulo 10 y en el Códice, incluye nombres, orden y tipos de campos de telemetría derivados de satnogs-decoders (Libre Space Foundation y colaboradores), reescritos en Python. Esas partes están bajo la licencia AGPL-3.0, no solo GPL. Origen: <https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders>. Texto: <https://www.gnu.org/licenses/agpl-3.0.html>.

Baliza CW, AX.25 G3RUH 9600 y telemetría de KOSTKA.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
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

### es\_kostka

Reconoce KOSTKA.

```python
def es_kostka(norad, nombre=""):
    return int(norad or 0) == NORAD or "KOSTKA" in str(
        nombre or "").upper()
```

### Datos y nivel de módulo

```python
# ========================================================
# =============================================
# 1. CW
# ========================================================
# =============================================
DT = 0.005
```

### \_tonos

Tramos con un tono estrecho manipulado.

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

### \_envolvente

Envolvente de un tono con ancho de filtro dado.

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

### \_tramos

Inicios y finales de los tramos activos.

```python
def _tramos(on):
    d = np.diff(np.r_[0, on.astype(np.int8), 0])
    return list(zip(np.flatnonzero(d == 1),
          np.flatnonzero(d == -1)))
```

### \_marcas

Marcas con umbral local e histéresis.

```python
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

### \_leer\_marcas

Agrupa marcas en letras y estima la unidad de tiempo.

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
```

### \_texto

Une las letras en un texto con espacios.

```python
def _texto(letras, unidad):
    s = ""
    for k, l in enumerate(letras):
        if k and l["hueco"] > 5.0 * unidad:
            s += " "
        s += "=" if l["sim"] == "-...-" else l["c"]
    return s
```

### interpretar\_cw

Extrae U, R, T y P del mensaje.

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

### \_recuperar\_debiles

Infiere puntos desvanecidos dentro de los huecos.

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

### Datos y nivel de módulo

```python
AJUSTES = [(bw, k) for bw in (35.0, 45.0, 60.0,
      80.0) for k in (0.25, 0.32, 0.4, 0.5)]
```

### \_lectura

Una lectura con un filtro y un umbral concretos.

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

### decodificar\_cw

Combina 16 lecturas por votación.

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

### decodificar\_cw\_completo

Añade el caso de tono con deriva.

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
```

### arranque\_estimado

Resta el tiempo encendido a la hora del mensaje.

```python
def arranque_estimado(utc_msg, uptime_min):
    return utc_msg - dt.timedelta(minutes=int(uptime_min))
```

### Datos y nivel de módulo

```python
# ========================================================
# =============================================
# 2. AX.25 / HDLC / G3RUH 9600 Bd
# ========================================================
# =============================================
_TABLA = []
for _i in range(256):
    _c = _i
    for _ in range(8):
        _c = (_c >> 1) ^ 0x8408 if _c & 1 else _c >> 1
    _TABLA.append(_c)
```

### crc16\_x25

CRC usado por AX.25.

```python
def crc16_x25(datos):
    c = 0xFFFF
    for b in datos:
        c = (c >> 8) ^ _TABLA[(c ^ b) & 0xFF]
    return c ^ 0xFFFF
```

### \_indicativo

Decodifica una dirección AX.25 si es legible.

```python
def _indicativo(c7):
    if any(v & 1 for v in c7[:6]):
        return None
    s = "".join(chr(v >> 1) for v in c7[:6]).rstrip()
    if not re.fullmatch(r"[A-Z0-9]{2,6}", s):
        return None
    ssid = (c7[6] >> 1) & 0x0F
    return s + (f"-{ssid}" if ssid else "")
```

### parsear\_ax25

Separa direcciones, control, PID e información.

```python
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

### \_tramas\_en\_bits

Busca banderas, quita relleno y filtra por CRC.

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

### \_descifrar

Deshace el scrambler G3RUH y la codificación NRZI.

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

### \_blanda

Quita la componente continua del discriminador.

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

### \_muestrear

Filtra y muestrea con varias fases y relojes.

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

### decodificar\_g3ruh

Decodificador 9600 completo; devuelve tramas con CRC.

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

### clasificar\_tramas

Separa las de KOSTKA, otras y coincidencias sin direcciones.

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

### \_c

Define un campo de telemetría.

```python
# ========================================================
# =============================================
# 3. Telemetria CSV
# ========================================================
# =============================================
def _c(nombre, etiqueta, unidad="", escala=1.0):
    return (nombre, etiqueta, unidad, escala)
```

### Datos y nivel de módulo

```python
_T = 0.01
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

### \_num

Convierte un texto a número si se puede.

```python
def _num(v):
    try:
        return int(v)
    except ValueError:
        try:
            return float(v)
        except ValueError:
            return v
```

### parsear\_telemetria

Interpreta el CSV de una baliza.

```python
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

## radiopases/kostka\_debil.py

Lectura de balizas 9600 de KOSTKA con señal débil.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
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

### \_pulso

Pulso principal de Laurent de GMSK.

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
```

### \_secuencia

Secuencia del scrambler y su FFT, en caché.

```python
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

### \_dir

Codifica una dirección AX.25.

```python
# --------------------------------------------------------
# -------- AX.25
def _dir(call, byte_final):
    return bytes(ord(c) << 1
        for c in call.ljust(6)) + bytes([byte_final])
```

### bytes\_cabecera

Cabecera esperada de la baliza.

```python
def bytes_cabecera(src="OK0KST", dst="CQ"):
    return _dir(dst, 0x60) + _dir(src, 0x61) + b"\x03\xf0"
```

### \_bits

Bits con relleno, precedidos de banderas.

```python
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
```

### \_canal

Aplica NRZI, scrambler y la conversión MSK a una plantilla.

```python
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

### limpiar

Atenúa interferencias fijas en tierra.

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

### detectar\_rafagas

Busca ráfagas GMSK por las dos líneas de la señal al cuadrado.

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

### \_simbolos

Muestrea símbolos con el filtro adaptado.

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
```

### buscar\_cabecera

Correlación coherente con la cabecera en todos los estados.

```python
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

### \_preparar

Ajusta frecuencia, fase y amplitud, y fija el estado inicial.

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

### \_paso

Avanza un bit en todos los caminos de la búsqueda.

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

### decodificar\_secuencia

Búsqueda en haz del texto.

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

### acordar

Acuerdo campo a campo con nivel de confianza.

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
```

### coherencia\_contadores

Compara contadores de balizas U con el tiempo grabado.

```python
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

### buscar

Flujo completo de señal débil.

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

## radiopases/kostka\_pase.py

Análisis completo de un pase de KOSTKA y su reporte.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Analisis completo de un pase de KOSTKA y carpeta de
reporte para el equipo (no envia nada: lo envia el
usuario)."""
import csv, datetime as dt, json, zipfile
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import (butter, resample_poly,
    sosfiltfilt, welch)
from . import config as C, cw, kostka, kostka_debil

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

### leer\_iq

Lee un WAV estéreo como IQ.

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
```

### ancho\_iq

Estima el ancho que conserva el IQ.

```python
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
```

### doppler\_por\_muestra

Doppler calculado para cada muestra.

```python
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
```

### senal\_debil

Prepara el IQ y lanza la lectura débil.

```python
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

### campos\_debil

Añade nombre, unidad y escala a los campos leídos.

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
```

### analizar

CW, AX.25 y, si procede, señal débil.

```python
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

### veredicto

Frase de veredicto para KOSTKA, o nada.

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
```

### resumen\_md

Sección de KOSTKA del resumen.

```python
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
```

### resumen\_debil

Sección de señal débil del resumen.

```python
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
```

### \_ordenados

Campos CW en el orden U, R, T, P.

```python
def _ordenados(m):
    return [(c, m["campos"][c]) for c in NOMBRES
        if c in m["campos"]]
```

### \_confianza

Describe el respaldo de un campo CW.

```python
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

### \_kiss

Codifica tramas en formato KISS.

```python
def _kiss(tramas):
    out = bytearray()
    for f in tramas:
        d = bytes.fromhex(f["hex"]).replace(b"\xdb",
            b"\xdb\xdd").replace(b"\xc0", b"\xdb\xdc")
        out += b"\xc0\x00" + d + b"\xc0"
    return bytes(out)
```

### crear\_reporte

Carpeta y ZIP del reporte para el equipo.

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

## radiopases/funcube.py

Telemetría de AO-73 / FUNcube-1.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""AO-73 / FUNcube-1 (BPSK 1200, AO-40 FEC): tramas
verificadas por Reed-Solomon, telemetria, mensaje e
historia de orbita.

Dos caminos: gr_satellites tal cual (referencia) y
un demodulador propio que mide la portadora y el
reloj de simbolos reales de la grabacion y entrega
los simbolos al MISMO bloque Viterbi + Reed-Solomon
de gr_satellites."""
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

### es\_funcube

Reconoce AO-73 / FUNcube-1.

```python
def es_funcube(norad, nombre=""):
    return int(norad or 0) == NORAD or "FUNCUBE-1" in (
        nombre or "").upper() or "AO-73" in (nombre
        or "").upper()
```

### \_rrc

Filtro raíz de coseno alzado.

```python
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
```

### \_a9600

Centra, filtra y reduce el IQ a 9600 muestras/s.

```python
def _a9600(z48, f0):
    s = z48 * np.exp(-2j * np.pi * f0
        * np.arange(len(z48)) / 48000)
    s = fftconvolve(s, firwin(401, 2400, fs=48000),
        "same")[::5]
    return s / (np.sqrt(np.mean(np.abs(s) ** 2)) + 1e-12)
```

### \_reloj\_de

Frecuencia y fuerza de la línea del reloj de símbolos.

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
```

### medir

Mide portadora, deriva, reloj y tramo útil.

```python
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

### \_derotar

Elimina la portadora medida.

```python
def _derotar(z48, a, b, t0, t1):
    base = a + b * (t0 + t1) / 2
    z = _a9600(z48, base)
    t = np.arange(len(z)) / FS
    res = a + b * np.clip(t, t0 - 12, t1 + 12) - base
    return z * np.exp(-2j * np.pi * np.cumsum(res) / FS)
```

### \_remuestrear

Interpola a 8 muestras exactas por símbolo.

```python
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

### \_blandos

Símbolos blandos por detección diferencial o coherente.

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

### \_fec

Pasa símbolos por el corrector AO-40 de gr-satellites.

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

### decodificar\_propio

Recorre las variantes del demodulador y reúne las tramas.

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

### decodificar\_grsat

Ejecuta gr_satellites como referencia.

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

### Datos y nivel de módulo

```python
# --------------------------------------------------------
# -------- telemetria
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

### \_tipo

Nombre del tipo de trama.

```python
def _tipo(n):
    return f"WO{n + 1}" if n < 12 else {12: "HR1",
        16: "HR2", 20: "HR3"}.get(n,
        "FM%d" % (n - 12 - sum(n > h for h in (12, 16,
              20)) + 1))
```

### telemetria

Interpreta las tramas del modelo de vuelo.

```python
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
```

### mensajes

Extrae los mensajes de texto de las tramas FM.

```python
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
```

### resumen\_campos

Rangos de los principales sensores.

```python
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

### historia

Reconstruye la historia de la órbita y la compara con la sombra calculada.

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

### analizar

Flujo completo de AO-73 y archivos de salida.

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

## radiopases/tmicrosat.py

Tramas de T.MicroSat-1 y T.MicroSat-2.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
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

### modelo

Reconoce T.MicroSat-1 o T.MicroSat-2.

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

### detector

Puntaje de ráfaga 9600 y desfase a lo largo del tiempo.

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
```

### \_demodular

Decisiones de símbolo con lazo de fase.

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

### \_a\_trama

De símbolos a trama; solo si el CRC cuadra.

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

### candidata

Prueba las variantes coherentes en una ráfaga.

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

### \_registros

Une los fragmentos numerados de las balizas.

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

### gps

Compara los bloques GPS con la órbita.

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

### \_dirs

Origen y destino de una trama.

```python
def _dirs(d):
    def llamada(c):
        return bytes(x >> 1
            for x in c[:6]).decode("ascii",
            "replace").rstrip()
    return llamada(d[7:14]), llamada(d[:7])
```

### audio\_del\_iq

Audio FM demodulado del IQ, centrado en el satélite.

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

### analizar

Flujo completo de T.MicroSat y archivos de salida.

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

---

[← Anterior](02-orbita-y-senales-analogicas.md) · [Índice](../README.md) · [Siguiente →](04-servidor-interfaz-y-salidas.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
