// Página de revisión de la fábrica. Teclado: i/b/f pestañas, j/k moverse,
// ideas: 1–4 basura rápida, x otra razón, e ajustar (frase para el guion), s recuperar · bocetos y finales: a aprobar, e ajustar,
// arrastrar en la línea de tiempo (o [ y ]) elige un tramo, c lo comenta, r rehace el video, espacio reproducir.
// Las escenas se editan ahí mismo (voz y guion visual); se guardan solas y «Rehacer» las aplica.
const estado = { pestana: ['ideas', 'bocetos', 'finales'].includes(location.hash.slice(1)) ? location.hash.slice(1) : 'ideas', fecha: null, datos: null, foco: 0, marca: null, borradores: {} };
const $ = (s) => document.querySelector(s);
const MOTIVOS = ['No se entiende', 'Aburrida', 'No vende BeatGaler', 'Repetida'];
const ETAPA = { ideas: 'idea', bocetos: 'boceto', finales: 'final' };
const AYUDA = {
  ideas: 'Lo que no marques sigue · 1–4 basura rápida · x otra razón · e ajustar · j/k moverse',
  bocetos: 'j/k moverse · a aprobar · e ajustar · arrastra en la línea de tiempo y c comenta · r rehacer · espacio reproducir',
  finales: 'j/k moverse · a aprobar · e ajustar · arrastra en la línea de tiempo y c comenta · r rehacer · espacio reproducir',
};

function esc(t) {
  return String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
}

async function cargar(fecha) {
  const r = await fetch('/api/datos' + (fecha ? '?fecha=' + encodeURIComponent(fecha) : ''));
  estado.datos = await r.json();
  estado.fecha = estado.datos.fecha;
  estado.borradores = {};
  $('#fecha').innerHTML = estado.datos.fechas.map((f) => `<option ${f === estado.fecha ? 'selected' : ''}>${esc(f)}</option>`).join('');
  pintar();
}

function elementos() {
  return estado.datos ? estado.datos[estado.pestana] : [];
}

function etiqueta(d) {
  return d ? `<span class="etiqueta ${d.veredicto}">${d.veredicto}</span>` : '';
}

function miles(v) {
  return v >= 1000 ? Math.round(v / 1000) + 'k' : String(v ?? '?');
}

function origen(i) {
  if (!i.origen || !i.origen.length) return '<div class="origen">Idea propia (de lo que le duele al productor)</div>';
  return i.origen.map((o) => `<div class="origen">Sale de <a href="${esc(o.url)}" target="_blank" rel="noopener">@${esc(o.creador)} · ${miles(o.vistas)} vistas</a>${o.hook ? ` — “${esc(o.hook.slice(0, 110))}”` : ''}</div>`).join('');
}

function tarjetaIdea(i) {
  const d = i.decision;
  return `<article class="tarjeta ${d ? d.veredicto : ''}" data-id="${i.id}">
    <div class="cabeza"><span class="id">${i.id.slice(-3)}</span>${i.v2 ? '<span class="etiqueta v2">v2</span>' : ''}${i.prueba ? `<span class="etiqueta v2" title="${esc(i.prueba.como || '')}">${esc(i.prueba.pregunta)} ${esc(i.prueba.par)}-${esc(i.prueba.version)}</span>` : ''}${etiqueta(d)}</div>
    <div class="concepto">${esc(i.concepto)}</div>
    ${i.deseo ? `<div class="ve">Toca: ${esc(i.deseo)}</div>` : ''}
    <div class="hook">“${esc(i.hook_idea)}”</div>
    <div class="ve">Se ve: ${esc(i.hook_visual)}</div>
    ${origen(i)}
    ${(i.loops || []).length ? `<ol class="loops">${i.loops.map((l) => `<li>${esc(l.abre)} → ${esc(l.cierra)}</li>`).join('')}</ol>` : ''}
    ${i.valor ? `<div class="ve">Se lleva: ${esc(i.valor)}</div>` : ''}
    <details><summary>Más</summary><dl>
      ${i.guion_hablado ? `<dt>Guion</dt><dd><pre>${esc(i.guion_hablado)}</pre></dd>` : ''}
      ${i.prueba ? `<dt>Prueba A/B</dt><dd>${esc(i.prueba.variable)}: ${esc(i.prueba.como || i.prueba.version)}</dd>` : ''}
      <dt>Por qué se queda</dt><dd>${esc(i.cuerpo)}</dd>
      <dt>BeatGaler</dt><dd>${esc(i.beatgaler)}</dd>
      <dt>Final</dt><dd>${esc(i.cta)}</dd></dl></details>
    ${d && d.frase ? `<div class="frase">${esc(d.frase)}</div>` : ''}
    <div class="botones">${d && d.veredicto === 'descartar'
      ? '<button class="accion" data-accion="seguir">Recuperar <kbd>s</kbd></button>'
      : MOTIVOS.map((m, k) => `<button class="accion basura" data-accion="descartar" data-motivo="${esc(m)}">${esc(m)} <kbd>${k + 1}</kbd></button>`).join('')
        + '<button class="accion basura" data-accion="descartar">Otra razón <kbd>x</kbd></button>'
        + '<button class="accion" data-accion="ajustar">Ajustar <kbd>e</kbd></button>'}</div>
  </article>`;
}

function seg(t) {
  return `${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, '0')}`;
}

// ---------- editor: escenas y voz por separado ----------
// La voz es una lista de frases; cada escena empieza en una palabra de la voz (frase, palabra) y dura hasta la siguiente.
// Colores del arcoíris (rojo = hook … violeta = cierre), los mismos en los bloques y en la línea de tiempo.
const VELOCIDADES = [0, 10, 20, 30, 40];
const palabrasDe = (t) => String(t || '').trim().split(/\s+/).filter(Boolean);
const clave = (f, w) => f * 10000 + w;

function color(k, n) {
  return `hsl(${Math.round(n > 1 ? (k * 280) / (n - 1) : 0)} 78% 56%)`;
}

function borrador(v) {   // copia de trabajo: el borrador guardado o el video tal como está
  if (!estado.borradores[v.id]) {
    const ed = v.edicion;
    const ultima = v.frases.length - 1;
    estado.borradores[v.id] = ed ? {
      frases: ed.frases.map((f) => ({ ...f })), escenas: ed.escenas.map((e) => ({ ...e })), velocidad: ed.velocidad ?? null,
    } : {
      frases: v.frases.map((f, k) => ({ texto: f.texto, de: k, ...(v.escenas.some((e) => e.cta) && k === ultima ? { cta: true } : {}) })),
      escenas: v.escenas.map((e, k) => ({ visual: e.visual, frase: e.frase, palabra: e.palabra, de: k, ...(e.cta ? { cta: true } : {}) })),
      velocidad: null,
    };
  }
  return estado.borradores[v.id];
}

function ordenar(b) {   // como el servidor: por palabra de arranque, sin repetidas, la primera desde el inicio
  const unicas = new Map();
  for (const e of b.escenas) {
    if (!(e.frase >= 0 && e.frase < b.frases.length)) continue;
    const n = palabrasDe(b.frases[e.frase].texto).length;
    e.palabra = Math.max(0, Math.min(e.palabra || 0, Math.max(n - 1, 0)));
    unicas.set(clave(e.frase, e.palabra), e);
  }
  b.escenas = [...unicas.entries()].sort((x, y) => x[0] - y[0]).map((x) => x[1]);
  if (b.escenas.length) Object.assign(b.escenas[0], { frase: 0, palabra: 0 });
}

function oye(b) {   // palabras que suenan durante cada escena
  const todas = b.frases.flatMap((f, fi) => palabrasDe(f.texto).map((p, wi) => ({ f: fi, w: wi, p })));
  return b.escenas.map((e, k) => {
    const sig = b.escenas[k + 1];
    const desde = clave(e.frase, e.palabra), hasta = sig ? clave(sig.frase, sig.palabra) : Infinity;
    return todas.filter((x) => clave(x.f, x.w) >= desde && clave(x.f, x.w) < hasta);
  });
}

function trozo(v, f) {   // [inicio, fin) de las palabras originales que conserva la frase del borrador, o null si se reescribió
  if (f.de == null || !v.frases[f.de]) return null;
  const orig = palabrasDe(v.frases[f.de].texto), hoy = palabrasDe(f.texto);
  for (let s = 0; s + hoy.length <= orig.length; s++) {
    if (hoy.every((p, k) => p === orig[s + k])) return [s, s + hoy.length];
  }
  return null;
}

function colorEscena(v, e) {
  return e.de != null && v.escenas[e.de] ? color(e.de, v.escenas.length) : '#5b5f67';
}

function filaEscena(v, e, k, sonido) {
  const hecha = e.de != null && v.escenas[e.de];
  const palabras = sonido.map((x) => `<span class="pal" data-f="${x.f}" data-w="${x.w}">${esc(x.p)}</span>`).join(' ');
  return `<div class="esc ${hecha ? '' : 'nueva'}" data-k="${k}" style="--c:${colorEscena(v, e)}">
      <button class="num" data-ir="${hecha && hecha.ini != null ? hecha.ini : ''}" title="Ir a esta escena">${k + 1}<small>${hecha && hecha.ini != null ? seg(hecha.ini) : 'nueva'}</small></button>
      <div class="cuerpo"><textarea data-campo="visual" rows="1" placeholder="(vacío: la IA decide qué se ve)">${esc(e.visual)}</textarea>
        <div class="oye" title="Clic en una palabra: nueva escena desde ahí">${palabras || '<i>sin voz</i>'}</div></div>
      ${e.cta ? '<span class="fijo" title="El cierre no se borra">cierre</span>' : `<button class="borrar" data-borrar-escena="${k}" title="Borrar escena (su tiempo pasa a la anterior)">✕</button>`}
    </div>`;
}

function filaFrase(v, b, f, k) {
  const hecha = f.de != null && v.frases[f.de];
  const cubren = b.escenas.filter((e, j) => {
    const sig = b.escenas[j + 1];
    return clave(e.frase, e.palabra) < clave(k + 1, 0) && (!sig || clave(sig.frase, sig.palabra) > clave(k, 0));
  });
  return `<div class="fra" data-k="${k}">
      <button class="num" data-ir="${hecha && hecha.ini != null ? hecha.ini : ''}" title="Ir a esta frase">${k + 1}<small>${hecha && hecha.ini != null ? seg(hecha.ini) : 'nueva'}</small></button>
      <span class="chips">${cubren.map((e) => `<i style="background:${colorEscena(v, e)}"></i>`).join('')}</span>
      <textarea data-campo="texto" rows="1" placeholder="(vacía = se borra)">${esc(f.texto)}</textarea>
      ${f.cta ? '<span class="fijo" title="El cierre no se borra">cierre</span>' : `<button class="borrar" data-borrar-frase="${k}" title="Borrar frase">✕</button>`}
    </div>${f.cta ? '' : `<button class="mas" data-mas-frase="${k}" title="Añadir frase aquí">+</button>`}`;
}

function bloques(v) {
  const b = borrador(v);
  ordenar(b);
  const sonido = oye(b);
  const vel = b.velocidad ?? 10;
  return `<section class="bloque-e"><h3>Escenas <small>clic en una palabra = nueva escena desde ahí</small></h3>
      ${b.escenas.map((e, k) => filaEscena(v, e, k, sonido[k])).join('')}</section>
    <section class="bloque-v"><h3>Voz <label>velocidad <select data-velocidad>${VELOCIDADES.map((x) => `<option value="${x}" ${x === vel ? 'selected' : ''}>${(1 + x / 100).toFixed(1)}x</option>`).join('')}</select></label></h3>
      <button class="mas" data-mas-frase="-1" title="Añadir frase al principio">+</button>
      ${b.frases.map((f, k) => filaFrase(v, b, f, k)).join('')}</section>`;
}

function lineaTiempo(v) {
  const dur = v.duracion || (v.frases.length && v.frases[v.frases.length - 1].fin) || 0;
  if (!dur) return '';
  const pc = (s) => `${Math.max(0, Math.min(100, (s / dur) * 100))}%`;
  const n = v.escenas.length;
  const b = borrador(v);
  const carrilE = v.escenas.map((e, k) => e.ini == null ? '' : `<div class="bloque" data-k="${k}" style="left:${pc(e.ini)};width:calc(${pc((e.fin ?? dur) - e.ini)} - 2px);background:${color(k, n)}" title="${esc(e.visual)}">${k ? `<i class="borde" data-borde="${k}" title="Arrastra: mover el corte"></i>` : ''}<span>${k + 1}</span></div>`).join('');
  const carrilV = v.frases.map((f, k) => {
    if (f.ini == null) return '';
    const d = b.frases.find((x) => x.de === k);
    const fin = f.fin ?? dur;
    let tapas = '', clase = '';
    if (!d) tapas = `<b class="tapa" style="left:0;width:100%"></b>`;
    else if (d.texto !== f.texto) {
      const r = trozo(v, d);
      if (r && f.palabras && f.palabras.length === palabrasDe(f.texto).length) {
        const a = r[0] ? f.palabras[r[0]].ini : f.ini, z = r[1] < f.palabras.length ? f.palabras[r[1] - 1].fin : fin;
        const rel = (t) => `${((t - f.ini) / (fin - f.ini)) * 100}%`;
        tapas = `<b class="tapa" style="left:0;width:${rel(a)}"></b><b class="tapa" style="left:${rel(z)};right:0"></b>`;
      } else clase = 'reescrita';
    }
    const asas = f.palabras && f.palabras.length ? `<i class="asa izq" data-asa="izq" data-k="${k}"></i><i class="asa der" data-asa="der" data-k="${k}"></i>` : '';
    return `<div class="frase-b ${clase}" data-k="${k}" style="left:${pc(f.ini)};width:calc(${pc(fin - f.ini)} - 2px)" title="${esc(f.texto)}">${tapas}${asas}<span>${esc(f.texto)}</span></div>`;
  }).join('');
  const pines = (v.notas || []).filter((x) => x.momento && x.veredicto === 'ajustar' && !x.aplicada).map((x) =>
    `<div class="banda" style="left:${pc(x.momento.desde)};width:${pc(Math.max(0.15, x.momento.hasta - x.momento.desde))}"></div>
     <button class="pin" data-desde="${x.momento.desde}" data-hasta="${x.momento.hasta}" style="left:${pc(x.momento.desde)}" title="${esc(seg(x.momento.desde) + ' · ' + x.frase)}"></button>`).join('');
  const regla = Array.from({ length: Math.floor(dur / 5) + 1 }, (_, k) => `<span style="left:${pc(k * 5)}">${k * 5}s</span>`).join('');
  return `<div class="linea" data-dur="${dur}"><div class="regla">${regla}</div><div class="pistas">${pines}</div>
    <div class="carril-e">${carrilE}</div><div class="carril-v">${carrilV}</div>
    <div class="seleccion" hidden></div><div class="guia" hidden></div><div class="cabezal"></div></div>`;
}

function notas(v) {
  const todas = (v.notas || []).filter((x) => x.veredicto === 'ajustar');
  const li = (x) => x.momento && !x.aplicada
    ? `<li><button class="tramo" data-desde="${x.momento.desde}" data-hasta="${x.momento.hasta}">${seg(x.momento.desde)}–${seg(x.momento.hasta)}</button> ${esc(x.frase)}</li>`
    : `<li><span class="tramo">${x.momento ? seg(x.momento.desde) : 'general'}</span> ${esc(x.frase)}</li>`;
  const nuevas = todas.filter((x) => !x.aplicada);
  const viejas = todas.filter((x) => x.aplicada);
  return (nuevas.length ? `<ul class="notas">${nuevas.map(li).join('')}</ul>` : '')
    + (viejas.length ? `<details class="aplicadas"><summary>${viejas.length} comentarios ya aplicados en esta versión</summary><ul class="notas">${viejas.map(li).join('')}</ul></details>` : '');
}

function marcaTexto(id) {
  const m = estado.marca && estado.marca.id === id ? estado.marca : null;
  if (!m) return 'Línea de tiempo: clic = ir · arrastrar = elegir tramo (c lo comenta) · bordes de una frase = recortarla · borde de una escena = mover el corte';
  return `Tramo: ${m.desde != null ? seg(m.desde) : '…'} – ${m.hasta != null ? seg(m.hasta) : '…'}`;
}

function trabajo(v) {
  return (estado.datos.trabajos || {})[`${ETAPA[estado.pestana]}:${v.id}`];
}

function estadoTrabajo(v) {
  const tr = trabajo(v);
  if (tr && tr.estado === 'haciendo') return `<span class="etiqueta v2">${estado.pestana === 'finales' ? 'haciendo…' : 'rehaciendo…'} desde ${esc(tr.desde.slice(11, 16))}</span>`;
  if (tr && tr.estado === 'error') return `<span class="etiqueta ajustar" title="${esc(tr.error)}">falló: ${esc(tr.error.slice(0, 80))}</span>`;
  return '';
}

function tarjetaVideo(v) {
  const d = v.decision;
  const boceto = estado.pestana === 'bocetos';
  const fin = (estado.datos.trabajos || {})['final:' + v.id];
  return `<article class="tarjeta" data-id="${v.id}">
    <div class="cabeza"><span class="id">${v.id}</span>${etiqueta(d)}<span class="etiqueta v2 editado" ${v.edicion ? '' : 'hidden'}>cambios sin rehacer</span>${estadoTrabajo(v)}
      ${boceto && fin && fin.estado !== 'hecho' ? `<span class="etiqueta ${fin.estado === 'error' ? 'ajustar' : 'v2'}" title="${esc(fin.error || '')}">final: ${fin.estado === 'error' ? 'falló' : 'haciendo…'}</span>` : ''}</div>
    <div class="concepto">${esc(v.concepto)}</div>
    <div class="editor"><video src="${v.video}" controls preload="metadata" playsinline></video>
      <div class="bloques">${bloques(v)}</div></div>
    ${lineaTiempo(v)}
    ${notas(v)}
    <div class="marca" data-marca="${v.id}">${marcaTexto(v.id)}</div>
    <div class="botones"><button class="accion" data-accion="aprobar">Aprobar <kbd>a</kbd></button>
      <button class="accion" data-accion="ajustar">Ajustar general <kbd>e</kbd></button>
      <button class="accion" data-comentar="1">Comentar tramo <kbd>c</kbd></button>
      <button class="accion fuerte" data-rehacer="${ETAPA[estado.pestana]}">${boceto ? 'Rehacer boceto' : 'Rehacer final'} <kbd>r</kbd></button>
      <button class="accion" data-descartar-cambios="1" ${v.edicion ? '' : 'hidden'}>Deshacer cambios</button>
      ${boceto && d && d.veredicto === 'aprobar' ? '<button class="accion fuerte" data-rehacer="final">Hacer final</button>' : ''}</div>
  </article>`;
}

// ---------- cambios del borrador ----------
function datosDe(id) {
  return elementos().find((x) => x.id === id);
}

function repintar(t) {   // bloques y línea de tiempo de una tarjeta, tras un cambio
  const v = datosDe(t.dataset.id);
  t.querySelector('.bloques').innerHTML = bloques(v);
  const linea = t.querySelector('.linea');
  if (linea) linea.outerHTML = lineaTiempo(v);
  t.querySelectorAll('.bloques textarea').forEach(crecer);
  t.dataset.activa = '';
}

function cambio(t, f) {   // aplica f al borrador, ordena, repinta y guarda
  const b = borrador(datosDe(t.dataset.id));
  f(b);
  ordenar(b);
  repintar(t);
  guardarPronto(t.dataset.id);
}

function quitarFrase(b, k) {   // sus escenas pasan al principio de la frase siguiente
  b.frases.splice(k, 1);
  for (const e of b.escenas) {
    if (e.frase === k) e.palabra = 0;
    else if (e.frase > k) e.frase -= 1;
  }
}

function meterFrase(b, k) {   // frase nueva detrás de k
  b.frases.splice(k + 1, 0, { texto: '', de: null });
  for (const e of b.escenas) if (e.frase > k) e.frase += 1;
}

function recortarFrase(v, b, k, lado, t) {   // asa de la frase k del video: quita palabras del principio o del final
  const f = v.frases[k];
  const i = b.frases.findIndex((x) => x.de === k);
  if (i < 0) return;
  const r = trozo(v, b.frases[i]);
  if (!r || !f.palabras || f.palabras.length !== palabrasDe(f.texto).length) { alert('Esta frase ya se reescribió: recórtala editando el texto.'); return; }
  const orig = palabrasDe(f.texto);
  const corte = f.palabras.filter((p) => (p.ini + p.fin) / 2 < t).length;
  let [s, e] = r;
  if (lado === 'izq') s = Math.min(Math.max(0, corte), e - 1);
  else e = Math.max(Math.min(orig.length, corte), s + 1);
  const mueve = s - r[0];
  b.frases[i].texto = orig.slice(s, e).join(' ');
  for (const x of b.escenas) if (x.frase === i) x.palabra = Math.max(0, Math.min(x.palabra - mueve, e - s - 1));
}

function moverCorte(v, b, k, t) {   // borde de la escena k del video: empieza en la palabra más cercana a t
  const esc_ = b.escenas.find((x) => x.de === k);
  if (!esc_) return;
  let mejor = null;
  v.frases.forEach((f, fi) => (f.palabras || []).forEach((p, wi) => {
    if (!mejor || Math.abs(p.ini - t) < Math.abs(mejor.t - t)) mejor = { fi, wi, t: p.ini };
  }));
  if (!mejor) return;
  const i = b.frases.findIndex((x) => x.de === mejor.fi);
  const r = i >= 0 ? trozo(v, b.frases[i]) : null;
  if (!r || mejor.wi < r[0] || mejor.wi >= r[1]) { alert('Esa palabra ya no está en la voz editada.'); return; }
  esc_.frase = i;
  esc_.palabra = mejor.wi - r[0];
}

let guardando = {};
function guardarPronto(id) {
  clearTimeout(guardando[id]);
  guardando[id] = setTimeout(() => guardarEdicion(id), 600);
}

async function guardarEdicion(id, borradorNuevo) {
  clearTimeout(guardando[id]);
  delete guardando[id];
  const v = datosDe(id);
  const r = await fetch('/api/edicion', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id, etapa: ETAPA[estado.pestana], borrador: borradorNuevo === undefined ? estado.borradores[id] : borradorNuevo }),
  });
  if (!r.ok) { alert((await r.json()).error); return false; }
  v.edicion = (await r.json()).edicion;
  const t = document.querySelector(`.tarjeta[data-id="${id}"]`);
  if (t) {
    t.querySelector('.editado').hidden = !v.edicion;
    t.querySelector('[data-descartar-cambios]').hidden = !v.edicion;
  }
  return true;
}

function crecer(ta) {
  ta.style.height = 'auto';
  ta.style.height = ta.scrollHeight + 2 + 'px';
}

async function rehacer(t, etapa) {
  const id = t.dataset.id;
  if (guardando[id] && !(await guardarEdicion(id))) return;
  if (etapa === 'final' && !confirm(`Hacer el final de ${id} con Fable 5.2: Claude trabaja solo y puede tardar un buen rato. ¿Seguir?`)) return;
  const r = await fetch('/api/rehacer', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id, etapa }) });
  if (!r.ok) { alert((await r.json()).error); return; }
  estado.datos.trabajos = { ...(estado.datos.trabajos || {}), [`${etapa}:${id}`]: await r.json() };
  const foco = estado.foco;
  pintar();
  enfocar(foco, false);
  vigilar();
}

let vigilando = null;
function vigilar() {   // mientras algo se rehace, consulta cada 4 s; al terminar recarga
  clearTimeout(vigilando);
  const activos = Object.values(estado.datos.trabajos || {}).some((x) => x.estado === 'haciendo');
  if (!activos) return;
  vigilando = setTimeout(async () => {
    const antes = JSON.stringify(estado.datos.trabajos);
    const r = await fetch('/api/datos?fecha=' + encodeURIComponent(estado.fecha));
    const nuevos = await r.json();
    if (JSON.stringify(nuevos.trabajos) !== antes) {
      for (const v of [...nuevos.bocetos, ...nuevos.finales]) if (!v.edicion) delete estado.borradores[v.id];
      const foco = estado.foco;
      estado.datos = nuevos;
      pintar();
      enfocar(foco, false);
    }
    vigilar();
  }, 4000);
}

// ---------- línea de tiempo: ir, elegir tramo, recortar frases, mover cortes ----------
function segundoEn(linea, x) {
  const r = linea.getBoundingClientRect();
  return Math.round(Math.max(0, Math.min(1, (x - r.left) / r.width)) * +linea.dataset.dur * 100) / 100;
}

function pintarSeleccion(linea, a, b) {
  const s = linea.querySelector('.seleccion');
  const dur = +linea.dataset.dur;
  s.hidden = a == null;
  if (a == null) return;
  s.style.left = (Math.min(a, b) / dur) * 100 + '%';
  s.style.width = (Math.abs(b - a) / dur) * 100 + '%';
}

function pintarGuia(linea, t) {
  const g = linea.querySelector('.guia');
  g.hidden = t == null;
  if (t != null) g.style.left = (t / +linea.dataset.dur) * 100 + '%';
}

let arrastre = null;
document.addEventListener('mousedown', (e) => {
  if (!(e.target instanceof Element)) return;
  const linea = e.target.closest('.linea');
  if (!linea || e.button !== 0 || e.target.closest('.pin')) return;
  e.preventDefault();
  const t = linea.closest('.tarjeta');
  enfocar(tarjetas().indexOf(t), false);
  const asa = e.target.closest('[data-asa]');
  const borde = e.target.closest('[data-borde]');
  arrastre = { linea, t, x: e.clientX, a: segundoEn(linea, e.clientX),
    asa: asa ? { lado: asa.dataset.asa, k: +asa.dataset.k } : null, borde: borde ? +borde.dataset.borde : null };
});
document.addEventListener('mousemove', (e) => {
  if (!arrastre || Math.abs(e.clientX - arrastre.x) < 4) return;
  arrastre.movido = true;
  const s = segundoEn(arrastre.linea, e.clientX);
  if (arrastre.asa || arrastre.borde != null) pintarGuia(arrastre.linea, s);
  else pintarSeleccion(arrastre.linea, arrastre.a, s);
});
document.addEventListener('mouseup', (e) => {
  if (!arrastre) return;
  const { linea, t, a, movido, asa, borde } = arrastre;
  arrastre = null;
  const b = segundoEn(linea, e.clientX);
  const video = t.querySelector('video');
  pintarGuia(linea, null);
  if (!movido) { video.currentTime = a; return; }
  const v = datosDe(t.dataset.id);
  if (asa) return cambio(t, (bo) => recortarFrase(v, bo, asa.k, asa.lado, b));
  if (borde != null) return cambio(t, (bo) => moverCorte(v, bo, borde, b));
  estado.marca = { id: t.dataset.id, desde: Math.min(a, b), hasta: Math.max(a, b) };
  video.currentTime = estado.marca.desde;
  t.querySelector('.marca').textContent = marcaTexto(t.dataset.id) + ' · c para comentarlo';
});

function seguirCabezal() {   // cabezal, escena y frase activas del video que suena
  const video = document.querySelector('.tarjeta.foco video');
  if (video) {
    const t = video.closest('.tarjeta');
    const linea = t.querySelector('.linea');
    if (linea) t.querySelector('.cabezal').style.left = (video.currentTime / +linea.dataset.dur) * 100 + '%';
    const v = datosDe(t.dataset.id);
    if (v) {
      const ahora = video.currentTime;
      const ke = v.escenas.findIndex((x) => x.ini != null && ahora >= x.ini && ahora < (x.fin ?? Infinity));
      const kf = v.frases.findIndex((x, j) => x.ini != null && ahora >= x.ini && ahora < (v.frases[j + 1] ? v.frases[j + 1].ini : Infinity));
      const marca = ke + ':' + kf;
      if (t.dataset.activa !== marca) {
        t.dataset.activa = marca;
        const b = borrador(v);
        t.querySelectorAll('.bloque').forEach((x) => x.classList.toggle('activa', +x.dataset.k === ke));
        t.querySelectorAll('.frase-b').forEach((x) => x.classList.toggle('activa', +x.dataset.k === kf));
        t.querySelectorAll('.esc[data-k]').forEach((x) => x.classList.toggle('activa', b.escenas[+x.dataset.k] && b.escenas[+x.dataset.k].de === ke));
        t.querySelectorAll('.fra[data-k]').forEach((x) => x.classList.toggle('activa', b.frases[+x.dataset.k] && b.frases[+x.dataset.k].de === kf));
      }
    }
  }
  requestAnimationFrame(seguirCabezal);
}

function pintar() {
  const d = estado.datos;
  for (const p of ['ideas', 'bocetos', 'finales']) $('#n-' + p).textContent = d[p].length;
  document.querySelectorAll('.pestana').forEach((b) => b.classList.toggle('activa', b.dataset.pestana === estado.pestana));
  $('#ayuda').textContent = AYUDA[estado.pestana];
  $('#cerrar').hidden = !(estado.pestana === 'ideas' && d.ideas.length && !d.cerrado);
  const lista = elementos();
  $('#lista').innerHTML = lista.length
    ? lista.map(estado.pestana === 'ideas' ? tarjetaIdea : tarjetaVideo).join('')
    : `<div class="vacio">Nada en ${esc(estado.pestana)} para ${esc(estado.fecha)}.</div>`;
  document.querySelectorAll('.bloques textarea').forEach(crecer);
  enfocar(Math.min(estado.foco, lista.length - 1), false);
  vigilar();
}

function tarjetas() {
  return [...document.querySelectorAll('.tarjeta')];
}

function enfocar(n, desplazar = true) {
  const ts = tarjetas();
  if (!ts.length) return;
  estado.foco = Math.max(0, Math.min(n, ts.length - 1));
  ts.forEach((t, k) => t.classList.toggle('foco', k === estado.foco));
  const t = ts[estado.foco];
  if (desplazar) t.scrollIntoView({ block: 'start', behavior: 'smooth' });
  document.querySelectorAll('video').forEach((v) => { if (!t.contains(v)) v.pause(); });
}

function pedirFrase(titulo) {
  return new Promise((ok) => {
    const dlg = $('#dialogo');
    $('#dialogo-titulo').textContent = titulo;
    $('#frase').value = '';
    dlg.onclose = () => ok(dlg.returnValue === 'ok' ? $('#frase').value.trim() : null);
    dlg.returnValue = '';
    dlg.showModal();
    $('#frase').focus();
  });
}

async function decidir(veredicto, motivo = '', momento = null) {
  const t = tarjetas()[estado.foco];
  if (!t) return;
  const id = t.dataset.id;
  let frase = motivo;
  if (!frase && (veredicto === 'descartar' || veredicto === 'ajustar')) {
    const donde = momento ? ` en ${seg(momento.desde)}–${seg(momento.hasta)}` : '';
    frase = await pedirFrase(`${veredicto === 'descartar' ? 'Basura' : 'Ajustar'} ${id}${donde}: ¿qué cambiarías?`);
    if (!frase) return;
  }
  const r = await fetch('/api/decision', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id, etapa: ETAPA[estado.pestana], veredicto, frase, momento }),
  });
  if (!r.ok) { alert((await r.json()).error); return; }
  const decision = await r.json();
  const el = elementos().find((x) => x.id === id);
  el.decision = decision;
  if (decision.frase && el.notas) el.notas.push(decision);
  if (momento) {   // un comentario de tramo deja la tarjeta enfocada para seguir comentando
    estado.marca = null;
    const foco = estado.foco;
    pintar();
    enfocar(foco, false);
    return;
  }
  const siguiente = estado.foco + 1;
  pintar();
  enfocar(siguiente);
}

function videoActual() {
  const t = tarjetas()[estado.foco];
  return t ? [t, t.querySelector('video')] : [null, null];
}

function marcar(lado) {
  const [t, v] = videoActual();
  if (!v) return;
  const id = t.dataset.id;
  if (!estado.marca || estado.marca.id !== id) estado.marca = { id, desde: null, hasta: null };
  estado.marca[lado] = Math.round(v.currentTime * 10) / 10;
  const m = estado.marca;
  if (m.desde != null && m.hasta != null && m.hasta < m.desde) [m.desde, m.hasta] = [m.hasta, m.desde];
  t.querySelector('.marca').textContent = marcaTexto(id);
  const linea = t.querySelector('.linea');
  if (linea && m.desde != null) pintarSeleccion(linea, m.desde, m.hasta ?? m.desde);
}

function comentar() {
  const [t, v] = videoActual();
  if (!v) return;
  v.pause();
  const ahora = Math.round(v.currentTime * 10) / 10;
  const m = estado.marca && estado.marca.id === t.dataset.id ? estado.marca : {};
  const desde = m.desde ?? (m.hasta != null ? m.hasta : Math.max(0, ahora - 1));
  const hasta = m.hasta ?? Math.max(desde, ahora);
  decidir('ajustar', '', { desde, hasta: Math.max(desde, hasta) });
}

function reproducirTramo(t, desde, hasta) {
  const v = t.querySelector('video');
  if (!v) return;
  v.currentTime = desde;
  v.play();
  const parar = () => { if (v.currentTime >= hasta) { v.pause(); v.removeEventListener('timeupdate', parar); } };
  v.addEventListener('timeupdate', parar);
}

async function cerrarLote() {
  const sin = estado.datos.ideas.filter((i) => !i.decision).length;
  if (!confirm(`Cerrar el lote ${estado.fecha}: ${sin} ideas sin marcar siguen.`)) return;
  const r = await fetch('/api/cerrar', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ fecha: estado.fecha }) });
  if (!r.ok) { alert((await r.json()).error); return; }
  await cargar(estado.fecha);
}

function cambiar(p) {
  estado.pestana = p;
  history.replaceState(null, '', '#' + p);
  estado.foco = 0;
  pintar();
  window.scrollTo(0, 0);
}

document.querySelectorAll('.pestana').forEach((b) => b.addEventListener('click', () => cambiar(b.dataset.pestana)));
$('#fecha').addEventListener('change', (e) => { estado.foco = 0; cargar(e.target.value); });
$('#cerrar').addEventListener('click', cerrarLote);
$('#lista').addEventListener('click', (e) => {
  const t = e.target.closest('.tarjeta');
  if (!t) return;
  enfocar(tarjetas().indexOf(t), false);
  const tramo = e.target.closest('.tramo[data-desde], .pin');
  if (tramo) return reproducirTramo(t, +tramo.dataset.desde, +tramo.dataset.hasta);
  if (e.target.closest('[data-comentar]')) return comentar();
  const ir = e.target.closest('[data-ir]');
  if (ir && ir.dataset.ir !== '') { const v = t.querySelector('video'); v.currentTime = +ir.dataset.ir; return; }
  const re = e.target.closest('[data-rehacer]');
  if (re) return rehacer(t, re.dataset.rehacer);
  const id = t.dataset.id;
  if (e.target.closest('[data-descartar-cambios]')) {
    if (!confirm('¿Tirar los cambios sin rehacer y volver al video tal como está?')) return;
    guardarEdicion(id, null).then((ok) => { if (ok) { delete estado.borradores[id]; repintar(t); } });
    return;
  }
  const pal = e.target.closest('.pal[data-f]');
  if (pal) {   // nueva escena desde esa palabra
    const f = +pal.dataset.f, w = +pal.dataset.w;
    const b = borrador(datosDe(id));
    if (b.escenas.some((x) => x.frase === f && x.palabra === w)) return;
    cambio(t, (bo) => bo.escenas.push({ visual: '', frase: f, palabra: w, de: null }));
    const k = borrador(datosDe(id)).escenas.findIndex((x) => x.frase === f && x.palabra === w);
    t.querySelector(`.esc[data-k="${k}"] textarea`)?.focus();
    return;
  }
  const borraE = e.target.closest('[data-borrar-escena]');
  if (borraE) return cambio(t, (bo) => bo.escenas.splice(+borraE.dataset.borrarEscena, 1));
  const borraF = e.target.closest('[data-borrar-frase]');
  if (borraF) return cambio(t, (bo) => quitarFrase(bo, +borraF.dataset.borrarFrase));
  const mas = e.target.closest('[data-mas-frase]');
  if (mas) {
    const k = +mas.dataset.masFrase;
    cambio(t, (bo) => meterFrase(bo, k));
    t.querySelector(`.fra[data-k="${k + 1}"] textarea`)?.focus();
    return;
  }
  if (e.target.closest('.bloques')) return;
  const b = e.target.closest('[data-accion]');
  if (b) decidir(b.dataset.accion, b.dataset.motivo || '');
});
$('#lista').addEventListener('input', (e) => {
  const ta = e.target.closest('textarea[data-campo]');
  if (!ta) return;
  const t = ta.closest('.tarjeta');
  const b = borrador(datosDe(t.dataset.id));
  const fila = ta.closest('[data-k]');
  (ta.dataset.campo === 'visual' ? b.escenas : b.frases)[+fila.dataset.k][ta.dataset.campo] = ta.value;
  if (ta.dataset.campo === 'texto') t.dataset.sucio = '1';   // la voz cambió: al salir se repintan las escenas
  crecer(ta);
  guardarPronto(t.dataset.id);
});
$('#lista').addEventListener('change', (e) => {
  const sel = e.target.closest('select[data-velocidad]');
  if (!sel) return;
  const t = sel.closest('.tarjeta');
  borrador(datosDe(t.dataset.id)).velocidad = +sel.value;
  guardarPronto(t.dataset.id);
});
$('#lista').addEventListener('focusout', (e) => {   // al salir de una frase: vacía = borrada; y se repintan las escenas que la oyen
  const fila = e.target.closest('.fra[data-k], .esc[data-k]');
  if (!fila || fila.contains(e.relatedTarget)) return;
  const t = fila.closest('.tarjeta');
  if (fila.classList.contains('esc') || !t.dataset.sucio) return;
  delete t.dataset.sucio;
  const k = +fila.dataset.k;
  let quitada = false;
  const sig = e.relatedTarget && t.contains(e.relatedTarget) && e.relatedTarget.closest('[data-k]');
  cambio(t, (b) => { if (b.frases[k] && !b.frases[k].cta && !b.frases[k].texto.trim()) { quitarFrase(b, k); quitada = true; } });
  if (sig && e.relatedTarget.matches('textarea')) {   // devolver el foco a donde iba (repintar lo quitó)
    const ks = +sig.dataset.k - (quitada && sig.classList.contains('fra') && +sig.dataset.k > k ? 1 : 0);
    t.querySelector(`.${sig.classList.contains('fra') ? 'fra' : 'esc'}[data-k="${ks}"] textarea`)?.focus();
  }
});
document.addEventListener('keydown', (e) => {
  if ($('#dialogo').open || e.ctrlKey || e.metaKey || e.altKey || /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return;
  const ideas = estado.pestana === 'ideas';
  const t = tarjetas()[estado.foco];
  const acciones = {
    i: () => cambiar('ideas'), b: () => cambiar('bocetos'), f: () => cambiar('finales'),
    j: () => enfocar(estado.foco + 1), k: () => enfocar(estado.foco - 1),
    x: () => ideas && decidir('descartar'), s: () => ideas && decidir('seguir'),
    ...Object.fromEntries(MOTIVOS.map((m, k) => [String(k + 1), () => ideas && decidir('descartar', m)])),
    a: () => !ideas && decidir('aprobar'), e: () => decidir('ajustar'),
    '[': () => !ideas && marcar('desde'), ']': () => !ideas && marcar('hasta'), c: () => !ideas && comentar(),
    r: () => !ideas && t && rehacer(t, ETAPA[estado.pestana]),
    ' ': () => { const v = t && t.querySelector('video'); if (v) v.paused ? v.play() : v.pause(); },
  };
  const f = acciones[e.key];
  if (f) { e.preventDefault(); f(); }
});

cargar();
requestAnimationFrame(seguirCabezal);
