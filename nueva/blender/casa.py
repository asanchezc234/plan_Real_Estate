"""The IQ Home model house, built in Blender from the same floor plan the page draws (src/plan.py). Metres; 50 plan units = 1 m."""
import bpy, math, random, sys
from mathutils import Vector, Matrix
R=random.Random(7); H=2.55
X=lambda x:(x-450)/50
Y=lambda y:-(y-210)/50
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; COL=sc.collection
# ------------------------------------------------------------------ materials
class N:
    """Small helper around a node tree."""
    def __init__(s,t): s.t=t
    def __call__(s,kind,_in=None,**props):
        n=s.t.nodes.new(kind)
        for k,v in props.items(): setattr(n,k,v)
        for k,v in (_in or {}).items():
            i=n.inputs[k]
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
            else: i.default_value=v
        return n
def rgb(h): 
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in c)+(1,)
MATS={}
def mat(name,fn):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); n=N(t); out=n('ShaderNodeOutputMaterial'); sh=fn(n,out)
    if sh is not None: t.links.new(sh.outputs[0],out.inputs['Surface'])
    MATS[name]=m; return m
def ramp(n,fac,stops):
    r=n('ShaderNodeValToRGB',{'Fac':fac}); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for q,(p,c) in zip(e,stops): q.position=p; q.color=rgb(c) if isinstance(c,str) else (c,c,c,1)
    return r.outputs['Color']
def noise(n,vec,scale,detail=6,rough=.55,dist=0): return n('ShaderNodeTexNoise',{'Vector':vec,'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist}).outputs[0]
def obj(n): return n('ShaderNodeNewGeometry').outputs['Position']
def island(n): return n('ShaderNodeNewGeometry').outputs['Random Per Island']
def stretch(n,vec,s,off=None):
    m=n('ShaderNodeMapping',{'Vector':vec,'Scale':s}); 
    if off is not None: m.inputs['Location'].default_value=(0,0,0); n.t.links.new(n('ShaderNodeCombineXYZ',{'X':n('ShaderNodeMath',{0:off,1:37.},operation='MULTIPLY').outputs[0],'Y':n('ShaderNodeMath',{0:off,1:91.},operation='MULTIPLY').outputs[0]}).outputs[0],m.inputs['Location'])
    return m.outputs[0]
def bump(n,h,strength=.3,dist=.01): return n('ShaderNodeBump',{'Height':h,'Strength':strength,'Distance':dist}).outputs[0]
def mixc(n,f,a,b,mode='MIX'):
    m=n('ShaderNodeMix',data_type='RGBA',blend_type=mode)
    for i,v in((0,f),(6,a),(7,b)):
        if isinstance(v,bpy.types.NodeSocket): n.t.links.new(v,m.inputs[i])
        else: m.inputs[i].default_value=rgb(v) if isinstance(v,str) else v
    return m.outputs[2]
def P(n,**k):
    ren={'color':'Base Color','rough':'Roughness','metal':'Metallic','normal':'Normal','coat':'Coat Weight','coatr':'Coat Roughness','trans':'Transmission Weight','sheen':'Sheen Weight','sss':'Subsurface Weight','emit':'Emission Color','es':'Emission Strength','alpha':'Alpha','spec':'Specular IOR Level','ior':'IOR'}
    return n('ShaderNodeBsdfPrincipled',{ren[a]:(rgb(b) if isinstance(b,str) else b) for a,b in k.items()})
def painted(color,rough=.55,var=.18,grain=True):
    def f(n,o):
        p=obj(n);i=island(n);a=noise(n,stretch(n,p,(1.2,1.2,14),i),2.2,8);d=noise(n,p,.9,4)
        c=mixc(n,n('ShaderNodeMath',{0:d,1:var},operation='MULTIPLY').outputs[0],color,'#8a8378');c=mixc(n,n('ShaderNodeMath',{0:i,1:.16},operation='MULTIPLY').outputs[0],c,'#000000')
        return P(n,color=c,rough=ramp(n,d,[(.3,rough-.1),(.7,rough+.12)]),normal=bump(n,noise(n,stretch(n,p,(3,3,60),i),6,6) if grain else noise(n,p,90,3),.12,.004))
    return f
def wood(c1,c2,c3,axis=0,rough=.38,scale=1):
    def f(n,o):
        i=island(n);s=[26*scale]*3;s[axis]=1.7*scale;v=stretch(n,obj(n),s,i);g=noise(n,v,1,9,.62,.6);w=n('ShaderNodeTexWave',{'Vector':v,'Scale':.35,'Distortion':7.,'Detail':4.},wave_type='BANDS').outputs[0]
        c=ramp(n,n('ShaderNodeMath',{0:g,1:n('ShaderNodeMath',{0:w,1:.22},operation='MULTIPLY').outputs[0]},operation='ADD').outputs[0],[(.32,c1),(.55,c2),(.8,c3)])
        c=mixc(n,n('ShaderNodeMath',{0:i,1:.42},operation='MULTIPLY').outputs[0],c,c1)
        return P(n,color=c,rough=ramp(n,g,[(.3,rough+.14),(.8,rough-.06)]),normal=bump(n,g,.18,.003),coat=.12,coatr=.3)
    return f
mat('siding',painted('#33373a',.5));mat('trim',painted('#efece4',.45,.1));mat('wall',painted('#ebe6db',.85,.02,False));mat('cabinet',painted('#5b7770',.38,.08,False));mat('white',painted('#f4f2ed',.35,.05,False));mat('black',lambda n,o:P(n,color='#141617',rough=.38,metal=.4))
mat('oak',wood('#6b4526','#a4713f','#c89a64',0));mat('walnut',wood('#2c1a10','#573521','#7c5033',0));mat('door',wood('#4a2413','#8a4a25','#b06a38',2,.32));mat('deck',wood('#4b3a2c','#7a614a','#978069',0,.6))
mat('cap',lambda n,o:P(n,color='#17191a',rough=.5))
def shingle(n,o):
    i=island(n);p=obj(n);g=noise(n,p,260,2);c=ramp(n,i,[(0,'#232425'),(.35,'#34353a'),(.6,'#2b2a2a'),(.85,'#474643'),(1,'#1d1e20')]);c=mixc(n,ramp(n,g,[(.42,0.),(.62,.55)]),c,'#6d6a66');c=mixc(n,n('ShaderNodeMath',{0:noise(n,p,.5,4),1:.3},operation='MULTIPLY').outputs[0],c,'#4a4a3a')
    return P(n,color=c,rough=.92,normal=bump(n,g,.7,.004))
mat('shingle',shingle)
def brick(n,o):
    p=obj(n);sx=n('ShaderNodeSeparateXYZ',{'Vector':p});u=n('ShaderNodeMath',{0:sx.outputs[0],1:sx.outputs[1]},operation='ADD').outputs[0];v=n('ShaderNodeCombineXYZ',{'X':u,'Y':sx.outputs[2]}).outputs[0]
    b=n('ShaderNodeTexBrick',{'Vector':v,'Scale':1.,'Mortar Size':.006,'Mortar Smooth':.3,'Brick Width':.215,'Row Height':.075,'Color1':rgb('#7d4532'),'Color2':rgb('#54302a'),'Mortar':rgb('#a79f92')});g=noise(n,p,45,6)
    return P(n,color=mixc(n,.5,b.outputs[0],ramp(n,g,[(.3,'#5a3a30'),(.7,'#a9826d')]),'OVERLAY'),rough=.88,normal=bump(n,n('ShaderNodeMath',{0:n('ShaderNodeMath',{0:1.,1:b.outputs[1]},operation='SUBTRACT').outputs[0],1:n('ShaderNodeMath',{0:g,1:.25},operation='MULTIPLY').outputs[0]},operation='ADD').outputs[0],.8,.01))
mat('brick',brick)
def concrete(c='#a7a39a'):
    def f(n,o):
        p=obj(n);g=noise(n,p,1.6,10,.65);h=noise(n,p,70,4);return P(n,color=mixc(n,g,c,'#6f6c66'),rough=.82,normal=bump(n,n('ShaderNodeMath',{0:g,1:h},operation='ADD').outputs[0],.25,.006))
    return f
mat('concrete',concrete());mat('asphalt',concrete('#4a4a4b'))
def tile(n,o):
    p=obj(n);b=n('ShaderNodeTexBrick',{'Vector':p,'Scale':1.,'Mortar Size':.004,'Brick Width':.6,'Row Height':.3,'Color1':rgb('#d8d4cb'),'Color2':rgb('#c9c5bc'),'Mortar':rgb('#8b877f')});g=noise(n,p,3,8,.6,1.5);return P(n,color=mixc(n,.35,b.outputs[0],ramp(n,g,[(.4,'#c9c4b9'),(.6,'#ece9e2')]),'MULTIPLY'),rough=.18,normal=bump(n,b.outputs[1],-.5,.003),coat=.3)
mat('tile',tile)
def marble(n,o):
    g=noise(n,obj(n),2.4,12,.62,2.2);return P(n,color=ramp(n,g,[(.44,'#efede8'),(.5,'#a9a7a4'),(.53,'#eceae5')]),rough=.14,coat=.4)
mat('marble',marble)
mat('ceramic',lambda n,o:P(n,color='#f3f2ef',rough=.08,coat=.6));mat('steel',lambda n,o:P(n,color='#b9bcbe',metal=1.,rough=ramp(n,noise(n,stretch(n,obj(n),(240,240,1.2)),2,3),[(.3,.24),(.7,.3)])));mat('copper',lambda n,o:P(n,color=mixc(n,noise(n,obj(n),3,6),'#b5633c','#7b3617'),metal=1.,rough=.34))
def cloth(c,c2=None,s=340):
    def f(n,o):
        p=obj(n);w=n('ShaderNodeMath',{0:n('ShaderNodeTexWave',{'Vector':p,'Scale':s/6},bands_direction='X').outputs[0],1:n('ShaderNodeTexWave',{'Vector':p,'Scale':s/6},bands_direction='Y').outputs[0]},operation='ADD').outputs[0]
        return P(n,color=mixc(n,noise(n,p,2.5,5),c,c2 or c),rough=.95,sheen=.35,normal=bump(n,n('ShaderNodeMath',{0:noise(n,p,7,5,.6,.8),1:n('ShaderNodeMath',{0:w,1:.04},operation='MULTIPLY').outputs[0]},operation='ADD').outputs[0],.45,.03))
    return f
mat('linen',cloth('#f1eee7','#ddd8cd'));mat('blanket',cloth('#8f452a','#6b2f1a'));mat('grey',cloth('#5d625f','#464b49'));mat('rug',cloth('#cfc4b0','#a99b84',120));mat('curtain',lambda n,o:n('ShaderNodeMixShader',{0:.55,1:P(n,color='#e9e2d3',rough=.95).outputs[0],2:n('ShaderNodeBsdfTranslucent',{'Color':rgb('#f0dfc2')}).outputs[0]}))
def glass(n,o):
    lp=n('ShaderNodeLightPath');g=n('ShaderNodeBsdfGlossy',{'Roughness':.0,'Color':(1,1,1,1)});t=n('ShaderNodeBsdfTransparent',{'Color':(.93,.96,.95,1)});fr=n('ShaderNodeFresnel',{'IOR':1.5});f=n('ShaderNodeMath',{0:fr.outputs[0],1:1.6},operation='MULTIPLY',use_clamp=True);return n('ShaderNodeMixShader',{0:f.outputs[0],1:t.outputs[0],2:g.outputs[0]})
mat('glass',glass);mat('bulb',lambda n,o:P(n,color='#fff3df',emit='#ffb566',es=0.))
mat('bulbdim',lambda n,o:P(n,color='#3a2c1c',emit='#ffb060',es=1.2,rough=.1));mat('soil',lambda n,o:P(n,color=ramp(n,noise(n,obj(n),5,10,.7),[(.3,'#2a1c12'),(.6,'#503521'),(.8,'#7b5a3c')]),rough=1.,normal=bump(n,noise(n,obj(n),22,8),.9,.05)));mat('mulch',lambda n,o:P(n,color=ramp(n,noise(n,stretch(n,obj(n),(20,60,20)),2,8),[(.3,'#1c120c'),(.7,'#4c3222')]),rough=1.,normal=bump(n,noise(n,stretch(n,obj(n),(20,60,20)),2,8),1.,.06)))
mat('lawn',lambda n,o:P(n,color=ramp(n,noise(n,obj(n),.7,8),[(.3,'#1c2712'),(.7,'#31401c')]),rough=1.))
def leaf(a,b,c):
    def f(n,o):
        i=n('ShaderNodeObjectInfo').outputs['Random'];col=ramp(n,i,[(0,a),(.5,b),(1,c)]);col=mixc(n,noise(n,obj(n),.35,4),col,a);return n('ShaderNodeMixShader',{0:.38,1:P(n,color=col,rough=.45,spec=.35).outputs[0],2:n('ShaderNodeBsdfTranslucent',{'Color':col}).outputs[0]})
    return f
mat('grass',leaf('#2f4a1b','#4f6d2a','#7c8a3f'));mat('leaves',leaf('#24401a','#3f6326','#6c8534'));mat('shrub',leaf('#1d3518','#2f4c22','#4a6a2f'));mat('bark',lambda n,o:P(n,color=ramp(n,noise(n,stretch(n,obj(n),(14,14,2)),2,9,.7),[(.35,'#2a211a'),(.65,'#6b5b4b')]),rough=1.,normal=bump(n,noise(n,stretch(n,obj(n),(14,14,2)),2,9,.7),1.,.04)))
# ------------------------------------------------------------------ geometry
F=((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))
def bx(x0,x1,y0,y1,z0,z1): return [(x,y,z) for x in sorted((x0,x1)) for y in sorted((y0,y1)) for z in sorted((z0,z1))]
def cb(w,d,h,x,y,z): return bx(x-w/2,x+w/2,y-d/2,y+d/2,z-h/2,z+h/2)
def add(name,boxes,m,bevel=.004,parent=None,origin=None,seg=2,smooth=False):
    v=[];f=[]
    for b in boxes:
        k=len(v);v+=b;f+=[tuple(k+i for i in q) for q in F]
    me=bpy.data.meshes.new(name);o=Vector(origin or (0,0,0));me.from_pydata([tuple(Vector(p)-o) for p in v],[],f);me.materials.append(MATS[m]);me.update();ob=bpy.data.objects.new(name,me);ob.location=o;COL.objects.link(ob)
    if bevel:
        b=ob.modifiers.new('b','BEVEL');b.width=bevel;b.segments=seg;b.limit_method='ANGLE'
    if parent: ob.parent=parent
    if smooth:
        for p in me.polygons:p.use_smooth=True
    return ob
def raw(name,v,f,m,parent=None,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.materials.append(MATS[m]);ob=bpy.data.objects.new(name,me);COL.objects.link(ob)
    if smooth:
        for p in me.polygons:p.use_smooth=True
    if parent:ob.parent=parent
    return ob
def soft(name,w,d,h,x,y,z,m,sub=3,puff=.5,parent=None,wr=.0,rot=0):
    """A cushion: a box rounded by subdivision, with folds from noise."""
    ob=add(name,[cb(w,d,h,0,0,0)],m,0,parent);ob.location=(x,y,z);ob.rotation_euler.z=rot
    b=ob.modifiers.new('b','BEVEL');b.width=min(w,d,h)*.42*puff+.01;b.segments=3;s=ob.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    if wr:
        t=bpy.data.textures.new(name,'CLOUDS');t.noise_scale=.22;t.noise_depth=3;q=ob.modifiers.new('d','DISPLACE');q.texture=t;q.strength=wr;q.texture_coords='GLOBAL'
    for p in ob.data.polygons:p.use_smooth=True
    return ob
def cyl(name,r,h,x,y,z,m,r2=None,parent=None,n=40):
    r2=r if r2 is None else r2;v=[];f=[]
    for i in range(n):
        a=2*math.pi*i/n;v+=[(x+r*math.cos(a),y+r*math.sin(a),z),(x+r2*math.cos(a),y+r2*math.sin(a),z+h)]
    f=[(2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1) for i in range(n)]+[tuple(range(0,2*n,2))[::-1],tuple(range(1,2*n,2))];ob=raw(name,v,f,m,parent,False);b=ob.modifiers.new('b','BEVEL');b.width=.008;b.segments=2;b.limit_method='ANGLE';return ob
NEW,OLD,LEAF=[],[],[]   # what the conversion adds, what it removes, the interior doors
LAMPS=[]
top=[(120,154),(290,324),(372,406),(550,584),(680,714),(800,834)];bot=[(200,280),(320,354),(500,534),(676,710),(806,840)]
winT=[(55,70),(225,70),(480,70),(645,50)];winB=[(90,80),(355,70),(535,70),(700,50)];FRONT=(205,248);L,RR,T,B,H1,H2=5,895,5,415,178,230
def runs(gaps,a,b):
    p=a
    for g0,g1 in [*gaps,(b,b)]:
        if g0>p: yield p,g0
        p=g1
def inner(p0,p1,horiz,at,new):
    t=.055;c=[(p0,p1,at)];a,b=(X(p0),X(p1)) if horiz else (Y(p0),Y(p1));k=Y(at) if horiz else X(at);bb=(lambda e,z0,z1:bx(a,b,k-t-e,k+t+e,z0,z1)) if horiz else (lambda e,z0,z1:bx(k-t-e,k+t+e,a,b,z0,z1))
    org=((a+b)/2,k,0) if horiz else (k,(a+b)/2,0);o=[add('iw',[bb(0,0,H)],'wall',.004,origin=org),add('bb',[bb(.014,0,.12)],'trim',.004,origin=org),add('wc',[bb(.002,H,H+.012)],'cap',0,origin=org)]
    if new:NEW.append((org[0],o))
for g in runs(top,L,RR): inner(*g,True,H1,False)
for x in(175,345,430,605,735): inner(T,H1,False,x,x in(175,605))
for g in runs(bot,L,RR): inner(*g,True,H2,True)
for x in(300,480,660,785): inner(H2,B,False,x,True)
def leafdoor(x,y,up,new):
    e=bpy.data.objects.new('leaf',None);e.location=(X(x),Y(y),0);COL.objects.link(e);w=.66
    add('dl',[bx(.01,w,-.02,.02,.01,2.05)],'white',.004,e);add('dp',[bx(.1,w-.09,s*.02,s*.028,z,z1) for s in(-1,1) for z,z1 in((.18,.92),(1.06,1.9))],'white',.01,e);cyl('kn',.024,.05,w-.06,0,.98,'black',parent=e)
    LEAF.append((e,1 if up else -1,x,new));k=[add('dh',[bx(X(x)-.06,X(x)+w+.08,Y(y)-.075,Y(y)+.075,2.07,H)],'wall',.004),add('dt',[bx(X(x)-.07,X(x),Y(y)-.07,Y(y)+.07,0,2.13),bx(X(x)+w+.02,X(x)+w+.09,Y(y)-.07,Y(y)+.07,0,2.13),bx(X(x)-.07,X(x)+w+.09,Y(y)-.07,Y(y)+.07,2.07,2.15)],'trim',.004)]
    if new:NEW.append((X(x),k+[c for c in e.children]))
for i,(a,b) in enumerate(top): leafdoor(a,H1,True,i in(1,4))
for a,b in bot[1:]: leafdoor(a,H2,False,True)
# outer walls: plaster, lap siding board by board, corner boards, windows
SID=[];OUT=[];TRM=[];GL=[];CUR=[]
def lap(a,b,k,s,horiz,z0,z1):
    """Boards with 16 cm exposure, each tilted over the next, with staggered joints."""
    z=z0;row=0
    while z<z1-.01:
        h=min(.165,z1-z);p=a+(0 if row%2 else -1.3)
        while p<b:
            q=min(b,p+3.6);u=max(a,p)
            if q>u+.02:
                e=[(u+.0015,s*.052,z),(u+.0015,s*.066,z),(u+.0015,s*.046,z+h+.012),(u+.0015,s*.036,z+h+.012)];pts=[]
                for w in(u+.0015,q-.0015): pts+=[(w,k+e[0][1],z),(w,k+e[3][1],z+h+.012),(w,k+e[1][1],z),(w,k+e[2][1],z+h+.012)]
                SID.append([(x,y,zz) if horiz else (y,x,zz) for x,y,zz in pts])
            p=q
        z+=.16;row+=1
def shell(a,b,k,s,z0,z1): OUT.append(bx(a,b,k-s*.04,k+s*.036,z0,z1));lap(a,b,k,s,True,z0,z1)
for y,s,ws,door in((T,1,winT,None),(B,-1,winB,FRONT)):
    holes=sorted([(a,a+w,1) for a,w in ws]+([(*door,0)] if door else []));k=Y(y)
    for a,b in runs([(h[0],h[1]) for h in holes],L,RR): shell(X(a),X(b),k,s,-.02,H)
    for a,b,w in holes:
        a,b=X(a),X(b)
        if w:
            z0,z1=.82,2.12;shell(a,b,k,s,-.02,z0);shell(a,b,k,s,z1,H);f=k+s*.03
            GL.append(bx(a,b,k+s*.004,k+s*.008,z0,z1));m=(a+b)/2;zm=(z0+z1)/2;D=lambda x0,x1,q0,q1,d0,d1:TRM.append(bx(x0,x1,k+s*d0,k+s*d1,q0,q1))
            D(a-.1,a,z0-.02,z1+.02,.03,.085);D(b,b+.1,z0-.02,z1+.02,.03,.085);D(a-.13,b+.13,z1,z1+.13,.03,.095);D(a-.14,b+.14,z0-.06,z0,.02,.13)
            for c in(a+.025,b-.025,m):D(c-.025 if c!=m else c-.03,c+.025 if c!=m else c+.03,z0,z1,-.03,.04)
            for c in(z0+.025,z1-.025,zm):D(a,b,c-.025,c+.025,-.03,.036)
            for c in((a+m)/2,(b+m)/2):D(c-.008,c+.008,z0,z1,-.004,.02)
            for c in(z0+(z1-z0)*.25,z0+(z1-z0)*.75):D(a,b,c-.008,c+.008,-.004,.02)
            D(a-.09,a,z0-.09,z1+.09,-.065,-.035);D(b,b+.09,z0-.09,z1+.09,-.065,-.035);D(a-.09,b+.09,z1,z1+.09,-.065,-.035);D(a-.11,b+.11,z0-.09,z0,-.09,-.035)
            CUR+= [(a-.02,a+.3,k-s*.12),(b-.3,b+.02,k-s*.12)]
        else:
            shell(a,b,k,s,2.12,H);D=lambda x0,x1,q0,q1,d0,d1:TRM.append(bx(x0,x1,k+s*d0,k+s*d1,q0,q1));D(a-.11,a,0,2.14,-.05,.085);D(b,b+.11,0,2.14,-.05,.085);D(a-.14,b+.14,2.12,2.27,-.05,.1)
for x,s in((L,-1),(RR,1)):
    k=X(x);a,b=Y(B),Y(T);OUT.append(bx(k-s*.04,k+s*.036,a,b,-.02,H));lap(a,b,k,s,False,-.02,H)
    for y in(a,b):q=1 if y>0 else -1;TRM.append(bx(k+s*-.05,k+s*.088,y-q*.05,y+q*.088,-.04,H))
add('plaster',OUT,'wall',0);add('siding',SID,'siding',.0015,seg=1);add('trim',TRM,'trim',.004);add('panes',GL,'glass',0)
add('toprail',[bx(X(L)-.06,X(RR)+.06,Y(y)-.06,Y(y)+.06,H,H+.012) for y in(T,B)]+[bx(X(x)-.06,X(x)+.06,Y(B),Y(T),H,H+.012) for x in(L,RR)],'cap',0)
for a,b,k in CUR:
    n=40;v=[];f=[]
    for i in range(n+1):
        x=a+(b-a)*i/n;d=.022*math.sin(i*1.35)
        for j,z in enumerate((.12,1.2,2.24)):v.append((x+.006*math.sin(i*3+j),k+d*(1.2-.25*j),z))
    raw('curtain',v,[(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j) for i in range(n) for j in(0,1)],'curtain');cyl('rod',.011,.02,(a+b)/2,k,2.24,'black')
# floor: oak boards, tile in the bathrooms, brick base
FL=[];y=Y(B)
while y<Y(T):
    x=X(L)-R.random()*1.5
    while x<X(RR):
        w=R.uniform(.9,2.1);FL.append(bx(max(X(L),x)+.0008,min(X(RR),x+w)-.0008,y+.0008,min(Y(T),y+.125)-.0008,-.022,0));x+=w
    y+=.125
add('oakfloor',[b for b in FL if b[4][0]>b[0][0]],'oak',.0012,seg=1);add('slab',[bx(X(L)-.04,X(RR)+.04,Y(B)-.04,Y(T)+.04,-.12,-.023)],'concrete',.01)
for a,b,c,d,new in((345,430,5,178,0),(735,895,5,178,0),(785,895,230,415,1)):
    o=add('tiles',[bx(X(a)+.055,X(b)-.055,Y(d)+.055,Y(c)-.055,0,.012)],'tile',0)
    if new:NEW.append((X(a),[o]))
add('base',[bx(X(L)-.03,X(RR)+.03,Y(B)-.03,Y(T)+.03,-.62,-.04)],'brick',.01);add('waterboard',[bx(X(L)-.09,X(RR)+.09,Y(B)-.09,Y(T)+.09,-.12,-.03)],'trim',.006)
# front door and porch
fd=bpy.data.objects.new('frontdoor',None);fd.location=(X(FRONT[0])+.005,Y(B)-.01,0);COL.objects.link(fd);w=.85
add('fd',[bx(0,w,-.025,.025,.01,2.11)],'door',.004,fd);add('fdp',[bx(x,x+.3,-.037,.037,z,z1) for x in(.09,.46) for z,z1 in((.16,.86),(.98,1.62))],'door',.012,fd);add('fdg',[bx(.09,.76,-.03,.03,1.72,1.98)],'glass',0,fd);add('fdh',[bx(w-.1,w-.07,-.08,-.055,.85,1.2)],'black',.006,fd)
px=X(226);py=Y(B)
add('porchfloor',[bx(px-1.5,px+1.5,py-1.75+i*.142,py-1.75+i*.142+.136,-.09,-.05) for i in range(12)],'deck',.004);add('porchbase',[bx(px-1.45,px+1.45,py-1.7,py,-.62,-.09)],'brick',.01);add('steps',[bx(px-.95-.004*i,px+.95+.004*i,py-1.75-.3*(i+1),py-1.7+.003*i,-.7,-.05-.17*(i+1)) for i in range(3)],'concrete',.012)
for x in(px-1.36,px+1.36):add('post',[cb(.15,.15,2.35,x,py-1.6,1.1),cb(.22,.24,.12,x,py-1.6,2.135),cb(.22,.22,.16,x,py-1.6,.0)],'trim',.008)
for x in(px-1.36,px+1.36):add('rail',[cb(.05,1.5,.05,x,py-.85,.86),cb(.05,1.5,.05,x,py-.85,.08)]+[cb(.025,.025,.76,x,py-.2-.13*i,.47) for i in range(11)],'black',.003)
add('sconce',[cb(.12,.1,.3,px-.72,py-.14,1.72)],'black',.006);add('scb',[cb(.075,.075,.2,px-.72,py-.17,1.7)],'bulb',.01);add('mat',[bx(px-.4,px+.4,py-.75,py-.25,-.05,-.03)],'rug',.006)
# roof, on its own parent so it can lift away
roof=bpy.data.objects.new('roof',None);COL.objects.link(roof);ov=.5;hd=Y(T)+ov;pitch=math.atan(.44);ridge=H+.1+hd*math.tan(pitch);ln=hd/math.cos(pitch)
def slab(x0,x1,s,d0,d1,t0,t1,oz=ridge,oy=0):
    """A box on the slope: d runs down from the ridge, t is height above the slope."""
    c,k=math.cos(pitch),math.sin(pitch);return [(x,oy+s*(d*c+t*k),oz-d*k+t*c) for x in(x0,x1) for d in(d0,d1) for t in(t0,t1)]
def cover(x0,x1,length,s,oz=ridge,oy=0,name='sh'):
    S=[];d=length;row=0
    while d>.02:
        x=x0-R.random()*.3
        while x<x1:
            w=R.choice((.16,.22,.28,.33));t=R.choice((.006,.011,.017));c,k=math.cos(pitch),math.sin(pitch);a,b=max(x0,x),min(x1,x+w-.004)
            if b>a+.01:
                hi=max(0,d-.2);S.append([(q,oy+s*(dd*c+tt*k),oz-dd*k+tt*c) for q in(a,b) for dd,lo,up in((hi,.028,.032),(d+R.uniform(-.004,.004),.034,.036+t)) for tt in(lo,up)])
            x+=w
        d-=.145;row+=1
    add(name,S,'shingle',0,roof)
for s in(1,-1):
    add('deckr',[slab(X(L)-ov,X(RR)+ov,s,0,ln,-.03,.028)],'trim',.004,roof);cover(X(L)-ov-.02,X(RR)+ov+.02,ln+.03,s);yy=s*(hd+.02);zz=H+.1
    add('fascia',[bx(X(L)-ov,X(RR)+ov,yy-.02,yy+.02,zz-.16,zz+.04)],'trim',.004,roof);add('gutter',[bx(X(L)-ov,X(RR)+ov,yy+s*.02,yy+s*.14,zz-.07,zz+.03)],'black',.02,roof);add('soffit',[bx(X(L)-ov,X(RR)+ov,s*Y(T),yy,zz-.17,zz-.15)],'trim',0,roof)
add('ridgecap',[ (lambda x:[(q,y*1.,ridge+.05-abs(y)*.40+z) for q in(x,x+.22) for y in(-.13,.13) for z in(0,.012)])(X(L)-ov+i*.2) for i in range(int((X(RR)-X(L)+2*ov)/.2))],'shingle',0,roof)
for x,s in((X(L),-1),(X(RR),1)):
    z0=H-.01;hb=Y(T);G=[];z=z0;gt=ridge-.09
    while z<gt-.05:
        w0=min(hb,(gt-z)/math.tan(pitch));w1=max(.01,(gt-z-.16)/math.tan(pitch));w1=min(hb,w1);G.append([(x+s*o,yy,zz) for o in(.03,.062) for yy,zz in((-w0,z),(-w1,z+.17),(w0,z),(w1,z+.17))]);z+=.16
    me=add('gable',G,'siding',0,roof);add('vent',[bx(x+s*.06,x+s*.1,-.3,.3,ridge-1.1,ridge-.62)]+[bx(x+s*.1,x+s*.115,-.26,.26,ridge-1.06+i*.07,ridge-1.03+i*.07) for i in range(6)],'trim',.004,roof)
    for q in(1,-1):add('rake',[slab(x+s*(ov-.0),x+s*(ov+.04),q,0,ln,-.15,.04)],'trim',.004,roof)
add('ceiling',[bx(X(L)+.03,X(RR)-.03,Y(B)+.03,Y(T)-.03,H-.02,H+.04)],'wall',0,roof)
add('chimney',[cb(.95,.8,2.5,5.2,1.6,ridge-.35)],'brick',.01,roof);add('chtop',[cb(1.12,.97,.12,5.2,1.6,ridge+.93)],'concrete',.015,roof);cyl('flue',.13,.35,5.2,1.6,ridge+.98,'copper',parent=roof)
# porch roof
pz=2.42
def ps(t0,t1,a,b): return [(x,y,z+t) for x in(px-1.75,px+1.75) for y,z in((a,pz+.52*(1-(py-a)/2.05)),(b,pz+.52*(1-(py-b)/2.05))) for t in(t0,t1)]
add('proof',[ps(-.05,.03,py-.03,py-2.05)],'trim',.004);S=[]
for i in range(15):
    x=px-1.77
    while x<px+1.77:
        w=R.choice((.16,.22,.28));t=R.choice((.006,.012));y0=py-2.07+i*.138;S.append([(q,yy,pz+.52*(1-(py-yy)/2.05)+zz) for q in(x,min(px+1.77,x+w-.004)) for yy,l,u in((y0,.034,.038+t),(min(py-.03,y0+.2),.031,.033)) for zz in(l,u)]);x+=w
add('psh',S,'shingle',0)
for q in(-1,1):
    x=px+q*1.62;raw('cheek',[(x,py-.03,pz-.05),(x,py-2.03,pz-.05),(x,py-.03,pz+.5),(x+q*.03,py-.03,pz-.05),(x+q*.03,py-2.03,pz-.05),(x+q*.03,py-.03,pz+.5)],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(0,2,5,3)],'trim',None,False)
add('pbeam',[bx(px-1.7,px+1.7,py-1.68,py-1.5,2.2,2.4),bx(px-1.77,px+1.77,py-2.1,py-2.055,pz-.12,pz+.03)],'trim',.006)
# ------------------------------------------------------------------ furniture
def bed(x,flip,w=.98,l=1.95,new=True,big=False):
    s=1 if flip else -1;y=(Y(B)+.13+l/2) if flip else (Y(T)-.13-l/2);hy=y-s*l/2;o=[]
    o.append(add('frame',[bx(x-w/2-.03,x+w/2+.03,y-l/2-.03,y+l/2+.03,.12,.3)]+[cb(.06,.06,.14,x+a*w*.44,y+b*l*.45,.06) for a in(-1,1) for b in(-1,1)],'walnut',.008));o.append(add('head',[bx(x-w/2-.03,x+w/2+.03,hy-.03,hy+.03,.12,1.02)],'walnut',.012))
    o.append(soft('mattress',w,l,.24,x,y,.4,'linen',2,.35));o.append(soft('duvet',w+.1,l*.66,.17,x,y+s*l*.17,.5,'blanket',4,.8,wr=.05));o.append(soft('fold',w+.09,.3,.1,x,y-s*l*.2,.575,'linen',4,.9,wr=.03))
    for q in((-.24,.24) if big else (0,)):o.append(soft('pillow',.58,.38,.16,x+q*w,y-s*l*.375,.6,'linen',3,1.,wr=.03,rot=R.uniform(-.06,.06)))
    (NEW if new else OLD).append((x,o));return x,hy
def lamp(x,y,z,g):
    o=[cyl('lb',.06,.03,x,y,z,'copper'),cyl('ls',.012,.26,x,y,z+.03,'copper'),cyl('lsh',.13,.18,x,y,z+.26,'curtain',.09)];b=cyl('lbulb',.03,.07,x,y,z+.3,'bulb');o.append(b);LAMPS.append((g,(x,y,z+.36)));return o
def night(x,y,g,new=True):
    o=[add('nt',[cb(.42,.38,.4,x,y,.3)],'walnut',.008),add('ntd',[cb(.36,.4,.15,x,y,.39),cb(.36,.4,.15,x,y,.21)],'walnut',.004)]+lamp(x,y,.5,g);(NEW if new else OLD).append((x,o))
for i,(a,b,flip,two) in enumerate(((5,175,0,1),(175,345,0,1),(430,605,0,1),(605,735,0,0),(300,480,1,1),(480,660,1,1),(660,785,1,0)),1):
    c=X((a+b)/2);ny=Y(B)+.3 if flip else Y(T)-.3
    if two:bed(c-1.02,flip);bed(c+1.02,flip);night(c,ny,i)
    else:bed(c-.25,flip,1.05);night(c+.6,ny,i)
def rug(x0,x1,y0,y1,new):
    o=add('rug',[bx(x0,x1,y0,y1,.001,.016)],'rug',.006);(NEW if new else OLD).append(((x0+x1)/2,[o]))
for a,b,c,d in((40,150,95,150),(205,320,95,150),(460,585,95,150),(625,710,95,150),(330,430,255,325),(510,610,255,325),(680,760,255,325)):rug(X(a),X(b),Y(d),Y(c),True)
def bath(x,y,tub,new=False):
    cx=X(x+12);cy=Y(y+24);o=[soft('bowl',.38,.52,.4,cx,cy+.02,.21,'ceramic',3,.9),add('tank',[cb(.42,.19,.42,cx,Y(y+5),.58)],'ceramic',.03),soft('seat',.4,.5,.05,cx,cy,.43,'ceramic',3,1.),add('van',[cb(.62,.48,.78,X(x+46),Y(y+9),.41)],'cabinet',.006),add('vt',[cb(.66,.52,.04,X(x+46),Y(y+9),.82)],'marble',.006),cyl('sink',.17,.1,X(x+46),Y(y+10),.83,'ceramic',.2),cyl('fa',.014,.2,X(x+46),Y(y+3),.84,'copper'),add('mir',[cb(.6,.02,.8,X(x+46),Y(5)-.06,1.6)],'steel',.004)]
    if tub:o+=[soft('tub',1.34,.68,.56,X(x+30),Y(y+91),.29,'ceramic',3,.6),soft('water',1.1,.46,.1,X(x+30),Y(y+91),.545,'black',3,1.)]
    if new:NEW.append((cx,o))
bath(356,16,True);bath(752,16,True);bath(812,330,False,True)
def kitchen():
    cab=[];top_=[];hd_=[];x0,x1=X(L)+.05,X(L)+.68
    y=Y(395)
    ys=[Y(412)+.03+i*.6 for i in range(5)]
    for i,yy in enumerate(ys):
        cab.append(bx(x0,x1-.02,yy+.004,yy+.596,.1,.86))
        if i!=2:
            for z0,z1 in((.12,.64),(.66,.84)):cab+= [bx(x1-.02,x1,yy+.012,yy+.588,z0,z1)];cab+=[bx(x1,x1+.008,yy+.012,yy+.075,z0,z1),bx(x1,x1+.008,yy+.525,yy+.588,z0,z1),bx(x1,x1+.008,yy+.075,yy+.525,z1-.05,z1),bx(x1,x1+.008,yy+.075,yy+.525,z0,z0+.05)]
            hd_.append(bx(x1+.02,x1+.03,yy+.2,yy+.4,.745,.757));hd_.append(bx(x1+.02,x1+.03,yy+.5,yy+.512,.42,.6))
        if i in(0,1,3,4):cab.append(bx(x0,x0+.34,yy+.004,yy+.596,1.45,2.25));cab+=[bx(x0+.34,x0+.348,yy+.012,yy+.075,1.46,2.24),bx(x0+.34,x0+.348,yy+.525,yy+.588,1.46,2.24),bx(x0+.34,x0+.348,yy+.075,yy+.525,2.18,2.24),bx(x0+.34,x0+.348,yy+.075,yy+.525,1.46,1.52)]
    e=ys[-1]+.6;top_.append(bx(x0,x1+.025,ys[0],ys[2]-.002,.86,.9));top_.append(bx(x0,x1+.025,ys[3]+.002,e,.86,.9))
    yb=Y(B)+.05;xs=[x1+.03+i*.6 for i in range(4)]
    for i,xx in enumerate(xs):cab+=[bx(xx+.004,xx+.596,yb,yb+.6,.1,.86),bx(xx+.012,xx+.588,yb+.6,yb+.62,.12,.84),bx(xx+.012,xx+.075,yb+.62,yb+.628,.12,.84),bx(xx+.525,xx+.588,yb+.62,yb+.628,.12,.84),bx(xx+.075,xx+.525,yb+.62,yb+.628,.79,.84),bx(xx+.075,xx+.525,yb+.62,yb+.628,.12,.17)];hd_.append(bx(xx+.5,xx+.512,yb+.64,yb+.65,.55,.75))
    top_.append(bx(x1+.027,xs[-1]+.6,yb,yb+.645,.86,.9));add('cabs',cab,'cabinet',.002,seg=1);add('ctop',top_,'marble',.005);add('hdl',hd_,'copper',.003)
    add('kick',[bx(x0,x1-.08,ys[0],e,0,.1),bx(x1,xs[-1]+.6,yb,yb+.55,0,.1)],'black',0);r0=ys[2];add('range',[bx(x0,x1+.01,r0+.01,r0+.59,.02,.9)],'steel',.006);add('rtop',[bx(x0,x1,r0+.02,r0+.58,.9,.912)],'black',.003);add('rdoor',[bx(x1+.01,x1+.022,r0+.06,r0+.54,.3,.66)],'black',.006);add('rh',[bx(x1+.05,x1+.07,r0+.06,r0+.54,.72,.74)],'steel',.006)
    for a in(.17,.45):
        for b in(.16,.44):cyl('br',.075,.015,x0+a,r0+b,.912,'black')
    add('hood',[bx(x0,x0+.5,r0,r0+.6,1.55,1.63),bx(x0,x0+.26,r0+.16,r0+.44,1.63,H-.01)],'steel',.006);add('splash',[bx(x0-.0,x0+.008,ys[0],e,.9,1.45)],'marble',0)
    fx=xs[-1]+.66;add('fridge',[bx(fx,fx+.86,yb,yb+.72,.03,1.8)],'steel',.02);add('fridoor',[bx(fx+.01,fx+.427,yb+.72,yb+.76,.62,1.79),bx(fx+.433,fx+.85,yb+.72,yb+.76,.62,1.79),bx(fx+.01,fx+.85,yb+.72,yb+.76,.05,.605)],'steel',.012);add('frih',[bx(fx+.37,fx+.39,yb+.8,yb+.82,.85,1.5),bx(fx+.47,fx+.49,yb+.8,yb+.82,.85,1.5),bx(fx+.12,fx+.74,yb+.8,yb+.82,.5,.52)],'steel',.008)
    sx=(X(90)+X(170))/2;add('sinkk',[bx(sx-.36,sx+.36,yb+.12,yb+.52,.885,.903)],'steel',.01);cyl('tap',.016,.36,sx,yb+.1,.9,'copper');add('spout',[bx(sx-.012,sx+.012,yb+.1,yb+.3,1.24,1.264)],'copper',.01)
    tx,ty=X(156),Y(300);add('table',[bx(tx-.95,tx+.95,ty-.44+i*.176,ty-.44+i*.176+.173,.72,.76) for i in range(5)]+[bx(tx-.85+q*1.62,tx-.77+q*1.62,ty-.36+p*.64,ty-.28+p*.64,0,.72) for q in(0,1) for p in(0,1)],'oak',.005)
    for i in(-1,0,1):
        for s in(-1,1):
            cx,cy=tx+i*.6,ty+s*.62;add('chair',[cb(.4,.4,.035,cx,cy,.45),cb(.4,.03,.2,cx,cy+s*.19,.8)]+[cb(.032,.032,.45+(.45 if b==s else 0),cx+a*.17,cy+b*.17,(.45+(.45 if b==s else 0))/2) for a in(-1,1) for b in(-1,1)],'black',.006)
    for i in(-.45,.45):add('pend',[cb(.006,.006,.7,tx+i,ty,H-.36)],'black',0,roof);cyl('pshade',.17,.16,tx+i,ty,H-.86,'copper',.05,parent=roof);cyl('pbulb',.05,.05,tx+i,ty,H-.87,'bulb',parent=roof);LAMPS.append(('k',(tx+i,ty,H-.95)))
    cyl('bowl2',.1,.08,tx,ty,.76,'ceramic',.17)
kitchen()
# what was there before the conversion
bed(X(98),False,1.55,2.0,False,True);bed(X(638),False,1.55,2.0,False,True)
def before():
    x,y=X(695),Y(389);o=[soft('sofab',2.7,.9,.36,x,y,.28,'grey',3,.5),soft('sofk',2.7,.26,.62,x,y-.34,.56,'grey',3,.7)]+[soft('arm',.24,.9,.5,x+a*1.36,y,.38,'grey',3,.7) for a in(-1,1)]+[soft('cu',.84,.66,.18,x+i*.86,y+.06,.52,'grey',3,.8,wr=.02) for i in(-1,0,1)]+[soft('tp',.42,.16,.4,x+i*1.0,y-.12,.76,'blanket',3,1.,wr=.02) for i in(-1,1)]
    o+=[add('coffee',[cb(1.2,.62,.04,x,Y(327),.4)]+[cb(.05,.05,.38,x+a*.52,Y(327)+b*.24,.19) for a in(-1,1) for b in(-1,1)],'walnut',.006),soft('chairb',.8,.84,.36,X(819),Y(312),.28,'blanket',3,.6),soft('chairk',.22,.84,.6,X(819)+.36,Y(312),.55,'blanket',3,.7)];OLD.append((x,o));rug(x-1.5,x+1.5,Y(355),Y(295),False)
    tx,ty=X(400),Y(322);o=[cyl('ot',.72,.045,tx,ty,.72,'walnut'),cyl('otl',.07,.7,tx,ty,.02,'walnut',.05),cyl('otb',.34,.03,tx,ty,0,'walnut')]
    for i in range(6):
        a=i*math.pi/3;cx,cy=tx+1.02*math.cos(a),ty+1.02*math.sin(a);o+=[cyl('st',.2,.05,cx,cy,.43,'blanket'),cyl('sl',.17,.43,cx,cy,0,'black',.14)]
    OLD.append((tx,o))
before()
def rnd(n,a,b,vec=False):
    q=n('FunctionNodeRandomValue',data_type='FLOAT_VECTOR' if vec else 'FLOAT');i=[k for k in q.inputs if k.type==('VECTOR' if vec else 'VALUE') and k.name in('Min','Max')];i[0].default_value=a;i[1].default_value=b;return [k for k in q.outputs if k.type==('VECTOR' if vec else 'VALUE')][0]
# ------------------------------------------------------------------ the lot
def scatter(name,surf,insts,density,smin,smax,m_seed=1,mask=None,tilt=.25):
    """Instances on a surface with geometry nodes."""
    c=bpy.data.collections.new(name+'_src')
    for o in insts:
        for q in list(o.users_collection):q.objects.unlink(o)
        c.objects.link(o)
    g=bpy.data.node_groups.new(name,'GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');n=N(g);i=n('NodeGroupInput');o=n('NodeGroupOutput')
    d=n('GeometryNodeDistributePointsOnFaces',{'Mesh':i.outputs[0],'Seed':m_seed});d.inputs['Density'].default_value=density
    ci=n('GeometryNodeCollectionInfo',{'Collection':c,'Separate Children':True,'Reset Children':True})
    rv=rnd(n,(-tilt,-tilt,0),(tilt,tilt,6.283),True);rs=rnd(n,smin,smax)
    ip=n('GeometryNodeInstanceOnPoints',{'Points':d.outputs[0],'Instance':ci.outputs[0],'Pick Instance':True,'Rotation':rv,'Scale':rs});g.links.new(ip.outputs[0],o.inputs[0]);ob=surf.modifiers.new('scatter','NODES');ob.node_group=g;return ob
def tuft(k,n,h,spread,m):
    v=[];f=[]
    for _ in range(n):
        a=R.random()*6.283;r=spread*math.sqrt(R.random());x,y=r*math.cos(a),r*math.sin(a);b=R.random()*6.283;l=h*R.uniform(.55,1.15);w=.0035;be=R.uniform(.1,.6)*l;dx,dy=math.cos(b),math.sin(b);j=len(v)
        for t in(0,.4,.75):
            ww=w*(1-t*.6);v+=[(x-dy*ww+dx*be*t*t,y+dx*ww+dy*be*t*t,l*t),(x+dy*ww+dx*be*t*t,y-dx*ww+dy*be*t*t,l*t)]
        v.append((x+dx*be,y+dy*be,l*.94));f+=[(j,j+1,j+3,j+2),(j+2,j+3,j+5,j+4),(j+4,j+5,j+6)]
    return raw(f'{m}{k}',v,f,m)
def leafmesh(k,n,rad,size,m):
    v=[];f=[]
    for _ in range(n):
        d=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.8)))*rad;q=Matrix.Rotation(R.random()*6.28,3,'Z')@Matrix.Rotation(R.uniform(-1,1),3,'X');s=size*R.uniform(.6,1.2);j=len(v)
        for p in((0,0,0),(.32,.35,.05),(.3,.75,.02),(0,1.1,-.06),(-.3,.75,.02),(-.32,.35,.05)):v.append(tuple(d+q@(Vector(p)*s)))
        f.append(tuple(range(j,j+6)))
    return raw(f'{m}l{k}',v,f,m)
def tree(x,y,h,seed):
    r=random.Random(seed);V=[];Fc=[];tips=[]
    def limb(p,d,l,rad,k):
        n=8 if k>3 else 5;pts=[];q=p.copy();dd=d.copy()
        for i in range(5):
            pts.append((q.copy(),rad*(1-.42*i/4)));dd=(dd+Vector((r.gauss(0,.09),r.gauss(0,.09),.05))).normalized();q+=dd*l/4
        base=len(V)
        for c,ra in pts:
            a=dd.orthogonal().normalized();b=dd.cross(a)
            for j in range(n):t=6.283*j/n;V.append(tuple(c+(a*math.cos(t)+b*math.sin(t))*ra))
        for i in range(4):
            for j in range(n):Fc.append((base+i*n+j,base+i*n+(j+1)%n,base+(i+1)*n+(j+1)%n,base+(i+1)*n+j))
        e=pts[-1][0]
        if k<=2:tips.append(e.copy());tips.append(pts[2][0].copy())
        if k:
            for j in range(3 if k>1 else 4):
                t=6.283*(j/3)+r.random();o=dd.orthogonal().normalized();o=Matrix.Rotation(t,3,dd)@o;limb(pts[-1][0] if j else pts[3][0],(dd*r.uniform(.7,1.1)+o*r.uniform(.5,.95)).normalized(),l*r.uniform(.62,.82),rad*.56,k-1)
    limb(Vector((x,y,-.6)),Vector((0,0,1)),h*.34,h*.026,5);raw('trunk',V,Fc,'bark')
    me=bpy.data.meshes.new('tips');me.from_pydata([tuple(t) for t in tips],[],[]);o=bpy.data.objects.new('tips',me);COL.objects.link(o);return o
def onpoints(o,insts,smin,smax,name):
    c=bpy.data.collections.new(name)
    for i in insts:
        for q in list(i.users_collection):q.objects.unlink(i)
        c.objects.link(i)
    g=bpy.data.node_groups.new(name,'GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');n=N(g);i=n('NodeGroupInput');q=n('NodeGroupOutput');ci=n('GeometryNodeCollectionInfo',{'Collection':c,'Separate Children':True,'Reset Children':True});rv=rnd(n,(0,0,0),(6.28,6.28,6.28),True);rs=rnd(n,smin,smax)
    ip=n('GeometryNodeInstanceOnPoints',{'Points':i.outputs[0],'Instance':ci.outputs[0],'Pick Instance':True,'Rotation':rv,'Scale':rs});g.links.new(ip.outputs[0],q.inputs[0]);o.modifiers.new('s','NODES').node_group=g
    return g
PAINT={'sage':'#66736a','cream':'#cfc6b3','clay':'#7a4a3a','fog':'#8d9596','navy':'#2f3b48','white2':'#dcd8ce'}
for k,c in PAINT.items():mat(k,painted(c,.5))
def neighbours():
    """The other houses of the street are the same mesh as ours, board by board, with their own paint, size and side."""
    keep=('plaster','siding','trim','panes','curtain','base','waterboard','proof','psh','cheek','pbeam','post','rail','porchfloor','porchbase','steps','sconce','scb')
    kids=[o for o in sc.objects if o.type=='MESH' and (o.parent is None and o.name.split('.')[0] in keep or o.parent is roof and o.name[:4] not in('pend','psha','pbul') or o.parent is fd)]
    for hx,hy,ro,mx,sx,c in((-27,5,.04,-1,.92,'cream'),(27.5,3.5,-.03,-1,.95,'clay'),(50,4,.03,1,.9,'sage'),(-51,6,-.02,1,1,'navy'),(-27,-40,math.pi+.03,1,.95,'white2'),(-3,-41,math.pi,-1,1,'sage'),(22,-40,math.pi-.03,1,.92,'fog'),(46,-41,math.pi+.02,-1,1,'cream')):
        e=bpy.data.objects.new('nb',None);e.matrix_world=Matrix.Translation((hx,hy,0))@Matrix.Rotation(ro,4,'Z')@Matrix.Diagonal((mx*sx,1,1,1));COL.objects.link(e)
        for o in kids:
            q=o.copy();q.name='nb_'+o.name;q.parent=e;q.matrix_parent_inverse=Matrix.Translation(fd.location) if o.parent is fd else Matrix();COL.objects.link(q)
            if o.data.materials and o.data.materials[0]==MATS['siding']:q.material_slots[0].link='OBJECT';q.material_slots[0].material=MATS[c]
        add('nbin',[bx(X(L)+.3,X(RR)-.3,-1.2,-1.1,0,H)],'wall',0,e)
        for x in(-5.5,0,5.5):
            l=bpy.data.lights.new('nl','POINT');l.energy=26;l.color=(1,.62,.32);l.shadow_soft_size=.15;o=bpy.data.objects.new('nl',l);o.location=(x,-2.6,2.1);o.parent=e;COL.objects.link(o)
def lot(real=True):
    """real: a whole garden and street; otherwise a round plot cut out of the ground."""
    G=-.62;path=[bx(px-.75,px+.75,py-2.7-1.02*(i+1),py-2.7-1.02*i-.02,G-.05,G+.03) for i in range(9 if real else 2)];add('path',path,'concrete',.012)
    beds=[bx(px+1.7,X(RR)-.2,py-1.35,py-.1,G-.02,G+.05),bx(X(L)+.1,px-1.7,py-1.35,py-.1,G-.02,G+.05)];add('mulch',beds,'mulch',.02)
    def ground(rad,holes):
        """Grid of ground quads that skips the house, the porch and the path."""
        v=[];f=[];s=.5;n=int(rad/s)
        for i in range(-n,n):
            for j in range(-n,n):
                a,b=i*s,j*s;cx,cy=a+s/2,b+s/2
                if (cx*cx+cy*cy>rad*rad) or any(q[0]<cx<q[1] and q[2]<cy<q[3] for q in holes):continue
                k=len(v);v+=[(a,b,G),(a+s,b,G),(a+s,b+s,G),(a,b+s,G)];f.append((k,k+1,k+2,k+3))
        return raw('lawn',v,f,'lawn',None,False)
    holes=[(X(L)-.2,X(RR)+.2,Y(B)-1.4,Y(T)+.2),(px-1.6,px+1.6,py-2.9,py),(px-.8,px+.8,-60,py)];hs=holes if not real else holes+[(-60,60,-60,-16)]
    rad=11.6 if not real else 34;l=ground(rad,hs);scatter('grass',l,[tuft(k,70,.1,.09,'grass') for k in range(5)],75 if real else 130,.8,1.35)
    if real:
        add('far',[bx(-140,140,-16,160,G-.3,G-.02),bx(-140,140,-160,-27.8,G-.3,G-.02)],'lawn',0);add('street',[bx(-140,140,-26,-17.6,G-.3,G-.03)],'asphalt',0);add('kerb',[bx(-140,140,-17.6,-17.2,G-.3,G+.1),bx(-140,140,-16.6,-15.2,G-.3,G+.02),bx(-140,140,-26.4,-26,G-.3,G+.1),bx(-140,140,-27.8,-26.4,G-.3,G+.02)],'concrete',.01);tr=[(13.5,-5,9.5,5),(-9,10,11,8),(1.5,12,12,12),(11,11,10.5,21)]
    else:
        tr=[(-9.9,4.2,4.6,3),(9.8,3.6,4.2,5)];n=128;v=[];f=[]
        for i in range(n):
            a=6.2832*i/n
            for rr,z in((rad,G+.0),(rad*1.0+.05*R.random(),G-.12),(rad*.985+.09*R.random(),G-.5),(rad*.97+.1*R.random(),G-.95)):v.append((rr*math.cos(a),rr*math.sin(a),z))
        for i in range(n):
            for j in range(3):f.append((4*i+j,4*((i+1)%n)+j,4*((i+1)%n)+j+1,4*i+j+1))
        f.append(tuple(4*i+3 for i in range(n))[::-1]);f.append(tuple(4*i for i in range(n)));o=raw('plot',v,f,'soil',None,False)
    L_=[leafmesh(k,58,.27,.12,'leaves') for k in range(5)];g=None;BG=[]
    if real:
        proto=[tree(300+40*k,300,11+k,40+k) for k in range(3)];TR=[o for o in bpy.data.objects if o.name.startswith('trunk')][-3:]
        BG=[];q=R
        for i in range(74):
            a=q.uniform(-.2,3.4);r=q.uniform(27,64);x,y=r*math.cos(a),r*math.sin(a)
            if (y<-13 and y>-29) or 3.1<a%6.283<3.8 or (y<13 and abs(x)>16):continue
            BG.append((x,y,q.uniform(.8,1.35),q.random()*6.28,q.randrange(3)))
        for i in range(12,34):BG.append((-80+i*5+q.uniform(-1.6,1.6),-50-q.uniform(0,14),q.uniform(.7,1.2),q.random()*6.28,q.randrange(3)))
    for t in tr:
        o=tree(*t)
        if g is None:g=onpoints(o,L_,.8,1.6,'leafage')
        else:o.modifiers.new('s','NODES').node_group=g
    if real:
        for o in proto:o.modifiers.new('s','NODES').node_group=g
        for x,y,sc_,ro,k in BG:
            for src in(proto[k],TR[k]):
                c=bpy.data.objects.new('bg',src.data);COL.objects.link(c)
                if src is proto[k]:c.modifiers.new('s','NODES').node_group=g
                c.matrix_world=Matrix.Translation((x,y,-.6))@Matrix.Rotation(ro,4,'Z')@Matrix.Scale(sc_,4)@Matrix.Translation((-300-40*k,-300,.6))
        neighbours()
    S_=[leafmesh(k,220,.17,.055,'shrub') for k in range(4)];v=[]
    for a,b in((px+2.1,X(RR)-.5),(X(L)+.5,px-2.1)):
        x=a
        while x<b:v+=[(x+R.uniform(-.1,.1),py-.75+R.uniform(-.15,.1),G+z) for z in(.22,.5)]+[(x+R.uniform(-.2,.2),py-.75,G+.36) for _ in range(3)];x+=R.uniform(.8,1.0)
    me=bpy.data.meshes.new('shr');me.from_pydata(v,[],[]);o=bpy.data.objects.new('shr',me);COL.objects.link(o);onpoints(o,S_,.9,1.35,'shrubs')
# ------------------------------------------------------------------ light
def sun_dir(hour,day=130,lat=33.75):
    """Where the sun is over Atlanta: from latitude, day of the year and solar hour. The front of the house looks south."""
    d=math.radians(-23.44*math.cos(2*math.pi*(day+10)/365));h=math.radians(15*(hour-12));p=math.radians(lat);al=math.asin(math.sin(p)*math.sin(d)+math.cos(p)*math.cos(d)*math.cos(h));e=-math.cos(d)*math.sin(h);nn=(math.sin(d)-math.sin(al)*math.sin(p))/math.cos(p);return Vector((e,nn,math.sin(al))),al
def world():
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();n=N(t);o=n('ShaderNodeOutputWorld');sky=n('ShaderNodeTexSky');b=n('ShaderNodeBackground',{'Color':sky.outputs[0],'Strength':.3});t.links.new(b.outputs[0],o.inputs[0]);return sky,b

def haze(d=.006,box=(60,60,14)):
    """Air you can see light through."""
    def f(n,o):
        p=obj(n);v=n('ShaderNodeVolumeScatter',{'Color':(1,1,1,1),'Density':n('ShaderNodeMath',{0:ramp(n,noise(n,p,.22,3),[(.35,.35),(.7,1.)]),1:d},operation='MULTIPLY').outputs[0] if d>.02 else d,'Anisotropy':.55});n.t.links.new(v.outputs[0],o.inputs['Volume'])
    mat('haze',f);return add('haze',[cb(box[0],box[1],box[2],0,0,box[2]/2-.7)],'haze',0)
def lights(dusk=1.,lamps=1.):
    """Low sun of an October evening in Atlanta, sky for the shadows, lamps in the rooms."""
    out=[]
    def pt(p,e,c=(1,.6,.3),r=.08,g=None):
        l=bpy.data.lights.new('l','POINT');l.energy=e*lamps;l.color=c;l.shadow_soft_size=r;o=bpy.data.objects.new('l',l);o.location=p;COL.objects.link(o);out.append((g,e,l));return o
    for g,p in LAMPS:pt(p,22,g=g)
    for g,(a,b,c,d) in enumerate(((5,5,175,178),(175,5,345,178),(430,5,605,178),(605,5,735,178),(300,230,480,415),(480,230,660,415),(660,230,785,415),(5,230,300,415),(345,5,430,178),(735,5,895,178),(785,230,895,415),(5,178,450,230),(450,178,895,230)),1):pt((X((a+c)/2),Y((b+d)/2),2.25),(45 if g<9 else 24),(1,.66,.4),.22,g)
    pt((px-.72,py-.3,1.7),18,g='porch');MATS['bulb'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=30*lamps;return out
