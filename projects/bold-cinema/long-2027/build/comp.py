# python comp.py <part> : same natural skin tone in every shot, person placed in the scene, one input video for the part
import sys,os,subprocess,numpy as np
from PIL import Image,ImageFilter
B=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,B)
from plan import *;from parts import SC
R="/home/user/hassan-video-editor-setup";p=int(sys.argv[1]);out=sys.argv[2];still=[float(x) for x in sys.argv[3].split(",")] if len(sys.argv)>3 else None
GOAL=np.array([184.,145.,117.])/255;WY=np.array([.299,.587,.114],np.float32);gy=GOAL@WY;gc=(GOAL[0]-GOAL[2])/gy
def bg(n):return Image.open(R+"/shared/backgrounds/"+("hassan-room/" if n.startswith("angle") else "story-places/")+n+".png").convert("RGB")
BG={n:bg(n) for _,n,_ in SC[p]};XP={"angle-1":170,"angle-2":215,"angle-3":-420,"perfume":215,"forge":215,"classroom":215,"home":215}
def skin(x):
    a=x[...,3]>230;ys=np.where(a.any(1))[0]
    if not len(ys):return None
    h=x.shape[0];t=ys[0];q=x[t+h//34:t+h//3:2,::2];m=q[...,3]>230;c=q[...,:3][m].astype(np.float32)/255;r,g,b=c.T;k=(r>g)&(g>b)&(r-b>.10)&(r>.30)&(r<.97);return np.median(c[k],0) if k.sum()>300 else None
v=None if still else subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","14","-g","30","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
tot=0
for i,(f,a,N) in enumerate(segs(p)):
    w,h=SRC[f][2:];f_=f"{L}cut/{p}_{i:02d}.mkv"
    if still and not any(a<=t<a+N/30 for t in still):continue
    if not os.path.exists(f_):print("missing",f_);continue
    d=subprocess.Popen(["ffmpeg","-v","error","-i",f_,"-f","rawvideo","-pix_fmt","rgba","-"],stdout=subprocess.PIPE);st=None
    for k in range(N):
        x=np.frombuffer(d.stdout.read(w*h*4),np.uint8).reshape(h,w,4);s=skin(x);t=a+k/30
        if s is not None:st=s if st is None else st*.74+s*.26
        if still and not any(abs(t-z)<.017 for z in still):continue
        z=st if st is not None else GOAL;y=x[...,:3].astype(np.float32)/255;kk=float(np.clip(np.log(gy)/np.log(z@WY),.6,1.6));y=np.power(y,kk);q=np.power(z,kk);qy=q@WY;sat=float(np.clip(gc/max((q[0]-q[2])/qy,.05),.62,1.6));gr=(y@WY)[...,None];y=gr+(y-gr)*sat
        me=Image.fromarray(np.dstack([(y.clip(0,1)*255).astype(np.uint8),x[...,3]])).resize((round(w*1180/h),1180),3)
        n=[c for c in SC[p] if c[0]<=t][-1][1];X=XP[n];b=BG[n].copy();sm=me.split()[3].resize((me.width//8,me.height//8));A=Image.new("L",(240,135));A.paste(sm,((X-16)//8,-11));A=A.filter(ImageFilter.GaussianBlur(4)).resize((1920,1080),2).point(lambda q:int(q*.5));b.paste((0,0,0),(0,0),A);b.paste(me,(X,-100),me)
        if still:b.save(f"{out}_{t:.1f}.png")
        else:v.stdin.write(b.tobytes())
        tot+=1
    d.stdout.close();d.wait()
if v:v.stdin.close();v.wait()
print("part",p,"frames",tot)
