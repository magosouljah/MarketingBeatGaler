#!/usr/bin/env bash
# Mosaico de frames consecutivos con su número:  bash tools/mosaico.sh video.mp4 salida.jpg DESDE HASTA [PASO]
set -euo pipefail
V="$1"; OUT="$2"; A="$3"; B="$4"; P="${5:-1}"; N=$(( (B - A) / P + 1 )); C=$(( N < 8 ? N : 8 )); R=$(( (N + C - 1) / C ))
cp "$(dirname "$0")/../project/piezas/assets/fonts/InterDisplay-Black.otf" ./_f.otf
ffmpeg -v error -y -i "$V" -vf "select='between(n\,$A\,$B)*not(mod(n-$A\,$P))',drawtext=fontfile=_f.otf:text='%{frame_num}':start_number=0:x=30:y=40:fontsize=90:fontcolor=yellow:box=1:boxcolor=black@0.7,scale=300:-1,tile=${C}x${R}" -frames:v 1 -vsync 0 -q:v 3 "$OUT"
rm -f ./_f.otf
