#!/usr/bin/env bash
# Step 5: render the HyperFrames composition, then mix voice + ducked music + SFX and mux (scripts/mix.sh).
# usage: scripts/render.sh <work_dir> <project_dir>
#   needs <project>/public/index.html (+ input-video.mp4 staged by stage.sh) and <project>/sfx_events.json
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W="$(cd "$1" && pwd)"; P="$(cd "$2" && pwd)"
HF="npx --prefix $ROOT hyperframes"

$HF lint "$P/public"
$HF render "$P/public" -o "$P/render_hf.mp4" --fps 30 --quality looks

"$ROOT/scripts/mix.sh" "$W" "$P"
