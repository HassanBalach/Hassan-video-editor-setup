import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from keyer import *;from plan import SEG,TURN
from PIL import ImageFilter
part=int(sys.argv[1]);half=3;idx=range(0,half) if part==0 else range(half,len(SEG));D=R+"/shared/backgrounds/hassan-room/"
BG={1:Image.open(D+"angle-1.png").convert("RGB"),2:Image.open(D+"angle-2.png").convert("RGB")};LV=None
def even(x,new):
    global LV
    a=x[...,3]>200;m=float(x[a][:,:3].mean());LV=m if (LV is None or new) else LV*.88+m*.12
    k=np.clip(np.log(143/255)/np.log(max(LV,1)/255),.8,2.0);y=x.astype(np.float32);y[...,:3]=np.power(y[...,:3]/255,k)*255*np.array([1.02,1.,.965]);return y.clip(0,255).astype(np.uint8)
def enc(p,s,f,extra):return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt",f,"-s",s,"-r","30","-i","-",*extra,p],stdin=subprocess.PIPE)
a=enc(f"{S}/cut{part}.mkv",f"{w}x{h}","rgba",["-c:v","ffv1","-pix_fmt","bgra"]);v=enc(f"{S}/comp{part}.mp4","1920x1080","rgb24",["-c:v","libx264","-preset","veryfast","-crf","14","-g","30","-pix_fmt","yuv420p"])
n=0
for i in idx:
    s,N=SEG[i];bg=BG[1 if i<TURN else 2];X=170 if i<TURN else 215;k=0
    for f in read(s,N):
        rg=frame(f);g=grade(rg).astype(np.float32);g[...,:3]=.68*g[...,:3]+.32*rg[...,:3].astype(np.float32);c=even(g.clip(0,255).astype(np.uint8),k==0);a.stdin.write(c.tobytes())
        me=Image.fromarray(c).resize((round(w*1180/h),1180),3);b=bg.copy();sm=me.split()[3].resize((me.width//8,me.height//8));A=Image.new("L",(240,135));A.paste(sm,((X-16)//8,-11));A=A.filter(ImageFilter.GaussianBlur(4)).resize((1920,1080),2).point(lambda q:int(q*.5));b.paste((0,0,0),(0,0),A);b.paste(me,(X,-100),me);last=b.tobytes();v.stdin.write(last);k+=1
    for _ in range(N-k):v.stdin.write(last);a.stdin.write(c.tobytes())
    n+=N;print(part,i,n,flush=True)
for z in(a,v):z.stdin.close();z.wait()
print("done",part,n)
