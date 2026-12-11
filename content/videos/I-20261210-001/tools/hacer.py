"""Final I-20261210-001: preparar → render → mezcla → entrega.

    python tools/hacer.py preparar      # assets compartidos y js/tiempos.js (antes: tools/voz.py con el venv del boceto)
    python tools/hacer.py fotos 0.5,2.3 # fotogramas sueltos en out/fotos/ (revisión)
    python tools/hacer.py render        # out/video.mp4 (HyperFrames, 1080x1920, 30 fps)
    python tools/hacer.py mezclar       # out/audio.m4a (voz + beat + efectos) y medición de LUFS
    python tools/hacer.py entregar      # mp4 + txt en marketing-videos/finales/<lote>/ y copia con contador de frames
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
REPO = AQUI.parents[2]
VID = AQUI.name
PROY, OUT = AQUI / 'project', AQUI / 'out'
PIEZAS = REPO / 'pipeline' / '4-produccion' / 'piezas'
PORTADAS = REPO / 'content' / 'assets' / 'covers'
SFX = REPO / 'content' / 'videos' / 'protect-music' / 'project' / 'assets' / 'sfx'
DESTINO = Path(r'E:\777\marketing-videos\finales\2026-12-10')
HYPERFRAMES = 'hyperframes@0.9.44'
USADAS = ['006', '011', '017', '022', '023', '026', '027', '035', '039', '041', '045', '053']
FPS = 30


def ejecutar(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', **kw)
    if r.returncode:
        sys.exit(f'Falló: {" ".join(map(str, cmd))[:300]}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}')
    return r


def tiempos():
    t = json.loads((OUT / 'tiempos.json').read_text(encoding='utf-8'))
    g = json.loads((AQUI / 'tools' / 'golpes.json').read_text(encoding='utf-8'))
    S = [e['ini'] for e in t['escenas']]
    inicio = round(g['caida'] - (S[3] + 0.008), 3)       # la caída del beat, en el golpe de «-$2,000»
    golpes = sorted({round(x - inicio, 3) for x in g['kicks'] + g['cajas'] if 0 <= x - inicio <= t['duracion']})
    return t, S, g, inicio, golpes


def golpe(golpes, t, tol):
    m, d = t, tol
    for x in golpes:
        if abs(x - t) <= d:
            m, d = x, abs(x - t)
    return m


def preparar():
    t, S, _, _, golpes = tiempos()
    for sub in ('base', 'assets/fonts'):
        (PROY / 'piezas' / sub).mkdir(parents=True, exist_ok=True)
    for f in ('lib.js', 'base.js', 'base.css'):
        shutil.copy(PIEZAS / 'base' / f, PROY / 'piezas' / 'base' / f)
    shutil.copy(PIEZAS / 'assets' / 'gsap.min.js', PROY / 'piezas' / 'assets' / 'gsap.min.js')
    for f in (PIEZAS / 'assets' / 'fonts').iterdir():
        shutil.copy(f, PROY / 'piezas' / 'assets' / 'fonts' / f.name)
    (PROY / 'assets' / 'covers').mkdir(parents=True, exist_ok=True)
    for n in USADAS:
        shutil.copy(PORTADAS / f'cover-{n}.jpg', PROY / 'assets' / 'covers' / f'cover-{n}.jpg')
    datos = {'dur': t['duracion'], 'S': S, 'golpes': golpes,
             'F': [{'ini': f['ini'], 'fin': f['fin'], 'w': [[p['texto'], p['ini'], p['fin']] for p in f['palabras']]} for f in t['frases']]}
    (PROY / 'js' / 'tiempos.js').write_text('window.T = ' + json.dumps(datos, ensure_ascii=False) + ';\n', encoding='utf-8')
    html = PROY / 'index.html'
    html.write_text(re.sub(r'data-duration="[\d.]+"', f'data-duration="{t["duracion"]}"', html.read_text(encoding='utf-8')), encoding='utf-8')
    print(f'preparado: {t["duracion"]} s, escenas {S}')


def hf(*args):
    env = dict(os.environ, HYPERFRAMES_SKIP_SKILLS='1', HYPERFRAMES_NO_UPDATE_CHECK='1')
    return ejecutar([shutil.which('npx') or 'npx', '--yes', HYPERFRAMES, *args], cwd=PROY, env=env)


def fotos(instantes):
    destino = OUT / 'fotos'
    destino.mkdir(parents=True, exist_ok=True)
    hf('snapshot', '--at', instantes, '--no-end', '--keep', '-o', str(destino))
    print(destino)


def render():
    OUT.mkdir(exist_ok=True)
    hf('render', '--fps', str(FPS), '-o', str(OUT / 'video.tmp.mp4'), '--quiet')
    (OUT / 'video.tmp.mp4').replace(OUT / 'video.mp4')
    print(OUT / 'video.mp4')


def lufs(ruta, filtro=''):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(ruta), '-af', (filtro + ',' if filtro else '') + 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    fin = r.stderr[r.stderr.rfind('Summary:'):]
    return float(re.search(r'I:\s+(-?[\d.]+) LUFS', fin).group(1)), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', fin).group(1))


def mezclar():
    t, S, g, inicio, golpes = tiempos()
    dur = t['duracion']
    W = lambda f, k: t['frases'][f]['palabras'][k]['ini']  # noqa: E731
    ms = lambda x: int(round(max(0, x) * 1000))             # noqa: E731
    ST = 'aresample=48000,aformat=channel_layouts=stereo'
    entradas, filtros, n = [], [], 0
    # 1) voz sola → se mide para colocar el beat respecto a ella
    for f in t['frases']:
        a, b = f['audio']
        entradas += ['-i', str(OUT / f['mp3'])]
        filtros.append(f'[{n}:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,{ST},adelay={ms(f["ini"])}|{ms(f["ini"])}[v{n}]')
        n += 1
    nv = n
    voz = ''.join(f'[v{k}]' for k in range(nv)) + f'amix=inputs={nv}:normalize=0,apad,atrim=0:{dur}'
    ejecutar(['ffmpeg', '-v', 'error', '-y', *entradas, '-filter_complex', ';'.join(filtros) + ';' + voz + '[o]', '-map', '[o]', str(OUT / 'voz.wav')])
    ejecutar(['ffmpeg', '-v', 'error', '-y', '-ss', str(inicio), '-t', str(dur), '-i', g['beat'], '-af', ST, str(OUT / 'beat.wav')])
    l_voz, _ = lufs(OUT / 'voz.wav')
    caida = S[3] + 0.008
    l_beat, _ = lufs(OUT / 'beat.wav', f'atrim=start={caida}')            # el tramo fuerte (tras la caída)
    DISTANCIA = 8.0                                                        # el beat fuerte queda 8 LU bajo la voz (presente, sin tapar)
    gan = round(l_voz - DISTANCIA - l_beat, 2)
    # 2) efectos discretos (síntesis propia de protect-music; pico del whoosh en el corte)
    tM2 = golpe(golpes, W(0, 3), .1); tR = golpe(golpes, W(4, 3), .17); tClic = golpe(golpes, W(6, 1), .08)
    tUne = W(5, 7) - .02; tK = golpe(golpes, W(6, 4), .04)
    efectos = [('pop.wav', tM2, .34), ('pop.wav', S[4] + .05, .30), ('pop.wav', tR, .34),
               ('whoosh_soft.wav', S[1] - .25, .30), ('whoosh_soft.wav', S[2] - .28, .30), ('whoosh_soft.wav', S[4] - .25, .28),
               ('whoosh_soft.wav', S[5] - .25, .26), ('whoosh_a.wav', S[6] - .10, .30), ('whoosh_soft.wav', tK - .1, .24),
               ('thud.wav', caida, .45), ('pop.wav', tUne, .32), ('click.wav', tClic - .015, .38), ('sparkle.wav', tClic + .03, .34)]
    entradas = ['-i', str(OUT / 'voz.wav'), '-i', str(OUT / 'beat.wav')]
    filtros = ['[0:a]asplit=2[voz][llave]',
               f'[1:a]volume={gan}dB,afade=t=in:d=0.03[b0]',
               '[b0][llave]sidechaincompress=threshold=0.05:ratio=2.2:attack=25:release=420:makeup=1[beat]']
    mix = '[voz][beat]'
    for k, (nombre, cuando, vol) in enumerate(efectos):
        entradas += ['-i', str(SFX / nombre)]
        filtros.append(f'[{k + 2}:a]{ST},volume={vol},adelay={ms(cuando)}|{ms(cuando)}[x{k}]')
        mix += f'[x{k}]'
    filtros.append(f'{mix}amix=inputs={len(efectos) + 2}:normalize=0:duration=first,atrim=0:{dur},afade=t=out:st={dur - .2}:d=0.2[pre]')
    ejecutar(['ffmpeg', '-v', 'error', '-y', *entradas, '-filter_complex', ';'.join(filtros), '-map', '[pre]', str(OUT / 'pre.wav')])
    # 3) nivel final: ganancia lineal a -14 LUFS y limitador sin subir el nivel (alimiter level=0)
    l_pre, p_pre = lufs(OUT / 'pre.wav')
    sube = round(-14.0 - l_pre, 2)
    ejecutar(['ffmpeg', '-v', 'error', '-y', '-i', str(OUT / 'pre.wav'), '-af', f'volume={sube}dB,alimiter=limit=0.84:level=0:attack=3:release=60',
              '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', str(OUT / 'audio.m4a')])
    l_fin, p_fin = lufs(OUT / 'audio.m4a')
    medida = {'inicio_beat': inicio, 'voz_lufs': l_voz, 'beat_fuerte_lufs': l_beat, 'ganancia_beat_db': gan, 'pre_lufs': l_pre, 'pre_pico': p_pre,
              'final_lufs': l_fin, 'final_pico_dbfs': p_fin, 'efectos': [[a, round(b, 3), c] for a, b, c in efectos]}
    (OUT / 'mezcla.json').write_text(json.dumps(medida, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in medida.items() if k != 'efectos'}))


VISUAL = [
    'Chat con kvng.rell sobre el beat que le mandaste (dark 3.mp3): «yo that old dark one 👀» / «how much for exclusive + trackouts?»; la cámara salta al segundo mensaje',
    'La onda del beat crece desde el chat y se separa en cuatro pistas de colores con cabezal: DRUMS, 808 / BASS, GUITAR, MELODY',
    'Finder «Beats» con 847 archivos (dark 3 new.flp, dark 3 FINAL.flp…); el cursor busca y los archivos salen volando',
    'Fondo rojo con la caída del beat: -$2,000 gigante y «EXCLUSIVE DEAL» que se tacha',
    'Vuelve el chat: «can\'t find the project 😓» / «nvm bro, got another beat»; la cámara salta a la respuesta',
    'Archivo MP3 «BEAT» con un hueco «?» al lado; llega el archivo «FLP», se juntan y forman una portada con el tag saved together; la portada sale lanzada',
    'Gallery de BeatGaler: la portada cae en la ficha del beat (dark 3, MP3 / WAV / Project); el cursor pone 5 estrellas con chispas; se marcan MP3 y Project; la ficha se cierra y se ve toda la Gallery con el beat a 5 estrellas',
    'COMMENT + GALER sobre la Gallery desenfocada; se escribe «galer» en el campo de comentario; «I\'LL SEND YOU A CODE»; FREE UNTIL 2027',
]


def entregar():
    t, S, _, inicio, _ = tiempos()
    DESTINO.mkdir(parents=True, exist_ok=True)
    final = DESTINO / f'{VID}.mp4'
    ejecutar(['ffmpeg', '-v', 'error', '-y', '-i', str(OUT / 'video.mp4'), '-i', str(OUT / 'audio.m4a'), '-map', '0:v', '-map', '1:a',
              '-c:v', 'copy', '-c:a', 'copy', '-t', str(t['duracion']), '-movflags', '+faststart', str(final)])
    lineas = [f'{VID} · {t["duracion"]:.1f} s · beat: alter ego [162 B].mp3', '', 'GUION VISUAL']
    lineas += [f'{i + 1}. [{s:5.2f}s] {v}' for i, (s, v) in enumerate(zip(S, VISUAL))]
    lineas += ['', 'VOZ'] + [f'[{f["ini"]:5.2f}s] {f["texto"]}' for f in t['frases']]
    final.with_suffix('.txt').write_text('\n'.join(lineas) + '\n', encoding='utf-8')
    rev = DESTINO / 'revision'
    rev.mkdir(exist_ok=True)
    env = dict(os.environ, FONT='piezas/assets/fonts/InterDisplay-Black.otf')
    # 'bash' a secas en Windows resuelve al de WSL (System32), que no entiende rutas E:/; se usa el de Git.
    ejecutar([shutil.which('bash') or 'bash', str(REPO / 'shared' / 'ffmpeg' / 'review_copy.sh').replace('\\', '/'), str(final).replace('\\', '/'),
              str(rev / f'{VID}-frames.mp4').replace('\\', '/')], cwd=PROY, env=env)
    print(final)


if __name__ == '__main__':
    orden = sys.argv[1] if len(sys.argv) > 1 else ''
    if orden == 'fotos':
        fotos(sys.argv[2])
    elif orden in ('preparar', 'render', 'mezclar', 'entregar'):
        globals()[orden]()
    else:
        sys.exit(__doc__)
