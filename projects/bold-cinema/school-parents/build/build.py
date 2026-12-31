# MSchool "parents" video: builds voice, captions, SFX and both HyperFrames projects (16:9 + 9:16)
import sys,os,json,wave,subprocess,shutil,numpy as np
from PIL import Image
S=os.path.dirname(os.path.abspath(__file__));R="/home/user/hassan-video-editor-setup";sys.path.insert(0,S);from plan import SEG
PH=R+"/projects/bold-cinema/school-parents";PV=PH+"-vertical";W=R+"/work/dec31";WV=R+"/work/dec31-vertical"
M=[];t=0
for s,n in SEG:M.append((s,s+n/30,t));t+=n/30
D=round(t,3)
def T(x):
    for a,b,o in M:
        if a<=x<=b:return round(o+x-a,3)
    c=[(a-x,o) for a,b,o in M if a>x];return round(min(c)[1],3) if c else D
# voice
w=wave.open(W+"/voice_pro_full.wav");v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
o=[]
for s,n in SEG:
    x=v[int(s*48000):int(s*48000)+n*1600].copy();x=np.pad(x,(0,n*1600-len(x)));x[:480]*=np.linspace(0,1,480);x[-720:]*=np.linspace(1,0,720);o.append(x)
o=np.concatenate(o)
C=[(44.2,46.05,"Think about it [honestly]:"),(46.46,49.3,"[200], 300, 400, [500] children..."),(49.3,52.56,"how many do you know [everything] about?"),(52.85,54.16,"It's quite [impossible]."),
(20.96,22.35,"And if your school has"),(22.98,26.88,"[200], 300 or 400 children,"),(27.13,28.21,"this video is for [you]."),(28.61,31.29,"When a [parent] comes to you,"),(31.64,35.93,"they always expect the school [owner]"),(36.78,39.43,"to tell them [everything] about their child."),
(55.0,57.8,"I asked one of our [clients]:"),(57.8,61.15,"in our app, what's the most [unique]"),(61.64,63.33,"thing for you?"),(63.67,65.04,"He told me:"),(65.55,69.48,"when parents come with [expectations],"),(69.92,72.24,"I simply use my [mobile]."),(72.89,76.68,"I take out my [phone] and scroll,"),(76.97,81.2,"type the child's [name] or [roll] [number],"),(81.2,85.37,"and I know [everything] about that child."),(85.65,86.54,"Their name,"),(87.41,88.2,"their [class],"),(89.58,90.34,"[marks],"),(90.76,93.94,"[result], each and everything, [attendance],"),(94.52,96.42,"and [performance],"),(96.93,98.6,"in one [click]."),(98.6,100.74,"And what's the [benefit]?"),
(101.08,107.98,"Parents who come with that expectation leave [satisfied]:"),(108.19,113.72,"this school owner is [caring], he cares for our children,"),(113.95,116.26,"he [knows] about our children."),
(118.61,121.5,"All this came from just [one] [system]."),(121.5,125.4,"So imagine if you apply"),(125.67,128.69,"all the [MSchool] [Pakistan] systems"),(129.37,130.31,"in your school,"),(130.62,136.4,"what an [impression] you can build in your area!"),
(136.76,140.88,"This year's [biggest] [offer] from MSchool Pakistan"),(141.81,143.26,"is now in the market."),(143.8,145.64,"The last date is"),(146.35,148.75,"[1] [February] [2027]."),(149.15,154.65,"This January, we take [5] schools"),(155.13,157.72,"and [empower] them with all these systems,"),(157.91,160.39,"[free] [of] [cost]."),
(160.9,164.28,"You take our [Dreamz] Publications"),(164.84,166.42,"[pre-primary] books,"),(167.31,170,"and in return you get MSchool Pakistan:"),(170.97,172.2,"[attendance] system,"),(172.2,173.4,"[student] system,"),(173.4,174.28,"parent [app],"),(178.08,179.24,"[free] [of] [cost]."),(179.84,182.39,"And [35%] [off] on books."),(182.61,184.9,"If you're interested, contact us:"),(185.26,187.68,"comment [Bundle]."),(187.9,189.7,"My team and I"),(190.87,192.57,"will talk to you on [WhatsApp].")]
c=sorted((T(a),round(T(a)+min(b,next(e for s,e,_ in M if s<=a<=e) if False else b)-a,3),x) for a,b,x in C)
c=[(a,min(b,D),x) for a,b,x in c]
# fix ends that cross a cut
c=[(a,(c[i+1][0] if i+1<len(c) and b>c[i+1][0] else b),x) for i,(a,b,x) in enumerate(c)]
# (text, colour, size 16:9, size 9:16), word times, out
K=[([("Be","w",120,120),("Honest","y",210,220)],[-1,-1],46.1),
([("200, 300","w",170,170),("400, 500","y",170,170),("Children","w",110,120)],[46.5,47.5,48.8],50.4),
([("Know","w",120,120),("Everything?","y",140,165)],[50.6,51.3],52.6),([("Impossible","o",160,180)],[53.1],54.2),
([("200 - 400","y",170,200),("Children?","w",120,130),("This is for you","s",92,110)],[23.1,24.4,27.2],28.4),
([("Parents","w",150,170),("Expect","w",120,130),("Everything","y",146,170)],[29.2,33.0,37.4],39.5),
([("I asked","w",110,110),("My client","y",160,180),("Most unique?","s",104,120)],[55.1,56.3,60.0],63.4),
([("Just my","w",110,120),("Phone","y",220,240)],[70.1,71.0],74.3),
([("One","w",170,180),("Click","y",250,260)],[97.0,97.6],99.4),
([("Parents leave","w",100,120),("Satisfied","g",170,205)],[104.0,106.6],107.95),
([("This owner is","w",96,110),("Caring","y",220,240),("Knows our kids","s",84,100)],[108.3,110.2,114.3],116.25),
([("Just","w",110,110),("One","y",210,210),("System","w",150,170)],[118.7,119.9,120.5],121.7),
([("All","w",120,120),("MSchool","s",180,200),("Systems","w",140,160)],[125.7,126.5,127.8],130.35),
([("What an","w",110,120),("Impression!","y",140,165)],[131.8,133.4],136.4),
([("This year's","w",100,110),("Biggest","y",180,185),("Offer","y",180,185)],[136.9,137.8,138.4],143.3),
([("Last date","w",110,115),("1 Feb","o",230,230),("2027","w",120,115)],[143.9,146.45,147.8],148.95),
([("5","y",260,215),("Schools","w",150,150),("This January","s",90,100)],[150.6,151.2,152.6],154.7),
([("All systems","w",110,115),("Free","g",250,230),("Of cost","w",110,115)],[155.6,158.0,158.7],160.4),
([("Dreamz","w",110,120),("Pre-primary","y",140,165),("Books","y",140,165)],[162.3,164.8,165.7],166.5),
([("Attendance","T",88,84),("Students","T",88,84),("Parent app","T",88,84),("Free","g",220,210)],[171.0,172.3,173.5,178.1],179.25),
([("Books","w",130,140),("35% off","y",220,250)],[179.9,181.0],182.6),
([("Comment","w",120,130),("\"Bundle\"","y",180,215),("We'll WhatsApp you","g",72,88)],[185.4,186.4,191.0],999)]
stk=[];fx=[[0.02,"whoosh",.7],[.05,"hit",.5]]
for L,ts,out in K:
    tt=[0 if x<0 else T(x) for x in ts];stk.append([tt,D+1 if out==999 else T(out-.02)])
    for i,(x,l) in enumerate(zip(tt,L)):
        if x>0:fx.append([round(x,2),"tick" if l[1]=="T" else "hit" if l[2]>=160 else "pop",.6 if l[2]>=160 else .4])
for a,n,g in [(53.0,"boom",.6),(74.8,"zoom_in",.8),(96.5,"whoosh",.5),(97.6,"ding",.5),(106.6,"ding",.45),(119.9,"boom",.5),(136.2,"riser",.5),(138.4,"boom",.8),(146.45,"boom",.6),(158.0,"coin",.6),(162.2,"whip",.5),(178.1,"coin",.6),(181.0,"boom",.7),(181.05,"coin",.5),(186.4,"boom",.6),(191.0,"ding",.5)]:fx.append([T(a),n,g])
ROWS=[("Class","KG - A",87.5),("Marks","455 / 500",89.6),("Result","Pass",90.9),("Attendance","96%",92.6),("Performance","Excellent",94.7)]
for *_,x in ROWS:fx.append([T(x),"pop",.5])
for i in range(9):fx.append([round(T(77.2)+i*.13,2),"tick",.35])
fx.sort()
# logo cut from Hassan's own background
im=np.asarray(Image.open(R+"/shared/backgrounds/mschool-room-tall.png").crop((345,50,730,285))).astype(float)
al=np.clip((im[...,2]-im[...,0]-25)/60,0,1);inner=im.copy();Image.fromarray(np.dstack([inner,al*255]).astype(np.uint8)).resize((1155,705),3).save(R+"/shared/backgrounds/mschool-logo.png")
base=open(R+"/projects/bold-cinema/school-long/public/index.html").read()
TK='<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="#4be08a"/><path d="M6.5 12.5l3.8 3.8 7.2-8" fill="none" stroke="#06281a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def html(V):
    cid="schoolparentsv" if V else "schoolparents";WW,HH=(1080,1920) if V else (1920,1080)
    st="".join(f'<div class="stack" id="K{i}">'+"".join(f'<div class="ln {"w tick" if c_=="T" else c_}" style="font-size:{(sv if V else sh)}px">{TK+"<span>"+x+"</span>" if c_=="T" else x}</div>' for x,c_,sh,sv in L)+"</div>\n" for i,(L,_,_) in enumerate(K))
    rows="".join(f'<div class="row"><span class="k">{TK}{k}</span><b>{v_}</b></div>' for k,v_,_ in ROWS)
    typed="".join(f"<i>{ch if ch!=' ' else '&nbsp;'}</i>" for ch in "Roll no 27")
    vid='<div id="cam"><div id="video-wrap"><video id="bg-video" class="clip" src="input-video.mp4" muted playsinline data-start="0" data-duration="%s" data-track-index="1"></video>%s</div></div>'%(D,"" if V else '<div id="ring"></div>')
    layout='''#win{position:absolute;left:0;top:720px;width:1080px;height:1200px;overflow:hidden}
#panel{position:absolute;left:0;right:0;top:0;height:720px;background:radial-gradient(ellipse 80% 75% at 50% 38%,#2350b4,rgba(20,42,98,0) 75%),#0d1838}
#edge{position:absolute;left:0;right:0;top:716px;height:8px;background:#ffe11a}
#badge{position:absolute;left:50%;margin-left:-140px;top:52px;width:260px;height:156px;border-radius:26px;background:#fff;display:flex;align-items:center;justify-content:center}#badge img{width:210px}
.stack{left:0;right:0;top:216px;height:496px;align-items:center}.tick{width:600px}
#shade{position:absolute;left:0;right:0;bottom:0;height:640px;background:linear-gradient(transparent,rgba(3,7,20,.85) 62%)}
#caps{left:0;right:0;top:1530px;height:90px}.cap-in{font-size:64px}
#app{left:140px;top:226px;width:800px;padding:18px 30px}#app .row{font-size:38px;padding:6px 0}#app .srch{font-size:38px;padding:12px 24px}#app .nm{font-size:42px;margin:12px 0 4px}#app .dm{font-size:22px}''' if V else '''#win{position:absolute;inset:0}
#shade{position:absolute;left:0;right:0;bottom:0;height:330px;background:linear-gradient(transparent,rgba(3,7,20,.86) 70%)}
#lshade{position:absolute;left:0;top:0;bottom:0;width:1150px;background:linear-gradient(90deg,rgba(6,14,44,.74),rgba(6,14,44,.66) 55%,rgba(6,14,44,0));opacity:0}
.stack{left:90px;top:360px;height:560px;align-items:flex-start}
#caps{left:0;right:0;top:962px;height:80px}.cap-in{font-size:52px}
#ring{position:absolute;left:14px;top:268px;width:486px;height:438px;border:9px solid #ffe11a;border-radius:22px;box-shadow:0 0 44px rgba(255,225,26,.8);opacity:0}
#app{left:80px;top:336px;width:740px;padding:28px 38px}#app .row{font-size:44px;padding:10px 0}#app .srch{font-size:42px;padding:14px 28px}#app .nm{font-size:50px;margin:16px 0 8px}#app .dm{font-size:24px}'''
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8" /><style>
@font-face{{font-family:"Spartan";src:url("fonts/LeagueSpartan-800.woff2") format("woff2");font-weight:800;font-display:block}}
@font-face{{font-family:"Spartan";src:url("fonts/LeagueSpartan-900.woff2") format("woff2");font-weight:900;font-display:block}}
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
#app .srch{{background:#fff;color:#12235c;border-radius:18px;line-height:1.1}}#app .srch i{{font-style:normal;opacity:0}}
#app .nm{{font-weight:900;color:#ffe11a;opacity:0;line-height:1.1}}#app .dm{{color:#a9bdf0;font-weight:800;margin-left:14px}}
#app .row{{display:flex;justify-content:space-between;align-items:center;border-top:2px solid rgba(120,155,255,.3);opacity:.28;line-height:1.15}}#app .k{{display:flex;align-items:center;gap:18px}}#app b,#app .k svg{{opacity:0}}#app b{{font-weight:900;color:#4be08a}}
{layout}
</style></head><body>
<div id="root" data-composition-id="{cid}" data-start="0" data-duration="{D}" data-fps="30" data-width="{WW}" data-height="{HH}">
<div id="win">{vid}<div id="shade"></div></div>
{'<div id="panel"></div><div id="edge"></div><div id="badge"><img src="logo.png" alt="" /></div>' if V else '<div id="lshade"></div>'}
{st}<div id="app"><div class="srch">{typed}</div><div class="nm">Ali Raza<span class="dm">Sample student</span></div>{rows}</div>
<div id="flash"></div><div id="caps"></div>
<script src="vendor/gsap.min.js"></script><script src="captions.js"></script>
<script>(function(){{
const V={str(V).lower()},D={D},tl=gsap.timeline({{paused:true}}),q=s=>document.querySelector(s),qa=s=>Array.from(document.querySelectorAll(s));
const K={json.dumps(stk)},CUTS={json.dumps([round(m[2],3) for m in M[1:]])};
gsap.set("#video-wrap",{{transformOrigin:V?"540px 0px":"700px 0px"}});
const cam=(t,s)=>tl.to("#video-wrap",{{scale:s,duration:.16,ease:"power4.out"}},t),drift=(a,b,s)=>{{if(b-a>.3)tl.to("#video-wrap",{{scale:s,duration:b-a,ease:"none"}},a)}};
const shake=(t,a)=>tl.to("#cam",{{keyframes:[{{x:-a,duration:.04}},{{x:a,duration:.05}},{{x:-a/2,duration:.05}},{{x:0,duration:.05}}]}},t);
const flash=(t,o)=>tl.fromTo("#flash",{{opacity:o}},{{opacity:0,duration:.4,ease:"power2.out",immediateRender:false}},t);
const org=V?"50% 50%":"0% 50%";
// camera: punch in on every stack line, push slowly between them, reset after each stack
const ev=[[0,1.12]];
K.forEach(([ts,out],i)=>{{const L=qa("#K"+i+" .ln");
  L.forEach((e,j)=>{{gsap.set(e,{{transformOrigin:org}});if(ts[j]===0)tl.set(e,{{opacity:1}},0);
    tl.fromTo(e,ts[j]===0?{{opacity:1,y:0,scale:1.18}}:{{opacity:0,y:60,scale:1.25,filter:"blur(12px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:.34,ease:"expo.out"}},ts[j]);
    ev.push([ts[j]||.01,1.02+.04*(j+1)])}});
  tl.to(L,{{opacity:0,y:V?-30:0,x:V?0:-50,duration:.18,ease:"power2.in"}},out);ev.push([out+.05,1]);
  if(!V){{const p=i&&ts[0]-K[i-1][1]<.6,n=i+1<K.length&&K[i+1][0][0]-out<.6;if(ts[0]===0)tl.set("#lshade",{{opacity:1}},0);else if(!p)tl.to("#lshade",{{opacity:1,duration:.28}},ts[0]-.1);if(!n)tl.to("#lshade",{{opacity:0,duration:.25}},out)}}
}});
const A0={T(74.8)},A1={T(96.45)};
ev.push([A0,1.05]);{"".join(f"ev.push([{T(x)},{1.06+.02*i:.2f}]);" for i,(*_,x) in enumerate(ROWS))}ev.push([A1,1]);
ev.sort((a,b)=>a[0]-b[0]);ev.forEach(([t,s],i)=>{{cam(t,s);const n=i+1<ev.length?ev[i+1][0]:D;drift(t+.2,Math.min(n-.02,t+7),s+.03)}});
// client story: the student search
tl.fromTo("#app",{{opacity:0,scale:.8,y:60}},{{opacity:1,scale:1,y:0,duration:.45,ease:"expo.out"}},A0);
qa("#app .srch i").forEach((e,i)=>tl.to(e,{{opacity:1,duration:.02}},{T(77.2)}+i*.13));
tl.fromTo("#app .nm",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:.3,ease:"power3.out"}},{T(82.4)});
{json.dumps([T(x) for *_,x in ROWS])}.forEach((t,i)=>{{const e=qa("#app .row")[i];tl.to(e,{{opacity:1,duration:.2}},t);tl.fromTo([e.querySelector("b"),e.querySelector("svg")],{{opacity:0,scale:1.8}},{{opacity:1,scale:1,duration:.32,ease:"expo.out"}},t)}});
tl.to("#app",{{opacity:0,scale:.9,duration:.22,ease:"power2.in"}},A1);
if(!V){{tl.to("#lshade",{{opacity:1,duration:.3}},A0);tl.to("#lshade",{{opacity:0,duration:.05}},A1+.6*0+.01);tl.to("#lshade",{{opacity:1,duration:.05}},A1+.07);
  tl.fromTo("#ring",{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:.35,ease:"expo.out"}},{T(160.95)});tl.to("#ring",{{opacity:0,duration:.2}},{T(162.2)}-.1)}}
{"".join(f"flash({T(x)},{o_});" for x,o_ in ((20.9,.55),(97.6,.45),(138.4,.6),(158.0,.45),(181.0,.55),(186.4,.4)))}
{"".join(f"shake({T(x)},{a});" for x,a in ((53.1,14),(138.4,14),(158.0,10),(181.0,14)))}
if(V){{ // no text up: the logo grows into the empty panel
  const busy=K.map(([ts,o])=>[ts[0],o]);busy.push([A0,A1+.2]);busy.sort((a,b)=>a[0]-b[0]);
  busy.forEach(([,o],i)=>{{const n=i+1<busy.length?busy[i+1][0]:D;if(n-o>.9){{tl.to("#badge",{{scale:1.9,y:230,duration:.4,ease:"back.out(1.4)"}},o+.1);tl.to("#badge",{{scale:1,y:0,duration:.22,ease:"power3.in"}},n-.26)}}}})}}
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
    else:shutil.copy(R+"/shared/backgrounds/mschool-logo.png",P+"/public/logo.png")
    ww=wave.open(WK+"/voice_pro.wav","wb");ww.setnchannels(1);ww.setsampwidth(2);ww.setframerate(48000);ww.writeframes((np.clip(o,-1,1)*32767).astype(np.int16).tobytes());ww.close()
    json.dump(fx,open(P+"/sfx_events.json","w"));json.dump({str(i):x for i,(_,_,x) in enumerate(c)},open(P+"/captions.json","w"),indent=1);open(P+"/hide.json","w").write("[]")
    vt=S+"/virt";os.makedirs(vt,exist_ok=True);json.dump([[0,D]],open(vt+"/segments.json","w"));json.dump([{"i":i,"start":a,"end":b,"text":""} for i,(a,b,_) in enumerate(c)],open(vt+"/chunks.json","w"))
    print(subprocess.run(["python3",R+"/scripts/captions.py",vt,P],capture_output=True,text=True,check=True).stdout.splitlines()[0])
    open(P+"/public/index.html","w").write(html(V))
print("dur",D,[(k,T(x)) for k,x in dict(hook=44.2,problem=21,client=55,app=80,rows=95,benefit=106.8,system=120,offer=138.6,books=161.5,free=178.5,off=181.3,bundle=191.4).items()])
