#!/usr/bin/env bash
# Step 4: create the project for a video from its style's template and stage the edited footage.
# usage: scripts/stage.sh <work_dir> <style> <name>
#   style: google-soft | bold-cinema | simple-natural   (ask Hassan which one, every video)
#   -> projects/<style>/<name>/public  (template from styles/<style>/template, fonts + GSAP from shared/)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W="$1"; STYLE="${2:-}"; NAME="${3:-}"
if [ ! -d "$ROOT/styles/$STYLE/template" ] || [ -z "$NAME" ]; then
  echo "usage: stage.sh <work> google-soft|bold-cinema|simple-natural <name>   (ask Hassan which style)"; exit 1
fi
P="$ROOT/projects/$STYLE/$NAME"
mkdir -p "$P/public"
cp -r --update=none "$ROOT/shared/fonts" "$ROOT/shared/vendor" "$P/public/"
cp --update=none "$ROOT/styles/$STYLE/template/index.html" "$P/public/index.html"
# dense keyframes so the renderer can seek every frame
ffmpeg -v error -y -i "$W/edited_HD.mp4" -c:v libx264 -preset fast -crf 18 -g 30 -keyint_min 30 \
  -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k "$P/public/input-video.mp4"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$P/public/input-video.mp4")
sed -i "s/data-duration=\"DURATION\"/data-duration=\"$(printf %.2f "$D")\"/g" "$P/public/index.html"
CID=$(echo "$NAME" | tr -cd 'a-zA-Z0-9')
sed -i "s/\"CID\"/\"$CID\"/g" "$P/public/index.html"
[ -f "$P/captions.json" ] || echo '{}' > "$P/captions.json"
[ -f "$P/sfx_events.json" ] || echo '[]' > "$P/sfx_events.json"
echo "staged -> $P/public  (style: $STYLE; now write captions.json, scenes in index.html, sfx_events.json)"
