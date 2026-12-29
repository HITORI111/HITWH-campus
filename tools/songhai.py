"""Main building / Songhai garden controls, metres in the local campus grid.
7-storey main range, 15 in the central tower. Anchor lengths are reported,
window sizes and outdoor risers are estimates. The 2026 film confirms the
placement of the flag base, pine island, lower row and curved side approaches.
"""
from math import sin,cos,pi
import numpy as np
from shapely.geometry import Polygon,Point,LineString,box as rect
from shapely.ops import unary_union
from shapely.affinity import rotate

# Local centre of the full 160 m footprint on the already registered H site.
HX=9.
HALL_BASE=9.2
TALL=88.8
DOOR_RISE=1.04
FRONT=20.
LIP=31.84
NOSE=35.02
CROWN=64.18
# The flag plinth is immediately SOUTH of the grass, in front of its tree.
ISLAND_Z=48.88
ISLAND=rect(HX-7.6,ISLAND_Z-1.32,HX+7.6,ISLAND_Z+1.32).buffer(1.974,quad_segs=12)
FLAG_Z=55.24
PINE=(1.87,49.03)
FLAG_X=8.89
# Keep the OSM arterial road on the upper side of the curved stair.
STAIR_TOP=76.25
STAIR_RUN=9.08
RISE,COUNT=.14,10
STAIR_X=8.77
HEDGE_X=22.11
CX,CZ=5.32,107.35
HALF_ANGLE=1.021
RAD=30.32
SHIFT=34.5-RAD
PLAZA=Point(CX,CZ).buffer(35.84,quad_segs=64).union(
    Polygon([(STAIR_X-42.,82.33),(STAIR_X+42.,82.33),(CX+32.,116.99),(CX-32.,116.99)]))
ZONE=rect(-48.97,19.86,66.65,81.).union(PLAZA)
# Four lane runs sit on the sides of the garden; their footprint, not
# the cars parked on a given afternoon, controls available paving.
def curve(u):
    # Slope down to the level forecourt at each flared end.
    r=14.81+10.56*u
    z=27.73+9.22*u-1.19*sin(u*pi)
    return r,z,DOOR_RISE*(1-u)
def ramp(side):
    return [(HX+side*r,z,h) for r,z,h in (curve(u) for u in np.linspace(0,1,45))]
def smooth(t):
    k=np.clip(t,0.,1.)
    return k*k*(3-2*k)

def grading(level):
    from scipy.spatial import cKDTree
    # Alley centred on H and the two arms. Avoid smoothing the lower
    # forecourt steps; their collision slope shares endpoints with the treads.
    s=np.s_[1117:1142,774:851]
    z,x=np.mgrid[17:42,-26:51]
    focus=np.abs(x-HX)
    pad=np.clip((NOSE-z)/(NOSE-LIP),0.,1.)*DOOR_RISE
    pad*=1.-smooth((focus-13.31)/2.)
    profile=pad.copy()
    for k in (-1,1):
        c=np.array(ramp(k))
        d,j=cKDTree(c[:,:2]).query(np.stack([x,z],-1))
        mask=1.-smooth((d-1.67)/1.65)
        profile=np.maximum(profile,c[j,2]*mask)
    # Level returns pass behind the outermost column. Both paths
    # reach the main portico without crossing a parapet or a pillar base.
    join=smooth((z-24.3)/2.1)*(1.-smooth((z-28.21)/1.48))*(1.-smooth((focus-15.29)/1.37))
    profile=np.maximum(profile,join*DOOR_RISE)
    level[s]+=profile*smooth((z-16.)/3.)

def edge(a,z,h):
    return HX+a,z,h

def landscaping(paint,place,road):
    from buildkit import beam,ground,quad,solid,cyl,box,node,frame,tri
    from north_sites import Site
    import random
    rng=random.Random(6631)
    site=Site('main_bays','主楼 · 旗台与松树绿岛',HX,FLAG_Z,place,paint)
    base=site.rec
    base.update(stone_platform=[FLAG_X,FLAG_Z,8.69,3.48],poles=3,historic_pine=list(PINE),
                evidence="814528380 @ 00:16 and 00:21 / 39456868193 @ 00:02 and 00:19 / aerial 13")
    # Three rows, with a paved through lane in front of the flags. Keep
    # a direct walking route from the top landing to each side of the mast.
    for x,z,num,used,offset in [
            (HX-11.32,47.31,9,[0,1,3,6,7],2.658),
            (HX+32.58,47.31,9,[1,3,5,7],2.658),
            (HX-6.08,53.23,11,[2,4,8],2.648),
            (HX+32.56,53.23,11,[0,4,6],2.648),
            (STAIR_X+42.04,71.96,12,[2,4,8,10],2.723),
            (STAIR_X-8.62,71.96,14,[4,7,9,10,12],2.723)]:
        site.bays(x,z,num,pi/2,used,offset)
    # A pair of clear spaces behind each wing and two outer parked cars.
    for side in (-1,1):
        for x in [HX+side*45.,HX+side*48.3]:
            site.bays(x,37.18,1,pi/2,{0},2.75)
    paint(ISLAND.buffer(.27),9)
    paint(ISLAND,0)
    site.report()
    for j,(a,b)in enumerate(zip(ISLAND.exterior.coords,list(ISLAND.exterior.coords)[1:])):
        # Upright stones and low metal guard, interrupted only by the joints.
        x,z=a;y,v=b
        length=np.hypot(y-x,v-z)
        angle=np.arctan2(v-z,y-x)
        centre=np.add(a,b)*.5
        site.part(*centre,.074,length+.011,.194,.181,'adae9e',angle)
        for h in (.175,.321):
            beam(site.q(x,z,h),site.q(y,v,h),.016,'37474d',5)
        n=max(1,round(length/.17))
        for k in range(n):
            u,w=np.add(a,np.subtract(b,a)*k/n)
            beam(site.q(u,w,.10),site.q(u,w,.37),.0113,'384348',4)
        solid(*site.q(*centre,.092),length+.07,.32,.208,angle)
    # A small black sign is visible at the back of the island. Its legend is
    # not readable; it is intentionally left unlettered.
    for side in [-1,1]:
        beam(site.q(HX+side*.584,47.11,0),site.q(HX+side*.584,47.11,1.33),.037,'363938')
    site.part(HX,47.11,1.37,1.86,.6,.11,'242e31')
    # Four shallow stone courses with a pale cut edge and three bronze sockets.
    for j in range(4):
        width,depth=8.69-j*.53,3.48-j*.44
        h=j*.144
        site.part(FLAG_X,FLAG_Z,h+.057,width,.162,depth,'626767')
        site.part(FLAG_X,FLAG_Z,h+.139,width+.033,.034,depth+.045,'92958d')
    solid(*site.q(FLAG_X,FLAG_Z,.267),8.69,.576,3.48)
    for j in (-1,0,1):
        px=FLAG_X+j*2.294
        top=15.69 if j==0 else 14.104
        site.part(px,FLAG_Z,1.,.704,.951,.704,'383732',block=True)
        site.part(px,FLAG_Z,1.456,.725,.069,.731,'776957')
        a,b=site.q(px,FLAG_Z,1.41),site.q(px,FLAG_Z,top)
        frame(a,b,.144,.067,'dbdcd6',10,0)
        cyl(*site.q(px,FLAG_Z,top),.116,.191,'bc9850',9,.078)
        beam(site.q(px+.135,FLAG_Z,top-.11),site.q(px+.181,FLAG_Z,2.18),.011,'a8aa9d',4)
        solid(*site.q(px,FLAG_Z,top/2),.294,top,.294)
    # Do not scatter new generic lawn trees in the parking aisles.
    for side in [-1,1]:
        points=[(HX+side*u,z)for u,z in [(22.,20.94),(50.,20.8),(51.,27.55),(45.,32.8),
                         (38.,34.25),(28.,34.26),(20.25,29.94),(17.36,25.88)]]
        bed=Polygon(points).buffer(1.42).buffer(-.32)
        paint(bed.buffer(.27),9);paint(bed,0)
        for t in np.arange(.27,bed.exterior.length,.79):
            x,z=bed.exterior.interpolate(t).coords[0]
            place('bush',x,z,rng.uniform(.947,1.426),rng.random()*pi)
        for j in range(36):
            u=side*rng.uniform(19.4,48.69)
            v=rng.uniform(22.43,33.715)
            if bed.contains(Point(HX+u,v)):place('bush',HX+u,v,rng.uniform(.86,1.94),rng.random()*pi)
        for a,z,s in [(22.45,24.7,.64),(26.41,29.56,.836),(31.,25.73,1.144),
                      (36.31,28.56,1.234),(40.84,25.28,.889),(45.68,28.93,.873)]:
            place('pine',HX+side*a,z,s,rng.random()*pi)
        for j in range(5):
            u=HX+side*(35.72+.32*j)
            z=45.635+2.418*j
            site.part(u,z,.315,1.14,.769,1.14,'704737')
            site.part(u,z,.706,1.22,.103,1.22,'985a42')
            # The trimmed shrubs are in pots, well above grade.
            solid(*site.q(u,z,.534),1.201,1.397,1.192)
            place('bush',u,z,1.28,rng.uniform(0,pi))
        # The two pale flanking groves are visible in autumn in #13.
        for j in range(10):
            a=57.46+(j%2)*5.8+2.37*cos(j)
            z=45.+(j//2)*5.6+rng.uniform(-.61,.61)
            u=HX+side*a
            if side<0 and u< -53 and z>61:continue
            if side>0 and u>63 and z>61:continue
            # Keep this grove outside the revised drive and the two turns.
            from geo import roads
            if any(roads[rid].distance(Point(u,z))<4.28 for rid in
                   (110496029,135176930,657768280,657768281)):
                continue
            paint(Point(u,z).buffer(1.22),0)
            place('tree',u,z,rng.uniform(.92,1.27),rng.random()*pi)
    # A low spreading tree next to the three masts, not an upright conifer.
    old=node('flag-pine','松海园 · 旗台旁的松树',*PINE,'landmark')
    def stem(points,radius):
        for j,(a,b) in enumerate(zip(points,points[1:])):
            frame(a,b,radius[j],radius[j+1],'604f3e' if j else '88826c',9,0)
    stem([(0,-.13,0),(-.088,.64,.014),(.034,1.542,-.19),(-.14,2.377,-.26),(.14,3.461,-.42),(.43,4.387,-.33),(.42,4.94,-.27)],
         [.334,.245,.19,.16,.134,.094,.058])
    solid(0,1.91,0,.395,4.171,.408)
    crown=[]
    for k,(x,z,y,radius)in enumerate([(-2.317,.37,2.37,1.94),(-.42,1.11,3.206,1.481),(2.04,.46,3.58,1.112),
                    (3.27,-.57,4.615,1.52),(-1.119,-1.488,4.721,1.791),(.317,-.333,5.39,2.337),
                    (1.091,1.54,4.831,1.817),(-2.276,-.612,3.645,1.439),(.617,-2.44,3.778,1.746)]):
        start=(.143 if k>2 else .03,y-1.092,-.288)
        mid=(x*.62,y-.57,z*.71)
        end=(x,y-.19,z)
        stem([start,mid,end],[.122,.086,.045])
        for j in range(7):
            a=j*2.399
            reach=radius*np.sqrt(j/8.)*.778
            position=(x+cos(a)*reach,y+(.98-j/8)*.386,z+sin(a)*reach)
            beam(end,position,.037,'574638',5)
            crown.append([*position,radius*(.38+.11*rng.random()),rng.random()*pi*2])
    old['boughs']=crown
