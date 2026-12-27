"""Red roof and round pool west of the main hall.
North gable: aerial 12, 358853967 02:18. South tower: 39456868193 00:02.
The school retrospective (linked in references/field-notes.md) documents
the white arcade, circular window, paired string courses and red tile.
"""
from math import sin,cos,pi,tau,hypot,atan2
from shapely.geometry import box as rect,Point,LineString
from shapely.affinity import translate
from buildkit import node,box,solid,quad,tri,beam,cyl
from geo import B,names,roads
import hydro as hy

ID='pump_house'
X,Z=-85.48,150.55
TX,TZ=-2.536,2.802
T=1.778
PEAK=10.846
MAIN=rect(-2.881,-4.34,2.881,4.22)
TOWER=rect(TX-T,TZ-T,TX+T,TZ+T)
BAY=rect(-3.965,-2.87,-2.872,1.184)
PLAN=MAIN.union(TOWER).union(BAY)
WHITE,TRIM,STONE='eee9dc','fffdf6','b9b6af'
GLASS,IRON,RED='254353','383e43','ab3e3d'
def apply():
    B[ID]=translate(PLAN,X,Z)
    names[ID]='月湖西 · 水泵房'

def paving(paint,path,place):
    # The pool is inside the OSM loop, rather than replacing the footpath.
    rim=Point(*hy.CIRCLE)
    paint(rim.buffer(11.43,quad_segs=30),17)
    paint(rim.buffer(10.93,quad_segs=30),3)
    paint(rim.buffer(8.265,quad_segs=30),9)
    paint(rim.buffer(7.894,quad_segs=30),17)
    path([(-77.7,124.34),(-77.65,129.56),(-77.98,132.24)],1.743,17)
    court=B[ID].buffer(1.773,join_style=2)
    paint(court,11)
    path([(-91.10,151.1),(-94.81,151.22)],2.01,11)
    path([(-84.4,155.),(-86.2,159.3),(-90.63,160.31)],1.95,11)
    paint(B[ID].buffer(.239,join_style=2),9)
    # Small conifers interrupt the pair of willow stands in winter frame 138.
    for j,(x,z,s) in enumerate([(-91.,138.9,.94),(-97.5,144.1,1.034),(-98.6,140.7,.836),
                         (-80.3,156.96,.661),(-78.83,160.41,.569)]):
        place('pine',x,z,s,j*1.379)
    for x,z,r in [(-103,123,1.34),(-102.37,127,1.15),(-103.82,126.3,1.19),(-100.56,131,.851),
                  (-77.84,110.3,1.03),(-76.64,111.8,1.22),(-78.5,112.5,.941)]:
        place('bush',x,z,r,x)
    for k in range(8):
        place('bush',-88.23+.721*k,144.17,.676,k*1.111)
    for j in range(11):
        place('bush',-80.13,145.54+.776*j,.72,j*.779)

def _panel(x,z,a,u,y,w,h,round_top=False):
    # Recessed window assembly, measured relative to the exposed face.
    c,s=cos(a),sin(a)
    def slab(dx,dy,d,w0,h0,depth,tone,k=0):
        box(x+c*(u+dx)-s*d,y+dy,z+s*(u+dx)+c*d,w0,h0,depth,tone,k,a)
    def at(dx,h0,r):return x+c*(u+dx)-s*r,y+h0,z+s*(u+dx)+c*r
    slab(0.,0.,.013,w,h,.034,IRON)
    for k in (-1,1):
        for j in (-1,1):
            slab(w*.238*k,h*.231*j,.043,w*.431,h*.423,.032,GLASS,16)
        slab(k*(w*.5+.059),0.,.07,.118,h+.176,.174,TRIM,12)
        slab(k*(w*.5-.051),0.,.057,.058,h,.056,'515959')
    slab(.0,-h*.5-.056,.121,w+.32,.144,.305,STONE,12)
    slab(.0,-h*.5+.031,.097,w+.23,.046,.218,TRIM,12)
    if not round_top:
        slab(.0,h*.5+.042,.08,w+.28,.143,.203,TRIM,12)
    else:
        for j in range(20):
            def pt(i,r,d):return at(r*cos(i*pi/20),.49*h+r*sin(i*pi/20),d)
            r=w*.50
            tri(at(0.,.49*h,.036),pt(j,r,.036),pt(j+1,r,.036),GLASS,16)
            quad(pt(j,r,.13),pt(j,r+.124,.13),pt(j+1,r+.124,.13),pt(j+1,r,.13),TRIM,12)
            quad(pt(j,r,.028),pt(j,r,.133),pt(j+1,r,.133),pt(j+1,r,.028),STONE,12)
            if j%5==0:beam(at(0.,.49*h,.091),pt(j,r,.091),.029,IRON,5)
    slab(.0,0.,.084,.049,h,.053,'5a6766',12)
    slab(.0,.01,.084,w,.047,.052,'737d7b',12)

def _roundel(d):
    # A small high oculus on both gables of the tower.
    def pt(i,r,t):return TX+r*cos(i*tau/28),7.815+r*sin(i*tau/28),TZ+d*(T+t)
    for i in range(28):
        base=(TX,7.815,TZ+d*(T+.029))
        tri(base,pt(i,.338,.029),pt(i+1,.338,.029),GLASS,16)
        for rr,r,a,b,shade in [(.333,.335,.033,.126,STONE),(.335,.44,.126,.131,TRIM),(.44,.449,.131,.0,WHITE)]:
            quad(pt(i,rr,a),pt(i,r,b),pt(i+1,r,b),pt(i+1,rr,a),shade,12)
    for j in (0,7):beam(pt(j,.333,.058),pt(j+14,.333,.058),.022,IRON,5)

def _roof():
    # Slopes meet on a ridge. Each ridge and eave has its own shadow lip.
    for sign in [-1,1]:
        for z in [-4.34,4.22]:
            if sign<0:continue
            pts=((-2.88,5.86,z),(2.88,5.86,z),(0.,8.73,z))
            tri(*(pts if z>0 else pts[::-1]),WHITE)
        def p(t,z,y=0):
            return sign*3.223*t,8.921-3.21*t+y,z
        def face(a,b,c,d,tone):
            quad(*((a,b,c,d)if sign>0 else(d,c,b,a)),tone,17)
        face(p(0,-4.674),p(0,4.515),p(1,4.515),p(1,-4.674),RED)
        face(p(1,-4.674,-.132),p(1,4.515,-.132),p(0,4.515,-.132),p(0,-4.674,-.132),'70534f')
        face(p(1,-4.674),p(1,4.515),p(1,4.515,-.132),p(1,-4.674,-.132),'884038')
        for z in [-4.674,4.515]:
            face(p(0,z),p(1,z),p(1,z,-.146),p(0,z,-.146),'924343')
            beam(p(.0,z,-.162),p(1,z,-.162),.057,TRIM,6)
        for i in range(39):
            z=-4.63+.236*i
            beam(p(0,z),p(1,z),.037,['b54b3e','ad443b','bb5345'][i%3],5)
        for i in range(1,12):
            t=i/12.
            face(p(t,-4.67,.024),p(t,4.51,.024),p(t+.009,4.51,.012),p(t+.009,-4.67,.012),'913736')
    beam((0.,8.91,-4.71),(0.,8.91,4.55),.103,'c15b53',9)
    # Terracotta cap on the square tower, without a spire.
    for j in range(4):
        def v(i,t):
            u=pi/2*(j+i)+pi/4.
            return TX+2.806*cos(u)*t,PEAK-2.081*t,TZ+2.806*sin(u)*t
        a,b,c=v(0,0.),v(1,1.),v(0,1.)
        tri(a,b,c,['bd534c','a63632','b83d38','c25045'][j],17)
        beam(a,c,.077,'d06b56',7)
        for k in range(1,14):
            t=k/14.
            beam(v(0,t),v(1,t),.026,'ac4233',4)

def build():
    rec=node(ID,names[ID],X,Z)
    rec.update(ground_plan=list(PLAN.exterior.coords),roof_tip=[TX,PEAK,TZ],
               evidence='Aerial 12, 358853967 @ 138.0, 39456868193 @ 2.0',
               height_source='estimated, photo ties, no surveyed corners')
    # Solid principal shell, splayed coping and a separate tower return.
    for u,v,a,b,h in [(0.,-.06,5.762,8.56,5.982),(TX,TZ,T*2,T*2,8.721)]:
        box(u,h*.5-.371,v,a,h+.742,b,WHITE)
        solid(u,h*.5-.372,v,a-.018,h+.741,b-.019)
        for y,t,w,c in [(.078,.485,.097,'646466'),(.391,.121,.168,STONE),(.502,.104,.161,TRIM),
                        (2.99,.144,.147,TRIM),(3.132,.067,.123,'d6c6b4'),(5.517,.135,.186,TRIM)]:
            box(u,y,v,a+w,t,b+w,c,12)
    for s in (-1,1):
        for u in (-1.058,1.058):
            for y in (1.604,4.306):
                if s<0:_panel(0.,-4.34,pi,u,y,1.13,1.192 if y<2 else 1.328)
                if s>0 and u>0:_panel(0.,4.22,0.,u,y,1.072,1.257)
        if s>0:_panel(.211,4.22,.0,0.,6.702,.785,.594,True)
        else:_panel(0.,-4.34,pi,.0,6.71,.824,.599,True)
        _roundel(s)
        if s>0:
            for v in (-3.192,-.88,1.198,3.196):
                _panel(2.881,v,-pi/2,0.,1.72,.971,1.47)
                _panel(2.881,v,-pi/2,0.,4.122,1.112,1.16,True)
        for y in ([.746,3.171,5.835,8.375,8.564] if s>0 else []):
            box(TX,y,TZ,2*T+.228,.173,2*T+.228,TRIM,12)
        # The drum end has a single long vertical light on the side.
        # The circle is on the gable faces; do not repeat a grid here.
        _panel(TX+s*T,TZ,-s*pi/2,0.,7.139,.761,1.607,False)
        if s<0:
            for y in (1.803,4.514):
                _panel(TX-T,TZ,pi/2,-.214,y,.731,1.308,False)
    for y in (1.837,4.511):
        _panel(TX,TZ+T,0,0.,y,.803,1.292,False)
    box(TX,8.694,TZ,3.935,.17,3.934,'705c55',12)
    # Twin arches face the short spur from the loop, with a shallow balcony
    # on top and the dark entrance set back underneath the arches.
    for v in (-2.954,-1.014,.927):
        box(-3.797,1.497,v,.449,3.17,.375,WHITE)
        box(-3.812,.25,v,.527,.567,.517,STONE)
        solid(-3.797,1.376,v,.445,3.194,.389)
    for z in (-1.989,-.047):
        for k in range(16):
            def r(i,x,y=None):
                a=i*pi/16
                return (x,2.02+.852*sin(a)if y is None else y,z+.852*cos(a))
            a,b=(-4.024,-3.554)
            quad(r(k,a),r(k+1,a),r(k+1,a,3.147),r(k,a,3.147),TRIM)
            quad(r(k,a),r(k,b),r(k+1,b),r(k+1,a),STONE)
            quad(r(k,b),r(k+1,b),r(k+1,b,3.147),r(k,b,3.147),WHITE)
        box(-2.927,1.248,z,.124,2.23,1.388,'695447')
        box(-2.992,1.648,z,.039,1.026,1.129,'21445a',37)
        _panel(-2.881,z,pi/2,0.,4.268,1.09,1.218,True)
    box(-3.417,.076,-1.041,1.56,.267,4.31,'bdb8b1',12)
    box(-3.499,3.172,-1.041,1.408,.212,4.4,STONE,12)
    box(-4.144,3.426,-1.041,.129,.45,4.418,WHITE)
    for j in range(12):box(-4.139,3.842,-3.142+j*.379,.069,.511,.089,TRIM)
    box(-4.136,4.121,-1.042,.129,.082,4.38,TRIM)
    _roof()
    # The early close-ups show a deep dormer interrupting the eave,
    # paired projecting window heads and a splayed base at the tower.
    _small_scale(rec)
    return rec

def _small_scale(rec):
    # Retain the three-point roof fit. Dark plinth and fine brick
    # courses change direction at each corner rather than being a decal.
    for face in (MAIN,TOWER):
        xmin,zmin,xmax,zmax=face.bounds
        for k in range(3):
            y=-.081+k*.151
            for z in (zmin-.056,zmax+.056):
                box((xmin+xmax)/2,y,z,xmax-xmin+.136,.014,.034,'585651',12)
            for x in (xmin-.056,xmax+.056):
                box(x,y,(zmin+zmax)/2,.034,.014,zmax-zmin+.125,'585651',12)
    # Red horizontal tile courses turn over the lower side of both hips.
    for z in (-4.593,4.424):
        for s in (-1.,1.):
            beam((.0,8.874,z),(3.2*s,5.682,z),.083,'8d433b',6)
            beam((.0,8.746,z),(3.2*s,5.53,z),.064,TRIM,6)
            for k in range(1,16):
                t=k/16
                beam((3.204*s*t,8.933-3.214*t,z-.121),(3.204*s*t,8.933-3.214*t,z+.127),.026,'a6463b',5)
    # A course of stepped eaves, ribbed coping and two front quoin strips.
    for push,h,dx in [(1.231,8.488,.071),(1.452,8.649,.064),(1.659,8.717,.059)]:
        box(TX,h,TZ,T*2+push*.253,dx,T*2+push*.253,'e2dccf',12)
    for s in (-1.,1.):
        for side in (-1.,1.):
            for y in (.614,3.241,5.962):
                span=1.907 if y>4. else 2.173
                x=TX+s*(T-.06);z=TZ+side*(T-.085)
                box(x,y+span*.5,z,.216,span,.236,'ede7d7',17)
        for x in (TX-.874,TX+.874):
            box(x,7.814,TZ+s*1.809,.08,.375,.083,'d3cfc6',12)
        for k in range(10):
            box(TX-1.657+.368*k,8.232,TZ+s*1.859,.124,.136,.161,TRIM,12)
        # Low arched dormer on each gable is protected by a sloping lip.
        z=-4.361 if s<0 else 4.246
        for side in (-1.,1.):
            beam((-.601*side,7.081,z+s*.201),(-.19*side,7.592,z+s*.201),.062,TRIM,6)
    # Two small cross-gables on the lake side, visible above the high
    # windows in the snow flight. Keep their ridge under the main ridge.
    for z in (-2.184,1.402):
        x0=1.254;x1=3.004
        a=(x1,5.47,z-1.138);b=(x1,5.47,z+1.138);tip=(x1,6.794,z)
        tri(a,tip,b,WHITE,17)
        for side in (-1.,1.):
            q=(x1+.119,5.47,z+side*1.159)
            u=(x1+.119,6.857,z)
            v=(x0,6.857,z);r=(x0,5.47,z+side*1.159)
            quad(*((q,u,v,r)if side>0 else(r,v,u,q)),'a6463a',17)
            beam(q,u,.062,TRIM,6)
            for j in range(9):
                t=j/9.
                beam((x1+.117,6.861-1.367*t,z+side*1.159*t),
                     (x0,6.861-1.367*t,z+side*1.159*t),.024,'994638',5)
        box(x1+.031,5.809,z,.085,.491,.411,STONE,12)
        for k in range(4):box(x1+.078,5.667+.091*k,z,.061,.038,.377,'4d565d',12)
    # Inset leaves and bronze push bars under the west arcade.
    for z in (-1.989,-.047):
        for side in (-1.,1.):
            box(-3.023,1.247,z+side*.652,.129,2.224,.091,'654d3c',12)
            box(-3.033,.618,z+.311*side,.092,.664,.486,'59473a',12)
            box(-3.099,1.151,z+.107*side,.087,.517,.047,'a18e68',12)
        box(-3.056,1.348,z,.074,2.13,.061,'604a38',12)
        box(-3.051,2.153,z,.093,.061,1.218,'916c50',12)
    # A small gutter leading down the gable wall.
    x,z=2.988,-3.762
    beam((x,.231,z),(x,5.41,z),.062,'757874',8)
    beam((x,5.41,z),(3.172,5.57,z),.062,'777b76',8)
    for y in (.91,2.371,3.932,5.246):box(x,y,z,.222,.074,.169,STONE,12)
    beam((3.176,5.551,-4.64),(3.176,5.551,4.509),.078,'8d7e77',8)
    rec['arcade']=dict(pos=[X-4.041,Z-1.017],normal=[-1.,0.],open_bays=2,source='2002 facade and early winter close-ups')

def garden(instances):
    # Retain the perimeter willows and tall conifers visible in the flights.
    # Keep the path from the pool to the two arches free of accidental
    # trunk placement. No wholesale clearing of the surrounding grove.
    line=LineString([(-92.21,133.139),(-91.13,139.474),(-90.8,145.754),(-91.16,150.33)])
    spur=LineString([(-91.1,151.3),(-95.35,151.666)])
    for k in ['tree','pine','blossom','willow','goldleaf']:
        if k not in instances:continue
        rows=[]
        for p in instances[k]:
            x,z=p[0],p[2]
            if abs(x-X)<17 and abs(z-Z)<22:
                dist=min(line.distance(Point(x,z)),spur.distance(Point(x,z)))
                if dist<1.42:continue
                if dist<3.4 or (139.<z<145 and -88.23<x< -83.9):
                    p[3]=min(p[3],.563)
            rows.append(p)
        instances[k]=rows
