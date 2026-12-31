# MSchool "parents" video: builds voice, captions, SFX and both HyperFrames projects (16:9 + 9:16)
import sys,os,json,wave,subprocess,shutil,numpy as np
from PIL import Image
S=os.path.dirname(os.path.abspath(__file__));R="/home/user/hassan-video-editor-setup";sys.path.insert(0,S);from plan import SEG
PH=R+"/projects/bold-cinema/school-bundle";PV=PH+"-vertical";W=R+"/work/dec30";WV=R+"/work/dec30-vertical"
M=[];t=0
for s,n in SEG:M.append((s,s+n/30,t));t+=n/30
D=round(t,3)
def T(x):
    if x>1000:  # +1000 = second use of a source time (the full line at the end)
        x-=1000;return round(next(o+x-a for a,b,o in reversed(M) if a<=x<=b),3)
    for a,b,o in M:
        if a<=x<=b:return round(o+x-a,3)
    c=[(a-x,o) for a,b,o in M if a>x];return round(min(c)[1],3) if c else D
# voice
w=wave.open(W+"/voice_pro_full.wav");v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
o=[]
for s,n in SEG:
    x=v[int(s*48000):int(s*48000)+n*1600].copy();x=np.pad(x,(0,n*1600-len(x)));x[:480]*=np.linspace(0,1,480);x[-720:]*=np.linspace(1,0,720);o.append(x)
o=np.concatenate(o)
C=[(97.94,100.43,"So who will get this [bundle]?"),(101.02,104.83,"Schools with a strength below [500]."),(106.4,108.58,"And that too, [free] [of] [cost]."),
(3.95,6.71,"If you're a [small] [school] owner"),(6.99,9.21,"with 200 or [300] students,"),(9.98,13.08,"or close to [400], and you want to [grow],"),(13.36,16.1,"but you're thinking and feel [stuck]:"),(16.66,18.88,"what should we do"),(19.21,22.22,"to [empower] ourselves,"),(22.49,25.2,"build a [system] in our schools"),(25.2,28.18,"and reach a [prominent] position?"),(29.03,30.35,"Then this video is for [you]."),
(30.76,32.36,"[MSchool] [Pakistan],"),(32.81,36.82,"in 2027, for [5] schools like these,"),(37.53,38.55,"will [empower] them"),(39.07,41.61,"by giving them [all] its systems:"),(41.87,44.73,"the [School] [Management] System"),(45.04,46.2,"of MSchool Pakistan,"),(46.2,48.44,"along with a [parent] [app],"),(49.04,51.66,"then [interactive] versions of the books."),(51.98,57.3,"The software installs on the [parents'] mobile phones,"),(57.3,63.08,"so they can teach their children the [same] [books] on their phone."),(63.7,65.0,"And third and fourth,"),(65.0,69.33,"they'll also give you the [attendance] system,"),(69.69,73.82,"and make you part of a [group] where school owners"),(74.08,76.85,"are already using our [systems]"),(77.08,80.38,"and [growing] themselves."),
(81.84,84.6,"They have [grown], and today, Alhamdulillah,"),(84.6,88.4,"they hold such a [position] in the market"),(88.65,92.44,"that if their [name] isn't mentioned in their area,"),(92.69,95.63,"I think [education] there is incomplete."),
(1105.25,1108.6,"So if you want it, and that too [free] [of] [cost],"),(109.17,110.91,"then write [Bundle] now."),(111.2,112.73,"My team and I"),(113.49,116.75,"will talk to you on [Messenger] later on,"),(116.97,118.4,"about [what] to do next.")]
c=sorted((T(a),round(T(a)+min(b,next(e for s,e,_ in M if s<=a<=e) if False else b)-a,3),x) for a,b,x in C)
c=[(a,min(b,D),x) for a,b,x in c]
# fix ends that cross a cut
c=[(a,(c[i+1][0] if i+1<len(c) and b>c[i+1][0] else b),x) for i,(a,b,x) in enumerate(c)]
# (text, colour, size 16:9, size 9:16), word times, out
K=[([("Who gets","w",140,135),("This","w",120,120),("Bundle?","y",190,200)],[-1,-1,-1],100.5),
([("Schools","w",130,140),("Under","w",120,120),("500","y",290,250)],[101.1,103.1,103.7],104.9),
([("Free","g",290,300),("Of cost","w",150,150)],[107.2,107.9],108.66),
([("Small","y",190,210),("School?","w",170,180)],[4.6,5.4],6.78),
([("200, 300","w",170,170),("400","y",230,230),("Students","w",120,130)],[7.2,10.4,10.9],11.9),
([("Want to grow","w",100,120),("But stuck?","o",140,160)],[12.0,14.6],16.18),
([("Build a","w",120,130),("System","y",210,220)],[22.8,23.9],25.6),
([("This is","w",120,130),("For you","y",190,210)],[29.1,29.6],30.4),
([("In 2027","w",130,140),("5 schools","y",160,170)],[33.2,35.0],37.4),
([("All our","w",130,140),("Systems","y",190,205)],[39.3,40.2],41.66),
([("1","y",190,180),("School","w",140,150),("Management","w",124,136)],[41.9,42.3,43.0],46.1),
([("2","y",190,180),("Parent","w",160,170),("App","s",200,190)],[46.3,46.9,47.5],48.95),
([("3","y",190,180),("Interactive","w",128,150),("Books","s",190,180)],[49.1,49.9,51.0],54.6),
([("4","y",190,180),("Attendance","w",130,150),("System","s",150,160)],[65.1,66.4,68.0],69.4),
([("5","y",190,180),("School owners","w",92,112),("Group","s",210,205)],[70.0,71.4,72.4],74.6),
([("Management","T",80,80),("Parent app","T",80,80),("Books","T",80,80),("Attendance","T",80,80),("Group","T",80,80)],[75.0,75.5,76.0,76.5,77.1],80.4),
([("They","w",120,130),("Have grown","g",136,146)],[82.0,82.8],84.6),
([("Position","w",140,150),("In the","w",110,120),("Market","y",200,215)],[85.4,86.6,87.2],89.15),
([("Education","s",138,165),("Incomplete","o",130,155),("Without them","w",92,108)],[92.8,94.4,95.0],95.7),
([("Free","g",290,300),("Of cost","w",150,150)],[1107.2,1107.9],1108.88),
([("Write","w",140,150),("\"Bundle\"","y",185,215),("We'll contact you","g",76,96)],[109.3,110.1,113.6],999)]
stk=[];fx=[[0.02,"whoosh",.7],[.05,"hit",.5]]
for L,ts,out in K:
    tt=[0 if x<0 else T(x) for x in ts];stk.append([tt,D+1 if out==999 else T(out-.02)])
    for i,(x,l) in enumerate(zip(tt,L)):
        if x>0:fx.append([round(x,2),"tick" if l[1]=="T" else "hit" if l[2]>=160 else "pop",.6 if l[2]>=160 else .4])
A_IN,A_OUT=54.9,63.1
for a,n,g in [(103.7,"boom",.7),(107.2,"coin",.6),(14.6,"buzz",.35),(23.9,"ding",.4),(35.0,"boom",.6),(40.2,"riser",.4),(41.9,"whip",.5),(46.3,"whip",.5),(49.1,"whip",.5),(54.9,"zoom_in",.8),(57.6,"pop",.5),(59.4,"ding",.5),(60.8,"tick",.5),(62.0,"tick",.5),(63.05,"whoosh",.5),(65.1,"whip",.5),(70.0,"whip",.5),(82.8,"ding",.5),(87.2,"boom",.55),(110.1,"boom",.7),(113.6,"ding",.5)]:fx.append([T(a),n,g])
fx.sort()
# logo cut from Hassan's own background
im=np.asarray(Image.open(R+"/shared/backgrounds/mschool-room-tall.png").crop((345,50,730,285))).astype(float)
al=np.clip((im[...,2]-im[...,0]-25)/60,0,1);inner=im.copy();Image.fromarray(np.dstack([inner,al*255]).astype(np.uint8)).resize((1155,705),3).save(R+"/shared/backgrounds/mschool-logo.png")
base=open(R+"/projects/bold-cinema/school-long/public/index.html").read()
TK='<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="#4be08a"/><path d="M6.5 12.5l3.8 3.8 7.2-8" fill="none" stroke="#06281a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def html(V):
    cid="schoolbundlev" if V else "schoolbundle";WW,HH=(1080,1920) if V else (1920,1080)
    st="".join(f'<div class="stack" id="K{i}">'+"".join(f'<div class="ln {"w tick" if c_=="T" else c_}" style="font-size:{(sv if V else round(sh*.8))}px">{TK+"<span>"+x+"</span>" if c_=="T" else x}</div>' for x,c_,sh,sv in L)+"</div>\n" for i,(L,_,_) in enumerate(K))
    vid='<div id="cam"><div id="video-wrap"><video id="bg-video" class="clip" src="input-video.mp4" muted playsinline data-start="0" data-duration="%s" data-track-index="1"></video>%s</div></div>'%(D,"")
    layout='''#win{position:absolute;left:0;top:860px;width:1080px;height:1060px;overflow:hidden}
#panel{position:absolute;left:0;right:0;top:0;height:860px;background:radial-gradient(ellipse 75% 70% at 50% 34%,#2350b4,rgba(20,42,98,0) 75%),repeating-linear-gradient(90deg,#142044 0 92px,#0a1230 92px 96px)}
#edge{position:absolute;left:0;right:0;top:857px;height:6px;background:#6da0ff;box-shadow:0 0 26px 5px rgba(80,140,255,.85)}
#badge{position:absolute;left:0;right:0;top:112px;text-align:center;font-family:"Outfit";font-weight:800;font-size:70px;letter-spacing:-2px;line-height:1;text-shadow:0 0 30px rgba(90,150,255,.95),0 0 70px rgba(60,120,255,.8)}#badge span{display:block;margin-top:10px;font-weight:600;font-size:30px;letter-spacing:10px;text-indent:10px;color:#bcd3ff}
.stack{left:0;right:0;top:272px;height:564px;align-items:center}.tick{width:600px}
#shade{position:absolute;left:0;right:0;bottom:0;height:640px;background:linear-gradient(transparent,rgba(3,7,20,.85) 62%)}
#caps{left:0;right:0;top:1530px;height:90px}.cap-in{font-size:64px}
#app{left:190px;top:276px;width:700px}#app .bar{font-size:36px;padding:14px 0 10px}#app .big{font-size:230px}#app .apple{width:190px;height:210px}#app .pg{padding:16px 0 0}#app .wd{font-size:58px;padding:8px 0 16px}#app .bt{padding:20px 28px}#app .bt b{font-size:42px;padding:18px 0 12px}''' if V else '''#win{position:absolute;inset:0}
#shade{position:absolute;left:0;right:0;bottom:0;height:330px;background:linear-gradient(transparent,rgba(3,7,20,.86) 70%)}
#lshade{position:absolute;left:0;top:0;bottom:0;width:1150px;background:linear-gradient(90deg,rgba(4,9,26,.14),rgba(4,9,26,.1) 55%,rgba(6,14,44,0));opacity:0}
.stack{left:90px;top:372px;height:540px;align-items:flex-start}
#caps{left:0;right:0;top:962px;height:80px}.cap-in{font-size:52px}
#app{left:90px;top:410px;width:600px}#app .bar{font-size:34px;padding:14px 0 10px}#app .big{font-size:190px}#app .apple{width:158px;height:174px}#app .pg{padding:16px 0 0}#app .wd{font-size:56px;padding:8px 0 16px}#app .bt{padding:20px 26px}#app .bt b{font-size:40px;padding:18px 0 12px}'''
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8" /><style>
@font-face{{font-family:"Spartan";src:url("fonts/LeagueSpartan-800.woff2") format("woff2");font-weight:800;font-display:block}}
@font-face{{font-family:"Spartan";src:url("fonts/LeagueSpartan-900.woff2") format("woff2");font-weight:900;font-display:block}}
@font-face{{font-family:"Outfit";src:url("fonts/Outfit.ttf") format("truetype");font-weight:100 900;font-display:block}}
*{{box-sizing:border-box;margin:0}}html,body{{width:100%;height:100%;overflow:hidden;background:#000;font-family:"Spartan",sans-serif}}
#root{{position:relative;width:100%;height:100%;overflow:hidden;background:#000;color:#fff}}
#cam,#video-wrap{{position:absolute;inset:0}}video{{width:100%;height:100%;object-fit:cover;display:block}}
.stack,#caps,#app{{position:absolute}}.stack{{display:flex;flex-direction:column;justify-content:center}}
.ln{{font-weight:900;text-transform:uppercase;line-height:.9;letter-spacing:-2px;white-space:nowrap;padding-top:.09em;opacity:0;text-shadow:0 6px 0 rgba(0,0,0,.2),0 10px 34px rgba(0,0,0,.55)}}
.w{{color:#fff}}.y{{color:#ffe11a}}.o{{color:#ff9f1c}}.s{{color:#5bc8f5}}.g{{color:#4be08a}}
.tick{{display:flex;align-items:center;gap:26px}}svg{{width:.78em;height:.78em;flex:none;margin-top:-.12em}}
#flash{{position:absolute;inset:0;background:#fff;opacity:0}}
.cap{{position:absolute;left:0;right:0;top:0;text-align:center;opacity:0}}
.cap-in{{display:inline-block;font-weight:800;line-height:1;text-transform:uppercase;white-space:nowrap;text-shadow:0 4px 0 rgba(0,0,0,.35),0 4px 22px rgba(0,0,0,.9)}}.cap-in span{{display:inline-block;margin:0 7px}}
#app{{background:#0f1d4a;border:3px solid #4a78e8;border-radius:34px;opacity:0;font-weight:800;box-shadow:0 24px 60px rgba(0,0,0,.45)}}
#app{{overflow:hidden;text-align:center}}#app .bar{{background:#2b59d6;color:#fff;line-height:1.1}}#app .pg{{background:#fff;display:flex;align-items:center;justify-content:center;gap:50px}}#app .big{{color:#2b59d6;font-weight:900;line-height:1;padding-top:.12em}}#app .apple{{margin:0}}#app .wd{{background:#fff;color:#12235c;font-weight:900;line-height:1.1}}#app .bt{{display:flex;gap:24px}}#app .bt b{{flex:1;background:#ffe11a;color:#12235c;border-radius:18px;font-weight:900;line-height:1.1}}#app .bt b+b{{background:#4be08a}}
{layout}
</style></head><body>
<div id="root" data-composition-id="{cid}" data-start="0" data-duration="{D}" data-fps="30" data-width="{WW}" data-height="{HH}">
<div id="win">{vid}<div id="shade"></div></div>
{'<div id="panel"></div><div id="edge"></div><div id="badge">MSchool<span>PAKISTAN</span></div>' if V else '<div id="lshade"></div>'}
{st}<div id="app"><div class="bar">Parent's phone</div><div class="pg"><div class="big">A</div><svg class="apple" viewBox="0 0 100 110"><path d="M50 30C38 18 10 24 10 56c0 28 20 48 32 48 4 0 5-2 8-2s4 2 8 2c12 0 32-20 32-48C90 24 62 18 50 30z" fill="#e8383f"/><path d="M50 30C49 18 52 10 58 5" stroke="#6b4226" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M56 17c8-12 22-11 27-8-4 9-16 14-27 8z" fill="#3fae5a"/></svg></div><div class="wd">A for Apple</div><div class="bt"><b>Listen</b><b>Play</b></div></div>
<div id="flash"></div><div id="caps"></div>
<script src="vendor/gsap.min.js"></script><script src="captions.js"></script>
<script>(function(){{
const V={str(V).lower()},D={D},tl=gsap.timeline({{paused:true}}),q=s=>document.querySelector(s),qa=s=>Array.from(document.querySelectorAll(s));
const K={json.dumps(stk)},CUTS={json.dumps([round(m[2],3) for m in M[1:]])};
gsap.set("#video-wrap",{{transformOrigin:V?"540px 0px":"500px 0px"}});
const cam=(t,s)=>tl.to("#video-wrap",{{scale:s,duration:.16,ease:"power4.out"}},t),drift=(a,b,s)=>{{if(b-a>.3)tl.to("#video-wrap",{{scale:s,duration:b-a,ease:"none"}},a)}};
const shake=(t,a)=>tl.to("#cam",{{keyframes:[{{x:-a,duration:.04}},{{x:a,duration:.05}},{{x:-a/2,duration:.05}},{{x:0,duration:.05}}]}},t);
const flash=(t,o)=>tl.fromTo("#flash",{{opacity:o}},{{opacity:0,duration:.4,ease:"power2.out",immediateRender:false}},t);
const org=V?"50% 50%":"0% 50%";
// camera: punch in on every stack line, push slowly between them, reset after each stack
const ev=[[0,V?1.08:1.11]];
K.forEach(([ts,out],i)=>{{const L=qa("#K"+i+" .ln");
  L.forEach((e,j)=>{{gsap.set(e,{{transformOrigin:org}});if(ts[j]===0)tl.set(e,{{opacity:1}},0);
    tl.fromTo(e,ts[j]===0?{{opacity:1,y:0,scale:1.18}}:{{opacity:0,y:60,scale:1.25,filter:"blur(12px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:.34,ease:"expo.out"}},ts[j]);
    ev.push([ts[j]||.01,(V?1.0:1.02)+.03*(j+1)])}});
  tl.to(L,{{opacity:0,y:V?-30:0,x:V?0:-50,duration:.18,ease:"power2.in"}},out);ev.push([out+.05,1]);
  if(!V){{const p=i&&ts[0]-K[i-1][1]<.6,n=i+1<K.length&&K[i+1][0][0]-out<.6;if(ts[0]===0)tl.set("#lshade",{{opacity:1}},0);else if(!p)tl.to("#lshade",{{opacity:1,duration:.28}},ts[0]-.1);if(!n)tl.to("#lshade",{{opacity:0,duration:.25}},out)}}
}});
const A0={T(A_IN)},A1={T(A_OUT)-.05};
ev.push([A0,1.03]);ev.push([{T(59.4)},1.06]);ev.push([{T(61.0)},1.09]);ev.push([A1,1]);
ev.sort((a,b)=>a[0]-b[0]);ev.forEach(([t,s],i)=>{{cam(t,s);const n=i+1<ev.length?ev[i+1][0]:D;drift(t+.2,Math.min(n-.02,t+7),s+.02)}});
// the same book on the parent's phone
tl.fromTo("#app",{{opacity:0,scale:.8,y:60}},{{opacity:1,scale:1,y:0,duration:.45,ease:"expo.out"}},A0);
[["#app .big",{T(56.2)}],["#app .apple",{T(57.6)}],["#app .wd",{T(59.4)}]].forEach(([e,t])=>tl.fromTo(e,{{opacity:0,scale:.4}},{{opacity:1,scale:1,duration:.45,ease:"back.out(1.8)"}},t));
qa("#app .bt b").forEach((e,i)=>tl.to(e,{{keyframes:[{{scale:.88,duration:.1}},{{scale:1.06,duration:.14}},{{scale:1,duration:.12}}]}},[{T(60.8)},{T(62.0)}][i]));
tl.to("#app",{{opacity:0,scale:.9,duration:.22,ease:"power2.in"}},A1);
if(!V){{tl.to("#lshade",{{opacity:1,duration:.3}},A0);tl.to("#lshade",{{opacity:0,duration:.05}},A1+.6*0+.01);tl.to("#lshade",{{opacity:1,duration:.05}},A1+.07);}}
{"".join(f"flash({T(x)},{o_});" for x,o_ in ((103.7,.45),(3.9,.55),(35.0,.4),(41.9,.35),(110.1,.45)))}
{"".join(f"shake({T(x)},{a});" for x,a in ((103.7,14),(14.6,10),(87.2,10)))}
if(V){{ // no text up: the logo grows into the empty panel
  const busy=K.map(([ts,o])=>[ts[0],o]);busy.push([A0,A1+.2]);busy.sort((a,b)=>a[0]-b[0]);
  busy.forEach(([,o],i)=>{{const n=i+1<busy.length?busy[i+1][0]:D;if(n-o>.9){{tl.to("#badge",{{scale:1.7,y:250,duration:.4,ease:"back.out(1.4)"}},o+.1);tl.to("#badge",{{scale:1,y:0,duration:.22,ease:"power3.in"}},n-.26)}}}})}}
const COLS=["y","s","o","g"],host=q("#caps");
window.CAPS.forEach(([t0,t1,ws])=>{{const w=document.createElement("div"),n=document.createElement("div");w.className="cap";n.className="cap-in";
  ws.forEach(([x,c])=>{{const s=document.createElement("span");s.textContent=x;if(c>=0)s.className=COLS[c];n.appendChild(s)}});w.appendChild(n);host.appendChild(w);
  tl.fromTo(w,{{opacity:0,y:16}},{{opacity:1,y:0,duration:.16,ease:"power3.out"}},t0);tl.to(w,{{opacity:0,duration:.08}},Math.max(t0+.2,t1-.06))}});
window.__timelines=window.__timelines||{{}};window.__timelines["{cid}"]=tl}})();</script>
</div></body></html>'''
for V,P,WK in((False,PH,W),(True,PV,WV)):
    os.makedirs(P+"/public",exist_ok=True);os.makedirs(WK,exist_ok=True)
    for d in("fonts","vendor"):shutil.copytree(R+"/shared/"+d,P+"/public/"+d,dirs_exist_ok=True)
    if not V:open(P+"/wide","w").close()
    ww=wave.open(WK+"/voice_pro.wav","wb");ww.setnchannels(1);ww.setsampwidth(2);ww.setframerate(48000);ww.writeframes((np.clip(o,-1,1)*32767).astype(np.int16).tobytes());ww.close()
    json.dump(fx,open(P+"/sfx_events.json","w"));json.dump({str(i):x for i,(_,_,x) in enumerate(c)},open(P+"/captions.json","w"),indent=1);open(P+"/hide.json","w").write("[]")
    vt=S+"/virt";os.makedirs(vt,exist_ok=True);json.dump([[0,D]],open(vt+"/segments.json","w"));json.dump([{"i":i,"start":a,"end":b,"text":""} for i,(a,b,_) in enumerate(c)],open(vt+"/chunks.json","w"))
    print(subprocess.run(["python3",R+"/scripts/captions.py",vt,P],capture_output=True,text=True,check=True).stdout.splitlines()[0])
    open(P+"/public/index.html","w").write(html(V))
print("dur",D,[(k,T(x)) for k,x in dict(problem=4,five=33,s1=42,books=49.1,phone=55,att=65,group=70,proof=82,cta=109.2).items()])
