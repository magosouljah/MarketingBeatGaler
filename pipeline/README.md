# Pipeline — seis bloques

```
1 Investigación → 2 Razonamiento → 3 Ideas, hooks y guiones → 4 Producción → 5 Medición → 6 Aprendizaje
        ↑_________________________ preguntas nuevas _________________________________|
```

Todo son archivos de texto y CSV unidos por identificadores. La cadena de una pieza es `P → G → H → N → M → EV`: cualquier número se puede seguir hasta la evidencia que motivó el video.

## Cómo se mantienen independientes

- Cada bloque tiene **su carpeta**, con su conocimiento, sus herramientas y su README.
- Su README tiene una sección **Contrato**: qué lee de otros bloques y qué entrega. Eso es lo único fijo.
- Todo lo demás (método, guías, skills, plantillas) se puede reescribir sin tocar los otros bloques.
- Si hay que cambiar un contrato, se cambia en el mismo commit en los dos bloques y en `pipeline.py`, que es quien comprueba que todo enlaza.

| Bloque | Entrega | Identificador |
| --- | --- | --- |
| [1. Investigación](1-investigacion/README.md) | `evidencia.csv`, `preguntas.csv` | `EV-0001`, `Q-001` |
| [2. Razonamiento](2-razonamiento/README.md) | `mecanismos.csv`, `nodos.csv` | `M-001`, `N-001-01` |
| [3. Ideas, hooks y guiones](3-hipotesis-guiones/README.md) | `hipotesis.csv`, `guiones.csv`, `experimentos.csv` | `H-001`, `G-001`, `X-001` |
| [4. Producción](4-produccion/README.md) | `piezas.csv` | `P-0001` |
| [5. Medición](5-medicion/README.md) | `resultados.csv` | usa `P-…` |
| [6. Aprendizaje](6-aprendizaje/README.md) | `informes.csv` | `A-001` |

Hay dos aprendizajes que no se mezclan. El de **audiencia** vive en el bloque 6 y solo cambia con datos de publicación. El de **ejecución** (calidad del video) vive en [`learning/`](../learning/README.md) y depende de la valoración del propietario.

## Órdenes

```bash
python pipeline/pipeline.py comprobar             # todos los identificadores enlazan
python pipeline/pipeline.py estado                # qué hay en cada bloque
python pipeline/pipeline.py arbol M-001           # árbol de un mecanismo
python pipeline/pipeline.py aprender <X-activo>   # borrador numérico de un informe
python -m unittest discover -s pipeline/pruebas
```

Las pruebas usan los datos inventados de [`pruebas/circuito/`](pruebas/circuito/), marcados `PRUEBA` y aislados de los reales.
