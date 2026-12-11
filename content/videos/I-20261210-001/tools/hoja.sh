#!/usr/bin/env bash
# Hoja de contacto de fotogramas sueltos:  bash tools/hoja.sh salida.jpg 0.03 0.5 0.9 ...   (lee out/fotos/at-<t>s.png)
set -euo pipefail
cd "$(dirname "$0")/../out/fotos"; OUT="$1"; shift
ins=(); n=0; for t in "$@"; do ins+=(-i "at-${t}s.png"); n=$((n+1)); done
cols=$(( n < 6 ? n : 6 )); f=""; lay=""
for i in $(seq 0 $((n-1))); do f+="[$i]scale=400:-1[s$i];"; lay+="$(( (i%cols)*400 ))_$(( (i/cols)*711 ))|"; done
for i in $(seq 0 $((n-1))); do f+="[s$i]"; done
ffmpeg -v error -y "${ins[@]}" -filter_complex "${f}xstack=inputs=$n:layout=${lay%|}:fill=black" -q:v 3 "$OUT"
