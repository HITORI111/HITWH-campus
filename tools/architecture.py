"""Small exterior helpers. The cap and collision ring use exactly the
same geometry in both quality profiles. Stroke dimensions are in metres.
"""
from math import sin,cos,atan2,hypot,pi,tau,ceil
from shapely.geometry import Polygon,Point,LineString,box as rect
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import numpy as np
from buildkit import B,names,ground,node,box,beam,tri,quad,solid,sign,cyl
from frontage5 import Skin
import roofs

WHITE,TRIM,STONE,SHADE='eeeae0','f9f5ed','c7c5ba','a6a7a6'
DARK,METAL,IRON,BRONZE='273444','707c86','29313a','514940'
GLASS=['264659','42586a','435a71','40586c','375461','3f5769','425260']
RED,WINE,CLAY='a04d5a','713241','b35d60'
BLUE,PALE='9cc5d4','b8d4e1'

def parts(p):
    return [piece for piece in getattr(p,'geoms',[p])if piece.geom_type=='Polygon' and piece.area>.02]
def shell(o,p,low,high,wall=WHITE,roof=STONE,base=False):
    p=orient(p,1)
    x,y,z=o['pos']
    rings=[p.exterior,*p.interiors]
    start=len(o['verts'])
    caps=[[(u-x,v-z) for u,v in face]for face in roofs.faces(p)]
    for face in caps:tri(*[(u,high,v)for u,v in face[::-1]],roof,12)
    for face in caps:tri(*[(u,low,v)for u,v in face],SHADE,12)
    for r in rings:
        for (a,b),(c,d) in zip(r.coords,list(r.coords)[1:]):
            quad((c-x,low,d-z),(a-x,low,b-z),(a-x,high,b-z),(c-x,high,d-z),wall,17)
    spec=dict(base_y=low,cap_y=high,roof_triangles=caps)
    count=len(o['verts'])-start
    if base:o.update(shell_count=count,**spec)
    else:o.setdefault('upper_tiers',[]).append(dict(start=start,count=count,**spec))
    return o

def body(id,H,levels,source,walls=WHITE,roof=STONE,upper=None):
    p=orient(B[id].simplify(.35),1)
    x,z=B[id].centroid.coords[0]
    rec=node(id,names[id],x,z)
    bottom=min(ground(u,v)for u,v in p.exterior.coords)-rec['pos'][1]-3.68
    low=H if upper is None else upper[0]
    rec.update(levels=levels,roofline=H,source=source,fidelity='photo and map, proportions estimated')
    shell(rec,p,bottom,low,walls,roof,True)
    if upper is not None:
        for piece in parts(upper[1]):shell(rec,piece,low,H,walls,roof)
    return rec

def sides(o):
    corners=list(orient(B[int(o['id'])].simplify(.35),1).exterior.coords)
    return [Skin(o,j,corners)for j in range(len(corners)-1)]

def local(o,x,y,z):return x-o['pos'][0],y,z-o['pos'][2]

def layer(o,family,version=6):
    x,y,z=o['pos']
    rec=node('front%d-'%version+o['id'],o['name']+' · 外装与窗框',x,z,'detail')
    rec.update(pos=list(o['pos']),parent_id=o['id'],family=family,walls=[],fits={},bays=[])
    return rec

def parapet(f,h,shade=WHITE,q=.0,top=.485):
    f.slab(f.c,h+top*.5,f.length+.069,top,.274,shade,q,17)
    f.slab(f.c,h+top+.026,f.length+.135,.098,.392,TRIM,q,12)
    f.slab(f.c,h-.177,f.length+.118,.068,.134,SHADE,q+.102,12)

def panes(f,u,v,y0,y1,n,m=1,q=.143,kind=37,trim=DARK,opening=.072):
    """Continuous exterior glazing divided into actual rectangular lights."""
    if n<=0 or m<=0:return
    f.panel((u+v)*.5,(y0+y1)*.5,v-u,y1-y0,trim,q-.016,12)
    for i in range(n):
        for j in range(m):
            dx,dy=(v-u)/n,(y1-y0)/m
            f.pane(u+(i+.5)*dx,y0+(j+.5)*dy,dx-opening,dy-opening,q,GLASS[(i*4+j*3+f.j)%len(GLASS)],kind)

def sash(f,c,y,width,h,q=.302,n=2,kind=16):
    f.recess(c,y,width,h,q-.154,q,'959596')
    f.slab(c,y-h*.5-.038,width+.109,.094,.264,'bfc0bc',q-.031,12)
    panes(f,c-width*.5,c+width*.5,y-h*.5,y+h*.5,n,1,q-.13,kind)
    f.slab(c,y+h*.25,width,.044,.069,METAL,q-.071,12)
    if n>1:
        for k in range(1,n):f.slab(c+(k/n-.5)*width,y,.055,h,.091,IRON,q-.086,12)

def jamb(o,f,u,y,w,h,d,q,tone):
    f.slab(u,y,w,h,d,tone,q,17)
    solid(*f.pt(u,y,q),w,h,d,f.angle)

def relief(o,f,x,y,w,h,front=.248):
    """Thin frame and differential depth, used where the aperture is visible."""
    for s in (-1,1):f.slab(x+s*(w*.5+.046),y,.091,h+.092,.138,TRIM,front,17)
    for s in (-1,1):f.slab(x,y+s*(h*.5+.045),w+.189,.082,.141,TRIM,front,12)

def stair(o,x,z,width,run,rise,count,angle=0.,tone='bebdb5',ledge=.0,base=.0):
    """Rise in the normal direction of a ruled platform (positive local Z).
    Collision follows an even ascent. Ornament is omitted from the wall soup.
    """
    start=len(o['verts'])
    c,s=cos(angle),sin(angle)
    def pt(u,y,d):return local(o,x+u*c-d*s,base+y,z+u*s+d*c)
    def plane(d,l,h,g):
        a=x-d*s;b=z+d*c
        o.setdefault('walk_surfaces',[]).append(dict(center=[a,b],yaw=angle,
          span=[width+.011,l+.002],y=o['pos'][1]+base+(h+g)*.5,slope=(g-h)/l))
    for k in range(count):
        d=(k+.5)*run/count
        h=(k+1)*rise/count
        box(*pt(0,h*.5-.11,d),width,h+.22,run/count+.005,tone,36,angle)
        box(*pt(0,h-.021,d-run/count*.442),width+.01,.053,.047,'8e918f',36,angle)
        for j in range(-int(width*.5/1.71),int(width*.5/1.71)+1):
            box(*pt(j*1.71,h+.001,d),.008,.004,run/count-.012,'999895',36,angle)
    plane(run*.5,run,.0,rise)
    if ledge:
        box(*pt(0,rise*.5-.1,run+ledge*.5),width,rise+.2,ledge,tone,12,angle)
        plane(run+ledge*.5,ledge,rise,rise)
    o.setdefault('tread_faces',[]).append([start,len(o['verts'])])

def doors(f,u,base,width,height,panels,q):
    panes(f,u-width*.5,u+width*.5,base,base+height,panels,1,q,37)
    for k in range(panels):
        t=u-width*.5+width*(k+.5)/panels
        f.slab(t,base+.18,width/panels-.035,.311,.064,'6a6e6f',q+.071,12)
        f.slab(t,base+height*.746,width/panels-.032,.11,.11,IRON,q+.124,12)
        f.slab(t+(.5-k%2)*width/panels*.727,base+1.181,.047,.731,.128,'bebbb0',q+.154,12)
    for i in range(panels+1):f.slab(u-width*.5+i*width/panels,base+height*.5,.091,height,.155,IRON,q+.092,12)
