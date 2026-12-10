"""Voz gratuita (edge-tts) con el instante exacto de cada palabra.

Se usa en el boceto: lo que importa es el ritmo de las palabras, no el timbre.
El video final puede cambiar a otra voz manteniendo el mismo guion.
"""
import asyncio
import time
import subprocess
from pathlib import Path

import edge_tts

VOZ = 'en-US-AndrewNeural'
VELOCIDAD = '+10%'          # el propietario eligió 1.1x (2026-12-09)
TICKS = 10_000_000          # edge-tts mide en unidades de 100 ns


async def _sintetizar(texto, destino, voz, velocidad):
    com = edge_tts.Communicate(texto, voz, rate=velocidad, boundary='WordBoundary')
    palabras = []
    with open(destino, 'wb') as fh:
        async for trozo in com.stream():
            if trozo['type'] == 'audio':
                fh.write(trozo['data'])
            elif trozo['type'] == 'WordBoundary':
                ini = trozo['offset'] / TICKS
                palabras.append({'texto': trozo['text'], 'ini': round(ini, 3),
                                 'fin': round(ini + trozo['duration'] / TICKS, 3)})
    return palabras


def duracion(ruta):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'default=nw=1:nk=1', str(ruta)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def sintetizar(texto, destino, voz=VOZ, velocidad=VELOCIDAD):
    """Escribe `destino` (mp3) y devuelve (segundos, palabras con ini/fin relativos)."""
    destino = Path(destino)
    for espera in (3, 8, 20, None):   # el servicio gratuito corta a veces (límite de ritmo): reintentar con espera
        try:
            palabras = asyncio.run(_sintetizar(texto, destino, voz, velocidad))
            break
        except Exception:  # noqa: BLE001
            if espera is None:
                raise
            time.sleep(espera)
    return duracion(destino), palabras
