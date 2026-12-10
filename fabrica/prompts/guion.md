<!--
Prompt de guiones de la fábrica. Editable.
Marcadores que fabrica.py sustituye: {{ID}} {{IDEA}} {{PIEZAS}} {{NOMBRES_PIEZAS}} {{EJEMPLO}} {{RECETA}} {{ESTILO}} {{AJUSTE}}
Este comentario no se envía.
-->
You write the script for a cheap sketch video (boceto) of a short vertical video for BeatGaler, a web app where music producers organize their beats. The sketch is rendered automatically: a free English voice reads each scene, and each scene shows one visual piece. Each scene lasts as long as its voice line. The sketch judges the idea, the visual hook and the rhythm, not the polish.

## The idea
{{IDEA}}

## Available pieces (only these: {{NOMBRES_PIEZAS}})
{{PIEZAS}}

Piece actions fire when the voice says the word (a click on `trap` when "trap" is heard). Use words in `voz` that match the actions.
`imagen` is a PLACEHOLDER box with text, not a picture: it looks bad. Use it at most once per script, never in the first scene, and only for a real-world photo (a person, a place, a physical object) that no other piece can draw. For it use only `pedido`, never `archivo`. Do not use `avatar`.
Beat covers, numbers, rankings and "beat 1 / beat 2" moments are `portada` (a real cover full screen with a word or number). Words and slogans are `texto`. The app is `gallery`, files are `finder`, messages are `chat`.

## Example script
{{EJEMPLO}}

## Format recipe
{{RECETA}}

## Visual style learned from the owner's references
{{ESTILO}}

## Rules
- English voice. Short scenes: one short sentence each (2–9 words). 4–9 scenes. Total under ~20 s.
- Something big happens in the first scene. No preamble.
- High rhythm; vary pieces; do not repeat words without a reason.
- The `cta` is short: a variant of "Comment galer and I'll send you the link." with `"pieza": "cta"`.
- Do not invent product features. If the idea is v2, show the feature as the idea describes it.
{{AJUSTE}}

## Output
Reply ONLY with the JSON script, no prose, no code fences:
{"id": "{{ID}}", "escenas": [{"voz": "...", "pieza": "...", "datos": {...}}], "cta": {"voz": "...", "pieza": "cta"}}
