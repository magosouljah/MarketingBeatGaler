"""Calibra los jueces con resultados reales y decide si pueden ordenar o filtrar.

    python fabrica/jueces/calibrar.py [--motor claude] [--modelo haiku] [--solo audiencia|gusto]
                                      [--incluir-prueba] [--estimar] [--fraccion 0.7]

Audiencia: pares comparables de `calibracion/*.json` (éxito vs normal, mismo creador, misma pieza;
formato en calibracion/FORMATO.md). Un acierto = el juez puntúa más alto el éxito.
Gusto: decisiones.jsonl con separación temporal (ejemplos de lo viejo, examen con lo nuevo); se emparejan
1 a 1, dentro de cada lote, ideas seguidas con descartadas.

Reglas (por juez y pieza):
  ordenar  si n >= 10 y el acierto supera el 50 % con p < 0,05 (binomial exacta, una cola).
  filtrar  si además n >= 20 y acierto >= 80 % en casos nuevos. Mientras filtre, jueces.py reserva un 10 %
           al azar de lo escondido para seguir comprobando.
Resultados: calibracion/resultados.csv (se añaden filas). Estado: estado.json (no se toca con datos PRUEBA).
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

import jueces as J  # noqa: E402
import motores  # noqa: E402

CALIBRACION = RAIZ / "calibracion"
MIN_ORDENAR, MIN_FILTRAR, ALFA, UMBRAL_FILTRO = 10, 20, 0.05, 0.80
COLUMNAS = ["fecha", "juez", "grupo", "motor", "modelo", "fuente", "n_pares", "aciertos", "empates", "acierto",
            "ic_bajo", "ic_alto", "p_valor", "ordenar", "filtrar"]


# ---------------------------------------------------------------- estadística

def wilson(exitos, n, z=1.96):
    if n == 0:
        return 0.0, 1.0
    p = exitos / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    margen = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centro - margen), min(1.0, centro + margen)


def binomial_una_cola(k, n):
    """P(X >= k) con X ~ Bin(n, 0,5)."""
    if n == 0:
        return 1.0
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n


def resumir(resultados):
    """resultados: lista de 1 (acierto), 0 (fallo) o 0.5 (empate)."""
    n = len(resultados)
    gana = sum(1 for r in resultados if r == 1)
    empates = sum(1 for r in resultados if r == 0.5)
    acierto = (gana + 0.5 * empates) / n if n else 0.0
    bajo, alto = wilson(gana + 0.5 * empates, n)
    p = binomial_una_cola(gana, n - empates)
    return {"n_pares": n, "aciertos": gana, "empates": empates, "acierto": round(acierto, 4),
            "ic_bajo": round(bajo, 4), "ic_alto": round(alto, 4), "p_valor": round(p, 5)}


def decidir(r):
    ordenar = r["n_pares"] >= MIN_ORDENAR and r["acierto"] > 0.5 and r["p_valor"] < ALFA
    filtrar = ordenar and r["n_pares"] >= MIN_FILTRAR and r["acierto"] >= UMBRAL_FILTRO
    return {"ordenar": ordenar, "filtrar": filtrar}


def comparar(v_exito, v_normal):
    if v_exito is None or v_normal is None:
        return None
    if abs(v_exito - v_normal) < 1e-9:
        return 0.5
    return 1 if v_exito > v_normal else 0


# ---------------------------------------------------------------- audiencia: pares de referencias

def _sin_hook(transcripcion, hook):
    t = (transcripcion or "").strip()
    return t[len(hook):].strip() if hook and t.startswith(hook) else t


def desde_research(p, n, nombre):
    """Adapta un par de video entero (export de Research: exito/normal con url, hook, transcripcion)
    a pares por pieza: hook_idea = `hook`; cuerpo = transcripción sin el hook. El caption no es una pieza."""
    e, m = p.get("exito", {}), p.get("normal", {})
    salida = []
    if e.get("hook") and m.get("hook"):
        salida.append({"pieza": "hook_idea", "exito": {"ref": e.get("url"), "texto": e["hook"]},
                       "normal": {"ref": m.get("url"), "texto": m["hook"]}})
    ce, cm = _sin_hook(e.get("transcripcion"), e.get("hook")), _sin_hook(m.get("transcripcion"), m.get("hook"))
    if ce and cm:
        salida.append({"pieza": "cuerpo", "exito": {"ref": e.get("url"), "texto": ce},
                       "normal": {"ref": m.get("url"), "texto": cm}})
    return [dict(s, id=f"{nombre}-{n:03d}-{s['pieza']}", creador=p.get("creador")) for s in salida]


def cargar_pares(carpeta=CALIBRACION, incluir_prueba=False):
    """Pares válidos e independientes: cada video (ref) aparece como mucho en un par por pieza;
    si un archivo repite un video, se queda el primer par y se descartan los demás."""
    pares, usados = [], set()
    for ruta in sorted(Path(carpeta).glob("*.json")):
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        if datos.get("prueba") and not incluir_prueba:
            continue
        for n, p in enumerate(datos.get("pares", []), 1):
            lista = [p] if "pieza" in p else desde_research(p, n, ruta.stem)
            for q in lista:
                if q.get("pieza") not in J.PIEZAS:
                    raise ValueError(f"{ruta.name} {q.get('id')}: pieza inválida {q.get('pieza')}")
                if not (q.get("exito", {}).get("texto") and q.get("normal", {}).get("texto")):
                    raise ValueError(f"{ruta.name} {q.get('id')}: falta texto en exito o normal")
                refs = [(q["pieza"], q[l].get("ref")) for l in ("exito", "normal") if q[l].get("ref") not in (None, "prueba")]
                if any(r in usados for r in refs):
                    continue
                usados.update(refs)
                pares.append(dict(q, _fuente=ruta.name, _prueba=bool(datos.get("prueba"))))
    return pares


def preparar_pares(pares, semilla=7):
    rnd = random.Random(semilla)
    items, mapa = {}, {}
    for p in pares:
        lados = [("exito", p["exito"]["texto"]), ("normal", p["normal"]["texto"])]
        rnd.shuffle(lados)
        for lado, texto in lados:
            nid = f"c{len(mapa) + 1:04d}"
            mapa[(p["id"], lado)] = nid
            items.setdefault(p["pieza"], []).append({"id": nid, "texto": texto})
    return items, mapa


def evaluar_pares(pares, jueces, motor, config, semilla=7):
    """{"juez/pieza": [1|0|0.5, ...]}. Los textos llevan ids neutros y orden barajado para que el modelo
    no sepa cuál es el éxito."""
    items, mapa = preparar_pares(pares, semilla)
    _, valores = J.ejecutar(J.planificar(items, jueces, config), motor)
    salida = {}
    for p in pares:
        for j in jueces:
            clave = f"{j['id']}/{p['pieza']}"
            r = comparar(valores.get(mapa[(p["id"], "exito")], {}).get(clave),
                         valores.get(mapa[(p["id"], "normal")], {}).get(clave))
            if r is not None:
                salida.setdefault(clave, []).append(r)
    return salida


# ---------------------------------------------------------------- gusto: separación temporal

def separar_temporal(etiquetas, fraccion=0.7):
    """(viejas, nuevas) con toda fecha vieja < toda fecha nueva; el corte no parte una misma fecha."""
    orden = sorted(etiquetas, key=lambda e: e["fecha"])
    if len(orden) < 2:
        return orden, []
    corte = max(1, min(len(orden) - 1, int(len(orden) * fraccion)))
    while 0 < corte < len(orden) and orden[corte]["fecha"] == orden[corte - 1]["fecha"]:
        corte += 1
    return orden[:corte], orden[corte:]


def emparejar(nuevas, semilla=7):
    """Pares (seguida, descartada) 1 a 1 dentro de cada lote: pares independientes para la binomial."""
    rnd, pares = random.Random(semilla), []
    for lote in sorted({e["lote"] for e in nuevas}):
        seg = [e["id"] for e in nuevas if e["lote"] == lote and e["sigue"]]
        des = [e["id"] for e in nuevas if e["lote"] == lote and not e["sigue"]]
        rnd.shuffle(seg)
        rnd.shuffle(des)
        pares += list(zip(seg, des))
    return pares


def evaluar_gusto(etiquetas, ideas, motor, config, fraccion=0.7, semilla=7):
    viejas, nuevas = separar_temporal(etiquetas, fraccion)
    pares = emparejar(nuevas, semilla)
    if not viejas or not pares:
        return {}, {"viejas": len(viejas), "nuevas": len(nuevas), "pares": 0}
    corte = nuevas[0]["fecha"]
    jueces = J.definir_jueces(dict(config, personajes=[]), ideas, viejas, hasta=corte)
    ids = sorted({i for par in pares for i in par})
    items = {"idea": [{"id": i, "texto": J.texto_pieza(ideas[i], "idea")} for i in ids]}
    _, valores = J.ejecutar(J.planificar(items, jueces, config), motor)
    res = [r for r in (comparar(valores.get(s, {}).get("gusto/idea"), valores.get(d, {}).get("gusto/idea"))
                       for s, d in pares) if r is not None]
    return {"gusto/idea": res}, {"viejas": len(viejas), "nuevas": len(nuevas), "pares": len(pares), "corte": corte}


# ---------------------------------------------------------------- guardar

def guardar(resultados, grupo, motor, fuente, prueba, csv_ruta=CALIBRACION / "resultados.csv",
            estado_ruta=RAIZ / "estado.json"):
    filas, ahora = [], dt.datetime.now().isoformat(timespec="seconds")
    for clave, res in sorted(resultados.items()):
        r = resumir(res)
        d = decidir(r)
        filas.append(dict(r, **d, fecha=ahora, juez=clave, grupo=grupo, motor=motor.nombre, modelo=motor.modelo,
                          fuente=("PRUEBA " if prueba else "") + fuente))
    nuevo = not Path(csv_ruta).exists()
    with open(csv_ruta, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLUMNAS)
        if nuevo:
            w.writeheader()
        w.writerows(filas)
    if not prueba and filas:
        estado = json.loads(Path(estado_ruta).read_text(encoding="utf-8"))
        for fila in filas:
            estado.setdefault("jueces", {})[fila["juez"]] = {k: fila[k] for k in (
                "ordenar", "filtrar", "n_pares", "acierto", "ic_bajo", "ic_alto", "p_valor", "motor", "modelo",
                "fecha", "fuente")}
        Path(estado_ruta).write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")
    return filas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--motor", default="claude")
    ap.add_argument("--modelo")
    ap.add_argument("--solo", choices=["audiencia", "gusto"])
    ap.add_argument("--incluir-prueba", action="store_true", help="usa también archivos marcados prueba (no toca estado)")
    ap.add_argument("--estimar", action="store_true")
    ap.add_argument("--fraccion", type=float, default=0.7)
    a = ap.parse_args(argv)
    config, motor = J.cargar_config(), motores.crear_motor(a.motor, a.modelo)

    if a.solo != "gusto":
        pares = cargar_pares(incluir_prueba=a.incluir_prueba)
        audiencia = [j for j in J.definir_jueces(config) if j["grupo"] == "audiencia"]
        if not pares:
            print("audiencia: no hay pares en calibracion/*.json (ver FORMATO.md)")
        elif a.estimar:
            pedidos = J.planificar(preparar_pares(pares)[0], audiencia, config)
            print(f"audiencia: {len(pares)} pares -> {motor.estimar(pedidos)} llamadas ({motor.nombre})")
        else:
            prueba = any(p["_prueba"] for p in pares)
            filas = guardar(evaluar_pares(pares, audiencia, motor, config), "audiencia", motor,
                            "+".join(sorted({p["_fuente"] for p in pares})), prueba)
            for f in filas:
                print(f"{f['juez']}: {f['acierto']:.0%} en {f['n_pares']} pares (IC {f['ic_bajo']:.0%}-{f['ic_alto']:.0%}, "
                      f"p={f['p_valor']}) ordenar={f['ordenar']} filtrar={f['filtrar']}")
    if a.solo != "audiencia":
        ideas = J.leer_ideas()
        etiquetas = J.etiquetas_idea(J.leer_decisiones(), ideas)
        if a.estimar:
            print(f"gusto: {len(etiquetas)} decisiones")
        else:
            res, info = evaluar_gusto(etiquetas, ideas, motor, config, a.fraccion)
            if not res:
                print(f"gusto: sin datos suficientes ({info})")
            else:
                for f in guardar(res, "gusto", motor, f"decisiones corte {info['corte']}", False):
                    print(f"{f['juez']}: {f['acierto']:.0%} en {f['n_pares']} pares (p={f['p_valor']}) "
                          f"ordenar={f['ordenar']} filtrar={f['filtrar']}")
    print(f"coste: {motor.resumen()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
