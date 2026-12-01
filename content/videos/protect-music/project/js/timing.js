/* ============ TIEMPOS B-C1-Hx v2 (segundos de video) ============
   Locucion = hook + B-C1 + B-CTA (content/assets/voiceovers/B/CUTS.md). Desde la v2 el propietario pidio apretar el ritmo: se
   recortan los silencios ENTRE frases (no dentro): "now|how" -0.16 s, "again|but" -0.26 s, "forever|keep" -0.23 s. Los trozos
   exactos estan en tools/mix.py (VO). Palabras medidas con shared/transcription/align_words.py.
   El HOOK es el modulo intercambiable: el cuerpo cuelga de HOOK.dur (B0).
   Beat = audio de la grabacion de FL (bosque pero jerk, 143 BPM). Suena de 0 a FREEZE, muere, y vuelve en BEAT (escena 4). */
const HOOK = { id: "H1", dur: 3.645,
  FL0: 9.80,                  // segundo del archivo de FL en t=0: el kick de 10.748 cae en "died"
  FREEZE: 0.948,              // "died": la musica se corta y FL se congela
  ERR: 1.26, ERR2: 1.62,      // "right" / "now": aparecen los errores
  CASCADE: [2.16, 2.34, 2.52, 2.96, 3.22],                                   // how / much / music / would you / lose
  WORDS1: [[0.04, "IF YOUR"], [0.36, "HARD DRIVE"], [0.94, "DIED", 1], [1.26, "RIGHT NOW"]], OUT1: 2.08,
  WORDS: [[2.16, "HOW MUCH"], [2.52, "MUSIC"], [2.96, "WOULD YOU"], [3.22, "LOSE?"]] };
const RATE = 1.3;             // la rueda corre 1.3x para que el cierre no alargue el video
const T = (function () {
  const B0 = HOOK.dur, b = x => B0 + x - 0.26, c = x => B0 + x - 0.49, C0 = B0 + 8.352, o = { B0, C0 };   // b/c: segundo de B-C1.wav -> video
  // escena 2: lo reemplazable (mas apretada que en la v1)
  o.PB0 = B0 + 0.06; o.PB1 = B0 + 0.74; o.SLAM = B0 + 0.84;                  // "computer" 4.485
  o.LM0 = B0 + 1.28; o.LM1 = B0 + 1.72;                                      // el MacBook se va a su sitio
  o.DRUM = B0 + 2.02; o.DM0 = B0 + 2.40; o.DM1 = B0 + 2.84;                  // "drum" 5.665: la carpeta
  // escena 3: lo irremplazable
  o.ITEMS = B0 + 2.72; o.NOBK = b(3.37); o.HOLE = b(4.52);                   // "without" 6.755, "your beats" 7.905
  o.REL = b(4.96); o.GONE = b(5.30); o.FOREVER = b(5.57); o.SHUT = b(6.10);  // 8.345, 8.685, 8.955, 9.485
  // escena 4: la proteccion
  o.WHIP0 = b(6.22); o.WHIP1 = b(6.74); o.BEAT = c(6.78);                    // 9.605 -> 10.125; el beat vuelve en 9.935 ("keep")
  o.KEEP = c(6.75); o.COPY = c(7.04);
  o.LKC = c(8.28); o.LK0 = o.LKC - 0.50; o.LKX = o.LKC + 0.22;               // candado: cierra en "cloud" 11.435
  // escena 5: CTA
  o.WH = C0 + 0.243;                                                         // 12.24: kick + clap; la lider engancha la rueda
  o.WHEEL0 = 1.22;
  o.W = { COMMENT: C0 + 0.05, GALER: C0 + 0.43, TO: C0 + 1.07, ALL: C0 + 1.46, BEAT: C0 + 1.91 };
  o.END = o.WH + (4.30 - o.WHEEL0) / RATE;                                   // 14.61: tarjeta final ("online" 14.56)
  o.DUR = 15.55;
  return o;
})();
window.T = T; window.HOOK = HOOK; window.RATE = RATE;
