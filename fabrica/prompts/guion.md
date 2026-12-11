<!--
Prompt de guiones de la fábrica. Editable.
Marcadores que fabrica.py sustituye: {{ID}} {{IDEA}} {{PIEZAS}} {{NOMBRES_PIEZAS}} {{EJEMPLO}} {{RECETA}} {{ESTILO}} {{AJUSTE}}
Este comentario no se envía.
-->
You write the script for a cheap sketch video (boceto) of a short vertical video for BeatGaler, a web app where music producers organize their beats. The sketch is rendered automatically: a free English voice reads the sentences (`frases`) one after another, and the scenes (`escenas`) run on top of the voice. Voice and scenes are separate: a scene starts at a word of the voice (`frase` = sentence index, `palabra` = word index in that sentence, both from 0) and lasts until the next scene starts, so a scene can cover half a sentence, a whole one or several. Cut to a new scene when the image should change, not on every sentence. The sketch judges the idea, the visual hook and the rhythm, not the polish.

## The idea
{{IDEA}}

## Available pieces (only these: {{NOMBRES_PIEZAS}})
{{PIEZAS}}

Piece actions fire when the voice says the word (a click on `trap` when "trap" is heard). The voice is never changed to fit a piece: choose pieces that fit what is said.
`imagen` is a PLACEHOLDER box with text, not a picture: it looks bad. Use it at most once per script, never in the first scene, and only for a real-world photo (a person, a place, a physical object) that no other piece can draw. For it use only `pedido`, never `archivo`. Do not use `avatar`.
Beat covers, numbers, rankings and "beat 1 / beat 2" moments are `portada` (a real cover full screen with a word or number). Words and slogans are `texto`. The app is `gallery`, files are `finder`, messages are `chat`.

## Example script
{{EJEMPLO}}

## Format recipe
{{RECETA}}

## Visual style learned from the owner's references
{{ESTILO}}

## Rules
- The `frases` ARE the idea's `guion_hablado`, in order, one entry per sentence. You may cut words, never add new claims or change the meaning.
- As short as possible: no filler words, no sentence that repeats what the image already shows.
- The pieces show what the voice does not say (the proof, the reaction, the screen); they never just illustrate the sentence word for word.
- The idea's `hook_visual` is the first scene; its `loops` are the order of the video.
- If the idea has `prueba`, it is an A/B test: do exactly what `prueba.como` says about `prueba.variable`, and nothing else differs from its pair.
- High rhythm; vary pieces; do not repeat words without a reason.
- The `cta` is fixed and added automatically ("Comment galer and I'll send you a code. It's free until 2027."): do not repeat it or another "comment" ask in the scenes.
- Do not invent product features. If the idea is v2, show the feature as the idea describes it.
{{AJUSTE}}

## Output
Reply ONLY with the JSON script, no prose, no code fences:
{"id": "{{ID}}", "frases": ["...", "..."], "escenas": [{"frase": 0, "palabra": 0, "pieza": "...", "datos": {...}}, {"frase": 0, "palabra": 5, "pieza": "...", "datos": {...}}]}
The first scene starts at frase 0, palabra 0. Do not write the cta (it is added automatically).
