# Concepto B — locuciones definitivas, 2026-12-01

**Estado:** los tres MP3 originales (sin recodificar, SHA-256 verificados el 2026-12-01) y `CUTS.json` están en esta carpeta por petición del propietario; reutilizarlos en todas las variantes del concepto B. No regenerar la voz.

Tiempos relativos a cada archivo, no al video. Límites acústicos medidos con FFmpeg silencedetect (-48 dB), redondeados a milisegundos; verificar fonemas al oído antes de cortar. No son alineación palabra por palabra. Usar un hook + un cuerpo + B-CTA. Conservar pausas internas de cada bloque (excepción pedida por el propietario el 2026-12-01 para B-C1-H1 v2: se recortan silencios entre frases; ver content/videos/protect-music/tools/mix.py). B-H3 y B-C3 requieren verificación factual antes de publicar.

## Bloques de corte (incluyen margen de silencio)

| ID | Archivo | Inicio | Fin |
|---|---|---:|---:|
| B-H1 | B-hooks.mp3 | 00:00.000 | 00:03.805 |
| B-H2 | B-hooks.mp3 | 00:04.119 | 00:07.901 |
| B-H3 | B-hooks.mp3 | 00:08.136 | 00:13.473 |
| B-C1 | B-C1-C2.mp3 | 00:00.000 | 00:08.842 |
| B-C2 | B-C1-C2.mp3 | 00:09.184 | 00:18.667 |
| B-C3 | B-C3-CTA.mp3 | 00:00.000 | 00:15.216 |
| B-CTA | B-C3-CTA.mp3 | 00:15.389 | 00:18.609 |

## B-hooks.mp3 — 00:13.558

| ID | Inicio voz | Fin voz | Frase |
|---|---:|---:|---|
| B-H1.1 | 00:00.000 | 00:01.998 | If your hard drive died right now, |
| B-H1.2 | 00:02.317 | 00:03.745 | how much music would you lose? |
| B-H2 | 00:04.169 | 00:07.841 | You've spent years making music that could disappear in seconds. |
| B-H3.1 | 00:08.186 | 00:11.757 | Some of the biggest artists have lost years of music overnight. |
| B-H3.2 | 00:12.109 | 00:13.413 | Don't make the same mistake. |

## B-C1-C2.mp3 — 00:18.834

| ID | Inicio voz | Fin voz | Frase |
|---|---:|---:|---|
| B-C1.1 | 00:00.000 | 00:02.878 | You can buy a new computer and download drum kits again. |
| B-C1.2 | 00:03.310 | 00:06.284 | But without a backup, your beats could be gone forever. |
| B-C1.3 | 00:06.783 | 00:08.782 | Keep a copy of your music in the cloud. |
| B-C2.1 | 00:09.234 | 00:12.724 | Think about how many hours of work are sitting in that one folder. |
| B-C2.2 | 00:13.118 | 00:16.864 | Every time you finish a beat, your catalog becomes a little more valuable. |
| B-C2.3 | 00:17.301 | 00:18.607 | Protect it in the cloud. |

## B-C3-CTA.mp3 — 00:18.678

| ID | Inicio voz | Fin voz | Frase |
|---|---:|---:|---|
| B-C3.1 | 00:00.000 | 00:03.653 | Kendrick Lamar lost access to around 500 songs. |
| B-C3.2 | 00:03.998 | 00:06.159 | RZA lost hundreds of beats. |
| B-C3.3 | 00:06.493 | 00:09.163 | Mike WiLL Made-It had both of his hard drives stolen. |
| B-C3.4 | 00:09.614 | 00:12.303 | Don't put years of your work in the hands of a hard drive. |
| B-C3.5 | 00:12.640 | 00:15.156 | If you love your music, protect it in the cloud. |
| B-CTA | 00:15.439 | 00:18.549 | Comment gah-LERR to store all your beat history online. |

## Integridad de los originales

| Archivo | SHA-256 |
|---|---|
| B-hooks.mp3 | d45cd99b90567aee0143dd4311dee2294f92b0d679f6baad2a0b6424a40fa96b |
| B-C1-C2.mp3 | 5001c0e0526f69ea9f2e5ccef667d814e97ab00f70e3140ebac7477ad24ddebd |
| B-C3-CTA.mp3 | c44e5a7518aa71ad42839fb17f04c7ce1ad06bd13af96cb0b11b5d460fa93b93 |

B-C1-H1: 15.867 s de cortes concatenados sin añadir silencios (3805 + 8842 + 3220 ms). Mostrar GALER en pantalla, no gah-LERR.

Nota de ejecución: documentación registrada mediante conexión GitHub; auditoría y tests locales no ejecutados por falta de checkout accesible. No constituye evidencia de producción ni aprobación creativa.
