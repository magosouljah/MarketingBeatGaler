"""Preguntas tipadas (mismo modelo que Jev) y sus probabilidades.

pregunta = {"type": "choice", "instructions": str, "criteria": {etiqueta: descripción}, "positivas": [etiqueta, ...]}
         | {"type": "score",  "instructions": str, "criteria": [nivel0, nivel1, ...]}
         | {"type": "noul",   "instructions": str}
Opcional en todas: "signo": -1 si la pregunta es una penalización (más probable = peor).

Toda respuesta se guarda como distribución {opción: probabilidad} que suma 1:
noul -> {"si", "no"}; score -> {"0", "1", ...}; choice -> {etiqueta: p}.
"""

import math

TIPOS = ("choice", "score", "noul")


class PreguntaInvalida(ValueError):
    pass


def opciones(pregunta):
    tipo = pregunta["type"]
    if tipo == "noul":
        return ["si", "no"]
    if tipo == "score":
        return [str(i) for i in range(len(pregunta["criteria"]))]
    if tipo == "choice":
        return list(pregunta["criteria"])
    raise PreguntaInvalida(f"tipo desconocido: {tipo}")


def validar_pregunta(nombre, pregunta):
    if not isinstance(pregunta, dict) or pregunta.get("type") not in TIPOS:
        raise PreguntaInvalida(f"{nombre}: type debe ser uno de {TIPOS}")
    if not str(pregunta.get("instructions") or "").strip():
        raise PreguntaInvalida(f"{nombre}: falta instructions")
    tipo, criterios = pregunta["type"], pregunta.get("criteria")
    if tipo == "score" and not (isinstance(criterios, list) and len(criterios) >= 2):
        raise PreguntaInvalida(f"{nombre}: score necesita una lista de al menos 2 niveles")
    if tipo == "choice":
        if not (isinstance(criterios, dict) and len(criterios) >= 2):
            raise PreguntaInvalida(f"{nombre}: choice necesita al menos 2 opciones")
        positivas = pregunta.get("positivas") or []
        if not positivas or any(p not in criterios for p in positivas):
            raise PreguntaInvalida(f"{nombre}: positivas debe nombrar opciones existentes")
    if pregunta.get("signo", 1) not in (1, -1):
        raise PreguntaInvalida(f"{nombre}: signo debe ser 1 o -1")
    return pregunta


def _num(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return 0.0
    return x if math.isfinite(x) and x > 0 else 0.0


def _desde_score(valor, n):
    """Un score suelto (p. ej. 2.6 sobre 0..4) se reparte entre los dos niveles vecinos."""
    valor = max(0.0, min(float(n - 1), float(valor)))
    bajo = int(math.floor(valor))
    alto = min(bajo + 1, n - 1)
    pesos = [0.0] * n
    pesos[alto] += valor - bajo
    pesos[bajo] += 1.0 - (valor - bajo)
    return pesos


def normalizar(pregunta, crudo):
    """Convierte cualquier respuesta razonable (número, lista alineada, dict, respuesta de Jev)
    en {opción: p} con p >= 0 y suma 1. Lo ilegible o todo a cero queda uniforme."""
    claves = opciones(pregunta)
    n = len(claves)
    pesos = [0.0] * n
    if isinstance(crudo, dict) and "probabilities" in crudo and isinstance(crudo["probabilities"], dict):
        crudo = crudo["probabilities"]
    elif isinstance(crudo, dict) and "noul" in crudo:
        crudo = crudo["noul"]
    elif isinstance(crudo, dict) and "score" in crudo and pregunta["type"] == "score":
        crudo = {"__score__": crudo["score"]}

    if pregunta["type"] == "noul" and not isinstance(crudo, (dict, list)):
        p = min(1.0, _num(crudo))
        pesos = [p, 1.0 - p]
    elif isinstance(crudo, list):
        for i, v in enumerate(crudo[:n]):
            pesos[i] = _num(v)
    elif isinstance(crudo, dict):
        if "__score__" in crudo:
            pesos = _desde_score(_num(crudo["__score__"]), n)
        else:
            alias = {"yes": "si", "sí": "si", "true": "si", "y": "si", "false": "no", "n": "no"}
            textos = pregunta.get("criteria") if pregunta["type"] == "score" else None
            for k, v in crudo.items():
                k = str(k).strip()
                k = alias.get(k.lower(), k) if pregunta["type"] == "noul" else k
                if k in claves:
                    pesos[claves.index(k)] += _num(v)
                elif textos and k in textos:
                    pesos[textos.index(k)] += _num(v)
    total = sum(pesos)
    if total <= 0:
        pesos, total = [1.0] * n, float(n)
    return {c: round(p / total, 4) for c, p in zip(claves, pesos)}


def valor(pregunta, probs):
    """Un número 0..1 (más = mejor) a partir de la distribución."""
    tipo = pregunta["type"]
    if tipo == "noul":
        v = probs.get("si", 0.0)
    elif tipo == "score":
        n = len(pregunta["criteria"])
        v = sum(int(k) * p for k, p in probs.items()) / (n - 1)
    else:
        v = sum(probs.get(k, 0.0) for k in pregunta["positivas"])
    return 1.0 - v if pregunta.get("signo", 1) == -1 else v


def valor_medio(preguntas, respuestas):
    """Media de los valores de las preguntas respondidas; None si no hay ninguna."""
    vals = [valor(preguntas[n], r) for n, r in respuestas.items() if n in preguntas]
    return sum(vals) / len(vals) if vals else None
