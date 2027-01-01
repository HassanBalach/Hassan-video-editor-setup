# keys all kept segments of one source file (python key_src.py <file number>) -> cut/<part>_<index>.mkv (alpha, untouched colour)
import sys,os,subprocess
B_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,B_);import plan as PL
N_=int(sys.argv[1]);G=dict(__name__="keyer",__file__=B_+"/keyer.py")
exec(compile(open(B_+"/keyer.py").read().replace("/work/long2027/p1.mp4",f"/work/long2027/p{N_}.mp4"),"keyer","exec"),G)
def main():
    frame,read,w,h=G["frame"],G["read"],G["w"],G["h"]
    for p in PL.KEEP:
        for i,(f,a,N) in enumerate(PL.segs(p)):
            out=f"{PL.L}cut/{p}_{i:02d}.mkv"
            if f!=N_ or os.path.exists(out):continue
            e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{w}x{h}","-r","30","-i","-","-c:v","ffv1","-pix_fmt","bgra","-f","matroska",out+".tmp"],stdin=subprocess.PIPE);k=0
            for fr in read(round(a-PL.SRC[f][0],3),N):x=frame(fr).tobytes();e.stdin.write(x);k+=1
            for _ in range(N-k):e.stdin.write(x)
            e.stdin.close();e.wait();os.rename(out+".tmp",out);print(p,i,N,N-k,flush=True)
main();print("done",N_,flush=True)
