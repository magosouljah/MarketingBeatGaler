<!--
Prompt del editor de escenas: convierte el guion editado por el propietario en piezas del boceto. Editable.
Marcadores que fabrica.py sustituye: {{IDEA}} {{PIEZAS}} {{NOMBRES_PIEZAS}} {{ESTILO}} {{ESCENAS}} {{COMENTARIOS}}
Este comentario no se envía.
-->
The owner edited the script of a sketch video (boceto) for BeatGaler, a web app where music producers organize their beats. Each scene has a voice line (`voz`) and what is seen (`visual`, written by the owner in Spanish). You choose the visual piece that renders each scene.

## The idea
{{IDEA}}

## Available pieces (only these: {{NOMBRES_PIEZAS}})
{{PIEZAS}}

Piece actions fire when the voice says the word. `imagen` is a PLACEHOLDER box with text, not a picture: use it only when the owner asks for a real-world image (a person, a place, an object) that no other piece can draw, with only `pedido` (a short description of that image). Beat covers and numbers are `portada`, words are `texto`, the app is `gallery`, files are `finder`, messages are `chat`.

## Visual style learned from the owner's references
{{ESTILO}}

## Scenes, in order
{{ESCENAS}}

- `voz` is final. Never change it. An empty `voz` is a silent scene (image only).
- `visual` is what the owner wants on screen: follow it as closely as the pieces allow. If it is empty, invent what is seen: it shows what the voice does not say (the proof, the reaction, the screen), never the sentence word for word.
- `actual` is the piece the scene has now. A scene with `cambiar: false` keeps `actual` unless a comment below asks to change it.
- Vary pieces; do not put the same piece in a row without a reason.

## Owner comments not applied yet (about what is seen; the voice is already decided by the owner)
{{COMENTARIOS}}

## Output
Reply ONLY with JSON, no prose, no code fences, one entry per scene above:
{"escenas": [{"indice": 0, "pieza": "...", "datos": {...}}]}
