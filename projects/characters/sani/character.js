// SANI - original cartoon character, three.js code only (no models, no images, no random values).
// He faces +z. HIS left = +x (right side of the picture from the front). Feet on y=0, about 3.2 units tall.
// createSani() -> { group, setFeeling, setMouth, setPose, lookAt, blink, openBag, holdItem, joints }
import * as THREE from '../../../shared/vendor/three/three.module.min.js';
export { THREE };

export const COLORS = { skin:'#DDAB86', skinDark:'#B57A55', lip:'#BF7564', hair:'#1C1A19', jacket:'#BDBDBA', rib:'#A9A9A6',
  shirt:'#D9B999', navy:'#1F2A44', shoe:'#F4F3F0', sole:'#9C9C9C', bag:'#F28C28', bagDark:'#D2711A',
  iris:'#4A2A18', silver:'#D5D9DE', frame:'#26262B' };

const V = (x,y,z) => new THREE.Vector3(x,y,z);
const clamp = (x,a=0,b=1) => Math.min(b,Math.max(a,x));
const ss = (a,b,x) => { const t=clamp((x-a)/(b-a)); return t*t*(3-2*t); };
const mix = (a,b,t) => a+(b-a)*t;

/* ---------- head surface: everything on the face is placed with these ---------- */
const HB = .665;
const ha = y => .590*(1+.035*ss(.10,-.18,y)-.05*ss(-.2,-.62,y))*(1-.03*ss(.2,.6,y));
const hc = y => .570*(1-.03*ss(-.1,-.65,y));
const ring = y => Math.sqrt(Math.max(0,1-(y/HB)**2))**mix(.86,.60,ss(0,.3,y));
function headPoint(yaw,y,off=0){
  const r=ring(y),x=ha(y)*r*Math.sin(yaw),z=hc(y)*r*Math.cos(yaw);
  return V(x,y,z).addScaledVector(headNormal(x,y,z),off);
}
function headNormal(x,y,z){ return V(x/ha(y)**2,y/(HB*HB)*1.0,z/hc(y)**2).normalize(); }
function faceZ(x,y){ const r=ring(y),s=clamp(x/(ha(y)*r),-1,1); return hc(y)*r*Math.sqrt(1-s*s); }
function facePoint(x,y,off=0){ const z=faceZ(x,y); return V(x,y,z).addScaledVector(headNormal(x,y,z),off); }

const MOUTH_Y=-.335;
// how far the jaw moves each point down
const jawWeight = (y,z) => ss(MOUTH_Y+.03,MOUTH_Y-.24,y)*ss(-.35,.35,z);

function shell(offset,{nu=300,nv=230}={}){   // head-shaped skin with any thickness
  const p=[],idx=[];
  for(let j=0;j<=nv;j++){ const y=-HB*Math.cos(Math.PI*j/nv)*.99999;
    for(let i=0;i<=nu;i++){ const yaw=-Math.PI+2*Math.PI*i/nu,q=headPoint(yaw,y,0),o=offset(yaw,y,q); 
      const n=headNormal(q.x,q.y,q.z); q.addScaledVector(n,o.t??o); if(o.dy)q.y+=o.dy; if(o.dz)q.z+=o.dz; p.push(q.x,q.y,q.z);} }
  const w=nu+1; for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*w+i; idx.push(a,a+1,a+w,a+1,a+w+1,a+w);}
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(p,3)); g.setIndex(idx); smooth(g,nu,nv); return g;
}
function smooth(g,nu,nv){ g.computeVertexNormals(); const n=g.attributes.normal,w=nu+1;   // hide the seam at the back
  for(let j=0;j<=nv;j++){const a=j*w,b=a+nu,v=V(n.getX(a)+n.getX(b),n.getY(a)+n.getY(b),n.getZ(a)+n.getZ(b)).normalize();n.setXYZ(a,v.x,v.y,v.z);n.setXYZ(b,v.x,v.y,v.z);} n.needsUpdate=true; }

/* ---------- small shape helpers ---------- */
const mat = (c,o={}) => new THREE.MeshStandardMaterial({color:c,roughness:.82,metalness:0,...o});
function add(parent,geo,m,pos,rot,scl){ const o=new THREE.Mesh(geo,m); if(pos)o.position.copy(pos); if(rot)o.rotation.set(...rot); if(scl)o.scale.set(...scl); o.castShadow=o.receiveShadow=true; parent.add(o); return o; }
const ball = (r,a=40,b=28) => new THREE.SphereGeometry(r,a,b);
function taper(points,radii,{seg=36,sides=18,flat=1}={}){  // rounded tube with changing thickness
  const c=new THREE.CatmullRomCurve3(points),fr=c.computeFrenetFrames(seg,false),p=[],idx=[];
  const R=t=>{const k=t*(radii.length-1),i=Math.min(radii.length-2,Math.floor(k));return mix(radii[i],radii[i+1],ss(0,1,k-i));};
  for(let i=0;i<=seg;i++){const t=i/seg,q=c.getPoint(t),r=R(t);
    for(let j=0;j<=sides;j++){const a=j/sides*2*Math.PI,v=q.clone().addScaledVector(fr.normals[i],Math.cos(a)*r).addScaledVector(fr.binormals[i],Math.sin(a)*r*flat);p.push(v.x,v.y,v.z);}}
  const w=sides+1;for(let i=0;i<seg;i++)for(let j=0;j<sides;j++){const a=i*w+j;idx.push(a,a+1,a+w,a+1,a+w+1,a+w);}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(idx);smooth(g,sides,seg);return g;
}
function rope(parent,points,radii,m,o){ const g=new THREE.Group(); parent.add(g); add(g,taper(points,radii,o),m);
  add(g,ball(radii[0],24,16),m,points[0]); add(g,ball(radii.at(-1),24,16),m,points.at(-1)); return g; }
function roundBox(w,h,d,r){ const s=new THREE.Shape(),x=w/2-r,y=h/2-r; s.absarc(x,y,r,0,Math.PI/2);s.absarc(-x,y,r,Math.PI/2,Math.PI);s.absarc(-x,-y,r,Math.PI,1.5*Math.PI);s.absarc(x,-y,r,1.5*Math.PI,2*Math.PI);
  const b=Math.min(d*.3,.035),g=new THREE.ExtrudeGeometry(s,{depth:d-2*b,bevelEnabled:true,bevelSize:b,bevelThickness:b,bevelOffset:-b,bevelSegments:6,curveSegments:14}); g.translate(0,0,-(d-2*b)/2); return g; }

/* ---------- jacket surface ---------- */
const TY=[0,.06,.2,.45,.7,.85,.95,1.02,1.07], TR=[.375,.405,.42,.425,.435,.42,.365,.28,.20], TZ=.74;
function torsoR(y){ let i=0; while(i<TY.length-2&&y>TY[i+1])i++; const t=clamp((y-TY[i])/(TY[i+1]-TY[i]));
  const m=k=>k<=0||k>=TY.length-1?0:(TR[k+1]-TR[k-1])/(TY[k+1]-TY[k-1]),h=TY[i+1]-TY[i],t2=t*t,t3=t2*t;
  return (2*t3-3*t2+1)*TR[i]+(t3-2*t2+t)*h*m(i)+(-2*t3+3*t2)*TR[i+1]+(t3-t2)*h*m(i+1); }
function torsoPoint(x,y,off=0,back=false){ const r=torsoR(y),s=clamp(x/r,-1,1),z=TZ*r*Math.sqrt(1-s*s)*(back?-1:1); const n=V(x,0,z/(TZ*TZ)).normalize(); return V(x,y,z).addScaledVector(n,off); }

export function createSani(){
  const M={}; for(const k in COLORS)M[k]=mat(COLORS[k]); M.hair.roughness=.7; M.skin.roughness=.7; M.skinDark.roughness=.7;
  M.silver=mat(COLORS.silver,{metalness:.35,roughness:.3}); M.frame.roughness=.4; M.shoe.roughness=.6;
  M.white=mat('#FFFFFF',{roughness:.25}); M.iris.roughness=.3; M.pupil=mat('#0B0807',{roughness:.2}); M.shine=new THREE.MeshBasicMaterial({color:'#fff'});
  M.cavity=mat('#4A1517',{side:2}); M.teeth=mat('#FBF8F1',{side:2,roughness:.4}); M.tongue=mat('#C9605C',{side:2}); M.skin.side=THREE.DoubleSide;
  M.lens=new THREE.MeshStandardMaterial({color:'#EAF4FF',transparent:true,opacity:.07,roughness:.1,depthWrite:false});
  const J={},root=new THREE.Group(); root.name='Sani';
  const joint=(n,p,x,y,z)=>{const g=new THREE.Group();g.position.set(x,y,z);p.add(g);J[n]=g;return g;};

  /* legs + shoes */
  const hips=joint('hips',root,0,.90,0);
  add(hips,ball(.318),M.navy,V(0,.05,0),null,[1,.56,.76]); add(hips,ball(.2),M.navy,V(0,-.06,0),null,[.9,.9,.85]);
  for(const [n,s] of [['L',1],['R',-1]]){
    const hip=joint('hip'+n,hips,.160*s,.02,0); rope(hip,[V(0,0,0),V(.005*s,-.19,.005),V(0,-.37,0)],[.168,.158,.145],M.navy);
    const knee=joint('knee'+n,hip,0,-.37,0); rope(knee,[V(0,0,0),V(0,-.15,0),V(0,-.30,0)],[.15,.143,.138],M.navy);
    add(knee,new THREE.TorusGeometry(.125,.026,16,40),M.navy,V(0,-.335,0),[Math.PI/2,0,0]);
    const a=joint('ankle'+n,knee,0,-.39,0); a.rotation.y=.16*s;
    add(a,ball(.15),M.shoe,V(0,-.02,.0),null,[.92,.85,1.0]); add(a,ball(.16),M.shoe,V(0,-.055,.14),null,[.93,.62,1.3]);
    const sole=add(a,ball(.2,48,24),M.sole,V(0,-.115,.085),null,[.82,.27,1.42]); sole.geometry=sole.geometry.clone();
    const sp=sole.geometry.attributes.position; for(let i=0;i<sp.count;i++)sp.setY(i,clamp(sp.getY(i),-.16,.12)); sole.geometry.computeVertexNormals();
    for(let i=0;i<3;i++) rope(a,[V(-.045,.022-.018*i,.15+.055*i),V(0,.036-.018*i,.155+.055*i),V(.045,.022-.018*i,.15+.055*i)],[.010,.010],M.sole,{seg:10,sides:8});
  }

  /* jacket */
  const torso=joint('torso',hips,0,.06,0); torso.scale.setScalar(.86);
  { const pts=[new THREE.Vector2(.001,-.01),new THREE.Vector2(.30,-.01)]; for(let i=0;i<=60;i++){const y=1.07*i/60;pts.push(new THREE.Vector2(torsoR(y),y));}
    add(torso,new THREE.LatheGeometry(pts,72),M.jacket,null,null,[1,1,TZ]); }
  add(torso,new THREE.TorusGeometry(.392,.042,18,72),M.rib,V(0,.03,0),[Math.PI/2,0,0],[1,TZ,1.35]);
  const line=(f,r,m,a=0,b=1,n=24)=>add(torso,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({length:n+1},(_,i)=>f(mix(a,b,i/n)))),60,r,10),m);
  line(t=>torsoPoint(0,mix(.0,.80,t),.004),.013,M.silver); for(const s of[-1,1])line(t=>torsoPoint(.032*s,mix(.0,.80,t),.0),.009,M.rib);
  add(torso,roundBox(.035,.075,.02,.012),M.silver,torsoPoint(0,.765,.022));
  // neck, beige shirt collar (V opening) and wide ribbed jacket collar
  add(torso,new THREE.CylinderGeometry(.155,.175,.34,40),M.skin,V(0,1.10,.0));
  const wedge=(y0,y1,w,off,m)=>{const g=new THREE.BufferGeometry(),p=[],ix=[],A=24,B=20;for(let j=0;j<=B;j++)for(let i=0;i<=A;i++){const v=j/B,q=torsoPoint((i/A*2-1)*w*v**.85,mix(y0,y1,v),off);p.push(q.x,q.y,q.z);}
    for(let j=0;j<B;j++)for(let i=0;i<A;i++){const k=j*(A+1)+i;ix.push(k,k+1,k+A+1,k+1,k+A+2,k+A+1);}g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();add(torso,g,m);};
  wedge(.79,1.065,.19,.012,M.shirt); wedge(.90,1.066,.085,.018,M.skin); M.shirt.side=2;
  for(const s of[-1,1]) rope(torso,[V(.168*s,1.13,-.02),V(.155*s,1.10,.11),V(.095*s,1.01,.225),V(.012*s,.90,.292)],[.026,.026,.026,.02],M.shirt,{});
  for(const s of[-1,1]) rope(torso,[V(0,1.10,-.2),V(.17*s,1.09,-.12),V(.215*s,1.05,.05),V(.15*s,.94,.235),V(.012*s,.80,.318)],[.05,.055,.058,.052,.03],M.rib,{seg:48});
  /* arms + hands */
  for(const [n,s] of [['L',1],['R',-1]]){
    const sh=joint('shoulder'+n,torso,.36*s,.85,0); rope(sh,[V(0,0,0),V(.015*s,-.2,0),V(0,-.42,0)],[.15,.138,.122],M.jacket);
    const el=joint('elbow'+n,sh,0,-.42,0); rope(el,[V(0,0,0),V(0,-.17,0),V(0,-.33,0)],[.122,.118,.108],M.jacket);
    add(el,new THREE.CylinderGeometry(.096,.09,.075,36),M.rib,V(0,-.385,0)); add(el,new THREE.TorusGeometry(.078,.02,14,36),M.rib,V(0,-.415,0),[Math.PI/2,0,0]);
    const wr=joint('wrist'+n,el,0,-.42,0); add(wr,new THREE.CylinderGeometry(.056,.06,.10,24),M.skin,V(0,-.01,0));
    add(wr,ball(.098),M.skin,V(0,-.115,0),null,[.60,1.0,.92]);            // palm, thumb side = +z
    const len=[.105,.125,.118,.09],zs=[.062,.022,-.020,-.060]; J['fingers'+n]=[];
    zs.forEach((z,i)=>{const f=new THREE.Group();f.position.set(0,-.175+.012*Math.abs(i-1.3),z);wr.add(f);J['fingers'+n].push(f);
      rope(f,[V(0,0,0),V(-.006*s,-len[i]*.5,0),V(-.016*s,-len[i],0)],[.028,.026,.022],M.skin,{seg:12,sides:14});});
    const th=new THREE.Group();th.position.set(0,-.085,.07);wr.add(th);J['thumb'+n]=th; rope(th,[V(0,0,0),V(0,-.05,.038),V(0,-.105,.045)],[.034,.030,.024],M.skin,{seg:12,sides:14});
    J['palm'+n]=new THREE.Group();J['palm'+n].position.set(-.06*s,-.16,0);wr.add(J['palm'+n]);
  }

  /* orange bag on HIS right hip, strap from his left shoulder */
  { const pts=[],N=18; for(let i=0;i<=N;i++){const t=i/N;pts.push(torsoPoint(mix(.245,-.27,t),mix(.955,.10,t),.022));}
    const back=[]; for(let i=0;i<=N;i++){const t=i/N;back.push(torsoPoint(mix(.245,-.385,t),mix(.955,.16,t),.022,true));}
    const loop=[...pts,V(-.40,.07,.20),V(-.465,.09,.02),...back.reverse(),V(.25,1.035,-.1),V(.25,1.05,0),V(.25,1.03,.1)];
    const c=new THREE.CatmullRomCurve3(loop,true),n=220,w=.036,th=.011,p=[],idx=[];
    for(let i=0;i<=n;i++){const u=i/n,q=c.getPointAt(u%1),t=c.getTangentAt(u%1); let out=V(q.x,Math.max(0,q.y-.93)*6,q.z*1.5).normalize(); const side=t.clone().cross(out).normalize(); out=side.clone().cross(t).normalize();
      for(const [a,b] of [[-1,-1],[-1,1],[1,1],[1,-1]]){const v=q.clone().addScaledVector(side,a*w).addScaledVector(out,b*th);p.push(v.x,v.y,v.z);} }
    for(let i=0;i<n;i++)for(let k=0;k<4;k++){const a=i*4+k,b=i*4+(k+1)%4;idx.push(a,b,a+4,b,b+4,a+4);}
    let g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(idx);g=g.toNonIndexed();g.computeVertexNormals();const m=M.bagDark.clone();m.side=2;add(torso,g,m); }
  const bag=joint('bag',torso,-.30,-.14,.375); bag.rotation.set(0,-.42,.02);
  add(bag,roundBox(.40,.34,.15,.06),M.bag); add(bag,roundBox(.34,.02,.10,.009),M.cavity,V(0,.168,0));
  const flap=joint('flap',bag,0,.172,-.055); add(flap,roundBox(.415,.21,.028,.06),M.bagDark,V(0,-.095,.146)); add(flap,roundBox(.40,.028,.16,.012),M.bagDark,V(0,.008,.068));
  add(flap,roundBox(.06,.05,.02,.014),M.silver,V(0,-.165,.166)); J.bagSlot=new THREE.Group();J.bagSlot.position.set(0,.18,0);bag.add(J.bagSlot);

  /* ---------- head ---------- */
  const neck=joint('neck',torso,0,1.17,0); const head=joint('head',neck,0,.575,.03); head.scale.setScalar(1.06);
  const moving=[];  // parts that follow the jaw
  const keep=m=>{m.userData.base=m.geometry.attributes.position.array.slice();moving.push(m);return m;};
  { const m=keep(add(head,shell(()=>0),M.skin.clone())),q=m.geometry.attributes.position,c=[]; m.material.vertexColors=true;
    for(let i=0;i<q.count;i++){const k=q.getZ(i)>0?1-ss(.02,.17,Math.hypot((Math.abs(q.getX(i))-.345)*.85,(q.getY(i)+.185)*1.15)):0;c.push(1,1-.20*k,1-.17*k);}
    m.geometry.setAttribute('color',new THREE.Float32BufferAttribute(c,3)); }
  // hair: close on the sides, full on top, brushed up and to his left
  const hairLine=yaw=>{const a=Math.abs(yaw);return a<.55?.480-.02*ss(0,.55,a):a<1.0?mix(.460,.30,ss(.55,1.0,a)):mix(.30,.07,ss(1.0,1.36,a));};
  add(head,shell((yaw,y,q)=>{const a=Math.abs(yaw),line=hairLine(yaw),m=Math.max(ss(line-.022,line+.03,y),ss(1.66,1.84,a)*ss(-.40,-.30,y-.13*ss(2.6,1.7,a))),top=ss(.30,.58,y);return {t:mix(-.03,mix(.034,.075,top),m)};}),M.hair);
  const lock=(x,z,len,r,lift,turn)=>{const at=(px,pz,o)=>{const d=Math.min(.98,Math.hypot(px/.59,pz/.57));return V(px,HB*Math.sqrt(1-d**(2/.60))+o,pz);};
    const dx=Math.cos(turn)*len,dz=Math.sin(turn)*len;
    add(head,ball(r*.74,28,20),M.hair,at(x,z,-.012));add(head,taper([at(x,z,-.012),at(x+dx*.22,z+dz*.22,.055+lift*.35),at(x+dx*.7,z+dz*.7,.06+lift*.6),at(x+dx,z+dz,.05+lift*.45)],[r*.74,r*.98,r*.8,.006],{seg:34,sides:20,flat:.85}),M.hair);};
  // three rows, each lock starts behind the hairline and sweeps up and over to HIS left
  [[-.10,-.10,.34,.14,.02,-1.0],[.08,-.12,.32,.14,.02,-1.1],[-.26,-.06,.34,.13,.0,-1.0],[.24,-.08,.28,.125,.0,-1.2],
   [-.30,.16,.36,.125,.03,-.85],[-.15,.17,.38,.14,.055,-.9],[.02,.17,.38,.14,.06,-.95],[.18,.15,.34,.13,.04,-1.05],[.30,.10,.28,.115,.01,-1.2],
   [-.335,.375,.37,.105,.02,-.75],[-.225,.405,.40,.118,.055,-.80],[-.10,.435,.42,.125,.08,-.85],[.035,.440,.42,.125,.085,-.90],[.165,.420,.39,.118,.065,-1.0],[.28,.375,.33,.105,.03,-1.15]].forEach(a=>lock(...a));

  // ears
  for(const s of[-1,1]){const e=new THREE.Group();e.position.set(.600*s,-.05,-.03);e.rotation.set(0,-.35*s,-.08*s);head.add(e);
    add(e,ball(.12),M.skin,V(0,0,0),null,[.42,1.12,.78]);add(e,new THREE.TorusGeometry(.082,.022,14,40),M.skin,V(.032*s,.012,0),[0,Math.PI/2,0],[.85,1.22,1]);add(e,ball(.05),M.skinDark,V(.03*s,0,.005),null,[.35,1.1,.8]);}

  // eyes (white ball, iris, pupil, one shine) with lids
  const eyes=[]; const cap=(r,t)=>{const g=new THREE.SphereGeometry(r,40,20,0,2*Math.PI,0,t);g.rotateX(Math.PI/2);return g;};
  for(const s of[1,-1]){const g=new THREE.Group(),x=.226*s,y=.02;g.position.set(x,y,faceZ(x,y)-.055);g.rotation.y=.20*s;g.scale.set(1.13,1.22,.74);head.add(g);
    add(g,ball(.148,48,32),M.white); const look=new THREE.Group();g.add(look);
    const ir=add(look,cap(.1505,.70),M.iris),pu=add(look,cap(.1525,.43),M.pupil),sh=add(look,cap(.1545,.13),M.shine);sh.rotation.set(-.27,.24,0);const s2=add(look,cap(.1545,.065),M.shine);s2.rotation.set(.27,-.24,0);s2.castShadow=false;for(const o of[ir,pu,sh])o.castShadow=false;
    const lid=(r)=>new THREE.SphereGeometry(r,48,24,0,2*Math.PI,0,Math.PI/2); const upG=new THREE.Group(),loG=new THREE.Group();g.add(upG,loG);
    const up=add(upG,lid(.158),M.skin),lo=add(loG,lid(.157),M.skin); lo.scale.y=-1; const lash=add(up,new THREE.TorusGeometry(.157,.0065,10,72),M.hair,null,[Math.PI/2,0,0]);lash.castShadow=false; eyes.push({s,g,look,upG,loG,up,lo,ir,pu});}
  // nose
  add(head,taper([facePoint(0,.05,-.03),facePoint(0,-.05,.006),facePoint(0,-.135,.030)],[.03,.036,.048],{seg:24}),M.skin);
  add(head,ball(.060),M.skin,facePoint(0,-.14,.034),null,[1.05,.86,.95]); for(const s of[-1,1])add(head,ball(.034),M.skin,facePoint(.050*s,-.155,.016),null,[1,.82,1]);
  // eyebrows
  const brows=[1,-1].map(s=>{const g=new THREE.Group();head.add(g);return{s,g};});
  // glasses: dark top edge, thin silver sides, clear lenses
  { const gl=joint('glasses',head,0,0,0),W=.214,H=.184,cy=.018,R=.085;
    for(const s of[1,-1]){const l=new THREE.Group();l.position.set(.242*s,cy,.648);l.rotation.y=.20*s;gl.add(l);
      const arc=(cx,cyy,a,b)=>Array.from({length:7},(_,i)=>{const t=mix(a,b,i/6);return V(cx+Math.cos(t)*R,cyy+Math.sin(t)*R,0);});
      const low=[V(-W,H-R,0),...arc(-W+R,-H+R,Math.PI,1.5*Math.PI),...arc(W-R,-H+R,1.5*Math.PI,2*Math.PI),V(W,H-R,0)],top=[V(-W,H-R,0),...arc(-W+R,H-R,Math.PI,Math.PI/2),...arc(W-R,H-R,Math.PI/2,0),V(W,H-R,0)];
      add(l,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(low,false,'centripetal'),120,.0095,12),M.silver); add(l,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(top,false,'centripetal'),120,.0185,14),M.frame);
      const sp=new THREE.Shape();sp.absarc(W-R,H-R,R,0,Math.PI/2);sp.absarc(-W+R,H-R,R,Math.PI/2,Math.PI);sp.absarc(-W+R,-H+R,R,Math.PI,1.5*Math.PI);sp.absarc(W-R,-H+R,R,1.5*Math.PI,2*Math.PI);
      const le=add(l,new THREE.ShapeGeometry(sp,16),M.lens);le.castShadow=le.receiveShadow=false;
      add(gl,new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(.450*s,cy+.085,.606),V(.525*s,cy+.085,.55),V(.600*s,cy+.082,.36),V(.628*s,cy+.075,.08),V(.615*s,cy+.03,-.06)]),60,.0135,12),M.silver);}
    add(gl,new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(V(-.040,cy+.06,.690),V(0,cy+.095,.712),V(.040,cy+.06,.690)),24,.0125,12),M.silver); }

  J.glasses.traverse(o=>{o.castShadow=false;});
  /* mouth: rebuilt from numbers, always sits on the face */
  const wipe=g=>{g.traverse(o=>{if(o.geometry)o.geometry.dispose();});g.clear();};
  const mouth=new THREE.Group();head.add(mouth);
  function buildMouth({w=.1,open=0,smile=0,teeth=0,tongue=0,lip=.016,drop=0,y=0}){
    wipe(mouth); const jaw=drop||open*.78,N=40,up=[],lo=[],cy=MOUTH_Y+y;
    for(let i=0;i<=N;i++){const u=i/N*2-1,x=u*w,k=Math.sqrt(Math.max(0,1-u*u)),c=smile*(u*u); // corner lift
      up.push([x,cy+c+open*.22*k+.006*(1-Math.abs(u))]); lo.push([x,cy+c-open*.78*k]);}
    const P=(x,y,o)=>{const yy=y>cy?y:cy+(y-cy)*.35,p=facePoint(x,yy,o);p.y+=y-yy;return p;};  // follow the opened jaw
    const sheet=(a,b,o,m)=>{const g=new THREE.BufferGeometry(),p=[],ix=[],R=6;for(let j=0;j<=R;j++)for(let i=0;i<a.length;i++){const q=P(mix(a[i][0],b[i][0],j/R),mix(a[i][1],b[i][1],j/R),o);p.push(q.x,q.y,q.z);}
      const n=a.length;for(let j=0;j<R;j++)for(let i=0;i<n-1;i++){const k=j*n+i;ix.push(k,k+n,k+1,k+1,k+n,k+n+1);}g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();const o2=add(mouth,g,m);o2.castShadow=false;return o2;};
    if(open>.008){ sheet(up,lo,.007,M.cavity);
      if(teeth){const t=up.map(([x,y],i)=>[x*.94,Math.max(y-teeth,lo[i][1]+.004)]);sheet(up.map(([x,y])=>[x*.94,y]),t,.012,M.teeth);}
      if(tongue){const t=lo.map(([x,y])=>{const u=x/w;return[x*.72,cy+smile*u*u-open*.78+open*tongue*Math.sqrt(Math.max(0,1-u*u))];});sheet(t,lo.map(([x,y])=>[x*.72,y+.004]),.010,M.tongue);} }
    const L=a=>a.map(([x,y])=>P(x,y,.004)); const rad=k=>Array.from({length:9},(_,i)=>k*(.42+.58*Math.sin(Math.PI*i/8)));
    rope(mouth,L(up),rad(lip*.9),M.lip,{seg:44,sides:14}); rope(mouth,L(lo),rad(lip*1.15),M.lip,{seg:44,sides:14});
    if(open<=.008){const a=up.map(([x,y])=>P(x*.98,y-.006,.0165));add(mouth,taper(a,[.003,.005,.003],{seg:40,sides:8}),M.cavity);}
    for(const m of moving){const b=m.userData.base,p=m.geometry.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,b[i*3+1]-jaw*.55*jawWeight(b[i*3+1],b[i*3+2]));p.needsUpdate=true;m.geometry.computeVertexNormals();}
  }

  /* ---------- controls ---------- */
  const MOUTHS={closed:{w:.098,smile:.006},smile:{w:.120,smile:.036,lip:.015},A:{w:.098,open:.135,teeth:.03,tongue:.38},E:{w:.125,open:.065,teeth:.034,smile:.018},O:{w:.062,open:.115,lip:.019},M:{w:.088,lip:.013},F:{w:.095,open:.034,teeth:.03},
    happy:{w:.126,open:.115,teeth:.036,tongue:.4,smile:.04},shock:{w:.098,open:.190,tongue:.3,teeth:.022,lip:.018},sad:{w:.104,smile:-.040,y:.020},think:{w:.072,smile:-.004}};
  // brow: y height, tilt (+ = inner end up), arch | eye: up/lo lid edge in degrees, iris size
  const FEEL={normal:{m:'smile',y:0,tilt:-.01,arch:.03,up:46,lo:40,iris:1},happy:{m:'happy',y:.025,tilt:0,arch:.045,up:52,lo:20,iris:1},shocked:{m:'shock',y:.050,tilt:.015,arch:.055,up:80,lo:75,iris:.78},
    sad:{m:'sad',y:.022,tilt:.085,arch:.0,up:27,lo:36,iris:1.02,lidTilt:.30,look:[0,-.30]},thinking:{m:'think',y:.03,tilt:-.01,arch:.03,up:40,lo:34,iris:1,one:.05,look:[.45,.35]}};
  let feel=FEEL.normal,blinkV=0;
  function lids(){ const r=Math.PI/180; for(const e of eyes){const u=mix(feel.up,-28,blinkV),l=mix(feel.lo,28,blinkV); e.up.rotation.x=-u*r; e.lo.rotation.x=l*r; e.upG.rotation.z=-(feel.lidTilt||0)*e.s; } }
  const api={group:root,joints:J,
    setMouth(s){buildMouth(typeof s==='string'?MOUTHS[s]:s);return api;},
    FEEL:null,MOUTHS,POSES:null,
    setFeeling(n){feel=typeof n==='string'?FEEL[n]:n;api.setMouth(feel.mouth||feel.m);for(const b of brows){wipe(b.g);const up=(feel.one&&b.s>0?feel.one:0),pts=[],N=8;
        for(let i=0;i<=N;i++){const t=i/N,x=mix(.075,.385,t)*b.s,y=.272+feel.y+up+feel.tilt*(1-2*t)+feel.arch*Math.sin(Math.PI*Math.min(1,t*1.05))-.03*t*t;pts.push(facePoint(x,y,.03));}
        rope(b.g,pts,[.020,.028,.027,.020,.009],M.hair,{seg:36,sides:16});}
      for(const e of eyes){const k=feel.iris;if(e.k===k)continue;e.k=k;e.ir.geometry.dispose();e.pu.geometry.dispose();e.ir.geometry=cap(.1505,.70*k);e.pu.geometry=cap(.1525,.43*k);} lids(); const l=feel.look||[0,0];api.lookAt(...l);return api;},
    lookAt(x,y){for(const e of eyes)e.look.rotation.set(-y*.6,x*.6-.20*e.s*.75,0);return api;},   // -1..1, x+ = his left
    blink(v){blinkV=clamp(v);lids();return api;},
    openBag(v){J.flap.rotation.x=-clamp(v)*2.1;return api;},
    holdItem(o,hand='R'){const p=J['palm'+hand];p.clear();if(o)p.add(o);return api;},
    setPose(n){const P=typeof n==='string'?POSES[n]:n;for(const k of['neck','head','torso','hips','shoulderL','shoulderR','elbowL','elbowR','wristL','wristR','hipL','hipR','kneeL','kneeR'])J[k].rotation.set(...(P[k]||[0,0,0]));
      const b=P.lift||0;J.shoulderL.position.y=J.shoulderR.position.y=.85+b;
      for(const h of['L','R']){const s=h==='L'?1:-1;J['fingers'+h].forEach((f,i)=>f.rotation.set((1.4-i)*-(P.spread??.05),0,-s*(P.curl??.22)));J['thumb'+h].rotation.set(-(P.spread??.05)*2.2,0,-s*.2);}return api;}};
  const POSES={
    relaxed:{shoulderL:[.03,0,.17],shoulderR:[.02,0,-.24],elbowL:[-.22,0,-.05],elbowR:[-.16,0,.02]},
    shocked:{torso:[-.05,0,0],head:[-.03,0,0],lift:.03,shoulderL:[-.35,0,.62],shoulderR:[-.35,0,-.62],elbowL:[-.55,0,1.78],elbowR:[-.55,0,-1.78],wristL:[0,-1.5,.1],wristR:[0,1.5,-.1],spread:.24,curl:-.05},
    sad:{torso:[.09,0,0],neck:[.16,0,0],head:[.10,0,.05],lift:-.06,shoulderL:[-.10,0,.07],shoulderR:[-.08,0,-.20],elbowL:[-.12,0,-.04],elbowR:[-.10,0,0],curl:.3},
    thinking:{head:[0,.12,-.06],shoulderL:[-.55,0,.10],elbowL:[-2.15,0,-.45],wristL:[0,0,0],shoulderR:[0,0,-.24],elbowR:[-.2,0,0],curl:.5},
    wave:{shoulderL:[0,0,1.0],elbowL:[-.2,0,1.5],wristL:[0,-1.5,0],shoulderR:[.02,0,-.24],elbowR:[-.16,0,.02],spread:.16,curl:0}};
  // reach(hand, [x,y,z] in chest space, [elbow direction]) bends the arm so the palm gets there
  api.reach=(h,t,pole)=>{const s=h==='L'?1:-1,A=.42,B=.55,sh=J['shoulder'+h],T=V(...t).sub(sh.position),d=Math.min(A+B-.004,Math.max(.2,T.length())),th=Math.PI-Math.acos(clamp((A*A+B*B-d*d)/(2*A*B),-1,1));
    const a=V(0,-A-B*Math.cos(th),B*Math.sin(th)).normalize(),dn=V(0,-1,0),b=dn.clone().addScaledVector(a,-dn.dot(a));if(b.length()<1e-4)b.set(0,0,-1);b.normalize();
    const a2=T.normalize(),p=pole?V(...pole):V(.55*s,-.7,-.35),b2=p.addScaledVector(a2,-p.dot(a2)).normalize();
    const m=new THREE.Matrix4().makeBasis(a,b,a.clone().cross(b)),m2=new THREE.Matrix4().makeBasis(a2,b2,a2.clone().cross(b2));
    sh.quaternion.setFromRotationMatrix(m2.multiply(m.transpose()));J['elbow'+h].rotation.set(-th,0,0);return api;};
  api.FEEL=FEEL;api.POSES=POSES;
  api.setPose('relaxed').setFeeling('normal').openBag(0);
  return api;
}

/* warm sun from the upper left with a soft shadow + soft fill */
export function addLights(scene,{x=0,size=5}={}){
  scene.add(new THREE.HemisphereLight('#FFFFFF','#F3E9DD',1.75));
  const fill=new THREE.DirectionalLight('#FFF6EC',.75);fill.position.set(x+4,1.5,9);scene.add(fill);
  const rim=new THREE.DirectionalLight('#FFE2B8',.9);rim.position.set(x+3,6,-6);scene.add(rim);
  const N=12;for(let i=0;i<N;i++){const a=i*2.399,r=1.7*Math.sqrt(i/(N-1)),l=new THREE.DirectionalLight('#FFF3E2',2.1/N);
    l.position.set(x-3.6+Math.cos(a)*r,9+Math.sin(a)*r,6.2+Math.sin(a*1.7)*r);l.target.position.set(x,1.5,0);l.castShadow=true;l.shadow.mapSize.set(2048,2048);
    Object.assign(l.shadow.camera,{left:-size,right:size,top:size,bottom:-size,near:1,far:26});l.shadow.radius=5;l.shadow.normalBias=.022;l.shadow.bias=-.0004;scene.add(l,l.target);}
}

/* floor that shows only the soft shadow (works on a transparent background too) */
export function shadowFloor(opacity=.34){
  const m=new THREE.ShadowMaterial({color:'#6B4A2A',opacity});
  m.onBeforeCompile=q=>{q.fragmentShader=q.fragmentShader.replace('#include <shadowmask_pars_fragment>',THREE.ShaderChunk.shadowmask_pars_fragment.replace('float shadow = 1.0;','float shadow = 0.0;').replace(/shadow \*= receiveShadow \? getShadow\( directionalShadowMap/,'shadow += ( 1.0 / float( NUM_DIR_LIGHT_SHADOWS ) ) * (receiveShadow ? getShadow( directionalShadowMap').replace(/(vDirectionalShadowCoord\[ i \] \)) : 1\.0;/,'$1 : 1.0);'));};
  const f=new THREE.Mesh(new THREE.PlaneGeometry(60,60),m);f.rotation.x=-Math.PI/2;f.receiveShadow=true;return f;
}
