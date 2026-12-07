#!/usr/bin/env bash
# Step 4: create a project folder for a new video from the template and stage the edited footage.
# usage: scripts/stage.sh <work_dir> <project_dir> <style>
#   style: google-soft (template/)  |  bold-cinema (template-bold-cinema/)  — ask Hassan which one, every video
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W="$1"; P="$2"; STYLE="${3:-}"
case "$STYLE" in
  google-soft|bold-cinema) ;;
  *) echo "usage: stage.sh <work> <project> google-soft|bold-cinema  (ask Hassan which style)"; exit 1 ;;
esac
mkdir -p "$P/public"
cp -r --update=none "$ROOT/template/public/." "$P/public/"     # fonts + vendor are shared by both styles
if [ "$STYLE" = bold-cinema ] && ! grep -q 'id="cam"' "$P/public/index.html"; then
  cp "$ROOT/template-bold-cinema/public/index.html" "$P/public/index.html"
fi
CID=$(basename "$P" | tr -cd 'a-zA-Z0-9')
sed -i "s/\"CID\"/\"$CID\"/g" "$P/public/index.html"
echo "$STYLE" > "$P/STYLE"
# dense keyframes so the renderer can seek every frame
ffmpeg -v error -y -i "$W/edited_HD.mp4" -c:v libx264 -preset fast -crf 18 -g 30 -keyint_min 30 \
  -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k "$P/public/input-video.mp4"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$P/public/input-video.mp4")
sed -i "s/data-duration=\"DURATION\"/data-duration=\"$(printf %.2f "$D")\"/g" "$P/public/index.html"
[ -f "$P/captions.json" ] || echo '{}' > "$P/captions.json"
[ -f "$P/sfx_events.json" ] || echo '[]' > "$P/sfx_events.json"
echo "staged -> $P/public  (now write captions.json, index.html scenes, sfx_events.json)"
