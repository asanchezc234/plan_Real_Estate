import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
export {THREE,RoundedBoxGeometry,mergeGeometries};
export const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),mix=(a,b,t)=>a+(b-a)*t,ease=t=>{t=clamp(t);return t*t*t*(t*(t*6-15)+10)},win=(u,a,b)=>ease((u-a)/(b-a));
// ---- procedural surfaces: periodic value noise, summed in octaves
const hash=(x,y,s)=>{let h=Math.imul(x,374761393)+Math.imul(y,668265263)+Math.imul(s,1274126177);h=Math.imul(h^h>>>13,1274126177);return((h^h>>>16)>>>0)/4294967295};
const noise=(x,y,px,py,s)=>{const i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j,u=f*f*(3-2*f),v=g*g*(3-2*g),w=(a,b)=>hash(((a%px)+px)%px,((b%py)+py)%py,s);return mix(mix(w(i,j),w(i+1,j),u),mix(w(i,j+1),w(i+1,j+1),u),v)};
export const fbm=(u,v,fx,fy,o,s=1)=>{let a=.5,r=0,n=0;for(let k=0;k<o;k++){r+=a*noise(u*fx,v*fy,fx,fy,s+k);n+=a;a*=.5;fx*=2;fy*=2}return r/n};
export function surface(size,fn,srgb){ // fn(u,v) -> grey 0..1 or [r,g,b]
 const d=new Uint8Array(size*size*4);for(let y=0;y<size;y++)for(let x=0;x<size;x++){const c=fn(x/size,y/size),k=(y*size+x)*4;for(let i=0;i<3;i++)d[k+i]=255*clamp(Array.isArray(c)?c[i]:c);d[k+3]=255}
 const t=new THREE.DataTexture(d,size,size);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=8;if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.needsUpdate=true;return t}
const rep=(t,x,y=x)=>{const c=t.clone();c.repeat.set(x,y);c.needsUpdate=true;return c};
export function materials(N=512){
 const plank=(u,v)=>{const n=6,r=Math.floor(v*n),o=hash(r,3,9),q=u*2+o,b=Math.floor(q),t=hash(r,((b%2)+2)%2,5),g=fbm(u,v,3,64,4,20+r),e=Math.min(v*n%1,1-v*n%1)*18,j=Math.min(q%1,1-q%1)*60;return{t,g,e:clamp(Math.min(e,j))}};
 const woodC=surface(N,(u,v)=>{const p=plank(u,v),k=(.62+p.t*.3+(p.g-.5)*.55)*(.45+.55*p.e);return[.62*k,.41*k,.255*k]},true),woodB=surface(N,(u,v)=>{const p=plank(u,v);return p.e*.8+p.g*.2});
 const plasterB=surface(N/2,(u,v)=>fbm(u,v,10,10,5,3)),stoneC=surface(N,(u,v)=>{const a=fbm(u,v,4,4,6,40),b=Math.abs(fbm(u,v,3,3,5,71)-.5)*2,k=.13+a*.12+(b<.02?.045*(1-b/.02):0);return[k,k*1.02,k*1.04]},true),stoneR=surface(N/2,(u,v)=>.25+.45*fbm(u,v,5,5,5,44));
 const brush=surface(N/2,(u,v)=>.35+.4*fbm(u,v,2,120,3,8)),patina=surface(N,(u,v)=>.2+.5*Math.pow(fbm(u,v,5,5,6,13),1.6)),copperC=surface(N,(u,v)=>{const a=fbm(u,v,4,4,6,13),k=.75+.45*a;return[.86*k,.42*k+.03*(1-a),.27*k]},true);
 const siding=surface(N/2,(u,v)=>{const q=v*8%1;return .15+.85*q-(q>.93?.8:0)+.05*fbm(u,v,6,60,3,2)}),seam=surface(N/2,(u,v)=>{const q=Math.abs((u*6%1)-.5)*2;return q>.9?1:.35});
 const M=(o)=>new THREE.MeshStandardMaterial(o),P=o=>new THREE.MeshPhysicalMaterial(o);
 return{
  wall:M({color:'#ddd8ce',roughness:.92,bumpMap:rep(plasterB,2),bumpScale:.25}),cap:M({color:'#24292b',roughness:.5,metalness:.6}),
  siding:M({color:'#403f3c',roughness:.55,metalness:.1,bumpMap:rep(siding,1),bumpScale:3}),trim:M({color:'#e9e6df',roughness:.6}),
  roof:P({color:'#4d4c4a',metalness:.85,roughness:.42,roughnessMap:rep(brush,2),bumpMap:rep(seam,1),bumpScale:4,clearcoat:.25,clearcoatRoughness:.4}),
  copper:P({color:'#fff',map:copperC,metalness:1,roughness:.62,roughnessMap:patina,clearcoat:.2,clearcoatRoughness:.3}),
  wood:M({map:woodC,bumpMap:woodB,bumpScale:1.2,roughness:.48}),stone:P({map:stoneC,roughness:.8,roughnessMap:stoneR,clearcoat:.5,clearcoatRoughness:.25}),
  linen:M({color:'#efece5',roughness:.95,bumpMap:rep(plasterB,3),bumpScale:.4}),blanket:M({color:'#94431f',roughness:.98,bumpMap:rep(plasterB,4),bumpScale:.8}),dark:M({color:'#1c2022',roughness:.35,metalness:.4}),
  ceramic:P({color:'#f4f2ee',roughness:.12,clearcoat:1,clearcoatRoughness:.05}),counter:P({color:'#d9d7d2',roughness:.18,clearcoat:.6}),green:M({color:'#5f7a72',roughness:.6}),
  glass:new THREE.MeshStandardMaterial({color:'#9fb3b8',roughness:.06,metalness:.9,transparent:true,opacity:.42,emissive:'#ffb469',emissiveIntensity:0}),stoneT:stoneC,copperT:copperC,patina}
}
// ---- a dark studio with soft boxes, for the reflections
export function studio(r,warm=1){const s=new THREE.Scene();s.background=new THREE.Color('#0b0d0e');const b=(c,i,x,y,z,w,h)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);s.add(m)};
 b('#ffe3c2',9*warm,-6,5,4,4,2.4);b('#dfeaf2',5,6,4,-3,2,5);b('#ffd2a0',3,0,8,0,6,1.2);b('#b8c6cf',1.6,2,1,8,7,.8);b('#c98a5e',2,-7,0,-5,1,5);
 const g=new THREE.PMREMGenerator(r),t=g.fromScene(s,.02).texture;g.dispose();return t}
export const box=(w,h,d,x,y,z)=>{const g=new THREE.BoxGeometry(w,h,d);g.translate(x,y,z);// world-scaled uv so textures keep one size
 const p=g.attributes.position,n=g.attributes.normal,u=g.attributes.uv;for(let i=0;i<p.count;i++){const ax=Math.abs(n.getX(i)),ay=Math.abs(n.getY(i));ay>.5?u.setXY(i,p.getX(i),p.getZ(i)):ax>.5?u.setXY(i,p.getZ(i),p.getY(i)):u.setXY(i,p.getX(i),p.getY(i))}return g};
// every part keeps its own centre, so a wave can raise the parts one after another; nw: 1 new, -1 removed, 0 always there
const part=g=>{g.computeBoundingBox();const c=g.boundingBox.getCenter(new THREE.Vector3()),n=g.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++)a.set([c.x,c.z,g.userData.nw||0],i*3);g.setAttribute('pc',new THREE.BufferAttribute(a,3));return g};
export const mesh=(g,m,cast=true)=>{(Array.isArray(g)?(g.some(q=>q.index)&&g.some(q=>!q.index)&&(g=g.map(q=>q.index?Object.assign(q.toNonIndexed(),{userData:q.userData}):q)),g):[g]).forEach(part);const o=new THREE.Mesh(Array.isArray(g)?mergeGeometries(g):g,m);o.castShadow=cast;o.receiveShadow=true;return o};
// light you can see: a soft additive volume, brightest at the source
export function shaft(a,b,w0,w1,color,power){const L=a.distanceTo(b),g=new THREE.CylinderGeometry(w0,w1,L,40,1,true);const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:2,blending:THREE.AdditiveBlending,uniforms:{c:{value:new THREE.Color(color)},p:{value:power},t:{value:0}},
 vertexShader:'varying vec2 u;varying vec3 n,v;void main(){u=uv;vec4 q=modelViewMatrix*vec4(position,1.);v=-normalize(q.xyz);n=normalize(normalMatrix*normal);gl_Position=projectionMatrix*q;}',
 fragmentShader:'uniform vec3 c;uniform float p,t;varying vec2 u;varying vec3 n,v;float h(vec2 a){return fract(sin(dot(a,vec2(12.9898,78.233)))*43758.5453);}float N(vec2 a){vec2 i=floor(a),f=fract(a);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}void main(){float e=pow(abs(dot(normalize(n),normalize(v))),2.2);float d=.75+.5*N(vec2(u.x*14.,u.y*5.+t*.12))*N(vec2(u.x*31.+4.,u.y*3.-t*.07));gl_FragColor=vec4(c*p*e*d*pow(u.y,1.6),1.);}'});
 const o=new THREE.Mesh(g,m);o.position.copy(a).add(b).multiplyScalar(.5);o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),a.clone().sub(b).normalize());o.renderOrder=5;return o}

