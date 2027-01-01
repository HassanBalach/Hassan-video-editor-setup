import sys,subprocess,numpy as np,os
from PIL import Image
from scipy.ndimage import gaussian_filter,maximum_filter,minimum_filter,gaussian_filter as gf
R="/home/user/hassan-video-editor-setup";S="/tmp/claude-0/s/856850478583/scratchpad/long/e1";RAW=R+"/work/long2027/p1.mp4"
_a=sys.argv;sys.argv=["x",RAW,"/tmp/none.png"]
src=open(R+"/scripts/greenscreen.py").read();src=src[:src.index("dec = subprocess")].replace("os.path.abspath(__file__)",f"'{R}/scripts/greenscreen.py'")
src=src.replace("sess = ort.InferenceSession(RVM,","_o=ort.SessionOptions();_o.intra_op_num_threads=2;sess = ort.InferenceSession(RVM,_o,").replace("p = person(f);","global P; P = p = person(f);")
exec(src);sys.argv=_a
PAD=0
def frame(f):
    """float rgb -> rgba uint8 (h+PAD): choked matte, clean edge colour, rounded hair top"""
    al=matte(f);wide=maximum_filter(P,13);al=np.minimum(al,np.clip(wide*2.2-.1,0,1))
    al=np.clip((gaussian_filter(al,.9)-.42)/.5,0,1)
    # inside the body nothing may be see-through: green reflections in the glasses are not background
    inside=np.clip((gaussian_filter(minimum_filter(P,11),1.2)-.55)/.4,0,1);al=np.maximum(al,inside)
    k=(f[...,1]-f[...,0])/(f[...,1]+12);rf=np.clip((gaussian_filter(k,.8)-.02)/.10,0,1)*inside          # where a lens mirrors the screen
    c=despill(f)
    if rf.max()>.05:                                                                                # calm it: nearby skin colour, own light and shadow
        rf=np.clip(gaussian_filter(maximum_filter(rf,5),1.4),0,1);q=(1-rf)*inside+1e-3;sk=np.dstack([gaussian_filter(c[...,i]*q,9)/gaussian_filter(q,9) for i in range(3)])
        lu=c.mean(-1);d=np.clip(lu/(gaussian_filter(lu,8)+1),.45,1.25);t=sk*d[...,None];c=c*(1-.72*rf[...,None])+t*(.72*rf[...,None])
    core=(al>.98).astype(np.float32);core=(gaussian_filter(core,1.2)>.93).astype(np.float32)
    d=gaussian_filter(core,3)+1e-4;inner=np.dstack([gaussian_filter(c[...,i]*core,3)/d for i in range(3)])
    m=(1-core)*np.clip(d*8,0,1);c=c*(1-m[...,None])+inner*m[...,None]
    o=np.dstack([c,al*255])
    return np.clip(o,0,255).astype(np.uint8)
def read(s,n):
    d=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{s}","-i",RAW,"-vf","fps=30","-frames:v",str(n),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    while True:
        b=d.stdout.read(w*h*3)
        if len(b)<w*h*3:break
        yield np.frombuffer(b,np.uint8).reshape(h,w,3).astype(np.float32)
    d.stdout.close();d.wait()
def grade(rgba):
    x=rgba[...,:3].astype(np.float32)/255;x=np.power(x,.86)*np.array([1.035,1.0,.965]);x=np.clip((x-.5)*1.04+.5,0,1);g=x.mean(-1,keepdims=True)
    return np.dstack([np.clip(g+(x-g)*1.1,0,1)*255,rgba[...,3]]).astype(np.uint8)
from PIL import ImageFilter
wide=Image.open(R+"/shared/backgrounds/mschool-room-wide.png");tall=Image.open(R+"/shared/backgrounds/mschool-room-tall.png")
def fit(im,W_,x,y,W,H):
    k=W_/im.width;b=im.resize((W_,round(im.height*k)),3).crop((x,y,x+W,y+H)).filter(ImageFilter.GaussianBlur(1.1));return b
studio=Image.open(R+"/shared/backgrounds/mschool-studio.png").convert("RGB")
VH=1060                                   # vertical window height: shows both shoulders
BH=studio.resize((1920,1080),3)
BV=BH.crop((800,20,1880,1080))
XH,XV=250,-440                            # x of the keyed frame in each layout
def place(bg,fr,sc,dx,W,H):
    k=Image.fromarray(grade(fr)).resize((round(w*sc),H),3);c=bg.copy()
    a=k.getchannel("A");sm=Image.new("L",(W//4,H//4));sm.paste(a.resize((k.width//4,H//4)).point(lambda v:int(v*.34)),((dx+20)//4,4))
    sh=sm.filter(ImageFilter.GaussianBlur(8)).resize((W,H));c.paste((60,38,24),(0,0),sh);c.paste(k,(dx,0),k);return c
def horiz(o):return place(BH,o,1080/478,XH,1920,1080)
def vert(o):return place(BV,o,VH/478,XV,1080,VH)
