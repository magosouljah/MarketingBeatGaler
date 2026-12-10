/* gallery — Gallery de BeatGaler: barra de tags, BeatCards, filtrar con clics y seleccionar (de placements/desk.js).
   datos: {filtrar: ["rnb", "dark"], seleccionar: 3, pack: true, apagar: "oscurecer"|"desaparecer"}
   Cada clic de tag cae cuando la voz dice el tag (o repartido); las tarjetas que no lo tienen se apagan.
   Con `seleccionar`, el cursor marca N tarjetas; con `pack`, aparece la barra «N selected · Create pack» (función V2). */
PIEZAS.registrar("gallery", {
  css: `
.pz-gal{position:absolute;inset:0;background:radial-gradient(ellipse 90% 60% at 50% 30%,#161616 0%,#090909 70%);font-family:var(--font);color:#e5e5e5}
.pz-gal .bar{position:absolute;left:58px;top:250px;width:1010px;height:70px;overflow:hidden;display:flex;gap:22px;white-space:nowrap;-webkit-mask-image:linear-gradient(90deg,#000 85%,transparent)}
.pz-gal .tg{flex:none;font:400 51px/70px var(--font);letter-spacing:-.042em;color:#828282}
.pz-gal .card{position:absolute;width:304px;height:454px;opacity:0}
.pz-gal .tile{position:absolute;left:0;top:0;width:304px;height:304px;border-radius:14px;overflow:hidden;background:#222;box-shadow:0 0 0 1.5px rgba(255,255,255,.08),0 30px 72px rgba(0,0,0,.5)}
.pz-gal .tile img{width:100%;height:100%;object-fit:cover;display:block}
.pz-gal .ring{position:absolute;left:-7px;top:-7px;width:318px;height:318px;border-radius:20px;border:5px solid #fff;opacity:0}
.pz-gal .chk{position:absolute;left:14px;top:14px;width:58px;height:58px;border-radius:50%;background:#fff;opacity:0;color:#000;font:700 34px/58px var(--font);text-align:center}
.pz-gal .ttl{position:absolute;left:0;top:318px;font:600 25px/1.2 var(--font);color:#e6e6e6}
.pz-gal .bk{position:absolute;right:0;top:362px;font:400 20px/1 var(--font);color:#818181}
.pz-gal .st{position:absolute;left:0;top:358px;font-size:21px;letter-spacing:-2px;color:#e6e6e6}
.pz-gal .tags{position:absolute;left:0;top:398px;display:flex;gap:6px}
.pz-gal .tag{height:38px;padding:0 9px;display:inline-flex;align-items:center;border-radius:999px;font:400 21px/1 var(--font);border:2px solid}
.pz-gal .sel{position:absolute;left:120px;top:1560px;width:840px;height:124px;border-radius:62px;background:rgba(24,24,24,.96);box-shadow:0 0 0 1.5px rgba(255,255,255,.12),0 30px 70px rgba(0,0,0,.6);opacity:0}
.pz-gal .sel .c{position:absolute;left:46px;font:600 34px/124px var(--font);color:#f2f2f2}.pz-gal .sel .c span{color:#8b8b8b;font-weight:400;margin-left:10px}
.pz-gal .sel .b{position:absolute;right:16px;top:16px;height:92px;padding:0 40px;border-radius:46px;background:#f5f5f5;color:#0c0c0c;font:600 32px/92px var(--font)}`,
  crear(el, datos, ctx) {
    const r = ctx.rnd, filtros = (datos.filtrar || []).map((x) => x.toLowerCase());
    // Los tags del guion van primero (cualquier nombre); se completan con los habituales hasta 10.
    const TODOS = [...new Set([...filtros, "trap", "rnb", "drill", "dark", "melodic", "sample", "jerk", "afro", "boombap", "lofi"])].slice(0, Math.max(10, filtros.length));
    const NOMBRES = ["Night Bus", "Ruby", "Static", "Cold Brew", "Velvet", "Gold Teeth", "Blue Hour", "Nylon", "Mirage", "Low Tide", "Ember", "Glass", "Motel", "After Hours", "Soft Focus", "Neon Rain"];
    const KEYS = ["am", "Bb", "G", "Fm", "C#m", "Dm", "Eb", "F#m", "Cm"];
    const g = document.createElement("div"); g.className = "pz-gal"; el.appendChild(g);
    const bar = document.createElement("div"); bar.className = "bar"; g.appendChild(bar);
    const tagEls = {};
    ["All", ...TODOS].forEach((n) => { const s = document.createElement("span"); s.className = "tg"; s.textContent = n; bar.appendChild(s); tagEls[n] = s; });
    const portadas = ctx.portadas.slice().sort(() => r() - .5);
    const cards = [];
    for (let i = 0; i < 9; i++) {
      const coincide = i % 3 !== 1;                         // dos de cada tres cumplen todos los filtros
      const tags = coincide ? filtros.slice(0, 2) : [TODOS[Math.floor(r() * TODOS.length)]];
      if (tags.length < 2) tags.push(TODOS.filter((x) => !tags.includes(x) && !filtros.includes(x))[Math.floor(r() * 6)]);
      const c = document.createElement("div"); c.className = "card";
      const x = 44 + (i % 3) * 340, y = 380 + Math.floor(i / 3) * 490; c.style.left = x + "px"; c.style.top = y + "px";
      const estrellas = 3 + Math.floor(r() * 3);
      c.innerHTML = `<div class="tile"><img src="${portadas[i % portadas.length] || ""}"></div><div class="ring"></div><div class="chk">✓</div>
        <div class="ttl">${NOMBRES[Math.floor(r() * NOMBRES.length)]}</div><div class="st">${"★".repeat(estrellas)}<span style="color:#454545">${"★".repeat(5 - estrellas)}</span></div>
        <div class="bk">${80 + Math.floor(r() * 80)} BPM · ${KEYS[Math.floor(r() * KEYS.length)]}</div>
        <div class="tags">${tags.filter(Boolean).map((t) => `<span class="tag" style="color:${TAGC[t] || "#aaa"};border-color:${TAGC[t] || "#aaa"}">${t}</span>`).join("")}</div>`;
      g.appendChild(c); cards.push({c, x, y, tags, ring: c.querySelector(".ring"), chk: c.querySelector(".chk"), d: i * .06});
    }
    const sel = document.createElement("div"); sel.className = "sel"; sel.innerHTML = `<div class="c"><b>0</b><span>selected</span></div><div class="b">Create pack</div>`; g.appendChild(sel);
    const cnt = sel.querySelector("b");

    // Guion del cursor: clic en cada tag y luego en las tarjetas a seleccionar.
    const cur = crearCursor(el), N = Math.min(datos.seleccionar || 0, 6);
    const repTags = ctx.repartir(filtros.length, .9, Math.max(1, ctx.dur * .45));
    const clicsTag = filtros.map((f, i) => ctx.momento(f, repTags[i]));
    const finTags = clicsTag.length ? Math.max(...clicsTag) : .6;
    const elegidas = cards.filter((k) => filtros.every((f) => k.tags.includes(f))).slice(0, N);
    const clicsSel = ctx.repartir(N, finTags + .5, Math.max(finTags + .6, ctx.dur * .85));
    cur.start = [900, 1300];
    const centroTag = (f) => { const s = tagEls[f]; return [58 + s.offsetLeft + s.offsetWidth / 2, 285]; };
    filtros.forEach((f, i) => { const [x, y] = centroTag(f); cur.path.push([clicsTag[i] - .4, clicsTag[i] - .05, x, y]); });
    elegidas.forEach((k, i) => cur.path.push([clicsSel[i] - .35, clicsSel[i] - .05, k.x + 150, k.y + 150]));
    cur.clicks = [...clicsTag, ...clicsSel];
    cur.vis = [[.4, 999]];

    return {frame(t) {
      filtros.forEach((f, i) => { const on = t >= clicsTag[i]; tagEls[f].style.color = on ? (TAGC[f] || "#fff") : "#828282"; tagEls[f].style.fontWeight = on ? 700 : 400; });
      tagEls.All.style.color = clicsTag.length && t >= clicsTag[0] ? "#828282" : "#fff";
      cards.forEach((k) => {
        const u = E.outB(seg(t, k.d, k.d + .4));
        const apagada = filtros.some((f, i) => t >= clicsTag[i] && !k.tags.includes(f));
        const fuera = datos.apagar === "desaparecer" ? 0 : .12;
        k.c.style.opacity = (t >= k.d ? (apagada ? fuera : 1) : 0).toFixed(3);
        k.c.style.transform = `translateY(${((1 - u) * -120).toFixed(1)}px) scale(${(.85 + .15 * u).toFixed(3)})`;
      });
      let n = 0;
      elegidas.forEach((k, i) => { const on = t >= clicsSel[i]; if (on) n++; k.ring.style.opacity = on ? 1 : 0; k.chk.style.opacity = on ? 1 : 0;
        k.chk.style.transform = `scale(${on ? (.6 + .4 * E.outB(seg(t, clicsSel[i], clicsSel[i] + .2))).toFixed(3) : 0})`; });
      if (datos.pack && N) { const u = E.outC(seg(t, clicsSel[0] - .1, clicsSel[0] + .25)); sel.style.opacity = u.toFixed(3); sel.style.transform = `translateY(${((1 - u) * 80).toFixed(1)}px)`; cnt.textContent = n; }
      cur.draw(t);
    }};
  },
});
