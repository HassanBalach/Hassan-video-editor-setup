import sys;sys.path.insert(0,"/tmp/claude-0/s/856850478583/scratchpad/dec31");from keyer import *;from plan import SEG
def enc(W,H,p):return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-vf","unsharp=5:5:0.45:5:5:0,format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","15","-g","30","-movflags","+faststart",p],stdin=subprocess.PIPE)
part=int(sys.argv[1]);half=len(SEG)//2;segs=SEG[:half] if part==0 else SEG[half:]
a=enc(1920,1080,f"{S}/H{part}.mp4");b=enc(1080,1200,f"{S}/V{part}.mp4");n=0
for s,N in segs:
    k=0
    for f in read(s,N):o=frame(f);x=horiz(o).tobytes();y=vert(o).tobytes();a.stdin.write(x);b.stdin.write(y);k+=1
    for _ in range(N-k):a.stdin.write(x);b.stdin.write(y)
    n+=N;print(part,round(s,1),n,flush=True)
for e in(a,b):e.stdin.close();e.wait()
print("done",part,n)
