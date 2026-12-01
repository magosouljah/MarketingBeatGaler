# protect-music — «If your hard drive died right now, how much music would you lose?» (B-C1-H1)

Video vertical 1080×1920, 30 fps, 16.2 s (486 frames). FL Studio real se congela con un error de archivo corrupto → la cámara retrocede y FL resulta estar en la pantalla de un laptop → laptop nuevo y tambor (lo reemplazable) → los beats caen a un agujero con física → la cámara sube a través de las nubes a la Gallery de BeatGaler, donde bajan las copias → candado → las mismas portadas despegan hacia la rueda → «Comment GALER to store all your beat history online».

Brief: [BRIEF.md](BRIEF.md). Decisiones: [LEARNINGS.md](LEARNINGS.md). Técnicas reutilizadas: [pipeline/video](../../../pipeline/video/TECNICAS.md), rig de la rueda y vuelo por homografía de [old-beats](../old-beats/).

## Cómo se produce

```bash
# inputs/beat_nuevo.mp4 (ver inputs/README.md); la locución ya está en content/assets/voiceovers/B/
python3 tools/prepare.py     # frames de FL, cortes de voz, fuentes, portadas, candado en dos piezas
python3 tools/make_sfx.py    # diseño sonoro sintetizado
bash tools/render.sh         # out/protect-music-B-C1-H1.mp4 y copia con contador de frames
python3 tools/render.py frames /tmp/f 1.3 9.2 12.1       # frames sueltos (segundos)
python3 tools/render.py seg out/tramo.mp4 8.3 10.2       # solo un tramo
```

Filmado con Chrome (Playwright) llamando a `renderT(t)`, función pura del tiempo. Necesita `playwright`, `opencv-contrib-python-headless` 4.x (solo para regenerar los emojis), `numpy`, `scipy`.

## Módulos (`project/js`)

| Archivo | Qué hace |
| --- | --- |
| `timing.js` | Todos los tiempos. `HOOK` es lo intercambiable; el cuerpo cuelga de `HOOK.dur` (`B0`) y el CTA de `C0`. |
| `hook.js` | Escena 1 (H1): frames reales de FL dentro de la pantalla del laptop, congelado en franjas, diálogos de error en cascada, palabras del hook. |
| `world.js` | Lienzo claro con cámara: retroceso desde la pantalla, laptop, tambor, palabras, rejilla de beats, agujero y caída (tabla de física a 240 Hz). |
| `gallery.js` | Barrido hacia arriba entre nubes, Gallery (barra de tags y BeatCards reales), texto, candado, desplazamiento de la rejilla. |
| `fly.js`, `wheel.js`, `cta.js` | Portadas de la Gallery → páginas de la rueda (homografía), rig de wheel/lab-v2 a 1.3×, palabras y tarjeta final en tema oscuro. |

## Tiempos de la v1

| Momento | Segundo | Frame |
| --- | --- | --- |
| Corte de la música y congelado («died») | 0.95 | F28 |
| Error («right») y segundo error («now») | 1.26 / 1.62 | F38 / F49 |
| Cascada de errores («how much music would you lose») | 2.32–3.38 | F70–F101 |
| Retroceso a la pantalla del laptop | 3.91–4.61 | F117–F138 |
| Pantalla nueva («computer») | 4.65 | F139 |
| Tambor («drum») | 5.83 | F175 |
| Aparecen los beats / «NO BACKUP» | 6.89 / 7.21 | F207 / F216 |
| Se abre el agujero («your beats») | 8.33 | F250 |
| Caída («could be gone forever») | 8.79–9.9 | F264–F297 |
| El agujero se cierra | 9.95 | F298 |
| Barrido a la Gallery; vuelve el beat («keep») | 10.11–10.65 / 10.59 | F303–F319 |
| Candado cerrado («cloud») | 12.09 | F363 |
| La líder engancha la rueda (kick + clap) | 12.88 | F386 |
| Tarjeta final («online») | 15.25 | F458 |

## Variantes H2 y H3

Los cortes `B-H2.wav` y `B-H3.wav` ya salen de `prepare.py`. Para cada una: copiar el proyecto, cambiar `HOOK` en `timing.js` y en `tools/mix.py`, y escribir su `hook.js` (la escena 1). Todo lo demás se recoloca solo. B-H3 requiere verificación factual antes de publicar (ver `CUTS.md`).

## Créditos de recursos

Emojis del laptop, el tambor y el candado: [Fluent Emoji 3D](https://github.com/microsoft/fluentui-emoji) de Microsoft, licencia MIT, ampliados ×4 con EDSR. Se eligieron en vez de los de Apple porque los de Apple no tienen licencia de uso.
