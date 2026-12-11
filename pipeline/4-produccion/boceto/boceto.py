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
PAUSA = 0.2         # silencio entre frases (los audios van recortados: sin silencio propio)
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
    return 'Palabras grandes: ' + (d.get('texto') or e.get('texto') or e.get('voz') or '').upper()


def texto_guion(vid, duracion, escenas, voces, beat=''):
    """El .txt junto al mp4: guion visual (escena: segundo en que empieza) y voz (frase: segundo).
    Los finales usan el mismo formato; la página de revisión lo lee."""
    texto = [f'{vid} · {duracion:.1f} s' + (f' · beat: {beat}' if beat else ''), '', 'GUION VISUAL']
    texto += [f'{i + 1}. [{e["ini"]:5.2f}s] {describir(e)}' for i, e in enumerate(escenas)]
    texto += ['', 'VOZ'] + [f'[{f["ini"]:5.2f}s] {f["texto"] or "(silencio)"}' for f in voces]
    return '\n'.join(texto) + '\n'


def ejecutar(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', **kw)
    if r.returncode:
        sys.exit(f'Falló: {" ".join(map(str, cmd))[:200]}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}')
    return r


def a_pistas(guion):
    """Guion → (frases, escenas) con la voz y las escenas por separado.
    Formato nuevo: `frases` (texto o {"texto": "", "segundos": n} = silencio) y escenas con `frase`/`palabra`
    (empiezan en esa palabra). Formato antiguo: cada escena trae su `voz` (una frase por escena)."""
    if isinstance(guion.get('frases'), list):
        frases = [f if isinstance(f, dict) else {'texto': str(f)} for f in guion['frases']]
        escenas = [dict(e) for e in guion['escenas']]
    else:
        frases, escenas = [], []
        for e in guion['escenas']:
            frases.append({'texto': e.get('voz') or '', **({'segundos': e['segundos']} if e.get('segundos') else {})})
            escenas.append({**e, 'frase': len(frases) - 1, 'palabra': 0})
    if guion.get('cta'):
        c = guion['cta']
        frases.append({'texto': c.get('voz') or '', **({'pausa': c['pausa']} if 'pausa' in c else {})})
        escenas.append({**{k: v for k, v in c.items() if k not in ('voz', 'pausa')}, 'pieza': c.get('pieza', 'cta'),
                        'frase': len(frases) - 1, 'palabra': 0})
    return frases, escenas


def numero(x, minimo, maximo):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and minimo <= x <= maximo else None


def preparar(guion, trabajo):
    """Voz frase a frase (con el instante de cada palabra) y escenas que empiezan en una palabra.
    Una frase puede traer `pausa` (silencio antes de ella; si no, INICIO o PAUSA): mover el audio sin cortarlo.
    Una escena puede traer `desfase` (segundos desde su palabra): cortes que no caen en una palabra."""
    frases, crudas = a_pistas(guion)
    fin, voces = 0.0, []
    for i, f in enumerate(frases):
        pausa = numero(f.get('pausa'), 0, 10)
        t = fin + (pausa if pausa is not None else (INICIO if i == 0 else PAUSA))
        mp3 = trabajo / f'voz_{i}.mp3'
        if str(f.get('texto') or '').strip():
            total, palabras = voz.sintetizar(f['texto'], mp3, guion.get('voz', voz.VOZ), guion.get('velocidad', voz.VELOCIDAD))
            a, b = voz.recorte(mp3, total)        # sin el silencio de delante y de detrás
        else:                                      # silencio: solo imagen
            palabras, mp3 = [], None
            a, b = 0.0, float(f.get('segundos') or MUDA)
        seg = b - a
        voces.append({'texto': f.get('texto') or '', 'ini': round(t, 3), 'fin': round(t + seg, 3), 'mp3': mp3.name if mp3 else None,
                      'audio': [a, b] if mp3 else None,
                      'palabras': [{'texto': p['texto'], 'ini': round(t + max(0.0, p['ini'] - a), 3), 'fin': round(t + min(seg, p['fin'] - a), 3)}
                                   for p in palabras]})
        fin = t + seg
    duracion = round(fin + COLA, 3)

    def instante(e):
        f = voces[min(max(int(e.get('frase') or 0), 0), len(voces) - 1)]
        k = int(e.get('palabra') or 0)
        return f['palabras'][k]['ini'] if 0 < k < len(f['palabras']) else f['ini']

    salida = []
    for i, e in enumerate(crudas):
        datos = dict(e.get('datos') or {})
        for clave in ('archivo', 'avatar'):          # imágenes (B-roll) que la pieza necesita
            if datos.get(clave):
                origen = Path(datos[clave])
                destino = f'assets/broll/{i}_{clave}{origen.suffix}'
                (trabajo / 'assets' / 'broll').mkdir(parents=True, exist_ok=True)
                shutil.copy(origen, trabajo / destino)
                datos[clave] = destino
        desfase = numero(e.get('desfase'), -10, 10) or 0.0
        ini = min(max(instante(e) + desfase, 0.0), duracion - 0.2)
        salida.append({'ini': 0.0 if not salida else round(ini, 3), 'desfase': desfase, 'texto': e.get('texto', ''),
                       'pieza': e.get('pieza') or 'texto', 'datos': datos or None, 'visual': e.get('visual', ''),
                       'frase': e.get('frase', 0), 'palabra': e.get('palabra', 0)})
    salida.sort(key=lambda s: s['ini'])
    salida = [s for k, s in enumerate(salida) if k == 0 or s['ini'] >= salida[k - 1]['ini'] + 0.1]
    todas = [p for f in voces for p in f['palabras']]
    for a, b in zip(salida, salida[1:] + [None]):
        a['dur'] = round((b['ini'] if b else duracion) - a['ini'], 3)
        fin = a['ini'] + a['dur']
        a['palabras'] = [{'texto': p['texto'], 'ini': round(p['ini'] - a['ini'], 3), 'fin': round(p['fin'] - a['ini'], 3)}
                         for p in todas if a['ini'] <= p['ini'] < fin]
        a['voz'] = ' '.join(p['texto'] for p in a['palabras'])
    return salida, voces, duracion


def mezclar(trabajo, voces, duracion, beat, destino):
    entradas, filtros = [], []
    escenas = [e for e in voces if e['mp3']]      # los silencios no suenan
    for k, e in enumerate(escenas):
        entradas += ['-i', str(trabajo / e['mp3'])]
        ms = int(e['ini'] * 1000)
        a, b = e['audio']
        filtros.append(f'[{k}:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,adelay={ms}|{ms},aformat=channel_layouts=stereo[v{k}]')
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
    ap.add_argument('--beat', help='nombre del archivo del beat (al rehacer un video se conserva el suyo)')
    ap.add_argument('--salida', type=Path, default=SALIDA)
    a = ap.parse_args()
    guion = json.loads(Path(a.guion).read_text(encoding='utf-8'))
    vid = guion['id']

    trabajo = AQUI / '.cache' / 'trabajo' / vid
    shutil.rmtree(trabajo, ignore_errors=True)
    shutil.copytree(PLANTILLA, trabajo)
    shutil.copytree(PIEZAS, trabajo / 'piezas')
    shutil.copytree(PORTADAS, trabajo / 'assets' / 'covers')

    escenas, voces, duracion = preparar(guion, trabajo)
    portadas = [f'assets/covers/cover-{n}.jpg' for n in PORTADAS_LIBRES if (PORTADAS / f'cover-{n}.jpg').exists()]
    datos = {'duracion': duracion, 'semilla': a.semilla or 0, 'portadas': portadas,
             'subtitulos': guion.get('subtitulos', True),
             'escenas': escenas}
    (trabajo / 'boceto.js').write_text('window.BOCETO = ' + json.dumps(datos, ensure_ascii=False) + ';\n', encoding='utf-8')
    html = trabajo / 'index.html'
    scripts = '\n'.join(f'    <script src="piezas/{p.name}"></script>' for p in sorted(PIEZAS.glob('*.js')))
    html.write_text(html.read_text(encoding='utf-8').replace('__DURACION__', str(duracion)).replace('    <!--PIEZAS-->', scripts), encoding='utf-8')

    env = dict(os.environ, HYPERFRAMES_SKIP_SKILLS='1', HYPERFRAMES_NO_UPDATE_CHECK='1')
    npx = shutil.which('npx') or 'npx'
    ejecutar([npx, '--yes', HYPERFRAMES, 'render', '--fps', '15', '-o', 'video.mp4', '--quiet'], cwd=trabajo, env=env)

    beat = (beats.por_nombre(a.beat) if a.beat else None) or beats.elegir(a.semilla)
    mezclar(trabajo, voces, duracion, beat, trabajo / 'audio.m4a')

    dia = a.salida / dt.date.today().isoformat()
    dia.mkdir(parents=True, exist_ok=True)
    final = dia / f'{vid}.mp4'
    ejecutar(['ffmpeg', '-v', 'error', '-y', '-i', str(trabajo / 'video.mp4'), '-i', str(trabajo / 'audio.m4a'),
              '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy', '-shortest',
              '-movflags', '+faststart', str(final)])
    final.with_suffix('.txt').write_text(texto_guion(vid, duracion, escenas, voces, Path(beat['ruta']).name), encoding='utf-8')
    tiempos = {'duracion': duracion, 'velocidad': guion.get('velocidad', voz.VELOCIDAD),
               'frases': [{k: f[k] for k in ('texto', 'ini', 'fin', 'audio', 'palabras')} for f in voces],
               'escenas': [{'ini': e['ini'], 'fin': round(e['ini'] + e['dur'], 3), 'frase': e['frase'], 'palabra': e['palabra'],
                            'desfase': e['desfase'], 'visual': describir(e)} for e in escenas]}
    final.with_name(f'{vid}.tiempos.json').write_text(json.dumps(tiempos, ensure_ascii=False), encoding='utf-8')
    print(final)


if __name__ == '__main__':
    main()
