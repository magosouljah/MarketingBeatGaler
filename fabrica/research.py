"""Exporta los reels de la biblioteca de Research a fabrica/conocimiento/research-reels.json.

Se ejecuta con el Python de Research (necesita su código y su base de datos):
    <venv de Research>/python fabrica/research.py
Lo llama `fabrica.py ideas` si la copia tiene más de un día. Solo lee; no imprime secretos.
"""
import json
import os
import sys
from pathlib import Path

RESEARCH = Path(os.environ.get('FABRICA_RESEARCH', r'E:\777\app\beatgaler-research\instagram-reel-transcriber'))
SALIDA = Path(__file__).resolve().parent / 'conocimiento' / 'research-reels.json'


def ids_proyecto():
    """El usuario y proyecto de Research son los mismos que usa la conexión MCP de Claude Code."""
    u, p = os.environ.get('MCP_USER_ID'), os.environ.get('MCP_PROJECT_ID')
    if u and p:
        return u, p
    cfg = json.loads((Path.home() / '.claude.json').read_text(encoding='utf-8'))
    env = cfg['mcpServers']['reel-agent']['env']
    return env['MCP_USER_ID'], env['MCP_PROJECT_ID']


def tarjeta(r):
    job, m = r['job'], r['metrics']
    t = job.get('tags') or {}
    a = job.get('analysis') or {}
    return {
        'id': job['id'], 'url': job.get('url'), 'creador': m.get('creator'),
        'fuente': job.get('source') or 'reference',
        'vistas': m.get('view_count'), 'seguidores': m.get('follower_count'),
        'alcance_x': m.get('reach_multiple'), 'banda': m.get('outcome_band'),
        'envios_1k': m.get('reshares_per_1k_views'), 'duracion_s': m.get('duration_sec'),
        'hook': (a.get('hook') or '')[:240], 'promesa': (a.get('promise') or '')[:200],
        'formato': t.get('format.type'), 'estructura': t.get('structure.type'),
        'tipo_hook': t.get('hook.type'), 'tema': t.get('topic.niche'),
        'resumen': (job.get('diagnosis') or {}).get('one_line'),
        'transcripcion': (job.get('transcript') or '')[:500],
    }


def main():
    sys.path.insert(0, str(RESEARCH))
    os.chdir(RESEARCH)
    from dotenv import load_dotenv  # noqa: E402  (como agent/mcp_server.py)
    load_dotenv(RESEARCH / '.env')
    from agent import tools  # noqa: E402  (código de Research)
    usuario, proyecto = ids_proyecto()
    filas = tools._rows(usuario, int(proyecto))
    reels = [tarjeta(r) for r in filas if (r['job'].get('analysis') or r['job'].get('transcript'))]
    reels.sort(key=lambda x: -(x['alcance_x'] or 0))
    SALIDA.write_text(json.dumps({'reels': reels}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{len(reels)} reels de Research -> {SALIDA}')


if __name__ == '__main__':
    main()
