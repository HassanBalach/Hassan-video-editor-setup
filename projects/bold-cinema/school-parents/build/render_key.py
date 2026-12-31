# keys every kept segment once -> cut<part>.mkv (source size, alpha, graded); composite.sh puts it on any background
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from keyer import *;from plan import SEG
part=int(sys.argv[1]);half=len(SEG)//2;segs=SEG[:half] if part==0 else SEG[half:]
a=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{w}x{h}","-r","30","-i","-","-c:v","ffv1","-pix_fmt","bgra",f"{S}/cut{part}.mkv"],stdin=subprocess.PIPE);n=0
for s,N in segs:
    k=0
    for f in read(s,N):x=grade(frame(f)).tobytes();a.stdin.write(x);k+=1
    for _ in range(N-k):a.stdin.write(x)
    n+=N;print(part,round(s,1),n,flush=True)
a.stdin.close();a.wait();print("done",part,n)
