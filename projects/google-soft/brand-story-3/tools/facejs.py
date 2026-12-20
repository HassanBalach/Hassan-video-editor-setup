import json, statistics as st
d = json.load(open("/tmp/s3/facey_edit.json")); T = 57.06
ts = [x[0] for x in d]; ys = [x[2] for x in d]; hs = [x[3] for x in d]
def at(arr, t):
    if t <= ts[0]: return arr[0]
    for i in range(1, len(ts)):
        if ts[i] >= t:
            a = (t - ts[i-1]) / max(1e-6, ts[i] - ts[i-1]); return arr[i-1] + a * (arr[i] - arr[i-1])
    return arr[-1]
N = int(T / 0.25) + 2
ry = [at(ys, i*0.25) for i in range(N)]; rh = [at(hs, i*0.25) for i in range(N)]
my = [st.median(ry[max(0,i-2):i+3]) for i in range(N)]
sy = [round(sum(my[max(0,i-2):i+3]) / len(my[max(0,i-2):i+3])) for i in range(N)]
mh = [round(st.median(rh[max(0,i-2):i+3])) for i in range(N)]
open("/home/user/hassan-video-editor-setup/projects/google-soft/brand-story-3/public/face.js", "w").write(
  "// face centre y + face box height (video px, 1080x1920) every 0.25 s on the edited timeline\nwindow.FACE_Y = " + json.dumps(sy) + ";\nwindow.FACE_H = " + json.dumps(mh) + ";\n")
print(min(sy), max(sy), max(mh))
