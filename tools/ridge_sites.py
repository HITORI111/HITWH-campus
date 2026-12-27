"""Measured parking row envelopes and landscaping for the eastern dorms.

Only the run lengths and layout are traced. The number of parked cars
is a deterministic example. Never put a solid in the path of a doorway.
"""
from math import pi,sin,cos,atan2,hypot
import numpy as np
from random import Random
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely.affinity import rotate
from shapely.geometry import box as rect
from buildkit import B,box,solid,ground,beam,cyl,node
from geo import roads
from north_sites import Site
import ridge_plan as rp

from ridge_plan import ROWS14,space14
def garage(place,paint):
    site=Site('parking-east','山顶公寓 · 停车与人行联络',152.,-447.,place,paint)
    rows=site.rec['parking_rows']=[]
    occupied=[]
    rng=Random(413660)
    carriage=unary_union([line.buffer(w/2+.03) for line,w in rp.ROAD_LINKS.values()])
    buffers=[f.polygon(1.4) for f in rp.FLIGHTS]+[p.buffer(.95)for p in B.values()]
    for i in rp.FOOT:
        a,n=rp.entry(i)
        buffers.append(LineString([a,a+n*(6.0 if i>=1400 else 9.0 if i==1301 else 20)]).buffer(3.37))
    buffers.append(LineString([rp.frame(1403,-18,42.7),rp.frame(1402,-22.1,-10.6)]).buffer(4.46))
    buffers.extend([Point(144.,-434.).buffer(6.),LineString([(125.,-436.),(142.,-432.)]).buffer(4.5)])
    avoid=prep(unary_union([carriage.buffer(.35),*buffers]))
    def row(a,b,n):
        d=b-a
        angle=atan2(d[1],d[0])
        axis=d/np.linalg.norm(d)
        normal=np.array([-axis[1],axis[0]])
        width=np.linalg.norm(d)/n
        frames=[]
        for k in range(n):
            pt=a+axis*(k+.5)*width
            q=Polygon([pt+axis*dx+normal*dz for dx,dz in
                       [(-width/2,-2.425),(width/2,-2.425),(width/2,2.425),(-width/2,2.425)]])
            # Landing envelopes take precedence when reprojections disagree
            # by a bay. No invented parking over the stair line.
            if avoid.intersects(q):continue
            frames.append(q)
            u,v=pt
            site.outline(q)
            samples=[ground(*p)for p in q.exterior.coords]
            # Preserve the open sightline to the lower windows and the lawn
            # in the dated photograph. Parking use is only a game example.
            p_car=.45
            if len(rows)==4:p_car=.085 if k<4 else 0.
            if len(rows)==5:p_car=.9 if k==n-1 else 0.
            if np.ptp(samples)<.28 and rng.random()<p_car:
                yaw=angle+pi/2+rng.choice([0.,pi])
                model='northcar_'+rng.choice(['steel','porcelain','porcelain','ink','berry','ink'])
                place(model,u,v,.99,yaw)
                solid(*site.q(u,v,.69),4.41,1.556,1.88,yaw)
                site.cars+=1
            # Wheel stops sit on the inside edge; no barrier on the aisle.
            p=pt+1.835*normal
            box(*site.q(*p,.07),width*.581,.125,.171,'827f75',12,angle)
        area=unary_union(frames)
        if not area.is_empty:
            paint(area.buffer(.257,join_style=2),14)
            occupied.append(area.buffer(.786))
        rows.append(dict(source_count=n,model_count=len(frames),start=a.tolist(),end=b.tolist()))
    for count,a,b in ROWS14:row(space14(a),space14(b),count)
    # 13A parking line on the outer edge of the entrance loop.
    a=rp.xy13((42.5,689.5))
    b=rp.xy13((285.,938.))
    row(np.asarray(a),np.asarray(b),15)
    site.report()
    return occupied,avoid

def plant(place,paint,path):
    # In dorm14.png the grassy inner bank reaches a grey street kerb.
    # Reserve the continuous red sidewalk for the opposite side.
    region=Polygon([(155.,-464.3),(184.,-452.55),(183.,-446.9),(156.3,-454.8)])
    lane=unary_union([line.buffer(3.5)for key,(line,w)in rp.ROAD_LINKS.items()if key in ('east14','west14')])
    paint(region.difference(lane),0)
    paint(region.intersection(lane.buffer(.283).difference(lane)),9)
    occupied,avoid=garage(place,paint)
    # Green dividers, trees on the backslope outside the retaining walls.
    # Do not place a trunk below the metal canopy, inside a stair or car.
    rng=Random(1998)
    no=prep(unary_union([rp.WORKS.buffer(.81),*occupied]+
       [p.buffer(2.01) for p in B.values()]+
       [l.buffer(width*.5+1.995) for l,width in rp.ROAD_LINKS.values()]+
       [roads[j].buffer(5.72) for j in (657768291,657768307,657768308,1262432757,1262432758)]))
    def free(pt):
        p=Point(pt)
        return not no.contains(p) and not avoid.contains(p)
    # Landscaping at the outer turn is visible on the municipal permit.
    for sector,low,high in [('east14',48,318),('west14',20,238),('east13',14,117)]:
        line=rp.EXTRA[sector][0]
        for j in np.arange(low,high,6.15):
            a=line.interpolate(j);b=line.interpolate(j+.1)
            sign0=-1. if sector!='west14' else 1.
            normal=np.array([(a.y-b.y)*10,(b.x-a.x)*10])*sign0
            for off in (6.23,8.18):
                u,v=np.array(a.coords[0])+normal*off
                if free((u,v)):
                    place('blossom' if sector=='east14' and j>116 else 'tree',u,v,rng.uniform(.63,.986),rng.uniform(0,6.28))
                    break
    for i in [1401,1402,1403,1301,1302]:
        # The approach is cut into banks; preserve the views to the lobby.
        for j in range(80):
            u=rng.uniform(-38.,33.)
            v=rng.uniform(-18.,31.)
            pos=rp.frame(i,u,v)
            if not free(pos) or rng.random()<.52:continue
            for k in range(rng.randint(1,4)):
                a,b=pos[0]+rng.gauss(0,.97),pos[1]+rng.gauss(0,.93)
                if free((a,b)):place('bush',a,b,rng.uniform(.29,.908),rng.random()*6.28)
    # Westward footways link the parking strips to the bottom of the stairs.
    # Use a connected block of paving rather than a trail of painted islands.
    for shape in occupied:
        for area in getattr(shape,'geoms',[shape]):
            if area.area<4:continue
            paint(area.difference(area.buffer(-.53)),17)

def front_corner(instances,place):
    # The 14A approach is a low grass bank with new staked trees, not
    # a mature avenue. Clear the old procedural road/parking understory.
    for k in ('tree','pine','blossom','bush','avenue_light'):
        instances[k]=[v for v in instances[k] if not
            (142.<v[0]<212 and -510.<v[2]<-441.)]
    # Keep the active car bays clear of automated lighting and greenery.
    slots=[LineString([space14(a),space14(b)]).buffer(2.65,cap_style=2)for n,a,b in ROWS14]
    slots.append(LineString([rp.xy13((42.5,689.5)),rp.xy13((285.,938.))]).buffer(2.65,cap_style=2))
    occupied=prep(unary_union(slots).buffer(.392))
    for k in ('tree','pine','blossom','bush','avenue_light'):
        instances[k]=[v for v in instances[k]if v[0]<90. or not occupied.contains(Point(v[0],v[2]))]
    # Three tied supports and a slender trunk are visible in the close-up.
    rec=node("corner14-green","十四公寓 · 路口绿地",169.,-460.,'landmark')
    cx,h,cz=rec["pos"]
    for x,z in [(164.05,-462.22),(172.76,-458.89)]:
        y=ground(x,z)
        for j in range(3):
            t=j*pi*2/3+.18
            a=x+.737*cos(t);b=z+.737*sin(t)
            beam((a-cx,ground(a,b)-h-.125,b-cz),(x-cx+.039*cos(t),y+1.58-h,z-cz+.039*sin(t)),.03,'725840',6)
        cyl(x-cx,y-h+.84,z-cz,.063,1.74,'625345',8,.05)
        cyl(x-cx,y-h+1.53,z-cz,.102,.189,'6a7456',7)
        place('tree',x,z,.407,.31)
    for x,z,size in [(162.02,-463.3,.61),(167.81,-461.06,.57),(170.85,-459.26,.69),
                     (178.8,-455.3,.62),(184.18,-466.22,.76)]:
        place('bush',x,z,size,2.87)
    place('gardenlamp',169.88,-459.96,1.185,-1.47)
    place('avenue_light',151.54,-466.9,1.05,-.179)
    place('avenue_light',146.95,-489.9,.986,-.155)

def paint_hope(paint,path):
    l=roads[657768291]
    # 04:31: grey road, edge lines, a broken central stripe and two crossings
    # facing 12. Trim to the existing surface, avoiding adjoining openings.
    from shapely.ops import substring
    start,end=sorted((l.project(Point(28,-344)),l.project(Point(39,-451))))
    piece=substring(l,start,end)
    markings=Site('hope-stripes','希望路 · 车道标线',32.,-389.,None,paint)
    for k in (-1.,1.):
        markings.outline(piece.offset_curve(k*3.115),.146)
    for pos in np.arange(3.,piece.length-2.,6.28):
        markings.outline(substring(piece,pos,pos+3.),.149,'ebbc64')
    for vertical in (-383.3,-425.):
        d=piece.project(Point(34,vertical))
        a,b=piece.interpolate(d),piece.interpolate(d+.1)
        ang=atan2(b.y-a.y,b.x-a.x)
        for j in range(8):
            x=a.x-(j-3.5)*.845*sin(ang);z=a.y+(j-3.5)*.845*cos(ang)
            paint(rotate(rect(x-1.62,z-.226,x+1.62,z+.226),ang,use_radians=True),6)
