Long-form trust video (16:9, 1920x1080): brand Story 1 + 2 + 3 combined, one WhatsApp CTA at the end.
1. ffmpeg concat of the 3 raw takes -> work/brand-story-long/raw.mp4 (offsets 0, 79.3, 231.2667 s)
2. transcribe.py per take, then tools/split.py per take (splits chunks > 4.5 s at -30 dB pauses, Urdu + English ASR)
3. combined chunks.json: id = story*1000 + chunk*10 + piece; dropped false starts and the per-story CTAs
   (S1 4,7,10-16; S2 17-19,27-31; S3 4,12)
4. cut.py --wide --per-segment (one big filter graph ran out of memory; segments are whole frames so nothing drifts)
5. scripts/face_detect.py on raw.mp4, tools/facejs.py -> public/face.js (face centre every 0.25 s on the edited timeline)
6. index.html modes: full / card (right, 800px window around the face, scale 0.8) / pip (r330 circle around the face, scale 0.6)
   real B-roll (School MKids clips in public/broll, not committed) plays under the pip circle.
