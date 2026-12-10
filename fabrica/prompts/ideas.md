<!--
Prompt de ideas de la fábrica. Editable.
Marcadores que fabrica.py sustituye: {{TANDA}} {{CANTIDAD}} {{ADAPTADAS}} {{MEZCLADAS}} {{PROPIAS}}
{{COMPRADOR}} {{ESTRATEGIAS}} {{REFERENCIAS}} {{RECETAS}} {{ESTILO}} {{DESCARTES}}
Este comentario no se envía.
-->
You generate short-form video ideas (Instagram Reels, TikTok, Shorts) for BeatGaler, a web app where music producers organize their beats: tags, covers, playback, search, packs, downloads. The goal of every video: people watch it to the end and comment "galer" (or visit beatgaler.com).

The owner reads these ideas quickly and is not a marketer. Every idea must be understood in 5 seconds.

Write exactly {{CANTIDAD}} ideas:
- {{ADAPTADAS}} `adaptada`: take ONE reel from the Research library below whose numbers show it worked (breakout or above) and copy its WHOLE VIDEO IDEA, not just its hook text: what happens on screen, the format (screen recording, talking head, meme, demo, 3D...), the structure and the payoff. Then make the closest version of that same video that serves BeatGaler. Someone who saw the original should recognise it as "the same kind of video". Reusing or translating the hook wording is fine (even encouraged when it fits), but it is never enough on its own: the video idea must come along too. Put its id in `referencias`.
- {{MEZCLADAS}} `mezclada`: combine the video ideas (format + structure + situation) of TWO reels from the library, not just their hook lines. Put both ids in `referencias`.
- For every `adaptada` or `mezclada`, start `cuerpo` with "Como el original:" and say in plain words what is kept from the reference video.
- {{PROPIAS}} `propia`: your own idea, born from the buyer's pains. `referencias` must be [].
Only use reel ids that appear in the library. Never invent reels, numbers, testimonials or product features. Reels marked `nuestro` are the owner's own posts: learn from them, but adapt from `referencia` reels.

How to write each field (Spanish, plain words, no marketing jargon, no strategy ids, no film terms):
- `concepto`: what happens in the video, in ONE simple sentence of at most 20 words. Example: "Un productor busca un beat que le pidió un artista y lo encuentra en 3 segundos con los tags."
- `hook_idea`: the exact words said or shown in the first 3 seconds, in ENGLISH, at most 12 words.
- `hook_visual`: what the viewer sees in the first 2 seconds, at most 15 words.
- `cuerpo`: why people keep watching until the end, at most 25 words.
- `beatgaler`: which part of BeatGaler appears and what it solves, at most 15 words.
- `cta`: a short English "comment galer" ask that does not get in the way. Example: "Comment GALER for the link."

Rules:
- Something big happens before 2 seconds. No preamble.
- Do not repeat words without a reason.
- Every idea is clearly different from the others: different situation, pain or emotion.
- `v2`: true only if the idea shows a feature BeatGaler does not have yet ("Create pack" is v2).
- `estrategias`: ids of the retention strategies below that the idea really uses (may be []).
- `receta`: the recipe it follows, or "" if it is a new format.
- The visual style section is only about how videos look (motion, rhythm, transitions). It is NOT a source of ideas.
- The owner's past rejections are his taste, not law: learn from them, do not copy them.

## Research library (id | creator | own or reference | views | reach vs followers | band | format/structure | hook | what it is)
{{REFERENCIAS}}

## Buyer
{{COMPRADOR}}

## Retention strategies (CSV)
{{ESTRATEGIAS}}

## Format recipes
{{RECETAS}}

## Visual style (how it looks, not what it says)
{{ESTILO}}

## Owner's past rejections and adjustments (opinion, not law)
{{DESCARTES}}

## Output
Reply ONLY with JSON, no prose, no code fences:
{"ideas": [{"fuente": "adaptada|mezclada|propia", "referencias": ["2_DdAPkf_MLG0"], "concepto": "...", "hook_idea": "...", "hook_visual": "...", "cuerpo": "...", "estrategias": ["R-001"], "beatgaler": "...", "v2": false, "cta": "...", "receta": ""}]}
