"""No. 7 court. East is geographic east, not world +X.

Plan controls are in a north-up 1410 x 1004 enlargement of the public repair
drawing. 2025/07/22, original 6299 x 4624, crop (274,3130,497,354).
A single coordinate frame drives the entrance, lower terrace and stairs.
"""
from math import sin,cos,pi,ceil,hypot,atan2
import numpy as np
from shapely.geometry import Point,Polygon,LineString,box as rect
from shapely import points,distance
from shapely.geometry.polygon import orient
from geo import B,pts,c,s,roads
ID=636443696
PIT=9.26  # provisional, relative to ~12.3 m sidewalk; no survey spot here
SCALE=2.444*1410/497
REF=(-386.4549,-151.3845)
def local(u,v):
    dx,dz=(u-532)/SCALE,(v-539)/SCALE
    return REF[0]+dx*c+dz*s,REF[1]-dx*s+dz*c

# The repair plan includes proposed lift projections. Keep the measured
# corners, paired bows and inner court, recess the stair-window bays shown
# in the pre-works photographs. Their reveal depth is estimated (~0.6 m).
OUTLINE=[
    (270,346),(490,344),(490,348),(511,348),(511,344),(544,344),(544,348),(565,348),(565,344),
    (780,342),(780,391),(770,391),(770,413),(775,413),(775,447),(789,451),
    (821,505),(821,573),(802,611),(786,626),(775,626),(775,649),(785,649),
    (785,729),(563,730),(563,717),(550,731),(280,733),(280,682),(285,682),
    (285,661),(281,661),(281,625),(266,612),(251,579),(244,543),(250,508),
    (262,479),(280,456),(280,415),(284,415),(284,393),(270,393)]
INNER=[(331,463),(489,463),(489,446),(516,446),(516,463),(728,461),
       (728,612),(562,612),(562,633),(531,633),(531,612),(331,612)]
GATE=local(821,539)
NORMAL=(c,-s)
# The lower plaza is bounded by the actual street retaining line, with
# wider northern return next to the skewed street. Only the side paths
# have pavement under the turf on the two ends.
LOW_POLY=Polygon([local(u,v) for u,v in [(783,343),(817,349),(848,395),(884,414),
    (961,417),(980,381),(1008,351),(1030,352),(827,732),(793,744),(744,744),
    (730,708),(754,644),(757,455)]])
# The northern edge is open to the lower area: widen without moving 学子路.
SITE=Polygon([(-364.6,-189.34),(-352.85,-194.7),(-340.2,-200.95),(-334.2,-201.52),
              (-327.92,-197.21),(-328.55,-154.7),(-333.96,-145.3),(-344.48,-137.55),
              (-355.06,-143.76),(-363.18,-174.34)]).buffer(1.1).buffer(-1.1)
P=orient(Polygon([local(*q) for q in OUTLINE],[[local(*q) for q in INNER]]),1)
assert P.is_valid and P.interiors and len(P.simplify(.35).exterior.coords)==len(OUTLINE)+1
assert np.linalg.norm(np.mean(list(P.exterior.coords)[16:18],axis=0)-GATE)<.002
GROUND=SITE.difference(Polygon(P.exterior)).difference(roads[142940648].buffer(5.1))
RIM_X=-328.42
LOW_X=-335.63
STAIR_N=-194.3
STAIR_S=-165.9
TREADS=21
FENCE_BANDS=[(-201.0,STAIR_N),(STAIR_S,-154.55)]
def apply():
    B.pop(636443699,None)
    B[ID]=P

def _smooth(t):
    a=np.clip(t,0.,1.)
    return a*a*(3.-2.*a)

def shape(h,x,z):
    X,Z=np.broadcast_arrays(x,z)
    mask=(X>=-456)&(X<=-315)&(Z>=-222)&(Z<=-80)
    a,b=X[mask],Z[mask]
    xy=points(a,b)
    foot=Polygon(P.exterior)
    # Fixed walk datum and a flat turning area in front of the east door.
    reach=1.-_smooth((distance(foot.union(SITE),xy)-4.)/13.)
    lane=roads[142940648]
    reach*=_smooth((distance(lane,xy)-3.92)/7.6)
    reach*=1.-_smooth((a-RIM_X)/1.9)
    # Shared continuous walking ramp beneath the visible courses. At the
    # south end an eased run joins the path around the building.
    bank=np.clip((a-LOW_X)/(RIM_X-LOW_X),0.,1.)
    exit_zone=_smooth((b+154.)/9.)
    alternate=_smooth((a+350.)/21.58)
    progress=bank*(1.-exit_zone)+alternate*exit_zone
    top=np.interp(b,np.arange(-222,-79),h[878:1021,472])
    keep=1.-_smooth((b+158.)/17.)
    # A return around the south wing keeps its foot below the sidewalk.
    progress*=np.maximum(keep,_smooth((distance(foot,xy)-.9)/6.8))
    target=PIT+(top-PIT)*progress
    h[mask]+=reach*(target-h[mask])
    return h

def build(place,paint,path):
    from buildkit import ground,box,solid,beam,quad
    from north_sites import Site
    site=Site('seven-court','七公寓 · 东门前广场',*GATE,place,paint)
    top=lambda z:ground(RIM_X,z)
    x0,z0=GATE
    p=B[ID]
    inside=Polygon(p.interiors[0])
    paint(inside,15)
    from residential import lane7,planter
    paint(lane7().buffer(.37),15)
    paint(inside.buffer(-3.05),0)
    # Preserve a paved continuation of the north passage and the short
    # transverse path visible behind the west bow in the original SW view.
    for a,b in [((527.5,446),(527.5,612)),((331,539),(728,539))]:
        route=LineString([local(*a),local(*b)])
        paint(route.buffer(1.61).intersection(inside),17)
        paint(route.buffer(1.454).intersection(inside),15)
    paint(Polygon(p.exterior).buffer(4.32,join_style=2).difference(Polygon(p.exterior)),17)
    paint(GROUND,15)
    for a in (-.592,-.29):
        strip=GROUND.buffer(a).boundary.buffer(.068)
        paint(strip,9)
    surface=rect(LOW_X,STAIR_N,RIM_X,STAIR_S)
    paint(surface,15)
    paint(rect(RIM_X-.16,STAIR_N-.36,-326.1,STAIR_S+.23),11)
    paint(Polygon([(-345,-142),(-336.9,-146.65),(-330,-155),(-327.05,-155),(-326.7,-146.7),
        (-344,-133.23)]).difference(p),17)
    path([(-399,-103.6),(-381,-110),(-355,-127),(-338.36,-138.11),(-327.28,-143.43)],3.6,17)
    # Follow the grade along the full row of steps and match both ends
    # with sloping stone returns. Handrails share their exact support points.
    run=(RIM_X-LOW_X)/TREADS
    def point(x,z,y):return (x-x0,y-site.y,z-z0)
    def stair(k,z):return PIT+(top(z)-PIT)*k/TREADS
    length=STAIR_S-STAIR_N
    n=round(length/1.38)
    for j in range(TREADS):
        a,b=LOW_X+run*j,LOW_X+run*(j+1)
        for k in range(n):
            za=STAIR_N+k*length/n;zb=STAIR_N+(k+1)*length/n
            def tread(x,z,dh):return point(x,z,stair(j+1,z)+dh)
            # top, nosing, riser
            col=('bfb9ad','c2bdb5','c7c2ba','b6b3a8')[(k*7+j*3)%4]
            quad(tread(a,za,.037),tread(a,zb,.037),tread(b,zb,.037),tread(b,za,.037),col,12)
            quad(tread(a,za,.041),tread(a,zb,.041),tread(a+.043,zb,.041),tread(a+.043,za,.041),'dfd8ca',12)
            quad(tread(a,za,.039),tread(a,za,-.211),tread(a,zb,-.211),tread(a,zb,.039),'887f73',12)
            quad(tread(a,za,.043),tread(b,za,.043),tread(b,za+.016,.043),tread(a,za+.016,.043),'959080',12)
    rails=[]
    def rail(run):
        # Each span is joined at the same 3D point, including the return.
        for a,b in zip(run,run[1:]):
            beam(a,b,.047,'3d5058',8)
            beam((a[0],a[1]-.374,a[2]),(b[0],b[1]-.374,b[2]),.033,'79878a',6)
        for x,y,z in run:beam((x,y-.998,z),(x,y,z),.039,'425357',7)
        rails.append([list(q) for q in run])
    for z in (STAIR_N,-186.33,-173.34,STAIR_S):
        run0=[]
        for j in (-1,0,3,6,9,12,15,18,21,22):
            y=stair(min(TREADS,max(0,j)),z)
            run0.append(point(LOW_X+run*j,z,y+.999))
        rail(run0)
        for a,b in zip(run0,run0[1:]):
            solid((a[0]+b[0])*.5,(a[1]+b[1])*.5-.496,a[2],b[0]-a[0]+.046,1.254,.122)
    for za,zb in FENCE_BANDS:
        points=[]
        for z in np.linspace(za,zb,ceil((zb-za)/1.48)+1):
            x=RIM_X+.016
            y=top(z)
            pt=point(x,z,y+.999)
            if points:
                a=points[-1];v=(a[2]+pt[2])/2
                h=(a[1]+pt[1])/2-.999
                box(pt[0],h-.125,v,.438,.685,pt[2]-a[2]+.025,'a9a194',12)
                box(pt[0],h+.243,v,.537,.115,pt[2]-a[2]+.023,'d9d1c2',12)
                solid(pt[0],h+.37,v,.374,1.457,pt[2]-a[2]+.035)
            points.append(pt)
        rail(points)
    for x,z in [(-340,-195.85),(-342.76,-158.45),(-336.72,-151.04),(-352.4,-191.45)]:
        if p.distance(Point(x,z))>1.2:site.lamp(x,z)
    for x,z in [(-382,-125),(-393,-120),(-419,-125),(-339.3,-204),(-350.8,-197.1),(-364.7,-119.2)]:
        if p.distance(Point(x,z))>1.5 and roads[142940648].distance(Point(x,z))>6.5:site.tree(x,z,.883,False)
    # The lift montage also shows a brick strip with two bicycle
    # rows on the garden side of the lower court. Keep the axial view
    # and the southwest ramp open. The actual parking count varies.
    from entries import frame_at,Local
    a,b,r=frame_at(ID,16,.5)
    basis=Local(a,b,r,a,0,b)
    for d in (6.4,9.05):
        pad=Polygon([basis.plan(u,v)for u,v in [(7.85,d-1.16),(18.81,d-1.16),
                                                (18.81,d+1.16),(7.85,d+1.16)]])
        assert GROUND.contains(pad)
        paint(pad.buffer(.158),9)
        paint(pad,12)
        for j in range(12):
            u=8.14+j*.914
            site.outline(LineString([basis.plan(u,d-1.12),basis.plan(u,d+1.12)]),.06)
            if j in (0,5,8):continue
            site.bike_row(*basis.plan(u+.416,d),1,r-pi*.5+.057,electric=j%3!=0)
    for u in (-10.119,-4.42,4.42,10.119):
        mid=2.145 if abs(u)<6. else .713
        planter(site,basis,u,mid,.94,3.86)
    site.rec.update(category='dormitory',drop_m=top(-180)-PIT,area_m2=GROUND.area,
                    clear_m2=GROUND.intersection(rect(-380,-220,LOW_X,-127)).area,
                    rail_runs=rails,axis=list(GATE),step_count=TREADS)
    site.report()
