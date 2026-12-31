# cut-out + background -> both input-video.mp4 files (run after render_key.py 0 and 1)
set -e
S="$(cd "$(dirname "$0")" && pwd)"; R=/home/user/hassan-video-editor-setup; P=$R/projects/bold-cinema/school-parents; BG=$R/shared/backgrounds/mschool-studio.png
printf "file '$S/cut0.mkv'\nfile '$S/cut1.mkv'\n" > $S/cut.txt
enc="-an -c:v libx264 -preset veryfast -crf 15 -g 30 -pix_fmt yuv420p -movflags +faststart"
ffmpeg -v error -y -f concat -safe 0 -i $S/cut.txt -loop 1 -framerate 30 -i $BG -filter_complex \
"[1:v]scale=1920:1080,split[b1][b2];[b2]crop=1080:1060:800:20[bv];[0:v]split[a][b];\
[a]scale=-2:1080:flags=lanczos,unsharp=5:5:0.5:5:5:0[ph];[b]scale=-2:1060:flags=lanczos,unsharp=5:5:0.5:5:5:0[pv];\
[b1][ph]overlay=250:0:shortest=1[h];[bv][pv]overlay=-440:0:shortest=1[v]" \
-map "[h]" $enc $P/public/input-video.mp4 -map "[v]" $enc $P-vertical/public/input-video.mp4
for f in $P $P-vertical; do ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames -of csv $f/public/input-video.mp4; done
