# Fábrica de videos

Operación diaria: **20 ideas → el propietario descarta la basura → bocetos → aprobación → finales → publicar → medir → aprender.**
Objetivo de cada video: que se vea completo y que comenten «galer» (o entren a beatgaler.com). Todo en inglés.
Decisiones de diseño: memoria `decision-fabrica-videos-20261209`. Estilo: [`../pipeline/4-produccion/ESTILO-REFERENCIAS.md`](../pipeline/4-produccion/ESTILO-REFERENCIAS.md).

La fábrica es la capa de operación. Los seis bloques de `pipeline/` siguen guardando el método; la fábrica no pasa por la cadena P→G→H de `pipeline.py`.

## Uso diario

```bash
python fabrica/fabrica.py ideas            # lote de 20 ideas de hoy, sacadas de los reels de Research (Claude por CLI, suscripción) [--fecha F] [--n 20] [--modelo comparar|fable|opus|sonnet]
python fabrica/fabrica.py revisar          # abre la página local de revisión (ideas, bocetos, finales) [--puerto 5170]
python fabrica/fabrica.py bocetos          # guion + boceto de cada idea que siguió (y rehace los «ajustar») [--fecha F] [--solo ID] [--modelo comparar|fable|opus|sonnet]
python fabrica/fabrica.py publicar         # copia los finales aprobados a la carpeta del día con su texto [--fecha F]
python fabrica/fabrica.py estado           # cuántas ideas hay en cada etapa
python fabrica/fabrica.py modelos          # qué modelo lo hace mejor (ideas que siguieron, bocetos aprobados, a la primera, ajustes)
python -m unittest discover -s fabrica/pruebas   # pruebas (sin llamar a Claude ni renderizar)
```

**Flujo en la página:** Ideas → Bocetos → (aprobar) → Finales → (aprobar) → publicar. Un boceto aprobado sale de Bocetos y espera en Finales como «boceto aprobado, falta el final» con «Hacer final» (`r`) o «Devolver a Bocetos» (`e`, pide qué cambiar). Cada tarjeta dice en qué punto está y qué toca: por revisar, cambios o comentarios sin rehacer, rehaciéndose / haciendo el final (desde qué hora, cuánto lleva y, en el final, pasos dados y el último), falló (con el motivo) o aprobado. Arriba, la barra de trabajos enseña lo que está en marcha en cualquier lote («Nada en marcha» si no hay nada); clic = ir a la tarjeta. Los trabajos viven en la memoria del servidor: reiniciarlo corta los que estén en marcha.

Los finales lanzan Claude Code sin supervisión (`claude -p`, Fable 5.2, salida `stream-json` para seguir sus pasos) con el encargo de `fabrica.py final <id>` (`datos/lotes/F/finales/<id>.md`; registro en `<id>.log`). La versión anterior del mp4 pasa a `finales/F/anteriores/`. El encargo obliga a usar `content/assets/` y a guardar cada animación nueva como pieza reutilizable en [`content/animaciones/`](../content/animaciones/README.md).

**Biblioteca** (pestaña `l`): animaciones guardadas (con su muestra y el catálogo de las «por extraer»), assets de `content/assets/` por carpeta (ver, oír; soltar archivos = subirlos a la carpeta escrita; nunca pisa uno existente) y referencias visuales (`conocimiento/referencias.csv`; enlace o video propio, que se guarda en `marketing-videos/referencias-visuales/<hoy>/videos/`, fuera de Git).

**Modelos a ciegas.** Por defecto (`--modelo comparar`) las ideas se reparten entre Fable 5.2, Opus 5.5 y Sonnet 5.5 (7/7/6; pares A/B 2/1/1), cada uno revisa las suyas y el lote se baraja; el guion de cada idea lo escribe un modelo por turno, y sus ajustes, el mismo. La página no dice quién hizo qué; `fabrica.py modelos` lo cuenta con lo que elige el propietario. Los finales, siempre Fable 5.2.

**Editor** (bocetos y finales), dos bloques: **Escenas** (lo que se ve) y **Voz** (lo que se dice), porque una escena no es una frase. Cada escena empieza en una palabra de la voz (clic en la palabra = cortar ahí) y dura hasta la siguiente; su color del arcoíris (rojo = hook … violeta = cierre) se repite en la voz y en la línea de tiempo. Guion visual y frases editables ahí mismo; `✕` borra, `+` añade (guion visual vacío = lo decide la IA). Velocidad de la voz 1,0–1,4x. La línea de tiempo dibuja el borrador (lo que se mueve o recorta se ve al arrastrar, con la duración nueva arriba a la derecha), en dos carriles: escenas y voz. Clic = ir; arrastrar en vacío = elegir tramo y `c` = comentarlo; **arrastrar una frase = moverla** (los audios no se cortan: se corren, y lo de después va con ella; no se monta sobre la anterior); **arrastrar el borde de una escena = recortarla o alargarla**: lo de después se corre hacia atrás tanto como deja el silencio, y si la voz sigue sonando pasa por debajo de la escena siguiente (con Alt solo se mueve el corte). Los comentarios pendientes salen como pines y los aplicados se apagan. Los cambios se guardan solos como borrador (`guiones/<id>.edicion.json` o `finales/<id>.edicion.json`) hasta pulsar «Rehacer» (`r`): en el boceto la voz y los recortes del propietario mandan y solo pasan por el modelo ([`prompts/edicion.md`](prompts/edicion.md)) las escenas cuyo guion visual cambió o que son nuevas (o todas, si hay comentarios nuevos); el guion anterior queda en `<id>.anterior.json`. Mover y recortar solo tiempos no llama al modelo; al rehacer, el boceto conserva su beat. Los tiempos exactos salen de `<id>.tiempos.json` (sin él se estiman).

**En vivo** (bocetos): «En vivo» dibuja el borrador al momento con la misma plantilla del boceto (`/vivo/<id>/index.html`), sin rehacer: piezas del último render (`pipeline/4-produccion/boceto/.cache/trabajo/<id>/`), voz de cada frase y beat a su hora. Una frase con texto o velocidad cambiados pide su voz al servidor (`POST /api/voz`, la misma voz de edge-tts; queda en `.cache/vivo/`), así que sus tiempos son exactos antes de rehacer. Una escena con guion visual nuevo o cambiado sale como texto hasta «Rehacer» (la pieza la elige la IA). «Video hecho» enseña el mp4. Con borrador, la tarjeta abre en vivo.

**Duración (regla fija):** lo más corto posible; los audios no traen silencio propio (cada voz se recorta a su sonido, `voz.recorte`; entre frases, 0,2 s o la pausa del editor); el final corta cada escena pegada a la voz, la voz va a 1,15–1,2x y los recortes del propietario son el máximo.

Cierre fijo de todos los videos (`CTA` en `fabrica.py`): «Comment galer and I'll send you a code. It's free until 2027.» (el propietario da los códigos en los comentarios).

Revisión con teclado: `i/b/f/l` pestañas, `j/k` moverse, `x` basura (pide frase), `s` seguir, `e` ajustar también en ideas, `a` aprobar, `e` ajustar (pide frase), espacio reproduce. «Cerrar lote» anota `seguir` en las ideas no marcadas.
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

Voz y escenas por separado (formato del [boceto](../pipeline/4-produccion/boceto/README.md)):

```json
{"id": "I-…", "frases": ["texto", {"texto": "…", "pausa": 0.0}, {"texto": "", "segundos": 1.5}], "escenas": [{"frase": 0, "palabra": 0, "pieza": "…", "datos": {}, "visual": "…"}, {"frase": 1, "palabra": 3, "desfase": -0.4, "pieza": "…"}], "cta": {…}, "velocidad": "+20%", "modelo": "opus"}
```

Una escena empieza en la palabra `palabra` de la frase `frase` (más `desfase` segundos, si lo trae) y dura hasta la siguiente; la primera, en (0, 0). Una frase puede ser `{"texto", "pausa"}`: segundos de silencio antes de ella (así se mueve el audio sin cortarlo); el `cta` admite también `pausa` y `desfase`. Opcionales: `visual` (lo que el propietario pidió ver), `velocidad`, `modelo` (quién la escribió). El formato viejo (cada escena con su `voz`) se sigue leyendo.

### Videos

| etapa | ruta |
| --- | --- |
| boceto | `E:\777\marketing-videos\bocetos\AAAA-MM-DD\<id>.mp4` + `<id>.txt` (guion visual y `VOZ` con segundos) + `<id>.tiempos.json` (inicio y fin de cada frase, palabra y escena) |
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
