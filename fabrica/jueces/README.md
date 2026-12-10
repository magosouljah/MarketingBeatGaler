# Jueces

Puntúan las ideas de un lote, pieza por pieza, y proponen un orden. **No esconden nada hasta demostrar con resultados reales que aciertan.**

```bash
python fabrica/jueces/jueces.py puntuar fabrica/datos/lotes/2026-12-10/ideas.json            # claude/haiku
python fabrica/jueces/jueces.py puntuar <ideas.json> --estimar                               # solo cuenta llamadas
python fabrica/jueces/jueces.py puntuar <ideas.json> --motor ollama --modelo qwen2.5:7b-instruct
python fabrica/jueces/calibrar.py [--solo audiencia|gusto] [--motor jev]                      # mide y habilita
python -m unittest discover -s fabrica/jueces/pruebas                                        # sin red
```

Desde código: `jueces.puntuar_lote(ideas, jueces=None, motor=None)` → `{"puntuaciones": {id: {juez: {"pieza/pregunta": {opción: p}}}}, "orden": [...], "ocultas": [...], "reserva": [...], "coste": {...}}`. La orden CLI lo guarda en `puntuaciones.json` junto al lote (no toca `ideas.json`) y añade una fila a `registro.csv` (llamadas y coste equivalente).

## Piezas

| archivo | qué es |
| --- | --- |
| `preguntas.json` | conjunto fijo de preguntas tipadas por grupo y pieza (`choice` con `positivas`, `score` de peor a mejor, `noul`; `signo: -1` = penalización). Cambiar una pregunta obliga a recalibrar. |
| `personajes.json` | jueces de AUDIENCIA (productores y un espectador fuera del nicho). Editable. |
| juez `gusto` | aprende de `datos/decisiones.jsonl`: últimas 12 descartadas (con frase) y 8 seguidas como ejemplos. La frase es opinión, no ley. Sin decisiones no se ejecuta. Evalúa la tarjeta entera (`idea`), porque eso es lo que el propietario juzgó. |
| `tipos.py` · `motores.py` | preguntas y probabilidades · motores `claude`, `ollama`, `jev`, `falso` |
| `calibracion/` | pares reales (`FORMATO.md`), `resultados.csv` |
| `estado.json` | qué juez/pieza puede `ordenar` o `filtrar` (lo escribe `calibrar.py`) |

Cada juez de audiencia evalúa `concepto`, `hook_idea`, `hook_visual` y `cuerpo` **por separado**: cada llamada ve una sola pieza.

## Probabilidades

- `claude` (por defecto, `haiku`): distribución explícita en JSON, 25 ideas por llamada y los 5 personajes juntos por pieza. El CLI no da logprobs; muestrear N veces costaría N× llamadas. La calibración absoluta es floja, pero solo usamos el orden y ese orden se mide. `muestras=k` promedia k llamadas si hace falta. **100 ideas ≈ 20 llamadas** (4 piezas × 4 bloques + 4 del gusto).
- `ollama`: logprobs del primer token (respuesta de una letra) a temperatura 0; si la versión no los da, distribución en JSON. Una llamada por idea × juez × pregunta (local, gratis). Si el servicio no corre: error «arráncalo con `ollama serve`».
- `jev`: importa `jev.py` de Research por ruta; la clave sale del entorno (`TYPESAFE_API_KEY`) o del `.env` de Research cargado en memoria, nunca se copia. Necesita `requests`: ejecutar con `beatgaler-research\instagram-reel-transcriber\venv\Scripts\python.exe`. Una llamada por idea × juez (de pago: estimar antes).

## Reglas de habilitación (por juez y pieza)

- **ordenar**: ≥ 10 pares y acierto > 50 % con p < 0,05 (binomial exacta). Sin ninguno habilitado, el orden es provisional (media de todos) y **nunca esconde**.
- **filtrar**: además ≥ 20 pares y acierto ≥ 80 % en casos nuevos. Esconde la mitad peor, pero enseña un 10 % de lo escondido elegido al azar (`reserva`) para seguir comprobando.
- Audiencia: pares éxito/normal del mismo creador y pieza, con ids neutros y orden barajado. Gusto: separación temporal (70 % más antiguo enseña, 30 % nuevo examina) y pares seguida/descartada 1 a 1 dentro de cada lote.
- Los datos `prueba: true` nunca cambian `estado.json`.
