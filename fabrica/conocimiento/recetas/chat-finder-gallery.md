# Chat → Finder → Gallery (placements)

**Videos:** [placements](../../../content/videos/placements/) A-C1-H1 (23.4 s, final 2026-11-25, el propietario pidió la versión final; sin scorecard), variantes [h2](../../../content/videos/placements-h2/) y [h3](../../../content/videos/placements-h3/) (sin feedback). **Historial:** feedback textual en `placements/LEARNINGS.md`, traspaso en `pipeline/3-hipotesis-guiones/storyboard/EVIDENCIA.md` y commits `e1adb42`→`3fd9233`. **No hay casos en `learning/cases/`.**

## Estructura
1. Hook (≤3 s): Story de un artista pidiendo beats + pregunta de urgencia («If an artist needs beats ASAP…»).
2. Respuesta del productor en DM; los tres puntitos de «escribiendo» con empuje lento (~1 s).
3. Finder caótico (cientos de archivos `.flp/.als/.wav/.mp3`) → los archivos despegan y caen como portadas en la Gallery.
4. Clic en tag de género y luego de mood (`rnb`, `dark`), selección de 3 tarjetas, pack, copiar link.
5. Vuelta al chat: pegar link, enviar, respuesta «FIRE 🔥» con mini zoom.
6. CTA con voz: «Comment GALER to try it for free».

## El final debe hacer a la primera
- **Story real:** foto del propietario y frase «Send beats», tarjeta arriba pero no pegada al borde (`top ≈ 400 px`); foto de perfil propia.
- **Build-up en el chat:** escribir y enviar rápido, luego ~1 s de puntitos con zoom lento. La regla de «nada quieto 0.8 s» no debe comerse esta espera.
- **Tipografía sin repetir sin motivo:** ASAP una sola vez, naciendo de la palabra del globo; FIRST / TO / SEND / YOURS apiladas abajo a la izquierda, una por golpe de voz. La repetición solo si dice cantidad (HUNDREDS).
- **Iconos reales** `.flp` y `.als` (capturas del propietario en `project/assets/icons/`), recortados en el hueco blanco, a 46 px en la fila.
- **Orden de clics por la voz:** cada clic cae en su palabra («genre», «mood») y en un golpe medido.
- **Chat sin marca de plataforma**, reconocible por convenciones de interfaz.
- **Funciones V2 (Quick Pack) marcadas:** el pack y la hoja del link son propuesta sin diseño aprobado; la idea debe llevar `v2: true`.
- **CTA compacto**, sin huecos entre líneas; GALER cae sobre un 808.
- **Efectos discretos:** clic ~0.40, whoosh ~0.42, voz arriba, beat presente, sin ducking.

## Antes de producir
- Etiquetar las voces por lo que dicen: llegaron dos veces con los nombres cruzados.
- Si la voz no deja tiempo para las acciones, abrir silencios medidos en el cuerpo; no acelerar la voz.
- Variantes: copiar la carpeta, `variant.def.json` y `python tools/sync.py` (solo cambia hook, foto, beat y color).
