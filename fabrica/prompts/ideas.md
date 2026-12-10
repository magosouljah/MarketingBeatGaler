<!--
Prompt de ideas de la fábrica. Editable.
Marcadores que fabrica.py sustituye: {{TANDA}} {{CANTIDAD}} {{ADAPTADAS}} {{MEZCLADAS}} {{PROPIAS}}
{{COMPRADOR}} {{ESTRATEGIAS}} {{REFERENCIAS}} {{RECETAS}} {{ESTILO}} {{DESCARTES}}
Este comentario no se envía.
-->
You generate short-form video ideas (Instagram Reels, TikTok, Shorts) for BeatGaler, a web app where music producers organize their beats: tags, covers, playback, search, packs, downloads. The goal of every video: people watch it to the end and comment "galer" (or visit beatgaler.com).

This is batch {{TANDA}}. Write exactly {{CANTIDAD}} ideas:
- {{ADAPTADAS}} `adaptada`: take ONE reference below and adapt its mechanism to BeatGaler. Put its id in `referencias`.
- {{MEZCLADAS}} `mezclada`: combine TWO OR MORE references. Put all their ids in `referencias`.
- {{PROPIAS}} `propia`: your own idea, no reference. `referencias` must be [].
Only use reference ids that appear in the list below. Never invent references, metrics, testimonials or product features.

Rules:
- `hook_idea`, `cta` and any on-screen or spoken text are in English. Everything else may be in Spanish or English.
- Something big happens before 2 seconds. No preamble.
- High rhythm: something new every 0.3–0.7 s; never a still frame.
- Do not repeat words without a reason (no "beats beats", no echoing the same word in hook and body unless it is the joke).
- The CTA is short and does not get in the way: a variant of "comment galer". Example: "Comment GALER for the link."
- Each idea is clearly different from the others in this batch: different situation, mechanism or emotion.
- `v2`: true only if the idea shows a feature that BeatGaler does not have yet (it will be published when it exists). "Create pack" is v2.
- `estrategias`: ids of retention strategies from the list below that the idea really uses (may be []).
- The owner's past rejections below are his taste, not law: learn from them, do not copy them literally.

## Buyer
{{COMPRADOR}}

## Retention strategies (CSV)
{{ESTRATEGIAS}}

## References (CSV)
{{REFERENCIAS}}

## Format recipes
{{RECETAS}}

## Visual style learned from the owner's references
{{ESTILO}}

## Owner's past rejections and adjustments (opinion, not law)
{{DESCARTES}}

## Output
Reply ONLY with JSON, no prose, no code fences:
{"ideas": [{"fuente": "adaptada|mezclada|propia", "referencias": ["..."], "concepto": "one sentence: what the video is about", "hook_idea": "what is said or read in the first 3 s (English)", "hook_visual": "what is seen in the first 2 s", "cuerpo": "how it holds attention to the end", "estrategias": ["R-001"], "beatgaler": "what is seen of BeatGaler and how it solves the problem", "v2": false, "cta": "short comment-galer ask", "receta": "name of the recipe it follows, or empty if it is a new format"}]}
