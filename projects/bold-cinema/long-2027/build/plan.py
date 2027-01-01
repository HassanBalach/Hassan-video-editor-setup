# 2027 long video, parts 2-8. All times are seconds of the full 17:34 recording. Cuts sit only in real silence.
import json,os
L="/tmp/claude-0/s/856850478583/scratchpad/long/L/";SIL=json.load(open(L+"sil.json"));SRC={int(k):v for k,v in json.load(open(L+"src.json")).items()}
KEEP={2:[(122.4,223.2)],3:[(250.0,325.9),(333.0,345.1)],4:[(346.0,414.5),(419.7,436.5),(466.2,479.8)],5:[(480.1,538.4),(571.9,578.0),(595.8,603.6)],6:[(641.6,697.9)],
 7:[(770.1,779.6),(789.3,901.1)],8:[(990.0,1039.8),(1044.5,1049.2)]}
GAP=.40;PAD=.13
def segs(p):
    o=[]
    for a,b in KEEP[p]:
        t=a-.1
        for s,e in SIL:
            if e<=a+.05 or s>=b-.05:continue
            if e-s>GAP:o.append((t,s+PAD));t=e-PAD
        o.append((t,b+.1))
    r=[]
    for a,b in o:   # a segment never crosses the border between two video files
        for n in(4,9):
            z=SRC[n][0]
            if a<z<b and z-a>.1:r.append((a,z));a=z
        r.append((a,b))
    f=[]
    for a,b in r:
        n=max((k for k in SRC if SRC[k][0]-.06<=a<SRC[k][1]),key=lambda k:min(b,SRC[k][1])-a);a=max(a,SRC[n][0]);b=min(b,SRC[n][1]);f.append((n,round(a,3),round((b-a)*30)))
    return [z for z in f if z[2]>13]
if __name__=="__main__":
    T=0
    for p in KEEP:
        g=segs(p);n=sum(z[2] for z in g);T+=n;print("part",p,len(g),"cuts",round(n/30,1),"s");print("   ",[(z[0],z[1],round(z[2]/30,1)) for z in g][:40])
    print("total",T,round(T/30,1),"s")
