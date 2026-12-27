"""Coping, water, lotuses and waterside objects. Metres, Y up.
Plant distribution is a seasonally changing example, not a count of plants.
Aerials 11, 22–26; 814528380 at 00:33, 00:57 and 01:06; winter 43 and 48.
"""
from math import sin,cos,atan2,pi,tau,hypot,ceil
from random import Random
from collections import defaultdict
import zlib
import numpy as np
from shapely.geometry import Point,LineString,Polygon,box as rect
from shapely.ops import unary_union
from shapely import points,contains_xy,distance
from buildkit import OUT,ground,fine,node,box,solid,quad,tri,cyl,beam,frame
import roofs,hydro as hy

def shore_height(x,z,i):
    # The cap is separate from the dipped terrain underneath its overhang.
    return float(hy.LEVELS[i]+.733+.029*sin(x*.138+z*.061)+.012*cos(z*.274-x*.08))

def coping(key,poly,cx,cz,y0,level):
    rng=Random(792)
    edged=poly.exterior
    chain=np.asarray(edged.coords)
    # Follow the boundary at all corners, then subdivide long blocks. A
    # miter is shared by both adjoining blocks, including around small bays.
    path=[]
    for a,b in zip(chain,chain[1:]):
        length=hypot(*(b-a))
        for pt in np.linspace(a,b,ceil(length/1.481),endpoint=False):
            if not path or hypot(*(path[-1]-pt))>.068:path.append(pt)
    dirs=np.roll(path,-1,axis=0)-path
    dirs=dirs/np.linalg.norm(dirs,axis=1)[:,None]
    normals=np.stack([dirs[:,1],-dirs[:,0]],1)
    prev=np.roll(normals,1,axis=0)
    off=(normals+prev)/np.maximum(.65,1.+(prev*normals).sum(1))[:,None]
    path=np.asarray(path)
    n=len(path)
    def point(j,side,dy):
        k=j%n
        x,z=path[k]+off[k]*side
        return (x-cx,shore_height(*path[k],key)-y0+dy,z-cz)
    for j in range(n):
        def face(side,a,right,b,c,kind=12):
            quad(point(j,side,a),point(j+1,side,a),point(j+1,right,b),point(j,right,b),c,kind)
        # Raised stones follow the contour directly. No continuous wall
        # collider crosses the player's entry path: the physical slope is
        # in the same height map as the dry terrain and the lake bed.
        inside=-.536 if key!=hy.STREAM else -.256
        outer=.377 if key!=hy.STREAM else .193
        col=rng.choice(['c9c6b9','bcb9a9','b9b6a9','cccabc'])
        # A battered stone apron hides any residual one-metre terrain
        # facets at the wet line. Narrow creeks retain a smaller opening.
        toe=-.808 if key==hy.STREAM else -1.154
        for (a,b),(c,d),shade in [
                ((toe,-1.847),(toe,-.871),'576358'),
                ((toe,-.871),(toe+.119,-.603),'667163'),
                ((toe+.119,-.603),(inside-.083,-.284),'85877c'),
                ((inside-.083,-.284),(inside+.044,-.107),'929687'),
                ((inside+.044,-.107),(inside,-.069),'777d74'),
                ((inside,-.069),(inside,.043),'a6a399'),
                ((inside,.043),(inside+.039,.078),'ded8c9'),
                ((inside+.039,.078),(outer-.024,.078),col),
                ((outer-.024,.078),(outer,.059),'ded7c6'),
                ((outer,.059),(outer,-.681),'989b92')]:face(a,b,c,d,shade)
        # Thin joints along the top and the face. A stone never ends in
        # open space on a bend.
        if np.linalg.norm(path[(j+1)%n]-path[j])>.654:
            a,b=point(j,inside+.033,.081),point(j,outer-.023,.081)
            delta=dirs[j]*.024
            def slide(v):return (v[0]+delta[0],v[1],v[2]+delta[1])
            quad(a,b,slide(b),slide(a),'767674',12)
            a,b=point(j,inside-.009,.043),point(j,inside-.009,-.069)
            quad(a,b,slide(b),slide(a),'7c7c74',12)
    return n

def submerged(x,z):
    # Same SW–NE diagonal as buildkit.ground, vectorized for the depth texture.
    i=x+800.;j=z+1100.
    c=np.floor(i).astype(int);r=np.floor(j).astype(int)
    a=i-c;b=j-r
    return np.where(a+b<1.,(1.-a-b)*fine[r,c]+a*fine[r,c+1]+b*fine[r+1,c],
            (a+b-1)*fine[r+1,c+1]+(1.-a)*fine[r+1,c]+(1.-b)*fine[r,c+1])

def sheet(key,p,stream):
    cx,cz=p.centroid.coords[0]
    level=hy.LEVELS[key]
    floor=ground(cx,cz)
    obj=node('sheet_'+str(key),hy.NAMES[key]+' · 水面',cx,cz,'liquid')
    # A few centimetres of overlap under the cap, avoiding cracks at edges.
    outline=p.buffer(.106,quad_segs=2).simplify(.047)
    for face in roofs.faces(outline):
        tri(*[(x-cx,level-floor,z-cz)for x,z in face[::-1]],'507e75')
    x0,z0,x1,z1=np.r_[np.floor(np.array(p.bounds[:2])-1),np.ceil(np.array(p.bounds[2:])+1)].astype(int)
    nx,nz=(x1-x0)*4,(z1-z0)*4
    z,x=np.mgrid[:nz,:nx]
    x=x0+(x+.5)*.25;z=z0+(z+.5)*.25
    depth=np.maximum(0.,level-submerged(x,z))
    inside=contains_xy(p,x,z)
    depth*=inside
    # Red = true depth on the current terrain. Green = distance to bank
    # for colour and edge ripples. Blue = patch density of summer lilies.
    shore=distance(p.boundary,points(x,z))
    lily=np.zeros_like(depth)
    if key in (hy.SUN,hy.MOON):
        strength=.27+.146*np.sin(x*.28+z*.0416)+.167*np.cos(x*.153-z*.256)+.117*np.cos(z*.671+x*.39)
        if key==hy.SUN:strength+=.194
        lily=np.clip(strength+.277*hy.ease((8.-shore)/5.),0.,1.)
        lily*=hy.ease((shore-.61)/1.414)*inside
    data=np.clip(np.dstack([depth/3.,shore/14.,lily]),0.,1.)
    buf=zlib.compress(np.uint8(data*255.+.5).tobytes(),4)
    obj.update(water_id=str(key),level=level,maximum=float(np.max(depth)),
               bounds=[int(x0),int(z0),int(x1-x0),int(z1-z0)],size=[int(nx),int(nz)],
               texture_offset=stream.tell(),texture_length=len(buf),water_area=p.area,
               deep_point=[float(x.flat[depth.argmax()]),float(z.flat[depth.argmax()])],
               source='OSM + photo outline; adjustable game depths, no soundings')
    stream.write(buf)
    return lily,x0,z0

def _leaf(pos,r,rot,rng,fresh):
    x,y,z=pos
    # Slightly uneven, cupped blade with an open cleft and a central dimple.
    tone=rng.choice(['657e3b','788e44','587c47','4c7641','527d37','81923c'])
    pale='8aa354' if fresh else '7d944d'
    def p(t,k):
        angle=rot+.177+(tau-.354)*t/14.
        rad=r*(1.+.051*sin(3.1*angle))*k
        return (x+rad*cos(angle),y+r*(.171*k*k+.067*sin(angle*4.)*k),z+rad*sin(angle))
    for j in range(14):
        a,b=p(j,1.),p(j+1,1.)
        mid=p(j,.42);other=p(j+1,.42)
        tri(pos,other,mid,pale,24)
        quad(mid,other,b,a,tone,24)
        if j%3==0:
            u=p(j,.91)
            v=p(j+.082,.91)
            tri((x,y+.009,z),(v[0],v[1]+.009,v[2]),(u[0],u[1]+.009,u[2]),'8c9e57',24)
def _flower(x,y,z,shade):
    for j in range(12):
        a=j*2.39996
        q=.089 if j>6 else .139
        r=.13 if j>6 else .063
        def petal(d,k,v):return x+q*d*cos(a)-k*sin(a),y+v,z+d*q*sin(a)+k*cos(a)
        base=petal(.03,0,0)
        mid=petal(.6,0,.027)
        tip=petal(1.18,0,r+.034)
        for s in (-1.,1.):
            wing=petal(.81,s*.045,r*.498)
            tri(base,mid,wing,shade,25)
            tri(wing,mid,tip,'fac9cb' if j%3 else 'fff5df',25)
    cyl(x,y+.036,z,.048,.043,'edc868',8,.047,25)
def botany():
    rng=Random(5584)
    for idx in range(3):
        node('lotus_'+str(idx),'日月湖 · 荷叶与花',0,0,'prototype')
        for j in range(7 if idx==1 else 5):
            phase=tau*rng.random()
            reach=.245*sqrt_count(j)
            y=rng.uniform(.026,.087) if j%3 else rng.uniform(.176,.462)
            x,z=reach*cos(phase),reach*sin(phase)
            _leaf((x,y,z),rng.uniform(.171,.396),phase*.71,rng,j%2)
            if y>.12:
                # Short submerged stem terminates beneath its own leaf.
                frame((x,-.397,z),(x,y,z),.011,.009,'647841',4,24)
        if idx>0:
            x,z=.02,.07
            frame((x,-.315,z),(x,.591,z),.012,.008,'57743f',5,25)
            _flower(x,.591,z,'ce7084' if idx==2 else 'f3b9b6')
def sqrt_count(j):return (j+.01)**.5

def patches(poly,atlas,x0,z0,y,rng,instances):
    # Thin rafts and openings are correlated with the same larger patches
    # seen from altitude. No pad floats above land or inside a wall.
    for _ in range(round(poly.area*1.029)):
        x=rng.uniform(poly.bounds[0],poly.bounds[2])
        z=rng.uniform(poly.bounds[1],poly.bounds[3])
        col=int((x-x0)*4);row=int((z-z0)*4)
        if atlas[row,col]**2<rng.random()*.968:continue
        if y-ground(x,z)<.18:continue
        k=rng.choices([0,1,2],[.77,.14,.09])[0]
        instances['lotus_'+str(k)].append([x,y,z,rng.uniform(.776,1.257),rng.uniform(0,tau)])

def footbridge(label,key,ends,width,finish,paint):
    if finish=='stone-wood':
        return south_bridge(label,key,ends,width,paint)
    a,b=ends
    spine=LineString(ends)
    cx,cz=spine.centroid.coords[0]
    rec=node('bridge-'+label,hy.NAMES[key]+' · 步桥',cx,cz,'landmark')
    edge=hy.bridge_poly(a,b,width)
    y0=rec['pos'][1]
    h=hy.LEVELS[key]+.834
    theta=atan2(b[1]-a[1],b[0]-a[0])
    length=spine.length
    rec.update(walk_surfaces=[dict(center=[cx,cz],span=[length,width],y=h,yaw=theta)],
               crossing=ends,lake_id=str(key),route_width=width)
    y=h-y0
    def p(u,v,t):return (u*cos(theta)-v*sin(theta),y+t,u*sin(theta)+v*cos(theta))
    red=finish=='red'
    light=finish=='pale'
    dark='753c32' if red else '544434' if not light else 'b6ad9c'
    warm='a34736' if red else '885542' if not light else 'e8decc'
    paint(edge.buffer(.212).difference(hy.LAKES[key]),12 if red else 17)
    box(0,y-.211,0,length,.353,width+.017,'564848' if red else '78756b',12,theta)
    count=ceil(length/.257)
    for j in range(count):
        c=['aa876c','99755b','ab7a63','946754'][j%4] if not light else ['c2b7a9','ede3d1'][j%2]
        box(*p(length*((j+.5)/count-.5),0,-.022),length/count-.012,.058,width,c,12,theta)
    for side in (-1,1):
        z=(width/2-.069)*side
        for top,height,dep,paint0 in [(1.085,.139,.137,warm),(.29,.115,.118,dark),(.082,.179,.153,dark)]:
            box(*p(0,z,top),length+.134,height,dep,paint0,17,theta)
        n=ceil(length/1.647)
        for j in range(n+1):
            for m in range(1 if j==n else 6):
                u=length*((j+m/6)/n-.5)
                r=.154 if m==0 else .063
                box(*p(u,z,.635),r,1.137 if m==0 else .805,r,dark,17,theta)
                if not m:
                    box(*p(u,z,1.219),r+.05,.079,r+.05,warm,17,theta)
                    if j%3==1:
                        box(*p(u,z,-1.956),.221,3.621,.215,'827f75',12,theta)
        solid(*p(0,z,-.642),length+.073,3.511,.154,theta)

def south_bridge(label,key,ends,width,paint):
    """Stone walk with timber railings over the creek and dry steps at both banks."""
    a,b=ends
    spine=LineString(ends)
    cx,cz=spine.centroid.coords[0]
    length=spine.length
    half=length*.5
    theta=atan2(b[1]-a[1],b[0]-a[0])
    c,s=cos(theta),sin(theta)
    h=hy.LEVELS[key]+.96
    rec=node('bridge-'+label,hy.NAMES[key]+' · 南桥',cx,cz,'landmark')
    y=h-rec['pos'][1]
    rec.update(crossing=ends,lake_id=str(key),route_width=width,
               source='aerial 23 alignment; parallel view 22 timber and stone arrangement; dimensions approximate')
    def p(u,v,t):return u*c-v*s,y+t,u*s+v*c
    def support(u,length0,height0,slope=0.):
        rec.setdefault('walk_surfaces',[]).append(dict(center=[cx+c*u,cz+s*u],
              span=[width,length0],y=height0,yaw=theta-pi/2,slope=slope))
    edge=hy.bridge_poly(a,b,width)
    paint(edge.buffer(.212).difference(hy.LAKES[key]),17)
    # The photo/model layout shows a raised landing above two shallow treads.
    # Give them the same smooth support used on the campus steps.
    run=.86
    body=length-2*run
    support(0,body,h)
    box(0,y-.142,0,body,.277,width,'b6b1a6',12,theta)
    count=ceil(body/.71)
    block=body/count
    for j in range(count):
        u=block*(j+.5)-body*.5
        tone=('c8c2b7','cfcbc0','c2beb2')[j%3]
        joint=.267*(-1 if j%2 else 1)
        for v0,v1 in ((-width*.5,joint),(joint+.008,width*.5)):
            box(*p(u,(v0+v1)*.5,-.023),block-.008,.046,v1-v0,tone,12,theta)
    for side,endpoint in zip((-1,1),ends):
        low=ground(*endpoint)
        rise=h-low
        support(side*(half-run*.5),run,(low+h)*.5,-side*rise/run)
        for j in range(2):
            u=side*(half-run*(j+.5)/2.)
            level=h-rise*(2-j)*.5
            box(*p(u,0,level-h-.11),run*.5,.22,width+.078,'bcb7ac',12,theta)
            box(*p(u,0,level-h-.018),run*.5-.008,.041,width+.094,'d3cec1',12,theta)
    # End the timberwork at the water span. The stepped stone approaches
    # remain open to the adjoining footways instead of becoming a long fence.
    wet=spine.intersection(hy.LAKES[key])
    distances=[spine.project(Point(v))-half for v in wet.coords]
    lo,hi=min(distances)-.54,max(distances)+.54
    mid=(lo+hi)*.5
    span=hi-lo
    bays=ceil(span/1.56)
    for side in (-1,1):
        v=side*(width*.5-.094)
        for top,thick,depth,tone in ((1.02,.127,.176,'8b6249'),(.26,.106,.125,'634738')):
            box(*p(mid,v,top),span+.15,thick,depth,tone,17,theta)
        for j in range(bays+1):
            u=lo+span*j/bays
            box(*p(u,v,.55),.171,1.10,.178,'75513e',17,theta)
            box(*p(u,v,1.119),.221,.066,.227,'917056',17,theta)
            if j==bays:continue
            for k in range(1,7):
                t=u+span/bays*k/7
                box(*p(t,v,.64),.048,.74,.062,'634738',17,theta)
        solid(*p(mid,v,-.20),span+.15,2.53,.182,theta)

def raft():
    x,z=hy.FLOAT
    o=node('swan-rest','天鹅湖 · 浮台',x,z,'landmark')
    h=hy.LEVELS[hy.SWAN]-ground(x,z)+.143
    theta=.15
    o.update(span=[4.06,3.47],water_level=hy.LEVELS[hy.SWAN])
    box(0,h-.221,0,4.06,.456,3.47,'493e34',0,theta)
    for k in range(16):
        q=(k-7.5)*.246
        box(q*cos(theta),h+.014,q*sin(theta),.237,.067,3.274,'c2ad93' if k%3 else 'd2bfaa',12,theta)
    for k in (-1.,1.):
        box(-k*1.69*sin(theta),h+.11,k*1.69*cos(theta),4.083,.22,.094,'775440',0,theta)
        box(k*1.98*cos(theta),h+.11,k*1.98*sin(theta),.106,.22,3.396,'775440',0,theta)
    # Short access ramp for the birds, seen in photo 25.
    for k in range(8):
        u=2.+k*.128
        box(u*cos(theta),h+.14-.053*k,u*sin(theta),.145,.059,1.219,'817162',0,theta)
    solid(0,h-.245,0,4.08,.925,3.485,theta)

def build(lakes,place,paint,path,instances):
    rng=Random(208)
    botany()
    with (OUT/'basins.bin').open('wb')as f:
        for i,p in lakes.items():
            cx,cz=p.centroid.coords[0]
            o=node('lake_'+str(i),hy.NAMES[i],cx,cz,'landmark')
            level=hy.LEVELS[i]
            o['water_level']=level
            o['rim_min']=min(shore_height(x,z,i)for x,z in p.exterior.coords)
            o['rim_sections']=coping(i,p,cx,cz,o['pos'][1],level)
            # All newer paths clipped at the waterline. The water index
            # encodes even the water beneath the physical bridge decks.
            paint(p.buffer(.363),9)
            paint(p,4)
            lily,x0,z0=sheet(i,p,f)
            if i in (hy.SUN,hy.MOON):patches(p,lily,x0,z0,level,rng,instances)
    for args in hy.BRIDGES:footbridge(*args,paint)
    raft()
