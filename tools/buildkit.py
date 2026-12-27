"""Lightweight indexed campus scene writer. Metres, Y up, Z towards the gate."""
from geo import *
import numpy as np, struct
from scipy.ndimage import gaussian_filter
import shapely
from shapely.geometry.polygon import orient
from shapely.ops import triangulate
from functools import lru_cache
from pathlib import Path

OUT=ROOT/'game/data'
OUT.mkdir(exist_ok=True)
# A smooth surface, with level pads at the plazas and water bodies.
zgrid,xgrid=np.mgrid[-1850:1301:5,-1550:1351:5]
from scipy.ndimage import map_coordinates
dem=gaussian_filter(np.load(ROOT/'sources/dem.npy'),4.2)
height=map_coordinates(dem,[(zgrid+1900)/10,(xgrid+1600)/10],order=1)
def level(x,z,w,d,h,blend):
    dist=np.hypot(np.maximum(0,abs(xgrid-x)-w),np.maximum(0,abs(zgrid-z)-d))
    a=np.clip(dist/blend,0,1)
    a=a*a*(3-2*a)
    height[:]=height*a+h*(1-a)
level(1,90,115,144,9.2,68)
level(0,390,58,18,6,48)
level(159,348,73,60,8,33)
# Walkable terraces vs the previous smoothed DSM dome.
level(-360,-592,35,17,22.5,25)
level(-364,-809,64,41,26,24)
level(-272,-589,35,32,22.5,22)
level(-245,-714,64,62,26.5,52)
level(-261,161,70,98,6.4,40)
level(-277,-473,25,42,15.8,31)
level(-403,-463,16,27,14.8,37)
level(-18,-130,27,32,17,28)
level(-98,-349,14,14,18,50)
level(-36,-425,7,7,28.5,16)
level(-25,-365,11,11,30.3,22)
level(-219,-481,11,11,16.75,21)
level(-362,-481,12,10,15.95,20)
level(-358,-504,8,7,16.1,10)
# Crown the landscaped areas without lifting the water, central walk or courts.
for px,pz,sx,sz,dy in [
    (-94,103,19,14,.76),(-94,198,18,21,.82),(65,215,26,15,.96),
    (87,96,17,9,.7),(-77,224,11,10,.49),(-193,-454,11,12,1.26),
    (-160,-501,13,16,1.37),(-238,-501,8,12,.69),(-331,-461,10,10,.84),
    (-386,-495,9,12,.54)]:
    height += dy*np.exp(-((xgrid-px)/sx)**2-((zgrid-pz)/sz)**2)

level(-307,-354,24,50,14.9,35)
level(-277,-385,15,17,15.14,22)
# Small, level receiving area. DEM alone contains tall building and canopy bias.
level(-181,-357,21,21,18.91,19)
import vista
vista.fit_coast(height)
import relief
fine,refined=relief.refine(height[::2,::2])
def ground(x,z):
    if -800<=x<400 and -1100<=z<500:
        i,j=x+800,z+1100
        col,row=int(i),int(j)
        t,u=i-col,j-row
        if t+u<=1:
            return float((1-t-u)*fine[row,col]+t*fine[row,col+1]+u*fine[row+1,col])
        return float((t+u-1)*fine[row+1,col+1]+(1-t)*fine[row+1,col]+(1-u)*fine[row,col+1])
    i=(x+1550)/10;j=(z+1850)/10
    col,row=int(i),int(j)
    t,u=i-col,j-row
    r=height[2*row:2*row+3:2,2*col:2*col+3:2]
    if t+u<=1:return float((1-t-u)*r[0,0]+t*r[0,1]+u*r[1,0])
    return float((t+u-1)*r[1,1]+(1-t)*r[1,0]+(1-u)*r[0,1])

nodes=[]
current=None
_bake_stream=None
def node(id,name,x,z,kind='building'):
    global current
    if _bake_stream is not None and current is not None:
        write_mesh(_bake_stream,current)
    current=dict(id=str(id),name=name,kind=kind,pos=[x,ground(x,z) if kind!='prototype' else 0,z],verts=[],solids=[],signs=[])
    nodes.append(current)
    return current
def solid(x,y,z,w,h,d,rot=0):
    current['solids'].append([x,y,z,w,h,d,rot])
def sign(text,x,y,z,size,color,yaw=0):
    current['signs'].append([text,x,y,z,size,color,yaw])
@lru_cache(None)
def rgb(s):
    return tuple((j/255.)**2.2 for j in bytes.fromhex(s.lstrip('#')))
def triangle(a,b,c,col,k,ua=(0,0),ub=(0,0),uc=(0,0)):
    u,v,w=b[0]-a[0],b[1]-a[1],b[2]-a[2]
    i,j,l=c[0]-a[0],c[1]-a[1],c[2]-a[2]
    x,y,z=v*l-w*j,w*i-u*l,u*j-v*i
    d=sqrt(x*x+y*y+z*z)
    if d<1e-7:return
    vec=(x/d,y/d,z/d,*rgb(col),k/255)
    current['verts'].extend([(*a,*vec,*ua),(*c,*vec,*uc),(*b,*vec,*ub)])
def tri(a,b,c,color,kind=0):
    triangle(a,b,c,color,kind)
def quad(a,b,c,d,color,kind=0):
    if kind==16:
        # A glazing panel needs an actual [0,1] opening in its local basis.
        # Constant UV made the room shader sample the same far corner on
        # every fragment, turning the glass into opaque charcoal.
        triangle(a,b,c,color,16,(0,0),(1,0),(1,1))
        triangle(a,c,d,color,16,(0,0),(1,1),(0,1))
        return
    tri(a,b,c,color,kind);tri(a,c,d,color,kind)
def box(x,y,z,w,h,d,color,kind=0,rot=0):
    ca,sa=cos(rot),sin(rot)
    corners=[(x+i*ca-j*sa,z+j*ca+i*sa) for i,j in [(-w/2,-d/2),(-w/2,d/2),(w/2,d/2),(w/2,-d/2)]]
    a,b=[[(i,y+u,j) for i,j in corners] for u in (-h/2,h/2)]
    quad(*b,color,kind);quad(*a[::-1],color,kind)
    for i in range(4):quad(a[i-1],a[i],b[i],b[i-1],color,kind)
def frame(a,b,r,r2,color,n,kind,rz=None):
    dx,dy,dz=(b[i]-a[i] for i in range(3))
    length=hypot(dx,dy,dz)
    if length<.0001:return
    dx,dy,dz=dx/length,dy/length,dz/length
    m=hypot(dx,dz)
    u=(dz/m,0,-dx/m) if m>.0001 else (1,0,0)
    v=(dy*u[2],dz*u[0]-dx*u[2],-dy*u[0])
    def ring(origin,radius):
        return [tuple(origin[k]+radius*(u[k]*cos(t)+v[k]*sin(t)*(rz/r if rz is not None and r else 1)) for k in range(3)) for t in (2*pi*i/n for i in range(n))]
    p,q=ring(a,r),ring(b,r2)
    for i in range(n):
        quad(p[i-1],p[i],q[i],q[i-1],color,kind)
        tri(a,p[i],p[i-1],color,kind);tri(b,q[i-1],q[i],color,kind)
def cyl(x,y,z,r,h,color,n=16,r2=None,kind=0,rz=None):
    frame((x,y-h/2,z),(x,y+h/2,z),r,r if r2 is None else r2,color,n,kind,rz)
def beam(a,b,r,color,n=8):
    frame(a,b,r,r,color,n,0)
def serialize(stream,o,array):
    # Vertices stored as SoA to avoid per-vertex GDScript overhead.
    o['offset']=stream.tell()
    o['count']=len(array)
    for part in (array[:,0:3],array[:,3:6],array[:,6:10],array[:,10:12]):
        stream.write(np.ascontiguousarray(part,dtype='<f4').tobytes())
def write_mesh(stream,rec):
    verts=rec.pop('verts')
    points=np.asarray(verts,dtype='<f4').reshape(-1,12)
    assert len(points)>0 and np.isfinite(points).all(),rec['id']
    serialize(stream,rec,points)

def stream_bake():
    """Enable only for end-to-end bakes. The next node seals this one's
    vertices. Non-bake callers (e.g. mesh audits) retain mutable lists.
    """
    global _bake_stream
    import atexit,tempfile
    assert _bake_stream is None and not nodes
    temp=tempfile.NamedTemporaryFile(mode='wb',prefix='geometry-',suffix='.tmp',dir=OUT,delete=False)
    _bake_stream=temp
    def discard():
        if not temp.closed:temp.close()
        Path(temp.name).unlink(missing_ok=True)
    atexit.register(discard)

def save(data):
    global _bake_stream
    assert len({q['id'] for q in nodes})==len(nodes)
    if _bake_stream is None:
        with (OUT/'geometry.bin').open('wb') as stream:
            for o in nodes:write_mesh(stream,o)
    else:
        write_mesh(_bake_stream,current)
        # The last node and every independently movable host must be
        # present before this becomes the source geometry for the engine.
        assert all('offset' in o and 'verts' not in o for o in nodes)
        assert _bake_stream.tell()==sum(o['count'] for o in nodes)*48
        _bake_stream.close()
        src=Path(_bake_stream.name)
        src.chmod(0o644)
        src.replace(OUT/'geometry.bin')
        _bake_stream=None
    data['nodes']=nodes
    def compact(v):
        if isinstance(v,dict):return {k:compact(val) for k,val in v.items()}
        if isinstance(v,(tuple,list)):return [compact(t) for t in v]
        if isinstance(v,(float,np.floating)):return round(float(v),4)
        if isinstance(v,np.integer):return int(v)
        return v
    (OUT/'world.json').write_text(json.dumps(compact(data),ensure_ascii=False,separators=(',',':')))
    print('nodes',len(nodes),'triangles',sum(o['count']//3 for o in nodes))
