import sys,json,subprocess,wave,numpy as np
S="/tmp/claude-0/s/856850478583/scratchpad";R="/home/user/hassan-video-editor-setup";W=R+"/work/school-long";P=R+"/projects/bold-cinema/school-long"
sys.path.insert(0,S);from plan import A,B
real=json.dumps(A+B);open(W+"/segments.json","w").write(real)
subprocess.run(["python3",R+"/scripts/voice.py",S+"/main.mp4",W],check=True)
def rd(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)/32768
v=rd(W+"/voice_pro_full.wav")
subprocess.run(["ffmpeg","-v","error","-y","-ss","0.27","-i",S+"/second.mp4","-t","18.8","-ac","1","-ar","48000","-af","loudnorm=I=-15:TP=-1.5,aresample=48000,afade=t=in:d=0.1,afade=t=out:st=18.35:d=0.45",S+"/school.wav"],check=True)
sc=rd(S+"/school.wav")
def cut(sg):
    o=[]
    for s,e in sg:
        n=round((e-s)*30)*1600;x=v[int(s*48000):int(s*48000)+n].copy();x=np.pad(x,(0,n-len(x)));x[:720]*=np.linspace(0,1,720);x[-960:]*=np.linspace(1,0,960);o.append(x)
    return np.concatenate(o)
a=cut(A);b=cut(B);n=564*1600;sc=np.pad(sc[:n],(0,max(0,n-len(sc))))
out=np.concatenate([a,sc,b]);w=wave.open(W+"/voice_pro.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes());w.close()
D=len(out)/48000
# virtual source: school clip at 1000 s, part B at +2000 s
SEG=A+[[1000,1018.8]]+[[s+2000,e+2000] for s,e in B]
js=[];t=0
for s,e in SEG: d=round((e-s)*30)/30;js.append([s,round(s+d,4),round(t,4)]);t+=d
open(P+"/public/map.js","w").write("window.SEG="+json.dumps(js)+";window.DUR="+str(round(D,3))+";\n")
C=[(15.65,20.31,"Whenever we talk to people, they ask us the same question:"),(20.74,27.66,"What's in your [books] that we should prefer you over the whole market?"),(28.11,32.84,"We say: okay, but listen to me for [one] [minute]."),(33.48,36.71,"Don't you want your [pre-primary] school"),(37.45,39.92,"to be like [this] [school]?"),
(1000,1005,"When every page of the book starts talking to the child, learning is never a burden."),(1005.1,1011.7,"With this beautiful thought, we bring the digital version of your child's textbooks:"),(1011.8,1013.2,"[interactive] [learning] [apps]"),(1013.3,1018.1,"that make every lesson livelier, more interesting and easier.")]
Bc=[(46.99,50.5,"I know, now you'll say: what was this tablet?"),(50.5,54.3,"That was a promotional video. But [wait]."),(54.5,58.8,"We're telling you: the people using [MSchool] [Pakistan]"),(58.8,63.3,"and [MKids], our new application,"),(63.4,66.5,"have already brought these changes in their [admissions]."),(66.8,70.8,"They've made their classrooms [interactive]."),(70.9,74.95,"They teach the children through [tablets]."),
(75.8,80.8,"And you still ask us the same question: what's in your books?"),(80.8,85.45,"It's not just books. Along with our [books],"),(85.97,88.5,"we provide the [app] of the same book."),(88.8,92.45,"Where you teach the child [A] [for] [Apple],"),(92.95,97.4,"the app turns that same page into an [interactive] [game]."),(97.65,100.95,"The same A: sometimes you're [matching] it,"),(101.46,104.3,"sometimes you're playing its [sound],"),(104.4,107.6,"sometimes you're building [phonics]."),(107.7,110.75,"And there are more offers: [MSchool] [Pakistan],"),
(111.74,112.57,"[MKids],"),(113.19,114.14,"[Attendance],"),(114.68,117.3,"and MStudent, all [free] [of] [cost]."),(117.4,120.1,"And the books are [35%] [off]."),(125.67,126.95,"The last date is"),(127.73,129.06,"[1st] [February]."),(129.54,133.5,"We're onboarding [5] [new] [schools]"),(133.8,137.8,"so we can build their system this month."),(137.9,140.45,"If you're interested, comment [Bundle]."),(140.8,144.1,"My team and I will talk to you on [WhatsApp]."),(144.71,149.8,"Thank you very much. Take care, see you in the next video, InshaAllah.")]
C+=[(s+2000,e+2000,x) for s,e,x in Bc]
V=S+"/virt";import os;os.makedirs(V,exist_ok=True)
json.dump([[a_,b_] for a_,b_,_ in js],open(V+"/segments.json","w"))
json.dump([{"i":i,"start":s,"end":e,"text":""} for i,(s,e,_) in enumerate(C)],open(V+"/chunks.json","w"))
json.dump({str(i):x for i,(_,_,x) in enumerate(C)},open(P+"/captions.json","w"),indent=1,ensure_ascii=False);open(P+"/hide.json","w").write("[]")
print(subprocess.run(["python3",R+"/scripts/captions.py",V,P],capture_output=True,text=True).stdout.splitlines()[0]);print("dur",D)
# music: silent under the school clip, which has its own
subprocess.run(["python3","-I",R+"/scripts/music.py",W+"/music.wav",str(D)],check=True)
t0,t1=js[5][2],js[6][2]
subprocess.run(["ffmpeg","-v","error","-y","-i",W+"/music.wav","-af",f"volume='if(lt(t,{t0-.4}),1,if(lt(t,{t0}),({t0}-t)/.4,if(lt(t,{t1-.2}),0,min(1,(t-{t1-.2})/.8))))':eval=frame",S+"/m.wav"],check=True);os.replace(S+"/m.wav",W+"/music.wav");print("school",t0,t1)
