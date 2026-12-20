Story 3 face tracking (1920x1080 source, 78 s)
1. faces.py (see brand-story-1 notes): OpenCV Haar every 0.25 s -> faces.json
2. track2.py faces.json crop2.cmd 78   (lighter smoothing than Story 1: 0.7 s median + 0.9 s average, keeps the face centred left/right)
3. ffmpeg -i raw.mp4 -vf "sendcmd=f=crop2.cmd,crop=608:1080:778:0" -c:v libx264 -crf 14 -c:a copy precrop.mp4
4. after cut.py: facey.py maps detections onto the edited timeline, facejs.py writes public/face.js (FACE_Y every 0.25 s)
index.html: card + pip follow FACE_Y; clip-path is driven by CSS vars --ct/--cb/--rr (tweening the inset() string
breaks because Chrome shortens "inset(0px 0px 840px 0px)" to 3 values and GSAP then mismatches the numbers).
Dropped chunks: 5 (first "aaj wo digital" take), 16 ("thank you for listening", quiet sign-off).
