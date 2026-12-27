"""Reconstruct the campus rim independently from the navigation fence.

South gate wings already exist. OSM has entrances but no authoritative wall
survey. The open railing rhythm and pale piers reference snow photos 56/57.
"""
from buildkit import *
from shapely.ops import substring
from shapely.geometry import box as rect
from shapely.geometry import LineString,Point
from shapely.prepared import prep

ENTRIES={303448716:('南校门',0),1232916033:('北门',0),
         11377223588:('东门',6.),11377223590:('小铁门',3.),11377223591:('西南门',6.35)}
POST='bfb7a1'
METAL='273c43'
def pillar(x,y,z,a,big=False):
    size=.68 if big else .39
    box(x,y+1.01,z,size,2.77 if big else 2.41,size,POST,rot=a)
    box(x,y+.19,z,size+.14,.60,size+.14,'848581',rot=a)
    for top,r,h,c0 in [(2.13,.112,.15,'888880'),(2.23,.175,.11,'dbd6c6'),(2.316,.034,.065,'b9b6af')]:
        box(x,y+top+(.25 if big else 0),z,size+r,h,size+r,c0,rot=a)
    if big:solid(x,y+1,z,size,3.6,size,a)

def build(info):
    rim=LineString(boundary.exterior)
    # South portal and its wings span ±45.2 m in game coordinates.
    cut=rect(-48,381,48,425)
    info['gates']=[]
    for i,(label,width) in ENTRIES.items():
        x,z=rim.interpolate(rim.project(Point(n[i]))).coords[0]
        if label=='北门':x,z=-489,-557.4
        info['gates'].append([label,x,z])
        if width:cut=cut.union(Point(x,z).buffer(width))
    info['gates'].append(['小西门',-522.72,45.69])
    cut=cut.union(Point(-522.72,45.69).buffer(3.55))
    remaining=rim.difference(cut)
    pieces=[p for p in getattr(remaining,'geoms',[remaining]) if p.length>.01]
    # Continue pale masonry to the two southern end piers.
    for side in (-1,1):
        x=side*48
        p=rim.intersection(LineString([(x,409),(x,430)]))
        pieces.append(LineString([(side*45.2,400.4),(side*48,403),p.coords[0]]))
    info['perimeter']=[]
    def portion(p):
        for si in range(int(math.ceil(p.length/145))):
            l=substring(p,si*145,min((si+1)*145,p.length))
            if l.length>0.01:yield l
    chunks=[q for piece in pieces for q in portion(piece)]
    for j,chunk in enumerate(chunks):
        x0,z0=chunk.interpolate(.5,normalized=True).coords[0]
        q=node('rim_%02d'%j,'校园围栏',x0,z0,'landmark')
        q['category']='perimeter'
        y0=q['pos'][1]
        info['perimeter'].append(list(chunk.coords))
        for start,end in zip(chunk.coords,list(chunk.coords)[1:]):
            dx,dz=end[0]-start[0],end[1]-start[1]
            length=hypot(dx,dz)
            if length<.001:continue
            angle=atan2(dz,dx)
            segments=max(1,round(length/4.2))
            span=length/segments
            for k in range(segments):
                def at(u):
                    x,z=start[0]+dx*u/segments,start[1]+dz*u/segments
                    return x-x0,ground(x,z)-y0,z-z0
                l,h,r=at(k);u,t,v=at(k+1)
                a,b=(l+u)/2,(r+v)/2
                big=any(hypot(x-l-x0,z-r-z0)<w+.38 for i,(label,w) in ENTRIES.items() if w for x,z in [rim.interpolate(rim.project(Point(n[i]))).coords[0]])
                pillar(l,h,r,angle,big)
                # Quads are flush with the slope even where the road climbs.
                def pt(d,high,i):return (l if i==0 else u)-sin(angle)*d,(h if i==0 else t)+high,(r if i==0 else v)+cos(angle)*d
                def run(bottom,top,depth,col):
                    w=depth*.5
                    for side in (-w,w):
                        quad(pt(side,bottom,0),pt(side,bottom,1),pt(side,top,1),pt(side,top,0),col)
                    quad(pt(w,top,0),pt(w,top,1),pt(-w,top,1),pt(-w,top,0),col)
                run(-.68,.35,.26,'a29d93')
                run(.345,.46,.34,'d5d0c5')
                run(.53,.586,.09,METAL)
                run(1.73,1.803,.086,METAL)
                run(1.904,1.97,.075,METAL)
                bars=max(2,round(span/.15))
                # Physical pickets via one repeated MultiMesh prototype, not alpha cards.
                for m in range(1,bars):
                    f=m/bars
                    yield_point=[x0+l+(u-l)*f,y0+h+(t-h)*f,z0+r+(v-r)*f,1.,angle]
                    info.setdefault('_pickets',[]).append(yield_point)
                solid(a,(t+h)/2+.86,b,span+.22,3.16+abs(h-t),.38,angle)
            if (u+x0,v+z0)==chunk.coords[-1]:
                pillar(u,t,v,angle)
    node('rail','围栏栏杆',0,0,'prototype')
    box(0,1.26,0,.036,1.584,.036,METAL)
    # Angular picket tip
    for i in range(4):
        a=i*pi/2
        tri((.037*cos(a),2.04,.037*sin(a)),(.037*cos(a+pi/2),2.04,.037*sin(a+pi/2)),(0,2.14,0),'536065')
