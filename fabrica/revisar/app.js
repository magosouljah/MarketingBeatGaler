// Página de revisión de la fábrica. Teclado: i/b/f pestañas, j/k moverse,
// ideas: 1–4 basura rápida, x otra razón, e ajustar (frase para el guion), s recuperar · bocetos y finales: a aprobar, e ajustar,
// arrastrar en la línea de tiempo (o [ y ]) elige un tramo, c lo comenta, r rehace el video, espacio reproducir.
// Las escenas se editan ahí mismo (voz y guion visual); se guardan solas y «Rehacer» las aplica.
const PESTANAS = ['ideas', 'bocetos', 'finales', 'biblioteca'];
const estado = { pestana: PESTANAS.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'ideas', fecha: null, datos: null, foco: 0, marca: null, borradores: {}, modos: {}, hasta: null };
const $ = (s) => document.querySelector(s);
const MOTIVOS = ['No se entiende', 'Aburrida', 'No vende BeatGaler', 'Repetida'];
const ETAPA = { ideas: 'idea', bocetos: 'boceto', finales: 'final' };
const AYUDA = {
  ideas: 'Lo que no marques sigue · 1–4 basura rápida · x otra razón · e ajustar · j/k moverse',
  bocetos: 'j/k moverse · a aprobar · e ajustar · arrastra en la línea de tiempo y c comenta · r rehacer · espacio reproducir',
  biblioteca: 'Animaciones guardadas para reutilizar · assets (suelta archivos para subirlos) · referencias',
  finales: 'Aquí llegan los bocetos aprobados · r hace (o rehace) el final · a aprobar · e ajustar · j/k moverse · espacio reproducir',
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
  return (estado.datos && estado.datos[estado.pestana]) || [];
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
const INICIO = 0.10, PAUSA = 0.2, COLA = 0.5;   // los mismos que boceto.py
const palabrasDe = (t) => String(t || '').trim().split(/\s+/).filter(Boolean);
const r3 = (x) => Math.round(x * 1000) / 1000;

function color(k, n) {
  return `hsl(${Math.round(n > 1 ? (k * 280) / (n - 1) : 0)} 78% 56%)`;
}

function pausaOriginal(v, k) {   // silencio antes de la frase k del video (null si el video no trae tiempos)
  const f = v.frases[k];
  if (!v.con_tiempos || !f) return null;
  return r3(k ? f.ini - v.frases[k - 1].fin : f.ini);
}

function duracionOriginal(v, k) {   // lo que dura el audio de la frase k del video
  const f = v.frases[k];
  if (!f || f.ini == null) return null;
  if (v.con_tiempos) return f.fin - f.ini;
  return Math.max(0.3, (f.fin ?? v.duracion) - f.ini - (k === v.frases.length - 1 ? COLA : PAUSA));
}

function borrador(v) {   // copia de trabajo: el borrador guardado o el video tal como está
  if (!estado.borradores[v.id]) {
    const ed = v.edicion;
    const ultima = v.frases.length - 1;
    estado.borradores[v.id] = ed ? {
      frases: ed.frases.map((f) => ({ ...f })), escenas: ed.escenas.map((e) => ({ ...e })), velocidad: ed.velocidad ?? null,
    } : {
      frases: v.frases.map((f, k) => ({ texto: f.texto, de: k, pausa: pausaOriginal(v, k), ...(v.escenas.some((e) => e.cta) && k === ultima ? { cta: true } : {}) })),
      escenas: v.escenas.map((e, k) => ({ visual: e.visual, frase: e.frase, palabra: e.palabra, desfase: e.desfase || 0, de: k, ...(e.cta ? { cta: true } : {}) })),
      velocidad: null,
    };
  }
  return estado.borradores[v.id];
}

function medirVoz(v, b) {   // cuándo suena cada frase del borrador y cada palabra: los audios no se cortan, se mueven
  const v0 = v.velocidad, v1 = b.velocidad ?? v0;
  const factor = v0 != null && v1 != null ? (1 + v0 / 100) / (1 + v1 / 100) : 1;
  let pal = 0, segs = 0;
  v.frases.forEach((f, k) => {
    const n = palabrasDe(f.texto).length, d = duracionOriginal(v, k);
    if (n && d) { pal += n; segs += d; }
  });
  const porPalabra = pal ? segs / pal : 0.3;
  let fin = 0;
  return b.frases.map((f, k) => {
    const o = f.de != null ? v.frases[f.de] : null;
    const n = palabrasDe(f.texto).length;
    const a = audioDe(v, f, v1);   // voz ya generada: tiempos exactos
    const igual = !!o && o.texto === f.texto && duracionOriginal(v, f.de) != null;
    const dur = a ? a.segundos : igual ? duracionOriginal(v, f.de) * factor : Math.max(0.4, n * porPalabra * factor);   // si no, estimado
    const exactas = a && a.palabras.length === n ? a.palabras : null;
    const rel = exactas ? exactas.map((p) => p.ini) : igual && o.palabras && o.palabras.length === n ? o.palabras.map((p) => (p.ini - o.ini) * factor)
      : Array.from({ length: n }, (_, i) => (i * dur) / Math.max(n, 1));
    const relFin = exactas ? exactas.map((p) => p.fin) : rel.map((x, i) => (i + 1 < n ? rel[i + 1] : dur));
    const pausa = f.pausa ?? pausaOriginal(v, f.de) ?? (k ? PAUSA : INICIO);
    const ini = fin + pausa;
    fin = ini + dur;
    return { ini, fin, pausa, palabras: rel.map((x) => ini + x), fines: relFin.map((x) => ini + x) };
  });
}

function instante(voz, e) {   // segundo en que empieza una escena: su palabra más el desfase
  const f = voz[e.frase];
  return f ? (f.palabras[e.palabra] ?? f.ini) + (e.desfase || 0) : 0;
}

function medir(v, b) {   // tiempos del borrador (escenas ya ordenadas)
  const voz = medirVoz(v, b);
  const dur = (voz.length ? voz[voz.length - 1].fin : 0) + COLA;
  const escenas = b.escenas.map((e, k) => ({ ini: k ? Math.min(Math.max(instante(voz, e), 0), dur - 0.2) : 0 }));
  escenas.forEach((e, k) => { e.fin = escenas[k + 1] ? escenas[k + 1].ini : dur; });
  return { voz, escenas, dur };
}

function ordenar(v, b) {   // como boceto.py: escenas por el segundo en que empiezan, sin dos casi juntas, la primera desde 0
  b.escenas = b.escenas.filter((e) => e.frase >= 0 && e.frase < b.frases.length);
  for (const e of b.escenas) {
    const n = palabrasDe(b.frases[e.frase].texto).length;
    e.palabra = Math.max(0, Math.min(e.palabra || 0, Math.max(n - 1, 0)));
  }
  const voz = medirVoz(v, b);
  const orden = b.escenas.map((e, i) => ({ e, i, t: instante(voz, e) })).sort((x, y) => x.t - y.t || x.i - y.i);
  const quedan = [];
  for (const x of orden) {
    const prev = quedan[quedan.length - 1];
    if (prev && x.t < prev.t + 0.1) { if (prev.e.de == null && x.e.de != null) quedan[quedan.length - 1] = x; }   // casi juntas: queda la que ya existía
    else quedan.push(x);
  }
  b.escenas = quedan.map((x) => x.e);
  if (b.escenas.length) Object.assign(b.escenas[0], { frase: 0, palabra: 0, desfase: 0 });
}

function oye(b, m) {   // palabras que suenan durante cada escena
  const todas = b.frases.flatMap((f, fi) => palabrasDe(f.texto).map((p, wi) => ({ f: fi, w: wi, p, t: m.voz[fi].palabras[wi] })));
  return m.escenas.map((e, k) => todas.filter((x) => (k === 0 || x.t >= e.ini - 1e-6) && (k === m.escenas.length - 1 || x.t < e.fin - 1e-6)));
}

function colorEscena(b, e) {   // arcoíris por posición en el borrador: se recalcula al añadir, partir o borrar escenas
  return color(b.escenas.indexOf(e), b.escenas.length);
}

function filaEscena(v, e, k, sonido, m) {
  const hecha = e.de != null && v.escenas[e.de];
  const ini = m.escenas[k].ini;
  const palabras = sonido.map((x) => `<span class="pal" data-f="${x.f}" data-w="${x.w}">${esc(x.p)}</span>`).join(' ');
  return `<div class="esc ${hecha ? '' : 'nueva'}" data-k="${k}" style="--c:${colorEscena(borrador(v), e)}">
      <button class="num" data-ir="${ini}" title="Ir a esta escena">${k + 1}<small>${seg(ini)} · ${(m.escenas[k].fin - ini).toFixed(1)}s</small></button>
      <div class="cuerpo"><textarea data-campo="visual" rows="1" placeholder="(vacío: la IA decide qué se ve)">${esc(e.visual)}</textarea>
        <div class="oye" title="Clic en una palabra: nueva escena desde ahí">${palabras || '<i>sin voz</i>'}</div></div>
      ${e.cta ? '<span class="fijo" title="El cierre no se borra">cierre</span>' : `<span class="acciones-esc"><button class="partir" data-partir="${k}" title="Partir en dos: en el cabezal si está dentro de la escena; si no, a la mitad">✂</button><button class="borrar" data-borrar-escena="${k}" title="Borrar escena (su tiempo pasa a la anterior)">✕</button></span>`}
    </div>`;
}

function filaFrase(v, b, f, k, m) {
  const x = m.voz[k];
  const cubren = b.escenas.filter((e, j) => m.escenas[j].ini < x.fin && m.escenas[j].fin > x.ini);
  return `<div class="fra" data-k="${k}">
      <button class="num" data-ir="${x.ini}" title="Ir a esta frase">${k + 1}<small>${seg(x.ini)}</small></button>
      <span class="chips">${cubren.map((e) => `<i style="background:${colorEscena(b, e)}"></i>`).join('')}</span>
      <textarea data-campo="texto" rows="1" placeholder="(vacía = se borra)">${esc(f.texto)}</textarea>
      ${f.cta ? '<span class="fijo" title="El cierre no se borra">cierre</span>' : `<button class="borrar" data-borrar-frase="${k}" title="Borrar frase">✕</button>`}
    </div>${f.cta ? '' : `<button class="mas" data-mas-frase="${k}" title="Añadir frase aquí">+</button>`}`;
}

function bloques(v) {
  const b = borrador(v);
  ordenar(v, b);
  const m = medir(v, b);
  const sonido = oye(b, m);
  const vel = b.velocidad ?? v.velocidad ?? 10;
  return `<section class="bloque-e"><h3>Escenas <small>clic en una palabra = nueva escena desde ahí</small></h3>
      ${b.escenas.map((e, k) => filaEscena(v, e, k, sonido[k], m)).join('')}</section>
    <section class="bloque-v"><h3>Voz <label>velocidad <select data-velocidad>${VELOCIDADES.map((x) => `<option value="${x}" ${x === vel ? 'selected' : ''}>${(1 + x / 100).toFixed(1)}x</option>`).join('')}</select></label></h3>
      <button class="mas" data-mas-frase="-1" title="Añadir frase al principio">+</button>
      ${b.frases.map((f, k) => filaFrase(v, b, f, k, m)).join('')}</section>`;
}

function lineaTiempo(v, b = borrador(v), escala = null) {   // dibuja el borrador: lo que se recorta o se mueve se ve ya
  const m = medir(v, b);
  const dur = escala || Math.max(m.dur, v.duracion || 0);
  if (!dur) return '';
  const pc = (s) => `${Math.max(0, Math.min(100, (s / dur) * 100))}%`;
  const carrilE = b.escenas.map((e, k) => {
    const x = m.escenas[k];
    return `<div class="bloque ${e.de != null && v.escenas[e.de] ? '' : 'nueva'}" data-k="${k}" data-de="${e.de ?? ''}" style="left:${pc(x.ini)};width:calc(${pc(x.fin - x.ini)} - 2px);background:${colorEscena(b, e)}" title="${esc(e.visual)}">${k ? `<i class="borde" data-corte="${k}" title="Arrastra: recortar o alargar la escena anterior (lo de después se corre; el audio no se corta) · con Alt: solo mover el corte"></i>` : ''}<span>${k + 1}</span></div>`;
  }).join('');
  const carrilV = b.frases.map((f, k) => {
    const x = m.voz[k];
    const o = f.de != null ? v.frases[f.de] : null;
    const clase = !o ? 'nueva' : o.texto !== f.texto ? 'reescrita' : '';
    return `<div class="frase-b ${clase}" data-frase="${k}" data-de="${f.de ?? ''}" style="left:${pc(x.ini)};width:calc(${pc(x.fin - x.ini)} - 2px)" title="${esc(f.texto)} · arrastra para moverla (lo de después se corre con ella)"><span>${esc(f.texto)}</span></div>`;
  }).join('');
  const pines = (v.notas || []).filter((x) => x.momento && x.veredicto === 'ajustar' && !x.aplicada).map((x) =>
    `<div class="banda" style="left:${pc(x.momento.desde)};width:${pc(Math.max(0.15, x.momento.hasta - x.momento.desde))}"></div>
     <button class="pin" data-desde="${x.momento.desde}" data-hasta="${x.momento.hasta}" style="left:${pc(x.momento.desde)}" title="${esc(seg(x.momento.desde) + ' · ' + x.frase)}"></button>`).join('');
  const regla = Array.from({ length: Math.floor(dur / 5) + 1 }, (_, k) => `<span style="left:${pc(k * 5)}">${k * 5}s</span>`).join('');
  const total = v.duracion && Math.abs(m.dur - v.duracion) > 0.05 ? `<span class="total">${seg(v.duracion)} → ${seg(m.dur)}</span>` : '';
  return `<div class="linea" data-dur="${dur}"><div class="regla">${regla}${total}</div><div class="pistas">${pines}</div>
    <div class="carril-e">${carrilE}</div><div class="carril-v">${carrilV}</div>
    <div class="fin-b" style="left:${pc(m.dur)}" title="Aquí acaba el video editado"></div>
    <div class="seleccion" hidden></div><div class="cabezal"></div></div>`;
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
  if (!m) return 'Línea de tiempo: clic = ir · arrastrar = elegir tramo (c lo comenta) · arrastrar una frase = moverla · arrastrar el borde de una escena = recortarla (Alt: solo mover el corte)';
  return `Tramo: ${m.desde != null ? seg(m.desde) : '…'} – ${m.hasta != null ? seg(m.hasta) : '…'}`;
}

function trabajo(v) {
  return (estado.datos.trabajos || {})[`${v.pendiente ? 'final' : ETAPA[estado.pestana]}:${v.id}`];
}

function hace(iso) {   // «3 min», «1 h 05 min» desde un instante ISO local
  const m = Math.max(0, Math.round((Date.now() - new Date(iso)) / 60000));
  return m < 60 ? `${m} min` : `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, '0')} min`;
}

function reloj(iso) {   // hora y tiempo transcurrido; se actualiza solo (data-desde)
  return `${esc(iso.slice(11, 16))} (hace <span data-desde="${esc(iso)}">${hace(iso)}</span>)`;
}

function estadoVideo(v) {   // en qué punto está y qué toca hacer: [clase, texto]
  const tr = trabajo(v);
  const final = v.pendiente || estado.pestana === 'finales';
  if (tr && tr.estado === 'haciendo') {
    const p = tr.progreso;
    const paso = p && p.pasos ? ` · ${p.pasos} pasos · último: ${esc(p.ultimo || '')} (hace <span data-desde="${esc(p.cambiado)}">${hace(p.cambiado)}</span>)` : '';
    return ['trabajando', `${final ? 'Haciendo el final con Fable' : 'Rehaciendo el boceto'} desde ${reloj(tr.empezo || tr.desde)}${paso}. Puedes seguir con otros.`];
  }
  if (tr && tr.estado === 'error') return ['fallo', `Falló a las ${esc(tr.desde.slice(11, 16))}: ${esc(tr.error.slice(-160))} — pulsa ${v.pendiente ? 'Hacer final' : 'Rehacer'} para intentarlo otra vez.`];
  if (v.pendiente) return ['espera', 'Boceto aprobado, falta el final. Pulsa «Hacer final» (Fable trabaja solo, unos 30 min) o devuélvelo a Bocetos.'];
  if (v.edicion) return ['espera', `Tienes cambios sin rehacer: pulsa «${final ? 'Rehacer final' : 'Rehacer boceto'}» para convertirlos en video${final ? '' : ' (mientras, míralos En vivo)'}.`];
  if ((v.notas || []).some((x) => !x.aplicada && x.veredicto === 'ajustar')) return ['espera', 'Tienes comentarios sin aplicar: pulsa «Rehacer» para que se apliquen.'];
  const d = v.decision;
  if (d && d.veredicto === 'aprobar') return ['bien', final ? 'Final aprobado: listo para publicar.' : 'Aprobado.'];
  const listo = tr && tr.estado === 'hecho' ? `Rehecho a las ${esc(tr.desde.slice(11, 16))}. ` : '';
  return ['revisar', `${listo}Por revisar: ${final ? 'apruébalo o edítalo y rehazlo' : 'apruébalo (pasa a Finales) o edítalo y rehazlo'}.`];
}

function lineaEstado(v) {
  const [clase, texto] = estadoVideo(v);
  return `<div class="estado ${clase}" data-estado="${v.id}">${texto}</div>`;
}

function tarjetaPendiente(v) {   // boceto aprobado que aún no tiene final
  const haciendo = (trabajo(v) || {}).estado === 'haciendo';
  return `<article class="tarjeta pendiente" data-id="${v.id}">
    <div class="cabeza"><span class="id">${v.id}</span><span class="etiqueta aprobar">boceto aprobado</span></div>
    <div class="concepto">${esc(v.concepto)}</div>
    ${lineaEstado(v)}
    <div class="editor"><div class="pantalla"><video src="${v.video}" controls preload="metadata" playsinline></video></div>
      <pre class="guion-boceto">${esc(v.guion)}</pre></div>
    <div class="botones"><button class="accion fuerte" data-rehacer="final" ${haciendo ? 'disabled' : ''}>Hacer final <kbd>r</kbd></button>
      <button class="accion" data-devolver="1" ${haciendo ? 'disabled' : ''}>Devolver a Bocetos <kbd>e</kbd></button></div>
  </article>`;
}

function tarjetaVideo(v) {
  if (v.pendiente) return tarjetaPendiente(v);
  const d = v.decision;
  const boceto = estado.pestana === 'bocetos';
  const modo_ = boceto ? (estado.modos[v.id] || (v.edicion ? 'vivo' : 'video')) : 'video';
  return `<article class="tarjeta" data-id="${v.id}">
    <div class="cabeza"><span class="id">${v.id}</span>${etiqueta(d)}</div>
    <div class="concepto">${esc(v.concepto)}</div>
    ${lineaEstado(v)}
    <div class="editor"><div class="pantalla">${boceto ? `<div class="modos"><button data-modo="vivo" class="${modo_ === 'vivo' ? 'activo' : ''}" title="El borrador, al momento (sin rehacer)">En vivo</button><button data-modo="video" class="${modo_ === 'video' ? 'activo' : ''}" title="El video tal como está hecho">Video hecho</button></div>` : ''}
        <video src="${v.video}" controls preload="metadata" playsinline ${modo_ === 'vivo' ? 'hidden' : ''}></video>
        ${boceto ? `<div class="vivo" ${modo_ === 'vivo' ? '' : 'hidden'} title="Clic o espacio: reproducir"><iframe tabindex="-1" title="Boceto en vivo"></iframe><div class="vivo-aviso" hidden></div></div>` : ''}</div>
      <div class="bloques">${bloques(v)}</div></div>
    ${lineaTiempo(v)}
    ${notas(v)}
    <div class="marca" data-marca="${v.id}">${marcaTexto(v.id)}</div>
    <div class="botones"><button class="accion" data-accion="aprobar">Aprobar <kbd>a</kbd></button>
      <button class="accion" data-accion="ajustar">Ajustar general <kbd>e</kbd></button>
      <button class="accion" data-comentar="1">Comentar tramo <kbd>c</kbd></button>
      <button class="accion fuerte" data-rehacer="${ETAPA[estado.pestana]}">${boceto ? 'Rehacer boceto' : 'Rehacer final'} <kbd>r</kbd></button>
      <button class="accion" data-descartar-cambios="1" ${v.edicion ? '' : 'hidden'}>Deshacer cambios</button></div>
  </article>`;
}

// ---------- en vivo (bocetos): la plantilla del boceto dibuja el borrador en el navegador ----------
// Las piezas salen del último render; la voz, de las frases ya dichas o de las que el servidor genera al editarlas.
const vivos = {};          // id → {base} o {error}
const vocesHechas = {};    // 'texto|velocidad' → {url, segundos, palabras} (voces de frases editadas)
const pidiendo = new Set();
const audios = {};         // url → Promise<AudioBuffer>
let audio = null;          // AudioContext
let recargas = 0;
const vivo = { id: null, t: 0, sonando: false, ahora0: 0, desde: 0, fin: 0, fuentes: [] };

function velDe(v, b) {
  return b.velocidad ?? v.velocidad ?? 10;
}

function audioDe(v, f, vel) {   // audio exacto de una frase del borrador, sin silencio: {url, desde (en el mp3), segundos, palabras relativas} o null
  const o = f.de != null ? v.frases[f.de] : null;
  if (o && o.texto === f.texto && vel === v.velocidad && v.con_tiempos && o.palabras) {
    const base = vivos[v.id] && vivos[v.id].base;
    return { url: base ? base.voces[f.de] : null, desde: o.audio ? o.audio[0] : 0, segundos: o.fin - o.ini,
      palabras: o.palabras.map((p) => ({ ini: p.ini - o.ini, fin: p.fin - o.ini })) };
  }
  const h = vocesHechas[f.texto + '|' + vel];
  if (!h) return null;
  const [a, b] = h.audio || [0, h.segundos];
  return { url: h.url, desde: a, segundos: b - a, palabras: h.palabras.map((p) => ({ ini: Math.max(0, p.ini - a), fin: Math.min(b - a, p.fin - a) })) };
}

function modo(t) {
  const v = datosDe(t.dataset.id);
  return estado.pestana !== 'bocetos' ? 'video' : estado.modos[t.dataset.id] || (v && v.edicion ? 'vivo' : 'video');
}

function enVivo(t) {
  return modo(t) === 'vivo' && !!(vivos[t.dataset.id] && vivos[t.dataset.id].base);
}

function avisoVivo(t, texto) {
  const a = t.querySelector('.vivo-aviso');
  if (a) { a.textContent = texto || ''; a.hidden = !texto; }
}

async function ponerModo(t, m) {
  estado.modos[t.dataset.id] = m;
  t.querySelector('video').hidden = m === 'vivo';
  t.querySelector('.vivo').hidden = m !== 'vivo';
  t.querySelectorAll('[data-modo]').forEach((b) => b.classList.toggle('activo', b.dataset.modo === m));
  if (m === 'vivo') { t.querySelector('video').pause(); await prepararVivo(t); } else if (vivo.id === t.dataset.id) pararVivo();
}

async function prepararVivo(t) {
  const id = t.dataset.id;
  if (!vivos[id]) {
    avisoVivo(t, 'cargando…');
    const r = await fetch('/api/vivo?id=' + encodeURIComponent(id));
    vivos[id] = r.ok ? { base: await r.json() } : { error: (await r.json()).error };
  }
  avisoVivo(t, vivos[id].error || '');
  if (vivos[id].error) return;
  recargarVivo(t);
  pedirVoces(datosDe(id));
}

window.bocetoVivo = (id) => {   // lo pide la plantilla al cargar: el borrador con la forma de boceto.js
  const v = datosDe(id), b = borrador(v), m = medir(v, b), base = vivos[id].base;
  const palabras = b.frases.flatMap((f, fi) => palabrasDe(f.texto).map((p, wi) => ({ texto: p, ini: m.voz[fi].palabras[wi], fin: m.voz[fi].fines[wi] })));
  return {
    duracion: m.dur, semilla: base.semilla, portadas: base.portadas, subtitulos: base.subtitulos,
    escenas: b.escenas.map((e, k) => {
      const x = m.escenas[k];
      const o = e.de != null ? v.escenas[e.de] : null;
      const pz = e.cta ? base.escenas[base.escenas.length - 1]   // el cierre siempre es la pieza del cierre
        : o && e.visual === o.visual && base.escenas[e.de] ? base.escenas[e.de]
          : { pieza: 'texto', datos: { texto: palabrasDe(e.visual || 'IA').slice(0, 4).join(' ').toUpperCase() } };   // guion visual nuevo o cambiado: la pieza la pone la IA al rehacer
      const suyas = palabras.filter((p) => (k === 0 || p.ini >= x.ini - 1e-6) && (k === m.escenas.length - 1 || p.ini < x.fin - 1e-6));
      return { ini: x.ini, dur: x.fin - x.ini, pieza: pz.pieza, datos: pz.datos ? structuredClone(pz.datos) : null, texto: '',
        palabras: suyas.map((p) => ({ texto: p.texto, ini: p.ini - x.ini, fin: p.fin - x.ini })), voz: suyas.map((p) => p.texto).join(' ') };
    }),
  };
};

function recargarVivo(t) {   // la plantilla lee el borrador al cargar: tras cada cambio se vuelve a cargar
  const id = t.dataset.id;
  const fr = t.querySelector('.vivo iframe');
  if (!fr || !enVivo(t)) return;
  fr.onload = () => dibujarVivo(t, tiempoVivo(id));
  fr.src = `/vivo/${id}/index.html?n=${++recargas}`;
  if (vivo.sonando && vivo.id === id) tocarVivo(t, tiempoVivo(id));   // reprograma el audio con los tiempos nuevos
}

function dibujarVivo(t, s) {
  try { t.querySelector('.vivo iframe').contentWindow.frame(s); } catch { /* aún cargando */ }
}

async function pedirVoces(v) {   // voces de las frases editadas (de una en una: el servicio de voz corta si se le pide mucho a la vez)
  if (!vivos[v.id] || !vivos[v.id].base) return;
  const b = borrador(v), vel = velDe(v, b);
  const faltan = [...new Set(b.frases.filter((f) => !audioDe(v, f, vel)).map((f) => f.texto))].filter((x) => !pidiendo.has(x + '|' + vel));
  if (!faltan.length) return;
  const t = () => document.querySelector(`.tarjeta[data-id="${v.id}"]`);
  for (const [n, texto] of faltan.entries()) {
    const k = texto + '|' + vel;
    pidiendo.add(k);
    if (t()) avisoVivo(t(), `preparando voz ${n + 1}/${faltan.length}…`);
    try {
      const r = await fetch('/api/voz', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ texto, velocidad: vel }) });
      if (r.ok) vocesHechas[k] = await r.json();
    } finally { pidiendo.delete(k); }
  }
  if (t()) { avisoVivo(t(), ''); refrescar(t()); }
}

function cargarAudio(url) {
  if (!audios[url]) audios[url] = fetch(url).then((r) => r.arrayBuffer()).then((x) => audio.decodeAudioData(x)).catch(() => null);
  return audios[url];
}

function tiempoVivo(id) {
  if (vivo.id !== id) return 0;
  return vivo.sonando ? vivo.desde + (audio.currentTime - vivo.ahora0) : vivo.t;
}

function pararVivo() {
  if (vivo.sonando) vivo.t = tiempoVivo(vivo.id);
  vivo.fuentes.forEach((s) => { try { s.stop(); } catch { /* ya parada */ } });
  Object.assign(vivo, { sonando: false, fuentes: [] });
}

async function tocarVivo(t, desde) {
  const id = t.dataset.id, v = datosDe(id), b = borrador(v), m = medir(v, b), base = vivos[id].base, vel = velDe(v, b);
  pararVivo();
  audio = audio || new AudioContext();
  await audio.resume();
  if (desde >= m.dur - 0.05) desde = 0;
  Object.assign(vivo, { id, t: desde });
  const pistas = m.voz.map((x, k) => ({ x, a: audioDe(v, b.frases[k], vel) })).filter((p) => p.a && p.a.url);
  const bufs = await Promise.all([...pistas.map((p) => cargarAudio(p.a.url)), base.beat ? cargarAudio(base.beat) : null]);
  if (vivo.id !== id || vivo.sonando) return;
  const ahora = audio.currentTime + 0.05, fin = ahora + (m.dur - desde);
  const fuentes = [];
  pistas.forEach((p, i) => {
    const buf = bufs[i], off = Math.max(0, desde - p.x.ini);
    if (!buf || off >= p.a.segundos) return;
    const s = audio.createBufferSource();
    s.buffer = buf;
    s.connect(audio.destination);
    s.start(ahora + Math.max(0, p.x.ini - desde), p.a.desde + off, p.a.segundos - off);   // solo el tramo con sonido
    fuentes.push(s);
  });
  const beat = bufs[pistas.length];
  if (beat) {   // como el boceto: beat a -17 dB, se apaga en el último segundo
    const g = audio.createGain();
    g.gain.setValueAtTime(0.14, ahora);
    g.gain.setValueAtTime(0.14, Math.max(ahora, fin - 1));
    g.gain.linearRampToValueAtTime(0, fin);
    const s = audio.createBufferSource();
    s.buffer = beat;
    s.connect(g).connect(audio.destination);
    s.start(ahora, Math.min(base.beat_inicio + desde, Math.max(0, beat.duration - 0.1)));
    s.stop(fin);
    fuentes.push(s);
  }
  Object.assign(vivo, { sonando: true, ahora0: ahora, desde, fin: m.dur, fuentes });
}

function reproductor(t) {   // el video hecho o el vivo, con la misma forma que un <video>
  const video = t.querySelector('video');
  if (!enVivo(t)) return video;
  const id = t.dataset.id;
  return {
    get currentTime() { return tiempoVivo(id); },
    set currentTime(s) {
      const sonaba = vivo.sonando && vivo.id === id;
      pararVivo();
      Object.assign(vivo, { id, t: s });
      dibujarVivo(t, s);
      if (sonaba) tocarVivo(t, s);
    },
    get paused() { return !(vivo.sonando && vivo.id === id); },
    play() { tocarVivo(t, vivo.id === id ? vivo.t : 0); },
    pause() { if (vivo.id === id) pararVivo(); },
  };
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
  recargarVivo(t);
}

function refrescar(t) {   // solo la línea de tiempo y el vivo (sin tocar lo que se está escribiendo)
  const v = datosDe(t.dataset.id);
  const linea = t.querySelector('.linea');
  if (linea) linea.outerHTML = lineaTiempo(v);
  t.dataset.activa = '';
  recargarVivo(t);
}

function cambio(t, f) {   // aplica f al borrador, ordena, repinta y guarda
  const v = datosDe(t.dataset.id);
  const b = borrador(v);
  f(b);
  ordenar(v, b);
  repintar(t);
  guardarPronto(t.dataset.id);
}

function quitarFrase(b, k) {   // sus escenas pasan al principio de la frase siguiente
  b.frases.splice(k, 1);
  for (const e of b.escenas) {
    if (e.frase === k) Object.assign(e, { palabra: 0, desfase: 0 });
    else if (e.frase > k) e.frase -= 1;
  }
}

function meterFrase(b, k) {   // frase nueva detrás de k
  b.frases.splice(k + 1, 0, { texto: '', de: null });
  for (const e of b.escenas) if (e.frase > k) e.frase += 1;
}

function moverFrase(v, b, k, delta) {   // corre la frase k y todo lo de después (sin montarse sobre la anterior)
  const m = medir(v, b);
  b.frases[k].pausa = r3(Math.max(0, m.voz[k].pausa + delta));
}

function anclar(v, b, e, s) {   // la escena empieza en s: se ata a la última palabra que suena antes de s, más un desfase
  const voz = medirVoz(v, b);
  const cta = e.cta ? b.frases.findIndex((f) => f.cta) : -1;
  let mejor = null;
  voz.forEach((f, fi) => f.palabras.forEach((t, wi) => {
    if (cta >= 0 ? fi === cta && wi === 0 : t <= s + 1e-6 && (!mejor || t >= mejor.t)) mejor = { frase: fi, palabra: wi, t };
  }));
  mejor = mejor || { frase: 0, palabra: 0, t: voz.length ? voz[0].ini : 0 };
  Object.assign(e, { frase: mejor.frase, palabra: mejor.palabra, desfase: r3(s - mejor.t) });
}

function recortarEscena(v, b, k, s, soloCorte) {   // corte entre las escenas k-1 y k llevado al segundo s
  const m = medir(v, b);
  const corte = m.escenas[k].ini;
  s = Math.max(m.escenas[k - 1].ini + 0.2, s);
  const p = soloCorte ? -1 : m.voz.findIndex((f) => f.ini >= corte - 0.01);   // primera frase que suena después del corte
  const sig = b.escenas[k + 1];
  if (sig && !(p >= 0 && sig.frase >= p)) s = Math.min(s, m.escenas[k + 1].ini - 0.2);
  if (p >= 0) {   // recortar quita silencio antes de esa frase (el audio no se corta); alargar lo añade
    const quita = corte - s;
    const hueco = m.voz[p].pausa;
    b.frases[p].pausa = r3(hueco - (quita > 0 ? Math.min(quita, hueco) : quita));
  }
  anclar(v, b, b.escenas[k], s);
}

function partirEscena(v, b, k, s) {   // escena k en dos: la nueva (vacía: la IA decide qué se ve) empieza en s
  const x = medir(v, b).escenas[k];
  if (x.fin - x.ini < 0.4) return false;
  if (!(s > x.ini + 0.2 && s < x.fin - 0.2)) s = (x.ini + x.fin) / 2;
  const nueva = { visual: '', frase: 0, palabra: 0, desfase: 0, de: null };
  anclar(v, b, nueva, s);
  b.escenas.splice(k + 1, 0, nueva);
  return nueva;
}

function arrastrar(v, b, ar, s) {
  if (ar.frase != null) moverFrase(v, b, ar.frase, s - ar.a);
  else recortarEscena(v, b, ar.corte, s, ar.alt);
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
  const b = estado.borradores[id];
  if (b && borradorNuevo === undefined) {   // tiempos que salen del borrador: el final los respeta
    const m = medir(v, b);
    b.frases.forEach((f, k) => Object.assign(f, { t: r3(m.voz[k].ini), d: r3(m.voz[k].fin - m.voz[k].ini) }));
    b.escenas.forEach((e, k) => Object.assign(e, { t: r3(m.escenas[k].ini), d: r3(m.escenas[k].fin - m.escenas[k].ini) }));
  }
  const r = await fetch('/api/edicion', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id, etapa: ETAPA[estado.pestana], borrador: borradorNuevo === undefined ? estado.borradores[id] : borradorNuevo }),
  });
  if (!r.ok) { alert((await r.json()).error); return false; }
  v.edicion = (await r.json()).edicion;
  pedirVoces(v);
  const t = document.querySelector(`.tarjeta[data-id="${id}"]`);
  if (t) {
    t.querySelector('[data-descartar-cambios]').hidden = !v.edicion;
    pintarEstados();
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
  const pendiente = etapa === 'final' && datosDe(id) && datosDe(id).edicion;
  if (etapa === 'final' && !confirm(`Hacer el final de ${id} con Fable 5.2${pendiente ? ' (antes se rehace el boceto con tus cambios)' : ''}: Claude trabaja solo y puede tardar un buen rato. ¿Seguir?`)) return;
  const r = await fetch('/api/rehacer', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id, etapa }) });
  if (!r.ok) { alert((await r.json()).error); return; }
  estado.datos.trabajos = { ...(estado.datos.trabajos || {}), [`${etapa}:${id}`]: await r.json() };
  const foco = estado.foco;
  pintar();
  enfocar(foco, false);
  vigilar();
}

function pintarTrabajos() {   // barra de arriba: lo que se está haciendo ahora (de cualquier lote) y lo que falló
  const tr = Object.entries(estado.datos.trabajos || {}).filter(([, x]) => x.estado !== 'hecho');
  $('#trabajos').innerHTML = tr.length
    ? tr.map(([k, x]) => {
      const [etapa, id] = k.split(':');
      const que = etapa === 'final' ? 'final' : 'boceto';
      return `<button class="trabajo ${x.estado}" data-ir-a="${esc(k)}" data-fecha="${esc(x.fecha || '')}" title="${esc(x.error || '')}">${x.estado === 'haciendo' ? '⏳' : '✖'} ${que} ${esc(id.slice(-3))} · ${x.estado === 'haciendo' ? `<span data-desde="${esc(x.empezo || x.desde)}">${hace(x.empezo || x.desde)}</span>` : 'falló'}</button>`;
    }).join('')
    : '<span class="quieto">Nada en marcha</span>';
}

function pintarEstados() {   // solo las líneas de estado (no toca lo que se está editando)
  pintarTrabajos();
  for (const el of document.querySelectorAll('[data-estado]')) {
    const v = datosDe(el.dataset.estado);
    if (!v) continue;
    const [clase, texto] = estadoVideo(v);
    el.className = `estado ${clase}`;
    el.innerHTML = texto;
  }
}

setInterval(() => document.querySelectorAll('[data-desde]').forEach((el) => { el.textContent = hace(el.dataset.desde); }), 20000);

let vigilando = null;
function vigilar() {   // mientras algo se hace, consulta cada 4 s: el progreso se pinta en su sitio; al terminar recarga
  clearTimeout(vigilando);
  const activos = Object.values(estado.datos.trabajos || {}).some((x) => x.estado === 'haciendo');
  if (!activos) return;
  vigilando = setTimeout(async () => {
    const marca = (t) => JSON.stringify(Object.entries(t || {}).map(([k, x]) => [k, x.estado, x.desde]));
    const antes = marca(estado.datos.trabajos);
    const r = await fetch('/api/datos?fecha=' + encodeURIComponent(estado.fecha));
    const nuevos = await r.json();
    if (marca(nuevos.trabajos) === antes) {
      estado.datos.trabajos = nuevos.trabajos;
      pintarEstados();
    } else {
      for (const v of [...nuevos.bocetos, ...nuevos.finales]) if (!v.edicion) delete estado.borradores[v.id];
      const foco = estado.foco;
      estado.datos = nuevos;
      for (const k of Object.keys(vivos)) delete vivos[k];   // un boceto rehecho trae piezas y voces nuevas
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

let arrastre = null;
document.addEventListener('mousedown', (e) => {
  if (!(e.target instanceof Element)) return;
  const linea = e.target.closest('.linea');
  if (!linea || e.button !== 0 || e.target.closest('.pin')) return;
  e.preventDefault();
  const t = linea.closest('.tarjeta');
  enfocar(tarjetas().indexOf(t), false);
  const corte = e.target.closest('[data-corte]');
  const frase = !corte && e.target.closest('[data-frase]');
  arrastre = { linea, t, x: e.clientX, a: segundoEn(linea, e.clientX), escala: +linea.dataset.dur, alt: e.altKey,
    corte: corte ? +corte.dataset.corte : null, frase: frase ? +frase.dataset.frase : null };
});
document.addEventListener('mousemove', (e) => {
  if (!arrastre || Math.abs(e.clientX - arrastre.x) < 4) return;
  arrastre.movido = true;
  const s = segundoEn(arrastre.linea, e.clientX);
  if (arrastre.corte == null && arrastre.frase == null) { pintarSeleccion(arrastre.linea, arrastre.a, s); return; }
  arrastre.alt = e.altKey;   // vista previa: la línea se redibuja con el cambio, sin guardarlo aún
  const v = datosDe(arrastre.t.dataset.id);
  const b = structuredClone(borrador(v));
  arrastrar(v, b, arrastre, s);
  ordenar(v, b);
  arrastre.linea.outerHTML = lineaTiempo(v, b, arrastre.escala);
  arrastre.linea = arrastre.t.querySelector('.linea');
});
document.addEventListener('mouseup', (e) => {
  if (!arrastre) return;
  const ar = arrastre;
  arrastre = null;
  const s = segundoEn(ar.linea, e.clientX);
  const video = reproductor(ar.t);
  if (!ar.movido) { video.currentTime = ar.a; return; }
  const v = datosDe(ar.t.dataset.id);
  if (ar.corte != null || ar.frase != null) return cambio(ar.t, (bo) => arrastrar(v, bo, ar, s));
  estado.marca = { id: ar.t.dataset.id, desde: Math.min(ar.a, s), hasta: Math.max(ar.a, s) };
  video.currentTime = estado.marca.desde;
  ar.t.querySelector('.marca').textContent = marcaTexto(ar.t.dataset.id) + ' · c para comentarlo';
});

function seguirCabezal() {   // cabezal, escena y frase activas de lo que suena (video hecho o vivo)
  const t = document.querySelector('.tarjeta.foco');
  const linea = t && t.querySelector('.linea');
  const v = t && datosDe(t.dataset.id);
  if (linea && v) {
    const r = reproductor(t);
    let ahora = r.currentTime;
    const enV = enVivo(t);
    if (enV && vivo.sonando && vivo.id === v.id) {
      if (ahora >= vivo.fin) { pararVivo(); ahora = vivo.t = vivo.fin; }
      dibujarVivo(t, ahora);
    }
    if (estado.hasta && estado.hasta.id === v.id && ahora >= estado.hasta.hasta) { r.pause(); estado.hasta = null; }
    t.querySelector('.cabezal').style.left = (ahora / +linea.dataset.dur) * 100 + '%';
    const b = borrador(v);
    let ke, kf, marca;
    if (enV) {   // en vivo manda el borrador
      const m = medir(v, b);
      ke = m.escenas.findIndex((x) => ahora >= x.ini && ahora < x.fin);
      kf = m.voz.findIndex((x) => ahora >= x.ini && ahora < x.fin);
      marca = `v${ke}:${kf}`;
    } else {
      ke = v.escenas.findIndex((x) => x.ini != null && ahora >= x.ini && ahora < (x.fin ?? Infinity));
      kf = v.frases.findIndex((x, j) => x.ini != null && ahora >= x.ini && ahora < (v.frases[j + 1] ? v.frases[j + 1].ini : Infinity));
      marca = `h${ke}:${kf}`;
    }
    if (t.dataset.activa !== marca) {
      t.dataset.activa = marca;
      const deE = (k) => (enV ? k : b.escenas[k] && b.escenas[k].de), deF = (k) => (enV ? k : b.frases[k] && b.frases[k].de);
      t.querySelectorAll('.bloque').forEach((x) => x.classList.toggle('activa', (enV ? +x.dataset.k : x.dataset.de === '' ? -2 : +x.dataset.de) === ke));
      t.querySelectorAll('.frase-b').forEach((x) => x.classList.toggle('activa', (enV ? +x.dataset.frase : x.dataset.de === '' ? -2 : +x.dataset.de) === kf));
      t.querySelectorAll('.esc[data-k]').forEach((x) => x.classList.toggle('activa', deE(+x.dataset.k) === ke));
      t.querySelectorAll('.fra[data-k]').forEach((x) => x.classList.toggle('activa', deF(+x.dataset.k) === kf));
    }
  }
  requestAnimationFrame(seguirCabezal);
}

function pintar() {
  const d = estado.datos;
  pararVivo();
  for (const p of ['ideas', 'bocetos', 'finales']) $('#n-' + p).textContent = d[p].length;
  document.querySelectorAll('.pestana').forEach((b) => b.classList.toggle('activa', b.dataset.pestana === estado.pestana));
  $('#ayuda').textContent = AYUDA[estado.pestana];
  $('#cerrar').hidden = !(estado.pestana === 'ideas' && d.ideas.length && !d.cerrado);
  if (estado.pestana === 'biblioteca') { pintarTrabajos(); vigilar(); pintarBiblioteca(); return; }
  const lista = elementos();
  $('#lista').innerHTML = lista.length
    ? lista.map(estado.pestana === 'ideas' ? tarjetaIdea : tarjetaVideo).join('')
    : `<div class="vacio">Nada en ${esc(estado.pestana)} para ${esc(estado.fecha)}.</div>`;
  document.querySelectorAll('.bloques textarea').forEach(crecer);
  tarjetas().forEach((t) => { if (t.querySelector('.vivo') && modo(t) === 'vivo') prepararVivo(t); });
  enfocar(Math.min(estado.foco, lista.length - 1), false);
  pintarTrabajos();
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
  if (vivo.sonando && vivo.id !== t.dataset.id) pararVivo();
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
  const pendiente = datosDe(id) && datosDe(id).pendiente;
  if (pendiente && (veredicto !== 'ajustar' || momento)) return;   // sin final aún: solo «Hacer final» o devolverlo
  const etapa = pendiente ? 'boceto' : ETAPA[estado.pestana];
  let frase = motivo;
  if (!frase && (veredicto === 'descartar' || veredicto === 'ajustar')) {
    const donde = momento ? ` en ${seg(momento.desde)}–${seg(momento.hasta)}` : '';
    frase = await pedirFrase(pendiente ? `Devolver ${id} a Bocetos: ¿qué cambiarías?` : `${veredicto === 'descartar' ? 'Basura' : 'Ajustar'} ${id}${donde}: ¿qué cambiarías?`);
    if (!frase) return;
  }
  if (guardando[id] && !(await guardarEdicion(id))) return;
  const r = await fetch('/api/decision', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id, etapa, veredicto, frase, momento }),
  });
  if (!r.ok) { alert((await r.json()).error); return; }
  const decision = await r.json();
  if (pendiente || (etapa === 'boceto' && veredicto === 'aprobar')) {   // cambia de pestaña: Bocetos ↔ Finales
    const foco = estado.foco;
    await cargar(estado.fecha);
    enfocar(foco);
    return;
  }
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
  return t ? [t, reproductor(t)] : [null, null];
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

function reproducirTramo(t, desde, hasta) {   // seguirCabezal lo para al llegar a `hasta`
  const v = reproductor(t);
  v.currentTime = desde;
  v.play();
  estado.hasta = { id: t.dataset.id, hasta };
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
$('#trabajos').addEventListener('click', async (e) => {   // ir a la tarjeta del trabajo
  const b = e.target.closest('[data-ir-a]');
  if (!b) return;
  const [etapa, id] = b.dataset.irA.split(':');
  if (b.dataset.fecha && b.dataset.fecha !== estado.fecha) await cargar(b.dataset.fecha);
  cambiar(etapa === 'final' ? 'finales' : 'bocetos');
  const k = elementos().findIndex((x) => x.id === id);
  if (k >= 0) enfocar(k);
});
$('#lista').addEventListener('click', (e) => {
  const t = e.target.closest('.tarjeta');
  if (!t) return;
  enfocar(tarjetas().indexOf(t), false);
  const tramo = e.target.closest('.tramo[data-desde], .pin');
  if (tramo) return reproducirTramo(t, +tramo.dataset.desde, +tramo.dataset.hasta);
  if (e.target.closest('[data-comentar]')) return comentar();
  if (e.target.closest('[data-devolver]')) return decidir('ajustar');
  const ir = e.target.closest('[data-ir]');
  if (ir && ir.dataset.ir !== '') { reproductor(t).currentTime = +ir.dataset.ir; return; }
  const modoB = e.target.closest('[data-modo]');
  if (modoB) { ponerModo(t, modoB.dataset.modo); return; }
  if (e.target.closest('.vivo')) { const r = reproductor(t); r.paused ? r.play() : r.pause(); return; }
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
    const v = datosDe(id), b = borrador(v), m = medir(v, b);
    const s = m.voz[f].palabras[w];
    let k = m.escenas.findIndex((x) => Math.abs(x.ini - s) < 0.1);   // ya empieza una ahí: se va a esa
    if (k < 0) {
      const nueva = { visual: '', frase: f, palabra: w, desfase: 0, de: null };
      cambio(t, (bo) => bo.escenas.push(nueva));
      k = borrador(v).escenas.indexOf(nueva);
    }
    t.querySelector(`.esc[data-k="${k}"] textarea`)?.focus();
    return;
  }
  const parte = e.target.closest('[data-partir]');
  if (parte) {
    const v = datosDe(id);
    let nueva = null;
    cambio(t, (bo) => { nueva = partirEscena(v, bo, +parte.dataset.partir, reproductor(t).currentTime); });
    if (!nueva) { alert('Esa escena es demasiado corta para partirla.'); return; }
    t.querySelector(`.esc[data-k="${borrador(v).escenas.indexOf(nueva)}"] textarea`)?.focus();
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
    i: () => cambiar('ideas'), b: () => cambiar('bocetos'), f: () => cambiar('finales'), l: () => cambiar('biblioteca'),
    j: () => enfocar(estado.foco + 1), k: () => enfocar(estado.foco - 1),
    x: () => ideas && decidir('descartar'), s: () => ideas && decidir('seguir'),
    ...Object.fromEntries(MOTIVOS.map((m, k) => [String(k + 1), () => ideas && decidir('descartar', m)])),
    a: () => !ideas && decidir('aprobar'), e: () => decidir('ajustar'),
    '[': () => !ideas && marcar('desde'), ']': () => !ideas && marcar('hasta'), c: () => !ideas && comentar(),
    r: () => !ideas && t && rehacer(t, datosDe(t.dataset.id).pendiente ? 'final' : ETAPA[estado.pestana]),
    ' ': () => { const v = t && t.querySelector('video') && reproductor(t); if (v) v.paused ? v.play() : v.pause(); },
  };
  if (estado.pestana === 'biblioteca' && !'ibfl'.includes(e.key)) return;
  const f = acciones[e.key];
  if (f) { e.preventDefault(); f(); }
});

// ---------- biblioteca: animaciones guardadas, assets y referencias ----------
async function pintarBiblioteca() {
  const r = await fetch('/api/biblioteca');
  const b = await r.json();
  if (estado.pestana !== 'biblioteca') return;
  const asset = (f) => f.tipo === 'image' ? `<figure><img src="${esc(f.url)}" loading="lazy"><figcaption>${esc(f.nombre)}</figcaption></figure>`
    : f.tipo === 'audio' ? `<figure class="audio"><figcaption>${esc(f.nombre)}</figcaption><audio src="${esc(f.url)}" controls preload="none"></audio></figure>`
    : f.tipo === 'video' ? `<figure><video src="${esc(f.url)}" controls preload="none"></video><figcaption>${esc(f.nombre)}</figcaption></figure>`
    : `<figure class="otro"><figcaption>${esc(f.nombre)}</figcaption></figure>`;
  $('#lista').innerHTML = `
  <section class="tarjeta bib"><h2>Animaciones guardadas <span class="cuenta">${b.animaciones.length}</span></h2>
    <p class="suave">Cada final deja aquí sus animaciones nuevas para reutilizarlas (carpeta <code>content/animaciones/</code>). Las «por extraer» ya existen dentro de un video.</p>
    <div class="rejilla">${b.animaciones.map((a) => `<figure class="anim">${a.muestra ? `<img src="${esc(a.muestra)}" loading="lazy">` : '<div class="sin">sin muestra</div>'}
      <figcaption><b>${esc(a.titulo)}</b> <span class="id">${esc(a.nombre)}</span></figcaption><details><summary>Detalles</summary><pre>${esc(a.readme)}</pre></details></figure>`).join('') || '<div class="suave">Todavía ninguna guardada.</div>'}</div>
    <details><summary>Catálogo completo (con las por extraer)</summary><pre class="catalogo">${esc(b.catalogo)}</pre></details></section>
  <section class="tarjeta bib"><h2>Assets</h2>
    <p class="suave">Lo que dejes aquí entra solo en el encargo de cada final. Suelta archivos en el recuadro o elígelos.</p>
    <div class="subir" id="soltar">
      <label>Carpeta <input id="carpeta" list="carpetas" value="${esc((b.assets[0] || {}).carpeta || 'iconos')}" placeholder="p. ej. sfx o fondos/nuevos"></label>
      <datalist id="carpetas">${b.assets.map((c) => `<option>${esc(c.carpeta)}</option>`).join('')}</datalist>
      <input type="file" id="archivos" multiple> <span id="estado-subida" class="suave">o suéltalos aquí</span></div>
    ${b.assets.map((c) => `<details class="carpeta"><summary>${esc(c.carpeta)} <span class="cuenta">${c.archivos.length}</span></summary><div class="rejilla">${c.archivos.map(asset).join('')}</div></details>`).join('')}</section>
  <section class="tarjeta bib"><h2>Referencias <span class="cuenta">${b.referencias.length}</span></h2>
    <p class="suave">Solo cómo se ve (no qué dice). Un enlace o un video tuyo; tu opinión con tus palabras.</p>
    <form id="form-ref" class="form-ref">
      <input name="url" placeholder="Enlace (Instagram, TikTok, YouTube…)">
      <label>o video <input type="file" name="video" accept="video/*"></label>
      <input name="creador" placeholder="Creador (opcional)">
      <select name="gusta"><option value="">¿Te gusta?</option><option>mucho</option><option>maso</option><option>no</option></select>
      <input name="nota" placeholder="Qué te gusta o qué copiarías" class="ancho">
      <button class="accion fuerte">Añadir referencia</button></form>
    <table class="refs"><tr><th>id</th><th>enlace</th><th>gusta</th><th>nota</th><th>análisis</th></tr>
      ${b.referencias.slice().reverse().map((x) => `<tr><td class="id">${esc(x.id)}</td><td>${/^https?:/.test(x.url) ? `<a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.creador || x.url)}</a>` : esc(x.url)}</td><td>${esc(x.gusta)}</td><td>${esc(x.nota)}</td><td>${x.analisis ? 'sí' : '<span class="suave">pendiente</span>'}</td></tr>`).join('')}</table></section>`;
}

async function subir(archivo, donde) {
  const r = await fetch(`/api/subir?donde=${encodeURIComponent(donde)}&nombre=${encodeURIComponent(archivo.name)}`, { method: 'POST', body: archivo });
  const j = await r.json();
  if (!r.ok) throw new Error(`${archivo.name}: ${j.error}`);
  return j;
}

async function subirAssets(lista) {
  const donde = $('#carpeta').value.trim();
  const aviso = $('#estado-subida');
  try {
    for (const [k, f] of [...lista].entries()) { aviso.textContent = `Subiendo ${k + 1}/${lista.length}: ${f.name}…`; await subir(f, donde); }
    pintarBiblioteca();
  } catch (err) { aviso.textContent = err.message; }
}

$('#lista').addEventListener('change', (e) => { if (e.target.id === 'archivos') subirAssets(e.target.files); });
$('#lista').addEventListener('dragover', (e) => { if (e.target.closest('#soltar')) { e.preventDefault(); e.target.closest('#soltar').classList.add('encima'); } });
$('#lista').addEventListener('dragleave', (e) => { e.target.closest('#soltar')?.classList.remove('encima'); });
$('#lista').addEventListener('drop', (e) => { if (!e.target.closest('#soltar')) return; e.preventDefault(); subirAssets(e.dataTransfer.files); });
$('#lista').addEventListener('submit', async (e) => {
  if (e.target.id !== 'form-ref') return;
  e.preventDefault();
  const f = e.target, boton = f.querySelector('button');
  const datos = Object.fromEntries(['url', 'creador', 'gusta', 'nota'].map((k) => [k, f[k].value.trim()]));
  boton.disabled = true;
  try {
    if (f.video.files[0]) { boton.textContent = 'Subiendo video…'; datos.url = (await subir(f.video.files[0], 'referencia')).ruta; }
    const r = await fetch('/api/referencia', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(datos) });
    if (!r.ok) throw new Error((await r.json()).error);
    pintarBiblioteca();
  } catch (err) { alert(err.message); boton.disabled = false; boton.textContent = 'Añadir referencia'; }
});

cargar();
requestAnimationFrame(seguirCabezal);
