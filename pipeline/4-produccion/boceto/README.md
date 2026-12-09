# Boceto — video barato con el ritmo exacto

Convierte un guion en un video de prueba en ~2 minutos y sin coste: voz gratuita (edge-tts, 1.15x), uno de tus beats de fondo, subtítulos palabra a palabra y un recuadro que describe la pantalla que irá en el video final. Sirve para juzgar si la idea engancha y si el ritmo funciona, no el acabado.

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

```json
{
  "id": "B-0001",
  "voz": "en-US-AndrewNeural",
  "velocidad": "+15%",
  "escenas": [
    {"voz": "Lo que se dice.", "texto": "Título en pantalla (opcional)", "visual": "Qué se verá (opcional)", "imagen": "ruta a una captura (opcional)"}
  ],
  "cta": {"voz": "Comment galer and I'll send you the link.", "texto": "Comment \"galer\""}
}
```

- Cada escena dura lo que tarda su frase más una pausa corta; el video entero sale de la voz.
- `voz` y `velocidad` son opcionales. Voces disponibles: `.venv/Scripts/edge-tts --list-voices`.
- Si hay `imagen`, se muestra en lugar de la descripción de `visual`.

## Archivos

| Archivo | Para qué |
|---|---|
| `boceto.py` | Orquesta: voz → animación (HyperFrames, 540×960, 15 fps) → mezcla con el beat |
| `voz.py` | Voz gratuita con el instante de cada palabra; reutilizable en el video final |
| `beats.py` | Índice de beats y elección de uno |
| `plantilla/` | Animación del boceto; se puede mejorar sin tocar lo demás |
