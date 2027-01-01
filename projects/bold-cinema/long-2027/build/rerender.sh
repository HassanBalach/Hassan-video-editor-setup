#!/usr/bin/env bash
# rerender.sh <n>: only the text/sound changed -> render and mix again (same input video)
p=$1; cd "$(dirname "$0")/../../../.."; P=projects/bold-cinema/long-2027/part-$p; W=work/long2027/ed$p; exec 9>/tmp/claude-0/s/856850478583/scratchpad/long/L/render.lock; flock 9
scripts/render.sh $W $P > $W/render.log 2>&1 || { tail -c 600 $W/render.log; exit 1; }; cp $P/final_with_music.mp4 part_$p.mp4; echo "part $p again $(date +%T)"
