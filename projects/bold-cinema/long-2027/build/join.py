# joins the 8 finished parts: pictures as rendered, all voices, all sound cues, ONE piece of music under everything -> projects/.../full
import wave,json,os,subprocess,numpy as np
R="/home/user/hassan-video-editor-setup";B=R+"/projects/bold-cinema/long-2027";W=R+"/work/long2027/full";P=B+"/full";os.makedirs(W,exist_ok=True);os.makedirs(P,exist_ok=True)
vo=[];fx=[];t=0;lst="";ch=[]
for p in range(1,9):
    v=f"{B}/part-{p}/render_hf.mp4";n=int(subprocess.run(["ffprobe","-v","error","-select_streams","v","-count_packets","-show_entries","stream=nb_read_packets","-of","csv=p=0",v],capture_output=True,text=True).stdout.strip().strip(","));d=n/30
    w=wave.open(f"{R}/work/long2027/{'p1' if p==1 else 'ed'+str(p)}/voice_pro.wav");assert w.getframerate()==48000 and w.getnchannels()==1
    x=np.frombuffer(w.readframes(w.getnframes()),np.int16);k=n*1600;vo.append(np.pad(x[:k],(0,max(0,k-len(x)))))
    for a,nm,g in json.load(open(f"{B}/part-{p}/sfx_events.json")):fx.append([round(a+t,2),nm,g])
    lst+=f"file '{v}'\n";ch.append((p,round(t,1),n));t+=d
w=wave.open(W+"/voice_pro.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes(np.concatenate(vo).tobytes());w.close()
json.dump(sorted(fx),open(P+"/sfx_events.json","w"));open(W+"/list.txt","w").write(lst);json.dump(ch,open(P+"/chapters.json","w"));print("length",round(t,2),[(a,f"{int(b//60)}:{int(b%60):02d}") for a,b,_ in ch])
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",W+"/list.txt","-c","copy",P+"/render_hf.mp4"],check=True)
