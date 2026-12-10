"""Pruebas sin red ni claude: python -m unittest discover -s fabrica/jueces/pruebas"""

import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

import calibrar as C  # noqa: E402
import jueces as J  # noqa: E402
import motores as M  # noqa: E402
import tipos as T  # noqa: E402

NOUL = {"type": "noul", "instructions": "x"}
SCORE = {"type": "score", "instructions": "x", "criteria": ["a", "b", "c", "d", "e"]}
CHOICE = {"type": "choice", "instructions": "x", "criteria": {"bien": "", "mal": "", "raro": ""}, "positivas": ["bien"]}


def idea(n, **extra):
    base = {"id": f"I-20261210-{n:03d}", "concepto": f"concepto {n}", "hook_idea": f"hook {n}",
            "hook_visual": f"visual {n}", "cuerpo": f"cuerpo {n}", "cta": "Comment GALER"}
    return dict(base, **extra)


def config(estado=None):
    c = J.cargar_config()
    c["estado"] = estado or {"jueces": {}}
    return c


class Tipos(unittest.TestCase):
    def test_noul(self):
        self.assertEqual(T.normalizar(NOUL, 0.8), {"si": 0.8, "no": 0.2})
        self.assertEqual(T.normalizar(NOUL, {"noul": 0.3}), {"si": 0.3, "no": 0.7})
        self.assertEqual(T.normalizar(NOUL, {"yes": 3, "no": 1}), {"si": 0.75, "no": 0.25})
        self.assertEqual(T.normalizar(NOUL, 7), {"si": 1.0, "no": 0.0})

    def test_score_lista_dict_y_jev(self):
        self.assertEqual(T.normalizar(SCORE, [0, 0, 1, 1, 2]), {"0": 0, "1": 0, "2": 0.25, "3": 0.25, "4": 0.5})
        self.assertEqual(T.normalizar(SCORE, {"score": 2.5})["2"], 0.5)
        self.assertEqual(T.normalizar(SCORE, {"probabilities": {"e": 1}})["4"], 1.0)   # clave = texto del nivel

    def test_choice_y_basura(self):
        self.assertEqual(T.normalizar(CHOICE, {"bien": 50, "mal": 50, "otro": 99}), {"bien": 0.5, "mal": 0.5, "raro": 0.0})
        uniforme = T.normalizar(CHOICE, {"bien": -1, "mal": float("nan")})
        self.assertAlmostEqual(sum(uniforme.values()), 1.0, places=3)
        self.assertEqual(uniforme["bien"], uniforme["raro"])
        self.assertEqual(T.normalizar(CHOICE, "texto"), uniforme)

    def test_suma_uno(self):
        for q, crudo in ((SCORE, [0.1, 0.2, 0.3]), (CHOICE, [5, 1, 1]), (NOUL, 0.123456)):
            self.assertAlmostEqual(sum(T.normalizar(q, crudo).values()), 1.0, places=3)

    def test_valor_y_signo(self):
        self.assertEqual(T.valor(SCORE, {"0": 0, "1": 0, "2": 0, "3": 0, "4": 1}), 1.0)
        self.assertEqual(T.valor(CHOICE, {"bien": 0.7, "mal": 0.3, "raro": 0}), 0.7)
        self.assertAlmostEqual(T.valor(dict(NOUL, signo=-1), {"si": 0.9, "no": 0.1}), 0.1)

    def test_validar(self):
        with self.assertRaises(T.PreguntaInvalida):
            T.validar_pregunta("q", {"type": "choice", "instructions": "x", "criteria": {"a": "", "b": ""}})
        with self.assertRaises(T.PreguntaInvalida):
            T.validar_pregunta("q", {"type": "score", "instructions": "x", "criteria": ["solo"]})
        J.cargar_config()   # los archivos editables del repo son válidos


class Puntuar(unittest.TestCase):
    def test_piezas_separadas_y_estructura(self):
        vistos = []

        def f(juez, pieza, texto, nombre, q):
            vistos.append((pieza, texto))
            return [0.5] * len(T.opciones(q))
        ideas = [idea(1), idea(2)]
        r = J.puntuar_lote(ideas, motor=M.MotorFalso(f), config=config(), etiquetas=[])
        for pieza, texto in vistos:   # cada pieza ve solo su propio texto
            self.assertTrue(texto.startswith({"concepto": "concepto", "hook_idea": "hook", "hook_visual": "visual",
                                              "cuerpo": "cuerpo"}[pieza]))
        p = r["puntuaciones"]["I-20261210-001"]["typebeat_20"]
        self.assertIn("hook_idea/para_scroll", p)
        self.assertAlmostEqual(sum(p["hook_idea/para_scroll"].values()), 1.0, places=3)
        self.assertNotIn("gusto", r["jueces"])          # sin decisiones no hay juez de gusto
        self.assertTrue(r["orden_provisional"])
        self.assertEqual(r["ocultas"], [])               # sin habilitar nunca esconde
        self.assertEqual(sorted(r["orden"]), [i["id"] for i in ideas])

    def test_orden_sigue_al_valor(self):
        def f(juez, pieza, texto, nombre, q):
            bueno = texto.endswith(" 2")
            return [0.1] * (len(T.opciones(q)) - 1) + [0.9] if bueno and q["type"] == "score" else \
                (0.9 if bueno and q["type"] == "noul" else [1] * len(T.opciones(q)))
        r = J.puntuar_lote([idea(1), idea(2), idea(3)], motor=M.MotorFalso(f), config=config(), etiquetas=[])
        self.assertEqual(r["orden"][0], "I-20261210-002")

    def test_filtro_solo_si_habilitado_con_reserva(self):
        estado = {"jueces": {"typebeat_20/hook_idea": {"ordenar": True, "filtrar": True}}}
        ideas = [idea(n) for n in range(1, 101)]
        r = J.puntuar_lote(ideas, motor=M.MotorFalso(), config=config(estado), etiquetas=[], semilla="2026-12-10")
        self.assertFalse(r["orden_provisional"])
        self.assertEqual(r["filtran"], ["typebeat_20/hook_idea"])
        self.assertEqual(len(r["ocultas"]) + len(r["reserva"]), 50)
        self.assertEqual(len(r["reserva"]), 5)
        self.assertFalse(set(r["ocultas"]) & set(r["reserva"]))

    def test_aplicar_filtro(self):
        orden = [f"i{n:03d}" for n in range(11)]
        ocultas, reserva = J.aplicar_filtro(orden, "s")
        self.assertEqual(sorted(ocultas + reserva), orden[6:])
        self.assertEqual(len(reserva), 1)
        self.assertEqual(J.aplicar_filtro(orden, "s"), (ocultas, reserva))   # reproducible

    def test_cli_no_toca_ideas(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "ideas.json"
            contenido = json.dumps({"fecha": "2026-12-10", "ideas": [idea(1), idea(2)]})
            ruta.write_text(contenido, encoding="utf-8")
            original = J.registrar_coste
            J.registrar_coste = lambda *a, **k: None
            try:
                J.main(["puntuar", str(ruta), "--motor", "falso"])
            finally:
                J.registrar_coste = original
            self.assertEqual(ruta.read_text(encoding="utf-8"), contenido)
            sal = json.loads((Path(tmp) / "puntuaciones.json").read_text(encoding="utf-8"))
            self.assertEqual(len(sal["orden"]), 2)


class Agrupacion(unittest.TestCase):
    def test_claude_agrupa_y_reintenta_lo_que_falta(self):
        motor = M.MotorClaude("haiku", por_llamada=25)
        llamadas = []

        def falso(prompt):
            llamadas.append(prompt)
            ids = [l.split(":")[0][5:] for l in prompt.splitlines() if l.startswith("- id ")]
            if len(llamadas) == 1:
                ids = ids[:-1]   # la primera respuesta olvida un item
            jueces = [l.split('"')[1] for l in prompt.splitlines() if l.startswith("### Evaluator")]
            return "```json\n" + json.dumps({i: {j: {"para_scroll": [0, 0, 1, 0, 0], "entiende": 0.7,
                                                     "reaccion": {"curiosidad": 1}} for j in jueces} for i in ids}) + "\n```"
        motor._llamar = falso
        ideas = [idea(n) for n in range(1, 31)]
        c = config()
        lista = J.definir_jueces(c, etiquetas=[])
        pedidos = J.planificar({"hook_idea": [{"id": i["id"], "texto": i["hook_idea"]} for i in ideas]}, lista, c)
        self.assertEqual(motor.estimar(pedidos), 2)
        probs, _ = J.ejecutar(pedidos, motor)
        self.assertEqual(len(llamadas), 3)               # 2 bloques + 1 reintento del que faltó
        self.assertEqual(len(probs), 30)
        self.assertEqual(probs["I-20261210-001"]["fuera_nicho"]["hook_idea"]["entiende"], {"si": 0.7, "no": 0.3})

    def test_lote_de_100_pocas_llamadas(self):
        c = config()
        ideas = [idea(n) for n in range(1, 101)]
        etiquetas = [{"id": "X", "fecha": "2026-12-01", "lote": "2026-12-01", "sigue": False, "frase": "no"}]
        lista = J.definir_jueces(c, {"X": idea(0)}, etiquetas)
        items = {p: [{"id": i["id"], "texto": J.texto_pieza(i, p)} for i in ideas] for p in (*J.PIEZAS, "idea")}
        self.assertEqual(M.MotorClaude().estimar(J.planificar(items, lista, c)), 20)   # 4 piezas x 4 + gusto 4

    def test_ollama_apagado_da_error_claro(self):
        motor = M.MotorOllama()
        motor.BASE, motor.timeout = "http://127.0.0.1:9", 2
        with self.assertRaises(M.ErrorMotor) as e:
            motor.modelos()
        self.assertIn("ollama serve", str(e.exception))


class Calibracion(unittest.TestCase):
    def test_estadistica_conocida(self):
        self.assertAlmostEqual(C.binomial_una_cola(9, 10), 11 / 1024)
        bajo, alto = C.wilson(8, 10)
        self.assertAlmostEqual(bajo, 0.4902, places=3)
        self.assertAlmostEqual(alto, 0.9433, places=3)
        r = C.resumir([1, 1, 0, 0.5])
        self.assertEqual((r["aciertos"], r["empates"], r["acierto"]), (2, 1, 0.625))

    def test_pares_caso_conocido(self):
        """El juez falso puntúa alto lo que contiene WIN: debe acertar los 12 pares y quedar habilitado
        para ordenar, no para filtrar (menos de 20)."""
        pares = [{"id": f"P{n}", "creador": "a", "pieza": "hook_idea",
                  "exito": {"texto": f"WIN hook {n}"}, "normal": {"texto": f"plain hook {n}"}} for n in range(12)]

        def f(juez, pieza, texto, nombre, q):
            alto = "WIN" in texto
            return (0.9 if alto else 0.1) if q["type"] == "noul" else \
                [0.0] * (len(T.opciones(q)) - 1) + [1.0] if alto else [1.0] + [0.0] * (len(T.opciones(q)) - 1)
        c = config()
        jueces = [j for j in J.definir_jueces(c) if j["grupo"] == "audiencia"]
        res = C.evaluar_pares(pares, jueces, M.MotorFalso(f), c)
        self.assertEqual(set(res), {f"{j['id']}/hook_idea" for j in jueces})
        r = C.resumir(res["typebeat_20/hook_idea"])
        self.assertEqual(r["acierto"], 1.0)
        self.assertEqual(C.decidir(r), {"ordenar": True, "filtrar": False})

    def test_ids_neutros(self):
        pares = [{"id": "P1", "pieza": "cuerpo", "exito": {"texto": "a"}, "normal": {"texto": "b"}}]
        items, mapa = C.preparar_pares(pares)
        self.assertTrue(all(it["id"].startswith("c") for it in items["cuerpo"]))
        self.assertEqual(set(mapa.values()), {it["id"] for it in items["cuerpo"]})

    def test_reglas_habilitar(self):
        self.assertEqual(C.decidir(C.resumir([1] * 21 + [0] * 4)), {"ordenar": True, "filtrar": True})   # 84 %, n=25
        self.assertEqual(C.decidir(C.resumir([1] * 19 + [0] * 6)), {"ordenar": True, "filtrar": False})  # 76 %
        self.assertEqual(C.decidir(C.resumir([1] * 15 + [0] * 10)), {"ordenar": False, "filtrar": False})  # p=0,21
        self.assertEqual(C.decidir(C.resumir([1] * 8)), {"ordenar": False, "filtrar": False})   # n < 10

    def test_ejemplo_prueba_no_cuenta_por_defecto(self):
        self.assertFalse(any(p["_prueba"] for p in C.cargar_pares()))
        self.assertTrue(any(p["_prueba"] for p in C.cargar_pares(incluir_prueba=True)))

    def test_formato_research_y_pares_independientes(self):
        with tempfile.TemporaryDirectory() as tmp:
            normal = {"url": "u0", "hook": "Tired of this?", "transcripcion": "Tired of this? Body zero."}
            pares = [{"creador": "x", "exito": {"url": f"u{n}", "hook": f"Hook {n}", "transcripcion": f"Hook {n} body {n}"},
                      "normal": normal} for n in (1, 2)]
            (Path(tmp) / "r.json").write_text(json.dumps({"pares": pares}), encoding="utf-8")
            res = C.cargar_pares(tmp)
            self.assertEqual(sorted(p["pieza"] for p in res), ["cuerpo", "hook_idea"])   # el 2.º par reutiliza u0
            cuerpo = next(p for p in res if p["pieza"] == "cuerpo")
            self.assertEqual((cuerpo["exito"]["texto"], cuerpo["normal"]["texto"]), ("body 1", "Body zero."))

    def test_guardar_prueba_no_toca_estado(self):
        with tempfile.TemporaryDirectory() as tmp:
            est = Path(tmp) / "estado.json"
            est.write_text('{"jueces": {}}', encoding="utf-8")
            C.guardar({"a/hook_idea": [1] * 12}, "audiencia", M.MotorFalso(), "x", True, Path(tmp) / "r.csv", est)
            self.assertEqual(json.loads(est.read_text())["jueces"], {})
            C.guardar({"a/hook_idea": [1] * 12}, "audiencia", M.MotorFalso(), "x", False, Path(tmp) / "r.csv", est)
            self.assertTrue(json.loads(est.read_text())["jueces"]["a/hook_idea"]["ordenar"])
            self.assertEqual(len((Path(tmp) / "r.csv").read_text().splitlines()), 3)


class Temporal(unittest.TestCase):
    def etiquetas(self):
        e = []
        for d in range(1, 11):
            for k in range(4):
                e.append({"id": f"I{d:02d}{k}", "fecha": f"2026-12-{d:02d}T10:0{k}:00", "lote": f"2026-12-{d:02d}",
                          "sigue": k % 2 == 0, "frase": "meh" if k % 2 else ""})
        return e

    def test_separacion(self):
        viejas, nuevas = C.separar_temporal(self.etiquetas(), 0.7)
        self.assertEqual(len(viejas) + len(nuevas), 40)
        self.assertLess(max(v["fecha"] for v in viejas), min(n["fecha"] for n in nuevas))

    def test_no_parte_una_fecha(self):
        e = [{"id": str(i), "fecha": "2026-12-01" if i < 3 else "2026-12-02", "lote": "x", "sigue": True}
             for i in range(5)]
        viejas, nuevas = C.separar_temporal(e, 0.5)
        self.assertEqual((len(viejas), len(nuevas)), (3, 2))

    def test_gusto_solo_aprende_de_lo_viejo(self):
        etiquetas = self.etiquetas()
        ideas = {e["id"]: dict(idea(0), id=e["id"], concepto=f"concepto {e['id']}", _lote=e["lote"]) for e in etiquetas}
        perspectivas = []

        class Espia(M.MotorFalso):
            def evaluar(self, pedido):
                perspectivas.extend(j["perspectiva"] for j in pedido["jueces"])
                return super().evaluar(pedido)
        res, info = C.evaluar_gusto(etiquetas, ideas, Espia(), config(), 0.7)
        _, nuevas = C.separar_temporal(etiquetas, 0.7)
        self.assertEqual(info["pares"], 6)   # 3 lotes nuevos x 2 pares seguida/descartada
        self.assertEqual(len(res["gusto/idea"]), 6)
        for n in nuevas:
            self.assertNotIn(f"concepto {n['id']}", perspectivas[0])
        self.assertIn("DISCARDED", perspectivas[0])

    def test_no_marcadas_cuentan_como_seguir(self):
        ideas = {"A": {"_lote": "2026-12-01"}, "B": {"_lote": "2026-12-01"}, "C": {"_lote": "2026-12-02"}}
        dec = [{"id": "A", "etapa": "idea", "veredicto": "descartar", "fecha": "2026-12-01T10:00", "frase": "no"}]
        et = {e["id"]: e["sigue"] for e in J.etiquetas_idea(dec, ideas, hoy="2026-12-09")}
        self.assertEqual(et, {"A": False, "B": True})   # C: lote sin decisiones, no cuenta


if __name__ == "__main__":
    unittest.main()
