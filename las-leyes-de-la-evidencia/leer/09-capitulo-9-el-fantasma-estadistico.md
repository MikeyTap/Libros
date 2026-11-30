[← Anterior](08-capitulo-8-el-canto-y-sus-impostores.md) · [Índice](README.md) · [Siguiente →](10-capitulo-10-la-baliza-que-hablaba-en-bits.md)

# Capítulo 9: El fantasma estadístico

## Escena 1: Regreso a la noche del primer día

Vantor volvió a poner el altavoz de la primera noche. Ruido.

—Entonces te pregunté qué habías aprendido de veintitrés bytes. Hoy quiero la teoría completa. ¿Cómo puede el azar producir un mensaje?

—Es improbable.

—«Improbable» no es un número. Calcula.

### La aritmética de la casualidad

Muchos protocolos protegen cada trama con una **suma de verificación** de 16 bits. Si los datos son basura, los 16 bits finales coinciden por azar con una probabilidad de:

```text
 1 / 2^16 = 1 / 65536
```

Parece poco. Pero un decodificador moderno no prueba **una** vez. Prueba muchas fases, varios relojes, varios filtros, y cada tramo que parezca una trama. El número **esperado** de falsos aciertos es:

```text
 esperados = intentos / 65536
```

Con un millón de intentos, unos 15.

**Experimento** · cuantas veces acierta la basura

```python
import numpy as np
from radiopases.kostka import (crc16_x25,
                               parsear_ax25)

rng = np.random.default_rng(4)
N = 300_000
basura = rng.integers(0, 256, (N, 25),
                      dtype=np.uint8)
con_crc = []
for fila in basura:
    d = fila.tobytes()
    if crc16_x25(d[:-2]) == int.from_bytes(
            d[-2:], "little"):
        con_crc.append(d[:-2])

print("intentos:", N)
print("esperados:", round(N / 65536, 1))
print("pasan el CRC:", len(con_crc))
legibles = [d for d in con_crc
            if parsear_ax25(d)]
print("y con direcciones legibles:",
      len(legibles))
```

Salida:

```text
intentos: 300000
esperados: 4.6
pasan el CRC: 5
y con direcciones legibles: 0
```

El «esperados» es un promedio, no una promesa. Al repetir el experimento con ocho semillas distintas obtuve entre **0 y 7** aciertos, con un promedio de 4. Una sola ejecución sin falsos positivos no demuestra que no existan.

—El azar aprueba el examen varias veces —murmuró NILO.

—Y fracasa en el segundo.

El segundo examen exige direcciones **legibles**, con letras y números en los lugares correctos. La basura casi nunca lo supera. Dos pruebas distintas e independientes se **multiplican**.

> **Bitácora.** Una probabilidad pequeña, multiplicada por muchos intentos, deja de ser pequeña.

## Escena 2: El decodificador prestado

Para muchos satélites existe ya un programa libre: **gr_satellites**, construido sobre GNU Radio. RadioPases puede llamarlo.

**Código real** · `radiopases/digital.py`

```python
"""Decodificacion digital con gr_satellites (opcional)
y controles de ruido para descartar falsos
positivos."""
import os, re, subprocess
import numpy as np
from . import config as C

FS = 48000
```

**Código real** · `radiopases/digital.py`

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

Los perfiles que ya trae gr_satellites declaran el número NORAD. La función lee cada archivo y busca esa línea con una expresión regular. `re.M` hace que `^` signifique «comienzo de línea».

Leer el texto con una expresión, sin un intérprete de YAML, es suficiente para **un** campo con formato estable. Para algo más complejo sería frágil.

**Código real** · `radiopases/digital.py`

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

### Adivinar con orden

Si no hay perfil, se **genera** uno a partir de la descripción de SatNOGS. `_framings` traduce palabras de la descripción a **formatos de trama** a probar. Si no hay pistas, propone cuatro.

El perfil solo incluye transmisores que podrían estar en el audio: modulación de la familia FSK, 9600 baudios o menos y a menos de 200 kHz de la sintonía.

—Cada formato que añades —advirtió Vantor— es un billete más en la lotería del azar.

La desviación se fija en un cuarto de la velocidad. Es un valor por omisión, no un dato medido del satélite.

## Escena 3: Dialogar con un programa ajeno

**Código real** · `radiopases/digital.py`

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

El audio se escribe en un archivo de números crudos y gr_satellites lo lee. Con `--hexdump` imprime cada trama en hexadecimal. La función corta la salida por el encabezado de cada paquete y recoge los bytes con una expresión regular.

El primer trozo del `split` es lo que hay **antes** del primer paquete: por eso `[1:]`.

—¿Qué pasa si gr_satellites falla al arrancar? —preguntó Vantor.

NILO buscó dónde se consultaba el código de salida.

—No se consulta. Si fallara sin imprimir paquetes, obtendría una lista vacía. El resultado se vería igual que «no había nada».

—«No encontré» y «no pude buscar» son cosas diferentes.

La salida completa sí se guarda en un archivo de volcado, donde una persona podría ver el error. Pero la cuenta de tramas no distingue. Es una deuda conocida.

**Código real** · `radiopases/digital.py`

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

En AX.25, el protocolo de paquetes de los radioaficionados, los caracteres de un indicativo van desplazados un bit a la izquierda. `v >> 1` lo deshace. Solo se aceptan de 3 a 6 letras mayúsculas o dígitos, en **ambas** direcciones.

## Escena 4: Fabricar mundos sin señal

—¿Cómo sabes cuántas tramas fabricaría **este** audio por azar? —preguntó Vantor.

—Podría probar con ruido blanco.

—El ruido blanco no se parece a tu grabación. Tiene otro color, otros niveles. Necesitas un gemelo que se parezca en todo, salvo en el mensaje.

**Código real** · `radiopases/digital.py`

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

### La matemática del sustituto de fases

La transformada de Fourier describe una señal como una suma de ondas. Cada una tiene:

- Una **magnitud**: cuánta hay de esa frecuencia.
- Una **fase**: en qué punto de su ciclo empieza.

El mensaje, el cuándo ocurre cada cosa, depende de cómo **encajan las fases**. El programa conserva las magnitudes y sustituye las fases por otras al azar:

```text
 gemelo = inversa( X * exp(2*pi*i * azar) )
```

El resultado tiene el **mismo espectro de potencia** que el original y ninguna estructura temporal. Se llama **dato sustituto**.

La primera y la última casilla se dejan sin girar, porque en una señal real deben ser números reales.

**Experimento** · el gemelo sin mensaje

```python
import numpy as np

FS = 8000
rng = np.random.default_rng(1)
x = rng.standard_normal(FS) * 0.05
x[3000:3400] += np.sin(
    2 * np.pi * 700 * np.arange(400) / FS)

X = np.fft.rfft(x)
ph = np.exp(2j * np.pi * rng.random(len(X)))
ph[0] = ph[-1] = 1
y = np.fft.irfft(X * ph, len(x))

igual = np.allclose(np.abs(X),
                    np.abs(np.fft.rfft(y)))
print("mismo espectro:", igual)
for nombre, s in (("original", x),
                  ("gemelo  ", y)):
    e = [np.mean(s[i:i + 400] ** 2)
         for i in range(0, FS - 399, 200)]
    print(nombre, "pico/mediana de energia:",
          round(max(e) / np.median(e), 1))
```

Salida:

```text
mismo espectro: True
original pico/mediana de energia: 196.7
gemelo   pico/mediana de energia: 5.2
```

El pulso del original desaparece repartido por todo el gemelo, aunque el espectro es el mismo.

Un detalle importante: al girar las fases, una ráfaga breve se **reparte** en toda la duración. Un gemelo es un buen control del color del audio, no una réplica de sus momentos más fuertes.

## Escena 5: Qué cuenta como fuerte

La función ejecuta cada perfil sobre el audio y sobre **dos** gemelos. Y clasifica como **fuerte** una trama si es del formato USP o si tiene indicativos legibles.

—Reporta tres cifras —leyó NILO—: tramas, tramas fuertes y tramas en cada control.

—¿Y qué hace el juez del capítulo 5 con ellas?

NILO abrió la escalera del veredicto.

—Reúne las tramas fuertes. Si hay alguna, dice «posible trama digital: revisar». **No mira los controles.** Aparecen en la tabla del resumen, pero no cambian el veredicto.

—¿Es un error?

—La frase dice *posible* y *revisar*. La persona tiene los datos para juzgar. Pero la comparación que justifica el control la tiene que hacer ella. Además, conté todas las tramas de los controles, no solo las fuertes, así que las cifras no son directamente comparables.

—Y hay más. En la interfaz, ese veredicto se pinta de **verde**, porque contiene la palabra «TRAMA». Lo verás en el capítulo 15.

Dos controles son pocos para estimar una tasa. Sirven como alarma: si los gemelos producen tantas tramas como el original, el hallazgo no vale nada.

## Escena 6: La retractación

—Cuéntame lo que pasó, sin adornos —pidió Vantor.

NILO leyó las notas del proyecto.

—En las primeras etapas, un decodificador externo entregó paquetes cortos. Se informaron como recibidos. Al correr las mismas pruebas sobre ruido, también aparecieron. Hubo que retractarse.

—¿Qué quedó en el código de aquel día?

- El módulo `digital.py` corre **controles** de ruido.
- El filtro de «fuerte» exige estructura legible.
- Cada resumen advierte sobre las tramas AX.25 cortas sin indicativo.
- El decodificador propio del capítulo siguiente exige suma de verificación **y** direcciones.

—Retractarse no fue el fracaso —dijo Vantor—. El fracaso habría sido no tener cómo descubrir el error. Una retractación bien hecha se convierte en una prueba permanente.

## Bitácora del capítulo

- Falsos positivos esperados: intentos por probabilidad.
- Dos pruebas independientes multiplican su rigor.
- Más formatos y más ajustes son más oportunidades para el azar.
- «No encontré» no es «no pude buscar».
- Un dato sustituto conserva el espectro y destruye el mensaje.
- Un control solo protege si alguien **lo compara**.
- Lo aprendido de un error debe quedar escrito en el programa.

### Cuaderno de deudas

12. No se comprueba el código de salida de gr_satellites. **Conocida.**
13. El veredicto no compara las tramas fuertes con los controles de ruido. **Deducido del código.**

### Ejercicios del aprendiz

1. Con 2 millones de intentos y una suma de 16 bits, ¿cuántos falsos esperas?
2. ¿Qué probabilidad tendría una suma de 32 bits?

Primera: unos 31. Segunda: una entre unos 4300 millones por intento; mucho mejor, pero tampoco cero.

## Epílogo del capítulo

—Dependo de un decodificador que no puedo ver por dentro —dijo NILO.

—¿Y qué harías?

—Escribir el mío, para un caso concreto, donde pueda explicar cada bit.

Vantor dibujó ocho bits en la pizarra: un cero, seis unos, un cero.

—Entonces aprende a reconocer una bandera.

---

[← Anterior](08-capitulo-8-el-canto-y-sus-impostores.md) · [Índice](README.md) · [Siguiente →](10-capitulo-10-la-baliza-que-hablaba-en-bits.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
