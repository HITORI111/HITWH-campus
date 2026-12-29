"""North entrance at the Tanhai approach, in metres.

Snow frames 56/57 and a campus visitor identify the black iron leaves,
gold scrolls and low red bilingual name. The 2025 view puts the sign on the
left when entering, with a crossing and fluted stone piers. The setback,
set of building offsets and dimensions are estimates.
"""
from math import atan2, cos, sin, pi, tau
from buildkit import ground, solid, tri, quad, sign, cyl
from entries import Local
from geo import roads
from lettering import extrude, strokes, LABEL
from road_grade import NORTH_STATION

IRON = '1c2129'
GOLD = 'e6b34a'
STONE = 'b9b9b5'
RUBY = 'ec1423'
CREAM = 'eee6d4'
SEAL = '161f30'


def site():
    line = roads[110496027]
    a, b = line.interpolate(NORTH_STATION-1), line.interpolate(NORTH_STATION+1)
    centre = line.interpolate(NORTH_STATION)
    length = a.distance(b)
    return ('north_gate','北门',centre.x,centre.y,
            (b.x-a.x)/length,(b.y-a.y)/length,8.8,'north')


def _ribbon(w, path, y, offset, ink, breadth):
    # Flat rolled strips. Both faces are visible when walking past a leaf.
    for (x0,h0),(x1,h1) in zip(path,path[1:]):
        dx,dh = x1-x0,h1-h0
        scale = breadth*.5/(dx*dx+dh*dh)**.5
        sx,sy = -dh*scale,dx*scale
        ends = [w.p(x0-sx,y+h0-sy,offset),w.p(x1-sx,y+h1-sy,offset),
                w.p(x1+sx,y+h1+sy,offset),w.p(x0+sx,y+h0+sy,offset)]
        quad(*ends,ink,12)
        quad(*ends[::-1],ink,12)


def _ellipse(x,y,rx,ry,count=18,begin=0.,end=tau):
    return [(x+rx*cos(begin+(end-begin)*i/count),
             y+ry*sin(begin+(end-begin)*i/count)) for i in range(count+1)]


def _scroll(w, x, y, a, b, direction, offset):
    # Decreasing-radius S scroll. The return in the second half is
    # point-symmetric so the two curls share a tangent in the middle.
    curl=[]
    for i in range(13):
        t=i/12
        angle=-pi*.5+t*2.27*pi
        radius=1.-.81*t
        curl.append((direction*a*radius*cos(angle),b*(1.+radius*sin(angle))))
    path=[(x-u,y-v) for u,v in curl[:0:-1]]+[(x+u,y+v) for u,v in curl]
    _ribbon(w,path,0,offset,GOLD,.016)


def _seal(w, y, face):
    # Simplified gear, tower, stepped wings and the year on a dark plaque.
    for i in range(40):
        a,b = i*tau/40,(i+1)*tau/40
        p = [w.p(0,y,face*.052), w.p(.429*cos(a),y+.483*sin(a),face*.052),
             w.p(.429*cos(b),y+.483*sin(b),face*.052)]
        tri(*(p if face>0 else p[::-1]),SEAL,12)
    ring=[]
    for k in range(11):
        for j in range(4):
            a=(k+j*.25)*pi/11
            r=.363 if j in (0,3) else .403
            ring.append((r*cos(a),r*sin(a)))
    _ribbon(w,ring,y,face*.062,GOLD,.027)
    _ribbon(w,_ellipse(0,0,.304,.304,28,0.,pi),y,face*.062,GOLD,.018)
    for x in range(-3,4):
        h=(.211,.14,.14,.093)[abs(x)]
        w.slab(x*.093,y-.072+h*.5,face*.067,.089,h,.014,GOLD,12)
        for j in range(3 if h>.14 else 2):
            for side in (-1,1):
                w.slab(x*.093+side*.019,y-.047+j*.048,face*.078,.023,.027,.009,SEAL,12)
    w.slab(0,y+.17,face*.065,.058,.078,.013,GOLD,12)
    w.slab(0,y+.237,face*.065,.013,.081,.013,GOLD,12)
    w.slab(0,y-.195,face*.066,.519,.208,.018,GOLD,12)
    _ribbon(w,[(-.246,-.081),(-.307,-.32),(-.061,-.32),(-.039,-.358),
               (.039,-.358),(.061,-.32),(.307,-.32),(.246,-.081)],y,face*.07,GOLD,.019)
    for text,dy,size in [('1920',-.143,.057),('H I T',-.235,.088)]:
        sign(text,*w.p(0,y+dy,face*.082),size,SEAL,w.rot+(pi if face<0 else 0))


def _leaf(f,side):
    # Local +X follows the rails. The open position leaves two clear
    # wheel tracks and a separate walking strip beyond the hinge posts.
    span=4.23
    dx,dz=-side*.306,.95203
    u=side*4.32+dx*span*.5
    v=dz*span*.5
    x,z=f.plan(u,v)
    leaf=Local(x,z,f.rot+atan2(dz,dx),f.X,f.Y,f.Z)
    low=max(ground(*leaf.plan(t,0)) for t in (-span/2,0.,span/2))-ground(x,z)+.086
    def bar(t,h,width,height,colour=IRON,d=.068):
        leaf.slab(t,low+h,0,width,height,d,colour,12)
    for end in (-1,1):
        for t in (2.075,1.889):
            bar(end*t,1.601,.063,3.17)
        for j in range(11):
            _scroll(leaf,end*1.982,low+.423+j*.249,.089,.077,end,0.)
        # Round pivots and the ground wheel below the free stile.
        for h in (.315,1.534,2.978):
            bar(end*1.982,h,.226,.056,'a98747',.079)
        if end>0:bar(end*2.041,.006,.094,.179,'333739',.092)
    for i in range(23):
        bar((i-11)*.164,1.708,.035,2.855,d=.046)
    for h,b in ((.04,.075),(.296,.04),(1.433,.047),(1.642,.047),(3.137,.084)):
        bar(0,h,span,b)
    for i in range(26):
        _ribbon(leaf,_ellipse((i-12.5)*.156,.171,.081,.099,10),low,0,GOLD,.017)
        if i<25:
            _ribbon(leaf,_ellipse((i-12)*.156,.163,.047,.041,8),low,.008,GOLD,.014)
    for end in (-1,1):
        for x0 in (.692,.945):
            _ribbon(leaf,_ellipse(end*x0,1.534,.099,.089,12),low,.01,IRON,.018)
    for face in (-1,1):
        _seal(leaf,low+1.547,face)
    # The gap to the pier needs a real pivot and two hinge straps.
    for level in (.354,2.844):
        x=side*4.383
        h=low+level+leaf.y
        f.slab(x,h,.021,.411,.116,.187,IRON,12)
        cyl(*f.p(side*4.299,h,.033),.079,.244,'333942',10,kind=12)
        cyl(*f.p(side*4.299,h+.132,.033),.087,.037,'a77c3d',10,kind=12)
    # The full approach view resolves a gently rising top rail and
    # short ornamental points above the cropped winter detail.
    def arch(t):return 3.267+.237*(1.-(t/(span*.5))**2)
    for j in range(25):
        t=(j-12)*.164
        high=arch(t)
        bar(t,(high+3.132)*.5,.034,high-3.132,IRON,.043)
        cyl(*leaf.p(t,low+high+.081,0),.042,.146,'a38241',5,.007,12)
        if j:
            a=t-.164
            _ribbon(leaf,[(a,arch(a)),(t,high)],low,0.,IRON,.063)
        if 0<j<24:
            _ribbon(leaf,_ellipse(t,high-.093,.06,.071,8),low,.013,GOLD,.014)
    solid(*leaf.p(0,low+1.751,0),span,3.502,.156,leaf.rot)


def _name(f):
    # Letters face the outer approach. Use the checked-in seven outlines,
    # not a crop of the photograph. A narrow frame carries both text lines.
    x,z=f.plan(13.69,-.865)
    w=Local(x,z,f.rot+pi-.19,f.X,f.Y,f.Z)
    foot=max(ground(*w.plan(d,0)) for d in (-4.75,0.,4.75))-ground(x,z)
    w.slab(0,foot-.19,0,10.52,1.04,.96,STONE,17)
    w.slab(0,foot+.33,0,10.64,.131,1.06,'d8d6d0',12)
    w.slab(0,foot+.94,0,10.02,.072,.13,'7d868d',12)
    # The red name stands clear of the grass on a coursed stone sill.
    for k in range(-3,4):
        w.slab(1.484*k,foot+.124,.483,.018,.333,.016,'888882',12)
    w.slab(0,foot+.264,.488,10.525,.028,.043,'878989',12)
    w.slab(0,foot+.41,.018,10.487,.043,.267,'a4a7aa',12)
    for j in range(-3,4):
        w.slab(1.384*j,foot+1.13,-.06,.062,1.56,.086,'7f8587',12)
    extrude(strokes(),LABEL,'sources/name-outlines.json',0,foot+1.639,.005,
            9.59,1.303,.104,RUBY,'8c1221',frame=w)
    w.label('HARBIN INSTITUTE OF TECHNOLOGY',0,foot+.664,.135,.517,'db1120')
    solid(*w.p(0,foot+.882,0),10.63,2.963,1.04,w.rot)


def _cartouche(w,y,width):
    # The small round medallion is recessed in the cap facing the street.
    # Use simple stepped silhouettes, avoiding a textured billboard.
    r=width*.34
    for i in range(32):
        a,b=i*tau/32.,(i+1)*tau/32.
        tri(w.p(0,y,width*.561),w.p(r*cos(a),y+r*sin(a),width*.561),
            w.p(r*cos(b),y+r*sin(b),width*.561),'d7bb86',12)
    for frac,tone,size in ((1.,'948267',.021),(.86,'eed7a1',.014),(.67,'967450',.017)):
        _ribbon(w,_ellipse(0,0,frac*r,frac*r,32),y,width*.572,tone,size)
    for i in range(-3,4):
        h=(1.04,.78,.78,.56)[abs(i)]*r
        w.slab(i*r*.192,y-r*.37+h*.5,width*.59,r*.157,h,.024,'7d6c59',12)
    for j in range(3):
        w.slab(0,y+r*(.71+.081*j),width*.588,.085-.022*j,.033,.028,'8e7b5e',12)
    w.slab(0,y-r*.443,width*.59,1.36*r,.027,.031,'78694f',12)


def _pillar(f,u,main):
    # Cream, recessed shafts under projecting courses and a square head.
    # The main pair carry the emblems; the two side posts are shorter.
    width=1.053 if main else .828
    high=5.118 if main else 4.086
    cap=1.044 if main else .726
    reach=high-cap
    x,z=f.plan(u,0)
    w=Local(x,z,f.rot+pi,f.X,f.Y,f.Z)
    w.slab(0,reach*.5-.12,0,width,reach+.296,width,'e7d5b0',17,True)
    for h,extra,rise,ink in [(.195,.217,.816,'e0cfb0'),(.623,.205,.071,'cfbd9d'),
                             (.693,.132,.095,CREAM),(reach-.447,.095,.127,'d4c19f'),
                             (reach-.314,.212,.147,CREAM),(reach-.188,.313,.101,'c8b79a'),
                             (reach-.09,.429,.112,CREAM),(reach+.014,.374,.073,'d7c5ad')]:
        w.slab(0,h,0,width+extra,rise,width+extra,ink,12)
    for face in (-1,1):
        for side in (-1,1):
            dx=side*(width*.5-.083)
            v=face*(width*.5+.038)
            w.slab(dx,(reach+.205)*.5,v,.139,reach-1.211,.119,'f7e7c6',17)
            w.slab(dx*.732,(reach+.201)*.5,v,.039,reach-1.388,.062,'c3ad89',12)
            w.slab(v,(reach+.205)*.5,dx,.119,reach-1.211,.139,'f7e7c6',17)
            w.slab(dx,reach-.637,v,.202,.187,.204,CREAM,12)
        for j in range(5):
            w.slab((j-2)*width*.215,reach-.219,face*(width*.5+.121),
                   .088,.154,.113,'ebdec2',12)
        w.slab(0,.831,face*width*.513,width-.358,.071,.069,'cdb997',12)
        w.slab(0,reach-.842,face*width*.513,width-.358,.089,.076,'cfbb95',12)
    w.slab(0,reach+cap*.49,0,width+.014,cap-.079,width+.014,'f0dfbf',17)
    w.slab(0,high-.081,0,width+.086,.118,width+.086,'f7e8ca',12)
    w.slab(0,high+.012,0,width-.146,.081,width-.146,'d8ccba',12)
    if main:
        for h in (reach+.166,high-.214):
            w.slab(0,h,width*.517,width-.091,.036,.035,'b6a589',12)
        _cartouche(w,reach+.493*cap,width)
    # Include the wider base and the overhanging cap but not the air
    # between the pilasters. The aisle to the card reader stays clear.
    solid(*w.p(0,.231,0),width+.196,.881,width+.196,w.rot)
    solid(*w.p(0,reach+.306,0),width+.151,cap+.564,width+.151,w.rot)


def _pedestrian(f,side):
    for u in (5.48,7.06):
        t=side*u
        h=ground(*f.plan(t,1.39))-f.Y
        f.slab(t,h+.478,1.39,.185,1.01,1.048,'acb6bd',12,True)
        f.slab(t,h+1.,1.39,.201,.09,1.092,IRON,12)
        f.slab(t,h+.469,.853,.062,.697,.037,'2974aa',12)
        f.slab(t,h+.844,.847,.123,.157,.031,'315b83',12)
        f.slab(t,h+.854,.822,.06,.025,.013,'bef3e8',12)
        for j in range(3):
            f.slab(t,h+.466,1.059+.306*j,.194,.851,.013,'77848b',12)
        f.slab(t,h+.22,1.39,.201,.058,1.071,'747c83',12)
    # A short return of the silver guides behind the outer post. Do
    # not draw a horizontal bar across the pedestrian opening.
    tip=7.19*side
    h=ground(*f.plan(tip,2.36))-f.Y
    for j in range(8):f.slab(tip,h+.478,1.93+j*.156,.029,.857,.029,'d1d6d5',12)
    for level in (.126,.941):
        f.slab(tip,h+level,2.469,.063,.061,1.272,'c5c9c7',12)
    solid(*f.p(tip,h+.473,2.469),.092,1.013,1.31,f.rot)


def _apron(f,rec,paint,path):
    from shapely.geometry import Polygon, LineString
    from north_sites import Markings
    stripes=Markings(rec)
    def walk(points):return [f.plan(u,v) for u,v in points]
    # The exterior approach flares into a broad stop line. Keep the
    # crossing at the portal, not along the full coastal road.
    apron=[(-8.38,-1.75),(-8.18,1.8),(-7.12,6.6),(-4.71,9.53),
           (4.75,9.53),(7.47,6.57),(7.91,1.65),(8.59,-1.49),
           (10.62,-3.14),(13.91,-4.82),(19.26,-7.11),(19.53,-9.62),
           (8.19,-12.13),(5.21,-10.32),(-5.72,-11.17),(-10.26,-7.16)]
    paint(Polygon(walk(apron)),17)
    for direction in (-1,1):
        path(walk([(direction*5.92,-12.3),(direction*5.92,0.),
                   (direction*5.97,9.2)]),2.75,17)
    road=[(-3.51,10.8),(-3.51,1.18),(-4.6,-1.63),(-5.93,-3.06),
          (-7.56,-4.51),(-7.77,-8.41),(-6.34,-12.61),(-7.73,-17.14),
          (-10.,-21.478),(-9.8,-24.01),(12.48,-20.684),(12.29,-16.575),
          (8.66,-12.472),(7.52,-8.74),(7.62,-4.62),(5.853,-2.85),
          (4.31,-1.59),(3.51,1.18),(3.51,10.8)]
    paved=Polygon(walk(road))
    assert paved.is_valid
    paint(paved,2)
    paint(Polygon(walk([(8.434,-1.134),(19.48,-3.281),(20.09,.091),
                         (8.653,2.16)])),0)
    # Bars across the entrance, parallel to the road axis in the photo.
    for i in range(-7,8):
        u=i*.851
        stripes.outline(LineString(walk([(u,-7.94),(u,-4.58)])),.405,'f4f4ef')
    for side in (-1,1):
        s=side*6.453
        stripes.outline(LineString(walk([(s,-4.57),(s,-8.02),(side*6.15,-10.66)])),.19)
        for j in range(2):
            x=side*(7.53+.049*j)
            stripes.outline(LineString(walk([(x,-4.623),(x,-8.59)])),.117,'bdb7a9')
    rec['crosswalk']={'center':f.plan(0,-6.26),'stripes':15,'span':12.34}


def build(rec,f,place,paint,path):
    rec.update(source='Campus report, winter 56/57 and northwest gate view, 2025-07-17; dimensions estimated',
               gate_station=NORTH_STATION,gate_road='110496027',inscription_side='left_from_outside')
    _apron(f,rec,paint,path)
    for side in (-1,1):
        _pillar(f,4.89*side,True)
        _pillar(f,7.73*side,False)
        _leaf(f,side)
        _pedestrian(f,side)
        # Short fixed wings on the outside of the pedestrian gates.
        for j in range(13):
            t=side*(5.399+.147*j)
            f.slab(t,3.221,.012,.033,.887,.046,IRON,12)
        solid(*f.p(side*6.252,3.22,0),1.879,.937,.092,f.rot)
        for h in (2.783,3.667):
            f.slab(side*6.252,h,0,1.879,.062,.086,IRON,12)
    _name(f)
    for j in range(19):
        place('bush',*f.plan(8.821+.546*j,1.263-.105*j),.81+.127*cos(j),j)
    import north_boundary
    north_boundary.build(f,place)
