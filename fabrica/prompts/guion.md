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
For `imagen` use only `pedido` (a description of the missing image), never `archivo`. Do not use `avatar`.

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
