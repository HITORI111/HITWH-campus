"""A and the north side of Huaiyun Road. Retain the mapped datum in
metadata. Both the north and south frames now support four window rows.
The eastern recess is separate from a very low return. Use existing glass
and stone finishes throughout. No number or purpose on an unnamed block.
"""
from architecture import *
from east_plan import A,A_HIGH,LONG,CORNER
from east_wings import datum,opening,ring,BAND,SLATE,EDGE,SEP,SHADOW,IVORY,PLINTH,STEEL
from quarters_detail import pipe,register,condenser
from open_stairs import Landing
import elevations
TYPES={A:(4,19.462),LONG:(4,15.155),CORNER:(2,8.893)}
PODIUM=4.377
RIM='b66a58'
ALUM='7c8485'

def stoop(o,f,u,size,letter='',cornice=3.74,cap=2.147,register_entry=True):
    # Recess coordinate is the door plane reference. Both support patches
    # and the glass belong to this movable host.
    a=Landing(o,f)
    ground_level=a.grade(u,.1)
    entry=ground_level+.374
    toe=3.726
    rise=a.grade(u,toe)+.01
    x,z=a.world(u,toe)
    stair(o,x,z,size+.65,1.691,entry-rise,3,f.angle,'b9b2a6',toe-1.68,rise)
    f.slab(u,entry+1.628,size+.237,3.498,.676,SHADOW,.348,17)
    doors(f,u,entry+.014,size-.203,2.856,4,.887)
    solid(*f.pt(u,ground_level+1.745,.616),size+.205,3.77,.699,f.angle)
    for s in (-1.,1.):
        jamb(o,f,u+s*(size*.5+.141),ground_level+1.823,.388,4.236,1.331,.612,IVORY)
        f.slab(u+s*(size*.5+.141),ground_level+.524,.443,.857,1.409,PLINTH,.658,12)
    for c,y,w,h,d in [(SHADOW,-.128,.423,.177,-.109),(BAND,.085,.575,.251,.0),(EDGE,.231,.653,.065,.077)]:
        f.slab(u,ground_level+cornice+y,size+w,h,cap+d,c,cap*.5-.07,12)
    for k in (-1,0,1):
        f.slab(u+k*size*.28,ground_level+cornice-.252,.26,.054,.208,'ffedc8',cap-.535,22)
    if letter:
        f.slab(u,ground_level+cornice-.047,.879,.654,.124,'36525e',cap-.048,12)
        sign(letter,*f.pt(u,ground_level+cornice-.067,cap+.035),.52,WHITE,f.angle+pi)
    if register_entry:
        o['entrances']=[dict(pos=a.world(u,0.),normal=[f.dz,-f.dx],wall=f.j,family='recess',
                            confirmed=False,source='visible stair volume, door use and size inferred')]

def a_front(o,f,detail):
    w=f.length;h=f.h;j=f.j
    north=j==0
    if not detail:
        all_red=j in (0,4,5)
        # A narrow metal coping around a flat lower roof, rather than
        # a solid red slab. The east stair continues above the fascia.
        tint=RIM if all_red else WHITE
        f.slab(f.c,h+.293,w+.239,.688,.393,tint,.114,17)
        f.slab(f.c,h-.342,w+.313,.747,.473,tint,.16,17)
        f.slab(f.c,h+.656,w+.314,.118,.491,'c68170' if all_red else SEP,.172,12)
        f.slab(f.c,h-.755,w+.314,.092,.483,EDGE,.163,12)
        f.slab(f.c,h-.676,w+.325,.087,.512,STONE,.161,12)
        for y in (PODIUM-.18,PODIUM+.098):
            f.slab(f.c,y,w+.187,.138,.337,BAND,.126,12)
    if j in (1,2,3):
        if j==2:
            if not detail:
                f.slab(f.c,(h+PODIUM)*.5,w-.372,h-PODIUM,.364,'788689',.118,12)
                for u in (.085,w-.082):f.slab(u,.5*(PODIUM+h),.382,h-PODIUM,.627,IVORY,.275,17)
            for k in range(1,4):
                opening(f,f.c,1.787+k*4.812,1.788,2.791,detail,.513,2,37)
            if not detail:
                f.slab(f.c,h+.443,w+.368,.249,9.226,'8b8f8d',-4.477,12)
                f.slab(f.c,h+.704,w+.329,.491,9.193,WHITE,-4.489,17)
                f.slab(f.c,h+.982,w+.428,.16,9.414,EDGE,-4.497,12)
                register(f,f.c,h+.607,w*.648,.469,.234)
        else:
            if detail:pipe(f,.612,PODIUM,h,.399)
            for k in range(1,4):opening(f,f.c*.86,1.941+k*4.772,1.092,1.769,detail,.281,n=1)
        return 1
    if j==5:
        if detail:pipe(f,w-.68,PODIUM,h,.268)
        for k in range(1,4):opening(f,w*.502,1.971+k*4.792,1.366,1.274,detail,.264,n=2)
        return 1
    # In the far views the ten upper openings are separated by narrow ribs.
    n=10
    margin=.661 if north else .464
    step=(w-margin*2)/n
    if not detail:
        f.slab(f.c,-.351,f.length+.118,1.719,.16,PLINTH,.069,12)
        for k in range(n+1):
            u=margin+k*step
            f.slab(u,9.768,.379,18.811,.368,IVORY,.139,17)
            f.slab(u,9.793,.182,18.762,.411,TRIM,.211,17)
            f.slab(u,.567,.475,.381,.598,STONE,.158,12)
    for k in range(n):
        u=margin+(k+.5)*step
        for r in range(4):
            if r==0 and not north and u>24.52:continue
            base=4.793*r
            y=base+(2.53 if r<3 else 2.422)
            width=step*(.548 if north else .603)
            aperture=2.098 if r<3 else 1.951
            opening(f,u,y,width,aperture,detail,.311,3 if not north else 2,16,WHITE,True)
            if not detail:
                f.slab(u,base+.118,step-.267,.169,.149,SEP,.048,12)
            elif k in (2,4,7) and r in (1,2,3) and (r+k)%3:
                condenser(f,u+width*.27,y-1.519,.131)
            elif detail:
                f.panel(u,base+.852,width+.24,.028,'c1c0b4',.079,12)
    if detail:
        for u in (.272,w-.279):pipe(f,u,.266,h-.73,.361)
    if not north and not detail:
        # The lower gallery continues into the west return. Its fascia is
        # substantially narrower than the roof coping.
        for y,d,h,c in [(4.253,2.412,.255,SEP),(4.412,2.533,.167,'93544d')]:
            f.slab(12.446,y,25.19,h,d,c,d*.48,12)
        for k in range(6):
            u=.611+4.742*k
            jamb(o,f,u,1.973,.317,4.335,.31,2.121,WHITE)
            f.slab(u,.248,.467,.686,.459,PLINTH,2.115,12)
    if north and not detail:
        # A light angular equipment room occupies only a small fraction of the roof.
        f.slab(21.623,h+.287,8.136,.728,7.11,'87847e',-3.821,12)
        f.slab(22.677,h+.73,6.024,.236,6.759,'d4c8b4',-3.752,12)
        for k in range(3):
            f.slab(19.973+k*1.666,h+.866,.057,.042,6.667,'a99f90',-3.75,12)
        for u in (7.25,16.76,30.811):
            for v in (-3.38,-13.27):
                cyl(*f.pt(u,h+.194,v),.271,.453,EDGE,10,kind=12)
                cyl(*f.pt(u,h+.422,v),.309,.076,SEP,10,kind=12)
    return n

def a_low(o,f,detail):
    j=f.j;w=f.length
    # The long south side shares ten bays with the upper floors.
    if j==6:
        if not detail:stoop(o,f,w*.506,4.29,'A',3.791,2.742)
        return 1
    if j in (0,7,8,15):return 0
    datum(f,PODIUM,detail,.265,.35,True,BAND)
    if w<3.3:return 0
    if j==5:
        if not detail:register(f,f.c,3.115,w*.351,.766,.279)
        return 1
    n=max(1,round(w/4.657))
    step=(w-.796)/n
    for k in range(n):
        u=.398+(k+.5)*step
        local_y=Landing(o,f).grade(u,.13)
        sill=max(1.31,local_y+.789)
        if j in (1,3,9,11,13):
            if not detail:register(f,u,3.287,min(step*.561,2.14),.601,.177)
        else:opening(f,u,(sill+3.397)*.5,step*.627,3.397-sill,detail,.296,3,16)
    return n

def render_a(o,detail):
    if detail:rec=layer(o,'A 楼 · 红边女儿墙、十开间主墙、窄梯间及双端矮房')
    for faces,fn,offset in [(ring(o,A_HIGH),a_front,0),(sides(o),a_low,20)]:
        for f in faces:
            n=fn(o,f,detail)
            if detail and n:rec['walls'].append(f.j+offset);rec['bays'].append(n)
    return rec if detail else o

def long_side(o,f,detail):
    w=f.length;h=f.h;j=f.j
    datum(f,h,detail,.432,.213,True,BAND)
    if j in (7,9):
        if not detail:
            f.slab(f.c,h+.887,w+.048,2.29,.221,WHITE,.084,17)
            f.slab(f.c,h+2.057,w+.174,.192,.342,SEP,.123,12)
        return 0
    if j in (8,2):
        south=j==8
        if not detail:
            stoop(o,f,f.c,3.826 if south else 3.389,'',3.319,2.479,south)
            for u in (.204,w-.205):
                f.slab(u,h*.5,.43,h,.537,WHITE,.182,17)
            if south:
                f.slab(f.c,h+.91,w,2.146,14.156,WHITE,-6.871,17)
                f.slab(f.c,h+2.093,w+.279,.206,14.379,'cdc9bd',-6.921,12)
                f.slab(f.c,h+2.245,w-.261,.108,13.966,'a29d91',-6.928,12)
                for s in (-1.,1.):
                    f.slab(f.c+s*1.349,h+1.147,1.484,.816,.153,SHADOW,-13.991,12)
                    register(f,f.c+s*1.357,h+1.224,1.923,.741,.238)
                for u in (f.c-2.831,f.c+2.803):
                    f.slab(u,h+2.291,.126,.259,14.23,BAND,-6.888,12)
        for r in range(1,4):
            y=r*h/4+1.898
            if not detail:
                f.slab(f.c,y,w-1.14,2.774,.197,'c0c9cb',.092,12)
            opening(f,f.c,y,w-1.791,1.912,detail,.421,5,37,WHITE,True)
        return 1
    if j in (1,3,4,5,11):
        if j in (1,3):
            for r in range(4):opening(f,w*.593,2.111+r*3.722,1.227,1.997,detail,.321,2)
        elif j in (5,11):
            for r in range(4):opening(f,w*.431,2.096+r*3.723,2.166,1.852,detail,.315,3)
            if detail:
                for u in (.537,w-.488):pipe(f,u,.19,h,.361)
        elif not detail:register(f,f.c,3.031,2.177,.777,.251)
        return 1
    if j==0:
        # Four rows and an unbroken strip adjoining the taller stair bay.
        # The inner yard elevation can be seen in aerial 03, from the rear.
        for r in range(4):
            y=2.022+3.752*r
            for k in range(5):
                u=2.637+3.863*k
                opening(f,u,y,2.136,1.824,detail,.304,2,16)
            opening(f,24.387,y,2.302,2.797,detail,.534,3,37)
            if not detail:
                f.slab(24.389,y,5.381,3.802,.235,'8fa5ae',.174,17)
                f.slab(39.017,y,22.423,2.101,.243,'b5b3ab',.127,12)
            for k in range(7):
                u=29.666+k*3.147
                opening(f,u,y,3.041,1.913,detail,.398,3,37)
        if not detail:
            for u in (21.497,27.147):
                jamb(o,f,u,h*.5,.85,h+.513,.911,.318,WHITE)
            for u in (21.429,27.228):
                f.slab(u,h+1.054,.807,2.085,.583,WHITE,.134,17)
            for r in range(1,4):
                f.slab(39.032,3.75*r+.109,22.48,.207,.462,BAND,.171,17)
        if detail:
            for u in (.571,20.394,49.983):pipe(f,u,.306,h)
        return 13
    if j==6:
        # Nine small round heads are legible on the street side. Do not
        # tile the arch across the shorter west bar or the side stair.
        n=9
        pitch=(w-1.001)/n
        for k in range(n):
            u=.5+(k+.5)*pitch
            for r in range(3):
                opening(f,u,2.042+r*3.712,pitch-.172,1.917,detail,.381,4,37)
            head=h-1.649
            aperture=pitch-.488
            opening(f,u,head-.753,aperture,1.552,detail,.403,4,37)
            if not detail:
                elevations.arch_light(f,u,head,aperture,.756,.409,GLASS[(k+3)%len(GLASS)],True)
                for t in (-1.,1.):
                    f.slab(u+t*(aperture/2+.074),head-.803,.138,1.639,.181,WHITE,.309,17)
        if not detail:
            for y in (3.814,7.621,11.391):
                f.slab(f.c,y,w+.131,.326,.481,SEP,.187,12)
                f.slab(f.c,y+.224,w+.164,.124,.499,TRIM,.222,12)
            # Short row of low skylight hoods at unequal spacing.
            for u in (4.414,11.279,18.384,24.928):
                f.slab(u,h+.211,1.362,.443,2.159,STONE,-6.12,12)
                f.slab(u,h+.439,1.533,.139,2.307,'7796a2',-6.12,12)
        else:
            for u in (.529,w-.471):pipe(f,u,.136,h,.421)
        return n
    if j==10:
        step=(w-.442)/5
        for k in range(5):
            u=.221+(k+.5)*step
            for r in range(4):
                opening(f,u,2.134+r*3.696,step-.777,2.218,detail,.332,3,37)
        for k in range(6):
            if not detail:
                f.slab(.221+k*step,7.327,.446,15.231,.614,WHITE,.21,17)
        if detail:
            for u in np.arange(.831,w,5.621):pipe(f,u,.213,h,.396)
        return 5
    return 0

def corner_side(o,f,detail):
    j=f.j;w=f.length;h=f.h
    if j<2:h=4.601
    if j==7:
        # Snow frame 02:22.86 reveals a one-storey shed behind the
        # two-storey southern row. The end of the row is only 8.8 m deep.
        short=Skin(o,0,[Landing(o,f).world(8.748,0.),Landing(o,f).world(w,0.)])
        f=Skin(o,0,[Landing(o,f).world(0.,0.),Landing(o,f).world(8.748,0.)])
        w=f.length
        datum(short,4.601,detail,.227)
        for k in range(5):opening(short,(k+.5)*short.length/5,2.361,2.286,2.224,detail,.34,3)
        if detail:pipe(short,short.length-.551,.187,4.55)
    datum(f,h,detail,.389,.368,True,'deded4')
    # Aerials show different roof heights at the two end stair cores.
    if j==6:
        well=w-3.583
        if not detail:
            for x,span,extra in [(well,6.669,.94),(3.484,6.714,.618)]:
                f.slab(x,h+extra/2,span,extra+.218,8.714,'dadad1',-4.356,17)
                f.slab(x,h+extra+.145,span+.183,.173,8.822,SLATE,-4.351,12)
                f.slab(x,h+extra+.173,span+.329,.298,.163,TRIM,-.038,12)
                f.slab(x,h+extra+.173,span+.329,.298,.163,TRIM,-8.678,12)
                for z in (-1,1):
                    f.slab(x+z*span*.49,h+extra+.173,.174,.316,8.862,TRIM,-4.349,12)
            f.slab(f.c,4.419,w-.142,.363,.547,WHITE,.211,12)
            f.slab(f.c,4.186,w-.461,.176,.438,STONE,.174,12)
            for u in (5.708,w-5.735):
                f.slab(u,h*.5,.853,h+.31,.513,WHITE,.191,17)
            for k in range(2):
                n=10
                for r in range(n):
                    u=f.c+(r-(n-1)*.5)*1.48
                    f.slab(u,h+.433,1.469,.478,2.44,'b4b4ac',-2.141-2.698*k,12)
                    f.slab(u,h+.708,1.431,.129,2.368,'536975',-2.141-2.698*k,37)
        # The gable and the two rows of openings are visible in winter.
        from quarters_detail import gable
        if not detail:
            gable(f,h,.236,1.121,.429,.194)
            stoop(o,f,f.c,4.023,'',3.811,2.371)
        for k in range(9):
            u=2.014+(w-4.028)*k/8
            for r in range(2):
                if not r and abs(k-4)<1:continue
                opening(f,u,2.409+4.146*r,1.999,2.21,detail,.354,2,16)
        return 9
    if j==7:
        for r in range(2):opening(f,3.119,2.377+4.142*r,1.71,2.133,detail,.322,2,16)
        if not detail:
            f.slab(f.c,4.411,w+.151,.154,.366,BAND,.129,12)
            upper=Skin(o,0,[(217.952,39.828),(225.457,39.718)])
            for k in range(2):opening(upper,(k+.5)*upper.length/2,6.622,2.121,1.92,False,.287,2)
        return 6
    n=max(1,round(w/4.29))
    if detail and w>9.63:pipe(f,w-.606,.257,h,.365)
    for k in range(n):
        u=(.5+k)*w/n
        for r in range(1 if j<2 else 2):
            if j==3:
                if not detail:register(f,u,2.672+r*4.116,1.966,.621,.242)
            else:opening(f,u,2.463+4.167*r,min(2.31,.613*w/n),1.824,detail,.327)
    return n

def finish(o,i,detail):
    if i==A:return render_a(o,detail)
    if detail:rec=layer(o,'槐云路 · 分段拱窗和凸梯间' if i==LONG else '东端折角楼 · 斜交侧厅和伸缩缝')
    fn=long_side if i==LONG else corner_side
    for f in sides(o):
        n=fn(o,f,detail)
        if detail and n:
            rec['walls'].append(f.j);rec['bays'].append(n)
    return rec if detail else o

def build(i):
    n,h=TYPES[i]
    o=body(i,h,n,'first second of the supplied campus film and aerial 03',
           'ebe7da' if i==A else WHITE,'83888a' if i==CORNER else 'a79d90',
           (PODIUM,A_HIGH) if i==A else (4.601,B[i].intersection(rect(210.,33.608,250.,56.)).difference(rect(210.,32.8,225.469,39.717))) if i==CORNER else None)
    if i==CORNER:
        o['source']='two flight poses and model map, project-specific footprint 85001'
        o['fidelity']='two courses and a low return visible on 142.86s flight, wing alignment approximate, entrance inferred'
    if i==A:
        o['map_record']={'levels':5,'height_m':20.}
        o['fidelity']='four exterior window rows on 56.4s and 25.13s views, map lists five; internal split unknown'
    if i==LONG:o['fidelity']='four courses, two stair returns and nine arches, first floor inferred'
    return finish(o,i,False)

def detail(o):return finish(o,int(o['id']),True)

def grounds(ways,paint,place):
    from north_sites import Site
    # Touch the actual road shoulders, keep the old lane markings clear.
    road=unary_union([g.buffer(w*.5+.084)for w,g in ways if w>=6.])
    def patch(points,kind):
        p=Polygon(points) if isinstance(points,list) else points
        assert p.is_valid
        paint(p.difference(road),kind)
    # A's recessed entrance ends 7 m behind the main wall.
    patch([(72.741,-33.121),(111.325,-32.134),(111.435,-39.431),
           (118.755,-39.288),(118.654,-32.01),(134.01,-31.806),
           (133.235,-25.067),(127.56,-23.958),(73.683,-24.544)],15)
    patch([(111.106,-38.885),(118.577,-38.6),(118.452,-23.785),(110.7,-24.128)],17)
    patch(rect(58.101,-49.478,128.62,-48.043),17)
    site=Site('a_arrival','A 楼 · 凹面入口与两端附房',102.82,-28.61,place,paint)
    site.rec['category']='academic_entry'
    site.bays(92.488,-26.369,7,-pi/2+.0176,{0,3,5},2.663)
    site.report()
    # The rear forecourt and the bend at the previously missing east wing
    # are visible between the trees in the opening campus shot.
    patch([(134.89,2.64),(178.,-.67),(215.27,-6.727),(248.33,-6.927),
           (249.81,47.73),(206.844,50.202),(199.22,48.57),(136.912,45.81)],14)
    patch([(132.18,47.71),(199.52,47.032),(204.07,53.81),(177.11,54.045),
           (135.99,54.431),(130.263,51.974)],17)
    patch([(216.0,47.28),(249.01,47.13),(248.881,54.759),(211.318,54.944)],17)
    patch([(203.882,44.167),(211.695,44.116),(211.626,59.124),(214.251,66.516),
           (202.485,69.153),(204.16,60.06)],14)
    patch([(158.085,49.596),(165.432,49.524),(165.627,58.232),(170.074,66.911),
           (160.469,67.055),(157.839,58.5)],15)
    patch([(201.22,42.045),(217.954,40.567),(218.104,47.98),(211.325,48.181),(205.792,46.613)],15)
    patch([(130.704,27.601),(141.,26.964),(141.107,36.147),(130.088,36.468)],15)
    patch(rect(185.311,22.21,196.237,28.955),15)
    yard=Site('huaiyun_court','槐云路北侧 · 内院及折角通路',205.743,31.832,place,paint)
    yard.rec['category']='academic_yard'
    yard.bays(202.975,30.16,6,pi,{0,1,3,4},2.589)
    yard.bays(172.94,30.931,5,-pi/2-.019,{0,1,2,4},2.629)
    yard.bays(213.998,23.493,6,.0,{0,3,5},2.584)
    # Existing dense belt between the south facade and roadway is visible
    # in the two opposing aerials. Keep breaks near both walking approaches.
    for k,x in enumerate([139.87,147.093,153.993,175.182,182.876,190.524,197.114,
                          219.158,227.761,236.52,245.382]):
        v=58.34+1.44*sin(k*2.12)
        if not road.contains(Point(x,v)):
            yard.tree(x,v,.962+.118*cos(k*2.77),False)
            for side in (-1,1):place('bush',x+1.711*side,v+1.73,.816,x)
    for k,x in enumerate([151.11,157.64,165.29,172.43,181.61,187.363,194.671]):
        yard.tree(x,-18.945-.54*cos(k),1.086+.137*sin(2*k),False)
    yard.report()

def prune(instances):
    # Remove incidental procedural props from the three actual approaches.
    for name in ['tree','pine','willow','goldleaf','blossom','bush','lamp','avenue_light','gardenlamp','bench']:
        if name not in instances:continue
        def blocks(x,z):
            return ((109.<x<120. and -36<z<-19.) or (158.2<x<166.96 and 48<z<67.3)
                    or (199.9<x<217.64 and 39.05<z<66.7)
                    or (184.36<x<197.42 and 22.32<z<28.8))
        instances[name]=[v for v in instances[name] if not blocks(v[0],v[2])]
