"""Stepped halls and planned lift bays in the accommodation district.

Floor counts from the public map; end walls, crowns, paired glazed stairs
and curved links from the elevation montage dated 2025-07-22 (5666105).
Lift dimensions are configurable approximations, not manufacturer data.
"""
from math import sin,cos,atan2,pi,hypot
import numpy as np
from shapely.geometry import Polygon,Point,LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from buildkit import ground,quad,tri,box,beam,cyl,solid,sign,triangle
from geo import B,names
from facades import Wall
import entries,seven,roofs
FOUR,FIVE,SIX=174336461,155225090,174336462
SEVEN,EIGHT,NINE,TEN,ELEVEN,TWELVE=636443696,425467441,425467442,424022301,425467438,657768306
LINKED=(SEVEN,EIGHT,NINE,TEN,ELEVEN)
LIFTS=(FOUR,FIVE,SIX,*LINKED,TWELVE)
WARM='e3d4ad'
WHITE='f1eedf'
BEIGE='e4dcc8'
SALMON='c87262'
RED='a34e52'
BLUE='203443'
PANEL='a3a9a3'
SAND='baad94'
BASE='888379'
TINT={SEVEN:'e0d2ae',EIGHT:'e2d2ac',NINE:'e4d4ac',TEN:'cc735f',ELEVEN:'b55550'}
def envelope(o,p,x,z,bottom,top,layer=0,levels=4):
    # The same triangle rings provide both the render caps and the prisms.
    p=orient(p,1)
    caps=[[(u-x,v-z)for u,v in face]for face in roofs.faces(p)]
    start=len(o['verts'])
    for face in caps:tri(*[(a,top,b)for a,b in reversed(face)],'9b9992',12)
    for face in caps:tri(*[(a,bottom,b)for a,b in face],'babbb1',12)
    for ring in [p.exterior,*p.interiors]:
        pts=list(ring.coords)
        for a,b in zip(pts,pts[1:]):
            u,v=a[0]-x,a[1]-z
            r,w=b[0]-x,b[1]-z
            length=hypot(r-u,w-v)
            count=max(1,round(length/3.264))
            kind=6 if (length>7.25 and layer>=0) else 17
            if layer<0 or o['id']=='1226893268':kind=17
            y=top
            A,B0,C,D=(r,bottom,w),(u,bottom,v),(u,y,v),(r,y,w)
            # Only split at the junction with a buried plinth if both
            # incident faces have the same split; other edges stay whole.
            triangle(A,B0,C,('eaecea' if o['id']=='1226893268' else BEIGE),kind,(0,0),(count,0),(count,levels))
            triangle(A,C,D,('eaecea' if o['id']=='1226893268' else BEIGE),kind,(0,0),(count,levels),(0,levels))
    result=dict(start=start,count=len(o['verts'])-start,cap_y=top,base_y=bottom,roof_triangles=caps)
    if layer>0:
        o.setdefault('upper_tiers',[]).append(result)
    return result

def upper(i,p):
    v=list(p.exterior.coords)
    if i==SEVEN:
        h=list(p.interiors[0].coords)
        # Two separated circulation cores in the north wing, with a
        # covered ground passage and two upper gallery levels in between.
        a=Polygon(v[:4]+[v[4],h[11],h[0]]+v[38:43])
        b=Polygon(v[5:15]+[h[7],h[8]])
        c=Polygon(v[20:33]+h[1:7])
        for q in (a,b,c):assert q.is_valid and q.area>220,q
        out=[]
        for q in (a,b,c):
            # The inner wall runs through a tiny offset at the north core.
            part=q.intersection(p)
            if not isinstance(part,Polygon):part=max(part.geoms,key=lambda t:t.area)
            out.append(orient(part.simplify(.014),1))
        return out
    return [orient(Polygon(q),1)for q in [v[:5],v[7:12]]]

def lane7():
    # Two planned lift walls frame this covered cross route. It is
    # independent of the single signed entrance facing geographic east.
    return Polygon([seven.local(a,b)for a,b in [(516,311),(539,311),(539,487),(516,487)]])

def _roof(p,x,z,h):
    for a,b in zip(p.exterior.coords,list(p.exterior.coords)[1:]):
        w=Wall(a,b,x,z);c=w.length/2
        w.slab(c,h+.25,w.length+.126,.51,.243,'e6e4d9',-.012,17)
        w.slab(c,h+.535,w.length+.168,.091,.316,'9d9d93',-.014,12)
        solid(*w.pt(c,h+.18,0.),w.length+.083,.711,.218,w.angle)
        if w.length<11.:continue
        # Slim roof-edge open frame, readily visible in the aerial set.
        w.slab(c,h+1.414,w.length+.103,.24,.389,WHITE,-.319)
        n=max(2,round(w.length/4.46))
        for j in range(n+1):
            w.slab(.217+j*(w.length-.434)/n,h+.935,.196,1.065,.294,WHITE,-.324)

def tower(o,w,u,span,projection,shade,facing,style=0):
    """A real solid lap-jointed with the host wall. One call produces
    the landing windows, shafts, head house and one box contact volume."""
    height=o.get('roofline',o['cap_y'])
    level=o['levels']
    x,y,z=o['pos']
    dx,_,dz=w.pt(u,0,projection)
    base=min(-.822,ground(x+dx,z+dz)-y-.531)
    crown=height+1.439
    forward=projection
    point=w.pt(u,0,forward)
    o.setdefault('lifts',[]).append(dict(local=point,axis=w.angle,width=span,extent=projection,side=facing))
    w.slab(u,(crown+base)/2,span,crown-base,projection+.28,shade,(projection-.28)/2,17)
    solid(*w.pt(u,(crown+base)/2,(projection-.19)/2),span,crown-base,projection+.19,w.angle)
    w.slab(u,crown+.095,span+.184,.221,projection+.396,'cac9ba',projection/2-.137,12)
    w.slab(u,crown+.206,span+.292,.079,projection+.415,'8c9189',projection/2-.144)
    for j in range(1,level+1):
        pitch=height/level
        if style==3:
            # The window strip is on a return face, not on the broad end.
            edge=w.pt
            for direction in [-1.,1.]:
                a=u+direction*(span*.5+.017)
                low=(j-.49)*pitch-.909;high=low+1.829
                q=forward-.536;r=q-1.039
                quad(edge(a,low,r),edge(a,high,r),edge(a,high,q),edge(a,low,q),'3b515e',19)
                w.slab(a,low,.217,.08,1.234,'babcad',r+.497)
        elif style!=2:
            along=u+(span*.145 if style==1 else 0)
            color='324c59' if j%3 else '3a5862'
            w.slab(along,(j-.455)*pitch,1.073,1.831,.047,'c8c7bf',forward+.016,12)
            w.face(along,(j-.455)*pitch,.922,1.717,color,forward+.059,19)
            w.face(along,(j-.378)*pitch,.949,.059,'838f8d',forward+.083)
            w.slab(along,(j-.455)*pitch-.913,1.113,.082,.25,'a9aca0',forward+.098,12)
        w.slab(u,j*pitch-.082,span+.123,.133 if style else .046,projection+.279,
               WHITE if style else 'd6cebb',projection/2-.022,17)
    w.slab(u,base*.5+.133,span+.113,-base+.379,projection+.216,BASE,(projection-.136)/2)
    for k in [-1.,1.]:
        w.face(u+k*(span/2-.056),height*.517,.048,height*1.04,'f4f1e8',forward+.029,17)

def add_lifts(o,i):
    if i not in LIFTS:return
    x,y,z=o['pos']
    pp=orient(B[i].simplify(.35),1)
    v=list(pp.exterior.coords)
    o['lift_source']='dorm-lifts.jpg; design decision, current completion unconfirmed'
    if i in (FOUR,FIVE,SIX):
        # Labelled directions from the first column of the public sheet.
        for edge,fraction,depth,facing in {
            FOUR:[(0,.402,2.641,'东端')],
            FIVE:[(4,.581,2.683,'北端')],
            SIX:[(9,.611,2.693,'东端'),(1,.531,2.472,'南端')]
        }[i]:
            w=Wall(v[edge],v[edge+1],x,z)
            tower(o,w,w.length*fraction,3.12,depth,'ebe3c9',facing)
    elif i==TWELVE:
        from hope_halls import wings
        for k,wing in enumerate(wings(i,pp)):
            coords=list(wing.exterior.coords)
            for j in [0,2]:
                w=Wall(coords[j],coords[j+1],x,z)
                tower(o,w,w.length*.5,3.047,2.707,'e6dcc7',str(k+1)+'号翼楼端墙')
    else:
        if i==SEVEN:
            # Four lift projection marks at the bows, plus the two facing
            # cores on either side of the courtyard passage.
            for a,b,facing in [(10,13,'东北'),(20,23,'东南'),(28,31,'西南'),(39,42,'西北')]:
                e=Wall(v[a],v[b],x,z)
                tower(o,e,e.length*.5,min(3.144,e.length+.19),3.289,WARM,facing,3)
            for start in [2,6]:
                e=Wall(v[start],v[start+1],x,z)
                tower(o,e,e.length*.5,min(2.82,e.length),1.047,WARM,'北侧中央',2)
        else:
            for j in [1,3,7,9]:
                w=Wall(v[j],v[j+1],x,z)
                f={1:.398,3:.623,7:.329,9:.551}[j]
                tone=TINT[i]
                tower(o,w,w.length*f,3.012,2.772,tone,'端墙 '+str(j),3 if j in (3,7) else 1 if i in(TEN,ELEVEN) else 0)

def arch(f,colour,h):
    # White paired columns and canopy across a *single* central lobby.
    from entries import landing,_doors
    landing(f,6.829,'777771',.369)
    _doors(f,5.51,'344248',.374,6)
    for s in [-1.,1.]:
        for t in (3.109,4.321):
            f.slab(s*t,2.128,.861,.609,4.36,1.729,colour,17,True)
            f.slab(s*t,3.937,.88,.864,.398,1.803,WHITE,17)
            f.slab(s*t,.424,.9,.74,.807,1.815,'a09990',12)
    f.slab(0,3.763,1.028,6.91,.604,2.907,colour,17)
    f.slab(0,4.1,1.126,7.13,.15,3.148,WHITE,12)
    f.slab(0,3.751,2.566,5.58,.802,.208,'e3d9be')
    f.slab(0,3.741,2.716,5.479,.663,.097,'f5efde',12)
    for u in (-1.9,0.,1.9):f.slab(u,3.422,2.389,.259,.065,.147,'faebc0',2)

def bow(o,i,f,cap,entrance=True):
    # The arc forms only the low corridor. Its outer rim and open radial
    # rafters are independent of the six-storey wings behind it.
    shade=TINT[i]
    high=cap-f.y
    half=12.6
    def depth(u):return 1.49-.0436*u*u
    def point(u,y,q=.0):return f.p(u,y,depth(u)+q)
    def run(a,b,y0,y1,c,q,k=17):
        quad(point(a,y0,q),point(b,y0,q),point(b,y1,q),point(a,y1,q),c,k)
    def ribbon(a,b,y,left,right,col):
        quad(point(a,y,left),point(a,y,right),point(b,y,right),point(b,y,left),col,12)
    for k in range(32):
        a=-half+2*half*k/32;b=-half+2*half*(k+1)/32
        c=(a+b)*.5;d=depth(c);ang=f.rot+atan2(depth(b)-depth(a),b-a)
        length=hypot(b-a,depth(b)-depth(a))
        if abs(c)>4.57 or not entrance:
            run(a,b,-1.618,4.41,shade,-.114)
            if abs(c)>4.89 and k%6 not in (0,5):run(a,b,.972,3.219,'2e484d',.02,19)
            if k%3==0:
                box(*point(a,2.031,.124),.358,4.682,.449,WHITE,17,ang)
            solid(*point(c,1.92,-.28),length+.067,5.21,.714,ang)
        run(a,b,4.007,high+.36,shade,.0)
        solid(*point(c,(4.+high)/2,-.064),length+.033,high-3.71,.189,ang)
        for y0,y1,col,q in [(4.007,4.3,WHITE,.162),(4.33,4.77,shade,.038),
                (4.79,high-.964,'1c3341',.044),(high-.959,high-.696,WHITE,.162),
                (high-.689,high+.06,shade,.01),(high+.06,high+.35,WHITE,.162)]:
            run(a,b,y0,y1,col,q,19 if col=='1c3341' else 17)
        for y in (4.06,high-.713,high+.356):
            ribbon(a,b,y,-.458,.246,WHITE)
        run(a,b,5.686,5.747,'66797b',.088)
        beam(point(a,4.785,.069),point(a,high-.95,.069),.031,'8e9e9e',5)
        ribbon(a,b,high+.094,-6.045,.021,'939797')
        run(a,b,high+1.343,high+1.595,WHITE,.074)
        ribbon(a,b,high+1.569,-.329,.149,WHITE)
        if k%2==0:
            beam(point(a,high+1.44,-.08),point(a*.85,high+1.41,-5.903),.147,WHITE,6)
            beam(point(a,high+.19),point(a,high+1.49),.115,WHITE,6)
    for k in [-1,1]:
        # Dark vertical glazed stair bay immediately beside each end of the arc.
        u=k*13.502
        for j in range(6):
            y=(j+.501)*o['roofline']/6-f.y
            f.slab(u,y,-5.027,3.016,o['roofline']/6,.554,'253e4b',19)
            f.slab(u,y+o['roofline']/12,-4.707,3.219,.137,.257,WHITE)
            f.slab(u,y,-4.763,.056,o['roofline']/6,.084,'778684')
        for s in (-1,1):
            f.slab(u+1.52*s,o['roofline']*.5-f.y,-5.287,.16,o['roofline']+.56,1.35,shade,17)
        f.slab(u,o['roofline']+.28-f.y,-5.27,3.335,.626,1.42,shade,17)
        f.slab(u,o['roofline']*.5-f.y,-6.34,3.169,o['roofline'],1.478,shade,17,True)
    if entrance:
        arch(f,shade,cap)
        f.label(' '.join(names[i]),0,3.754,2.787,.518,'7d4230')

def build(o,i,p,x,z,H):
    cap=7.866
    corners=list(p.exterior.coords)
    base=min(ground(*v)-o['pos'][1]for v in corners)-2.8
    o.update(roofline=H,evidence='2025-07-22 dorm repair and lift drawings + aerial 24',
             fidelity='separate upper wings / deep two-storey circular link')
    start=base
    if i==SEVEN:
        o['court']=list(p.interiors[0].coords)[:-1]
        start=3.401
        passage=lane7()
        o['passage']=list(passage.exterior.coords)[:-1]
    block=envelope(o,p,x,z,start,cap,layer=-1,levels=2)
    o.update(roof_triangles=block['roof_triangles'],base_y=start,cap_y=cap,shell_count=block['count'])
    if i==SEVEN:
        lower=p.difference(passage)
        o['ground_sections']=[]
        o['ground_base']=base
        for part in getattr(lower,'geoms',[lower]):
            section=envelope(o,part,x,z,base,start+.011,layer=-1)
            o['ground_sections'].append(section['roof_triangles'])
        # Physical closure below the podium except for the single cut.
        for ring in [p.exterior,*p.interiors]:
            for a,b in zip(ring.coords,list(ring.coords)[1:]):
                lines=LineString([a,b]).difference(passage)
                for segment in getattr(lines,'geoms',[lines]):
                    if segment.is_empty:continue
                    w=Wall(*list(segment.coords),x,z)
                    solid(*w.pt(w.length*.5,(start+base)/2,.0),w.length+.009,start-base,.317,w.angle)
        for u in [516.,539.]:
            side=Wall(seven.local(u,333),seven.local(u,461),x,z)
            solid(*side.pt(side.length*.5,1.383,.0),side.length,4.241,.216,side.angle)
    for wing in upper(i,p):
        envelope(o,wing,x,z,cap-.042,H,layer=1)
        _roof(wing,x,z,H)
    # The base and ground wings read as a single building at street level.
    edges=(0,1,2,3,7,8,9,10)if i!=SEVEN else (0,8,9,10,11,12,13,20,21,22,23,26,27,28,29,30,31,38,39,40,41,42)
    for j in edges:
        w=Wall(corners[j],corners[j+1],x,z)
        l=w.length
        w.slab(l*.5,.33,l+.188,1.539,.723,'ada798',-.119,12)
        if j in (3,7) or (i==SEVEN and j not in (0,8,23,26)):
            w.slab(l*.5,H*.5,l+.026,H,.504,TINT[i],.094,17)
            for level in range(1,7):w.slab(l*.5,H*level/6,l+.32,.164,.731,WHITE,.147,12)
        elif l>13:
            for level in range(2):
                for k in range(round(l/3.263)):
                    u=(k+.5)*l/round(l/3.263)
                    w.face(u,H*(level+.55)/6,1.915,1.914,'37535b',.092,1)
                    w.slab(u,H*(level+.54)/6-.987,2.014,.128,.317,'ceccc4',.164,12)
        w.slab(l*.5,cap-.131,l+.19,.187,.375,WHITE,.044)
    j,fraction,*_=entries.SPECS[i][0]
    X,Z,angle=entries.frame_at(i,j,fraction)
    frame=entries.Local(X,Z,angle,x,o['pos'][1],z)
    bow(o,i,frame,cap)
    o['entrances']=[dict(pos=[X,Z],normal=[-frame.s,frame.c],family='court-lobby',wall=j,
                       confirmed=i in (NINE,SEVEN),through=False,oriented_by_user=i in(NINE,SEVEN))]
    if i==SEVEN:
        # The west bow has glazing, with no second sign.
        A=np.array(seven.local(244,539))
        reverse=entries.Local(*A,angle+pi,x,o['pos'][1],z)
        bow(o,i,reverse,cap,False)
        a,b=seven.local(511,344),seven.local(544,344)
        f=Wall(a,b,x,z)
        f.slab(f.length*.5,7.071,f.length+.082,7.276,.216,BEIGE,.28)
        for h in [5.23,8.465]:
            f.face(f.length*.5,h,f.length-.314,1.836,BLUE,.441,19)
            f.slab(f.length*.5,h-.93,f.length,.109,.427,WHITE,.363)
        # Lower window bays on the inside of the courtyard.
        for j,(a,b)in enumerate(zip(p.interiors[0].coords,list(p.interiors[0].coords)[1:])):
            f=Wall(a,b,x,z)
            if f.length<6. or j in (0,6):continue
            n=max(2,round(f.length/3.4))
            for k in range(n):
                u=(k+.5)*f.length/n
                for h in [1.833,5.048]:
                    f.face(u,h,1.853,1.946,BLUE,.115,1)
                    f.slab(u,h-.996,1.967,.152,.32,BEIGE,.176)
    import residence_skin
    residence_skin.roof(o,i,p)
    if i==SEVEN:residence_skin.upper_link(o)
    o['decor_end']=len(o['verts'])
    add_lifts(o,i)
    return o

def arrivals(place,paint):
    """The four paired wing entrances have wide stone aprons and side
    bicycle strips. Clip them at the actual 9 m and 7 m carriageway edges."""
    from north_sites import Site
    from geo import roads
    from shapely.geometry import box as rect
    import streets
    from math import pi
    motor=roads[streets.DRIVE].buffer(streets.MOTOR*.5+.09)
    west=roads[142917706].buffer(3.58)
    drive=motor.union(west).union(roads[142940660].buffer(3.71))
    footprints=unary_union([p.buffer(.51)for p in B.values()])
    for k in (EIGHT,NINE,TEN,ELEVEN):
        a,fraction,*rest=entries.SPECS[k][0]
        x,z,r=entries.frame_at(k,a,fraction)
        site=Site('forecourt-'+str(k),names[k]+' · 门前铺地',x,z,place,paint)
        frame=entries.Local(x,z,r,x,site.y,z)
        def lot(points):return Polygon([frame.plan(*q)for q in points]).difference(drive)
        site.rec.update(category='dormitory',source='dorm-lifts / local aerial 24')
        square=lot([(-23.,-4.3),(-22.,4.83),(-12.1,6.3),(-12.,11.15),(12.,11.15),
                    (12.,6.3),(22.,4.83),(23.,-4.3),(13.8,-4.78),(0.,-1.9),(-12.5,-5.09)])
        paint(square,15)
        paint(square.boundary.buffer(.162).intersection(square),17)
        if k==EIGHT:
            for zt in range(-514,37,7):
                if not z-24.<zt<z+24. or any(abs(zt-g)<5. for g in (-364.,-268.)):continue
                xt=streets.at(streets.DRIVE,zt)-5.74
                paint(rect(xt-.69,zt-.69,xt+.69,zt+.69),13)
        # Clear the direct approach to the single glazed portal.
        for side in (-1.,1.):
            bed=lot([(side*u,v) for u,v in [(4.86,1.4),(5.73,1.32),(5.73,4.813),(4.86,4.83)]])
            paint(bed.buffer(.079),9)
            paint(bed,13)
            for t in np.arange(1.67,4.71,.604):
                u,v=frame.plan(side*5.319,t)
                place('bush',u,v,.524,.532*t)
            for t in [1.,4.21]:
                u,v=frame.plan(side*4.47,t)
                site.part(u,v,.288,.151,.711,.154,'495555',r,True)
                site.part(u,v,.618,.158,.102,.159,'f1e9c1',r)
            for m in ([] if k==NINE else [2.8,5.41]):
                u,v=frame.plan(side*10.23,m)
                if drive.distance(Point(u,v))>1.1 and footprints.distance(Point(u,v))>1.3:
                    paint(Point(u,v).buffer(.88),13)
                    place('bush',u,v,.816,r+.739*m)
        # Photos show bikes in oblique strips alongside each wing. Their
        # actual number changes, these are explicitly game fixtures.
        for side in (-1.,1.):
            area=lot([(side*u,v)for u,v in [(28.9,-44.),(32.64,-44.),(32.64,-10.),(28.9,-10.)]]).difference(footprints)
            if area.area<58.:continue
            paint(area,12)
            for j in range(23):
                u,v=frame.plan(side*30.56,-39.7+j*.946)
                pos=Point(u,v)
                if not area.contains(pos) or pos.distance(footprints)<1.37 or pos.distance(drive)<1.612:continue
                if j%7 in (1,6):continue
                site.bike_row(u,v,1,r+.141+(pi if side<0 else 0),electric=(j%3!=0))
        site.report()
