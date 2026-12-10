"""Jueces de la fábrica: puntúan ideas pieza por pieza y proponen un orden.

    python fabrica/jueces/jueces.py puntuar <ideas.json> [--motor claude|ollama|jev|falso] [--modelo haiku]
                                    [--jueces typebeat_20,gusto] [--estimar]
    python fabrica/jueces/jueces.py estado

Escribe `puntuaciones.json` junto al lote; nunca toca `ideas.json`. Sin jueces habilitados en
`estado.json`, la puntuación solo ordena la vista y no esconde nada.
"""

import argparse
import csv
import datetime as dt
import json
import math
import random
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

import motores  # noqa: E402
import tipos  # noqa: E402

FABRICA = RAIZ.parent
DATOS = FABRICA / "datos"
PIEZAS = ("concepto", "hook_idea", "hook_visual", "cuerpo")
RESERVA = 0.10            # fracción de lo escondido que se enseña igualmente para seguir comprobando
EJEMPLOS_DESCARTE, EJEMPLOS_SEGUIR = 12, 8


# ---------------------------------------------------------------- configuración y datos

def _leer(ruta, defecto=None):
    ruta = Path(ruta)
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else defecto


def cargar_config(raiz=RAIZ):
    preguntas = _leer(raiz / "preguntas.json")
    for grupo in ("audiencia", "gusto"):
        for pieza, qs in preguntas[grupo].items():
            for n, q in qs.items():
                tipos.validar_pregunta(f"{grupo}/{pieza}/{n}", q)
    return {"preguntas": preguntas, "personajes": _leer(raiz / "personajes.json")["personajes"],
            "estado": _leer(raiz / "estado.json", {"jueces": {}})}


def leer_decisiones(ruta=DATOS / "decisiones.jsonl"):
    """Última decisión por (id, etapa), como dice el contrato."""
    ultimas = {}
    ruta = Path(ruta)
    if not ruta.exists():
        return []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.strip():
            d = json.loads(linea)
            ultimas[(d["id"], d["etapa"])] = d
    return sorted(ultimas.values(), key=lambda d: d["fecha"])


def leer_ideas(carpeta=DATOS / "lotes"):
    """{id: idea} de todos los lotes, con `_lote` = fecha del lote."""
    ideas = {}
    for ruta in sorted(Path(carpeta).glob("*/ideas.json")):
        lote = _leer(ruta)
        for idea in lote.get("ideas", []):
            ideas[idea["id"]] = dict(idea, _lote=lote.get("fecha") or ruta.parent.name)
    return ideas


def etiquetas_idea(decisiones, ideas, hoy=None):
    """[{id, fecha, lote, sigue: bool, frase}] de la etapa idea. Lo no marcado de un lote ya cerrado
    (anterior a hoy y con alguna decisión) cuenta como `seguir`, como dice el contrato."""
    hoy = hoy or dt.date.today().isoformat()
    marcadas = {d["id"]: d for d in decisiones if d["etapa"] == "idea"}
    lotes_con_decision = {ideas[i]["_lote"] for i in marcadas if i in ideas}
    salida = []
    for i, idea in ideas.items():
        d = marcadas.get(i)
        if d:
            salida.append({"id": i, "fecha": d["fecha"], "lote": idea["_lote"],
                           "sigue": d["veredicto"] != "descartar", "frase": d.get("frase") or ""})
        elif idea["_lote"] in lotes_con_decision and idea["_lote"] < hoy:
            salida.append({"id": i, "fecha": idea["_lote"] + "T23:59:59", "lote": idea["_lote"],
                           "sigue": True, "frase": ""})
    return sorted(salida, key=lambda e: (e["fecha"], e["id"]))


# ---------------------------------------------------------------- jueces

def texto_pieza(idea, pieza):
    if pieza == "idea":
        partes = [("Concept", "concepto"), ("Hook line", "hook_idea"), ("Visual hook", "hook_visual"),
                  ("Body", "cuerpo"), ("BeatGaler", "beatgaler"), ("CTA", "cta")]
        return "\n".join(f"{t}: {idea.get(k, '')}" for t, k in partes if idea.get(k))
    return str(idea.get(pieza) or "")


def perspectiva_gusto(ejemplos, ideas):
    lineas = ["You predict the taste of the BeatGaler owner, who reviews 100 video ideas a day and keeps "
              "the ones worth sketching. His recent decisions are below; his phrases are his opinion, "
              "not strict rules: learn the pattern, do not copy them literally."]
    for e in ejemplos:
        idea = ideas.get(e["id"], {})
        resumen = f"{idea.get('concepto', '')} | hook: {idea.get('hook_idea', '')}"
        if e["sigue"]:
            lineas.append(f"- FOLLOWED: {resumen}")
        else:
            lineas.append(f"- DISCARDED: {resumen} -- his phrase: {e['frase'] or '(none)'}")
    return "\n".join(lineas)


def elegir_ejemplos(etiquetas, hasta=None):
    """Few-shot: los más recientes ANTES de `hasta` (separación temporal)."""
    previas = [e for e in etiquetas if hasta is None or e["fecha"] < hasta]
    desc = [e for e in previas if not e["sigue"]][-EJEMPLOS_DESCARTE:]
    seg = [e for e in previas if e["sigue"]][-EJEMPLOS_SEGUIR:]
    return sorted(desc + seg, key=lambda e: e["fecha"])


def definir_jueces(config, ideas_historicas=None, etiquetas=None, hasta=None, solo=None):
    jueces = []
    for p in config["personajes"]:
        if p.get("activo", True):
            jueces.append({"id": p["id"], "grupo": "audiencia", "perspectiva": p["descripcion"],
                           "piezas": [x for x in p.get("piezas", PIEZAS) if x in PIEZAS]})
    ejemplos = elegir_ejemplos(etiquetas or [], hasta)
    if ejemplos:   # sin decisiones previas el juez de gusto no sabe nada: no se gasta en él
        jueces.append({"id": "gusto", "grupo": "gusto", "perspectiva": perspectiva_gusto(ejemplos, ideas_historicas or {}),
                       "piezas": ["idea"], "ejemplos": [e["id"] for e in ejemplos]})
    return [j for j in jueces if not solo or j["id"] in solo]


def planificar(items_por_pieza, jueces, config):
    """Un pedido por (grupo, pieza): los personajes que evalúan la misma pieza van juntos; cada pieza
    va por separado (nunca se mezcla hook con concepto)."""
    pedidos = []
    for grupo in ("audiencia", "gusto"):
        for pieza, preguntas in config["preguntas"][grupo].items():
            js = [j for j in jueces if j["grupo"] == grupo and pieza in j["piezas"]]
            items = [it for it in items_por_pieza.get(pieza, []) if it["texto"].strip()]
            if js and items:
                pedidos.append({"grupo": grupo, "pieza": pieza, "preguntas": preguntas, "items": items,
                                "jueces": [{"id": j["id"], "perspectiva": j["perspectiva"]} for j in js]})
    return pedidos


def ejecutar(pedidos, motor):
    """{item_id: {juez: {pieza: {pregunta: dist}}}} y {item_id: {"juez/pieza": valor}}."""
    probs, valores = {}, {}
    for ped in pedidos:
        resp = motor.evaluar(ped)
        for item_id, por_juez in resp.items():
            for juez, por_preg in por_juez.items():
                probs.setdefault(item_id, {}).setdefault(juez, {})[ped["pieza"]] = por_preg
                v = tipos.valor_medio(ped["preguntas"], por_preg)
                if v is not None:
                    valores.setdefault(item_id, {})[f"{juez}/{ped['pieza']}"] = round(v, 4)
    return probs, valores


# ---------------------------------------------------------------- orden y filtro

def ordenar(ids, valores, claves):
    """Media de los valores de las claves juez/pieza dadas; sin valor, al final. Empates por id."""
    def media(i):
        vs = [valores.get(i, {}).get(c) for c in claves]
        vs = [v for v in vs if v is not None]
        return sum(vs) / len(vs) if vs else None
    medias = {i: media(i) for i in ids}
    return sorted(ids, key=lambda i: (medias[i] is None, -(medias[i] or 0), i)), medias


def aplicar_filtro(orden, semilla):
    """Esconde la mitad peor, pero reserva al azar un 10 % de lo escondido (mínimo 1) para seguir
    comprobando al juez. Devuelve (ocultas, reserva)."""
    mitad = orden[math.ceil(len(orden) / 2):]
    if not mitad:
        return [], []
    k = max(1, math.ceil(len(mitad) * RESERVA))
    reserva = sorted(random.Random(semilla).sample(mitad, k))
    return [i for i in mitad if i not in reserva], reserva


def claves_habilitadas(estado, accion):
    return sorted(c for c, e in (estado.get("jueces") or {}).items() if e.get(accion))


def puntuar_lote(ideas, jueces=None, motor=None, config=None, etiquetas=None, ideas_historicas=None, semilla="lote"):
    """ideas: lista de IDEA. jueces: ids a usar (None = todos los activos).
    Devuelve {"puntuaciones": {id: {juez: {"pieza/pregunta": probabilidades}}}, "orden": [...], ...}."""
    config = config or cargar_config()
    motor = motor or motores.crear_motor("claude")
    if etiquetas is None:
        ideas_historicas = leer_ideas()
        etiquetas = etiquetas_idea(leer_decisiones(), ideas_historicas)
    lista = definir_jueces(config, ideas_historicas, etiquetas, solo=jueces)
    items = {p: [{"id": i["id"], "texto": texto_pieza(i, p)} for i in ideas] for p in (*PIEZAS, "idea")}
    pedidos = planificar(items, lista, config)
    estimadas = motor.estimar(pedidos)
    probs, valores = ejecutar(pedidos, motor)

    puntuaciones = {i: {j: {f"{p}/{n}": d for p, qs in pj.items() for n, d in qs.items()}
                        for j, pj in probs.get(i, {}).items()} for i in (x["id"] for x in ideas)}
    todas = sorted({c for v in valores.values() for c in v})
    para_ordenar = [c for c in claves_habilitadas(config["estado"], "ordenar") if c in todas]
    para_filtrar = [c for c in claves_habilitadas(config["estado"], "filtrar") if c in todas]
    ids = [x["id"] for x in ideas]
    orden, medias = ordenar(ids, valores, para_ordenar or todas)
    ocultas, reserva = [], []
    if para_filtrar:
        orden_f, _ = ordenar(ids, valores, para_filtrar)
        ocultas, reserva = aplicar_filtro(orden_f, semilla)
    return {"puntuaciones": puntuaciones, "valores": valores, "media": medias, "orden": orden,
            "orden_provisional": not para_ordenar, "ordenan": para_ordenar or todas,
            "filtran": para_filtrar, "ocultas": ocultas, "reserva": reserva,
            "jueces": [j["id"] for j in lista],
            "gusto_ejemplos": next((j["ejemplos"] for j in lista if j["id"] == "gusto"), []),
            "coste": dict(motor.resumen(), llamadas_estimadas=estimadas, pedidos=len(pedidos))}


def registrar_coste(lote, ideas, resultado, ruta=RAIZ / "registro.csv"):
    nuevo = not ruta.exists()
    c = resultado["coste"]
    with ruta.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(["fecha", "lote", "motor", "modelo", "ideas", "jueces", "llamadas_estimadas", "llamadas",
                        "coste_usd_equivalente", "tokens_entrada", "tokens_salida"])
        w.writerow([dt.datetime.now().isoformat(timespec="seconds"), lote, c["motor"], c["modelo"], ideas,
                    "+".join(resultado["jueces"]), c["llamadas_estimadas"], c["llamadas"], c["coste_usd"],
                    c["tokens"]["entrada"], c["tokens"]["salida"]])


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    pu = sub.add_parser("puntuar")
    pu.add_argument("ideas")
    pu.add_argument("--motor", default="claude")
    pu.add_argument("--modelo")
    pu.add_argument("--jueces", help="ids separados por comas")
    pu.add_argument("--estimar", action="store_true", help="solo cuenta llamadas, no llama")
    sub.add_parser("estado")
    a = ap.parse_args(argv)

    if a.orden == "estado":
        print(json.dumps(cargar_config()["estado"], ensure_ascii=False, indent=2))
        return 0

    ruta = Path(a.ideas)
    lote = _leer(ruta)
    ideas = lote["ideas"]
    motor = motores.crear_motor(a.motor, a.modelo)
    solo = a.jueces.split(",") if a.jueces else None
    if a.estimar:
        config = cargar_config()
        historicas = leer_ideas()
        lista = definir_jueces(config, historicas, etiquetas_idea(leer_decisiones(), historicas), solo=solo)
        items = {p: [{"id": i["id"], "texto": texto_pieza(i, p)} for i in ideas] for p in (*PIEZAS, "idea")}
        print(f"{len(ideas)} ideas, jueces {[j['id'] for j in lista]}: "
              f"{motor.estimar(planificar(items, lista, config))} llamadas ({a.motor})")
        return 0
    resultado = puntuar_lote(ideas, solo, motor, semilla=lote.get("fecha") or ruta.parent.name)
    salida = ruta.with_name("puntuaciones.json")
    salida.write_text(json.dumps(dict(resultado, lote=lote.get("fecha"),
                                      creado=dt.datetime.now().isoformat(timespec="seconds")),
                                 ensure_ascii=False, indent=1), encoding="utf-8")
    registrar_coste(lote.get("fecha") or ruta.parent.name, len(ideas), resultado)
    c = resultado["coste"]
    print(f"{salida}: {len(ideas)} ideas, {c['llamadas']} llamadas ({c['motor']}/{c['modelo']}), "
          f"orden {'provisional' if resultado['orden_provisional'] else 'calibrado'}, "
          f"ocultas {len(resultado['ocultas'])}, reserva {len(resultado['reserva'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
