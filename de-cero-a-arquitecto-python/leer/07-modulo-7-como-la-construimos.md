[← Anterior](06-modulo-6-la-aplicacion-completa.md) · [Índice](README.md)

# Módulo 7: Cómo la construimos

## 7.1 Primero un guion, luego una app

### Concepto intuitivo

La aplicación no nació completa. Nació de preguntas concretas sobre grabaciones concretas, contestadas con programas pequeños.

### Fundamento

Las primeras herramientas fueron **guiones sueltos**: uno analizaba una captura con órbita, espectrograma y gr_satellites. Otro decodificaba una imagen SSTV de la estación espacial. Esa imagen fue la primera recepción verificada: se podía **ver**.

La grabación venía de un radio FM de mano. Ese audio está recortado en frecuencia, así que las señales de 9600 baudios no se podían leer. Más tarde, con un receptor SDR y archivos IQ, sí fue posible trabajar con ellas.

Este libro no reconstruye la primera versión de la app línea por línea. El relato detallado empieza en el parche v2.

### Esquema

```text
 pregunta -> guion rapido -> respuesta
                |
        se repite 3 veces
                v
        funcion en un modulo
                v
        boton en la aplicacion
```

### Código Python

```python
# la primera forma de casi todo: un guion
grabaciones = {"a.wav": [0, 1, 0, 9, 9, 9],
               "b.wav": [0, 0, 1, 0, 1, 0]}

def hay_algo(muestras, umbral=5):
    """Pregunta concreta, respuesta simple."""
    return max(muestras) > umbral

for nombre, datos in grabaciones.items():
    print(nombre, hay_algo(datos))
```

### Traza

```text
a.wav True
b.wav False
```

Es un código ingenuo, y sirve para empezar: un chasquido bastaría para engañarlo. Cada engaño descubierto se convirtió en una regla.

### Reto

Mejora la prueba para exigir tres valores altos seguidos.

### Solución

```python
def sostenido(m, umbral=5, n=3):
    racha = 0                    # seguidos
    for v in m:                  # recorre
        racha = racha + 1 if v > umbral else 0
        if racha >= n:           # basta
            return True
    return False

print([sostenido(d) for d in
       (grabaciones["a.wav"], [9, 0, 9, 9])])
```

Salida:

```text
[True, False]
```

## 7.2 La historia por versiones

### Concepto intuitivo

Cada versión respondió a algo que falló o faltaba al usar la app con grabaciones reales.

### Fundamento

- **Antes**: guiones y la retractación del falso positivo.
- **v2**: ficha con imagen, un video por pase, CW con deriva e instalador.
- **v3**: melodías débiles, ventana de sintonía y portadoras FM; se filtraron falsas melodías.
- **v4**: pitidos que ocultaban una melodía, horas con `Z` y locator público.
- **v5**: CW de KOSTKA por votación, decodificador 9600 probado con señales sintéticas, carga de ZIP.
- **v6**: lectura de señal débil.
- **v7**: AO-73, T.MicroSat-1, PDF, contactos y borrador de correo.
- **v7.1**: elegir el TLE más cercano.
- **v7.2**: correcciones de seguridad.
- **v7.3**: fracción de segundo en la hora.
- **v7.4**: T.MicroSat-2 y melodía desde el IQ.

Fíjate en el patrón: usar, encontrar un fallo, entenderlo, corregirlo y probar. Las versiones de este relato se hicieron en noviembre de 2026.

### Esquema

```text
 usar con datos reales
        |
        v
   algo no cuadra --> investigar a mano
        ^                   |
        |                   v
   probar  <---------  llevar a la app
```

### Código Python

```python
versiones = ["7.3", "7", "7.10", "2",
             "7.2", "7.4", "7.1"]

def clave(v):
    """'7.10' -> (7, 10)"""
    return tuple(int(p) for p in v.split("."))

print("como texto:")
print(" ", " ".join(sorted(versiones)))
print("como numeros:")
print(" ", " ".join(
    sorted(versiones, key=clave)))
print(clave("7.10") > clave("7.4"))
```

### Traza

```text
como texto:
  2 7 7.1 7.10 7.2 7.3 7.4
como numeros:
  2 7 7.1 7.2 7.3 7.4 7.10
True
```

Ordenar versiones como texto coloca `7.10` antes de `7.2`. Hay que comparar los números. La `7.10` es inventada, para mostrar el efecto.

### Reto

Dada la versión instalada, lista las que faltan.

### Solución

```python
instalada = "7"                 # actual
faltan = [v for v in sorted(versiones,
          key=clave)            # en orden
          if clave(v) > clave(instalada)]
print(faltan)                   # nuevas
```

Salida:

```text
['7.1', '7.2', '7.3', '7.4', '7.10']
```

## 7.3 Casos reales que cambiaron el código

### Concepto intuitivo

Los mejores requisitos salieron de resultados que no cuadraban: la app decía una cosa y los oídos o los datos decían otra.

### Fundamento

- La persona oía una baliza y la app decía «indicios». El tono **se movía** y el buscador solo veía tonos fijos. Nació el seguimiento con Viterbi.
- La app anunció melodías que eran **escalones del Doppler**. Nació la regla de los 2 segundos.
- En una grabación de AO-73 la señal **no estaba** en el audio, solo en el IQ.
- Para T.MicroSat-1 y AO-73, análisis hechos a mano sacaron tramas cuando la app daba cero. Después se llevaron a módulos.
- Una vez la app dijo «sin resultados» y otra app del celular tenía paquetes guardados. De ahí salió la versión 7.4.

Moraleja: **un resultado vacío no demuestra que no haya señal**. Solo que ese método no la encontró.

### Esquema

```text
 sintoma             causa
 ------------------  --------------------
 "indicios"          tono que se mueve
 falsas melodias     software del Doppler
 audio vacio         senal solo en IQ
 0 tramas            metodo insuficiente
```

### Código Python

```python
def detector_fijo(pista, f0=700, tol=20):
    """Fraccion de cuadros cerca de f0."""
    cerca = sum(abs(f - f0) <= tol
                for f in pista)
    return cerca / len(pista)   # 0 a 1

def detector_rampa(pista, tol=20):
    """Fraccion que sigue una recta."""
    paso = ((pista[-1]-pista[0])
            / (len(pista)-1))
    cerca = sum(
        abs(f - (pista[0] + i*paso)) <= tol
        for i, f in enumerate(pista))
    return cerca / len(pista)  # fraccion

quieto = [700, 702, 699, 701, 700, 700]
movil = [700, 765, 830, 895, 960, 1025]
for nombre, p in (("quieto", quieto),
                  ("movil", movil)):
    print(f"{nombre:7}",
          f"fijo {detector_fijo(p):.2f}",
          f"rampa {detector_rampa(p):.2f}")
```

### Traza

```text
quieto  fijo 1.00 rampa 1.00
movil   fijo 0.17 rampa 1.00
```

El detector fijo no ve el tono móvil. El que **modela** el movimiento sí.

### Reto

¿Qué reporte es honesto cuando todo da cero?

### Solución

```python
def reporte(n, metodos):
    if n:                        # hallo algo
        return f"{n} tramas"
    return ("no halladas con: "  # preciso
            + ", ".join(metodos))

print(reporte(0, ["normal", "coherente"]))
```

Salida:

```text
no halladas con: normal, coherente
```

## 7.4 Pruebas: saber la respuesta antes

### Concepto intuitivo

Una prueba compara lo que el programa hace con lo que **debe** hacer. Para eso necesitas casos cuya respuesta conozcas.

### Fundamento

Usamos varios niveles:

- Señales **sintéticas** con respuesta conocida.
- **Controles** que no deben dar nada.
- Comparación con un programa **independiente**.
- Grabaciones reales y repetición tras cada cambio (**regresión**).

El proyecto **no tiene una batería automática** de pruebas dentro del código. Las comprobaciones se hicieron con guiones aparte. Es una deuda pendiente. Además, varios decodificadores se probaron con **una sola grabación** real.

Una señal sintética hecha con las mismas ideas que el receptor puede ocultar un error compartido.

### Esquema

```text
 entrada conocida --> funcion --> salida
                                    |
 salida esperada -------------> comparar
                                    |
                         igual: pasa
                         distinta: falla
```

### Código Python

```python
def mediana(v):
    o = sorted(v)
    m = len(o) // 2
    return o[m]                # con un error

CASOS = [([3, 1, 2], 2),
         ([5], 5),
         ([1, 2, 3, 4], 2.5)]

def probar(fn):
    fallos = 0
    for entrada, esperado in CASOS:
        r = fn(entrada)
        if r != esperado:
            fallos += 1
            print("falla", entrada, r)
    print(len(CASOS), "casos,",   # resumen
          fallos, "fallos")

probar(mediana)
```

### Traza

```text
falla [1, 2, 3, 4] 3
3 casos, 1 fallos
```

Los casos de tamaño impar pasaban. El error solo aparece con una cantidad **par**. Elige casos en los bordes: vacío, uno, par, impar, valores extremos.

### Reto

Corrige la función y vuelve a probar.

### Solución

```python
def mediana_ok(v):
    o = sorted(v); n = len(o)    # ordena
    # promedia los dos centrales
    return (o[(n-1)//2] + o[n//2]) / 2

probar(mediana_ok)               # todo pasa
```

Salida:

```text
3 casos, 0 fallos
```

## 7.5 Entregar sin romper: el instalador

### Concepto intuitivo

La app que se usa está en una carpeta y la de desarrollo en otra. Hace falta una forma segura de pasar los cambios.

### Fundamento

Cada entrega fue un **parche acumulativo** con un instalador. Antes de copiar, guarda un **respaldo** de lo que reemplaza. No toca la carpeta `datos`, donde están las grabaciones y resultados.

Los instaladores se probaron sobre una **copia** del código antes de usarlos. Comparar huellas **SHA-256** permite confirmar que dos archivos son idénticos. Esas huellas también destaparon una falsa detección: era una copia exacta de un audio de otro satélite puesta en la carpeta equivocada.

### Esquema

```text
 parche/archivos ----+
                     v
 app instalada --> respaldo --> copiar
        |                          |
        +-- datos/  (no se toca)   v
                              comparar huellas
```

### Código Python

```python
import hashlib, shutil
from pathlib import Path

def huella(p):
    return hashlib.sha256(
        p.read_bytes()).hexdigest()

def instalar(parche, app, respaldo):
    n = 0
    for nuevo in parche.rglob("*.py"):
        rel = nuevo.relative_to(parche)
        viejo = app / rel
        if viejo.exists():       # guardar
            copia = respaldo / rel
            copia.parent.mkdir(
                parents=True, exist_ok=True)
            shutil.copy2(viejo, copia)
        viejo.parent.mkdir(parents=True,
                           exist_ok=True)
        shutil.copy2(nuevo, viejo)
        # la copia debe ser identica
        assert huella(viejo) == huella(nuevo)
        n += 1
    return n

raiz = Path("demo_parche")       # zona segura
shutil.rmtree(raiz, ignore_errors=True)
for ruta, texto in {
        "parche/radio/a.py": "V = 2\n",
        "app/radio/a.py": "V = 1\n",
        "app/datos/nota.txt": "mia\n"}.items():
    p = raiz / ruta
    p.parent.mkdir(parents=True,
                   exist_ok=True)  # carpeta
    p.write_text(texto)

print("copiados:", instalar(
    raiz/"parche", raiz/"app", raiz/"resp"))
for r in ("app/radio/a.py",
          "resp/radio/a.py",
          "app/datos/nota.txt"):
    print(r, "=", (raiz/r).read_text().strip())
```

### Traza

```text
copiados: 1
app/radio/a.py = V = 2
resp/radio/a.py = V = 1
app/datos/nota.txt = mia
```

El archivo nuevo quedó instalado, el anterior respaldado y los datos intactos. El ejemplo borra solo su propia carpeta de demostración. Revisa siempre qué ruta vas a borrar.

### Reto

Escribe la función que restaura el respaldo.

### Solución

```python
def restaurar(respaldo, app):
    for viejo in respaldo.rglob("*.py"):
        destino = app / viejo.relative_to(
            respaldo)            # su sitio
        shutil.copy2(viejo, destino)

restaurar(raiz/"resp", raiz/"app")
print((raiz/"app/radio/a.py"
       ).read_text().strip())    # volvio
```

Salida:

```text
V = 1
```

## 7.6 Documentación que se comprueba sola

### Concepto intuitivo

La documentación envejece. Si el código cambia y el texto no, el texto miente.

### Fundamento

El proyecto tiene un **wiki** que se genera desde archivos fuente. Un verificador comprueba que las funciones citadas existan, que ciertos umbrales sigan en el código, que las rutas de la API coincidan y que no se cuele un locator largo.

No demuestra que cada explicación sea correcta. Los diagramas hubo que **mirarlos**, porque no detecta etiquetas encimadas.

Este libro se armó con la misma idea: un guion ejecutó cada ejemplo y pegó su salida.

### Esquema

```text
 fuente.md --> generador --> HTML y MD
     |
     +--> verificador <-- codigo real
              |
          lista de fallos
```

### Código Python

```python
import re, types

app = types.SimpleNamespace(    # codigo
    crc16=len, leer_nombre=len)

doc = """La app usa `app.crc16` y
`app.leer_nombre`. Ver `app.borrada`."""

def citas_rotas(texto, modulo):
    nombres = re.findall(r"`app\.(\w+)`",
                         texto)
    return [n for n in nombres
            if not hasattr(modulo, n)]

print("rotas:", citas_rotas(doc, app))
```

### Traza

```text
rotas: ['borrada']
```

El texto cita una función que ya no existe. El programa lo detecta en un instante.

### Reto

Extrae de un texto las líneas de más de 30 caracteres.

### Solución

```python
texto = "corta\n" + "x" * 40    # prueba
largas = [i for i, l in enumerate(
    texto.splitlines(), 1)      # numeradas
    if len(l) > 30]             # exceden
print(largas)                   # cuales
```

Salida:

```text
[2]
```

Una regla de ancho así vigiló este libro para la pantalla pequeña.

## 7.7 Publicar el código

### Concepto intuitivo

Publicar es distinto de guardar. Lo que subes puede copiarse, así que primero se limpia.

### Fundamento

**Git** guarda versiones como una historia de **commits**. **GitHub** aloja una copia. Se preparó una **copia limpia** aparte: solo la app y el wiki, con un perfil de fábrica neutro (`N0CALL`, `JJ00`).

Quedaron fuera datos personales, grabaciones y notas privadas. El archivo `.gitignore` excluye la carpeta de datos. Ojo: `.gitignore` no borra lo que ya está en la historia.

La licencia es **GPL 3 o posterior**: se puede usar, estudiar, modificar y compartir; las obras derivadas distribuidas deben seguir siendo libres. El proyecto añade un término de atribución, descrito en su archivo `NOTICE`.

### Esquema

```text
 carpeta de trabajo
      | copiar solo lo necesario
      v
 copia limpia --> revisar --> commit --> subir
                    |
             buscar datos personales
```

### Código Python

```python
import re

PATRONES = {
    "correo": r"[\w.]+@[\w-]+\.\w+",
    "locator largo":
        r"\b[A-R]{2}\d{2}[a-x]{2}\b",
    "ruta de usuario": r"Users[\\/]\w+",
}

def revisar(texto):
    return [(n, m.group())
            for n, p in PATRONES.items()
            for m in re.finditer(p, texto)]

malo = ("escribe a ana@correo.example\n"
        "grid JJ00aa\n"
        r"C:\Users\ana\datos")
for h in revisar(malo):
    print(h)
print(revisar("indicativo N0CALL, JJ00"))
```

### Traza

```text
('correo', 'ana@correo.example')
('locator largo', 'JJ00aa')
('ruta de usuario', 'Users\\ana')
[]
```

Los datos son de ejemplo. Un buscador así ayuda, pero no entiende el contexto: una foto o una combinación de hora y elevación se le escapan. La revisión final es humana.

### Reto

Decide si un archivo debe excluirse según su ruta.

### Solución

```python
def excluir(ruta):
    return (ruta.startswith("datos/")
            or ruta.endswith(
                (".wav", "_pass.json")))

for r in ("datos/perfil.json",   # privado
          "radiopases/sat.py"):  # codigo
    print(r, excluir(r))
```

Salida:

```text
datos/perfil.json True
radiopases/sat.py False
```

## 7.8 Construir con un asistente de IA

### Concepto intuitivo

La app se desarrolló con asistencia de inteligencia artificial. Un asistente escribe y analiza muy rápido. La responsabilidad de comprobar no desaparece.

### Fundamento

La forma de trabajo fue conversar: la persona traía una grabación o un problema, el asistente investigaba, escribía código y probaba, y la persona usaba la app y decidía.

Hubo errores del asistente. El más claro: dar por datos de satélite unos paquetes que también salían del ruido. Tuvo que retractarse y desde entonces se exigen controles.

Hábitos que funcionaron:

- Pedir **evidencia**, no solo una conclusión.
- Exigir controles negativos.
- Decir qué **no** se probó.
- Guardar notas de decisiones y límites.
- Respaldar antes de instalar.
- Revisar antes de publicar o enviar.

### Esquema

```text
 persona: problema y criterio
    |            ^
    v            | evidencia y limites
 asistente: investigar, escribir, probar
    |
    v
 persona: usar, escuchar, decidir
```

### Código Python

```python
def puede_afirmar(r):
    """Que tan lejos puedo llegar?"""
    if r.get("verificado_externo"):
        return "confirmado"
    if r.get("crc") and \
            r.get("controles") == 0:
        return "verificado por protocolo"
    if r.get("visible"):        # a la vista
        return "se puede juzgar"
    return "tentativo"

for caso in ({"crc": True, "controles": 0},
             {"crc": True, "controles": 4},
             {"visible": True}, {}):
    print(puede_afirmar(caso))
```

### Traza

```text
verificado por protocolo
tentativo
se puede juzgar
tentativo
```

El segundo caso tiene CRC, pero el control también produjo tramas, así que no sube de nivel. Es una simplificación para pensar, no una función de la app. Un CRC correcto no prueba quién transmitió ni cuándo.

### Reto

¿En qué nivel queda una lectura en la que el CRC se calcula dentro de la búsqueda?

### Solución

```python
# ese CRC no se recibio: no cuenta
print(puede_afirmar({"crc": False}))
```

Salida:

```text
tentativo
```

## 7.9 Lo que queda por hacer

### Concepto intuitivo

Un proyecto honesto sabe decir qué le falta. Esa lista es el mejor lugar para seguir aprendiendo.

### Fundamento

Pendientes conocidos en la versión 7.4:

- El veredicto «posible trama» sale en verde.
- La decodificación genérica no revisa si gr_satellites falló.
- Una segunda copia puede compartir puerto en Windows.
- Las publicaciones tienen frases fijas y datos que pueden ubicarte.
- No hay batería automática de pruebas.
- Solo se probó en Windows.
- Los trabajos no se pueden cancelar.

No hace falta arreglarlo todo a la vez. Ordena por **daño** posible y por **esfuerzo**.

### Esquema

```text
 dano
 alto  | hacer ya      | planear
 bajo  | si sobra rato | quiza nunca
       +---------------+------------
         poco esfuerzo   mucho
```

### Código Python

```python
# puntajes de ejemplo: (dano, esfuerzo) 1-5
TAREAS = {
    "veredicto en verde": (4, 1),
    "codigo de salida": (4, 1),
    "puerto compartido": (2, 2),
    "pruebas automaticas": (4, 4),
    "cancelar trabajos": (2, 3),
}

orden = sorted(
    TAREAS.items(),
    key=lambda t: -t[1][0] / t[1][1])

for i, (nombre, (d, e)) in enumerate(orden, 1):
    print(i, f"{nombre:20}", round(d/e, 2))
```

### Traza

```text
1 veredicto en verde   4.0
2 codigo de salida     4.0
3 puerto compartido    1.0
4 pruebas automaticas  1.0
5 cancelar trabajos    0.67
```

Los puntajes son una opinión para el ejercicio. Lo útil es hacer explícito el criterio, para poder discutirlo.

### Reto

Escribe la primera prueba del proyecto: una función que verifique el CRC con su vector conocido.

### Solución

```python
def crc16(d):
    c = 0xFFFF                     # inicio
    for x in d:
        c ^= x
        for _ in range(8):         # bits
            c = (c >> 1) ^ (0x8408
                            if c & 1 else 0)
    return c ^ 0xFFFF              # final

def test_crc():
    assert crc16(b"123456789") == 0x906E

test_crc()
print("test_crc: pasa")
```

Salida:

```text
test_crc: pasa
```

Guárdala en un archivo `test_crc.py`. Con la herramienta `pytest`, que se instala aparte, bastará con ejecutar `pytest`.

## 7.10 Tu proyecto final

### Concepto intuitivo

Se aprende construyendo. Haz tu propia versión pequeña, paso a paso, y comprueba cada paso antes de seguir.

### Fundamento

Un orden posible, de menor a mayor dificultad:

- 1: leer un WAV y mostrar duración, pico y RMS.
- 2: dibujar su espectrograma.
- 3: leer la hora del nombre del archivo.
- 4: calcular la elevación con un TLE.
- 5: detectar y leer un tono morse sintético.
- 6: guardar el resultado en JSON.
- 7: decidir un veredicto con reglas.
- 8: mostrarlo en una página local.

En cada paso: caso conocido, control negativo y una nota de límites.

### Esquema

```text
 [WAV]->[niveles]->[espectro]->[detector]
                                   |
 [pagina] <- [JSON] <- [veredicto]-+
```

### Código Python

```python
import wave, json
import numpy as np

# 1. fabricar un WAV de prueba
t = np.arange(8000) / 8000
x = 0.5 * np.sin(2*np.pi*600*t)
with wave.open("prueba.wav", "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)            # 16 bits
    w.setframerate(8000)
    w.writeframes(
        (x*32767).astype("<i2").tobytes())

# 2. leerlo y analizarlo
with wave.open("prueba.wav") as w:
    fs = w.getframerate()
    y = np.frombuffer(w.readframes(
        w.getnframes()), "<i2") / 32767

mag = np.abs(np.fft.rfft(y))
res = {
    "duracion_s": len(y) / fs,
    "pico": round(float(np.abs(y).max()), 2),
    "tono_hz": float(
        np.fft.rfftfreq(len(y), 1/fs)
        [mag.argmax()]),
}  # fin de la tabla
res["veredicto"] = ("INDICIOS"
    if mag.max() > 20*np.median(mag)
    else "SIN RESULTADOS")
print(json.dumps(res, indent=1))
```

### Traza

```text
{
 "duracion_s": 1.0,
 "pico": 0.5,
 "tono_hz": 600.0,
 "veredicto": "INDICIOS"
}
```

Con una veintena de líneas ya tienes entrada, proceso y salida. Fíjate en el veredicto: un tono es solo un **indicio**.

### Reto

Haz el control negativo: pasa ruido por la misma regla.

### Solución

```python
rng = np.random.default_rng(0)  # semilla
r = np.abs(np.fft.rfft(
    rng.normal(0, 0.2, 8000)))  # ruido
print("INDICIOS" if r.max() >
      20*np.median(r)           # regla
      else "SIN RESULTADOS")
```

Salida:

```text
SIN RESULTADOS
```

## Epílogo: de cero a arquitecto

Empezaste con un `print` y terminaste con una aplicación: señales, órbitas, bits, un servidor y la forma de entregarlo.

Ser arquitecto no es saber todas las funciones. Es decidir **cómo se divide** un problema, **qué se puede demostrar** y **qué pasa cuando algo falla**.

Quédate con tres preguntas para cualquier programa que construyas:

- ¿Cómo sé que funciona?
- ¿Cómo sé que no se está inventando el resultado?
- ¿Qué revela y qué rompe si me equivoco?

El resto es práctica. Abre tu editor y fabrica tu primera señal.

---

[← Anterior](06-modulo-6-la-aplicacion-completa.md) · [Índice](README.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
