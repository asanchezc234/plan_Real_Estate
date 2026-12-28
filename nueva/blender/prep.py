import pyarrow.parquet as pq,shapely,json,math,numpy as np
D=np.load("dem.npy").astype(float);C=json.load(open('c.json'));LO,LA=-84.388,33.762;kx=111320*math.cos(math.radians(LA))/10;ky=110574*1.0026/10
z=11;n=2**z;x0=int(round((-84.40+180)/360*n-2));y0=int(round((1-math.asinh(math.tan(math.radians(33.76)))/math.pi)/2*n-2))
def dem(lo,la):
    x=((lo+180)/360*n-x0)*256;y=((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n-y0)*256;i,j=int(x),int(y);a,b=x-i,y-j;return (D[j,i]*(1-a)*(1-b)+D[j,i+1]*a*(1-b)+D[j+1,i]*(1-a)*b+D[j+1,i+1]*a*b-290)/10*1.0
loc=lambda c:[round((c[0]-LO)*kx,3),round((c[1]-LA)*ky,3)]
parts=pq.read_table('part.parquet').to_pylist();has={r['building_id'] for r in parts if r['height']};out=[]
def polys(g):
    g=shapely.from_wkb(g);return [g] if g.geom_type=='Polygon' else list(getattr(g,'geoms',[]))
for r,isp in [(r,0) for r in pq.read_table('bld.parquet').to_pylist()]+[(r,1) for r in parts]:
    h=r['height'] or (r['num_floors'] or 0)*3.6
    if not h:
        if isp:continue
        h=6
    for p in polys(r['geometry']):
        if p.geom_type!='Polygon':continue
        if p.area*1.02e10<60:continue
        q=p.simplify(6e-6);c=q.centroid;out.append([[loc(c_) for c_ in q.exterior.coords[:-1]],h/10,(r.get('min_height') or 0)/10,dem(c.x,c.y),(r.get('names') or {}).get('primary') if not isp else 'part',r['roof_shape'],(r['roof_height'] or 0)/10])
R=[]
for r in pq.read_table('road.parquet').to_pylist():
    if r['class'] in('motorway','trunk','primary','secondary','tertiary','residential','unclassified'):
        g=shapely.from_wkb(r['geometry']).simplify(8e-6);R.append([r['class'],[[*loc(c),round(dem(*c[:2]),3)] for c in g.coords]])
G=[]
for r in pq.read_table('land.parquet').to_pylist():
    if r['class'] in('park','grass','meadow','recreation_ground','garden','fairway','pitch'):
        for p in polys(r['geometry']):
            if p.geom_type=='Polygon' and p.area*1.02e10>1500:G.append([r['class'],[loc(c) for c in p.exterior.coords]])
s=np.linspace(-1,1,261);gr=[[round(dem(LO+a*.043,LA+b*.05),3) for a in s] for b in s]
json.dump(dict(b=out,r=R,g=G,t=gr,ex=[.043*kx,.05*ky]),open('city.json','w'));print(len(out),len(R),len(G),len(parts),[o[4] for o in sorted(out,key=lambda o:-o[1])[:12]])
