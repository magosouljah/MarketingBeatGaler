# Conocimiento de la fábrica

Lo que `fabrica.py` mete en los prompts de ideas, bocetos y finales (cada archivo se recorta a 20.000 caracteres; `recetas/` cuenta como un solo bloque). Contrato de columnas: [../README.md](../README.md). Creado el 2026-12-09 desde el repo; nada inventado: lo que no tiene fuente va marcado como hipótesis.

| Archivo | Qué es | Cómo se actualiza |
| --- | --- | --- |
| `comprador.md` | Quién es el comprador, situaciones, dolores, deseos, palabras y objeciones, cada uno con su fuente | Al aparecer evidencia nueva (comentarios cualificados, entrevistas, datos de audiencia): añadir con fuente o quitar la marca de hipótesis. Máximo una página |
| `estrategias-retencion.csv` | Estrategias para que el video se vea completo. `probada` = usada en un final nuestro aprobado o cerrado por el propietario, o con medición de audiencia (se dice cuál en `fuente`); `sin_probar` = vista en referencias o conocida del género | Al medir un video publicado: sumar 1 a `exitos` (≥3× la base comparable, ver `campana/ESTADO.md`) o a `normales` en cada estrategia que usó, y pasar a `probada`. Ids nuevos al final; no reutilizar ni duplicar |
| `research-reels.json` | Fuente de las ideas: los reels de la biblioteca de Research con sus números | Lo regenera `fabrica/research.py` (con el Python de Research); `fabrica.py ideas` lo refresca solo si tiene más de un día |
| `referencias.csv` | Referencias **visuales** (solo cómo se ve, no qué dice) con la opinión del propietario (`gusta`) y la ruta de su análisis; no se usan para generar ideas | Al analizar un reel: fila nueva con `REF-NNN` siguiente; `gusta` solo con palabras del propietario; vacío si no opinó |
| `recetas/` | Una receta por formato producido, más la base común en `recetas/README.md` | Al cerrar un final: pasar a su receta los arreglos que pidió el propietario (los de `learning/cases/` y los LEARNINGS del video). Formato nuevo = receta nueva y fila en el índice |
| `creadores.csv` | Creadores a vigilar | Lo mantiene otro proceso; no editar desde aquí |

Fuentes principales: `pipeline/1-investigacion/`, `pipeline/3-hipotesis-guiones/`, `pipeline/4-produccion/`, `content/videos/*/`, `learning/`, `campana/ESTADO.md` y los análisis de `E:\777\marketing-videos\referencias-visuales\`.
