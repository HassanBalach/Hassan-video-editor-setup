import json, sys
faces = json.load(open("/tmp/s3/faces.json"))
segs = json.load(open("/home/user/hassan-video-editor-setup/work/brand-story-3/segments.json"))
crop = {}
for l in open("/tmp/s3/crop2.cmd"):
    t, _, _, x = l.strip(" ;\n").split(); crop[round(float(t),1)] = int(x)
K = 1080/608
v = [f for f in faces if f[1] and f[3] >= 250 and f[2] < 500]
out = []; acc = 0
for s, e in segs:
    for f in v:
        if s <= f[0] <= e:
            cx = (f[1] - crop[round(f[0],1)]) * K
            out.append([round(acc + f[0] - s, 2), round(cx), round(f[2]*K), round(f[3]*K)])
    acc += e - s
json.dump(out, open("/tmp/s3/facey_edit.json", "w"))
for a, b in [(0,5.7),(5.8,15),(15,21.3),(21.3,27.2),(27.3,35),(35,39),(39,44.8),(45,53.4),(53.4,57.1)]:
    w = [o for o in out if a <= o[0] < b]
    if w: print(a, b, "cx", min(o[1] for o in w), max(o[1] for o in w), "cy", min(o[2] for o in w), max(o[2] for o in w), "h", min(o[3] for o in w), max(o[3] for o in w))
