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
    _lower_courts(place,paint)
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
    _clear_lower(instances,place)
    # Aerial 21 shows the grass rectangle between the two east-facing
    # gables entirely open. Remove the automatic roadside trees *only*
    # on the island and on the two measured utility blocks.
    clear13=prep(unary_union([rp.GREEN13.buffer(.81)]+
                             [p.buffer(.59) for p in rp.UTILITY13]))
    for k in ('tree','pine','blossom','bush','avenue_light','gardenlamp'):
        instances[k]=[v for v in instances[k] if
            v[0]<118. or v[0]>220. or v[2]<-439. or v[2]>-320.
            or not clear13.contains(Point(v[0],v[2]))]
    # The as-built plan has small planting symbols clustered at the far
    # corner by the bank. Use only low shrubs to retain the view through.
    for j,(u,v) in enumerate(((-28.61,-22.8),(-27.203,-24.7),(-27.616,-27.21),
                               (-28.11,-30.28),(-26.32,-33.11))):
        q=rp.frame(1301,u,v)
        if rp.GREEN13.contains(Point(q)):place('bush',*q,.482+.059*sin(j*7.),j*1.78)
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

# Aerials 16, 18 and 21, snow frame 09, and the existing-condition
# northeast view of 12 in the public lift sheet. All coordinates below
# follow the *building* basis, not the image axes or map-cardinal axes.
def _patch12(a,b,c,d):
    return Polygon([rp.xy12(u,v) for u,v in ((a,b),(c,b),(c,d),(a,d))])
D12_BED=_patch12(31.42,26.08,55.27,34.99)
D12_PAVING=_patch12(11.63,17.25,69.55,43.77)
D12_BIKES=_patch12(7.62,61.835,37.86,64.85)

def _approach(i):
    from entries import Local,frame_at
    return Local(*frame_at(i,*rp.LOWER_DOORS[i]),0.,0.,0.)

def _front_aisle():
    from facades import Wall
    v=list(B[rp.TIANYA].exterior.coords)
    f=Wall(v[13],v[14],0.,0.)
    return Polygon([f.pt(u,0.,d)[::2] for u,d in
                    ((-.13,-.03),(f.length+.13,-.03),(f.length+.13,5.53),(-.13,5.53))])

def _gateway(i):
    f=_approach(i)
    road=roads[657768308 if i==rp.TWELVE else 657768291]
    p=Point(*f.plan(0.,4.37))
    end=road.interpolate(road.project(p))
    main=Polygon([f.plan(u,v) for u,v in ((-4.95,-.1),(4.95,-.1),(4.95,5.16),(-4.95,5.16))])
    path=LineString([f.plan(0,4.16),end.coords[0]])
    return main.union(path.buffer(2.33,cap_style=2)).difference(road.buffer(3.5))

def _stone_tables(site):
    # Opposing rows of small concrete reading tables and benches. The aerial
    # shows the grouping but the furniture dimensions are not annotated.
    angle=rp.D12_ANGLE
    def part(u,v,y,w,h,d,tone,block=False):
        site.part(*rp.xy12(u,v),y,w,h,d,tone,angle,block)
    for sign in (-1,1):
        v=(26.08-1.195 if sign<0 else 34.99+1.195)
        for k in range(5):
            u=33.484+4.905*k
            part(u,v,.747,.744,.103,1.83,'d0cbbf')
            part(u,v,.362,.354,.755,.99,'acaba6',True)
            for side in (-1,1):
                delta=u+side*.887
                part(delta,v,.425,.381,.091,1.733,'c2beb0')
                for e in (-1,1):
                    part(delta,v+e*.546,.168,.264,.467,.201,'aaa8a0')
                solid(*site.q(*rp.xy12(delta,v),.209),.389,.454,1.719,angle)

def _lower_courts(place,paint):
    cx,cz=rp.xy12(32.,30.5)
    site=Site('hope-lower-courts','十二公寓与天雅苑 · 门前及内院',cx,cz,place,paint)
    site.rec.update(category='hope_court',evidence='dorm-repair plan, dorm-lifts NE photo, snow-mov/09')
    # Both paths finish square against the kerb. Never overpaint the 7 m
    # access lane, even where the shorter, southern wing ends first.
    roads_here=unary_union([roads[key].buffer(3.5) for key in (657768291,657768307,657768308)])
    for i in (rp.TIANYA,rp.TWELVE):
        entry=_gateway(i).difference(roads_here)
        paint(entry,17)
        f=_approach(i)
        paint(Polygon([f.plan(u,v) for u,v in
                       ((-3.53,.0),(3.53,.0),(3.53,4.96),(-3.53,4.96))]).difference(roads_here),15)
    walk=_front_aisle()
    paint(walk,15)
    # Low arcade of Tianya: retain the front route below the upper wall.
    v=list(B[rp.TIANYA].exterior.coords)
    from facades import Wall
    f=Wall(v[13],v[14],0.,0.)
    middle=f.pt(f.length*.5,0,4.83)[::2]
    end=roads[657768291].interpolate(roads[657768291].project(Point(middle)))
    cut=LineString([middle,end.coords[0]]).buffer(1.855,cap_style=2)
    paint(cut.difference(roads_here),17)
    # The paved loop around the planted bed is visible between the wings.
    # Keep the clear passage to the stepped rear entrance.
    court=D12_PAVING.difference(B[rp.TWELVE]).difference(roads_here)
    paint(court,3)
    edge=court.difference(court.buffer(-.749,join_style=2))
    paint(edge,17)
    paint(_patch12(18.25,26.15,23.05,34.88),15)
    paint(D12_BED.buffer(.686,join_style=2),17)
    paint(D12_BED.buffer(.222,join_style=2),9)
    paint(D12_BED,0)
    for v in (26.08,34.99):
        for u in np.linspace(32.015,54.663,20):
            site.part(*rp.xy12(u,v),.031,1.19,.143,.161,'b4afa2',rp.D12_ANGLE)
    for u in (31.42,55.27):
        for v in np.linspace(26.573,34.497,9):
            site.part(*rp.xy12(u,v),.035,.168,.159,.989,'b4afa2',rp.D12_ANGLE)
    _stone_tables(site)
    # Paving at the east end includes a short transverse strip of inlays.
    # They end on the court, never in the asphalt.
    for j in range(10):
        v=26.799+j*.822
        paint(_patch12(55.65,v,58.76,v+.356).intersection(court),15)
    # Parked cycles visible along the south wall in the snow recording.
    # Their presence is illustrative, not a claim about current numbers.
    paint(D12_BIKES.difference(roads_here),14)
    for start,count,electric in ((9.43,5,True),(17.,4,False),(25.47,6,True),(34.02,3,False)):
        site.bike_row(*rp.xy12(start,63.21),count,rp.D12_ANGLE-pi/2,electric)
    site.report()

def _clear_lower(instances,place):
    # Clear only the photographed pavements and doorway axes. Keep the
    # older avenue on either side, and the planting in front of the hill.
    clear=prep(unary_union([D12_PAVING.buffer(.429),D12_BIKES.buffer(.568),
       _gateway(rp.TIANYA).buffer(.794),_gateway(rp.TWELVE).buffer(.81),
       _front_aisle().buffer(.565),B[rp.TIANYA].buffer(1.466),B[rp.TWELVE].buffer(1.377)]))
    for key in ('tree','pine','blossom','bush','avenue_light'):
        instances[key]=[q for q in instances[key] if q[0]<22. or q[0]>127. or
                        q[2]<-568. or q[2]>-335. or not clear.contains(Point(q[0],q[2]))]
    # Keep these relatively small so the rear door remains visible from
    # either side of the rectangular bed. Tree species and height are fitted.
    for k,(u,v,s) in enumerate(((34.26,30.28,.48),(40.31,30.84,.56),
                                (46.81,30.08,.53),(52.65,30.62,.46))):
        place('tree',*rp.xy12(u,v),s,k*1.712)
    for u in np.arange(32.49,54.68,1.789):
        for v in (27.384,33.658):
            place('bush',*rp.xy12(u,v),.429+.069*sin(u),u%6.28)
    # The entrance remains visible between two dark, low groups in
    # snow-mov/09. Keep both steps and the kerb clear.
    door=_approach(rp.TWELVE)
    for side in (-1.,1.):
        for u,d,h in ((4.977,1.328,.964),(6.135,1.546,1.176),(7.624,1.319,.845),
                      (5.756,2.414,.597),(7.006,2.433,.715),(8.453,1.915,.601)):
            x,z=door.plan(u*side,d)
            if roads[657768308].distance(Point(x,z))>4.764:
                place('bush',x,z,h,u)
