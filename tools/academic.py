"""South teaching buildings and the two-storey student service arcade.
Storeys, entrance sides and through-route are reported locally. Plan geometry
is measured on projected OSM rings. Bay depth and door furniture are estimated.
"""
from math import atan2,pi,sin,cos,hypot
import numpy as np
from geo import B,Polygon,LineString,Point,roads
from shapely.geometry.polygon import orient
from shapely.geometry import box as rect
M,G,CENTRE=174336170,174332835,6302554
# Orient by the long walls rather than snapping a skewed polygon to a grid.
def axis(x):return -84.29+.024*(x+254.)
EDGE=3.51
def strip(a,b,r):
    return Polygon([(a,axis(a)-r),(b,axis(b)-r),(b,axis(b)+r),(a,axis(a)+r)])
def grades(h,x,z):
    def ease(q):
        t=np.clip(q,0,1)
        return t*t*(3.-2.*t)
    for cx,cz,w,d,y,dx,m in [(-256.,16.,43,29,6.87,.0029,11),
                             (-166.,17.,31,30,7.53,.009,13),
                             (-253.,-84.,34,18.5,10.34,.0009,9)]:
        s=np.s_[1100+int(cz)-44:1101+int(cz)+44,800+int(cx)-58:801+int(cx)+58]
        X,Z=x[:,s[1]],z[s[0],:]
        dist=np.hypot(np.maximum(0,abs(X-cx)-w),np.maximum(0,abs(Z-cz)-d))
        target=y+dx*(X-cx)+np.clip((cz-Z)/d,-1,1)*(.043 if cz<0 else .089)
        h[s]+=(target-h[s])*(1-ease(dist/m))
    # Local crown of the adjusted service road between G and M.
    for z0 in range(-108,56):
        f=(z0+108)/164.
        xc=-213.55+min(f*1.7,1.)*3.29
        row=z0+1100
        for a in range(-220,-201):
            b=(1-ease((abs(a-xc)-3.55)/2.9))*ease((z0+108)/9.)*ease((56-z0)/9.)
            h[row,a+800]+=b*(h[row,round(xc)+800]-.008*abs(a-xc)-h[row,a+800])

def service(poly):
    from buildkit import node,ground,triangle,tri,solid,box,sign,cyl
    from roofs import faces
    p=orient(poly.simplify(.35),1)
    x,z=poly.centroid.coords[0]
    o=node(CENTRE,'大学生服务区',x,z)
    q=strip(-291,-217,EDGE)
    base=3.82
    cap=7.64
    o.update(levels=2,base_y=base,cap_y=cap,height_source='user levels, estimated heights',
             fidelity='open gallery',evidence='outer and inner OSM rings 424022195 and 424022196',
             passage=list(q.exterior.coords)[:-1],court=list(p.interiors[0].coords)[:-1])
    # A single watertight upper floor, two actual lower wings on either side.
    def shell(poly,lo,hi,upper):
        caps=[[(a-x,b-z) for a,b in face] for face in faces(poly)]
        if upper:o['roof_triangles']=caps
        for face in caps:tri(*[(u,hi,v) for u,v in reversed(face)],'93928b')
        for face in caps:tri(*[(u,lo,v) for u,v in face],'eae3d3')
        edges=[]
        for ring in (poly.exterior,*poly.interiors):
            for (a,b),(e,f) in zip(ring.coords,list(ring.coords)[1:]):
                l=hypot(e-a,f-b)
                if l<.0001:continue
                count=max(1,round(l/3.45))
                angle=atan2(f-b,e-a)
                A=(e-x,lo,f-z);U=(a-x,lo,b-z)
                V=(a-x,hi,b-z);W=(e-x,hi,f-z)
                k=0
                clr='ebe3cd' if upper else 'b4aea0'
                triangle(A,U,V,clr,k,(0,0),(count,0),(count,1))
                triangle(A,V,W,clr,k,(0,0),(count,1),(0,1))
                solid((a+e)/2-x,(lo+hi)/2,(b+f)/2-z,l+.02,hi-lo,.22,angle)
                edges.append((a,b,e,f,l,angle))
        if upper:o['shell_count']=len(o['verts'])
        for a,b,e,f,l,ang in edges:
            def point(t,y,push=0):
                return a+(e-a)*t-x+push*sin(ang),y,b+(f-b)*t-z-push*cos(ang)
            # The courtyard has an open upper walkway. Generate that bay
            # family only once, including the ends over the through street.
            if p.interiors[0].distance(Point((a+e)*.5,(b+f)*.5))<.001:continue
            box(*point(.5,hi,.05),l+.08,.245,.42,'f0ece1',rot=ang)
            box(*point(.5,hi-.27,.06),l,.086,.31,'737972',rot=ang)
            if upper:
                from facades import Wall
                from teaching import module
                wall=Wall((a,b),(e,f),x,z)
                num=max(1,round(l/3.56))
                step=l/num
                for j in range(num):
                    u=(j+.5)*step
                    if abs(f-b)>30 and abs(u-.5*l)<5.67:continue  # End arch in arcade().
                    width=step*.598
                    for off in (-1,1):
                        wall.face(u+off*(step+width)*.25,(lo+hi)*.5,(step-width)*.5+.006,hi-lo,'ebe3cd',.32,17)
                        wall.face(u,(lo+hi)*.5+off*1.472,width,.88,'ebe3cd',.32,17)
                    module(wall,u,(lo+hi)*.5,width,2.06,3,'243a40')
                wall.slab(l*.5,cap+.138,l+.078,.254,.571,'fcf7e8',.178)
                continue
            count=max(1,round(l/3.28))
            for j in range(count):
                mid=(j+.5)/count
                w=l/count
                box(*point(mid,1.68,.065),max(.18,w-.25),2.97,.145,'264250',1,ang)
                for off in (-.446,0,.446):
                    box(*point(mid+off/count,1.69,.148),.051,2.98,.082,'bac0bd',rot=ang)
                for y in (.32,2.55,3.04):
                    box(*point(mid,y,.169),w-.17,.077,.103,'c9c6bf',rot=ang)
                box(*point(j/count,1.74,.085),.26,3.83,.29,'ebe6d8',rot=ang)
    shell(p,base,cap,True)
    for wing in p.difference(q).geoms:shell(orient(wing,1),-1.29,base,False)
    from architecture import sides
    for entry in (sides(o)[0],sides(o)[2]):
        # Anchor both entrance headers to the traced ends. Fixed world-X
        # offsets put one pair of columns inside the west facade.
        entry.slab(entry.c,3.767,9.85,.288,1.963,'dcd7c6',.898,17)
        entry.slab(entry.c,4.116,8.66,.927,.208,'405862',1.833,12)
        sign('大学生服务区',*entry.pt(entry.c,4.117,1.975),.52,'fff2d9',entry.angle+pi)
        for j in (1.839,4.801):
            entry.slab(entry.c,3.771,2.181,.083,.238,'ffeecb',-j,2)
        for u in (-4.71,4.71):
            entry.slab(entry.c+u,3.923,.84,.119,1.964,'d2ccba',.894,12)
    from quarter_links import arcade
    arcade(o)
    return o

def _juniper(site,x,z,h,r,seed):
    """Sheared upright foliage like the narrow trees beside the G forecourt.
    Nested irregular crowns use the same close leaf surface as the hedges.
    """
    from buildkit import cyl,solid,quad,tri
    cyl(*site.q(x,z,.502),.084,1.166,'765741',8,.053)
    solid(*site.q(x,z,h*.372),r*1.163,h*.772,r*1.163)
    samples=13
    for k,(base,top,width) in enumerate([(.054,.521,1.),(.31,.775,.803),(.571,.928,.572),(.751,1.,.371)]):
        prior=[]
        for j in range(6):
            t=j*.2
            spread=(.72 if j==0 else 1. if j==1 else (1.13-t)**.758)*width*r
            ring=[]
            for i in range(samples):
                a=2*pi*i/samples+.037*j+seed
                bounce=sin(3.257*i+seed+1.731*k)
                size=spread*(1.+.091*bounce+.044*sin(j*2.154+i*5.127))
                y=h*(base+(top-base)*t)+.037*bounce
                ring.append(site.q(x+size*cos(a)+.11*sin(seed)*t,z+size*sin(a),y))
            if prior:
                colors=['28421d','355c24','476c2b','496c2c','547932']
                for i in range(samples):
                    quad(prior[i-1],ring[i-1],ring[i],prior[i],colors[j-1],4)
            prior=ring
        for i in range(samples):
            tri(ring[i-1],site.q(x+.11*sin(seed),z,h*top+.037),ring[i],'547932',4)

def sites(place,paint):
    from north_sites import Site
    from buildkit import solid,beam
    s=Site('m_bikes','M 楼前 · 自行车区',-257,42,place,paint)
    # 222.38 and 223.60 show a yellow centreline, shoulders and arrows
    # between M and the north stand. Follow the new gutter elevation.
    street=roads[110496033]
    def lane(x,d=0.):
        p=street.interpolate(street.project(Point(x,51.)))
        return p.x,p.y+d
    s.outline(LineString([lane(-302),lane(-218)]),.14,'e6ba4c')
    for side in (-1,1):
        for x in range(-299,-222,5):
            s.outline(LineString([lane(x,side*3.1),lane(x+2.31,side*3.1)]),.135)
        x=-258.-7.97*side
        z=1.486*side
        s.outline(LineString([lane(x-1.783*side,z),lane(x+1.525*side,z)]),.203)
        for arm in (-1,1):
            s.outline(LineString([lane(x+.191*side,z+.471*arm),lane(x+1.536*side,z)]),.191)
    # The front strip follows the road rather than covering its shoulder.
    # There are two rows of racks on each side of the M steps. In 222.38
    # the separate blue fabric awnings are temporary event structures.
    road=roads[110496033].buffer(3.51)
    strip0=Polygon([(-297.74,36.42),(-219.97,36.89),(-219.81,48.81),(-297.69,48.03)])
    paint(strip0.difference(road),15)
    # Continue the paving under the columns and the recessed entry. The
    # generic building halo stops several metres before the top step.
    paint(rect(-269.72,29.472,-247.485,43.664),15)
    paint(Polygon([(-270.486,40.386),(-246.84,40.386),(-247.42,47.73),(-269.77,47.396)]),11)
    # The promenade occupies z=46.59..46.85 on the sidewalk. Leave a
    # continuous aisle between the outer bicycle wheels and the curb.
    for x,z,n in [(-288.827,39.418,15),(-283.664,44.483,10),
                   (-241.53,39.532,14),(-242.3,44.534,9)]:
        pad=rect(x-.527,z-1.105,x+.903*(n-1)+.527,z+1.135)
        paint(pad.difference(road),17)
        s.bike_row(x,z,n,-pi*.5,electric=False)
        for j in range(0,n,2):
            a=x-.452+.903*j
            for u in (a,a+.79):
                beam(s.q(u,z-.743),s.q(u,z-.743,.67),.037,'6c777c',6)
            beam(s.q(a,z-.743,.67),s.q(a+.79,z-.743,.67),.039,'6c777c',6)
        solid(*s.q(x+.903*(n-1)/2,z-.743,.367),.903*n,.79,.085)
    for x in (-296.27,-288.342,-230.587,-222.91):
        paint(Point(x,43.527).buffer(2.87),0)
        s.tree(x,43.527,.91,False)
        for t in range(4):
            place('bush',x+1.613*cos(t*pi*.5),43.527+1.613*sin(t*pi*.5),.797,1.512*t)
    s.report()
    s=Site('g_court','G 楼前 · 停车区',-167,39,place,paint)
    # Unmarked stone parking in 050.54 leaves the whole centre walk open.
    # Both outside returns lead to the north service road behind the wings.
    g=Polygon([(-202.64,23.4),(-193.24,20.75),(-166.716,30.211),
               (-133.312,21.794),(-127.077,25.901),(-132.28,42.831),
               (-146.824,42.981),(-153.085,39.377),(-156.665,41.097),
               (-157.716,46.045),(-155.69,50.085),(-179.911,49.642),
               (-178.749,46.542),(-181.076,39.943),(-185.339,40.714),
               (-194.458,42.297),(-204.411,36.179)])
    paint(g.difference(road),15)
    paint(rect(-171.392,33.389,-162.318,38.61),11)
    for a,b in [((-194.51,34.17),(-205.865,33.661)),
                ((-135.319,33.657),(-130.597,20.414)),
                ((-202.264,33.24),(-199.554,18.632)),
                ((-199.554,18.632),(-183.07,8.447)),
                ((-135.473,24.632),(-149.531,12.688))]:
        paint(LineString([a,b]).buffer(1.603),17)
    # Only retain the single clear example on the east of the forecourt.
    xx,zz,yaw=-160.438,43.276,1.48
    s.car('northcar_porcelain',xx,zz,yaw)
    # Sheared hedges follow all four facade planes, with their own curved
    # ground patches. Reuse the same leaf material as the rest of campus.
    from parterres import _surfaces
    for k,(a,b) in enumerate([
            ((-188.344,38.388),(-179.436,35.086)),
            ((-156.569,33.862),(-144.561,39.124)),
            ((-192.338,36.49),(-197.869,27.874)),
            ((-141.494,36.988),(-135.791,29.105))]):
        line=LineString([a,b])
        paint(line.buffer(.772),0)
        _surfaces(line,1.376,1.272,s.rec['pos'],lambda q:np.full(len(q),.812),k)
        u,v=(a[0]+b[0])*.5,(a[1]+b[1])*.5
        solid(*s.q(u,v,.562),line.length,1.202,1.234,atan2(b[1]-a[1],b[0]-a[0]))
    for x,z,side in [(-180.26,43.012,-1.),(-154.242,43.861,1.)]:
        for k in range(5):
            u=x+side*k*2.18;v=z-.44*abs(k-2)
            paint(Point(u,v).buffer(1.31),0)
            _juniper(s,u,v,4.378+.608*cos(k*1.493+side),.913+.083*sin(k),1.229*k+side)
        u=x+side*11.276
        s.tree(u,z+1.414,.667,False)
    s.bike_row(-197.769,35.091,3,-.985,False)
    s.report()
    paint(strip(-299,-213,3.36).difference(roads[142930358].buffer(3.51)),11)
    p=Polygon(B[CENTRE].interiors[0])
    paint(p,15)
    paint(strip(-298.3,-216.72,2.5),11)
    for x in (-292.,-282.,-271.,-259.,-247.,-235.,-222.):
        # Pallid strips are movement joints across the interior landing.
        paint(Polygon([(x,axis(x)-2.43),(x+.137,axis(x)-2.43),(x+.137,axis(x)+2.43),(x,axis(x)+2.43)]),9)
