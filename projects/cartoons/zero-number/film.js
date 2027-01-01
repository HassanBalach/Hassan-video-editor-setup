// "Zero Number" - everything is drawn from the time t (seconds), so every render is identical.
import {THREE,createSani} from '../../characters/sani/character.js';
import {createAbbu} from '../../characters/abbu/character.js';
import {DUR,VOICE} from './timing.js';
const W=1080,H=1920,V=(x,y,z)=>new THREE.Vector3(x,y,z),PI=Math.PI;
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t);},mix=(a,b,t)=>Array.isArray(a)?a.map((v,i)=>v+(b[i]-v)*t):a+(b-a)*t;
const kf=(k,t)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<k[i][0])return mix(k[i-1][1],k[i][1],ss(k[i-1][0],k[i][0],t));return k.at(-1)[1];};
const back=x=>{x=clamp(x);return 1+2.2*(x-1)**3+1.2*(x-1)**2;};   // little overshoot
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});const QS=+(new URLSearchParams(location.search).get('s')||1);r.setSize(W*QS,H*QS);r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;
const out=document.createElement('canvas');out.width=W;out.height=H;document.body.appendChild(out);const g2=out.getContext('2d');
const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(26,W/H,.5,120);S.fog=new THREE.Fog('#fff',60,110);
const hemi=new THREE.HemisphereLight('#fff','#F3E9DD',1.75),fill=new THREE.DirectionalLight('#FFF6EC',.7),rim=new THREE.DirectionalLight('#FFE2B8',.7);S.add(hemi,fill,fill.target,rim,rim.target);
const SUN=[];for(let i=0;i<4;i++){const l=new THREE.DirectionalLight('#FFF3E2',.55);l.castShadow=true;l.shadow.mapSize.set(1024,1024);Object.assign(l.shadow.camera,{left:-4.6,right:4.6,top:5,bottom:-4,near:1,far:30});l.shadow.normalBias=.03;l.shadow.bias=-.0005;S.add(l,l.target);SUN.push(l);}
const lamp=new THREE.PointLight('#FFC46B',0,14,1.4);S.add(lamp);
const M=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.88,...o});
const add=(p,g,m,x=0,y=0,z=0,o={})=>{const e=new THREE.Mesh(g,typeof m==='string'?M(m):m);e.position.set(x,y,z);if(o.r)e.rotation.set(...o.r);if(o.s)e.scale.set(...o.s);e.castShadow=o.c!==false;e.receiveShadow=true;p.add(e);return e;};
const rb=(w,h,d,q=.05)=>{const s=new THREE.Shape(),x=w/2-q,y=h/2-q,b=Math.min(d*.3,q*.6);s.absarc(x,y,q,0,PI/2);s.absarc(-x,y,q,PI/2,PI);s.absarc(-x,-y,q,PI,1.5*PI);s.absarc(x,-y,q,1.5*PI,2*PI);const g=new THREE.ExtrudeGeometry(s,{depth:d-2*b,bevelEnabled:true,bevelSize:b,bevelThickness:b,bevelOffset:-b,bevelSegments:4,curveSegments:8});g.translate(0,0,-(d-2*b)/2);return g;};
const box=(a,b,c)=>new THREE.BoxGeometry(a,b,c),sph=q=>new THREE.SphereGeometry(q,32,22),cyl=(a,b,h,n=36)=>new THREE.CylinderGeometry(a,b,h,n);
/* ---------- test papers (drawn by code) ---------- */
function paper(old){
  const c=document.createElement('canvas');c.width=620;c.height=820;const x=c.getContext('2d'),tx=new THREE.CanvasTexture(c);tx.colorSpace=THREE.SRGBColorSpace;tx.anisotropy=8;
  const draw=(p=1)=>{x.fillStyle=old?'#E6CF94':'#FFFEFA';x.fillRect(0,0,620,820);if(old){x.fillStyle='rgba(150,105,40,.20)';x.beginPath();x.arc(500,690,120,0,7);x.fill();x.beginPath();x.arc(60,90,80,0,7);x.fill();x.strokeStyle='rgba(120,85,35,.45)';x.lineWidth=5;x.beginPath();x.moveTo(0,410);x.lineTo(620,402);x.moveTo(312,0);x.lineTo(306,820);x.stroke();}
    x.fillStyle=old?'#5B4322':'#26356B';x.font='900 58px LS';x.textAlign='left';x.fillText(old?'MATHS':'MATHS TEST',46,92);x.font='800 36px LS';x.fillText(old?'Class 3':'Name: Sani',48,146);
    x.strokeStyle=old?'rgba(90,65,30,.45)':'rgba(70,100,170,.38)';x.lineWidth=3;for(let i=0;i<11;i++){x.beginPath();x.moveTo(40,210+i*56);x.lineTo(580,210+i*56);x.stroke();}
    x.font='800 42px LS';x.fillStyle=old?'#6B5230':'#4A5578';['7 x 8 = 54','9 + 6 = 14','12 - 5 = 8','6 x 6 = 30'].forEach((s,i)=>x.fillText(s,60,256+i*112));
    x.strokeStyle=old?'#A8322B':'#E1252B';x.lineCap='round';x.lineWidth=30;if(p>0){x.beginPath();x.ellipse(425,520,104,146,-.12,-PI/2,-PI/2+2*PI*1.04*p);x.stroke();}
    if(p>=1){x.lineWidth=12;x.beginPath();x.moveTo(325,716);x.quadraticCurveTo(430,694,545,708);x.moveTo(340,742);x.quadraticCurveTo(440,722,530,734);x.stroke();}tx.needsUpdate=true;};
  draw();const g=new THREE.PlaneGeometry(.62,.82,14,14),q=g.attributes.position;for(let i=0;i<q.count;i++)q.setZ(i,-.16*q.getX(i)**2+.03*Math.sin(q.getY(i)*5));g.computeVertexNormals();
  const o=new THREE.Group(),f=add(o,g,new THREE.MeshStandardMaterial({map:tx,roughness:.95,side:0})),b=add(o,g,new THREE.MeshStandardMaterial({color:old?'#D9C084':'#F4F1E6',roughness:.95,side:THREE.BackSide}));b.castShadow=false;f.material.shadowSide=THREE.DoubleSide;o.draw=draw;return o;}
/* ---------- sets ---------- */
const SET={};const mk=n=>{const g=new THREE.Group();g.visible=false;S.add(g);return SET[n]=g;};
const tree=(p,x,z,k=1)=>{const g=new THREE.Group();g.position.set(x,0,z);g.scale.setScalar(k);p.add(g);add(g,cyl(.11,.17,1.5),'#8A5A3A',0,.75,0);for(const [a,b,c,q] of[[0,2.15,0,.78],[-.5,1.8,.1,.55],[.52,1.85,.05,.58],[.1,2.7,-.1,.5]])add(g,sph(q),'#6FAF5B',a,b,c);};
{ const g=mk('class');add(g,box(14,.2,10),'#D9B98E',0,-.1,0);add(g,box(14,9,.2),'#BFE0D2',0,4.4,-3);add(g,box(14,.22,.3),'#8FC1AE',0,.12,-2.85);
  add(g,rb(4.6,2.3,.14,.08),'#9A6A42',0,3.35,-2.86);add(g,rb(4.3,2.02,.06,.05),'#2F5D50',0,3.35,-2.76);
  const c=document.createElement('canvas');c.width=1024;c.height=480;const x=c.getContext('2d');g.userData.board=()=>{x.clearRect(0,0,1024,480);x.fillStyle='rgba(255,255,255,.88)';x.font='900 96px LS';x.fillText('2 + 2 = ?',70,140);x.font='800 62px LS';x.fillText('MATHS',720,110);x.fillText('A  B  C',90,380);x.lineWidth=7;x.strokeStyle='rgba(255,255,255,.8)';x.beginPath();x.arc(820,330,70,0,7);x.moveTo(540,400);x.lineTo(610,270);x.lineTo(680,400);x.closePath();x.stroke();tx.needsUpdate=true;};
  const tx=new THREE.CanvasTexture(c);tx.colorSpace=THREE.SRGBColorSpace;const pl=add(g,new THREE.PlaneGeometry(4.1,1.92),new THREE.MeshBasicMaterial({map:tx,transparent:true}),0,3.35,-2.70,{c:false});pl.receiveShadow=false;
  add(g,rb(2.5,.12,1.15,.05),'#E3A15C',0,1.12,1.15);for(const s of[-1,1])for(const z of[.72,1.58])add(g,cyl(.05,.05,1.1),'#7C8A94',1.1*s,.55,z);
  add(g,cyl(.03,.03,.5),'#F2B705',.85,1.21,1.15,{r:[PI/2,0,.6]});add(g,rb(.5,.08,.66,.03),'#3B6FC4',-.85,1.23,1.05,{r:[PI/2*0,.3,0]}); }
{ const g=mk('street');add(g,box(70,.2,5),'#E9D3AE',0,-.1,.3);add(g,box(70,.16,30),'#B9C98B',0,-.14,-16);add(g,box(70,.18,12),'#A9AEB5',0,-.16,8.6);add(g,box(70,.24,.3),'#F4EAD6',0,-.03,2.75);
  const col=['#F2B38C','#F6D58E','#9CC9D8','#E9A0A0','#C3B4E0','#F3C6A0'];for(let i=0;i<14;i++){const x=-16+i*3.6,h=3.9+[.0,1.1,.4,1.6,.2,.9][i%6],c=col[i%6];add(g,rb(3.3,h,1.6,.08),c,x,h/2,-3.3);add(g,rb(3.5,.22,1.8,.05),'#FFF6E6',x,h,-3.3);add(g,rb(.85,1.75,.1,.06),['#8A5A3A','#3F6E8C','#A3483F'][i%3],x-.75,.87,-2.47);add(g,sph(.05),'#F2C14E',x-.47,.9,-2.38);
    for(const [a,b] of[[.75,1.45],[.75,3.0],[-.75,3.0]])if(b+.5<h){add(g,rb(.85,.85,.1,.05),'#FFF6E6',x+a,b,-2.48);add(g,rb(.68,.68,.06,.03),'#8FD0E8',x+a,b,-2.42);}if(i%3===1)tree(g,x+1.8,-1.55,.95);if(i%4===2){add(g,cyl(.04,.05,3.4),'#5B6670',x-1.8,1.7,-1.5);add(g,sph(.16),'#FFF2C4',x-1.8,3.45,-1.5);}}
  for(let i=0;i<9;i++){const k=new THREE.Group();k.position.set(-14+i*5.2,7.2+(i%3)*.9,-14);g.add(k);for(const [a,b,q] of[[0,0,.8],[.8,-.1,.6],[-.8,-.12,.58]])add(k,sph(q),new THREE.MeshBasicMaterial({color:'#FFFFFF'}),a,b,0,{c:false,s:[1.25,.8,.6]});} }
const home=(n,wall,night)=>{const g=mk(n);add(g,box(14,.2,10),'#B9805A',0,-.1,1);add(g,box(14,10,.2),wall,0,4.9,-2.6);add(g,box(14,.26,.3),'#FFF6E6',0,.13,-2.42);
  const wx=-1.35,wy=3.55;add(g,rb(2.0,2.2,.12,.06),'#FFF6E6',wx,wy,-2.46);add(g,rb(1.76,1.96,.06,.04),new THREE.MeshBasicMaterial({color:night?'#1D2A5A':'#BFE6F5'}),wx,wy,-2.38,{c:false});add(g,box(.07,1.96,.06),'#FFF6E6',wx,wy,-2.33);add(g,box(1.76,.07,.06),'#FFF6E6',wx,wy,-2.33);
  if(night){add(g,sph(.2),new THREE.MeshBasicMaterial({color:'#FFF3C9'}),wx+.42,wy+.52,-2.33,{c:false,s:[1,1,.1]});for(const [a,b] of[[-.5,.6],[-.3,-.3],[.55,-.5],[-.62,-.7],[.2,.15]])add(g,sph(.022),new THREE.MeshBasicMaterial({color:'#fff'}),wx+a,wy+b,-2.33,{c:false});}
  for(const s of[-1,1])add(g,rb(.48,2.7,.14,.07),night?'#8C4A4A':'#E58A5B',wx+1.15*s,wy-.05,-2.28);add(g,cyl(.04,.04,3.1),'#8A5A3A',wx,wy+1.38,-2.25,{r:[0,0,PI/2]});
  add(g,rb(.95,1.2,.08,.05),'#8A5A3A',1.35,3.85,-2.46);add(g,rb(.78,1.02,.05,.03),'#FDF3DC',1.35,3.85,-2.41);add(g,sph(.16),'#F2A33A',1.35,4.02,-2.38,{s:[1,1,.1]});add(g,new THREE.ConeGeometry(.3,.42,3),'#5FA36A',1.3,3.68,-2.38,{s:[1,1,.08]});
  return g;};
{ const g=home('home','#F4D9A0',false);add(g,rb(3.1,.5,1.0,.14),'#5B8FA8',1.9,.42,-1.75);add(g,rb(3.1,1.1,.36,.16),'#5B8FA8',1.9,1.0,-2.1);for(const s of[-1,1])add(g,rb(.36,.82,1.05,.14),'#4E7F97',1.9+1.55*s,.55,-1.72);add(g,rb(.62,.55,.22,.1),'#F2A33A',1.1,.95,-1.72,{r:[-.2,0,.15]});
  add(g,cyl(2.3,2.3,.03,64),'#D9694F',0,.02,1.1,{s:[1.15,1,.72]});add(g,cyl(1.95,1.95,.035,64),'#F6E3BF',0,.025,1.1,{s:[1.15,1,.72]});
  add(g,cyl(.2,.15,.42),'#C96F4A',-2.45,.21,-1.8);for(let i=0;i<7;i++){const a=i*.9;add(g,sph(.3),'#5FA36A',-2.45+Math.sin(a)*.24,.85+.13*i%.6,-1.8+Math.cos(a)*.15,{s:[.45,1.25,.25],r:[.3*Math.cos(a),a,-.5*Math.sin(a)]});} }
let studyPaper;
{ const g=home('night','#5A5F8F',true);add(g,rb(4.3,.13,1.5,.06),'#B97845',0,1.42,1.25);add(g,box(4.0,1.36,.08),'#9A6036',0,.68,1.85);for(const s of[-1,1])add(g,box(.1,1.36,1.2),'#9A6036',2.0*s,.68,1.25);
  const L=new THREE.Group();L.position.set(1.78,1.48,.85);g.add(L);add(L,cyl(.2,.24,.06),'#3F4A6B');add(L,cyl(.025,.025,.9),'#3F4A6B',0,.45,0);add(L,cyl(.16,.36,.36,40),new THREE.MeshBasicMaterial({color:'#FFD98A'}),0,.98,0,{c:false});
  add(g,rb(.62,.09,.46,.03),'#D9694F',-1.72,1.53,1.05,{r:[0,.2,0]});add(g,rb(.58,.09,.44,.03),'#5B8FA8',-1.70,1.62,1.05,{r:[0,-.1,0]});
  const sh=(x,c)=>{const q=document.createElement('canvas');q.width=300;q.height=380;const d=q.getContext('2d'),t=new THREE.CanvasTexture(q);t.colorSpace=THREE.SRGBColorSpace;const e=add(g,new THREE.PlaneGeometry(.66,.84),new THREE.MeshStandardMaterial({map:t,roughness:.95}),x,1.492,1.35,{r:[-PI/2,0,c],c:false});return{d,t,e};};
  studyPaper=sh(-.55,.08); }
/* ---------- actors ---------- */
const sani=createSani(),abbu=createAbbu();S.add(sani.group,abbu.group);
const pNew=paper(false),pOld=paper(true);const pen=new THREE.Group();add(pen,cyl(.022,.022,.5),'#F2B705',0,.25,0);add(pen,new THREE.ConeGeometry(.022,.07,16),'#2B2B2B',0,-.03,0,{r:[PI,0,0]});
const FDEF={lidTilt:0,one:0,look:[0,0],iris:1};
const face=(A,keys,t,talk,extra={})=>{   // blend feelings, then put the talking mouth on top
  let i=0;while(i<keys.length-1&&t>=keys[i+1][0])i++;const F=A.FEEL,a={...FDEF,...F[keys[Math.max(0,i-1)][1]]},b={...FDEF,...F[keys[i][1]]},k=i?ss(keys[i][0],keys[i][0]+.22,t):1,f={};
  for(const n of['y','tilt','arch','up','lo','iris','lidTilt','one'])f[n]=mix(a[n],b[n],k);f.look=extra.look||mix(a.look,b.look,k);
  const MD={w:.1,open:0,smile:0,teeth:0,tongue:0,lip:.016,y:0},ma={...MD,...A.MOUTHS[a.m]},mb={...MD,...A.MOUTHS[b.m]},m={};for(const n in MD)m[n]=mix(ma[n],mb[n],k);
  if(talk&&talk.w>0){const v={...MD,...A.MOUTHS[talk.v]};v.open=(v.open||0)*(.35+.8*talk.e);v.smile=(v.smile||0)+m.smile*.45;v.lip=m.lip;for(const n in MD)m[n]=mix(m[n],v[n],talk.w);}
  f.mouth=m;f.look=[clamp(f.look[0],-1,1),clamp(f.look[1],-1,1)];A.setFeeling(f);
  let bl=extra.shut||0;for(let c=(extra.seed||.6);c<DUR;c+=2.3+((c*7.3)%1.4)){bl=Math.max(bl,1-clamp(Math.abs(t-c)/.085));}A.blink(extra.noBlink?0:bl);};
const VIS={zero:'E E O O',poora:'O O A E O O',pen:'A M O E A E M E A A M E',nahi:'A E E',o:'A M O E E O A E E O A O F O A E A E',daant:'A M O A E A M A',mera:'E M E A E A A E A',seekh:'A O O O M E E E E E',laughA:'happy A happy E happy A',laughS:'happy A happy E happy A'};
const talkAt=(ids,t)=>{for(const id of ids){const v=VOICE[id],x=(t-v.t)*30;if(x<0||x>=v.env.length)continue;const i=Math.floor(x),e=((v.env[i]||0)+(v.env[i+1]||0))/2;if(!v.sum){let s=0;v.cum=v.env.map(q=>s+=q);v.sum=s;}const l=VIS[id].split(' ');return{v:l[Math.min(l.length-1,Math.floor(v.cum[i]/v.sum*l.length))],e,w:ss(.04,.16,e)};}return null;};
const rest={L:[.50,.0,.10],R:[-.50,.0,.10]},restA={L:[.56,-.03,.10],R:[-.56,-.03,.10]};
const act=(A,o)=>{const P={...A.POSES.relaxed};A.setPose({torso:o.torso||[0,0,0],head:o.head||[0,0,0],neck:o.neck||[0,0,0],hipL:o.hipL,hipR:o.hipR,kneeL:o.kneeL,kneeR:o.kneeR,curl:o.curl??.22,spread:o.spread??.05,lift:o.lift||0});
  const q=A===sani?rest:restA;A.reach('L',o.L||q.L,o.poleL).reach('R',o.R||q.R,o.poleR);if(o.wL)A.joints.wristL.rotation.set(...o.wL);if(o.wR)A.joints.wristR.rotation.set(...o.wR);
  A.group.position.set(...(o.p||[0,0,0]));A.group.rotation.set(0,o.ry||0,0);};
const walk=(t,f,k)=>{const a=Math.sin(t*f),b=-a;return{hipL:[-a*k,0,0],kneeL:[Math.max(0,Math.cos(t*f))*k*-0+Math.max(0,-Math.cos(t*f+.5))*0+Math.max(0,Math.sin(t*f+2.2))*k*1.1,0,0],hipR:[-b*k,0,0],kneeR:[Math.max(0,Math.sin(t*f+2.2+PI))*k*1.1,0,0],bob:Math.abs(Math.cos(t*f))*.045};};
const hold=(p,parent,pos,rot,s=1)=>{if(p.parent!==parent)parent.add(p);p.visible=true;p.position.set(...pos);p.rotation.set(...rot);p.scale.setScalar(s);};
const light=(dx,dy,dz,sun,hem,c='#FFF3E2',hs='#ffffff',hg='#F3E9DD')=>{SUN.forEach((l,i)=>{const a=i*2.4,q=.55*Math.sqrt(i/3);l.color.set(c);l.intensity=sun/4;l.userData.o=[dx+Math.cos(a)*q,dy+Math.sin(a)*q,dz+Math.sin(a*1.7)*q];});hemi.intensity=hem;hemi.color.set(hs);hemi.groundColor.set(hg);};
const shoot=(p,l,f)=>{cam.position.set(...p);cam.fov=f;cam.lookAt(...l);cam.updateProjectionMatrix();for(const s of SUN){const o=s.userData.o;s.position.set(l[0]+o[0],o[1],o[2]);s.target.position.set(l[0],1.6,0);}fill.position.set(p[0]+2,p[1],p[2]+3);fill.target.position.set(...l);rim.position.set(l[0]+3,6,-5);rim.target.position.set(l[0],2,0);};
const use=(n,bg)=>{for(const k in SET)SET[k].visible=k===n;S.background=new THREE.Color(bg);S.fog.color.set(bg);};
const shake=(t,a)=>a*Math.sin(t*61)*.6+a*Math.sin(t*37)*.4;
/* ---------- the story ---------- */
let stars=[];
function scene(t){
  sani.group.visible=abbu.group.visible=false;pNew.visible=pOld.visible=pen.visible=false;lamp.intensity=0;stars=[];fill.intensity=.7;rim.intensity=.7;
  const sT=ids=>talkAt(ids,t);
  if(t<1.1){ // the zero is drawn
    use('class','#BFE0D2');light(-3.2,8,5,2.1,1.7);pNew.draw(ss(.12,.84,t)>=.999?1:ss(.12,.84,t)*.999);hold(pNew,S,[0,1.235,1.12],[-PI/2,0,.05],1.15);
    const k=ss(.12,.84,t),a=-PI/2+2*PI*1.04*k,x=(425+104*Math.cos(a)-310)/620*.713,y=(520+146*Math.sin(a)-410)/820*.943;pen.visible=true;S.add(pen);const up=ss(.86,1.05,t);pen.position.set(x+up*.3,1.29+up*.5,1.12+y);pen.rotation.set(.5,0,-.55);pen.scale.setScalar(1.5);
    const z=mix(1,.9,t/1.1);shoot([.04,1.2+2.9*z,1.95],[.04+shake(t,t>.94?.012:0),1.2,1.17],27);return;}
  if(t<4.5){ // Sani sees it
    use('class','#BFE0D2');light(-3.2,8,5,2.1,1.7);pNew.draw(1);sani.group.visible=true;const q=ss(2.35,2.75,t);
    act(sani,{p:[0,0,.05],torso:[mix(-.07,.05,q),0,0],head:[mix(.02,.06,q),.03*Math.sin(t*2),mix(0,.08,q)],lift:.03*(1-q),L:mix([.36,.50,.50],[.35,.58,.53],q),R:mix([-.36,.50,.50],[-.35,.58,.53],q),curl:.35,wL:[0,0,.2],wR:[0,0,-.2]});
    hold(pNew,sani.joints.torso,[0,.47+.03*q,.70],[-.28,0,0],.88);
    face(sani,[[0,'shocked'],[2.5,'shocked']],t,sT(['zero','poora']),{look:[.0,kf([[1.1,.0],[1.7,0],[2.3,-.45],[3.1,-.45],[3.4,0]],t)],noBlink:t<2.1,seed:3.95});
    const pu=back((t-1.1)/.35);shoot([kf([[1.1,.0],[4.5,.35]],t)+shake(t,t<1.45?.05:0),2.45,mix(13.5,11.2,pu)-.18*(t-1.1)],[0,kf([[1.1,2.10],[4.5,2.18]],t),0],20);return;}
  if(t<17.0){ // walking home, practising excuses
    use('street','#CFEAF2');light(-4,8.5,5.5,2.35,1.75);pNew.draw(1);sani.group.visible=true;
    if(t<7.9){ const w=walk(t,10.5,.55),x=-6+1.25*(t-4.5),b=Math.sin((t-4.8)*5.2);
      act(sani,{p:[x,w.bob,1.0],ry:.62,torso:[.05,.07*Math.sin(t*10.5),0],head:[0,-.16+.06*b,.07*b],L:mix([.46,.34,.46],[.56,.66,.52],ss(-.3,.6,b)),R:[-.34,.42,.48],curl:.1,spread:.12,wL:[0,-1.1,.2],hipL:w.hipL,hipR:w.hipR,kneeL:w.kneeL,kneeR:w.kneeR});
      hold(pNew,sani.joints.torso,[-.32,.40,.72],[-.15,-.15,.10],.66);face(sani,[[4,'normal'],[4.6,'sad'],[4.9,'normal']],t,sT(['pen']),{look:[.15+.35*Math.sin(t*1.9),.12],seed:5.4});
      shoot([x+.5,2.3,13.2],[x+.22,1.75,0],23);}
    else { const X=-1.7,idea=back((t-8.9)/.3),o=ss(12.9,13.35,t),n=Math.sin((t-8.05)*9)*ss(8.0,8.2,t)*(1-ss(9.1,9.4,t)),b=Math.sin((t-9.9)*4.6)*ss(9.9,10.2,t);
      act(sani,{p:[X,.05*Math.abs(Math.sin((t-13.5)*6.5))*o*(1-ss(15.6,16,t)),1.0],ry:mix(.35,.05,ss(8.9,9.4,t)),torso:[-.04*o,0,.03*b],head:[-.05*o,.34*n,.06*b],L:mix(mix([.50,.05,.15],[.44,.98,.56],clamp(idea)*ss(8.85,9.05,t)*(1-ss(9.9,10.3,t))),mix([.5,.45,.45],[.30,.98,.52],o),ss(9.9,10.3,t)),R:mix([-.32,.42,.52],[-.30,.98,.52],o),curl:mix(.5,.15,ss(9.9,10.3,t)),spread:.1,wL:[0,mix(0,-.6,1-o),0]});
      hold(pNew,sani.joints.torso,mix([-.30,.45,.71],[0,.92,.66],o),[-.06,0,.03*b],mix(.72,1.0,o));
      // keep his mouth visible: the paper is shown beside his face while he says "O for Outstanding"
      if(o>0){pNew.position.set(mix(-.30,-.70,o),mix(.45,1.0,o),mix(.71,.54,o));pNew.rotation.set(-.04,.10*o,.08*o+.04*b);sani.reach('R',mix([-.32,.42,.52],[-.66,.58,.44],o)).reach('L',mix([.5,.45,.45],[.30,.70,.56],o),[.6,-.6,.0]);}
      face(sani,[[7.5,'normal'],[8.0,'thinking'],[8.95,'shocked'],[9.5,'happy'],[10.0,'normal'],[13.2,'happy']],t,sT(['nahi','o']),{look:t<8.9?[.5,.5]:[0,0],seed:10.9});
      const c=ss(12.7,13.3,t);shoot([X+.1+.08*(t-9),mix(2.25,2.45,c),mix(12.2,10.6,c)-.05*(t-8)],[X-.14*c,mix(1.85,2.05,c),0],mix(22,23,c));
      if(t>13.5)for(let i=0;i<9;i++){const k=(t-13.5-.05*i)/1.5;if(k>0&&k<1)stars.push([.5+.44*Math.cos(i*.72+.3)*(.45+.6*k),.40+.26*Math.sin(i*.72+.3)*(.45+.6*k),Math.sin(PI*k),i]);}
    } return;}
  if(t<33.05||(t>=34.95&&t<38.65)){ // home
    use('home','#F4D9A0');light(-3.4,8,5.5,2.0,1.7);pNew.draw(1);sani.group.visible=abbu.group.visible=true;
    const shutS=kf([[17.9,0],[18.15,1],[22.5,1],[22.7,.0],[27,0]],t);
    if(t<22.6){ const k=ss(17.25,17.8,t),tr=.012*Math.sin(t*34)*ss(18,18.4,t);
      act(sani,{p:[-.92,0,1.0],ry:.80,torso:[.06*k,0,tr],head:[.12*k,-.12,-.06*k+tr],L:mix([.3,.35,.4],[.31,.68,.76],k),R:mix([-.3,.35,.4],[-.31,.68,.76],k),curl:.3,lift:.04*k});hold(pNew,sani.joints.torso,mix([0,.38,.6],[0,.70,.95],k),[-.10,0,tr*2],.80);
      face(sani,[[17,'sad']],t,sT(['daant']),{shut:shutS,look:[.3,.3],seed:99});
      act(abbu,{p:[1.12,0,.55],ry:-.72,head:[.16,.10,0],L:restA.L,R:restA.R});face(abbu,[[17,'normal'],[18.3,'thinking'],[19.5,'normal']],t,null,{look:[-.35,-.55],seed:18.8});
      const c=ss(19.9,20.5,t);if(t<20.2)shoot([0,2.9,14.2-.1*(t-17)],[.1,2.32,.6],25);else shoot([.55,2.15,11.6-.08*(t-20)],[-.78,1.98,1.0],17.5);return;}
    if(t<28.6){
      if(t<24.7){ const k=ss(22.6,23.1,t);act(abbu,{p:[.9,0,.55],ry:-.30,head:[.16*k,.0,.05*ss(23.5,23.9,t)],L:[.29,.50,.60],R:[-.29,.50,.60],curl:.35});hold(pNew,abbu.joints.torso,[0,.53,.80],[-.35,PI,0],.66);pNew.rotation.set(.35,PI,0);
        face(abbu,[[22,'normal'],[22.9,'thinking'],[23.6,'shocked'],[23.95,'normal']],t,null,{look:[0,-.5],seed:24.4});act(sani,{p:[-1.2,0,1.1],ry:.8,head:[-.1,0,0]});face(sani,[[22,'sad']],t,null,{look:[.5,.6],seed:23.3});shoot([.35,3.5,11.5-.1*(t-22.6)],[.72,3.15,.55],19);return;}
      if(t<26.6){ const u=t-24.7,w=walk(u,8,.30),turn=ss(0,.45,u);act(abbu,{p:[.9+2.5*ss(.25,1.9,u),w.bob,.45],ry:mix(-.3,1.45,turn),head:[.1,0,0],L:[.5,.02,.2+.2*Math.sin(u*8)],R:[-.42,.18,.34],hipL:w.hipL,hipR:w.hipR,kneeL:w.kneeL,kneeR:w.kneeR});hold(pNew,abbu.joints.torso,[-.44,-.06,.44],[0,0,.1],.66);face(abbu,[[24,'normal']],t,null,{seed:25.5});
        act(sani,{p:[-.92,0,1.0],ry:.75,torso:[.04,0,0],head:[-.05,.12*ss(.3,1.6,u),0]});face(sani,[[24,'sad']],t,null,{look:[.8,.35],seed:25.9});shoot([0,2.8,14.2],[.1,2.25,.6],25);return;}
      const u=t-26.6;act(sani,{p:[-.5,0,1.0],ry:.22,torso:[.06,0,0],lift:mix(-.02,.05,ss(.8,1.1,u)),head:[.05,kf([[26.6,.25],[27.2,.25],[27.7,-.12],[28.3,.1]],t),.04],L:[.10,.38,.56],R:[-.10,.36,.58],curl:.6,wL:[0,0,.4],wR:[0,0,-.4]});
      face(sani,[[26,'sad']],t,null,{look:[kf([[26.6,.8],[27.2,.8],[27.6,-.6],[28.1,.2]],t),.1],seed:27.05});abbu.group.visible=false;shoot([-.35,2.15,10.6-.35*u],[-.48,1.98,1.0],18.5);return;}
    if(t<33.05){ const u=t-28.6,w=walk(u,8,.30*(1-ss(1.0,1.25,u))),k=ss(1.15,1.55,u),sh=ss(3.0,3.5,u);
      act(abbu,{p:[mix(3.4,.98,ss(0,1.25,u)),w.bob*(1-ss(1,1.25,u)),.55],ry:mix(-1.3,-.36,ss(.8,1.35,u)),torso:[.03*k,0,0],head:[.14*k,-.22*k,.07*sh],L:mix([.5,.02,.15],[.27,.66,.72],k),R:mix([-.38,.1,-.25],[-.30,.64,.72],k),curl:.3,hipL:w.hipL,hipR:w.hipR,kneeL:w.kneeL,kneeR:w.kneeR});
      hold(pOld,abbu.joints.torso,mix([-.30,.15,-.42],[-.02,.66,.94],k),[-.06,mix(0,-.15,k),.03*Math.sin(t*2)],.66);face(abbu,[[28,'normal'],[29.6,'normal'],[32.2,'happy']],t,sT(['mera']),{look:[mix(-.5,-.2,sh),-.35],seed:29.3});
      act(sani,{p:[-.95,0,1.05],ry:.72,torso:[-.05*ss(1.4,1.7,u),0,0],head:[-.10,.1,0],L:[.34,.30,.40],R:[-.34,.30,.40]});face(sani,[[28,'sad'],[30.0,'shocked']],t,null,{look:[.45,.25],noBlink:t>30&&t<31.5,seed:32.1});
      const c=ss(1.5,2.1,u);shoot([mix(0,.15,c),mix(2.8,2.95,c),mix(14.2,12.9,c)-.1*Math.max(0,u-2)],[mix(.1,.18,c),mix(2.25,2.45,c),.6],mix(25,24,c));return;}
    { const u=t-34.95,ha=Math.sin(t*19)*ss(.35,.6,u)*(1-ss(2.9,3.5,u)),hs=Math.sin(t*23+1)*ss(.7,.95,u)*(1-ss(3.0,3.6,u)),d=ss(.3,.6,u),e=ss(.65,.95,u);
      act(abbu,{p:[.98,0,.55],ry:-.42,torso:[-.06*d+.035*ha,0,0],head:[-.10*d+.03*ha,-.10,.06*d],L:mix(restA.L,[.10,.30,.56],d),R:mix(restA.R,[-.5,.05,.2],d),lift:.02*ha});face(abbu,[[34,'normal'],[35.15,'happy']],t,talkAt(['laughA'],t),{look:[-.5,-.35],shut:ss(.75,.9,u)*(1-ss(2.9,3.1,u)),seed:99});
      act(sani,{p:[-.90,0,1.05],ry:.50,torso:[.08*e*Math.sin(t*3),0,.03*hs],head:[-.14*e+.03*hs,.08,-.05],L:mix(rest.L,[.12,.28,.50],e),R:mix(rest.R,[-.12,.24,.52],e),lift:.02*hs,curl:.3});face(sani,[[34,'shocked'],[35.55,'happy']],t,talkAt(['laughS'],t),{look:[.5,.4],shut:ss(1.15,1.3,u)*(1-ss(3.0,3.3,u)),seed:99});
      shoot([.08,2.75,13.2-.22*u],[.12,2.42,.6],24.5);return;}
  }
  if(t<34.95){ // the two zeros side by side
    use('home','#F4D9A0');light(-3,8,7,1.8,1.9);pNew.draw(1);const u=t-33.05,k=back(u/.5),y=3.1;hold(pNew,S,[mix(-1.7,-.37,k),y-.16,3],[0,.10,.09+.02*Math.sin(t*3)],1.0);hold(pOld,S,[mix(1.7,.37,k),y+.16,2.95],[0,-.10,-.07+.02*Math.sin(t*3+1)],1.0);SET.home.visible=true;
    shoot([0,y,11.7-.18*u],[0,y,3],18);S.fog.color.set('#F4D9A0');return;}
  { // night: they study together
    use('night','#5A5F8F');light(-3,7,6,.75,1.05,'#BFD0FF','#AAB6F2','#8A6A58');fill.intensity=.55;rim.intensity=.35;lamp.position.set(1.55,2.75,1.9);lamp.intensity=5.5;sani.group.visible=abbu.group.visible=true;const u=t-38.65;
    const d=studyPaper.d,wr=ss(3.6,4.6,u);d.fillStyle='#FFFEFA';d.fillRect(0,0,300,380);d.fillStyle='#26356B';d.font='900 40px LS';d.fillText('7 x 8 =',30,120);if(wr>.5)d.fillText('56',190,120);d.fillText('9 + 6 =',30,210);d.strokeStyle='rgba(70,100,170,.4)';d.lineWidth=3;for(const y of[140,230,320]){d.beginPath();d.moveTo(20,y);d.lineTo(280,y);d.stroke();}studyPaper.t.needsUpdate=true;
    const w=Math.sin(t*13)*ss(3.3,3.5,u)*(1-ss(4.5,4.7,u)),lk=ss(.3,.7,u)*(1-ss(2.9,3.3,u)),nd=ss(4.8,5.2,u);
    act(abbu,{p:[.80,-.62,.15],ry:-.20,torso:[.07,0,0],head:[mix(.16,.06,lk),-.22,.05+.02*Math.sin(t*1.5)],L:[.42,.48,.50],R:mix([-.42,.48,.52],[-.50,.46,.62],ss(2,2.5,u)),curl:.35});face(abbu,[[38,'normal'],[42.6,'happy'],[44.6,'normal']],t,sT(['seekh']),{look:[mix(-.45,-.35,lk),mix(-.6,-.3,lk)],seed:41.9});
    act(sani,{p:[-.74,-.06,.30],ry:.16,torso:[.08,0,0],head:[mix(.16,-.04,Math.max(lk,nd)),mix(.02,.30,Math.max(lk,nd)),.05*Math.sin(t*1.3)],L:[.36,.50,.50],R:[-.12+.03*w,.50,.62],curl:.55});face(sani,[[38,'normal'],[43.2,'happy'],[45.2,'normal']],t,null,{look:[mix(.1,.55,Math.max(lk,nd)),mix(-.5,.35,Math.max(lk,nd))],seed:40.4});
    if(pen.parent!==sani.joints.palmR)sani.joints.palmR.add(pen);pen.visible=true;pen.position.set(.03,-.06,.06);pen.rotation.set(.5,0,.3);pen.scale.setScalar(.8);
    const c=ss(4.0,6.2,u);shoot([0,mix(3.1,3.3,c),mix(12.6,14.6,c)],[.05,mix(2.75,3.25,c),.5],24);}
}
/* ---------- words on screen ---------- */
const CAP=[['zero',1.25,2.5,'ZERO?','r'],['p',2.70,4.45,'POORA [ZERO?]'],['a',4.80,6.15,'ABBU, TEACHER KI [PEN]'],['b',6.15,7.85,'[KHARAB] THI!'],['n',8.05,9.6,'NAHI...'],['c',9.90,11.55,'ABBU, YEH [ZERO] NAHI'],['d',11.6,13.3,'YEH [O] HAI!'],['e',13.45,16.8,'O FOR [OUTSTANDING!]'],['f',17.9,20.2,'ABBU...'],['g',20.6,22.5,'[DAANTNA] MAT'],['h',30.1,31.3,'YEH [MERA] HAI'],['i',31.3,32.95,'[CLASS THREE] KA'],['j',39.5,41.0,'CHALO, DONO [MILKE]'],['k',41.0,42.8,'[SEEKHTE] HAIN']];
const text=(s,x,y,size,col,a,k,key='#FFD21F')=>{g2.save();g2.globalAlpha=a;g2.translate(x,y);g2.scale(k,k);g2.font=`900 ${size}px LS`;g2.textBaseline='middle';g2.textAlign='left';const parts=s.split(/(\[[^\]]*\])/).filter(Boolean).map(p=>p[0]==='['?[p.slice(1,-1),key]:[p,col]);let w=parts.reduce((n,p)=>n+g2.measureText(p[0]).width,0),X=-w/2;g2.lineJoin='round';g2.lineWidth=size*.20;g2.strokeStyle='rgba(18,20,40,.92)';let q=X;for(const p of parts){g2.strokeText(p[0],q,0);q+=g2.measureText(p[0]).width;}q=X;for(const p of parts){g2.fillStyle=p[1];g2.fillText(p[0],q,0);q+=g2.measureText(p[0]).width;}g2.restore();};
function overlay(t){
  for(const [x,y,a,i] of stars){g2.save();g2.translate(x*W,y*H);g2.rotate(t*2+i);g2.globalAlpha=a;g2.fillStyle=['#FFD21F','#FFFFFF','#FF8A3D'][i%3];g2.strokeStyle='rgba(18,20,40,.5)';g2.lineWidth=5;g2.beginPath();for(let k=0;k<10;k++){const R=(k%2?15:36)*(.6+.4*a);g2.lineTo(Math.cos(k*PI/5)*R,Math.sin(k*PI/5)*R);}g2.closePath();g2.stroke();g2.fill();g2.restore();}
  for(const [,a,b,s,c] of CAP)if(t>=a&&t<b){const k=back((t-a)/.2),f=1-ss(b-.12,b,t);let z=s.length>20?74:s.length<9?120:92;text(s,W/2,1500,z,c==='r'?'#FF4B47':'#fff',f,.7+.3*k);}
  const e=ss(43.3,43.5,t);if(e){text('HAARNA BURA NAHI.',W/2,330,92,'#fff',ss(43.3,43.5,t),.7+.3*back((t-43.3)/.25));const q=ss(44.5,44.7,t);if(q){text('[AKELE] HAARNA',W/2,462,104,'#fff',q,.7+.3*back((t-44.5)/.25));text('BURA HAI.',W/2,582,104,'#fff',q,.7+.3*back((t-44.5)/.25));}}
  const fl=Math.max(.5*(1-clamp(Math.abs(t-4.5)/.1)),.5*(1-clamp(Math.abs(t-17)/.1)));if(fl>0){g2.fillStyle=`rgba(255,250,235,${fl})`;g2.fillRect(0,0,W,H);}
  const bl=Math.max(1-clamp(Math.abs(t-38.65)/.22),ss(47.1,47.55,t));if(bl>0){g2.fillStyle=`rgba(14,16,36,${bl})`;g2.fillRect(0,0,W,H);}
}
window.frame=(t,q=.95)=>{scene(t);r.render(S,cam);g2.globalAlpha=1;g2.drawImage(r.domElement,0,0,W,H);overlay(t);return out.toDataURL('image/jpeg',q);};
await document.fonts.load('900 50px LS');await document.fonts.load('800 50px LS');SET.class.userData.board();pNew.draw();pOld.draw();window.ready=true;
