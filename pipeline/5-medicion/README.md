# 5. Medición

**Responsabilidad:** anotar lo que cada plataforma muestra de cada pieza, sin interpretarlo.

| | |
| --- | --- |
| Entra | Números que el propietario lee en Instagram y TikTok |
| Sale | `resultados.csv`: una fila por pieza, plataforma y lectura |

## Contrato

- Lee ids de pieza (`P-…`) del bloque 4.
- Entrega `resultados.csv` (`pieza,plataforma,fecha_publicacion,fecha_lectura,horas_desde_publicacion,vistas,retencion_3s_pct,skip_rate_pct,tiempo_medio_s,completo_pct,likes,comentarios,comentarios_galer,guardados,envios,visitas_perfil,visitas_web,fuente_dato,origen`).

**Se puede cambiar sin tocar otros bloques:** de dónde salen los números (a mano, exportaciones, API) y cada cuánto se leen, siempre que las columnas se mantengan.

Reglas del registro manual:

- Una fila nueva por cada lectura; no se sobrescribe la anterior. Lecturas recomendadas: 48 horas y 7 días.
- `horas_desde_publicacion` y `fuente_dato` (por ejemplo «captura de Insights del propietario») son obligatorios.
- Lo que la plataforma no muestre se deja vacío. Nunca se estima.
- Instagram da `skip_rate_pct`; si no hay retención a 3 segundos, se anota solo ese.
- `origen` siempre es `real` en este archivo. Los datos inventados viven únicamente en [`../pruebas/circuito/`](../pruebas/circuito/).

- `visitas_web`: visitas atribuibles a BeatGaler desde la pieza, **solo si existe medición verificable** (por ejemplo enlace etiquetado y analítica). No inferirlas de visitas al perfil. Dejar vacío cuando no sea medible; no inventar atribución.
