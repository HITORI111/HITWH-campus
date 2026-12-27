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
    for cx,sgn in [(-287.24,-1),(-220.25,1)]:
        rot=pi*.5 if sgn<0 else -pi*.5
        box(cx-x+sgn*.62,3.76,axis(cx)-z,2.58,.274,9.8,'dcd7c6')
        box(cx-x+sgn*1.96,4.1,axis(cx)-z,.21,.92,8.66,'405862')
        sign('大学生服务区',cx-x+sgn*2.082,4.1,axis(cx)-z,.52,'fff2d9',rot)
        for side in (-1,1):
            v=axis(cx)+side*3.786
            box(cx-x+sgn*.8,1.79,v-z,.55,3.84,.52,'e2ddd0')
            solid(cx-x+sgn*.8,1.78,v-z,.55,3.84,.52)
        for j in (2.,6.,9.):
            u=cx-sgn*j
            if p.contains(Point(u,axis(u))):
                box(u-x,3.795,axis(u)-z,.236,.064,2.17,'ffeecb',2)
    from quarter_links import arcade
    arcade(o)
    return o

def sites(place,paint):
    from north_sites import Site
    from buildkit import solid,beam
    s=Site('m_bikes','M 楼前 · 自行车区',-257,42,place,paint)
    # Track the top edge of the roadway; retain all 7 m of carriageway.
    road=roads[110496033].buffer(3.51)
    strip0=Polygon([(-299.4,36.42),(-218.1,36.89),(-218.1,48.91),(-299.4,48.03)])
    paint(strip0.difference(road),15)
    paint(rect(-265,40,-252,47.4),11)
    for k,x in enumerate((-295.,-281.47,-245.61,-233.9)):
        n=(12,10,9,11)[k]
        paint(rect(x-.56,41.22,x+.903*(n-1)+.56,44.06),17)
        s.bike_row(x,42.56,n,-pi*.5,electric=False)
        for j in range(n+1):
            a=x-.4515+.903*j
            paint(rect(a-.041,41.13,a+.041,44.01),6)
            if j%2:continue
            for u in (a,a+.79):beam(s.q(u,41.47),s.q(u,41.47,.72),.039,'6c777c',6)
            beam(s.q(a,41.47,.72),s.q(a+.79,41.47,.72),.041,'6c777c',6)
        solid(*s.q(x+.903*(n-1)/2,41.47,.39),.903*n,.82,.096)
    for x in (-297.8,-282.55,-270.84,-246.58,-236.6,-221.25):
        s.tree(x,44.57,.89)
    s.report()
    s=Site('g_court','G 楼前 · 停车区',-167,39,place,paint)
    g=Polygon([(-199,30),(-190,36),(-171,31),(-156,30),(-136,34),(-135,50),(-202,49)])
    paint(g.difference(road),15)
    paint(rect(-172.14,34,-161.74,48),11)
    for x,occupied in [(-177.4,(0,2,3)),(-145.3,(1,3))]:
        s.bays(x,42.54,5,pi/2,occupied,2.73)
        for k in range(5):
            s.part(x-2.73*k,40.65,.089,1.46,.161,.214,'767974')
    for x in (-198.21,-194.,-139.95,-136.84):s.tree(x,40.,.903)
    for side in (-1,1):
        xx=-166.98+side*12.82
        for j in range(7):
            x=xx+side*j*.833
            z=35.67+j*.347
            place('bush',x,z,.85,.19*j)
        for a in range(3):
            place('pine',-166.98+side*(23.73+a*1.44),39.+1.12*a,.55+a*.051,.79*a)
    s.report()
    paint(strip(-299,-213,3.36).difference(roads[142930358].buffer(3.51)),11)
    p=Polygon(B[CENTRE].interiors[0])
    paint(p,15)
    paint(strip(-298.3,-216.72,2.5),11)
    for x in (-292.,-282.,-271.,-259.,-247.,-235.,-222.):
        # Pallid strips are movement joints across the interior landing.
        paint(Polygon([(x,axis(x)-2.43),(x+.137,axis(x)-2.43),(x+.137,axis(x)+2.43),(x,axis(x)+2.43)]),9)
