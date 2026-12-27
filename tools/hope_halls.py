"""Lower Hope Road wings. Reads reference photo 18 and snow movie 09 in plan.
The two or three tall gabled spines have a LOW common circulation base.
The distances to the side windows and the unseen back finishes are estimates.
"""
from math import hypot,atan2,cos,sin,pi
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from buildkit import box,solid,quad,beam,tri,triangle,ground
from roofs import faces
from facades import Wall
from teaching import module
from geo import B
TWELVE=657768306
TIANYA=657768305
IDS=(TWELVE,TIANYA)
BUFF='e8dfcc'
WHITE='f6f5eb'
WALL='f0ecdd'
STONE='b49985'
BRICK='8b544a'
SLATE='354958'
def wings(i,p):
    p=orient(p.simplify(.35),1)
    v=list(p.exterior.coords)
    def along(a,b,at):
        return tuple(a[k]+(b[k]-a[k])*at for k in (0,1))
    if i==TWELVE:
        # Northern and southern ends follow the actual returns of the C.
        a=along(v[0],v[1],.258)
        b=along(v[0],v[1],.741)
        shapes=[[v[0],a,v[10],v[11]],[b,v[1],v[2],v[3]]]
    else:
        g=along(v[11],v[12],.414)
        shapes=[[v[17],v[0],v[1],v[2]],[v[13],v[14],v[5],v[6]],
                [v[11],g,v[9],v[10]]]
    # The two pairs of end corners are on the base ring.
    output=[]
    for r in shapes:
        q=Polygon(r)
        assert q.is_valid and q.area>220,(i,q.wkt)
        output.append(orient(q,1))
    return output

def _window_row(f,h0,h1,idx,count,front):
    # Central vertical slit on each gable, paired rows on the long walls.
    pitch=f.length/count
    for j in range(count):
        w=min(2.39,pitch*.644)
        y=(h0+h1)/2
        u=(j+.5)*pitch
        is_top=idx==5
        width=1.467 if front else w
        high=(h1-h0)*(.65 if front else .55)
        tone=['2b424d','364956','2e444e','43505c','425461'][(idx*7+j*3)%5]
        module(f,u,y,width,high,2 if not front else 1,tone,.299)
        if is_top:
            for k in range(12):
                def p(k,r):
                    t=k*pi/12
                    return f.pt(u+width*.5*r*cos(t),y+high*.28+.69*r*sin(t),.312)
                tri(f.pt(u,y+high*.28,.319),p(k,1.),p(k+1,1.),tone,1)
                quad(p(k,1.),p(k+1,1.),p(k+1,1.186),p(k,1.186),WHITE)
                if not front and k==0:
                    f.slab(u,y+high*.28,width+.12,.068,.121,'a6b1ad',.366)
        if not front and idx<5 and (j+idx)%4==0:
            f.slab(u+w*.38,y-.626,.678,.533,.441,'b8b9ae',.439)
            for z in range(4):f.face(u+w*.38,y-.777+z*.085,.536,.023,SLATE,.669)

def _pediment(f,z):
    a,b=f.pt(.44,z,.327),f.pt(f.length-.44,z,.327)
    peak=f.pt(f.length*.5,z+3.244,.327)
    for v in (.326,-.27):
        tri(f.pt(.44,z,v),f.pt(f.length-.44,z,v),f.pt(f.length*.5,z+3.244,v),BUFF)
    for side in (1,-1):
        end=f.length-.44 if side>0 else .44
        quad(f.pt(end,z,-.27),f.pt(end,z,.327),peak,f.pt(f.length*.5,z+3.244,-.27),'a7a7a3')
        beam(f.pt(end,z,.424),f.pt(f.length*.5,z+3.244,.424),.137,WHITE,6)
    f.slab(f.length*.5,z+.038,f.length+.41,.327,.803,WHITE,.268)
    tri(f.pt(2.15,z+.396,.351),f.pt(f.length-2.15,z+.396,.351),f.pt(f.length*.5,z+2.612,.351),'dbd6c8')

def upper(o,i,p,x,z,low):
    wings0=wings(i,p)
    height=low*3.
    o['upper_tiers']=[]
    o['evidence']='Aerial 18 / 358853967 04:31 and 04:59 / snow-mov 09'
    o['fidelity']='gabled wings above low common gallery'
    o['roofline']=height
    for wing in wings0:
        lo=low-.024;hi=height
        ucols=list(wing.exterior.coords)
        start=len(o['verts'])
        cap=[[(a-x,b-z) for a,b in face] for face in faces(wing)]
        for f in cap:tri(*[(a,hi,b)for a,b in f[::-1]],'a19b92')
        for f in cap:tri(*[(a,lo,b)for a,b in f],'d4d4c2')
        for a,b in zip(ucols,ucols[1:]):
            u,v=a[0]-x,a[1]-z
            y,w=b[0]-x,b[1]-z
            quad((y,lo,w),(u,lo,v),(u,hi,v),(y,hi,w),WALL,17)
        o['upper_tiers'].append(dict(roof_triangles=cap,base_y=lo,cap_y=hi,
                            start=start,count=len(o['verts'])-start))
        for j,(a,b) in enumerate(zip(ucols,ucols[1:])):
            f=Wall(a,b,x,z)
            width=f.length
            # Both wings have a restrained gable on their outward ends.
            front=(j in [0,2])
            count=1 if front else max(3,round(width/3.63))
            if front:
                _pediment(f,height)
                for sign0 in (-1,1):
                    for off in (.166,.409):
                        f.slab(width*(.5+sign0*off),height*.664,.669,height*.69,.437,WHITE,.191)
                    for n in (2,4,5):f.slab(width*(.5+sign0*.39),height*n/6,.943,.248,.496,WHITE,.239)
                f.face(width*.5,height*.667,2.88,height*.668,'dddbd3',.009,17)
            else:
                for y in (height-.291,low+.133):
                    f.slab(width*.5,y,width+.07,.255,.497,WHITE,.254)
                for k in range(count+1):
                    if k%3==0 or k==count:
                        f.slab(width*k/count,hi*.66,.369,hi*.677,.575,WHITE,.21)
                if width>39.:
                    for s in [-1,1]:
                        beam(f.pt(width*.5+s*6.,height,.139),f.pt(width/2,height+1.8,.139),.133,WHITE)
                    tri(f.pt(width*.5-6,height,.131),f.pt(width*.5+6,height,.131),f.pt(width/2,height+1.8,.131),WALL)
            for level in range(2,6):
                _window_row(f,hi*level/6,hi*(level+1)/6,level,count,front)
            f.slab(width*.5,hi-.044,width+.29,.495,.634,WHITE,.18)
            angle=f.angle
            solid(*f.pt(width*.5,hi+.02,0),width+.2,.719,.5,angle)
    corners=list(p.exterior.coords)
    for j,(a,b) in enumerate(zip(corners,corners[1:])):
        f=Wall(a,b,x,z);L=f.length
        f.slab(L/2,low-.067,L+.267,.263,.49,'ebede2',.127)
        # Slab-on-grade skirt and regular bays: the circulation core is
        # visibly lower than the gabled ends through the trees.
        f.slab(L/2,1.469,L+.073,4.581,.203,BRICK,-.014)
        for k in range(5):
            f.slab(L/2,.426+.61*k,L,.048,.118,'ba8b75',.1)
        if L<5:continue
        n=max(1,round(L/3.82))
        for k in range(n):
            u=(k+.5)*L/n
            if i==TWELVE and j==0 and abs(u-L*.52)<4.55:continue
            for level in (0,1):
                if level==0 and f.level>1.:continue
                module(f,u,1.897+level*low*.5,min(2.311,.632*L/n),1.725,2,
                       '243645' if (k+level)%3 else '3b4854',.348)
        if i==TWELVE and j==0:
            f.slab(L*.521,3.442,8.899,7.51,.756,'89443a',.054)
            f.slab(L*.521,6.813,9.20,.432,.995,'ad564a',.218)
    o['decor_end']=len(o['verts'])
    if i==TWELVE:
        from entries import decorate
        decorate(o,i,p,x,z,low,2)
