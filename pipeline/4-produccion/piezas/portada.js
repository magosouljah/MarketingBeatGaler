/* portada — una portada de beat a pantalla completa que respira con el ritmo, con palabras o un número que golpean.
   datos: {texto: "1", tag: "bouncy", n: 0}
   `n` elige la portada (si no, una al azar); `texto` entra cuando la voz lo dice; `tag` se pinta como píldora. */
PIEZAS.registrar("portada", {
  css: `
.pz-port{position:absolute;inset:0;overflow:hidden;background:#0b0b0d}
.pz-port .bg{position:absolute;inset:-12%;background-size:cover;background-position:center;filter:blur(60px) saturate(1.4) brightness(.55)}
.pz-port .cv{position:absolute;left:140px;top:420px;width:800px;height:800px;border-radius:48px;background-size:cover;background-position:center;box-shadow:0 40px 120px rgba(0,0,0,.65)}
.pz-port .ola{position:absolute;left:140px;top:1290px;width:800px;height:120px;display:flex;gap:10px;align-items:center}
.pz-port .ola i{flex:1;border-radius:6px;background:rgba(255,255,255,.85)}
.pz-port .tg{position:absolute;left:140px;top:340px;padding:10px 26px;border-radius:30px;border:3px solid;font:700 34px/1 var(--font)}`,
  crear(el, datos, ctx) {
    const r = ctx.rnd;
    const c = document.createElement("div"); c.className = "pz-port"; el.appendChild(c);
    const src = ctx.portadas.length ? ctx.portadas[(datos.n ?? Math.floor(r() * 99)) % ctx.portadas.length] : "";
    const bg = document.createElement("div"); bg.className = "bg"; bg.style.backgroundImage = `url("${src}")`; c.appendChild(bg);
    const cv = document.createElement("div"); cv.className = "cv"; cv.style.backgroundImage = `url("${src}")`; c.appendChild(cv);
    const ola = document.createElement("div"); ola.className = "ola"; c.appendChild(ola);
    const barras = Array.from({length: 32}, (_, i) => { const b = document.createElement("i"); ola.appendChild(b); return {b, f: 2 + r() * 5, p: r() * 6}; });
    let tg = null;
    if (datos.tag) { tg = document.createElement("div"); tg.className = "tg"; tg.textContent = datos.tag; const col = TAGC[String(datos.tag).toLowerCase()] || "#fff"; tg.style.color = col; tg.style.borderColor = col; c.appendChild(tg); }
    const w = datos.texto ? KW(el, String(datos.texto).toUpperCase(), 900, {max: 420}) : null;
    const tTexto = w ? ctx.momento(String(datos.texto).split(/\s+/)[0], .15) : 0;
    const dir = r() < .5 ? 1 : -1;
    return {frame(t) {
      if (w) ktCheck();
      const u = E.outB(seg(t, 0, .45));
      const pulso = 1 + .025 * Math.abs(Math.sin(t * Math.PI * 2.3));
      cv.style.transform = `translateY(${((1 - u) * 260).toFixed(1)}px) rotate(${(dir * (1 - u) * 6 + dir * .6 * t).toFixed(2)}deg) scale(${(pulso + .04 * t / Math.max(1, ctx.dur)).toFixed(4)})`;
      cv.style.opacity = u.toFixed(3);
      bg.style.transform = `scale(${(1 + .05 * t / Math.max(1, ctx.dur)).toFixed(4)})`;
      barras.forEach((k) => { k.b.style.height = `${(18 + 92 * Math.abs(Math.sin(t * k.f + k.p))).toFixed(1)}px`; });
      if (tg) tg.style.opacity = E.outB(seg(t, .2, .5)).toFixed(3);
      if (w) { const sl = slam(t, tTexto); w.put(540, 820 - t * 8, {o: sl.o, s: sl.s, by: sl.b}); }
    }};
  },
});
