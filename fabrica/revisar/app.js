// Página de revisión de la fábrica. Teclado: 1/2/3 pestañas, j/k moverse,
// ideas: x basura, s seguir · bocetos y finales: a aprobar, e ajustar, espacio reproducir.
const estado = { pestana: 'ideas', fecha: null, datos: null, foco: 0 };
const $ = (s) => document.querySelector(s);
const ETAPA = { ideas: 'idea', bocetos: 'boceto', finales: 'final' };
const AYUDA = {
  ideas: 'j/k moverse · x basura · s seguir',
  bocetos: 'j/k moverse · a aprobar · e ajustar · espacio reproducir',
  finales: 'j/k moverse · a aprobar · e ajustar · espacio reproducir',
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

function tarjetaIdea(i) {
  const d = i.decision;
  return `<article class="tarjeta ${d ? d.veredicto : ''}" data-id="${i.id}">
    <div class="cabeza"><span class="id">${i.id}</span><span class="etiqueta">${esc(i.fuente)}</span>
      ${i.v2 ? '<span class="etiqueta v2">v2</span>' : ''}${etiqueta(d)}</div>
    <div class="concepto">${esc(i.concepto)}</div>
    <div class="hook">“${esc(i.hook_idea)}”</div>
    <dl><dt>Hook visual</dt><dd>${esc(i.hook_visual)}</dd>
      <dt>Cuerpo</dt><dd>${esc(i.cuerpo)}</dd>
      <dt>BeatGaler</dt><dd>${esc(i.beatgaler)}</dd>
      <dt>CTA</dt><dd>${esc(i.cta)}</dd>
      <dt>Fuente</dt><dd>${esc(i.fuente)}${i.referencias.length ? ' · ' + esc(i.referencias.join(', ')) : ''}${i.estrategias.length ? ' · ' + esc(i.estrategias.join(', ')) : ''}</dd></dl>
    ${d && d.frase ? `<div class="frase">${esc(d.frase)}</div>` : ''}
    <div class="botones"><button class="accion" data-accion="descartar">Basura <kbd>x</kbd></button>
      ${d && d.veredicto === 'descartar' ? '<button class="accion" data-accion="seguir">Seguir <kbd>s</kbd></button>' : ''}</div>
  </article>`;
}

function tarjetaVideo(v) {
  const d = v.decision;
  return `<article class="tarjeta" data-id="${v.id}">
    <div class="cabeza"><span class="id">${v.id}</span>${etiqueta(d)}</div>
    <div class="concepto">${esc(v.concepto)}</div>
    <div class="video"><video src="${v.video}" controls preload="metadata" playsinline></video>
      <div><div class="hook">“${esc(v.hook_idea)}”</div><pre>${esc(v.guion || '(sin guion visual)')}</pre>
        ${d && d.frase ? `<div class="frase">${esc(d.frase)}</div>` : ''}
        <div class="botones"><button class="accion" data-accion="aprobar">Aprobar <kbd>a</kbd></button>
          <button class="accion" data-accion="ajustar">Ajustar <kbd>e</kbd></button></div></div></div>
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

async function decidir(veredicto) {
  const t = tarjetas()[estado.foco];
  if (!t) return;
  const id = t.dataset.id;
  let frase = '';
  if (veredicto === 'descartar' || veredicto === 'ajustar') {
    frase = await pedirFrase(`${veredicto === 'descartar' ? 'Basura' : 'Ajustar'} ${id}: ¿por qué?`);
    if (!frase) return;
  }
  const r = await fetch('/api/decision', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id, etapa: ETAPA[estado.pestana], veredicto, frase }),
  });
  if (!r.ok) { alert((await r.json()).error); return; }
  const decision = await r.json();
  elementos().find((x) => x.id === id).decision = decision;
  const siguiente = estado.foco + 1;
  pintar();
  enfocar(siguiente);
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
  const b = e.target.closest('[data-accion]');
  if (b) decidir(b.dataset.accion);
});
document.addEventListener('keydown', (e) => {
  if ($('#dialogo').open || e.ctrlKey || e.metaKey || e.altKey || /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return;
  const ideas = estado.pestana === 'ideas';
  const t = tarjetas()[estado.foco];
  const acciones = {
    '1': () => cambiar('ideas'), '2': () => cambiar('bocetos'), '3': () => cambiar('finales'),
    j: () => enfocar(estado.foco + 1), k: () => enfocar(estado.foco - 1),
    x: () => ideas && decidir('descartar'), s: () => ideas && decidir('seguir'),
    a: () => !ideas && decidir('aprobar'), e: () => !ideas && decidir('ajustar'),
    ' ': () => { const v = t && t.querySelector('video'); if (v) v.paused ? v.play() : v.pause(); },
  };
  const f = acciones[e.key];
  if (f) { e.preventDefault(); f(); }
});

cargar();
