/* texto — palabras grandes que golpean cuando la voz las dice (tipografía cinética de placements).
   datos: {texto: "FIRST TO SEND", alinear: "izquierda"|"centro", fondo: true}
   Cada palabra entra en el instante en que la voz la pronuncia; si no la dice, se reparten. */
PIEZAS.registrar("texto", {
  css: `.pz-texto-fondo{position:absolute;inset:0;background:radial-gradient(ellipse 80% 55% at 50% 45%,rgba(var(--glow),.55) 0%,rgba(10,8,14,1) 70%)}`,
  crear(el, datos, ctx) {
    if (datos.fondo !== false) { const f = document.createElement("div"); f.className = "pz-texto-fondo"; el.appendChild(f); }
    const palabras = String(datos.texto || "").toUpperCase().split(/\s+/).filter(Boolean);
    // Líneas: una palabra por línea si son pocas; de dos en dos si son muchas.
    const lineas = palabras.length <= 4 ? palabras.map((p) => [p]) : palabras.reduce((acc, p, i) => (i % 2 ? acc[acc.length - 1].push(p) : acc.push([p]), acc), []);
    const ancho = 920, izq = datos.alinear === "izquierda";
    const items = lineas.map((l) => KW(el, l.join(" "), ancho, {max: 260}));
    const reparto = ctx.repartir(items.length, .05, Math.max(.1, ctx.dur * .6));
    const tiempos = lineas.map((l, i) => ctx.momento(l[0], reparto[i]));
    const alto = items.reduce((s, w) => s + w.h * 1.08, 0), y0 = 960 - alto / 2;
    return {frame(t) {
      ktCheck();
      let y = y0;
      items.forEach((w, i) => {
        const sl = slam(t, tiempos[i]), x = izq ? 80 + w.w / 2 : 540;
        w.put(x, y + w.h / 2 - t * 6, {o: sl.o, s: sl.s, by: sl.b});
        y += w.h * 1.08;
      });
    }};
  },
});
