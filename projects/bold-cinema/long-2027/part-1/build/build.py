# MSchool "parents" video: builds voice, captions, SFX and both HyperFrames projects (16:9 + 9:16)
import sys,os,json,wave,subprocess,shutil,numpy as np
from PIL import Image
S=os.path.dirname(os.path.abspath(__file__));R="/home/user/hassan-video-editor-setup";sys.path.insert(0,S);from plan import SEG
PH=R+"/projects/bold-cinema/long-2027/part-1";PV=None;W=R+"/work/long2027/p1";WV=None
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
C=[(.52,2.76,"In [2026],"),(3.13,5.3,"I bought a course for [20,000] [rupees]."),(6.21,9.64,"I thought: if I buy this [course],"),(9.89,13.99,"then literally my [life] will [change]."),
(14.44,18.85,"I'll earn [money], my business will be [stable]."),(18.85,23.4,"I was dreaming of becoming a [crorepati] in [one] [month]."),(24.64,25.4,"But [wait]."),(26.82,28.68,"I [realised] one thing"),(29.36,31.56,"after spending those [20,000] rupees:"),
(32.2,36.16,"whichever [instructor] in the world you learn from,"),(36.53,40.45,"even the one [closest] to your [heart],"),(41.46,44.68,"they are [not] gonna [change] you,"),(45.57,46.52,"[unless]..."),(47.45,51.02,"you want to change [yourself]."),(52.95,54.14,"That lesson cost [20,000].")]
c=sorted((T(a),round(T(a)+min(b,next(e for s,e,_ in M if s<=a<=e) if False else b)-a,3),x) for a,b,x in C)
c=[(a,min(b,D),x) for a,b,x in c]
# fix ends that cross a cut
c=[(a,(c[i+1][0] if i+1<len(c) and b>c[i+1][0] else b),x) for i,(a,b,x) in enumerate(c)]
# (text, colour, size 16:9, size 9:16), word times, out
K=[([("I bought a","w",110,0),("20,000","y",270,0),("Rupee course","w",118,0)],[-1,-1,-1],5.4),
([("It will","w",110,0),("Change my","w",118,0),("Life","y",280,0)],[10.0,11.3,12.6],14.1),
([("But","w",130,0),("Wait","o",290,0)],[24.64,24.95],28.8),
([("20,000","y",250,0),("Spent","o",210,0)],[29.5,30.8],31.7),
([("Any","w",130,0),("Instructor","s",150,0)],[33.4,34.3],36.3),
([("Even your","w",118,0),("Favourite","s",165,0)],[37.0,38.9],40.58),
([("They won't","w",140,0),("Change you","o",152,0)],[41.5,43.0],46.6),
([("Unless you","w",118,0),("Change","g",215,0),("Yourself","g",175,0)],[47.5,49.0,49.9],51.15),
([("My lesson","w",118,0),("20,000 Rs","y",180,0)],[52.95,53.4],999)]
stk=[];fx=[[0.02,"whoosh",.7],[.05,"hit",.5]]
for L,ts,out in K:
    tt=[0 if x<0 else T(x) for x in ts];stk.append([tt,D+1 if out==999 else T(out-.02)])
    for i,(x,l) in enumerate(zip(tt,L)):
        if x>0:fx.append([round(x,2),"tick" if l[1]=="T" else "hit" if l[2]>=160 else "pop",.6 if l[2]>=160 else .4])
A_IN,A_OUT=14.5,23.45
for a,n,g in [(3.15,"coin",.55),(12.6,"ding",.45),(14.5,"zoom_in",.7),(16.4,"tick",.4),(18.9,"riser",.5),(20.6,"coin",.6),(24.64,"boom",.8),(30.8,"buzz",.35),(34.3,"whip",.45),(38.9,"whip",.45),(43.0,"boom",.5),(49.0,"ding",.5),(53.4,"coin",.5)]:fx.append([T(a),n,g])
fx.sort()
base=open(R+"/projects/bold-cinema/school-long/public/index.html").read()
TK='<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="#4be08a"/><path d="M6.5 12.5l3.8 3.8 7.2-8" fill="none" stroke="#06281a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def html(V):
    cid="long2027p1";WW,HH=(1080,1920) if V else (1920,1080)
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
#shade{position:absolute;left:0;right:0;bottom:0;height:330px;background:linear-gradient(transparent,rgba(3,8,10,.86) 70%)}
#lshade{position:absolute;left:0;top:0;bottom:0;width:1150px;background:linear-gradient(90deg,rgba(3,10,12,.74),rgba(3,10,12,.52) 52%,rgba(3,10,12,0));opacity:0}
.stack{left:90px;top:372px;height:540px;align-items:flex-start}
#caps{left:0;right:0;top:962px;height:80px}.cap-in{font-size:52px}
#app{left:90px;top:330px;width:660px}'''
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
#app{{background:#0d2024f2;border:3px solid #37e0c8;border-radius:34px;opacity:0;font-weight:800;box-shadow:0 24px 60px rgba(0,0,0,.5);overflow:hidden}}#app .bar{{background:#37e0c8;color:#07201e;line-height:1;font-weight:900;padding:20px 30px 14px;font-size:44px}}#app svg{{width:100%;height:auto;margin:14px 0 0;display:block}}.tg{{position:absolute;background:#fff;color:#0d2024;border-radius:14px;padding:13px 20px 7px;font-weight:900;font-size:38px;line-height:1;white-space:nowrap;opacity:0}}#g1{{left:96px;top:270px}}#g2{{left:170px;top:196px}}#g3{{left:236px;top:112px;background:#ffe11a;font-size:50px}}
{layout}
</style></head><body>
<div id="root" data-composition-id="{cid}" data-start="0" data-duration="{D}" data-fps="30" data-width="{WW}" data-height="{HH}">
<div id="win">{vid}<div id="shade"></div></div>
{'<div id="panel"></div><div id="edge"></div><div id="badge">MSchool<span>PAKISTAN</span></div>' if V else '<div id="lshade"></div>'}
{st}<div id="app"><div class="bar">My 1-month dream</div><svg id="gr" viewBox="0 0 640 330"><path d="M40 20V290H610" stroke="#3b5a57" stroke-width="5" fill="none"/><path id="ln" d="M44 280C150 272 230 250 320 205S470 110 590 34" stroke="#ffe11a" stroke-width="13" fill="none" stroke-linecap="round"/><path id="ar" d="M590 34l-46 6m46-6l-14 45" stroke="#ffe11a" stroke-width="13" fill="none" stroke-linecap="round"/></svg><div class="tg" id="g1">Money</div><div class="tg" id="g2">Stable business</div><div class="tg" id="g3">Crorepati!</div></div>
<div id="flash"></div><div id="caps"></div>
<script src="vendor/gsap.min.js"></script><script src="captions.js"></script>
<script>(function(){{
const V={str(V).lower()},D={D},tl=gsap.timeline({{paused:true}}),q=s=>document.querySelector(s),qa=s=>Array.from(document.querySelectorAll(s));
const K={json.dumps(stk)},CUTS={json.dumps([round(m[2],3) for m in M[1:]])};
gsap.set("#video-wrap",{{transformOrigin:"1180px 260px"}});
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
ev.push([A0,1.03]);ev.push([{T(18.9)},1.06]);ev.push([{T(20.6)},1.10]);ev.push([A1,1]);
ev.sort((a,b)=>a[0]-b[0]);ev.forEach(([t,s],i)=>{{cam(t,s);const n=i+1<ev.length?ev[i+1][0]:D;drift(t+.2,Math.min(n-.02,t+7),s+.02)}});
// the dream graph draws itself while he lists the dream
tl.fromTo("#app",{{opacity:0,scale:.8,y:60}},{{opacity:1,scale:1,y:0,duration:.45,ease:"expo.out"}},A0);
const P=q("#ln"),PL=P.getTotalLength();gsap.set(P,{{strokeDasharray:PL+" "+(PL+60),strokeDashoffset:PL+20,opacity:0}});tl.set(P,{{opacity:1}},A0+.45);gsap.set("#ar",{{opacity:0}});tl.to(P,{{strokeDashoffset:0,duration:{T(20.8)}-A0-.4,ease:"power2.in"}},A0+.4);tl.to("#ar",{{opacity:1,duration:.1}},{T(20.75)});
[["#g1",{T(15.3)}],["#g2",{T(17.3)}],["#g3",{T(20.7)}]].forEach(([e,t])=>tl.fromTo(e,{{opacity:0,scale:.4}},{{opacity:1,scale:1,duration:.4,ease:"back.out(1.9)"}},t));
tl.to("#app",{{opacity:0,scale:.9,duration:.22,ease:"power2.in"}},A1);
if(!V){{tl.to("#lshade",{{opacity:1,duration:.3}},A0);tl.to("#lshade",{{opacity:0,duration:.05}},A1+.6*0+.01);tl.to("#lshade",{{opacity:1,duration:.05}},A1+.07);}}
flash({T(24.64)},.6);flash({T(49.0)},.35);shake({T(24.95)},14);shake({T(43.0)},9);
if(V){{ // no text up: the logo grows into the empty panel
  const busy=K.map(([ts,o])=>[ts[0],o]);busy.push([A0,A1+.2]);busy.sort((a,b)=>a[0]-b[0]);
  busy.forEach(([,o],i)=>{{const n=i+1<busy.length?busy[i+1][0]:D;if(n-o>.9){{tl.to("#badge",{{scale:1.7,y:250,duration:.4,ease:"back.out(1.4)"}},o+.1);tl.to("#badge",{{scale:1,y:0,duration:.22,ease:"power3.in"}},n-.26)}}}})}}
const COLS=["y","s","o","g"],host=q("#caps");
window.CAPS.forEach(([t0,t1,ws])=>{{const w=document.createElement("div"),n=document.createElement("div");w.className="cap";n.className="cap-in";
  ws.forEach(([x,c])=>{{const s=document.createElement("span");s.textContent=x;if(c>=0)s.className=COLS[c];n.appendChild(s)}});w.appendChild(n);host.appendChild(w);
  tl.fromTo(w,{{opacity:0,y:16}},{{opacity:1,y:0,duration:.16,ease:"power3.out"}},t0);tl.to(w,{{opacity:0,duration:.08}},Math.max(t0+.2,t1-.06))}});
window.__timelines=window.__timelines||{{}};window.__timelines["{cid}"]=tl}})();</script>
</div></body></html>'''
for V,P,WK in((False,PH,W),):
    os.makedirs(P+"/public",exist_ok=True);os.makedirs(WK,exist_ok=True)
    for d in("fonts","vendor"):shutil.copytree(R+"/shared/"+d,P+"/public/"+d,dirs_exist_ok=True)
    if not V:open(P+"/wide","w").close()
    ww=wave.open(WK+"/voice_pro.wav","wb");ww.setnchannels(1);ww.setsampwidth(2);ww.setframerate(48000);ww.writeframes((np.clip(o,-1,1)*32767).astype(np.int16).tobytes());ww.close()
    json.dump(fx,open(P+"/sfx_events.json","w"));json.dump({str(i):x for i,(_,_,x) in enumerate(c)},open(P+"/captions.json","w"),indent=1);open(P+"/hide.json","w").write("[]")
    vt=S+"/virt";os.makedirs(vt,exist_ok=True);json.dump([[0,D]],open(vt+"/segments.json","w"));json.dump([{"i":i,"start":a,"end":b,"text":""} for i,(a,b,_) in enumerate(c)],open(vt+"/chunks.json","w"))
    print(subprocess.run(["python3",R+"/scripts/captions.py",vt,P],capture_output=True,text=True,check=True).stdout.splitlines()[0])
    open(P+"/public/index.html","w").write(html(V))
print("dur",D,"turn",T(24.64))
