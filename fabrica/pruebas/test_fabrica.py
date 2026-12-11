"""Pruebas de la fábrica: contrato, decisiones, selección de bocetos y servidor de revisión.
No llaman a claude ni renderizan: se inyecta un generador y un render falsos.

    python -m unittest discover -s fabrica/pruebas
"""
import contextlib
import io
import json
import sys
import tempfile
import threading
import unittest
import unittest.mock
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fabrica as fb  # noqa: E402


def idea(n=1, **cambios):
    i = {'id': f'I-20261210-{n:03d}', 'fuente': 'propia', 'referencias': [], 'concepto': f'concepto {n}',
         'deseo': 'ingresos', 'hook_idea': f'hook number {n}', 'hook_visual': 'algo grande',
         'loops': [{'abre': '¿qué error?', 'cierra': 'este; ¿cómo se arregla?'}, {'abre': '¿cómo?', 'cierra': 'así'}],
         'valor': 'el arreglo', 'cuerpo': 'ritmo', 'estrategias': [], 'beatgaler': 'Gallery filtra',
         'guion_hablado': 'You lose money.\nHere is why.', 'v2': False, 'cta': 'Comment GALER', 'formato': 'hyperframes'}
    i.update(cambios)
    return i


def decision(vid, etapa, veredicto, frase=None, fecha='2026-12-10T10:00:00'):
    d = {'fecha': fecha, 'id': vid, 'etapa': etapa, 'veredicto': veredicto}
    if frase:
        d['frase'] = frase
    return d


class Aislado(unittest.TestCase):
    """Datos y videos en una carpeta temporal."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.antes = fb.DATOS, fb.VIDEOS, fb.CONOCIMIENTO
        fb.DATOS, fb.VIDEOS, fb.CONOCIMIENTO = base / 'datos', base / 'videos', base / 'conocimiento'

    def tearDown(self):
        fb.DATOS, fb.VIDEOS, fb.CONOCIMIENTO = self.antes
        self.tmp.cleanup()

    def lote(self, fecha, ideas):
        fb.escribir_json(fb.carpeta(fecha) / 'ideas.json', {'fecha': fecha[:10], 'generador': 'claude-cli', 'ideas': ideas})


class Contrato(unittest.TestCase):
    def test_idea_valida(self):
        self.assertEqual(fb.validar_idea(idea()), [])

    def test_errores(self):
        self.assertTrue(fb.validar_idea({k: v for k, v in idea().items() if k != 'cuerpo'}))
        self.assertTrue(fb.validar_idea(idea(id='I-2026-1')))
        self.assertTrue(fb.validar_idea(idea(fuente='robada')))
        self.assertTrue(fb.validar_idea(idea(referencias=['R-001'])))           # propia con referencias
        self.assertTrue(fb.validar_idea(idea(fuente='adaptada')))               # adaptada sin referencias
        self.assertTrue(fb.validar_idea(idea(v2='no')))
        self.assertTrue(fb.validar_idea(idea(formato='remotion')))
        self.assertTrue(fb.validar_idea({**idea(), 'extra': 1}))

    def test_loops_y_prueba(self):
        self.assertTrue(fb.validar_idea(idea(loops=[{'abre': 'a', 'cierra': 'b'}])))            # menos de 2
        self.assertTrue(fb.validar_idea(idea(loops=[{'abre': 'a', 'cierra': ''}] * 2)))         # sin cierre
        pr = {'pregunta': 'B5', 'variable': 'app', 'par': 'P1', 'version': 'A'}
        self.assertEqual(fb.validar_idea(idea(prueba=pr)), [])
        self.assertTrue(fb.validar_idea(idea(prueba={**pr, 'version': 'C'})))
        lote = {'fecha': '2026-12-10', 'generador': 'claude-cli', 'ideas': [idea(1, prueba=pr)]}
        self.assertTrue(any('incompleto' in e for e in fb.validar_lote(lote)))

    def test_pares_completos(self):
        pr = lambda par, v: {'pregunta': 'B5', 'variable': 'app', 'par': par, 'version': v}
        ideas = [idea(1, prueba=pr('x', 'A')), idea(2, prueba=pr('x', 'B')), idea(3, prueba=pr('y', 'A')), idea(4)]
        pares, libres = fb.pares_completos(ideas)
        self.assertEqual([(i['id'], i['prueba']['par']) for i in pares], [('I-20261210-001', 'P1'), ('I-20261210-002', 'P1')])
        self.assertEqual([i['id'] for i in libres], ['I-20261210-004'])

    def test_aplicar_revision(self):
        con = {'ids_estrategias': set(), 'ids_referencias': set(), 'prueba': None}
        ideas = [{k: v for k, v in idea(n).items() if k != 'id'} for n in (1, 2, 3, 4)]
        rev = {'ideas': [{'indice': 0, 'pasa': True},
                         {'indice': 1, 'pasa': False, 'motivo': 'narra', 'corregida': {'guion_hablado': 'Better line.'}},
                         {'indice': 2, 'pasa': False, 'motivo': 'sin arreglo', 'corregida': None}]}
        salida, quitadas = fb.aplicar_revision(ideas, rev, con)
        self.assertEqual([i['concepto'] for i in salida], ['concepto 1', 'concepto 2', 'concepto 4'])   # la 4 sin veredicto se queda
        self.assertEqual(salida[1]['guion_hablado'], 'Better line.')
        self.assertEqual(len(quitadas), 1)

    def test_prompt_con_pares(self):
        con = {'ids_estrategias': set(), 'ids_referencias': {'1_x'}, 'comprador': '', 'estrategias': '',
               'referencias': '', 'recetas': '', 'estilo': '',
               'prueba': {'pares': 4, 'pregunta': 'B5', 'variable': 'app', 'A': 'sí', 'B': 'no'}}
        with unittest.mock.patch.object(fb, 'opiniones', return_value=''):
            texto = fb.prompt_ideas(1, 20, con)
            self.assertIn('8 more ideas forming 4 A/B pairs', texto)
            self.assertIn('0 more ideas forming 0 A/B pairs', fb.prompt_ideas(2, 20, con))

    def test_lote_ids_unicos(self):
        lote = {'fecha': '2026-12-10', 'generador': 'claude-cli', 'ideas': [idea(1), idea(1)]}
        self.assertTrue(any('repetido' in e for e in fb.validar_lote(lote)))

    def test_decision(self):
        self.assertEqual(fb.validar_decision(decision('I-20261210-001', 'idea', 'seguir')), [])
        self.assertTrue(fb.validar_decision(decision('I-20261210-001', 'idea', 'descartar')))   # sin frase
        self.assertTrue(fb.validar_decision(decision('I-20261210-001', 'idea', 'aprobar')))
        self.assertTrue(fb.validar_decision(decision('I-20261210-001', 'boceto', 'ajustar', '  ')))

    def test_normalizar_y_parecidas(self):
        con = {'ids_estrategias': {'R-001'}, 'ids_referencias': set()}
        n = fb.normalizar({'fuente': 'propia', 'referencias': ['x'], 'concepto': 'a', 'hook_idea': 'b',
                           'hook_visual': 'c', 'cuerpo': 'd', 'estrategias': ['R-001', 'R-999'],
                           'beatgaler': 'e', 'v2': 'true', 'cta': 'f'}, con)
        self.assertEqual((n['referencias'], n['estrategias'], n['v2']), ([], ['R-001'], False))

    def test_solo_reels_reales_de_research(self):
        con = {'ids_estrategias': set(), 'ids_referencias': {'2_DdAPkf_MLG0'}}
        n = fb.normalizar({'fuente': 'adaptada', 'referencias': ['2_DdAPkf_MLG0', 'REF-001', '2_inventado'],
                           'concepto': 'a', 'hook_idea': 'b', 'hook_visual': 'c', 'cuerpo': 'd',
                           'beatgaler': 'e', 'cta': 'f', 'estrategias': [], 'v2': False}, con)
        self.assertEqual(n['referencias'], ['2_DdAPkf_MLG0'])
        casi = [idea(1, concepto='Producer loses a beat in 800 files'), idea(2, concepto='Producer loses a beat in 800 files!'),
                idea(3, concepto='Something completely different here')]
        self.assertEqual([i['id'] for i in fb.quitar_parecidas(casi)], ['I-20261210-001', 'I-20261210-003'])

    def test_reparto_y_tandas(self):
        self.assertEqual(fb.reparto(100), (50, 25, 25))
        self.assertEqual(fb.reparto(10, hay_referencias=False), (0, 0, 10))
        self.assertEqual(fb.tandas(100), [20, 20, 20, 20, 20])
        self.assertEqual(fb.tandas(20), [20])
        self.assertEqual(fb.tandas(5), [5])

    def test_extraer_json(self):
        self.assertEqual(fb.extraer_json('Sure:\n```json\n{"ideas": []}\n```'), {'ideas': []})

    def test_guion_pieza_inexistente(self):
        g = fb.validar_guion({'escenas': [{'voz': 'Hi.', 'pieza': 'holograma', 'datos': {'texto': 'HI'}},
                                          {'voz': 'Look.', 'pieza': 'imagen', 'datos': {'archivo': 'Z:/no/existe.png'}},
                                          {'voz': ''}]}, 'I-20261210-001', ['texto', 'imagen', 'cta'])
        self.assertEqual(g['escenas'][0], {'voz': 'Hi.', 'pieza': 'texto', 'datos': {'texto': 'HI'}})
        self.assertEqual(g['escenas'][1]['datos'], {'pedido': 'existe'})
        self.assertEqual(len(g['escenas']), 2)
        self.assertEqual(g['cta']['pieza'], 'cta')


class Decisiones(Aislado):
    def test_la_ultima_manda(self):
        vid = 'I-20261210-001'
        fb.anotar(decision(vid, 'idea', 'descartar', 'aburrida'))
        fb.anotar(decision(vid, 'idea', 'seguir'))
        fb.anotar(decision(vid, 'boceto', 'ajustar', 'más rápido'))
        with (fb.DATOS / 'decisiones.jsonl').open('a', encoding='utf-8') as f:
            f.write('basura no json\n')
        ult = fb.ultimas(fb.leer_decisiones())
        self.assertEqual(ult[(vid, 'idea')]['veredicto'], 'seguir')
        self.assertEqual(ult[(vid, 'boceto')]['frase'], 'más rápido')

    def test_comentario_con_momento(self):
        vid = 'I-20261210-001'
        d = fb.anotar({'id': vid, 'etapa': 'boceto', 'veredicto': 'ajustar', 'frase': 'más rápido',
                       'momento': {'desde': 2.04, 'hasta': 5.5}})
        self.assertEqual(d['momento'], {'desde': 2.04, 'hasta': 5.5})
        with self.assertRaises(ValueError):
            fb.anotar({'id': vid, 'etapa': 'boceto', 'veredicto': 'ajustar', 'frase': 'x', 'momento': {'desde': 5, 'hasta': 2}})
        with self.assertRaises(ValueError):
            fb.anotar({'id': vid, 'etapa': 'idea', 'veredicto': 'ajustar', 'frase': 'x', 'momento': {'desde': 1, 'hasta': 2}})
        visual = 'X · 12 s\n\n[ 0.10s] Line one.   (pantalla: a)\n[ 2.24s] Line two.\n[ 5.42s] Line three.\n[ 7.97s] Line four.'
        t = fb.texto_frase(d, visual)
        self.assertIn('[2.0–5.5 s', t)
        self.assertIn('Line two.', t)
        self.assertIn('Line three.', t)
        self.assertNotIn('Line four.', t)
        self.assertEqual(fb.texto_frase({'frase': 'general'}, visual), 'general')

    def test_anotar_rechaza(self):
        with self.assertRaises(ValueError):
            fb.anotar({'id': 'I-20261210-001', 'etapa': 'idea', 'veredicto': 'descartar'})


class SeleccionBocetos(unittest.TestCase):
    ideas = [idea(n) for n in range(1, 6)]

    def test_seleccion(self):
        i = [x['id'] for x in self.ideas]
        ult = fb.ultimas([decision(i[0], 'idea', 'seguir'), decision(i[1], 'idea', 'descartar', 'no'),
                          decision(i[2], 'idea', 'seguir'), decision(i[2], 'boceto', 'ajustar', 'más corto', '2026-12-10T12:00:00'),
                          decision(i[3], 'idea', 'seguir'), decision(i[3], 'boceto', 'aprobar')])
        guion = {i[2]: fb.momento('2026-12-10T11:00:00'), i[3]: 0}
        sel = fb.pendientes_boceto(self.ideas, ult, guion, {})
        self.assertEqual(sel, [(i[0], 'nuevo'), (i[2], 'ajustar')])   # i[4] sin decisión y lote abierto
        # el ajuste ya está aplicado si el guion es posterior; falta solo el render
        guion[i[2]] = fb.momento('2026-12-10T13:00:00')
        self.assertIn((i[2], 'render'), fb.pendientes_boceto(self.ideas, ult, guion, {}))
        self.assertNotIn(i[2], [v for v, _ in fb.pendientes_boceto(self.ideas, ult, guion, {i[2]: True})])

    def test_ajuste_de_idea(self):
        vid = self.ideas[0]['id']
        ult = fb.ultimas([decision(vid, 'idea', 'ajustar', 'menos bro', '2026-12-10T12:00:00')])
        self.assertEqual(fb.pendientes_boceto(self.ideas, ult, {}, {}), [(vid, 'nuevo')])
        # guion anterior al ajuste → se rehace; posterior → no
        self.assertIn((vid, 'ajustar'), fb.pendientes_boceto(self.ideas, ult, {vid: fb.momento('2026-12-10T11:00:00')}, {vid: True}))
        self.assertEqual(fb.pendientes_boceto(self.ideas, ult, {vid: fb.momento('2026-12-10T13:00:00')}, {vid: True}), [])
        self.assertEqual(fb.validar_decision(decision(vid, 'idea', 'ajustar', 'menos bro')), [])

    def test_lote_cerrado_y_solo(self):
        i = [x['id'] for x in self.ideas]
        self.assertEqual(fb.pendientes_boceto(self.ideas, {}, {}, {}, solo=i[4]), [(i[4], 'nuevo')])
        ult = fb.ultimas([decision(x, 'idea', 'seguir') for x in i])
        self.assertEqual(len(fb.pendientes_boceto(self.ideas, ult, {}, {})), 5)


class Circuito(Aislado):
    """ideas y bocetos de punta a punta con generador y render falsos."""

    def test_ideas_y_bocetos(self):
        llamadas = []

        def llm(prompt, modelo):
            llamadas.append(prompt)
            if '"escenas"' in prompt:
                return '{"id": "x", "escenas": [{"voz": "Too many files.", "pieza": "finder", "datos": {"items": 900}}], "cta": {"voz": "Comment galer.", "pieza": "cta"}}'
            k = len(llamadas)
            return json.dumps({'ideas': [{**{c: v for c, v in idea(n).items() if c not in ('id', 'formato')},
                                          'concepto': f'tanda {k} idea {n} ' + 'xyzw'[n % 4] * n * 3}
                                         for n in range(1, 4)]})

        renders = []

        def render(gp, destino, vid):
            renders.append(vid)
            destino.mkdir(parents=True, exist_ok=True)
            (destino / f'{vid}.mp4').write_bytes(b'mp4')
            return destino / f'{vid}.mp4'

        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            lote = fb.generar_ideas('2026-12-10', 3, 'haiku', llm=llm, refrescar=False)
            self.assertEqual(fb.validar_lote(lote), [])
            self.assertTrue((fb.carpeta('2026-12-10') / 'prompts' / 'ideas-tanda-1.md').is_file())
            primera = lote['ideas'][0]['id']
            fb.anotar(decision(primera, 'idea', 'seguir'))
            hechos = fb.hacer_bocetos('2026-12-10', 'haiku', llm=llm, render=render)
        self.assertEqual(hechos, [primera])
        g = json.loads((fb.carpeta('2026-12-10') / 'guiones' / f'{primera}.json').read_text(encoding='utf-8'))
        self.assertEqual(g['id'], primera)
        self.assertEqual(g['escenas'][0]['pieza'], 'finder')


class Servidor(Aislado):
    def setUp(self):
        super().setUp()
        self.lote('2026-12-10', [idea(1), idea(2)])
        self.srv = fb.crear_servidor(0)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.url = f'http://127.0.0.1:{self.srv.server_address[1]}'

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        super().tearDown()

    def post(self, ruta, cuerpo):
        req = urllib.request.Request(self.url + ruta, json.dumps(cuerpo).encode(), {'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            with e:
                return e.code, json.loads(e.read())

    def test_post_decision_y_cerrar(self):
        self.assertEqual(self.srv.server_address[0], '127.0.0.1')
        estado, d = self.post('/api/decision', {'id': 'I-20261210-001', 'etapa': 'idea', 'veredicto': 'descartar', 'frase': 'vista mil veces'})
        self.assertEqual(estado, 200)
        self.assertEqual(fb.ultimas(fb.leer_decisiones())[('I-20261210-001', 'idea')]['frase'], 'vista mil veces')
        self.assertEqual(self.post('/api/decision', {'id': 'I-20261210-001', 'etapa': 'idea', 'veredicto': 'descartar'})[0], 400)
        self.assertEqual(self.post('/api/cerrar', {'fecha': '2026-12-10'}), (200, {'seguir': 1}))
        with urllib.request.urlopen(self.url + '/api/datos?fecha=2026-12-10') as r:
            datos = json.loads(r.read())
        self.assertTrue(datos['cerrado'])
        self.assertEqual([i['decision']['veredicto'] for i in datos['ideas']], ['descartar', 'seguir'])
        with urllib.request.urlopen(self.url + '/') as r:
            self.assertIn(b'app.js', r.read())

    def test_video_con_rango(self):
        p = fb.VIDEOS / 'bocetos' / '2026-12-10' / 'I-20261210-001.mp4'
        p.parent.mkdir(parents=True)
        p.write_bytes(b'0123456789')
        req = urllib.request.Request(self.url + '/videos/bocetos/2026-12-10/I-20261210-001.mp4', headers={'Range': 'bytes=2-5'})
        with urllib.request.urlopen(req) as r:
            self.assertEqual((r.status, r.read()), (206, b'2345'))
        with urllib.request.urlopen(self.url + '/api/datos?fecha=2026-12-10') as r:
            self.assertEqual(len(json.loads(r.read())['bocetos']), 1)


if __name__ == '__main__':
    unittest.main()
