"""Atlanta from the air: real elevation (USGS via Terrain Tiles) and real highways (Natural Earth). terrain.py first last step width samples"""
import sys,os,json,time;sys.path.insert(0,'/tmp/bh')
from casa import *
import numpy as np
for o in list(sc.objects):bpy.data.objects.remove(o)
A,Z,ST,WI,SP=[int(x) for x in sys.argv[1:6]];OUT='/tmp/bh/terrain'+('' if WI==1152 else str(WI));os.makedirs(OUT,exist_ok=True)
D=np.load('/tmp/geo/dem.npy');n=1024;U=.1;EX=6/63*U
def blur(a):
    for _ in range(2):a=(a+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/5
    return a
D=blur(D);cx,cy=json.load(open('/tmp/geo/c.json'));h=lambda x,y:(D[min(1023,max(0,int(y))),min(1023,max(0,int(x)))]-240)*EX
yy,xx=np.mgrid[0:n,0:n];V=np.stack([(xx-cx)*U,-(yy-cy)*U,(D-240)*EX],-1).reshape(-1,3).astype(np.float32);I=np.arange(n*n).reshape(n,n);Q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
me=bpy.data.meshes.new('atl');me.vertices.add(n*n);me.vertices.foreach_set('co',V.ravel());me.loops.add(Q.size);me.loops.foreach_set('vertex_index',Q.ravel().astype(np.int32));me.polygons.add(len(Q));me.polygons.foreach_set('loop_start',np.arange(0,Q.size,4,dtype=np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(Q),bool));me.update()
def land(nn,o):
    p=obj(nn);z=nn('ShaderNodeSeparateXYZ',{'Vector':p}).outputs[2];hh=nn('ShaderNodeMapRange',{0:z,1:-.9,2:.9}).outputs[0];g=noise(nn,p,2.6,12,.7);f=noise(nn,p,34,6,.7)
    c=ramp(nn,g,[(.3,'#1f2a16'),(.5,'#3b4524'),(.68,'#6b6038'),(.8,'#8d7a52')]);c=mixc(nn,ramp(nn,f,[(.45,0.),(.7,.5)]),c,'#141b10');c=mixc(nn,ramp(nn,hh,[(.02,1.),(.13,0.)]),c,'#1c2a30')
    return P(nn,color=c,rough=ramp(nn,hh,[(.02,.12),(.13,.85)]),normal=bump(nn,f,.8,.05))
mat('land',land);me.materials.append(MATS['land']);o=bpy.data.objects.new('atl',me);COL.objects.link(o)
mat('road',lambda nn,o:nn('ShaderNodeEmission',{'Color':rgb('#ff9a4a'),'Strength':7.}))
for r in json.load(open('/tmp/geo/lines.json')):
    pts=[];p=r[4]
    for (a,b),(c,d) in zip(p,p[1:]):
        k=max(1,int(math.hypot(c-a,d-b)/3))
        pts+=[(a+(c-a)*i/k,b+(d-b)*i/k) for i in range(k)]
    if len(pts)<2:continue
    main=r[2] in('I',) or 'Freeway' in str(r[0]) or 'Freeway' in str(r[1]);cu=bpy.data.curves.new('r','CURVE');cu.dimensions='3D';s=cu.splines.new('POLY');s.points.add(len(pts)-1)
    for q,(a,b) in zip(s.points,pts):q.co=((a-cx)*U,-(b-cy)*U,h(a,b)+.03,1)
    cu.bevel_depth=.026 if main else .009;cu.bevel_resolution=1;cu.materials.append(MATS['road']);COL.objects.link(bpy.data.objects.new('r',cu))
# the pin: a copper post with a lamp, over downtown
z0=h(cx,cy);cyl('pin',.05,2.2,0,0,z0,'copper',.02);cyl('pinb',.13,.13,0,0,z0+2.2,'bulb');MATS['bulb'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=18
l=bpy.data.lights.new('pl','POINT');l.energy=90;l.color=(1,.6,.3);l.shadow_soft_size=.1;o=bpy.data.objects.new('pl',l);o.location=(0,0,z0+2.27);COL.objects.link(o)
def cloud(nn,o):
    p=obj(nn);g=noise(nn,stretch(nn,p,(.13,.17,.34)),1.,8,.6,.4);z=nn('ShaderNodeSeparateXYZ',{'Vector':p}).outputs[2];e=nn('ShaderNodeMapRange',{0:z,1:9.,2:10.5}).outputs[0];e2=nn('ShaderNodeMapRange',{0:z,1:14.,2:11.5}).outputs[0];r=nn('ShaderNodeVectorMath',{0:p},operation='LENGTH').outputs[1];M=lambda a,b:nn('ShaderNodeMath',{0:a,1:b},operation='MULTIPLY').outputs[0]
    v=nn('ShaderNodeVolumeScatter',{'Color':(1,.97,.94,1),'Density':M(M(M(ramp(nn,g,[(.53,0.),(.68,1.)]),e),e2),1.3),'Anisotropy':.5});nn.t.links.new(v.outputs[0],o.inputs['Volume'])
mat('cloud',cloud);add('cloud',[bx(-46,46,-46,46,9,14)],'cloud',0)
mat('air',lambda nn,o:nn.t.links.new(nn('ShaderNodeVolumeScatter',{'Color':(1,1,1,1),'Density':.006,'Anisotropy':.6}).outputs[0],o.inputs['Volume']) and None);add('air',[bx(-50,50,-50,50,-3,8.9)],'air',0)
sky,bg=world();d,al=sun_dir(16.75,292);sky.sun_elevation=al;sky.sun_rotation=math.atan2(d.x,d.y);sky.sun_disc=False;bg.inputs[1].default_value=.22
s=bpy.data.lights.new('sun','SUN');s.energy=6.5;s.color=(1,.6,.34);s.angle=.0093;o=bpy.data.objects.new('sun',s);d=Vector((d.x,d.y,.2)).normalized();o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();COL.objects.link(o)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));COL.objects.link(cam);sc.camera=cam;cam.data.clip_end=900;cam.data.lens=28
S=sc;S.render.engine='CYCLES';S.cycles.samples=SP;S.cycles.use_denoising=True;S.cycles.adaptive_threshold=.08;S.cycles.volume_bounces=1;S.cycles.max_bounces=3;S.cycles.volume_step_rate=3;S.render.resolution_x=WI;S.render.resolution_y=WI*9//16;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.4;S.render.use_persistent_data=True;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
for i in range(A,Z,ST):
    p=f'{OUT}/{i:03d}.jpg'
    if os.path.exists(p):continue
    t=i/16;e=t*t*(3-2*t)*.6+t*t*.4;a=Vector((-8,-31,21));b=Vector((-1.6,-9,4.2));q=a.lerp(b,e);w=Vector((1,-2,0)).lerp(Vector((0,0,z0+1.6)),min(1,e*1.4));cam.location=q;cam.rotation_euler=(w-q).to_track_quat('-Z','Y').to_euler();t0=time.time();S.render.filepath=p;bpy.ops.render.render(write_still=True);print('terrain',i,round(time.time()-t0,1),flush=True)
