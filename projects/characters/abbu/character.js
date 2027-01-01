// ABBU - Sani's father. Original cartoon character, three.js code only (no models, no images, no random values).
// Same controls as Sani. He faces +z, HIS left = +x, feet on y=0. Use him at scale 1 next to Sani at scale 1.
// createAbbu() -> { group, setFeeling, setMouth, setPose, lookAt, blink, holdItem, joints }
import * as THREE from '../../../shared/vendor/three/three.module.min.js';
export { THREE };

export const COLORS = { skin:'#D09C76', skinDark:'#BD8862', lip:'#B3705E', hair:'#1C1A19', grey:'#8E8A86', kurta:'#BCD0DC', seam:'#9FB6C4',
  vest:'#5B4633', vestEdge:'#463526', button:'#3A2A1E', shalwar:'#BCD0DC', shoe:'#6B4226', sole:'#3B2A20', iris:'#4A2A18' };

const V = (x,y,z) => new THREE.Vector3(x,y,z);
const clamp = (x,a=0,b=1) => Math.min(b,Math.max(a,x));
const ss = (a,b,x) => { const t=clamp((x-a)/(b-a)); return t*t*(3-2*t); };
const mix = (a,b,t) => a+(b-a)*t;

/* ---------- head surface: everything on the face is placed with these ---------- */
const HB = .70;
const ha = y => .575*(1-.13*ss(-.05,-.65,y))*(1-.03*ss(.2,.6,y));
const hc = y => .565*(1-.05*ss(-.1,-.65,y));
const ring = y => Math.sqrt(Math.max(0,1-(y/HB)**2))**.86;
function headPoint(yaw,y,off=0){
  const r=ring(y),x=ha(y)*r*Math.sin(yaw),z=hc(y)*r*Math.cos(yaw);
  return V(x,y,z).addScaledVector(headNormal(x,y,z),off);
}
function headNormal(x,y,z){ return V(x/ha(y)**2,y/(HB*HB)*1.0,z/hc(y)**2).normalize(); }
function faceZ(x,y){ const r=ring(y),s=clamp(x/(ha(y)*r),-1,1); return hc(y)*r*Math.sqrt(1-s*s); }
function facePoint(x,y,off=0){ const z=faceZ(x,y); return V(x,y,z).addScaledVector(headNormal(x,y,z),off); }

const MOUTH_Y=-.345;
// how far the jaw moves each point down
const jawWeight = (y,z) => ss(MOUTH_Y+.02,MOUTH_Y-.04,y)*ss(-.35,.25,z);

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
const TY=[0,.06,.2,.45,.7,.85,.95,1.02,1.07], TR=[.415,.425,.435,.44,.435,.42,.365,.28,.20], TZ=.80;
function torsoR(y){ let i=0; while(i<TY.length-2&&y>TY[i+1])i++; const t=clamp((y-TY[i])/(TY[i+1]-TY[i]));
  const m=k=>k<=0||k>=TY.length-1?0:(TR[k+1]-TR[k-1])/(TY[k+1]-TY[k-1]),h=TY[i+1]-TY[i],t2=t*t,t3=t2*t;
  return (2*t3-3*t2+1)*TR[i]+(t3-2*t2+t)*h*m(i)+(-2*t3+3*t2)*TR[i+1]+(t3-t2)*h*m(i+1); }
function torsoPoint(x,y,off=0,back=false){ const r=torsoR(y),s=clamp(x/r,-1,1),z=TZ*r*Math.sqrt(1-s*s)*(back?-1:1); const n=V(x,0,z/(TZ*TZ)).normalize(); return V(x,y,z).addScaledVector(n,off); }

export function createAbbu(){
  const M={}; for(const k in COLORS)M[k]=mat(COLORS[k]); M.hair.roughness=.7; M.skin.roughness=.7; M.skinDark.roughness=.7;
  M.shoe.roughness=.45;
  M.white=mat('#FFFFFF',{roughness:.25}); M.iris.roughness=.3; M.pupil=mat('#0B0807',{roughness:.2}); M.shine=new THREE.MeshBasicMaterial({color:'#fff'});
  M.cavity=mat('#4A1517',{side:2}); M.teeth=mat('#FBF8F1',{side:2,roughness:.4}); M.tongue=mat('#C9605C',{side:2}); M.skin.side=THREE.DoubleSide;
  const J={},root=new THREE.Group(); root.name='Abbu'; root.scale.setScalar(1.27);
  const joint=(n,p,x,y,z)=>{const g=new THREE.Group();g.position.set(x,y,z);p.add(g);J[n]=g;return g;};

  /* legs + shoes */
  const hips=joint('hips',root,0,1.24,0);
  add(hips,ball(.37),M.shalwar,V(0,.05,0),null,[1,.56,.76]); add(hips,ball(.2),M.shalwar,V(0,-.06,0),null,[.9,.9,.85]);
  for(const [n,s] of [['L',1],['R',-1]]){
    const hip=joint('hip'+n,hips,.185*s,.02,0); rope(hip,[V(0,0,0),V(.005*s,-.28,.005),V(0,-.54,0)],[.20,.195,.185],M.shalwar);
    const knee=joint('knee'+n,hip,0,-.54,0); rope(knee,[V(0,0,0),V(0,-.24,0),V(0,-.47,0)],[.185,.178,.145],M.shalwar);
    add(knee,new THREE.TorusGeometry(.125,.026,16,40),M.shalwar,V(0,-.505,0),[Math.PI/2,0,0]);
    const a=joint('ankle'+n,knee,0,-.56,0); a.rotation.y=.16*s;
    add(a,ball(.15),M.shoe,V(0,-.02,.0),null,[.92,.85,1.0]); add(a,ball(.16),M.shoe,V(0,-.055,.14),null,[.93,.62,1.3]);
    const sole=add(a,ball(.2,48,24),M.sole,V(0,-.115,.085),null,[.82,.27,1.42]); sole.geometry=sole.geometry.clone();
    const sp=sole.geometry.attributes.position; for(let i=0;i<sp.count;i++)sp.setY(i,clamp(sp.getY(i),-.16,.12)); sole.geometry.computeVertexNormals();
    for(let i=0;i<3;i++) rope(a,[V(-.045,.022-.018*i,.15+.055*i),V(0,.036-.018*i,.155+.055*i),V(.045,.022-.018*i,.15+.055*i)],[.010,.010],M.sole,{seg:10,sides:8});
  }

  /* kurta skirt (hangs from the hips to the knees) */
  { const pts=[];for(let i=0;i<=30;i++){const t=i/30;pts.push(new THREE.Vector2(mix(.400,.455,t)-.012*Math.sin(t*Math.PI),.10-.66*t));}pts.push(new THREE.Vector2(.43,-.572),new THREE.Vector2(.38,-.55));
    const m=M.kurta.clone();m.side=2;const k=joint('skirt',hips,0,0,0);add(k,new THREE.LatheGeometry(pts.reverse(),72),m,null,null,[1,1,.80]);
    add(k,new THREE.TorusGeometry(.449,.010,10,80),M.seam,V(0,-.505,0),[Math.PI/2,0,0],[1,.80,1]); }
  /* kurta top */
  const torso=joint('torso',hips,0,.06,0);
  { const pts=[new THREE.Vector2(.001,-.01),new THREE.Vector2(.30,-.01)]; for(let i=0;i<=60;i++){const y=1.07*i/60;pts.push(new THREE.Vector2(torsoR(y),y));}
    add(torso,new THREE.LatheGeometry(pts,72),M.kurta,null,null,[1,1,TZ]); }
  
  const line=(f,r,m,a=0,b=1,n=24)=>add(torso,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({length:n+1},(_,i)=>f(mix(a,b,i/n)))),60,r,10),m);
  line(t=>torsoPoint(.036,mix(.42,.93,t),.003),.006,M.seam); line(t=>torsoPoint(-.036,mix(.42,.93,t),.003),.006,M.seam);
  for(let i=0;i<4;i++)add(torso,ball(.0155,16,12),M.button,torsoPoint(0,.50+.125*i,.006),null,[1,1,.6]);
  // neck, beige shirt collar (V opening) and wide ribbed jacket collar
  add(torso,new THREE.CylinderGeometry(.155,.175,.34,40),M.skin,V(0,1.10,.0));
  // band collar of the kurta
  rope(torso,[V(.02,1.005,.255),V(.13,1.05,.185),V(.185,1.10,.03),V(.13,1.13,-.14),V(0,1.14,-.19),V(-.13,1.13,-.14),V(-.185,1.10,.03),V(-.13,1.05,.185),V(-.02,1.005,.255)],[.030,.034,.036,.036,.036,.034,.030],M.kurta,{seg:90});
  // brown waistcoat, open in front
  { const A=96,B=40,p=[],ix=[],m=M.vest.clone();m.side=2; const gap=y=>mix(.17,.115,ss(.0,.45,y))+.42*ss(.55,1.02,y); const edge=[[],[]];
    for(let j=0;j<=B;j++){const y=mix(-.13,1.02,j/B),rr=(y<.0?mix(.425,torsoR(0),ss(-.13,0,y)):torsoR(y))+.026;for(let i=0;i<=A;i++){const th=mix(gap(y),2*Math.PI-gap(y),i/A),q=V(rr*Math.sin(th),y,TZ*rr*Math.cos(th)*1.0);p.push(q.x,q.y,q.z);if(i===0)edge[0].push(q);if(i===A)edge[1].push(q);}}
    for(let j=0;j<B;j++)for(let i=0;i<A;i++){const k=j*(A+1)+i;ix.push(k,k+1,k+A+1,k+1,k+A+2,k+A+1);}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();add(torso,g,m);
    for(const e of edge)rope(torso,e.filter((_,i)=>i%4===0||i===B),[.016,.016],M.vestEdge,{seg:70,sides:12});
    const hem=[];for(let i=0;i<=40;i++){const th=mix(gap(-.13),2*Math.PI-gap(-.13),i/40);hem.push(V(.451*Math.sin(th),-.13,TZ*.451*Math.cos(th)));}rope(torso,hem,[.016,.016],M.vestEdge,{seg:110,sides:12});
    for(const s of[-1,1]){const pk=[];for(let i=0;i<=8;i++)pk.push(torsoPoint(s*mix(.17,.31,i/8),.24,.032));rope(torso,pk,[.011,.011],M.vestEdge,{seg:20,sides:10});} }

  /* arms + hands */
  for(const [n,s] of [['L',1],['R',-1]]){
    const sh=joint('shoulder'+n,torso,.36*s,.85,0); rope(sh,[V(0,0,0),V(.015*s,-.2,0),V(0,-.42,0)],[.15,.138,.122],M.kurta);
    const el=joint('elbow'+n,sh,0,-.42,0); rope(el,[V(0,0,0),V(0,-.17,0),V(0,-.33,0)],[.122,.118,.108],M.kurta);
    add(el,new THREE.CylinderGeometry(.096,.09,.075,36),M.seam,V(0,-.385,0)); add(el,new THREE.TorusGeometry(.078,.02,14,36),M.seam,V(0,-.415,0),[Math.PI/2,0,0]);
    const wr=joint('wrist'+n,el,0,-.42,0); add(wr,new THREE.CylinderGeometry(.056,.06,.10,24),M.skin,V(0,-.01,0));
    add(wr,ball(.098),M.skin,V(0,-.115,0),null,[.60,1.0,.92]);            // palm, thumb side = +z
    const len=[.105,.125,.118,.09],zs=[.062,.022,-.020,-.060]; J['fingers'+n]=[];
    zs.forEach((z,i)=>{const f=new THREE.Group();f.position.set(0,-.175+.012*Math.abs(i-1.3),z);wr.add(f);J['fingers'+n].push(f);
      rope(f,[V(0,0,0),V(-.006*s,-len[i]*.5,0),V(-.016*s,-len[i],0)],[.028,.026,.022],M.skin,{seg:12,sides:14});});
    const th=new THREE.Group();th.position.set(0,-.085,.07);wr.add(th);J['thumb'+n]=th; rope(th,[V(0,0,0),V(0,-.05,.038),V(0,-.105,.045)],[.034,.030,.024],M.skin,{seg:12,sides:14});
    J['palm'+n]=new THREE.Group();J['palm'+n].position.set(-.06*s,-.16,0);wr.add(J['palm'+n]);
  }

  /* ---------- head ---------- */
  const neck=joint('neck',torso,0,1.17,0); const head=joint('head',neck,0,.475,.035); head.scale.setScalar(.80);
  const moving=[];  // parts that follow the jaw
  const keep=m=>{m.userData.base=m.geometry.attributes.position.array.slice();moving.push(m);return m;};
  keep(add(head,shell(()=>0),M.skin));
  const tint=(m,f)=>{const q=m.geometry.attributes.position,a=new THREE.Color(COLORS.hair),b=new THREE.Color(COLORS.grey),c=[];m.material=m.material.clone();m.material.color.set('#fff');m.material.vertexColors=true;
    for(let i=0;i<q.count;i++){const k=clamp(f(q.getX(i),q.getY(i),q.getZ(i)));c.push(mix(a.r,b.r,k),mix(a.g,b.g,k),mix(a.b,b.b,k));}m.geometry.setAttribute('color',new THREE.Float32BufferAttribute(c,3));return m;};
  const mouthHole=(x,y,z)=>z>0?Math.hypot(x/.140,(y-MOUTH_Y)/(y>MOUTH_Y?.060:.050)):9;
  const beardTop=yaw=>{const a=Math.abs(yaw); return a<.26?-.205-.05*ss(.08,.26,a) : a<.62?mix(-.255,-.335,ss(.26,.62,a)) : mix(-.335,.13,ss(.62,1.34,a));};
  const beard=shell((yaw,y,q)=>{const a=Math.abs(yaw); let m=ss(beardTop(yaw)+.022,beardTop(yaw)-.03,y)*ss(1.78,1.60,a+.25*ss(-.3,-.6,y)*0);
    const h=ss(.96,1.22,mouthHole(q.x,q.y,q.z)); m*=h; const chin=ss(-.38,-.68,y)*ss(-.2,.35,q.z);
    const thick=mix(.030,.055,ss(-.2,-.55,y))+.006*Math.cos(yaw*14)*ss(-.4,-.62,y); return {t:mix(-.03,thick,m),dy:-.015*chin*m,dz:.03*chin*m};});
  keep(add(head,beard,M.hair));

  // hair: close on the sides, full on top, brushed up and to his left
  const hairLine=yaw=>{const a=Math.abs(yaw);return a<.55?.462-.02*ss(0,.55,a):a<1.0?mix(.442,.30,ss(.55,1.0,a)):mix(.30,.07,ss(1.0,1.36,a));};
  tint(add(head,shell((yaw,y,q)=>{const a=Math.abs(yaw),line=hairLine(yaw),m=Math.max(ss(line-.022,line+.03,y),ss(1.50,1.60,a)*ss(-.46,-.38,y-.06*ss(2.5,1.6,a))),top=ss(.30,.58,y);return {t:mix(-.03,mix(.034,.075,top),m)};}),M.hair),(x,y,z)=>.42*ss(.44,.56,Math.abs(x))*ss(.30,.10,y)*ss(-.10,.0,y)*ss(-.30,.10,z));
  const lock=(x,z,len,r,lift,turn)=>{const at=(px,pz,o)=>{const k=Math.max(.02,1-(px/.60)**2-(pz/.60)**2);return V(px,HB*Math.sqrt(k)+o,pz);};
    const dx=Math.cos(turn)*len,dz=Math.sin(turn)*len;
    add(head,taper([at(x-dx*.03,z-dz*.03,-.045),at(x+dx*.22,z+dz*.22,.07+lift*.6),at(x+dx*.7,z+dz*.7,.075+lift),at(x+dx,z+dz,.06+lift*.7)],[r*.62,r,r*.8,.006],{seg:34,sides:20,flat:.62}),M.hair);};
  // three rows, each lock starts behind the hairline and sweeps up and over to HIS left
  [[-.10,-.10,.34,.14,.02,-1.0],[.08,-.12,.32,.14,.02,-1.1],[-.26,-.06,.34,.13,.0,-1.0],[.24,-.08,.28,.125,.0,-1.2],
   [-.30,.16,.36,.125,.03,-.85],[-.15,.17,.38,.14,.055,-.9],[.02,.17,.38,.14,.06,-.95],[.18,.15,.34,.13,.04,-1.05],[.30,.10,.28,.115,.01,-1.2],
   [-.335,.345,.34,.105,.02,-.75],[-.225,.415,.38,.118,.055,-.80],[-.10,.450,.40,.125,.08,-.85],[.035,.455,.40,.125,.085,-.90],[.165,.435,.37,.118,.065,-1.0],[.28,.385,.32,.105,.03,-1.15]].forEach(a=>lock(...a));

  // ears
  for(const s of[-1,1]){const e=new THREE.Group();e.position.set(.575*s,-.03,-.03);e.rotation.set(0,-.35*s,-.08*s);head.add(e);
    add(e,ball(.12),M.skin,V(0,0,0),null,[.42,1.12,.78]);add(e,new THREE.TorusGeometry(.082,.022,14,40),M.skin,V(.032*s,.012,0),[0,Math.PI/2,0],[.85,1.22,1]);add(e,ball(.05),M.skinDark,V(.03*s,0,.005),null,[.35,1.1,.8]);}

  // eyes (white ball, iris, pupil, one shine) with lids
  const eyes=[]; const cap=(r,t)=>{const g=new THREE.SphereGeometry(r,40,20,0,2*Math.PI,0,t);g.rotateX(Math.PI/2);return g;};
  for(const s of[1,-1]){const g=new THREE.Group(),x=.212*s,y=.045;g.position.set(x,y,faceZ(x,y)-.055);g.rotation.y=.20*s;g.scale.set(1.0,1.03,.72);head.add(g);
    add(g,ball(.148,48,32),M.white); const look=new THREE.Group();g.add(look);
    const ir=add(look,cap(.1505,.62),M.iris),pu=add(look,cap(.1525,.36),M.pupil),sh=add(look,cap(.1545,.13),M.shine);sh.rotation.set(-.24,.22,0);for(const o of[ir,pu,sh])o.castShadow=false;
    const lid=(r)=>new THREE.SphereGeometry(r,48,24,0,2*Math.PI,0,Math.PI/2); const upG=new THREE.Group(),loG=new THREE.Group();g.add(upG,loG);
    const up=add(upG,lid(.158),M.skin),lo=add(loG,lid(.157),M.skin); lo.scale.y=-1; const lash=add(up,new THREE.TorusGeometry(.157,.0065,10,72),M.hair,null,[Math.PI/2,0,0]);lash.castShadow=false; eyes.push({s,g,look,upG,loG,up,lo,ir,pu});}
  // nose
  add(head,taper([facePoint(0,.07,-.02),facePoint(0,-.03,.025),facePoint(0,-.115,.055)],[.035,.05,.07],{seg:24}),M.skin);
  add(head,ball(.082),M.skin,facePoint(0,-.125,.055),null,[1.05,.86,.95]); for(const s of[-1,1])add(head,ball(.052),M.skin,facePoint(.072*s,-.142,.022),null,[1,.82,1]);
  // eyebrows
  const brows=[1,-1].map(s=>{const g=new THREE.Group();head.add(g);return{s,g};});
  /* mouth: rebuilt from numbers, always sits on the face */
  const wipe=g=>{g.traverse(o=>{if(o.geometry)o.geometry.dispose();});g.clear();};
  const mouth=new THREE.Group();head.add(mouth);
  function buildMouth({w=.1,open=0,smile=0,teeth=0,tongue=0,lip=.021,drop=0,y=0}){
    wipe(mouth); const jaw=drop||open*.78,N=40,up=[],lo=[],cy=MOUTH_Y+y;
    for(let i=0;i<=N;i++){const u=i/N*2-1,x=u*w,k=Math.sqrt(Math.max(0,1-u*u)),c=smile*(u*u); // corner lift
      up.push([x,cy+c+open*.22*k+.006*(1-Math.abs(u))]); lo.push([x,cy+c-open*.78*k]);}
    const P=(x,y,o)=>{const yy=y>cy?y:cy+(y-cy)*.35,p=facePoint(x,yy,o);p.y+=y-yy;return p;};  // follow the opened jaw
    const sheet=(a,b,o,m)=>{const g=new THREE.BufferGeometry(),p=[],ix=[],R=6;for(let j=0;j<=R;j++)for(let i=0;i<a.length;i++){const q=P(mix(a[i][0],b[i][0],j/R),mix(a[i][1],b[i][1],j/R),o);p.push(q.x,q.y,q.z);}
      const n=a.length;for(let j=0;j<R;j++)for(let i=0;i<n-1;i++){const k=j*n+i;ix.push(k,k+n,k+1,k+1,k+n,k+n+1);}g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();const o2=add(mouth,g,m);o2.castShadow=false;return o2;};
    if(open>.008){ sheet(up,lo,.022,M.cavity);
      if(teeth){const t=up.map(([x,y],i)=>[x*.94,Math.max(y-teeth,lo[i][1]+.004)]);sheet(up.map(([x,y])=>[x*.94,y]),t,.028,M.teeth);}
      if(tongue){const t=lo.map(([x,y])=>{const u=x/w;return[x*.72,cy+smile*u*u-open*.78+open*tongue*Math.sqrt(Math.max(0,1-u*u))];});sheet(t,lo.map(([x,y])=>[x*.72,y+.004]),.026,M.tongue);} }
    const L=a=>a.map(([x,y])=>P(x,y,.032)); const rad=k=>Array.from({length:9},(_,i)=>k*(.42+.58*Math.sin(Math.PI*i/8)));
    rope(mouth,L(up),rad(lip*.9),M.lip,{seg:44,sides:14}); rope(mouth,L(lo),rad(lip*1.15),M.lip,{seg:44,sides:14});
    if(open<=.008){const a=up.map(([x,y])=>P(x*1.0,y-.008,.050));add(mouth,taper(a,[.003,.005,.003],{seg:40,sides:8}),M.cavity);}
    for(const m of moving){const b=m.userData.base,p=m.geometry.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,b[i*3+1]-jaw*jawWeight(b[i*3+1],b[i*3+2]));p.needsUpdate=true;m.geometry.computeVertexNormals();}
  }

  /* ---------- controls ---------- */
  const MOUTHS={closed:{w:.098,smile:.006},smile:{w:.126,smile:.046,lip:.021,y:-.010},A:{w:.098,open:.135,teeth:.03,tongue:.38},E:{w:.125,open:.065,teeth:.034,smile:.018},O:{w:.062,open:.115,lip:.025},M:{w:.088,lip:.016},F:{w:.095,open:.034,teeth:.03},
    happy:{w:.126,open:.115,teeth:.036,tongue:.4,smile:.04},shock:{w:.098,open:.190,tongue:.3,teeth:.022,lip:.022},sad:{w:.104,smile:-.040,y:.020},think:{w:.072,smile:-.004}};
  // brow: y height, tilt (+ = inner end up), arch | eye: up/lo lid edge in degrees, iris size
  const FEEL={normal:{m:'smile',y:0,tilt:-.01,arch:.03,up:46,lo:40,iris:1},happy:{m:'happy',y:.025,tilt:0,arch:.045,up:52,lo:20,iris:1},shocked:{m:'shock',y:.075,tilt:.015,arch:.055,up:80,lo:75,iris:.78},
    sad:{m:'sad',y:.022,tilt:.085,arch:.0,up:27,lo:36,iris:1.02,lidTilt:.30,look:[0,-.30]},thinking:{m:'think',y:.03,tilt:-.01,arch:.03,up:40,lo:34,iris:1,one:.05,look:[.45,.35]}};
  let feel=FEEL.normal,blinkV=0;
  function lids(){ const r=Math.PI/180; for(const e of eyes){const u=mix(feel.up,-28,blinkV),l=mix(feel.lo,28,blinkV); e.up.rotation.x=-u*r; e.lo.rotation.x=l*r; e.upG.rotation.z=-(feel.lidTilt||0)*e.s; } }
  const api={group:root,joints:J,
    setMouth(s){buildMouth(typeof s==='string'?MOUTHS[s]:s);return api;},
    FEEL:null,MOUTHS,POSES:null,
    setFeeling(n){feel=typeof n==='string'?FEEL[n]:n;api.setMouth(feel.mouth||feel.m);for(const b of brows){wipe(b.g);const up=(feel.one&&b.s>0?feel.one:0),pts=[],N=8;
        for(let i=0;i<=N;i++){const t=i/N,x=mix(.075,.385,t)*b.s,y=.262+feel.y+up+feel.tilt*(1-2*t)+feel.arch*Math.sin(Math.PI*Math.min(1,t*1.05))-.03*t*t;pts.push(facePoint(x,y,.03));}
        rope(b.g,pts,[.031,.040,.037,.028,.014],M.hair,{seg:36,sides:16});}
      for(const e of eyes){const k=feel.iris;if(e.k===k)continue;e.k=k;e.ir.geometry.dispose();e.pu.geometry.dispose();e.ir.geometry=cap(.1505,.62*k);e.pu.geometry=cap(.1525,.36*k);} lids(); const l=feel.look||[0,0];api.lookAt(...l);return api;},
    lookAt(x,y){for(const e of eyes)e.look.rotation.set(-y*.6,x*.6-.20*e.s*.75,0);return api;},   // -1..1, x+ = his left
    blink(v){blinkV=clamp(v);lids();return api;},
    holdItem(o,hand='R'){const p=J['palm'+hand];p.clear();if(o)p.add(o);return api;},
    setPose(n){const P=typeof n==='string'?POSES[n]:n;for(const k of['neck','head','torso','hips','shoulderL','shoulderR','elbowL','elbowR','wristL','wristR','hipL','hipR','kneeL','kneeR'])J[k].rotation.set(...(P[k]||[0,0,0]));
      const b=P.lift||0;J.shoulderL.position.y=J.shoulderR.position.y=.85+b;
      for(const h of['L','R']){const s=h==='L'?1:-1;J['fingers'+h].forEach((f,i)=>f.rotation.set((1.4-i)*-(P.spread??.05),0,-s*(P.curl??.22)));J['thumb'+h].rotation.set(-(P.spread??.05)*2.2,0,-s*.2);}return api;}};
  const POSES={
    laugh:{torso:[-.07,0,0],head:[-.10,0,.05],shoulderL:[-.30,0,.30],elbowL:[-1.05,0,-.95],wristL:[0,0,-.25],shoulderR:[-.1,0,-.55],elbowR:[-.3,0,-1.9],wristR:[0,1.5,0],curl:.12,spread:.12},
    withSani:{head:[.10,.22,-.05],shoulderL:[.02,0,.13],elbowL:[-.2,0,-.04],shoulderR:[.02,0,-.17],elbowR:[-.2,0,.05]},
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
  api.setPose('relaxed').setFeeling('normal');
  return api;
}

