"""Court group dimensions and a single fence graph (X,Z metres).
Reference 39456868193 00:12: adjacent tennis centre pitch / playing length
is ~1.54. Three courts per row, three banks east and one older bank west.
Gates and their swing are evidence-limited gameplay estimates.
"""
from math import pi,atan2,ceil,cos,sin,hypot
import numpy as np
from shapely.geometry import LineString,box as rect
from geo import Polygon,pts
EAST=(-177.96,-132.86)
WEST=(-427.55,-345.73)
BOUND=(91.95,139.03,175.71,212.39,249.07)
WEST_ENDS=(228.34,260.32)
E_COURTS=[(x,(a+b)/2) for a,b in zip(BOUND[1:],BOUND[2:]) for x in (-171.38,-155.41,-139.44)]
W_COURTS=[(-419.49+k*16.41,244.33) for k in range(5)]
IRON='195445'
WIRE='1c4d44'
CAP='396f64'
def height(h,x,z):
    # The two-metre crossfall of the v0.5 east bank was from the broad
    # lake-to-stadium DEM blend. Lock the playing pads, not the whole block.
    X,Z=np.broadcast_arrays(x,z)
    for a,b,c,d,datum,slope,m in [(-178.6,65.,-132.2,263.5,7.653,.004,17.5),
                                    (-428.5,162.8,-344.65,261.9,5.943,.002,10.6)]:
        mask=(X>a-m)&(X<c+m)&(Z>b-m)&(Z<d+m)
        u,v=X[mask],Z[mask]
        dist=np.hypot(np.maximum(0,np.maximum(a-u,u-c)),np.maximum(0,np.maximum(b-v,v-d)))
        w=np.clip(dist/m,0.,1.)
        h[mask]+=(datum+(u-(a+c)/2)*slope-h[mask])*(1.-w*w*(3.-2.*w))
    return h

def graph(side):
    # Lines are SPLIT at all T junctions. A gate is a separate registered
    # span with high screen, hinges and physically clear opening below.
    spans=[]
    def edge(a,b,door=False):
        assert a!=b
        spans.append([list(a),list(b),door])
    if side=='east':
        l,r=EAST
        for z in BOUND:edge((l,z),(r,z))
        for j,(s,t) in enumerate(zip(BOUND,BOUND[1:])):
            edge((l,s),(l,t))
            c=s+(20.6 if not j else 7.36)
            edge((r,s),(r,c-1.22))
            edge((r,c-1.22),(r,c+1.22),True)
            edge((r,c+1.22),(r,t))
    else:
        l,r=WEST
        a,b=WEST_ENDS
        edge((l,a),(l,b));edge((r,a),(r,b))
        for z in WEST_ENDS:
            c=-394.9 if z==a else -378.45
            edge((l,z),(c-1.22,z))
            edge((c-1.22,z),(c+1.22,z),True)
            edge((c+1.22,z),(r,z))
    return spans

def paint_grounds(paint):
    for i in [110496040,174330122,174330124,142940646,174330123]:
        p=Polygon(pts(i))
        paint(p.buffer(.12),7)
    # The old OSM parcels are split on former uses. Match the visible
    # uninterrupted green runoffs instead of leaving seams of turf/grass.
    l,r=EAST
    paint(rect(l-.35,64.91,r+.35,BOUND[0]),3)
    paint(rect(l-.35,BOUND[0],r+.35,BOUND[-1]+.55),7)
    paint(rect(l-.48,BOUND[-1]+.5,r+.46,264.15),17)
    paint(rect(l-.35,BOUND[-1]-.23,r+.35,BOUND[-1]+.35),9)
    paint(rect(WEST[0]-.463,WEST_ENDS[0]-.44,WEST[1]+.37,WEST_ENDS[1]+.33),7)
    for a,b,door in graph('east'):
        if door:paint(rect(a[0]-.04,a[1]-.077,-126.89,b[1]+.077),17)
    for a,b,door in graph('west'):
        if door:
            lo,hi=(224.4,a[1]-.01) if a[1]<240 else (a[1],262.2)
            paint(rect(a[0]-.03,lo,b[0]+.03,hi),17)

def frame(side):
    from buildkit import node,ground,box,beam,cyl,solid,triangle
    x0,z0=(-155.4,176.) if side=='east' else (-386.,244.)
    geom=node('fence-'+side,'湖西路球场围网' if side=='east' else '西网球场围网',x0,z0,'landmark')
    y0=geom['pos'][1]
    material=[]
    posts={}
    def p(t,h):
        return (t[0]-x0,ground(*t)-y0+h,t[1]-z0)
    def joint(q,width=.077):
        k=tuple(round(v,5) for v in q)
        posts[k]=max(posts.get(k,0.),width)
    def panel(a,b,lo,hi):
        w=hypot(a[0]-b[0],a[1]-b[1])
        material.append((p(a,lo),p(b,lo),p(b,hi),p(a,hi),w,hi-lo))
    def stile(a,b,low,top,block=True):
        angle=atan2(b[1]-a[1],b[0]-a[0])
        w=hypot(b[0]-a[0],b[1]-a[1])
        beam(p(a,top),p(b,top),.044,IRON,6)
        beam(p(a,low),p(b,low),.038,IRON,6)
        panel(a,b,low,top)
        if block:
            pos=tuple((u+v)/2 for u,v in zip(p(a,low),p(b,top)))
            solid(*pos,w+.023,top-low+.088,.095,angle)
    def leaf(base,tangent,sign0):
        # Folded inward, with an upright, crossbar and two barrel hinges.
        out=(base[0]+tangent[0]*1.156,base[1]+tangent[1]*1.156)
        stile(base,out,.061,2.36)
        beam(p(out,.059),p(out,2.356),.047,IRON,6)
        beam(p(base,1.16),p(out,1.16),.029,CAP,5)
        for y in (.38,2.08):cyl(*p(base,y),.104,.187,CAP,9)
        box(*p(out,1.11),.097,.224,.097,'759792')
    structure=graph(side)
    runs=[]
    for a,b,door in structure:
        d=hypot(a[0]-b[0],a[1]-b[1])
        count=1 if door else ceil(d/3.47)
        line=[a]+[[a[0]+(b[0]-a[0])*i/count,a[1]+(b[1]-a[1])*i/count] for i in range(1,count)]+[b]
        for v in line:joint(v,.123 if door else .09)
        runs.append([[*p(v,3.57)] for v in line])
        for u,v in zip(line,line[1:]):
            if door:
                stile(u,v,2.49,3.57)
                vec=(-1.,0) if side=='east' else (0.,1. if u[1]<240 else -1.)
                leaf(u,vec,1);leaf(v,vec,-1)
            else:
                stile(u,v,.084,3.57)
                beam(p(u,1.84),p(v,1.84),.023,CAP,5)
    for a,width in posts.items():
        box(*p(a,1.756),width,3.72,width,IRON)
        box(*p(a,3.62),width+.05,.092,width+.05,CAP)
        box(*p(a,.046),width+.164,.102,width+.164,'a6aba2')
        box(*p(a,.18),width+.064,.22,width+.064,CAP)
    geom.update(runs=runs,spans=structure,post_count=len(posts),panels=len(material),
                gate_width=2.44,gate_clear=2.49,source='39456868193 t=12; aerial 03; OSM extents')
    net=node('mesh-'+side,'包塑金属网',x0,z0,'landmark')
    net.update(category='woven',parent=geom['id'])
    for a,b,c,d,width,h in material:
        triangle(a,b,c,WIRE,18,(0,0),(width,0),(width,h))
        triangle(a,c,d,WIRE,18,(0,0),(width,h),(0,h))

def white_lines(side,centres):
    from buildkit import node,ground,quad
    x0,z0=centres[0]
    y0=ground(x0,z0)
    obj=node('tennis-'+side,'网球场 · 边线与发球区',x0,z0,'landmark')
    obj.update(centres=list(centres),court_size=[10.96,23.78])
    def stripe(x0w,z0w,x1w,z1w):
        def w(a,b):return (a-x0,ground(a,b)-y0+.016,b-z0)
        quad(w(x0w,z0w),w(x0w,z1w),w(x1w,z1w),w(x1w,z0w),'f7f3e6')
    for x,z in centres:
        for s in (-1,1):
            for dx in (4.11,5.48):
                a=x+dx*s;stripe(a-.036,z-11.89,a+.036,z+11.89)
            for dz,dx in [(11.89,5.49),(6.40,4.11)]:
                b=z+dz*s;stripe(x-dx,b-.042,x+dx,b+.042)
        stripe(x-.034,z-6.41,x+.034,z+6.41)
