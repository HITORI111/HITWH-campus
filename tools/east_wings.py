"""East of the main hall. Facade relief uses the existing campus materials.

The paired stair shafts, four rows of paired openings above the deeper
ground floor and the canopied central entrance are visible at 1 and 2 s.
Infer covered access and parking *positions* from the model, not its
colours or foliage. Geometry that cannot be checked is isolated here.
"""
from architecture import *
from east_plan import HIGH,LOW,TOP,SOUTH,LIP
from open_stairs import Landing
from quarters_detail import register,pipe,condenser
from shapely.affinity import rotate
SITES={HIGH,LOW}
TALL=20.27
SHORT=8.17
IVORY='eae8e0'
BAND='d8d6cf'
PLINTH='989d9d'
SEP='c1c2bb'
EDGE='80888c'
SLATE='777d81'
STEEL='62717a'
SHADOW='465763'
WARM='e8e2d7'

def ring(o,p):
    cs=list(orient(p,1).exterior.coords)
    return [Skin(o,k,cs)for k in range(len(cs)-1)]

def opening(f,x,y,w,h,detail,front=.34,n=2,kind=16,trim=WHITE,head=False):
    """Sills and shadow returns survive both levels of detail.
    Closer views add the high light, split glazed leaves and drain rebate.
    """
    reveal=front-.173
    if not detail:
        f.panel(x,y,w+.043,h+.037,SHADOW,reveal-.014,12)
        f.pane(x,y,w-.114,h-.12,reveal,GLASS[(round(x*31)+round(y*4)+f.j)%len(GLASS)],kind)
        f.recess(x,y,w,h,reveal-.023,front,'a9aaa7')
        f.slab(x,y-h*.5-.052,w+.156,.117,.346,trim,front-.065,12)
        if head:f.slab(x,y+h*.5+.049,w+.128,.095,.274,trim,front-.099,17)
        return
    f.panel(x,y+h*.22,w,.069,STEEL,reveal+.072,12)
    for side in (-1.,1.):
        f.slab(x+side*(w*.5+.026),y,.059,h+.058,.232,trim,front-.104,17)
    for j in range(1,n):
        f.slab(x+(j/n-.5)*w,y,.052,h,.090,STEEL,reveal+.037,12)
    f.panel(x,y-h*.5-.071,w+.042,.023,'989991',front+.12,12)

def datum(f,h,detail,head=.542,base=.25,upper=True,c=IVORY):
    w=f.length
    if not detail:
        f.slab(f.c,base-1.32,w+.036,2.722,.162,PLINTH,.053,12)
        f.slab(f.c,base+.064,w+.103,.147,.286,STONE,.107,12)
        f.slab(f.c,h-.186,w+.162,.327,.423,c,.133,17)
        if upper:parapet(f,h,c,.021,head)
        else:f.slab(f.c,h+.044,w+.311,.119,.501,EDGE,.29,12)
    elif w>5.:
        for j in range(1,6):f.panel(f.c,base-.258*j,w,.013,'828582',.156,12)
        for y in (h-.433,h-.543):
            f.slab(f.c,y,w+.218,.057,.266,SEP,.139,12)

def bands(f,h,detail,n,span=None,vary=0):
    a,b=span if span else (.0,f.length)
    w=b-a
    for k in range(n+1):
        u=a+w*k/n
        if not detail:
            f.slab(u,.5*(LIP+h),.218 if k not in (0,n) else .563,h-LIP,.222,WHITE,.158,17)
        elif k and k!=n:
            f.panel(u,.5*(LIP+h),.038,h-LIP,'cbcdc3',.272,12)
    for k in range(n):
        x=a+(k+.5)*w/n
        for r in range(4):
            y=LIP+(TALL-LIP-.057)/4*(r+.48)
            for off in (-1,1):
                opening(f,x+off*w/n*.215,y,w/n*.315,1.955,detail,.296,n=2)
            if detail and k%3==vary and r in (1,3):
                condenser(f,x+w/n*.217,y-1.504,.137)

def upper_column(f,u,detail):
    # Inset side reveal, two slim lights and an independently capped
    # upward continuation on the roof, seen from the southern approach.
    if not detail:
        f.slab(u,TALL*.5,3.31,TALL+.14,1.32,BAND,.636,17)
        for v in (-1.,1.):
            f.slab(u+v*1.532,(TALL+.135)*.5,.276,TALL+.283,1.601,WHITE,.713,17)
            f.slab(u+v*1.626,.511,.379,1.12,1.948,STONE,.913,12)
        for y,q,r in [(LIP,.183,1.81),(TALL-.092,.361,1.826),(TALL+.219,.129,1.97)]:
            f.slab(u,y,3.655,q,r,TRIM,r*.489,17)
        f.slab(u,TALL-.927,2.498,1.129,.161,'c1c0b6',1.395,17)
    else:
        register(f,u,TALL-1.011,2.037,.634,1.528)
        for y in np.arange(1.291,TALL-1.292,.871):
            f.panel(u,y,2.943,.012,'bebfb9',1.309,12)
    for row in range(5):
        y=2.48 if row==0 else LIP+(row-.51)*(TALL-LIP)/4
        for s in (-1.,1.):
            opening(f,u+s*.553,y,.616,2.084 if row else 2.51,detail,1.554,1)

def high_side(o,f,detail):
    j=f.j;w=f.length
    if j==2:
        visible=(4.39,w)
    else:visible=(0.,w)
    datum(f,TALL,detail,.524)
    if not detail:
        for y,h,q,t in [(LIP-.421,.163,.263,SEP),(LIP-.241,.183,.403,TRIM),
                        (LIP+.017,.332,.453,IVORY),(LIP+.207,.097,.523,EDGE)]:
            f.slab(f.c,y,w+.274,h,q,t,q*.484,12)
    if j in (0,2):
        for s in (-1.,1.):
            core=f.c+s*5.826
            upper_column(f,core,detail)
            if not detail and j==0:solid(*f.pt(core,9.321,.731),3.465,19.908,1.48,f.angle)
            a,b=sorted([f.c+s*7.62,f.c+s*(f.c-.393)])
            bands(f,TALL,detail,4,(a,b),1 if s<0 else 0)
            for k in range(4):
                u=a+(b-a)*(k+.5)/4.
                if not visible[0]+1.62<u<visible[1]-1.62:continue
                opening(f,u,2.325,(b-a)/4-.627,2.608,detail,.328,3,37)
                if not detail:
                    f.slab(u+(b-a)/8,2.47,.263,4.178,.272,BAND,.182,17)
        bands(f,TALL,detail,2,(f.c-3.981,f.c+3.981),5)
        if j==0:
            for s in (-1.,1.):
                opening(f,f.c+s*1.906,2.39,3.073,2.654,detail,.319,3,37)
        if detail:
            for u in (.494,w-.466):pipe(f,u,.23,TALL,.343)
        return 10
    # Side walls are partly hidden by foliage. Keep only a few pilastered
    # groups and a broad return at the back. No unsupported side entrance.
    if j==3:
        bands(f,TALL,detail,4,(.628,w-.628),2)
        for k in range(4):opening(f,(k+.5)*w/4,2.39,3.079,2.549,detail,.35,3,37)
    elif j==1:
        for u in (.255*w,.753*w):
            for r in range(4):
                opening(f,u,LIP+1.773+r*3.842,1.58,1.925,detail,.351)
            opening(f,u,2.39,2.881,2.429,detail,.373,3,37)
        if not detail:
            for u in (.311,w-.301):f.slab(u,TALL*.5,.497,TALL,.326,WHITE,.153,17)
    return 4 if j==3 else 2

def headhouse(f,h):
    for s in (-1.,1.):
        u=f.c+s*5.826
        # The elevations line up at both ends of the roof.
        f.slab(u,h+.384,3.39,1.209,17.78,BAND,-7.474,17)
        for off in (-1,1):
            f.slab(u+off*1.576,h+1.079,.233,.303,17.833,WHITE,-7.47,17)
        f.slab(u,h+1.026,3.096,.085,17.603,SLATE,-7.436,12)
        f.slab(u,h+1.125,3.487,.243,.272,TRIM,1.332,12)
        for v in (-6.87,-12.64):
            f.slab(u,h+1.207,2.425,.278,2.111,SEP,v,12)
            f.slab(u,h+1.365,2.571,.113,2.224,EDGE,v,12)
        for v in (-3.16,-10.16):
            cyl(*f.pt(u+s*2.631,h+.407,v),.149,.814,STONE,8,kind=12)
            cyl(*f.pt(u+s*2.631,h+.824,v),.222,.127,EDGE,8,kind=12)
    f.slab(f.c+15.55,h+.535,4.247,1.088,3.77,STONE,-10.784,17)
    f.slab(f.c+15.55,h+1.083,4.423,.139,3.99,EDGE,-10.784,12)

def low_side(o,f,detail):
    w=f.length;j=f.j
    datum(f,SHORT,detail,.292)
    # The western wall facing the street is mostly solid, not a cropped
    # version of the entire long facade.
    if j in (1,3):
        for r in range(2):
            opening(f,.579*w,r*4.01+2.214,2.121,2.354,detail,.329,2,16)
        if detail:pipe(f,.502,.166,SHORT,.373)
        return 1
    main=j==0
    # Exclude the short wall occupied by the end link from the ground bays.
    n=16
    step=(w-1.034)/n
    for k in range(n):
        u=.517+(k+.5)*step
        if not detail:
            f.slab(u-step*.5,4.033,.137,8.154,.199,BAND,.147,17)
        if detail and k%4==1:pipe(f,u+step*.5-.153,.137,SHORT,.327)
        for r in (0,1):
            if not r and main and 41.13<u<47.39:continue
            opening(f,u,2.297+r*3.844,step-.614,2.631 if main else 2.345,detail,.299,3,37)
    if not detail:
        for y,q in [(4.05,.14),(4.357,.115),(.489,.105),(7.61,.146)]:
            f.slab(f.c,y,w+.21,.094,q+.144,SEP,.116,12)
        # Distinct shorter pale cap at the east end, visible in the real film.
        if main:
            f.slab(w-10.16,SHORT+.14,20.2,.266,11.917,'bcb8ac',-6.09,12)
            f.slab(w-20.23,SHORT+.364,.149,.293,12.103,TRIM,-6.111,12)
            for k in range(8):
                f.slab(w-1.32-2.478*k,SHORT+.287,.03,.034,11.885,BAND,-6.089,12)
    return n

def crosswall(o,f,detail):
    # The enclosing return is a real extension of the lower collision ring,
    # independent of the roof above the north wing.
    w=f.length
    if not detail:
        for y,h,p,t in [(.357,.154,.195,SEP),(4.096,.116,.304,TRIM),
                        (4.434,.337,.358,BAND),(LIP-.062,.121,.466,TRIM)]:
            f.slab(f.c,y,w,h,p,t,p*.497,12)
        parapet(f,LIP,BAND,.016,.185)
        for y in [1.261,1.886,2.511,3.136,3.761]:
            f.panel(f.c,y,w,.025,SEP,.03,12)
        doors(f,f.c,.144,2.365,2.892,2,.29)
        solid(*f.pt(f.c,1.566,.191),2.37,3.24,.444,f.angle)
    for s in (-1.,1.):
        for k in [1,2]:
            opening(f,f.c+s*k*w/5.416,2.262,2.17,2.26,detail,.333,2,37,head=True)
    return 5

def access(o,f):
    a=Landing(o,f);u=f.c
    # A single pair of double doors behind the lintel and a glazed transom.
    # Glass return and frame connect the threshold to both sides of the plinth.
    d=4.783
    x,z=a.world(u,d)
    begin=a.grade(u,d)+.002
    level=a.grade(u,0.)+.571
    stair(o,x,z,6.403,1.676,level-begin,4,f.angle,'c9c4b6',d-1.676,begin)
    f.slab(u,2.344,7.148,4.534,.621,SHADOW,.326,17)
    doors(f,u,level+.017,4.124,2.971,4,.924)
    solid(*f.pt(u,2.121,.71),6.573,4.222,.582,f.angle)
    for s in (-1.,1.):
        v=u+s*2.789
        panes(f,v-.622,v+.622,level+.157,level+2.919,1,2,.876)
        f.slab(u+s*3.424,2.261,.439,4.534,1.369,WHITE,.629,17)
        solid(*f.pt(u+s*3.424,2.18,.627),.464,4.564,1.353,f.angle)
        for n in range(6):
            f.panel(u+s*3.412,.601+n*.702,.416,.021,SEP,1.329,12)
    for x in [u-5.826,u+5.826]:
        solid(*f.pt(x,9.321,.731),3.465,19.908,1.48,f.angle)
    f.slab(u,3.892,7.03,.766,1.229,'bbb8ad',.681,17)
    # Layered roof projection and a slender rain edge.
    for h,width,b,dpth,q,t,k in [(4.627,8.174,.336,3.215,1.617,BAND,17),
                                   (4.837,8.382,.105,3.373,1.728,EDGE,12),
                                   (4.447,8.031,.053,3.18,1.629,WHITE,17),
                                   (4.134,7.472,.646,1.856,.979,WHITE,17)]:
        f.slab(u,h,width,b,dpth,t,q,k)
    for j in range(4):
        f.slab(u+(j-1.5)*1.49,4.386,.237,.071,.236,'ffedc8',2.44,22)
    # Lateral ramp, from the western end of a hedge to the same landing.
    # Its width and length are approximate. Preserve one continuous handrail.
    top=u+3.2;run=8.282;d0=2.369;wd=1.427
    first=top+run
    bottom=a.grade(first,d0)+.009
    rise=level-bottom
    theta=f.angle+pi/2
    center=a.world(top+run*.5,d0)
    o.setdefault('walk_surfaces',[]).append(dict(center=center,span=[wd+.024,run+.054],
              y=o['pos'][1]+(bottom+level)*.5,slope=rise/run,yaw=theta))
    start=len(o['verts'])
    def corner(u,v,y):return f.pt(u,y,d0+v*wd*.5)
    ab=[corner(first,-1,bottom),corner(top,-1,level),corner(top,1,level),corner(first,1,bottom)]
    cd=[(a,-.536,c) for a,b,c in ab]
    quad(*ab[::-1],'c4bdaf',36)
    for j in range(4):quad(ab[j-1],ab[j],cd[j],cd[j-1],STONE,12)
    for j in range(18):
        v=(j+.5)/18
        f.slab(first-v*run,bottom+v*rise+.002,.014,.011,wd-.097,'9e9b94',d0,12)
    o['tread_faces'].append([start,len(o['verts'])])
    for s in (-1.,1.):
        at=d0+s*(wd*.5-.023)
        a.rail((first,at,bottom),(top,at,level),supports=7)
        for k in range(4):
            frac=(k+.5)/4
            solid(*f.pt(first-run*frac,bottom+rise*frac+.411,at),run*.251,.979,.062,f.angle)
    # The eastern flight curb is a separate railing.
    a.rail((u-3.161,4.78,begin),(u-3.161,3.101,level),supports=2)
    a.rail((u-3.161,3.101,level),(u-3.161,1.387,level),supports=1)
    o['entrances']=[dict(pos=a.world(u,0.),normal=[f.dz,-f.dx],wall=2,
        family='east court',confirmed=False,source='campus film 001,002 / model plate 17 for lateral stair')]
    o['east_access']={'main':a.world(u,7.2),'ramp':[a.world(first+.41,d0),a.world(top-.417,d0)],
                      'top':level+o['pos'][1]}

def make(o,high,detail):
    if detail:rec=layer(o,'东院北楼 · 两条楼梯间和窄窗' if high else '东院南楼 · 两层长墙与端部转角')
    fs=ring(o,TOP if high else SOUTH)
    for f in fs:
        n=high_side(o,f,detail) if high else low_side(o,f,detail)
        if detail and n:
            rec['walls'].append(f.j);rec['bays'].append(n)
    if high:
        narrow=sides(o)
        end=next(c for c in narrow if c.dx<.1 and c.dz<-.92 and c.x>1.)
        n=crosswall(o,end,detail)
        if detail:
            rec['walls'].append(5);rec['bays'].append(n)
        else:
            headhouse(fs[2],TALL)
            access(o,fs[2])
            # Exterior of the return, close the coping around the end wall.
            for seg in narrow:
                if seg.x>1 and seg.dz>.82:
                    for y,t,c in [(LIP+.123,.255,WHITE),(LIP+.277,.079,EDGE)]:
                        seg.slab(seg.length-8.053,y,16.107,t,.267,c,.136,12)
                    for j in range(3):
                        register(seg,seg.length-2.992-j*5.075,3.157,1.788,.667,.206)
    return rec if detail else o

def build(i):
    h=i==HIGH
    o=body(i,TALL if h else SHORT,5 if h else 2,
           '39456868193 1s and 2s / supplemental model 17,18',IVORY if h else WARM,
           '858889' if h else '7e8083',(LIP,TOP) if h else None)
    o.update(fidelity='visible facade on aerial, campus address and rear unconfirmed',east_court='north' if h else 'south')
    return make(o,h,False)

def detail(o):return make(o,o['id']==str(HIGH),True)

def stone(site,x,z):
    # Separate from the school motto at the south gate. The line of text
    # can only be read on layout 17. Flag it for verification in the ledger.
    t=1.19
    def at(u,y,d):return (x-site.x+cos(t)*u-sin(t)*d,ground(x,z)-site.y+y,z-site.z+sin(t)*u+cos(t)*d)
    face=[(-1.42,-.16),(-1.43,.457),(-1.34,.914),(-1.247,1.153),(-.522,1.327),
        (-.357,1.371),(.427,1.39),(1.026,1.477),(1.218,1.356),(1.38,.941),(1.464,.054),(1.421,-.166)]
    rings=[]
    for r,q,col in [(1,.0,'9e9380'),(1.016,.261,'b7ab94'),(.974,.376,'c9bda7'),(.916,.411,'d6cbba')]:
        p=[at(a*r,.63+(b-.63)*r,q)for a,b in face]
        if rings:
            for k in range(len(p)):quad(rings[-1][k-1],p[k-1],p[k],rings[-1][k],col,12)
        rings.append(p)
    for k in range(len(face)):
        tri(at(0,.64,.411),rings[-1][k],rings[-1][k-1],'dbcebd',12)
        tri(at(0,.58,-.521),rings[0][k-1],rings[0][k],'b8ad9b',12)
    solid(*at(0,.57,.02),2.84,1.643,.811,t)
    sign('精 研 覃 思',*at(-.021,.746,.439),.327,'983a34',t)
    site.rec['inscription_evidence']='model plate 17 only, real text and scale pending'

def corners(site,x,z,width,depth,space=.866):
    # Grade-following corners. Keep one continuous outline and break long
    # curbs into small courses to avoid floating on the old DEM slope.
    area=rect(x-width/2,z-depth/2,x+width/2,z+depth/2)
    site.paint(area.buffer(.19,join_style=2),9)
    site.paint(area,0)
    for s in (-1.,1.):
        for n in range(2):
            span=width if not n else depth
            c=max(1,round(span/space))
            for k in range(c):
                sub=(k+.5)*span/c-span*.5
                tx=x+(s*width*.5 if n else sub)
                tz=z+(sub if n else s*depth*.5)
                site.part(tx,tz,.049,.124 if n else span/c+.013,.238,span/c+.013 if n else .124,'b9b8ae')
                xx=tx-(s*.491 if n else 0.)
                zz=tz-(0. if n else s*.458)
                site.place('bush',xx,zz,.85+.041*sin(k*3.1+n),k*2.107)
    solid(*site.q(x,z,.277),width-.127,.747,depth-.113)

def court(ways,paint,place):
    from north_sites import Site
    avoid=unary_union([g.buffer(w*.5+.079)for w,g in ways if w>=6.])
    def slab(p,k):paint(p.difference(avoid),k)
    site=Site('eastern_apron','主楼东院 · 高低翼楼前场',163.,-42.,place,paint)
    site.rec['category']='east_court'
    apron=Polygon([(136.84,-51.201),(185.285,-50.046),(185.026,-32.91),(143.,-33.965),
                   (143.24,-31.444),(136.29,-31.377)])
    slab(apron,15)
    slab(Polygon([(136.783,-50.805),(184.764,-49.422),(184.807,-46.341),
                 (177.,-46.585),(174.376,-45.804),(144.782,-46.52),(138.952,-43.874),
                 (136.748,-43.822)]),17)
    slab(Polygon([(136.718,-37.45),(143.012,-37.45),(146.823,-34.36),
                  (142.72,-31.68),(136.75,-31.597)]),17)
    slab(Polygon([(182.977,-49.61),(185.134,-49.52),(184.892,-33.17),(182.722,-33.31)]),17)
    # An independent strip follows the low bar instead of spilling into the walk.
    slab(Polygon([(145.197,-35.74),(184.841,-34.77),(184.851,-32.878),(145.02,-33.784)]),17)
    # Three different ground strips keep the parking out of the walking line.
    x0=148.85;z0=-38.276
    angle=atan2(1.289,54.49)
    site.bays(x0,z0,13,-pi/2+angle,{0,1,2,4,5,6,7,9,10,11,12},2.698)
    site.bike_row(154.72,-44.24,7,-pi/2+angle,False)
    corners(site,141.737,-47.572,6.046,5.322)
    corners(site,141.616,-34.214,5.183,5.403)
    stone(site,141.542,-46.725)
    site.tree(140.666,-48.261,.854,False)
    site.tree(140.291,-34.673,.903,False)
    for u,v in [(147.72,-48.902),(151.123,-48.77),(178.256,-48.163),(181.518,-47.991)]:
        slab(Point(u,v).buffer(.924),0)
        place('bush',u,v,1.249,u)
    site.hedge(158.51,-46.069,6.886,.932)
    # Footway wrapping the west gable, dirt shortcut to the bank along 18.
    path=LineString([(141.617,-49.561),(141.904,-66.258),(143.853,-68.294),
                   (167.13,-67.736),(190.691,-67.213),(192.472,-65.186),(192.582,-54.901)])
    slab(path.buffer(1.117,join_style=1),17)
    fork=LineString([(141.936,-65.22),(143.755,-69.218),(146.902,-73.134),
                     (154.542,-78.748),(162.768,-82.041),(178.921,-84.078),(192.674,-81.825),
                     (195.28,-75.08),(192.79,-66.692)])
    slab(fork.buffer(.587),13)
    for j in range(18):
        x=145.241+2.45*j
        z=-70.051+(j*.049)+.447*sin(j*2.17)
        place('bush',x,z,.726+.315*cos(2.375*j),j*2.72)
    for j in range(6):
        x=149.+j*7.283
        site.tree(x,-71.34+.84*sin(j*1.411),.992,False)
    site.rec['walk_line']=[[136.25,-41.622],[184.,-40.493]]
    site.rec['ramp_side']='west'
    site.report()

def prune(instances):
    # Keep an opening in the existing tree line on the street, protect the
    # passage through the court and the path around the north face.
    for kind in ('tree','willow','blossom','goldleaf','pine','bush','lamp','gardenlamp','bench','avenue_light'):
        if kind not in instances:continue
        def clear(x,z):
            return ((131.75<x<143.9 and -44.69<z< -37.017)
                    or (143.5<x<185. and -43.725<z< -34.391)
                    or (140.55<x<190.62 and -69.477<z< -66.455)
                    or (141.021<x<142.789 and -66.44<z< -50.26))
        instances[kind]=[p for p in instances[kind] if not clear(p[0],p[2])]
