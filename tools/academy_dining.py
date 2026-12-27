"""B08. Step back the taller dining room from the long west facade.

The revised massing, covered exterior stair, open return and roof equipment
use layout plate 27 as an additional *model* reference. No calibrated
photograph of the sign or the back wall is assumed. Keep this project's
existing campus stone, reveal and glazing materials. Documented footprint
and rear stairs come from the local 2025 repair sheet.
"""
from architecture import *
from open_stairs import Landing
from quarters_detail import register,pipe
import quarter
ID=174335476
LOW=5.132
DECK=5.301
HIGH=10.721
LIGHT='e8e1cf'
CREAM='ede7d7'
STEEL='526573'
RIM='83888b'
DARK='344956'
ASH='a79f93'
FRONT=5
WIDTH=14.361
WEST=26.557
EAST=WEST-WIDTH
CENTRE=(WEST+EAST)/2
DEPTH=4.451

def volume():
    p=orient(B[ID].simplify(.35),1)
    # Place both tiers in the common plan frame. The upper tier aligns
    # with the eastern stop and the returning block over the upper door.
    top=quarter.shape([(954,807),(1030.95,805.43),(1032.92,900.74),(954.81,902.84)])
    top=top.intersection(p).simplify(.06)
    o=body(ID,HIGH,2,'2025 plan / secondary reference model plate 27',LIGHT,'aca69e',(LOW,top))
    o['tiers']=[LOW,HIGH]
    o['upper_ring']=list(orient(top,1).exterior.coords)[:-1]
    o['fidelity']='2025 base, partial upper floor, three stairs fitted to a model, appearance uncertain'
    return o

def outside(o,f,upper,detail):
    j=f.j
    w=f.length
    floor=LOW if upper else f.level
    head=HIGH if upper else LOW
    if not detail:
        if not upper:f.slab(f.c,floor-.621,w+.078,2.037,.179,'a5907b',.08,12)
        parapet(f,head,CREAM,.019,.394)
        f.slab(f.c,head-.322,w+.113,.264,.467,'b8ae9f',.163,12)
    if w<3.372:return 0
    if detail and w>13.:
        pipe(f,.496,floor+.131,head,.373)
    low=floor+.899 if upper else max(floor+.63,.382)
    high=head-1.038
    # The upper level has high strips rather than identical room windows.
    if not upper and j in (2,6):
        if not detail:register(f,f.c,3.278,min(w-.37,2.218),.924,.185)
        return 1
    if (not upper and j==FRONT) or (upper and f.dz>.29 and f.dx<-.666):
        if upper:
            if not detail:
                panes(f,.426,w-.418,low+.168,high,max(3,round(w/1.284)),2,.131,37)
            return 1
        # Bare side of the inclined ramps, clear under the centre landing.
        if not detail:
            f.slab(f.c,2.981,w-.498,3.811,.166,LIGHT,.083,17)
            for u in (5.267,8.854,29.823,33.391):register(f,u,3.538,1.902,.792,.247)
        return 1
    if not upper and j in (9,10):
        import housing_relief
        return housing_relief.west_wing(o,f,detail)
    if not upper and j==7:
        if not detail:panes(f,.133,w-.127,1.409,4.194,8,2,.242,37)
        elif w>6.:
            for k in range(1,8):f.slab(k*w/8,2.79,.102,2.872,.201,TRIM,.287,12)
        return 1
    n=max(1,round((w-1.37)/(5.612 if upper else 5.17)))
    span=(w-1.25)/n
    for k in range(n):
        u=.625+(k+.5)*span
        if not upper and j==3 and min(abs(u-w*.18),abs(u-w*.823))<3.073:continue
        a,_,b=f.pt(u,0,0)
        sill=low if upper else max(.453,ground(a+o['pos'][0],b+o['pos'][2])-o['pos'][1]+.796)
        if high-sill<1.117:
            if not detail:register(f,u,high-.143,span*.681,.576,.268)
            continue
        W=span-.162 if w>13 else span*.723
        if not detail:
            panes(f,u-W*.5,u+W*.5,sill,high,4,1,.249,37,STEEL)
            f.slab(u,sill-.118,span+.047,.217,.647,'beb6a8',.221,12)
            f.slab(u+W*.5,(sill+high)*.5,.188,high-sill+.403,.378,TRIM,.239,12)
            f.slab(u,high+.085,span,.141,.364,WHITE,.204,17)
        else:
            f.recess(u,(sill+high)*.5,W,high-sill,.254,.589)
            for t in (-1,0,1):f.slab(u+.25*t*W,(sill+high)*.5,.062,high-sill,.092,'8f9b9c',.334,12)
            for y in (high-.588,sill+.866):f.slab(u,y,W,.065,.066,'69777a',.307,12)
    if not upper and not detail and j==3:
        for u in (w*.18,w*.823):
            x,_,z=f.pt(u,.0,2.976)
            x+=o['pos'][0];z+=o['pos'][2]
            base=ground(x,z)-o['pos'][1]
            stair(o,x,z,4.471,1.276,.419,3,f.angle,'bcb2a5',1.718,base)
            f.slab(u,base+1.87,4.477,4.025,.318,STONE,.273,17)
            doors(f,u,base+.434,3.771,2.892,4,.532)
            f.slab(u,base+3.51,4.602,.159,2.318,'7d7c76',1.15,12)
    return n

def porch(o,f):
    a=Landing(o,f)
    # Lower approach, one labelled location. The upper entrance is reached
    # from the exposed and hooded flights, not by a ground-level shortcut.
    xx,zz=a.world(CENTRE,.0)
    o['entrances']=[dict(pos=[xx,zz],normal=[f.dz,-f.dx],wall=f.j,family='two-level dining',confirmed=False,source='layout 27; primary use not verified')]
    x,z=a.world(CENTRE,3.757)
    foot=ground(x,z)-o['pos'][1]
    entry=a.grade(CENTRE,0.)+.343
    stair(o,x,z,7.481,1.866,entry-foot,4,f.angle,'bcb0a0',1.889,foot)
    f.slab(CENTRE,entry+1.876,7.688,4.488,.894,'beb3a6',.584,17)
    doors(f,CENTRE,entry+.021,6.937,3.275,8,1.112)
    solid(*f.pt(CENTRE,entry+1.796,.831),7.128,4.198,.711,f.angle)
    for t in (-1.,1.):
        f.slab(CENTRE+t*3.812,entry+1.744,.587,4.04,1.744,CREAM,.712,17)
    a.floor(CENTRE,DEPTH*.5,WIDTH,DEPTH,DECK,'bfb8a8',.349)
    # Double row of supports, with daylight behind the outward edge.
    for u in (EAST+.522,WEST-.522):
        for d in (.849,DEPTH-.527):
            start=a.grade(u,d)-.31
            H=DECK-start-.195
            cyl(*a.at(u,d,start+H*.5),.391,H,WHITE,12,.343,17)
            solid(*a.at(u,d,start+H*.5),.794,H,.793,f.angle)
            for y in (start+.521,DECK-.475):cyl(*a.at(u,d,y),.459,.281,STONE,12)
    # A single upper doorway and fixed transom in a deep recessed lobby.
    f.slab(CENTRE,DECK+1.83,WIDTH-.537,3.707,.316,DARK,.39,12)
    doors(f,CENTRE,DECK+.011,7.709,3.207,8,.776)
    for t in (-1,1):
        u=CENTRE+t*5.318
        panes(f,u-1.289,u+1.289,DECK+.199,DECK+3.175,3,2,.729,37)
        f.slab(CENTRE+t*6.927,DECK+1.412,.461,3.425,1.143,WHITE,.396,17)
    for u in (EAST+.541,WEST-.538):
        f.slab(u,DECK+1.484,.384,3.129,.427,'e4e3dc',DEPTH-.484,17)
        solid(*f.pt(u,DECK+1.484,DEPTH-.484),.399,3.078,.459,f.angle)
    f.slab(CENTRE,DECK+4.278,WIDTH+.20,2.847,DEPTH+.996,CREAM,DEPTH*.5+.102,17)
    f.slab(CENTRE,DECK+5.761,WIDTH+.404,.179,DEPTH+1.123,'817e77',DEPTH*.5+.102,12)
    f.slab(CENTRE,DECK+2.871,WIDTH+.341,.164,DEPTH+1.112,TRIM,DEPTH*.5+.101,12)
    sign('学 苑 餐 厅',*f.pt(CENTRE,DECK+4.425,DEPTH+.688),1.358,'995937',f.angle+pi)
    for k in range(7):
        f.slab(CENTRE+1.824*(k-3),DECK+2.772,.291,.064,.374,'ffe9bc',DEPTH-.975,22)
    # Visible pipe above the entrance return.
    u=WEST-1.228
    for h,r,span,col in [(DECK+6.953,.379,2.251,'b0b2af'),(DECK+8.068,.443,.168,'5c6669')]:
        cyl(*a.at(u,DEPTH-1.277,h),r,span,col,12,kind=12)
    # Lateral staircase from the corner of the apron.
    begin=WEST+9.547
    outerD=DEPTH*.487
    bottom=a.grade(begin,outerD)+.022
    a.tread(begin,outerD,(-1.,0.),2.931,bottom,DECK-bottom,begin-WEST,29,tone='c4b9a7',metal=False)
    # Covered projecting staircase in the other direction. Both meet the
    # same landing plane. The frame follows the slope of the flight.
    u=EAST+2.847
    width=3.064;run=9.44;far=DEPTH+run
    first=a.grade(u,far)+.022
    a.tread(u,far,(.0,-1.),width,first,DECK-first,run,27,tone='c9bbaa',metal=False)
    a.rail((u+width*.5,DEPTH-.114,DECK),(WEST-.17,DEPTH-.114,DECK),supports=11)
    a.rail((EAST+.143,DEPTH-.114,DECK),(u-width*.5,DEPTH-.114,DECK),supports=2)
    a.rail((EAST+.143,.128,DECK),(EAST+.143,DEPTH-.114,DECK),supports=4)
    def p(t,phi):
        return a.at(u+1.738*cos(phi),far-run*t,first+(DECK-first)*t+2.474+sin(phi)*.684)
    for k in range(10):
        t0=k*.1;t1=(k+1)*.1
        for j in range(14):
            p0=j*pi/14;p1=(j+1)*pi/14
            quad(p(t0,p0),p(t0,p1),p(t1,p1),p(t1,p0),'4c9190',37)
            beam(p(t0,p0),p(t0,p1),.033,STEEL,5)
            if j in (0,7,13):beam(p(t0,p0),p(t1,p0),.044,STEEL,6)
        if k%2==0:
            for s in (-1,1):
                upright=a.at(u+s*1.733,far-run*t0,first+(DECK-first)*t0-.183)
                beam(p(t0,0 if s>0 else pi),upright,.055,STEEL,6)
    for j in range(14):beam(p(1.,j*pi/14),p(1.,(j+1)*pi/14),.062,STEEL,5)
    o['upper_access']=dict(deck_y=o['pos'][1]+DECK,flights=[[a.world(begin+.339,outerD),a.world(WEST-.718,outerD)],[a.world(u,far+.341),a.world(u,DEPTH-.938)]])
    for d in [6.193,9.038]:
        y=a.grade(u,d)-.372
        h=DECK-(d-DEPTH)*(DECK-first)/run-y-.119
        cyl(*a.at(u,d,y+h*.5),.163,h,STONE,10)
        solid(*a.at(u,d,y+h*.5),.336,h,.339,f.angle)


def roof(o):
    # Roof and ventilators use the same plan frame as the two terraces.
    def flat(u,v,h):
        x,z=quarter.project(u,v);return local(o,x,h,z)
    px,pz=quarter.project(954,807)
    x1,z1=quarter.project(1031,805)
    angle=atan2(z1-pz,x1-px)
    for u in (981.,995.):
        box(*flat(u,848.,HIGH+.373),4.141,.72,7.808,'a4aba7',12,angle)
        box(*flat(u,848.,HIGH+.761),4.085,.102,7.784,'818583',12,angle)
        for v in (841.3,848.,854.7):
            cyl(*flat(u,v,HIGH+.987),.962,.536,STEEL,16,kind=12)
            cyl(*flat(u,v,HIGH+1.277),.798,.09,'323e46',16,kind=12)
            for j in range(8):
                x,y,z=flat(u,v,HIGH+1.33)
                t=pi*j/8
                beam((x-.733*cos(t),y,z-.733*sin(t)),(x+.733*cos(t),y,z+.733*sin(t)),.023,'767a7c',4)
    box(*flat(992.,880.,HIGH+.653),5.641,1.444,6.383,'c2b7a6',17,angle)
    box(*flat(992.,880.,HIGH+1.389),5.798,.187,6.491,'656867',12,angle)
    # Two rows of skylights over the lower western wing in 27.
    for u in (885.,899.):
        for k in range(5):
            v=856.+k*8.844
            box(*flat(u,v,LOW+.174),2.914,.531,2.237,'b2b0a4',12,angle)
            box(*flat(u,v,LOW+.472),3.059,.147,2.323,'668697',37,angle)
            for s in (-1,1):box(*flat(u,v+s*2.755,LOW+.541),3.019,.118,.137,'aeaba6',12,angle)
    box(*flat(940.,816.,LOW+1.641),4.77,3.422,6.785,'d2c6b4',17,angle)
    box(*flat(940.,816.,LOW+3.419),4.891,.176,6.983,'7b7770',12,angle)
    for v in (828.,834.):
        cyl(*flat(936.,v,LOW+1.813),.389,3.721,STONE,10,kind=12)
        cyl(*flat(936.,v,LOW+3.726),.457,.173,IRON,10,kind=12)

def surfaces(o,details):
    if details:rec=layer(o,'学苑餐厅 · 分段窗带、前廊与折返边')
    ground_faces=sides(o)
    coords=o['upper_ring']+[o['upper_ring'][0]]
    for high,fs in [(False,ground_faces),(True,[Skin(o,j,coords)for j in range(len(coords)-1)])]:
        for f in fs:
            n=outside(o,f,high,details)
            if details and n:
                rec['walls'].append(f.j+(20 if high else 0));rec['bays'].append(n)
    if details:return rec
    porch(o,ground_faces[FRONT])
    roof(o)
    return o
def build():return surfaces(volume(),False)
def detail(o):return surfaces(o,True)
def court(ways,paint,place):
    from north_sites import Site
    from entries import frame_at,Local
    road=unary_union([path.buffer(width*.5+.121)for width,path in ways if width>=6])
    x,z,r=frame_at(ID,5,CENTRE/sides_proxy_length())
    f=Local(x,z,r,x,0,z)
    site=Site('xueyuan-court','学苑餐厅 · 入口平台',x,z,place,paint)
    def patch(coords,mat):
        p=Polygon([f.plan(u,v) for u,v in coords]).difference(road).difference(B[quarter.KEY[39]])
        paint(p,mat)
    patch([(-20.39,-1.22),(-20.39,9.91),(-13.08,14.701),(-8.081,17.79),(17.841,17.79),
           (18.899,2.98),(18.531,-.66)],15)
    patch([(-8.321,15.932),(14.752,15.823),(8.19,22.057),(-13.613,22.479)],14)
    # Plan and clear sidewalk to the edge of the apron.
    for u,v,length in [(-20.,13.5,4.15),(11.871,15.866,6.52)]:
        shape=Polygon([f.plan(u+a*length/2,v+b*.652)for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        if not road.intersects(shape) and not B[ID].intersects(shape):
            paint(shape.buffer(.073),9)
            paint(shape,0)
            for j in range(6):
                p=f.plan(u+(j-2.5)*length/6,v)
                place('bush',*p,.858,1.316*j)
    for k in range(7):
        a=(k-3)*2.641
        p=LineString([f.plan(a,16.249),f.plan(a,21.18)])
        if not road.intersects(p):site.outline(p,.086,'e3d4a4')
    site.report()

def sides_proxy_length():
    c=list(orient(B[ID].simplify(.35),1).exterior.coords)
    return hypot(c[6][0]-c[5][0],c[6][1]-c[5][1])
