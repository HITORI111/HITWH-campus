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
        first=2 if portal else 0
        def span(a,b,h0,h1,inside,color,k=17):
            quad(at(a,h0,inside),at(b,h0,inside),at(b,h1,inside),at(a,h1,inside),color,k)
        pitch=(TERRACE-.891-LOW)/6
        low=OPEN if portal else LOW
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
            return (v[0]*.848,low,28.93) if portal else (41.13*sin(k),low,28.941*cos(k))
        quad(at(t,low),inner(t),inner(u),at(u,low),'b0b3af',12)

    for s in (-1.,1.):
        l,r=at(s*GAP,LOW),at(s*GAP,OPEN)
        q=(l,r,(s*9.29,OPEN,28.82),(s*9.29,LOW,28.82))
        quad(*(q if s<0 else q[::-1]),'d0cdc4',17)
        box(s*10.02,8.51,30.48,.312,.33,4.021,HAZE,12,s*-.089)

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
        if min(i,168-i)<=7:continue
        box(39.821*sin(t),6.774,27.875*cos(t),.093,3.527,.132,IRON,12,a)
        box(43.1*sin(t),5.545,29.845*cos(t),.061,.927,.062,IRON,12,a)
        if i%4==0:cyl(41.922*sin(t),6.84,29.104*cos(t),.277,3.617,'d8d5cb',12)
        b=t+tau/168.
        beam((43.1*sin(t),5.976,29.845*cos(t)),(43.1*sin(b),5.976,29.845*cos(b)),.042,IRON,5)
    # Coarse interior for collisions, kept clear of the west entry and steps.
    solid(0,3.776,0,56.4,10.544,37.76)
    for j in range(48):
        t=j*tau/48
        a,b=t,t+tau/48
        x,z=42.42*sin(a),29.14*cos(a)
        u,v=42.42*sin(b),29.14*cos(b)
        solid((x+u)*.5,4.274,(z+v)*.5,hypot(u-x,v-z)+.15,10.732,.45,atan2(v-z,u-x))
    solid(0.,13.969,0.,61.,10.17,41.09)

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
    # Blue radial skylight, the strip extending in front and the low
    # brick-red service canopy. Shape and coordinates refer to photo 29.
    box(.0,CROWN+.159,17.683,3.255,.318,18.769,'39758f',38)
    for j in range(11):
        box(.0,CROWN+.361,8.86+1.8*j,3.33,.119,.063,SLATE,12)
    for k in (-1.636,1.636):box(k,CROWN+.361,17.68,.136,.141,18.778,SLATE,12)
    for j in range(7):
        radius=10.281-j*1.45
        pad(CROWN+.16+j*.104,.202,radius,radius,'4282a0',38,64)
        for k in range(36):
            a,b=k*pi/18,(k+1)*pi/18
            y=CROWN+.391+j*.104
            beam((radius*cos(a),y,radius*sin(a)),(radius*cos(b),y,radius*sin(b)),.037,'8ca2a8',4)
    for k in range(36):
        a=k*pi/18
        beam((10.27*cos(a),CROWN+.391,10.27*sin(a)),(0,CROWN+1.074,0),.047,'98a6aa',4)
    for x,z,w,d in [(-14.46,1.13,1.423,23.77),(-10.171,12.315,9.558,1.638),(-11.864,6.186,4.99,1.472),
                   (-12.2,-5.282,4.61,1.261),(-9.12,-10.18,9.99,1.175)]:
        box(x,CROWN+.475,z,w,.826,d,'a76c53',17)
        box(x,CROWN+.947,z,w+.09,.151,d+.076,'af533c',12)
    for x,z,w,d,h in [(-17.22,-12.59,16.121,5.764,3.891),(25.211,9.969,5.543,4.270,2.806)]:
        box(x,CROWN+h*.5,z,w,h,d,'dad7ce',17)
        box(x,CROWN+h,z,w+.249,.257,d+.315,HAZE,12)
        box(x,CROWN+h+.14,z,w-.208,.069,d-.215,'aaa9a5',12)
    for j in range(12):
        v=-17.57+.006*(j-5.5)**2
        x=-9.03+j*2.273
        box(x,CROWN+.672,v,1.934,1.297,2.423,'babdbc',12)
        cyl(x,CROWN+1.319,v,.807,.121,SLATE,10)
    for j in range(40):
        a=j*tau/40
        if j in (0,20):continue
        x,z=40.96*sin(a),31.416*cos(a)
        angle=-atan2(31.416*sin(a),40.96*cos(a))
        if abs(x)>37. and j%2:
            box(x,TERRACE+.151,z,3.914,.179,2.658,'c69b62',12,angle)
            for s in (-.737,.737):box(x+s*sin(a),TERRACE+.488,z+s*cos(a),2.648,.641,.661,'b47741',0,angle)
        else:
            box(x,TERRACE+.411,z,3.778,.678,1.681,'635749',12,angle)
            box(x,TERRACE+.914,z,3.71,.625,1.624,'728139',4,angle)

def _stairs(rec):
    rec['walk_surfaces']=[]
    rec['tread_faces']=[]
    rec['front_dimensions']=[WIDTH,HEIGHT,TOE-STAIR,STAIR,GLASS_Z]
    rec['stair_count']=[STEPS]*3
    rec['thresholds']=[dict(outline=[(CENTER[0]-d,CENTER[1]+x) for d,x in [
          (TOE+.11,-WIDTH/2-.103),(GLASS_Z-.16,-WIDTH/2-.103),
          (GLASS_Z-.16,WIDTH/2+.103),(TOE+.11,WIDTH/2+.103)]],ceiling=OPEN-.071)]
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
    box(.0,2.232,33.32,WIDTH-.18,5.048,8.07,'757875',12)
    solid(.0,2.08,33.457,WIDTH-.131,5.002,7.79)
    for side in (-1.,1.):
        for d in (29.889,34.13,37.126):
            cyl(side*(WIDTH*.5+.298),2.31,d,.139,4.822,'d8d8ce',10)
            solid(side*(WIDTH*.5+.298),2.312,d,.312,4.837,.328)
        for d in (31.204,35.27):
            box(side*9.834,2.31,d,.128,3.66,3.6,'374854',16)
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

def build():
    rec=node('library','图书馆',*CENTER)
    rec.update(source='Aerial 29 + 30, 358853967 02:31, snow/44',
               top_radii=list(TOP),lower_radii=list(BASE),glass_radii=list(LANTERN),
               cut_bays=14,window_courses=6,bay_count=BAYS)
    _podium()
    _screen()
    _roof()
    _portico()
    _stairs(rec)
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

