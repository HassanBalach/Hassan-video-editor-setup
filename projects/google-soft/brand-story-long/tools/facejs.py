import json, sys, statistics as st
W=sys.argv[1]; out=sys.argv[2]
f=json.load(open(f"{W}/faces.json")); segs=json.load(open(f"{W}/segments.json"))
v=[r for r in f if r[1] and r[3]>=250 and r[2]<500]
ts=[r[0] for r in v]
import bisect
def at(t,k):
    i=bisect.bisect_left(ts,t)
    if i<=0: return v[0][k]
    if i>=len(ts): return v[-1][k]
    a=(t-ts[i-1])/(ts[i]-ts[i-1]); return v[i-1][k]+a*(v[i][k]-v[i-1][k])
cum=[];acc=0
for s,e in segs: cum.append(acc); acc+=e-s
def src(t):
    for k,(s,e) in enumerate(segs):
        if t<cum[k]+(e-s): return s+t-cum[k]
    return segs[-1][1]
step=0.1; N=int(acc/step)+40
xs=[at(src(i*step),1) for i in range(N)]; ys=[at(src(i*step),2) for i in range(N)]
def smooth(a):
    m=[st.median(a[max(0,i-3):i+4]) for i in range(len(a))]
    return [sum(m[max(0,i-4):i+5])/len(m[max(0,i-4):i+5]) for i in range(len(m))]
xs,ys=smooth(xs),smooth(ys)
F=[[round(xs[i]),round(ys[i])] for i in range(0,N,int(0.25/step*10)//10 or 1)][::1]
# sample every 0.25 s
F=[[round(xs[int(round(j*2.5))]),round(ys[int(round(j*2.5))])] for j in range(int((N-1)/2.5))]
open(out,"w").write("window.FACE = "+json.dumps(F)+";\n")
print(len(F),"x",min(p[0] for p in F),max(p[0] for p in F),"y",min(p[1] for p in F),max(p[1] for p in F))
