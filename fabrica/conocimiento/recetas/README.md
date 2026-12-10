# Recetas — índice y base común

Una receta por formato ya producido: lo que el final debe hacer a la primera, sacado de los arreglos que pidió el propietario. Aprobación del propietario ≠ dato de audiencia.

| Receta | Videos | Historial de arreglos |
| --- | --- | --- |
| [chat-finder-gallery](chat-finder-gallery.md) | placements, -h2, -h3 | LEARNINGS + storyboard/EVIDENCIA + commits; **sin casos en learning/**; h2/h3 sin feedback |
| [finder-gallery](finder-gallery.md) | add-finder | completo (11 entregas, 13 casos, nota 7.0) |
| [linea-del-tiempo](linea-del-tiempo.md) | old-beats, -h2, -h3 | LEARNINGS + video/APRENDIZAJE; **sin casos en learning/**; h2/h3 sin feedback |
| [perdida-nube](perdida-nube.md) | protect-music | casos v1 y v2; **feedback de la v2 pendiente** |
| [gag-motion](gag-motion.md) | fuck | completo (7 entregas, 5 casos, 50/100) |
| [reel-fuego](reel-fuego.md) | llama | 6 entregas, 5 casos; sin aprobación |
| [rueda-portadas](rueda-portadas.md) | wheel (+ cierres de old-beats y protect-music) | casos choreography-lab; songs-v1 sin feedback |

**Sin historial de arreglos en el repo:** los reels ya publicados (32 propios en el informe del 2026-12-03, entre ellos la serie de piano roll) no tienen proyecto, brief ni casos; solo add-finder coincide con uno (el de 332 vistas, sin confirmar).

## Base común: todo final la cumple
1. **Medir, no estimar:** golpes con `shared/editing/find_hits.py`, palabras con `shared/transcription/align_words.py` (`--say galer="G AA L ER"`), encuadre con `shared/technical-qa/phone_guide.py`.
2. **Zonas seguras:** texto dentro de 120 px arriba, 330 abajo y 120 a los lados; Instagram recorta ~49 px por lado y tapa ~250 px arriba.
3. **Interfaz real de BeatGaler** (componentes y paleta del código; funciones de `FEATURES-V1-V2.md`). Lo que es V2 se marca; en pantalla se dice «Galer Cloud», nunca el proveedor.
4. **Sin logos ni marcas de terceros** (regla de estilo del 2026-12-09; los videos anteriores los usaban con permiso). Portadas sin personajes, marcas ni personas.
5. **Pedir antes los recursos reales** (fotos, iconos, capturas) y enseñar 2–3 tratamientos del objeto protagonista y de la tipografía con la voz sonando antes de animar todo.
6. **Voz:** sin silencios muertos, huecos iguales, sin acelerar; beat presente con ducking suave; medir LUFS en el MP4. El agente no escucha el audio: decirlo.
7. **Copia con contador de frames** (`shared/ffmpeg/review_copy.sh`) en cada entrega y caso en `learning/cases/`. Si cambia el inicio, avisar que la numeración se movió.
8. **Rehacer solo lo pedido;** un cambio parcial deja intacto lo demás.
9. **CTA:** «Comment GALER …» como último gesto, corto (~2 s).
