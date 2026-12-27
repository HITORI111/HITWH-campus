"""North steps, two runs of clipped privet and stone returns.
Profile is shared with relief.py. 11–13, 814528380 (northward flight).
"""
from buildkit import node,ground,solid,box,quad
from relief import STAIR_TOP,STAIR_RUN,RISE,COUNT,DROP,bend,LAKE_STEPS,LAKE_RISER
from shapely.geometry import box as rect, LineString, Point
from math import sin,cos,pi
from random import Random
from geo import roads
import songhai as sh

# Aerial 11 shows the side approaches. Use the mapped footway for the
# bend under the tree crowns, and the campus footway default for width.
LAKE_CROSSING = roads[107492631].intersection(rect(-14.,151.,14.,162.))
LAKE_CROSSING_PAVING = LAKE_CROSSING.buffer(1.5,cap_style=2)


def clear_lake_crossing(instances):
    """Keep the side entrances open after the general planting pass."""
    clear = LAKE_CROSSING.buffer(1.75, cap_style=2)
    x0,z0,x1,z1 = clear.bounds
    for key in ('tree','pine','willow','blossom','goldleaf','bush'):
        if key in instances:
            instances[key] = [p for p in instances[key]
                              if not (x0<=p[0]<=x1 and z0<=p[2]<=z1 and clear.covers(Point(p[0],p[2])))]

def build(place,paint):
    X,Z=sh.STAIR_X,sh.CZ
    q=node('moon_steps','日月湖广场 · 北侧弧阶',X,Z,'landmark')
    q.update(rise_m=DROP,treads=COUNT,source='11–13 / north flight. Height & division estimated')
    paint(sh.ZONE,15)
    ring=Point(sh.CX,Z).buffer(34.76,quad_segs=80)
    paint(ring.difference(ring.buffer(-.424)).intersection(rect(-42,Z+10,44,Z+46)),9)
    paint(rect(-33.,60.,49.,68.72),17)
    # Ten broad risers, continuous nosing and variable cut lengths in the stone.
    base=ground(X,Z)
    rng=Random(631)
    run=STAIR_RUN/COUNT
    for i in range(COUNT):
        depth=STAIR_TOP+i*run
        u=-37.
        while u<36.9999:
            v=min(37.,u+rng.uniform(1.03,1.76))
            def p(x,d,h):
                edge=max(0,(abs(x)-34.4)/2.6)
                z=d+bend(x)
                # The stone run returns flush into a sloped path on either side.
                y=DROP-RISE*i+h+.028
                y+=edge*(ground(X+x,z)-base+.014-y)
                return (x,y,z-Z)
            d=depth+run
            color=rng.choice(['c4c1b8','b9b8ae','c0bdb5','b8b6af','b9b6b2'])
            def slab(a,b,h1,h2,col):
                quad(p(u,a,h1),p(u,b,h2),p(v,b,h2),p(v,a,h1),col,12)
            slab(depth,d-.071,0,0,color)
            slab(d-.071,d-.009,0,.003,'d5d0c5')
            slab(d-.009,d,.003,-.011,'b8b4ad')
            slab(d,d,-.011,-.053,'797774')
            slab(d,d,-.053,-.205,'958f85')
            if v<36.96:
                quad(p(v-.011,depth,.002),p(v-.011,d-.07,.002),
                     p(v,d-.07,.002),p(v,depth,.002),'777777',12)
            u=v
    # Small separate strips either side of the mid-landing, visible in the video.
    for side in (-1,1):
        x=side*sh.HEDGE_X
        for off in (.05,4.96):
            for j in range(7):
                z=STAIR_TOP+bend(x)+off+j*.56
                y=ground(X+x,z)-base
                box(x,y+.04,z-Z,1.53,.43,.594,'918e85')
                box(x,y+.279,z-Z,1.58,.098,.606,'cbc4b5')
                box(x,y+.495,z-Z,1.33,.426,.601,'536421',4)
                for k in range(9):
                    box(x+(k%3-1)*.43,y+.69+rng.random()*.057,z-Z+(k//3-1)*.19,
                        .462,.085,.236,rng.choice(['6a812b','788e32','5e7921','607a22']),4,rng.random()*.34)
            z=STAIR_TOP+bend(x)+off+1.68
            solid(x,ground(X+x,z)-base+.13,z-Z,1.54,1.36,3.91)

    sh.landscaping(paint,place,None)
    # In the 2026 00:02 view, clipped shrubs follow the back of the west
    # part of the gallery. Leave a path around either end column.
    for side in (-1.,1.):
        for j in range(8):
            angle=side*(.882+j*.056)
            u=sh.CX+34.6*sin(angle)
            v=Z+34.6*cos(angle)
            place('bush',u,v,1.41-.052*j,j)
        for j in range(8):
            v=STAIR_TOP+6.53+j*1.17
            place('bush',X+side*38.37,v,.9+.04*sin(j),.74*j)
    for x,z in [(-44,58.),(-51.,82.),(55.,70.),(51.,82.),(-30.,118.),(32.,117.)]:
        place('willow' if z>100 else 'tree',x,z,1.08,z*.89)

def lake_walk(place,paint):
    """Two landings on the approach, visible beyond the gallery in the axial flight."""
    X,Z=3.,150.
    rec = node('lake_walk','日月湖 · 中轴两段平台',X,Z,'landmark')
    rec.update(side_crossing=list(LAKE_CROSSING.coords),
               source='Aerial 11 and OSM 107492631. Side openings and stone joints estimated.')
    ref=ground(X,Z)
    paint(rect(-2.32,141,8.32,173.23),11)
    for side in (-1,1):
        for inset,mat,w in ((4.94,15,.74),(3.78,9,.42)):
            u=X+inset*side
            paint(rect(u-w*.5,142.3,u+w*.5,168.35),mat)
    paint(LAKE_CROSSING_PAVING,11)
    for start,run,count in LAKE_STEPS:
        peak=ground(X,start)
        for j in range(count):
            h=peak-ref-j*LAKE_RISER+.018
            t=start+j*run/count-Z
            length=run/count
            for k in range(8):
                u=(k-3.5)*1.293
                box(u,h-.137,t+length*.5,1.288,.274,length+.006,
                    ('b2aea6','aea89f','bab6ac','b9b6b1')[(j*3+k)%4],12)
                box(u,h-.008,t+length-.047,1.286,.036,.085,'dad6c9',12)
            for side in (-1,1):
                box(side*5.278,h-.038,t+length*.5,.281,.496,length+.004,'a39d92',12)
                box(side*5.278,h+.22,t+length*.5,.325,.076,length+.005,'d2cabb',12)
                solid(side*5.278,h+.07,t+length*.5,.27,.51,length+.006)
        for side in (-1,1):
            for z in (start-.36,start+run+.36):
                y=ground(X,z)-ref
                box(side*5.27,y+.122,z-Z,.426,.594,.568,'bdb9ae',12)
                box(side*5.27,y+.45,z-Z,.468,.077,.603,'d8d3c7',12)
                solid(side*5.27,y+.14,z-Z,.408,.693,.552)
    # Low stone edging follows each level landing and stops at the
    # cross path. Stair cheeks above already cover the sloped flights.
    gap = LAKE_CROSSING_PAVING.buffer(.22)
    for side in (-1,1):
        x = X+side*5.27
        # Stop short of the square posts at either end of each stair.
        for start,end in ((143.,LAKE_STEPS[0][0]-.645),
                          (LAKE_STEPS[0][0]+LAKE_STEPS[0][1]+.645,LAKE_STEPS[1][0]-.645)):
            line = LineString([(x,start),(x,end)]).difference(gap)
            for section in getattr(line,'geoms',[line]):
                if section.length < .08:continue
                count = max(1,round(section.length/1.25))
                length = section.length/count
                for k in range(count):
                    z = section.interpolate((k+.5)*length).y
                    y = ground(x,z)-ref
                    box(side*5.27,y+.071,z-Z,.3,.31,length-.008,'9a978e',12)
                    box(side*5.27,y+.255,z-Z,.317,.067,length-.008,'d3cabc',12)
                    solid(side*5.27,y+.073,z-Z,.28,.48,length-.008)

