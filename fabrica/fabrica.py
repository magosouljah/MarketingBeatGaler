"""Fábrica de videos: ideas → revisión → bocetos → finales → publicar.

    python fabrica/fabrica.py ideas [--fecha F] [--n 100] [--modelo opus]
    python fabrica/fabrica.py revisar [--puerto 5170]
    python fabrica/fabrica.py bocetos [--fecha F] [--solo ID] [--modelo sonnet]
    python fabrica/fabrica.py final ID
    python fabrica/fabrica.py publicar [--fecha F]
    python fabrica/fabrica.py estado

Contrato de datos: fabrica/README.md. Solo biblioteca estándar.
Claude se llama por CLI (`claude -p`, suscripción); las pruebas inyectan un generador falso.
"""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import difflib
import hashlib
import json
import mimetypes
import os
import random
import re
import shutil
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

RAIZ = Path(__file__).resolve().parent
REPO = RAIZ.parent
DATOS = RAIZ / 'datos'
CONOCIMIENTO = RAIZ / 'conocimiento'
PROMPTS = RAIZ / 'prompts'
REVISAR = RAIZ / 'revisar'
PRODUCCION = REPO / 'pipeline' / '4-produccion'
BOCETO = PRODUCCION / 'boceto'
PIEZAS = PRODUCCION / 'piezas'
ESTILO = PRODUCCION / 'ESTILO-REFERENCIAS.md'
VIDEOS = Path(os.environ.get('FABRICA_VIDEOS', r'E:\777\marketing-videos'))

CAMPOS = ('id', 'fuente', 'referencias', 'concepto', 'deseo', 'hook_idea', 'hook_visual', 'loops', 'valor',
          'cuerpo', 'estrategias', 'beatgaler', 'guion_hablado', 'v2', 'cta', 'formato')
OPCIONALES = ('receta', 'prueba', 'modelo')
TEXTOS = ('concepto', 'deseo', 'hook_idea', 'hook_visual', 'valor', 'cuerpo', 'beatgaler', 'guion_hablado', 'cta')
LOOPS_MIN, LOOPS_MAX = 2, 4
PRUEBAS = CONOCIMIENTO / 'pruebas-activas.json'   # pregunta del árbol que se prueba con pares A/B
FUENTES = ('adaptada', 'mezclada', 'propia')
VEREDICTOS = {'idea': ('descartar', 'seguir', 'ajustar'), 'boceto': ('aprobar', 'ajustar'), 'final': ('aprobar', 'ajustar')}
CON_FRASE = ('descartar', 'ajustar')
RE_ID = re.compile(r'^I-\d{8}-\d{3}$')
RE_FECHA = re.compile(r'^\d{4}-\d{2}-\d{2}[A-Za-z0-9_-]*$')
TANDA = 20            # ideas por llamada: un lote normal cabe en una sola, así no se repiten entre tandas
RESEARCH_PY = Path(os.environ.get('FABRICA_RESEARCH_PY', r'E:\777\app\beatgaler-research\instagram-reel-transcriber\venv\Scripts\python.exe'))
RESEARCH_REELS = CONOCIMIENTO / 'research-reels.json'
RE_REEL = re.compile(r'^\d+_[A-Za-z0-9_-]+$')   # id de un reel de Research, p. ej. 2_DdAPkf_MLG0
PARECIDO = 0.85       # ratio difflib a partir del cual dos ideas son la misma
MAX_SECCION = 20000   # caracteres por bloque de conocimiento en un prompt
RENDERS = 2           # renders de boceto a la vez
# Cierre fijo de todos los videos (propietario, 2026-12-10): da códigos en los comentarios.
CTA_VOZ = "Comment galer and I'll send you a code. It's free until 2027."
CTA = {'voz': CTA_VOZ, 'pieza': 'cta', 'datos': {'extra': 'FREE UNTIL 2027'}}
# Comparación de modelos (propietario, 2026-12-10): ideas, guiones y ediciones los hacen los tres, a ciegas,
# y se mide cuál elige él (`fabrica.py modelos`). Los finales, siempre Fable.
MODELOS = {'fable': 'claude-fable-5-2', 'opus': 'claude-opus-5-5', 'sonnet': 'claude-sonnet-5-5'}
COMPARAR = 'comparar'
MODELO_FINAL = MODELOS['fable']
_escritura = threading.Lock()


# ---------- utilidades ----------

def hoy():
    return dt.date.today().isoformat()


def ahora():
    return dt.datetime.now().replace(microsecond=0).isoformat()


def leer(p):
    p = Path(p)
    return p.read_text(encoding='utf-8') if p.is_file() else ''


def leer_csv(p):
    p = Path(p)
    if not p.is_file():
        return []
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def escribir_json(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def recortar(texto, n=MAX_SECCION):
    texto = texto.strip()
    return texto if len(texto) <= n else texto[:n] + '\n[...recortado]'


def comprobar_fecha(f):
    if not RE_FECHA.match(f or ''):
        sys.exit(f'Fecha no válida: {f!r} (AAAA-MM-DD, con sufijo opcional)')
    return f


def plantilla(nombre, valores):
    """Lee fabrica/prompts/<nombre>.md, quita el comentario inicial y sustituye {{MARCADORES}}."""
    texto = re.sub(r'^\s*<!--.*?-->\s*', '', leer(PROMPTS / f'{nombre}.md'), flags=re.S)
    for k, v in valores.items():
        texto = texto.replace('{{' + k + '}}', str(v))
    return texto


def extraer_json(texto):
    """Primer objeto JSON de la respuesta (tolera prosa y ``` alrededor)."""
    texto = re.sub(r'```(?:json)?', '', texto)
    dec = json.JSONDecoder()
    for m in re.finditer(r'[{\[]', texto):
        try:
            return dec.raw_decode(texto[m.start():])[0]
        except json.JSONDecodeError:
            continue
    raise ValueError('la respuesta no contiene JSON')


def claude(prompt, modelo):
    """Generador real: Claude Code por CLI, sin herramientas ni sesión guardada."""
    cmd = [shutil.which('claude') or 'claude', '-p', '--model', modelo, '--tools', '',
           '--output-format', 'text', '--no-session-persistence']
    r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding='utf-8',
                       errors='replace', timeout=900, cwd=RAIZ)
    if r.returncode:
        raise RuntimeError(f'claude falló ({r.returncode}): {(r.stderr or r.stdout)[-500:]}')
    return r.stdout


# ---------- contrato ----------

def validar_idea(d):
    """Errores de una IDEA frente al contrato (lista vacía = válida)."""
    if not isinstance(d, dict):
        return ['no es un objeto']
    err = [f'falta {c}' for c in CAMPOS if c not in d]
    err += [f'sobra {c}' for c in d if c not in CAMPOS + OPCIONALES]
    if err:
        return err
    if not isinstance(d['id'], str) or not RE_ID.match(d['id']):
        err.append(f'id no válido: {d["id"]!r}')
    if d['fuente'] not in FUENTES:
        err.append(f'fuente no válida: {d["fuente"]!r}')
    for c in ('referencias', 'estrategias'):
        if not isinstance(d[c], list) or not all(isinstance(x, str) and x.strip() for x in d[c]):
            err.append(f'{c} debe ser una lista de textos')
    if d['fuente'] == 'propia' and d['referencias']:
        err.append('una idea propia no lleva referencias')
    if d['fuente'] in ('adaptada', 'mezclada') and not d['referencias']:
        err.append(f'una idea {d["fuente"]} necesita referencias')
    for c in TEXTOS:
        if not isinstance(d[c], str) or not d[c].strip():
            err.append(f'{c} vacío')
    if not isinstance(d['v2'], bool):
        err.append('v2 debe ser true/false')
    if d['formato'] != 'hyperframes':
        err.append(f'formato no válido: {d["formato"]!r}')
    lp = d['loops']
    if not (isinstance(lp, list) and LOOPS_MIN <= len(lp) <= LOOPS_MAX
            and all(isinstance(x, dict) and str(x.get('abre') or '').strip() and str(x.get('cierra') or '').strip() for x in lp)):
        err.append(f'loops: {LOOPS_MIN}–{LOOPS_MAX} pasos con abre y cierra')
    if 'prueba' in d:
        pr = d['prueba']
        if not (isinstance(pr, dict) and pr.get('version') in ('A', 'B')
                and all(isinstance(pr.get(k), str) and pr[k].strip() for k in ('pregunta', 'variable', 'par'))):
            err.append('prueba: pregunta, variable, par y version A|B')
    if 'modelo' in d and not (isinstance(d['modelo'], str) and d['modelo'].strip()):
        err.append('modelo: texto')
    return err


def validar_lote(lote):
    if not isinstance(lote, dict) or set(lote) != {'fecha', 'generador', 'ideas'}:
        return ['el lote debe tener fecha, generador e ideas']
    err = []
    if not re.match(r'^\d{4}-\d{2}-\d{2}$', str(lote['fecha'])):
        err.append('fecha del lote no válida')
    vistos, pares = set(), {}
    for i in lote['ideas']:
        err += [f'{i.get("id", "?")}: {e}' for e in validar_idea(i)]
        if i.get('id') in vistos:
            err.append(f'id repetido: {i["id"]}')
        vistos.add(i.get('id'))
        if isinstance(i.get('prueba'), dict):
            pares.setdefault(i['prueba'].get('par'), []).append(i['prueba'].get('version'))
    err += [f'par {k} incompleto: {sorted(v)}' for k, v in pares.items() if sorted(v) != ['A', 'B']]
    return err


def validar_decision(d):
    if not isinstance(d, dict):
        return ['no es un objeto']
    err = [f'falta {c}' for c in ('fecha', 'id', 'etapa', 'veredicto') if c not in d]
    if err:
        return err
    try:
        dt.datetime.fromisoformat(d['fecha'])
    except (TypeError, ValueError):
        err.append('fecha no válida')
    if not isinstance(d['id'], str) or not RE_ID.match(d['id']):
        err.append('id no válido')
    if d['etapa'] not in VEREDICTOS:
        err.append('etapa no válida')
    elif d['veredicto'] not in VEREDICTOS[d['etapa']]:
        err.append(f'veredicto no válido para {d["etapa"]}')
    if d['veredicto'] in CON_FRASE and not str(d.get('frase') or '').strip():
        err.append(f'«{d["veredicto"]}» necesita frase')
    if 'momento' in d:
        m = d['momento']
        ok = isinstance(m, dict) and all(isinstance(m.get(k), (int, float)) and not isinstance(m.get(k), bool) for k in ('desde', 'hasta'))
        if not ok or m['desde'] < 0 or m['hasta'] < m['desde'] or d['etapa'] == 'idea':
            err.append('momento: {desde, hasta} en segundos, solo en boceto o final')
    return err


RE_ESCENA = re.compile(r'^\[\s*([\d.]+)s\]\s*(.+)$')
RE_VISUAL = re.compile(r'^(\d+)\.\s+(?:\[\s*([\d.]+)s\]\s*)?(.*)$')


def escenas_txt(texto):
    """[(segundo, frase)] de la voz del .txt que boceto.py y los finales dejan junto al mp4."""
    return [(float(m.group(1)), m.group(2).strip()) for m in map(RE_ESCENA.match, texto.splitlines()) if m]


def leer_txt_video(texto):
    """(duración, [(segundo o None, guion visual)], [(segundo, frase)]) del .txt junto al mp4.
    Guion visual «N. [ 2.24s] …» (el segundo falta en los .txt antiguos); voz «[ 2.24s] frase»."""
    lineas = texto.splitlines()
    m = re.search(r'·\s*([\d.]+)\s*s\b', lineas[0]) if lineas else None
    visual, zona, voces = [], None, []
    for linea in lineas:
        s = linea.strip()
        if s in ('GUION VISUAL', 'VOZ'):
            zona = s
        elif zona == 'GUION VISUAL' and s:
            v = RE_VISUAL.match(s)
            if v:
                visual.append((float(v.group(2)) if v.group(2) else None, v.group(3)))
            elif visual:      # una pieza de texto con salto de línea sigue en la línea de abajo
                visual[-1] = (visual[-1][0], visual[-1][1] + ' / ' + s)
        elif zona == 'VOZ' and (r := RE_ESCENA.match(s)):
            voces.append((float(r.group(1)), '' if r.group(2) in ('(sin voz)', '(silencio)') else r.group(2).strip()))
    if not any(s.strip() == 'VOZ' for s in lineas):     # sin cabeceras: cada «[ 2.24s] …» es voz
        voces = [(x, '' if v in ('(sin voz)', '(silencio)') else v) for x, v in escenas_txt(texto)]
    return (float(m.group(1)) if m else None), visual, voces


def texto_frase(d, guion_visual=''):
    """Frase del propietario lista para un prompt; si señala un momento, dice qué se ve y qué se oye en él."""
    m = d.get('momento')
    if not m:
        return d['frase']
    _, visual, voces = leer_txt_video(guion_visual)

    def dentro(pista):
        return [linea for k, (t, linea) in enumerate(pista)
                if t <= m['hasta'] and (pista[k + 1][0] if k + 1 < len(pista) else float('inf')) > m['desde']]
    partes = []
    if visual and all(t is not None for t, _ in visual):
        if v := dentro(visual):
            partes.append('on screen: ' + ' / '.join(v))
        if o := dentro(voces):
            partes.append('voice: ' + ' / '.join(o))
    elif o := dentro(voces):
        partes.append('on screen then: ' + ' / '.join(o))
    donde = f' ({"; ".join(partes)})' if partes else ''
    return f'[{m["desde"]:.1f}–{m["hasta"]:.1f} s{donde}] {d["frase"]}'


def leer_decisiones(ruta=None):
    """Todas las decisiones válidas, en orden de archivo."""
    ruta = Path(ruta or DATOS / 'decisiones.jsonl')
    salida = []
    for linea in leer(ruta).splitlines():
        try:
            d = json.loads(linea)
        except json.JSONDecodeError:
            continue
        if not validar_decision(d):
            salida.append(d)
    return salida


def ultimas(decisiones):
    """{(id, etapa): decisión}: la última por (id, etapa) manda."""
    return {(d['id'], d['etapa']): d for d in decisiones}


def anotar(decision, ruta=None):
    d = {'fecha': decision.get('fecha') or ahora(), 'id': decision.get('id'), 'etapa': decision.get('etapa'),
         'veredicto': decision.get('veredicto')}
    if str(decision.get('frase') or '').strip():
        d['frase'] = decision['frase'].strip()
    if decision.get('momento') is not None:
        m = decision['momento']
        d['momento'] = {k: round(float(m[k]), 2) for k in ('desde', 'hasta')} if isinstance(m, dict) and all(
            isinstance(m.get(k), (int, float)) for k in ('desde', 'hasta')) else m
    err = validar_decision(d)
    if err:
        raise ValueError('; '.join(err))
    ruta = Path(ruta or DATOS / 'decisiones.jsonl')
    with _escritura:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        with ruta.open('a', encoding='utf-8') as f:
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
    return d


# ---------- lotes ----------

def carpeta(fecha):
    return DATOS / 'lotes' / fecha


def leer_json(p):
    try:
        return json.loads(p.read_text(encoding='utf-8')) if p.is_file() else None
    except ValueError:
        return None


def leer_lote(fecha):
    p = carpeta(fecha) / 'ideas.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.is_file() else None


def lotes():
    base = DATOS / 'lotes'
    return sorted(p.name for p in base.iterdir() if (p / 'ideas.json').is_file()) if base.is_dir() else []


def buscar_idea(vid):
    for f in reversed(lotes()):
        for i in leer_lote(f)['ideas']:
            if i['id'] == vid:
                return f, i
    sys.exit(f'No encuentro la idea {vid} en datos/lotes/')


def lote_cerrado(ideas, ult):
    """Cerrado = todas las ideas tienen decisión de etapa idea (al cerrar se anotan las no marcadas como seguir)."""
    return bool(ideas) and all((i['id'], 'idea') in ult for i in ideas)


def cerrar_lote(fecha):
    lote = leer_lote(fecha) or {'ideas': []}
    ult = ultimas(leer_decisiones())
    n = 0
    for i in lote['ideas']:
        if (i['id'], 'idea') not in ult:
            anotar({'id': i['id'], 'etapa': 'idea', 'veredicto': 'seguir'})
            n += 1
    return n


# ---------- conocimiento ----------

def reels_research():
    """Reels de la biblioteca de Research (exportados por research.py), por id."""
    d = leer_json(RESEARCH_REELS) or {}
    return {r['id']: r for r in d.get('reels', [])}


def actualizar_research(max_horas=24):
    """Refresca la copia de Research si tiene más de un día. Si falla, sigue con la que hay."""
    if RESEARCH_REELS.is_file() and (dt.datetime.now().timestamp() - RESEARCH_REELS.stat().st_mtime) < max_horas * 3600:
        return
    if not RESEARCH_PY.is_file():
        print('Aviso: no encuentro el Python de Research; uso la copia guardada.', file=sys.stderr)
        return
    r = subprocess.run([str(RESEARCH_PY), str(RAIZ / 'research.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print((r.stdout or r.stderr).strip()[-300:], file=sys.stderr if r.returncode else sys.stdout)


def texto_reels(reels):
    """Una línea por reel: lo que el modelo necesita para adaptar su mecanismo."""
    def k(v):
        return f'{v / 1000:.0f}k' if isinstance(v, (int, float)) and v >= 1000 else str(v or '?')
    filas = []
    for r in sorted(reels.values(), key=lambda x: (x['fuente'] != 'reference', -(x['alcance_x'] or 0))):
        filas.append(' | '.join([
            r['id'], '@' + str(r['creador']), 'nuestro' if r['fuente'] == 'own' else 'referencia',
            f'{k(r["vistas"])} vistas', f'x{(r["alcance_x"] or 0):.1f} seguidores', str(r['banda']),
            f'{r["formato"]}/{r["estructura"]}', 'HOOK: ' + (r['hook'] or '(sin hook)'),
            'QUÉ ES: ' + (r['resumen'] or (r['transcripcion'] or '')[:200])]))
    return '\n'.join(filas)


def conocimiento():
    recetas = sorted((CONOCIMIENTO / 'recetas').glob('*.md')) if (CONOCIMIENTO / 'recetas').is_dir() else []
    reels = reels_research()
    return {
        'comprador': leer(CONOCIMIENTO / 'comprador.md'),
        'arbol': leer(CONOCIMIENTO / 'ARBOL.md'),
        'como_habla': leer(CONOCIMIENTO / 'como-habla.md'),
        'loops': leer(CONOCIMIENTO / 'loops-referencias.md'),
        'prueba': prueba_activa(),
        'estrategias': leer(CONOCIMIENTO / 'estrategias-retencion.csv'),
        'referencias': texto_reels(reels),
        'recetas': '\n\n'.join(f'### {p.stem}\n{leer(p).strip()}' for p in recetas),
        'estilo': leer(ESTILO),
        'ids_estrategias': {r['id'] for r in leer_csv(CONOCIMIENTO / 'estrategias-retencion.csv') if r.get('id')},
        'ids_referencias': set(reels),
    }


def opiniones(n=60):
    """Frases del propietario (descartes y ajustes) con el concepto al que se refieren."""
    conceptos = {}
    for f in lotes():
        for i in leer_lote(f)['ideas']:
            conceptos[i['id']] = i['concepto']
    lineas = []
    for d in leer_decisiones():
        if d['veredicto'] in CON_FRASE:
            lineas.append(f'- [{d["etapa"]} {d["veredicto"]}] «{conceptos.get(d["id"], d["id"])}» → {d["frase"]}')
    return '\n'.join(lineas[-n:])


def recetas_disponibles():
    d = CONOCIMIENTO / 'recetas'
    return sorted(p.stem for p in d.glob('*.md') if p.stem != 'README') if d.is_dir() else []


def receta(nombre):
    """Base común (recetas/README.md) + la receta de la idea, si tiene una."""
    base = leer(CONOCIMIENTO / 'recetas' / 'README.md').strip()
    propia = leer(CONOCIMIENTO / 'recetas' / f'{nombre}.md').strip() if nombre in recetas_disponibles() else ''
    return '\n\n'.join(x for x in (base, propia) if x)


def o_nada(texto, aviso='(aún no hay)'):
    return recortar(texto) if texto.strip() else aviso


# ---------- ideas ----------

def reparto(n, hay_referencias=True):
    """50 % adaptadas, 25 % mezcladas, 25 % propias (todo propio si no hay referencias)."""
    if not hay_referencias:
        return 0, 0, n
    a, m = round(n * 0.5), round(n * 0.25)
    return a, m, n - a - m


def tandas(n):
    return [min(TANDA, n - k) for k in range(0, n, TANDA)]


def prueba_activa():
    """{"pares": 4, "pregunta": "B5", "titulo", "variable", "A", "B"} o None si no hay prueba activa."""
    try:
        d = json.loads(leer(PRUEBAS) or 'null')
    except json.JSONDecodeError:
        return None
    return d if isinstance(d, dict) and d.get('pares') and all(d.get(k) for k in ('pregunta', 'variable', 'A', 'B')) else None


def pares_de(cantidad, prueba):
    """Pares A/B que caben en una tanda: los pedidos, sin pasar de la mitad de la tanda."""
    return min(int(prueba['pares']), cantidad // 2) if prueba else 0


def texto_prueba(prueba, pares):
    if not pares:
        return '(no A/B test in this batch: write 0 pair ideas)'
    return (f'Tree question {prueba["pregunta"]}: {prueba.get("titulo", "")}\n'
            f'The ONLY difference between A and B: {prueba["variable"]}\n'
            f'- Version A: {prueba["A"]}\n- Version B: {prueba["B"]}')


def prompt_ideas(numero, cantidad, con, pares=None):
    if pares is None:
        pares = pares_de(cantidad, con.get('prueba')) if numero == 1 else 0
    a, m, p = reparto(cantidad - 2 * pares, bool(con['ids_referencias']))
    return plantilla('ideas', {
        'TANDA': numero, 'CANTIDAD': cantidad, 'ADAPTADAS': a, 'MEZCLADAS': m, 'PROPIAS': p,
        'PARES': pares, 'IDEAS_PAR': 2 * pares, 'PRUEBA': texto_prueba(con.get('prueba'), pares),
        'ARBOL': o_nada(con.get('arbol', '')), 'COMO_HABLA': o_nada(con.get('como_habla', '')),
        'LOOPS': o_nada(con.get('loops', '')),
        'COMPRADOR': o_nada(con['comprador']), 'ESTRATEGIAS': o_nada(con['estrategias']),
        'REFERENCIAS': o_nada(con['referencias'], '(no references yet: all ideas are `propia`)'),
        'RECETAS': o_nada(con['recetas']), 'ESTILO': o_nada(con['estilo']),
        'DESCARTES': o_nada(opiniones(), '(none yet)')})


def normalizar(cruda, con):
    """Idea del modelo → idea del contrato (sin id). Devuelve None si no se puede salvar."""
    if not isinstance(cruda, dict):
        return None
    i = {c: cruda.get(c) for c in CAMPOS if c not in ('id', 'formato')}
    for c in TEXTOS:
        i[c] = str(i[c] or '').strip()
    i['referencias'] = [str(x).strip() for x in (i['referencias'] or []) if str(x).strip()]
    i['estrategias'] = [str(x).strip() for x in (i['estrategias'] or []) if str(x).strip()]
    if con['ids_estrategias']:
        i['estrategias'] = [x for x in i['estrategias'] if x in con['ids_estrategias']]
    # Solo reels reales de Research: se quita cualquier referencia que no exista
    i['referencias'] = [x for x in i['referencias'] if x in con['ids_referencias']]
    if i['fuente'] == 'propia':
        i['referencias'] = []
    i['v2'] = i['v2'] is True
    i['formato'] = 'hyperframes'
    i['loops'] = [{'abre': str(x.get('abre') or '').strip(), 'cierra': str(x.get('cierra') or '').strip()}
                  for x in (i['loops'] or []) if isinstance(x, dict)]
    pr = cruda.get('prueba')
    if isinstance(pr, dict) and pr.get('version') in ('A', 'B') and con.get('prueba'):
        i['prueba'] = {'pregunta': con['prueba']['pregunta'], 'variable': con['prueba']['variable'],
                       'par': str(pr.get('par') or '').strip(), 'version': pr['version'],
                       'como': con['prueba'][pr['version']]}
    nombre = str(cruda.get('receta') or '').strip()
    i['receta'] = nombre if nombre in recetas_disponibles() else ''
    return i


def clave(i):
    return f'{i["concepto"]} {i["hook_idea"]}'.lower()


def quitar_parecidas(ideas, umbral=PARECIDO):
    salida = []
    for i in ideas:
        if all(difflib.SequenceMatcher(None, clave(i), clave(j)).ratio() < umbral for j in salida):
            salida.append(i)
    return salida


def pares_completos(ideas):
    """Ideas libres + pares A/B completos (renumerados P1, P2...). Un par al que le falta una versión se quita."""
    libres, grupos = [], {}
    for i in ideas:
        if 'prueba' in i:     # cada modelo numera sus pares: el par es (modelo, par)
            grupos.setdefault((i.get('modelo'), i['prueba']['par']), {})[i['prueba']['version']] = i
        else:
            libres.append(i)
    pares = []
    for k, g in enumerate((g for g in grupos.values() if set(g) == {'A', 'B'}), 1):
        for v in ('A', 'B'):
            pares.append({**g[v], 'prueba': {**g[v]['prueba'], 'par': f'P{k}'}})
    return pares, libres


def prompt_revisor(ideas):
    return plantilla('revisor', {'IDEAS': json.dumps(ideas, ensure_ascii=False, indent=1)})


def aplicar_revision(ideas, revision, con):
    """Aplica el veredicto del revisor: pasa → igual; corregida y válida → la corregida (conserva la prueba);
    si no, fuera. Un veredicto que falta deja la idea como estaba."""
    veredictos = {}
    for r in (revision.get('ideas') if isinstance(revision, dict) else None) or []:
        if isinstance(r, dict) and isinstance(r.get('indice'), int):
            veredictos[r['indice']] = r
    salida, quitadas = [], []
    for k, i in enumerate(ideas):
        r = veredictos.get(k)
        if not r or r.get('pasa') is True:
            salida.append(i)
            continue
        c = normalizar({**i, **r['corregida']}, con) if isinstance(r.get('corregida'), dict) else None
        if c is not None:
            for k in ('prueba', 'modelo'):
                if k in i:
                    c[k] = i[k]
            c['fuente'], c['referencias'] = i['fuente'], i['referencias']
        if c is not None and not validar_idea({'id': 'I-00000000-000', **c}):
            salida.append(c)
        else:
            quitadas.append(f'{i["concepto"][:60]} → {r.get("motivo", "")}')
    return salida, quitadas


def revisar_ideas(ideas, modelo, llm, prompts, con):
    """Una pasada del revisor sobre el lote. Si falla, el lote sigue sin revisar (se avisa)."""
    if not ideas:
        return ideas
    texto = prompt_revisor(ideas)
    prompts.mkdir(parents=True, exist_ok=True)
    (prompts / 'revisor.md').write_text(texto, encoding='utf-8')
    try:
        resp = llm(texto, modelo)
        (prompts / 'revisor.respuesta.txt').write_text(resp, encoding='utf-8')
        salida, quitadas = aplicar_revision(ideas, extraer_json(resp), con)
    except Exception as e:  # noqa: BLE001 — el lote vale aunque el revisor falle
        print(f'revisor falló, lote sin revisar: {e}', file=sys.stderr)
        return ideas
    for q in quitadas:
        print(f'quitada por el revisor: {q}', file=sys.stderr)
    return salida


def modelos_de(modelo):
    """`comparar` → los tres modelos; un alias (fable/opus/sonnet) o un id → ese."""
    return list(MODELOS.values()) if modelo == COMPARAR else [MODELOS.get(modelo, modelo)]


def repartir(n, partes):
    """n en `partes` trozos casi iguales (20 en 3 → 7, 7, 6)."""
    return [n // partes + (k < n % partes) for k in range(partes)]


def generar_ideas(fecha, n, modelo, llm=claude, hilos=4, refrescar=True, revisor=True):
    """Lote de n ideas. Con `comparar` cada modelo escribe su parte (y la revisa él mismo) y el lote se
    baraja: el propietario no sabe de quién es cada idea; `modelo` queda guardado en cada una."""
    destino = carpeta(fecha) / 'ideas.json'
    if destino.exists():
        sys.exit(f'Ya existe {destino}; bórralo o usa otra --fecha.')
    if refrescar:
        actualizar_research()
    con = conocimiento()
    prompts = carpeta(fecha) / 'prompts'
    prompts.mkdir(parents=True, exist_ok=True)
    modelos = modelos_de(modelo)
    cuantas = repartir(n, len(modelos))
    pares = repartir(pares_de(n, con.get('prueba')), len(modelos))
    trabajos = []     # (modelo, nombre de la tanda, cantidad, pares)
    for m, c, p in zip(modelos, cuantas, pares):
        for k, cant in enumerate(tandas(c), 1):
            nombre = f'{k}' if len(modelos) == 1 else f'{m}-{k}'
            trabajos.append((m, nombre, cant, min(p, cant // 2) if k == 1 else 0))

    def una(m, nombre, cantidad, p):
        texto = prompt_ideas(nombre, cantidad, con, p)
        (prompts / f'ideas-tanda-{nombre}.md').write_text(texto, encoding='utf-8')
        for intento in (1, 2):
            try:
                resp = llm(texto, m)
                (prompts / f'ideas-tanda-{nombre}.respuesta.txt').write_text(resp, encoding='utf-8')
                datos = extraer_json(resp)
                return [(m, x) for x in (datos.get('ideas', []) if isinstance(datos, dict) else datos)]
            except Exception as e:  # noqa: BLE001 — se reintenta una vez y se informa
                print(f'tanda {nombre}, intento {intento}: {e}', file=sys.stderr)
        return []

    with cf.ThreadPoolExecutor(hilos) as ex:
        crudas = [x for r in ex.map(lambda t: una(*t), trabajos) for x in r]

    por_modelo, prefijo = {m: [] for m in modelos}, fecha[:10].replace('-', '')
    for m, c in crudas:
        i = normalizar(c, con)
        if i is None:
            continue
        if len(modelos) > 1:
            i['modelo'] = m
        err = validar_idea({'id': f'I-{prefijo}-000', **i})
        if err:
            print(f'descartada por contrato: {"; ".join(err)}', file=sys.stderr)
            continue
        por_modelo[m].append(i)
    if revisor:     # cada modelo revisa lo suyo: así la idea sigue siendo de quien la escribió
        with cf.ThreadPoolExecutor(hilos) as ex:
            revisadas = list(ex.map(lambda m: revisar_ideas(por_modelo[m], m, llm, prompts / (m if len(modelos) > 1 else ''), con), modelos))
        por_modelo = dict(zip(modelos, revisadas))
    validas = [i for m in modelos for i in por_modelo[m]]
    pares_ok, libres = pares_completos(validas)
    libres = quitar_parecidas(libres)
    if len(modelos) > 1:      # a ciegas: ni el orden delata al modelo
        azar = random.Random(fecha)
        grupos = [pares_ok[k:k + 2] for k in range(0, len(pares_ok), 2)]
        azar.shuffle(grupos)
        azar.shuffle(libres)
        pares_ok = [i for g in grupos for i in g]
    unicas = pares_ok + libres
    ideas = [{'id': f'I-{prefijo}-{k:03d}', **i} for k, i in enumerate(unicas, 1)]
    lote = {'fecha': fecha[:10], 'generador': 'claude-cli', 'ideas': ideas}
    err = validar_lote(lote)
    if err:
        sys.exit('Lote no válido: ' + '; '.join(err[:5]))
    escribir_json(destino, lote)
    cuenta = ', '.join(f'{m}: {sum(i.get("modelo") == m for i in ideas)}' for m in modelos) if len(modelos) > 1 else ''
    print(f'{len(ideas)} ideas, {len(pares_ok) // 2} pares A/B ({len(crudas)} recibidas) {cuenta} → {destino}')
    return lote


# ---------- guiones y bocetos ----------

def piezas_disponibles():
    return sorted(p.stem for p in PIEZAS.glob('*.js'))


def prompt_guion(idea, previo=None, frases=()):
    ajuste = ''
    if previo or frases:
        ajuste = ('\n## Owner adjustments (they override the idea and its `guion_hablado`: change the words or how the idea is told as they say'
                  + (', rewriting the previous script' if previo else '') + ')\n'
                  + '\n'.join(f'- {f}' for f in frases)
                  + ('\nPrevious script:\n' + json.dumps(previo, ensure_ascii=False) if previo else ''))
    return plantilla('guion', {
        'ID': idea['id'], 'IDEA': json.dumps(idea, ensure_ascii=False, indent=1),
        'PIEZAS': leer(PIEZAS / 'README.md'), 'NOMBRES_PIEZAS': ', '.join(piezas_disponibles()),
        'EJEMPLO': leer(BOCETO / 'ejemplos' / 'ejemplo.json'),
        'RECETA': o_nada(receta(idea.get('receta', ''))), 'ESTILO': o_nada(leer(ESTILO)),
        'AJUSTE': ajuste})


def a_pistas(g):
    """Guion → (frases, escenas): la voz y las escenas por separado, con el cierre al final (`cta: True`).
    Formato nuevo: `frases` y escenas con `frase`/`palabra` (empiezan en esa palabra).
    Formato antiguo: cada escena trae su `voz` (una frase por escena)."""
    if isinstance(g.get('frases'), list):
        frases = list(g['frases'])
        escenas = [dict(e) for e in g['escenas'] if isinstance(e, dict)]
    else:
        frases, escenas = [], []
        for e in g.get('escenas') or []:
            if not isinstance(e, dict):
                continue
            v = str(e.get('voz') or '').strip()
            if not v and not e.get('pieza'):
                continue
            frases.append(v or {'texto': '', 'segundos': e.get('segundos', 1.5)})
            escenas.append({**{k: x for k, x in e.items() if k != 'voz'}, 'frase': len(frases) - 1, 'palabra': 0})
    if g.get('cta'):
        voz = str(g['cta'].get('voz') or CTA_VOZ)
        frases.append({'texto': voz, 'pausa': g['cta']['pausa']} if numero(g['cta'].get('pausa'), 0, 10) is not None else voz)
        escenas.append({**{k: x for k, x in g['cta'].items() if k not in ('voz', 'pausa')}, 'pieza': 'cta',
                        'frase': len(frases) - 1, 'palabra': 0, 'cta': True})
    return frases, escenas


def texto_de(f):
    return f.get('texto', '') if isinstance(f, dict) else str(f or '')


def es_entero(x):
    return isinstance(x, int) and not isinstance(x, bool)


def numero(x, minimo, maximo):
    """x si es un número en [minimo, maximo]; si no, None."""
    return round(float(x), 3) if isinstance(x, (int, float)) and not isinstance(x, bool) and minimo <= x <= maximo else None


def con_tiempo(base, /, **campos):
    """base más los campos de tiempo válidos (pausa de una frase, desfase de una escena...); los None se omiten."""
    return {**base, **{k: v for k, v in campos.items() if v is not None}}


def ordenar_escenas(escenas, frases):
    """Escenas en el orden de la voz, una por palabra de arranque (gana la última), la primera desde el inicio."""
    por_ancla = {}
    for e in escenas:
        f = e['frase'] if es_entero(e.get('frase')) and 0 <= e['frase'] < len(frases) else None
        if f is None:
            continue
        n = len(texto_de(frases[f]).split())
        w = e['palabra'] if es_entero(e.get('palabra')) and 0 <= e['palabra'] < max(n, 1) else 0
        d = numero(e.get('desfase'), -10, 10) or 0.0
        por_ancla[(f, w, d)] = {**e, 'frase': f, 'palabra': w}
    salida = [por_ancla[k] for k in sorted(por_ancla)]
    if salida:
        salida[0] = {**salida[0], 'frase': 0, 'palabra': 0}
    return salida


def voz_de_escenas(frases, escenas):
    """Lo que se oye durante cada escena (escenas ya ordenadas)."""
    palabras = [(f, w, p) for f, fr in enumerate(frases) for w, p in enumerate(texto_de(fr).split())]
    salida = []
    for k, e in enumerate(escenas):
        sig = (escenas[k + 1]['frase'], escenas[k + 1]['palabra']) if k + 1 < len(escenas) else (len(frases), 0)
        salida.append(' '.join(p for f, w, p in palabras if (e['frase'], e['palabra']) <= (f, w) < sig))
    return salida


def validar_guion(g, vid, piezas=None, cta_fija=True):
    """Deja el guion en el formato de boceto.py: `frases` (la voz) y `escenas` que empiezan en una palabra
    (`frase`, `palabra`), más `cta`. Acepta el formato antiguo (una frase por escena). Una pieza que no existe
    pasa a `texto`. Con cta_fija el cierre es siempre CTA; sin ella (edición del propietario) se respeta su voz."""
    piezas = set(piezas or piezas_disponibles())
    if not isinstance(g, dict) or not isinstance(g.get('escenas'), list):
        raise ValueError('el guion no tiene escenas')
    frases, escenas = a_pistas({k: v for k, v in g.items() if k != 'cta'})
    limpias, mapa = [], {}
    for k, f in enumerate(frases):
        t = texto_de(f).strip()
        seg = f.get('segundos') if isinstance(f, dict) else None
        pausa = numero(f.get('pausa'), 0, 10) if isinstance(f, dict) else None
        if t:
            limpias.append(con_tiempo({'texto': t}, pausa=pausa) if pausa is not None else t)
        elif isinstance(seg, (int, float)) and not isinstance(seg, bool) and 0.3 <= seg <= 10:
            limpias.append(con_tiempo({'texto': '', 'segundos': seg}, pausa=pausa))
        else:
            continue
        mapa[k] = len(limpias) - 1
    if not limpias:
        raise ValueError('el guion no tiene voz')

    def destino(k):    # una frase quitada pasa su escena a la siguiente que queda
        return next((mapa[j] for j in range(k, len(frases)) if j in mapa), None) if es_entero(k) else None

    def pieza(e, es_cta=False):
        nombre = e.get('pieza') or ('cta' if es_cta else 'texto')
        datos = e.get('datos') if isinstance(e.get('datos'), dict) else {}
        if nombre not in piezas:
            nombre, datos = 'texto', ({'texto': datos['texto']} if isinstance(datos.get('texto'), str) else {})
        datos = dict(datos)
        if nombre == 'imagen' and datos.get('archivo') and not Path(datos['archivo']).is_file():
            datos = {'pedido': datos.get('pedido') or Path(str(datos['archivo'])).stem}
        if datos.get('avatar') and not Path(datos['avatar']).is_file():
            datos.pop('avatar')
        s = {'pieza': nombre}
        for k in ('texto', 'visual'):
            if e.get(k):
                s[k] = str(e[k])
        if datos:
            s['datos'] = datos
        return s

    escenas = ordenar_escenas([con_tiempo({**pieza(e), 'frase': destino(e.get('frase')), 'palabra': e.get('palabra', 0)},
                                          desfase=numero(e.get('desfase'), -10, 10) or None) for e in escenas], limpias)
    if not escenas:
        raise ValueError('el guion no tiene escenas válidas')
    cta = g.get('cta') if isinstance(g.get('cta'), dict) else None
    if cta_fija or not cta or not str(cta.get('voz') or '').strip():
        cta = json.loads(json.dumps(CTA))
    else:
        cta = con_tiempo({'voz': str(cta['voz']).strip(), **pieza(cta, True)}, pausa=numero(cta.get('pausa'), 0, 10),
                         desfase=numero(cta.get('desfase'), -10, 10) or None)
        cta.pop('visual', None)
    salida = {'id': vid, 'frases': limpias, 'escenas': escenas, 'cta': cta}
    for k in ('voz', 'velocidad', 'subtitulos', 'modelo'):
        if k in g:
            salida[k] = g[k]
    return salida


def momento(fecha_iso):
    return dt.datetime.fromisoformat(fecha_iso).timestamp()


def pendientes_boceto(ideas, ult, guion_mtime, hay_mp4, solo=None):
    """[(id, motivo)] con motivo `nuevo` (sin guion), `ajustar` (ajuste posterior al guion) o `render` (falta el mp4)."""
    cerrado = lote_cerrado(ideas, ult)
    salida = []
    for i in ideas:
        vid = i['id']
        if solo and vid != solo:
            continue
        d = ult.get((vid, 'idea'))
        if d and d['veredicto'] == 'descartar':
            continue
        if not d and not (cerrado or solo):
            continue
        b = ult.get((vid, 'boceto'))
        if b and b['veredicto'] == 'aprobar':
            continue
        t = guion_mtime.get(vid)
        if t is None:
            salida.append((vid, 'nuevo'))
        elif (b and b['veredicto'] == 'ajustar' and momento(b['fecha']) > t) or (
                not b and d and d['veredicto'] == 'ajustar' and momento(d['fecha']) > t):
            salida.append((vid, 'ajustar'))
        elif not hay_mp4.get(vid):
            salida.append((vid, 'render'))
    return salida


def render_boceto(guion_path, destino_dir, vid):
    """Ejecuta boceto.py en una carpeta propia y mueve <id>.mp4/.txt a destino_dir."""
    py = BOCETO / '.venv' / 'Scripts' / 'python.exe'
    if not py.exists():
        py = Path(sys.executable)
    temporal = destino_dir.parent / f'.trabajo-{vid}'
    shutil.rmtree(temporal, ignore_errors=True)
    previo = re.search(r' · beat: (.+)$', leer(destino_dir / f'{vid}.txt').split('\n')[0])   # al rehacer, el mismo beat
    r = subprocess.run([str(py), 'boceto.py', str(guion_path), '--salida', str(temporal),
                        *([f'--beat={previo.group(1).strip()}'] if previo else [])], cwd=BOCETO,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    try:
        if r.returncode:
            raise RuntimeError((r.stderr or r.stdout)[-800:])
        destino_dir.mkdir(parents=True, exist_ok=True)
        for ext in ('.mp4', '.txt', '.tiempos.json'):     # los tiempos (cada palabra) los usa el editor
            hecho = next(temporal.glob(f'*/{vid}{ext}'), None)
            if hecho is None and ext == '.tiempos.json':
                continue
            if hecho is None:
                raise RuntimeError(f'boceto.py no dejó {vid}{ext}')
            shutil.move(str(hecho), destino_dir / f'{vid}{ext}')
    finally:
        shutil.rmtree(temporal, ignore_errors=True)
    return destino_dir / f'{vid}.mp4'


def modelo_de_guion(vid, modelo, guion=None):
    """Quién escribe el guion: el que ya lo escribió (al ajustar sigue el mismo, para comparar);
    con `comparar`, uno de los tres por turno según el número de la idea (independiente de quién hizo la idea)."""
    if guion and guion.get('modelo'):
        return guion['modelo']
    if modelo == COMPARAR:
        return list(MODELOS.values())[int(vid[-3:]) % len(MODELOS)]
    return MODELOS.get(modelo, modelo)


def hacer_bocetos(fecha, modelo, solo=None, llm=claude, render=render_boceto, hilos=4):
    lote = leer_lote(fecha)
    if not lote:
        sys.exit(f'No hay lote en {carpeta(fecha)}')
    decisiones = leer_decisiones()
    ult = ultimas(decisiones)
    guiones = carpeta(fecha) / 'guiones'
    destino = VIDEOS / 'bocetos' / fecha
    mtime = {i['id']: (guiones / f'{i["id"]}.json').stat().st_mtime
             for i in lote['ideas'] if (guiones / f'{i["id"]}.json').is_file()}
    mp4 = {i['id']: (destino / f'{i["id"]}.mp4').is_file() for i in lote['ideas']}
    trabajo = pendientes_boceto(lote['ideas'], ult, mtime, mp4, solo)
    if not trabajo:
        print('Nada pendiente.')
        return []
    ideas = {i['id']: i for i in lote['ideas']}
    turno = threading.Semaphore(RENDERS)
    prompts = carpeta(fecha) / 'prompts'
    prompts.mkdir(parents=True, exist_ok=True)

    def uno(vid, motivo):
        gp = guiones / f'{vid}.json'
        if motivo != 'render':
            previo = json.loads(gp.read_text(encoding='utf-8')) if motivo == 'ajustar' and gp.is_file() else None
            m = modelo_de_guion(vid, modelo, leer_json(gp))
            # los ajustes de la idea valen siempre; los del boceto, los posteriores al guion actual
            visual = leer(destino / f'{vid}.txt')
            frases = [texto_frase(d, visual) for d in decisiones if d['id'] == vid and d['veredicto'] == 'ajustar'
                      and (d['etapa'] == 'idea' or (d['etapa'] == 'boceto' and motivo == 'ajustar'
                                                    and momento(d['fecha']) > mtime.get(vid, 0)))]
            texto = prompt_guion(ideas[vid], previo, frases)
            (prompts / f'guion-{vid}.md').write_text(texto, encoding='utf-8')
            resp = llm(texto, m)
            (prompts / f'guion-{vid}.respuesta.txt').write_text(resp, encoding='utf-8')
            escribir_json(gp, {**validar_guion(extraer_json(resp), vid), 'modelo': m})
        with turno:
            return render(gp, destino, vid)

    hechos = []
    with cf.ThreadPoolExecutor(hilos) as ex:
        futuros = {ex.submit(uno, vid, m): (vid, m) for vid, m in trabajo}
        for fu in cf.as_completed(futuros):
            vid, m = futuros[fu]
            try:
                print(f'{vid} ({m}) → {fu.result()}')
                hechos.append(vid)
            except Exception as e:  # noqa: BLE001 — un fallo no para el resto
                print(f'{vid} ({m}) FALLÓ: {e}', file=sys.stderr)
    return hechos


# ---------- editor: voz y escenas por separado (bocetos y finales) ----------

def ruta_edicion(etapa, vid):
    fecha, _ = buscar_idea(vid)
    return carpeta(fecha) / ('guiones' if etapa == 'boceto' else 'finales') / f'{vid}.edicion.json'


def pistas_video(etapa, vid, mp4):
    """Cómo está hecho el video: {duracion, frases: [{texto, ini, fin, palabras}], escenas: [{visual, frase, palabra, ini, fin, cta}]}.
    Usa <id>.tiempos.json (bocetos nuevos: con el instante de cada palabra) o, si no está, el .txt."""
    dur, visual, voces = leer_txt_video(leer(mp4.with_suffix('.txt')))
    tiempos = leer_json(mp4.with_name(f'{vid}.tiempos.json'))
    if tiempos:
        dur = tiempos.get('duracion', dur)
        frases = [{k: f.get(k) for k in ('texto', 'ini', 'fin', 'audio', 'palabras')} for f in tiempos['frases']]
        escenas = [{'visual': e.get('visual', ''), 'frase': e['frase'], 'palabra': e['palabra'], 'desfase': e.get('desfase') or 0,
                    'ini': e['ini'], 'fin': e['fin'], 'cta': False} for e in tiempos['escenas']]
    else:
        frases = [{'texto': v, 'ini': t, 'fin': voces[k + 1][0] if k + 1 < len(voces) else dur, 'palabras': None}
                  for k, (t, v) in enumerate(voces)]
        escenas = []
        for k, (t, desc) in enumerate(visual):
            ini = t if t is not None else (voces[k][0] if k < len(voces) else None)
            f = max([j for j, (tv, _) in enumerate(voces) if ini is not None and tv <= ini + 0.01] or [0])
            desfase = round(ini - voces[f][0], 3) if ini is not None and voces else 0   # la escena empieza en su segundo, no en el de la frase
            escenas.append({'visual': desc, 'frase': f, 'palabra': 0, 'desfase': desfase, 'ini': ini, 'fin': None, 'cta': False})
        for a, b in zip(escenas, escenas[1:] + [None]):
            a['fin'] = b['ini'] if b else dur
    velocidad = None
    if etapa == 'boceto' and escenas:
        g = leer_json(carpeta(buscar_idea(vid)[0]) / 'guiones' / f'{vid}.json') or {}
        v = re.fullmatch(r'\+?(\d+)%', str((tiempos or {}).get('velocidad') or g.get('velocidad') or '+10%'))
        velocidad = int(v.group(1)) if v else 10
        _, ge = a_pistas(g) if g.get('escenas') else ([], [])
        if len(ge) == len(escenas):          # el guion es el de este mp4: trae lo que pidió ver el propietario
            for e, o in zip(escenas, ge):
                e['visual'] = o.get('visual') or e['visual']
        escenas[-1]['cta'] = True
    return {'duracion': dur, 'frases': frases, 'escenas': escenas, 'velocidad': velocidad, 'con_tiempos': bool(tiempos)}


def leer_borrador(etapa, vid):
    """El borrador guardado; uno del formato antiguo (una frase por escena) se convierte."""
    b = leer_json(ruta_edicion(etapa, vid))
    if not b or isinstance(b.get('frases'), list):
        return b
    escenas = [e for e in b.get('escenas') or [] if isinstance(e, dict)]
    return {'fecha': b.get('fecha'),
            'frases': [{'texto': e.get('voz', ''), 'de': e.get('de'), **({'cta': True} if e.get('cta') else {})} for e in escenas],
            'escenas': [{'visual': e.get('visual', ''), 'frase': k, 'palabra': 0, 'de': e.get('de'),
                         **({'cta': True} if e.get('cta') else {})} for k, e in enumerate(escenas)]}


def guardar_edicion(etapa, vid, borrador):
    """Borrador del propietario: {frases: [{texto, de, cta}], escenas: [{visual, frase, palabra, de, cta}], velocidad}.
    Una frase vacía queda borrada (sus escenas pasan a la siguiente); el cierre no se borra. None tira el borrador."""
    if etapa not in ('boceto', 'final'):
        raise ValueError('etapa: boceto o final')
    p = ruta_edicion(etapa, vid)
    if borrador is None:
        p.unlink(missing_ok=True)
        return None
    if not isinstance(borrador, dict) or not all(isinstance(borrador.get(k), list) for k in ('frases', 'escenas')):
        raise ValueError('borrador: {frases, escenas}')
    crudas = borrador['frases']
    if not all(isinstance(f, dict) for f in crudas) or not all(isinstance(e, dict) for e in borrador['escenas']):
        raise ValueError('frase o escena no válida')
    orden = [k for k, f in enumerate(crudas) if not f.get('cta')] + [k for k, f in enumerate(crudas) if f.get('cta')][:1]
    frases, mapa = [], {}
    for k in orden:
        f = crudas[k]
        t = str(f.get('texto') or '').strip()
        if not t and not f.get('cta'):
            continue
        mapa[k] = len(frases)
        frases.append(con_tiempo({'texto': t or CTA_VOZ, 'de': f['de'] if es_entero(f.get('de')) and f['de'] >= 0 else None,
                                  **({'cta': True} if f.get('cta') else {})},
                                 pausa=numero(f.get('pausa'), 0, 10), t=numero(f.get('t'), 0, 600), d=numero(f.get('d'), 0, 600)))
    if not any(not f.get('cta') for f in frases):
        raise ValueError('el video se quedaría sin voz')

    def destino(k):
        return next((mapa[j] for j in orden[orden.index(k):] if j in mapa), None) if es_entero(k) and k in orden else None
    escenas = []
    for e in borrador['escenas']:
        f = destino(e.get('frase'))
        if f is None:
            continue
        escenas.append(con_tiempo({'visual': str(e.get('visual') or '').strip(), 'frase': f, 'palabra': e.get('palabra', 0),
                                   'de': e['de'] if es_entero(e.get('de')) and e['de'] >= 0 else None,
                                   **({'cta': True} if e.get('cta') else {})},
                                  desfase=numero(e.get('desfase'), -10, 10) or None,
                                  t=numero(e.get('t'), 0, 600), d=numero(e.get('d'), 0, 600)))
    cta = next((k for k, f in enumerate(frases) if f.get('cta')), None)
    previa = next((e for e in escenas if e.get('cta')), {})
    escenas = [e for e in escenas if not e.get('cta')]
    if cta is not None:      # el cierre: siempre una escena propia en su frase
        escenas.append(con_tiempo({'visual': '', 'frase': cta, 'palabra': 0, 'de': previa.get('de'), 'cta': True},
                                  desfase=previa.get('desfase'), t=previa.get('t'), d=previa.get('d')))
    escenas = ordenar_escenas(escenas, [f['texto'] for f in frases])
    salida = {'fecha': ahora(), 'frases': frases, 'escenas': escenas}
    v = borrador.get('velocidad')
    if es_entero(v) and 0 <= v <= 40:
        salida['velocidad'] = v
    escribir_json(p, salida)
    return salida


def prompt_edicion(idea, escenas, comentarios):
    return plantilla('edicion', {
        'IDEA': json.dumps(idea, ensure_ascii=False, indent=1), 'PIEZAS': leer(PIEZAS / 'README.md'),
        'NOMBRES_PIEZAS': ', '.join(piezas_disponibles()), 'ESTILO': o_nada(leer(ESTILO)),
        'ESCENAS': json.dumps(escenas, ensure_ascii=False, indent=1),
        'COMENTARIOS': '\n'.join(f'- {f}' for f in comentarios) or '(none)'})


def aplicar_edicion(g, ed, visual_actual, idea, comentarios, modelo, llm=claude):
    """Guion nuevo desde el borrador: la voz y los cortes del propietario mandan; una escena cuyo guion visual
    no cambió conserva su pieza, salvo que haya comentarios nuevos (entonces el modelo puede revisarla)."""
    _, ge = a_pistas(g)
    textos = [f['texto'] for f in ed['frases']]
    escenas = ed['escenas']
    oye = voz_de_escenas(textos, escenas)
    plan = []
    for k, e in enumerate(escenas):
        o = ge[e['de']] if es_entero(e.get('de')) and e['de'] < len(ge) else None
        antes = (o.get('visual') or (visual_actual[e['de']] if e['de'] < len(visual_actual) else '')) if o else None
        propio = bool(e['visual']) and e['visual'] != antes      # el propietario escribió o cambió lo que se ve
        plan.append({'indice': k, 'voz': oye[k], 'visual': e['visual'], 'cta': bool(e.get('cta')),
                     'cambiar': not e.get('cta') and (o is None or propio or bool(comentarios)),
                     'actual': {x: o[x] for x in ('pieza', 'datos') if x in o} if o else None,
                     'guardar': propio or bool(o and o.get('visual') and e['visual'] == o.get('visual')),
                     'o': o, 'frase': e['frase'], 'palabra': e['palabra'], 'desfase': e.get('desfase')})
    nuevas = {}
    if any(p['cambiar'] for p in plan):
        pedir = [{x: p[x] for x in ('indice', 'voz', 'visual', 'actual', 'cambiar')} for p in plan if not p['cta']]
        r = extraer_json(llm(prompt_edicion(idea, pedir, comentarios), modelo))
        nuevas = {x['indice']: x for x in (r.get('escenas') or []) if isinstance(x, dict) and es_entero(x.get('indice'))}
    salida, cta = [], None
    voz_cta = next((f['texto'] for f in ed['frases'] if f.get('cta')), CTA_VOZ)
    pausa_cta = next((f.get('pausa') for f in ed['frases'] if f.get('cta')), None)
    for p in plan:
        if p['cta']:
            cta = con_tiempo({'voz': voz_cta, 'pieza': 'cta', 'datos': ((p['o'] or {}).get('datos') or CTA['datos'])},
                             desfase=p['desfase'], pausa=pausa_cta)
            continue
        n = nuevas.get(p['indice']) if p['cambiar'] else None
        base = n if n and n.get('pieza') else (p['actual'] or {'pieza': 'texto', 'datos': {'texto': (p['visual'] or p['voz']).upper()}})
        s = con_tiempo({'frase': p['frase'], 'palabra': p['palabra'], 'pieza': base['pieza'], 'datos': base.get('datos') or {}},
                       desfase=p['desfase'])
        if p['guardar'] and p['visual']:
            s['visual'] = p['visual']
        salida.append(s)
    nuevo = {'frases': [con_tiempo({'texto': f['texto']}, pausa=f.get('pausa')) for f in ed['frases'] if not f.get('cta')],
             'escenas': salida, 'cta': cta or con_tiempo({**CTA, 'voz': voz_cta}, pausa=pausa_cta),
             **{k: g[k] for k in ('voz', 'velocidad', 'subtitulos', 'modelo') if k in g}}
    if es_entero(ed.get('velocidad')):
        nuevo['velocidad'] = f'+{ed["velocidad"]}%'
    return validar_guion(nuevo, g['id'], cta_fija=False)


def rehacer_boceto(vid, modelo=None, llm=claude, render=render_boceto):
    """Rehace un boceto: con borrador, desde la edición; sin él, con los comentarios nuevos.
    Lo rehace el mismo modelo que escribió el guion (para comparar modelos)."""
    fecha, idea = buscar_idea(vid)
    borrador = ruta_edicion('boceto', vid)
    ed = leer_borrador('boceto', vid)
    gp = carpeta(fecha) / 'guiones' / f'{vid}.json'
    g = leer_json(gp) or {}
    modelo = modelo or g.get('modelo') or MODELOS['sonnet']
    if not ed:
        if not hacer_bocetos(fecha, modelo, solo=vid, llm=llm, render=render, hilos=1):
            raise ValueError('nada que rehacer (sin cambios ni comentarios nuevos) o falló: mira la consola')
        return
    destino = VIDEOS / 'bocetos' / fecha
    visual = leer(destino / f'{vid}.txt')
    comentarios = [texto_frase(d, visual) for d in leer_decisiones() if d['id'] == vid and d['etapa'] == 'boceto'
                   and d['veredicto'] == 'ajustar' and momento(d['fecha']) > gp.stat().st_mtime]
    nuevo = aplicar_edicion(g, ed, [x for _, x in leer_txt_video(visual)[1]], idea, comentarios, modelo, llm)
    shutil.copy2(gp, gp.with_name(f'{vid}.anterior.json'))
    escribir_json(gp, nuevo)
    borrador.unlink(missing_ok=True)
    return render(gp, destino, vid)


def voz_final_lista():
    return bool((leer_json(BOCETO / 'elevenlabs.json') or {}).get('voice_id'))


def hacer_final(vid, modelo=MODELO_FINAL, rehacer=None):
    """Produce el final desde la app: Claude Code sin supervisión con el encargo de preparar_final.
    Si el boceto tiene cambios sin rehacer, primero se rehace con ellos: el final parte del guion editado."""
    fecha, _ = buscar_idea(vid)
    if not voz_final_lista():
        raise RuntimeError('falta el voice_id de la voz de ElevenLabs en pipeline/4-produccion/boceto/elevenlabs.json')
    if ruta_edicion('boceto', vid).is_file():
        (rehacer or rehacer_boceto)(vid)
    encargo = preparar_final(vid)
    mp4 = VIDEOS / 'finales' / fecha / f'{vid}.mp4'
    if mp4.is_file():          # la versión anterior se guarda aparte (no aparece en la lista)
        viejos = mp4.parent / 'anteriores'
        viejos.mkdir(parents=True, exist_ok=True)
        for ext in ('.mp4', '.txt'):
            if mp4.with_suffix(ext).is_file():
                shutil.move(str(mp4.with_suffix(ext)), viejos / f'{vid}-{dt.datetime.now():%Y%m%dT%H%M%S}{ext}')
    cmd = [shutil.which('claude') or 'claude', '-p', '--model', modelo, '--permission-mode', 'acceptEdits',
           '--allowedTools', 'Bash,Read,Write,Edit,Glob,Grep', '--output-format', 'stream-json', '--verbose']
    with encargo.with_suffix('.log').open('w', encoding='utf-8') as log:
        r = subprocess.run(cmd, input=encargo.read_text(encoding='utf-8'), stdout=log, stderr=subprocess.STDOUT,
                           text=True, encoding='utf-8', errors='replace', timeout=4 * 3600, cwd=REPO)
    if r.returncode or not mp4.is_file():
        raise RuntimeError(f'el final no salió; registro en {encargo.with_suffix(".log")}')
    ruta_edicion('final', vid).unlink(missing_ok=True)
    return mp4


# ---------- vista en vivo de un boceto: la plantilla del boceto dibuja el borrador en el navegador ----------

TRABAJO = BOCETO / '.cache' / 'trabajo'        # carpeta del último render de cada boceto (piezas, voces)
VOCES_VIVO = BOCETO / '.cache' / 'vivo'        # voces nuevas (texto o velocidad editados)


def beat_de(vid, fecha):
    m = re.search(r' · beat: (.+)$', leer(VIDEOS / 'bocetos' / fecha / f'{vid}.txt').split('\n')[0])
    beats = leer_json(BOCETO / '.cache' / 'beats.json') or []
    b = next((x for x in beats if m and Path(x['ruta']).name == m.group(1).strip()), None)
    return (Path(b['ruta']), b['segundos']) if b and Path(b['ruta']).is_file() else (None, 0)


def datos_vivo(vid):
    """Lo que la vista en vivo toma del último render: pieza y datos de cada escena, voz de cada frase y beat."""
    fecha, _ = buscar_idea(vid)
    js = leer(TRABAJO / vid / 'boceto.js').strip()
    tiempos = leer_json(VIDEOS / 'bocetos' / fecha / f'{vid}.tiempos.json')
    if not js.startswith('window.BOCETO = ') or not tiempos:
        raise ValueError('este boceto no tiene vista en vivo: rehazlo una vez')
    b = json.loads(js[len('window.BOCETO = '):].rstrip(';'))
    if len(b['escenas']) != len(tiempos['escenas']) or abs(b['duracion'] - tiempos['duracion']) > 0.01:
        raise ValueError('el último render no es el de este video: rehazlo una vez')
    beat, segundos = beat_de(vid, fecha)
    return {'semilla': b.get('semilla', 0), 'portadas': b.get('portadas', []), 'subtitulos': b.get('subtitulos', True),
            'escenas': [{'pieza': e['pieza'], 'datos': e.get('datos')} for e in b['escenas']],
            'voces': [f'/vivo/{vid}/voz_{i}.mp3' if (TRABAJO / vid / f'voz_{i}.mp3').is_file() else None
                      for i in range(len(tiempos['frases']))],
            'beat': f'/vivo/{vid}/beat' if beat else None, 'beat_inicio': round(segundos * 0.25, 2)}


def pagina_vivo(vid):
    """La plantilla del último render, que toma el boceto de la página de revisión (el borrador) en vez de boceto.js."""
    html = leer(TRABAJO / vid / 'index.html')
    viejo = '<script src="boceto.js"></script>'
    if viejo not in html:
        raise ValueError('este boceto no tiene vista en vivo: rehazlo una vez')
    return html.replace(viejo, f'<script>window.BOCETO = parent.bocetoVivo({json.dumps(vid)});</script>')


def voz_vivo(texto, velocidad):
    """Voz de una frase editada (la misma voz que el boceto), con el instante de cada palabra; queda guardada."""
    texto = str(texto or '').strip()
    if not texto or len(texto) > 400:
        raise ValueError('texto no válido')
    if not es_entero(velocidad) or not 0 <= velocidad <= 40:
        raise ValueError('velocidad no válida')
    h = hashlib.sha1(f'{texto}|{velocidad}'.encode('utf-8')).hexdigest()[:16]
    mp3, meta = VOCES_VIVO / f'{h}.mp3', VOCES_VIVO / f'{h}.json'
    if 'audio' not in (leer_json(meta) or {}):     # `audio`: el tramo con sonido (sin silencio delante y detrás)
        VOCES_VIVO.mkdir(parents=True, exist_ok=True)
        py = BOCETO / '.venv' / 'Scripts' / 'python.exe'
        codigo = ('import json, sys, voz; s, p = voz.sintetizar(sys.argv[1], sys.argv[2], velocidad=sys.argv[3]); '
                  'print(json.dumps({"segundos": s, "palabras": p, "audio": voz.recorte(sys.argv[2], s)}))')
        r = subprocess.run([str(py if py.exists() else sys.executable), '-c', codigo, texto, str(mp3), f'+{velocidad}%'],
                           cwd=BOCETO, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)
        if r.returncode:
            raise RuntimeError('no salió la voz: ' + (r.stderr or r.stdout)[-300:])
        escribir_json(meta, json.loads(r.stdout.strip().splitlines()[-1]))
    return {**leer_json(meta), 'url': f'/vivo/voz/{h}.mp3'}


TRABAJOS = {}       # 'etapa:id' → {'estado': haciendo|hecho|error, 'empezo', 'desde', 'fecha', 'error'}


def paso_de(evento):
    """Una herramienta que usa Claude, contada para una persona: «Bash: renderiza el video»."""
    if evento.get('type') != 'assistant':
        return None
    for c in reversed((evento.get('message') or {}).get('content') or []):
        if c.get('type') == 'tool_use':
            i = c.get('input') or {}
            que = i.get('description') or (Path(i['file_path']).name if i.get('file_path') else '') \
                or str(i.get('command') or i.get('pattern') or '')[:70]
            return f'{c.get("name")}: {que}'.strip(': ')
        if c.get('type') == 'text' and c.get('text', '').strip():
            return c['text'].strip().split('\n')[0][:90]
    return None


def progreso_final(vid):
    """Pasos dados y el último, leyendo el registro del final (una línea JSON por evento)."""
    try:
        fecha, _ = buscar_idea(vid)
    except SystemExit:
        return None
    log = carpeta(fecha) / 'finales' / f'{vid}.log'
    if not log.is_file():
        return None
    pasos, ultimo = 0, None
    for linea in log.read_text(encoding='utf-8', errors='replace').splitlines():
        try:
            paso = paso_de(json.loads(linea))
        except (json.JSONDecodeError, AttributeError):
            continue
        if paso:
            pasos, ultimo = pasos + 1, paso
    return {'pasos': pasos, 'ultimo': ultimo, 'cambiado': dt.datetime.fromtimestamp(int(log.stat().st_mtime)).isoformat()}
_trabajos = threading.Lock()


def lanzar(etapa, vid, hacer=None):
    """Rehace un boceto o hace el final en segundo plano; la página consulta TRABAJOS."""
    if etapa not in ('boceto', 'final'):
        raise ValueError('etapa: boceto o final')
    fecha, _ = buscar_idea(vid)
    clave = f'{etapa}:{vid}'
    hacer = hacer or (lambda: rehacer_boceto(vid) if etapa == 'boceto' else hacer_final(vid))
    with _trabajos:
        if (TRABAJOS.get(clave) or {}).get('estado') == 'haciendo':
            raise ValueError('ya se está haciendo')
        empezo = ahora()
        TRABAJOS[clave] = {'estado': 'haciendo', 'empezo': empezo, 'desde': empezo, 'fecha': fecha}

    def correr():
        try:
            hacer()
            fin = {'estado': 'hecho', 'empezo': empezo, 'desde': ahora(), 'fecha': fecha}
        except BaseException as e:  # noqa: BLE001 — también sys.exit de buscar_idea
            fin = {'estado': 'error', 'empezo': empezo, 'desde': ahora(), 'fecha': fecha, 'error': str(e)[-400:]}
            print(f'{clave} FALLÓ: {e}', file=sys.stderr)
        with _trabajos:
            TRABAJOS[clave] = fin

    threading.Thread(target=correr, daemon=True).start()
    return TRABAJOS[clave]


# ---------- final y publicar ----------

def ultimo_final_aprobado(excepto=None):
    for d in reversed(leer_decisiones()):
        if d['etapa'] == 'final' and d['veredicto'] == 'aprobar' and d['id'] != excepto:
            return d
    return None


def buscar_video(etapa, vid):
    hechos = sorted((VIDEOS / etapa).glob(f'*/{vid}.mp4')) if (VIDEOS / etapa).is_dir() else []
    return hechos[-1] if hechos else None


ASSETS = REPO / 'content' / 'assets'


def lista_assets():
    """Inventario de content/assets para el encargo del final: carpeta → archivos (las largas, resumidas)."""
    if not ASSETS.is_dir():
        return '(no hay carpeta de assets)'
    lineas = []
    for d in sorted(x for x in ASSETS.rglob('*') if x.is_dir()):
        archivos = sorted(f.name for f in d.iterdir() if f.is_file())
        if archivos:
            muestra = ', '.join(archivos if len(archivos) <= 30 else archivos[:5] + [f'… ({len(archivos)} en total)'])
            lineas.append(f'- `{d.relative_to(REPO).as_posix()}/`: {muestra}')
    return '\n'.join(lineas)


ANIMACIONES = REPO / 'content' / 'animaciones'
REFERENCIAS = CONOCIMIENTO / 'referencias.csv'
VIDEOS_REFERENCIA = VIDEOS / 'referencias-visuales'


def catalogo_animaciones():
    return leer(ANIMACIONES / 'CATALOGO.md').strip() or '(aún no hay catálogo de animaciones)'


def titulo_md(p):
    for linea in leer(p).splitlines():
        if linea.startswith('# '):
            return linea[2:].strip()
    return ''


def biblioteca():
    """Lo que enseña la pestaña Biblioteca: animaciones guardadas, assets por carpeta y referencias."""
    anim = [{'nombre': d.name, 'titulo': titulo_md(d / 'README.md') or d.name,
             'muestra': f'/animaciones/{d.name}/muestra.jpg' if (d / 'muestra.jpg').is_file() else None,
             'readme': leer(d / 'README.md')[:1500]}
            for d in sorted(ANIMACIONES.iterdir()) if d.is_dir()] if ANIMACIONES.is_dir() else []
    carpetas = []
    for d in sorted(x for x in ASSETS.rglob('*') if x.is_dir()) if ASSETS.is_dir() else []:
        archivos = sorted(f for f in d.iterdir() if f.is_file() and f.name != 'README.md')
        if archivos:
            rel = d.relative_to(ASSETS).as_posix()
            carpetas.append({'carpeta': rel, 'archivos': [
                {'nombre': f.name, 'url': f'/assets/{rel}/{f.name}', 'tipo': (mimetypes.guess_type(f.name)[0] or '').split('/')[0]}
                for f in archivos]})
    return {'animaciones': anim, 'catalogo': catalogo_animaciones(), 'assets': carpetas, 'referencias': leer_csv(REFERENCIAS)}


RE_NOMBRE = re.compile(r'^[\w .()+&,-]{1,120}$')


def destino_subida(donde, nombre):
    """Ruta libre para un archivo subido: un asset en content/assets/<carpeta> o un video de referencia (fuera de Git)."""
    nombre = Path(str(nombre or '')).name
    if not RE_NOMBRE.match(nombre) or nombre.startswith('.'):
        raise ValueError('nombre de archivo no válido')
    if donde == 'referencia':
        base = VIDEOS_REFERENCIA / hoy() / 'videos'
    else:
        partes = [x for x in str(donde or '').replace('\\', '/').split('/') if x]
        if not partes or any(not re.match(r'^[\w-]{1,40}$', x) for x in partes):
            raise ValueError('carpeta no válida (letras, números, - y _; subcarpetas con /)')
        base = ASSETS.joinpath(*partes)
    base.mkdir(parents=True, exist_ok=True)
    p, k = base / nombre, 2
    while p.exists():      # nunca se pisa un archivo
        p, k = base / f'{Path(nombre).stem} ({k}){Path(nombre).suffix}', k + 1
    return p


def anadir_referencia(d):
    """Fila nueva en referencias.csv (REF-NNN siguiente). `gusta` y `nota` son palabras del propietario."""
    url = str(d.get('url') or '').strip()
    if not url:
        raise ValueError('falta el enlace o el video')
    filas = leer_csv(REFERENCIAS)
    n = max([int(m[1]) for f in filas if (m := re.match(r'REF-(\d+)$', f.get('id', '')))] or [0]) + 1
    fila = {'id': f'REF-{n:03d}', 'url': url, 'creador': str(d.get('creador') or '').strip(),
            'tipo': str(d.get('tipo') or 'visual (solo estilo)').strip(), 'gusta': str(d.get('gusta') or '').strip(),
            'nota': str(d.get('nota') or '').strip() + f' Añadida {hoy()} desde la Biblioteca.', 'analisis': ''}
    nuevo = not REFERENCIAS.is_file()
    with REFERENCIAS.open('a', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['id', 'url', 'creador', 'tipo', 'gusta', 'nota', 'analisis'])
        if nuevo:
            w.writeheader()
        w.writerow(fila)
    return fila


def preparar_final(vid):
    fecha, idea = buscar_idea(vid)
    gp = carpeta(fecha) / 'guiones' / f'{vid}.json'
    decisiones = [d for d in leer_decisiones() if d['id'] == vid]
    visual = {e: leer(v.with_suffix('.txt')) if (v := buscar_video(e, vid)) else '' for e in ('bocetos', 'finales')}
    frases = [f'- [{d["etapa"]} {d["veredicto"]}] {texto_frase(d, visual["finales" if d["etapa"] == "final" else "bocetos"])}'
              for d in decisiones if d.get('frase')]
    editado = leer_borrador('final', vid)
    if editado:     # legible: la voz y, por escena, lo que se ve y lo que se oye mientras
        oye = voz_de_escenas([f['texto'] for f in editado['frases']], editado['escenas'])
        editado = {'voz': [con_tiempo({'frase': f['texto']}, empieza_s=f.get('t'), dura_s=f.get('d')) for f in editado['frases']],
                   **({'velocidad': f'{1 + editado["velocidad"] / 100:.1f}x'} if es_entero(editado.get('velocidad')) else {}),
                   'escenas': [con_tiempo({'se_ve': e['visual'] or '(decide tú)', 'se_oye': o}, empieza_s=e.get('t'), dura_s=e.get('d'))
                               for e, o in zip(editado['escenas'], oye)]}
    previo = ultimo_final_aprobado(vid)
    previo_mp4 = buscar_video('finales', previo['id']) if previo else None
    boceto = buscar_video('bocetos', vid)
    partes = [
        f'# Encargo de final — {vid}', '',
        f'Producir el video final de `{vid}` con esfuerzo alto. Guardar en '
        f'`{VIDEOS / "finales" / fecha / (vid + ".mp4")}` y al lado `{vid}.txt` con el mismo formato que el .txt del boceto: '
        f'primera línea `{vid} · <segundos> s`, luego `GUION VISUAL` con una línea por escena «1. [ 0.10s] lo que se ve» '
        '(el segundo en que empieza la escena), una línea vacía y `VOZ` con una línea por frase «[ 2.24s] frase» '
        '(el segundo en que empieza). Escenas y frases van por separado: una escena puede cubrir media frase o varias. '
        'La página de revisión lee ese .txt para mostrar y editar el video. Si tienes el instante de cada palabra, deja además '
        f'`{vid}.tiempos.json` como el del boceto (`duracion`, `frases` [texto, ini, fin, palabras], `escenas` [ini, fin, visual]).', '',
        '## Assets del propietario (obligatorio)',
        'Usar siempre los de `content/assets/` (ver su README.md): un icono, sonido, textura, portada o fuente que esté ahí no se '
        'redibuja ni se sustituye. Archivos de proyecto en pantalla (Finder, archivos que vuelan o se juntan) = `iconos/flp.png` '
        '(FL Studio) o `iconos/als.png` (Ableton); efectos de `sfx/`; texto con `fuentes/`.', lista_assets(), '',
        '## Voz (obligatorio): ElevenLabs, voz «Ken»',
        'Toda la voz del final sale de `pipeline/4-produccion/boceto/voz_eleven.py` (`sintetizar(texto, destino, velocidad=...)`, '
        'misma forma que `voz.sintetizar` del boceto: devuelve segundos y palabras con su instante; recortar cada frase con '
        '`voz.recorte`). La voz y el modelo están en `elevenlabs.json`; la clave es secreta (ELEVENLABS_API_KEY): nunca leerla, '
        'imprimirla ni copiarla. Si ElevenLabs falla, parar y decirlo; no cambiar a edge-tts ni a otra voz.', '',
        '## Animaciones reutilizables (obligatorio)',
        'Leer `content/animaciones/README.md` y `CATALOGO.md` antes de empezar. Si una animación guardada sirve, usarla y variarla; '
        'si una «por extraer» sirve, extraerla primero. Cada animación nueva de este final se guarda allí como pieza '
        '(`content/animaciones/<nombre>/` con `<nombre>.js`, `README.md` y `muestra.jpg`) y se añade su fila al catálogo; '
        'el `final.js` del video solo compone. Al terminar, decir en el README del video qué animaciones usó y cuáles creó.',
        catalogo_animaciones(), '',
        '## Duración (regla fija del propietario)',
        '- Lo más corto posible: cada escena dura lo que necesita su voz, sin silencios ni planos que se alarguen; cortes pegados a la voz.',
        '- Voz a 1,15–1,2x. Cada frase sin silencio propio delante ni detrás (recortada al sonido); la pausa entre frases la decide el guion.',
        '- Si el boceto o el guion editado ya recortan algo, eso es el máximo: el final nunca dura más.',
        '- Los audios no se cortan: se mueven. Si el guion editado trae `empieza_s`/`dura_s`, son los tiempos que eligió el propietario '
        '(escenas recortadas y voz corrida): respetarlos.', '',
        'Reglas: AGENTS.md del repo (revisión con contador de frames, caso en learning/cases/, no inventar).', '',
        '## Regla principal', 'Superar al último final aprobado'
        + (f' (`{previo["id"]}`, {previo_mp4 or "mp4 no encontrado"}): verlo antes de empezar y mejorar ritmo, hook y acabado.'
           if previo else ': aún no hay ninguno; este marca el listón.'), '',
        '## Idea', '```json', json.dumps(idea, ensure_ascii=False, indent=2), '```', '',
        '## Guion aprobado', f'Boceto: {boceto or "no encontrado"}', '```json',
        leer(gp).strip() or '(sin guion)', '```', '',
        *(['## Guion editado por el propietario (manda: su voz palabra por palabra y lo que pide ver en cada escena)',
            '```json', json.dumps(editado, ensure_ascii=False, indent=1), '```', ''] if editado else []),
        '## Frases del propietario (opinión, no ley)', '\n'.join(frases) or '(ninguna)', '',
        f'## Receta `{idea.get("receta") or "nueva"}`', receta(idea.get('receta', '')).strip() or '(aún no hay receta)', '',
        '## Estilo (ESTILO-REFERENCIAS)', leer(ESTILO).strip()]
    destino = carpeta(fecha) / 'finales' / f'{vid}.md'
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text('\n'.join(partes) + '\n', encoding='utf-8')
    print(destino)
    return destino


def caption_valido(t):
    tags = re.findall(r'#\w+', t)
    return 'comment galer' in t.lower() and 3 <= len(tags) <= 5 and len(t) <= 400


def caption_plantilla(idea):
    return f'{idea["hook_idea"]}\n\nComment GALER and I\'ll send you a code, it\'s free until 2027.\n\n#beatmaker #musicproducer #producertips #beats'


def hacer_caption(idea, modelo, llm=claude):
    prompt = ('Write an Instagram/TikTok caption in English for this short video by BeatGaler (a web app to organize beats). '
              'Max 2 short lines, then "Comment GALER" to get a code (BeatGaler is free until 2027), then 3 to 5 relevant hashtags (no third-party brands). '
              'No emojis spam, no invented claims. Reply only with the caption.\n\n'
              + json.dumps({k: idea[k] for k in ('concepto', 'hook_idea', 'beatgaler', 'cta')}, ensure_ascii=False))
    try:
        t = llm(prompt, modelo).strip()
        if caption_valido(t):
            return t
    except Exception as e:  # noqa: BLE001 — la plantilla cubre el fallo
        print(f'caption con plantilla ({e})', file=sys.stderr)
    return caption_plantilla(idea)


def publicar(fecha, modelo, llm=claude):
    ult = ultimas(leer_decisiones())
    destino = VIDEOS / 'publicar' / fecha
    n = 0
    for (vid, etapa), d in ult.items():
        if etapa != 'final' or d['veredicto'] != 'aprobar':
            continue
        mp4 = buscar_video('finales', vid)
        if not mp4 or (destino / f'{vid}.mp4').exists():
            continue
        _, idea = buscar_idea(vid)
        destino.mkdir(parents=True, exist_ok=True)
        shutil.copy2(mp4, destino / f'{vid}.mp4')
        (destino / f'{vid}.caption.txt').write_text(hacer_caption(idea, modelo, llm) + '\n', encoding='utf-8')
        print(destino / f'{vid}.mp4')
        n += 1
    print(f'{n} finales copiados a {destino}')


def comparar_modelos():
    """{modelo: cuentas} con lo que eligió el propietario: ideas que siguen y bocetos aprobados."""
    decisiones = leer_decisiones()
    ult = ultimas(decisiones)
    ajustes = {}
    for d in decisiones:
        if d['etapa'] == 'boceto' and d['veredicto'] == 'ajustar':
            ajustes[d['id']] = ajustes.get(d['id'], 0) + 1
    filas = {}
    for f in lotes():
        for i in leer_lote(f)['ideas']:
            v = (ult.get((i['id'], 'idea')) or {}).get('veredicto')
            if i.get('modelo'):
                r = filas.setdefault(i['modelo'], dict.fromkeys(
                    ('ideas', 'juzgadas', 'siguen', 'bocetos', 'juzgados', 'aprobados', 'a_la_primera', 'ajustes'), 0))
                r['ideas'] += 1
                r['juzgadas'] += v is not None
                r['siguen'] += v in ('seguir', 'ajustar')
            g = leer_json(carpeta(f) / 'guiones' / f'{i["id"]}.json')
            if g and g.get('modelo'):
                r = filas.setdefault(g['modelo'], dict.fromkeys(
                    ('ideas', 'juzgadas', 'siguen', 'bocetos', 'juzgados', 'aprobados', 'a_la_primera', 'ajustes'), 0))
                b = (ult.get((i['id'], 'boceto')) or {}).get('veredicto')
                r['bocetos'] += 1
                r['juzgados'] += b is not None
                r['aprobados'] += b == 'aprobar'
                r['a_la_primera'] += b == 'aprobar' and not ajustes.get(i['id'])
                r['ajustes'] += ajustes.get(i['id'], 0)
    return filas


def imprimir_modelos():
    filas = comparar_modelos()
    if not filas:
        print('Aún no hay ideas ni guiones con modelo (empieza con el próximo lote).')
        return
    pc = lambda a, b: f'{100 * a / b:.0f} %' if b else '—'  # noqa: E731
    print(f'{"modelo":<20}{"ideas":>6}{"siguen":>8}{"bocetos":>8}{"aprob.":>8}{"1.ª":>6}{"ajustes/b":>10}')
    for m, r in sorted(filas.items()):
        print(f'{m:<20}{r["ideas"]:>6}{pc(r["siguen"], r["juzgadas"]):>8}{r["bocetos"]:>8}{pc(r["aprobados"], r["juzgados"]):>8}'
              f'{pc(r["a_la_primera"], r["juzgados"]):>6}{(r["ajustes"] / r["bocetos"] if r["bocetos"] else 0):>10.1f}')
    print('siguen = ideas que no descartó / juzgadas · aprob. = bocetos aprobados / juzgados · 1.ª = aprobados sin ningún ajuste')


def estado():
    ult = ultimas(leer_decisiones())
    print(f'{"lote":<22}{"ideas":>6}{"basura":>7}{"siguen":>7}{"sin":>5}{"guion":>6}{"boceto":>7}{"b.ok":>5}{"b.aj":>5}{"final":>6}{"f.ok":>5}{"pub":>5}')
    for f in lotes():
        ideas = [i['id'] for i in leer_lote(f)['ideas']]
        v = lambda vid, e: (ult.get((vid, e)) or {}).get('veredicto')  # noqa: E731
        cuenta = lambda e, x: sum(v(i, e) == x for i in ideas)  # noqa: E731
        hay = lambda ruta: sum((ruta / f'{i}.{"json" if ruta.name == "guiones" else "mp4"}').is_file() for i in ideas)  # noqa: E731
        finales = sum(buscar_video('finales', i) is not None for i in ideas)
        publicados = sum(buscar_video('publicar', i) is not None for i in ideas)
        print(f'{f:<22}{len(ideas):>6}{cuenta("idea", "descartar"):>7}{cuenta("idea", "seguir"):>7}'
              f'{sum(v(i, "idea") is None for i in ideas):>5}{hay(carpeta(f) / "guiones"):>6}{hay(VIDEOS / "bocetos" / f):>7}'
              f'{cuenta("boceto", "aprobar"):>5}{cuenta("boceto", "ajustar"):>5}{finales:>6}{cuenta("final", "aprobar"):>5}{publicados:>5}')


# ---------- revisar (servidor local) ----------

def videos_de(etapa, fecha, ult):
    base = VIDEOS / etapa / fecha
    nombre = 'boceto' if etapa == 'bocetos' else 'final'
    notas = {}
    for d in leer_decisiones():
        if d['etapa'] == nombre and d.get('frase'):
            notas.setdefault(d['id'], []).append({k: d[k] for k in ('fecha', 'veredicto', 'frase', 'momento') if k in d})
    conceptos = {}
    if leer_lote(fecha):
        conceptos = {i['id']: i for i in leer_lote(fecha)['ideas']}
    salida = []
    for mp4 in sorted(base.glob('I-*.mp4')) if base.is_dir() else []:
        vid = mp4.stem
        idea = conceptos.get(vid)
        if not idea:
            try:
                idea = buscar_idea(vid)[1]
            except SystemExit:
                idea = {}
        hecho = mp4.stat().st_mtime      # un comentario anterior al video ya está aplicado: sus segundos eran de otra versión
        for x in notas.get(vid, []):
            x['aplicada'] = momento(x['fecha']) < hecho
        try:
            pistas = pistas_video(nombre, vid, mp4)
            borrador = leer_borrador(nombre, vid)
        except SystemExit:
            pistas, borrador = pistas_video('final', vid, mp4), None
        salida.append({'id': vid, 'video': f'/videos/{etapa}/{fecha}/{vid}.mp4?v={int(mp4.stat().st_mtime)}',
                       'guion': leer(mp4.with_suffix('.txt')), **pistas, 'edicion': borrador,
                       'concepto': idea.get('concepto', ''), 'hook_idea': idea.get('hook_idea', ''),
                       'decision': ult.get((vid, nombre)), 'notas': notas.get(vid, [])})
    return salida


def fechas_disponibles():
    f = set(lotes())
    for etapa in ('bocetos', 'finales'):
        if (VIDEOS / etapa).is_dir():
            f |= {p.name for p in (VIDEOS / etapa).iterdir() if p.is_dir() and RE_FECHA.match(p.name)}
    return sorted(f, reverse=True)


def datos_revision(fecha):
    ult = ultimas(leer_decisiones())
    lote = leer_lote(fecha) or {'ideas': []}
    reels = reels_research()
    ideas = [{**i, 'decision': ult.get((i['id'], 'idea')),
              'origen': [{k: reels[x].get(k) for k in ('creador', 'vistas', 'url', 'hook', 'resumen')}
                         for x in i['referencias'] if x in reels]} for i in lote['ideas']]
    pts = leer_json(carpeta(fecha) / 'puntuaciones.json')
    if pts and not pts.get('orden_provisional', True):   # solo con jueces calibrados; nunca esconde
        pos = {x: k for k, x in enumerate(pts.get('orden', []))}
        ideas.sort(key=lambda i: pos.get(i['id'], len(pos)))
    bocetos, finales = videos_de('bocetos', fecha, ult), videos_de('finales', fecha, ult)
    con_final = {v['id'] for v in finales}
    aprobado = lambda v: (v['decision'] or {}).get('veredicto') == 'aprobar'  # noqa: E731
    # un boceto aprobado sale de Bocetos y espera en Finales hasta que su final existe
    pendientes = [{**v, 'pendiente': True} for v in bocetos if aprobado(v) and v['id'] not in con_final]
    with _trabajos:
        trabajos = {k: dict(x) for k, x in TRABAJOS.items()}
    for k, x in trabajos.items():
        if k.startswith('final:') and x['estado'] == 'haciendo':
            x['progreso'] = progreso_final(k.split(':', 1)[1])
    return {'fecha': fecha, 'fechas': fechas_disponibles(), 'cerrado': lote_cerrado(lote['ideas'], ult),
            'ideas': ideas, 'bocetos': [v for v in bocetos if not aprobado(v)], 'finales': pendientes + finales,
            'trabajos': trabajos}


class Revision(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def responder(self, codigo, cuerpo, tipo='application/json; charset=utf-8'):
        if not isinstance(cuerpo, bytes):
            cuerpo = json.dumps(cuerpo, ensure_ascii=False).encode('utf-8')
        self.send_response(codigo)
        self.send_header('Content-Type', tipo)
        self.send_header('Content-Length', str(len(cuerpo)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ('/', '/index.html', '/app.js'):
            p = REVISAR / ('index.html' if u.path == '/' else u.path.lstrip('/'))
            return self.responder(200, p.read_bytes(), mimetypes.guess_type(p.name)[0] + '; charset=utf-8')
        if u.path == '/api/datos':
            fechas = fechas_disponibles()
            fecha = parse_qs(u.query).get('fecha', [fechas[0] if fechas else hoy()])[0]
            if not RE_FECHA.match(fecha):
                return self.responder(400, {'error': 'fecha'})
            return self.responder(200, datos_revision(fecha))
        if u.path == '/api/biblioteca':
            return self.responder(200, biblioteca())
        m = re.match(r'^/(assets|animaciones)/(.+)$', unquote(u.path))
        if m:
            base = (ASSETS if m[1] == 'assets' else ANIMACIONES).resolve()
            p = (base / m[2]).resolve()
            if base not in p.parents:
                return self.responder(404, {'error': 'no existe'})
            return self.archivo(p, mimetypes.guess_type(p.name)[0] or 'application/octet-stream')
        m = re.match(r'^/videos/(bocetos|finales)/([A-Za-z0-9_-]+)/(I-\d{8}-\d{3})\.mp4$', unquote(u.path))
        if m:
            return self.archivo(VIDEOS / m[1] / m[2] / f'{m[3]}.mp4', 'video/mp4')
        try:
            return self.vivo(u)
        except (ValueError, SystemExit) as e:
            return self.responder(400, {'error': str(e)})

    def vivo(self, u):
        if u.path == '/api/vivo':
            vid = parse_qs(u.query).get('id', [''])[0]
            if not RE_ID.match(vid):
                raise ValueError('id no válido')
            return self.responder(200, datos_vivo(vid))
        m = re.match(r'^/vivo/voz/([0-9a-f]{16})\.mp3$', u.path)
        if m:
            return self.archivo(VOCES_VIVO / f'{m[1]}.mp3', 'audio/mpeg')
        m = re.match(r'^/vivo/(I-\d{8}-\d{3})/(.+)$', unquote(u.path))
        if not m:
            return self.responder(404, {'error': 'no existe'})
        vid, ruta = m[1], m[2]
        if ruta == 'index.html':
            return self.responder(200, pagina_vivo(vid).encode('utf-8'), 'text/html; charset=utf-8')
        if ruta == 'beat':
            beat, _ = beat_de(vid, buscar_idea(vid)[0])
            return self.archivo(beat, mimetypes.guess_type(beat.name)[0] or 'audio/mpeg') if beat else self.responder(404, {'error': 'sin beat'})
        base = (TRABAJO / vid).resolve()
        p = (base / ruta).resolve()
        if base not in p.parents:
            return self.responder(404, {'error': 'no existe'})
        return self.archivo(p, mimetypes.guess_type(p.name)[0] or 'application/octet-stream')

    def archivo(self, p, tipo):
        if not p.is_file():
            return self.responder(404, {'error': 'no existe'})
        total = p.stat().st_size
        ini, fin = 0, total - 1
        rango = re.match(r'bytes=(\d*)-(\d*)', self.headers.get('Range', ''))
        if rango and not (rango[1] or rango[2]):
            rango = None
        if rango:
            if rango[1]:
                ini, fin = int(rango[1]), int(rango[2]) if rango[2] else total - 1
            else:
                ini = total - int(rango[2])
            fin = min(fin, total - 1)
        self.send_response(206 if rango else 200)
        self.send_header('Content-Type', tipo)
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Length', str(fin - ini + 1))
        if rango:
            self.send_header('Content-Range', f'bytes {ini}-{fin}/{total}')
        self.end_headers()
        with p.open('rb') as f:
            f.seek(ini)
            resto = fin - ini + 1
            while resto > 0:
                trozo = f.read(min(1 << 16, resto))
                if not trozo:
                    break
                try:
                    self.wfile.write(trozo)
                except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
                    return
                resto -= len(trozo)

    def do_POST(self):
        u = urlparse(self.path)
        if u.path == '/api/subir':      # cuerpo = el archivo tal cual
            try:
                q = parse_qs(u.query)
                largo = int(self.headers.get('Content-Length') or 0)
                if not 0 < largo <= 2 << 30:
                    raise ValueError('archivo vacío o de más de 2 GB')
                p = destino_subida(q.get('donde', [''])[0], q.get('nombre', [''])[0])
                with p.open('wb') as f:
                    while largo:
                        trozo = self.rfile.read(min(1 << 20, largo))
                        if not trozo:
                            break
                        f.write(trozo)
                        largo -= len(trozo)
                if largo:
                    p.unlink(missing_ok=True)
                    raise ValueError('subida cortada')
                return self.responder(200, {'ruta': str(p), 'url': f'/assets/{p.relative_to(ASSETS).as_posix()}' if ASSETS in p.parents else None})
            except ValueError as e:
                return self.responder(400, {'error': str(e)})
        try:
            cuerpo = json.loads(self.rfile.read(int(self.headers.get('Content-Length') or 0)) or b'{}')
        except json.JSONDecodeError:
            return self.responder(400, {'error': 'JSON no válido'})
        if self.path == '/api/decision':
            try:
                return self.responder(200, anotar({k: cuerpo.get(k) for k in ('id', 'etapa', 'veredicto', 'frase', 'momento')}))
            except ValueError as e:
                return self.responder(400, {'error': str(e)})
        if self.path in ('/api/edicion', '/api/rehacer'):
            try:
                vid, etapa = str(cuerpo.get('id') or ''), str(cuerpo.get('etapa') or '')
                if not RE_ID.match(vid):
                    raise ValueError('id no válido')
                if self.path == '/api/edicion':
                    return self.responder(200, {'edicion': guardar_edicion(etapa, vid, cuerpo.get('borrador'))})
                return self.responder(200, lanzar(etapa, vid))
            except (ValueError, SystemExit) as e:
                return self.responder(400, {'error': str(e)})
        if self.path == '/api/voz':
            try:
                return self.responder(200, voz_vivo(cuerpo.get('texto'), cuerpo.get('velocidad')))
            except (ValueError, RuntimeError, subprocess.TimeoutExpired) as e:
                return self.responder(400, {'error': str(e)})
        if self.path == '/api/referencia':
            try:
                return self.responder(200, anadir_referencia(cuerpo))
            except ValueError as e:
                return self.responder(400, {'error': str(e)})
        if self.path == '/api/cerrar':
            fecha = str(cuerpo.get('fecha') or '')
            if not RE_FECHA.match(fecha) or not leer_lote(fecha):
                return self.responder(400, {'error': 'lote no encontrado'})
            return self.responder(200, {'seguir': cerrar_lote(fecha)})
        self.responder(404, {'error': 'no existe'})


def crear_servidor(puerto=5170):
    return ThreadingHTTPServer(('127.0.0.1', puerto), Revision)


def revisar(puerto, abrir=True):
    srv = crear_servidor(puerto)
    url = f'http://127.0.0.1:{srv.server_address[1]}/'
    print(f'Revisión en {url} (Ctrl+C para salir)')
    if abrir:
        threading.Timer(0.5, webbrowser.open, (url,)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


# ---------- órdenes ----------

def main(argv=None):
    ap = argparse.ArgumentParser(description='Fábrica de videos (ver fabrica/README.md)')
    sub = ap.add_subparsers(dest='orden', required=True)
    o = sub.add_parser('ideas', help='lote de ideas del día')
    o.add_argument('--fecha', default=hoy())
    o.add_argument('--n', type=int, default=20)
    o.add_argument('--modelo', default=COMPARAR, help='comparar (los tres, a ciegas), fable, opus, sonnet o un id')
    o.add_argument('--sin-jueces', action='store_true')
    o.add_argument('--sin-revisor', action='store_true', help='no pasar las ideas por el revisor de la cadena')
    o = sub.add_parser('revisar', help='página local de revisión')
    o.add_argument('--puerto', type=int, default=5170)
    o.add_argument('--no-abrir', action='store_true')
    o = sub.add_parser('bocetos', help='guion + boceto de cada idea que sigue')
    o.add_argument('--fecha')
    o.add_argument('--solo')
    o.add_argument('--modelo', default=COMPARAR, help='comparar (uno de los tres por idea), fable, opus, sonnet o un id')
    o = sub.add_parser('final', help='prepara el encargo del final')
    o.add_argument('id')
    o = sub.add_parser('publicar', help='copia los finales aprobados con su caption')
    o.add_argument('--fecha', default=hoy())
    o.add_argument('--modelo', default='sonnet')
    sub.add_parser('estado', help='conteo por etapa y lote')
    sub.add_parser('modelos', help='qué modelo elige el propietario (ideas que siguen, bocetos aprobados)')
    a = ap.parse_args(argv)

    if a.orden == 'ideas':
        fecha = comprobar_fecha(a.fecha)
        generar_ideas(fecha, a.n, a.modelo, revisor=not a.sin_revisor)
        if not a.sin_jueces:   # puntuar siempre: las notas guardadas sirven luego para calibrar
            r = subprocess.run([sys.executable, str(RAIZ / 'jueces' / 'jueces.py'), 'puntuar',
                                str(carpeta(fecha) / 'ideas.json')])
            if r.returncode:
                print('Aviso: los jueces fallaron; el lote sigue sin puntuaciones.', file=sys.stderr)
    elif a.orden == 'revisar':
        revisar(a.puerto, not a.no_abrir)
    elif a.orden == 'bocetos':
        fecha = a.fecha or (lotes()[-1] if lotes() else hoy())
        hacer_bocetos(comprobar_fecha(fecha), a.modelo, a.solo)
    elif a.orden == 'final':
        preparar_final(a.id)
    elif a.orden == 'publicar':
        publicar(comprobar_fecha(a.fecha), a.modelo)
    elif a.orden == 'modelos':
        imprimir_modelos()
    else:
        estado()


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    main()
