/* finder — ventana del Finder con cientos de archivos mal nombrados y el cursor buscando (de add-finder y placements).
   datos: {titulo: "Beats", items: 847, vuelan: "palabra"|segundos|null}
   La lista se desplaza mientras el cursor busca; con `vuelan`, los archivos despegan y se van. */
PIEZAS.registrar("finder", {
  css: `
.pz-finder{position:absolute;left:80px;top:250px;width:920px;height:1520px;background:#f5f5f6;border-radius:30px;overflow:hidden;color:#1d1d1f;font-family:var(--font);
  box-shadow:0 0 0 2px rgba(0,0,0,.22),0 0 260px rgba(255,255,255,.14),0 80px 160px rgba(0,0,0,.6)}
.pz-finder .tt{position:absolute;left:0;top:0;width:100%;height:110px;background:linear-gradient(#ededee,#e2e2e4);border-bottom:2px solid #cfcfd2;text-align:center;font:600 34px/110px var(--font);color:#3a3a3c}
.pz-finder .dt{position:absolute;left:34px;top:42px;display:flex;gap:16px}.pz-finder .dt i{width:26px;height:26px;border-radius:50%;display:block}
.pz-finder .cols{position:absolute;left:0;top:110px;width:100%;height:56px;background:#fafafa;border-bottom:2px solid #dedee0;font:500 23px/56px var(--font);color:#7b7b80}
.pz-finder .cols span{position:absolute;top:0}
.pz-finder .lst{position:absolute;left:0;top:166px;width:100%;height:1284px;overflow:hidden}
.pz-finder .rows{position:absolute;left:0;top:0;width:100%}
.pz-finder .row{position:absolute;left:0;width:100%;height:64px;font:400 27px/64px var(--font);white-space:nowrap}
.pz-finder .row.alt::before{content:"";position:absolute;left:14px;right:14px;top:0;bottom:0;border-radius:12px;background:#ececee}
.pz-finder .row .hl{position:absolute;left:14px;right:14px;top:3px;bottom:3px;border-radius:12px;background:#2f7bf6;opacity:0}
.pz-finder .row img{position:absolute;left:32px;top:9px;width:46px;height:46px;object-fit:contain}
.pz-finder .row .ic{position:absolute;left:34px;top:11px;width:42px;height:42px;border-radius:9px;background:linear-gradient(#7d93b8,#566d94)}
.pz-finder .row .n{position:absolute;left:92px}.pz-finder .row .d{position:absolute;left:520px;color:#86868b;font-size:24px}.pz-finder .row .s{position:absolute;left:770px;color:#86868b;font-size:24px}
.pz-finder .ft{position:absolute;left:0;bottom:0;width:100%;height:70px;background:#ececee;border-top:2px solid #d6d6d9;font:500 23px/70px var(--font);color:#7b7b80;text-align:center}`,
  crear(el, datos, ctx) {
    const r = ctx.rnd, N = 60, ROWH = 64;
    const pre = ["beat", "untitled", "new beat", "loop", "idea", "project", "bounce", "mix", "trap", "drill", "melody", "sample flip", "type beat", "final", "beat_final", "dark", "hard", "808 idea", "keys", "test", "rnb sketch", "slow one", "140bpm", "asdfgh"];
    const suf = ["", " FINAL", " v2", " v3", " (1)", " (2)", "_final", " old", " new", " fix", " 2"];
    const ext = [".wav", ".flp", ".mp3", ".als", ".wav", ".flp"];
    const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    const win = document.createElement("div"); win.className = "pz-finder";
    win.innerHTML = `<div class="tt">${datos.titulo || "Beats"}</div><div class="dt"><i style="background:#ee6a5f"></i><i style="background:#f5bd4f"></i><i style="background:#61c454"></i></div>
      <div class="cols"><span style="left:92px">Name</span><span style="left:520px">Date Modified</span><span style="left:770px">Size</span></div>
      <div class="lst"><div class="rows"></div></div><div class="ft">${datos.items || 847} items</div>`;
    el.appendChild(win);
    const rows = win.querySelector(".rows"), filas = [];
    for (let i = 0; i < N; i++) {
      const e = ext[Math.floor(r() * ext.length)], nombre = pre[Math.floor(r() * pre.length)] + (r() < .4 ? " " + Math.floor(r() * 200) : "") + suf[Math.floor(r() * suf.length)] + e;
      const icono = e === ".flp" ? `<img src="piezas/assets/icons/flp.png">` : e === ".als" ? `<img src="piezas/assets/icons/als.png">` : `<i class="ic"></i>`;
      const f = document.createElement("div"); f.className = "row" + (i % 2 ? " alt" : ""); f.style.top = i * ROWH + "px";
      f.innerHTML = `<div class="hl"></div>${icono}<span class="n">${nombre}</span><span class="d">${MON[Math.floor(r() * 12)]} ${1 + Math.floor(r() * 28)}, 2026</span><span class="s">${(20 + r() * 50).toFixed(1)} MB</span>`;
      rows.appendChild(f); filas.push({f, hl: f.querySelector(".hl"), dx: (r() - .5) * 1400, dy: -900 - r() * 900, rot: (r() - .5) * 90, d: r() * .35});
    }
    const cur = crearCursor(el);
    const tv = datos.vuelan == null ? null : ctx.momento(datos.vuelan, ctx.dur * .7);
    const fin = tv == null ? ctx.dur : tv;
    // El cursor busca: zigzag por la lista.
    const pasos = Math.max(2, Math.round(fin / .9)), ts = ctx.repartir(pasos + 1, 0, fin);
    cur.start = [700, 1500];
    for (let i = 0; i < pasos; i++) cur.path.push([ts[i], ts[i + 1] - .1, 220 + r() * 560, 520 + r() * 1000]);
    cur.vis = [[0, tv == null ? 999 : tv]];
    return {frame(t) {
      const scroll = Math.min(t, fin) * 220;
      rows.style.transform = `translateY(${(-scroll).toFixed(1)}px)`;
      const p = cur.pos(t), bajo = Math.floor((p.y - 250 - 166 + scroll) / ROWH);
      filas.forEach((x, i) => {
        x.hl.style.opacity = i === bajo && (tv == null || t < tv) ? .9 : 0;
        x.f.style.color = i === bajo && (tv == null || t < tv) ? "#fff" : "";
        if (tv != null) { const u = E.inC(seg(t, tv + x.d, tv + x.d + .7));
          x.f.style.transform = u > 0 ? `translate(${(x.dx * u).toFixed(1)}px,${(x.dy * u).toFixed(1)}px) rotate(${(x.rot * u).toFixed(1)}deg)` : ""; x.f.style.opacity = (1 - u * .9).toFixed(3); }
      });
      if (tv != null) { const u = E.inC(seg(t, tv + .3, tv + 1.1)); win.style.opacity = (1 - u).toFixed(3); win.style.transform = `scale(${(1 - .1 * u).toFixed(3)})`; }
      cur.draw(t);
    }};
  },
});
