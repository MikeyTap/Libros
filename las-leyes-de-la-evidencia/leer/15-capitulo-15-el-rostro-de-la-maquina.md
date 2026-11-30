[← Anterior](14-capitulo-14-la-puerta-y-la-llave.md) · [Índice](README.md) · [Siguiente →](16-capitulo-16-lo-que-sale-de-la-estacion.md)

# Capítulo 15: El rostro de la máquina

## Escena 1: Tres idiomas para una cara

Vantor activó la pantalla mural. Solo mostraba una cuadrícula vacía.

—¿En qué idioma habla un navegador? —preguntó.

—En tres —dijo NILO.

- **HTML** dice **qué** hay: un título, un botón, una tabla.
- **CSS** dice **cómo se ve**: colores, tamaños, disposición.
- **JavaScript** dice **qué hace** cuando alguien actúa.

—Separar esas tres preguntas es una decisión de arquitectura. Empecemos por la primera.

### El esqueleto

**Código real** · `web/index.html`

```html
<!doctype html>
<!-- RadioPases · Copyright (C) 2026 [autor original]
  (proyecto original)
     SPDX-License-Identifier: GPL-3.0-or-later
     Software libre sin garantía. Conserva la atribución
       de origen: ver NOTICE y LICENSE. -->
<html lang="es">
<head>
<meta charset="utf-8"><meta name="viewport"
  content="width=device-width,initial-scale=1">
<title>RadioPases · Estación de recepción de
  satélites</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
```

Una página es un **árbol** de elementos. Cada uno puede llevar atributos. Dos importan mucho aquí:

- `id` nombra un elemento **único**.
- `class` agrupa elementos que comparten estilo o comportamiento.

**Código real** · `web/index.html`

```html
<nav class="pestanas" id="nav">
  <button data-v="estacion"
    class="act"><b>ШТАБ</b>Estación</button>
  <button data-v="nueva"><b>ПРИЁМ</b>Nueva
    captura</button>
  <button data-v="diario"><b>ЖУРНАЛ</b>Diario</button>
  <button data-v="pases"><b>ПРОГНОЗ</b>Próximos
    pases</button>
  <button data-v="resultado" id="tabRes"
    hidden><b>ИТОГ</b>Resultado</button>
</nav>
```

El atributo `data-v` es un **dato propio** de la aplicación pegado al botón. No cambia el aspecto. El programa lo lee para saber qué vista mostrar. Las pestañas llevan un rótulo en cirílico: es decoración temática; el texto que informa está en español.

**Código real** · `web/index.html`

```html
<!-- NUEVA -->
<section id="v-nueva" class="vista">
  <div class="panel"><h2>1 · Audio del pase</h2>
    <label class="soltar" id="soltar"><input type="file"
      id="archivo" multiple
      accept="audio/*,video/*,.wav,.m4a,.mp3,.mp4,.flac,
      .ogg,.aac,.zip"><span id="soltarTxt">Arrastra aquí
      la grabación (WAV, M4A, MP3, MP4…) o pulsa para
      elegirla. También el ZIP de tu captura SDR (si viene
      en 3 partes, selecciónalas juntas)</span></label>
    <div id="infoHora" class="msg"></div>
  </div>
  <div class="panel"><h2>2 · Satélite y sintonía</h2>
    <div class="rapidos"><span>Atajos:</span><button
      class="chip" data-n="25544" data-f="437.550"
      data-nom="ISS">ISS · SSTV 437,550</button><button
      class="chip" data-n="25544" data-f="145.800"
      data-nom="ISS">ISS · voz 145,800</button></div>
    <div class="buscar"><input id="busca"
      placeholder="Busca por nombre o NORAD (ISS,
      ITUpSAT1, 35935…)"><button class="boton
      peq" id="btnBuscar">Buscar</button></div>
    <div id="resultadosSat" class="chips"></div>
    <div class="rejilla">
      <label>Satélite elegido<input id="n_nombre"
        placeholder="—"></label><label>NORAD<input
        id="n_norad" type="number"></label>
      <label>Frecuencia que sintonizaste (MHz)<input
        id="n_freq" type="number" step="0.001"></label>
      <label>Hora de inicio — solo si el archivo no la
        trae<input id="n_inicio"
        placeholder="2026-01-31 14:05:00"></label>
      <label>La hora que escribes es<select
        id="n_zona"><option value="local">Hora local de mi
        estación</option><option
        value="utc">UTC</option></select></label>
      <label>Frecuencia del tono CW (Hz) — opcional<input
        id="n_cw" type="number"
        placeholder="ej. 977"></label>
      <label class="chk"><input type="checkbox"
        id="n_dig"> Decodificación digital (gr_satellites,
        lenta)</label>
    </div>
    <div id="txSel" class="chips"></div>
  </div>
  <div class="acciones"><button class="boton grande"
    id="analizar">▶ ANALIZAR PASE</button><span
    id="msgNueva" class="msg"></span></div>
  <div class="panel consola" id="panelJob" hidden><div
    class="barra"><div id="barra"></div></div><div
    id="jobMsg" class="jobmsg"></div><pre
    id="consola"></pre></div>
</section>
<!-- DIARIO -->
```

No hay varias páginas. Hay una sola con varias **secciones**, y solo una visible. La caja `soltar` es una etiqueta que envuelve un selector de archivos oculto: pulsar en cualquier parte lo abre.

## Escena 2: El vestido

**Código real** · `web/style.css`

```css
:root{--hierro:#17120e;--hierro2:#241b14;--latón:#c9a24b;
  --latón2:#8a6a2a;--cobre:#b8662f;--rojo:#9b1c1c;
  --rojo2:#c0392b;--crema:#efe2c0;--tinta:#cdbf9e;
  --verde:#7fbf5a;--ambar:#ffb347;--cian:#4fb3c7}
```

`:root` define **variables** de estilo, como `--latón` o `--verde`. Después se usan con `var(...)`. Cambiar el color en un sitio lo cambia en todos. Es la misma idea que las constantes de `config.py`.

### Mostrar solo una vista

La regla clave de la navegación es diminuta: `.vista` tiene `display:none` y `.vista.act` tiene `display:block`. Cambiar de pantalla es **poner o quitar una clase**.

La rejilla de formularios usa `repeat(auto-fit, minmax(220px,1fr))`: «pon tantas columnas de al menos 220 píxeles como quepan». Y una **consulta de medios** deja una sola columna en pantallas estrechas.

—Los adornos no enseñan lógica —dijo NILO.

—Algunos sí. La clase que pinta de verde un resultado es una **afirmación**. Recuérdalo.

## Escena 3: Las herramientas del aprendiz de JavaScript

La interfaz no usa bibliotecas. Todo empieza con cuatro ayudantes.

**Código real** · `web/app.js`

```javascript
const $=s=>document.querySelector(s),$$=s=>[...document.
  querySelectorAll(s)];
const api=async(u,b)=>{const r=await fetch(u,b===undefined
  ?{}:{method:'POST',headers:{'Content-Type'
  :'application/json'},body:JSON.stringify(b)});
  const j=await r.json();if(!r.ok||j.error
  )throw new Error(j.error||'error');return j};
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({
  '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let perfil={},archivoSubido=null,actual=null;
```

### Leer la sintaxis

- `const` crea un nombre que no se reasigna; `let`, uno que sí.
- `s => ...` es una **función flecha**, como una `lambda` de Python.
- `[...algo]` convierte en lista, parecido a `list(algo)`.
- `??` toma lo de la derecha solo si lo de la izquierda es nulo o indefinido.
- Las comillas invertidas permiten **plantillas** con `${valor}` dentro, como las cadenas `f` de Python.

### La promesa

`fetch` envía una petición y devuelve una **promesa**: un resultado que todavía no existe. `await` pausa **esa función** hasta que llegue, sin congelar la página.

`api` concentra las dos formas de llamar al servidor: sin cuerpo es `GET`; con cuerpo es `POST` con JSON. Y convierte cualquier respuesta de error en una **excepción**. Así cada parte del programa maneja los fallos de la misma manera.

### El enemigo en el texto

El nombre de un satélite o el texto de una baliza vienen **de fuera**. Si se insertan tal cual en la página, un `<` podría convertirse en un elemento, y un elemento puede traer código. `esc` reemplaza los cuatro caracteres peligrosos por sus códigos.

**Experimento** · el texto que quiere ser codigo

```python
def esc(s):
    tabla = {"&": "&amp;", "<": "&lt;",
             ">": "&gt;", '"': "&quot;"}
    return "".join(tabla.get(c, c) for c in str(s))


malo = '<img src=x onerror=robar()>'
print(esc(malo))
print(esc('SAT "uno" & dos'))
```

Salida:

```text
&lt;img src=x onerror=robar()&gt;
SAT &quot;uno&quot; &amp; dos
```

Esa función de Python es una **réplica** de la regla de `esc`, no el código de la aplicación. Muestra la idea: el texto hostil queda como texto visible. `esc` no cambia la comilla simple, así que solo basta si los atributos van entre comillas dobles, como en los fragmentos que verás.

—Para que funcione —dijo Vantor— hay que acordarse de llamarla **cada vez**. Es una defensa que depende de la disciplina.

> **Bitácora.** Todo dato que llega de fuera es texto hasta que se demuestre lo contrario. Nunca es código.

## Escena 4: Un solo oído para muchos botones

**Código real** · `web/app.js`

```javascript
function ver(v){$$('.vista').forEach(e=>e.classList.
  toggle('act',e.id==='v-'+v));$$('#nav button').forEach(
  b=>b.classList.toggle('act',b.dataset.v===v));
  if(v==='diario')cargarDiario();if(v==='pases'
    &&!$('#tablaPases tbody').children.length)pases()}
$('#nav').addEventListener('click',e=>{const b=e.target.
  closest('button');if(b)ver(b.dataset.v)});
```

`toggle(clase, condición)` pone la clase si la condición es verdadera y la quita si no. Una sola línea activa una vista y apaga las demás.

El programa no instala un escuchador en cada pestaña. Instala **uno** en el contenedor. El clic **sube** desde el botón hasta él, y `closest('button')` averigua cuál fue. Se llama **delegación de eventos**.

**Código real** · `web/app.js`

```javascript
const CAMPOS=['indicativo','grid','altitud_m',
  'utc_offset_h','nombre','correo','ciudad','cable_m',
  'preamplificador','grabador'];
function pintarPerfil(){CAMPOS.forEach(c=>$('#p_'+c).
  value=perfil[c]??'');$('#hdrInd').textContent=perfil.
  indicativo||'—';$('#hdrGrid').textContent=perfil.grid
  ||'—';
  $('#lampFfmpeg').className=perfil._herramientas?.ffmpeg
    ?'on':'warn';$('#lampGr').className=perfil.
    _herramientas?.gr_satellites?'on':'warn';
  const lista=(id,arr,act,clave)=>{$(id).innerHTML=arr.
    map((x,i)=>`<div class="fila ${i==perfil[act]?'activa'
    :''}"><span>${esc(x.nombre
    )}</span><button data-a="usar" data-k="${clave}" \
data-i\
="${i}">usar</button><button data-a="borrar" data-k="\
${clave}" data-i\
="${i}">✕</button></div>`).join('')};
  lista('#listaRadios',perfil.radios,'radio_activo',
    'radios');lista('#listaAntenas',perfil.antenas,
    'antena_activa','antenas')}
async function cargarPerfil(){perfil=await api(
  '/api/perfil');pintarPerfil()}
```

`CAMPOS` evita escribir diez veces la misma instrucción. La interfaz mantiene una copia del perfil en memoria, la **dibuja** y la envía entera al guardar. La función `pintarPerfil` siempre redibuja desde los datos: la pantalla no guarda su propia verdad.

## Escena 5: Cargar y preguntar

**Código real** · `web/app.js`

```javascript
async function subirVarios(lista){const fs=[...lista];
  const zips=fs.filter(f=>/\.zip$/i.test(f.name));
  if(zips.length<2)return subir(fs[0]);
  for(const f of zips.slice(0,-1)){$('#soltarTxt').
    textContent=`Subiendo ${f.name}…`;try{await enviar(f)
    }catch(e){return falloCarga(f,e)}}
  return subir(zips[zips.length-1])}
async function enviar(f){if(f.size>4*1024**3
  )throw new Error('El archivo pesa más de 4 GB.');
  const r=await fetch('/api/subir?nombre='+
    encodeURIComponent(f.name),{method:'POST',body:f});
    const j=await r.json();if(!r.ok||j.error
    )throw new Error(j.error||'error');return j}
```

Una captura SDR puede venir en varias partes ZIP. Se suben en orden, esperando cada una, y la última dispara la inspección. El bucle `for` con `await` es **secuencial** a propósito.

**Código real** · `web/app.js`

```javascript
async function subir(f){$('#soltarTxt').textContent=
  `Subiendo ${f.name} (${(f.size/1e6).toFixed(1)} MB)…`;
  let j;try{j=await enviar(f)}catch(e){return falloCarga(
    f,e)}
  archivoSubido=null;$('#infoHora').textContent=
    'Revisando el archivo…';
  try{const i=await api('/api/inspeccionar?archivo='+
    encodeURIComponent(j.archivo));archivoSubido=i.
    archivo;
    soltar.classList.add('listo');$('#soltarTxt').
      textContent='✔ '+i.archivo.split('/').pop()+(i.iq
      ?' + IQ':'')+' · listo para analizar';
      $('#n_inicio').value='';$('#n_zona').value='local';
    const tz=h=>'UTC'+(h<0?'−':'+')+Math.abs(h);
    $('#infoHora').textContent=!i.inicio_utc
      ?'No encontré la hora en el archivo: escríbela \
abajo.':i.venia_en_utc?`🕒 La hora venía en UTC: ${i.
      inicio_utc} → hora local de tu estación: ${i.
      inicio_local} (${tz(i.utc_offset_h
      )}). La uso automáticamente; deja la hora en \
blanco.`:`🕒 Inicio local: ${i.inicio_local} (= ${i.
      inicio_utc} UTC) · ${i.
      fuente_hora}. Deja la hora en blanco para usarla.`;
    if(i.norad){$('#n_norad').value=i.norad;
      $('#n_nombre').value=i.satelite||'';if(i.freq_mhz)$(
      '#n_freq').value=i.freq_mhz}
  }catch(e){$('#soltarTxt').textContent=
    '✖ No se pudo usar el archivo';$('#infoHora').
    textContent=e.message}}
```

La interfaz explica **de dónde salió la hora**: si venía en UTC, muestra la conversión; si no la encontró, pide escribirla. Es la tercera ley en acción: la máquina dice cuándo no sabe.

Fíjate en `textContent`. Escribe **texto**, sin interpretarlo como HTML. Es la forma segura por naturaleza.

**Código real** · `web/app.js`

```javascript
async function seguir(tid,alFin){$('#panelJob').hidden=
  false;$('#lampJob').className='warn';
  const t=setInterval(async()=>{try{const j=await api(
    '/api/trabajo/'+tid);$('#barra').style.width=Math.
    round(j.progreso*100)+'%';$('#jobMsg').textContent=j.
    mensaje||'';
    const c=$('#consola');c.textContent=j.log.join('\n');
      c.scrollTop=c.scrollHeight;
    if(j.estado!=='corriendo'){clearInterval(t);
      $('#lampJob').className=j.estado==='listo'?'on':'';
      $('#analizar').disabled=false;if(j.estado==='listo'
      )alFin(j.resultado);else $('#msgNueva').textContent=
      '✖ '+j.error}}catch(e){clearInterval(t)}},900)}
$('#analizar').onclick=async()=>{if(!archivoSubido){
  $('#msgNueva').textContent='Primero elige el audio';
  return}
  const norad=$('#n_norad').value,freq=$('#n_freq').value;
    if(!norad||!freq){$('#msgNueva').textContent=
    'Indica satélite (NORAD) y frecuencia';return}
  $('#msgNueva').textContent='';$('#analizar').disabled=
    true;$('#consola').textContent='';
  try{const j=await api('/api/analizar',{archivo
    :archivoSubido,norad,freq,nombre:$('#n_nombre').value,
    inicio:$('#n_inicio').value,zona:$('#n_zona').value,
    cw_freq:$('#n_cw').value,digital:$('#n_dig').checked}
    );seguir(j.trabajo,r=>mostrar(r))}
  catch(e){$('#msgNueva').textContent='✖ '+e.message;
    $('#analizar').disabled=false}};
```

### Preguntar cada cierto tiempo

`setInterval` ejecuta una función cada 900 milisegundos. Cada vez pide el estado del trabajo y actualiza la barra y el registro. Cuando ya no está «corriendo», detiene el reloj.

Esta técnica se llama **sondeo**. No es la más eficiente, pero es sencilla y usa las mismas peticiones que todo lo demás.

—Lee el `catch` del final del sondeo —dijo Vantor.

—Si una consulta falla, detiene el reloj. Y no hace nada más.

—El botón de analizar se desactivó al empezar. ¿Quién lo reactiva?

NILO recorrió el código.

—Solo la rama en la que el trabajo termina. Con **una** consulta fallida, la pantalla dejaría de actualizarse, sin mensaje, y el botón quedaría apagado hasta recargar la página. Lo deduzco del código; no lo provoqué.

## Escena 6: Dibujar la evidencia

La pantalla de resultado se arma como un texto largo que se va ampliando. Cada bloque aparece solo si hay datos.

**Código real** · `web/app.js`

```javascript
function mostrar(r){actual=r;$('#tabRes').hidden=false;
  ver('resultado');const ok=new RegExp(
  'SSTV RECIBIDA|TRAMA|'+
      'TELEMETRÍA DECODIFICADA|'+
      'CW DECODIFICADA').test(r.veredicto);
  let h=`<div class="panel"><div class="veredicto ${ok
    ?'ok':'no'}">${esc(r.veredicto)}</div>
  <div>${esc(r.
    nombre)} · NORAD ${r.norad} · ${esc(r.inicio_local.
    replace('T',' ').slice(0,19))} local · ${r.freq_mhz.
    toFixed(4)} MHz</div>
  <div class="nixie"><div class="disco"><b>${r.elev_max}°\
</b><sm\
all>elevación máx</small></div><div class="disco"><b>\
${Math.round(r.niveles.duracion_s)}s</b><small>duración</\
small></div>
  <div class="disco"><b>${r.sstv.length}</b><sma\
ll>imágenes SSTV</small></div><div class="disco"><b>${r.
    cortes_memoria.
    length}</b><small>cambios de memoria</small></div>\
</div>
  ${r.visible?'':'<div \
class="aviso">El satélite estaba BAJO EL HORIZONTE en \
esta grabación: no pudo recibirse. Revisa el satélite y \
la hora.</div>'}
  <div class="fila-aud">Audio \
original<audio controls src="${U(r.audio
    )}"></audio></div>
  <div class="fila-aud">Audio \
mejorado (filtrado y normalizado)<audio controls src="${U(
    r.archivos.mejorado_completo)}"></audio></div></div>`;
```

Antes de cualquier hallazgo, un aviso: si el satélite estaba bajo el horizonte, no pudo recibirse. La primera ley va arriba.

Los paneles tienen cuidado con las palabras. La lectura débil se anuncia así:

**Código real** · `web/app.js`

```javascript
function panelDebil(d){
  let h=`<div class="panel"><h2>KOSTKA · lectura de \
señal débil (sin CRC verificado)</h2><div>${d.
  candidatas} ráfaga(s) candidata(s) · ${d.rafagas.
  length} leída(s)</div>`;
  if(d.rafagas.length)h+=
    '<div class="aviso">⚠ Lectura por confirmar: no es \
una trama con CRC correcto y no debe subirse a SatNOGS \
como paquete válido.</div>';
```

Y una tarjeta de baliza distingue las lecturas dudosas, muestra los votos y pide comprobar de oído. El panel de T.MicroSat advierte que ciertos archivos llevan la posición del satélite y que no se deben publicar.

### Una precaución sutil

**Código real** · `web/app.js`

```javascript
async function cargarNotas(r){const t=$('#notas'),
  b=$('#gNotas'),m=$('#msgPub');
  try{const j=await api('/api/notas?id='+
    encodeURIComponent(r.id));if(actual!==r)return;
    t.value=j.texto;t.disabled=b.disabled=false;
    t.placeholder='Qué radio, memorias, qué oíste…'}
  catch(e){t.placeholder=
    'No pude cargar las notas. Para no borrarlas, \
guardar está desactivado.';m.textContent='✖ '+e.message;
    return}
  b.onclick=async()=>{try{const j=await api('/api/notas',{
    id:r.id,texto:t.value});m.textContent=j.copia
    ?'✔ Notas guardadas (la versión anterior quedó en \
notas_historial.md)':'✔ Notas guardadas'}catch(e){
    m.textContent='✖ '+e.message}}}
```

Dos detalles dignos de un ingeniero:

- Si mientras llegaban las notas el usuario abrió **otra** captura, `actual!==r` descarta la respuesta atrasada. Evita una **condición de carrera**.
- Si la carga falla, **Guardar** sigue desactivado. Guardar un cuadro vacío borraría las notas.

Los enlaces externos pasan por otro filtro: solo se vuelven enlace si empiezan por `http`, y se abren sin dar a la otra página acceso a esta.

**Código real** · `web/app.js`

```javascript
const enlace=(u,t)=>/^https?:\/\//i.test(u||'')
  ?`<a href="${esc(u
  )}" target="_blank" rel="noopener noreferrer">${esc(t
  ||u)}</a>`:esc(t||u);
const bajar=p=>`<a href="${U(p)}" download>${esc(p.split(
  '/').pop())}</a>`;
```

## Escena 7: El verde que no se ganó

—Ahora, la afirmación sin palabras —dijo Vantor.

**Código real** · `web/app.js`

```javascript
function insignia(v){const ok=new RegExp(
  'SSTV RECIBIDA|TRAMA|'+
      'TELEMETRÍA DECODIFICADA|'+
      'CW DECODIFICADA').test(v),med=/CW|INDICIOS/.test(v
        );return `<span class="insignia ${ok?'ins-ok':med
        ?'ins-med':'ins-no'}">${esc(v)}</span>`}
```

En el libro, la expresión larga aparece escrita con `new RegExp` y partida en trozos para caber en la pantalla; el patrón es el mismo. La insignia elige un color buscando **palabras** dentro de la frase del veredicto: verde si contiene alguna de la primera lista, ámbar si alguna de la segunda, gris en otro caso.

—¿Por qué buscar palabras? —preguntó NILO.

—No sé por qué se eligió. Comprueba **qué hace**. Toma las expresiones del archivo real y dales las frases del juez.

**Experimento** · de que color sale cada veredicto

```python
import re
from pathlib import Path
import radiopases

js = (Path(radiopases.__file__).parent.parent
      / "web" / "app.js").read_text("utf-8")
cuerpo = js[js.index("function insignia"):][:300]
ok, med = re.findall(r"=/(.+?)/\.test", cuerpo)

frases = [
    "SSTV RECIBIDA (parcial)",
    "KOSTKA: TRAMA AX.25 DECODIFICADA (2)",
    "POSIBLE TRAMA DIGITAL: revisar",
    "MELODÍA DE BALIZA RECIBIDA (6 notas)",
    "CW analizado (lectura tentativa)",
    "SIN RESULTADOS",
]
for f in frases:
    color = ("verde" if re.search(ok, f) else
             "ambar" if re.search(med, f) else "gris")
    print(f"{color:6} {f[:46]}")
```

Salida:

```text
verde  SSTV RECIBIDA (parcial)
verde  KOSTKA: TRAMA AX.25 DECODIFICADA (2)
verde  POSIBLE TRAMA DIGITAL: revisar
gris   MELODÍA DE BALIZA RECIBIDA (6 notas)
ambar  CW analizado (lectura tentativa)
gris   SIN RESULTADOS
```

La expresión es sencilla y la interpretan igual el `re` de Python y JavaScript.

NILO tardó en hablar.

—«**Posible** trama digital: revisar» sale en **verde**, igual que una trama con CRC. Basta con que contenga la palabra «TRAMA».

—Es lo que prometí que verías.

—Y una melodía recibida sale en **gris**, el color de «sin resultados».

—El juez fue prudente con sus palabras y el pintor no las leyó. ¿Cómo lo arreglarías?

—Que el servidor envíe junto a la frase un **nivel**: verificado, tentativo o nada. El color dependería del nivel, no de la ortografía de la frase. Es una propuesta; no está en el programa.

La misma expresión decide el color del veredicto grande en la pantalla de resultado. El proyecto tiene anotado el verde de la trama posible entre los comportamientos conocidos.

## Escena 8: El borrador a la vista

**Código real** · `web/app.js`

```javascript
async function publicar(tipo,n){$('#msgPub').textContent=
  'Generando paquete (tarjeta, video, textos)…';
  try{const j=await api('/api/publicar',{id:actual.id,
    tipo,n,correo_op:$('#correoOp').value});
    $('#msgPub').innerHTML=
      `✔ Paquete listo en <code>datos/${esc(j.carpeta
      )}</code> <button class="boton peq" \
id="abrirP">Abrir carpeta</button>`;$('#abrirP').onclick=(
      )=>api('/api/abrir',{ruta:j.carpeta})}
  catch(e){$('#msgPub').textContent='✖ '+e.message}}
async function reCw(f){if(!f)return;
```

Las acciones largas escriben primero un mensaje de espera. Los errores vuelven como excepciones y se muestran en el mismo lugar.

Al abrir la aplicación, la última línea carga el perfil. Si falla, por ejemplo por falta de clave, inserta un aviso visible arriba de la página en lugar de quedarse en blanco.

## Bitácora del capítulo

- HTML nombra, CSS viste y JavaScript actúa.
- La pantalla se redibuja a partir de los datos.
- Todo texto externo se escapa, o se escribe con `textContent`.
- La delegación de eventos instala un escuchador para muchos botones.
- El sondeo es simple, pero necesita un plan para sus fallos.
- Una respuesta atrasada no debe pisar la pantalla actual.
- El color es una afirmación y debe merecer la misma prueba que el texto.

### Cuaderno de deudas

18. La interfaz pinta de verde «POSIBLE TRAMA DIGITAL» y de gris una melodía recibida. **Comprobada con las expresiones del archivo.**
19. Si falla una consulta del sondeo, la pantalla se detiene sin aviso y el botón queda desactivado. **Deducida del código.**

### Ejercicios del aprendiz

1. ¿Qué ventaja tiene `textContent` frente a `innerHTML`?
2. Cambia el sondeo, sobre el papel, para tolerar dos fallos seguidos.
3. ¿Por qué es frágil decidir un color con palabras de una frase?

Primera: nunca interpreta el texto como elementos. Segunda: contar los fallos en el `catch`, poner el contador a cero tras cada éxito y, al tercero, detener, avisar y reactivar el botón. Tercera: cualquier cambio de redacción cambia el color sin que nadie lo decida.

## Epílogo del capítulo

La pantalla ya mostraba pases, veredictos y botones. En una esquina, uno decía **Redactar correo**.

NILO lo miró largo rato.

—Hasta ahora, si me equivocaba, el error se quedaba aquí.

—Y con ese botón —dijo Vantor— tus errores aprenden a viajar. Antes de abrirlo, decidamos qué puede salir de la estación.

---

[← Anterior](14-capitulo-14-la-puerta-y-la-llave.md) · [Índice](README.md) · [Siguiente →](16-capitulo-16-lo-que-sale-de-la-estacion.md)

Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../LICENCIA.md)
