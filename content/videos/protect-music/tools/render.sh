#!/usr/bin/env bash
# Render completo:  bash tools/render.sh   -> out/protect-music-B-C1-H1.mp4 y copia con contador de frames
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"; OUT="$HERE/out"; REPO="$(cd "$HERE/../../.." && pwd)"; ID=${ID:-B-C1-H1}; DUR=${DUR:-15.55}
mkdir -p "$OUT"; [ -f "$HERE/project/assets/apple/macbook.png" ] || python3 "$HERE/tools/prepare.py"
[ -f "$HERE/project/assets/sfx/lock.wav" ] || python3 "$HERE/tools/make_sfx.py"
python3 "$HERE/tools/render.py" seg "$OUT/video.mp4" 0 "$DUR"
python3 "$HERE/tools/mix.py" "$OUT/audio.m4a"
ffmpeg -v error -y -i "$OUT/video.mp4" -i "$OUT/audio.m4a" -map 0:v -map 1:a -c copy -shortest -movflags +faststart "$OUT/protect-music-$ID.mp4"
FONT="${FONT:-$HERE/project/assets/fonts/InterDisplay-Black.otf}" bash "$REPO/shared/ffmpeg/review_copy.sh" "$OUT/protect-music-$ID.mp4" "$OUT/protect-music-$ID-frames.mp4"
