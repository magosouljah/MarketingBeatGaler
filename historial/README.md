# Historial

Solo consulta. Nada de aquí manda sobre el trabajo actual.

- [PLAN.md](PLAN.md) y [FASE-0.md](FASE-0.md): diseño inicial con dos cuentas (noviembre de 2026).
- [PRE-UNIFICACION.md](PRE-UNIFICACION.md): cómo se unieron las dos cuentas en `content/` (2026-11-22).

## Limpieza del 2026-12-09

- **Fórmula de hooks retirada** (`pipeline/formula-hooks/`, método B y sus bibliotecas): no funcionó. Sigue en git; el último commit que la contiene es el padre de la limpieza.
- **Workflows de GitHub retirados** (`.github/workflows/`): las comprobaciones se ejecutan en local (ver `AGENTS.md`).
- **Ramas antiguas borradas.** Todo su contenido ya está en `main`. Para recuperar una: `git branch <nombre> <commit>`.

| Rama | Último commit |
|---|---|
| experiment/apple-music-orbit-real-reference-v1 | d28cbb8 |
| experiment/phase2-3d-choreography-lab-v1 | b960872 |
| experiment/phase2-songs-v1 | 5798402 |
| experimentos/hooks-10-20261122 | e06c754 |
| experimentos/hooks-1000-20261122 | a72b52e |
| feature/marketing-learning-engine-v1 | 7fdb41c |
| feature/motion-skills-library-v1 | 9f10533 |
| feature/reference-intelligence-v1 | 350720a |
| marketing/first-video-3d-orbit-v1 | ebece5f |
| marketing/orbit-reference-rebuild-v3 | 4742ea9 |
