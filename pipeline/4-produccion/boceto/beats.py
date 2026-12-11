"""Índice de beats del propietario y elección de uno para un video.

    python beats.py indexar            # recorre la carpeta y guarda el índice
    python beats.py elegir [--semilla N]

Solo cuenta como beat un audio de más de MIN_SEG segundos: los cortos son
samples o stems. El índice vive fuera de Git (los beats son privados).
"""
import argparse
import json
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CARPETA = Path(r'E:\777\musica\proyectos\ALL MY BEATS')
INDICE = Path(__file__).resolve().parent / '.cache' / 'beats.json'
MIN_SEG = 30
EXTENSIONES = {'.wav', '.mp3', '.ogg'}


def duracion(ruta):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'default=nw=1:nk=1', str(ruta)], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def indexar():
    archivos = [p for p in CARPETA.rglob('*') if p.suffix.lower() in EXTENSIONES]
    with ThreadPoolExecutor(8) as ex:
        duraciones = list(ex.map(duracion, archivos))
    beats = [{'ruta': str(p), 'segundos': round(d, 2)}
             for p, d in zip(archivos, duraciones) if d and d > MIN_SEG]
    INDICE.parent.mkdir(exist_ok=True)
    INDICE.write_text(json.dumps(beats, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{len(beats)} beats de {len(archivos)} audios -> {INDICE}')


def elegir(semilla=None):
    if not INDICE.exists():
        indexar()
    beats = json.loads(INDICE.read_text(encoding='utf-8'))
    if not beats:
        sys.exit('No hay beats de más de 30 s en el índice.')
    return random.Random(semilla).choice(beats)


def por_nombre(nombre):
    """El beat con ese nombre de archivo (para conservar el de un video al rehacerlo), o None."""
    if not INDICE.exists():
        return None
    return next((b for b in json.loads(INDICE.read_text(encoding='utf-8')) if Path(b['ruta']).name == nombre), None)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('orden', choices=['indexar', 'elegir'])
    ap.add_argument('--semilla', type=int)
    a = ap.parse_args()
    if a.orden == 'indexar':
        indexar()
    else:
        print(json.dumps(elegir(a.semilla), ensure_ascii=False))
