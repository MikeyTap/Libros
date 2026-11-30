[← Anterior](03-capitulo-3-el-reloj-y-el-cofre.md) · [Índice](README.md) · [Siguiente →](05-capitulo-5-el-juez-y-sus-veredictos.md)

# Capítulo 4: El mapa del cielo

## Escena 1: El satélite que no estaba

La alerta llegó como una celebración. Alguien había encontrado una señal intermitente en una grabación y la atribuía a un satélite concreto.

—Tono limpio, rítmico —dijo NILO—. Parece una baliza.

—¿Dónde estaba el satélite cuando sonó?

NILO calculó. La respuesta tuvo signo negativo: veinte grados **bajo** el horizonte. Entre el satélite y la antena estaba el planeta.

—Entonces el tono existe —dijo Vantor—, pero su autor no es ese. La geometría no demuestra que hayas recibido algo. Sí puede demostrar que **no** lo recibiste de quien creías.

Este caso es inventado, pero la regla no: en RadioPases, si el satélite estuvo bajo el horizonte, ese es el veredicto, por encima de cualquier hallazgo.

## Escena 2: ¿De dónde sale el cielo?

Para saber dónde está un satélite hacen falta tres cosas: su **órbita**, la **hora** y el **lugar** del observador.

La órbita y los datos de los satélites vienen de **SatNOGS DB**, un catálogo público y colaborativo.

**Código real** · `radiopases/sat.py`

```python
import datetime as dt, json, math, time, urllib.request
import ephem
from . import config as C

_cache = {}
URL = {"satellites.json":
    "https://db.satnogs.org/api/satellites/?format=json",
    "transmitters.json": "https://db.satnogs.org/api/tran"
    "smitters/?format=json",
    "tle.json":
    "https://db.satnogs.org/api/tle/?format=json"}
```

`ephem`, o PyEphem, es la biblioteca astronómica. `_cache` es un diccionario vacío que vivirá mientras viva el programa.

### Concepto clave: caché en dos niveles

**Código real** · `radiopases/sat.py`

```python
def _leer(nombre, forzar=False):
    p = C.REFS / nombre
    viejo = (not p.exists()
        or time.time() - p.stat().st_mtime > 3 * 86400)
    if forzar or viejo:
        try:
            p.write_bytes(urllib.request.urlopen(
                  URL[nombre], timeout=120).read())
            _cache.pop(nombre, None)
            _cache.pop("_tle", None)
        except Exception:
            if not p.exists():
                raise RuntimeError(f"No hay datos de "
                    f"SatNOGS y no hay conexion "
                    f"({nombre}).")
    if nombre not in _cache:
        _cache[nombre] = json.loads(
            p.read_text(encoding="utf-8"))
    return _cache[nombre]


def actualizar():
    for n in URL:
        _leer(n, True)
    return True
```

1. **Disco:** el archivo se vuelve a descargar si no existe, si tiene más de 3 días o si se pide forzar.
2. **Memoria:** el JSON ya interpretado se guarda en `_cache`.

Si la descarga falla pero hay un archivo viejo, se usa el viejo. Solo hay error cuando no hay nada. Es **degradación elegante**: mejor un servicio con datos antiguos que ninguno. El precio es que el fallo de red pasa en silencio. Por eso más abajo la aplicación muestra la **edad** de los datos orbitales.

`3 * 86400` son tres días en segundos. Escribir la cuenta explica el número mejor que `259200`.

**Código real** · `radiopases/sat.py`

```python
def base():
    sats = _leer("satellites.json")
    txs = _leer("transmitters.json")
    tles = _leer("tle.json")
    if "_tle" not in _cache:
        d = {}
        for t in tles:
            n = t.get("norad_cat_id")
            if n:
                d[int(n)] = (t["tle0"][2:]
                    if t["tle0"].startswith("0 ")
                    else t["tle0"], t["tle1"], t["tle2"])
        _cache["_tle"] = d
    return sats, txs, _cache["_tle"]


def norads_de(s):
    return [int(n) for n in (s.get("norad_follow_id"),
          s.get("norad_cat_id")) if n]


def tle_de(s, tles):
    for n in norads_de(s):
        if n in tles:
            return tles[n]
    return None
```

`base` construye una sola vez un **índice**: un diccionario del número de catálogo a sus datos orbitales. Buscar en un diccionario cuesta tiempo casi constante; recorrer una lista cuesta tiempo proporcional a su tamaño. En notación de complejidad, `O(1)` frente a `O(n)`.

El **número NORAD** es la matrícula de un objeto en el catálogo. Un satélite puede tener dos en la base: el que SatNOGS sigue y el oficial. `norads_de` devuelve ambos, en orden de preferencia.

## Escena 3: Dos líneas que describen una órbita

### Concepto clave: el TLE

Un **TLE** son dos líneas de 69 caracteres con los **elementos orbitales** de un satélite en un momento dado, llamado **época**. Con ellos, un modelo estándar llamado **SGP4** predice la posición en otros instantes.

La precisión empeora al alejarse de la época. La atmósfera frena a los satélites bajos de forma difícil de prever.

Es un formato de **ancho fijo**: cada dato vive en columnas concretas. Por eso el código usa rebanadas.

**Código real** · `radiopases/sat.py`

```python
def epoca_tle(tle):
    """fecha UTC de los elementos orbitales (columnas
    19-32 de la linea 1)"""
    yy = int(tle[1][18:20]); dia = float(tle[1][20:32])
    return dt.datetime(2000 + yy if yy < 57
        else 1900 + yy, 1, 1) + dt.timedelta(days=dia - 1)
```

Las columnas de la época guardan el año con dos cifras y el **día del año con decimales**. La regla convierte los valores menores que 57 en años 2000 y los demás en 1900: en 1957 empezó la era de los satélites.

El día 1.0 es el 1 de enero a medianoche. De ahí el `dia - 1`.

**Código real** · `radiopases/sat.py`

```python
def tle_valido(tle, norads):
    """formato, suma de control, numero NORAD y que se
    pueda calcular: el TLE de un pass.json viene de
    un archivo externo"""
    try:
        for k, linea in enumerate(tle[1:], 1):
            suma = sum(int(c) if c in "0123456789"
                else (1 if c == "-" else 0)
                for c in linea[:68]) % 10
            if (len(linea) != 69 or not linea.isascii()
                or not linea.startswith(f"{k} ")
                or int(linea[2:7]) not in norads
                or linea[68] != str(suma)):
                return False
        s = ephem.readtle(*tle); s.compute(epoca_tle(tle))
        return 100e3 < s.elevation < 60000e3
    except Exception:
        return False
```

### La matemática de la suma de control

El último carácter de cada línea es un dígito de control:

1. Cada dígito suma su valor.
2. Cada signo menos suma 1.
3. Todo lo demás suma 0.
4. Se toma el resto de dividir entre 10.

Esto detecta errores de copia en un dígito, pero no todos: intercambiar dos dígitos deja la suma igual. Es un control de **integridad**, no una firma contra falsificaciones.

Por eso hay más pruebas: longitud exacta, texto ASCII, número de línea, que el satélite sea el esperado, y que la altura calculada en la época esté entre 100 km y 60 000 km. Cada capa atrapa lo que la anterior dejó pasar.

El comentario del código explica el motivo: el TLE de un `_pass.json` viene de un archivo externo.

**Experimento** · la suma de control de un TLE inventado

```python
def control(linea):
    return sum(
        int(c) if c.isdigit() else (c == "-")
        for c in linea[:68]) % 10

L = ("1 99999U 26001A   26001.50000000"
     "  .00001000  00000-0  10000-3 0  999")
print(len(L), "->", control(L))

girado = L.replace("26001A", "26010A")
print("dos cifras cambiadas:", control(girado))
cambiado = L.replace("26001A", "26002A")
print("una cifra cambiada:  ", control(cambiado))
```

Salida:

```text
68 -> 3
dos cifras cambiadas: 3
una cifra cambiada:   4
```

El TLE del experimento es **inventado**. Observa que las dos cifras intercambiadas no cambian el resultado.

## Escena 4: Dos órbitas para un mismo satélite

**Código real** · `radiopases/sat.py`

```python
def tle_de_pase(pj, norads):
    """TLE que SATCOM Tracker guarda en el pass.json,
    si es de este satelite y es valido; si no, None"""
    t = pj.get("tle") if isinstance(pj, dict) else None
    if not isinstance(t,
        dict) or not all(isinstance(t.get(k),
          str) for k in ("line1", "line2")):
        return None
    tle = (str(t.get("name") or "SAT")[:24],
        t["line1"].rstrip(), t["line2"].rstrip())
    return tle if tle_valido(tle, norads) else None


def elegir_tle(tle_ref, pj, norads, utc0):
    """(tle, datos): entre las referencias de la app y
    el pass.json usa el de fecha mas cercana a la
    grabacion"""
    opciones = [(t, f) for t,
        f in ((tle_ref, "referencias de la app"),
          (tle_de_pase(pj, norads),
            "pass.json de la grabación")) if t]
    if not opciones:
        return None, None
    tle, fuente = min(opciones,
        key=lambda o: abs(
          (utc0 - epoca_tle(o[0])).total_seconds()))
    ep = epoca_tle(tle)
    return tle, {"fuente": fuente,
        "epoca_utc": ep.isoformat(timespec="seconds"),
        "edad_dias": round((utc0 - ep).total_seconds()
          / 86400, 1)}
```

Puede haber dos TLE disponibles: el del catálogo de la app y el que el grabador guardó el día del pase.

—¿Cuál prefieres? —preguntó Vantor.

—El del catálogo. Se actualiza solo.

—¿Y si analizas hoy una grabación de hace un mes?

—El catálogo tendrá elementos de hoy, lejos del pase. El del grabador es de aquella fecha.

—Entonces la pregunta no es cuál es más nuevo, sino cuál está **más cerca** del instante que estudias.

`min` con el argumento `key` expresa exactamente eso. La **clave** es la distancia en segundos entre la grabación y la época, sin signo.

Esta regla nació de una medición. En las notas del proyecto, la comparación con la posición que un satélite transmitía por sí mismo pasó de diferir más de 20 km a menos de 1 km al elegir el TLE de fecha más cercana. Son los datos de esos pases, no una garantía general.

La función devuelve también la fuente, la época y la **edad en días**. Segunda Ley.

## Escena 5: Encontrar un satélite

**Código real** · `radiopases/sat.py`

```python
def buscar_satelite(norad):
    sats, txs, tles = base()
    s = next((s for s in sats if norad in norads_de(s)),
        None)
    if not s:
        raise ValueError(
            f"NORAD {norad} no esta en SatNOGS")
    return s, [t for t in txs
        if t["sat_id"] == s["sat_id"]
        and t.get("downlink_low")], tle_de(s, tles)
```

`next` sobre una expresión generadora devuelve el primer elemento que cumple, o el segundo argumento, aquí `None`. Es una **búsqueda lineal** que se detiene en cuanto acierta.

**Código real** · `radiopases/sat.py`

```python
def buscar(q, limite=25):
    """Busca por nombre o NORAD. Devuelve satelites con
    transmisores y TLE (frecuencias en MHz)."""
    sats, txs, tles = base()
    q = (q or "").strip().lower()
    por_sat = {}
    for t in txs:
        if t.get("downlink_low") and t.get("alive", True):
            por_sat.setdefault(t["sat_id"], []).append(t)
    out = []
    for s in sats:
        if s.get("status") in ("re-entered", "future"):
            continue
        if q and q not in s[
            "name"].lower() and q not in " ".join(map(str,
              norads_de(s))):
            continue
        if s["sat_id"] not in por_sat or not tle_de(s,
            tles):
            continue
        out.append({"nombre": s["name"],
              "norad": norads_de(s)[0],
              "estado": s.get("status"),
              "tx": [{"mhz": round(t["downlink_low"]
                    / 1e6, 4), "modo": t.get("mode"),
                  "baud": t.get("baud"),
                  "desc": t.get("description")}
                for t in sorted(por_sat[s["sat_id"]],
                  key=lambda t: t["downlink_low"])][:14]})
    out.sort(key=lambda r: (r["nombre"].lower() != q,
          r["nombre"].lower()))
    return out[:limite]
```

La búsqueda de la interfaz primero **agrupa** los transmisores por satélite con `setdefault`: si la clave no existe, crea una lista; en todo caso la devuelve.

Si agrupar no se hiciera antes, por cada satélite habría que recorrer todos los transmisores. Con *s* satélites y *t* transmisores serían del orden de `s × t` pasos. Agrupando, cerca de `s + t`.

La línea de orden usa una **tupla como clave**. Primero compara si el nombre **no** es igual a lo buscado: `False` va antes que `True`, así que la coincidencia exacta sube. Después, orden alfabético.

## Escena 6: Mirar el cielo desde un punto

**Código real** · `radiopases/sat.py`

```python
def observador(perfil):
    lat, lon = C.grid_a_latlon(perfil["grid"])
    o = ephem.Observer()
    o.lat, o.lon, o.elevation = str(lat), str(lon), float(
        perfil.get("altitud_m", 0))
    o.pressure = 0
    return o, lat, lon
```

El observador de `ephem` recibe latitud y longitud como **texto**. Es una peculiaridad de la biblioteca: un texto se interpreta como grados y un número como radianes.

`pressure = 0` desactiva la corrección por **refracción** de la atmósfera, que cerca del horizonte desplaza la altura aparente.

El lugar sale del locator: del centro de su celda. Si el locator tiene 4 caracteres, la celda es grande y la posición supuesta puede estar a muchos kilómetros de la real.

## Escena 7: La tabla del pase

**Código real** · `radiopases/sat.py`

```python
def tabla_orbita(tle, utc0, dur, f_sat_hz, f_sint_hz,
    perfil, paso_s=30):
    o, _, _ = observador(perfil)
    s = ephem.readtle(*tle)
    filas = []
    mejor = (-99, 0)
    for k in list(range(0, int(dur), paso_s)) + [dur]:
        o.date = utc0 + dt.timedelta(seconds=float(k))
        s.compute(o)
        el = math.degrees(s.alt)
        dop = -s.range_velocity / 299792458 * f_sat_hz
        filas.append({"t": round(k, 1),
              "elev": round(el, 1),
              "az": round(math.degrees(s.az)),
              "dist_km": round(s.range / 1e3),
              "doppler_khz": round(dop / 1e3, 2),
              "desfase_khz": round((f_sat_hz + dop
                  - f_sint_hz) / 1e3, 1)})
        if el > mejor[0]:
            mejor = (el, k)
    o.date = utc0 - dt.timedelta(minutes=30)
    try:
        p = o.next_pass(s)
        paso = {"aos": ephem.Date(p[0]).datetime(),
            "tca": ephem.Date(p[2]).datetime(),
            "los": ephem.Date(p[4]).datetime(),
            "max_el": math.degrees(p[3])}
    except Exception:
        paso = None
    return filas, mejor, paso
```

Esta función muestrea el pase cada 30 segundos y añade el instante final. La expresión `list(range(...)) + [dur]` garantiza que el último punto no se pierda.

Para cada instante guarda:

- **Elevación:** ángulo sobre el horizonte. Negativa significa invisible.
- **Azimut:** dirección de brújula.
- **Distancia** en kilómetros.
- **Doppler** y **desfase** respecto a la sintonía.

`math.degrees` convierte radianes a grados. `mejor = (-99, 0)` guarda el máximo visto: un **acumulador**.

Con `next_pass`, busca el pase empezando 30 minutos antes. **AOS** es la aparición, **TCA** el máximo acercamiento (aquí, el instante de máxima elevación que da la biblioteca) y **LOS** la desaparición.

### La matemática del Doppler

Cuando una fuente se acerca, las ondas llegan más juntas: la frecuencia recibida sube. Cuando se aleja, baja. A velocidades mucho menores que la de la luz:

```text
 desplazamiento = - v_radial / c * f
```

- `v_radial` es la velocidad con que **cambia la distancia**. Positiva al alejarse.
- `c` es la velocidad de la luz: 299 792 458 m/s.
- `f` es la frecuencia transmitida.

El signo menos hace que alejarse reste.

Fíjate en lo que importa: no la velocidad total del satélite, sino la parte que apunta hacia ti o se aleja. En el máximo acercamiento, esa parte es cero.

**Experimento** · el Doppler en dos bandas

```python
C_LUZ = 299_792_458
for mhz in (145.8, 436.5):
    for v in (-7000, -3500, 0, 7000):
        d = -v / C_LUZ * mhz * 1e6
        print(f"{mhz:6} MHz  v={v:+6} m/s"
              f"  {d / 1000:+6.2f} kHz")
```

Salida:

```text
 145.8 MHz  v= -7000 m/s   +3.40 kHz
 145.8 MHz  v= -3500 m/s   +1.70 kHz
 145.8 MHz  v=    +0 m/s   +0.00 kHz
 145.8 MHz  v= +7000 m/s   -3.40 kHz
 436.5 MHz  v= -7000 m/s  +10.19 kHz
 436.5 MHz  v= -3500 m/s   +5.10 kHz
 436.5 MHz  v=    +0 m/s   +0.00 kHz
 436.5 MHz  v= +7000 m/s  -10.19 kHz
```

El desplazamiento es **proporcional** a la frecuencia. En la banda de 436 MHz es unas tres veces mayor que en la de 145 MHz. Por eso un radio sin corrección sufre mucho más en la banda alta.

El **desfase** de la tabla suma dos cosas:

```text
 desfase = (f_satelite + doppler) - f_sintonia
```

**Código real** · `radiopases/sat.py`

```python
def en_instante(tle, utc, perfil):
    """(elevacion, distancia_km, azimut) del satelite
    en un instante UTC."""
    o, _, _ = observador(perfil)
    s = ephem.readtle(*tle)
    o.date = utc
    s.compute(o)
    return math.degrees(
        s.alt), s.range / 1e3, math.degrees(s.az)
```

La versión puntual: dónde estaba en **un** instante. El resto del programa la usa para anotar la elevación de cada hallazgo.

## Escena 8: Otros sospechosos

—El satélite que buscabas no estaba —dijo Vantor—. ¿Quién más podría haber sido?

**Código real** · `radiopases/sat.py`

```python
def vecinos(sat, f_sint_hz, utc0, dur, perfil,
    ancho_hz=30e3):
    """Otros satelites que transmiten cerca de la
    sintonia y estaban visibles durante la
    grabacion."""
    sats, txs, tles = base()
    o, _, _ = observador(perfil)
    out = []
    for t in txs:
        f0 = t.get("downlink_low") or 0
        if abs(f0 - f_sint_hz) > ancho_hz or t[
            "sat_id"] == sat["sat_id"]:
            continue
        so = next((q for q in sats
              if q["sat_id"] == t["sat_id"]), None)
        if not so or so.get("status") in ("re-entered",
            "dead", "future"):
            continue
        tl = tle_de(so, tles)
        if not tl:
            continue
        e = ephem.readtle(*tl); m = (-99, 0, 0)
        try:
            for k in range(0, int(dur), 15):
                o.date = utc0 + dt.timedelta(
                    seconds=float(k))
                e.compute(o)
                el = math.degrees(e.alt)
                if el > m[0]:
                    m = (el, k,
                        f0 - e.range_velocity / 299792458
                        * f0 - f_sint_hz)
        except ValueError:
            continue
        if m[0] > 0:
            out.append({"nombre": so["name"],
                  "norad": norads_de(so)[0],
                  "mhz": round(f0 / 1e6, 4),
                  "modo": t.get("mode"),
                  "baud": t.get("baud"),
                  "elev_max": round(m[0], 1),
                  "desfase_khz": round(m[2] / 1e3, 1),
                  "_tx": t})
    out.sort(key=lambda r: -r["elev_max"])
    return out
```

La función recorre los transmisores y se queda con los que:

1. Emiten a menos de 30 kHz de la sintonía.
2. No pertenecen al satélite estudiado.
3. Siguen en servicio.
4. Subieron sobre el horizonte durante la grabación.

Los filtros baratos van **primero**. Comparar dos frecuencias cuesta casi nada; calcular una órbita cada 15 segundos cuesta mucho más. Ordenar filtros de barato a caro es una optimización sin riesgo.

La lista de vecinos no acusa a nadie. Presenta **candidatos**.

## Escena 9: El futuro

**Código real** · `radiopases/sat.py`

```python
def proximos_pases(norads, horas, perfil, min_elev=10.0):
    o, _, _ = observador(perfil)
    ahora = dt.datetime.utcnow()
    res = []
    for n in norads:
        try:
            s, tx, tle = buscar_satelite(int(n))
        except Exception:
            continue
        if not tle:
            continue
        e = ephem.readtle(*tle)
        o.date = ahora
        fin = ahora + dt.timedelta(hours=horas)
        try:
            while True:
                p = o.next_pass(e)
                if p[0] is None or ephem.Date(
                    p[0]).datetime() > fin:
                    break
                if math.degrees(p[3]) >= min_elev:
                    res.append({"nombre": s["name"],
                          "norad": int(n),
                          "aos": ephem.Date(
                            p[0]).datetime().isoformat(),
                          "tca": ephem.Date(
                            p[2]).datetime().isoformat(),
                          "los": ephem.Date(
                            p[4]).datetime().isoformat(),
                          "elev_max": round(
                            math.degrees(p[3]), 1),
                          "az_aos": round(
                            math.degrees(p[1])),
                          "az_los": round(
                            math.degrees(p[5]))})
                o.date = p[4] + ephem.minute
        except Exception:
            continue
    res.sort(key=lambda r: r["aos"])
    return res
```

Para planear escuchas, la función pregunta repetidamente por el siguiente pase y avanza el reloj un minuto después de cada uno. El `while True` termina con dos `break`: no hay más pases o el siguiente cae fuera del plazo.

`ephem.minute` es la duración de un minuto en las unidades de la biblioteca. Si un satélite provoca un error de cálculo, se salta y se sigue con los demás. Un favorito defectuoso no debe dejar sin pronóstico a los otros.

`utcnow` devuelve la hora universal sin zona. En Python 3.12 está marcada como obsoleta. Funciona, y la alternativa recomendada es `datetime.now(timezone.utc)`, que devuelve un objeto **con** zona; cambiarlo exigiría revisar las comparaciones con fechas sin zona.

## Bitácora del capítulo

- La geometría puede descartar un origen, nunca confirmarlo sola.
- Una caché en disco y otra en memoria evitan repetir trabajo.
- Si falla la red, un dato viejo vale más que ninguno, si se muestra su edad.
- Un diccionario convierte búsquedas largas en inmediatas.
- Un TLE tiene fecha, y su precisión se degrada al alejarse de ella.
- Una suma de control detecta errores, no todos.
- El mejor TLE es el más cercano al instante estudiado.
- El Doppler es proporcional a la frecuencia y a la velocidad radial.
- Filtra lo barato antes que lo caro.

### Ejercicios del aprendiz

1. ¿Qué Doppler hay a 436,5 MHz con una velocidad radial de +1000 m/s?
2. ¿Por qué `tle_de_pase` comprueba `isinstance` antes de usar los campos?

Primera: unos −1,46 kHz. Segunda: el contenido viene de un archivo externo, y nada garantiza que `tle` sea un diccionario con dos textos. Preguntar el tipo evita un error confuso más adelante.

## Epílogo del capítulo

—Ahora sé dónde estaba, a qué distancia y cómo cambió su frecuencia —dijo NILO—. Ya puedo buscar señales.

—Puedes buscar SSTV, morse, melodías, tramas digitales y telemetría de varios satélites. ¿En qué orden? ¿Todas, siempre? ¿Y quién decide qué se afirma al final?

En la pared se iluminó el archivo más conectado de la aplicación: `analyze.py`.

—Mañana conocerás al juez.

---

[← Anterior](03-capitulo-3-el-reloj-y-el-cofre.md) · [Índice](README.md) · [Siguiente →](05-capitulo-5-el-juez-y-sus-veredictos.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
