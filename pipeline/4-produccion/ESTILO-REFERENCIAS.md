# Estilo: lo que aprendimos de las referencias del propietario

Fuente: 10 reels elegidos el 2026-12-09. Análisis completo por video en
`E:\777\marketing-videos\referencias-visuales\2026-12-09\analisis\<video>\analisis.md`.
Opiniones del propietario entre paréntesis. Son guía, no fórmula.

## Lo que más le gusta
- **01, 03 (@ihateukidu, «mucho»)**: motion graphics 2D, pegatinas de contorno grueso, color saturado,
  algo grande antes de 2 s, mini historia con final (anuncio falso → comprar → unboxing; cofre → nombre),
  ráfagas rápidas alternadas con calmas que nunca están quietas, bucle perfecto de ~16 s.
- **06 (@shockvfx, «cámara muy natural»)**: cámara virtual, no grabada. Reencuadres cada 0,4–0,7 s
  sobre la palabra activa, aceleración corta y frenada larga, deriva constante, texto inclinado, desenfoque
  de profundidad y de movimiento.
- **07 (@shockvfx, «muy fluido»)**: anuncio de app de 10 s con voz. Sin cortes duros: un elemento se
  transforma (punto → píldora → botón → barra). Ease con ligero rebote, algo nuevo cada 0,3–0,5 s,
  texto = lo que dice la voz, barridos del color de marca.
- **09, 10 (@highkeyvfx, «muy bueno»)**: anuncio de producto que se ve completo. El video es el índice
  del producto: título de sección (categoría + cantidad) que queda como etiqueta, demostración debajo,
  pruebas reales (carpetas, proyecto), marca solo al inicio y final, compra en el pie del post.
  Cambios de sección en los cortes del bajo; el 10 cierra en bucle.

## Lo que no le gusta
- **05, parte de videojuego**: rompe el estilo, baja la energía, es predecible y es meme visto.
- **02 («maso»)**: 30 s de preámbulo antes de que pase algo.

## Reglas que salen de aquí
1. Pasa algo grande antes de 2 s; nada de preámbulo.
2. Nunca un plano quieto: en las calmas, microanimaciones y deriva de cámara.
3. Preferir transformaciones y barridos a cortes duros.
4. Movimiento con aceleración corta y frenada larga (a veces con leve rebote).
5. Mini historia con revelación al final; si se puede, bucle perfecto.
6. Un solo estilo visual por video.
7. Cambios de sección en momentos fuertes del beat (no hace falta cada corte en cada golpe).
8. Sin logos ni marcas de terceros.

## Herramientas
- `sincronia/onsets.py`: golpes del audio para usarlos como marcas.
- `sincronia/motion.py`: medir movimiento de cámara en una referencia.
