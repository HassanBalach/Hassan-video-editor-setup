# cut-out pieces + studio -> both input-video.mp4 files (first-pass pieces cut0/cut1 + re-keyed v2/a, v2/b)
set -e
S="$(cd "$(dirname "$0")" && pwd)"; R=/home/user/hassan-video-editor-setup; P=$R/projects/bold-cinema/school-bundle; BG=$R/shared/backgrounds/mschool-studio.png
read A B C H <<<$(cd $S && python3 -c "
from plan_v1 import SEG as s
n=[x[1] for x in s];h=len(s)//2;print(sum(n[:2]),sum(n[:3]),sum(n[h:21]),73)")
enc="-an -c:v libx264 -preset veryfast -crf 15 -g 30 -pix_fmt yuv420p -movflags +faststart"
ffmpeg -v error -y -i $S/cut0.mkv -i $S/cut1.mkv -i $S/v2/a.mkv -i $S/v2/b.mkv -loop 1 -framerate 30 -i $BG -filter_complex \
"[0:v]split[p][q];[p]trim=end_frame=$A,setpts=PTS-STARTPTS[s1];[q]trim=start_frame=$B,setpts=PTS-STARTPTS[s3];[1:v]trim=end_frame=$C,setpts=PTS-STARTPTS[s4];\
[2:v]split[u][x];[u]trim=end_frame=$H,setpts=PTS-STARTPTS[s2];[x]trim=start_frame=$H,setpts=PTS-STARTPTS[s5];[3:v]null[s6];\
[s1][s2][s3][s4][s5][s6]concat=n=6:v=1:a=0,split[a][b];[4:v]scale=1920:1080,split[b1][b2];[b2]crop=1080:1060:800:20[bv];\
[a]scale=-2:1080:flags=lanczos,unsharp=5:5:0.5:5:5:0[ph];[b]scale=-2:1060:flags=lanczos,unsharp=5:5:0.5:5:5:0[pv];\
[b1][ph]overlay=290:0:shortest=1[h];[bv][pv]overlay=-445:0:shortest=1[v]" \
-map "[h]" $enc $P/public/input-video.mp4 -map "[v]" $enc $P-vertical/public/input-video.mp4
for f in $P $P-vertical; do ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames -of csv $f/public/input-video.mp4; done
