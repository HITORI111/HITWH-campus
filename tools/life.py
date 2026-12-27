"""Grounded campus props and independently switchable event sets.

The foliage IDs are seasonal shader inputs. Prototypes are single meshes shared
by MultiMesh instances. Event origins and all measurements are in campus metres.
"""
from math import cos, sin, pi, tau, hypot
from random import Random

from buildkit import node, box, cyl, beam, tri, quad, solid, sign, ground
from geo import roads

BARK, IRON, SILVER, IVORY = "765741", "273542", "b9cfda", "fff5d6"
RED, BLUE, JADE, GOLD = "df3046", "2359b4", "108f80", "ffbd38"


def _lobe(x, y, z, r, h, color, kind, phase, n=5):
    """Faceted broadleaf mass with two staggered, slightly irregular rings."""
    def ring(radius, level, offset):
        out = []
        for i in range(n):
            a = i * tau / n + phase + offset
            k = radius * (1 + .092 * sin(i * 1.9 + phase))
            out.append((x + k*cos(a), y + level + .11*h*sin(i*3.1+phase), z + k*sin(a)))
        return out
    low, high = ring(r, -.29*h, 0), ring(r*.84, .47*h, pi/n)
    for i in range(n):
        tri((x,y-h,z), low[i-1], low[i], color, kind)
        tri(low[i-1], high[i-1], low[i], color, kind)
        tri(high[i-1], high[i], low[i], color, kind)
        tri((x-.08*r,y+h,z), high[i], high[i-1], color, kind)


def _twig(start, end, radius, tip, color=BARK):
    rings = []
    for (x,y,z), r in ((start,radius),(end,tip)):
        rings.append([(x+r*cos(i*tau/3),y,z+r*sin(i*tau/3)) for i in range(3)])
    a,b = rings
    for i in range(3):
        quad(a[i-1],b[i-1],b[i],a[i],color)


def _stem(profile, n=6):
    """Revolve an uncapped profile with individual bark / metal bands."""
    for j,(y,r,col) in enumerate(profile):
        ring=[(r*cos(tau*i/n),y,r*sin(tau*i/n)) for i in range(n)]
        if j:
            for i in range(n):
                quad(last[i-1],ring[i-1],ring[i],last[i],col)
        last=ring


def _finish_foliage(obj):
    """Gradient over each spray, respecting the material/season byte.
    Tilt normals toward the outer crown. Fine geometry keeps some facet light.
    Trunk wood and bare branches are unchanged.
    """
    verts=obj['verts']
    for i,v in enumerate(verts):
        if v[9]==0:
            continue
        x,y,z=v[:3]
        nx,ny,nz=v[3:6]
        u,occlusion=v[10:12]
        # u is illuminated outer growth, occlusion marks sheltered branch bases.
        r=hypot(x,z)
        rx=x/max(.001,r)
        rz=z/max(.001,r)
        a=.21 if ny<0 else .34
        m=nx*a+rx*.64
        n=ny*a+.08+u*.68
        o=nz*a+rz*.64
        length=max(.001,hypot(m,n,o))
        fleck=sin(x*15.73+y*6.11-z*15.18)*.118
        scale=(.55+.85*u+.04*r+fleck)*(1-.32*occlusion)
        rgb=tuple(min(1,c*scale) for c in v[6:9])
        verts[i]=(*v[:3],m/length,n/length,o/length,*rgb,*v[9:])


def _spray(center,r,h,phase,kind,col,rng,lite=False,flat=False):
    """Curved sprays of leaves radiating from a branch tip.
    The profile oscillates around a tilted axis. No rigid sphere meshes.
    """
    from buildkit import triangle
    x,y,z=center
    n=7 if lite else 10
    high=(x+.12*r*cos(phase),y+.79*h,z+.12*r*sin(phase))
    low=(x,y-.66*h,z)
    shadow=(.04,1)
    edge=(.60,0)
    sun=(.92,.05)
    mid=(.42,.35)
    def point(a,radius,offset):
        return x+radius*r*cos(a),y+offset*h,z+radius*r*sin(a)
    ring=[]
    for i in range(n):
        a=phase+tau*(i+rng.uniform(-.17,.17))/n
        k=rng.uniform(.69,1.05)
        t=.21*cos(phase-a)+rng.uniform(-.24,.27)
        ring.append(point(a,k,t))
    for i in range(n):
        a=phase+tau*(i-.5)/n
        p,q=ring[i-1],ring[i]
        crest=point(a,rng.uniform(.39,.87),rng.uniform(.46,.99))
        tip=point(a,rng.uniform(.95,1.39),rng.uniform(-.61,-.11))
        triangle(high,q,p,col,kind,sun,mid,edge)
        triangle(low,p,q,col,kind,shadow,edge,mid)
        triangle(p,q,tip,col,kind,edge,mid,shadow)
        if lite:
            continue
        triangle(high,q,crest,col,kind,mid,edge,sun)
        triangle(crest,p,high,col,kind,sun,mid,edge)
        triangle(crest,tip,p,col,kind,sun,shadow,mid)
        if not flat and i%2:
            # Small lateral shoots break the regular sawtooth of the fringe.
            tip2=point(a+.15,rng.uniform(1.03,1.38),rng.uniform(-.4,.46))
            triangle(q,tip2,crest,col,kind,shadow,edge,sun)
            triangle(q,tip,tip2,col,kind,mid,shadow,edge)


def _broadleaf(flower,far=False):
    # Snow #40 shows whitewashed trunks and open, closely forked winter crowns.
    # Independent random streams keep branch positions fixed across LODs.
    name="blossom" if flower else "tree"
    obj=node(name+("_far" if far else ""), "海棠" if flower else "行道树",0,0,"prototype")
    k=.79 if flower else 1.
    rng=Random(74 if flower else 37)
    foliage=Random(153 if flower else 122)
    leaves=["245333","376926","347438","406725","487e30","63983a","49842c","698d2a"]
    bark="695140" if flower else "685e4b"
    _stem([(-.42,.275*k,None),(1.18*k,.184*k,"ded9c6"),
           (2.63*k,.149*k,bark)],4 if far else 9)
    if not far:
        _stem([(-.32,.38*k,None),(.19,.235*k,"c9c4b0")],8)
        for i in range(9):
            a=i*2.399
            y=(1.31+.14*i)*k
            r=(.187-.0035*i)*k
            tri((r*cos(a),y,r*sin(a)),(r*cos(a+.21),y+.06,r*sin(a+.21)),
                ((r-.005)*cos(a+.13),y+.26,(r-.005)*sin(a+.13)),"978772")
    _twig((0,2.55*k,0),(.21,5.6*k,-.13),.16*k,.095*k,bark)
    _twig((.21,5.6*k,-.13),(-.15,9.12*k,.32),.095*k,.022*k,bark)
    for i in range(8):
        a=i*2.399+(1.1 if flower else .18)
        dx,dz=k*cos(a),k*sin(a)
        h=(2.36+i*.48)*k
        o=(.21*min(1,i/7),h,-.13*i/7)
        reach=(1.44 if flower else 1.22)-.074*i+rng.uniform(-.09,.1)
        elbow=(dx*reach,h+k*(.97+.11*cos(a)),dz*reach)
        tip=(dx*reach*1.79+.14*dz,h+k*2.42,dz*reach*1.79-.14*dx)
        leaf=5 if flower and i%3!=0 else 3
        if far:
            _twig(o,tip,.118*k,.023*k,bark)
            _spray(tip,1.74*k,1.92*k,a,leaf,leaves[i],foliage,True)
            continue
        _twig(o,elbow,(.145-i*.007)*k,.079*k,bark)
        _twig(elbow,tip,.084*k,.037*k,bark)
        _spray(tip,1.33*k,1.67*k,a,leaf,leaves[i],foliage)
        for j in [-1,1]:
            b=a+j*(.50+.2*foliage.random())
            u,v=k*cos(b),k*sin(b)
            arm=(elbow[0]+.86*u-j*.45*v,elbow[1]+k*(.67+.41*foliage.random()),
                 elbow[2]+.86*v+j*.45*u)
            bud=(arm[0]+.48*u,arm[1]+k*(.46+.76*foliage.random()),arm[2]+.48*v)
            _twig(elbow,arm,.064*k,.036*k,bark)
            _twig(arm,bud,.038*k,.009*k,bark)
            _twig(arm,(arm[0]+.37*u-.45*v,arm[1]+.59*k,arm[2]+.37*v+.45*u),.027*k,.007*k,bark)
            _twig(tip,(tip[0]+.74*u,tip[1]+k*(1.11+.25*j),tip[2]+.74*v),.041*k,.007*k,bark)
            outer=5 if flower and j==1 else 3
            col=leaves[max(0,min(7,i+j))]
            _spray(bud,.97*k,1.12*k,b,outer,col,foliage,lite=(i%2==1 and j<0))
    _spray((-.14,8.03*k,.28),1.62*k,1.54*k,.78,5 if flower else 3,leaves[-1],foliage,far)
    _finish_foliage(obj)


def _willow(far=False):
    """Lake walk 00:57 and 01:06. The low broken curtain sits outside the forks."""
    from buildkit import triangle
    obj=node("willow_far" if far else "willow","垂柳",0,0,"prototype")
    rng=Random(866)
    _stem([(-.4,.375,None),(.88,.213,"dfdccc"),(2.48,.175,"574c39")],5 if far else 10)
    _twig((0,2.2,0),(.12,5.9,.07),.19,.045,"584833")
    greens=["245635","346530","387230","416b28","517c26","568233","587c2a","749435"]
    _spray((.12,6,.07),2.24,1.77,.5,3,greens[-1],rng,far)
    for i in range(7):
        a=2.399*i
        x,z=cos(a),sin(a)
        y=4.45+.27*i
        start=(0,2.14+i*.19,0)
        joint=(x*1.58,y-.56,z*1.58)
        outer=(x*2.64,y,z*2.64)
        if far:
            _twig(start,outer,.143,.033)
        else:
            _twig(start,joint,.147,.087)
            _twig(joint,outer,.091,.021)
            for side in [-1,1]:
                _twig(joint,(x*2.54-z*side,y+.3,z*2.54+x*side),.066,.017)
        _spray(outer,1.47,1.53,a,3,greens[i+1],rng,far)
        count=2 if far else 11
        for j in range(count):
            b=a+((j+.5)/count-.5)*1.24
            rx,rz=cos(b),sin(b)
            length=2.6+rng.uniform(-.24,.44)
            span=(.62 if far else .21)*rng.uniform(.73,1.3)
            bottom=rng.uniform(1.05,3.33)
            col=greens[rng.randrange(1,7)]
            def point(t,s):
                reach=length+.59*sin(t*2.67)
                w=span*(1-.76*t)*s+.092*sin(t*10+b*6)
                return (rx*reach-w*rz,y+.35-t*(y+.35-bottom),rz*reach+w*rx)
            segs=2 if far else 6
            for seg in range(segs):
                t=seg/segs
                t2=(seg+1)/segs
                p,q=point(t,-1),point(t,1)
                u,v=point(t2,1),point(t2,-1)
                triangle(p,q,u,col,3,(.62,0),(.32,.38),(.83,0))
                triangle(p,u,v,col,3,(.5,.3),(.83,0),(.41,.42))
                if not far and seg%2:
                    triangle(p,u,point(t2,1.9),col,3,(.4,.2),(.7,0),(.8,0))
    _finish_foliage(obj)


def _pine(far=False):
    from buildkit import triangle
    obj=node("pine_far" if far else "pine","常绿松",0,0,"prototype")
    cyl(0,4.42,0,.205,9.6,"604b3d",5 if far else 8,r2=.055)
    rng=Random(352)
    shade="173d30"
    # Tapered whorls with shingled drooping sprays and a smaller upturned leader.
    for j,col in enumerate(["224b38","26533e","265741","285f42","32684b","397255","417654"]):
        y=1.94+j*1.12
        reach=2.47-.25*j
        n=6 if far else 8
        for i in range(n):
            a=i*tau/n+j*2.39
            r=reach*(1+.13*cos(i*5+j))
            def p(length,dy,lateral=0):
                return (r*(cos(a)*length-sin(a)*lateral),y+dy,r*(sin(a)*length+cos(a)*lateral))
            tip=p(1,-.52+.29*cos(j+3*i))
            root=p(0,1.68)
            ridge=p(.64,.57)
            if not far:
                _twig(p(0,.18),p(.78,.024),.063,.012,"574337")
            for side in (-1,1):
                outside=p(.79,-.29,(.50 if far else .41)*side)
                triangle(root,outside,ridge,col,4,(.3,1),(.48,.1),(.82,0))
                triangle(ridge,outside,tip,col,4,(.82,0),(.24,.61),(.66,0))
                triangle(tip,outside,p(0,.1),shade,4)
                if far:
                    continue
                for k in range(4):
                    depth=.19+k*.17
                    height=1.51-depth*2
                    edge=p(depth+.35,height-.82+rng.uniform(-.22,.27),
                           side*(.4-.043*k)*rng.uniform(.79,1.23))
                    a0=p(depth,height)
                    joint=p(depth+.24,height-.25,.23*side)
                    end=p(depth+.37,height-.67)
                    triangle(a0,joint,edge,col,4,(.33,.6),(.91,0),(.53,.12))
                    triangle(a0,edge,end,col,4,(.6,.35),(.47,.25),(.23,.2))
                    triangle(joint,p(depth+.42,height-.34,.19*side),edge,col,4,(.95,0),(.84,0),(.29,.63))
    _spray((0,9.21,0),.79,1.22,1,4,"4a8155",rng,True)
    _finish_foliage(obj)


def _street():
    obj=node("bush","绿篱",0,0,"prototype")
    rng=Random(516)
    _stem([(-.35,.64,None),(.31,.78,"28572a"),(.73,.67,"426826")],8)
    _spray((0,.63,0),.89,.44,.42,4,"51872a",rng,flat=True)
    for i in range(7):
        a=i*tau/7
        _spray((.61*cos(a),.61+.085*sin(i*2),.61*sin(a)),.36,.41,a,4,
               ["64883a","598339","486f28"][i%3],rng,True)
    _finish_foliage(obj)
    import lighting
    lighting.models()
    import foodfront
    foodfront.curb_seat()
    node("bench","木条长椅",0,0,"prototype")
    redwood="8b3929"
    for x in (-.96,.96):
        box(x,.42,-.30,.064,1.2,.064,redwood)
        box(x,.64,-.015,.073,.055,.61,"a34432")
        box(x,.21,.23,.058,.85,.058,redwood)
        box(x,.19,-.032,.042,.04,.54,redwood)
        box(x,.412,-.032,.067,.075,.54,redwood)
    for i in range(5):
        box(0,.469,-.208+.104*i,1.93,.052,.097,["a94733","b0563b"][i%2])
    for y in (.544,.931):
        box(0,y,-.28,1.90,.074,.055,"a34532")
    for i in range(15):
        box((i-7)*.123,.732,-.28,.056,.34,.029,redwood)


def _clock():
    """A planted 12-notch gear and ground-plane hands, based on aerial #17."""
    dial=node("clock","工大时刻",-98,-349,"landmark")
    def bed(x,z):
        return ground(x-98,z-349)-ground(-98,-349)
    def annulus(ri,ro,level,thickness,color,kind,n=96):
        def point(i,r,dh):
            a = tau*i/n
            x,z = r*cos(a),r*sin(a)
            return x,bed(x,z)+level+dh,z
        for i in range(n):
            p,q,u,v=point(i,ri,0),point(i+1,ri,0),point(i+1,ro,0),point(i,ro,0)
            quad(p,q,u,v,color,kind)
            if thickness:
                quad(v,u,point(i+1,ro,-thickness),point(i,ro,-thickness),color,kind)
                quad(q,p,point(i,ri,-thickness),point(i+1,ri,-thickness),color,kind)
    annulus(.01,8.86,.10,.18,"95ac54",4)
    annulus(5.58,6.98,.27,.22,"912d4e",0)
    annulus(6.98,7.22,.31,.29,"406639",4)
    annulus(8.28,8.97,.54,.74,"336c36",4)
    # Compact evergreen edge and a planted cushion border around the dial.
    # The blossoms disappear with the deciduous trees in winter.
    for i in range(96):
        a=i*tau/96
        x,z=8.61*cos(a),8.61*sin(a)
        _lobe(x,bed(x,z)+.42,z,.48,.26,("336632","457837","406a26")[i%3],4,a,4)
        x,z=6.23*cos(a),6.23*sin(a)
        _lobe(x,bed(x,z)+.34,z,.45,.23,("d97268","953447","c5504c")[i%3],3,a,4)
    # The recording at 00:07 shows twelve hollow metal frames, not minute ticks.
    # Amber gear and green dial outlines are picked out in aerial #39.
    annulus(6.97,7.08,.53,.08,"df9b53",2)
    for i in range(12):
        a=i*tau/12
        def point(r,u,h):
            return r*cos(a)-u*sin(a),h,r*sin(a)+u*cos(a)
        dim=.54 if i%3==0 else .25
        for k in (-1,1):
            box(*point(5.88,k*.26,.58),dim*2,.062,.06,"49b465",2,rot=a)
            box(*point(5.88+dim*k,0,.58),.06,.062,.58,"49b465",2,rot=a)
            box(*point(5.88,k*.24,.38),.045,.37,.045,"687d74")
            box(*point(9.20,k*1.31,.68),1.21,.051,.06,"df9b53",2,rot=a)
        box(*point(9.05,0,.24),1.49,.84,2.65,"386b30",4,rot=a)
        box(*point(9.8,0,.68),.072,.052,2.68,"df9b53",2,rot=a)
        beam(point(8.82,1.29,.68),point(8.28,3.33,.68),.042,"df9b53",4)
        cyl(*point(7.78,0,.29),.1,.37,IRON,8)
        cyl(*point(7.78,0,.48),.17,.11,IVORY,8,kind=2)
    # Outline of the tower and its wings, lying flat underneath the hands.
    for side in (-1,1):
        for x1,x2,z1,z2 in [(2.42,4.85,.17,1.11),(1.05,2.42,-.84,1.11),
                             (0,1.05,-1.78,1.11),(0,.5,-2.54,-1.78),(0,.3,-3.12,-2.54)]:
            for z in (z1,z2):
                box(side*(x1+x2)/2,.204,z,x2-x1,.052,.061,"efae51",2)
            for j in range(6):
                box(side*(x1+(x2-x1)*j/5),.201,(z1+z2)/2,.04,.05,z2-z1,"efae51",2)
    box(0,.206,-3.55,.064,.056,.86,"efae51",2)
    # A static dial matching the source, not the device clock.
    for a,length,width,h,c in [(3.97,4.22,.51,.59,IVORY),(2.45,5.74,.36,.77,IVORY),(-1.1,6.6,.145,.94,RED)]:
        lead,tail=(length-.9)/2,length+.9
        x,z=lead*cos(a),lead*sin(a)
        box(x,h,z,tail,.14,width,c,rot=a)
    cyl(0,.62,0,.48,.94,"315261",16)
    cyl(0,1.12,0,.16,.16,RED,12)
    # Work in image coordinates, rotate the complete dial to the park path below.
    box(0,.1,10.7,4.6,.27,1.13,"a39c84")
    box(0,.42,10.7,4.28,.59,.65,"e9dfca")
    box(0,.734,10.7,4.38,.056,.73,"fff7dc")
    sign("工  大  时  刻",0,.43,11.05,.36,"9d3037")
    solid(0,.36,10.7,4.4,.73,1.02)
    for side in (-1,1):
        for i in range(34):
            box(side*(2.4+.24*i),.215,10.24,.063,.48,.064,"f1eee3")
        box(side*6.34,.298,10.24,8,.073,.055,"f1eee3")
    # 1920 in raised numerals visible from above.
    for i,digit in enumerate(("bc","abged","abgfc","abcdef")):
        x=(i-1.5)*.87
        for segment,dx,dz,wx,wz in (
            ("a",0,-.48,.65,.13),("b",.27,-.24,.13,.47),("c",.27,.24,.13,.47),
            ("d",0,.48,.65,.13),("e",-.27,.24,.13,.47),("f",-.27,-.24,.13,.47),("g",0,0,.65,.13)):
            if segment in digit:
                box(x+dx,bed(x+dx,2.67+dz)+.265,2.67+dz,wx,.16,wz,IVORY)
    # The clock and its title face the open side of the half-loop in aerial #17.
    a=1.39
    def turn(x,z):
        return x*cos(a)-z*sin(a), x*sin(a)+z*cos(a)
    for i,(x,y,z,nx,ny,nz,*attribs) in enumerate(dial['verts']):
        x,z=turn(x,z)
        nx,nz=turn(nx,nz)
        dial['verts'][i]=(x,y,z,nx,ny,nz,*attribs)
    for rec in dial['solids']:
        rec[0],rec[2]=turn(rec[0],rec[2])
        rec[-1]+=a
    for rec in dial['signs']:
        rec[1],rec[3]=turn(rec[1],rec[3])
        rec[-1]+=a


def _shelter(x,z,col,side,number=0):
    """Peaked, open-sided folding awning. All counters face the street."""
    top = (x,3.34,z)
    points = [(x+dx,2.31,z+dz) for dx,dz in ((-1.56,-1.56),(-1.56,1.56),(1.56,1.56),(1.56,-1.56))]
    for i,p in enumerate(points):
        left = points[i-1]
        mid = ((left[0]+p[0])/2,2.34,(left[2]+p[2])/2)
        tri(left,mid,top,col)
        tri(mid,p,top,col)
        px,pz=x+(p[0]-x)*.94,z+(p[2]-z)*.94
        box(px,1.14,pz,.052,2.4,.052,SILVER)
    box(x,2.22,z,3.13,.21,3.13,col)
    box(x,2.11,z,3.14,.035,3.14,IVORY)
    # The front valance and a pinboard are readable at eye height.
    tx=x-side*.94
    box(tx,.4,z,.62,.8,2.40,col)
    box(tx,.82,z,.68,.064,2.46,"ebd6b8")
    solid(tx,.42,z,.67,.84,2.45)
    for i in range(3):
        box(tx,.905,z+.65*(i-1),.31,.12,.32,[IVORY,GOLD,JADE][(number+i)%3])
    if number:
        box(x+1.25*side,1.31,z,.12,1.43,2.36,IVORY)
        box(x+1.17*side,1.73,z,.04,.27,2.23,col)
        for k in [-1,0,1]:
            box(x+1.17*side,1.24,z+.65*k,.04,.47,.52,[JADE,GOLD,RED][k])
        sign("航天嘉年华",x-1.59*side,2.23,z,.15,IVORY,side*pi/2)


def _market():
    node("market","学子路步行街 · 活动",-304,-345,"event")
    spine=roads[142917707]
    def center(z):
        for (a,b),(c,d) in zip(spine.coords, list(spine.coords)[1:]):
            if min(b,d)<=z-345<=max(b,d) and b!=d:
                return a+304+(z-345-b)*(c-a)/(d-b)
        raise ValueError(f"学子路不在 z={z-345} 范围内")
    colors = (BLUE,BLUE,JADE,BLUE,RED,RED,JADE,BLUE,RED,RED)
    for i in range(10):
        z=-11.65+3.63*i
        x=center(z)
        for side in (-1,1):
            _shelter(x+side*3.29,z,RED,side,i*2+(side+3)//2)
    z=28
    x=center(z)
    # Continuous torus, so the seams never expose a sliver of sky between panels.
    def tube(i,j):
        a,b=pi*i/48,tau*j/16
        radius=4.65+.47*cos(b)
        return x+radius*cos(a),radius*sin(a),z+.47*sin(b)
    for i in range(48):
        tier=min(i,47-i)//2
        col=(BLUE,GOLD,JADE)[tier] if tier<3 else RED
        for j in range(16):
            quad(tube(i,j),tube(i+1,j),tube(i+1,j+1),tube(i,j+1),col)
    for side in (-1,1):
        cyl(x+4.65*side,.09,z,.59,.21,RED)
        solid(x+4.65*side,1,z,.9,2,.86)
    # The title follows the inflated arch; the letter baselines are tangent.
    for i,letter in enumerate("“海上生明月 九天揽星河”航天嘉年华"):
        if letter.isspace():continue
        a=(i-8.5)*.088
        sign(letter,x+4.64*sin(a),4.64*cos(a),z+.492,.389,IVORY)
        import buildkit
        buildkit.current['signs'][-1].append(-a)


def _truss(a,b):
    """Rectangular lattice panel with a diagonal in each cell."""
    x,y,z=a
    dx,dy,dz=(b[i]-a[i] for i in range(3))
    n=max(1,round(hypot(dx,dy,dz)/.8))
    def pt(i,s):
        return (x+dx*i/n+(s*.19 if dy else 0),y+dy*i/n+(0 if dy else s*.19),z+dz*i/n)
    for side in [-1,1]:
        beam(pt(0,side),pt(n,side),.055,SILVER,5)
    for i in range(n):
        beam(pt(i,-1),pt(i,1),.032,SILVER,4)
        beam(pt(i,-1 if i%2 else 1),pt(i+1,1 if i%2 else -1),.033,IVORY,4)


def _concert():
    show=node("concert","毕业歌会",5.32,123.,"event")
    show['seats']=[]
    show['stage']=[15.5,7.36,.29,16.1,7.94]
    # Shallow, curved apron as seen at 00:28 in the 2026 admissions video.
    cyl(0,.13,0,15.5,.32,"aca7ad",56,rz=7.36)
    cyl(0,.07,0,16.1,.21,"d8d3ce",56,rz=7.94)
    for x in (-10.5,10.5):
        for z in (-3.6,4.6):
            _truss((x,.29,z),(x,6.48,z))
            box(x,.62,z,.66,.64,.67,IRON)
            solid(x,3.27,z,.61,6.2,.64)
        _truss((x,6.32,-3.6),(x,6.32,4.6))
        for k in range(3):
            # Tower of speakers.
            box(x,.74+.88*k,-4.33,1.05,.86,.79,"141c29")
            beam((x,.74+.88*k,-4.75),(x,.74+.88*k,-4.77),.324,"34445b",12)
            beam((x,.74+.88*k,-4.78),(x,.74+.88*k,-4.80),.233,"101b26",12)
        solid(x,1.62,-4.33,1.1,2.65,.85)
    _truss((-10.5,6.32,4.58),(10.5,6.32,4.58))
    # Pairs of side light bars frame the stage and separate the LED walls.
    for side in (-1,1):
        x=6*side
        box(x,3.1,4,.38,5.66,.42,"172643")
        for k in range(8):
            box(x,.86+.64*k,3.76,.21,.36,.08,["73bce5","ffdc48"][k%2],2)
        for i in range(6):
            z=-3.3+i*1.26
            box(10.48*side,6.03,z,.4,.52,.46,IRON)
            box(10.27*side,5.93,z-.24,.19,.235,.08,["93dff4","eab861"][i%2],2)
        for k in range(5):
            x=side*(.97+1.75*k)
            cyl(x,.306,.6,.65,.018,"b59a54",14,kind=2)
        for k in range(3):
            x=side*(1.4+k*3.9)
            box(x,.49,-4.66,1.08,.41,.7,"1a2439")
            box(x,.51,-5.02,.95,.17,.045,"5d83a1")
            solid(x,.49,-4.66,1.08,.41,.7)
    for i in range(-10,11):
        x=i*.96
        beam((x,6.17,4.54),(x,5.89,3.96),.22,IRON)
        col=["ffde53","429af3","ffda39"][i%3]
        beam((x,5.89,3.96),(x,5.79,3.73),.155,col,8)
        box(x,5.83,3.68,.28,.26,.07,col,2)
    for x in (-8.25,0,8.25):
        w=4 if x else 11.5
        box(x,3.01,4.11,w,5.43,.32,IRON)
        solid(x,3.01,4.11,w,5.43,.32)
        # Sampled colour families only. Do not reproduce a particular display asset.
        for j,col in enumerate(["31a9b2","5bb7b4","dfaf74","8a9bb4","627ea9","4375a4","1c859e","209bb2"]):
            box(x,1.12+.60*j,3.935,w-.2,.602,.056,col,2)
        if x==0:
            # A small line drawing of the campus silhouette on the right.
            for y,width,height in [(2.22,2,.45),(2.62,.8,.39),(2.91,.54,.26),(3.15,.28,.26),(3.42,.055,.37)]:
                box(-4.25,1.1+(y-2.22)*.82,3.867,width,height*.82,.019,"f8e2ac",2)
        else:
            for j,text in enumerate(["青春不散场","未来正启航"]):
                for i,ch in enumerate(text):
                    sign(ch,x-.47+j*.89,4.42-.58*i,3.81,.47,IVORY,pi)
    box(0,6.41,4.08,6.92,.89,.115,"303d60")
    sign("青春HIT远航",0,6.4,3.92,.81,IVORY,pi)
    box(0,3.43,3.84,10.44,1.1,.115,"254875",2)
    sign("2025年毕业歌会",0,3.43,3.74,.9,IVORY,pi)
    for x in (-4.65,-2.81,-.941,.941,2.81,4.65):
        cyl(x,.34,-2.98,.32,.1,IRON,10)
        cyl(x,1.05,-2.98,.034,1.36,IRON,7)
        beam((x,1.70,-3.04),(x,1.78,-2.76),.065,SILVER)
        solid(x,1.02,-2.98,.135,1.62,.151)
    # Two blocks of audience chairs leave a clear aisle to the stage.
    for side in (-1,1):
        for j in range(4):
            z=-8.4-1.33*j
            for i in range(8):
                x=side*(2.3+i*.8)
                box(x,.42,z,.51,.08,.5,"283338")
                box(x,.71,z-.24,.54,.56,.065,"20262c")
                for dx in (-.21,.21):
                    box(x+dx,.21,z,.045,.44,.42,SILVER)
                if (i+6*j+(1 if side<0 else 2))%11:
                    show['seats'].append([x,.46,z+.038,pi,(i+j)%3])
            solid(side*5.1,.45,z,6.15,.94,.56)
    # Small side area visible in 00:28, outside the stage foot.
    _shelter(-17.7,1.27,RED,1)


def _stands():
    from stadium import stands
    stands()


def _sports():
    show=node("sports","运动会",-261,161,"event")
    show['seats']=[]
    rng=Random(8352)
    from stadium import WEST_ROWS,row_h,row_r
    for j in range(1,WEST_ROWS,2):
        for k in range(-40,41):
            if abs(k-round(k/21)*21)>1 and rng.random()<.73:
                show['seats'].append([-row_r(j)-.042,row_h(j)+.421,k+rng.uniform(-.069,.069),-pi*.5,rng.randrange(4)])
    for i in range(8):
        z=-38.5+i*11
        x=-48.8
        box(x,.76,z,.14,1.28,9.8,RED)
        sign("哈尔滨工业大学（威海）",x+.1,.8,z,.59,IVORY,-pi/2)
        solid(x,.76,z,.16,1.36,9.8)
    for side in [-1,1]:
        for i in range(8):
            z=-40+i*10.2
            x=side*49.6
            cyl(x,2.61,z,.047,5.36,SILVER,6)
            col=(RED,GOLD,BLUE,JADE)[i%4]
            quad((x,5.2,z),(x,4.15,z),(x+.22,3.99,z+1.42),(x+.22,5.04,z+1.42),col)
            tri((x+.22,3.99,z+1.42),(x-.12,4.52,z+2.72),(x+.22,5.04,z+1.42),col)
    # The home straight remains open in the supplied sports-day frame.
    box(-41.9,.039,28,12.6,.04,.25,IVORY)
    for x in [-35,-48.1]:
        for z in [-40,-22,-4,13,24]:
            cyl(x,.27,z,.22,.54,"ef683d",7,r2=.075)
            cyl(x,.31,z,.16,.1,IVORY,7,r2=.137)
    for z in [-38,-34,-30,-26,-22,-18,8,12,16]:
        _shelter(-33.9,z,RED if z%8==2 else BLUE,1)


def build():
    for far in [False,True]:
        _broadleaf(False,far)
        _broadleaf(True,far)
        _pine(far)
        _willow(far)
    _street()
    _clock()
    _stands()
    _sports()
    _market()
    _concert()
