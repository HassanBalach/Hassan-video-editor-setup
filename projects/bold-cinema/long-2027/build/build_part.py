# python build_part.py <part> -> projects/.../part-<n>/public + voice, captions and sound cues in work/long2027/p<n>
import sys,os,json,wave,re,shutil,subprocess,numpy as np
B=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,B)
from plan import *;from parts import *
R="/home/user/hassan-video-editor-setup";p=int(sys.argv[1]);P=f"{R}/projects/bold-cinema/long-2027/part-{p}";W=f"{R}/work/long2027/ed{p}";os.makedirs(P+"/public",exist_ok=True);os.makedirs(W,exist_ok=True)
LN=json.load(open(L+"../win.json"));G=segs(p);M=[];t=0
for f,a,n in G:M.append((a,a+n/30,t));t+=n/30
D=round(t,3)
def T(x):
    for a,b,o in M:
        if a-.001<=x<=b:return round(o+x-a,3)
    c=[o for a,b,o in M if a>x];return round(c[0],3) if c else D
# voice
w=wave.open(R+"/work/long2027/voice_pro_full.wav");v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768;o=[]
for f,a,n in G:
    x=v[int(a*48000):int(a*48000)+n*1600].copy();x=np.pad(x,(0,n*1600-len(x)));x[:480]*=np.linspace(0,1,480);x[-720:]*=np.linspace(1,0,720);o.append(x)
o=np.concatenate(o);ww=wave.open(W+"/voice_pro.wav","wb");ww.setnchannels(1);ww.setsampwidth(2);ww.setframerate(48000);ww.writeframes((np.clip(o,-1,1)*32767).astype(np.int16).tobytes());ww.close()
# captions
def trim(a,b):
    for s,e in SIL:
        if s<=a+.12<e:a=e
        if s<b-.02<=e+.1 and b-s<2.5:b=min(b,s+.05)
    return a,b
C=[]
for n in sorted(CAP):
    a,b=TIME.get(n,LN[n-1])
    if any(x-.3<=a and b<=y+.35 for x,y in KEEP[p]):a,b=trim(a,b);C.append([T(a),T(b),CAP[n]])
for i in range(len(C)-1):C[i][1]=min(C[i][1],C[i+1][0])
vt=L+f"virt{p}";os.makedirs(vt,exist_ok=True);json.dump([[0,D]],open(vt+"/segments.json","w"));json.dump([{"i":i,"start":a,"end":b,"text":""} for i,(a,b,_) in enumerate(C)],open(vt+"/chunks.json","w"))
json.dump({str(i):x for i,(_,_,x) in enumerate(C)},open(P+"/captions.json","w"),indent=1);open(P+"/hide.json","w").write("[]");open(P+"/wide","w").close()
print(subprocess.run(["python3",R+"/scripts/captions.py",vt,P],capture_output=True,text=True,check=True).stdout.splitlines()[0])
side=lambda x:[c for c in SC[p] if c[0]<=x][-1][2]
TK='<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="#37e0c8"/><path d="M6.5 12.5l3.8 3.8 7.2-8" fill="none" stroke="#06281a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def px(s,c,sd='L'):
    if c=="T":return 66
    return int(min(96 if c=="w" else 196,(700 if sd=='L' else 640)/(.60*max(len(s),1))))
fx=[[.02,"whoosh",.6]];KS=[];st=""
for i,(ls,out) in enumerate(K[p]):
    ts=[max(.0,T(x)) for _,_,x in ls];KS.append([ts,D+1 if out>=9999 else T(out),side(ls[0][2])])
    st+=f'<div class="stack {side(ls[0][2])}" id="K{i}">'+"".join(f'<div class="ln {"w tick" if c=="T" else c}" style="font-size:{px(s,c,side(ls[0][2]))}px">{TK+"<span>"+s+"</span>" if c=="T" else s}</div>' for s,c,_ in ls)+"</div>\n"
    for (s,c,_),z in zip(ls,ts):
        if z>.3:fx.append([z,"tick" if c=="T" else "hit" if c=="y" else "buzz" if c=="o" and p in(2,6) else "ding" if c=="g" else "pop",.35 if c=="w" else .45 if c!="o" else .32])
cards="";CJ=[]
for i,c in enumerate(CARD.get(p,[])):
    sd=side(c["a"]+.5)
    if "g" in c:
        body='<svg class="gr" viewBox="0 0 640 330"><path d="M40 20V290H610" stroke="#3b5a57" stroke-width="5" fill="none"/><path id="c%dp0" d="M44 262C200 240 330 120 590 96" stroke="#5bc8f5" stroke-width="12" fill="none" stroke-linecap="round"/><path id="c%dp1" d="M44 280C240 276 420 220 590 34" stroke="#ffe11a" stroke-width="14" fill="none" stroke-linecap="round"/></svg><div class="tg b" id="c%dt0">%s</div><div class="tg y" id="c%dt1">%s</div>'%(i,i,i,c["g"][0][0],i,c["g"][1][0]);it=[T(x) for _,x in c["g"]]
    else:
        body="".join(f'{"<div class=ar id=c%da%d><svg viewBox=%s><path d=%s stroke=#37e0c8 stroke-width=5 fill=none stroke-linecap=round stroke-linejoin=round /></svg></div>"%(i,j,chr(34)+"0 0 24 30"+chr(34),chr(34)+"M12 3v22M4 17l8 9 8-9"+chr(34)) if j else ""}<div class="it {"hot" if j==c.get("hot") else ""} {"bad" if j==c.get("hot") and c.get("bad") else ""}" id="c{i}i{j}">{s}</div>' for j,(s,_) in enumerate(c["i"]));it=[T(x) for _,x in c["i"]]
    cards+=f'<div class="card {sd}" id="C{i}"><div class="bar">{c["t"]}</div><div class="bd">{body}</div></div>\n'
    CJ.append([T(c["a"]),D+1 if c["b"]>=9999 else T(c["b"]),it,1 if "g" in c else 0,sd]);fx.append([T(c["a"]),"zoom_in",.5]);fx+=[[z,"pop" if j<len(it)-1 else "coin",.45] for j,z in enumerate(it)]
SCN=[[T(a) if a else 0,s] for a,_,s in SC[p]];fx+=[[a,"whip",.6] for a,_ in SCN if a]+[[a,"boom",.35] for a,_ in SCN if a];fx=sorted([round(a,2),n,g] for a,n,g in fx);json.dump(fx,open(P+"/sfx_events.json","w"))
for d in("fonts","vendor"):
    shutil.copytree(R+"/shared/"+d,P+"/public/"+d,dirs_exist_ok=True,ignore=shutil.ignore_patterns("three"))
html=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8" /><style>
@font-face{{font-family:"Spartan";src:url("fonts/LeagueSpartan-800.woff2") format("woff2");font-weight:800;font-display:block}}
@font-face{{font-family:"Spartan";src:url("fonts/LeagueSpartan-900.woff2") format("woff2");font-weight:900;font-display:block}}
*{{box-sizing:border-box;margin:0}}html,body{{width:100%;height:100%;overflow:hidden;background:#000;font-family:"Spartan",sans-serif}}
#root{{position:relative;width:100%;height:100%;overflow:hidden;background:#000;color:#fff}}#cam,#video-wrap{{position:absolute;inset:0}}video{{width:100%;height:100%;object-fit:cover;display:block}}
.stack,#caps,.card{{position:absolute}}.stack{{display:flex;flex-direction:column;justify-content:center;top:330px;height:540px;align-items:flex-start}}.stack.L,.card.L{{left:90px}}.stack.R,.card.R{{left:1130px}}
.ln{{font-weight:900;text-transform:uppercase;line-height:.92;letter-spacing:-2px;white-space:nowrap;padding-top:.09em;opacity:0;text-shadow:0 6px 0 rgba(0,0,0,.2),0 10px 34px rgba(0,0,0,.6)}}
.w{{color:#fff}}.y{{color:#ffe11a}}.o{{color:#ff9f1c}}.s{{color:#5bc8f5}}.g{{color:#4be08a}}.tick{{display:flex;align-items:center;gap:24px}}.tick svg{{width:.78em;height:.78em;flex:none;margin-top:-.12em}}
#flash{{position:absolute;inset:0;background:#fff;opacity:0}}.cap{{position:absolute;left:0;right:0;top:0;text-align:center;opacity:0}}#caps{{left:0;right:0;top:962px;height:80px}}
.cap-in{{display:inline-block;font-size:52px;font-weight:800;line-height:1;text-transform:uppercase;white-space:nowrap;text-shadow:0 4px 0 rgba(0,0,0,.35),0 4px 22px rgba(0,0,0,.9)}}.cap-in span{{display:inline-block;margin:0 7px}}
#shade{{position:absolute;left:0;right:0;bottom:0;height:330px;background:linear-gradient(transparent,rgba(3,8,10,.86) 70%)}}
.sh{{position:absolute;top:0;bottom:0;width:1150px;opacity:0}}#shL{{left:0;background:linear-gradient(90deg,rgba(3,10,12,.78),rgba(3,10,12,.56) 52%,rgba(3,10,12,0))}}#shR{{right:0;background:linear-gradient(270deg,rgba(3,10,12,.78),rgba(3,10,12,.56) 52%,rgba(3,10,12,0))}}
.card{{top:236px;width:690px;background:#0d2024f2;border:3px solid #37e0c8;border-radius:34px;opacity:0;font-weight:800;box-shadow:0 24px 60px rgba(0,0,0,.5);overflow:hidden}}.card .bar{{background:#37e0c8;color:#07201e;line-height:1;font-weight:900;padding:20px 30px 14px;font-size:44px}}.card .bd{{padding:26px 30px 28px;position:relative}}
.it{{background:#fff;color:#0d2024;border-radius:16px;padding:20px 24px 12px;font-weight:900;font-size:42px;line-height:1;opacity:0;white-space:nowrap}}.it.hot{{background:#ffe11a}}.it.bad{{background:#ff9f1c}}.ar{{height:40px;display:flex;justify-content:center;align-items:center;opacity:0}}.ar svg{{height:32px;width:28px}}
.gr{{width:100%;height:auto;display:block}}.tg{{position:absolute;border-radius:14px;padding:14px 20px 8px;font-weight:900;font-size:36px;line-height:1;white-space:nowrap;opacity:0;color:#0d2024}}.tg.b{{background:#5bc8f5;left:80px;top:96px}}.tg.y{{background:#ffe11a;left:262px;top:262px}}
</style></head><body>
<div id="root" data-composition-id="long2027p{p}" data-start="0" data-duration="{D}" data-fps="30" data-width="1920" data-height="1080">
<div id="cam"><div id="video-wrap"><video id="bg-video" class="clip" src="input-video.mp4" muted playsinline data-start="0" data-duration="{D}" data-track-index="1"></video></div></div><div id="shade"></div><div class="sh" id="shL"></div><div class="sh" id="shR"></div>
{st}{cards}<div id="flash"></div><div id="caps"></div>
<script src="vendor/gsap.min.js"></script><script src="captions.js"></script>
<script>(function(){{
const D={D},tl=gsap.timeline({{paused:true}}),q=s=>document.querySelector(s),qa=s=>Array.from(document.querySelectorAll(s)),K={json.dumps(KS)},C={json.dumps(CJ)},SC={json.dumps(SCN)};
const ORG={{L:"1180px 260px",R:"660px 260px"}};gsap.set("#video-wrap",{{transformOrigin:ORG[SC[0][1]]}});
const cam=(t,s)=>tl.to("#video-wrap",{{scale:s,duration:.16,ease:"power4.out"}},t),drift=(a,b,s)=>{{if(b-a>.3)tl.to("#video-wrap",{{scale:s,duration:b-a,ease:"none"}},a)}};
const shake=(t,a)=>tl.to("#cam",{{keyframes:[{{x:-a,duration:.04}},{{x:a,duration:.05}},{{x:-a/2,duration:.05}},{{x:0,duration:.05}}]}},t),flash=(t,o)=>tl.fromTo("#flash",{{opacity:o}},{{opacity:0,duration:.4,ease:"power2.out",immediateRender:false}},t);
const ev=[[0,1.06]],busy=[];
K.forEach(([ts,out,sd],i)=>{{const E=qa("#K"+i+" .ln");E.forEach((e,j)=>{{gsap.set(e,{{transformOrigin:"0% 50%"}});tl.fromTo(e,{{opacity:0,y:60,scale:1.25,filter:"blur(12px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:.34,ease:"expo.out"}},ts[j]);ev.push([ts[j]||.01,1.02+.03*(j+1)])}});
  tl.to(E,{{opacity:0,x:-50,duration:.18,ease:"power2.in"}},out);ev.push([out+.05,1]);busy.push([ts[0],out,sd])}});
C.forEach(([a,b,it,gr,sd],i)=>{{const c="#C"+i;tl.fromTo(c,{{opacity:0,scale:.86,y:60}},{{opacity:1,scale:1,y:0,duration:.45,ease:"expo.out"}},a);tl.to(c,{{opacity:0,scale:.92,duration:.22,ease:"power2.in"}},b-.05);busy.push([a,b,sd]);ev.push([a,1.02]);ev.push([b,1]);
  it.forEach((t,j)=>{{ev.push([t,1.03+.02*j]);if(gr){{const P=q("#c"+i+"p"+j),n=P.getTotalLength();gsap.set(P,{{strokeDasharray:n+" "+(n+60),strokeDashoffset:n+20,opacity:0}});tl.set(P,{{opacity:1}},t-.3);tl.to(P,{{strokeDashoffset:0,duration:1.5,ease:"power2.inOut"}},t-.3);tl.fromTo("#c"+i+"t"+j,{{opacity:0,scale:.4}},{{opacity:1,scale:1,duration:.4,ease:"back.out(1.9)"}},t+.5)}}
    else{{if(j)tl.fromTo("#c"+i+"a"+j,{{opacity:0,y:-14}},{{opacity:1,y:0,duration:.22}},t-.12);tl.fromTo("#c"+i+"i"+j,{{opacity:0,scale:.5}},{{opacity:1,scale:1,duration:.4,ease:"back.out(1.8)"}},t)}}}})}});
// dark side behind text, only while there is text
busy.sort((a,b)=>a[0]-b[0]);busy.forEach(([a,b,s],i)=>{{const p=busy[i-1],n=busy[i+1],id="#sh"+s;if(!(p&&p[2]===s&&a-p[1]<.7))tl.to(id,{{opacity:1,duration:.28}},Math.max(0,a-.1));if(!(n&&n[2]===s&&n[0]-b<.7))tl.to(id,{{opacity:0,duration:.25}},b)}});
SC.forEach(([t,s])=>{{if(t>0){{tl.set("#video-wrap",{{transformOrigin:ORG[s]}},t);ev.push([t,1.05]);flash(t,.5)}}}});
K.forEach(([ts],i)=>qa("#K"+i+" .ln").forEach((e,j)=>{{if(e.classList.contains("o"))shake(ts[j],9)}}));
ev.sort((a,b)=>a[0]-b[0]);ev.forEach(([t,s],i)=>{{cam(t,s);const n=i+1<ev.length?ev[i+1][0]:D;drift(t+.2,Math.min(n-.02,t+7),s+.02)}});
const COLS=["y","s","o","g"],host=q("#caps");window.CAPS.forEach(([t0,t1,ws])=>{{const w=document.createElement("div"),n=document.createElement("div");w.className="cap";n.className="cap-in";ws.forEach(([x,c])=>{{const s=document.createElement("span");s.textContent=x;if(c>=0)s.className=COLS[c];n.appendChild(s)}});w.appendChild(n);host.appendChild(w);
  tl.fromTo(w,{{opacity:0,y:16}},{{opacity:1,y:0,duration:.16,ease:"power3.out"}},t0);tl.to(w,{{opacity:0,duration:.08}},Math.max(t0+.2,t1-.06))}});
window.__timelines=window.__timelines||{{}};window.__timelines["long2027p{p}"]=tl}})();</script>
</div></body></html>'''
open(P+"/public/index.html","w").write(html);print("part",p,"length",D,"scenes",SCN)
json.dump(dict(D=D,M=M),open(W+"/map.json","w"))
