import json, sys, statistics as st
r = json.load(open(sys.argv[1])); out = sys.argv[2]; dur = float(sys.argv[3])
W, CW = 1920, 608
v = [x for x in r if x[1] and x[3] >= 250 and x[2] < 500]
ts = [x[0] for x in v]; xs = [x[1] for x in v]
def at(t):
    # linear interp of filtered detections
    if t <= ts[0]: return xs[0]
    for i in range(1, len(ts)):
        if ts[i] >= t:
            a = (t - ts[i-1]) / (ts[i] - ts[i-1]); return xs[i-1] + a * (xs[i] - xs[i-1])
    return xs[-1]
step = 0.1; N = int(dur / step) + 1
raw = [at(i * step) for i in range(N)]
# rolling median (1s) then moving average (2s)
med = [st.median(raw[max(0, i-5):i+6]) for i in range(N)]
sm = [sum(med[max(0, i-10):i+11]) / len(med[max(0, i-10):i+11]) for i in range(N)]
lines = []
for i, c in enumerate(sm):
    x = int(min(max(c - CW / 2, 0), W - CW)) // 2 * 2
    lines.append(f"{i*step:.2f} crop x {x};")
open(out, "w").write("\n".join(lines) + "\n")
print("x range", min(sm), max(sm))
