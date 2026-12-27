"""Map registration for the eastern hill. All game distances are metres.

Fourteenth: references/survey/14-review.jpg, central plan cut at x=1450,
y=240 width=1685 height=3140 and viewed at 1035x1930. Scale is constrained
by the three dimensioned long sides. Projection is aligned to 6 Tianya corners.
Thirteenth: references/survey/13-asbuilt.jpg. Survey portion (3102,1562)
of size 805x825, measured at height 1200. Use its own scale and a translation
estimated from eight corresponding vertices of 13B on the overlap.
"""
from math import atan2,cos,sin,radians,hypot,pi
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
import numpy as np
from geo import pts,c,s,roads
from scipy.interpolate import CubicSpline, PchipInterpolator

# Dimensions traced independently from two public plans. In dorm-repair.jpg
# (1484,3044,486,486), local N/S widths ~374/333 px after rotation to 1142 px
# at 5.74 px/m. The 13-asbuilt.jpg inset gives ~64/58 m; registration of
# the two images differs by several metres. Use the local road and wing
# positions as anchors, not a global re-registration of the hill.
TWELVE=657768306
D12_LONG,D12_SHORT=63.96,57.54
D12_WIDTH,D12_SPAN=17.30,61.02
D12_ANGLE=.254
# Seven corners shared with 13-asbuilt give a shift of (+1.0,+5.4)m.
# The repair drawing gives (+0.2,+3.3)m. Weight the nearer drawing
# more highly, including its slightly longer northern wall.
D12_ORIGIN=(52.11,-425.44)
def xy12(u,v):
    a,b=D12_ORIGIN
    return a+cos(D12_ANGLE)*u-sin(D12_ANGLE)*v,b+sin(D12_ANGLE)*u+cos(D12_ANGLE)*v

def outline12():
    # Recessed western hall and projecting eastern lobby. Preserve edge 0
    # as the western threshold for tours, stairs and entrance inspection.
    hi=D12_SPAN-D12_WIDTH
    c=D12_SPAN*.5
    return Polygon([xy12(u,v) for u,v in [
      (3.13,hi),(3.13,D12_WIDTH),(0.,D12_WIDTH),(0.,0.),(D12_LONG,0.),
      (D12_LONG,D12_WIDTH),(11.68,D12_WIDTH),(11.68,c-5.11),(18.26,c-5.11),
      (18.26,c+5.11),(11.68,c+5.11),(11.68,hi),(D12_SHORT,hi),
      (D12_SHORT,D12_SPAN),(0.,D12_SPAN),(0.,hi)]])

TIANYA=657768305
LOWER_DOORS={TWELVE:(0,.52),TIANYA:(17,.52)}
def _lower_wings():
    from geo import B
    B[TWELVE]=outline12()
    # dorm-repair.jpg (1740,2864,295,341), southern low wing 42 by
    # 17 m. In aerials 16/21 its west return is a low covered arcade.
    # Put the wall *behind* the piers so the arcade remains walkable.
    v=np.asarray(orient(Polygon(pts(TIANYA)),1).exterior.coords)
    u=v[10]-v[11]
    u=u/np.linalg.norm(u)
    n=np.asarray([-u[1],u[0]])
    a=v[11]-.32*u-.23*n
    b=a+42.24*u
    d=a-17.09*n
    c=b-17.09*n
    corners=np.asarray([*v[:8],d+8.49*u,c,b,a,d,d+4.25*u,
                        v[7]+(v[12]-v[7])*.511,*v[13:-1]])
    # dorm-repair (1750,2856,200,330): the two west gables are 5–6 m
    # farther west than the OSM polygons. The shorter southern wing
    # differs by about 1.4 m. Keep the east corners tied to 14-review.
    corners+=(-.762,4.103)
    corners[[0,3,4,15,16,17,18,19]]+=(-4.538,.809)
    corners[8:14]+=[-.546,.083]
    # The west face of the gallery between wings must meet the shifted
    # corner of the middle wing and the inset wall of the short wing.
    corners[7]-=[.411,-.068]
    # Snap the gallery ends to the two nominal bar faces. The raw corners
    # wander by a few tenths of a metre, leaving very narrow slivers.
    for first,last,targets in ((2,19,(3,18)),(16,5,(4,17)),(15,6,(7,14))):
        t=corners[last]-corners[first]
        for k in targets:
            corners[k]=corners[first]+t*(t@(corners[k]-corners[first]))/(t@t)
    p=Polygon(corners)
    assert p.is_valid and p.exterior.is_ccw and len(p.simplify(.35).exterior.coords)==21
    B[TIANYA]=p
_lower_wings()

def _lower_drive():
    # The original loop touches the revised 12 courtyard. Fit the
    # adjacent bend from the same survey, preserving its two junctions
    # on Hope Road and its node shared with the main climb. This runs at
    # import time so both grades and road markings see identical lines.
    path=np.asarray(pts(657768308))
    path[1:6]+=[.865,4.72]
    path[6:9]+=[[2.57,4.96],[2.99,4.73],[3.11,4.86]]
    line=LineString(path)
    assert line.is_simple and line.distance(outline12())>4.55
    roads[657768308]=line
_lower_drive()

R=np.array([[c,-s],[s,c]])
CONTROL=np.array([[215,770],[192,845],[151,973],[135,1051],[93,1134],[71,1201]],float)
FIXED=np.array([pts(657768305)[j] for j in (17,16,13,12,9,8)])
SCALE=np.mean([hypot(201,22)/43.9,hypot(215,38)/47.2,hypot(211,60)/47.5])
OFFSET=(FIXED-CONTROL@R/SCALE).mean(0)
REPROJ=FIXED-(OFFSET+CONTROL@R/SCALE)

TIE=np.array([[708,109],[1017,426],[975,467],[993,488],[907,570],[602,255],[673,184],[650,161]],float)
THIRTEEN_A=np.array([[320,480],[625,798],[585,837],[605,858],[519,941],[215,623],[284,555],[264,534]],float)
OVERLAP=np.array([[239,365],[445,592],[401,627],[420,652],[370,704],[157,468],[209,423],[196,406]])*663/960+[0,1250]
S13=6.393*1200./825
T13=(OVERLAP/SCALE-TIE/S13).mean(0)
TIE_ERROR=OVERLAP/SCALE-TIE/S13-T13

def xy14(pt):return OFFSET+(np.asarray(pt)/SCALE)@R
def xy13(pt):return OFFSET+(T13+np.asarray(pt)/S13)@R
def back14(pt):return ((np.asarray(pt)-OFFSET)@R.T)*SCALE
def back13(pt):return ((np.asarray(pt)-OFFSET)@R.T-T13)*S13

# Original crop (3380,744) 1380x2720 reduced to 827x1630 for measurements.
def space14(p):return xy14((np.asarray(p)-[477,726])*.788+[593.33,954])
ROWS14=[(17,(391,161),(619,185)),(13,(418,519),(604,555)),
        (13,(342,912),(522,965)),(8,(272,574),(253,682)),
        (10,(137,1033),(101,1176)),(10,(110,1192),(200,1300))]

# Ground heights are estimated at both ends of a connected parking bay.
# Each transition into a traffic lane is interpolated by the grade solver.
PARK_LEVELS=[(54.86,54.61),(54.63,54.48),(48.92,49.03),(49.13,48.07),(44.903,43.677),(43.912,44.08)]
def quad14(center,delta,size):
    ang=atan2(delta[1],delta[0])
    trans=np.array([[cos(ang),sin(ang)],[-sin(ang),cos(ang)]])
    corners=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*np.array(size)*.5
    return Polygon(xy14(center)+(corners@trans)@R)

# A is the SOUTHERN building in both documents. These supersede the provisional
# v0.5 alphabetical labels (which had 14C and 14A in the opposite order).
FOOT={
 1301:Polygon(xy13(THIRTEEN_A)),1302:Polygon(xy13(TIE)),
 1401:quad14((502,1241),(211,60),(47.5,20.9)),
 1402:quad14((589,954),(215,38),(47.2,20.9)),
 1403:quad14((610,659),(201,22),(43.9,20.9))}
# Ground annotation (adopted as nominal datum), roof height, parapet height.
DATUM={1301:(39.43,48.17,49.63),1302:(40.53,48.15,49.62),
       1401:(48.95,47.84,52.49),1402:(54.75,48.05,52.71),1403:(54.72,48.01,52.61)}
# Door symbols on the general plans and a short wall line near each landing.
ENTRIES={1301:(4,.246),1302:(4,.246),1401:(2,.823),1402:(2,.846),1403:(2,.84)}
def basis(i):
    p=FOOT[i]
    a,b=list(p.exterior.coords)[:2]
    t=atan2(b[1]-a[1],b[0]-a[0])
    center=p.centroid.coords[0]
    return center,t,cos(t),sin(t)
def frame(i,x,z):
    (u,v),_,a,b=basis(i)
    return u+a*x-b*z,v+b*x+a*z
def local(i,p):
    (u,v),_,a,b=basis(i)
    x,z=p[0]-u,p[1]-v
    return x*a+z*b,-x*b+z*a

# The central grass plot is bounded by two 4 m drives. Its 1237.18 m²
# label is in the as-built drawing; the six-metre corner comes from the
# earlier general layout. Do not round the road ends into the grass.
GARDEN13_AREA=1237.18
def _island13():
    from shapely.affinity import rotate,translate
    centre=np.mean([basis(i)[0] for i in (1301,1302)],axis=0)
    angle=np.mean([basis(i)[1] for i in (1301,1302)])
    width,radius=19.98,6.
    length=(GARDEN13_AREA+radius**2*(4.-pi))/width
    poly=box(-length*.5,-width*.5,length*.5,width*.5)
    poly=poly.buffer(-radius).buffer(radius,quad_segs=20)
    return translate(rotate(poly,angle,use_radians=True),*centre)
GREEN13=_island13()

# Two one-storey buildings, dimensioned independently in 13-asbuilt.
# Centre marks are in the same crop as THIRTEEN_A and TIE.
SERVICES13=(((956.1,132.7),17.26,5.,3.08),((1114.5,289.3),17.21,6.21,4.27))
def utility13(row):
    from shapely.affinity import rotate
    pt,w,d,_=row
    x,z=xy13(pt)
    return rotate(box(x-.5*w,z-.5*d,x+.5*w,z+.5*d),basis(1302)[1],use_radians=True)
UTILITY13=[utility13(row) for row in SERVICES13]

def entry(i):
    edge,f=ENTRIES[i]
    a,b=list(FOOT[i].exterior.coords)[edge:edge+2]
    t=atan2(b[1]-a[1],b[0]-a[0])
    return (a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f),np.array([sin(t),-cos(t)])
def court(i):
    # The survey inset of 14-review (not the shadow of the building in
    # the adjacent landscape proposal) gives a common stepped plinth. The
    # lower deck meets the A/B stair, which reaches B and the upper gallery.
    if i==1401:pts0=[(-38.77,-35.65),(-11.,-35.65),(-11.,-10.42),(-23.74,-10.42),
                     (-23.74,10.45),(8.669,10.45),(8.669,18.63),(-28,18.63),
                     (-28,-31.08),(-38.77,-31.08)]
    if i==1402:pts0=[(-28.65,-13.2),(-15.81,-13.2),(-15.81,-10.42),(-23.54,-10.42),
                     (-23.54,10.42),(-5.55,10.42),(-5.55,16.42),(-28.65,16.42)]
    if i==1403:pts0=[(-26.14,-2.),(-21.9,-2.),(-21.9,10.42),(21.92,10.42),
                     (21.92,30.61),(-7.,30.61),(-7.,45.4),(-26.14,45.4),
                     (-26.14,10.44),(-32.14,10.44),(-32.14,6.36),(-26.14,6.36)]
    return Polygon([frame(i,a,b) for a,b in pts0])
DECKS={i:court(i) for i in (1401,1402,1403)}
# At the southwest corner of 14A the low storey actually faces the road.
# Its roof is also the upper approach to the tower (dorm14.png). Both the
# walk surface and the glazing use the same local corners as the stair cheeks.
APRON=(-28.,-10.02,13.35,18.63)
def cover():
    left,right,back,front=APRON
    return Polygon([frame(1401,x,z) for x,z in
                    ((left,back),(right,back),(right,front),(left,front))])
def curve(rows):
    a=np.asarray(rows)
    d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1))]
    s=np.unique(np.r_[np.arange(0,d[-1],1.8),d])
    xy=CubicSpline(d,a[:,:2],bc_type='natural',axis=0)(s)
    return LineString(xy),PchipInterpolator(d,a[:,2])(s)

def knot(project,*points):
    return [(*project((x,z)),y) for x,z,y in points]

# A measured layout with explicit (mostly interpolated) road levels. Centreline
# nodes with the same (x,z) are shared in adjacent branch definitions.
RING_TOP=(*xy14((403,258)),57.6)
RING_BOTTOM=(*xy14((246,1354)),42.72)
HILL_LINK=(*xy14((148,1422)),41.36)
def hub(i,k,height):return (*list(roads[i].coords)[k],height)
WEST=hub(657768307,-1,39.45)
# The slope hatching in 13-asbuilt separates the 12 courtyard road
# from the upper 13 loop. There is no intermediate diagonal road across
# the bank. The two levels meet by the actual junction beside Tianya.
SOUTH_EAST=(*frame(1301,35.97,-15.91),39.57)
CENTRE_B=(*frame(1302,36.11,15.48),40.11)
WEST_B=(*frame(1302,-40.84,15.48),40.17)
WEST_A=(*frame(1301,-40.13,-15.91),39.64)
# The hatched central green has one 4 m access on each long side in
# 13-design.jpg. In the as-built sheet check (550,274) and (350,392).
def station(i,u,v,y):return (*frame(i,u,v),y)
def spine(i,v,a,b):
    return [station(i,u,v,a+(b-a)*(u+28.)/56.)for u in (-28.,-10.,10.,28.)]
TRACKS={
 'west14':[RING_TOP,*knot(xy14,(460,353,56.97),(461,461,54.52),(425,642,51.77),
          (375,884,48.31),(316,1108,45.58),(273,1258,44.21)),RING_BOTTOM,HILL_LINK],
 'east14':[RING_TOP,*knot(xy14,(496,296,56.3),(660,371,55.26),(735,441,54.93),(750,548,54.66),
          (763,692,54.55),(755,822,54.35),(741,943,54.18),(699,1083,51.97),(657,1196,49.17),
          (624,1315,47.4),(604,1385,46.07),(525,1501,44.36),(454,1520,44.17),(329,1423,43.64)),RING_BOTTOM],
 'connector':[WEST,HILL_LINK],
 'west13':[HILL_LINK,station(1302,-41.72,-11.16,40.99),station(1302,-41.41,3.02,40.59),
          WEST_B,WEST_A,station(1301,-39.57,-.22,39.41),
          station(1301,-37.55,12.15,39.21),station(1301,-32.81,18.28,39.14),
          station(1301,-24.,20.83,39.01),
          station(1301,12.,20.83,38.88),station(1301,26.36,20.49,38.86),
          station(1301,33.38,17.61,38.93),station(1301,35.94,11.95,39.07),
          station(1301,35.97,2.9,39.22),SOUTH_EAST],
 'east13':[HILL_LINK,station(1302,-30.,-20.31,40.91),*spine(1302,-20.31,40.83,40.49)[:-1],
          station(1302,26.05,-20.25,40.42),station(1302,33.61,-17.33,40.33),
          station(1302,36.08,-10.61,40.25),station(1302,36.12,1.49,40.176),CENTRE_B,SOUTH_EAST],
 'centre13':[WEST_A,*spine(1301,-15.91,39.64,39.54),SOUTH_EAST],
 'approach13b':[WEST_B,*spine(1302,15.48,40.13,40.08),CENTRE_B]}
EXTRA={k:curve(r) for k,r in TRACKS.items()}
WIDTH={k:(4. if k in ('centre13','approach13b') else 6. if k in ('west13','east13') else 7.) for k in EXTRA}
# For independent retuning, store real projected lengths, not indices into
# a display mesh. Stair elevations below the towers are not annotated.
def apply():
    from geo import B,names
    for i,p in FOOT.items():
        assert p.is_valid and p.exterior.is_ccw
        B[i]=p
        names[i]=('十四' if i>1400 else '十三')+'公寓 · '+'ABC'[i%100-1]
    return True

# Old construction path over the C tower and the dead-end section of the
# outer loop. Keep each only to its first actual junction on the new loop.
def join_old():
    from shapely.ops import substring
    for i,key in [(1262432757,'east14'),(1262432758,'west14')]:
        old=roads[i]
        line=EXTRA[key][0]
        join=old.intersection(line)
        if join.geom_type=='Point':
            roads[i]=substring(old,0.,old.project(join))
join_old()

# All flight geometry is defined from a common pair of level platforms.
# The axes are chosen from the outlined stair runs in the as-built review.
class Flight:
    def __init__(self,i,upper,outward,run,width,top,bottom,n,breaks=1,end_width=None,shift=0.):
        self.i=i
        self.u,self.v=upper
        self.normal=np.array(outward,dtype=float)
        self.normal/=np.linalg.norm(self.normal)
        self.tangent=np.array([self.normal[1],-self.normal[0]])
        self.run=run
        self.width=width
        self.origin=np.array(upper)
        self.shift=shift
        self.end_width=end_width or width
        self.end=self.origin+run*self.normal+shift*self.tangent
        landing=1.56 if breaks==1 else 1.14
        step=(run-breaks*landing)/n
        rise=(top-bottom)/n
        self.top=top
        self.bottom=bottom
        self.count=n
        self.steps=[]
        k0=0.
        for j in range(n):
            h=top-rise*j
            landing_here=any(j==round(n*b/(breaks+1)) for b in range(1,breaks+1))
            if landing_here:
                self.steps.append((k0,k0+landing,h,h))
                k0+=landing
            increment=step
            self.steps.append((k0,k0+increment,h,h-rise))
            k0+=increment
        assert abs(k0-run)<.0001 and step>.187
        self.landings=breaks
    def t(self,d):
        return np.clip(d/self.run,0.,1.)
    def center(self,d):
        return self.t(d)*self.shift
    def half(self,d):
        return (self.width+self.t(d)*(self.end_width-self.width))*.5
    def xy(self,a,d):
        return tuple(self.origin+d*self.normal+(self.center(d)+self.half(d)*a*2./self.width)*self.tangent)
    def polygon(self,pad=0):
        a=self.width/2
        poly=Polygon([self.xy(u,d) for u,d in [(-a,0),(a,0),(a,self.run),(-a,self.run)]])
        return poly.buffer(pad,join_style=2) if pad else poly
    def sample(self,d):
        xx=np.array([0]+[b for a,b,c,e in self.steps])
        yy=np.array([self.top]+[e for a,b,c,e in self.steps])
        return np.interp(d,xx,yy)

def on_road(key,p):
    ln,h=EXTRA[key]
    arc=ln.project(Point(p))
    return np.interp(arc,np.r_[0,np.cumsum(np.linalg.norm(np.diff(ln.coords,axis=0),axis=1))],h)
def flight(i,u,v,dx,dz,run,w,n,br,low=None,end_width=None,shift=0.):
    q=frame(i,u,v)
    nd=np.array(frame(i,u+dx,v+dz))-q
    if low is None:
        lower=q+run*nd
        low=on_road('west14',lower)+.036
    return Flight(i,q,nd,run,w,DATUM[i][0]-.072,low,n,br,end_width,shift)
# The long strokes in the survey are parallel to the tread nosings.
# Retain the asymmetry and different upper/lower widths. Orientations are
# corroborated by the user's photo from the southwest. Landing elevations
# beside the road and riser counts are not measured.
FLIGHTS=[flight(1401,-33.22,-31.08,0,1,12.39,10.04,20,1,45.64,13.80,-1.88),
         flight(1402,-21.73,16.42,0,1,14.46,10.73,34,1,48.878,6.08,-1.71),
         flight(1403,-29.08,10.44,0,1,11.67,5.58,24,1,50.68,9.86,-2.14),
         flight(1401,4.45,23.54,-.987,.161,13.22,9.658,28,3,44.33,13.94,-.06)]
# The upper end of the A flight turns back toward the glass-fronted landing.
APRON_RETURN=Polygon([FLIGHTS[-1].xy(x,d) for x,d in
    [(-4.829,0),(4.829,0),(4.829,-3.17),(-4.829,-3.17)]])
RAMP13=[(*p,y) for p,y in zip([frame(1301,0,-16.),frame(1302,0,15.)],[39.2,40.1])]
ROAD_LINKS={k:(v[0],WIDTH[k]) for k,v in EXTRA.items()}
WORKS=unary_union([p.buffer(3.6) for p in FOOT.values()]+[s.polygon(1.) for s in FLIGHTS]+[d.buffer(1.7) for d in DECKS.values()])
