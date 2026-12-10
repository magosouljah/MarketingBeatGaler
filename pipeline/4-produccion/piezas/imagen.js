/* imagen — B-roll: una foto a pantalla completa con movimiento lento de cámara.
   datos: {archivo: "ruta/a/foto.jpg", pedido: "artista de rnb de noche, estilo Story"}
   Sin `archivo`, muestra el pedido (lo que hay que conseguir) para que el boceto no se detenga. */
PIEZAS.registrar("imagen", {
  css: `
.pz-img{position:absolute;inset:0;overflow:hidden;background:#111}
.pz-img img{position:absolute;inset:-4%;width:108%;height:108%;object-fit:cover}
.pz-img .sh{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.35),rgba(0,0,0,0) 30%,rgba(0,0,0,0) 60%,rgba(0,0,0,.55))}
.pz-img .pd{position:absolute;left:90px;right:90px;top:700px;padding:50px;border-radius:40px;border:4px dashed rgba(255,255,255,.4);font:600 44px/1.25 var(--font);color:rgba(255,255,255,.85);text-align:center}
.pz-img .pd small{display:block;margin-bottom:18px;font:700 26px/1 var(--font);letter-spacing:.12em;color:rgba(255,255,255,.5)}`,
  crear(el, datos, ctx) {
    const c = document.createElement("div"); c.className = "pz-img"; el.appendChild(c);
    let img = null;
    if (datos.archivo) { img = document.createElement("img"); img.src = datos.archivo; c.appendChild(img); const s = document.createElement("div"); s.className = "sh"; c.appendChild(s); }
    else { const p = document.createElement("div"); p.className = "pd"; p.innerHTML = `<small>B-ROLL PENDIENTE</small>${datos.pedido || "imagen"}`; c.appendChild(p); }
    const dir = ctx.rnd() < .5 ? 1 : -1;
    return {frame(t) {
      if (!img) return;
      const u = E.ioS(seg(t, 0, ctx.dur));
      img.style.transform = `scale(${(1 + .08 * u).toFixed(4)}) translateX(${(dir * 20 * u).toFixed(1)}px)`;
    }};
  },
});
