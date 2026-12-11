"""Voz de los finales: ElevenLabs, con el instante exacto de cada palabra.

Misma forma que `voz.sintetizar` (edge-tts, la del boceto), así que un final cambia de voz cambiando el import:

    import voz_eleven
    total, palabras = voz_eleven.sintetizar('That artist just blew up.', 'out/voz_0.mp3', velocidad='+18%')
    a, b = voz.recorte('out/voz_0.mp3', total)          # recortar al sonido, igual que en el boceto

    python voz_eleven.py "texto de prueba" prueba.mp3   # prueba desde la consola

La voz y el modelo están en `elevenlabs.json` (la voz la eligió el propietario). La clave es secreta: se lee de la
variable de entorno ELEVENLABS_API_KEY (en Windows también del registro del usuario, si el proceso es anterior a
`setx`). Nunca se escribe en archivos ni en registros. Cada voz queda en caché (.cache/elevenlabs/): repetir un
render no gasta caracteres.
"""
import base64
import hashlib
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CONFIG = json.loads((AQUI / 'elevenlabs.json').read_text(encoding='utf-8'))
CACHE = AQUI / '.cache' / 'elevenlabs'
API = 'https://api.elevenlabs.io/v1/text-to-speech/{}/with-timestamps?output_format=mp3_44100_128'


def clave():
    k = os.environ.get('ELEVENLABS_API_KEY', '').strip()
    if not k and sys.platform == 'win32':
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as r:
                k = str(winreg.QueryValueEx(r, 'ELEVENLABS_API_KEY')[0]).strip()
        except OSError:
            k = ''
    if not k:
        raise RuntimeError('falta ELEVENLABS_API_KEY (variable de entorno)')
    return k


def factor(velocidad):
    """'+18%' o 1.18 → 1.18 (ElevenLabs acepta 0,7–1,2)."""
    if isinstance(velocidad, str):
        velocidad = 1 + float(velocidad.strip().rstrip('%')) / 100
    return round(min(1.2, max(0.7, float(velocidad))), 3)


def palabras_de(alineacion):
    """Caracteres con su tiempo → palabras {texto, ini, fin} (separadas por espacios)."""
    salida, actual = [], None
    for c, ini, fin in zip(alineacion['characters'], alineacion['character_start_times_seconds'],
                           alineacion['character_end_times_seconds']):
        if c.isspace():
            actual = None
            continue
        if actual is None:
            actual = {'texto': '', 'ini': round(ini, 3), 'fin': round(fin, 3)}
            salida.append(actual)
        actual['texto'] += c
        actual['fin'] = round(fin, 3)
    return salida


def pedir(texto, voz, modelo, velocidad, ajustes):
    cuerpo = {'text': texto, 'model_id': modelo,
              'voice_settings': {**ajustes, 'speed': velocidad}}
    req = urllib.request.Request(API.format(voz), data=json.dumps(cuerpo).encode('utf-8'),
                                 headers={'xi-api-key': clave(), 'Content-Type': 'application/json'})
    for espera in (3, 10, 30, None):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            detalle = e.read().decode('utf-8', 'replace')[:300]
            if e.code not in (429, 500, 502, 503) or espera is None:
                raise RuntimeError(f'ElevenLabs {e.code}: {detalle}') from None
        except urllib.error.URLError:
            if espera is None:
                raise
        time.sleep(espera)


def sintetizar(texto, destino, voz=None, velocidad='+18%', modelo=None, ajustes=None):
    """Escribe `destino` (mp3) y devuelve (segundos, palabras con ini/fin relativos), como voz.sintetizar."""
    voz = voz or CONFIG.get('voice_id')
    if not voz:
        raise RuntimeError(f'falta voice_id de «{CONFIG.get("voz")}» en elevenlabs.json')
    modelo = modelo or CONFIG.get('modelo', 'eleven_multilingual_v2')
    vel = factor(velocidad)
    ajustes = CONFIG.get('ajustes', {}) if ajustes is None else ajustes
    h = hashlib.sha256(json.dumps([texto, voz, modelo, vel, ajustes], ensure_ascii=False).encode()).hexdigest()[:16]
    mp3, meta = CACHE / f'{h}.mp3', CACHE / f'{h}.json'
    if not (mp3.is_file() and meta.is_file()):
        d = pedir(texto, voz, modelo, vel, ajustes)
        CACHE.mkdir(parents=True, exist_ok=True)
        mp3.write_bytes(base64.b64decode(d['audio_base64']))
        meta.write_text(json.dumps({'texto': texto, 'palabras': palabras_de(d.get('alignment') or d['normalized_alignment'])},
                                   ensure_ascii=False), encoding='utf-8')
    Path(destino).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(mp3, destino)
    import voz as edge     # duración con ffprobe, igual que la voz del boceto
    return edge.duracion(destino), json.loads(meta.read_text(encoding='utf-8'))['palabras']


if __name__ == '__main__':
    sys.path.insert(0, str(AQUI))
    total, pal = sintetizar(sys.argv[1], sys.argv[2], velocidad=sys.argv[3] if len(sys.argv) > 3 else '+18%')
    print(f'{total:.2f} s')
    print(' '.join(f"{p['texto']}@{p['ini']:.2f}" for p in pal))
