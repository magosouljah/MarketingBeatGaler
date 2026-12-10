/* Base de la biblioteca de piezas: registro, tipografía cinética y cursor.
   Requiere base/lib.js (curvas, kf, pulse, mulberry, seg, lerp, clamp, $).
   Origen: placements (type.js, cursor.js), convertidos en fábricas sin globales de tiempo. */

/* ---------- Registro ----------
   PIEZAS.registrar(nombre, {css, crear(el, datos, ctx) -> {frame(t)}})
   el: contenedor 1080x1920 de la escena. t: tiempo local de la escena (0 = empieza).
   ctx: {dur, palabras:[{texto,ini,fin}], momento(palabra, porDefecto), rnd(), portadas:[ruta], icono(n)} */
const PIEZAS = {
  lista: {},
  registrar(nombre, def) {
    this.lista[nombre] = def;
    if (def.css) { const s = document.createElement("style"); s.textContent = def.css; document.head.appendChild(s); }
  },
};

/* Contexto de una escena: tiempos de palabras, azar con semilla y portadas. */
function contextoEscena(escena, global, indice) {
  const limpiar = (s) => String(s).toLowerCase().replace(/[^a-z0-9#]+/g, "");
  return {
    dur: escena.dur,
    palabras: escena.palabras,
    rnd: mulberry(1000 + indice * 7919 + (global.semilla || 0)),
    portadas: global.portadas || [],
    // Instante (local) en que la voz dice `palabra`; si no la dice, porDefecto.
    momento(palabra, porDefecto) {
      if (palabra == null) return porDefecto;
      if (typeof palabra === "number") return palabra;
      const objetivo = limpiar(palabra);
      const p = escena.palabras.find((w) => limpiar(w.texto) === objetivo) || escena.palabras.find((w) => limpiar(w.texto).startsWith(objetivo));
      return p ? p.ini : porDefecto;
    },
    // Reparte n acciones dentro de [a, b] de la escena.
    repartir(n, a, b) { return Array.from({length: n}, (_, i) => a + (b - a) * (n === 1 ? 0.5 : i / (n - 1))); },
  };
}

/* ---------- Tipografía cinética (de placements/type.js) ----------
   const w = KW(parent, "ASAP", 840); w.put(x, y, {s, o, by, r}) */
const KT = {list: [], ready: false};
function KW(parent, text, fit, opt = {}) {
  const el = document.createElement("div"); el.className = "kw" + (opt.ink ? " ink" : ""); el.textContent = text;
  parent.appendChild(el);
  const o = {el, text, fit, fs: 100, w: fit, h: 86, opt,
    measure() { el.style.fontSize = "100px"; this.ok = el.offsetWidth > 0; const w100 = el.offsetWidth || fit; this.fs = Math.min(opt.max || 999, 100 * fit / w100); el.style.fontSize = this.fs.toFixed(2) + "px"; this.w = w100 * this.fs / 100; this.h = this.fs * .86; },
    put(x, y, p = {}) {
      if (!this.ok && el.offsetWidth > 0) this.measure();   // medida hecha con la escena oculta: rehacerla al verse
      const s = p.s == null ? 1 : p.s, op = p.o == null ? 1 : p.o;
      if (op <= .001) { el.style.opacity = 0; return; }
      el.style.opacity = op.toFixed(3);
      el.style.transform = `translate3d(${(x - this.w / 2).toFixed(2)}px,${(y - this.h / 2).toFixed(2)}px,0) rotate(${(p.r || 0).toFixed(2)}deg) scale(${s.toFixed(4)})`;
      const b = Math.max(p.b || 0, (p.by || 0) * .35); el.style.filter = b > .3 ? `blur(${b.toFixed(1)}px)` : "none";
    }};
  o.measure(); KT.list.push(o); return o;
}
function ktCheck() { if (KT.ready) return; if (document.fonts && document.fonts.check('900 100px "BG Display"')) { KT.list.forEach((o) => o.measure()); KT.ready = true; } }
if (document.fonts) { document.fonts.load('900 100px "BG Display"'); ["400", "500", "600", "700"].forEach((w) => document.fonts.load(w + ' 30px "BG UI"')); }
// Entrada tipo golpe: llega grande y rápida, asienta con un rebote corto.
const slam = (t, t0, d = .13) => { const u = seg(t, t0, t0 + d); return {o: t >= t0 ? 1 : 0, s: t < t0 ? 1 : lerp(1.55, 1, E.outC(u)) + pulse(t, t0 + d, .035, 14, 30), b: (1 - u) * 10}; };

/* ---------- Cursor-personaje (de placements/cursor.js) ----------
   const c = crearCursor(el); c.start=[x,y]; c.path=[[t0,t1,x,y],...]; c.clicks=[t,...]; c.vis=[[a,b]]; c.draw(t) */
function crearCursor(parent) {
  const CUR = [[8,1,2],[8,2,2],[8,3,2],[8,4,2],[8,5,2],[8,6,2],[5,7,2],[8,7,2],[11,7,2],[5,8,2],[8,8,2],[11,8,2],[14,8,1],[5,9,2],[8,9,2],[11,9,2],[14,9,2],[1,10,2],[5,10,8],[14,10,2],[1,11,3],[5,11,11],[2,12,14],[3,13,13],[3,14,13],[4,15,11],[4,16,11],[5,17,10],[5,18,9],[6,19,8],[6,20,8]];
  const tap = document.createElement("div"); tap.className = "pz-tap"; parent.appendChild(tap);
  const el = document.createElement("div"); el.className = "pz-cursor"; parent.appendChild(el);
  let s1 = "", s2 = "";
  CUR.forEach(([x, y, w]) => { s1 += `<rect x="${x - 1}" y="${y - 1}" width="${w + 2}" height="3" fill="#0d0d0d"/>`; s2 += `<rect x="${x}" y="${y}" width="${w}" height="1.02" fill="#ffffff"/>`; });
  el.innerHTML = `<svg viewBox="0 0 22 22" shape-rendering="crispEdges">${s1}${s2}</svg>`;
  return {path: [], clicks: [], vis: [[0, 999]], start: [1000, 2100],
    pos(t) { let x = this.start[0], y = this.start[1]; for (const [a, b, px, py] of this.path) { if (t <= a) break; const u = E.ioS(seg(t, a, b)); x = lerp(x, px, u); y = lerp(y, py, u); } return {x, y}; },
    draw(t) {
      const on = this.vis.some(([a, b]) => t >= a && t <= b); el.style.opacity = on ? 1 : 0;
      let tOp = 0, tTr = "";
      for (const tc of this.clicks) { const tu = seg(t, tc, tc + .3); if (t >= tc && tu < 1) { const p = this.pos(tc); tOp = .9 * (1 - tu); tTr = `translate(${p.x.toFixed(1)}px,${(p.y + 4).toFixed(1)}px) scale(${(.25 + 1.3 * E.outC(tu)).toFixed(3)})`; } }
      tap.style.opacity = tOp.toFixed(3); if (tTr) tap.style.transform = tTr;
      if (!on) return;
      const p = this.pos(t), a = this.pos(t - 1 / 90), b = this.pos(t + 1 / 90), vx = (b.x - a.x) * 45, vy = (b.y - a.y) * 45, sp = Math.hypot(vx, vy), ang = Math.atan2(vy, vx) * 180 / Math.PI, st = 1 + clamp(sp / 5200, 0, .42);
      let press = 1, lift = 0;
      for (const tc of this.clicks) { if (Math.abs(t - tc) > .5) continue;
        press *= kf(t, [[tc - .5, 1], [tc - .2, 1], [tc - .03, 1.07, E.ioS], [tc + .045, .74, E.outC], [tc + .14, .76, E.lin], [tc + .26, 1.05, E.outC], [tc + .34, 1, E.ioS]]);
        lift += kf(t, [[tc - .5, 0], [tc - .2, 0], [tc - .03, -9, E.ioS], [tc + .045, 4, E.outC], [tc + .26, 0, E.outC]]); }
      el.style.transform = `translate(${p.x.toFixed(2)}px,${(p.y + lift).toFixed(2)}px) rotate(${ang.toFixed(2)}deg) scale(${st.toFixed(4)},${(1 / Math.sqrt(st)).toFixed(4)}) rotate(${(-ang).toFixed(2)}deg) scale(${press.toFixed(4)})`;
    }};
}

/* Colores de tags de la Gallery (de placements/desk.js). */
const TAGC = {trap: "#34C759", rnb: "#AF52DE", drill: "#FF3B30", dark: "#a3a3a3", melodic: "#007AFF", sample: "#FFCC00", jerk: "#FF9500", afro: "#5AC8FA", boombap: "#FF6482", lofi: "#8E8E93"};
