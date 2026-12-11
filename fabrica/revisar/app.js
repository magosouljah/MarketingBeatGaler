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

// ---------- editor de escenas ----------
// Cada escena tiene un color del arcoíris (rojo = hook … violeta = cierre), el mismo en la lista y en la línea de tiempo.
function color(k, n) {
  return `hsl(${Math.round(n > 1 ? (k * 280) / (n - 1) : 0)} 78% 56%)`;
}

function borrador(v) {   // copia de trabajo: el borrador guardado o las escenas del video
  if (!estado.borradores[v.id]) {
    estado.borradores[v.id] = v.edicion
      ? v.edicion.escenas.map((e) => ({ ...e }))
      : v.escenas.map((e, k) => ({ voz: e.voz, visual: e.visual, de: k, cta: e.cta }));
  }
  return estado.borradores[v.id];
}

function filaEscena(v, e, k) {
  const n = v.escenas.length;
  const hecha = e.de != null && v.escenas[e.de];
  const c = hecha ? color(e.de, n) : '#5b5f67';
  const t = hecha && hecha.ini != null ? seg(hecha.ini) : 'nueva';
  return `<div class="esc ${hecha ? '' : 'nueva'}" data-k="${k}" style="--c:${c}">
      <button class="num" data-ir="${hecha ? hecha.ini : ''}" title="Ir a esta escena">${k + 1}<small>${t}</small></button>
      <textarea data-campo="voz" rows="1" placeholder="(sin voz: solo imagen)">${esc(e.voz)}</textarea>
      <textarea data-campo="visual" rows="1" placeholder="(vacío: la IA decide qué se ve)">${esc(e.visual)}</textarea>
      ${e.cta ? '<span class="fijo" title="El cierre no se borra">cierre</span>' : `<button class="borrar" data-borrar="${k}" title="Borrar escena">✕</button>`}
    </div>${e.cta ? '' : `<button class="mas" data-mas="${k}" title="Añadir escena aquí">+</button>`}`;
}

function listaEscenas(v) {
  const b = borrador(v);
  return `<div class="esc cab"><span></span><span>Voz</span><span>Guion visual</span><span></span></div>
    <button class="mas" data-mas="-1" title="Añadir escena al principio">+</button>
    ${b.map((e, k) => filaEscena(v, e, k)).join('')}`;
}

function lineaTiempo(v) {
  const dur = v.duracion || (v.escenas.length && v.escenas[v.escenas.length - 1].fin) || 0;
  if (!dur) return '';
  const pc = (s) => `${Math.max(0, Math.min(100, (s / dur) * 100))}%`;
  const n = v.escenas.length;
  const bloques = v.escenas.map((e, k) => e.ini == null ? '' : `<div class="bloque" data-k="${k}" style="left:${pc(e.ini)};width:calc(${pc((e.fin ?? dur) - e.ini)} - 2px);background:${color(k, n)}" title="${esc(e.voz)}"><span>${k + 1}</span></div>`).join('');
  const pines = (v.notas || []).filter((x) => x.momento && x.veredicto === 'ajustar' && !x.aplicada).map((x) =>
    `<div class="banda" style="left:${pc(x.momento.desde)};width:${pc(Math.max(0.15, x.momento.hasta - x.momento.desde))}"></div>
     <button class="pin" data-desde="${x.momento.desde}" data-hasta="${x.momento.hasta}" style="left:${pc(x.momento.desde)}" title="${esc(seg(x.momento.desde) + ' · ' + x.frase)}"></button>`).join('');
  const regla = Array.from({ length: Math.floor(dur / 5) + 1 }, (_, k) => `<span style="left:${pc(k * 5)}">${k * 5}s</span>`).join('');
  return `<div class="linea" data-dur="${dur}"><div class="regla">${regla}</div><div class="pistas">${pines}</div>
    <div class="bloques">${bloques}</div><div class="seleccion" hidden></div><div class="cabezal"></div></div>`;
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
  if (!m) return 'Arrastra en la línea de tiempo para elegir un tramo · c comenta (sin tramo: el segundo actual)';
  return `Tramo: ${m.desde != null ? seg(m.desde) : '…'} – ${m.hasta != null ? seg(m.hasta) : '…'}`;
}

function trabajo(v) {
  return (estado.datos.trabajos || {})[`${ETAPA[estado.pestana]}:${v.id}`];
}

function estadoTrabajo(v) {
  const tr = trabajo(v);
  if (tr && tr.estado === 'haciendo') return `<span class="etiqueta v2">${estado.pestana === 'finales' || tr.final ? 'haciendo…' : 'rehaciendo…'} desde ${esc(tr.desde.slice(11, 16))}</span>`;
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
      <div class="escenas">${listaEscenas(v)}</div></div>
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

let guardando = {};
function guardarPronto(id) {
  clearTimeout(guardando[id]);
  guardando[id] = setTimeout(() => guardarEdicion(id), 600);
}

async function guardarEdicion(id, escenas) {
  clearTimeout(guardando[id]);
  delete guardando[id];
  const v = elementos().find((x) => x.id === id);
  const r = await fetch('/api/edicion', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id, etapa: ETAPA[estado.pestana], escenas: escenas === undefined ? estado.borradores[id] : escenas }),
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

function repintarEscenas(t, id) {
  const v = elementos().find((x) => x.id === id);
  t.querySelector('.escenas').innerHTML = listaEscenas(v);
  t.querySelectorAll('.escenas textarea').forEach(crecer);
}

function crecer(ta) {
  ta.style.height = 'auto';
  ta.style.height = ta.scrollHeight + 2 + 'px';
}

async function rehacer(t, etapa) {
  const id = t.dataset.id;
  if (guardando[id] && !(await guardarEdicion(id))) return;
  if (etapa === 'final' && !confirm(`Hacer el final de ${id}: Claude trabaja solo y puede tardar un buen rato. ¿Seguir?`)) return;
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

// línea de tiempo: clic = ir a ese segundo; arrastrar = elegir tramo para comentar
function segundoEn(linea, x) {
  const r = linea.getBoundingClientRect();
  return Math.round(Math.max(0, Math.min(1, (x - r.left) / r.width)) * +linea.dataset.dur * 10) / 10;
}

function pintarSeleccion(linea, a, b) {
  const s = linea.querySelector('.seleccion');
  const dur = +linea.dataset.dur;
  s.hidden = a == null;
  if (a == null) return;
  s.style.left = (Math.min(a, b) / dur) * 100 + '%';
  s.style.width = (Math.abs(b - a) / dur) * 100 + '%';
}

let arrastre = null;
document.addEventListener('mousedown', (e) => {
  if (!(e.target instanceof Element)) return;
  const linea = e.target.closest('.linea');
  if (!linea || e.button !== 0 || e.target.closest('.pin')) return;
  e.preventDefault();
  const t = linea.closest('.tarjeta');
  enfocar(tarjetas().indexOf(t), false);
  arrastre = { linea, t, x: e.clientX, a: segundoEn(linea, e.clientX) };
});
document.addEventListener('mousemove', (e) => {
  if (!arrastre || Math.abs(e.clientX - arrastre.x) < 4) return;
  arrastre.movido = true;
  pintarSeleccion(arrastre.linea, arrastre.a, segundoEn(arrastre.linea, e.clientX));
});
document.addEventListener('mouseup', (e) => {
  if (!arrastre) return;
  const { linea, t, a, movido } = arrastre;
  arrastre = null;
  const b = segundoEn(linea, e.clientX);
  const v = t.querySelector('video');
  if (!movido) { v.currentTime = a; return; }
  estado.marca = { id: t.dataset.id, desde: Math.min(a, b), hasta: Math.max(a, b) };
  v.currentTime = estado.marca.desde;
  t.querySelector('.marca').textContent = marcaTexto(t.dataset.id) + ' · c para comentarlo';
});

function seguirCabezal() {   // cabezal y escena activa del video que suena
  const v = document.querySelector('.tarjeta.foco video');
  if (v) {
    const t = v.closest('.tarjeta');
    const linea = t.querySelector('.linea');
    if (linea) t.querySelector('.cabezal').style.left = (v.currentTime / +linea.dataset.dur) * 100 + '%';
    const datos = elementos().find((x) => x.id === t.dataset.id);
    if (datos) {
      const k = datos.escenas.findIndex((e) => e.ini != null && v.currentTime >= e.ini && v.currentTime < (e.fin ?? Infinity));
      if (t.dataset.activa !== String(k)) {
        t.dataset.activa = k;
        t.querySelectorAll('.bloque').forEach((b) => b.classList.toggle('activa', +b.dataset.k === k));
        const b = borrador(datos);
        t.querySelectorAll('.esc[data-k]').forEach((f) => f.classList.toggle('activa', b[+f.dataset.k] && b[+f.dataset.k].de === k));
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
  document.querySelectorAll('.escenas textarea').forEach(crecer);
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
    if (!confirm('¿Tirar los cambios sin rehacer y volver al guion del video?')) return;
    delete estado.borradores[id];
    guardarEdicion(id, null).then((ok) => { if (ok) { delete estado.borradores[id]; repintarEscenas(t, id); } });
    return;
  }
  const borrar = e.target.closest('[data-borrar]');
  const mas = e.target.closest('[data-mas]');
  if (borrar || mas) {
    const b = estado.borradores[id];
    if (borrar) b.splice(+borrar.dataset.borrar, 1);
    else b.splice(+mas.dataset.mas + 1, 0, { voz: '', visual: '', de: null });
    repintarEscenas(t, id);
    if (mas) t.querySelector(`.esc[data-k="${+mas.dataset.mas + 1}"] textarea`).focus();
    if (borrar) guardarEdicion(id);
    return;
  }
  if (e.target.closest('.escenas')) return;
  const b = e.target.closest('[data-accion]');
  if (b) decidir(b.dataset.accion, b.dataset.motivo || '');
});
$('#lista').addEventListener('input', (e) => {
  const ta = e.target.closest('textarea[data-campo]');
  if (!ta) return;
  const t = ta.closest('.tarjeta');
  const k = +ta.closest('.esc').dataset.k;
  estado.borradores[t.dataset.id][k][ta.dataset.campo] = ta.value;
  crecer(ta);
  guardarPronto(t.dataset.id);
});
$('#lista').addEventListener('focusout', (e) => {   // voz y guion visual vacíos = escena borrada
  const fila = e.target.closest('.esc[data-k]');
  if (!fila || fila.contains(e.relatedTarget)) return;
  const t = fila.closest('.tarjeta');
  const b = estado.borradores[t.dataset.id];
  const k = +fila.dataset.k;
  if (b && b[k] && !b[k].cta && !b[k].voz.trim() && !b[k].visual.trim()) {
    b.splice(k, 1);
    repintarEscenas(t, t.dataset.id);
    guardarEdicion(t.dataset.id);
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
