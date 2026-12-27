"""Existing Liuyuan footprints, apartment balconies, and the garden by the track.
Coordinates below are in the local GIS basis. Import-safe for height baking.
"""
import numpy as np
from shapely import distance,points
from shapely.geometry import box as rect,Polygon,Point,LineString
from shapely.ops import unary_union
from geo import B,roads,pts,w,names
from math import pi,atan2,hypot,sin,cos
from random import Random
ABC=(287735688,287735454,287735855)
D=426959676
LEVELS={ABC[0]:25,ABC[1]:25,ABC[2]:25,D:25}
BASE={ABC[0]:7.53,ABC[1]:8.18,ABC[2]:7.61,D:8.19}
PARK=Polygon(pts(142940651))
PARKING=[Polygon(pts(k)) for k in (1226893280,1226893282)]
avoid=[Polygon(pts(i)).buffer(6.1) for i in LEVELS]+[PARK.buffer(2),*PARKING]
SITE=(-371.2,109.3)
WHITE='e8e6dc'
REVEAL='959a99'
BRICK='99514e'
DARK='343f45'
TEAL='335260'
SILL='dee2de'
def apply():
    for i in LEVELS:
        assert i in B and B[i].is_valid and B[i].equals(Polygon(pts(i)))
        assert names[i].startswith('柳苑小区')

def _ease(v):
    a=np.clip(v,0,1)
    return a*a*(3.-2.*a)

def shape_terrain(h,x,z):
    xx,zz=np.broadcast_arrays(x,z)
    sel=(xx< -326)&(xx> -552)&(zz> -134)&(zz<172)
    X,Z=xx[sel],zz[sel]
    samples=points(X,Z)
    v=h[sel]
    for i,level in BASE.items():
        d=distance(Polygon(pts(i)),samples)
        v+=(level-v)*(1.-_ease((d-2.8)/10))
    # The raised garden and two diagonal approaches. The source image
    # resolves the continuous slope but not a surveyed crest elevation.
    x0,z0=SITE
    rx=(X-x0)/24.
    rz=(Z-z0)/28.
    crown=np.exp(-.53*rx*rx-.64*rz*rz)
    mask=_ease(distance(PARK.boundary,samples)/8.)*(distance(PARK,samples)<1e-5)
    raised=(6.52+1.31*crown+.19*np.sin(.088*(Z-97)))*mask+v*(1.-mask)
    v=raised+(7.87-raised)*(1-_ease((np.hypot(X-x0,Z-z0)-4.9)/9.25))
    h[sel]=v
    return h

def _aperture(f,u,y,span,rise,front,depth,color,frame,glazed,details):
    """Real returns around a recessed glazed opening. Avoid a box per mullion."""
    from buildkit import quad
    lo,hi=u-span*.5,u+span*.5
    bottom,top=y-rise*.5,y+rise*.5
    back=front-depth
    f.face(u,y,span,rise,color,back)
    f.face(u,y,span-.12,rise-.151,glazed,back+.018,1)
    for x in (lo,hi):
        quad(f.pt(x,bottom,front),f.pt(x,top,front),f.pt(x,top,back),f.pt(x,bottom,back),REVEAL)
    for yy,tone in [(top,'858c89'),(bottom,SILL)]:
        quad(f.pt(lo,yy,front),f.pt(hi,yy,front),f.pt(hi,yy,back),f.pt(lo,yy,back),tone)
    for n in range(1,details):f.face(lo+n*span/details,y,.064,rise,frame,back+.039)
    if details>2:
        f.face(u,y+.415,span,.063,frame,back+.041)
        f.face(u,bottom+.117,span,.079,frame,back+.042)

def _face(f,i,h,main,short):
    from buildkit import box,solid
    # Stagger vertical stacks of enclosed balconies. Three darker lower
    # courses and the horizontal cornice near the roof appear in the video.
    L=f.length
    steps=LEVELS[i]
    H=h/steps
    front=.654 if main else .498
    shell=.306
    stacks=(16 if i==ABC[2] else 14) if not short else (6 if L>20 else 4)
    spacing=(L-.66)/stacks
    row=(i%7)*29
    pane=('273d4a','455968','3e5662','30434e','495f69','657582','3c5362')
    # Continuous filler behind apertures. Vertical piers and the strips
    # above and below each opening form the actual outer wall face.
    f.slab(L*.5,(h-1.1)*.5,L+.07,h+1.1,.278,WHITE,.165)
    for k in range(stacks):
        u=.33+spacing*(k+.5)
        mirror=min(k,stacks-1-k)
        balcony=(not short and mirror in (0,3,5,7)) or (short and k==stacks-1 and i!=D)
        wide=balcony and (main or short)
        reveal=(.396 if wide else .198) if main else .089
        depth=front+(.795 if wide else .23 if balcony else .0)
        span=spacing*(.897 if wide else .743 if balcony else .51)
        paneh=1.77 if balcony else 1.56
        strip=(spacing-span)/2.
        for sign in (-1,1):
            du=u+sign*((span+strip)/2.)
            for start,stop,tone in [(-.56,3*H,BRICK),(3*H,h,WHITE)]:
                f.slab(du,(start+stop)*.5,strip+.009,stop-start,depth-shell,tone,(depth+shell)*.5)
        for j in range(steps):
            skin=BRICK if j<3 else WHITE
            low=j*H
            rise=paneh
            top=low+H*.57+rise*.5
            bottom=top-rise
            # Cladding returns include the side of each upper stacked balcony.
            for a,b in [(low,bottom),(top,low+H)]:
                f.face(u,(a+b)*.5,span+.012,b-a+.002,skin,depth)
            glazed=pane[(row+int(k*127+j*51+k*j*13))%len(pane)]
            _aperture(f,u,(top+bottom)*.5,span,rise,depth,reveal,
                      DARK,SILL if balcony else REVEAL,glazed,4 if wide else 2 if not short else 1)
            if wide:
                f.slab(u,bottom-.075,span+.15,.147,.283,SILL,depth+.011)
                f.face(u,bottom-.217,span+.057,.109,'818e91',depth+.015)
            elif main and j>0 and (j*7+5*k+i)%17==0:
                q=k%2-.5
                f.slab(u+q,bottom-.384,.894,.501,.44,'dcddd5',depth+.236)
                f.face(u+q,bottom-.39,.711,.376,'627177',depth+.473)
                for yy in (-.127,-.025,.083):
                    f.face(u+q,bottom-.39+yy,.689,.025,SILL,depth+.477)
        if wide:
            solid(*f.pt(u,h*.5,depth*.53),spacing-.03,h,depth*.968,f.angle)
    for yy,dh,dd,tone in [(.24,.56,.092,'736b64'),(3*H,.251,.21,WHITE),
                            (h-3*H-.11,.179,.047,'b7c0c4'),(h-3*H+.106,.206,.263,WHITE),
                            (h-.101,.376,.357,SILL)]:
        f.slab(L/2,yy,L+.24,dh,.36,tone,front+dd)
    for end in (.134,L-.134):
        f.slab(end,h*.5,.43,h+.34,front+.33,WHITE,.362)
    if not main:return
    # One shared entrance canopy in the front plane. No fabricated signage.
    u=L*.5
    f.slab(u,1.78,4.93,3.73,.47,'5a4641',1.54)
    f.grid(u-1.948,u+1.948,.087,3.291,4,2,q=1.81)
    for side in (-1,1):
        f.slab(u+side*2.288,1.761,.497,3.625,.738,'ac8273',1.59)
        f.slab(u+side*.133,1.254,.049,.698,.09,'dbcfaf',1.917)
    f.slab(u,3.57,6.21,.303,2.783,WHITE,2.53)
    f.slab(u,3.393,6.12,.096,2.67,DARK,2.53)
    solid(*f.pt(u,1.86,1.331),4.942,3.79,1.07,f.angle)

def front(o,i,p,x,z,h):
    from buildkit import box,solid,beam,cyl,quad,tri
    from facades import Wall
    corners=list(p.exterior.coords)
    edges=[Wall(a,b,x,z) for a,b in zip(corners,corners[1:])]
    normal=lambda f:f.dz-f.dx
    # Positive X and positive Z is toward the athletics ground here.
    main=max(edges,key=normal)
    for e in edges:
        _face(e,i,h,e is main,e.length<30)
    q=main.pt
    m=main.length*.5
    d=min(e.length for e in edges)
    # A low enclosed mechanical core, end parapets, recessed roof deck
    # and open frames along the skyline. Shape constrained by aerial 02.
    for side in (-1,1):
        core=m+main.length*.233*side
        box(*q(core,h+1.48,-d*.57),9.3,3.03,7.4,'d3d7d3',0,main.angle)
        box(*q(core,h+3.016,-d*.57),9.69,.261,7.762,WHITE,0,main.angle)
        for k in range(5):
            main.face(core+(k-2)*1.4,h+1.915,1.056,1.12,IRON,-d*.57+3.724)
        end=m+main.length*.394*side
        for k in range(3):
            box(*q(end+(k-1)*3.17,h+1.68,-d*.133),.388,3.82,.45,
                'd5dcd8',0,main.angle)
        box(*q(end,h+3.467,-d*.133),7.08,.39,.674,WHITE,0,main.angle)
        box(*q(end,h+3.471,-d*.293),.382,.421,d*.332,WHITE,0,main.angle)
    if i in ABC:
        main.slab(m,h+1.275,11.25,2.75,1.631,SILL,-1.424)
        main.slab(m,h+2.748,11.604,.284,1.743,WHITE,-1.424)
        for j in range(20):
            def crown(k,r):
                t=pi*k/20.
                return q(m+r*cos(t),h+1.721+r*.568*sin(t),-.593)
            tri(q(m,h+1.721,-.593),crown(j,1.747),crown(j+1,1.747),TEAL,1)
            quad(crown(j,1.747),crown(j,1.911),crown(j+1,1.911),crown(j+1,1.747),WHITE)
    o.update(fidelity='OSM and aerial facade rhythm',height_source='estimate: repeated window rows',
             liuyuan=dict(name=names[i],levels=LEVELS[i],spacing=h/LEVELS[i],
                         front_normal=[main.dz,-main.dx],photo_alignment='approximate'))

IRON='5b6a70'

def build(place,paint,path_between):
    _platform(place,paint,path_between)
    _parking(place,paint,path_between)

def _platform(place,paint,path_between):
    """Aerial 03:37.25. Graded lawn with stone diagonals, exercise bars,
    planted west half and small resting platform. Not an asphalt playground."""
    from buildkit import box,cyl,node,beam,tri,quad,solid,ground
    from north_sites import Site
    cx,cz=SITE
    site=Site('liuyuan-garden','柳苑路 · 坡地小平台',cx,cz,place,paint)
    site.rec.update(source='358853967 03:37.25; OSM 142940651',category='garden')
    rng=Random(20261227)
    east=(-351.,109.44)
    north=(-380.52,82.13)
    south=(-381.33,137.05)
    west=(-412.45,110.42)
    walk=[]
    def line(pts0,width,mat=17):
        strip=LineString(pts0).buffer(width*.5,cap_style=2,join_style=1)
        paint(strip,mat)
        walk.append(strip)
    line([north,east,south,(-404.32,130.93),west,(-398.4,94.5),north],1.55)
    line([east,(-394.48,109.18),west],2.24,15)
    line([(-411.65,110.21),(-422.14,116.07),(-427.17,123.32),(-433.4,132.)],1.7)
    line([(-346,109.5),east],1.43)
    line([(-341.32,84.01),(-344.99,100.61),(-348.18,116.11),(-349.28,150.92)],2.49,12)
    for side in (-1,1):
        line([(-372.,cz+side*3.68),(-375.23,cz+side*7.28),(-387.6,cz+side*10.48),(-398.84,cz+side*11.14)],1.12)
        line([(-380.74,cz+side*26.6),(-391.72,cz+side*18.17),(-398.84,cz+side*11.14)],1.18)
    plateau=rect(cx-4.26,cz-4.25,cx+4.26,cz+4.25)
    paint(plateau,15)
    walk.append(plateau)
    paint(plateau.boundary.buffer(.188),9)
    # Flower island at the centre, bordered by a wide stone seat.
    site.part(cx,cz,.135,2.95,.47,2.95,'877e72',0,True)
    site.part(cx,cz,.396,3.53,.15,3.53,'d7d0be',0)
    site.part(cx,cz,.471,2.33,.08,2.33,'706153',0)
    for ix in (-1,0,1):
        for iz in (-1,0,1):
            u,v=cx+ix*.731,cz+iz*.731
            for j in range(4):
                cyl(*site.q(u+rng.uniform(-.18,.18),v+rng.uniform(-.18,.18),.55),
                    .228,rng.uniform(.19,.43),'7e9c38' if j%2 else '729132',6,.142,4)
    # Separate pale stepping stones. Tilt their upper planes to the sampled
    # surface; a sequence of level floating cubes would show daylight below.
    for a,b in [(north,(-343.,63.9)),(south,(-351.02,148.92))]:
        dx,dz=b[0]-a[0],b[1]-a[1]
        length=hypot(dx,dz)
        dx,dz=dx/length,dz/length
        for j in range(1,round(length/.784)):
            x,z=a[0]+j*.784*dx,a[1]+j*.784*dz
            if not PARK.contains(Point(x,z)):continue
            def q(u,v):return x+u*dx-v*dz,z+u*dz+v*dx
            ring=[q(u,v) for u,v in [(-.297,-.465),(-.297,.465),(.297,.465),(.297,-.465)]]
            paint(Polygon(ring),15)
            quad(*[site.q(*p,.033) for p in ring],'ccc5af' if j%3 else 'b8b59e',12)
            for k in range(4):
                u,v=ring[k-1],ring[k]
                quad(site.q(*u,.033),site.q(*u,-.061),site.q(*v,-.061),site.q(*v,.033),REVEAL,12)
    # Low mixed flower beds west of the island, a strip of turf on either
    # side of the access and open lawn on the two diagonal corners.
    reserve=unary_union(walk).buffer(.266)
    beds=Polygon([(-372,cz),north,(-398.4,94.5),west,(-404.32,130.93),south]).difference(reserve)
    for _ in range(1970):
        x,z=rng.uniform(-410.,-374.),rng.uniform(87.,133.)
        if not beds.contains(Point(x,z)):continue
        if abs(z-cz)>10.7:
            if rng.random()<.17:place('bush',x,z,rng.uniform(.295,.545),rng.random()*pi)
            continue
        col=rng.choice(('e4d6bd','fff3e3','efeac7')) if x> -397.8 else rng.choice(('b55570','d57588','e28595'))
        h=rng.uniform(.26,.49)
        radius=rng.uniform(.12,.31)
        for j in range(4):
            a=rng.random()*pi
            p=site.q(x+.164*cos(a),z+.164*sin(a),.0)
            dx,dz=cos(a)*radius,sin(a)*radius
            tri((p[0]-dx,p[1]-.052,p[2]-dz),(p[0]+dx,p[1]-.052,p[2]+dz),
                (p[0]+.42*dx,p[1]+h,p[2]+.42*dz),'648338' if j%2 else '7a913d',3)
            for i in range(3):
                t=i*2.094+a
                tri((p[0],p[1]+h-.026,p[2]),
                    (p[0]+.12*cos(t),p[1]+h,p[2]+.12*sin(t)),
                    (p[0]+.12*cos(t+2.094),p[1]+h+.046,p[2]+.12*sin(t+2.094)),col,11)
    for x,z in [(-382,84),(-381,135),(-409,104),(-409,117)]:
        cyl(*site.q(x,z,1.79),.076,3.716,IRON,9,.055)
        cyl(*site.q(x,z,3.673),.231,.142,'feecc6',9,.272,2)
        cyl(*site.q(x,z,3.794),.306,.144,DARK,10,.271)
        solid(*site.q(x,z,1.79),.139,3.63,.139)
    # A row of metal exercise bars borders the planted path by the stands.
    for z in (108.,120.,132.):
        x=-342.22
        for k in range(4):
            a=z+k*1.841
            h=2.29 if k<3 else 2.03
            beam(site.q(x,a,-.079),site.q(x,a,h),.054,'397365',9)
            solid(*site.q(x,a,1.05),.14,2.3,.14)
            if k:
                beam(site.q(x,a,h-.075),site.q(x,a-1.841,h-.075),.039,'609678',7)
    for z in range(73,150,6):
        x=-345.72-4.5*np.tanh((z-104)/23.)
        if not reserve.contains(Point(x,z)):place('pine',x,z,.649+.11*sin(z),z)
    for z in range(88,150,7):
        x=-341.06 if z>113 else -339.92+(113-z)*.14
        if roads[142940655].distance(Point(x,z))>4.41:place('tree',x,z,.89,z)
    site.rec.update(open_area=round(PARK.area,2),entry=list(east),island=[cx,cz])

def _parking(place,paint,path_between):
    """Use the two mapped parking polygons; leave carriageways and gates open."""
    from north_sites import Site
    from buildkit import solid,box
    from shapely.affinity import rotate
    from shapely.prepared import prep
    site=Site('liuyuan-podium','柳苑小区 · 楼前平台及车位',-433.,72.,place,paint)
    site.rec.update(source='OSM 1226893280, 1226893282 and aerial 09',category='apron')
    motor=unary_union([r.buffer(3.88) for k,r in roads.items() if w[k]['tags']['highway'] in ('residential','service')])
    for i in LEVELS:
        p=B[i]
        cx,cz=p.centroid.coords[0]
        n=pts(i)
        pairs=[(u,v) for u,v in zip(n,n[1:]) if hypot(u[0]-v[0],u[1]-v[1])>40]
        a,b=max(pairs,key=lambda pq:sum(pq[0])+sum(pq[1]))
        t=atan2(b[1]-a[1],b[0]-a[0])
        center=((a[0]+b[0])*.5,(a[1]+b[1])*.5)
        dx,dz=cos(t),sin(t)
        if dz-dx<0:dx,dz=-dx,-dz
        def q(u,v):return center[0]+u*dx+v*dz,center[1]+u*dz-v*dx
        def apron(d,m,span=22):
            return Polygon([q(u,v) for u,v in [(-span,d),(span,d),(span,m),(-span,m)]]).difference(motor)
        paint(apron(.0,6.92),17)
        paint(apron(.0,4.59),15)
        paint(apron(4.52,4.83),9)
        # Low planting troughs and benches flank the opening, never on the access axis.
        for side in (-1,1):
            for j in (-1,1):
                x,z=q(side*(12.4+4.72*j),5.64)
                if motor.distance(Point(x,z))<1.8:continue
                site.part(x,z,.167,4.19,.462,1.16,'857b70',t,True)
                site.part(x,z,.418,4.32,.129,1.24,'d5ccbe',t)
                for k in range(-2,3):
                    u,v=q(side*(12.4+4.72*j)+.756*k,5.64)
                    place('bush',u,v,.896,(k+2)*.35)
            x,z=q(side*12.4,5.64)
            if motor.distance(Point(x,z))>2:
                place('bench',x,z,.92,t)
                solid(*site.q(x,z,.47),1.8,.96,.57,t)
    lane=prep(motor)
    for k,p in enumerate(PARKING):
        paint(p,2)
        a,b=pts((1226893280,1226893282)[k])[:2] if k==0 else pts(1226893282)[1:3]
        length=hypot(b[0]-a[0],b[1]-a[1])
        dx,dz=(b[0]-a[0])/length,(b[1]-a[1])/length
        angle=atan2(-dx,dz)
        if not p.contains(Point(a[0]+dx*8+dz*6,a[1]+dz*8-dx*6)):angle+=pi
        for j in range(3,int(length/2.73)-1):
            if j%13 in (0,1):continue
            for edge in ([5.61,31.75] if k==0 else [5.61]):
                if j%17==7 and edge>20:continue
                x=a[0]+dx*j*2.73+cos(angle)*edge
                z=a[1]+dz*j*2.73+sin(angle)*edge
                q=rotate(rect(x-2.577,z-1.363,x+2.577,z+1.363),angle,use_radians=True)
                if not p.covers(q) or lane.intersects(q):continue
                site.bays(x,z,1,angle,{0} if (j+int(edge))%7 in [0,1,5] else set(),2.72)
    site.report()
