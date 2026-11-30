[← Anterior](04-capitulo-4-el-mapa-del-cielo.md) · [Índice](README.md) · [Siguiente →](06-capitulo-6-puntos-rayas-y-un-tono-fugitivo.md)

# Capítulo 5: El juez y sus veredictos

## Escena 1: Muchos testigos, una sentencia

La sala se llenó de voces. NILO había lanzado todos los buscadores sobre una grabación. El de imágenes no halló nada. El de morse propuso un tono. El de melodías, silencio. Un decodificador digital entregó unos bytes.

—Cuatro informes —dijo Vantor—. La persona que subió el archivo pregunta una sola cosa: ¿recibí el satélite? ¿Qué respondes?

—Le muestro los cuatro.

—Eso es trasladarle tu trabajo. Necesitas un juez: alguien que decida **a quién llamar**, **en qué orden** y **qué frase** se puede sostener.

Ese juez es `analyze.py`. No contiene los algoritmos. Los **orquesta**.

### Concepto clave: el orquestador

Un orquestador coordina piezas que no se conocen entre sí. El buscador de imágenes no sabe que existe el de morse. Solo el director los conoce a todos.

**Código real** · `radiopases/analyze.py`

```python
import csv, datetime as dt, json, re, shutil, subprocess
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import spectrogram
from . import (audio, config as C, cw, cwglide, digital,
    entrada, funcube, kostka, kostka_pase, informe,
    melodia, sat, sstv, tmicrosat, fm_ventanas)

FS = audio.FS
```

La lista de importaciones es el **mapa de dependencias** del programa: casi todos los módulos aparecen aquí. `matplotlib.use("Agg")` elige un motor de dibujo **sin ventana**, apropiado para un servidor que solo guarda imágenes. Debe llamarse antes de importar `pyplot`.

**Código real** · `radiopases/analyze.py`

```python
def _rel(p):
    return str(Path(p).resolve().relative_to(
          C.DATOS.resolve())).replace("\\", "/")
```

Guardar rutas **relativas** a la carpeta de datos permite mover esa carpeta sin romper los resultados. De paso, evita escribir en ellos la ruta completa del equipo.

## Escena 2: La función grande

`analizar` es la función más larga del módulo. La leeremos por actos, pero antes mira su firma.

**Código real** · `radiopases/analyze.py`

```python
def analizar(ruta_audio, norad, freq_mhz, nombre=None,
    inicio_local=None, cw_freq=None, digital_on=False,
    log=print, progreso=lambda p, m="": None,
    inicio_zona="local"):
    perfil = C.cargar_perfil()
    ruta_audio = Path(ruta_audio)
    progreso(0.02, "Hora de inicio")
```

### Concepto clave: funciones como argumentos

`log=print` significa: «para escribir mensajes usa la función que te den; si no te dan ninguna, `print`». En Python las funciones son **valores**.

`progreso=lambda p, m="": None` es una función anónima que no hace nada. Es el patrón **objeto nulo**: el código puede llamar a `progreso` siempre, sin preguntar antes si existe.

Gracias a esto, el mismo orquestador sirve para una consola, para el servidor web o para una prueba. A esta técnica se la llama **inyección de dependencias**.

**Experimento** · quien escucha lo decide quien llama

```python
def analizar(log=print,
             progreso=lambda p, m="": None):
    progreso(0.5, "mitad")
    log("terminado")

analizar()
print("--- con un oyente:")
mensajes = []
analizar(log=mensajes.append,
         progreso=lambda p, m="": print(p, m))
print(mensajes)
```

Salida:

```text
terminado
--- con un oyente:
0.5 mitad
['terminado']
```

## Escena 3: Primer acto, saber de qué se habla

**Código real** · `radiopases/analyze.py`

```python
utc0, fuente = audio.hora_inicio(ruta_audio, perfil,
    inicio_local, inicio_zona)
if utc0 is None:
    raise ValueError("No pude saber la hora de "
        "inicio. Indica la hora local de inicio "
        "(AAAA-MM-DD HH:MM:SS) en el formulario.")
loc0 = utc0 + dt.timedelta(
    hours=float(perfil["utc_offset_h"]))
log(f"Inicio {loc0:%Y-%m-%d %H:%M:%S} local = "
    f"{utc0:%H:%M:%S} UTC ({fuente})")
aviso_hora = ""
# la hora escrita a mano manda, pero avisamos si el
# nombre del archivo dice otra cosa
if inicio_local:
    nom = audio.hora_en_nombre(ruta_audio.name,
        float(perfil["utc_offset_h"]))
    if nom:
        dif = (loc0 - nom).total_seconds()
        if abs(dif) > 90:
            aviso_hora = (f"El nombre del archivo "
                f"indica inicio {nom:%H:%M:%S} "
                f"local y escribiste "
                f"{loc0:%H:%M:%S} ({dif / 60:+.1f} "
                f"min). " "Elevación, Doppler y "
                "ventana de sintonía se calcularon "
                "con la hora que escribiste: si la "
                "grabación empezó a la del "
                "archivo, déjala en blanco.")
            log("AVISO: " + aviso_hora)
```

Sin hora no hay análisis: se lanza un error que **explica qué hacer**. Es una **precondición**. Es mejor detenerse que calcular un cielo inventado.

El aviso cumple lo prometido en el capítulo 3. La hora escrita a mano manda. Pero si difiere más de 90 segundos de la del nombre del archivo, se dice, y se explica qué consecuencias tiene.

**Código real** · `radiopases/analyze.py`

```python
s, txs, tle_ref = sat.buscar_satelite(int(norad))
tle, tle_info = sat.elegir_tle(tle_ref,
    audio.datos_pase(ruta_audio),
    {int(norad), *sat.norads_de(s)}, utc0)
if not tle:
    raise ValueError(f"No hay TLE para {s['name']}. "
        f"Usa 'Actualizar datos de SatNOGS'.")
dist = abs(tle_info["edad_dias"])
log(f"TLE: {tle_info['fuente']}, fecha "
    f"{tle_info['epoca_utc'][:16]} UTC ({dist:.1f} "
    f"días de la grabación)" + (". AVISO: están "
      "lejos de la fecha; elevación, Doppler y "
      "comparación GPS pueden tener error."
      if dist > 3 else ""))
nombre = nombre or s["name"]
seguro = re.sub(r"[^A-Za-z0-9._-]+", "-", nombre)
f_sint = float(freq_mhz) * 1e6
tx_ref = min(txs, key=lambda t: abs(t["downlink_low"]
      - f_sint)) if txs else None
f_sat = tx_ref["downlink_low"] if tx_ref else f_sint
carpeta = (C.CAPTURAS
    / f"{loc0:%Y-%m-%d_%H%M}_{seguro}")
(carpeta / "audio").mkdir(parents=True, exist_ok=True)
res_dir = carpeta / "resultados"
res_dir.mkdir(exist_ok=True)
destino = carpeta / "audio" / ruta_audio.name
if ruta_audio.resolve() != destino.resolve():
    shutil.copy2(ruta_audio, destino)
```

Aquí se reúne la ficha del caso:

- El satélite, sus transmisores y el TLE más cercano. Si sus elementos están a más de 3 días, se registra una advertencia.
- Un nombre **seguro** para archivos: lo que no sea letra, número, punto, guion o subrayado se convierte en guion.
- El transmisor de referencia: el de frecuencia más próxima a la sintonía, otra vez con `min` y `key`.
- Una **carpeta por captura**, con fecha, hora y satélite.

La grabación se **copia** a la captura. El original no se modifica nunca. Con el nombre basado en minutos, dos análisis del mismo satélite que empiecen en el mismo minuto comparten carpeta. Al reanalizar eso es lo deseado.

## Escena 4: Segundo acto, elegir los buscadores

—¿Buscas imágenes en un satélite que solo envía telemetría? —preguntó Vantor.

—Podría. No cuesta nada.

—Cuesta tiempo. Y peor: ¿qué pasa si el buscador de imágenes, forzado sobre datos digitales, cree ver algo?

—Habré fabricado un falso positivo en el sitio donde no podía haber un positivo verdadero.

**Código real** · `radiopases/analyze.py`

```python
es_kos = kostka.es_kostka(norad, nombre)
es_fc = funcube.es_funcube(norad, nombre)
num_tm = tmicrosat.modelo(norad, nombre)
es_tm = num_tm == 1
es_tm2 = num_tm == 2
# satelites de datos: no tiene sentido buscar SSTV, CW
# ni melodias
es_datos = es_fc or es_tm
ruta_iq = entrada.iq_de(
    ruta_audio
  ) if es_kos or es_datos or es_tm2 else None
```

Varias **banderas** booleanas describen qué clase de satélite es. Esas banderas deciden después qué ramas se ejecutan.

**Código real** · `radiopases/analyze.py`

```python
iqd = kostka_pase.leer_iq(
    ruta_iq) if es_tm2 and ruta_iq else None
# T.MicroSat-2 manda melodia Y datos: con IQ no se
# busca SSTV ni CW
tm2_iq = bool(iqd and iqd[0] == FS)
del iqd
sin_voz = es_datos or tm2_iq
```

### Concepto clave: el estado del caso

La función arrastra un **estado**: lo que ya sabe en cada momento. Una parte son variables como `sin_voz`. El resto vive en un solo diccionario, `res`, que crece hasta convertirse en el resultado.

Primero se leen el audio y la órbita:

**Código real** · `radiopases/analyze.py`

```python
progreso(0.05, "Leyendo audio")
x = audio.leer(destino)
niv = audio.niveles(x)
dur = niv["duracion_s"]
log(f"Audio {dur:.0f} s · pico {niv['pico_dbfs']} "
    f"dBFS · RMS {niv['rms_dbfs']} dBFS")
tabla, mejor, paso = sat.tabla_orbita(tle, utc0, dur,
    f_sat, f_sint, perfil)
visible = mejor[0] > 0
log(f"{nombre}: elevacion maxima en la grabacion "
    f"{mejor[0]:.1f}° " + ("(visible)" if visible
      else "(BAJO EL HORIZONTE: no pudo recibirse)"))
vec = sat.vecinos(s, f_sint, utc0, dur, perfil)
```

La comprensión final descarta los cortes de memoria de los últimos 15 segundos.

Y entonces nace el expediente:

**Código real** · `radiopases/analyze.py`

```python
res = {"id": carpeta.name, "nombre": nombre,
    "norad": int(norad), "freq_mhz": float(freq_mhz),
    "inicio_utc": utc0.isoformat(),
    "inicio_local": loc0.isoformat(),
    "fuente_hora": fuente, "tle": tle_info,
    "niveles": niv, "visible": visible,
    "elev_max": round(mejor[0], 1), "orbita": tabla,
    "paso": {k: (v.isoformat() if hasattr(v,
          "isoformat") else round(v, 1)) for k,
      v in (paso or {}).items()},
    "vecinos": [{k: v for k,
        v in r.items() if k != "_tx"}
      for r in vec[:6]], "cortes_memoria": cortes,
    "transmisores": [{"mhz": round(t["downlink_low"]
          / 1e6, 4), "modo": t.get("mode"),
        "baud": t.get("baud"),
        "desc": t.get("description")} for t in txs],
    "estacion": {"indicativo": perfil["indicativo"],
      "grid": C.grid_publico(perfil),
      "radio": C.radio_activo(perfil),
      "antena": C.antena_activa(perfil),
      "cable_m": perfil.get("cable_m", ""),
      "grabador": perfil.get("grabador", "")},
    "audio": _rel(destino), "aviso_hora": aviso_hora,
    "sstv": [], "melodias": [],
    "cw": {"candidatos": [], "analisis": None},
    "cw_deriva": [], "digital": {}, "archivos": {},
    "avisos_datos": []}

pj = audio.datos_pase(ruta_audio)
rx = pj.get("receiver") or {}
# grabado con SDR: el radio del perfil no aplica
if rx:
    res["estacion"]["radio"] = "SDR " + (
        str(pj.get("sdr_model") or "RTL-SDR")) + (
        f" ({rx['mode']})" if rx.get("mode") else "")
    res["estacion"]["antena"] = (pj.get("station")
        or {}).get("antenna") or res["estacion"][
        "antena"]
```

Todas las claves de listas empiezan **vacías**. Así el código posterior puede recorrerlas sin comprobar si existen.

En `estacion` el locator pasa por `grid_publico`. Además, si el `_pass.json` indica que se grabó con un SDR, se reemplaza el radio del perfil: el dato más cercano al hecho gana sobre la configuración general.

## Escena 5: Tercer acto, interrogar

### La rama de las imágenes

**Código real** · `radiopases/analyze.py`

```python
progreso(0.12, "Buscando SSTV (Robot 36)")
segs = [] if sin_voz else sstv.detectar(x,
    progreso=lambda p: progreso(0.12 + 0.35 * p,
      "Buscando SSTV"))
sstv_t = []
for k, (a, b, z) in enumerate(segs):
    r = sstv.decodificar_tramo(x, a, b)
    if not r or r["lineas_ok"] < 12:
        continue
    pref = f"sstv_{k + 1}"
    files, nrep = sstv.guardar_imagenes(r,
        res_dir / "sstv", pref)
    u_ini = utc0 + dt.timedelta(seconds=r["t_inicio"])
    u_fin = utc0 + dt.timedelta(seconds=r["t_fin"])
    e1, d1, _ = sat.en_instante(tle, u_ini, perfil)
    e2, d2, _ = sat.en_instante(tle, u_fin, perfil)
    mejorado = audio.exportar_filtrado(destino,
        res_dir / f"mejorado_SSTV_{k + 1}.wav",
        hp=900, lp=2600, ganancia_db=6,
        ss=r["t_inicio"] - 6,
        dur=r["t_fin"] - r["t_inicio"] + 12)
    pct = r["lineas_ok"] / sstv.LINEAS
    res["sstv"].append({"n": k + 1,
          "t_inicio": round(r["t_inicio"], 1),
          "t_fin": round(r["t_fin"], 1),
          "utc_ini": u_ini.isoformat(),
          "utc_fin": u_fin.isoformat(),
          "lineas_ok": r["lineas_ok"],
          "lineas_total": sstv.LINEAS,
          "pct": round(pct, 2),
          "clase": sstv.clasificar(pct),
          "z": round(r["z"], 1),
          "elev_ini": round(e1),
          "elev_fin": round(e2),
          "dist_ini_km": round(d1),
          "dist_fin_km": round(d2), "reparadas": nrep,
          "archivos": {kk: _rel(v) for kk,
            v in files.items()},
          "audio_mejorado": _rel(mejorado),
          "t_audio_ini": max(0,
            round(r["t_inicio"] - 6, 1))})
    sstv_t.append((r["t_inicio"], r["t_fin"]))
    log(f"SSTV #{k + 1}: {r['lineas_ok']}/240 "
        f"lineas claras ({sstv.clasificar(pct)}), "
        f"{u_ini:%H:%M:%S}-{u_fin:%H:%M:%S} UTC, "
        f"elevacion {e1:.0f}°→{e2:.0f}°")
```

La estructura tiene dos etapas:

1. **Detectar** tramos sospechosos, rápido.
2. **Decodificar** cada uno, con más trabajo.

Si un tramo da menos de 12 líneas claras, `continue` lo descarta. Por cada imagen se anotan horas, elevación y distancia al principio y al final.

El progreso se **reescala**: el avance interno de 0 a 1 se traduce al intervalo de 0,12 a 0,47 del total. Es una transformación lineal, `a + b * p`.

### La rama del morse

**Código real** · `radiopases/analyze.py`

```python
progreso(0.55, "Buscando CW")
cw_f = None
if cw_freq or not (res["sstv"] or sin_voz):
    cands = cw.buscar(x,
        forzar_freq=cw_freq if cw_freq else None)
    res["cw"]["candidatos"] = [{k: v for k,
          v in r.items() if k != "lista_marcas"}
        for _, _, r in cands[:3]]
    if cw_freq and cands:
        a, r = cands[0][1], cands[0][2]
        cw_f = r["freq"]
        cw.guardar_wav(a, res_dir / "CW_limpio.wav")
        audio.exportar_filtrado(destino,
            res_dir / "CW_filtrado_amplificado.wav",
            banda_f=r["freq"], banda_w=60,
            ganancia_db=20)
        res["cw"]["analisis"] = r
        res["archivos"]["cw_limpio"] = _rel(res_dir
            / "CW_limpio.wav")
        log(f"CW en {r['freq']:.0f} Hz: "
            f"{r['marcas']} marcas, ~{r['wpm']} "
            f"ppm, lectura tentativa "
            f"'{r['texto']}' (confianza "
            f"{r['confianza']})")
    elif not cw_freq and res["cw"]["candidatos"]:
        log("Posibles tonos intermitentes "
            "(revisalos): "
            + ", ".join(f"{c['freq']:.0f} Hz"
              for c in res["cw"]["candidatos"]))
```

Solo se busca morse si no apareció una imagen, o si la persona indicó una frecuencia. Con frecuencia indicada, se analiza y se guarda la lectura, siempre llamada **tentativa**. Sin ella, solo se listan candidatos para revisar.

**Código real** · `radiopases/analyze.py`

```python
progreso(0.58, "Buscando CW con deriva")
try:
    for k, g in enumerate([] if sin_voz
        else cwglide.buscar(x)):
        tt, ff = g.pop("_traza")
        a0 = max(0.0, g["t0"] - 2)
        b0 = min(len(x) / FS, g["t1"] + 2)
        y = cwglide.bajar_tono(x, (tt, ff), a0, b0)
        wl = (res_dir
            / f"cw_deriva_{k + 1}_tono_fijo.wav")
        cw.guardar_wav(y, wl)
        mp = wl.with_suffix(".mp3")
        subprocess.run([C.FFMPEG, "-y", "-loglevel",
              "error", "-i", str(wl), "-b:a", "160k",
              str(mp)])
        u0 = utc0 + dt.timedelta(seconds=g["t0"])
        e1, _, _ = sat.en_instante(tle, u0, perfil)
        g.update({"n": k + 1,
              "utc_ini": u0.isoformat(),
              "elev": round(e1),
              "archivos": {"tono_fijo_wav": _rel(wl),
                "tono_fijo_mp3": _rel(mp)}})
        res["cw_deriva"].append(g)
        log(f"CW CON DERIVA #{k + 1}: "
            f"{g['t0']:.0f}-{g['t1']:.0f} s, tono "
            f"{g['f_ini']}→{g['f_fin']} Hz, "
            f"~{g['wpm']} ppm, lectura tentativa "
            f"'{g['texto']}'")
except Exception as e:
    log(f"CW con deriva: error {e}")
```

Observa el `try` que rodea toda la rama. Si falla, se registra el error y el análisis **continúa**. Un buscador roto no debe impedir que trabajen los demás.

`g.pop("_traza")` saca del diccionario la trayectoria del tono. Es un dato grande y temporal que no debe terminar en el JSON. El guion bajo del nombre ya avisaba.

### Las ramas de los satélites especiales

**Código real** · `radiopases/analyze.py`

```python
if es_kos:
    progreso(0.59, "KOSTKA: CW y telemetria 9600 Bd")
    try:
        res["kostka"] = kostka_pase.analizar(x,
            ruta_iq, utc0, tle, perfil, res_dir,
            log=log,
            rx=audio.datos_pase(ruta_audio).get(
              "receiver"), f_hz=f_sat,
            progreso_debil=lambda p: progreso(0.59
              + 0.01 * p, f"KOSTKA señal débil: "
              f"{p * 100:.0f} % (tarda varios "
              f"minutos, no cierres la app)"),
            progreso=lambda p: progreso(0.59 + 0.05
              * p, "KOSTKA: CW y telemetria 9600 Bd"))
    except Exception as e:
        log(f"KOSTKA: error {e}")
```

**Código real** · `radiopases/analyze.py`

```python
if es_datos or es_tm2:
    sat_nom = ("AO-73" if es_fc
        else f"T.MicroSat-{num_tm}")
    iqd = kostka_pase.leer_iq(
        ruta_iq) if ruta_iq else None
    if not iqd or iqd[0] != FS:
        aviso = (f"Para decodificar {sat_nom} hace "
            f"falta la grabación IQ (banda base, "
            f"48 kHz) del SDR: carga las partes "
            f"ZIP de tu app que la incluyan. "
            + ("El audio FM solo no sirve."
              if es_datos else "Sin ella solo se "
              "busca la melodía en el audio."))
        res["avisos_datos"].append(aviso)
        log("AVISO: " + aviso)
    else:
        del iqd
        prog_d = lambda p: progreso(0.6 + 0.23 * p,
            f"{sat_nom}: {p * 100:.0f} % (tarda "
            f"varios minutos, no cierres la app)")
        try:
            if es_fc:
                d = funcube.analizar(ruta_iq, utc0,
                    tle, res_dir / "AO73", log=log,
                    progreso=prog_d)
            else:
                d = tmicrosat.analizar(ruta_iq, utc0,
                    tle, perfil, f_sat,
                    res_dir / f"TMicroSat{num_tm}",
                    rx=rx, log=log, progreso=prog_d,
                    num=num_tm)
            d["archivos"] = {k: _rel(v) for k,
                v in (d.get("archivos")
                  or {}).items()}
            res["funcube" if es_fc
                else "tmicrosat"] = d
            res["avisos_datos"] += d.get(
                "avisos") or []
        except Exception as e:
            res["avisos_datos"].append(f"{sat_nom}: "
                f"la decodificación falló ({e})")
```

Si falta la grabación IQ, no se falla en silencio: se escribe un **aviso** que dice qué archivo hace falta.

`prog_d` es una **función creada en el momento** que recuerda variables de su entorno, como `sat_nom`. A eso se le llama **clausura**.

### Melodías, ventana y datos externos

**Código real** · `radiopases/analyze.py`

```python
progreso(0.60, "Buscando melodias")
try:
    if es_kos:
        log("KOSTKA: no se buscan melodias (los "
            "escalones del Doppler por software "
            "las imitan)")
    # [(audio, melodia, origen)]
    halladas = []
    # el audio FM de la app no esta centrado en el
    # satelite: se demodula el IQ
    if tm2_iq:
        d = res.get("tmicrosat") or {}
        desf = d.get("desfase_hz")
        if desf is None:
            desf = float(pj.get("detected_offset_hz")
                or 0.0) if isinstance(
                pj.get("detected_offset_hz"),
                (int, float)) else 0.0
        if abs(desf) <= 12000:
            y = tmicrosat.audio_del_iq(ruta_iq, desf)
            if y is not None:
                halladas = [(y, m,
                      "iq")
                    for m in melodia.detectar_iq(y)]
    if not (es_kos or es_datos or halladas):
        halladas = [(x, m,
              "audio") for m in melodia.detectar(x)]
    for k, (senal, m, origen) in enumerate(halladas):
        out = melodia.procesar(senal, m, res_dir,
            pref=f"melodia_{k + 1}")
        u0 = utc0 + dt.timedelta(seconds=m["t0"])
        u1 = utc0 + dt.timedelta(seconds=m["t1"])
        e1, _, _ = sat.en_instante(tle, u0, perfil)
        res["melodias"].append({"n": k + 1,
              "origen": origen, "t0": m["t0"],
              "t1": m["t1"], "n_notas": m["n_notas"],
              "alturas": m["alturas"],
              "notas": m["notas"],
              "sensibilidad": m.get("sensibilidad",
                "normal"), "t_clip_ini": out["t_ini"],
              "t_clip_fin": out["t_fin"],
              "utc_ini": u0.isoformat(),
              "utc_fin": u1.isoformat(),
              "elev": round(e1),
              "archivos": {
                "limpia_wav": _rel(out["limpia_wav"]),
                "limpia_mp3": _rel(out["limpia_mp3"]),
                "filtrada_wav": _rel(
                  out["filtrada_wav"]),
                "espectrograma": _rel(
                  out["espectrograma"])}})
        log(f"MELODIA #{k + 1}: {m['n_notas']} "
            f"notas, {m['alturas']} alturas, "
            f"{m['t0']:.0f}-{m['t1']:.0f} s "
            f"({u0:%H:%M:%S} UTC), elevacion "
            f"{e1:.0f}°")
except Exception as e:
    log(f"Melodias: error {e}")
```

Una línea merece atención: en KOSTKA no se buscan melodías. El mensaje explica el motivo: los escalones del Doppler corregido por software las imitan. Es un falso positivo **conocido** que se evita en su origen.

**Código real** · `radiopases/analyze.py`

```python
    res["fm"] = {"ventana_sintonia": [list(v)
          for v in fm_ventanas.ventana_sintonia(
            tabla)],
        "episodios": fm_ventanas.episodios(x)}
    for e in res["fm"]["episodios"]:
        log(f"Portadora FM presente "
            f"{e['t0']:.0f}-{e['t1']:.0f} s (ruido "
            f"-{e['caida_db']} dB)"
            + (f", tono fijo {e['tono_hz']} Hz"
              if e["tono_hz"] else ""))
    log("Ventana de sintonia (satelite dentro de ±5 "
        "kHz de tu frecuencia): "
        + (", ".join(f"{a:.0f}-{b:.0f} s" for a, b,
            _ in res["fm"]["ventana_sintonia"])
          or "ninguna"))
except Exception as e:
    res["fm"] = {"ventana_sintonia": [],
        "episodios": []}
```

**Código real** · `radiopases/analyze.py`

```python
if digital_on:
    progreso(0.65, "Decodificacion digital")
    ns = sat.norads_de(s)
    d, hexd = digital.decodificar(x, ns, nombre, txs,
        f_sint, res_dir, log=log)
    res["digital"] = d
```

La decodificación digital genérica es **opcional** y está apagada por omisión: es lenta y, como verás en el capítulo 9, hay que desconfiar de ella.

## Escena 6: La sentencia

—Han declarado todos —dijo Vantor—. Escribe la regla para dictar sentencia.

—Cuento los hallazgos.

—Un tono dudoso y una imagen completa, ¿valen lo mismo?

### Análisis de código: la escalera del veredicto

**Código real** · `radiopases/analyze.py`

```python
fuertes = [f for r in res["digital"].values()
    for f in r["fuertes"]]
if not visible:
    res["veredicto"] = ("SIN SEÑAL POSIBLE: el "
        "satélite estaba bajo el horizonte")
elif (res.get("funcube") or {}).get("n_tramas"):
    res["veredicto"] = (f"AO-73: TELEMETRÍA "
        f"DECODIFICADA "
        f"({res['funcube']['n_tramas']} tramas)")
elif (res.get("tmicrosat") or {}).get("n_tramas"):
    res["veredicto"] = (f"{res['tmicrosat'][
        'nombre']}"
        f": TRAMAS AX.25 CON CRC "
        f"({res['tmicrosat']['n_tramas']})")
    if res["melodias"]:
        res["veredicto"] += (f" + MELODÍA "
            f"({res['melodias'][0]['n_notas']} nota"
            f"s)")
elif es_datos and res["avisos_datos"] and not (
    "funcube" in res or "tmicrosat" in res):
    res["veredicto"] = ("SIN DECODIFICAR: falta la "
        "IQ o falló el proceso (mira los avisos)")
elif res.get("kostka") and kostka_pase.veredicto(
    res["kostka"]):
    res["veredicto"] = kostka_pase.veredicto(
        res["kostka"])
elif res["sstv"]:
    mj = max(res["sstv"], key=lambda r: r["pct"])
    res["veredicto"] = (f"SSTV RECIBIDA "
        f"({mj['clase']}, {mj['lineas_ok']}/240 "
        f"líneas)")
elif res["melodias"]:
    res["veredicto"] = (f"MELODÍA DE BALIZA "
        f"RECIBIDA "
        f"({res['melodias'][0]['n_notas']} notas)")
elif res["cw_deriva"]:
    res["veredicto"] = ("BALIZA CW RECIBIDA (tono "
        "con deriva, lectura tentativa)")
elif fuertes:
    res[
        "veredicto"
      ] = "POSIBLE TRAMA DIGITAL: revisar"
elif res["cw"]["analisis"]:
    res[
        "veredicto"
      ] = "CW analizado (lectura tentativa)"
elif res["cw"]["candidatos"]:
    res[
        "veredicto"
      ] = "INDICIOS: tonos intermitentes por revisar"
elif res["fm"]["episodios"]:
    res["veredicto"] = ("SEÑAL FM PRESENTE (tono o "
        "portadora, sin melodía ni datos "
        "reconocibles)")
else:
    res["veredicto"] = "SIN RESULTADOS"
```

Es una larga cadena de `if` y `elif`. Solo se ejecuta **una** rama: la primera verdadera. El orden es, por tanto, una **jerarquía de evidencias**:

1. Satélite bajo el horizonte: **nada** puede venir de él.
2. Datos verificados: telemetría o tramas con comprobación.
3. Falta de la grabación necesaria.
4. El veredicto especial de KOSTKA.
5. Imagen reconocible.
6. Melodía.
7. Morse con deriva.
8. Posible trama digital.
9. Morse analizado.
10. Tonos por revisar.
11. Una portadora presente.
12. Nada.

La primera regla es la más importante: la física tiene derecho de veto.

**Experimento** · el orden de las reglas decide

```python
def veredicto(r):
    if not r["visible"]:
        return "SIN SEÑAL POSIBLE"
    elif r.get("tramas_crc"):
        return "TRAMAS CON CRC"
    elif r.get("sstv"):
        return "SSTV RECIBIDA"
    elif r.get("tonos"):
        return "INDICIOS"
    return "SIN RESULTADOS"

casos = [
    {"visible": False, "tramas_crc": 3},
    {"visible": True, "tonos": 1, "sstv": 1},
    {"visible": True, "tonos": 2},
    {"visible": True}]
for c in casos:
    print(veredicto(c))
```

Salida:

```text
SIN SEÑAL POSIBLE
SSTV RECIBIDA
INDICIOS
SIN RESULTADOS
```

Este experimento es una **maqueta** reducida de la regla, no la función real.

Fíjate en las palabras: *recibida*, *tentativa*, *posible*, *indicios*, *presente*. El vocabulario codifica el grado de certeza. En el caso de la portadora FM, el texto del informe advierte que es una señal en el audio, no necesariamente del satélite.

La regla 1 también tiene un límite: depende de que la hora, el TLE y el locator sean correctos. Con una hora errónea, un veto puede caer sobre una señal verdadera.

## Escena 7: Dejar constancia

**Código real** · `radiopases/analyze.py`

```python
res["resumen_md"] = _resumen(res, perfil)
(res_dir / "resumen.md").write_text(res["resumen_md"],
    encoding="utf-8")
if not (carpeta / "notas.md").exists():
    (carpeta / "notas.md").write_text(f"# {nombre} "
        f"· {loc0:%Y-%m-%d %H:%M}\n\nRadio: "
        f"{res['estacion']['radio']}\nAntena: "
        f"{res['estacion']['antena']}\n\n## Notas\n"
        f"\n", encoding="utf-8")
(carpeta / "resultado.json").write_text(
    json.dumps(res, indent=1, ensure_ascii=False),
    encoding="utf-8")
_registrar(res, loc0, utc0)
progreso(1.0, "Listo")
log("Veredicto: " + res["veredicto"])
return res
```

La captura queda en tres formas:

- `resultado.json`: completo, para el programa.
- `resumen.md`: legible, para una persona.
- Una fila en el registro general.

`notas.md` solo se crea si **no existe**. Lo que una persona haya escrito allí no se pisa. Compáralo con el perfil del capítulo 2: aquí el programa respeta lo humano.

**Código real** · `radiopases/analyze.py`

```python
def _registrar(r, loc0, utc0):
    cab = ["fecha_local", "hora_local", "hora_utc",
        "satelite", "norad", "sintonia_mhz", "elev_max",
        "duracion_s", "veredicto", "carpeta"]
    filas = []
    if C.REGISTRO.exists():
        with open(C.REGISTRO, encoding="utf-8-sig",
            newline="") as fh:
            filas = [f for f in csv.reader(fh,
                  delimiter=";")][1:]
    # reanalizar reemplaza la fila, no la duplica
    filas = [f for f in filas if f and f[-1] != r["id"]]
    filas.append([f"{loc0:%Y-%m-%d}", f"{loc0:%H:%M:%S}",
          f"{utc0:%H:%M:%S}", r["nombre"], r["norad"],
          f"{r['freq_mhz']:.4f}", r["elev_max"],
          round(r["niveles"]["duracion_s"]),
          r["veredicto"], r["id"]])
    with open(C.REGISTRO, "w", newline="",
        encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(cab)
        w.writerows([C.celda_csv(v) for v in f]
            for f in filas)
```

Para actualizar el CSV, se leen las filas, se **quita** la de esta captura y se añade la nueva. Reanalizar reemplaza la fila en lugar de duplicarla. Otra vez, **idempotencia**.

La identidad de una fila es la última columna, la carpeta. Cada celda pasa por `celda_csv`. Se usa `utf-8-sig` y el separador `;`, que facilitan abrirlo en hojas de cálculo configuradas en español.

El coste de reescribir el archivo completo crece con el número de capturas. Para cientos de filas es insignificante.

**Código real** · `radiopases/analyze.py`

```python
def listar():
    out = []
    for p in sorted(C.CAPTURAS.glob("*/resultado.json"),
        reverse=True):
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
            out.append({"id": r["id"],
                  "nombre": r["nombre"],
                  "inicio_local": r["inicio_local"],
                  "elev_max": r["elev_max"],
                  "veredicto": r["veredicto"],
                  "sstv": len(r["sstv"]),
                  "norad": r["norad"]})
        except Exception:
            pass
    return out
```

`listar` alimenta la bitácora de la interfaz. `glob` encuentra los resultados y el orden inverso por nombre muestra primero los más recientes, porque el nombre de la carpeta empieza por la fecha. Un resultado dañado se omite sin detener la lista.

## Escena 8: El dibujo y el resumen

**Código real** · `radiopases/analyze.py`

```python
def _espectrograma(x, ruta, titulo, tabla, f_sat, f_sint,
    tle, utc0, perfil, cortes, sstv_t, cw_f):
    f, t, S = spectrogram(x, FS, nperseg=2048,
        noverlap=1024, mode="psd")
    db = 10 * np.log10(S + 1e-14)
    b = (f >= 300) & (f < 5000)
    P = S[b] + 1e-14
    flat = np.exp(np.log(P).mean(0)) / P.mean(0)
    fig, ax = plt.subplots(4, 1, figsize=(16, 12),
        sharex=True, gridspec_kw={"height_ratios": [3, 1,
            1, 1]})
    ax[0].imshow(db, origin="lower", aspect="auto",
        extent=[0, t[-1], 0, FS / 2], cmap="magma",
        vmin=np.percentile(db, 5), vmax=np.percentile(db,
          99.7))
    ax[0].set_ylim(0, 8000)
    ax[0].set_ylabel("Hz (audio)")
    ax[0].set_title(titulo)
    for a, bb in sstv_t:
        ax[0].axvspan(a, bb, color="cyan", alpha=.12)
        ax[0].text(a, 7600, "SSTV", color="cyan", size=9)
    if cw_f:
        ax[0].axhline(cw_f, color="lime", lw=.6, alpha=.6)
    ts = [r["t"] for r in tabla]
    ax[1].plot(ts, [r["elev"] for r in tabla],
        color="tab:orange")
    ax[1].axhline(0, color="k", lw=.5)
    ax[1].set_ylabel("elevacion (°)")
    ax[1].grid(alpha=.3)
    ax[2].plot(ts, [r["desfase_khz"] for r in tabla],
        color="tab:orange")
    ax[2].axhspan(-6, 6, color="gray", alpha=.15)
    ax[2].set_ylim(-25, 25)
    ax[2].set_ylabel("desfase vs\nsintonia (kHz)")
    ax[2].grid(alpha=.3)
    ax[3].plot(t, np.convolve(flat, np.ones(11) / 11,
          "same"), "k", lw=.7)
    ax[3].set_ylabel("planitud\n(0.25 = ruido)")
    ax[3].grid(alpha=.3)
    for k in cortes:
        for q in ax:
            q.axvline(k, color="lime", lw=.5, ls="--",
                alpha=.6)
    ax[3].set_xlabel("segundos desde el inicio")
    plt.tight_layout()
    plt.savefig(ruta, dpi=75)
    plt.close()
```

### La matemática del espectrograma

Un **espectrograma** parte el audio en ventanas cortas y calcula en cada una cuánta potencia hay en cada frecuencia, mediante la **transformada rápida de Fourier**, o FFT.

Con ventanas de 2048 muestras:

- La resolución en frecuencia es 48 000 / 2048, unos 23 Hz.
- Cada ventana dura unos 43 ms.
- Se solapan a la mitad.

Hay un compromiso inevitable: una ventana larga distingue mejor las frecuencias y peor los instantes.

El panel inferior dibuja la **planitud espectral**: la media geométrica de la potencia dividida entre su media aritmética. En el código la media geométrica se calcula como `exp` de la media de los logaritmos.

- Si la potencia está repartida por igual, vale 1.
- Si se concentra en un pico, se acerca a 0.

Un ruido blanco no llega a 1: cada celda del espectrograma fluctúa, y en teoría la planitud ronda 0,56. La etiqueta del gráfico dice «0.25 = ruido». El audio de un receptor ya está filtrado y no es blanco, lo que baja la planitud; no sé de qué medición salió ese 0,25.

**Experimento** · planitud de un ruido y de un tono

```python
import numpy as np
from scipy.signal import spectrogram

FS = 48000
t = np.arange(FS * 2) / FS
rng = np.random.default_rng(0)
ruido = rng.standard_normal(len(t))
tono = ruido + 30 * np.sin(2 * np.pi * 1000 * t)

for nombre, x in (("ruido", ruido),
                  ("con tono", tono)):
    f, _, S = spectrogram(
        x, FS, nperseg=2048, noverlap=1024)
    P = S[(f >= 300) & (f < 5000)] + 1e-14
    g = np.exp(np.log(P).mean(0))
    print(f"{nombre:9}",
          round(float((g / P.mean(0)).mean()), 3))
```

Salida:

```text
ruido     0.571
con tono  0.0
```

### El resumen en texto

**Código real** · `radiopases/analyze.py`

```python
def _resumen(r, p):
    L = [f"# {r['nombre']} · "
        f"{r['inicio_local'][:16].replace('T', ' ')} lo"
        f"cal", "", f"**Veredicto: {r['veredicto']}**",
        "", "## Captura", f"- Estación: "
        f"{p['indicativo']} · {C.grid_publico(p)} · "
        f"radio {r['estacion']['radio']} · antena "
        f"{r['estacion']['antena']}", f"- Audio: "
        f"`{Path(r['audio']).name}` "
        f"({r['niveles']['duracion_s']} s, pico "
        f"{r['niveles']['pico_dbfs']} dBFS, RMS "
        f"{r['niveles']['rms_dbfs']} dBFS)",
        f"- Inicio UTC: {r['inicio_utc'][:19]} "
        f"({r['fuente_hora']})",
        *([f"- ⚠ {r['aviso_hora']}"]
          if r.get("aviso_hora") else []),
        f"- Sintonía: {r['freq_mhz']:.4f} MHz",
        f"- Elevación máxima durante la grabación: "
        f"{r['elev_max']}°" + ("" if r["visible"]
          else " (BAJO EL HORIZONTE)"), "",
        "## Imágenes SSTV"]
    L += [f"- #{s['n']}: {s['lineas_ok']}/240 líneas "
        f"claras ({s['clase']}) · "
        f"{s['utc_ini'][11:19]}–{s['utc_fin'][11:19]} "
        f"UTC · elevación "
        f"{s['elev_ini']}°→{s['elev_fin']}°"
        for s in r["sstv"]] or ["- ninguna"]
    L += ["", "## Melodías de baliza"] + [f"- #{m['n']}:"
        f" {m['n_notas']} notas ({m['alturas']} "
        f"alturas)"
        f"{' · SEÑAL DÉBIL (detección sensible)'
            if str(m.get('sensibilidad','')).startswith(
                'alta') else ''}"
        f"{' · demodulada del IQ' if m.get('origen') ==
            'iq' else ''}"
        f" · {m['utc_ini'][11:19]} UTC · elevación "
        f"{m['elev']}° · audio limpio "
        f"`{Path(m['archivos']['limpia_mp3']).name}`"
        for m in r.get("melodias", [])] or ["- ninguna"]
    L += ["", "## CW con deriva (tono que se desplaza "
        "por el audio)"] + [f"- #{g['n']}: "
        f"{g['t0']:.0f}–{g['t1']:.0f} s · "
        f"{g['utc_ini'][11:19]} UTC · elevación "
        f"{g['elev']}° · tono "
        f"{g['f_ini']}→{g['f_fin']} Hz · ~{g['wpm']} "
        f"ppm · lectura TENTATIVA: `{g['texto']}` · "
        f"audio a tono fijo "
        f"`{Path(g['archivos']['tono_fijo_mp3']).name}`"
        for g in r.get("cw_deriva", [])] or ["- ninguna"]
    L += ["", "## CW"]
    if r["cw"]["analisis"]:
        a = r["cw"]["analisis"]
        L.append(f"- {a['freq']:.0f} Hz · {a['marcas']} "
            f"marcas · ~{a['wpm']} ppm · lectura "
            f"TENTATIVA: `{a['texto']}` (confianza "
            f"{a['confianza']})")
    else:
        L += [f"- candidato {c['freq']:.0f} Hz (puntaje "
            f"{c['puntaje']}, {c['marcas']} marcas)"
            for c in r["cw"]["candidatos"]] or [
            "- ninguno"]
    fm = r.get("fm") or {}
    if fm:
        L += ["", "## Tu sintonía frente al Doppler "
            "(radio FM sin corrección)"]
        vs = fm.get("ventana_sintonia") or []
        L += [f"- El satélite estuvo dentro de ±5 kHz "
            f"de {r['freq_mhz']:.4f} MHz solo en "
            f"{a:.0f}–{b:.0f} s (elevación hasta "
            f"{e}°). Fuera de ese tramo su señal "
            f"quedaba fuera del filtro del radio salvo "
            f"que resintonizaras a mano." for a, b,
            e in vs] or ["- El satélite no llegó a "
            "estar dentro de ±5 kHz de tu sintonía (si "
            "seguiste el Doppler a mano, ignora esto)."]
        L += [f"- Portadora FM presente "
            f"{e['t0']:.0f}–{e['t1']:.0f} s (ruido "
            f"−{e['caida_db']} dB)"
            + (f", tono fijo {e['tono_hz']} Hz"
              + (f" con {e['armonicos']} armónico(s)"
                if e["armonicos"] else "") if e["tono_hz"]
              else "") + ". Es una señal en el audio, no "
            "necesariamente del satélite."
            for e in fm.get("episodios", [])]
    L += ["",
        "## Otros satélites cerca de la sintonía"] + [
        f"- {v['nombre']} ({v['norad']}) {v['mhz']} MHz "
        f"{v['modo']}: máx {v['elev_max']}° desfase "
        f"{v['desfase_khz']:+} kHz" for v in r["vecinos"]]
    if not r["vecinos"]:
        L.append("- ninguno")
    if r["digital"]:
        L += ["", "## Decodificación digital",
            "| perfil | tramas | fuertes | controles de "
            "ruido |", "|---|---|---|---|"]
        L += [f"| {k} | {v['tramas']} | "
            f"{len(v['fuertes'])} | {v['controles']} |"
            for k, v in r["digital"].items()]
    L += ["", "Nota: una trama AX.25 corta sin "
        "indicativo legible casi siempre es un falso "
        "positivo del ruido."]
    if r.get("kostka"):
        L += kostka_pase.resumen_md(r["kostka"])
    for titulo, lineas, ok in informe.hallazgos(r, "es"):
        if titulo.startswith(("Telemetría AO-73",
              "Tramas de T.MicroSat")):
            L += ["", f"## {titulo}"] + [f"- {x}"
                for x in lineas]
    L += [f"- ⚠ {a}" for a in r.get("avisos_datos", [])]
    return "\n".join(L) + "\n"
```

Construye una lista de líneas y las une al final. Es la forma eficiente de armar un texto largo.

El truco `[... for ...] or ["- ninguna"]` aprovecha que una lista vacía cuenta como falsa: cada sección dice algo, aunque sea «ninguna». Que un informe diga explícitamente que no encontró nada es distinto de omitirlo.

La nota sobre las tramas AX.25 cortas sin indicativo aparece **siempre**. Es una cicatriz impresa en cada informe.

—El resumen incluye el indicativo del perfil —observó NILO.

—Y el título del espectrograma también. Para informar a un equipo es lo esperado. Antes de compartir cualquiera de los dos, la persona debe saber qué contiene.

## Bitácora del capítulo

- El orquestador coordina; los especialistas no se conocen.
- Pasar funciones como argumentos separa el cálculo de la presentación.
- Las precondiciones detienen el trabajo antes de inventar.
- No se lanza un buscador donde solo podría dar falsos positivos.
- Un fallo aislado no debe tumbar todo el análisis.
- El orden de un `if` encadenado es una política.
- Las palabras de un veredicto expresan certeza.
- Reejecutar no debe duplicar registros.

### Una crítica de diseño

`analizar` hace muchas cosas y conoce casos particulares de varios satélites. Una forma de ordenarla sería una lista de **buscadores** con una interfaz común: cada uno diría si aplica y qué encontró. Añadir un satélite sería añadir un elemento a la lista. Es una propuesta; la versión 7.4 no lo hace.

### Ejercicios del aprendiz

1. ¿Qué veredicto recibe una grabación con imagen y melodía?
2. ¿Qué pasaría si la regla del horizonte estuviera al final?

Primera: el de imagen, porque su rama está antes. La melodía sigue en el expediente. Segunda: cualquier hallazgo se anunciaría aunque el satélite fuera invisible.

## Epílogo del capítulo

—El juez es tan bueno como sus testigos —dijo Vantor—. Empecemos por el más antiguo.

Del altavoz salió un pitido interrumpido, largo y corto, que se deslizaba de agudo a grave.

—Es morse —dijo NILO—. Pero no se queda quieto.

---

[← Anterior](04-capitulo-4-el-mapa-del-cielo.md) · [Índice](README.md) · [Siguiente →](06-capitulo-6-puntos-rayas-y-un-tono-fugitivo.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
