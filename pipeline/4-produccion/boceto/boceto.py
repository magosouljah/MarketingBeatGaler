"""Boceto barato de un video: ritmo exacto, animación simple, voz gratuita.

    .venv/Scripts/python boceto.py ejemplos/ejemplo.json [--semilla N] [--salida DIR]

Entrada: un guion JSON (ver README.md). Salida, por día:
    E:/777/marketing-videos/bocetos/AAAA-MM-DD/<id>.mp4   el boceto
    E:/777/marketing-videos/bocetos/AAAA-MM-DD/<id>.txt   guion y beat usado
"""
import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import beats
import voz

AQUI = Path(__file__).resolve().parent
PLANTILLA = AQUI / 'plantilla'
PIEZAS = AQUI.parent / 'piezas'
PORTADAS = AQUI.parents[2] / 'content' / 'assets' / 'covers'
# Portadas abstractas, sin marcas ni personas (la misma selección que usó placements).
PORTADAS_LIBRES = ['002', '006', '010', '011', '017', '018', '022', '023', '024', '026', '027', '029', '031', '033',
                   '034', '035', '038', '039', '041', '045', '048', '053', '055', '059']
SALIDA = Path(r'E:\777\marketing-videos\bocetos')
PAUSA = 0.15        # silencio tras cada frase
INICIO = 0.10       # la primera palabra no empieza en el frame 0
COLA = 0.50         # margen al final
MUDA = 1.5          # segundos de una escena sin voz (solo imagen), si no trae `segundos`
HYPERFRAMES = 'hyperframes@0.9.44'
BEAT_DB = -17       # volumen del beat bajo la voz


def describir(e):
    """Una línea del guion visual: qué se ve en la escena."""
    d, pz = e.get('datos') or {}, e['pieza']
    if pz == 'chat':
        return f"Chat con {d.get('nombre', 'el artista')}: " + ' / '.join(f"{'yo' if m.get('de') == 'yo' else 'ellos'}: {m['texto'].replace('**', '')}" for m in d.get('mensajes', []))
    if pz == 'finder':
        return f"Finder «{d.get('titulo', 'Beats')}» con {d.get('items', 847)} archivos; el cursor busca" + ('; los archivos salen volando' if d.get('vuelan') is not None else '')
    if pz == 'gallery':
        s = 'Gallery de BeatGaler'
        if d.get('filtrar'):
            s += f"; clic en {' y '.join(d['filtrar'])}; las que no encajan se {'van' if d.get('apagar') == 'desaparecer' else 'oscurecen'}"
        if d.get('seleccionar'):
            s += f"; se seleccionan {d['seleccionar']}" + (' y aparece «Create pack»' if d.get('pack') else '')
        return s
    if pz == 'imagen':
        return 'B-roll: ' + (Path(d['archivo']).name if d.get('archivo') else f"(pendiente) {d.get('pedido', '')}")
    if pz == 'portada':
        return 'Portada a pantalla completa' + (f" con «{d['texto']}»" if d.get('texto') else '') + (f" y el tag {d['tag']}" if d.get('tag') else '')
    if pz == 'cta':
        return 'COMMENT GALER' + (f" + {d['extra']}" if d.get('extra') else '')
    return 'Palabras grandes: ' + (d.get('texto') or e.get('texto') or e['voz']).upper()


def ejecutar(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', **kw)
    if r.returncode:
        sys.exit(f'Falló: {" ".join(map(str, cmd))[:200]}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}')
    return r


def preparar(guion, trabajo):
    escenas = list(guion['escenas'])
    if guion.get('cta'):
        escenas.append(guion['cta'])
    t, salida = INICIO, []
    for i, e in enumerate(escenas):
        mp3 = trabajo / f'voz_{i}.mp3'
        if str(e.get('voz') or '').strip():
            seg, palabras = voz.sintetizar(e['voz'], mp3, guion.get('voz', voz.VOZ), guion.get('velocidad', voz.VELOCIDAD))
        else:                                      # escena muda: solo imagen
            seg, palabras, mp3 = float(e.get('segundos') or MUDA), [], None
        datos = dict(e.get('datos') or {})
        for clave in ('archivo', 'avatar'):          # imágenes (B-roll) que la pieza necesita
            if datos.get(clave):
                origen = Path(datos[clave])
                destino = f'assets/broll/{i}_{clave}{origen.suffix}'
                (trabajo / 'assets' / 'broll').mkdir(parents=True, exist_ok=True)
                shutil.copy(origen, trabajo / destino)
                datos[clave] = destino
        salida.append({'ini': round(t, 3), 'voz': e.get('voz') or '', 'texto': e.get('texto', ''),
                       'pieza': e.get('pieza', 'cta' if e is guion.get('cta') else 'texto'),
                       'datos': datos or None, 'palabras': palabras, 'mp3': mp3.name if mp3 else None})
        t += seg + PAUSA
    for a, b in zip(salida, salida[1:] + [None]):
        a['dur'] = round((b['ini'] if b else t + COLA) - a['ini'], 3)
    return salida, round(t + COLA, 3)


def mezclar(trabajo, escenas, duracion, beat, destino):
    entradas, filtros = [], []
    escenas = [e for e in escenas if e['mp3']]      # las mudas no suenan
    for k, e in enumerate(escenas):
        entradas += ['-i', str(trabajo / e['mp3'])]
        ms = int(e['ini'] * 1000)
        filtros.append(f'[{k}:a]adelay={ms}|{ms},aformat=channel_layouts=stereo[v{k}]')
    n = len(escenas)
    inicio_beat = round(beat['segundos'] * 0.25, 2)
    entradas += ['-ss', str(inicio_beat), '-t', str(duracion), '-i', beat['ruta']]
    filtros.append(''.join(f'[v{k}]' for k in range(n)) + f'amix=inputs={n}:normalize=0,apad,atrim=0:{duracion},asplit=2[voz][llave]')
    filtros.append(f'[{n}:a]aformat=channel_layouts=stereo,volume={BEAT_DB}dB,'
                   f'afade=t=out:st={max(0, duracion - 1)}:d=1[beat]')
    filtros.append('[beat][llave]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[bajo]')
    filtros.append('[voz][bajo]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[out]')
    ejecutar(['ffmpeg', '-v', 'error', '-y', *entradas, '-filter_complex', ';'.join(filtros),
              '-map', '[out]', '-t', str(duracion), '-c:a', 'aac', '-b:a', '160k', str(destino)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('guion')
    ap.add_argument('--semilla', type=int)
    ap.add_argument('--salida', type=Path, default=SALIDA)
    a = ap.parse_args()
    guion = json.loads(Path(a.guion).read_text(encoding='utf-8'))
    vid = guion['id']

    trabajo = AQUI / '.cache' / 'trabajo' / vid
    shutil.rmtree(trabajo, ignore_errors=True)
    shutil.copytree(PLANTILLA, trabajo)
    shutil.copytree(PIEZAS, trabajo / 'piezas')
    shutil.copytree(PORTADAS, trabajo / 'assets' / 'covers')

    escenas, duracion = preparar(guion, trabajo)
    portadas = [f'assets/covers/cover-{n}.jpg' for n in PORTADAS_LIBRES if (PORTADAS / f'cover-{n}.jpg').exists()]
    datos = {'duracion': duracion, 'semilla': a.semilla or 0, 'portadas': portadas,
             'subtitulos': guion.get('subtitulos', True),
             'escenas': [{k: v for k, v in e.items() if k != 'mp3'} for e in escenas]}
    (trabajo / 'boceto.js').write_text('window.BOCETO = ' + json.dumps(datos, ensure_ascii=False) + ';\n', encoding='utf-8')
    html = trabajo / 'index.html'
    scripts = '\n'.join(f'    <script src="piezas/{p.name}"></script>' for p in sorted(PIEZAS.glob('*.js')))
    html.write_text(html.read_text(encoding='utf-8').replace('__DURACION__', str(duracion)).replace('    <!--PIEZAS-->', scripts), encoding='utf-8')

    env = dict(os.environ, HYPERFRAMES_SKIP_SKILLS='1', HYPERFRAMES_NO_UPDATE_CHECK='1')
    npx = shutil.which('npx') or 'npx'
    ejecutar([npx, '--yes', HYPERFRAMES, 'render', '--fps', '15', '-o', 'video.mp4', '--quiet'], cwd=trabajo, env=env)

    beat = beats.elegir(a.semilla)
    mezclar(trabajo, escenas, duracion, beat, trabajo / 'audio.m4a')

    dia = a.salida / dt.date.today().isoformat()
    dia.mkdir(parents=True, exist_ok=True)
    final = dia / f'{vid}.mp4'
    ejecutar(['ffmpeg', '-v', 'error', '-y', '-i', str(trabajo / 'video.mp4'), '-i', str(trabajo / 'audio.m4a'),
              '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy', '-shortest',
              '-movflags', '+faststart', str(final)])
    texto = [f'{vid} · {duracion:.1f} s · beat: {Path(beat["ruta"]).name}', '', 'GUION VISUAL']
    texto += [f'{i + 1}. {describir(e)}' for i, e in enumerate(escenas)]
    texto += ['', 'VOZ'] + [f'[{e["ini"]:5.2f}s] {e["voz"] or "(sin voz)"}' for e in escenas]
    final.with_suffix('.txt').write_text('\n'.join(texto) + '\n', encoding='utf-8')
    print(final)


if __name__ == '__main__':
    main()
