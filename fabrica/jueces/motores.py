"""Motores intercambiables. Todos reciben el mismo «pedido» y devuelven distribuciones normalizadas.

pedido = {"pieza": "hook_idea", "jueces": [{"id", "perspectiva"}], "preguntas": {nombre: pregunta},
          "items": [{"id", "texto"}]}
respuesta = {item_id: {juez_id: {pregunta: {opción: p}}}}   (lo que falte, falta: no se inventa)

Método de probabilidades del motor `claude` (elegido): distribución explícita en JSON.
El CLI no da logprobs ni temperatura, así que la alternativa sería muestrear N veces cada lote
(N veces más llamadas a la suscripción). Pedir la distribución en una sola llamada, con varias ideas
por llamada, cuesta 1 llamada por bloque; su calibración absoluta es floja, pero aquí solo importa
el ORDEN, y ese orden lo mide `calibrar.py` con resultados reales. Si se quiere menos ruido,
`muestras=k` repite la llamada k veces y promedia (k× coste).
"""

import importlib.util
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

import tipos

PIEZAS_TEXTO = {
    "concepto": "the CONCEPT of a short video (one sentence: what it is about)",
    "hook_idea": "the HOOK LINE: what is said or read in the first 3 seconds",
    "hook_visual": "the VISUAL HOOK: what is seen in the first 2 seconds",
    "cuerpo": "the BODY: how the video keeps attention until the end",
    "idea": "a whole video idea card, as the owner saw it when deciding",
}


class ErrorMotor(RuntimeError):
    pass


class Motor:
    nombre = "base"

    def __init__(self, modelo=None):
        self.modelo = modelo
        self.llamadas = 0
        self.coste_usd = 0.0
        self.tokens = {"entrada": 0, "salida": 0}

    def estimar(self, pedidos):
        raise NotImplementedError

    def evaluar(self, pedido):
        raise NotImplementedError

    def resumen(self):
        return {"motor": self.nombre, "modelo": self.modelo, "llamadas": self.llamadas,
                "coste_usd": round(self.coste_usd, 4), "tokens": dict(self.tokens)}


# ---------------------------------------------------------------- motor falso (pruebas)

class MotorFalso(Motor):
    """Sin red. `funcion(juez_id, pieza, texto, nombre, pregunta) -> crudo` decide la respuesta;
    por defecto, un pseudoazar estable por texto."""
    nombre = "falso"

    def __init__(self, funcion=None, por_llamada=25):
        super().__init__("falso")
        self.funcion = funcion or self._azar
        self.por_llamada = por_llamada

    @staticmethod
    def _azar(juez, pieza, texto, nombre, pregunta):
        rnd = random.Random(f"{juez}|{pieza}|{texto}|{nombre}")
        return [rnd.random() for _ in tipos.opciones(pregunta)]

    def estimar(self, pedidos):
        return sum(math.ceil(len(p["items"]) / self.por_llamada) for p in pedidos)

    def evaluar(self, pedido):
        self.llamadas += math.ceil(len(pedido["items"]) / self.por_llamada)
        salida = {}
        for item in pedido["items"]:
            salida[item["id"]] = {
                j["id"]: {n: tipos.normalizar(q, self.funcion(j["id"], pedido["pieza"], item["texto"], n, q))
                          for n, q in pedido["preguntas"].items()}
                for j in pedido["jueces"]}
        return salida


# ---------------------------------------------------------------- utilidades de prompt

def _describir_preguntas(preguntas):
    lineas = []
    for nombre, q in preguntas.items():
        if q["type"] == "noul":
            lineas.append(f'- "{nombre}" (yes/no): {q["instructions"]} -> answer ONE number = P(yes).')
        else:
            ops = tipos.opciones(q)
            textos = q["criteria"] if q["type"] == "score" else [q["criteria"][o] for o in ops]
            detalle = "; ".join(f"[{i}] {o}: {t}" if q["type"] == "choice" else f"[{i}] {t}"
                                for i, (o, t) in enumerate(zip(ops, textos)))
            lineas.append(f'- "{nombre}" ({q["type"]}, {len(ops)} options): {q["instructions"]} '
                          f"Options in order: {detalle} -> answer a LIST of {len(ops)} probabilities in that order.")
    return "\n".join(lineas)


def _describir_jueces(jueces):
    return "\n\n".join(f'### Evaluator "{j["id"]}"\n{j["perspectiva"]}' for j in jueces)


SISTEMA = ("You are a panel of independent evaluators of short-form video ideas. Answer every question "
           "from each evaluator's own point of view, never mixing them. Give honest probabilities that "
           "reflect real uncertainty (avoid 0 and 1 unless certain). Reply with ONE JSON object only, "
           "no prose, no code fences.")


def prompt_lote(pedido, items):
    ids = [it["id"] for it in items]
    ejemplo_q = {n: ([0.5] if q["type"] != "noul" else 0.5) for n, q in pedido["preguntas"].items()}
    ejemplo = {ids[0]: {pedido["jueces"][0]["id"]: ejemplo_q}}
    cuerpo = "\n".join(f"- id {it['id']}: {json.dumps(it['texto'], ensure_ascii=False)}" for it in items)
    return (f"Each item below is {PIEZAS_TEXTO.get(pedido['pieza'], pedido['pieza'])}. Judge ONLY that piece "
            f"as written; do not imagine the rest of the video.\n\n"
            f"## Evaluators\n{_describir_jueces(pedido['jueces'])}\n\n"
            f"## Questions (same for every evaluator and item)\n{_describir_preguntas(pedido['preguntas'])}\n\n"
            f"## Items\n{cuerpo}\n\n"
            f"## Output\nJSON object: item id -> evaluator id -> question name -> answer. "
            f"Every item ({len(items)}), every evaluator ({len(pedido['jueces'])}), every question. "
            f"Shape example (lists must have the full length): {json.dumps(ejemplo)}")


def extraer_json(texto):
    texto = re.sub(r"^```(?:json)?|```$", "", (texto or "").strip(), flags=re.M).strip()
    ini, fin = texto.find("{"), texto.rfind("}")
    if ini < 0 or fin <= ini:
        raise ErrorMotor("la respuesta no contiene JSON")
    try:
        return json.loads(texto[ini:fin + 1])
    except json.JSONDecodeError as exc:
        raise ErrorMotor(f"JSON inválido en la respuesta: {exc}") from exc


def interpretar(pedido, datos, items):
    """Normaliza lo que el modelo devolvió; ignora ids, jueces o preguntas que no se pidieron."""
    salida = {}
    for it in items:
        por_juez = datos.get(it["id"]) if isinstance(datos, dict) else None
        if not isinstance(por_juez, dict):
            continue
        for j in pedido["jueces"]:
            resp = por_juez.get(j["id"])
            if not isinstance(resp, dict):
                continue
            for n, q in pedido["preguntas"].items():
                if n in resp:
                    salida.setdefault(it["id"], {}).setdefault(j["id"], {})[n] = tipos.normalizar(q, resp[n])
    return salida


def promediar(muestras):
    """Media de varias respuestas {item: {juez: {preg: dist}}}; cada distribución sigue sumando 1."""
    acum, cuenta = {}, {}
    for m in muestras:
        for i, pj in m.items():
            for j, pq in pj.items():
                for n, dist in pq.items():
                    clave = (i, j, n)
                    cuenta[clave] = cuenta.get(clave, 0) + 1
                    d = acum.setdefault(clave, {})
                    for o, p in dist.items():
                        d[o] = d.get(o, 0.0) + p
    salida = {}
    for (i, j, n), d in acum.items():
        salida.setdefault(i, {}).setdefault(j, {})[n] = {o: round(p / cuenta[(i, j, n)], 4) for o, p in d.items()}
    return salida


# ---------------------------------------------------------------- Claude CLI (suscripción)

class MotorClaude(Motor):
    nombre = "claude"

    def __init__(self, modelo="haiku", por_llamada=25, muestras=1, timeout=600):
        super().__init__(modelo)
        self.por_llamada, self.muestras, self.timeout = por_llamada, max(1, muestras), timeout
        self.exe = shutil.which("claude")

    def estimar(self, pedidos):
        return sum(math.ceil(len(p["items"]) / self.por_llamada) for p in pedidos) * self.muestras

    def _llamar(self, prompt):
        if not self.exe:
            raise ErrorMotor("no encuentro el CLI `claude` en el PATH")
        with tempfile.TemporaryDirectory() as tmp:
            sistema = Path(tmp) / "sistema.txt"
            sistema.write_text(SISTEMA, encoding="utf-8")
            orden = [self.exe, "-p", "--model", self.modelo, "--output-format", "json",
                     "--system-prompt-file", str(sistema), "--tools", "", "--no-session-persistence"]
            try:
                r = subprocess.run(orden, input=prompt, capture_output=True, text=True, encoding="utf-8",
                                   errors="replace", cwd=tmp, timeout=self.timeout)
            except subprocess.TimeoutExpired as exc:
                raise ErrorMotor(f"claude tardó más de {self.timeout} s") from exc
        self.llamadas += 1
        try:
            env = json.loads(r.stdout)
        except json.JSONDecodeError:
            raise ErrorMotor(f"claude no devolvió JSON (código {r.returncode}): {(r.stderr or r.stdout)[:300]}")
        if env.get("is_error") or r.returncode != 0:
            raise ErrorMotor(f"claude falló: {str(env.get('result'))[:300]}")
        self.coste_usd += float(env.get("total_cost_usd") or 0)
        uso = env.get("usage") or {}
        self.tokens["entrada"] += int(uso.get("input_tokens") or 0) + int(uso.get("cache_read_input_tokens") or 0) \
            + int(uso.get("cache_creation_input_tokens") or 0)
        self.tokens["salida"] += int(uso.get("output_tokens") or 0)
        return env.get("result") or ""

    def evaluar(self, pedido):
        items = pedido["items"]
        muestras = []
        for _ in range(self.muestras):
            salida = {}
            for ini in range(0, len(items), self.por_llamada):
                bloque = items[ini:ini + self.por_llamada]
                salida.update(interpretar(pedido, extraer_json(self._llamar(prompt_lote(pedido, bloque))), bloque))
                faltan = [it for it in bloque if it["id"] not in salida]
                if faltan:   # un reintento solo para lo que faltó
                    salida.update(interpretar(pedido, extraer_json(self._llamar(prompt_lote(pedido, faltan))), faltan))
            muestras.append(salida)
        return promediar(muestras) if len(muestras) > 1 else muestras[0]


# ---------------------------------------------------------------- Ollama (local, gratis)

class MotorOllama(Motor):
    """Una llamada por (idea, juez, pregunta), respuesta de un solo símbolo y probabilidades por logprobs.
    Si la versión de Ollama no devuelve logprobs, pide la distribución en JSON como `claude`."""
    nombre = "ollama"
    BASE = os.environ.get("OLLAMA_HOST_URL", "http://127.0.0.1:11434")

    def __init__(self, modelo="qwen2.5:7b-instruct", timeout=120):
        super().__init__(modelo)
        self.timeout = timeout

    def _post(self, ruta, cuerpo=None):
        datos = None if cuerpo is None else json.dumps(cuerpo).encode()
        req = urllib.request.Request(self.BASE + ruta, data=datos, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return json.loads(r.read().decode())
        except urllib.error.URLError as exc:
            raise ErrorMotor(f"Ollama no responde en {self.BASE} ({exc.reason}). Arráncalo con `ollama serve`.") from exc

    def modelos(self):
        return [m["name"] for m in self._post("/api/tags").get("models", [])]

    def comprobar(self):
        disponibles = self.modelos()
        if self.modelo not in disponibles:
            raise ErrorMotor(f"Ollama no tiene el modelo {self.modelo}. Disponibles: {disponibles or 'ninguno'}. "
                             f"Descárgalo con `ollama pull {self.modelo}`.")

    def estimar(self, pedidos):
        return sum(len(p["items"]) * len(p["jueces"]) * len(p["preguntas"]) for p in pedidos)

    def _una(self, pedido, juez, texto, nombre, q):
        ops = tipos.opciones(q)
        codigos = ["Y", "N"] if q["type"] == "noul" else [chr(65 + i) for i in range(len(ops))]
        if q["type"] == "noul":
            leyenda = "Y = yes, N = no"
        else:
            textos = q["criteria"] if q["type"] == "score" else [q["criteria"][o] for o in ops]
            leyenda = "; ".join(f"{c} = {t}" for c, t in zip(codigos, textos))
        prompt = (f"You are this evaluator:\n{juez['perspectiva']}\n\nYou see {PIEZAS_TEXTO.get(pedido['pieza'])}:\n"
                  f"{texto}\n\nQuestion: {q['instructions']}\nOptions: {leyenda}\n"
                  f"Answer with the single letter only.")
        r = self._post("/api/generate", {"model": self.modelo, "prompt": prompt, "stream": False,
                                         "logprobs": True, "top_logprobs": 20,
                                         "options": {"temperature": 0, "num_predict": 1}})
        self.llamadas += 1
        primeros = (r.get("logprobs") or [{}])[0].get("top_logprobs") if r.get("logprobs") else None
        if primeros:
            pesos = [0.0] * len(codigos)
            for t in primeros:
                tok = str(t.get("token", "")).strip().upper()
                if tok in codigos:
                    pesos[codigos.index(tok)] += math.exp(float(t.get("logprob", -99)))
            return tipos.normalizar(q, pesos)
        r = self._post("/api/generate", {"model": self.modelo, "stream": False, "format": "json",
                                         "prompt": prompt.replace("Answer with the single letter only.",
                                                                  f'Reply JSON {{"p": [probabilities for {", ".join(codigos)}]}}.'),
                                         "options": {"temperature": 0}})
        self.llamadas += 1
        return tipos.normalizar(q, (extraer_json(r.get("response", "")) or {}).get("p"))

    def evaluar(self, pedido):
        self.comprobar()
        salida = {}
        for it in pedido["items"]:
            for j in pedido["jueces"]:
                for n, q in pedido["preguntas"].items():
                    salida.setdefault(it["id"], {}).setdefault(j["id"], {})[n] = self._una(pedido, j, it["texto"], n, q)
        return salida


# ---------------------------------------------------------------- Jev (TypeSafe, de pago)

RESEARCH = Path(os.environ.get("BEATGALER_RESEARCH_APP", r"E:\777\app\beatgaler-research\instagram-reel-transcriber"))


def cargar_jev():
    """Importa jev.py de Research por ruta. La clave la toma del entorno (TYPESAFE_API_KEY); si no está,
    carga el .env de Research dentro de este proceso sin mostrarlo ni copiarlo."""
    try:
        import requests  # noqa: F401  (jev.py lo necesita)
    except ImportError as exc:
        raise ErrorMotor(f"jev necesita `requests`: ejecuta con {RESEARCH / 'venv' / 'Scripts' / 'python.exe'}") from exc
    if not os.environ.get("TYPESAFE_API_KEY"):
        try:
            from dotenv import load_dotenv
            load_dotenv(RESEARCH / ".env")
        except ImportError:
            pass
    if not os.environ.get("TYPESAFE_API_KEY"):
        raise ErrorMotor("no hay clave de Jev (TYPESAFE_API_KEY) en el entorno ni en el .env de Research")
    if str(RESEARCH) not in sys.path:
        sys.path.insert(0, str(RESEARCH))   # jev.py importa taxonomy.py de su carpeta
    spec = importlib.util.spec_from_file_location("jev_research", RESEARCH / "jev.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class MotorJev(Motor):
    """Una llamada por (idea, juez): estado = pieza + perspectiva; preguntas = las mismas, en formato Jev."""
    nombre = "jev"

    def __init__(self, modelo=None):
        super().__init__(modelo or "jev-latest")
        self._jev = None

    def estimar(self, pedidos):
        return sum(len(p["items"]) * len(p["jueces"]) for p in pedidos)

    def evaluar(self, pedido):
        if self._jev is None:
            self._jev = cargar_jev()
        clave = os.environ["TYPESAFE_API_KEY"]
        preguntas = {n: {k: v for k, v in q.items() if k in ("type", "instructions", "criteria")}
                     for n, q in pedido["preguntas"].items()}
        salida = {}
        for it in pedido["items"]:
            for j in pedido["jueces"]:
                estado = {"evaluator": j["perspectiva"], "piece_type": PIEZAS_TEXTO.get(pedido["pieza"]),
                          "piece": it["texto"]}
                try:
                    r = self._jev.system_one(clave, estado, preguntas, model=self.modelo)
                except self._jev.JevError as exc:
                    raise ErrorMotor(str(exc)) from exc
                self.llamadas += 1
                self.tokens["entrada"] += int((r.get("usage") or {}).get("input_tokens") or 0)
                for n, q in pedido["preguntas"].items():
                    if n in r["answers"]:
                        salida.setdefault(it["id"], {}).setdefault(j["id"], {})[n] = tipos.normalizar(q, r["answers"][n])
        return salida


def crear_motor(nombre="claude", modelo=None, **opciones):
    if nombre == "claude":
        return MotorClaude(modelo or "haiku", **opciones)
    if nombre == "ollama":
        return MotorOllama(modelo or "qwen2.5:7b-instruct", **opciones)
    if nombre == "jev":
        return MotorJev(modelo)
    if nombre == "falso":
        return MotorFalso(**opciones)
    raise ErrorMotor(f"motor desconocido: {nombre} (claude | ollama | jev | falso)")
