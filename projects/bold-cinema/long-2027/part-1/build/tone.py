# second pass on the saved cut-outs: the same skin tone in every shot, then placed in the room again (no new keying)
import sys,os,subprocess,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageFilter;from plan import SEG,TURN
S=os.path.dirname(os.path.abspath(__file__));R="/home/user/hassan-video-editor-setup";D=R+"/shared/backgrounds/hassan-room/";w,h=1218,684
GOAL=np.array([184.,145.,117.])/255;W=np.array([.299,.587,.114]);gy=GOAL@W;gc=(GOAL[0]-GOAL[2])/gy
part=int(sys.argv[1]);idx=range(0,3) if part==0 else range(3,len(SEG));dry=len(sys.argv)>2
BG={1:Image.open(D+"angle-1.png").convert("RGB"),2:Image.open(D+"angle-2.png").convert("RGB")}
def skin(x):
    a=x[...,3]>230;ys=np.where(a.any(1))[0];t=ys[0];q=x[t+20:t+230:2,::2];m=q[...,3]>230;c=q[...,:3][m].astype(np.float32)/255;r,g,b=c.T
    k=(r>g)&(g>b)&(r-b>.10)&(r>.30)&(r<.97);return np.median(c[k],0) if k.sum()>400 else None
d=subprocess.Popen(["ffmpeg","-v","error","-i",f"{S}/cut{part}.mkv","-f","rawvideo","-pix_fmt","rgba","-"],stdout=subprocess.PIPE)
v=None if dry else subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","14","-g","30","-pix_fmt","yuv420p",f"{S}/comp{part}.mp4"],stdin=subprocess.PIPE)
B=[];A_=[];n=0
for i in idx:
    st=None
    for _ in range(SEG[i][1]):
        x=np.frombuffer(d.stdout.read(w*h*4),np.uint8).reshape(h,w,4);s=skin(x)
        if s is not None:st=s if st is None else st*.74+s*.26
        y=x[...,:3].astype(np.float32)/255;sy=st@W;k=np.clip(np.log(gy)/np.log(sy),.6,1.6);y=np.power(y,k);t=np.power(st,k);ty=t@W;sat=np.clip(gc/((t[0]-t[2])/ty),.62,1.6);gr=(y@W)[...,None];y=gr+(y-gr)*sat
        c=np.dstack([(y.clip(0,1)*255).astype(np.uint8),x[...,3]])
        if n%15==0:
            B.append(st*255);z=skin(c);A_.append(z*255 if z is not None else GOAL*255)
        if v:
            X=170 if i<TURN else 215;b=BG[1 if i<TURN else 2].copy();me=Image.fromarray(c).resize((round(w*1180/h),1180),3);sm=me.split()[3].resize((me.width//8,me.height//8));A=Image.new("L",(240,135));A.paste(sm,((X-16)//8,-11));A=A.filter(ImageFilter.GaussianBlur(4)).resize((1920,1080),2).point(lambda q:int(q*.5));b.paste((0,0,0),(0,0),A);b.paste(me,(X,-100),me);v.stdin.write(b.tobytes())
        n+=1
if v:v.stdin.close();v.wait()
for nme,q in(("before",B),("after",A_)):
    q=np.array(q);print(part,nme,"skin",np.median(q,0).round(),"R/B spread",(q[:,0]/q[:,2]).min().round(2),(q[:,0]/q[:,2]).max().round(2),"bright spread",q.mean(1).min().round(),q.mean(1).max().round())
print("done",part,n)
