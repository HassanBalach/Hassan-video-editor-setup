#!/usr/bin/env bash
# make_part.sh <n>: waits for the cut-outs of part n, then places him in the scenes, renders and mixes. One part at a time (lock).
set -uo pipefail
p=$1; cd "$(dirname "$0")/../../../.."; B=projects/bold-cinema/long-2027/build; P=projects/bold-cinema/long-2027/part-$p; W=work/long2027/ed$p; L=/tmp/claude-0/s/856850478583/scratchpad/long/L
need=$(python3 -c "import sys;sys.path.insert(0,'$B');from plan import *;print(len(segs($p)))")
while [ "$(ls $L/cut/${p}_*.mkv 2>/dev/null | wc -l)" -lt "$need" ]; do sleep 10; done
exec 9>$L/render.lock; flock 9
echo "part $p start $(date +%T)"; python3 $B/comp.py $p $P/public/input-video.mp4 || exit 1
npx --prefix . hyperframes lint $P/public 2>&1 | tail -1
scripts/render.sh $W $P > $W/render.log 2>&1 || { tail -c 600 $W/render.log; exit 1; }
cp $P/final_with_music.mp4 part_$p.mp4; ffprobe -v error -show_entries format=duration,size -of csv=p=0 part_$p.mp4; echo "part $p done $(date +%T)"
