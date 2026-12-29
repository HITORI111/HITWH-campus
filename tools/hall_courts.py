"""H rear elevations and two different rear courts.

The main room grid and local terrain datum remain unchanged. The flight
at 56.4 seconds resolves the west inner parking row, an eastern gabled
return, several rooftop units and a small door at the lower level.
"""
from architecture import *
from hall import CREAM,WHITE,GLASS,IVORY,TRIM,BRONZE,SOCKET,BAND,window,fan
from quarters_detail import register,pipe,condenser
from random import Random
GREY='879095'
GUTTER='abb1b3'
LIME='d4d4ce'
STRIP=(.666,1.55)

def wall(o,a,b,h):
    x,y,z=o['pos']
    return Skin(dict(o,cap_y=h,roofline=h,levels=5),0,[(x+a[0],z+a[1]),(x+b[0],z+b[1])])

def gable(f,w,h):
    mid=f.c
    tri(f.pt(mid+w*.499,h,.692),f.pt(mid-w*.499,h,.692),f.pt(mid,h+1.631,.692),CREAM,17)
    for s in (-1.,1.):
        v=mid+s*w*.505
        quad(f.pt(v,h+.086,-.28),f.pt(v,h+.086,.871),
             f.pt(mid,h+1.747,.871),f.pt(mid,h+1.747,-.28),TRIM,12)
        for dy,r in [(0.,.115),(-.16,.071)]:
            beam(f.pt(mid,h+1.679+dy,.928),f.pt(v,h+dy,.928),r,WHITE,5)
    f.slab(mid,h,w+.581,.249,1.108,WHITE,.429,17)

def north_end(o,x,z,h,side):
    f=wall(o,(x-11,z),(x+11,z),h)
    # Five upper bays, angular blind returns and a small arched lower door.
    # The eastern end is visible frontally in 56.4. Keep its counterpart
    # independently parameterised on the heavily obscured west wing.
    columns=5 if side>0 else 6
    pitch=(f.length-1.754)/columns
    for j in range(columns):
        u=.877+(j+.5)*pitch
        for i in range(5):
            if i==0 and j==2:continue
            window(f.pt,u,1.864 if side>0 else 1.802,2.51+4.316*i,2.42,
                   GLASS[(i*7+3*j)%len(GLASS)],.129,.173)
        if j and side>0:
            v=u-pitch*.5
            f.slab(v,15.529,.963,13.043,.91,WHITE,.353,17)
            f.slab(v,15.529,.554,12.773,1.132,IVORY,.405,17)
            for y,w in [(9.12,1.521),(9.475,1.207),(21.63,1.276),(22.,1.579)]:
                f.slab(v,y,w,.34,1.219,WHITE,.583,17)
        if j in (1,3):condenser(f,u+.617,8.474,.249)
    if side>0:gable(f,14.28,h+.391)
    for u in (.416,f.length-.416):pipe(f,u,.169,h,.334)
    door=.877+2.5*pitch
    f.slab(door,1.641,2.229,3.553,.346,'817b6c',.127,17)
    doors(f,door,.11,1.841,2.742,2,.362)
    fan(f.pt,door,2.877,1.038,.681,.381,'243e43')
    for s in (-1,1):
        f.slab(door+s*1.186,1.566,.197,3.082,.372,WHITE,.351,17)
    f.slab(door,.033,2.968,.205,1.373,'bfb8a5',.689,12)
    solid(*f.pt(door,1.612,.199),2.45,3.749,.51,f.angle)

def rear(o):
    # Split at the actual junction with the stem. No windows behind
    # the stem wall. Each side has its own rhythm of larger stair lights.
    for side,a,b in [(-1.,-58.,-11.),(1.,12.,58.)]:
        f=wall(o,(a,2.),(b,2.),31.78)
        n=15
        pitch=(f.length-.636)/n
        for j in range(n):
            u=.318+(j+.5)*pitch
            for r in range(7):
                y=2.651+4.341*r
                if r==0 and j==1 and side>0:continue
                window(f.pt,u,1.942 if r else 1.861,y,2.234 if r else 2.083,
                       GLASS[(j*7+r+3)%len(GLASS)],.112,.142)
                if r in (3,4,5) and j in ([2,11]if side<0 else [4,9,13]) and (r+j)%3:
                    condenser(f,u+.394,y-1.61,.146)
            if j in (0,4,10,13):
                pipe(f,u-pitch*.427,.31,31.742,.371)
        if side>0:
            u=.318+1.5*pitch
            doors(f,u,.319,2.062,2.763,2,.326)
            f.slab(u,3.323,2.661,.197,1.558,WHITE,.683,17)
            f.slab(u,.117,2.786,.32,1.616,TRIM,.786,12)
            f.slab(u,.041,2.891,.153,2.326,IVORY,1.187,12)
            solid(*f.pt(u,1.519,.267),2.131,3.22,.383,f.angle)
        for u in (.16,f.length-.16):f.slab(u,15.74,.302,31.799,.467,WHITE,.167,17)
        f.slab(f.c,4.689,f.length,.179,.367,IVORY,.164,17)
        f.slab(f.c,31.,f.length,.331,.474,TRIM,.151,12)
        for j in range(6):
            x=.99+f.length*j/6.1
            register(f,x,.764,1.318,.496,.219)
    # A bank of small plant units on the return, visible even in winter.
    for k,z in enumerate([-9.86,-13.263,-18.761]):
        box(.383,22.921,z,3.129,.611,2.743,TRIM,12)
        box(.383,23.712,z,2.87,1.272,2.417,'c6c7bb',17)
        for dx in (-.686,.686):
            for dz in (-.556,.556):
                cyl(.383+dx,24.391,z+dz,.447,.13,'4e5657',16,kind=12)
                for j in range(6):
                    a=j*pi/6
                    beam((.383+dx-.398*cos(a),24.474,z+dz-.398*sin(a)),
                          (.383+dx+.398*cos(a),24.474,z+dz+.398*sin(a)),.014,'a4a7a0',4)
        for s in (-1,1):
            for j in range(7):box(.383+s*1.45,23.286+.147*j,z,.066,.074,2.119,GREY,12)
    for x in (-.301,.292,.878):beam((x,23.198,-9.64),(x,23.198,-18.88),.071,GUTTER,8)
    o['north_courts']={'west':'perimeter parking and lawn','east':'side door and court',
                       'control':'aerial 03 and 2021 56.4s, canopy partly obscures both'}

def site(ways,paint,place):
    from north_sites import Site
    asphalt=unary_union([path.buffer(w*.5+.103)for w,path in ways if w>=6])
    def patch(p,k):paint(p.difference(asphalt),k)
    site=Site('rear_courts','主楼 · 两侧后院',9.,-22.,place,paint)
    site.rec['category']='hall_court'
    patch(rect(-49.311,-51.124,-1.94,2.693),14)
    patch(rect(-49.186,-2.277,-1.944,2.063),17)
    patch(rect(-49.11,-42.,-46.347,.075),17)
    patch(rect(-4.696,-49.16,-1.671,.357),17)
    # The nearer lawn has cars on its edge by the wall. Keep the drive
    # around both beds reachable in the measured gap between wings.
    def bed(a,b,c,d,rad):
        p=rect(a+rad,b+rad,c-rad,d-rad).buffer(rad,quad_segs=12)
        patch(p.buffer(.233),9)
        patch(p,0)
        for l,r in zip(p.exterior.coords,p.exterior.coords[1:]):
            x,z=l;u,v=r
            site.part((x+u)*.5,(z+v)*.5,.058,hypot(u-x,v-z)+.031,.16,.174,'b9b8ac',atan2(v-z,u-x))
    bed(-43.647,-20.115,-10.211,-9.888,1.904)
    bed(-44.01,-43.059,-7.241,-37.623,1.273)
    for j in range(18):
        x=-42.735+j*1.964
        place('bush',x,-39.08+.26*sin(j*1.631),.94+.082*cos(j),j*2.43)
    for x,z,k in [(-41.46,-40.89,.58),(-33.16,-40.72,.68),(-24.21,-40.792,.83),
                  (-15.462,-40.73,.711),(-9.263,-40.671,.621)]:
        place('pine',x,z,k,x+.67)
    site.bays(-12.277,-4.653,12,pi/2,{1,2,6,7,9},2.697)
    site.bays(-41.398,-34.268,9,-pi/2,{0,5,7},2.734)
    # Opposite court terminates in a smaller lawn and narrow flight.
    patch(rect(20.834,-7.494,89.67,4.044),14)
    patch(rect(20.929,-47.771,27.061,1.746),15)
    patch(rect(26.75,-44.521,40.115,-38.818),17)
    bed(27.014,-35.275,39.568,-11.176,2.621)
    for k in range(4):
        x=29.87+(k%2)*5.916
        z=-13.66-(k//2)*17.985
        place('pine' if k in (0,2) else 'tree',x,z,.71+.112*k,k*1.171)
    patch(rect(89.05,4.284,103.141,38.708),15)
    site.bays(93.34,8.033,11,0.,{1,2,4,7,9},2.731)
    site.rec['west_walk']=[[-46.04,-24.43],[-6.243,-24.43]]
    site.report()
def prune(instances):
    paths=unary_union([rect(-50.,-9.477,-6.,2.119),rect(-49.287,-37.2,-2.186,-20.683),
          rect(-49.,-44.,-44.,.012),rect(-7.049,-49.,-1.47,-.137),
          rect(21.42,-48.,26.977,.21),rect(23.,-9.,68.,1.974)])
    for key in ['tree','pine','willow','goldleaf','blossom','bush','lamp','gardenlamp','bench','avenue_light']:
        if key not in instances:continue
        instances[key]=[p for p in instances[key] if not paths.contains(Point(p[0],p[2]))]


def wing_faces(o,side,start,end):
    """Long elevations of the two H wings have different exposed lengths.

    The south end is the paired, pedimented facade in aerial 13. Keep its
    axes separate from the classroom returns. Front/side trim and the
    stair lights hidden by foliage are estimates, not surveyed openings.
    """
    outer=80.*side
    inner=58.*side
    # Preserve regular classroom modules between the deeper end piers.
    surfaces=[(outer,start,end,23 if side<0 else 11)]
    if start<2:surfaces.append((inner,start,2.,12))
    surfaces.append((inner,20.,end,5 if side<0 else 6))
    for x,a,b,n in surfaces:
        outside=x==outer
        left,right=((x,a),(x,b)) if (side>0)==outside else ((x,b),(x,a))
        f=wall(o,left,right,22.59)
        dx=(f.length-1.38)/n
        # A single recessed stair light on a long side, in line with
        # the existing transoms. Short inner returns remain regular.
        stairs=([5,17] if n==23 else [n//2]) if n>10 else []
        for k in range(n):
            u=.69+(k+.5)*dx
            if k in stairs:
                f.slab(u,11.1,dx-.18,20.8,.16,'afb4ac',.044,17)
                for s in (-1,1):
                    f.slab(u+s*(dx/2-.13),11.23,.34,21.5,.49,WHITE,.21,17)
            for j in range(5):
                stair=k in stairs
                y=2.48+4.325*j
                width=dx*(.70 if stair else .552)
                height=3.19 if stair else (2.18 if not j else 2.53)
                z=.174 if stair else .096
                window(f.pt,u,width,y,height,GLASS[(k*3+7*j)%len(GLASS)],z,.168)
                if stair:
                    f.slab(u,y-.42,width,.08,.098,BRONZE,z+.065,12)
                if j in (0,4) and not stair:
                    f.slab(u,y+height/2+.176,width+.36,.166,.47,IVORY,.177,17)
            if k and k%4==0:
                f.slab(u-dx*.5,13.03,.423,16.31,.377,WHITE,.18,17)
                for y in (4.96,21.37):
                    f.slab(u-dx*.5,y,.709,.298,.569,IVORY,.229,17)
        for u in (.297,f.length-.297):
            f.slab(u,10.98,.65,22.16,.478,WHITE,.174,17)
            for y in (1.03,4.89,21.401):
                f.slab(u,y,.808,.292,.612,TRIM,.23,12)
        for y,h,d,tone in ((.54,.39,.22,'9b9991'),(4.62,.14,.39,BAND),
                            (4.82,.25,.61,WHITE),(21.32,.19,.47,IVORY)):
            f.slab(f.c,y,f.length,h,d,tone,d*.42,17)
        # No blocked ground-floor passage. The pipes sit on the blank
        # returns, away from the door and parked cars in the two courts.
        if outside:
            for u in (.794,f.length-.794):
                pipe(f,u,.67,22.61,.316)


def clerestory(o):
    """The rear crossbar continues above the lower centre stem (frame 056)."""
    f=wall(o,(-11.,2.),(12.,2.),31.78)
    for j in range(7):
        u=f.length*(j+.5)/7.
        for row in (5,6):
            window(f.pt,u,1.96,2.651+4.341*row,2.234,GLASS[(j*3+row)%9],.112,.142)
    f.slab(f.c,31.,f.length,.331,.474,TRIM,.151,12)
    # Give the tall rear plane a shallow hierarchy, not an invented archway.
    for a,b in ((-58.,-11.),(12.,58.)):
        f=wall(o,(a,2.),(b,2.),31.78)
        for j in (3,7,11):
            u=.318+(f.length-.636)*j/15
            f.slab(u,17.71,.47,25.71,.48,WHITE,.21,17)
            f.slab(u,5.1,.744,.44,.62,IVORY,.29,17)
            f.slab(u,30.42,.776,.307,.607,IVORY,.29,17)
        f.slab(f.c,5.19,f.length,.105,.56,WHITE,.265,12)
        f.slab(f.c,30.72,f.length,.147,.296,BAND,.153,12)
