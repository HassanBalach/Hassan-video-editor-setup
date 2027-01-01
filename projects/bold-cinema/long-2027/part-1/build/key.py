import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from keyer import *;from plan import SEG,TURN
from PIL import ImageFilter
part=int(sys.argv[1]);half=3;idx=range(0,half) if part==0 else range(half,len(SEG));D=R+"/shared/backgrounds/hassan-room/"
BG={1:Image.open(D+"angle-1.png").convert("RGB"),2:Image.open(D+"angle-2.png").convert("RGB")};LV=None
def even(rg,new):   # natural skin: only evens the exposure, no warm tint (skin red/blue stays like the recording)
    global LV
    x=rg[...,:3].astype(np.float32);m=float(x[rg[...,3]>200].mean());LV=m if (LV is None or new) else LV*.88+m*.12
    k=np.clip(np.log(177/255)/np.log(LV/255),.55,1.6);y=np.power(x/255,k);r,g,b=y[...,0],y[...,1],y[...,2]
    q=gaussian_filter(np.clip((r-b-.07)/.16,0,1)*np.clip((r-g)/.05,0,1),1.5);y[...,0]-=.012*q;y[...,2]+=.010*q
    return np.dstack([y.clip(0,1)*255,rg[...,3]]).astype(np.uint8)
def enc(p,s,f,extra):return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt",f,"-s",s,"-r","30","-i","-",*extra,p],stdin=subprocess.PIPE)
a=enc(f"{S}/cut{part}.mkv",f"{w}x{h}","rgba",["-c:v","ffv1","-pix_fmt","bgra"]);v=enc(f"{S}/comp{part}.mp4","1920x1080","rgb24",["-c:v","libx264","-preset","veryfast","-crf","14","-g","30","-pix_fmt","yuv420p"])
n=0
for i in idx:
    s,N=SEG[i];bg=BG[1 if i<TURN else 2];X=170 if i<TURN else 215;k=0
    for f in read(s,N):
        c=even(frame(f),k==0);a.stdin.write(c.tobytes())
        me=Image.fromarray(c).resize((round(w*1180/h),1180),3);b=bg.copy();sm=me.split()[3].resize((me.width//8,me.height//8));A=Image.new("L",(240,135));A.paste(sm,((X-16)//8,-11));A=A.filter(ImageFilter.GaussianBlur(4)).resize((1920,1080),2).point(lambda q:int(q*.5));b.paste((0,0,0),(0,0),A);b.paste(me,(X,-100),me);last=b.tobytes();v.stdin.write(last);k+=1
    for _ in range(N-k):v.stdin.write(last);a.stdin.write(c.tobytes())
    n+=N;print(part,i,n,flush=True)
for z in(a,v):z.stdin.close();z.wait()
print("done",part,n)
