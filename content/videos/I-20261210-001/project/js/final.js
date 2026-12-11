/* Final I-20261210-001 — «Somebody wants the exclusive on your old beat».
   Todo el cuadro es función pura de t (segundos del video). Los tiempos salen de js/tiempos.js (voz medida y golpes del beat).
   Requiere piezas/base/lib.js (curvas) y base.js (KW, slam, cursor, TAGC). */
(() => {
  const T = window.T, S = T.S, DUR = T.dur;
  const W = (f, k) => T.F[f].w[k][1];                       // segundo en que empieza la palabra k de la frase f
  const golpe = (t, tol) => { let m = t, d = tol; T.golpes.forEach((g) => { if (Math.abs(g - t) <= d) { d = Math.abs(g - t); m = g; } }); return m; };
  const stage = $("stage");
  const mk = (parent, cls, html) => { const d = document.createElement("div"); if (cls) d.className = cls; if (html != null) d.innerHTML = html; parent.appendChild(d); return d; };
  const escena = (cls, z) => { const d = mk(stage, "sc " + cls); d.style.zIndex = z; return d; };
  // Cámara: lleva el punto (cx, cy) de la escena al punto (tx, ty) de la pantalla, con escala s y giro r.
  const cam = (el, cx, cy, s, r = 0, tx = 540, ty = 860) => { el.style.transformOrigin = "0 0"; el.style.transform = `translate(${tx.toFixed(2)}px,${ty.toFixed(2)}px) rotate(${r.toFixed(3)}deg) scale(${s.toFixed(4)}) translate(${(-cx).toFixed(2)}px,${(-cy).toFixed(2)}px)`; };
  const pop = (t, t0, d = .22) => (t >= t0 ? .6 + .4 * E.outB(seg(t, t0, t0 + d)) : .6);
  const PORTADA = "assets/covers/cover-023.jpg";
  const ESTRELLA = "M12 3.2l2.7 5.6 6.1.8-4.4 4.3 1.1 6.1L12 17.1 6.5 20l1.1-6.1-4.4-4.3 6.1-.8z";
  const rnd = mulberry(20261210);
  const frames = [];                                         // [desde, hasta, fn(t)]

  /* ================= 1 y 5. Chat ================= */
  function crearChat(sc, conBeat) {
    mk(sc, "fondo-chat");
    const wrap = mk(sc, "cam"), card = mk(wrap, "chat", `<div class="hd"><div class="bk"></div><div class="av">K</div><div class="nm">kvng.rell</div><div class="st">Active now</div></div><div class="in">Message...</div>`);
    let beat = null;
    if (conBeat) {
      beat = mk(card, "beatmsg", `<div class="th" style="background-image:url('${PORTADA}')"></div><div class="pl"></div><div class="wv"></div><div class="tt">dark 3.mp3</div><div class="du">2:31</div>`);
      const wv = beat.querySelector(".wv"), r = mulberry(7);
      for (let i = 0; i < 26; i++) { const b = document.createElement("i"); b.style.height = (14 + 62 * Math.pow(r(), .7) * (.55 + .45 * Math.abs(Math.sin(i * .6)))).toFixed(0) + "px"; wv.appendChild(b); }
    }
    const burbuja = (de, top, html) => { const b = mk(card, "bub " + de, html); b.style.top = top + "px"; return b; };
    const puntos = (top) => { const d = mk(card, "dots", "<i style='left:22px'></i><i style='left:54px'></i><i style='left:86px'></i>"); d.style.top = top + "px"; return d; };
    const dibBurbuja = (b, t, t0) => { b.style.opacity = t >= t0 ? 1 : 0; b.style.transform = `scale(${pop(t, t0).toFixed(3)})`; };
    const dibPuntos = (d, t, a, b) => { const on = t >= a && t < b; d.style.opacity = on ? 1 : 0; if (on) { d.style.transform = `scale(${pop(t, a, .18).toFixed(3)})`; [...d.children].forEach((p, k) => { p.style.transform = `translateY(${(-7 * Math.max(0, Math.sin((t - a - k * .12) * 10))).toFixed(1)}px)`; }); } };
    return {card, wrap, beat, burbuja, puntos, dibBurbuja, dibPuntos};
  }

  // --- 1. Hook: el artista pregunta por la exclusiva del beat viejo ---
  {
    const sc = escena("chat1", 1), c = crearChat(sc, true);
    const m1 = c.burbuja("ellos", 330, "yo that old <b>dark</b> one 👀");
    const m2 = c.burbuja("ellos", 440, "how much for<br><b>exclusive + trackouts?</b>"), neg = m2.querySelector("b");
    const d2 = c.puntos(440);
    const t1 = -1, t2 = golpe(W(0, 3), .1), a = S[1] - .10, b = S[1] + .22;
    frames.push([0, b, (t) => {
      c.dibBurbuja(m1, t, t1); c.dibPuntos(d2, t, -.5, t2); c.dibBurbuja(m2, t, t2);
      neg.style.color = t >= t2 + .12 ? "#ffd84a" : "";
      const u = seg(t, a, b), z = E.inQ(u);
      const cx = lerp(kf(t, [[0, 540], [t2 - .04, 540], [t2 + .22, 506, E.outC], [S[1], 502]]), 757, E.ioS(u));
      const cy = lerp(kf(t, [[0, 600], [t2 - .04, 640], [t2 + .22, 752, E.outC], [S[1], 768]]), 469, E.ioS(u));
      const s = kf(t, [[0, 1.07], [t2 - .04, 1.10], [t2 + .2, 1.22, E.outB], [S[1], 1.26]]) * (1 + 3.2 * z);
      cam(c.wrap, cx + pulse(t, t2, 9, 13, 44), cy, s, kf(t, [[0, -.8], [t2, -.4], [t2 + .25, .9, E.outC], [S[1], 1.3]]), 540, lerp(860, 800, E.ioS(u)));
      sc.style.opacity = (1 - seg(u, .5, 1)).toFixed(3);
    }]);
  }

  /* ================= 2. Trackouts: una onda larga se separa en pistas ================= */
  {
    const sc = escena("stems", 2); mk(sc, "fondo-stems");
    const cont = mk(sc, "abs"); cont.style.cssText += ";width:1080px;height:1920px;transform-origin:540px 800px";
    const cv = document.createElement("canvas"); cv.width = 1080; cv.height = 1920; cont.appendChild(cv); const g = cv.getContext("2d");
    const chip = mk(cont, "chip", "dark 3.mp3");
    const N = 150, r = mulberry(31), PISTAS = [["DRUMS", "#FF9500"], ["808 / BASS", "#FF3B30"], ["GUITAR", "#34C759"], ["MELODY", "#AF52DE"]];
    const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)), mezcla = (a, b, u) => `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], u))).join(",")})`;
    const drums = [], bajo = [], guit = [], melo = [], master = [];
    const fuerza = [1, .3, .55, .3, .95, .3, .5, .7, 1, .3, .55, .3, .95, .45, .7, .6], notas = [0, 28, 47, 75, 103, 122];
    for (let i = 0; i < N; i++) {
      const paso = i / (N / 16), k = Math.floor(paso), pos = (paso - k) * (N / 16);
      drums.push(clamp(fuerza[k % 16] * Math.exp(-pos * .5) + .05 * r(), .04, 1));
      const n = notas.filter((x) => x <= i).pop(); bajo.push(clamp(.92 * Math.exp(-(i - n) / 24) * (.9 + .1 * r()), .05, 1));
      const st = i % 12; guit.push(clamp((.5 + .25 * Math.sin(Math.floor(i / 12) * 2.1)) * Math.exp(-st / 5.5) + .12 * r(), .05, 1));
      melo.push(clamp((i % 50 > 43 ? .08 : .34 + .24 * Math.sin(i * .21) + .14 * Math.sin(i * .53 + 1)) + .07 * r(), .05, 1));
      master.push(clamp(.9 * Math.max(drums[i] * .95, bajo[i] * .85, guit[i] * .65, melo[i] * .6) + .1, .1, 1));
    }
    const formas = [drums, bajo, guit, melo], lbs = PISTAS.map(([n]) => mk(cont, "lb", n));
    const tSep = W(1, 2), Y0 = 800, yk = (k) => 497 + k * 202, a = S[1] - .06, b = S[2] + .14;
    const rr = (x, y, w, h, rad) => { g.beginPath(); g.roundRect(x, y, w, h, rad); };
    frames.push([a, b, (t) => {
      const ent = E.outC(seg(t, a, S[1] + .26)), sal = E.ioC(seg(t, S[2] - .14, S[2] + .12)), mov = Math.sin(Math.PI * seg(t, S[2] - .14, S[2] + .12));
      sc.style.opacity = seg(t, a, S[1] + .1).toFixed(3);
      cont.style.transform = `translateY(${(-sal * 1500).toFixed(1)}px) scale(${(lerp(.3, 1, ent) * (1 + .035 * seg(t, S[1], S[2]))).toFixed(4)})`;
      cont.style.filter = mov > .02 ? `blur(${(mov * 12).toFixed(1)}px)` : "none";
      g.clearRect(0, 0, 1080, 1920);
      const xCab = lerp(120, 960, seg(t, S[1], S[2] + .3));
      let u0 = 0, arriba = 1e9, abajo = 0;
      PISTAS.forEach(([, col], k) => {
        const u = E.outC(seg(t, tSep + k * .03, tSep + .36 + k * .03)), c = hex(col); if (k === 0) u0 = u;
        const cy = lerp(Y0, yk(k), u), h = lerp(240, 180, u), top = cy - h / 2; arriba = Math.min(arriba, top); abajo = Math.max(abajo, top + h);
        rr(90, top, 900, h, 22); g.fillStyle = mezcla([27, 27, 30], [Math.round(c[0] * .22 + 14), Math.round(c[1] * .22 + 14), Math.round(c[2] * .22 + 14)], u); g.fill();
        g.lineWidth = 2; g.strokeStyle = `rgba(255,255,255,${(.14 - .06 * u).toFixed(3)})`; g.stroke();
        if (u > .01) { g.save(); rr(90, top, 900, h, 22); g.clip(); g.globalAlpha = u; g.fillStyle = col; g.fillRect(90, top, 900, 46); g.restore(); }
        const cyOnda = cy + 23 * u, amp = (h / 2 - lerp(22, 40, u));
        for (let i = 0; i < N; i++) {
          const x = 120 + i * 5.6, v = lerp(master[i], formas[k][i], u) * amp;
          g.globalAlpha = x <= xCab ? 1 : .5; g.fillStyle = mezcla([240, 240, 244], [Math.round(lerp(c[0], 255, .25)), Math.round(lerp(c[1], 255, .25)), Math.round(lerp(c[2], 255, .25))], u);
          rr(x, cyOnda - v, 3.6, v * 2, 1.8); g.fill();
        }
        g.globalAlpha = 1;
        lbs[k].style.top = top + "px"; lbs[k].style.opacity = seg(u, .55, 1).toFixed(3);
      });
      g.fillStyle = "#fff"; g.shadowColor = "rgba(255,255,255,.8)"; g.shadowBlur = 14; g.fillRect(xCab - 2, arriba - 14, 4, abajo - arriba + 28); g.shadowBlur = 0;
      chip.style.opacity = (1 - seg(u0, 0, .4)).toFixed(3);
    }]);
  }

  /* ================= 3. Finder: el proyecto no aparece ================= */
  {
    const sc = escena("finderS", 3); mk(sc, "fondo-finder");
    const win = mk(sc, "finder", `<div class="tt">Beats</div><div class="dt"><i style="background:#ee6a5f"></i><i style="background:#f5bd4f"></i><i style="background:#61c454"></i></div><div class="lst"><div class="rows"></div></div><div class="ft">847 items</div>`);
    const NOMBRES = ["dark 3 new.flp", "dark 3 FINAL.flp", "dark 3 (2).flp", "dark 3.mp3", "dark3 v2 old.flp", "untitled 44.flp", "dark 3 FINAL real.flp", "beat 112_final.wav", "dark 3 fix.flp", "new beat (1).flp", "dark 3 bounce.wav", "idea 9 v3.flp"];
    const COL = {flp: "#ff7a00", wav: "#3b82f6", mp3: "#3b82f6"}, rows = win.querySelector(".rows"), ROWH = 78;
    const filas = NOMBRES.map((n, i) => {
      const e = n.split(".").pop(), f = mk(rows, "row" + (i % 2 ? " alt" : ""), `<div class="hl"></div><i class="fic" data-e="${e.toUpperCase()}" style="--c:${COL[e]}"></i><span class="n">${n}</span><span class="s">${(18 + rnd() * 60).toFixed(1)} MB</span>`);
      f.style.top = i * ROWH + "px";
      return {f, hl: f.querySelector(".hl"), dx: (rnd() - .5) * 1500, dy: -700 - rnd() * 900, rot: (rnd() - .5) * 100, d: rnd() * .22};
    });
    const lst = win.querySelector(".lst"), pie = win.querySelector(".ft"); const cur = crearCursor(sc), tv = golpe(W(2, 4), .06), a = S[2] - .14, b = S[3] + .24;
    cur.start = [820, 1420]; cur.path = [[a, S[2] + .08, 420, 600], [S[2] + .10, tv + .02, 600, 900], [tv + .05, tv + .3, 470, 1130]]; cur.vis = [[a, tv + .34]];
    frames.push([a, b, (t) => {
      const ent = E.ioC(seg(t, a, S[2] + .12)), mov = Math.sin(Math.PI * seg(t, a, S[2] + .12));
      sc.style.transform = `translateY(${((1 - ent) * 1500).toFixed(1)}px)`; sc.style.filter = mov > .02 ? `blur(${(mov * 12).toFixed(1)}px)` : "none";
      const scroll = (Math.min(t, tv) - a) * 150; rows.style.transform = `translateY(${(-scroll).toFixed(1)}px)`;
      const p = cur.pos(t), bajo = Math.floor((p.y - 300 - 104 + scroll) / ROWH);
      filas.forEach((x, i) => {
        const on = i === bajo && t < tv; x.hl.style.opacity = on ? .92 : 0; x.f.style.color = on ? "#fff" : "";
        const u = E.inC(seg(t, tv + x.d, tv + x.d + .5));
        x.f.style.transform = u > 0 ? `translate(${(x.dx * u).toFixed(1)}px,${(x.dy * u).toFixed(1)}px) rotate(${(x.rot * u).toFixed(1)}deg)` : ""; x.f.style.opacity = (1 - u * .85).toFixed(3); x.f.style.zIndex = u > 0 ? 3 : "";
      });
      win.style.overflow = lst.style.overflow = t >= tv ? "visible" : ""; pie.textContent = t >= tv + .3 ? "No results" : "847 items";
      const v = E.inC(seg(t, tv + .28, S[3] + .1));
      win.style.transform = `translateX(${pulse(t, tv, 14, 12, 46).toFixed(1)}px) rotate(${(-1.2 + 1.2 * seg(t, a, S[3])).toFixed(2)}deg) scale(${(1.02 - .1 * v).toFixed(4)})`; win.style.opacity = (1 - .6 * v).toFixed(3);
      cur.draw(t);
    }]);
  }

  /* ================= 4. -$2,000: la venta perdida, sobre la caída del beat ================= */
  {
    const sc = escena("rojo", 5);
    const num = KW(sc, "-$2,000", 860, {max: 420}), eti = KW(sc, "EXCLUSIVE DEAL", 740, {max: 150}), tach = mk(sc, "tach");
    eti.el.style.letterSpacing = "-.01em"; eti.measure();
    const tN = golpe(S[3] + .01, .05), tE = tN + .09, t2k = W(3, 3), tT = golpe(W(3, 4), .06), a = S[3] - .07, b = S[4] + .2;
    frames.push([a, b, (t) => {
      ktCheck();
      const R = 1500 * E.outC(seg(t, a, S[3] + .2)), sal = E.ioC(seg(t, S[4] - .1, S[4] + .18));
      sc.style.clipPath = R < 1490 ? `circle(${R.toFixed(0)}px at 540px 900px)` : "none";
      sc.style.transform = `translateY(${(-sal * 1940).toFixed(1)}px)`;
      const dr = (t - S[3]) * 14, sn = slam(t, tN, .14);
      num.put(540 + pulse(t, tN, 30, 13, 52), 900 - dr, {o: sn.o, s: sn.s * (1 + pulse(t, t2k, .07, 9, 24) + pulse(t, tT, .05, 10, 24)), by: sn.b, r: -3});
      const se = slam(t, tE, .12), yE = 900 - num.h * .5 - 96 - dr;
      eti.put(540, yE, {o: se.o, s: se.s, by: se.b, r: -3});
      const ut = E.outC(seg(t, tT, tT + .14));
      tach.style.opacity = t >= tT ? 1 : 0; tach.style.width = (eti.w + 60) + "px";
      tach.style.transform = `translate(${(540 - eti.w / 2 - 30).toFixed(1)}px,${(yE - 7).toFixed(1)}px) rotate(-3deg) translate(0,${(eti.w * .026).toFixed(1)}px) scaleX(${ut.toFixed(3)})`;
    }]);
  }

  /* ================= 5. Chat: no encuentro el proyecto → «got another beat» ================= */
  {
    const sc = escena("chat2", 4), c = crearChat(sc, false);
    const p1 = c.burbuja("ellos", 146, "yo that old <b>dark</b> one 👀"), p2 = c.burbuja("ellos", 256, "how much for<br><b style='color:#ffd84a'>exclusive + trackouts?</b>");
    const mio = c.burbuja("yo", 422, "can't find the project 😓"), dp = c.puntos(536), resp = c.burbuja("ellos", 536, "nvm bro, <b>got another beat</b>"), neg = resp.querySelector("b");
    p1.style.opacity = p2.style.opacity = 1;
    const tM = S[4] + .05, tR = golpe(W(4, 3), .17), a = S[4] - .12, b = S[5] + .22;
    frames.push([a, b, (t) => {
      c.dibBurbuja(mio, t, tM); c.dibPuntos(dp, t, tM + .2, tR); c.dibBurbuja(resp, t, tR);
      neg.style.color = t >= tR + .12 ? "#ff6b61" : "";
      const u = seg(t, S[5] - .08, S[5] + .2), ent = E.outC(seg(t, a, S[4] + .3));
      const cx = kf(t, [[a, 566], [tR - .04, 560], [tR + .22, 522, E.outC], [S[5], 516]]), cy = kf(t, [[a, 700], [tR - .04, 730], [tR + .22, 826, E.outC], [S[5], 840]]);
      const s = kf(t, [[a, 1.08], [tR - .04, 1.11], [tR + .2, 1.20, E.outB], [S[5], 1.24]]) * lerp(1.1, 1, ent) * (1 - .2 * E.inQ(u));
      cam(c.wrap, cx + pulse(t, tR, 10, 13, 44), cy, s, kf(t, [[a, .9], [tR, .5], [tR + .25, -1, E.outC], [S[5], -1.4]]), 540, 860 + 170 * E.inQ(u));
      sc.style.opacity = (1 - u).toFixed(3); sc.style.filter = u > .02 ? `blur(${(u * 10).toFixed(1)}px)` : "none";
    }]);
  }

  /* ================= 6. Audio + proyecto = una portada ================= */
  const AX = 330, FX = 750, DY = 760, CY = 790, DS = 1.15;              // centros de los dos archivos y de la portada
  const tUne0 = golpe(W(5, 7) - .21, .0), tUne = W(5, 7) - .02, tTiro = S[6], tCae = tTiro + .33;
  {
    const sc = escena("arch", 7); const fondo = mk(sc, "fondo-arch");
    const dA = mk(sc, "doc", `<div class="gl onda"></div><div class="ex">MP3</div>`); dA.style.setProperty("--c", "#3b82f6");
    const r = mulberry(5); for (let i = 0; i < 11; i++) { const bar = document.createElement("i"); bar.style.height = (22 + 100 * Math.pow(r(), .6)).toFixed(0) + "px"; dA.querySelector(".onda").appendChild(bar); }
    const hueco = mk(sc, "hueco", "?");
    const dF = mk(sc, "doc", `<div class="gl rejilla"></div><div class="ex">FLP</div>`); dF.style.setProperty("--c", "#ff7a00");
    for (let i = 0; i < 24; i++) { const cel = document.createElement("i"); if ([0, 4, 8, 9, 14, 17, 19, 22].includes(i)) cel.className = "on"; dF.querySelector(".rejilla").appendChild(cel); }
    const nA = mk(sc, "fn", "dark 3.mp3"), nF = mk(sc, "fn", "dark 3.flp");
    const kB = KW(sc, "BEAT", 320, {max: 128}), kM = KW(sc, "+", 90, {max: 128}), kF = KW(sc, "FLP", 250, {max: 128}), pill = mk(sc, "pill", "saved together"), dest = mk(sc, "destello");
    const tA = S[5] + .03, tB = W(5, 1), tH = golpe(W(5, 3), .06), tSin = W(5, 4), tF = W(5, 6), a = S[5] - .08, b = tTiro + .3;
    const poner = (el, x, y, w, h, s, rot, o) => { el.style.opacity = o.toFixed(3); el.style.transform = `translate(${(x - w / 2).toFixed(1)}px,${(y - h / 2).toFixed(1)}px) rotate(${rot.toFixed(2)}deg) scale(${s.toFixed(4)})`; };
    frames.push([a, b, (t) => {
      ktCheck();
      sc.style.opacity = E.outC(seg(t, a, S[5] + .16)).toFixed(3);
      fondo.style.opacity = (1 - seg(t, tTiro, tTiro + .22)).toFixed(3);
      const une = E.inC(seg(t, tUne0, tUne)), hecho = t >= tUne, flota = Math.sin((t - S[5]) * 2.2) * 8, dr = (t - S[5]) * 10;
      const sa = slam(t, tA, .14), sf = slam(t, tF, .13);
      poner(dA, lerp(AX, 540, une), DY + flota - dr, 300, 380, DS * sa.s * (1 - .25 * une), lerp(-5, 10, une), hecho ? 0 : sa.o);
      poner(dF, lerp(FX, 540, une), DY - flota - dr, 300, 380, DS * sf.s * (1 - .25 * une), lerp(5, -10, une), hecho ? 0 : sf.o);
      const uh = E.outB(seg(t, tH, tH + .22)), falta = seg(t, tSin, tSin + .1) * (1 - seg(t, tSin + .25, tF));
      poner(hueco, FX + pulse(t, tSin, 16, 11, 48), DY - flota - dr, 300, 380, DS * (.7 + .3 * uh), 5, t >= tH && t < tF ? 1 : 0);
      hueco.style.borderColor = hueco.style.color = falta > .05 ? `rgba(255,${Math.round(lerp(255, 107, falta))},${Math.round(lerp(255, 97, falta))},.8)` : "";
      nA.style.opacity = (seg(t, tA + .1, tA + .22) * (1 - seg(t, tUne0, tUne0 + .1))).toFixed(3); nA.style.transform = `translate(${AX - 180}px,${(DY + 240 + flota - dr).toFixed(1)}px)`;
      nF.style.opacity = (seg(t, tF + .08, tF + .2) * (1 - seg(t, tUne0, tUne0 + .1))).toFixed(3); nF.style.transform = `translate(${FX - 180}px,${(DY + 240 - flota - dr).toFixed(1)}px)`;
      const fuera = seg(t, tTiro, tTiro + .14), yL = lerp(1150, 1190, E.ioS(seg(t, tUne0, tUne))) - dr - 60 * fuera, sb = slam(t, tB), sk = slam(t, tF), sm = slam(t, tF + .07);
      kB.put(330, yL, {o: sb.o * (1 - fuera), s: sb.s, by: sb.b}); kF.put(752, yL, {o: sk.o * (1 - fuera), s: sk.s, by: sk.b}); kM.put(552, yL, {o: sm.o * (1 - fuera), s: sm.s, by: sm.b});
      const up = E.outB(seg(t, tUne + .04, tUne + .24));
      pill.style.opacity = (t >= tUne + .04 ? 1 - fuera : 0).toFixed(3); pill.style.transform = `translate(${(540 - pill.offsetWidth / 2).toFixed(1)}px,${(1268 - dr - 60 * fuera).toFixed(1)}px) scale(${(.6 + .4 * up).toFixed(3)})`;
      dest.style.opacity = kf(t, [[tUne - .06, 0], [tUne, .95, E.inQ], [tUne + .3, 0, E.outC]]).toFixed(3); dest.style.transform = `scale(${(.3 + 1.1 * seg(t, tUne - .06, tUne + .3)).toFixed(3)})`;
    }]);
  }

  /* ================= 7. Gallery: el beat con su proyecto, cinco estrellas y toda la galería ================= */
  const pageY = (t) => -9 * Math.max(0, t - S[6]);
  let velo = 0;                                               // lo pone el CTA: la Gallery se desenfoca detrás
  {
    const sc = escena("gal", 6), page = mk(sc, "page");
    const bar = mk(page, "bar"); ["All", "trap", "rnb", "drill", "dark", "melodic", "sample", "jerk", "afro", "boombap"].forEach((n, i) => { const s = document.createElement("span"); s.className = "tg" + (i ? "" : " on"); s.textContent = n; bar.appendChild(s); });
    const estrellas = (n) => `<span class="stars">${[0, 1, 2, 3, 4].map((i) => `<svg viewBox="0 0 24 24"${i >= n ? ' class="off"' : ""}><path d="${ESTRELLA}"/></svg>`).join("")}</span>`;
    const chip = (tag) => { const c = TAGC[tag] || "#aaaaaa", h = [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)); return `<span class="chip" style="background:rgba(${h.map((v) => Math.round(v * .26 + 255 * .08 * .74 + 11 * .68)).join(",")},1);color:rgb(${h.map((v) => Math.round(v * .3 + 245 * .7)).join(",")})">${tag}</span>`; };
    const BEATS = [["dark 3", 5, "140 · F#m", ["dark", "trap"], PORTADA], ["Night Bus", 4, "92 · am", ["rnb", "melodic"], "011"], ["Static", 3, "150 · G", ["drill", "dark"], "017"], ["Cold Brew", 4, "86 · Fm", ["lofi", "sample"], "022"], ["Velvet", 5, "104 · Dm", ["rnb", "afro"], "041"], ["Gold Teeth", 3, "142 · C#m", ["trap", "jerk"], "045"],
      ["Blue Hour", 4, "78 · Eb", ["melodic", "sample"], "026"], ["Nylon", 3, "128 · Cm", ["afro", "melodic"], "027"], ["Mirage", 5, "146 · Bb", ["trap", "dark"], "035"], ["Low Tide", 4, "90 · F#m", ["boombap", "sample"], "053"], ["Ember", 3, "160 · G", ["jerk", "drill"], "039"], ["Glass", 4, "98 · am", ["rnb", "dark"], "006"]];
    const cards = BEATS.map(([nombre, n, meta, tags, cover], i) => {
      const c = mk(page, "card", `<div class="cv" style="background-image:url('${cover.includes("/") ? cover : `assets/covers/cover-${cover}.jpg`}')"></div><div class="nm"><span>${nombre}</span><em>···</em></div><div class="ln">${estrellas(n)}<span class="mt">${meta}</span></div><div class="tags">${tags.map(chip).join("")}</div>`);
      c.style.left = 48 + (i % 3) * 340 + "px"; c.style.top = 380 + Math.floor(i / 3) * 478 + "px"; return c;
    });
    const c0 = cards[0], cv0 = c0.querySelector(".cv"), txt0 = [...c0.children].slice(1);
    const scrim = mk(sc, "scrim"), camObj = mk(sc, "cam"), obj = mk(camObj, "obj");
    obj.innerHTML = `<div class="slot"></div><div class="name">dark 3</div><div class="x"></div>
      <div class="rate">${[0, 1, 2, 3, 4].map(() => `<span><svg viewBox="0 0 24 24"><path d="${ESTRELLA}"/></svg></span>`).join("")}</div>
      <div class="fl" style="left:409px">BPM</div><div class="fl" style="left:677px">Key</div><div class="fd" style="left:409px">140</div><div class="fd" style="left:677px">F#m</div>
      <div class="list">${[["MP3", "dark 3.mp3"], ["WAV", "dark 3.wav"], ["Project", "dark 3.flp"]].map(([a, n], k) => `<div class="row" style="top:${18 + k * 123}px"><b>${a}</b><small>${n}</small><u>Replace</u></div>`).join("")}</div>
      <div class="save">Save</div>`;
    const svgs = [...obj.querySelectorAll(".rate svg")], filas = [...obj.querySelectorAll(".row")];
    const camP = mk(stage, ""); camP.id = "camPortada"; const portada = mk(camP, ""); portada.id = "portada"; portada.style.backgroundImage = `url('${PORTADA}')`;
    const ch = document.createElement("canvas"); ch.id = "chispas"; ch.width = 1080; ch.height = 1920; stage.appendChild(ch); const g = ch.getContext("2d");
    const cur = crearCursor(sc);
    const tClic = golpe(W(6, 1), .08), tAmbos = golpe(W(6, 2), .03), tJuntos = golpe(W(6, 3), .03), tK = golpe(W(6, 4), .04), tK1 = tK + .36, a = tUne - .06;
    const EX = (i) => 56 + 409 + 22 + i * 48, EY = 300 + 184 + 26;                    // centro de cada estrella
    const ZOOM = .9, FX = 585, FY = 510, TY = 720;                                    // cámara sobre las estrellas
    cur.start = [900, 1330]; cur.path = [[tCae - .1, tClic - .04, (EX(4) - FX) * (1 + ZOOM) + 540 + 6, (EY - FY) * (1 + ZOOM) + TY + 10], [tClic + .2, tJuntos, 900, 1260]]; cur.clicks = [tClic]; cur.vis = [[tCae - .1, tJuntos + .05]];
    // chispas: nacen de cada estrella al encenderse; la quinta suelta más, con un anillo
    const tE = (i) => tClic + i * .045, P = [];
    for (let i = 0; i < 5; i++) for (let k = 0; k < (i === 4 ? 26 : 8); k++) { const an = rnd() * Math.PI * 2, v = (i === 4 ? 260 : 170) + rnd() * 330; P.push({i, vx: Math.cos(an) * v, vy: Math.sin(an) * v - 90, vida: .42 + rnd() * .4, tam: 8 + rnd() * 16, giro: rnd() * 3, oro: rnd() < .55}); }
    const DEST = [[-150, -84, .02, 46], [120, -96, .1, 58], [300, 26, .17, 40], [-40, 92, .24, 34]];
    const punta = (x, y, r, rot) => { g.save(); g.translate(x, y); g.rotate(rot); g.beginPath(); for (let k = 0; k < 8; k++) { const rad = k % 2 ? r * .34 : r, an = k * Math.PI / 4; g.lineTo(Math.cos(an) * rad, Math.sin(an) * rad); } g.closePath(); g.fill(); g.restore(); };
    frames.push([a, DUR + 1, (t) => {
      const py = pageY(t), k = E.ioC(seg(t, tK, tK1)), abierto = E.outC(seg(t, S[6] + .02, S[6] + .26));
      page.style.transform = `translateY(${py.toFixed(2)}px) scale(${(1 + .02 * seg(t, tK1, DUR)).toFixed(4)})`;
      const bl = 9 * abierto * (1 - k) + 10 * velo; page.style.filter = bl > .2 ? `blur(${bl.toFixed(1)}px)` : "none";
      scrim.style.opacity = (abierto * (1 - k)).toFixed(3);
      // cámara sobre el objeto: se acerca a las estrellas y vuelve para las filas
      const z = kf(t, [[tCae + .02, 0], [tClic - .06, 1, E.ioS], [tAmbos - .04, 1], [tJuntos - .02, 0, E.ioC]]), sC = 1 + ZOOM * z, fx = FX, fy = FY, tx = lerp(fx, 540, z), ty = lerp(fy, TY, z);
      cam(camObj, fx, fy, sC, 0, tx, ty); cam(camP, fx, fy, sC, 0, tx, ty);
      obj.style.opacity = (abierto * (1 - seg(k, 0, .55))).toFixed(3); obj.style.transformOrigin = "200px 200px";
      obj.style.transform = `translate(${(-56 * k).toFixed(1)}px,${((1 - abierto) * 22 + (32 + py) * k).toFixed(1)}px) scale(${(lerp(.96, 1, abierto) * lerp(1, .5, k)).toFixed(4)})`;
      svgs.forEach((s, i) => { const on = t >= tE(i); s.style.opacity = on ? .96 : .18; s.style.transform = `scale(${(1 + (on ? .75 * Math.exp(-(t - tE(i)) * 9) : 0)).toFixed(3)})`; });
      filas.forEach((f, i) => {
        const on = (i === 0 && t >= tAmbos) || (i === 2 && t >= tJuntos), t0 = i === 0 ? tAmbos : tJuntos;
        f.style.background = on ? "rgba(255,255,255,.13)" : ""; f.style.boxShadow = on ? "inset 0 0 0 3px rgba(255,255,255,.34)" : "";
        f.style.opacity = i === 1 && t >= tAmbos ? .4 : 1; f.style.transform = on ? `scale(${(1 + pulse(t, t0, .035, 9, 22)).toFixed(4)})` : "";
      });
      cur.draw(t);
      // la portada: nace de los dos archivos, vuela al objeto y termina en su tarjeta de la Gallery
      const v = E.outC(seg(t, tTiro, tCae)), nace = E.outB(seg(t, tUne, tUne + .2)), arco = Math.sin(Math.PI * seg(t, tTiro, tCae));
      const dr6 = (Math.min(t, tTiro) - S[5]) * 10;
      let x = lerp(540, 256, v), y = lerp(CY - dr6, 500, v) - 150 * arco, tam = lerp(560, 330, E.ioS(seg(t, tTiro, tCae))), rot = lerp(-3, 0, v) - 13 * arco, rad = lerp(36, 53, v);
      if (t >= tK) { x = lerp(256, 200, k); y = lerp(500, 532 + py, k); tam = lerp(330, 304, k); rad = lerp(53, 20, k); }
      const sP = (tam / 560) * (t < tTiro ? .5 + .5 * nace : 1) * (1 + pulse(t, tCae, .05, 12, 30));
      const final = t >= tK1;
      portada.style.opacity = t >= tUne && !final ? 1 : 0; portada.style.borderRadius = (rad / (tam / 560)).toFixed(1) + "px";
      portada.style.transform = `translate(${(x - 280).toFixed(2)}px,${(y - 280).toFixed(2)}px) rotate(${rot.toFixed(2)}deg) scale(${sP.toFixed(4)})`;
      cv0.style.opacity = final ? 1 : 0; txt0.forEach((el) => { el.style.opacity = seg(k, .55, 1).toFixed(3); });
      c0.style.transform = final ? `scale(${(1 + pulse(t, tK1, .03, 10, 24)).toFixed(4)})` : "";
      // chispas (en coordenadas de pantalla: se les aplica la misma cámara)
      g.clearRect(0, 0, 1080, 1920);
      if (t >= tClic && t < tClic + 1.4) {
        const SX = (px) => (px - fx) * sC + tx, SY = (py2) => (py2 - fy) * sC + ty;
        P.forEach((p) => { const dt = t - tE(p.i); if (dt < 0 || dt > p.vida) return; const u = dt / p.vida, fr = 1 - Math.exp(-dt * 5);
          g.globalAlpha = (1 - u) * (1 - u * .3); g.fillStyle = p.oro ? "#ffd84a" : "#ffffff";
          punta(SX(EX(p.i)) + p.vx * fr / 5 * sC, SY(EY) + (p.vy * fr / 5 + 260 * dt * dt) * sC, p.tam * (1 - .5 * u) * sC * .8, p.giro + dt * 4); });
        const dt5 = t - tE(4);
        if (dt5 >= 0 && dt5 < .5) { g.globalAlpha = (1 - dt5 / .5) * .9; g.strokeStyle = "#ffe89a"; g.lineWidth = 7 * (1 - dt5 / .5) + 1; g.beginPath(); g.arc(SX(EX(4)), SY(EY), (24 + 250 * E.outC(dt5 / .5)) * sC * .7, 0, 7); g.stroke(); }
        DEST.forEach(([dx, dy, d, r]) => { const dd = t - tE(4) - d; if (dd < 0 || dd > .5) return; const u = dd / .5; g.globalAlpha = Math.sin(Math.PI * u); g.fillStyle = "#fff"; punta(SX(EX(2) + dx), SY(EY + dy), r * Math.sin(Math.PI * u) * sC, u * 1.2); });
        g.globalAlpha = 1;
      }
    }]);
  }

  /* ================= 8. CTA: Comment GALER ================= */
  {
    const sc = escena("cta", 10), vel = mk(sc, "velo");
    const W1 = KW(sc, "COMMENT", 700), G = KW(sc, "GALER", 640);
    G.el.style.cssText += ";background:#f5f5f5;color:#0c0c0c;text-shadow:none;padding:.16em .3em .2em;border-radius:.42em;box-shadow:0 30px 90px rgba(96,38,160,.55),0 12px 30px rgba(0,0,0,.5)"; G.measure();
    const X = KW(sc, "FREE UNTIL 2027", 660), cupon = mk(sc, "cupon", "I'LL SEND YOU A CODE");
    const campo = mk(sc, "campo", `<div class="yo"></div><div class="tx"></div><div class="po">Post</div>`), tx = campo.querySelector(".tx"), po = campo.querySelector(".po");
    const t1 = W(7, 0), t2 = W(7, 1), tC = W(7, 3), tX = W(7, 9), t27 = golpe(W(7, 10), .08), a = S[7] - .06;
    frames.push([a, DUR + 1, (t) => {
      ktCheck();
      velo = E.outC(seg(t, a, a + .4)); vel.style.opacity = velo.toFixed(3);
      const dr = (t - S[7]) * 7, s1 = slam(t, t1), Y = 590;
      W1.put(540, Y - dr, {o: s1.o, s: s1.s, by: s1.b});
      const q = t >= t2 ? E.outB(seg(t, t2, t2 + .18)) : 0, yG = Y + W1.h * .5 + 34 + G.fs * .61;
      const late = T.golpes.filter((x) => x > tX + .1).reduce((a2, x) => a2 + pulse(t, x, .016, 9, 20), 0);
      G.put(540, yG - dr, {o: t >= t2 ? 1 : 0, s: (.5 + .5 * q) * (1 + pulse(t, t2 + .2, .035, 10, 22) + late), r: lerp(-8, -2.5, q)});
      const yC = yG + G.fs * .61 + 96, uc = E.outB(seg(t, tC, tC + .22));
      cupon.style.opacity = t >= tC ? 1 : 0; cupon.style.transform = `translate(${(540 - cupon.offsetWidth / 2).toFixed(1)}px,${(yC - 46 - dr).toFixed(1)}px) rotate(1.5deg) scale(${(.6 + .4 * uc).toFixed(3)})`;
      const s3 = slam(t, tX); X.put(540, yC + 46 + 78 - dr, {o: s3.o, s: s3.s * (1 + pulse(t, t27, .05, 10, 22)), by: s3.b});
      const uf = E.outC(seg(t, t1 + .05, t1 + .3)), n = clamp(Math.floor((t - t2) / .07) + 1, 0, 5);
      campo.style.opacity = uf.toFixed(3); campo.style.transform = `translateY(${((1 - uf) * 90).toFixed(1)}px)`;
      tx.innerHTML = n > 0 ? `${"galer".slice(0, n)}${Math.floor(t * 2.5) % 2 ? "" : "<i></i>"}` : `<span class="ph">Add a comment…</span>`;
      po.style.opacity = n > 0 ? 1 : .4; po.style.transform = `scale(${(1 + pulse(t, t2 + .42, .16, 9, 24)).toFixed(3)})`;
    }]);
  }

  /* ================= Subtítulos: bloques cortos, la palabra que suena en amarillo ================= */
  {
    const subs = mk(stage, ""); subs.id = "subs";
    const VER = {cant: "can't", "2k": "2K"}, bloques = [];
    T.F.slice(0, 7).forEach((f) => {
      let b = null;
      f.w.forEach(([txt, ini, fin]) => {
        const p = VER[txt.toLowerCase()] || txt, largo = b ? b.w.map((x) => x[0]).join(" ").length + 1 + p.length : 0;
        if (!b || b.w.length >= 3 || largo > 15) { b = {ini, w: []}; bloques.push(b); }
        b.w.push([p, ini, fin]); b.fin = f.fin + .12;
      });
    });
    bloques.forEach((b, i) => { const sig = bloques[i + 1]; if (sig && sig.ini - b.fin < .5) b.fin = Math.max(b.w[b.w.length - 1][2], sig.ini); });
    let actual = -1;
    frames.push([0, DUR + 1, (t) => {
      const i = bloques.findIndex((b) => t >= b.ini - .03 && t < b.fin), fuera = t >= S[7];
      if (i < 0 || fuera) { subs.style.opacity = 0; actual = -1; return; }
      const b = bloques[i];
      if (i !== actual) { subs.innerHTML = `<div class="${b.ini >= W(6, 4) - .05 ? "in caja" : "in"}">${b.w.map((p) => `<span>${p[0]}</span>`).join("")}</div>`; actual = i; }
      subs.style.opacity = 1; subs.style.transform = `scale(${(.86 + .14 * E.outB(seg(t, b.ini - .03, b.ini + .1))).toFixed(3)})`;
      [...subs.firstChild.children].forEach((sp, k) => { const p = b.w[k]; sp.style.color = t >= p[1] - .02 && t < p[2] + .04 ? "#ffd84a" : "#fff"; sp.style.opacity = t >= p[1] - .02 ? 1 : .5; });
    }]);
  }

  /* ================= Reloj ================= */
  const capas = [...stage.querySelectorAll(".sc")], rango = frames.slice(0, capas.length);
  function frame(t) {
    capas.forEach((el, i) => { el.style.display = t >= rango[i][0] && t <= rango[i][1] ? "block" : "none"; });
    frames.forEach(([a, b, fn], i) => { if (i >= capas.length || (t >= a && t <= b)) fn(t); });
  }
  window.__frame = frame;
  window.__timelines = window.__timelines || {};
  const driver = {_t: 0, get t() { return this._t; }, set t(v) { this._t = v; frame(v); }};
  const tl = gsap.timeline({paused: true});
  tl.to(driver, {t: DUR, duration: DUR, ease: "none"});
  window.__timelines.main = tl;
  frame(0);
})();
