"""North campus outdoor assets, controlled separately from building masses.

Aerials 04, 24, 27–30 and 32–33; B站 358853967 @02:30–02:42.
Pavers, cars and bikes represent one arrangement, not an inventory.
"""
from math import sin, cos, pi, atan2, hypot, floor, ceil
from random import Random
from shapely.geometry import Point, LineString, Polygon, box as rect
from shapely.affinity import rotate
from buildkit import box, beam, node, solid, quad, tri, cyl, ground
from north_hall import CENTRE_Z

RUBBER='242933'
IRON='374757'
PANEL='b4bfc3'
GLASS='2a414f'
SILVER='cbd2d8'
STONE='beb3a3'
WHITE='ece9dd'
BRONZE='806a5c'
ACCENT='e8ac58'
RED='c43a35'
PALETTE={'porcelain':'e5e7df','ink':'29303a','steel':'81919f','berry':'992b3a'}
BIKES={'blue':'4f90aa','silver':'e5e5db','amber':'e29633','dark':'3c494c'}


def _hub(x,r,spoked):
    # Thin metal hoop and thick tyre. The centre remains open for the spokes.
    def v(t,d,z):return x+cos(t)*d,r+sin(t)*d,z
    outer=r
    inner=r-(.036 if spoked else .061)
    half=.019 if spoked else .035
    for k in range(12):
        a,b=k*pi/6,(k+1)*pi/6
        quad(v(a,outer,half),v(b,outer,half),v(b,outer,-half),v(a,outer,-half),RUBBER)
        for s in [-1,1]:
            f=[v(a,inner,s*half),v(a,outer,s*half),v(b,outer,s*half),v(b,inner,s*half)]
            quad(*(f if s>0 else f[::-1]),RUBBER)
        # Pairs of crossed spokes without capped cylinders.
        quad(v(a,.03,0),v(a,inner,.002),v(a+.063,inner,.002),v(a+.32,.03,0),PANEL)
    beam((x,r,-.055),(x,r,.055),.045 if spoked else .106,IRON,6)


def _bike(colour, electric):
    r=.249 if electric else .311
    _hub(-.548,r,not electric)
    _hub(.55,r,not electric)
    neck=(.402,1.012,0)
    seat=(-.307,.756,0)
    beam((.55,r,0),neck,.034,IRON,5)
    beam((-.54,r,0),(-.047,.226,0),.036,IRON,5)
    beam((-.047,.226,0),seat,.038,colour,5)
    beam((-.54,r,0),seat,.033,colour,5)
    beam((-.047,.226,0),(.46,.654,0),.055 if electric else .031,colour,5)
    beam((.41,.972,-.27),(.41,.972,.27),.02,IRON,5)
    for s in (-1,1):
        beam((.41,.972,s*.17),(.37,.975,s*.31),.03,RUBBER,5)
    if electric:
        # Step-through battery case, footboard, front cowl, headlamp and pillion.
        box(-.258,.464,0,.447,.37,.308,colour)
        box(-.28,.691,0,.56,.107,.33,RUBBER)
        box(.15,.221,0,.478,.084,.342,'51565a')
        box(.403,.64,0,.163,.412,.36,colour)
        box(.526,.811,0,.132,.108,.196,'eee2b8')
        box(-.625,.585,0,.26,.065,.324,IRON)
        box(-.712,.576,0,.058,.076,.211,RED)
        beam((-.69,.416,.061),(-.55,.416,.061),.026,SILVER,5)
        for side in (-1,1):
            beam((.368,.978,side*.15),(.451,1.14,side*.243),.013,IRON,4)
            box(.451,1.154,side*.243,.06,.072,.106,GLASS)
    else:
        beam(seat,(.421,.779,0),.022,colour,5)
        box(-.353,.794,0,.274,.053,.139,IRON)
        beam((-.074,.231,-.167),(-.074,.231,.167),.024,RUBBER,4)
        box(.57,.826,0,.24,.183,.325,colour)


def _prototypes():
    import parked
    for name,col in PALETTE.items():
        for detail in (True,False):
            node('northcar_'+name+('' if detail else '_far'),'停放车辆',0,0,'prototype')
            parked.build(col,name in ('ink','porcelain'),detail)
    for name,col in BIKES.items():
        node('northbike_'+name,'电动车',0,0,'prototype')
        _bike(col,True)
    node('northcycle','自行车',0,0,'prototype')
    _bike('3b837c',False)


class Markings:
    def __init__(self,rec):
        self.rec=rec
        self.x,self.y,self.z=rec['pos']
        self.stripes=set()

    def q(self,x,z,h=0):return (x-self.x,ground(x,z)-self.y+h,z-self.z)

    def outline(self,shape,width=.126,colour='ece8d6'):
        """Thin angled lines cannot be represented by the 25 cm land map.
        Split both sides at all triangle intersections of the actual height
        field, so even the turning bays have a straight, surface-bound edge.
        """
        coords=list(shape.exterior.coords) if hasattr(shape,'exterior') else list(shape.coords)
        for (a,b),(u,v) in zip(coords,coords[1:]):
            key=tuple(sorted([(round(a,3),round(b,3)),(round(u,3),round(v,3))]))
            if key in self.stripes:continue
            self.stripes.add(key)
            dx=u-a;dz=v-b;size=hypot(dx,dz)
            if size<.027:continue
            nx=-dz/size*width*.5;nz=dx/size*width*.5
            points={0.,1.}
            for k in [-1,1]:
                for t,d in ((a+k*nx,dx),(b+k*nz,dz),(a+b+k*(nx+nz),dx+dz)):
                    if abs(d)<.0001:continue
                    for j in range(floor(min(t,t+d))+1,ceil(max(t,t+d))):
                        points.add(round((j-t)/d,6))
            def edge(t,s):
                return self.q(a+dx*t+nx*s,b+dz*t+nz*s,.017)
            last=0.
            for t in sorted(points):
                if t-last<.0002:continue
                quad(edge(last,-1),edge(last,1),edge(t,1),edge(t,-1),colour,20)
                last=t
        self.rec['mark_segments']=len(self.stripes)

class Site(Markings):
    def __init__(self,id,label,x,z,place,paint):
        super().__init__(node(id,label,x,z,'landmark'))
        self.rec['category']='north_court'
        self.place=place
        self.paint=paint
        self.rng=Random(int(abs(x*69+z*123)))
        self.cars=0
        self.bikes=0

    def part(self,x,z,y,w,h,d,tone,a=0,block=False):
        pos=self.q(x,z,y)
        box(*pos,w,h,d,tone,rot=a)
        if block:solid(*pos,w,h,d,a)

    def tree(self,x,z,size=.83,pit=True):
        if pit:
            self.paint(rect(x-.845,z-.846,x+.845,z+.846),13)
            for side in (-1,1):
                self.part(x+side*.817,z,.035,.098,.149,1.69,STONE)
                self.part(x,z+side*.817,.035,1.65,.149,.1,STONE)
        self.place('tree',x,z,size,self.rng.random()*6.28)
        solid(*self.q(x,z,1.35),.414*size,3.23*size,.414*size)

    def lamp(self,x,z):
        self.place('lamp',x,z,.863,self.rng.random()*pi)
        solid(*self.q(x,z,1.8),.216,3.85,.216)

    def hedge(self,x,z,w,d):
        self.paint(rect(x-w/2,z-d/2,x+w/2,z+d/2),0)
        for dx in (-1,1):
            self.part(x+w*.5*dx,z,.054,.14,.23,d+.155,STONE)
            self.part(x,z+d*.5*dx,.054,w+.15,.23,.142,STONE)
        long=max(w,d)
        for k in range(max(1,int(long/.9))):
            u=(k+.5)/max(1,int(long/.9))-.5
            self.place('bush',x+(u*w if w>d else 0),z+(u*d if w<=d else 0),.84,self.rng.random()*pi)
        solid(*self.q(x,z,.29),w*.9,.73,d*.9)

    def car(self,model,x,z,yaw,scale=1.):
        # Keep the solid in the site record for static clearance queries.
        # The runtime uses the same four tyre contacts as the rendered car.
        assert model.startswith('northcar_')
        self.place(model,x,z,scale,yaw)
        self.rec.setdefault('parked_boxes',{})[str(len(self.rec['solids']))]=scale
        solid(*self.q(x,z,.729*scale),4.41*scale,1.53*scale,1.876*scale,yaw)
        self.cars+=1

    def bays(self,x,z,n,heading,occupied,spacing=2.77,cant=0):
        # Width is measured along the row, yaw follows local +X.
        ca,sa=cos(heading),sin(heading)
        for k in range(n):
            u=x-k*spacing*sa
            v=z+k*spacing*ca
            frame=rotate(rect(u-2.56,v-spacing*.5,u+2.56,v+spacing*.5),heading+cant,use_radians=True)
            self.outline(frame)
            if k in occupied:
                typ=self.rng.choice(['porcelain','porcelain','steel','ink','ink','berry'])
                yaw=heading+cant+self.rng.uniform(-.035,.035)+(pi if self.rng.random()<.33 else 0)
                self.car('northcar_'+typ,u,v,yaw)

    def bike_row(self,x,z,count,a,electric=True):
        for j in range(count):
            u=x-j*sin(a)*.903
            v=z+j*cos(a)*.903
            typ='northbike_'+self.rng.choice(list(BIKES)) if electric else 'northcycle'
            yaw=a+self.rng.uniform(-.082,.082)
            self.place(typ,u,v,self.rng.uniform(.968,1.036),yaw)
            solid(*self.q(u,v,.559),1.665,1.254,.542,yaw)
            self.bikes+=1

    def hatch(self,x,z,w,d):
        region=rect(x-w/2,z-d/2,x+w/2,z+d/2)
        self.outline(region,.136,'eaba53')
        for k in range(-8,9):
            for side in (1,-1):
                segment=LineString([(x-16,z+k*1.68-side*16),(x+16,z+k*1.68+side*16)])
                piece=region.intersection(segment)
                if piece.length>.18:self.paint(piece.buffer(.12),5)

    def report(self):
        self.rec['parked']={'cars':self.cars,'two_wheelers':self.bikes}


def _library_bank(site):
    """Terrain-side retaining edge. It stays with the road when the
    library is moved. The lower lane runs outside the building proper.
    """
    import civic_grade as grade
    x0,x1=grade.CX+grade.STEM,grade.CX+grade.TOP_X+.183
    low=grade.LEVEL-site.y
    top=grade.REAR_RISE
    r=grade.REAR_HALF
    def points(s,start,end,n):
        return [grade.CZ+s*(start+(end-start)*i/n) for i in range(n+1)]
    # The central portion sits directly against the underside of the apron.
    # Outside, the coping descends with the road and the wall fades to grade.
    for s in (-1.,1.):
        for inner in (True,False):
            sequence=points(s,0.,r,11) if inner else points(s,r,grade.BANK_END+1.26,18)
            def cap(z):
                if inner:return low+top-.484
                return low+float(grade.approach(z-grade.CZ))+.157
            for k,(a,b) in enumerate(zip(sequence,sequence[1:])):
                h,j=cap(a),cap(b)
                def vertex(x,y,z):return x-site.x,y,z-site.z
                def strip(xa,xb,da,db,tone):
                    p=(vertex(xa,h+da,a),vertex(xa,j+da,b),
                       vertex(xb,j+db,b),vertex(xb,h+db,a))
                    quad(*(p if s>0 else p[::-1]),tone,12)
                v=(vertex(x0,low-.34,a),vertex(x0,low-.34,b),
                   vertex(x0,j-.155,b),vertex(x0,h-.155,a))
                quad(*(v if s>0 else v[::-1]),('a7a498','aba599','aea89e')[k%3],12)
                strip(x0-.086,x0-.086,-.161,.0,'ded9c9')
                strip(x0-.086,x1,-.001,.0,'c8c3b9')
                strip(x1,x1,.0,-.195,'aaa598')
                for h0 in (.686,1.373,2.063,2.746,3.443):
                    if low+h0+.194>=min(h,j):continue
                    box(x0-site.x-.003,low+h0,(a+b)/2-site.z,.011,.017,abs(a-b),'888578',12)
                hi=(j+h)*.5
                solid((x0+x1)*.5-site.x,(hi+low-.176)*.5,(a+b)/2-site.z,x1-x0,hi-low+.176,abs(a-b))
            if inner:continue
            end=sequence[-1]
            k=cap(end)
            q=(vertex(x0,low-.11,end),vertex(x1,low-.11,end),vertex(x1,k,end),vertex(x0,k,end))
            quad(*(q if s>0 else q[::-1]),'b6b1aa',12)
            # A low edge rail protects the raised shoulder. Stop where
            # the two ends meet the slope outside the car apron.
            for i,(a,b) in enumerate(zip(sequence,sequence[1:])):
                x=x1-.162
                for height in (.352,.821):
                    beam(vertex(x,cap(a)+height,a),vertex(x,cap(b)+height,b),.033,IRON,5)
                for z in ([a,b] if not i else [b]):
                    box(x-site.x,cap(z)+.394,z-site.z,.057,.854,.062,IRON,12)
                # Narrow proxy for the rail down to the descending wall.
                # The paired wall body already guards the low side.
                # Its footprint remains disjoint from the inner walk.
                solid(x1+.042-site.x,(cap(a)+cap(b))*.5+.315,(a+b)*.5-site.z,.077,1.011,abs(a-b))

def _library_ring(site):
    """27 and 30 show the high service apron; the two foreground strips
    in 29 contain separate parked cars and bicycles on the lower side.
    """
    import civic_grade as grade
    from geo import roads
    def ellipse(a,b):
        poly=Polygon([(-229.-a*cos(i*pi/96.),-714.+b*sin(i*pi/96.))for i in range(192)])
        return rotate(poly,grade.WALK_ANGLE,origin=(grade.CX,grade.CZ),use_radians=True)
    landscape=ellipse(43.72,63.041).difference(ellipse(30.011,44.124))
    service=roads[657768294].buffer(3.705).union(rect(-305,-746,-254,-682))
    site.paint(landscape.difference(service),0)
    a=grade.WALK_RADIUS; b=grade.WALK_SEMI
    r=grade.WALK_WIDTH*.5
    path=ellipse(a+r,b+r).difference(ellipse(a-r,b-r))
    site.paint(path.buffer(.107).difference(service),9)
    site.paint(path.difference(service),17)
    # Short paths interrupt the planted strip on the two long sides.
    for side in (-1.,1.):
        for i in range(3):
            t=side*(1.061+i*.551)+grade.WALK_ANGLE
            line=LineString([(-229.-u*cos(t),-714.+v*sin(t))
                for u,v in [(29.212,43.23),(36.72,59.472)]])
            site.paint(line.buffer(.736),15)
    site.paint(rect(grade.CX+grade.TOP_X,-734.93,-181.82,-693.07),11)
    _library_bank(site)
    # Keep sightlines on the lower windows. In 29 the majority of the
    # outer planting by the plaza is small clipped crowns, not high trees.
    rng=Random(29071)
    for side in (-1.,1.):
        for j in range(24):
            t=side*(1.123+j*.0386)
            x=-229.-37.819*cos(t)
            z=-714.+53.982*sin(t)
            if abs(x+229.)<2.12:continue
            site.place('bush',x,z,.656+.109*cos(j*1.517),j*1.746)
        for j in range(23):
            x=rng.uniform(-288.7,-259.4)
            z=-714.+side*rng.uniform(37.43,52.42)
            if service.distance(Point(x,z))<1.47 or path.distance(Point(x,z))<2.16:continue
            site.place('bush',x,z,rng.uniform(.614,.964),rng.uniform(.0,pi))
    site.rec['east_walk']=[-229.+a,-714.,grade.WALK_WIDTH]

def prune(instances):
    """Remove only procedural trunks on the new service apron and walks.
    Keep trees on the outer road and the planted islands beside the stairs.
    """
    for kind in ('tree','willow','blossom','pine','goldleaf','bush'):
        if kind not in instances:continue
        def keep(p):
            x,_,z,s,_=p
            if kind!='bush':
                # At the annex the diagonal paths in 156 s / 233.16 s
                # cross a low garden, clear of full-height woodland.
                if -376.<x<-351. and -668.<z<-635.:
                    if -374.<x<-361. and -650.<z<-640.:return False
                    p[3]=min(s,.407+.105*abs(cos(x)))
                if -351.<x<-337. and -657.<z<-633.:p[3]=min(s,.529)
                # Photo 232.4 s retains a clear retaining edge, a line
                # of low crowns and the tree row below by the street.
                if -214.<x<-157. and -579.<z<-553.:
                    if s>.732:return False
                    p[3]=min(s,.403+.069*abs(sin(z)))
                if -201.<x<-126. and -575.<z<-554. and abs(x+150.7)<8.57:return False
                if -272.<x<-125. and -568.<z<-531.:
                    from activity_grade import road_z
                    if 0.<road_z(x)-z<9.2:
                        p[3]=min(s,.568+.13*abs(sin(1.654*x)))
                # Keep the two aisles and the approach of 31 open.
                if -638.6<x<-568. and -431.4<z<-424.4:return False
            if -390.<x<-330. and -768.<z<-757.3 and kind!='bush' and s>.669:
                return False
            a=x+229.;b=abs(z+714.)
            if -203.23<x<-181.6 and b<22.621:return False
            if 26.1<a<46.9 and b<24.327:return False
            if b>68. or a>46.6 or a<-73.27:return True
            if b>32. and .907<(a/36.53)**2+(b/59.51)**2<1.114:return False
            if kind!='bush' and b>35.2 and -60.<a<-25.4:
                p[3]=min(s,.468+.18*abs(cos(1.46*a)))
            return True
        instances[kind]=[p for p in instances[kind] if keep(p)]

def _library(place,paint,path):
    # Facing east: motor parking on the left, two-wheelers to the right.
    site=Site('north_library_apron','图书馆门前广场',-282,-714,place,paint)
    paint(rect(-304,-746,-257,-682),11)
    # Warm central axis, narrow side bands and transverse paving joints.
    paint(rect(-302,-725,-269,-703),12)
    for dz in (-12.45,12.45):
        path([(-302,-714+dz),(-264,-714+dz)],.73,3)
    for x in range(-300,-273,4):
        path([(x,-725),(x,-703)],.31,11)
    from library_bed import add
    add(site,paint)
    _library_ring(site)
    # Re-establish the lower approaches over the ends of the ring.
    for s in (-1.,1.):
        z=-714.+s*33.04
        paint(rect(-286.091,z-3.797,-260.26,z+3.797),11)
    for sign in (-1,1):
        z=-714+sign*26.64
        site.hatch(-270.9,z,6.2,5.45)
        for x in (-264,-271.4,-279.2):
            site.tree(x,-714+sign*22.7,.76)
        for x in (-266,-280.1):
            place('bench',x,-714+sign*23.86,1.,0 if sign>0 else pi)
            solid(*site.q(x,-714+sign*23.86,.407),2.12,.94,.61)
        for x in (-293,-275):
            site.lamp(x,-714+sign*13.65)
        for dx in range(0,4):
            site.tree(-299,-714+sign*(15.35+dx*6.3),.9)
        for q in range(9):
            place('bush',-267.4+site.rng.uniform(-6.1,4.2),-714+sign*(35.6+q*1.42),.71,q*.6)
    site.bays(-268.13,-733.81,3,0,{0,1,2},2.96,-.243)
    site.bays(-275.387,-733.81,2,0,{0,1},2.947,-.243)
    site.bays(-286.86,-744.51,6,0,{0,2,3,4})
    # E-bike stands and cycle racks leave a path between the rows to the stairs.
    for j,x in enumerate((-267.17,-270.31,-274.11)):
        site.bike_row(x,-698.7,8,0,j!=1)
    site.bike_row(-285.31,-693.09,11,0,False)
    site.bike_row(-277.946,-698.714,8,0,True)
    site.bike_row(-281.983,-679.763,18,-pi*.5,False)
    for x in (-266.04,-269.21,-273.01,-284.18):
        z=-688.61 if x<-278 else -695.52
        d=8.7 if x<-278 else 6.58
        site.part(x,z,.12,.094,.145,d,'6c7d7d')
        for k in [-1,1]:
            site.part(x,z+k*d/2,.37,.088,.73,.088,'687a7d')
        site.part(x,z,.696,.084,.092,d,'617175')
    site.report()


def _north_entry(place,paint,path):
    site=Site('north_portico','N楼前院',-328,CENTRE_Z,place,paint)
    paint(rect(-389,-605,-319.47,-580),11)
    paint(rect(-346,-616,-319.47,-604),11)
    paint(rect(-333,-620,-319.65,-560),11)
    for z in [-596.8,-588.2]:
        path([(-388,z),(-320,z)],.49,3)
    for x in (-385,-377,-369,-361,-353,-345,-337,-329):
        path([(x,-604.6),(x,-580.4)],.327,3)
    for z in (-612.62,-569.25):
        site.tree(-321.89,z,1.01)
        site.lamp(-321.85,z+2.8)
    # Both crosswalks in the 233.9 s frame, and the long approach
    # across from the wider southern bed at 236.9 s. Match the angle
    # to the actual curved carriageway, not to the building edge.
    from streets import DRIVE, at
    for cz in (-577.89,-621.36):
        for j in range(11):
            u=(j-5.)*.773
            site.outline(LineString([(at(DRIVE,z)+u,z+.031*u) for z in (cz-1.975,cz+1.975)]),.438,'eee9d7')
    for cz in (-582.16,-588.65,-595.14,-601.63,-608.12,-614.61):
        site.outline(LineString([(at(DRIVE,z),z) for z in (cz-1.325,cz+1.325)]),.125,'dcb965')
    for cx,cz,s in [(-327.,-565.186,1.162),(-327.1,-571.892,1.04),
                    (-326.417,-617.68,1.064),(-326.197,-623.77,1.121)]:
        site.tree(cx,cz,s)
    site.hedge(-327.118,-562.63,9.041,1.982)
    site.hedge(-327.056,-620.656,8.995,1.605)
    # Eight visible vehicles are one dated arrangement. The continuous
    # line of cars is split here to keep the gate access and clear path.
    import ning_approach as stair
    stair.steps(site)
    # Paved corners around the circular hall are exposed at 156 s.
    # Keep the jog in the planted area and bring a narrow branch right
    # up to the lower tread visible at 233.16 s and 233.90 s.
    strip=Polygon([(-423.44,-672.48),(-395.26,-672.48),(-378.06,-670.976),
                   (-368.53,-655.3),(-370.74,-646.214),(-376.343,-641.873),
                   (-380.042,-640.691),(-384.629,-637.261),(-396.282,-646.119),
                   (-409.714,-651.477),(-423.44,-657.226)])
    paint(strip.buffer(.18),9)
    paint(strip,17)
    paint(rect(-383.79,-640.78,-377.069,-636.081),11)
    path([(-377.32,-638.32),(-376.02,-633.424),(-372.529,-629.12),(-332.696,-627.382)],2.36,17)
    path([(-369.615,-651.752),(-364.996,-646.262),(-361.037,-641.792),(-350.412,-638.192),(-340.793,-633.78),(-332.696,-627.382)],2.396,17)
    for j in range(4):
        place("bush",-374.74+j*1.632,-633.768,1.03,.41*j)
    for u,v in [(-371.94,-637.4),(-356.76,-634.444),(-347.14,-631.373)]:
        site.tree(u,v,.628,False)
    site.rec['annex_paving']=list(strip.exterior.coords)
    site.bays(-328.492,-601.82,3,0,{0,1,2},2.744)
    site.bays(-328.465,-589.016,5,0,{0,1,2,3,4},2.716)
    site.report()


def _tanhai(place,paint,path):
    site=Site('north_tanhai_apron','探海楼停车场',-320,-811,place,paint)
    paint(rect(-332,-841,-310,-787),2)
    paint(rect(-332,-839,-326,-788),11)
    # In 33 the parked row is across the driveway, not immediately
    # against the returns. The inner side remains paved at both wings.
    paint(rect(-389,-790,-309,-765.12),2)
    paint(rect(-389,-790,-330,-778.253),11)
    paint(rect(-389,-768.837,-330,-760.118),14)
    paint(rect(-371.341,-789.331,-352.143,-777.371),15)
    paint(rect(-389.,-769.721,-331.37,-768.616),11)
    paint(rect(-389.,-762.066,-331.37,-759.177),11)
    path([(-389.081,-772.264),(-386.458,-771.039),(-373.,-771.026)],4.63,2)
    # Photo 33: a staggered row of avenue trees along the car park.
    for zt in (-839,-832,-825,-798,-790):
        site.tree(-328.42,zt,.74)
    # South side parking row, visible left of the building in photo 33.
    site.bays(-378.9,-765.333,15,-pi/2,{0,2,3,5,6,9,10,14})
    for xx in (-380.74,-375.814,-349.91,-336.573):
        site.tree(xx,-779.432,.57)
    # Corner paint does not continue through the two low extensions.
    for a,b in [(-386.1,-372.68),(-351.52,-333.864)]:
        site.outline(LineString([(a,-777.654),(b,-777.654)]),.135,'ddd9ce')
    # Side of the block facing the end of 学子路, with two pedestrian gaps.
    site.bays(-322.91,-834.12,6,0,{0,1,3,5})
    site.bays(-322.91,-805.65,5,0,{0,3})
    path([(-332,-813.29),(-310,-813.29)],4.6,11)
    for i in range(7):paint(rect(-319.4+i*1.21,-815.68,-318.85+i*1.21,-810.8),6)
    for z in range(-837,-787,8):
        if not -820<z<-809:site.tree(-311.8,z,.89)
    for j in range(8):
        x=-380+j*7
        site.tree(x,-760.291,.509+.086*abs(sin(x)))
        if j%3==0:site.lamp(x+1.86,-760.291)
    site.report()


def _storage(place,paint,path):
    # User identifies the sea-side area behind 探海楼 as a holding area.
    # Do not assign the separate blue-roof structure in #33 to this use.
    site=Site('north_ebikes','探海楼海侧电动车停放区',-409,-814,place,paint)
    paint(rect(-424,-835,-395,-794),11)
    path([(-413,-835),(-412,-858)],5.3,2)
    path([(-394,-811),(-391,-799),(-391.72,-781),(-389.081,-772.264)],3.4,11)
    for x in (-421,-415,-407.45,-401.45):
        for mid in [-829.6,-817.91,-805.42]:
            # Opposing runs flank a clear aisle in the centre.
            d=1 if x in (-421,-407.45) else -1
            site.bike_row(x,mid-3.16*d,8,0 if d>0 else pi)
            site.outline(rect(x-1.24,mid-3.74,x+1.24,mid+3.74))
    for z in (-830,-812,-799):
        site.lamp(-397.64,z)
        site.tree(-425.18,z,.82,False)
    for x in [-421.5,-417.5,-413.5,-409.5,-405.5,-401.5]:
        site.hedge(x,-794,3.75,1.3)
    site.report()


def build(place,paint,path_between):
    _prototypes()
    _library(place,paint,path_between)
    _north_entry(place,paint,path_between)
    _tanhai(place,paint,path_between)
    _storage(place,paint,path_between)


def verify():
    """Exercise the actual generated meshes and boxes without writing any assets."""
    from collections import Counter
    from shapely.ops import unary_union
    from shapely.strtree import STRtree
    from shapely.affinity import translate
    import numpy as np
    import blocks, north_hall
    from buildkit import B,nodes,roads,t,w

    idx=len(nodes)
    hall=north_hall.build()
    items=[]
    def paint(p,k):assert p.is_valid, k
    def path(points,width,k):paint(LineString(points).buffer(width*.5),k)
    build(lambda *a:items.append(a),paint,path)
    canopy=north_hall.CANOPY
    for rec in nodes[idx:]:
        v=np.asarray(rec['verts'])
        assert np.isfinite(v).all() and np.allclose(np.linalg.norm(v[:,3:6],axis=1),1)
    shell=np.asarray(hall['verts'][:hall['shell_count']])[:,:3].reshape(-1,3,3)
    e=Counter((tuple(t0[k-1]),tuple(t0[k])) for t0 in shell for k in range(3))
    assert all(m==1 and e[b,a]==1 for (a,b),m in e.items())
    x,y,z=hall['pos']
    cap=translate(unary_union([Polygon(p) for p in hall['roof_triangles']]),xoff=x,yoff=z)
    assert cap.symmetric_difference(B[north_hall.ID]).area < 1e-6
    if 'entrance_xyz' in hall:
        assert len(hall['courts'])==2 and hall['levels']==5
        aisle=rect(-342.4,-593.6,-315,-591.4)
        low,high=np.array([-342.4,y-.4,-593.6]),np.array([-315,y+3.28,-591.4])
        assert not aisle.intersects(cap)
        canopy_tris=np.array(hall['verts'][hall['render_start']:])[:,:3]+hall['pos']
        tris=canopy_tris.reshape(-1,3,3)
        top=tris[tris[:,:,1].min(axis=1)>hall['entrance_xyz'][1]+14.]
        projected=unary_union([Polygon(q[:,[0,2]]) for q in top if np.ptp(q[:,0])>.001 and np.ptp(q[:,2])>.001])
        for well in hall['courts']:
            assert not projected.contains(Polygon(well).centroid)
    else:
        # Verify the ceiling opening against the rendered upper shell geometry,
        # including overhead beams. Exclude the rim and unrelated roof edges.
        verts=np.asarray(hall['verts'])[:,:3]+hall['pos']
        tris=verts.reshape(-1,3,3)
        top=tris[tris[:,:,1].min(axis=1)>y+14.2]
        above=[Polygon(p[:,[0,2]]) for p in top]
        cover=unary_union([p for p in above if p.area>1e-8])
        assert not cover.intersects(north_hall.OCULUS.buffer(-.20))
        assert canopy.difference(north_hall.OCULUS).difference(cover).area<1e-5
        # The glass screen is visible on 233.9 s but was absent in the
        # previous model. Keep a 4.8 m wide route through it. Test both
        # the original high recess and the lower portal under the glazing.
        aisle=rect(-387,-594.9,-315,-590.1)
        low,high=np.array([-387,y-.4,-594.9]),np.array([-315,y+3.28,-590.1])
        for bounds in [(low,high),
                       ([-387,y-.4,-597],[-350.28,y+11.5,-588]),
                       ([-349.32,y-.4,-597],[-315,y+11.5,-588])]:
            assert not (((tris.min(1)<bounds[1])&(tris.max(1)>bounds[0])).all(1)).any()
    footprints=[]
    for rec in nodes[idx:]:
        x0,y0,z0=rec['pos']
        for u,v,q,width,h,d,angle in rec['solids']:
            assert min(width,h,d)>0
            a,b=x0+u,z0+q
            p=rotate(rect(a-width/2,b-d/2,a+width/2,b+d/2),angle,use_radians=True)
            if y0+v-h/2<high[1]:assert not aisle.intersects(p)
            if rec!=hall:footprints.append(p)
    # Nine adjacent strips make a single curved plinth, with the boulder resting
    # on top. Treat this compound as one footprint, still testing every part
    # against roads and adjacent objects via the union.
    assert next(r for r in nodes if r.get('solids') and r!=hall)['id']=='north_library_apron'
    planter=unary_union(footprints[:10])
    assert planter.geom_type=='Polygon' and planter.contains(Point(-301,-714))
    assert planter.contains(Point(-298,-714))
    assert not planter.intersects(Point(-312.8,-714).buffer(1.6))
    footprints=[planter]+footprints[10:]
    tree=STRtree(footprints)
    for k,f in enumerate(footprints):
        for j in tree.query(f):
            if j>k:assert f.intersection(footprints[j]).area<.002,(k,j,f.bounds,footprints[j].bounds)
    static=STRtree(list(B.values()))
    for kind,x0,z0,*_ in items:
        assert not static.query(Point(x0,z0),predicate='within').size,(kind,x0,z0)
    for p in footprints:
        assert not static.query(p,predicate='intersects').size,(p.bounds,static.query(p,predicate='intersects'))
    for i,path in roads.items():
        if t(w[i]).get('highway') not in ('service','secondary','unclassified'):continue
        assert not tree.query(path.buffer(4.5),predicate='intersects').size,i
    assert not tree.query(Point(-312.8,-714).buffer(1.6),predicate='intersects').size
    print(f"N building: {len(hall['roof_triangles'])} ground shell triangles, "
          f"{len(hall['verts'])//3} triangles total. Sky aperture and traversal OK.")
    print(f"{len(footprints)} site footprints (bed grouped); {len(items)} instances. "
          "Site separation and map-centreline clearance OK.")
    for rec in nodes[idx:]:
        if 'parked' in rec:print(rec['id'],rec['parked'])


if __name__=='__main__':
    verify()
