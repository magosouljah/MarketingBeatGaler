# I-20261210-001 — final v1

Final del guion aprobado `I-20261210-001` (trato exclusivo perdido por no encontrar el FLP). 15.4 s, 1080×1920, 30 fps. Entregado el 2026-12-11; **sin nota del propietario todavía**.

Entrega (fuera de Git): `E:\777\marketing-videos\finales\2026-12-10\I-20261210-001.mp4`, su `.txt` y la copia con contador de frames en `revision/I-20261210-001-frames.mp4`. Caso: [`learning/cases/fabrica-i-20261210-001-final-v1.json`](../../../learning/cases/fabrica-i-20261210-001-final-v1.json).

## Rehacer

```bash
python tools/voz.py              # voz edge-tts (Andrew, +18%), cada frase recortada a su sonido -> out/tiempos.json
python tools/hacer.py preparar   # copia piezas base, portadas y escribe project/js/tiempos.js
python tools/hacer.py fotos 0.7,4.4,10.1   # fotos sueltas para revisar
python tools/hacer.py render
python tools/hacer.py mezclar    # voz + beat + efectos, -14 LUFS
python tools/hacer.py entregar   # mp4 + txt + copia con contador de frames
```

`voz.py` usa el entorno del boceto (`pipeline/4-produccion/boceto/.venv`). El beat (`alter ego [162 B].mp3`) es del propietario y no está en Git; su ruta y los golpes medidos con `shared/editing/find_hits.py` están en `tools/golpes.json`.

## Decisiones

- **Caída del beat en «-$2,000»** (4.40 s): el beat entra en 66.752 s del archivo para que su caída medida (71.152 s) coincida con el golpe rojo. Las demás acciones se pegan al golpe medido más cercano.
- **Interfaz de BeatGaler recreada**, no grabada: ficha del beat y tarjetas hechas con los tokens y el CSS de la app (solo lectura). La ficha es una adaptación vertical de la de escritorio. Las chispas de las estrellas son adorno del video, no una función de la app.
- **Iconos de archivo genéricos** (sin logo de FL Studio) y portadas abstractas (sin personajes ni personas): «dark 3» usa `cover-023` en lugar de la portada del boceto, que tenía personajes.
- **Subtítulos** de tres palabras con la palabra activa en amarillo; se apagan en el CTA.

## Límites

El agente no oye audio: la mezcla solo está medida (LUFS y pico). El video se revisó por fotos y mosaicos de frames consecutivos, no en movimiento.
