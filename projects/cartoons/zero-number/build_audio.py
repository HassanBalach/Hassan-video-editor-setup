# Zero Number: voices (Sani younger, Abbu deeper), music, effects -> work/zero-number/mix.wav + timing.js for the animation
import numpy as np,wave,subprocess,json,os
R="/home/user/hassan-video-editor-setup";W=R+"/work/zero-number";P=R+"/projects/cartoons/zero-number";SR=48000;DUR=47.6
def sh(c):subprocess.run(c,shell=True,check=True)
def rd(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
SANI="rubberband=pitch=1.16:formant=shifted:pitchq=quality"
ABBU="rubberband=pitch=0.88:formant=shifted:pitchq=quality,rubberband=pitch=0.86:formant=preserved:pitchq=quality"
TONE="highpass=f=75,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=1"
for n,f in(("sani",SANI),("abbu",ABBU)): sh(f'ffmpeg -v error -y -i {W}/voice_raw.ogg -af "aresample=48000,{f},{TONE}" -ar 48000 -ac 1 {W}/{n}.wav')
V={n:rd(f"{W}/{n}.wav") for n in("sani","abbu")}
# id, who, source start,end, film time
L=[("zero","sani",.93,2.30,1.25),("poora","sani",3.10,4.72,2.70),("pen","sani",7.05,10.10,4.85),("nahi","sani",10.42,12.14,8.05),("o","sani",12.42,19.36,9.90),("daant","sani",20.25,24.85,17.90),
   ("mera","abbu",27.02,30.12,30.10),("seekh","abbu",30.26,33.40,39.50),("laughA","abbu",33.60,36.05,35.35),("laughS","sani",33.60,36.05,35.75)]
voice=np.zeros(int(DUR*SR));T={}
for i,who,a,b,t in L:
    x=V[who][int(a*SR):int(b*SR)].copy();k=int(.012*SR);x[:k]*=np.linspace(0,1,k);x[-3*k:]*=np.linspace(1,0,3*k)
    loud=x[abs(x)>.02];g=.13/np.sqrt((loud**2).mean());x=np.tanh(x*g*1.0/.9)*.9*(.75 if i.startswith("laugh") else 1)
    o=int(t*SR);voice[o:o+len(x)]+=x
    n=int((b-a)*30)+1;e=np.array([np.sqrt((x[int(j*1600):int(j*1600)+1600]**2).mean()) if int(j*1600)+200<len(x) else 0 for j in range(n)]);e=np.clip(e/np.percentile(e,92),0,1)
    T[i]=dict(t=t,d=round(b-a,3),env=[round(float(q),3) for q in e])
json.dump(T,open(P+"/timing.json","w"));open(P+"/timing.js","w").write("export const DUR=%s,VOICE=%s;\n"%(DUR,json.dumps(T)))
# ---- music (made here, no licence needed)
rng=np.random.default_rng(5);N=len(voice);mu=np.zeros(N)
hz=lambda m:440*2**((m-69)/12)
def put(buf,x,t,g):
    o=int(t*SR);x=x[:max(0,len(buf)-o)];buf[o:o+len(x)]+=x*g
def pizz(m,d=.45):
    t=np.arange(int(d*SR))/SR;f=hz(m);return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*(7+3*k)) for k,a in((1,1),(2,.5),(3,.25),(4,.1)))*np.minimum(1,t/.003)
def piano(m,d=2.8):
    t=np.arange(int(d*SR))/SR;f=hz(m);return sum(a*np.sin(2*np.pi*f*k*(1+.0004*k*k)*t)*np.exp(-t*(1.1+.7*k)) for k,a in((1,1),(2,.45),(3,.2),(4,.1),(5,.05)))*np.minimum(1,t/.005)
def pad(ms,d):
    t=np.arange(int(d*SR))/SR;e=np.minimum(1,t/.8)*np.minimum(1,(d-t)/.9);return sum(np.sin(2*np.pi*hz(m)*t+p)+.5*np.sin(2*np.pi*hz(m)*1.003*t+p*2) for p,m in enumerate(ms))*e/len(ms)
# playful walk: 4.5 -> 17
b=60/112
mel=[72,None,76,None,79,76,72,None,74,None,77,None,81,77,74,None,71,None,74,None,79,74,71,None,72,76,79,84,79,None,None,None]
t=4.5;i=0
while t<16.9:
    bass=[48,53,55,48][(i//8)%4]
    if i%4==0:put(mu,pizz(bass,.6),t,.17)
    if i%4==2:
        for m in((60,64,67),(60,65,69),(59,62,67),(60,64,67))[(i//8)%4]:put(mu,pizz(m,.3),t,.045)
    m=mel[i%32]
    if m:put(mu,pizz(m),t,.085)
    t+=b/2;i+=1
# nervous low notes at home 17.2 -> 22.4, then silence with a clock
for k,t in enumerate(np.arange(17.4,22.3,.62)):put(mu,pizz(45 if k%2==0 else 46,.7),t,.13)
# warm piano from the old paper on
ch=[(48,[64,67,72]),(53,[65,69,72]),(57,[64,69,72]),(55,[62,67,71])]
t=33.0;k=0
while t<46.2:
    ba,c=ch[k%4];put(mu,piano(ba,3.2),t,.13)
    for j,m in enumerate(c+[c[1]+12 if k%2 else c[2]+4]):put(mu,piano(m,2.6),t+.33*j,.085)
    t+=1.66;k+=1
put(mu,piano(48,1.4),46.3,.13);put(mu,piano(72,1.4),46.3,.08);put(mu,piano(76,1.4),46.3,.07)
for j,(ms) in enumerate([(48,55,64),(53,60,69),(57,64,72),(55,62,71),(48,55,64)]):put(mu,pad(ms,3.9),32.8+2.95*j,.035)
mu[-int(.7*SR):]*=np.linspace(1,0,int(.7*SR))
# ---- effects
fx=np.zeros(N);T_=lambda d:np.arange(int(d*SR))/SR
from scipy.signal import butter,sosfilt
bp=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],"bandpass",fs=SR,output="sos"),x)
def scribble(d):t=T_(d);return bp(rng.standard_normal(len(t)),1500,6000)*(.55+.45*np.sin(2*np.pi*9*t))*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.05)
def rustle(d=.35):t=T_(d);return bp(rng.standard_normal(len(t)),2200,9000)*np.sin(np.pi*t/d)**2*(.5+.5*rng.random(len(t)))
def step(h=False):t=T_(.16);f=(70 if h else 110)*np.exp(-t*8);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*28)+bp(rng.standard_normal(len(t)),400,2500)*np.exp(-t*50)*.35
def tock(hi):t=T_(.07);return np.sin(2*np.pi*(2100 if hi else 1500)*t)*np.exp(-t*90)
def bell(m,d=1.2):t=T_(d);return sum(a*np.sin(2*np.pi*hz(m)*k*t)*np.exp(-t*(3+2*k)) for k,a in((1,1),(2.01,.4),(3.9,.15)))*np.minimum(1,t/.002)
def boom():t=T_(1.1);f=40+75*np.exp(-t*10);return np.tanh(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*3.2)*1.6)
def whoosh(d=.35):t=T_(d);return bp(rng.standard_normal(len(t)),500,4000)*np.sin(np.pi*t/d)**2
def birds(t0,t1):
    for t in np.arange(t0,t1,1.37):
        for j in range(3):
            q=T_(.09);put(fx,np.sin(2*np.pi*np.cumsum(2900+500*np.sin(2*np.pi*14*q)+j*180)/SR)*np.sin(np.pi*q/.09)**2,t+j*.13,.022)
def gulp():t=T_(.22);f=190+170*np.sin(np.pi*t/.22);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/.22)**2
put(fx,scribble(.72),.12,.22);put(fx,boom(),.95,.42);put(fx,whoosh(),4.35,.25);birds(4.9,16.5)
for k,t in enumerate(np.arange(4.62,7.95,.30)):put(fx,step(),t,.13)
for k,m in enumerate((79,84,88,91)):put(fx,bell(m,.9),8.95+.07*k,.06)
for k,m in enumerate((84,88,91,96,100)):put(fx,bell(m,1.3),13.55+.08*k,.055)
put(fx,whoosh(),16.95,.25);put(fx,rustle(),17.35,.3);put(fx,rustle(.45),22.75,.3)
for k,t in enumerate(np.arange(22.9,28.7,.5)):put(fx,tock(k%2==0),t,.075)
for t in(25.0,25.38,25.76,26.14):put(fx,step(True),t,.28-.05*(t-25))
put(fx,gulp(),27.55,.28)
for t in(28.72,29.08,29.44):put(fx,step(True),t,.16+.1*(t-28.7))
put(fx,rustle(),29.75,.35)
for k,m in enumerate((72,79)):put(fx,bell(m,1.6),33.35+.12*k,.12)
put(fx,whoosh(.45),38.55,.18);put(fx,scribble(.5),42.5,.07)
for k,t in enumerate((43.1,44.4)):put(fx,bell(79+5*k,1.5),t,.05)
def wr(p,x):
    w=wave.open(p,"wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes());w.close()
for n,x in(("voice",voice),("mu",mu),("fx",fx)):wr(f"{W}/{n}.wav",x);print(n,round(abs(x).max(),2))
sh(f'''ffmpeg -v error -y -i {W}/voice.wav -i {W}/mu.wav -i {W}/fx.wav -filter_complex "[0]aecho=0.9:0.5:28:0.10,pan=stereo|c0=c0|c1=c0,asplit[v][s];[1]aecho=0.9:0.6:60|90:0.18|0.12,pan=stereo|c0=c0|c1=c0[m];[m][s]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=350[md];[2]pan=stereo|c0=c0|c1=c0[f];[v][md][f]amix=inputs=3:normalize=0,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.5:LRA=11,volume=2.6dB,alimiter=limit=0.82:attack=4:release=60:level=false[o]" -map "[o]" -ar 48000 {W}/mix.wav''')
