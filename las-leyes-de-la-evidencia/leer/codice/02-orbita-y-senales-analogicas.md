[← Anterior](01-arranque-y-base.md) · [Índice](../README.md) · [Siguiente →](03-decodificadores-digitales.md)

# Códice Final II: órbita y señales analógicas

## radiopases/sat.py

Datos de SatNOGS, TLE, órbita y pases.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Datos de SatNOGS (cache local), busqueda de
satelites, orbita, Doppler y proximos pases."""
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

### \_leer

Lee una lista de SatNOGS, renovando la caché si es vieja.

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
```

### actualizar

Fuerza la descarga de las tres listas.

```python
def actualizar():
    for n in URL:
        _leer(n, True)
    return True
```

### base

Satélites, transmisores y TLE indexados.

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
```

### norads\_de

Números NORAD asociados a un satélite.

```python
def norads_de(s):
    return [int(n) for n in (s.get("norad_follow_id"),
          s.get("norad_cat_id")) if n]
```

### tle\_de

TLE de un satélite en las referencias.

```python
def tle_de(s, tles):
    for n in norads_de(s):
        if n in tles:
            return tles[n]
    return None
```

### epoca\_tle

Fecha de los elementos orbitales.

```python
def epoca_tle(tle):
    """fecha UTC de los elementos orbitales (columnas
    19-32 de la linea 1)"""
    yy = int(tle[1][18:20]); dia = float(tle[1][20:32])
    return dt.datetime(2000 + yy if yy < 57
        else 1900 + yy, 1, 1) + dt.timedelta(days=dia - 1)
```

### tle\_valido

Valida un TLE.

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

### tle\_de\_pase

TLE del pass.json si es válido.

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
```

### elegir\_tle

Elige el TLE más cercano a la grabación.

```python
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

### buscar\_satelite

Satélite, transmisores y TLE por NORAD.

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

### buscar

Búsqueda por nombre o número.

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

### observador

Observador de ephem para la estación.

```python
def observador(perfil):
    lat, lon = C.grid_a_latlon(perfil["grid"])
    o = ephem.Observer()
    o.lat, o.lon, o.elevation = str(lat), str(lon), float(
        perfil.get("altitud_m", 0))
    o.pressure = 0
    return o, lat, lon
```

### tabla\_orbita

Geometría y Doppler durante la grabación.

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

### en\_instante

Elevación, distancia y azimut en un momento.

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

### vecinos

Satélites visibles con frecuencias cercanas.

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

### proximos\_pases

Pases futuros.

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

## radiopases/analyze.py

Orquesta el análisis de una grabación y guarda los resultados.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Orquestador: analiza una grabacion de un pase de
principio a fin y deja todo ordenado en
datos/capturas/."""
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

### \_rel

Convierte una ruta en relativa a la carpeta de datos, con barras /.

```python
def _rel(p):
    return str(Path(p).resolve().relative_to(
          C.DATOS.resolve())).replace("\\", "/")
```

### \_espectrograma

Dibuja los cuatro paneles: audio, elevación, desfase y planitud.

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

### analizar

Flujo completo: hora, TLE, órbita, decodificadores, figuras, veredicto y archivos.

```python
def analizar(ruta_audio, norad, freq_mhz, nombre=None,
    inicio_local=None, cw_freq=None, digital_on=False,
    log=print, progreso=lambda p, m="": None,
    inicio_zona="local"):
    perfil = C.cargar_perfil()
    ruta_audio = Path(ruta_audio)
    progreso(0.02, "Hora de inicio")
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
    pref = re.sub(
        r"_(audio_raw|audio_clean|audio_desde_IQ)$", "",
        ruta_audio.stem, flags=re.I)
    # viajan con la captura, para poder re-analizar
    for extra in [ruta_iq,
        ruta_audio.with_name(pref + "_pass.json")]:
        if (extra and extra.is_file()
            and extra.resolve() != (carpeta / "audio"
              / extra.name).resolve()):
            shutil.copy2(extra,
                carpeta / "audio" / extra.name)
    if es_kos or es_datos or es_tm2:
        if ruta_iq:
            ruta_iq = carpeta / "audio" / ruta_iq.name
        # cargaron solo el IQ: se deriva el audio (parte
        # real = USB)
        if (ruta_iq and ruta_iq.resolve() ==
            destino.resolve()):
            iqd = kostka_pase.leer_iq(ruta_iq)
            if iqd and iqd[0] == FS:
                y = iqd[1].real.astype(np.float64)
                y /= np.abs(y).max() + 1e-9
                destino = carpeta / "audio" / (
                    re.sub(r"_?baseband.*$", "",
                      ruta_iq.stem,
                      flags=re.I) + "_audio_desde_IQ.wav")
                cw.guardar_wav(y * 0.9, destino)
    iqd = kostka_pase.leer_iq(
        ruta_iq) if es_tm2 and ruta_iq else None
    # T.MicroSat-2 manda melodia Y datos: con IQ no se
    # busca SSTV ni CW
    tm2_iq = bool(iqd and iqd[0] == FS)
    del iqd
    sin_voz = es_datos or tm2_iq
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
    cortes = [c for c in audio.cortes_memoria(x)
        if c < dur - 15]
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

    # ---------------- SSTV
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

    # ---------------- CW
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

    # ---------------- baliza CW cuyo tono deriva
    # (sintonia sin corregir Doppler): cw.py solo ve tonos
    # fijos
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

    # ---------------- KOSTKA: baliza CW con sus campos y
    # telemetria AX.25 9600 Bd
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

    # ---------------- satelites de datos (necesitan el IQ
    # del SDR)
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
                log(f"{sat_nom}: error {e}")

    # ---------------- melodias de baliza (secuencias de
    # notas)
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

    # ---------------- ventana de sintonia (radios FM sin
    # Doppler) y portadoras FM presentes en el audio
    try:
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
        log(f"Ventana de sintonia: error {e}")

    # ---------------- digital (opcional, lento)
    if digital_on:
        progreso(0.65, "Decodificacion digital")
        ns = sat.norads_de(s)
        d, hexd = digital.decodificar(x, ns, nombre, txs,
            f_sint, res_dir, log=log)
        res["digital"] = d
        (res_dir / "decodificacion_hexdump.txt"
          ).write_text(hexd, encoding="utf-8")

    # ---------------- figuras y audios
    progreso(0.85, "Espectrograma y audios")
    titulo = (f"{perfil['indicativo']} "
        f"{C.grid_publico(perfil)} · {nombre} · "
        f"{loc0:%Y-%m-%d %H:%M:%S} local "
        f"({utc0:%H:%M:%S} UTC) · sintonia "
        f"{freq_mhz:.4f} MHz")
    _espectrograma(x, res_dir / "espectrograma.png",
        titulo, tabla, f_sat, f_sint, tle, utc0, perfil,
        cortes, sstv_t, cw_f)
    audio.exportar_filtrado(destino,
        res_dir / "mejorado_completo.wav", hp=250,
        lp=4500)
    res["archivos"].update({"espectrograma": _rel(res_dir
            / "espectrograma.png"),
          "mejorado_completo": _rel(res_dir
            / "mejorado_completo.wav")})

    # ---------------- ficha del satelite (imagen
    # informativa con su fotografia), guardada junto a los
    # resultados
    try:
        from . import ficha
        res["archivos"]["ficha"] = _rel(ficha.crear(res,
              res_dir / "ficha_satelite.png"))
    except Exception as e:
        log(f"Ficha del satelite: error {e}")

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
    if res.get("kostka"):
        try:
            rep = kostka_pase.crear_reporte(res,
                res_dir / "reporte_KOSTKA")
            if rep:
                res["kostka"]["reporte"] = _rel(rep)
        except Exception as e:
            log(f"Reporte KOSTKA: error {e}")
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

### \_resumen

Arma el resumen en Markdown.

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

### \_registrar

Añade o reemplaza la fila de la captura en el registro CSV.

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

### listar

Lee todas las capturas para el diario.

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

## radiopases/cw.py

Morse de tono fijo.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Deteccion de balizas CW (morse): tono estrecho que
se enciende y apaga. Limpieza del audio y lectura
tentativa."""
import wave
import numpy as np
from scipy.signal import (butter, hilbert, sosfiltfilt,
    spectrogram)

FS = 48000
MORSE = {".-": "A", "-...": "B", "-.-.": "C", "-..": "D",
    ".": "E", "..-.": "F", "--.": "G", "....": "H",
    "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P",
    "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z", "-----": "0", ".----": "1",
    "..---": "2", "...--": "3", "....-": "4",
    ".....": "5", "-....": "6", "--...": "7",
    "---..": "8", "----.": "9", "/": "/", "-..-.": "/",
    "..--..": "?"}
```

### detectar

Candidatos a tono manipulado en frecuencia fija.

```python
def detectar(x, fmin=300, fmax=3200, umbral=16.0,
    min_seg=15.0):
    """Busca un tono que aparece a rafagas. Devuelve
    lista de {freq, razon, duty, t0, t1}. Los ruidos
    de banda ancha y las lineas fijas del equipo
    (siempre encendidas) no cuentan: se exige que el
    tono se destaque solo a ratos."""
    if len(x) < FS * 8:
        return []
    f, t, S = spectrogram(x, FS, nperseg=8192,
        noverlap=6144, mode="psd")
    b = (f >= fmin) & (f <= fmax)
    f = f[b]
    S = S[b].T + 1e-20
    med = np.median(S, 0); p99 = np.percentile(S, 99, 0)
    r = p99 / med
    # contraste local: el pico debe superar a sus vecinos
    k = 12
    vec = np.array([np.median(np.r_[r[max(0, i - k):max(0,
                i - 2)], r[i + 3:i + k + 1]]) if i > 2
          else np.median(r[3:k]) for i in range(len(r))])
    puntaje = r / np.maximum(vec, 1e-9)
    out = []
    for i in np.argsort(-puntaje)[:6]:
        if r[i] < umbral or puntaje[i] < 2.0:
            continue
        if any(abs(f[i] - o["freq"]) < 60 for o in out):
            continue
        # la rafaga debe estar encendida solo una parte
        # del tiempo (no portadora continua)
        on = S[:, i] > med[i] * 8
        duty = float(on.mean())
        if not (0.01 <= duty <= 0.7):
            continue
        # afinar frecuencia
        fi = int(np.argmax(S[:,
                max(0, i - 2):i + 3].sum(0))) + max(0,
            i - 2)
        out.append({"freq": float(round(f[fi], 1)),
              "razon": float(round(r[i], 1)),
              "duty": round(duty, 3)})
    return out[:3]
```

### envolvente

Filtro estrecho y envolvente del tono.

```python
def envolvente(x, f0, ancho=18, ms=10):
    y = sosfiltfilt(butter(4, [f0 - ancho, f0 + ancho],
          "band", fs=FS, output="sos"), x)
    h = int(FS * 0.022)
    e = np.convolve(np.abs(hilbert(y)), np.ones(h) / h,
        "same")
    return y, e
```

### \_refer

Envolvente del ruido en una frecuencia vecina.

```python
def _refer(x, f0, desp):
    s = sosfiltfilt(butter(4,
          [f0 + desp - 15, f0 + desp + 15], "band", fs=FS,
          output="sos"), x)
    h = int(FS * 0.022)
    return np.convolve(np.abs(hilbert(s)), np.ones(h) / h,
        "same")
```

### compuerta

Resta el ruido y abre el audio solo cuando hay señal.

```python
def compuerta(x, f0, k=1.6):
    """Filtro estrecho + compuerta de ruido. Conserva
    la senal real (no sintetiza). Devuelve (audio,
    puerta, d, umbral)."""
    y, e = envolvente(x, f0)
    ruido = (_refer(x, f0, 75) + _refer(x, f0, -75)) / 2
    d = np.clip(e - ruido, 0, None)
    th = k * np.percentile(d, 90) * 0.6
    h = int(FS * 0.006)
    g = np.clip((d - th) / (th * 0.8 + 1e-12), 0, 1)
    g = np.convolve(g, np.ones(h) / h, "same")
    out = y * g
    pico = np.percentile(np.abs(out), 99.9)
    out = np.clip(out * 0.9 / (pico + 1e-12), -0.95, 0.95)
    return out, g, d, th
```

### guardar\_wav

Escribe un WAV mono de 16 bits.

```python
def guardar_wav(audio, ruta):
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes((audio * 32767).astype(
              "<i2").tobytes())
```

### marcas

Convierte la compuerta en marcas con inicio y duración.

```python
def marcas(g, d, th, fs_env=FS):
    """Marcas (inicio_s, duracion_s) a partir de la
    compuerta."""
    on = g > 0.5; res = []; i = 0; n = len(on)
    paso = 100; sub = on[::fs_env // paso]
    while i < len(sub):
        if sub[i]:
            j = i
            while j < len(sub) and sub[j]:
                j += 1
            if (j - i) >= 5:                    # >= 50 ms
                res.append((i / paso, (j - i) / paso))
            i = j
        else:
            i += 1
    return res
```

### leer\_morse

Lectura tentativa con velocidad y confianza.

```python
def leer_morse(ms):
    """Lectura TENTATIVA: agrupa las marcas en puntos y
    rayas. Devuelve dict con texto, wpm y confianza."""
    if len(ms) < 6:
        return {"texto": "", "wpm": None,
            "confianza": 0.0, "marcas": len(ms),
            "puntos_ms": None}
    dur = np.array([d for _, d in ms])
    cortas = dur[dur <= np.percentile(dur, 60)]
    punto = float(np.median(cortas)) if len(
        cortas) else float(np.median(dur))
    punto = min(max(punto, 0.06), 0.25)
    texto = []; letra = ""; claras = 0
    for i, (t, d) in enumerate(ms):
        r = d / punto
        if r < 1.8:
            letra += "."; claras += abs(r - 1) < 0.5
        else:
            letra += "-"; claras += abs(r - 3) < 0.9
        gap = (ms[i + 1][0]
            - (t + d)) / punto if i + 1 < len(ms) else 99
        if gap > 2.2:
            texto.append(MORSE.get(letra, "?"))
            letra = ""
            if gap > 5.5:
                texto.append(" ")
    letras = "".join(texto).strip()
    reconocidas = sum(c not in "? "
        for c in letras) / max(len([c for c in letras
            if c != " "]), 1)
    ls = [c for c in letras if c not in " ?"]
    # el ruido da casi solo E, T, I
    comunes = sum(c in "ETI" for c in ls) / max(len(ls),
        1)
    diversidad = min(1.0, len(set(ls)) / max(len(ls),
          1) * 1.6) * (1.0 if comunes < 0.4 else 0.4)
    conf = float(claras / len(ms)
        * reconocidas) * diversidad
    return {"texto": letras, "wpm": round(1.2 / punto, 1),
        "confianza": round(conf, 2), "marcas": len(ms),
        "puntos_ms": round(punto * 1000)}
```

### analizar

Limpia y lee un tono dado.

```python
def analizar(x, f0):
    audio, g, d, th = compuerta(x, f0)
    ms = marcas(g, d, th)
    r = leer_morse(ms)
    r.update({"freq": f0,
          "apertura_pct": round(float((g > 0.5).mean()
              * 100), 1),
          "lista_marcas": [(round(a, 2), round(b, 2))
            for a, b in ms][:400]})
    return audio, r
```

### buscar

Analiza los candidatos y los puntúa.

```python
def buscar(x, forzar_freq=None):
    """Detecta candidatos y los puntua con la
    regularidad del manipulado (marcas de 50-600 ms,
    una mayoria de puntos). Devuelve [(puntaje,
    audio_limpio, resultado)] ordenado. Con
    forzar_freq analiza solo esa frecuencia."""
    cands = [{"freq": float(forzar_freq), "razon": 0,
          "duty": 0}] if forzar_freq else detectar(x)
    out = []
    for c in cands:
        a, r = analizar(x, c["freq"])
        ms = r["lista_marcas"]
        if len(ms) < (6 if forzar_freq else 8):
            continue
        dur = np.array([d for _, d in ms])
        plaus = float(((dur >= 0.05)
              & (dur <= 0.6)).mean())
        gaps = np.array([ms[i + 1][0]
              - (ms[i][0] + ms[i][1])
              for i in range(len(ms) - 1)]) if len(
            ms) > 1 else np.array([1.0])
        # en morse real hay muchos huecos de 1 unidad
        cortos = float((gaps < 0.35).mean())
        puntaje = len(ms) * plaus * (0.3 + cortos) * (0.3
            + r["confianza"])
        r.update({"razon": c["razon"], "duty": c["duty"],
              "plausibles": round(plaus, 2),
              "huecos_cortos": round(cortos, 2),
              "puntaje": round(puntaje, 1)})
        out.append((puntaje, a, r))
    out.sort(key=lambda t: -t[0])
    return out
```

## radiopases/cwglide.py

Morse cuyo tono se desplaza.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Baliza CW con deriva: la portadora manipulada
(morse) se desplaza por el audio porque la sintonia
no sigue el Doppler (o porque se mueve la perilla).
cw.py busca un tono fijo y no la ve. Aqui se buscan
rampas de tono (suma de energia a lo largo de rectas
en el espectrograma), se sigue la cresta, se lee el
morse de su envolvente y se puede bajar el tono a
una frecuencia fija. Solo desplaza y filtra: no
sintetiza nada."""
import numpy as np
from scipy.signal import (stft, butter, sosfiltfilt,
    hilbert)
from .cw import MORSE, FS

# 23 Hz por bin, 10 ms por cuadro
NPERSEG, HOP = 2048, 480
DT = HOP / FS
FMIN, FMAX = 350, 2800
```

### \_stft

Espectrograma limitado a la banda de interés.

```python
def _stft(x):
    f, t, Z = stft(x, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP, padded=False)
    b = (f >= FMIN - 150) & (f <= FMAX + 150)
    return f[b], t, np.abs(Z[b])
```

### \_blanquear

Quita el fondo por frecuencia y por instante.

```python
def _blanquear(A, f):
    """Log-espectro menos su fondo por frecuencia
    (lineas fijas del equipo) y por cuadro; fuera de
    FMIN..FMAX vale 0."""
    L = np.log(A + 1e-9)
    L = L - np.median(L, 1, keepdims=True)
    L = L - np.median(L, 0, keepdims=True)
    L = np.clip(L, 0, None)
    L[(f < FMIN) | (f > FMAX)] = 0
    return L
```

### \_rampas

Busca la recta con más energía en una ventana.

```python
def _rampas(L, f, i0, i1, pend=np.arange(-150, 151, 5)):
    """Mejor recta (f0, pendiente Hz/s) en la ventana
    por suma de energia blanqueada. Devuelve (z,
    f_ini, pendiente)."""
    seg = L[:, i0:i1]
    nb, n = seg.shape
    df = f[1] - f[0]
    tt = np.arange(n) * DT
    fr = np.arange(nb)
    mejor = (-1e9, 0, 0); pun = []
    for s in pend:
        idx = fr[:, None] + np.round(s * tt[None, :]
            / df).astype(int)
        ok = (idx >= 0) & (idx < nb)
        v = np.where(ok, seg[np.clip(idx, 0, nb - 1),
              np.arange(n)[None, :]], 0).sum(1) / n
        v = np.where(ok.mean(1) >= 0.9, v, 0)
        j = int(v.argmax()); pun.append(v[j])
        if v[j] > mejor[0]: mejor = (v[j], j, s)
    pun = np.array(pun)
    z = (mejor[0] - np.median(pun)) / (
        np.median(np.abs(pun - np.median(pun))) * 1.4826
        + 1e-9)
    return float(z), float(f[mejor[1]]), float(mejor[2])
```

### \_cresta\_en\_banda

Sigue la cresta cerca de la recta con Viterbi.

```python
def _cresta_en_banda(L, f, i0, i1, f_ini, pend,
    ancho=90.0, paso=2, pen=0.2):
    """Viterbi de la cresta dentro de +-ancho Hz de la
    recta hallada."""
    n = i1 - i0
    tt = np.arange(n) * DT
    centro = f_ini + pend * tt
    k = np.arange(len(f))
    mask = np.abs(f[:, None] - centro[None, :]) <= ancho
    S = np.where(mask, L[:, i0:i1], -1e3)
    nb = len(f)
    C = np.empty_like(S)
    P = np.zeros(S.shape, np.int32)
    C[:, 0] = S[:, 0]
    for i in range(1, n):
        best = np.full(nb, -1e18); arg = k.copy()
        for d in range(-paso, paso + 1):
            sh = np.roll(C[:, i - 1], d)
            if d > 0: sh[:d] = -1e18
            if d < 0: sh[d:] = -1e18
            sh = sh - pen * abs(d)
            m = sh > best
            best = np.where(m, sh, best)
            arg = np.where(m, k - d, arg)
        C[:, i] = best + S[:, i]; P[:, i] = arg
    j = int(C[:, -1].argmax())
    path = np.empty(n, np.int32)
    path[-1] = j
    for i in range(n - 1, 0, -1):
        j = P[j, i]; path[i - 1] = j
    return path
```

### \_env\_db

Envolvente en dB a lo largo de la trayectoria.

```python
def _env_db(A, path, i0):
    e = np.array([A[max(p - 1, 0):p + 2, i0 + i].max()
          for i, p in enumerate(path)])
    return 20 * np.log10((e + 1e-12)
        / (np.median(e) + 1e-12))
```

### \_leer

Umbral, marcas y texto morse.

```python
def _leer(e_db):
    """Umbral entre nivel bajo y alto -> marcas ->
    puntos/rayas -> texto. Devuelve (texto,
    marcas[(t0,dur)], wpm)."""
    e = np.convolve(e_db, np.ones(3) / 3, "same")
    lo, hi = np.percentile(e, 25), np.percentile(e, 90)
    on = e > (lo + hi) / 2
    runs = []; s = on[0]; n = 0; a = 0
    for i, v in enumerate(on):
        if v == s: n += 1
        else:
            runs.append((s, n * DT, a * DT))
            a = i
            s = v
            n = 1
    runs.append((s, n * DT, a * DT))
    marcas = [(a, d) for s_, d,
        a in runs if s_ and d >= 0.03]
    if len(marcas) < 6:
        return "", marcas, None
    dur = np.array([d for _, d in marcas])
    punto = float(np.median(dur[dur <= np.percentile(dur,
              60)]))
    punto = min(max(punto, 0.04), 0.25)
    txt = ""; cur = ""
    for s_, d, a in runs:
        if d < 0.03: continue
        if s_: cur += "." if d < 2.0 * punto else "-"
        elif d >= 2.0 * punto:
            if cur: txt += MORSE.get(cur, "?"); cur = ""
            if d > 4.3 * punto: txt += " "
    if cur: txt += MORSE.get(cur, "?")
    return txt.strip(), marcas, round(1.2 / punto, 1)
```

### \_manipulado

Decide si la envolvente parece morse.

```python
def _manipulado(marcas, e_db):
    """Morse real: muchas marcas de 40-600 ms, el tono
    sube del ruido y esta encendido solo parte del
    tiempo."""
    if len(marcas) < 12: return False
    d = np.array([m[1] for m in marcas])
    ok = float(((d >= 0.04) & (d <= 0.6)).mean())
    lo, hi = np.percentile(e_db, 25), np.percentile(e_db,
        90)
    duty = float((e_db > (lo + hi) / 2).mean())
    return ok > 0.8 and (hi
        - lo) > 12 and 0.15 < duty < 0.75
```

### buscar

Encuentra y lee balizas cuyo tono deriva.

```python
def buscar(x, ventana=10.0, paso_s=5.0, z_min=2.5,
    mov_min=40.0):
    """Lista de balizas CW cuyo tono deriva:
    {t0,t1,texto,marcas,wpm,f_ini,f_fin,\
contraste_db,_traza}.
    Si el tono es fijo, lo cubre cw.py."""
    if len(x) < FS * 10: return []
    f, t, A = _stft(x)
    L = _blanquear(A, f)
    n = A.shape[1]
    w = int(ventana / DT)
    st = int(paso_s / DT)
    hits = []
    for i0 in range(0, max(n - w // 2, 1), st):
        i1 = min(i0 + w, n)
        if i1 - i0 < w // 2: break
        z, f0, s = _rampas(L, f, i0, i1)
        if z < z_min or abs(s) * (i1 - i0) * DT < mov_min:
            continue
        path = _cresta_en_banda(L, f, i0, i1, f0, s)
        e = _env_db(A, path, i0)
        txt, marcas, wpm = _leer(e)
        if _manipulado(marcas, e): hits.append((i0, i1))
    res = []; g = []
    for h in hits:
        if g and h[0] <= g[-1][1]:
            g.append((g[-1][0], max(g[-1][1], h[1])))
        else: g.append(h)
    # fusionar ventanas contiguas
    fus = []
    for a, b in g:
        if fus and a <= fus[-1][1]:
            fus[-1] = (fus[-1][0], max(fus[-1][1], b))
        else: fus.append((a, b))
    w5 = int(5.0 / DT)
    for a, b in fus:
        # el tono puede reajustarse (cambio de sintonia):
        # se ajusta una recta cada 5 s y se pega la
        # envolvente de todos los tramos
        e_all = []; traza_t = []; traza_f = []; cont = []
        for i0 in range(a, b, w5):
            i1 = min(i0 + w5, n)
            if i1 - i0 < w5 // 2: break
            z, f0, s = _rampas(L, f, i0, i1)
            path = _cresta_en_banda(L, f, i0, i1, f0, s)
            e = _env_db(A, path, i0)
            e_all.append(e)
            traza_t.append(t[i0:i1])
            traza_f.append(f[path])
            cont.append(float(np.percentile(e,
                    90) - np.percentile(e, 25)))
        e_all = np.concatenate(e_all)
        tt = np.concatenate(traza_t)
        ff = np.concatenate(traza_f)
        txt, marcas, wpm = _leer(e_all)
        ls = [c for c in txt if c not in " ?"]
        # el ruido solo da E, T, I, N: se exige variedad
        # de letras y un contraste claro en algun tramo
        if max(cont) < 12 or len(set(ls)) < 5 or sum(c
            in "ETIN" for c in ls) > 0.65 * max(len(ls),
            1):
            continue
        res.append({"t0": round(float(t[a]), 1),
              "t1": round(float(tt[-1]), 1), "texto": txt,
              "marcas": len(marcas), "wpm": wpm,
              "f_ini": round(float(ff[:5].mean())),
              "f_fin": round(float(ff[-5:].mean())),
              "contraste_db": round(float(max(cont)), 1),
              "_traza": (tt, ff)})
    return res
```

### bajar\_tono

Desplaza el tono a una frecuencia fija y filtra.

```python
def bajar_tono(x, traza, t0, t1, f_fijo=700.0,
    ancho=60.0):
    """Mezcla el tono que deriva hasta f_fijo (solo
    cambio de frecuencia) y lo filtra. Devuelve
    audio float mono en [-1,1]."""
    tt, ff = traza
    a = int(t0 * FS)
    b = int(t1 * FS)
    ts = np.arange(a, b) / FS
    fi = np.interp(ts, tt, ff)
    h = int(0.3 * FS)
    fi = np.convolve(np.pad(fi, h, mode="edge"),
        np.ones(h) / h, "same")[h:-h]
    ph = 2 * np.pi * np.cumsum(fi - f_fijo) / FS
    y = np.real(hilbert(x[a:b]) * np.exp(-1j * ph))
    y = sosfiltfilt(butter(4,
          [f_fijo - ancho, f_fijo + ancho], "band", fs=FS,
          output="sos"), y)
    return y / (np.percentile(np.abs(y),
          99.9) + 1e-12) * 0.9
```

## radiopases/sstv.py

SSTV Robot 36.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Deteccion y decodificacion automatica de imagenes
SSTV Robot 36 (ISS / ARISS) desde el audio de un
radio FM.

Robot 36: 240 lineas de 150 ms. Cada linea:
sincronismo 9 ms a 1200 Hz, porche 3 ms a 1500 Hz,
luminancia 88 ms (1500 Hz = negro, 2300 Hz =
blanco), separador 4,5 ms (1500 Hz en lineas pares,
2300 Hz en impares), porche 1,5 ms a 1900 Hz y croma
44 ms (R-Y en pares, B-Y en impares)."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter
from scipy.signal import butter, hilbert, sosfiltfilt

FS = 48000
T_SYNC, T_PORCH, T_Y, T_SEP, T_PORCH2, T_C = (0.009,
    0.003, 0.088, 0.0045, 0.0015, 0.044)
LINEAS, P_NOM = 240, 0.150
_SOS = butter(6, [1000, 2600], btype="band", fs=FS,
    output="sos")
```

### frecuencia\_instantanea

Frecuencia del audio muestra a muestra.

```python
def frecuencia_instantanea(x):
    s = sosfiltfilt(_SOS, x)
    z = hilbert(s)
    amp2 = np.abs(z[1:]) ** 2
    fi = np.diff(np.unwrap(np.angle(z))) * FS / (2
        * np.pi)
    k = np.ones(24)
    return np.convolve(fi * amp2, k,
        "same") / (np.convolve(amp2, k, "same") + 1e-20)
```

### \_indicador

Marca dónde hay sincronismo.

```python
def _indicador(fi):
    ind = (fi < 1350).astype("f8"); n = int(T_SYNC * FS)
    return np.convolve(ind, np.ones(n) / n, "same")
```

### \_plegar

Superpone periodos y mide la altura del pico.

```python
def _plegar(ind, periodos, celdas=600):
    t = np.arange(len(ind)) / FS
    mejor = (-1.0, P_NOM, 0, None)
    for P in periodos:
        fase = ((t % P) / P * celdas).astype(int)
        perfil = np.bincount(fase, weights=ind,
            minlength=celdas) / np.maximum(
            np.bincount(fase, minlength=celdas), 1)
        z = (perfil.max() - perfil.mean()) / (perfil.std()
            + 1e-9)
        if z > mejor[0]:
            mejor = (z, P, int(perfil.argmax()), perfil)
    return mejor
```

### ventanas\_z

Puntuación Robot 36 por ventana.

```python
def ventanas_z(x, ventana=12.0, paso=3.0, progreso=None):
    """Puntuacion de 'huella Robot 36' por ventana:
    [(t0, t1, z)]. El ruido da z<3.8; SSTV da
    4.4-4.9."""
    n = len(x) / FS; pts = []; t = 0.0
    periodos = np.linspace(P_NOM - 0.00045,
        P_NOM + 0.00045, 7)
    while t + 4 <= n:
        a = int(t * FS)
        b = min(len(x), int((t + ventana) * FS))
        if b - a < 4 * FS:
            break
        fi = frecuencia_instantanea(x[a:b])
        z = _plegar(_indicador(fi), periodos)[0]
        pts.append((t, t + (b - a) / FS, float(z)))
        if progreso:
            progreso(t / n)
        t += paso
    return pts
```

### detectar

Une las ventanas que superan el umbral.

```python
def detectar(x, ventana=12.0, paso=4.0, umbral=4.2,
    progreso=None):
    """Tramos con la huella del sincronismo de Robot 36
    (pulso de 1200 Hz cada 150 ms). Devuelve [(t0,
    t1, z_max)]."""
    segs = []; actual = None
    for t0, t1, z in ventanas_z(x, ventana, paso,
        progreso):
        if z >= umbral:
            if actual and t0 <= actual[1] + 0.01:
                actual[1] = t1
                actual[2] = max(actual[2], z)
            else:
                actual = [t0, t1, z]; segs.append(actual)
    return [(a, b, c) for a, b, c in segs]
```

### \_muestrear

Promedia la frecuencia en intervalos iguales.

```python
def _muestrear(fi, ta, tb, n):
    bordes = np.linspace(ta, tb, n + 1) * FS
    c = np.concatenate(([0.0], np.cumsum(fi)))
    i0 = np.clip(bordes[:-1].astype(int), 0, len(fi))
    i1 = np.clip(np.maximum(bordes[1:].astype(int),
          i0 + 1), 0, len(fi))
    return (c[i1] - c[i0]) / np.maximum(i1 - i0, 1)
```

### \_a\_nivel

Convierte frecuencia en brillo.

```python
def _a_nivel(f):
    return np.clip((f - 1500) / 800 * 255, 0, 255)
```

### \_calidad\_lineas

Calidad del sincronismo de cada línea.

```python
def _calidad_lineas(fi, t_sync, P):
    n = int((len(fi) / FS - t_sync) / P)
    q = np.zeros(max(n, 0))
    for k in range(n):
        ts = t_sync + k * P
        if ts < 0:
            continue
        s = fi[int(ts * FS):int((ts + T_SYNC) * FS)]
        q[k] = np.mean(s < 1350) if len(s) else 0
    return q
```

### decodificar\_tramo

Reconstruye una imagen.

```python
def decodificar_tramo(x, t0, t1, relleno=1.5):
    """Decodifica UNA imagen cuyo final cae dentro de
    [t0, t1] (segundos del audio). Devuelve dict o
    None."""
    a0 = max(0.0, t0 - relleno)
    a1 = min(len(x) / FS, t1 + relleno)
    xs = x[int(a0 * FS):int(a1 * FS)]
    fi = frecuencia_instantanea(xs)
    z, P, celda, perfil = _plegar(_indicador(fi),
        np.linspace(P_NOM - 0.0004, P_NOM + 0.0004, 81))
    t_sync = (celda + 0.5) / 600 * P - T_SYNC / 2
    q = _calidad_lineas(fi, t_sync, P)
    if len(q) < 20:
        return None
    qs = np.convolve(q, np.ones(5) / 5, "same")
    buenas = np.flatnonzero(qs > 0.4)
    if len(buenas) < 12:
        return None
    n_ult = int(buenas[-1])
    n_pri = max(0, n_ult - LINEAS + 1)
    n_ult = min(n_ult, len(q) - 2)
    Y = np.zeros((LINEAS, 320))
    Cc = np.zeros((LINEAS, 160))
    sep = np.zeros(LINEAS)
    cal = np.zeros(LINEAS)
    for j in range(LINEAS):
        n = n_ult - (LINEAS - 1) + j
        ts = t_sync + n * P
        if n < 0 or ts < 0 or ts + P > len(fi) / FS:
            continue
        Y[j] = _muestrear(fi, ts + T_SYNC + T_PORCH,
            ts + T_SYNC + T_PORCH + T_Y, 320)
        t1_ = ts + T_SYNC + T_PORCH + T_Y
        i0 = int((t1_ + 0.0008) * FS)
        sep[j] = np.median(
            fi[i0:max(int((t1_ + T_SEP - 0.0008) * FS),
                i0 + 1)])
        Cc[j] = _muestrear(fi, t1_ + T_SEP + T_PORCH2,
            t1_ + T_SEP + T_PORCH2 + T_C, 160)
        cal[j] = q[n]
    idx = np.arange(LINEAS)
    score0 = np.sum(cal * (sep - 1900)
        * np.where(idx % 2 == 0, -1, 1))
    par0 = 0 if score0 >= 0 else 1
    Yn = _a_nivel(Y)
    Cn = _a_nivel(Cc)
    rgb = np.zeros((LINEAS, 320, 3))
    for k in range(LINEAS):
        es_ry = (k - par0) % 2 == 0
        otro = k + 1 if k + 1 < LINEAS else k - 1
        ry, by = (Cn[k],
            Cn[otro]) if es_ry else (Cn[otro], Cn[k])
        cr = np.repeat(ry, 2) - 128
        cb = np.repeat(by, 2) - 128
        rgb[k, :, 0] = Yn[k] + 1.402 * cr
        rgb[k, :, 1] = Yn[k] - 0.344 * cb - 0.714 * cr
        rgb[k, :, 2] = Yn[k] + 1.772 * cb
    rgb = np.clip(rgb, 0, 255).astype("u1")
    gris = np.clip(Yn, 0, 255).astype("u1")
    t_fin = a0 + t_sync + (n_ult + 1) * P
    return {"rgb": rgb, "gris": gris, "calidad": cal,
        "periodo_ms": P * 1000, "z": float(z),
        "t_inicio": t_fin - LINEAS * P, "t_fin": t_fin,
        "lineas_ok": int((cal > 0.6).sum()),
        "lineas_parciales": int(((cal > 0.3)
            & (cal <= 0.6)).sum())}
```

### reparar

Interpola líneas dañadas.

```python
def reparar(rgb, calidad, umbral=0.6, maximo=14):
    """Rellena las lineas con mal sincronismo
    interpolando entre las vecinas buenas (solo para
    publicar)."""
    out = rgb.astype("f4")
    buenas = np.flatnonzero(calidad >= umbral)
    n = 0
    for l in np.flatnonzero(calidad < umbral):
        a = buenas[buenas < l]; b = buenas[buenas > l]
        if len(a) and len(b) and b[0] - a[-1] <= maximo:
            w = (l - a[-1]) / (b[0] - a[-1])
            out[l] = (1 - w) * rgb[a[-1]] + w * rgb[b[0]]
            n += 1
    return out.clip(0, 255).astype("u1"), n
```

### mejorar\_color

Filtra la imagen en color.

```python
def mejorar_color(rgb_rep):
    """Mediana en la luminancia y suavizado de la croma
    (el color de SSTV llega con mas ruido que el
    brillo)."""
    im = Image.fromarray(
        np.array(Image.fromarray(rgb_rep).resize((960,
              720), Image.NEAREST))).convert("YCbCr")
    a = np.array(im).astype("f4")
    a[..., 0] = median_filter(a[..., 0], size=(3, 3))
    for c in (1, 2):
        a[..., c] = gaussian_filter(median_filter(a[...,
                c], size=(9, 5)), (2, 1.5))
    a[..., 0] = np.clip((a[..., 0] - 12) * 1.08, 0, 255)
    return np.array(Image.fromarray(a.clip(0,
            255).astype("u1"), "YCbCr").convert("RGB"))
```

### mejorar\_gris

Filtra la imagen en blanco y negro.

```python
def mejorar_gris(gris):
    g = np.array(Image.fromarray(gris).resize((960, 720),
          Image.NEAREST)).astype("f4")
    b = gaussian_filter(median_filter(g, size=(3, 9)),
        (3, 2.0))
    lo, hi = np.percentile(b, 3), np.percentile(b, 99.7)
    return (np.clip((b - lo) / (hi - lo + 1e-6), 0,
          1) * 255).astype("u1")
```

### guardar\_imagenes

Guarda las versiones de la imagen.

```python
def guardar_imagenes(res, carpeta, prefijo):
    """Escribe PNG: original 640x480 (para ARISS),
    color grande, gris, reparada, mejorada. Devuelve
    rutas y metricas."""
    carpeta.mkdir(parents=True, exist_ok=True)
    rgb, cal = res["rgb"], res["calidad"]
    big = lambda a: Image.fromarray(a).resize((960, 720),
        Image.NEAREST)
    rep, nrep = reparar(rgb, cal)
    pct = res["lineas_ok"] / LINEAS
    f = {"original_640": carpeta
        / f"{prefijo}_original_640x480.png",
        "color": carpeta / f"{prefijo}_color.png",
        "gris": carpeta / f"{prefijo}_gris.png",
        "reparada_640": carpeta
        / f"{prefijo}_reparada_640x480.png",
        "mejorada_640": carpeta
        / f"{prefijo}_mejorada_640x480.png"}
    Image.fromarray(rgb).resize((640, 480),
        Image.LANCZOS).save(f["original_640"])
    big(rgb).save(f["color"])
    big(res["gris"]).save(f["gris"])
    Image.fromarray(rep).resize((640, 480),
        Image.LANCZOS).save(f["reparada_640"])
    if pct >= 0.5:
        Image.fromarray(mejorar_color(rep)).resize((640,
              480), Image.LANCZOS).save(f["mejorada_640"])
        f["publicar"] = f["mejorada_640"]
    # senal debil: el color es ruido; se publica en blanco
    # y negro filtrado
    else:
        Image.fromarray(mejorar_gris(res["gris"])).resize(
            (640, 480), Image.LANCZOS).save(
            f["mejorada_640"])
        f["publicar"] = f["mejorada_640"]
    np.save(carpeta / f"{prefijo}_calidad.npy", cal)
    return {k: str(v) for k, v in f.items()}, nrep
```

### clasificar

Clase según la fracción de líneas claras.

```python
def clasificar(pct):
    if pct >= 0.85: return "casi completa"
    if pct >= 0.5: return "parcial"
    return "debil"
```

## radiopases/melodia.py

Melodías de baliza: detección y limpieza.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Melodias de baliza (secuencias de notas cortas, p.
ej. Replicator-2): deteccion, recorte, limpieza y
espectrograma. No sintetiza nada: solo filtra, resta
ruido y amplifica el audio recibido."""
import subprocess, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.ndimage import (uniform_filter,
    uniform_filter1d, median_filter)
from scipy.signal import stft, istft, butter, sosfiltfilt
from . import config as C

FS = 48000
FMIN, FMAX = 280, 2600
# 85 ms de ventana, 10,7 ms de paso
NPERSEG, HOP = 4096, 512
```

### \_picos

Pico más destacado de cada instante.

```python
def _picos(x):
    """Por cuadro: frecuencia del pico mas prominente
    en FMIN..FMAX y su prominencia (dB sobre la
    mediana local)."""
    f, t, Z = stft(x, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP, padded=False)
    P = np.abs(Z) ** 2 + 1e-18
    b = (f >= FMIN) & (f <= FMAX)
    fb = f[b]
    Pb = 10 * np.log10(P[b])
    # ~ +-1,3 kHz... (61 bins * 11,7 Hz = 715 Hz)
    fondo = median_filter(Pb, size=(61, 1))
    prom = Pb - fondo; k = prom.argmax(0)
    return t, fb[k], prom[k, np.arange(len(t))]
```

### \_artefacto

Reconoce falsas melodías.

```python
def _artefacto(g):
    """True si el grupo de notas NO es una melodia:
    barrido monotono (tono que sube o baja, p. ej.
    una portadora fija vista a traves de la
    correccion Doppler), escalones periodicos
    (Doppler por software cada 2 s) o una sola
    altura dominante (portadora con parpadeo)."""
    hz = [h for *_, h in g]; n = len(hz)
    # una melodia recorre al menos ~4-5 semitonos; una
    # portadora con deriva no
    if 12 * np.log2(max(hz) / min(hz)) < 4.5:
        return True
    pasos = [np.sign(hz[i + 1] - hz[i])
        for i in range(n - 1) if hz[i + 1] != hz[i]]
    if len(pasos) >= 3 and abs(sum(pasos)) >= 0.8 * len(
        pasos):
        return True
    if n >= 6 and max(hz.count(h)
        for h in set(hz)) >= 0.6 * n:
        return True
    ini = np.array([a for a, _, _ in g])
    cuentas = np.histogram(np.mod(ini, 2.0), bins=20,
        range=(0, 2.0))[0]
    cuentas = np.r_[cuentas, cuentas[:1]]
    juntas = max(cuentas[i] + cuentas[i + 1]
        for i in range(20))
    # varias notas que empiezan siempre en la misma fase
    # de un ciclo de 2 s
    if n >= 8 and juntas >= 5 and juntas >= 0.15 * n:
        return True
    return False
```

### detectar

Detecta con umbral normal y, si no hay nada, sensible.

```python
def detectar(x, umbral_db=14.0, min_nota=0.10, hueco=2.0,
    min_notas=4, min_alturas=3, relajar=True):
    """Melodias de baliza. Primero con el umbral
    normal; si no hay ninguna, repite con un umbral
    mas bajo (senal debil o al borde del filtro del
    radio) pero con 6 notas minimo. Siempre descarta
    barridos, escalones periodicos y tonos con una
    sola altura."""
    out = _detectar(x, umbral_db, min_nota, hueco,
        min_notas, min_alturas)
    for m in out:
        m["sensibilidad"] = "normal"
    if not out and relajar:
        out = _detectar(x, 10.0, min_nota, hueco, 6,
            min_alturas)
        for m in out:
            m["sensibilidad"] = "alta (senal debil)"
    return out
```

### \_detectar

Forma notas y grupos y aplica los criterios.

```python
def _detectar(x, umbral_db, min_nota, hueco, min_notas,
    min_alturas):
    """Devuelve [{t0,t1,notas:[(t0,t1,hz)], alturas}]
    ordenadas en el tiempo."""
    t, hz, prom = _picos(x); fuerte = prom > umbral_db
    notas = []; i = 0; n = len(t)
    while i < n:
        if not fuerte[i]:
            i += 1; continue
        j = i
        # misma altura (< ~3 %)
        while j + 1 < n and fuerte[j + 1] and abs(
            np.log2(hz[j + 1] / hz[i])) < 0.05:
            j += 1
        dur = t[j] - t[i] + HOP / FS
        # tonos fijos > 2,5 s son portadoras/equipo, no
        # notas
        if min_nota <= dur <= 2.5:
            notas.append((float(t[i]),
                  float(t[j] + HOP / FS),
                  float(np.median(hz[i:j + 1]))))
        i = j + 1
    grupos = []; cur = []
    for nt in notas:
        if cur and nt[0] - cur[-1][1] > hueco:
            grupos.append(cur); cur = []
        cur.append(nt)
    if cur:
        grupos.append(cur)
    out = []
    for g in grupos:
        # pitidos agudos sueltos (restos de otra senal) no
        # deben tumbar una melodia
        bajas = [n_ for n_ in g if n_[2] <= 1300]
        # si los agudos son pocos se descartan; si son
        # muchos (voz, datos, SSTV) el grupo se rechaza
        if len(bajas) >= 0.75 * len(g) and bajas:
            g = bajas
        alturas = len({int(round(12 * np.log2(h / 440.0)))
              for _, _, h in g})
        dur_n = [b - a for a, b, _ in g]
        ritmo = sum(dur_n) / max(g[-1][1] - g[0][0], 1e-6)
        # una melodia de baliza: notas sostenidas (>= 0,2
        # s), poco silencio entre ellas y graves/medias
        # (voz, SSTV y datos dan notas cortas, dispersas o
        # agudas)
        if (len(g) >= min_notas and alturas >= min_alturas
            and np.median(dur_n) >= 0.2 and ritmo >= 0.5
            and max(h for *_, h in g) <= 1300
            and not _artefacto(g)):
            out.append({"t0": round(g[0][0], 2),
                  "t1": round(g[-1][1], 2),
                  "n_notas": len(g), "alturas": alturas,
                  "notas": [(round(a, 2), round(b, 2),
                      round(h)) for a, b, h in g]})
    return out
```

### Datos y nivel de módulo

```python
# 0,25 s de ventana, 20 ms de paso, pico/mediana minimo
IQ_VENTANA, IQ_PASO, IQ_UMBRAL = 12000, 960, 20.0
```

### detectar\_iq

Melodía débil en audio demodulado del IQ.

```python
def detectar_iq(y, min_nota=0.2, hueco=2.0, min_notas=4,
    min_alturas=3):
    """Melodia debil en audio demodulado del IQ
    (300-900 Hz). Ventana larga: gana sensibilidad
    frente a detectar(). El umbral se fijo con
    grabaciones sin melodia (T.MicroSat-1, AO-73,
    KOSTKA y frecuencias vacias): alli no forma
    grupos."""
    n, nf = IQ_VENTANA, 65536
    df = FS / nf
    ban = slice(int(150 / df), int(1400 / df))
    bus = np.arange(int(300 / df), int(900 / df))
    w = np.hanning(n); tramos = []; cur = []
    def cerrar():
        if cur and cur[-1][0] - cur[0][
            0] + IQ_PASO / FS >= min_nota:
            tramos.append((cur[0][0],
                  cur[-1][0] + IQ_PASO / FS,
                  float(np.median([c[1] for c in cur]))))
    for i in range(0, len(y) - n, IQ_PASO):
        S = np.abs(np.fft.rfft(y[i:i + n] * w, nf)) ** 2
        j = bus[np.argmax(S[bus])]
        if S[j] < IQ_UMBRAL * (np.median(S[ban]) + 1e-20):
            continue
        t, f = (i + n / 2) / FS, j * df
        if cur and t - cur[-1][0] <= 0.07 and abs(12
            * np.log2(f / np.median([c[1]
                  for c in cur]))) < 0.5:
            cur.append((t, f))
        else:
            cerrar(); cur = [(t, f)]
    cerrar()
    grupos = []
    for nt in tramos:
        if grupos and nt[0] - grupos[-1][-1][1] <= hueco:
            grupos[-1].append(nt)
        else:
            grupos.append([nt])
    out = []
    for g in grupos:
        alturas = len({int(round(12 * np.log2(h / 440.0)))
              for *_, h in g})
        if (len(g) >= min_notas and alturas >= min_alturas
            and not _artefacto(g)):
            out.append({"t0": round(float(g[0][0]), 2),
                  "t1": round(float(g[-1][1]), 2),
                  "n_notas": len(g), "alturas": alturas,
                  "sensibilidad": "IQ",
                  "notas": [(round(float(a), 2),
                      round(float(b), 2), round(h)) for a,
                    b, h in g]})
    return out
```

### \_limpiar

Paso banda y resta espectral de ruido.

```python
def _limpiar(seg, fmax=2200):
    """Filtro paso banda + resta espectral de ruido
    (percentil bajo por frecuencia) + compuerta
    suave."""
    seg = sosfiltfilt(butter(6, [FMIN, fmax], "band",
          fs=FS, output="sos"), seg)
    _, _, Z = stft(seg, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP)
    # nivel de ruido de cada instante
    mag = np.abs(Z)
    nivel = uniform_filter1d(np.median(mag, axis=0),
        5) + 1e-12
    # sigue los saltos (portadora que silencia y se va)
    ruido = np.percentile(mag / nivel, 50, axis=1,
        keepdims=True) * nivel
    g = uniform_filter(np.clip((mag - 2.5 * ruido)
          / (mag + 1e-12), 0, 1), (1, 3))
    _, y = istft(Z * g, FS, nperseg=NPERSEG,
        noverlap=NPERSEG - HOP)
    return y / (np.max(np.abs(y)) + 1e-12) * 0.9, seg / (
        np.max(np.abs(seg)) + 1e-12) * 0.9
```

### \_wav

Escribe un WAV mono.

```python
def _wav(ruta, y):
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes((np.clip(y, -1,
                1) * 32767).astype(np.int16).tobytes())
```

### procesar

Recorta, limpia y dibuja una melodía.

```python
def procesar(x, m, res_dir, pref="melodia", margen=6.0):
    """Recorta la melodia m con margen, genera
    limpia/filtrada (wav + mp3) y su espectrograma.
    Devuelve {archivos, t_ini, t_fin}."""
    a = max(0.0, m["t0"] - margen)
    b = min(len(x) / FS, m["t1"] + margen)
    # paso banda ajustado a las notas: mucho menos soplido
    tope = min(2200.0, max(h for *_,
          h in m["notas"]) * 1.25 + 50)
    limpia, filtrada = _limpiar(
        x[int(a * FS):int(b * FS)], tope)
    res_dir.mkdir(parents=True, exist_ok=True)
    wl, wf, ml = (res_dir / f"{pref}_limpia.wav",
        res_dir / f"{pref}_filtrada.wav",
        res_dir / f"{pref}_limpia.mp3")
    _wav(wl, limpia); _wav(wf, filtrada)
    subprocess.run([C.FFMPEG, "-y", "-loglevel", "error",
          "-i", str(wl), "-b:a", "192k", str(ml)])
    fig, ax = plt.subplots(2, 1, figsize=(12, 6),
        sharex=True)
    for q, y, nom in zip(ax, (filtrada, limpia),
        ("Filtrada y amplificada",
          "Limpia (resta de ruido)")):
        f, t, Z = stft(y, FS, nperseg=NPERSEG,
            noverlap=NPERSEG - 1024)
        k = f < 2000
        db = 20 * np.log10(np.abs(Z[k]) + 1e-6)
        q.pcolormesh(t + a, f[k], db, shading="auto",
            vmin=np.percentile(db, 20),
            vmax=np.percentile(db, 99.8), cmap="magma")
        q.set_title(nom)
        q.set_ylabel("Hz")
    ax[1].set_xlabel(
        "segundos desde el inicio de la grabacion")
    plt.tight_layout()
    png = res_dir / f"{pref}_espectrograma.png"
    plt.savefig(png, dpi=80)
    plt.close()
    return {"t_ini": round(a, 1), "t_fin": round(b, 1),
        "limpia_wav": wl, "limpia_mp3": ml,
        "filtrada_wav": wf, "espectrograma": png}
```

## radiopases/fm\_ventanas.py

Ventana de sintonía y portadoras en audio FM.

### Cabecera y preparación

```python
# RadioPases · Copyright (C) 2026 [autor original]
# (proyecto original)
# SPDX-License-Identifier: GPL-3.0-or-later
# Software libre sin garantía. Conserva la atribución de
# origen: ver NOTICE y LICENSE.
"""Diagnostico para radios FM (equipos portatiles) que
no corrigen el Doppler: 1) ventana de sintonia: en
que tramo de la grabacion el satelite estuvo
realmente dentro del filtro del radio (|desfase|
pequeño); 2) portadoras FM: tramos donde una senal
fuerte "aplasta" el ruido de fondo (silenciamiento
del ruido FM), con su tono fijo si lo tiene. Sirve
para explicar por que no se oyo algo y para no decir
'SIN RESULTADOS' cuando si hubo una senal en el
audio."""
import numpy as np
from scipy.signal import stft
from scipy.ndimage import uniform_filter1d

FS = 48000
```

### ventana\_sintonia

Tramos con el satélite visible y cerca de la frecuencia sintonizada.

```python
def ventana_sintonia(orbita, ancho_khz=5.0):
    """orbita = tabla de analyze (t, elev, desfase_khz
    cada 30 s). Devuelve [(t0, t1, elev_max)] con
    elevacion > 0 y |desfase| < ancho."""
    if not orbita:
        return []
    t = np.array([r["t"] for r in orbita], float)
    el = np.array([r["elev"] for r in orbita], float)
    de = np.array([r["desfase_khz"] for r in orbita],
        float)
    tt = np.arange(0, t[-1] + 1, 1.0)
    e = np.interp(tt, t, el)
    d = np.interp(tt, t, de)
    ok = (e > 0) & (np.abs(d) < ancho_khz)
    i = np.flatnonzero(np.diff(np.r_[0, ok.astype(int),
            0]))
    out = []
    for a, b in zip(i[::2], i[1::2]):
        if b - a >= 5:
            out.append((float(tt[a]), float(tt[b - 1]),
                  round(float(e[a:b].max()), 1)))
    return out
```

### episodios

Tramos donde una portadora apaga el ruido FM.

```python
def episodios(x, min_s=8.0, caida_db=3.0, hueco_s=3.0):
    """Tramos de >= min_s segundos donde la potencia de
    4-8 kHz cae > caida_db bajo su mediana
    (portadora FM presente; el ruido FM sube con la
    frecuencia y desaparece cuando una senal fuerte
    captura el discriminador). No aplica a audio de
    SDR ya filtrado a <3 kHz. Para cada uno busca un
    tono fijo (300-1500 Hz) y sus armonicos. [{t0,
    t1, caida_db, tono_hz, tono_db, armonicos}]"""
    # ventanas de 0,5 s
    f, t, Z = stft(x.astype(np.float32), FS,
        nperseg=FS // 2, noverlap=0, padded=False)
    P = np.abs(Z) ** 2 + 1e-18
    b = (f >= 4000) & (f <= 8000)
    hi = 10 * np.log10(P[b].mean(axis=0))
    ref = np.median(hi)
    # audio sin ruido FM en 4-8 kHz (SDR/CW filtrado): el
    # metodo no sirve
    if ref < -85:
        return []
    ok = uniform_filter1d((hi < ref - caida_db).astype(
          float), 3) > 0.5
    i = np.flatnonzero(np.diff(np.r_[0, ok.astype(int),
            0]))
    tr = [[a, b_] for a, b_ in zip(i[::2], i[1::2])]
    fus = []
    for a, b_ in tr:
        if fus and (a - fus[-1][1]) * 0.5 <= hueco_s:
            fus[-1][1] = b_
        else:
            fus.append([a, b_])
    out = []
    for a, b_ in fus:
        if (b_ - a) * 0.5 < min_s:
            continue
        seg = P[:, a:b_]
        caida = float(ref - hi[a:b_].mean())
        espec = seg.mean(axis=1)
        m = (f >= 300) & (f <= 1500)
        fb = f[m]
        loc = np.convolve(espec[m], np.ones(41) / 41,
            "same")
        k = int(np.argmax(espec[m] / loc))
        ratio = float(espec[m][k] / loc[k])
        f0 = float(fb[k])
        tono = f0 if ratio > 6 else None; arm = 0
        if tono:
            for h in (2, 3, 4, 5):
                mm = (f > tono * h - 40) & (f < tono * h
                    + 40)
                if mm.any():
                    cl = (f > tono * h - 300) & (f < tono
                        * h + 300)
                    if espec[mm].max() / np.median(
                        espec[cl]) > 4:
                        arm += 1
        out.append({"t0": round(a * 0.5, 1),
              "t1": round(b_ * 0.5, 1),
              "caida_db": round(caida, 1),
              "tono_hz": round(tono) if tono else None,
              "tono_db": round(10 * np.log10(ratio),
                1) if tono else None, "armonicos": arm})
    return out
```

---

[← Anterior](01-arranque-y-base.md) · [Índice](../README.md) · [Siguiente →](03-decodificadores-digitales.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
