"""West-side academic and ancillary buildings. Local X east, +Z south.

The 2025 municipal plan and the measured facade rhythms constrain B/B18.
The relative position of the low block, the curved stair hall, the western
approach and the rear notch matter more than treating the 2012 OSM outline
as a full-height extrusion. Keep the two blocks independently editable.
B31 is a provisional perimeter mass; no unobserved use or name is asserted.
"""
from math import sin,cos,pi
from shapely.geometry import LineString,Point,Polygon,box as rect
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from geo import B,names
from architecture import body,layer,sides,doors,stair,parapet,local,box,quad,tri,solid,beam,cyl,ground,sign,WHITE,TRIM,STONE,METAL,GLASS
from frontage5 import Skin
from east_wings import opening,datum,ring
from quarters_detail import pipe,register,condenser
from open_stairs import Landing

HALL=174337191
ANNEX=174337192
EDGE=287735628
LANE=423328452
IDS={HALL,ANNEX,EDGE,LANE}
# B17: angle and relative offsets are from the repair drawing, lower right
# at source (705, 3675), width 285 px. Match the map to the oblique views
# of both ends instead of transporting the dorm district's small plan bias.
X0,Z0=-179.03,-31.178
S=-.00621
C=(1.-S*S)**.5
def plan(u,v):
    return (X0+C*u+S*v,Z0+S*u-C*v)
def shape(points):return orient(Polygon([plan(u,v)for u,v in points]),1)
SPAN=47.29
DEPTH=17.377
WEST=-15.521
BACK=32.842
LOW=7.484
TOP=15.836
ENTRANCE=3.704
EAST=7.602
COVE=-3.681
def arc(t):
    # Tangent at the straight south end. The municipal overprint shows
    # the outer return radius changing into a straight west jamb.
    return COVE-7.302*sin(t*pi/2.),3.549*(1.-cos(t*pi/2.))
ABOVE=shape([(0.,DEPTH),(SPAN,DEPTH),(SPAN,0.),(0.,0.)])
LOWER=shape([(WEST,BACK),(EAST,BACK),(EAST,DEPTH),(SPAN,DEPTH),(SPAN,0.)]
            +[arc(t/18.)for t in range(19)]+[(WEST,3.549)])
SMALL=shape([(30.78,41.07),(47.073,41.07),(47.073,24.657),(34.131,24.657),
             (34.131,28.703),(37.274,28.703),(37.274,35.251),(30.78,35.251)])
def apply():
    B[HALL]=LOWER
    B[ANNEX]=SMALL
    names[ANNEX]='B 楼后 · 东侧矮房'
    names[EDGE]='西南边界 · 场边小楼'
    names[LANE]='学子路 · 柳苑前小楼'
    assert LOWER.is_valid and SMALL.is_valid and LOWER.buffer(.00002).covers(ABOVE)
    assert LOWER.distance(SMALL)>6.7

# Existing campus glazing, cream stone and roof materials.
WALL='e8e2d7'
RIB='f4f1e9'
BELT='d1cdc2'
EDGE_TILE='898b8b'
ROOF='938c7f'
PLINTH='97918a'
BRONZE='60605c'
LIP='78818b'
BLUE='668697'
COLOUR='b2514a'

def side(o,a,b,j):
    f=Skin(o,0,[plan(*a),plan(*b)])
    f.j=j
    return f

def course(f,start,stop,y,h,depth,c,q):
    f.slab((start+stop)*.5,y,stop-start,h,depth,c,q,12)

def long_wall(o,f,detail):
    # Snow MOV 11: thirteen bays. The end pairs have a short projecting
    # cill and the two western bays are one continuous stair return.
    front=f.j==2
    step=f.length/13.
    if not detail:
        course(f,.0,f.length,-.742,1.847,.143,PLINTH,.064)
        course(f,-.089,f.length+.089,.277,.191,.247,BELT,.113)
        parapet(f,TOP,WHITE,.013,.52)
        course(f,-.057,f.length+.057,TOP-.184,.39,.373,RIB,.104)
        for k in range(14):
            u=step*k
            h=TOP+.705 if k not in (0,13)else TOP+.554
            # Thin paired reveals and the taller uprights visible at 13.
            f.slab(u,h*.5,.31,h,.424,RIB,.183,17)
            f.slab(u,h+.012,.386,.108,.463,BELT,.187,12)
        if front:
            for p in (1,12):
                u=p*step
                f.slab(u,8.918,step*2-.027,.438,.728,RIB,.223,17)
                f.slab(u,9.207,step*2-.006,.143,.754,BELT,.217,12)
        else:
            # The low west return covers the first two bays only up to
            # the mid-level roof; do not put ground windows through it.
            for k in range(1,13):
                f.panel(k*step,10.946,.047,9.723,'bdb7aa',.404,12)
    if detail:
        for k in [2,11]:
            u=(13-k if front else k)*step
            pipe(f,u,.271 if front or u>EAST else LOW,TOP,.512)
    for j in range(13):
        u=step*(j+.5)
        index=12-j if front else j
        end=index in (0,1,11,12)
        for r in range(4):
            if (front and index<2 and r==0)or(not front and index<2 and r<2):continue
            y=2.007+3.864*r
            d=.46 if front and end and r==2 else .323
            span=step*(.688 if end else .651)
            opening(f,u,y,span,2.231,detail,d,3,16,TRIM,True)
            if detail:
                f.panel(u,y-1.537,step-.331,.018,'b8b7ae',.079,12)
                if ((front and (index,r) in ((5,1),(6,1),(7,1),(8,2)))or
                        (not front and (index,r) in ((3,1),(5,2),(9,2)))):
                    condenser(f,u+.391,y-1.595,.124)
    if not detail:
        # Roof edge over the west pair, not an additional floor.
        a=12*step if front else step
        f.slab(a,TOP+.392,step*2,.784,.291,RIB,.042,17)
        if front:
            f.slab(a,TOP+.298,2*step,.623,DEPTH,'888b8a',-DEPTH*.5,12)
            f.slab(a-step,TOP+.472,.186,.921,DEPTH,RIB,-DEPTH*.5,17)
            f.slab(a-step,TOP+.956,.262,.116,DEPTH,EDGE_TILE,-DEPTH*.5,12)
            x,y,z=f.pt(a,TOP+.799,.235)
            for s in (-1,1):
                beam((x,y+.674,z),f.pt(a+s*step,TOP+.802,.231),.107,RIB,6)
                tri((x,y+.666,z),f.pt(a+s*step,TOP+.778,.206),f.pt(a,TOP+.724,.206),RIB,17)
    return 13

def gable(f,detail):
    east=f.j==1
    start=.204 if east else LOW
    if not detail:
        parapet(f,TOP,RIB,.013,.534)
        course(f,-.068,f.length+.061,TOP-.161,.296,.393,RIB,.127)
        if east:
            course(f,-.063,f.length+.061,-.686,1.872,.146,PLINTH,.055)
            course(f,-.061,f.length+.062,.268,.206,.327,BELT,.113)
        else:
            course(f,-.091,f.length+.062,TOP+.392,.791,.233,RIB,.062)
    if detail:pipe(f,.661,start+.15,TOP,.31)
    # Aerials 09 and 13 resolve the otherwise blank east end, with one
    # narrow vertical stack. Avoid generic classroom windows here.
    for row in (range(4) if east else [2,3]):
        opening(f,.501*f.length,row*3.861+1.99,.936,2.152,detail,.284,1)
    return 1

def glass_corner(o,detail):
    # The curved return has a continuous clerestory over four pane rows.
    # Chord strips lie outside the simplified collision prism.
    edges=[plan(*arc(j/18.))for j in range(19)]
    if not detail:
        for j in range(18):
            f=Skin(o,j,edges)
            for y,h,c,q in [(-.292,1.804,PLINTH,.136),(.621,.168,TRIM,.199),
                             (6.494,1.963,RIB,.106),(LOW+.14,.318,BELT,.125)]:
                f.slab(f.c,y,f.length+.089,h,.242,c,q,17)
            for k in range(4):
                f.pane(f.c,1.323+k*1.192,f.length+.036,1.21,.156,
                       GLASS[(j//2+k)%len(GLASS)],37)
            if j%2==0:f.slab(.0,3.06,.074,4.865,.169,BRONZE,.218,12)
    else:
        for j in range(18):
            f=Skin(o,j,edges)
            for k in range(5):f.slab(f.c,.726+k*1.19,f.length+.058,.056,.136,METAL,.222,12)
            f.slab(f.c,LOW+.317,f.length+.062,.072,.398,EDGE_TILE,.115,12)
    return 9

def low_wing(o,detail,rec=None):
    limits=[((WEST,BACK),(EAST,BACK)),((EAST,BACK),(EAST,DEPTH)),
            ((COVE,.0),(.0,.0)),((WEST,3.549),(WEST,BACK)),
            ((COVE-7.302,3.549),(WEST,3.549))]
    for j,(a,b)in enumerate(limits):
        if j==2:a,b=b,a
        f=side(o,a,b,j+10)
        n=(6,4,1,6,1)[j]
        if not detail:
            parapet(f,LOW,WHITE,.015,.389)
            course(f,-.052,f.length+.069,-.464,1.596,.194,PLINTH,.083)
            course(f,-.061,f.length+.071,LOW-.396,.478,.273,RIB,.11)
        if j in (2,4):
            opening(f,f.c,2.276,min(2.685,f.length-.634),2.201,detail,.341,3,37)
            if not detail:register(f,f.c,5.264,min(2.617,f.length-.846),.881,.206)
        else:
            step=(f.length-.954)/n
            for k in range(n):
                u=.477+step*(k+.5)
                if j==3 and k in (2,3):
                    # The survey marks an outside step line on this side,
                    # not a second identified main entrance.
                    opening(f,u,3.426,step*.77,4.09,detail,.347,3,37)
                    continue
                for r in range(2):
                    opening(f,u,2.211+3.31*r,min(2.38,step*.664),1.904,detail,.326,2,16)
            if detail:
                pipe(f,f.length-.648,.237,LOW,.324)
                for u in (.378,f.length-.317):
                    f.slab(u,3.802,.234,6.958,.312,TRIM,.134,17)
        if detail:rec['walls'].append(f.j);rec['bays'].append(n)
    return glass_corner(o,detail)

def entry(o):
    f=side(o,(SPAN,0.),(0.,0.),2)
    a=Landing(o,f)
    u=SPAN-ENTRANCE
    foot_distance=5.97
    x,z=a.world(u,foot_distance)
    toe=a.grade(u,foot_distance)+.011
    landing=a.grade(u,.013)+.281
    stair(o,x,z,7.999,1.514,landing-toe,3,f.angle,'bdb5a8',foot_distance-1.501,toe)
    f.slab(u,landing+1.916,6.707,4.223,.724,'46545b',.39,17)
    doors(f,u,landing+.017,5.524,3.278,6,.932)
    solid(*f.pt(u,landing+1.801,.667),6.571,4.174,.63,f.angle)
    for s in (-1.,1.):
        v=u+s*3.493
        f.slab(v,landing+1.995,.357,4.209,.864,TRIM,.337,17)
        f.slab(u+s*3.234,landing+1.857,.363,3.728,.421,RIB,3.883,17)
        solid(*f.pt(u+s*3.234,landing+1.809,3.895),.381,3.839,.455,f.angle)
        f.slab(u+s*3.234,landing+.207,.536,.492,.561,STONE,3.89,12)
        f.slab(u+s*3.234,landing+3.55,.576,.149,.612,TRIM,3.89,12)
    # Chamfered canopy, filled soffit and fascia. A plate is visible here
    # but the lettering is unreadable. Do not guess the inscription.
    rim=[(-7.799,.0),(-7.799,1.536),(-4.222,4.518),(4.222,4.518),(7.461,1.462),(7.461,.0)]
    low=landing+3.619
    for i,p in enumerate(rim):
        v,q=p;t,r=rim[i-1]
        def pt(u1,d,y):return f.pt(u+u1,y,d)
        for base,cap,col in [(low,low+.128,BELT),(low+.128,low+1.057,RIB),(low+1.057,low+1.166,LIP)]:
            quad(pt(t,r,base),pt(t,r,cap),pt(v,q,cap),pt(v,q,base),col,12)
        tri(pt(.0,1.81,low),pt(t,r,low),pt(v,q,low),RIB,17)
        tri(pt(.0,1.81,low+1.168),pt(v,q,low+1.168),pt(t,r,low+1.168),'83888b',12)
        beam(pt(t,r,low+1.179),pt(v,q,low+1.179),.068,TRIM,5)
    for k in (-2,-1,0,1):
        f.slab(u+(k+.5)*1.633,low-.043,.185,.061,.229,'f1e5c7',2.216,22)
    # A small identification plate uses only the mapped letter.
    f.slab(u-3.077,landing+2.137,.53,.531,.124,BRONZE,.977,12)
    sign('B',*f.pt(u-3.077,landing+2.128,1.054),.344,TRIM,f.angle+pi)
    o['entrances']=[dict(pos=a.world(u,0.),normal=[f.dz,-f.dx],wall=2,family='B covered lobby',
                         confirmed=False,source='snow recording 11 s + two school flights')]
    # The long west platform is divided into short flights because the
    # terrain rises across the frontage. They share a level upper edge.
    fw=side(o,(WEST,3.549),(WEST,BACK),13)
    west=Landing(o,fw)
    w=19.482
    top=west.grade(23.81,.26)+.313
    for k in range(4):
        p=4.654+(k+.5)*w/4
        x,z=west.world(p,3.627)
        h0=west.grade(p,3.627)+.001
        stair(o,x,z,w/4+.004,1.851,top-h0,5,fw.angle,'bcb3a4',1.775,h0)
    o['west_flight']=[west.world(4.654,3.627),west.world(4.654+w,3.627)]

def hall(o,detail):
    rec=layer(o,'B 楼 · 两端成对窗洞、弧形玻璃间与矮翼')if detail else None
    for f in ring(o,ABOVE):
        n=long_wall(o,f,detail)if f.j in (0,2)else gable(f,detail)
        if detail:
            rec['walls'].append(f.j)
            rec['bays'].append(n)
    n=low_wing(o,detail,rec)
    if detail:
        rec['walls'].append(20);rec['bays'].append(n)
        return rec
    entry(o)
    for u,v in [(-12.776,15.214),(-11.134,13.47),(-4.,29.43)]:
        x,z=plan(u,v)
        box(*local(o,x,LOW+.417,z),1.065,.932,1.414,BELT,12)
        register(side(o,(0.,v-.721),(-15.54,v-.721),24),-u,LOW+.483,.892,.711,.0)
    for u,v in [(23.776,12.327),(25.817,8.114),(39.6,3.842)]:
        x,z=plan(u,v)
        cyl(*local(o,x,TOP+.337,z),.122,.714,EDGE_TILE,9,kind=12)
        cyl(*local(o,x,TOP+.722,z),.178,.105,STONE,9,kind=12)
    return o

def quiet_door(o,f,u,width,depth):
    """A replaceable low threshold where only an approach is known."""
    a=Landing(o,f)
    y=a.grade(u,.1)
    f.slab(u,y+1.437,width+.286,3.165,.317,'767971',.147,12)
    doors(f,u,y+.088,width,2.727,2,.355)
    solid(*f.pt(u,y+1.4,.217),width+.301,3.022,.438,f.angle)
    for s in (-1,1):
        f.slab(u+s*(width*.5+.134),y+1.493,.166,3.164,.521,RIB,.186,17)
    f.slab(u,y+3.218,width+.891,.244,depth,BELT,depth*.5,12)
    f.slab(u,y+3.354,width+1.02,.095,depth+.11,EDGE_TILE,depth*.5,12)
    o['entrances']=[dict(pos=a.world(u,.0),normal=[f.dz,-f.dx],wall=f.j,
                         family='provisional',confirmed=False,source='approach side estimated')]

def rear_cover(o):
    # A blue strip is visible beyond B in both the 2026 video and aerial
    # 09. The C-shape is clear in the repair drawing, the exact roof
    # edge is not. Keep this canopy open beneath its western extension.
    f=side(o,(8.941,46.19),(47.153,46.19),11)
    n=7;bay=f.length/n
    h=4.918
    w=8.781
    # Shallow two-fall sheet roof with a centre seam.
    for k in range(n):
        for s in (-1.,1.):
            def point(j,r):
                return f.pt(bay*(k+j),h+.328*(1-r),-w*.5+r*s*w*.5)
            a,b,c,d=point(0,0.),point(1,0.),point(1,1.),point(0,1.)
            upper=(a,b,c,d)if s>0 else(d,c,b,a)
            lower=[(q[0],q[1]-.067,q[2])for q in upper]
            quad(*upper,BLUE,12)
            quad(*lower[::-1],METAL,12)
            for edge in [1,2,3]:
                quad(upper[edge-1],lower[edge-1],lower[edge],upper[edge],LIP,12)
            for j in range(4):
                beam(point(j*.25,.0),point(j*.25,1.),.027,LIP,4)
            if k==0 or k==n-1:beam(point(1 if k else 0,0.),point(1 if k else 0,1.),.079,LIP,5)
    for k in range(n+1):
        u=k*bay+(.13 if k<n else -.17)
        for d in (.362,w-.442):
            # The north edge stands on the pavement. On the south edge,
            # the last few seats rest on the annex roof.
            on_roof=k>=4 and d>w*.5
            y0=o['cap_y']-.061 if on_roof else Landing(o,f).grade(u,-d)-.21
            f.slab(u,(h+y0)*.5,.158,h-y0,.158,METAL,-d,12)
            f.slab(u,y0+.201,.328,.473,.329,STONE,-d,12)
            solid(*f.pt(u,(h+y0)*.5,-d),.182,h-y0,.182,f.angle)
        f.slab(u,h-.158,.133,.274,w,METAL,-w*.5,12)
    for d in (.0,-w):
        f.slab(f.c,h-.126,f.length+.179,.297,.18,EDGE_TILE,d,12)
        f.slab(f.c,h-.291,f.length+.036,.078,.211,TRIM,d,12)

def annex(o,detail):
    if detail:rec=layer(o,'B 楼后 · 内退折墙、金属檐和百叶')
    for f in sides(o):
        j=f.j;w=f.length;h=f.h
        datum(f,h,detail,.228,.314)
        if j==7:
            if not detail:quiet_door(o,f,f.c,2.219,1.148)
            n=1
        elif j in (3,4,5,6):
            if not detail:register(f,f.c,2.826,min(1.881,w*.586),.839,.226)
            n=1
        else:
            n=round(w/4.46)
            for k in range(n):
                u=(k+.5)*w/n
                if j==0:
                    if not detail:register(f,u,2.679,1.572,.756,.207)
                else:opening(f,u,2.166,min(w/n*.611,2.731),1.665,detail,.261,3)
            if detail:pipe(f,w-.558,.387,h,.329)
        if detail:rec['walls'].append(j);rec['bays'].append(n)
    if detail:return rec
    rear_cover(o)
    return o

def southwest(o,detail):
    # B31 has no unambiguous photograph. Keep the mapped footprint,
    # provide a low replaceable wing with its access on the campus side.
    if detail:rec=layer(o,'西南边界 · 暂拟的院侧入口、通风窗和檐口')
    for f in sides(o):
        j=f.j;w=f.length;h=f.h
        datum(f,h,detail,.39,.591,True,WALL)
        n=(7,4,7,4)[j]
        step=(w-.83)/n
        for k in range(n):
            u=.415+(k+.5)*step
            if j==2 and k==3:
                if not detail:
                    quiet_door(o,f,u,2.824,1.941)
                    for s in (-1.,1.):
                        f.slab(u+s*1.99,3.799,.512,7.637,.493,WHITE,.206,17)
                opening(f,u,5.923,2.596,2.58,detail,.339,3,37)
            elif j in (1,3) and k in (0,n-1):
                if not detail:
                    register(f,u,2.814,1.546,.824,.212)
                    register(f,u,6.153,1.546,.824,.212)
            else:
                for r in range(2):
                    if j==0:opening(f,u,2.717+3.479*r,2.722,1.04,detail,.261,3)
                    else:opening(f,u,2.237+3.489*r,2.452,1.798,detail,.311,3)
        if detail:
            for u in (.423,w-.435):pipe(f,u,.537,h,.274)
            rec['bays'].append(n);rec['walls'].append(j)
        else:
            course(f,-.066,w+.066,3.932,.233,.405,STONE,.15)
            if j in (0,2):
                for u in (w*.201,w*.8):
                    f.slab(u,h+.265,4.482,.576,1.987,BELT,-3.733,12)
                    f.slab(u,h+.589,4.637,.118,2.107,EDGE_TILE,-3.733,12)
    return rec if detail else o

def lane(o,detail):
    # Low two-storey frontage below the tall apartment block and separate
    # little tilted caps (223.60 s and 007.5 s), not four repeated floors.
    if detail:rec=layer(o,'柳苑前 · 小红檐、窄洞与后场侧棚')
    for f in sides(o):
        j=f.j;w=f.length;h=f.h
        datum(f,h,detail,.344,.133)
        n=(7,6,9,6)[j]
        step=(w-1.036)/n
        for k in range(n):
            u=.518+(k+.5)*step
            if j==2:
                opening(f,u,5.181,1.193,1.609,detail,.266,2)
                if k==n-2:
                    if not detail:quiet_door(o,f,u,2.223,1.26)
                else:opening(f,u,1.717,1.633,1.721,detail,.283,2,37)
                if k in (0,n-2) and not detail:
                    # Sloped hood returning over the side cheeks.
                    for s in (-1.,1.):
                        a,b,c,d=[f.pt(u+x,y,t)for x,y,t in
                            [(-1.283,6.79,.101),(1.283,6.79,.101),(1.61,6.193,1.241),(-1.61,6.193,1.241)]]
                        quad(*((a,b,c,d)if s<0 else(d,c,b,a)),COLOUR,17)
                        tri(f.pt(u+s*1.276,6.811,.105),f.pt(u+s*1.608,6.186,1.244),f.pt(u+s*1.279,6.168,.07),COLOUR,17)
                    f.slab(u,6.169,3.321,.117,.241,'994b4d',1.174,12)
            elif j==1:
                # The east face is close to the service road. No shoulder
                # widening or guessed gates on this elevation.
                if not detail:register(f,u,2.821,1.267,.629,.192)
                opening(f,u,5.215,1.342,1.418,detail,.271,2)
            else:
                for r in range(2):opening(f,u,1.864+3.41*r,2.106,1.652,detail,.263,2)
        if not detail:
            course(f,-.047,w+.047,3.473,.126,.316,BELT,.133)
            if j==3:
                # Glazed return on the side of the parking apron. Its
                # length is inferred, keep the space under the canopy open.
                span=10.197
                c=span*.5+.21
                f.slab(c,3.597,span,.137,4.281,'7e938d',2.036,12)
                for v in (0.,4.15):
                    f.slab(c,3.473,span+.041,.146,.112,EDGE_TILE,v,12)
                for e in range(5):
                    u=.289+e*2.495
                    f.slab(u,3.441,.135,.169,4.19,METAL,2.057,12)
                    if e%2==0:
                        f.slab(u,1.542,.127,3.811,.127,METAL,4.048,12)
                        solid(*f.pt(u,1.533,4.048),.151,3.821,.148,f.angle)
        else:
            for u in (.436,w-.449):pipe(f,u,.203,h,.242)
            rec['bays'].append(n);rec['walls'].append(j)
    return rec if detail else o

FACADES={HALL:hall,ANNEX:annex,LANE:lane,EDGE:southwest}
LEVELS={
    HALL:(4,TOP,'repair 2025 + campus aerial 09, 2022 50.54 s, winter recording 11 s'),
    ANNEX:(1,4.164,'C-shaped plan from repair sheet, overhead strip glimpsed on two flights'),
    LANE:(2,6.836,'223.6 s and admissions flight 7.5 s; return and entrance estimated'),
    EDGE:(2,7.653,'map footprint only, provisional two-level mass')}
def build(i):
    n,h,source=LEVELS[i]
    o=body(i,h,n,source,WALL if i in (HALL,LANE)else 'd5d4cc',ROOF,
           (LOW,ABOVE)if i==HALL else None)
    o['fidelity']='registered frame, unmeasured bays'if i==HALL else 'provisional: '+source
    return FACADES[i](o,False)
def detail(o):return FACADES[int(o['id'])](o,True)

def grounds(ways,paint,place):
    from north_sites import Site
    road=unary_union([line.buffer(w*.5+.076)for w,line in ways if w>=6.])
    def patch(p,k):
        if isinstance(p,list):p=shape(p)
        assert p.is_valid
        paint(p.difference(road),k)
    site=Site('west_teaching_court','B 楼 · 侧梯、前坪与北侧短巷',X0,-27.,place,paint)
    site.rec['category']='academic_entry'
    # Broad apron in front of B, continuous with the west stepped side.
    patch([(-21.1,-5.51),(10.73,-5.51),(8.52,.63),(-13.49,4.891),
           (-13.89,30.53),(-21.099,30.51)],15)
    patch([(-1.67,-1.11),(9.266,-1.24),(11.146,-12.842),(-2.673,-13.318)],17)
    patch([(8.021,.632),(48.011,.626),(48.021,-3.786),(9.241,-3.301)],17)
    patch([(7.49,17.289),(48.036,17.317),(48.818,22.69),(50.311,26.4),
           (49.22,46.618),(7.17,46.59)],14)
    patch([(47.23,17.512),(51.911,16.416),(55.8,16.877),(55.94,22.082),(47.24,23.809)],15)
    # Green perimeter and round shrubs align with the winter image.
    for j in range(10):
        u=12.141+3.502*j
        x,z=plan(u,-2.184)
        patch(Point(x,z).buffer(.787),0)
        place('bush',x,z,1.002+.17*cos(j*2.11),j*.792)
    for j in range(6):
        x,z=plan(-1.273-j*3.412,-6.677)
        patch(Point(x,z).buffer(.846),0)
        place('bush',x,z,1.112+.186*sin(3.321*j),j*.271)
    for j in range(7):
        x,z=plan(-21.947,-3.896+j*3.024)
        patch(Point(x,z).buffer(.798),0)
        place('bush',x,z,1.174+.136*cos(j*2.91),j*1.863)
    site.bays(-202.142,-60.344,3,0.,{0,2},2.682)
    site.report()
    # Use independent paving on low wings. No new street is opened through
    # the boundary at the western end.
    patch(Polygon([(-364.,-1.016),(-357.3,-1.016),(-357.523,10.784),(-339.,11.845),
                  (-338.86,16.277),(-363.826,15.682)]),17)
    patch(rect(-512.817,245.808,-506.319,257.7),17)
    patch(LineString([(-509.917,251.671),(-504.247,251.98),(-496.674,256.636)]).buffer(1.107),17)

def prune(instances):
    # Preserve trees outside the aprons. Remove stray lamps that the
    # old anonymous footprints allowed in the newly modelled west stairs.
    def blocked(x,z):
        return ((-199.62<x< -191.23 and -62.7<z< -34.86)
            or (-182.7<x< -168.33 and -31.743<z< -18.91)
            or (-170.42<x< -130.61 and -77.72<z< -48.36)
            or (-512.31<x< -506.48 and 245.819<z<257.51)
            or (-363.806<x< -351.47 and -1.255<z<16.797)
            or (-271.12<x< -246.42 and 36.5<z<48.32)
            or (-177.066<x< -157.143 and 33.<z<49.053))
    # Preserve the street trees, with the two either side of G's central
    # crossing instead of a trunk straight in the middle of the walk.
    for p in instances.get('tree',()):
        x,_,z,s,a=p
        if -175.92<x< -158.16 and 56.9<z<61.3:
            p[0]=-176.691 if x< -166.98 else -156.582
            p[1]=ground(p[0],z);p[3]=min(.818,s)
        elif -200.<x< -127. and -22.76<z< -19.52:
            p[3]=min(s,.758+.073*cos(x*.44))
    # The pollard sits in a grass bed below B. Retain the bed with the
    # existing round shrubs, without a mature canopy over the portico.
    for p in instances.get('blossom',()):
        if -169.<p[0]< -162. and -29.55<p[2]< -24.146:
            p[0]=-162.102;p[1]=ground(p[0],p[2]);p[3]=.665
    for kind in ['tree','pine','willow','goldleaf','blossom','lamp','gardenlamp','avenue_light','bench']:
        if kind in instances:instances[kind]=[v for v in instances[kind] if not blocked(v[0],v[2])]
