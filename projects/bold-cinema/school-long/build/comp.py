# key + composite every kept segment over the studio, person shifted right
import sys,subprocess,numpy as np
sys.path.insert(0,"/tmp/claude-0/s/856850478583/scratchpad"); from plan import A,B
S="/tmp/claude-0/s/856850478583/scratchpad"; R="/home/user/hassan-video-editor-setup"
sys.argv=["x",S+"/main.mp4","/tmp/none.png","--left","50"]
src=open(R+"/scripts/greenscreen.py").read(); src=src[:src.index("dec = subprocess")].replace("os.path.abspath(__file__)",f"'{R}/scripts/greenscreen.py'")
exec(src)
OX=250
for name,sg in (("A",A),("B",B)):
    enc=subprocess.Popen(["ffmpeg","-v","error","-y","-loop","1","-framerate","30","-i",R+"/shared/backgrounds/mschool-studio.png","-f","rawvideo","-pix_fmt","rgba","-s",f"{w}x{h}","-r","30","-i","-",
     "-filter_complex",f"[1:v]scale=1920:1080:flags=lanczos,unsharp=5:5:0.7:5:5:0,eq=contrast=1.05:saturation=1.05:brightness=0.01[p];[0:v][p]overlay={OX}:0:shortest=1,format=yuv420p","-c:v","libx264","-preset","fast","-crf","15","-g","30",f"{S}/{name}.mp4"],stdin=subprocess.PIPE)
    n=0
    for s,e in sg:
        N=round((e-s)*30)
        d=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{s}","-i",S+"/main.mp4","-vf","fps=30","-frames:v",str(N),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
        last=None
        for k in range(N):
            buf=d.stdout.read(w*h*3)
            if len(buf)==w*h*3:
                f=np.frombuffer(buf,np.uint8).reshape(h,w,3).astype(np.float32)
                last=np.dstack([np.clip(despill(f),0,255),matte(f)*255]).astype(np.uint8).tobytes()
            enc.stdin.write(last);n+=1
        d.stdout.close();d.wait()
    enc.stdin.close();enc.wait();print(name,n,n/30,flush=True)
