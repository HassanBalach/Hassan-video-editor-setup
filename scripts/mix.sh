#!/usr/bin/env bash
# Mix voice + ducked music + SFX onto the rendered video (no re-render needed).
# usage: scripts/mix.sh <work_dir> <project_dir>
# voice: ALWAYS the pro voice (<work>/voice_pro.wav from scripts/voice.py, preset natural) — both styles.
# If it isn't there yet it is made here, so a video can never go out with the old denoised voice.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W="$(cd "$1" && pwd)"; P="$(cd "$2" && pwd)"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$P/render_hf.mp4")
V="$W/voice_pro.wav"
if [ ! -f "$V" ]; then
  echo "pro voice missing -> making it (natural preset)"
  python3 "$ROOT/scripts/voice.py" "$W/raw.mp4" "$W"
fi
echo "voice: $V"
MOOD=uplifting; [ -f "$P/music_mood" ] && MOOD=$(cat "$P/music_mood")   # uplifting | serious
[ -f "$W/music.wav" ] || python3 -I "$ROOT/scripts/music.py" "$W/music.wav" "$D" "$MOOD"
python3 -I "$ROOT/scripts/sfx.py" "$P/sfx_events.json" "$W/sfx.wav" "$D"

# music -17 dB under the voice and side-chain ducked whenever the voice is present
ffmpeg -v error -y -i "$V" -i "$W/music.wav" -i "$W/sfx.wav" -filter_complex \
  "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur=$D,asplit=2[v][sc];\
[1:a]volume=-17dB,apad=whole_dur=$D,atrim=0:$D[mu];[mu][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=500[mud];\
[2:a]volume=-9dB,pan=stereo|c0=c0|c1=c0,apad=whole_dur=$D[fx];\
[v][mud][fx]amix=inputs=3:normalize=0:duration=first,atrim=0:$D,alimiter=limit=0.89,loudnorm=I=-14:TP=-1.5:LRA=11[out]" \
  -map "[out]" -ar 48000 "$W/mix.wav"
ffmpeg -v error -y -i "$V" -i "$W/sfx.wav" -filter_complex \
  "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur=$D[v];[1:a]volume=-9dB,pan=stereo|c0=c0|c1=c0,apad=whole_dur=$D[fx];\
[v][fx]amix=inputs=2:normalize=0:duration=first,atrim=0:$D,alimiter=limit=0.89,loudnorm=I=-14:TP=-1.5:LRA=11[out]" \
  -map "[out]" -ar 48000 "$W/mix_nomusic.wav"

ffmpeg -v error -y -i "$P/render_hf.mp4" -i "$W/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 20 \
  -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$P/final_with_music.mp4"
ffmpeg -v error -y -i "$P/final_with_music.mp4" -i "$W/mix_nomusic.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k \
  -shortest -movflags +faststart "$P/final_no_music.mp4"
ls -la "$P"/final_*.mp4
