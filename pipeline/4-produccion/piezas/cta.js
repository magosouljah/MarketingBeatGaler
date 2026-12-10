/* cta — cierre «COMMENT / GALER» (de placements/cta.js). GALER va en una pastilla blanca.
   datos: {extra: "TO TRY IT FREE"} (opcional). Cada palabra golpea cuando la voz la dice. */
PIEZAS.registrar("cta", {
  css: `.pz-cta-fondo{position:absolute;inset:0;background:radial-gradient(ellipse 80% 55% at 50% 45%,rgba(var(--glow),.6) 0%,rgba(8,6,12,1) 70%)}`,
  crear(el, datos, ctx) {
    const f = document.createElement("div"); f.className = "pz-cta-fondo"; el.appendChild(f);
    const W1 = KW(el, "COMMENT", 720), G = KW(el, "GALER", 700);
    G.el.style.cssText += ";background:#f5f5f5;color:#0c0c0c;text-shadow:none;padding:.16em .3em .2em;border-radius:.42em;box-shadow:0 30px 90px rgba(var(--glow),.5),0 12px 30px rgba(0,0,0,.5)";
    G.measure();
    const X = datos.extra ? KW(el, String(datos.extra).toUpperCase(), 640) : null;
    const t1 = ctx.momento("comment", .05), t2 = ctx.momento("galer", t1 + .35), t3 = X ? ctx.momento(String(datos.extra).split(/\s+/)[0], t2 + .4) : 0;
    return {frame(t) {
      ktCheck();
      const dr = t * 8, s1 = slam(t, t1);
      W1.put(540, 760 - dr, {o: s1.o, s: s1.s, by: s1.b});
      const q = t >= t2 ? E.outB(seg(t, t2, t2 + .18)) : 0;
      G.put(540, 760 + W1.h * .5 + 34 + G.fs * .61 - dr, {o: t >= t2 ? 1 : 0, s: (.5 + .5 * q) * (1 + pulse(t, t2 + .2, .035, 10, 22)), r: lerp(-8, -2.5, q)});
      if (X) { const s3 = slam(t, t3); X.put(540, 760 + W1.h * .5 + 34 + G.fs * 1.22 + 60 - dr, {o: s3.o, s: s3.s, by: s3.b}); }
    }};
  },
});
