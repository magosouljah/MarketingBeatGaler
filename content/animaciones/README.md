# Animaciones — todo lo que sale de un final se guarda aquí

Cada animación buena que se hace para un video se guarda como **pieza reutilizable**, para poder usarla (y variarla) en otros videos. Índice: [CATALOGO.md](CATALOGO.md). La página de la fábrica las enseña en la pestaña **Biblioteca**.

## Forma de una animación

Una carpeta por animación: `content/animaciones/<nombre>/`

| Archivo | Qué es |
|---|---|
| `<nombre>.js` | `PIEZAS.registrar("<nombre>", {css, crear(el, datos, ctx)})` que devuelve `{frame(t)}`: el mismo contrato que las piezas del boceto ([piezas/README.md](../../pipeline/4-produccion/piezas/README.md#añadir-una-pieza)). 1080×1920, `t` = segundos dentro de la escena, todo calculado desde `t` (sin estado), textos e imágenes por `datos`. |
| `README.md` | Qué muestra, sus `datos` (con un ejemplo), de qué video y escena salió y qué variar al reutilizarla |
| `muestra.jpg` | Un fotograma representativo (lo enseña la Biblioteca) |

Usa los recursos de [`content/assets/`](../assets/README.md) (iconos `flp.png`/`als.png`, portadas, sfx, fuentes) por ruta relativa al proyecto que la carga; nada redibujado.

## Reglas

- **Antes de hacer una escena, buscar aquí.** Si una sirve, se usa y se varía (colores, textos, cámara, ritmo); si se mejora, se mejora aquí sin romper sus `datos` anteriores.
- **Todo lo nuevo entra.** Un final que crea una animación la deja aquí, con su fila en el catálogo, en el mismo trabajo. El `final.js` del video solo compone (orden, tiempos, transiciones); las escenas viven aquí.
- **Las «por extraer»** del catálogo son animaciones que ya existen dentro de un video: cuando un final necesite una, primero se extrae aquí y luego se usa.
