"""South gate and Xuezi planting pockets. Keep all final paving unchanged.
The dated views identify green space, not a detailed planting inventory.
Centres, species and the individual bed edges are editable approximations.
"""
from math import sin, cos, tau, hypot
from shapely.geometry import Point
from buildkit import node, ground, quad, tri
from geo import boundary

BEDS=(
    ('south-gate-garden','南门西侧 · 小花园','aerial 07 / aerial 10',
     [(-97.,355.6,6.4,2.49,.12),(-67.7,355.38,7.23,2.11,-.26),(-64.8,382.154,4.76,2.11,.06)]),
    ('xuezi-west-garden','学子路西侧 · 花园','campus-fieldwork/252 / 258 / 259.533',
     [(-389.616,-251.88,4.8,1.997,.181),(-368.57,-248.894,5.77,2.583,.391),(-396.6,-222.881,2.445,1.313,-.387)]),
    ('xuezi-east-garden','学子路东侧 · 花园','campus-fieldwork/252 / 258 / 259.533',
     [(-289.1,-260.441,2.223,4.41,.073),(-289.43,-277.47,1.145,4.772,.07),(-287.685,-224.53,3.736,1.564,.377)]),
)

def _grassy(mat,x,z,buffer):
    i,j=int((x+800)*4),int((z+1100)*4)
    return (mat[j-buffer:j+buffer+1,i-buffer:i+buffer+1]==0).all()

def _perennials(root,turn,tone):
    """Low edging within a planted bed. Material 11 rests in winter."""
    x,y,z=root
    for j in range(7):
        a=turn+2.4*j
        def p(r,h,w=0):
            return x+r*cos(a)-w*sin(a),y+h,z+r*sin(a)+w*cos(a)
        tip=.12+.07*cos(3*a)
        reach=.11+.045*sin(a)
        tri(p(0,-.04),p(reach*.47,tip+.04,.042),p(reach,tip),'7f9d55',11)
        tri(p(0,-.04),p(reach,tip),p(reach*.41,tip+.05,-.036),'55805b',11)
        if j>2:continue
        height=.315+.067*sin(2*a)
        base=p(reach*.58,height)
        tri(p(0,-.027,-.009),p(0,-.027,.009),base,'718547',11)
        for n in range(5):
            def edge(k,r):
                angle=a+tau*k/5
                return base[0]+r*cos(angle),base[1]+.025,base[2]+r*sin(angle)
            tri(base,edge(n+.95,.055),edge(n,.055),tone,11)
        tri(edge(0,.026),edge(3,.026),edge(1.5,.026),'edba55',11)


def _install(mat,o,put,g,seed):
    x,z,a,b,angle=g
    def pt(i,f=1.):
        t=tau*i/32
        r=f*(1+.087*cos(3*t+seed)+.045*sin(4*t-seed))
        u,v=a*cos(t)*r,b*sin(t)*r
        return x+u*cos(angle)-v*sin(angle),z+v*cos(angle)+u*sin(angle)
    if not boundary.contains(Point(x,z)) or not _grassy(mat,x,z,4):return
    if not all(_grassy(mat,*pt(i,f),2) for i in range(32) for f in (.35,.68,1.)):return
    ox,y,oz=o['pos']
    def vert(i,scale,h):
        u,v=pt(i,scale)
        return u-ox,ground(u,v)-y+h,v-oz
    centre=(x-ox,ground(x,z)-y+.095,z-oz)
    for i in range(32):
        # Actual planted area, not a brown material on a large bounding box.
        j=(i+1)%32
        quad(vert(i,1.,.078),vert(j,1.,.078),vert(j,1.,-.074),vert(i,1.,-.074),'938572',12)
        quad(vert(i,1.,.078),vert(i,.957,.081),vert(j,.957,.081),vert(j,1.,.078),'bcb4a0',12)
        tri(centre,vert(j,.96,.065),vert(i,.96,.065),'68523f',12)
    # Tall green masses inside, interleaved low arcs along the original rim.
    # Only the planted boundary is documented. Grouping and colours are inferred.
    n=round(3.5*hypot(a,b))
    for ring,r in [(n,.706),(max(4,n//2),.349)]:
        for i in range(ring):
            t=tau*(i+.35)/ring
            drift=sin(t*3+seed)+.45*cos(t*5)
            pos=pt(32*(i+.35)/ring,r+.03*drift)
            gold=r>.5 and drift>.33
            scale=(.54 if gold else .445 if r>.5 else .812)+.116*cos(3.56*i+seed)
            put('goldleaf' if gold else 'bush',*pos,scale,i*2.4)
    tones=('f3dfbe','d7c8ec','dc9784')
    for j in range(3*n):
        t=tau*j/(3*n)
        if sin(4*t+.7*seed)+.35*cos(7*t+seed)<.04:continue
        step=32*j/(3*n)
        scale=.843+.039*sin(3.7*j)
        _perennials(vert(step,scale,.079),t+j*.83,tones[(int(4*j/(3*n))+seed)%3])
    o['planting'].append(dict(center=[x,z],radii=[a,b],angle=angle))

def build(mat,place):
    for ident,label,ref,pockets in BEDS:
        x,z=pockets[0][:2]
        o=node(ident,label,x,z,'landmark')
        o.update(source=ref,geometry_status='green space visible, planting pockets estimated',planting=[])
        for i,deck in enumerate(pockets):_install(mat,o,place,deck,i)
        assert o['planting'],ident
        print('Garden pockets',ident,len(o['planting']))
