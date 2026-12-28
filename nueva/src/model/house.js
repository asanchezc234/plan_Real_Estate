import {THREE,RoundedBoxGeometry,box,mesh,mergeGeometries,clamp,mix,ease,win} from './kit.js';
// The same plan the page draws in 2D (src/plan.py), raised into walls. 100 plan units = 1.
const T=5,B=415,L=5,R=895,H1=178,H2=230,H=.92,X=x=>(x-450)/100,Z=y=>(y-210)/100;
const top=[[120,154],[290,324],[372,406],[550,584],[680,714],[800,834]],bot=[[200,280],[320,354],[500,534],[676,710],[806,840]];
const winT=[[55,70],[225,70],[480,70],[645,50]],winB=[[90,80],[355,70],[535,70],[700,50]],FRONT=[205,248];
const run=(y,gaps,x0=L,x1=R)=>{const o=[];let p=x0;for(const[a,b]of[...gaps,[x1,x1]]){if(a>p)o.push([p,a]);p=b}return o};
export const ROOMS=[[5,175,5,178,1],[175,345,5,178,2],[430,605,5,178,3],[605,735,5,178,4],[300,480,230,415,5],[480,660,230,415,6],[660,785,230,415,7]];
const OTHER=[[345,430,5,178,'bath'],[735,895,5,178,'bath'],[785,895,230,415,'half'],[5,300,230,415,'kitchen'],[5,895,178,230,'hall']];
export function house(M,{old}={}){
 const g=new THREE.Group(),W=[],C=[],S=[],TR=[],GL=[],add=(...m)=>g.add(...m);
 const nw=(q,n)=>{q.userData.nw=n;return q};const seg=(x0,y0,x1,y1,t,h=H)=>{const n=y0>=H2||(x0===x1&&(x0===175||x0===605))?1:0;const w=Math.abs(x1-x0)/100||t,d=Math.abs(y1-y0)/100||t,x=X((x0+x1)/2),z=Z((y0+y1)/2);W.push(nw(box(w,h,d,x,h/2,z),n));C.push(nw(box(w+.004,.025,d+.004,x,h+.0125,z),n))};
 for(const[a,b]of run(H1,top))seg(a,H1,b,H1,.055);for(const[a,b]of run(H2,bot))seg(a,H2,b,H2,.055);
 for(const x of[175,345,430,605,735])seg(x,T,x,H1,.055);for(const x of[300,480,660,785])seg(x,H2,x,B,.055);
 // outer shell: siding outside, plaster inside, real openings
 const shell=(x0,x1,y,s,h0=0,h1=H)=>{const w=(x1-x0)/100,x=X((x0+x1)/2);if(w<=0)return;S.push(box(w,h1-h0,.05,x,(h0+h1)/2,Z(y)+s*.03));W.push(box(w,h1-h0,.05,x,(h0+h1)/2,Z(y)-s*.02))};
 for(const[y,s,ws,door]of[[T,-1,winT,null],[B,1,winB,FRONT]]){const holes=[...ws.map(([a,w])=>[a,a+w,1]),...(door?[[...door,0]]:[])].sort((a,b)=>a[0]-b[0]);
  for(const[a,b]of run(y,holes.map(h=>[h[0],h[1]]),L-5,R+5))shell(a,b,y,s);
  for(const[a,b,w]of holes){const x=X((a+b)/2),l=(b-a)/100,z=Z(y)+s*.045;shell(a,b,y,s,w?.72:.76,H);if(w){shell(a,b,y,s,0,.3);GL.push(box(l,.42,.015,x,.51,Z(y)));TR.push(box(l+.08,.045,.05,x,.74,z),box(l+.08,.045,.07,x,.285,z),box(.04,.46,.05,x-l/2-.02,.51,z),box(.04,.46,.05,x+l/2+.02,.51,z),box(.022,.42,.03,x,.51,z-s*.03),box(l,.022,.03,x,.51,z-s*.03))}
   else TR.push(box(l+.08,.045,.05,x,.785,z),box(.04,.78,.05,x-l/2-.02,.39,z),box(.04,.78,.05,x+l/2+.02,.39,z))}
  C.push(box((R-L+10)/100,.025,.11,0,H+.0125,Z(y)))}
 for(const[x,s]of[[L,-1],[R,1]]){S.push(box(.05,H,(B-T+10)/100,X(x)+s*.03,H/2,0));W.push(box(.05,H,(B-T)/100,X(x)-s*.02,H/2,0));C.push(box(.11,.025,(B-T+20)/100,X(x),H+.0125,0))}
 add(mesh(W,M.wall),mesh(S,M.siding),mesh(TR,M.trim),mesh(C,M.cap));const glass=mesh(GL,M.glass,false);add(glass);
 const fl=mesh(box(8.9,.06,4.1,0,-.03,0),M.wood,false);add(fl);const pl=mesh(box(9.1,.16,4.3,0,-.14,0),M.stone);add(pl);
 for(const[a,b,c,d,k]of OTHER)if(k==='bath'||k==='half')add(mesh(nw(box((b-a)/100-.05,.012,(d-c)/100-.05,X((a+b)/2),.004,Z((c+d)/2)),k==='half'?1:0),M.counter,false));
 // front door, copper, on its hinge
 const door=new THREE.Group();door.position.set(X(FRONT[0]),0,Z(B)+.03);door.add(mesh(box(.43,.76,.035,.215,.38,0),M.copper),mesh(new THREE.SphereGeometry(.018,16,12).translate(.37,.36,.035),M.dark));add(door);
 add(mesh(box(.8,.08,.5,X(226),-.18,Z(B)+.3),M.stone),mesh(box(1.0,.05,.6,X(226),.86,Z(B)+.28),M.roof),mesh([box(.045,1.0,.045,X(226)-.42,.36,Z(B)+.52),box(.045,1.0,.045,X(226)+.42,.36,Z(B)+.52)],M.copper));
 // inside doors on hinges
 const leaves=[],leaf=(x,y,up)=>{const p=new THREE.Group();p.position.set(X(x),0,Z(y));p.add(mesh(box(.33,.74,.025,.165,.37,0),M.trim));p.userData.s=up?1:-1;p.userData.x=x;leaves.push(p);add(p)};
 top.forEach(([a])=>leaf(a,H1,true));bot.slice(1).forEach(([a])=>leaf(a,H2,false));
 // furniture
 const MT=[],PL=[],BL=[],BF=[],bed=(x,y,flip)=>{const cx=X(x+17),cz=Z(y+31),s=flip?-1:1;const r=(w,h,d,X0,Y0,Z0,k=.03)=>nw(new RoundedBoxGeometry(w,h,d,3,k).translate(X0,Y0,Z0),1);BF.push(r(.36,.07,.64,cx,.05,cz,.01));MT.push(r(.34,.1,.61,cx,.13,cz));PL.push(r(.24,.06,.13,cx,.2,cz-s*.22));BL.push(r(.36,.1,.4,cx,.143,cz+s*.12))};
 for(const x of[22,192,447]){bed(x,22);bed(x+48,22)}bed(622,22);for(const x of[384,564]){bed(x,340,1);bed(x+48,340,1)}bed(738-14,340,1);
 if(old){const q=(m,w,h,d,x,y,z,k=.03)=>m.push(nw(new RoundedBoxGeometry(w,h,d,3,k).translate(x,y,z),-1));for(const x of[98,638]){q(BF,.8,.08,.8,X(x),.06,Z(63));q(MT,.76,.1,.76,X(x),.14,Z(63));q(BL,.78,.1,.46,X(x),.15,Z(77));q(PL,.3,.06,.13,X(x)-.18,.21,Z(36));q(PL,.3,.06,.13,X(x)+.18,.21,Z(36))}
  q(MT,1.5,.2,.34,X(695),.12,Z(389),.05);q(MT,1.5,.36,.1,X(695),.2,Z(402),.04);q(BF,.8,.04,.34,X(695),.2,Z(327),.01);q(MT,.38,.24,.44,X(819),.13,Z(312),.05);BF.push(nw(new THREE.CylinderGeometry(.3,.3,.04,48).scale(1.86,1,1).translate(X(400),.36,Z(322)),-1),nw(new THREE.CylinderGeometry(.05,.12,.34,24).translate(X(400),.17,Z(322)),-1));for(const x of[372,400,428])for(const y of[276,368])BL.push(nw(new THREE.CylinderGeometry(.08,.07,.2,24).translate(X(x),.1,Z(y)),-1))}
 add(mesh(BF,M.dark),mesh(MT,M.linen),mesh(PL,M.linen),mesh(BL,M.blanket));
 const CE=[],bath=(x,y,tub)=>{CE.push(new THREE.CylinderGeometry(.09,.07,.17,24).scale(1,1,1.3).translate(X(x+12),.09,Z(y+24)),box(.2,.3,.1,X(x+12),.15,Z(y+5)),box(.26,.05,.18,X(x+43),.36,Z(y+9)));if(tub){const t=new RoundedBoxGeometry(.6,.22,.3,4,.07);CE.push(t.translate(X(x+30),.11,Z(y+91)))}};bath(356,16,1);bath(752,16,1);{const n0=CE.length;bath(812,330);CE.slice(n0).forEach(c=>nw(c,1))}
 add(mesh(CE.map(c=>c.index?Object.assign(c.toNonIndexed(),{userData:c.userData}):c),M.ceramic));
 const K=[box(.32,.36,1.5,X(24),.18,Z(338)),box(1.5,.36,.32,X(115),.18,Z(396))],KT=[box(.34,.03,1.52,X(24),.375,Z(338)),box(1.52,.03,.34,X(115),.375,Z(396))];add(mesh(K,M.green),mesh(KT,M.counter),mesh(box(.36,.62,.34,X(212),.31,Z(396)),M.dark),mesh([box(.92,.03,.42,X(156),.34,Z(307)),box(.04,.34,.04,X(120),.17,Z(307)),box(.04,.34,.04,X(192),.17,Z(307))],M.wood));
 const ST=[];for(const x of[128,156,184])for(const y of[274,340])ST.push(new THREE.CylinderGeometry(.07,.06,.2,20).translate(X(x),.1,Z(y)));add(mesh(ST,M.dark));
 // light of each room: seen in the air, on the walls and on the floor
 const glow=[...ROOMS,...OTHER].map(([a,b,c,d,k])=>{const w=(b-a)/100-.06,q=(d-c)/100-.06;const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.BackSide,blending:THREE.AdditiveBlending,uniforms:{p:{value:0},s:{value:new THREE.Vector3(w,H,q)},c:{value:new THREE.Color('#ffa050')}},vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform vec3 s,c;uniform float p;varying vec3 v;void main(){vec3 l=vec3(0.,s.y*.28,0.);float d=length((v-l)*vec3(1.,1.15,1.));float i=.34/(.22+d*d*1.7);i*=smoothstep(s.y*.5,s.y*.2,v.y)*.75+.25;gl_FragColor=vec4(c*i*p,1.);}'});
  const o=new THREE.Mesh(new THREE.BoxGeometry(w,H,q),m);o.position.set(X((a+b)/2),H/2+.006,Z((c+d)/2));o.renderOrder=4;o.userData.k=k;add(o);return o});
 // roof: two standing-seam sheets, gables, chimney
 const roof=new THREE.Group(),rise=1.25,run2=2.5,len=Math.hypot(rise,run2)+.02,an=Math.atan2(rise,run2);for(const s of[1,-1]){const p=mesh(box(9.6,.07,len,0,0,0),M.roof);p.position.set(0,rise/2,s*run2/2);p.rotation.x=s*an;roof.add(p)}
 const gs=new THREE.Shape([[-2.12,0],[2.12,0],[0,1.06]].map(p=>new THREE.Vector2(...p)));for(const x of[-4.46,4.42]){const m=mesh(new THREE.ExtrudeGeometry(gs,{depth:.05,bevelEnabled:false}).rotateY(Math.PI/2),M.siding);m.position.x=x;roof.add(m)}
 roof.add(mesh(box(9.62,.05,.12,0,rise+.03,0),M.copper),mesh(box(.42,1.1,.42,2.6,1.15,-.8),M.stone),mesh(box(.52,.07,.52,2.6,1.72,-.8),M.copper));roof.position.y=H+.03;add(roof);
 return{g,roof,door,leaves,glow,glass}}
