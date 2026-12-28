// The scale model in "What is the house for?": one house, four uses. 0 sell, 1 host, 2 rent by the room, 3 live in it.
import {THREE,materials,studio,box,mesh,shaft,clamp,mix,ease,win} from './kit.js';
import {house,ROOMS} from './house.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z),SIGN={en:'FOR SALE',es:'SE VENDE'};
export function maqueta(stage,{small=false,still=false}={}){
 const cv=stage.querySelector('canvas'),tags=[...stage.querySelectorAll('.tag')];
 const r=new THREE.WebGLRenderer({canvas:cv,antialias:true,preserveDrawingBuffer:still});r.toneMapping=THREE.NeutralToneMapping;r.toneMappingExposure=1.25;r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;
 const s=new THREE.Scene();s.background=new THREE.Color('#121516');s.fog=new THREE.Fog('#121516',18,46);s.environment=studio(r);
 const cam=new THREE.PerspectiveCamera(30,1,.5,90),M=materials(small?256:512),fill=new THREE.DirectionalLight('#dfe8ee',.9),sun=new THREE.DirectionalLight('#ffe9cf',3);
 sun.castShadow=true;sun.shadow.mapSize.setScalar(small?1024:2048);Object.assign(sun.shadow.camera,{left:-7,right:7,top:7,bottom:-7,near:1,far:30});sun.shadow.bias=-.0004;sun.shadow.normalBias=.03;s.add(fill,fill.target,sun,sun.target);
 const floorM=new THREE.MeshPhysicalMaterial({map:M.stoneT.clone(),color:'#9a9a9a',roughness:.32,metalness:.2,roughnessMap:M.patina,envMap:s.environment,envMapIntensity:.25});floorM.map.repeat.set(.16,.16);
 const floor=new THREE.Mesh(new THREE.CircleGeometry(40,64).rotateX(-Math.PI/2),floorM);{const u=floor.geometry.attributes.uv,p=floor.geometry.attributes.position;for(let i=0;i<u.count;i++)u.setXY(i,p.getX(i),p.getZ(i))}floor.receiveShadow=true;s.add(floor);
 const h=house(M),root=new THREE.Group();root.position.y=.45;root.add(h.g);s.add(root);
 const base=mesh(new THREE.CylinderGeometry(5.6,5.7,.22,128),M.stone),rim=mesh(new THREE.TorusGeometry(5.66,.035,16,160).rotateX(Math.PI/2),M.copper);base.position.y=-.33;rim.position.y=-.25;root.add(base,rim);
 // the model maker's trees: copper wire, each branch splitting in three
 const tr=[],br=(a,d,l,k,seed)=>{const b=a.clone().addScaledVector(d,l);tr.push(new THREE.TubeGeometry(new THREE.LineCurve3(a,b),1,.004+.005*k,5));if(k)for(const q of[-1,0,1]){const e=V(Math.sin(seed*7+q*2.1)*.55,1,Math.cos(seed*5+q*2.1)*.55).normalize();br(b,d.clone().lerp(e,.62).normalize(),l*.72,k-1,seed+q*1.7+k)}};
 [[-4.7,1.9,1],[4.85,1.5,2],[4.4,-2.75,3],[-4.3,-2.9,4],[-2.2,3.6,5]].forEach(([x,z,q])=>br(V(x,-.22,z),V(0,1,0),.5,4,q));root.add(mesh(tr,M.copper));
 const sign=new THREE.Group(),paper=document.createElement('canvas'),st=new THREE.CanvasTexture(paper),board=new THREE.Group();paper.width=512;paper.height=320;st.colorSpace=THREE.SRGBColorSpace;st.anisotropy=8;
 const word=l=>{const x=paper.getContext('2d');x.fillStyle='#94431f';x.fillRect(0,0,512,320);x.fillStyle='#fff';x.textAlign='center';x.font='600 88px "Mona Sans"';x.fillText(SIGN[l]||SIGN.en,256,150);x.font='500 50px "Mona Sans"';x.fillText('(678) 373-7491',256,236);st.needsUpdate=true};
 sign.add(mesh([box(.05,1.15,.05,0,.57,0),box(.62,.045,.05,.28,1.08,0)],M.trim));board.position.set(.33,1.05,0);const bm=new THREE.Mesh(new THREE.BoxGeometry(.62,.39,.02).translate(0,-.23,0),new THREE.MeshStandardMaterial({map:st,roughness:.45}));bm.castShadow=true;board.add(bm);sign.add(board);sign.position.set(1.5,-.2,3.3);sign.rotation.y=.25;sign.scale.setScalar(1.25);root.add(sign);
 const lampP=V(-2.24,.8,2.4),lamp=new THREE.PointLight('#ffb066',0,5,1.6),cone=shaft(V(-2.24,.84,2.33),V(-2.24,-.2,2.4),.03,.55,'#ffb066',0);lamp.position.copy(lampP);
 const k0=document.createElement('canvas');k0.width=k0.height=64;{const g=k0.getContext('2d'),q=g.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,'#fff');q.addColorStop(.2,'#ffb066');q.addColorStop(1,'#0000');g.fillStyle=q;g.fillRect(0,0,64,64)}
 const halo=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(k0),blending:THREE.AdditiveBlending,depthWrite:false,transparent:true}));halo.position.copy(lampP);halo.scale.setScalar(.55);root.add(lamp,cone,halo);
 const beams=[[130,80],[390,70],[570,70],[725,50]].map(([c,w])=>{const m=shaft(V((c-450)/100,.52,2.1),V((c-450)/100,-.1,3.7),0,0,'#ffa858',0);m.geometry=new THREE.CylinderGeometry(w/210,w/120,m.geometry.parameters.height,4,1,true).rotateY(Math.PI/4);m.scale.z=.55;root.add(m);return m});
 const nums=ROOMS.map(([a,b,c,d,n])=>{const k=document.createElement('canvas');k.width=k.height=128;const g=k.getContext('2d');g.fillStyle='#fff';g.font='500 104px "Mona Sans"';g.textAlign='center';g.fillText(n,64,102);const m=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(k),transparent:true,depthTest:false}));m.position.set(((a+b)/2-450)/100,1.35,((c+d)/2-210)/100);m.scale.setScalar(.62);m.renderOrder=9;root.add(m);return m});
 const wide=[[6.6,3.5,11.6,0,1.35,0],[-6.2,2.3,11.2,-.3,1.1,0],[1.6,12.6,8.6,0,.55,.2],[1.1,7.4,6.3,-2.2,.2,.75]],tall=[[8.6,5,9.4,0,.9,0],[-8.4,4,9.2,0,.8,0],[-9.4,11.6,1.2,0,.3,0],[1.1,7.4,6.3,-2.2,.2,.75]];
 const desk=matchMedia('(min-width:1040px)'),points=[V(2.05,1.05,3.3),V(-2.24,.8,2.5),V(-.9,1,-2),V(-4.15,.5,.95)];let W=0,H=0,cams=wide,far=1;
 const size=()=>{W=cv.clientWidth;H=cv.clientHeight;if(!W)return;const a=W/H;r.setPixelRatio(Math.min(devicePixelRatio||1,small?1.75:2));r.setSize(W,H,false);cam.aspect=a;cams=a<1.2?tall:wide;far=Math.max(1,(cams===tall?1.22:1.5)/a);desk.matches&&stage.dataset.shift!==undefined?cam.setViewOffset(W,H,0,H*.045,W,H):cam.clearViewOffset();cam.updateProjectionMatrix()};
 // v: 0..3, which use is on show (fractions are the way from one to the next); t: seconds; turn: how far the reader has turned it
 const draw=(v,t,turn=0)=>{if(!W)return;const i=Math.min(2,Math.floor(v)),f=v-i,w=k=>clamp(1-Math.abs(v-k)),A=cams[i],B=cams[i+1],m=k=>mix(A[k],B[k],f);
  const T=mix(Math.atan2(A[0],A[2]),Math.atan2(B[0],B[2]),f)+Math.sin(t*.35)*.035+turn,R=mix(Math.hypot(A[0],A[2]),Math.hypot(B[0],B[2]),f)*1.28*far;
  cam.position.set(Math.sin(T)*R,m(1)*1.28*far,Math.cos(T)*R);const near=1-win(Math.abs(turn),.2,1.2)*w(3);cam.lookAt(m(3)*near,m(4),m(5)*near);fill.position.copy(cam.position);
  const night=clamp(w(1)+(v>1?win(v,1,2)*.8:0)-win(v,2.2,3)*.35),az=mix(.35,-.75,v/3),el=mix(.95,.35,w(1));sun.position.set(Math.sin(az)*9,3+el*7,Math.cos(az)*8+2);fill.intensity=mix(2.4,.3,night);sun.intensity=mix(5.2,.5,night);sun.color.set('#ffe9cf').lerp(moon,w(1));s.environmentIntensity=mix(1.5,.36,night);
  const up=win(v,1.12,1.9);h.roof.position.y=.95+up*7;h.roof.rotation.z=up*.22;h.roof.rotation.y=up*.35;h.roof.visible=up<.98;
  h.door.rotation.y=-(w(1)*1.25+win(v,1.9,3)*.6);const dd=win(v,1.6,2.2);h.leaves.forEach((l,k)=>l.rotation.y=l.userData.s*1.5*ease(dd*1.7-k*.06));
  h.glass.material.emissiveIntensity=w(1)*2.4+w(2)*.8;h.glass.material.opacity=.42+w(1)*.45;
  h.glow.forEach(g=>{const n=+g.userData.k||0,on=n?win(v,1.62+n*.045,1.75+n*.045)*(1-win(v,2.3,2.8)):0,kt=g.userData.k==='kitchen'||g.userData.k==='bath'?win(v,2.4,2.95)*.85:0,p=Math.max(on,kt)*1.15+w(1)*.45*(1-up);g.visible=p>.002;g.material.uniforms.p.value=p});
  nums.forEach((q,k)=>{const o=win(v,1.68+k*.04,1.82+k*.04)*(1-win(v,2.05,2.3));q.material.opacity=o;q.visible=o>.01;q.position.y=1+.3*o});
  lamp.intensity=w(1)*7;halo.material.opacity=w(1);halo.visible=cone.visible=w(1)>.01;cone.material.uniforms.p.value=w(1)*.5;cone.material.uniforms.t.value=t;beams.forEach(b=>{b.visible=w(1)>.01;b.material.uniforms.p.value=w(1)*.38;b.material.uniforms.t.value=t});
  board.rotation.x=Math.exp(-(t%7)*.45)*.22*Math.sin(t*4.2);sign.visible=v<.9;sign.position.y=-.2-win(v,.1,.7)*1.6;
  r.render(s,cam);
  tags.forEach((e,k)=>{const o=clamp(w(k)*4-3)*(1-clamp(Math.abs(turn)*3-.4)*(desk.matches?1:0));e.style.opacity=o;e.style.visibility=o?'visible':'hidden';if(desk.matches&&o){const q=points[k].clone().add(root.position).project(cam);e.style.transform=`translate(${(q.x*.5+.5)*W}px,${(.5-q.y*.5)*H}px)`}else e.style.transform=''});
 };
 const moon=new THREE.Color('#8fb0d8');word(document.documentElement.lang);size();
 return{draw,size,word,cv};
}
