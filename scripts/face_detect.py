import cv2, sys, json
src, out = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
res = []; step = int(fps/4); i = 0
while True:
    ok = cap.grab()
    if not ok: break
    if i % step == 0:
        ok, f = cap.retrieve()
        g = cv2.cvtColor(cv2.resize(f, (f.shape[1]//2, f.shape[0]//2)), cv2.COLOR_BGR2GRAY)
        fs = casc.detectMultiScale(g, 1.1, 5, minSize=(80, 80))
        if len(fs):
            x, y, w, h = max(fs, key=lambda r: r[2]*r[3])
            res.append([round(i/fps, 2), int((x+w/2)*2), int((y+h/2)*2), int(w*2), int(h*2)])
        else: res.append([round(i/fps, 2), None, None, None, None])
    i += 1
json.dump(res, open(out, "w"))
v = [r for r in res if r[1]]
print(len(res), len(v), "x", min(r[1] for r in v), max(r[1] for r in v), "y", min(r[2] for r in v), max(r[2] for r in v), "w", min(r[3] for r in v), max(r[3] for r in v))
