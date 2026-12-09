# protect-music — «If your hard drive died right now, how much music would you lose?» (B-C1-H1)

Video vertical 1080×1920, 30 fps, 15.53 s (466 frames, v2). FL Studio real se congela con un error de archivo corrupto → la cámara retrocede y FL resulta estar en la pantalla de un MacBook → MacBook nuevo y carpeta «drum kits» (lo reemplazable) → los beats caen a un agujero con física → la cámara sube a través de las nubes a la Gallery de BeatGaler, donde bajan las copias → candado → las mismas portadas despegan hacia la rueda → «Comment GALER to store all your beat history online».

Brief: [BRIEF.md](BRIEF.md). Decisiones: [LEARNINGS.md](LEARNINGS.md). Técnicas reutilizadas: [pipeline/video](../../../pipeline/4-produccion/video/TECNICAS.md), rig de la rueda y vuelo por homografía de [old-beats](../old-beats/).

## Cómo se produce

```bash
# inputs/beat_nuevo.mp4 (ver inputs/README.md); la locución ya está en content/assets/voiceovers/B/
python3 tools/prepare.py     # frames de FL, cortes de voz, fuentes, portadas, recortes de los iconos
python3 tools/make_sfx.py    # diseño sonoro sintetizado
bash tools/render.sh         # out/protect-music-B-C1-H1.mp4 y copia con contador de frames
python3 tools/render.py frames /tmp/f 1.3 9.2 12.1       # frames sueltos (segundos)
python3 tools/render.py seg out/tramo.mp4 8.3 10.2       # solo un tramo
```

Filmado con Chrome (Playwright) llamando a `renderT(t)`, función pura del tiempo. Necesita `playwright`, `opencv-contrib-python-headless` 4.x (ampliar la carpeta), `numpy`, `scipy`.

## Módulos (`project/js`)

| Archivo | Qué hace |
| --- | --- |
| `timing.js` | Todos los tiempos. `HOOK` es lo intercambiable; el cuerpo cuelga de `HOOK.dur` (`B0`) y el CTA de `C0`. |
| `hook.js` | Escena 1 (H1): frames reales de FL dentro de la pantalla del laptop, congelado en franjas, diálogos de error en cascada, palabras del hook. |
| `world.js` | Lienzo claro con cámara: retroceso desde la pantalla, laptop, tambor, palabras, rejilla de beats, agujero y caída (tabla de física a 240 Hz). |
| `gallery.js` | Barrido hacia arriba entre nubes, Gallery (barra de tags y BeatCards reales), texto, candado, desplazamiento de la rejilla. |
| `fly.js`, `wheel.js`, `cta.js` | Portadas de la Gallery → páginas de la rueda (homografía), rig de wheel/lab-v2 a 1.3×, palabras y tarjeta final en tema oscuro. |

## Tiempos de la v2

| Momento | Segundo | Frame |
| --- | --- | --- |
| «IF YOUR / HARD DRIVE / DIED / RIGHT NOW» | 0.04–1.26 | F1–F38 |
| Corte de la música y congelado («died») | 0.95 | F28 |
| Errores («right» / «now») y cascada | 1.26 / 1.62 / 2.16–3.22 | F38 / F49 / F65–F97 |
| Retroceso a la pantalla del MacBook | 3.71–4.39 | F111–F132 |
| Pantalla nueva («computer») | 4.49 | F135 |
| Carpeta «drum kits» («drum») | 5.67 | F170 |
| Aparecen los beats / «NO BACKUP» | 6.37 / 6.76 | F191 / F203 |
| Se abre el agujero («your beats») | 7.91 | F237 |
| Caída y cierre del agujero | 8.35–9.49 | F250–F285 |
| Barrido a la Gallery; vuelve el beat («keep») | 9.61–10.13 / 9.94 | F288–F304 |
| Candado cerrado («cloud») | 11.44 | F343 |
| La líder engancha la rueda (kick + clap) | 12.24 | F367 |
| Tarjeta final («online») | 14.61 | F438 |

## Variantes H2 y H3

Los cortes `B-H2.wav` y `B-H3.wav` ya salen de `prepare.py`. Para cada una: copiar el proyecto, cambiar `HOOK` en `timing.js` y en `tools/mix.py`, y escribir su `hook.js` (la escena 1). Todo lo demás se recoloca solo. B-H3 requiere verificación factual antes de publicar (ver `CUTS.md`).

## Iconos

Desde la v2 el MacBook, la carpeta y los candados son recortes de capturas que mandó el propietario (página developer.apple.com/macos, app Archivos y emojis 🔓🔒). Van en `inputs/` y `project/assets/apple/`, fuera de Git. Son material de Apple sin licencia para uso promocional; el propietario lo decidió así después de avisarle. El candado se muestra a su tamaño de captura (no ampliar: lo pidió). La carpeta se amplía ×4 con EDSR.
