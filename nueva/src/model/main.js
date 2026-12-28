import {maqueta} from './maqueta.js';
// Runs the scale model: buttons choose a use, dragging turns it. It draws only while it is on screen and something moves.
export async function start(sec,{still=false}={}){
 await Promise.all([document.fonts.load('600 40px "Mona Sans"'),document.fonts.load('500 40px "Mona Sans"')]);
 const stage=sec.querySelector('.model'),picks=[...sec.querySelectorAll('.us button')],m=maqueta(stage,{small:innerWidth<760,still});
 let v=0,from=0,to=0,p=1,span=1,t=0,last=0,raf=0,seen=false,until=0,turn=0,spin=0,held=false,tour=0;
 const go=now=>{raf=0;if(!seen||document.hidden)return;const d=Math.min(.05,(now-(last||now))/1000);last=now;t+=d;
  if(p<1){p=Math.min(1,p+d/span);const e=p*p*p*(p*(p*6-15)+10);v=from+(to-from)*e;turn+=(0-turn)*Math.min(1,d*4)}
  if(!held&&spin){turn+=spin*d;spin*=Math.exp(-2.6*d);if(Math.abs(spin)<.01)spin=0}
  if(Math.abs(turn)>Math.PI)turn-=Math.sign(turn)*2*Math.PI;
  m.draw(v,t,turn);if(now<until||p<1||held||spin)raf=requestAnimationFrame(go);else last=0};
 const wake=(s=12)=>{until=Math.max(until,performance.now()+s*1000);raf||=requestAnimationFrame(go)};
 const show=(i,own)=>{picks.forEach((b,k)=>{b.setAttribute('aria-pressed',String(k===i));b.closest('.us').classList.toggle('on',k===i)});from=v;to=i;p=0;span=Math.min(2.8,1.1+Math.abs(to-v)*.9);if(own){clearTimeout(tour);tour=-1}wake()};
 picks.forEach((b,i)=>b.addEventListener('click',()=>show(i,true)));
 let x0=0,a0=0,lx=0,lt=0;const c=m.cv;
 c.addEventListener('pointerdown',e=>{held=true;x0=lx=e.clientX;a0=turn;lt=e.timeStamp;spin=0;c.setPointerCapture(e.pointerId);clearTimeout(tour);tour=-1;wake()});
 c.addEventListener('pointermove',e=>{if(!held)return;turn=a0-(e.clientX-x0)*.0062;const dt=Math.max(1,e.timeStamp-lt)/1000;spin=.6*spin+.4*Math.max(-6,Math.min(6,-(e.clientX-lx)*.0062/dt));lx=e.clientX;lt=e.timeStamp});
 const drop=e=>{if(!held)return;held=false;if(e.timeStamp-lt>90)spin=0;wake()};c.addEventListener('pointerup',drop);c.addEventListener('pointercancel',drop);
 const next=()=>{if(to<3){show(to+1);tour=setTimeout(next,(span+3.2)*1000)}};
 new IntersectionObserver(([e])=>{seen=e.isIntersecting;last=0;if(seen)wake();if(e.intersectionRatio>.55&&!tour)tour=setTimeout(next,2600)},{threshold:[0,.55]}).observe(stage);
 new ResizeObserver(()=>{m.size();m.draw(v,t,turn)}).observe(stage);
 new MutationObserver(()=>{m.word(document.documentElement.lang);m.draw(v,t,turn)}).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
 document.addEventListener('visibilitychange',()=>{last=0;if(!document.hidden)wake()});
 c.addEventListener('webglcontextlost',e=>{e.preventDefault();stage.classList.remove('live')});
 m.draw(0,0);stage.classList.add('live');return m;
}
