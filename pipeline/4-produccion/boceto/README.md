# Boceto — video barato con el ritmo exacto

Convierte un guion en un video de prueba en ~1 minuto y sin coste: voz gratuita (edge-tts, 1.1x), uno de tus beats de fondo y cada escena armada con una [pieza de la biblioteca](../piezas/README.md) (chat, Finder, Gallery, palabras que golpean, B-roll, CTA). Las acciones caen en el instante en que la voz dice cada palabra. Sirve para juzgar la idea, el hook visual y el ritmo, no el acabado.

## Instalar (una vez)

```bash
cd pipeline/4-produccion/boceto
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python beats.py indexar     # ~2 min: busca audios de más de 30 s en ALL MY BEATS
```

Necesita además `ffmpeg` y Node (para HyperFrames).

## Usar

```bash
.venv/Scripts/python boceto.py ejemplos/ejemplo.json
```

Deja el boceto en `E:\777\marketing-videos\bocetos\<fecha>\<id>.mp4`, con un `.txt` al lado que lleva el guion con tiempos y el beat usado. Si el beat no encaja, repetir con `--semilla <número>` para elegir otro.

## Guion (JSON)

Ver [ejemplos/ejemplo.json](ejemplos/ejemplo.json). La voz y las escenas van por separado: `frases` (lo que se dice; `{"texto": "", "segundos": 1.5}` = silencio; `{"texto", "pausa"}` = segundos de silencio antes de la frase, para mover el audio sin cortarlo) y `escenas`, cada una con `frase` y `palabra` (dónde empieza, más `desfase` segundos si lo trae: la escena dura hasta la siguiente; la primera, en (0, 0)), `pieza` y `datos` (ver la [biblioteca](../piezas/README.md)). Sin `pieza`, la escena muestra su `texto` (o lo que se dice en ella) con palabras que golpean. `cta` es la escena final. Opcionales: `voz`, `velocidad` (`+10%`), `subtitulos` (`true`). `--beat <archivo>` fija el beat (la fábrica lo usa para que un video rehecho conserve el suyo). El formato viejo (escenas con su propia `voz`) se sigue leyendo.

El video entero sale de la voz. Cada frase se recorta a su sonido (edge-tts deja 0,2 s delante y hasta 0,8 s detrás) y entre frases van 0,2 s, salvo `pausa`. Además del `.txt` (guion visual numerado y `VOZ` con segundos) deja `<id>.tiempos.json`: inicio y fin de cada frase, palabra y escena.

## Archivos

| Archivo | Para qué |
|---|---|
| `boceto.py` | Orquesta: voz → animación (HyperFrames, 540×960, 15 fps) → mezcla con el beat |
| `voz.py` | Voz gratuita con el instante de cada palabra; reutilizable en el video final |
| `beats.py` | Índice de beats y elección de uno |
| `plantilla/` | Monta las escenas con las piezas, subtítulos y barra de progreso |

## Voz de los finales (ElevenLabs)

El boceto usa edge-tts (`voz.py`, gratis). Los finales usan ElevenLabs con la voz «Ken» (elegida por el propietario el 2026-12-11; Turbo 2.5, estabilidad 0,6): `voz_eleven.py`, con la misma forma que `voz.sintetizar` (mp3 y el instante de cada palabra) y caché en `.cache/elevenlabs/`. La voz, el modelo y los ajustes están en `elevenlabs.json`. La clave es secreta y está en la variable de entorno `ELEVENLABS_API_KEY`; nunca se escribe en el repositorio. Sin `voice_id` la fábrica no lanza ningún final.
