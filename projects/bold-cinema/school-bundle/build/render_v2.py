# keys every kept segment once -> cut<part>.mkv (source size, alpha, graded); composite.sh puts it on any background
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from keyer import *;from plan import SEG
LV=None
TARGET=float(open(S+"/target").read())
def even(x,new):
    global LV
    a=x[...,3]>200;m=float(x[a][:,:3].mean());LV=m if (LV is None or new) else LV*.85+m*.15
    g=np.clip(np.log(TARGET/255)/np.log(max(LV,1)/255),.85,2.2)
    y=x.astype(np.float32);y[...,:3]=np.power(y[...,:3]/255,g)*255;return y.clip(0,255).astype(np.uint8)
sys.path.insert(0,S+'/v2');from new import N;part=0;out=sys.argv[1];segs=[(N[k][0],round((N[k][1]-N[k][0])*30)) for k in sys.argv[2:]]
a=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{w}x{h}","-r","30","-i","-","-c:v","ffv1","-pix_fmt","bgra",f"{S}/v2/{out}.mkv"],stdin=subprocess.PIPE);n=0
for s,N in segs:
    k=0
    for f in read(s,N):x=even(grade(frame(f)),k==0).tobytes();a.stdin.write(x);k+=1
    for _ in range(N-k):a.stdin.write(x)
    n+=N;print(part,round(s,1),n,flush=True)
a.stdin.close();a.wait();print("done",part,n)
