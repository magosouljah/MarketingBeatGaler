# Catálogo de piezas

Inventario del 2026-12-09 sobre `content/videos/`. «En biblioteca» = ya hay versión de boceto aquí. Para un video final, partir del archivo de origen.

## En biblioteca

| Pieza | Origen (versión completa) | Estado del origen |
|---|---|---|
| `texto` (palabras que golpean) | `placements/project/js/type.js` (`KW`, `slam`) | aprobado |
| `chat` | `placements/project/js/ig.js`, `ig-close.js`, `css/ig.css` (Story + DM, enlace, respuesta) | aprobado |
| `finder` | `placements/project/js/desk.js` 37–50, 134–155; `add-finder` | aprobado |
| `gallery` | `placements/project/js/desk.js` 80–238 (tags, selección, Quick Pack, link) | aprobado; el Quick Pack es propuesta sin diseño oficial |
| `cta` | `placements/project/js/cta.js` | aprobado |
| `imagen` (B-roll) | nueva | — |
| cursor (`base.js`) | `placements/project/js/cursor.js` | aprobado |

## Candidatas (en proyectos, aún no en la biblioteca)

| Pieza | Origen | Qué muestra | Esfuerzo |
|---|---|---|---|
| Archivo → portada → BeatCard | `placements/desk.js` 51–80, 155–200; `add-finder` | el archivo se convierte en tarjeta real | medio-alto |
| Gallery que llega desde las nubes | `protect-music/project/js/gallery.js` 1–60 | las tarjetas caen en la Gallery | medio |
| Candado | `protect-music/gallery.js` 64–74 | cae abierto, cierra con anillo y destello | bajo |
| Línea de años | `old-beats/project/js/timeline.js` | regla 2022→2027 con notas y flechas | alto |
| Clic derecho → abrir app | `old-beats/timeline.js` 59, 91–108 | menú «Open project» y arranque de FL | medio |
| FL a pantalla completa, arrastrar clip | `old-beats/project/js/fl.js` | capturas reales de FL (no versionadas) | medio |
| FL congelado + errores | `protect-music/project/js/hook.js` | glitch, gris, cascada de errores | medio |
| Portátil que se aleja + agujero negro | `protect-music/project/js/world.js` | los beats caen al agujero | alto |
| Rueda 3D de portadas (rolodex) | `wheel/lab-v2/hyperframes/src/wheel.js` | rueda que se abre en rolodex | bajo-medio |
| Portadas que vuelan a la rueda | `old-beats/js/fly.js`, `protect-music/js/fly.js` | homografía de origen a página | medio |
| Logos a la basura, notas → archivo → nube | `fuck/project/index.html` 101–230 | cinco escenas en un lienzo | alto |
| Disco girando + iris al cierre | `add-finder/project/index.html` 280–290, 526–570 | play, disco, iris | medio-alto |
| Transición de fuego | `llama/project/common.py` `fire()` (Python) | barrido de fuego en el drop | medio |
| 12 composiciones 3D de portadas | `llama/project/bg.py` | anillo, pared, vinilo, abanico… | medio |
| Subtítulos en bloques | `old-beats/project/js/subs.js` | mayúsculas por bloques | bajo |

## Herramientas

| Herramienta | Mejor versión |
|---|---|
| Sincronizar con golpes del beat | `placements/tools/sync.py` |
| Mezcla | `protect-music/tools/mix.py` |
| Efectos de sonido sintetizados | `protect-music/tools/make_sfx.py` |
| Render por fotogramas en Chrome | `protect-music/tools/render.py` |
| Recortes de imágenes | `protect-music/tools/prepare.py` |
| Una versión por canción | `wheel/songs-v1/tools/build.py`, `audio_cuts.py` |
| Comparar fotogramas (QA) | `wheel/lab-v2/tools/frame_iou.py`, `compare_frames.py` |
