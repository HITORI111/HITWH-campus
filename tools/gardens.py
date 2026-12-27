"""The two gardens seen from the central campus looking toward the sea.
Edited paths and roofs are laid out with hydro.p23/p26, not interchangeable
round parks. The pitch of the upper walkway follows actual ground.
"""
from math import pi,tau,atan2,sin,cos,hypot,ceil
from random import Random
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box as rect
from shapely.ops import unary_union
from buildkit import box,solid,cyl,beam,frame,triangle,tri,quad,ground,node
from geo import pts,roads
import hydro
from hydro import p23,p26
RIM='aaa9a5'
STONE='e1dace'
DARK='4e5f68'
BRASS='a69575'
WHITE='f2efe5'
WOOD='75513e'
ROUTES=[]
def paths(put,paint,path):
    ROUTES.clear()
    def step(project,array,w,code):
        curve=LineString([project(*p)for p in array])
        paint(curve.buffer(w*.5+.124,join_style=2),9)
        paint(curve.buffer(w*.5,join_style=2),code)
        ROUTES.append((w,curve))
        return curve
    def striped(project,array,w,code=12,band=17,period=6.1,length=2.18,skip=10.5):
        """Paint the alternating paving bands visible on the central axis.

        Aerial 23 shows short pale bands crossing the red walks from the
        rotunda toward each of the four outer junctions.  They are a surface
        treatment only: the unbroken centreline remains the walkable route.
        Keeping the bands as buffered short segments also follows the slight
        bend in the mapped walk instead of forcing a rectangular grid over it.
        """
        curve=step(project,array,w,code)
        start=min(skip,curve.length*.25)
        end=max(start,curve.length-skip)
        s=start
        while s<end:
            a=curve.interpolate(s)
            b=curve.interpolate(min(s+length,end))
            if a.distance(b)>.25:
                paint(LineString([a,b]).buffer(w*.5-.045,join_style=2),band)
            s+=period
        return curve
    lake=unary_union(list(hydro.LAKES.values())).buffer(.872)
    def hydro_allows(x,z):return not lake.contains(Point(x,z))
    # Aerial 23. The round eastern pavilion, four short diagonals, the
    # square on the west end, and the longer walk up to the bridge.
    centre=p23(509,364)
    cx,cz=centre
    pa=Point(centre)
    for rad,material in [(11.807,9),(11.64,12),(9.18,9),(9.031,0),(5.49,15)]:
        paint(pa.buffer(rad,quad_segs=28),11 if material==12 else material)
    # The long north-south and east-west walks carry the alternating
    # red/stone bands visible in aerial 23.  The old surface only painted
    # the red centreline, which made the formal garden read as a plain road
    # from above even though the hedge geometry was already present.
    for arm in [[(510,547),(508,61)],[(55,298),(213,295),(280,367),(507,363),(761,357),(837,277),(1079,270)]]:
        l=striped(p23,arm,2.985,12,17)
    for coords in [[(129,0),(322,184),(435,294)],[(879,-1),(703,164),(582,292)],
                   [(322,184),(508,55),(703,164)],[(210,296),(316,179)],[(703,165),(836,276)]]:
        step(p23,coords,1.678,17)
    # Distinct bands at the lower landings rather than a repeated stripe
    # material over the whole garden. Their spacing follows the aerial.
    for n,m in [(119,298),(154,296),(232,324),(258,347),(294,366),(336,366),(380,366),(918,276),(933,276)]:
        x,z=p23(n,m);paint(rect(x-1.557,z-.873,x+1.558,z+.873),11)
    for m in (148,193,220):
        x,z=p23(507,m);paint(rect(x-.897,z-1.552,x+.897,z+1.552),11)
    for u,v,r in [(208,295,3.713),(834,277,3.686),(322,184,2.616),(704,164,2.617)]:
        x,z=p23(u,v)
        paint(Point(x,z).buffer(r+.168),9)
        paint(Point(x,z).buffer(r),12)
        paint(Point(x,z).buffer(r*.387),0)
        put('blossom',x,z,.446 if r>3.1 else .298,.719*u)
    square=Polygon([p23(u,v)for u,v in [(510,-7),(577,56),(510,122),(438,57)]])
    paint(square.buffer(.196),9);paint(square,12);paint(square.buffer(-1.),11)
    paint(square.buffer(-2.85),12);paint(square.buffer(-3.54),0)
    # The cross at OSM 657768299 / 300 is rectangular paved space, not
    # another copy of the white rotunda. Its corners open onto the diagonals.
    x,z=roads[657768300].coords[2]
    for half,mat in [(10.05,9),(9.76,12),(8.46,15),(7.91,12)]:
        paint(rect(x-half,z-half,x+half,z+half),mat)
    for i in (657768299,657768300,657768301,657768302):
        q=roads[i];d=3.67 if i==657768300 else 2.58
        paint(q.buffer(d*.5),12)
        ROUTES.append((d,q))
    centre_bed=Point(p23(509,64))
    paint(centre_bed.buffer(1.49,quad_segs=5),0)
    put('bush',*p23(509,64),1.246,.71)
    # Aerial 26. The second square pavilion projects to the right in a
    # westward photo, placing it north of the main roof in the game.
    walk=step(p26,[(39,318),(209,305),(517,301),(728,285),(809,284)],2.497,3)
    step(p26,[(488,-107),(492,166),(503,301),(520,591)],2.377,3)
    for u in (245,297,356,579,604):
        x,z=p26(u,286+.041*(743-u))
        paint(rect(x-1.236,z-.299,x+1.236,z+.299),15)
    rim=step(p26,[(198,441),(212,142),(340,60),(436,37),(617,30),(715,77),
                   (782,143),(812,415),(746,527),(614,635),(382,642),(274,545),(198,441)],1.568,12)
    for a,b,r in [(743,521,4.25),(276,544,4.13),(277,89,3.488),(710,91,3.58)]:
        x,z=p26(a,b)
        paint(Point(x,z).buffer(r),3)
        paint(Point(x,z).buffer(r*.34),0)
        put('blossom',x,z,.544,a*.117)
    x,z=p26(500,286)
    paint(rect(x-5.544,z-5.537,x+5.56,z+5.531),3)
    paint(Point(p26(721,334)).buffer(5.932),15)
    # Short connector visible between the eastern lobe and the diagonal bridge.
    path([(-382.96,-460.1),(-377.6,-463.11),p26(603,36)],2.73,12)
    path([p26(39,318),(-353.43,-432)],2.53,17)

    # Garden borders and selected trees are placed after the paths
    # have been rasterised. See parterres.py.
    # Garden signs, climbing junipers and clipped planting at the rotunda.
    for u,v in [(296,50),(372,70),(465,48),(636,113),(684,61),(752,441),
                (638,538),(419,511),(391,514),(449,544),(403,80),(260,235),
                (275,223),(281,242),(245,317),(213,362),(202,379),(691,263)]:
        x,z=p23(u,v)
        if hydro_allows(x,z):put('bush',x,z,1.327 if u%3==0 else .944,v*.1)
    for x,z in [(-392.,-498.),(-412.8,-510.64),(-417.3,-467.),
                (-375.,-494.3),(-371.,-463.),(-333.,-497.63),(-286.,-468.9),(-256.,-485.5)]:
        if hydro_allows(x,z):put('lamp',x,z,.827,.0)
    for x,z,a in [(-388.68,-491.76,pi/2),(-396.144,-512.121,.07),(-418.79,-496.2,-pi/2),
                  (-376.32,-484.44,pi/2),(-259.4,-471.18,pi/2),(-258.88,-494.38,pi/2),
                  (-214.,-468.,pi),(-176.,-476.84,pi)]:
        if hydro_allows(x,z):put('bench',x,z,1.,a)

def dome():
    x,z=hydro.LILAC_PAVILION
    rec=node('lilac','丁香园 · 圆亭',x,z,'landmark')
    rec['control']='aerial 22 / 23, paths 657768300 + 657768303; footing dimensions approximate'
    eaves_radius=4.33
    # Draw the continuous circular treads, then approximate each tread by
    # small support strips inside the stone, with the topmost checked first.
    rec['walk_surfaces']=[]
    for radius,top,low,tone in ((4.18,.30,.18,STONE),(4.50,.18,.07,'c4bcb2'),(4.80,.07,-.16,'aba79d')):
        cyl(0,(top+low)*.5,0,radius,top-low,tone,32)
        safe=radius*cos(pi/32)
        rows=[safe*sin(j*pi/40) for j in range(-19,20)]
        for a,b in zip(rows,rows[1:]):
            v=(a+b)*.5
            width=2*(safe*safe-max(abs(a),abs(b))**2)**.5
            rec['walk_surfaces'].append(dict(center=[x,z+v],span=[width,b-a],y=rec['pos'][1]+top,yaw=0.))
    for i in range(8):
        a=i*pi/4+pi/8.
        u,v=3.606*cos(a),3.606*sin(a)
        cyl(u,2.22,v,.19,4.28,WHITE,10,.176)
        for level in (.356,.568,3.839,4.137):
            cyl(u,level,v,.273,.214,STONE,10,.258)
        solid(u,2.25,v,.449,4.53,.449)
    for y,r,h,c in [(4.25,4.25,.228,STONE),(4.53,eaves_radius,.328,WHITE),
                    (4.79,4.21,.323,'a4a69e'),(4.98,eaves_radius,.129,WHITE)]:
        cyl(0,y,0,r,h,c,6)
    # Six roof seams lead from the corners of the faceted eaves.
    def p(a,f,extra=0):
        r=(4.23*cos(pi/6)/cos(a%(pi/3)-pi/6)+extra)*cos(f)
        return (r*cos(a),4.987+(2.973+extra)*sin(f),r*sin(a))
    for i in range(48):
        a,b=tau*i/48,tau*(i+1)/48
        for j in range(12):
            f,g=j*pi/24,(j+1)*pi/24
            quad(p(a,f),p(a,g),p(b,g),p(b,f),'f3efe7',17)
            if i%8==0:beam(p(a,f,.049),p(a,g,.049),.047,DARK,5)
    cyl(0,8.063,0,.266,.414,DARK,12,.138)
    cyl(0,8.417,0,.144,.532,BRASS,9,.023)

def pavilions():
    x,z=hydro.HAITANG_PAVILIONS[0]
    pivot=ground(x,z)
    rec=node('crabapple','海棠园 · 方亭',x,z,'landmark')
    rec['control']='aerial 24 / 26, orientation from south creek and N hall'
    rec['kiosks']=[]
    rec['walk_surfaces']=[]
    for j,(xx,zz) in enumerate(hydro.HAITANG_PAVILIONS):
        rec['kiosks'].append([xx,zz])
        y=ground(xx,zz)-pivot
        u=xx-x;v=zz-z
        side=3.439 if j else 3.321
        for w,d,top,bottom,tone in [(8.14,8.15,.24,.12,STONE),(8.70,8.71,.12,-.15,'d8c5ae')]:
            box(u,y+(top+bottom)*.5,v,w,top-bottom,d,tone,12)
            rec['walk_surfaces'].append(dict(center=[xx,zz],span=[w,d],y=pivot+y+top,yaw=0.))
        for a in (-1,1):
            for b in (-1,1):
                i,k=u+a*side,v+b*side
                cyl(i,y+.519,k,.346,.673,STONE,8)
                cyl(i,y+2.128,k,.189,3.854,WOOD,10,.178)
                for h in (3.446,3.735):
                    box(i,y+h,k,.58,.194,.611,'a47553')
                solid(i,y+2.162,k,.425,4.339,.425)
            box(u+side*a,y+3.965,v,.328,.58,7.744,WOOD)
            box(u,y+3.978,v+side*a,7.744,.586,.291,WOOD)
        box(u,y+4.269,v,8.347,.326,8.347,DARK)
        # Four panelled faces, overhanging tile rolls and corner beads.
        def ring(a,t,f):
            P,Q=np.array([cos(a),sin(a)]),np.array([-sin(a),cos(a)])
            dx,dz=4.439*(P+Q*t)*(1.-f)
            return (u+dx,y+4.331+f*2.616+.167*f*f+.06*t*t,v+dz)
        for k in range(4):
            a=pi*k/2
            for j0 in range(23):
                low,high=-1.+j0*2/23,-1.+(j0+1)*2/23
                for t in range(4):
                    p,q=t*.25,(t+1)*.25
                    quad(ring(a,low,p),ring(a,low,q),ring(a,high,q),ring(a,high,p),
                         ['586971','5f707c','637480'][(k+t+j0)%3],17)
                    beam(ring(a,low,p),ring(a,low,q),.026,'7a8992',4)
                beam(ring(a,low,0),ring(a,high,0),.117,'85929b',6)
            beam(ring(a,1.,0.),ring(a,1.,1.),.114,'bcc3c3')
        cyl(u,y+7.269,v,.132,.392,BRASS,9,.043)

def add(put,paint,path):
    paths(put,paint,path)
    dome()
    pavilions()
    paint(Point(-98,-349).buffer(12),0)
    for i in [hydro.SUN,hydro.MOON]:
        p=hydro.LAKES[i]
        line=p.buffer(5.83).exterior
        for m in range(0,int(line.length),10):
            pt=line.interpolate(m)
            if abs(pt.x-3)>15.24:
                put('willow' if m%40==0 else 'tree',pt.x,pt.y,1.06,m)
