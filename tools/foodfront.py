"""Two-tier forecourt, entrance portico and curb fittings at Yuanyao Road.

The 2014 front photograph is used for forms. Positions of the benches,
crosswalks, two flower lights and shrub beds come from the 2021 drone pass.
No static photo or video is sampled by a runtime material.
"""
from math import ceil,cos,sin,pi,tau,hypot,atan2
from random import Random
import numpy as np
from shapely.geometry import Point,Polygon,LineString
from shapely.geometry.polygon import orient
from buildkit import node,box,solid,cyl,quad,beam,sign,ground,frame,tri
from junction import xy,uv,C,S,TURN,level,A,B,DOOR,STAIRS,area,ORIGIN

GRANITE='c8bfb0'
CAP='e6dace'
EDGE='877c6d'
BRONZE='4e4b45'
HEDGE='628433'
AX=18.25

class Work:
    def __init__(self,o):
        self.x,self.y,self.z=o['pos']
    def pt(self,u,v,h=0.):
        a,b=xy(u,v)
        return a-self.x,level(v)+h-self.y,b-self.z
    def slab(self,u,v,h,w,z,d,tone,kind=12,block=False,rot=0.):
        box(*self.pt(u,v,h),w,z,d,tone,kind,TURN+rot)
        if block:solid(*self.pt(u,v,h),w,z,d,TURN+rot)
    def shaft(self,u,v,h,r,l,tone,b=12):
        cyl(*self.pt(u,v,h),r,l,tone,b)
    def line(self,a,b,n,tone):
        beam(self.pt(*a),self.pt(*b),n,tone,8)
    def stair(self,k,left,right):
        start,end,low,high,n=STAIRS[k]
        width=right-left
        # Lip and mineral speckle are actual geometry. Divide the long
        # stair into joints; the walking plane itself is junction.grades.
        count=max(2,round(width/1.54))
        for j in range(n):
            u=start+(end-start)*j/n
            depth=(end-start)/n
            h=low+(high-low)*(j+1)/n+.021
            for f in range(count):
                x=left+width*(f+.5)/count
                self.slab(u+depth/2,x,h-.142,depth+.002,.285,width/count-.006,
                          (GRANITE,'c5bcaf','cac0b1','cfc3b4')[(f*7+j)%4])
                self.slab(u+.029,x,h-.008,.086,.022,width/count-.006,'e3d6c6')
                self.slab(u-.002,x,h-.045,.007,.022,width/count-.006,EDGE)
        if k==0:
            self.slab(start-.031,(left+right)/2,.009,.166,.032,width,'777871',12)
            for j in range(ceil(width*7.8)):
                self.slab(start-.031,left+j*.128,.025,.12,.003,.029,'4f5351',0)
        if k==2:
            for v in [left-.236,right+.236]:
                # Raked cheekwall with continuous pale granite coping.
                for x in range(12):
                    p=start+(end-start)*(x+.5)/12
                    h=low+(high-low)*(x+.5)/12
                    self.slab(p,v,h-.098,(end-start)/12+.002,1.04,.457,GRANITE,12,True)
                for q in [-.18,0.,.18]:
                    self.line((start-.082,v+q,low+.453),(end+.043,v+q,high+.453),.128,CAP)
    def step_return(self,u0,u1,v0,v1,y0,y1,along=False):
        n=4
        for j in range(n):
            t=(j+.5)/n
            u=(u0+u1)*.5 if along else u0+t*(u1-u0)
            v=v0+t*(v1-v0) if along else (v0+v1)*.5
            top=y0+(y1-y0)*(j+1)/n+.026
            self.slab(u,v,top-.148,abs(u1-u0)/(1 if along else n),.296,abs(v1-v0)/(n if along else 1),GRANITE)

def rounded(x,z,w,d,r):
    return area(x+r,z+r,x+w-r,z+d-r).buffer(r,quad_segs=8)

def planter(site,poly,foot,high,top,seed,thick=.144):
    """Offset rings follow the rounded corner radius instead of overlapping boxes."""
    rng=Random(seed)
    ring=orient(poly,1)
    low=min(.0,foot-.67)
    def level_at(p,y):
        return level(uv(*p)[1])+y-site.y
    def pos(p,y):
        return p[0]-site.x,level_at(p,y),p[1]-site.z
    for edge,bottom,roof,color in [(ring,low,foot+.013,GRANITE),(ring.buffer(.033),foot-.065,foot+.014,CAP)]:
        outline=list(edge.exterior.coords)
        for p,q in zip(outline,outline[1:]):
            quad(pos(p,bottom),pos(q,bottom),pos(q,roof),pos(p,roof),color,12)
        # Convex beds only.
        for p,q in zip(outline,outline[1:]):tri(pos(p,roof),pos(q,roof),pos(edge.centroid.coords[0],roof),color,12)
    hedge=orient(ring.buffer(-thick),1).exterior
    n=ceil(hedge.length/.26)
    mass=[]
    for j in range(n):
        p=hedge.interpolate(j*hedge.length/n)
        near=hedge.interpolate((j*hedge.length/n-.071)%hedge.length)
        nxt=hedge.interpolate((j*hedge.length/n+.071)%hedge.length)
        theta=atan2(nxt.y-near.y,nxt.x-near.x)
        out=(sin(theta),-cos(theta)) if hedge.is_ccw else (-sin(theta),cos(theta))
        def shift(q,h):
            return pos((p.x+out[0]*(q+rng.uniform(-.023,.023)),p.y+out[1]*(q+rng.uniform(-.022,.022))),h)
        delta=top-foot
        mass.append([shift(-.021,foot),shift(.048,foot+.39*delta),
                     shift(.032,foot+.73*delta),shift(-.037,top-.065+rng.uniform(-.023,.024)),
                     shift(-.174,top+rng.uniform(-.037,.039))])
    green=['4f7428','567b30','4e7926','557d2f','628431']
    middle=pos(poly.centroid.coords[0],top+.034)
    for j in range(n):
        p,q=mass[j-1],mass[j]
        for a in range(4):
            quad(p[a+1],q[a+1],q[a],p[a],green[rng.randrange(4)],4)
        tri(q[-1],p[-1],middle,green[4],4)
    # Use small sparse sprays along the top and margin. The interior is
    # an opaque volume; back-facing leaf cards never expose an empty box.
    for j in range(n):
        anchor=mass[j][3]
        for _ in range(7):
            center=(anchor[0]+rng.uniform(-.108,.108),anchor[1]+rng.uniform(-.08,.105),anchor[2]+rng.uniform(-.108,.108))
            yaw=rng.uniform(0,tau)
            a=rng.uniform(.033,.072)
            pts=[(center[0]-a*cos(yaw),center[1]-.018,center[2]-a*sin(yaw)),
                 (center[0]+.48*a*sin(yaw),center[1]+.014,center[2]-.48*a*cos(yaw)),
                 (center[0]+a*cos(yaw),center[1]+.04,center[2]+a*sin(yaw)),
                 (center[0]-.48*a*sin(yaw),center[1]-.01,center[2]+.48*a*cos(yaw))]
            quad(*pts,rng.choice(['6f903e','5b8437','477324','82a241']),4)
    xmin,zmin,xmax,zmax=poly.bounds
    # Fill narrow strips parallel to the plan. Step them back at rounded
    # ends to avoid an invisible square corner outside the planting.
    local=[uv(x,z)for x,z in poly.exterior.coords]
    left,bottom=np.min(local,axis=0)
    right,north=np.max(local,axis=0)
    intervals=max(1,round((right-left)/.55))
    for i in range(intervals):
        x=left+(i+.5)*(right-left)/intervals
        s=poly.intersection(LineString([xy(x,bottom-.5),xy(x,north+.5)]))
        if s.length<.025:continue
        z=uv(*s.centroid.coords[0])[1]
        solid(*site.pt(x,z,(top+low)*.5), (right-left)/intervals+.008,top-low,s.length,TURN)
    # Stone blocks have expansion joints only above the path.
    if foot>high+.05:
        line=poly.exterior
        for k in range(int(line.length/1.43)):
            q=line.interpolate(k*1.43).coords[0]
            beam(pos(q,high-.04),pos(q,foot-.067),.008,'a29281',5)

def bin_pair(site,u,v,h):
    for s in (-1,1):
        x=u+s*.27
        site.slab(x,v,h+.446,.518,.785,.435,'303741',0)
        site.slab(x,v-.222,h+.448,.465,.617,.025,'e9b536' if s==1 else '286197',0)
        site.slab(x,v-.184,h+.83,.486,.096,.106,'151f24',0)
        site.slab(x,v,h+.932,.57,.113,.56,'39434b',0)
    site.slab(u,v,h+.061,1.19,.105,.57,'303a42',0)
    solid(*site.pt(u,v,h+.464),1.14,1.,.55,TURN)
    site.slab(u,v-.343,h+.492,.043,.871,.064,'3f4041',0)

def strip_plate(site,post,hs):
    """Direction blades in both languages, lower band kept horizontal."""
    u,v=post
    site.shaft(u,v,hs*.5,.045,hs+.15,'777d7f')
    solid(*site.pt(u,v,hs/2),.118,hs,.114,TURN)
    site.shaft(u,v,hs+.084,.061,.082,'8b8b84')
    for yaw,dx,dz,label,en in [(TURN, .813,.0,'远  遥  路','YUANYAO   ROAD'),(TURN+pi/2,0.,.72,'学  子  路','XUEZI   ROAD')]:
        W=1.63 if dx else 1.44
        y=hs-.226 if dx else hs-.714
        site.slab(u+dx,v+dz,y,W,.507,.055,'ece9de',0,False,yaw-TURN)
        site.slab(u+dx,v+dz,y+.075,W+.004,.354,.082,'214998',0,False,yaw-TURN)
        for direction in (1,-1):
            def at(h,offset):
                a,b=site.pt(u+dx,v+dz,0)[::2]
                return a-sin(yaw)*offset*direction,site.pt(u+dx,v+dz,y+h)[1],b+cos(yaw)*offset*direction
            angle=yaw+(0 if direction==1 else pi)
            sign(label,*at(.077,.047),.219,'f7f6ee',angle)
            sign(en,*at(-.174,.036),.081,'313d47',angle)

def signs():
    obj=node('yuanyao-sign','学子路与远遥路',*xy(6.24,6.47),'landmark')
    obj.update(reference='358853967/258',landmark_type='junction')
    s=Work(obj)
    strip_plate(s,(5.65,5.93),2.89)
    u,v=11.16,5.24
    s.shaft(u,v,1.517,.044,3.26,'d0d6d5')
    solid(*s.pt(u,v,1.208),.11,2.75,.11,TURN)
    for z,r,col in [(.0,.44,'c4caca'),(-.036,.414,'b82c3c'),(-.075,.354,'18479c')]:
        frame(s.pt(u,v+z,2.88),s.pt(u,v+z-.03,2.88),r,r,col,38,0)
    for d in (-1,1):
        s.line((u-.251,v-.128,2.88+d*.25),(u+.251,v-.128,2.88-d*.25),.039,'bb2333')
    s.slab(u,v,2.288,.905,.214,.06,'f2f1dd',0)
    sign('禁止停车',*s.pt(u,v-.036,2.288),.131,'374653',TURN)
    s.shaft(5.035,39.77,1.42,.038,3.049,'347da0')
    s.slab(5.035,39.77,2.635,.787,.766,.066,'eeeee5',0)
    s.slab(5.035,39.7,2.635,.741,.726,.083,'285396',0)
    sign('P',*s.pt(5.035,39.653,2.653),.54,'fffefe',TURN)
    solid(*s.pt(5.035,39.77,1.52),.103,3.2,.104,TURN)

def build(place,paint):
    o=node('food_yard','学子餐厅前庭',*xy(14.,AX),'landmark')
    o.update(reference='358853967 04:15–04:20, 2014 facade photo, campus testimony',
             landings=[A,B,DOOR],flights=[list(row)for row in STAIRS],post_count=2)
    s=Work(o)
    paint(area(4.53,4.35,32.34,41.6),15)
    paint(area(6.32,6.27,27.41,7.34),9)
    paint(area(6.15,14.021,27.895,14.19),9)
    paint(area(6.15,22.19,27.895,22.36),9)
    paint(area(6.16,36.41,23.,36.62),9)
    # No island across the Dorm 9 axis. Keep the actual stair flight
    # between both hedge returns, independent of their corner radii.
    beds=[
        (rounded(4.61,4.85,7.32,2.65,1.17),.17,.0,1.06,.093),
        (rounded(4.63,20.74,1.829,5.76,.64),.872,A,1.47,.129),
        (rounded(4.66,37.88,1.814,2.08,.46),.896,A,1.391,.17),
        (rounded(10.061,8.26,8.799,4.42,1.32),B+.18,A,B+.866,.168),
        (rounded(10.061,23.418,8.769,4.65,1.42),B+.18,A,B+.861,.172),
        (rounded(12.13,34.42,5.7,2.01,.92),B+.12,A,B+.736,.162),
        (rounded(25.56,11.51,2.88,1.14,.49),DOOR+.047,B,DOOR+.508,.164),
        (rounded(25.56,23.91,2.88,1.11,.49),DOOR+.047,B,DOOR+.521,.164)]
    for j,(poly,cap,foot,top,w) in enumerate(beds):
        paint(poly,13)
        planter(s,poly,cap,foot,top,440+j,w)
    for l,r in [(7.61,20.71),(26.53,37.82)]:s.stair(0,l,r)
    s.step_return(12.07,24.34,4.389,6.21,.0,A,True)
    for l,r in [(12.695,23.399),(28.12,34.33)]:s.stair(1,l,r)
    s.stair(2,13.07,23.43)
    for x,y in [(10.61,11.74),(11.39,27.14)]:
        place('plaza_light',*xy(x,y),1.,TURN)
    bin_pair(s,11.581,13.08,A)
    bin_pair(s,8.02,35.64,A)
    for l,r in [(-6.6,11.95),(24.05,40.67)]:
        p=rounded(-9.79,l,1.28,r-l,.446)
        paint(p,13)
        planter(s,p,.073,-.1,.66,int(116-l),.092)
    # West footway remains continuous opposite the T junction. The frame
    # shows three tree roots on the left but open stone steps on the right.
    for u,v in [(-5.44,-2.94),(-5.47,1.51),(-5.73,7.09),(-5.64,12.91),(-5.63,22.41),(-5.67,27.86),(-5.65,33.42),(-5.65,39.3)]:
        x,z=xy(u,v)
        place('tree',x,z,1.043+sin(v)*.107,v*2.5)
        paint(area(u-.70,v-.73,u+.70,v+.73),13)
        y=ground(x,z)-s.y
        solid(x-s.x,y+1.5,z-s.z,.454,3.63,.454,TURN)
        for side in [-1,1]:
            box(x-s.x+side*.682,y-.04,z-s.z,.081,.156,1.417,'ccc6b7',12,TURN)
            box(x-s.x,y-.04,z-s.z+side*.68,1.305,.166,.081,'d8d4c7',12,TURN)
    for v in [3.02,12.03,29.1]:place('avenue_light',*xy(-5.12,v),.924,TURN)
    for x,v in [(-11.52,-.82),(-11.48,.64),(-11.42,2.29),(-11.21,4.22),(-11.33,5.631)]:
        place('northcycle',*xy(x,v),1.,.164)
        s.slab(x,v,.24,.62,.5,.041,'5d6562',0,True)
    # The line of parked two-wheelers is scenery, never part of the
    # principal circulation strip. Anchor on the apartment side.
    for i,v in enumerate([1.8,6.92,13.5]):
        x,z=xy(-4.031,v)
        place(['northbike_dark','northcycle','northbike_dark'][i],x,z,1.,-pi/2+.175-.19*i)
        y=ground(x,z)-s.y
        solid(x-s.x,y+.4,z-s.z,.568,1.03,1.739,TURN)
    # Physical coping along the rounded corner, no plant in the carriageway.
    for q in [0,1,2]:
        x,z=xy(6.27+q*2.46,-4.17)
        cyl(x-s.x,ground(x,z)+.107-s.y,z-s.z,.061,.214,'28493e',12)
        for j in range(5):
            r=lambda n:.154*cos(n*pi/10.)
            cyl(x-s.x,ground(x,z)+.204+.0235*j-s.y,z-s.z,r(j),.024,'204739',12,r(j+1))
        solid(x-s.x,ground(x,z)+.157-s.y,z-s.z,.224,.39,.226)
    for j in range(6):
        paint(area(7.71+j*.877,-3.37,8.15+j*.877,2.94),6)
    # A gravel expansion band and an inset gully cross this junction.
    for v in [-4.658,-4.495]:
        paint(area(4.747,v,16.,v+.136),17)
    for v in [6.93,20.31]:
        s.slab(4.68,v,.036,.204,.042,.37,'797971')

def approach(o):
    """The ground-level plaza belongs to the city. The central canopy and
    gallery are children of the actual cafeteria so the full part moves."""
    from facades import Wall
    from addresses import B as footprints,DINING
    a,b=list(orient(footprints[DINING].simplify(.35),1).exterior.coords)[10:12]
    w=Wall(a,b,o['pos'][0],o['pos'][2])
    center=w.length/2
    # Broad shallow arch and glazed, three-part vestibule. Keep exactly
    # one text anchor on the normal passing through the Ninth door.
    def height(x):return 3.211+.719*(1.-(x/5.49)**2)
    for j in range(52):
        a=(j/26.-1.)*5.49
        b=((j+1)/26.-1.)*5.49
        A,B=height(a),height(b)
        for s,t,shade in [(.838,4.773,'485859'),(4.773,4.928,'617279')]:
            quad(w.pt(center+a,A,t),w.pt(center+b,B,t),w.pt(center+b,B,s),w.pt(center+a,A,s),shade,0)
            quad(w.pt(center+a,A-.147,s),w.pt(center+b,B-.147,s),
                 w.pt(center+b,B-.147,t),w.pt(center+a,A-.147,t),'565f60',0)
        quad(w.pt(center+a,A,4.928),w.pt(center+b,B,4.928),w.pt(center+b,B-.169,4.928),w.pt(center+a,A-.169,4.928),'c7c8c1',0)
        if j%4==0:beam(w.pt(center+a,A-.183,4.776),w.pt(center+a,A-.183,1.074),.047,'abb5ad',8)
    # Soffit ribs, clerestory and narrow lights follow the curvature.
    # Leave the original ten-leaf span unobstructed and avoid a second
    # full-width sign. Lighting and panel dimensions are estimates.
    for j in range(13):
        a=-5.49+j*10.98/13
        b=a+10.98/13
        for depth in (2.1,3.32,4.61):
            beam(w.pt(center+a,height(a)-.186,depth),
                 w.pt(center+b,height(b)-.186,depth),.048,'677174',5)
        frame(w.pt(center+a,height(a)-.091,4.965),
             w.pt(center+b,height(b)-.091,4.965),.034,.034,'ffd38a',6,22)
    for side in (-1,1):
        x=center+side*5.2
        for d in (2.11,4.43):
            for y,size,tone in ((.43,.14,GRANITE),(height(5.2)-.19,.119,EDGE)):
                w.slab(x,y,.342,size,.346,tone,d,12)
    for j in range(5):
        x=center+(j-2)*2.015
        w.slab(x,3.106,1.84,.049,.281,'fff0ce',1.883,22)
        w.slab(x,3.22,2.008,.1,.173,'c2c1b6',1.714,12)
    for sign0 in [-1,1]:
        for q in (2.11,4.43):
            x=center+sign0*5.2
            h=height(5.2)
            beam(w.pt(x,-.08,q),w.pt(x,h,q),.128,'b3b4ac',12)
            solid(*w.pt(x,h/2,q),.271,h+.25,.278,w.angle)
        w.slab(center+sign0*5.528,2.06,.74,5.18,2.356,'dacbac',2.0,17)
    for j in range(10):
        x=center+(j-4.5)*1.007
        w.slab(x,1.614,1.004,2.368,.128,'172f3a',1.52,43)
        for r in [-.49,.49]:
            w.slab(x+r,1.614,.043,2.377,.068,'82939a',1.631)
        for y in [.441,1.383,2.781]:
            w.slab(x,y,1.001,.067,.069,'8a9ca4',1.636)
        w.slab(x,1.498,1.,.127,.056,'1f487b',1.679)
        if 1<=j<9:
            off=.366*(-1 if j%2 else 1)
            beam(w.pt(x+off,1.081,1.804),w.pt(x+off,1.846,1.804),.025,'d2d6d5',8)
            for y in [1.15,1.78]:beam(w.pt(x+off,y,1.61),w.pt(x+off,y,1.804),.019,'b5bdbe',6)
    for k in range(6):
        span=1.647
        w.slab(center+(k-2.5)*span,2.954,span-.05,.321,.054,'213d43',1.542,1)
    # 04:18.83 shows pale letters fixed to an open horizontal grille,
    # suspended by angled ties rather than painted on a filled board.
    for t in (-4.598,-2.311,0.,2.311,4.598):
        beam(w.pt(center+t,6.949,1.136),w.pt(center+t,3.99,4.674),.037,'626962',8)
        beam(w.pt(center+t,height(t)-.047,4.659),w.pt(center+t,5.058,4.659),.044,'747a7e',8)
    for j in range(10):
        w.slab(center,3.977+j*.122,9.279,.039,.098,'556167',4.657,12)
    for y in (3.932,5.12):
        w.slab(center,y,9.386,.052,.138,'49545b',4.657,12)
    # Individual spotlights grazing the freestanding grille.
    for k in range(-2,3):
        x=center+k*2.16
        w.slab(x,5.216,.27,.15,.448,EDGE,4.81,12)
        w.slab(x,5.124,.208,.042,.191,'fff0cc',4.939,22)
    sign('学  子  餐  厅',*w.pt(center,4.516,4.778),.919,'f4f2e9',w.angle+pi)
    solid(*w.pt(center,1.51,1.37),10.52,5.32,.401,w.angle)
    # Recessed open gallery set forward of the glass, three floors. No
    # fictional interior. The railing occupies the opening in front.
    for row in range(1,4):
        floor_y=[0.,5.315,9.862,14.214][row]
        h0=5.197 if row==1 else floor_y+.14
        width=10.51
        for j in range(7):
            x=center+(j-3)*1.492
            w.slab(x,(h0+floor_y+3.146)*.5,1.473,floor_y+3.146-h0,.122,'23363e',1.063,1)
            for edge in [-.71,.71]:
                w.slab(x+edge,(h0+floor_y+3.146)*.5,.056,floor_y+3.146-h0,.068,'8a959b',1.16)
        w.slab(center,floor_y+3.055,width-.36,.089,.344,'f7d797',1.426,22)
        w.slab(center,floor_y+2.982,width-.33,.082,.292,'8b8578',1.485,12)
        if row>1:
            w.slab(center,floor_y,width,.272,1.67,'e6dac3',1.813,17)
            w.slab(center,floor_y+.149,width+.05,.045,1.745,'c9c5bd',1.85)
            for y,r in ((.424,.019),(.876,.019),(1.134,.027)):
                beam(w.pt(center-width/2,floor_y+y,2.597),w.pt(center+width/2,floor_y+y,2.597),r,'707b80',8)
            for j in range(26):
                x=center+(j-12.5)*.41
                beam(w.pt(x,floor_y+.12,2.598),w.pt(x,floor_y+1.144,2.598),.019,'687881',6)
        for side in [-1,1]:
            x=center+side*5.545
            w.slab(x,floor_y+1.384,1.37,4.836,2.194,'efdfbd',1.727,17)
        w.slab(center,floor_y+3.279,10.49,.479,1.926,'dccead',1.841,17)
    w.slab(center,o['cap_y']-.55,12.7,1.38,3.3,'e8e5d7',1.43,17)
    o['reference']='route across dorm 9 + 2021 04:15–20, 2014 front view'


def curb_seat():
    # 04:12 shows a backless, gently hollowed red slat seat on cast-iron feet.
    # The separate garden chair prototype is retained in parks and on the hill.
    node('curb_seat','学子路 · 铸铁脚木条凳',0.,0.,'prototype')
    dark='293138'
    def seat(z):return .436+.535*z*z
    for j in range(-3,4):
        z=j*.0734
        for a in range(2):
            t0=z-.032+a*.032
            t1=t0+.032
            y0=seat(t0)
            y1=seat(t1)
            points=[(-.911,y0,t0),(-.911,y1,t1),(.911,y1,t1),(.911,y0,t0)]
            quad(*points,['7d3525','963b2c','9d4933'][(j+3)%3],28)
        box(0,seat(z)-.021,z,1.814,.032,.065,'812c21',28)
        for x in [-.677,.677]:cyl(x,seat(z)+.0016,z,.008,.0037,'87796e',7)
    for x in [-.677,.677]:
        for s in [-1.,1.]:
            box(x,.017,.192*s,.136,.053,.134,dark)
            def point(t):
                return (x,.438*t+.018,s*(.181-.122*sin(pi*t)+.047*t*t))
            for j in range(10):
                beam(point(j/10),point((j+1)/10),.024,dark,8)
            beam((x,.036,.193*s),(x,.367,-.102*s),.018,dark,6)
            for j in [-1,1]:cyl(x+j*.047,.046,.193*s,.014,.017,'454548',6)
        for j in range(-4,4):
            z=j*.063
            beam((x,seat(z)-.044,z),(x,seat(z+.063)-.044,z+.063),.027,dark,8)
    beam((-.691,.235,0),(.691,.235,0),.019,'4f4440',8)
