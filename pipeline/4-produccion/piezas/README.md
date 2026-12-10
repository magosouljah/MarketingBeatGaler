# Biblioteca de piezas

Piezas visuales reutilizables para armar videos: chat, Finder, Gallery, palabras que golpean, CTA, B-roll…

**Reglas**
- **Opcionales.** Un guion usa una pieza solo si sirve a su idea. Si ninguna sirve, se hace una nueva.
- **Se varían.** Cada uso puede cambiar colores, textos, orden, cámara o ritmo, y conviene cambiarlas al menos un poco para que los videos no se vean iguales.
- **Crecen.** Si en un video sale una pieza buena, se añade aquí y se apunta en el [catálogo](CATALOGO.md).
- Aquí viven las **versiones de boceto** (simples, controladas por datos). Para un video final se parte de la versión completa del proyecto de origen que indica el catálogo.

## Cómo se usa en un guion

Cada escena del guion del [boceto](../boceto/README.md) elige una pieza y le pasa sus datos:

```json
{"voz": "Or you tap trap, tap dark, and they are all there.", "pieza": "gallery", "datos": {"filtrar": ["trap", "dark"], "seleccionar": 3}}
```

Las acciones caen solas en el instante en que la voz dice la palabra (el clic en `trap` cuando se oye «trap»). Si la palabra no se dice, se reparten en la escena.

| Pieza | Datos |
|---|---|
| `texto` | `texto`, `alinear` (`centro`/`izquierda`), `fondo` |
| `chat` | `nombre`, `avatar` (imagen), `mensajes: [{de: "yo"/"ellos", texto, palabra}]`; `**negrita**` |
| `finder` | `titulo`, `items`, `vuelan` (palabra o segundo en que los archivos despegan) |
| `gallery` | `filtrar: [tags]`, `seleccionar: N`, `pack: true` (barra «Create pack», función V2) |
| `portada` | `texto` (palabra o número que golpea), `tag` (píldora de color), `n` (qué portada); portada real a pantalla completa con ola que late |
| `imagen` | `archivo` (B-roll) o `pedido` (descripción de la imagen que falta) |
| `cta` | `extra` (texto opcional bajo GALER) |

## Añadir una pieza

Un archivo `<nombre>.js` que llama a `PIEZAS.registrar(nombre, {css, crear(el, datos, ctx)})` y devuelve `{frame(t)}`. Se compone a 1080×1920, `t` es el tiempo local de la escena y todo se calcula desde `t`, sin estado. `ctx` da `dur`, `palabras`, `momento(palabra, porDefecto)`, `repartir(n, a, b)`, `rnd()` y `portadas`. En `base/` hay curvas y fotogramas clave (`lib.js`), tipografía cinética `KW`/`slam` y el cursor `crearCursor` (`base.js`).
