"""Outdoor athletics stadium. Local X east, Z south, origin at centre spot.

Sources and reconstruction uncertainties are listed in docs/events.md. The
ground mask controls turf/snow response; fine paint is vector geometry to avoid
aliasing the curves to the 25 cm land grid. No moving items in the running lanes.
"""
from math import atan2, ceil, cos, hypot, pi, sin, tau

from shapely.geometry import LineString, Point, Polygon, box as rect
from buildkit import beam, box, cyl, node, quad, sign, solid
from geo import roads

X, Z = -261., 161.
HALF, INNER, LANES, WIDTH = 42., 36.5, 8, 1.22
PAINT, STONE, TRIM = "eee9d7", "dedbd2", "f6f3e6"
STEEL, GATE = "95a1a4", "303d45"
RED, TURF, WALK = 8, 7, 3
HEIGHT = .024


def _segment(p,q,width=.088,col=PAINT,h=HEIGHT):
    """Two-sided linear paint strip. The sports pad is level."""
    x,z=p
    u,v=q
    length=hypot(u-x,v-z)
    a,b=-(v-z)*width/(2*length),(u-x)*width/(2*length)
    quad((x-a,h,z-b),(x+a,h,z+b),(u+a,h,v+b),(u-a,h,v-b),col)


def _arc(x,z,r,a,b,width=.088,col=PAINT,h=HEIGHT):
    count=max(8,ceil(abs(b-a)*max(5,r*.95)))
    def p(dist,t):
        return x+dist*cos(t),h,z+dist*sin(t)
    for j in range(count):
        t=a+(b-a)*j/count
        t1=a+(b-a)*(j+1)/count
        quad(p(r-width/2,t),p(r-width/2,t1),p(r+width/2,t1),p(r+width/2,t),col)


def _track():
    rec=node("stadium_track","八道跑道",X,Z,"landmark")
    rec.update(lanes=LANES, lane_width=WIDTH,inner_radius=INNER,
        width_estimated=True,reference="358853967/218-50 + 39456868193/029")
    for lane in range(LANES+1):
        r=INNER+lane*WIDTH
        _arc(0,-HALF,r,pi,tau)
        _arc(0, HALF,r,0,pi)
        # The west home straight continues tangentially past the curve.
        _segment((-r,-55.),(-r,47.))
        _segment(( r,-HALF),(r,HALF))
    for z in (-55.,45.):
        _segment((-INNER,z),(-INNER-LANES*WIDTH,z),.1)
    for side in (-1,1):
        for z in range(-42,42):
            _segment((side*36.12,z),(side*36.12,z+.45),.085,"593e36")
    for lane in range(LANES):
        r=INNER+WIDTH*(lane+.5)
        # Staggered starts follow the radius of each lane.
        a=pi*lane*WIDTH/r
        def point(t,d):
            return (r+d)*cos(t),HALF+(r+d)*sin(t)
        _segment(point(a,-WIDTH/2),point(a,WIDTH/2),.10)
        for z in range(-35,44,10):
            _segment((-r-.105,z),(-r+.105,z),.067)
        # Numbering read by a runner approaching the common finish on the west.
        digits=("bc","abged","abgcd","fgbc","afgcd","afgecd","abc","abcdefg","abcdfg")
        for s,x,z,w,d in [('a',0,.45,.48,.086),('b',-.20,.225,.086,.45),
                          ('c',-.20,-.225,.086,.45),('d',0,-.45,.48,.086),
                          ('e',.20,-.225,.086,.45),('f',.20,.225,.086,.45),
                          ('g',0,0,.48,.086)]:
            if s in digits[lane]:
                box(-r+x,.016,44+z,w,.018,d,PAINT)


def _field():
    node("stadium_pitch","足球场标线",X,Z,"landmark")
    _segment((-33,0),(33,0),.095)
    _arc(0,0,9.15,0,tau,.095)
    cyl(0,.015,0,.14,.027,PAINT,16)
    for side in (-1,1):
        _segment((side*33,-51),(side*33,51),.095)
        _segment((-33,side*51),(33,side*51),.095)
        for width,depth in ((20.16,16.5),(9.16,5.5)):
            z=(51-depth)*side
            _segment((-width,z),(width,z),.095)
            for k in (-width,width):
                _segment((k,z),(k,51*side),.095)
        a=-side*pi/2
        _arc(0,40*side,9.15,a-.925,a+.925,.095)
        cyl(0,.015,40*side,.13,.027,PAINT,16)
        for x in (-33.,33.):
            a=atan2(-side,-x/33)
            _arc(x,side*51,1,a-pi/4,a+pi/4,.095)
    # Goal node IDs and anchor points are retained for future gameplay code.
    for side in (-1,1):
        z=int(Z+51*side)
        node("goal"+str(z),"球门",X,z,"landmark")
        for x in (-3.66,3.66):
            cyl(x,1.19,0,.068,2.51,TRIM,10)
            solid(x,1.22,0,.15,2.44,.15)
            beam((x,.045,0),(x,.045,2.02*side),.042,TRIM,6)
            beam((x,2.44,0),(x,2.44,side*.77),.042,TRIM,6)
            beam((x,2.44,side*.77),(x,.045,side*2.02),.035,TRIM,6)
        beam((-3.66,2.44,0),(3.66,2.44,0),.069,TRIM)
        for k in range(13):
            y=.055+k*.198
            back=side*(2.02-k*1.25/12)
            quad((-3.66,y,back),(-3.66,y+.013,back),(3.66,y+.013,back),(3.66,y,back),TRIM)
            for x in (-3.66,3.66):
                quad((x,y,0),(x,y+.013,0),(x,y+.013,back),(x,y,back),TRIM)
        for j in range(37):
            x=-3.66+7.31*j/36
            quad((x,.048,2.02*side),(x+.012,.048,2.02*side),
                 (x+.012,2.44,.77*side),(x,2.44,.77*side),TRIM)
            quad((x,2.44,.77*side),(x+.012,2.44,.77*side),
                 (x+.012,2.44,0),(x,2.44,0),TRIM)


def _throwing(paint):
    """Separate the north run-up and the two inset southern sector shapes."""
    node("stadium_throws","投掷区",X,Z,"landmark")
    # The two narrow green sectors visible at 00:08 are set in the red field.
    # Individual apparatus locations are approximations, not a survey.
    for side in (-1,1):
        x=side*12
        base=55.4
        for h in (-1,1):
            _segment((x+h*.32,base+.95),(x+h*4.65,base+14.5),.079)
        outer=[(x+15.2*sin(t*.311/12),base+15.2*cos(t*.311/12)) for t in range(-12,13)]
        patch=[(x-.62,base+2.14),*outer,(x+.62,base+2.14)]
        paint(Polygon([(X+u,Z+v) for u,v in patch]),TURF)
        cyl(x,.012,base,1.095,.021,"b9b5af",40)
        _arc(x,base,1.07,0,tau,.086,TRIM,.036)
        _arc(x,base,1.055,pi/2-.59,pi/2+.59,.14,TRIM,.065)
        for h in [-1,1]:
            _segment((x+h*1.08,base),(x+h*1.79,base),.072)
    # Align the approach with the pitch axis. Stop the markings at the turf.
    for side in (-1,1):
        _segment((side*2,-77.7),(side*2,-54.65),.084)
        _segment((side*2,-54.65),(side*2.66,-54.65),.1)
        _segment((side*2,-54.65),(side*2.43,-53.02),.073)
    _arc(0,-62.39,8,pi/2-.253,pi/2+.253,.095)


def _section(a,b,y,h,d,color,collision=False):
    x,z=a
    u,v=b
    length=hypot(u-x,v-z)+.026
    angle=atan2(v-z,u-x)
    box((x+u)/2,y,(z+v)/2,length,h,d,color,rot=angle)
    if collision:
        solid((x+u)/2,y,(z+v)/2,length,h,d,angle)


def _rail(a,b):
    # The field side in snow frames 33/36/37 has an ivory plinth with three rails.
    _section(a,b,.32,.80,.26,STONE,True)
    _section(a,b,.716,.056,.30,TRIM)
    n=ceil(hypot(a[0]-b[0],a[1]-b[1])/2.3)
    for i in range(n+1):
        s=i/n
        box(a[0]*(1-s)+b[0]*s,1.12,a[1]*(1-s)+b[1]*s,.048,.82,.048,TRIM)
    for y in [.94,1.19,1.46]:
        _section(a,b,y,.044,.045,TRIM)


def _wall(a,b,top=3.47):
    _section(a,b,top/2-.125,top+.25,.32,STONE,True)
    _section(a,b,top,.11,.42,TRIM)
    _section(a,b,.29,.72,.43,"bcbab4")


def _gate(side,west):
    """Twin walk-through portals built into the end stands. Door leaves are open."""
    # Same subdivision as life._stands. Use a chord across three absent sections.
    a=(5.5 if west else 32.5)*pi/38
    ux,uz=sin(a),side*cos(a)
    nx,nz=-cos(a),side*sin(a)
    rot=atan2(uz,ux)
    cx,cz=54.05*nx,side*HALF+54.05*nz
    def at(s,y,t):
        return cx+ux*s+nx*t,y,cz+uz*s+nz*t
    def piece(s,y,t,w,h,d,col,block=False):
        p=at(s,y,t)
        box(*p,w,h,d,col,rot=rot)
        if block:solid(*p,w,h,d,rot)
    piece(0,3.45,0,13.58,.68,1.48,STONE,True)
    piece(0,3.83,0,13.62,.096,1.55,TRIM)
    piece(.68,1.48,0,.37,3.26,1.37,STONE,True)
    for k in (-1,1):
        piece(k*6.03,1.48,0,1.44,3.26,1.42,STONE,True)
        # End cheeks taper down to the front row of seats.
        for j in range(5):
            h=2.91-j*.4
            piece(k*5.87,h*.5-.09,-1.08-j*.82,.39,h+.18,.824,STONE,True)
        beam(at(k*5.87,3.56,-.69),at(k*5.87,1.66,-4.82),.036,TRIM,6)
        for t in range(3):
            piece(k*5.87,2.79-.80*t,-1.08-t*1.64,.052,1.23,.052,TRIM)
        # Fold the dark leaves inward so both openings can be used.
        piece(k*5.18,.64,-1.46,.11,1.32,2.71,GATE,True)
        piece(k*5.18,2.53,-1.46,.094,.09,2.71,GATE)
        for j in range(14):
            piece(k*5.18,1.92,-.17-.20*j,.04,1.24,.038,GATE)
        for t in (-1,1):
            piece(k*3.14,3.4,t*.753,.55,.25,.038,"087d61")
            piece(k*3.14,3.4,t*.777,.28,.052,.025,TRIM)
            piece(k*6.0,.99,t*.717,.45,1.49,.025,"6f7a7e")
    # Two plaques can be read in the supplied snow photos. The association
    # with a particular corner is approximate; keep it in one assignment.
    number={(True,-1):1,(False,-1):2,(False,1):3,(True,1):4}[west,side]
    for t in (-1,1):
        piece(0,3.42,t*.76,1.48,.49,.056,"b8262c")
        sign(f"{number}号门",*at(0,3.42,t*.809),.35,TRIM,rot+(pi if side*t<0 else 0))
    # In the two 2021 frames the entrance roof reaches the outer
    # retaining wall. Carry it out from the original surveyed gate chord.
    first,last=(4,7) if west else (31,34)
    step=1.5*pi/38
    aa,bb=_back(first),_back(last)
    u1,v1=-aa*sin(step),aa*cos(step)-54.05
    u2,v2= bb*sin(step),bb*cos(step)-54.05
    A,B,C,D=(-6.74,0.),(6.74,0.),(u2,v2),(u1,v1)
    slab=(A,B,C,D)
    for h,col in [(4.51,'cbbbad'),(5.12,'c4c1b1')]:
        quad(*(at(s,h,v) for s,v in slab),col,12)
    for j,(a0,b0) in enumerate(zip(slab,slab[1:]+slab[:1])):
        for bottom,top,col in [(4.51,5.10,STONE),(5.10,5.23,TRIM)]:
            quad(at(a0[0],bottom,a0[1]),at(a0[0],top,a0[1]),
                 at(b0[0],top,b0[1]),at(b0[0],bottom,b0[1]),col)
    depth=(v1+v2)*.5
    solid(*at(0.,4.84,depth*.5),14.15,.66,depth,rot)
    piece(0.,4.18,.014,13.58,.81,1.43,STONE,True)
    for s,v in [(u1+.61,v1),(.68,depth),(u2-.61,v2)]:
        piece(s,2.09,v-.17,.385 if s==.68 else 1.39,4.88,.627,STONE,True)
        piece(s,.155,v+.178,.415 if s==.68 else 1.44,.34,.144,'ada89c')
    piece(.68,2.07,0.,.37,4.97,.46,STONE,True)
    for d in (-1,1):piece(d*5.96,2.23,.04,1.25,4.93,1.19,STONE,True)
    return cx,cz,nx,nz


def _perimeter(paint,path):
    node("stadium_wall","体育场围墙与入口",X,Z,"landmark")
    for side in [-1,1]:
        for i in range(38):
            if i in (4,5,6,31,32,33):continue
            def ends(r):
                return [(-r*cos(k*pi/38),side*(HALF+r*sin(k*pi/38))) for k in (i,i+1)]
            _rail(*ends(49.13))
            # White guards on the steps at the centre of the bend.
            if i in (17,20):
                a=(18 if i==17 else 20)*pi/38
                def step(r,h):
                    return -r*cos(a),h,side*(HALF+r*sin(a))
                for j in range(3):
                    a0,h0=49.38+2.14*j,.73+.89*j
                    beam(step(a0,h0),step(a0,h0+.94),.033,TRIM,6)
                for h in (1.68,1.21):
                    beam(step(49.38,h),step(53.66,h+1.78),.033,TRIM,6)
        # The long west stand is deeper and taller than the end banks.
        for x in (-49.13,49.13):
            for z in [0,21]:
                _rail((x,side*(z+1.22)),(x,side*(z+19.78)))
        for west in (True,False):
            cx,cz,nx,nz=_gate(side,west)
            start=(X+cx,Z+cz)
            line=LineString([start,(start[0]+nx*42,start[1]+nz*42)])
            end=min((ln for ln in roads.values() if ln.intersects(line)),
                    key=lambda ln:ln.distance(Point(start)),default=None)
            if end:
                contact=end.intersection(line)
                v=contact.distance(Point(start))
                # Flush rectangle clipped at the actual carriageway edge.
                # An untrimmed circular cap used to paint over the lane.
                end_pt=(start[0]+nx*v,start[1]+nz*v)
                apron=LineString([start,end_pt]).buffer(6.22,cap_style=2)
                paint(apron.difference(end.buffer(3.51)),WALK)
# Reprojection of the two supplied flight frames 03:38.50 and 03:39.50.
# These are estimates relative to the pitch, not construction drawings.
COVER_IN, COVER_OUT, COVER_HALF = 50.36, 72.10, 32.6
EAVE_IN, EAVE_OUT = 18.47, 15.86
FRONT = 49.36
WEST_ROWS, EAST_ROWS = 19, 16
RISER = .414
STEP_RUN = .826
FIRST = 1.02
def row_r(j):return FRONT+(j+.5)*STEP_RUN
def row_h(j):return FIRST+RISER*j
def rear(side):return FRONT+STEP_RUN*(WEST_ROWS if side<0 else EAST_ROWS)+.62
def _edge(r,k,side):
    a=k*pi/38
    return -r*cos(a),side*(HALF+r*sin(a))

def _back(k):
    # Width pinches at each end of the oval. Through the four openings
    # return to the gate instead of putting a wall across the passage.
    c=cos(k*pi/38)
    return 56.1+(rear(-1 if c>0 else 1)-56.1)*abs(c)**4

def _rear_span(i,side,a,b,h):
    # A continuous curved parapet instead of isolated blocks at every row
    # count change. Narrow side windows and dark sill follow the outer wall.
    def top(k):
        return FIRST+RISER*((_back(k)-FRONT)/.862-.5)+1.04
    def point(k,j,y):
        u=(_back(k)+j)
        x,z=_edge(u,k,side)
        return x,y,z
    y0,y1=top(i),top(i+1)
    _section(a,b,((y0+y1)*.5-.6)*.5-.19,(y0+y1)*.5-.22,.31,STONE)
    x,z=(a[0]+b[0])*.5,(a[1]+b[1])*.5
    length=hypot(a[0]-b[0],a[1]-b[1])
    angle=atan2(b[1]-a[1],b[0]-a[0])
    solid(x,h*.5-.24,z,length+.032,h+.56,.33,angle)
    for q,r,s,t,col in [(-.161,0,-.161,-1.33,STONE),(.161,0,.161,-1.33,STONE),
                      (-.205,.016,.205,.016,TRIM),(.205,.016,.205,-.132,TRIM),
                      (-.205,.016,-.205,-.132,TRIM)]:
        quad(point(i,q,y0+r),point(i+1,q,y1+r),point(i+1,s,y1+t),point(i,s,y0+t),col)
    _section(a,b,.123,.496,.384,'aa9e8b')
    def detail(s,y,height,width,d,color,m=0):
        # Offset along the true wall normal for segments with a changing radius.
        u,v=-side*sin(angle),side*cos(angle)
        box(x+u*d+s*cos(angle),y,z+v*d+s*sin(angle),width,height,.055,color,m,angle)
    if i%2==0 and i not in (4,6,20,32):
        detail(0,2.19,1.85,1.39,.169,'eee9de')
        detail(0,2.19,1.66,1.21,.211,'334047',1)
        detail(0,2.19,1.64,.058,.25,'767e7b')
        detail(0,2.47,.065,1.22,.25,'a0a2a0')
        detail(0,1.29,.13,1.56,.262,'cbbfaa')

def _seating_ends():
    for side in (-1,1):
        for i in range(38):
            if i in (4,5,6,31,32,33):continue
            midpoint=_back(i+.5)
            count=max(8,round((midpoint-FRONT)/.862))
            def at(k,f,y):
                x,z=_edge(FRONT+(_back(k)-FRONT)*f,k,side)
                return x,y,z
            blue=i>=20
            for j in range(count):
                a,b=j/count,(j+1)/count
                lower=FIRST+RISER*(j-1) if j else -.17
                h=FIRST+RISER*j
                def strip(f,g,hh,dh,tone):
                    quad(at(i,f,hh),at(i,g,dh),at(i+1,g,dh),at(i+1,f,hh),tone)
                strip(a,a,lower,h,'b0a799')
                strip(a,b,h,h,'e4dfd1')
                if i not in (18,19):
                    tint=('2479b3','388bb5')[j%2] if blue else ('cc2950','c22d58')[j%2]
                    strip(a+.14/count,a+.14/count,h,h+.093,tint)
                    strip(a+.14/count,b-.055/count,h+.093,h+.093,tint)
                    strip(b-.13/count,b-.088/count,h+.093,h+.305,tint)
                if i in (0,3,7,17,20,30,34,37):
                    k=i if i in (0,7,20,34) else i+1
                    quad(at(k,a,-.2),at(k,b,-.2),at(k,b,h),at(k,a,h),STONE)
            h=row_h(count-1)
            # Three stepped collision volumes cover each seating wedge.
            for m in range(3):
                f=(m+.5)/3.
                k=i+.5
                radius=FRONT+(midpoint-FRONT)*f
                x,z=_edge(radius,k,side)
                elev=FIRST+(h-FIRST)*((m+1)/3)
                solid(x,elev*.5,z,radius*pi/38+.14,elev,(midpoint-FRONT)/3.+.073,side*(pi/2-k*pi/38))
            a,b=_edge(_back(i),i,side),_edge(_back(i+1),i+1,side)
            _rear_span(i,side,a,b,h+1.105)
            # Retaining cheeks either side of all four existing gate chords.
            if i in (3,7,30,34):
                k=i+1 if i in (3,30) else i
                _wall(_edge(54.31,k,side),_edge(_back(k),k,side),h+.85)

def _long_bank(side):
    rows=WEST_ROWS if side<0 else EAST_ROWS
    dark='81152c' if side<0 else '1b526e'
    for j in range(rows):
        x=side*row_r(j)
        h=row_h(j)
        box(x,h/2-.38,0,STEP_RUN+.003,h+.76,2*HALF,'dfdacb' if j%2 else 'd5d2c8')
        solid(x,h/2-.14,0,STEP_RUN+.012,h+.28,2*HALF)
        for z in (-31.5,-10.5,10.5,31.5):
            # Four blocks with three intermediate stair flights.
            tone=('e7ab1f' if abs(z)>22 else 'cf2241') if side<0 else ('ca2b53' if abs(z)>22 else '1686b9')
            # The old 16 cm slab buried a seated person's feet in the
            # next row. Raise the seat pan above the supporting tread.
            box(x+side*.093,h+.182,z,.178,.364,18.61,'616771')
            box(x+side*.051,h+.367,z,.496,.071,18.61,tone)
            box(x+.306*side,h+.534,z,.072,.341,18.61,tone)
            box(x-.194*side,h+.351,z,.038,.048,18.65,dark)
            # Thin vertical reveals between seats, no full mesh per seat.
            for k in range(1,34):
                zz=z-9.3+18.6*k/34.
                a=x-.192*side
                b=x+.266*side
                y=h+.404
                quad((a,y,zz),(b,y,zz),(b,y,zz+.021),(a,y,zz+.021),dark)
                quad((b,y,zz),(b,h+.704,zz),(b,h+.704,zz+.021),(b,y,zz+.021),dark)
        for z in (-21,0,21):
            box(x-side*.527,h-RISER*.69,z,STEP_RUN*.495,.246,2.365,'d8cfc2')
            box(x-side*.718,h-RISER*.4,z,.025,.047,2.37,'f5ede0')
    back=rear(side)
    end=row_h(rows-1)
    box(side*(back-.255),end/2-.21,0,.584,end+.42,84,'c3c0af')
    _wall((side*back,-HALF),(side*back,HALF),end+1.11)
    for j in range(13):
        t=-42+7*j
        box(side*(back+.176),end*.42,t,.354,end*1.09, .338,'cfcaba')
    # Recessed dark strip windows and alternating bays on the street side.
    for j in range(12):
        z=-42+j*7
        if j in (2,9):
            box(side*(back+.169),1.82,z+3.5,.036,3.55,5.44,'384752')
            for offset in (1.4,3.5,5.6):box(side*(back+.23),1.82,z+offset,.09,3.55,.054,STEEL)
        for k in range(5):
            zz=z+.9+1.301*k
            box(side*(back+.174),end-.87,zz,.052,1.58,1.26,'30414d',1)
            box(side*(back+.227),end-.983,zz,.059,.061,1.27,STEEL)
        box(side*(back+.32),end-1.72,z+3.5,.37,.112,6.8,TRIM)
    for z in (-21.,0.,21.):
        for d in (-1.,1.):
            for k in range(0,rows,3):
                xx=side*row_r(k)
                beam((xx,row_h(k),z+d*1.084),(xx,row_h(k)+.908,z+d*1.084),.038,STEEL,5)
            beam((side*row_r(0),row_h(0)+.908,z+d*1.084),
                 (side*row_r(rows-1),end+.908,z+d*1.084),.052,STEEL,6)

def _roof():
    # Full tubular triangular trusses, pitched rain-screen, ridge seams,
    # lower chords, mast heads and the band of glass above the back row.
    span=COVER_OUT-COVER_IN
    def sy(q):return EAVE_IN+(EAVE_OUT-EAVE_IN)*q+.63*sin(pi*q)
    def p(q,z,off=0):return -COVER_IN-q*span,sy(q)+off,z
    for j in range(16):
        a,b=j/16,(j+1)/16
        quad(p(a,-COVER_HALF),p(b,-COVER_HALF),p(b,COVER_HALF),p(a,COVER_HALF),
             ('428fb8','448db8','438fb7','468ebe')[j%4])
        quad(p(a,-COVER_HALF,-.17),p(a,COVER_HALF,-.17),p(b,COVER_HALF,-.17),p(b,-COVER_HALF,-.17),'697989')
        for s in (-COVER_HALF,COVER_HALF):
            quad(p(a,s),p(b,s),p(b,s,-.23),p(a,s,-.23),TRIM)
        solid(-COVER_IN-(a+b)*span*.5,sy((a+b)*.5)-.195,0,span/16+.026,.42,2*COVER_HALF)
    for j in range(25):
        q=j/24.
        box(*p(q,0,.013),.086,.044,2*COVER_HALF,'5599bd')
    for q in (0.,1.):
        box(*p(q,0,-.183),.168,.39,2*COVER_HALF,'b1d3dc')
    for j in range(9):
        z=(j-4)*8.033
        for x in (-63.81,-66.05):
            box(x,6.491,z,.578,13.311,.627,STONE)
            solid(x,6.491,z,.578,13.311,.627)
        box(-65.,12.62,z,3.18,.565,.727,TRIM)
        def top(k):return p(k/12,z,-.255)
        def base(k):return p(k/12,z,-.61-3.16*(1-abs(k-8)/max(8 if k<8 else 4,1)))
        for k in range(12):
            beam(top(k),top(k+1),.101,TRIM,7)
            beam(base(k),base(k+1),.11,STEEL,7)
            beam(top(k),base(k+1),.065,TRIM,6)
            beam(base(k),top(k),.061,TRIM,6)
            if k%2==0 and j<8:
                x,h,_=top(k)
                box(x,h-.062,z+4.0165,.142,.151,8.033,'b1c0c6')
        for k in (6,8,10):beam((-65.,12.65,z),top(k),.121,TRIM,7)
        for k in (0,12):beam(base(k),top(k),.08,STEEL,6)
    for k in range(16):
        z=(k-7.5)*4.0165
        box(-65.763,11.019,z,.316,2.02,3.923,'405866',1)
        box(-65.59,10.444,z,.136,.078,4.,TRIM)
        box(-65.598,10.91,z,.138,2.17,.09,TRIM)
        solid(-65.763,11.019,z,.316,2.16,4.017)
    box(-65.86,9.964,0,.735,.28,64.,TRIM)
    box(-65.86,12.178,0,.735,.36,64.,TRIM)

def stands():
    rec=node("stands","体育场看台",X,Z,"landmark")
    rec.update(banks=[WEST_ROWS,EAST_ROWS],eaves=[EAVE_IN,EAVE_OUT],
               canopy=[COVER_IN,COVER_OUT,COVER_HALF],estimated=True)
    _seating_ends()
    _long_bank(1)
    _long_bank(-1)
    _roof()

def build(place,paint,path_between):
    ring=LineString([(X,Z-HALF),(X,Z+HALF)])
    # ONLY the central rectangular playing area is grass. Keep both D zones red.
    paint(ring.buffer(55.25,quad_segs=48),WALK)
    paint(ring.buffer(49.03,quad_segs=48),RED)
    paint(rect(X-48.32,Z-57.2,X-INNER,Z-HALF),RED)
    paint(rect(X-35.6,Z-53,X+35.6,Z+53),TURF)
    paint(rect(X-rear(-1)-.46,Z-HALF,X+rear(1)+.46,Z+HALF).difference(ring.buffer(49.25,quad_segs=48)),WALK)
    _track()
    _field()
    _throwing(paint)
    _perimeter(paint,path_between)
