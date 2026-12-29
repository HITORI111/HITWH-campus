"""Main building, north facade and hillside public route.

The duplicate vertical levels are deliberate. Roof/underside/guard belong to
H; the bank and road remain city terrain. Plate 13 and 21.9–23.8 s of the
additional layout reference help identify topology. Details retain this
project's own hall, glazing, paving and balustrade section.
"""
from math import *
import numpy as np
import rear_grade as rg
from rear_grade import AXIS,WIDTH,HALF,DECK,LAND,ROAD,ROAD_Y,FOOT,PLATFORM,PARK,BASE_TOP,BASE_RUN,FLIGHT,PLAZA,STAIR,WEST,EAST
from buildkit import node,box,solid,beam,quad,tri,cyl,ground
from shapely.geometry import Point,LineString,Polygon,box as rect
from shapely.ops import unary_union
from architecture import Skin,panes,doors,stair
from hall import CREAM,WHITE,GLASS,IVORY,TRIM
import landmarks as lm
from random import Random
H0=9.2
PAVING='bdb5a9'
POST='e5e1d5'
SLATE='605f5d'
BASE='7f7b72'
STONE='9b9082'
GASKET='40515b'
BROWN='865037'
METAL='56636a'
WEST_END=WEST+.804
EAST_END=EAST-.804
LOW=DECK-H0
FOAM='f5f1e6'
SOUTH=-47.087
def _upper_wall(o):
    from hall import window
    # The body stops at z=-47. Each pane uses the existing H window,
    # except for the landing opening and overhead fanlight.
    f=Skin(dict(o,roofline=22.64,cap_y=22.64),0,[(-2.,-47.),(21.,-47.)])
    h=LAND-H0
    # The clearer winter-facing frames (47.9 and 50.6) reveal a row
    # of five lights below four long blind piers and a shallow pediment.
    # Retain the street-level openings, hidden by the bridge in that view.
    for j in range(7):
        x=(j-3)*(22.42/7)+11.5
        for r in range(2):
            window(f.pt,x,1.998,2.134+3.62*r,2.015,GLASS[(2*j+3*r)%len(GLASS)],.106,.181,False)
    for x in [.63,22.37]:
        f.slab(x,11.319,.742,22.616,.852,WHITE,.369,17)
        f.slab(x,LOW-.199,.958,.493,.871,FOAM,.477,17)
    for k in range(5):
        x=11.5+(k-2)*4.423
        # Unperforated panels above each window, framed with white returns.
        # The five fields above the short windows are solid in the
        # 47.9 / 50.6 s sweep. Keep them blind. A recessed central field,
        # two arrises and the shadow of the upper trim show the depth.
        f.slab(x,18.194,3.673,6.934,.146,'d7d7cd',.038,17)
        for side in (-1,1):
            f.slab(x+side*1.652,18.338,.151,6.731,.167,WHITE,.159,17)
            f.slab(x+side*1.539,18.338,.049,6.71,.092,'b9b9ae',.163,12)
        for y,col,width,rise,depth in [(14.791,TRIM,3.703,.107,.377),
                                      (14.917,WHITE,3.559,.162,.46),
                                      (21.484,'aaa99d',3.641,.129,.335),
                                      (21.627,IVORY,3.729,.163,.491)]:
            f.slab(x,y,width,rise,depth,col,.169,12)
        for j in range(1,6):
            f.slab(x,14.94+j*1.082,3.093,.016,.023,'bdbcb2',.122,12)
        window(f.pt,x,1.989,h+5.169,2.157,GLASS[(k*2)%len(GLASS)],.187,.212,False)
        if k in (1,3):
            window(f.pt,x,1.991,h+1.474,2.311,GLASS[(k+1)%len(GLASS)],.136,.172,False)
        if k>0:
            v=x-2.211
            f.slab(v,17.073,.815,10.795,.933,WHITE,.445,17)
            f.slab(v,17.123,.417,10.312,.996,FOAM,.536,17)
            for dx in (-.246,.246):
                f.slab(v+dx,17.079,.041,9.571,.113,'b8b7af',.923,12)
            for y,width in ((12.388,.904),(21.472,.951)):
                f.slab(v,y,width,.104,.997,'acaca4',.514,12)
            for y,w in [(11.768,1.17),(12.054,1.041),(21.747,1.069),(22.,1.171)]:
                f.slab(v,y,w,.229,1.014,TRIM,.556,17)
    for y,w,t,depth,clr in [(LOW-.224,23.117,.26,.641,WHITE),(11.616,16.314,.291,.819,WHITE),
                 (21.955,17.791,.323,1.045,IVORY),(22.454,23.167,.416,1.053,WHITE),
                 (22.816,18.594,.387,1.196,FOAM),(23.036,18.824,.139,1.35,TRIM)]:
        f.slab(11.5,y,w,t,depth,clr,depth*.388,17)
    for q in (.932,-.156):
        tri(f.pt(20.852,23.084,q),f.pt(2.148,23.084,q),f.pt(11.5,24.488,q),CREAM,17)
    for s in (-1.,1.):
        a=11.5+s*9.528
        quad(f.pt(a,23.122,-.264),f.pt(11.5,24.53,-.264),f.pt(11.5,24.53,1.222),f.pt(a,23.122,1.222),STONE,12)
        for y,r in [(23.124,.104),(23.003,.052)]:
            beam(f.pt(a,y,1.221),f.pt(11.5,y+1.398,1.221),r,WHITE,6)
    # Continue the H cornice under both sloping edges.
    for j in range(22):
        f.slab(2.724+.837*j,22.209,.38,.232,.417,IVORY,.933,17)
    for s in (-1.,1.):
        beam(f.pt(11.5+s*8.257,23.22,1.003),f.pt(11.5,24.386,1.003),.059,'a3967a',6)
    # The upstairs portal is small and centred. Model the separate hood,
    # arched light and reveals instead of a curtain-wall entrance.
    f.slab(11.5,h+1.602,3.571,3.493,.315,'677271',.201,12)
    doors(f,11.5,h+.036,2.966,2.644,4,.517)
    from hall import fan
    fan(f.pt,11.5,h+2.669,1.527,.664,.518,'284345')
    for s in (-1,1):
        x=11.5+s*1.802
        f.slab(x,h+1.62,.39,3.773,.741,WHITE,.388,17)
        f.slab(x,h+.263,.49,.646,.899,STONE,.463,12)
        f.slab(x,h+3.091,.53,.217,.93,WHITE,.495,17)
    f.slab(11.5,h+3.552,4.213,.18,1.347,IVORY,.582,17)
    f.slab(11.5,h+3.703,4.427,.154,1.494,TRIM,.647,12)
    for k in (-1,0,1):f.slab(11.5+k*1.388,h+3.441,.198,.059,.258,'ffedcd',1.056,22)
    o['north_entry']={'visible_bays':5,'pilasters':4,'position':[AXIS,LAND,-47.437]}
    # On the flanks: a cornice, trim returned around the end, pipe and
    # vertical false joint at the corners visible in the low fly-through.
    for s in (-1.,1.):
        xx=.5+s*11.5
        box(xx,10.82,-46.115,.721,22.566,1.722,CREAM,17)
        for y in (1.01,LOW,14.934,22.44):
            box(xx, y,-46.228,.88,.228,2.11,WHITE,17)
        for z in [-38.649,-16.621]:
            beam((xx+s*.397,.123,z),(xx+s*.397,22.496,z),.072,'aaa99f',7)
            for y in range(6):
                box(xx+s*.397,1.002+y*3.686,z,.212,.096,.21,'8e9387',12)
        for w in [4.826,10.746]:
            x=.5+w*s
            box(x,h+2.633,-47.303,.085,5.437,.128,'a39784',12)
    solid(.5,h+1.813,-47.376,7.448,3.735,.568)
def _furniture(side,k,z):
    x=.54+side*(HALF-1.116)
    # Layout agrees with the alternate view: alternating slatted seats and
    # pairs of framed panels along both parapets. No invented posters.
    if k%2:
        for s in (-1,1):
            b=z+s*.933
            box(x,LOW+.301,b,.543,.161,.176,METAL,12)
            for j in [-1,1]:
                box(x+j*.201,LOW+.214,b,.08,.428,.079,GASKET,12)
            beam((x+side*.197,LOW+.37,b),(x+side*.352,LOW+.948,b),.039,METAL,6)
        for j in range(5):box(x+(j-2)*.119,LOW+.487,z,.107,.069,2.288,BROWN,17)
        for j in range(3):box(x+side*(.261+j*.034),LOW+.635+.123*j,z,.079,.093,2.288,BROWN,17)
        solid(x,LOW+.478,z,.761,.969,2.314)
    else:
        x+=side*.12
        for s in (-1.,1.):
            for p in [-1.,1.]:
                cyl(x,LOW+.681,z+s*.659+p*.528,.039,1.377,METAL,6)
            box(x,LOW+1.124,z+s*.659,.139,.922,1.312,GASKET,12)
            box(x-side*.08,LOW+1.124,z+s*.659,.033,.794,1.181,'5e7e8a',19)
            for k1 in (-1,0,1):
                box(x-side*.109,LOW+1.097,z+s*.659+k1*.35,.027,.499,.26,'b5c8be',12)
            box(x,LOW+1.642,z+s*.659,.318,.054,1.397,SLATE,12)
        solid(x,LOW+.796,z,.289,1.613,2.638)
def _rail(side):
    x=.54+side*(HALF-.20)
    a,b=-68.747,-47.311
    n=7
    step=(b-a)/n
    for y,d,w,c in ((.117,.228,.406,'ccc5b7'),(.296,.115,.322,POST),(.998,.166,.302,POST),(1.113,.12,.409,WHITE)):
        box(x,LOW+y,(a+b)/2,w,d,b-a+.18,c,17)
    for k in range(n+1):
        z=a+step*k
        box(x,LOW+.637,z,.413,1.292,.41,POST,17)
        box(x,LOW+1.243,z,.568,.143,.528,WHITE,12)
        for j in range(8):
            if k==n:break
            v=z+.21+(step-.42)*(j+.5)/8
            cyl(x,LOW+.492,v,.086,.408,POST,7,.056,17)
            cyl(x,LOW+.824,v,.056,.28,WHITE,7,.099,17)
    solid(x,LOW+.644,(a+b)/2,.439,1.307,b-a+.245)
    for j in range(5):
        _furniture(side,j,-50.753-j*3.662)
def _underside(o):
    # The bridge plate is carried by transverse and longitudinal beams.
    # Underneath the road remains at the main ground-level 9.2 m datum.
    block_top=LOW-.738
    col_z=(-48.97,-59.682)
    for z in col_z:
        box(.54,block_top-.224,z,WIDTH+.058,.548,.826,'b5b2a6',12)
        for k in range(4):
            x=WEST_END+(EAST_END-WEST_END)*k/3.-9.
            box(x,.215,z,1.069,.43,1.069,SLATE,12)
            box(x,.451,z,.982,.126,.982,POST,12)
            lm._order(x,z,.463,block_top-.482,.357,WHITE)
            solid(x,block_top*.5,z,.761,block_top,.761)
    for ix in range(4):
        x=WEST_END+(EAST_END-WEST_END)*ix/3.-9.
        box(x,block_top-.161,-54.385,.536,.421,14.718,'c3bdb3',12)
    for z in (-52.59,-56.129):
        box(.54,block_top-.154,z,WIDTH,.314,.441,'c5bfb6',12)
    for ix in range(3):
        x=WEST_END+(EAST_END-WEST_END)*(ix+.5)/3.-9.
        for z in (-50.791,-54.41,-58.057):
            box(x,block_top-.054,z,4.135,.14,2.864,'d4c7ad',17)
            box(x,block_top-.167,z,1.568,.091,.477,'646a65',12)
            box(x,block_top-.217,z,1.468,.048,.391,'ffe5b7',22)
    for side in (-1,1):
        x=.54+side*(HALF-.024)
        for dy,w,d,h,tone in [(-.471,.238,14.636,.409,'c3baac'),(-.161,.391,14.688,.214,WHITE),(-.687,.351,14.341,.122,POST)]:
            box(x,LOW+dy,-54.451,w,h,d,tone,17)
    o['rear_link']['column_lines']=list(col_z)
    o['rear_link']['bays']=3
    o['rear_link']['clearance']=block_top-.548
def bridge(o):
    assert abs(o['pos'][1]-H0)<.002 and o['pos'][0]==9.
    o.update(overpass=True,rear_link=dict(source='field account + layout plate 13 / additional video 22-24 s',
        width=WIDTH,street=ROAD,street_y=ROAD_Y,deck=DECK,landing=LAND,west=WEST,east=EAST,
        steps=[5,4],through=True,step_estimate=True))
    _upper_wall(o)
    _underside(o)
    a,b=PLAZA,SOUTH
    box(.54,LOW-.405,(a+b)*.5,WIDTH,.662,b-a,'b7b2a8',12)
    # Top overlap for the soft ground at the high end.
    solid(.54,LOW-.408,(a+b)*.5,WIDTH,.691,b-a)
    start=len(o['verts'])
    box(.54,LOW-.063,(a+b)*.5,WIDTH-.034,.137,b-a+.029,PAVING,36)
    # Paving joints and two broad coping strips follow the bridge rotation.
    for j in range(1,12):
        box(.54+(j/12-.5)*WIDTH,LOW+.009,(a+b)/2,.014,.005,b-a,'99968e',12)
    for z in np.linspace(a+.126,b-.12,18):
        box(.54,LOW+.009,z,WIDTH-.166,.005,.014,'968f83',12)
    for s in (-1,1):box(.54+s*6.004,LOW+.011,(a+b)/2,.169,.021,b-a-.185,'a9a398',12)
    o.setdefault('tread_faces',[]).append([start,len(o['verts'])])
    o.setdefault('walk_surfaces',[]).append(dict(center=[AXIS,(a+b)/2],span=[WIDTH,b-a+.069],
        y=DECK,yaw=0,slope=0))
    stair(o,AXIS,FLIGHT,9.488,BASE_RUN,LAND-DECK,5,0.,'c3bcb2',1.65,LOW)
    stair(o,AXIS,PLAZA,WIDTH-.47,STAIR,PARK-DECK,4,pi,'b7ada0',.79,LOW)
    for side in (-1.,1.):
        _rail(side)
        x=.54+side*4.661
        box(x,LOW+.33,-49.228,.288,.714,3.71,POST,17)
        solid(x,LOW+.32,-49.228,.343,.834,3.791)
        p0=(x,LOW+.938,FLIGHT)
        p1=(x,LAND-H0+.939,BASE_TOP)
        p2=(x,LAND-H0+.939,-47.778)
        for a1,b1 in ((p0,p1),(p1,p2)):beam(a1,b1,.037,METAL,7)
        for x0,y0,z0 in (p0,p1,p2):cyl(x0,y0-.478,z0,.034,.949,METAL,6)


def site(place,paint):
    obj=node('rear-bank','主楼北坡 · 驳岸与桥下路',AXIS,ROAD,'landmark')
    y0=obj['pos'][1]
    def at(x,y,z):return (x-AXIS,y-y0,z-ROAD)
    # The stonework faces the low street. Abutment wings are stepped into
    # the grassy hillside rather than extended across the access paths.
    palette=('917e6b','82776a','a29382','8d8579','726b62','9b9081','b4a490')
    rng=Random(5639)
    def edge(u):
        f=min(1.,max(.0,(abs(u)-HALF)/7.94))
        return .276+(LOW-1.012)*(1.-f*f*(3.-2*f))
    # Interpolate a continuous coping over both shoulders rather than
    # building a stack of rectangular blocks along the sloping edge.
    def rel(x):return edge(x-AXIS)+.163
    def face(x,h,front):return at(x,y0+h,FOOT+front)
    for i in range(116):
        a=AXIS-18.+36.*i/116
        b=a+36./116
        ha,hb=rel(a),rel(b)
        d=FOOT-.373
        def strip(f0,dy0,f1,dy1,c):
            quad(face(a,ha+dy0,f0),face(b,hb+dy0,f0),face(b,hb+dy1,f1),face(a,ha+dy1,f1),c,12)
        # Backing and a shallow shadow reveal below the capstone.
        quad(face(a,-.25,.385),face(b,-.25,.385),face(b,hb,.385),face(a,ha,.385),'726b63',12)
        strip(.476,-.219,.476,-.157,'71685c')
        strip(.537,-.157,.537,.003,'c6b7a9')
        strip(.537,.003,-1.087,.003,'c7bcb2')
        strip(-1.087,.003,-1.087,-.145,'aea18f')
        strip(.476,-.157,.537,-.157,'988f81')
        if i%5==0:beam(face(a,ha+.006,-1.087),face(a,ha+.006,.537),.009,'776d60',4)
        usual=(ha+hb)*.5
        solid(*at((a+b)*.5,y0+usual*.5-.155,d),b-a+.005,usual+.279,1.599)
    for j in range(26):
        u=AXIS-18.-(j%3)*.579
        low=j*.266-.09
        high=low+.254
        while u<AXIS+17.999:
            v=min(AXIS+18.,u+rng.choice((1.41,1.679,1.187,1.842,1.244,.789)))
            a=max(u,AXIS-18.);b=v-.014
            if b>a+.018 and rel((a+b)*.5)>low:
                col=rng.choice(('938b81','938d86','aca298','908881','938980','918b88','aaa59a','8a837b','a59c93'))
                d=.411+rng.random()*.021
                # Resolve the curved break with smaller faces only near the turn.
                n=6 if abs(rel(a)-rel(b))>.21 else 1
                for k in range(n):
                    p,q=a+(b-a)*k/n,a+(b-a)*(k+1)/n
                    l,r=min(high,rel(p)-.196),min(high,rel(q)-.196)
                    if max(l,r)<=low:continue
                    quad(face(p,low,d),face(q,low,d),face(q,max(low,r),d),face(p,max(low,l),d),col,12)
                if high<min(rel(a),rel(b))-.19:
                    quad(face(a,high,.386),face(a,high,d),face(b,high,d),face(b,high,.386),'c0b6aa',12)
            u=v
    for s in (-1.,1.):
        # Retain the two cheeks where the elevated terrain meets the top.
        x=AXIS+s*(HALF+.063)
        for k in range(11):
            z=FOOT-.514-k*.659
            high=DECK-.194
            base=min(ground(x+s*1.68,z),ground(x+s*1.68,z+.385))-.14
            if high-base>.08:
                box(*at(x,(base+high)/2,z),.347,high-base,.68,'938577',12)
                solid(*at(x,(base+high)/2,z),.344,high-base,.702)
        for k in range(19):
            x=AXIS+s*(17.836+k*1.443)
            # Keep the eastern climbing lane open.
            if s>0 and x>39:continue
            z=FOOT-.215-.327*sin(.33*k)
            y=ground(x,z)
            box(*at(x,y+.206,z),1.448,.611,.45,'a89f8c',12)
            box(*at(x,y+.513,z),1.486,.101,.531,'d1c6ad',12)
            solid(*at(x,y+.222,z),1.487,.632,.46)
            if k%5==1:place('tree',x,z-1.746,.839,k)
        for k in range(4):
            x=AXIS+s*(9.635+k*1.76)
            z=-63.619-k*1.468
            place('bush',x,z,.827,k*.83)
    # Low street curbs. No collider outside the pillar bases in the car lane.
    for s in [-1.,1.]:
        z=ROAD+s*3.574
        for j in range(44):
            x=-23.476+1.112*j
            box(*at(x,ground(x,z)+.012,z),1.108,.077,.147,'d0c8b3',12)
    # Globe lights at the tunnel mouths, arranged outside the road envelope.
    for x in (WEST-1.42,EAST+1.419):
        z=ROAD-4.407
        y=ground(x,z)
        cyl(*at(x,y+1.659,z),.071,3.324,GASKET,8)
        cyl(*at(x,y+.337,z),.143,.795,GASKET,8,.102)
        solid(*at(x,y+1.669,z),.213,3.398,.214)
        for s in (-1.,1.):
            beam(at(x,y+2.861,z),at(x+s*.399,y+3.169,z),.04,GASKET,5)
            cyl(*at(x+s*.399,y+3.197,z),.137,.121,GASKET,8)
            cyl(*at(x+s*.399,y+3.328,z),.171,.203,'fff2c0',12,.231,2)
            cyl(*at(x+s*.399,y+3.509,z),.232,.196,'fff2c0',12,.081,2)
    # The model's two small garden paths diverge outside the balustrades.
    # A low hedge on the slope side and flowering trees set back from them.
    for u in (-6.483,-3.01,3.33,6.337):
        place('bush',AXIS+u,-81.2-abs(u)*1.123,.899,u)
    for k,(x,z,v) in enumerate([(2.,-78.82,.845),(3.132,-87.144,.808),(33.8,-77.4,.927),(44.19,-83.36,1.043),
         (24.1,-81.9,.876),(18.79,-102.787,.884),(29.642,-102.325,.904),(46.34,-98.45,.972),
         (57.4,-88.75,.941),(58.96,-74.19,.913),(38.111,-110.92,.825),(26.39,-116.072,1.027)]):
        place('blossom',x,z,v,1.67*k)
    # Walkway furniture lives in the garden, not on the through route.
    for x in (2.129,5.916):place('bench',x,-104.458,1.09,0)
    obj.update(category='link_site',retaining_edge=FOOT,lower_y=ROAD_Y,upper_y=PARK)
    return obj

def prune(instances):
    # The boardwalk over the roadway must be clear of default orchard
    # placement on both levels, also where the two green shoulders meet.
    free=unary_union([rect(WEST-.882,PLATFORM-.374,EAST+.882,-46.915),
        rect(-31.,-58.79,38.312,-49.41),
        rg.SLOPE.buffer(1.741),LineString(rg.PATH).buffer(2.788),
        LineString([(-60.,ROAD),(33.,ROAD)]).buffer(3.81)])
    for key in ('tree','goldleaf','blossom','pine','bush','willow','lamp','gardenlamp','avenue_light','bench'):
        if key not in instances:continue
        instances[key]=[v for v in instances[key] if not free.contains(Point(v[0],v[2]))
            and not (key=='pine' and -8.2<v[0]<60.7 and -105.53<v[2]<-57.06)
            and not (key in ('tree','willow') and 21<v[0]<59 and -99.<v[2]<-65. and int(v[0]*10)%3)
            and not (key=='avenue_light' and -1.64<v[0]<22.336 and -62<v[2]<-46)]
