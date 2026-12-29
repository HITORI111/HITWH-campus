"""Only the confirmed north-gate side of the enclosure.

An outside view and winter frame 57 locate the pale posts and black
pickets behind the name. A campus visitor places a separate enclosure
outside N. The turns and heights are inferred from available space between
the west wing and road. No part of the rest of the map is traced.
"""
from math import atan2, ceil, cos, hypot
from shapely.geometry import LineString, Point
from buildkit import node,ground,box,solid,beam
from geo import B,roads,boundary
from road_grade import NORTH_STATION

KEY='north-ning-fence'
METAL='30373a'
PIER='e2dccb'


def alignment(f):
    # U grows left when approaching campus. Station is measured along the
    # straight extension of Tanhai from its intersection with the coast.
    turns=[(7.73,NORTH_STATION),(8.72,26.44),(18.93,24.29),(31.64,21.31),
           (42.64,19.36),(63.65,18.61),(77.47,18.49),(89.47,17.06),
           (103.88,15.32),(110.92,14.81),(113.57,15.57)]
    line=LineString([f.plan(u,station-NORTH_STATION) for u,station in turns])
    # End at the hidden backstop. Do not fill the rest of the coast.
    run=line.intersection(boundary)
    assert run.geom_type=='LineString' and run.length>97.
    assert run.distance(B[174337608])>2.24
    assert run.distance(roads[287735331])>8.
    return run


def build(f,place):
    line=alignment(f)
    pts=list(line.coords)
    rec=node(KEY,'北门至宁学楼 · 海侧围栏',*line.interpolate(.5,normalized=True).coords[0],'landmark')
    rec.update(category='fence',rail_path=pts,reference='Gate approach and frame 57; west return estimated',
               length=line.length,building_gap=line.distance(B[174337608]),road_gap=line.distance(roads[287735331])-7.)
    x0,y0,z0=rec['pos']
    def loc(x,z,h):
        return x-x0,ground(x,z)+h-y0,z-z0
    def post(x,z,yaw):
        for level,height,width,ink in [(.048,.431,.483,'aba798'),
                (1.175,2.374,.356,PIER),(2.271,.12,.431,'c8c4b6'),
                (2.374,.127,.465,'ece6d8'),(2.461,.079,.397,'c8c6bd')]:
            box(*loc(x,z,level),width,height,width,ink,12,yaw)
        solid(*loc(x,z,1.10),.398,2.73,.398,yaw)

    def panel(x,z,a,b):
        dx,dz=a-x,b-z
        direction=atan2(dz,dx)
        length=hypot(dx,dz)
        # The bars trace the grade. A compact solid per panel also
        # covers small seams where two independent normals meet.
        samples=[ground(x+t*dx,z+t*dz) for t in (0.,.25,.5,.75,1.)]
        lo,hi=min(samples)-.34,max(samples)+2.204
        solid((x+a)*.5-x0,(lo+hi)*.5-y0,(z+b)*.5-z0,length+.06,hi-lo,.119,direction)
        for level,radius,tone in ((.115,.109,'99978c'),(.237,.052,'b8b5a9'),
                                  (.401,.032,METAL),(1.836,.033,METAL),
                                  (2.064,.043,METAL)):
            beam(loc(x,z,level),loc(a,b,level),radius,tone,5)
        bars=max(3,round(length/.173))
        for j in range(1,bars):
            u,v=x+dx*j/bars,z+dz*j/bars
            box(*loc(u,v,1.191),.036,2.037,.042,METAL,12,direction)
        post(a,b,direction)

    for p,q in zip(pts,pts[1:]):
        length=hypot(q[0]-p[0],q[1]-p[1])
        count=ceil(length/3.86)
        def at(t):return tuple(a+(b-a)*t for a,b in zip(p,q))
        for j in range(count):
            panel(*at(j/count),*at((j+1)/count))
    # Preserve the screened view in the photograph, with no tree on
    # the asphalt and no tree between the viewer and the name.
    for j,(u,s) in enumerate(((12.3,27.86),(18.4,27.21),(23.4,25.26),
                             (29.2,23.5),(40.3,23.4),(48.4,24.2),
                             (56.7,22.9),(62.1,21.6),(83.1,21.51))):
        x,z=f.plan(u,s-NORTH_STATION)
        if Point(x,z).distance(B[174337608])>2.85:
            place('pine' if j%3 else 'tree',x,z,.731+.064*cos(j),j*.762)


def prune(f,instances):
    # The previous generic lamp fell on the crossing. Keep the pavement
    # clear and retain the trees inside the short fence.
    curtain=alignment(f)
    for kind in ('avenue_light','lamp','bench','tree','pine','willow','blossom','bush'):
        keep=[]
        for item in instances.get(kind,[]):
            x,z=item[0],item[2]
            if abs(x-f.X)<70. and abs(z-f.Z)<138.:
                u=(x-f.X)*f.c+(z-f.Z)*f.s
                v=-(x-f.X)*f.s+(z-f.Z)*f.c
                if -19.<v<5. and abs(u)<8.06:continue
                if -16.<v<.6 and 7.<u<20.8 and (kind!='bush' or v<-.89):continue
                if curtain.distance(Point(x,z))<.45:continue
            keep.append(item)
        if kind in instances:instances[kind]=keep
