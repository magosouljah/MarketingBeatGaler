/* chat — conversación de mensajes directos en un teléfono (aspecto de placements/ig.js, sin marca de plataforma).
   datos: {nombre: "noirvelle", mensajes: [{de: "yo"|"ellos", texto: "send me some dark rnb ASAP", palabra: "dark"}]}
   Cada mensaje aparece cuando la voz dice su `palabra` (o repartidos). Antes de un mensaje de "ellos" salen los tres puntitos.
   Palabras en **negrita** con asteriscos dobles. */
PIEZAS.registrar("chat", {
  css: `
.pz-chat{position:absolute;left:110px;top:150px;width:860px;height:1470px;border-radius:62px;overflow:hidden;background:#000;color:#f5f5f5;font-family:var(--font);
  box-shadow:0 0 0 2px rgba(255,255,255,.10),0 60px 140px rgba(0,0,0,.7),0 0 220px rgba(140,70,255,.14);transform-origin:50% 40%}
.pz-chat .hd{position:absolute;left:0;top:0;width:100%;height:124px;border-bottom:1.5px solid #1c1c1c}
.pz-chat .av{position:absolute;left:84px;top:28px;width:68px;height:68px;border-radius:50%;padding:4px;background:conic-gradient(from 210deg,#f9ce34,#ee2a7b,#6228d7,#f9ce34)}
.pz-chat .av i{display:block;width:100%;height:100%;border-radius:50%;border:3px solid #000;background:#d9d9d9 center/cover}
.pz-chat .nm{position:absolute;left:168px;top:28px;font:700 31px/1.2 var(--font)}
.pz-chat .st{position:absolute;left:168px;top:68px;font:400 23px/1.2 var(--font);color:#a8a8a8}
.pz-chat .bk{position:absolute;left:30px;top:44px;width:22px;height:22px;border-left:4px solid #fff;border-bottom:4px solid #fff;transform:rotate(45deg)}
.pz-chat .bub{position:absolute;max-width:640px;padding:18px 30px;border-radius:40px;font:400 34px/44px var(--font);letter-spacing:-.012em;opacity:0}
.pz-chat .bub.yo{right:24px;color:#fff;background:linear-gradient(160deg,#8a3cf4 0%,#5b55f6 55%,#3b7bf6 100%);transform-origin:100% 100%}
.pz-chat .bub.ellos{left:88px;background:#262626;transform-origin:0 100%}
.pz-chat .bub b{font-weight:700}
.pz-chat .dots{position:absolute;left:88px;width:126px;height:80px;border-radius:40px;background:#262626;opacity:0;transform-origin:0 100%}
.pz-chat .dots i{position:absolute;top:31px;width:18px;height:18px;border-radius:50%;background:#9a9a9a}
.pz-chat .in{position:absolute;left:20px;top:1350px;width:820px;height:96px;border-radius:48px;background:#262626;font:400 32px/96px var(--font);color:#a8a8a8;padding-left:40px}`,
  crear(el, datos, ctx) {
    const tel = document.createElement("div"); tel.className = "pz-chat";
    tel.innerHTML = `<div class="hd"><div class="bk"></div><div class="av"><i></i></div><div class="nm">${datos.nombre || "noirvelle"}</div><div class="st">Active now</div></div><div class="in">Message...</div>`;
    el.appendChild(tel);
    if (datos.avatar) tel.querySelector(".av i").style.backgroundImage = `url("${datos.avatar}")`;
    const msgs = datos.mensajes || [];
    const reparto = ctx.repartir(msgs.length, .2, Math.max(.3, ctx.dur * .75));
    let y = 200;
    const items = msgs.map((m, i) => {
      const b = document.createElement("div"); b.className = "bub " + (m.de === "yo" ? "yo" : "ellos");
      b.innerHTML = String(m.texto).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>"); tel.appendChild(b);
      b.style.top = y + "px"; const h = Math.max(80, b.offsetHeight || 80); y += h + 22;
      let dots = null;
      if (m.de !== "yo") { dots = document.createElement("div"); dots.className = "dots"; dots.innerHTML = "<i style='left:22px'></i><i style='left:54px'></i><i style='left:86px'></i>"; dots.style.top = b.style.top; tel.appendChild(dots); }
      return {b, dots, t: ctx.momento(m.palabra, reparto[i])};
    });
    return {frame(t) {
      tel.style.transform = `scale(${(1 + .05 * E.ioS(seg(t, 0, ctx.dur))).toFixed(4)})`;
      items.forEach(({b, dots, t: t0}) => {
        if (dots) { const on = t >= t0 - .75 && t < t0; dots.style.opacity = on ? 1 : 0;
          if (on) [...dots.children].forEach((d, k) => { d.style.transform = `translateY(${(-6 * Math.max(0, Math.sin((t - k * .12) * 9))).toFixed(1)}px)`; }); }
        const u = seg(t, t0, t0 + .22);
        b.style.opacity = t >= t0 ? 1 : 0; b.style.transform = `scale(${(t >= t0 ? .6 + .4 * E.outB(u) : .6).toFixed(3)})`;
      });
    }};
  },
});
