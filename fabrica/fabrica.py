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
import json
import mimetypes
import os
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
OPCIONALES = ('receta', 'prueba')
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


def escenas_txt(texto):
    """[(segundo, línea)] del guion visual que boceto.py y los finales dejan junto al mp4."""
    return [(float(m.group(1)), m.group(2).strip()) for m in map(RE_ESCENA.match, texto.splitlines()) if m]


def texto_frase(d, guion_visual=''):
    """Frase del propietario lista para un prompt; si señala un momento, dice qué escenas caen en él."""
    m = d.get('momento')
    if not m:
        return d['frase']
    escenas = escenas_txt(guion_visual)
    dentro = [linea for k, (t, linea) in enumerate(escenas)
              if t <= m['hasta'] and (escenas[k + 1][0] if k + 1 < len(escenas) else float('inf')) > m['desde']]
    donde = f' (on screen then: {" / ".join(dentro)})' if dentro else ''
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


def prompt_ideas(numero, cantidad, con):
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
        if 'prueba' in i:
            grupos.setdefault(i['prueba']['par'], {})[i['prueba']['version']] = i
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
            if 'prueba' in i:
                c['prueba'] = i['prueba']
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


def generar_ideas(fecha, n, modelo, llm=claude, hilos=4, refrescar=True, revisor=True):
    destino = carpeta(fecha) / 'ideas.json'
    if destino.exists():
        sys.exit(f'Ya existe {destino}; bórralo o usa otra --fecha.')
    if refrescar:
        actualizar_research()
    con = conocimiento()
    prompts = carpeta(fecha) / 'prompts'
    prompts.mkdir(parents=True, exist_ok=True)

    def una(k, cantidad):
        texto = prompt_ideas(k, cantidad, con)
        (prompts / f'ideas-tanda-{k}.md').write_text(texto, encoding='utf-8')
        for intento in (1, 2):
            try:
                resp = llm(texto, modelo)
                (prompts / f'ideas-tanda-{k}.respuesta.txt').write_text(resp, encoding='utf-8')
                datos = extraer_json(resp)
                return datos.get('ideas', []) if isinstance(datos, dict) else datos
            except Exception as e:  # noqa: BLE001 — se reintenta una vez y se informa
                print(f'tanda {k}, intento {intento}: {e}', file=sys.stderr)
        return []

    with cf.ThreadPoolExecutor(hilos) as ex:
        crudas = [x for r in ex.map(lambda kc: una(*kc), enumerate(tandas(n), 1)) for x in r]

    validas, prefijo = [], fecha[:10].replace('-', '')
    for c in crudas:
        i = normalizar(c, con)
        if i is None:
            continue
        err = validar_idea({'id': f'I-{prefijo}-000', **i})
        if err:
            print(f'descartada por contrato: {"; ".join(err)}', file=sys.stderr)
            continue
        validas.append(i)
    if revisor:
        validas = revisar_ideas(validas, modelo, llm, prompts, con)
    pares, libres = pares_completos(validas)
    unicas = pares + quitar_parecidas(libres)
    ideas = [{'id': f'I-{prefijo}-{k:03d}', **i} for k, i in enumerate(unicas, 1)]
    lote = {'fecha': fecha[:10], 'generador': 'claude-cli', 'ideas': ideas}
    err = validar_lote(lote)
    if err:
        sys.exit('Lote no válido: ' + '; '.join(err[:5]))
    escribir_json(destino, lote)
    print(f'{len(ideas)} ideas, {len(pares) // 2} pares A/B ({len(crudas)} recibidas) → {destino}')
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


def validar_guion(g, vid, piezas=None, cta_fija=True):
    """Deja el guion en el formato de boceto.py; una pieza que no existe pasa a `texto`.
    Con cta_fija el cierre es siempre CTA; sin ella (edición del propietario) se respeta su voz."""
    piezas = set(piezas or piezas_disponibles())
    if not isinstance(g, dict) or not isinstance(g.get('escenas'), list):
        raise ValueError('el guion no tiene escenas')

    def escena(e, es_cta=False):
        # sin voz solo vale una escena muda con su pieza (la deja el editor)
        if not isinstance(e, dict) or not (str(e.get('voz') or '').strip() or (e.get('pieza') and not es_cta)):
            return None
        pieza = e.get('pieza') or ('cta' if es_cta else 'texto')
        datos = e.get('datos') if isinstance(e.get('datos'), dict) else {}
        if pieza not in piezas:
            pieza, datos = 'texto', ({'texto': datos['texto']} if isinstance(datos.get('texto'), str) else {})
        datos = dict(datos)
        if pieza == 'imagen' and datos.get('archivo') and not Path(datos['archivo']).is_file():
            datos = {'pedido': datos.get('pedido') or Path(str(datos['archivo'])).stem}
        if datos.get('avatar') and not Path(datos['avatar']).is_file():
            datos.pop('avatar')
        s = {'voz': str(e.get('voz') or '').strip(), 'pieza': pieza}
        for k in ('texto', 'visual'):
            if e.get(k):
                s[k] = str(e[k])
        if not s['voz'] and isinstance(e.get('segundos'), (int, float)) and 0.3 <= e['segundos'] <= 10:
            s['segundos'] = e['segundos']
        if datos:
            s['datos'] = datos
        return s

    escenas = [s for s in (escena(e) for e in g['escenas']) if s]
    if not escenas:
        raise ValueError('el guion no tiene escenas válidas')
    cta = (None if cta_fija else escena(g.get('cta'), True)) or json.loads(json.dumps(CTA))
    salida = {'id': vid, 'escenas': escenas, 'cta': cta}
    for k in ('voz', 'velocidad', 'subtitulos'):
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
    r = subprocess.run([str(py), 'boceto.py', str(guion_path), '--salida', str(temporal)], cwd=BOCETO,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    try:
        if r.returncode:
            raise RuntimeError((r.stderr or r.stdout)[-800:])
        destino_dir.mkdir(parents=True, exist_ok=True)
        for ext in ('.mp4', '.txt'):
            hecho = next(temporal.glob(f'*/{vid}{ext}'))
            shutil.move(str(hecho), destino_dir / f'{vid}{ext}')
    finally:
        shutil.rmtree(temporal, ignore_errors=True)
    return destino_dir / f'{vid}.mp4'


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
            # los ajustes de la idea valen siempre; los del boceto, los posteriores al guion actual
            visual = leer(destino / f'{vid}.txt')
            frases = [texto_frase(d, visual) for d in decisiones if d['id'] == vid and d['veredicto'] == 'ajustar'
                      and (d['etapa'] == 'idea' or (d['etapa'] == 'boceto' and motivo == 'ajustar'
                                                    and momento(d['fecha']) > mtime.get(vid, 0)))]
            texto = prompt_guion(ideas[vid], previo, frases)
            (prompts / f'guion-{vid}.md').write_text(texto, encoding='utf-8')
            resp = llm(texto, modelo)
            (prompts / f'guion-{vid}.respuesta.txt').write_text(resp, encoding='utf-8')
            escribir_json(gp, validar_guion(extraer_json(resp), vid))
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


# ---------- editor de escenas (bocetos y finales) ----------

RE_VISUAL = re.compile(r'^(\d+)\.\s+(.*)$')


def leer_txt_video(texto):
    """(duración, [guion visual por escena], [(segundo, voz)]) del .txt junto al mp4."""
    lineas = texto.splitlines()
    m = re.search(r'·\s*([\d.]+)\s*s\b', lineas[0]) if lineas else None
    visual, zona = [], False
    for linea in lineas:
        s = linea.strip()
        if s in ('GUION VISUAL', 'VOZ'):
            zona = s == 'GUION VISUAL'
        elif zona and s:
            v = RE_VISUAL.match(s)
            if v:
                visual.append(v.group(2))
            elif visual:      # una pieza de texto con salto de línea sigue en la línea de abajo
                visual[-1] += ' / ' + s
    voces = [(t, '' if v == '(sin voz)' else v) for t, v in escenas_txt(texto)]
    return (float(m.group(1)) if m else None), visual, voces


def ruta_edicion(etapa, vid):
    fecha, _ = buscar_idea(vid)
    return carpeta(fecha) / ('guiones' if etapa == 'boceto' else 'finales') / f'{vid}.edicion.json'


def escenas_video(etapa, vid, mp4):
    """Escenas del video tal como está hecho: [{voz, visual, ini, fin, cta}] y su duración."""
    dur, visual, voces = leer_txt_video(leer(mp4.with_suffix('.txt')))
    fuente = []
    if etapa == 'boceto':
        g = leer_json(carpeta(buscar_idea(vid)[0]) / 'guiones' / f'{vid}.json') or {}
        fuente = list(g.get('escenas') or []) + ([g['cta']] if g.get('cta') else [])
        if len(fuente) != len(voces):     # el guion ya cambió y el mp4 aún no: manda el .txt
            fuente = []
    n = max(len(visual), len(voces), len(fuente))
    salida = []
    for k in range(n):
        e = fuente[k] if fuente else {}
        ini = voces[k][0] if k < len(voces) else None
        fin = voces[k + 1][0] if k + 1 < len(voces) else dur
        salida.append({'voz': e.get('voz', voces[k][1] if k < len(voces) else ''),
                       'visual': e.get('visual') or (visual[k] if k < len(visual) else ''),
                       'ini': ini, 'fin': fin, 'cta': bool(fuente) and k == len(fuente) - 1})
    return salida, dur


def guardar_edicion(etapa, vid, escenas):
    """Borrador del propietario. Una escena sin voz ni guion visual queda borrada; None tira el borrador."""
    if etapa not in ('boceto', 'final'):
        raise ValueError('etapa: boceto o final')
    p = ruta_edicion(etapa, vid)
    if escenas is None:
        p.unlink(missing_ok=True)
        return None
    if not isinstance(escenas, list):
        raise ValueError('escenas: lista')
    limpias = []
    for e in escenas:
        if not isinstance(e, dict):
            raise ValueError('escena no válida')
        voz_, vis = str(e.get('voz') or '').strip(), str(e.get('visual') or '').strip()
        de = e.get('de') if isinstance(e.get('de'), int) and not isinstance(e.get('de'), bool) and e['de'] >= 0 else None
        if e.get('cta'):
            limpias.append({'voz': voz_ or CTA_VOZ, 'visual': vis, 'de': de, 'cta': True})
        elif voz_ or vis:
            limpias.append({'voz': voz_, 'visual': vis, 'de': de})
    if not any(not e.get('cta') for e in limpias):
        raise ValueError('el video se quedaría sin escenas')
    borrador = {'fecha': ahora(), 'escenas': limpias}
    escribir_json(p, borrador)
    return borrador


def prompt_edicion(idea, escenas, frases):
    return plantilla('edicion', {
        'IDEA': json.dumps(idea, ensure_ascii=False, indent=1), 'PIEZAS': leer(PIEZAS / 'README.md'),
        'NOMBRES_PIEZAS': ', '.join(piezas_disponibles()), 'ESTILO': o_nada(leer(ESTILO)),
        'ESCENAS': json.dumps(escenas, ensure_ascii=False, indent=1),
        'COMENTARIOS': '\n'.join(f'- {f}' for f in frases) or '(none)'})


def aplicar_edicion(g, ed, visual_actual, idea, frases, modelo, llm=claude):
    """Guion nuevo desde el borrador: la voz del propietario manda; una escena cuyo guion visual
    no cambió conserva su pieza, salvo que haya comentarios nuevos (entonces el modelo puede revisarla)."""
    fuente = list(g['escenas']) + [g['cta']]
    plan = []
    for k, e in enumerate(ed['escenas']):
        o = fuente[e['de']] if e['de'] is not None and e['de'] < len(fuente) else None
        antes = (o.get('visual') or (visual_actual[e['de']] if e['de'] < len(visual_actual) else '')) if o else None
        propio = bool(e['visual']) and e['visual'] != antes      # el propietario escribió o cambió lo que se ve
        plan.append({'indice': k, 'voz': e['voz'], 'visual': e['visual'], 'cta': bool(e.get('cta')),
                     'cambiar': not e.get('cta') and (o is None or propio or bool(frases)),
                     'actual': {x: o[x] for x in ('pieza', 'datos') if x in o} if o else None,
                     'propio': propio or bool(o and o.get('visual') and e['visual'] == o.get('visual')), 'o': o})
    nuevas = {}
    pedir = [{k: p[k] for k in ('indice', 'voz', 'visual', 'actual', 'cambiar')} for p in plan if not p['cta']]
    if any(p['cambiar'] for p in plan):
        r = extraer_json(llm(prompt_edicion(idea, pedir, frases), modelo))
        nuevas = {x['indice']: x for x in (r.get('escenas') or []) if isinstance(x, dict) and isinstance(x.get('indice'), int)}
    escenas, cta = [], None
    for p in plan:
        if p['cta']:
            cta = {'voz': p['voz'], 'pieza': 'cta', 'datos': (p['o'] or CTA).get('datos') or CTA['datos']}
            continue
        n = nuevas.get(p['indice']) if p['cambiar'] else None
        base = n if n and n.get('pieza') else (p['actual'] or {'pieza': 'texto', 'datos': {'texto': p['visual'] or p['voz']}})
        s = {'voz': p['voz'], 'pieza': base['pieza'], 'datos': base.get('datos') or {}}
        if p['propio'] and p['visual']:
            s['visual'] = p['visual']
        escenas.append(s)
    return validar_guion({'escenas': escenas, 'cta': cta or CTA, **{k: g[k] for k in ('voz', 'velocidad', 'subtitulos') if k in g}},
                         g['id'], cta_fija=False)


def rehacer_boceto(vid, modelo='sonnet', llm=claude, render=render_boceto):
    """Rehace un boceto: con borrador, desde la edición; sin él, con los comentarios nuevos."""
    fecha, idea = buscar_idea(vid)
    borrador = ruta_edicion('boceto', vid)
    ed = leer_json(borrador)
    if not ed:
        if not hacer_bocetos(fecha, modelo, solo=vid, llm=llm, render=render, hilos=1):
            raise ValueError('nada que rehacer (sin cambios ni comentarios nuevos) o falló: mira la consola')
        return
    gp = carpeta(fecha) / 'guiones' / f'{vid}.json'
    destino = VIDEOS / 'bocetos' / fecha
    g = json.loads(gp.read_text(encoding='utf-8'))
    visual = leer(destino / f'{vid}.txt')
    frases = [texto_frase(d, visual) for d in leer_decisiones() if d['id'] == vid and d['etapa'] == 'boceto'
              and d['veredicto'] == 'ajustar' and momento(d['fecha']) > gp.stat().st_mtime]
    nuevo = aplicar_edicion(g, ed, leer_txt_video(visual)[1], idea, frases, modelo, llm)
    shutil.copy2(gp, gp.with_name(f'{vid}.anterior.json'))
    escribir_json(gp, nuevo)
    borrador.unlink(missing_ok=True)
    return render(gp, destino, vid)


def hacer_final(vid, modelo='opus'):
    """Produce el final desde la app: Claude Code sin supervisión con el encargo de preparar_final."""
    fecha, _ = buscar_idea(vid)
    encargo = preparar_final(vid)
    mp4 = VIDEOS / 'finales' / fecha / f'{vid}.mp4'
    if mp4.is_file():          # la versión anterior se guarda aparte (no aparece en la lista)
        viejos = mp4.parent / 'anteriores'
        viejos.mkdir(parents=True, exist_ok=True)
        for ext in ('.mp4', '.txt'):
            if mp4.with_suffix(ext).is_file():
                shutil.move(str(mp4.with_suffix(ext)), viejos / f'{vid}-{dt.datetime.now():%Y%m%dT%H%M%S}{ext}')
    cmd = [shutil.which('claude') or 'claude', '-p', '--model', modelo, '--permission-mode', 'acceptEdits',
           '--allowedTools', 'Bash,Read,Write,Edit,Glob,Grep', '--output-format', 'text']
    with encargo.with_suffix('.log').open('w', encoding='utf-8') as log:
        r = subprocess.run(cmd, input=encargo.read_text(encoding='utf-8'), stdout=log, stderr=subprocess.STDOUT,
                           text=True, encoding='utf-8', errors='replace', timeout=4 * 3600, cwd=REPO)
    if r.returncode or not mp4.is_file():
        raise RuntimeError(f'el final no salió; registro en {encargo.with_suffix(".log")}')
    ruta_edicion('final', vid).unlink(missing_ok=True)
    return mp4


TRABAJOS = {}       # 'etapa:id' → {'estado': haciendo|hecho|error, 'desde', 'error'}
_trabajos = threading.Lock()


def lanzar(etapa, vid, hacer=None):
    """Rehace un boceto o hace el final en segundo plano; la página consulta TRABAJOS."""
    if etapa not in ('boceto', 'final'):
        raise ValueError('etapa: boceto o final')
    buscar_idea(vid)
    clave = f'{etapa}:{vid}'
    hacer = hacer or (lambda: rehacer_boceto(vid) if etapa == 'boceto' else hacer_final(vid))
    with _trabajos:
        if (TRABAJOS.get(clave) or {}).get('estado') == 'haciendo':
            raise ValueError('ya se está haciendo')
        TRABAJOS[clave] = {'estado': 'haciendo', 'desde': ahora()}

    def correr():
        try:
            hacer()
            fin = {'estado': 'hecho', 'desde': ahora()}
        except BaseException as e:  # noqa: BLE001 — también sys.exit de buscar_idea
            fin = {'estado': 'error', 'desde': ahora(), 'error': str(e)[-400:]}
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


def preparar_final(vid):
    fecha, idea = buscar_idea(vid)
    gp = carpeta(fecha) / 'guiones' / f'{vid}.json'
    decisiones = [d for d in leer_decisiones() if d['id'] == vid]
    visual = {e: leer(v.with_suffix('.txt')) if (v := buscar_video(e, vid)) else '' for e in ('bocetos', 'finales')}
    frases = [f'- [{d["etapa"]} {d["veredicto"]}] {texto_frase(d, visual["finales" if d["etapa"] == "final" else "bocetos"])}'
              for d in decisiones if d.get('frase')]
    editado = leer_json(carpeta(fecha) / 'finales' / f'{vid}.edicion.json')
    previo = ultimo_final_aprobado(vid)
    previo_mp4 = buscar_video('finales', previo['id']) if previo else None
    boceto = buscar_video('bocetos', vid)
    partes = [
        f'# Encargo de final — {vid}', '',
        f'Producir el video final de `{vid}` con esfuerzo alto. Guardar en '
        f'`{VIDEOS / "finales" / fecha / (vid + ".mp4")}` y al lado `{vid}.txt` con el mismo formato que el .txt del boceto: '
        f'primera línea `{vid} · <segundos> s`, luego `GUION VISUAL` con una línea numerada por escena («1. …»), '
        'una línea vacía y `VOZ` con una línea por escena «[ 2.24s] frase» (el segundo en que empieza). '
        'La página de revisión lee ese .txt para mostrar y editar las escenas.',
        'Reglas: AGENTS.md del repo (revisión con contador de frames, caso en learning/cases/, no inventar).', '',
        '## Regla principal', 'Superar al último final aprobado'
        + (f' (`{previo["id"]}`, {previo_mp4 or "mp4 no encontrado"}): verlo antes de empezar y mejorar ritmo, hook y acabado.'
           if previo else ': aún no hay ninguno; este marca el listón.'), '',
        '## Idea', '```json', json.dumps(idea, ensure_ascii=False, indent=2), '```', '',
        '## Guion aprobado', f'Boceto: {boceto or "no encontrado"}', '```json',
        leer(gp).strip() or '(sin guion)', '```', '',
        *(['## Guion editado por el propietario (manda: su voz palabra por palabra y lo que pide ver en cada escena)',
            '```json', json.dumps(editado['escenas'], ensure_ascii=False, indent=1), '```', ''] if editado else []),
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
        escenas, dur = escenas_video(nombre, vid, mp4)
        try:
            borrador = leer_json(ruta_edicion(nombre, vid))
        except SystemExit:
            borrador = None
        salida.append({'id': vid, 'video': f'/videos/{etapa}/{fecha}/{vid}.mp4?v={int(mp4.stat().st_mtime)}',
                       'guion': leer(mp4.with_suffix('.txt')), 'escenas': escenas, 'duracion': dur, 'edicion': borrador,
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
    return {'fecha': fecha, 'fechas': fechas_disponibles(), 'cerrado': lote_cerrado(lote['ideas'], ult),
            'ideas': ideas, 'bocetos': videos_de('bocetos', fecha, ult), 'finales': videos_de('finales', fecha, ult),
            'trabajos': dict(TRABAJOS)}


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
        m = re.match(r'^/videos/(bocetos|finales)/([A-Za-z0-9_-]+)/(I-\d{8}-\d{3})\.mp4$', unquote(u.path))
        if m:
            return self.video(VIDEOS / m[1] / m[2] / f'{m[3]}.mp4')
        self.responder(404, {'error': 'no existe'})

    def video(self, p):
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
        self.send_header('Content-Type', 'video/mp4')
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
                    return self.responder(200, {'edicion': guardar_edicion(etapa, vid, cuerpo.get('escenas'))})
                return self.responder(200, lanzar(etapa, vid))
            except (ValueError, SystemExit) as e:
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
    o.add_argument('--modelo', default='opus')
    o.add_argument('--sin-jueces', action='store_true')
    o.add_argument('--sin-revisor', action='store_true', help='no pasar las ideas por el revisor de la cadena')
    o = sub.add_parser('revisar', help='página local de revisión')
    o.add_argument('--puerto', type=int, default=5170)
    o.add_argument('--no-abrir', action='store_true')
    o = sub.add_parser('bocetos', help='guion + boceto de cada idea que sigue')
    o.add_argument('--fecha')
    o.add_argument('--solo')
    o.add_argument('--modelo', default='sonnet')
    o = sub.add_parser('final', help='prepara el encargo del final')
    o.add_argument('id')
    o = sub.add_parser('publicar', help='copia los finales aprobados con su caption')
    o.add_argument('--fecha', default=hoy())
    o.add_argument('--modelo', default='sonnet')
    sub.add_parser('estado', help='conteo por etapa y lote')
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
    else:
        estado()


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    main()
