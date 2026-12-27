"""Small yards between A and the east limit.

Individual roof fields are small and a few may be temporary. The 1s shot,
snow at 142.86s and aerial 03 constrain alignments, not tenure or business
names. Keep their stable IDs, no assigned purpose, replaceable bay details.
"""
from architecture import *
from east_wings import datum,opening,EDGE,BAND,SEP,IVORY
from east_labs import span,rolling
from quarters_detail import pipe,register
from open_stairs import Landing
BACK,SIDE,ROW,WING,NARROW,TURN=423328153,423328374,423328890,423329365,423329816,423329876
# Eave, crown, number of visible courses used, wall, coping, sheet or deck.
SPEC={
 BACK:(3.718,4.398,1,'d5d7d2','b5c2c7','a4b2bd'),
 SIDE:(3.972,4.827,1,'dbdad1','9eabb3','c8c8c1'),
 ROW:(3.881,4.768,1,'dcd9c9','9b907e','b3ad9c'),
 WING:(3.913,4.426,1,'d4d7d2','618494','5a9dbe'),
 NARROW:(3.397,4.31,1,'ccbea4','956557','a66958'),
 TURN:(5.826,6.168,1,'d8d6cb','969590','9e9d96')}
IDS=set(SPEC)
LABEL={BACK:'东院 · 北侧长棚',SIDE:'东院 · 临路小屋',ROW:'东院 · 条形附房',
       WING:'东院 · 东侧蓝顶',NARROW:'东院 · 小棚',TURN:'远遥路 · 折角附房'}
def build(i):
    h,H,n,wall,edge,skin=SPEC[i]
    o=body(i,h,n,'east boundary, 1s flight and aerial 03, obscured by canopy',wall,skin)
    o['name']=LABEL[i]
    o.update(roofline=H,fidelity='roof segments partly visible, wall and height provisional')
    return finish(o,i,False)
def detail(o):return finish(o,int(o['id']),True)

def infill(o,f,a,detail,height):
    # Small two-light service door without any sign. Let the jamb follow
    # the height at the entrance rather than using the terrain at the centre.
    u,at=a
    y=Landing(o,f).grade(u,.315)
    h=min(height-.477-y,2.616)
    if detail:
        for s in (-1.,1.):
            f.slab(u+s*at*.446,y+h*.5,.052,h+.115,.23,WHITE,.331,12)
        f.slab(u,y+2.219,at,.066,.112,'7b8588',.403,12)
        return
    f.slab(u,y+h*.5,at+.33,h+.31,.192,'b0b1a5',.136,17)
    doors(f,u,y+.066,at,h-.052,2,.301)
    f.slab(u,y+h+.211,at+.687,.118,1.241,'7a8890',.537,12)
    f.slab(u,y+.027,at+.354,.127,.551,STONE,.37,12)
    if 'entrances' not in o:o['entrances']=[dict(pos=Landing(o,f).world(u,0),normal=[f.dz,-f.dx],
                        wall=f.j,family='service',confirmed=False,source='estimated from unobstructed side of yard')]
    solid(*f.pt(u,y+h*.5,.164),at+.318,h+.177,.415,f.angle)

def facade(o,f,i,detail):
    h,H,n,base,trim,roof=SPEC[i]
    w=f.length;j=f.j
    # Sloping foundation and flashed eave. Row roofs have no tall parapet.
    if not detail:
        for k in range(ceil(w/1.582)):
            d=w/ceil(w/1.582)
            u=d*(k+.5)
            y=Landing(o,f).grade(u,.246)
            f.slab(u,y-.354,d+.009,1.376,.171,'969897',.053,12)
            f.slab(u,y+.316,d+.011,.113,.213,'b1b0a4',.089,12)
        f.slab(f.c,h-.078,w+.196,.237,.386,trim,.176,12)
        f.slab(f.c,h+.069,w+.262,.113,.459,'b8bec0',.211,12)
    if w<2.84:return 0
    if i==BACK:
        # The high shot resolves a row of openings at this end of the yard.
        count=7 if w>12 else 1
        if j==2 and not detail:
            f.slab(f.c,3.037,w+.13,.187,.977,'8e9da2',.471,12)
    elif i==ROW:
        count=10 if w>12. else 2
    elif i==WING:count=4 if w>12. else 1
    elif i==SIDE:count=3 if w>10 else 1
    elif i==NARROW:count=3 if w>10 else 1
    else:count=max(1,round(w/4.691))
    span=(w-.769)/count
    if detail and w>10.:
        for x in (.298,w-.33):pipe(f,x,Landing(o,f).grade(x,.282),h,.326)
    if not detail and i in (ROW,WING,SIDE):
        for k in range(count+1):
            u=.384+k*span
            y=Landing(o,f).grade(u,.234)
            f.slab(u,(h+y)*.5,.213,h-y+.071,.261,IVORY,.116,17)
    for k in range(count):
        u=.3845+(k+.5)*span
        y=Landing(o,f).grade(u,.29)
        if (i,j,k) in [(ROW,2,0),(ROW,2,6),(TURN,2,2),(SIDE,3,1),(NARROW,2,1)]:
            rolling(f,u,min(span*.783,3.418),h-.673,detail,y-.013)
            continue
        if (i,j,k) in [(BACK,2,4),(BACK,2,1),(WING,3,1),(ROW,2,4),
                        (ROW,2,8),(SIDE,2,0),(NARROW,3,0),(TURN,4,1)]:
            infill(o,f,(u,min(1.686,span*.677)),detail,h)
            continue
        if (i in (ROW,BACK) and j==0) or (i in (WING,SIDE) and j==1):
            if not detail and k%2==0:register(f,u,h-.952,min(span*.514,1.683),.483,.235)
            continue
        if i==TURN and j==2:
            hi=h-.63;lo=h-1.843
        else:
            hi=h-(.981 if i==TURN else .857)
            lo=max(y+.923,hi-(1.66 if i in(ROW,BACK)else 1.899))
        if hi-lo>.475:
            opening(f,u,(hi+lo)/2,min(span*.591,2.537),hi-lo,detail,.306,
                  3 if i in (ROW,SIDE,TURN)else 2,37 if i==TURN else 16)
        if not detail and i in (ROW,SIDE):
            for v in (.661,.842,1.032):
                f.panel(u,y+v,span-.17,.017,'a9aaa1',.074,12)
    return count

def finish(o,i,detail):
    h,H,n,col,trim,surface=SPEC[i]
    if detail:rec=layer(o,'东侧附房 · 分段短窗、檐沟及百叶')
    fs=sides(o)
    for f in fs:
        v=facade(o,f,i,detail)
        if detail and v:
            rec['walls'].append(f.j);rec['bays'].append(v)
    if detail:return rec
    # Roof directions match the long axis. The stepped block on the west
    # has a flat deck with a secondary raised strip.
    if i==TURN:
        for f in fs:parapet(f,h,IVORY,.027,.297)
        f=fs[0]
        f.slab(14.32,h+.252,13.471,.551,3.291,'b8b5aa',-5.117,12)
        f.slab(14.32,h+.552,13.636,.087,3.534,'9f9382',-5.115,12)
        for x in (4.22,7.962,21.886):
            register(f,x,h-.897,1.861,.542,.217)
        return o
    a,b,c,d=list(orient(B[i],1).exterior.coords)[:4]
    if i in (BACK,ROW,NARROW):a,b,c,d=b,c,d,a
    span(o,[a,b,c,d],h,H,surface,10,False,i==BACK)
    if i in (ROW,BACK,WING):
        # Repeated thin ribs are visible across, rather than alongside,
        # the long strip of roof.
        count={ROW:36,BACK:20,WING:18}[i]
        for j in range(count):
            u=(j+.5)/count
            p=np.array(a)*(1.-u)+np.array(d)*u
            q=np.array(b)*(1.-u)+np.array(c)*u
            def link(t):
                x,z=p*(1.-t)+q*t
                y=h+.137+(H-h)*(4*t*(1.-t)if i==BACK else 1.-abs(2*t-1.))
                return local(o,x,y,z)
            for k in range(6):beam(link(k/6),link((k+1)/6),.031,trim,4)
    return o

def open_shed(site,label,x,z,w,d,height,tone,rise,yaw=.0):
    # Low bays visible in the later frame. Independent props survive
    # omission of the host shed. No imaginary sealed interior or shop front.
    cx,cy,cz=site.rec['pos']
    def point(u,v,h):
        return x+cos(yaw)*u-sin(yaw)*v-cx,h-cy,z+sin(yaw)*u+cos(yaw)*v-cz
    y=ground(x,z)+height
    e=w/2
    b=d/2
    for u,v in [(-e,0.),(.0,e)]:
        a2=y+rise if u==0 else y;c2=y+rise if v==0 else y
        quad(point(u,-b,a2),point(u,b,a2),point(v,b,c2),point(v,-b,c2),tone,12)
        quad(point(v,-b,c2-.083),point(v,b,c2-.083),point(u,b,a2-.083),point(u,-b,a2-.083),'b6bdbe',12)
        for k in range(13):
            t=k/12.;x1=(1.-t)*u+t*v;level=(1.-t)*a2+t*c2+.012
            beam(point(x1,-b,level),point(x1,b,level),.027,'9ea8ad',4)
        for end in (-b,b):
            beam(point(u,end,a2),point(v,end,c2),.094,'707d83',5)
    for s in (-1.,1.):
        beam(point(s*e,-b,y-.093),point(s*e,b,y-.093),.107,'7a858a',5)
        for v in np.linspace(-b+.278,b-.278,max(2,round(d/5.7)+1)):
            u=s*(e-.25)
            px,_,pz=point(u,v,0.)
            low=ground(cx+px,cz+pz)-.144
            box(*point(u,v,(low+y)*.5),.208,y-low,.188,'b9b8b3',12,yaw)
            solid(*point(u,v,(low+y)*.5),.24,y-low,.211,yaw)
            beam(point(u,v,y-.627),point(u*.781,v,y-.051),.042,'73808b',5)
    solid(*point(.0,.0,y-.134),w,.145,d,yaw)
    site.rec.setdefault('shelters',[]).append(dict(name=label,center=[x,z],span=[w,d],opening=height))

def grounds(ways,paint,place):
    from north_sites import Site
    stop=unary_union([p.buffer(.5*w+.13)for w,p in ways if w>=6])
    # Pale canopy between the white two-storey return and the thin blue
    # side strip. Open below in the 2021 and winter shots. Keep daylight.
    site=Site('east_yard_shelters','东院 · 独立轻棚和装卸通路',207.,-27.,place,paint)
    site.rec['category']='service_yard'
    paint(Polygon([(188.57,-67.87),(226.422,-61.46),(237.72,-23.48),
                   (246.81,-6.661),(246.884,5.824),(169.034,12.756),
                   (165.67,-9.821),(182.231,-16.743),(196.945,-19.541),
                   (197.732,-33.493),(191.104,-34.556)]).difference(stop),14)
    paint(LineString([(131.722,14.458),(144.606,14.266),(147.09,26.393),(171.942,28.63)]).buffer(2.431).difference(stop),17)
    open_shed(site,'内院浅色双顶',209.659,-36.084,21.781,17.879,4.352,'d3d5ce',.482,.02)
    open_shed(site,'西角蓝顶',182.451,-6.362,8.932,10.76,3.571,'3d8fbc',.721,.013)
    open_shed(site,'南侧蓝顶',222.443,-.134,12.865,10.296,3.735,'5d9ebb',1.266,.112)
    open_shed(site,'东端窄棚',237.667,.754,5.691,15.6,3.819,'64a5bd',.503,-.178)
    # Retain the tree strip between the access lane and the low roofs.
    for k in range(5):
        x=164.185+6.413*k
        z=-18.344+.508*cos(k*1.7)
        if min(p.distance(Point(x,z)) for p in B.values())>1.41:
            paint(Point(x,z).buffer(1.126),0)
            place('bush',x,z,1.227,3.128*k)
    site.rec['shelter_axis']=[[209.387,-46.25],[209.824,-25.04]]
    site.report()
