"""Uphill test apron and adjacent small soccer pitch.

The raceway tag is on an AREA, not a centreline. Preserve the flat surface,
with a removable student formula-style demonstrator and a movable cone course.
See docs/seagarden.md for the distinction between footage and reconstruction.
"""
from math import atan2, ceil, cos, hypot, pi, sin, tau

from shapely.geometry import Polygon
from buildkit import beam, box, cyl, ground, node, quad, solid, tri
from geo import pts

ASPHALT, PAVERS = 14, 3
SURFACE = Polygon(pts(1262432765))
PITCH = Polygon(pts(657768309))
X, Z = SURFACE.centroid.coords[0]
ANGLE = -.164
U, V = cos(ANGLE), sin(ANGLE)
CAR = (18., 21.4)
RADIUS = 11.55


def coord(u,v):
    return X+U*u-V*v, Z+V*u+U*v


def _turn(obj,a):
    c,s=cos(a),sin(a)
    for i,(x,y,z,nx,ny,nz,*attrs) in enumerate(obj['verts']):
        obj['verts'][i]=(x*c-z*s,y,x*s+z*c,nx*c-nz*s,ny,nx*s+nz*c,*attrs)
    for q in obj['solids']:
        q[0],q[2]=c*q[0]-s*q[2],s*q[0]+c*q[2]
        q[6]+=a


def _car():
    """Original single-seater with open suspension, wings and exposed slicks."""
    o=node("racecar","方程式练习车",*coord(*CAR),"landmark")
    carbon,blue,cobalt,gold,alloy="20262c","173b8b","2455b4","f6c340","8697ab"
    def body(sections,finish):
        # Each station gives z, half-width and the floor and crown heights.
        for j,(z,w,lo,hi) in enumerate(sections):
            ring=[(w*a,lo+(hi-lo)*b,z) for a,b in
                  [(0,1),(-.72,.96),(-1,.67),(-.91,.23),(-.58,0),
                   (.58,0),(.91,.23),(1,.67),(.72,.96)]]
            if j:
                for k in range(len(ring)):
                    quad(last[k-1],last[k],ring[k],ring[k-1],finish if k not in (3,4,6,7) else blue)
            if j in (0,len(sections)-1):
                for k in range(1,len(ring)-1):
                    tri(ring[0],ring[k if j else k+1],ring[k+1 if j else k],finish)
            last=ring
    box(0,.084,0,1.18,.048,1.44,carbon)
    body([(-1.46,.091,.142,.222),(-1.30,.128,.143,.328),(-.86,.197,.152,.48),
          (-.49,.29,.12,.611),(-.31,.296,.104,.617),(-.201,.301,.107,.546)],cobalt)
    body([(.392,.319,.119,.704),(.61,.282,.173,.714),(.91,.185,.24,.565),
          (1.09,.117,.31,.483)],blue)
    # Seat, high head-rest, red harness, compact steering wheel.
    box(0,.192,.122,.44,.137,.619,"24252a")
    beam((0,.19,.217),(0,.691,.41),.119,carbon,8)
    box(0,.727,.39,.229,.16,.1,"161721")
    for s in (-1,1):
        beam((s*.094,.651,.352),(s*.139,.258,.127),.028,"bc3039",5)
        beam((s*.23,.154,.371),(s*.132,.965,.409),.024,carbon)
        beam((s*.12,.96,.402),(s*.192,.256,.974),.023,carbon)
    beam((-.132,.965,.409),(.132,.965,.409),.024,carbon)
    for j in range(12):
        def hand(k):
            return .15*cos(k*tau/12),.571+.097*sin(k*tau/12),-.144
        beam(hand(j),hand(j+1),.019,"171c23",5)
    box(0,.57,-.148,.129,.071,.053,carbon)
    box(0,.57,-.121,.088,.051,.008,"5ca5bd")
    beam((0,.57,-.145),(0,.43,-.32),.022,carbon)
    # Nose and tail wings, endplates and radiator sidepods.
    for s in (-1,1):
        box(s*.41,.227,.02,.357,.26,1.08,blue)
        box(s*.409,.235,-.522,.293,.198,.024,"132333")
        for j in range(5):
            box(s*.408,.16+j*.038,-.538,.288,.011,.014,"46546b")
        beam((s*.27,.479,-.243),(s*.3,.344,.136),.056,cobalt)
        beam((s*.3,.344,.136),(s*.288,.612,.42),.06,cobalt)
        beam((s*.257,.457,-.244),(s*.42,.607,-.259),.014,carbon)
        box(s*.425,.628,-.261,.124,.062,.071,blue)
        tri((s*.599,.155,-.5),(s*.599,.174,-.28),(s*.599,.329,.495),gold)
        for z,y,w,h,d in [(-1.26,.169,.7,.229,.482),(1.146,.754,.588,.369,.587)]:
            box(s*w,y,z,.033,h,d,carbon)
            box(s*(w+.018),y+h*.31,z-d*.22,.012,.041,d*.39,gold)
        beam((s*.10,.173,-1.29),(s*.28,.103,-1.28),.018,carbon)
        beam((s*.19,.175,.68),(s*.251,.72,1.198),.023,carbon)
    for j in range(3):
        box(0,.091+j*.048,-1.429+.154*j,1.401,.032,.156,blue if j else carbon)
        box(0,.671+j*.098,.98+.18*j,1.177,.044,.196,carbon)
    box(0,.934,1.34,1.19,.038,.075,blue)
    box(0,.371,1.062,.21,.117,.107,"cc3a27")
    # The four tyres are turned profiles, with bronze hubs and suspension links.
    for s in (-1,1):
        for k in (-1,1):
            z=.813*k
            x=s*.649
            def wheel(dx,r,n):
                a=n*tau/24
                return x+s*dx,.258+r*cos(a),z+r*sin(a)
            for j,(dx,r) in enumerate([(-.103,.161),(-.105,.221),(-.081,.252),
                                        (-.047,.258),(.073,.258),(.097,.239),(.106,.195),(.101,.149)]):
                ring=[wheel(dx,r,n) for n in range(24)]
                if j:
                    for n in range(24):
                        quad(last[n-1],last[n],ring[n],ring[n-1],"262a2d" if j in (2,5,6) else "15181c")
                last=ring
            beam((x-.101,.258,z),(x+.101,.258,z),.156,"30394b",18)
            beam((x+.08*s,.258,z),(x+.122*s,.258,z),.053,gold,12)
            for j in range(7):
                beam((x+.109*s,.258,z),wheel(.105,.129,24*j/7),.014,"b58c48",5)
            for y in (.195,.316):
                for d in [-.21,.21]:
                    beam((s*.149,y,z+d),(s*.539,y,z),.015,carbon,5)
            beam((s*.54,.184,z),(s*.166,.484,z),.019,alloy,6)
    solid(0,.36,0,1.48,.78,2.91)
    _turn(o,ANGLE-.57)


def _barrier(a,b,height=2.02):
    """Dark mesh visible between the paved apron and the adjacent pitch."""
    x,z=a
    dx,dz=b[0]-x,b[1]-z
    length=hypot(dx,dz)
    angle=atan2(dz,dx)
    n=ceil(length/3.32)
    def p(s,h):
        u,v=x+s*dx,z+s*dz
        return u-X,ground(u,v)-ground(X,Z)+h,v-Z
    frame="245441"
    wire="365747"
    for i in range(n+1):
        box(*p(i/n,height/2-.043),.078,height+.22,.078,frame)
        if not i:continue
        t0,t1=(i-1)/n,i/n
        for h in [.07,height]:
            beam(p(t0,h),p(t1,h),.029,frame,4)
        for j in range(1,15):
            t=t0+(t1-t0)*j/15
            q=t+.012/length
            quad(p(t,.08),p(q,.08),p(q,height),p(t,height),wire)
        for j in range(1,round(height/.228)):
            h=.07+j*.222
            quad(p(t0,h),p(t0,h+.012),p(t1,h+.012),p(t1,h),wire)
        solid(*p((i-.5)/n,height/2-.08),length/n,height+.26,.095,angle)


def _edge(poly,gaps):
    coords=list(poly.exterior.coords)
    for i,(a,b) in enumerate(zip(coords,coords[1:])):
        if i in gaps:
            gap=gaps[i]
            if gap is None:continue
            center,width=gap
            dx,dz=b[0]-a[0],b[1]-a[1]
            delta=width/(2*hypot(dx,dz))
            def along(s):return a[0]+s*dx,a[1]+s*dz
            _barrier(a,along(center-delta))
            _barrier(along(center+delta),b)
        else:
            _barrier(a,b)


def _course():
    """Removable course. Dark scuffs follow overlapping skidpad arcs, not new roads."""
    o=node("testcones","绕桩练习",X,Z,"landmark")
    for side in (-1,1):
        for j in range(136):
            t=j*tau/136
            def at(k,r):return side*RADIUS+r*cos(k),r*sin(k)
            for line in (-.63,.63):
                # Broken tyre traces seen in the early aerial. No painted racetrack.
                if sin(t*7+line)>-.55:
                    r=RADIUS+line+.146*cos(t*3+side)
                    p,q=at(t,r),at(t+tau/136,r)
                    box((p[0]+q[0])/2,.011,(p[1]+q[1])/2,.553,.016,.114,
                        "918d89" if j%3 else "9b9691",rot=t+pi/2)
        for index in range(20):
            t=index*tau/20
            for inner in [False,True]:
                r=RADIUS+(-2.44 if inner else 2.44)
                x,z=side*RADIUS+r*cos(t),r*sin(t)
                if not inner and abs(x)<3.42:continue
                _cone(x,z,"166ac5" if inner else "e15b29")
    # Paired, temporary cones for a short slalom on the northern straight.
    for j in range(8):
        for side in [-1,1]:
            _cone(-23.8+6.8*j,-20.65+1.32*cos(j*pi)+side*2.65,
                  "166ac5" if side<0 else "e15b29")
    for k in range(7):
        _cone(22+.89*k,23.64,"166ac5" if k%2 else "e15b29")
    _turn(o,ANGLE)


def _cone(x,z,color):
    box(x,.017,z,.31,.049,.31,color)
    for y0,y1,c in [(.032,.206,color),(.206,.289,"edece3"),(.289,.38,color)]:
        cyl(x,(y0+y1)/2,z,.136-y0*.26,y1-y0,c,9,.136-y1*.26)


def _lamps():
    for x in (-32,32):
        for z in [-26,9,26]:
            a,b=coord(x,z)
            a,b=a-X,b-Z
            cyl(a,.39,b,.144,.94,"25528c",8)
            cyl(a,4.43,b,.099,7.2,"d3d3cc",8,r2=.061)
            box(a,7.86,b,.13,.133,1.57,"d5d7db",rot=ANGLE)
            for i in [-1,0,1]:
                box(a,8.04,b+i*.42,.27,.46,.37,"484c52",rot=ANGLE)
                box(a-.147*(1 if x>0 else -1),8.03,b+i*.42,.035,.397,.335,"eee6cb",2,rot=ANGLE)
            solid(a,3.9,b,.29,8,.29)


def _tyres():
    """Low rows of protective tyres at the near corner, clear of the gates."""
    for side in (-1,1):
        for i in range(9):
            x,z=coord(side*(24+i*.67),28.94)
            x,z=x-X,z-Z
            for j in range(2 if i%4 else 1):
                y=.018+j*.209
                for n in range(14):
                    def p(k,h,r):
                        return x+r*cos(k*tau/14),y+h,z+r*sin(k*tau/14)
                    quad(p(n,0,.31),p(n,.191,.31),p(n+1,.191,.31),p(n+1,0,.31),"272a2e")
                    quad(p(n,.191,.31),p(n,.209,.17),p(n+1,.209,.17),p(n+1,.191,.31),"373941")
                    quad(p(n,.209,.17),p(n,.0,.17),p(n+1,.0,.17),p(n+1,.209,.17),"17171a")
            solid(x,.16,z,.57,.39,.6)


def _goals():
    # Existing pitch markings are owned by courts.py.
    node("hillfield","坡顶足球场",X,Z,"landmark")
    for side in [-1,1]:
        x,z=-26.906-X+side*28.92*U,-536.467-Z+side*28.92*V
        def pos(d,h,t):return x+side*d*U-t*V,h,z+side*d*V+t*U
        for edge in (-2.5,2.5):
            beam(pos(0,-.035,edge),pos(0,2.02,edge),.06,"f0eee6")
            beam(pos(0,2.02,edge),pos(1.43,.044,edge),.039,"c6c7c5")
            beam(pos(0,.044,edge),pos(1.43,.044,edge),.039,"e7ebea")
            solid(*pos(0,1.,edge),.13,2.1,.13)
        beam(pos(0,2.02,-2.5),pos(0,2.02,2.5),.06,"f0eee6")
        for j in range(29):
            q=-2.5+j*5/28
            quad(pos(0,2.02,q),pos(0,2.02,q+.017),pos(1.43,.044,q+.017),pos(1.43,.044,q),"efeee2")
        for j in range(1,12):
            d,h=1.43*j/12,2.02-1.976*j/12
            quad(pos(d,h,-2.5),pos(d,h,2.5),pos(d+.011,h-.015,2.5),pos(d+.011,h-.015,-2.5),"efeee2")


def build(place,paint,path_between,*,show_car=True):
    """Fields have their own entrances, no fixtures on the approach routes."""
    paint(SURFACE,ASPHALT)
    path_between([coord(34,0),(20,-491),(29,-492),(31.,-492)],5.74,PAVERS)
    path_between([coord(18,30),(-.25,-450),(-4,-447)],3.4,PAVERS)
    path_between([(3.88,-541.13),(26.8,-545.31)],3.71,PAVERS)
    node("training","赛车训练场",X,Z,"landmark")
    _edge(SURFACE,{1:(.766,5.4),2:(.5,7.5),0:(.38,5.5)})
    _edge(PITCH,{1:None,2:(.5,4.4),0:(.5,4.4)})
    _lamps()
    _tyres()
    _course()
    _goals()
    if show_car:
        _car()
