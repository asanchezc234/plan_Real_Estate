// The crane builds the house of the videos: floor, floor, roof. The trips are a film from Blender; the rooms are real buttons that sit exactly on its windows.
const box=document.getElementById('videos'),$=s=>box.querySelector(s),$$=s=>[...box.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,small=matchMedia('(max-width:899px),(max-aspect-ratio:1/1)'),view=$('.view'),world=$('.world'),[go,hang,end]=$$('.world>video'),drop=$('.drop'),rooms=$$('.room'),still=$('.still'),skip=$('.skip-build'),tour=$('#tour'),layers=[...tour.querySelectorAll('video')],D=JSON.parse(box.dataset.film),at=u=>(box.dataset.base||'')+u;
const ease=t=>(t=Math.min(1,Math.max(0,t)),t*t*t*(t*(t*6-15)+10)),mix=(a,b,t)=>a+(b-a)*t,px=x=>640+(x-3.2)*31.05,pz=z=>384-(z-7.5)*32;
let zoom=0,zoomAt=0,state='wait',lit=0,near=false,held=calm||!!navigator.connection?.saveData,stops=[],stop=0,front=0,turn=0;
// The window over the picture: wide for the crane, closer for the finished house.
function frame(){
 const W=view.clientWidth,H=view.clientHeight,a=W/H,p=small.matches,z=ease(zoom),w0=p?Math.min(15.8,23.6*a):Math.min(39.6,Math.max(33.5,17.6*a)),w1=p?Math.min(w0,Math.max(10.9,12.2*a)):Math.min(w0,Math.max(23.6,12.5*a));
 const w=mix(w0,w1,z),h=w/a,cx=p?mix(3.2,4.9,z):mix(3.6,6.7,z),low=p?mix(-1.9,-1.5,z):mix(-1.7,-1.25,z),s=W/(w*32);
 let x=px(cx)-w*16,y=pz(low)-h*32;x=Math.max(p?384:0,Math.min((p?896:1280)-w*32,x));y=Math.max(0,Math.min(768-h*32,y));world.style.transform=`scale(${s}) translate(${-x}px,${-y}px)`;
}
let slow=3200,moving=0;
function closer(){cancelAnimationFrame(moving);zoomAt||=performance.now();const t=(performance.now()-zoomAt)/slow;zoom=calm?1:Math.min(1,t);frame();if(zoom<1)moving=requestAnimationFrame(closer);else box.dispatchEvent(new Event('settled'))}
const light=n=>{if(n<=lit)return;lit=n;rooms.forEach(r=>r.classList.toggle('lit',+r.dataset.floor<lit));play()};
function finish(){state='done';[go,hang,end].forEach(v=>v.pause());drop.classList.remove('on');skip.hidden=true;box.classList.add('done');light(2);rest();closer()}
// Finished before the film was: whatever was still in the air goes, and the crane waits where the film would have left it.
function rest(){if(end.classList.contains('on'))return;[go,hang].forEach(v=>v.classList.remove('on'));if(held)return;end.preload='auto';load(end);end.addEventListener('seeked',()=>{if(end.currentTime>end.duration-.5)showFilm(end)},{once:true});const last=()=>{end.currentTime=Math.max(0,end.duration-.05)};end.readyState?last():end.addEventListener('loadedmetadata',last,{once:true})}
// The person goes on before the crane is done: the house is finished at once and the window reaches its place, so the next shot begins on this same picture.
function leave(){if(state==='done'&&zoom>=1)return;box.classList.add('leaving');zoomAt=performance.now()-zoom*550;slow=550;state==='done'?closer():finish()}
const load=v=>{if(!v.src){v.src=at(v.dataset[small.matches?'m':'w']);v.load()}};
const showFilm=v=>{v.classList.add('on');[go,hang,end].forEach(o=>o!==v&&o.classList.remove('on'))};
function start(){
 if(state!=='wait')return;if(held)return finish();state='go';load(go);go.play().then(()=>showFilm(go)).catch(finish);watch();
}
function watch(){
 if(state==='done')return;
 if(state==='go'){const t=go.currentTime;if(t>D.lit[0])light(1);if(t>D.lit[1])light(2);if(t>2){load(hang);load(end)}}
 if(state==='free'&&(hang.currentTime>=D.half-.03&&hang.currentTime<D.half+.2)){state='end';end.currentTime=0;end.play().then(()=>{showFilm(end);hang.pause()}).catch(finish)}
 if(state==='end'&&end.currentTime>D.zoom&&!zoomAt)closer();
 requestAnimationFrame(watch)
}
go.addEventListener('ended',()=>{state='hang';hang.currentTime=0;hang.play().then(()=>{showFilm(hang);drop.classList.add('on');setTimeout(free,D.wait*1e3)}).catch(finish)});
end.addEventListener('ended',finish);[go,hang,end].forEach(v=>v.addEventListener('error',()=>v.src&&finish()));
function free(){if(state!=='hang')return;state='free';drop.classList.remove('on')}
drop.addEventListener('click',free);skip.addEventListener('click',()=>{finish();rooms[0].focus({preventScroll:true})});
// Room clips: eight at once on a computer, one floor at a time on a phone.
const clips=rooms.map(r=>r.querySelector('video'));
function play(){clips.forEach((v,i)=>{const r=rooms[i],on=near&&!held&&!tour.open&&r.classList.contains('lit')&&(!small.matches||lit<2||+r.dataset.floor===turn);
 if(on){if(!v.src){v.src=at(v.dataset.src);v.addEventListener('playing',()=>v.classList.add('on'),{once:true})}v.play().catch(()=>{})}else v.pause()})}
setInterval(()=>{if(small.matches&&near&&lit>1&&!held){turn^=1;play()}},6000);
const label=()=>{still.setAttribute('aria-pressed',String(held))};
still.addEventListener('click',()=>{held=!held;label();if(held&&(state==='go'||state==='hang'))[go,hang].forEach(v=>v.pause());else if(state==='go')go.play();else if(state==='hang')hang.play();play()});label();
// The tour: one room after another, in two layers so each melts into the next.
const visit=n=>{stop=(n+stops.length)%stops.length;const s=stops[stop],v=layers[front^=1],w=layers[front^1];v.poster=at(s.dataset.poster);v.src=at(s.dataset.clip);v.controls=calm;v.classList.add('on');w.classList.remove('on');w.controls=false;w.pause();if(!calm)v.play().catch(()=>{});
 const b=s.querySelector('b'),l=[...b.querySelectorAll('span')].find(x=>x.lang===document.documentElement.lang)||b;tour.querySelector('p').textContent=l.textContent+' ('+(stop+1)+'/'+stops.length+')'};
layers.forEach(v=>v.addEventListener('ended',()=>{if(tour.open&&!calm&&v===layers[front])visit(stop+1)}));
rooms.forEach(b=>b.addEventListener('click',()=>{stops=rooms;tour.showModal();visit(rooms.indexOf(b));play()}));
tour.addEventListener('click',e=>{const g=e.target.closest('[data-go]');if(g)visit(stop+ +g.dataset.go);else if(e.target===tour||e.target.closest('.x'))tour.close()});
tour.addEventListener('keydown',e=>{const n={ArrowRight:1,ArrowLeft:-1}[e.key];if(n&&e.target.tagName!=='VIDEO'){e.preventDefault();visit(stop+n)}});
tour.addEventListener('close',()=>{layers.forEach(v=>{v.pause();v.classList.remove('on')});stops[stop]?.focus({preventScroll:true});play()});
new ResizeObserver(frame).observe(view);frame();
if(calm)finish();
box.addEventListener('leave',leave);if('leave' in box.dataset)leave();
new IntersectionObserver(([e],o)=>{if(e.isIntersecting){o.disconnect();if(!held)load(go);$$('img[data-src]').forEach(i=>{i.src=at(held&&i.dataset.still||i.dataset.src)})}},{rootMargin:'900px 0px'}).observe(view);
new IntersectionObserver(([e],o)=>{if(e.isIntersecting){o.disconnect();start()}},{threshold:.55}).observe(view);
new IntersectionObserver(([e])=>{near=e.isIntersecting;play();if(state==='go')near&&!held?go.play().catch(()=>{}):go.pause()},{rootMargin:'10% 0px'}).observe(view);
