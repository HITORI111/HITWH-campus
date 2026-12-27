"""Two building wings in B71: photo 31 looking south and 24 looking
west. The short ends
have a triangular surround over three slots. Accessory details are estimates.
"""
from architecture import *
from quarters_detail import pipe
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
ID=1226893268
SNOW='f2f0e9';PALE='d6d9d6';BAND='b6bbc0';SILL='cacece'
# The two short roof ends in photo 24 span about 270 / 930 and 255 / 930
# pixels along the same wall. Roof-line perspective and photo 31 constrain
# the *relative* recess. The base still follows the original mapped ring.
FRONT_SHARE=.298
REAR_SHARE=.264
BASE=6.514


def _arch_reveal(f,u,w,rise,spring,q):
    # Dark glazing lies behind both returns; fan bars terminate at the
    # inner ring. Narrow, overlapping stones around the larger entry.
    hw=w*.5
    def point(k,t,d):
        a=k*pi/24.
        return f.pt(u+(hw+t)*cos(a),spring+(rise+t)*sin(a),d)
    for k in range(24):
        a,b=point(k,.0,.129),point(k+1,.0,.129)
        tri(f.pt(u,spring-.041,.128),b,a,'2e485f',37)
        quad(a,b,point(k+1,0.,q),point(k,0.,q),'88898b',17)
        quad(point(k,0.,q),point(k+1,0.,q),point(k+1,.192,q),point(k,.192,q),'b5b3ad',17)
        quad(point(k,.192,q),point(k+1,.192,q),point(k+1,.197,.1),point(k,.197,.1),'93918f',12)
        if k in (4,8,12,16,20):
            beam(f.pt(u,spring,.197),point(k,0.,.223),.024,IRON,4)


def podium(o,f):
    # Stone panels step back only on the two arched sidelights. Individual
    # blocks between arches give the base a real depth from oblique views.
    L=f.length
    base=BASE
    low=min(-3.4,f.level-1.73)
    f.slab(f.c,(base+low)*.5,L+.026,base-low,.078,'808b9a',.035,17)
    f.slab(f.c,base-.046,L+.766,.467,1.013,'dddcd4',.309,17)
    f.slab(f.c,base-.359,L+.322,.17,.78,'aaa9a5',.24,12)
    n=7 if f.j in (0,2) else 11
    grid=L/n
    for j in range(n):
        c=grid*(j+.5)
        if f.j==0 and j==3:continue
        width=4.13
        half=width*.5
        X,_,Z=f.pt(c,0.,.592)
        foot=ground(o['pos'][0]+X,o['pos'][2]+Z)-o['pos'][1]
        sill=max(-1.54,foot+.326)
        spring=3.662
        # From photo 31 the lowest arches behind the planted strip are
        # continuous tall lights. Their use is not inferred.
        panes(f,c-half,c+half,sill,spring,4,2,.124)
        _arch_reveal(f,c,width,1.875,spring,.734)
        for side in (-1,1):
            k=c+side*(half+.102)
            f.slab(k,(spring+sill)/2,.206,spring-sill,.691,'b8b5af',.416,17)
            f.slab(c+side*(grid*.5-.163),2.169,.318,7.67,.582,'999c9e',.314,17)
        f.slab(c,sill-.127,width+.45,.284,.826,'b7b5af',.394,17)
        f.slab(c,spring-.082,width+.171,.125,.082,'495665',.214,12)
        for side in (-1.,1.):
            u=c+side*(half+grid*.5)*.5
            f.slab(u,2.371,grid*.5-half-.214,7.44,.288,'90949b',.21,17)
            for k in range(10):
                h=.162+k*.562
                f.panel(u,h,grid*.5-half-.217,.038,'afada6',.359,12)
    for j in range(1,n):
        u=grid*j
        f.slab(u,5.875,.718,.436,.77,'b3b3b2',.389,17)
        f.slab(u,.547,.826,1.21,.84,'9f9f9d',.349,17)


def doorway(o):
    f=sides(o)[0];c=f.c
    u,_,v=f.pt(c,0,4.464)
    x,z=u+o['pos'][0],v+o['pos'][2]
    base=ground(x,z)-o['pos'][1]+.018
    height=.576
    stair(o,x,z,9.997,1.941,height,5,f.angle,'b9afa2',1.713,base)
    spring=3.823
    # High opening cut into the warm stone surround; the central canopy
    # hangs from two rods between the flanking pilasters.
    for s in (-1,1):
        col=c+s*4.339
        jamb(o,f,col,3.211,1.454,7.217,1.426,.802,'c2bcae')
        f.slab(col,.416,1.593,1.166,1.843,'a79f93',.856,17)
        for j in range(10):f.slab(col,1.024+.485*j,1.453,.039,.058,'a2988b',1.521,12)
        f.slab(col,5.848,1.587,.372,1.752,STONE,.841,17)
        beam(f.pt(c+s*3.204,5.276,1.491),f.pt(c+s*3.204,3.646,3.741),.05,METAL,6)
    f.slab(c,6.671,11.13,1.106,1.568,'bcb4a5',.846,17)
    f.slab(c,7.231,11.559,.211,1.737,'dbd6cf',.834,17)
    _arch_reveal(f,c,6.909,1.862,spring,1.579)
    f.slab(c,3.791,7.021,.273,1.374,'bbb6aa',.865,17)
    f.slab(c,3.436,7.385,.151,3.061,'264352',2.218,37)
    f.slab(c,3.291,7.403,.19,.134,'21525b',3.647,12)
    for j in range(11):
        f.slab(c+(j-5)*.695,3.572,.068,.123,2.89,'57787b',2.258,12)
    doors(f,c,base+height,6.903,2.694,6,1.01)
    for s in (-1.,1.):
        f.slab(c+s*3.48,1.996,.214,2.863,1.47,'a8a899',.786,17)
    sign('创新创业园',*f.pt(c,6.675,1.677),.621,'7f593b',f.angle+pi)
    dx,_,dz=f.pt(c,0,0)
    o['entrances']=[dict(pos=[dx+o['pos'][0],dz+o['pos'][2]],normal=[f.dz,-f.dx],confirmed=False,family='arched')]


def build(o,p,x,z,H):
    from residential import envelope
    pts=np.asarray(p.exterior.coords)
    def along(a,b,v):return tuple((1-v)*a+v*b)
    def strip(a,b):return orient(Polygon([along(pts[0],pts[3],a),along(pts[1],pts[2],a),
                               along(pts[1],pts[2],b),along(pts[0],pts[3],b)]),1)
    lowest=min(ground(*q)-o['pos'][1]for q in pts)-4.13
    rec=envelope(o,p,x,z,lowest,BASE,layer=-1)
    o.update(roof_triangles=rec['roof_triangles'],shell_count=rec['count'],base_y=lowest,cap_y=BASE,roofline=H,
             fidelity='two upper wings on one mapped podium',evidence='aerial 31 and 24; depth and heights inferred',
             wing_depths=[FRONT_SHARE,REAR_SHARE],upper_lights=[12,5,12],north_arch_count=7)
    for side,(lo,hi)in enumerate([(0.,FRONT_SHARE),(1.-REAR_SHARE,1.)]):
        wing=strip(lo,hi)
        envelope(o,wing,x,z,BASE-.063,H,layer=1,levels=6)
        upper(o,wing,side)
        g=wing.centroid
        # Aerial 31 shows a setback roof plant on the far wing, with a
        # dark grille facing north. Its use is left unspecified.
        if side:
            for j,(u,v,w,d,h) in enumerate([(-12.148,.918,8.318,5.623,3.12),(4.61,-1.,14.82,5.176,1.82),
                                           (23.52,1.899,5.71,3.881,1.272)]):
                a,b=g.x-x+u,g.y-z+v
                box(a,H+h*.5,b,w,h,d,'ebeae4',17)
                box(a,H+h+.051,b,w+.195,.161,d+.193,'acafa9',12)
                solid(a,H+h*.51,b,w,h*1.02,d)
                if not j:
                    box(a,H+1.48,b-d*.5-.057,6.296,2.641,.128,IRON,12)
                    for k in range(18):box(a,H+.26+k*.14,b-d*.5-.147,6.307,.056,.114,METAL,12)
                for k in (-1,1):
                    box(a+k*(w*.5-.053),H+h+.297,b,.176,.381,d+.172,WHITE,17)
        else:
            box(g.x-x,H+1.127,g.y-z+4.72,9.957,2.281,5.865,WHITE,17)
            box(g.x-x,H+2.324,g.y-z+4.72,10.189,.158,6.031,STONE,12)
            for s in (-1.,1.):
                cyl(g.x-x+20.26*s,H+.471,g.y-z,.231,1.071,METAL,12)
    # Recessed walk along both sides of the podium between the high wings.
    for i in (1,3):
        f=sides(o)[i]
        a,b=(FRONT_SHARE,1.-REAR_SHARE)if i==1 else(REAR_SHARE,1.-FRONT_SHARE)
        c=f.length*(a+b)*.5
        L=f.length*(b-a)
        f.slab(c,BASE+.418,L+.376,.833,.479,PALE,.033,17)
        f.slab(c,BASE+.882,L+.428,.123,.679,TRIM,.076,12)
    # The upper mouldings stay outside the contact soup. The two
    # structural prisms and all ground-level returns remain collidable.
    o['decor_end']=len(o['verts'])
    for f in sides(o):podium(o,f)
    doorway(o)
    return o


def crown(f,H,high):
    # Recessed roof well with shallow arched centre and projecting head.
    w=f.length*.452
    y=H+1.19
    c=f.c
    q=.214
    f.slab(c,y,w,2.562,.582,SNOW,q,17)
    f.slab(c,y+1.33,w+.231,.197,.676,WHITE,q,17)
    def pt(a,d,z):return f.pt(c+(a-9)*.714,H+2.42+(1.771 if high else .51)*(.5+.5*cos((a-9)*pi/9))+d,z)
    for k in range(18):
        for depth in (.481,-.141):
            quad(f.pt(c+(k-9)*.714,H+2.374,depth),pt(k,0.,depth),
                  pt(k+1,.0,depth),f.pt(c+(k-8)*.714,H+2.374,depth),SNOW,17)
        quad(pt(k,0.,.488),pt(k,0.,-.14),pt(k+1,0.,-.14),pt(k+1,0.,.488),WHITE,17)
        beam(pt(k,.054,.584),pt(k+1,.054,.584),.111,TRIM,6)
        beam(pt(k,-.216,.513),pt(k+1,-.216,.513),.062,BAND,6)
    for s in (-1,1):
        f.slab(c+s*w*.5,y,.317,2.611,12.442,PALE,-5.818,17)
    f.slab(c,y,w+.396,2.617,.372,PALE,-11.949,17)
    f.slab(c,H+.233,w,.365,12.53,'707373',-5.896,12)
    f.slab(c,H+.46,w-.45,.167,12.14,'888985',-5.896,12)
    for j in range(25):f.slab(c+(j-12)*(w-.56)/25,H+.554,.054,.047,11.936,'666f70',-5.889,12)
def end(f,base,H,near,details):
    L=f.length;c=f.c
    sl=(H-base)/6.
    if not details:
        # The face into the dorm court is legible as a mostly bare wall
        # with three axes. Horizontal slit and white rim at the crown.
        for s in (-1,1):
            f.slab(c+s*L*.279,(H+base)*.5,.446,H-base,.728,SNOW,.376,17)
        parapet(f,H,WHITE,.097,.742)
        f.slab(c,H-sl-.113,L+.321,.465,.873,WHITE,.297,17)
        # Photo 24 shows a solid triangular head over four storeys,
        # with two short rows above. The fifth row is partly obscured.
        width=L*.531
        h0=H-2*sl-.027
        h1=h0+sl*.692
        for q in (.224,.877):
            tri(f.pt(c-width*.5,h0,q),f.pt(c,h1,q),f.pt(c+width*.5,h0,q),SNOW,17)
        for sign0 in (-1.,1.):
            p0=c+sign0*width*.5
            quad(f.pt(c,h1,.224),f.pt(p0,h0,.224),f.pt(p0,h0,.877),f.pt(c,h1,.877),WHITE,17)
            beam(f.pt(c,h1+.044,.921),f.pt(p0,h0+.044,.921),.119,TRIM,6)
            f.slab(p0,.5*(base+h0),.735,h0-base+.081,.912,TRIM,.396,17)
        f.slab(c,h0-.101,width+.631,.263,1.069,WHITE,.391,17)
        f.slab(c,base+.103,L+.134,.543,.827,'c6c5bf',.334,17)
        for i in (0,1):
            x=.613 if i else L-.629
            pipe(f,x,base,H,.493)
    for k in range(3):
        u=c+(k-1)*L*.132
        for r in range(6):
            y=base+(r+.511)*sl
            width=1.286 if r==5 else 1.653
            if details:
                f.window(u,y,width,2.446,.697,r,k,2,16,.251)
            else:
                f.pane(u,y,width,2.443,.365,GLASS[(k+r)%6],16)
                f.slab(u,y-1.327,width+.341,.19,.461,SILL,.348,12)
    return 3

def upper(o,wing,side,detail=None):
    pts=list(orient(wing,1).exterior.coords)
    H=o['roofline'];base=o['cap_y']
    for j in range(4):
        f=Skin(o,j,pts)
        length=f.length
        if length<39.:
            n=end(f,base,H,j==1,detail is not None)
            if detail is not None:
                detail['walls'].append(j+4*side);detail['bays'].append(n)
            continue
        front=j==0
        accent=front and side==0
        n=7 if side==0 else 9
        pitch=(length-1.087)/n; dy=(H-base)/6.
        if not detail:
            for y,w,d in [(H-.126,.64,.762),(H-dy,.432,.795),(base+.138,.481,.683)]:
                f.slab(f.c,y,length+.316,w,d,WHITE,.384,17)
            parapet(f,H,WHITE,.088,.641)
            if accent:crown(f,H,True)
            if front and side==1:
                c=f.c+pitch
                f.slab(c,H+.814,length*.411,1.751,.624,SNOW,.318,17)
                f.slab(c,H+1.736,length*.414,.113,.744,SILL,.306,12)
                for j in range(14):
                    x0=c+(j-7)*.729
                    x1=x0+.729
                    h0=H+1.702
                    def top(k):return h0+1.284*(.5+.5*cos((k-7)*pi/7))
                    for q in (-.041,.602):
                        quad(f.pt(x1,h0,q),f.pt(x0,h0,q),f.pt(x0,top(j),q),f.pt(x1,top(j+1),q),SNOW,17)
                    quad(f.pt(x0,top(j),-.041),f.pt(x1,top(j+1),-.041),f.pt(x1,top(j+1),.602),f.pt(x0,top(j),.602),WHITE,17)
            for t in (0.,1.):
                u=.33+(length-.66)*t
                f.slab(u,(H+base)/2,.768,H-base+.329,.477,TRIM,.318,17)
        for k in range(n):
            x=.543+pitch*(k+.5)
            inner=front and k==(n//2 if not side else n//2+1)
            ncol=5 if inner else 4
            # Wide spacing separates groups only in the top storey.
            # The five lower bands read as continuous rows of narrow bays.
            clear=pitch*(.848 if inner else .947)
            if not detail:
                for b in range(ncol+1):
                    u=x+clear*(b/ncol-.5)
                    width=.352 if b in (0,ncol) else .245
                    f.slab(u,(H-dy+base)*.5,width,H-dy-base,.553,'f2f1ea',.287,17)
                if inner:
                    for s in (-1,1):
                        u=x+s*(pitch*.5+.117)
                        f.slab(u,(H+base)/2,1.073,H-base+.42,1.161,SNOW,.542,17)
                        for y in (base+.427,H-.217):
                            f.slab(u,y,1.216,.763,1.363,WHITE,.639,12)
            for row in range(6):
                for col in range(ncol):
                    x0=x+clear*((col+.5)/ncol-.5)*(.853 if row==5 else 1.)
                    y=base+dy*(row+.491)
                    w=(clear/ncol)*(.606 if row==5 else .695)
                    h=2.147 if row==5 else 2.351
                    if detail:
                        # Individual reveals, one upper transom for each bay.
                        f.recess(x0,y,w,h,.181,.397,'a0a8aa')
                        f.panel(x0,y+.513,w,.067,'bbc4c2',.268,12)
                        for s in (-1,1):f.panel(x0+s*w/2,y,.049,h,'c5c7c7',.406,12)
                        f.panel(x0,y-h/2-.16,w+.063,.042,'a0a49f',.442,12)
                    else:
                        f.pane(x0,y,w,h,.216,GLASS[(row+col+k*3)%6],16)
                        f.slab(x0,y-.532*h,w+.113,.115,.378,'d8d8ce',.222,12)
        if detail:
            detail['walls'].append(j+4*side)
            detail['bays'].append(n)
def skin(o):
    rec=layer(o,'创新创业园 · 北面拱洞、中央五联窗、错层窗套')
    x,y,z=o['pos']
    for side,section in enumerate(o['upper_tiers']):
        wing=unary_union([Polygon([(u+x,v+z) for u,v in face])for face in section['roof_triangles']])
        # Restore the ring start used in the original long-wing construction.
        pts=np.asarray(wing.exterior.coords)[:-1]
        index=np.argmin(np.sum(pts,axis=1))
        p=Polygon(np.roll(pts,-index,axis=0))
        upper(o,p,side,rec)
    return rec

def court(place,paint,streets,protected):
    """Photo 31. Two rows, two planting islands and a continuous return
    lane. Retain existing public-road widths and a clear entry throat.
    """
    from north_sites import Site
    from entries import frame_at,Local
    from geo import boundary
    x,z,r=frame_at(ID,0,.5)
    f=Local(x,z,r,0.,0.,0.)
    site=Site('enterprise-court','创新创业园 · 前院停车区',x,z-12.,place,paint)
    def transform(points):return Polygon([f.plan(u,v)for u,v in points])
    def region(a,b,c,d):return transform([(a,b),(c,b),(c,d),(a,d)])
    area=boundary.buffer(-1.37).difference(protected).difference(streets)
    paint(region(-40.86,.0,39.92,25.59).intersection(area),14)
    paint(region(-5.678,.0,5.678,14.788).intersection(area),15)
    paint(region(-8.97,10.54,8.97,13.33).intersection(area),14)
    # The verge and side lane are visible in 31, the far end under
    # canopy is fitted back to the existing building perimeter.
    drive=LineString([f.plan(u,v)for u,v in [(-27.24,31.8),(-23.54,30.72),(32.71,30.41),
              (39.33,28.02),(43.344,23.106),(45.56,14.464),(45.517,-8.72),
              (44.446,-26.76),(41.182,-53.771),(40.302,-74.18)]])
    walk=LineString([f.plan(u,v) for u,v in [(-40.117,29.293),(-39.67,2.046),(-39.147,-42.81),(-39.894,-82.34)]])
    paint(drive.buffer(5.399).intersection(area),17)
    paint(drive.buffer(3.472).intersection(area),2)
    paint(walk.buffer(4.318).intersection(area),17)
    paint(walk.buffer(2.983).intersection(area),2)
    paint(region(32.141,-74.72,34.144,2.683).intersection(area),17)
    paint(region(34.539,-11.553,42.311,3.744).intersection(area),14)
    # A very shallow yellow crosshatched box is visible at the steps.
    # The two central routes stay accessible regardless of occupancy.
    for k in range(8):
        site.outline(LineString([f.plan(-4.57+k*1.24,5.013),f.plan(-3.718+k*1.24,6.12)]),.089,'daba64')
    site.outline(region(-5.316,4.841,5.311,6.226),.095,'daba64')
    taken=[]
    counts=[0,0,0]
    def parking(u,v,occupied,row,turn=False):
        width,depth=(2.587,5.158) if not turn else (5.158,2.587)
        shape=region(u-width*.5,v-depth*.5,u+width*.5,v+depth*.5)
        pos=f.plan(u,v)
        if not area.contains(shape):return
        if drive.distance(Point(pos))<(3.414+max(width,depth)*.5):return
        if any(shape.intersects(q) for q in taken):return
        angle=r+(0. if turn else pi*.5)
        site.bays(*pos,1,angle,{0} if occupied else set(),2.58)
        taken.append(shape)
        counts[row]+=1
    for side in (-1,1):
        low,high=5.71,31.817 if side>0 else 21.918
        bed=region(side*low,24.36,side*high,26.289).buffer(.229)
        paint(bed.buffer(.232).intersection(area),9)
        paint(bed.intersection(area),0)
        for u in np.arange(low+.057,high,.977):
            a,b=f.plan(side*u,25.491)
            if area.contains(Point(a,b).buffer(.641)):place('bush',a,b,.85,u*1.018)
        for k in range(6):
            v=18.73+k*1.204
            place('bush',*f.plan(5.931*side,v),.908,k*.871)
        for j in range(9):
            parking(side*(6.789+j*2.772),7.976,j%5!=1,0)
            parking(side*(8.966+j*2.762),21.345,j%4!=0,1)
        for j in range(22):
            u=side*(7.035+j*1.088)
            a,b=f.plan(u,3.373)
            if area.contains(Point(a,b).buffer(.581)):place('bush',a,b,.733+.124*cos(j),j*.468)
    for j in range(5):parking(38.387,2.41-j*2.865,j!=2,2,True)
    for j in range(7):
        place('tree',*f.plan(36.09,-16.824-j*7.33),.723,j*.772)
    site.rec['rows']=counts
    site.rec['entry_lane']=dict(center=[x,z],width=10.622)
    site.report()

