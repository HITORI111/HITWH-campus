"""South gate, motor junction and the lower court at the inscribed stone.

No buildkit import at module scope. relief calls shape_terrain before geometry
is available. Horizontal survey constraints refer to the local OSM snapshot.
"""
from math import cos, sin, pi, tau, hypot, atan2, ceil
from random import Random
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box as rect
from scipy.interpolate import CubicSpline
from geo import n, pts, roads

STONE_X, STONE_Z = n[11377223587]
W = pts(135176845)[:8]
E = pts(135176946)[:7]
# Guard against silently reusing unrelated vertices after an OSM way edit.
assert abs(W[-1][1]-235.66)<.1 and abs(E[-1][1]-235.78)<.1
MOUTH=(W[1][0]+E[1][0])*.5
LOW = 6.45
STEP = .135
COUNT = 3
RUN = 2.4
UPPER = LOW + COUNT*STEP
def _arc(x):
    # Parabola interpolating both neck corners and the forward edge of the
    # upper stone course in 814528380 @ 8.66s.
    return np.polyval(_coeff,x)
_coeff=np.polyfit([W[1][0],MOUTH,E[1][0]],[W[1][1],272.12,E[1][1]],2)
_lip=np.polyfit([W[0][0],MOUTH,E[0][0]],[W[0][1],287.1,E[0][1]],2)
def _fit(seq):
    """Through-knots cubic, parameterised by station instead of by X or Z."""
    u=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(seq,axis=0),axis=1))]
    f=CubicSpline(u,seq,bc_type='natural')
    return [tuple(p) for p in f(np.concatenate([np.linspace(a,b,ceil((b-a)/.42)+1)[:-1]
        for a,b in zip(u,u[1:])]+[u[-1:]]))]
WEST=_fit(W[1:])
EAST=_fit(E[1:])
BOW=[(x,_arc(x)) for x in np.linspace(W[1][0],E[1][0],83)]
LIP=[(x,np.polyval(_lip,x)) for x in np.linspace(W[0][0],E[0][0],110)]
WEST_BORDER=LineString(WEST)
EAST_BORDER=LineString(EAST)
COURT=Polygon(WEST+EAST[::-1]+BOW[::-1][1:-1])
APRON=Polygon(BOW+LIP[::-1])
assert COURT.is_valid and APRON.is_valid

def _ease(t):
    a=np.clip(t,0.,1.)
    return a*a*(3.-2.*a)

def shape_terrain(h,x,z):
    """Level court, curved flight in the middle, smooth lateral ramps.
    Blend to the original banks on every side, including the two footways.
    """
    x,z=np.broadcast_arrays(x,z)
    sel=(x>-47)&(x<50)&(z>213)&(z<385)
    xx,zz=x[sel],z[sel]
    offset=abs(xx-MOUTH)
    lip=_arc(xx)
    side=_ease((offset-9.4)/4.)
    t=np.clip((zz-lip+RUN)/RUN,0.,1.)
    t=t*(1.-side)+_ease((zz-lip+6.)/9.6)*side
    target=LOW+t*(UPPER-LOW)
    target+=.117*_ease((zz-285)/22)-.972*_ease((zz-314)/59)
    # Narrow carriageway crown. No transverse banking on either landing.
    target-=np.minimum(abs(xx),10)*.008*_ease((zz-291)/13)*(1.-_ease((zz-349)/26))
    reach=26.-10.*_ease((zz-263)/41)
    cover=(1.-_ease((offset-reach)/18))*_ease((zz-213)/15)*(1.-_ease((zz-373)/11))
    h[sel]+=cover*(target-h[sel])
    return h

def _paving(paint):
    # Join the avenue to the existing lake walk. The upper red apron and
    # pale forecourt use two distinct boundaries, fixed to the park corners.
    from shapely.ops import unary_union
    for i,side in [(135176845,W),(135176946,E)]:
        lawn=Polygon(pts(i)).intersection(rect(-31,223,34,289))
        for j in (174342259,132764565):
            lawn=lawn.difference(roads[j].buffer(1.8))
        paint(lawn,0)
    paint(Polygon([(-3.5,122),(9,122),(9,213),E[-1],(E[-1][0],239),
                   (W[-1][0],239),W[-1],(-3.5,213)]),11)
    paint(COURT.buffer(.39),17)
    paint(COURT,15)
    for side in (WEST_BORDER,EAST_BORDER):
        paint(side.buffer(.136),3)
    paint(APRON,16)
    paint(LineString(BOW).buffer(.36,cap_style=2),3)
    # Landing at top, interrupted only where the level return begins.
    paint(LineString([(x,_arc(x)-RUN) for x in np.linspace(-9.3,12.6,79)]).buffer(.218,cap_style=2),9)
    # The stone has a bedding strip and a row of small ground lights. The
    # temporary circular planter on the street side is a different object.
    paint(rect(STONE_X-6.77,STONE_Z-1.75,STONE_X+6.77,STONE_Z+2.28),3)
    # Sides of the road, drivable shoulders, inner gate apron and vestibule.
    full=Polygon([(-10.,305),(-10.,372),(-9.68,377),(-5.10,385),
                  (-5.1,395),(-10.,400),(-10.,455),(10.,455),
                  (10.,400),(5.10,395),(5.1,385),(9.68,377),(10.,372),(10.,305)])
    # Remove rounded end caps generated from centreline buffers around
    # the gate. Keep existing street geometry beyond the 45 m portal.
    paint(rect(-13,377,13,414),17)
    for k in (-1,1):
        def span(a,b,u,v,material):
            paint(rect(min(k*a,k*b),u,max(k*a,k*b),v),material)
        for u,v in [(303.4,364.9),(374.,382.),(398.,455.)]:
            span(10.,14.3,u,v,16 if v<400 else 17)
        span(14.3,18.6,319.7,364.,0)
        span(14.3,18.6,382,399.,17)
        # Continuous grass island outside the side wing (07).
        lawn=Polygon([(k*14.45,400.28),(k*16.01,398.87),
                      (k*24.62,398.87),(k*29.91,402.16),
                      (k*29.91,419.59),(k*14.45,419.59)])
        paint(lawn,0)
    paint(full,2)
    # Preserve branches into the east loop, west road and the two oblique
    # roads. All four stop at a single raised boundary below the planters.
    mask=rect(-41,276,41,380)
    junction=unary_union([roads[i].buffer(3.5) for i in
                (107493654,142891311,657768285,657768327)]).intersection(mask)
    trunk=Polygon([(W[0][0],W[0][1]+1.03),(-10,302),(-10,312),(10,312),
                   (10,302),(E[0][0],E[0][1]+1.03)]+list(reversed(LIP)))
    paint(junction.union(trunk).difference(APRON),2)
    paint(LineString(LIP).buffer(.17),3)
    # The covered portion has a light stone inset sufficiently distinguishable
    # from the grey carriageway, with two sloping joints near the pedestrian lanes.
    paint(rect(-13.8,383.86,13.8,397.85),17)
    paint(rect(-5.4,383.86,5.4,397.85),15)
    for z in (383.89,397.82):
        paint(rect(-10,z-.15,10,z+.15),9)
    for side in (-1,1):
        def panel(a,b,u,v,mat=6):
            paint(rect(min(side*a,side*b),u,max(side*a,side*b),v),mat)
        for z0,z1 in ((306.,364.95),(373.55,383.7),(384.01,397.691),(398.1,454)):
            panel(.09,.233,z0,z1,5)
        # The four marked lanes sit inside the shoulders. Offsets fit the
        # vertical 39456868193 frame and the inner shot at 03:59.
        for a,b in [(304.,364.52),(374.,377.05)]:
            panel(6.866,7.016,a,b)
            for z in np.arange(a,b-1.1,5.35):
                panel(3.398,3.57,z,min(z+2.69,b))
        # Converge the white edges down to the wicket, not through the piers.
        for points in [[(6.94,377.),(3.62,383.8),(3.62,397.84),(3.99,403.4),(3.99,454)],
                       [(6.84,383.86),(6.87,397.8),(7.35,405.1),(7.35,454)]]:
            paint(LineString([(side*x,z) for x,z in points]).buffer(.137,cap_style=2),6)
        for z in np.arange(398.1,429,2.41):
            lo=min(3.99,3.6+(z-398.)*.072)
            hi=min(7.35,6.87+(z-398.)*.063)
            # In both frames the two sets of bars slope the same way.
            a,b=(lo,hi) if side>0 else (-hi,-lo)
            paint(LineString([(a,z),(b,z+1.34)]).buffer(.114,cap_style=2),6)
        # Yellow tactile bands visible outside in aerial 07. No tactile
        # stripe crosses a driving lane.
        for p in [[(11.7,445),(11.7,401),(10.32,398.15),(8.4,398.15),(8.4,396.92)]]:
            paint(LineString([(side*x,z) for x,z in p]).buffer(.214,cap_style=2),5)
    # The two west lanes point back to the gate.
    for x in (-5.23,-1.74):
        paint(Polygon([(x-.134,305.4),(x+.134,305.4),(x+.134,309.33),
             (x+.62,309.33),(x,311.7),(x-.62,309.33),(x-.134,309.33)]),6)
    for x,d in ((1.78,-1),(5.22,1)):
        paint(LineString([(x,311.7),(x,307.47),(x+d*.99,306.79)]).buffer(.142,cap_style=2),6)
        paint(Polygon([(x+d*1.84,306.14),(x+d*.71,305.73),(x+d*.73,307.82)]),6)
    for rid in (657768285,657768327):
        road=roads[rid]
        on=road.project(Point(.45,298.12))
        sign=1 if on<road.length*.5 else -1
        for i in range(8):
            a=road.interpolate(on+sign*(11.5+i*.84))
            b=road.interpolate(on+sign*(14.91+i*.84))
            dx,dz=(b.x-a.x)/3.41,(b.y-a.y)/3.41
            # Each stripe is parallel to the traffic stream, the crossing
            # spans the road transversally.
            k=(i-3.5)*.823
            start=road.interpolate(on+sign*14.8)
            end=road.interpolate(on+sign*18.)
            paint(LineString([(q.x-k*dz,q.y+k*dx) for q in (start,end)]).buffer(.226,cap_style=2),6)

def _steps(place):
    from buildkit import node,ground,quad,solid,box
    rec=node('motto-court','校训石 · 下沉广场与弧阶',MOUTH,258,'landmark')
    rec.update(low=LOW,upper=UPPER,level_change=STEP*COUNT,control_rows=[W,E],rise_estimated=True)
    x,y,z=rec['pos']
    rng=Random(754)
    for i in range(COUNT):
        u=-11.09
        while u<11.08:
            v=min(u+rng.uniform(.85,1.34),11.09)
            def pt(b,off,h):
                d=_arc(x+b)-RUN*i/COUNT-off
                crown=UPPER-i*STEP+.04
                taper=_ease((abs(b)-9.15)/1.93)
                h0=(1.-taper)*crown+taper*(ground(x+b,d)+.033)
                return b,h0+h-y,d-z
            dim=RUN/COUNT
            palette=['b6aea1','bdbab0','bdb5a3','c2b9a8','b3b0a6']
            for a,b,h1,h2,c in [(0,dim-.057,0,0,rng.choice(palette)),
                 (dim-.057,dim,.003,-.008,'d6d1c9'),(dim,dim,-.008,-.052,'898682'),
                 (dim,dim,-.052,-.21,'aaa799')]:
                quad(pt(u,a,h1),pt(v,a,h1),pt(v,b,h2),pt(u,b,h2),c,12)
            quad(pt(u,0,.003),pt(u+.012,0,.003),pt(u+.012,dim,.003),pt(u,dim,.003),'7d776e',12)
            u=v
    # Lines of trimmed green, whitewashed trunks and low kerb courses at
    # both sides. Preserve the existing access from the two diagonal paths.
    for side,line in [(1,EAST_BORDER),(-1,WEST_BORDER)]:
        ring=line.offset_curve(side*.55)
        path=roads[174342259]
        for j in np.arange(.3,ring.length-.21,.76):
            p=ring.interpolate(j)
            if p.distance(path)<2.18:continue
            place('bush',p.x,p.y,.766+rng.uniform(-.09,.12),j)
        trees=line.offset_curve(side*2.66)
        for j in np.arange(2.,trees.length-1.,5.83):
            p=trees.interpolate(j)
            if p.distance(path)<2.26:continue
            place('tree',p.x,p.y,rng.uniform(.82,1.08),j)
        for j in np.linspace(0,line.length-1.05,int(line.length/1.05)):
            a,b=line.interpolate(j),line.interpolate(j+1.04)
            if a.distance(path)<2.02:continue
            u,v=(a.x+b.x)*.5,(a.y+b.y)*.5
            box(u-x,ground(u,v)-y+.029,v-z,a.distance(b),.16,.226,'beb7a5',12,atan2(b.y-a.y,b.x-a.x))

def _plant_basins():
    from buildkit import node,ground,quad,cyl,solid,box,tri
    rng=Random(111)
    # The bed has tiny flower heads above a darker, spreading leaf layer.
    # Use material 11 throughout: the entire annual is cleared in winter.
    # X / Z are fixed by the bedding geometry. Dimensions below are estimates.
    greens=('305527','3e692a','567732','60902c','517d29','325923','719534')
    reds=(('861026','c2202a','df332a'),('a3132a','e11c32','e73737'),
          ('991816','d6301e','ef512c'),('8a1930','bf173b','db2946'))
    yellows=(('ac530c','e1a120','f7cf37'),('ca7019','f9b620','fcd454'))

    def face(a,b,c,col):
        if (b[2]-a[2])*(c[0]-a[0])<(b[0]-a[0])*(c[2]-a[2]):
            a,c=c,a
        tri(a,b,c,col,11)

    def plant(x,y,z,spread,height,bloom='red'):
        angle=rng.random()*tau
        # Irregular, two-tier rosettes. Each leaf folds about its own midrib.
        for i in range(8):
            t=angle+i*2.39996+rng.uniform(-.14,.14)
            dx,dz=cos(t),sin(t)
            low=i<=3
            length=spread*rng.uniform(.86,1.18)*(.75 if not low else 1)
            width=length*rng.uniform(.232,.371)
            ty=height*(rng.uniform(.21,.43) if low else rng.uniform(.56,.79))
            base=(x,y+height*(.26 if not low else .042),z)
            px,pz=x+dx*length*.56,z+dz*length*.56
            crest=y+ty*.78+height*.105
            mid=(px,crest,pz)
            twist=width*rng.uniform(-.49,.49)
            left=(px-dz*width,crest-width*.39+twist,pz+dx*width)
            right=(px+dz*width,crest-width*.39-twist,pz-dx*width)
            tip=(x+length*dx,y+ty,z+length*dz)
            tone=rng.choice(greens[:4] if low else greens[1:])
            face(base,left,mid,'254521' if low else '335b21')
            face(base,right,mid,'325628' if low else '456724')
            face(mid,left,tip,tone)
            face(mid,right,tip,rng.choice(greens))
        if not bloom:
            return
        # Small, separate heads on angled stalks; two tilted leaf pairs leave
        # irregular holes between flowers. No convex cap over the cluster.
        for j in range(3 if rng.random()<.74 else 2):
            t=angle+j*2.39996
            dx,dz=cos(t),sin(t)
            reach=spread*rng.uniform(.16,.61)
            u,v=x+dx*reach,z+dz*reach
            h=y+height*rng.uniform(.82,1.09)
            r=spread*rng.uniform(.219,.386)
            tone=rng.choice(reds if bloom=='red' else yellows)
            # Slender stems run down into the lower crown.
            foot=(x,y+.095*height,z)
            face(foot,(u-.008*dz,h,v+.008*dx),(u+.008*dz,h,v-.008*dx),'375618')
            tilt_x,tilt_z=rng.uniform(-.48,.48),rng.uniform(-.68,.68)
            def head(t,dist,lift):
                a,b=r*dist*cos(t),r*dist*sin(t)
                return u+a,h+r*lift+a*tilt_x+b*tilt_z,v+b
            centre=(u,h,v)
            n=5
            for k in range(n):
                a=t+k*tau/n
                opening=rng.uniform(.96,1.27)
                fold=rng.uniform(.07,.39)
                p=head(a-.66,.655,.065)
                q=head(a+.66,.655,.065)
                out=head(a,opening,fold)
                face(centre,p,q,tone[0])
                face(p,q,out,tone[1] if k%2==0 else tone[2])
                wing=head(a+.399,opening-.11,fold-.16)
                face(q,out,wing,tone[2])
            r0=r*.255
            c=(u,h+r*.285,v)
            face((u-r0,c[1],v-r0*.49),(u+r0,c[1],v-r0*.61),(u,c[1]+.003,v+r0),'ffc856')
    rec=node('motto-bed','校训石 · 矮花带与地灯',STONE_X,STONE_Z,'landmark')
    for k in range(84):
        def contour(j,q,h):
            t=tau*j/84
            a=cos(t)
            return (q*6.39*a,h,q*(.87+1.91*max(0,sin(t))**2)*sin(t))
        quad(contour(k,1,-.16),contour(k,1,.051),contour(k+1,1,.051),contour(k+1,1,-.16),'776956',12)
        tri(contour(k,1,.044),(0,.044,0),contour(k+1,1,.044),'61452a',12)
    # Slight offsets within staggered courses preserve the outline while
    # breaking the repetition. Keep the first line of text unobstructed.
    for j in range(14):
        for i in range(65):
            xx=(i-32)*.192+(.09 if j%2 else 0)+rng.uniform(-.063,.063)
            zz=.593+j*.164+rng.uniform(-.056,.056)
            st=max(0.,1-(xx/6.39)**2)**.5
            reach=(.87+1.91*st**2)*st
            if zz>reach-.032:continue
            edge=_ease((reach-zz)/.38)
            ht=.226+.044*edge+.023*sin(xx*4.1+zz*2.09)+rng.uniform(-.041,.039)
            plant(xx,.055,zz,rng.uniform(.136,.19),ht,'red' if rng.random()>.038 else '')
    for a in np.arange(-6.3,6.6,1.24):
        cyl(a,.012,3.28,.135,.032,'78776e',12)
        cyl(a,.029,3.28,.096,.009,'b5a78e',12,kind=2)
    # Flower urns across the brick apron. Their count changed between the
    # two captures. Keep gaps between every pair and make them removable.
    rec=node('south-urns','南门路口 · 花钵与矮桩',MOUTH,282,'landmark')
    for i in range(-5,6):
        x=i*2.32
        z=1.11-.009*x*x
        h=ground(MOUTH+x,z+282)-rec['pos'][1]
        for b,t,r,s,c in [(0,.096,.385,.382,'999386'),(.096,.22,.326,.226,'cec2b2'),
                            (.22,.493,.162,.153,'d5cbbb'),(.493,.657,.156,.496,'b9ab98'),
                            (.657,.908,.496,.588,'d3c9b5'),(.908,.984,.626,.636,'b5aa9b')]:
            cyl(x,h+(b+t)*.5,z,r,t-b,c,12,s,12)
        cyl(x,h+.99,z,.56,.037,'664b34',12)
        solid(x,h+.48,z,.835,1.03,.835)
        for j in range(23):
            a=tau*j*.381966
            radius=.479*((j+.5)/23)**.5
            u,v=x+radius*sin(a),z+radius*cos(a)
            plant(u,h+1.005,v,rng.uniform(.155,.207),
                  .38-.216*radius+rng.uniform(-.04,.05),
                  ('red' if i%3 else 'yellow') if j%6 else '')
    for s in (-1,1):
        for j in range(4):
            x=s*(12.93+j*.89)
            z=1.11-.009*x*x
            h=ground(MOUTH+x,z+282)-rec['pos'][1]
            cyl(x,h+.244,z,.189,.583,'c6bdb3',14,.164,12)
            solid(x,h+.257,z,.35,.56,.35)
    # Low movable bedding display visible in the 2022 flight.
    rec=node('south-display','南门路口 · 临时圆形花坛',MOUTH,277.04,'landmark')
    cyl(0,.18,0,1.91,.402,'813729',42)
    cyl(0,.38,0,1.944,.064,'933d25',42)
    solid(0,.241,0,3.05,.603,3.05)
    cyl(0,.401,0,1.916,.04,'49392d',42)
    # The overhead source shows red/green sectors around a small yellow
    # centre. A phyllotactic distribution avoids spokes of repeated tufts.
    for j in range(443):
        r=1.818*((j+.5)/443)**.5
        a=j*2.399963+rng.uniform(-.048,.048)
        x,z=r*cos(a),r*sin(a)
        h=.397-.061*r+.026*cos(x*5+z*3)+rng.uniform(-.048,.052)
        color='yellow' if r<.553 else ('red' if sin(4.*a)>.0 else '')
        plant(x,.418,z,rng.uniform(.152,.211),h if color else h*1.19,color)

def _avenue(place):
    from buildkit import node,ground,quad,box,solid
    body=node('south-axis','哈工大路 · 侧石、路口与树池',0,343,'landmark')
    y=body['pos'][1]
    rng=Random(932)
    for side in (-1,1):
        # Three different rows, as seen vertically in 39456868193 @ 9.5 s.
        for z in np.arange(303.65,379,4.33):
            if abs(z-369.5)<6.1 or side==1 and abs(z-314.)<5.9:continue
            x=side*11.4
            place('tree',x,z,1.33+rng.random()*.19,rng.random()*tau)
            kind='pine' if int(z)%3 else 'tree'
            place(kind,side*17.17,z,1.39+rng.random()*.24,rng.random()*tau)
            if z<361.8:
                place('pine',side*23.46,z,1.29+rng.random()*.58,rng.random()*tau)
            g=ground(x,z)-y
            solid(x,g+1.38,z-343,.442,3.12,.442)
            for k in (-1,1):
                box(x+k*.713,g+.018,z-343,.113,.17,1.534,'a39988',12)
                box(x,g+.018,z-343+k*.71,1.34,.17,.11,'a39988',12)
        for z in [327.83,353.18]:
            place('avenue_light',side*10.83,z,.968,pi if side>0 else 0)
        for x,z,scale in [(20.66,404.86,1.12),(26.45,409.51,.94),(18.66,414.54,.87)]:
            place('pine',side*x,z,scale,rng.random()*tau)
        for j in range(18):
            place('bush',side*(15.98-.438*sin(j/17*pi)),400.9+j*.91,.746,rng.random()*tau)
        place('avenue_light',side*11.93,378.5,1.141,pi if side>0 else 0)
        place('portal_light',side*14.669,402.4,1.,pi if side>0 else 0)
        for z in range(304,454):
            if 364<=z<375 or 378<=z<398 or (side==1 and 309<=z<=317):continue
            for a,b,h0,h1,c in [(9.976,9.976,-.1,.079,'908c81'),
                (9.976,10.017,.079,.104,'d8d1c6'),(10.017,10.252,.104,.104,'b9b3a6'),
                (10.252,10.28,.104,-.04,'a19b8e')]:
                def p(x,d,h):return side*x,ground(x*side,z+d)+h-y,z+d-343
                quad(p(a,.005,h0),p(a,.994,h0),p(b,.994,h1),p(b,.005,h1),c,12)
            if z in (319,338,359,405,424):
                x=9.74*side
                base=ground(x,z)-y
                box(x,base+.004,z-343,.333,.032,.666,'46484c')
                for k in range(10):box(x,base+.022,z-.285+k*.064-343,.314,.022,.024,'818381')
    # Continuous radius-stone lip follows the arc. Two lowered returns.
    for a,b in zip(LIP,LIP[1:]):
        x,z=(a[0]+b[0])/2,(a[1]+b[1])/2
        upper=.112-.085*_ease((abs(x-MOUTH)-11.4)/2.5)
        box(x,ground(x,z)-y+upper-.102,z-343,hypot(a[0]-b[0],a[1]-b[1])-.004,.204,.304,'b7b4ac',12,atan2(b[1]-a[1],b[0]-a[0]))
    for z in (383.85,397.85):
        for k in range(-13,14):
            box(k,ground(k,z)-y+.004,z-343,.992,.028,.255,'999388' if k%3 else 'a6a095',12)

def build(place,paint,path_between):
    _paving(paint)
    _steps(place)
    _plant_basins()
    _avenue(place)
    for side in (-1,1):
        for z in np.arange(303.65,379,4.33):
            if abs(z-369.5)<6.1 or side==1 and abs(z-314.)<5.9:continue
            x=side*11.4
            paint(rect(x-.72,z-.72,x+.72,z+.72),13)
