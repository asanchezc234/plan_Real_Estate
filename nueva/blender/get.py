import math,urllib.request,io,json
from PIL import Image
import numpy as np
z=11;lat,lon=33.76,-84.40;n=2**z
fx=(lon+180)/360*n;fy=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
W=4;x0,y0=int(round(fx-W/2)),int(round(fy-W/2));m=np.zeros((W*256,W*256),np.float32)
for i in range(W):
  for j in range(W):
    b=urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x0+i}/{y0+j}.png").read();a=np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.float32);m[j*256:j*256+256,i*256:i*256+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
np.save('dem.npy',m);print(m.min(),m.max(),m.shape)
def px(lo,la):return ((lo+180)/360*n-x0)*256,((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n-y0)*256
out=[]
import shapefile
for f in shapefile.Reader('rd/ne_10m_roads_north_america').iterShapeRecords():
  r=f.record.as_dict();pt=f.shape.points;ps=list(f.shape.parts)+[len(pt)]
  for u,v in zip(ps,ps[1:]):
    p=[px(*c[:2]) for c in pt[u:v]]
    if any(-20<a<1044 and -20<b<1044 for a,b in p):out.append((r.get('class'),r.get('type'),r.get('prefix'),r.get('number'),p))
json.dump(out,open('lines.json','w'));print(len(out),[(o[:4],len(o[4])) for o in out][:30])
json.dump(px(-84.388,33.749),open('c.json','w'))
v=((m-m.min())/(m.max()-m.min())*255).astype('uint8');from PIL import ImageDraw
im=Image.fromarray(v).convert('RGB');d=ImageDraw.Draw(im)
for o in out:d.line([tuple(q) for q in o[4]],fill=(255,120,40),width=3)
im.save('see.png')
