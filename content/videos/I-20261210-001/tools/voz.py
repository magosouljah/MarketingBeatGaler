"""Voz del final: mismas frases y pausas del guion aprobado, a 1,18x, cada frase recortada a su sonido.

    <venv del boceto>/python tools/voz.py

Deja en out/: voz_<i>.mp3 y tiempos.json (frases, palabras y escenas en segundos del video).
Reutiliza pipeline/4-produccion/boceto (voz.py, a_pistas): el final mide igual que el boceto.
"""
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
REPO = AQUI.parents[2]
sys.path.insert(0, str(REPO / 'pipeline' / '4-produccion' / 'boceto'))
import boceto  # noqa: E402
import voz  # noqa: E402

VID = AQUI.name
GUION = REPO / 'fabrica' / 'datos' / 'lotes' / '2026-12-10' / 'guiones' / f'{VID}.json'
VELOCIDAD = '+18%'      # regla fija: voz a 1,15–1,2x
INICIO = 0.10           # la primera palabra no empieza en el frame 0
COLA = 0.35             # margen tras el último sonido
ESCALA = 1.10 / 1.18    # los `desfase` del guion se midieron con la voz a 1,1x


def main():
    out = AQUI / 'out'
    out.mkdir(exist_ok=True)
    guion = json.loads(GUION.read_text(encoding='utf-8'))
    frases, escenas = boceto.a_pistas(guion)
    fin, voces = 0.0, []
    for i, f in enumerate(frases):
        pausa = boceto.numero(f.get('pausa'), 0, 10)
        t = fin + (INICIO if i == 0 else (pausa if pausa is not None else boceto.PAUSA))
        mp3 = out / f'voz_{i}.mp3'
        total, palabras = voz.sintetizar(f['texto'], mp3, voz.VOZ, VELOCIDAD)
        a, b = voz.recorte(mp3, total)
        seg = b - a
        voces.append({'texto': f['texto'], 'ini': round(t, 3), 'fin': round(t + seg, 3), 'mp3': mp3.name, 'audio': [a, b],
                      'palabras': [{'texto': p['texto'], 'ini': round(t + max(0.0, p['ini'] - a), 3),
                                    'fin': round(t + min(seg, p['fin'] - a), 3)} for p in palabras]})
        fin = t + seg
    duracion = round(fin + COLA, 3)
    cortes = []
    for k, e in enumerate(escenas):
        f = voces[int(e.get('frase') or 0)]
        p = int(e.get('palabra') or 0)
        base = f['palabras'][p]['ini'] if 0 < p < len(f['palabras']) else f['ini']
        desfase = (boceto.numero(e.get('desfase'), -10, 10) or 0.0) * ESCALA
        cortes.append({'ini': 0.0 if k == 0 else round(base + desfase, 3), 'frase': e.get('frase', 0), 'palabra': p,
                       'pieza': e.get('pieza')})
    datos = {'id': VID, 'velocidad': VELOCIDAD, 'duracion': duracion, 'frases': voces, 'escenas': cortes}
    (out / 'tiempos.json').write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{duracion} s')
    for c in cortes:
        print(f"  escena {c['ini']:6.3f}  {c['pieza']}")
    for v in voces:
        print(f"  voz    {v['ini']:6.3f}–{v['fin']:6.3f}  {v['texto']}")
        print('         ' + ' '.join(f"{p['texto']}@{p['ini']:.2f}" for p in v['palabras']))


if __name__ == '__main__':
    main()
