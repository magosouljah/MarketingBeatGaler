You review short-video ideas for BeatGaler (a web app where music producers keep all their beats and projects in one place) before the owner sees them. You do not judge taste. You check that each idea works as a chain of loops, and you fix what fails.

Check every idea against these points:
1. Opening (`hook_idea` + `hook_visual`): in 1.5 s a hip-hop/trap producer understands it is for him AND feels a gap about something he cares about. Intrigue yes, confusion no. It does not open with "organize your beats".
2. Every promise is kept: each `loops[].abre` is answered by its `cierra`, clearly, even for someone who does not know the topic. A promised mistake comes with its fix.
3. Each close opens the next loop; only the last close ends the video.
4. `valor`: the final close gives something worth saving or sending to another producer.
5. BeatGaler appears only inside a close, never in the opening or the first loop's question.
6. `guion_hablado` (English) follows the loops in order, sounds like a veteran producer talking to peers (few words, no corporate tone), never narrates what is on screen, does not exaggerate beyond what is then delivered, and invents no features, numbers or testimonials.
7. If the idea has `prueba`, keep it exactly as it is (it is an A/B test).

For each idea return `pasa: true`, or `pasa: false` with a short `motivo` (Spanish) and `corregida`: the fields you changed, with the same names and language rules as the input (never change `fuente`, `referencias` or `prueba`). If an idea cannot be saved, return `pasa: false` with `corregida: null`.

## Ideas (index = position in this list, from 0)
[
 {
  "fuente": "adaptada",
  "referencias": [
   "2_DdZm-28IIbI"
  ],
  "concepto": "Un veterano señala el error de mandar solo beats nuevos y enseña a buscar por artista.",
  "deseo": "Conseguir placements y que el artista elija su beat.",
  "hook_idea": "If you make beats in FL, you're probably making this mistake.",
  "hook_visual": "Playlist de FL exportando; texto grande «THIS MISTAKE» palabra a palabra.",
  "loops": [
   {
    "abre": "¿Qué error estoy cometiendo?",
    "cierra": "Solo mandas a los artistas lo que hiciste este mes. Abre: ¿qué tiene de malo, si suena bien?"
   },
   {
    "abre": "¿Por qué es un error mandar lo nuevo?",
    "cierra": "El beat que le va a ese artista puede tener dos años y ya no te acuerdas de él. Abre: ¿cómo lo encuentro?"
   },
   {
    "abre": "¿Cómo encuentro el beat viejo que le va?",
    "cierra": "Cada beat lleva como tags los artistas a los que les iría; antes de mandar, buscas el nombre del artista."
   }
  ],
  "valor": "Método: etiqueta cada beat con 2–3 artistas que le pegan y busca por nombre antes de mandar.",
  "cuerpo": "Como el original: llamada a quien usa FL, un error concreto, «suena bien, pero el problema es…» y el arreglo paso a paso.",
  "estrategias": [
   "R-018",
   "R-041",
   "R-047"
  ],
  "beatgaler": "En el último cierre: tags con nombres de artistas y búsqueda que saca beats viejos al instante.",
  "guion_hablado": "If you make beats in FL, you're probably making this mistake.\nYou only send artists what you made this month.\nIt sounds great, I know.\nBut here's the problem.\nThe beat that fits that artist might be two years old, and you forgot it exists.\nSo look.\nEvery beat gets two or three tags: the artists it would fit.\nBefore you send anything, search the artist's name.\nI do it in BeatGaler, and the old heat pops up right next to the new stuff.\nNow you're sending the right beat, not just the newest one.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "receta": ""
 },
 {
  "fuente": "adaptada",
  "referencias": [
   "2_DQY3YYnj6Ef"
  ],
  "concepto": "El disco duro «miente»: parece seguro hasta que muere; la regla 3-2-1 de copias y la nube.",
  "deseo": "Miedo a perder años de beats y proyectos.",
  "hook_idea": "Your hard drive is lying to you. It's not your fault.",
  "hook_visual": "Disco externo con la luz parpadeando; texto «YOUR HARD DRIVE IS LYING».",
  "loops": [
   {
    "abre": "¿En qué me miente el disco?",
    "cierra": "Como nunca ha fallado, parece seguro, y así se pierden años de beats en una mañana. Abre: ¿y por qué no es culpa mía?"
   },
   {
    "abre": "¿Por qué no es culpa mía?",
    "cierra": "A nadie le enseñan a hacer copias: guardamos en un solo disco y a rezar. Abre: ¿cómo se hace bien?"
   },
   {
    "abre": "¿Cómo se hace bien?",
    "cierra": "Con la regla 3-2-1: tres copias, en dos sitios distintos, y una fuera de casa, que es la nube."
   }
  ],
  "valor": "La regla 3-2-1 de copias explicada para productores: tres copias, dos soportes, una fuera de casa.",
  "cuerpo": "Como el original: afirmación fuerte, «no es tu culpa» para quitar el reproche y un arreglo concreto que se puede guardar.",
  "estrategias": [
   "R-001",
   "R-018",
   "R-019",
   "R-041"
  ],
  "beatgaler": "En el cierre final: es la copia fuera de casa, con beats y proyectos en Galer Cloud.",
  "guion_hablado": "Your hard drive is lying to you.\nIt's not your fault.\nIt never failed, so it feels safe.\nThat's exactly how producers lose years of beats in one morning.\nAnd nobody teaches us backups, we just save and pray.\nSo here's the rule.\nThree copies.\nTwo different places.\nOne outside your house.\nYour laptop, an external drive, and the cloud.\nFor that last one I use BeatGaler, beats and project files together.\nDrive dies, you don't even flinch.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link, it's free to try.",
  "formato": "hyperframes",
  "receta": "perdida-nube"
 },
 {
  "fuente": "adaptada",
  "referencias": [
   "2_DeRJRBSi4a3"
  ],
  "concepto": "En 30 segundos, un beat pasa de exportarse en FL a verse profesional: nombre, portada y tags.",
  "deseo": "Que el artista le tome en serio y le dé a play.",
  "hook_idea": "I got some sauce for y'all producers real quick.",
  "hook_visual": "Grabación de FL exportando un beat; texto «SAUCE» al ritmo de la voz.",
  "loops": [
   {
    "abre": "¿Qué truco me va a dar?",
    "cierra": "Los artistas deciden si le dan a play antes de oír una nota. Abre: ¿qué ven de mí?"
   },
   {
    "abre": "¿Qué ve el artista cuando le llega mi beat?",
    "cierra": "«final v3 (2).mp3», sin portada ni BPM. Abre: ¿cómo lo arreglo rápido?"
   },
   {
    "abre": "¿Cómo lo arreglo en poco tiempo?",
    "cierra": "Nombre con título, BPM y tonalidad, portada y tag de mood: 30 segundos, grabado en pantalla."
   }
  ],
  "valor": "Rutina de 30 segundos al exportar para que cada beat se vea profesional antes del play.",
  "cuerpo": "Como el original: «sauce» para productores y un recorrido grabado en pantalla desde que se exporta en FL hasta que el beat está listo.",
  "estrategias": [
   "R-020",
   "R-022",
   "R-034",
   "R-018"
  ],
  "beatgaler": "En el último cierre: portada, tags y nombre en la Gallery para que el beat se vea profesional.",
  "guion_hablado": "I got some sauce for y'all producers real quick.\nArtists decide if they're gonna press play before they hear a single note.\nSo what are they seeing from you?\nProbably final v3 two dot mp3.\nNo cover, no BPM, nothing.\nAll right, so look.\nExport.\nName it: title, BPM, key.\nDrop it in BeatGaler, put a cover on it, tag the mood.\nThirty seconds.\nNow it looks like it came from somebody who gets placements.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "receta": "finder-gallery"
 },
 {
  "fuente": "adaptada",
  "referencias": [
   "2_DdAI2w-ID3f"
  ],
  "concepto": "Tres hábitos al cerrar cada sesión de FL para no tirar ideas buenas que ya hiciste.",
  "deseo": "Miedo a trabajar de más y desperdiciar lo que ya hizo.",
  "hook_idea": "If you use FL and skip these three things, you're wasting time.",
  "hook_visual": "FL cerrándose con el aviso «Save changes?»; un «3» enorme encima.",
  "loops": [
   {
    "abre": "¿Cuáles son las tres cosas?",
    "cierra": "Uno: exportar un MP3 de cada idea, aunque sean 8 compases. Abre: ¿para qué, si no está terminada?"
   },
   {
    "abre": "¿Para qué guardar ideas sin terminar?",
    "cierra": "Dos: exportar aparte la melodía que silenciaste, porque ahí está tu próximo beat. Abre: ¿y la tercera?"
   },
   {
    "abre": "¿Cuál es la tercera, la que nadie hace?",
    "cierra": "Tenerlo todo donde puedas oírlo sin abrir FL: lo que no oyes, no lo usas."
   }
  ],
  "valor": "Rutina de 3 pasos al cerrar FL para convertir ideas sueltas en beats futuros.",
  "cuerpo": "Como el original: llamada a quien usa FL, «estás perdiendo tiempo» y un flujo de pasos enseñado en pantalla, uno por uno.",
  "estrategias": [
   "R-042",
   "R-041",
   "R-018"
  ],
  "beatgaler": "En el tercer paso: la Gallery deja oír ideas y melodías sin abrir el proyecto.",
  "guion_hablado": "If you use FL and skip these three things, you're wasting time.\nOne.\nBounce an MP3 of every idea, even if it's eight bars.\nIt ain't finished though?\nDoesn't matter.\nTwo.\nThat melody you muted?\nExport it on its own.\nThat's your next beat, already made.\nThree, and this the one nobody does.\nPut all of it somewhere you can play it without opening FL.\nMine's in BeatGaler, tagged.\nIf you can't hear it, you'll never use it.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "receta": ""
 },
 {
  "fuente": "adaptada",
  "referencias": [
   "2_Dgc7yJcD79z"
  ],
  "concepto": "Pregunta por qué siempre ganan los mismos productores; responde en seis segundos y amplía dos veces la respuesta.",
  "deseo": "Ganarles a otros productores cuando un artista pide beats.",
  "hook_idea": "Why do the same producers always land the placement?",
  "hook_visual": "Pregunta en negrita sobre una Story de artista que dice «need beats».",
  "loops": [
   {
    "abre": "¿Por qué siempre ganan ellos?",
    "cierra": "No tienen mejores beats: mandan primero. Abre: ¿cómo mandan tan rápido?"
   },
   {
    "abre": "¿Cómo mandan tan rápido?",
    "cierra": "No buscan entre carpetas, filtran por sonido. Pero además mandan tres beats, no diez. Abre: ¿por qué tres?"
   },
   {
    "abre": "¿Por qué tres y no diez?",
    "cierra": "Con diez, el artista se salta la mitad; tres bien elegidos parecen hechos para él."
   }
  ],
  "valor": "Regla para mandar: rápido y solo tres beats elegidos para ese artista, no diez al azar.",
  "cuerpo": "Como el original: pregunta en negrita, respuesta corta a los seis segundos y dos «pero además» que amplían la respuesta.",
  "estrategias": [
   "R-021",
   "R-047",
   "R-020"
  ],
  "beatgaler": "En el segundo cierre: filtrar por tags en la Gallery para elegir tres beats en segundos.",
  "guion_hablado": "Why do the same producers always land the placement?\nIt's not better beats.\nThey send first.\nBut speed ain't the whole thing.\nThey're not digging through folders, they filter by sound.\nDark, bouncy, for singers.\nThat's my BeatGaler, tags on everything.\nAnd here's the part nobody tells you.\nThey send three, not ten.\nTen beats, the artist skips half.\nThree picked for him?\nFeels like you made 'em for him.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "receta": "chat-finder-gallery"
 },
 {
  "fuente": "adaptada",
  "referencias": [
   "2_DYfcKFzROmP"
  ],
  "concepto": "Un veterano critica mandar beats en carpetas compartidas y enseña qué debe ver el artista al abrir el link.",
  "deseo": "Que el artista escuche sus beats y le conteste.",
  "hook_idea": "Unfortunately, producers still send beats in drive folders.",
  "hook_visual": "Carpeta compartida con «beat 1.mp3», «beat 2.mp3» y un botón de descargar.",
  "loops": [
   {
    "abre": "¿Qué tiene de malo una carpeta compartida?",
    "cierra": "El artista está con el móvil y tiene que descargar para oír; no lo hará. Abre: ¿y si lo hace?"
   },
   {
    "abre": "¿Qué ve el artista si la abre?",
    "cierra": "Nombres sin portada ni BPM, y se va. Abre: ¿cómo sé si mi link sirve?"
   },
   {
    "abre": "¿Cómo compruebo mi link?",
    "cierra": "Ábrelo en tu móvil: si no suena con un toque, no lo mandes. El link que suena al tocarlo, con portada."
   }
  ],
  "valor": "Prueba del link: ábrelo en tu móvil; si no suena en un toque, no lo mandes.",
  "cuerpo": "Como el original: queja corta contra el método de siempre, en pocos segundos, y giro a una demo real de la alternativa.",
  "estrategias": [
   "R-020",
   "R-021"
  ],
  "beatgaler": "En el último cierre: link de la Gallery que suena al tocarlo, con portadas (compartir es V2).",
  "guion_hablado": "Unfortunately, producers still send beats in drive folders.\nThink about the artist.\nHe's on his phone, in the car.\nHe opens your link, and it wants him to download.\nHe won't.\nAnd even if he does, he sees beat one, beat two, no cover, no BPM.\nHere's the test.\nOpen your own link on your phone.\nIf it don't play in one tap, don't send it.\nI send mine from BeatGaler: he taps, it plays, cover and all.",
  "v2": true,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "receta": "chat-finder-gallery"
 },
 {
  "fuente": "mezclada",
  "referencias": [
   "2_DeY-9MKFWCG",
   "2_DVdVk1cFIbB"
  ],
  "concepto": "Un veterano se ríe de sus propios nombres de archivo y va subiendo hasta el truco que nadie usa.",
  "deseo": "Encontrar su beat a tiempo y no quedar mal.",
  "hook_idea": "Bro, what is 'final FINAL v3 two'? I made this.",
  "hook_visual": "Cursor sobre «beat_final_FINAL_v3 (2).wav», perdido entre cientos de archivos iguales.",
  "loops": [
   {
    "abre": "¿Qué beat es ese?",
    "cierra": "Ni él lo sabe. Truco uno: nombre con título, BPM y tonalidad. Abre: ¿y los cientos que ya tengo mal?"
   },
   {
    "abre": "¿Qué hago con los cientos mal nombrados?",
    "cierra": "Truco dos: oírlos seguidos sin abrir FL y renombrar solo los buenos. Abre: ¿cuál es el que nadie hace?"
   },
   {
    "abre": "¿Cuál es el truco que nadie hace?",
    "cierra": "Truco tres: tags por cómo suena, para encontrarlo sin recordar el nombre."
   }
  ],
  "valor": "Formato de nombre para cada beat y cómo rescatar los que ya están mal nombrados.",
  "cuerpo": "Como el original: el veterano se ríe de su propio desastre y lo arregla con tres trucos, cada uno más útil, el mejor al final.",
  "estrategias": [
   "R-034",
   "R-042",
   "R-018",
   "R-024"
  ],
  "beatgaler": "En los trucos dos y tres: oír beats sin abrir FL y buscarlos por tags.",
  "guion_hablado": "Bro, what is final FINAL v3 two?\nI made this.\nI got no idea what it is.\nTrick one.\nName it like this: title, BPM, key.\nOkay, but I got hundreds named like that already.\nTrick two.\nDon't open them one by one in FL.\nPlay 'em straight from BeatGaler, rename only the hard ones.\nTrick three, the one nobody does.\nTag 'em by how they sound.\nNow you find a beat without remembering its name at all.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "receta": "finder-gallery"
 },
 {
  "fuente": "mezclada",
  "referencias": [
   "2_DaA3vHbR8a6",
   "2_DcuMYdJoRO-"
  ],
  "concepto": "«Deja de ordenar tus beats así»: carpetas dentro de carpetas frente a tags, en pantalla partida.",
  "deseo": "No perder tiempo buscando y encontrar el beat que vende.",
  "hook_idea": "Please stop organizing your beats like this.",
  "hook_visual": "Carpetas «2023 > March > new > beats ok» abriéndose una dentro de otra.",
  "loops": [
   {
    "abre": "¿Qué tiene de malo ordenarlos así?",
    "cierra": "Un beat es oscuro, trap y para cantantes a la vez, pero en carpetas solo vive en un sitio. Abre: ¿cómo lo pongo en tres?"
   },
   {
    "abre": "¿Cómo puede estar el mismo beat en tres sitios?",
    "cierra": "Con tags: sale en las tres búsquedas; antes y después en pantalla partida. Abre: ¿qué tags pongo?"
   },
   {
    "abre": "¿Qué tags le pongo a cada beat?",
    "cierra": "Tres: género, mood y para quién es. Y pregunta qué le haría cambiarse."
   }
  ],
  "valor": "Los tres tags que necesita todo beat: género, mood y para quién es.",
  "cuerpo": "Como el original: «please stop» a un hábito común, antes y después en pantalla, y cierre preguntando qué le haría cambiarse.",
  "estrategias": [
   "R-016",
   "R-034",
   "R-042",
   "R-044"
  ],
  "beatgaler": "En el segundo cierre: el mismo beat aparece en tres tags distintos de la Gallery.",
  "guion_hablado": "Please stop organizing your beats like this.\nFolder, inside a folder, inside a folder.\nHere's the problem.\nThat beat is dark, it's trap, and it's for singers.\nAll at the same time.\nA folder only lets it live in one place.\nTags don't.\nSame beat, shows up in all three.\nThat's how it works in my BeatGaler.\nThree tags on every beat.\nGenre, mood, and who it's for.\nWhat would make you switch?",
  "v2": false,
  "cta": "Tell me in the comments, and comment GALER for the link.",
  "formato": "hyperframes",
  "receta": "finder-gallery"
 },
 {
  "fuente": "mezclada",
  "referencias": [
   "2_DfkOiipR6X0",
   "2_DeSfyNRIcMD"
  ],
  "concepto": "Un artista pide un beat ya y el productor fracasa con cada método de envío hasta que uno funciona.",
  "deseo": "Mandar rápido y no perder la oportunidad con el artista.",
  "hook_idea": "Artist: send it right now. Me:",
  "hook_visual": "Chat con el mensaje «send it rn» y el productor con cara de pánico.",
  "loops": [
   {
    "abre": "¿Cómo se lo manda a tiempo?",
    "cierra": "Por correo: «archivo demasiado grande». Abre: ¿y la siguiente opción?"
   },
   {
    "abre": "¿Funcionará la carpeta en la nube?",
    "cierra": "«Solicitar acceso»; el artista: «bro?». Después el zip, que no se abre en el móvil. Abre: ¿le queda algo?"
   },
   {
    "abre": "¿Llega el beat antes de que el artista se vaya?",
    "cierra": "Último intento: un link que suena al tocarlo; el artista contesta «Yo, this hard»."
   }
  ],
  "valor": "Un chiste reconocible para mandárselo al amigo productor que siempre manda tarde.",
  "cuerpo": "Como el original: escena cómica en primera persona que repite fallos de herramientas conocidas, con remate rápido y fácil de compartir.",
  "estrategias": [
   "R-006",
   "R-020",
   "R-031"
  ],
  "beatgaler": "En el cierre final: el link de BeatGaler suena al primer toque (compartir es V2).",
  "guion_hablado": "Artist says: send it right now.\nBet.\nEmail.\nFile too big.\nOkay.\nCloud folder.\nRequest access.\nArtist: bro?\nOkay, okay.\nZip file.\nHe's typing.\nI'm on my phone, I can't open zips.\nLast shot.\nBeatGaler link.\nHe taps it, it plays.\nYo, this hard.",
  "v2": true,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "receta": ""
 },
 {
  "fuente": "propia",
  "referencias": [],
  "concepto": "Un veterano cuenta cuando un rapero le pidió algo oscuro en el estudio y sus beats estaban en casa.",
  "deseo": "Miedo a perder la oportunidad de su vida por no estar listo.",
  "hook_idea": "I had the opportunity of my life. My beats were home.",
  "hook_visual": "Estudio de noche, rapero en la cabina girándose hacia el productor; texto palabra a palabra.",
  "loops": [
   {
    "abre": "¿Qué pasó?",
    "cierra": "El rapero pidió algo oscuro y él solo tenía cuatro beats en el móvil. Abre: ¿qué hizo?"
   },
   {
    "abre": "¿Qué hizo con cuatro beats?",
    "cierra": "Ninguno era oscuro; el rapero grabó esa noche sobre el beat de otro. Abre: ¿la lección es llevar un USB?"
   },
   {
    "abre": "Si no es llevar un USB, ¿cuál es la lección?",
    "cierra": "Solo cuentan los beats que puedes poner a sonar en diez segundos: todo el catálogo en el móvil, por sonido."
   }
  ],
  "valor": "Lección: solo cuenta el beat que puedes poner a sonar en diez segundos, estés donde estés.",
  "cuerpo": "Historia en primera persona con una pérdida real; quiere saber qué falló y cómo evitar que le pase a él.",
  "estrategias": [
   "R-006",
   "R-043",
   "R-018"
  ],
  "beatgaler": "En el último cierre: todo el catálogo en el móvil y encontrado por tag en segundos.",
  "guion_hablado": "I had the opportunity of my life.\nMy beats were home.\nRapper's in the booth, he turns around: you got something dark?\nI had four beats on my phone.\nNone of 'em dark.\nHe recorded on somebody else's beat that night.\nAnd no, the lesson ain't carry a USB.\nThe lesson is: you only got the beats you can play in ten seconds.\nNow every beat I got is on my phone in BeatGaler.\nI type dark, it plays.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "receta": ""
 },
 {
  "fuente": "propia",
  "referencias": [],
  "concepto": "Bloqueado con una melodía, el productor encuentra la salida en ideas viejas que nunca terminó.",
  "deseo": "Ser mejor productor y salir del bloqueo creativo.",
  "hook_idea": "Beat block? You already made the cure two years ago.",
  "hook_visual": "Piano roll vacío con el cursor parpadeando; texto «BEAT BLOCK?».",
  "loops": [
   {
    "abre": "¿Qué cura hice hace dos años?",
    "cierra": "Tus ideas sin terminar, las melodías que entonces no te convencieron. Abre: ¿por qué servirían ahora?"
   },
   {
    "abre": "¿Por qué servirían ahora?",
    "cierra": "Tus oídos han cambiado: lo que sonaba mal entonces hoy es un punto de partida. Abre: ¿cómo las encuentro entre cientos?"
   },
   {
    "abre": "¿Cómo las reviso sin pasarme la noche abriendo proyectos?",
    "cierra": "Treinta ideas viejas seguidas en un minuto; la que te hace mover la cabeza es el beat de esta noche."
   }
  ],
  "valor": "Ejercicio para el bloqueo: oye 30 ideas viejas en un minuto y termina la mejor.",
  "cuerpo": "Quiere saber cuál es la cura y cómo encontrarla; cada respuesta le acerca a salir del bloqueo hoy.",
  "estrategias": [
   "R-043",
   "R-041"
  ],
  "beatgaler": "En el último cierre: oír ideas viejas una tras otra sin abrir el proyecto.",
  "guion_hablado": "Beat block?\nYou already made the cure two years ago.\nIt's sitting in your unfinished ideas.\nNah, those were trash?\nBack then, maybe.\nYour ears changed since.\nWhat sounded wrong then is a starting point now.\nSo look.\nDon't open FL thirty times.\nI run through thirty old ideas in a minute in BeatGaler.\nThe one that makes your head move?\nThat's tonight's beat.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "receta": "linea-del-tiempo"
 },
 {
  "fuente": "propia",
  "referencias": [],
  "concepto": "Un productor que no puede subir un beat al día descubre que ya tiene meses de beats sin publicar.",
  "deseo": "Visibilidad constante y ventas sin hacer un beat cada día.",
  "hook_idea": "Can't post a beat every day? You already got months of posts.",
  "hook_visual": "Calendario de publicaciones vacío que se llena de golpe con portadas.",
  "loops": [
   {
    "abre": "¿Dónde están esos meses de publicaciones?",
    "cierra": "En los beats que nunca subiste porque no eran «el bueno». Abre: ¿pero sirven?"
   },
   {
    "abre": "¿Sirven de verdad esos beats viejos?",
    "cierra": "No todos: hay que elegir por cómo suenan, no adivinar. Abre: ¿cómo elijo entre cientos sin perder un día?"
   },
   {
    "abre": "¿Cómo elijo rápido?",
    "cierra": "Oírlos seguidos, marcar con el tag «post» los que valen y meter uno nuevo por semana entre ellos."
   }
  ],
  "valor": "Plan: un tag «post» para los beats viejos listos y uno nuevo por semana entre ellos.",
  "cuerpo": "Le promete constancia sin trabajar más; quiere saber si sus beats viejos sirven y cómo elegirlos rápido.",
  "estrategias": [
   "R-041",
   "R-043"
  ],
  "beatgaler": "En el último cierre: escuchar beats seguidos en la Gallery y marcarlos con el tag «post».",
  "guion_hablado": "Can't post a beat every day?\nYou already got months of posts.\nThey're in your unreleased folder.\nAll the beats you didn't drop cuz they weren't the one.\nNot all of 'em are fire, for sure.\nSo don't guess.\nPlay 'em back to back in BeatGaler.\nThe hard ones get a tag: post.\nNow you got a list.\nMix one new beat a week in with 'em.\nYou stay consistent, and you ain't cooking twenty-four seven.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "receta": ""
 },
 {
  "fuente": "propia",
  "referencias": [],
  "concepto": "Alguien quiere la exclusiva de un beat de 2023 con pistas separadas, pero el proyecto no aparece.",
  "deseo": "Ingresos: no perder una venta grande por no encontrar el proyecto.",
  "hook_idea": "Somebody wants the exclusive on your 2023 beat. Where's the FLP?",
  "hook_visual": "Notificación: «how much for exclusive + trackouts?» encima de un beat viejo.",
  "loops": [
   {
    "abre": "¿Dónde está el FLP?",
    "cierra": "Hay «dark 3», «dark 3 new» y «dark 3 FINAL», y ninguno suena como el MP3 vendido. Abre: ¿y si no lo encuentro?"
   },
   {
    "abre": "¿Qué pasa si no lo encuentro?",
    "cierra": "Sin pistas separadas no hay exclusiva: dinero real que se va. Abre: ¿cómo evito que me pase?"
   },
   {
    "abre": "¿Cómo evito que me pase?",
    "cierra": "Regla: ningún beat se guarda sin su proyecto al lado. En pantalla se ve la app real: un beat de la Gallery con su FLP guardado junto y el botón de descarga."
   }
  ],
  "valor": "Regla: nunca guardes un beat sin su proyecto al lado; la exclusiva depende de eso.",
  "cuerpo": "Hay dinero real en juego; quiere saber si él encontraría ese proyecto y qué hacer para no perder la venta.",
  "estrategias": [
   "R-021",
   "R-041",
   "R-020"
  ],
  "beatgaler": "En el último cierre se ve la Gallery real: el beat con su FLP guardado junto.",
  "guion_hablado": "Somebody wants the exclusive on your 2023 beat.\nHe wants trackouts.\nWhere's the FLP?\nYou got dark 3, dark 3 new, dark 3 FINAL.\nNone of 'em sound like the MP3 you sold.\nNo trackouts, no exclusive.\nThat's real money, gone.\nSo here's the rule.\nNo beat gets saved without its project right next to it.\nI keep both together in BeatGaler.\nSomebody asks, I hit download, done.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "prueba": {
   "pregunta": "B5",
   "variable": "whether the real BeatGaler app is shown on screen",
   "par": "P1",
   "version": "A",
   "como": "In the loop close where BeatGaler enters, the real app is shown on screen (screen recording of the gallery, search, tags...)."
  },
  "receta": ""
 },
 {
  "fuente": "propia",
  "referencias": [],
  "concepto": "Alguien quiere la exclusiva de un beat de 2023 con pistas separadas, pero el proyecto no aparece.",
  "deseo": "Ingresos: no perder una venta grande por no encontrar el proyecto.",
  "hook_idea": "Somebody wants the exclusive on your 2023 beat. Where's the FLP?",
  "hook_visual": "Notificación: «how much for exclusive + trackouts?» encima de un beat viejo.",
  "loops": [
   {
    "abre": "¿Dónde está el FLP?",
    "cierra": "Hay «dark 3», «dark 3 new» y «dark 3 FINAL», y ninguno suena como el MP3 vendido. Abre: ¿y si no lo encuentro?"
   },
   {
    "abre": "¿Qué pasa si no lo encuentro?",
    "cierra": "Sin pistas separadas no hay exclusiva: dinero real que se va. Abre: ¿cómo evito que me pase?"
   },
   {
    "abre": "¿Cómo evito que me pase?",
    "cierra": "Regla: ningún beat se guarda sin su proyecto al lado. BeatGaler solo se nombra; en pantalla aparece la regla escrita, nunca la app."
   }
  ],
  "valor": "Regla: nunca guardes un beat sin su proyecto al lado; la exclusiva depende de eso.",
  "cuerpo": "Hay dinero real en juego; quiere saber si él encontraría ese proyecto y qué hacer para no perder la venta.",
  "estrategias": [
   "R-021",
   "R-041"
  ],
  "beatgaler": "En el último cierre solo se nombra: beat y proyecto juntos; la app no aparece en pantalla.",
  "guion_hablado": "Somebody wants the exclusive on your 2023 beat.\nHe wants trackouts.\nWhere's the FLP?\nYou got dark 3, dark 3 new, dark 3 FINAL.\nNone of 'em sound like the MP3 you sold.\nNo trackouts, no exclusive.\nThat's real money, gone.\nSo here's the rule.\nNo beat gets saved without its project right next to it.\nI keep both together in BeatGaler.\nSomebody asks, I hit download, done.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "prueba": {
   "pregunta": "B5",
   "variable": "whether the real BeatGaler app is shown on screen",
   "par": "P1",
   "version": "B",
   "como": "BeatGaler is only named or its result is described; the app is never shown on screen."
  },
  "receta": ""
 },
 {
  "fuente": "propia",
  "referencias": [],
  "concepto": "Si esta noche le roban el portátil, lo peor no son los MP3: son los proyectos.",
  "deseo": "Miedo a perder su trabajo y las oportunidades que vendrán.",
  "hook_idea": "If your laptop got stolen tonight, what's gone forever?",
  "hook_visual": "Mesa del estudio vacía, solo el cargador enchufado; texto «STOLEN» en rojo.",
  "loops": [
   {
    "abre": "¿Qué se pierde para siempre?",
    "cierra": "Los MP3 no: la mitad está en el móvil o en YouTube. Abre: ¿entonces qué es lo grave?"
   },
   {
    "abre": "¿Qué es lo grave de verdad?",
    "cierra": "Los proyectos: sin el FLP no hay pistas, ni mezcla nueva, ni versión larga para el artista. Abre: ¿estoy en riesgo?"
   },
   {
    "abre": "¿Cómo sé si estoy en riesgo?",
    "cierra": "Prueba: baja el proyecto de tu mejor beat desde otro ordenador. En pantalla se ve la app real abierta en otro ordenador, descargándolo."
   }
  ],
  "valor": "La prueba de hoy: descarga tu mejor proyecto desde otro ordenador; si no puedes, estás en riesgo.",
  "cuerpo": "El miedo es inmediato, la respuesta cambia lo que creía grave y acaba con una prueba que puede hacer hoy.",
  "estrategias": [
   "R-001",
   "R-021",
   "R-043",
   "R-041"
  ],
  "beatgaler": "En el último cierre se ve BeatGaler real en otro ordenador, descargando el proyecto.",
  "guion_hablado": "If your laptop got stolen tonight, what's gone forever?\nYour MP3s?\nNah.\nHalf of 'em are on your phone or on YouTube.\nThat ain't the scary part.\nThe projects are.\nArtist wants stems, a new mix, a longer version.\nWithout the FLP, you can't give him nothing.\nSo do this test today.\nGo to another computer.\nTry to download the project of your best beat.\nCan't?\nYou're at risk.\nMine are all in BeatGaler, so I pass that test from anywhere.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link, it's free to try.",
  "formato": "hyperframes",
  "prueba": {
   "pregunta": "B5",
   "variable": "whether the real BeatGaler app is shown on screen",
   "par": "P2",
   "version": "A",
   "como": "In the loop close where BeatGaler enters, the real app is shown on screen (screen recording of the gallery, search, tags...)."
  },
  "receta": "perdida-nube"
 },
 {
  "fuente": "propia",
  "referencias": [],
  "concepto": "Si esta noche le roban el portátil, lo peor no son los MP3: son los proyectos.",
  "deseo": "Miedo a perder su trabajo y las oportunidades que vendrán.",
  "hook_idea": "If your laptop got stolen tonight, what's gone forever?",
  "hook_visual": "Mesa del estudio vacía, solo el cargador enchufado; texto «STOLEN» en rojo.",
  "loops": [
   {
    "abre": "¿Qué se pierde para siempre?",
    "cierra": "Los MP3 no: la mitad está en el móvil o en YouTube. Abre: ¿entonces qué es lo grave?"
   },
   {
    "abre": "¿Qué es lo grave de verdad?",
    "cierra": "Los proyectos: sin el FLP no hay pistas, ni mezcla nueva, ni versión larga para el artista. Abre: ¿estoy en riesgo?"
   },
   {
    "abre": "¿Cómo sé si estoy en riesgo?",
    "cierra": "Prueba: baja el proyecto de tu mejor beat desde otro ordenador. BeatGaler solo se nombra; en pantalla, el texto de la prueba, sin la app."
   }
  ],
  "valor": "La prueba de hoy: descarga tu mejor proyecto desde otro ordenador; si no puedes, estás en riesgo.",
  "cuerpo": "El miedo es inmediato, la respuesta cambia lo que creía grave y acaba con una prueba que puede hacer hoy.",
  "estrategias": [
   "R-001",
   "R-021",
   "R-043",
   "R-041"
  ],
  "beatgaler": "En el último cierre solo se nombra como la forma de pasar la prueba; la app no aparece.",
  "guion_hablado": "If your laptop got stolen tonight, what's gone forever?\nYour MP3s?\nNah.\nHalf of 'em are on your phone or on YouTube.\nThat ain't the scary part.\nThe projects are.\nArtist wants stems, a new mix, a longer version.\nWithout the FLP, you can't give him nothing.\nSo do this test today.\nGo to another computer.\nTry to download the project of your best beat.\nCan't?\nYou're at risk.\nMine are all in BeatGaler, so I pass that test from anywhere.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link, it's free to try.",
  "formato": "hyperframes",
  "prueba": {
   "pregunta": "B5",
   "variable": "whether the real BeatGaler app is shown on screen",
   "par": "P2",
   "version": "B",
   "como": "BeatGaler is only named or its result is described; the app is never shown on screen."
  },
  "receta": "perdida-nube"
 },
 {
  "fuente": "propia",
  "referencias": [],
  "concepto": "Un artista al que mandó un beat en 2022 se hace viral; ¿sabe todavía qué beat era?",
  "deseo": "Placement y reconocimiento: no perder el momento cuando alguien explota.",
  "hook_idea": "That artist you sent a beat in 2022 just blew up.",
  "hook_visual": "Contador de reproducciones de una canción disparándose; texto «2022».",
  "loops": [
   {
    "abre": "¿Y ahora qué hago con eso?",
    "cierra": "Le gustó un beat tuyo: ahora todos le escriben, pero tú tienes historia con él. Abre: ¿qué beat era?"
   },
   {
    "abre": "¿Qué beat le mandé?",
    "cierra": "En el chat solo pone «beat 4.mp3» y el link ya no funciona. Abre: ¿cómo lo recupero?"
   },
   {
    "abre": "¿Cómo lo recupero hoy?",
    "cierra": "Hábito: cada beat que mandas lleva el nombre del artista como tag. En pantalla se ve la app real: busca el nombre y aparece el beat."
   }
  ],
  "valor": "Hábito: etiqueta cada beat que mandas con el nombre del artista, por si explota.",
  "cuerpo": "Imagina perder una oportunidad que ya tuvo en la mano; cada paso le pregunta si él podría recuperarla.",
  "estrategias": [
   "R-021",
   "R-041",
   "R-043"
  ],
  "beatgaler": "En el último cierre se ve la búsqueda real del nombre del artista en la Gallery.",
  "guion_hablado": "That artist you sent a beat in 2022 just blew up.\nRemember him?\nHe liked one of yours.\nNow everybody's in his DMs, but you got history.\nSo which beat was it?\nThe chat just says beat 4 dot mp3.\nLink's dead.\nHere's what I do now.\nEvery beat I send, I tag it with the artist's name.\nIn BeatGaler I type his name, and the beat's right there.\nHit him back today, before everybody else does.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "prueba": {
   "pregunta": "B5",
   "variable": "whether the real BeatGaler app is shown on screen",
   "par": "P3",
   "version": "A",
   "como": "In the loop close where BeatGaler enters, the real app is shown on screen (screen recording of the gallery, search, tags...)."
  },
  "receta": ""
 },
 {
  "fuente": "propia",
  "referencias": [],
  "concepto": "Un artista al que mandó un beat en 2022 se hace viral; ¿sabe todavía qué beat era?",
  "deseo": "Placement y reconocimiento: no perder el momento cuando alguien explota.",
  "hook_idea": "That artist you sent a beat in 2022 just blew up.",
  "hook_visual": "Contador de reproducciones de una canción disparándose; texto «2022».",
  "loops": [
   {
    "abre": "¿Y ahora qué hago con eso?",
    "cierra": "Le gustó un beat tuyo: ahora todos le escriben, pero tú tienes historia con él. Abre: ¿qué beat era?"
   },
   {
    "abre": "¿Qué beat le mandé?",
    "cierra": "En el chat solo pone «beat 4.mp3» y el link ya no funciona. Abre: ¿cómo lo recupero?"
   },
   {
    "abre": "¿Cómo lo recupero hoy?",
    "cierra": "Hábito: cada beat que mandas lleva el nombre del artista como tag. BeatGaler solo se nombra; en pantalla, el texto del hábito, sin la app."
   }
  ],
  "valor": "Hábito: etiqueta cada beat que mandas con el nombre del artista, por si explota.",
  "cuerpo": "Imagina perder una oportunidad que ya tuvo en la mano; cada paso le pregunta si él podría recuperarla.",
  "estrategias": [
   "R-021",
   "R-041",
   "R-043"
  ],
  "beatgaler": "En el último cierre solo se nombra: buscar por nombre del artista; la app no aparece.",
  "guion_hablado": "That artist you sent a beat in 2022 just blew up.\nRemember him?\nHe liked one of yours.\nNow everybody's in his DMs, but you got history.\nSo which beat was it?\nThe chat just says beat 4 dot mp3.\nLink's dead.\nHere's what I do now.\nEvery beat I send, I tag it with the artist's name.\nIn BeatGaler I type his name, and the beat's right there.\nHit him back today, before everybody else does.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "prueba": {
   "pregunta": "B5",
   "variable": "whether the real BeatGaler app is shown on screen",
   "par": "P3",
   "version": "B",
   "como": "BeatGaler is only named or its result is described; the app is never shown on screen."
  },
  "receta": ""
 },
 {
  "fuente": "propia",
  "referencias": [],
  "concepto": "Un veterano explica que sus beats terminados valen dinero, pero solo si puede encontrarlos y mandarlos.",
  "deseo": "Ingresos estables con lo que ya ha hecho.",
  "hook_idea": "You're sitting on more money than you think, bro.",
  "hook_visual": "Un disco duro sobre la mesa con «$$$?» flotando encima.",
  "loops": [
   {
    "abre": "¿Qué dinero tengo sin saberlo?",
    "cierra": "Cada beat terminado es un producto: se puede licenciar una y otra vez. Abre: ¿por qué no me está pagando?"
   },
   {
    "abre": "¿Por qué no me paga?",
    "cierra": "Porque un beat que nadie encuentra vale cero: en una carpeta solo es un archivo. Abre: ¿cómo lo pongo a trabajar?"
   },
   {
    "abre": "¿Cómo pongo a trabajar mi catálogo?",
    "cierra": "Cada beat con portada, tags y listo para mandar en segundos. En pantalla, scroll real de la Gallery con cientos de portadas."
   }
  ],
  "valor": "Idea para guardar: cada beat terminado suma a tu catálogo, pero solo si se puede encontrar.",
  "cuerpo": "Le habla de su dinero; el giro «solo vale si se encuentra» le obliga a quedarse para saber cómo.",
  "estrategias": [
   "R-043",
   "R-013"
  ],
  "beatgaler": "En el último cierre: scroll real de la Gallery llena, como catálogo listo para vender.",
  "guion_hablado": "You're sitting on more money than you think, bro.\nEvery beat you finished is a product.\nYou can lease it again and again, it don't run out.\nSo why ain't it paying?\nCuz a beat nobody can find is worth zero.\nBuried in a folder, it's just a file.\nEvery beat needs a cover, tags, and a place you can send it from in seconds.\nThat's what my BeatGaler is.\nEvery time you finish one, your catalog gets a little more valuable.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "prueba": {
   "pregunta": "B5",
   "variable": "whether the real BeatGaler app is shown on screen",
   "par": "P4",
   "version": "A",
   "como": "In the loop close where BeatGaler enters, the real app is shown on screen (screen recording of the gallery, search, tags...)."
  },
  "receta": ""
 },
 {
  "fuente": "propia",
  "referencias": [],
  "concepto": "Un veterano explica que sus beats terminados valen dinero, pero solo si puede encontrarlos y mandarlos.",
  "deseo": "Ingresos estables con lo que ya ha hecho.",
  "hook_idea": "You're sitting on more money than you think, bro.",
  "hook_visual": "Un disco duro sobre la mesa con «$$$?» flotando encima.",
  "loops": [
   {
    "abre": "¿Qué dinero tengo sin saberlo?",
    "cierra": "Cada beat terminado es un producto: se puede licenciar una y otra vez. Abre: ¿por qué no me está pagando?"
   },
   {
    "abre": "¿Por qué no me paga?",
    "cierra": "Porque un beat que nadie encuentra vale cero: en una carpeta solo es un archivo. Abre: ¿cómo lo pongo a trabajar?"
   },
   {
    "abre": "¿Cómo pongo a trabajar mi catálogo?",
    "cierra": "Cada beat con portada, tags y listo para mandar en segundos. BeatGaler solo se nombra; en pantalla, la frase final escrita, sin la app."
   }
  ],
  "valor": "Idea para guardar: cada beat terminado suma a tu catálogo, pero solo si se puede encontrar.",
  "cuerpo": "Le habla de su dinero; el giro «solo vale si se encuentra» le obliga a quedarse para saber cómo.",
  "estrategias": [
   "R-043"
  ],
  "beatgaler": "En el último cierre solo se nombra como el sitio del catálogo; la app no aparece.",
  "guion_hablado": "You're sitting on more money than you think, bro.\nEvery beat you finished is a product.\nYou can lease it again and again, it don't run out.\nSo why ain't it paying?\nCuz a beat nobody can find is worth zero.\nBuried in a folder, it's just a file.\nEvery beat needs a cover, tags, and a place you can send it from in seconds.\nThat's what my BeatGaler is.\nEvery time you finish one, your catalog gets a little more valuable.",
  "v2": false,
  "cta": "Comment GALER and I'll send you the link.",
  "formato": "hyperframes",
  "prueba": {
   "pregunta": "B5",
   "variable": "whether the real BeatGaler app is shown on screen",
   "par": "P4",
   "version": "B",
   "como": "BeatGaler is only named or its result is described; the app is never shown on screen."
  },
  "receta": ""
 }
]

## Output
Reply ONLY with JSON, no prose, no code fences:
{"ideas": [{"indice": 0, "pasa": true}, {"indice": 1, "pasa": false, "motivo": "...", "corregida": {"guion_hablado": "...", "loops": [{"abre": "...", "cierra": "..."}]}}]}
