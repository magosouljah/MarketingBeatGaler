/* ============ TIEMPOS B-C1-Hx (segundos de video) ============
   Locucion = hook + B-C1 + B-CTA pegados sin silencios (content/assets/voiceovers/B/CUTS.md). Palabras medidas con
   shared/transcription/align_words.py. El HOOK es el modulo intercambiable: el cuerpo cuelga de HOOK.dur (B0).
   Beat = audio de la grabacion de FL (bosque pero jerk, 143 BPM). Suena de 0 a FREEZE, muere, y vuelve en BEAT (escena 4). */
const HOOK = { id: "H1", vo: "B-H1.wav", dur: 3.805,
  FL0: 9.80,                  // segundo del archivo de FL en t=0: el kick de 10.748 cae en "died"
  FREEZE: 0.948,              // "died": la musica se corta y FL se congela
  ERR: 1.26, ERR2: 1.62,      // "right" / "now": aparecen los errores
  CASCADE: [2.32, 2.50, 2.68, 3.12, 3.38],                                   // how / much / music / would you / lose
  WORDS: [[2.32, "HOW MUCH"], [2.68, "MUSIC"], [3.12, "WOULD YOU"], [3.38, "LOSE?"]] };
const RATE = 1.3;             // la rueda corre 1.3x para que el cierre no alargue el video
const T = (function () {
  const B0 = HOOK.dur, C0 = B0 + 8.842, o = { B0, C0 };
  // escena 2: lo reemplazable
  o.PB0 = B0 + 0.10; o.PB1 = B0 + 0.80; o.SLAM = B0 + 0.84;                  // "computer" 4.645
  o.LM0 = B0 + 1.44; o.LM1 = B0 + 1.96;                                      // el laptop se va a su sitio
  o.DRUM = B0 + 2.02; o.DM0 = B0 + 2.50; o.DM1 = B0 + 3.02; o.AGAIN = B0 + 2.50;   // "drum" 5.825, "again" 6.305
  // escena 3: lo irremplazable
  o.ITEMS = B0 + 3.08; o.NOBK = B0 + 3.40; o.HOLE = B0 + 4.52;               // "but without a backup" 7.06, "your beats" 8.33
  o.REL = B0 + 4.98; o.SHUT = B0 + 6.14; o.GONE = B0 + 5.30; o.FOREVER = B0 + 5.57;              // 8.79, 9.105, 9.375
  // escena 4: la proteccion
  o.WHIP0 = B0 + 6.30; o.WHIP1 = B0 + 6.84; o.BEAT = B0 + 6.783;             // 10.105 -> 10.645; el beat vuelve en 10.588 ("keep")
  o.KEEP = B0 + 6.76; o.COPY = B0 + 7.04;
  o.LK0 = B0 + 7.76; o.LKC = B0 + 8.28; o.LKX = B0 + 8.50;                   // candado: entra 11.47, cierra 12.085 ("cloud"), se va 12.30
  // escena 5: CTA
  o.WH = C0 + 0.234;                                                         // 12.881: kick + clap; la lider engancha la rueda
  o.WHEEL0 = 1.22;
  o.W = { COMMENT: C0 + 0.05, GALER: C0 + 0.43, TO: C0 + 1.07, ALL: C0 + 1.46, BEAT: C0 + 1.91 };
  o.END = o.WH + (4.30 - o.WHEEL0) / RATE;                                   // 15.25: tarjeta final ("online" 15.21)
  o.DUR = 16.2;
  return o;
})();
window.T = T; window.HOOK = HOOK; window.RATE = RATE;
