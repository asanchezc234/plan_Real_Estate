"""Renders the camera moves. film.py house|pad|orbit first last step width samples"""
import sys,os,time,json;sys.path.insert(0,'/tmp/bh')
from casa import *
from bpy_extras.object_utils import world_to_camera_view as wcv
JOB,A,Z,ST,WI,SP=sys.argv[1],*[int(x) for x in sys.argv[2:7]]
OUT=f'/tmp/bh/{JOB}{"" if WI==1152 else WI}';os.makedirs(OUT,exist_ok=True)
clamp=lambda t:max(0,min(1,t));ease=lambda t:(lambda t:t*t*t*(t*(t*6-15)+10))(clamp(t));win=lambda u,a,b:ease((u-a)/(b-a));mix=lambda a,b,t:a+(b-a)*t
spring=lambda t:0 if t<=0 else 1-math.exp(-5*t)*math.cos(9*t)
house=JOB in('house','drop','door','port');lot(house)
def img(name,path,emit=False):
    def f(n,o):
        t=n('ShaderNodeTexImage',{'Vector':n('ShaderNodeTexCoord').outputs['UV']});t.image=bpy.data.images.load(path)
        if not emit:return P(n,color=t.outputs[0],rough=.35)
        return n('ShaderNodeMixShader',{0:t.outputs[0],1:n('ShaderNodeBsdfTransparent').outputs[0],2:n('ShaderNodeEmission',{'Color':rgb('#ffb27f'),'Strength':1.6},name='lines').outputs[0]})
    return mat(name,f)
def quad(name,pts,m):
    o=raw(name,pts,[(0,1,2,3)],m,None,False);u=o.data.uv_layers.new()
    for l,c in zip(u.data,((0,0),(1,0),(1,1),(0,1))):l.uv=c
    return o
for o in list(sc.objects):
    if o.name.startswith('haze'):bpy.data.objects.remove(o)
sun=bpy.data.lights.new('sun','SUN');sun.angle=.0093;so=bpy.data.objects.new('sun',sun);COL.objects.link(so);bulb=MATS['bulb'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));COL.objects.link(cam);sc.camera=cam;cam.data.clip_end=400
def look(p,q):cam.location=p;cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def bez(p,c,q,t):return Vector(p)*(1-t)**2+Vector(c)*2*t*(1-t)+Vector(q)*t*t
L_=lights(1,1);tags=json.load(open(OUT+'/tags.json')) if os.path.exists(OUT+'/tags.json') else {}
centre=[((5+175)/2,91),((175+345)/2,91),((430+605)/2,91),((605+735)/2,91),(390,322),(570,322),(722,322)];marks=[Vector((X(a),Y(b),H*.62)) for a,b in centre]
if house:
    sky,bg=world();haze(.005);img('sign','/tmp/bh/sign.png')
    e=bpy.data.objects.new('sign',None);COL.objects.link(e);e.location=(-6.3,-9.2,-.62);e.rotation_euler.z=-.62;add('sp',[cb(.09,.09,1.75,0,0,.87),cb(1.15,.07,.07,.53,0,1.62)],'trim',.006,e);b=quad('sb',[(.1,-.02,.72),(1.0,-.02,.72),(1.0,-.02,1.42),(.1,-.02,1.42)],'sign');b.parent=e;add('sbk',[bx(.1,1.0,-.019,.012,.72,1.42)],'trim',.003,e);add('sh',[cb(.012,.012,.2,x,0,1.5) for x in(.22,.88)],'black',0,e)
    K=[((-13.0,-14.4,1.15),(-1.9,-2.2,1.35),30),((8.6,-15.2,1.2),(-1.2,-2,1.45),30),((1.3,-14.2,16.4),(.1,-.5,0),34),((-3.75,-.95,1.6),(-8.3,-3.2,1.05),19)];C=[((-3,-19,1.4),(-1.4,-2,1.4)),((9,-19,11),(0,-1.5,.8)),((-2.6,-1.5,7.5),(-4.6,-2,0))]
    HR=[16.75,17.0,16.95,16.95];SK=[.34,.36,.5,.34];SU=[6,4,5,3]
    for x,os_ in OLD:
        for o in os_:o.hide_render=True;o.hide_viewport=True
    PORCH=[Vector((px-.72,py-.17,1.7)),Vector((-5.75,-9.5,.9)),Vector((X(24),Y(300),1.0))]
    def frame(i):
        v=0 if JOB in('drop','door') else i if JOB=='port' else i/24 if i<72 else 3.;k=min(2,int(v));f=ease(v-k);q=k+f;p=bez(K[k][0],C[k][0],K[k+1][0],f);t=bez(K[k][1],C[k][1],K[k+1][1],f);look(p,t);cam.data.lens=mix(K[k][2],K[k+1][2],f)
        if JOB=='drop':e=ease(i/16)*.5+i/32;look(bez((-34,-46,40),(-27,-31,5),K[0][0],e),bez((4,-4,0),(0,-3,0),K[0][1],e));cam.data.lens=mix(26,30,e)
        if JOB=='door':e=ease(i/16);look((px+.55-.5*e,mix(-13.2,-7.4,e),mix(1.35,1.6,e)),(px+.02,-4.2,mix(1.15,1.2,e)));cam.data.lens=mix(32,28,e)
        if JOB=='port':cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24;PV=[((-8.6,-14.6,1.5),(-3.4,-2.2,1.5),27),((4.6,-13.2,1.3),(-2.6,-2.6,1.5),26),((3.4,-7.5,21.5),(-.1,.4,0),20),((-4.1,-1.0,1.6),(-8.2,-2.95,1.15),17)][i];look(PV[0],PV[1]);cam.data.lens=PV[2]
        g=lambda a:mix(a[k],a[k+1],f);d,al=sun_dir(g(HR),292);so.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sky.sun_elevation=al;sky.sun_rotation=math.atan2(d.x,d.y);sky.sun_disc=False;bg.inputs[1].default_value=g(SK);sun.energy=g(SU);w=clamp((al-.03)/.16);sun.color=(1,mix(.42,.6,w),mix(.16,.32,w))
        up=win(q,1.08,1.72)-win(q,2.8,2.97);roof.location=(0,up*2.5,up*15);roof.rotation_euler=(up*.35,up*.12,0)
        for o in roof.children:o.hide_render=up>.985
        fd.rotation_euler.z=-1.2*win(q,.25,.95)*(1-win(q,1.0,1.4))
        if JOB=='door':fd.rotation_euler.z=1.75*win(i/16,.3,1)
        for j,(e,s,x,n) in enumerate(LEAF):e.rotation_euler.z=s*1.45*win(q,1.45+j*.02,1.8+j*.02)
        for gg,en,l in L_:
            r=clamp((q-.25)*1.6)
            if gg in range(1,8):r*=mix(1,.12+1.25*win(q,1.62+gg*.035,1.72+gg*.035),win(q,1.3,1.6))
            if gg in('k',8):r*=1+.5*win(q,2.3,3)
            l.energy=en*(.25+.75*r)
        bulb.default_value=8+24*clamp(q*1.4);return {'v':q,'rooms':marks,'pts':PORCH}
else:
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=rgb('#1a2126');w.node_tree.nodes['Background'].inputs[1].default_value=.35
    haze(.013,(26,26,9));roof_=[bpy.data.objects.remove(o) for o in list(roof.children)]
    def area(p,q,e,c,s):
        l=bpy.data.lights.new('a','AREA');l.energy=e;l.color=c;l.size=s;o=bpy.data.objects.new('a',l);o.location=p;o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler();COL.objects.link(o);return l
    area((9,13,9),(0,0,0),1500,(.55,.72,1),5);area((-2,-14,10),(0,0,0),500,(1,.8,.62),7);sun.color=(1,.6,.32)
    fl=mat('studio',lambda n,o:P(n,color='#15181a',rough=ramp(n,noise(n,obj(n),.8,6),[(.3,.22),(.7,.42)])));add('sf',[bx(-70,70,-70,70,-1.6,-1.571)],'studio',0)
    img('lines','/tmp/bh/plan.png',True);dr=quad('draw',[(-9,-4.2,.05),(9,-4.2,.05),(9,4.2,.05),(-9,4.2,.05)],'lines')
    em=MATS['lines'].node_tree.nodes['lines'].inputs['Strength']
    fixed=set();newset={};oldset={}
    for x,os_ in NEW:
        for o in os_:newset[o.name]=x
    for x,os_ in OLD:
        for o in os_:oldset[o.name]=x
    LOT=('lawn','grass','path','mulch','trunk','tips','plot','shr','sf','haze','base','slab','oakfloor','draw','porchbase','steps','leaves','shrub')
    grow=[(o,o.scale.z,o.location.z) for o in sc.objects if o.type in('MESH','EMPTY') and o.parent is None and not o.name.startswith(LOT) and o is not roof]
    order=[]
    for o,s,z in grow:
        c=o.matrix_world@(sum((Vector(b) for b in o.bound_box),Vector())/8) if o.type=='MESH' else o.location;order.append(math.hypot(c.x-px,c.y-py))
    for o in sc.objects:
        if o.name.startswith(('grass','leaves','shrub')):pass
    def frame(i):
        raise_=JOB=='raise';u=i/36 if raise_ else 1;c=0 if raise_ else (i/30 if JOB=='pad' else 1);az=math.radians(-24+(i*5 if JOB=='orbit' else 0))
        G=clamp((u-.22)/.78)*2.6;N_=c*1.45
        for (o,s,z),d in zip(grow,order):
            big=o.name.startswith(('plaster','siding','trim','panes','toprail','waterboard'));k=spring(G-(.05 if big else .15+d*.075)) if raise_ else 1
            if o.name in newset:k*=spring((N_-(newset[o.name]+9)/18)*3.0)
            if o.name in oldset:k*=max(0,1-spring((N_-(oldset[o.name]+9)/18)*3.0))
            o.hide_render=k<.02;o.scale.z=max(.001,s*k)
            if z>0:o.location.z=z*k
        for e,s,x,n in LEAF:e.rotation_euler.z=s*1.45*(win(c,.45+x/2400,.75+x/2400) if n or JOB!='orbit' else 1) if c else 0
        for o in sc.objects:
            if o.parent and o.parent.name.startswith(('leaf','frontdoor')):o.hide_render=o.parent.hide_render
        fd.rotation_euler.z=-1.1
        t=win(u,.12,1);el=math.radians(mix(89.5,43 if JOB!='orbit' else 43,t));fov=mix(5,30,t**1.6);F=mix(13.4,14.8,t);dist=F/(2*math.tan(math.radians(fov)/2));a=az*t;cam.data.sensor_fit='VERTICAL';cam.data.angle=math.radians(fov);cam.data.clip_end=dist*4+50
        look((math.sin(a)*math.cos(el)*dist,-math.cos(a)*math.cos(el)*dist,math.sin(el)*dist),(0,-.1*t,0));cam.data.clip_start=.1
        h=mix(15.4,17.0,c) if JOB!='orbit' else 17.0-3.4*(.5-.5*math.cos(math.radians(i*5)));d,al=sun_dir(h,292);so.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sun.energy=5*t
        em.default_value=1.8*(1-win(u,.3,.75));dr.hide_render=u>.75
        for gg,en,l in L_:
            r=t*(.35 if c==0 else 1)
            if gg in range(1,8):r=t*mix(.25,1.2,spring((N_-(X(centre[gg-1][0])+9)/18-.1)*2.4) if JOB=='pad' else 1) if not raise_ else t*.25
            if gg in range(1,8) and any(True for _ in[0]) and raise_:r=t*.25
            l.energy=en*r*1.1
        bulb.default_value=26*t;return {'c':c,'rooms':marks}
S=sc;S.render.engine='CYCLES';S.cycles.samples=SP;S.cycles.use_denoising=True;S.cycles.adaptive_threshold=.08;S.cycles.volume_bounces=0;S.cycles.max_bounces=4;S.cycles.transparent_max_bounces=8;S.render.resolution_x=WI;S.render.resolution_y=(WI*9//16 if WI!=780 else 1100);S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.use_persistent_data=True;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
S.view_settings.exposure=.25 if house else .35
for i in range(A,Z,ST):
    p=f'{OUT}/{i:03d}.jpg'
    m=frame(i);bpy.context.view_layer.update()
    tags[str(i)]={k:([[round(c,4) for c in wcv(S,cam,q)][:2] for q in v] if isinstance(v,list) else v) for k,v in m.items()}
    json.dump(tags,open(OUT+'/tags.json','w'))
    if os.path.exists(p):continue
    t=time.time();S.render.filepath=p;bpy.ops.render.render(write_still=True);print(JOB,i,round(time.time()-t,1),flush=True)
