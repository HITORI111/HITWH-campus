"""Library. Local U across facade, D outwards to Xuezi. See library_audit.py.
Aerials 29/30, the snow photo 44 and 358853967/151 s. Measured in image
space; metres are estimates fixed to the mapped top perimeter.
"""
from math import atan2,sin,cos,pi,tau,hypot,sqrt
from functools import lru_cache
from random import Random
import numpy as np
from shapely.geometry import Point,Polygon,LineString,shape
from shapely.geometry.polygon import orient
from buildkit import quad,tri,box,beam,cyl,ground,solid,node,ROOT
import roofs,lettering
from civic_grade import REAR_RISE

CENTER=(-229.,-714.)
TOP=(49.24,36.47)
BASE=(45.94,32.995)
TERRACE=19.594
LOW=8.554
OPEN=11.855
CROWN=25.316
WELL_BOTTOM=CROWN-3.102
LANTERN=(35.24,28.63)
BAYS=196
ANGLE=tau/BAYS
GAP=7*ANGLE
EAST_BAYS=8
EAST_GAP=EAST_BAYS*ANGLE
EAST_FACE=30.736
WIDTH=19.79
FLIGHT=3.838
LANDING=1.893
HEIGHT=5.076
STAIR=37.24
TOE=STAIR+3*FLIGHT+2*LANDING
STEPS=12
GLASS_Z=29.16
M=3.863
POST=31.124
PLAQUE=9.795
RAIL=.198*WIDTH
WHITE,CHALK,IVORY='e1dfd8','f5f3e9','eeeae0'
SLATE='626e77'
INK,IRON,TRIM,HAZE='223342','35404a','777e86','bbbdb8'
GLASS=['385169','445366','435266','375064','546577','3d5569','425361']
SIGN='references/campus-fieldwork/snow/44.webp'

@lru_cache(None)
def letters():
    if not (ROOT/'references/catalog.json').exists():
        import json
        sets=json.loads((ROOT/'sources/library-outlines.json').read_text())
        return [[([np.asarray(p)for p in rings],np.asarray(faces)) for rings,faces in group]for group in sets]
    from rasterio.features import shapes
    from rasterio.transform import Affine
    from PIL import Image
    from scipy.ndimage import zoom,gaussian_filter
    # Preserve the source's spacing. At 1080 wide the gold lettering itself
    # is only about 96 x 22 pixels. Do not invent the text of the side banners.
    img=np.asarray(Image.open(ROOT/SIGN).convert("RGB"))
    assert img.shape==(720,1080,3)
    red,green,blue=img[355:383,504:610].astype('f').transpose(2,0,1)
    mask=gaussian_filter(zoom(np.minimum(red-182.,.72*(red-blue-9.)),5,order=3),.825)>.1
    chars=[]
    for u,v in [(0,34),(34,70),(70,106)]:
        clip=mask[:,u*5:v*5]
        polygons=[]
        for outline,value in shapes(clip.astype('u1'),mask=clip,transform=Affine(1.,0.,u*5,0.,1.,0.)):
            if not value:continue
            poly=shape(outline).buffer(0.).simplify(1.086,preserve_topology=True)
            for island in getattr(poly,'geoms',[poly]):
                if island.area<12.:continue
                from shapely.ops import triangulate,unary_union
                q=orient(island,1.)
                try:faces=np.asarray(roofs.faces(q))
                except ValueError:
                    # Small, branched strokes may enclose two counters.
                    # Accept a different triangulation only on exact cover.
                    parts=[p for p in triangulate(q) if q.covers(p)]
                    assert q.symmetric_difference(unary_union(parts)).area<1.e-7
                    faces=np.array([orient(p,1).exterior.coords[:3]for p in parts])
                lines=[np.asarray(r.coords) for r in [q.exterior,*q.interiors]]
                polygons.append((lines,faces))
        assert polygons
        chars.append(polygons)
    return chars

def radii(y):
    t=max(0.,min(1.,(y-LOW)/(TERRACE-LOW)))
    return tuple(a+(b-a)*t for a,b in zip(BASE,TOP))
def at(t,y,inset=0.):
    w,d=radii(y)
    return ((w-inset)*sin(t),y,(d-inset)*cos(t))

def _screen():
    # The window grid widens upwards. Its reveals, sill, overhead return
    # and glazing share angular boundaries. Four rows bridge the portal.
    for j in range(-BAYS//2,BAYS//2):
        t=j*ANGLE;u=t+ANGLE
        portal=-7<=j<7
        rear=j<-BAYS//2+EAST_BAYS or j>=BAYS//2-EAST_BAYS
        first=2 if portal or rear else 0
        def span(a,b,h0,h1,inside,color,k=17):
            quad(at(a,h0,inside),at(b,h0,inside),at(b,h1,inside),at(a,h1,inside),color,k)
        pitch=(TERRACE-.891-LOW)/6
        low=OPEN if portal or rear else LOW
        for row in range(first,6):
            floor=LOW+row*pitch
            h=floor+.273
            z=floor+pitch-.163
            E=t+.139*ANGLE
            F=u-.139*ANGLE
            if row==first:
                span(t,u,low,h,0.,WHITE)
            else:span(t,u,floor-.163,h,0.,WHITE)
            span(t,E,h,z,.0,WHITE)
            span(F,u,h,z,.0,WHITE)
            tone=GLASS[(j*19+17*row+j//3)%len(GLASS)]
            drawn='66869a' if row==5 or row==2 and (j+13)%9<3 else tone
            span(E,F,h,z,.223,drawn,16)
            for a,b in [(E,1),(F,-1)]:
                rim=(at(a,h),at(a,h,.228),at(a,z,.228),at(a,z))
                quad(*(rim if b==1 else rim[::-1]),'9b9fa0',17)
            for b,dy in [(1,h),(-1,z)]:
                ed=(at(E,dy),at(F,dy),at(F,dy,.229),at(E,dy,.229))
                quad(*(ed if b==1 else ed[::-1]),'bebbb6' if b==1 else '848689',12)
            # Recessed dark outer gasket. On the ventilation rows a real
            # centre mullion divides the two lights. The top row is clear.
            for dy in (h,z-.048):
                span(E,F,dy,dy+.048,.204,IRON,12)
            if row not in (2,5):
                span(t+ANGLE*.482,t+ANGLE*.518,h,z,.169,IRON,12)
            if row in (0,3) and j%13 in (2,7):
                span(E,t+ANGLE*.487,h+.052,z-.066,.165,'2c4054',16)
        span(t,u,TERRACE-1.054,TERRACE,0.,WHITE)
        # Inter-floor return below the cantilever. Central cut has a
        # horizontal soffit and two full-depth, tapering side jambs.
        def inner(k):
            v=at(k,low)
            if rear:return (v[0]*.931,low,-EAST_FACE+.39)
            return (v[0]*.848,low,28.93) if portal else (41.13*sin(k),low,28.941*cos(k))
        quad(at(t,low),inner(t),inner(u),at(u,low),'b0b3af',12)

    for s in (-1.,1.):
        l,r=at(s*GAP,LOW),at(s*GAP,OPEN)
        q=(l,r,(s*9.29,OPEN,28.82),(s*9.29,LOW,28.82))
        quad(*(q if s<0 else q[::-1]),'d0cdc4',17)
        box(s*10.02,8.51,30.48,.312,.33,4.021,HAZE,12,s*-.089)
        # The rear cut in aerial 30 is distinct, without the tall west stair.
        t=pi-s*EAST_GAP
        a,b=at(t,LOW),at(t,OPEN)
        q=(a,b,(b[0]*.931,OPEN,-EAST_FACE+.39),(a[0]*.931,LOW,-EAST_FACE+.39))
        quad(*(q if s>0 else q[::-1]),'d0cdc4',17)
        box(s*11.05,8.473,-31.267,.313,.29,3.045,HAZE,12,s*.126)

def _podium():
    # Continuous lower storey. Its recessed glass is bounded by solid
    # terrace slabs. Bottom of the overhang is open either side of the stairs.
    for y,h,u,d,c,k in [(-.44,2.81,42.684,29.37,WHITE,17),(2.34,1.443,42.64,29.32,GLASS[0],1),
        (3.76,1.205,42.691,29.371,WHITE,17),(4.833,.243,43.17,29.83,IVORY,12),
        (HEIGHT-.041,.135,43.186,29.871,'ccc9bf',12),
        (HEIGHT,LOW-HEIGHT,39.801,27.82,'293e4a',37),
        (LOW,OPEN-LOW,41.163,28.93,'303e45',12)]:
        cyl(0,y+h*.5,0,u,h,c,144,kind=k,rz=d)
    for i in range(168):
        t=i*tau/168.
        a=-atan2(29.37*sin(t),42.664*cos(t))
        box(42.68*sin(t),3.057,29.391*cos(t),.092,1.47,.123,IRON,12,a)
        if min(i,168-i)<=7 or abs(i-84)<=8:continue
        box(39.821*sin(t),6.774,27.875*cos(t),.093,3.527,.132,IRON,12,a)
        box(43.1*sin(t),5.545,29.845*cos(t),.061,.927,.062,IRON,12,a)
        if i%4==0:cyl(41.922*sin(t),6.84,29.104*cos(t),.277,3.617,'d8d5cb',12)
        b=t+tau/168.
        beam((43.1*sin(t),5.976,29.845*cos(t)),(43.1*sin(b),5.976,29.845*cos(b)),.042,IRON,5)
    _lower_returns()
    # Coarse interior for collisions, kept clear of the west entry and steps.
    solid(0,3.776,0,56.4,10.544,37.76)
    for j in range(48):
        t=j*tau/48
        a,b=t,t+tau/48
        x,z=42.42*sin(a),29.14*cos(a)
        u,v=42.42*sin(b),29.14*cos(b)
        solid((x+u)*.5,4.274,(z+v)*.5,hypot(u-x,v-z)+.15,10.732,.45,atan2(v-z,u-x))
    solid(0.,13.969,0.,61.,10.17,41.09)

def _lower_returns():
    # 27 and the winter oblique at 156 s show spaced lower service lights
    # continuing around the curved walls on the sides of the building.
    for j in range(12,64):
        t=j*tau/76
        if abs(t-pi)<.304:continue
        a=-atan2(29.36*sin(t),42.68*cos(t))
        w=hypot(42.72*cos(t),29.43*sin(t))*tau/76.
        x,z=42.738*sin(t),29.434*cos(t)
        def tile(d,y,wide,h,dep,clr,kind):
            box(x-d*sin(a),y,z+d*cos(a),wide,h,dep,clr,kind,a)
        tile(.082,2.365,w+.052,3.785,.211,WHITE,17)
        tile(.226,2.394,1.204,2.047,.137,IRON,12)
        tile(.306,2.392,1.099,1.941,.051,GLASS[1+j%4],37)
        tile(.368,1.315,1.35,.141,.327,HAZE,12)
        tile(.357,2.777,1.136,.067,.055,TRIM,12)

def _east_entrance(rec):
    # Six vertical openings and returns are legible. Keep this service
    # wall unlabelled; the flight does not establish its public use.
    low=REAR_RISE-.307;top=OPEN+.061
    length=22.836
    width=length/6
    q=EAST_FACE
    box(.0,(top+low)*.5,-q+.53,length,top-low,.936,WHITE,17)
    solid(.0,(top+low)*.5,-q+.519,length,top-low,.941)
    for j in range(6):
        x=(j-2.5)*width
        box(x,8.257,-q-.071,1.659,4.357,.239,IRON,12)
        box(x,8.261,-q-.204,1.547,4.216,.041,GLASS[j%len(GLASS)],37)
        box(x,6.036,-q-.194,1.961,.135,.289,HAZE,12)
        for y in (7.289,9.352):box(x,y,-q-.235,1.52,.091,.055,TRIM,12)
        box(x+.097,8.254,-q-.239,.067,4.233,.073,TRIM,12)
        box(x+width*.5,8.181,-q-.057,.106,6.927,.161,IVORY,17)
    for s in (-1,1):
        box(11.21*s,7.917,-q+.519,.561,7.844,3.314,CHALK,17)
        solid(11.21*s,7.917,-q+.519,.571,7.849,3.336)
    box(0.,5.34,-q-.086,22.413,.117,.195,TRIM,12)
    box(0.,OPEN-.365,-q-.921,22.611,.633,1.397,'d0cdc4',17)
    rec['rear_bays']=EAST_BAYS*2
    rec['rear_level']=REAR_RISE

def _portico():
    # Dark mullions set out on either side of the pairs of pale shafts.
    box(0.,8.39,28.652,19.31,7.298,.751,'192b34')
    solid(0.,8.34,28.668,19.316,7.295,.766)
    for j in range(16):
        x=(j-7.5)*1.181
        for k in range(6):
            y=5.773+k*1.118
            col=GLASS[(j*3+k)%5] if k<2 else ('243742' if k>=4 else '39434b')
            box(x,y,29.053,1.126,1.066,.075,col,37)
            if k==5:
                box(x,y+.237,29.102,.822,.037,.064,'e0e0cb',2)
        box(x+.59,8.487,29.132,.053,6.785,.143,'263742',12)
    # A strip of light shows through the transoms.
    for y in (9.622,10.681,11.46):
        box(0,y,29.149,18.9,.055,.107,INK,12)
        for i in range(8):
            box((i-3.5)*2.36,y+.095,29.117,1.87,.034,.047,'d9e0d9',2)
    for s in (-1,1):
        cyl(s*M,(HEIGHT+OPEN)*.5,POST,.344,OPEN-HEIGHT+.032,'dad9d1',20)
        cyl(s*M,HEIGHT+.073,POST,.387,.166,'b0b3b1',20)
        solid(s*M,(HEIGHT+OPEN)*.5,POST,.679,OPEN-HEIGHT,.679)
    for j in range(-2,3):
        box(j*3.22,OPEN-.184,30.917,.314,.438,4.145,HAZE,12)
    box(0,PLAQUE,POST-.135,2*M-.163,1.441,.457,'9d9487',17)
    for y in (PLAQUE-.706,PLAQUE+.706):
        box(0,y,POST+.097,2*M-.118,.049,.086,'afa69a',12)
    lettering.extrude(letters(),'图书馆',SIGN,0,PLAQUE,POST+.104,4.151,.961,.065,'e4be70','9b7834')
    # Three pairs of framed leaves and separate left/right passage indicators.
    for i in range(6):
        x=(i-2.5)*.812
        box(x,6.344,GLASS_Z+.045,.788,2.471,.092,'304651' if i%3 else '202d35',37)
        for d in (-.383,.383):
            box(x+d,6.351,GLASS_Z+.139,.041,2.512,.069,'c5c2bb',12)
        box(x,6.028,GLASS_Z+.15,.727,.076,.073,HAZE)
        box(x+(-1 if i%2 else 1)*.313,6.141,GLASS_Z+.21,.049,.535,.053,'cebea7',12)
    box(0.,7.652,GLASS_Z+.143,5.11,.165,.369,HAZE,12)
    for s in (-1.,1.):
        x=2.023*s
        box(x,7.997,GLASS_Z+.153,1.188,.496,.122,'23404c')
        # Only the small directional signs are legible.
        from buildkit import sign
        sign('入口' if s>0 else '出口',x,7.987,GLASS_Z+.222,.342,'e7e9e5')
    # Twin red banners visible in 44; the small print and exact date are not
    # unambiguously recoverable, so only the hanging fabric is modelled.
    for s in (-1.,1.):
        box(2.924*s,7.189,30.829,.696,3.793,.051,'84322d',12)
        for v in (.317,-.317):box(2.924*s+v,7.189,30.857,.013,3.787,.026,'b69b5d',12)


def _roof():
    # One closed top of the tapered body. A much narrower glass lantern
    # and a walkable-looking terrace sit back from the parapet, as in 29/30.
    u,v=TOP
    def pad(y,h,p,q,c,k=12,steps=196):
        cyl(0,y+.5*h,0,p,h,c,steps,kind=k,rz=q)
    pad(TERRACE-.274,.274,u,v,WHITE)
    pad(TERRACE,.074,u-.31,v-.31,'c2c2bc')
    for j in range(132):
        a,b=j*tau/132,(j+1)*tau/132
        def outer(t,h):return ((u-.398)*sin(t),TERRACE+h,(v-.398)*cos(t))
        beam(outer(a,.042),outer(a,.933),.038,'8e9292',5)
        beam(outer(a,.933),outer(b,.933),.041,'878f91',5)
    U,V=LANTERN
    pad(TERRACE,WELL_BOTTOM-TERRACE,U-.526,V-1.044,'999a95')
    # Leave a narrow interruption at the monumental south-facing axis
    # (positive local D, the west facade in the game coordinate system).
    for j in range(116):
        a,b=(j+.5)*tau/117,(j+1.5)*tau/117
        def p(t,y,r=0.):return ((U+r)*sin(t),TERRACE+y,(V+r)*cos(t))
        for y,h in [(0.,1.814),(1.814,1.515),(3.329,CROWN-TERRACE-3.329)]:
            col=['39546a','304e65','314a5a','3a566d'][j%4] if y>.1 else '2a4552'
            quad(p(a,y),p(b,y),p(b,y+h),p(a,y+h),col,37)
            beam(p(a,y,.036),p(b,y,.036),.069,IRON,5)
        beam(p(a,0,.042),p(a,5.751,.042),.074,'263744',5)
        beam(p(a,5.76,.042),p(b,5.76,.042),.076,IRON,5)
        if j in (0,115):
            t=a if j==0 else b
            beam(p(t,0),p(t,5.764),.122,IRON,6)
            quad(p(t,.0),p(t,5.77),p(t,5.77,-1.211),p(t,.0,-1.211),'637177',12)
    # Service light wells with dark recesses above an intact sealing layer.
    rim=Polygon([((U-.07)*sin(k*tau/124),(V-.13)*cos(k*tau/124))for k in range(124)])
    wells=[Point(s*26.1,0.).buffer(6.55,quad_segs=15) for s in (-1.,1.)]
    deck=Polygon(rim.exterior,[w.exterior for w in wells])
    for t in roofs.faces(deck):
        tri(*[(x,CROWN,z)for x,z in t[::-1]],'e5e2da',12)
    for ring in [deck.exterior,*deck.interiors]:
        for (x,z),(a,b)in zip(ring.coords,list(ring.coords)[1:]):
            quad((x,CROWN-.366,z),(a,CROWN-.366,b),(a,CROWN,z),(x,CROWN,z),IRON,12)
            beam((x,CROWN+.084,z),(a,CROWN+.084,b),.127,HAZE,6)
    # Tall curved walls line both setback cavities. The deck at the
    # bottom is solid; the top hole must not continue into the building.
    for s in [-1,1]:
        for j in range(60):
            def P(i,h):return (s*26.1+6.55*cos(i*pi/30),h,6.55*sin(i*pi/30))
            quad(P(j,WELL_BOTTOM),P(j+1,WELL_BOTTOM),P(j+1,CROWN),P(j,CROWN),'7a868c',37)
            if j%2==0:beam(P(j,WELL_BOTTOM),P(j,CROWN),.071,IRON,5)
            beam(P(j,CROWN-1.42),P(j+1,CROWN-1.42),.031,HAZE,4)
    for j in range(-19,20):
        k=j*1.885
        for axis in (0,1):
            line=LineString([(k,-30),(k,30)] if axis==0 else [(-36,k),(36,k)])
            segments=deck.intersection(line)
            for part in getattr(segments,'geoms',[segments]):
                if part.length<.01:continue
                (a,b),(c,d)=part.coords[0],part.coords[-1]
                box((a+c)/2,CROWN+.008,(b+d)/2,
                    part.length if axis else .027,.015,
                    .027 if axis else part.length,'b4b4ad',12)
    # Two steep inner returns and their side passages. Keep the two
    # waterproof lower decks intact, including the real open roof wells.
    for side in (-1,1):
        for j in range(60):
            a,b=j*pi/30,(j+1)*pi/30
            if side*cos((a+b)*.5)>.314:continue
            def well(t,y,r=6.359):
                return (side*26.1+r*cos(t),y,r*sin(t))
            if j%30 not in (1,2,3):
                quad(well(a,WELL_BOTTOM),well(b,WELL_BOTTOM),well(b,CROWN-.206),
                     well(a,CROWN-.206),WHITE,17)
            else:
                quad(well(a,WELL_BOTTOM),well(b,WELL_BOTTOM),well(b,CROWN-1.031),
                     well(a,CROWN-1.031),GLASS[1],37)
            if j%4==0:
                beam(well(a,WELL_BOTTOM),well(a,CROWN),.071,TRIM,6)
        for j in (-1,1):
            box(side*26.11,WELL_BOTTOM+.064,j*1.914,9.086,.067,.071,SLATE,12)
        box(side*30.138,WELL_BOTTOM+.196,.0,1.047,.406,6.986,HAZE,12)
    _skylight()
    _plantroom()
    _deck()
    # A second rail follows the change in curvature at each end.
    for j in range(132):
        t=j*tau/132;a=(j+1)*tau/132
        beam(outer(t,.496),outer(a,.496),.027,'878f91',5)

def _skylight():
    # Shallow continuous radial roof. The original concentric stack
    # covered most ribs and read as a flat disk on an oblique approach.
    r=10.281
    def cap(x):return CROWN+.394+.714*(1-(x/r)**2)
    def p(a,d,lift=.0):
        return d*cos(a),cap(d)+lift,d*sin(a)
    n=72
    for k in range(n):
        a,b=tau*k/n,tau*(k+1)/n
        for j in range(7):
            u,v=j*r/7.,(j+1)*r/7.
            quad(p(a,u),p(b,u),p(b,v),p(a,v),'4282a0',38)
            quad(p(a,v-.093,.038),p(b,v-.093,.038),p(b,v+.017,.038),
                 p(a,v+.017,.038),'8ca2a8',12)
            if not k%2:
                l1=.052/max(u,.487);l2=.052/v
                quad(p(a-l1,u,.043),p(a+l1,u,.043),p(a+l2,v,.043),
                     p(a-l2,v,.043),'98a6aa',12)
        quad(p(a,r),p(b,r),p(b,r,-.309),p(a,r,-.309),GLASS[1],37)
        if not k%3:beam(p(a,r),p(a,r,-.343),.046,SLATE,5)
    cyl(.0,cap(0.)+.027,.0,.381,.104,HAZE,16,kind=12)
    # The blue strip stops before the outside glass, with a narrow
    # maintenance opening. Do not create a hole through the sealed deck.
    box(.0,CROWN+.046,23.621,2.024,.066,9.213,INK,12)
    box(.0,CROWN+.348,15.446,3.278,.149,10.522,'39758f',38)
    for j in range(9):
        box(.0,CROWN+.468,10.162+j*1.309,3.328,.089,.073,TRIM,12)
    for x in (-1.624,1.624):
        box(x,CROWN+.422,15.443,.118,.159,10.678,SLATE,12)
        box(x*.648,CROWN+.221,24.48,.106,.39,7.944,HAZE,12)
        for j in range(4):
            box(x,CROWN+.189,10.489+j*3.281,.108,.43,.098,IRON,12)
    # Short roofs and glazed channels on the plant access side.
    for x,z,w,d in [(-14.448,.37,1.427,21.816),(-10.102,10.708,9.117,1.039),
                    (-11.581,5.43,4.704,1.045),(-11.973,-5.361,4.941,1.087),
                    (-9.121,-10.18,9.991,1.169)]:
        box(x,CROWN+.576,z,w,.827,d,'a76c53',17)
        box(x,CROWN+.992,z,w+.09,.136,d+.076,'af533c',12)
        n=max(1,round(max(w,d)/1.38))
        for k in range(n):
            t=(k+.5)/n-.5
            box(x+t*w*(w>d),CROWN+1.071,z+t*d*(d>w),
                .048 if w>d else w,.031,d if w>d else .048,HAZE,12)

def _plantroom():
    # The rear row in 29 is visibly interrupted by plant rooms and ductwork.
    for x,z,w,d,h in [(-17.22,-12.59,16.121,5.764,3.891),(25.211,9.969,5.543,4.270,2.806)]:
        box(x,CROWN+h*.5,z,w,h,d,'dad7ce',17)
        box(x,CROWN+h,z,w+.249,.257,d+.315,HAZE,12)
        box(x,CROWN+h+.14,z,w-.208,.069,d-.215,'aaa9a5',12)
        for s in (-1,1):
            box(x+s*(w*.5-.071),CROWN+h+.337,z,.135,.474,d+.097,WHITE,17)
            box(x,CROWN+h+.337,z+s*(d*.5-.064),w,.474,.135,WHITE,17)
            box(x+s*(w*.5-.175),CROWN+h*.5,z-d*.5-.089,.127,h,.117,TRIM,12)
        box(x-w*.17,CROWN+1.164,z-d*.5-.137,1.198,2.286,.122,SLATE,12)
        box(x-w*.17,CROWN+2.415,z-d*.5-.209,1.487,.152,.511,CHALK,12)
        for j in range(6):
            box(x+w*.164,CROWN+1.371+j*.109,z-d*.5-.131,w*.173,.072,.109,IRON,12)
    # The left utility room carries a small glazed monitor on its own roof.
    box(-19.36,CROWN+4.448,-13.661,5.632,.722,2.398,HAZE,12)
    box(-19.36,CROWN+4.844,-13.661,5.762,.179,2.461,'39758f',38)
    for j in range(6):box(-22.09+j*1.084,CROWN+4.953,-13.661,.067,.081,2.489,SLATE,12)
    # Raised pipes, paired air-handling units and service plinths.
    for x0,z0,x1,z1 in [(10.44,-16.29,10.44,8.349),(10.44,8.349,16.563,8.349),
                         (-7.14,-17.654,10.44,-17.654),(10.44,-17.654,11.194,-19.631)]:
        for off in (-.158,.158):
            dx=off if x0==x1 else 0.
            dz=off if x0!=x1 else 0.
            beam((x0+dx,CROWN+.491,z0+dz),(x1+dx,CROWN+.491,z1+dz),.128,HAZE,8)
        n=max(1,round(hypot(x1-x0,z1-z0)/2.526))
        for j in range(n):
            box(x0+(x1-x0)*j/n,CROWN+.19,z0+(z1-z0)*j/n,
                .811 if x0==x1 else .24,.39,.811 if x0!=x1 else .24,'aaa9a5',12)
    for k,u in enumerate([-8.07,-6.027,-4.05,-2.15,2.739,4.651,6.539,8.454,12.531,14.492,16.414]):
        d=-17.958+.004*(u-1.17)**2
        h=1.16+(k%3)*.086
        box(u,CROWN+h*.5,d,1.744,h,2.277,'babdbc',12)
        for row in range(6):
            box(u,CROWN+.33+row*.114,d-1.163,1.462,.064,.048,SLATE,12)
        cyl(u,CROWN+h+.043,d,.699,.104,SLATE,13,kind=12)
        for t in range(3):
            a=pi*t/3.
            beam((u+.646*cos(a),CROWN+h+.111,d+.646*sin(a)),
                 (u-.646*cos(a),CROWN+h+.111,d-.646*sin(a)),.019,TRIM,4)
    for u,d in [(-17.364,8.22),(-13.846,12.322),(-10.89,12.26)]:
        box(u,CROWN+.284,d,1.931,.568,1.618,TRIM,12)
        box(u,CROWN+1.073,d,1.755,1.664,1.457,HAZE,12)
        box(u,CROWN+1.099,d+.733,1.2,1.198,.121,SLATE,12)
        for k in range(6):
            box(u,CROWN+.571+k*.206,d+.819,1.12,.082,.041,'aaa9a5',12)

def _deck():
    # Curved edge planters are broken by two timber viewing pads and the
    # separate maintenance entrance. Widths follow the 29/30 pair.
    rng=Random(657768295)
    for s in (-1.,1.):
        for j in range(26):
            z=(j-12.5)*.469
            box(41.031*s,TERRACE+.11,z,6.407,.147,.458,'c69b62',12)
        for z in (-4.406,.0,4.406):
            for u in (38.697,43.395):
                box(u*s,TERRACE+.443,z,.782,.663,2.341,'b47741',12)
                box(u*s,TERRACE+.836,z,.941,.141,2.468,'c69b62',12)
                box(u*s,TERRACE+1.086,z+(1 if s>0 else -1)*1.118,.912,.604,.159,'b47741',12)
    for j in range(54):
        a=j*tau/54.
        x,z=42.344*sin(a),31.968*cos(a)
        if abs(x)>38.86 and abs(z)<8.13:continue
        if j in (0,27):continue
        angle=-atan2(31.968*sin(a),42.344*cos(a))
        w=3.074 if abs(z)>29. else 3.459
        w*=.638 if j%4==1 else 1.
        box(x,TERRACE+.356,z,w,.507,1.611,'635749',12,angle)
        box(x,TERRACE+.641,z,w+.076,.083,1.683,'b47741',12,angle)
        for k in range(4):
            u=w*((k+.53)/4.-.5)
            h=rng.uniform(.498,.832)
            cyl(x+cos(angle)*u,TERRACE+.624+h*.39,z+sin(angle)*u,
                min(.726,w*.217),h,'728139',9,min(.532,w*.169),4)

def _stairs(rec):
    rec['walk_surfaces']=[]
    rec['tread_faces']=[]
    rec['front_dimensions']=[WIDTH,HEIGHT,TOE-STAIR,STAIR,GLASS_Z]
    rec['stair_count']=[STEPS]*3
    rec['thresholds']=[dict(outline=[(CENTER[0]-d,CENTER[1]+x) for d,x in [
          (TOE+.11,-WIDTH/2-.103),(GLASS_Z-.16,-WIDTH/2-.103),
          (GLASS_Z-.16,WIDTH/2+.103),(TOE+.11,WIDTH/2+.103)]],ceiling=OPEN-.071)]
    rec['thresholds'].append(dict(outline=[(CENTER[0]+d,CENTER[1]+u)for d,u in [
        (30.43,-11.07),(26.33,-21.09),(39.04,-21.09),(39.04,21.09),
        (26.33,21.09),(30.43,11.07)]],ceiling=OPEN-.69))
    def slab(a,b,h,g):
        x,y,z=rec['pos']
        rec['walk_surfaces'].append(dict(center=[x-(a+b)*.5,z],yaw=pi/2,span=[WIDTH+.04,b-a+.001],
           y=y+.5*(h+g),slope=(g-h)/(b-a)))
    high=HEIGHT
    slab(GLASS_Z-.103,STAIR,HEIGHT,HEIGHT)
    start=len(rec['verts'])
    box(.0,HEIGHT-.226,(GLASS_Z+STAIR)*.5,WIDTH+2.83,.451,STAIR-GLASS_Z+.18,'c2c1bb',12)
    # The northwest winter oblique shows exterior supports under the top
    # landing. Recess the service bay behind its two side pillars.
    rec['tread_faces'].append([start,len(rec['verts'])])
    box(.0,2.232,33.32,WIDTH-3.471,5.048,8.07,'757875',12)
    solid(.0,2.08,33.457,WIDTH-3.402,5.002,7.79)
    for side in (-1.,1.):
        box(side*9.848,.217,33.328,.152,.624,8.159,WHITE,17)
        solid(side*9.848,.217,33.328,.168,.661,8.171)
        for rise in (.854,1.231):box(side*9.848,rise,33.321,.059,.052,8.162,IRON,12)
        for j in range(10):box(side*9.848,.883,29.695+j*.804,.054,.897,.059,TRIM,12)
        for d in (29.889,34.13,37.126):
            cyl(side*(WIDTH*.5+.298),2.31,d,.139,4.822,'d8d8ce',10)
            solid(side*(WIDTH*.5+.298),2.312,d,.312,4.837,.328)
        for d in (31.204,35.27):
            box(side*8.254,2.31,d,.128,3.66,3.6,'374854',16)
            for height in (.497,3.33,4.181):box(side*8.337,height,d,.091,.082,3.66,IRON,12)
    pitch=FLIGHT/STEPS
    riser=HEIGHT/(3.*STEPS)
    rng=Random(2872)
    for i in range(3):
        z=STAIR+i*(FLIGHT+LANDING)
        high=HEIGHT-i*HEIGHT/3.
        low=high-HEIGHT/3.
        start=len(rec['verts'])
        for j in range(STEPS):
            d=z+pitch*(j+.5)
            h=high-j*riser
            # Open, separately weathered nosings with aligned horizontal runs.
            box(.0,.5*h-.035,d,WIDTH,h+.07,pitch+.004,rng.choice(['bbbbb6','b5b5b3','b6b4b1','b3b3b0']),36)
            box(.0,h-.014,d+pitch*.424,WIDTH+.026,.033,.058,'8b9090',36)
            for col in range(-6,7):
                x=col*1.513+.326*(j%2)
                box(x,h+.002,d,.011,.004,pitch-.028,'909597',36)
        slab(z,z+FLIGHT,high,low)
        if i<2:
            box(0,.5*low-.03,z+FLIGHT+LANDING*.5,WIDTH,low+.06,LANDING+.005,'c6c6c0',36)
            slab(z+FLIGHT,z+FLIGHT+LANDING,low,low)
        rec['tread_faces'].append([start,len(rec['verts'])])
        for side in (-1.,1.):
            # Each run has a bent return at both ends. The landing between
            # runs is clear in the side view, not spanned by a horizontal bar.
            x=side*RAIL
            pts=[(x,high+.012,z-.01),(x,high+.826,z-.01),(x,high+.932,z+.054),
                 (x,high+.967,z+.136),(x,low+.968,z+FLIGHT-.094),
                 (x,low+.922,z+FLIGHT-.029),(x,low+.817,z+FLIGHT+.011),(x,low-.016,z+FLIGHT+.011)]
            for p,q in zip(pts,pts[1:]):beam(p,q,.053,'687180',9)
            cyl(x,high+.046,z-.01,.111,.098,'67707a',10)
            cyl(x,low+.041,z+FLIGHT+.011,.111,.09,'67707a',10)
            spread=1.484
            for k in range(3):
                begin=z+k*FLIGHT/3.-(.0 if k else (LANDING*.496 if i else 1.389))
                end=z+(k+1)*FLIGHT/3.+(.0 if k!=2 or i==2 else LANDING*.504)
                top=high-k*HEIGHT/9.+.811
                a,b=WIDTH*.5,WIDTH*.5+spread
                center=(a+b)*.5*side
                depth=(begin+end)*.5
                box(center,top*.5-.096,depth,spread,top+.192,end-begin,'c9c8bd',17)
                box(center,top+.041,depth,spread+.06,.125,end-begin,'dedbd2',12)
                box(center,top+.117,depth,spread-.25,.079,end-begin-.168,'4b4434',12)
                # Low plants are separate clumps. Their snow cap is supplied
                # by the same seasonal material as the other trimmed hedge.
                for row in range(3):
                    for col in range(4):
                        h=rng.uniform(.15,.319)
                        u=center+(col-1.5)*.271
                        v=begin+(row+.5)*(end-begin)/3.04
                        cyl(u,top+.115+h*.25,v,.245,h,'697644',6,.143,4)
                solid(center,top*.5-.031,depth,spread-.011,top+.327,end-begin)
            # Flush stone fillets on both sides of the stepped planter.
            for d in [WIDTH*.5+.056,WIDTH*.5+spread-.06]:
                p=(side*d,high+.749,z-.653)
                q=(side*d,low+.626,z+FLIGHT+.53)
                beam(p,q,.096,'d2d2ca',6)

def _rear_apron(rec):
    """The high slab is tied to the library; the low perimeter walk is
    part of the site. The inside remains sealed. Only the outer strip of
    the projection stands over the walk. Bay count underneath is inferred.
    """
    import civic_grade as plan
    import parked
    first=len(rec['verts'])
    solid_start=len(rec['solids'])
    a,b=plan.APRON_IN,plan.APRON_OUT
    r=plan.REAR_HALF
    h=plan.REAR_RISE
    p=(a+b)*.5
    yaw=plan.APRON_ANGLE
    rec['walk_surfaces'].append(dict(center=[CENTER[0]+p,CENTER[1]],span=[2*r,b-a],
        y=rec['pos'][1]+h,yaw=pi*.5+yaw,slope=0.,elevated=True))
    # The drop at the curved podium on both sides of the cut terminates at
    # two support strips, rather than burying the small lower windows.
    box(.0,h-.371,-p,2*r,.482,b-a,'afaca5',12)
    solid(.0,h-.354,-p,2*r,.435,b-a)
    for s in (-1.,1.):
        box(s*(r-.551),h-.419,-p,1.033,.647,b-a+.046,WHITE,12)
        box(s*(r-.034),h-.211,-p,.152,.372,b-a+.043,CHALK,12)
        # End protection, kept low on the apron and wholly clear below.
        box(s*(r-.156),h+.109,-p,.28,.28,b-a-.042,IVORY,12)
        solid(s*(r-.156),h+.417,-p,.294,1.,b-a-.042)
        for k in range(15):
            d=a+.114+k*(b-a-.228)/14
            box(s*(r-.173),h+.569,-d,.046,.742,.051,TRIM,12)
        for height in (.452,.927):
            box(s*(r-.173),h+height,-p,.055,.061,b-a-.19,TRIM,12)
    # Rear service wall below the six narrow lights. Leave no implied
    # ground-floor entrance or through-building route behind the cars.
    box(.0,h*.5-.482,-30.121,23.13,h+.47,3.409,WHITE,17)
    solid(.0,h*.5-.503,-30.121,23.129,h+.422,3.434)
    for i in range(8):
        u=(i-3.5)*2.86
        box(u,1.656,-31.846,2.592,2.55,.106,HAZE,12)
        box(u,1.666,-31.943,2.479,2.39,.094,'d0cdc4',17)
    for s in (-1.,1.):
        # Support returns beneath the overhang, at the back of the
        # footway. No posts in the low lane along the outside edge.
        for i in range(3):
            d=28.128+i*2.046
            box(s*18.771,h*.5-.446,-d,.631,h+.272,.851,WHITE,17)
            solid(s*18.771,h*.5-.446,-d,.632,h+.273,.852)
            box(s*18.771,.35,-d,.81,.858,1.064,'9b9fa0',12)
        box(s*18.77,h-.53,-32.16,.737,.784,12.627,WHITE,12)
        for u in (6.26,12.356):
            box(s*u,h-.524,-35.41,.614,.735,9.55,'cac6bf',12)
    # Flush pavement and expansion joints share one support with the deck.
    begin=len(rec['verts'])
    box(.0,h-.083,-p,2*r-.041,.166,b-a+.013,'c1beba',36)
    for i in range(-6,7):
        box(i*3.11,h+.002,-p,.015,.004,b-a-.012,'9c968b',36)
    for j in range(1,7):
        box(.0,h+.002,-a-j*(b-a)/7,2*r-.073,.004,.018,'8e8982',36)
    for s in (-1.,1.):
        for off in (-.874,.874):
            box(12.612*s+off,h+.013,-32.486,.157,.039,5.74,'e2ded3',12)
    rec['tread_faces'].append([begin,len(rec['verts'])])
    # The two dark cars visible in both images are temporary. Keep their
    # proxy, rendered mesh and deck under the same transform for relocation.
    for k,(u,d) in enumerate([(6.143,35.187),(9.072,35.367)]):
        start=len(rec['verts'])
        parked.build('29303a' if not k else '374757',k==1,False)
        for i in range(start,len(rec['verts'])):
            x,y,z,nx,ny,nz,*other=rec['verts'][i]
            rec['verts'][i]=(u+z,y+h,-d-x,nz,ny,-nx,*other)
        solid(u,h+.757,-d,1.916,1.542,4.431)
    rec['rear_cars']=2
    if yaw:
        # Allow a separate refinement of the service apron bearing without
        # rotating the drum, facing, road alignment or west entrance.
        c,s=cos(yaw),sin(yaw)
        for i in range(first,len(rec['verts'])):
            x,y,z,nx,ny,nz,*other=rec['verts'][i]
            rec['verts'][i]=(c*x-s*(z+p),y,s*x+c*(z+p)-p,c*nx-s*nz,ny,s*nx+c*nz,*other)
        for i in range(solid_start,len(rec['solids'])):
            x,y,z,w,h,d,a=rec['solids'][i]
            rec['solids'][i]=[c*x-s*(z+p),y,s*x+c*(z+p)-p,w,h,d,a+yaw]

def build():
    rec=node('library','图书馆',*CENTER)
    rec.update(source='Aerial 27 + 29 + 30, 358853967 02:31, snow/44',
               top_radii=list(TOP),lower_radii=list(BASE),glass_radii=list(LANTERN),
               cut_bays=14,window_courses=6,bay_count=BAYS)
    _podium()
    _screen()
    _east_entrance(rec)
    _roof()
    _portico()
    _stairs(rec)
    _rear_apron(rec)
    # The front faces local -X. This is a rotation in metric space, no
    # aspect distortion of handrails, glazing or steps.
    for i,p in enumerate(rec['verts']):
        x,y,z,nx,ny,nz=p[:6]
        rec['verts'][i]=(-z,y,x,-nz,ny,nx,*p[6:])
    for i,(x,y,z,w,h,d,a) in enumerate(rec['solids']):
        rec['solids'][i]=[-z,y,x,w,h,d,a+pi*.5]
    for i,(name,x,y,z,sz,col,ang) in enumerate(rec['signs']):
        rec['signs'][i]=[name,-z,y,x,sz,col,ang+pi*.5]
    return rec
if __name__=='__main__':
    item=build()
    print(item['name'],len(item['verts'])//3,len(item['walk_surfaces']),item['front_dimensions'])

