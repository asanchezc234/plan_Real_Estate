"""Atlanta, from open data: building outlines, heights and streets (Overture Maps / OpenStreetMap) on real elevation. 1 unit = 10 m.
city.py first last step width samples"""
import sys,os,json,time;sys.path.insert(0,'/tmp/bh')
from casa import *
for o in list(sc.objects):bpy.data.objects.remove(o)
A,Z,ST,WI,SP=[int(x) for x in sys.argv[1:6]];OUT='/tmp/bh/city'+('' if WI==1152 else str(WI));os.makedirs(OUT,exist_ok=True)
C=json.load(open('/tmp/geo/city.json'));T=C['t'];EX,EY=C['ex'];n=len(T)
def dem(x,y):
    a=(x/EX+1)/2*(n-1);b=(y/EY+1)/2*(n-1);i=min(n-2,max(0,int(a)));j=min(n-2,max(0,int(b)));a=min(1,max(0,a-i));b=min(1,max(0,b-j));return (T[j][i]*(1-a)+T[j][i+1]*a)*(1-b)+(T[j+1][i]*(1-a)+T[j+1][i+1]*a)*b
def green(nn,o):
    p=obj(nn);return P(nn,color=ramp(nn,noise(nn,p,.35,10,.7),[(.35,'#1b2413'),(.55,'#2f3a20'),(.7,'#5c5a48')]),rough=1.)
mat('ground',green);raw('ground',[(-EX+2*EX*i/(n-1),-EY+2*EY*j/(n-1),T[j][i]-.03) for j in range(n) for i in range(n)],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)],'ground')
add('beyond',[bx(-3000,3000,-3000,3000,-6,-4.6)],'ground',0)
def tower(glassy,cols):
    """Curtain wall: floors every 3.6 m, bays every 1.5 m, some rooms lit, a different tint per building."""
    def f(nn,o):
        g=nn('ShaderNodeNewGeometry');p=g.outputs['Position'];N_=nn('ShaderNodeSeparateXYZ',{'Vector':g.outputs['True Normal']});s=nn('ShaderNodeSeparateXYZ',{'Vector':p});M=lambda a,b,op:nn('ShaderNodeMath',{0:a,1:b},operation=op).outputs[0]
        u=M(M(s.outputs[0],N_.outputs[1],'MULTIPLY'),M(s.outputs[1],N_.outputs[0],'MULTIPLY'),'SUBTRACT');r=g.outputs['Random Per Island'];bay=.3 if glassy else .42;fl=.38
        fu=M(M(u,bay,'DIVIDE'),0,'FRACT');fz=M(M(s.outputs[2],fl,'DIVIDE'),0,'FRACT');win=M(M(M(fu,.1 if glassy else .28,'GREATER_THAN'),M(fz,.24 if glassy else .38,'GREATER_THAN'),'MULTIPLY'),M(nn('ShaderNodeMath',{0:N_.outputs[2]},operation='ABSOLUTE').outputs[0],.5,'LESS_THAN'),'MULTIPLY')
        cell=nn('ShaderNodeCombineXYZ',{'X':M(M(u,bay*2.5,'DIVIDE'),0,'FLOOR'),'Y':M(M(s.outputs[2],fl,'DIVIDE'),0,'FLOOR'),'Z':M(r,99.,'MULTIPLY')}).outputs[0];rnd_=nn('ShaderNodeTexWhiteNoise',{'Vector':cell}).outputs[0];lit=M(M(rnd_,.80,'GREATER_THAN'),win,'MULTIPLY')
        base=ramp(nn,r,[(i/(len(cols)-1),c) for i,c in enumerate(cols)]);gl=mixc(nn,r,'#1d2c36','#35454b')
        k=P(nn,color=mixc(nn,win,base,gl),rough=nn('ShaderNodeMapRange',{0:win,3:.75,4:.07}).outputs[0],metal=nn('ShaderNodeMapRange',{0:win,3:0.,4:.55}).outputs[0],emit='#ffae5e',es=M(lit,M(rnd_,3.2,'MULTIPLY'),'MULTIPLY'));return k
    return f
mat('tall',tower(True,['#8d8a83','#5d6468','#a59b8a','#6e5a4c','#70787b']));mat('low',tower(False,['#a39482','#7c4f3e','#8d8578','#c0b7a6','#5e4436']));mat('gold',lambda nn,o:P(nn,color='#c98a3c',metal=1.,rough=.3,emit='#ff9d3d',es=.9));mat('sidingroof',lambda nn,o:P(nn,color=ramp(nn,island(nn),[(0,'#4a4642'),(.5,'#6d675f'),(1,'#3a3c3e')]),rough=.9))
ACC={k:([],[]) for k in('tall','low','gold')}
def prism(pts,z0,z1,m,sx=1.,taper=None):
    v,f=ACC[m];cx=sum(p[0] for p in pts)/len(pts);cy=sum(p[1] for p in pts)/len(pts);a=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(pts,pts[1:]+pts[:1]));pts=pts if a>0 else pts[::-1];k=len(v);n=len(pts);t=1 if taper is None else taper
    v+=[(cx+(x-cx)*sx,cy+(y-cy)*sx,z0) for x,y in pts]+[(cx+(x-cx)*sx*t,cy+(y-cy)*sx*t,z1) for x,y in pts];f+=[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for i in range(n)]+[tuple(range(k+n,k+2*n))]
occ=set()
for pts,h,mh,g,name,rs,rh in C['b']:
    for x,y in pts+[[sum(p[0] for p in pts)/len(pts),sum(p[1] for p in pts)/len(pts)]]:occ.add((round(x),round(y)))
    g-=.05
    if name=='Bank of America Plaza':  # shaft, stepped crown, open gilded spire: 312 m to the tip
        prism(pts,g,g+22.6,'tall')
        for i,(s,a,b) in enumerate(((.86,22.6,23.6),(.72,23.6,24.6),(.6,24.6,25.4))):prism(pts,g+a,g+b,'tall',s)
        for i in range(14):prism(pts,g+25.4+i*.4,g+25.4+i*.4+.12,'gold',.5*(1-i/15))
        prism(pts,g+25.4,g+31.2,'gold',.05,.2);continue
    if name=='One Atlantic Center':prism(pts,g,g+20.5,'tall');prism(pts,g+20.5,g+24.2,'gold',.85,.06);continue
    if name=='191 Peachtree Tower':prism(pts,g,g+21.6,'tall');prism(pts,g+21.6,g+23.4,'gold',.42);continue
    prism(pts,g+mh,g+max(h,mh+.3),'tall' if h>4.5 else 'low')
for m,(v,f) in ACC.items():raw('b'+m,v,f,m,None,False)
# streets as ribbons; traffic is light on the main ones
W={'motorway':1.5,'trunk':1.1,'primary':1.0,'secondary':.8,'tertiary':.65,'residential':.45,'unclassified':.45}
def traffic(nn,o):
    p=obj(nn);d=nn('ShaderNodeTexNoise',{'Vector':p,'Scale':1.1,'Detail':2.}).outputs[0];return P(nn,color='#33302c',rough=.7,emit=mixc(nn,ramp(nn,noise(nn,p,.02,1),[(.45,0.),(.55,1.)]),'#ff8a3c','#ffd9a8'),es=nn('ShaderNodeMapRange',{0:d,1:.5,2:.72,3:.15,4:7.}).outputs[0])
mat('traffic',traffic);mat('lane',lambda nn,o:P(nn,color='#46423d',rough=.8,emit='#ff9a4e',es=nn('ShaderNodeMapRange',{0:noise(nn,obj(nn),.9,1),1:.56,2:.75,3:.0,4:2.2}).outputs[0]))
RB={'traffic':([],[]),'lane':([],[])}
for c,l in C['r']:
    m='traffic' if c in('motorway','trunk','primary','secondary') else 'lane';v,f=RB[m];w=W[c]/2;q=[]
    for a,b in zip(l,l[1:]):
        k=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/6));q+=[(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k) for i in range(k)]
    q.append(tuple(l[-1][:2]));k=len(v)
    for i,(x,y) in enumerate(q):
        a=q[max(0,i-1)];b=q[min(len(q)-1,i+1)];d=math.hypot(b[0]-a[0],b[1]-a[1]) or 1;nx,ny=-(b[1]-a[1])/d*w,(b[0]-a[0])/d*w;z=dem(x,y)+(.09 if m=='traffic' else .05);v+=[(x+nx,y+ny,z),(x-nx,y-ny,z)]
        for s in(-1,0,1):occ.add((round(x+nx*s*1.3),round(y+ny*s*1.3)))
        if i:f.append((k+2*i-2,k+2*i-1,k+2*i+1,k+2*i))
for m,(v,f) in RB.items():raw('r'+m,v,f,m,None,False)
# the tree canopy, wherever there is no building or street
q=[];r=random.Random(3)
while len(q)<62000:
    x,y=r.uniform(-EX,EX),r.uniform(-EY,EY)
    dt=min(1,math.hypot(x/60,(y+60)/90))
    if (round(x),round(y)) in occ or r.random()>.25+.75*dt:continue
    q.append((x,y,dem(x,y)+.35))
me=bpy.data.meshes.new('canopy');me.from_pydata(q,[],[]);o=bpy.data.objects.new('canopy',me);COL.objects.link(o)
mat('crown',leaf('#26401a','#46602a','#7a6a2c'));onpoints(o,[leafmesh(k,90,.36,.34,'crown') for k in range(5)],.7,1.7,'crowns')
def air(nn,o):
    p=obj(nn);z=nn('ShaderNodeSeparateXYZ',{'Vector':p}).outputs[2];nn.t.links.new(nn('ShaderNodeVolumeScatter',{'Color':(1,.98,.95,1),'Density':nn('ShaderNodeMapRange',{0:z,1:0.,2:26.,3:.0032,4:.0004}).outputs[0],'Anisotropy':.6}).outputs[0],o.inputs['Volume'])
mat('air',air);add('air',[bx(-520,520,-640,640,-4.5,46)],'air',0)
sky,bg=world();d,al=sun_dir(16.75,292);sky.sun_elevation=al;sky.sun_rotation=math.atan2(d.x,d.y);sky.sun_disc=False;bg.inputs[1].default_value=.2
s=bpy.data.lights.new('sun','SUN');s.energy=6.5;s.color=(1,.6,.34);s.angle=.0093;o=bpy.data.objects.new('sun',s);d=Vector((d.x,d.y,max(.16,d.z))).normalized();o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();COL.objects.link(o)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));COL.objects.link(cam);sc.camera=cam;cam.data.clip_end=6000
S=sc;S.render.engine='CYCLES';S.cycles.samples=SP;S.cycles.use_denoising=True;S.cycles.adaptive_threshold=.08;S.cycles.volume_bounces=0;S.cycles.max_bounces=3;S.render.resolution_x=WI;S.render.resolution_y=WI*9//16;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.35;S.render.use_persistent_data=True;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
for i in range(A,Z,ST):
    p=f'{OUT}/{i:03d}.jpg'
    if os.path.exists(p):continue
    t=i/16;e=t*t*(3-2*t);a=Vector((-95,-430,48));c=Vector((-60,-330,30));b=Vector((150,-150,13));q=a*(1-e)**2+c*2*e*(1-e)+b*e*e;w=Vector((-5,-20,9)).lerp(Vector((60,120,2)),e**1.5);cam.data.lens=mix(38,26,e) if 0 else 38-12*e;cam.location=q;cam.rotation_euler=(w-q).to_track_quat('-Z','Y').to_euler();t0=time.time();S.render.filepath=p;bpy.ops.render.render(write_still=True);print('city',i,round(time.time()-t0,1),flush=True)
