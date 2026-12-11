# Fábrica de videos

Operación diaria: **20 ideas → el propietario descarta la basura → bocetos → aprobación → finales → publicar → medir → aprender.**
Objetivo de cada video: que se vea completo y que comenten «galer» (o entren a beatgaler.com). Todo en inglés.
Decisiones de diseño: memoria `decision-fabrica-videos-20261209`. Estilo: [`../pipeline/4-produccion/ESTILO-REFERENCIAS.md`](../pipeline/4-produccion/ESTILO-REFERENCIAS.md).

La fábrica es la capa de operación. Los seis bloques de `pipeline/` siguen guardando el método; la fábrica no pasa por la cadena P→G→H de `pipeline.py`.

## Uso diario

```bash
python fabrica/fabrica.py ideas            # lote de 20 ideas de hoy, sacadas de los reels de Research (Claude por CLI, suscripción) [--fecha F] [--n 20] [--modelo opus]
python fabrica/fabrica.py revisar          # abre la página local de revisión (ideas, bocetos, finales) [--puerto 5170]
python fabrica/fabrica.py bocetos          # guion + boceto de cada idea que siguió (y rehace los «ajustar») [--fecha F] [--solo ID] [--modelo sonnet]
python fabrica/fabrica.py publicar         # copia los finales aprobados a la carpeta del día con su texto [--fecha F]
python fabrica/fabrica.py estado           # cuántas ideas hay en cada etapa
python -m unittest discover -s fabrica/pruebas   # pruebas (sin llamar a Claude ni renderizar)
```

Los finales se hacen desde la página: «Hacer final» (en un boceto aprobado) o «Rehacer final» lanza Claude Code sin supervisión (`claude -p`, Opus) con el encargo de `fabrica.py final <id>` (`datos/lotes/F/finales/<id>.md`; registro en `<id>.log`). La versión anterior del mp4 pasa a `finales/F/anteriores/`.

**Editor de escenas** (bocetos y finales): cada escena es una fila con su voz y su guion visual, editables ahí mismo, con un color del arcoíris (rojo = hook … violeta = cierre) que se repite en la línea de tiempo. Escena con voz y guion visual vacíos = borrada; `+` añade una (guion visual vacío = lo decide la IA; voz vacía = escena muda de 1,5 s). Los cambios se guardan solos como borrador (`guiones/<id>.edicion.json` o `finales/<id>.edicion.json`) hasta pulsar «Rehacer» (`r`): en el boceto la voz del propietario manda palabra por palabra y solo pasan por el modelo ([`prompts/edicion.md`](prompts/edicion.md)) las escenas cuyo guion visual cambió o es nuevo (o todas, si hay comentarios nuevos); el guion anterior queda en `<id>.anterior.json`. En la línea de tiempo: clic = ir, arrastrar = elegir tramo, `c` = comentarlo; los comentarios pendientes salen como pines y los ya aplicados se apagan.

Cierre fijo de todos los videos (`CTA` en `fabrica.py`): «Comment galer and I'll send you a code. It's free until 2027.» (el propietario da los códigos en los comentarios).

Revisión con teclado: `1/2/3` pestañas, `j/k` moverse, `x` basura (pide frase), `s` seguir, `e` ajustar también en ideas, `a` aprobar, `e` ajustar (pide frase), espacio reproduce. «Cerrar lote» anota `seguir` en las ideas no marcadas.
Los prompts son editables: [`prompts/ideas.md`](prompts/ideas.md) y [`prompts/guion.md`](prompts/guion.md) (marcadores `{{...}}`); los usados quedan en `datos/lotes/F/prompts/`.

## Contrato de datos

Todo vive en `fabrica/datos/` (texto, versionado) y los videos en `E:\777\marketing-videos\`.

### Lote de ideas — `datos/lotes/AAAA-MM-DD/ideas.json`

```json
{"fecha": "2026-12-10", "generador": "claude-cli", "ideas": [IDEA, ...]}
```

IDEA:

| campo | qué es |
| --- | --- |
| `id` | `I-AAAAMMDD-NNN` |
| `fuente` | `adaptada` \| `mezclada` \| `propia` |
| `referencias` | ids de los reels de Research de los que sale (p. ej. `2_DdAPkf_MLG0`); vacía si es propia |
| `concepto` | una frase: de qué trata el video |
| `deseo` | qué quiere o teme el comprador (árbol, C3/C4) |
| `hook_idea` | lo que se dice o lee en el primer segundo y medio (inglés) |
| `hook_visual` | lo que se ve en el primer segundo y medio |
| `loops` | 2–4 pasos `{"abre", "cierra"}`: cada cierre abre el siguiente; solo el último cierra |
| `valor` | lo que el último cierre le da y querría guardar o mandar |
| `cuerpo` | cómo mantiene la atención hasta el final |
| `estrategias` | ids de `conocimiento/estrategias-retencion.csv` que usa |
| `beatgaler` | en qué cierre entra BeatGaler y qué resuelve (nunca al abrir) |
| `guion_hablado` | guion hablado completo en inglés, una frase por línea; el boceto lo usa como voz |
| `v2` | `true` si muestra una función aún no publicada (se produce, se publica cuando exista) |
| `cta` | cómo se pide «comment galer» (breve, sin estorbar) |
| `formato` | `hyperframes` (por ahora el único) |
| `receta` | receta de `conocimiento/recetas/` que sigue (nombre del archivo sin `.md`), o vacío si es un formato nuevo |
| `prueba` | solo en pares A/B: `{"pregunta", "variable", "par", "version": "A"\|"B", "como"}`; los dos del par son iguales salvo en la variable |

Cómo se hace un lote: las ideas salen del árbol (`conocimiento/ARBOL.md`), de cómo habla el comprador y de las cadenas de loops de las referencias. Con 20 ideas, 8 son 4 pares A/B sobre la pregunta de `conocimiento/pruebas-activas.json` y 12 son libres. Después, el **revisor** (`prompts/revisor.md`) comprueba la cadena de cada idea: que la apertura se entienda, que cada promesa se cumpla, que cada cierre abra el siguiente, que el cierre final valga la pena, que BeatGaler no aparezca al abrir y que el guion no narre. Lo que falla lo corrige o lo quita (`--sin-revisor` lo salta). Un par al que le falta una versión se quita entero.

### Decisiones — `datos/decisiones.jsonl`

Una línea por decisión del propietario; la última por `(id, etapa)` manda.

```json
{"fecha": "2026-12-10T18:02:00", "id": "I-20261210-007", "etapa": "idea|boceto|final", "veredicto": "descartar|seguir|ajustar|aprobar", "frase": "por qué (opcional salvo al descartar o ajustar)", "momento": {"desde": 2.0, "hasta": 5.5}}
```

- Etapa `idea`: `descartar` (con frase), `seguir` o `ajustar` (con frase: sigue, y el guion del boceto se escribe ya con ese cambio). Lo no marcado al cerrar el lote cuenta como `seguir`.
- Etapa `boceto` y `final`: `aprobar` o `ajustar` (con frase). Un `ajustar` puede llevar `momento` (segundos del video): en la página se marca con `[` y `]` y se comenta con `c`. Cada comentario se guarda aparte; al rehacer el guion o preparar el final, cada uno va con las escenas que caen en ese tramo.
- La frase es la opinión del propietario, no una ley: alimenta al juez de su gusto.

### Guion — `datos/lotes/AAAA-MM-DD/guiones/<id>.json`

Formato de [`../pipeline/4-produccion/boceto/`](../pipeline/4-produccion/boceto/README.md) (escenas con `voz`, `pieza`, `datos`, más `cta`). `id` = id de la idea. Opcionales que deja el editor: `visual` (lo que el propietario pidió ver) y, en una escena sin voz, `segundos`.

### Videos

| etapa | ruta |
| --- | --- |
| boceto | `E:\777\marketing-videos\bocetos\AAAA-MM-DD\<id>.mp4` + `<id>.txt` (guion visual) |
| final | `E:\777\marketing-videos\finales\<fecha del lote>\<id>.mp4` + `<id>.txt` (mismo formato que el del boceto: `GUION VISUAL` numerado y `VOZ` con segundos) |
| publicar | `E:\777\marketing-videos\publicar\AAAA-MM-DD\<id>.mp4` + `<id>.caption.txt` |

### Conocimiento — `conocimiento/`

| archivo | qué es |
| --- | --- |
| `ARBOL.md` | árbol de preguntas: qué sabemos, qué creemos y qué probamos; base de las ideas |
| `pruebas-activas.json` | pregunta del árbol que se prueba con pares A/B: `pares`, `pregunta`, `variable`, `A`, `B` |
| `como-habla.md`, `loops-referencias.md` | cómo habla el comprador; cadenas de loops medidas en reels de referencia |
| `comprador.md` | quién es el comprador y qué le duele |
| `estrategias-retencion.csv` | `id,nombre,descripcion,ejemplo,fuente,exitos,normales,estado` (`R-NNN`; `estado`: `probada` \| `sin_probar`) |
| `research-reels.json` | **fuente de las ideas**: reels de la biblioteca de Research con sus números (lo genera `research.py`; `ideas` lo refresca si tiene más de un día) |
| `referencias.csv` | referencias **visuales** (solo cómo se ve, no qué dice): `id,url,creador,tipo,gusta,nota,analisis`; no entran en las ideas |
| `recetas/` | una receta por formato narrativo (más la base común en su README): lo que el final debe hacer a la primera |
| `creadores.csv` | creadores a vigilar: `usuario,plataforma,nicho,motivo,estado` |

### Jueces — `jueces/`

Preguntas tipadas (`choice` \| `score` \| `noul`) con probabilidades, motor intercambiable (Claude CLI, modelo local de Ollama, Jev). Un juez no filtra nada hasta acertar con resultados reales (`jueces/calibracion/`). Detalle en [`jueces/README.md`](jueces/README.md).

`python fabrica/jueces/jueces.py puntuar <ideas.json>` escribe `datos/lotes/AAAA-MM-DD/puntuaciones.json` (no toca `ideas.json`):
`{"puntuaciones": {id: {juez: {"pieza/pregunta": {opción: p}}}}, "orden": [id, ...], "orden_provisional": bool, "ocultas": [id], "reserva": [id], "coste": {...}}`.
La página de revisión puede usar `orden`; solo debe esconder `ocultas` (vacío mientras ningún juez esté habilitado para filtrar) y enseñar siempre `reserva`.
