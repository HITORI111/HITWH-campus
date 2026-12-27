"""Original stair bays and stepped halls in the accommodation district.

Floor counts from the public map; end walls, crowns, paired glazed stairs
and curved links from the elevation montage dated 2025-07-22 (5666105).
Only the pre-construction images are evidence for the existing façades.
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
ORIGINAL_HALLS=(155225091,174336463,174336460,FOUR,FIVE,SIX,*LINKED,TWELVE)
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
# Rectified dorm-repair.jpg roof outlines. Eight to eleven share the
# same room module, not an identical traced footprint. The sheet is a
# proposal, and its whole west block is shifted relative to the road map.
# Use local lengths only, retaining the source entrance edge as the datum.
# ID       wing run, depth, court gap, rear of the 2F link behind threshold
PAIRED={
    EIGHT: (51.5,17.2,21.4,17.1),
    NINE:  (51.7,17.3,21.8,18.5),
    TEN:   (51.9,17.0,21.7,16.8),
    ELEVEN:(50.4,17.0,21.9,16.4),
}

def fit():
    from geo import pts
    for key,(run,width,gap,back) in PAIRED.items():
        old=list(orient(Polygon(pts(key)).simplify(.35),1).exterior.coords)
        a,b=map(np.asarray,old[5:7])
        gate=(a+b)*.5
        lateral=(a-b)/np.linalg.norm(a-b)
        inward=np.array([lateral[1],-lateral[0]])
        d=gap*.5
        front=5.5     # 1.49 m apex to traced 6.9–7.2 m wing setback
        def at(u,v):
            return tuple(gate+u*lateral+v*inward)
        def wing(s):
            return [at(s*u,v) for u,v in ((d,back),(d,front+run),
                    (d+width,front+run),(d+width,front),(d,front))]
        outline=Polygon(wing(1)+old[5:7]+wing(-1)[::-1])
        assert outline.is_valid and outline.exterior.is_ccw
        B[key]=outline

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
        a=Polygon(v[:4]+[seven.local(511,446),h[10],h[11],h[0]]+v[38:43])
        b=Polygon(v[6:15]+[h[7],seven.local(544,463)])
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
    # Open passage under the original north link, separate from the
    # sole signed entrance on the east plaza.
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

def entrance_stairs(f,width,top):
    """Meet the existing cross-slope at the bottom of a six-step flight.
    Houses 10 and 11 face one another across a sloping lane, so a single
    hard-coded rise leaves the lower step hanging on one side of it.
    """
    import buildkit
    rec=buildkit.current
    first=len(rec['verts'])
    start,end=1.54,3.559
    rise=top+f.Y+f.y-min(ground(*f.plan(u,end)) for u in np.linspace(-width*.5,width*.5,9))
    step=(end-start)/6.
    for j in range(6):
        d=start+(j+.5)*step
        h=top-j*rise/6.
        f.slab(0,h-.605,d,width+.18,1.21,step+.006,'baafa1')
        f.slab(0,h+.008,d+step*.409,width+.16,.041,.067,'e5dcd0')
    f.slab(0,top-.59,.805,width+.1,1.18,1.475,'cbc5bb')
    entries.top_planes(f,width+.073,first,top,start,end,rise)
    for side in (-1.,1.):
        u=side*(width*.5-.16)
        far=top-rise*(2.94-start)/(end-start)
        beam(f.p(u,top+.89,1.36),f.p(u,far+.89,2.94),.042,'273942',6)
        for d,h in ((1.36,top),(2.94,far)):
            beam(f.p(u,h,d),f.p(u,h+.89,d),.037,'273942',6)

def arch(o,f,colour,depth):
    # The pre-work photographs show a continuous round lintel above the
    # door. Keep the number plate tangent to that arc and below the glass.
    from entries import _doors
    entrance_stairs(f,6.829,.626)
    _doors(f,5.51,'344248',.631,6)
    for s in (-1.,1.):
        for t in (3.109,4.321):
            q=depth(t)
            f.slab(s*t,1.933,q-.49,.582,4.16,1.18,colour,17,True)
            f.slab(s*t,3.931,q-.474,.648,.197,1.213,colour,17)
            f.slab(s*t,.318,q-.48,.685,.724,1.265,'a09990',12)
        f.slab(s*3.69,1.984,.107,.789,4.067,.356,colour,17,True)
        f.slab(s*4.321,2.682,depth(4.321)+.126,.213,.416,.107,'495555',12)
        f.slab(s*4.321,2.682,depth(4.321)+.191,.129,.314,.068,'faebc0',2)
    f.slab(0,3.764,.723,5.903,.473,1.413,colour,17)
    f.slab(0,3.766,1.463,3.758,.482,.217,'e9e4d6',12)
    for u in (-1.6,0.,1.6):f.slab(u,3.538,1.191,.261,.033,.136,'faebc0',2)
    f.label(' '.join(o['name']),0,3.768,1.602,.384,'7d4230')
    o['entry_fascia']=dict(depth=1.463+.217*.5,span=3.758)

def bow(o,i,f,cap,entrance=True):
    # Two-storey bow visible between the tall stair windows. Its top
    # pergola has two continuous curved rims joined by square rafters.
    shade=TINT[i]
    high=cap-f.y
    half=12.914 if i==SEVEN else PAIRED[i][2]*.5+.272
    end=4.82 if i==SEVEN and entrance else 3.286 if i==SEVEN else 4.47
    def depth(u):return 1.49-(1.49+end)*(u/half)**2
    def point(u,y,q=.0):return f.p(u,y,depth(u)+q)
    def run(a,b,y0,y1,c,q,k=17):
        quad(point(a,y0,q),point(b,y0,q),point(b,y1,q),point(a,y1,q),c,k)
    def ribbon(a,b,y,left,right,col):
        quad(point(a,y,left),point(a,y,right),point(b,y,right),point(b,y,left),col,12)
    def course(a,b,lo,hi,inside,outside,col):
        run(a,b,lo,hi,col,outside)
        run(b,a,lo,hi,col,inside)
        ribbon(a,b,hi,inside,outside,col)
        ribbon(b,a,lo,inside,outside,col)
    def rail(a,b,h,q,col,thickness=.04):
        mid=(a+b)*.5
        span=hypot(b-a,depth(b)-depth(a))
        ang=f.rot+atan2(depth(b)-depth(a),b-a)
        box(*point(mid,h,q),span+.042,thickness,.077,col,12,ang)
    count=32
    # Keep the glass ribbon narrow even where the two wing bases differ
    # slightly in elevation relative to the entrance apron.
    glass=4.286+(high-4.286)*.466
    height=min(1.386,(high-4.29)*.472)
    bottom,top=glass-height*.5,glass+height*.5
    for k in range(count):
        a=half*(2*k/count-1);b=half*(2*(k+1)/count-1)
        c=(a+b)*.5
        ang=f.rot+atan2(depth(b)-depth(a),b-a)
        length=hypot(b-a,depth(b)-depth(a))
        if abs(c)>4.57 or not entrance:
            run(a,b,-1.684,4.221,shade,-.421)
            if abs(c)>(6.32 if i in PAIRED else 4.89) or not entrance:
                run(a,b,.684,3.147,'2e484d',-.345,19)
                rail(a,b,1.036,-.277,'8e9e9e')
                if k%2==0:box(*point(a,1.914,-.261),.108,2.558,.141,WHITE,12,ang)
            if k in (2,6,9,22,25,29):
                box(*point(c,1.817,-.051),.576,4.691,.937,shade,17,ang)
                box(*point(c,.309,-.014),.668,.681,1.023,'ada798',12,ang)
                box(*point(c,3.724,-.038),.673,.219,1.051,shade,17,ang)
            solid(*point(c,1.92,-.299),length+.067,5.21,.631,ang)
        solid(*point(c,(4.+high)/2,-.064),length+.033,high-3.65,.189,ang)
        # The shadow line under the lintel, pale lower sill and red/cream
        # parapet are separate from the slightly recessed strip of glass.
        ribbon(b,a,3.991,-1.362,.088,shade)
        run(a,b,3.988,bottom,shade,.056)
        course(a,b,bottom-.229,bottom+.024,-.119,.174,WHITE)
        run(a,b,bottom,top,'1c3341',.017,19)
        rail(a,b,glass+.116,.063,'66797b',.058)
        box(*point(a,glass,.067),.056,height,.086,'8e9e9e',12,ang)
        run(a,b,top,high+.29,shade,.056)
        course(a,b,top-.016,top+.169,-.123,.171,WHITE)
        course(a,b,high+.064,high+.349,-.371,.226,WHITE)
        ribbon(a,b,high+.078,-6.051,.012,'939797')
        course(a,b,high+1.329,high+1.606,-.342,.147,WHITE)
        course(a*.814,b*.814,high+1.327,high+1.606,-3.687,-3.337,WHITE)
    for j in range(17):
        a=half*(j/8.-1)
        u=a*.814
        start=depth(a)-.103
        back=depth(u)-3.529
        ang=f.rot+atan2(start-back,a-u)
        length=hypot(start-back,a-u)
        box(*f.p((u+a)*.5,high+1.49,(start+back)*.5),length+.16,.274,.268,WHITE,17,ang)
        if j%2==0:
            f.slab(a,high+.881,start,.214,1.201,.267,WHITE,17)
            f.slab(u,high+.771,back,.209,1.451,.259,WHITE,17)
    if entrance:
        arch(o,f,shade,depth)
        if i in PAIRED:
            # The original doorway chord meets the angled return behind
            # the bow. Clad the small portions that emerge through the
            # recess, especially visible as pale slivers on the red halls.
            half_gate=LineString(B[i].exterior.coords[5:7]).length*.5
            for side in (-1.,1.):
                def plinth(u,y):
                    q=.042-5.5*max(0.,u-half_gate)/(PAIRED[i][2]*.5-half_gate)
                    return f.p(u*side,y,q)
                for u,v in ((4.12,half_gate),(half_gate,6.453)):
                    pts=(plinth(u,-.861),plinth(v,-.861),plinth(v,3.998),plinth(u,3.998))
                    quad(*(pts if side>0 else pts[::-1]),shade,17)
        # The two returns share the entrance landing. Short side treads
        # stop between the planted strips, without a second labelled door.
        for side in (-1.,1.):
            from entries import top_planes
            u=side*(6.94 if i==SEVEN else 7.018)
            a=atan2(depth(u+.01)-depth(u-.01),.02)
            frame=entries.Local(*f.plan(u,depth(u)-.493),f.rot+a,*o['pos'])
            first=len(o['verts'])
            for step in range(4):
                frame.slab(0,.019-step*.107,.531+step*.328,3.546,.821,.339,'baafa1',12)
            top_planes(frame,3.536,first,.429,.537,1.705,.432)


def build(o,i,p,x,z,H):
    cap=7.866
    corners=list(p.exterior.coords)
    base=min(ground(*v)-o['pos'][1]for v in corners)-2.8
    o.update(roofline=H,evidence='dorm-lifts.jpg pre-works photos, dorm-repair.jpg plan, aerial 24/31; no lifts confirmed on site',
             fidelity='paired wings, original landing stacks, open loggias and two-storey curved link')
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
    # The gable windows and external landings vary by residence. Keep the
    # original solid stair cores, without the additional lift structures.
    import dorm_returns
    dorm_returns.build(o,i,p)
    edges=(0,2,8,10) if i!=SEVEN else (0,8,23,26)
    for j in edges:
        w=Wall(corners[j],corners[j+1],x,z)
        l=w.length
        w.slab(l*.5,.33,l+.188,1.539,.723,'ada798',-.119,12)
        if l>13:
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
        site.rec.update(category='dormitory',source='dorm-lifts pre-works photos / local aerial 24')
        square=lot([(-23.,-4.3),(-22.,4.83),(-12.1,6.3),(-12.,11.15),(12.,11.15),
                    (12.,6.3),(22.,4.83),(23.,-4.3),(13.8,-4.78),(0.,-1.9),(-12.5,-5.09)])
        if k in (TEN,ELEVEN):
            square=lot([(-28.55,-5.817),(-28.55,10.78),(28.55,10.78),(28.55,-5.817)])
        paint(square,15)
        paint(square.boundary.buffer(.162).intersection(square),17)
        _courtyard(k,site,frame,lot,footprints)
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
            planter(site,frame,side*5.307,3.03,.948,3.513)
            planter(site,frame,side*10.37,.313,.978,3.425)
            for t in [1.,4.21]:
                u,v=frame.plan(side*4.47,t)
                site.part(u,v,.288,.151,.711,.154,'495555',r,True)
                site.part(u,v,.618,.158,.102,.159,'f1e9c1',r)
            if k in (TEN,ELEVEN):
                for m in (5.9,14.52,23.18):
                    # Original low beds on the two sides of the shared lane.
                    u,v=frame.plan(side*m,6.797)
                    if drive.distance(Point(u,v))<1.41:continue
                    planter(site,frame,side*m,6.797,2.855,1.087)
            for m in ([3.61,5.68] if k==EIGHT else []):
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

def planter(site,frame,u,v,w,d):
    """Low stone rims on the approach. Keep the portal centre unobstructed."""
    from parterres import _surfaces
    x,z=frame.plan(u,v)
    site.part(x,z,.068,w,.39,d,'b7b0a0',frame.rot)
    site.part(x,z,.265,w+.103,.095,d+.102,'e6e0d5',frame.rot)
    site.part(x,z,.315,w-.123,.046,d-.123,'716756',frame.rot)
    solid(*site.q(x,z,.29),w,.847,d,frame.rot)
    # Generic bushes are rooted at ground level and are culled from
    # hardscape. Build a continuous crown rooted in this bed instead.
    t=max(w,d)*.5-.108
    span=min(w,d)-.188
    line=LineString([frame.plan(u+s if w>d else u,v if w>d else v+s) for s in (-t,t)])
    origin=(site.x,site.y-.308,site.z)
    _surfaces(line,span,.456,origin,lambda p:np.full(len(p),span),round(abs(u)))

def _courtyard(i,site,frame,lot,footprints):
    """D8/9/10 have a planted centre in the plan. The west block of
    Eleven instead shows bicycle strips between the wings in the photo.
    """
    run,width,gap,back=PAIRED[i]
    a,b=-run-6.311,-back+.433
    w=gap*.5+.175
    def pad(half,left,right):
        return lot([(-half,left),(half,left),(half,right),(-half,right)])
    paved=pad(w,a,b)
    site.paint(paved,16)
    if i==ELEVEN:
        for side in (-1.,1.):
            lane=lot([(side*u,v)for u,v in ((3.34,a+5.39),(6.18,a+5.39),
                       (6.18,b-5.48),(3.34,b-5.48))])
            site.paint(lane,12)
            for k in range(16):
                if k in (2,5,11):continue
                x,z=frame.plan(side*4.83,a+8.1+1.411*k)
                if lane.contains(Point(x,z)) and Point(x,z).distance(footprints)>1.501:
                    site.bike_row(x,z,1,frame.rot+(pi if side<0 else 0),electric=k%5!=0)
        site.rec['inner_court']='bike rows, count estimated from west gable photo'
        return
    # Round the planting strip inwards, preserving a paving return round
    # all four sides. Do not project pavement into the service lane.
    bed=pad(w-3.06,a+.919,b-2.714).buffer(-2.282).buffer(2.282)
    site.paint(bed.buffer(.219),17)
    site.paint(bed,0)
    for j,t in enumerate((.148,.401,.636,.859)):
        u=(1 if j%2 else -1)*3.46
        x,z=frame.plan(u,a+(b-a)*t)
        if not bed.buffer(-1.27).contains(Point(x,z)):continue
        site.tree(x,z,.824+j*.021,False)
    site.rec['inner_court']='planted strip from dorm-repair.jpg, individual trees estimated'
