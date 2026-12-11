// Página de revisión de la fábrica. Teclado: i/b/f pestañas, j/k moverse,
// ideas: 1–4 basura rápida, x otra razón, e ajustar (frase para el guion), s recuperar · bocetos y finales: a aprobar, e ajustar,
// [ inicio, ] fin, c comentar ese tramo (o el segundo actual), espacio reproducir.
const estado = { pestana: 'ideas', fecha: null, datos: null, foco: 0, marca: null };
const $ = (s) => document.querySelector(s);
const MOTIVOS = ['No se entiende', 'Aburrida', 'No vende BeatGaler', 'Repetida'];
const ETAPA = { ideas: 'idea', bocetos: 'boceto', finales: 'final' };
const AYUDA = {
  ideas: 'Lo que no marques sigue · 1–4 basura rápida · x otra razón · e ajustar · j/k moverse',
  bocetos: 'j/k moverse · a aprobar · e ajustar · [ inicio · ] fin · c comentar ese momento · espacio reproducir',
  finales: 'j/k moverse · a aprobar · e ajustar · [ inicio · ] fin · c comentar ese momento · espacio reproducir',
};

function esc(t) {
  return String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
}

async function cargar(fecha) {
  const r = await fetch('/api/datos' + (fecha ? '?fecha=' + encodeURIComponent(fecha) : ''));
  estado.datos = await r.json();
  estado.fecha = estado.datos.fecha;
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

function notas(v) {
  const n = (v.notas || []).filter((x) => x.veredicto === 'ajustar');
  if (!n.length) return '';
  return `<ul class="notas">${n.map((x) => x.momento
    ? `<li><button class="tramo" data-desde="${x.momento.desde}" data-hasta="${x.momento.hasta}">${seg(x.momento.desde)}–${seg(x.momento.hasta)}</button> ${esc(x.frase)}</li>`
    : `<li><span class="tramo">general</span> ${esc(x.frase)}</li>`).join('')}</ul>`;
}

function marcaTexto(id) {
  const m = estado.marca && estado.marca.id === id ? estado.marca : null;
  if (!m) return 'Sin tramo: c comenta el segundo actual';
  return `Tramo: ${m.desde != null ? seg(m.desde) : '…'} – ${m.hasta != null ? seg(m.hasta) : '…'}`;
}

function tarjetaVideo(v) {
  const d = v.decision;
  return `<article class="tarjeta" data-id="${v.id}">
    <div class="cabeza"><span class="id">${v.id}</span>${etiqueta(d)}</div>
    <div class="concepto">${esc(v.concepto)}</div>
    <div class="video"><video src="${v.video}" controls preload="metadata" playsinline></video>
      <div><div class="hook">“${esc(v.hook_idea)}”</div><pre>${esc(v.guion || '(sin guion visual)')}</pre>
        ${notas(v)}
        <div class="marca" data-marca="${v.id}">${marcaTexto(v.id)}</div>
        <div class="botones"><button class="accion" data-accion="aprobar">Aprobar <kbd>a</kbd></button>
          <button class="accion" data-accion="ajustar">Ajustar general <kbd>e</kbd></button>
          <button class="accion" data-tramo="desde">Inicio <kbd>[</kbd></button>
          <button class="accion" data-tramo="hasta">Fin <kbd>]</kbd></button>
          <button class="accion" data-comentar="1">Comentar aquí <kbd>c</kbd></button></div></div></div>
  </article>`;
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
  enfocar(Math.min(estado.foco, lista.length - 1), false);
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
  const tramo = e.target.closest('.tramo[data-desde]');
  if (tramo) return reproducirTramo(t, +tramo.dataset.desde, +tramo.dataset.hasta);
  const lado = e.target.closest('[data-tramo]');
  if (lado) return marcar(lado.dataset.tramo);
  if (e.target.closest('[data-comentar]')) return comentar();
  const b = e.target.closest('[data-accion]');
  if (b) decidir(b.dataset.accion, b.dataset.motivo || '');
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
    ' ': () => { const v = t && t.querySelector('video'); if (v) v.paused ? v.play() : v.pause(); },
  };
  const f = acciones[e.key];
  if (f) { e.preventDefault(); f(); }
});

cargar();
