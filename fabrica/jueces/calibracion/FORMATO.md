# Formato de pares de calibración

`calibrar.py` lee todos los `calibracion/*.json`. Cada archivo:

```json
{
  "origen": "research referencias.json exportado 2026-12-10",
  "prueba": false,
  "pares": [
    {
      "id": "P-0001",
      "creador": "ig:@usuario",
      "pieza": "hook_idea",
      "fecha": "2026-11-02",
      "exito":  {"ref": "ig:SHORTCODE1", "texto": "texto de la pieza", "metrica": {"vistas": 1200000}},
      "normal": {"ref": "ig:SHORTCODE2", "texto": "texto de la pieza", "metrica": {"vistas": 40000}}
    }
  ]
}
```

Reglas del par (las cumple quien exporta; el juez solo ve `texto`):

- **Mismo creador** en `exito` y `normal`, y **misma pieza**: `concepto`, `hook_idea` (lo que se dice o lee en los primeros 3 s), `hook_visual` (lo que se ve en los primeros 2 s) o `cuerpo`. Nunca mezclar piezas ni pegar el video entero.
- `exito` = claramente por encima de la mediana del creador; `normal` = cerca de su mediana (no su peor video). Criterio y umbral, en `origen` o en `metrica`.
- `texto` en el idioma original, sin la métrica ni pistas del resultado. Para `hook_visual`, una descripción de lo que se ve.
- `id` único en el archivo. Cada video, como mucho en un par por pieza (pares independientes).
- `"prueba": true` marca datos inventados: `calibrar.py` los ignora salvo con `--incluir-prueba`, y entonces no cambia `estado.json`.

Cuántos hacen falta: con 10 pares un juez solo puede habilitarse para ordenar si acierta ≥ 9/10; con 30–50 pares por pieza la decisión es estable. Para filtrar se exigen ≥ 20 pares y ≥ 80 % de acierto.

También se acepta el export antiguo de Research (pares de video entero con `url`, `hook`, `transcripcion`): se convierte en pares `hook_idea` (= `hook`) y `cuerpo` (= transcripción sin el hook). En todos los formatos, si un video ya salió en un par de esa pieza, los pares siguientes que lo repiten se descartan.
